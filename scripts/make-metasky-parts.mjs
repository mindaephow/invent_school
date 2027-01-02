// 메타·스카이 로보(J-Robo)·큐보 4권 새 부품의 3D 를 만들어 부품 행에 넣는다. 치수는 교재 그림에서 추정(구멍 간격 10mm = 큐보 기준).
//   node --env-file=.env.local scripts/make-metasky-parts.mjs [--write] [이름 일부 …]
import fs from 'node:fs'
import { isDeepStrictEqual } from 'node:util'
import Module from 'manifold-3d'
import { trianglesToStl } from '../app/lib/cubo-mesh-kit.js'
import { boltTriangles, nutTriangles } from '../app/lib/cubo-bolt-mesh.js'
import { EQ_BRICKS, EQ_BRICK } from '../app/lib/eq-brick-shapes.js'
import { EQ_FRAME_STD } from '../app/lib/eq-frame-mesh.js'
import { addPlate } from '../app/lib/cubo-plate-mesh.js'
import { blockTriangles } from '../app/lib/cubo-block-mesh.js'
import { makeKit } from '../app/lib/cubo-mesh-kit.js'
import { addBendLines } from '../app/lib/bend-lines.js'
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
const HEX = { 베이지: '#cfcabc', 파랑: '#4aa0ea', 흰색: '#e9eaec', 회색: '#9a9da1', 검정: '#35373b', 노랑: '#ffe34d', 빨강: '#e0182d', 은색: '#c9c8bf', 금색: '#c9a23c', 갈회색: '#7b6f66', 주황: '#f39a2b', 진회색: '#4c4f55', 분홍: '#e8dfe2', 하늘: '#9fd8ea', 파란색: '#2b6fb0' }
const P = (body, color, extra = {}) => ({ body, color, paints: [], holes: [], ...extra })

