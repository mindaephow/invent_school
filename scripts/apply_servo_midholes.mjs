// 큐보 서보모터(1a582647…) 나사 면 가운데 구멍 4개(y=-4, z=±25, 양면) 추가. 책 minidump 6번: 끝마다 구멍 3개.
// node scripts/apply_servo_midholes.mjs          → 메시 검사만
// node scripts/apply_servo_midholes.mjs --write  → DB 적용 (원본 = scripts/DB백업/서보모터_큐보_행_가운데구멍전_2026-12-13.json)
// UNDO=1 node scripts/apply_servo_midholes.mjs --write → 원본으로 되돌리기
import fs from 'node:fs'
import { fileURLToPath } from 'node:url'
import { ShapeUtils, Vector2 } from 'three'
import { checkMesh, conformTJunctions } from '../app/lib/cubo-mesh-repair.js'
import { trianglesToStl } from '../app/lib/cubo-mesh-kit.js'

const root = fileURLToPath(new URL('..', import.meta.url))
const ID = '1a582647-f43b-48f4-a984-ed7a826fd36c'
const row = JSON.parse(fs.readFileSync(root + 'scripts/DB백업/서보모터_큐보_행_가운데구멍전_2026-12-13.json', 'utf8'))
const data = structuredClone(row.data)

const read = (url) => {
  const b = Buffer.from(url.split(',')[1], 'base64'), n = b.readUInt32LE(80), t = new Float32Array(n * 9)
  for (let i = 0; i < n; i++) for (let k = 0; k < 9; k++) t[i * 9 + k] = b.readFloatLE(84 + i * 50 + 12 + k * 4)
  return t
}
// trianglesToStl 은 (x, y, z) → (x, −z, y) 로 바꿔 쓴다. 여기 좌표는 이미 STL 좌표라 거꾸로(x, z, −y) 넣는다(안 하면 90° 누워 저장된다)
const url = (tris) => {
  const p = Float32Array.from(tris)
  for (let i = 0; i < p.length; i += 3) { p[i + 1] = tris[i + 2]; p[i + 2] = -tris[i + 1] }
  return 'data:application/octet-stream;base64,' + Buffer.from(trianglesToStl(p)).toString('base64')
}

// STL 좌표: x = 연결점 x, y = −(연결점 z), z = 연결점 y + 24.25. 가운데 구멍 = y ±25, z 20.25
// 몸통 STL 은 원래 닫힌 덩어리가 아니라(케이블·출력축 자리) manifold 자르기를 못 쓴다 → 옆면(x=±10, 아래 통 z 5~24)만 다시 나누고 구멍 벽·바닥을 직접 붙인다
const body = read(data.spec.shapes[0].fileDataUrl)
const SEG = 20, tri3 = (i) => [0, 3, 6].map((k) => [body[i + k], body[i + k + 1], body[i + k + 2]])
const kept = [], made = []
const onFace = (t, s) => t.every((p) => Math.abs(p[0] - s * 10) < 1e-3 && p[2] > 4.9 && p[2] < 24.1)
const faces = { 1: [], '-1': [] }
for (let i = 0; i < body.length; i += 9) { const t = tri3(i), s = [1, -1].find((v) => onFace(t, v)); if (s) faces[s].push(t); else kept.push(t) }
for (const s of [1, -1]) {
  const key = (p) => p.join(), pts = new Map(), edges = new Map()
  for (const t of faces[s]) for (let e = 0; e < 3; e++) { const a = key(t[e]), b = key(t[(e + 1) % 3]); pts.set(a, t[e]); edges.set(a + '>' + b, [a, b]) }
  // 원래 구멍(z 10.25)은 면 테두리(y=−27)에 한 점에서 닿는다 → 원 위의 변은 구멍 고리, 나머지는 바깥 고리로 따로 잇는다
  const nexts = [new Map(), new Map(), new Map()]   // 바깥, 구멍 y=−25, 구멍 y=+25
  for (const [a, b] of edges.values()) if (!edges.has(b + '>' + a)) {
    const h = [-25, 25].findIndex((y) => [a, b].every((k) => Math.abs(Math.hypot(pts.get(k)[1] - y, pts.get(k)[2] - 10.25) - 2) < 0.01))
    if (nexts[h + 1].has(a)) throw new Error('면 테두리가 갈라진다')
    nexts[h + 1].set(a, b)
  }
  const [outer, ...holes] = nexts.map((next) => {
    const loop = []; let k = next.keys().next().value
    while (next.has(k)) { loop.push(pts.get(k)); const n = next.get(k); next.delete(k); k = n }
    if (next.size || loop.length < 3) throw new Error('고리가 하나가 아니다')
    return loop
  })
  const v2 = (l) => l.map((p) => new Vector2(p[1], p[2]))
  const circle = (x, y) => Array.from({ length: SEG }, (_, i) => { const a = (i / SEG) * 2 * Math.PI; return [x, Math.fround(y + 2 * Math.cos(a)), Math.fround(20.25 + 2 * Math.sin(a))] })
  for (const y of [-25, 25]) {
    const mouth = circle(s * 10, y), floor = circle(s * 4, y), c = [s * 4, y, 20.25]
    holes.push([...mouth].reverse())
    for (let i = 0; i < SEG; i++) {
      const j = (i + 1) % SEG
      // 벽 법선은 구멍 축 쪽, 바닥 법선은 입구 쪽
      for (const t of [[mouth[i], floor[j], floor[i]], [mouth[i], mouth[j], floor[j]], [c, floor[i], floor[j]]]) made.push(s > 0 ? t : [t[0], t[2], t[1]])
    }
  }
  const all = [outer, ...holes].flat()
  for (const f of ShapeUtils.triangulateShape(v2(outer), holes.map(v2))) {
    const t = f.map((i) => all[i]), [a, b, c] = t
    const ccw = (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]) > 0
    made.push(ccw === s > 0 ? t : [t[0], t[2], t[1]])
  }
}
// earcut 은 테두리 위 일직선 점을 버리고, 새 구멍은 y=−27 옆면에 한 점에서 닿는다 → 새로 만든 면과 그 옆면에서만 T자 이음을 메운다(옆면 = 이 면과 변을 나누는 삼각형)
const side = kept.filter((t) => t.filter((p) => Math.abs(Math.abs(p[0]) - 10) < 1e-3 && p[2] > 4.9 && p[2] < 24.1).length >= 2), rest = kept.filter((t) => !side.includes(t))
const tris = Float32Array.from([...rest.flat(2), ...conformTJunctions(Float32Array.from([...side, ...made].flat(2)))])
const before = checkMesh(body), after = checkMesh(tris)
console.log('몸통 전', before, Math.round((84 + before.triangles * 50) / 1024) + 'KB', '\n몸통 후', after, Math.round((84 + after.triangles * 50) / 1024) + 'KB')

