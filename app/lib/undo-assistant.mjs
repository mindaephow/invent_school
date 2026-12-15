// AI 작업 되돌리기: 순수 판단 함수(DB 는 app/api/assistant/undo/route.js 가 읽고 쓴다) → scripts/test-assistant-undo.mjs 로 시험.
// AI 경로에서 허용되는 삭제는 "방금 AI 가 만든 것"의 되돌리기뿐이다(일반 AI 요청에는 삭제 경로가 없다).
import CT from '../../public/course-time.js'
import { ATT, REASON_MAX, MEMO_MAX, validDate } from './attendance-assistant.mjs'

export const UNDO_WINDOW_MS = 30 * 60 * 1000   // 이 시간 안에 만들어진 수업·학생만 되돌린다
export const MAX_UNDO_ITEMS = 300
const FIELDS = ['attendance', 'absentReason', 'mission']
const BASE_KEYS = ['courseId', 'studentId', 'date', 'updatedAt', ...FIELDS]
const isId = (s) => typeof s === 'string' && /^[0-9a-f-]{36}$/i.test(s)
const val = (v, max) => (v == null ? null : typeof v === 'string' ? v.slice(0, max) : undefined)

// ---- 출석체크: 서버가 응답에 담는 되돌리기 값 ----
const pick = (d) => ({ attendance: d?.attendance ?? null, absentReason: d?.absentReason ?? null, mission: d?.mission ?? null })
export const attendanceUndoItem = (item, savedData, existing) => ({
  studentId: item.studentId, prev: existing ? pick(existing) : null, after: pick(savedData),
})

// 브라우저가 돌려보낸 값 검증(허용된 필드·형식만). 반환 {items} | {error}
export function cleanAttendanceUndo(body, today) {
  if (!validDate(body?.date) || body.date > today) return { error: '날짜가 올바르지 않아요.' }
  if (!Array.isArray(body.items) || !body.items.length || body.items.length > MAX_UNDO_ITEMS) return { error: '되돌릴 내용이 올바르지 않아요.' }
  const clean = (o, nullable) => {
    if (o === null && nullable) return null
    if (!o || typeof o !== 'object') return undefined
    const a = o.attendance == null ? null : ATT.includes(o.attendance) ? o.attendance : undefined
    const r = val(o.absentReason, REASON_MAX), m = val(o.mission, MEMO_MAX)
    return a === undefined || r === undefined || m === undefined ? undefined : { attendance: a, absentReason: r, mission: m }
  }
  const items = []
  for (const it of body.items) {
    if (!isId(it?.studentId)) return { error: '되돌릴 내용이 올바르지 않아요.' }
    const prev = clean(it.prev, true), after = clean(it.after, false)
    if (prev === undefined || after === undefined || !after) return { error: '되돌릴 내용이 올바르지 않아요.' }
    items.push({ studentId: it.studentId, prev, after })
  }
  return { date: body.date, items }
}

// items: 검증된 값, ownedStudents: Set(이 선생님 학생 id), rows: Map(studentId → 그 날짜 행의 data | 없음)
// 반환 {restore:[{studentId, data}], remove:[studentId], skipped:[{studentId, reason}]}
export function planAttendanceUndo(items, ownedStudents, rows) {
  const out = { restore: [], remove: [], skipped: [] }
  for (const it of items) {
    if (!ownedStudents.has(it.studentId)) { out.skipped.push({ studentId: it.studentId, reason: 'not_yours' }); continue }
    const cur = rows.get(it.studentId)
    if (!cur) { out.skipped.push({ studentId: it.studentId, reason: 'gone' }); continue }
    const now = pick(cur)
    if (FIELDS.some((f) => now[f] !== it.after[f])) { out.skipped.push({ studentId: it.studentId, reason: 'edited_since' }); continue }   // AI 저장 뒤 직접 고쳤으면 건드리지 않는다
    const data = { ...cur }
    FIELDS.forEach((f) => { const v = it.prev ? it.prev[f] : null; if (v == null) delete data[f]; else data[f] = v })
    if (!it.prev && Object.keys(data).every((k) => BASE_KEYS.includes(k))) out.remove.push(it.studentId)   // AI 가 새로 만든 행이고 다른 내용이 없다
    else out.restore.push({ studentId: it.studentId, data })
  }
  return out
}

