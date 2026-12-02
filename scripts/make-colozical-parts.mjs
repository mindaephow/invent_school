// 콜로지칼(골드버그) 기둥·핀·ㄱ자연결대·직선길·클립·바구니·구슬·종이테이프·경첩·1열브라켓·2열브라켓 STL. 사용: node scripts/make-colozical-parts.mjs <저장 폴더> [부품 이름 …] [--write] (이름을 안 주면 전부)
// --write: 부품 행(ivs_part_catalog, subject=goldberg, 같은 이름)에 모델·크기·연결점·콜로지칼 카테고리를 넣고 thumbnail3d 를 비운다. 덮어쓰기 전 행은 scripts/DB백업/ 에 저장.
// 모양·치수·색 = 설계 화면의 원래 부품(design-parts.js·design.html, 사용자 2026-12-01 '원래 사이즈랑 모양'). 구멍은 지름 10 일자(리벳 방식 아님). 모든 부품의 바닥 y=0.
//   기둥: 길이×두께 10×폭 20, 간격 20 관통 구멍 한 줄, 양 끝에 돌기(길이 7.5). 돌기 반지름은 4.95 — 5 면 끝면(높이 10)의 위아래 변에 닿아 모델이 끊긴다
//   핀: 지름 10, 길이 40(설계 화면 기본값)
//   ㄱ자연결대: 16mm 정육면체, 옆 네 면에 지름 10 돌기(길이 20), 위·아래 지름 10 구멍(원래는 그림만 있어 위에서 아래까지 뚫음 — 정한 값)
import fs from 'node:fs'
import Module from 'manifold-3d'
import { makeKit, trianglesToStl } from '../app/lib/cubo-mesh-kit.js'
import { checkMesh, conformTJunctions } from '../app/lib/cubo-mesh-repair.js'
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

function bracket() {
  const S = 16, h = S / 2, OUT = 20, kit = makeKit(SEG)
  kit.cyl(0, 0, R, 0, S, -1)
  kit.cell(0, 0, R, -h, h, -h, h, 0, -1); kit.cell(0, 0, R, -h, h, -h, h, S, 1)
  const faces = [
    [[1, 0, 0], (u, out, y) => [h + out, y, u]], [[-1, 0, 0], (u, out, y) => [-h - out, y, -u]],
    [[0, 0, 1], (u, out, y) => [-u, y, h + out]], [[0, 0, -1], (u, out, y) => [u, y, -h - out]],
  ]
  for (const [, map] of faces) pegFace(kit, map, h, 0, S, h, R, OUT)
  const pegs = faces.map(([d], i) => ({ id: 'p' + (i + 1), pos: [d[0] * h, h, d[2] * h], dir: d, r: R, len: OUT }))
  const holes = [{ id: 'h1', pos: [0, S, 0], dir: [0, 1, 0], r: R, len: S, through: true }, { id: 'h2', pos: [0, 0, 0], dir: [0, -1, 0], r: R, len: S, through: true }]
  return { kit, color: '#5C7A8A', size: `${S}×${S}×${S}mm 정육면체, 옆 돌기 4개(지름 10mm, 길이 ${OUT}mm), 위·아래 구멍(지름 10mm)`, box: [S + OUT * 2, S, S + OUT * 2], holes, pegs }
}

