// 프로보 테크닉 전용 사본 — check_local.js 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
// usage: node check_local_technic.js asm.json   (cwd 에 conn_technic.json·dims_technic.json — python partlib_technic.py 로 만든다)
// 화면·validate_assembly 와 같은 public/design-mates.js · design-collision.js 로 단계별 정밀 검사 + 몸통 겹침을 돌린다.
const fs=require('fs'),path=require('path');
global.window={};
const pub=path.join(__dirname,'..','..','public');
eval(fs.readFileSync(path.join(pub,'design-mates.js'),'utf8'));
eval(fs.readFileSync(path.join(pub,'design-collision.js'),'utf8'));
const conn=JSON.parse(fs.readFileSync('conn_technic.json','utf8')), dims=JSON.parse(fs.readFileSync('dims_technic.json','utf8'));
const asm=JSON.parse(fs.readFileSync(process.argv[2],'utf8')), steps=asm.steps;
const ORIGMOVE=new Set();steps.forEach((s,k)=>(s.parts||[]).forEach((pt,i)=>{if(pt.move||pt.moves)ORIGMOVE.add((k+1)+':'+i);}));   // moveMade 합치기 전, 부품 자체에 적힌 move(visAt 가 씀)
// 큐보가 아닌 브랜드는 같은 이름 부품(큰기어·DC모터 …)의 크기·연결점이 다르다 → 조립도 옆 _entry.js 의 category 로 브랜드 파일(conn_brand_<브랜드>.json)을 덮어쓴다(partlib.use_brand 와 같게, 2026-12-05 EQ 큰기어를 큐보 46mm 로 재던 오탐)
{const ef=process.argv[2].replace(/_asm\.json$/,'_entry.js'), cat=fs.existsSync(ef)&&(fs.readFileSync(ef,'utf8').match(/category:\s*'([^']+)'/)||[])[1];
 const bp=cat&&path.join(__dirname,'conn_brand_'+cat.replace(/ /g,'_')+'.json'), own=cat&&fs.existsSync(bp)&&JSON.parse(fs.readFileSync(bp,'utf8'));
 for(const [n,v] of Object.entries(own||{})){conn[n]={pegs:v.pegs,holes:v.holes};dims[n]=v.size;}}
// moveMade(✓ 한 앞 번호 부품을 나중 번호가 옮김 — asmlib Step.move_made): public/design-assemblies.js 끝의 합치기 코드와 같이 part.move 로 합친다
window.IVS_moveAt=function(pt,step){const ms=pt.moves;if(!ms)return(pt.move&&pt.move.at<=step)?pt.move:null;let best=null;for(const m of ms)if(m.at<=step&&(!best||m.at>=best.at))best=m;return best;};window.IVS_moveIs=function(pt,step){const ms=pt.moves||(pt.move?[pt.move]:[]);return ms.some(m=>m&&m.at===step);};
steps.forEach((s,k)=>{const mm=s.moveMade;if(!mm)return;Object.keys(mm).forEach(key=>{const q=key.split(':'),st=steps[+q[0]-1],pt=st&&(st.parts||[])[+q[1]];if(!pt)return;const e=Object.assign({},mm[key],{at:k+1});if(e.moveGroup!==undefined){pt.moveGroup=e.moveGroup;delete e.moveGroup;}pt.moves=pt.moves||(pt.move?[pt.move]:[]);pt.moves.push(e);pt.moves.sort((x,y)=>x.at-y.at);pt.move=pt.moves[pt.moves.length-1];});});
const issues=window.IVS_MATES.checkSteps(steps,conn);
console.log('단계별 정밀 검사 문제:',issues.length); issues.forEach(i=>console.log('  ',i));
const C=window.IVS_COLLISION,M=window.IVS_MATES;
C.setHoles(conn);   // 리벳·너트·볼트·축은 상대 부품 구멍을 지나는 겹침만 뺀다(design-collision.js pinThroughHole)
function quat(r){const m=M.matFromEuler(r);const t=m[0][0]+m[1][1]+m[2][2];let w,x,y,z;
 if(t>0){const s=Math.sqrt(t+1)*2;w=s/4;x=(m[2][1]-m[1][2])/s;y=(m[0][2]-m[2][0])/s;z=(m[1][0]-m[0][1])/s;}
 else if(m[0][0]>m[1][1]&&m[0][0]>m[2][2]){const s=Math.sqrt(1+m[0][0]-m[1][1]-m[2][2])*2;w=(m[2][1]-m[1][2])/s;x=s/4;y=(m[0][1]+m[1][0])/s;z=(m[0][2]+m[2][0])/s;}
 else if(m[1][1]>m[2][2]){const s=Math.sqrt(1+m[1][1]-m[0][0]-m[2][2])*2;w=(m[0][2]-m[2][0])/s;x=(m[0][1]+m[1][0])/s;y=s/4;z=(m[1][2]+m[2][1])/s;}
 else{const s=Math.sqrt(1+m[2][2]-m[0][0]-m[1][1])*2;w=(m[1][0]-m[0][1])/s;x=(m[0][2]+m[2][0])/s;y=(m[1][2]+m[2][1])/s;z=s/4;}
 return {x,y,z,w};}
