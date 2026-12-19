// 메타·스카이 로보(J-Robo)·큐보 4권 새 부품의 3D 를 만들어 부품 행에 넣는다. 치수는 교재 그림에서 추정(구멍 간격 10mm = 큐보 기준).
//   node --env-file=.env.local scripts/make-metasky-parts.mjs [--write] [이름 일부 …]
import fs from 'node:fs'
import Module from 'manifold-3d'
import { trianglesToStl } from '../app/lib/cubo-mesh-kit.js'
import { boltTriangles, nutTriangles } from '../app/lib/cubo-bolt-mesh.js'
import { addPlate } from '../app/lib/cubo-plate-mesh.js'
import { blockTriangles } from '../app/lib/cubo-block-mesh.js'
import { makeKit } from '../app/lib/cubo-mesh-kit.js'
import { checkMesh, conformTJunctions } from '../app/lib/cubo-mesh-repair.js'

const wasm = await Module(); wasm.setup()
const { Manifold, CrossSection } = wasm
const SEG = 20

// ── 기본 도형 (만들 때는 z 가 위. 마지막에 눕혀 y 가 위가 된다) ──
const U = (...a) => Manifold.union(a.flat().filter(Boolean))
const C = (r, x = 0, y = 0, seg = SEG) => CrossSection.circle(r, seg).translate([x, y])
const R = (w, d, x = 0, y = 0, c = 0) => {
  if (!c) return CrossSection.square([w, d], true).translate([x, y])
  return CrossSection.hull([[1, 1], [-1, 1], [-1, -1], [1, -1]].map(([a, b]) => C(c, x + a * (w / 2 - c), y + b * (d / 2 - c))))
}
const poly = (p) => new CrossSection([p], 'NonZero')
const CS = (a) => CrossSection.union(a)
const E = (cs, h, z = 0) => cs.extrude(h).translate([0, 0, z])
const cyl = (r, h, z = 0, x = 0, y = 0, seg = SEG) => Manifold.cylinder(h, r, r, seg).translate([x, y, z])
const box = (w, d, h, x = 0, y = 0, z = 0) => Manifold.cube([w, d, h], true).translate([x, y, z + h / 2])
const ring = (ro, ri, h, z = 0, x = 0, y = 0) => E(C(ro).subtract(C(ri)), h, z).translate([x, y, 0])
const hexCS = (af, x = 0, y = 0) => C(af / Math.sqrt(3), 0, 0, 6).translate([x, y])
const along = (m, axis) => axis === 'x' ? m.rotate([0, 90, 0]) : m.rotate([-90, 0, 0])   // z 축 물체를 x·y 축으로

// 구멍 뚫린 판. holes: [x,y,r]
const plate = (outline, holes, t, z = 0) => E(holes.length ? outline.subtract(CS(holes.map(([x, y, r]) => C(r, x, y)))) : outline, t, z)
const line = (n, p, i) => (i - (n - 1) / 2) * p
const grid = (n, m, p, r) => { const h = []; for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) h.push([line(n, p, i), line(m, p, j), r]); return h }
const holeInfo = (holes, t) => holes.map(([x, y, r]) => ({ pos: [x, y, t / 2], dir: [0, 0, 1], len: t, r }))

// ── 색 ──
const HEX = { 베이지: '#cfcabc', 파랑: '#1f6fb5', 흰색: '#e9eaec', 회색: '#9a9da1', 검정: '#35373b', 노랑: '#f8dc12', 빨강: '#e0182d', 은색: '#c9c8bf', 금색: '#c9a23c', 갈회색: '#7b6f66', 주황: '#f39a2b', 진회색: '#4c4f55', 분홍: '#e8dfe2', 하늘: '#9fd8ea', 파란색: '#2b6fb0' }
const P = (body, color, extra = {}) => ({ body, color, paints: [], holes: [], ...extra })

// ── 스카이 로보 프레임: 칸마다 육각 테두리, 2열 이상은 칸 사이 엇갈린 구멍 ──
function skyFrame(cols, rows, color) {
  const holes = grid(cols, rows, 10, 2.6)
  if (rows > 1) holes.push(...grid(cols - 1, rows - 1, 10, 2.6))
  const outline = R(cols * 10, rows * 10, 0, 0, 1)
  const rims = holes.map(([x, y]) => E(hexCS(7.4, x, y).subtract(C(2.6, x, y)), 4.6, -0.3))
  return P(U(plate(outline, holes, 4), rims), color, { holes: holeInfo(holes, 4) })
}
function bentSky(color) {
  const a = [[-30, 0], [-20, 0], [-10, 0], [0, 0], [10, 0], [20, 0]], k = Math.SQRT1_2
  const pts = [...a, ...[1, 2, 3].map((i) => [20 + 10 * k * i, -10 * k * i])]
  const outline = CS([...pts.slice(1).map((p, i) => CrossSection.hull([C(5, ...pts[i]), C(5, ...p)]))])
  return stdPlate(outline, pts, color)
}
function arcSky() { // 구멍 7개, 이웃 구멍 직선거리 10
  const r = 5 / Math.sin(8 * Math.PI / 180), at = (a) => [r * Math.sin(a * Math.PI / 180), r * Math.cos(a * Math.PI / 180) - r + 4]
  const segs = []
  for (let a = -48; a < 48; a += 4) segs.push(CrossSection.hull([a, a + 4].map((d) => C(5, ...at(d)))))
  return stdPlate(CS(segs), [-48, -32, -16, 0, 16, 32, 48].map(at), '노랑')
}
function skyShape(outline, holes, slot) { // 반지름 2 미만은 나사 구멍, 나머지는 규격 구멍
  return stdPlate(slot ? outline.subtract(slot) : outline, holes.filter((h) => h[2] >= 2), '노랑', holes.filter((h) => h[2] < 2).map(([x, y]) => [x, y, 1.1]))
}
// L 자: 바닥 n칸 + 세운 m칸
function bracket(na, nb, wCols, t, color, angle = 90, r = 2.2) {
  const w = wCols * 10
  r = 2.75
  const arm = (n) => plate(R(n * 10, w, n * 5, 0, 2), Array.from({ length: n }, (_, i) => Array.from({ length: wCols }, (_, j) => [5 + i * 10, line(wCols, 10, j), r])).flat(), t)
  const up = arm(nb).rotate([0, -angle, 0])
  const all = U(arm(na).mirror([1, 0, 0]), up, along(cyl(t / 2, w, -w / 2, 0, -t / 2, 8), 'y'))
  return P(angle < 90 ? all.rotate([0, 0, 180]) : all, color)
}
function pcb(outline, holes) {
  const p = P(plate(outline, holes, 1.6), '빨강', { holes: holeInfo(holes, 1.6) })
  p.paints.push(['랜드', U(holes.filter(([x]) => Math.abs(x) < 0.1).map(([x, y, r]) => ring(r + 1, r, 1.9, -0.15, x, y))), '#f1efe6'])
  if (!p.paints[0][1].numVert()) p.paints = []
  return p
}
const pcbRows = (cols, rows) => { // 홀수 열 = 10mm 간격, 짝수 열 = 5mm 간격, 열 사이 5mm
  const h = []
  for (let j = 0; j < rows; j++) { const fine = j % 2 === 1, n = fine ? cols * 2 - 1 : cols; for (let i = 0; i < n; i++) h.push([line(n, fine ? 5 : 10, i), line(rows, 5, j), 1.7]) }
  return h
}
// 메타 프레임: 금색 테두리 + 검은 면
function metaFrame(cols, rows, mid) {
  const w = cols * 10, d = rows * 10, holes = grid(cols, rows, 10, 2.2)
  const p = P(plate(R(w, d, 0, 0, 1.5), holes, 2), '금색', { holes: holeInfo(holes, 2) })
  let face = R(w - 2.4, d - 2.4, 0, 0, 1).subtract(CS(holes.map(([x, y]) => C(2.9, x, y))))
  if (mid) face = face.subtract(R(2, d, 0, 0))
  p.paints.push(['검은면', U(E(face, 0.2, 2), E(face, 0.2, -0.2)), '#1d1e22'])
  return p
}
// 메타 금속 브라켓
const metaBr = (a, b, cols = 1, angle = 90) => bracket(a, b, cols, 1.5, '은색', angle)

