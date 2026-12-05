// EQ로봇은 같은 이름이면 같은 부품(사용자 2026-12-04): EQ로봇교실 행의 3D·연결점·썸네일을 키즈·베이직의 같은 이름 행에 복사한다.
// 부품 행끼리 참조하는 기능이 없어 복사다 — 교실 부품을 고치고 썸네일을 그린 뒤 이것을 다시 돌린다.
//   node --env-file=.env.local scripts/share-eq-parts.mjs [--write] [이름 …]  (이름을 주면 그 부품만)
import fs from 'node:fs'

const WRITE = process.argv.includes('--write'), only = process.argv.slice(2).filter((a) => !a.startsWith('--'))
const SRC = '3fadbf9d-61d4-4096-8505-959770364929'
const DEST = { 키즈: '119a2f68-0948-40ba-a14d-92fe30bd858d', 베이직: '47f37e80-cb5b-4443-b4e0-c88a7b4ec783' }
const FIELDS = ['spec', 'connectors', 'color', 'size', 'primary_image', 'thumbnail3d', 'thumbKey']
const url = process.env.SUPABASE_URL + '/rest/v1/ivs_part_catalog', key = process.env.SUPABASE_SERVICE_ROLE_KEY
const H = { apikey: key, Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' }
const list = async (cat) => (await fetch(`${url}?select=id,name:data->>name&data->>category=eq.${cat}`, { headers: H })).json()
const one = async (id) => (await (await fetch(`${url}?select=id,data&id=eq.${id}`, { headers: H })).json())[0]
const classroom = await list(SRC)
const dest = Object.fromEntries(await Promise.all(Object.entries(DEST).map(async ([n, c]) => [n, await list(c)])))
// 교실에 없는 이름은 키즈 행이 원본(→ 베이직)
const src = [...classroom, ...dest.키즈.filter((k) => !classroom.some((c) => c.name === k.name))]
let done = 0
for (const s of src) {
  if (only.length && !only.includes(s.name)) continue
  const targets = Object.entries(dest).flatMap(([n, rows]) => rows.filter((r) => r.name === s.name && r.id !== s.id).map((r) => [n, r.id]))
  if (!targets.length) continue
  const from = await one(s.id)
  if (!from.data.spec?.shapes?.some((q) => q.fileName?.startsWith('EQ_'))) continue
  if (!from.data.thumbnail3d) throw new Error('원본 썸네일이 없다: ' + s.name)
  console.log(s.name, '→', targets.map(([n]) => n).join('·'))
  for (const [, id] of targets) {
    done++
    if (!WRITE) continue
    const to = await one(id)
    fs.writeFileSync(`scripts/DB백업/EQ공유_${id}_${Date.now()}.json`, JSON.stringify(to))
    const data = { ...to.data, ...Object.fromEntries(FIELDS.map((f) => [f, from.data[f]])) }
    const res = await fetch(`${url}?id=eq.${id}`, { method: 'PATCH', headers: { ...H, Prefer: 'return=minimal' }, body: JSON.stringify({ data }) })
    if (!res.ok) throw new Error(s.name + ' ' + res.status + ' ' + (await res.text()))
  }
}
const without = classroom.filter((s) => !Object.values(dest).some((rows) => rows.some((r) => r.name === s.name))).length
console.log(WRITE ? '복사함' : '복사 예정', done, '행 (교실에만 있는 이름', without, '개)')
