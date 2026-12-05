// EQ로봇 결합원리 화면(public/joint-principle-eq.html)을 만든다: 콜로지칼 결합원리 화면을 틀로 쓰고 부품 데이터(D)·탭(TABS)만 EQ 것으로 바꾼다.
//   node scripts/make-eq-joint-principle.mjs
import fs from 'node:fs'
import Module from 'manifold-3d'
import { Vector3, Quaternion, Matrix4 } from 'three'
import { EQ_FRAMES, EQ_COLORS, buildEqFrame } from '../app/lib/eq-frame-shapes.js'
import { eqStraightFrame } from '../app/lib/eq-frame-mesh.js'
import { EQ_BRICKS } from '../app/lib/eq-brick-shapes.js'
import { EQ_JOINTS } from '../app/lib/eq-joint-shapes.js'
import { EQ_AXLES, EQ_RUBBER } from '../app/lib/eq-axle-shapes.js'
import { EQ_WHEELS } from '../app/lib/eq-wheel-shapes.js'
import { EQ_TOOLS } from '../app/lib/eq-tool-shapes.js'
import { EQ_MOTORS, eqDcMotorWithHub } from '../app/lib/eq-motor-shapes.js'
import { EQ_RED_PLATES, EQ_RED } from '../app/lib/eq-red-shapes.js'

const w = await Module(); w.setup()
const D = {}
const add = (name, color, make) => {
  const o = buildEqFrame(w, make)
  const enc = (t) => { const b = new Int16Array(t.length); t.forEach((v, i) => { b[i] = Math.round(v * 100) }); return Buffer.from(b.buffer).toString('base64') }
  const b = new Int16Array(o.tris.length); o.tris.forEach((v, i) => { b[i] = Math.round(v * 100) })
  // 색이 다른 조각(바퀴 원판 등)도 같이 그린다 — 빼면 바퀴가 타이어만 보인다(사용자 2026-12-05)
  const p = o.paints.filter((q) => !q.name.endsWith('모서리선') && q.name !== '출력부').map((q) => ({ c: q.color, g: enc(q.tris) }))
  const hub = o.paints.find((q) => q.name === '출력부')   // 따로 도는 조각(DC모터 둥근 출력부)
  // 판처럼 위아래로 뚫린 구멍은 위(+y)에서 끼우는 모습을 보여 준다.
  // 막힌 구멍은 DB 방향이 구멍 안쪽이라 화면이 쓰는 바깥쪽(돌기가 오는 쪽)으로 뒤집는다 — 안 뒤집으면 모터축이 몸통을 뚫고 지나간다(사용자 2026-12-05)
  const out = (h) => (h.dir[1] < -0.9 ? { ...h, dir: [0, 1, 0] } : !h.through ? { ...h, dir: h.dir.map((v) => -v + 0) } : h)
  D[name] = { c: color, g: Buffer.from(b.buffer).toString('base64'), pegs: o.pegs, holes: o.holes.map(out), ...(p.length ? { p } : {}), ...(hub ? { hub: { c: hub.color, g: enc(hub.tris) } } : {}) }
}
const pick = (list, name) => list.find((x) => x[0] === name).find((v, i) => i && typeof v === 'function')
for (const n of ['1단브릭', '2단브릭', '4단브릭']) add(n, '#b9bfc6', pick(EQ_BRICKS, n))
for (const n of ['4면 돌기', '작은 기둥']) add(n, '#bdb49d', pick(EQ_JOINTS, n))
{ const o = eqStraightFrame(3), b = new Int16Array(o.tris.length); o.tris.forEach((v, i) => { b[i] = Math.round(v * 100) })
  D['1×3 프레임'] = { c: '#f9731a', g: Buffer.from(b.buffer).toString('base64'), pegs: [], holes: o.holes.map((q, i) => ({ id: 'h' + (i + 1), pos: [q.x, 0, 0], dir: [0, 1, 0], len: 3.5, r: 2.1, through: true })) } }
add('2×5 프레임', EQ_COLORS.파랑, pick(EQ_FRAMES, '2×5 프레임'))

