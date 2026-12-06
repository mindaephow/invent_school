// EQ로봇 볼트(소·대)·드라이버·스패너. 모양은 EQ로봇교실 부품소개 PPT 실물 사진(image21 볼트, image15 공구).
// 크기는 모두 추정: 볼트 몸통 지름 4(프레임 구멍에 맞춤), 사진 비율로 머리 지름 7·몸통 길이 8/12, 드라이버 약 110, 스패너 약 70.
import { EQ_FRAME_STD as S } from './eq-frame-mesh.js'

const SEG = S.seg
const rad = (d) => (d * Math.PI) / 180
// y 축 회전체: [반지름, 높이] 점 목록(축 위의 점은 반지름 0)
const lathe = (w, pts, seg = SEG) => w.CrossSection.ofPolygons([pts]).revolve(seg).rotate([-90, 0, 0])
const alongX = (m) => m.rotate([0, 0, -90]) // y 축 → +x

// 볼트: 둥근 냄비머리(+ 홈) y 0~2.8, 몸통은 아래(-y) len, 나사산은 삼각형 비율(큐보 볼트 334·리벳 684)에 맞춰 간격 1.4 의 V 홈
function bolt(w, len) {
  const R = 2, r = 1.6, pitch = 1.4, n = Math.floor((len - 0.5) / pitch)
  const thread = Array.from({ length: n }, (_, i) => { const y = -len + 0.4 + i * pitch; return [[R, y + 0.3], [r, y + 1]] }).flat()
  const shaft = lathe(w, [[0, -len], [r, -len], ...thread, [R, -0.3], [R, 0.1], [0, 0.1]])
  const dome = [[3.5, 0], [3.5, 1.2], [2.9, 2.3], [1.5, 2.8]]
  let head = lathe(w, [[0, 0], ...dome, [0, 2.8]])
  const slot = (a) => w.Manifold.cube([3.8, 2.4, 0.8], true).translate([0, 2.8, 0]).rotate([0, a, 0])
  head = head.subtract(slot(0).add(slot(90)))
  return { solid: head.add(shaft), holes: [], pegs: [{ pos: [0, -len / 2, 0], dir: [0, -1, 0], len, r: R }] }
}

// M4너트: 대변 7 육각(두께 3, 양쪽 모따기), 안쪽 나사선은 볼트와 같은 피치 1.4·삼각 단면(볼트 r 1.6~R 2 + 여유 0.1) — 볼트가 돌려 끼워진다
function nut(w) {
  const R = 2, r = 1.6, c = 0.1, T = 3
  const hex = w.CrossSection.circle(7 / Math.sqrt(3), 6).extrude(T).rotate([-90, 0, 0])
  const round = lathe(w, [[0, 0], [3.5, 0], [4.1, 0.6], [4.1, T - 0.6], [3.5, T], [0, T]])
  const ys = Array.from({ length: 8 }, (_, i) => -0.7 + 0.7 * i)
  const cutter = lathe(w, [[0, ys[0]], ...ys.map((y, i) => [(i % 2 ? r : R) + c, y]), [0, ys[7]]])
  return { solid: hex.intersect(round).subtract(cutter), holes: [{ pos: [0, T / 2, 0], dir: [0, -1, 0], len: T, r: R }], pegs: [] }
}

// 링크볼트: 냄비머리 + 매끈한 목(지름 4, 링크가 돌아가는 부분) + 끝 나사산 4mm. 전체 몸통 길이 len (치수 추정)
function linkBolt(w, len) {
  const R = 2, r = 1.6, pitch = 1.4, tl = 4, n = Math.floor((tl - 0.5) / pitch)
  const thread = Array.from({ length: n }, (_, i) => { const y = -len + 0.4 + i * pitch; return [[R, y + 0.3], [r, y + 1]] }).flat()
  const shaft = lathe(w, [[0, -len], [r, -len], ...thread, [R, -len + tl], [R, 0.1], [0, 0.1]])
  const dome = [[3.5, 0], [3.5, 1.2], [2.9, 2.3], [1.5, 2.8]]
  const head = lathe(w, [[0, 0], ...dome, [0, 2.8]])
  return { solid: head.add(shaft), holes: [], pegs: [{ pos: [0, -len / 2, 0], dir: [0, -1, 0], len, r: R }] }
}

// 조임너트: 대변 7 육각 + 위가 둥근 캡(락너트, 두께 4.5), 안쪽 나사선은 M4너트와 같다 (치수 추정)
function lockNut(w) {
  const R = 2, r = 1.6, c = 0.1, T = 4.5
  const hex = w.CrossSection.circle(7 / Math.sqrt(3), 6).extrude(T).rotate([-90, 0, 0])
  const body = lathe(w, [[0, 0], [3.5, 0], [4.1, 0.6], [4.1, 2.6], [3.5, 3.2], [3.3, 3.6], [2.6, 4.3], [1.8, T], [0, T]])
  const ys = Array.from({ length: 8 }, (_, i) => -0.7 + 0.7 * i)
  const cutter = lathe(w, [[0, ys[0]], ...ys.map((y, i) => [(i % 2 ? r : R) + c, y]), [0, ys[7]]])
  return { solid: hex.intersect(body).subtract(cutter), holes: [{ pos: [0, 2, 0], dir: [0, -1, 0], len: 4, r: R }], pegs: [] }
}

