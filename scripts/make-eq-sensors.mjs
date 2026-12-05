// EQ로봇교실 센서·모듈 STL + 부품 행 등록(색칠 조각 방식 = make-proboconnect-sensor.mjs). 터치센서 말고는 크기가 같고 윗면 모습만 다르다(사용자 2026-12-04).
//   node --env-file=.env.local scripts/make-eq-sensors.mjs [--write] [이름 …]
// 윗면: 부저 = 공개수업 주제1 PPT 의 분해 실물 사진, 리모컨수신 = 단계별 부품구성 PDF 14쪽 사진, LED모듈 = 같은 PDF 4쪽 그림(실물 사진 없음).
// 치수는 교재 부품소개 PPT 사진(image25)을 3핀 커넥터 핀 간격 2.54 로 잰 추정값. 높이 13.5 는 사용자 "좌우가 13 정도면 높이는 13.5 정도"(2026-12-04). 길이 38·하단 돌기 3개는 사용자(2026-12-04). 돌기 지름 4·길이 3.5·간격 13 은 프레임 구멍에 맞춘 추정. 전선은 10mm 만 그린다(실제 길이 아님).
import fs from 'node:fs'
import Module from 'manifold-3d'
import { trianglesToStl } from '../app/lib/cubo-mesh-kit.js'
import { eqLead } from '../app/lib/eq-sensor-lead.js'
import { checkMesh } from '../app/lib/cubo-mesh-repair.js'
import { EQ_FRAME_STD as F } from '../app/lib/eq-frame-mesh.js'

