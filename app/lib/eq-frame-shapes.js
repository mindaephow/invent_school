// EQ로봇교실 파랑 판·노랑·초록 프레임. 칸(13mm) 규격은 eq-frame-mesh.js 의 EQ_FRAME_STD, 모양은 교재 부품소개 PPT 사진(image3·image7)을 읽은 추정.
// 평면 좌표 (u,v) = 위에서 본 가로·세로 → 3D 는 (x=u, z=-v), 두께는 y.
import { EQ_FRAME_STD as S } from './eq-frame-mesh.js'

const P = S.pitch, H = P / 2, T = S.thickness, R = S.holeR, G = S.endGap / 2, HW = H - G
const BOSS = { r: 4.6, h: 1.5, armL: 5.6, armW: 1.4 }, GROOVE_R = 1.6, STEP = 3.5
const rad = (d) => (d * Math.PI) / 180
const dirOf = (a) => [Math.cos(rad(a)), Math.sin(rad(a))]
const add = (p, ...vs) => vs.reduce((q, [v, k]) => [q[0] + v[0] * k, q[1] + v[1] * k], p)

// 구멍 번호 규칙(사용자 2026-12-06 "부품 이름이 2×12 면 번호로 자리를 알 수 있어야"): ① 칸 구멍 = 격자 칸 번호(뒤줄 왼→오 1..m, 다음 줄 m+1.. — 구멍 없는 칸 번호는 비워 둔다)
// ② 네 칸이 만나는 점·큰 구멍 = 칸 번호 다음, 왼→오(같은 열이면 뒤→앞) ③ 돌기(+) 구멍 ④ 테두리 홈 = 맨 마지막. ②~④ 는 위치 순서.
const byPlace = (list, pos = (h) => h.pos) => {
  const s = [...list].sort((a, b) => pos(a)[0] - pos(b)[0]), out = []
  let col = []
  const flush = () => { out.push(...col.sort((a, b) => pos(a)[2] - pos(b)[2])); col = [] }
  for (const h of s) { if (col.length && pos(h)[0] - pos(col[col.length - 1])[0] > 0.5) flush(); col.push(h) }
  flush()
  return out
}
const numbered = (list, from) => list.map((h, i) => ({ ...h, no: from + i }))

// 평면 모양 하나 → manifold 몸통(y 중심) + 연결 구멍 목록
function plate(wasm, { cells, joints = [], notches = [], holes = [], grooves = [], rim = [], block }) {
  const C = wasm.CrossSection, circle = (p, r) => C.circle(r, S.seg).translate(p)
  const square = (c, a) => C.square([P, P], true).rotate(a).translate(c)
  const shapes = cells.map((c) => c.round === undefined ? square(c.p, c.a || 0)
    : C.hull([C.square([H, P], true).translate([-H / 2, 0]).rotate(c.round).translate(c.p), circle(c.p, H)]))
  let body = C.union([...shapes, ...joints.map((pts) => C.hull([pts]))]).offset(-G, 'Miter')
  const cuts = notches.map((n) => circle(n.p, n.r))
  const out = [], cellHoles = []
  const boss = []
  cells.forEach((c, ci) => {
    if (c.t === 'o' || c.t === 'slot') { cuts.push(circle(c.p, R)); cellHoles.push({ pos: [c.p[0], 0, -c.p[1]], dir: [0, -1, 0], r: R, len: T, no: c.no ?? ci + 1 }) }
    if (c.t === 'slot') cuts.push(C.square([P, S.slotW], true).translate([H, 0]).rotate(c.out).translate(c.p))
    if (c.t === 'boss') {
      boss.push(c.p)
      for (const a of [0, 90]) cuts.push(C.square([BOSS.armL, BOSS.armW], true).rotate((c.a || 0) + a).translate(c.p))
    }
  })
  for (const h of holes) { cuts.push(circle(h.p, h.r)); out.push(h) }
  const bossHoles0 = boss.map((p) => ({ pos: [p[0], BOSS.h / 2, -p[1]], dir: [0, -1, 0], r: R, len: T + BOSS.h }))   // 돌기의 + 구멍(축이 끼워진다). id 가 안 밀리게 맨 뒤에 붙인다
  for (const [a, b] of grooves) cuts.push(C.hull([circle(a, GROOVE_R), circle(b, GROOVE_R)]))
  const cut = C.union(cuts)
  body = body.subtract(cut)
  let solid = body.extrude(T).translate([0, 0, -T / 2])
  for (const p of boss) solid = solid.add(circle(p, BOSS.r).subtract(cut).extrude(BOSS.h + 0.01).translate([0, 0, T / 2 - 0.01]))
  const rimHoles0 = rim.map((p) => ({ pos: [p[0], 0, -p[1]], dir: [0, -1, 0], r: R, len: T, notch: true }))   // 테두리 홈(반쪽 구멍, 사용자 2026-12-05). 역시 맨 뒤
  const nBlock = block ?? cells.length
  const mid = byPlace(out.map((h) => ({ pos: [h.p[0], 0, -h.p[1]], dir: [0, -1, 0], r: h.r, len: T })))
  const bossHoles = byPlace(bossHoles0), rimHoles = byPlace(rimHoles0)
  const rest = [...mid, ...bossHoles, ...rimHoles]
  return { solid: solid.rotate([-90, 0, 0]), holes: [...cellHoles.sort((a, b) => a.no - b.no), ...numbered(rest, nBlock + 1)] }
}

