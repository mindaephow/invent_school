// AI 비서 "달력 설정": 말로 학교 달력의 학기·분기 기간, 텀, 휴강일을 채운다("청계초 1학기 3월 2일부터 7월 17일, 5월 5일 휴강 어린이날").
// POST { text, school? } → { ok, saved, message, undo:{kind:'calendar', id, prev, after}, school, usage }   school = 지금 화면에 열린 학교(말에 학교가 없을 때 기본)
// 그 선생님의 ivs_school_calendars 만 바꾼다(없던 기간·텀·휴강일을 더하거나 같은 기간·텀의 날짜를 바꿀 뿐, 지우지 않는다). 사용 기록 feature 'calendar'.
import { callAi, parseAiJson, kstDate } from '../../../lib/attendance-assistant.mjs'
import { buildCalPrompt, cleanCalPlan, applyCalPlan, calSummary } from '../../../lib/calendar-assistant.mjs'
import { json, admin, requireTeacher, POINT_COST, pointStatus, pointBlock, pointUsage, logUsage, failAi, aiConfigured, noteGemini, markChanged } from '../../../lib/assistant-server.mjs'

export const dynamic = 'force-dynamic'
export const maxDuration = 60
const MAX_INPUT = 500
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7)

export async function POST(request) {
  const sb = admin()
  const who = await requireTeacher(sb, request, { ai: true })
  if (who.error) return who.error
  const teacherId = who.teacherId
  let body
  try { body = await request.json() } catch { return json({ error: '잘못된 요청입니다.' }, 400) }
  const text = typeof body?.text === 'string' ? body.text.trim() : ''
  if (!text) return json({ error: '말씀하신 내용이 없어요.' }, 400)
  if (text.length > MAX_INPUT) return json({ error: `한 번에 ${MAX_INPUT}자까지 입력할 수 있어요.` }, 400)
  const env = process.env
  if (!aiConfigured(env)) return json({ error: 'AI 설정 안 됨 — 본사에 문의해 주세요.' }, 503)

  const today = kstDate()
  const st = await pointStatus(sb, teacherId, today, env, who)
  const blocked = pointBlock(st, POINT_COST.calendar, ' 달력 아래 설정에서 직접 입력하셔도 돼요.')
  if (blocked) {
    await logUsage(sb, { teacher_id: teacherId, feature: 'calendar', status: 'limit_blocked', input_chars: text.length })
    return json({ error: blocked, usage: pointUsage(st) }, 429)
  }
  const { data: cs, error: cErr } = await sb.from('ivs_courses').select('data').eq('teacher_id', teacherId)
  if (cErr) return json({ error: '수업을 불러오지 못했어요.' }, 500)
  const schools = []
  for (const c of cs || []) if (c.data?.school && !schools.some((s) => s.name === c.data.school)) schools.push({ name: c.data.school, term: c.data.term === '분기제' ? '분기제' : '학기제' })
  if (!schools.length) return json({ error: '등록된 수업(학교)이 없어요. 수업을 먼저 만들어 주세요.' }, 400)

  const t0 = Date.now()
  let ai
  try { ai = await callAi({ system: buildCalPrompt({ today, schools }), user: text, maxTokens: 1500 }, env) }
  catch (e) { return failAi(sb, e, { teacher_id: teacherId, feature: 'calendar', input_chars: text.length, latency_ms: Date.now() - t0 }, pointUsage(st, POINT_COST.calendar)) }
  await noteGemini(sb, { teacher_id: teacherId, feature: 'calendar' }, ai)
  const logBase = { teacher_id: teacherId, feature: 'calendar', provider: ai.provider, model: ai.model, key_index: ai.keyIndex, fallback_used: ai.fallbackUsed, input_chars: text.length, output_chars: ai.text.length, tokens: ai.tokens, latency_ms: Date.now() - t0 }
  const usage = pointUsage(st, POINT_COST.calendar)

  const plan = cleanCalPlan(parseAiJson(ai.text), schools, typeof body?.school === 'string' ? body.school : '')
  if (plan.ask) { await logUsage(sb, { ...logBase, status: 'unresolved' }); return json({ ok: true, saved: 0, message: plan.ask, usage }) }

  const { data: rows, error: gErr } = await sb.from('ivs_school_calendars').select('id, data').eq('teacher_id', teacherId).eq('data->>school', plan.school).limit(1)
  if (gErr) return json({ error: '달력을 불러오지 못했어요.' }, 500)
  const row = rows?.[0] || null
  const res = applyCalPlan(row?.data || { school: plan.school, periods: [], closedDates: [] }, plan, uid)
  if (!res.changed) { await logUsage(sb, { ...logBase, status: 'unresolved' }); return json({ ok: true, saved: 0, message: res.notes.join(' '), usage }) }

  let id = row?.id
  if (row) {
    const { error } = await sb.from('ivs_school_calendars').update({ data: res.next }).eq('id', row.id).eq('teacher_id', teacherId)
    if (error) { await logUsage(sb, { ...logBase, status: 'error', error_message: 'save_failed ' + (error.code || '') }); return json({ error: '저장하지 못했어요. 잠시 뒤 다시 해 주세요.' }, 500) }
  } else {
    const { data: ins, error } = await sb.from('ivs_school_calendars').insert({ teacher_id: teacherId, data: { ...res.next, createdAt: Date.now() } }).select('id').maybeSingle()
    if (error || !ins) { await logUsage(sb, { ...logBase, status: 'error', error_message: 'save_failed ' + (error?.code || '') }); return json({ error: '저장하지 못했어요. 잠시 뒤 다시 해 주세요.' }, 500) }
    id = ins.id
  }
  await logUsage(sb, { ...logBase, status: 'ok' })
  await markChanged(sb, teacherId, { kind: 'calendar' })
  return json({ ok: true, saved: res.changed, message: calSummary(plan, res), school: plan.school, undo: { kind: 'calendar', id, prev: row ? row.data : null, after: res.next }, usage })
}
