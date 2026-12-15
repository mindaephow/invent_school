// node scripts/test-assembly-show.mjs — 조립도 띄워줘: 목록 해석·순차 질문·이름 찾기·요청 만료/중복/다른 선생님 (네트워크·DB·화면 없음)
import assert from 'node:assert/strict'
import { createRequire } from 'node:module'
import { readFileSync } from 'node:fs'
const A = createRequire(import.meta.url)('../public/assembly-show.js')
const labelsFn = (chs) => { let n = -1, s = 0; return chs.map((c) => { if (c && c.sub && n >= 0) { s++; return n + '-' + s } n++; s = 0; return String(n) }) }
const cats = [{ id: 'c1', data: { name: '큐보' } }, { id: 'c2', data: { name: 'EQ로봇 키즈' } }, { id: 'c3', data: { name: '메타' } }]
const asm = (id, category, volume, chapter, n) => ({ id, category, volume, chapter, steps: Array.from({ length: n }, () => ({})) })
const assemblies = [asm('cubo-2-battlerobot', '큐보', 2, '배틀로봇', 37), asm('cubo-1-battlerobot', '큐보', 1, '배틀로봇', 29), asm('cubo-3-battlebike', '큐보', 3, '배틀바이크', 35),
  asm('cubo-3-steercar', '큐보', 3, '조향자동차', 45), asm('cubo-3-bighand', '큐보', 3, '빅핸드', 0), asm('eqkids-1-eqk01', 'EQ로봇 키즈', 1, '의자', 13), asm('eqkids-1-eqkchair', 'EQ로봇 키즈', 1, '의자 (18년8월~)', 6)]
const ch = (...t) => t.map((x) => ({ title: x }))
const tbs = [
  { id: 't1', data: { subject: 'robot', category: 'c1', volume: 1, chapters: ch('준비', '배틀로봇') } },
  { id: 't2', data: { subject: 'robot', category: 'c1', volume: 2, chapters: ch('준비', '배틀로봇') } },
  { id: 't3', data: { subject: 'robot', category: 'c1', volume: 3, chapters: ch('준비', '조향자동차', '배틀바이크', '빅핸드', '미등록로봇') } },
  { id: 't4', data: { subject: 'robot', category: 'c2', volume: 1, chapters: ch('의자', '의자 (18년8월~)') } },
  { id: 't5', data: { subject: 'goldberg', category: 'c1', volume: 1, chapters: ch('중력') } },
]
const cat = A.buildCatalog(cats, tbs, assemblies, labelsFn)
let pass = 0
const t = (name, fn) => { try { fn(); pass++; console.log('ok  ', name) } catch (e) { console.error('FAIL', name, e.message); process.exitCode = 1 } }
const turn = (text, draft, asking) => A.showTurn({ text, draft, asking }, cat)

t('목록: 로봇 교재만, 차시 번호·준비 여부', () => {
  assert.ok(!cat.some((e) => e.title === '중력'))
  const b = cat.find((e) => e.id === 'cubo-3-battlebike'); assert.deepEqual([b.brand, b.volume, b.label, b.ready], ['큐보', 3, '2', true])
  assert.equal(cat.find((e) => e.title === '빅핸드').ready, false)       // 단계 0
  assert.equal(cat.find((e) => e.title === '미등록로봇').ready, false)    // 조립도 없음
})
t('의도 말', () => { assert.ok(A.isShowIntent('조립도 띄워줘')); assert.ok(A.isShowIntent('큐보 3권 배틀바이크 조립도 열어줘')); assert.ok(!A.isShowIntent('민수 결석')) })
t('한 번에: 큐보 3권 배틀바이크 → 기기만 묻는다', () => {
  const r = turn('큐보 3권 배틀바이크 띄워줘'); assert.equal(r.asking, 'device'); assert.match(r.message, /큐보 3권 2차시 배틀바이크/)
  const r2 = turn('PC', r.draft, 'device'); assert.deepEqual([r2.done, r2.device, r2.entry.id, r2.step], [true, 'pc', 'cubo-3-battlebike', 1])
})
t('한 번에 전부(기기·번호까지)', () => { const r = turn('큐보 3권 배틀바이크 5번부터 스마트폰으로 조립도 띄워줘'); assert.deepEqual([r.done, r.device, r.step], [true, 'phone', 5]) })
t('번호는 단계 수를 넘지 않는다', () => { assert.equal(turn('큐보 3권 배틀바이크 99번 PC').step, 35) })
t('순차: 분류 → 권 → 차시 번호 → 기기', () => {
  let r = turn('조립도 띄워줘'); assert.equal(r.asking, 'brand'); assert.match(r.message, /큐보 \/ EQ로봇 키즈/); assert.ok(!/메타/.test(r.message))
  r = turn('큐보', r.draft, 'brand'); assert.equal(r.asking, 'volume')
  r = turn('3권', r.draft, 'volume'); assert.equal(r.asking, 'pick'); assert.match(r.message, /1차시 조향자동차 \/ 2차시 배틀바이크/); assert.ok(!/빅핸드/.test(r.message))
  r = turn('1', r.draft, 'pick'); assert.equal(r.asking, 'device'); assert.match(r.message, /조향자동차/)
  r = turn('피씨요', r.draft, 'device'); assert.deepEqual([r.done, r.device], [true, 'pc'])
})
t('짧은 답: 권은 숫자만, 이름만', () => {
  let r = turn('큐보 조립도 띄워줘'); r = turn('3', r.draft, 'volume'); assert.equal(r.asking, 'pick')
  r = turn('배틀바이크', r.draft, 'pick'); assert.equal(r.asking, 'device')
})
t('이름만 말해도 찾는다(조사·띄어쓰기·글자 하나 오인식)', () => {
  assert.match(turn('조향 자동차 띄워줘').message, /조향자동차/)
  assert.match(turn('배틀바이크를 띄워줘').message, /배틀바이크/)
  assert.match(turn('배틀바이그 띄워줘').message, /배틀바이크/)
})
t('이름 모호: 이름이 1권·2권에 있으면 권을 되묻고 답하면 정해진다', () => {
  let r = turn('배틀로봇 띄워줘'); assert.equal(r.asking, 'volume'); assert.match(r.message, /1권 배틀로봇 \/ 큐보 2권 배틀로봇/)
  r = turn('2권', r.draft, 'volume'); assert.equal(r.asking, 'device'); assert.match(r.message, /큐보 2권/)
})
t('이름 모호: 같은 권의 비슷한 이름은 정확한 일치를 우선', () => {
  const r = turn('EQ로봇 키즈 1권 의자 띄워줘'); assert.equal(r.asking, 'device'); assert.match(r.message, /0차시 의자/)
})
t('없는 조립도 거부: 이름·차시', () => {
  const r = turn('큐보 3권 우주선 띄워줘'); assert.equal(r.asking, 'pick'); assert.match(r.message, /몇 차시/)
  assert.match(turn('큐보 3권 9차시 띄워줘').message, /없어요/)
})
t('아직 준비 안 됨: 단계 없음·조립도 없음·준비된 게 없는 분류', () => {
  const r = turn('큐보 3권 빅핸드 띄워줘'); assert.deepEqual([r.unavailable, r.message], [true, '큐보 3권 빅핸드 조립도는 아직 준비 안 됐어요.'])
  assert.equal(turn('미등록로봇 띄워줘').unavailable, true)
  assert.equal(turn('메타 조립도 띄워줘').unavailable, true)
})
t('못 알아듣는 말은 같은 질문을 다시', () => { const r = turn('블라블라', { brand: null }, 'brand'); assert.equal(r.asking, 'brand'); assert.match(r.message, /이해하지 못했어요/) })
t('취소', () => { assert.equal(turn('취소', { brand: '큐보' }, 'volume').cancelled, true); assert.equal(turn('그만', {}, 'pick').cancelled, true) })
t('draft 위조 값은 버린다', () => { const d = A.sanitizeDraft({ brand: 5, volume: -3, device: 'x', step: 9999, entryId: {} }); assert.deepEqual([d.brand, d.volume, d.device, d.step, d.entryId], [null, null, null, 1, null]) })