const tab = (id, title, m, mp, f, fh, text) => ({ id, title, m, mp, f, fh, text })
const hole = (n, test) => D[n].holes.find(test).id
const peg = (n, d) => D[n].pegs.find((p) => p.dir.every((v, k) => Math.abs(v - d[k]) < 0.1)).id
const mid = (n) => hole(n, (h) => Math.abs(h.pos[0]) < 0.1 && h.r > 1.8)
const TABS = [
  tab('frame', '브릭 돌기 + 프레임', '1단브릭', peg('1단브릭', [0, -1, 0]), '1×3 프레임', mid('1×3 프레임'), '브릭의 <b>둥근 돌기</b>를 프레임의 <b>둥근 구멍</b>에 눌러 끼워요.'),
  tab('plate', '브릭 돌기 + 판', '2단브릭', peg('2단브릭', [0, -1, 0]), '2×5 프레임', D['2×5 프레임'].holes[0].id, '판에도 같은 간격(13mm)의 구멍이 있어서 브릭 돌기가 두 개씩 들어가요.'),
  tab('brick', '브릭 돌기 + 브릭 구멍', '1단브릭', peg('1단브릭', [0, -1, 0]), '4단브릭', mid('4단브릭'), '브릭 <b>옆면의 구멍</b>에도 돌기를 끼울 수 있어요. 옆으로 뻗어 나가게 만들 때 써요.'),
  tab('pillar', '기둥 + 4면 돌기', '작은 기둥', peg('작은 기둥', [-1, 0, 0]), '4면 돌기', '' + D['4면 돌기'].holes[0].id, '기둥 끝의 돌기를 4면 돌기의 가운데 구멍에 끼워 길게 이어요.'),
]

// 홈 결합(안경다리, 사용자 2026-12-05): 자세는 6차시(eqk06.py) 8번과 같다 — 다리 h9 = 초록 h2 + (6.5, 0, -4.3), 다리 x축 (0,.707,.707)·y축 (1,0,0)
add('1×7 서보링크 프레임', EQ_COLORS.초록, pick(EQ_FRAMES, '1×7 서보링크 프레임'))
add('1×9 굴절 프레임', EQ_COLORS.노랑, pick(EQ_FRAMES, '1×9 굴절 프레임'))
{ const at = (n, id) => new Vector3(...D[n].holes.find((h) => h.id === id).pos)
  const c = Math.SQRT1_2, q = new Quaternion().setFromRotationMatrix(new Matrix4().makeBasis(new Vector3(0, c, c), new Vector3(1, 0, 0), new Vector3(0, c, -c)))
  const off = new Vector3(6.5, 0, -4.3), g = at('1×7 서보링크 프레임', 'h2').negate()
  const leg = off.clone().sub(at('1×9 굴절 프레임', 'h9').applyQuaternion(q))
  TABS.push({ id: 'temple', title: '홈 결합 (안경다리)', nocut: true, cam: [8, 140], stack: [
    ['1×7 서보링크 프레임', null, 0, 0, 0, false, 0, g.toArray()],
    ['1×9 굴절 프레임', null, 0, [0, 0, -1], 45, false, 0, leg.toArray(), q.toArray()]],
    text: '안경다리는 구멍에 끼우지 않아요. 1×9 굴절 프레임의 <b>앞끝 홈</b>을 1×7 서보링크 프레임의 <b>끝 둥근 부분 바로 뒤 홈</b>에 물려요.',
    info: '홈과 홈이 맞물리는 결합(연결점 없음) · 물리는 깊이와 각도는 교재 6차시 완성 사진으로 추정' }) }

