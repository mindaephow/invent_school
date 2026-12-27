// 콜로지칼(골드버그) 기둥·핀·연결대 3종·직선레일·클립·바구니·구슬·종이테이프·경첩·1열브라켓·2열브라켓 STL. 사용: node scripts/make-colozical-parts.mjs <저장 폴더> [부품 이름 …] [--write] (이름을 안 주면 전부)
// --write: 부품 행(ivs_part_catalog, subject=goldberg, 같은 이름)에 모델·크기·연결점·콜로지칼 카테고리를 넣고 thumbnail3d 를 비운다. 덮어쓰기 전 행은 scripts/DB백업/ 에 저장.
// 모양·치수·색 = 설계 화면의 원래 부품(design-parts.js·design.html, 사용자 2026-12-01 '원래 사이즈랑 모양'). 구멍은 지름 10 일자(리벳 방식 아님). 모든 부품의 바닥 y=0.
//   기둥: 길이×두께 10×폭 20, 간격 20 관통 구멍 한 줄, 양 끝에 돌기(길이 7.5). 돌기 반지름은 4.95 — 5 면 끝면(높이 10)의 위아래 변에 닿아 모델이 끊긴다
//   I자핀: 지름 10, 길이 40(설계 화면 기본값)
//   +연결대(옛 이름 ㄱ자연결대)·ㄱ자연결대·I자연결대: 16mm 정육면체, 옆 면에 지름 10 돌기(길이 20) 4개·직각 2개·마주 보는 2개, 위·아래 지름 10 구멍(원래는 그림만 있어 위에서 아래까지 뚫음 — 정한 값)
import fs from 'node:fs'
import Module from 'manifold-3d'
import { makeKit, trianglesToStl } from '../app/lib/cubo-mesh-kit.js'
import { checkMesh, conformTJunctions } from '../app/lib/cubo-mesh-repair.js'
import { boltTriangles, nutTriangles } from '../app/lib/cubo-bolt-mesh.js'
import { arcGeometry } from '../app/lib/cubo-arc-frame-mesh.js'
import { addCounterbores } from '../app/lib/colozical-counterbore.js'
const wasm = await Module(); wasm.setup()

const R = 5, SEG = 20

// 옆면에 돌기 달기: 면(가로 u0~u1, 높이 y0~y1, 가운데 (0,cy))에 돌기 자리를 비우고 돌기를 세운다. map = (가로, 바깥으로, 높이) → 부품 좌표(회전)
function pegFace(kit, map, halfW, y0, y1, cy, r, len) {
  const f = makeKit(SEG)   // 면 좌표: x=가로, y=바깥으로, z=높이
  f.cell(0, cy, r, -halfW, halfW, y0, y1, 0, 1)
  f.cyl(0, cy, r, 0, len, 1)
  f.annulus(0, cy, 0, r, len, 1)
  kit.append(f.result(), ([x, y, z]) => map(x, y, z))
}

function pillar(n) {
  const L = n * 20, H = 10, W = 20, PEG_R = 4.95, PEG_LEN = 7.5, kit = makeKit(SEG), { quad, P } = kit, holes = []
  for (let i = 0; i < n; i++) {
    const lo = -L / 2 + i * 20, hi = lo + 20, c = lo + 10
    kit.cyl(c, 0, R, 0, H, -1)
    kit.cell(c, 0, R, lo, hi, -W / 2, W / 2, 0, -1); kit.cell(c, 0, R, lo, hi, -W / 2, W / 2, H, 1)
    for (const s of [-1, 1]) quad(P(lo, 0, s * W / 2), P(hi, 0, s * W / 2), P(hi, H, s * W / 2), P(lo, H, s * W / 2), 0, 0, s)
    holes.push({ id: 'h' + (i + 1), pos: [c, 0, 0], dir: [0, -1, 0], r: R, len: H, through: true })
  }
  pegFace(kit, (u, out, y) => [L / 2 + out, y, u], W / 2, 0, H, H / 2, PEG_R, PEG_LEN)
  pegFace(kit, (u, out, y) => [-L / 2 - out, y, -u], W / 2, 0, H, H / 2, PEG_R, PEG_LEN)
  const pegs = [1, -1].map((s, i) => ({ id: 'p' + (i + 1), pos: [s * L / 2, H / 2, 0], dir: [s, 0, 0], r: PEG_R, len: PEG_LEN }))
  return { kit, color: '#8C8F96', size: `${L}×${H}×${W}mm, 구멍 ${n}개(지름 10mm, 간격 20mm), 양 끝 돌기 ${PEG_LEN}mm`, box: [L + PEG_LEN * 2, H, W], holes, pegs }
}

function pin() {
  const L = 40, kit = makeKit(SEG)
  kit.cyl(0, 0, R, 0, L, 1); kit.annulus(0, 0, 0, R, 0, -1); kit.annulus(0, 0, 0, R, L, 1)
  const pegs = [{ id: 'p1', pos: [0, 10, 0], dir: [0, -1, 0], r: R, len: 10 }, { id: 'p2', pos: [0, L - 10, 0], dir: [0, 1, 0], r: R, len: 10 }]
  return { kit, color: '#D9534F', size: `지름 10mm, 길이 ${L}mm`, box: [R * 2, L, R * 2], holes: [], pegs }
}

// 돌기 방향(keep)만 다른 연결대 3종: +연결대(4) · ㄱ자(직각 2) · I자(마주 보는 2). 돌기를 뺀 면은 구멍 없는 평평한 면(사용자 2026-12-04). 모델 원점 = 정육면체 가운데
function bracket(keep = [0, 1, 2, 3]) {
  const S = 16, h = S / 2, OUT = 20, kit = makeKit(SEG)
  kit.cyl(0, 0, R, 0, S, -1)
  kit.cell(0, 0, R, -h, h, -h, h, 0, -1); kit.cell(0, 0, R, -h, h, -h, h, S, 1)
  const faces = [
    [[1, 0, 0], (u, out, y) => [h + out, y, u]], [[-1, 0, 0], (u, out, y) => [-h - out, y, -u]],
    [[0, 0, 1], (u, out, y) => [-u, y, h + out]], [[0, 0, -1], (u, out, y) => [u, y, -h - out]],
  ]
  faces.forEach(([d, map], i) => {
    // 옆면은 모두 평평하게 만들고, 돌기는 등록 단계에서 육각으로 붙인다(hexPegs)
    const c = [[-h, 0], [h, 0], [h, S], [-h, S]].map(([u, y]) => kit.P(...map(u, 0, y)))
    kit.quad(...c, d[0], 0, d[2])
  })
  const pegs = faces.filter((f, i) => keep.includes(i)).map(([d], i) => ({ id: 'p' + (i + 1), pos: [d[0] * h, h, d[2] * h], dir: d, r: R, len: OUT }))
  const holes = [{ id: 'h1', pos: [0, S, 0], dir: [0, 1, 0], r: R, len: S, through: true }, { id: 'h2', pos: [0, 0, 0], dir: [0, -1, 0], r: R, len: S, through: true }]
  const reach = (axis, sign) => pegs.some((p) => p.dir[axis] === sign) ? h + OUT : h
  const box = [reach(0, 1) + reach(0, -1), S, reach(2, 1) + reach(2, -1)]
  return { kit, color: '#5C7A8A', size: `${S}×${S}×${S}mm 정육면체, 옆 돌기 ${pegs.length}개(지름 10mm, 길이 ${OUT}mm), 위·아래 구멍(지름 10mm)`, box, holes, pegs }
}

// 직선레일: 사용자 STL(콜로지칼원본STL/직선레일.stl, 길이 100) 크기 그대로, 아래 벽의 반원 홈만 뺀다(사용자 2026-12-04 '홈이 많은건 적용하지 말고'). 폭 30(안쪽 26)·벽 2·높이 15,
// 바닥 판 두께 2(아래에서 5~7), 아래 벽은 양 끝보다 5 안쪽까지, 양 끝에서 5 되는 곳에 지름 3 관통 구멍과 받침 표시. 길이는 칸 수×20 — 양 끝 10 은 STL 그대로, 가운데만 같은 단면으로 늘인다
function straight(n) {
  const L = n * 20, M = wasm.Manifold, b = fs.readFileSync(new URL('./콜로지칼원본STL/직선레일.stl', import.meta.url)), cnt = b.readUInt32LE(80), raw = new Float32Array(cnt * 9)
  for (let i = 0; i < cnt * 9; i++) raw[i] = b.readFloatLE(84 + Math.floor(i / 9) * 50 + 12 + (i % 9) * 4)
  for (let a = 0; a < 3; a++) { let lo = Infinity, hi = -Infinity; for (let i = a; i < raw.length; i += 3) { lo = Math.min(lo, raw[i]); hi = Math.max(hi, raw[i]) } for (let i = a; i < raw.length; i += 3) raw[i] -= (lo + hi) / 2 }
  const box = (x0, x1, y0, y1, z0, z1) => M.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])   // STL 좌표: x 길이, y 폭, z 위
  const src = solidOf(raw).add(box(-45, 45, 13, 15, -7.5, -5)).add(box(-45, 45, -15, -13, -7.5, -5)), E = L / 2 - 10
  let body = box(-E, E, -13, 13, -2.5, -0.5).add(box(-E, E, 13, 15, -7.5, 7.5)).add(box(-E, E, -15, -13, -7.5, 7.5))
  for (const s of [-1, 1]) body = body.add(src.intersect(box(s > 0 ? 40 : -50, s > 0 ? 50 : -40, -15, 15, -7.5, 7.5)).translate([s * (L / 2 - 50), 0, 0]))
  const t = toTris(body.simplify(0.02))
  for (let i = 0; i < t.length; i += 3) { const y = t[i + 1], z = t[i + 2]; t[i + 1] = z + 7.5; t[i + 2] = -y }
  return { kit: { result: () => t }, raw: true, noCb: true, edgeAngle: 17, color: '#F3EBD3', size: `${L}×15×30mm, 안쪽 폭 26mm(벽 두께 2mm), 바닥 판 두께 2mm(위 홈 깊이 8·아래 홈 깊이 5), 양 끝에서 5mm 자리에 지름 3mm 구멍`, box: [L, 15, 30], holes: [], pegs: [] }
}

