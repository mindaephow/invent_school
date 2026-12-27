// 콜로지칼(골드버그) 타공판 4종 STL. 사용: node scripts/make-colozical-panel.mjs <저장 폴더> [원 둘레 분할(기본 20)] [--write]
// --write: 부품 행(ivs_part_catalog, subject=goldberg, 같은 이름)에 모델·크기·구멍 연결점을 넣고 thumbnail3d 를 비운다. 덮어쓰기 전 행은 scripts/DB백업/ 에 저장.
// 모양 = 설계 화면의 원래 타공판(design-parts.js·design.html): 두께 10, 지름 10 일자 관통 구멍(리벳 방식 아님), 간격 20, 첫 구멍 중심은 가장자리에서 15,
// 윗면에만 구멍 사이·테두리 안쪽에 구슬이 구르는(가장자리 2.5mm 띠는 막힘, 사용자 지시 2026-12-01) U자 홈(10 띠 가운데 폭 5, 깊이 1 의 U자(반타원 단면), U자는 사용자 지시 2026-12-01 — 깊이 3.5·2 는 '깊다'), 아랫면은 평평. 네 모서리는 둥글게. 홈 깊이·모서리 반지름(5)은 치수 자료가 없어 정한 값.
import fs from 'node:fs'
import { makeKit, trianglesToStl } from '../app/lib/cubo-mesh-kit.js'
import { checkMesh, conformTJunctions } from '../app/lib/cubo-mesh-repair.js'
import { addCounterbores } from '../app/lib/colozical-counterbore.js'

const T = 10, PITCH = 20, EDGE = 15, HOLE_R = 5, GROOVE_W = 5, GROOVE_D = 1, CORNER_R = 5, U_R = GROOVE_W / 2, U_TOP = T, U_STEPS = 4   // U_TOP = 둥근 바닥이 시작하는 높이(윗면). 바닥 = 반폭 2.5 × 깊이 GROOVE_D 반타원이라 양옆은 곧게 내려간다