// 구멍 테두리선: 위 구멍(z 30.25) 고리 4개를 10mm 내려 복사
const rim = read(data.spec.shapes[1].fileDataUrl), add = []
for (let i = 0; i < rim.length; i += 9) {
  const t = rim.subarray(i, i + 9)
  if ([0, 3, 6].every((k) => Math.hypot(Math.abs(t[k + 1]) - 25, t[k + 2] - 30.25) < 3.2)) add.push(...t.map((v, j) => (j % 3 === 2 ? v - 10 : v)))
}
const rimNew = Float32Array.from([...rim, ...add])
console.log('테두리선 삼각형', rim.length / 9, '→', rimNew.length / 9)
if (add.length / 9 !== (rim.length / 9) / 2) throw new Error('테두리 고리 4개를 못 골랐다')

data.spec.shapes[0].fileDataUrl = url(tris)
data.spec.shapes[1].fileDataUrl = url(rimNew)
data.thumbnail3d = null
const NEW = [[7, -25], [7, 25], [-7, -25], [-7, 25]].map(([x, z], i) => ({ id: 's' + (11 + i), x, z }))
for (const h of NEW) {
  data.connectors.holes.push({ r: 2, id: h.id, dir: [-Math.sign(h.x), 0, 0], len: 6, pos: [h.x, -4, h.z], through: false })
  data.detail['구멍']['목록'].push({ 관통: false, 길이: 6, 방향: h.x > 0 ? '-x' : '+x', 번호: h.id, 위치: [h.x, -4, h.z], 지름: 4 })
}
data.detail['구멍']['개수'] = data.detail['구멍']['목록'].length
for (const f of data.detail['구멍']['면별']) if (f['방향'].endsWith('x')) f['개수'] += 2
data.connectors.note += ' [2026-12-13] 나사 면 가운데 구멍 s11~s14(y=-4, z=±25, 양면) 추가 — 책은 끝마다 3개.'
console.log('구멍', data.connectors.holes.length, NEW.map((h) => `${h.id}(${h.x},-4,${h.z})`).join(' '))

// 원본에 이미 있는 짝 없는 모서리·겹침은 늘지 않아야 한다
if (after.open > before.open || after.same > before.same || !(after.volume > 0 && after.volume < before.volume)) throw new Error('메시 검사 실패 — 쓰지 않는다')

if (process.argv.includes('--write')) {
  const env = Object.fromEntries(fs.readFileSync(root + '.env.local', 'utf8').split(/\r?\n/).filter((l) => l.includes('=') && !l.startsWith('#')).map((l) => [l.slice(0, l.indexOf('=')).trim(), l.slice(l.indexOf('=') + 1).trim().replace(/^["']|["']$/g, '')]))
  const r = await fetch(env.SUPABASE_URL + '/rest/v1/ivs_part_catalog?id=eq.' + ID, {
    method: 'PATCH',
    headers: { apikey: env.SUPABASE_SERVICE_ROLE_KEY, Authorization: 'Bearer ' + env.SUPABASE_SERVICE_ROLE_KEY, 'Content-Type': 'application/json', Prefer: 'return=minimal' },
    body: JSON.stringify({ data: process.env.UNDO ? row.data : data }),
  })
  console.log('DB', r.status, await r.text())
}
