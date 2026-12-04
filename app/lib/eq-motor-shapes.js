// EQ로봇 모터 관련 부품·캐터필러. DC모터는 부품소개 PPT 실물 사진(image27·28)·단계별 부품구성 PDF 7쪽, 리모컨·연결선은 키즈 48모델 제안서 6쪽,
// 건전지 박스는 키즈 처음사용자안내서 10쪽, 캐터필러는 단계별 부품구성 PDF 13쪽 사진. 크기는 모두 추정(DC모터 길이 4칸·높이 2칸만 사진 속 돌기 간격으로 읽음).
import { EQ_FRAME_STD as S } from './eq-frame-mesh.js'
import { EQ_BRICK as B } from './eq-brick-shapes.js'
import { EQ_AXLE as A } from './eq-axle-shapes.js'
import { pattern } from './eq-wheel-shapes.js'

const R = S.holeR
const box = (w, sx, sy, sz, x = 0, y = 0, z = 0) => w.Manifold.cube([sx, sy, sz], true).translate([x, y, z])
const rod = (w, r, len, d, c, seg = S.seg) => {
  const m = w.Manifold.cylinder(len, r, r, seg, true)
  return (d[0] ? m.rotate([0, 90, 0]) : d[1] ? m.rotate([90, 0, 0]) : m).translate(c)
}
const join = (w, list) => w.Manifold.union(list)
const bore = (w, len) => w.CrossSection.square([A.boreAcross, A.boreArm], true).add(w.CrossSection.square([A.boreArm, A.boreAcross], true)).extrude(len, 0, 0, [1, 1], true)

// DC모터 52×26×38. 위: 창 + 돌기 4, 앞뒤(±z): x=13 축 구멍 통 + 돌기 2, 양 끝(±x): 돌기 4, -x 끝에서 빨강·검정 전선 + 2핀 커넥터
function dcMotor(w) {
  const L = 52, H = 26, W = 38, pegs = []
  const peg = (pos, dir) => pegs.push({ pos: pos.map((v, k) => v + (dir[k] * B.pegH) / 2), dir, len: B.pegH, r: B.pegR })
  for (const x of [-6.5, 6.5]) for (const z of [-13, 13]) peg([x, H / 2, z], [0, 1, 0])
  for (const x of [-13, 0]) for (const d of [1, -1]) peg([x, 0, d * W / 2], [0, 0, d])
  for (const d of [1, -1]) for (const y of [-6.5, 6.5]) for (const z of [-13, 13]) peg([d * L / 2, y, z], [d, 0, 0])
  let body = box(w, L, H, W).subtract(box(w, 11, 6, 18, 0, H / 2, 0))
  body = join(w, [body, ...[1, -1].map((d) => rod(w, 5, 2.4, [0, 0, 1], [13, 0, d * (W / 2 + 1)])), ...pegs.map((q) => rod(w, q.r, q.len + 0.4, q.dir, q.pos.map((v, k) => v - q.dir[k] * 0.2)))])
  body = body.subtract(join(w, [1, -1].map((d) => bore(w, 18).translate([13, 0, d * (W / 2 + 2.4 - 8)]))))
  const x0 = -L / 2, wire = (z) => rod(w, 0.7, 14, [1, 0, 0], [x0 - 6.6, -2, z], 8)
  const plug = box(w, 14, 2.8, 5.2, x0 - 20, -2, 0).subtract(join(w, [-1.27, 1.27].map((z) => box(w, 16, 1.6, 1.6, x0 - 20, -2, z))))
  const holes = [1, -1].map((d) => ({ pos: [13, 0, d * (W / 2 - 1.6)], dir: [0, 0, -d], len: 8, r: A.boreAcross / 2, through: false }))
  return { solid: body, holes, pegs, paint: [['창', box(w, 11, 1, 18, 0, H / 2 - 2.5, 0), '#b9b6ac'], ['전선_빨강', wire(-1.27), '#d62828'], ['전선_검정', wire(1.27), '#151515'], ['커넥터', plug, '#232327']] }
}

