// 메인보드(5cc88969…) 가로 90→79.8 적용. 사용자가 직접 실행: node scripts/DB백업/메인보드_폭79.8_적용.mjs
// 되돌리기: 같은 방식으로 메인보드_5cc88969_수정전_20261213.json 을 PATCH (아래 UNDO=1 node ...)
import fs from 'node:fs'
const root = 'C:/Users/user/Downloads/invent_school'
const env = Object.fromEntries(fs.readFileSync(root + '/.env.local', 'utf8').split(/\r?\n/).filter((l) => l.includes('=') && !l.startsWith('#')).map((l) => [l.slice(0, l.indexOf('=')).trim(), l.slice(l.indexOf('=') + 1).trim().replace(/^["']|["']$/g, '')]))
const H = { apikey: env.SUPABASE_SERVICE_ROLE_KEY, Authorization: 'Bearer ' + env.SUPABASE_SERVICE_ROLE_KEY, 'Content-Type': 'application/json', Prefer: 'return=minimal' }
const body = process.env.UNDO ? JSON.stringify({ data: JSON.parse(fs.readFileSync(root + '/scripts/DB백업/메인보드_5cc88969_수정전_20261213.json', 'utf8')).data }) : fs.readFileSync(root + '/scripts/DB백업/메인보드_폭79.8_패치.json', 'utf8')
const r = await fetch(env.SUPABASE_URL + '/rest/v1/ivs_part_catalog?id=eq.5cc88969-77ed-4a57-8a66-0d38564d89db', { method: 'PATCH', headers: H, body })
console.log(r.status, await r.text())
