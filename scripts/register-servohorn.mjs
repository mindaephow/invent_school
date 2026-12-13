// 서보혼(막대형) 모델·연결점을 부품 행에 다시 등록한다(2026-12-11 사용자: 3·4번 구멍을 돌기로). 쓰기 전 원래 행을 scripts/DB백업/ 에 저장, thumbnail3d 를 비운다.
// 사용: node scripts/register-servohorn.mjs [--write] [--model-only]  (--model-only: 모양만 바꾸고 DB 연결점·detail 은 그대로)
import fs from 'fs'
import { servoHornTriangles, trianglesToStl } from '../app/lib/cubo-horn-mesh.js'
import { checkMesh } from '../app/lib/cubo-mesh-repair.js'
const ID = 'fad8071a-f852-4861-924d-eb95f395de0e'
const t = servoHornTriangles(), r = checkMesh(t), stl = trianglesToStl(t)
console.log(`삼각형 ${r.triangles}, 짝 없는 모서리 ${r.open}, 같은 방향 겹침 ${r.same}, 부피 ${r.volume.toFixed(1)}, ${(stl.length / 1024).toFixed(1)}KB`)
if (r.open || r.same || !(r.volume > 0)) throw new Error('검사 실패')
// 좌표: 모델 bbox 가운데 원점, y 위(구멍 쪽 면 +y). 번호는 육각 끝이 1번(+x). 판 y 0~5(가운데 2.5), 돌기는 아래 면(y 0)에서 −y 로 길이 5.
const holes = [
  { id: 'h1', r: 3.5, dir: [0, -1, 0], pos: [-20, 2.5, 0], len: 5, through: true },
  { id: 'h2', r: 3.5, dir: [0, -1, 0], pos: [-10, 2.5, 0], len: 5, through: true },
  { id: 's3', r: 1.1, dir: [0, -1, 0], pos: [0, 0, 0], len: 10, through: true },
  { id: 's4', r: 1.1, dir: [0, -1, 0], pos: [10, 0, 0], len: 10, through: true },
  { id: 'hex', r: 2.5, dir: [0, -1, 0], pos: [20, 2.5, 0], len: 4, through: false },
]
const pegs = [
  { id: 'p3', r: 3.4, dir: [0, -1, 0], len: 5, pos: [0, -2.5, 0] },
  { id: 'p4', r: 3.4, dir: [0, -1, 0], len: 5, pos: [10, -2.5, 0] },
]
const note = '서보혼(막대형, 50×10×10). 한쪽 끝부터 h1·h2 보통 구멍(관통, 1번 = T축이 지나는 끝) · 3·4번 s3·s4 나사 구멍(반지름 1.1, 위에서 돌기 끝까지 관통)을 둘러싼 속 빈 원통 돌기 p3·p4(육각 반대쪽 아래 면에서 −y 로 길이 5) · 5번 hex 육각 구멍(꼭짓점 반지름 2.5, 위에서 깊이 4, 바닥 두께 1 에 나사 구멍 1.1). 구멍은 위 면(+y)에서 끼우고 돌기는 반대쪽 아래 면에 솟는다. 책 steercar 18쪽.'
const connectors = { note, pegs, size: [50, 10, 10], holes, confidence: 'checked' }
if (!process.argv.includes('--write')) { console.log(JSON.stringify(connectors)); process.exit(0) }
const env = Object.fromEntries(fs.readFileSync(new URL('../.env.local', import.meta.url), 'utf8').split('\n').map((l) => l.trim()).filter((l) => /^[A-Z_]+=/.test(l)).map((l) => [l.slice(0, l.indexOf('=')), l.slice(l.indexOf('=') + 1).trim().replace(/^["']|["']$/g, '')]))
const api = async (p, o = {}) => { const x = await fetch(env.SUPABASE_URL + '/rest/v1/' + p, { ...o, headers: { apikey: env.SUPABASE_SERVICE_ROLE_KEY, Authorization: 'Bearer ' + env.SUPABASE_SERVICE_ROLE_KEY, 'Content-Type': 'application/json', Prefer: 'return=minimal', ...(o.headers || {}) } }); if (!x.ok) throw new Error(x.status + ' ' + await x.text()); return x }
const row = (await (await api('ivs_part_catalog?id=eq.' + ID + '&select=*')).json())[0]
fs.mkdirSync(new URL('./DB백업/', import.meta.url), { recursive: true })
fs.writeFileSync(new URL(`./DB백업/서보혼_${Date.now()}.json`, import.meta.url), JSON.stringify(row))
const d = row.data
d.spec.shapes[0].fileDataUrl = 'data:application/octet-stream;base64,' + Buffer.from(stl).toString('base64')
if (!process.argv.includes('--model-only')) {
d.connectors = connectors
const bx = d.detail || {}
bx.구멍 = { 개수: holes.length, 관통: 4, 면별: [{ 개수: 5, 방향: '-y' }], 목록: holes.map((h) => ({ 번호: h.id, 위치: h.pos, 방향: '-y', 관통: h.through, 길이: h.len ?? null, 지름: h.r * 2 })) }
bx.돌기 = { 개수: 2, 목록: pegs.map((p) => ({ 번호: p.id, 위치: p.pos, 방향: '-y', 길이: 5, 지름: 6.8 })) }
bx.크기_mm = { 출처: '서보혼 생성기 실측(2026-12-11)', '가로(x)': 50, '높이(y)': 10, '세로(z)': 10 }
bx.연결점_메모 = note
bx.작성 = '2026-12-11 3·4번 구멍을 돌기로 고치고 연결점을 모델에 맞춤'
d.detail = bx
}
d.thumbnail3d = null
await api('ivs_part_catalog?id=eq.' + ID, { method: 'PATCH', body: JSON.stringify({ data: d }) })
console.log('등록 완료')
