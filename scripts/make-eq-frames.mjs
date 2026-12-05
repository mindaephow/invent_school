// EQ로봇교실 주황 직선 프레임(2·3·5·7칸)을 만들어 부품 행에 넣는다(등록 틀 = make-robotron-straight-frames.mjs).
//   node --env-file=.env.local scripts/make-eq-frames.mjs [--write]
import fs from 'node:fs'
import { eqStraightFrame, EQ_FRAME_STD as S } from '../app/lib/eq-frame-mesh.js'
import { trianglesToStl } from '../app/lib/cubo-mesh-kit.js'
import { assertPartMesh } from '../app/lib/cubo-mesh-repair.js'

const WRITE = process.argv.includes('--write')
const CAT = '3fadbf9d-61d4-4096-8505-959770364929', COLOR = '#f9731a'
const url = process.env.SUPABASE_URL + '/rest/v1/ivs_part_catalog', key = process.env.SUPABASE_SERVICE_ROLE_KEY
const H = { apikey: key, Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' }
const rows = await (await fetch(`${url}?select=id,data&data->>category=eq.${CAT}`, { headers: H })).json()
for (const n of [2, 3, 5, 7]) {
  const r = rows.find((x) => x.data.name === `주황 ${n}칸 프레임`)
  const { tris, holes, size } = eqStraightFrame(n)
  const c = assertPartMesh(r.data.name, tris), stl = Buffer.from(trianglesToStl(tris))
  console.log(r.data.name, '삼각형', c.triangles, 'KB', Math.round(stl.length / 1024), '짝없는', c.open, '겹침', c.same, '부피', c.volume.toFixed(0), '크기', size.join('×'), '구멍', holes.length)
  if (!WRITE) continue
  const spec = { pitch: S.pitch, margin: S.pitch / 2, thickness: S.thickness, boreRadius: S.holeR, holeCoords: [], holeLabels: [],
    shapes: [{ x: 0, y: 0, z: 0, op: 'add', rx: 0, ry: 0, rz: 0, type: 'import', color: COLOR, fileName: `EQ_주황${n}칸프레임.stl`, brightness: 100, fileDataUrl: 'data:application/octet-stream;base64,' + stl.toString('base64') }] }
  const connectors = { note: `구멍 간격 ${S.pitch}mm(추정). 양 끝 2곳은 끝으로 열린 홈.`, pegs: [], size, confidence: 'estimated',
    holes: holes.map((q, i) => ({ id: 'h' + (i + 1), pos: [+q.x.toFixed(3), 0, q.z], dir: [0, -1, 0], len: S.thickness, r: S.holeR, through: true, ...(q.notch ? { notch: true } : {}) })) }
  const data = { ...r.data, color: '주황', size: `${size[0]}×${size[2]}×${size[1]}mm (EQ로봇·구멍 ${n}개·간격 ${S.pitch}·구멍 지름 ${S.holeR * 2}, 교재 사진 추정)`, spec, connectors, primary_image: 'front' }
  delete data.thumbnail3d; delete data.thumbKey
  fs.writeFileSync(`scripts/DB백업/EQ_${r.data.name}_${Date.now()}.json`, JSON.stringify(r))
  const res = await fetch(`${url}?id=eq.${r.id}`, { method: 'PATCH', headers: { ...H, Prefer: 'return=minimal' }, body: JSON.stringify({ data }) })
  console.log('  → 등록', res.status, r.id)
}
