// EQ로봇교실 메인보드(건전지 분리형·일체형 LCD)·서보모터·건전지 케이스·리모컨. make-eq-parts.mjs 가 읽는다(EQ_BOARDS).
// 근거(전부 사진에서 읽은 추정 — 치수는 책에 없다): 교재 "단계별 부품구성.pdf" 6쪽(메인보드 소개)·7쪽(모터 제품군)·14쪽(기타 제품군),
// "00-부품소개_수업PPT.pptx" 8쪽 ppt/media image22·23(분리형 메인보드·건전지 케이스)·image26(리모컨)·image27(모터).
// 치수 추정법: 일체형 = 사진에서 + 표시가 세로로 1칸(13) 간격이고 가로세로비 0.62 → 5×8칸(64.8×103.8). 분리형 보드 51.8 = 4칸, 건전지 케이스 2개 = AA 2개씩 31 폭, 합쳐 62
// (건전지 박스(AA 4개) 62×70 과 같은 값). 리모컨 105×61 = PDF 14쪽에서 적외선(IR)센서(38)와 나란히 비교. 서보모터 몸통 = DC모터와 사진 속 모양·돌기 배열이 같아 52×26×38 로 같게 둠.
import { EQ_FRAME_STD as S } from './eq-frame-mesh.js'
import { EQ_BRICK as B } from './eq-brick-shapes.js'
import { EQ_AXLE as A } from './eq-axle-shapes.js'
import { eqLead } from './eq-sensor-lead.js'

const plus = (C, across, arm) => C.square([across, arm], true).add(C.square([arm, across], true))
const rrect = (w, sx, sz, r) => w.CrossSection.square([sx, sz], true).offset(-r, 'Miter').offset(r, 'Round', 2, S.seg)
// 평면(u,v) → x=u, z=-v, 두께는 y0 ~ y0+t
const ext = (shape, t, y0 = 0) => shape.extrude(t).rotate([-90, 0, 0]).translate([0, y0, 0])
const vcyl = (w, r, y0, y1, x, z, seg = S.seg) => w.Manifold.cylinder(y1 - y0, r, r, seg).rotate([-90, 0, 0]).translate([x, y0, z])
const bx = (w, x0, x1, y0, y1, z0, z1) => w.Manifold.cube([x1 - x0, y1 - y0, z1 - z0], false).translate([x0, y0, z0])
const box = (w, sx, sy, sz, x = 0, y = 0, z = 0) => w.Manifold.cube([sx, sy, sz], true).translate([x, y, z])
const rod = (w, r, len, d, c, seg = S.seg) => {
  const m = w.Manifold.cylinder(len, r, r, seg, true)
  return (d[0] ? m.rotate([0, 90, 0]) : d[1] ? m.rotate([90, 0, 0]) : m).translate(c)
}
const poly = (w, pts) => { const s = w.CrossSection.ofPolygons([pts]); return s.area() > 0 ? s : w.CrossSection.ofPolygons([[...pts].reverse()]) }
// 바닥의 브릭 돌기 받는 구멍: 칸(13mm) 가운데마다 막힌 구멍(돌기 반지름 2·길이 3.5 → 반지름 2.1·깊이 4). 칸 격자 xs×zs. 교재: 이 부품은 회색 브릭 윗돌기 위에 얹힌다.
const PEG_HOLE = { r: B.pegR + 0.1, deep: 4 }
const cells = (n) => Array.from({ length: n }, (_, i) => (i - (n - 1) / 2) * S.pitch)
function seatHoles(w, nx, nz) {
  const xs = cells(nx), zs = cells(nz), pts = xs.flatMap((x) => zs.map((z) => [x, z]))
  const cut = join(w, pts.map(([x, z]) => vcyl(w, PEG_HOLE.r, -1, PEG_HOLE.deep, x, z)))
  return { cut, holes: pts.map(([x, z]) => ({ pos: [x, PEG_HOLE.deep / 2, z], dir: [0, -1, 0], len: PEG_HOLE.deep, r: PEG_HOLE.r, through: false })) }
}
const join = (w, list) => w.Manifold.union(list)
const asManifold = (t) => { const idx = Uint32Array.from({ length: t.length / 3 }, (_, i) => i); return { getMesh: () => ({ triVerts: idx, vertProperties: t, numProp: 3 }) } }

