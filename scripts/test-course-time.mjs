// node scripts/test-course-time.mjs — 수업 시간·지금 수업·조퇴·시간 되돌리기·알림 판정·음성 지원 판정 (네트워크·DB·마이크·화면 없음)
import assert from 'node:assert/strict'
import { createRequire } from 'node:module'
import { courseTurn, planCourses, planTimeUpdate, courseSummary, isTimeIntent } from '../app/lib/course-assistant.mjs'
import { buildRoster, resolveAi, mergeRecord, leaveSkip, summarize } from '../app/lib/attendance-assistant.mjs'
import { cleanTimeUndo, planTimeUndo } from '../app/lib/undo-assistant.mjs'
const require = createRequire(import.meta.url)
const CT = require('../public/course-time.js')
const W = require('../public/assistant-wake.js')

let pass = 0
const t = (name, fn) => Promise.resolve(fn()).then(() => { pass++; console.log('ok  ', name) }, (e) => { console.error('FAIL', name, e.message); process.exitCode = 1 })
const noAi = async () => { throw new Error('AI 를 부르면 안 되는 턴') }
const kst = (d, hm) => Date.parse(`${d}T${hm}:00+09:00`)
const MON = '2026-12-14', TUE = '2026-12-15'   // 월요일, 화요일
const range = (s) => { const r = CT.findRanges(s); return r.length === 1 && !r[0].error ? `${r[0].start}~${r[0].end}` : r.length ? 'error' : null }

// ---- 시간 표현 해석 ----
await t('시간 표현: 반/한글/24시간/오후/분', () => {
  assert.equal(range('2시 반부터 3시 반'), '14:30~15:30')
  assert.equal(range('두 시 반부터 세 시 반'), '14:30~15:30')
  assert.equal(range('14:30~15:30'), '14:30~15:30')
  assert.equal(range('오후 2시 30분부터 3시 30분'), '14:30~15:30')
  assert.equal(range('2시~3시'), '14:00~15:00')
  assert.equal(range('2시에서 3시까지'), '14:00~15:00')
})
await t('오전/오후 생략: 1~6시 오후, 7~11시 오전, 12시 정오, 13시 이상 24시간', () => {
  assert.equal(range('1시~2시'), '13:00~14:00'); assert.equal(range('6시~7시'), '18:00~19:00')
  assert.equal(range('9시~10시'), '09:00~10:00'); assert.equal(range('11시~12시'), '11:00~12:00')
  assert.equal(range('12시~1시'), '12:00~13:00'); assert.equal(range('15시~16시'), '15:00~16:00')
  assert.equal(range('오전 11시~1시'), '11:00~13:00')
  assert.equal(range('오후 6시~8시'), '18:00~20:00')   // 뒤에 오전/오후가 없으면 앞 시각 뒤로
})
await t('한 시각만: 3시 반 / 15:30', () => { assert.equal(CT.parseOneTime('3시 반'), '15:30'); assert.equal(CT.parseOneTime('15:30'), '15:30'); assert.equal(CT.parseOneTime('조퇴'), null) })
await t('시간 검증: 종료≤시작 거부, 형식, 하루 안', () => {
  assert.equal(range('3시~2시'), 'error'); assert.equal(range('3시~3시'), 'error')
  assert.equal(CT.validateTimes('15:30', '14:30').ok, false); assert.equal(CT.validateTimes('14:30', '14:30').ok, false)
  assert.equal(CT.validateTimes('14:30', '15:30').ok, true)
  assert.equal(CT.validateTimes('14:3', '15:30').ok, false); assert.equal(CT.validateTimes('23:00', '24:00').ok, false); assert.equal(CT.validateTimes('', '').ok, false)
  assert.equal(CT.assignTimes('A반 3시~2시').error != null, true)
})
await t('반별 시간 분리 / 모두 같은 시간 / 여러 개인데 반 없음 → 거부 / 없음', () => {
  assert.deepEqual(CT.assignTimes('A반 2시~3시, B반 3시~4시').times, { A반: { start: '14:00', end: '15:00' }, B반: { start: '15:00', end: '16:00' } })
  assert.deepEqual(CT.assignTimes('A반 B반 2시 반부터 3시 반').times, { A반: { start: '14:30', end: '15:30' }, B반: { start: '14:30', end: '15:30' } })
  assert.deepEqual(CT.assignTimes('2시~3시').times, { '*': { start: '14:00', end: '15:00' } })
  assert.match(CT.assignTimes('2시~3시 그리고 4시~5시').error, /반을 붙여/)
  assert.equal(CT.assignTimes('없음').noTime, true); assert.equal(CT.assignTimes('시간 없이 만들기').noTime, true); assert.deepEqual(CT.assignTimes('로봇과학'), {})
})