// 스페이서: 파랑 통(바깥 지름 6.5·안 지름 4.4 = 볼트 4 가 통과), 높이만 소 3·대 6(사진 비율)
function spacer(w, h) {
  return { solid: lathe(w, [[2.2, 0], [3.25, 0], [3.25, h], [2.2, h]]), holes: [{ pos: [0, h / 2, 0], dir: [0, -1, 0], len: h, r: 2.2 }], pegs: [] }
}

// 드라이버(축 x): 투명 손잡이(끝에 둥근 꼭지, 세로 홈 8) + 빨강 목 + 쇠 십자 날
function driver(w) {
  let grip = lathe(w, [[0, 0], [3.6, 0], [5.6, 1.6], [6, 4], [5.4, 7], [4.2, 8.5], [6.6, 10.5], [7, 12], [7, 46], [0, 46]])
  for (let i = 0; i < 8; i++) grip = grip.subtract(w.Manifold.cylinder(32, 1, 1, 12).rotate([-90, 0, 0]).translate([7.5, 13, 0]).rotate([0, i * 45, 0]))
  const collar = lathe(w, [[0, 46], [7.3, 46], [7.3, 49], [6.6, 49.5], [7, 50.5], [6.4, 64], [0, 64]])
  let rod = lathe(w, [[0, 64], [1.6, 64], [1.6, 105], [0.35, 110], [0, 110]])
  for (let i = 0; i < 4; i++) rod = rod.subtract(w.Manifold.cube([1.5, 8, 1.5], true).rotate([0, 45, 0]).translate([1.9, 109, 0]).rotate([0, i * 90 + 45, 0]))
  // 몸통에 날 속 가는 심을 넣어 전체 길이가 크기에 나오게 한다(심은 빨강 목·날 안에 숨는다)
  const core = w.Manifold.cylinder(64.6, 0.3, 0.3, 8).rotate([-90, 0, 0]).translate([0, 45, 0])
  return { solid: alongX(grip.add(core)), holes: [], pegs: [], paint: [['빨강목', alongX(collar), '#d3202c'], ['날', alongX(rod), '#b8bcc2']] }
}

// 스패너: 납작한 쇠판(두께 1.8), 왼쪽 6각 고리 → 꺾인 자루 → 오른쪽 6각 구멍 + 벌린 입
function spanner(w) {
  const C = w.CrossSection, T = 1.8
  const circle = (p, r) => C.circle(r, SEG).translate(p)
  const hex = (p, across, a = 0) => C.circle(across / Math.sqrt(3), 6).rotate(a).translate(p)
  const path = [[-30, -4], [-14, -4], [4, 4], [20, 4]]
  const bar = path.slice(1).map((p, i) => C.hull([circle(path[i], 2.7), circle(p, 2.7)]))
  const jawHead = C.hull([circle([22, 4], 4.6), circle([33, 4], 5.8)])
  let shape = C.union([...bar, circle([-30, -4], 6.2), jawHead])
  const mouth = C.square([9, 4.2], true).translate([37.5, 4]).add(circle([33, 4], 2.1)).rotate(0)
  shape = shape.subtract(C.union([hex([-30, -4], 7), hex([24, 4], 5.5, 30), mouth]))
  return { solid: shape.extrude(T).translate([0, 0, -T / 2]).rotate([-90, 0, 0]), holes: [], pegs: [] }
}

const black = { hex: '#53555f', color: '검정', t: 7 }
const blue = { hex: '#2aa3e8', color: '파랑', t: 6.5 }
export const EQ_TOOLS = [
  ['M4×8볼트(소)', 'M4×8볼트(소) 머리 7·몸통 4×8', (w) => bolt(w, 8), black],
  ['M4×12볼트(대)', 'M4×12볼트(대) 머리 7·몸통 4×12', (w) => bolt(w, 12), black],
  ['M4×10 링크볼트', 'M4×10 링크볼트 머리 7·몸통 4×10', (w) => linkBolt(w, 10), black],
  ['조임너트', '조임너트 대변 7·두께 4.5', lockNut, black],
  ['M4너트', 'M4너트 대변 7·두께 3', nut, black],
  ['3mm 스페이서(소)', '3mm 스페이서(소) 지름 6.5·높이 3', (w) => spacer(w, 3), blue],
  ['6mm 스페이서(대)', '6mm 스페이서(대) 지름 6.5·높이 6', (w) => spacer(w, 6), blue],
  ['드라이버', '십자 드라이버', driver, { hex: '#aab4d2', color: '투명', t: 14 }],
  ['스패너', '스패너', spanner, { hex: '#c3c6ca', color: '은색', t: 1.8 }],
]
