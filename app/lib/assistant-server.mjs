// 선생님 AI 도우미 라우트(출석체크·수업개설·명단등록)가 같이 쓰는 서버 쪽 부품: 인증, 하루 한도, 사용 기록.
import { createClient } from '@supabase/supabase-js'

export const json = (body, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
export const admin = () => createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY, { auth: { autoRefreshToken: false, persistSession: false } })
export const aiConfigured = (env) => !!(String(env.GEMINI_API_KEYS || '').trim() || env.ANTHROPIC_API_KEY)

// student-accounts/route.js 와 같은 방식: 토큰 → 승인된 선생님
export async function requireTeacher(sb, request) {
  const auth = request.headers.get('authorization') || ''
  const token = auth.startsWith('Bearer ') ? auth.slice(7) : ''
  if (!token) return { error: json({ error: '로그인이 필요합니다.' }, 401) }
  const { data, error } = await sb.auth.getUser(token)
  if (error || !data?.user) return { error: json({ error: '로그인이 만료되었습니다. 다시 로그인해주세요.' }, 401) }
  const { data: t } = await sb.from('ivs_teachers').select('id, approved').eq('id', data.user.id).maybeSingle()
  if (!t) return { error: json({ error: '선생님 계정만 사용할 수 있습니다.' }, 403) }
  if (t.approved !== true) return { error: json({ error: '본사 승인 후 사용할 수 있습니다.' }, 403) }
  return { teacherId: data.user.id }
}

const dayStartIso = (today) => new Date(today + 'T00:00:00+09:00').toISOString()

// 오늘(한국 날짜) 이 선생님이 features 로 쓴 횟수(한도에 막힌 기록은 제외)
export async function countUsed(sb, teacherId, features, today) {
  const { count } = await sb.from('ivs_ai_usage').select('id', { count: 'exact', head: true })
    .eq('teacher_id', teacherId).in('feature', features).neq('status', 'limit_blocked').gte('created_at', dayStartIso(today))
  return count || 0
}

export async function logUsage(sb, row) {
  const { error } = await sb.from('ivs_ai_usage').insert({ feature: 'attendance', ...row, error_message: row.error_message ? String(row.error_message).slice(0, 200) : null })
  if (error) console.error('ai usage log failed', error.code || '')
}

// AI 호출이 실패했을 때 쓰는 기록 행 + 사용자에게 줄 응답
export async function failAi(sb, e, base, limitInfo) {
  const rl = (e.attempts || []).some((a) => a.status === 'rate_limited')
  await logUsage(sb, { ...base, status: rl ? 'rate_limited' : 'error', fallback_used: (e.attempts || []).length > 1, error_message: e.geminiIssue || e.code || 'ai_failed' })
  return json({ error: e.code === 'ai_not_configured' ? 'AI 설정 안 됨 — 본사에 문의해 주세요.' : e.message, usage: limitInfo }, 503)
}

// Gemini 모델 문제로 Claude 로 넘어간 경우(성공했어도) 따로 error 기록을 남겨 관리자가 알아보게 한다
export async function noteGemini(sb, base, ai) {
  if (ai?.geminiIssue) await logUsage(sb, { ...base, provider: 'gemini', status: 'error', fallback_used: true, error_message: ai.geminiIssue })
}

// 폰에서 AI 로 바꾼 뒤 PC 선생님 화면이 새로고침 없이 알아채도록 본인 행 data.aiChange 에 표시를 남긴다(실패해도 본 작업엔 영향 없음)
export async function markChanged(sb, teacherId, info) {
  try {
    const { data, error } = await sb.from('ivs_teachers').select('data').eq('id', teacherId).maybeSingle()
    if (error || !data) return
    await sb.from('ivs_teachers').update({ data: { ...(data.data || {}), aiChange: { at: Date.now(), kind: info?.kind, studentIds: (info?.studentIds || []).slice(0, 100) } } }).eq('id', teacherId)
  } catch { /* 무시 */ }
}