// ── 블록(돌기 끼움) ──
const peg = (x, y, z, dir) => { // dir: [dx,dy]
  const m = U(cyl(3, 1, 0), cyl(2.45, 3.6, 0.9), cyl(2.75, 0.8, 3.2)).subtract(box(1, 7, 4, 0, 0, 1.4))
  return along(m, dir[0] ? 'x' : 'y').mirror(dir[0] < 0 ? [1, 0, 0] : dir[1] < 0 ? [0, 1, 0] : [0, 0, 0]).translate([x, y, z])
}
function block(n) {
  const L = n * 10, ends = [-(n - 1) * 5, (n - 1) * 5]
  const holes = n === 1 ? [] : Array.from({ length: n === 2 ? 0 : (n - 2) * 2 - 1 }, (_, i) => [line((n - 2) * 2 - 1, 5, i), 0, 2.2])
  let body = plate(R(L, 10), holes, 10)
  if (n === 1) body = body.subtract(E(hexCS(5), 12, -1))
  const pegs = []
  for (let i = 0; i < n; i++) for (const s of [1, -1]) pegs.push(peg(line(n, 10, i), s * 4.9, 5, [0, s]))
  for (const s of [1, -1]) pegs.push(peg(s * (L / 2 - 0.1), 0, 5, [s, 0]))
  const rings = n === 1 ? [] : (n === 2 ? [0] : ends).map((x) => ring(3.6, 2.2, 10.6, -0.3, x, 0))
  return P(U(body, pegs, rings), '갈회색', { holes: holeInfo(holes, 10) })
}

// ── 스카이 로보 결합 부품은 큐보 규격 생성기 그대로(구멍 3.5/2.75, 두께 5, 10mm) ──
const cuboPlate = (n, rows, color) => {
  const cells = (k) => Array.from({ length: k }, (_, i) => ({ lo: -k * 5 + i * 10, hi: -k * 5 + i * 10 + 10, c: -k * 5 + i * 10 + 5 }))
  const kit = makeKit(20); addPlate(kit, { xCells: cells(n), zCells: cells(rows) })
  return { tris: conformTJunctions(kit.result()), color, paints: [], holes: cells(rows).flatMap((z) => cells(n).map((x) => ({ pos: [x.c, -z.c, 2.5], dir: [0, 0, -1], len: 5, r: 3.5 }))) }
}
const cuboBlock = (n) => {
  const xs = Array.from({ length: n }, (_, i) => line(n, 10, i))
  const pegs = [...[1, -1].map((s) => [[s * n * 5 + s * 2.5, 0, 0], [s, 0, 0]]), ...[1, -1].flatMap((s) => xs.map((x) => [[x, 0, s * 7.5], [0, 0, s]]))]
  return { tris: conformTJunctions(blockTriangles(n)), color: '갈회색', paints: [], holes: xs.map((x) => ({ pos: [x, 0, 5], dir: [0, 0, -1], len: 10, r: 3.5 })), pegs: pegs.map(([pos, dir], i) => ({ id: 'p' + (i + 1), r: 3.4, len: 5, pos, dir })) }
}
const cuboBolt = (len) => ({ tris: boltTriangles(len), color: '진회색', paints: [], holes: [], pegs: [{ id: 'p1', r: 2, dir: [0, -1, 0], len, pos: [0, -0.9, 0] }] })

// 납작하지 않은 모양(L·호·꺾임·여러 열)도 같은 구멍: 두께 5, 입구 3.5 깊이 1(위·아래), 목 2.75
const stdCut = (pts) => U(pts.flatMap(([x, y]) => [cyl(2.75, 7, -1, x, y), cyl(3.5, 1.01, -0.01, x, y), cyl(3.5, 1.01, 4, x, y)]))
const stdPlate = (outline, std, color, small = []) => P(E(outline, 5).subtract(U(stdCut(std), small.map(([x, y, r]) => cyl(r, 7, -1, x, y)))), color, { holes: holeInfo(std.map(([x, y]) => [x, y, 3.5]), 5), join: true })
// 여러 열 프레임: 10mm 격자 + 책 그림의 가운데 엇갈린 구멍(대각 간격 7.07 > 입구 지름 7)
const rowsFrame = (cols, rows, color) => stdPlate(R(cols * 10, rows * 10, 0, 0, 1), [...grid(cols, rows, 10, 3.5), ...grid(cols - 1, rows - 1, 10, 3.5)], color)
// PCB: 10mm 자리는 규격 구멍, 책에 있는 5mm 사이 구멍은 작은 구멍(1.3)
const pcbStd = (outline, pts) => { const x0 = Math.min(...pts.map((q) => q[0])), y0 = Math.min(...pts.map((q) => q[1])), on = (v) => Math.abs(v / 10 - Math.round(v / 10)) < 0.01
  const std = pts.filter(([x, y]) => on(x - x0) && on(y - y0)); return stdPlate(outline, std, '빨강', pts.filter((q) => !std.includes(q)).map(([x, y]) => [x, y, 1.3])) }