// ---- 수업·학생(방금 새로 만든 것) ----
const recent = (createdAt, now) => { const t = Date.parse(createdAt); return !isNaN(t) && now - t >= 0 && now - t <= UNDO_WINDOW_MS }
export const cleanIds = (ids, max) => (Array.isArray(ids) && ids.length && ids.length <= max && ids.every(isId) ? [...new Set(ids)] : null)

// owned: [{id, created_at}] (이 선생님 수업만), hasStudents/hasRecords: Set(course id)
export function planCourseUndo(ids, owned, hasStudents, hasRecords, now = Date.now()) {
  const byId = new Map(owned.map((c) => [c.id, c]))
  const out = { remove: [], blocked: [] }
  for (const id of ids) {
    const c = byId.get(id)
    if (!c) out.blocked.push({ id, reason: 'not_yours' })
    else if (!recent(c.created_at, now)) out.blocked.push({ id, reason: 'old' })
    else if (hasStudents.has(id)) out.blocked.push({ id, reason: 'has_students' })
    else if (hasRecords.has(id)) out.blocked.push({ id, reason: 'has_records' })
    else out.remove.push(id)
  }
  return out
}

// rows: [{id, course_id, created_at}] (조회된 학생), ownedCourses: Set(이 선생님 수업 id), hasRecords: Set(student id)
export function planStudentUndo(ids, rows, ownedCourses, hasRecords, now = Date.now()) {
  const byId = new Map(rows.map((s) => [s.id, s]))
  const out = { remove: [], blocked: [] }
  for (const id of ids) {
    const s = byId.get(id)
    if (!s || !ownedCourses.has(s.course_id)) out.blocked.push({ id, reason: 'not_yours' })
    else if (!recent(s.created_at, now)) out.blocked.push({ id, reason: 'old' })
    else if (hasRecords.has(id)) out.blocked.push({ id, reason: 'has_records' })
    else out.remove.push(id)
  }
  return out
}

const WHY = { not_yours: '내 것이 아니라서', old: '만든 지 오래돼서', has_students: '학생이 있어서', has_records: '출석 기록이 있어서', edited_since: '그 뒤 직접 고쳐서', gone: '이미 없어서' }
export function undoMessage(label, done, reasons) {
  const why = [...new Set(reasons.map((r) => WHY[r] || r))]
  if (!done) return `되돌리지 못했어요${why.length ? ' (' + why.join(', ') + ')' : ''}. 직접 고쳐 주세요.`
  return `${label} ${done}건 되돌렸어요.` + (why.length ? ` 일부는 ${why.join(', ')} 그대로 뒀어요.` : '')
}

// ---- 수업 시간 변경(기존 수업의 startTime·endTime 만 이전 값으로) ----
const cleanTm = (o, nullable) => {
  if (o === null && nullable) return null
  return o && typeof o === 'object' && CT.validateTimes(o.startTime, o.endTime).ok ? { startTime: o.startTime, endTime: o.endTime } : undefined
}
export function cleanTimeUndo(body) {
  if (!Array.isArray(body?.items) || !body.items.length || body.items.length > 10) return { error: '되돌릴 내용이 올바르지 않아요.' }
  const items = []
  for (const it of body.items) {
    const prev = cleanTm(it?.prev, true), after = cleanTm(it?.after, false)
    if (!isId(it?.id) || prev === undefined || !after) return { error: '되돌릴 내용이 올바르지 않아요.' }
    items.push({ id: it.id, prev, after })
  }
  return { items }
}
// owned: Map(수업 id → data) — 이 선생님 수업만. 지금 값이 AI 가 넣은 값 그대로일 때만 되돌린다(그 뒤 직접 고쳤으면 건드리지 않음).
export function planTimeUndo(items, owned) {
  const out = { restore: [], skipped: [] }
  for (const it of items) {
    const cur = owned.get(it.id)
    if (!cur) { out.skipped.push({ id: it.id, reason: 'not_yours' }); continue }
    if (cur.startTime !== it.after.startTime || cur.endTime !== it.after.endTime) { out.skipped.push({ id: it.id, reason: 'edited_since' }); continue }
    const data = { ...cur }
    if (it.prev) { data.startTime = it.prev.startTime; data.endTime = it.prev.endTime } else { delete data.startTime; delete data.endTime }
    out.restore.push({ id: it.id, data })
  }
  return out
}