// 격자 모양: 칸 목록 [i,j,type,slot방향]. 둘레의 칸 모서리마다 홈, 네 칸이 만나는 점마다 구멍.
function grid(wasm, list, { big, grooves = [] } = {}) {
  const has = new Set(list.map(([i, j]) => i + ',' + j))
  const I = list.map((c) => c[0]), J = list.map((c) => c[1]), i0 = Math.min(...I), m = Math.max(...I) - i0 + 1, j1 = Math.max(...J), rows = j1 - Math.min(...J) + 1
  const cells = list.map(([i, j, t, o, round]) => ({ p: [i * P, j * P], t, out: o, round, no: (j1 - j) * m + (i - i0) + 1 }))
  const verts = new Set(list.flatMap(([i, j]) => [-1, 1].flatMap((a) => [-1, 1].map((b) => (2 * i + a) + ',' + (2 * j + b)))))
  const notches = [], holes = [], rim = []
  for (const key of verts) {
    const [a, b] = key.split(',').map(Number)
    const near = [-1, 1].flatMap((x) => [-1, 1].map((y) => [x, y])).filter(([x, y]) => has.has((a + x) / 2 + ',' + (b + y) / 2))
    const p = [(a / 2) * P, (b / 2) * P]
    if (near.length === 4) { if (!(big && big[0] === a / 2 && big[1] === b / 2)) holes.push({ p, r: R }); continue }
    const s = near.reduce((q, [x, y]) => [q[0] + x, q[1] + y], [0, 0])
    notches.push({ p: [p[0] + Math.sign(s[0]) * G, p[1] + Math.sign(s[1]) * G], r: near.length === 1 ? S.cornerR : S.notchR })
    if (near.length > 1) rim.push(p)   // 한 칸짜리 바깥 귀퉁이(1/4 홈)는 연결점이 아니다
  }
  if (big) holes.push({ p: [big[0] * P, big[1] * P], r: 5 })
  return plate(wasm, { cells, notches, holes, rim, block: m * rows, grooves: grooves.map((g) => g.map(([i, j]) => [i * P, j * P])) })
}

// 직사각 판: 가로 m칸 × 세로 n칸. 좌우 끝 열은 옆으로, (corner='v' 이면) 네 귀퉁이만 위아래로 열린 홈.
function rect(wasm, m, n, { corner = 'h', big } = {}) {
  const list = []
  for (let i = 0; i < m; i++) for (let j = 0; j < n; j++) {
    const end = i === 0 || i === m - 1
    let t = end ? 'slot' : 'o', o = i === 0 ? 180 : 0
    if (end && corner === 'v' && (j === 0 || j === n - 1)) o = j === 0 ? -90 : 90
    if (big !== undefined && (i === big || i === big + 1)) t = 'none'
    list.push([i, j, t, o])
  }
  return grid(wasm, list, { big: big === undefined ? undefined : [big + 0.5, 0.5] })
}

