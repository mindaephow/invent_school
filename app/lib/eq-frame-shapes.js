// EQ로봇교실 파랑 판·노랑·초록 프레임. 칸(13mm) 규격은 eq-frame-mesh.js 의 EQ_FRAME_STD, 모양은 교재 부품소개 PPT 사진(image3·image7)을 읽은 추정.
// 평면 좌표 (u,v) = 위에서 본 가로·세로 → 3D 는 (x=u, z=-v), 두께는 y.
import { EQ_FRAME_STD as S } from './eq-frame-mesh.js'

const P = S.pitch, H = P / 2, T = S.thickness, R = S.holeR, G = S.endGap / 2, HW = H - G
const BOSS = { r: 5, h: 1.5, armL: 5.6, armW: 1.4 }, GROOVE_R = 1.6, STEP = 3.5
const rad = (d) => (d * Math.PI) / 180
const dirOf = (a) => [Math.cos(rad(a)), Math.sin(rad(a))]
const add = (p, ...vs) => vs.reduce((q, [v, k]) => [q[0] + v[0] * k, q[1] + v[1] * k], p)

// 평면 모양 하나 → manifold 몸통(y 중심) + 연결 구멍 목록
function plate(wasm, { cells, joints = [], notches = [], holes = [], grooves = [] }) {
  const C = wasm.CrossSection, circle = (p, r) => C.circle(r, S.seg).translate(p)
  const square = (c, a) => C.square([P, P], true).rotate(a).translate(c)
  const shapes = cells.map((c) => c.round === undefined ? square(c.p, c.a || 0)
    : C.hull([C.square([H, P], true).translate([-H / 2, 0]).rotate(c.round).translate(c.p), circle(c.p, H)]))
  let body = C.union([...shapes, ...joints.map((pts) => C.hull([pts]))]).offset(-G, 'Miter')
  const cuts = notches.map((n) => circle(n.p, n.r))
  const out = []
  const boss = []
  for (const c of cells) {
    if (c.t === 'o' || c.t === 'slot') { cuts.push(circle(c.p, R)); out.push({ p: c.p, r: R }) }
    if (c.t === 'slot') cuts.push(C.square([P, S.slotW], true).translate([H, 0]).rotate(c.out).translate(c.p))
    if (c.t === 'boss') {
      boss.push(c.p)
      for (const a of [0, 90]) cuts.push(C.square([BOSS.armL, BOSS.armW], true).rotate((c.a || 0) + a).translate(c.p))
    }
  }
  for (const h of holes) { cuts.push(circle(h.p, h.r)); out.push(h) }
  for (const [a, b] of grooves) cuts.push(C.hull([circle(a, GROOVE_R), circle(b, GROOVE_R)]))
  const cut = C.union(cuts)
  body = body.subtract(cut)
  let solid = body.extrude(T).translate([0, 0, -T / 2])
  for (const p of boss) solid = solid.add(circle(p, BOSS.r).subtract(cut).extrude(BOSS.h + 0.01).translate([0, 0, T / 2 - 0.01]))
  return { solid: solid.rotate([-90, 0, 0]), holes: out.map((h) => ({ pos: [h.p[0], 0, -h.p[1]], dir: [0, -1, 0], r: h.r, len: T })) }
}

// 격자 모양: 칸 목록 [i,j,type,slot방향]. 둘레의 칸 모서리마다 홈, 네 칸이 만나는 점마다 구멍.
function grid(wasm, list, { big, grooves = [] } = {}) {
  const has = new Set(list.map(([i, j]) => i + ',' + j))
  const cells = list.map(([i, j, t, o, round]) => ({ p: [i * P, j * P], t, out: o, round }))
  const verts = new Set(list.flatMap(([i, j]) => [-1, 1].flatMap((a) => [-1, 1].map((b) => (2 * i + a) + ',' + (2 * j + b)))))
  const notches = [], holes = []
  for (const key of verts) {
    const [a, b] = key.split(',').map(Number)
    const near = [-1, 1].flatMap((x) => [-1, 1].map((y) => [x, y])).filter(([x, y]) => has.has((a + x) / 2 + ',' + (b + y) / 2))
    const p = [(a / 2) * P, (b / 2) * P]
    if (near.length === 4) { if (!(big && big[0] === a / 2 && big[1] === b / 2)) holes.push({ p, r: R }); continue }
    const s = near.reduce((q, [x, y]) => [q[0] + x, q[1] + y], [0, 0])
    notches.push({ p: [p[0] + Math.sign(s[0]) * G, p[1] + Math.sign(s[1]) * G], r: near.length === 1 ? S.cornerR : S.notchR })
  }
  if (big) holes.push({ p: [big[0] * P, big[1] * P], r: 5 })
  return plate(wasm, { cells, notches, holes, grooves: grooves.map((g) => g.map(([i, j]) => [i * P, j * P])) })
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
  const cells = [{ p: [0, 0], a: 0 }], joints = [], notches = []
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
  }
  const first = cells[0], last = cells[cells.length - 1]
  for (const [c, sgn] of [[first, -1], [last, 1]]) for (const k of [-1, 1]) notches.push({ p: add(c.p, [dirOf(c.a), sgn * HW], [left(c.a), k * HW]), r: S.cornerR })
  cells.forEach((c) => { c.t = 'o' })
  Object.assign(first, { t: 'slot', out: first.a + 180 }); Object.assign(last, { t: 'slot', out: last.a })
  return plate(wasm, { cells, joints, notches })
}