// 축·볼트·핀·기둥·모터 결합(사용자 2026-12-05 "결합원리에 꼭 들어가야 하는 것"): 돌기 지름과 구멍 지름의 차(틈)를 글에 같이 적어 규격이 안 맞으면 ⚠ 로 보인다
{ const lib = { ...Object.fromEntries([...EQ_AXLES, ...EQ_RUBBER, ...EQ_WHEELS, ...EQ_TOOLS, ...EQ_JOINTS, ...EQ_MOTORS, ...EQ_RED_PLATES].map((x) => [x[0], x])) }
  const need = (n) => { if (D[n]) return; const x = lib[n]; add(n, x.find((v) => v && v.hex)?.hex || (n.startsWith('빨강') ? EQ_RED.color : '#9aa0a6'), x.find((v, i) => i && typeof v === 'function')) }
  const near = (n, r) => D[n].holes.filter((h) => Math.abs(h.r - r) < 0.03).sort((a, b) => Math.hypot(...a.pos) - Math.hypot(...b.pos))[0].id
  const sub = (id, name, m, f, fh, text, tight, warn) => {
    need(m); need(f); const pg = D[m].pegs[0], hl = D[f].holes.find((h) => h.id === fh), gap = +(hl.r - pg.r).toFixed(2)
    const fit = gap < 0 && tight ? `구멍(지름 ${hl.r * 2})이 축(지름 ${pg.r * 2})보다 조금 작아 꽉 끼워져요 — 일부러 작게 만든 것(멈춤용).` : gap < 0 ? `⚠ 돌기(지름 ${pg.r * 2})가 구멍(지름 ${hl.r * 2})보다 ${(-gap * 2).toFixed(1)}mm 굵어요 — 규격이 안 맞아요.` : `돌기 지름 ${pg.r * 2} · 구멍 지름 ${hl.r * 2} (한쪽 틈 ${gap}mm)`
    // 들어갈 수 없는 결합(돌기가 굵거나 구멍 모양이 다름)은 돌기를 구멍 입구에서 멈춘다 — 파고들어 보이면 물리법칙을 어긴다(사용자 2026-12-05)
    const blocked = (gap < 0 && !tight) || !!warn
    return { id, name, title: name, m, mp: pg.id, f, fh, text: text + '<br><small>' + (warn ? '⚠ ' + warn : fit) + (blocked ? ' 그래서 입구에서 멈춰요.' : '') + '</small>', ...(blocked ? { stopAt: pg.len } : {}) }
  }
  add('DC모터', '#555c66', eqDcMotorWithHub)
  for (const n of ['25mm 축(소)', '1구 부싱', '중간바퀴', '큰기어', '고무링', '축 연결 부싱', '25mm 부싱축', 'DC모터', 'DC 모터 축', 'M4×8볼트(소)', 'M4너트', '2×3판', '3mm 스페이서(소)', '프레임 연결핀', '작은 기둥', '기둥연결부']) need(n)
  TABS.push({ id: 'axle', title: '축 결합', subs: [
    sub('bush', '① 축 + 부싱', '25mm 축(소)', '1구 부싱', near('1구 부싱', 2.05), '십자 <b>축</b>을 <b>부싱</b>의 십자 구멍에 끼워요. 축이 빠지지 않게 막아 줘요.'),
    sub('wheel', '② 축 + 바퀴', '25mm 축(소)', '중간바퀴', near('중간바퀴', 2.05), '바퀴 <b>가운데 십자 구멍</b>에 축을 끼우면 축과 바퀴가 같이 돌아요.'),
    sub('gear', '③ 축 + 기어', '25mm 축(소)', '큰기어', near('큰기어', 2.05), '기어도 <b>가운데 십자 구멍</b>에 축을 끼워요. 큰기어 30이·작은기어 10이.'),
    sub('frame', '④ 25mm 부싱축 + 프레임', '25mm 부싱축', '1×3 프레임', mid('1×3 프레임'), '<b>25mm 부싱축</b>은 프레임의 <b>둥근 구멍</b>에 꿰어요. 구멍이 둥글어서 축이 그 안에서 돌아요.'),
    sub('ring', '⑤ 축 + 고무링', '25mm 축(소)', '고무링', near('고무링', 1.9), '<b>고무링</b>은 구멍이 축보다 조금 작아서 꽉 끼워져 멈춤 역할을 해요.', true),
    sub('coupler', '⑥ 축 + 축 연결 부싱', '25mm 축(소)', '축 연결 부싱', near('축 연결 부싱', 2.05), '<b>축 연결 부싱</b> 양쪽에 축을 끼우면 두 축이 하나처럼 길게 이어져요.'),
    { ...sub('motor', '⑦ 모터축 + DC모터', 'DC 모터 축', 'DC모터', near('DC모터', 2.05), '<b>DC 모터 축</b>을 모터의 <b>십자 구멍</b>에 끼우면 모터가 축을 돌려요. 끼운 뒤 <b>돌리기</b>로 둥근 출력부와 축이 같이 도는 걸 보세요.'), spin: true },
  ] })
  TABS.push({ id: 'bolt', title: '볼트·핀 결합', subs: [
    { ...sub('nut', '① 볼트 + M4너트', 'M4×8볼트(소)', 'M4너트', near('M4너트', 2), '<b>볼트</b>를 판 구멍에 꿰고 반대쪽에서 <b>M4너트</b>를 돌려 조여요. 나사산에 물리면 돌면서 들어가요.'), screw: 1.4 },
    sub('red', '② 볼트 + 빨강 판', 'M4×8볼트(소)', '2×3판', near('2×3판', 2.1), '빨강 판은 브릭 돌기 대신 <b>볼트</b>로 고정해요.'),
    sub('spacer', '③ 볼트 + 스페이서', 'M4×8볼트(소)', '3mm 스페이서(소)', near('3mm 스페이서(소)', 2.2), '<b>스페이서</b>는 볼트에 꿰어 두 부품 사이를 띄워요.'),
    { ...sub('screw', '④ 볼트 + 브릭 끝 나사구멍', 'M4×8볼트(소)', '1단브릭', near('1단브릭', 2), '브릭 양 끝의 <b>나사 구멍</b>에 볼트를 돌려 조여요. 나사 구멍 지름은 볼트와 같은 4mm예요. M4×8볼트(소)는 8mm, 나사 구멍은 4.2mm 깊이라 바닥에서 멈추고 3.8mm가 밖에 남아요 — 프레임(3.5mm)을 사이에 끼우면 0.3mm가 모자라요(⚠ 실물 확인).'), screw: 1.4, stopAt: 8 - 4.2, screwLen: 4.2 },
    sub('pin', '⑤ 프레임 연결핀 + 프레임', '프레임 연결핀', '1×3 프레임', mid('1×3 프레임'), '<b>프레임 연결핀</b>으로 프레임 두 장을 겹쳐 이어요.'),
  ] })
  TABS.push({ id: 'post', title: '기둥·모터 돌기', subs: [
    sub('sleeve', '① 기둥 + 기둥연결부', '작은 기둥', '기둥연결부', near('기둥연결부', 2.1), '<b>기둥연결부</b>의 둥근 구멍에 기둥 끝 돌기를 양쪽에서 끼워 기둥 두 개를 길게 이어요.'),
    sub('mplate', '② 모터 돌기 + 판', 'DC모터', '2×5 프레임', D['2×5 프레임'].holes[0].id, '모터 몸통의 <b>둥근 돌기</b>도 브릭 돌기처럼 판 구멍에 끼워요.'),
  ] }) }