// 꺾인·둥근 한 줄 프레임: turns = 칸 사이마다 꺾는 각(도), w = 꺾는 축이 가운데선에서 안쪽으로 떨어진 거리.
function chain(wasm, turns, w) {
  const cells = [{ p: [0, 0], a: 0 }], joints = [], notches = [], rim = []
  const left = (a) => dirOf(a + 90)
  for (const t of turns) {
    const c = cells[cells.length - 1], a = c.a, b = a + t, k = t < 0 ? -1 : 1
    const d = dirOf(a), e = dirOf(b), n = left(a).map((v) => v * k), m = left(b).map((v) => v * k)
    const p = t ? add(c.p, [d, H], [n, w], [e, H], [m, -w]) : add(c.p, [d, P])
    cells.push({ p, a: b })
    const end1 = add(c.p, [d, H]), end2 = add(p, [e, -H])
    if (t) joints.push([add(end1, [n, H]), add(end1, [n, -H]), add(end2, [m, -H]), add(end2, [m, H])])
    const bis = [n[0] + m[0], n[1] + m[1]], l = Math.hypot(...bis), u = [bis[0] / l, bis[1] / l]
    const mid = (x, y) => [(x[0] + y[0]) / 2, (x[1] + y[1]) / 2]
    const o = t ? mid(add(end1, [n, -H]), add(end2, [m, -H])) : add(end1, [n, -H])
    // 안쪽 가장자리 두 직선의 교점
    let q = add(end1, [n, H])
    if (t) { const p1 = add(c.p, [n, H]), p2 = add(p, [m, H]), x = d[0] * e[1] - d[1] * e[0], s = ((p2[0] - p1[0]) * e[1] - (p2[1] - p1[1]) * e[0]) / x; q = add(p1, [d, s]) }
    notches.push({ p: add(o, [u, G]), r: S.notchR }, { p: add(q, [u, -G]), r: S.notchR })
    rim.push(o, q)
  }
  const first = cells[0], last = cells[cells.length - 1]
  for (const [c, sgn] of [[first, -1], [last, 1]]) for (const k of [-1, 1]) notches.push({ p: add(c.p, [dirOf(c.a), sgn * HW], [left(c.a), k * HW]), r: S.cornerR })
  cells.forEach((c) => { c.t = 'o' })
  Object.assign(first, { t: 'slot', out: first.a + 180 }); Object.assign(last, { t: 'slot', out: last.a })
  return plate(wasm, { cells, joints, notches, rim })
}

// 두께 방향으로 꺾인 1×2: 꺾는 축에서 구멍까지 13, 다리 끝까지 19.4.
function bent(wasm, beta) {
  const C = wasm.CrossSection, end = 1.5 * P - G
  const cut = C.union([C.circle(R, S.seg).translate([P, 0]), C.square([P, S.slotW], true).translate([P + H, 0]),
    ...[-1, 1].flatMap((k) => [C.circle(S.notchR, S.seg).translate([H, k * HW]), C.circle(S.cornerR, S.seg).translate([end, k * HW])])])
  const leg = C.square([end + 6, 2 * HW]).translate([-6, -HW]).subtract(cut).extrude(T).translate([0, 0, -T / 2]).rotate([-90, 0, 0])
  const b = dirOf(beta), nx = b[0] + 1, ny = b[1], l = Math.hypot(nx, ny), n = [nx / l, ny / l, 0]
  const solid = leg.rotate([0, 180, 0]).trimByPlane([-n[0], -n[1], 0], -0.01).add(leg.rotate([0, 0, beta]).trimByPlane(n, -0.01)).simplify(0.03)
  const rim = [-1, 1].flatMap((k) => [{ pos: [-H, 0, k * H], dir: [0, -1, 0] }, { pos: [b[0] * H, b[1] * H, k * H], dir: [b[1], -b[0], 0] }]).map((h) => ({ ...h, r: R, len: T, notch: true }))
  return { solid, holes: [{ pos: [-P, 0, 0], dir: [0, -1, 0], r: R, len: T }, { pos: [b[0] * P, b[1] * P, 0], dir: [b[1], -b[0], 0], r: R, len: T }, ...byPlace(rim)] }
}