// ── 회전체: 볼트·너트·와셔·서포트 ──
const cross = (size, z, h) => U(box(size, size / 4, h, 0, 0, z), box(size / 4, size, h, 0, 0, z))
const thread = (r, len, z = 0) => U(cyl(r - 0.3, len, z), Array.from({ length: Math.floor(len / (len > 20 ? 2.4 : 1.2)) }, (_, i) => cyl(r, 0.6, z + 0.3 + i * (len > 20 ? 2.4 : 1.2))))
function bolt(len, r, headR, color, flange) {
  const head = U(flange ? cyl(headR + 1, 0.7, len) : null, Manifold.cylinder(2, headR, headR * 0.6, SEG).translate([0, 0, len])).subtract(cross(headR * 1.5, len + 1, 2))
  return P(U(thread(r, len + 0.1), head), color)
}
const nut = (af, h, color, insert) => { const p = P(E(hexCS(af).subtract(C(2)), h), color); if (insert) p.body = U(p.body, ring(af / 2 - 0.4, 2, 1.8, h - 0.1)); return p }
const washer = (ro, ri, color, t = 1) => P(ring(ro, ri, t), color)
const support = (len, color) => P(U(E(hexCS(6).subtract(C(2)), len), thread(2, 5, -5).translate([0, 0, 0.1])), color)
const doubleSupport = (len) => P(E(hexCS(6).subtract(C(1.6)), len), '진회색')

// ── 기어·바퀴·축 ──
const gearCS = (n, rt, rr) => poly(Array.from({ length: n }, (_, i) => [[rr, 0], [rt, 0.2], [rt, 0.45], [rr, 0.65]].map(([r, f]) => { const a = 2 * Math.PI * (i + f) / n; return [r * Math.cos(a), r * Math.sin(a)] })).flat())
const plus = (w, t) => CS([R(w, t), R(t, w)])
function gear(n, color, spokes, m) { // m 을 주면 피치 반지름 n×m/2 (스카이: 1.5 → 작은+큰, 중간+중간 축 간격 30)
  const rt = m ? n * m / 2 + 1.2 : n * 0.8 + 1, cs = gearCS(n, rt, rt - (m ? 2.7 : 1.8))
  const cuts = [plus(5, 2)]
  if (spokes) for (let i = 0; i < spokes; i++) { const a = 2 * Math.PI * i / spokes; cuts.push(m ? C(2.75, 10 * Math.cos(a), 10 * Math.sin(a)) : C(Math.min(2.6, rt * 0.2), rt * 0.55 * Math.cos(a), rt * 0.55 * Math.sin(a))) }
  return P(U(E(cs.subtract(CS(cuts)), 4), ring(4.6, 3, 6, -1)), color)
}
function wheel(r, w, hubR, tire, rim, spokes, tread) {
  let t = E(C(r, 0, 0, 40).subtract(C(hubR, 0, 0, 40)), w)
  if (tread) t = t.subtract(U(Array.from({ length: tread }, (_, i) => box(2, 4, w * 0.45, r, 0, i % 2 ? w * 0.55 : 0).rotate([0, 0, i * 360 / tread]))))
  const hub = U(ring(hubR + 0.1, hubR - 2, w - 2, 1), Array.from({ length: spokes }, (_, i) => box(hubR - 3, 2.6, 3, (hubR - 3) / 2 + 2, 0, w - 4).rotate([0, 0, i * 360 / spokes])), ring(4.5, 1.8, w - 1, 0.5))
  return { body: t, color: tire, paints: [['휠', hub, rim]], holes: [], join: true }
}
const axle = (len, collar) => P(U(along(E(plus(4.6, 2), len, -len / 2), 'x'), collar ? [along(cyl(4, 1.5, -len / 2), 'x'), along(cyl(3, 1, -len / 2 + 2.5), 'x')] : null), '진회색')

// ── 전자부품 ──
function board(w, d, t, color, items, corner = 1.5, holeGrid = []) {
  const p = P(plate(R(w, d, 0, 0, corner), holeGrid, t), color)
  const by = {}
  for (const [c, m] of items) (by[c] ||= []).push(m.translate([0, 0, t]))
  Object.entries(by).forEach(([c, ms], i) => p.paints.push(['색' + i, U(ms), c]))
  return p
}
const btn = (x, y, r, h = 2) => cyl(r, h + 0.1, -0.1, x, y)
const chip = (x, y, w, d, h = 2) => box(w, d, h + 0.1, x, y, -0.1)
const wire = (pts, r = 0.8) => U(pts.slice(1).map((p, i) => Manifold.hull([Manifold.sphere(r, 8).translate(pts[i]), Manifold.sphere(r, 8).translate(p)])))
const loopPts = (rx, ry, z, from = 0, to = 360, pinch = 0) => Array.from({ length: Math.round((to - from) / 12) + 1 }, (_, i) => { const a = (from + i * 12) * Math.PI / 180; return [rx * Math.cos(a), ry * Math.sin(a) * (1 - pinch * Math.cos(a) ** 2 * 0 - pinch * (1 - Math.abs(Math.cos(a)))), z] })
function motor(label, withWire = true) {
  const body = U(box(40, 20, 34), box(54, 20, 3, 0, 0, 24).subtract(U([-23.5, 23.5].flatMap((x) => [-5, 5].map((y) => cyl(2, 6, 22, x, y))))), cyl(6, 3, 34, 9, 0))
  const p = P(body, '검정')
  p.paints.push(['축', U(cyl(3, 5, 36.9, 9, 0).subtract(cross(3.5, 39, 4))), '#eeeae0'], ['라벨', box(22, 0.3, 14, -4, 10.1, 6), label])
  if (withWire) p.paints.push(['선', wire([[-20, 0, 6], [-28, 0, 4], [-36, 6, 1], [-30, 14, 1], [-12, 18, 1]]), '#b9bcc2'])
  return p
}
function cableLoop(color, plugs = true) {
  const pts = loopPts(22, 13, 1.2, 25, 335)
  const p = P(wire(pts, 1.1), color)
  if (plugs) p.paints.push(['커넥터', U([pts[0], pts.at(-1)].map(([x, y]) => box(9, 8, 3, x + 2, y, 0))), '#1d1e22'])
  return p
}