let html = fs.readFileSync('public/joint-principle-colo.html', 'utf-8')
const swap = (re, to) => { if (!re.test(html)) throw new Error('틀에서 못 찾음: ' + re); html = html.replace(re, () => to) }
swap(/<title>[^<]*<\/title>/, '<title>EQ로봇 결합 원리</title>')
swap(/\/\/ 부품 DB\(ivs_part_catalog\)[^\n]*/, '// EQ로봇 부품 모양·연결점(app/lib/eq-*-shapes.js) — scripts/make-eq-joint-principle.mjs 가 만든 파일, 직접 고치지 않는다.')
swap(/^const D=.*$/m, 'const D=' + JSON.stringify(D) + ';')
swap(/^const TABS=\[\{.*$/m, 'const TABS=' + JSON.stringify(TABS) + ';')
// 색이 다른 조각(D[이름].p)을 몸통에 붙여 그린다
if (!/function meshOf\(name\)\{.*?return m;\}/.test(html)) throw new Error('틀에서 못 찾음: meshOf')
html = html.replace(/(function meshOf\(name\)\{.*?)return m;\}/, (_, a) => a + "(d.p||[]).forEach(q=>{const pg=geo(q.g),pm=new THREE.Mesh(pg,new THREE.MeshLambertMaterial({color:q.c,flatShading:true,side:THREE.DoubleSide}));pm.add(new THREE.LineSegments(new THREE.EdgesGeometry(pg,35),new THREE.LineBasicMaterial({color:0x222222,transparent:true,opacity:.35})));m.add(pm);});return m;}")
// 따로 도는 조각(D[이름].hub)과 '돌리기'(tab.spin): 결합한 뒤 출력부와 끼운 축이 구멍 축을 중심으로 같이 돈다 — 기어 탭의 돌리기 줄(sl2)을 같이 쓴다
html = html.replace(/(function meshOf\(name\)\{.*?)return m;\}/, (_, a) => a + "if(d.hub){const hg=geo(d.hub.g),hm=new THREE.Mesh(hg,new THREE.MeshLambertMaterial({color:d.hub.c,flatShading:true,side:THREE.DoubleSide}));hm.add(new THREE.LineSegments(new THREE.EdgesGeometry(hg,35),new THREE.LineBasicMaterial({color:0x222222,transparent:true,opacity:.35})));hm.userData.hub=1;m.add(hm);}return m;}")
swap(/let gearSet=null,gearA=0,gearSpin=false;/, 'let gearSet=null,gearA=0,gearSpin=false,spinSet=null;')
swap(/function build\(tab\)\{\n  gearSet=null;/, 'function build(tab){\n  gearSet=null;spinSet=null;')
swap(/\$\('row2'\)\.style\.display=tab\.fold\|\|tab\.gears\?'flex':'none';/, "$('row2').style.display=tab.fold||tab.gears||tab.spin?'flex':'none';")
swap(/\{const g=!!tab\.gears,s2=\$\('sl2'\);[^\n]*?\}\$\('la'\)/, "{const g=!!tab.gears,sp=!!tab.spin,s2=$('sl2');s2.max=g?1080:sp?720:90;s2.step=g||sp?1:15;s2.value=0;$('t2').textContent=g||sp?'돌리기':'접기·펴기';$('a2').textContent=g||sp?'처음':'펴기';$('b2').textContent=sp?'2바퀴':g?(tab.gears[0][3]?'3바퀴':'큰기어 1바퀴'):'접기';}$('la')")
swap(/movers=\[\{m:mov,base:mov\.position\.clone\(\),e:e\.clone\(\),d:60\}\];/, "movers=[{m:mov,base:mov.position.clone(),e:e.clone(),d:60}];if(tab.spin){const hub=fix.children.find(c=>c.userData.hub);spinSet={C:V3(hl.pos),ax:V3(hl.dir).normalize(),objs:[{m:hub,p0:hub.position.clone(),q0:hub.quaternion.clone()},{m:mov,q0:mov.quaternion.clone()}]};}")
swap(/turnGears\(\);\$\('play2'\)/, "turnGears();$('play2')")
html = html.replace(/(if\(gearSet\)\{const on=g<=0,s2=\$\('sl2'\);)/, "if(spinSet){const on=g<=0,s2=$('sl2');s2.disabled=!on;if(!on){s2.value=0;gearSpin=false;}const a=+s2.value*Math.PI/180,qa=new THREE.Quaternion().setFromAxisAngle(spinSet.ax,a);spinSet.objs.forEach(o=>{o.m.position.copy((o.p0||o.m.position).clone().sub(spinSet.C).applyAxisAngle(spinSet.ax,a).add(spinSet.C));o.m.quaternion.copy(qa.clone().multiply(o.q0));});$('play2').textContent=gearSpin?'■ 멈춤':'▶ 돌리기';$('ang').textContent=on?'출력부 '+(+s2.value/360).toFixed(1)+'바퀴':'먼저 결합해야 돌릴 수 있어요';}$1")
swap(/function play2\(\)\{if\(gearSet\)\{/, 'function play2(){if(gearSet||spinSet){')
swap(/if\(gearSet&&gearSpin\)\{\$\('sl2'\)\.value=\(\+\$\('sl2'\)\.value\+2\)%1080;apply\(\);\}/, "if((gearSet||spinSet)&&gearSpin){const s2=$('sl2');s2.value=(+s2.value+2)%(+s2.max);apply();}")
// 볼트 조이기(tab.screw = 나사 간격 mm, 사용자 2026-12-05 "볼트는 돌아가면서 결합"): 나사산이 물린 뒤(남은 거리 < 돌기 길이) 간격만큼 들어갈 때 한 바퀴씩 돈다(오른나사)
swap(/if\(tab\.spin\)\{const hub=/, "if(tab.stopAt){mov.position.addScaledVector(e,tab.stopAt);movers[0].base.copy(mov.position);}if(tab.screw)Object.assign(movers[0],{screw:tab.screw,q0:Q.clone(),L:tab.screwLen||pg.len});if(tab.spin){const hub=")
swap(/if\(o\.spin\)o\.m\.rotation\.y=o\.d\*g\*\(o\.k\|\|0\.5\);\}\);if\(spinSet\)/, "if(o.spin)o.m.rotation.y=o.d*g*(o.k||0.5);if(o.screw){const a=(o.L-Math.min(o.d*g,o.L))/o.screw*2*Math.PI;o.m.quaternion.copy(new THREE.Quaternion().setFromAxisAngle(o.e.clone().negate(),a).multiply(o.q0));}});if(spinSet)")
// EQ 는 구멍이 깊어도(브릭 12.8) 돌기가 구멍 입구에 앉는다
swap(/const H=V3\(hl\.pos\);if\(top\)H\.addScaledVector\(e,hl\.len\);/, 'const H=V3(hl.pos).addScaledVector(e,(hl.len-pg.len)/2);')
swap(/돌기는 지름 10mm예요[^<]*/, '돌기는 지름 4mm, 구멍은 지름 4.2mm예요(치수는 교재 사진으로 추정).')
fs.writeFileSync('public/joint-principle-eq.html', html)
console.log('public/joint-principle-eq.html', Math.round(html.length / 1024), 'KB, 부품', Object.keys(D).length, '탭', TABS.length)
