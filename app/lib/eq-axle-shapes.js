// EQ로봇 축·부싱·고무링. 크기는 부품소개 PPT 실물 사진(image9·image10)을 3구 부싱 구멍 간격 13 으로 재고, 75mm·50mm 는 이름의 길이. 나머지는 추정.
// 축은 x 방향의 + 단면, 부싱·고무링은 y 가 구멍 방향.
import { EQ_FRAME_STD as S } from './eq-frame-mesh.js'

const P = S.pitch
export const EQ_AXLE = { across: 3.9, arm: 1.5, boreAcross: 4.1, boreArm: 1.7, discR: 4.25, t: 3.5, webW: 5.5, webT: 2 }
const A = EQ_AXLE

const plus = (C, across, arm) => C.square([across, arm], true).add(C.square([arm, across], true))
const bore = (w, h) => plus(w.CrossSection, A.boreAcross, A.boreArm).extrude(h, 0, 0, [1, 1], true)
const along = (m) => m.rotate([0, 90, 0]) // z 방향 → x 방향
const hole = (x, len) => ({ pos: [x, 0, 0], dir: [0, -1, 0], len, r: A.boreAcross / 2 })

// 길이 L 축. 길이 구분 홈 marks 개(윗날개에 얕게)
function axle(wasm, L, marks) {
  const M = wasm.Manifold
  let body = along(plus(wasm.CrossSection, A.across, A.arm).extrude(L, 0, 0, [1, 1], true))
  for (let i = 0; i < marks; i++) body = body.subtract(M.cube([1.5, 1.2, 4], true).translate([((i + 0.5) / marks - 0.5) * L, A.across / 2, 0]))
  return { solid: body, holes: [], pegs: [{ pos: [0, 0, 0], dir: [1, 0, 0], len: L, r: A.across / 2 }] }
}
// 25mm 부싱축: 둥근 머리(지름 7.5, 두께 3) + + 단면 축, 전체 25
function headAxle(wasm) {
  const M = wasm.Manifold, L = 25, H = 3
  const head = along(M.cylinder(H, 3.75, 3.75, S.seg, true)).translate([(H - L) / 2, 0, 0])
  const shaft = along(plus(wasm.CrossSection, A.across, A.arm).extrude(L - H + 0.4, 0, 0, [1, 1], true)).translate([(H - 0.4) / 2, 0, 0])
  return { solid: head.add(shaft), holes: [], pegs: [{ pos: [H / 2, 0, 0], dir: [1, 0, 0], len: L - H, r: A.across / 2 }] }
}
// n구 부싱: 간격 13 의 둥근 고리 n개를 얇은 띠로 연결, + 구멍
function bushing(wasm, n) {
  const M = wasm.Manifold, xs = Array.from({ length: n }, (_, i) => (i - (n - 1) / 2) * P)
  let body = M.union(xs.map((x) => M.cylinder(A.t, A.discR, A.discR, S.seg, true).rotate([90, 0, 0]).translate([x, 0, 0])))
  if (n > 1) body = body.add(M.cube([(n - 1) * P, A.webT, A.webW], true))
  body = body.subtract(M.union(xs.map((x) => bore(wasm, A.t + 2).rotate([90, 0, 0]).translate([x, 0, 0]))))
  return { solid: body, holes: xs.map((x) => hole(x, A.t)), pegs: [] }
}
// 축 연결 부싱: 지름 8 통(길이 13) + 가운데 테(지름 10.5), + 구멍 관통, 양 끝에 갈라진 틈
function coupler(wasm) {
  const M = wasm.Manifold, L = 13
  let body = M.cylinder(L, 4, 4, S.seg, true).add(M.cylinder(2.5, 5.25, 5.25, S.seg, true))
  body = body.subtract(bore(wasm, L + 2))
  for (const d of [1, -1]) body = body.subtract(M.cube([12, 1.2, 8], true).rotate([0, 0, d > 0 ? 45 : -45]).translate([0, 0, d * (L / 2)]))
  return { solid: body.rotate([90, 0, 0]), holes: [hole(0, L)], pegs: [] }
}
// 고무링: 검은 반구 모양(지름 9.4, 높이 5), 가운데 구멍
function rubber(wasm) {
  const r = 1.9, R = 4.7, H = 5
  const arc = Array.from({ length: 7 }, (_, i) => { const a = (i / 6) * (Math.PI / 2); return [2.6 + (R - 2.6) * Math.cos(a), 1.2 + (H - 1.2) * Math.sin(a)] })
  const profile = wasm.CrossSection.ofPolygons([[[r, 0], [R - 0.6, 0], [R, 0.6], ...arc, [r, H]]])
  const solid = profile.revolve(S.seg).translate([0, 0, -H / 2]).rotate([-90, 0, 0])
  return { solid, holes: [{ pos: [0, 0, 0], dir: [0, -1, 0], len: H, r }], pegs: [] }
}

// 축은 밝은 회색 — 어두운 부싱과 구분되게(사용자 2026-12-05)
const AXLE_LOOK = { hex: '#c9ced5', color: '밝은 회색' }
export const EQ_AXLES = [
  ['25mm 축(소)', '25mm 축(소)(홈 1)', (w) => axle(w, 25, 1), AXLE_LOOK],
  ['50mm 축(중)', '50mm 축(홈 2)', (w) => axle(w, 50, 2), AXLE_LOOK],
  ['75mm 축(대)', '75mm 축(홈 3)', (w) => axle(w, 75, 3), AXLE_LOOK],
  ['25mm 부싱축', '25mm 부싱축(부싱축)', headAxle, AXLE_LOOK],
  ['1구 부싱', '1구 부싱', (w) => bushing(w, 1)],
  ['2구 부싱', '2구 부싱', (w) => bushing(w, 2)],
  ['3구 부싱', '3구 부싱', (w) => bushing(w, 3)],
  ['축 연결 부싱', '축 연결 부싱', coupler],
]
export const EQ_RUBBER = [['고무링', '고무링', rubber]]