const now = 1_700_000_000_000
const mk = (o = {}) => A.makeRequest({ assemblyId: 'cubo-3-battlebike', step: 1, teacherId: 'T1', now, reqId: 'r1', ...o })
t('요청 만들기: 모양·단계 검증', () => {
  assert.ok(mk()); assert.equal(mk({ assemblyId: '../x' }), null); assert.equal(mk({ assemblyId: 'a b' }), null); assert.equal(mk({ step: 0 }), null); assert.equal(mk({ step: 1.5 }), null); assert.equal(mk({ step: 999 }), null); assert.equal(mk({ reqId: '' }), null)
})
t('요청 읽기: 정상·만료·중복·다른 선생님·위조', () => {
  const data = { displayRequest: mk() }
  const pk = (d, o = {}) => A.pickRequest(d, { teacherId: 'T1', now: now + 1000, ...o })
  assert.equal(pk(data).assemblyId, 'cubo-3-battlebike')
  assert.equal(pk(data, { now: now + A.REQUEST_TTL_MS + 1 }), null)       // 만료
  assert.ok(pk(data, { now: now + A.REQUEST_TTL_MS - 1 }))
  assert.equal(pk(data, { seenId: 'r1' }), null)                            // 이미 실행
  assert.equal(pk(data, { teacherId: 'T2' }), null)                         // 다른 선생님
  assert.equal(pk({ displayRequest: { ...data.displayRequest, assemblyId: 'javascript:alert(1)' } }), null)
  assert.equal(pk({ displayRequest: { ...data.displayRequest, issuedAt: now + 10 * 60000 } }), null)
  assert.equal(pk({}), null); assert.equal(pk(null), null)
  assert.ok(pk({ displayRequest: { ...data.displayRequest, id: 'r2' } }, { seenId: 'r1' }))   // 새 요청은 실행
})
t('받는 PC 확인 시각', () => {
  assert.equal(A.receiverActive({ displayReceiverAt: now - 10000 }, now), true); assert.equal(A.receiverActive({ displayReceiverAt: now - 60000 }, now), false); assert.equal(A.receiverActive({}, now), false)
  assert.equal(A.shouldTouchReceiver({ displayReceiverAt: now - 3000 }, now), false); assert.equal(A.shouldTouchReceiver({ displayReceiverAt: now - 20000 }, now), true); assert.equal(A.shouldTouchReceiver({}, now), true)
})
t('딥링크 주소', () => { assert.equal(A.deepLink('cubo-3-battlebike', 3), 'design.html?subject=robot&asm=cubo-3-battlebike&step=3'); assert.match(A.deepLink('x', 0), /step=1$/) })
t('실제 조립도 파일: id 가 전부 id 모양에 맞는다', () => {
  const w = {}; new Function('window', readFileSync(new URL('../public/design-assemblies.js', import.meta.url), 'utf8'))(w)
  assert.ok(w.IVS_ASSEMBLIES.length > 30); for (const a of w.IVS_ASSEMBLIES) assert.ok(A.validId(a.id), a.id)
})
console.log(`${pass} passed`)
