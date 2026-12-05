// EQ로봇 연결브릭(돌기·기둥·핀). 모양은 키즈 처음사용자안내서 6쪽·단계별 부품구성 PDF 12쪽 사진, 치수는 프레임 간격 13·돌기(지름 4, 길이 3.5)에 맞춘 추정. 면의 장식 홈은 넣지 않는다.
import { EQ_FRAME_STD as S } from './eq-frame-mesh.js'
import { EQ_BRICK as B } from './eq-brick-shapes.js'
import { EQ_AXLE as A } from './eq-axle-shapes.js'

const W = S.width, R = S.holeR
const AXES = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]
// 축 방향 d 로 눕힌 원기둥(가운데 c)
const rod = (w, r, len, d, c) => {
  const m = w.Manifold.cylinder(len, r, r, S.seg, true)
  return (d[0] ? m.rotate([0, 90, 0]) : d[1] ? m.rotate([90, 0, 0]) : m).translate(c)
}
const peg = (d, face) => ({ pos: d.map((v) => v * (face + B.pegH / 2)), dir: d, len: B.pegH, r: B.pegR })
const pegBody = (w, q) => rod(w, q.r, q.len + 0.4, q.dir, q.pos.map((v, k) => v - q.dir[k] * 0.2))

// n면 돌기: 4면과 6면은 같은 몸통(12.8×12.8, 두께 9.4)이고, 4면은 두께 방향(±z)이 관통 구멍, 6면은 거기에 돌기가 있다(사용자 2026-12-05 "6면 돌기는 4면 돌기에 돌기만 추가된 것").
const KNOB4_T = 9.4
function knob(w, faces) {
  const T = KNOB4_T
  const pegs = AXES.slice(0, faces).map((d) => peg(d, (d[2] ? T : W) / 2))
  const h = (W - 2.9) / Math.SQRT2   // 두께 방향 모서리 4개를 2.9 깎는다(교재의 8각 면, 6면을 45° 돌려 끼워도 초록 프레임에 거의 닿지 않는다)
  let body = w.Manifold.cube([W, W, T], true).intersect(w.Manifold.cube([2 * h, 2 * h, T + 2], true).rotate([0, 0, 45]))
  if (faces === 4) body = body.subtract(rod(w, R, T + 2, [0, 0, 1], [0, 0, 0]))
  body = w.Manifold.union([body, ...pegs.map((q) => pegBody(w, q))])
  return { solid: body, holes: faces === 4 ? [{ pos: [0, 0, 0], dir: [0, 0, 1], len: T, r: R }] : [], pegs }
}
// 기둥: 길이 L 몸통(양 끝 테 지름 8, 가운데 지름 5.6 + 날개 4장) + 양 끝 돌기
function pillar(w, L) {
  const M = w.Manifold, x = [1, 0, 0], pegs = [x, [-1, 0, 0]].map((d) => peg(d, L / 2))
  const body = M.union([
    rod(w, 2.8, L, x, [0, 0, 0]), ...[1, -1].map((d) => rod(w, 4, 2, x, [(d * (L - 2)) / 2, 0, 0])),
    M.cube([L - 2, 7.4, 1.4], true), M.cube([L - 2, 1.4, 7.4], true), ...pegs.map((q) => pegBody(w, q)),
  ])
  return { solid: body, holes: [], pegs }
}
// 기둥연결부: 지름 10·길이 16 통, + 모양 구멍 관통
function sleeve(w) {
  const C = w.CrossSection, L = 16, bore = C.square([A.boreAcross, A.boreArm], true).add(C.square([A.boreArm, A.boreAcross], true))
  const solid = w.Manifold.cylinder(L, 5, 5, S.seg, true).subtract(bore.extrude(L + 2, 0, 0, [1, 1], true)).rotate([90, 0, 0])
  return { solid, holes: [1, -1].map((d) => ({ pos: [0, (d * L) / 4, 0], dir: [0, -d, 0], len: L / 2, r: A.boreAcross / 2 })), pegs: [] }
}
// 프레임 연결핀: 둥근 머리(지름 8, 두께 2) + 갈라진 다리(지름 4, 길이 8) + 끝 걸림턱
function pin(w) {
  const M = w.Manifold, x = [1, 0, 0], L = 8
  let leg = rod(w, 2, L + 0.4, x, [L / 2 - 0.2, 0, 0]).add(M.cylinder(1.6, 2.4, 1.5, S.seg).rotate([0, 90, 0]).translate([L, 0, 0]))
  leg = leg.subtract(M.cube([9, 1.2, 8], true).translate([6.5, 0, 0]))
  return { solid: rod(w, 4, 2, x, [-1, 0, 0]).add(leg), holes: [], pegs: [{ pos: [L / 2, 0, 0], dir: x, len: L, r: 2 }] }
}
// 핀빼기 공구: 왼쪽 둥근 끝(통 구멍) - 가운데 손잡이 판 - 오른쪽 둥근 끝, 윗면에 돌기 2개
function puller(w) {
  const M = w.Manifold, C = w.CrossSection, T = 3.5, y = [0, 1, 0]
  const flat = C.union([C.circle(4.8, S.seg).translate([-19.5, 0]), C.circle(4.8, S.seg).translate([19.5, 0]), C.square([39, 4], true),
    C.hull([C.circle(4.5, S.seg).translate([-8, 0]), C.circle(4.5, S.seg).translate([8, 0])])])
  let body = flat.extrude(T).translate([0, 0, -T / 2]).rotate([-90, 0, 0])
  body = body.add(rod(w, 3.6, 2.4, y, [-19.5, T / 2 + 1, 0])).subtract(rod(w, R, 20, y, [-19.5, 0, 0]))
  const pegs = [6.5, 19.5].map((x) => ({ pos: [x, T / 2 + 1.25, 0], dir: y, len: 2.5, r: 2 }))
  body = M.union([body, ...pegs.map((q) => pegBody(w, q))])
  return { solid: body, holes: [{ pos: [-19.5, 1, 0], dir: [0, -1, 0], len: T + 2, r: R }], pegs }
}

export const EQ_JOINTS = [
  ['6면 돌기', '6면 돌기', (w) => knob(w, 6)],
  ['4면 돌기', '4면 돌기', (w) => knob(w, 4)],
  ['큰 기둥', '큰 기둥(몸통 31)', (w) => pillar(w, 31)],
  ['작은 기둥', '작은 기둥(몸통 23.1)', (w) => pillar(w, 23.1)],   // 23.1 = 구멍 간격 32.5(2.5칸) − 4면 돌기 두께 9.4: 안경 조립도에서 프레임 구멍과 블록 돌기가 맞는 길이
  ['기둥연결부', '기둥 연결부', sleeve],
  ['프레임 연결핀', '프레임 연결핀', pin],
  ['핀빼기 공구', '핀빼기 공구', puller],
]
