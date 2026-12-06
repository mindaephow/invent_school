// EQ 부품(빨강 판·브릭 …)을 만들어 부품 행에 넣는다. EQ로봇교실에 있는 이름은 교실 행(그 뒤 share-eq-parts.mjs), 없는 이름은 키즈 행.
//   node --env-file=.env.local scripts/make-eq-parts.mjs [--write] [이름 일부 …]
import fs from 'node:fs'
import Module from 'manifold-3d'
import { buildEqFrame } from '../app/lib/eq-frame-shapes.js'
import { EQ_RED, EQ_RED_PLATES } from '../app/lib/eq-red-shapes.js'
import { EQ_BRICKS } from '../app/lib/eq-brick-shapes.js'
import { EQ_AXLES, EQ_RUBBER } from '../app/lib/eq-axle-shapes.js'
import { EQ_JOINTS } from '../app/lib/eq-joint-shapes.js'
import { EQ_WHEELS } from '../app/lib/eq-wheel-shapes.js'
import { EQ_MOTORS } from '../app/lib/eq-motor-shapes.js'
import { EQ_TOOLS } from '../app/lib/eq-tool-shapes.js'
import { EQ_BOARDS } from '../app/lib/eq-board-shapes.js'
import { EQ_FRAME_STD as S } from '../app/lib/eq-frame-mesh.js'
import { trianglesToStl } from '../app/lib/cubo-mesh-kit.js'
import { checkMesh } from '../app/lib/cubo-mesh-repair.js'