// 두께 방향으로 꺾인 1×2: 꺾는 축에서 구멍까지 13, 다리 끝까지 19.4.
function bent(wasm, beta) {
  const C = wasm.CrossSection, end = 1.5 * P - G
  const cut = C.union([C.circle(R, S.seg).translate([P, 0]), C.square([P, S.slotW], true).translate([P + H, 0]),
    ...[-1, 1].flatMap((k) => [C.circle(S.notchR, S.seg).translate([H, k * HW]), C.circle(S.cornerR, S.seg).translate([end, k * HW])])])
  const leg = C.square([end + 6, 2 * HW]).translate([-6, -HW]).subtract(cut).extrude(T).translate([0, 0, -T / 2]).rotate([-90, 0, 0])
  const b = dirOf(beta), nx = b[0] + 1, ny = b[1], l = Math.hypot(nx, ny), n = [nx / l, ny / l, 0]
  const solid = leg.rotate([0, 180, 0]).trimByPlane([-n[0], -n[1], 0], -0.01).add(leg.rotate([0, 0, beta]).trimByPlane(n, -0.01)).simplify(0.03)
  return { solid, holes: [{ pos: [-P, 0, 0], dir: [0, -1, 0], r: R, len: T }, { pos: [b[0] * P, b[1] * P, 0], dir: [b[1], -b[0], 0], r: R, len: T }] }
}

// 계단 1×5 서보: 돌기 칸 + 1칸이 3.5 높고, 2·3 칸 경계에서 비스듬히 내려온다.
function stair(wasm) {
  const flat = grid(wasm, [[0, 0, 'boss', 0, 180], [1, 0, 'o'], [2, 0, 'o'], [3, 0, 'o'], [4, 0, 'slot', 0]])
  const x = 1.5 * P, M = wasm.Manifold, half = (from, to) => flat.solid.intersect(M.cube([to - from, 30, 30], true).translate([(from + to) / 2, 0, 0]))
  const low = half(x + 2, 60), high = half(-20, x - 2).translate([0, STEP, 0])
  const web = M.hull([half(x - 2.02, x - 2).translate([0, STEP, 0]), half(x + 2, x + 2.02)])
  return { solid: M.union([low, high, web]), holes: flat.holes.map((h) => ({ ...h, pos: [h.pos[0], h.pos[0] < x ? STEP : 0, h.pos[2]] })) }
}

const line = (types) => types.map(([t, o, round], i) => [i, 0, t, o, round])
const o = ['o'], none = ['none']
export const EQ_FRAMES = [
  ['파랑 판(소)', '파랑', '2×5', (w) => rect(w, 5, 2)],
  ['파랑 판(중)', '파랑', '2×7', (w) => rect(w, 7, 2)],
  ['파랑 긴 판(큰 구멍)', '파랑', '2×12, 큰 구멍 지름 10', (w) => rect(w, 12, 2, { big: 4 })],
  ['파랑 넓은 판', '파랑', '8×9', (w) => rect(w, 8, 9, { corner: 'v' })],
  ['노랑 L자 프레임', '노랑', '3×3 ㄱ자', (w) => grid(w, [[0, 0, 'o'], [1, 0, 'o'], [2, 0, 'slot', 0], [0, -1, 'o'], [0, -2, 'slot', -90]])],
  ['노랑 T자 프레임', '노랑', '2×3 T자', (w) => grid(w, [[-1, 0, 'slot', 180], [0, 0, 'o'], [1, 0, 'slot', 0], [0, 1, 'slot', 90]])],
  ['노랑 십자 프레임', '노랑', '5×5 십자', (w) => grid(w, [[0, 0, 'o'], ...[[1, 0, 0], [-1, 0, 180], [0, 1, 90], [0, -1, -90]].flatMap(([x, y, a]) => [[x, y, 'o'], [2 * x, 2 * y, 'slot', a]])])],
  ['노랑 긴홈 프레임', '노랑', '1×6 링크', (w) => grid(w, line([['slot', 180], o, none, none, none, ['slot', 0]]), { grooves: [[[2, 0], [4, 0]]] })],
  ['노랑 꺾임 프레임(짧은)', '노랑', '1×6 굴절 45°', (w) => chain(w, [0, 0, 45, 0, 0], HW)],
  ['노랑 꺾임 프레임(긴)', '노랑', '1×9 굴절 45°', (w) => chain(w, [0, 0, 45, 0, 0, 0, 0, 0], HW)],
  ['노랑 곡선 프레임', '노랑', '1×6 둥근(칸마다 15°)', (w) => chain(w, [15, 15, 15, 15, 15], 3.2)],
  ['초록 90° 꺾임 프레임', '초록', '1×2 직각', (w) => bent(w, 90)],
  ['초록 135° 꺾임 프레임', '초록', '1×2 둔각', (w) => bent(w, 45)],
  ['초록 4칸 프레임(양끝 돌기)', '초록', '1×4 서보', (w) => grid(w, line([['boss', 0, 180], o, o, ['boss', 0, 0]]))],
  ['초록 5칸 프레임(가운데 돌기)', '초록', '1×5 서보', (w) => grid(w, line([['slot', 180], o, ['boss'], o, ['slot', 0]]))],
  ['초록 긴홈 프레임', '초록', '1×7 서보링크', (w) => grid(w, line([['slot', 180], none, none, none, none, o, ['boss', 0, 0]]), { grooves: [[[1, 0], [4, 0]]] })],
  ['초록 계단 프레임', '초록', '1×5 서보굴절', stair],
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
    holes: holes.map((h, i) => ({ ...move(h, 'h' + (i + 1)), through: h.through !== false })) }
}