// 계단 1×5 서보: 돌기 칸 + 1칸이 낮고(판에 닿는 쪽), 2·3 칸 경계에서 비스듬히 올라가 홈 쪽 3칸이 3.5 높다(큰기어 위로 지나감, 교재 4차시 3·4번, 사용자 2026-12-05).
function stair(wasm) {
  const flat = grid(wasm, [[0, 0, 'boss', 0, 180], [1, 0, 'o'], [2, 0, 'o'], [3, 0, 'o'], [4, 0, 'slot', 0]])
  const x = 1.5 * P, M = wasm.Manifold, half = (from, to) => flat.solid.intersect(M.cube([to - from, 30, 30], true).translate([(from + to) / 2, 0, 0]))
  const low = half(-20, x - 2), high = half(x + 2, 60).translate([0, STEP, 0])
  const web = M.hull([half(x - 2.02, x - 2), half(x + 2, x + 2.02).translate([0, STEP, 0])])
  const kept = flat.holes.filter((h) => !(h.notch && Math.abs(h.pos[0] - x) < 1)), n0 = Math.max(...kept.filter((h) => !h.notch).map((h) => h.no))   // 홈 번호는 빠진 것 없이 이어 붙인다
  return { solid: M.union([low, high, web]), holes: kept.map((h) => ({ ...h, no: h.notch ? n0 + 1 + kept.filter((q) => q.notch).indexOf(h) : h.no, pos: [h.pos[0], h.pos[0] > x ? STEP : 0, h.pos[2]] })) }   // 비탈에 걸친 홈은 뺀다
}

// 초록 H 연결부품(교재 단계별 부품구성 PDF 4쪽 그림 한 장 근거, 추정): 길이 32.5·폭 12.8·두께 3.5 납작 판, 양 끝은 프레임 끝 같은 열린 홈(구멍 + 끝으로 트인 홈),
// 가운데는 맞물린 마디 3개(바깥 2 + 가운데 1, 사이 0.3 틈)를 가는 핀(지름 1.8)이 꿰는 경첩. 접히는 축 = 폭 방향.
function hConnector(wasm) {
  const C = wasm.CrossSection, M = wasm.Manifold, hx = 16.25, w = HW, g = 2.05, hole = hx - P / 2, seg3 = (2 * w) / 3, s = 0.3, ch = 2.2
  const rect = (x0, x1, v0, v1) => C.square([x1 - x0, v1 - v0]).translate([x0, v0])
  const outline = C.ofPolygons([[[-hx + ch, -w], [hx - ch, -w], [hx, -w + ch], [hx, w - ch], [hx - ch, w], [-hx + ch, w], [-hx, w - ch], [-hx, -w + ch]]])
  const cut = C.union([-1, 1].flatMap((k) => [C.circle(R, S.seg).translate([k * hole, 0]), C.square([hx - hole + 1, S.slotW], true).translate([k * (hole + (hx - hole + 1) / 2), 0])]))
  const a = seg3 / 2 + s / 2, b = seg3 / 2 - s / 2
  const ext = (cs) => cs.intersect(outline).subtract(cut).extrude(T).translate([0, 0, -T / 2])
  const left = ext(C.union([rect(-hx, -g, -w, w), rect(-g, 0, -w, -a), rect(-g, 0, a, w)]))
  const right = ext(C.union([rect(g, hx, -w, w), rect(0, g, -b, b)]))
  const knuckle = (v0, v1) => M.cylinder(v1 - v0 - 0.04, T / 2 - 0.01, T / 2 - 0.01, S.seg, true).rotate([90, 0, 0]).translate([0, (v0 + v1) / 2, 0])
  const pin = M.cylinder(2 * w - 0.2, 0.9, 0.9, S.seg, true).rotate([90, 0, 0])
  const solid = M.union([left, right, knuckle(-w, -a), knuckle(a, w), knuckle(-b, b), pin]).rotate([-90, 0, 0])
  return { solid, holes: [-1, 1].map((k) => ({ pos: [k * hole, 0, 0], dir: [0, -1, 0], r: R, len: T })) }
}