const args = process.argv.slice(2), WRITE = args.includes('--write'), OVER_OK = args.includes('--over-ok'), only = args.filter((a) => !a.startsWith('--'))
// 묶음: 색·색 이름·두께·설명·근거
const GROUPS = [
  { list: EQ_RED_PLATES, hex: EQ_RED.color, color: '빨강', t: EQ_RED.thickness, note: `구멍 간격 ${S.pitch}mm(교재 그림 추정), 두께 추정.`, src: '교재 그림 추정' },
  { list: EQ_BRICKS, hex: '#b9bfc6', color: '회색', t: S.width, note: '위아래 면 돌기, 앞뒤로 관통하는 구멍(반 칸 간격), 양 끝 나사 구멍. 치수 추정.', src: '교재 사진 추정' },
  { list: EQ_AXLES, hex: '#575d66', color: '회색', t: 3.5, note: '+ 단면 축·구멍. 치수 추정.', src: '교재 사진 추정' },
  { list: EQ_JOINTS, hex: '#bdb49d', color: '베이지', t: 12.8, note: '돌기 지름 4·길이 3.5. 치수 추정.', src: '교재 사진 추정' },
  { list: EQ_WHEELS, hex: '#8b9096', color: '회색', t: 4, note: '+ 구멍·둥근 구멍. 치수 추정.', src: '교재 사진 추정' },
  { list: EQ_MOTORS, hex: '#5c6166', color: '회색', t: 4, note: '치수 추정.', src: '교재 사진 추정' },
  { list: EQ_BOARDS, note: '메인보드·서보모터·건전지 케이스·리모컨. 치수 추정.', src: '교재 사진 추정' },
  { list: EQ_TOOLS, note: '치수 추정.', src: '교재 사진 추정' },
  { list: EQ_RUBBER, hex: '#1c1c1e', color: '검정', t: 5, note: '치수 추정.', src: '교재 사진 추정' },
]
const CATS = ['3fadbf9d-61d4-4096-8505-959770364929', '119a2f68-0948-40ba-a14d-92fe30bd858d']
const url = process.env.SUPABASE_URL + '/rest/v1/ivs_part_catalog', key = process.env.SUPABASE_SERVICE_ROLE_KEY
const H = { apikey: key, Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' }
const lists = []
for (const c of CATS) lists.push(await (await fetch(`${url}?select=id,data&data->>category=eq.${c}`, { headers: H })).json())
const ALL_NAMES = new Set(GROUPS.flatMap((g) => g.list.map((x) => x[0])))   // 이름이 정확히 맞는 인자는 부분 일치로 번지지 않게('리모컨' ≠ '유선리모컨')
const wasm = await Module(); wasm.setup()
for (const g of GROUPS) for (const [name, kind, make, own] of g.list) {
  const look = { ...g, ...own }
  if (only.length && !only.some((o) => name === o || (!ALL_NAMES.has(o) && name.includes(o)))) continue
  const at = lists.findIndex((l) => l.some((x) => x.data.name === name))
  if (at < 0) throw new Error('부품 행 없음: ' + name)
  const r = lists[at].find((x) => x.data.name === name)
  const { tris, holes, pegs, size, pieces, paints } = buildEqFrame(wasm, make)
  const c = checkMesh(tris), stl = Buffer.from(trianglesToStl(tris))
  console.log(name, at ? '키즈' : '교실', r.id, '| 삼각형', c.triangles, 'KB', Math.round(stl.length / 1024), '짝없는', c.open, '겹침', c.same, '부피', c.volume.toFixed(0), '덩어리', pieces, '크기', size.join('×'), '구멍', holes.length, '돌기', pegs.length)
  if (c.open || c.same || !(c.volume > 0) || pieces !== 1) throw new Error(name + ': 검사 실패')
  for (const q of paints) { const k = checkMesh(q.tris); console.log('  조각', q.name, '삼각형', k.triangles, '짝없는', k.open, '겹침', k.same); if ((k.open && !q.name.endsWith('모서리선')) || k.same) throw new Error(name + ' 조각 검사 실패') }
  // 삼각형 비율(06 문서 2절): 넘으면 사용자 허락(--over-ok) 없이는 등록하지 않는다
  const total = paints.reduce((n, q) => n + q.tris.length / 9, c.triangles), limit = Math.max(3000, holes.length * 530)
  if (total > limit) { console.log('  ⚠ 삼각형', total, '> 기준', limit, '(06 문서 "삼각형 비율")'); if (WRITE && !OVER_OK) throw new Error(name + ': 삼각형 기준 초과 — 사용자에게 알리고 허락받으면 --over-ok') }
  if (!WRITE) continue
  const spec = { pitch: S.pitch, margin: S.pitch / 2, thickness: look.t, boreRadius: S.holeR, holeCoords: [], holeLabels: [],
    shapes: [{ x: 0, y: 0, z: 0, op: 'add', rx: 0, ry: 0, rz: 0, type: 'import', color: look.hex, fileName: `EQ_${name}.stl`, brightness: 100, fileDataUrl: 'data:application/octet-stream;base64,' + stl.toString('base64') },
      ...paints.map((q) => ({ ...q.at, op: 'add', rx: 0, ry: 0, rz: 0, type: 'import', color: q.color, paint: true, fileName: `EQ_${name}_${q.name}.stl`, brightness: 100, fileDataUrl: 'data:application/octet-stream;base64,' + Buffer.from(trianglesToStl(q.tris)).toString('base64') }))] }
  const connectors = { note: `EQ ${kind}. ${g.note}`, pegs, holes, size, confidence: 'estimated' }
  const data = { ...r.data, color: look.color, size: `${size[0]}×${size[2]}×${size[1]}mm (EQ로봇 ${look.color} ${kind}·간격 ${S.pitch}, ${g.src})`, spec, connectors, primary_image: 'front' }
  delete data.thumbnail3d; delete data.thumbKey
  fs.writeFileSync(`scripts/DB백업/EQ_${name}_${Date.now()}.json`, JSON.stringify(r))
  const res = await fetch(`${url}?id=eq.${r.id}`, { method: 'PATCH', headers: { ...H, Prefer: 'return=minimal' }, body: JSON.stringify({ data }) })
  console.log('  → 등록', res.status)
}