// 메인보드(건전지 분리형): 빨간 투명 케이스 51.8×12.8×51.8, 위가 열린 얕은 통 + 안의 기판(콘덴서 4·칩·크리스털·딥스위치 2·슬라이드 스위치·핀 헤더·모서리 나사 4). 바닥 4×4칸 돌기 구멍 16개(홀더 위에 얹힘 — 추정, 사진엔 안 보임).
function boardSplit(w) {
  const M = w.Manifold, Wd = 51.8, T = 12.8, rim = 2.4, floor = 5.5, top = floor + 0.7
  let body = ext(rrect(w, Wd, Wd, 2.5), T).subtract(ext(rrect(w, Wd - 2 * rim, Wd - 2 * rim, 1.2), T, floor))
  const corners = [[1, 1], [1, -1], [-1, 1], [-1, -1]].map(([a, b]) => [a * 22.4, b * 22.4])
  body = join(w, [body, ...corners.map(([x, z]) => vcyl(w, 2.4, floor - 0.2, T, x, z))])
  const px = (p) => (p - 182) * 0.142                                   // 사진(365px = 51.8mm) 좌표 → mm
  const pcb = ext(rrect(w, Wd - 2 * rim - 0.6, Wd - 2 * rim - 0.6, 1), 1, floor - 0.3)
  const caps = [[155, 45, 3.4], [215, 45, 3.4], [215, 268, 2.7], [270, 270, 2.7]].map(([a, b, r]) => vcyl(w, r, top - 0.1, top + 4, px(a), px(b)))
  const black = [box(w, 8.4, 1.4, 8.4, px(170), top + 0.6, px(148)), box(w, 4.5, 4.2, 8, px(310), top + 2, px(195))]
  const crystal = box(w, 6.5, 3, 4.2, px(232), top + 1.4, px(165))
  const dips = [215, 280].map((py) => box(w, 8.5, 4, 7, px(50), top + 1.9, px(py)))
  const pins = []
  for (const i of [-1, 0, 1]) for (const j of [-1, 0, 1]) pins.push(box(w, 1, 4, 1, px(45) + i * 2.54, top + 1.9, px(150) + j * 2.54))
  const heads = corners.map(([x, z]) => vcyl(w, 1.6, T - 0.5, T + 0.4, x, z))
  const seat = seatHoles(w, 4, 4)   // 건전지 케이스 위에 얹힘(추정): 바닥 4×4칸
  body = body.subtract(seat.cut)
  return { solid: body, holes: seat.holes, pegs: [], paint: [['기판', pcb, '#8a1018'], ['칩', join(w, black), '#17171a'], ['콘덴서', join(w, caps), '#b8bcc4'], ['크리스털', crystal, '#c9ccd0'], ['딥스위치', join(w, dips), '#d8232a'], ['핀헤더', join(w, pins), '#d6b04a'], ['나사', join(w, heads), '#c4c8ce']] }
}