const all=[];steps.forEach((s,k)=>(s.parts||[]).forEach((pt,i)=>all.push({k:k+1,i,pt})));
const MM={}; steps.forEach((s)=>Object.entries(s.moveMade||{}).forEach(([k,e])=>{MM[k]=e;}));   // moveMade: 앞 번호 부품을 뒤 번호에서 옮긴 자세(마지막 것)
const fin=(pt,k,i)=>{ const me=MM[k+':'+i]; if(me&&me.p) return {p:me.p,r:me.r||pt.r||[0,0,0]}; const mv=pt.move; if(!mv) return {p:pt.p,r:pt.r||[0,0,0]}; return {p:mv.p||pt.p.map((v,k)=>v+mv.by[k]), r:mv.r||pt.r||[0,0,0]}; }; // 옮겨 붙는 부품은 마지막 자세(제자리)로 겹침을 본다
// 프로보 테크닉 L 브라켓·DC모터(귀 달린 몸통)는 외곽 상자가 빈 곳까지 감싼다 — 판·날개·귀로 쪼갠다(부품 로컬 [중심, 반치수], scripts/make-metasky-parts.mjs 모양, 2026-12-23)
// 135브라켓 45° 날개 상자는 꺾이는 쪽 끝을 1.6mm 짧게 — 실제 철판의 둥근 꺾임(각진 상자는 39브라켓 날개 끝과 0.4mm 겹쳐 보인다)
const META_BOXES={'11프레임':[[[0,0,0],[29,1,2.5]],[[0,0,0],[27.5,1,4]]],'L탭2X3':[[[0,-14,0],[9.5,0.5,4.5]],[[9,0,0],[0.5,14.5,4.5]]],'CPU보드':[[[0,-4,0],[38,1,29]],[[0,1,0],[30,4,29]]],'8볼트':[[[0,-0.6,0],[1.5,4,1.5]],[[0,4,0],[2.5,0.6,2.5]]],'135브라켓': [[[6.72, -6.57, 0], [9.5, 0.5, 4.5]], [[-9.71, 0.57, 0], [8.7, 0.5, 4.5], 135]],'22브라켓':[[[0,-9,0],[9.5,0.5,4.5]],[[9,0,0],[0.5,9.5,4.5]]],'DC모터':[[[0,-1.5,0],[18.5,17,10]],[[25,7,0],[3.5,1.5,10]],[[-25,7,0],[3.5,1.5,10]]],'39브라켓': [[[0, -4, 0], [9.5, 0.5, 9.5]], [[9, 0, 0], [0.5, 4.5, 9.5]]]};
META_BOXES['DC모터(R-120)']=META_BOXES['DC모터'];
// coreBoxes 가 모르는 테크닉 이름은 null 이라 겹침 검사에서 통째로 빠졌다(2026-12-24) — 아래 이름은 여기 상자로 본다. 휠 = 타이어까지 지름 43.8 원판 하나(타이어는 따로 재지 않는다).
META_BOXES['휠']=[[[0,0,0],[21.9,5,21.9],0,21.9]];
META_BOXES['L2X2']=[[[0,-9,0],[9.5,0.5,4.5]],[[9,0,0],[0.5,9.5,4.5]]];
const OWN=new Set(['DC모터(R-120)','휠','L2X2']);
const boxesOf=(n)=>{const b=C.coreBoxes(n,dims[n]||[0,0,0]),m=META_BOXES[n];return m&&(b||OWN.has(n))?m.map(([c,h,rz,rd])=>Object.assign({},b&&b[0],{c,h,rz},rd?{rd}:{})):b;};
const items=all.map(a=>{const f=fin(a.pt,a.k,a.i);return {a,boxes:boxesOf(a.pt.n),q:quat(f.r),pos:{x:f.p[0],y:f.p[1],z:f.p[2]}};});
const MMslot={}; steps.forEach((s)=>Object.keys(s.moveMade||{}).forEach(k=>{MMslot[k]=s.slot;}));
const isMoved=(a)=>{const own=steps[a.k-1].slot;const ms=MMslot[a.k+':'+a.i];return ms!=null&&own!=null&&ms!==own;};   // 다른 창고에서 합치기로 옮겨진 부품만
const hasMove=(a)=>!!(a.pt.move||a.pt.moves);   // pt.move 로 합쳐 옮겨지는 부품은 마지막 자세가 공통 좌표다 — 둘 다 그렇다면 창고가 달라도 비교한다(2026-11-13 롤링봇: 팔 315프레임↔세운 판 0.6mm 겹침을 칩이 놓침)
const sameSlotOrMoved=(A,B)=>{const sa=steps[A.a.k-1].slot,sb=steps[B.a.k-1].slot;if(sa==null||sb==null||sa===sb)return true;return isMoved(A.a)||isMoved(B.a)||(hasMove(A.a)&&hasMove(B.a));};
// s번 화면에 부품이 실제로 보이나(2026-12-09 battlebike 17번: 숨긴 앞 창고 몸(2·4·5번)을 17번에 옮겨 온 16번 부품과 같은 좌표로 재던 오탐). 보이지 않는 조건 = 만들기 전·그 번호 hideMade(번호 또는 번호:순서)·hideAt·합치기(moveMade)로 따로 간 다른 창고. pt.move 로 옮겨 붙는 부품은 창고를 가리지 않는다(롤링봇 예외와 같게).
const visAt=(a,s)=>{if(a.k>s)return false;const st=steps[s-1],hm=st.hideMade||{};
 if(Object.prototype.hasOwnProperty.call(hm,String(a.k))||Object.prototype.hasOwnProperty.call(hm,a.k+':'+a.i))return false;
 const ha=a.pt.hideAt;if(ha!=null&&(Array.isArray(ha)?ha.map(Number).includes(s):Number(ha)<=s))return false;
 if(ORIGMOVE.has(a.k+':'+a.i))return true;
 let es=steps[a.k-1].slot;const sd=a.pt.side;if(sd&&sd.until&&s>=sd.until&&steps[sd.until-1])es=steps[sd.until-1].slot;   // 따로 만들다 합쳐지는(side.until) 부품은 합쳐진 뒤 그 번호의 창고에 있다
 for(let j=a.k+1;j<=s;j++)if((steps[j-1].moveMade||{})[a.k+':'+a.i])es=steps[j-1].slot;
 return es==null||st.slot==null||es===st.slot;};
