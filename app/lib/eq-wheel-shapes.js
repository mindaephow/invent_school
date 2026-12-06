// EQ로봇 바퀴·기어·보조바퀴·고무신발·모터축. 모양은 키즈 48모델 제안서 6쪽·부품소개 PPT 사진(image13), 크기는 사진 비율로 잡은 추정. 원판은 눕힌 자세(y 가 축 방향).
import { EQ_FRAME_STD as S } from './eq-frame-mesh.js'
import { EQ_AXLE as A } from './eq-axle-shapes.js'

const R = S.holeR, P = S.pitch
const plus = (C, across, arm) => C.square([across, arm], true).add(C.square([arm, across], true))
const bore = (w) => plus(w.CrossSection, A.boreAcross, A.boreArm)
const polar = (r, deg) => [r * Math.cos((deg * Math.PI) / 180), r * Math.sin((deg * Math.PI) / 180)]
// 평면(u,v) 단면을 두께 t 로 뽑아 y 가 두께인 몸통으로
const up = (shape, t, y = 0) => shape.extrude(t).translate([0, 0, -t / 2]).rotate([-90, 0, 0]).translate([0, y, 0])
const hole = (u, v, len, r) => ({ pos: [u, 0, -v], dir: [0, -1, 0], len, r })
// 가운데 + 구멍, 반지름 at 에 + 구멍 4(0·90…) 와 둥근 구멍 4(45…)
export function pattern(w, at, len) {
  const C = w.CrossSection, cr = [0, 90, 180, 270].map((a) => polar(at, a)), ro = [45, 135, 225, 315].map((a) => polar(at, a))
  return { cut: C.union([bore(w), ...cr.map((p) => bore(w).translate(p)), ...ro.map((p) => C.circle(R, S.seg).translate(p))]),
    holes: [hole(0, 0, len, A.boreAcross / 2), ...cr.map((p) => hole(p[0], p[1], len, A.boreAcross / 2)), ...ro.map((p) => hole(p[0], p[1], len, R))] }
}

