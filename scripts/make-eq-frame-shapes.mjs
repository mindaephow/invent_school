// EQ로봇교실 파랑 판·노랑·초록 프레임을 만들어 부품 행에 넣는다(주황 직선 = make-eq-frames.mjs).
//   node --env-file=.env.local scripts/make-eq-frame-shapes.mjs [--write] [--stl=폴더] [이름 일부 …]
import fs from 'node:fs'
import Module from 'manifold-3d'
import { EQ_FRAMES, EQ_COLORS, buildEqFrame } from '../app/lib/eq-frame-shapes.js'
import { EQ_FRAME_STD as S } from '../app/lib/eq-frame-mesh.js'
import { trianglesToStl } from '../app/lib/cubo-mesh-kit.js'
import { checkMesh } from '../app/lib/cubo-mesh-repair.js'

const args = process.argv.slice(2), WRITE = args.includes('--write'), stlDir = args.find((a) => a.startsWith('--stl='))?.slice(6), only = args.filter((a) => !a.startsWith('--'))
const CAT = '3fadbf9d-61d4-4096-8505-959770364929'
const url = process.env.SUPABASE_URL + '/rest/v1/ivs_part_catalog', key = process.env.SUPABASE_SERVICE_ROLE_KEY
const H = { apikey: key, Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' }
const rows = await (await fetch(`${url}?select=id,data&data->>category=eq.${CAT}`, { headers: H })).json()
const wasm = await Module(); wasm.setup()
let no = 0
for (const [name, color, kind, make] of EQ_FRAMES) {
  no++
  if (only.length && !only.some((o) => name.includes(o))) continue
  const r = rows.find((x) => x.data.name === name)
  if (!r) throw new Error('부품 행 없음: ' + name)
  const { tris, holes, size, pieces } = buildEqFrame(wasm, make)
  const c = checkMesh(tris), stl = Buffer.from(trianglesToStl(tris))
  console.log(name, '| 삼각형', c.triangles, 'KB', Math.round(stl.length / 1024), '짝없는', c.open, '겹침', c.same, '부피', c.volume.toFixed(0), '덩어리', pieces, '크기', size.join('×'), '구멍', holes.length)
  if (stlDir) fs.writeFileSync(`${stlDir}/eq${String(no).padStart(2, '0')}.stl`, stl)
  if (!WRITE) continue
  if (c.open || c.same || !(c.volume > 0) || pieces !== 1) throw new Error(name + ': 검사 실패')
  const spec = { pitch: S.pitch, margin: S.pitch / 2, thickness: S.thickness, boreRadius: S.holeR, holeCoords: [], holeLabels: [],
    shapes: [{ x: 0, y: 0, z: 0, op: 'add', rx: 0, ry: 0, rz: 0, type: 'import', color: EQ_COLORS[color], fileName: `EQ_${name}.stl`, brightness: 100, fileDataUrl: 'data:application/octet-stream;base64,' + stl.toString('base64') }] }
  const connectors = { note: `EQ ${kind}. 구멍 간격 ${S.pitch}mm(교재 사진 추정). 긴 홈은 연결점에 넣지 않음.`, pegs: [], holes, size, confidence: 'estimated' }
  const data = { ...r.data, color, size: `${size[0]}×${size[2]}×${size[1]}mm (EQ로봇 ${kind}·간격 ${S.pitch}, 교재 사진 추정)`, spec, connectors, primary_image: 'front' }
  // 모양(STL)이 그대로면 썸네일도 그대로 맞다(구멍 번호만 바뀐 경우) — 모양이 바뀐 때만 비운다
  const same = r.data.spec?.shapes?.[0]?.fileDataUrl === spec.shapes[0].fileDataUrl
  if (!same) { delete data.thumbnail3d; delete data.thumbKey } else console.log('  모양 그대로 → 썸네일 유지')
  fs.writeFileSync(`scripts/DB백업/EQ_${name.replace(/[°]/g, '')}_${Date.now()}.json`, JSON.stringify(r))
  const res = await fetch(`${url}?id=eq.${r.id}`, { method: 'PATCH', headers: { ...H, Prefer: 'return=minimal' }, body: JSON.stringify({ data }) })
  console.log('  → 등록', res.status, r.id)
}