// 초록 힌지 부품(같은 PDF 4쪽 그림, 추정): 포크(양쪽 층 1.0 + 가운데 빈 곳, 끝에 구멍 + 트인 홈, 핀에서 구멍까지 13)와 사다리꼴 판(두께 1.4, 폭 12.8)이 핀(지름 2.8) 하나로 돌고, 그림처럼 25° 벌어져 있다.
function hinge(wasm) {
  const C = wasm.CrossSection, M = wasm.Manifold, w = HW, end = P + w, ch = 2
  const fork2 = C.hull([C.circle(w, S.seg), C.ofPolygons([[[P, -w], [end - ch, -w], [end, -w + ch], [end, w - ch], [end - ch, w], [P, w]]])])
    .subtract(C.circle(R, S.seg).translate([P, 0])).subtract(C.square([end - P + 1, S.slotW]).translate([P, -S.slotW / 2]))
  const pocket = C.union([C.circle(w + 0.3, S.seg), C.square([14, 2 * w + 0.6]).translate([-14, -w - 0.3])]).extrude(1.5).translate([0, 0, -0.75])
  const fork = fork2.extrude(T).translate([0, 0, -T / 2]).subtract(pocket)
  const tab = C.hull([C.circle(5.6, S.seg), C.ofPolygons([[[-17, -w], [-8, -3], [-8, 3], [-17, w]]])]).extrude(1.4).translate([0, 0, -0.7]).rotate([0, 0, 25])
  const pin = M.cylinder(T - 0.2, 1.4, 1.4, S.seg, true)
  return { solid: M.union([fork, tab, pin]).rotate([-90, 0, 0]), holes: [{ pos: [P, 0, 0], dir: [0, -1, 0], r: R, len: T }] }
}