// ---- 수업개설 대화 ----
await t('순차 질문: 반 다음에 시간을 묻고, 시간이 들어오면 done + 반별 저장 + 해석 안내', async () => {
  let s = await courseTurn({ text: '수업개설 해줘' }, noAi)
  for (const a of ['청계초', '월요일', '로봇과학', '분기제', 'A반 B반']) s = await courseTurn({ text: a, draft: s.draft, asking: s.asking }, noAi)
  assert.equal(s.asking, 'time'); assert.match(s.message, /없음/)
  const bad = await courseTurn({ text: '글쎄요', draft: s.draft, asking: 'time' }, noAi)
  assert.equal(bad.asking, 'time'); assert.match(bad.message, /이해하지 못했어요/)
  const wrong = await courseTurn({ text: 'A반 3시~2시', draft: s.draft, asking: 'time' }, noAi)
  assert.equal(wrong.asking, 'time'); assert.match(wrong.message, /늦어야/)
  const half = await courseTurn({ text: 'A반 2시~3시', draft: s.draft, asking: 'time' }, noAi)   // B반 시간이 아직 없다 → 되묻는다
  assert.equal(half.asking, 'time'); assert.match(half.message, /A반 14:00~15:00\(으\)로 알아들었어요/)
  const done = await courseTurn({ text: 'B반 3시~4시', draft: half.draft, asking: 'time' }, noAi)
  assert.equal(done.done, true)
  const plan = planCourses(done.draft, [])
  assert.deepEqual(plan.create.map((c) => [c.section, c.startTime, c.endTime]), [['A반', '14:00', '15:00'], ['B반', '15:00', '16:00']])
  assert.equal(courseSummary(done.draft, plan.create, []), '청계초 월요일 로봇과학 A반(14:00~15:00)·B반(15:00~16:00) 개설했어요. 장소·비상연락처는 수업 관리 [수정]에서 넣을 수 있어요.')
})
await t('한 번에 다 말함("A반 2시 반부터 3시 반") → AI 는 시간을 안 읽고 서버가 읽는다, 같은 시간이 각 반에', async () => {
  const ai = async () => ({ school: '청계초', day: '월', name: '로봇과학', term: '분기제', sections: ['A반', 'B반'] })
  const r = await courseTurn({ text: '수업개설 해줘 청계초 월요일 로봇과학 분기제 A반 B반 2시 반부터 3시 반' }, ai)
  assert.equal(r.done, true)
  assert.deepEqual(planCourses(r.draft, []).create.map((c) => c.startTime + c.endTime), ['14:3015:30', '14:3015:30'])
})
await t('"없음"이면 시간 없이 저장(startTime 없음)', async () => {
  const d = { school: '청계초', day: '월', name: '로봇과학', term: '분기제', sections: ['A반'] }
  const r = await courseTurn({ text: '없음', draft: d, asking: 'time' }, noAi)
  assert.equal(r.done, true); const c = planCourses(r.draft, []).create[0]; assert.equal(c.startTime, undefined); assert.equal('endTime' in c, false)
})
await t('브라우저가 돌려보낸 draft 의 이상한 시간은 버린다', async () => {
  const d = { school: '청계초', day: '월', name: '로봇과학', term: '분기제', sections: ['A반'], times: { A반: { start: '16:00', end: '15:00' } } }
  const r = await courseTurn({ text: '시간?', draft: d, asking: 'time' }, noAi)
  assert.equal(r.asking, 'time')
})

