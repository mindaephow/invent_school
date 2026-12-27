// 교재 차시의 필요 부품(data.chapters[i].parts)을 부품 이름→수량 목록으로 등록한다. 쓰기 전 교재 행을 scripts/DB백업 에 저장.
//   node --env-file=.env.local scripts/set-chapter-parts.mjs <교재id> <차시번호> <목록.json> [--write]
import fs from 'node:fs'
const [id, idx, file] = process.argv.slice(2)
const u = process.env.SUPABASE_URL, k = process.env.SUPABASE_SERVICE_ROLE_KEY, H = { apikey: k, Authorization: 'Bearer ' + k, 'Content-Type': 'application/json' }
const get = async (q) => { const r = await fetch(u + '/rest/v1/' + q, { headers: H }); if (!r.ok) throw new Error(await r.text()); return r.json() }
const [t] = await get('ivs_textbooks?select=*&id=eq.' + id)
const cat = await get('ivs_part_catalog?select=id,data&light->>category=eq.' + t.data.category)
const ids = (n) => cat.filter((r) => r.data.name === n)
const parts = Object.entries(JSON.parse(fs.readFileSync(file, 'utf8'))).map(([n, qty]) => {
  const m = ids(n); if (m.length !== 1) throw new Error(`${n}: 부품 ${m.length}개`)
  return { qty, partId: m[0].id, name: n }
})
const ch = t.data.chapters[+idx]
console.log(idx, ch.title, '이전', ch.parts?.length || 0, '→', parts.map((p) => p.name + ' ' + p.qty).join(', '))
if (process.argv.includes('--write')) {
  fs.writeFileSync(`scripts/DB백업/교재_${id}_${Date.now()}.json`, JSON.stringify(t))
  const data = { ...t.data, chapters: t.data.chapters.map((c, i) => (i === +idx ? { ...c, parts: parts.map(({ qty, partId }) => ({ qty, partId })) } : c)) }
  const r = await fetch(u + '/rest/v1/ivs_textbooks?id=eq.' + id, { method: 'PATCH', headers: H, body: JSON.stringify({ data }) }); if (!r.ok) throw new Error(await r.text())
  console.log('저장', (await get('ivs_textbooks?select=data&id=eq.' + id))[0].data.chapters[+idx].parts.length, '종')
}