const coVisible=(A,B)=>{for(let s=Math.max(A.a.k,B.a.k);s<=steps.length;s++)if(visAt(A.a,s)&&visAt(B.a,s))return true;return false;};
let n=0;
for(let i=0;i<items.length;i++)for(let j=i+1;j<items.length;j++){const A=items[i],B=items[j];if(!A.boxes||!B.boxes)continue;
 if(!coVisible(A,B))continue;   // 어느 번호 화면에서도 둘이 함께 보이지 않으면 같은 공간이 아니다
 if(sameSlotOrMoved(A,B)===false)continue;   // 다른 창고(slot)에서 원점에 따로 만든 부품끼리는 합치기(moveMade) 전엔 같은 공간이 아니다(2026-11-08 로봇팽이 29번: 팽이 부시↔손잡이 15프레임 오탐)
 const inf=C.boxesOverlapInfo?C.boxesOverlapInfo(A.boxes,A.pos,A.q,B.boxes,B.pos,B.q,0.05):(C.boxesOverlap(A.boxes,A.pos,A.q,B.boxes,B.pos,B.q,0.05)?{}:null);
 if(inf){n++;if(n<=40){const r1=(v)=>Math.round(v*10)/10;console.log('  겹침',A.a.k+'.'+A.a.i,A.a.pt.n,'<>',B.a.k+'.'+B.a.i,B.a.pt.n);
  if(inf.depth!=null)console.log('  겹침상세',A.a.k+'.'+A.a.i,B.a.k+'.'+B.a.i,'깊이='+r1(inf.depth),'위치='+inf.at.map(r1).join(','),'A중심='+[A.pos.x,A.pos.y,A.pos.z].map(r1).join(','),'B중심='+[B.pos.x,B.pos.y,B.pos.z].map(r1).join(','),'A상자='+inf.ia,'B상자='+inf.ib);}}}
