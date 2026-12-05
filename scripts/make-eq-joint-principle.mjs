// EQ로봇 결합원리 화면(public/joint-principle-eq.html)을 만든다: 콜로지칼 결합원리 화면을 틀로 쓰고 부품 데이터(D)·탭(TABS)만 EQ 것으로 바꾼다.
//   node scripts/make-eq-joint-principle.mjs
import fs from 'node:fs'
import Module from 'manifold-3d'
import { Vector3, Quaternion, Matrix4 } from 'three'
import { EQ_FRAMES, EQ_COLORS, buildEqFrame } from '../app/lib/eq-frame-shapes.js'
import { eqStraightFrame } from '../app/lib/eq-frame-mesh.js'
import { EQ_BRICKS } from '../app/lib/eq-brick-shapes.js'
import { EQ_JOINTS } from '../app/lib/eq-joint-shapes.js'

const w = await Module(); w.setup()
const D = {}
const add = (name, color, make) => {
  const o = buildEqFrame(w, make)
  const b = new Int16Array(o.tris.length); o.tris.forEach((v, i) => { b[i] = Math.round(v * 100) })
  // 판처럼 위아래로 뚫린 구멍은 위(+y)에서 끼우는 모습을 보여 준다
  D[name] = { c: color, g: Buffer.from(b.buffer).toString('base64'), pegs: o.pegs, holes: o.holes.map((h) => (h.dir[1] < -0.9 ? { ...h, dir: [0, 1, 0] } : h)) }
}
const pick = (list, name) => list.find((x) => x[0] === name).find((v, i) => i && typeof v === 'function')
for (const n of ['1단브릭', '2단브릭', '4단브릭']) add(n, '#b9bfc6', pick(EQ_BRICKS, n))
for (const n of ['4면 돌기', '작은 기둥']) add(n, '#bdb49d', pick(EQ_JOINTS, n))
{ const o = eqStraightFrame(3), b = new Int16Array(o.tris.length); o.tris.forEach((v, i) => { b[i] = Math.round(v * 100) })
  D['주황 3칸 프레임'] = { c: '#f9731a', g: Buffer.from(b.buffer).toString('base64'), pegs: [], holes: o.holes.map((q, i) => ({ id: 'h' + (i + 1), pos: [q.x, 0, 0], dir: [0, 1, 0], len: 3.5, r: 2.1, through: true })) } }
add('파랑 판(소)', EQ_COLORS.파랑, pick(EQ_FRAMES, '파랑 판(소)'))

const tab = (id, title, m, mp, f, fh, text) => ({ id, title, m, mp, f, fh, text })
const hole = (n, test) => D[n].holes.find(test).id
const peg = (n, d) => D[n].pegs.find((p) => p.dir.every((v, k) => Math.abs(v - d[k]) < 0.1)).id
const mid = (n) => hole(n, (h) => Math.abs(h.pos[0]) < 0.1 && h.r > 1.8)
const TABS = [
  tab('frame', '브릭 돌기 + 프레임', '1단브릭', peg('1단브릭', [0, -1, 0]), '주황 3칸 프레임', mid('주황 3칸 프레임'), '브릭의 <b>둥근 돌기</b>를 프레임의 <b>둥근 구멍</b>에 눌러 끼워요.'),
  tab('plate', '브릭 돌기 + 판', '2단브릭', peg('2단브릭', [0, -1, 0]), '파랑 판(소)', D['파랑 판(소)'].holes[0].id, '판에도 같은 간격(13mm)의 구멍이 있어서 브릭 돌기가 두 개씩 들어가요.'),
  tab('brick', '브릭 돌기 + 브릭 구멍', '1단브릭', peg('1단브릭', [0, -1, 0]), '4단브릭', mid('4단브릭'), '브릭 <b>옆면의 구멍</b>에도 돌기를 끼울 수 있어요. 옆으로 뻗어 나가게 만들 때 써요.'),
  tab('pillar', '기둥 + 4면 돌기', '작은 기둥', peg('작은 기둥', [-1, 0, 0]), '4면 돌기', '' + D['4면 돌기'].holes[0].id, '기둥 끝의 돌기를 4면 돌기의 가운데 구멍에 끼워 길게 이어요.'),
]

// 홈 결합(안경다리, 사용자 2026-12-05): 자세는 6차시(eqk06.py) 8번과 같다 — 다리 h9 = 초록 h2 + (6.5, 0, -4.3), 다리 x축 (0,.707,.707)·y축 (1,0,0)
add('초록 긴홈 프레임', EQ_COLORS.초록, pick(EQ_FRAMES, '초록 긴홈 프레임'))
add('노랑 꺾임 프레임(긴)', EQ_COLORS.노랑, pick(EQ_FRAMES, '노랑 꺾임 프레임(긴)'))
{ const at = (n, id) => new Vector3(...D[n].holes.find((h) => h.id === id).pos)
  const c = Math.SQRT1_2, q = new Quaternion().setFromRotationMatrix(new Matrix4().makeBasis(new Vector3(0, c, c), new Vector3(1, 0, 0), new Vector3(0, c, -c)))
  const off = new Vector3(6.5, 0, -4.3), g = at('초록 긴홈 프레임', 'h2').negate()
  const leg = off.clone().sub(at('노랑 꺾임 프레임(긴)', 'h9').applyQuaternion(q))
  TABS.push({ id: 'temple', title: '홈 결합 (안경다리)', nocut: true, cam: [8, 140], stack: [
    ['초록 긴홈 프레임', null, 0, 0, 0, false, 0, g.toArray()],
    ['노랑 꺾임 프레임(긴)', null, 0, [0, 0, -1], 45, false, 0, leg.toArray(), q.toArray()]],
    text: '안경다리는 구멍에 끼우지 않아요. 노랑 꺾임 프레임(긴)의 <b>앞끝 홈</b>을 초록 긴홈 프레임의 <b>끝 둥근 부분 바로 뒤 홈</b>에 물려요.',
    info: '홈과 홈이 맞물리는 결합(연결점 없음) · 물리는 깊이와 각도는 교재 6차시 완성 사진으로 추정' }) }

let html = fs.readFileSync('public/joint-principle-colo.html', 'utf-8')
const swap = (re, to) => { if (!re.test(html)) throw new Error('틀에서 못 찾음: ' + re); html = html.replace(re, () => to) }
swap(/<title>[^<]*<\/title>/, '<title>EQ로봇 결합 원리</title>')
swap(/\/\/ 부품 DB\(ivs_part_catalog\)[^\n]*/, '// EQ로봇 부품 모양·연결점(app/lib/eq-*-shapes.js) — scripts/make-eq-joint-principle.mjs 가 만든 파일, 직접 고치지 않는다.')
swap(/^const D=.*$/m, 'const D=' + JSON.stringify(D) + ';')
swap(/^const TABS=\[\{.*$/m, 'const TABS=' + JSON.stringify(TABS) + ';')
// EQ 는 구멍이 깊어도(브릭 12.8) 돌기가 구멍 입구에 앉는다
swap(/const H=V3\(hl\.pos\);if\(top\)H\.addScaledVector\(e,hl\.len\);/, 'const H=V3(hl.pos).addScaledVector(e,(hl.len-pg.len)/2);')
swap(/돌기는 지름 10mm예요[^<]*/, '돌기는 지름 4mm, 구멍은 지름 4.2mm예요(치수는 교재 사진으로 추정).')
fs.writeFileSync('public/joint-principle-eq.html', html)
console.log('public/joint-principle-eq.html', Math.round(html.length / 1024), 'KB, 부품', Object.keys(D).length, '탭', TABS.length)