// ── 이름 → 모양 ──
function make(cat, name) {
  let m
  if (cat === 'meta') {
    if ((m = name.match(/^(\d)(\d{1,2})프레임$/))) return metaFrame(+m[2], +m[1], +m[2] > 9)
    if (name === '메인프레임') return metaFrame(16, 11, true)
    if ((m = name.match(/^(\d+)볼트/))) return +m[1] === 16 ? bolt(16, 2, 3.6, '검정', true) : bolt(+m[1], 2, 3.6, +m[1] === 8 ? '검정' : '은색')
    if (name === '32모터볼트') return bolt(32, 2, 3.6, '검정', true)
    if (name === '모터볼트') return bolt(8, 2, 3.2, '은색', true)
    if (name === '링크볼트') return P(U(cyl(2.8, 6, 3), thread(2, 3.1), bolt(1, 2, 3.6, '은색').body.translate([0, 0, 8])), '은색')
    if ((m = name.match(/^(\d+)서포트$/))) return support(+m[1], +m[1] === 15 ? '금색' : '은색')
    if (name === '너트서포트') return P(E(hexCS(6).subtract(C(2)), 12), '은색')
    const br = { '22브라켓': [2, 2], '23브라켓': [2, 3], '26브라켓': [6, 2], '135브라켓': [2, 3, 1, 45], '39브라켓': [3, 1, 3] }[name]
    if (br) return metaBr(...br)
    const t = {
      '너트': () => nut(7, 3.5, '검정'), '링크너트': () => nut(7, 3, '은색', true), '와셔': () => washer(5, 2.2, '은색'), '서포트 와셔': () => washer(5.5, 2.2, '금색'),
      '작은기어': () => gear(12, '검정'), '큰기어': () => gear(34, '검정', 4),
      '작은바퀴': () => wheel(21, 9, 17, '검정', '#2a2c30', 4), '데코바퀴': () => wheel(23, 8, 18, '검정', '#3a3d42', 5), '중간바퀴': () => wheel(32, 24, 21, '검정', '#2a2c30', 6, 36),
      'DC모터': () => motor('#c8202c'), '서보모터': () => motor('#2458b8'),
      '모터 혼': () => P(U(plate(R(24, 15, 0, 0, 1), [[-7, 0, 2.2]], 3), ring(6, 3, 7, 0, 5, 0).subtract(E(hexCS(6, 5, 0), 9, -1))), '검정'),
      '메인보드1': () => board(80, 80, 8, '검정', [-27, -3, 15, 25].map((x) => ['#f5c400', btn(x, -26, x === -3 ? 4.5 : 3.2)]).concat([['#33363c', chip(-18, 34, 16, 6, 4)], ['#33363c', chip(18, 34, 16, 6, 4)]]), 2, [-36, 36].flatMap((x) => grid(1, 8, 10, 2.2).map(([, y, r]) => [x, y, r]))),
      '건전지 케이스': () => board(80, 90, 18, '검정', [['#2b2d31', chip(0, 0, 56, 70, 0.8)], ['#8a8d92', chip(0, 37, 12, 4, 0.8)]], 3, [-36, 36].flatMap((x) => grid(1, 9, 10, 2.2).map(([, y, r]) => [x, y, r]))),
      '리모컨': () => { const o = CS([R(90, 40, 0, 6, 16), C(22, -30, -8, 40), C(22, 30, -8, 40)]); const p = P(E(o, 16), '진회색'); p.paints.push(['왼쪽', U([[-7, 0], [7, 0], [0, 7], [0, -7]].map(([x, y]) => btn(x - 30, y, 3.2, 2))).translate([0, 0, 16]), '#3fb8d8'], ['가운데', U(grid(3, 3, 7, 2.2).map(([x, y]) => btn(x, y, 2.2, 1.5))).translate([0, 0, 16]), '#c9ccd2'], ['오른쪽', ring(10, 4, 2.1, 15.9, 30, 0), '#f5c400']); return p },
      'LED': () => sensorMeta('led'), '터치센서': () => sensorMeta('touch'),
      '3P 케이블': () => cableLoop('#d9d9d6'),
      '경첩': () => P(U(plate(R(30, 12, 0, -8, 1.5), grid(3, 1, 10, 2.2).map(([x, , r]) => [x, -9, r]), 1.5), plate(R(30, 12, 0, 8, 1.5), grid(3, 1, 10, 2.2).map(([x, , r]) => [x, 9, r]), 1.5), along(cyl(3, 30, -15), 'x').translate([0, 0, 1.5])), '은색'),
      '미니스패너': () => P(E(CS([R(60, 6), C(7, -32, 0), C(7, 32, 0)]).subtract(CS([R(10, 7, -38, 0), R(10, 7, 38, 0)])), 2.5), '은색'),
      '아이들 블록': () => P(box(20, 16, 30).subtract(U([7, 15, 23].map((z) => along(cyl(z === 7 ? 4 : 2.6, 20, -10), 'y').translate([0, 0, z])))).subtract(U(box(3, 2, 30, -7, 8, 0), box(3, 2, 30, 7, 8, 0))), '검정'),
      '아이들 링': () => P(along(ring(4, 2.2, 16, -8), 'x'), '은색'),
      'PC판': () => P(plate(R(80, 55, 0, 0, 2), [-18, -6, 6, 18].map((y) => [35, y, 2.2]), 1), '하늘'),
      '노란고무줄': () => P(wire(loopPts(32, 9, 1, 0, 360, 0.35), 1), '주황'),
      '기어프레임': () => gearFrame(),
    }[name]
    return t?.()
  }
  if (cat === 'sky') {
    const col = (name.match(/\((.+)\)$/) || [])[1], base = name.replace(/\(.+\)$/, '')
    if ((m = base.match(/^(\d)열 (\d+)구( PCB)? 프레임$/))) return +m[1] === 1 ? cuboPlate(+m[2], 1, m[3] ? '빨강' : col || '노랑') : m[3] ? pcbStd(R(+m[2] * 10, +m[1] === 9 ? 50 : (+m[1] - 1) * 5 + 10, 0, 0, 2), +m[1] === 9 ? grid(9, 9, 5, 0) : pcbRows(+m[2], +m[1])) : rowsFrame(+m[2], +m[1], col || '노랑')
    if ((m = base.match(/^(\d)단 블록$/))) return cuboBlock(+m[1])
    if (base === '짧은 볼트') return cuboBolt(8)
    if (base === '긴 볼트') return cuboBolt(12)
    if (base === '너트') return { tris: nutTriangles(), color: '진회색', paints: [], holes: [] }
    if (base === '굴절 프레임') return bentSky(col)
    if (base === '6열 9구 서보 PCB 프레임') return pcbStd(R(40, 50, 0, 0, 2).subtract(CS([R(14, 34), R(20, 22)])), grid(8, 9, 5, 1.7).filter(([x, y]) => Math.abs(x) > 11 || Math.abs(y) > 19))
    if (base === '베이스 PCB 프레임') { const h = grid(21, 13, 5, 1.7).filter(([x, y]) => Math.abs(x) > 49 || Math.abs(y) > 29 || Math.abs(x) < 1 || Math.abs(y) < 1 || (Math.round(Math.abs(y)) % 10 === 0 && Math.round(Math.abs(x)) % 10 === 0)); return pcbStd(R(105, 65, 0, 0, 2), h) }
    if (base === '45도 굴절 PCB 프레임') { const k = Math.SQRT1_2, pts = [[-30, 0], [-20, 0], [-10, 0], [0, 0], ...[1, 2, 3, 4].map((i) => [10 * k * i, -10 * k * i])]; return stdPlate(CS(pts.slice(1).map((p, i) => CrossSection.hull([C(5, ...pts[i]), C(5, ...p)]))), pts, '빨강') }
    if ((m = base.match(/^(\d)단 블록$/))) return block(+m[1])
    if ((m = base.match(/^(\d+)mm 서포트$/))) return doubleSupport(+m[1])
    const L = (cols, rows = 1) => grid(cols, rows, 10, 2.6)
    const t = {
      '둥근 프레임': arcSky,
      'ㄱ 프레임': () => skyShape(CS([R(30, 10, 0, 10, 1), R(10, 30, 10, 0, 1)]), [[-10, 10, 2.6], [0, 10, 2.6], [10, 10, 2.6], [10, 0, 2.6], [10, -10, 2.6]]),
      '1열 3구 프레임 커넥터': () => stdPlate(R(30, 10, 0, 0, 1), [[-10, 0], [10, 0]], '노랑', [[0, 0, 1.1]]),
      '1열 4구 링크 프레임': () => skyShape(R(60, 10, 0, 0, 1), [[-25, 0, 2.6], [15, 0, 2.6], [25, 0, 2.6]], CrossSection.hull([C(2.6, -14, 0), C(2.6, 4, 0)])),
      '1열 3구 서보 프레임': () => skyShape(CS([R(22, 10, -9, 0, 1), CrossSection.hull([C(3, 2, 0), C(4, 15, 0)])]), [[-15, 0, 2.6], [-5, 0, 2.6], [15, 0, 1.2]]),
      '1열 3구 서보 링크 프레임': () => skyShape(R(45, 10, 0, 0, 3), [[5, 0, 2.6], [15, 0, 1.2]], CrossSection.hull([C(2.6, -17, 0), C(2.6, -7, 0)])),
      '1열 6구 서보 프레임': () => skyShape(R(60, 10, 0, 0, 4), [...L(5).map(([x, y, r]) => [x - 5, y, r]), [25, 0, 1.2]]),
      '1열 1구 프레임 커넥터': () => { // ㄱ자: 프레임 1칸 두 장(규격 구멍)
        const arm = () => E(R(10, 10, 5, 0, 1), 5).subtract(stdCut([[5, 0]]))
        return P(U(arm(), arm().rotate([0, -90, 0]).translate([5, 0, 0])), '노랑', { join: true }) },
      '모터 브라켓': () => bracket(3, 2, 1, 1.2, '은색', 90, 1.7),
      '서보모터 브라켓': () => P(U(plate(R(20, 40, 0, 0, 1.5), [[0, -15, 2.75], [0, 15, 2.75]], 1.2).subtract(box(8, 18, 6, 0, 0, -2)), box(1.2, 40, 10, 10, 0, 0)), '은색'),
      'ㄱ 스틸 프레임': () => bracket(5, 3, 1, 1.2, '은색'),
      'ㄷ 스틸 프레임': () => { const side = (s) => along(plate(R(30, 10, 0, 0, 2), [[-5, 0, 2.75], [5, 0, 2.75]], 1.2), 'x').translate([s * 20, 0, 15]); return P(U(plate(R(41, 10), [[-10, 0, 2.75], [10, 0, 2.75]], 1.2), side(-1), side(1).translate([-1.2, 0, 0])), '은색') },
      '2열 4구 스틸 프레임': () => { const half = plate(R(30, 20, 15, 0, 2), grid(2, 2, 10, 2.75).map(([x, y, r]) => [x + 16, y, r]), 1.2); return P(U(half.rotate([0, -18, 0]), half.mirror([1, 0, 0]).rotate([0, 18, 0])), '은색') },
      '1열 6구 스틸 프레임': () => bracket(3, 3, 1, 1.2, '은색', 45),
      '1열 8구 스틸 프레임': () => bracket(4, 4, 1, 1.2, '은색', 40),
      '눈 블록': () => ({ body: U(cyl(8, 5, 0), cyl(2.5, 4, -3.9)), color: '검정', paints: [['흰자', ring(8, 4.5, 2, 4.9), '#f4f4f2'], ['눈동자', cyl(4.5, 2.3, 4.9), '#111111']], holes: [] }),
      '십자 드라이버': () => ({ body: along(cyl(5, 45, -45), 'x'), color: '#8cc7e8', paints: [['날', U(along(cyl(1.8, 50, 0), 'x'), box(5, 1, 3.6, 50, 0, -1.8)), '#b8bcc2']], holes: [] }),
      '스패너': () => P(E(CS([R(56, 6), C(7, -30, 0), C(7, 30, 0)]).subtract(CS([hexCS(7, -30, 0), R(10, 6, 36, 0)])), 3), '은색'),
      '중간바퀴': () => { const hub = plate(C(25, 0, 0, 40), [...[0, 60, 120, 180, 240, 300].map((a) => [15 * Math.cos(a * Math.PI / 180), 15 * Math.sin(a * Math.PI / 180), 2.75])], 5, 2).subtract(E(plus(5, 2), 12, -1)); return { body: ring(29, 24.9, 9), color: '검정', paints: [['휠', U(hub, ring(5, 3, 9)), '#d8dade']], holes: [] } },
      '큰기어': () => gear(32, '흰색', 4, 1.5), '중간기어': () => gear(20, '흰색', 4, 1.5), '작은기어': () => gear(8, '흰색', 0, 1.5),
      '캐터필러 휠': () => P(U(E(gearCS(10, 24, 19).subtract(C(16)), 8), ring(5, 0.1, 8), Array.from({ length: 10 }, (_, i) => box(12, 1.6, 4, 10.5, 0, 2).rotate([0, 0, i * 36]))).subtract(E(plus(5, 2), 12, -1)), '갈회색'),
      '캐터필러': () => P(U(plate(R(8, 36, 0, 0, 1), [[0, 0, 1.6]], 2), [-6, 6].map((y) => along(ring(4, 2.2, 3, -1.5), 'y').translate([6, y, 2])), [-6, 6].map((y) => box(6, 3, 2, 4.5, y, 0))).subtract(U(box(3, 3, 6, 0, 18, -2), box(3, 3, 6, 0, -18, -2))), '주황'),
      '캐터필러 타이어': () => P(U(box(36, 8, 2), [-3, -1, 1, 3].map((y) => box(36, 1, 1.2, 0, y * 0.95, 1.9)), box(5, 6, 2, -15, 0, -1.9), box(5, 6, 2, 15, 0, -1.9)), '진회색'),
      '렉 기어': () => P(U(plate(R(80, 10, 0, -2), [-35, -25, -15, -5, 15, 25, 35].map((x) => [x, -2, 2.75]), 5), E(poly([[-40, 3], [40, 3], ...Array.from({ length: 64 }, (_, i) => [40 - 1.25 * i, i % 2 ? 6 : 3.2])]), 5)), '흰색'),
      '스페이서': () => P(U(cyl(4, 8, 3), cyl(2.6, 14)).subtract(cyl(1.6, 20, -1)), '갈회색'),
      '크랭크': () => P(E(CrossSection.hull([C(7, -6, 0), C(7, 7, 0)]).subtract(CS([hexCS(5, -6, 0), hexCS(5, 6, 0)])), 5).add(cyl(2.5, 5, 4.9, 10, -3)), '갈회색'),
      '고정 축': () => axle(30, true), '중간 축': () => axle(50), '긴 축': () => axle(80),
      '짧은보스': () => P(E(C(5).subtract(plus(5, 2)), 4), '진회색'),
      '긴보스': () => P(U(E(C(4).subtract(plus(5, 2)), 12), E(C(5.5).subtract(plus(5, 2)), 2, 5)), '진회색'),
      '실리콘보스': () => washer(4.5, 1.8, '회색', 2.5),
      '너트': () => nut(6.5, 3, '진회색'),
      '짧은 볼트': () => bolt(6, 2, 3.6, '진회색'), '긴 볼트': () => bolt(10, 2, 3.6, '진회색'), 'M3 볼트': () => bolt(6, 1.5, 3, '은색'),
      '서보용 볼트': () => bolt(7, 1.1, 2.2, '검정'), '바퀴 고정 볼트': () => bolt(10, 1.4, 3, '검정'),
      '반구형 서포트': () => P(U(cyl(6, 7), Manifold.sphere(6, SEG).trimByPlane([0, 0, -1], 0), cyl(2.5, 4, 6.9)).rotate([0, 0, 0]), '진회색'),
      '고무줄': () => P(wire(loopPts(32, 10, 1, 0, 360), 1), '노랑'),
      '스티로폼 공': () => P(Manifold.sphere(20, 40), '분홍'),
      'J-ROBO 메인보드': () => board(62, 82, 12, '진회색', [['#f08a2c', btn(-11, 18, 7, 3)], ['#f08a2c', btn(11, 18, 7, 3)], ['#1c1d20', chip(0, 2, 22, 16, 1)], ['#d23a3a', chip(-8, -27, 9, 8, 6)], ['#d23a3a', chip(8, -27, 9, 8, 6)], ...[[-27, 14], [27, 14], [-27, -6], [27, -6], [-22, -27], [22, -27]].map(([x, y]) => ['#e8e8e4', chip(x, y, 5, 10, 5)])]),
      'J-ROBO 세컨드 메인보드': () => board(62, 82, 12, '진회색', [...[-14, 0, 14].map((x) => ['#f08a2c', btn(x, -10, 6, 3)]), ['#1c1d20', chip(0, 16, 9, 15, 4)], ['#d8d8d4', chip(-25, 10, 7, 22, 5)], ['#d8d8d4', chip(25, 10, 7, 22, 5)], ['#d23a3a', chip(-6, -32, 8, 8, 6)], ['#d23a3a', chip(6, -32, 8, 8, 6)]]),
      '메가스크래치 메인보드': () => board(56, 90, 1.6, '흰색', [['#1d1e22', chip(0, 16, 12, 12)], ['#1d1e22', chip(0, -10, 10, 10)], ['#c9ccd2', chip(0, 39, 10, 8, 5)], ['#1d1e22', chip(-23, 18, 7, 26, 7)], ['#1d1e22', chip(23, 18, 7, 26, 7)], ['#d23a3a', chip(-17, -40, 8, 9, 7)], ['#d23a3a', chip(17, -40, 8, 9, 7)], ['#c9ccd2', btn(-12, -26, 4, 6)], ['#c9ccd2', btn(12, -26, 4, 6)]], 1, [-25, 25].flatMap((x) => [-42, 42].map((y) => [x, y, 1.6]))),
      'DC모터': () => ({ body: U(box(36, 16, 18), box(10, 16, 8, -13, 0, 17.9), box(36, 3, 3, 0, 9, 7), [-10, 10].map((x) => U(cyl(3.4, 1.1, -1, x, 0), cyl(2.9, 4.1, -5, x, 0)).subtract(U(box(1.2, 8, 5.2, x, 0, -5.1), box(8, 1.2, 5.2, x, 0, -5.1))))), color: '검정', paints: [['축', along(E(plus(4.6, 2), 10), 'y').translate([3, 7.9, 9]), '#f2f0ea'], ['선', wire([[18, 0, 9], [28, 0, 7], [34, 6, 1]]), '#b5232c']], holes: [], join: true }),
      '파워 DC모터': () => motor('#e9e4e8'), '서보모터': () => motor('#c9c9cf'),
      '서보 혼 프레임': () => P(U(plate(CrossSection.hull([C(6, 0, 0), C(4, 36, 0)]), [8, 16, 24, 32].map((x) => [x, 0, 2]), 4), cyl(5, 3, -2.9)).subtract(cyl(1.3, 12, -5)), '#24344f'),
      '리모컨': () => { const o = poly([[-52, 30], [52, 30], [58, -26], [30, -32], [-30, -32], [-58, -26]]); const p = P(E(o, 16), '파란색'); const at = (ms) => U(ms).translate([0, 0, 16]); p.paints.push(['노랑', at([btn(-40, 4, 6), btn(40, 4, 6)]), '#f8dc12'], ['하늘', at([btn(-40, -12, 6), btn(40, -12, 6)]), '#53c6e8'], ['초록', at([-16, 0, 16].flatMap((x) => [btn(x, -2, 4.5), btn(x, -15, 4.5)])), '#58b947'], ['흰색', at([btn(-40, 20, 5), btn(-16, 20, 4), btn(0, 22, 4), btn(0, 11, 4), btn(16, 20, 4), btn(40, 20, 5)]), '#e9eaec']); return p },
      'IR센서': () => board(30, 42, 1.6, '빨강', [['#f4f4f4', btn(-6, 14, 4, 5)], ['#f4f4f4', btn(6, 14, 4, 5)], ['#1d1e22', chip(-7, -14, 10, 9, 8)], ['#1d1e22', chip(7, -14, 10, 9, 8)], ['#c9ccd2', btn(0, -3, 2.7, 1.5)]]),
      '적외선[IR] 센서': () => { const p = board(16, 42, 8, '검정', [['#9ea2a8', chip(0, -4, 12, 16, 1)], ['#3b3d42', btn(0, 14, 4, 2)]]); p.paints.push(['선', wire([[0, -21, 4], [-6, -30, 1], [-20, -28, 1], [-24, -6, 1], [-22, 14, 1]]), '#b5232c']); return p },
      'LED-녹색': () => sensorSky('#38b56a'), 'LED-적색': () => sensorSky('#e0353f'), '터치센서': () => sensorSky(null),
      '커넥트 보드': () => board(34, 48, 4, '흰색', [...[14, 0, -14].map((y) => ['#d23a3a', chip(-10, y, 9, 9, 6)]), ...[14, 0].map((y) => ['#f3ead6', chip(10, y, 9, 9, 6)]), ['#1d1e22', chip(3, -14, 12, 9, 5)], ['#1d1e22', btn(0, 4, 2.5)]]),
      '건전지케이스': () => board(66, 34, 16, '#c9c6ba', [['#8f8c82', chip(26, 0, 6, 8, 1)]], 4),
      '모터 케이블': () => cableLoop('#b5232c'),
      'USB 케이블': () => { const p = P(U(wire(loopPts(24, 15, 1.5, 20, 340), 1.5), wire(loopPts(18, 11, 1.5, 0, 360), 1.5)), '검정'); p.paints.push(['플러그', U(box(14, 12, 5, 30, 8, 0), box(12, 8, 4, 30, -8, 0)), '#3a3c40']); return p },
      'RC 바퀴': () => wheel(33, 26, 24, '검정', '#2f6fd0', 10, 40),
      '몬스터 바퀴': () => wheel(47, 40, 27, '검정', '#b3232f', 5, 28),
      '몬스터바퀴 허브': () => P(E(hexCS(12).subtract(hexCS(5)), 20), '#a81f3c'),
      '몬스터바퀴 볼트': () => bolt(30, 1.6, 3, '은색', true),
    }[base]
    return t?.()
  }
  return { // 큐보 4권에서 새로 생긴 부품
    // 큐보 4권 새 부품(교재 p.6 그림 비율, 10mm 격자). 볼트는 큐보 생성기 그대로.
    '5볼트': () => ({ tris: boltTriangles(5), color: '은색', paints: [], holes: [], pegs: [{ id: 'p1', r: 2, dir: [0, -1, 0], len: 5, pos: [0, -0.9, 0] }] }),
    '135도 브라켓': () => { // 금속판 두께 1·폭 10, 꺾임 135°, 구멍 2 + 3 (모서리 칸은 비움), 구멍은 큐보 목 2.75
      const arm = (len, n, sign) => box(len, 10, 1, sign * len / 2, 0, -0.5).subtract(U(Array.from({ length: n }, (_, i) => cyl(2.75, 3, -1.5, sign * 10 * (i + 1), 0))))
      const q = Math.SQRT1_2
      return { body: U(arm(25, 2, -1), arm(35, 3, 1).rotate([0, -45, 0]), along(cyl(0.5, 10, -5), 'y')).translate([0, 0, 0.5]).rotate([0, 0, 180]), color: '베이지', paints: [], join: true,
        holes: [...[1, 2].map((i) => ({ pos: [10 * i, 0, 0.5], dir: [0, 0, -1], len: 1, r: 2.75 })), ...[1, 2, 3].map((i) => ({ pos: [-10 * i * q, 0, 0.5 + 10 * i * q], dir: [-q, 0, -q], len: 1, r: 2.75 }))] } },
    '기어 프레임': () => { // 이빨 20개, 바깥 지름 68, 판 3. 5mm 간격 구멍이라 큐보 입구 3.5 는 겹쳐서, 볼트(반지름 2)가 지나는 2.1 로
      const tooth = poly([[29, -3], [34, -1.8], [34, 1.8], [29, 3]])
      const at = [[-10, 0], [0, 0], [10, 0], ...[-4.5, 0, 4.5].flatMap((y) => [[-20, y], [20, y]]), ...[-5, 0, 5].flatMap((x) => [-17.5, -9, 9, 17.5].map((y) => [x, y]))]
      const disc = CS([C(29.5, 0, 0, 60), ...Array.from({ length: 20 }, (_, i) => tooth.rotate(i * 18 + 90))])
      return { body: E(disc.subtract(CS([...at.map(([x, y]) => C(2.1, x, y)), R(11, 1, 0, 4.4), R(11, 1, 0, -4.4)])), 3), color: '검정', paints: [], join: true,
        holes: at.map(([x, y]) => ({ pos: [x, y, 1.5], dir: [0, 0, -1], len: 3, r: 2.1 })) } },
    '메타 모터혼': () => { // 20×10 판 3 + 육각 보스(서보 축: 큐보 규격 꼭짓점 2.5, 바닥 1). 아래 날개 2장은 기어 프레임의 홈(11×1, ±4.4)에 끼움 (4권 p.87 27번)
      const base = E(R(20, 10).subtract(C(2.1, -5, 0)), 3)
      const socket = cyl(2.5, 8, 1, 5, 0, 6)
      const body = U(base, cyl(4.5, 5, 3, 5, 0)).subtract(U(socket, cyl(2.1, 4, -1, 5, 0)))
      return { body: U(body, box(10.5, 0.9, 3.2, 5, 4.4, -3), box(10.5, 0.9, 3.2, 5, -4.4, -3), cyl(0.9, 1.2, 3, -7.9, 3.6), cyl(0.9, 1.2, 3, -2.1, 3.6)), color: '검정', paints: [], join: true,
        holes: [-5, 5].map((x) => ({ pos: [x, 0, 1.5], dir: [0, 0, -1], len: 3, r: x < 0 ? 2.1 : 2.5 })) } },
    '3P 연장핀': () => ({ body: box(2.5, 7.6, 2.5), color: '검정', paints: [['핀', U([-2.54, 0, 2.54].map((y) => box(13.6, 0.64, 0.64, 0, y, 0.93))), '#d8b65a']], holes: [], join: true }),
    'EVA 스펀지': () => ({ body: plate(R(120, 75), Array.from({ length: 11 }, (_, i) => [line(11, 10, i), 0, 2.1]), 2), color: '진회색', paints: [], holes: [] }),
    '리튬인산철 SET': () => { const cell = (x, y) => along(cyl(7.25, 50, -25), 'x').translate([x, y, 7.25]); return { body: U(cell(0, -9), cell(0, 9)), color: '검정', paints: [['더미', U(cell(0, 29), cell(0, 47)), '#2f7fd0'], ['충전기', box(78, 46, 20, 75, 19, 0).subtract(U(box(54, 16, 14, 77, 9, 6), box(54, 16, 14, 77, 29, 6))), '#303236']], holes: [], join: true } },
  }[name]?.()
}
function sensorMeta(kind) {
  const h = grid(5, 1, 7, 2.2).map(([x, , r]) => [x, -10, r])
  const p = board(36, 28, 2, '검정', [['#c9a23c', U(chip(-11, 8, 8, 6, 5), chip(11, 8, 8, 6, 5))], kind === 'led' ? ['#e9eaec', btn(0, 3, 3, 8)] : ['#c9ccd2', chip(0, 3, 10, 10, 4)], ...(kind === 'touch' ? [['#1d1e22', btn(0, 3, 3.2, 7)]] : [])], 1.5, h)
  p.paints.push(['테두리', E(R(36, 28, 0, 0, 1.5).subtract(R(33, 25, 0, 0, 1)), 2.4, -0.2), '#c9a23c'])
  return p
}
function sensorSky(led) {
  return board(16, 46, 6, '검정', [['#eceae6', chip(0, 0, 12, 42, 0.5)], led ? [led, btn(0, 12, 4, 7)] : ['#1d1e22', btn(0, 12, 3.2, 6)], ['#1d1e22', chip(0, -14, 9, 9, 6)], ['#8a8d92', btn(0, 0, 2.7, 2)]])
}
function gearFrame() {
  const holes = [...[-10, -5, 5, 10].map((x) => [x, 0, 2.2]), ...[-1, 1].flatMap((s) => [-6, 0, 6].flatMap((x) => [[x, s * 18, 2.2]])), [-20, 0, 2.2], [20, 0, 2.2], [0, 0, 2.2]]
  const o = gearCS(22, 32, 28).subtract(CS([R(10, 1.6, 0, 6), R(10, 1.6, 0, -6)]))
  return P(plate(o, holes, 3), '검정', { holes: holeInfo(holes, 3) })
}

