// 선생님 AI 도우미 라우트(출석체크·수업개설·명단등록)가 같이 쓰는 서버 쪽 부품: 인증, 포인트 한도, 사용 기록.
import { createClient } from '@supabase/supabase-js'

export const json = (body, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
export const admin = () => createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY, { auth: { autoRefreshToken: false, persistSession: false } })
export const aiConfigured = (env) => !!(String(env.GEMINI_API_KEYS || '').trim() || env.ANTHROPIC_API_KEY)

// student-accounts/route.js 와 같은 방식: 토큰 → 승인된 선생님
// 무료 체험: 본사가 AI 사용을 켜 주지 않은 승인 선생님도 평생 TRIAL_POINTS 까지는 AI 를 써 볼 수 있다(그다음은 월 9,900원 안내)
export const TRIAL_POINTS = 30
const TRIAL_ENDED = `무료 체험 ${TRIAL_POINTS}P를 다 썼어요. AI 사용은 월 9,900원이에요. 본사 관리자에게 문의해 주세요.`
export async function lifetimePoints(sb, teacherId) {
  const { data } = await sb.from('ivs_ai_usage').select('feature').eq('teacher_id', teacherId).in('status', ['ok', 'unresolved']).limit(5000)
  return (data || []).reduce((a, r) => a + (POINT_COST[r.feature] || 0), 0)
}

// opts.ai: AI 를 쓰는 라우트 — 본사 관리자가 "AI 사용"을 켜 준 선생님(또는 관리자)만 통과
export async function requireTeacher(sb, request, opts = {}) {
  const auth = request.headers.get('authorization') || ''
  const token = auth.startsWith('Bearer ') ? auth.slice(7) : ''
  if (!token) return { error: json({ error: '로그인이 필요합니다.' }, 401) }
  const { data, error } = await sb.auth.getUser(token)
  if (error || !data?.user) return { error: json({ error: '로그인이 만료되었습니다. 다시 로그인해주세요.' }, 401) }
  const { data: t } = await sb.from('ivs_teachers').select('id, approved, data').eq('id', data.user.id).maybeSingle()
  if (!t) return { error: json({ error: '선생님 계정만 사용할 수 있습니다.' }, 403) }
  if (t.approved !== true) return { error: json({ error: '본사 승인 후 사용할 수 있습니다.' }, 403) }
  const isAdmin = data.user.app_metadata?.role === 'admin'
  let trial = false
  if (opts.ai && !isAdmin) {
    const until = t.data?.aiUntil   // 만료일(한국 날짜 YYYY-MM-DD, 그날까지 사용). 없으면 기한 없음
    const expired = !!until && new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10) > until
    const on = t.data?.aiEnabled === true && !expired
    if (!on) {
      if (t.data?.aiEnabled === true && expired) { if (opts.ai !== 'peek') return { error: json({ error: `AI 사용 기간이 ${until}에 끝났어요. 이어 쓰려면 본사 관리자에게 문의해 주세요.` }, 403) } }
      else trial = true   // 한 번도 켠 적 없는(또는 끈) 선생님은 평생 TRIAL_POINTS 무료 체험
      if (trial && opts.ai !== 'peek' && (await lifetimePoints(sb, data.user.id)) >= TRIAL_POINTS) return { error: json({ error: TRIAL_ENDED }, 403) }
    }
  }
  return { teacherId: data.user.id, isAdmin, trial }
}

const dayStartIso = (today) => new Date(today + 'T00:00:00+09:00').toISOString()

// AI 포인트: 기능별 차감(출석·지각·조퇴 고치기·수업개설·내 소개·진도 체크·달력 설정 1P, 서류 사진 2P, 명단 사진 3P). 엑셀 명단은 AI 를 안 써서 0P.
// 한 달 300P · 하루 60P(한국 날짜 기준, 매달 1일에 다시 채움). 성공(ok·unresolved)한 호출만 차감하고 실패·한도 차단은 차감하지 않는다.
export const POINT_COST = { attendance: 1, course_create: 1, profile_intro: 1, profile_doc: 2, roster_photo: 3, progress: 1, calendar: 1 }
const intEnv = (v, d) => Math.max(1, parseInt(v, 10) || d)

// 이 선생님의 오늘·이번 달 사용 포인트와 한도
export async function pointStatus(sb, teacherId, today, env = process.env, who = null) {
  const monthStart = today.slice(0, 8) + '01'
  const trial = !!who?.trial   // 무료 체험 선생님: 한 달이 아니라 평생 합계를 TRIAL_POINTS 한도로 센다
  const { data } = await sb.from('ivs_ai_usage').select('feature, created_at')
    .eq('teacher_id', teacherId).in('status', ['ok', 'unresolved']).gte('created_at', trial ? '2000-01-01T00:00:00Z' : dayStartIso(monthStart)).limit(5000)
  const dayFrom = new Date(dayStartIso(today)).getTime()
  let day = 0, month = 0
  for (const r of data || []) {
    const c = POINT_COST[r.feature] || 0
    month += c
    if (new Date(r.created_at).getTime() >= dayFrom) day += c
  }
  return { day, month, trial, dayLimit: intEnv(env.AI_POINT_LIMIT_DAY, 60), monthLimit: trial ? TRIAL_POINTS : intEnv(env.AI_POINT_LIMIT_MONTH, 300) }
}

// 한 달(ym='YYYY-MM') 날짜별 사용 포인트 {days:{'YYYY-MM-DD': n}, items:[{date,time,feature,pts}]} — 출석부 달력용(날짜를 누르면 내역)
export async function pointDays(sb, teacherId, ym) {
  const [y, m] = ym.split('-').map(Number)
  const next = m === 12 ? `${y + 1}-01` : `${y}-${String(m + 1).padStart(2, '0')}`
  const { data } = await sb.from('ivs_ai_usage').select('feature, created_at')
    .eq('teacher_id', teacherId).in('status', ['ok', 'unresolved']).gte('created_at', dayStartIso(ym + '-01')).lt('created_at', dayStartIso(next + '-01')).limit(5000)
  const days = {}, items = []
  for (const r of data || []) {
    const c = POINT_COST[r.feature] || 0
    if (!c) continue
    const kst = new Date(new Date(r.created_at).getTime() + 9 * 3600e3).toISOString()
    const d = kst.slice(0, 10)
    days[d] = (days[d] || 0) + c
    items.push({ date: d, time: kst.slice(11, 16), feature: r.feature, pts: c })
  }
  items.sort((a, b) => (a.date + a.time < b.date + b.time ? -1 : 1))
  return { days, items }
}

// cost 포인트를 더 쓸 수 있으면 null, 못 쓰면 사용자에게 보여 줄 문구
export function pointBlock(st, cost, tail = '') {
  if (st.trial && st.month + cost > st.monthLimit) return TRIAL_ENDED
  if (st.month + cost > st.monthLimit) return `이번 달 AI 포인트(${st.monthLimit}P)를 다 썼어요. 다음 달 1일에 다시 채워져요.${tail}`
  if (st.day + cost > st.dayLimit) return `오늘 AI 포인트(${st.dayLimit}P)를 다 썼어요. 내일 다시 쓸 수 있어요.${tail}`
  return null
}

// 화면에 줄 사용량: spent 는 방금 쓴 포인트. today/limit 는 하루, month/monthLimit 는 한 달, monthLeft 는 이번 달 남은 포인트
export function pointUsage(st, spent = 0) {
  const month = st.month + spent
  return { today: st.day + spent, limit: st.dayLimit, month, monthLimit: st.monthLimit, monthLeft: Math.max(0, st.monthLimit - month), trial: !!st.trial }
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