const line = (types) => types.map(([t, o, round], i) => [i, 0, t, o, round])
const o = ['o'], none = ['none']
export const EQ_FRAMES = [
  ['2×5 프레임', '파랑', '2×5', (w) => rect(w, 5, 2)],
  ['2×7 프레임', '파랑', '2×7', (w) => rect(w, 7, 2)],
  ['2×12 프레임', '파랑', '2×12, 큰 구멍 지름 10', (w) => rect(w, 12, 2, { big: 4 })],
  ['8×9 프레임', '파랑', '8×9', (w) => rect(w, 8, 9, { corner: 'v' })],
  ['3×3 ㄱ자 프레임', '노랑', '3×3 ㄱ자', (w) => grid(w, [[0, 0, 'o'], [1, 0, 'o'], [2, 0, 'slot', 0], [0, -1, 'o'], [0, -2, 'slot', -90]])],
  ['2×3 T자 프레임', '노랑', '2×3 T자', (w) => grid(w, [[-1, 0, 'slot', 180], [0, 0, 'o'], [1, 0, 'slot', 0], [0, 1, 'slot', 90]])],
  ['5×5 십자 프레임', '노랑', '5×5 십자', (w) => grid(w, [[0, 0, 'o'], ...[[1, 0, 0], [-1, 0, 180], [0, 1, 90], [0, -1, -90]].flatMap(([x, y, a]) => [[x, y, 'o'], [2 * x, 2 * y, 'slot', a]])])],
  ['1×6 링크 프레임', '노랑', '1×6 링크', (w) => grid(w, line([['slot', 180], o, none, none, none, ['slot', 0]]), { grooves: [[[2, 0], [4, 0]]] })],
  ['1×6 굴절 프레임', '노랑', '1×6 굴절 45°', (w) => chain(w, [0, 0, 45, 0, 0], HW)],
  ['1×9 굴절 프레임', '노랑', '1×9 굴절 45°', (w) => chain(w, [0, 0, 45, 0, 0, 0, 0, 0], HW)],
  ['1×6 둥근 프레임', '노랑', '1×6 둥근(칸마다 15°)', (w) => chain(w, [15, 15, 15, 15, 15], 3.2)],
  ['1×2 직각프레임', '초록', '1×2 직각', (w) => bent(w, 90)],
  ['1×2 둔각프레임', '초록', '1×2 둔각', (w) => bent(w, 45)],
  ['1×4 서보프레임', '초록', '1×4 서보', (w) => grid(w, line([['boss', 0, 180], o, o, ['boss', 0, 0]]))],
  ['1×5 서보프레임', '초록', '1×5 서보', (w) => grid(w, line([['slot', 180], o, ['boss'], o, ['slot', 0]]))],
  ['1×7 서보링크 프레임', '초록', '1×7 서보링크', (w) => grid(w, line([['slot', 180], none, none, none, none, o, ['boss', 0, 0]]), { grooves: [[[1, 0], [4, 0]]] })],
  ['1×5 서보굴절 프레임', '초록', '1×5 서보굴절', stair],
  ['초록 H 연결부품', '초록', '경첩 H 연결', hConnector],
  ['초록 힌지 부품', '초록', '핀 힌지(포크+판)', hinge],
]
export const EQ_COLORS = { 파랑: '#2f9be8', 노랑: '#f8dc12', 초록: '#79a62b' }

// 모델 가운데를 원점으로 옮긴 삼각형·구멍
export function buildEqFrame(wasm, make) {
  const { solid, holes, pegs = [], paint = [] } = make(wasm)
  const toTris = (m) => { const mesh = m.getMesh(), t = new Float32Array(mesh.triVerts.length * 3); for (let i = 0; i < mesh.triVerts.length; i++) for (let k = 0; k < 3; k++) t[i * 3 + k] = mesh.vertProperties[mesh.triVerts[i] * mesh.numProp + k]; return t }
  const tris = toTris(solid)
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]
  tris.forEach((v, i) => { lo[i % 3] = Math.min(lo[i % 3], v); hi[i % 3] = Math.max(hi[i % 3], v) })
  const mid = lo.map((v, k) => (v + hi[k]) / 2)
  tris.forEach((v, i) => { tris[i] = v - mid[i % 3] })
  const fix = (v) => +v.toFixed(3) + 0
  const move = (h, id) => ({ id, pos: h.pos.map((v, k) => fix(v - mid[k])), dir: h.dir.map(fix), len: h.len, r: h.r })
  // 색이 다른 조각(paint): 몸통과 같은 만큼 옮기고, 뷰어가 놓을 자리(x·z 가운데, y 가장 낮은 곳 - 몸통 가장 낮은 곳)를 같이 준다
  const paints = paint.map(([name, m, color]) => { const t = toTris(m); t.forEach((v, i) => { t[i] = v - mid[i % 3] }); const a = [1e9, 1e9, 1e9], b = [-1e9, -1e9, -1e9]; t.forEach((v, i) => { a[i % 3] = Math.min(a[i % 3], v); b[i % 3] = Math.max(b[i % 3], v) }); return { name, color, tris: t, at: { x: (a[0] + b[0]) / 2, y: a[1] - (lo[1] - mid[1]), z: (a[2] + b[2]) / 2 } } })
  return { tris, paints, pieces: solid.decompose().length, pegs: pegs.map((h, i) => move(h, 'p' + (i + 1))), size: lo.map((v, k) => +(hi[k] - v).toFixed(1)),
    holes: holes.map((h, i) => ({ ...move(h, 'h' + (h.no ?? i + 1)), through: h.through !== false, ...(h.notch ? { notch: true } : {}) })) }
}