// ── 눕혀서 가운데 맞추고 STL ──
const lay = (m) => m.rotate([-90, 0, 0])
function tris(m) { const g = m.getMesh(), t = new Float32Array(g.triVerts.length * 3); for (let i = 0; i < g.triVerts.length; i++) for (let k = 0; k < 3; k++) t[i * 3 + k] = g.vertProperties[g.triVerts[i] * g.numProp + k]; return t }
function bounds(t) { const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; t.forEach((v, i) => { lo[i % 3] = Math.min(lo[i % 3], v); hi[i % 3] = Math.max(hi[i % 3], v) }); return { lo, hi, mid: lo.map((v, k) => (v + hi[k]) / 2) } }
function build(p) {
  const body = p.tris ? Array.from(p.tris) : tris(lay(p.body)), b = bounds(body)
  const all = [body, ...p.paints.map((x) => tris(lay(x[1])))]
  all.forEach((t) => t.forEach((v, i) => { t[i] = v - b.mid[i % 3] }))
  const paints = p.paints.map(([name, , color], i) => { const t = all[i + 1], q = bounds(t); return { name, color, tris: t, at: { x: q.mid[0], y: q.lo[1] - (b.lo[1] - b.mid[1]), z: q.mid[2] } } })
  const turn = (v) => [v[0], v[2], -v[1]]
  const holes = p.holes.map((h, i) => ({ id: 'h' + (i + 1), pos: turn(h.pos).map((v, k) => +(v - b.mid[k]).toFixed(3) + 0), dir: turn(h.dir), len: h.len, r: h.r, through: true }))
  const pegs = p.pegs || []
  return { body, paints, holes, pegs, size: b.lo.map((v, k) => +(b.hi[k] - v).toFixed(1)) }
}

