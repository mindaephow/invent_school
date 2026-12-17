// AI 비서 "진도 체크": 말로 학생의 로봇·권·차시를 완료로 체크한다("청계초 A반 길동이 큐보 1권 토끼(2차시) 완료체크").
// POST { text } → { ok, saved, message, undo:{kind:'progress', items:[{studentId,categoryId,textbookId,chapterId,at}]}, studentIds, usage }
// 그 선생님 학생의 robot 진도만 바꾸고(이미 완료인 차시는 건드리지 않음), 사용 기록 feature 'progress' 에는 원문·이름을 남기지 않는다.
// 환경변수는 attendance/route.js 와 같다.
import { callAi, parseAiJson, kstDate } from '../../../lib/attendance-assistant.mjs'
import { buildProgressPrompt, resolveProgressItem, applyProgress, progressSummary } from '../../../lib/progress-assistant.mjs'
import { json, admin, requireTeacher, POINT_COST, pointStatus, pointBlock, pointUsage, logUsage, failAi, aiConfigured, noteGemini, markChanged } from '../../../lib/assistant-server.mjs'

export const dynamic = 'force-dynamic'
export const maxDuration = 60
const MAX_INPUT = 500, MAX_ITEMS = 20

export async function POST(request) {
  const sb = admin()
  const who = await requireTeacher(sb, request, { ai: true })
  if (who.error) return who.error
  const teacherId = who.teacherId
  if (!who.isAdmin) {   // 진도 기능은 관리자가 켜 준 선생님만
    const { data: t } = await sb.from('ivs_teachers').select('data').eq('id', teacherId).maybeSingle()
    if (t?.data?.progressEnabled !== true) return json({ error: '진도 기능은 본사 승인 후 쓸 수 있어요. 본사에 문의해 주세요.' }, 403)
  }
  let body
  try { body = await request.json() } catch { return json({ error: '잘못된 요청입니다.' }, 400) }
  const text = typeof body?.text === 'string' ? body.text.trim() : ''
  if (!text) return json({ error: '말씀하신 내용이 없어요.' }, 400)
  if (text.length > MAX_INPUT) return json({ error: `한 번에 ${MAX_INPUT}자까지 입력할 수 있어요.` }, 400)
  const env = process.env
  if (!aiConfigured(env)) return json({ error: 'AI 설정 안 됨 — 본사에 문의해 주세요.' }, 503)

  const st = await pointStatus(sb, teacherId, kstDate(), env, who)
  const blocked = pointBlock(st, POINT_COST.progress, ' 출석부 진도 칸에서 직접 체크하셔도 돼요.')
  if (blocked) {
    await logUsage(sb, { teacher_id: teacherId, feature: 'progress', status: 'limit_blocked', input_chars: text.length })
    return json({ error: blocked, usage: pointUsage(st) }, 429)
  }

  const { data: cs, error: cErr } = await sb.from('ivs_courses').select('id, data').eq('teacher_id', teacherId)
  if (cErr) return json({ error: '수업을 불러오지 못했어요.' }, 500)
  if (!cs?.length) return json({ error: '등록된 수업이 없어요.' }, 400)
  const { data: ss, error: sErr } = await sb.from('ivs_students').select('id, course_id, data').in('course_id', cs.map((c) => c.id))
  if (sErr) return json({ error: '학생을 불러오지 못했어요.' }, 500)
  const [{ data: catRows }, { data: tbRows }] = await Promise.all([
    sb.from('ivs_robot_categories').select('id, data'), sb.from('ivs_textbooks').select('id, data'),
  ])
  const categories = (catRows || []).filter((r) => (r.data?.subject || 'robot') === 'robot').map((r) => ({ id: r.id, name: r.data?.name || '' })).filter((c) => c.name)
  const textbooks = (tbRows || []).filter((r) => r.data?.subject === 'robot').map((r) => ({ id: r.id, category: r.data?.category, volume: r.data?.volume != null ? Number(r.data.volume) : null, chapters: Array.isArray(r.data?.chapters) ? r.data.chapters : [] }))
  if (!categories.length) return json({ error: '등록된 로봇 교재가 없어요.' }, 400)

  const robotOf = new Map((ss || []).map((s) => [s.id, s.data?.robot || null]))
  const dataOf = new Map((ss || []).map((s) => [s.id, s.data || {}]))
  const courses = cs.filter((c) => !c.data?.subject || c.data.subject === '로봇').map((c) => ({   // 진도는 로봇 수업만
    id: c.id, school: c.data?.school, section: c.data?.section || c.data?.name,
    students: (ss || []).filter((s) => s.course_id === c.id).map((s) => ({ id: s.id, name: s.data?.name, robot: s.data?.robot || null })),
  }))

  const t0 = Date.now()
  let ai
  try { ai = await callAi({ system: buildProgressPrompt({ today: kstDate(), categories: categories.map((c) => c.name) }), user: text, maxTokens: 1500 }, env) }
  catch (e) { return failAi(sb, e, { teacher_id: teacherId, feature: 'progress', input_chars: text.length, latency_ms: Date.now() - t0 }, pointUsage(st, POINT_COST.progress)) }
  await noteGemini(sb, { teacher_id: teacherId, feature: 'progress' }, ai)
  const j = parseAiJson(ai.text) || {}
  const logBase = { teacher_id: teacherId, feature: 'progress', provider: ai.provider, model: ai.model, key_index: ai.keyIndex, fallback_used: ai.fallbackUsed, input_chars: text.length, output_chars: ai.text.length, tokens: ai.tokens, latency_ms: Date.now() - t0 }
  const usage = pointUsage(st, POINT_COST.progress)

  const items = (Array.isArray(j.items) ? j.items : []).slice(0, MAX_ITEMS)
  if (!items.length) {
    await logUsage(sb, { ...logBase, status: 'unresolved' })
    return json({ ok: true, saved: 0, message: (typeof j.ask === 'string' && j.ask.trim()) || '진도를 못 찾았어요. 예: "청계초 A반 길동이 큐보 1권 토끼(2차시) 완료체크"처럼 말씀해 주세요.', usage })
  }
  const done = [], skipped = [], notes = [], undoItems = []
  let ask = ''
  const now = Date.now()
  for (const [i, it] of items.entries()) {
    const r = resolveProgressItem(it, courses, categories, textbooks)
    if (r.ask) { ask = ask || r.ask; continue }
    if (r.skip) { skipped.push(r.skip); continue }
    const at = now + i
    const next = applyProgress(robotOf.get(r.studentId), r, at)
    if (!next) { notes.push(`${r.name}은(는) ${r.catName} ${r.volume}권 ${r.chapterNo}. ${r.title}이(가) 이미 완료예요.`); continue }
    const { error: wErr } = await sb.from('ivs_students').update({ data: { ...dataOf.get(r.studentId), robot: next } }).eq('id', r.studentId)
    if (wErr) { await logUsage(sb, { ...logBase, status: 'error', error_message: 'save_failed ' + (wErr.code || '') }); return json({ error: '저장하지 못했어요. 잠시 뒤 다시 해 주세요.' }, 500) }
    robotOf.set(r.studentId, next); dataOf.set(r.studentId, { ...dataOf.get(r.studentId), robot: next })
    done.push(r); undoItems.push({ studentId: r.studentId, categoryId: r.categoryId, textbookId: r.textbookId, chapterId: r.chapterId, at })
  }
  await logUsage(sb, { ...logBase, status: done.length ? 'ok' : 'unresolved', students_total: items.length, students_saved: done.length, students_unresolved: items.length - done.length })
  if (done.length) await markChanged(sb, teacherId, { kind: 'progress', studentIds: done.map((d) => d.studentId) })
  return json({
    ok: true, saved: done.length, message: progressSummary(done, notes, skipped) + (ask ? ' ' + ask : ''),
    undo: done.length ? { kind: 'progress', items: undoItems } : null, studentIds: done.map((d) => d.studentId), usage,
  })
}