// 유선리모컨: 위 조종판(52×52) + 아래 건전지통(40×74), 두께 20. 빨간 몸통, 손잡이 스위치 2개
function remote(w) {
  const T = 20, C = w.CrossSection
  const head = C.square([52, 52], true).offset(-3, 'Miter').offset(3, 'Round', 2, S.seg).translate([0, 36])
  const grip = C.square([40, 76], true).offset(-3, 'Miter').offset(3, 'Round', 2, S.seg).translate([0, -26])
  const up = (s, t, y) => s.extrude(t).rotate([-90, 0, 0]).translate([0, y, 0])
  const body = up(head.add(grip), T, -T / 2)
  const board = box(w, 44, 1.2, 40, 0, T / 2 + 0.5, -38)
  const bases = join(w, [-12, 12].map((x) => box(w, 11, 5, 13, x, T / 2 + 3.3, -34)))
  const levers = join(w, [-12, 12].map((x) => w.Manifold.cylinder(11, 1.8, 2.6, S.seg).rotate([-90, 0, 0]).translate([x, T / 2 + 5.5, -34])))
  return { solid: body, holes: [], pegs: [], paint: [['조종판', board, '#8e1f24'], ['스위치밑', bases, '#1d1d20'], ['손잡이', levers, '#e0242c']] }
}

// 모터 연결선: 감아 놓은 빨강·검정 전선(타원 고리) + 양 끝 커넥터(검정 2핀 / 빨강)
function cable(w) {
  const loop = (r, y) => w.CrossSection.circle(0.8, 8).translate([r, 0]).revolve(48).rotate([-90, 0, 0]).scale([1.5, 1, 1]).translate([0, y, 0])
  const red = join(w, [loop(18, 0), loop(15.5, 1.1), loop(13, 0), rod(w, 0.8, 20, [1, 0, 0], [32, 0, 3], 8), box(w, 3, 1.6, 6, 22, 0, 1.5)])
  const black = join(w, [loop(16.8, -0.2), loop(14.2, 1.3), loop(19.3, 1), rod(w, 0.8, 20, [1, 0, 0], [32, 0, -3], 8), box(w, 3, 1.6, 6, 22, 0, -1.5)])
  const tie = box(w, 3, 5, 12, 0, 0.5, 23)
  const plugBlack = box(w, 14, 2.8, 5.2, 48, 0, -3), plugRed = box(w, 14, 4, 6, 48, 0, 3.8)
  return { solid: red, holes: [], pegs: [], paint: [['검정선', black, '#151515'], ['묶음', tie, '#151515'], ['검정커넥터', plugBlack, '#232327'], ['빨강커넥터', plugRed, '#d62828']] }
}

// 건전지팩 연결선(별도 구매, 키즈 처음사용자안내서 15쪽 사진): 빨강·검정 두 가닥 + 양 끝 빨강 커넥터. 길이는 실물보다 짧게(150) 보여 준다.
function lead(w) {
  const wire = (dz) => {
    const pts = Array.from({ length: 31 }, (_, i) => { const x = -70 + (i / 30) * 140; return [x, 0, 14 * Math.sin((x / 70) * Math.PI) * (1 - (x / 70) ** 2) + dz] })
    return join(w, pts.slice(1).map((p, i) => w.Manifold.hull([pts[i], p].map((c) => w.Manifold.sphere(0.8, 8).translate(c)))))
  }
  const plugs = join(w, [[-75, 4.6], [75, 4]].map(([x, h]) => box(w, 12, h, 6.4, x, 0, 0)))
  return { solid: wire(0.9), holes: [], pegs: [], paint: [['검정선', wire(-0.9), '#151515'], ['커넥터', plugs, '#d62828']] }
}

// 건전지 박스(AA 4개, 뚜껑형 62×70×18) + 스위치·나사·전선
function battery(w) {
  const body = box(w, 62, 18, 70).subtract(box(w, 62.2, 0.6, 0.8, 0, 9, -22))
  const knob = box(w, 8, 2, 4, -14, 9.8, -29), screw = rod(w, 2.8, 1.4, [0, 1, 0], [4, 9.5, -29])
  const wire = (x) => join(w, [rod(w, 0.8, 12, [0, 0, 1], [x, 2, -40.6], 8), rod(w, 0.8, 30, [1, 0, 0], [x + 14.6, 2, -46], 8)])
  return { solid: body, holes: [], pegs: [], paint: [['스위치', knob, '#4a4a4e'], ['나사', screw, '#b8bcc2'], ['빨강선', wire(12), '#d62828'], ['검정선', wire(8).translate([0, -2, 0]), '#151515']] }
}