// 직선길: H 단면(양옆 레일 두께 3 × 높이 26, 바닥 판 두께 3 은 레일 가운데보다 7 아래), 폭 26. 양 끝에서 10 되는 곳에 지름 2 관통 구멍과 둘레 받침 점 4개
function straight(n) {
  const L = n * 20, W = 26, H = 26, T = 3, F0 = H / 2 - 7 - T / 2, F1 = F0 + T, IN = W / 2 - T, kit = makeKit(SEG), { quad, P } = kit
  // 단면 둘레(z, y)와 각 변의 바깥 방향(z, y)
  const ring = [[-13, 0, 0, -1], [-IN, 0, 1, 0], [-IN, F0, 0, -1], [IN, F0, -1, 0], [IN, 0, 0, -1], [13, 0, 1, 0], [13, H, 0, 1], [IN, H, -1, 0], [IN, F1, 0, 1], [-IN, F1, 1, 0], [-IN, H, 0, 1], [-13, H, -1, 0]]
  const HR = 1, HX = L / 2 - 10   // 구슬 자리 구멍: 지름 2, 끝에서 10(설계 화면 점 위치), 바닥 판 관통(사용자 2026-12-01 '양쪽 끝에 하나씩')
  // 바닥 판 위·아래 양면의 구멍 둘레 네모 점 4개(길 방향 앞뒤·좌우, 0.8×0.8×높이 0.2): 안쪽 변이 구멍 가운데에서 1.8 — 지름 16 구슬의 아랫면 높이가 거기서 0.2 라 네 점에 얹힌다(사용자 2026-12-01)
  const BH = 0.2, BI = 1.8, BW = 0.8, BO = BI + BW, H2 = BW / 2, cuts = [-BO, -BI, -H2, H2, BI, BO]
  for (const [y, ny] of [[F0, -1], [F1, 1]]) {
    quad(P(-L / 2 + 20, y, -IN), P(L / 2 - 20, y, -IN), P(L / 2 - 20, y, IN), P(-L / 2 + 20, y, IN), 0, ny, 0)
    for (const s of [-1, 1]) {
      const lo = Math.min(s * (L / 2 - 20), s * L / 2), hi = lo + 20, cx = s * HX
      kit.cell(cx, 0, HR, cx - BI, cx + BI, -BI, BI, y, ny)   // 점 안쪽 사각 = 구멍 칸
      const xs = [lo, ...cuts.map((c) => cx + c), hi], zs = [-IN, ...cuts, IN]
      for (let i = 0; i + 1 < xs.length; i++) for (let j = 0; j + 1 < zs.length; j++) {
        const x0 = xs[i], x1 = xs[i + 1], z0 = zs[j], z1 = zs[j + 1], mx = (x0 + x1) / 2 - cx, mz = (z0 + z1) / 2
        if (Math.abs(mx) < BI && Math.abs(mz) < BI) continue
        const dot = (Math.abs(mz) < H2 && Math.abs(mx) > BI && Math.abs(mx) < BO) || (Math.abs(mx) < H2 && Math.abs(mz) > BI && Math.abs(mz) < BO)
        const t = dot ? y + ny * BH : y
        quad(P(x0, t, z0), P(x1, t, z0), P(x1, t, z1), P(x0, t, z1), 0, ny, 0)
        if (!dot) continue
        for (const [e, n] of [[x0, -1], [x1, 1]]) quad(P(e, y, z0), P(e, y, z1), P(e, t, z1), P(e, t, z0), n, 0, 0)
        for (const [e, n] of [[z0, -1], [z1, 1]]) quad(P(x0, y, e), P(x1, y, e), P(x1, t, e), P(x0, t, e), 0, 0, n)
      }
    }
  }
  for (const s of [-1, 1]) kit.cyl(s * HX, 0, HR, F0, F1, -1)
  ring.forEach(([z, y, nz, ny], i) => { const [z2, y2] = ring[(i + 1) % ring.length]; if (y === y2 && (y === F0 || y === F1)) return; quad(P(-L / 2, y, z), P(L / 2, y, z), P(L / 2, y2, z2), P(-L / 2, y2, z2), 0, ny, nz) })
  for (const s of [-1, 1]) for (const [z0, z1, y0, y1] of [[-13, -IN, 0, H], [-IN, IN, F0, F1], [IN, 13, 0, H]]) quad(P(s * L / 2, y0, z0), P(s * L / 2, y0, z1), P(s * L / 2, y1, z1), P(s * L / 2, y1, z0), s, 0, 0)
  return { kit, color: '#F3EBD3', size: `${L}×${H}×${W}mm, H 단면(레일 두께 ${T}mm, 바닥 판 두께 ${T}mm, 길 폭 ${IN * 2}mm), 양 끝 지름 ${HR * 2}mm 구멍과 둘레 받침 점(위·아래 4개씩, 높이 ${BH}mm)`, box: [L, H, W], holes: [], pegs: [] }
}