// ---- 기존 수업 시간 등록·수정 ----
const row = (id, school, day, section, extra = {}) => ({ id, data: { name: '로봇과학', school, day, section, term: '분기제', ...extra } })
const cs = [row('1', '청계초', '월', 'A반'), row('2', '청계초', '월', 'B반', { startTime: '14:00', endTime: '15:00' }), row('3', '내동초', '월', 'A반')]
await t('시간 등록 의도 판별', () => { assert.equal(isTimeIntent('청계초 월요일 A반 2시 반부터 3시 반 시간 등록'), true); assert.equal(isTimeIntent('수업개설 해줘'), false) })
await t('기존 수업 시간 등록: 한 수업만 맞으면 시간만 바꾼다(이전 값도 돌려줌)', () => {
  const p = planTimeUpdate('청계초 월요일 B반 4시 반부터 5시 반 시간 등록', cs)
  assert.equal(p.updates.length, 1); assert.equal(p.updates[0].id, '2')
  assert.deepEqual(p.updates[0].next, { startTime: '16:30', endTime: '17:30' }); assert.deepEqual(p.updates[0].prev, { startTime: '14:00', endTime: '15:00' })
  assert.deepEqual(Object.keys(p.updates[0].next), ['startTime', 'endTime'])   // 다른 필드는 건드리지 않는다
})
await t('수업이 둘 이상 맞으면 되묻는다 / 못 찾으면 안내 / 시간 못 읽으면 안내', () => {
  assert.match(planTimeUpdate('월요일 A반 2시~3시 시간 등록', cs).ask, /청계초.*내동초|내동초.*청계초/)
  assert.match(planTimeUpdate('청계초 월요일 2시~3시 시간 등록', cs).ask, /어느 수업/)
  assert.match(planTimeUpdate('청계초 화요일 A반 2시~3시 시간 등록', cs).error, /찾지 못/)
  assert.match(planTimeUpdate('청계초 월요일 A반 시간 등록', cs).error, /이해하지 못/)
})
await t('반마다 다른 시간을 한 번에', () => {
  const p = planTimeUpdate('청계초 월요일 A반 2시~3시, B반 3시~4시 시간 등록', cs)
  assert.deepEqual(p.updates.map((u) => [u.id, u.next.startTime]), [['1', '14:00'], ['2', '15:00']])
})
await t('다른 선생님 수업은 목록에 없으므로 찾지 못한다(서버는 teacher_id 로만 읽는다)', () => {
  assert.match(planTimeUpdate('다른초 월요일 A반 2시~3시 시간 등록', []).error, /찾지 못/)
})

// ---- 시간 되돌리기 ----
await t('시간 변경 되돌리기: 이전 값 복원 / 새로 넣은 것은 키 삭제 / 직접 고친 뒤면 건드리지 않음 / 남의 수업', () => {
  const items = [{ id: '11111111-1111-1111-1111-111111111111', prev: { startTime: '14:00', endTime: '15:00' }, after: { startTime: '16:30', endTime: '17:30' } },
    { id: '22222222-2222-2222-2222-222222222222', prev: null, after: { startTime: '14:30', endTime: '15:30' } },
    { id: '33333333-3333-3333-3333-333333333333', prev: null, after: { startTime: '14:30', endTime: '15:30' } },
    { id: '44444444-4444-4444-4444-444444444444', prev: null, after: { startTime: '14:30', endTime: '15:30' } }]
  const c = cleanTimeUndo({ items }); assert.equal(c.error, undefined)
  const owned = new Map([[items[0].id, { name: 'x', startTime: '16:30', endTime: '17:30' }], [items[1].id, { name: 'y', startTime: '14:30', endTime: '15:30' }], [items[2].id, { name: 'z', startTime: '10:00', endTime: '11:00' }]])
  const p = planTimeUndo(c.items, owned)
  assert.deepEqual(p.restore.map((r) => r.data), [{ name: 'x', startTime: '14:00', endTime: '15:00' }, { name: 'y' }])
  assert.deepEqual(p.skipped.map((s) => s.reason), ['edited_since', 'not_yours'])
  assert.ok(cleanTimeUndo({ items: [{ id: 'x', prev: null, after: { startTime: '14:30', endTime: '15:30' } }] }).error)
  assert.ok(cleanTimeUndo({ items: [{ id: items[0].id, prev: null, after: { startTime: '16:00', endTime: '15:00' } }] }).error)
})

