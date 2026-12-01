// node scripts/check-teacher-crosscheck.mjs — 선생님 크로스 체크 검사
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'

const src = readFileSync(new URL('../app/teachers/crosscheck.js', import.meta.url), 'utf8')
const { crossCheck } = await import('data:text/javascript,' + encodeURIComponent(src))
const t = (id, profile = {}, docs = []) => ({ id, name: id, profile: { photo: '', intro: '', schools: [], ...profile }, docs })

const r = crossCheck([
  t('a', { schools: ['2025, 청계초, 로봇', '청계초'], photo: 'p1' }, [{ hash: 'x:1' }, { hash: '' }]),
  t('b', { schools: ['2025년, 청계 초등학교, 로봇반'], photo: 'p2' }, [{ hash: 'x:1' }, { hash: '' }]),
  t('c', { schools: ['2024, 청계초, 로봇', '2025, 청계초, 항공', '2025, 청계중, 로봇'], intro: '짧은 글' }, [{ hash: '' }]),
  t('d', { intro: '짧은 글' }),
])
assert.deepEqual(r.a.map((c) => c.warn), [true, true, false])
assert.match(r.a[0].text, /증명서.*b 선생님/)
assert.match(r.b[1].text, /2025년 청계 초등학교 "로봇반".*a 선생님.*증빙/)
assert.deepEqual(r.c, [])   // 년도·과목·학교 중 하나라도 다르면 겹침이 아니다
assert.deepEqual(r.d, [])
const profileSrc = readFileSync(new URL('../app/teachers/profile.js', import.meta.url), 'utf8')
const { activeDate } = await import('data:text/javascript,' + encodeURIComponent(profileSrc))
const now = Date.parse('2026-12-01T03:00:00Z')
assert.equal(activeDate('2026-12-01', now), '2026-12-01')
assert.equal(activeDate('2025-12-02', now), '2025-12-02')
assert.equal(activeDate('2025-12-01', now), '')   // 1년이 지남
assert.equal(activeDate('2026-12-02', now), '')   // 앞날
assert.equal(activeDate(undefined, now), '')
console.log('ok')
