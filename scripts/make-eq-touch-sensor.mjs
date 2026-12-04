// EQ로봇교실 터치센서 STL + 부품 행 등록(등록 방식 = make-eq-sensors.mjs).
//   node --env-file=.env.local scripts/make-eq-touch-sensor.mjs [--write]
// 모양·치수 근거는 교재 "단계별 부품구성" PDF 4쪽 입체 그림 한 장(돌기 간격 13 으로 잡고 투영을 풀어 읽음) — 실물 치수 아님. 위아래가 같고(아랫면에도 돌기 3개) 전선·커넥터가 있다(사용자 2026-12-04). 전선은 둥근 원판 반대쪽 뒤끝면에서 나오게 둠(추정).
import fs from 'node:fs'
import Module from 'manifold-3d'
import { trianglesToStl, makeKit } from '../app/lib/cubo-mesh-kit.js'
import { addBendLines, addBar } from '../app/lib/bend-lines.js'
import { lineColorFor } from '../app/lib/robotron-line-color.js'
import { eqLead } from '../app/lib/eq-sensor-lead.js'
import { checkMesh } from '../app/lib/cubo-mesh-repair.js'
import { EQ_FRAME_STD as F } from '../app/lib/eq-frame-mesh.js'

// L = 뒤끝에서 잰 길이 방향, 폭은 가운데 0
const S = { H: F.width, plate: 4.2, wide: 12.8, narrow: 8.6, step: 19.5, stepEnd: 23.7, endC: 34.5, discR: 12.6, discGap: 0.2, axleR: 4, pegL: [6.5, 19.5, 32.5], pegR: 2, pegH: F.thickness }
const WRITE = process.argv.includes('--write'), ROW = '991ffe26-11af-4cfd-8d29-3d42ed045d1e', COLOR = '#8a8a8a'
const wasm = await Module(); wasm.setup()
const M = wasm.Manifold
const toArr = (mf) => { const m = mf.getMesh(), t = new Float32Array(m.triVerts.length * 3); for (let i = 0; i < m.triVerts.length; i++) for (let k = 0; k < 3; k++) t[i * 3 + k] = m.vertProperties[m.triVerts[i] * m.numProp + k]; return t }
const total = S.endC + S.discR, ox = total / 2 // 전체 길이의 가운데를 원점으로
const up = (r, h, L, y) => M.cylinder(h, r, r, F.seg).rotate([-90, 0, 0]).translate([L - ox, y, 0])
const arc = Array.from({ length: F.seg / 2 + 1 }, (_, i) => { const a = -Math.PI / 2 + (Math.PI * i) / (F.seg / 2); return [S.endC + S.narrow * Math.cos(a), S.narrow * Math.sin(a)] })
const outline = [[0, -S.wide], [S.step, -S.wide], [S.stepEnd, -S.narrow], ...arc, [S.stepEnd, S.narrow], [S.step, S.wide], [0, S.wide]]
// 단면(x=L, y=폭)을 위로 뽑는다: rotate 뒤 y→-z, 좌우 대칭이라 모양은 같다.
let body = M.extrude(new wasm.CrossSection([outline]), S.H).rotate([-90, 0, 0]).translate([-ox, 0, 0])
const gapH = S.H - 2 * S.plate
body = body.subtract(up(S.discR + S.discGap, gapH, S.endC, S.plate))
body = M.union([body, up(S.discR, gapH - 2 * S.discGap, S.endC, S.plate + S.discGap), up(S.axleR, gapH + 0.02, S.endC, S.plate - 0.01)])
for (const L of S.pegL) body = body.add(up(S.pegR, S.pegH + 0.01, L, S.H - 0.01)).add(up(S.pegR, S.pegH + 0.01, L, -S.pegH))
body = body.translate([0, S.pegH, 0]) // 아랫면 돌기 끝이 y=0
const tris = toArr(body)
const kit = makeKit(F.seg)
// 원기둥의 세로 면 경계(20각)는 긋지 않는다.
addBendLines(kit, tris, { skip: (a, b, angle) => angle < 30 && Math.abs(a[0] - b[0]) < 0.01 && Math.abs(a[2] - b[2]) < 0.01 })
// 그림의 위아래 반쪽 이음선(뒤 네모 부분)
const seam = outline.slice(0, 3).concat([[S.stepEnd, S.narrow], [S.step, S.wide], [0, S.wide]]).map(([L, w]) => [L - ox, S.pegH + S.H / 2, -w])
for (const [i, j] of [[0, 1], [1, 2], [3, 4], [4, 5], [5, 0]]) addBar(kit, seam[i], seam[j])
const bbox = (t) => { const min = [1e9, 1e9, 1e9], max = [-1e9, -1e9, -1e9]; t.forEach((v, i) => { min[i % 3] = Math.min(min[i % 3], v); max[i % 3] = Math.max(max[i % 3], v) }); return { min, max } }
// 뒤끝면(-x)에서 나오므로 180° 돌려 붙인다(전선 끝에서 본 색 순서가 그대로다).
const lead = eqLead(wasm, (mf) => mf.rotate([0, 180, 0]).translate([-ox, S.pegH + S.H / 2, 0]))
const shapes = [['몸통', tris, COLOR], ['모서리선', kit.result(), lineColorFor(COLOR)], ...lead].map(([n, mf, color], i) => {
  const t = mf instanceof Float32Array ? mf : toArr(mf), c = checkMesh(t), b = bbox(t), stl = Buffer.from(trianglesToStl(t))
  console.log(n, '삼각형', t.length / 9, 'KB', Math.round(stl.length / 1024), '짝없는', c.open, '겹침', c.same, '부피', c.volume.toFixed(0), '크기', b.max.map((v, k) => +(v - b.min[k]).toFixed(2)).join('×'))
  const at = i ? { x: (b.min[0] + b.max[0]) / 2, y: b.min[1], z: (b.min[2] + b.max[2]) / 2 } : { x: 0, y: 0, z: 0 }
  return { ...at, op: 'add', rx: 0, ry: 0, rz: 0, type: 'import', color, ...(i ? { paint: true } : {}), fileName: `EQ_터치센서_${n}.stl`, brightness: 100, fileDataUrl: 'data:application/octet-stream;base64,' + stl.toString('base64') }
})
const size = [+total.toFixed(1), +(S.H + 2 * S.pegH).toFixed(1), +(2 * S.wide).toFixed(1)]
if (WRITE) {
  const url = process.env.SUPABASE_URL + '/rest/v1/ivs_part_catalog', key = process.env.SUPABASE_SERVICE_ROLE_KEY
  const H = { apikey: key, Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' }
  const [r] = await (await fetch(`${url}?select=id,data&id=eq.${ROW}`, { headers: H })).json()
  const data = { ...r.data, color: '회색', size: `${size[0]}×${size[2]}×${S.H}mm+위아래 돌기 3개씩 (EQ로봇 터치센서, 교재 그림 추정)`, spec: { pitch: F.pitch, margin: F.pitch / 2, thickness: size[1], holeCoords: [], holeLabels: [], shapes },
    connectors: { note: '위아래 돌기 3개씩(교재 그림 + 사용자 "위아래가 동일"). 치수는 추정.', pegs: [1, -1].flatMap((d) => S.pegL.map((L, i) => ({ id: (d > 0 ? 'p' : 'q') + (i + 1), pos: [+(L - ox).toFixed(2), +(d * (S.H + S.pegH) / 2).toFixed(2), 0], dir: [0, d, 0], len: S.pegH, r: S.pegR }))), holes: [], size, confidence: 'estimated' }, primary_image: 'front' }
  delete data.thumbnail3d; delete data.thumbKey
  fs.writeFileSync(`scripts/DB백업/EQ_터치센서_${Date.now()}.json`, JSON.stringify(r))
  const res = await fetch(`${url}?id=eq.${ROW}`, { method: 'PATCH', headers: { ...H, Prefer: 'return=minimal' }, body: JSON.stringify({ data }) })
  console.log('→ 등록', res.status, ROW)
}
