// node scripts/test-assistant-voice-undo.mjs — 호출어·탭/길게 누르기·자동 종료·되돌리기·삭제 경로 없음·경고 기준 (네트워크·DB·마이크 없음)
import assert from 'node:assert/strict'
import { createRequire } from 'node:module'
import { readFileSync } from 'node:fs'
import { buildRoster, buildPrompt, bigChangeNote, bigCourseNote, BIG_NOTE } from '../app/lib/attendance-assistant.mjs'
import { cleanAttendanceUndo, planAttendanceUndo, planCourseUndo, planStudentUndo, cleanIds, attendanceUndoItem, UNDO_WINDOW_MS } from '../app/lib/undo-assistant.mjs'
const W = createRequire(import.meta.url)('../public/assistant-wake.js')

let pass = 0
const t = (name, fn) => Promise.resolve(fn()).then(() => { pass++; console.log('ok  ', name) }, (e) => { console.error('FAIL', name, e.message); process.exitCode = 1 })
const m = (text, name = '민트') => W.matchWake(text, name)

await t('호출어: 정상·호격·쉼표·띄어쓰기', () => {
  for (const s of ['민트 출석', '민트야 출석', '민트야, 출석', '민트, 출석', '민트님 출석', '민트아 출석', '민트야출석'.replace('야출석', '야 출석')]) assert.deepEqual([m(s).status, m(s).rest], ['command', '출석'], s)
  assert.equal(m('저기 민트야 출석').rest, '출석')
})
await t('호출어: 이름만 = call, 이름 없음 = 무시', () => {
  assert.equal(m('민트야').status, 'call'); assert.equal(m('민트').status, 'call')
  assert.equal(m('출석 체크해 줘').status, 'ignored'); assert.equal(m('오늘 민트 결석').status, 'ignored'); assert.equal(m('민트가 결석').status, 'ignored'); assert.equal(m('').status, 'ignored')
})
await t('호출어: 한 글자 오인식은 3자 이상 이름만 허용, 2자 이하·너무 다른 말은 불허', () => {
  assert.equal(m('민투가 출석', '민트가').status, 'command') // 3자: 민투야→편집거리1(이름 민트가)
  assert.equal(W.matchWake('초코봇 출석', '초코보').status, 'command')
  assert.equal(W.matchWake('모리 출석', '모루').status, 'ignored') // 2자는 정확히만
  assert.equal(W.matchWake('감자탕 출석', '초코보').status, 'ignored')
})
await t('이름 없으면 "비서" 로 부르고, 영문은 대소문자 무시', () => {
  assert.equal(W.matchWake('비서야 출석', '').rest, '출석'); assert.equal(W.matchWake('비서야 출석', null).status, 'command')
  assert.equal(W.matchWake('MINT 출석', 'mint').status, 'command')
})
await t('이름 규칙 위반 거부', () => {
  for (const n of ['', '아홉글자이름입니다아', '민 트', '민트!', '😀', '"민트"', '<민트>', "민'트"]) assert.equal(W.validName(n), null, n)
  assert.equal(W.validName(' 민트1 '), '민트1'); assert.equal(W.validName('Mint'), 'Mint')
})
await t('이름은 서버로 가는 AI 프롬프트에 들어가지 않는다(함수 인자에 이름 자체가 없음 + 소스에 없음)', () => {
  const roster = buildRoster([{ id: 'C', school: '청계초', section: 'A반', students: [{ id: 'S', name: '가', number: 1 }] }])
  const { system, user } = buildPrompt(roster, '출석', '2026-12-16')
  assert.ok(!system.includes('민트') && !user.includes('민트'))
  assert.equal(buildPrompt.length, 3)
  for (const f of ['attendance', 'course', 'roster', 'undo']) assert.ok(!/assistantName|AssistantWake/.test(readFileSync(`app/api/assistant/${f}/route.js`, 'utf8')))
})
await t('되돌리기 말', () => {
  for (const s of ['취소', '방금 거 취소', '방금 거 취소해줘', '되돌려', '되돌려줘', '되돌려 주세요', '없던 걸로', '없던 걸로 해줘', '방금 작업 취소']) assert.ok(W.isUndo(s), s)
  for (const s of ['취소선 긋기', '민수 결석', '출석 취소하고 싶은 학생 있어요']) assert.ok(!W.isUndo(s), s)
})
await t('탭/길게 누르기 구분(0.4초)', () => {
  assert.equal(W.classifyPress(1000, 1300), 'tap'); assert.equal(W.classifyPress(1000, 1400), 'tap'); assert.equal(W.classifyPress(1000, 1401), 'hold')
})
await t('자동 종료 판정: 무음 1.8초·말 없으면 8초·최대 30초', () => {
  assert.equal(W.shouldAutoStop({ sinceStart: 3000, sinceResult: 1000 }), false)
  assert.equal(W.shouldAutoStop({ sinceStart: 5000, sinceResult: 1800 }), true)
  assert.equal(W.shouldAutoStop({ sinceStart: 7000, sinceResult: null }), false)
  assert.equal(W.shouldAutoStop({ sinceStart: 8000, sinceResult: null }), true)
  assert.equal(W.shouldAutoStop({ sinceStart: 30000, sinceResult: 100 }), true)
})