// ── 스카이 로보 프레임: 칸마다 육각 테두리, 2열 이상은 칸 사이 엇갈린 구멍 ──
// 스카이 규격(사용자 2026-12-22): 블록 13×13, 구멍 간격 13, 구멍 지름 4, 프레임 두께 3(육각 테두리 포함). 아래 모양 좌표는 간격 10 기준이라 평면만 K 배 한다.
const SK = { pitch: 13, holeR: 2, bigR: 3, t: 3 }, K = SK.pitch / 10
const skyBore = () => CS([C(2.05, 0, 0, 6), R(5.4, 1.4)])   // 스카이 축 구멍: 가운데 육각 + 양옆 납작한 홈(책1 5쪽). 축은 육각기둥(사용자 2026-12-22) — 십자 아님
function skyFrame(cols, rows, color) {
  const holes = grid(cols, rows, SK.pitch, SK.holeR)
  if (rows > 1) holes.push(...grid(cols - 1, rows - 1, SK.pitch, SK.holeR))
  if (cols >= 5 || rows > 1) { const bj = rows === 5 ? 2 : 0, bi = (cols - 1) / 2, h = holes.find(([x, y]) => Math.abs(x - line(cols, SK.pitch, bi)) < 0.01 && Math.abs(y - line(rows, SK.pitch, bj)) < 0.01); if (h) h[2] = SK.bigR }   // 책 4쪽 부품리스트: 큰 구멍 하나 — 1열은 가운데, 2·3열은 아랫줄 가운데, 5열은 한가운데(축·볼트 통과용)
  const outline = R(cols * SK.pitch, rows * SK.pitch, 0, 0, 1.3)
  // 무늬(책 부품 그림, 사용자 2026-12-22): 가장자리 테두리 + 구멍마다 육각 테두리 + 바깥 줄 구멍의 둥근 턱 + 이웃 구멍 사이 비스듬한 살. 바탕판은 앞뒤 0.8 씩 낮다
  const AF = 8.6, W = 0.8, main = (x, y) => Math.abs(((x - line(cols, SK.pitch, 0)) / SK.pitch) % 1) < 0.01 && Math.abs(((y - line(rows, SK.pitch, 0)) / SK.pitch) % 1) < 0.01
  const hexes = CS(holes.map(([x, y]) => hexCS(AF, x, y))), inner = CS(holes.map(([x, y]) => hexCS(AF - 2 * W, x, y)))
  const ribs = holes.flatMap(([x, y], i) => holes.slice(i + 1).filter(([u, v]) => Math.hypot(u - x, v - y) < SK.pitch * 0.75).map(([u, v]) => CrossSection.hull([C(W / 2, x, y, 4), C(W / 2, u, v, 4)])))
  if (rows === 1) ribs.push(...holes.flatMap(([x, y]) => [-1, 1].flatMap((a) => [-1, 1].map((b) => CrossSection.hull([C(W / 2, x, y, 4), C(W / 2, x + a * SK.pitch / 2, y + b * SK.pitch / 2, 4)])))))
  const frameEdge = outline.subtract(R(cols * SK.pitch - 2 * W, rows * SK.pitch - 2 * W, 0, 0, 1))
  const collars = CS(holes.filter(([x, y, r]) => main(x, y) && r === SK.holeR).map(([x, y, r]) => C(r + 1.25, x, y, 12).subtract(C(r + 0.6, x, y, 12))))
  const net = CS([frameEdge, hexes.subtract(inner), CS(ribs).subtract(inner).intersect(outline), collars]).subtract(CS(holes.map(([x, y, r]) => C(r + 0.02, x, y)))).simplify(0.01)
  return P(U(plate(outline, holes, SK.t - 1.6, 0.8), E(net, SK.t)), color, { holes: holeInfo(holes, SK.t) })
}
function bentSky(color) { // 책 4·10쪽 작은 상자 그림: 가로 6구 + 대각 3구. 꺾이는 점은 6번째 구멍에서 d(9.2mm) 뒤, 7번째 구멍은 꺾이는 점에서 다시 d. 바깥 모서리는 각지고 대각 끝은 팔에 수직으로 잘림(둥근 끝 아님)
  const a = [[-30, 0], [-20, 0], [-10, 0], [0, 0], [10, 0], [20, 0]], k = Math.SQRT1_2, d = 10 * k, c = 20 + d
  const pts = [...a, ...[0, 1, 2].map((i) => [c + (d + 10 * i) * k, -(d + 10 * i) * k])]
  const m = 5 * Math.tan(Math.PI / 8), e = [c + (d + 25) * k, -(d + 25) * k]
  const outline = poly([[-35, 5], [c + m, 5], [e[0] + 5 * k, e[1] + 5 * k], [e[0] - 5 * k, e[1] - 5 * k], [c - m, -5], [-35, -5]]).offset(-1, 'Round').offset(1, 'Round')   // 모서리 반지름 1
  return stdPlate(outline, pts, color, [[0, 0, SK.bigR]])   // 책: 가로 4번째 구멍이 크다
}
function arcSky() { // 구멍 6개(책 4쪽 부품리스트 둥근 프레임 6구), 이웃 구멍 직선거리 10
  const r = 5 / Math.sin(8 * Math.PI / 180), at = (a) => [r * Math.sin(a * Math.PI / 180), r * Math.cos(a * Math.PI / 180) - r + 4]
  const segs = []
  for (let a = -40; a < 40; a += 4) segs.push(CrossSection.hull([a, a + 4].map((d) => C(5, ...at(d)))))
  return stdPlate(CS(segs), [-40, -24, -8, 8, 24, 40].map(at), '노랑')
}
function skyShape(outline, holes, slot) { // 반지름 2 미만은 나사 구멍, 나머지는 규격 구멍
  return stdPlate(slot ? outline.subtract(slot) : outline, holes.filter((h) => h[2] >= 2), '노랑', holes.filter((h) => h[2] < 2).map(([x, y]) => [x, y, 1.1]))
}
// L 자: 바닥 n칸 + 세운 m칸
function bracket(na, nb, wCols, t, color, angle = 90, r = 2.2, pt = 10, off = 0, hr = 0, ww = 0) { // pt = 구멍 간격(메타 10, 스카이 13 = EQ 규격)
  const w = ww || wCols * pt
  r = hr || (pt === 10 ? 2.75 : pt === 5 ? 2 : SK.holeR)   // pt 5 = 메타 39브라켓(책 그림: 모터 귀 구멍 10mm = 3×3 의 1·3줄, 2026-12-23)
  const arm = (n, o = 0) => plate(R(n * pt + o, w, (n * pt + o) / 2, 0, 2), Array.from({ length: n }, (_, i) => Array.from({ length: wCols }, (_, j) => [o + pt / 2 + i * pt, line(wCols, pt, j), r])).flat(), t)
  const up = arm(nb).rotate([0, -angle, 0])
  const all = U(arm(na, off).mirror([1, 0, 0]), up, ...(hr && angle === 90 ? [] : [along(cyl(t / 2, w, -w / 2, 0, -t / 2, 8), 'y')]))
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
// 메타 직사각형 프레임(교재 1·2·3단계 부품리스트 그림, 간격 5·가장자리 4 = 115프레임 78×8 사용자 치수): 금색 판, 검은 면은 금색 칸 줄
// (7열=4번, 11열=6번, 15열=8번, 23열=8·16번)로 나뉜다. 번호는 위아래, 행 글자는 1행이면 A 를 1번 쪽 끝만(사용자), 3행이면 양옆 A·B·C(책 그림).
// 뒷면은 좌우 대칭. 책의 ROSSI·로고 글씨는 사용자 지시로 뺌. 구멍 지름 3·두께 2 는 추정
const SEG7 = { 0: 'abcdef', 1: 'bc', 2: 'abdeg', 3: 'abcdg', 4: 'bcfg', 5: 'acdfg', 6: 'acdefg', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg', A: 'abcefg', C: 'adef', E: 'adefg', F: 'aefg', G: 'acdef', H: 'bcefg' }
const glyphs = (text, x, y) => CS([...String(text)].flatMap((c, i, all) => {
  const cx = x + (i - (all.length - 1) / 2) * 1.1, h = (dy) => R(0.8, 0.25, cx, y + dy), v = (dx, dy) => R(0.25, 0.82, cx + dx, y + dy)
  const bar = { a: h(0.575), g: h(0), d: h(-0.575), f: v(-0.275, 0.2875), b: v(0.275, 0.2875), e: v(-0.275, -0.2875), c: v(0.275, -0.2875) }
  if (c === 'B' || c === 'D') {   // 7세그먼트로는 8·0 과 같아져서 오른쪽을 안으로 들인 모양
    const short = (dy) => R(0.6, 0.25, cx - 0.1, y + dy), side = (dy, len) => R(0.25, len, cx + 0.28, y + dy)
    return [bar.f, bar.e, short(0.575), short(-0.575), ...(c === 'B' ? [short(0), side(0.29, 0.45), side(-0.29, 0.45)] : [side(0, 0.95)])]
  }
  return [...SEG7[c]].map((k) => bar[k])
}))
function metaFrame(n, rows) {
  const w = 5 * n + 3, d = 5 * rows + 3, holes = grid(n, rows, 5, 1.5), x = (i) => line(n, 5, i)
  const p = P(plate(R(w, d, 0, 0, 1.5), holes, 2), '금색', { holes: holeInfo(holes, 2) })
  const gold = n === 23 ? [7, 15] : [(n - 1) / 2], cuts = [-w / 2 + 2.2, ...gold.flatMap((i) => [x(i) - 2.6, x(i) + 2.6]), w / 2 - 2.2]
  const face = CS(Array.from({ length: cuts.length / 2 }, (_, k) => R(cuts[2 * k + 1] - cuts[2 * k], d - 4.5, (cuts[2 * k] + cuts[2 * k + 1]) / 2, 0))).subtract(CS(holes.map(([hx, hy]) => C(1.5, hx, hy))))
  const side = w / 2 - 1.1, letters = rows === 1 ? [['A', -side, 0]] : [5, 0, -5].flatMap((y, i) => [-side, side].map((sx) => ['ABC'[i], sx, y]))
  const marks = [...Array.from({ length: n }, (_, i) => [[i + 1, x(i), d / 2 - 1.1], [i + 1, x(i), 1.1 - d / 2]]).flat(), ...letters]
  const front = CS(marks.map(([t, mx, my]) => glyphs(t, mx, my))), back = CS(marks.map(([t, mx, my]) => glyphs(t, 0, 0).mirror([1, 0]).translate([-mx, my])))
  p.paints.push(['검은면', U(E(face, 0.2, 2), E(face, 0.2, -0.2)), '#1d1e22'], ['글자', U(E(front, 0.2, 2), E(back, 0.2, -0.2)), '#3a3428'])
  p.pitch = 5
  return p
}
// 프로보 테크닉 프레임(사용자 2026-12-23 "메타와 맞춰" — 간격 5·구멍 3·두께 2·폭 5n+3 은 메타와 같고, 색은 아이보리 바탕에 검은 무늬(부품규격.md)).
// 무늬 = 교재 1권 8쪽 부품리스트(8X12·11·15·3X15)·5권 10쪽(12X16)·6권 10쪽(7X11·15X23). 칸·줄 번호는 1부터. 5·7·9·3X7·3X23 은 같은 무늬로 본 것, 7X11 창 크기는 추정
function technicFrame(n, rows) {
  const s = rows === 8 && n === 12 ? 10 : 5   // 8X12 만 간격 10(사용자 2026-12-23, 책 00·07 확인)
  const w = s * (n - 1) + 8, d = s * (rows - 1) + 8, x = (i) => line(n, s, i - 1), y = (j) => line(rows, s, j - 1)
  const span = (c0, c1, r0, r1) => R(x(c1) - x(c0) + s, y(r1) - y(r0) + s, (x(c0) + x(c1)) / 2, (y(r0) + y(r1)) / 2)
  const win = rows === 12 && n === 16 ? [6, 11, 6, 7] : rows === 7 && n === 11 ? [3, 9, 3, 5] : null
  const holes = grid(n, rows, s, 1.5).filter(([hx, hy]) => !win || hx < x(win[0]) - 1 || hx > x(win[1]) + 1 || hy < y(win[2]) - 1 || hy > y(win[3]) + 1)
  let body = R(w, d, 0, 0, 1.5)
  if (win) body = body.subtract(span(...win))
  const p = P(plate(body, holes, 2), '#efeadb', { holes: holeInfo(holes, 2) })
  const mid = (n + 1) / 2, black = [R(w - 0.6, d - 0.6, 0, 0, 1.2).subtract(R(w - 1.8, d - 1.8, 0, 0, 0.8))]
  if (rows === 1) {
    black.push(R(4.8, 4.8, x(mid), 0).subtract(R(3.6, 3.6, x(mid), 0)))
    if (n === 11 || n === 15) black.push(R(0.5, d - 1.2, (x(n === 11 ? 4 : 6) + x(n === 11 ? 5 : 7)) / 2, 0))
  } else if (rows === 3) black.push(span(1, n, 2, 2), span(mid, mid, 1, 3))
  else if (rows === 8) black.push(span(6, 7, 1, 8), span(1, 12, 4, 5))
  else if (rows === 12) black.push(span(4, 5, 1, 12), span(12, 13, 1, 12), span(1, 16, 4, 5), span(1, 16, 8, 9))
  else if (rows === 15) black.push(span(12, 12, 1, 15), span(1, 23, 8, 8))
  if (win) black.push(span(...win).offset(0.7).subtract(span(...win)))
  let face = CS(black)
  face = face.intersect(body).subtract(CS(holes.map(([hx, hy]) => C(1.5, hx, hy))))
  p.paints.push(['검은무늬', U(E(face, 0.2, 2), E(face, 0.2, -0.2)), '#1d1e22'])
  p.pitch = s
  return p
}
// 메타 메인프레임(교재 1단계 2쪽 부품리스트 그림, 짧은 쪽 78 = 115프레임 길이, 사용자 2026-12-23): 긴 쪽 118 = 구멍 줄 110 + 가장자리 4(책 그림 비율과 323프레임 길이에 맞음, 추정).
// 구멍 세로줄 13(10 간격 + 가운데) × 가로줄 9, 지름 3(추정). 양면 모두 금색(사용자 2026-12-30, 교재 met06 2번): 검은 바깥 테두리(2)·가운데 검은 띠·네 칸 검은 둥근 사각 선, 테두리 위에 금색 번호 위아래 1~12·양옆 A~H. 뒷면은 좌우 대칭. META 글씨는 넣지 않음
function metaMain() {
  const xs = [-55, -45, -35, -25, -15, -5, 0, 5, 15, 25, 35, 45, 55], ys = [-35, -25, -15, -5, 0, 5, 15, 25, 35]
  const holes = ys.flatMap((y) => xs.map((x) => [x, y, 1.5]))
  const p = P(plate(R(118, 78, 0, 0, 1.5), holes, 2), '금색', { holes: holeInfo(holes, 2) })
  const cut = CS(holes.map(([x, y]) => C(1.5, x, y)))
  const lines = [-1, 1].flatMap((sx) => [-1, 1].map((sy) => R(43.5, 23.6, sx * 29.8, sy * 20.5, 3).subtract(R(42.7, 22.8, sx * 29.8, sy * 20.5, 2.6))))
  const black = U(E(CS([R(118, 78, 0, 0, 1.5).subtract(R(114, 74, 0, 0, 0.8)), R(3.4, 78, 0, 0, 0), ...lines]).subtract(cut), 0.2, 2), E(CS([R(118, 78, 0, 0, 1.5).subtract(R(114, 74, 0, 0, 0.8)), R(3.4, 78, 0, 0, 0), ...lines]).subtract(cut), 0.2, -0.2))
  const marks = [...xs.filter((x) => x).flatMap((x, i) => [[i + 1, x, 38], [i + 1, x, -38]]), ...ys.filter((y) => y).reverse().flatMap((y, i) => [-57.9, 57.9].map((x) => ['ABCDEFGH'[i], x, y]))]
  const front = CS(marks.map(([t, x, y]) => glyphs(t, x, y))), back = CS(marks.map(([t, x, y]) => glyphs(t, 0, 0).mirror([1, 0]).translate([-x, y])))
  // 뒷면은 밝은 회색(사용자 2027-01-02: 앞뒤 색이 달라야 판단하기 좋다. 책은 검정이지만 너무 어둡다)
  p.paints.push(['뒷면', E(R(114, 74, 0, 0, 0.8).subtract(cut).subtract(CS([R(3.4, 78, 0, 0, 0), ...lines])), 0.1, -0.1), '#c9ccd1'])
  p.paints.push(['검은선', black, '#1d1e22'], ['글자', U(E(front, 0.3, 2), E(back, 0.3, -0.3)), '#d8c27e'])
  p.pitch = 5
  return p
}
// 메타 금속 브라켓
// 날개 규칙(사용자 2026-12-23): 구멍 2개 = 간격 10, 3개 = 간격 5. 구멍 지름 3 = 프레임과 같음(추정)
// 메타 브라켓 규격(사용자 2026-12-23): 두께 1, 날개 폭 9(프레임 8 + 두께 1), 날개 길이 = 9 + 피치×(구멍-1), 구멍은 날개 끝에서 4 부터 피치대로(꺾인 모서리에서 5)
// 메타 브라켓: 꺾임에서 첫 구멍까지 BEND = 프레임 끝~구멍 4 + 여유 1.5(사용자 2026-12-30), 구멍에서 날개 끝까지 4. 테크닉은 5 그대로(e 인자)
const BEND = 5.5
const mArm = (n, p, w = 9, ys = [0], e = BEND) => { const L = 4 + e + p * (n - 1); return plate(R(L, w, L / 2, 0, 2), Array.from({ length: n }, (_, i) => ys.map((y) => [e + i * p, y, 1.5])).flat(), 1) }
const mHoles = (n, p, deg, ys = [0], e = BEND) => Array.from({ length: n }, (_, i) => ys.map((y) => { const x = e + i * p, v = [x, y, 0.5]; return { pos: deg === null ? [-x, y, 0.5] : rotY(v, deg), dir: deg === null ? [0, 0, 1] : rotY([0, 0, 1], deg), len: 1, r: 1.5 } })).flat()
const mL = (na, pa, nb, pb, color = '은색', e = BEND) => Object.assign(P(U(mArm(na, pa, 9, [0], e).mirror([1, 0, 0]), mArm(nb, pb, 9, [0], e).rotate([0, -90, 0])), color), { holes: [...mHoles(na, pa, null, [0], e), ...mHoles(nb, pb, -90, [0], e)] })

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
// EQ 브릭(위아래 돌기·앞뒤 관통 구멍·양 끝 나사 구멍) 그대로(간격 13mm, 사용자 "스카이 블록은 EQ 와 같다"). EQ 좌표는 y 가 위, 구멍 위치는 build 가 z 위 좌표를 받으니 (a,b,c)→(a,-c,b) 로 바꿔 준다.
// 스카이 블록 구멍 배치 = 책 4쪽 부품리스트(2~5단): 반 칸(6.5)마다 자리 2n-3개, 양 끝 자리는 관통 안 되는 고리(오목), 안쪽 2n-5개만 관통 구멍. 그 밖은 EQ 브릭과 같다.
function skyBrick(n) {
  const M = wasm.Manifold, B = EQ_BRICK, S = EQ_FRAME_STD, P = SK.pitch, W = 13, T = 13, R = SK.holeR, L = n * P   // 블록 13×13(사용자 2026-12-22). 돌기 높이 = 프레임 두께. EQ 공용 값은 안 고친다
  const cyl = (r, h) => M.cylinder(h, r, r, S.seg, true)
  const tubes = n === 1 ? [0] : Array.from({ length: 2 * n - 3 }, (_, i) => (i - (n - 2)) * (P / 2)), thru = n === 1 ? tubes : tubes.slice(1, -1), blind = n === 1 ? [] : [tubes[0], tubes[tubes.length - 1]]
  let body = M.cube([L, W, T], true)
  for (const d of [1, -1]) body = body.subtract(M.cube([L - 2 * B.rim, W - 2 * B.rim, 2 * B.deep], true).translate([0, 0, d * (T / 2)]))
  body = M.union([body, ...tubes.map((x) => cyl(B.tubeR, T).translate([x, 0, 0]))])
  if (thru.length) body = body.subtract(M.union(thru.map((x) => cyl(R, T + 2).translate([x, 0, 0]))))
  for (const x of blind) for (const d of [1, -1]) body = body.subtract(cyl(R, 3).translate([x, 0, d * (T / 2)]))   // 끝 자리는 양면 오목만(깊이 1.5)
  for (const d of [1, -1]) body = body.subtract(cyl(B.screwR, 2 * B.screwDeep).rotate([0, 90, 0]).translate([(d * L) / 2, 0, 0]))
  const cells = Array.from({ length: n }, (_, i) => (i - (n - 1) / 2) * P)
  const pegs = [1, -1].flatMap((d) => cells.map((x) => ({ pos: [x, d * (W + SK.t) / 2, 0], dir: [0, d, 0], len: SK.t, r: B.pegR })))
  body = M.union([body, ...pegs.map((q) => cyl(B.pegR, SK.t + 0.4).rotate([90, 0, 0]).translate([q.pos[0], q.pos[1] - q.dir[1] * 0.2, 0]))])
  const holes = [...thru.map((x) => ({ pos: [x, 0, 0], dir: [0, 0, 1], len: T, r: R })), ...[1, -1].map((d) => ({ pos: [(d * (L - B.screwDeep)) / 2, 0, 0], dir: [-d, 0, 0], len: B.screwDeep, r: B.screwR, through: false }))]
  return { solid: body, holes, pegs }
}
const skyBlock = (n) => {
  const s = 1, r = skyBrick(n), to = (v) => [v[0] * s, -v[2] * s, v[1] * s]
  // 칸마다 떼어 낼 수 있게 칸 경계에 세로 홈(책 부품리스트·사진: 앞뒤 면 칸 경계선). 폭 1, 깊이 0.8 — 책에 치수가 없어 눈대중
  for (let i = 0; i < n - 1; i++) for (const d of [1, -1]) r.solid = r.solid.subtract(wasm.Manifold.cube([1, 13, 1.6], true).translate([(i - (n - 2) / 2) * 13, 0, d * 6.5]))
  // 홈 둘(사용자 2026-12-22 책 11번): ① 앞뒤 면 양 끝의 ㄷ자 홈(오목한 면에 ㄷ자 살) ② 윗면·아랫면 가장자리 칸 경계의 반원 홈. 치수는 눈대중
  for (const d of [1, -1]) for (const e of [1, -1]) {
    const bar = (w, h, x, y) => wasm.Manifold.cube([w, h, 3], true).translate([e * x, y, d * 5])
    const x0 = n * 13 / 2 - 4.6
    r.solid = wasm.Manifold.union([r.solid, bar(0.9, 6.1, x0, 0), bar(3.8, 0.9, x0 + 1.9, 2.6), bar(3.8, 0.9, x0 + 1.9, -2.6)])
  }
  for (let i = 0; i < n - 1; i++) for (const y of [1, -1]) for (const z of [1, -1]) r.solid = r.solid.subtract(wasm.Manifold.cylinder(3, 1.8, 1.8, 16, true).rotate([90, 0, 0]).translate([(i - (n - 2) / 2) * 13, y * 6.5, z * 6.5]))
  for (const x of [1, -1]) for (const z of [1, -1]) r.solid = r.solid.subtract(wasm.Manifold.cylinder(3, 1.8, 1.8, 16, true).rotate([0, 90, 0]).translate([x * n * 13 / 2, 0, z * 6.5]))   // 끝면 양옆 가장자리 가운데 반원 홈(사용자 2026-12-22)
  return { tris: tris(r.solid.scale([s, s, s])), color: '갈회색', paints: [],
    holes: r.holes.map((h) => ({ pos: to(h.pos), dir: [h.dir[0], -h.dir[2], h.dir[1]], len: h.len * s, r: h.r * s })),
    pegs: r.pegs.map((q, i) => ({ id: 'p' + (i + 1), r: q.r * s, len: q.len * s, pos: q.pos.map((v) => v * s), dir: q.dir })) }
}
const cuboBolt = (len) => ({ tris: boltTriangles(len), color: '진회색', paints: [], holes: [], pegs: [{ id: 'p1', r: 2, dir: [0, -1, 0], len, pos: [0, -0.9, 0] }] })

// 납작하지 않은 모양(L·호·꺾임)도 스카이 프레임 구멍: 두께 4, 구멍 반지름 2.6(큐보 값 아님, 2026-12-19 정정)
const stdCut = (pts) => U(pts.map(([x, y]) => cyl(SK.holeR, 6, -1, x, y)))
const stdPlate = (outline, std0, color, small0 = []) => {
  const std = std0.map(([x, y]) => [x * K, y * K]), small = small0.map(([x, y, r]) => [x * K, y * K, r])   // 좌표는 간격 10 기준 → 13
  return P(E(outline.scale([K, K]), SK.t).subtract(U(stdCut(std), small.map(([x, y, r]) => cyl(r, 7, -1, x, y)))), color, { holes: holeInfo(std.map(([x, y]) => [x, y, SK.holeR]), SK.t), join: true })
}
// 여러 열 프레임: 10mm 격자 + 책 그림의 가운데 엇갈린 구멍(대각 간격 7.07 > 입구 지름 7)
const rowsFrame = skyFrame
// ── 스카이 전용: 연결점(돌기·구멍) 더하기. 아래 cat === 'sky' 구간 항목에서만 쓴다(메타·큐보 구간과 공용 함수는 고치지 않는다, 사용자 2026-12-20) ──
// 좌표는 모양을 만든 좌표(z 위) 그대로 적는다. 구멍은 build() 가, 돌기는 여기서 눕힌 좌표로 바꿔 준다. 값은 교재 그림에서 만든 모양에서 읽은 추정(confidence estimated).
const skyTurn = (v) => [v[0], v[2], -v[1]]
const hz = (x, y, z, len, r, dir = [0, 0, 1]) => ({ pos: [x, y, z], dir, len, r })
const rotY = (v, d) => { const a = d * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); return [v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c] }
function skyC(p, { holes = [], pegs = [] }) {
  p.holes = [...(p.holes || []), ...holes]
  if (pegs.length) { const b = bounds(tris(lay(p.body))), n = (p.pegs || []).length; p.pegs = [...(p.pegs || []), ...pegs.map((q, i) => ({ id: 'p' + (n + i + 1), r: q.r, len: q.len, pos: skyTurn(q.pos).map((v, k) => +(v - b.mid[k]).toFixed(3) + 0), dir: skyTurn(q.dir) }))] }
  return p
}
function skyBottomPegs(p, xy) { // 바닥(z=0 면)에 프레임 구멍에 끼우는 돌기: 반지름 2(구멍 2.1 에 들어감), 길이 3 — 책 그림에 치수 없어 추정
  p.body = U(p.body, xy.map(([x, y]) => cyl(2, 3, -3, x, y)))
  return skyC(p, { pegs: xy.map(([x, y]) => ({ pos: [x, y, -1.5], dir: [0, 0, -1], r: 2, len: 3 })) })
}
function bracketHoles(na, nb, wCols, t, angle, pt, off = 0) { // bracket() 의 두 팔 구멍(밑판은 x 거울, 세운 팔은 y 축으로 -angle 회전, 90° 미만은 z 축 180° 돌림)
  const arm = (n, f, o = 0) => Array.from({ length: n }, (_, i) => Array.from({ length: wCols }, (_, j) => f([o + pt / 2 + i * pt, line(wCols, pt, j), t / 2]))).flat()
  const hs = [...arm(na, ([x, y, z]) => ({ pos: [-x, y, z], dir: [0, 0, 1] }), off), ...arm(nb, (q) => ({ pos: rotY(q, -angle), dir: rotY([0, 0, 1], -angle) }))]
  return hs.map((h) => (angle < 90 ? { pos: [-h.pos[0], -h.pos[1], h.pos[2]], dir: [-h.dir[0], -h.dir[1], h.dir[2]] } : h)).map((h) => ({ ...h, len: t, r: SK.holeR }))
}
// PCB: 10mm 자리는 규격 구멍, 책에 있는 5mm 사이 구멍은 작은 구멍(1.3)
const pcbStd = (outline, pts) => { const x0 = Math.min(...pts.map((q) => q[0])), y0 = Math.min(...pts.map((q) => q[1])), on = (v) => Math.abs(v / 10 - Math.round(v / 10)) < 0.01
  const std = pts.filter(([x, y]) => on(x - x0) && on(y - y0)); return stdPlate(outline, std, '빨강', pts.filter((q) => !std.includes(q)).map(([x, y]) => [x, y, 1.3])) }

// ── 회전체: 볼트·너트·와셔·서포트 ──
const cross = (size, z, h) => U(box(size, size / 4, h, 0, 0, z), box(size / 4, size, h, 0, 0, z))
const thread = (r, len, z = 0) => U(cyl(r - 0.3, len, z), Array.from({ length: Math.floor(len / (len > 20 ? 2.4 : 1.2)) }, (_, i) => cyl(r, 0.6, z + 0.3 + i * (len > 20 ? 2.4 : 1.2))))
function bolt(len, r, headR, color, flange, headH = 2) {
  const head = U(flange ? cyl(headR + 1, 0.7, len) : null, Manifold.cylinder(headH, headR, headR * 0.6, SEG).translate([0, 0, len])).subtract(cross(headR * 1.5, len + headH / 2, 2))
  return P(U(thread(r, len + 0.1), head), color, { pegs: [{ id: 'p1', r, dir: [0, -1, 0], len, pos: [0, -headH / 2, 0] }] })   // 나사 중심(몸통 가운데 -1), 끝이 -y 로 향함(큐보 8볼트와 같은 규약)
}
const nut = (af, h, color, insert, r = 2) => { const p = P(E(hexCS(af).subtract(C(r)), h), color); if (insert) p.body = U(p.body, ring(af / 2 - 0.4, r, 1.8, h - 0.1)); return p }
const washer = (ro, ri, color, t = 1) => P(ring(ro, ri, t), color)
// 메타 서포트·볼트·너트: 구멍 지름 3·간격 5 에 맞춤(사용자 2026-12-23) — 축 3, 머리·와셔 5, 육각 대변 4.3(모서리 5). 값은 추정
const support = (len, color) => P(U(E(hexCS(4.3).subtract(C(1.5)), len), thread(1.5, 5, -5).translate([0, 0, 0.1])), color)
const doubleSupport = (len) => P(E(hexCS(6).subtract(C(1.6)), len), '진회색')

// ── 기어·바퀴·축 ──
const gearCS = (n, rt, rr) => poly(Array.from({ length: n }, (_, i) => [[rr, 0], [rt, 0.2], [rt, 0.45], [rr, 0.65]].map(([r, f]) => { const a = 2 * Math.PI * (i + f) / n; return [r * Math.cos(a), r * Math.sin(a)] })).flat())
const plus = (w, t) => CS([R(w, t), R(t, w)])
// 메타: 바퀴·톱니바퀴는 서보모터 육각 돌기에 끼운다(사용자 2026-12-22). 크기 = 큐보 서보혼 육각(꼭짓점 2.5)
const META_HEX = () => hexCS(2.5 * Math.sqrt(3))
const metaHole = (p, z, len) => { p.lines = '#9a9da1'; p.holes = [hz(0, 0, z, len, 2.5), ...p.holes]; return p }
// 메타 모터 혼(1권 7·8·15쪽 그림, 사용자 2026-12-30 "책대로"): 구멍 간격 10 은 확정, 나머지 치수는 추정. z 작은 쪽 = 프레임이 얹히는 면, z 큰 쪽 = 모터 쪽
function metaHorn() {
  const flat = E(R(22, 12.2).subtract(CS([C(1.5, -5.3, 0), C(1.5, 4.7, 0)])), 2, 3)
  const lips = E(R(22, 12.2).intersect(R(11, 20, 5.5)).subtract(R(30, 9.2)), 2, 1)   // 축 쪽 절반의 양옆 턱(폭 1.5, 안쪽 사이 9.2, 높이 2 = 프레임 두께, 사용자 2027-01-02). 판과 같은 윤곽에서 잘라 옆면이 어긋나지 않게
  // 육각 주머니(깊이 5 = 축 길이)는 90° 돌린다: 혼의 긴 축(x)은 모터의 긴 축(x)과 직각으로 끼워진다
  const body = U(flat, lips, cyl(6, 5, 5, 4.7, 0)).subtract(E(META_HEX().rotate(90).translate([4.7, 0]), 5.1, 5))
  return skyC(P(body, '검정'), { holes: [hz(-5.3, 0, 4, 2, 1.5), hz(4.7, 0, 4, 2, 1.5), { ...hz(4.7, 0, 7.5, 5, 2.5, [0, 0, -1]), through: false }] })
}
// 큐보 부품 행의 3D(STL)를 읽어 가운데를 원점으로 옮긴 Manifold
function cuboStl(file) {
  const b = fs.readFileSync(new URL(`./콜로지칼원본STL/${file}.stl`, import.meta.url)), v = new Float32Array(b.readUInt32LE(80) * 9)
  for (let i = 0; i < v.length; i++) v[i] = b.readFloatLE(84 + Math.floor(i / 9) * 50 + 12 + (i % 9) * 4)
  const mid = [0, 1, 2].map((a) => { let lo = Infinity, hi = -Infinity; for (let i = a; i < v.length; i += 3) { lo = Math.min(lo, v[i]); hi = Math.max(hi, v[i]) } return (lo + hi) / 2 })
  v.forEach((x, i) => { v[i] = Math.round((x - mid[i % 3]) * 50) / 50 })   // 0.02mm 로 맞춰야 면 겹침이 없다
  const mesh = new wasm.Mesh({ numProp: 3, vertProperties: v, triVerts: Uint32Array.from({ length: v.length / 3 }, (_, i) => i) }); mesh.merge()
  return new Manifold(mesh)
}
// 메타 큰기어 = 큐보 큰기어(Ø46×9, 톱니 36) 모양 그대로(사용자 2026-12-31), 결합부만 가운데 십자 → 육각 관통(데코바퀴와 같은 2.5), 색 진회색(1권 14쪽). 둘레 구멍 4개는 큐보 그대로(가운데에서 10)
function metaBigGear() {
  const body = cuboStl('큰기어_큐보').add(cyl(3.6, 7, -3.5)).subtract(E(META_HEX(), 11, -5.5)).simplify(0.01)   // 채움 = 십자(반지름 3.35)를 메운다
  return { body, color: '진회색', paints: [], holes: [hz(0, 0, 0, 9, 2.5), ...[[10, 0], [0, 10], [-10, 0], [0, -10]].map(([x, y]) => hz(x, y, 0, 9, 2.75))] }
}
// 메타 데코바퀴 = 큐보 데코바퀴 모양 그대로(사용자 2026-12-30), 결합부만 육각: 한쪽 면에서 깊이 10 육각 홈(DC모터 축·10서포트, 큐보 서보혼 hex 와 같은 꼭짓점 2.5, 꼭짓점은 모터축 방향),
// 반대쪽 5.5 는 큐보의 둥근 구멍(반지름 3.2) = 5볼트 머리 자리. 원본 = 큐보 데코바퀴 행의 3D 파일(Z = 바퀴 축). 두께만 16 → 15.5(두 바퀴가 met03 지지대 사이 31 에 나란히 — 추정). h1 은 두께 전체(15.5)로 적는다 — 조립도 recv(against=) 가 바퀴 옆면을 프레임 면에 붙인다
function metaDecoWheel() {
  const body = cuboStl('데코바퀴_큐보').scale([1, 1, 15.5 / 16]).add(cyl(3.4, 10, -7.75)).subtract(E(META_HEX(), 10.1, -7.85)).simplify(0.08)   // 큐보 원본 28826 → 약 8700 삼각형(같은 방향 겹침 0)
  return { body, color: '검정', paints: [], holes: [hz(0, 0, 0, 15.5, 2.5)] }
}
// 메타 중간바퀴 = 큐보 중간바퀴(Ø76×32, 사용자 2027-01-02 "바퀴 규격 큐보대로"). 가운데 구멍을 두께 안에서 채우고 육각 홈을 관통(모터 축·10서포트), 허브는 두께를 넘지 않는다
function metaMidWheel() {
  const body = cuboStl('중간바퀴_큐보').add(cyl(5.4, 32, -16)).simplify(0.08).subtract(U(E(META_HEX(), 34, -17), E(META_HEX().offset(0.2), 0.4, -0.2)))   // 홈 가운데 0.2 턱: 화면 '연결점 허공' 검사는 꼭짓점 거리를 재므로 긴 홈 중간에도 꼭짓점이 있어야 한다
  return { body, color: '검정', paints: [], holes: [hz(0, 0, 0, 32, 2.5)] }
}
// 메타 작은바퀴(1권 13·16쪽): 살 3개 + 바깥 면 원판에 작은 구멍 6(60° 간격) + 안쪽 육각 보스. 치수는 그림 비율 추정(타이어 반지름 21 기준)
function metaSmallWheel() {
  const w = 9, p = wheel(21, w, 17, '검정', '#2a2c30', 0, 0, true)
  const at = [0, 1, 2, 3, 4, 5].map((i) => [7.5 * Math.cos(i * Math.PI / 3), 7.5 * Math.sin(i * Math.PI / 3)])
  const disc = E(C(10.5, 0, 0, 40).subtract(CS([C(1.8), ...at.map(([x, y]) => C(1.5, x, y))])), 2, w - 3).subtract(cyl(3, 1.2, w - 2.2))
  const spokes = [180, 60, 300].map((a) => box(7, 4, 2, 13, 0, w - 3).rotate([0, 0, a]))
  const boss = E(C(4.6).subtract(META_HEX()), w - 2, -1)   // 모터 육각이 끼는 보스(원판까지)
  p.paints = [['휠', U(ring(17.1, 15, w - 2, 1), ring(16, 15, 2, w - 3), disc, spokes, boss), '#2a2c30']]
  p.lines = '#9a9da1'; p.holes = [hz(0, 0, 4.5, 8, 2.5), ...at.map(([x, y]) => hz(x, y, w - 2, 2, 1.5))]
  return p
}
function gear(n, color, spokes, m, hex) { // m 을 주면 피치 반지름 n×m/2 (스카이: 1.5 → 작은+큰, 중간+중간 축 간격 30)
  const rt = m ? n * m / 2 + 1.2 : n * 0.8 + 1, cs = gearCS(n, rt, rt - (m ? 2.7 : 1.8))
  const cuts = [hex ? META_HEX() : m ? skyBore() : plus(5, 2)]
  if (spokes) for (let i = 0; i < spokes; i++) { const a = 2 * Math.PI * i / spokes; cuts.push(m ? C(SK.holeR, SK.pitch * Math.cos(a), SK.pitch * Math.sin(a)) : C(Math.min(2.6, rt * 0.2), rt * 0.55 * Math.cos(a), rt * 0.55 * Math.sin(a))) }
  return P(U(E(cs.subtract(CS(cuts)), 4), hex ? E(C(4.6).subtract(META_HEX()), 6, -1) : ring(4.6, 3, 6, -1)), color)
}
// 기어의 축 구멍(책1 5쪽): 육각 + 길게 뻗은 양옆 홈. deg = 홈 방향. 테두리(턱)는 양면 0.4 돋움 — 모서리 선이 책 그림의 라인이 된다
const gearKey = (deg = 90, x = 0, y = 0) => CS([C(2.05, 0, 0, 6), R(9, 1.9)]).rotate(deg).translate([x, y])
const gearRim = (cs) => cs.offset(1.1, 'Round').subtract(cs)
function bigGear() { // 책 5쪽 큰 기어: 톱니 32, 상하좌우 둥근 구멍 4, 대각선 축 모양 구멍 4(바깥으로 향함), 가운데 세로 축 구멍, 살 라인·안쪽 테두리
  const n = 32, m = 1.857, rt = n * m / 2 + 1.2, cs = gearCS(n, rt, rt - 2.7), D = [0, 1, 2, 3]
  const rounds = D.map((i) => [19.5 * Math.cos(i * Math.PI / 2), 19.5 * Math.sin(i * Math.PI / 2)])
  const keys = D.map((i) => gearKey(45 + 90 * i, 18 * Math.cos(Math.PI / 4 + i * Math.PI / 2), 18 * Math.sin(Math.PI / 4 + i * Math.PI / 2)))
  const cuts = CS([gearKey(90), ...keys, ...rounds.map(([x, y]) => C(SK.holeR, x, y))])
  const ribs = CS([...D.flatMap((i) => [R(11, 0.9).translate([11, 0]).rotate(90 * i), R(rt - 25, 0.9).translate([23.5 + (rt - 25) / 2 - 0.5, 0]).rotate(90 * i)]), C(rt - 3.6, 0, 0, 64).subtract(C(rt - 4.4, 0, 0, 64)),
    gearRim(gearKey(90)), ...keys.map(gearRim), ...rounds.map(([x, y]) => C(SK.holeR + 1.1, x, y).subtract(C(SK.holeR, x, y)))]).subtract(cuts)
  return P(U(E(cs.subtract(cuts), 4), E(ribs, 4.8, -0.4)), '흰색')
}
function smallGear() { // 책 5쪽 작은 기어: 톱니 10, 가운데 세로 축 구멍, 둥근 테두리
  const n = 10, m = 1.857, rt = n * m / 2 + 1.2, cut = gearKey(90)
  return P(U(E(gearCS(n, rt, rt - 2.7).subtract(cut), 4), E(CS([gearRim(cut), C(6.6, 0, 0, 48).subtract(C(5.9, 0, 0, 48))]).subtract(cut), 4.8, -0.4)), '흰색')
}
function wheel(r, w, hubR, tire, rim, spokes, tread, hex) {
  let t = E(C(r, 0, 0, 40).subtract(C(hubR, 0, 0, 40)), w)
  if (tread) t = t.subtract(U(Array.from({ length: tread }, (_, i) => box(2, 4, w * 0.45, r, 0, i % 2 ? w * 0.55 : 0).rotate([0, 0, i * 360 / tread]))))
  let hub = U(ring(hubR + 0.1, hubR - 2, w - 2, 1), Array.from({ length: spokes }, (_, i) => box(hubR - 3, 2.6, 3, (hubR - 3) / 2 + 2, 0, w - 4).rotate([0, 0, i * 360 / spokes])), ring(4.5, 1.8, w - 1, 0.5))
  if (hex) hub = hub.subtract(E(META_HEX(), w + 2, -1))
  return { body: t, color: tire, paints: [['휠', hub, rim]], holes: [], join: true }
}
const axle = (len, collar) => P(U(along(E(C(1.95, 0, 0, 6), len, -len / 2), 'x'), collar ? [along(cyl(4, 1.5, -len / 2), 'x'), along(cyl(3, 1, -len / 2 + 2.5), 'x')] : null), '진회색')

// ── 전자부품 ──
function board(w, d, t, color, items, corner = 1.5, holeGrid = []) {
  const p = P(plate(R(w, d, 0, 0, corner), holeGrid, t), color)
  const by = {}
  for (const [c, m] of items) (by[c] ||= []).push(m.translate([0, 0, t]))
  Object.entries(by).forEach(([c, ms], i) => p.paints.push(['색' + i, U(ms), c]))
  return p
}
// 모든 모서리가 둥근 상자(스카이 건전지케이스, 사용자 2026-12-22): rp = 위에서 본 모서리 반지름, re = 위·아래 모서리 반지름(rp 보다 작게)
function roundBox(w, d, t, rp, re, n = 8) {
  const slab = (k, top) => { const a = k / n * Math.PI / 2, i = re * (1 - Math.cos(a)), z = re * (1 - Math.sin(a))
    return CrossSection.hull([[1, 1], [-1, 1], [-1, -1], [1, -1]].map(([x, y]) => C(rp - i, x * (w / 2 - rp), y * (d / 2 - rp), 32))).extrude(0.01).translate([0, 0, top ? t - z - 0.01 : z]) }
  return Manifold.hull(Array.from({ length: n + 1 }, (_, k) => [slab(k, false), slab(k, true)]).flat())
}
// 판 윗면 글자(사용자 2026-12-22 스카이로보 메인보드): make-robotron-batterycase 처럼 획(선분) 글꼴. 격자 폭 4·높이 6(소문자 4), 획은 ',' 로 나누고 점은 "xy"
const STROKE = { A: '00 04 26 44 40,02 42', B: '00 06 36 45 44 33 03,33 42 41 30 00', E: '40 00 06 46,03 33', F: '00 06 46,03 33', I: '00 06', L: '06 00 30', M: '00 06 23 46 40', N: '00 06 40 46', O: '10 01 05 16 36 45 41 30 10', P: '00 06 36 45 44 33 03', R: '00 06 36 45 44 33 03,23 40', S: '45 36 16 05 04 13 33 42 41 30 10 01', T: '06 46,26 20', U: '06 01 10 30 41 46', W: '06 10 23 30 46',
  c: '33 14 03 01 10 31', e: '02 32 33 24 14 03 01 10 30', l: '06 00', n: '00 04,03 14 24 33 30', r: '00 04,02 24 34', s: '33 24 14 03 12 22 31 20 00', t: '16 11 20 31,04 34', 1: '14 26 20', 2: '05 16 36 45 44 00 40', 4: '30 36 02 42', G: '45 36 16 05 01 10 30 41 43 23', D: '00 06 26 44 42 20 00', 3: '05 16 36 45 44 33 42 41 30 10 01,13 33', '-': '03 33', '+': '03 33,21 25', C: '45 36 16 05 01 10 30 41', 5: '46 06 03 33 42 41 30 00', 6: '45 36 16 05 01 10 30 41 42 33 03', 0: '10 01 05 16 36 45 41 30 10', 8: '13 04 05 16 36 45 44 33 13 02 01 10 30 41 42 33' }
function lettering(str, x, y, h, gap = 1.4) { // 가운데 (x, y), 글자 높이 h → 평면 도형. 위에서 볼 때 +x 오른쪽·+y 위(거울 아님)
  const u = h / 6, w = u * 0.9, gs = [...str].map((ch) => STROKE[ch].split(',').map((l) => l.split(' ').map((q) => [+q[0], +q[1]]))), wd = gs.map((g) => Math.max(...g.flat().map((q) => q[0])))
  let ox = x - (wd.reduce((a, b) => a + b, 0) + gap * (str.length - 1)) * u / 2
  return CS(gs.flatMap((g, i) => { const x0 = ox; ox += (wd[i] + gap) * u; const at = ([a, b]) => C(w / 2, x0 + a * u, y - h / 2 + b * u, 4); return g.flatMap((l) => l.slice(1).map((q, k) => CrossSection.hull([at(l[k]), at(q)]))) }))
}
function mainboardText() { // 책 메인보드 그림에서 잰 자리(mm)
  const on = (list, z = 0) => E(CS(list.map((a) => lettering(...a))).offset(0.01, 'Miter').simplify(0.02), 0.3, z - 0.05), sides = [-1, 1]
  const stack = (word, x, ys, h) => [...word].map((ch, i) => [ch, x, ys[i], h])
  const white = on([['Select', -11.2, 25.6, 2.3], ['Enter', 11.4, 25.6, 2.3],
    ...stack('OUT1', -26, [22.6, 20.35, 18.1, 15.85], 1.8), ...stack('OUT2', 26, [22.6, 20.35, 18.1, 15.85], 1.8), ...stack('IN1', -26, [-9, -11.7, -14.4], 1.9), ...stack('IN2', 26, [-9, -11.7, -14.4], 1.9),
    ...sides.flatMap((a) => [...stack('-+s', a * 19.3, [21.6, 19.1, 16.6], 1.8), ...stack('-+s', a * 19.3, [-9.2, -11.7, -14.2], 1.8)])])
  const dark = on([['USB', -20.3, 34, 1.5], ['OFF', -6.5, 30.5, 1.5], ['ON', 6.2, 30.5, 1.5], ['L-MOTOR', -21.4, -20.8, 1.4], ['POWER', 0, -20.8, 1.4, 3], ['R-MOTOR', 21.5, -20.8, 1.4],
    ...[-24.2, -8.5, 2.8, 18.6].map((x) => ['-', x, -34.9, 2]), ...[-18.6, -2.8, 8.5, 24.2].map((x) => ['+', x, -34.9, 2])])
  const panel = on([...sides.flatMap((a) => [['4', a * 6.4, 3, 1.5], ['2', a * 6.4, -2.8, 1.5], ['1', a * 6.4, -8.6, 1.5]])], 0.3)
  // 커넥터 바깥쪽 핀 색 점: 위부터 - 검정, + 빨강, s 흰색(사용자 2026-12-22 그림, IN1·OUT1 확정 · IN2·OUT2 는 좌우 대칭 추정)
  const rows = [[21.6, 19.1, 16.6], [-9.2, -11.7, -14.2]], at = (i) => sides.flatMap((a) => rows.map((y) => [a * 29, y[i]]))
  const motor2 = (dx) => U([-21.3, 21.3].map((x) => cyl(0.8, 0.3, -0.05, x + dx, -31.6)))   // 모터 단자 아래 표시 점: 왼쪽 검정(-)·오른쪽 빨강(+)
  const disc = (i, r) => U(at(i).map(([x, y]) => cyl(r, 0.3, -0.05, x, y))), rim = U([0, 1].map((i) => U(at(i).map(([x, y]) => ring(1.15, 0.8, 0.3, -0.05, x, y)))))
  return [['#ffffff', U(white, rim, disc(2, 1.15))], ['#dcdee3', U(dark, panel)], ['#0e0f11', U(disc(0, 0.8), motor2(-1.25))], ['#e0182d', U(disc(1, 0.8), motor2(1.25))]]
}
// 잭 = 큐보 LED센서 3핀 소켓(8×4×5, 핀 반지름 0.65·간격 2.5)과 같은 모양(사용자 2026-12-22 "큐보 서보모터·3핀 케이블과 같은 잭"). 2핀 모양은 추정.
// 금속 핀은 전부 금색(큐보 메인보드 핀 색, 사용자 2026-12-22). 검정(-)·빨강(+)·흰색(s)은 커넥터 옆 표시 점에만 쓴다. POWER 잭은 종류 미확정 → 빨간 2핀 소켓
const PIN3 = [[0, 2.5, '#facc15'], [0, 0, '#facc15'], [0, -2.5, '#facc15']], PIN2 = [[-1.25, 0, '#facc15'], [1.25, 0, '#facc15']], PWR = [[-1.45, 0, '#facc15'], [1.45, 0, '#facc15']]
function remoteMark() { // 리모컨 수신부 표시(사용자 2026-12-22 "표시만") — 돌출·음각 없는 얇은 표시. 책 그림: 겹친 원+알약, 가운데 (0, 23.3), 6.9×4.5
  const pill = CrossSection.hull([C(2.25, -1.2, 23.3, 24), C(2.25, 1.2, 23.3, 24)]), eye = C(2.25, 1.2, 23.3, 24)
  const line = CS([pill.subtract(pill.offset(-0.35)), eye.subtract(eye.offset(-0.35))])
  const flat = (cs) => E(cs.offset(0.01, 'Miter').simplify(0.02), 0.3, -0.05)
  return [['#6c6f76', flat(pill.subtract(line.offset(0.02, 'Miter')))], ['#0e0f11', flat(line)]]
}
function irSensorItems() { // 책1 5쪽 IR센서(1) 사진(사용자 2026-12-22): 검정 테두리 케이스·빨간 기판, 투명 LED 2 + 검정 수광부 2, 가운데 십자 나사, 아래 3핀 핀헤더 2개, 글씨 - + SIG · IR SENSOR. 좌표는 사진에서 잼(mm), 윗면 z=0
  const two = [-5, 5], heads = [-7.46, 7.46], pins = heads.flatMap((c) => [-2.54, 0, 2.54].map((d) => c + d))
  const text = CS([lettering('IR', 0, 5.2, 1.4), lettering('SENSOR', 0, 3, 1.4), ...heads.flatMap((c) => [['-', -2.54], ['+', 0], ['SIG', 2.54]].map(([w, d]) => lettering(w, c + d, -4.6, 1.2)))])
  return [['#1d1e22', U(box(30.2, 42.2, 3.1, 0, 0, -1.6).subtract(box(27, 39, 8, 0, 0, -3)), heads.map((c) => box(7.6, 3, 2.4, c, -11.5, -0.05))).subtract(box(24, 4, 8, 0, -20.5, 0))]   /* 핀 쪽 변은 판 위 테두리가 없다: 케이블 잭이 옆에서 들어감(사용자 2026-12-22) */,
    ['#dfe8ee', U(two.map((x) => U(cyl(2.4, 2.5, -0.05, x, 16), Manifold.sphere(2.4, 16).translate([x, 16, 2.4]))))],
    ['#141518', U(two.map((x) => cyl(2.1, 1.6, -0.05, x, 10.5)))],
    ['#9ea2a8', U([-11, -7, 7, 11].map((x) => box(1.4, 2.8, 0.8, x, 4, -0.05)), cyl(3, 1.2, -0.05, 0, -2.5).subtract(U(box(4, 0.8, 1, 0, -2.5, 0.5), box(0.8, 4, 1, 0, -2.5, 0.5))))],
    ['#d4af37', U(pins.map((x) => box(0.9, 13.5, 0.9, x, -12.75, 0.95)))],
    ['#ffffff', E(text.offset(0.01, 'Miter').simplify(0.02), 0.3, -0.05)]]
}
function skyRemote() { // 책1 5쪽 리모컨(1) 사진(사용자 2026-12-22): 아래가 넓은 게임패드 모양, 위 ID·1·빈칸/2·3·되돌리기, 좌우 노랑 위·하늘 아래 버튼, 가운데 연두 타원 6개. 상표 글씨는 넣지 않음. 좌표는 사진에서 잼(mm)
  const half = [[0, 37.6], [-24, 37], [-46, 36], [-55, 32.4], [-58, 14], [-58, -10], [-56, -30], [-51, -36], [-40, -38], [-18, -34], [0, -32.6]]
  const p = P(E(poly([...half, ...half.slice(1, -1).reverse().map(([x, y]) => [-x, y])]), 16), '파란색')
  const at = (m) => m.translate([0, 0, 16]), top = (cs, z = 1.45) => at(E(cs.offset(0.01, 'Miter').simplify(0.02), 0.3, z))
  const oval = (x, y, rx, ry, h = 1.5) => cyl(rx, h + 0.1, -0.1).scale([1, ry / rx, 1]).translate([x, y, 0]), side = [-34.5, 34.5]
  const pill = (x, y) => CrossSection.hull([C(5, x - 0.4, y - 0.8), C(5, x + 0.4, y - 0.8), C(2.5, x - 2.5, y + 3.5), C(2.5, x + 2.5, y + 3.5)]), drop = (x, y) => CrossSection.hull([C(5, x - 0.4, y + 0.8), C(5, x + 0.4, y + 0.8), C(2.5, x - 2.5, y - 3.5), C(2.5, x + 2.5, y - 3.5)])
  const chev = (x, y, d) => CS([[-3, -1], [0, 1.5]].length ? [CrossSection.hull([C(0.6, x - 2.8, y - d), C(0.6, x, y + d)]), CrossSection.hull([C(0.6, x, y + d), C(0.6, x + 2.8, y - d)])] : [])
  const loop = C(3, 35, 28.4, 24).subtract(C(2.2, 35, 28.4, 24)).subtract(CS([C(1.8, 32.2, 27, 4)]))
  const green = [11.8, 1.8].flatMap((y) => [-16, 0, 16].map((x) => [x, y]))
  const icons = CS(green.flatMap(([x, y], i) => [CrossSection.hull([C(0.45, x - 1.8, y - 1.6), C(0.45, x - 1.8, y + 0.8)]), C(0.55, x - 1.8, y + 1.9), ...Array.from({ length: i % 3 + 1 }, (_, k) => CrossSection.hull([C(0.4, x, y + 1.4 - k * 1.4), C(0.4, x + 2.2, y + 1.4 - k * 1.4)]))]))
  p.paints.push(['회색', at(U(oval(-35, 28.4, 5.2, 5.2), oval(35, 28.4, 5.2, 5.2), oval(-15, 28.4, 4.6, 3.4), oval(0, 31.8, 5.2, 3), oval(0, 23.6, 5.2, 3), oval(15, 28.4, 4.6, 3.4))), '#c9ccd2'],
    ['글씨', top(CS([lettering('ID', -35, 28.4, 4), lettering('1', -15, 28.4, 3.6), lettering('2', 0, 23.6, 3.6), lettering('3', 15, 28.4, 3.6), loop, poly([[30.8, 29], [34, 29], [32.4, 26.6]])])), '#26282c'],
    ['노랑', at(U(side.map((x) => E(pill(x, 9), 1.5, 0)))), '#f8dc12'], ['하늘', at(U(side.map((x) => E(drop(x, -4), 1.5, 0)))), '#53c6e8'],
    ['초록', at(U(green.map(([x, y]) => oval(x, y, 5.6, 3.4)))), '#7dc242'],
    ['흰색', top(CS([icons, ...side.flatMap((x) => [chev(x, 10, 1.5), chev(x, -4.5, -1.5)])])), '#ffffff'])
  return p
}
function skyDcMotor() { // 책1 5·7쪽·로켓카 1·2번·사용자 사진 5장(2026-12-22): 각진 상자 길이(선 방향) 41.5(축에서 선 쪽 19.5·반대 22 — 책 3·4번: 모터 끝 = 블록 끝 = 판 끝)·깊이(축 방향) 20·높이 20. 뒤 면(-y)에 D자 모터 기둥(축과 평행, 평평한 변이 선 쪽, 13×14, 돌출 9, 끝 가운데 구멍)이 선 반대쪽에, 바로 옆 벽으로 둘러싸인 칸에서 선. 넓은 면(±z) 돌기는 면마다 2개(±13), 축 쪽 면에서 6.5 — 5열 9구 판 바깥 줄(±26) 구멍에 끼우면 축 쪽 면이 판 옆 끝(±32.5)에 맞는다. 두 모터는 선(x)축으로 180° 돌려 마주 놓는다. 치수는 사진에서 잰 추정
  const X = [-13, 13], PY = 1.5, H = 20, M = H / 2
  const dz = (cx, r, x0, z0, z1) => CrossSection.hull([C(r, cx, M, 48), R(1, z1 - z0, x0, (z0 + z1) / 2)])   // (x, z) 단면 D자: x0 쪽이 평평, cx 쪽이 둥긂
  const along_y = (cs, h, y0) => E(cs, h, 0).rotate([90, 0, 0]).translate([0, y0 + h, 0])   // (x, z) 단면을 y0 부터 +y 로 h
  const motorCan = along_y(dz(-10, 7, -3.5, 3, 17), 9.1, -21).subtract(along(cyl(1.6, 4, 0), 'y').translate([-9.5, -24, M]))
  const under = (g) => cyl(1.95 + g, 3.1 + g, -3 - g, 0, 0)   // 민짜 원기둥(지름 3.9·높이 3, 받침·홈 없음 — 사용자 2026-12-22)
  const pegsAt = (g) => [...X.map((x) => along(cyl(1.95 + g, 3.1 + g, 7.9), 'y').translate([x, 0, M])), along(cyl(SK.bigR - 0.05 + g, 3 + g, 8), 'y').translate([0, 0, M]),
    ...X.map((x) => under(g).translate([x, PY, 0])), ...X.map((x) => under(g).translate([x, PY, 0]).mirror([0, 0, 1]).translate([0, 0, H]))]
  const body = box(41.5, 20, H, -1.25, -2, 0).subtract(along_y(dz(9.5, 8, -1.5, 2, 18), 10.1, -12.1))   // 뒤 면의 뚫린 칸(선 나오는 곳)
  const p = { body: U(body, motorCan, ...pegsAt(0)), color: '검정', paints: [
    ['축', along(E(C(1.95, 0, 0, 6), 14), 'y').translate([0, 10.9, M]), '#e3cf98'],
    // 선은 짧은 토막만(끝 플러그 없음 — 큐보 케이블 규칙, 사용자 2026-12-22). 플러그는 조립도에서 메인보드 L/R-MOTOR 단자 쪽에만(cubo_finish_sky.motor_mb_ends)
    ['선빨강', wire([[0.5, -3, 11.2], [9.5, -14, 11.2], [18, -16, 11]]), '#b5232c'], ['선검정', wire([[0.5, -3, 8.8], [9.5, -14, 8.8], [18, -16, 9]]), '#111214'],
    ['돌기색', U(pegsAt(0.06)), '#b9bcc2']], holes: [], join: true }
  return skyC(p, { pegs: [...X.map((x) => ({ pos: [x, PY, -1.5], dir: [0, 0, -1], r: 2, len: 3 })), ...X.map((x) => ({ pos: [x, 9.5, M], dir: [0, 1, 0], r: 2, len: 3 })), { pos: [0, 9.5, M], dir: [0, 1, 0], r: SK.bigR, len: 3 },
    ...X.map((x) => ({ pos: [x, PY, H + 1.5], dir: [0, 0, 1], r: 2, len: 3 })), { pos: [0, 18.45, M], dir: [0, 1, 0], r: 2, len: 13.9 }] })   // p8 = 축: 둘레 턱 끝에서 0.5 띄워(y 11.5) — 바퀴가 옆 돌기에 안 걸린다(사용자 2026-12-22)
}
function jacks(list, color) { // [x, y, 가로 w, 세로 d, 깊이 h, 핀 [[dx, dy, 색]]] — 윗면에 파인 홈(음각, 사용자 2026-12-22): 벽·바닥 색, 핀은 홈 안(윗면보다 낮게). 홈 자체는 recess() 가 몸통에서 판다
  const liner = ([x, y, w, d, h]) => box(w - 0.1, d - 0.1, h, x, y, -h).subtract(box(w - 1.2, d - 1.2, h + 1, x, y, -h - 0.5))
  return [[color, U(list.map(liner))], ['#8a8d92', U(list.map(([x, y, w, d, h]) => box(w - 1.2, d - 1.2, 0.4, x, y, -h)))], ...list.flatMap(([x, y, , , h, pins]) => pins.map(([a, b, c]) => [c, cyl(0.65, h - 0.8, -h, x + a, y + b)]))]
}
const recess = (p, t, list) => { p.body = p.body.subtract(U(list.map(([x, y, w, d, h]) => box(w, d, h + 0.1, x, y, t - h)))); return p }
// 스카이로보 메인보드 홈 자리: IN·OUT 3핀, 모터 2핀, POWER 2개, ON/OFF 슬라이드 스위치(책 그림: 위 가운데 x0·y30.5, 8×3)
const J3 = [-22.5, 22.5].flatMap((x) => [19.1, -11.7].map((y) => [x, y, 4, 8, 5, PIN3])), J2 = [-21.3, 21.3].map((x) => [x, -28, 6, 4, 5, PIN2]), JP = [-5.6, 5.6].map((x) => [x, -27.2, 8, 7, 6, PWR]), SW = [0, 30.5, 8.4, 3.4, 3, []]
const btn = (x, y, r, h = 2) => cyl(r, h + 0.1, -0.1, x, y)
const chip = (x, y, w, d, h = 2) => box(w, d, h + 0.1, x, y, -0.1)
const wire = (pts, r = 0.8) => U(pts.slice(1).map((p, i) => Manifold.hull([Manifold.sphere(r, 8).translate(pts[i]), Manifold.sphere(r, 8).translate(p)])))
const loopPts = (rx, ry, z, from = 0, to = 360, pinch = 0) => Array.from({ length: Math.round((to - from) / 12) + 1 }, (_, i) => { const a = (from + i * 12) * Math.PI / 180; return [rx * Math.cos(a), ry * Math.sin(a) * (1 - pinch * Math.cos(a) ** 2 * 0 - pinch * (1 - Math.abs(Math.cos(a)))), z] })
// 메타 모터 선: 스카이 케이블처럼 선 + 끝 암(구멍) 플러그(사용자 2026-12-22 DC 2핀·서보 3핀). 접점 막대는 5mm 넘게(작으면 뷰어가 키움)
const SEAM = '#7d7666'   // 같은 색 선 두 가닥 사이 경계선(사용자 2026-12-22)
function pinWire(p, colors, sx = 1, x0 = 20) {   // x0 = 몸통 끝 // 선은 짧게 잘라 토막만(끝 플러그 없음) — 모터선 표시 규칙(사용자 2026-12-23). 플러그는 조립도의 메인보드 쪽에서 그린다
  const n = colors.length
  colors.forEach((c, i) => {
    const o = (i - (n - 1) / 2) * 1.6, pts = [[-x0 * sx, o, 6], [-27 * sx, o, 4.5], [-31 * sx, o * 1.8, 3]]
    p.paints.push(['선' + i, wire(pts, 0.7), c])
    if (c === colors[i - 1]) p.paints.push(['경계선' + i, wire(pts.map(([x, y, z]) => [x, y - 0.8, z + 0.65]), 0.22), SEAM])
  })
  return p
}
const hasMid = (name) => name === 'DC-300' || name === 'DS-800'   // DC모터·서보모터(DS-800): 귀 3구(가운데 구멍은 연결점 뒤에 덧붙임)·선은 출력축 쪽. 양축서보모터는 아니다
const metaMotor = (label, colors, name) => skyC(pinWire(axleLabel(motor(label, false, true, name === 'DC-300' ? 37 : 40, name === 'DS-1200' ? 23.5 : 25, 1.5, hasMid(name) ? [-5, 0, 5] : [-5, 5], name === 'DS-800' ? 2 : 3), name, label), colors, hasMid(name) ? -1 : 1, name === 'DC-300' ? 18.5 : 20), { holes: [{ ...hz(9, 0, name === 'DS-800' ? 38.9 : 39.9, 4, 1.1, name === 'DC-300' ? [0, 0, -1] : [0, 0, 1]), through: false }, ...(name === 'DS-1200' ? [-23.5, 23.5] : [-25, 25]).flatMap((x) => [-5, 5].map((y) => hz(x, y, 25.5, 3, 1.5))), ...(hasMid(name) ? (name === 'DS-1200' ? [-23.5, 23.5] : [-25, 25]).map((x) => hz(x, 0, 25.5, 3, 1.5)) : [])], pegs: [hz(9, 0, name === 'DS-800' ? 38.4 : 39.4, 5, 2.5)] })   // 서보(DS-800) 축 밑 원판 2 = 길이 36, 서포트 40+5 사이에 혼·17프레임과 맞게(사용자 2027-01-02). 메타 모터 돌기 = 은색 육각(사용자 2026-12-22)
// 책 1단계 p13: 라벨은 옆면이 아니라 육각 돌기가 있는 면 — 빨간 띠에 흰 글자, 양옆에 META·ROSSI, 글자 윗부분이 돌기 쪽
function axleLabel(p, name, color) {
  p.paints = p.paints.filter(([n]) => n !== '라벨')   // 옆면 색 판은 메타 모터에 없다(사용자 2026-12-22)
  if (!name) return p
  const txt = CS([lettering(name, 0, 0, 3.4)]).rotate(-90).translate([-7, 0])
  p.paints.push(['라벨', box(5.6, 18.6, 0.4, -7, 0, 33.9), color], ['라벨 글자', E(txt.offset(0.01, 'Miter').simplify(0.02), 0.3, 34.2), '#ffffff'])
  return p
}
function motor(label, withWire = true, hexAxle = false, len = 40, ear = 23.5, earR = 2, earY = [-5, 5], boss = 3) {   // len = 몸통 길이(귀 사이)
  const body = U(box(len, 20, 34), box(2 * ear + 7, 20, 3, 0, 0, 24).subtract(U([-ear, ear].flatMap((x) => earY.map((y) => cyl(earR, 6, 22, x, y))))), cyl(6, boss, 34, 9, 0))
  const p = P(body, '검정')
  p.paints.push(['축', U((hexAxle ? E(META_HEX(), 5, 33.9 + boss).translate([9, 0, 0]) : cyl(3, 5, 36.9, 9, 0)).subtract(hexAxle ? cyl(1.1, 5, 37.9, 9, 0) : cross(3.5, 39, 4))), hexAxle ? HEX.은색 : '#eeeae0'], ['라벨', box(22, 0.3, 14, -4, 10.1, 6), label])
  if (hexAxle) p.paints.push(['나사홀', cyl(1.05, 5.3, 29.9 + boss, 9, 0), '#141518'])
  if (withWire) p.paints.push(['선', wire([[-20, 0, 6], [-28, 0, 4], [-36, 6, 1], [-30, 14, 1], [-12, 18, 1]]), '#eee3c0'])
  return p
}
// 3선 케이블(스카이 3핀·메타 3P 공용): 검정·아이보리·아이보리, 양 끝 암(구멍 3개) 잭 + 안쪽 금색 접점(사용자 2026-12-22)
function cable3() {
  const wires = [0, 1, 2].map((i) => loopPts(22 - i * 1.8, 13 - i * 1.8, 1.2, 25, 335)), at = [0, -1].map((k) => [wires[1].at(k)[0] + 6, wires[1].at(k)[1]]);   // 1권 IR센서 ↔ 메인보드 IN(사용자 2026-12-22): 검정(-)·아이보리(+)·아이보리(SIG), 양 끝 3핀 잭(큐보 3P 케이블 모양, 메인보드 홈에 들어가게 14×6.7×2.6, 핀 간격 2.54)
  const p = P(wire(wires[0], 0.8), '#111214'); p.paints.push(['경계선', wire(loopPts(19.3, 10.3, 1.95, 25, 335), 0.25), SEAM]); p.paints.push(['선2', wire(wires[1], 0.8), '#eee3c0'], ['선3', wire(wires[2], 0.8), '#eee3c0'], ['커넥터', U(at.map(([x, y]) => box(14, 6.7, 2.6, x, y, 0))).subtract(U(at.flatMap(([x, y]) => [-2.54, 0, 2.54].map((d) => box(7.1, 1.4, 1.4, x + 3.55, y + d, 0.6))))), '#161616'], ['접점', U(at.flatMap(([x, y]) => [-2.54, 0, 2.54].map((d) => box(0.4, 1.2, 1.2, x + 0.2, y + d, 0.7)))), '#d4af37']); return p
}
function cableLoop(color, plugs = true) {
  const pts = loopPts(22, 13, 1.2, 25, 335)
  const p = P(wire(pts, 1.1), color)
  if (plugs) p.paints.push(['커넥터', U([pts[0], pts.at(-1)].map(([x, y]) => box(9, 8, 3, x + 2, y, 0))), '#1d1e22'])
  return p
}

// ── 프로보 테크닉 1권(교재 8~9쪽 부품리스트). 사용자 2026-12-23 "책을 보고 같은 것만 메타와 동일하게, 다른 것은 규격(구멍 간격 5·지름 3)에 맞춰" — 치수는 그림 비율 추정. 상표 글씨는 넣지 않음
// 센서·LED 보드(교재 1권 8·85·123쪽): 네 종 같은 크기 18×18×13, 한 변 전체의 귀(두께 2)에 나사 구멍 2개(간격 10), 바닥 평평(사용자 2026-12-23), 귀 반대쪽 옆면에 3핀 케이블 꽂는 자리(사용자 2026-12-23)
const B_EARS = [[13, -5, 1.5], [13, 5, 1.5]]
function technicBoard(color, top) {
  const ear = plate(R(10, 18, 12.5, 0, 1.5), B_EARS, 2)
  const body = E(R(18, 18, 0, 0, 2), 13).subtract(box(4, 9.6, 4.4, -7.1, 0, 4))
  const p = P(U(body, ear), color, { holes: holeInfo(B_EARS, 2) })
  p.paints.push(['단자', box(0.4, 9.6, 4.4, -5.2, 0, 4), '#16171a'], ['케이블핀', U([-2.54, 0, 2.54].map((y) => box(3.6, 0.7, 0.7, -6.9, y, 5.9))), '#d4af37'], ...top)
  return p
}
// LED 보드: 불투명 케이스가 덮여 있어 안 색이 옅게 비쳐 보이는 모양(사용자 2026-12-23) — 윗면은 막혀 있고 옅은 색 면·옆 띠
const LED_TOP = (c) => [['덮개색', box(13, 13, 0.3, 0, 0, 12.9), c], ['옆색', E(R(18.2, 18.2, 0, 0, 2.1).subtract(R(17.6, 17.6, 0, 0, 1.8)), 3, 8), c], ['발광', box(5, 5, 0.5, -1.5, 0, 13.1), '#ffffff']]
function technicMotor() { // 메타 DC모터와 같은 몸통·육각 축, 다른 점: 선 없음·귀 구멍 3개(간격 5)·R-120 라벨
  const p = axleLabel(motor('#c8202c', false, true, 37, 25, 1.5), 'R-120', '#c8202c')
  p.body = p.body.subtract(U([-25, 25].map((x) => cyl(1.5, 6, 22, x, 0))))
  p.paints.push(['옆창', box(0.4, 2.4, 12, -18.6, -4, 9), '#c9d6df'])
  return skyC(p, { holes: [{ ...hz(9, 0, 39.9, 4, 1.1), through: false }, ...[-25, 25].flatMap((x) => [-5, 0, 5].map((y) => hz(x, y, 25.5, 3, 1.5)))], pegs: [hz(9, 0, 39.4, 5, 2.5)] })
}
function technicTire() {
  const w = 9, notch = U(Array.from({ length: 40 }, (_, i) => box(1.4, 1.2, w + 2, 22.2, 0, -1).rotate([0, 0, i * 9])))
  return P(ring(22, 18, w).subtract(notch), '검정', { holes: [hz(0, 0, w / 2, w, 18)] })
}
function technicRim(bolt) { // 흰 휠: 가운데 육각(모터 축) + 살 6개 사이 구멍 + 작은 구멍 6(반지름 7). bolt = '휠' 단품(교재 1권 25쪽 10번: 평평한 앞면에 프레임 볼트 구멍 4, 뒷면은 파여 너트 자리). 바퀴(합친 부품)는 그대로
  const w = 10, at = [0, 1, 2, 3, 4, 5].map((i) => i * Math.PI / 3)
  const windows = U(at.map((a) => cyl(3, w + 2, -1, 12.5 * Math.cos(a), 12.5 * Math.sin(a))))
  if (bolt) {
    const p = (r, deg) => [+(r * Math.cos(deg * Math.PI / 180)).toFixed(3), +(r * Math.sin(deg * Math.PI / 180)).toFixed(3)]
    const screw = [30, 90, 210, 270].map((d) => p(10, d))   // 마주 보는 두 쌍(간격 10) = 15프레임 2개, 점대칭
    const body = E(C(18, 0, 0, 48).subtract(CS([META_HEX(), ...screw.map(([x, y]) => C(1.5, x, y))])), w)
      .subtract(U(windows, ring(16, 5.5, w - 2, 0), U([150, 330].map((d) => cyl(1, 1.5, w - 1, ...p(10, d))))))
    return P(body, '#eceeef', { holes: [hz(0, 0, w / 2, w, 2.5), ...screw.map(([x, y]) => hz(x, y, w - 1, 2, 1.5))] })   // 옛 pegs(r18, 축이 안 돌아간 값)는 결합에 쓰는 곳이 없고 matecheck 오탐만 냈다
  }
  const small = at.map((a) => [7 * Math.cos(a + Math.PI / 6), 7 * Math.sin(a + Math.PI / 6), 1])
  const disc = E(C(18, 0, 0, 48).subtract(CS([META_HEX(), ...small.map(([x, y, r]) => C(r, x, y))])), w)
  const dish = ring(16, 5.5, 2.1, w - 2)
  return P(disc.subtract(U(windows, dish)), '#eceeef', { holes: [hz(0, 0, w / 2, w, 2.5)], pegs: [hz(0, 0, w / 2, w, 18)] })
}
function technicWheel() { // 타이어 + 흰 휠을 끼운 것(사용자 2026-12-23 "합친 = 바퀴")
  const tire = technicTire(), rim = technicRim()
  // 뒷면(z=0, 서포트 쪽) 3mm 턱(구멍 지름 3) — 8mm볼트 머리(지름 5)가 여기 걸리고 나머지 5mm 가 서포트에 들어간다. 턱 앞은 머리가 지나가게 지름 5.2
  const hub = rim.body.add(ring(2.7, 1.5, 3)).subtract(cyl(2.6, 9, 3))
  return P(U(tire.body, hub), '검정', { paints: [['휠', hub.scale([1.003, 1.003, 1.02]).translate([0, 0, -0.1]), '#eceeef']], holes: [hz(0, 0, 1.5, 3, 1.5)] })
}
function technicCpu() { // 교재 1권 43쪽 '프로보 CPU보드의 기능' 배치. 포트는 모두 안으로 판 음각, 버튼·무선부는 윗면과 평평(사용자 2026-12-23 "왜 자꾸 양각"). 구멍 = 좌우 11개씩 간격 5. 상표 글씨는 넣지 않음
  const holes = [-35, 35].flatMap((x) => Array.from({ length: 11 }, (_, i) => [x, (i - 5) * 5, 1.5])), t = 2, H = 10
  const p = P(U(plate(R(76, 58, 0, 0, 2), holes, t), E(R(60, 58, 0, 0, 2), H)), '#e4e8ea', { holes: holeInfo(holes, t) })
  const flat = (cs, z = 0) => E(cs, 0.2, H - 0.05 + z), gold = '#d4af37'
  const pinsAt = (nx, ny) => grid(nx, ny, 2, 0).map(([a, b]) => [a, b, gold])
  const ports = [[-23.6, 25, 6.4, 6, 5, pinsAt(2, 1)],   // 전원
    ...[0.1, 5.4].flatMap((x) => [24, -22].map((y) => [x, y, 3.6, 7, 5, pinsAt(1, 2)])),   // M1·M2 모터
    ...[16.8, 24.6].flatMap((x) => [22.6, -22].map((y) => [x, y, 6.6, 9, 5, pinsAt(2, 3)]))]   // 입력·출력: 블록마다 3핀 자리 2개 = 6핀(사용자 2026-12-23)
  const jack = CS([R(8, 10, 20.7, 0), R(4, 2.6, 20.7, 6)])   // 다운로드 = 전화선 잭 구멍(걸쇠 홈 +y)
  recess(p, H, ports)
  p.body = p.body.subtract(E(jack, 7.1, H - 7))
  const keys = [[-22.8, 11.7, 8, 5.7], [-23.5, 0.4, 9, 9], [-22.8, -10.9, 8, 5.7]]   // R(리셋)·전원·S(스타트)
  const text = (a) => CS(a.map((q) => lettering(...q))).offset(0.01, 'Miter').simplify(0.02)
  const arcs = CS([3.2, 6, 8.8].map((r) => C(r, 0, 0, 48).subtract(C(r - 1, 0, 0, 48)))).intersect(poly([[0, 0], [12, -9], [12, 9]])).translate([1.5, 0])
  const allPins = U(ports.flatMap(([x, y, , , h, pins]) => pins.map(([a, b]) => cyl(0.65, h - 0.8, H - h, x + a, y + b))))   // 핀은 한 조각(작은 조각은 뷰어가 키운다). 홈 안, 윗면보다 낮게
  p.paints.push(...jacks(ports.map((q) => [...q.slice(0, 5), []]), '#16171a').map(([c, m], i) => [i ? '포트바닥' : '포트벽', m.translate([0, 0, H]), c]), ['핀', allPins, gold],
    ['잭바닥', E(jack, 0.3, H - 7), '#16171a'],
    ['잭접점', U([-2.5, -1.5, -0.5, 0.5, 1.5, 2.5].map((dx) => box(0.5, 0.6, 5, 20.7 + dx, -4.7, H - 6.5))), gold],
    ['잭둘레', flat(R(12, 17, 20.7, 0.6, 0.5).subtract(jack)), '#8d949b'],
    ['버튼테두리', flat(CS(keys.map(([x, y, w, d]) => R(w, d, x, y, 1.2))).subtract(CS(keys.map(([x, y, w, d]) => R(w - 1.2, d - 1.2, x, y, 0.8))))), '#16171a'],
    ['버튼글자', flat(text([['R', -22.8, 11.7, 3], ['S', -22.8, -10.9, 3]])), '#16171a'],
    ['전원표시', flat(C(2.6).subtract(C(1.7)).subtract(R(1.6, 3, 2.2, 0)).translate([-23.5, 0.4])), '#8d949b'],
    ['포트글자', flat(CS([['A1', 26.4, 13.6], ['A2', 22.8, 13.6], ['A3', 18.6, 13.6], ['A4', 15, 13.6], ['B1', 26.4, -13.2], ['B2', 22.8, -13.2], ['B3', 18.6, -13.2], ['B4', 15, -13.2],
      ['M1', 5.4, 16.4], ['M1', 0.1, 16.4], ['M2', 5.4, -15.6], ['M2', 0.1, -15.6], ['PW', -23.6, 18]].map(([w, x, y]) => text([[w, 0, 0, 2.6]]).rotate(-90).translate([x, y])))), '#16171a'],
    ['무선판', flat(R(31, 22.5, -3.2, 0.5).subtract(CS([R(6, 9.4, -8.4, 0.9, 3), arcs, text([['WIRELESS', 0, 0, 3]]).rotate(-90).translate([-1.5, 0.5])]))), '#f6f7f8'],
    ['수신포트테두리', flat(R(6, 9.4, -8.4, 0.9, 3).subtract(R(4.6, 8, -8.4, 0.9, 2.3))), '#16171a'],
    ['무선표시', flat(arcs), '#8d949b'],
    ['무선글자', flat(text([['WIRELESS', 0, 0, 3]]).rotate(-90).translate([-1.5, 0.5])), '#8d949b'])
  return p
}
function technicBatteryCase() { // 메타 건전지 케이스와 같은 크기·귀 구멍, 윗면 표시만 다름(삼각 화살표·빨간 스위치)
  const p = metaCase(13, [])
  p.paints.push(['화살표', E(poly([[14, 22], [22, 22], [18, 16]]), 0.3, 12.95), '#111214'], ['스위치', box(5, 2.5, 4, -12, -36.2, 5), '#c8202c'])
  return p
}
function technicFlangeNut() {
  const body = U(cyl(2.9, 0.7, 0), E(hexCS(4.3), 1.6, 0.5)).subtract(cyl(1.5, 6, -2))
  return skyC(P(body, '검정'), { holes: [hz(0, 0, 1.05, 2.1, 1.5)] })
}
function technic(name) {
  let m
  if ((m = name.match(/^(\d+)X(\d+)프레임$/))) return technicFrame(+m[2], +m[1])
  if ((m = name.match(/^(\d+)프레임$/))) return technicFrame(+m[1], 1)
  if ((m = name.match(/^(\d+)mm서포트$/))) return make('meta', m[1] + '서포트')
  if (name === '5mm볼트') return bolt(5, 1.5, 2.5, '금색', false, 1.2)
  if (name === '8mm볼트') return bolt(8, 1.5, 2.5, '은색', false, 1.2)
  return ({
    'L2X2': () => mL(2, 10, 2, 10, '은색', 5), 'L2X6': () => mL(6, 10, 2, 10, '은색', 5), 'L탭2X3': () => mL(2, 10, 3, 10, '은색', 5),   // 책 그림: 두 날개 구멍 간격이 같다(메타 23브라켓은 3구 쪽이 5 라 다름)
    '모터혼': () => make('meta', '모터 혼'), '3핀 케이블': () => cable3(), '3핀 연장핀': () => make('cubo', '3P 연장핀'),
    '플랜지너트': technicFlangeNut, 'DC모터(R-120)': technicMotor, '타이어': technicTire, '휠': () => technicRim(true), '바퀴': technicWheel,
    'CPU보드': technicCpu, '배터리 케이스': technicBatteryCase,
    '빨강LED센서': () => technicBoard('#dfe7ec', LED_TOP('#eba3a5')), '파랑LED센서': () => technicBoard('#dfe7ec', LED_TOP('#a7c9ea')),
    '스위치 센서': () => technicBoard('#eef0f1', [['받침', ring(7, 4.6, 0.6, 12.9), '#c9ced3'], ['버튼', cyl(4.6, 3.5, 12.9), '#1b1c1f']]),
    '적외선센서': () => technicBoard('#222428', [['수광', cyl(3.2, 1.6, 12.9, -3.5, 3), '#0b0b0d'], ['발광', cyl(2.6, 0.6, 12.9, 3.5, -3), '#f1f1ee']]),
  })[name]?.() || null
}

// ── 이름 → 모양 ──
function make(cat, name) {
  let m
  if (cat === 'technic') return technic(name)
  if (cat === 'meta') {
    if ((m = name.match(/^(\d)(\d{1,2})프레임$/))) return metaFrame(+m[2], +m[1])
    if (name === '메인프레임') return metaMain()
    if ((m = name.match(/^(\d+)볼트/))) return +m[1] === 16 ? bolt(16, 1.5, 1.5, '검정', true, 1.2) : bolt(+m[1], 1.5, 2.5, +m[1] === 8 ? '검정' : '은색', false, 1.2)
    if (name === '32모터볼트') return bolt(32, 1.5, 1.5, '검정', true, 1.2)
    if (name === '모터볼트') return bolt(8, 1.5, 1.5, '은색', true, 1.2)
    if (name === '링크볼트') return P(U(cyl(1.5, 6, 3), thread(1.5, 3.1), bolt(1, 1.5, 2.5, '은색', false, 1.2).body.translate([0, 0, 8])), '은색', { pegs: [{ id: 'p1', r: 1.5, dir: [0, -1, 0], len: 9, pos: [0, -0.6, 0] }] })
    if ((m = name.match(/^(\d+)서포트$/))) { const n = +m[1]; return skyC(support(n, n === 15 ? '금색' : '은색'), { holes: [hz(0, 0, n / 2, n, 1.5)], pegs: [hz(0, 0, -2.45, 5, 1.5, [0, 0, -1])] }) }
    if ((m = name.match(/^(\d+)너트서포트$/))) return skyC(P(E(hexCS(4.3).subtract(C(1.5)), +m[1]), '은색'), { holes: [hz(0, 0, +m[1] / 2, +m[1], 1.5)] })   // 5·6권 새 부품(양쪽 암나사)
    if (name === '너트서포트') return skyC(P(E(hexCS(4.3).subtract(C(1.5)), 12), '은색'), { holes: [hz(0, 0, 6, 12, 1.5)] })
    if (name === '22브라켓') return mL(2, 10, 2, 10, '#d9cf9a')   // 책 4쪽: 샴페인색
    if (name === '26브라켓') return mL(6, 10, 2, 10)   // 6구 긴 날개 간격 10 은 책 그림으로 본 추정
    if (name === '23브라켓') return mL(2, 10, 3, 5, '#dcd9c8')   // 눕힌 날개 2구(간격 10), 세운 날개 3구(간격 5)
    if (name === '39브라켓') { // 면 19×19(9구, 간격 5) + 날개 9(3구). 폭·두께는 다른 브라켓 규격과 같다
      const ys = [-5, 0, 5], body = U(mArm(3, 5, 19, ys).mirror([1, 0, 0]), mArm(1, 5, 19, ys).rotate([0, -90, 0]))
      return Object.assign(P(body, '은색'), { holes: [...mHoles(3, 5, null, ys), ...mHoles(1, 5, -90, ys)] })
    }
    if (name === '135브라켓') { // 두 날개 모두 19.5(꺾임~구멍 5.5): 눕힌 날개 2구(간격 10), 꺾인 날개 3구(간격 5, 첫↔셋째 10) — 사용자 2026-12-23·12-30
      const t = 1, w = 9, r = 1.5, L = 14 + BEND, a = BEND, b = BEND + 5, c = BEND + 10, arm = (xs) => plate(R(L, w, L / 2, 0, 2), xs.map((x) => [x, 0, r]), t)
      const flat = arm([a, c]).mirror([1, 0, 0]), up = arm([a, b, c]).rotate([0, -45, 0]), body = U(flat, up, along(cyl(t / 2, w, -w / 2, 0, -t / 2, 8), 'y')).rotate([0, 0, 180])
      const flip = (h) => ({ pos: [-h.pos[0], -h.pos[1], h.pos[2]], dir: [-h.dir[0], -h.dir[1], h.dir[2]], len: t, r })
      return Object.assign(P(body, '은색'), { holes: [...[a, c].map((x) => ({ pos: [-x, 0, t / 2], dir: [0, 0, 1] })), ...[a, b, c].map((x) => ({ pos: rotY([x, 0, t / 2], -45), dir: rotY([0, 0, 1], -45) }))].map(flip) })
    }
    const t = {
      '너트': () => skyC(nut(4.3, 2, '검정', false, 1.5), { holes: [hz(0, 0, 1, 2, 1.5)] }), '링크너트': () => skyC(nut(4.3, 3, '은색', true, 1.5), { holes: [hz(0, 0, 2.35, 4.7, 1.5)] }), '와셔': () => skyC(washer(2.5, 1.6, '은색'), { holes: [hz(0, 0, 0.5, 1, 1.6)] }), '서포트 와셔': () => skyC(washer(2.5, 1.6, '금색'), { holes: [hz(0, 0, 0.5, 1, 1.6)] }),
      '작은기어': () => metaHole(gear(12, '검정', 0, 0, true), 2, 6), '큰기어': metaBigGear,
      '작은바퀴': metaSmallWheel, '데코바퀴': metaDecoWheel, '중간바퀴': metaMidWheel,
      'DC모터': () => metaMotor('#c8202c', ['#111214', '#ffffff'], 'DC-300'), '서보모터': () => metaMotor('#2458b8', ['#111214', '#eee3c0', '#eee3c0'], 'DS-800'),
      '모터 혼': () => metaHorn(),
      '메인보드1': () => metaMainboard(),
      '메인보드2': () => metaMainboard2(), '검정 구멍판': () => metaHolePlate(), '1단 부싱': () => metaBush(1), '3단 부싱': () => metaBush(3), '긴 축': () => metaLongAxle(),
      '건전지 케이스': () => metaBattery(),
      'LED': () => sensorMeta('led'), '터치센서': () => sensorMeta('touch'),
      '3P 케이블': () => cable3(),
      '경첩': () => skyC(P(U(plate(R(30, 12, 0, -8, 1.5), grid(3, 1, 5, 1.5).map(([x, , r]) => [x, -9, r]), 1.5), plate(R(30, 12, 0, 8, 1.5), grid(3, 1, 5, 1.5).map(([x, , r]) => [x, 9, r]), 1.5), along(cyl(3, 30, -15), 'x').translate([0, 0, 1.5])), '은색'), { holes: [-9, 9].flatMap((y) => [-5, 0, 5].map((x) => hz(x, y, 0.75, 1.5, 1.5))) }),   // 날개마다 구멍 3개(사용자 2027-01-01)
      '미니스패너': () => P(E(CS([R(60, 6), C(7, -32, 0), C(7, 32, 0)]).subtract(CS([R(10, 7, -38, 0), R(10, 7, 38, 0)])), 2.5), '은색'),
      '아이들 블록': () => P(box(20, 16, 30).subtract(U([7, 15, 23].map((z) => along(cyl(z === 7 ? 4 : 2.6, 20, -10), 'y').translate([0, 0, z])))).subtract(U(box(3, 2, 30, -7, 8, 0), box(3, 2, 30, 7, 8, 0))), '검정'),
      '아이들 링': () => P(along(ring(4, 2.2, 16, -8), 'x'), '은색'),
      'PC판': () => P(plate(R(80, 55, 0, 0, 2), [-15, -5, 5, 15].map((y) => [35, y, 1.5]), 1), '하늘'),
      '노란고무줄': () => P(wire(loopPts(32, 9, 1, 0, 360, 0.35), 1), '주황'),
      '기어프레임': () => gearFrame(),
      ...META56,   // 5·6권 새 부품 22종(2026-12-30)
    }[name]
    return t?.()
  }
  if (cat === 'sky') {
    const col = (name.match(/\((.+)\)$/) || [])[1], base = name.replace(/\(.+\)$/, '')
    if ((m = base.match(/^(\d)열 (\d+)구( PCB)? 프레임$/))) return +m[1] === 1 ? skyFrame(+m[2], 1, m[3] ? '빨강' : col || '노랑') : m[3] ? pcbStd(R(+m[2] * 10, +m[1] === 9 ? 50 : (+m[1] - 1) * 5 + 10, 0, 0, 2), +m[1] === 9 ? grid(9, 9, 5, 0) : pcbRows(+m[2], +m[1])) : rowsFrame(+m[2], +m[1], col || '노랑')
    if ((m = base.match(/^(\d)단 블록$/))) return skyBlock(+m[1])   // 스카이 블록 = EQ 브릭과 같은 구조(사용자 2026-12-19), 간격만 10mm
    if (base === '굴절 프레임') return bentSky(col)
    if (base === '6열 9구 서보 PCB 프레임') return pcbStd(R(40, 50, 0, 0, 2).subtract(CS([R(14, 34), R(20, 22)])), grid(8, 9, 5, 1.7).filter(([x, y]) => Math.abs(x) > 11 || Math.abs(y) > 19))
    if (base === '베이스 PCB 프레임') { const h = grid(21, 13, 5, 1.7).filter(([x, y]) => Math.abs(x) > 49 || Math.abs(y) > 29 || Math.abs(x) < 1 || Math.abs(y) < 1 || (Math.round(Math.abs(y)) % 10 === 0 && Math.round(Math.abs(x)) % 10 === 0)); return pcbStd(R(105, 65, 0, 0, 2), h) }
    if (base === '45도 굴절 PCB 프레임') { const k = Math.SQRT1_2, pts = [[-30, 0], [-20, 0], [-10, 0], [0, 0], ...[1, 2, 3, 4].map((i) => [10 * k * i, -10 * k * i])]; return stdPlate(CS(pts.slice(1).map((p, i) => CrossSection.hull([C(5, ...pts[i]), C(5, ...p)]))), pts, '빨강') }
    if ((m = base.match(/^(\d)단 블록$/))) return block(+m[1])
    if ((m = base.match(/^(\d+)mm 서포트$/))) return skyC(doubleSupport(+m[1]), { holes: [hz(0, 0, +m[1] / 2, +m[1], 1.6)] })
    const L = (cols, rows = 1) => grid(cols, rows, 10, 2.6)
    const t = {
      '둥근 프레임': arcSky,
      'ㄱ 프레임': () => stdPlate(CS([R(30, 10, 0, 10, 1), R(10, 30, 10, 0, 1)]), [[-10, 10], [0, 10], [10, 10], [10, 0], [10, -10]], '노랑', [[10, 0, SK.bigR]]),   // 책: 세로팔 가운데 구멍이 크다
      '1열 3구 프레임 커넥터': () => stdPlate(R(30, 10, 0, 0, 1), [[-10, 0], [10, 0]], '노랑', [[0, 0, 1.1]]),
      '1열 4구 링크 프레임': () => skyShape(R(60, 10, 0, 0, 1), [[-25, 0, 2.6], [15, 0, 2.6], [25, 0, 2.6]], CrossSection.hull([C(SK.holeR / K, -14, 0), C(SK.holeR / K, 4, 0)])),
      '1열 3구 서보 프레임': () => skyShape(CS([R(22, 10, -9, 0, 1), CrossSection.hull([C(3, 2, 0), C(4, 15, 0)])]), [[-15, 0, 2.6], [-5, 0, 2.6], [15, 0, 1.2]]),
      '1열 3구 서보 링크 프레임': () => skyShape(R(45, 10, 0, 0, 3), [[5, 0, 2.6], [15, 0, 1.2]], CrossSection.hull([C(SK.holeR / K, -17, 0), C(SK.holeR / K, -7, 0)])),
      '1열 6구 서보 프레임': () => skyShape(R(60, 10, 0, 0, 4), [...L(5).map(([x, y, r]) => [x - 5, y, r]), [25, 0, 1.2]]),
      '1열 1구 프레임 커넥터': () => { // ㄱ자 양팔 같은 길이 19×19(폭 13): 구멍은 바깥 모서리에서 12.5. 옆 다리 안쪽은 구멍에서 9.5(3열 프레임 가장자리 밖 3mm), 아래 끝은 판 3 + 1열 프레임 13 아래와 맞는다(사용자 2026-12-22 책 sky02robot 12·13번)
        const top = E(R(19, 13, 9.5, 0, 1.3), SK.t).subtract(stdCut([[12.5, 0]]))
        const wall = top.rotate([0, -90, 0]).translate([SK.t, 0, 0])
        const chamfer = Manifold.cube([5.66, 20, 5.66], true).rotate([0, 45, 0])   // 책: 바깥 모서리 큰 모따기 4mm
        const ledge = box(3, 13, 3, 4.5, 0, SK.t)   // 안쪽 모서리 턱 3×3: 판 가장자리(구멍에서 6.5)와 옆 다리 사이를 채우고 1열 프레임 윗면에 얹힌다(사용자 2026-12-22)
        const nutTop = E(hexCS(6.6, 12.5, 0), 1.5), nutSide = E(hexCS(6.6, -12.5, 0), 1.5).rotate([0, 90, 0])   // 육각 너트 홈(대변 6.6, 깊이 1.5) — 윗면·옆 바깥면(사용자 2026-12-22)
        return skyC(P(U(top, wall, ledge).subtract(U(chamfer, nutTop, nutSide)), '노랑', { join: true }), { holes: [hz(12.5, 0, SK.t / 2, SK.t, SK.holeR), hz(SK.t / 2, 0, 12.5, SK.t, SK.holeR, [1, 0, 0])] }) },
      '모터 브라켓': () => skyC(bracket(2, 2, 1, 1.2, '은색', 90, 1.7, SK.pitch), { holes: bracketHoles(2, 2, 1, 1.2, 90, SK.pitch) }),   // 책4 p.5: 두 팔 모두 구멍 2개(이전 3+2 는 틀림). 모터 쪽 팔 구멍은 M3 용 작은 구멍이나 크기·간격은 못 재서 같은 구멍으로 둠
      '서보모터 브라켓': () => skyC(P(U(plate(R(20, 40, 0, 0, 1.5), [[0, -SK.pitch * 1.5, SK.holeR], [0, SK.pitch * 1.5, SK.holeR]], 1.2).subtract(box(8, 18, 6, 0, 0, -2)), box(1.2, 40, 10, 10, 0, 0)), '은색'), { holes: [-1, 1].map((s) => hz(0, s * SK.pitch * 1.5, 0.6, 1.2, SK.holeR)) }),
      'ㄱ 스틸 프레임': () => skyC(bracket(5, 3, 1, 1.2, '은색', 90, 2.2, SK.pitch), { holes: bracketHoles(5, 3, 1, 1.2, 90, SK.pitch) }),
      'ㄷ 스틸 프레임': () => { const side = (s) => along(plate(R(30, 13, 0, 0, 2), [[-SK.pitch / 2, 0, SK.holeR], [SK.pitch / 2, 0, SK.holeR]], 1.2), 'x').translate([s * 20, 0, 15]); return skyC(P(U(plate(R(41, 13), [[-SK.pitch, 0, SK.holeR], [SK.pitch, 0, SK.holeR]], 1.2), side(-1), side(1).translate([-1.2, 0, 0])), '은색'), { holes: [...[-1, 1].map((s) => hz(s * SK.pitch, 0, 0.6, 1.2, SK.holeR)), ...[-1, 1].flatMap((s) => [-1, 1].map((h) => hz(s * 19.4, 0, 15 - h * SK.pitch / 2, 1.2, SK.holeR, [1, 0, 0])))] }) },
      '2열 4구 스틸 프레임': () => { const half = plate(R(30, 26, 15, 0, 2), grid(2, 2, SK.pitch, SK.holeR).map(([x, y, r]) => [x + 16, y, r]), 1.2); return skyC(P(U(half.rotate([0, -18, 0]), half.mirror([1, 0, 0]).rotate([0, 18, 0])), '은색'), { holes: [-1, 1].flatMap((s) => [16 - SK.pitch / 2, 16 + SK.pitch / 2].flatMap((x) => [-1, 1].map((y) => ({ pos: rotY([s * x, y * SK.pitch / 2, 0.6], -s * 18), dir: rotY([0, 0, 1], -s * 18), len: 1.2, r: SK.holeR })))) }) },
      '1열 6구 스틸 프레임': () => skyC(bracket(3, 3, 1, 1.2, '은색', 135, 2.2, SK.pitch), { holes: bracketHoles(3, 3, 1, 1.2, 135, SK.pitch) }),   // 책4 p.4: 두 팔이 이루는 안쪽 각 약 45°의 V (이전 값 45 는 안쪽 각 135°라 틀렸음)
      '1열 8구 스틸 프레임': () => skyC(bracket(4, 4, 1, 1.2, '은색', 40, 2.2, SK.pitch), { holes: bracketHoles(4, 4, 1, 1.2, 40, SK.pitch) }),
      '눈 블록': () => skyC({ body: U(cyl(8, 5, 0), cyl(1.95, 4, -3.9)), color: '검정', paints: [['흰자', ring(8, 4.5, 2, 4.9), '#f4f4f2'], ['눈동자', cyl(4.5, 2.3, 4.9), '#111111']], holes: [] }, { pegs: [{ pos: [0, 0, -1.9], dir: [0, 0, -1], r: SK.holeR, len: 4 }] }),
      '십자 드라이버': () => ({ body: along(cyl(5, 45, -45), 'x'), color: '#8cc7e8', paints: [['날', U(along(cyl(1.8, 50, 0), 'x'), box(5, 1, 3.6, 50, 0, -1.8)), '#b8bcc2']], holes: [] }),
      '스패너': () => P(E(CS([R(56, 6), C(7, -30, 0), C(7, 30, 0)]).subtract(CS([hexCS(7, -30, 0), R(10, 6, 36, 0)])), 3), '은색'),
      '중간바퀴': () => { const pol = (r, a) => [r * Math.cos(a * Math.PI / 180), r * Math.sin(a * Math.PI / 180)]   // 책 5쪽 그림: 톱니 모양 검정 타이어, 흰 휠 지름 40, 큰 구멍 6(반지름 13) + 작은 구멍 3·얕은 둥근 자국 3(반지름 14.7, 번갈아) + 가운데 십자 구멍과 얕은 원 자국. 튀어나온 것 없음(사용자 2026-12-22). 지름 46·두께 18
        const marks = [90, 210, 330].map((a) => pol(14.7, a)), smallH = [30, 150, 270].map((a) => pol(14.7, a))
        const hub = plate(C(20, 0, 0, 40), [...[0, 60, 120, 180, 240, 300].map((a) => [...pol(13, a), SK.holeR]), ...smallH.map((q) => [...q, 1.2])], 18, 0).subtract(E(skyBore(), 22, -1)).subtract(U([-0.2, 17.4].flatMap((z) => [ring(6.3, 5.7, 0.8, z), ...marks.map(([x, y]) => ring(1.8, 1.0, 0.8, z, x, y))])))
        const tire = ring(23, 20, 18).subtract(U(Array.from({ length: 48 }, (_, n) => box(1.6, 1.3, 20, 22.9, 0, -1).rotate([0, 0, n * 7.5 + 3.75]))))
        const edge = (ro, ri, x = 0, y = 0) => [-0.1, 17.9].map((z) => ring(ro, ri, 0.2, z, x, y))
        const lines = U([...[0, 60, 120, 180, 240, 300].flatMap((a) => edge(SK.holeR + 0.5, SK.holeR, ...pol(13, a))), ...smallH.flatMap((q) => edge(1.65, 1.2, ...q)), ...marks.flatMap((q) => [...edge(2.05, 1.6, ...q), ...edge(1.15, 0.75, ...q)]), ...edge(6.4, 5.9), ...edge(20.1, 19.65), ...[-0.1, 17.9].map((z) => E(skyBore().offset(0.5).subtract(skyBore()), 0.2, z))])
        return skyC({ body: tire, color: '검정', paints: [['휠', hub, '#d8dade'], ['라인', lines, '#3b3e43']], holes: [] }, { holes: [hz(0, 0, 9, 18, SK.holeR), ...[0, 60, 120, 180, 240, 300].map((a) => hz(...pol(13, a), 9, 18, SK.holeR)), ...[30, 150, 270].map((a) => hz(...pol(14.7, a), 9, 18, 1.2))] }) },
      '큰기어': () => skyC(bigGear(), { holes: [hz(0, 0, 2, 6, SK.holeR), ...[0, 1, 2, 3].map((i) => hz(19.5 * Math.cos(i * Math.PI / 2), 19.5 * Math.sin(i * Math.PI / 2), 2, 4, SK.holeR))] }), '중간기어': () => skyC(gear(20, '흰색', 4, 1.95), { holes: [hz(0, 0, 2, 6, SK.holeR), ...[0, 1, 2, 3].map((i) => hz(SK.pitch * Math.cos(i * Math.PI / 2), SK.pitch * Math.sin(i * Math.PI / 2), 2, 4, SK.holeR))] }), '작은기어': () => skyC(smallGear(), { holes: [hz(0, 0, 2, 6, SK.holeR)] }),   // 책 5쪽: 작은기어 톱니 10, 큰기어 32 — 두 기어 중심 간격 39 = 3칸(모듈 1.857)
      '캐터필러 휠': () => skyC(P(U(E(gearCS(10, 24, 19).subtract(C(16)), 8), ring(5, 0.1, 8), Array.from({ length: 10 }, (_, i) => box(12, 1.6, 4, 10.5, 0, 2).rotate([0, 0, i * 36]))).subtract(E(skyBore(), 12, -1)), '갈회색'), { holes: [hz(0, 0, 4, 8, SK.holeR)] }),
      '캐터필러': () => P(U(plate(R(8, 36, 0, 0, 1), [[0, 0, 1.6]], 2), [-6, 6].map((y) => along(ring(4, 2.2, 3, -1.5), 'y').translate([6, y, 2])), [-6, 6].map((y) => box(6, 3, 2, 4.5, y, 0))).subtract(U(box(3, 3, 6, 0, 18, -2), box(3, 3, 6, 0, -18, -2))), '주황'),
      '캐터필러 타이어': () => P(U(box(36, 8, 2), [-3, -1, 1, 3].map((y) => box(36, 1, 1.2, 0, y * 0.95, 1.9)), box(5, 6, 2, -15, 0, -1.9), box(5, 6, 2, 15, 0, -1.9)), '진회색'),
      '렉 기어': () => skyC(P(U(plate(R(80 * K, 10, 0, -2), [-35, -25, -15, -5, 15, 25, 35].map((x) => [x * K, -2, SK.holeR]), 5), E(poly([[-40, 3], [40, 3], ...Array.from({ length: 64 }, (_, i) => [40 - 1.25 * i, i % 2 ? 6 : 3.2])]).scale([K, 1]), 5)), '흰색'), { holes: [-35, -25, -15, -5, 15, 25, 35].map((x) => hz(x * K, -2, 2.5, 5, SK.holeR)) }),
      '스페이서': () => skyC(P(U(cyl(4, 8, 3), cyl(1.95, 14)).subtract(cyl(1.6, 20, -1)), '갈회색'), { holes: [hz(0, 0, 7, 14, 1.6)] }),
      '크랭크': () => skyC(P(E(CrossSection.hull([C(7, -6, 0), C(7, 7, 0)]).subtract(CS([hexCS(5, -6, 0), hexCS(5, 6, 0)])), 5).add(cyl(1.95, 5, 4.9, 10, -3)), '갈회색'), { holes: [-6, 6].map((x) => hz(x, 0, 2.5, 5, 2.9)), pegs: [{ pos: [10, -3, 7.4], dir: [0, 0, 1], r: SK.holeR, len: 5 }] }),
      '고정 축': () => skyC(axle(30, true), { pegs: [{ pos: [0, 0, 0], dir: [1, 0, 0], r: SK.holeR, len: 30 }] }), '중간 축': () => skyC(axle(50), { pegs: [{ pos: [0, 0, 0], dir: [1, 0, 0], r: SK.holeR, len: 50 }] }), '긴 축': () => skyC(axle(80), { pegs: [{ pos: [0, 0, 0], dir: [1, 0, 0], r: SK.holeR, len: 80 }] }),
      '짧은보스': () => skyC(P(E(C(5).subtract(skyBore()), 4), '진회색'), { holes: [hz(0, 0, 2, 4, SK.holeR)] }),
      '긴보스': () => skyC(P(U(E(C(4).subtract(skyBore()), 12), E(C(5.5).subtract(skyBore()), 2, 5)), '진회색'), { holes: [hz(0, 0, 6, 12, SK.holeR)] }),
      '실리콘보스': () => skyC(washer(4.5, SK.holeR, '회색', 2.5), { holes: [hz(0, 0, 1.25, 2.5, SK.holeR)] }),
      '너트': () => { const p = nut(6.5, 3, '진회색'); p.holes = holeInfo([[0, 0, 1.9]], 3); return p },
      '짧은 볼트': () => bolt(8, 1.9, 3.6, '진회색'), '긴 볼트': () => bolt(12, 1.9, 3.6, '진회색'), 'M3 볼트': () => bolt(6, 1.5, 3, '은색'),
      '서보용 볼트': () => bolt(7, 1.1, 2.2, '검정'), '바퀴 고정 볼트': () => bolt(10, 1.4, 3, '검정'),
      '반구형 서포트': () => { // 책5 16번 부품 그림(사용자 2026-12-22 "열십자"): 반원판 날개 2장이 +자로 겹치고 위에 얇은 받침 원판. 날개·받침 두께 2 는 그림 비율(폭 12 기준) 추정
        const wing = E(C(6).intersect(R(12, 6, 0, -3)).add(R(12, 5.2, 0, 2.6)), 2, -1).rotate([90, 0, 0])
        return skyC(P(U(U(wing, wing.rotate([0, 0, 90])).intersect(cyl(6, 20, -10)), cyl(6, 2, 5), cyl(1.95, 3, 6.9)), '진회색'), { pegs: [{ pos: [0, 0, 8.4], dir: [0, 0, 1], r: SK.holeR, len: 3 }] }) },
      '고무줄': () => P(wire(loopPts(32, 10, 1, 0, 360), 1), '노랑'),
      '스티로폼 공': () => P(Manifold.sphere(20, 40), '분홍'),
      '스카이로보 메인보드': () => skyBottomPegs(recess(board(62, 82, 12, '진회색', [['#f08a2c', btn(-11, 16.5, 7, 1)], ['#f08a2c', btn(11, 16.5, 7, 1)], ['#1c1d20', chip(0, -3, 29, 24, 0.3)], ...[3, -2.8, -8.6].flatMap((y) => [['#6b3436', cyl(2.1, 0.3, 0.25, -11, y)], ['#4a5e36', cyl(2.1, 0.3, 0.25, 11, y)]]), ...jacks([...J3, ...J2], '#e8e8e4'), ...jacks(JP, '#d23a3a'), ...jacks([SW], '#c9ccd2'), ['#0e0f11', box(3.4, 2.1, 3, -1.8, 30.5, -3)], ...remoteMark(), ...mainboardText()]), 12, [...J3, ...J2, ...JP, SW]), [-13, 13].map((y) => [0, y])),   // 바닥 돌기 2개, 가운데에 위아래(긴 쪽 y)로(사용자 2026-12-22). 간격 26(2칸)은 추정 — 책 분홍 점 4개(±13·±26) 중 안쪽 둘. // 책 5쪽 메인보드: 주황 버튼 2, 가운데 LED 상자(빨강 3·초록 3), 포트 OUT1·OUT2·IN1·IN2, 아래 모터·전원 단자
      '스카이로보 세컨드 메인보드': () => board(62, 82, 12, '진회색', [...[-14, 0, 14].map((x) => ['#f08a2c', btn(x, -10, 6, 3)]), ['#1c1d20', chip(0, 16, 9, 15, 4)], ['#d8d8d4', chip(-25, 10, 7, 22, 5)], ['#d8d8d4', chip(25, 10, 7, 22, 5)], ['#d23a3a', chip(-6, -32, 8, 8, 6)], ['#d23a3a', chip(6, -32, 8, 8, 6)]]),
      '메가스크래치 메인보드': () => board(56, 90, 1.6, '흰색', [['#1d1e22', chip(0, 16, 12, 12)], ['#1d1e22', chip(0, -10, 10, 10)], ['#c9ccd2', chip(0, 39, 10, 8, 5)], ['#1d1e22', chip(-23, 18, 7, 26, 7)], ['#1d1e22', chip(23, 18, 7, 26, 7)], ['#d23a3a', chip(-17, -40, 8, 9, 7)], ['#d23a3a', chip(17, -40, 8, 9, 7)], ['#c9ccd2', btn(-12, -26, 4, 6)], ['#c9ccd2', btn(12, -26, 4, 6)]], 1, [-25, 25].flatMap((x) => [-42, 42].map((y) => [x, y, 1.6]))),
      'DC모터': () => skyDcMotor(),
      '파워 DC모터': () => skyC(motor('#e9e4e8'), { holes: [-23.5, 23.5].flatMap((x) => [-5, 5].map((y) => hz(x, y, 25.5, 3, 2))) }),   // 책4 p.5: 귀 구멍 4개에 모터 브라켓+M3 볼트
      '서보모터': () => motor('#c9c9cf'),   // 책2 p.5: 서보 브라켓·혼 프레임이 이미 달린 채 쓰므로(계속해서 조립에 사용) 서보 자체 연결점 없음
      '서보 혼 프레임': () => skyC(P(U(plate(CrossSection.hull([C(6, 0, 0), C(4, 36, 0)]), [8, 16, 24, 32].map((x) => [x, 0, SK.holeR]), SK.t), cyl(5, 3, -2.9)).subtract(cyl(1.3, 12, -5)), '#24344f'), { holes: [hz(0, 0, 0.05, 5.9, 1.3), ...[8, 16, 24, 32].map((x) => hz(x, 0, SK.t / 2, SK.t, SK.holeR))] }),
      '리모컨': () => skyRemote(),
      'IR센서': () => board(30, 42, 1.6, '빨강', irSensorItems()),
      '적외선[IR] 센서': () => { const p = board(16, 42, 8, '검정', [['#9ea2a8', chip(0, -4, 12, 16, 1)], ['#3b3d42', btn(0, 14, 4, 2)]]); p.paints.push(['선', wire([[0, -21, 4], [-6, -30, 1], [-20, -28, 1], [-24, -6, 1], [-22, 14, 1]]), '#b5232c']); return p },
      'LED-녹색': () => sensorSky('#38b56a'), 'LED-적색': () => sensorSky('#e0353f'), '터치센서': () => sensorSky(null),
      '커넥트 보드': () => board(34, 48, 4, '흰색', [...[14, 0, -14].map((y) => ['#d23a3a', chip(-10, y, 9, 9, 6)]), ...[14, 0].map((y) => ['#f3ead6', chip(10, y, 9, 9, 6)]), ['#1d1e22', chip(3, -14, 12, 9, 5)], ['#1d1e22', btn(0, 4, 2.5)]]),
      '건전지케이스': () => { const p = board(66, 34, 16, '#f4ecd2', [['#8f8c82', chip(26, 0, 6, 8, 1)]], 4); p.edgeAngle = 20; p.body = U(roundBox(66, 34, 16, 7, 4), [-6.5, 6.5].map((x) => cyl(2, 3, -3, x, 0))); p.body = p.body.subtract(box(6.1, 8, 7, 30, 0, 4.5)); const pin = (y) => cyl(0.65, 5.2, 0, 0, 0).rotate([0, 90, 0]).translate([27, y, 8]); p.paints.push(['단자', box(5.9, 7.9, 6.9, 30, 0, 4.55).subtract(box(8, 6.8, 5.8, 31, 0, 5.1)), '#d23a3a'], ['단자바닥', box(0.4, 6.8, 5.8, 27.25, 0, 5.1), '#8a8d92'], ['단자핀', U([pin(-1.45), pin(1.45)]), '#facc15']); return skyC(p, { pegs: [-6.5, 6.5].map((x) => ({ pos: [x, 0, -1.5], dir: [0, 0, -1], r: 2, len: 3 })) }) },   // 책1 p.49 11~13: 건전지케이스 바닥 돌기 2개(분홍 점 두 구멍, 한 칸 간격)
      '모터 케이블': () => cableLoop('#b5232c'),
      '3핀 케이블': () => cable3(),
      '전원 케이블': () => { const a = loopPts(22, 13, 1.2, 25, 335), b = loopPts(19.6, 10.6, 1.2, 25, 335), at = [0, -1].map((i) => [(a.at(i)[0] + b.at(i)[0]) / 2 + 3, (a.at(i)[1] + b.at(i)[1]) / 2]);   // 건전지케이스 ↔ 메인보드 POWER(사용자 2026-12-22): 빨강+·검정- 2선, 양 끝 빨간 2핀 플러그(모양 추정)
        const p = P(wire(a, 1.1), '#b5232c'); p.paints.push(['선검정', wire(b, 1.1), '#111214'], ['플러그', U(at.map(([x, y]) => box(8, 6, 4.4, x, y, 0))).subtract(U(at.flatMap(([x, y]) => [-1.45, 1.45].map((d) => box(5.5, 1.6, 1.6, x + 1.35, y + d, 1.4))))), '#d23a3a'], ['접점', U(at.flatMap(([x, y]) => [-1.45, 1.45].map((d) => box(0.4, 1.4, 1.4, x - 1.2, y + d, 1.5)))), '#d4af37']); return p },
      'USB 케이블': () => { const p = P(U(wire(loopPts(24, 15, 1.5, 20, 340), 1.5), wire(loopPts(18, 11, 1.5, 0, 360), 1.5)), '검정'); p.paints.push(['플러그', U(box(14, 12, 5, 30, 8, 0), box(12, 8, 4, 30, -8, 0)), '#3a3c40']); return p },
      'RC 바퀴': () => skyC(wheel(33, 26, 24, '검정', '#2f6fd0', 10, 40), { holes: [hz(0, 0, 13, 25, 1.8)] }),
      '몬스터 바퀴': () => skyC(wheel(47, 40, 27, '검정', '#b3232f', 5, 28), { holes: [hz(0, 0, 20, 39, 1.8)] }),
      '몬스터바퀴 허브': () => skyC(P(E(hexCS(12).subtract(hexCS(5)), 20), '#a81f3c'), { holes: [hz(0, 0, 10, 20, 2.9)] }),
      '몬스터바퀴 볼트': () => bolt(30, 1.6, 3, '은색', true),
    }[base]
    return t?.()
  }
  return { // 큐보 4권에서 새로 생긴 부품
    // 큐보 4권 새 부품(교재 p.6 그림 비율, 10mm 격자). 볼트는 큐보 생성기 그대로.
    '5볼트': () => ({ tris: boltTriangles(5), color: '은색', paints: [], holes: [], pegs: [{ id: 'p1', r: 2, dir: [0, -1, 0], len: 5, pos: [0, -0.9, 0] }] }),
    '135도 브라켓': () => { // 금속판 두께 1·폭 10, 꺾임 135°. 눕힌 날개 2구(간격 10) · 꺾인 날개 3구(간격 5, 첫↔셋째 10) — 교재 4권 p.6 부품 그림, 23·27·28번은 첫·셋째만 씀. 5mm 간격 구멍은 2.1(볼트 반지름 2)
      const flat = [10, 20].map((x) => [x, 2.75]), bent = [10, 15, 20].map((x) => [x, 2.1])
      const arm = (at, sign) => box(25, 10, 1, sign * 12.5, 0, -0.5).subtract(U(at.map(([x, r]) => cyl(r, 3, -1.5, sign * x, 0))))
      const q = Math.SQRT1_2
      return { body: U(arm(flat, -1), arm(bent, 1).rotate([0, -45, 0]), along(cyl(0.5, 10, -5), 'y')).translate([0, 0, 0.5]).rotate([0, 0, 180]), color: '은색', paints: [], join: true,   // 쇠(금속) 브라켓 — 책 4권 p.23 그림·메타 135브라켓과 같은 은색(사용자 2026-12-19)
        holes: [...flat.map(([x, r]) => ({ pos: [x, 0, 0.5], dir: [0, 0, -1], len: 1, r })), ...bent.map(([x, r]) => ({ pos: [-x * q, 0, 0.5 + x * q], dir: [-q, 0, -q], len: 1, r }))] } },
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
// 메타 센서 판의 3핀 핀헤더(메타 2권 2쪽 '센서와 케이블 연결'·부품 리스트 그림, 6권 11·91쪽): 판과 나란한 ㄱ자 핀 — 검정 받침에서 핀 끝(tip)까지 뻗고, 반대쪽 짧은 다리(back)는 판에 꽂힌다.
// 간격 2.54 는 3P 케이블 잭(cable3)과 같게. 받침·핀 높이는 추정
const pinHead = (x, y, tip, back) => {
  const len = (a, b) => [Math.abs(b - a), (a + b) / 2], [fl, fc] = len(y, tip), [bl, bc] = len(y, back)
  return [['#1d1e22', box(7.62, 3, 2.5, x, y, -0.05)], ['#d4af37', U([-2.54, 0, 2.54].flatMap((d) => [box(0.64, fl, 0.64, x + d, fc, 0.93), box(0.64, bl, 0.64, x + d, bc, 0.93), box(0.64, 0.64, 1.57, x + d, back, -0.05)]))]]
}
const pinMark = (x, y, c = '#d4af37', up = 1) => [c, E(poly([[-0.9, -0.7], [0.9, -0.7], [0, 0.8]]), 0.3, -0.05).rotate([0, 0, up > 0 ? 0 : 180]).translate([x, y, 0])]   // 검정 선을 맞추는 ▲(up −1 = ▼)
function sensorMeta(kind) {   // 구멍 줄 −y, 핀 +y(구멍 반대쪽 변). LED 는 좌우 2개, 터치센서는 −x 한쪽만(+x 는 버튼)
  const h = grid(5, 1, 5, 1.5).map(([x, , r]) => [x, -10, r]), head = (x) => [...pinHead(x, 7.3, 13.7, 3), pinMark(x + Math.sign(x) * 2.54, 0.8)]
  const gold = [['#d4af37', U(E(R(30.5, 4.2, 0, -10, 0.5).subtract(CS(h.map(([x, y, r]) => C(r, x, y)))), 0.3, -0.05), box(33, 0.5, 0.3, 0, -3.9, -0.05))], ['#d4af37', metaText([1, 2, 3, 4, 5].map((n) => [String(n), (n - 3) * 5, -6, 2]))]]
  const parts = kind === 'led'
    ? [...head(-12.2), ...head(12.2), ['#8d9198', U(cyl(2.5, 4.5, -0.05, 0, 4.6), Manifold.sphere(2.5, 20).translate([0, 4.6, 4.4]))]]
    : [...head(-12.2), ['#c9ccd2', chip(6.2, 4.8, 12, 12, 3)], ['#1d1e22', U([[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b]) => btn(6.2 + a * 4.4, 4.8 + b * 4.4, 0.9, 3.4)), btn(6.2, 4.8, 3.4, 7.5))]]
  const p = board(36, 28, 2, '검정', [...gold, ...parts], 1.5, h)
  p.holes = holeInfo(h, 2)   // 구멍 5개(1~5) — 없으면 다시 만들 때 DB 연결점이 지워진다
  p.paints.push(['테두리', E(R(36, 28, 0, 0, 1.5).subtract(R(33, 25, 0, 0, 1)), 2.4, -0.2), '#c9a23c'])
  return p
}
function sensorSky(led) {
  return board(16, 46, 6, '검정', [['#eceae6', chip(0, 0, 12, 42, 0.5)], led ? [led, btn(0, 12, 4, 7)] : ['#1d1e22', btn(0, 12, 3.2, 6)], ['#1d1e22', chip(0, -14, 9, 9, 6)], ['#8a8d92', btn(0, 0, 2.7, 2)]])
}
function gearFrame() {   // 교재 3단계 4쪽 큰 그림(사용자 2026-12-23 간격 5 규격): 가운데 줄 x 0·±10·±20, 옆 줄 x ±20 의 y ±5, 위아래 y ±10·±20 에 x 0·±5, 모터혼 홈 y ±5
  const holes = [...[-20, -10, 0, 10, 20].map((x) => [x, 0, 1.5]), ...[-20, 20].flatMap((x) => [-5, 5].map((y) => [x, y, 1.5])), ...[-20, -10, 10, 20].flatMap((y) => [-5, 0, 5].map((x) => [x, y, 1.5]))]
  const o = gearCS(22, 32, 28).subtract(CS([R(11, 1.6, 0, 5), R(11, 1.6, 0, -5)]))
  return P(plate(o, holes, 3), '검정', { holes: holeInfo(holes, 3) })
}

// ── 메타 메인보드·건전지케이스(사용자 2026-12-22 "메인보드는 책에 있을껀데") ──
// 교재 1단계 7쪽(윗면)·18쪽·28쪽 13번(정면)에서 읽음: 양옆 날개에 구멍 13개씩(간격 10), 두 구멍 줄 사이 140. 크기는 그림에서 잰 추정
const metaFlange = () => [-70, 70].flatMap((x) => grid(1, 13, 10, 3).map(([, y, r]) => [x, y, r]))
function metaCase(bodyH, items, cut) {
  const holes = metaFlange(), t = 2
  let body = U(plate(R(150, 130, 0, 0, 3), holes, t), E(R(128, 142, 0, 0, 3), bodyH))
  if (cut) body = body.subtract(cut)
  const p = P(body, '검정', { holes: holeInfo(holes, t) }), by = {}
  for (const [c, m] of items) (by[c] ||= []).push(m.translate([0, 0, bodyH]))
  Object.entries(by).forEach(([c, ms], i) => p.paints.push(['색' + i, U(ms), c]))
  // 볼트 규격(구멍 간격 5·반지름 1.5)에 맞춰 평면만 절반(사용자 2026-12-23 '모두 규격에 맞춰') — 모양 좌표는 옛 간격 10 기준
  const half = (m) => m.scale([0.5, 0.5, 1])
  return { ...p, body: half(p.body), paints: p.paints.map(([n, m, c]) => [n, half(m), c]), holes: p.holes.map((h) => ({ ...h, pos: [h.pos[0] / 2, h.pos[1] / 2, h.pos[2]], r: h.r / 2 })) }
}
const metaText = (list) => E(CS(list.map((a) => lettering(...a))).offset(0.01, 'Miter').simplify(0.02), 0.3, -0.05)
function metaMainboard() {
  const sock = (x, y, w, d) => box(w, d, 0.6, x, y, -0.05), pins = (x, y, n, m) => U(grid(n, m, 3.5, 0).map(([a, b]) => box(1, 1, 1.4, x + a, y + b, -0.05)))
  const sides = [-1, 1], button = (x, y, r, h) => cyl(r, h + 0.05, -0.05, x, y)
  return metaCase(12, [
    ['#0b0c0e', U(sides.map((a) => sock(a * 29, 52, 34, 13)), sides.map((a) => sock(a * 43, 15, 12, 11)), sides.map((a) => sock(a * 55, -4, 5, 48)))],
    ['#d4af37', U(sides.map((a) => pins(a * 29, 52, 6, 3)), sides.map((a) => pins(a * 43, 15, 2, 2)))],
    ['#000000', U(sides.flatMap((a) => Array.from({ length: 9 }, (_, i) => cyl(1, 0.9, -0.05, a * 55, -24 + i * 5))))],
    ['#9a9da1', U([-31, -11, 11, 31].map((x) => box(9, 6, 0.5, x, 31, -0.05)))],
    ['#f5c400', U(button(-47, -38, 6.5, 3), button(0, -39, 9, 4.5), button(27, -38, 6.5, 3), button(47, -38, 6.5, 3))],
    ['#24262a', ring(13, 9.2, 2.5, -0.05, 0, -39)],
    ['#ffffff', metaText([['OUTPUT', -29, 63, 3.5], ['INPUT', 29, 63, 3.5], ['123456', -29, 42, 3.5], ['ABCDER', 29, 42, 3.5], ['L', -43, 5, 4], ['R', 43, 5, 4],
      ['RESET', -47, -50, 3], ['BAT', -26, -61, 3.5], ['POWER', 0, -57, 3.5], ['MODE', 25, -51, 2.8], ['START', 47, -51, 2.8]])],
    ['#dcdee3', E(lettering('USB', 0, 0, 8).rotate(90).translate([59, 38]), 0.3, -0.05)],
  ], U([-33, -19].map((x) => along(cyl(3, 8, -4), 'y').translate([x, -71, 7.5]))))   // 아랫면 BAT 잭 2개(음각)
}
function metaBattery() { // 28쪽 13번: 뚜껑에 META 음각 자리·삼각 줄·아래 16볼트 구멍
  return metaCase(13, [
    ['#4c4f55', U([[0, 20, 5], [0, 14, 11], [0, 8, 17]].map(([x, y, w]) => box(w, 2.2, 0.4, x, y, -0.05)))],
    ['#141518', ring(8, 5, 0.6, -0.05, 0, -50)],
    ['#8a8d92', ring(5.5, 2.5, 1, -0.05, 0, -50)],
  ])
}

// ── 메타 4권 새 부품(교재 4권 4·93~97쪽, 2026-12-30). 치수는 모두 그림 추정(출력용 아님) ──
function metaMainboard2() { // 4쪽 윗면 그림: 출력 1~6·입력 A~E R(3핀 6열), 가운데 모드 표시 8., 왼쪽 LM.1·LM.2 / 오른쪽 RM.1·RM.2(2핀), 노랑 버튼 RESET·POWER(큰)·MODE·START, 아랫면 BAT 2. 양옆 날개 구멍은 메인보드1 과 같다
  const sock = (x, y, w, d) => box(w, d, 0.6, x, y, -0.05), pins = (x, y, n, m) => U(grid(n, m, 4, 0).map(([a, b]) => box(1, 1, 1.4, x + a, y + b, -0.05)))
  const sides = [-1, 1], motors = sides.flatMap((a) => [13, -13].map((y) => [a * 46, y])), button = (x, y, r, h) => cyl(r, h + 0.05, -0.05, x, y)
  return metaCase(12, [
    ['#0b0c0e', U(sides.map((a) => sock(a * 29, 50, 32, 14)), motors.map(([x, y]) => sock(x, y, 12, 11)), sides.map((a) => sock(a * 58, -5, 4, 48)))],
    ['#d4af37', U(sides.map((a) => pins(a * 29, 50, 6, 3)), motors.map(([x, y]) => pins(x, y, 2, 2)))],
    ['#000000', U(sides.flatMap((a) => Array.from({ length: 9 }, (_, i) => cyl(1, 0.9, -0.05, a * 58, -25 + i * 5))))],
    ['#9a9da1', E(lettering('8', -1, 50, 10), 0.3, -0.05)],
    ['#f5c400', U(button(-48, -37, 6.5, 3), button(0, -39, 9, 4.5), button(25, -37, 6.5, 3), button(47, -37, 6.5, 3))],
    ['#24262a', ring(13, 9.2, 2.5, -0.05, 0, -39)],
    ['#ffffff', metaText([['OUTPUT', -29, 61, 3.5], ['INPUT', 29, 61, 3.5], ['123456', -29, 39, 3.5], ['ABCDER', 29, 39, 3.5], ['LM', -47, 23, 3.5], ['1', -37, 23, 3.5], ['RM', 43, 23, 3.5], ['1', 53, 23, 3.5], ['L', -46, 1, 5], ['R', 46, 1, 5], ['LM', -47, -23, 3.5], ['2', -37, -23, 3.5], ['RM', 43, -23, 3.5], ['2', 53, -23, 3.5],
      ['RESET', -48, -52, 3], ['BAT', -27, -60, 3.5], ['POWER', 0, -55, 3.5], ['MODE', 24, -52, 2.8], ['START', 47, -52, 2.8]])],
    ['#dcdee3', E(lettering('USB', 0, 0, 7).rotate(90).translate([55, 33]), 0.3, -0.05)],
  ], U([-33, -19].map((x) => along(cyl(3, 8, -4), 'y').translate([x, -71, 7.5]))))
}
function metaHolePlate() { // 4권 95쪽 24·25번 검정 판(책에 이름 없음): 구멍 3줄 × 9칸(간격 10), 구멍마다 솟은 테두리, 두께 4
  const holes = grid(9, 3, 10, 3), cut = CS(holes.map(([x, y, r]) => C(r, x, y, 20)))
  const rim = CS(holes.map(([x, y]) => C(4.6, x, y, 20))).subtract(cut)
  return P(U(E(R(90, 30, 0, 0, 1.5).subtract(cut), 3.4), E(rim, 0.7, 3.3)), '검정', { holes: holeInfo(holes, 4) })
}
function metaBush(n) { // 1단 = 가로 구멍 1개(길이 7), 3단 = 3개(간격 10, 길이 25 — 32볼트가 세로로 지나감). 가운데 긴 구멍에 축·볼트
  const len = n === 1 ? 7 : 25, r = n === 1 ? 3.5 : 4, xs = n === 1 ? [0] : [-10, 0, 10]
  const body = along(cyl(r, len, -len / 2), 'x').translate([0, 0, r]).subtract(U([along(cyl(1.6, len + 2, -len / 2 - 1), 'x').translate([0, 0, r]), ...xs.map((x) => cyl(1.5, 2 * r + 2, -1, x, 0))]))
  return P(body, '은색', { holes: [...xs.map((x) => hz(x, 0, r, 2 * r, 1.5)), hz(0, 0, r, len, 1.6, [1, 0, 0])] })
}
function metaLongAxle() { // 4권 97쪽 28번(책에 이름 없음): 지름 3 쇠막대, 한쪽 끝 가는 촉. 길이 160 은 그림 추정
  const p = P(U(along(cyl(1.5, 156, -76), 'x'), along(cyl(1, 4.1, -80), 'x')), '은색')
  return skyC(p, { pegs: [hz(0, 0, 0, 160, 1.5, [1, 0, 0])] })
}

// ── 눕혀서 가운데 맞추고 STL ──
const lay = (m) => m.rotate([-90, 0, 0])
function tris(m) { const g = m.getMesh(), t = new Float32Array(g.triVerts.length * 3); for (let i = 0; i < g.triVerts.length; i++) for (let k = 0; k < 3; k++) t[i * 3 + k] = g.vertProperties[g.triVerts[i] * g.numProp + k]; return t }
function bounds(t) { const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; t.forEach((v, i) => { lo[i % 3] = Math.min(lo[i % 3], v); hi[i % 3] = Math.max(hi[i % 3], v) }); return { lo, hi, mid: lo.map((v, k) => (v + hi[k]) / 2) } }
// ── 메타 5·6권 새 부품(2026-12-30). 치수는 모두 교재 그림 추정(구멍 간격 5·메인보드 폭 75·서보 귀 간격 47 을 자로 삼아 잼) ──
const GRIP = 13, gripTeeth = () => gearCS(16, 14, 11.4)   // 집게 두 축 사이 26 = 톱니 피치 반지름 13(5권 127쪽)
const gripBody = (servo) => { // 집게 몸체판(5권 125·127쪽): 위 = 서보 축이 나오는 큰 구멍 + 서보 귀 구멍 4, 아래 = 축 구멍 2. 원점 = 두 축의 가운데
  const out = poly([[-9, 14], [-29, 8], [-30.5, -8.5], [-24, -25], [24, -25], [30.5, -8.5], [29, 8], [9, 14]].reverse())
  const hs = [...grid(9, 1, 5, 1.5).map(([x, , r]) => [x, -19, r]), ...grid(3, 1, 5, 1.5).map(([x, , r]) => [x, -14, r]), [-GRIP, 0, 1.5], ...(servo ? [[GRIP, 0, 10], ...[-19.5, 27.5].flatMap((x) => [-5, 5].map((y) => [x, y, 1.5]))] : [[GRIP, 0, 1.5]])]
  return gripPlate(out, hs)
}
const gripPlate = (out, hs, gold) => { // 금색 판 + 검은 면(메타 프레임과 같은 색 규칙)
  const p = P(plate(out, hs, 2), '금색', { holes: holeInfo(hs, 2) })
  if (!gold) { const face = out.offset(-1.4, 'Miter').subtract(CS(hs.map(([x, y, r]) => C(r, x, y)))); p.paints.push(['검은면', U(E(face, 0.2, 2), E(face, 0.2, -0.2)), '#1d1e22']) }
  return p
}
const GRIP_EDGE = [[17, 3], [35, 3], [52, 9], [62, 20], [66, 27]], gripBite = () => CS(GRIP_EDGE.slice(1).flatMap((q, i) => { const o = GRIP_EDGE[i], n = Math.max(2, Math.round(Math.hypot(q[0] - o[0], q[1] - o[1]) / 4)); return Array.from({ length: n }, (_, k) => C(1.3, o[0] + (q[0] - o[0]) * (k + 0.5) / n, o[1] + (q[1] - o[1]) * (k + 0.5) / n, 10)) }))
const gripFinger = () => gripPlate(CS([gripTeeth(), poly([[4, 9], ...GRIP_EDGE, [69, 26], [67, 17], [58, 3], [45, -8], [16, -11], [4, -10]].reverse())]).subtract(gripBite()), [[0, 0, 1.6], [12, 0, 1.5], [31, -4, 1.5], [40, -2, 1.5], [49, 4, 1.5]])
const gripTip = () => gripPlate(poly([[24, 1], ...GRIP_EDGE.slice(1), [69, 26], [67, 17], [58, 3], [45, -8], [36, -7]].reverse()).subtract(gripBite()), [[40, -2, 1.5], [49, 4, 1.5]], true)
function metaBigWheel() { // 5권 22번·6권 30번: 굵은 블록 타이어 지름 100·폭 55(메인보드 폭과 비교), 살 6개 휠, 가운데 휠커넥터 육각
  const w = 55, r = 50, tire = U(ring(r - 4, 34, w), Array.from({ length: 20 }, (_, i) => box(7, 8, 25, r - 3.5, 0, i % 2 ? 28 : 2).rotate([0, 0, i * 18])))
  const hub = U(ring(34.1, 31, w - 6, 3), Array.from({ length: 6 }, (_, i) => box(26, 6, 5, 19, 0, w - 16).rotate([0, 0, i * 60])), E(C(8).subtract(hexCS(8.4)), 24, w - 30), E(C(8).subtract(C(1.6)), 3, w - 6))
  return metaHole({ body: tire, color: '검정', paints: [['휠', hub, '#2a2c30']], holes: [] }, w - 18, 24)
}
const cableEnd = (x, y) => box(12, 5.4, 2.6, x, y, 0)
const META56 = {
  '양축서보모터': () => { const p = metaMotor('#6b3fa0', ['#111214', '#eee3c0', '#eee3c0'], 'DS-1200'); p.paints.push(['뒤축', E(META_HEX().subtract(C(1.1)), 5, -5).translate([9, 0, 0]), HEX.금색]); p.paints.forEach((x) => { if (x[0] === '축') x[2] = HEX.금색 }); return skyC(p, { pegs: [hz(9, 0, -2.5, 5, 2.5, [0, 0, -1])] }) },
  '서보브라켓': () => { // 5권 53쪽 10번·106쪽 24번: 바닥판(4×2 + 엇갈린 3) + 세운 뒤판 + 양옆 귀(구멍 2, 간격 10 = 서보 귀 구멍)
    const hs = [...grid(4, 2, 10, 1.5), ...grid(3, 1, 10, 1.5)], base = plate(R(40, 24, 0, 0, 1), hs, 1), wall = plate(R(40, 24, 0, 12, 1), hs.map(([x, y, r]) => [x, y + 13, r]), 1).rotate([90, 0, 0]).translate([0, 12, 0])
    const ear = (x) => plate(R(9, 20, x, 10, 1), [[x, 5, 1.5], [x, 15, 1.5]], 1).rotate([90, 0, 0]).translate([0, -7, 0]), web = (x) => box(8, 1, 3, x * 21.5, -7.5, 0)
    return P(U(base, wall, ear(-23.5), ear(23.5), web(-1), web(1)), '#dcd9c8', { holes: [...holeInfo(hs, 1), ...hs.map(([x, y]) => hz(x, 11.5, y + 13, 1, 1.5, [0, 1, 0])), ...[-23.5, 23.5].flatMap((x) => [5, 15].map((z) => hz(x, -7.5, z, 1, 1.5, [0, 1, 0])))] })
  },
  '휠커넥터': () => skyC(P(U(E(hexCS(8), 20), E(hexCS(11), 5, 20)).subtract(U(cyl(1.6, 27, -1), E(META_HEX(), 8, -1))), '검정'), { holes: [hz(0, 0, 3.5, 7, 2.5), hz(0, 0, 16, 18, 1.6)] }),
  '큰바퀴': metaBigWheel,
  '80샤프트': () => skyC(P(along(cyl(1.5, 80, -40), 'x'), '은색'), { pegs: [hz(0, 0, 0, 80, 1.5, [1, 0, 0])] }),
  '물걸레': () => P(cyl(27, 2, 0, 0, 0, 40), '회색'),
  '벨크로테이프': () => P(box(25, 18, 1.2), '검정'),
  '집게 몸체판(위)': () => gripBody(true), '집게 몸체판(아래)': () => gripBody(false), '집게 손가락판': gripFinger, '집게 짧은 손가락판': gripTip,
  '2P 연장케이블': () => { const w = [0, 1].map((i) => loopPts(24 - i * 1.8, 14 - i * 1.8, 1.2, 25, 335)), at = [0, -1].map((k) => [w[0].at(k)[0] + 5, w[0].at(k)[1]]); const p = P(wire(w[0], 0.8), '#111214'); p.paints.push(['선2', wire(w[1], 0.8), '#c8202a'], ['커넥터', U(at.map(([x, y]) => cableEnd(x, y))), '#161616']); return p },
  // 센서 판(6권 11·14쪽 리모컨 수신부, 91쪽 레이저 모듈): 수신부는 −x 에 핀헤더(핀 +y = 구멍 반대쪽), 레이저는 가운데 핀헤더(핀 +y = 구멍 줄 쪽, 케이블이 구멍 위로 지나감)
  '리모컨 수신부': () => { const hs = grid(5, 1, 5, 1.5).map(([x, , r]) => [x, -8.5, r]), p = board(28, 24, 2, '검정', [...pinHead(-10, 6, 11.7, 2.8), pinMark(-12.54, 0.6), ['#1d1e22', U(box(5, 4.5, 6, -3.5, 4.5, -0.05), chip(8.5, 3, 3, 3, 2))], ['#8d9198', btn(-3.5, 0.6, 2.4, 5)], ['#e9eaec', metaText([['12345', 0, -4.6, 2.2, 6.5]])]], 1.5, hs); p.holes = holeInfo(hs, 2); return p },
  '레이저 모듈': () => { const hs = grid(5, 1, 5, 1.5).map(([x, , r]) => [x, 14, r]), p = board(28, 36, 2, '검정', [['#e9eaec', E(R(22, 24, 0, -4).subtract(R(20, 22, 0, -4)), 0.3, -0.05)], ['#c9a23c', along(cyl(3.2, 12, -21), 'y').scale([1, -1, 1]).translate([0, -36, 3.2])], ['#1d1e22', chip(0, -7, 10, 10, 0.5)], ['#e9eaec', box(7.62, 3, 2.5, 0, 0.5, -0.05)], pinHead(0, 0.5, 7, -2.5)[1], pinMark(5.6, 5, '#e9eaec', -1)], 1.5, hs); p.holes = holeInfo(hs, 2); return p },
  '리튬폴리머 배터리': () => { const p = metaBattery(); p.paints.push(['선', wire([[0, 35, 6], [0, 42, 6], [6, 47, 4], [14, 48, 3]], 1.3), '#c9c8bf']); return p },   // 6권 2쪽: 건전지 케이스와 같은 상자 + 흰 전원선
  '쇼트잭': () => P(U(along(cyl(3.4, 9, -4.5), 'x').translate([0, 0, 3.4]), cyl(3, 7, 3.4, -3, 0), along(cyl(2, 5, 4.4), 'x').translate([0, 0, 3.4])), '검정'),
  '프로펠러 모터판': () => { const hs = [[-20, 15, 1.6], [20, 15, 1.6], [-20, -15, 1.6], [20, -15, 1.6]], big = CS([C(4, -21, 0), C(4, 21, 0), R(20, 11, 0, 21), R(20, 11, 0, -21), C(10.2, 0, 0).intersect(R(24, 15.4))]); return P(plate(C(32.5, 0, 0, 40).subtract(big), hs, 10), '검정', { holes: holeInfo(hs, 10) }) },
  '130모터': () => { const p = P(U(E(C(10).intersect(R(24, 15)), 25), cyl(3, 2, 25)), '은색'); p.paints.push(['축', cyl(1, 9, 26.9), '#e9eaec'], ['선', wire([[-5, 3, 0], [-9, 5, -4], [-16, 6, -5]], 0.7), '#c8202a'], ['선2', wire([[5, 3, 0], [2, 8, -4], [-12, 10, -5]], 0.7), '#111214']); return skyC(p, { pegs: [hz(0, 0, 31.5, 9, 1)] }) },
  '프로펠러': () => skyC(P(U(cyl(4.5, 9), Array.from({ length: 4 }, (_, i) => E(CrossSection.hull([C(2.5, 4, 0), C(7, 24, 0), C(3.5, 28, 3)]), 1.4, -0.7).rotate([25, 0, 0]).translate([0, 0, 4.5]).rotate([0, 0, i * 90]))).subtract(cyl(1, 11, -1)), '빨강'), { holes: [hz(0, 0, 4.5, 9, 1)] }),
  '페트병': () => { const cone = (r1, r2, h, z) => Manifold.cylinder(h, r1, r2, 40).translate([0, 0, z]); const p = P(U(cyl(35, 100, 0, 0, 0, 40), cone(35, 14, 28, 100), cyl(14, 20, 128, 0, 0, 40)).subtract(U(cyl(33.5, 100.1, -1, 0, 0, 40), cone(33.5, 12.5, 28, 99), cyl(12.5, 24, 126, 0, 0, 40))), '#dfe8ec'); p.paints.push(['띠', ring(35.4, 34.9, 22, 26), '#8a8d92'], ['나사산', U([132, 137, 142].map((z) => ring(15, 13.9, 1.6, z))), '#cfd9de']); return p },
}

function build(p) {
  const body = p.tris ? Array.from(p.tris) : tris(lay(p.body)), b = bounds(body)
  const all = [body, ...p.paints.map((x) => tris(lay(x[1])))]
  all.forEach((t) => t.forEach((v, i) => { t[i] = v - b.mid[i % 3] }))
  const paints = p.paints.map(([name, , color], i) => { const t = all[i + 1], q = bounds(t); return { name, color, tris: t, at: { x: q.mid[0], y: q.lo[1] - (b.lo[1] - b.mid[1]), z: q.mid[2] } } })
  if (p.lines) {   // 꺾인 모서리마다 0.1mm 선
    const kit = makeKit(24); for (const t of all) addBendLines(kit, t)
    const t = kit.result(), q = bounds(t)
    paints.push({ name: '선', color: p.lines, tris: t, at: { x: q.mid[0], y: q.lo[1] - (b.lo[1] - b.mid[1]), z: q.mid[2] } })
  }
  const turn = (v) => [v[0], v[2], -v[1]]
  const holes = p.holes.map((h, i) => ({ id: 'h' + (i + 1), pos: turn(h.pos).map((v, k) => +(v - b.mid[k]).toFixed(3) + 0), dir: turn(h.dir), len: h.len, r: h.r, through: h.through ?? true }))
  const pegs = p.pegs || []
  return { body, paints, holes, pegs, size: b.lo.map((v, k) => +(b.hi[k] - v).toFixed(1)) }
}

const args = process.argv.slice(2), WRITE = args.includes('--write'), only = args.filter((a) => !a.startsWith('--'))
const url = process.env.SUPABASE_URL + '/rest/v1/ivs_part_catalog', key = process.env.SUPABASE_SERVICE_ROLE_KEY
const H = { apikey: key, Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' }
const CATS = { technic: '76a2d78d-681f-4df5-8b80-27882532f6f8', meta: '4e7d356c-8952-44b9-ab00-f89a6a2f5203', sky: 'd44bbf99-1fe0-4a99-b8a9-ffcefd8039ff', cubo: '6fa8abd9-7684-47a2-bd7f-2bc9a6e3fbe6' }
const CUBO_NEW = ['5볼트', '135도 브라켓', '메타 모터혼', '기어 프레임', '3P 연장핀', 'EVA 스펀지', '리튬인산철 SET']
const b64 = (t) => 'data:application/octet-stream;base64,' + Buffer.from(trianglesToStl(t)).toString('base64')
const COLOR_NAME = (c) => (c.startsWith('#') ? null : c === '파란색' ? '파랑' : c)
const fails = [], backup = []
let done = 0, sum = 0
// 조립할 때 잊지 말 것(사용자 2026-12-22 "다 기록해놔"): short 는 부품 관리 크기 칸에, detail 은 부품 DB 상세내역에 덧붙인다('돌기·구멍 목록' 키는 쓰지 않는다 — 쓰면 DB 트리거가 연결점을 덮는다)
const SKY_MEMO = {
  '중간바퀴': { short: '지름 46·두께 18 / 가운데 육각 축 구멍 + 구멍 6(반지름 13)', detail: { '크기': '바깥 지름 46mm·두께 18mm(사용자 2026-12-22). 책1 5쪽 모양: 톱니 타이어·흰 휠 지름 40(추정)·양면 들어감 3(추정)' } },
  '건전지케이스': { short: '바닥 돌기 2개(긴 쪽, 간격 13) / 짧은 쪽 끝면 2핀 단자(음각·금색 핀), 선 없음 → 전원 케이블로 연결', detail: {
    '돌기 위치': '바닥(큰 뒷면) 가운데, 긴 축을 따라 2개, 간격 13(1칸) — 교재 p49 11·12번 분홍 점 이웃 구멍 2개',
    '전선': '케이스에 붙은 선 없음. 짧은 쪽 끝면의 2핀 단자(음각, 금색 핀, 메인보드 POWER 잭과 같은 모양 — 사용자 확인 2026-12-22, 치수 추정)에 전원 케이블을 꽂는다' } },
  '3핀 케이블': { short: 'IR센서 ↔ 메인보드 IN / 검정(-)·아이보리(+)·아이보리(SIG), 양 끝 3핀 암(구멍) 잭 / 1권 2개', detail: {
    '용도': 'IR센서 3핀 핀헤더 ↔ 메인보드 IN1·IN2(교재 1권 67·86쪽 모드 그림, 85쪽 3핀 케이블 정리)',
    '수량': '1권 2개 — 센서 L·R 두 곳에 동시에 꽂음(교재 67·86쪽)',
    '모양': '검정(-)·아이보리(+)·아이보리(SIG) 3선, 양 끝 큐보 3핀 케이블과 같은 잭(사용자 확인 2026-12-22, 크기는 메인보드 홈에 맞춰 14×6.7×2.6). 케이블 쪽=암(구멍), 센서·보드 쪽=핀(사용자 2026-12-22). 선 길이는 추정' } },
  'IR센서': { short: '빨간 기판·검정 케이스 / 3핀 핀헤더 2개(- + SIG, 금색)', detail: {
    '모양': '교재 1권 5쪽 사진: 투명 LED 2 + 검정 수광부 2, 가운데 십자 나사, 아래 3핀 핀헤더 2개(좌·우, 핀 금색), 핀 글씨 - + SIG, IR SENSOR. 핀은 판과 나란히 아래 변 바깥을 향하고 그 변 테두리는 터 있음(교재 1권 85쪽 36번). 높이·세부 치수는 추정' } },
  '리모컨': { short: 'ID·1·2·3·되돌리기 / 좌우 노랑 위·하늘 아래 / 연두 6개', detail: {
    '모양': '교재 1권 5쪽 사진(사용자 2026-12-22): 아래가 넓은 파란 게임패드, 회색 ID·1·빈 타원/2·3·되돌리기, 좌우 노랑 위·하늘 아래 버튼, 가운데 연두 타원 3×2(흰 아이콘). 상표 글씨는 넣지 않음. 두께·버튼 높이·아이콘 모양은 추정' } },
  '전원 케이블': { short: '건전지케이스 ↔ 메인보드 POWER / 빨강(+)·검정(-) 2선, 양 끝 빨간 2핀 암(구멍) 플러그 / 1권 2개', detail: {
    '용도': '건전지케이스 2핀 단자 ↔ 메인보드 POWER 잭(사용자 확인 2026-12-22). 교재 1권 부품리스트(5쪽)에는 따로 적혀 있지 않음',
    '수량': '1권 2개 — 사용자 확인(2026-12-22)',
    '모양': '빨강(+)·검정(-) 2선, 양 끝 빨간 2핀 플러그. 케이블 쪽=암(구멍, 안에 금색 접점), 보드·케이스 쪽=핀(사용자 2026-12-22). 플러그 모양·치수·선 길이는 추정' } },
  'DC모터': { short: '윗면·아랫면·축 쪽 면에 돌기 / 뒤 면 D자 모터 기둥·옆 칸에서 선 나옴 / 선 2핀 검정(-)·빨강(+)', detail: {
    '돌기 위치': ['윗면 2개: 좌우 ±13, 축 쪽 면에서 6.5 (p6·p7) — 5열 9구 판 바깥 줄 구멍에 끼우면 축 쪽 면이 판 옆 끝에 맞음', '아랫면 2개: 같은 자리 (p1·p2)', '축 쪽 면: 양옆 2개(p3·p4) + 축 둘레 턱 지름 6(p5)'],
    '돌기 모양': '모든 면 민짜 원기둥 지름 4 이하·높이 3, 받침·십자 홈 없음(사용자 2026-12-22)',
    '돌기 색': '돌기 색은 화면 구분용(실물은 검정)',
    '모터 몸통': '각진 상자 길이(선 방향) 41.5(축에서 선 쪽 19.5·반대쪽 22, 책 로켓카 3·4번에서 모터 끝 = 블록 끝 = 판 끝) · 깊이 20 · 높이 20. 뒤 면의 선 반대쪽에 축과 평행한 D자 모터 기둥(평평한 변이 선 쪽, 13×14, 돌출 9, 끝 가운데 작은 구멍), 바로 옆 벽으로 둘러싸인 칸 안에서 검정·빨강 선이 나옴(사용자 사진 2026-12-22·책 5·7쪽, 치수는 추정)',
    '전선': '2핀, 검정 = -, 빨강 = +. 선 끝 플러그는 암(구멍) — 핀은 보드 쪽(사용자 2026-12-22, 모양은 추정). 3D에서는 선을 잘라 짧은 토막만 그림(플러그 생략, 사용자 2026-12-22)',
    '두 모터': '좌우 마주 놓기: 축은 바깥, 둥근 모터 기둥은 서로를 향하고, 전선은 둘 다 같은 쪽. 같은 부품을 선 방향 축으로 180° 돌려(하나는 위아래 뒤집힘) 놓는다 — 거울 부품 필요 없음(로켓카 1번 그림·사용자 사진 2026-12-22)' } },
  '스카이로보 메인보드': { short: '뒷면 중심 돌기 2개(위아래) / 잭=음각 홈 / ON·OFF 좌우 슬라이드 스위치 / LED 빨강 3·연두 3(4·2·1)=모드 표시 / 핀=금색, 점=검정(-)·빨강(+)·흰색(s) / IN·OUT 3핀·모터 2핀 / POWER 빨간 2핀(종류 미확정)', detail: { '커넥터 잭': '윗면 아래로 파인 홈(음각). 홈 벽·바닥에 색, 핀은 홈 안(사용자 확인 2026-12-22)', 'ON/OFF 스위치': '위 가운데 좌우로 미는 슬라이드 스위치(사용자 확인). 위치는 책 그림, 크기 8×3mm·깊이 3mm 추정', 'LED': '빨강 3(왼쪽)·연두 3(오른쪽), 위부터 4·2·1 = 모드 표시(사용자 확인). 빨강·연두가 각각 무슨 모드인지는 미정',
    '뒷면 돌기': '가운데 2개, 위아래(USB 쪽 ↔ 모터 단자 쪽)로 나란히. 간격 26(2칸)은 추정 — 책 분홍 점은 4개(±13·±26)로 그려져 있어 확인 필요',
    '리모컨 수신부': '스위치 바로 아래 평면 표시(돌출·음각 없음). 리모컨 수신부(표시), 사용자 2026-12-22', '윗면 글자': 'USB, OFF·ON, Select·Enter, OUT1·OUT2·IN1·IN2, -·+·s, LED 4·2·1, L-MOTOR·POWER·R-MOTOR. 판의 J-ROBO 글씨는 넣지 않음(사용자 2026-12-22 삭제)', '주황 버튼': '윗면에서 1mm 만 돌출(사용자 지시, 높이 추정)',
    'IN·OUT 잭': '3핀, 핀=금색, 옆 점=위부터 검정(-)·빨강(+)·흰색(s). 큐보 서보모터·3핀 케이블과 같은 잭. IN2·OUT2 점은 추정',
    'L-MOTOR·R-MOTOR 잭': '2핀, 핀=금색, 아래 점=검정(-)·빨강(+). 2핀 모양은 추정',
    'POWER 잭': '빨간 2핀 2개, 잭 종류 미확정',
    '책 그림과 다른 곳': '모델에 USB 홈·옆 홈이 없다' } } }
for (const [cat, id] of Object.entries(CATS)) {
  if (only.length && only.every((o) => o.includes(':') && !o.startsWith(cat + ':'))) continue   // 다른 브랜드 목록은 읽지 않는다
  const get = async (q) => { for (let i = 0; ; i++) { const res = await fetch(`${url}?${q}`, { headers: H }); if (res.ok) return res.json(); if (i > 5) throw new Error('읽기 실패 ' + res.status); await new Promise((r) => setTimeout(r, 10000)) } }
  for (const head of await get(`select=id,name:light->>name&light->>category=eq.${id}`)) {
    const name = head.name
    if (cat === 'cubo' && !CUBO_NEW.includes(name)) continue
    if (only.length && !only.some((o) => o.includes(':') ? o === cat + ':' + name : name.includes(o) || cat === o)) continue   // "sky:너트" = 그 브랜드의 이름이 똑같은 부품 하나만
    let out
    try { const p = make(cat, name); if (!p) { fails.push(cat + ' ' + name + ': 모양 없음'); continue } out = build(p); out.pitch = p.pitch; out.color = p.color; out.edgeAngle = p.edgeAngle } catch (e) { fails.push(cat + ' ' + name + ': ' + e.message); continue }
    const chk = checkMesh(out.body), total = out.paints.reduce((n, q) => n + q.tris.length / 9, chk.triangles)
    if (chk.open || chk.same || !(chk.volume > 0)) fails.push(`${cat} ${name}: 짝없는 ${chk.open} 겹침 ${chk.same} 부피 ${chk.volume.toFixed(0)}`)
    for (const q of out.paints) { const b = bounds(q.tris); if (Math.max(...b.hi.map((v, k) => v - b.lo[k])) < 5) fails.push(`${cat} ${name}: 색칠 조각 ${q.name} 5mm 미만(뷰어가 1000배로 키움)`) }
    done++; sum += total
    if (total > Math.max(3000, out.holes.length * 530)) console.log('  삼각형 많음', cat, name, total, '구멍', out.holes.length)
    if (!WRITE) continue
    const [r] = await get(`select=id,data&id=eq.${head.id}`)
    const hex = HEX[out.color] || out.color
    const shape = (t, color, at, file, paint) => ({ ...at, op: 'add', rx: 0, ry: 0, rz: 0, type: 'import', color, ...(paint ? { paint: true } : {}), fileName: file, brightness: 100, fileDataUrl: b64(t) })
    const spec = { pitch: out.pitch || 10, margin: out.pitch === 5 ? 4 : 5, thickness: out.size[1], boreRadius: out.holes[0]?.r || 0, holeCoords: [], holeLabels: [],
      shapes: [{ ...shape(out.body, hex, { x: 0, y: 0, z: 0 }, name + '.stl'), ...(out.edgeAngle ? { edgeAngle: out.edgeAngle } : {}) }, ...out.paints.map((q) => shape(q.tris, q.color, q.at, `${name}_${q.name}.stl`, true))] }
    const data = { ...r.data, color: COLOR_NAME(out.color) || r.data.color, size: `${out.size[0]}×${out.size[2]}×${out.size[1]}mm (교재 그림 추정)`, spec,
      connectors: isDeepStrictEqual([r.data.connectors?.holes, r.data.connectors?.pegs, r.data.connectors?.size], JSON.parse(JSON.stringify([out.holes, out.pegs, out.size]))) ? r.data.connectors   // 연결점이 같으면 확인 기록(note·confidence)을 남긴다
      : { note: '교재 그림에서 추정', pegs: out.pegs, holes: out.holes, size: out.size, confidence: 'estimated' }, image_svg: null, primary_image: 'front' }
    const memo = cat === 'sky' && SKY_MEMO[name]
    if (memo) { data.size += ' · ' + memo.short; data.detail = { ...r.data.detail, ...memo.detail } }
    if (isDeepStrictEqual(r.data.spec?.shapes, spec.shapes) && isDeepStrictEqual(r.data.connectors?.holes, out.holes) && isDeepStrictEqual(r.data.connectors?.pegs, out.pegs) && (!memo || (r.data.size === data.size && isDeepStrictEqual(r.data.detail, data.detail)))) continue   // 모양·연결점이 같으면 썸네일을 지우지 않는다
    console.log('  바뀜', cat, name, out.size.join('×'))
    if (!isDeepStrictEqual(r.data.spec?.shapes, spec.shapes)) { delete data.thumbnail3d; delete data.thumbKey }   // 연결점만 바뀌면 썸네일은 그대로 둔다
    backup.push(r)
    fs.writeFileSync(new URL(`./DB백업/metasky_${process.env.RUN || 'run'}.json`, import.meta.url), JSON.stringify(backup))
    const w = await fetch(`${url}?id=eq.${r.id}`, { method: 'PATCH', headers: { ...H, Prefer: 'return=minimal' }, body: JSON.stringify({ data }) })
    if (!w.ok) fails.push(cat + ' ' + name + ': 저장 실패 ' + w.status)
  }
}
console.log((WRITE ? '저장' : '만듦'), done, '개 | 평균 삼각형', Math.round(sum / (done || 1)))
console.log(fails.length ? '실패 ' + fails.length + '\n' + fails.join('\n') : '실패 없음')