// 클립: 몸통 20×8×34, 아래 핀(지름 10, 길이 10), 위 양옆 귀(두께 4, 높이 3.4)와 그 위 덮개(두께 4, 안쪽으로 8) — 귀 사이(폭 26)에 직선길 레일이 끼워진다
function clip() {
  const kit = makeKit(SEG), { quad, P } = kit, X = 10, y0 = 10, y1 = 18, y2 = 21.4, y3 = 25.4
  kit.cell(0, 0, R, -X, X, -17, 17, y0, -1); kit.cyl(0, 0, R, 0, y0, 1); kit.annulus(0, 0, 0, R, 0, -1)
  // 옆에서 본 둘레(z, y)와 바깥 방향(z, y) — 밑면(핀 자리)은 위에서 만들었다
  const ring = [[17, y0, 1, 0], [17, y3, 0, 1], [9, y3, -1, 0], [9, y2, 0, -1], [13, y2, -1, 0], [13, y1, 0, 1], [-13, y1, 1, 0], [-13, y2, 0, -1], [-9, y2, 1, 0], [-9, y3, 0, 1], [-17, y3, -1, 0], [-17, y0, 0, 0]]
  for (let i = 0; i + 1 < ring.length; i++) { const [z, y, nz, ny] = ring[i], [z2, y2b] = ring[i + 1]; quad(P(-X, y, z), P(X, y, z), P(X, y2b, z2), P(-X, y2b, z2), 0, ny, nz) }
  for (const s of [-1, 1]) for (const [za, zb, a, b] of [[-17, 17, y0, y1], [-17, -13, y1, y2], [13, 17, y1, y2], [-17, -9, y2, y3], [9, 17, y2, y3]]) quad(P(s * X, a, za), P(s * X, a, zb), P(s * X, b, zb), P(s * X, b, za), s, 0, 0)
  const pegs = [{ id: 'p1', pos: [0, y0, 0], dir: [0, -1, 0], r: R, len: 10 }]
  return { kit, color: '#F2C200', size: '몸통 20×8×34mm, 아래 핀(지름 10mm, 길이 10mm), 위 레일 홈(높이 3.4mm)', box: [20, y3, 34], holes: [], pegs }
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

// 나사·너트(사용자 2026-12-02 '결합할 수 있는 나사', 콜로지칼 두께 1cm): 구멍 양쪽 끝의 지름 12·깊이 2 홈에 나사 머리와 너트가 쏙 들어간다.
// 나사(N장용): 전체 길이 N×10 — 머리(지름 11.8·높이 2, 윗면 십자 홈)가 위쪽 홈에, 몸통(지름 9)이 판 N장을 지나 아래 끝이 맨 아래 면과 같은 높이. 너트: 동그란 모양(큐보처럼, 바깥 지름 11.8·높이 2) + 지름 9 구멍. 바닥 y=0.
const toTris = (body) => { const mesh = body.getMesh(), tris = new Float32Array(mesh.triVerts.length * 3); for (let i = 0; i < mesh.triVerts.length; i++) for (let k = 0; k < 3; k++) tris[i * 3 + k] = mesh.vertProperties[mesh.triVerts[i] * mesh.numProp + k]; return tris }
const SCREW_R = 4.5, CAP_R = 5.9, CAP_H = 2, CORE_R = 3.8, CREST_R = 4.7, PITCH = 3, NUT_HOLE_R = 4.8   // 나사산: 속 지름 7.6, 산 끝 지름 9.4(구멍 지름 10 보다 작게), 피치 3, 오른나사(위로 갈수록 반시계로 비틀림 = 시계로 돌리면 들어감)
function screw(n) {
  const M = wasm.Manifold, L = n * 10
  const prof = wasm.CrossSection.circle(CORE_R, 24).add(wasm.CrossSection.circle(CREST_R - CORE_R + 0.9, 12).translate([CORE_R - 0.9, 0]))   // 속 원 + 한쪽으로 튀어나온 산
  const SL = L - CAP_H + 0.01, turns = SL / PITCH
  const shaft = prof.extrude(SL, Math.ceil(turns * 24), turns * 360, [1, 1])
  let body = M.union([shaft, M.cylinder(CAP_H, CAP_R, CAP_R, 24, false).translate([0, 0, L - CAP_H])])
  body = body.subtract(M.cube([8, 1.5, 2], true).translate([0, 0, L - 0.5])).subtract(M.cube([1.5, 8, 2], true).translate([0, 0, L - 0.5]))   // 십자 홈(깊이 1)
  body = body.rotate([-90, 0, 0])
  const pegs = [{ id: 'p1', pos: [0, L, 0], dir: [0, -1, 0], r: SCREW_R, len: L }]
  return { kit: { result: () => toTris(body) }, color: '#B0B5BD', edgeAngle: 17, size: '길이 ' + L + 'mm(판 ' + n + '장용), 머리 지름 12·높이 2, 몸통 지름 9(나사산 끝 9.4, 피치 3, 오른나사)', box: [CAP_R * 2, L, CAP_R * 2], holes: [], pegs }
}
function nut() {
  const M = wasm.Manifold
  const body = M.cylinder(CAP_H, CAP_R, CAP_R, 24, false).subtract(M.cylinder(CAP_H + 2, NUT_HOLE_R, NUT_HOLE_R, 24, true).translate([0, 0, CAP_H / 2])).rotate([-90, 0, 0])
  const holes = [{ id: 'h1', pos: [0, 0, 0], dir: [0, -1, 0], r: NUT_HOLE_R, len: CAP_H, through: true }]
  return { kit: { result: () => toTris(body) }, noCb: true, color: '#B0B5BD', edgeAngle: 17, size: '동그란 너트 바깥 지름 12·높이 2, 구멍 지름 9.6(나사산이 지나가게)', box: [CAP_R * 2, CAP_H, CAP_R * 2], holes, pegs: [] }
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
for (const [name, make] of [['기둥(12칸)', () => pillar(12)], ['기둥(6칸)', () => pillar(6)], ['핀', pin], ['ㄱ자연결대', bracket], ['직선길(12칸)', () => straight(12)], ['직선길(6칸)', () => straight(6)], ['클립', clip], ['바구니', basket], ['구슬', marble], ['종이테이프', tape], ['경첩날개', hingeLeaf], ['135도 프레임', bent135], ['반원프레임', arcFrame], ['1열브라켓', () => bracketL(1, 60, [30, 50])], ['2열브라켓', () => bracketL(2, 50, [20, 40])], ['나사(20)', () => screw(2)], ['나사(30)', () => screw(3)], ['나사(40)', () => screw(4)], ['너트', nut]]) {
  if (only.length && !only.includes(name)) continue
  const m = make(), t0 = (name==="경첩날개" || m.raw) ? m.kit.result() : conformTJunctions(m.kit.result()), t = m.holes.length && !m.noCb ? await addCounterbores(t0, m.holes) : t0, r = checkMesh(t)   // 구멍 양쪽 끝 지름 12·깊이 2 홈
  const stl = Buffer.from(trianglesToStl(t))
  { const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9]; for (let i = 0; i < t.length; i += 3) for (let a = 0; a < 3; a++) { mn[a] = Math.min(mn[a], t[i + a]); mx[a] = Math.max(mx[a], t[i + a]) } console.log('  실제 상자(모델 x·y·z):', mx.map((v, a) => (v - mn[a]).toFixed(1)).join('×'), '범위 x', mn[0].toFixed(1), mx[0].toFixed(1), 'y', mn[1].toFixed(1), mx[1].toFixed(1), 'z', mn[2].toFixed(1), mx[2].toFixed(1)) }
  fs.writeFileSync(`${outDir}/${name}.stl`, stl)
  console.log(`${name}: ${m.box.join('×')}mm 구멍 ${m.holes.length} 돌기 ${m.pegs.length} | 삼각형 ${r.triangles} | ${(stl.length / 1024).toFixed(0)}KB | 짝 없는 모서리 ${r.open} | 같은 방향 겹침 ${r.same} | 부피 ${r.volume.toFixed(0)}`)
  if (!write) continue
  if (r.open || r.same || !(r.volume > 0)) throw new Error(name + ': 규격 검사 실패 — 등록하지 않는다')
  const rows = await (await api(`ivs_part_catalog?data->>name=eq.${encodeURIComponent(name)}&data->>subject=eq.goldberg&select=*`)).json()
  if (rows.length === 0 && /^(경첩날개|135도 프레임|반원프레임|[12]열브라켓|나사|너트)/.test(name)) { // 새 부품은 빈 행을 먼저 만든다
    rows.push(...await (await api('ivs_part_catalog', { method: 'POST', headers: { Prefer: 'return=representation' }, body: JSON.stringify({ data: { name, icon: '', subject: 'goldberg', category: categoryId, volumes: [], primary_image: 'front', createdAt: Date.now() } }) })).json())
  }
  if (rows.length !== 1) throw new Error(`${name}: 행 ${rows.length}개 (1개여야 함)`)
  const row = rows[0]
  fs.mkdirSync(new URL('./DB백업/', import.meta.url), { recursive: true })
  fs.writeFileSync(new URL(`./DB백업/콜로지칼_${name}_${Date.now()}.json`, import.meta.url), JSON.stringify(row))
  const data = { ...row.data, category: categoryId, size: m.size,
    spec: { ...(row.data.spec || {}), boreRadius: R, shapes: [{ x: 0, y: 0, z: 0, op: 'add', rx: 0, ry: 0, rz: 0, type: 'import', color: m.color, fileName: name + '.stl', brightness: 100, ...(m.edgeAngle ? { edgeAngle: m.edgeAngle } : {}), fileDataUrl: 'data:application/octet-stream;base64,' + stl.toString('base64') }] },
    connectors: { note: '콜로지칼 ' + name, size: m.box, ...centerConn(m.pegs, m.holes), confidence: 'auto' }, thumbnail3d: null }
  const res = await api(`ivs_part_catalog?id=eq.${row.id}`, { method: 'PATCH', headers: { Prefer: 'return=minimal' }, body: JSON.stringify({ data }) })
  console.log('  →', row.id, res.status, '등록됨')
}