// ---- 지금 수업 ----
const cur = (extra) => ({ id: 'c1', school: '청계초', section: 'A반', day: '월', startTime: '14:30', endTime: '15:30', ...extra })
await t('현재 수업: 요일·시간 경계(시작-10분 ~ 종료+10분)', () => {
  const at = (d, hm, courses = [cur()], closed) => CT.currentCourse(courses, kst(d, hm), closed).match.length
  assert.equal(at(MON, '14:20'), 1); assert.equal(at(MON, '14:19'), 0); assert.equal(at(MON, '15:40'), 1); assert.equal(at(MON, '15:41'), 0); assert.equal(at(MON, '15:00'), 1)
  assert.equal(at(TUE, '15:00'), 0)
})
await t('현재 수업: 여러 개 / 시간 없는 수업은 제외하되 안내 / 휴강', () => {
  const two = [cur(), cur({ id: 'c2', school: '내동초' })]
  assert.equal(CT.currentCourse(two, kst(MON, '15:00')).match.length, 2)
  const x = CT.currentCourse([cur({ startTime: undefined, endTime: undefined })], kst(MON, '15:00')); assert.equal(x.match.length, 0); assert.equal(x.noTime.length, 1)
  const cl = CT.currentCourse([cur()], kst(MON, '15:00'), { 청계초: [{ date: MON, reason: '휴업' }] }); assert.equal(cl.match.length, 0); assert.equal(cl.closed.length, 1)
  assert.equal(CT.currentCourse([cur()], kst(MON, '15:00'), { 청계초: [MON] }).match.length, 0)   // 문자열 날짜도
  assert.equal(CT.currentCourse([cur()], kst(MON, '15:00'), { 내동초: [MON] }).match.length, 1)
})
await t('자동 선택: 말하지 않았으면 하나일 때 단일 / 여럿이면 되묻기 / 학교·반·지난 날짜를 말했으면 안 함 / 시간 없는 수업 안내', () => {
  const now = kst(MON, '15:00')
  assert.equal(CT.pickAuto('민수 결석', [cur()], now).mode, 'single')
  assert.equal(CT.pickAuto('민수 결석', [cur(), cur({ id: 'c2', school: '내동초' })], now).mode, 'ask')
  assert.equal(CT.pickAuto('청계초 민수 결석', [cur()], now).mode, 'none'); assert.equal(CT.pickAuto('B반 민수 결석', [cur()], now).mode, 'none')
  assert.equal(CT.pickAuto('어제 민수 결석', [cur()], now).mode, 'none')
  const n = CT.pickAuto('민수 결석', [cur({ startTime: undefined, endTime: undefined })], now); assert.equal(n.mode, 'none'); assert.match(n.note, /시간이 없는 수업/)
  assert.equal(CT.pickAuto('민수 결석', [cur()], kst(TUE, '15:00')).mode, 'none')
  assert.equal(CT.courseLabel(cur()), '청계초 A반(월 14:30~15:30)')
})
await t('서버 시각: 한국 시간 기준 요일·날짜·분', () => {
  assert.deepEqual(CT.kstParts(Date.parse('2026-12-13T16:30:00Z')), { date: '2026-12-14', day: '월', min: 60 * 1 + 30 })   // UTC 일요일 16:30 = KST 월요일 01:30
})

// ---- 조퇴 ----
const roster = buildRoster([{ id: 'course-1', school: '청계초', section: 'A반', students: [{ id: 'st-1', name: '민수', number: 1 }, { id: 'st-2', name: '지아', number: 2 }] }])
const leaveAi = (e) => ({ date: null, entries: [{ student: 'c1s1', attendance: null, early_leave: true, ...e }], rest_present: [], unresolved: [] })
const TODAY = '2026-12-14'
await t('조퇴: 말한 시각 / 시각 없으면 서버의 지금 / 사유 / 출석은 present', () => {
  let r = resolveAi(leaveAi({ leave_time: '3시 반', leave_reason: '아파서' }), roster, TODAY, '14:50')
  assert.equal(r.items[0].leave.time, '15:30')
  let d = mergeRecord(r.items[0], TODAY, null, 1)
  assert.equal(d.attendance, 'present'); assert.equal(d.mission, '15:30 조퇴(아파서)')
  r = resolveAi(leaveAi({}), roster, TODAY, '14:50')
  assert.equal(mergeRecord(r.items[0], TODAY, null, 1).mission, '14:50 조퇴')
  assert.match(summarize(r.items, [], TODAY), /조퇴 1\(14:50\)/)
})
await t('조퇴: 기존 메모 보존·덧붙임, 같은 조퇴 중복 방지', () => {
  const r = resolveAi(leaveAi({ leave_time: '15:30' }), roster, TODAY, '14:50')
  const ex = { attendance: 'present', mission: '로봇 조립 완성', courseId: 'course-1', studentId: 'st-1', date: TODAY, progress: 'x' }
  const d1 = mergeRecord(r.items[0], TODAY, ex, 1)
  assert.equal(d1.mission, '로봇 조립 완성 / 15:30 조퇴'); assert.equal(d1.progress, 'x')
  const d2 = mergeRecord(r.items[0], TODAY, d1, 2); assert.equal(d2.mission, '로봇 조립 완성 / 15:30 조퇴')
})
await t('조퇴 규칙: 이미 결석이면 바꾸지 않고(저장 안 함) / 지각이면 지각 그대로 메모만 / 같이 결석이라 말하면 결석 우선', () => {
  const r = resolveAi(leaveAi({ leave_time: '15:30' }), roster, TODAY, '14:50')
  assert.equal(mergeRecord(r.items[0], TODAY, { attendance: 'absent' }, 1), null); assert.equal(leaveSkip(r.items[0], { attendance: 'absent' }), 'absent')
  const late = mergeRecord(r.items[0], TODAY, { attendance: 'late' }, 1); assert.equal(late.attendance, 'late'); assert.equal(late.mission, '15:30 조퇴')
  const both = resolveAi(leaveAi({ attendance: 'absent', leave_time: '15:30' }), roster, TODAY, '14:50')
  assert.equal(mergeRecord(both.items[0], TODAY, null, 1), null)
  const full = { attendance: 'present', mission: 'x'.repeat(199) }
  assert.equal(leaveSkip(r.items[0], full), 'memo_full')
})
await t('지난 날짜 조퇴는 시각 없이 "조퇴"만', () => {
  const r = resolveAi({ ...leaveAi({}), date: '2026-12-10' }, roster, TODAY, '14:50')
  assert.equal(mergeRecord(r.items[0], '2026-12-10', null, 1).mission, '조퇴')
})