// 클립: 몸통 20×8×23, 아래 핀(지름 10, 길이 10), 위 양옆 귀(두께 4, 높이 2.4)와 그 위 덮개(두께 4, 안쪽으로 8) — 귀 사이(폭 15 = 레일 높이)에 직선레일 레일이 끼워진다
function clip() {
  const kit = makeKit(SEG), { quad, P } = kit, X = 10, y0 = 10, y1 = 18, y2 = 20.4, y3 = 24.4
  quad(P(-X, y0, -11.5), P(X, y0, -11.5), P(X, y0, 11.5), P(-X, y0, 11.5), 0, -1, 0)   // 아래 돌기는 등록 단계에서 육각으로 붙인다(hexPegs)
  // 옆에서 본 둘레(z, y)와 바깥 방향(z, y) — 밑면(핀 자리)은 위에서 만들었다
  const ring = [[11.5, y0, 1, 0], [11.5, y3, 0, 1], [3.5, y3, -1, 0], [3.5, y2, 0, -1], [7.5, y2, -1, 0], [7.5, y1, 0, 1], [-7.5, y1, 1, 0], [-7.5, y2, 0, -1], [-3.5, y2, 1, 0], [-3.5, y3, 0, 1], [-11.5, y3, -1, 0], [-11.5, y0, 0, 0]]
  for (let i = 0; i + 1 < ring.length; i++) { const [z, y, nz, ny] = ring[i], [z2, y2b] = ring[i + 1]; quad(P(-X, y, z), P(X, y, z), P(X, y2b, z2), P(-X, y2b, z2), 0, ny, nz) }
  for (const s of [-1, 1]) for (const [za, zb, a, b] of [[-11.5, 11.5, y0, y1], [-11.5, -7.5, y1, y2], [7.5, 11.5, y1, y2], [-11.5, -3.5, y2, y3], [3.5, 11.5, y2, y3]]) quad(P(s * X, a, za), P(s * X, a, zb), P(s * X, b, zb), P(s * X, b, za), s, 0, 0)
  const pegs = [{ id: 'p1', pos: [0, y0, 0], dir: [0, -1, 0], r: R, len: 10 }]
  return { kit, color: '#F2C200', size: '몸통 20×8×23mm, 아래 핀(지름 10mm, 길이 10mm), 위 레일 홈(높이 2.4mm, 폭 15mm)', box: [20, y3, 23], holes: [], pegs }
}

// 두 고리(가운데 각도 순서) 사이를 삼각형으로 잇는다. A·B = [[각도, 점], …]
function zip(kit, A, B, normal) {
  const sort = (L) => [...L].sort((p, q) => p[0] - q[0]), a = sort(A), b = sort(B)
  const at = (L, i) => L[i % L.length][0] + (i >= L.length ? 2 * Math.PI : 0)
  let i = 0, j = 0
  while (i < a.length || j < b.length) {
    const useA = j >= b.length || (i < a.length && at(a, i + 1) <= at(b, j + 1))
    const p = a[i % a.length][1], q = b[j % b.length][1], r = useA ? a[(i + 1) % a.length][1] : b[(j + 1) % b.length][1]
    kit.tri(p, q, r, ...normal([(p[0] + q[0] + r[0]) / 3, (p[1] + q[1] + r[1]) / 3, (p[2] + q[2] + r[2]) / 3]))
    if (useA) i++; else j++
  }
}

// 바구니: 윗지름 50·아랫지름 40·높이 30 컵(두께 3), 바닥 가운데 막힌 핀 홈(지름 10, 깊이 10)과 안쪽 돌기(지름 13), 양옆 핀(지름 10, 컵 밖으로 약 10)
function basket() {
  const N = 48, H = 30, T = 3, RB = 20, RT = 25, BR = 6.5, BTOP = 10.8, SD = 10, TIP = 32.5, kit = makeKit(SEG), { quad, P } = kit
  const Ro = (y) => RB + (RT - RB) * y / H, step = 2 * Math.PI / N
  const wall = (t, y) => P(Ro(y) * Math.cos(t), y, Ro(y) * Math.sin(t))
  const circle = (r, y, n) => Array.from({ length: n }, (_, k) => { const t = 2 * Math.PI * k / n; return [t, P(r * Math.cos(t), y, r * Math.sin(t))] })
  const radial = (sign) => (c) => { const l = Math.hypot(c[0], c[2]) || 1; return [sign * c[0] / l, 0, sign * c[2] / l] }
  const tube = (r0, y0, r1, y1, n, sign) => { const a = circle(r0, y0, n), b = circle(r1, y1, n); for (let k = 0; k < n; k++) { const j = (k + 1) % n, m = (k + 0.5) * 2 * Math.PI / n; quad(a[k][1], a[j][1], b[j][1], b[k][1], sign * Math.cos(m), 0, sign * Math.sin(m)) } }
  const PATCH = 3   // 옆 핀 자리 = 가운데 각도에서 양쪽 3칸(22.5도)
  for (let i = 0; i < N; i++) {
    const k = i + 0.5, near = Math.min(k, N - k, Math.abs(k - N / 2))
    if (near < PATCH) continue
    quad(wall(i * step, 0), wall((i + 1) * step, 0), wall((i + 1) * step, H), wall(i * step, H), Math.cos(k * step), 0, Math.sin(k * step))
  }
  for (const side of [1, -1]) {   // 핀 둘레 벽 + 핀
    const f = makeKit(SEG), onWall = (t, y) => [Ro(y) * Math.cos(t), y, Ro(y) * Math.sin(t)], U = 22.5
    const hole = Array.from({ length: SEG }, (_, k) => { const a = 2 * Math.PI * k / SEG, y = H / 2 + R * Math.cos(a), z = R * Math.sin(a), x = Math.sqrt(Ro(y) ** 2 - z * z); return { a, p: [x, y, z], t: Math.atan2(z, x), tip: [TIP, y, z] } })
    const edge = []
    for (let c = -PATCH; c <= PATCH; c++) for (const y of [0, H]) edge.push([c * step, y])
    for (const c of [-PATCH, PATCH]) for (const y of [H / 4, H / 2, 3 * H / 4]) edge.push([c * step, y])
    const ang = (t, y) => Math.atan2(y - H / 2, t * U)
    zip(f, hole.map((h) => [ang(h.t, h.p[1]), h.p]), edge.map(([t, y]) => [ang(t, y), onWall(t, y)]), radial(1))
    for (let k = 0; k < SEG; k++) { const u = hole[k], v = hole[(k + 1) % SEG], m = (k + 0.5) * 2 * Math.PI / SEG
      f.quad(u.p, v.p, v.tip, u.tip, 0, Math.cos(m), Math.sin(m)); f.tri([TIP, H / 2, 0], u.tip, v.tip, 1, 0, 0) }
    kit.append(f.result(), ([x, y, z]) => [side * x, y, side * z])
  }
  // 바깥 바닥(핀 홈 둘레) · 홈 · 안쪽 바닥 · 돌기 · 안벽 · 위 테두리
  zip(kit, circle(R, 0, SEG), circle(RB, 0, N), () => [0, -1, 0])
  kit.cyl(0, 0, R, 0, SD, -1); kit.annulus(0, 0, 0, R, SD, -1)
  const ri = Ro(T) - T
  zip(kit, circle(BR, T, SEG), circle(ri, T, N), () => [0, 1, 0])
  kit.cyl(0, 0, BR, T, BTOP, 1); kit.annulus(0, 0, 0, BR, BTOP, 1)
  tube(ri, T, RT - T, H, N, -1)
  const o = circle(RT, H, N), n = circle(RT - T, H, N)
  for (let k = 0; k < N; k++) { const j = (k + 1) % N; quad(o[k][1], o[j][1], n[j][1], n[k][1], 0, 1, 0) }
  const wx = Ro(H / 2)
  const pegs = [1, -1].map((s, i) => ({ id: 'p' + (i + 1), pos: [s * wx, H / 2, 0], dir: [s, 0, 0], r: R, len: TIP - wx }))
  const holes = [{ id: 'h1', pos: [0, 0, 0], dir: [0, -1, 0], r: R, len: SD, through: false }]
  return { kit, color: '#D9534F', edgeAngle: 17, size: `윗지름 ${RT * 2}·아랫지름 ${RB * 2}·높이 ${H}mm(두께 ${T}mm), 양옆 핀(지름 10mm), 바닥 핀 홈(깊이 ${SD}mm)`, box: [TIP * 2, H, RT * 2], holes, pegs }
}

// 구슬: 지름 16 공
function marble() {
  const r = 8, N = 24, M = 12, kit = makeKit(SEG)
  const pt = (i, j) => { const a = 2 * Math.PI * (i % N) / N, b = Math.PI * j / M - Math.PI / 2, c = j === 0 || j === M ? 0 : r * Math.cos(b); return [c * Math.cos(a), r + r * Math.sin(b), c * Math.sin(a)] }
  for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = 2 * Math.PI * (i + 0.5) / N, b = Math.PI * (j + 0.5) / M - Math.PI / 2; kit.quad(pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1), Math.cos(b) * Math.cos(a), Math.sin(b), Math.cos(b) * Math.sin(a)) }
  return { kit, color: '#4FB3E8', edgeAngle: 10, size: `지름 ${r * 2}mm`, box: [r * 2, r * 2, r * 2], holes: [], pegs: [] }
}