// 3D 창의 선(edgeAngle 17도): 구멍 벽의 세로선(20분할 = 18도)과 홈의 선 5줄(가장자리 2·중간 2·가운데 1, 홈 단면 4분할의 꺾임 19~44도)이 보인다.
// 16분할은 선이 너무 적거나(30·17도) 뭉쳤다(1도) — 사용자 지시 2026-12-01 '홈인지 느껴지지 않아'
// 한 축의 칸 나누기: 홈(10 띠 가운데 5)·구멍 섬(15)
function axis(n) {
  const W = n * PITCH + 10, cuts = new Set([0, W])
  for (let k = 0; k <= n; k++) { cuts.add(k * PITCH + 5 - GROOVE_W / 2); cuts.add(k * PITCH + 5 + GROOVE_W / 2) }
  const v = [...cuts].sort((a, b) => a - b)
  return { W, centers: Array.from({ length: n }, (_, i) => -W / 2 + EDGE + i * PITCH),
    cells: v.slice(0, -1).map((lo, i) => { const hi = v[i + 1], m = (lo + hi) / 2, d = ((m - 5) % PITCH + PITCH) % PITCH
      return { lo: lo - W / 2, hi: hi - W / 2, groove: Math.min(d, PITCH - d) < GROOVE_W / 2 } }) }
}
// 홈 가운데 기준 표본 위치(둥근 각도를 고르게, 좌우 대칭이라 교차부 대각선의 점이 양쪽에서 같다)
const U_D = Array.from({ length: U_STEPS + 1 }, (_, k) => { const t = (k - U_STEPS / 2) / (U_STEPS / 2); return k === U_STEPS / 2 ? 0 : U_R * Math.sin(t * Math.PI / 2) })
const uCurve = (d) => U_TOP - GROOVE_D * Math.sqrt(Math.max(0, 1 - (d / U_R) ** 2))
// U 단면의 높이(홈 가운데에서 d). 표본 사이는 직선 — 모서리 칸의 잘게 나눈 점도 이웃 칸의 변과 같은 선 위에 놓인다
const uHeight = (d) => { let k = 0; while (k < U_STEPS - 1 && d > U_D[k + 1]) k++; return uCurve(U_D[k]) + (uCurve(U_D[k + 1]) - uCurve(U_D[k])) * (d - U_D[k]) / (U_D[k + 1] - U_D[k]) }
function panel(nx, nz, seg) {
  const X = axis(nx), Z = axis(nz), kit = makeKit(seg), { quad, P } = kit
  const mid = (c) => (c.lo + c.hi) / 2
  const corner = (A, c) => Math.min(c.lo + A.W / 2, A.W / 2 - c.hi) < CORNER_R   // 모서리 원호에 걸치는 칸
  const pieces = (A, c, round) => {   // 칸을 나누는 점: 홈 칸은 U 표본, 모서리의 바깥 변은 곡면이 1° 안팎이 되게 잘게
    const pts = [c.lo, c.hi]
    if (c.groove) for (const d of U_D.slice(1, -1)) pts.push(mid(c) + d)
    if (round) for (let i = 1; i < 64; i++) for (const v of [CORNER_R * i / 64 - A.W / 2, A.W / 2 - CORNER_R * i / 64]) if (v > c.lo + 1e-6 && v < c.hi - 1e-6) pts.push(v)
    return pts.sort((p, q) => p - q)
  }
  X.cells.forEach((x, i) => Z.cells.forEach((z, j) => {
    const cx = X.centers.find((c) => c > x.lo && c < x.hi), cz = Z.centers.find((c) => c > z.lo && c < z.hi)
    const round = corner(X, x) && corner(Z, z), xEdge = j === 0 || j === Z.cells.length - 1, zEdge = i === 0 || i === X.cells.length - 1
    const xs = pieces(X, x, round && xEdge), zs = pieces(Z, z, round && zEdge)
    const flat = (y, ny) => {   // 평평한 칸의 면 = 안쪽(판 가운데 쪽) 꼭짓점에서 둘레 점으로 부채꼴. 안쪽 변은 나누지 않는다(이음은 conformTJunctions)
      const ex = (v) => (v === z.lo && j === 0) || (v === z.hi && j === Z.cells.length - 1) ? xs : [x.lo, x.hi]
      const ez = (v) => (v === x.lo && i === 0) || (v === x.hi && i === X.cells.length - 1) ? zs : [z.lo, z.hi]
      const ring = [...ex(z.lo).map((u) => [u, z.lo]), ...ez(x.hi).slice(1).map((v) => [x.hi, v]), ...[...ex(z.hi)].reverse().slice(1).map((u) => [u, z.hi]), ...[...ez(x.lo)].reverse().slice(1, -1).map((v) => [x.lo, v])]
      const o = [x.lo + x.hi > 0 ? x.lo : x.hi, z.lo + z.hi > 0 ? z.lo : z.hi]
      ring.forEach((p, k) => { const q = ring[(k + 1) % ring.length]; kit.tri(P(o[0], y, o[1]), P(p[0], y, p[1]), P(q[0], y, q[1]), 0, ny, 0) })
    }
    // 바깥 테두리 띠(첫·끝 칸)는 홈이 없다 — gx = 세로(z 방향)로 뻗는 홈, gz = 가로(x 방향)로 뻗는 홈
    const gx = x.groove && j > 0 && j < Z.cells.length - 1, gz = z.groove && i > 0 && i < X.cells.length - 1
    // 윗면·아랫면
    if (cx !== undefined && cz !== undefined && !x.groove && !z.groove) {   // 구멍 섬
      kit.cyl(cx, cz, HOLE_R, 0, T, -1)
      kit.cell(cx, cz, HOLE_R, x.lo, x.hi, z.lo, z.hi, 0, -1); kit.cell(cx, cz, HOLE_R, x.lo, x.hi, z.lo, z.hi, T, 1)
    } else {
      flat(0, -1)
      if (!gx && !gz) flat(T, 1)
      else if (gx && !gz) for (let a = 0; a + 1 < xs.length; a++) { const h0 = uHeight(xs[a] - mid(x)), h1 = uHeight(xs[a + 1] - mid(x)); quad(P(xs[a], h0, z.lo), P(xs[a + 1], h1, z.lo), P(xs[a + 1], h1, z.hi), P(xs[a], h0, z.hi), 0, 1, 0) }
      else if (gz && !gx) for (let b = 0; b + 1 < zs.length; b++) { const h0 = uHeight(zs[b] - mid(z)), h1 = uHeight(zs[b + 1] - mid(z)); quad(P(x.lo, h0, zs[b]), P(x.hi, h0, zs[b]), P(x.hi, h1, zs[b + 1]), P(x.lo, h1, zs[b + 1]), 0, 1, 0) }
      else for (const sx of [1, -1]) for (const sz of [1, -1]) {   // 홈이 만나는 곳: 네 사분면, 대각선으로 두 삼각 구역
        const armX = sx > 0 ? i < X.cells.length - 2 : i > 1, armZ = sz > 0 ? j < Z.cells.length - 2 : j > 1   // 그 쪽으로 홈이 더 이어지는가(테두리 쪽은 없음)
        const mx = mid(x), mz = mid(z), at = (a, c) => { const h = armX && armZ ? Math.min(uHeight(a), uHeight(c)) : armZ ? uHeight(a) : armX ? uHeight(c) : Math.max(uHeight(a), uHeight(c)); return P(mx + sx * a, h, mz + sz * c) }
        for (let k = U_STEPS / 2; k < U_STEPS; k++) {
          const p = U_D[k], q = U_D[k + 1]
          if (armX && armZ) { quad(at(p, p), at(q, q), at(q, U_R), at(p, U_R), 0, 1, 0); quad(at(p, p), at(q, q), at(U_R, q), at(U_R, p), 0, 1, 0) }   // 두 홈 중 깊은 쪽
          else if (armZ) quad(at(p, 0), at(q, 0), at(q, U_R), at(p, U_R), 0, 1, 0)   // 세로 홈만 지나감
          else if (armX) quad(at(0, p), at(0, q), at(U_R, q), at(U_R, p), 0, 1, 0)   // 가로 홈만 지나감
          else { quad(at(p, 0), at(q, 0), at(q, q), at(p, p), 0, 1, 0); quad(at(0, p), at(0, q), at(q, q), at(p, p), 0, 1, 0) }   // 모퉁이: 바깥쪽은 얕은 쪽으로 닫는다
        }
      }
    }
    // 홈의 곧은 벽(홈 칸 ↔ 평평한 칸, 다른 방향도 평평할 때만 단차가 있다). +x, +z 쪽만 보면 모든 경계가 한 번씩
    const nxt = X.cells[i + 1], nzt = Z.cells[j + 1]
    if (U_TOP < T && nxt && !z.groove && nxt.groove !== x.groove) quad(P(x.hi, U_TOP, z.lo), P(x.hi, U_TOP, z.hi), P(x.hi, T, z.hi), P(x.hi, T, z.lo), x.groove ? -1 : 1, 0, 0)
    if (U_TOP < T && nzt && !x.groove && nzt.groove !== z.groove) quad(P(x.lo, U_TOP, z.hi), P(x.hi, U_TOP, z.hi), P(x.hi, T, z.hi), P(x.lo, T, z.hi), 0, 0, z.groove ? -1 : 1)
    // 바깥 옆면: 바닥에서 윗면까지 막힌 면(홈은 테두리를 뚫지 않는다)
    const side = (pts, c, at, n) => { for (let k = 0; k + 1 < pts.length; k++) {
      const p = pts[k], q = pts[k + 1]
      for (const [y0, y1] of U_TOP < T ? [[0, U_TOP], [U_TOP, T]] : [[0, T]]) quad(at(p, y0), at(q, y0), at(q, y1), at(p, y1), ...n)
    } }
    if (i === 0) side(zs, z, (v, y) => P(x.lo, y, v), [-1, 0, 0])
    if (i === X.cells.length - 1) side(zs, z, (v, y) => P(x.hi, y, v), [1, 0, 0])
    if (j === 0) side(xs, x, (u, y) => P(u, y, z.lo), [0, 0, -1])
    if (j === Z.cells.length - 1) side(xs, x, (u, y) => P(u, y, z.hi), [0, 0, 1])
  }))
  const t = conformTJunctions(kit.result()), ax = X.W / 2 - CORNER_R, az = Z.W / 2 - CORNER_R
  for (let k = 0; k < t.length; k += 3) {   // 모서리 사각을 원호로 눌러 둥글게(점만 옮기므로 이음은 그대로)
    const u = Math.abs(t[k]) - ax, v = Math.abs(t[k + 2]) - az
    if (u > 0 && v > 0) { const f = Math.max(u, v) / Math.hypot(u, v); t[k] = Math.sign(t[k]) * (ax + u * f); t[k + 2] = Math.sign(t[k + 2]) * (az + v * f) }
  }
  return { t, w: X.W, d: Z.W, X, Z }
}