// ---- 먼저 말 걸기 판정 ----
await t('알림: 시작 시각·종료 5분 전, 하루 한 번, 휴강·시간 없음·다른 요일 제외', () => {
  const c = [cur()]
  const at = (d, hm, fired, closed) => CT.dueNotices(c, kst(d, hm), fired, closed).map((n) => n.kind).join()
  assert.equal(at(MON, '14:29'), ''); assert.equal(at(MON, '14:30'), 'start'); assert.equal(at(MON, '14:39'), 'start'); assert.equal(at(MON, '14:40'), '')
  assert.equal(at(MON, '15:24'), ''); assert.equal(at(MON, '15:25'), 'end'); assert.equal(at(MON, '15:29'), 'end'); assert.equal(at(MON, '15:30'), '')
  const n = CT.dueNotices(c, kst(MON, '14:31'))[0]
  assert.match(n.text, /청계초 A반\(월 14:30~15:30\) 출석 체크할까요\?/)
  assert.equal(at(MON, '14:32', [n.key]), '')   // 같은 알림은 하루 한 번
  assert.equal(CT.dueNotices(c, kst('2026-12-21', '14:31'), [n.key]).length, 1)   // 다음 주 월요일은 새 키
  assert.equal(at(MON, '14:31', [], { 청계초: [MON] }), ''); assert.equal(at(TUE, '14:31'), '')
  assert.equal(CT.dueNotices([cur({ startTime: undefined, endTime: undefined })], kst(MON, '14:31')).length, 0)
  assert.match(CT.dueNotices(c, kst(MON, '15:26'))[0].text, /일찍 나간 친구가 있나요\?.*조퇴/)
})

// ---- 음성 지원 판정(안드로이드 크롬만) ----
const UA = {
  androidChrome: 'Mozilla/5.0 (Linux; Android 14; SM-S918N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Mobile Safari/537.36',
  samsung: 'Mozilla/5.0 (Linux; Android 14; SM-S918N) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/25.0 Chrome/121.0.0.0 Mobile Safari/537.36',
  iphoneSafari: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1',
  iphoneChrome: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/126.0.0.0 Mobile/15E148 Safari/604.1',
  ipadDesktop: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15',
  winChrome: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36',
}
await t('음성 지원 판정: 안드로이드 크롬 허용, iPhone·iPad 비지원, 삼성 브라우저 비지원, 데스크톱은 기존대로', () => {
  const v = (ua, hasSR = true, maxTouchPoints = 0) => W.voiceSupport({ ua, hasSR, maxTouchPoints })
  assert.equal(v(UA.androidChrome).supported, true)
  for (const k of ['iphoneSafari', 'iphoneChrome']) { assert.equal(v(UA[k]).supported, false); assert.equal(v(UA[k]).reason, 'ios') }
  assert.equal(v(UA.ipadDesktop, true, 5).reason, 'ios'); assert.equal(v(UA.ipadDesktop, true, 0).supported, true)   // 터치 없는 맥은 데스크톱
  assert.match(v(UA.iphoneSafari).message, /안드로이드 크롬에서만 지원해요\. 글자로 입력해 주세요/)
  assert.equal(v(UA.samsung).supported, false)
  assert.equal(v(UA.winChrome).supported, true); assert.equal(v(UA.winChrome, false).reason, 'no-sr')
})

console.log('통과', pass)
