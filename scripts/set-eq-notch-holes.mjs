// EQ 프레임·판의 연결점(구멍)만 지금 생성기 값으로 갱신한다(모양·썸네일은 그대로). 있던 번호의 위치가 달라지면 멈춘다.
//   node --env-file=.env.local scripts/set-eq-notch-holes.mjs [--write]
import fs from 'node:fs'
import Module from 'manifold-3d'
import { EQ_FRAMES, buildEqFrame } from '../app/lib/eq-frame-shapes.js'
import { eqStraightFrame, EQ_FRAME_STD as S } from '../app/lib/eq-frame-mesh.js'

const WRITE = process.argv.includes('--write')
const CATS = ['3fadbf9d-61d4-4096-8505-959770364929', '119a2f68-0948-40ba-a14d-92fe30bd858d', '47f37e80-cb5b-4443-b4e0-c88a7b4ec783']
const url = process.env.SUPABASE_URL + '/rest/v1/ivs_part_catalog', key = process.env.SUPABASE_SERVICE_ROLE_KEY
const H = { apikey: key, Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' }
const w = await Module(); w.setup()
const want = new Map(EQ_FRAMES.map((f) => [f[0], buildEqFrame(w, f[3]).holes]))
for (const n of [2, 3, 5, 7]) want.set(`주황 ${n}칸 프레임`, eqStraightFrame(n).holes.map((q, i) => ({ id: 'h' + (i + 1), pos: [+q.x.toFixed(3), 0, q.z], dir: [0, -1, 0], len: S.thickness, r: S.holeR, through: true, ...(q.notch ? { notch: true } : {}) })))
const plan = []
for (const cat of CATS) for (const r of await (await fetch(`${url}?select=id,name:data->>name,c:data->connectors&data->>category=eq.${cat}`, { headers: H })).json()) {
  const holes = want.get(r.name); if (!holes) continue
  const old = r.c?.holes ?? []
  old.forEach((o, i) => { if (!holes[i] || holes[i].notch || Math.hypot(...o.pos.map((v, k) => v - holes[i].pos[k])) > 0.1) throw new Error(`${r.name} ${cat.slice(0, 4)} ${o.id}: 있던 연결점이 달라진다`) })
  if (old.length !== holes.length) plan.push({ ...r, holes })
}
for (const [name, holes] of want) console.log(name, '구멍', holes.filter((h) => !h.notch).length, '+ 테두리 홈', holes.filter((h) => h.notch).length)
console.log('갱신할 행', plan.length)
if (WRITE) for (const p of plan) {
  const row = (await (await fetch(`${url}?select=id,data&id=eq.${p.id}`, { headers: H })).json())[0]
  fs.writeFileSync(`scripts/DB백업/EQ홈_${p.id}_${Date.now()}.json`, JSON.stringify(row))
  const res = await fetch(`${url}?id=eq.${p.id}`, { method: 'PATCH', headers: { ...H, Prefer: 'return=minimal' }, body: JSON.stringify({ data: { ...row.data, connectors: { ...row.data.connectors, holes: p.holes } } }) })
  if (!res.ok) throw new Error(p.name + ' ' + res.status)
}
if (WRITE) console.log('등록 완료', plan.length)