// 화면이 번호마다 그리는 자세(poseAt — 세우기·기울이기)로도 잰다(사용자 지시 2026-11-18 "기울기 도구와 기준을 맞춰": 화면 검사기(bridge.xray)는 번호별 poseAt 자세로 재서 16번 135도 프레임↔14번 조립품 1.1mm 겹침을 보는데 이 검사는 처음 놓인 자세만 봐서 0건이었다). 같은 짝은 처음 보인 번호에서 한 번만 낸다.
{const seen=new Set();
 for(let s=1;s<=steps.length;s++){
  const drawn=items.map((it)=>{if(it.a.k>s)return null;const pa=it.a.pt.poseAt&&it.a.pt.poseAt[s];if(pa)return {a:it.a,boxes:it.boxes,q:quat(pa.r),pos:{x:pa.p[0],y:pa.p[1],z:pa.p[2]},pa:true};
   let me=null;for(let j=s;j>=it.a.k;j--){const e=(steps[j-1].moveMade||{})[it.a.k+':'+it.a.i];if(e&&e.p){me=e;break;}}   // s번 시점의 자세: 그 번호까지 옮겨진 마지막 자세(없으면 처음 놓인 자세) — 아직 합치기 전이면 따로 만든 자리 그대로
   return me?{a:it.a,boxes:it.boxes,q:quat(me.r||it.a.pt.r||[0,0,0]),pos:{x:me.p[0],y:me.p[1],z:me.p[2]}}:{a:it.a,boxes:it.boxes,q:quat(it.a.pt.r||[0,0,0]),pos:{x:it.a.pt.p[0],y:it.a.pt.p[1],z:it.a.pt.p[2]}};});
  if(!drawn.some((d)=>d&&d.pa))continue;
  for(let i=0;i<drawn.length;i++)for(let j=i+1;j<drawn.length;j++){const A=drawn[i],B=drawn[j];if(!A||!B||!A.boxes||!B.boxes)continue;if(!A.pa&&!B.pa)continue;
   const key=A.a.k+'.'+A.a.i+'|'+B.a.k+'.'+B.a.i;if(seen.has(key))continue;
   if(sameSlotOrMoved(A,B)===false)continue;
   if(!(visAt(A.a,s)&&visAt(B.a,s)))continue;   // s번 화면에 둘 다 보일 때만
   const inf=C.boxesOverlapInfo?C.boxesOverlapInfo(A.boxes,A.pos,A.q,B.boxes,B.pos,B.q,0.05):(C.boxesOverlap(A.boxes,A.pos,A.q,B.boxes,B.pos,B.q,0.05)?{}:null);
   if(inf){seen.add(key);n++;const r1=(v)=>Math.round(v*10)/10;console.log('  겹침',A.a.k+'.'+A.a.i,A.a.pt.n,'<>',B.a.k+'.'+B.a.i,B.a.pt.n);
    if(inf.depth!=null)console.log('  겹침상세',A.a.k+'.'+A.a.i,B.a.k+'.'+B.a.i,'깊이='+r1(inf.depth),'위치='+inf.at.map(r1).join(','),'A중심='+[A.pos.x,A.pos.y,A.pos.z].map(r1).join(','),'B중심='+[B.pos.x,B.pos.y,B.pos.z].map(r1).join(','),'A상자='+inf.ia,'B상자='+inf.ib,'(그리는 자세 '+s+'번)');}}}}
