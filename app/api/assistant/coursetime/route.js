// 기존 수업의 시간 등록·수정("청계초 월요일 A반 2시 반부터 3시 반 시간 등록"). AI 를 부르지 않는다(한도에 안 센다).
// POST { text }  헤더: Authorization: Bearer <선생님 access_token>. 그 선생님 수업의 data.startTime·endTime 만 바꾼다(다른 필드·학생·출석 기록 불변, 삭제 없음).
// 사용 기록 feature 'course_time'(이름·원문 제외). 되돌리기는 undo 라우트 kind 'coursetime'.
import { planTimeUpdate, timeSummary } from '../../../lib/course-assistant.mjs'
import { json, admin, requireTeacher, logUsage, markChanged } from '../../../lib/assistant-server.mjs'

export const dynamic = 'force-dynamic'
export const maxDuration = 30

export async function POST(request) {
  const sb = admin()
  const who = await requireTeacher(sb, request)
  if (who.error) return who.error
  const teacherId = who.teacherId
  let body
  try { body = await request.json() } catch { return json({ error: '잘못된 요청입니다.' }, 400) }
  const text = typeof body?.text === 'string' ? body.text.trim() : ''
  if (!text || text.length > 300) return json({ error: '내용을 입력해 주세요.' }, 400)

  const { data: cs, error } = await sb.from('ivs_courses').select('id, data').eq('teacher_id', teacherId)
  if (error) return json({ error: '수업을 불러오지 못했어요.' }, 500)
  const plan = planTimeUpdate(text, cs || [])
  if (plan.error || plan.ask) return json({ ok: true, saved: 0, message: plan.error || plan.ask })

  const byId = new Map((cs || []).map((c) => [c.id, c.data || {}]))
  const undoItems = []
  for (const u of plan.updates) {
    const { error: wErr } = await sb.from('ivs_courses').update({ data: { ...byId.get(u.id), ...u.next } }).eq('id', u.id).eq('teacher_id', teacherId)
    if (wErr) return json({ error: '저장하지 못했어요. 잠시 뒤 다시 해 주세요.' }, 500)
    undoItems.push({ id: u.id, prev: u.prev, after: u.next })
  }
  await logUsage(sb, { teacher_id: teacherId, feature: 'course_time', status: 'ok', input_chars: text.length, students_saved: plan.updates.length })
  if (plan.updates.length) await markChanged(sb, teacherId, { kind: 'coursetime' })
  return json({ ok: true, saved: plan.updates.length, courseIds: plan.updates.map((u) => u.id), message: timeSummary(plan.updates, plan.notes), undo: { kind: 'coursetime', items: undoItems } })
}