const args = process.argv.slice(2), WRITE = args.includes('--write'), only = args.filter((a) => !a.startsWith('--'))
const url = process.env.SUPABASE_URL + '/rest/v1/ivs_part_catalog', key = process.env.SUPABASE_SERVICE_ROLE_KEY
const H = { apikey: key, Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' }
const CATS = { meta: '4e7d356c-8952-44b9-ab00-f89a6a2f5203', sky: 'd44bbf99-1fe0-4a99-b8a9-ffcefd8039ff', cubo: '6fa8abd9-7684-47a2-bd7f-2bc9a6e3fbe6' }
const CUBO_NEW = ['5볼트', '135도 브라켓', '메타 모터혼', '기어 프레임', '3P 연장핀', 'EVA 스펀지', '리튬인산철 SET']
const b64 = (t) => 'data:application/octet-stream;base64,' + Buffer.from(trianglesToStl(t)).toString('base64')
const COLOR_NAME = (c) => (c.startsWith('#') ? null : c === '파란색' ? '파랑' : c)
const fails = [], backup = []
let done = 0, sum = 0
for (const [cat, id] of Object.entries(CATS)) {
  const get = async (q) => { for (let i = 0; ; i++) { const res = await fetch(`${url}?${q}`, { headers: H }); if (res.ok) return res.json(); if (i > 2) throw new Error('읽기 실패 ' + res.status) } }
  for (const head of await get(`select=id,name:data->>name&data->>category=eq.${id}`)) {
    const name = head.name
    if (cat === 'cubo' && !CUBO_NEW.includes(name)) continue
    if (only.length && !only.some((o) => name.includes(o) || cat === o)) continue
    let out
    try { const p = make(cat, name); if (!p) { fails.push(cat + ' ' + name + ': 모양 없음'); continue } out = build(p); out.color = p.color } catch (e) { fails.push(cat + ' ' + name + ': ' + e.message); continue }
    const chk = checkMesh(out.body), total = out.paints.reduce((n, q) => n + q.tris.length / 9, chk.triangles)
    if (chk.open || chk.same || !(chk.volume > 0)) fails.push(`${cat} ${name}: 짝없는 ${chk.open} 겹침 ${chk.same} 부피 ${chk.volume.toFixed(0)}`)
    for (const q of out.paints) { const b = bounds(q.tris); if (Math.max(...b.hi.map((v, k) => v - b.lo[k])) < 5) fails.push(`${cat} ${name}: 색칠 조각 ${q.name} 5mm 미만(뷰어가 1000배로 키움)`) }
    done++; sum += total
    if (total > Math.max(3000, out.holes.length * 530)) console.log('  삼각형 많음', cat, name, total, '구멍', out.holes.length)
    if (!WRITE) continue
    const [r] = await get(`select=id,data&id=eq.${head.id}`)
    const hex = HEX[out.color] || out.color
    const shape = (t, color, at, file, paint) => ({ ...at, op: 'add', rx: 0, ry: 0, rz: 0, type: 'import', color, ...(paint ? { paint: true } : {}), fileName: file, brightness: 100, fileDataUrl: b64(t) })
    const spec = { pitch: 10, margin: 5, thickness: out.size[1], boreRadius: out.holes[0]?.r || 0, holeCoords: [], holeLabels: [],
      shapes: [shape(out.body, hex, { x: 0, y: 0, z: 0 }, name + '.stl'), ...out.paints.map((q) => shape(q.tris, q.color, q.at, `${name}_${q.name}.stl`, true))] }
    const data = { ...r.data, color: COLOR_NAME(out.color) || r.data.color, size: `${out.size[0]}×${out.size[2]}×${out.size[1]}mm (교재 그림 추정)`, spec,
      connectors: { note: '교재 그림에서 추정', pegs: out.pegs, holes: out.holes, size: out.size, confidence: 'estimated' }, image_svg: null, primary_image: 'front' }
    delete data.thumbnail3d; delete data.thumbKey
    backup.push(r)
    fs.writeFileSync(new URL(`./DB백업/metasky_${process.env.RUN || 'run'}.json`, import.meta.url), JSON.stringify(backup))
    const w = await fetch(`${url}?id=eq.${r.id}`, { method: 'PATCH', headers: { ...H, Prefer: 'return=minimal' }, body: JSON.stringify({ data }) })
    if (!w.ok) fails.push(cat + ' ' + name + ': 저장 실패 ' + w.status)
  }
}
console.log((WRITE ? '저장' : '만듦'), done, '개 | 평균 삼각형', Math.round(sum / (done || 1)))
console.log(fails.length ? '실패 ' + fails.length + '\n' + fails.join('\n') : '실패 없음')