const S1 = '11111111-1111-1111-1111-111111111111', S2 = '22222222-2222-2222-2222-222222222222', OTHER = '99999999-9999-9999-9999-999999999999'
const today = '2026-12-16'
const body = (items) => ({ kind: 'attendance', date: today, items })
const it = (id, prev, after) => ({ studentId: id, prev, after })
const A = (a, r = null, mi = null) => ({ attendance: a, absentReason: r, mission: mi })

await t('출석 되돌리기: 이전 값 복원, 새 행은 삭제, 진도 등 다른 필드 보존', () => {
  const c = cleanAttendanceUndo(body([it(S1, A('present'), A('absent', '감기')), it(S2, null, A('late'))]), today)
  const rows = new Map([[S1, { courseId: 'c', studentId: S1, date: today, attendance: 'absent', absentReason: '감기', robot: { p: 1 } }], [S2, { courseId: 'c', studentId: S2, date: today, attendance: 'late', updatedAt: 1 }]])
  const p = planAttendanceUndo(c.items, new Set([S1, S2]), rows)
  assert.equal(p.restore[0].data.attendance, 'present'); assert.ok(!('absentReason' in p.restore[0].data)); assert.deepEqual(p.restore[0].data.robot, { p: 1 })
  assert.deepEqual(p.remove, [S2])
})
await t('새 행이어도 그 뒤 다른 내용이 생겼으면 삭제하지 않고 필드만 되돌림', () => {
  const c = cleanAttendanceUndo(body([it(S2, null, A('late'))]), today)
  const p = planAttendanceUndo(c.items, new Set([S2]), new Map([[S2, { studentId: S2, attendance: 'late', robot: { p: 2 } }]]))
  assert.equal(p.remove.length, 0); assert.ok(!('attendance' in p.restore[0].data)); assert.deepEqual(p.restore[0].data.robot, { p: 2 })
})
await t('AI 저장 뒤 직접 고친 행·다른 선생님 학생 id·이미 없는 행은 건드리지 않음', () => {
  const c = cleanAttendanceUndo(body([it(S1, A('present'), A('absent')), it(OTHER, A('present'), A('absent')), it(S2, A('present'), A('absent'))]), today)
  const p = planAttendanceUndo(c.items, new Set([S1, S2]), new Map([[S1, { attendance: 'late' }]]))
  assert.deepEqual(p.skipped.map((s) => s.reason).sort(), ['edited_since', 'gone', 'not_yours']); assert.equal(p.restore.length + p.remove.length, 0)
})
await t('되돌리기 입력 검증: 잘못된 id·값·날짜·미래·너무 많음 거부', () => {
  assert.ok(cleanAttendanceUndo(body([it('x', null, A('late'))]), today).error)
  assert.ok(cleanAttendanceUndo(body([it(S1, null, A('hacked'))]), today).error)
  assert.ok(cleanAttendanceUndo({ ...body([it(S1, null, A('late'))]), date: '2026-12-17' }, today).error)
  assert.ok(cleanAttendanceUndo({ ...body([it(S1, null, A('late'))]), date: 'abc' }, today).error)
  assert.ok(cleanAttendanceUndo(body([it(S1, null, { attendance: 'late', absentReason: { a: 1 } })]), today).error)
  assert.ok(cleanAttendanceUndo(body(Array(301).fill(it(S1, null, A('late')))), today).error)
  assert.equal(cleanIds([S1, 'zz'], 10), null); assert.equal(cleanIds([], 10), null)
})
await t('attendanceUndoItem: 기존 행 없으면 prev=null', () => {
  assert.equal(attendanceUndoItem({ studentId: S1 }, { attendance: 'late' }, undefined).prev, null)
  assert.deepEqual(attendanceUndoItem({ studentId: S1 }, { attendance: 'late' }, { attendance: 'present', x: 1 }).prev, A('present'))
})
const now = Date.parse('2026-12-16T05:00:00Z'), iso = (ms) => new Date(now - ms).toISOString()
await t('수업 되돌리기: 최근·소유·기록 없음만, 오래됨/학생 있음/기록 있음/남의 것 거부', () => {
  const owned = [{ id: 'a', created_at: iso(60000) }, { id: 'b', created_at: iso(UNDO_WINDOW_MS + 1000) }, { id: 'c', created_at: iso(1000) }, { id: 'd', created_at: iso(1000) }]
  const p = planCourseUndo(['a', 'b', 'c', 'd', 'zz'], owned, new Set(['c']), new Set(['d']), now)
  assert.deepEqual(p.remove, ['a']); assert.deepEqual(p.blocked.map((x) => x.reason), ['old', 'has_students', 'has_records', 'not_yours'])
})
await t('학생 되돌리기: 최근·소유·출석 기록 없음만', () => {
  const rows = [{ id: 's1', course_id: 'mine', created_at: iso(1000) }, { id: 's2', course_id: 'mine', created_at: iso(UNDO_WINDOW_MS + 5000) }, { id: 's3', course_id: 'mine', created_at: iso(1000) }, { id: 's4', course_id: 'other', created_at: iso(1000) }]
  const p = planStudentUndo(['s1', 's2', 's3', 's4', 's5'], rows, new Set(['mine']), new Set(['s3']), now)
  assert.deepEqual(p.remove, ['s1']); assert.deepEqual(p.blocked.map((x) => x.reason), ['old', 'has_records', 'not_yours', 'not_yours'])
})
await t('삭제 경로 없음: AI 라우트·프롬프트·분류에 delete 가 없고, undo 라우트만 삭제(방금 만든 것 한정)', () => {
  for (const f of ['attendance', 'course', 'roster']) assert.ok(!/\.delete\(|deleteUser|delete from/i.test(readFileSync(`app/api/assistant/${f}/route.js`, 'utf8')), f)
  for (const f of ['attendance-assistant', 'course-assistant', 'roster-assistant']) assert.ok(!/\.delete\(|"delete"|삭제/.test(readFileSync(`app/lib/${f}.mjs`, 'utf8').replace(/\/\/.*$/gm, '')), f)
  const undo = readFileSync('app/api/assistant/undo/route.js', 'utf8')
  assert.ok(/planCourseUndo/.test(undo) && /planStudentUndo/.test(undo))
})
await t('경고 기준: 3명 이상 반 전원 결석·40명 초과·수업 4개 이상', () => {
  const roster = buildRoster([{ id: 'C1', school: 's', section: 'A', students: ['a', 'b', 'c'].map((n, i) => ({ id: 'S' + i, name: n, number: i })) }, { id: 'C2', school: 's', section: 'B', students: [{ id: 'T', name: 'z', number: 1 }] }])
  const ab = (id, cid, a) => ({ studentId: id, courseId: cid, patch: { attendance: a } })
  assert.equal(bigChangeNote([ab('S0', 'C1', 'absent'), ab('S1', 'C1', 'absent'), ab('S2', 'C1', 'absent')], roster), BIG_NOTE)
  assert.equal(bigChangeNote([ab('S0', 'C1', 'absent'), ab('S1', 'C1', 'absent')], roster), '')
  assert.equal(bigChangeNote([ab('T', 'C2', 'absent')], roster), '')   // 1명 반은 해당 없음
  assert.equal(bigChangeNote(Array(41).fill(ab('S0', 'C1', 'present')), roster), BIG_NOTE)
  assert.equal(bigCourseNote(3), ''); assert.equal(bigCourseNote(4), BIG_NOTE)
})
console.log(`\n통과 ${pass}`)