// 종이테이프: 70×4×20 납작한 띠
function tape() {
  const X = 35, H = 4, Z = 10, kit = makeKit(SEG), { quad, P } = kit
  for (const [y, n] of [[0, -1], [H, 1]]) quad(P(-X, y, -Z), P(X, y, -Z), P(X, y, Z), P(-X, y, Z), 0, n, 0)
  for (const s of [-1, 1]) { quad(P(s * X, 0, -Z), P(s * X, 0, Z), P(s * X, H, Z), P(s * X, H, -Z), s, 0, 0); quad(P(-X, 0, s * Z), P(X, 0, s * Z), P(X, H, s * Z), P(-X, H, s * Z), 0, 0, s) }
  return { kit, color: '#E4D9B8', size: `${X * 2}×${H}×${Z * 2}mm`, box: [X * 2, H, Z * 2], holes: [], pegs: [] }
}

// 경첩 날개(사용자 2026-12-02 '실제 부품으로 만들 수 있어야 해', '완전히 접혀야 해', '15도마다 걸리게'): 날개 2개(같은 모양, 하나를 180° 돌려 끼움) + 핀(길이 40) 1개로 된 진짜 경첩.
// 날개 = 판 위에 얹는 납작 판(50×10×40, 구멍 2×2 지름 10) + 마디 2개(지름 16, 폭 10 칸 4개 중 1·3번째). 두 날개의 마디가 엇갈려 맞물리고, 마디 구멍(지름 10.4)에 핀을 꽂아 축으로 쓴다.
// 접는 축은 날개 윗면 높이(바닥에서 10): 날개를 판 위에 올려 접으면 두 날개 윗면이 맞닿으면서 판 두 장이 평행하게 완전히 접힌다. 가까운 구멍은 축에서 15, 구멍 간격 20(타공판 두 장을 딱 붙이면 가장자리에서 구멍까지 15).
// 출력용 여유: 마디 사이 0.9mm 띄우고(톱니 높이 0.6 + 여유 0.3), 날개 판은 반대 날개 마디에서 0.6mm 떨어뜨린다. 마주 보는 마디 면에 15° 간격 톱니(높이 0.6)를 새겨 딸깍 걸린다(같은 모양 날개를 돌려 끼워도 톱니가 서로 맞물리도록 한 면은 위상이 반대).
function hingeLeaf() {
  const M = wasm.Manifold, T = 10, W = 40, KR = 8, AXY = T, G0 = 0.9, TA = 0.6, CL = 0.6, SHIFT = 21   // SHIFT = 모델 가운데 맞추기(x -50~8 → 가운데 -21)
  const slots = [[-20, -10 - G0 / 2], [G0 / 2, 10 - G0 / 2]]   // 이 날개의 마디 z 구간
  const parts = [M.cube([50 - (KR + CL), T, W], false).translate([-50, 0, -W / 2])]
  for (const [z0, z1] of slots) parts.push(M.cube([KR + CL + 0.5, T, z1 - z0], false).translate([-(KR + CL) - 0.5, 0, z0]), M.cylinder(z1 - z0, KR, KR, 48, false).rotate([0, 0, 3.75]).translate([0, AXY, z0]))
  // 톱니: 마주 보는 면(안쪽 면 3곳)마다 15°마다 높이 TA 삼각 톱니. 각도 θ = 축 둘레(+x 에서 시작), 꼭대기 3.75°+15k — 180° 돌린 짝은 꼭대기 11.25°+15k 가 되어 서로 맞물림
  const faces = [[-10 - G0 / 2, 1], [G0 / 2, -1], [10 - G0 / 2, 1]], R1 = 6.2, R2 = 7.8, pt = (r, th, z) => [r * Math.cos(th * Math.PI / 180), AXY + r * Math.sin(th * Math.PI / 180), z]
  for (const [zf, d] of faces) for (let k = 0; k < 24; k++) {
    const b0 = -3.75 + 15 * k, b1 = b0 + 15, c = b0 + 7.5, pts = []
    for (const r of [R1, R2]) pts.push(pt(r, b0, zf - d * 0.2), pt(r, b0, zf), pt(r, b1, zf - d * 0.2), pt(r, b1, zf), pt(r, c, zf - d * 0.2), pt(r, c, zf + d * TA))
    parts.push(M.hull(pts))
  }
  const down = (x, z) => M.cylinder(T + 2, R, R, SEG, true).rotate([90, 0, 0]).translate([x, T / 2, z])
  const at = [[-15, -10], [-15, 10], [-35, -10], [-35, 10]]
  let body = M.union(parts)
  for (const [x, z] of at) body = body.subtract(down(x, z))
  body = body.subtract(M.cylinder(W + 2, 5.2, 5.2, 32, true).translate([0, AXY, 0])).translate([SHIFT, 0, 0])   // 핀이 지나는 마디 구멍(지름 10.4)
  const holes = at.map(([x, z], i) => ({ id: 'h' + (i + 1), pos: [x + SHIFT, 0, z], dir: [0, -1, 0], r: R, len: T, through: true }))
  holes.push({ id: 'h5', pos: [SHIFT, AXY, -W / 2], dir: [0, 0, -1], r: 5.2, len: W, through: true })
  return { kit: { result: () => toTris(body) }, color: '#7C8699', edgeAngle: 17, size: `58×18×40mm, 날개 판 50×10×40(구멍 2×2 지름 10), 마디 2개(지름 16, 핀 구멍 10.4) — 같은 모양 2개를 마디가 엇갈리게 맞물려 핀(40)으로 잇는다. 마주 보는 면에 15° 톱니`, box: [58, AXY + KR, W], holes, pegs: [] }
}

// 나사·너트 = 큐보 볼트·너트 디자인(사용자 2026-12-04 '볼트너트 디자인을 큐보꺼 처럼', app/lib/cubo-bolt-mesh.js 같은 함수)을 콜로지칼 구멍(지름 10, 입구 홈 지름 12·깊이 2)에 맞춘 치수.
// 나사(N장용): 나사선 몸통(속 지름 6.2, 산 끝 지름 8, 피치 3, 오른나사, 끝 모따기 — 사용자 2026-12-04 '나사선 넣어') + 접시 머리(지름 11.8, 높이 3.6, 십자 홈). 머리 밑면이 위쪽 홈 바닥에 앉고(판 면 위로 1.6), 몸통 끝은 맨 아래 홈 바닥(몸통 길이 N×10-4).
// 너트: 아래 턱(지름 11.8·두께 2, 홈에 들어감) + 몸통(지름 9.8·길이 6, 구멍 안으로) + 안쪽 나사선(나사와 같은 피치 3·오른나사, 틈 0.15 — 속 지름 6.5, 홈 끝 8.3, 사용자 2026-12-04). 바닥 y=0.
const toTris = (body) => { const mesh = body.getMesh(), tris = new Float32Array(mesh.triVerts.length * 3); for (let i = 0; i < mesh.triVerts.length; i++) for (let k = 0; k < 3; k++) tris[i * 3 + k] = mesh.vertProperties[mesh.triVerts[i] * mesh.numProp + k]; return tris }
const COLO_BOLT = { shaftR: 4, tipChamfer: 0.8, head: { r: 5.9, edge: 1.6, topR: 4.6, h: 3.6 }, cross: { len: 3.8, w: 0.9, depth: 1.4 }, nut: { flangeR: 5.9, flangeH: 2, bodyR: 4.9, bodyH: 6, boreR: 3.2 } }
const CORE_R = 3.1, PITCH = 3
const solidOf = (tris) => { const mesh = new wasm.Mesh({ numProp: 3, vertProperties: new Float32Array(tris), triVerts: Uint32Array.from({ length: tris.length / 3 }, (_, i) => i) }); mesh.merge(); return new wasm.Manifold(mesh) }
const threadProfile = (core, crest) => wasm.CrossSection.circle(core, 24).add(wasm.CrossSection.circle(crest - core + 0.9, 12).translate([core - 0.9, 0]))   // 속 원 + 한쪽으로 튀어나온 산(z 축으로 비틀어 뽑으면 나사선)
const twist = (prof, len) => prof.extrude(len, Math.ceil(len / PITCH * 24), len / PITCH * 360, [1, 1])
function screw(n) {
  const M = wasm.Manifold, S = n * 10 - 4, { shaftR: r, tipChamfer: c, head } = COLO_BOLT
  const base = boltTriangles(S - 1, 24, { ...COLO_BOLT, shaftR: 1.5 })   // 큐보 볼트 머리 + 나사선 속에 숨는 가는 심(겹친 면이 생기지 않게)
  const tip = M.union([M.cylinder(c, CORE_R - 0.2, r, 48, false), M.cylinder(S + 0.05 - c, r, r, 24, false).translate([0, 0, c])])
  const thread = twist(threadProfile(CORE_R, r), S + 0.05).intersect(tip).rotate([-90, 0, 0])
  const t = toTris(M.union([solidOf(base).translate([0, S, 0]), thread]).simplify(0.02))   // 몸통 끝이 y=0
  const pegs = [{ id: 'p1', pos: [0, S + 2, 0], dir: [0, -1, 0], r, len: S + 2 }]   // 돌기 뿌리 = 판 윗면(머리 밑면보다 홈 깊이 2 위) — 구멍 입구에 끼우면 머리가 홈에 앉는다
  return { kit: { result: () => t }, raw: true, color: '#B0B5BD', edgeAngle: 17, size: `판 ${n}장용, 나사선 몸통 지름 8(속 6.2, 피치 3, 오른나사)·길이 ${S}(머리 밑에서 끝까지), 접시 머리 지름 12·높이 3.6, 십자 홈(큐보 볼트 머리)`, box: [head.r * 2, S + head.h, head.r * 2], holes: [], pegs }
}
function nut() {
  const { flangeR, flangeH, bodyR, bodyH } = COLO_BOLT.nut, H = flangeH + bodyH, GAP = 0.15, boreR = CORE_R + GAP, z0 = 2 - 2 * PITCH
  const base = nutTriangles(24, { nut: { ...COLO_BOLT.nut, boreR: 2 } })   // 큐보 너트 윤곽(구멍은 아래에서 나사선 모양으로 다시 판다)
  const hole = twist(threadProfile(boreR, COLO_BOLT.shaftR + GAP), H - z0 + 2).translate([0, 0, z0]).rotate([-90, 0, 0])   // 끼웠을 때 나사 끝이 너트 y=2 → 그 높이에서 나사선 위상이 같다
  const t = toTris(solidOf(base).subtract(hole).simplify(0.02))
  const holes = [{ id: 'h1', pos: [0, 0, 0], dir: [0, -1, 0], r: boreR, len: H, through: true }]
  return { kit: { result: () => t }, raw: true, noCb: true, color: '#B0B5BD', edgeAngle: 17, size: '아래 턱 지름 12·두께 2 + 몸통 지름 9.8·길이 6, 안쪽 나사선(속 지름 6.5, 홈 끝 8.3, 피치 3, 오른나사)', box: [flangeR * 2, H, flangeR * 2], holes, pegs: [] }
}