// 캐터필러 스프로킷: 둥근 이 14개(바깥 지름 62, 두께 4), 가운데 + 구멍 5·둥근 구멍 4
function sprocket(w) {
  const C = w.CrossSection, T = 4, p = pattern(w, S.pitch, T)
  const teeth = Array.from({ length: 14 }, (_, i) => { const a = (i / 14) * 2 * Math.PI; return C.circle(4.2, S.seg).translate([26.8 * Math.cos(a), 26.8 * Math.sin(a)]) })
  const shape = C.union([C.circle(27, 56), ...teeth]).subtract(p.cut)
  return { solid: shape.extrude(T).translate([0, 0, -T / 2]).rotate([-90, 0, 0]), holes: p.holes, pegs: [] }
}
// 캐터필러 롤러: 지름 27 테 두 장 + 가운데 지름 15 통, 폭 16, 가운데 둥근 구멍
function roller(w) {
  const y = [0, 1, 0], W = 16
  let body = join(w, [rod(w, 7.5, W, y, [0, 0, 0]), ...[1, -1].map((d) => rod(w, 13.5, 3, y, [0, d * (W / 2 - 1.5), 0], 40))])
  body = body.subtract(rod(w, R, W + 2, y, [0, 0, 0]))
  const dimples = [1, -1].flatMap((d) => Array.from({ length: 8 }, (_, i) => { const a = (i / 8) * 2 * Math.PI; return rod(w, 1.2, 1.6, y, [9.8 * Math.cos(a), d * (W / 2), 9.8 * Math.sin(a)], 10) }))
  return { solid: body.subtract(join(w, dimples)), holes: [{ pos: [0, 0, 0], dir: [0, -1, 0], len: W, r: R }], pegs: [] }
}
// 캐터필러 마디: 노란 판(10×2.5×26) + 가운데 구멍, 앞쪽 고리 2개, 뒤쪽 걸이 축
function link(w) {
  const z = [0, 0, 1]
  const plate = box(w, 10, 2.5, 26).subtract(rod(w, R, 6, [0, 1, 0], [0, 0, 0]))
  const eyes = [-8, 8].map((k) => join(w, [box(w, 4, 2.5, 4, 6.6, 0, k), rod(w, 2.2, 4, z, [9, 0, k])]).subtract(rod(w, 1.1, 8, z, [9, 0, k])))
  const arms = [-11.5, 11.5].map((k) => box(w, 5, 2.5, 3, -7, 0, k))
  const solid = join(w, [plate, ...eyes, ...arms, rod(w, 1, 24, z, [-9, 0, 0], 10)])
  return { solid, holes: [{ pos: [0, 0, 0], dir: [0, -1, 0], len: 2.5, r: R }], pegs: [] }
}

const red = { hex: '#d92128', color: '빨강' }
export const EQ_MOTORS = [
  ['DC모터', 'DC모터(52×26×38)', dcMotor, { hex: '#555c66', color: '회색' }],
  ['유선리모컨', '유선리모컨', remote, red],
  ['모터 연결선', '모터 연결선', cable, red],
  ['건전지팩 연결선', '건전지팩 연결선', lead, red],
  ['건전지 박스', '건전지 박스(AA 4개)', battery, { hex: '#202023', color: '검정' }],
  ['캐터필러 스프로킷', '캐터필러 스프로킷(이 14)', sprocket, { hex: '#5c6166', color: '회색' }],
  ['캐터필러 롤러', '캐터필러 롤러', roller, { hex: '#5c6166', color: '회색' }],
  ['캐터필러 마디', '캐터필러 마디', link, { hex: '#f8dc12', color: '노랑' }],
]
