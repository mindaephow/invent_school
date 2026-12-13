// 적용 뒤 한 줄 검증: node scripts/DB백업/메인보드_폭78_검증.mjs   (DB 읽기만)
import fs from 'node:fs'
const root = 'C:/Users/user/Downloads/invent_school'
const env = Object.fromEntries(fs.readFileSync(root + '/.env.local', 'utf8').split(/\r?\n/).filter((l) => l.includes('=') && !l.startsWith('#')).map((l) => [l.slice(0, l.indexOf('=')).trim(), l.slice(l.indexOf('=') + 1).trim().replace(/^["']|["']$/g, '')]))
const H = { apikey: env.SUPABASE_SERVICE_ROLE_KEY, Authorization: 'Bearer ' + env.SUPABASE_SERVICE_ROLE_KEY }
const [r] = await (await fetch(env.SUPABASE_URL + '/rest/v1/ivs_part_catalog?id=eq.5cc88969-77ed-4a57-8a66-0d38564d89db&select=data', { headers: H })).json()
const d = r.data, b = Buffer.from(d.spec.shapes[0].fileDataUrl.split(',')[1], 'base64'), n = b.readUInt32LE(80); let lo = 1e9, hi = -1e9
for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { const x = b.readFloatLE(84 + 50 * i + 12 + 12 * k); lo = Math.min(lo, x); hi = Math.max(hi, x) }
const ok = { size: d.size === '78×67×42.5mm', conn: JSON.stringify(d.connectors.size) === '[78,42.2,67]', detail: d.detail['크기_mm']['가로(x)'] === 78, stlX: Math.abs(hi - lo - 78) < 0.01, thumbNull: d.thumbnail3d == null, pegs: d.connectors.pegs.length === 2 }
console.log(JSON.stringify(ok), Object.values(ok).every(Boolean) ? 'OK' : 'NG', 'stl x', lo.toFixed(2), hi.toFixed(2), 'shapes x', d.spec.shapes.slice(1).map((s) => s.x).join(','))