// 1열·2열 브라켓(사용자 2026-12-02): 큐보 ㄴ자 브라켓을 콜로지칼 규격으로 — 큐보 치수를 2배(두께 5→10, 폭 10→20, 구멍 간격 10→20, 구멍 지름 10). 폭 방향 구멍 열 수 = cols.
// 옆에서 보면 ㄴ자: 바닥 팔(길이 60, 구멍은 모서리에서 30·50) + 세로 팔(높이 tall, 구멍은 모서리에서 hy). 가로(폭) = 20 × cols. 바닥 y=0, z 는 가운데.
// 2열브라켓 긴 판의 "LONG" 글씨(큐보 2열브라켓 STL 에 양쪽 면 깊이 1mm 로 새겨져 있다 — 2배: 높이 10·깊이 2). 글자는 막대 도형(획 두께 2)으로 만든다. (u,v): u 오른쪽, v 위쪽.
function longText() {
  const S = 2, H = 10, W = 7
  const rect = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
  const G = {
    L: [rect(0, 0, S, H), rect(0, 0, W, S)],
    O: [rect(0, 0, S, H), rect(W - S, 0, W, H), rect(0, H - S, W, H), rect(0, 0, W, S)],
    N: [rect(0, 0, S, H), rect(W - S, 0, W, H), [[0, H], [S + 0.8, H], [W, 0], [W - S - 0.8, 0]]],
    G: [rect(0, 0, S, H), rect(0, H - S, W, H), rect(0, 0, W, S), rect(W - S, 0, W, H / 2), rect(W / 2, H / 2 - S, W, H / 2)]
  }
  const polys = [], gap = 2, total = 4 * W + 3 * gap
  'LONG'.split('').forEach((ch, i) => { const u0 = -total / 2 + i * (W + gap); G[ch].forEach((pl) => polys.push(pl.map(([u, v]) => [u0 + u, -10 - v]))) })   // 위쪽(v 큰 쪽)이 세로 팔 쪽(-z)
  return new wasm.CrossSection(polys, 'Positive')
}
function bracketL(cols, tall, hy) {
  const M = wasm.Manifold, T = 10, LB = 60, Wd = 20 * cols
  let body = M.union([M.cube([Wd, T, LB], false).translate([-Wd / 2, 0, -LB / 2]), M.cube([Wd, tall, T], false).translate([-Wd / 2, 0, -LB / 2])])
  const xs = cols === 1 ? [0] : [-10, 10], zs = [0, 20]
  const holes = []
  for (const x of xs) for (const z of zs) {
    body = body.subtract(M.cylinder(T + 2, R, R, SEG, true).rotate([90, 0, 0]).translate([x, T / 2, z]))
    holes.push({ id: 'h' + (holes.length + 1), pos: [x, 0, z], dir: [0, -1, 0], r: R, len: T, through: true })
  }
  for (const x of xs) for (const y of hy) {
    body = body.subtract(M.cylinder(T + 2, R, R, SEG, true).translate([x, y, -LB / 2 + T / 2]))
    holes.push({ id: 'h' + (holes.length + 1), pos: [x, y, -LB / 2], dir: [0, 0, -1], r: R, len: T, through: true })
  }
  if (cols === 2) {   // 긴 판 양쪽 면에 LONG 새기기(깊이 2). 위쪽 면은 바로, 아래쪽 면은 좌우를 뒤집어 아래에서 봐도 읽힌다
    const D = 2, cut = longText().extrude(D).rotate([90, 0, 0])   // 글씨 모양이 y -D..0, z 는 도형의 v 자리
    body = body.subtract(cut.translate([0, T, 0])).subtract(cut.translate([0, D, 0]).mirror([1, 0, 0]))
  }
  const mesh = body.getMesh(), tris = new Float32Array(mesh.triVerts.length * 3)
  for (let i = 0; i < mesh.triVerts.length; i++) for (let k = 0; k < 3; k++) tris[i * 3 + k] = mesh.vertProperties[mesh.triVerts[i] * mesh.numProp + k]
  return { kit: { result: () => tris }, color: '#7C8699', edgeAngle: 17, size: `${Wd}×${tall}×${LB}mm ㄴ자, 두께 10mm, 구멍 지름 10mm·간격 20mm, 구멍 ${holes.length}개`, box: [Wd, tall, LB], holes, pegs: [] }
}