// 메인보드(일체형 LCD): 노란 몸통 103.8×25.6×64.8(5×8칸). 위: LCD 창(검은 테·초록 화면) + 모터 2핀 소켓 4(LM1·RM1·LM2·RM2) + 둥근 버튼 4(RESET·MODE·RUN·POWER) + USB 빨간 LED,
// 긴 가장자리 양쪽(z ±26)에 + 구멍(축이 끼워지는 곳) 4개씩 = 8, 13mm 간격, 바닥에 8×5칸 돌기 구멍 40개. 사진(560×880px)의 위쪽이 -x, 오른쪽이 -z.
function boardLcd(w) {
  const C = w.CrossSection, L = 103.8, Wd = 64.8, T = 25.6
  const U = (py) => (py - 440) * 0.118, V = (px) => (px - 280) * 0.1157   // 사진 → 평면(u=x, v=-z)
  let body = ext(rrect(w, L, Wd, 3), T)
  const sockets = [[190, 405], [385, 405], [190, 525], [385, 525]].map(([a, b]) => [U(b), V(a)])
  body = body.subtract(join(w, sockets.map(([u, v]) => bx(w, u - 1.75, u + 1.75, T - 1.4, T + 1, -v - 3.2, -v + 3.2))))
  const btns = [[175, 660], [285, 660], [395, 660], [285, 765]].map(([a, b]) => [U(b), V(a)])
  const ring = (u, v) => ext(C.circle(4.1, S.seg).subtract(C.circle(3.2, S.seg)).translate([u, v]), 1.2, T - 0.6)
  body = body.subtract(join(w, btns.map(([u, v]) => ring(u, v))))
  body = join(w, [body, ...btns.map(([u, v]) => vcyl(w, 3.3, T - 1, T + 1, u, -v))])
  const plusHoles = [], cuts = []
  for (const sv of [-1, 1]) for (const u of [-32.5, -19.5, 19.5, 32.5]) {
    const v = sv * 26   // 칸 격자(13 배수)
    cuts.push(ext(plus(C, A.boreAcross, A.boreArm).translate([u, v]), 7, T - 6))
    plusHoles.push({ pos: [u, T - 1.6, -v], dir: [0, -1, 0], len: 6, r: A.boreAcross / 2, through: false })
  }
  body = body.subtract(join(w, cuts))
  const seat = seatHoles(w, 8, 5)   // 집게자동차 20~22번: 회색 브릭 윗돌기 위에 얹힘 → 바닥 8×5칸
  body = body.subtract(seat.cut)
  const bezel = ext(poly(w, [[-40.1, -16.8], [-40.1, 17.9], [-17.7, 17.9], [-10.6, 0.6], [-17.7, -16.8]]), 0.9, T - 0.4)
  const lcd = ext(C.square([15.3, 27.2], true).translate([-27.9, 0.9]), 0.7, T + 0.1)
  const pockets = join(w, sockets.map(([u, v]) => bx(w, u - 1.75, u + 1.75, T - 1.2, T - 0.1, -v - 3.2, -v + 3.2)))
  const led = vcyl(w, 1.5, T - 5.2, T + 0.3, U(795), -V(505))
  return { solid: body, holes: [...plusHoles, ...seat.holes], pegs: [], paint: [['액정테', bezel, '#2a2f3d'], ['액정', lcd, '#6c7a6e'], ['소켓', pockets, '#17171a'], ['USB표시등', led, '#e0242c']] }
}

// 서보모터 52×26×38: 몸통은 DC모터와 같은 모양(위 창 + 돌기 4, 양 끝 돌기 4씩). 앞(+z)에 둥근 테와 +축 출력(왼쪽 x=-13), 돌기는 가운데(0)·오른쪽(13).
// 뒤(-z)는 사진에 안 보여 앞과 같은 자리에 돌기만(추정). 전선은 -x 끝에서 3가닥 + 듀폰 3핀 커넥터. 창의 라벨은 보라색(사진).
function servo(w) {
  const L = 52, H = 26, W = 38, pegs = []
  const peg = (pos, dir) => pegs.push({ pos: pos.map((v, k) => v + (dir[k] * B.pegH) / 2), dir, len: B.pegH, r: B.pegR })
  for (const x of [-6.5, 6.5]) for (const z of [-13, 13]) peg([x, H / 2, z], [0, 1, 0])
  for (const x of [0, 13]) peg([x, 0, W / 2], [0, 0, 1])
  for (const x of [-13, 0, 13]) peg([x, 0, -W / 2], [0, 0, -1])
  for (const d of [1, -1]) for (const y of [-6.5, 6.5]) for (const z of [-13, 13]) peg([d * L / 2, y, z], [d, 0, 0])
  let body = box(w, L, H, W).subtract(box(w, 11, 6, 18, 0, H / 2, 0))
  body = join(w, [body, rod(w, 5, 2.4, [0, 0, 1], [-13, 0, W / 2 + 1]), ...pegs.map((q) => rod(w, q.r, q.len + 0.4, q.dir, q.pos.map((v, k) => v - q.dir[k] * 0.2)))])
  const out = plus(w.CrossSection, A.across, A.arm).translate([-13, 0]).extrude(8.8).translate([0, 0, W / 2 - 3.2]) // z 방향 + 축, 몸통 속 3.2 묻음
  // 출력축 + 연결점(돌기): 고리 면(W/2+2.2) 위로 3.3 나온 부분
  pegs.push({ pos: [-13, 0, W / 2 + 2.2 + 1.65], dir: [0, 0, 1], len: 3.3, r: A.across / 2 })
  const lead = eqLead(w, (mf) => mf.rotate([0, 180, 0]).translate([-L / 2, 0, 0])).map(([n, m, c]) => [n, m instanceof Float32Array ? asManifold(m) : m, c])
  return { solid: body, holes: [], pegs, paint: [['라벨', box(w, 11, 1, 18, 0, H / 2 - 2.5, 0), '#7b2f94'], ['출력축', out, '#e8e4d6'], ...lead] }
}