// 기어: 모듈 1.3(맞물림 중심거리 26 = 구멍 두 칸), 이 z개
function gear(w, z) {
  const C = w.CrossSection, m = 52 / 40, ro = (m * (z + 2)) / 2, rr = (m * (z - 2.5)) / 2, T = 4, pts = []
  for (let i = 0; i < z; i++) for (const [f, r] of [[0, rr], [0.18, rr], [0.34, ro], [0.62, ro], [0.78, rr]]) pts.push(polar(r, ((i + f) * 360) / z))
  const big = z > 20, p = big ? pattern(w, P, T) : { cut: bore(w), holes: [hole(0, 0, T, A.boreAcross / 2)] }
  return { solid: up(C.ofPolygons([pts]).subtract(p.cut), T), holes: p.holes, pegs: [] }
}
// 바퀴: 검은 타이어(바깥 지름 D, 폭 W) 안에 회색 원판. 원판 = 얇은 판 + 바깥 테
function wheel(w, D, W, spokes) {
  const C = w.CrossSection, ro = D / 2, ri = ro - 5.5, T = 4
  const tire = up(C.circle(ro, 48).subtract(C.circle(ri, 48)), W)
  let web = C.circle(ri + 0.05, 48), p
  if (spokes) {
    // 큰바퀴: 구멍 달린 바깥 띠 + 살 8개 + 가운데 통
    p = pattern(w, 0, T)
    const at = ri - 5.5, cr = [0, 90, 180, 270].map((a) => polar(at, a)), ro4 = [45, 135, 225, 315].map((a) => polar(at, a))
    const windows = C.circle(at - 4, 48).subtract(C.union([C.circle(6, S.seg), ...[0, 45, 90, 135].map((a) => C.square([2 * ri, 2], true).rotate(a + 22.5))]))
    web = web.subtract(C.union([windows, bore(w), ...cr.map((q) => bore(w).translate(q)), ...ro4.map((q) => C.circle(R, S.seg).translate(q))]))
    p.holes = [hole(0, 0, T, A.boreAcross / 2), ...cr.map((q) => hole(q[0], q[1], T, A.boreAcross / 2)), ...ro4.map((q) => hole(q[0], q[1], T, R))]
  } else {
    // 중간바퀴: 구멍 9개 + 가운데 둘레 작은 창 8개
    p = pattern(w, P, T)
    const ring = C.circle(9, 40).subtract(C.circle(5, 40)).subtract(C.union([0, 45, 90, 135].map((a) => C.square([20, 1.6], true).rotate(a))))
    web = web.subtract(p.cut.add(ring))
  }
  const disc = up(web, T).add(up(C.circle(ri + 0.05, 48).subtract(C.circle(ri - 1.6, 48)), W - 3))
  return { solid: tire, holes: p.holes, pegs: [], paint: [['원판', disc, '#8b9096']] }
}
// 보조바퀴(보조바퀴): 지름 27·두께 5 원판, 가운데 둥근 구멍, 앞면 살 무늬 홈
function pulley(w) {
  const C = w.CrossSection, T = 5
  let solid = up(C.circle(13.5, 40).subtract(C.circle(R, S.seg)), T)
  const lines = C.union([20, 90, 140, 200, 270].map((a) => C.square([8, 0.7]).translate([3.5, -0.35]).rotate(a)))
  solid = solid.subtract(up(lines, 1.2, T / 2))
  return { solid, holes: [hole(0, 0, T, R)], pegs: [] }
}
// 고무신발(검은 D자): 지름 27 원의 아래를 잘라낸 모양·두께 8, 가운데 구멍, 평평한 쪽에서 들어온 홈
function cam(w) {
  const C = w.CrossSection, T = 8
  const d = C.circle(13.5, 40).subtract(C.square([30, 10], true).translate([0, -13.5]))
  let solid = up(d.subtract(C.circle(R, S.seg)), T)
  const pocket = C.square([12, 11], true).translate([0, -5]).subtract(C.circle(4.2, S.seg))
  solid = solid.subtract(up(pocket, 3.5, T / 2))
  return { solid, holes: [hole(0, 0, T, R)], pegs: [] }
}
// DC 모터 축: + 단면 축(길이 28), 한쪽으로 치우친 둥근 턱(지름 9, 두께 4)
function motorAxle(w) {
  const M = w.Manifold, L = 28, x = -2
  const shaft = plus(w.CrossSection, A.across, A.arm).extrude(L, 0, 0, [1, 1], true).rotate([0, 90, 0])
  const collar = M.cylinder(4, 4.5, 4.5, S.seg, true).rotate([0, 90, 0]).translate([x, 0, 0])
  const pegs = [[(-L / 2 + x - 2) / 2, x - 2 + L / 2, -1], [(x + 2 + L / 2) / 2, L / 2 - x - 2, 1]].map(([c, len, d]) => ({ pos: [c, 0, 0], dir: [d, 0, 0], len, r: A.across / 2 }))
  return { solid: shaft.add(collar), holes: [], pegs }
}

export const EQ_WHEELS = [
  ['큰바퀴', '큰바퀴(타이어 지름 67·폭 15)', (w) => wheel(w, 67, 15, true), { hex: '#1c1c1e', color: '검정' }],
  ['중간바퀴', '중간바퀴(타이어 지름 52·폭 14)', (w) => wheel(w, 52, 14, false), { hex: '#1c1c1e', color: '검정' }],
  ['큰기어', '큰기어(이 30)', (w) => gear(w, 30)],
  ['작은기어', '작은기어(이 10)', (w) => gear(w, 10)],
  ['보조바퀴', '보조바퀴(지름 27)', pulley],
  ['고무신발', '고무신발(D자 고무)', cam, { hex: '#1c1c1e', color: '검정' }],
  ['DC 모터 축', 'DC모터 축(길이 28)', motorAxle, { hex: '#d8d6cf', color: '흰색' }],
]