// 사용자가 준 콜로지칼 원본 STL(Z 위, 사용자 2026-12-04 번호별 이름 지정, '홀과 돌기는 규격사이즈로') → 부품 좌표(y 위, 바닥 y=0, x·z 가운데). 원본은 scripts/콜로지칼원본STL/.
// 연결점·구멍 좌표는 원본 상자 가운데 기준(X, Y, Z)으로 적는다. fill = 지름 10 보다 큰 구멍을 메워 10 으로, sink = 구멍 끝 지름 12·깊이 2 홈(길이 10 이상인 구멍만). 돌기는 원본이 지름 10 이하라 그대로.
function fromStl(file, { scale = 1, simp = 0.01, fill = [], bore = [], hexBore = [], sink = [], pegs = [], holes = [], color = '#7C8699', note }) {
  const M = wasm.Manifold, b = fs.readFileSync(new URL('./콜로지칼원본STL/' + file + '.stl', import.meta.url)), n = b.readUInt32LE(80), raw = new Float32Array(n * 9)
  for (let i = 0; i < n * 9; i++) raw[i] = b.readFloatLE(84 + Math.floor(i / 9) * 50 + 12 + (i % 9) * 4)
  const mn = [0, 1, 2].map(() => Infinity), mx = [0, 1, 2].map(() => -Infinity)
  for (let i = 0; i < raw.length; i++) { mn[i % 3] = Math.min(mn[i % 3], raw[i]); mx[i % 3] = Math.max(mx[i % 3], raw[i]) }
  for (let i = 0; i < raw.length; i++) raw[i] = (raw[i] - (mn[i % 3] + mx[i % 3]) / 2) * scale
  if (note.solid) for (let i = 0; i < raw.length; i++) raw[i] = Math.round(raw[i] * 50) / 50   // 머리카락 틈(0.001) 때문에 생기는 면 겹침을 없앤다
  if (note.stretch) { for (let i = 2; i < raw.length; i += 3) raw[i] += (raw[i] > 0 ? note.stretch : 0) - note.stretch / 2; mx[2] += note.stretch / scale }   // 가운데(막대 단면이 일정한 곳)에서 길이를 늘린다
  let body = solidOf(raw)
  if (note.solid) body = body.decompose().filter((x) => x.volume() > 0.5).reduce((u, x) => u ? u.add(x) : x, null)   // 부피 없는 찌꺼기 조각은 버린다
  const cyl = (axis, c, r0, r1, a, z) => { let m = M.cylinder(z - a, r1, r1, SEG, false); if (r0) m = m.subtract(M.cylinder(z - a + 2, r0, r0, SEG, false).translate([0, 0, -1])); m = m.translate([0, 0, a]); return axis === 2 ? m.translate([c[0], c[1], 0]) : m.rotate([0, 90, 0]).translate([0, c[0], c[1]]) }
  for (const f of fill) body = body.add(cyl(f.axis, f.c, f.r0 ?? 5, f.r, f.from, f.to))
  for (const k of bore) body = body.subtract(cyl(k.axis, k.c, 0, 5, k.from - 0.1, k.to + 0.1))
  for (const k of hexBore) body = body.subtract(wasm.CrossSection.circle(5.1, 6).rotate(90).extrude(k.to - k.from + 0.2).translate([k.c[0], k.c[1], k.from - 0.1]))
  for (const k of sink) body = body.subtract(cyl(k.axis, k.c, 0, 6, k.at - (k.into < 0 ? 2 : 0.1), k.at + (k.into < 0 ? 0.1 : 2)))
  for (const [lo, hi] of note.cut || []) body = body.subtract(M.cube([hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]]).translate(lo))
  if (note.long) {   // 롱플레이트 = 길이 51 틀 한 몸 + 가운데를 가로지르는 1자 돌기(하이플레이트 돌기를 90° 돌린 것). 길이 방향(세로) 돌기·이음선 없음(사용자 2026-12-04 '세로 돌기 삭제, 가로 돌기 남기고')
    const box = (x0, x1, y0, y1, z0, z1) => M.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0]), bump = (x, y) => M.cylinder(5, 1, 1, SEG).translate([x, y, -5])
    let tray = box(-12.5, 12.5, -25, 25, -5, 0)
    for (const x of [-12, 12]) for (const y of [-22.5, -11.25, 0, 11.25, 22.5]) tray = tray.add(bump(x, y))
    for (const x of [-10, 0, 10]) for (const y of [-24.5, 24.5]) tray = tray.add(bump(x, y))
    body = tray.subtract(box(-11.5, 11.5, -24, 24, -3, 1)).add(body.intersect(box(-1, 1, -14, 14, -3.2, 5.1)).rotate([0, 0, 90]))
  }
  const t = toTris(body.simplify(simp)), H = (mx[2] - mn[2]) * scale
  for (let i = 0; i < t.length; i += 3) { const y = t[i + 1], z = t[i + 2]; t[i + 1] = z + H / 2; t[i + 2] = -y }
  const P = ([x, y, z]) => [x, z + H / 2, -y], V = ([x, y, z]) => [x, z, -y]
  const conv = (list, pre) => list.map((q, i) => ({ ...q, id: pre + (i + 1), pos: P(q.pos), dir: V(q.dir) }))
  const ext = [0, 1, 2].map((a) => { let lo = Infinity, hi = -Infinity; for (let i = a; i < t.length; i += 3) { lo = Math.min(lo, t[i]); hi = Math.max(hi, t[i]) } return +(hi - lo).toFixed(1) })
  return { kit: { result: () => t }, raw: true, noCb: true, color, edgeAngle: 17, size: note.size, box: ext, holes: conv(holes, 'h'), pegs: conv(pegs, 'p') }
}
const hole = (pos, dir, len, through = true) => ({ pos, dir, r: R, len, through }), peg = (pos, dir, len, r = R) => ({ pos, dir, r, len })
// 큐보 큰기어·작은기어를 2배(콜로지칼 = 큐보 2배, 사용자 2026-12-04 '비율에 맞춰서'). 원본 = 큐보 DB 부품의 3D 파일. 맞물림 중심 거리 30 → 60(구멍 3칸).
// 가운데는 육각 축 구멍(꼭짓점 지름 10.2 — 육각 돌기와 맞아 같이 돈다, 사용자 2026-12-04). 큰기어 둘레 구멍 4개는 규격(지름 10). 구멍 양 끝 지름 12·깊이 2 홈.
const SIDE = [[-20, 0], [0, 20], [0, -20], [20, 0]]   // 원본 X, Y
function gear(file, half, side, note) {
  const all = [[0, 0], ...side], mid = hole([0, 0, -half], [0, 0, -1], half * 2), h = side.map((c) => hole([...c, -half], [0, 0, -1], half * 2))
  return fromStl(file, { scale: 2, fill: all.map((c, i) => ({ axis: 2, c, r0: i ? 5 : 0, r: 8.6, from: -half, to: half })), bore: side.map((c) => ({ axis: 2, c, from: -half, to: half })), hexBore: [{ c: [0, 0], from: -half, to: half }],
    sink: side.flatMap((c) => [{ axis: 2, c, at: half, into: -1 }, { axis: 2, c, at: -half, into: 1 }]), holes: [...h.slice(0, 2), mid, ...h.slice(2)], color: '#fcc419', note })
}
const bigGear = () => gear('큰기어_큐보', 9, SIDE, { size: '지름 92mm, 두께 18mm(큐보 큰기어 2배), 가운데 육각 축 구멍(면 사이 8.8) + 둘레 구멍 4개 지름 10(가운데에서 20), 둘레 구멍 양 끝 지름 12·깊이 2 홈' })
const smallGear = () => gear('작은기어_큐보', 8, [], { size: '지름 35.2mm, 두께 16mm, 톱니 12개(큐보 작은기어 2배), 가운데 육각 축 구멍(면 사이 8.8)' })
// 큐보 작은바퀴·데코바퀴를 2배(사용자 2026-12-04 '큰기어처럼 가져와서'): 가운데는 기어와 같은 육각 축 구멍. 작은바퀴 둘레 구멍 4개는 규격(지름 10, 양 끝 지름 12·깊이 2 홈)
const smallWheel = () => {
  const mid = hole([0, 0, -16], [0, 0, -1], 32), h = SIDE.map((c) => hole([...c, -16], [0, 0, -1], 18))
  const m = fromStl('작은바퀴_큐보', { scale: 2, fill: [{ axis: 2, c: [0, 0], r0: 0, r: 8.6, from: -16, to: 16 }, ...SIDE.map((c) => ({ axis: 2, c, r0: 5, r: 8.6, from: -16, to: 2 }))],
    bore: SIDE.map((c) => ({ axis: 2, c, from: -16, to: 2 })), hexBore: [{ c: [0, 0], from: -16, to: 16 }], sink: SIDE.flatMap((c) => [{ axis: 2, c, at: 2, into: -1 }, { axis: 2, c, at: -16, into: 1 }]),
    holes: [...h.slice(0, 2), mid, ...h.slice(2)], color: '#666666', note: { size: '지름 100mm, 두께 32mm(큐보 작은바퀴 2배), 가운데 육각 축 구멍(면 사이 8.8) + 둘레 구멍 4개 지름 10(가운데에서 20), 빨간 타이어 테' } })
  m.edgeAngle = 0   // 큐보 작은바퀴처럼 기본(1도) 선 — 둘레 면 선이 보이게
  m.paints = [paintStl('작은바퀴_큐보_바깥면', 2, '#cccccc', -0.05), paintStl('작은바퀴_타이어_큐보', 2, '#d62828', -0.04)]   // 큐보 작은바퀴 색칠 두 겹 그대로
  return m
}
const decoWheel = () => fromStl('데코바퀴_큐보', { scale: 2, simp: 0.25, fill: [{ axis: 2, c: [0, 0], r0: 0, r: 6.8, from: -16, to: 14.4 }], hexBore: [{ c: [0, 0], from: -16, to: 16 }],
  holes: [hole([0, 0, -16], [0, 0, -1], 30.4)], color: '#666666', note: { solid: true, cut: [[[22.98, 23.46, 15.08], [23.18, 23.66, 15.9]]], size: '지름 96mm, 두께 32mm(큐보 데코바퀴 2배), 가운데 육각 축 구멍(면 사이 8.8)' } })
// 색칠 겹(큐보 부품의 paint 도형): 모양은 그대로 키우고 색만 얹는다
function paintStl(file, scale, color, dy, mid) {
  const b = fs.readFileSync(new URL('./콜로지칼원본STL/' + file + '.stl', import.meta.url)), n = b.readUInt32LE(80), v = new Float32Array(n * 9)
  for (let i = 0; i < n * 9; i++) v[i] = b.readFloatLE(84 + Math.floor(i / 9) * 50 + 12 + (i % 9) * 4)
  for (let a = 0; a < 3; a++) { let lo = Infinity, hi = -Infinity; for (let i = a; i < v.length; i += 3) { lo = Math.min(lo, v[i]); hi = Math.max(hi, v[i]) } for (let i = a; i < v.length; i += 3) v[i] = (v[i] - (lo + hi) / 2) * (Array.isArray(scale) ? scale[a] : scale) }
  let H = mid || 0; if (!mid) for (let i = 2; i < v.length; i += 3) H = Math.max(H, v[i])   // mid = 몸통 반높이(몸통보다 좁은 겹)
  for (let i = 0; i < v.length; i += 3) { const y = v[i + 1], z = v[i + 2]; v[i + 1] = z + H; v[i + 2] = -y }
  return { file, color, dy, tris: v }
}
const STL_PARTS = [
  ['작은바퀴', smallWheel], ['데코바퀴', () => ({ ...decoWheel(), edgeAngle: 0 })],   // edgeAngle 0 = 큐보처럼 기본(1도) 선
  ['핀', () => fromStl('핀_새것', { pegs: [peg([0, 0, -25], [0, 0, 1], 54)], color: '#D9534F', note: { size: '지름 20mm 머리(두께 4) + 육각 막대(꼭짓점 지름 10)·길이 54, 막대의 긴 홈(폭 2, 길이 50)은 하이·롱플레이트 가운데 1자 돌기 자리' } })],
  ['긴육각핀', () => fromStl('핀_새것', { pegs: [peg([0, 0, -30], [0, 0, 1], 64)], color: '#D9534F', note: { stretch: 10, size: '지름 20mm 머리(두께 4) + 육각 막대(꼭짓점 지름 10)·길이 64(걸이 폭 54 + 타공판 10 — 도르래 걸이 벽 결합용), 막대의 긴 홈(폭 2, 길이 60)' } })],
  ['큰기어', bigGear],
  ['작은기어', smallGear],
  ['회전핀', () => fromStl('회전핀', { pegs: [peg([19.75, 0, 0], [-1, 0, 0], 59.5)], holes: [{ ...hole([29.75, 0, -1.5], [0, 0, -1], 5), r: 5.5 }], color: '#D9534F', note: { size: '79.5×9×20mm, 막대 돌기(지름 10) + 고리 구멍(지름 11, 돌기보다 커서 잘 돌아감)' } })],
  ['디스크', () => fromStl('디스크', { holes: [hole([0, 0, -2.5], [0, 0, -1], 2)], note: { size: '지름 35mm, 두께 5mm, 가운데 구멍 지름 10(돌기를 끼우면 빡빡함)' } })],
  ['링', () => fromStl('링', { holes: [{ ...hole([0, 0, -2.5], [0, 0, -1], 5), r: 5.5 }, hole([0, -16, 0], [0, -1, 0], 2), hole([0, 16, 0], [0, 1, 0], 2)], note: { size: '지름 32mm, 높이 20mm 둥근 통, 가운데 구멍 지름 11(돌기보다 커서 잘 돌아감)' } })],
  ['하이플레이트', () => fromStl('하이플레이트', { note: { size: '26×10×26mm 얕은 네모 틀, 가운데 칸막이' } })],
  ['롱플레이트', () => fromStl('하이플레이트', { note: { long: true,
    size: '26×10×51mm, 길이 51 틀, 가운데를 가로지르는 1자 돌기(길이 26)' } })],
  ['사이클조인트', () => fromStl('사이클조인트', { simp: 0.03, fill: [{ axis: 2, c: [0.5, 0], r: 7.2, from: -13, to: 13 }], sink: [{ axis: 2, c: [0.5, 0], at: 13, into: -1 }, { axis: 2, c: [0.5, 0], at: -13, into: 1 }], pegs: [peg([13.5, 0, 0], [1, 0, 0], 11), peg([-12.5, 0, 0], [-1, 0, 0], 12)], holes: [hole([0.5, 0, -13], [0, 0, -1], 26)], note: { size: '49×26×26mm 정육면체 + 마주 보는 돌기 2개(지름 10), 가운데 구멍 지름 10(양 끝 지름 12·깊이 2 홈)' } })],
  ['해머', () => fromStl('해머', { sink: [{ axis: 0, c: [0, 0], at: 10, into: -1 }, { axis: 0, c: [0, 0], at: -10, into: 1 }], holes: [hole([-10, 0, 0], [-1, 0, 0], 20)], note: { size: '20×50×20mm, 옆 구멍 지름 10(양 끝 지름 12·깊이 2 홈)' } })],
  ['미니핀', () => fromStl('미니핀', { sink: [{ axis: 2, c: [0, 0], at: -16, into: 1 }], pegs: [peg([0, 0, 0], [0, 0, 1], 16, 4.8)], holes: [hole([0, 0, -16], [0, 0, -1], 10.4, false)], color: '#D9534F', note: { size: '지름 20mm, 높이 32mm, 위 돌기 + 아래 구멍 지름 10(입구 지름 12·깊이 2 홈)' } })],
]