const write = process.argv.includes('--write')
const [outDir, segArg] = process.argv.slice(2).filter((a) => a !== '--write')
if (!outDir) { console.error('사용: node scripts/make-colozical-panel.mjs <저장 폴더> [분할]'); process.exit(1) }
fs.mkdirSync(outDir, { recursive: true })
const env = write ? Object.fromEntries(fs.readFileSync(new URL('../.env.local', import.meta.url), 'utf8').split(String.fromCharCode(10)).map((l) => l.trim()).filter((l) => /^[A-Z_]+=/.test(l)).map((l) => [l.slice(0, l.indexOf('=')), l.slice(l.indexOf('=') + 1).trim().replace(/^["']|["']$/g, '')])) : {}
const api = (p, o = {}) => fetch(env.SUPABASE_URL + '/rest/v1/' + p, { ...o, headers: { apikey: env.SUPABASE_SERVICE_ROLE_KEY, Authorization: 'Bearer ' + env.SUPABASE_SERVICE_ROLE_KEY, 'Content-Type': 'application/json', ...(o.headers || {}) } })
for (const [name, nx, nz] of [['타공판(12×12)', 12, 12], ['타공판(6×12)', 12, 6], ['타공판(6×6)', 6, 6], ['타공판(3×3)', 3, 3]]) {
  if (process.env.ONLY && process.env.ONLY !== name) continue   // ONLY=타공판(3×3) 처럼 하나만 만들고 등록
  const { t: t0, w, d, X, Z } = panel(nx, nz, Number(segArg) || 20)
  const holes = X.centers.flatMap((x, i) => Z.centers.map((z, j) => ({ id: 'h' + (i * nz + j + 1), pos: [x, 0, z], dir: [0, -1, 0], r: HOLE_R, len: T, through: true })))
  const t = await addCounterbores(t0, holes), r = checkMesh(t)   // 구멍 양쪽 끝 지름 12·깊이 2 홈
  const stl = Buffer.from(trianglesToStl(t))
  fs.writeFileSync(`${outDir}/${name}.stl`, stl)
  console.log(`${name}: ${w}×${T}×${d}mm 구멍 ${nx * nz} | 삼각형 ${r.triangles} | ${(stl.length / 1024).toFixed(0)}KB | 짝 없는 모서리 ${r.open} | 같은 방향 겹침 ${r.same} | 부피 ${r.volume.toFixed(0)}`)
  if (!write) continue
  if (r.open || r.same || !(r.volume > 0)) throw new Error(name + ': 규격 검사 실패 — 등록하지 않는다')
  const q = `ivs_part_catalog?light->>name=eq.${encodeURIComponent(name)}&light->>subject=eq.goldberg`
  const rows = await (await api(q + '&select=*')).json()
  if (rows.length === 0 && name === '타공판(3×3)') {   // 새 타공판(사용자 2026-12-02 '타공판 33자리도 추가') — 빈 행을 먼저 만든다
    const cats = await (await api(`ivs_robot_categories?select=id&data->>name=eq.${encodeURIComponent('콜로지칼')}&data->>subject=eq.goldberg`)).json()
    if (cats.length !== 1) throw new Error(`콜로지칼 카테고리 ${cats.length}개 (1개여야 함)`)
    rows.push(...await (await api('ivs_part_catalog', { method: 'POST', headers: { Prefer: 'return=representation' }, body: JSON.stringify({ data: { name, icon: '', subject: 'goldberg', category: cats[0].id, volumes: [], primary_image: 'front', createdAt: Date.now() } }) })).json())
  }
  if (rows.length !== 1) throw new Error(`${name}: 행 ${rows.length}개 (1개여야 함)`)
  const row = rows[0]
  fs.mkdirSync(new URL('./DB백업/', import.meta.url), { recursive: true })
  fs.writeFileSync(new URL(`./DB백업/콜로지칼_${name}_${Date.now()}.json`, import.meta.url), JSON.stringify(row))
  const data = { ...row.data, size: `${w}×${T}×${d}mm, 구멍 ${nx}×${nz}(지름 ${HOLE_R * 2}mm, 간격 ${PITCH}mm)`,
    spec: { ...(row.data.spec || {}), pitch: PITCH, margin: EDGE, thickness: T, boreRadius: HOLE_R, shapes: [{ x: 0, y: 0, z: 0, op: 'add', rx: 0, ry: 0, rz: 0, type: 'import', color: '#2f6fed', edgeAngle: 17, fileName: name + '.stl', brightness: 100, fileDataUrl: 'data:application/octet-stream;base64,' + stl.toString('base64') }] },
    connectors: { note: '콜로지칼 타공판 — 지름 10 일자 관통 구멍', size: [w, T, d], pegs: [], posMode: 'center', holes: holes.map((h) => ({ ...h, pos: h.pos.map((v, i) => +(v - h.dir[i] * h.len / 2).toFixed(4)) })), confidence: 'auto' }, thumbnail3d: null }
  const res = await api(`ivs_part_catalog?id=eq.${row.id}`, { method: 'PATCH', headers: { Prefer: 'return=minimal' }, body: JSON.stringify({ data }) })
  console.log('  →', row.id, res.status, res.ok ? '등록됨' : await res.text())
}