// 건전지 케이스: 빨간 케이스 2개를 붙인 52×17×65 = 4×5칸(케이스 1개 = 2×5칸 26×65. 교재 6쪽 사진에 두 케이스가 붙은 한 세트, DB 수량 1), 가운데 이음 홈, 위쪽 끝(+z)에 덮개 걸이 홈, 홈에서 검정·빨강 전선 + 단자(케이스마다).
function holder(w) {
  const Wd = 52, T = 17, L = 65, zt = L / 2
  let body = ext(rrect(w, Wd, L, 2), T)
  body = body.subtract(bx(w, -0.3, 0.3, T - 1, T + 1, -zt - 1, zt + 1))
  const cx = [-13, 13]
  body = body.subtract(join(w, cx.map((c) => bx(w, c - 6.5, c + 6.5, T - 8, T + 1, zt - 7, zt + 1))))
  const seat = seatHoles(w, 4, 5)   // 무선조종자동차 26~27번: 회색 브릭 윗돌기 위에 얹힘 → 바닥 4×5칸
  body = body.subtract(seat.cut)
  const wire = (x, r, plugR, plugLen) => join(w, [rod(w, 0.7, 14, [0, 0, 1], [x, T - 7.2, zt + 2], 8), rod(w, plugR, plugLen, [0, 0, 1], [x, T - 7.2, zt + 8 - plugLen / 2 + 3], 10)])
  const blacks = join(w, cx.map((c) => wire(c - 4.5, 0.7, 1.7, 6))), reds = join(w, cx.map((c) => wire(c + 4.5, 0.7, 1.3, 5)))
  return { solid: body, holes: seat.holes, pegs: [], paint: [['검정선', blacks, '#151515'], ['빨강선', reds, '#e8363f']] }
}

// 리모컨(무선): 주황 몸통 105×18×61 — 양 끝이 둥글고 위아래 가운데가 볼록. 위: ID·되돌림 둥근 버튼, OK·건전지·1·2·3 작은 버튼, 방향 ▲▼ 검정 4, F1~F6 초록 타원 6. 사진(546×315px)의 위쪽이 -z.
function remote(w) {
  const C = w.CrossSection, T = 18
  const U = (px) => (px - 273) * 0.1923, V = (py) => -(py - 157) * 0.1923
  const bump = (s) => C.hull([C.circle(8.5, S.seg).translate([-11, s * 22]), C.circle(8.5, S.seg).translate([11, s * 22])])
  const body = ext(C.union([rrect(w, 105, 52, 13), bump(1), bump(-1)]), T)
  const at = (list, r) => C.union(list.map(([a, b]) => C.circle(r, S.seg).translate([U(a), V(b)])))
  const round = C.union([at([[155, 65], [395, 65]], 4.2), at([[245, 57], [300, 57], [210, 97], [275, 97], [335, 97]], 2.6)])
  const arrows = C.union([[100, 150], [100, 200], [445, 150], [445, 200]].map(([a, b]) => rrect(w, 10, 8.2, 1.6).translate([U(a), V(b)])))
  const fKeys = C.union([[177, 150], [262, 150], [347, 150], [177, 207], [262, 207], [347, 207]].map(([a, b]) => C.circle(1, S.seg).scale([5.3, 3.1]).translate([U(a), V(b)])))
  return { solid: body, holes: [], pegs: [], paint: [['둥근버튼', ext(round, 1.1, T - 0.3), '#b8a4b2'], ['방향버튼', ext(arrows, 1.6, T - 0.3), '#1f1f25'], ['F버튼', ext(fKeys, 1.2, T - 0.3), '#2fa84f']] }
}

export const EQ_BOARDS = [
  ['메인보드(건전지 분리형)', '메인보드(건전지 분리형) 4×4칸 51.8×12.8×51.8(홀더 위에 얹힘, 추정)', boardSplit, { hex: '#d92128', color: '빨강', t: 12.8 }],
  ['메인보드(일체형 LCD)', '메인보드(일체형 LCD) 5×8칸', boardLcd, { hex: '#f8dc12', color: '노랑', t: 25.6 }],
  ['서보모터', '서보모터 52×26×38', servo, { hex: '#555c66', color: '회색', t: 26 }],
  ['건전지 케이스', '건전지 케이스 4×5칸(AA 4개, 케이스 2개)', holder, { hex: '#d92128', color: '빨강', t: 17 }],
  ['리모컨', '무선 리모컨', remote, { hex: '#f26a21', color: '주황', t: 18 }],
]