const S = { L: 38, pegH: F.thickness, pegR: 2, pegX: [-F.pitch, 0, F.pitch], W: F.width, H: 13.5, rim: 1.5, recess: 0.5, sq: 2.3, sqDeep: 1, sqX: [-13.9, -0.2], sqZ: 4.4, ledR: 1.6, silverX: -12.7, blackX: -5.3, label: { x0: 1.4, x1: 17.1, z: 4.3 } }
const WRITE = process.argv.includes('--write'), ONLY = process.argv.slice(2).filter((a) => a !== '--write')
const wasm = await Module(); wasm.setup()
const M = wasm.Manifold
const box = (x0, x1, y0, y1, z0, z1) => M.cube([x1 - x0, y1 - y0, z1 - z0], false).translate([x0, y0, z0])
const toArr = (mf) => { const m = mf.getMesh(), t = new Float32Array(m.triVerts.length * 3); for (let i = 0; i < m.triVerts.length; i++) for (let k = 0; k < 3; k++) t[i * 3 + k] = m.vertProperties[m.triVerts[i] * m.numProp + k]; return t }
const top0 = S.pegH + S.H, floor = top0 - S.recess, hx = S.L / 2, hz = S.W / 2
let body = box(-hx, hx, S.pegH, top0, -hz, hz).subtract(box(-hx + S.rim, hx - S.rim, floor, top0 + 1, -hz + S.rim, hz - S.rim))
for (const x of S.pegX) body = body.add(M.cylinder(S.pegH + 0.01, S.pegR, S.pegR, F.seg).rotate([-90, 0, 0]).translate([x, 0, 0]))
// 뷰어(parts-lab-viewer.js)는 가장 긴 변이 5mm 보다 작은 STL 을 1000배로 키운다 → 작은 조각은 몸통 속에 묻어 5 를 넘긴다.
for (const x of S.sqX) for (const z of [-S.sqZ, S.sqZ]) body = body.subtract(box(x - S.sq / 2, x + S.sq / 2, floor - S.sqDeep, top0, z - S.sq / 2, z + S.sq / 2))
const up = (r, h, x, y0) => M.cylinder(h, r, r, F.seg).rotate([-90, 0, 0]).translate([x, y0, 0])
const led = (x, r = S.ledR) => M.union([up(r, 4.5, x, floor - 3.52), M.sphere(r, F.seg).trimByPlane([0, 0, 1], 0).rotate([-90, 0, 0]).translate([x, floor + 0.98, 0])])
const lb = S.label, top = floor + 0.6
const label = box(lb.x0, lb.x1, floor - 0.02, top, -lb.z, lb.z)
const GLYPH = { I: '01110,00100,00100,00100,00100,00100,01110', R: '11110,10001,10001,11110,10100,10010,10001', C: '01110,10001,10000,10000,10000,10001,01110', L: '10000,10000,10000,10000,10000,10000,11111', E: '11111,10000,10000,11110,10000,10000,11111', D: '11110,10001,10001,10001,10001,10001,11110', B: '11110,10001,10001,11110,10001,10001,11110', Z: '11111,00001,00010,00100,01000,10000,11111' }
const cell = 0.7
const text = (str) => {
  const boxes = []
  let ox = (lb.x0 + lb.x1) / 2 - ((str.length * 6 - 1) * cell) / 2
  for (const ch of str) { GLYPH[ch].split(',').forEach((row, r) => [...row].forEach((v, c) => { if (v === '1') boxes.push(box(ox + c * cell - 0.02, ox + (c + 1) * cell + 0.02, top, top + 0.2, (r - 3.5) * cell - 0.02, (r - 2.5) * cell + 0.02)) })); ox += 6 * cell }
  return M.union(boxes)
}
const ONE = -9 // 구멍·LED 가 하나인 센서의 중심 x (사진 비율 추정)
const WINDOW = { r: 3.3, deep: 3 }
const VARIANTS = {
  적외선(IR)센서: { row: '0484ebb4-5047-432e-9d70-4e82cee391a7', text: 'IR', top: [['발광LED', led(S.silverX), '#d9dde0'], ['수광LED', led(S.blackX), '#0d0d10']] },
  리모컨수신센서: { row: '3ee1b9bf-c1e0-42cd-8464-5a3ad38270a6', text: 'RC', top: [['수신부테', up(3.2, 5.5, ONE, floor - 5), '#9aa0a6'], ['수신부', led(ONE, 2.2), '#0d0d10']] },
  LED모듈: { row: '9b09d585-77d1-4100-89c3-26bb02a81fba', text: 'LED', top: [['초록LED', led(ONE, 2.5), '#35d05a']] },
  부저모듈: { row: '584821a7-3688-4938-9151-597fc3e63948', text: 'BZ', cut: up(WINDOW.r, WINDOW.deep + 1, ONE, floor - WINDOW.deep), top: [['부저', up(3.1, 5.6, ONE, floor - 5.9).subtract(up(0.7, 2, ONE, floor - 1.5)), '#101012']] },
}
const lead = eqLead(wasm, (mf) => mf.translate([hx, S.pegH + S.H / 2, 0]))
const bbox = (t) => { const min = [1e9, 1e9, 1e9], max = [-1e9, -1e9, -1e9]; t.forEach((v, i) => { min[i % 3] = Math.min(min[i % 3], v); max[i % 3] = Math.max(max[i % 3], v) }); return { min, max } }
for (const [name, v] of Object.entries(VARIANTS)) {
if (ONLY.length && !ONLY.includes(name)) continue
console.log('==', name)
const parts = [['몸통', v.cut ? body.subtract(v.cut) : body, '#33333a'], ...v.top, ['라벨', label, '#7a2169'], ['글씨', text(v.text), '#ffffff'], ...lead]
const shapes = parts.map(([n, mf, color], i) => {
  const t = mf instanceof Float32Array ? mf : toArr(mf), c = checkMesh(t), b = bbox(t), stl = Buffer.from(trianglesToStl(t))
  console.log(n, '삼각형', t.length / 9, 'KB', Math.round(stl.length / 1024), '짝없는', c.open, '겹침', c.same, '부피', c.volume.toFixed(0), '크기', b.max.map((v, k) => +(v - b.min[k]).toFixed(2)).join('×'))
  const at = i ? { x: (b.min[0] + b.max[0]) / 2, y: b.min[1], z: (b.min[2] + b.max[2]) / 2 } : { x: 0, y: 0, z: 0 }
  return { ...at, op: 'add', rx: 0, ry: 0, rz: 0, type: 'import', color, ...(i ? { paint: true } : {}), fileName: `EQ_${name}_${n}.stl`, brightness: 100, fileDataUrl: 'data:application/octet-stream;base64,' + stl.toString('base64') }
})
if (WRITE) {
  const url = process.env.SUPABASE_URL + '/rest/v1/ivs_part_catalog', key = process.env.SUPABASE_SERVICE_ROLE_KEY
  const H = { apikey: key, Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' }
  const [r] = await (await fetch(`${url}?select=id,data&id=eq.${v.row}`, { headers: H })).json()
  const data = { ...r.data, color: '검정', size: `${S.L}×${S.W}×${S.H}mm+하단 돌기 3개 (EQ로봇 ${name}, 교재 사진·사용자 설명 추정)`, spec: { pitch: F.pitch, margin: F.pitch / 2, thickness: S.H + S.pegH, holeCoords: [], holeLabels: [], shapes },
    connectors: { note: '하단 돌기 3개(사용자). 돌기 지름·길이·간격은 프레임 구멍에 맞춘 추정.', pegs: S.pegX.map((x, i) => ({ id: 'p' + (i + 1), pos: [x, -(S.H + S.pegH) / 2 + S.pegH / 2, 0], dir: [0, -1, 0], len: S.pegH, r: S.pegR })), holes: [], size: [S.L, S.H + S.pegH, S.W] /* 전선 제외 */, confidence: 'estimated' }, primary_image: 'front' }
  delete data.thumbnail3d; delete data.thumbKey
  fs.writeFileSync(`scripts/DB백업/EQ_${name}_${Date.now()}.json`, JSON.stringify(r))
  const res = await fetch(`${url}?id=eq.${v.row}`, { method: 'PATCH', headers: { ...H, Prefer: 'return=minimal' }, body: JSON.stringify({ data }) })
  console.log('→ 등록', res.status, v.row)
}
}
