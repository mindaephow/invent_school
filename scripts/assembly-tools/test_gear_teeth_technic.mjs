// 프로보 테크닉 전용 사본 — test_gear_teeth.mjs 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
// EQ 기어 이빨 겹침 검사 확인: node scripts/assembly-tools/test_gear_teeth_technic.mjs
import fs from 'node:fs'
import assert from 'node:assert'
const window = {}
new Function('window', fs.readFileSync(new URL('../../public/design-collision.js', import.meta.url), 'utf-8'))(window)
const C = window.IVS_COLLISION
const big = C.coreBoxes('큰기어', [41.5, 4, 41.6]), small = C.coreBoxes('작은기어', [15.2, 4, 15.6])
const turn = (deg) => ({ x: 0, y: Math.sin((deg * Math.PI) / 360), z: 0, w: Math.cos((deg * Math.PI) / 360) })
const hit = (a, ax, ad, b, bx, bd) => C.boxesOverlap(a, { x: ax, y: 0, z: 0 }, turn(ad), b, { x: bx, y: 0, z: 0 }, turn(bd), 0.05)
assert(hit(big, -19.5, 0, big, 19.5, 0), '큰-큰 마주 찌름은 겹침')
assert(hit(big, 19.5, 0, small, 45.5, 0), '큰-작은 마주 찌름은 겹침')
assert(!hit(big, -19.5, 0, big, 19.5, 90), '큰-큰 엇갈림은 정상')
assert(!hit(big, 19.5, 90, small, 45.5, 0), '큰-작은 엇갈림(오른쪽)은 정상')
assert(!hit(small, -45.5, 90, big, -19.5, 0), '큰-작은 엇갈림(왼쪽)은 정상')
console.log('기어 이빨 겹침 검사 통과')