console.log('몸통 겹침:',n);
// 바닥 기준: 가장 낮은 부품 바닥
const cnt={};all.forEach(a=>cnt[a.pt.n]=(cnt[a.pt.n]||0)+1);console.log('부품 개수:',JSON.stringify(cnt));
// 단계별 검증 절차(design-verify.js): 띄우는 방향·바닥 기준·같은 자리 중복·교재 LIST·카메라 지정. 사용: node check_local_technic.js asm.json list.json [def.json]
if (process.argv[3]) {
  eval(fs.readFileSync(path.join(pub,'design-verify.js'),'utf8'));
  const list=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));
  const def=Object.assign({steps},process.argv[4]?JSON.parse(fs.readFileSync(process.argv[4],'utf8')):{});
  const v=window.IVS_VERIFY.verify(def,conn,dims,{list});
  console.log('단계별 검증 절차 문제:',v.issues.length); v.issues.forEach(i=>console.log('  ',i));
  if (process.env.REPORT) v.report.forEach(l=>console.log(l));
}
// ── 안내 화살표 검사: 앞 단계 부품과 결합하는 새 부품은 그 단계에 안내점(marks, 옆자리에서 합칠 땐 settleMarks, 옮길 땐 move.marks)이 있어야 한다
// (화면의 "끌면 화살표가 따라가는" 기능은 이 값을 쓴다 — 값이 없으면 화살표가 안 나온다. 3륜바이크 14단계 브라켓에서 빠뜨린 실수를 잡는다)
{
  const stepsAll = steps, miss = [];
  const keyOf = (k, i, n) => `${k}.${i} ${n}`;
  stepsAll.forEach((st, si) => {
    const step = si + 1;
    const upto = []; stepsAll.slice(0, step).forEach((s, k) => (s.parts || []).forEach((pt, i) => {
      const mvE = window.IVS_moveAt(pt, step), mv = !!mvE; const p = mv ? (mvE.p || pt.p.map((v, j) => v + mvE.by[j])) : pt.p;   // 여러 번 옮긴 부품은 그 단계 이전 마지막 이동(IVS_moveAt)
      upto.push({ key: keyOf(k + 1, i, pt.n), n: pt.n, p, r: (mv && mvE.r) ? mvE.r : (pt.r || [0, 0, 0]), step: k + 1, ref: pt });
    }));
    const res = M.check(upto, conn);
    const prior = new Set(upto.filter(u => u.step < step).map(u => u.key));
    // 이 단계에 "도착"하는 부품: 이 단계에 넣었고 옆자리 없음, 옆자리에서 이 단계에 합쳐짐(side.until), 이 단계에 옮겨 붙음(move.at)
    const arriving = [];
    stepsAll.forEach((s, k) => (s.parts || []).forEach((pt, i) => {
      const own = k + 1 === step && !pt.side && !(pt.move && pt.move.at <= step && false);
      const settle = pt.side && pt.side.until === step, moved = window.IVS_moveIs(pt, step);
      if (own || settle || moved) arriving.push({ key: keyOf(k + 1, i, pt.n), pt, mode: moved ? 'move' : (settle ? 'settle' : 'own') });
    }));
    const arrSet = new Set(arriving.map(a => a.key));
    arriving.forEach(({ key, pt, mode }) => {
      if (mode === 'settle' && pt.n === 'T축') return; // T축은 묶음(기어·프레임)과 같이 합쳐지고, 끝이 아래 구멍에 그냥 들어가 있어도 결합이 아니다(사용자 2026-11-04 토끼 15번) — 안내는 구멍을 받는 부품이 맡는다
      if (pt.n === '리벳' || pt.noGuide || (mode === 'move' && window.IVS_moveAt(pt, step).noGuide)) return; // 이동 항목의 noGuide = 이 이동에만 화살표 없음(move_made noGuide=True). // noGuide = 우연히 맞닿아 보일 뿐 결합이 아닌 부품(안내 화살표 없음). 리벳은 교재도 화살표 없이 꽂힌 채로 그린다(같이 도착하는 묶음 안의 결합도 제외)
      const outside = (k) => prior.has(k) && !arrSet.has(k); // 같이 합쳐지는 묶음 안의 결합은 빼고, 이미 있던 부품과의 결합만 본다
      // 창고(slot) 구분: 다른 창고 부품과의 맞닿음은 같은 좌표에서 우연히 겹친 것이라 결합이 아니다(design-verify.js 와 같은 기준, 규칙 A4·사용자 2026-11-07)
      const slotOf = (n) => { const s = stepsAll[n - 1]; return s && s.slot !== undefined && s.slot !== null ? s.slot : 1; };
      const effSlot = (u) => { const q = u.ref; let e = u.step; if (q.side && q.side.until <= step && q.side.until > e) e = q.side.until; const mm = window.IVS_moveAt(q, step); if (mm && mm.at > e && mm.at <= step) e = mm.at; return slotOf(e); };
      const uBy = (kk) => upto.find(u => u.key === kk);
      const sameSlot = (ka, kb) => { const x = uBy(ka), y = uBy(kb); return !x || !y || effSlot(x) === effSlot(y); };
      const hasPrior = res.mated.some(m => ((m.part === key && outside(m.into)) || (m.into === key && outside(m.part))) && sameSlot(m.part, m.into));
      if (!hasPrior) return;
      const ok = mode === 'move' ? (window.IVS_moveAt(pt, step).marks || []).length : mode === 'settle' ? (pt.settleMarks || []).length : (pt.marks || []).length;
      if (!ok) miss.push(`${step}단계 ${pt.n}(${key}): 앞 부품과 결합하는데 안내점(${mode === 'move' ? 'move.marks' : mode === 'settle' ? 'settleMarks' : 'marks'})이 없음 → 화살표가 안 나옴`);
    });
  });
  console.log('안내 화살표 없는 부품:', miss.length); miss.slice(0, 40).forEach(m => console.log('  ', m));
}
// ── 띄우는 길 검사: 새 부품이 끼우기 전 띄워진 자리(제자리 + 띄우는 방향 × 거리)에서 제자리로 내려오는 길에 이미 놓인 부품이 있으면 부품이 다른 부품을 뚫고 들어오는 것처럼 보인다
// (오토건 8단계: 합치는 방향(settleDir)을 모터 쪽으로 잘못 줘서 기어판이 모터를 뚫고 내려왔다 — 사용자 지적).
{
  const norm = (v) => { const l = Math.hypot(...v) || 1; return v.map((x) => x / l); };
  const issuesPath = [];
  steps.forEach((st, si) => {
    const step = si + 1;
    const placedAt = (pt, stp) => { // stp 단계가 끝난 뒤 pt 의 자세
      if (pt.side && stp < pt.side.until) return { p: pt.side.p, r: pt.side.r };
      { const me = window.IVS_moveAt(pt, stp); if (me) return { p: me.p || pt.p.map((v, k) => v + me.by[k]), r: me.r || pt.r || [0, 0, 0] }; }
      return { p: pt.p, r: pt.r || [0, 0, 0] };
    };
    const arriving = [];
    steps.forEach((s2, k) => (s2.parts || []).forEach((pt, i) => {
      const own = k + 1 === step && !pt.side;
      const settle = pt.side && pt.side.until === step, moved = window.IVS_moveIs(pt, step);
      if (own || settle || moved) arriving.push({ pt, k: k + 1, i, mode: moved ? 'move' : (settle ? 'settle' : 'own') });
    }));
    const prior = [];
    steps.forEach((s2, k) => (s2.parts || []).forEach((pt, i) => {
      if (k + 1 > step) return;
      if (arriving.some((a) => a.pt === pt)) return;
      // 그 번호 화면에 안 보이는 부품(다른 창고 slot·hideMade 로 숨긴 번호/부품·hideAt)은 장애물이 아니다(catapult 10·11번: 숨긴 몸을 지난다고 막던 것)
      { const hm = (st.hideMade || {}); if (Object.prototype.hasOwnProperty.call(hm, String(k + 1)) || Object.prototype.hasOwnProperty.call(hm, `${k + 1}:${i}`)) return;
        if (s2.slot != null && st.slot != null && s2.slot !== st.slot && !steps.slice(0, step).some((sx) => sx.moveMade && sx.moveMade[`${k + 1}:${i}`])) return;   // 다른 창고 부품(합쳐져 옮겨진 것은 제외)
        const ha = pt.hideAt; if (ha != null && (Array.isArray(ha) ? ha.map(Number).includes(step) : Number(ha) <= step)) return; }
      { const pa = pt.poseAt && pt.poseAt[step]; prior.push({ pt, ...(pa ? { p: pa.p, r: pa.r } : placedAt(pt, step - 1)), k: k + 1, i }); }   // poseAt 번호는 화면이 그리는 자세로 잰다(cubobike 5번: 1~5번 전체를 뒤집어 그린 번호를 저장 원자세로 재서 오탐)
    }));
    arriving.forEach(({ pt, mode, k, i }) => {
      const boxes = boxesOf(pt.n); if (!boxes) return;   // 겹침 검사와 같은 상자(꺾인 브라켓을 상자 하나로 재면 오탐)
      const me = mode === 'move' ? window.IVS_moveAt(pt, step) : null; const fin = mode === 'move' ? { p: me.p || pt.p.map((v, j) => v + me.by[j]), r: me.r || pt.r || [0, 0, 0] } : { p: pt.p, r: pt.r || [0, 0, 0] };
      { const pa = mode === 'own' && pt.poseAt && pt.poseAt[step]; if (pa) { fin.p = pa.p; fin.r = pa.r; } }
      const dir = mode === 'move' ? me.dir : (mode === 'settle' ? (pt.settleDir || pt.dir) : pt.dir);
      if (!dir) return;
      const hov = mode === 'move' ? (me.hover || 22) : (pt.hover || (pt.recv ? 20 : 22));
      const d = norm(dir), q = quat(fin.r);
      // 길 전체를 1mm 간격으로 돌기 길이(3.5)까지 잰다 — 예전 3곳(100·66·33%)은 얇은 판(두께 3.5) 밑을 지나는 길을 건너뛰었다(기린 18번: 판이 T 줄기를 뚫고 내려와도 0건, 사용자 2026-12-05)
      const ts = []; for (let o = hov; o >= 3.5; o -= 1) ts.push(o / hov);
      for (const t of ts) {
        const pos = { x: fin.p[0] + d[0] * hov * t, y: fin.p[1] + d[1] * hov * t, z: fin.p[2] + d[2] * hov * t };
        const hit = prior.find((o) => { const ob = boxesOf(o.pt.n); return ob && C.boxesOverlap(boxes, pos, q, ob, { x: o.p[0], y: o.p[1], z: o.p[2] }, quat(o.r), 2.5); });
        if (hit) { issuesPath.push(`${step}단계 ${pt.n}(${k}.${i}): 띄우는 방향 ${JSON.stringify(dir)}(거리 ${hov}) 쪽에 이미 놓인 ${hit.pt.n}(${hit.k}.${hit.i})가 있어 내려오는 길에 뚫고 들어옴`); break; }
      }
    });
  });
  console.log('띄우는 길에 다른 부품이 있는 부품:', issuesPath.length); issuesPath.slice(0, 40).forEach((m) => console.log('  ', m));
}
// ── 안내점 맞물림 검사(2026-10-13 드롭체커 27번): marks 가 있는 새 부품은 그 안내점 자리에서 돌기↔구멍이 제자리 자세로 실제 맞물려야 한다.
// 뷰어(design-assembly.js mateGuides)는 "제자리에서 돌기가 구멍에 1mm 이상 들어간 쌍"에만 화살표를 그린다 — 블록이 판에는 끼워져 있어도(위 검사 통과) 안내점이 가리키는 프레임 구멍과 30mm 떨어져 있으면 화살표가 0개인데 빌드는 0건이었다.
// 해결: 제자리(p)는 돌기-구멍 거리 0.0 으로 맞추고, 떨어진 모습은 dir·hover 로만 만든다.
{
  const sub3 = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot3 = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const bad = [];
  steps.forEach((st, si) => {
    const step = si + 1, upto = [];
    steps.slice(0, step).forEach((s, k) => (s.parts || []).forEach((pt, i) => {
      const mvE = window.IVS_moveAt(pt, step), mv = !!mvE; const p = mv ? (mvE.p || pt.p.map((v, j) => v + mvE.by[j])) : pt.p;   // 여러 번 옮긴 부품은 그 단계 이전 마지막 이동(IVS_moveAt)
      upto.push({ key: `${k + 1}.${i} ${pt.n}`, n: pt.n, p, r: (mv && mvE.r) ? mvE.r : (pt.r || [0, 0, 0]), step: k + 1, ref: pt, pa: pt.poseAt && pt.poseAt[step] });
    }));
    // 그 번호만의 자세(poseAt — 기울이거나 눕혀 보여 주는 번호)가 있으면 화면이 그리는 자세(violations._drawn_pose 와 같은 순서: poseAt 먼저)로도 잰다. 안내점이 만든 자리 기준인 조립도와 화면 자세 기준인 조립도가 둘 다 있어 어느 한쪽에서 맞물리면 통과다.
    const views = [upto].concat(upto.some((u) => u.pa) ? [upto.map((u) => (u.pa ? Object.assign({}, u, { p: u.pa.p, r: u.pa.r }) : u))] : [])
      .map((list) => ({ list, res: M.check(list, conn), worlds: list.map((u) => ({ u, w: conn[u.n] ? M.worldConnectors({ p: u.p, r: u.r }, conn[u.n]) : null })) }));
    (st.parts || []).forEach((pt) => {
      if (pt.side || pt.explode || pt.noMarkCheck || pt.noGuide || pt.seated || !pt.dir || !(pt.marks && pt.marks.length)) return;
      if (!upto.some((u) => u.ref === pt) || !conn[pt.n]) return;
      pt.marks.forEach((m) => {
        let hit = false;
        views.forEach(({ list, res, worlds }) => { const me = list.find((u) => u.ref === pt);
          worlds.forEach(({ u, w }) => {
          if (!w || u === me) return;
          if (pt.recv || pt.pegTarget) w.pegs.forEach((pg) => { const ends = [1, -1].map((sg) => [0, 1, 2].map((a) => pg.pos[a] + pg.dir[a] * pg.len / 2 * sg));   /* 돌기 양쪽 끝 모두 인정: 끼우는 쪽에 따라 돌기 끝 또는 뿌리 쪽 끝(축 등, 규칙 G21) */ ends.forEach((tip) => { if (Math.hypot(...sub3(tip, m)) <= 3 && res.mated.some((x) => x.part === u.key && x.peg === pg.id && x.into === me.key)) hit = true; }); });
          else w.holes.forEach((h) => { const rel = sub3(m, h.pos), al = dot3(rel, h.dir), lat = Math.hypot(...sub3(rel, h.dir.map((x) => x * al))); if (lat <= 1.8 && Math.abs(al) <= h.len / 2 + 3 && res.mated.some((x) => x.part === me.key && x.into === u.key && x.hole === h.id)) hit = true; });
        }); });
        if (!hit) bad.push(`${step}단계 ${pt.n}: 안내점 [${m}] 에서 돌기·구멍이 제자리 자세로 맞물려 있지 않음 → 화살표가 안 나옴(제자리 p 를 돌기-구멍 거리 0.0 으로 맞추고, 떨어진 모습은 dir·hover 로)`);
      });
    });
  });
  console.log('안내점 맞물림 없는 부품:', bad.length); bad.slice(0, 40).forEach((m) => console.log('  ', m));
}