// 육각 돌기(사용자 2026-12-04 '모든 돌기를 수정'): 꼭짓점 지름 10(둥근 구멍 지름 10 에도 들어간다), 면 사이 8.66. 끝 모따기 + 열십자 틈(폭 1.2, 길이의 2/3·최대 12) — 화면용(출력용 아님).
// 원본 STL 돌기가 이미 육각인 것(사이클조인트·미니핀·핀)은 꼭짓점 지름 10 으로 깎기만 하고 원래 틈·홈을 그대로 둔다(원래 핀의 긴 홈 = 하이·롱플레이트 가운데 1자 돌기 자리).
const HEX_R = 5, HEX_MAKE = ['기둥(12칸)', '기둥(6칸)', '+연결대', 'ㄱ자연결대', 'I자연결대', '클립', '바구니'], HEX_TRIM = ['사이클조인트', '미니핀', '핀', '긴육각핀', '회전핀']
const hexPrism = (len, turn = 0) => wasm.CrossSection.circle(HEX_R, 6).rotate(turn).extrude(len)
const tipCut = (m, z, up, d) => {   // z 에 있는 끝(up=1 이면 +z 끝)에 모따기와 열십자 틈
  const M = wasm.Manifold, cone = up > 0 ? M.cylinder(0.8, HEX_R, HEX_R - 0.6, SEG).translate([0, 0, z - 0.8]) : M.cylinder(0.8, HEX_R - 0.6, HEX_R, SEG).translate([0, 0, z])
  const ring = M.cylinder(0.8, HEX_R + 1, HEX_R + 1, SEG).translate([0, 0, up > 0 ? z - 0.8 : z]).subtract(cone), lo = up > 0 ? z - d : z - 0.1
  return m.subtract(ring).subtract(M.cube([12, 1.2, d + 0.1]).translate([-6, -0.6, lo])).subtract(M.cube([1.2, 12, d + 0.1]).translate([-0.6, -6, lo]))
}
const along = (m, dir, pos) => { const a = [0, 1, 2].find((i) => Math.abs(dir[i]) > 0.5), s = Math.sign(dir[a]); return m.rotate(a === 0 ? [0, 90 * s, 0] : a === 1 ? [-90 * s, 0, 0] : s > 0 ? [0, 0, 0] : [180, 0, 0]).translate(pos) }
function hexPegs(name, tris, pegs) {
  const M = wasm.Manifold
  let body = solidOf(tris)
  if (name === 'I자핀') {   // I자핀은 전체가 돌기: 육각 막대 + 양 끝 틈
    body = along(tipCut(tipCut(hexPrism(40), 40, 1, 7), 0, -1, 7), [0, 1, 0], [0, 0, 0])
  } else if (HEX_MAKE.includes(name)) {
    for (const q of pegs) {
      const start = q.pos.map((v, i) => v - q.dir[i])
      body = body.subtract(along(M.cylinder(q.len + 1, HEX_R + 0.3, HEX_R + 0.3, SEG), q.dir, q.pos))
      body = body.add(along(tipCut(hexPrism(q.len + 1), q.len + 1, 1, Math.min(q.len * 2 / 3, 12)), q.dir, start))
    }
  } else for (const q of pegs) {
    const turn = Math.abs(q.dir[1]) > 0.5 ? 90 : 0   // 원본 육각의 꼭짓점 방향(부품 z)에 맞춘다
    body = body.subtract(along(M.cylinder(q.len + 0.5, HEX_R + 0.4, HEX_R + 0.4, SEG).subtract(hexPrism(q.len + 0.5, turn)), q.dir, q.pos))
  }
  return toTris(body.simplify(0.02))
}
// 홈 판 레일: 직선레일(6칸) 안(폭 26)에 끼워 쓰는 판 26×120×4, 홈 깊이 2. cuts = [x(0~120), 한쪽 홈 가장자리, 반대쪽 홈 가장자리] 를 차례로 이어 만든다
function grooveRail(cuts, size) {
  const sec = ([x, u, l]) => [[-13, 0], [13, 0], [13, 4], [u, 4], [u, 2], [l, 2], [l, 4], [-13, 4]].map(([y, z]) => [x - 60, z, -y])
  const S = cuts.map(sec), t = [], tri = (a, b, c) => t.push(...a, ...b, ...c), E = S[S.length - 1]
  for (let k = 0; k + 1 < S.length; k++) for (let i = 0; i < 8; i++) { const j = (i + 1) % 8, a = S[k], b = S[k + 1]; tri(a[i], a[j], b[j]); tri(a[i], b[j], b[i]) }
  for (const [i, j, k] of [[1, 2, 3], [1, 3, 4], [0, 1, 4], [0, 4, 5], [0, 5, 6], [0, 6, 7]]) { tri(E[i], E[j], E[k]); tri(S[0][k], S[0][j], S[0][i]) }
  const tris = new Float32Array(t)
  return { kit: { result: () => tris }, raw: true, noCb: true, color: '#F3EBD3', edgeAngle: 17, size, box: [120, 4, 26], holes: [], pegs: [] }
}
// 깔때기레일(사용자 2026-12-04): 입구(x=−60) 홈 폭 22 → 40mm 에서 폭 8 → 끝까지 곧게
const funnelRail = () => grooveRail([[0, 11, -11], [40, 4, -4], [120, 4, -4]], '120×4×26mm(직선레일 안에 끼워 씀), 깔때기 홈 깊이 2mm — 입구 폭 22mm 가 40mm 구간에서 폭 8mm 로 좁아진 뒤 끝까지 곧게')
// 지그재그레일(사용자 2026-12-04): 곧은 홈(폭 22) 양쪽에 작은 삼각형(밑변 10, 튀어나옴 5)이 번갈아 — 한쪽 x=20·60·100, 반대쪽 x=40·80
function zigzagRail() {
  const A = [20, 60, 100], B = [40, 80], bump = (x, T) => Math.max(0, ...T.map((c) => 5 - Math.abs(x - c)))
  const xs = [...new Set([0, 120, ...[...A, ...B].flatMap((c) => [c - 5, c, c + 5])])].sort((a, b) => a - b)
  return grooveRail(xs.map((x) => [x, 11 - bump(x, A), -11 + bump(x, B)]), '120×4×26mm(직선레일 안에 끼워 씀), 곧은 홈 폭 22mm·깊이 2mm, 양쪽에 번갈아 삼각형 5개(밑변 10mm, 튀어나옴 5mm)')
}

