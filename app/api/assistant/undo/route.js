// 직전 AI 작업 되돌리기. POST { kind:'attendance', date, items:[{studentId, prev, after}] } | { kind:'course', ids } | { kind:'roster', ids }
// 헤더: Authorization: Bearer <선생님 access_token>. 그 선생님 소유·방금 AI 가 만든 것만 되돌린다(판단은 lib/undo-assistant.mjs).
// 사용 기록 feature 'undo'(한도에 세지 않는다). 이름·원문은 남기지 않는다.
import { kstDate } from '../../../lib/attendance-assistant.mjs'
import { cleanAttendanceUndo, planAttendanceUndo, cleanIds, cleanTimeUndo, planTimeUndo, planCourseUndo, planStudentUndo, undoMessage, MAX_UNDO_ITEMS } from '../../../lib/undo-assistant.mjs'
import { undoProgress } from '../../../lib/progress-assistant.mjs'
import { json, admin, requireTeacher, logUsage, markChanged } from '../../../lib/assistant-server.mjs'

export const dynamic = 'force-dynamic'
export const maxDuration = 60

export async function POST(request) {
  const sb = admin()
  const who = await requireTeacher(sb, request)
  if (who.error) return who.error
  const teacherId = who.teacherId
  let body
  try { body = await request.json() } catch { return json({ error: '잘못된 요청입니다.' }, 400) }
  const done = async (n, label, reasons, kind, studentIds) => {
    await logUsage(sb, { teacher_id: teacherId, feature: 'undo', status: 'ok', students_saved: n })
    if (n > 0) await markChanged(sb, teacherId, { kind, studentIds })
    return json({ ok: true, undone: n, message: undoMessage(label, n, reasons) })
  }
  const bad = () => json({ error: '되돌릴 내용이 올바르지 않아요.' }, 400)
  const fail = () => json({ error: '되돌리지 못했어요. 잠시 뒤 다시 해 주세요.' }, 500)

  const { data: cs, error: cErr } = await sb.from('ivs_courses').select('id, created_at').eq('teacher_id', teacherId)
  if (cErr) return fail()
  const myCourses = new Set((cs || []).map((c) => c.id))

  if (body?.kind === 'attendance') {
    const c = cleanAttendanceUndo(body, kstDate())
    if (c.error) return json({ error: c.error }, 400)
    const ids = c.items.map((i) => i.studentId)
    const { data: ss } = await sb.from('ivs_students').select('id, course_id').in('id', ids)
    const mine = (ss || []).filter((s) => myCourses.has(s.course_id))
    const courseOf = new Map(mine.map((s) => [s.id, s.course_id]))
    const { data: recs } = await sb.from('ivs_records').select('student_id, course_id, data').eq('date', c.date).in('student_id', [...courseOf.keys()])
    const rows = new Map((recs || []).filter((r) => r.course_id === courseOf.get(r.student_id)).map((r) => [r.student_id, r.data || {}]))
    const plan = planAttendanceUndo(c.items, new Set(courseOf.keys()), rows)
    for (const r of plan.restore) {
      const { error } = await sb.from('ivs_records').update({ data: r.data }).eq('student_id', r.studentId).eq('date', c.date).eq('course_id', courseOf.get(r.studentId))
      if (error) return fail()
    }
    if (plan.remove.length) {
      const { error } = await sb.from('ivs_records').delete().eq('date', c.date).in('student_id', plan.remove)
      if (error) return fail()
    }
    return done(plan.restore.length + plan.remove.length, '출석 입력', plan.skipped.map((s) => s.reason), 'attendance', [...plan.restore.map((r) => r.studentId), ...plan.remove])
  }

  if (body?.kind === 'coursetime') {
    const c = cleanTimeUndo(body)
    if (c.error) return json({ error: c.error }, 400)
    const { data: rows } = await sb.from('ivs_courses').select('id, data').eq('teacher_id', teacherId).in('id', c.items.map((i) => i.id))
    const plan = planTimeUndo(c.items, new Map((rows || []).map((r) => [r.id, r.data || {}])))
    for (const r of plan.restore) {
      const { error } = await sb.from('ivs_courses').update({ data: r.data }).eq('id', r.id).eq('teacher_id', teacherId)
      if (error) return fail()
    }
    return done(plan.restore.length, '수업 시간 변경', plan.skipped.map((s) => s.reason), 'coursetime')
  }

  if (body?.kind === 'course') {
    const ids = cleanIds(body.ids, 10)
    if (!ids) return bad()
    const owned = (cs || []).filter((c) => ids.includes(c.id))
    const { data: st } = await sb.from('ivs_students').select('course_id').in('course_id', owned.map((c) => c.id))
    const { data: rc } = await sb.from('ivs_records').select('course_id').in('course_id', owned.map((c) => c.id)).limit(1000)
    const plan = planCourseUndo(ids, owned, new Set((st || []).map((x) => x.course_id)), new Set((rc || []).map((x) => x.course_id)))
    if (plan.remove.length) {
      const { error } = await sb.from('ivs_courses').delete().eq('teacher_id', teacherId).in('id', plan.remove)
      if (error) return fail()
    }
    return done(plan.remove.length, '수업 개설', plan.blocked.map((b) => b.reason), 'course')
  }

  if (body?.kind === 'progress') {   // 진도 체크 되돌리기: 그 차시를 완료에서 빼고 그때 남긴 기록만 지운다(그 뒤 선생님이 바꾼 건 그대로 둔다)
    const raw = Array.isArray(body.items) ? body.items.slice(0, 20) : null
    const str = (v) => typeof v === 'string' && v.length > 0 && v.length < 80
    if (!raw || !raw.length || !raw.every((i) => str(i?.studentId) && str(i?.categoryId) && str(i?.textbookId) && str(i?.chapterId) && Number.isFinite(i?.at))) return bad()
    const { data: ss } = await sb.from('ivs_students').select('id, course_id, data').in('id', raw.map((i) => i.studentId))
    const mine = new Map((ss || []).filter((s) => myCourses.has(s.course_id)).map((s) => [s.id, s.data || {}]))
    let n = 0
    for (const u of raw) {
      const data = mine.get(u.studentId)
      const next = data && undoProgress(data.robot, u)
      if (!next) continue
      const { error } = await sb.from('ivs_students').update({ data: { ...data, robot: next } }).eq('id', u.studentId)
      if (error) return fail()
      mine.set(u.studentId, { ...data, robot: next }); n++
    }
    return done(n, '진도 체크', n < raw.length ? ['이미 바뀐 차시는 그대로 뒀어요'] : [], 'progress', raw.map((i) => i.studentId))
  }

  if (body?.kind === 'calendar') {   // 달력 설정 되돌리기: 그 뒤에 달력을 또 고쳤으면(현재 값이 AI 가 쓴 값과 다르면) 건드리지 않는다
    if (typeof body.id !== 'string' || !body.after || typeof body.after !== 'object' || (body.prev !== null && typeof body.prev !== 'object')) return bad()
    const { data: row } = await sb.from('ivs_school_calendars').select('id, data').eq('id', body.id).eq('teacher_id', teacherId).maybeSingle()
    if (!row) return bad()
    if (JSON.stringify(row.data) !== JSON.stringify(body.after)) return done(0, '달력 설정', ['그 뒤에 달력을 또 고쳐서'], 'calendar')
    const { error } = body.prev === null
      ? await sb.from('ivs_school_calendars').delete().eq('id', row.id).eq('teacher_id', teacherId)
      : await sb.from('ivs_school_calendars').update({ data: body.prev }).eq('id', row.id).eq('teacher_id', teacherId)
    if (error) return fail()
    return done(1, '달력 설정', [], 'calendar')
  }

  if (body?.kind === 'roster') {
    const ids = cleanIds(body.ids, MAX_UNDO_ITEMS)
    if (!ids) return bad()
    const { data: ss } = await sb.from('ivs_students').select('id, course_id, user_id, created_at').in('id', ids)
    const { data: rc } = await sb.from('ivs_records').select('student_id').in('student_id', ids).limit(1000)
    const plan = planStudentUndo(ids, ss || [], myCourses, new Set((rc || []).map((x) => x.student_id)))
    const userOf = new Map((ss || []).map((s) => [s.id, s.user_id]))
    for (const id of plan.remove) {   // student-accounts 의 remove_student 와 같이 로그인 계정까지 지운다
      if (userOf.get(id)) { const { error } = await sb.auth.admin.deleteUser(userOf.get(id)); if (error) return fail() }
      const { error } = await sb.from('ivs_students').delete().eq('id', id)
      if (error) return fail()
    }
    return done(plan.remove.length, '명단 등록(학생)', plan.blocked.map((b) => b.reason), 'roster')
  }
  return bad()
}