// 크랭크 손잡이(사용자 2026-12-04): 기어 위로 나온 I자핀에 씌워 돌린다. 팔 = 구멍 중심↔기둥 중심 40, 폭 20, 두께 10. 구멍 = 기어와 같은 육각(꼭짓점 지름 10.2, 관통). 잡는 기둥 지름 10, 높이 20
function crank() {
  const M = wasm.Manifold, C = wasm.CrossSection, ARM = 40, T = 10, end = (x) => C.circle(10, SEG).translate([x, 0])
  const arm = end(-ARM / 2).add(end(ARM / 2)).add(C.square([ARM, 20]).translate([-ARM / 2, -10])).subtract(C.circle(5.1, 6).rotate(90).translate([-ARM / 2, 0])).extrude(T)
  const body = arm.add(M.cylinder(20, R, R, SEG).translate([ARM / 2, 0, T])).rotate([-90, 0, 0])
  const holes = [{ id: 'h1', pos: [-ARM / 2, 0, 0], dir: [0, -1, 0], r: R, len: T, through: true }]
  return { kit: { result: () => toTris(body) }, raw: true, noCb: true, edgeAngle: 17, color: '#F08C00', size: '60×30×20mm, 팔(구멍 중심↔기둥 중심 40mm, 폭 20, 두께 10), 육각 관통 구멍(꼭짓점 지름 10.2), 잡는 기둥 지름 10·높이 20', box: [ARM + 20, T + 20, 20], holes, pegs: [] }
}
// 도르래(사용자 2026-12-04 '절반으로 암,수를 만들어서 결합'): 지름 60, 반쪽 두께 10 × 2 = 20(구멍 간격, 사용자 '20mm로'), 둘레에 줄 거는 V홈(깊이 7, 바닥 폭 4), 가운데 구멍 지름 11(돌기보다 커서 잘 돎)
// 맞닿는 면(y=10)에서 나사처럼 돌려 끼운다(사용자 2026-12-04): 수 = 축 구멍 둘레 수나사(속 지름 16·끝 18.4·높이 7.4), 암 = 암나사(여유 0.2·깊이 7.7). 피치 3. 두 반쪽은 바깥면을 바닥에 두고 출력한다
// 암나사는 조립 자세(암을 x 로 180° 뒤집어 위에 얹음)에서 수나사와 같은 나선으로 판 뒤 되돌려 놓는다 → 끝까지 돌리면 위상이 맞는다
function pulleyHalf(male) {
  const M = wasm.Manifold
  let body = wasm.CrossSection.ofPolygons([[[5.5, 0], [30, 0], [30, 3], [23, 8], [23, 10], [5.5, 10]]]).revolve(32).rotate([-90, 0, 0])
  const th = (gap, h) => twist(threadProfile(8 + gap, 9.2 + gap), h).rotate([-90, 0, 0]).translate([0, 9.9, 0])
  const bore = M.cylinder(24, 5.5, 5.5, 32).rotate([-90, 0, 0]).translate([0, -1, 0])
  body = male ? body.add(th(0, 7.5).subtract(bore)) : body.subtract(th(0.2, 7.8).translate([0, -20, 0]).rotate([180, 0, 0]))
  const holes = [{ id: 'h1', pos: [0, 0, 0], dir: [0, -1, 0], r: 5.5, len: 10, through: true }, ...(male ? [] : [{ id: 'h2', pos: [0, 10, 0], dir: [0, 1, 0], r: 9.4, len: 7.7, through: false }])]
  const pegs = male ? [{ id: 'p1', pos: [0, 10, 0], dir: [0, 1, 0], r: 9.2, len: 7.4 }] : []
  return { kit: { result: () => toTris(body.simplify(0.02)) }, raw: true, noCb: true, edgeAngle: 17, color: '#F2C200', size: '지름 60mm, 두께 ' + (male ? '10mm(+수나사 7.4)' : '10mm') + ', 반쪽 2개를 돌려 끼워 도르래 1개(두께 20), ' + (male ? '수: 수나사(지름 18.4·높이 7.4·피치 3)' : '암: 암나사(지름 18.8·깊이 7.7·피치 3)') + ', 가운데 구멍 지름 11', box: [60, male ? 17.4 : 10, 60], holes, pegs }
}
// 움직도르래 걸이(사용자 2026-12-04 '분리 안 해도 된다' → 한 개): ㄷ자 틀(사용자: 날개가 윗판 양 끝 — ㅠ 모양 아님), 전체 폭 54. 윗(바닥)판 두께 20, 날개 두께 10·사이 34·폭 20.
// 윗판 구멍: 아래(바깥)에서 3개(가운데 관통, 양옆 20 은 날개에 걸려 깊이 20) + 정면 3개(간격 20, 관통) — 서로 만난다. 날개 구멍은 축 아래 20·40(벽 결합, 양쪽 홈 2). 축 구멍 바깥 홈 깊이 4 → 축은 나사(50)+너트
function pulleyYoke() {
  const M = wasm.Manifold, C = wasm.CrossSection, AY = 63   // 아래 좌표는 윗판 바깥면 y=-10 기준, 마지막에 +10
  const side = C.square([20, AY + 10]).translate([-10, -10]).add(C.circle(10, SEG).translate([0, AY])).extrude(54).translate([0, 0, -27])
  const up = (r, h, y, z = 0) => M.cylinder(h, r, r, SEG).rotate([-90, 0, 0]).translate([0, y, z]), az = (r, z, h, y = AY) => M.cylinder(h, r, r, SEG).translate([0, y, z]), ax = (r, x, h, z) => M.cylinder(h, r, r, SEG).rotate([0, 90, 0]).translate([x, 0, z])
  let cut = side.subtract(M.cube([22, AY + 20, 34]).translate([-11, 10, -17])).subtract(az(R, -28, 56)).subtract(az(6, -28, 5)).subtract(az(6, 23, 5))
    .subtract(up(R, 22, -11)).subtract(up(6, 3, -11)).subtract(up(6, 2.05, 8))
  for (const z of [-20, 20]) cut = cut.subtract(up(R, 21, -11, z)).subtract(up(6, 3, -11, z))
  for (const z of [-20, 0, 20]) cut = cut.subtract(ax(R, -11, 22, z)).subtract(ax(6, -11, 3, z)).subtract(ax(6, 8, 3, z))
  for (const y of [AY - 20, AY - 40]) cut = cut.subtract(az(R, -28, 56, y)).subtract(az(6, -28, 3, y)).subtract(az(6, -19, 2.05, y)).subtract(az(6, 16.95, 2.05, y)).subtract(az(6, 25, 3, y))
  const h = (id, pos, dir, len, through = true) => ({ id, pos: [pos[0], pos[1] + 10, pos[2]], dir, r: R, len, through })
  const holes = [h('h1', [0, AY, 27], [0, 0, 1], 54), h('h2', [0, -10, 0], [0, -1, 0], 20),
    h('h3', [0, AY - 20, 27], [0, 0, 1], 10), h('h4', [0, AY - 20, -27], [0, 0, -1], 10), h('h5', [0, AY - 40, 27], [0, 0, 1], 10), h('h6', [0, AY - 40, -27], [0, 0, -1], 10),
    h('h7', [0, -10, -20], [0, -1, 0], 20, false), h('h8', [0, -10, 20], [0, -1, 0], 20, false), ...[-20, 0, 20].map((z, i) => h('h' + (9 + i), [10, 0, z], [1, 0, 0], 20))]
  const body = cut.translate([0, 10, 0])
  return { kit: { result: () => toTris(body) }, raw: true, noCb: true, edgeAngle: 17, color: '#5C6470', size: '20×83×54mm, 윗판 두께 20, ㄷ자, 날개 두께 10·사이 34mm(도르래 두께 20, 양쪽 틈 7mm), 윗판 정면 구멍 3개(지름 10, 간격 20, 관통)·아래에서 3개, 날개 규격홀(축 아래 20·40), 축 구멍(지름 10, 윗판 바깥면에서 73mm, 나사(50)+너트)', box: [20, 83, 54], holes, pegs: [] }
}
const write = process.argv.includes('--write')
// 135도 프레임·반원프레임(사용자 2026-12-02 '큐보에 있는 135도 프레임과 원형프레임도 콜로지칼 규격에 맞게'): 큐보 규격(app/lib/cubo-bent-frame-mesh.js·cubo-arc-frame-mesh.js, 구멍 간격 10·폭 10·두께 5)을 정확히 2배 = 콜로지칼 기둥과 같은 구멍 간격 20·폭 20·두께 10·구멍 지름 10(양쪽 지름 12·깊이 2 홈).
// 구멍 수·모양은 큐보 그대로: 135도 = 곧은 팔 구멍 6개 + 꺾인 팔 구멍 4개(모서리 구멍 C 는 공유, 합 9개, 꺾임 45° = 안쪽각 135°), 반원 = 호 위 9개(이웃 현 20, 양 끝 구멍 120 떨어짐). 평면 윤곽을 만들어 위로 두께 10 뽑는다(구멍은 모두 아래 방향).
function planFrame(cs, holesXY, color, size) {   // cs: 평면(X, Y) 단면, holesXY: [[X, Y]] — 평면 (X, Y) → 부품 (x, y 두께, z = -Y), 가운데 맞추기
  const T = 10, b = cs.bounds(), cx = (b.min[0] + b.max[0]) / 2, cy = (b.min[1] + b.max[1]) / 2
  let c = cs
  for (const [X, Y] of holesXY) c = c.subtract(wasm.CrossSection.circle(R, SEG).translate([X, Y]))
  const body = c.translate([-cx, -cy]).extrude(T).rotate([-90, 0, 0])
  const holes = holesXY.map(([X, Y], i) => ({ id: 'h' + (i + 1), pos: [X - cx, 0, -(Y - cy)], dir: [0, -1, 0], r: R, len: T, through: true }))
  return { kit: { result: () => toTris(body) }, raw: true, color, edgeAngle: 17, size, box: [b.max[0] - b.min[0], T, b.max[1] - b.min[1]], holes, pegs: [] }
}
function bent135() {
  const P = 20, W = 10, MG = 10, th = Math.PI / 4, c = Math.cos(th), s = Math.sin(th), jx = W * (1 - c) / s   // 곧은 팔 끝 = (6-1)·20+10 = 110
  const XE = 5 * P + MG, LS = 3 * P + MG, CS = wasm.CrossSection
  const A = CS.square([XE + jx, 2 * W]).translate([-jx, -W])
  const B = CS.square([LS + jx, 2 * W]).translate([-jx, -W]).rotate(180 - 45)   // 꺾인 팔을 뒤로 jx 연장 — 바깥 모서리 쐐기 틈 메움(큐보 윤곽 J2 와 같음)
  const holesXY = [...Array(6)].map((_, k) => [k * P, 0]).concat([...Array(3)].map((_, k) => [-(k + 1) * P * c, (k + 1) * P * s]))
  return planFrame(A.add(B), holesXY, '#8C8F96', '곧은 팔 구멍 6개 + 꺾인 팔 구멍 4개(모서리 구멍 공유, 합 9개), 구멍 간격 20, 폭 20, 두께 10, 꺾임 45°(안쪽각 135°), 구멍 지름 10')
}
function arcFrame() {
  const g = arcGeometry(), sc = 2, pts = g.outer.map(([x, z]) => [x * sc, -z * sc]).reverse()
  return planFrame(new wasm.CrossSection([pts]), g.holes.map(([x, z]) => [x * sc, -z * sc]), '#8C8F96', '호 위 구멍 9개(이웃 구멍 간격 20, 양 끝 구멍 120 떨어짐), 호 띠 폭 20, 두께 10, 양 끝 아래로 곧은 발 10, 구멍 지름 10')
}
// 연결점 pos 는 길이의 가운데(큐보 규칙 5_부품사전 K3: 구멍·돌기 pos = 길이 가운데 → 두께의 중간에 표시, 사용자 2026-12-02). 모델에서는 돌기=뿌리, 구멍=입구 기준으로 만들고 등록할 때 옮긴다.
const centerConn = (pegs, holes) => ({ posMode: 'center', pegs: pegs.map((p) => ({ ...p, pos: p.pos.map((v, i) => +(v + p.dir[i] * p.len / 2).toFixed(4)) })), holes: holes.map((h) => ({ ...h, pos: h.pos.map((v, i) => +(v - h.dir[i] * h.len / 2).toFixed(4)) })) })
// 연결점 x·z 는 모델 상자 가운데 기준(3D 화면이 모델을 그렇게 불러온다) — 좌우가 다른 부품(ㄱ자연결대)에서 점이 어긋나지 않게
const onBoxCenter = (list, t) => { const mid = [0, 2].map((a) => { let lo = Infinity, hi = -Infinity; for (let i = a; i < t.length; i += 3) { lo = Math.min(lo, t[i]); hi = Math.max(hi, t[i]) } return (lo + hi) / 2 }); return list.map((q) => ({ ...q, pos: [+(q.pos[0] - mid[0]).toFixed(4), q.pos[1], +(q.pos[2] - mid[1]).toFixed(4)] })) }
const [outDir, ...only] = process.argv.slice(2).filter((a) => a !== '--write')
if (!outDir) { console.error('사용: node scripts/make-colozical-parts.mjs <저장 폴더> [부품 이름 …] [--write]'); process.exit(1) }
fs.mkdirSync(outDir, { recursive: true })
const env = write ? Object.fromEntries(fs.readFileSync(new URL('../.env.local', import.meta.url), 'utf8').split(String.fromCharCode(10)).map((l) => l.trim()).filter((l) => /^[A-Z_]+=/.test(l)).map((l) => [l.slice(0, l.indexOf('=')), l.slice(l.indexOf('=') + 1).trim().replace(/^["']|["']$/g, '')])) : {}
const api = async (p, o = {}) => { const r = await fetch(env.SUPABASE_URL + '/rest/v1/' + p, { ...o, headers: { apikey: env.SUPABASE_SERVICE_ROLE_KEY, Authorization: 'Bearer ' + env.SUPABASE_SERVICE_ROLE_KEY, 'Content-Type': 'application/json', ...(o.headers || {}) } }); if (!r.ok) throw new Error(r.status + ' ' + await r.text()); return r }

let categoryId = null
if (write) {
  const cats = await (await api(`ivs_robot_categories?select=id&data->>name=eq.${encodeURIComponent('콜로지칼')}&data->>subject=eq.goldberg`)).json()
  if (cats.length !== 1) throw new Error(`콜로지칼 카테고리 ${cats.length}개 (1개여야 함)`)
  categoryId = cats[0].id
}
for (const [name, make] of [['기둥(12칸)', () => pillar(12)], ['기둥(6칸)', () => pillar(6)], ['I자핀', pin], ['+연결대', bracket], ['ㄱ자연결대', () => bracket([0, 2])], ['I자연결대', () => bracket([0, 1])], ['직선레일(12칸)', () => straight(12)], ['직선레일(6칸)', () => straight(6)], ['클립', clip], ['바구니', basket], ['구슬', marble], ['깔때기레일', funnelRail], ['지그재그레일', zigzagRail], ['크랭크 손잡이', crank], ['도르래(수)', () => pulleyHalf(true)], ['도르래(암)', () => pulleyHalf(false)], ['움직도르래 걸이', pulleyYoke], ['종이테이프', tape], ['경첩날개', hingeLeaf], ['135도 프레임', bent135], ['반원프레임', arcFrame], ['1열브라켓', () => bracketL(1, 60, [30, 50])], ['2열브라켓', () => bracketL(2, 50, [20, 40])], ['나사(20)', () => screw(2)], ['나사(30)', () => screw(3)], ['나사(40)', () => screw(4)], ['나사(50)', () => screw(5)], ['너트', nut], ...STL_PARTS]) {
  if (only.length && !only.includes(name)) continue
  const m = make(), t0 = (name==="경첩날개" || m.raw) ? m.kit.result() : conformTJunctions(m.kit.result()), t1 = m.holes.length && !m.noCb ? await addCounterbores(t0, m.holes) : t0, t = name === 'I자핀' || HEX_MAKE.includes(name) || HEX_TRIM.includes(name) ? hexPegs(name, t1, m.pegs) : t1, r = checkMesh(t)   // 구멍 양쪽 끝 지름 12·깊이 2 홈
  const stl = Buffer.from(trianglesToStl(t))
  { const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9]; for (let i = 0; i < t.length; i += 3) for (let a = 0; a < 3; a++) { mn[a] = Math.min(mn[a], t[i + a]); mx[a] = Math.max(mx[a], t[i + a]) } console.log('  실제 상자(모델 x·y·z):', mx.map((v, a) => (v - mn[a]).toFixed(1)).join('×'), '범위 x', mn[0].toFixed(1), mx[0].toFixed(1), 'y', mn[1].toFixed(1), mx[1].toFixed(1), 'z', mn[2].toFixed(1), mx[2].toFixed(1)) }
  fs.writeFileSync(`${outDir}/${name}.stl`, stl)
  console.log(`${name}: ${m.box.join('×')}mm 구멍 ${m.holes.length} 돌기 ${m.pegs.length} | 삼각형 ${r.triangles} | ${(stl.length / 1024).toFixed(0)}KB | 짝 없는 모서리 ${r.open} | 같은 방향 겹침 ${r.same} | 부피 ${r.volume.toFixed(0)}`)
  if (!write) continue
  if (r.open || r.same || !(r.volume > 0)) throw new Error(name + ': 규격 검사 실패 — 등록하지 않는다')
  const rows = await (await api(`ivs_part_catalog?light->>name=eq.${encodeURIComponent(name)}&light->>subject=eq.goldberg&select=*`)).json()
  if (rows.length === 0 && /^(ㄱ자연결대|I자연결대|경첩날개|135도 프레임|반원프레임|[12]열브라켓|나사|너트|회전핀|디스크|링|하이플레이트|롱플레이트|사이클조인트|해머|미니핀|깔때기레일|지그재그레일|크랭크 손잡이|작은바퀴|데코바퀴|큰기어|작은기어|I자핀|긴육각핀|도르래[(]암[)]|움직도르래 걸이)/.test(name)) { // 새 부품은 빈 행을 먼저 만든다
    rows.push(...await (await api('ivs_part_catalog', { method: 'POST', headers: { Prefer: 'return=representation' }, body: JSON.stringify({ data: { name, icon: '', subject: 'goldberg', category: categoryId, volumes: [], primary_image: 'front', createdAt: Date.now() } }) })).json())
  }
  if (rows.length !== 1) throw new Error(`${name}: 행 ${rows.length}개 (1개여야 함)`)
  const row = rows[0]
  fs.mkdirSync(new URL('./DB백업/', import.meta.url), { recursive: true })
  fs.writeFileSync(new URL(`./DB백업/콜로지칼_${name}_${Date.now()}.json`, import.meta.url), JSON.stringify(row))
  const data = { ...row.data, category: categoryId, size: m.size,
    spec: { ...(row.data.spec || {}), boreRadius: R, shapes: [{ x: 0, y: 0, z: 0, op: 'add', rx: 0, ry: 0, rz: 0, type: 'import', color: m.color, fileName: name + '.stl', brightness: 100, ...(m.edgeAngle ? { edgeAngle: m.edgeAngle } : {}), fileDataUrl: 'data:application/octet-stream;base64,' + stl.toString('base64') },
      ...(m.paints || []).map((q) => ({ x: 0, y: q.dy, z: 0, op: 'add', rx: 0, ry: 0, rz: 0, type: 'import', color: q.color, paint: true, fileName: q.file + '.stl', brightness: 100, fileDataUrl: 'data:application/octet-stream;base64,' + Buffer.from(trianglesToStl(q.tris)).toString('base64') }))] },
    connectors: { note: '콜로지칼 ' + name, size: m.box, ...centerConn(onBoxCenter(m.pegs, t), onBoxCenter(m.holes, t)), confidence: 'auto' }, thumbnail3d: null }
  const res = await api(`ivs_part_catalog?id=eq.${row.id}`, { method: 'PATCH', headers: { Prefer: 'return=minimal' }, body: JSON.stringify({ data }) })
  console.log('  →', row.id, res.status, '등록됨')
}
