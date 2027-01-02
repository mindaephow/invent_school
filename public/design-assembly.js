// 조립 보기 — 교재 차시의 조립 순서를 단계별로(앞으로/뒤로/자동재생/역재생/번호로 바로가기) 보여준다.
// 데이터는 design-assemblies.js, 설계 화면과의 연결(부품 놓기·카메라 등)은 design.html이 만드는 window.__ivsAssemblyBridge를 쓴다.
//
// 교재 그림처럼: 지금 단계에 새로 끼우는 부품은 제자리에서 살짝 띄워 두고(끼우기 직전) 초록 화살표와 구멍 원으로
// "여기에 꽂아요"를 보여준다. 다음 단계로 넘어가면 제자리에 끼워지고, 맨 끝 "완성"에서는 전부 제자리에 놓인다.
(function () {
  const $ = (id) => document.getElementById(id);
  const PLAY_MS = 1100;
  const HOVER_RECV = 20; // 프레임 같은 '구멍 받는 부품'이 움직일 때는 더 가까이 띄운다(너무 멀면 공중에 떠 보인다)
  const HOVER = 22;      // 끼우기 직전 부품을 띄우는 거리(mm)
  const PEG_DEPTH = 5;   // 돌기가 구멍 안으로 들어가는 깊이(mm) — 프레임 두께와 같다
  let def = null;        // 지금 고른 차시에 맞는 조립 데이터
  let catId = null;      // 지금 고른 카테고리 id (부품 이름으로 부품을 찾을 때 씀)
  let lastAxKey = '';
  let renderSeq = 0; // 단계를 다시 그릴 때마다 올려서, 늦게 도는 안내점 다시 붙이기가 옛 단계 것이면 건너뛴다
  let savedCams = {};    // 관리자가 📷 로 저장한 단계별 시점 { 단계: { theta, phi, radius, target } } (표 ivs_assembly_cams)
  let baseCam = null;    // 이 단계의 교재 시점(방향·높이각·보는 중심·거리) — 하단 카메라 표시줄용
  let lastCamKey = '';   // 지금 단계에서 맞춰 둔 카메라 각도(theta|phi) — 바뀔 때만 돌린다
  let viewing = false;   // 조립 보기 중인지
  let step = 0;          // 0 = 빈 판, 1..N = 각 단계, N+1 = 완성
  let snapshot = null;   // 조립 보기 들어가기 전 작업(닫으면 그대로 되돌린다)
  let timer = null;      // setInterval 번호
  let timerDir = 0;      // 자동재생 방향(1 앞으로, -1 뒤로, 0 멈춤)

  function bridge() { return window.__ivsAssemblyBridge; }
  function total() { return def ? def.steps.length : 0; }
  function last() { return total() + 1; } // "완성" 단계 번호
  // 제목 오른쪽 '완료' 표시 — 이 조립도의 모든 번호(1~끝)가 ✓ 완료(DB ivs_assembly_status)일 때만 켠다(사용자 지시 2026-11-08). ✓ 가 있는 번호는 빌드가 못 고치게 막는다(build.py).  
  // 완료 판정 한 곳: 1~총번호가 전부 ✓ 이고 위반이 없을 때만 true(paintDone·차시 드롭다운 '완' 표시가 같이 쓴다). 브리지가 없으면 false.
  function isDone(d) { const b = bridge(); if (!d || !b || !b.statusStore) return Promise.resolve(false);
    return b.statusStore.load(d.id).then((m) => { const n = (d.steps || []).length; if (!(n > 0)) return false; for (let i = 1; i <= n; i++) if (!m || m[i] !== 'done' || ((d.violations && d.violations[i]) || []).some((v) => !v.waived)) return false; return true; }, () => false); }   // 위반이 있는 번호가 하나라도 있으면 완료가 아니다
  window.__ivsAsmIsDone = isDone;
  function paintDone() { const el = document.querySelector('.lesson-done'); if (!el) return; el.hidden = true; const d0 = def; if (!d0) return;
    isDone(d0).then((ok) => { if (def !== d0) return; el.hidden = !ok;
      // 차시 목록의 '완' 도 바로 바꾼다(잠금·해제 직후, 사용자 2026-12-22)
      const s = document.querySelector('select[data-asm-session]'), o = s && s.selectedOptions[0], name = d0.lesson || d0.chapter;
      if (o && name && o.textContent.includes(name) && window.__ivsIsAdmin && window.__ivsIsAdmin()) o.textContent = (ok ? '완 ' : '') + o.textContent.replace(/^완 /, '');
    }); }
  window.__ivsAsmPaintDone = paintDone;
  const add = (p, d, k) => [p[0] + d[0] * k, p[1] + d[1] * k, p[2] + d[2] * k];
  // 회전 행렬 ↔ 오일러각(도, ZYX) — def.xform(몸체를 세우는 것처럼 어느 단계부터 전체를 통째로 돌리고 옮기는 변환)에 쓴다
  const DEG = Math.PI / 180;
  const mmul = (a, b) => [0, 1, 2].map((i) => [0, 1, 2].map((j) => a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j]));
  const mvec = (m, v) => [0, 1, 2].map((i) => m[i][0] * v[0] + m[i][1] * v[1] + m[i][2] * v[2]);
  function eulerToMat(r) {
    const [a, b, c] = r.map((v) => v * DEG), ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), cc = Math.cos(c), sc = Math.sin(c);
    return mmul([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]], mmul([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]], [[1, 0, 0], [0, ca, -sa], [0, sa, ca]]));
  }
  function matToEuler(m) {
    const sy = Math.max(-1, Math.min(1, -m[2][0])), ry = Math.asin(sy); let rx, rz;
    if (Math.abs(sy) > 0.99999) { rz = 0; rx = Math.atan2(m[0][1] / sy, m[0][2] / sy); } else { rx = Math.atan2(m[2][1], m[2][2]); rz = Math.atan2(m[1][0], m[0][0]); }
    const f = (v) => { v = Math.round(v / DEG * 10) / 10; return Object.is(v, -0) ? 0 : v; };
    return [f(rx), f(ry), f(rz)];
  }

  // ── 로봇 뒤집기(def.flip): 교재가 "반대로 뒤집기"로 로봇을 뒤집어 그리는 차시용 ──
  // 조립 데이터(p·r·marks·dir …)는 모두 "뒤집은 뒤(최종 방향)"로 적어 두고, def.flip.ranges 에 든 단계에서는 화면에 뒤집기 전 모양
  // (교재가 그린 방향)으로 바꿔 보여 준다. 변환: (x,y,z) → (x, flip.y − y, flip.z − z), 회전은 x축 180° 뒤집기 — 두 번 하면 제자리라 양쪽 어느 방향이든 같은 식이다.
  const D2R = Math.PI / 180;
  function matFromEuler(r) {
    const a = r[0] * D2R, b = r[1] * D2R, c = r[2] * D2R;
    const cx = Math.cos(a), sx = Math.sin(a), cy = Math.cos(b), sy = Math.sin(b), cz = Math.cos(c), sz = Math.sin(c);
    return [[cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx], [sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx], [-sy, cy * sx, cy * cx]];
  }
  function eulerFromMat(R) {
    const sy = Math.max(-1, Math.min(1, -R[2][0]));
    const ry = Math.asin(sy);
    let rx, rz;
    if (Math.abs(sy) < 0.99999) { rx = Math.atan2(R[2][1], R[2][2]); rz = Math.atan2(R[1][0], R[0][0]); } else { rx = Math.atan2(-R[1][2], R[1][1]); rz = 0; }
    return [rx / D2R, ry / D2R, rz / D2R].map((v) => Math.round(v * 1e4) / 1e4 + 0);
  }
  function flipActive(target) { return !!(def && def.flip && (def.flip.ranges || []).some((rg) => target >= rg[0] && target <= rg[1])); }
  function flipPt(pt, target) {
    const f = def.flip;
    const rg = (f.ranges || []).find((r) => target >= r[0] && target <= r[1]);
    const fy = rg && rg[2] != null ? rg[2] : f.y; // 범위별로 바닥 기준이 다르면 ranges 의 [시작, 끝, y]
    const P = (p) => [p[0], fy - p[1], f.z - p[2]];
    const V = (v) => [v[0], -v[1], -v[2]];
    const R = (r) => { const A = matFromEuler(r || [0, 0, 0]); return eulerFromMat([A[0], [-A[1][0], -A[1][1], -A[1][2]], [-A[2][0], -A[2][1], -A[2][2]]]); };
    const o = Object.assign({}, pt);
    o.p = P(pt.p); o.r = R(pt.r);
    ['marks', 'faceMarks', 'settleMarks', 'holeMarks'].forEach((k) => { if (pt[k]) o[k] = pt[k].map(P); });
    ['dir', 'settleDir'].forEach((k) => { if (pt[k]) o[k] = V(pt[k]); });
    if (pt.side) o.side = Object.assign({}, pt.side, { p: P(pt.side.p), r: R(pt.side.r) });
    if (pt.explode) { const e = pt.explode; o.explode = Object.assign({}, e, { offset: e.offset ? V(e.offset) : e.offset, from: e.from ? P(e.from) : e.from, marks: e.marks ? e.marks.map(P) : e.marks }); }
    return o;
  }

  // 창고 카드: 이 단계에서 카메라에 안 보이게 치워 둔 부품을 게임 창고처럼 따로 보여 준다(사용자 지시 2026-10-04)
  // 오른쪽 패널: 위의 "창고"(메인)는 평소에 비어 있다. 지금 안 보이는 묶음(예: 새 조립품을 만드는 동안 본체)은 창고로 옮기지 않고 창고 N번 자리에 그대로 둔다(사용자 지시 2026-10-04).
  let storedSlotNow = 1;
  function renderStorage(stored, thumb, kinds, slot, slots, thumbBy) {
    storedSlotNow = slot === undefined ? 1 : slot;
    const box = $('storageList'); if (!box) return;
    const on = !!(def && def.guideMode === 'mates');
    box.hidden = !on;
    if (b_ready()) bridge().setStored && bridge().setStored(on ? { names: Object.keys(stored || {}), counts: stored || {}, thumb: thumb || null, slot: storedSlotNow, slots: slots || {}, thumbBy: thumbBy || {} } : null);
    if (!on) return;
    $('storageCount').textContent = '0';
    $('storageBody').innerHTML = '<div class="required-summary" style="opacity:.55">비어 있음</div>';
  }
  function b_ready() { try { return !!bridge(); } catch (e) { return false; } }

  // 창고 자리(사용자 지시 2026-10-04): 0번 = 메인(결합하는 곳), 1~5번 = 따로 만드는 자리. 부품이 지금 있는 자리 = 만든 단계의 자리, 합쳐지는 단계(side.until)가 지났으면 그 단계의 자리.
  function slotOfStep(n) { if (n > def.steps.length && def.finalSlot !== undefined) return def.finalSlot; const st = def.steps[n - 1]; return st && st.slot !== undefined && st.slot !== null ? st.slot : 1; }
  function effStepOf(pt, madeStep, upTo) { return pt.side && pt.side.until && upTo >= pt.side.until ? pt.side.until : madeStep; }
  // 맞물림 방식 안내(def.guideMode === 'mates'): 연결점은 부품에 붙어 있는 고정된 자리(부품 DB 의 돌기·구멍)이고, 이번 단계에 결합할 자리일 때만 보인다.
  // 제자리 자세로 돌기↔구멍이 맞물리는 쌍을 구하고, 그 쌍 중 지금 떨어져 있는(띄운 높이가 다른) 쌍만 안내한다. 마크·보정 값이 필요 없다.
  function mateGuides(list, target) {
    const b = bridge(), M = window.IVS_MATES;
    if (!M || !M.check) return [];
    const conn = {};
    list.forEach((d) => { if (d.type && !conn[d.name]) { const c = b.connectors && b.connectors(d.type); if (c) conn[d.name] = c; } });
    const keyed = list.map((d, i) => ({ key: '#' + i, n: d.name, p: d.final || d.pos, r: d.rot }));
    const res = M.check(keyed, conn);
    const off = (d) => (d.final ? [d.pos[0] - d.final[0], d.pos[1] - d.final[1], d.pos[2] - d.final[2]] : [0, 0, 0]);
    const out = [], seen = new Set();
    (res.mated || []).forEach((m) => {
      const i = Number(String(m.part).slice(1)), j = Number(String(m.into).slice(1));
      const a = list[i], c = list[j];
      if (!a || !c || !(a.isNew || c.isNew)) return;
      if (a.moveGroup && a.moveGroup === c.moveGroup) return; // moveGroup: 같은 단계에 한 덩어리로 같이 옮겨 붙는 부품끼리(머리·몸통 안쪽)는 안내하지 않는다 — 덩어리와 받는 판 사이만 안내(꼬마기사 14번)
      const skipM = (a.skipMates || []).concat(c.skipMates || []);
      if (skipM.length && (skipM.includes(a.name + '.' + m.peg) || skipM.includes(c.name + '.' + m.hole))) return; // skipMates: 교재가 안내 화살표를 그리지 않는 돌기(예: 3단블록 가운데 돌기)
      const oa = off(a), oc = off(c);
      if (Math.hypot(oa[0] - oc[0], oa[1] - oc[1], oa[2] - oc[2]) < 2) return; // 이미 붙어 있는(같이 움직이는) 쌍은 안내하지 않는다
      const key = i + ':' + m.peg + '>' + j + ':' + m.hole;
      if (seen.has(key)) return; seen.add(key);
      const la = Math.hypot(oa[0], oa[1], oa[2]), lc = Math.hypot(oc[0], oc[1], oc[2]);
      // 움직이는 쪽 = 나중에 결합하는 부품(순서가 큰 쪽), 같으면 더 멀리 띄운 쪽, 그것도 같으면 이번 단계에 새로 놓인 쪽
      const mover = (a.order || 1) !== (c.order || 1) ? ((a.order || 1) > (c.order || 1) ? i : j) : (Math.abs(la - lc) > 0.5 ? (la > lc ? i : j) : (a.isNew ? i : j));
      out.push({ mate: true, pegIdx: i, pegId: m.peg, holeIdx: j, holeId: m.hole, moverIdx: mover, idx: mover });
    });
    // 교재처럼 돌기·구멍 맞물림이 아닌 안내 화살표: 부품 데이터의 arrowFrom {name, hole, myHole} = 그 이름 부품의 hole 에서 출발해 이 부품의 myHole 로 도착(예: 1열브라켓 팔 구멍 → 부시)
    list.forEach((d, i) => {
      if (!d.arrowFrom || !d.isNew || (target !== undefined && d.step !== target)) return; // arrowFrom 은 그 부품이 놓이는 단계에서만(나중에 move 로 옮겨 붙는 단계에서 다시 나오지 않게 — 꼬마기사 21번)
      const j = list.findIndex((x, k) => k !== i && x.name === d.arrowFrom.name && (d.arrowFrom.step === undefined || x.step === d.arrowFrom.step) && (d.arrowFrom.key === undefined || x.key === d.arrowFrom.key)); // step: 같은 이름 부품이 여럿일 때 그 단계에서 만든 것, key('단계:순번'): 한 단계에 같은 이름이 둘이면 그 부품(EQ 홈 결합)
      if (j < 0) return;
      if (d.arrowFrom.into) out.push({ mate: true, pegKind: 'hole', pegIdx: i, pegId: d.arrowFrom.myHole, holeIdx: j, holeId: d.arrowFrom.hole, moverIdx: i, idx: i }); // into: 홈 결합 — 움직이는 이 부품의 홈에서 출발해 받는 부품의 홈 자리로 들어가고 원은 받는 쪽(EQ)
      else out.push({ mate: true, pegKind: 'hole', pegIdx: j, pegId: d.arrowFrom.hole, holeIdx: i, holeId: d.arrowFrom.myHole, moverIdx: j, idx: i });
    });
    return out;
  }

  // 지금 화면 자세에서 맞물려 이어진 부품 덩어리(그룹) — [{ name, idx:[목록 번호…] }]. 떠 있는 새 부품은 맞물리지 않아 자동으로 빠지고, 옆자리 조립품은 따로 덩어리가 된다.
  function mateComponents(list) {
    const b = bridge(), M = window.IVS_MATES;
    if (!M || !M.check) return [];
    const conn = {};
    list.forEach((d) => { if (d.type && !conn[d.name]) { const c = b.connectors && b.connectors(d.type); if (c) conn[d.name] = c; } });
    const res = M.check(list.map((d, i) => ({ key: '#' + i, n: d.name, p: d.pos, r: d.rot })), conn);
    const par = list.map((_, i) => i);
    const find = (x) => { while (par[x] !== x) { par[x] = par[par[x]]; x = par[x]; } return x; };
    // 관절로 움직이는 묶음 따로 나누기(볼링머신 완성, 사용자 요청 2026-10-26): def.splitGroups = [{ name, keys:['단계:순서'…], from }] — 이 묶음 안 부품끼리만 한 덩어리가 되고, 묶음 안팎 부품 사이의 맞물림(관절 돌기)은 덩어리를 잇지 않는다 → 관절 블록+레인만 따로 잡아 움직여 볼 수 있다.
    const spl = (def.splitGroups || []).filter((g) => step >= (g.from || 0)), sp = list.map(() => -1);
    spl.forEach((g, gi) => { const ks = new Set(g.keys || []); list.forEach((d, i) => { if (ks.has(d.key)) sp[i] = gi; }); });
    (res.mated || []).forEach((m) => { const i = Number(String(m.part).slice(1)), j = Number(String(m.into).slice(1)); if (!isNaN(i) && !isNaN(j) && sp[i] === sp[j]) par[find(i)] = find(j); });
    // 옆자리에서 따로 만드는 세트(같은 side.until)는 떠 있어서 맞물려 보이지 않아도 제자리에서 맞물리는 부품끼리 한 묶음이다 → 클릭하면 세트 전체가 잡힌다(사용자 지시 2026-10-04)
    { const resF = M.check(list.map((d, i) => ({ key: '#' + i, n: d.name, p: d.fin || d.pos, r: d.finRot || d.rot })), conn);
      (resF.mated || []).forEach((m) => { const i = Number(String(m.part).slice(1)), j = Number(String(m.into).slice(1)); if (!isNaN(i) && !isNaN(j) && list[i].sideUntil && list[i].sideUntil === list[j].sideUntil) par[find(i)] = find(j); }); }
    const groups = {};
    list.forEach((_, i) => { const r = find(i); (groups[r] = groups[r] || []).push(i); });
    // 이름: 1단계 부품이 들어 있으면 본체, 아니면 그 묶음이 처음 만들어진 단계 번호로 N번 조립품
    return Object.values(groups).filter((g) => g.length > 1).map((idx) => {
      const first = Math.min(...idx.map((i) => list[i].step || 1));
      const eff = Math.max(...idx.map((i) => list[i].eff || list[i].step || 1));
      const gi0 = sp[idx[0]];
      return { name: (gi0 >= 0 && idx.every((i) => sp[i] === gi0)) ? spl[gi0].name : (first === 1 ? '본체' : stepTag(first) + '번 조립품'), idx, origin: slotOfStep(first), slot: (viewSlot !== null && viewSlot !== slotOfStep(step)) ? viewSlot : slotOfStep(step) }; // 지금 화면에 보이는 묶음은 모두 이 단계가 작업하는 창고 자리에 있다(결합하는 단계는 1·2번에 있던 것을 0번으로 끌어와 결합한다 — 사용자 지시 2026-10-04)
    });
  }

  // target 단계까지의 부품 목록과, 이번 단계의 초록 안내(화살표·구멍 원)를 만든다.
  // ───── 팔 당기기(투석기, 사용자 요청 2026-10-12): def.hinges = [{ id, name, keys:['단계:순서'…], pivot:[x,y,z], axis:[x,y,z], max, from }].
  //   완성 화면의 슬라이더로 팔 부품 묶음을 pivot(T축)을 지나는 axis 선을 기준으로 당긴다(−각도 = 시계 방향). 고무줄(band.elastic)은 팔 구멍이 돌아간 자리를 따라 팽팽하게 다시 그린다.
  const hingeAng = { arm: 0, motor: 0 }; let hingeActive = false, hingeBusy = false, hingeLoaded = false;
  function elasticPts(el, ang, xf) {   // el: { pivot:[x,y], hole:[x,y], bush:[x,y], rb, bz, hz, off } — 구멍은 팔이 돈 만큼 pivot 둘레로 돌고, 줄은 구멍 → 부시 접선 직선 + 부시 바깥 감김(투석기 22번 고무줄과 같은 모양)
    const t = xf ? xf.t : [0, 0, 0], a = -ang * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
    const px = el.pivot[0] + t[0], py = el.pivot[1] + t[1];
    const dx = el.hole[0] + t[0] - px, dy = el.hole[1] + t[1] - py;
    const hx = px + dx * c - dy * s, hy = py + dx * s + dy * c, bx = el.bush[0] + t[0], by = el.bush[1] + t[1];
    const rb = el.rb, bz = el.bz, hz = el.hz, hi = hy + el.off, lo = hy - el.off;
    const tan = (sgn) => { const ex = bx - hx, ey = by - hy, L = Math.hypot(ex, ey), th = Math.atan2(ey, ex) + sgn * Math.asin(Math.min(0.99, rb / L)), tt = Math.sqrt(Math.max(1, L * L - rb * rb)); return [hx + tt * Math.cos(th), hy + tt * Math.sin(th)]; };
    const lin = (A, B, n) => { const o = []; for (let k = 1; k < n; k++) o.push([A[0] + (B[0] - A[0]) * k / n, A[1] + (B[1] - A[1]) * k / n, A[2] + (B[2] - A[2]) * k / n]); return o; };
    const lobe = (sg) => {
      const T1 = tan(1), T2 = tan(-1); let a0 = Math.atan2(T1[1] - by, T1[0] - bx), a1 = Math.atan2(T2[1] - by, T2[0] - bx); if (a1 > a0) a1 -= 2 * Math.PI;
      const arc = []; for (let k = 0; k < 9; k++) { const aa = a0 + (a1 - a0) * k / 8; arc.push([bx + rb * Math.cos(aa), by + rb * Math.sin(aa), bz * sg]); }
      const first = [hx, hi, hz * sg], last = [hx, lo, hz * sg];
      return [first].concat(lin(first, arc[0], 6), arc, lin(arc[arc.length - 1], last, 6), [last]);
    };
    const thruHi = [[hx, hi, -hz], [hx, hi, -2.5], [hx, hi, 2.5]], thruLo = [[hx, lo, 2.5], [hx, lo, -2.5]];
    return thruHi.concat(lobe(1), thruLo, lobe(-1).reverse().slice(0, -1));
  }
  function setupHinge(list, b) {
    const hs = def.hinges || [], arm = hs.find((h) => h.id === 'arm'), mot = hs.find((h) => h.id === 'motor'), bar = $('asmHingeBar');
    hingeAng.arm = 0; hingeAng.motor = 0; hingeActive = false; hingeBusy = false; hingeLoaded = false;
    if (!arm || step < (arm.from || 0) || !$('asmStageBar')) { if (bar) bar.hidden = true; return; }
    let bar2 = bar;
    if (!bar2) {
      bar2 = document.createElement('div'); bar2.id = 'asmHingeBar'; bar2.style.cssText = 'display:flex; align-items:center; gap:8px; flex-wrap:wrap; margin:0 0 8px; padding:6px 10px; background:#fff7ed; border:1px solid #fdba74; border-radius:10px; font-size:13px; font-weight:700;';
      bar2.innerHTML = '<button type="button" id="asmLoadBtn" style="padding:5px 14px; border-radius:10px; border:0; background:#f97316; color:#fff; font-weight:800;">장전</button><button type="button" id="asmFireBtn" style="padding:5px 14px; border-radius:10px; border:0; background:#dc2626; color:#fff; font-weight:800;">발사</button><span id="asmHingeName"></span><input type="range" id="asmHingeRange" min="0" step="0.5" style="flex:1; min-width:110px;"><input type="number" id="asmHingeNum" min="0" step="0.5" style="width:66px; padding:3px 6px; border:1px solid #cbd5e1; border-radius:8px; text-align:right;"><span>°</span><button type="button" class="ghost" id="asmHingeReset" style="padding:3px 10px;">원위치</button><span id="asmHingeHint" style="font-weight:600; color:#9a3412;"></span>';
      $('asmStageBar').insertBefore(bar2, $('asmStageBar').firstChild);
    }
    bar2.hidden = false;
    const idxOf = (h) => { const keys = new Set((h && h.keys) || []), r = []; list.forEach((d, i) => { if (keys.has(d.key)) r.push(i); }); return r; };
    const xf = window.IVS_MATES.xformAt(def, step), T = xf ? xf.t : [0, 0, 0];
    const pv = (h) => [h.pivot[0] + T[0], h.pivot[1] + T[1], h.pivot[2] + T[2]];
    const armIdx = idxOf(arm), motIdx = idxOf(mot), armPv = pv(arm), motPv = mot ? pv(mot) : null;
    const rng = $('asmHingeRange'), num = $('asmHingeNum'), mx = Number(arm.max) || 0;
    $('asmHingeName').textContent = '팔 당기기'; rng.max = String(mx); num.max = String(mx); rng.value = '0'; num.value = '0';
    $('asmHingeHint').textContent = '0° = 선 모양, ' + mx + '° = 브라켓에 걸림';
    hingeActive = true;
    const redraw = () => { if (b.bands) b.bands(followBands(bandsAt(step), list)); };
    const setArm = (v) => {   // 당김 각도(°): 팔을 T축 선 기준으로 시계 방향(−)으로 돌린다
      v = Math.min(Math.max(Number(v) || 0, 0), mx); const d = v - hingeAng.arm; if (!d) return;
      b.hinge(armIdx, armPv, arm.axis || [0, 0, 1], -d * Math.PI / 180); hingeAng.arm = v; rng.value = String(Math.round(v * 10) / 10); num.value = String(Math.round(v * 10) / 10); redraw();
    };
    const setMotor = (v) => {   // 모터 각도(°): 큰기어 조립을 모터 출력축 선 기준으로 반시계(+)로 돌린다
      if (!mot || !motIdx.length) return; const d = v - hingeAng.motor; if (!d) return;
      b.hinge(motIdx, motPv, mot.axis || [0, 0, 1], d * Math.PI / 180); hingeAng.motor = v;
    };
    const ease = (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2), easeOut = (t) => 1 - Math.pow(1 - t, 3);
    const tween = (from, to, ms, set, fn) => new Promise((res) => { const t0 = performance.now(); const f = (now) => { const k = Math.min(1, (now - t0) / ms); set(from + (to - from) * (fn || ease)(k)); if (k < 1) requestAnimationFrame(f); else res(); }; requestAnimationFrame(f); });
    const lock = (on) => { hingeBusy = on; ['asmLoadBtn', 'asmFireBtn', 'asmHingeReset'].forEach((id) => { const e = $(id); if (e) e.disabled = on; }); rng.disabled = on; num.disabled = on; };
    const load = async () => {   // 장전(사용자 지시 2026-10-12: 부품을 뚫고 지나갈 수 없다): 팔이 브라켓 자리(contact)까지 오면 → 모터(브라켓)가 뒤로 비켜 주고 → 팔이 브라켓 자리를 지나가면 → 모터가 제자리로 돌아와 팔을 붙잡는다
      if (hingeBusy) return; lock(true);
      const ct = Math.min(mx, Number(arm.contact) || mx * 0.9);
      await tween(hingeAng.arm, ct, 1100, setArm);
      await tween(0, Number((mot && mot.load) || 0), 450, setMotor);
      await tween(hingeAng.arm, mx, 450, setArm);
      await tween(hingeAng.motor, 0, 450, setMotor);
      hingeLoaded = true; lock(false);
    };
    const fire = async () => {   // 발사: 모터가 크게 돌아 팔을 놓으면 고무줄이 줄어들며 팔이 튕겨 올라간다
      if (hingeBusy) return;
      if (!hingeLoaded && hingeAng.arm < mx - 0.5) await load();
      if (hingeBusy) return; lock(true);
      await tween(0, Number((mot && mot.fire) || 0), 500, setMotor);
      await tween(hingeAng.arm, 0, 380, setArm, easeOut);
      await tween(hingeAng.motor, 0, 500, setMotor);
      hingeLoaded = false; lock(false);
    };
    $('asmLoadBtn').onclick = load; $('asmFireBtn').onclick = fire;
    rng.oninput = () => { if (!hingeBusy) { setArm(rng.value); hingeLoaded = false; } };
    num.onchange = () => { if (!hingeBusy) { setArm(num.value); hingeLoaded = false; } };
    $('asmHingeReset').onclick = () => { if (!hingeBusy) { setMotor(0); setArm(0); hingeLoaded = false; } };
  }
  // ───── 볼링머신 발사(사용자 요청 2026-10-26): def.hinges 중 kind:'fire' 마다 "N번 발사" 버튼 — 팔이 시계 방향으로 swing° 돌아 중간바퀴(볼링공)를 던지고, 공이 레인을 따라 구르며(path: 이동 벡터 구간들) 레인이 돌기 관절(lanePivot·z축)로 laneTilt° 살짝 기울었다 돌아온다. 원위치 버튼으로 모두 되돌린다.
  let fireBusy = false;
  function setupFire(list, b) {
    const fs = (def.hinges || []).filter((h) => h.kind === 'fire'), old = $('asmFireBar');
    fireBusy = false;
    if (!fs.length || step < (fs[0].from || 0) || !$('asmStageBar')) { if (old) old.hidden = true; return; }
    if (old) old.remove();
    const bar = document.createElement('div'); bar.id = 'asmFireBar';
    bar.style.cssText = 'display:flex; align-items:center; gap:8px; flex-wrap:wrap; margin:0 0 8px; padding:6px 10px; background:#fef2f2; border:1px solid #fca5a5; border-radius:10px; font-size:13px; font-weight:700;';
    $('asmStageBar').insertBefore(bar, $('asmStageBar').firstChild);
    const idxOf = (keys) => { const ks = new Set(keys || []), r = []; list.forEach((d, i) => { if (ks.has(d.key)) r.push(i); }); return r; };
    const rad = (d) => d * Math.PI / 180, ease = (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);
    const tween = (ms, fn, step_) => new Promise((res) => { const t0 = performance.now(); let last = 0; const f = (now) => { const k = Math.min(1, (now - t0) / ms), e = (step_ || ease)(k); fn(e - last); last = e; if (k < 1) requestAnimationFrame(f); else res(); }; requestAnimationFrame(f); });
    const rot = (idxs, pv, ax, r) => { if (idxs.length) b.hinge(idxs, pv, ax, r); };
    const btns = [], resets = [], loads = [];
    // 기본값(관리자 전용 체크박스): 체크 = 관리자가 확정한 값을 모든 화면(학생 포함)의 시작값으로 보여 줌 / 해제(처음 상태) = 학생이 직접 설정.
    // 값은 모두가 읽을 수 있는 표 ivs_assembly_cams 의 step 9000 행에 둔다(관리자만 쓰기).
    let FD = { show: false, vals: {} }, cbEl = null; const applyFns = [], collectFns = [];
    const isAdm2 = () => !!(window.__ivsIsAdmin && window.__ivsIsAdmin());
    const pushDefaults = async () => {
      if (!isAdm2()) return; const vals = {}; collectFns.forEach((c) => { const o = c(); vals[o.name] = o.v; }); FD.vals = vals;
      const b2 = bridge(); if (b2 && b2.camStore) { try { await b2.camStore.save(def.id, 9000, { fireDefaults: { show: FD.show, vals } }); } catch (e) { notice('기본값 저장에 실패했습니다: ' + e.message); } }
    };
    (async () => { const b2 = bridge(); if (!b2 || !b2.camStore) return; try { const m = await b2.camStore.load(def.id); const r = m && m[9000] && m[9000].fireDefaults; if (r) { FD = { show: !!r.show, vals: r.vals || {} }; if (cbEl) cbEl.checked = FD.show; applyFns.forEach((a) => a()); } } catch (e) { /* 기본값 없음 */ } })();
    const lock = (on) => { fireBusy = on; btns.forEach((x) => { x.disabled = on; }); };
    fs.forEach((f) => {
      const _tY = (f.wheelCenter || [0, 0, 0])[1], _dY = (f.path || []).reduce((t, q) => t + q.vec[1], 0), _minY = (f.wheelR || 38) + (f.floorY || 0), _k = (_dY < 0 && _tY + _dY < _minY) ? Math.max(0, (_tY - _minY) / -_dY) : 1;   // 바퀴 중심이 바닥 아래로 내려가지 않게 레인 끝을 바닥 높이에서 멈춘다
      const fpath = (f.path || []).map((q) => Object.assign({}, q, { vec: q.vec.map((v) => v * _k) }));
      const armIdx = idxOf(f.keys), whIdx = idxOf(f.wheelKeys), laneIdx = idxOf(f.laneKeys), ax = f.axis || [0, 0, 1], pv = f.pivot;
      const S = { ang: 0, swung: false, c: (f.wheelCenter || [0, 0, 0]).slice(), D: [0, 0, 0], spin: 0 };
      const box = document.createElement('div'); box.style.cssText = 'display:flex; flex-direction:column; gap:6px; padding:6px 8px; background:#fff; border:1px solid #fca5a5; border-radius:10px; flex:1 1 100%;';   // 번호마다 한 묶음: 윗줄 = 버튼, 아랫줄 = 측정·확정
      const rowB = document.createElement('div'); rowB.style.cssText = 'display:flex; gap:6px; flex-wrap:wrap; align-items:center;';
      const rowM = document.createElement('div'); rowM.style.cssText = 'display:flex; flex-direction:column; gap:6px; padding-top:6px; border-top:1px dashed #fca5a5;';
      const mkRow = () => { const r = document.createElement('div'); r.style.cssText = 'display:flex; gap:14px; flex-wrap:wrap; align-items:center;'; rowM.appendChild(r); return r; };
      const rowM1 = mkRow(), rowM2 = mkRow(), rowM3 = mkRow();   // 1줄: 장전 각도 · 내리기 각도 / 2줄: 지금 팔 · 바퀴 위치 / 3줄: 지렛대
      box.append(rowB, rowM); bar.appendChild(box);
      const btn = document.createElement('button'); btn.type = 'button'; btn.textContent = f.name;
      btn.style.cssText = 'padding:5px 14px; border-radius:10px; border:0; background:#dc2626; color:#fff; font-weight:800;';
      rowB.appendChild(btn); btns.push(btn);
      const SKEY = 'asmFireSet:' + (def && def.id) + ':' + f.name;
      let laneA = 0; const lpv = f.lanePivot || [0, 0, 0];   // 레인(지렛대) 기울기 — 바퀴는 레인 위에 얹혀 같이 기운다(S.c 는 기울기 전 레인 기준 좌표)
      const mvW = (v) => { const c = Math.cos(laneA), sn = Math.sin(laneA); b.moveParts(whIdx, [c * v[0] - sn * v[1], sn * v[0] + c * v[1], v[2]]); };
      const wcW = () => { const c = Math.cos(laneA), sn = Math.sin(laneA), dx = S.c[0] - lpv[0], dy = S.c[1] - lpv[1]; return [lpv[0] + c * dx - sn * dy, lpv[1] + sn * dx + c * dy, S.c[2]]; };
      let levForce = null, levSnap = null; const showLev = (v) => { levForce = v; levSnap = S.c.slice(); };   // 확정·▼▲ 로 정한 각도를 바로 보여 준다(바퀴가 다시 움직이면 바퀴 위치 기준으로 돌아간다)
      let whOff = 0, whLimit = null, levUp = 20, levEnd = 0, downAng = 15, startAngV = f.startAng == null ? 35 : f.startAng;
      try { const sv0 = JSON.parse(localStorage.getItem(SKEY) || 'null'); if (sv0) { if (isFinite(sv0.ang)) startAngV = sv0.ang; if (sv0.wl != null && isFinite(sv0.wl)) whLimit = sv0.wl; if (sv0.lu != null && isFinite(sv0.lu)) levUp = sv0.lu; if (sv0.le != null && isFinite(sv0.le)) levEnd = sv0.le; if (sv0.dn != null && isFinite(sv0.dn)) downAng = sv0.dn; } } catch (e) { /* 저장값 없음 */ }
      if (whLimit != null) whOff = whLimit;   // 확정한 바퀴 위치가 있으면 그 값에서 시작
      const CBASE = f.contactAng == null ? 15 : f.contactAng, CSLOPE = 0.5, UPLIM = f.upLimit == null ? 55 : f.upLimit;
      const contactAng = (off) => CBASE + Math.max(0, -off) * CSLOPE;   // 팔이 바퀴 위에 얹히는(닿는) 각도 — 바퀴가 위로 갈수록 팔이 더 들려 있어야 한다
      const GREEN = '#16a34a', GRAY = '#9ca3af';   // 확정 버튼: 눌러 확정하면 회색, 칸의 값을 다시 고치면 초록으로 돌아온다
      const confirmStyle = (ok, inp) => { ok.style.background = GRAY; ok.addEventListener('click', () => { ok.style.background = GRAY; }); if (inp) inp.addEventListener('input', () => { ok.style.background = GREEN; }); };
      const saveSet = async () => {   // 확정 저장: 시작 팔 각도·바퀴 위치를 이 브라우저와(관리자면) DB 에 남긴다
        const val = { ang: startAngV, wl: whLimit, lu: levUp, le: levEnd, dn: downAng };
        try { localStorage.setItem(SKEY, JSON.stringify(val)); } catch (e) { /* 저장 못 해도 화면은 계속 */ }
        if (FD.show) pushDefaults();   // 기본값 체크 중이면 확정한 값을 기본값에도 반영
        const b2 = bridge(); if (b2 && b2.checkStore && def && window.__ivsIsAdmin && window.__ivsIsAdmin()) { try { await b2.checkStore.set(def.id, def.steps.length, 'fireset:' + f.name, 'ok', JSON.stringify(val)); } catch (e) { notice('저장에 실패했습니다: ' + e.message); } }
      };
      const rl = (fpath || []).filter((q) => Math.hypot(q.vec[0], q.vec[1], q.vec[2]) > 60)[0], rv = rl ? rl.vec : [1, 0, 0], rn = Math.hypot(rv[0], rv[1], rv[2]) || 1, rdir = rv.map((x) => x / rn);   // 레인 방향   // 장전(와인드업): 팔이 공 반대쪽으로 올라간다 — 발사 때 도는 방향(swing)의 반대
      const tot = [0, 0, 0]; (fpath || []).forEach((q) => { for (let i = 0; i < 3; i++) tot[i] += q.vec[i]; });
      const toStart = () => { mvW( tot); S.c = (S.home || f.wheelCenter).map((x, i) => x + tot[i]); S.swung = true; S.D = tot.slice(); S.spin = 0; S.atStart = true; };   // 시작 모습: 바퀴는 레인 아래 바닥 쪽에 놓여 있다
      const angEl = document.createElement('span'); angEl.style.cssText = 'display:inline-flex; align-items:center; gap:3px; font-weight:800; color:#7c2d12;';
      const angIn = document.createElement('input'); angIn.type = 'number'; angIn.step = 1; angIn.min = 0; angIn.max = 150; angIn.style.cssText = 'width:60px; padding:2px 4px; font-weight:800;'; angIn.title = '숫자를 넣고 Enter 를 누르면 팔이 바로 그 각도로 움직입니다(저장은 안 됨)';
      const angOk = document.createElement('button'); angOk.type = 'button'; angOk.textContent = '확정'; angOk.style.cssText = 'padding:4px 10px; border-radius:8px; border:0; background:#16a34a; color:#fff; font-weight:800;';
      const touchEl = document.createElement('span'); touchEl.style.cssText = 'font-weight:600; font-size:11.5px; color:#6b7280;'; angEl.append('지금 팔 ', angIn, '°', touchEl);
      const upd = () => { if (document.activeElement !== angIn) angIn.value = Math.round(S.ang * 10) / 10; touchEl.textContent = '(바퀴에 닿는 각도 약 ' + Math.round(CBASE + Math.max(0, -whOff) * CSLOPE) + '°)'; };   // 입력 중이 아니면 현재 각도를 보여 준다
      const armStart = () => { const A0 = startAngV; if (A0) { rot(armIdx, pv, ax, rad(A0)); S.ang = A0; upd(); } };   // 시작 모습: 팔을 든 채
      const reset = (keepTop, keepArm) => {   // 거꾸로: 공 회전 → 공 이동 → 팔 각도
        if (S.ang && !keepArm) { rot(armIdx, pv, ax, -rad(S.ang)); S.ang = 0; upd(); }   // 올라가 있던 팔은 −sw 방향이 아닌 부호 반대로 내린다(아래 up 정의와 같은 부호)
        if (!S.swung) return;
        rot(whIdx, wcW(), ax, -S.spin); mvW( S.D.map((v) => -v));
        const c = S.c.map((v, i) => v - S.D[i]); if (f.carry !== false) rot(whIdx, pv, ax, -rad(f.swing)); S.swung = false; S.c = (S.home || f.wheelCenter || c).slice(); S.D = [0, 0, 0]; S.spin = 0; S.atStart = false;
        if (!keepTop) { { const hv = f.wheelCenter.map((x, i) => x - S.c[i]); mvW(hv); S.c = f.wheelCenter.slice(); S.home = null; } }   // 시작·원위치 모습 = 책 완성 사진(팔 0°, 바퀴는 레인 윗끝). 발사·장전·바퀴 올리기 버튼은 저장값 그대로
      };
      resets.push(reset);
      const armTo = async (target) => { const from = S.ang, d0 = target - from; if (!d0) return; await tween(Math.max(250, Math.abs(d0) * 14), (d) => { rot(armIdx, pv, ax, rad(d0) * d); }); S.ang = target; upd(); };   // 각도(도)까지 부드럽게
      const angW = (label, getV, setV) => {   // 각도 칸 + 확정: 확정하면 팔이 그 각도로 움직이고 저장된다
        const w = document.createElement('span'); w.style.cssText = 'display:inline-flex; align-items:center; gap:3px; font-weight:700; color:#7f1d1d; font-size:12px;';
        const inp = document.createElement('input'); inp.type = 'number'; inp.step = 1; inp.min = 0; inp.max = 150; inp.value = getV(); inp.style.cssText = 'width:60px; padding:2px 4px; font-weight:800;';
        const ok = document.createElement('button'); ok.type = 'button'; ok.textContent = '확정'; ok.style.cssText = 'padding:4px 10px; border-radius:8px; border:0; background:#16a34a; color:#fff; font-weight:800;';
        ok.onclick = async () => { if (fireBusy) return; const v = Math.max(0, Math.min(150, parseFloat(inp.value))); if (isNaN(v)) { inp.value = getV(); return; } inp.value = v; inp.blur(); setV(v); lock(true); try { await armTo(v); } finally { lock(false); } saveSet(); upd(); };
        inp.onkeydown = (e) => { if (e.key === 'Enter') ok.click(); };
        confirmStyle(ok, inp); w.append(label + ' ', inp, '°', ok); btns.push(ok); return { w, inp, ok };
      };
      const { w: loadW, inp: loadIn, ok: loadOk } = angW('장전 각도', () => startAngV, (v) => { startAngV = v; });
      const { w: downW, inp: downIn, ok: downOk } = angW('내리기 각도', () => downAng, (v) => { downAng = v; });
      angIn.onchange = async () => { if (fireBusy) return; const v = Math.max(0, Math.min(150, parseFloat(angIn.value))); if (isNaN(v)) { upd(); return; } angIn.blur(); lock(true); try { await armTo(v); } finally { lock(false); } upd(); };   // 지금 팔 칸에 숫자를 넣으면 바로 움직인다
      const armDown = async () => { await armTo(0); };   // 발사 전에 팔을 맨 아래(원래 자세)로
      const armHold = (btnEl, dir, fld) => {   // 누르고 있는 동안 팔이 움직이고(▲ 올림 / ▼ 내림), 떼면 멈춘 각도가 칸에 채워진다(초록 = 아직 저장 안 됨). 저장은 확정
        let raf = 0, last = 0, on = false;
        const step = (now) => { if (!raf) return; const dt = Math.min(50, now - last) / 1000; last = now; const nxt = Math.max(0, Math.min(150, S.ang + dir * 40 * dt)), dd = nxt - S.ang; if (dd) { rot(armIdx, pv, ax, rad(dd)); S.ang = nxt; upd(); } raf = requestAnimationFrame(step); };
        const stop = () => { if (!on) return; on = false; if (raf) { cancelAnimationFrame(raf); raf = 0; } fld.value = Math.round(S.ang * 10) / 10; fld.dispatchEvent(new Event('input', { bubbles: true })); };
        btnEl.addEventListener('pointerdown', (e) => { if (fireBusy) return; e.preventDefault(); try { btnEl.setPointerCapture(e.pointerId); } catch (x) {} on = true; last = performance.now(); raf = requestAnimationFrame(step); });
        ['pointerup', 'pointercancel', 'lostpointercapture', 'pointerleave'].forEach((ev) => btnEl.addEventListener(ev, stop));
      };
      const putWheel = async () => {   // 바퀴놓기: 바퀴를 레인 아래 바닥 쪽에 놓고, 레인을 따라 구르며 윗끝 자리까지 올라간다
        const tgt = f.wheelCenter.map((x, i) => x + whOff * rdir[i]);
        if (!S.swung) toStart();   // 이미 윗끝이면 아래에서 다시 시작
        const mv = tgt.map((x, i) => x - S.c[i]), len = Math.hypot(mv[0], mv[1], mv[2]), sgn = mv[0] * rdir[0] + mv[1] * rdir[1] + mv[2] * rdir[2];
        await tween(Math.max(600, len * 4), (d) => { const v = mv.map((x) => x * d); mvW( v); S.c = S.c.map((x, i) => x + v[i]); rot(whIdx, wcW(), ax, -(sgn * d) / (f.wheelR || 38)); }, (t) => t);
        S.swung = false; S.c = tgt.slice(); S.home = tgt.slice(); S.D = [0, 0, 0]; S.spin = 0; S.atStart = false;
      };
      const wheelHold = (x, dir) => {   // 누르고 있는 동안 바퀴가 레인을 구르고(▲ 위로 / ▼ 아래로), 떼면 그 자리에 놓이고 위치가 칸에 채워진다(초록 = 아직 저장 안 됨)
        let raf = 0, last = 0, on = false, tgt = f.wheelCenter.slice();
        const place = () => { on = false; whOff = Math.round(((S.c[0] - f.wheelCenter[0]) * rdir[0] + (S.c[1] - f.wheelCenter[1]) * rdir[1] + (S.c[2] - f.wheelCenter[2]) * rdir[2]) * 10) / 10; offIn.value = whOff; offIn.dispatchEvent(new Event('input', { bubbles: true })); S.swung = false; S.home = S.c.slice(); S.D = [0, 0, 0]; S.spin = 0; S.atStart = false; upd(); };
        const stop = () => { if (!on) return; if (raf) { cancelAnimationFrame(raf); raf = 0; } place(); };
        const step = (now) => {
          if (!raf) return; const dt = Math.min(50, now - last) / 1000; last = now;
          const dv = tgt.map((t, i) => t - S.c[i]), dist = Math.hypot(dv[0], dv[1], dv[2]), mvl = Math.min(dist, 130 * dt);
          if (mvl > 0) { const v = dv.map((q) => q / dist * mvl); mvW(v); S.c = S.c.map((q, i) => q + v[i]); const sgn = (v[0] * rdir[0] + v[1] * rdir[1] + v[2] * rdir[2]); rot(whIdx, wcW(), ax, -sgn / (f.wheelR || 38)); }
          if (dist - mvl < 0.01) { raf = 0; place(); return; }
          raf = requestAnimationFrame(step);
        };
        x.addEventListener('pointerdown', (e) => { if (fireBusy) return; e.preventDefault(); try { x.setPointerCapture(e.pointerId); } catch (z) {} on = true; tgt = dir < 0 ? f.wheelCenter.map((q, i) => q - UPLIM * rdir[i]) : f.wheelCenter.map((q, i) => q + tot[i]); if (!S.swung) { S.swung = true; S.D = S.c.map((q, i) => q - (S.home || f.wheelCenter)[i]); } last = performance.now(); raf = requestAnimationFrame(step); });
        ['pointerup', 'pointercancel', 'lostpointercapture', 'pointerleave'].forEach((ev) => x.addEventListener(ev, stop));
      };
      const mk = (label, bg, fn) => { const x = document.createElement('button'); x.type = 'button'; x.textContent = label; x.style.cssText = 'padding:5px 12px; border-radius:10px; border:0; color:#fff; font-weight:800; background:' + bg + ';'; x.onclick = async () => { if (fireBusy) return; lock(true); try { await fn(); } finally { lock(false); } }; rowB.insertBefore(x, btn); btns.push(x); };
      const nm = f.name.replace(' 발사', '').replace('발사', '');   // "1번"
      rowM2.appendChild(angEl); upd();
      const offIn = document.createElement('input'); offIn.type = 'number'; offIn.step = 5; offIn.value = whOff; offIn.style.cssText = 'width:60px; padding:2px 4px; font-weight:800;';
      const offOk = document.createElement('button'); offOk.type = 'button'; offOk.textContent = '확정'; offOk.style.cssText = 'padding:4px 10px; border-radius:8px; border:0; background:#16a34a; color:#fff; font-weight:800;';
      const offW = document.createElement('span'); offW.style.cssText = 'display:inline-flex; align-items:center; gap:3px; font-weight:700; color:#7f1d1d; font-size:12px;'; offW.append('바퀴 위치(레인 방향 mm) ', offIn, offOk);
      offOk.onclick = async () => {   // 확정: 입력한 위치로 바퀴를 옮기고 저장한다(바퀴가 윗끝에 있을 때)
        if (fireBusy) return; let v = parseFloat(offIn.value); if (isNaN(v)) { offIn.value = whOff; return; } v = Math.max(v, -(f.upLimit == null ? 55 : f.upLimit)); offIn.value = v;   // 레인 위쪽 끝보다 위로는 못 간다
        whLimit = v; lock(true); try { const old = whOff; whOff = v; if (!S.swung) { const mv = rdir.map((q) => q * (v - old)); await tween(400, (d) => { const w = mv.map((x) => x * d); mvW( w); S.c = S.c.map((x, i) => x + w[i]); }, (t) => t); S.home = S.c.slice(); } } finally { lock(false); }
        saveSet(); upd();
      };
      confirmStyle(offOk, offIn);
      offIn.onkeydown = (e) => { if (e.key === 'Enter') offOk.click(); };
      btns.push(offOk);
      const holdBtn = (txt, attach) => { const x = document.createElement('button'); x.type = 'button'; x.textContent = txt; x.title = '누르고 있는 동안 움직입니다'; x.style.cssText = 'padding:4px 10px; border-radius:8px; border:0; background:#6b7280; color:#fff; font-weight:800; touch-action:none; user-select:none;'; attach(x); btns.push(x); return x; };
      const grp = (...kids) => { const g = document.createElement('div'); g.style.cssText = 'display:none; align-items:center; gap:8px; flex-wrap:wrap; padding:4px 8px; background:#fff7ed; border-radius:8px;'; g.append(...kids); return g; };
      const panels = {
        load: grp(loadW, holdBtn('▲ 올림', (x) => armHold(x, 1, loadIn)), holdBtn('▼ 내림', (x) => armHold(x, -1, loadIn))),
        down: grp(downW, holdBtn('▲ 올림', (x) => armHold(x, 1, downIn)), holdBtn('▼ 내림', (x) => armHold(x, -1, downIn))),
        wheel: grp(offW, holdBtn('▲ 위로', (x) => wheelHold(x, -1)), holdBtn('▼ 아래로', (x) => wheelHold(x, 1)))
      };
      rowM1.append(panels.load, panels.down, panels.wheel);
      const rollWheelTo = async (off) => {   // 바퀴를 레인을 따라 굴려 off 위치(레인 방향 mm)에 놓는다
        const tgt = f.wheelCenter.map((x, i) => x + off * rdir[i]); whOff = off; offIn.value = whOff;
        const mv = tgt.map((x, i) => x - S.c[i]), len = Math.hypot(mv[0], mv[1], mv[2]), sgn = mv[0] * rdir[0] + mv[1] * rdir[1] + mv[2] * rdir[2];
        if (len > 0.5) await tween(Math.max(500, len * 4), (d) => { const v = mv.map((x) => x * d); mvW(v); S.c = S.c.map((x, i) => x + v[i]); rot(whIdx, wcW(), ax, -(sgn * d) / (f.wheelR || 38)); }, (t) => t);
        S.swung = false; S.c = tgt.slice(); S.home = tgt.slice(); S.D = [0, 0, 0]; S.spin = 0; S.atStart = false; upd();
      };
      const modeBtns = {};
      const setMode = (k) => { Object.keys(panels).forEach((q) => { panels[q].style.display = q === k ? 'flex' : 'none'; modeBtns[q].style.outline = q === k ? '3px solid #111827' : 'none'; }); };
      const mkMode = (k, label, bg, onSel) => { const x = document.createElement('button'); x.type = 'button'; x.textContent = label; x.style.cssText = 'padding:5px 12px; border-radius:10px; border:0; color:#fff; font-weight:800; background:' + bg + ';'; x.onclick = async () => { if (fireBusy) return; setMode(k); lock(true); try { await onSel(); } finally { lock(false); } }; rowB.insertBefore(x, btn); btns.push(x); modeBtns[k] = x; };
      mkMode('load', nm + ' 장전', '#f97316', async () => { if (conf.load) await armTo(startAngV); });   // 확정한 값이 있을 때만(색이 들어와 있을 때만) 그 각도로 움직인다   // 고르면 저장된 장전 각도로 간 뒤, 아래 칸·▲▼ 로 조정하고 확정
      mkMode('wheel', nm + ' 바퀴 올리기', '#0ea5e9', async () => { if (conf.wheel) await rollWheelTo(whLimit); });   // 확정한 위치가 있을 때만(색이 들어와 있을 때만) 그 위치로 굴러간다(회색이면 제자리)
      mkMode('down', nm + ' 내리기', '#8b5cf6', async () => { if (conf.down) await armTo(downAng); });
      setMode('load');
      const levIn = document.createElement('input'); levIn.type = 'number'; levIn.readOnly = true; levIn.style.cssText = 'width:56px; padding:2px 4px; font-weight:800; background:#f3f4f6;';   // 지금 지렛대 각도(읽기 전용)
      const levW = document.createElement('span'); levW.style.cssText = 'display:inline-flex; align-items:center; gap:3px; font-weight:700; color:#7f1d1d; font-size:12px;'; levW.append('지렛대 지금 ', levIn, '°');
      const levField = (label, getV, setV) => {   // 각도 칸 + ▼▲(누르는 동안 조절) + 확정(저장). 지렛대: + 는 위쪽(팔 쪽)이 내려가고 아래쪽이 올라온다
        const w = document.createElement('span'); w.style.cssText = 'display:inline-flex; align-items:center; gap:3px; font-weight:700; color:#7f1d1d; font-size:12px;';
        const inp = document.createElement('input'); inp.type = 'number'; inp.step = 0.5; inp.value = getV(); inp.style.cssText = 'width:56px; padding:2px 4px; font-weight:800;';
        const hb2 = (t, dir) => { const x = document.createElement('button'); x.type = 'button'; x.textContent = t; x.style.cssText = 'padding:4px 8px; border-radius:8px; border:0; background:#8b5cf6; color:#fff; font-weight:800; touch-action:none; user-select:none;';
          let raf = 0, last = 0, on = false;
          let cur = null;
          const step = (now) => { if (!raf) return; const dt = Math.min(50, now - last) / 1000; last = now; cur = Math.max(0, Math.min(30, cur + dir * 15 * dt)); showLev(cur); inp.value = Math.round(cur * 10) / 10; raf = requestAnimationFrame(step); };
          const stop = () => { if (!on) return; on = false; if (raf) { cancelAnimationFrame(raf); raf = 0; } inp.value = Math.round(cur * 10) / 10; inp.dispatchEvent(new Event('input', { bubbles: true })); };   // 저장은 확정을 눌러야 된다
          x.addEventListener('pointerdown', (e) => { e.preventDefault(); try { x.setPointerCapture(e.pointerId); } catch (z) {} on = true; { const t = parseFloat(inp.value); cur = isNaN(t) ? getV() : t; } last = performance.now(); raf = requestAnimationFrame(step); });
          ['pointerup', 'pointercancel', 'lostpointercapture', 'pointerleave'].forEach((ev) => x.addEventListener(ev, stop)); return x; };
        const ok = document.createElement('button'); ok.type = 'button'; ok.textContent = '확정'; ok.style.cssText = 'padding:4px 10px; border-radius:8px; border:0; background:#16a34a; color:#fff; font-weight:800;';
        ok.onclick = () => { const v = parseFloat(inp.value); if (isNaN(v)) { inp.value = getV(); return; } setV(Math.max(0, Math.min(30, v))); showLev(getV()); inp.value = getV(); inp.blur(); saveSet(); };
        inp.onkeydown = (e) => { if (e.key === 'Enter') ok.click(); };
        confirmStyle(ok, inp); w.append(label + ' ', hb2('▼', 1), hb2('▲', -1), inp, '°', ok); return { w, inp, ok };
      };
      const { w: luW, inp: luIn, ok: luOk } = levField('바퀴 올렸을 때', () => levUp, (v) => { levUp = v; });
      const { w: leW, inp: leIn, ok: leOk } = levField('바퀴 굴러간 최종', () => levEnd, (v) => { levEnd = v; });
      rowM2.appendChild(levW);
      panels.lu = grp(luW); panels.le = grp(leW); rowM1.append(panels.lu, panels.le);   // 지렛대도 같은 방식: 고르고 → ▼▲ 로 조정 → 확정
      mkMode('lu', nm + ' 지렛대(올렸을 때)', '#7c3aed', async () => { if (conf.lu) showLev(levUp); });
      mkMode('le', nm + ' 지렛대(굴러간 최종)', '#7c3aed', async () => { if (conf.le) showLev(levEnd); });
      setMode('load');
      const MC = { load: '#f97316', wheel: '#0ea5e9', down: '#8b5cf6', lu: '#7c3aed', le: '#7c3aed' };   // 모드 버튼: 확정 전엔 회색, 확정하면 제 색
      let sv1 = null; try { sv1 = JSON.parse(localStorage.getItem(SKEY) || 'null'); } catch (e) { /* 저장값 없음 */ }
      const conf = { load: !!(sv1 && sv1.ang != null), down: !!(sv1 && sv1.dn != null), wheel: !!(sv1 && sv1.wl != null), lu: !!(sv1 && sv1.lu != null), le: !!(sv1 && sv1.le != null) };
      const paintMode = (k) => { modeBtns[k].style.background = conf[k] ? MC[k] : '#9ca3af'; };
      const bindMode = (k, ok, inp) => { ok.addEventListener('click', () => { conf[k] = true; paintMode(k); }); inp.addEventListener('input', () => { conf[k] = false; paintMode(k); }); paintMode(k); };
      bindMode('load', loadOk, loadIn); bindMode('down', downOk, downIn); bindMode('wheel', offOk, offIn); bindMode('lu', luOk, luIn); bindMode('le', leOk, leIn);
      btn.onclick = async () => {
        if (fireBusy) return; lock(true); await armTo(startAngV); await rollWheelTo(whLimit != null ? whLimit : 0); await armTo(downAng); reset(true, true);   // 발사 = 장전 → 바퀴 올리기 → 내리기 → 발사(확정해 둔 값으로)
        const sw = rad(f.swing), rr = f.wheelR || 38, carry = f.carry !== false, easeOut3 = (t) => 1 - Math.pow(1 - t, 3);
        let armDone, hitDelay = 250;
        if (carry) {   // 팔이 공을 싣고 돌다가 놓는다
          await tween(700, (d) => { rot(armIdx.concat(whIdx), pv, ax, sw * d); });
          const c0 = f.wheelCenter, vx = c0[0] - pv[0], vy = c0[1] - pv[1], ca = Math.cos(sw), sa = Math.sin(sw);
          S.c = [pv[0] + ca * vx - sa * vy, pv[1] + sa * vx + ca * vy, c0[2]]; S.swung = true;
          armDone = tween(600, (d) => { rot(armIdx, pv, ax, -sw * d); }, easeOut3);
        } else {   // 공은 레인 윗끝에 얹혀 있고 팔 끝 막대가 뒤에서 밀며 돌았다가 제자리로 돌아온다
          S.c = (S.home || f.wheelCenter).slice(); S.swung = true;
          const lift = 12, held = S.ang <= Math.max(contactAng(whOff), downAng) + 1, easeIn = (t) => t * t;   // 팔이 중력으로 내려와 바퀴를 잡고 있다 → 팔이 살짝 들리면 바퀴가 풀려 굴러가고, 팔은 다시 중력으로 내려온다
          hitDelay = held ? 350 : 0;
          armDone = (held ? tween(350, (d) => { rot(armIdx, pv, ax, rad(lift) * d); }) : Promise.resolve()).then(() => new Promise((r) => setTimeout(r, held ? 500 : 0))).then(() => { const a1 = S.ang + (held ? lift : 0); return tween(Math.max(300, a1 * 9), (d) => { rot(armIdx, pv, ax, -rad(a1) * d); }, easeIn); }).then(() => { S.ang = 0; upd(); });
        }
        const path = (async () => {
          if (!carry) await new Promise((r) => setTimeout(r, hitDelay));
          const _E = f.wheelCenter.map((q, i) => q + tot[i]), _v = _E.map((q, i) => q - S.c[i]), _l = Math.hypot(_v[0], _v[1], _v[2]), _tl = Math.hypot(tot[0], tot[1], tot[2]) || 1;
          const segs = _l > 5 ? [{ vec: _v, ms: Math.max(500, 1700 * _l / _tl) }] : [];   // 지금 바퀴 자리에서 레인 아래 끝까지
          for (let si = 0; si < segs.length; si++) {
            const seg = segs[si], len = Math.hypot(seg.vec[0], seg.vec[1], seg.vec[2]), isRoll = len > 60;
            await tween(seg.ms, (d) => {
              const v = seg.vec.map((x) => x * d); mvW( v); S.c = S.c.map((x, i) => x + v[i]); S.D = S.D.map((x, i) => x + v[i]);
              if (isRoll) { const sp = -len * d / rr; rot(whIdx, wcW(), ax, sp); S.spin += sp; }
            }, isRoll ? (t) => t : ease);
          }
        })();
        await Promise.all([armDone, path]); lock(false);
      };
      offIn.value = whOff;   // 처음 모습 = 책 완성 사진(모델 기본 자세: 팔 0°, 바퀴는 레인 윗끝) — 완성 화면은 항상 책 자세로 시작
         // 지렛대: 바퀴가 받침 관절 위쪽에 있으면 레인 위쪽이 내려가고 아래쪽이 올라간다(반대면 반대로). 최대 LT°. 각도 칸에 확정하면 그 각도로 고정
      const follow = () => { if (!bar.isConnected) return; if (levForce != null && levSnap && (Math.abs(S.c[0] - levSnap[0]) + Math.abs(S.c[1] - levSnap[1]) + Math.abs(S.c[2] - levSnap[2])) > 0.5) levForce = null; if (laneIdx.length) { const dist = (S.c[0] - lpv[0]) * rdir[0] + (S.c[1] - lpv[1]) * rdir[1] + (S.c[2] - lpv[2]) * rdir[2], th = rad(levForce != null ? levForce : levEnd + (levUp - levEnd) * Math.max(0, Math.min(1, -dist / 25))),   // 바퀴가 위로 올라 있으면 '올렸을 때' 각도, 굴러 내려가 아래에 있으면 '굴러간 최종' 각도 (그 사이는 위치에 따라)
        dd = th - laneA; if (Math.abs(dd) > 1e-4) { rot(laneIdx, lpv, ax, dd); rot(whIdx, lpv, ax, dd); laneA = th; } if (document.activeElement !== levIn) levIn.value = Math.round(laneA * 1800 / Math.PI) / 10; } requestAnimationFrame(follow); };
      requestAnimationFrame(follow);
      collectFns.push(() => ({ name: f.name, v: { ang: conf.load ? startAngV : null, wl: conf.wheel ? whLimit : null, lu: conf.lu ? levUp : null, le: conf.le ? levEnd : null, dn: conf.down ? downAng : null } }));   // 확정한 것만 기본값으로
      applyFns.push(() => {   // 기본값이 켜져 있으면 관리자가 확정한 값으로 시작 모습을 맞춘다
        const v = FD.show && FD.vals[f.name]; if (!v) return;
        if (v.ang != null) startAngV = v.ang; if (v.dn != null) downAng = v.dn; if (v.lu != null) levUp = v.lu; if (v.le != null) levEnd = v.le; if (v.wl != null) { whLimit = v.wl; whOff = whLimit; }
        loadIn.value = startAngV; downIn.value = downAng; luIn.value = levUp; leIn.value = levEnd; offIn.value = whOff;
        conf.load = v.ang != null; conf.down = v.dn != null; conf.wheel = v.wl != null; conf.lu = v.lu != null; conf.le = v.le != null; Object.keys(conf).forEach(paintMode);
        if (!fireBusy && S.atStart) reset();
      });
      (async () => {   // 관리자가 DB 에 확정 저장한 값이 있으면 그걸로 시작 모습을 맞춘다
        const b2 = bridge(); if (!b2 || !b2.checkStore || !b2.checkStore.loadFull || !def) return;
        try { const row = ((await b2.checkStore.loadFull(def.id)) || []).find((r) => r && r.issue_key === 'fireset:' + f.name); if (!row) return; const v = JSON.parse(row.note || 'null'); if (!v) return;
          if (isFinite(v.ang)) startAngV = v.ang; if (v.wl != null && isFinite(v.wl)) { whLimit = v.wl; whOff = whLimit; offIn.value = whOff; } conf.load = conf.load || v.ang != null; conf.down = conf.down || v.dn != null; conf.wheel = conf.wheel || v.wl != null; conf.lu = conf.lu || v.lu != null; conf.le = conf.le || v.le != null; Object.keys(conf).forEach(paintMode); if (v.lu != null && isFinite(v.lu)) levUp = v.lu; if (v.le != null && isFinite(v.le)) levEnd = v.le; if (typeof luIn !== 'undefined') { luIn.value = levUp; leIn.value = levEnd; } if (v.dn != null && isFinite(v.dn)) { downAng = v.dn; downIn.value = downAng; } loadIn.value = startAngV; offIn.value = whOff; if (!fireBusy && S.atStart && !S.moved) { reset(); } } catch (e) { /* DB 값 없음 */ }
      })();
    });
    if (isAdm2()) {   // 관리자 전용 — 학생에게는 보이지 않는다
      const lab = document.createElement('label'); lab.style.cssText = 'display:inline-flex; align-items:center; gap:5px; font-weight:700; font-size:12.5px; color:#7f1d1d; padding:3px 8px; background:#fff; border:1px solid #fca5a5; border-radius:8px; cursor:pointer;';
      cbEl = document.createElement('input'); cbEl.type = 'checkbox'; cbEl.checked = FD.show;
      cbEl.onchange = () => { FD.show = cbEl.checked; pushDefaults(); };
      lab.append(cbEl, '기본값 (체크 = 확정한 값을 학생에게 보여줌 / 해제 = 학생이 직접 설정)'); bar.appendChild(lab);
    }
    const rb = document.createElement('button'); rb.type = 'button'; rb.className = 'ghost'; rb.textContent = '원위치'; rb.style.cssText = 'padding:3px 10px;';
    rb.onclick = () => { if (fireBusy) return; resets.forEach((r) => r()); };   // 원위치 = 시작 모습
    bar.appendChild(rb); btns.push(rb);
    const hint = document.createElement('span'); hint.style.cssText = 'font-weight:600; color:#991b1b;'; hint.textContent = fs[0].hint || ''; bar.appendChild(hint);
  }
  // 고무줄(step.bands)은 만든 번호부터 뒤 번호에도 이어서 그린다. bandsHideAt: 몸이 창고에 들어가 안 보이는 번호, bandsEnd: 줄을 푸는 번호.
  function bandsAt(n) {
    for (let k = Math.min(n, def.steps.length); k >= 1; k--) {
      const st = (n > def.steps.length && def.finalBands) ? { bands: def.finalBands } : (def.steps[k - 1] || {});   // finalBands = 완성 화면 전용 줄(팔을 눕힌 완성 모습 등)
      if (st.guideOnly && k !== n) continue;   // 안내 그림 번호(서보 영점 등)의 선은 그 번호에서만 — 뒤 번호에 선·잭이 남지 않게
      if (st.bands) {
        if ((st.bandsHideAt || []).indexOf(n) >= 0) return [];
        const xf = window.IVS_MATES.xformAt(def, n);   // 부품처럼 줄도 xform(전체 이동·회전)을 같이 받는다 — 안 그러면 31번처럼 부품만 올라가고 줄이 제자리에 남는다
        const lf = (def.lift && Number(def.lift[n])) || 0;   // 번호 lift(화면 전체 올림, 부품·안내와 같이) — 줄도 같이 올린다(안 그러면 31번부터 부품만 올라가고 고무줄이 아래에 남는다)
        const mv0 = (v) => { if (!xf) return v; const w = mvec(xf.m, v); return [w[0] + xf.t[0], w[1] + xf.t[1], w[2] + xf.t[2]]; };
        const mv = (v) => { const w = mv0(v); return lf ? [w[0], w[1] + lf, w[2]] : w; };
        const xfE = lf ? { t: [xf ? xf.t[0] : 0, (xf ? xf.t[1] : 0) + lf, xf ? xf.t[2] : 0] } : xf;   // elasticPts 는 xf.t 만 쓴다
        const hel = ((def.hinges || []).find((h) => h.elastic) || {}).elastic;
        return st.bands.map((b) => Object.assign({}, b, { pts: (b.tight && hel && hingeActive ? elasticPts(hel, hingeAng.arm, xfE) : (b.pts || []).map(mv)) }));
      }
      if (st.bandsEnd) return [];
    }
    return [];
  }
  // 고무줄 선택 필드 follow: "만든번호:부품순서"(moveMade 키) — 그 부품이 제자리(at)에서 벗어난 만큼 design.html 이 줄을 같이 옮긴다. follow 없는 줄은 그대로.
  function followBands(bands, list) {
    return bands.map((x) => { if (!x.follow) return x; const i = list.findIndex((d) => d.key === x.follow); return Object.assign({}, x, { follow: i < 0 ? null : { i, at: (list[i].final || list[i].pos).slice() } }); });
  }
  function buildList(target) {
    const b = bridge();
    const list = [];
    const guides = [];
    const missing = [];
    let storedThumb = null, storedEff = 0; const storedEffBy = {}, storedThumbBy = {}, storedSlotOvr = {}; // storedSlotOvr: 부품에 slot 을 직접 적은 보관 묶음의 창고(만든 단계의 창고 대신)
    const storedTypes = {}; // 창고에 들어간 부품도 이미 쓴 부품이다 → 사용 부품 숫자·목록에 넣는다(종류 → 개수)
    const stored = {};
    const deferredShift = []; // 화살표 시작점을 먼저 결합하는 부품(리벳)의 떠 있는 자리로 옮기는 일 — 목록이 다 만들어진 뒤에 한다 // 이 단계에서 화면에서 치워 창고에 넣어 둔 부품(이름 → 개수)
    const n = total();
    const upTo = (target > n && def.finalState) ? def.finalState : Math.min(target, n); // finalState(선택): 완성 화면이 이 번호까지의 상태로 그려진다(마지막 번호가 새 창고로 끝나는 조립도)
    const flipOn = flipActive(target);
    const viewS = (viewSlot !== null && viewSlot !== slotOfStep(upTo)) ? viewSlot : null; // 다른 창고 화면을 보는 중이면 그 창고에 있는 묶음만 그린다
    let viewEff = 0; // 보는 창고의 묶음이 마지막으로 만들어진 단계(예: 창고 0 = 14번) — 그 단계의 마지막 시점으로 보여 준다
    const slotByName = {}, slotOvr = {}; // slotOvr: 보관 이름 → 부품에 직접 적은 창고(복사해서 다른 창고에 보관)
    // hideMade: 이번 단계 데이터에 { 만든 번호: 보관 이름 } 을 적으면 그 번호에서 만든 부품을 이번 단계에서 숨기고 창고에 둔다 — 새 창고에서 새 부분을 시작할 때 앞 번호(이미 ✓ 한 번호) 부품 데이터를 고치지 않고 이 번호에만 적는다(투석기 16번)
    const hideMade = (def.steps[upTo - 1] && def.steps[upTo - 1].hideMade) || null;
    // 부품 하나만 숨기려면 키를 "만든 번호:부품 순서"(예: "3:2", moveMade 키와 같다)로 적는다 — 번호 전체가 아닌 일부(예: 둘째 유닛)만 창고에 둘 때(✓ 번호의 부품 데이터는 못 고친다).
    const hidHere = (p, made, pi) => !!((p.hideAt && p.hideAt.includes(upTo)) || (hideMade && (hideMade[made] !== undefined || (pi !== undefined && hideMade[made + ':' + pi] !== undefined))));
    const storeOf = (p, made, pi) => ((p.hideAt && p.hideAt.includes(upTo)) ? ((p.store && typeof p.store === 'object' ? p.store[upTo] : p.store) || '보관 중') : (hideMade[made] !== undefined ? hideMade[made] : hideMade[made + ':' + pi]));
    if (viewS !== null) def.steps.slice(0, upTo).forEach((s2, si2) => (s2.parts || []).forEach((p2, pi2) => { if (hidHere(p2, si2 + 1, pi2)) { const k2 = storeOf(p2, si2 + 1, pi2); slotByName[k2] = Math.max(slotByName[k2] || 0, effStepOf(p2, si2 + 1, upTo)); if (p2.slot !== undefined && p2.slot !== null) slotOvr[k2] = p2.slot; } }));
    // 부품 번호("리벳 3/14"): design-faces.js 의 규칙 — 조립 MCP(get_part_faces)와 같은 번호
    const { numOf } = window.IVS_FACES.numberParts(def.steps);
    def.steps.slice(0, upTo).forEach((s, si) => {
      (s.parts || []).forEach((pt0, pi) => {
        const pt = flipOn && !pt0.noflip ? flipPt(pt0, target) : pt0; // 뒤집기 전 방향으로 보여 주는 단계(noflip: 로봇과 따로 만드는 손잡이는 그대로)
        const fold = (pt.fold || []).filter((f) => upTo >= f.at).pop();
        const type = b.resolve(pt.n, catId, fold ? fold.deg : 0);
        if (!type) { if (!missing.includes(pt.n)) missing.push(pt.n); return; }
        if (pt.finalHide && target > n) return; // finalHide: 완성 화면에서만 숨기는 부품(교재가 마지막에 분리하라고 한 도구 — 발칸포 장전 손잡이)
        if (pt.finalOnly && target <= n) return; // finalOnly: 완성 화면에서만 보이는 부품(예: 롤링봇 장전한 작은바퀴)
        if (hidHere(pt, si + 1, pi) && /안내 장면$/.test(storeOf(pt, si + 1, pi))) return; // '…안내 장면'은 영점 조절 설명용 부품: 창고에도 사용 부품에도 넣지 않는다
        if (viewS !== null) { // 창고 화면 보기: 보관 중이던 묶음 중 이 창고에 있는 것만 보이고, 지금 작업하던 부품은 숨긴다
          if (!hidHere(pt, si + 1, pi)) return;
          const k3 = storeOf(pt, si + 1, pi);
          if ((slotOvr[k3] !== undefined ? slotOvr[k3] : slotOfStep(slotByName[k3] || 0)) !== viewS) return;
          viewEff = Math.max(viewEff, effStepOf(pt, si + 1, upTo));
        } else if (hidHere(pt, si + 1, pi)) { const pick = (v) => (v && typeof v === 'object' ? v[upTo] : v); const k = storeOf(pt, si + 1, pi); stored[k] = (stored[k] || 0) + 1; storedTypes[type] = (storedTypes[type] || 0) + 1; storedEff = Math.max(storedEff, effStepOf(pt, si + 1, upTo)); storedEffBy[k] = Math.max(storedEffBy[k] || 0, effStepOf(pt, si + 1, upTo)); if (pt.slot !== undefined && pt.slot !== null) storedSlotOvr[k] = pt.slot; if (pick(pt.storeThumb)) { storedThumb = pick(pt.storeThumb); storedThumbBy[k] = storedThumb; } return; } // store·storeThumb 는 글자 하나 또는 {단계번호: 값} // hideAt: 이 단계에서는 따로 보관해 두고 안 보여준다(예: 비행기 6번은 5번까지 만든 본체와 따로 만드는 조립품)
        const useSide = pt.side && upTo < pt.side.until;
        const mvE = window.IVS_moveAt ? window.IVS_moveAt(pt, upTo) : pt.move; // 여러 번 옮긴 부품은 이 단계 이전 가장 마지막 이동
        const moved = mvE && upTo >= mvE.at; // move: 옆자리에서 다 만든 뒤 다른 자리로 한 번 더 옮겨 붙는 단계(예: 풍차 상자를 몸체에 끼우기)
        // move: { at, by } 평행 이동 또는 { at, p, r } 새 자세로 옮기기(회전 포함 — 예: 3륜바이크 7단계 샌드위치를 뒤집어 올림)
        let base = useSide ? pt.side.p : (moved ? (mvE.p || add(pt.p, mvE.by || [0, 0, 0], 1)) : pt.p);
        // lift: 다 만든 묶음(총몸·기둥)이 받침 위에 띄워져 있다가(from~at 직전 단계) at 단계에 위에서 내려와 결합한다(교재 29) — { from, at, by, dir, hover, marks }
        if (pt.lift && !useSide && upTo >= (pt.lift.from || 0) && upTo < pt.lift.at) base = add(base, pt.lift.by || [0, 0, 0], 1);
        if (pt.asideAt && pt.asideAt[upTo]) base = add(base, pt.asideAt[upTo], 1); // asideAt: 이 단계에서는 카메라 밖 옆자리에 치워 둔다(드라마 촬영처럼 화면엔 안 나오지만 옆에 있다) — 다음 단계에서 제자리
        let rot = useSide ? pt.side.r : (moved && mvE.r ? mvE.r : pt.r);
        if (pt.poseAt && pt.poseAt[target]) { base = pt.poseAt[target].p; rot = pt.poseAt[target].r; } // poseAt: 이 단계에서만 다른 자세(회전 포함)로 보여 준다(예: 롤링봇 27·28번은 팔 조립품을 눕혀서 조립 — 앞뒤 단계는 세운 자세)
        // 이번 단계에 새로 놓이거나(또는 옆자리에서 제자리로 들어가는) 부품 — 완성 단계에선 없다
        const isNew = target <= n && (si + 1 === target || (pt.side && pt.side.until === target) || (mvE && mvE.at === target) || (pt.lift && pt.lift.at === target));
        let pos = base;
        // 옆자리 조립품이 제자리로 합쳐지는 단계(settle)에는 settleDir(없으면 dir)로 띄우고, settleMarks(있는 부품만) 자리로 안내한다
        const lowering = !!(pt.lift && pt.lift.at === target); // 위에서 내려와 결합하는 단계
        const mvSrc = lowering ? pt.lift : mvE;
        const moving = !!(mvE && mvE.at === target) || lowering;
        const settling = !!(pt.side && !useSide) || moving;
        const dirH = moving ? mvSrc.dir : (settling ? (pt.settleDir || pt.dir) : pt.dir);
        // 앞 단계에서 만든 부품을 이번 단계에서 "결합되기 전" 모습으로 띄워 보여준다(예: 14단계 T축+기어를 15프레임 위로)
        const ex = pt.explode && pt.explode.step === target ? pt.explode : null;
        if (ex) {
          pos = add(base, ex.offset, 1);
          (ex.marks || []).forEach((m) => guides.push({ from: ex.from, to: m, dir: [0, -1, 0], idx: list.length }));
        }
        if (isNew && pt.seated && !lowering && !(moving && (pt.moveGuide || (mvE && mvE.hover)))) { // mvE.hover: moveMade(move_made)로 묶음과 같이 옮겨지는 seated 부품도 묶음과 같은 hover 로 뜬다(battlebike 22번 축이 제자리에 남던 사고). moveGuide: seated 부품이 move 로 옮겨 붙는 단계에서는 링만 칠하지 않고 화살표도 그린다(꼬마기사 14번 모터)
          // seated: 교재가 이미 꽂아 둔 모양으로 그리는 부품(리벳 등) — 떠서 내려오지 않고 제자리에 두고, 꽂힌 구멍에 초록 원만 칠한다(교재 23·25·27)
          (pt.marks || []).forEach((m) => guides.push({ from: m, to: m, dir: dirH || [0, 1, 0], idx: list.length, ringOnly: true }));
        } else if (isNew && dirH && (pt.noGuide || (moving && mvSrc.noGuide))) { // mvSrc.noGuide: 이 이동 하나에만 화살표가 없다(move_made(noGuide=True)) — 그 부품이 처음 놓인 번호의 화살표는 그대로 남는다
          pos = add(base, dirH, (moving ? (mvSrc.hover || pt.hover) : pt.hover) || HOVER); // noGuide: 받는 판과 함께 떠서 오는 부품(판에 이미 박힌 리벳) — 따로 안내 화살표·점이 없다. 옮겨 붙는 단계(move)에서는 그 이동의 hover 를 따라 같은 묶음과 같이 뜬다(드롭체커 28번: 27번의 판 hover 30 이 남아 25프레임만 블록에서 떨어졌다)
        } else if (isNew && dirH) {
          // 띄우는 거리·돌기가 들어가는 깊이·판 두께는 부품마다 정할 수 있다(T축처럼 길게 꽂히는 것, 두꺼운 부시)
          const hv = moving ? (mvSrc.hover || HOVER) : settling ? (pt.settleHover || HOVER) : (pt.hover || (pt.recv ? HOVER_RECV : HOVER)); // 합쳐지는 묶음은 모두 같은 거리로 띄워야 모양이 흐트러지지 않는다
          const depth = pt.pegDepth || PEG_DEPTH;
          pos = add(base, dirH, hv); // 끼우기 직전: 제자리에서 끼우는 방향으로 띄운다
          const targets = moving ? (mvSrc.marks || []) : settling ? (pt.settleMarks || []) : (pt.marks && pt.marks.length ? pt.marks : (pt.recv ? [] : [base]));   // 안내점(연결점)이 없는 recv 는 부품 중심으로 대신 그리지 않는다 — 중심은 연결점이 아니다(2026-11-08)
          // 화살표는 띄워 놓은 부품의 돌기 끝(구멍에 들어갈 깊이만큼 아래)에서 시작해 구멍 위 원으로 들어간다
          const myOrder = settling ? ((moving && mvSrc.order) || pt.settleOrder || 1) : (pt.joinOrder || 1); // settleOrder: 합쳐지는 묶음이 같은 단계의 다른 부품(리벳)보다 나중에 내려올 때 2. mvSrc.order: 이 이동 하나에만 덮어쓰기(앞 번호의 settleOrder 가 남은 부품, vulcan 40번)
          // 받는 부품(호스트)이 이 점 근처인지(구멍을 받는 recv 부품의 안내점은 '끼워질 돌기 끝'이지 자기가 들고 온 돌기가 아니라서 호스트의 안내점(hmk)으로는 인정하지 않는다 — 14번 큰기어의 T축 끝 때문에 부시 화살표 시작점이 기어 hover 만큼 올라가 허공에 찍혔다, 2026-11-08): 끼우는 방향 축 위로 14 이내이고, 축에서 옆으로 4 이내(옆 구멍의 돌기를 잘못 잡지 않게) — 부품 중심이 아니어도 그 부품의 안내점(제자리 돌기 끝 자리)이 같은 조건이면 호스트다(65mm 긴 축은 끝이 중심에서 32mm 떨어져 있다, 양팔저울 12번 부시)
          const near = (f, m) => { const d = [f[0] - m[0], f[1] - m[1], f[2] - m[2]]; const u = dirH || [0, 1, 0]; const ul = Math.hypot(u[0], u[1], u[2]) || 1; const al = (d[0] * u[0] + d[1] * u[1] + d[2] * u[2]) / ul; return Math.abs(al) < 14 && Math.hypot(d[0] - al * u[0] / ul, d[1] - al * u[1] / ul, d[2] - al * u[2] / ul) < 4; };
          const hostShift = pt.guideShift ? () => pt.guideShift : (m) => { const h = list.find((q) => q.isNew && q.final && (q.order || 1) < myOrder && (near(q.final, m) || (!q.recvHost && q.hmk && q.hmk.some((k) => near(k, m))))); return h ? [h.pos[0] - h.final[0], h.pos[1] - h.final[1], h.pos[2] - h.final[2]] : null; };
          if ((moving ? mvSrc.recv : (settling && pt.settleRecv !== undefined ? pt.settleRecv : pt.recv)) && !pt.pegTarget) { // pegTarget: 구멍 받는 부품이 움직여도 교재처럼 화살표가 고정된 돌기 끝을 향하게 그린다(marks = 고정된 돌기 끝)
            // 구멍을 받는 부품(프레임 등)이 움직일 때: 원은 떠 있는 부품의 구멍에, 화살표는 고정된 돌기 끝에서 그 구멍 쪽으로
            // faceMarks: 돌기 끝이 판 바깥 면과 같은 높이가 아닐 때, 제자리에 끼운 뒤 판 바깥 면의 구멍 자리
            const faces = !settling && pt.faceMarks ? pt.faceMarks : targets;
            // 같은 단계에서 먼저 결합하는 부품(예: 리벳, joinOrder 가 더 작음)의 돌기에 끼우는 경우, 그 부품은 아직 떠 있으니 화살표는 떠 있는 돌기 끝에서 시작한다(사용자 지시 2026-10-04: 리벳이 중간에 보이고 위쪽 화살표는 리벳에서 끝난다)
            targets.forEach((m, i) => { const g = { from: m, to: add(faces[i] || m, dirH, hv), dir: dirH, idx: list.length, both: pt.thick || 5 }; guides.push(g); deferredShift.push(() => { const sh = hostShift(m); if (sh) g.from = add(m, sh, 1); }); }); // 호스트(리벳)가 이 부품보다 뒤 단계 목록에 있어도 찾도록 목록을 다 만든 뒤 옮긴다
          } else {
            targets.forEach((m) => { const sh = hostShift(m) || [0, 0, 0]; guides.push({ from: add(m, dirH, hv - depth), to: add(m, sh, 1), dir: dirH, idx: list.length, stop: hostShift(m) ? 2.5 : 0 }); }); // 받는 부품이 먼저 떠 있으면(예: 판 위 리벳) 점도 떠 있는 구멍에
          }
        }
        // swing: 서로 직각인 두 결합을 가진 부품(EQ 책상 다리) — 기운 채 띄워 한쪽을 먼저 곧게 끼우고, 그 점을 축으로 돌려 내려놓는다(eqlib.swing, 사용자 2026-12-05)
        const sw = (isNew && dirH && pt.swing && !moving && !settling && !window.IVS_MATES.xformAt(def, target)) ? pt.swing : null;
        if (sw) pos = add(pos, [sw.p[0] - base[0], sw.p[1] - base[1], sw.p[2] - base[2]], 1);
        // holeMarks: 프레임 구멍에 고정된 결합 위치 원(교재처럼 판 구멍에 표시, 부품이 움직여도 그 자리)
        if (isNew && !moving && pt.holeMarks) pt.holeMarks.forEach((m) => guides.push({ from: m, to: m, dir: dirH || [0, 1, 0], idx: list.length, ringOnly: true }));
        list.push({ together: settling ? 'g|' + String(dirH) + '|' + ((moving && ((mvE && mvE.moveGroup) || pt.moveGroup)) || '') : null, rides: !!pt.noGuide, playDir: String(dirH), recvHost: !!pt.recv, key: (si + 1) + ':' + (s.parts || []).indexOf(pt0), step: si + 1, eff: effStepOf(pt, si + 1, upTo), noFreeze: !!(pt.noFreeze && pt.noFreeze.includes(upTo)), name: pt.n, label: pt.n + ' ' + numOf.get(pt0) + '번', type, mount: 'floor', pos: pos.slice(), quat: b.quat(sw ? sw.r : rot), swing: sw ? { off: [sw.pivot[0] - base[0], sw.pivot[1] - base[1], sw.pivot[2] - base[2]], axis: sw.axis, deg: sw.deg, q: b.quat(rot) } : null, rot: rot.slice(), isNew, hmk: (isNew && pt.marks && pt.marks.length) ? pt.marks.map((k) => k.slice()) : null, final: (isNew && dirH) || ex ? base.slice() : null, pre: (isNew && dirH && pt.preJoin) ? { order: pt.preJoin.order || 1, then: pt.preJoin.then || null, t: add(base, dirH, pt.preJoin.hover || HOVER) } : null, order: settling ? ((moving && mvSrc.order) || pt.settleOrder || 1) : (pt.joinOrder || (ex && ex.order) || 1), moveGroup: (moving && ((mvE && mvE.moveGroup) || pt.moveGroup)) || null, arrowFrom: pt.arrowFrom || null, skipMates: pt.skipMates || null, sideUntil: pt.side ? pt.side.until : null, fin: moved ? (pt.move.p || add(pt.p, pt.move.by || [0, 0, 0], 1)) : pt.p, finRot: (moved && pt.move.r) ? pt.move.r : pt.r }); // 합쳐지는 묶음(settle)은 모두 한꺼번에 내려온다 // ex: 14단계처럼 "결합 전"으로 띄운 부품도 제자리(결합 후)가 있다
      });
    });
    deferredShift.forEach((fn) => fn());
    // xform: 이 단계부터는 지금까지 만든 것 전체를 통째로 돌려서 놓는다(예: 풍차 몸체를 세워서 받침에 올리기). 부품 자리는 원래 좌표 그대로 두고 여기서 한꺼번에 변환한다.
    const xf = window.IVS_MATES.xformAt(def, target);
    if (xf) {
      const T = (v) => { const w = mvec(xf.m, v); return [w[0] + xf.t[0], w[1] + xf.t[1], w[2] + xf.t[2]]; };
      list.forEach((d) => {
        if (d.noXform) return;
        d.pos = T(d.pos); if (d.final) d.final = T(d.final); if (d.pre) d.pre = { order: d.pre.order, then: d.pre.then, t: T(d.pre.t) };
        d.rot = matToEuler(mmul(xf.m, eulerToMat(d.rot))); d.quat = b.quat(d.rot);
      });
      guides.forEach((g) => { g.from = T(g.from); g.to = T(g.to); g.dir = mvec(xf.m, g.dir); });
    }
    { const lf = def.lift && Number(def.lift[target]); if (lf) list.forEach((d) => { d.pos = [d.pos[0], d.pos[1] + lf, d.pos[2]]; if (d.final) d.final = [d.final[0], d.final[1] + lf, d.final[2]]; }); if (lf && def.guideMode !== 'mates') guides.forEach((g) => { g.from = [g.from[0], g.from[1] + lf, g.from[2]]; g.to = [g.to[0], g.to[1] + lf, g.to[2]]; }); } // lift: 단계 번호 → 그 단계에서만 화면 전체(부품·안내 화살표·초록 점)를 y 로 띄운다 — 안내도 같이 올려야 점이 부품에서 안 뜬다(G23, 풍차 12번 2026-11-08)(바닥 아래에서 올라와야 하는 새 부품이 있는 단계, 꼬마기사 23번)
    const guidesOut = def.guideMode === 'mates' ? mateGuides(list, target) : guides;
    return { list, guides: guidesOut, missing, stored, storedThumb, storedSlot: storedEff ? slotOfStep(storedEff) : 1, viewEff, storedSlots: Object.fromEntries(Object.keys(storedEffBy).map((k) => [k, storedSlotOvr[k] !== undefined ? storedSlotOvr[k] : slotOfStep(storedEffBy[k])])), storedThumbBy, storedTypes, targets: list.map((d) => (d.final && d.swing ? Object.assign(d.final.slice(), { swing: d.swing }) : d.final || null)), orders: playOrders(list), pre:   // preJoin.then: 사전 결합한 부품은 받는 부품이 내려오는 순서에 같이 내려온다(규칙 검사용 joinOrder 는 받는 부품보다 커야 해서 따로 둔다)
 list.map((d) => d.pre || null) };
  }

  // 단계 이름표: label 이 있는 단계(예: "창고")는 이름으로, 나머지는 label 없는 단계만 세어 번호를 붙인다
  function stepTag(i) { const st = def.steps[i - 1]; if (st && st.label) return st.label; let c = 0; for (let k = 0; k < i; k++) if (!(def.steps[k] && def.steps[k].label)) c++; return String(c); }
  // 1, 2, 3 … 단계 번호 버튼(+ 마지막 "완성") — 눌러서 그 단계로 바로 가고, 지금 단계는 진하게 보인다.
  // 관리자 전용 단계 상태(수정중/완료): DB(ivs_assembly_status)에 단계별로 저장하고, 단계 번호 버튼에 ✓(완료)·🛠(수정중)로 표시한다.
  let stepStatus = {};
  let posesDB = {}; // 단계별로 기록한 부품 모습 { 단계: { 부품 이름 번호: {p, q, r} } } (ivs_assembly_poses)
  let lastLabels = []; // 지금 화면 부품 순서의 이름(모습 기록에 쓴다)
  let thumbsDB = {}; // 창고 카드 썸네일 { '단계:창고': 사진 } (ivs_assembly_thumbs)
  // 지금 단계의 창고 카드마다 "그 창고에서 가장 최근에 저장한 사진"을 보낸다(단계 데이터 slotThumb 은 사진이 없을 때의 대비)
  function pushSlotThumbs() {
    const b = bridge(); if (!b || !b.setSlotThumbs || !def) return;
    const m = Object.assign({}, (step >= 1 && step < last() && def.steps[step - 1] && def.steps[step - 1].slotThumb) || {});
    for (let n = 0; n <= 5; n++) {
      for (let s2 = Math.min(step, last() - 1); s2 >= 1; s2--) {
        const sl = def.steps[s2 - 1] ? def.steps[s2 - 1].slot : undefined;
        if (sl === n && thumbsDB[s2 + ':' + n]) { m[n] = thumbsDB[s2 + ':' + n]; break; }
      }
    }
    b.setSlotThumbs(m);
  }
  const isAdm = () => !!(window.__ivsIsAdmin && window.__ivsIsAdmin());
  // 단계 설명 끝의 "━ 작업 점검 ━" 블록(번호마다 한 일 체크박스)은 관리자에게만 보인다(관리자 지시 2026-10-09). 일반 사용자에게는 그 앞까지만.
  const noteView = (n) => { n = n || ''; if (isAdm()) return n; const i = n.indexOf(String.fromCharCode(10) + '━ 작업 점검 ━'); return i >= 0 ? n.slice(0, i) : n; };
  // 안내 모달(확인 버튼 하나): 모습·교재 샷을 저장했을 때 확실히 알려 준다(사용자 지시 2026-10-05)
  // 마무리 점검(관리자만): 완성에 갔을 때 저절로 돌고, "🔍 마무리 점검" 버튼으로도 돌린다(2026-10-16 관리자 지시). 작업을 막지 않고 목록만 보여 준다.
  //   보는 것: 안 만든 번호 · 번호 설명 끝 "작업 점검" 블록의 ☐ 항목 · 카메라 출처(camSrc≠eye) · 그림 3장(NN·NN_1·NN_2, DB) · 확인 필요(review) 표시 · 사용자 ✅ 안 누른 번호.
  //   (읽기 표 빈칸·카메라 fit 오차·비교 증거 파일은 개발 PC 의 final_audit.py 가 보고, 그 결과는 마지막 번호 설명 끝 "작업 점검 전체"에 붙는다)
  // 만든 번호 판정: 새 부품이 있거나, 새 부품 없이 앞 번호 부품 묶음을 옮겨 합치는 번호(moveMade — 예: 사마귀로봇 32번 "18 + 31")도 만든 번호다
  function stepMade(st) { return !!st && ((st.parts || []).length > 0 || (!!st.moveMade && Object.keys(st.moveMade).length > 0) || !!st.madeNoPart); }   // madeNoPart: 부품 없는 번호(전선 연결 등)를 번호 작업으로 끝낸 표시(어보이더 28·30번)
  function auditLines() {
    const NLC = String.fromCharCode(10), out = [], built = [], unbuilt = [];
    def.steps.forEach((st, k) => { (stepMade(st) ? built : unbuilt).push(k + 1); });
    const rng = (a) => a.length ? (a[0] + '~' + a[a.length - 1] + '번' + (a.length === a[a.length - 1] - a[0] + 1 ? '' : ' 중 ' + a.length + '개')) : '없음';
    out.push('만든 번호 ' + built.length + '개(' + rng(built) + ')' + (unbuilt.length ? ' · 아직 안 만든 번호 ' + unbuilt.length + '개(' + rng(unbuilt) + ')' : ' · 전부 만듦'));
    const rows = [];
    built.forEach((n) => {
      const st = def.steps[n - 1], miss = [], warn = [];
      const note = st.note || '', mk = note.indexOf(NLC + '━ 작업 점검 ━');
      if (mk < 0) miss.push('작업 점검 블록 없음');
      else note.slice(mk).split(NLC).forEach((l) => { if (l.indexOf('☐ ') === 0) miss.push(l.slice(2)); });
      if (st.camSrc !== 'eye' && st.camSrc !== 'fit') miss.push('카메라를 책에 맞추지 않음(' + (st.camSrc || '없음') + ')');   // final_audit.py 와 같은 기준(fit = axes_fit 값)
      const have = (refsMeta && refsMeta[n]) ? refsMeta[n].map((r) => r.idx) : [];
      [0, 1, 2].forEach((i) => { if (have.indexOf(i) < 0) miss.push('그림 ' + i + '번 DB 에 없음'); });
      if (st.review) warn.push('확인 필요(마무리 안 됨)');
      if (stepStatus[n] !== 'done') warn.push('사용자 ✅ 완료 아직 안 눌림');
      rows.push([n, miss, warn]);
    });
    const bad = rows.filter((r) => r[1].length);
    out.push(bad.length ? '☐ 빠진 것 있는 번호 ' + bad.length + '개: ' + bad.map((r) => r[0]).join(', ') : '☑ 빠진 것 없음(작업 점검 ☐·카메라 출처·그림 3장)');
    bad.forEach((r) => r[1].forEach((x) => out.push('   ☐ ' + r[0] + '번: ' + x)));
    const rv = rows.filter((r) => def.steps[r[0] - 1].review).map((r) => r[0]);
    if (rv.length) out.push('⚠ 확인 필요(마무리 안 됨, 번호판 주황): ' + rv.join(', ') + '번');
    const nd = rows.filter((r) => stepStatus[r[0]] !== 'done').map((r) => r[0]);
    out.push(nd.length ? '… ✅ 완료 안 누른 번호 ' + nd.length + '개' : '✅ 모든 번호 완료');
    jointAuditLines().forEach((l) => out.push(l));   // 관절·묶음 점검(2026-10-16 사용자 지시: 마무리 점검에 관절 부분 추가)
    return out;
  }
  // 관절 점검(완성 화면 기준 — 부품이 모두 놓인 상태): 관절·묶음이 서로 맞게 이어져 있는지, 막대(19프레임) 길이가 두 핀 거리와 맞는지, 추정으로 남은 것이 없는지 본다
  let lastAuditText = '';   // 마무리 점검 브리핑 마지막 결과(점검결과 보기 버튼이 다시 보여 준다)
  const jointPass = {}, jointLineMap = {}, DONE_MARK = '[점검완료]';   // jointLineMap: 목록 줄 글 → 관절 번호(모달의 완료 체크가 어느 관절인지 알려 준다)   // 관절 번호 → 마무리 점검의 자동 검사(위치·돌려 보기) 통과 여부(true/false), 아직 안 돌렸으면 없음
  function jointAuditLines() {
    const out = [], J = jointsDB.joints || [], G = jointsDB.groups || [], have = new Set(lastLabels), miss = [], warn = [];
    if (!jointsDB.loaded) return ['… 관절: 아직 DB 에서 못 읽었어요(관리자 로그인과 supabase/assembly_joints.sql 실행을 확인하세요)'];
    if (!J.length) return ['☐ 관절: 등록된 관절이 없어요(🔩 관절 패널에서 부품을 눌러 등록)'];
    out.push('🔩 관절 ' + J.length + '개 · 움직이는 묶음 ' + G.length + '개');
    J.forEach((j) => {
      if (!have.has(j.part_a)) miss.push(j.name + ': 색칠할 부품 "' + j.part_a + '" 이(가) 완성 화면에 없음');
      if (j.part_b && !have.has(j.part_b)) miss.push(j.name + ': 이어진 부품 "' + j.part_b + '" 이(가) 완성 화면에 없음');
      if (j.group_id && !G.some((g) => g.group_id === j.group_id)) miss.push(j.name + ': 소속 묶음 "' + j.group_id + '" 이(가) 없음');
      if (j.rides_group_id && !G.some((g) => g.group_id === j.rides_group_id)) miss.push(j.name + ': 올라타는 묶음 "' + j.rides_group_id + '" 이(가) 없음');
      if (j.kind === 'pin' && !j.rides_group_id) miss.push(j.name + ': 핀인데 올라타는 묶음이 안 적힘');
      if (/추정|확인 필요|점검완료/.test(j.note || '')) { const done = (j.note || '').indexOf(DONE_MARK) >= 0, ln = j.name + ' — ' + (jointPass[j.joint_id] === true ? '자동 검사 통과 ' : jointPass[j.joint_id] === false ? '⚠ 자동 검사에서 걸림(아래 관절 검사 참고) ' : '자동 검사는 🔍 마무리 점검에서 ') + (done ? '(점검완료)' : '(사용자 최종 점검 남음)'); warn.push(ln); jointLineMap['   · ' + ln] = j.joint_id; }
    });
    G.forEach((g) => {
      const root = J.find((j) => j.joint_id === g.root_joint_id);
      if (g.kind === 'body' && !g.root_joint_id) miss.push('묶음 ' + g.name + ': 중심 관절이 안 정해짐');
      else if (g.root_joint_id && !root) miss.push('묶음 ' + g.name + ': 중심 관절 "' + g.root_joint_id + '" 이(가) 없음');
      (g.members || []).forEach((m) => { if (m && m.name && !have.has(m.name)) miss.push('묶음 ' + g.name + ': 부품 "' + m.name + '" 이(가) 완성 화면에 없음'); });
      if (g.kind === 'link') {   // 막대 묶음: 양 끝 핀이 정확히 2개 있고, 두 핀 사이 거리가 막대 길이와 맞아야 한다(허용 ±2mm)
        const pins = J.filter((j) => j.group_id === g.group_id && j.kind === 'pin');
        if (pins.length !== 2) miss.push('막대 ' + g.name + ': 양 끝 핀 관절이 ' + pins.length + '개(2개여야 함)');
        else { const a = jointWorld(pins[0]), b2 = jointWorld(pins[1]);
          if (!a || !b2) miss.push('막대 ' + g.name + ': 핀 위치를 못 구함(색칠할 부품이 화면에 없음)');
          else { const d = Math.hypot(a.pos[0] - b2.pos[0], a.pos[1] - b2.pos[1], a.pos[2] - b2.pos[2]); const L = Number(g.link_length);
            if (!(L > 0)) miss.push('막대 ' + g.name + ': 길이(link_length)가 안 적힘');
            else if (Math.abs(d - L) > 2) miss.push('막대 ' + g.name + ': 두 핀 거리 ' + (Math.round(d * 10) / 10) + 'mm ≠ 막대 길이 ' + L + 'mm');
            else out.push('   ☑ 막대 ' + g.name + ': 두 핀 거리 ' + (Math.round(d * 10) / 10) + 'mm ≈ 길이 ' + L + 'mm'); } }
      }
    });
    out.push(miss.length ? '☐ 관절 빠진 것 ' + miss.length + '개' : '☑ 관절 점검 통과(이름·묶음·중심 관절·막대 길이)');
    miss.forEach((m) => out.push('   ☐ ' + m));
    if (warn.length) { const nd = warn.filter((w) => /\(점검완료\)$/.test(w)).length; out.push('👤 사용자 최종 점검 — 남음 ' + (warn.length - nd) + '개 · 완료 ' + nd + '개 (줄 오른쪽 체크로 완료 표시):'); warn.forEach((w) => out.push('   · ' + w)); }
    return out;
  }
  // 관절 검사(관리자 지시 2026-10-17: "추정·확인 필요는 스캔으로 확인이 안 되나?" → 추가): ① 축이 큰 기어·바퀴 같은 상대 부품 가운데를 지나는지 ② 축이 색칠할 부품 가운데를 지나는지 ③ 묶음을 한 바퀴 돌려 보며 막히는 곳이 없는지
  function jointCheckLines() {
    const b = bridge(), J = jointsDB.joints || [], G = jointsDB.groups || [], out = [];
    if (!b || !b.jointTest || !jointsDB.loaded || !J.length) return out;
    const nameOf = (i) => lastLabels[i] || ('부품' + i), baseOf = (nmx) => String(nmx).replace(/\s*\d+번.*$/, '').trim();
    const dist = (p, o, a) => { const v = [p[0] - o[0], p[1] - o[1], p[2] - o[2]], l = Math.hypot(a[0], a[1], a[2]) || 1, u = [a[0] / l, a[1] / l, a[2] / l], c = [v[1] * u[2] - v[2] * u[1], v[2] * u[0] - v[0] * u[2], v[0] * u[1] - v[1] * u[0]]; return Math.hypot(c[0], c[1], c[2]); };
    out.push('', '━ 🔩 관절 검사(위치·방향·돌려 보기) ━');
    J.forEach((j) => {
      const w = jointWorld(j); if (!w) { out.push('☐ ' + j.name + ': 색칠할 부품이 화면에 없어 못 봄'); return; }
      const pa = partPose(j.part_a), pb = j.part_b ? partPose(j.part_b) : null, fails = [];
      const da = pa ? dist(pa.pos, w.pos, w.axis) : 0, db = pb ? dist(pb.pos, w.pos, w.axis) : 0;
      if (da > 1.5) fails.push('축이 ' + j.part_a + ' 가운데에서 ' + da.toFixed(1) + 'mm 벗어남');
      if (pb && db > 3) fails.push('축이 ' + j.part_b + ' 가운데를 ' + db.toFixed(1) + 'mm 비껴감');
      const gid = j.kind === 'pin' ? (j.rides_group_id || j.group_id) : j.group_id, g = G.find((x) => x.group_id === gid), mem = g ? (g.members || []).map((m) => lastLabels.indexOf(m.name)).filter((i) => i >= 0) : [];
      let spin = '묶음 없음';
      if (mem.length) {
        const r = b.jointTest({ members: mem, pivot: w.pos, axis: w.axis, step: 10, round: lastLabels.map((l, i) => /기어|바퀴|부시/.test(l) ? i : -1).filter((i) => i >= 0) }), keys = Object.keys(r.hits);
        if (!keys.length) spin = '한 바퀴(' + r.tested + '곳) 막힘 없음';
        else { const by = {}; keys.forEach((k) => { const [i, jx] = k.split('|').map(Number); const t = baseOf(nameOf(i)) + '↔' + baseOf(nameOf(jx)); by[t] = Math.max(by[t] || 0, r.hits[k].length); });
          const tot = Object.keys(by).map((t) => t + ' ' + by[t] + '곳'); spin = '돌리면 부딪힘: ' + tot.slice(0, 4).join(', '); const gears = Object.keys(by).every((t) => /기어↔.*기어|기어.*↔기어/.test(t)); if (gears) spin += ' (맞물리는 기어끼리라 정상)'; else fails.push(spin + ' — 몸통 상자가 넉넉해 오탐일 수 있으니 3D 로 확인'); }
      }
      jointPass[j.joint_id] = !fails.length;
      out.push((fails.length ? '⚠ ' : '☑ ') + j.name + ': 축↔' + j.part_a + ' 오차 ' + da.toFixed(1) + 'mm' + (pb ? ', 축↔' + j.part_b + ' 오차 ' + db.toFixed(1) + 'mm' : '') + ' · ' + spin);
      fails.forEach((f) => out.push('   ☐ ' + f));
    });
    return out;
  }
  // 모달의 관절 줄에 "완료" 체크를 단다(관리자). 체크하면 관절 메모에 [점검완료]를 붙여 DB 에 저장하고 글이 (점검완료)로 바뀐다. 다시 끄면 (사용자 최종 점검 남음)으로 돌아간다.
  function jointLineHook(ln, d, paint) {
    const jid = jointLineMap[ln]; if (!jid || !isAdm()) return;
    const j = (jointsDB.joints || []).find((x) => x.joint_id === jid); if (!j) return;
    const lab = document.createElement('label'); lab.style.cssText = 'margin-left:10px;font:600 12px sans-serif;color:#475569;cursor:pointer;white-space:nowrap;';
    const cb = document.createElement('input'); cb.type = 'checkbox'; cb.checked = (j.note || '').indexOf(DONE_MARK) >= 0; cb.style.cssText = 'vertical-align:middle;margin-right:3px;';
    lab.appendChild(cb); lab.appendChild(document.createTextNode('완료')); d.appendChild(lab);
    let cur = ln;
    cb.addEventListener('change', async () => {
      const b = bridge(); if (!b || !b.jointStore) { cb.checked = !cb.checked; return; }
      const want = cb.checked, base = String(j.note || '').split(DONE_MARK).join('').trim(), r = Object.assign({}, j); delete r.id; delete r.updated_at; delete r.updated_by; r.note = want ? (base + ' ' + DONE_MARK).trim() : base;
      try {
        const saved = await b.jointStore.saveJoint(r); const i = jointsDB.joints.findIndex((x) => x.joint_id === saved.joint_id); if (i >= 0) jointsDB.joints[i] = saved; Object.assign(j, saved);
        const nl = want ? cur.replace('(사용자 최종 점검 남음)', '(점검완료)') : cur.replace('(점검완료)', '(사용자 최종 점검 남음)');
        lastAuditText = lastAuditText.split(cur).join(nl); delete jointLineMap[cur]; jointLineMap[nl] = jid; cur = nl;
        d.textContent = ''; const sp = document.createElement('span'); d.appendChild(sp); // 글만 다시 그린다
        nl.split(/(\(사용자 최종 점검 남음\)|\(점검완료\))/).forEach((seg) => { if (!seg) return; const e = document.createElement('span'); e.textContent = seg; if (seg === '(사용자 최종 점검 남음)') e.style.color = '#ea580c'; else if (seg === '(점검완료)') e.style.color = '#16a34a'; d.appendChild(e); }); d.removeChild(sp); d.appendChild(lab);
      } catch (e) { cb.checked = !want; alert(e.message); }
    });
  }
  function notice(msg, onClose, opts) {
    const ov = document.createElement('div');
    ov.style.cssText = 'position:fixed;inset:0;z-index:200;background:rgba(0,0,0,.35);display:flex;align-items:center;justify-content:center;';
    const bx = document.createElement('div');
    bx.style.cssText = 'background:#fff;border-radius:16px;padding:22px 28px 18px;min-width:240px;max-width:80vw;text-align:center;box-shadow:0 12px 40px rgba(0,0,0,.3);font:700 15px sans-serif;color:#111827;';
    const p = document.createElement('div'); p.style.cssText = 'margin-bottom:16px;line-height:1.5;white-space:pre-line;text-align:left;max-height:60vh;overflow:auto;';
    if (opts && opts.rich) {   // 줄마다 나눠 그린다: (사용자 최종 점검 남음)은 주황, (점검완료)는 초록, 관절 줄에는 완료 체크(opts.lineHook)
      String(msg).split(String.fromCharCode(10)).forEach((ln) => { const d = document.createElement('div'); d.style.cssText = 'min-height:1.2em;';
        const paint = (txt) => { d.textContent = ''; txt.split(/(\(사용자 최종 점검 남음\)|\(점검완료\))/).forEach((seg) => { if (!seg) return; const sp = document.createElement('span'); sp.textContent = seg; if (seg === '(사용자 최종 점검 남음)') sp.style.color = '#ea580c'; else if (seg === '(점검완료)') sp.style.color = '#16a34a'; d.appendChild(sp); }); };
        paint(ln); if (opts.lineHook) opts.lineHook(ln, d, paint); p.appendChild(d); });
    } else p.textContent = msg;
    const ok = document.createElement('button'); ok.type = 'button'; ok.textContent = '확인';
    ok.style.cssText = 'padding:8px 32px;border-radius:999px;border:0;background:#2563eb;color:#fff;font:700 14px sans-serif;cursor:pointer;';
    const close = () => { ov.remove(); document.removeEventListener('keydown', onKey, true); if (onClose) onClose(); };
    const onKey = (e) => { if (e.key === 'Enter' || e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); close(); } };
    ok.addEventListener('click', close); document.addEventListener('keydown', onKey, true);
    bx.appendChild(p);
    if (opts && opts.copy) {   // 복사 버튼(2026-10-17 관리자 지시: 마무리 점검 브리핑을 복사): 내용을 클립보드에 넣는다
      const cp = document.createElement('button'); cp.type = 'button'; cp.textContent = '📋 복사';
      cp.style.cssText = 'padding:8px 22px;margin-right:10px;border-radius:999px;border:1px solid #cbd5e1;background:#fff;color:#111827;font:700 14px sans-serif;cursor:pointer;';
      cp.addEventListener('click', async () => {
        let done = false;
        try { const ta = document.createElement('textarea'); ta.value = msg; ta.style.cssText = 'position:fixed;left:-9999px;top:0;'; document.body.appendChild(ta); ta.select(); done = document.execCommand('copy'); ta.remove(); } catch (e) { /* 아래 클립보드 API 로 다시 시도 */ }
        if (!done) { try { await Promise.race([navigator.clipboard.writeText(msg).then(() => true), new Promise((r) => setTimeout(() => r(false), 1200))]).then((v) => { done = !!v; }); } catch (e) { /* 복사 못 하면 아래에서 알린다 */ } }
        cp.textContent = done ? '✅ 복사됨' : '복사 실패'; setTimeout(() => { cp.textContent = '📋 복사'; }, 1800);
      });
      bx.appendChild(cp);
    }
    bx.appendChild(ok); ov.appendChild(bx); document.body.appendChild(ov); ok.focus();
  }
  window.__ivsNotice = notice;   // design-notes.js(그리기·메모)도 같은 안내 모달을 쓴다
  // 확인/취소 모달: 확인(또는 Enter)이면 true, 취소(또는 Esc)면 false 로 풀린다.
  //   opts.note 가 있으면 확인 위에 글 쓰는 칸이 생기고, 확인하면 { note: 적은 글(없으면 '') } 로, 취소하면 false 로 풀린다(칸 안에서 Enter 는 줄바꿈).
  function ask(msg, opts) {
    return new Promise((resolve) => {
      const ov = document.createElement('div');
      ov.style.cssText = 'position:fixed;inset:0;z-index:200;background:rgba(0,0,0,.35);display:flex;align-items:center;justify-content:center;';
      const bx = document.createElement('div');
      bx.style.cssText = 'background:#fff;border-radius:16px;padding:22px 28px 18px;min-width:240px;max-width:80vw;text-align:center;box-shadow:0 12px 40px rgba(0,0,0,.3);font:700 15px sans-serif;color:#111827;';
      const p = document.createElement('div'); p.textContent = msg; p.style.cssText = 'margin-bottom:16px;line-height:1.5;white-space:pre-line;';
      const row = document.createElement('div'); row.style.cssText = 'display:flex;gap:10px;justify-content:center;';
      const mk = (label, bg, fg) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = label; b.style.cssText = 'padding:8px 26px;border-radius:999px;border:0;background:' + bg + ';color:' + fg + ';font:700 14px sans-serif;cursor:pointer;'; return b; };
      const cancel = mk('취소', '#e5e7eb', '#111827'), ok = mk('확인', '#2563eb', '#fff');
      const noteEl = opts && opts.note ? document.createElement('textarea') : null;
      if (noteEl) { noteEl.rows = 3; noteEl.placeholder = opts.placeholder || '이유·설명 (선택) — 적지 않고 확인해도 돼요';
        noteEl.style.cssText = 'display:block;width:100%;box-sizing:border-box;margin:0 0 14px;padding:8px 10px;font:400 13px/1.45 sans-serif;border:1px solid #d1d5db;border-radius:10px;resize:vertical;text-align:left;color:#111827;background:#fff;';
        ['keydown', 'keyup', 'keypress'].forEach((ev) => noteEl.addEventListener(ev, (e) => { if (e.key !== 'Escape') e.stopPropagation(); })); } // 글을 쓰는 동안 화면 단축키가 움직이지 않게(Esc 만 취소로 간다)
      const val = () => (noteEl ? { note: noteEl.value.trim() } : true);
      const done = (v) => { ov.remove(); document.removeEventListener('keydown', onKey, true); resolve(v); };
      const onKey = (e) => { if (e.key === 'Enter') { if (noteEl && e.target === noteEl) return; e.preventDefault(); e.stopPropagation(); done(val()); } else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); done(false); } };
      ok.addEventListener('click', () => done(val())); cancel.addEventListener('click', () => done(false)); document.addEventListener('keydown', onKey, true);
      row.appendChild(cancel); row.appendChild(ok); bx.appendChild(p); if (noteEl) bx.appendChild(noteEl); bx.appendChild(row); ov.appendChild(bx); document.body.appendChild(ov); (noteEl || ok).focus();
    });
  }
  // 자동 검사 경고(관리자 전용): 지금 열린 번호의 겹침 경고를 오른쪽 아래 카드에 보이고, 그 카드에서 관리자가 "문제없음"/"해결요청"을 고른다. 고른 결과는 ivs_assembly_checks 에 저장.
  let checkVerdicts = {}; // '단계|경고키' → 'ok' | 'fix'
  // 자동 검사 경고 = 하단 칩과 같은 기준: 화면에 지금 놓인 부품의 몸통 겹침(bridge.xray). 예전 미리 계산 목록은 판을 세운 자세를 몰라 오경고가 나서 없앴다(사용자 지시 2026-11-11).
  const warnCache = {};   // 번호 → 그 번호를 마지막으로 열었을 때의 겹침 경고(열지 않은 번호 버튼에도 ⚠ 를 보이려고, 사용자 지시 2026-11-13)
  // 2026-11-18 사용자 지시: 카드는 하단 '겹침' 칩과 같은 저장 데이터(def.violations[번호] 의 overlap)만 보인다 — 예전엔 화면 xray 로 따로 재서 칩 0 인데 카드만 4건이 떴다.
  const warnsOf = (i) => { const V = ((def && def.violations && def.violations[i]) || []).filter((v) => v.type === 'overlap'); warnCache[i] = V.map((v, n) => { const nm = (v.idx || []).map((k) => lastLabels[k]).filter(Boolean); return { key: i + '|' + (nm.length ? nm.join('|') : 'v' + n), part: nm[0] || '', text: nm.length > 1 ? nm[0] + '이(가) ' + nm[1] + ' 와 겹쳐 있어요' : String(v.msg || '겹침') }; }); return warnCache[i]; };
  // 도구-화면 불일치: 도구(violations.py tool_pose → def.toolPose)가 "화면이 이렇게 그린다"고 본 자세와 화면이 실제로 놓는 결합 자리(final, 없으면 pos)·회전이 5mm·15° 넘게 다른 부품을 찾는다.
  //   도구가 다른 좌표로 재면 겹침·바닥·중심 검사가 화면과 어긋나도 모른다(꼬마기사 20번 중심 오탐). 눈에 띄게 어긋날 때만 잡는다(구도는 시계 한 칸의 절반까지 같은 것으로 본다).
  const TOOL_MM = 5, TOOL_DEG = 15;
  function toolMismatch(list, step) {
    if (!def.toolPose) { window.__ivsToolMismatch = null; return []; }
    const tp = {}; for (let s2 = 1; s2 <= step; s2++) Object.assign(tp, def.toolPose[s2] || {});
    const idx = [], worst = { mm: 0, deg: 0 }; let seen = 0;
    list.forEach((d, i) => {
      const t = tp[d.key]; if (!t || !d.rot) return; seen++;
      const p = d.final || d.pos, mm = Math.hypot(p[0] - t[0], p[1] - t[1], p[2] - t[2]);
      const A = eulerToMat(d.rot), B = eulerToMat(t.slice(3)); let tr = 0; for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) tr += A[r][c] * B[r][c];
      const deg = Math.acos(Math.max(-1, Math.min(1, (tr - 1) / 2))) * 180 / Math.PI;
      if (mm > TOOL_MM || deg > TOOL_DEG) { idx.push(i); worst.mm = Math.max(worst.mm, mm); worst.deg = Math.max(worst.deg, deg); }
    });
    // 결합 전(떠 있는) 자세: def.toolPre[번호](violations.py tool_pre, moveMade 로 옮겨지는 부품의 옮긴 자리 + dir×hover)와 화면이 그리는 pos 를 대조한다(battlebike 22번: seated 축만 제자리에 남아 바퀴·부시에서 떨어져 보였다)
    const pre = (def.toolPre && def.toolPre[step]) || {}, preBad = [];
    list.forEach((d, i) => { const t = pre[d.key]; if (!t) return; const mm = Math.hypot(d.pos[0] - t[0], d.pos[1] - t[1], d.pos[2] - t[2]); if (mm > TOOL_MM) { idx.push(i); preBad.push({ i, mm }); } });
    window.__ivsToolMismatch = { step, n: idx.length, compared: seen, parts: list.length, mm: worst.mm, deg: worst.deg, keys: idx.map((i) => list[i].key) };   // 번호 작업이 화면을 볼 때 숫자로 읽는다
    if (preBad.length) { const pk = preBad.map((x) => (list[x.i].label || list[x.i].name) + ' ' + x.mm.toFixed(0) + 'mm').slice(0, 4).join(', '); window.__ivsToolMismatch.pre = preBad.map((x) => ({ key: list[x.i].key, mm: Math.round(x.mm * 10) / 10 })); return [{ type: 'mismatch', msg: '결합 전 자세에서 도구가 계산한 떠 있는 자리와 다른 부품 ' + preBad.length + '개(안 떴거나 다르게 뜸: ' + pk + ')', idx: preBad.map((x) => x.i) }].concat(idx.length > preBad.length ? [{ type: 'mismatch', msg: '도구가 잰 자세와 화면 자세가 다른 부품 있음', idx }] : []); }
    return idx.length ? [{ type: 'mismatch', msg: '도구가 잰 자세와 화면 자세가 다른 부품 ' + idx.length + '개(가장 큰 차 ' + worst.mm.toFixed(0) + 'mm · ' + worst.deg.toFixed(0) + '°) — 이 번호의 겹침·바닥·중심 검사 결과를 믿기 전에 도구를 본다', idx }] : [];
  }
  const VIOL_ICON = { nutsunk: '⊖', floor: '▼', overlap: '✕', bond: '⧉', gap: '↔', link: '◎', orient: '↻', hand: '✋', center: '⊕', cam: '◉', split: '⛓', mismatch: '≠' };
  // 관절 빠짐(2026-12-30): 모터가 보이는 번호에 도는 부품을 놓거나 옮겼는데 그 번호의 관절이 없으면 그 부품 이름들. 부품명이 달라 브랜드마다 전용 목록을 둔다(joint_gate_meta.py·joint_gate_technic.py 와 같은 이름)
  const JOINT_NAMES = {
    '메타': { motors: ['DC모터', '서보모터', '양축서보모터', '130모터'], rotary: ['모터 혼', '작은바퀴', '중간바퀴', '큰바퀴', '데코바퀴', '휠커넥터', '작은기어', '큰기어', '스프라켓', '긴 축', '80샤프트', '프로펠러'], spin: ['작은바퀴', '중간바퀴', '큰바퀴', '데코바퀴', '작은기어', '큰기어', '스프라켓', '프로펠러'] },
    '프로보 테크닉': { motors: ['DC모터(R-120)', 'DC모터(R-300)', '서보모터(MS-780)', '서보모터(MS-1000)'], rotary: ['모터혼', '메탈혼', '바퀴혼', '바퀴', '휠', '오프로드 바퀴', '몬스터바퀴', '메카넘 휠', '작은 톱니', '큰 톱니', '80mm축', '200mm축'], spin: ['바퀴', '휠', '오프로드 바퀴', '몬스터바퀴', '메카넘 휠', '작은 톱니', '큰 톱니'] },
  };
  function jointMissing(i) {
    const S = (def && def.steps) || [], s = S[i - 1]; const NM = def && JOINT_NAMES[def.category]; if (!s || !NM) return [];
    const hide = s.hideMade || {}, motor = S.slice(0, i).some((t, a) => !((a + 1) in hide) && (t.parts || []).some((p, k) => NM.motors.includes(p.n) && !(((a + 1) + ':' + k) in hide))); if (!motor) return [];
    const done = new Set(jointsDB.joints.map((j) => Number(j.step)));
    const held = (jointsDB.groups || []).flatMap((g) => { const j = jointsDB.joints.find((x) => x.joint_id === g.root_joint_id); return j ? (g.members || []).map((m) => ({ s: Number(j.step), n: String(m.name).replace(/ \d+번$/, '') })) : []; });   // 앞 번호에서 관절에 묶인 부품은 옮기기만 하면 새로 끼운 것이 아니다(joint_gate_*.py held 와 같게)
    const mv = Object.entries(s.moveMade || {}).filter(([k]) => !done.has(Number(k.split(':')[0]))).map(([k, v]) => { const [a, b] = k.split(':').map(Number); return { n: (((S[a - 1] || {}).parts || [])[b] || {}).n, g: v && v.moveGroup, made: a }; }).filter((m) => !held.some((h) => h.n === m.n && h.s >= m.made && h.s < i));
    const same = new Set(mv.filter((m) => m.g && NM.motors.includes(m.n)).map((m) => m.g));   // 모터와 한 덩어리로 옮긴 도는 부품은 새로 끼운 것이 아니다(관절은 부품에 붙어 따라간다, 퍼피 14번 2026-12-30)
    const names = (s.parts || []).map((p) => p.n).concat(mv.filter((m) => !same.has(m.g)).map((m) => m.n));
    const rot = [...new Set(names.filter((n) => NM.rotary.includes(n)))];
    return rot.length && !jointsDB.joints.some((j) => Number(j.step) === i) ? rot : [];
  }
  const jointsReady = () => !!(jointsDB.loaded && def && jointsDB.id === def.id);   // 앞 조립도의 관절로 판단하지 않는다(퍼피 7번에 🔩❌ 가 잘못 떴다, 2026-12-30)
  // 색칠 부품(part_a)이 도는 부품인 관절(2026-12-30) — part_a 는 고정 볼트·축이다(joint_gate_*.py SPIN 과 같은 목록)
  const jointBadA = (i) => { const NM = def && JOINT_NAMES[def.category]; return NM && jointsReady() ? jointsDB.joints.filter((j) => { const a = String(j.part_a || '').replace(/ \d+번$/, ''); return Number(j.step) === i && (NM.spin.includes(a) || /(브라켓|프레임)$/.test(a)); }).map((j) => j.part_a) : []; };
  const jointBlock = (i) => { const bad = jointBadA(i); if (bad.length) return i + '번: 관절의 색칠 부품이 도는 부품(' + bad.join(', ') + ')이에요. 고정 볼트·축으로 바꿔 주세요'; const r = jointMissing(i); return !r.length ? '' : jointsReady() ? i + '번: 도는 부품(' + r.join(', ') + ')의 관절이 없어요' : '관절 정보를 아직 못 읽었어요'; };   // 완료 잠금을 막는 사유
  function violMark(i) { const all = (def.violations && def.violations[i]) || [], V = all.filter((v) => !v.waived), jm = jointsReady() && (jointMissing(i).length || jointBadA(i).length) ? ' 🔩❌' : ''; return jm + (V.length ? ' ' + [...new Set(V.map((v) => VIOL_ICON[v.type] || '!'))].join('') : '') + (all.length > V.length && window.__ivsIsAdmin && window.__ivsIsAdmin() ? ' 예외' : ''); }   // 위반이 있는 번호 버튼에 종류 기호를 붙인다(관리자 예외승인은 '예외', 관리자에게만)
  function warnMark(i) {
    const w = warnsOf(i); if (!w.length) return (((def.violations && def.violations[i]) || []).some((x) => x.type === 'overlap')) ? ' ⚠' : '';   // 열어 보지 않은 번호도 하단 '겹침' 칩과 같은 저장 데이터(def.violations)로 ⚠ 를 보인다(사용자 지시 2026-11-13)
    const v = w.map((x) => checkVerdicts[i + '|' + x.key]);
    return v.some((x) => !x) ? ' ⚠' : v.some((x) => x === 'fix') ? ' 🔧' : '';
  }
  function paintWarn() {
    let box = $('asmWarnBox');
    const w = isAdm() && step >= 1 ? warnsOf(step).filter((x) => checkVerdicts[step + '|' + x.key] !== 'ok') : []; // 문제없음으로 고른 경고는 카드에서 뺀다
    if (!w.length) { if (box) box.hidden = true; return; }
    if (!box) {
      box = document.createElement('div'); box.id = 'asmWarnBox';
      box.style.cssText = 'position:fixed;right:16px;bottom:16px;z-index:60;width:330px;max-height:45vh;overflow:auto;background:#fff;border:2px solid #f59e0b;border-radius:14px;padding:10px 12px;box-shadow:0 8px 28px rgba(0,0,0,.25);font:13px/1.45 sans-serif;color:#111827;';
      try { const sp = JSON.parse(localStorage.getItem('ivs-asm-warn-pos') || 'null'); if (sp) { box.style.left = sp.left + 'px'; box.style.top = sp.top + 'px'; box.style.right = 'auto'; box.style.bottom = 'auto'; } } catch (e) { /* 위치를 못 읽어도 기본 자리 */ }
      // 머리줄을 잡고 끌면 옮긴다(위치는 이 브라우저에 기억)
      box.addEventListener('pointerdown', (ev) => {
        const hd = ev.target.closest && ev.target.closest('[data-drag]'); if (!hd || ev.target.closest('button')) return;
        const r = box.getBoundingClientRect(), dx = ev.clientX - r.left, dy = ev.clientY - r.top;
        const mv = (e) => {
          const W = box.offsetWidth, H = Math.min(box.offsetHeight, 60), left = Math.max(0, Math.min(window.innerWidth - W, e.clientX - dx)), top = Math.max(0, Math.min(window.innerHeight - H, e.clientY - dy));
          box.style.left = left + 'px'; box.style.top = top + 'px'; box.style.right = 'auto'; box.style.bottom = 'auto';
        };
        const up = () => { document.removeEventListener('pointermove', mv); document.removeEventListener('pointerup', up);
          try { localStorage.setItem('ivs-asm-warn-pos', JSON.stringify({ left: parseFloat(box.style.left), top: parseFloat(box.style.top) })); } catch (e) { /* */ } };
        document.addEventListener('pointermove', mv); document.addEventListener('pointerup', up); ev.preventDefault();
      });
      document.body.appendChild(box);
    }
    let folded = false; try { folded = localStorage.getItem('ivs-asm-warn-folded') === '1'; } catch (e) { /* */ }
    box.hidden = false; box.innerHTML = '';
    const h = document.createElement('div'); h.dataset.drag = '1'; h.style.cssText = 'display:flex;align-items:center;gap:8px;font-weight:700;cursor:move;user-select:none;touch-action:none;' + (folded ? '' : 'margin-bottom:6px;');
    const ht = document.createElement('span'); ht.style.flex = '1'; ht.textContent = '⚠ 자동 검사 경고 · ' + step + '번째 단계' + (folded ? ' (' + w.length + '건)' : ''); h.appendChild(ht);
    const fb = document.createElement('button'); fb.type = 'button'; fb.textContent = folded ? '▴ 펼치기' : '▾ 접기'; fb.title = '카드를 접거나 펼쳐요';
    fb.style.cssText = 'padding:2px 9px;font-size:12px;font-weight:600;border-radius:999px;border:1px solid #d1d5db;background:#fff;color:#111827;cursor:pointer;';
    fb.addEventListener('click', () => { try { localStorage.setItem('ivs-asm-warn-folded', folded ? '0' : '1'); } catch (e) { /* */ } paintWarn(); });
    h.appendChild(fb); box.appendChild(h);
    if (folded) return;
    const hint = document.createElement('div'); hint.style.cssText = 'font-size:11.5px;color:#6b7280;margin-bottom:6px;'; hint.textContent = '몸통 상자 근사라 꺾인 프레임·서브 조립은 오경고일 수 있어요. 화면을 보고 골라 주세요.'; box.appendChild(hint);
    w.forEach((x) => {
      const v = checkVerdicts[step + '|' + x.key], row = document.createElement('div');
      row.style.cssText = 'border-top:1px solid #e5e7eb;padding:6px 0;' + (v ? 'opacity:.65;' : '');
      const t = document.createElement('div'); t.textContent = x.text; row.appendChild(t);
      const bar = document.createElement('div'); bar.style.cssText = 'display:flex;gap:6px;margin-top:5px;align-items:center;';
      const mk = (label, val, on) => {
        const b = document.createElement('button'); b.type = 'button'; b.textContent = label;
        b.style.cssText = 'padding:4px 10px;font-size:12px;font-weight:600;border-radius:999px;border:1px solid #d1d5db;background:' + (v === val ? on : '#fff') + ';color:' + (v === val ? '#fff' : '#111827') + ';cursor:pointer;';
        b.addEventListener('click', async () => {
          const b2 = bridge(); if (!b2 || !b2.checkStore || !def) return;
          const next = v === val ? null : val, mine = step; // 같은 버튼을 다시 누르면 선택 취소
          const asked = await ask(next === 'ok' ? '"문제없음"으로 저장할까요?\n저장하면 이 경고는 더 이상 보이지 않아요.' : next === 'fix' ? '"해결요청"으로 저장할까요?\n단계 번호 옆에 🔧가 표시돼요.' : '이 선택을 취소할까요?',
            next ? { note: true, placeholder: next === 'ok' ? '문제가 아닌 이유 (선택) — 예: 부시가 구멍을 지나가는 것이라 문제없음' : '고쳐야 할 이유 (선택)' } : undefined);
          if (!asked) return;
          const noteTxt = next && asked.note ? asked.note : undefined; // 적은 글이 있을 때만 설명을 같이 저장한다(설명 칸이 없는 DB 에서도 판정은 저장된다)
          try { await b2.checkStore.set(def.id, mine, x.key, next, noteTxt); if (next) checkVerdicts[mine + '|' + x.key] = next; else delete checkVerdicts[mine + '|' + x.key]; paintStatus(); }
          catch (e) { notice('저장에 실패했습니다: ' + e.message + ' (supabase/assembly_checks.sql 을 실행했는지 확인)'); }
        });
        return b;
      };
      bar.appendChild(mk('✅ 문제없음', 'ok', '#16a34a')); bar.appendChild(mk('🔧 해결요청', 'fix', '#dc2626'));
      if (v) { const s2 = document.createElement('span'); s2.style.cssText = 'font-size:11.5px;color:#6b7280;'; s2.textContent = v === 'ok' ? '문제없음으로 표시됨' : '해결요청됨'; bar.appendChild(s2); }
      row.appendChild(bar); box.appendChild(row);
    });
  }
  const STATUS_LABEL = { done: '✅ 완료', edit: '🛠 수정중' };
  // 버튼 두 줄(2026-10-16 관리자 지시): 1번 줄 = 일반 사용자용(그리기·메모), 2번 줄 = 관리자용(상태·카메라·모습 기록·마무리 점검·새로고침·썸네일·표시하기·수정스샷)
  function splitBtnRows() {
    const sb = $('asmStatusBtn'); if (!sb) return;
    let row2 = $('asmAdminRow');
    if (!row2) {
      const row1 = sb.parentNode; if (!row1) return;
      row2 = document.createElement('div'); row2.id = 'asmAdminRow'; row2.style.cssText = row1.getAttribute('style') || '';
      row1.parentNode.insertBefore(row2, row1.nextSibling);
      row1.style.justifyContent = row2.style.justifyContent = 'flex-start';   // 두 줄 모두 왼쪽 정렬(2026-10-16 사용자 지시)
    }
    ['asmStatusBtn', 'asmLockAllBtn', 'asmUnlockAllBtn', 'asmJointBtn', 'asmCamCopy', 'asmFreezeBtn', 'asmReloadBtn', 'asmThumbBtn', 'asmMarkMove2'].forEach((id) => { const e = $(id); if (e && e.parentNode !== row2) row2.appendChild(e); });
    row2.hidden = !isAdm();
    // 3번 줄(2026-10-17 관리자 지시): 마무리 점검을 아래로 빼고 높이 스캔·좌우 스캔 버튼을 같은 줄에 둔다
    let row3 = $('asmAdminRow3');
    if (!row3) { row3 = document.createElement('div'); row3.id = 'asmAdminRow3'; row3.style.cssText = row2.style.cssText; row2.parentNode.insertBefore(row3, row2.nextSibling); }
    ['asmAuditBtn', 'asmAuditViewBtn', 'asmScanHBtn', 'asmScanDBtn', 'asmScanSBtn'].forEach((id) => { const e = $(id); if (e && e.parentNode !== row3) row3.appendChild(e); });
    row3.hidden = !isAdm();
  }
  // 검증 체크 카드(관리자만, 2026-10-18 사용자 요청): 관리자면 화면에 떠 있고(머리줄을 끌어 옮김·접기 버튼), 지금 번호의 자동 점검 결과 중 안 된 항목을 체크박스로 보인다.
  //   자동 점검 결과 = verify_step.py 가 ivs_assembly_checks 에 저장한 'auto:<항목>' 행(관리자 표). 내가 한 체크는 'verify:<항목>' 행(verdict ok). 새 DB 표 없음.
  //   넘어가는 기준: 홀라인·번호 대조 그림 둘이 통과(자동 ✅ 또는 내가 체크)면 번호판 파랑.
  const VERIFY_ITEMS = ['홀라인', '카메라', '돌기↔구멍', '번호 대조 그림', '읽기 표', '증거', '뒤 번호 확인'];   // (표시 이름은 아래 VERIFY_LABEL — DB 키는 그대로)
  const VERIFY_LABEL = { '홀라인': '책 위 겹침 비교(홀라인)', '카메라': '책과 같은 각도(카메라)', '돌기↔구멍': '돌기↔구멍 맞물림', '번호 대조 그림': '책 링↔모델 구멍 번호 대조', '읽기 표': '읽은 근거 기록', '증거': '3D 화면↔책 나란히 본 기록', '뒤 번호 확인': '뒤 번호 책에서 맞게 나옴(다음 번호가 진행되면 맞은 것)' };
  const VERIFY_MUST = ['홀라인', '번호 대조 그림'];
  let verifyAuto = {}, verifyLoadedFor = '';   // verifyAuto: 번호 → { 항목: {이름: ok|warn|fail}, 내용: {이름: 문장}, 시각, 상태 }
  const verifyVia = (i) => !!(verifyAuto[String(i)] && verifyAuto[String(i)]['항목'] && verifyAuto[String(i)]['항목']['뒤 번호 확인'] === 'ok');   // 뒤 번호 책에서 이 번호 부품이 맞게 나와 확인됨
  const verifyDone = (i) => verifyVia(i) || VERIFY_MUST.every((t) => checkVerdicts[i + '|verify:' + t] === 'ok' || (verifyAuto[String(i)] && verifyAuto[String(i)]['항목'] && verifyAuto[String(i)]['항목'][t] === 'ok'));
  async function loadVerifyAuto(force) {
    const b2 = bridge(); if (!b2 || !b2.checkStore || !def) return;
    if (!force && verifyLoadedFor === def.id) return; verifyLoadedFor = def.id;
    const auto = {};
    try {
      ((b2.checkStore.loadFull && await b2.checkStore.loadFull(def.id)) || []).forEach((r) => {
        if (!r || String(r.issue_key).indexOf('auto:') !== 0) return;
        const t = String(r.issue_key).slice(5), e = auto[String(r.step)] || (auto[String(r.step)] = { '항목': {}, '내용': {}, '시각': '', '상태': '통과' });
        const parts = String(r.note || '').split('|'), st = parts[0] === 'warn' || parts[0] === 'fail' || parts[0] === 'ok' ? parts[0] : (r.verdict === 'ok' ? 'ok' : 'warn');
        e['항목'][t] = st; e['내용'][t] = parts.slice(1).join('|');
        const tm = String(r.updated_at || '').slice(0, 16).replace('T', ' '); if (tm > e['시각']) e['시각'] = tm;
      });
      Object.keys(auto).forEach((k) => { const it = auto[k]['항목'], must = VERIFY_MUST.map((t) => it[t]); auto[k]['상태'] = (it['뒤 번호 확인'] === 'ok' || must.every((o) => o === 'ok')) ? '통과' : must.some((o) => o === 'fail') ? '실패' : '주의'; });
    } catch (e) { /* 자동 점검 결과를 못 읽어도 체크는 할 수 있다 */ }
    verifyAuto = auto;
  }
  // 2026-11-09 사용자 지시: 떠다니는 카드 대신 "사용 부품·필요 부품" 아래에 하단 규칙 바와 같은 칩 형태로 상시 표시한다(접으면 그 자리가 비니 바로 보임).
  function paintVerify() {
    const box = $('verifyChips');
    if (!box) return;
    if (!isAdm() || step < 1 || !def) { box.hidden = true; return; }
    if (verifyLoadedFor !== def.id) loadVerifyAuto().then(() => paintStatus());
    box.hidden = false; box.innerHTML = '';
    const n = step, a = verifyAuto[String(n)] || null, made = stepMade(def.steps[n - 1]);
    const dotColor = { ok: '#16a34a', warn: '#d97706', bad: '#ef4444' };
    const mk = (txt, title, cls, fn) => {
      const b = document.createElement('button'); b.type = 'button'; b.title = title || '';
      b.innerHTML = '<span style="color:' + (dotColor[cls] || '#9ca3af') + '">●</span> ' + txt;
      b.style.cssText = 'font-size:12px;padding:4px 10px;border-radius:14px;border:1px solid #d1d5db;background:#fff;color:#111827;cursor:pointer;';
      if (cls === 'bad') b.style.cssText += 'border-color:#ef4444;color:#b91c1c;font-weight:700;';
      else if (cls === 'ok') b.style.cssText += 'border-color:#16a34a;color:#15803d;';
      else if (cls === 'warn') b.style.cssText += 'border-color:#d97706;color:#b45309;';
      if (fn) b.addEventListener('click', fn);
      return b;
    };
    if (!made && n === last()) { box.hidden = true; return; }   // 완성 칸은 번호가 아니다
    if (!made) { box.appendChild(mk(n + '번 · 아직 안 만듦', '책과 맞는지 확인 — 아직 안 만든 번호', '', null)); return; }
    if (!((def.steps[n - 1].parts || []).length)) {   // 새 부품 없이 앞 번호 부품을 합치거나 연결만 하는 번호 — 목록은 그대로 두고 따로 표시한다(사용자 지시 2026-11-10)
      const mg = mk('합치기 · 새 부품 없음', '이 번호는 새 부품 없이 앞 번호에서 만든 부품을 합치거나 연결만 해요. 아래 점검 목록은 똑같이 체크해요.', '', null);
      mg.style.cssText += 'border-color:#2563eb;color:#1d4ed8;font-weight:700;background:#eff6ff;'; box.appendChild(mg);
    }
    box.appendChild(mk(n + '번 맞는지', '자동 점검 결과를 DB 에서 다시 읽어요(verify_step.py 를 돌린 뒤). ★ 둘(책 위 겹침 비교·번호 대조)이 확인되면(자동 또는 내가 체크) 번호판이 파랑이 됩니다.', verifyDone(n) ? 'ok' : 'warn', async () => { await loadVerifyAuto(true); paintStatus(); }));
    VERIFY_ITEMS.forEach((t) => {
      const res = a && a['항목'] ? a['항목'][t] : null, msg = (a && a['내용'] ? a['내용'][t] : '') || '';
      const checked = checkVerdicts[n + '|verify:' + t] === 'ok';
      const done = res === 'ok' || checked;
      const label = (VERIFY_MUST.indexOf(t) >= 0 ? '★' : '') + t;
      const chip = mk(label, (VERIFY_LABEL[t] || t) + (msg ? ' — ' + msg : '') + (!res && !checked ? ' (자동 점검 결과 없음 — 눌러서 직접 확인함으로 표시)' : ''), done ? 'warn' : (res === 'fail' ? 'bad' : ''), async () => {
        const b2 = bridge(); if (!b2 || !b2.checkStore) return;
        const on = !checked;
        try { await b2.checkStore.set(def.id, n, 'verify:' + t, on ? 'ok' : null); if (on) checkVerdicts[n + '|verify:' + t] = 'ok'; else delete checkVerdicts[n + '|verify:' + t]; }
        catch (e) { notice('저장에 실패했습니다: ' + e.message + ' (supabase/assembly_checks.sql 을 실행했는지 확인)'); }
        paintStatus();
      });
      box.appendChild(chip);
    });
  }
  const MARKS = [['DC모터', 'DC'], ['서보모터', 'servo'], ['IR센서', 'IR'], ['터치센서', 'touch'], ['LED센서', 'LED'], ['DC모터(R-120)', 'DC'], ['파랑LED센서', 'LED'], ['빨강LED센서', 'LED'], ['적외선센서', 'IR'], ['스위치 센서', 'touch'], ['LED', 'LED'], ['양축서보모터', 'servo'], ['130모터', 'DC'], ['레이저 모듈', 'laser'], ['DC모터(R-300)', 'DC'], ['서보모터(MS-780)', 'servo'], ['서보모터(MS-1000)', 'servo'], ['RGB LED센서', 'LED'], ['사운드센서', 'sound']];   // 모터·센서 부품 이름 → 번호 칸의 영어 표시. 새 브랜드의 부품은 여기에 더한다
  // 번호의 부품 이름. 뼈대 번호(3D 부품이 아직 없음)는 note 의 '▣ 사용 부품: 이름 개수, …' 줄에서 읽는다 — 표시·처음 정리 칩이 같이 쓴다(사용자 2026-12-29)
  const stepNames = (s) => (s.parts || []).length ? s.parts.filter((p) => !p.copyOf).map((p) => p.n || '') : (((s.note || '').match(/▣ 사용 부품:(.*)/) || [])[1] || '').split(',').map((x) => x.trim().replace(/\s+\d+개?$/, ''));
  function paintStatus() {
    const adm = isAdm();
    [$('asmSteps'), $('asmStageSteps')].forEach((box) => { if (!box) return;
      box.querySelectorAll('button[data-step]').forEach((b) => { const i = Number(b.dataset.step), st = adm ? stepStatus[i] : null, tag = i === last() ? '완성' : stepTag(i);
        const _ds = def.steps[i - 1], _merge = !!_ds && stepMade(_ds) && !(_ds.parts || []).length && i !== last();   // 새 부품 없이 합치기·연결만 하는 번호(사용자 지시 2026-11-10) — 번호판에 '합' 으로 따로 표시
        b.textContent = tag + (st === 'done' ? ' ✓' : st === 'edit' ? ' 🛠' : '') + (adm ? warnMark(i) + violMark(i) : '') + (_merge ? ' 합' : '');
        // 모터를 끼우는 번호에는 DC·서보 표시(사용자 2026-12-23). 큐보바이크는 다른 작업 중이라 뺐다
        // 영점 안내(guideOnly) 번호의 모터를 처음 옮기는 번호 = 실제로 끼우는 번호라 거기에도 붙인다(사용자 2026-12-28). copyOf = 둘째 벌 복사본(새로 끼우는 것이 아님)
        const _inst = Object.keys((_ds && _ds.moveMade) || {}).map((k) => { const [m, p] = k.split(':').map(Number), src = def.steps[m - 1]; return src && src.guideOnly && !def.steps.slice(m, i - 1).some((s) => s.moveMade && s.moveMade[k]) ? (src.parts || [])[p] : null; }).filter(Boolean);
        const _mot = !_ds || def.id === 'cubo-3-cubobike' ? [] : MARKS.filter(([m]) => [...stepNames(_ds), ..._inst.map((p) => p.n)].includes(m)).map((x) => x[1]);
        [...new Set(_mot)].forEach((t) => { const s = document.createElement('span'); s.textContent = t; s.style.cssText = 'display:inline-block;margin-left:4px;padding:0 4px;border-radius:6px;font-size:11px;font-weight:700;color:#fff;pointer-events:none;background:' + { DC: '#7C3AED', servo: '#16A34A', IR: '#DC2626', touch: '#0284C7', LED: '#EA580C' }[t] + ';'; b.appendChild(s); });   // 눌리는 대상은 단추 그대로
        // 작업 진행 표시(관리자만): 일부 번호만 만든 조립도에서 마무리하고 넘어간 번호는 파랑, 확인 필요(review)는 주황 — 안 만든 번호는 그대로 둔다
        const made = i !== last() && stepMade(def.steps[i - 1]);
        const review = !!(def.steps[i - 1] && def.steps[i - 1].review) && st !== 'done' && !verifyDone(i);   // 관리자가 ✅ 완료를 누르면 주황 → 파랑   // review: 만들었지만 마무리 안 됨(근거 약함·확인 필요) → 주황
        b.style.color = adm && made ? (review ? '#ea580c' : '#2563eb') : ''; b.style.fontWeight = adm && made ? '700' : ''; }); });   // 완성(모든 번호를 만든 뒤)에도 색을 유지한다(사용자 지시 2026-10-16)
    paintWarn();
    paintVerify();
    splitBtnRows();
    const sb = $('asmStatusBtn'); if (!sb) return;
    sb.hidden = !adm || step < 1;   // 완성에도 체크·모습 기록 버튼을 보인다(사용자 지시 2026-10-05)
    { const tb = $('asmThumbBtn'); if (tb) tb.hidden = sb.hidden; }
    ['asmLockAllBtn', 'asmUnlockAllBtn'].forEach((id) => { const e = $(id); if (e) e.hidden = sb.hidden; });
    { const rb = $('asmReloadBtn'); if (rb) rb.hidden = !adm || step < 0; }
    { const ab = $('asmAuditBtn'); if (ab) ab.hidden = !adm || step < 0; }
    ['asmAuditViewBtn', 'asmScanHBtn', 'asmScanDBtn', 'asmScanSBtn'].forEach((id) => { const e = $(id); if (e) e.hidden = !adm || step < 1; });
    { const jb = $('asmJointBtn'); if (jb) jb.hidden = !adm || step < 1; }
    { const fb = $('asmFreezeBtn'); if (fb) fb.hidden = sb.hidden; }
    const st = stepStatus[step]; sb.textContent = STATUS_LABEL[st] || '⬜ 상태 없음';
    sb.style.background = st === 'done' ? '#16a34a' : st === 'edit' ? '#f59e0b' : ''; sb.style.color = st ? '#fff' : '';
    sb.title = '이 단계의 상태(관리자만 보여요): 누를 때마다 상태 없음 → 수정중 → 완료 → 상태 없음. DB에 저장돼요';
    // 📷 카메라·❄ 모습 기록: 이 단계에 저장해 둔 값이 있으면 연두색으로 표시한다(관리자 지시 2026-10-11 — 완료 버튼처럼 저장 여부가 보이게)
    [['asmCamCopy', !!savedCams[step]], ['asmFreezeBtn', !!posesDB[step]]].forEach(([id, on]) => { const e = $(id); if (!e) return; e.style.background = on ? '#84cc16' : ''; e.style.color = on ? '#fff' : ''; e.style.borderColor = on ? '#65a30d' : ''; });
  }
  // ── 관절(중심점으로 움직이는 곳) 보기·수정 — 관리자 전용 (2026-10-16 사용자 지시: 조립도에서 바로 다른 색으로 보고, 고칠 수 있게) ──────────
  // DB: ivs_assembly_joints(관절)·ivs_assembly_joint_groups(움직이는 묶음) — supabase/assembly_joints.sql.
  // 관절 위치(pivot·axis)는 part_a 부품 기준 "로컬" 좌표(mm)로 저장한다 — 팔을 들거나 유닛을 옮겨도 관절이 부품에 붙어 따라간다. 화면에서는 그 부품의 지금 자리·방향으로 바꿔 3D 에 칠한다.
  //   색: 고정 축 = 보라 · 핀(묶음을 따라 움직임) = 파랑 · 모터 직결 구동 관절(메모에 [모터직결]) = 형광라임 · 고른 관절 = 노랑(구 + 축선)
  let jointsDB = { joints: [], groups: [] }, jointSel = null, jointDraft = null, jointOn = true, jointSel2 = null, grpDraft = null, jointPicked = null;
  const jqrot = (q, v) => { const x = q[0], y = q[1], z = q[2], w = q[3], tx = 2 * (y * v[2] - z * v[1]), ty = 2 * (z * v[0] - x * v[2]), tz = 2 * (x * v[1] - y * v[0]);
    return [v[0] + w * tx + (y * tz - z * ty), v[1] + w * ty + (z * tx - x * tz), v[2] + w * tz + (x * ty - y * tx)]; };
  const jqinv = (q) => [-q[0], -q[1], -q[2], q[3]];
  const jesc = (t) => String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
  const jr2 = (v) => Math.round(Number(v) * 100) / 100;
  function partPose(name) { const b = bridge(); if (!b || !b.serialize) return null; const i = lastLabels.indexOf(name); if (i < 0) return null; const s2 = b.serialize()[i]; return s2 && s2.pos && s2.quat ? { pos: s2.pos, quat: s2.quat } : null; }
  function jointWorld(j) { const P = partPose(j.part_a); if (!P) return null;
    const lp = jqrot(P.quat, [Number(j.pivot_x), Number(j.pivot_y), Number(j.pivot_z)]), ax = jqrot(P.quat, [Number(j.axis_x), Number(j.axis_y), Number(j.axis_z)]);
    return { pos: [P.pos[0] + lp[0], P.pos[1] + lp[1], P.pos[2] + lp[2]], axis: ax }; }
  function jointLocal(partA, wpos, waxis) { const P = partPose(partA); if (!P) return null; const qi = jqinv(P.quat);
    const lp = jqrot(qi, [wpos[0] - P.pos[0], wpos[1] - P.pos[1], wpos[2] - P.pos[2]]), la = jqrot(qi, waxis); return { pos: lp, axis: la }; }
  function paintJoints() {
    const b = bridge(); if (!b || !b.jointLayer) return;
    if (!isAdm() || !jointOn || !def || step < 1) { b.jointLayer.set([]); return; }
    const list = [];
    jointsDB.joints.forEach((j) => { const row = jointSel === j.joint_id && jointDraft ? jointDraft : j; if (step < Number(j.step)) return;
      const pi = lastLabels.indexOf(row.part_a); if (pi >= 0) list.push({ id: j.joint_id, partIndex: pi, kind: row.kind, driver: !!row.is_driver, motor: !!row.is_driver && String(row.note || '').includes('[모터직결]'), selected: jointSel === j.joint_id }); });   // 관절이 가리키는 부품(part_a)을 칠한다
    if (jointDraft && jointSel === '__new') { const pi = lastLabels.indexOf(jointDraft.part_a); if (pi >= 0) list.push({ id: '__new', partIndex: pi, kind: jointDraft.kind, driver: !!jointDraft.is_driver, motor: !!jointDraft.is_driver && String(jointDraft.note || '').includes('[모터직결]'), selected: true }); }
    // 스카이: 축이 붙은 모터는 관절 등록과 상관없이 쓰는 번호마다 축 조각을 칠한다(사용자 2026-12-22)
    if (String(def.id).startsWith('sky-')) lastLabels.forEach((nm, i) => { if (/모터/.test(nm) && !list.some((l) => l.partIndex === i)) list.push({ id: 'axle:' + i, partIndex: i, kind: 'axis', driver: true, motor: true, axleOnly: true }); });
    b.jointLayer.set(list, null);   // 선택은 일반 부품 선택 + 아래 __ivsOnPartClick 이 한다(관절 부품도 일반 부품처럼 선택되고, 관절 정보가 같이 열린다)
  }
  function loadJoints() {
    const b = bridge(); jointsDB = { joints: [], groups: [] }; jointSel = null; jointDraft = null; jointSel2 = null; grpDraft = null;
    if (!isAdm() || !b || !b.jointStore || !def) { paintJoints(); return; }
    const mine = def.id; b.jointStore.load(mine).then((m) => { if (!def || def.id !== mine) return; jointsDB = Object.assign({ joints: [], groups: [] }, m || {}, { loaded: true, id: mine }); paintStatus(); paintJoints(); paintJointPanel(); if (viewing && step === last()) render(); });   // 완성 화면이면 마무리 점검의 관절 줄을 다시 그린다
  }
  function jointOptions(list, key, cur, blank) { return (blank ? '<option value="">' + jesc(blank) + '</option>' : '') + list.map((g) => '<option value="' + jesc(g[key]) + '"' + (g[key] === cur ? ' selected' : '') + '>' + jesc(g.name ? g.name + ' (' + g[key] + ')' : g[key]) + '</option>').join(''); }
  function paintJointPanel() {
    const el = $('asmJointPanel'); if (!el || el.hidden) return;
    const J = jointDraft || jointsDB.joints.find((j) => j.joint_id === jointSel) || null, isNew = jointSel === '__new';
    const w = J ? jointWorld(J) : null, inp = 'width:62px;padding:2px 4px;border:1px solid #cbd5e1;border-radius:6px;font-size:12px;', txt = 'width:100%;padding:3px 5px;border:1px solid #cbd5e1;border-radius:6px;font-size:12px;box-sizing:border-box;', btn = 'padding:4px 10px;border-radius:8px;border:1px solid #94a3b8;background:#f8fafc;font-size:12px;font-weight:600;cursor:pointer;';
    const n3 = (a, id) => [0, 1, 2].map((k) => '<input id="' + id + k + '" type="number" step="0.5" value="' + (a ? jr2(a[k]) : '') + '" style="' + inp + '">').join(' ');
    let h = '<div data-jtdrag="1" title="제목 줄을 끌어서 옮겨요" style="display:flex;align-items:center;gap:8px;margin-bottom:6px;cursor:move;user-select:none;touch-action:none;"><b style="font-size:13px;">🔩 관절 (관리자) ⠿</b><label style="margin-left:auto;font-weight:600;"><input id="jtOn" type="checkbox"' + (jointOn ? ' checked' : '') + '> 화면에 칠하기</label><button id="jtClose" style="' + btn + '">닫기</button></div>';
    h += '<div style="color:#475569;margin-bottom:6px;">관절 부품(T축·축·리벳)은 모두 <b style="color:#d11fb0">분홍</b>으로 칠해져요. 고른 관절은 <b style="color:#b8860b">노랑</b>. 3D 화면에서 부품을 누르면 그 부품의 일반 정보와 함께 관절 정보가 여기에 나와요. 중심·축 숫자는 이 번호 화면 기준(mm)이에요.</div>';
    { const si = bridge() && bridge().selectedPartIndex ? bridge().selectedPartIndex() : -1, sn = (jointPicked && lastLabels.indexOf(jointPicked) >= 0) ? jointPicked : (si >= 0 ? lastLabels[si] : '');
      const already = sn ? jointsDB.joints.filter((j) => j.part_a === sn) : [];
      h += '<div style="background:#fdf2f8;border:1px solid #f0abfc;border-radius:8px;padding:6px 8px;margin-bottom:6px;"><div style="font-weight:700;">부품을 눌러 관절로 등록</div><div style="margin:3px 0;">고른 부품: <b>' + (sn ? jesc(sn) : '없음 — 아래 🎯 를 누르고 3D 화면의 부품을 누르세요') + '</b>' + (already.length ? ' <span style="color:#b45309;">(이미 관절 ' + already.map((j) => jesc(j.name)).join(', ') + ')</span>' : '') + '</div><div style="display:flex;gap:6px;"><button id="jtPick" style="' + btn + '" title="누른 뒤 3D 화면에서 부품 하나를 누르세요">🎯 3D 화면에서 부품 찍기</button><button id="jtReg" style="' + btn + '"' + (sn ? '' : ' disabled') + '>🔩 이 부품을 관절로 등록</button></div></div>'; }
    h += '<div style="display:flex;gap:6px;margin-bottom:6px;"><select id="jtSel" style="' + txt + '"><option value="">— 관절 고르기 (' + jointsDB.joints.length + '개) —</option>' + jointsDB.joints.map((j) => '<option value="' + jesc(j.joint_id) + '"' + (j.joint_id === jointSel ? ' selected' : '') + '>' + (j.step > step ? '· ' : '') + jesc(j.name) + ' (' + jesc(j.joint_id) + ', ' + j.step + '번~)</option>').join('') + '</select><button id="jtNew" style="' + btn + '">+ 새 관절</button></div>';
    if (J) {
      h += '<div style="display:grid;grid-template-columns:78px 1fr;gap:4px 6px;align-items:center;">';
      h += '<span>이름표</span><input id="jtId" style="' + txt + '" value="' + jesc(J.joint_id) + '"' + (isNew ? '' : ' readonly') + '>';
      h += '<span>이름</span><input id="jtName" style="' + txt + '" value="' + jesc(J.name) + '">';
      h += '<span>시작 번호</span><input id="jtStep" type="number" style="' + inp + '" value="' + jesc(J.step) + '">';
      h += '<span>종류</span><span><select id="jtKind"><option value="axis"' + (J.kind === 'axis' ? ' selected' : '') + '>고정 축(판에 고정)</option><option value="pin"' + (J.kind === 'pin' ? ' selected' : '') + '>핀(묶음을 따라 움직임)</option></select> <label><input id="jtDrv" type="checkbox"' + (J.is_driver ? ' checked' : '') + '> 구동</label></span>';
      h += '<span>소속 묶음</span><select id="jtGrp" style="' + txt + '">' + jointOptions(jointsDB.groups, 'group_id', J.group_id, '(없음)') + '</select>';
      h += '<span>올라타는 묶음</span><select id="jtRide" style="' + txt + '">' + jointOptions(jointsDB.groups, 'group_id', J.rides_group_id, '(없음)') + '</select>';
      h += '<span>색칠할 부품 A</span><input id="jtPA" list="jtParts" style="' + txt + '" value="' + jesc(J.part_a) + '"><datalist id="jtParts">' + lastLabels.map((l) => '<option value="' + jesc(l) + '">').join('') + '</datalist>';
      h += '<span>이어진 부품 B</span><input id="jtPB" list="jtParts" style="' + txt + '" value="' + jesc(J.part_b) + '">';
      h += '<span>중심 x y z</span><span>' + n3(w && w.pos, 'jtP') + '</span>';
      h += '<span>축 x y z</span><span>' + n3(w && w.axis, 'jtA') + '</span>';
      h += '<span>각도 범위</span><span><input id="jtMin" type="number" style="' + inp + '" value="' + (J.min_angle == null ? '' : J.min_angle) + '" placeholder="최소"> ~ <input id="jtMax" type="number" style="' + inp + '" value="' + (J.max_angle == null ? '' : J.max_angle) + '" placeholder="최대"> 도</span>';
      h += '<span>메모</span><textarea id="jtNote" rows="3" style="' + txt + '">' + jesc(J.note || '') + '</textarea></div>';
      h += (w ? '' : '<div style="color:#b91c1c;margin-top:4px;">이 번호 화면에는 색칠할 부품 A("' + jesc(J.part_a) + '")가 없어서 위치를 못 그려요. 부품이 있는 번호로 가거나 이름을 고쳐 주세요.</div>');
      h += '<div style="display:flex;gap:6px;margin-top:8px;"><button id="jtSave" style="' + btn + 'background:#2563eb;color:#fff;border-color:#2563eb;">저장</button>' + (isNew ? '' : '<button id="jtDel" style="' + btn + 'color:#b91c1c;">삭제</button>') + '<button id="jtCam" style="' + btn + '" title="화면 가운데(카메라가 보는 점)로 중심을 옮겨요">중심을 화면 가운데로</button></div>';
    }
    h += '<details style="margin-top:10px;"' + (jointSel2 ? ' open' : '') + '><summary style="cursor:pointer;font-weight:700;">움직이는 묶음 (' + jointsDB.groups.length + '개)</summary><div style="margin-top:6px;">';
    h += '<div style="display:flex;gap:6px;margin-bottom:6px;"><select id="gpSel" style="' + txt + '"><option value="">— 묶음 고르기 —</option>' + jointOptions(jointsDB.groups, 'group_id', jointSel2) + '</select><button id="gpNew" style="' + btn + '">+ 새 묶음</button></div>';
    if (grpDraft) { const G = grpDraft;
      h += '<div style="display:grid;grid-template-columns:78px 1fr;gap:4px 6px;align-items:center;"><span>이름표</span><input id="gpId" style="' + txt + '" value="' + jesc(G.group_id) + '"' + (jointSel2 === '__new' ? '' : ' readonly') + '>';
      h += '<span>이름</span><input id="gpName" style="' + txt + '" value="' + jesc(G.name) + '">';
      h += '<span>종류</span><span><select id="gpKind"><option value="body"' + (G.kind === 'body' ? ' selected' : '') + '>덩어리(축 기준 회전)</option><option value="link"' + (G.kind === 'link' ? ' selected' : '') + '>막대(양 끝 관절 사이)</option></select> 길이 <input id="gpLen" type="number" style="' + inp + '" value="' + (G.link_length == null ? '' : G.link_length) + '"></span>';
      h += '<span>바깥 묶음</span><select id="gpPar" style="' + txt + '">' + jointOptions(jointsDB.groups.filter((g) => g.group_id !== G.group_id), 'group_id', G.parent_group_id, '(없음)') + '</select>';
      h += '<span>중심 관절</span><select id="gpRoot" style="' + txt + '">' + jointOptions(jointsDB.joints.map((j) => ({ group_id: j.joint_id, name: j.name })), 'group_id', G.root_joint_id, '(없음)') + '</select>';
      h += '<span>부품들</span><textarea id="gpMem" rows="4" style="' + txt + '" placeholder="한 줄에 부품 하나(예: 215프레임 1번)">' + jesc((G.members || []).map((m) => m.name).join(String.fromCharCode(10))) + '</textarea>';
      h += '<span>메모</span><textarea id="gpNote" rows="2" style="' + txt + '">' + jesc(G.note || '') + '</textarea></div>';
      h += '<div style="display:flex;gap:6px;margin-top:8px;"><button id="gpSave" style="' + btn + 'background:#2563eb;color:#fff;border-color:#2563eb;">묶음 저장</button>' + (jointSel2 === '__new' ? '' : '<button id="gpDel" style="' + btn + 'color:#b91c1c;">묶음 삭제</button>') + '<button id="gpFill" style="' + btn + '" title="지금 화면의 부품 이름들을 넣어요">지금 부품 이름 넣기</button></div>'; }
    h += '</div></details><div id="jtMsg" style="margin-top:6px;color:#475569;"></div>';
    el.innerHTML = h; wireJointPanel();
  }
  function jmsg(t, bad) { const m = $('jtMsg'); if (m) { m.textContent = t; m.style.color = bad ? '#b91c1c' : '#15803d'; } }
  function readJointForm() {   // 폼의 값(이 번호 화면 기준 좌표)을 부품 A 기준 로컬 좌표 행으로 바꾼다
    const g = (id) => { const e = $(id); return e ? e.value : ''; }, num = (id) => Number(g(id));
    const a = [num('jtA0'), num('jtA1'), num('jtA2')], L = Math.hypot(a[0], a[1], a[2]) || 1, pa = g('jtPA');
    const loc = jointLocal(pa, [num('jtP0'), num('jtP1'), num('jtP2')], [a[0] / L, a[1] / L, a[2] / L]);
    const base = jointDraft || jointsDB.joints.find((j) => j.joint_id === jointSel) || {};
    const row = Object.assign({}, base, { assembly_id: def.id, joint_id: g('jtId').trim(), name: g('jtName').trim(), step: Math.max(1, Math.round(num('jtStep')) || 1), kind: g('jtKind'), is_driver: !!($('jtDrv') && $('jtDrv').checked),
      group_id: g('jtGrp') || null, rides_group_id: g('jtRide') || null, part_a: pa, part_b: g('jtPB').trim(), min_angle: g('jtMin') === '' ? null : num('jtMin'), max_angle: g('jtMax') === '' ? null : num('jtMax'), note: g('jtNote') });
    if (loc) { row.pivot_x = jr2(loc.pos[0]); row.pivot_y = jr2(loc.pos[1]); row.pivot_z = jr2(loc.pos[2]); row.axis_x = Math.round(loc.axis[0] * 1000) / 1000; row.axis_y = Math.round(loc.axis[1] * 1000) / 1000; row.axis_z = Math.round(loc.axis[2] * 1000) / 1000; }
    row._noLocal = !loc; return row;
  }
  function wireJointPanel() {
    const b = bridge(), on = (id, ev, fn) => { const e = $(id); if (e) e.addEventListener(ev, fn); };
    on('jtClose', 'click', () => { $('asmJointPanel').hidden = true; });
    on('jtOn', 'change', (ev) => { jointOn = ev.target.checked; paintJoints(); });
    on('jtSel', 'change', (ev) => { jointSel = ev.target.value || null; jointDraft = null; paintJoints(); paintJointPanel(); });
    on('jtPick', 'click', () => { if (!b.pickPart) return; jmsg('3D 화면에서 부품 하나를 누르세요…'); b.pickPart((i) => { jointPicked = i >= 0 ? lastLabels[i] : null; paintJointPanel(); jmsg(i >= 0 ? '"' + lastLabels[i] + '" 를 골랐어요. 아래 "관절로 등록"을 누르세요.' : '부품을 못 찾았어요. 다시 🎯 를 누르고 부품을 누르세요.', i < 0); }); });
    on('jtReg', 'click', () => { const si = b.selectedPartIndex ? b.selectedPartIndex() : -1; const pa0 = (jointPicked && lastLabels.indexOf(jointPicked) >= 0) ? jointPicked : (si >= 0 ? lastLabels[si] : ''); if (!pa0) { jmsg('먼저 🎯 로 부품 하나를 찍어 주세요.', true); return; }
      const pa = pa0, P = partPose(pa); if (!P) { jmsg('부품 위치를 못 읽었어요.', true); return; }
      const ids = new Set(jointsDB.joints.map((j) => j.joint_id)); let k = 1; const base = 'j_' + pa.replace(/\s+/g, '').replace(/[^0-9A-Za-z가-힣]/g, ''); let jid = base; while (ids.has(jid)) jid = base + '_' + (++k);
      jointSel = '__new'; jointDraft = { assembly_id: def.id, joint_id: jid, name: pa + ' 관절', step: Math.max(1, step), group_id: null, kind: 'pin', rides_group_id: null, is_driver: false, part_a: pa, part_b: '', pivot_x: 0, pivot_y: 0, pivot_z: 0, axis_x: 0, axis_y: 1, axis_z: 0, min_angle: null, max_angle: null, note: '' };
      paintJoints(); paintJointPanel(); jmsg('"' + pa + '" 를 관절로 올렸어요. 종류·이어진 부품 B 를 정하고 저장하세요.'); });
    on('jtNew', 'click', () => { const cs = b.camState ? b.camState() : { target: [0, 0, 0] }, pa = lastLabels[0] || '';
      jointSel = '__new'; jointDraft = { assembly_id: def.id, joint_id: '', name: '새 관절', step: Math.max(1, step), group_id: null, kind: 'pin', rides_group_id: null, is_driver: false, part_a: pa, part_b: '', pivot_x: 0, pivot_y: 0, pivot_z: 0, axis_x: 0, axis_y: 0, axis_z: 1, min_angle: null, max_angle: null, note: '' };
      const lp = jointLocal(pa, cs.target, [0, 0, 1]); if (lp) { jointDraft.pivot_x = jr2(lp.pos[0]); jointDraft.pivot_y = jr2(lp.pos[1]); jointDraft.pivot_z = jr2(lp.pos[2]); jointDraft.axis_x = jr2(lp.axis[0]); jointDraft.axis_y = jr2(lp.axis[1]); jointDraft.axis_z = jr2(lp.axis[2]); }
      paintJoints(); paintJointPanel(); });
    ['jtP0', 'jtP1', 'jtP2', 'jtA0', 'jtA1', 'jtA2', 'jtKind', 'jtDrv', 'jtPA'].forEach((id) => on(id, 'input', () => { const r = readJointForm(); if (r._noLocal) return; jointDraft = r; paintJoints(); }));
    on('jtCam', 'click', () => { const cs = b.camState(); ['jtP0', 'jtP1', 'jtP2'].forEach((id, k) => { const e = $(id); if (e) e.value = jr2(cs.target[k]); }); const r = readJointForm(); if (!r._noLocal) { jointDraft = r; paintJoints(); } });
    on('jtSave', 'click', async () => { const r = readJointForm(); if (!r.joint_id || !r.name || !r.part_a || !r.part_b) { jmsg('이름표·이름·부품 A·부품 B 를 모두 적어 주세요.', true); return; }
      if (r._noLocal) { jmsg('색칠할 부품 A 가 이 번호 화면에 없어서 위치를 못 저장해요. 부품이 있는 번호에서 저장해 주세요.', true); return; }
      delete r._noLocal; delete r.id; delete r.updated_at; delete r.updated_by;
      try { const saved = await b.jointStore.saveJoint(r); const i = jointsDB.joints.findIndex((j) => j.joint_id === saved.joint_id); if (i >= 0) jointsDB.joints[i] = saved; else jointsDB.joints.push(saved); jointSel = saved.joint_id; jointDraft = null; paintJoints(); paintJointPanel(); jmsg('저장했어요: ' + saved.name); }
      catch (e) { jmsg(e.message, true); } });
    on('jtDel', 'click', async () => { const j = jointsDB.joints.find((x) => x.joint_id === jointSel); if (!j || !window.confirm('관절 "' + j.name + '" 을(를) 지울까요?')) return;
      try { await b.jointStore.removeJoint(def.id, j.joint_id); jointsDB.joints = jointsDB.joints.filter((x) => x.joint_id !== j.joint_id); jointSel = null; jointDraft = null; paintJoints(); paintJointPanel(); jmsg('지웠어요.'); } catch (e) { jmsg(e.message, true); } });
    on('gpSel', 'change', (ev) => { jointSel2 = ev.target.value || null; grpDraft = jointSel2 ? JSON.parse(JSON.stringify(jointsDB.groups.find((g) => g.group_id === jointSel2) || null)) : null; paintJointPanel(); });
    on('gpNew', 'click', () => { jointSel2 = '__new'; grpDraft = { assembly_id: def.id, group_id: '', name: '새 묶음', kind: 'body', link_length: null, parent_group_id: null, root_joint_id: null, members: [], note: '' }; paintJointPanel(); });
    on('gpFill', 'click', () => { const e = $('gpMem'); if (e) e.value = lastLabels.join(String.fromCharCode(10)); });
    on('gpSave', 'click', async () => { const g = (id) => ($(id) ? $(id).value : '');
      const r = Object.assign({}, grpDraft, { assembly_id: def.id, group_id: g('gpId').trim(), name: g('gpName').trim(), kind: g('gpKind'), link_length: g('gpLen') === '' ? null : Number(g('gpLen')), parent_group_id: g('gpPar') || null, root_joint_id: g('gpRoot') || null,
        members: g('gpMem').split(String.fromCharCode(10)).map((t) => t.trim()).filter(Boolean).map((t) => ({ name: t })), note: g('gpNote') });
      if (!r.group_id || !r.name) { jmsg('묶음 이름표와 이름을 적어 주세요.', true); return; } delete r.id; delete r.updated_at; delete r.updated_by;
      try { const saved = await b.jointStore.saveGroup(r); const i = jointsDB.groups.findIndex((x) => x.group_id === saved.group_id); if (i >= 0) jointsDB.groups[i] = saved; else jointsDB.groups.push(saved); jointSel2 = saved.group_id; grpDraft = JSON.parse(JSON.stringify(saved)); paintJointPanel(); jmsg('묶음을 저장했어요: ' + saved.name); } catch (e) { jmsg(e.message, true); } });
    on('gpDel', 'click', async () => { const G = jointsDB.groups.find((x) => x.group_id === jointSel2); if (!G || !window.confirm('묶음 "' + G.name + '" 을(를) 지울까요?')) return;
      try { await b.jointStore.removeGroup(def.id, G.group_id); jointsDB.groups = jointsDB.groups.filter((x) => x.group_id !== G.group_id); jointSel2 = null; grpDraft = null; paintJointPanel(); jmsg('지웠어요.'); } catch (e) { jmsg(e.message, true); } });
  }
  // 부품을 누르면(일반 선택은 그대로) 그 부품이 관절이면 관절 정보를 패널에 연다 — 관절이 아니면 패널이 열려 있을 때 "관절로 등록" 후보로 보여 준다
  window.__ivsOnPartClick = (idx) => { if (!isAdm() || !def || step < 1 || idx < 0) return; const nm = lastLabels[idx]; if (!nm) return;
    setTimeout(() => { const el = $('asmJointPanel'); if (!el) return; jointPicked = nm; const j = jointsDB.joints.find((x) => x.part_a === nm && step >= Number(x.step));
      if (j) { jointSel = j.joint_id; jointDraft = null; el.hidden = false; } else if (!el.hidden) { jointSel = null; jointDraft = null; } else return;
      paintJoints(); paintJointPanel(); }, 80); };
  window.__ivsOnPartSelect = () => { const el = $('asmJointPanel'); if (!el || el.hidden || !isAdm()) return; clearTimeout(window.__jtSelT); window.__jtSelT = setTimeout(() => { const act = document.activeElement; if (act && el.contains(act) && /INPUT|TEXTAREA|SELECT/.test(act.tagName)) return; paintJointPanel(); }, 60); };   // 부품을 고르면 패널의 "고른 부품" 줄을 갱신
  function wireJointDrag(el) {   // 제목 줄을 끌면 패널이 움직인다(2026-10-16 사용자 지시). 놓은 자리는 이 브라우저에 기억한다.
    const KEY = 'ivs-joint-panel-pos';
    const put = (x, y) => { const w = el.offsetWidth, h2 = Math.min(el.offsetHeight, window.innerHeight); x = Math.max(8 - w + 80, Math.min(window.innerWidth - 80, x)); y = Math.max(0, Math.min(window.innerHeight - 40, y)); el.style.left = x + 'px'; el.style.top = y + 'px'; el.style.right = 'auto'; el.style.bottom = 'auto'; };
    try { const sv = JSON.parse(localStorage.getItem(KEY) || 'null'); if (sv && isFinite(sv.x) && isFinite(sv.y)) put(sv.x, sv.y); } catch (e) { /* 기억 못 해도 기본 자리에 뜬다 */ }
    let drag = null;
    el.addEventListener('pointerdown', (ev) => { const hd = ev.target.closest && ev.target.closest('[data-jtdrag]'); if (!hd || ev.target.closest('button,input,select,textarea,label')) return;
      const r = el.getBoundingClientRect(); drag = { dx: ev.clientX - r.left, dy: ev.clientY - r.top, id: ev.pointerId }; try { el.setPointerCapture(ev.pointerId); } catch (e) { /* 캡처 못 해도 끌린다 */ } ev.preventDefault(); });
    el.addEventListener('pointermove', (ev) => { if (!drag || ev.pointerId !== drag.id) return; put(ev.clientX - drag.dx, ev.clientY - drag.dy); });
    const end = (ev) => { if (!drag || ev.pointerId !== drag.id) return; drag = null; try { const r = el.getBoundingClientRect(); localStorage.setItem(KEY, JSON.stringify({ x: Math.round(r.left), y: Math.round(r.top) })); } catch (e) { /* 저장 못 해도 괜찮다 */ } };
    el.addEventListener('pointerup', end); el.addEventListener('pointercancel', end);
  }
  function ensureJointUI() {
    if (!$('asmJointPanel')) { const el = document.createElement('div'); el.id = 'asmJointPanel'; el.hidden = true;
      el.style.cssText = 'position:fixed;right:14px;bottom:14px;width:340px;max-height:80vh;overflow:auto;z-index:950;background:#fff;border:1px solid #cbd5e1;border-radius:12px;box-shadow:0 8px 28px rgba(15,23,42,.25);padding:10px 12px;font-size:12px;color:#0f172a;'; document.body.appendChild(el); wireJointDrag(el); }
    if (!$('asmJointBtn') && $('asmStatusBtn')) { const jb = document.createElement('button'); jb.type = 'button'; jb.id = 'asmJointBtn'; jb.hidden = true; jb.textContent = '🔩 관절';
      jb.style.cssText = $('asmStatusBtn').style.cssText; jb.title = '회전하는 관절(중심점)을 보고 고쳐요(관리자만). 관절 부품(T축·축·리벳)을 3D 화면에서 분홍색으로 칠해요';
      $('asmStatusBtn').parentNode.insertBefore(jb, $('asmStatusBtn'));
      jb.addEventListener('click', () => { const el = $('asmJointPanel'); el.hidden = !el.hidden; if (!el.hidden) { paintJoints(); paintJointPanel(); } }); }
  }
  function ensureStatusBtn() {
    if ($('asmStatusBtn') || !$('asmMarkMove2')) return;
    const sb = document.createElement('button'); sb.type = 'button'; sb.id = 'asmStatusBtn'; sb.hidden = true;
    sb.style.cssText = 'padding:6px 12px;font-size:12px;font-weight:600;border-radius:999px;background:var(--panel);border:1px solid var(--panel-border);color:var(--ink);';
    $('asmMarkMove2').parentNode.insertBefore(sb, $('asmMarkMove2'));
    { const fb = document.createElement('button'); fb.type = 'button'; fb.id = 'asmFreezeBtn'; fb.hidden = true; fb.textContent = '❄ 모습 기록';
      fb.style.cssText = sb.style.cssText; fb.title = '지금 부품들의 위치·회전을 이 단계의 모습으로 기록해요(관리자만). 기록한 단계는 열 때 이 모습으로 보여요. 기록한 단계에서 한 번 더 누르면 기록을 지워요';
      sb.parentNode.insertBefore(fb, sb);
      fb.addEventListener('click', async () => {
        const b2 = bridge(); if (!b2 || !b2.poseStore || !def || step < 1) return;
        if (posesDB[step]) { // 이미 기록한 단계에서 한 번 더 누르면 기록을 지운다(사용자 지시 2026-10-11) — 다시 누르면 새로 기록
          const mine0 = step;
          try { await b2.poseStore.remove(def.id, mine0); delete posesDB[mine0]; paintStatus(); b2.status(mine0 + '단계 모습 기록을 지웠어요. 이제 코드가 만든 자세로 보여요. 다시 누르면 새로 기록해요.', 'success'); notice('모습 기록을 지웠습니다.'); if (viewing && step === mine0) render(); }
          catch (e) { b2.status('모습 기록 삭제 실패: ' + e.message, 'error'); }
          return;
        }
        const ser = b2.serialize();
        if (ser.length !== lastLabels.length) { b2.status('부품 수가 달라서 기록하지 못했어요. 단계를 다시 열고 눌러 주세요.', 'error'); return; }
        const r1 = (v) => Math.round(v * 100) / 100, poses = {};
        const lfS = (def.lift && Number(def.lift[step])) || 0; // 기록은 띄우기(def.lift) 전 자리로 저장한다 — 열 때 다시 띄운다
        ser.forEach((x, i) => { poses[lastLabels[i]] = { p: [x.pos[0], x.pos[1] - lfS, x.pos[2]].map(r1), q: (x.quat || []).map((v) => Math.round(v * 100000) / 100000), r: (x.rot || []).map(r1) }; });
        const mine = step;
        try { await b2.poseStore.save(def.id, mine, poses); posesDB[mine] = poses; paintStatus(); b2.status(mine + '단계 부품 모습을 기록했어요. 이제 이 단계를 열면 이 모습으로 보여요.', 'success'); notice('모습이 저장되었습니다.'); }
        catch (e) { b2.status('모습 기록 실패: ' + e.message + ' (supabase/assembly_poses.sql 을 실행했는지 확인)', 'error'); }
      });
    }
    { const ab = document.createElement('button'); ab.type = 'button'; ab.id = 'asmAuditBtn'; ab.hidden = true; ab.textContent = '🔍 마무리 점검';
      ab.style.cssText = sb.style.cssText; ab.title = '지금까지 만든 번호를 한꺼번에 점검하고, 높이·앞뒤·좌우 스캔을 한 번씩 돌린 뒤 결과를 브리핑해요(관리자만). 완성 단계에 가면 점검만 저절로도 보여요';
      sb.parentNode.insertBefore(ab, sb);
      ab.addEventListener('click', async () => {
        if (!def) return;
        const NL = String.fromCharCode(10), b2 = bridge();
        // 마무리 점검(2026-10-17 관리자 지시): 스캔 셋(높이·앞뒤·좌우)을 한 번씩 천천히 돌린 뒤 결과를 브리핑으로 보여 준다
        const res = [];
        if (b2 && b2.scanSweep && step >= 1) {
          ab.disabled = true; const keep = ab.textContent;
          for (const m of ['height', 'depth', 'sym']) {
            ab.textContent = '🔍 스캔 중… ' + (res.length + 1) + '/3';
            const r = await new Promise((ok) => { const rv = b2.scanSweep(m, { trips: 1, legMs: 4500, onDone: ok, labels: lastLabels }); if (rv !== 'ok') ok(null); });
            if (!r) break; res.push(r);
          }
          ab.textContent = keep; ab.disabled = false;
        }
        const jl = jointCheckLines();   // 관절 자동 검사를 먼저 돌려 두면 위 관절 목록에 통과 여부가 같이 나온다
        const out = auditLines(); out.push('', '━ 🩻 엑스레이 브리핑(이 번호 ' + (step === last() ? '완성' : step) + ') ━');
        if (res.length < 3) out.push('스캔이 중간에 멈춰서 ' + res.length + '/3개만 돌았어요.');
        const xr = res[0] && res[0].xray, gap = (a) => a.map((x) => x[0] === x[1] ? x[0] + 'mm' : x[0] + '~' + x[1] + 'mm').join(', '), at = (v) => '(' + v.join(', ') + ')', more = (a, n) => a.length > n ? ' … 외 ' + (a.length - n) + '개' : '';
        const base = (nmx) => String(nmx).replace(/\s*\d+번.*$/, '').trim();
        if (xr) {
          out.push(xr.overlaps.length ? '⚠ 겹침 ' + xr.overlaps.length + '쌍(서로 파고든 부품):' : '☑ 겹침 없음(몸통 상자 기준)');
          xr.overlaps.slice(0, 8).forEach((q) => out.push('   · ' + q.a + ' ↔ ' + q.b + ' ' + at(q.at))); if (xr.overlaps.length > 8) out.push('   · …' + more(xr.overlaps, 8));
          out.push(xr.floating.length ? '⚠ 공중에 뜬 부품 ' + xr.floating.length + '개(어느 부품과도 안 닿음):' : '☑ 공중에 뜬 부품 없음');
          xr.floating.slice(0, 8).forEach((q) => out.push('   · ' + q.name + ' ' + at(q.at)));
          out.push(xr.asym.length ? '⚠ 좌우 짝 없는 부품 ' + xr.asym.length + '개(가운데 거울 자리에 같은 부품이 없음 — 한쪽만 놓은 것일 수 있음):' : '☑ 좌우 짝이 모두 있음');
          xr.asym.slice(0, 8).forEach((q) => out.push('   · ' + q.name + ' ' + at(q.at))); if (xr.asym.length > 8) out.push('   · …' + more(xr.asym, 8));
          const hid = {}; xr.hidden.forEach((q) => { const k = base(q.name); hid[k] = (hid[k] || 0) + 1; });
          out.push(xr.hidden.length ? '🕳 겉에서 안 보이는 안쪽 부품 ' + xr.hidden.length + '개: ' + Object.keys(hid).map((k) => k + ' ' + hid[k]).join(', ') : '🕳 안에 완전히 묻힌 부품 없음');
        }
        jl.forEach((l) => out.push(l));
        res.forEach((r) => {
          if (r.mode === 'height') {
            out.push('⬆ 높이: 바닥 ' + r.min[1] + 'mm ~ 맨 위 ' + r.max[1] + 'mm(높이 ' + r.size[1] + 'mm) · ' + (r.zero.length ? '⚠ 비어 있는 층 ' + gap(r.zero) : '빈 층 없음'));
            const runs = (r.runs || []).filter((q) => q.to - q.from >= 4 && Object.keys(q.comp).length).slice(0, 12);
            runs.forEach((q) => out.push('   y ' + q.from + '~' + q.to + 'mm: ' + Object.keys(q.comp).slice(0, 6).map((k) => k + ' ' + q.comp[k]).join(', ') + (Object.keys(q.comp).length > 6 ? ' …' : '')));
          }
          else if (r.mode === 'depth') out.push('↕ 앞뒤: 앞 z ' + r.max[2] + 'mm ~ 뒤 z ' + r.min[2] + 'mm(길이 ' + r.size[2] + 'mm) · ' + (r.zero.length ? '⚠ 비어 있는 층 ' + gap(r.zero) : '빈 층 없음'));
          else out.push('↔ 좌우: 폭 ' + r.size[0] + 'mm · ' + (r.mism.length ? '⚠ 왼쪽·오른쪽 부품 수가 다른 구간(가운데에서 거리) ' + gap(r.mism) : '왼쪽·오른쪽 개수가 끝까지 같음'));
        });
        lastAuditText = out.join(NL); notice(lastAuditText, null, { copy: true, rich: true, lineHook: jointLineHook });
      }); }
    { const vb = document.createElement('button'); vb.type = 'button'; vb.id = 'asmAuditViewBtn'; vb.hidden = true; vb.textContent = '📄 점검 결과 보기';
      vb.style.cssText = sb.style.cssText; vb.title = '가장 최근 마무리 점검 브리핑을 다시 보여 줘요(스캔을 다시 돌리지 않아요, 관리자만)';
      sb.parentNode.insertBefore(vb, sb);
      vb.addEventListener('click', () => {
        if (lastAuditText) { notice(lastAuditText, null, { copy: true, rich: true, lineHook: jointLineHook }); return; }
        // 아직 마무리 점검을 안 돌렸으면 스캔 없이 계산만 빠르게 해서 같은 모양의 모달만 띄운다(점검·관절·엑스레이)
        const NL = String.fromCharCode(10), b2 = bridge(), jl = jointCheckLines(), out = auditLines();
        out.push('', '━ 🩻 엑스레이 브리핑(스캔 없이 계산만) ━');
        const xr = b2 && b2.xray ? b2.xray(lastLabels) : null, at = (v) => '(' + v.join(', ') + ')';
        if (xr) { out.push(xr.overlaps.length ? '⚠ 겹침 ' + xr.overlaps.length + '쌍:' : '☑ 겹침 없음(몸통 상자 기준)'); xr.overlaps.slice(0, 8).forEach((q) => out.push('   · ' + q.a + ' ↔ ' + q.b + ' ' + at(q.at)));
          out.push(xr.floating.length ? '⚠ 공중에 뜬 부품 ' + xr.floating.length + '개:' : '☑ 공중에 뜬 부품 없음'); xr.floating.slice(0, 8).forEach((q) => out.push('   · ' + q.name + ' ' + at(q.at)));
          out.push(xr.asym.length ? '⚠ 좌우 짝 없는 부품 ' + xr.asym.length + '개:' : '☑ 좌우 짝이 모두 있음'); xr.asym.slice(0, 8).forEach((q) => out.push('   · ' + q.name + ' ' + at(q.at))); }
        jl.forEach((l) => out.push(l)); out.push('', '(높이·앞뒤·좌우 스캔 결과는 🔍 마무리 점검을 눌러야 나와요)');
        notice(out.join(NL), null, { copy: true, rich: true, lineHook: jointLineHook });
      }); }
    [['asmScanHBtn', '⬆ 높이 스캔', 'height', '바닥에서 위로 불투명한 면이 천천히 올라갔다 내려오기를 두 번 해요. 그 높이의 부품 수를 보여 줘요(관리자만). 다시 누르면 멈춰요'], ['asmScanDBtn', '↕ 앞뒤 스캔', 'depth', '맨 앞(+Z)에서 뒤로 면이 천천히 갔다 오기를 두 번 해요. 그 층의 부품 수를 보여 줘요(관리자만). 다시 누르면 멈춰요'], ['asmScanSBtn', '↔ 좌우 스캔', 'sym', '가운데(X=0)에서 좌우로 면 둘이 천천히 벌어졌다 오기를 두 번 해요. 양쪽 부품 수를 비교해요(관리자만). 다시 누르면 멈춰요']].forEach(([id, label, mode, tip]) => {
      const b0 = document.createElement('button'); b0.type = 'button'; b0.id = id; b0.hidden = true; b0.textContent = label; b0.style.cssText = sb.style.cssText; b0.title = tip;
      sb.parentNode.insertBefore(b0, sb);
      b0.addEventListener('click', () => { const b2 = bridge(); if (b2 && b2.scanSweep) b2.scanSweep(mode, { labels: lastLabels }); });
    });
    { const rb = document.createElement('button'); rb.type = 'button'; rb.id = 'asmReloadBtn'; rb.hidden = true; rb.textContent = '↻ 새로고침';
      rb.style.cssText = sb.style.cssText; rb.title = '지금 보는 단계 하나만 데이터를 다시 불러와요(관리자만). Shift+클릭 = 페이지 전체 새로고침';
      sb.parentNode.insertBefore(rb, sb);
      // 지금 보는 단계 하나만 다시 불러온다(사용자 지시 2026-10-05: 15번을 고치면 15번만) — 페이지·다른 단계·카메라는 그대로. Shift 를 누르고 누르면 예전처럼 페이지 전체를 새로 불러온다.
      rb.addEventListener('click', async (ev) => {
        const fullReload = () => {
          try { sessionStorage.setItem('ivs-asm-restore', JSON.stringify({ sel: [...document.querySelectorAll('select')].slice(0, 3).map((x) => x.value), step })); } catch (e) { /* 저장 못 해도 새로고침은 한다 */ }
          notice('페이지를 새로 불러옵니다. 보던 차시와 단계는 다시 열려요.', () => location.reload());
        };
        if (ev.shiftKey || !def || step < 1 || step > def.steps.length) { fullReload(); return; }
        const mine = step;
        try {
          const res = await fetch('design-assemblies.js?ts=' + Date.now(), { cache: 'no-store' });
          if (!res.ok) throw new Error('데이터 파일을 못 읽었어요(' + res.status + ')');
          const fake = {}; new Function('window', await res.text())(fake); // 파일은 window.IVS_ASSEMBLIES 에 넣기만 한다 — 가짜 window 에 받아 이 단계만 꺼낸다
          const nd = (fake.IVS_ASSEMBLIES || []).find((x) => x.id === def.id), ns = nd && nd.steps && nd.steps[mine - 1];
          if (!ns) throw new Error('새 데이터에서 ' + mine + '단계를 못 찾았어요');
          const old = def.steps[mine - 1]; Object.keys(old).forEach((k) => delete old[k]); Object.assign(old, ns);
          go(mine);
          notice(mine + '단계만 다시 불러왔어요. 다른 단계와 화면 위치는 그대로예요. (Shift 를 누르고 누르면 페이지 전체를 새로 불러와요)');
        } catch (e) { notice(mine + '단계를 다시 불러오지 못했어요: ' + e.message); }
      });
    }
    { const tb = document.createElement('button'); tb.type = 'button'; tb.id = 'asmThumbBtn'; tb.hidden = true; tb.textContent = '📷 썸네일 저장';
      tb.style.cssText = sb.style.cssText; tb.title = '지금 3D 화면을 이 단계 작업 창고의 썸네일로 저장해요(관리자만, 누를 때만 찍어요)';
      sb.parentNode.insertBefore(tb, sb);
      tb.addEventListener('click', async () => {
        const b2 = bridge(); if (!b2 || !b2.thumbStore || !b2.snapshot || !def || curSlot < 0) return;
        const img = b2.snapshot(300); if (!img) { b2.status('사진을 만들지 못했어요.', 'error'); return; }
        const mine = step, mySlot = curSlot;
        try { await b2.thumbStore.save(def.id, mine, mySlot, img); thumbsDB[mine + ':' + mySlot] = img; pushSlotThumbs(); b2.status(mine + '단계 · 창고 ' + mySlot + ' 썸네일을 저장했어요.', 'success'); notice('썸네일이 저장되었습니다. (' + mine + '단계 · 창고 ' + mySlot + ')'); }
        catch (e) { b2.status('썸네일 저장 실패: ' + e.message + ' (supabase/assembly_thumbs.sql 을 실행했는지 확인)', 'error'); notice('썸네일 저장에 실패했습니다: ' + e.message); }
      });
    }
    { // 위 줄 버튼 순서(사용자 지시 2026-10-05): 체크(상태) → 카메라 → 모습 기록 → 나머지
      const par = sb.parentNode, first = $('asmFreezeBtn');
      if (par && first) { par.insertBefore(sb, first); const cam = $('asmCamCopy'); if (cam) par.insertBefore(cam, first); }
    }
    // 🔒 전체 완료 · 🔓 전체 해제(관리자만, 사용자 지시 2026-12-07): 1번~완성을 한 번에. 실수 방지로 4초 안에 두 번 눌러야 한다. 잠금은 규칙 위반 번호를 번호 버튼과 똑같이 건너뛰고, 해제는 ✅ 완료만 푼다(🛠 수정중은 그대로).
    [['asmLockAllBtn', '🔒', '전체 완료', '잠금', 'done'], ['asmUnlockAllBtn', '🔓', '전체 해제', '해제', null]].forEach(([id, icon, label, verb, status]) => {
      const lb = document.createElement('button'); lb.type = 'button'; lb.id = id; lb.hidden = true; lb.textContent = icon + ' ' + label; lb.style.cssText = sb.style.cssText;
      lb.title = '이 조립도의 모든 번호(1~완성)의 완료를 한 번에 ' + verb + '해요(관리자만). 두 번 눌러야 실행돼요';
      sb.parentNode.insertBefore(lb, sb);
      let armed = 0;
      lb.addEventListener('click', async () => {
        const b2 = bridge(), d0 = def; if (!b2 || !b2.statusStore || !d0) return;
        if (!armed) { lb.textContent = icon + ' 한 번 더 누르면 ' + verb; armed = setTimeout(() => { armed = 0; lb.textContent = icon + ' ' + label; }, 4000); return; }
        clearTimeout(armed); armed = 0; lb.disabled = true;
        const end = last(), skip = [], back = step; let n = 0;
        if (status) stop();
        try {
          for (let i = 1; i <= end && def === d0; i++) {
            if (status && ((d0.violations && d0.violations[i]) || []).some((v) => !v.waived)) { skip.push(i); continue; }
            if (status && jointBlock(i)) { skip.push(i + '(관절 없음)'); continue; }
            if (!status && stepStatus[i] !== 'done') continue;
            lb.textContent = icon + ' ' + verb + ' 중 ' + i + '/' + end;
            await b2.statusStore.set(d0.id, i, status); if (def === d0) { if (status) stepStatus[i] = status; else delete stepStatus[i]; } n++;
            // 전체 완료도 번호별 완료처럼 위치를 저장한다(사용자 지시 2026-12-18): 저장해 둔 📷 가 없는 번호만 열어, 자동 중심 맞춤(1초)이 끝난 뒤 저장
            if (status && !savedCams[i] && def === d0) { go(i); await new Promise((r) => setTimeout(r, 1800)); if (step === i && def === d0) { if (b2.fitCenter) b2.fitCenter(true); await saveView(i); } }
          }
          notice(n + '개 번호를 ' + (status ? '완료로 잠갔어요.' : '완료 해제했어요.') + (skip.length ? ' 규칙 위반·관절 빠짐이 있어 안 잠근 번호: ' + skip.join(', ') : ''));
        } catch (e) { notice('전체 ' + verb + ' 중에 실패했어요(' + n + '개까지 저장): ' + e.message); }
        if (status && def === d0) go(back);
        lb.disabled = false; lb.textContent = icon + ' ' + label; paintStatus(); paintDone();
      });
    });
    // 지금 보이는 시점(중심·거리·각도)을 그 번호의 확정 위치로 저장 — 번호를 열면 바로 그 자리로(1초 뒤 자동 중심 맞춤으로 튀지 않게, 사용자 지시 2026-11-22). 번호별 완료와 전체 완료가 같이 쓴다.
    async function saveView(mine) {
      const b2 = bridge(); if (!(b2 && b2.camStore && b2.camState && window.__ivsIsAdmin && window.__ivsIsAdmin())) return;
      const c = b2.camState(), r3 = (v) => Math.round(v * 1000) / 1000, r1 = (v) => Math.round(v * 10) / 10;
      const cam = { theta: r3(c.theta), phi: r3(c.phi), radius: r1(c.radius), target: c.target.map(r1) };
      try { await b2.camStore.save(def.id, mine, cam); savedCams[mine] = cam; paintStatus(); if (baseCam && baseCam.step === mine) baseCam = { step: mine, th: cam.theta, ph: cam.phi, target: cam.target, radius: cam.radius, src: 'admin' }; }
      catch (e2) { b2.status(mine + '단계 확정 위치 저장 실패: ' + e2.message, 'error'); }
    }
    sb.addEventListener('click', async () => {
      const b2 = bridge(); if (!b2 || !b2.statusStore || !def) return;
      const cur = stepStatus[step], next = !cur ? 'edit' : cur === 'edit' ? 'done' : null, mine = step;
      { const vio = ((def.violations && def.violations[mine]) || []).filter((v) => !v.waived);
       if (next === 'done' && vio.length) { notice(mine + '단계에 규칙 위반이 ' + vio.length + '건 있어서 완료로 잠글 수 없어요. 화면의 빨간 표시를 먼저 고쳐 주세요.'); return; }
       if (next === 'done' && jointBlock(mine)) { notice(jointBlock(mine) + '. 완료로 잠그기 전에 🔩 관절에서 먼저 등록해 주세요.'); return; } }   // 규칙 위반이 있으면 완료(잠금)로 못 넘어간다(사용자 지시 2026-11-08)
      try { await b2.statusStore.set(def.id, mine, next); if (next) stepStatus[mine] = next; else delete stepStatus[mine]; paintStatus(); paintDone();
        if (next === 'done') await saveView(mine); }
      catch (e) { b2.status('상태 저장 실패: ' + e.message + ' (supabase/assembly_status.sql 을 실행했는지 확인)', 'error'); notice('상태 저장에 실패했습니다: ' + e.message); }
    });
  }
  function buildStepButtons() {
    [$('asmSteps'), $('asmStageSteps')].forEach((box) => {
      box.innerHTML = '';
      for (let i = 1; i <= last(); i++) {
        const b = document.createElement('button');
        b.type = 'button';
        b.dataset.step = String(i);
        const tag = i === last() ? '완성' : stepTag(i), wide = tag.length > 1;
        b.textContent = tag;
        b.title = i === last() ? '완성된 모습' : tag + (wide ? ': ' : '단계: ') + noteView(def.steps[i - 1].note);
        b.style.cssText = wide ? 'padding:5px 10px; font-size:13px;' : 'min-width:32px; padding:5px 0; font-size:13px;';
        box.appendChild(b);
      }
      if (DRIVE[def.id]) (DRIVE[def.id].tabs || DRIVE_TABS).forEach(([tab, label]) => { const how = document.createElement('button'); how.type = 'button'; how.textContent = label; how.style.cssText = 'grid-column:1/-1; flex-basis:100%; padding:7px 10px; font-size:13px;'; how.onclick = () => openDrive(tab); box.appendChild(how); });   // 내용이 있는 작품에만(사용자 2026-12-23)
    });
    paintStatus();
    paintPrepBadge();
  }
  // 번호판 위 "부품정리·창고정리" 표시(관리자 로그인일 때만, 2026-11-02 관리자 지시). 평소 미완, 1차(모든 번호 기록)가 끝나 build.py 가 def.prepDone 에 넣은 것만 1차 완료.
  let phraseOpen = false;
  function paintPrepBadge() {
    const sb = $('asmSteps'); if (!sb || !sb.parentNode) return;
    paintVideoBtn();
    let pb = $('asmPrepBadge');
    if (!pb) { pb = document.createElement('div'); pb.id = 'asmPrepBadge'; pb.style.cssText = 'display:flex;flex-wrap:wrap;gap:4px;margin:0 0 6px;font-size:12px;font-weight:700;'; sb.parentNode.insertBefore(pb, $('asmTheory') || sb); }
    pb.innerHTML = '';
    const pd = def && def.prepDone; pb.hidden = !(pd && isAdm());
    let pt = $('asmPhraseTable'); if (pt) pt.remove();
    if (pb.hidden) return;
    [['부품정리', !!pd.parts], ['창고정리', !!pd.slots]].forEach(([t, ok]) => {
      const c = document.createElement('span');
      c.textContent = (ok ? '✅ ' : '⬜ ') + t + (ok ? ' 1차 완료' : ' 미완');
      c.style.cssText = 'padding:2px 8px;border-radius:999px;border:1px solid ' + (ok ? '#86efac' : '#fca5a5') + ';background:' + (ok ? '#f0fdf4' : '#fef2f2') + ';color:' + (ok ? '#166534' : '#b91c1c') + ';';
      pb.appendChild(c);
    });
    const ph = Array.isArray(pd.phrases) ? pd.phrases : [];   // 문구정리: 진행기록.md "책 문구" 표 → build.py·prep_badge.py 가 prepDone.phrases 로 넣는다(표가 없으면 배지도 없다)
    if (!ph.length) return;
    const pc = document.createElement('button'); pc.type = 'button'; pc.id = 'asmPhraseBadge';
    pc.textContent = (phraseOpen ? '▼ ' : '▶ ') + '✅ 문구정리 ' + (ph.every((r) => r[4] === '2차') ? '2차' : '1차') + ' 완료';
    pc.style.cssText = 'padding:2px 8px;border-radius:999px;border:1px solid #86efac;background:#f0fdf4;color:#166534;font-size:12px;font-weight:700;cursor:pointer;';
    pc.onclick = () => { phraseOpen = !phraseOpen; paintPrepBadge(); };
    pb.appendChild(pc);
    if (!phraseOpen) return;
    pt = document.createElement('div'); pt.id = 'asmPhraseTable'; pt.style.cssText = 'margin:0 0 6px;max-height:260px;overflow:auto;border:1px solid #d1d5db;border-radius:8px;background:#fff;';
    const esc = (x) => String(x).replace(/&/g, '&amp;').replace(/</g, '&lt;'), td = 'padding:2px 5px;border-bottom:1px solid #e5e7eb;vertical-align:top;';
    pt.innerHTML = '<table style="border-collapse:collapse;font-size:11px;font-weight:400;width:100%"><tr style="background:#f3f4f6;position:sticky;top:0">' + ['번호', '원문', '위치', '뜻', '확인'].map((h) => '<th style="' + td + 'text-align:left">' + h + '</th>').join('') + '</tr>' + ph.map((r) => '<tr' + (String(r[0]) === String(step) ? ' style="background:#fdf2f8"' : '') + '>' + r.map((x) => '<td style="' + td + '">' + esc(x) + '</td>').join('') + '</tr>').join('') + '</table>';
    pb.parentNode.insertBefore(pt, $('asmTheory') || sb);
  }
  // 왼쪽 카드의 "조립 순서" 목록 — 조립 보기를 열기 전에도 항상 보이고, 누르면 그 단계로 간다.
  function buildOrderList() {
    const ol = $('asmOrderList');
    ol.innerHTML = '';
    if (!def) return;
    def.steps.forEach((s, i) => {
      const li = document.createElement('li');
      const b = document.createElement('button');
      b.type = 'button';
      b.dataset.step = String(i + 1);
      b.className = 'ghost';
      b.style.cssText = 'width:100%; text-align:left; padding:3px 8px; border-radius:8px; font-size:12.5px; font-weight:400; white-space:pre-line;';
      b.textContent = stepTag(i + 1) + '. ' + noteView(s.note);
      li.appendChild(b);
      ol.appendChild(li);
    });
    // "완성"에도 다른 번호처럼 교재 그림 🖼(표 ivs_assembly_refs step 99 — 완성 그림·작동방법)가 뜨게 칸 하나를 둔다
    const endLi = document.createElement('li'), endB = document.createElement('button');
    endB.type = 'button'; endB.dataset.step = String(last()); endB.className = 'ghost'; endB.textContent = '완성'; endLi.appendChild(endB); ol.appendChild(endLi);
  }
  // 교재 참고 그림(관리자 전용, 표 ivs_assembly_refs): "조립 순서" 제목 오른쪽 "🖼 완성 사진"(교재 맨 앞 완성품 사진 = 앞·뒤·정면 기준)과, 그림이 있는 단계마다 목록 오른쪽 "🖼".
  // 단계 그림은 교재 쪽에서 잘라 낸 것(필요하면 돌리거나 확대해 칸을 센 그림도)이다. 그림 자체는 단계를 눌러 열 때만 받는다.
  let refsMeta = {}, refsFor = null;
  function refModal(title, rows) {
    const old = $('asmRefModal'); if (old) old.remove();
    const ov = document.createElement('div'); ov.id = 'asmRefModal';
    ov.style.cssText = 'position:fixed;inset:0;z-index:100000;background:rgba(15,23,42,.62);display:flex;align-items:flex-start;justify-content:center;overflow:auto;padding:16px;';
    const box = document.createElement('div');
    box.style.cssText = 'background:var(--panel,#fff);color:var(--ink,#111);border-radius:14px;max-width:min(1100px,100%);width:100%;padding:14px 16px 18px;box-shadow:0 12px 40px rgba(0,0,0,.35);';
    const hd = document.createElement('div'); hd.style.cssText = 'display:flex;justify-content:space-between;align-items:center;gap:8px;margin:0 0 10px;';
    const h = document.createElement('b'); h.textContent = title; h.style.fontSize = '15px';
    const x = document.createElement('button'); x.type = 'button'; x.textContent = '✕ 닫기'; x.className = 'ghost'; x.style.cssText = 'padding:4px 10px;font-size:12.5px;';
    hd.appendChild(h); hd.appendChild(x); box.appendChild(hd);
    if (!rows.length) { const p = document.createElement('p'); p.textContent = '등록된 그림이 없어요.'; box.appendChild(p); }
    rows.forEach((r) => {
      const fig = document.createElement('figure'); fig.style.cssText = 'margin:0 0 14px;';
      if (r.label) { const lb = document.createElement('div'); lb.textContent = r.label; lb.style.cssText = 'font-weight:700;font-size:13px;margin:0 0 4px;'; fig.appendChild(lb); }
      const im = document.createElement('img'); im.src = r.img; im.alt = r.label || '교재 그림'; im.style.cssText = 'display:block;max-width:100%;height:auto;border:1px solid var(--panel-border,#d6dce8);border-radius:8px;background:#fff;'; fig.appendChild(im);
      if (r.note) { const cp = document.createElement('figcaption'); cp.textContent = r.note; cp.style.cssText = 'font-size:12.5px;line-height:1.4;margin:6px 0 0;color:var(--ink-soft,#445);white-space:pre-line;'; fig.appendChild(cp); }
      box.appendChild(fig);
    });
    ov.appendChild(box); document.body.appendChild(ov);
    // 제목 줄을 잡고 끌면 창이 움직인다(3D 화면과 나란히 비교할 때) — 닫기 버튼은 끌기에서 뺀다
    hd.style.cursor = 'move'; hd.style.touchAction = 'none'; hd.style.userSelect = 'none'; box.style.position = 'relative';
    let dragX = 0, dragY = 0, drag = null, moved = false;
    hd.addEventListener('pointerdown', (e) => {
      if (e.target === x || e.button > 0) return;
      drag = { sx: e.clientX, sy: e.clientY, ox: dragX, oy: dragY }; moved = false; hd.setPointerCapture(e.pointerId); e.preventDefault();
    });
    hd.addEventListener('pointermove', (e) => {
      if (!drag) return;
      const dx = e.clientX - drag.sx, dy = e.clientY - drag.sy; if (Math.abs(dx) + Math.abs(dy) > 3) moved = true;
      dragX = drag.ox + dx; dragY = drag.oy + dy; box.style.transform = 'translate(' + dragX + 'px,' + dragY + 'px)';
    });
    const endDrag = (e) => { if (!drag) return; drag = null; try { hd.releasePointerCapture(e.pointerId); } catch (_) { /* 이미 놓음 */ } setTimeout(() => { moved = false; }, 0); };
    hd.addEventListener('pointerup', endDrag); hd.addEventListener('pointercancel', endDrag);
    const closeIt = () => { ov.remove(); document.removeEventListener('keydown', onKey); };
    const onKey = (e) => { if (e.key === 'Escape') closeIt(); };
    document.addEventListener('keydown', onKey);
    x.addEventListener('click', closeIt); ov.addEventListener('click', (e) => { if (e.target === ov && !moved) closeIt(); });
  }
  async function showRefs(steps, title, only) {
    const b = bridge(); if (!b || !b.refStore || !def) return;
    const KIND = { '①': '① 교재 원본', '②': '② 1차 격자(원본 위, 원근 그대로)', '③': '③ 책 그림 작업 1', '④': '④ 책 그림 작업 2' };
    const draw = (rows) => {
      if (only) rows = rows.filter(only);
      rows.sort((a, c) => (a.step - c.step) || ((a.idx === 0 ? 0 : 1) - (c.idx === 0 ? 0 : 1)) || (String(a.note) < String(c.note) ? -1 : String(a.note) > String(c.note) ? 1 : 0)); // 책 원본(idx 0)이 맨 위, 그다음 설명 앞 ①②③④ 순서(사용자 2026-11-02)
      refModal(title, rows.map((r) => ({ img: r.img, note: String(r.note || '').replace(/^[①②③④]\s*/, ''), label: r.step === 0 ? '교재 맨 앞 완성품 사진' : r.step === 99 ? (r.idx ? '교재 작동방법' : '교재 마지막 쪽 "완성" 그림') : (r.idx === 0 ? '① 교재 원본' : KIND[String(r.note || '').charAt(0)] || (r.idx ? '그림 ' + (r.idx + 1) : '교재 그림')) })));
    };
    // 저장본이 있으면 서버를 기다리지 않고 바로 보여 주고, 버전 확인은 뒤에서 해 바뀐 것이 있을 때만 다시 그린다(사용자 2026-11-02 "수정한 것만 다시 불러오면 되는 거잖아")
    let shown = null;
    try { if (b.refStore.cached) shown = await b.refStore.cached(def.id, steps); } catch (_) { shown = null; }
    if (shown && shown.length) draw(shown.slice()); else refModal(title, [{ img: 'data:image/gif;base64,R0lGODlhAQABAAAAACw=', label: '불러오는 중…' }]);
    try {
      const rows = await b.refStore.get(def.id, steps);
      const same = shown && shown.length === rows.length && rows.every((r, i) => r.step === shown[i].step && r.idx === shown[i].idx && r.note === shown[i].note && r.img === shown[i].img);
      if (!same && $('asmRefModal')) draw(rows);   // 저장본과 다를 때만(그 사이 창을 닫았으면 그리지 않는다)
    } catch (e) { if (shown && shown.length) return; refModal(title, []); const p = document.querySelector('#asmRefModal p'); if (p) p.textContent = '불러오지 못했어요: ' + e.message; }
  }
  function paintRefButtons() { // 관리자일 때만, 그림이 등록된 곳에만 버튼을 단다
    paintPrepBadge(); // 로그인 정보가 늦게 와도 표시가 따라오게
    const head = $('asmOrderHead'), ol = $('asmOrderList');
    if (head) { const old = head.querySelector('.asm-ref-head'); if (old) old.remove(); head.style.cssText = 'margin:0 0 4px;display:flex;align-items:center;justify-content:space-between;gap:6px;'; }
    if (ol) ol.querySelectorAll('.asm-ref-btn').forEach((e) => e.remove());
    if (!def || !isAdm() || refsFor !== def.id) return;
    const mk = (txt, title, fn, cls) => { const bt = document.createElement('button'); bt.type = 'button'; bt.className = 'ghost ' + cls; bt.textContent = txt; bt.title = title; bt.style.cssText = 'flex:none;padding:2px 8px;font-size:12px;font-weight:600;border-radius:999px;'; bt.addEventListener('click', (e) => { e.stopPropagation(); fn(); }); return bt; };
    if (head && (refsMeta[0] || refsMeta[99])) head.appendChild(mk('🖼 완성 사진', '교재 맨 앞 완성품 사진과 마지막 "완성" 그림 보기(관리자 전용) — 앞·뒤·정면은 여기서 확인', () => showRefs([0, 99], '교재 완성품 사진'), 'asm-ref-head'));
    if (ol) ol.querySelectorAll('li').forEach((li, i) => {
      const n = i + 1 === last() ? 99 : i + 1; if (!refsMeta[n]) return;
      li.style.cssText = 'display:flex;align-items:flex-start;gap:4px;'; const bb = li.querySelector('button'); if (bb) bb.style.flex = '1 1 auto';
      li.appendChild(mk('🖼' + (n !== 99 && refsMeta[n].length > 1 ? refsMeta[n].length : ''), (n === 99 ? '완성' : n + '단계') + ' 교재 그림 보기(관리자 전용)', () => showRefs([n], n === 99 ? '작동방법' : n + '단계 교재 그림', n === 99 ? (r) => r.idx > 0 : null), 'asm-ref-btn'));
    });
  }
  function loadRefs() { // 조립도가 정해지면 어느 단계에 그림이 있는지만 받아 온다(그림은 누를 때 받는다)
    const b = bridge(); refsMeta = {}; refsFor = null;
    if (!def || !isAdm() || !b || !b.refStore) { paintRefButtons(); return; }
    const mine = def.id;
    b.refStore.meta(mine).then((m) => { if (!def || def.id !== mine) return; refsMeta = m || {}; refsFor = mine; paintRefButtons(); });
  }
  function markStepButtons() {
    const myStep = step;
    document.querySelectorAll('#asmOrderList button').forEach((b) => {
      const cur = Number(b.dataset.step) === step;
      b.style.fontWeight = cur ? '800' : '400';
      b.style.background = cur ? 'var(--blueprint, #2b6be0)' : '';
      b.style.color = cur ? '#fff' : '';
      b.setAttribute('aria-current', cur ? 'step' : 'false');
    });
    document.querySelectorAll('#asmSteps button, #asmStageSteps button').forEach((b) => {
      const n = Number(b.dataset.step);
      const cur = n === step;
      b.className = cur ? 'primary' : 'ghost';
      b.style.opacity = n < step ? '0.75' : '1'; // 이미 지나온 단계는 살짝 연하게
      b.setAttribute('aria-current', cur ? 'step' : 'false');
    });
    // 왼쪽 "조립 순서" 목록: 지금 단계의 설명이 목록 맨 위에 오게 맞춘다(관리자 지시 2026-10-05)
    { const ol = $('asmOrderList'), cb = ol && ol.querySelector('button[aria-current="step"]');
      if (cb) ol.scrollTop += cb.getBoundingClientRect().top - ol.getBoundingClientRect().top; }
    // 오른쪽 작업 화면은 단계가 바뀔 때마다 맨 위로 되돌려, 3D 화면과 버튼 줄이 항상 같은 자리에 오게 한다(스크롤이 남아 밀려 보이던 문제)
    { const stg = document.querySelector('.stage'); if (stg) { stg.scrollTop = 0; [120, 500, 1200].forEach((ms) => setTimeout(() => { if (step === myStep) stg.scrollTop = 0; }, ms)); } }   // 화면이 늦게 자리 잡는 동안(모델·창고 카드) 밀려 올라가도 다시 맨 위로
    // 화면 위 단계 줄: 지금 단계가 가운데 오게 옆으로 밀어 준다
    const box = $('asmStageSteps'), curBtn = box.querySelector('button[aria-current="step"]');
    if (curBtn) box.scrollLeft = curBtn.offsetLeft - box.clientWidth / 2 + curBtn.offsetWidth / 2;
  }

  // 새로고침(F5)해도 보던 차시·번호로 돌아오도록 위치를 기억한다(사용자 지시 2026-10-14: "큐보2권 3차시 15번에서 새로고침하면 다시 그곳으로"). 번호를 안 눌렀거나 닫았으면 고른 차시만(step 0, 2026-12-05).
  function saveLast() {
    try { localStorage.setItem('ivs-asm-last', JSON.stringify({ sel: [...document.querySelectorAll('select')].slice(0, 3).map((x) => x.value), step: viewing ? step : 0 })); } catch (e) { /* 저장 못 해도 보기는 된다 */ }
  }
  // 단계 설명을 그리되 "⚠ 확인 필요" 줄은 주황 글씨로(2026-10-16 사용자 지시)
  function paintNote(el, text) {
    el.textContent = '';
    String(text).split(String.fromCharCode(10)).forEach((ln, i) => {
      if (i) el.appendChild(document.createTextNode(String.fromCharCode(10)));
      if (ln.indexOf('⚠ 확인 필요') === 0) { const sp = document.createElement('span'); sp.style.cssText = 'color:#ea580c;font-weight:700;'; sp.textContent = ln; el.appendChild(sp); }
      else el.appendChild(document.createTextNode(ln));
    });
  }
  // 재생은 부품을 한 개씩 순서대로 결합한다(사용자 지시 2026-12-06): joinOrder 가 같아도 목록 순서대로 소수 번호를 붙인다.
  // 한 덩어리로 합쳐지는 묶음(together)은 같이, 안내 없이 앞 부품에 실려 오는 부품(rides = noGuide, 같은 방향)은 앞 부품과 같이 움직인다.
  function playOrders(list) {
    const base = list.map((d) => (d.pre && d.pre.then) || d.order || 1), out = base.slice(), seen = new Map(), count = {};
    let prev = -1;
    list.map((d, i) => i).filter((i) => list[i].final).sort((a, c) => (base[a] - base[c]) || (a - c)).forEach((i) => {
      const d = list[i], o = base[i], key = d.together && (o + '|' + d.together);
      if (key && seen.has(key)) out[i] = seen.get(key);
      else if (d.rides && prev >= 0 && base[prev] === o && list[prev].playDir === d.playDir) out[i] = out[prev];
      else { count[o] = (count[o] || 0) + 1; out[i] = o + (count[o] - 1) / 1000; }
      if (key) seen.set(key, out[i]);
      prev = i;
    });
    return out;
  }
  // ───── 조종방법(사용자 2026-12-23): 번호 목록의 "완성" 다음 버튼. 완성 모습을 보이고 오른쪽에 모드 설정·리모컨 동작을 적는다. 내용(DRIVE)이 있는 조립도에만 버튼이 있다.
  const DRIVE = {
    'sky-1-sky05': { mode: '리모컨 모드', led: '빨간 불이 왼쪽 <b>가운데</b> 칸', wire: '왼쪽 모터선 → <b>L-M</b>, 오른쪽 모터선 → <b>R-M</b>',
      // [화살표, 동작, 누르는 버튼] — L/R = 왼쪽·오른쪽, u/d = ▲·▼ (교재 52쪽 "동작 알아보기")
      moves: [['⬆', '앞으로', 'Lu Ru'], ['⬇', '뒤로', 'Ld Rd'], ['↰', '왼쪽으로 돌기', 'Lu'], ['↱', '오른쪽으로 돌기', 'Ru'], ['↺', '제자리에서 왼쪽 돌기', 'Lu Rd'], ['↻', '제자리에서 오른쪽 돌기', 'Ld Ru']] },
  };
  const driveRemote = (on) => '<svg viewBox="0 0 96 60" width="96" height="60"><rect width="96" height="60" rx="11" fill="#1E5FBF"/>'
    + [['Lu', 16, 20, '#FFD400', '▲'], ['Ld', 16, 42, '#6FD0F5', '▼'], ['Ru', 80, 20, '#FFD400', '▲'], ['Rd', 80, 42, '#6FD0F5', '▼']].map(([k, x, y, c, s]) =>
      `<circle cx="${x}" cy="${y}" r="9" fill="${c}"/><text x="${x}" y="${y + 4}" font-size="11" text-anchor="middle">${s}</text>` + (on.includes(k) ? `<circle cx="${x}" cy="${y}" r="11.5" fill="none" stroke="#FF2020" stroke-width="3.5"/>` : '')).join('')
    + [36, 48, 60].map((x) => `<circle cx="${x}" cy="24" r="4" fill="#4CC95A"/><circle cx="${x}" cy="38" r="4" fill="#4CC95A"/>`).join('') + '</svg>';
  const driveBoard = () => '<svg viewBox="0 0 130 112" width="130" height="112"><rect x="10" y="2" width="110" height="88" rx="8" fill="#4B4F58"/>'
    + '<circle cx="42" cy="22" r="11" fill="#F28C28"/><circle cx="88" cy="22" r="11" fill="#F28C28"/>'
    + [44, 55, 66].map((y, i) => `<circle cx="52" cy="${y}" r="4" fill="${i === 1 ? '#FF2020' : '#fff'}"/><circle cx="78" cy="${y}" r="4" fill="#fff"/>`).join('')
    + [18, 90].map((x) => `<rect x="${x}" y="70" width="22" height="16" fill="#222" stroke="#FF2020" stroke-width="3"/>`).join('')
    + '<text x="29" y="106" font-size="14" font-weight="700" text-anchor="middle">L-M</text><text x="101" y="106" font-size="14" font-weight="700" text-anchor="middle">R-M</text></svg>';
  // 리모컨 연결에 누르는 버튼만 그린 리모컨(ID·↻·6번). 순서는 로봇이론 '번호 설정'·'메인보드에 ID 저장' 장과 같다.
  const pairRemote = (on) => '<svg viewBox="0 0 96 60" width="84" height="52"><rect width="96" height="60" rx="11" fill="#1E5FBF"/>'
    + [['id', 14, 13, 'ID'], ['c', 82, 13, '↻'], ['6', 66, 46, '6']].map(([k, x, y, s]) => `<circle cx="${x}" cy="${y}" r="9" fill="${on === k ? '#FFD400' : '#E5E7EB'}"/><text x="${x}" y="${y + 4}" font-size="10" font-weight="700" text-anchor="middle">${s}</text>`).join('')
    + [[30, 30], [48, 30], [66, 30], [30, 46], [48, 46]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="5" fill="#4CC95A"/>`).join('') + '</svg>';
  const pairSteps = (rows) => rows.map(([n, text, pic]) => `<div style="display:flex;align-items:center;gap:8px;padding:5px 0;border-top:1px solid #eee;"><b style="color:#FF6B3D;">${n}</b><span style="flex:1;">${text}</span>${pic || ''}</div>`).join('');
  function closeDrive() { const o = $('asmDrive'); if (o) o.remove(); }
  const DRIVE_TABS = [['mode', '🚦 모드 설정방법'], ['pair', '📡 리모컨 연결방법'], ['move', '🎮 조종방법'], ['fix', '🛠 동작을 안해요'], ['wrong', '🔄 바른 동작을 안해요']];   // 순서 고정: 모드 설정 → 리모컨 설정 → 리모컨 연결 → 조종(사용자 2026-12-27). 한 창에 다 넣으면 복잡해서 버튼을 나눔. fix = 아예 안 움직임, wrong = 이상하게 움직임
  // ───── 큐보 조종 안내: 교재 '작동방법' 쪽 그대로(작품마다 모드·버튼이 다르다). 채널 설정 = 1권 53쪽, 리모컨 번호 = 숫자 → OK.
  const cRemote = (on) => '<svg viewBox="0 0 104 58" width="104" height="58"><rect width="104" height="58" rx="10" fill="#2B2F36"/>'
    + [['U', 26, 13, '▲', '#2196D6'], ['D', 26, 45, '▼', '#2196D6'], ['L', 10, 29, '◀', '#2196D6'], ['Rt', 42, 29, '▶', '#2196D6'], ['F1', 78, 11, 'F1', '#F2A52A'], ['F3', 78, 47, 'F3', '#F2A52A'], ['F4', 62, 29, 'F4', '#F2A52A'], ['F2', 94, 29, 'F2', '#F2A52A'], ['R', 78, 29, 'R', '#F2A52A']]
      .map(([k, x, y, s, c]) => `<circle cx="${x}" cy="${y}" r="8" fill="${c}"/><text x="${x}" y="${y + 3}" font-size="8" font-weight="700" text-anchor="middle">${s}</text>` + ([].concat(on).includes(k) ? `<circle cx="${x}" cy="${y}" r="9.5" fill="none" stroke="#FF2020" stroke-width="3"/>` : '')).join('') + '</svg>';
  const cBoard = (leds) => '<svg viewBox="0 0 150 92" width="150" height="92"><rect x="4" y="2" width="142" height="86" rx="9" fill="#2B2F36"/>'
    + [1, 2, 3, 4].map((n) => `<rect x="${14 + (n - 1) * 33}" y="18" width="22" height="11" rx="2" fill="${leds.includes(n) ? '#1EA7FF' : '#9CA3AF'}"/><text x="${25 + (n - 1) * 33}" y="13" font-size="9" text-anchor="middle" style="fill:#fff">${n}</text>`).join('')
    + [['POWER', 30, 12], ['MODE', 84, 8], ['START', 122, 8]].map(([s, x, r]) => `<circle cx="${x}" cy="57" r="${r}" fill="#F2C230"/><text x="${x}" y="80" font-size="9" text-anchor="middle" style="fill:#fff">${s}</text>`).join('') + '</svg>';
  // 메타 메인보드(교재 1단계 5쪽): 모드칸 4 + RESET·POWER·MODE·START
  const mtBoard = (leds) => '<svg viewBox="0 0 150 92" width="150" height="92"><rect x="4" y="2" width="142" height="86" rx="9" fill="#2B2F36"/>'
    + [1, 2, 3, 4].map((n) => `<rect x="${14 + (n - 1) * 33}" y="18" width="22" height="11" rx="2" fill="${leds.includes(n) ? '#1EA7FF' : '#9CA3AF'}"/><text x="${25 + (n - 1) * 33}" y="13" font-size="9" text-anchor="middle" style="fill:#fff">${n}</text>`).join('')
    + [['RESET', 24, 8], ['POWER', 62, 12], ['MODE', 100, 8], ['START', 128, 8]].map(([s, x, r]) => `<circle cx="${x}" cy="57" r="${r}" fill="#F2C230"/><text x="${x}" y="80" font-size="8" text-anchor="middle" style="fill:#fff">${s}</text>`).join('') + '</svg>';
  // 메타 메인보드2(4권 4쪽): 모드는 숫자 표시 1칸 + RESET·POWER·MODE·START
  const mt2Board = (leds) => mtBoard([]).replace(/<rect x="\d+" y="18"[^>]*\/><text[^>]*>\d<\/text>/g, '').replace('</svg>', `<rect x="62" y="8" width="26" height="30" rx="3" fill="#111"/><text x="75" y="31" font-size="22" font-weight="700" text-anchor="middle" style="fill:#FF3B30">${leds[0]}</text></svg>`);
  const cMove = (rows) => rows.map(([n, k]) => `<div style="display:flex;align-items:center;gap:8px;padding:5px 0;border-top:1px solid #eee;"><span style="flex:1;font-weight:700;">${n}</span>${cRemote(k)}</div>`).join('');
  const cHead = (s) => `<div style="margin-top:8px;font-weight:700;">${s}</div>`;
  const cChecks = (rows) => '<div style="font-size:12px;color:#555;margin-top:6px;">위에서부터 하나씩 확인해요.</div>'
    + rows.map(([q, a]) => `<label style="display:flex;gap:8px;padding:6px 0;border-top:1px solid #eee;align-items:flex-start;"><input type="checkbox" style="width:18px;height:18px;flex:none;margin:1px 0 0;"><span><b>${q}</b><br><span style="font-size:13px;color:#444;">${a}</span></span></label>`).join('')
    + '<div style="margin-top:6px;">그래도 안 되면 <b>선생님</b>께 말해요.</div>';
  // 바른 동작을 안해요(조종 버튼과 다르게 움직일 때): 확인 순서는 사용자가 정한 4가지(2026-12-23), 서보모터는 있는 작품만
  const cWrong = (mode, motor, servo) => '<div style="margin-top:8px;font-weight:700;">조종 버튼과 다르게 움직일 때</div>' + cChecks([
    ['모드 설정을 확인해 봐요', mode],
    ...(motor ? [['모터 케이블을 확인해요', motor]] : []),
    ...(servo ? [['서보모터 케이블을 확인해요', servo]] : []),
    ['조립을 확인해요', '책의 조립 순서, <b>모터 방향</b>과 비교해요.'],
  ]);
  const cNew = '용량을 재 보는 것도 좋지만,<br><b>새 건전지로 바꿔 보는 게 가장 정확해요.</b><br>';
  // 메타와 같은 방식(R 누른 채 전원 켜기), 메인보드 그림만 큐보(사용자 2026-12-23). 창을 열 때 부르므로 아래의 mtRemote 를 쓸 수 있다.
  const cPair = () => [['', '<b>R을 누른 채</b> <b>POWER</b> 켜기' + mtRow(mtRemote('r') + '<b style="font-size:22px;">+</b>'
    + cBoard([]).replace('width="150" height="92"', 'width="108" height="66"').replace('</svg>', '<circle cx="30" cy="57" r="17" fill="none" stroke="#FF2020" stroke-width="4"/></svg>'))]];
  const CSTD = [['전진', 'U'], ['후진', 'D'], ['좌회전', 'L'], ['우회전', 'Rt'], ['좌회전 미세조종', 'F4'], ['우회전 미세조종', 'F2']];
  const CBOTH = [['전진 + F4<br><small>함께 눌러요</small>', ['U', 'F4']], ['전진 + F2<br><small>함께 눌러요</small>', ['U', 'F2']]];   // 서보 작품: 두 버튼 동시 누름(사용자 2026-12-23)
  // o: { servo 서보모터 출력 번호, motor 연결 글, leds 모드 불, mode 모드 이름, remote 리모컨 사용, moves [[동작, 버튼]], text 움직이는 방법 글, warn, extra }
  function cubo(o) {
    const warn = o.warn ? `<div style="margin-top:6px;color:#C0261C;font-weight:700;">⚠ ${o.warn}</div>` : '';
    const modeSay = o.seg ? `숫자 표시를 <b>${o.leds[0]}번</b>에 맞추고 <b>START</b>를 눌러요.` : `<b>${o.leds.join('번 + ')}번</b> 불을 켜고 <b>START</b>를 눌러요.`;
    const servo = o.servo ? `서보모터 → <b>OUT ${o.servo}</b>` : '', wires = [o.motor, servo].filter(Boolean).join('<br>');
    // o.special: 작품만의 준비·사용 방법 [버튼 이름, [[순번, 글]…]] — 기본 버튼 뒤에 따로 둔다(CLAUDE.md '조종 안내 버튼')
    return { noRemote: !o.remote, tabs: [...DRIVE_TABS, ...(o.special ? [['special', o.special[0]]] : [])], page: {
      special: () => cHead(o.special[0]) + pairSteps(o.special[1]) + warn,
      move:() => (o.text ? `<div style="margin-top:8px;">${o.text}</div>` : '') + (o.moves ? '<div style="font-size:12px;color:#555;margin:6px 0;">빨간 동그라미 버튼을 눌러요.</div>' + cMove(o.moves) : '') + warn,
      pair: () => !o.remote ? '<div style="margin-top:8px;font-weight:700;">이 작품은 <b>리모컨을 사용하지 않아요.</b></div>' : cHead('메인보드와 연결하기') + pairSteps(o.pair || cPair()) + '<div style="margin-top:6px;font-size:13px;">친구들과 <b>한 명씩 차례로</b> 해요.</div>',
      mode: () => cHead(o.mode) + (o.board || cBoard)(o.leds) + pairSteps([...(wires ? [['선', wires]] : []),['1', '<b>POWER</b>를 눌러 전원을 켜요.'], ['2', o.seg ? `<b>MODE</b>를 눌러 <b>${o.leds[0]}번</b> 모드를 골라요.` : `<b>MODE</b>를 눌러 <b>${o.leds.join('번 + ')}번</b> 불을 켜요.`], ['3', '<b>START</b>를 눌러요.'], ...(o.extra ? [['4', o.extra]] : [])]) + warn,
      fix: () => cChecks([
        ['전원을 켰나요?', '<b>POWER</b>를 눌러 불이 들어오는지 봐요.'],
        ['메인보드 건전지 용량은?', cNew + (o.batt || '4개예요(두 칸에 2개씩, 한 칸의 두 개는 + 방향이 반대).') + '<br><b>로봇이 느려지거나 불빛이 흐리면</b> 닳은 거예요.'],
        ['선을 뺐다가 다시 꽂아 봐요', '<b>뺐다가 다시 꽂는 게 가장 정확해요.</b>' + (wires ? '<br>' + wires : '')],
        ['모드를 골랐나요?', modeSay],
        ...(o.remote ? [['리모컨 건전지 용량은?', cNew + '2개를 함께 바꿔요.'], ['리모컨을 새로 연결해 봐요', '<b>새로 연결하는 게 가장 정확해요.</b><br><b>리모컨 연결방법</b>대로 해요.']] : []),
      ]),
      wrong: () => cWrong(modeSay, o.motor, servo),
    } };
  }
  function cuboAll() {
    const LR = '왼쪽 DC모터 → <b>L MOTOR</b>, 오른쪽 DC모터 → <b>R MOTOR</b>', L = 'DC모터 → 왼쪽 <b>L MOTOR</b>', R = 'DC모터 → 오른쪽 <b>R MOTOR</b>';
    const NOSHOOT = '사람이나 동물을 향해 절대 발사하지 않아요.', TURN = '전진하면서 <b>F2</b>나 <b>F4</b>를 함께 눌러 방향을 바꿔 봐요.';
    const drive = (mode, leds, o) => cubo(Object.assign({ mode: mode + '번 모드', leds, remote: true, moves: CSTD, motor: LR }, o));
    const own = (mode, leds, o) => cubo(Object.assign({ mode: mode + '번 모드', leds, remote: false, motor: LR }, o));
    const SIDE = 'DC모터 선은 메인보드 <b>양옆</b>(L·R MOTOR)에, 책과 같게 꽂아요.';
    const WAY = CSTD.slice(0, 4),fine = (extra) => [...WAY, ...extra, ['미세조종(왼쪽)', 'F4'], ['미세조종(오른쪽)', 'F2']];
    return {
      'cubo-1-windmill': own(1, [1], { motor: R, text: '1번 모드에서 <b>START</b>를 누르면 풍차가 돌아가요.', warn: '돌아가는 풍차를 손으로 잡지 않아요.' }),
      'cubo-1-spinner': own(1, [1], { motor: L, text: '<b>START</b>를 눌러 팽이가 돌면 <b>손잡이</b>를 잡아당겨요. 끝나면 전원을 꺼요.' }),
      'cubo-1-trike': drive(2, [2]),
      'cubo-1-soccer': drive(3, [3]),
      'cubo-1-autogun': drive(2, [2], { motor: L, moves: null, text: '리모컨으로 타깃을 향해 <b>고무밴드</b>를 발사해요.', warn: NOSHOOT }),
      'cubo-1-airplane': drive(3, [3]),
      'cubo-1-rollingbot': drive(4, [4], { text: '작은 바퀴를 손으로 장전한 다음 조종해요.', moves: [['장전', 'U'], ['발사', 'D'], ...CSTD.slice(2)] }),
      'cubo-1-battlerobot': drive(3, [3]),
      'cubo-1-kidknight': drive(3, [3], { moves: [...WAY, ['브레이크 댄스', 'F4'], ['브레이크 댄스', 'F2']] }),
      'cubo-1-formula1': drive(2, [2]),
      'cubo-1-dog': drive(3, [3]),
      'cubo-2-speedbike': drive(3, [3]),
      'cubo-2-catapult': drive(4, [4], { motor: R, moves: [['발사', 'D']], warn: NOSHOOT }),
      'cubo-2-dropchecker': drive(5, [1, 4], { text: '<b>5번 모드</b>: 센서를 보고 스스로 움직여요(밝은 색 책상에서).<br>리모컨으로 조종하려면 <b>3번 모드</b>로 바꿔요.' }),
      'cubo-2-mantis': drive(2, [2]),
      'cubo-2-avoider': own(6, [1, 2], { text: '적외선 센서로 <b>장애물을 피해</b> 스스로 움직여요. 검정색 물건은 알아채지 못해요.' }),
      'cubo-2-battlerobot': drive(3, [3]),
      'cubo-2-autotarget': own(7, [2, 3], { motor: R, text: '타깃을 향해 고무줄 총을 쏴요. 맞히면 <b>LED가 켜지고</b> 타깃이 넘어졌다 일어나요. LED가 꺼지면 다시 쏴요.', warn: NOSHOOT }),
      'cubo-2-viking': drive(2, [2], { moves: [['바이킹 앞으로', 'U'], ['바이킹 뒤로', 'D']] }),
      'cubo-2-trailer': drive(2, [2], { moves: [...CSTD, ['LED 켜기', 'F1'], ['LED 끄기', 'F3']] }),
      'cubo-2-bowling': drive(4, [4], { moves: [['볼링공 1 발사', 'Rt'], ['볼링공 2 발사', 'F1']] }),
      'cubo-3-battlebike': drive(9, [1, 3], { servo: 3, motor: '블레이드 모터 → <b>L MOTOR</b>, 구동 모터 → <b>R MOTOR</b>', moves: [...WAY, ['블레이드 회전', 'F1'], ['블레이드 정지', 'F3']] }),
      'cubo-3-steercar': drive(10, [2, 4], { servo: 3, motor: SIDE, text: TURN, moves: [...WAY, ...CBOTH, ['LED 켜기', 'F1'], ['LED 끄기', 'F3']] }),
      'cubo-3-hammerbattle': drive(3, [3], { servo: 4, motor: SIDE, moves: fine([['해머 공격', 'R']]) }),
      'cubo-3-armoredcar': drive(2, [2], { servo: 3, motor: SIDE, moves: fine([['발사 1', 'F1'], ['발사 2', 'F3']]) }),
      'cubo-3-minidump': drive(11, [1, 2, 3], { servo: 3, motor: SIDE, moves: fine([['적재함 올리기', 'F1'], ['적재함 내리기', 'F3']]) }),
      'cubo-3-crossbowbot': drive(12, [2, 3, 4], { servo: 3, motor: SIDE, extra: '<b>터치센서</b>를 누른 다음 발사체를 장전해요.', moves: fine([['발사', 'R']]), warn: NOSHOOT }),
      'cubo-3-bighand': own(13, [1, 2, 4], { servo: 3, motor: '', text: '<b>터치센서</b>를 눌러 빅핸드를 움직여요. 종이컵 쌓기를 해 봐요.' }),
      'cubo-3-gripper': drive(3, [3], { servo: 3, motor: SIDE, moves: fine([['집게 조종', 'F1'], ['집게 조종', 'F3']]) }),
      'cubo-3-autocatapult': drive(12, [2, 3, 4], { servo: 3, motor: SIDE, extra: '<b>터치센서</b>가 눌리면 투석기가 장전돼요.', moves: fine([['발사', 'R']]), warn: NOSHOOT }),
      'cubo-4-fourwheel': drive(3, [3], { moves: [...CSTD, ['LED 켜기', 'F1'], ['LED 끄기', 'F3']] }),
      'cubo-4-bladebattle': drive(1, [1], { servo: 3, motor: '회전 모터(블레이드) → 왼쪽 <b>L MOTOR</b>, 구동 모터 → 오른쪽 <b>R MOTOR</b>', text: '친구들과 배틀 게임을 해 봐요. 버튼에서 손을 떼면 멈춰요.', moves: [...WAY, ['블레이드 회전', 'F1']] }),
      // 교재 4권 68·80·89~90·101·114쪽 '작동방법'
      'cubo-4-bulldozer': drive(6, [1, 2], { servo: 3, motor: SIDE, moves: fine([['도저 올리기', 'F1'], ['도저 내리기', 'F3']]) }),
      'cubo-4-vulcan': own(7, [2, 3], { servo: 3, motor: SIDE, text: '<b>터치센서</b>를 누르면 발사체가 발사돼요.', extra: '터치센서 → <b>INPUT A</b>', warn: NOSHOOT,
        // 교재 4권 79쪽 51~53번
        special: ['🧺 발사체 장전방법', [['1', '<b>발사체</b>를 만들어요(빨간 프레임 2장씩 4개).'], ['2', '장전손잡이의 긴 축 2개에 발사체를 <b>위에서</b> 끼워요.'], ['3', '손잡이를 <b>뒤집어</b> 바퀴 뒤 상자에 <b>위에서</b> 넣어요.'], ['4', '<b>장전손잡이를 분리</b>해요.']]] }),
      'cubo-4-apc': drive(8, [3, 4], { servo: 3, motor: SIDE, text: '<b>고무밴드 장전</b>: <b>R</b>을 한 번 눌러 서보모터를 장전 위치로 돌린 다음, 차례대로 고무밴드를 걸어요(3발).', moves: fine([['발사', 'R']]), warn: NOSHOOT }),
      'cubo-4-racingcar': drive(9, [1, 3], { servo: 3, motor: SIDE, moves: [...WAY, ...CBOTH] }),
      'cubo-4-cannon': own(10, [2, 4], { servo: 3, motor: SIDE, text: '캐논에 <b>탁구공</b>을 넣어요.<br><b>손잡이</b>를 아래로 내리면 <b>적외선 센서</b>가 알아채 탁구공이 발사돼요.', extra: '적외선 센서 → <b>INPUT A</b>', warn: NOSHOOT }),
    };
  }
  Object.assign(DRIVE, cuboAll(), {
    // 교재 114쪽: 10번 모드(2번+4번), 서보 OUT 3
    'cubo-3-cubobike': cubo({ mode: '10번 모드', leds: [2, 4], remote: true, servo: 3, motor: 'DC모터 선은 메인보드 <b>양옆</b>(L·R MOTOR)에, 책과 같게 꽂아요.', text: '전진하면서 <b>F2</b>나 <b>F4</b>를 함께 눌러 조종해 봐요.', moves: [['전진', 'U'], ['후진', 'D'], ['좌회전', 'L'], ['우회전', 'Rt'], ...CBOTH] }),
    // 교재 4권 26쪽: 2번 모드, DC모터 오른쪽, 서보 OUT 3
    'cubo-4-remotefan': cubo({ mode: '2번 모드', leds: [2], remote: true, servo: 3, motor: 'DC모터 → 오른쪽 <b>R MOTOR</b>', moves: [['선풍기 켜기', 'U'], ['선풍기 끄기', 'D'], ['좌회전', 'L'], ['우회전', 'Rt'], ['1단', 'F1'], ['2단', 'F2'], ['3단', 'F3'], ['회전', 'F4'], ['회전 멈춤', 'R']] }),
    // 교재 4권 46~47쪽: 4번 모드, DC모터 양옆, 서보 OUT 3. F1·F3 = 앞·뒤로 가며 서보 60↔0, F2·F4 = 서보 60·0(자세 바꾸기)
    'cubo-4-transformer': cubo({ mode: '4번 모드', leds: [4], remote: true, servo: 3, motor: 'DC모터 선은 메인보드 <b>양옆</b>(L·R MOTOR)에, 책과 같게 꽂아요.', moves: [['전진', 'U'], ['후진', 'D'], ['좌회전', 'L'], ['우회전', 'Rt'], ...CBOTH, ['후진 + F4<br><small>함께 눌러요</small>', ['D', 'F4']], ['후진 + F2<br><small>함께 눌러요</small>', ['D', 'F2']], ['자세 바꾸기', 'F2'], ['자세 원래대로', 'F4'], ['앞으로 가며 자세 흔들기', 'F1'], ['뒤로 가며 자세 흔들기', 'F3']] }),
    // 교재 4권 57쪽: 5번 모드(1번+4번), 리모컨 없음, 서보 OUT 3 · 터치센서 INPUT A · 적외선 센서 INPUT B(56쪽)
    'cubo-4-cubogun': cubo({ mode: '5번 모드', leds: [1, 4], remote: false, servo: 3, motor: '', text: '왼손으로 <b>장전손잡이</b>를 잡아당기면 <b>적외선 센서</b>가 알아채 장전돼요.<br>총구에 <b>탁구공</b>을 넣어요.<br>오른손으로 <b>터치센서</b>를 누르면 탁구공이 발사돼요.', extra: '센서 선: 터치센서 → <b>INPUT A</b>, 적외선 센서 → <b>INPUT B</b>', warn: '사람이나 동물을 향해 절대 발사하지 않아요.' }),
  });
  // 메타 연결 그림(교재 1단계 6쪽 리모컨·5쪽 메인보드): 누르는 곳에 빨간 테두리. on = 'num'(숫자+OK) · 'r'(R)
  const mtRow = (pics) => `<div style="display:flex;align-items:center;justify-content:center;gap:6px;margin-top:4px;">${pics}</div>`;
  const mtRemote = (on) => { const red = 'fill="none" stroke="#FF2020" stroke-width="3"';
    return '<svg viewBox="0 0 120 72" width="108" height="65"><path d="M18 6 Q60 0 102 6 Q118 14 118 46 Q116 70 102 68 Q90 56 78 54 L42 54 Q30 56 18 68 Q4 70 2 46 Q2 14 18 6Z" fill="#2B2F36"/>'
      + [[22, 20], [22, 40], [12, 30], [32, 30]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="6" fill="#2196D6"/>`).join('')
      + ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'OK', '↵', 'A'].map((k, i) => { const x = 49 + (i % 3) * 11, y = 14 + Math.floor(i / 3) * 10; return `<circle cx="${x}" cy="${y}" r="4.6" fill="#D1D5DB"/><text x="${x}" y="${y + 2.2}" font-size="${k === 'OK' ? 4.5 : 6}" font-weight="700" text-anchor="middle">${k}</text>`; }).join('')
      + [[98, 18], [98, 42], [86, 30], [110, 30]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="5.5" fill="#F2A52A"/>`).join('')
      + '<circle cx="98" cy="30" r="7" fill="#FFD400"/><text x="98" y="33.5" font-size="10" font-weight="700" text-anchor="middle">R</text>'
      + (Array.isArray(on) ? on.map((k) => { const i = ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'OK', '↵', 'A'].indexOf(k); return `<circle cx="${49 + (i % 3) * 11}" cy="${14 + Math.floor(i / 3) * 10}" r="5.6" ${red}/>`; }).join('') : on === 'num' ? `<rect x="42" y="7" width="36" height="44" rx="6" ${red}/>` : `<circle cx="98" cy="30" r="10" ${red}/>`) + '</svg>'; };
  const mtPower = '<svg viewBox="0 0 108 70" width="108" height="70"><rect x="8" y="2" width="92" height="66" rx="6" fill="#2B2F36"/>'
    + [[18, 'RESET', 6], [50, 'POWER', 10], [74, 'MODE', 6], [90, 'START', 6]].map(([x, t, r]) => `<circle cx="${x}" cy="40" r="${r}" fill="#F2C230"/><text x="${x}" y="61" font-size="6.5" text-anchor="middle" style="fill:#fff">${t}</text>`).join('')
    + '<circle cx="50" cy="40" r="13.5" fill="none" stroke="#FF2020" stroke-width="3"/></svg>';
  // ───── 메타 조종 안내: 교재 1단계 6쪽(채널 설정)·16쪽(로봇 작동하기) 그대로. 화면 그림·창은 cubo() 를 같이 쓴다(리모컨이 같은 것).
  DRIVE['met-1-met01'] = cubo({ mode: '1번 모드', leds: [1], board: mtBoard, remote: true, moves: CSTD,
    motor: '왼쪽 DC모터 → 메인보드 <b>왼쪽(L)</b>, 오른쪽 DC모터 → <b>오른쪽(R)</b>, <b>검정색 선이 아래</b>',
    batt: 'AA 건전지를 + − 방향에 맞춰 넣어요.',
    // 메타 연결(사용자 2026-12-23): R 을 누른 채 전원을 켠다. 큐보도 같고 메인보드 그림만 다르다.
    pair: [['', '<b>R을 누른 채</b> <b>POWER</b> 켜기' + mtRow(mtRemote('r') + '<b style="font-size:22px;">+</b>' + mtPower)]] });
  // 메타 1권 3~12차시(교재 작동방법 쪽, 2026-12-29). 선 방향: met04·08·11 만 검정 선이 위.
  { const UP = ['met04', 'met08', 'met11'], wire = (n) => '왼쪽 DC모터 → 메인보드 <b>왼쪽(L)</b>, 오른쪽 DC모터 → <b>오른쪽(R)</b>, <b>검정색 선이 ' + (UP.includes(n) ? '위' : '아래') + '</b>';
    const LINK = ['🔩 링크너트 조이는 법', [['1', '링크너트를 <b>꽉</b> 조여요.'], ['2', '기어가 잘 돌도록 <b>살짝만</b> 풀어요.'], ['3', '너무 많이 풀면 바퀴가 <b>휘어져요</b>.']]];
    const mt = (n, mode, o) => { DRIVE['met-1-' + n] = cubo(Object.assign({ mode: mode + '번 모드', leds: [mode], board: mtBoard, remote: true, moves: CSTD, motor: wire(n), batt: 'AA 건전지를 + − 방향에 맞춰 넣어요.', pair: DRIVE['met-1-met01pair'] }, o)); };
    DRIVE['met-1-met01pair'] = [['', '<b>R을 누른 채</b> <b>POWER</b> 켜기' + mtRow(mtRemote('r') + '<b style="font-size:22px;">+</b>' + mtPower)]];
    mt('met02', 2, { text: '전선이 바퀴에 걸리지 않게 완성 그림처럼 꽂아요.' }); mt('met03', 1); mt('met04', 1, { special: LINK }); mt('met05', 2); mt('met06', 1); mt('met07', 1); mt('met08', 2, { special: LINK });
    mt('met09', 3, { moves: [['발사', 'U'], ['발사', 'D'], ['좌회전', 'L'], ['우회전', 'Rt'], ['좌회전 미세조종', 'F4'], ['우회전 미세조종', 'F2']], text: '<b>위·아래</b> 버튼이 <b>발사</b>예요.', warn: '사람이나 동물을 향해 절대 발사하지 않아요.', special: ['🪢 고무줄 장전방법', [['1', '고무줄을 <b>총열 끝</b>에 걸어요.'], ['2', '뒤로 당겨 <b>발사 모터 위 서포트</b>에 걸어요.'], ['3', '<b>위·아래</b> 버튼을 누르면 발사돼요.']]] });
    mt('met10', 4, { moves: [['전진', 'U'], ['후진', 'D'], ['집게 열기', 'L'], ['집게 닫기', 'Rt'], ['0.3초 이동', 'F1'], ['0.6초 이동', 'F2'], ['1초 이동', 'F3'], ['1.5초 이동', 'F4']] });
    mt('met11', 1, { moves: [...CSTD, ['전진 + 좌회전<br><small>함께 눌러요</small>', ['U', 'L']], ...CBOTH, ['후진 + F4<br><small>함께 눌러요</small>', ['D', 'F4']], ['후진 + F2<br><small>함께 눌러요</small>', ['D', 'F2']]], special: LINK, text: '<b>F2</b>·<b>F4</b> 버튼, <b>전진 + 좌회전</b>을 눌러 어떻게 움직이는지 알아봐요.' });
    delete DRIVE['met-1-met01pair']; }
  // 메타 2권 1~6차시(교재 작동방법 쪽, 2026-12-29). DC모터 검정 선은 아래, 서보모터 검정 선은 위.
  { const DC = '왼쪽 DC모터 → 메인보드 <b>왼쪽(L)</b>, 오른쪽 DC모터 → <b>오른쪽(R)</b>, <b>검정색 선이 아래</b>';
    const PAIR = [['', '<b>R을 누른 채</b> <b>POWER</b> 켜기' + mtRow(mtRemote('r') + '<b style="font-size:22px;">+</b>' + mtPower)]];
    const ZERO = ['🔧 서보모터 영점 잡기', [['1', '서보모터를 <b>달기 전에</b> <b>OUT 3</b>에 꽂아요(검정색 선이 위).'], ['2', '메인보드 전원을 켜서 <b>영점</b>을 잡아요.'], ['3', '그다음 서보모터를 조립해요.']]];
    const mt = (n, mode, leds, o) => { DRIVE['met-2-' + n] = cubo(Object.assign({ mode: mode + '번 모드', leds, board: mtBoard, remote: true, moves: CSTD, motor: DC, batt: 'AA 건전지를 + − 방향에 맞춰 넣어요.', pair: PAIR }, o)); };
    mt('met12', 1, [1], { moves: [...CSTD, ['전진 + 좌회전<br><small>함께 눌러요</small>', ['U', 'L']], ...CBOTH, ['후진 + F4<br><small>함께 눌러요</small>', ['D', 'F4']], ['후진 + F2<br><small>함께 눌러요</small>', ['D', 'F2']]] });
    mt('met13', 1, [1], { moves: [...CSTD, ['전진 + 좌회전<br><small>함께 눌러요</small>', ['U', 'L']], ...CBOTH, ['후진 + F4<br><small>함께 눌러요</small>', ['D', 'F4']], ['후진 + F2<br><small>함께 눌러요</small>', ['D', 'F2']]], special: ['🔩 링크너트 조이는 법', [['1', '링크너트를 <b>꽉</b> 조여요.'], ['2', '바퀴가 잘 돌도록 <b>살짝만</b> 풀어요.'], ['3', '너무 많이 풀면 바퀴가 <b>휘어져요</b>.']]] });
    mt('met14', 6, [1, 2], { servo: 3, motor: DC + '<br>LED센서 → <b>OUT 1</b>', moves: [...CSTD, ['슈팅(발 올리기)', 'F1'], ['발 내리기', 'F3'], ['전진 + F1<br><small>함께 눌러요</small>', ['U', 'F1']], ['후진 + F1<br><small>함께 눌러요</small>', ['D', 'F1']], ...CBOTH, ['후진 + F4<br><small>함께 눌러요</small>', ['D', 'F4']], ['후진 + F2<br><small>함께 눌러요</small>', ['D', 'F2']]], special: ZERO });
    mt('met15', 5, [1, 4], { servo: 3, moves: [['초기화', 'U'], ['초기화', 'D'], ['좌회전', 'L'], ['우회전', 'Rt'], ['두 발 동시 발사', 'F1'], ['왼쪽 발사', 'F4'], ['오른쪽 발사', 'F2']], warn: '사람이나 동물을 향해 절대 발사하지 않아요.',
      special: ['🪢 고무줄 장전방법', [['1', '로봇에 <b>고무줄 2발</b>을 장전해요.'], ['2', '<b>위·아래</b> 방향키를 누르면 발사 장치가 <b>초기화</b>돼요.'], ['3', '<b>F4</b> 왼쪽 발사 · <b>F2</b> 오른쪽 발사 · <b>F1</b> 두 발 동시 발사']]] });
    { const d = DRIVE['met-2-met15']; d.tabs.push(['zero', ZERO[0]]); d.page.zero = () => cHead(ZERO[0]) + pairSteps(ZERO[1]); }   // met15 특이사항 2개째: 서보모터 영점 잡기(교재 1번 글)
    mt('met16', 6, [1, 2], { servo: 3, moves: [...CSTD, ['적재함 올리기', 'F1'], ['적재함 내리기', 'F3'], ['전진 + 좌회전<br><small>함께 눌러요</small>', ['U', 'L']], ...CBOTH, ['후진 + F4<br><small>함께 눌러요</small>', ['D', 'F4']], ['후진 + F2<br><small>함께 눌러요</small>', ['D', 'F2']]], special: ZERO });
    mt('met17', 7, [2, 3], { servo: 3, remote: false, motor: '터치센서 → <b>IN A</b>', moves: null, text: '<b>터치센서를 누르면</b> 팔을 오므리고, <b>누르지 않으면</b> 팔을 벌려요.',
      special: ['🧤 메탈 글러브 사용방법', [['1', '메탈 글러브에 <b>손</b>을 넣어요.'], ['2', '<b>터치센서</b>를 누르면 팔을 오므려요.'], ['3', '손을 떼면 팔을 벌려요.']]] });
    { const d = DRIVE['met-2-met17']; d.tabs.push(['zero', ZERO[0]]); d.page.zero = () => cHead(ZERO[0]) + pairSteps(ZERO[1]); }   // 특이사항 2개째: 서보모터 영점 잡기(교재 8번 글)
    mt('met18', 8, [3, 4], { servo: 3, moves: [...CSTD, ['입 다물기', 'F1'], ['입 벌리기', 'F3'], ...CBOTH, ['후진 + F4<br><small>함께 눌러요</small>', ['D', 'F4']], ['후진 + F2<br><small>함께 눌러요</small>', ['D', 'F2']]], special: ['🔧 영점·링크너트', [['1', '서보모터는 <b>달기 전에</b> <b>OUT 3</b>에 꽂고(<b>검정색 선이 위</b>) 전원을 켜서 <b>영점</b>을 잡아요.'], ['2', '링크너트는 <b>꽉</b> 조인 뒤 <b>살짝만</b> 풀어요.'], ['3', '너무 많이 풀면 바퀴가 <b>휘어져요</b>.']]] });
    mt('met19', 9, [1, 2, 3], { servo: 3, remote: false, moves: null, motor: '가운데 터치센서 → <b>IN A</b>, 오른쪽 터치센서 → <b>IN B</b>', text: '투석기를 뒤로 당기면 <b>자동으로 장전</b>되고, <b>오른쪽 터치센서</b>를 누르면 발사돼요.', warn: '사람이나 동물을 향해 절대 발사하지 않아요.',
      special: ['🎯 투석기 장전·발사방법', [['1', '<b>고무줄 2개</b>를 엇갈려(X 모양) 걸어요.'], ['2', '투석기를 뒤로 당겨 <b>가운데 터치센서</b>에 닿으면 자동으로 장전돼요.'], ['3', '<b>오른쪽 터치센서</b>를 누르면 발사돼요.']]] });
    mt('met20', 10, [2, 3, 4], { servo: 3, motor: DC + '<br>LED센서 → <b>OUT 1</b>, <b>OUT 2</b>', moves: [...CSTD.slice(0, 4), ...CBOTH, ['후진 + F4<br><small>함께 눌러요</small>', ['D', 'F4']], ['후진 + F2<br><small>함께 눌러요</small>', ['D', 'F2']], ['LED 켜기', 'F1'], ['LED 끄기', 'F3']], special: ZERO });
    mt('met21', 1, [1], { servo: 3, moves: [...CSTD, ['무기 올리기', 'F1'], ['무기 내리기', 'F3'], ['전진 + 좌회전<br><small>함께 눌러요</small>', ['U', 'L']], ...CBOTH, ['후진 + F4<br><small>함께 눌러요</small>', ['D', 'F4']], ['후진 + F2<br><small>함께 눌러요</small>', ['D', 'F2']]], special: ZERO });
    mt('met22', 11, [1, 2, 3, 4], { servo: 3, motor: DC + '<br>LED센서 → <b>OUT 5</b>, <b>OUT 6</b>', moves: [...CSTD.slice(0, 4), ['전조등 켜기', 'F1'], ['전조등 끄기', 'F3'], ['좌측 방향지시등', 'F4'], ['우측 방향지시등', 'F2']], special: ZERO }); }
  // 메타 3권 1~5·7~11차시(교재 작동방법 쪽, 2026-12-29). DC모터 검정 선은 아래, 서보모터·센서 검정 선은 위(31·32 는 책에 선 색 글이 없어 적지 않는다).
  { const DC = '왼쪽 DC모터 → 메인보드 <b>왼쪽(L)</b>, 오른쪽 DC모터 → <b>오른쪽(R)</b>', DCK = DC + ', <b>검정색 선이 아래</b>';
    const PAIR = [['', '<b>R을 누른 채</b> <b>POWER</b> 켜기' + mtRow(mtRemote('r') + '<b style="font-size:22px;">+</b>' + mtPower)]];
    const WAY = CSTD.slice(0, 4), FINE = CSTD.slice(4), TWO = '3(앞쪽), OUT 4(뒤쪽)', NOSHOOT = '사람이나 동물을 향해 절대 발사하지 않아요.';
    const ZERO = (out) => ['1', '서보모터는 <b>달기 전에</b> <b>OUT ' + out + '</b>에 꽂고 전원을 켜서 <b>영점</b>을 잡아요.'];
    const LINK = '링크너트는 <b>꽉</b> 조인 뒤 바퀴가 잘 돌도록 <b>살짝만</b> 풀어요.';
    const mt = (n, mode, leds, o) => { const d = DRIVE['met-3-' + n] = cubo(Object.assign({ mode: mode + '번 모드', leds, board: mtBoard, remote: true, motor: DCK, servo: 3, batt: 'AA 건전지를 + − 방향에 맞춰 넣어요.', pair: PAIR }, o));
      d.tabs.push(['up', '🔧 메인보드 업그레이드']); d.page.up = () => cHead('🔧 메인보드 업그레이드') + pairSteps([['1', '3권 로봇은 <b>메인보드 업그레이드</b>가 필요해요.'], ['2', '<b>선생님</b>께 프로그램 다운로드를 부탁해요.'], ['3', '업그레이드한 다음 작동해요.']]); };
    mt('met23', 1, [1], { moves: [...WAY, ...CBOTH], special: ['🔧 영점·링크너트', [ZERO('3'), ['2', '링크볼트에는 <b>와셔</b>를 먼저 끼워요.'], ['3', LINK]]] });
    mt('met24', 2, [2], { servo: TWO, motor: '왼쪽 DC모터 <b>2개</b> → 메인보드 <b>왼쪽(L)</b>, 오른쪽 <b>2개</b> → <b>오른쪽(R)</b>, <b>검정색 선이 아래</b>' + '<br>터치센서 → <b>IN 1</b>, <b>IN 2</b> (검정색 선이 위)', moves: [...WAY, ['공격무기 1', 'F1'], ['공격무기 2', 'F3'], ...FINE, ['전진 + 좌회전<br><small>함께 눌러요</small>', ['U', 'L']], ...CBOTH, ['후진 + F4<br><small>함께 눌러요</small>', ['D', 'F4']], ['후진 + F2<br><small>함께 눌러요</small>', ['D', 'F2']]], text: '터치센서가 눌리면 로봇이 <b>5초 동안 멈춰요</b>.',
      special: ['🎯 터치배틀 방법', [ZERO('3(앞쪽)·OUT 4(뒤쪽)'), ['2', '공격무기로 상대 로봇의 <b>터치센서</b>를 공격해요.'], ['3', '터치센서가 눌린 로봇은 <b>5초 동안</b> 멈춰요.']]] });
    mt('met25', 3, [3], { motor: DCK + '<br>LED센서 → <b>OUT 5</b>, <b>OUT 6</b> (검정색 선이 위)', moves: [...WAY, ['전조등 켜기', 'F1'], ['전조등 끄기', 'F3'], ['좌측 방향지시등', 'F4'], ['우측 방향지시등', 'F2'], ...CBOTH, ['후진 + F4<br><small>함께 눌러요</small>', ['D', 'F4']], ['후진 + F2<br><small>함께 눌러요</small>', ['D', 'F2']]],
      special: ['💡 전조등·방향지시등', [ZERO('3'), ['2', '<b>F1</b>을 누르면 전조등이 켜지고 <b>F3</b>을 누르면 꺼져요.'], ['3', '<b>F4</b>는 왼쪽, <b>F2</b>는 오른쪽 방향지시등이에요.'], ['4', LINK]]] });
    mt('met26', 4, [4], { servo: '3(아래쪽), OUT 4(위쪽)', moves: [...WAY, ['포신 올리기', 'F1'], ['포신 내리기', 'F3'], ...FINE, ['고무줄 발사', 'R']], warn: NOSHOOT,
      special: ['🪢 고무줄 장전방법', [['조립', '서보모터는 <b>달기 전에</b> <b>OUT 3·4</b>에 꽂고 전원을 켜서 <b>영점</b>을 잡아요.'], ['1', '<b>전원</b>을 켜고 리모컨 <b>R</b> → <b>START</b> → <b>R</b>을 차례로 눌러요.'], ['2', '고무줄을 총열 끝에서 <b>톱니판</b>까지 당겨 <b>1번</b> 자리에 걸어요(1발).'], ['3', '같은 방법으로 <b>2번</b>, <b>3번</b> 자리에 걸어요(3발까지).'], ['4', '<b>R</b>을 누르면 <b>1발씩</b> 발사돼요. <b>F1·F3</b>은 포신 위·아래, <b>F2·F4</b>는 좌·우 조정이에요.']]] });
    mt('met27', 5, [1, 4], { motor: '왼쪽 DC모터 <b>2개</b> → 메인보드 <b>왼쪽(L)</b>, 오른쪽 <b>2개</b> → <b>오른쪽(R)</b>, <b>검정색 선이 아래</b>', servo: TWO, moves: [...WAY, ['특수이동 전진', 'F1'], ['특수이동 후진', 'F3'], ['왼쪽으로 옆 이동', 'F4'], ['오른쪽으로 옆 이동', 'F2'], ...CBOTH],
      special: ['↔ 횡이동·특수이동', [ZERO('3(앞쪽)·OUT 4(뒤쪽)'), ['2', '앞뒤 서보모터가 <b>바퀴 방향</b>을 바꿔요.'], ['3', '<b>F4</b>는 왼쪽, <b>F2</b>는 오른쪽으로 옆 이동, <b>F1·F3</b>은 특수이동이에요.']]] });
    mt('met28', 6, [1, 2], { motor: '왼쪽 DC모터 <b>2개</b> → 메인보드 <b>왼쪽(L)</b>, 오른쪽 <b>2개</b> → <b>오른쪽(R)</b>, <b>검정색 선이 아래</b>', moves: [...WAY, ['올리기', 'F1'], ['내리기', 'F3'], ...FINE], special: ['🔧 서보모터 영점 잡기', [ZERO('3'), ['2', '그다음 서보모터를 조립해요.']]] });
    mt('met29', 7, [2, 3], { servo: '3(왼쪽), OUT 4(오른쪽)', moves: [...WAY, ['발사', 'F1'], ...FINE],
      special: ['⚽ 영점·축구 공 만들기', [['조립', '서보모터는 <b>달기 전에</b> <b>OUT 3·4</b>에 꽂고 전원을 켜서 <b>영점</b>을 잡아요. OUT 3 서보모터는 <b>45도</b>로 달아요.'], ['1', '<b>작은바퀴</b>에서 <b>타이어</b>를 빼면 축구 공이 돼요.'], ['2', '골키퍼와 공격수를 정해 <b>패널티킥</b> 게임을 해요.']]] });
    mt('met30', 8, [3, 4], { motor: '왼쪽 DC모터 <b>2개</b> → 메인보드 <b>왼쪽(L)</b>, 오른쪽 <b>2개</b> → <b>오른쪽(R)</b>, <b>검정색 선이 아래</b>', servo: '3(들기), OUT 4(집게)', moves: [...WAY, ['그리퍼 내리기', 'F1'], ['그리퍼 올리기', 'F3'], ['그리퍼 열기 / 닫기', 'R'], ...FINE],
      special: ['🔧 영점·링크너트', [ZERO('3·4'), ['2', '링크너트는 <b>꽉</b> 조인 뒤 프레임이 잘 돌도록 <b>살짝만</b> 풀어요.']]] });
    mt('met31', 9, [1, 2, 3], { servo: '3(아래쪽), OUT 4(위쪽)', motor: DC + ', 책 16번 그림과 같게', moves: [...WAY, ['왼쪽 볼링 공 발사', 'F4'], ['오른쪽 볼링 공 발사', 'F2']],
      special: ['🎳 볼링 게임 방법', [['조립', '서보모터는 <b>달기 전에</b> <b>OUT 3·4</b>에 꽂고 전원을 켜서 <b>영점</b>을 잡아요.'], ['1', '경기장에 <b>볼링 핀</b>을 세워요.'], ['2', '<b>F4</b>는 왼쪽, <b>F2</b>는 오른쪽 공을 발사해요.'], ['3', '2:2 또는 4:4로 편을 나눠 상대 로봇 맞히기도 해요.']]] });
    mt('met32', 10, [2, 3, 4], { servo: '3(칼), OUT 4(방패)', motor: DC + ', 책 19번 그림과 같게', moves: [...WAY, ['칼·방패 함께 움직이기', 'F1'], ['칼 움직이기', 'F2'], ['일어서기', 'F3'], ['방패 움직이기', 'F4']],
      special: ['⚔ 배틀 게임 방법', [['조립', '서보모터는 <b>달기 전에</b> <b>OUT 3·4</b>에 꽂고 전원을 켜서 <b>영점</b>을 잡아요.'], ['1', '경기장에서 상대 로봇을 <b>넘어뜨려요</b>.'], ['2', '<b>F1~F4</b>로 특수기술을 써요.'], ['3', '내 로봇이 넘어지면 <b>F3</b>으로 일어서요.']]] }); }
  // 메타 4권 1~5·7~10차시(교재 작동방법·케이블 연결 번호, 2026-12-29). 메인보드2. DC모터 검정 선은 아래, 서보모터·LED 검정 선은 위.
  { const PAIR = [['', '<b>R을 누른 채</b> <b>POWER</b> 켜기' + mtRow(mtRemote('r') + '<b style="font-size:22px;">+</b>' + mtPower)]];
    const WAY = CSTD.slice(0, 4), DCK = ', <b>검정색 선이 아래</b>';
    const M2 = '왼쪽·오른쪽 DC모터 → <b>L.M1 / R.M1</b>' + DCK, M4 = '앞쪽 DC모터 → <b>R.M1 / L.M1</b>, 뒤쪽 → <b>R.M2 / L.M2</b>' + DCK, W4 = '바퀴 DC모터 → <b>L.M1 / R.M1</b>, <b>L.M2 / R.M2</b>' + DCK;
    const ZERO = (out) => ['조립', '서보모터는 <b>달기 전에</b> <b>' + out + '</b>에 꽂고 전원을 켜서 <b>영점</b>을 잡아요.'];
    const mt = (n, mode, o) => { const d = DRIVE['met-4-' + n] = cubo(Object.assign({ mode: mode + '번 모드', leds: [mode], seg: true, board: mt2Board, remote: true, batt: 'AA 건전지를 + − 방향에 맞춰 넣어요.', pair: PAIR }, o));
      d.tabs.push(['up', '🔧 메인보드2']); d.page.up = () => cHead('🔧 메인보드2') + pairSteps([['1', '4단계부터는 <b>메타 메인보드2</b>를 사용해요.'], ['2', '메타스튜디오 동작프로그램은 <b>0번 모드</b>에서 쓸 수 있어요.']]); };
    mt('met33', 1, { motor: '왼쪽 DC모터 → <b>L.M1</b>, 오른쪽 DC모터 → <b>R.M1</b>' + DCK + '<br>LED센서 → <b>OUT 1</b>, <b>OUT 2</b> (검정색 선이 위)',
      moves: [...WAY, ['전조등 켜기', 'F1'], ['전조등 끄기', 'F3'], ['전진 + F2<br><small>함께 눌러요</small>', ['U', 'F2']]], text: '<b>F2</b>, <b>F4</b> 버튼도 눌러 어떻게 움직이는지 알아봐요.',
      special: ['🎯 레이싱 경주', [['1', '친구들과 <b>레이싱 경주</b>를 해요.'], ['2', '2:2 또는 4:4로 팀을 나눠 <b>레이싱 계주</b>를 해요.']]] });
    mt('met34', 2, { motor: M4, moves: [...WAY, ['드럼 동작', 'F1'], ['드럼 정지', 'F3']], text: '<b>F2</b>·<b>F4</b> 버튼, <b>전진 + 좌회전</b>을 눌러 어떻게 움직이는지 알아봐요.',
      special: ['🎯 배틀', [['1', 'A팀과 B팀으로 나눠 <b>배틀 시합</b>을 해요.'], ['2', '공격무기(배틀 드럼)로 상대 로봇을 공격해요.']]] });
    mt('met35', 3, { motor: '선풍기 팬 DC모터 → <b>R.M1</b>' + DCK, servo: '4, OUT 5', moves: [['상', 'U'], ['하', 'D'], ['좌', 'L'], ['우', 'Rt'], ['1단계', 'F1'], ['2단계', 'F2'], ['3단계', 'F3'], ['4단계', 'F4'], ['팬 정지', 'R']], text: '방향키를 <b>계속 누르면</b> 어떻게 움직이는지 알아봐요.',
      special: ['🌀 영점·바람 체험', [ZERO('OUT 4·OUT 5'), ['1', '토네이도를 동작시켜 <b>시원한 바람</b>을 체험해요.']]] });
    mt('met36', 4, { motor: M4, servo: '4, OUT 5', moves: [...WAY, ['앞으로 꿈틀', 'F1'], ['뒤로 꿈틀', 'F3'], ['자세변환', 'F2'], ['자세변환', 'F4']], text: '<b>R</b> 버튼을 누르면 어떻게 움직이는지 알아봐요.',
      special: ['🎯 영점·미로찾기', [ZERO('OUT 4·OUT 5'), ['1', '캐터피를 조종해 <b>미로찾기 게임</b>을 해요.']]] });
    mt('met37', 2, { motor: '앞쪽 DC모터 → <b>L.M1</b>, 캐터필러 DC모터 → <b>L.M2 / R.M2</b>' + DCK, moves: [...WAY, ['공격무기 회전', 'F1'], ['공격무기 정지', 'F3']], text: '<b>F2</b>·<b>F4</b> 버튼, <b>전진 + 좌회전</b>을 눌러 어떻게 움직이는지 알아봐요.',
      special: ['🎯 배틀', [['1', '친구들과 블레이드로 <b>배틀 시합</b>을 해요.'], ['2', '공격무기로 상대 로봇을 공격해요.']]] });
    mt('met38', 5, { motor: W4, servo: '4(고무줄 들어올리기), OUT 5(포신)', moves: [...WAY, ['단발', 'F1'], ['연발', 'F3'], ['장전', 'F2'], ['초기화', 'F4']], warn: '사람이나 동물을 향해 절대 발사하지 않아요.',
      special: ['🎯 영점·발사 게임', [ZERO('OUT 4·OUT 5'), ['1', '<b>장애물 맞추기</b> 게임을 해요.'], ['2', '친구들과 <b>서로의 로봇 맞추기</b> 게임을 해요.']]] });
    { const d = DRIVE['met-4-met38']; d.tabs.push(['band', '🪢 고무줄 장전방법']); d.page.band = () => cHead('🪢 고무줄 장전방법') + pairSteps([['1', '고무줄은 <b>최대 10발</b>까지 걸 수 있어요.'], ['2', '<b>F2</b>는 장전, <b>F4</b>는 초기화예요.'], ['3', '<b>F1</b>은 단발, <b>F3</b>은 연발로 발사해요.']]) + '<div style="margin-top:6px;color:#C0261C;font-weight:700;">⚠ 사람이나 동물을 향해 절대 발사하지 않아요.</div>'; }
    mt('met39', 6, { motor: W4, servo: '4, OUT 5', moves: [...WAY, ['포크 올리기', 'F1'], ['포크 내리기', 'F3'], ['포크 미세조정', 'F2'], ['포크 미세조정', 'F4']], text: '<b>전진 + 좌회전</b>을 함께 누르면 어떻게 움직이는지 알아봐요.',
      special: ['🎯 영점·적재물 옮기기', [ZERO('OUT 4·OUT 5'), ['1', '파워 포크로 <b>적재물</b>을 옮겨요.'], ['2', '누가 빠르게 목적지에 옮기는지 게임해요.']]] });
    mt('met40', 7, { motor: '캐터필러 DC모터 → <b>L.M1 / R.M1</b>' + DCK, servo: '4, OUT 5', moves: [...WAY, ['장비 올리기', 'F1'], ['장비 내리기', 'F3']], text: '<b>F2</b>·<b>F4</b> 버튼, <b>전진 + 좌회전</b>을 눌러 어떻게 움직이는지 알아봐요.',
      special: ['🎯 영점·도져 게임', [ZERO('OUT 4·OUT 5'), ['1', '목표물을 정해진 위치로 <b>옮기는</b> 게임을 해요.'], ['2', '낮은 턱이 있는 경기장에서 상대 로봇을 밖으로 <b>밀어내요</b>.']]] });
    mt('met41', 8, { motor: '캐터필러 DC모터 → <b>L.M1 / R.M1</b>, <b>L.M2 / R.M2</b>' + DCK, servo: 4, moves: [...WAY, ['올리기', 'F1'], ['내리기', 'F3'], ['정회전', 'F2'], ['역회전', 'F4']], text: '<b>전진 + 좌회전</b>을 함께 누르면 어떻게 움직이는지 알아봐요.',
      special: ['🧹 영점·청소 게임', [ZERO('OUT 4'), ['1', '작은 공이나 구긴 색종이로 <b>쓰레기 더미</b>를 만들어요.'], ['2', '시간 안에 누가 빨리 수거하는지 겨뤄요.'], ['3', '2:2 또는 4:4로 편을 나눠 게임해요.']]] }); }
  // 메타 5권 1~4·6~9차시(교재 작동방법·케이블 연결 번호, 2026-12-30). 4권과 같은 메인보드2. DC모터 검정 선은 아래, 서보모터 검정 선은 위.
  // 메타 6권 1~7차시: 책에 모드 번호가 없고 0번 모드 동작 프로그램만 있다. 배터리 = 리튬폴리머 + 쇼트잭(6권 2쪽). 버튼 방향이 책에 없는 것은 '들기·내리기'처럼 묶어 적는다.
  { const PAIR = [['', '<b>R을 누른 채</b> <b>POWER</b> 켜기' + mtRow(mtRemote('r') + '<b style="font-size:22px;">+</b>' + mtPower)]];
    const WAY = CSTD.slice(0, 4), FINE = CSTD.slice(4), DCK = ', <b>검정색 선이 아래</b>', SVK = ' (<b>검정색 선이 위</b>)', M1 = '<b>L.M1 / R.M1</b>', M2 = '<b>L.M2 / R.M2</b>';
    const UF = [['전진 + F2<br><small>함께 눌러요</small>', ['U', 'F2']], ['전진 + F4<br><small>함께 눌러요</small>', ['U', 'F4']]];
    const ZERO = (out) => ['조립', '서보모터는 <b>달기 전에</b> <b>' + out + '</b>에 꽂고 전원을 켜서 <b>영점</b>을 잡아요.'];
    const mk = (vol, n, mode, o) => { const d = DRIVE['met-' + vol + '-' + n] = cubo(Object.assign({ mode: mode + '번 모드', leds: [mode], seg: true, board: mt2Board, remote: true, batt: 'AA 건전지를 + − 방향에 맞춰 넣어요.', pair: PAIR }, o));
      d.tabs.push(['up', '🔧 메인보드2']); d.page.up = () => cHead('🔧 메인보드2') + pairSteps([['1', '<b>메타 메인보드2</b>를 사용해요.'], ['2', '메타스튜디오 동작프로그램은 <b>0번 모드</b>에서 쓸 수 있어요.']]); return d; };
    const m5 = (n, mode, o) => mk(5, n, mode, o);
    m5('met42', 1, { motor: '왼쪽 DC모터 <b>2개</b> → <b>L.M1</b>, 오른쪽 <b>2개</b> → <b>R.M1</b>' + DCK, servo: '4' + SVK, moves: [...WAY, ['일어서기', 'R'], ...FINE, UF[0]], text: '<b>전진 + F2</b>를 함께 누르면 어떻게 움직이는지 알아봐요.',
      special: ['🎯 영점·오뚝이 게임', [ZERO('OUT 4'), ['1', '친구들과 <b>레이싱 경주</b>를 해요.'], ['2', '넘어지면 <b>R</b> 버튼으로 다시 일어나요.']]] });
    m5('met43', 2, { motor: '앞쪽(걸레) DC모터 → ' + M1 + ', 뒤쪽(바퀴) → ' + M2 + DCK, servo: '4(양축서보모터), OUT 5(서보모터)' + SVK, moves: [...WAY, ['내리기', 'F1'], ['올리기', 'F3'], ['회전', 'F2'], ['회전', 'F4'], ['청소 시작', 'R']],
      special: ['🧹 영점·청소놀이', [ZERO('OUT 4·OUT 5'), ['1', '물걸레에 물을 <b>살짝만</b> 묻혀요.'], ['2', '<b>R</b>을 누르면 걸레가 돌아요.'], ['3', '친구들과 <b>청소놀이</b>를 해요.']]] });
    m5('met44', 3, { motor: '양쪽 DC모터 → <b>R.M1 / L.M1</b>' + DCK, servo: '4' + SVK, moves: [...WAY, ...FINE, ...UF], text: '<b>전진</b>하면서 <b>F2</b>나 <b>F4</b>를 함께 눌러 방향을 바꿔 봐요.',
      special: ['🎯 영점·바이크 경주', [ZERO('OUT 4'), ['1', '<b>넘어지지 않게</b> 조심하며 친구들과 경주해요.']]] });
    m5('met45', 4, { motor: '끝 DC모터(연장케이블) → <b>R.M1 / L.M1</b>, 캐터필러 DC모터 → <b>R.M2 / L.M2</b>' + DCK, servo: '4(서보모터), OUT 5(양축서보모터)' + SVK, moves: [...WAY, ['올라가기', 'F1'], ['내려가기', 'F3']], text: '<b>F2</b>·<b>F4</b> 버튼도 눌러 어떻게 움직이는지 알아봐요.',
      special: ['🎯 영점·계단 오르기', [ZERO('OUT 4·OUT 5'), ['1', '<b>계단 오르기</b> 게임을 해요.'], ['2', '팀을 나눠 <b>장애물 빨리 뛰어넘기</b>를 해요.']]] });
    m5('met46', 5, { motor: '앞쪽 DC모터 → ' + M1 + ', 뒤쪽 → ' + M2 + DCK, servo: '4' + SVK, moves: [...WAY, ...UF], text: '<b>전진</b>하면서 <b>F2</b>나 <b>F4</b>를 함께 눌러 어떻게 움직이는지 알아봐요.',
      special: ['🎯 영점·장애물 레이싱', [ZERO('OUT 4'), ['1', '컵을 세우고 <b>지그재그</b>로 피해 달려요.'], ['2', '누가 빠른지 <b>시합</b>해요.']]] });
    m5('met47', 1, { motor: '바퀴 DC모터 → ' + M1 + ', 무기 DC모터 → <b>L.M2</b>' + DCK, moves: [...WAY, ['공격무기 회전', 'F1'], ['공격무기 정지', 'F3']], warn: '무기가 돌 때 손을 가까이 대지 않아요.',
      special: ['🎯 배틀', [['1', '위쪽 <b>회전무기</b>로 상대 로봇을 공격해요.'], ['2', 'A팀과 B팀으로 나눠 <b>팀 배틀</b>을 해요.']]] });
    m5('met48', 6, { motor: '앞쪽(포크 쪽) DC모터 → ' + M1 + ', 뒤쪽 → ' + M2 + DCK, servo: '4(양축서보모터), OUT 5(중간), OUT 6(포크)' + SVK, moves: [...WAY, ['포크 동작', 'F1'], ['포크 펴기', 'F3'], ['포크 미세조정', 'F2'], ['포크 미세조정', 'F4']], text: '<b>전진 + 좌회전</b>을 함께 누르면 어떻게 움직이는지 알아봐요.',
      special: ['🎯 영점·적재물 옮기기', [ZERO('OUT 4·5·6'), ['1', '<b>적재물(공)</b>을 바구니로 옮겨요.'], ['2', '누가 빨리 목적지에 옮기는지 겨뤄요.']]] });
    m5('met49', 7, { motor: 'DC모터 → ' + M1 + ', ' + M2 + DCK, servo: '4(양축서보모터), OUT 5(중간), OUT 6(집게)' + SVK, moves: [...WAY, ['그리퍼 내리기', 'F1'], ['그리퍼 올리기', 'F3'], ['그리퍼 열기', 'F2'], ['그리퍼 닫기', 'F4']],
      special: ['🎯 영점·집게 게임', [ZERO('OUT 4·5·6'), ['1', '목표물을 집어 <b>정해진 곳</b>으로 옮겨요.'], ['2', '낮은 턱이 있는 경기장에서 상대 로봇을 <b>밖으로</b> 옮겨요.']]] });
    const LIPO = '<b>전용 충전기</b>로 가득 충전해요.';
    const m6 = (n, o) => { const d = mk(6, n, 0, Object.assign({ batt: LIPO, extra: '방향키로 조종해요. 안 움직이면 <b>동작 프로그램</b>을 넣었는지 확인해요.' }, o)), fix = d.page.fix;
      d.page.fix = () => fix().replace('메인보드 건전지 용량은?', '배터리를 충전했나요?').replace(cNew + LIPO, LIPO + ' <b>쇼트잭</b>도 꽂혀 있는지 봐요.');
      d.tabs.push(['prog', '💾 동작 프로그램'], ['batt', '🔋 배터리']);
      d.page.prog = () => cHead('💾 동작 프로그램') + pairSteps([['1', '<b>메타스튜디오</b>로 책의 동작 프로그램을 만들어 메인보드2에 넣어요.'], ['2', '<b>MODE</b>를 <b>0번</b>에 맞춰요.'], ['3', '<b>START</b>를 눌러요.']]);
      d.page.batt = () => cHead('🔋 리튬폴리머 배터리') + pairSteps([['1', '꼭 <b>쇼트잭</b>과 함께 메인보드2의 <b>BAT</b> 단자에 꽂아요.'], ['2', '<b>전용 충전기</b>로만, 수업 전에 가득 충전해요.'], ['3', '로봇이 <b>약해지면 바로 멈추고</b> 충전해요. 다 쓰면 다시 쓸 수 없어요.'], ['4', '안 쓸 때는 <b>메인보드에서 꼭 빼</b> 둬요.']]); return d; };
    m6('met50', { motor: '앞쪽 DC모터 → ' + M1 + ', 가운데·뒤쪽 → ' + M2 + DCK + '<br>리모컨 수신부 → <b>INPUT R</b>', moves: [...WAY, ...UF, ['천천히 전진', 'F2'], ['천천히 좌회전', 'F4']],
      special: ['🎯 6륜 달리기', [['1', '방향키로 <b>전진·후진·회전</b>을 해요.'], ['2', '<b>전진 + F2</b>, <b>전진 + F4</b>로 돌면서 달려요.']]] });
    m6('met51', { motor: '청소기 모터 → <b>R.M1</b>, 바퀴 DC모터 → ' + M2 + DCK, servo: '4' + SVK, moves: [...WAY, ['청소기 들기·내리기', 'F1'], ['청소기 들기·내리기', 'F3'], ['청소기 켜기', 'F2'], ['청소기 켜기', 'F4'], ['청소기 끄기', 'R']], text: '<b>F2</b>와 <b>F4</b>는 프로펠러가 <b>반대로</b> 돌아요. 어느 쪽이 빨아들이는지 알아봐요.', warn: '프로펠러가 돌 때 손을 넣지 않아요.',
      special: ['🧹 영점·먼지 청소', [ZERO('OUT 4'), ['1', '작은 <b>종잇조각</b>을 뿌려요.'], ['2', '청소기를 켜고 움직이며 빨아들여요.'], ['3', '<b>R</b>을 눌러 꺼요.']]] });
    m6('met52', { motor: '왼쪽 DC모터 <b>2개</b> → <b>L.M1</b>, 오른쪽 <b>2개</b> → <b>R.M1</b>' + DCK, servo: '4(집게), OUT 5(해머, 양축서보모터)' + SVK, moves: [...WAY, ['집게 열기·닫기', 'F2'], ['집게 열기·닫기', 'F4'], ['해머 공격', 'F3'], ...UF], text: '<b>F3</b>에서 손을 떼면 해머가 돌아와요.',
      special: ['🎯 영점·배틀', [ZERO('OUT 4·OUT 5'), ['1', '집게로 상대 로봇을 <b>잡아 끌고</b> 와요.'], ['2', '<b>F3</b>을 눌러 <b>해머</b>로 공격해요.']]] });
    m6('met53', { motor: 'DC모터 <b>2개씩</b> → ' + M1 + DCK + '<br>리모컨 수신부 → <b>INPUT R</b>', servo: '4(집게, 3P 케이블로 연장), OUT 5(양축서보모터), OUT 6(짐칸)' + SVK, moves: [...WAY, ['집게 자동 동작', 'F1'], ['짐칸 움직이기', 'F3'], ['조금씩 회전', 'F2'], ['조금씩 회전', 'F4'], ...UF],
      special: ['📦 영점·운반 게임', [ZERO('OUT 4·5·6'), ['1', '집게로 물건을 집어 <b>짐칸</b>에 실어요.'], ['2', '물건을 옮긴 뒤 <b>F3</b>을 눌러요.'], ['3', '편을 나눠 누가 빨리 옮기는지 겨뤄요.']]] });
    m6('met54', { motor: 'DC모터 <b>6개</b>(연장케이블): 위쪽 2개 → <b>L.M1 / R.M1</b>, 아래 왼쪽 2개 → <b>L.M2</b>, 아래 오른쪽 2개 → <b>R.M2</b>. <b>검정색 선의 위아래가 모터마다 달라요</b> — 책 케이블 그림과 같게', servo: '4(위쪽, 양축서보모터), OUT 5(아래 왼쪽), OUT 6(아래 오른쪽)' + SVK, moves: [...WAY, ['바퀴 돌리기', 'R'], ['R + 전진<br><small>함께 눌러요</small>', ['U', 'R']], ['R + 후진<br><small>함께 눌러요</small>', ['D', 'R']], ['비스듬히', 'F1'], ['비스듬히', 'F3'], ['옆으로', 'F2'], ['옆으로', 'F4']], text: '바퀴가 어느 쪽으로 돌아가는지 보면서 눌러 봐요.',
      special: ['🦀 영점·옆으로 가기', [ZERO('OUT 4·5·6'), ['1', '<b>F2</b>·<b>F4</b>로 <b>옆으로</b> 움직여 봐요.'], ['2', '선이 <b>바퀴에 걸리지 않게</b> 정리해요.']]] });
    m6('met55', { motor: 'DC모터 <b>2개씩</b> → ' + M1 + DCK + '<br>레이저 모듈 → <b>OUT 1</b>' + SVK, servo: '4, OUT 5(발사), OUT 6(각도, 양축서보모터)' + SVK, moves: [...WAY, ['발사 각도', 'F1'], ['발사 각도', 'F3'], ['발사', 'F2'], ['발사', 'F4'], ['레이저 켜기·끄기', 'R'], ...UF], warn: '사람이나 동물을 향해 절대 발사하지 않아요. 레이저를 눈에 비추지 않아요.',
      special: ['🎯 영점·2연발 발사', [ZERO('OUT 4·5·6'), ['1', '<b>R</b>로 레이저를 켜고 목표를 비춰요.'], ['2', '<b>F1</b>·<b>F3</b>으로 각도를 맞춰요.'], ['3', '<b>F2</b>·<b>F4</b>로 <b>한 발씩</b> 발사해요.']]] });
    m6('met56', { motor: '모선: DC모터 <b>2개씩</b> → ' + M1 + DCK + '<br>리모컨 수신부 → <b>INPUT R</b>', servo: '4(모선, 양축서보모터)' + SVK, moves: [...WAY, ['경사판 움직이기', 'F1'], ['경사판 움직이기', 'F3'], ['조금씩 회전', 'F2'], ['조금씩 회전', 'F4'], ...UF],
      special: ['🚀 모선과 탐사선', [ZERO('OUT 4'), ['1', '모선과 탐사선의 <b>리모컨 채널</b>을 다르게 맞춰요.'], ['2', '채널을 바꿔 가며 <b>번갈아</b> 조종해요.'], ['3', '탐사선을 모선에 <b>태워</b> 봐요.']]] }); }
  // 메타 '리모컨 설정방법' = 번호 정하기(사용자 2026-12-23). 연결방법과 따로 두고, 아이들이 보게 짧게.
  // 큐보도 리모컨이 같아 같은 창을 쓴다(사용자 2026-12-23). 연결 방식도 같다(cPair).
  // 프로보 테크닉: 보드에 모드 LED 가 없어 켜는 순서와 로봇 동작을 '동작방법' 버튼으로 보인다(사용자 2026-12-24, 교재 1권 15쪽). 그림 = 보드의 R·전원·S 버튼.
  const ptButtons = '<svg viewBox="0 0 180 66" width="180" height="66"><rect width="180" height="66" rx="8" fill="#e4e8ea"/>'
    + [[30, 'R', '#16171a', '리셋'], [90, '', '#e0182d', '① 전원'], [150, 'S', '#1d7fe0', '② 시작']].map(([x, t, c, n]) => `<rect x="${x - 17}" y="8" width="34" height="30" rx="7" fill="#fff" stroke="${c}" stroke-width="${c === '#16171a' ? 2 : 4}"/><text x="${x}" y="29" font-size="17" font-weight="700" text-anchor="middle">${t}</text><text x="${x}" y="57" font-size="12" font-weight="700" fill="${c}" text-anchor="middle">${n}</text>`).join('') + '<path d="M84 17 A9 9 0 1 0 96 17 M90 13 L90 23" fill="none" stroke="#16171a" stroke-width="3" stroke-linecap="round"/></svg>';
  DRIVE['prt-1-prt01'] = { tabs: [['mode', '🚦 동작방법'], ['fix', '🛠 동작을 안해요']], page: { fix: () => '<div style="font-size:12px;color:#555;margin-top:6px;">위에서부터 하나씩 확인해요.</div>'
    + [['전원 버튼을 눌렀나요?', '전원 버튼을 눌러 로봇을 켜요.'], ['시작 버튼 S를 눌렀나요?', "'도' 소리가 날 때까지 <b>2번</b> 눌러요."], ['건전지는 괜찮나요?', '<b>새 건전지로 바꿔 보는 게 가장 정확해요.</b><br>배터리 케이스의 AA를 + − 방향에 맞춰 넣어요.'], ['선을 뺐다가 다시 꽂아 봐요', '전원선(<b>PW</b>)과 3핀 케이블(<b>B1</b>)을 뺐다가 다시 꽂아요.']]
      .map(([q, a]) => `<label style="display:flex;gap:8px;padding:6px 0;border-top:1px solid #eee;align-items:flex-start;"><input type="checkbox" style="width:18px;height:18px;flex:none;margin:1px 0 0;"><span><b>${q}</b><br><span style="font-size:13px;color:#444;">${a}</span></span></label>`).join('')
    + '<div style="margin-top:6px;">그래도 안 되면 <b>선생님</b>께 말해요.</div>',
    mode: () => '<div style="margin-top:8px;">' + ptButtons + '</div>'
    + pairSteps([['1', '<b>전원 버튼</b>(빨강)을 눌러 로봇을 켜요.'], ['2', '<b>시작 버튼 S</b>(파랑)를 <b>\'도\' 소리</b>가 날 때까지 <b>2번</b> 눌러요.'], ['▶', '새요가 <b>노래</b>하면서 코(파랑 LED)가 <b>깜박</b>여요.']])
    + '<div style="margin-top:6px;font-size:13px;color:#555;">껐다가 다시 켜면 마지막 프로그램을 기억해서 S를 1번만 눌러도 돼요.</div>' } };
  // 에어크래프트(교재 1권 28쪽): 시작 3번('레'). 모터 M1 = 아래(바퀴), M2 = 위(프로펠러).
  const ptChecks = (rows) => '<div style="font-size:12px;color:#555;margin-top:6px;">위에서부터 하나씩 확인해요.</div>'
    + rows.map(([q, a]) => `<label style="display:flex;gap:8px;padding:6px 0;border-top:1px solid #eee;align-items:flex-start;"><input type="checkbox" style="width:18px;height:18px;flex:none;margin:1px 0 0;"><span><b>${q}</b><br><span style="font-size:13px;color:#444;">${a}</span></span></label>`).join('')
    + '<div style="margin-top:6px;">그래도 안 되면 <b>선생님</b>께 말해요.</div>';
  DRIVE['prt-1-prt02'] = { tabs: [['mode', '🚦 동작방법'], ['fix', '🛠 동작을 안해요'], ['wrong', '🔄 바른 동작을 안해요']], page: {
    mode: () => '<div style="margin-top:8px;">' + ptButtons + '</div>'
    + pairSteps([['1', '<b>전원 버튼</b>(빨강)을 눌러 로봇을 켜요.'], ['2', '<b>시작 버튼 S</b>(파랑)를 <b>\'레\' 소리</b>가 날 때까지 <b>3번</b> 눌러요.'], ['▶', '<b>프로펠러</b>가 돌면서 에어크래프트가 움직여요.']])
    + '<div style="margin-top:6px;font-size:13px;color:#555;">껐다가 다시 켜면 마지막 프로그램을 기억해서 S를 1번만 눌러도 돼요.</div>',
    fix: () => ptChecks([["전원 버튼을 눌렀나요?", "전원 버튼을 눌러 로봇을 켜요."], ["시작 버튼 S를 눌렀나요?", "'레' 소리가 날 때까지 <b>3번</b> 눌러요."], ["건전지는 괜찮나요?", "<b>새 건전지로 바꿔 보는 게 가장 정확해요.</b><br>배터리 케이스의 AA를 + − 방향에 맞춰 넣어요."], ["선을 뺐다가 다시 꽂아 봐요", "전원선(<b>PW</b>)과 모터선(<b>M1</b>·<b>M2</b>)을 뺐다가 다시 꽂아요."]]),
    wrong: () => ptChecks([["시작 버튼 S를 <b>3번</b> 눌렀나요?", "'레' 소리가 나는 프로그램이 맞는지 확인해요. 전원을 껐다 켰으면 1번만 눌러요."], ["모터 케이블을 맞게 꽂았나요?", "아래(바퀴) 모터는 <b>M1</b>, 위(프로펠러) 모터는 <b>M2</b>예요."], ["조립이 책과 같나요?", "모터·바퀴·프로펠러 볼트가 풀리지 않았는지 확인해요."]]) } };
  const setPage = () => '<div style="margin-top:8px;font-weight:700;">번호 누르고 <b>OK</b></div>'
    + pairSteps([['', '예) <b>3</b> → <b>OK</b>' + mtRow(mtRemote(['3', 'OK']).replace('width="108" height="65"', 'width="100%"'))], ['', '예) <b>A + 3</b> 함께 → <b>OK</b>' + mtRow(mtRemote(['A', '3', 'OK']).replace('width="108" height="65"', 'width="100%"'))]])
    + '<div style="margin-top:6px;font-weight:700;color:#C0261C;">두 번 깜빡이고 꺼지면 완료!</div>';
  Object.keys(DRIVE).filter((k) => /^(cubo|met)-/.test(k) && DRIVE[k].tabs.some((t) => t[0] === 'pair')).forEach((k) => { DRIVE[k].tabs.splice(1, 0, ['set', '⚙ 리모컨 설정방법']); DRIVE[k].page.set = DRIVE[k].noRemote ? DRIVE[k].page.pair : setPage; });
  // 발칸포 발사방법(교재 4권 80쪽 '작동방법', 사용자 2026-12-29 "발사방법이 안보이네")
  { const d = DRIVE['cubo-4-vulcan'];
    d.tabs.splice(d.tabs.findIndex((t) => t[0] === 'special') + 1, 0, ['shoot', '🎯 발사방법']);
    d.page.shoot = () => cHead('🎯 발사방법') + pairSteps([['1', '<b>발사체</b>를 먼저 장전해요(발사체 장전방법).'], ['2', '<b>POWER</b>를 눌러 전원을 켜요.'], ['3', '<b>MODE</b>를 눌러 <b>7번</b> 모드(2번 + 3번 불)를 골라요.'], ['4', '<b>START</b>를 눌러요.'], ['▶', '<b>터치센서</b>를 누르면 발사돼요!']])
      + '<div style="margin-top:6px;font-size:13px;">친구들과 <b>타깃 맞히기</b> 게임을 해 봐요.</div><div style="margin-top:6px;color:#C0261C;font-weight:700;">⚠ 사람이나 동물을 향해 절대 발사하지 않아요.</div>'; }
  // 작품마다의 특이사항 버튼(사용자 2026-12-28). 큐보 4권 9차시 장갑차 = 고무밴드 장전방법(교재 89쪽 그대로)
  { const d = DRIVE['cubo-4-apc'];
    // 톱니판(교재 89쪽의 톱니 20개·구멍·긴 홈·▼·번호) + 오른쪽 포신. 고무줄은 포신 앞끝에서 톱니판까지 길게(사용자 2026-12-28)
    const gear = (n) => '<svg viewBox="-305 -305 1220 610" style="display:block;width:100%;">'
      + '<rect x="200" y="-55" width="690" height="190" fill="#2b2b2b"/><rect x="200" y="-55" width="690" height="34" fill="#C9CCD1"/><rect x="500" y="45" width="330" height="44" fill="#D32F2F"/>'
      + Array.from({ length: 14 }, (_, i) => [8, 108].map((y) => `<circle cx="${280 + i * 44}" cy="${y}" r="12" fill="#fff"/>`).join('') + `<circle cx="${280 + i * 44}" cy="-38" r="10" fill="#555"/>`).join('')
      + Array.from({ length: 20 }, (_, i) => `<path d="M-34 -235 L-27 -288 Q-26 -296 -18 -296 L18 -296 Q26 -296 27 -288 L34 -235 Z" fill="#232323" transform="rotate(${i * 18})"/>`).join('') + '<circle r="248" fill="#232323"/>'
      + [[-42, -172], [0, -172], [42, -172], [-42, -85], [0, -85], [42, -85], [-86, 0], [0, 0], [85, 0], [-42, 83], [0, 83], [42, 83], [-42, 164], [0, 164], [42, 164], [-172, -42], [-172, 0], [-172, 42], [170, -42], [170, 0], [170, 42]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="13" fill="#fff"/>`).join('')
      + '<rect x="-47" y="-48" width="94" height="14" fill="#fff"/><rect x="-47" y="33" width="94" height="14" fill="#fff"/><path d="M-13 -283 L13 -283 L0 -259 Z" fill="#FFE234"/>'
      + [1, 2, 3].slice(n - 1).map((k) => `<text transform="rotate(${-72 + 18 * k}) translate(0 -252)" font-size="40" font-weight="700" text-anchor="middle" style="fill:#FFE234">${k}</text>`).join('')
      + [-122, -172, -218].slice(0, n).map((y) => { const x = Math.round(Math.sqrt(262 * 262 - y * y)); return `<polyline points="${-x},${y} ${x},${y} 895,-52" fill="none" stroke="#B9803F" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>`; }).join('') + '</svg>';
    d.tabs.push(['band', '🪢 고무밴드 장전방법']);
    d.page.band = () => cHead('장전 준비') + pairSteps([['1', '메인보드 <b>전원</b>을 켜요.'], ['2', '<b>8번 모드</b>를 고른 다음 <b>START</b>를 눌러요.'], ['3', '리모컨의 <b>R</b>을 <b>한 번</b> 눌러요.<br>서보모터가 장전 위치로 돌아가요.<br>' + cRemote('R')], ['4', '순서대로 고무밴드를 걸어요.']])
      + [1, 2, 3].map((n) => `<div style="padding:5px 0;border-top:1px solid #eee;"><b>${n}발 장전</b>${gear(n)}</div>`).join('')
      + '<div style="margin-top:6px;font-weight:700;">원하는 곳을 조준한 다음 리모컨의 <b>R</b>을 누르면 발사돼요.</div>'
      + '<div style="margin-top:6px;color:#C0261C;font-weight:700;">⚠ 사람이나 동물을 향해 절대 발사하지 않아요.</div>';
  }
  // 큐보 4권 11차시 캐논 = 탁구공 장전·발사방법(교재 113쪽 글 순서 그대로)
  { const d = DRIVE['cubo-4-cannon'];
    d.tabs.push(['ball', '🏓 탁구공 장전·발사방법']);
    d.page.ball = () => cHead('발사 순서') + pairSteps([['1', '메인보드 <b>전원</b>을 켜요.'], ['2', '<b>10번 모드</b>를 고른 다음 <b>START</b>를 눌러요.'], ['3', '<b>탁구공</b>을 장전해요.<br>앞쪽 두 바퀴 사이에 올려요.'], ['4', '<b>손잡이</b>(양옆 막대)를 <b>아래로</b> 내리면 발사돼요.']])
      + '<div style="margin-top:6px;color:#C0261C;font-weight:700;">⚠ 사람이나 동물을 향해 절대 발사하지 않아요.</div>';
  }
  const TAB_ORDER = ['mode', 'set', 'pair', 'move', 'band', 'ball', 'fix', 'wrong', 'up']; Object.values(DRIVE).forEach((d) => d.tabs && d.tabs.sort((a, b) => TAB_ORDER.indexOf(a[0]) - TAB_ORDER.indexOf(b[0])));   // 모든 작품 같은 순서
  function openDrive(tab) {
    const end = document.querySelector('#asmSteps button[data-step="' + last() + '"]'); if (end && step !== last()) end.click();
    closeDrive();
    const cv = $('sceneCanvas'), d = DRIVE[def.id]; if (!cv || !d) return; const host = cv.parentElement;
    if (getComputedStyle(host).position === 'static') host.style.position = 'relative';
    const o = document.createElement('div'); o.id = 'asmDrive'; o.dataset.asm = def.id;
    o.style.cssText = 'position:absolute;top:8px;right:8px;max-height:calc(100% - 16px);width:' + (tab === 'band' ? 'min(460px,85%)' : 'min(300px,70%)') + ';overflow:auto;z-index:60;background:#fff;color:#111;border:2px solid #FF6B3D;border-radius:12px;padding:10px 12px;font-size:14px;line-height:1.45;';
    const head = (s) => `<div style="margin-top:8px;font-weight:700;">${s}</div>`;
    const page = d.page || {
      wrong: () => cWrong('왼쪽 <b>가운데 빨간 불</b>(리모컨 모드)이어야 해요. 아니면 <b>모드 설정방법</b>대로 해요.', '왼쪽 모터선 → <b>L-M</b>, 오른쪽 모터선 → <b>R-M</b>'),
      move: () => '<div style="font-size:12px;color:#555;margin-top:6px;">빨간 동그라미 버튼을 눌러요.</div>'
        + d.moves.map(([a, n, on]) => `<div style="display:flex;align-items:center;gap:8px;padding:6px 0;border-top:1px solid #eee;"><span style="font-size:24px;width:26px;text-align:center;color:#1488D8;">${a}</span><span style="flex:1;font-weight:700;">${n}</span>${driveRemote(on.split(' '))}</div>`).join(''),
      pair: () => head('리모컨 번호 정하기')
        + pairSteps([['1', '<b>ID</b>를 3초 눌러요. 가운데 초록 불이 켜져요.', pairRemote('id')], ['2', '<b>↻</b>를 여러 번 눌러 번호를 골라요.', pairRemote('c')], ['3', '<b>↻</b>를 한 번 눌러 번호를 확인해요.', pairRemote('c')]])
        + head('메인보드에 저장하기')
        + pairSteps([['1', '메인보드 <b>전원 스위치</b>를 켜요.'], ['2', '<b>SELECT</b>를 눌러 <b>맨 아래 빨간 불</b>만 켜요.'], ['3', '<b>ENTER</b>를 눌러요.'], ['4', '리모컨 <b>6번</b> 키를 눌러요. 메인보드가 다시 켜져요.', pairRemote('6')], ['끝', '<b>리모컨 모드</b>로 켜지면 연결 완료!']]),
      fix: () => '<div style="font-size:12px;color:#555;margin-top:6px;">위에서부터 하나씩 확인해요.</div>'
        + [['전원 스위치를 켰나요?', '메인보드에 불이 들어와야 해요.'], ['메인보드 건전지 용량은?', '용량을 재 보는 것도 좋지만,<br><b>새 건전지로 바꿔 보는 게 가장 정확해요.</b><br>건전지 케이스의 AA를 + − 방향에 맞춰 넣어요.<br><b>로봇이 느려지거나 LED 불빛이 흐리면</b> 닳은 거예요.'], ['선을 뺐다가 다시 꽂아 봐요', '눈으로 확인하는 것도 좋지만,<br><b>뺐다가 다시 꽂는 게 가장 정확해요.</b><br>선은 두 가지예요.<br>① <b>전원 케이블</b>: 건전지 케이스 → 메인보드<br>② <b>모터 케이블</b>: 왼쪽 L-M, 오른쪽 R-M'], ['리모컨 건전지 용량은?', '용량을 재 보는 것도 좋지만,<br><b>새 건전지로 바꿔 보는 게 가장 정확해요.</b><br>뒷면의 AA 2개를 함께 바꿔요.<br><b>리모컨 LED 불빛이 흐리면</b> 닳은 거예요.'], ['리모컨을 새로 연결해 봐요', '<b>새로 연결하는 게 가장 정확해요.</b><br>① 리모컨 <b>ID</b>를 3초 눌러요.<br>② <b>↻</b>를 눌러 번호를 골라요.<br>③ 메인보드 <b>SELECT</b>로 맨 아래 빨간 불을 켜고 <b>ENTER</b><br>④ 리모컨 <b>6번</b> 키를 눌러요.<br>메인보드가 <b>리모컨 모드</b>로 다시 켜지면 끝!']]
          .map(([q, a]) => `<label style="display:flex;gap:8px;padding:6px 0;border-top:1px solid #eee;align-items:flex-start;"><input type="checkbox" style="width:18px;height:18px;flex:none;margin:1px 0 0;"><span><b>${q}</b><br><span style="font-size:13px;color:#444;">${a}</span></span></label>`).join('')
        + '<div style="margin-top:6px;">그래도 안 되면 <b>선생님</b>께 말해요.</div>',
      mode: () => head(d.mode) + `<div style="display:flex;gap:6px;align-items:center;">${driveBoard()}<div>${d.led}</div></div><div>${d.wire}</div>`
        + head('누르는 순서')
        + pairSteps([['1', '메인보드 <b>전원 스위치</b>를 켜요.'], ['2', '<b>SELECT</b>를 눌러 왼쪽 <b>가운데 빨간 불</b>만 켜요.'], ['3', '<b>ENTER</b>를 눌러요. 리모컨 모드가 돼요.']]),
    };
    o.innerHTML = '<button type="button" class="ghost" style="float:right;padding:2px 8px;">닫기</button><b style="font-size:17px;">' + (d.tabs || DRIVE_TABS).find((x) => x[0] === tab)[1] + '</b>' + page[tab]();
    o.querySelector('button').onclick = closeDrive;
    host.appendChild(o);
  }

  // ───── 책 표시(step.bookMark = { type:'flip', label:'14 뒤집기' }) — 이 칸이 있는 번호에만 배지(왼쪽 위)·애니메이션이 나온다(없는 조립도는 그대로). type: flip·rotate(구현됨, rotate 는 돌아가는 부품을 분홍으로 표시하고 돌면서 들어온다)·twice·caution(배지 글자만).
  // 애니메이션(flip): 그 번호 moveMade 묶음을 앞 번호 자세에서 시작해 묶음 중심 기준으로 회전 보간(slerp)해 이번 번호 자세로 뒤집는다. 새 부품은 숨기고 화살표·고무줄도 끝날 때까지 숨긴다. 끝나면 다시 그려 정확한 자세로 맞춘다.
  let bmLast = 0, bmForce = false, bmSkip = false, bmRun = 0;
  const bookMarkOf = (n) => { const s = n >= 1 && n < last() ? def.steps[n - 1] : (def && n === last() && def.finalMark ? { bookMark: def.finalMark } : null); return s && s.bookMark && s.bookMark.type ? s.bookMark : null; };   // finalMark = 완성 화면의 분홍 글(+ img 그림)
  const qm = (a, c) => [a[3] * c[0] + a[0] * c[3] + a[1] * c[2] - a[2] * c[1], a[3] * c[1] - a[0] * c[2] + a[1] * c[3] + a[2] * c[0], a[3] * c[2] + a[0] * c[1] - a[1] * c[0] + a[2] * c[3], a[3] * c[3] - a[0] * c[0] - a[1] * c[1] - a[2] * c[2]];
  const qv = (q, v) => { const t = qm(qm(q, [v[0], v[1], v[2], 0]), [-q[0], -q[1], -q[2], q[3]]); return [t[0], t[1], t[2]]; };
  // rotate(돌리기)·flip(뒤집기) 번호: 앞 번호 자세 대비 회전이 실제로 바뀐 부품의 목록 번호(제자리에 있는 부품은 moveMade 에 있어도 뺀다) — 분홍 표시·돌리는 묶음이 같은 기준을 쓴다. render 가 bmPrepare 로 자세를 바꾸기 전에 불러야 한다.
  function bmRotIdx(list) {
    const b = bridge(), st = def.steps[step - 1], mm = st && st.moveMade, out = [];
    if (step < 2 || !mm || !b.quat) return out;
    list.forEach((d, i) => {
      if (mm[d.key] === undefined) return;
      const ij = d.key.split(':').map(Number), pt = def.steps[ij[0] - 1] && def.steps[ij[0] - 1].parts[ij[1]]; if (!pt) return;
      const m0 = window.IVS_moveAt ? window.IVS_moveAt(pt, step - 1) : null, q0 = b.quat((m0 && m0.r) ? m0.r : (pt.r || [0, 0, 0])), q1 = d.quat;
      if (q1 && Math.abs(q0[0] * q1[0] + q0[1] * q1[1] + q0[2] * q1[2] + q0[3] * q1[3]) < 0.99999) out.push(i);
    });
    const inc = out.filter((i) => mm[list[i].key].noGuide); return inc.length ? inc : out;   // 뒤집는 덩어리(noGuide)가 있으면 그것만 — 같은 번호에 새로 끼우러 오는 부품(화살표 있는 것)은 자세가 달라도 함께 돌리지 않는다(사용자 2026-12-28 31번 바퀴)
  }
  // 돌리는 표시: 돌아가는 묶음(only 가 있으면 그 부품, 없으면 moveMade 전부)의 중심 위쪽에서 회전축 둘레를 도는 호의 점들. 축·각도는 bmPrepare 와 같은 방식(앞 번호 자세 대비 첫 부품의 회전)으로 구한다.
  function bmArrow(list, only) {
    const b = bridge(), st = def.steps[step - 1], mm = st && st.moveMade;
    if (step < 2 || !mm || !b.quat || !b.bookArrow) return null;
    const mv = [];
    list.forEach((d, i) => {
      if (mm[d.key] === undefined || (only && only.indexOf(i) < 0)) return;
      const ij = d.key.split(':').map(Number), pt = def.steps[ij[0] - 1] && def.steps[ij[0] - 1].parts[ij[1]]; if (!pt) return;
      const m0 = window.IVS_moveAt ? window.IVS_moveAt(pt, step - 1) : null;
      mv.push({ p: d.pos, q1: d.quat, q0: b.quat((m0 && m0.r) ? m0.r : (pt.r || [0, 0, 0])) });
    });
    if (!mv.length) return null;
    let R = qm(mv[0].q1, [-mv[0].q0[0], -mv[0].q0[1], -mv[0].q0[2], mv[0].q0[3]]); if (R[3] < 0) R = R.map((x) => -x);
    const sn = Math.sqrt(R[0] * R[0] + R[1] * R[1] + R[2] * R[2]); if (sn < 1e-6) return null;
    const ax = [R[0] / sn, R[1] / sn, R[2] / sn], n = mv.length, c = [0, 1, 2].map((k) => mv.reduce((a, o) => a + o.p[k], 0) / n);
    let ext = 0, top = 0; mv.forEach((o) => { const r = [0, 1, 2].map((k) => o.p[k] - c[k]), pr = r[0] * ax[0] + r[1] * ax[1] + r[2] * ax[2]; top = Math.max(top, pr); ext = Math.max(ext, Math.sqrt(Math.max(0, r[0] * r[0] + r[1] * r[1] + r[2] * r[2] - pr * pr))); });
    const rad = Math.max(25, Math.min(90, ext * 0.8)), C = [0, 1, 2].map((k) => c[k] + ax[k] * (top + 12));
    const t = Math.abs(ax[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];   // 축에 수직인 기준 두 방향 u, v = ax × u (오른손 방향 = 돌아가는 방향)
    let u = [ax[1] * t[2] - ax[2] * t[1], ax[2] * t[0] - ax[0] * t[2], ax[0] * t[1] - ax[1] * t[0]]; const ul = Math.hypot(u[0], u[1], u[2]); u = u.map((x) => x / ul);
    const v = [ax[1] * u[2] - ax[2] * u[1], ax[2] * u[0] - ax[0] * u[2], ax[0] * u[1] - ax[1] * u[0]], pts = [];
    for (let k = 0; k <= 24; k++) { const a = (k / 24) * Math.PI * 1.4 + 0.3; pts.push([0, 1, 2].map((q) => C[q] + rad * (Math.cos(a) * u[q] + Math.sin(a) * v[q]))); }
    return pts;
  }
  // push(밀어 넣기) 번호: moveMade 의 dir×hover 만큼 떨어진 결합 전 자리에서 제자리까지 곧게 밀려 들어간다. 돌려주는 것 = 움직이는 목록 번호와 이동량.
  function bmSlide(list) {
    const st = def.steps[step - 1], mm = st && st.moveMade, idx = []; let d = null;
    if (step < 2 || !mm) return null;
    list.forEach((o, i) => { const m = mm[o.key]; if (m === undefined || !m.hover || !m.dir) return; idx.push(i); if (!d) d = m.dir.map((x) => -x * m.hover); });
    return idx.length ? { idx, d } : null;
  }
  // 밀어 넣는 표시: 묶음 위에 미는 방향의 곧은 분홍 화살표
  function bmPushArrow(list, sl) {
    if (!sl) return null;
    const n = sl.idx.length, c = [0, 1, 2].map((k) => sl.idx.reduce((a, i) => a + list[i].pos[k], 0) / n), top = Math.max(...sl.idx.map((i) => list[i].pos[1])) + 45;
    const len = Math.hypot(sl.d[0], sl.d[1], sl.d[2]), u = sl.d.map((x) => x / len), h = Math.max(40, Math.min(70, len * 0.6));
    return [-h, -h / 3, h / 3, h].map((t) => [c[0] + u[0] * t, top + u[1] * t, c[2] + u[2] * t]);
  }
  function bmPrepare(list, only) {
    const b = bridge(), st = def.steps[step - 1], mm = st && st.moveMade;
    if (step < 2 || !mm || !b.quat || !b.hinge || !b.moveParts || !b.setVisible) return null;
    const lf = (def.lift && Number(def.lift[step])) || 0, mv = [], hide = [];
    list.forEach((d, i) => {
      if (mm[d.key] === undefined) { if (d.isNew) hide.push(i); return; }
      if (only && only.indexOf(i) < 0) return;   // rotate: 회전이 안 바뀐 부품은 돌리지 않는다
      const ij = d.key.split(':').map(Number), pt = def.steps[ij[0] - 1] && def.steps[ij[0] - 1].parts[ij[1]]; if (!pt) return;
      const m0 = window.IVS_moveAt ? window.IVS_moveAt(pt, step - 1) : null;   // 앞 번호 모습 = 앞 번호까지 가장 마지막 이동
      const p0 = m0 ? (m0.p || add(pt.p, m0.by || [0, 0, 0], 1)) : pt.p, r0 = (m0 && m0.r) ? m0.r : (pt.r || [0, 0, 0]);
      mv.push({ i, p0: [p0[0], p0[1] + lf, p0[2]], r0, p1: d.pos.slice(), q1: d.quat });
    });
    if (!mv.length) return null;
    const qs = b.quat(mv[0].r0); let R = qm(mv[0].q1, [-qs[0], -qs[1], -qs[2], qs[3]]); if (R[3] < 0) R = R.map((x) => -x);
    const sn = Math.sqrt(R[0] * R[0] + R[1] * R[1] + R[2] * R[2]); if (sn < 1e-6) return null;   // 돌아간 게 없으면 애니메이션 없음
    const ax = [R[0] / sn, R[1] / sn, R[2] / sn], th = 2 * Math.atan2(sn, R[3]);
    const n0 = mv.length, c0 = [0, 1, 2].map((k) => mv.reduce((a, o) => a + o.p0[k], 0) / n0);
    const t = [0, 1, 2].map((k) => mv[0].p1[k] - qv(R, mv[0].p0)[k]), cr = qv(R, c0), c1 = [cr[0] + t[0], cr[1] + t[1], cr[2] + t[2]];   // 묶음 중심이 가는 자리(딱딱한 이동이므로 모든 부품이 같이 맞는다)
    mv.forEach((o) => { const d = list[o.i]; d.pos = o.p0; d.rot = o.r0.slice(); d.quat = b.quat(o.r0); });
    return { idx: mv.map((o) => o.i), hide, ax, th, c0, c1, myStep: step };
  }
  function bmPlay(pl) {
    const b = bridge(), my = bmRun, ease = (k) => (k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2);
    b.setVisible(pl.hide, false);
    if (pl.lines) {   // 줄(bands)의 slide: 케이블 끝이 연장핀에 끼워지는 모습 — 밀려 들어가 끼운 모습으로 남는다(사용자 2026-12-28)
      const s0 = performance.now() + 500;
      const at = (e) => b.bands(pl.lines.map((l) => (l.slide ? Object.assign({}, l, { pts: l.pts.map((q) => q.map((x, i) => x + l.slide[i] * e)) }) : l)));
      const h = (now) => {
        if (my !== bmRun || step !== pl.myStep) return;
        at(ease(Math.max(0, Math.min(1, (now - s0) / 1800))));
        if (now - s0 < 1800) requestAnimationFrame(h);
      };
      requestAnimationFrame(h);
      return;
    }
    if (pl.d) {   // push: 곧게 밀어 넣고 잠깐 보여 준 뒤 책 그림 모습(결합 전)으로 돌아간다
      const s0 = performance.now() + 500; let p0 = 0;
      const g = (now) => {
        if (my !== bmRun || step !== pl.myStep) return;
        const k = Math.max(0, Math.min(1, (now - s0) / 1800)), e = ease(k);
        if (e > p0) { b.moveParts(pl.idx, pl.d.map((x) => x * (e - p0))); p0 = e; }
        if (now - s0 < 2800) requestAnimationFrame(g); else { bmSkip = true; try { render(); } finally { bmSkip = false; } }
      };
      requestAnimationFrame(g);
      return;
    }
    const t0 = performance.now() + 400, DUR = 1500; let e0 = 0, cc = pl.c0.slice();
    const f = (now) => {
      if (my !== bmRun || step !== pl.myStep) return;
      const k = Math.max(0, Math.min(1, (now - t0) / DUR)), e = ease(k);
      if (e > e0) { b.hinge(pl.idx, cc, pl.ax, pl.th * (e - e0)); const nc = [0, 1, 2].map((q) => pl.c0[q] + (pl.c1[q] - pl.c0[q]) * e); b.moveParts(pl.idx, [nc[0] - cc[0], nc[1] - cc[1], nc[2] - cc[2]]); cc = nc; e0 = e; }
      if (k < 1) requestAnimationFrame(f); else { bmSkip = true; try { render(); } finally { bmSkip = false; } }
    };
    requestAnimationFrame(f);
  }
  function paintBookMark(bm) {
    const host = document.querySelector('.side-cards'); if (!host) return;
    let el = $('asmBookMark'), nt = $('asmBookNote');
    if (nt) nt.remove();
    if (!bm) { if (el) el.style.display = 'none'; return; }
    if (!el) { el = document.createElement('div'); el.id = 'asmBookMark'; host.insertBefore(el, host.firstChild); }
    el.style.cssText = 'display:flex; align-items:center; gap:8px; align-self:flex-start; padding:6px 12px 6px 8px; background:#fdf2f8; border:2px solid #ec4899; border-radius:12px; box-shadow:0 2px 8px rgba(236,72,153,.25); font-size:15px; font-weight:800; color:#be185d; pointer-events:auto;';
    const icon = bm.type === 'caution' ? '<span style="font-size:22px">⚠️</span>' : '<svg width="30" height="30" viewBox="0 0 30 30" aria-hidden="true"><path d="M5 23 C3 11 13 4 23 8" fill="none" stroke="#ec4899" stroke-width="3.2" stroke-linecap="round"/><path d="M18 2.5 L26.5 8.5 L17.5 13 Z" fill="#ec4899"/></svg>';
    el.innerHTML = (bm.type === 'push' ? '<span style="font-size:22px">➡️</span>' : icon) + '<span></span>' + ((bm.type === 'flip' || bm.type === 'rotate' || bm.type === 'push' || bandsAt(step).some((l) => l.slide)) ? '<button type="button" id="asmBookMarkReplay" style="margin-left:4px; padding:3px 9px; font-size:12px; font-weight:700; border-radius:999px; border:1px solid #ec4899; background:#fff; color:#be185d; cursor:pointer;">▶ 다시 보기</button>' : '');
    const lines = (t) => String(t || '').replace(/\s*(?=※)/g, '\n').trim();   // ※ 문구는 하나에 한 줄
    const lb = el.querySelector('span:empty'); lb.style.whiteSpace = 'pre-line'; lb.textContent = lines(bm.label);
    if (bm.modes) { const bar = document.createElement('div'); bar.title = '모드 ' + bm.modes.join('+') + '번'; bar.style.cssText = 'display:flex;gap:6px;padding:6px 8px;border-radius:8px;background:#5b5f66;'; [1, 2, 3, 4].forEach((n) => { const c = document.createElement('i'); c.style.cssText = 'width:16px;height:9px;background:' + (bm.modes.includes(n) ? '#29a9e0' : '#8a8d91') + ';'; bar.appendChild(c); }); el.appendChild(bar); }   // 메인보드 모드칸 모습
    if (bm.leds) { // 스카이로보 메인보드 모드 표시(책 그림 모양): 왼쪽 빨강 4·2·1, 오른쪽 연두 4·2·1 — 켜지는 것만 선명, 아래는 연결하는 모터 단자
      el.style.flexWrap = 'wrap'; el.style.maxWidth = '300px';
      const dot = (c) => { const on = bm.leds.includes(c); return '<i data-led="' + c + '"' + (on ? ' data-on="1"' : '') + ' style="display:inline-block;width:14px;height:14px;border-radius:50%;background:' + (c[0] === 'R' ? (on ? '#ff1f2d' : '#6b3436') : (on ? '#7ed321' : '#4a5e36')) + (on ? ';box-shadow:0 0 6px 2px ' + (c[0] === 'R' ? '#ff6b73' : '#b6f26b') : '') + ';"></i>'; };
      const panel = document.createElement('div'); panel.title = '켜지는 LED: ' + bm.leds.map((c) => (c[0] === 'R' ? '빨강 ' : '연두 ') + c.slice(1)).join(', ');
      panel.style.cssText = 'display:grid;grid-template-columns:14px 10px 40px 10px 14px;gap:5px 6px;align-items:center;justify-items:center;padding:8px 10px;border-radius:8px;background:#1c1d20;color:#dcdee3;font-size:11px;';
      panel.innerHTML = [4, 2, 1].map((n) => dot('R' + n) + '<span>' + n + '</span><span></span><span>' + n + '</span>' + dot('G' + n)).join('');
      el.appendChild(panel);
      (bm.ports || []).forEach((t) => { const c = document.createElement('span'); c.textContent = t; c.style.cssText = 'padding:2px 8px;border:2px solid #e0182d;border-radius:6px;background:#fff;color:#111;font-size:13px;'; el.appendChild(c); });
    }
    if (bm.img) { el.style.flexWrap = 'wrap'; el.style.maxWidth = '300px'; const im = document.createElement('img'); im.src = bm.img; im.alt = '리모컨 조작'; im.style.cssText = 'display:block;width:100%;max-width:300px;border-radius:8px;'; el.appendChild(im); }
    const rb = $('asmBookMarkReplay'); if (rb) rb.onclick = () => { bmForce = true; render(); };
    if (bm.note) { nt = document.createElement('div'); nt.id = 'asmBookNote'; nt.style.cssText = el.style.cssText; nt.innerHTML = '<span style="font-size:22px">⚠️</span><span></span>'; nt.lastChild.style.whiteSpace = 'pre-line'; nt.lastChild.textContent = lines(bm.note); el.after(nt); }   // 책 표시 배지와 따로 띄우는 안내 배지(사용자 2026-12-22)
  }

  // 차시 영상 — 저장 자리는 ivs_assembly_cams 의 9001 번 칸(9000 = 발사 기본값)
  const ytId = (u) => { const m = String(u || '').match(/(?:youtu\.be\/|[?&]v=|\/shorts\/|\/embed\/|\/live\/)([\w-]{11})/); return m ? m[1] : ''; };
  async function askVideoLink(id, now) {
    const u = await new Promise((done) => {   // window.prompt 는 앱 안 브라우저에서 안 열려서 화면 안 입력칸을 쓴다
      const w = document.createElement('div'); w.id = 'asmLinkBox';
      w.style.cssText = 'position:fixed;inset:0;z-index:10001;background:rgba(0,0,0,.6);display:flex;align-items:center;justify-content:center;';
      w.innerHTML = '<form style="background:#fff;border-radius:12px;padding:18px;width:min(92vw,460px);display:flex;flex-direction:column;gap:10px;"><b>유튜브 영상 링크를 붙여 넣어 주세요.</b><input type="url" style="padding:8px;border:1px solid #cbd5e1;border-radius:8px;"><div style="display:flex;gap:8px;justify-content:flex-end;"><button type="button" class="ghost">취소</button><button type="submit" class="ghost">저장</button></div></form>';
      const inp = w.querySelector('input'), end = (v) => { w.remove(); done(v); };
      inp.value = now || '';
      w.querySelector('form').onsubmit = (e) => { e.preventDefault(); end(inp.value); };
      w.querySelector('button[type=button]').onclick = () => end(null);
      document.body.appendChild(w); inp.focus();
    });
    if (u === null) return '';
    if (!ytId(u)) { bridge().status('유튜브 영상 링크가 아니에요.', 'warn'); return ''; }
    try { await bridge().camStore.save(id, 9001, { youtube: u.trim() }); } catch (e) { bridge().status('저장에 실패했어요: ' + e.message, 'warn'); return ''; }
    return u.trim();
  }
  // 영상보기는 항상 보인다. 링크가 없으면 눌렀을 때 '준비중'(사용자 2026-12-23)
  function paintVideoBtn() { const c = $('asmVideoBtn'); if (c) c.hidden = false; }
  async function openVideo() {
    if (!lessonCtx || !bridge().camStore) return;
    // 조립도가 없는 차시의 영상 링크는 차시 열쇠로 저장한다
    const id = def ? def.id : 'video:' + lessonCtx.cat + ':' + lessonCtx.volume + ':' + lessonCtx.session, m = await bridge().camStore.load(id), url = (m && m[9001] && m[9001].youtube) || '';
    if (ytId(url)) return showVideo(id, url);
    showBox('data:text/html;charset=utf-8,' + encodeURIComponent('<body style="margin:0;height:100vh;display:flex;align-items:center;justify-content:center;font:700 32px sans-serif;color:#334155">🎬 영상 준비중이에요</body>'),
      isAdm() ? ['링크 넣기', async () => { const u = await askVideoLink(id, ''); if (u) showVideo(id, u); }] : null, 'width:min(92vw,560px);height:240px;');
  }
  function showVideo(id, url) {
    showBox('https://www.youtube.com/embed/' + ytId(url) + '?autoplay=1&rel=0', isAdm() ? ['링크 바꾸기', async () => { const u = await askVideoLink(id, url); if (u) showVideo(id, u); }] : null);
  }
  // 화면 위 창(16:9) — 영상과 이론 슬라이드가 같이 쓴다
  function showBox(src, extra, size) {
    const old = $('asmVideoBox'); if (old) old.remove();
    const box = document.createElement('div'); box.id = 'asmVideoBox';
    box.style.cssText = 'position:fixed;inset:0;z-index:9999;background:rgba(0,0,0,.75);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;';
    const f = document.createElement('iframe');
    f.src = src; f.onload = () => f.focus();
    f.allow = 'autoplay; fullscreen; encrypted-media; picture-in-picture'; f.allowFullscreen = true;
    f.style.cssText = (size || 'width:min(92vw,960px);aspect-ratio:16/9;') + 'border:0;border-radius:10px;background:' + (size ? '#f4f6fb' : '#000') + ';';
    const bar = document.createElement('div'); bar.style.cssText = 'display:flex;gap:8px;';
    const mk = (t, fnc) => { const c = document.createElement('button'); c.type = 'button'; c.className = 'ghost'; c.textContent = t; c.style.background = '#fff'; c.onclick = fnc; bar.appendChild(c); };
    if (extra) mk(extra[0], extra[1]);
    mk('닫기', () => box.remove());
    box.addEventListener('click', (e) => { if (e.target === box) box.remove(); });
    box.append(f, bar); document.body.appendChild(box);
  }

  // 바닥 격자·좌표축 끄기 / 초록 배경은 완성에서만 보이고 완성에서만 적용된다(사용자 2026-12-22). 고른 값은 남아 다시 완성에 오면 적용.
  function viewChecks() {
    const fin = step >= last(), box = $('asmViewChecks'), ax = $('asmAxes'), gr = $('asmGreen'), cv = $('sceneCanvas'), b = bridge();
    if (box) box.style.display = fin ? 'flex' : 'none';
    if (b && b.axesUser) b.axesUser(!(fin && ax && ax.checked));
    if (cv) cv.style.background = fin && gr && gr.checked ? '#00ff00' : '';
  }

  function render() {
    viewChecks();
    if (step < last() || ($('asmDrive') && $('asmDrive').dataset.asm !== def.id)) closeDrive();   // 조종방법 패널은 완성에서만
    ['asmSpinL', 'asmSpinR', 'asmAd'].forEach((id) => { if ($(id)) $(id).hidden = step < last(); });   // 돌리기·광고 버튼은 완성에서만
    saveLast();
    const b = bridge();
    const { list, guides, missing, stored, storedThumb, storedSlot, storedSlots, storedThumbBy, storedTypes, targets, orders, pre, viewEff } = buildList(step);
    targets.pre = pre;   // preJoin: 같은 단계에서 먼저 일어나는 사전 결합(예: T축이 떠 있는 기어에 먼저 끼워진 뒤 한 덩어리로 내려온다)
    window.__asmStored = storedTypes; // design.html 의 사용 부품 목록이 읽는다
    { const sp = posesDB[step]; // ❄ 로 기록한 모습이 있으면 그 자리·자세로 보여 준다(제자리 target 은 그대로라 결합은 원래 자리로 된다)
      if (sp) list.forEach((d) => { const o = d.noFreeze ? null : sp[d.label]; if (o && Array.isArray(o.p)) { d.pos = o.p.slice(); { const lf = def.lift && Number(def.lift[step]); if (lf) d.pos[1] += lf; } /* 화면 전체를 띄우는 단계(def.lift)는 ❄ 기록 자리도 같이 띄운다(안 띄우면 기록된 부품만 아래에 남아 연결이 끊겨 보인다) */ if (Array.isArray(o.r)) d.rot = o.r.slice(); if (Array.isArray(o.q)) d.quat = o.q.slice(); } });
      lastLabels = list.map((d) => d.label); }
    // 다른 창고 화면을 보는 중에도 오른쪽 카드는 모든 창고의 내용을 그대로 보여 준다(화면에 그리는 것은 보는 창고뿐, 나머지 창고는 개수만 표시)
    const viewing0 = viewSlot !== null && viewSlot !== slotOfStep(step);
    let viewLabel = '', viewThumb = '';
    let storedP = stored, storedSlotP = storedSlot, storedSlotsP = storedSlots, storedThumbByP = storedThumbBy, kindsP = Object.keys(storedTypes || {}).length, ghostComps = [];
    if (viewing0) {
      const sv0 = viewSlot; viewSlot = null; let Rn, comps0 = []; try { Rn = buildList(step); comps0 = mateComponents(Rn.list); } finally { viewSlot = sv0; }
      storedP = {}; Object.keys(Rn.stored || {}).forEach((k) => { if ((Rn.storedSlots || {})[k] !== sv0) storedP[k] = Rn.stored[k]; });
      viewLabel = Object.keys(Rn.stored || {}).filter((k) => (Rn.storedSlots || {})[k] === sv0).join(', ');
      viewThumb = (Object.keys(Rn.stored || {}).filter((k) => (Rn.storedSlots || {})[k] === sv0).map((k) => (Rn.storedThumbBy || {})[k]).filter(Boolean))[0] || ''; // 보는 창고의 썸네일도 그대로
      storedSlotP = Rn.storedSlot; storedSlotsP = Rn.storedSlots; storedThumbByP = Rn.storedThumbBy; kindsP = Object.keys(Rn.storedTypes || {}).length;
      ghostComps = comps0.filter((g) => g.slot !== sv0).map((g) => ({ name: g.name, slot: g.slot, ghost: true, n: g.idx.length, idx: [] }));
    }
    renderStorage(storedP, storedThumb, kindsP, storedSlotP, storedSlotsP, storedThumbByP);
    pushSlotThumbs();
    if (b.setViewSlot) b.setViewSlot(viewSlot !== null && viewSlot !== slotOfStep(step) ? viewSlot : null, viewLabel, viewThumb);
    bmRun++; const bm = bookMarkOf(step), bmGo = !!bm && !bmSkip && (bmForce || bmLast !== step); bmForce = false; bmLast = bm ? step : 0;   // 책 표시(step.bookMark): 이 칸이 있는 번호에만 배지·애니메이션
    const bmRotList = bm && (bm.type === 'rotate' || bm.type === 'flip') ? bmRotIdx(list) : [];
    const bmArrowPts = bm && (bm.type === 'rotate' || bm.type === 'flip') ? bmArrow(list, bmRotList) : null;   // 돌리는 표시(곡선 화살표) — bmPrepare 가 자세를 바꾸기 전에 만든다(보이는 자리 = 지금 list 의 위치)
    const bmPush = bm && bm.type === 'push' ? bmSlide(list) : null;
    const bmPlan = bmPush && bmGo && !document.body.classList.contains('asm-playing') ? { idx: bmPush.idx, d: bmPush.d, hide: [], myStep: step } : bmGo && (bm.type === 'flip' || bm.type === 'rotate') ? bmPrepare(list, bmRotList) : null;   // rotate(돌리기)도 같은 보간 — 돌아가는 묶음 = 그 번호 moveMade, 축·각도는 앞 번호 자세와 이번 자세의 차이로 계산한다
    if (b.bookArrow) b.bookArrow(null);
    b.show(list.map(({ isNew, name, final, order, pre: _pre, together, rides, playDir, ...d }) => d), targets, orders, def.guideMode === 'mates' ? mateComponents(list).concat(ghostComps) : []);
    if (b.setViolations) { const V = (def.violations && def.violations[step]) || []; b.setViolations(V.map((v) => ({ type: v.type, msg: v.msg, waived: v.waived, idx: (v.keys || []).map((k) => list.findIndex((x) => x.key === k)).filter((i) => i >= 0) })).concat(bmPlan ? (window.__ivsToolMismatch = null, []) : toolMismatch(list, step))); }   // 뒤집기 애니메이션 중에는 부품 자세가 앞 번호(뒤집기 전)라 도구-화면 검사를 건너뛴다 — 끝나 다시 그릴 때(bmSkip) 정상 검사. 규칙 위반: 종류별 색·기호로 칠한다(build.py 가 def.violations 를 만든다)
    // 지금 단계에 보이는 부품(끼우기 직전 위치 포함)에 카메라를 맞춘다 — 처음부터 너무 멀리서 보이지 않게
    // 이번 단계에 끼우는 부품과 그 끼워지는 자리를 화면 가운데에 크게 보여준다(나머지 부품은 배경)
    const focus = list.filter((d) => d.isNew).map((d) => d.pos).concat(guides.filter((g) => g.to).map((g) => g.to)); // 맞물림 방식 안내는 좌표가 없다(연결점이 부품에 붙어 있다)
    const stc = (step > 0 && step < last()) ? def.steps[step - 1].cam : null; // cam.tight: 이번에 끼우는 부분만 크게(교재가 그 부분만 크게 그린 단계)
    { const axAt = stc && Array.isArray(stc.axes) ? stc.axes : null; const _axn = def.axisNames; const axNm = Array.isArray(_axn) ? (_axn.filter((a) => step >= (a.at || 1) && (!a.until || step <= a.until)).pop() || null) : (_axn && step >= (_axn.at || 1) ? _axn : null); const axKey = (axAt ? axAt.join(',') : '') + (axNm ? '|' + JSON.stringify(axNm) : ''); // cam.axes: 이 단계의 기준점(방향선 원점) · def.axisNames: 이 단계부터 축 이름을 바꿔 보인다(완성 사진 방향 기준)
      if (axKey !== lastAxKey) { lastAxKey = axKey; b.axes(true, axAt, axNm); } }
    const viewActive = viewSlot !== null && viewSlot !== slotOfStep(step); // 다른 창고 화면을 볼 땐 그 단계의 확대 설정을 쓰지 않고 보이는 부품 전체에 맞춘다
    const camFocus = !viewActive && stc && Array.isArray(stc.focus) && stc.focus.length ? stc.focus : null; // cam.focus: 부품이 없는 단계 등에서 이 점들을 화면 가운데에 크게(조립 프로그램이 지정)
    const axPt = stc && Array.isArray(stc.axes) ? stc.axes : [0, 0, 0]; // 바닥 기준선(방향선) 자리 — 카메라가 보는 범위에 항상 같이 들어오게 한다
    if (camFocus) b.frame(camFocus.concat([axPt]), camFocus.concat([axPt]));
    else if (def.centerAll && !viewActive && list.length) { const all = list.map((d) => d.pos); b.frame(all, all); }   // def.centerAll: 지금까지 조립한 부품 전체를 화면 가운데에(규칙 E11 ①, 사용자 지시 2026-11-08)
    else {
      const f0 = focus.length ? focus : list.map((d) => d.pos);
      b.frame(f0.concat(stc && stc.tight && !viewActive ? [axPt] : []), stc && stc.tight && !viewActive ? f0.concat([axPt]) : list.map((d) => d.pos));
    }
    if (stc && Array.isArray(stc.rings)) stc.rings.forEach((m) => { const p = m.slice(0, 3); guides.push({ from: p, to: p, dir: m.length > 5 ? m.slice(3, 6) : [0, 1, 0], idx: -1, ringOnly: true }); }); // cam.rings: 이 단계에 고정으로 칠할 결합 점(예: 받침 흰 판 구멍)
    if (step > 0 && step < last()) (def.steps[step - 1].extraGuides || []).forEach((x) => guides.push(x)); // step.extraGuides: 연결점이 없어 계산 못 하는 책 안내선(긴 홈 테두리, 서보축 선·링) — { path:[[x,y,z]…], closed, arrow, color }
    if (b.bookArrow && (bmArrowPts || bmPush)) b.bookArrow(bmArrowPts || bmPushArrow(list, bmPush));
    b.guides(bmPlan ? [] : guides);   // 책 표시 애니메이션 중에는 화살표·고무줄을 숨겼다가 끝나면 다시 그린다
    if (b.bands) b.bands(bmPlan ? [] : followBands(bandsAt(step), list));   // 고무줄 같은 규격 없는 줄(노란 곡선) — 만든 번호 이후 계속 보인다
    setupHinge(list, b);   // 팔 당기기 슬라이더(완성 화면에서)
    setupFire(list, b);   // 볼링머신 1번·2번 발사 버튼(완성 화면에서)
    // 앞 벽이 뒤쪽 끝에 있는 단계(flip)는 반대편에서 보여준다
    // view: 기본 각도에서 90도×view 만큼 돌려서 보기 / cam: {theta, phi}로 교재 그림과 같은 각도를 직접 지정
    const camStep = (viewActive && viewEff >= 1) ? viewEff : step; // 창고 화면 보기: 그 묶음이 마지막으로 만들어진 단계의 시점
    const st = (camStep > 0 && camStep < last()) ? def.steps[camStep - 1] : null;
    const view = (st && st.view) || 0;
    const th = st && st.cam ? st.cam.theta : (def.camera ? def.camera.theta : 0) + view * Math.PI / 2;
    const ph = st && st.cam ? st.cam.phi : (def.camera ? def.camera.phi : 1);
    const camKey = th.toFixed(3) + '|' + ph.toFixed(3);
    if (b.turn && def.camera) { b.turn(th, ph); lastCamKey = camKey; } // 단계를 열 때마다 그 단계의 시점으로 — 돌려 놓은 각도는 다음 단계로 넘어가지 않는다(사용자 지시 2026-10-03)
    // 돌리기 번호인데 돌아가는 부품(moveMade)이 없으면(책의 돌리기를 시점으로만 만든 번호) 앞 번호 시점에서 이번 시점으로 2초 동안 돌려 보인다
    const prevCam = bmGo && bm.type === 'rotate' && !bmArrowPts && b.turn && def.camera && step > 1 && def.steps[step - 2].cam;
    if (prevCam && typeof prevCam.theta === 'number') {
      const run = bmRun, at = step, t0 = Date.now(), d = Math.atan2(Math.sin(th - prevCam.theta), Math.cos(th - prevCam.theta));
      const spin = () => { if (run !== bmRun || step !== at) return; const k = Math.min(1, (Date.now() - t0) / 2000); b.turn(prevCam.theta + d * k, ph); if (k < 1) requestAnimationFrame(spin); };
      spin();
    }
    const sv = savedCams[camStep]; // 관리자가 저장한 시점(보는 중심·거리까지)이 있으면 그걸로 연다
    if (sv && b.camera && Array.isArray(sv.target)) b.camera({ target: sv.target, radius: sv.radius, theta: sv.theta, phi: sv.phi });
    { const myStep0 = step; setTimeout(() => { if (step === myStep0 && b.relabelGroups) b.relabelGroups(def.steps[myStep0 - 1] && def.steps[myStep0 - 1].groupSwap); }, 120); } // 그룹 이름은 왼쪽부터 1번
    { const myStep = step, myTh = sv ? sv.theta : th, myPh = sv ? sv.phi : ph, mySrc = sv ? 'admin' : (st && st.camSrc ? st.camSrc : ''); // 교재 시점 = 단계 데이터의 방향·높이각 + 화면에 맞춘 보는 중심·거리. 카메라가 자리 잡은 뒤(0.15초) 저장해 하단 표시줄이 지금 시점과 비교한다
      setTimeout(() => { if (step !== myStep || !b.camState) return; const cs = b.camState(); baseCam = { step: myStep, th: myTh, ph: myPh, target: cs.target, radius: cs.radius, src: mySrc }; }, 150); }
    if (!sv && b.fitCenter) { const myStepC = step, openedAt = Date.now(); setTimeout(() => { if (step !== myStepC || lastTouch >= openedAt) return; if (b.fitCenter() && baseCam && baseCam.step === myStepC) { const cs2 = b.camState(); baseCam.target = cs2.target; } }, 1000); } // 관리자가 저장한 📷 시점이 없으면 보는 중심을 보이는 부품 전체의 가운데로 자동으로 맞춘다(상시 자동, E11 ①)
    const n = total();
    const curSt = step >= 1 ? def.steps[step - 1] : null, realN = def.steps.filter((q) => !q.label).length; // 창고·불러오기 같은 label 단계는 단계 번호에 넣지 않는다(사용자 지시 2026-10-04)
    $('asmLabel').textContent = step === 0 ? '시작 전' : (step === last() ? '완성!' : (curSt && curSt.label ? curSt.label : stepTag(step) + ' / ' + realN + ' 단계'));
    $('asmNote').textContent = step === 0 ? '빈 판에서 시작해요. ▶ 를 눌러 한 단계씩 만들어 봐요.'
      : (step === last() ? '완성! 부품이 모두 제자리에 끼워졌어요.' + (isAdm() ? String.fromCharCode(10) + String.fromCharCode(10) + '━ 마무리 점검(관리자만) ━' + String.fromCharCode(10) + auditLines().join(String.fromCharCode(10)) : '') : noteView(def.steps[step - 1].note));
    { const adm2 = !!(window.__ivsIsAdmin && window.__ivsIsAdmin()); ['asmCamCopy', 'asmCamReset'].forEach((id) => { const e2 = $(id); if (e2) e2.hidden = !adm2; }); } // 📷(시점 맞춤)는 본사 관리자 로그인일 때만 보인다(사용자 지시 2026-10-03)
    $('asmSlider').value = String(step);
    paintNote($('asmStageNote'), step === last() ? $('asmNote').textContent : $('asmLabel').textContent + ' · ' + $('asmNote').textContent);
    markStepButtons();
    $('asmFirst').disabled = $('asmPrev').disabled = step === 0;
    $('asmNext').disabled = $('asmLast').disabled = step === last();
    { const myJ = step; jointDraft = null; if (jointSel === '__new') jointSel = null; setTimeout(() => { if (step === myJ && isAdm()) { paintJoints(); paintJointPanel(); } }, 300); }   // 부품이 자리 잡은 뒤 관절을 칠한다
    paintStatus();
    curSlot = (step >= 1 && step < last() && def.steps[step - 1] && def.steps[step - 1].slot !== undefined) ? def.steps[step - 1].slot : ((step === last() && step >= 1 && def.finalSlot !== undefined) ? def.finalSlot : -1); setStudioTitle(true); if (b.setSlot) b.setSlot(curSlot); // (완성 화면의 작업 창고는 조립도 데이터 finalSlot)
    { const hs = step >= 1 && def.steps[step - 1] ? def.steps[step - 1].history : ''; if (hs) $('asmNote').appendChild(Object.assign(document.createElement('span'), { className: 'asm-store', textContent: '  ▸ ' + hs })); } // 내역: 창고로 갔는지 불러왔는지(단계 번호에는 넣지 않는다)
    if (missing.length) $('asmNote').textContent += ' (부품을 못 찾았어요: ' + missing.join(', ') + ')';
    // 화면 아래 단계 설명 칸에도 "작업 창고 N · 어디서 무엇을 가져오는지"를 한 줄 더 보여 준다(사용자 지시 2026-10-04: 각 번호마다 작업공간과 가져온 곳이 보여야 한다)
    { const sn = $('asmStageNote'); const hs2 = step >= 1 && def.steps[step - 1] ? def.steps[step - 1].history : '';
      if (sn && (curSlot >= 0 || hs2)) {
        const ln = document.createElement('div'); ln.className = 'asm-store'; ln.style.cssText = 'margin-top:4px; font-weight:800; color:#1e3a8a; font-size:13px;';
        ln.textContent = (curSlot >= 0 ? '작업 창고 ' + curSlot : '') + (hs2 ? (curSlot >= 0 ? ' · ' : '') + hs2 : '');
        sn.appendChild(ln);
      } }
    paintBookMark(bm);
    if (bmPlan) bmPlay(bmPlan);
    else if (bm && bmGo && b.bands && bandsAt(step).some((l) => l.slide)) bmPlay({ lines: followBands(bandsAt(step), list), hide: [], myStep: step });
  }

  // 중심 맞춤은 번호를 열 때 한 번만(사용자 지시 2026-11-30): 그 뒤에는 돌려 보거나 밀어 본 화면을 건드리지 않는다. 열고 1초 안에 사용자가 3D 화면을 만졌으면 그 한 번도 건너뛴다.
  let lastTouch = 0;
  ['pointerdown', 'wheel'].forEach((ev) => window.addEventListener(ev, (e) => { if (e.target && e.target.id === 'sceneCanvas') lastTouch = Date.now(); }, { capture: true, passive: true }));

  // 잠시 멈춤: 하던 결합 동작까지만 마치고, 다음에 할 일(heldNext)을 들고 있다가 "계속 재생"에서 이어 간다
  let paused = false, heldNext = null;
  function later(fn, ms) { timer = setTimeout(() => { if (paused) heldNext = fn; else fn(); }, ms); }
  function paintPause() {
    if (!$('asmPause')) return;
    $('asmPause').disabled = $('asmStop').disabled = !timerDir;
    $('asmPause').textContent = paused ? '▶ 계속 재생' : '⏸ 잠시 멈춤';
  }
  function togglePause() {
    if (!timerDir) return;
    paused = !paused;
    if (!paused && heldNext) { const fn = heldNext; heldNext = null; fn(); }
    paintPause();
  }
  function stop() {
    clearInterval(timer); clearTimeout(timer); timer = null; timerDir = 0;
    paused = false; heldNext = null; paintPause();
    if (adOn) { adOn = false; const ab = bridge(); if (ab && ab.axesShow) ab.axesShow(true); }
    document.body.classList.remove('asm-playing');
    playAll = false;
    const br = bridge(); if (br && br.guideDots) br.guideDots(true); // 멈추면 초록 점이 다시 보인다
  }
  // 완성 전시(사용자 2026-12-22): 왼쪽·오른쪽을 골라 한 바퀴만 돌고 멈춘다. 같은 버튼을 다시 누르면 멈춘다.
  function spin(side) {   // side: 1 = 왼쪽, -1 = 오른쪽
    const mine = side * 2, was = timerDir === mine, b = bridge();
    stop();
    if (was || step < last() || !b || !b.camState) return;
    if (b.fitCenter) b.fitCenter(true);   // 전체가 화면에 들어오게
    timerDir = mine; paintPause(); document.body.classList.add('asm-playing');
    let th = b.camState().theta; const end = th + side * 2 * Math.PI;
    const tick = () => {
      if (timerDir !== mine) return;
      th += side * 2 * Math.PI * 30 / (12000 / speed);   // 1× = 12초에 한 바퀴
      if (side * (end - th) <= 0) { b.turn(end); stop(); return; }
      b.turn(th); later(tick, 30);
    };
    tick();
  }
  // 완성 광고(사용자 2026-12-22 "자동차 광고하듯 보여주는 버튼"): 낮게 훑기 → 가까이 → 위에서 → 뒤로 돌아 → 전체 모습 (글자 없음 — 사용자 2026-12-22)
  let adOn = false;
  function ad() {
    const was = timerDir === 3, b = bridge();
    stop();
    if (was || step < last() || !b || !b.camState) return;
    if (b.fitCenter) b.fitCenter(true);
    const home = b.camState(), t = home.theta, r = home.radius, PI = Math.PI;
    // [초, 시작(각도·높이·거리배수), 끝]  높이 phi: 작을수록 위에서 본다
    const shots = [
      [3.5, [t - 1.4, 1.45, 0.5], [t - 0.3, 1.38, 0.58]],
      [3, [t + 0.7, 1.15, 0.62], [t + 1.6, 1.25, 0.42]],
      [3, [t + 1.6, 0.2, 1.05], [t + 2.4, 0.65, 0.75]],
      [4, [t + PI, 1.42, 0.55], [t + 2 * PI - 0.7, 1.2, 0.85]],
      [4.5, [t + 2 * PI - 0.7, home.phi, 0.75], [t + 2 * PI, home.phi, 1]],
    ];
    adOn = true;
    if (b.axesShow) b.axesShow(false);
    timerDir = 3; paintPause(); document.body.classList.add('asm-playing');
    let i = -1, f = 0;
    const tick = () => {
      if (timerDir !== 3) return;
      if (i < 0 || f >= 1) {
        if (++i >= shots.length) { b.camera(home); b.turn(home.theta); stop(); return; }
        f = 0;
      }
      const [sec, a, z] = shots[i], e = f * f * (3 - 2 * f), mix = (k) => a[k] + (z[k] - a[k]) * e;
      b.camera({ target: home.target, theta: mix(0), phi: mix(1), radius: r * mix(2) }); b.turn(mix(0));
      f += 0.03 * speed / sec; later(tick, 30);
    };
    tick();
  }
  function go(target) {
    viewSlot = null;
    step = Math.max(0, Math.min(last(), target));
    render();
  }
  // 조립도를 연 동안 맨 위 오른쪽에 "로봇 · N권 · M차시 차시명"을 보여 준다(권·차시를 바꾸면 따라 바뀜, 닫으면 지움) — 사용자 2026-10-26
  let lessonCtx = null;
  function paintTopCtx() {
    if (typeof window.__ivsRefreshExitButtons === 'function') window.__ivsRefreshExitButtons(); // 위 왼쪽 나가기 버튼도 조립도를 여닫을 때 바뀐다(조립도 나가기 / 저장하고·저장 안 하고 나가기)
    if (typeof window.__ivsSetTopCtx !== 'function') return;
    window.__ivsSetTopCtx(lessonCtx ? (window.__ivsSubjectLabel || '로봇') + ' · ' + lessonCtx.cat + ' · ' + lessonCtx.volume + '권 · ' + lessonCtx.session + '차시 · ' + lessonCtx.title : '');   // 예: 로봇 · 큐보 · 3권 · 2차시 · 조향자동차 (사용자 2026-10-26: 로봇·카테고리·권·차시·차시명 전부)
  }
  // 재생: 화살표 표시 → 결합 → 다음 단계 화살표 표시 → 결합 … 을 쭉 이어서 보여준다(재생 중에는 초록 점을 숨기고 화살표만).
  // 역재생은 단계를 거꾸로 한 칸씩 넘긴다.
  const ARROW_MS = 1100, JOIN_MS = 700;
  // 재생 속도(0.5×~3×): 숫자가 클수록 빠르다. 재생 도중에 바꿔도 다음 단계부터 바로 적용된다.
  let speed = 1;
  try { const v = Number(localStorage.getItem('ivs-asm-speed')); if (v >= 0.5 && v <= 3) speed = v; } catch (e) { /* 저장 못 해도 기본 속도 */ }
  const arrowMs = () => ARROW_MS / speed, joinMs = () => JOIN_MS / speed;
  let playAll = false;    // true 면 "처음부터 전체 재생" 중(1번부터 마지막 번호까지)
  let playOnly = false;   // true 면 지금 번호만 화살표 → 결합까지 한 번 보이고 멈춘다("이 번호만 재생")
  function play(dir, only) {
    const wasPlaying = timerDir === dir && playOnly === !!only;
    stop();
    if (wasPlaying) { playOnly = false; return; } // 같은 재생 버튼을 다시 누르면 멈춤
    playOnly = !!only;
    const b = bridge();
    if (playOnly && (step < 1 || step >= last())) { playOnly = false; return; }   // 빈 판·완성 모습은 한 번호 재생이 없다
    if (!playOnly && dir > 0 && step >= last()) step = 0;
    if (dir < 0 && step <= 0) step = last();
    if (dir > 0 && step === 0) step = 1; // 빈 판에서 바로 첫 단계 화살표부터
    const bmRot = dir > 0 && (bookMarkOf(step) || {}).type === 'rotate';   // 돌리기 번호: 재생을 누르면 먼저 묶음이 돌고(약 2초) 그다음 끼워 들어온다(flip 은 그대로)
    if (bmRot) bmForce = true;
    render();
    timerDir = dir;
    paintPause();
    document.body.classList.add('asm-playing'); // 재생 중에는 3D 화면 위 칩·버튼을 숨긴다(stop 에서 되돌림)
    if (b && b.guideDots) b.guideDots(false); // 재생 중에는 화살표만(초록 점 숨김)
    if (dir > 0) {
      const tick = () => {
        if (timerDir !== 1) return;
        // 결합: 부품마다 순서 번호(joinOrder)가 있으면 작은 번호부터 하나씩(14단계: 15프레임이 올라가 결합 → 그다음 부시)
        const orders = b.pendingOrders ? b.pendingOrders() : [1];
        const jm = joinMs();
        const joinOne = (k) => {
          if (timerDir !== 1) return;
          if (k >= orders.length) { afterJoin(); return; }
          const more = b.combineNew(Math.max(150, jm - 150), orders[k]) || 0;
          later(() => joinOne(k + 1), jm + more);
        };
        const afterJoin = () => {
          if (timerDir !== 1) return;
          if (playOnly) { playOnly = false; stop(); return; }   // 이 번호만: 결합까지 보였으면 멈춘다
          const next = step + 1;
          if (next > last()) { stop(); return; }
          go(next); // 다음 단계 화살표 표시
          if (next === last()) { stop(); return; }
          later(tick, arrowMs());
        };
        joinOne(0);
      };
      later(tick, arrowMs() + (bmRot ? 2100 : 0));
    } else {
      const back = () => {
        if (timerDir !== -1) return;
        const next = step - 1;
        if (next < 0) { stop(); return; }
        go(next);
        if (next === 0) { stop(); return; }
        later(back, PLAY_MS / speed);
      };
      later(back, PLAY_MS / speed);
    }
  }

  // 3D 작업 영역 제목: 평소엔 "스케치북". 큐보 조립도를 보는 동안만 "큐보 스튜디오"(다른 로봇은 이름이 달라서 바꾸지 않는다 - 사용자 지시 2026-10-03)
  let curSlot = -1;
  let viewSlot = null; // 오른쪽 창고 카드를 눌러 "그 창고 화면"을 보는 중(사용자 지시 2026-10-04). null = 지금 단계의 작업 창고 그대로 // 지금 단계가 작업하는 창고 자리(단계 데이터의 slot)
  function setStudioTitle(on) {
    const el = document.querySelector('.scene-title');
    if (!el) return;
    if (el.dataset.orig === undefined) el.dataset.orig = el.textContent;
    el.textContent = (on && def && def.category === '큐보') ? '큐보 스튜디오' : el.dataset.orig;
    if (on && def && def.category === '큐보' && curSlot >= 0) el.appendChild(Object.assign(document.createElement('span'), { className: 'asm-store', textContent: ' · 창고 ' + curSlot + '번' })); // 지금 작업하는 창고 자리(사용자 지시 2026-10-04: 2번을 선택한 다음 조립한다)
  }
  // ── 큐보 부품 전체 리스트(사용자 지시 2026-10-03): 등록된 큐보 부품 전부를 한 화면에 펼쳐 둔다. 조립도 엔진을 그대로 써서(닫기·부품 창·번호·🟢 연결점) 단계 하나짜리 가짜 조립도로 연다.
  let catAny = null;
  let lessonFound = false;
  const DESIGN_ONLY = new URLSearchParams(location.search).get('view') === 'design'; // 설계 종류 선택에서 "설계도"로 들어오면 조립도 버튼·화면은 쓰지 않는다(사용자 2026-10-26)
  const ASSEMBLY_ONLY = new URLSearchParams(location.search).get('view') === 'assembly'; // "조립도"로 들어오면 처음부터 조립도 화면(설계 이름·저장 줄 없음)
  let lessonSession = -1; // 지금 고른 차시 번호(0차시 = 0). 부품 전체 리스트·결합원리 버튼은 0차시에서만 보인다(사용자 지시 2026-10-20)
  let connAutoOn = false; // 조립도를 열면서 연결점을 자동으로 켰는지(닫을 때 되돌리기 위해)
  // "큐보 부품 전체 리스트" 버튼은 큐보를 고른 관리자에게만 보인다(사용자 지시 2026-10-03). 조립도가 없는 차시에서도 열 수 있어야 해서 상자도 같이 맞춘다.
  function syncAllPartsBtn() {
    const box = $('assemblyBox'), btn = $('asmAllParts');
    if (!box || !btn) return;
    const nm = catAny && catAny.name, pt = nm === '프로보 테크닉', cubo = nm === '큐보', colo = nm === '콜로지칼', eq = /^EQ로봇/.test(nm || ''), ace = nm === '에이스랩' || nm === '스카이 로보'; // 에이스랩·스카이 로보 0차시도 부품 전체 리스트 버튼만(사용자 지시 2026-12-08·12-19)
    const zero = !!((cubo || colo || eq || ace || pt) && lessonSession === 0); // 큐보·콜로지칼 0차시(준비, 부품 알아보기)에서만, 학생도 본다(콜로지칼 2026-12-02: 부품 전체 리스트·결합원리만)
    btn.hidden = !zero;
    if (zero) btn.textContent = '🧩 ' + nm + ' 부품 전체 리스트';
    const lesson = !!(lessonCtx && lessonCtx.session > 0); // 차시면 조립도가 없어도 이론보기·영상보기를 둔다(사용자 2026-12-23)
    if (!viewing) box.hidden = DESIGN_ONLY || (!lessonFound && !zero && !lesson && !(nm === '메타' && lessonSession === 0));
    const jb = $('asmJoint');
    if (jb) jb.hidden = !zero || ace || pt; // 결합원리는 큐보용 화면이라 에이스랩에선 숨김
    // 스카이 로보 0차시(1~7단계): 부품리스트·조립법·분해법·매뉴얼 보는 법(로봇이론의 0차시 장, 사용자 2026-12-23)
    const mt = !!(nm === '메타' && lessonSession === 0 && lessonCtx && lessonCtx.volume === 1);   // 메타 1권 0차시(교재 2~8쪽, 사용자 2026-12-23)
    const prep = !!((zero && nm === '스카이 로보' && lessonCtx) || mt);
    // 프로보 테크닉 1권 0차시(교재 3~7쪽, 사용자 2026-12-24): 부품 리스트는 위 3D '부품 전체 리스트'
    [['asmPtRobot', '🤖 지능형 로봇이란?', '지능'], ['asmPtKind', '🦾 로봇의 종류', '로봇'], ['asmPtCare', '⚠️ 주의사항', '주의']].reverse().forEach(([id, label, part]) => {
      let b = $(id);
      if (!b) { b = document.createElement('button'); b.id = id; b.type = 'button'; b.className = 'ghost'; b.textContent = label; b.style.cssText = 'width:100%; margin:0 0 8px;';
        b.onclick = () => showBox('robot-theory.html?embed&cat=' + encodeURIComponent(catAny.name) + '&vol=' + lessonCtx.volume + '&no=0&part=' + encodeURIComponent(part), null, 'width:min(96vw,1100px);height:calc(100vh - 80px);');
        btn.after(b); } // 거꾸로 돌며 끼워 '부품 전체 리스트' 바로 아래에 순서대로 놓는다
      const on = !!(pt && zero && lessonCtx && lessonCtx.volume === 1);
      b.hidden = !on; b.style.display = on ? '' : 'none';
    });
    // 주제마다 '알아보기' 버튼과 그 주제의 교재 쪽(관리자만, 지금은 1단계만) — 사용자 2026-12-23
    [['asmPrep', '🔩 부품 알아보기', '부품'], ['asmBookPart', '📘 부품 교재 4·5쪽 (관리자)', '', '4,5'],
     ['asmPrepAsm', '🛠 조립 알아보기', '조립'], ['asmBookAsm', '📘 조립 교재 6~9쪽 (관리자)', '', '6,7,8,9'],
     ['asmPrepElec', '🎛 전자부품', '전자'], ['asmBookElec', '📘 전자 교재 41·45쪽 (관리자)', '', '41,45'],
     ['asmPrepMode', '🚦 모드 설정', '모드'], ['asmBookMode', '📘 모드 교재 42·45쪽 (관리자)', '', '42,45'],
     ['asmPrepNum', '🔢 번호 설정', '번호'], ['asmPrepGroup', '👥 그룹(단계) 설정', '그룹'],
     ['asmPrepRemote', '📡 리모컨 설정', '리모컨'], ['asmBookRemote', '📘 리모컨 교재 43·44쪽 (관리자)', '', '43,44']].forEach(([id, label, part, pages]) => {
      let b = $(id);
      if (!b) { b = document.createElement('button'); b.id = id; b.type = 'button'; b.className = 'ghost'; b.textContent = label; b.style.cssText = 'width:100%; margin:0 0 8px;';
        b.onclick = () => pages ? showBox('theory/sky1/book.html?p=' + pages, null, 'width:min(96vw,920px);height:calc(100vh - 80px);')
          : showBox('robot-theory.html?embed&cat=' + encodeURIComponent(catAny.name) + '&vol=' + lessonCtx.volume + '&no=0&part=' + encodeURIComponent(part), null, 'width:min(96vw,1100px);height:calc(100vh - 80px);');
        btn.parentNode.insertBefore(b, btn); }
      const on = prep && (!mt || ['asmPrep', 'asmPrepAsm', 'asmPrepElec', 'asmPrepRemote'].includes(id)) && (!pages || (isAdm() && lessonCtx.volume === 1));
      b.hidden = !on; b.style.display = on ? '' : 'none';
    });
    const pr = $('asmPractice'); if (pr) { pr.hidden = !(zero && colo); pr.style.display = (zero && colo) ? '' : 'none'; } // 콜로지칼 0차시: 연습 1~8(설계도 세트 8개, 사용자 2026-12-02)
    document.querySelectorAll('.asm-topic').forEach((b) => { b.hidden = !(zero && cubo); }); // 리모컨 번호코딩·메인보드 코딩·서보모터 코딩·조립방법 버튼도 0차시에서만(내용은 나중에 lesson-topic.html 에 채운다)
    const rb = $('asmRulesBox'); // 📖 큐보 조립 방식도 0차시에서만(사용자 지시 2026-10-20)
    if (rb) rb.hidden = !(zero && cubo);
  }
  // 결합원리(사용자 지시 2026-10-20): 스냅핏 결합·프레임+리벳·프레임+블록을 3D 단면으로 보여 주는 학생용 창(joint-principle.html)을 덮개 안에 연다.
  function openOverlay(src, title) { // 학생용 안내 창(덮개 + iframe + 닫기)
    if (document.getElementById('jointPrincipleOverlay')) return;
    const ov = document.createElement('div');
    ov.id = 'jointPrincipleOverlay';
    ov.style.cssText = 'position:fixed;inset:0;z-index:9999;background:rgba(0,0,0,.55);display:flex;flex-direction:column;padding:16px;';
    const bar = document.createElement('div');
    bar.style.cssText = 'display:flex;justify-content:flex-end;margin:0 0 8px;';
    const x = document.createElement('button');
    x.type = 'button'; x.textContent = '닫기 ✕'; x.style.cssText = 'padding:8px 16px;font-size:15px;border-radius:8px;border:0;cursor:pointer;';
    const onKey = (e) => { if (e.key === 'Escape') close(); };
    const close = () => { ov.remove(); document.removeEventListener('keydown', onKey); };
    x.addEventListener('click', close); document.addEventListener('keydown', onKey);
    bar.appendChild(x);
    const fr = document.createElement('iframe');
    fr.src = src; fr.title = title || '';
    fr.style.cssText = 'flex:1;border:0;border-radius:12px;background:#fff;width:100%;';
    ov.appendChild(bar); ov.appendChild(fr); document.body.appendChild(ov);
  }
  function openJointPrinciple() { const nm = (catAny && catAny.name) || ''; openOverlay(nm === '콜로지칼' ? 'joint-principle-colo.html' : /^EQ로봇/.test(nm) ? 'joint-principle-eq.html' : 'joint-principle.html', '결합원리'); } // 콜로지칼은 자기 부품(돌기·구멍)을 끼워 보는 화면
  setInterval(syncAllPartsBtn, 1500); // 로그인이 늦게 끝나도 버튼이 맞게 나타난다
  const ALL_PARTS_ORDER = ['15프레임', '17프레임', '19프레임', '25프레임', '27프레임', '29프레임', '35프레임', '37프레임', '39프레임', '59프레임', '115프레임', '215프레임', '315프레임', '515프레임', '713프레임', '90도 프레임', '135도 프레임', '반원프레임', '2단블록', '3단블록', '1열브라켓', '2열브라켓', '리벳', '축', 'T축', '부시', '너트', '8볼트', '12볼트', '서보고정볼트', '작은기어', '큰기어', '육각큰기어', '작은바퀴', '중간바퀴', '데코바퀴', '눈블록', 'DC모터', '서보모터', '서보혼', '둥근서보혼', 'IR센서', 'LED센서', '터치센서', '메인보드', '스프라켓', '캐터필러', '큐보분리기', '타공판(12×12)', '타공판(6×12)', '타공판(6×6)', '타공판(3×3)', '기둥(12칸)', '기둥(6칸)', '직선레일(12칸)', '직선레일(6칸)', '+연결대', 'ㄱ자연결대', 'I자연결대', '1열브라켓', '2열브라켓', '핀', '클립', '바구니', '구슬', '종이테이프', '나사(20)', '나사(30)', '나사(40)', '너트', '경첩날개'];
  // 에이스랩 부품 순서(사용자 지시 2026-12-08): 프레임(숫자 크기순) → 평판 → 리벳 → 축·부시·너트·볼트 → 바퀴·기어 → 기타 → 모터·컨트롤러·센서. 큐보 이름표와 겹치는 이름(19프레임 등)이 섞이지 않게 따로 둔다.
  const ACE_PARTS_ORDER = ['13프레임', '14프레임', '16프레임', '19프레임', '23프레임', '27프레임', '35프레임', '39프레임', '311프레임', '513프레임', '13프레임(다홍색)', '14프레임(다홍색)', '19프레임(다홍색)', '27프레임(다홍색)', 'T프레임', 'V프레임', '3십자프레임', 'L브라켓', 'V브라켓', '체어브라켓', '평판(화이트)', '평판(블루)', '평판(레드)', '곡면판', '굴절판', '원판', '리벳', '축리벳', '볼리벳', '2&1 리벳', '30mm축', '50mm축', '70mm축', '모터축', '부시', '너트', '12볼트', '16볼트', '기어(대)', '휠', '휠가이드', '휠풀리', '바퀴', '미니휠', '타이어', '관절수', '관절암', '날개A', '날개B', '이빨', '머리', 'DC모터', '건전지케이스', '컨트롤러', 'LED센서(그린)', 'LED센서(레드)', 'LED센서(옐로)', '접촉센서'];
  const ALL_PARTS_FLIP = { '육각큰기어': [180, 0, 0] }; // 목록에서 육각이 위로 보이게 뒤집어 놓을 부품(사용자 지시 2026-10-03)
  function buildAllPartsDef() {
    const b = bridge();
    if (!b || !b.listParts || !catAny) return null;
    const all = b.listParts(catAny.id).filter((it) => it.size); // 3D 모델이 없는 부품(고무밴드·3P 케이블·리모컨 등 임시 상자 모양)은 목록에서 뺀다(사용자 지시 2026-10-03)
    const ORD = catAny.name === '에이스랩' ? ACE_PARTS_ORDER : ALL_PARTS_ORDER;
    // 스카이 로보 분류(사용자 지시 2026-12-19 "부품정리하고 분류"): 프레임(열 수·구 수순) → 꺾인 프레임 → 서포트 → 블록 → 축·보스·볼트·너트 → 바퀴·기어 → 모터 → 센서 → 보드·전원 → 기타 → 공구
    const SKY_CAT = [/^\d+열 \d+구/, /^베이스|^45도|굴절 프레임|둥근 프레임|^ㄱ|^ㄷ|서보 혼 프레임|브라켓/, /서포트|스페이서/, /블록$/, /축$|보스|볼트|너트/, /바퀴|기어|캐터필러|크랭크|타이어|휠|허브/, /모터$/, /센서|LED/, /메인보드|커넥트 보드|건전지|리모컨/, /스패너|드라이버/];
    const sky = catAny.name === '스카이 로보';
    const rank = sky ? (n) => { const i = SKY_CAT.findIndex((r) => r.test(n)); return i < 0 ? SKY_CAT.length - 1 : i; } : (n) => { const i = ORD.indexOf(n); return i < 0 ? 999 : i; };
    const colr = (n) => { const i = ['(파랑)', '(회색)', '(흰색)', '(검정)'].findIndex((c) => String(n).includes(c)); return i < 0 ? 4 : i; }; // 스카이 프레임은 색깔별로(사용자 지시 2026-12-19), 색 안에서 열·구 숫자순
    all.sort((x, y) => rank(x.name) - rank(y.name) || (sky ? colr(x.name) - colr(y.name) : 0) || String(x.name).localeCompare(String(y.name), 'ko', { numeric: true }));
    // 3D 공간(가로세로 ±750mm) 안에, 모든 부품을 바닥(y=0)에 붙여 놓는다. 크기는 실제 모델 크기(없으면 등록 크기)를 쓰고, 프레임부터 정해 둔 순서대로 줄을 채운다.
    const HALF = 450, GAP = 20;
    let x = -HALF, z = -HALF, rowD = 0, maxX = -HALF;
    const parts = all.map((it) => {
      const d = (window.IVS_PART_DEFS || {})[it.type] || {};
      const sz = it.size || [d.w || 30, d.h || 10, d.d || 30];
      const w = Math.max(sz[0], 20), h = sz[1], dd = Math.max(sz[2], 20);
      if (x > -HALF && x + w > HALF) { x = -HALF; z += rowD + GAP; rowD = 0; }
      const pt = { n: it.name, p: [x + w / 2, h / 2 + 0.01, z + dd / 2], r: (ALL_PARTS_FLIP[it.name] || [0, 0, 0]) };
      x += w + GAP; rowD = Math.max(rowD, dd); maxX = Math.max(maxX, x);
      return pt;
    });
    if (!parts.length) return null;
    const cam = { theta: 0, phi: 0.45, focus: [[-HALF, 0, -HALF], [maxX, 0, z + rowD]], axes: [-HALF, 0, -HALF] };
    return { id: 'cubo-all-parts', category: catAny.name, volume: 0, chapter: catAny.name + ' 부품 전체 리스트', camera: { theta: 0, phi: 0.45, radius: Math.max(520, (maxX + HALF + z + HALF + rowD) * 0.42), target: [(maxX - HALF) / 2, 0, (z + rowD - HALF) / 2] }, steps: [{ note: catAny.name + ' 부품 전체 리스트 (' + parts.length + '종) — 부품을 누르면 이름과 면 번호가 나와요. 🟢 연결점 버튼으로 구멍·돌기를 확인하세요.', parts, cam }] };
  }
  async function openAllParts() {
    if (viewing) close();
    const b0 = bridge();
    if (b0 && b0.ensureAll) await b0.ensureAll();   // 전체 리스트를 누를 때만 부품 전체를 받는다
    if (b0 && b0.listParts && catAny) { try { await b0.preload(b0.listParts(catAny.id).map((it) => it.name), catAny.id); } catch (e) { /* 못 받은 부품은 등록 크기로 */ } } // 실제 모델 크기를 알아야 바닥 아래로 안 내려간다
    const d = buildAllPartsDef();
    if (!d) { const b = bridge(); if (b) b.status('부품 목록을 아직 못 불러왔어요. 잠시 뒤에 다시 눌러 주세요.', 'warn'); return; }
    def = d; catId = catAny.id;
    buildOrderList(); buildStepButtons();
    await open();
    if (viewing) go(1); // 한 장짜리라 완성 화면 대신 1단계(펼친 전체 화면)로
    { const cb = $('connToggle'); if (viewing && cb && !cb.hidden && cb.getAttribute('aria-pressed') !== 'true') { cb.click(); connAutoOn = true; } } // 부품 전체 리스트에서만 연결점(구멍·돌기 초록 원판)을 처음부터 켠다 — 일반 조립도는 그 단계의 결합 점만 보인다
  }
  async function open() {
    const b = bridge();
    if (!def || !b) return;
    b.status('3D 부품을 불러오는 중이에요...', null);
    // 등록된 3D 모델을 먼저 받아 두면 부품이 처음부터 제 모양으로 나온다(받는 동안 단순 모양이 잠깐 보이는 것을 막음)
    const names = [...new Set(def.steps.flatMap((s) => (s.parts || []).map((pt) => pt.n)))];
    const pf = window.__ivsPerf = window.__ivsPerf || {}; pf.asmOpenStart = Math.round(performance.now());
    try { await b.preload(names, catId); } catch (e) { /* 못 받아도 단순 모양으로 계속 보여준다 */ }
    pf.asmPreloaded = Math.round(performance.now());
    if (!def || viewing) return;
    snapshot = b.serialize();
    viewing = true;
    paintTopCtx();
    setStudioTitle(true);   // 큐보 조립도를 열면 3D 영역 제목이 "스케치북" -> "큐보 스튜디오"
    lastCamKey = def.camera.theta.toFixed(3) + '|' + def.camera.phi.toFixed(3);
    b.setViewing(true);
    b.camera(def.camera);
    $('asmBar').hidden = false;
    { const adm = !!(window.__ivsIsAdmin && window.__ivsIsAdmin()); // 관리자만
      if ($('asmMarkMove2')) $('asmMarkMove2').hidden = !adm;   // 📍 표시하기는 관리자만
      if ($('asmMarkShot')) $('asmMarkShot').hidden = false; }   // 📸 스샷은 누구나(2026-10-16 사용자 지시)
    $('asmStageBar').hidden = false;
    $('asmPlayBtns').hidden = false;
    $('historyPanel').hidden = true;
    b.axes(true);
    $('asmSlider').max = String(last());
    buildStepButtons();
    savedCams = {};
    ensureStatusBtn(); ensureJointUI(); loadJoints(); const _ld = def.id;   /* 늦게 온 앞 조립도 응답이 새 조립도 ✓·판정·❄ 를 덮지 않게 */ posesDB = {}; if (b.poseStore) b.poseStore.load(def.id).then((m) => { if (_ld !== def.id) return; posesDB = m || {}; paintStatus(); if (Object.keys(posesDB).length && viewing) render(); }); thumbsDB = {}; if (b.thumbStore) b.thumbStore.load(def.id).then((m) => { thumbsDB = m || {}; pushSlotThumbs(); }); checkVerdicts = {}; if (isAdm() && b.checkStore) b.checkStore.load(def.id).then((m) => { if (_ld !== def.id) return; checkVerdicts = m || {}; paintStatus(); }); stepStatus = {}; if (isAdm() && b.statusStore) b.statusStore.load(def.id).then((m) => { if (_ld !== def.id) return; stepStatus = m || {}; paintStatus(); });
    if (b.camStore) b.camStore.load(def.id).then((m) => { savedCams = m || {}; paintStatus(); if (viewing) render(); }); // 관리자가 저장한 단계별 시점
    if (refsFor !== def.id) loadRefs();
    go(last()); // 처음엔 완성된 모습부터 보여준다
    pf.asmOpened = Math.round(performance.now());
    b.status('조립 보기 중이에요. 닫으면 하던 작업으로 돌아가요.', 'success');
  }
  function close() {
    const b = bridge();
    stop();
    if (!viewing) return;
    viewing = false;
    paintTopCtx();
    saveLast();
    { const wb = $('asmWarnBox'); if (wb) wb.hidden = true; }
    setStudioTitle(false);
    $('asmBar').hidden = true;
    const mm = $('asmMarkMove2'); if (mm && mm.dataset.on === '1') { mm.dataset.on = '0'; mm.textContent = '📍 표시하기'; mm.style.background = mm.style.color = ''; if (b) b.markMove(false); } // 닫을 땐 사진 없이 끈다
    if ($('asmMarkMove2')) $('asmMarkMove2').hidden = $('asmMarkShot').hidden = true;
    $('asmStageBar').hidden = true;
    $('asmPlayBtns').hidden = true;
    $('historyPanel').hidden = false;
    if (b) b.axes(false);
    if (b) { b.guides([]); if (b.bands) b.bands([]); b.restore(snapshot || []); b.setViewing(false); }
    { const cb = $('connToggle'); if (connAutoOn && cb && cb.getAttribute('aria-pressed') === 'true') cb.click(); connAutoOn = false; } // 자동으로 켠 연결점은 닫을 때 같이 끈다(손으로 켠 건 그대로)
    snapshot = null;
  }

  function stopPlayClick(fn) { return () => { stop(); fn(); }; }
  document.addEventListener('DOMContentLoaded', () => {
    if (!$('asmClose')) return;
    $('asmClose').addEventListener('click', close);
    if ($('asmAllParts')) $('asmAllParts').addEventListener('click', openAllParts);
    if ($('asmJoint')) $('asmJoint').addEventListener('click', openJointPrinciple);
    document.querySelectorAll('.asm-practice-btn').forEach((b) => b.addEventListener('click', () => openOverlay('practice-colo.html#' + b.dataset.n, '조립 연습 ' + b.dataset.n)));
    document.querySelectorAll('.asm-topic').forEach((b) => b.addEventListener('click', () => openOverlay('lesson-topic.html?t=' + encodeURIComponent(b.dataset.asmTopic), b.dataset.asmTopic)));
    const mm2 = $('asmMarkMove2');
    const toggleMark = () => { const on = mm2.dataset.on !== '1'; mm2.dataset.on = on ? '1' : '0'; mm2.style.background = on ? '#f97316' : ''; mm2.style.color = on ? '#fff' : ''; mm2.textContent = on ? '📍 끝내기' : '📍 표시하기'; bridge().markMove(on); notice(on ? '표시 모드를 켰어요. 화면의 부품을 누르면 누른 자리에 주황 표시가 생기고, 다시 누르면 지워져요. 끝나면 [끝내기]를 누르세요.' : '표시 모드를 껐어요. 표시한 곳을 사진으로 남기려면 [수정스샷]을 누르세요.'); };
    // 📸 수정스샷: 화면+번호+이동 목록을 한 장의 그림으로 만들어 클립보드에 복사하고 PNG로 내려받는다(번호 = 옮긴 순서)
    // 안내는 화면 아래쪽 글줄이라 눈에 안 띄므로, 스케치북 한가운데 위에 잠깐 큼직하게도 띄운다
    const toast = (msg, bad) => {
      let t = $('asmShotToast');
      if (!t) { t = document.createElement('div'); t.id = 'asmShotToast'; t.style.cssText = 'position:fixed;left:50%;top:20%;transform:translateX(-50%);z-index:60;max-width:80vw;padding:10px 16px;border-radius:12px;color:#fff;font:700 14px sans-serif;box-shadow:0 6px 24px rgba(0,0,0,.3);pointer-events:none;'; document.body.appendChild(t); }
      t.style.background = bad ? '#dc2626' : '#16a34a'; t.textContent = msg; t.hidden = false;
      clearTimeout(t._h); t._h = setTimeout(() => { t.hidden = true; }, 4500);
    };
    const shot = async () => {
      const b = bridge();
      const header = (def ? def.chapter : '') + ' 조립도 · ' + (step === last() ? '완성' : stepTag(step) + '단계');
      let blob = null;
      try { blob = await b.markCapture(header); } catch (e) { toast('사진 만들기 실패: ' + (e && e.message || e), true); notice('사진 만들기에 실패했습니다: ' + (e && e.message || e)); return; }
      if (!blob) { toast('표시가 없어요. 먼저 "📍 표시하기"를 누르고 화면의 부품을 눌러 주황 표시를 만든 뒤 눌러 주세요.', true); notice('표시가 없어요. 먼저 [표시하기]를 누르고 화면의 부품을 눌러 주황 표시를 만든 뒤 눌러 주세요.'); return; }
      let copied = false;
      try { await navigator.clipboard.write([new ClipboardItem({ 'image/png': blob })]); copied = true; } catch (e) { /* 복사 권한이 없으면 다운로드만 */ }
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob); a.download = '스샷_' + (def ? def.chapter : '') + '_' + (step === last() ? '완성' : stepTag(step) + '단계') + '.png';
      document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 5000);
      toast(copied ? '📸 사진을 복사하고 내려받았어요 — Ctrl+V로 붙여넣어 보내 주세요' : '📸 사진을 내려받았어요(복사는 안 됐어요) — 파일을 보내 주세요');
      notice(copied ? '스샷이 복사되고 내려받아졌습니다. Ctrl+V로 붙여넣어 보내 주세요.' : '스샷이 내려받아졌습니다(복사는 안 됐어요). 파일을 보내 주세요.');
      b.status(copied ? '사진을 복사하고 내려받았어요. 붙여넣기(Ctrl+V)로 보내 주세요.' : '사진을 내려받았어요(복사는 안 됐어요). 파일을 보내 주세요.', 'success');
    };

    if (mm2) mm2.addEventListener('click', toggleMark);
    if ($('asmMarkShot')) $('asmMarkShot').addEventListener('click', shot);
    $('asmFirst').addEventListener('click', stopPlayClick(() => go(0)));
    $('asmPrev').addEventListener('click', stopPlayClick(() => go(step - 1)));
    $('asmNext').addEventListener('click', stopPlayClick(() => go(step + 1)));
    $('asmLast').addEventListener('click', stopPlayClick(() => go(last())));
    const sp = $('asmSpeed'), spl = $('asmSpeedLabel');
    if (sp) { sp.value = String(speed); spl.textContent = speed + '×'; sp.addEventListener('input', () => { speed = Number(sp.value) || 1; spl.textContent = speed + '×'; try { localStorage.setItem('ivs-asm-speed', String(speed)); } catch (e) { /* 저장 못 해도 계속 */ } }); }
    // 결합 소리 볼륨(0~100%): 저장해 두고, 손을 뗄 때 한 번 들려준다
    const axc = $('asmAxes');   // 체크하면 3D 좌표축·바닥 격자를 끈다(기본은 보임)(사용자 2026-12-22) — 고른 값은 이 컴퓨터에 저장
    if (axc) {
      try { axc.checked = localStorage.getItem('ivs_asm_axes_off') === '1'; } catch (e) {}
      axc.addEventListener('change', () => { try { localStorage.setItem('ivs_asm_axes_off', axc.checked ? '1' : '0'); } catch (e) {} viewChecks(); });
    }
    const grn = $('asmGreen');   // 초록 배경(영상 합성용, 사용자 2026-12-22) — 저장하지 않고 조립도를 닫으면 풀린다
    if (grn) grn.addEventListener('change', viewChecks);
    if ($('asmClose')) $('asmClose').addEventListener('click', () => { if (grn) grn.checked = false; const cv = $('sceneCanvas'), b = bridge(); if (cv) cv.style.background = ''; if (b && b.axesUser) b.axesUser(true); });
    const vol = $('asmVolume'), vl = $('asmVolumeLabel');
    if (vol) {
      let v = 50;
      try { const s = localStorage.getItem('ivs-asm-volume'); if (s !== null && Number(s) >= 0 && Number(s) <= 100) v = Number(s); } catch (e) { /* 저장 못 해도 기본 볼륨 */ }
      const apply = () => { window.__ivsSnapVolume = v / 100; vol.value = String(v); vl.textContent = v + '%'; };
      apply();
      vol.addEventListener('input', () => { v = Number(vol.value); apply(); try { localStorage.setItem('ivs-asm-volume', String(v)); } catch (e) { /* 계속 */ } });
      vol.addEventListener('change', () => { if (window.__ivsPlaySnap) window.__ivsPlaySnap(); });
    }
    $('asmPlay').addEventListener('click', () => play(1));
    if ($('asmPlayOne')) $('asmPlayOne').addEventListener('click', () => play(1, true));
    if ($('asmPlayAll')) $('asmPlayAll').addEventListener('click', () => {
      if (playAll) { stop(); return; }   // 재생 중에 다시 누르면 멈춤
      stop(); go(0); play(1);            // 빈 판에서 시작하면 play 가 1번 화살표부터 보여 준다
      playAll = true;
    });
    $('asmReverse').addEventListener('click', () => play(-1));
    if ($('asmSpinL')) { $('asmSpinL').addEventListener('click', () => spin(1)); $('asmSpinR').addEventListener('click', () => spin(-1)); }
    if ($('asmAd')) $('asmAd').addEventListener('click', ad);
    if ($('asmPause')) { $('asmPause').addEventListener('click', togglePause); $('asmStop').addEventListener('click', stop); }
    // 왼쪽 번호 아래에도 같은 재생 버튼(사용자 2026-12-05 "양쪽에 다 있어야") — 누르면 원본을 대신 누르고, 글자·꺼짐 상태는 원본을 따라간다
    ['asmReverse', 'asmPlay', 'asmPlayOne', 'asmPlayAll', 'asmPause', 'asmStop', 'asmSpinL', 'asmSpinR', 'asmAd'].forEach((id) => {
      const src = $(id), box = $('asmPlayBtnsLeft');
      if (!src || !box) return;
      const c = Object.assign(document.createElement('button'), { type: 'button', className: 'ghost', title: src.title });
      const sync = () => { c.textContent = src.textContent; c.disabled = src.disabled; c.hidden = src.hidden; };
      c.addEventListener('click', () => src.click());
      new MutationObserver(sync).observe(src, { attributes: true, childList: true, characterData: true, subtree: true });
      sync(); box.appendChild(c);
      if (id === 'asmAd' && $('asmAxes')) box.appendChild($('asmViewChecks'));   // 좌표축 체크박스는 광고 보기 오른쪽(사용자 2026-12-22)
    });
    $('asmSlider').addEventListener('input', (e) => { stop(); go(Number(e.target.value)); });
    $('asmCombine').addEventListener('click', () => {
      const r = bridge().combineSelected();
      if (r === 'none') bridge().status('먼저 끼울 부품 하나를 눌러서 고르세요. 그룹은 [그룹 결합] 을 쓰세요.', 'warn');
      else if (r === 'notTarget') bridge().status('이 부품은 이번 단계에서 끼우는 부품이 아니에요. 떠 있는 부품을 눌러 보세요.', 'warn');
    });
    $('asmCombineGroup').addEventListener('click', () => {
      const r = bridge().combineGroup();
      if (r === 'none') bridge().status('먼저 그룹을 눌러서 고르세요. 부품 하나는 [부품 결합] 을 쓰세요.', 'warn');
      else if (r === 'notTarget') bridge().status('이 그룹에는 이번 단계에서 끼우는 부품이 없어요. 떠 있는 그룹을 눌러 보세요.', 'warn');
    });
    const placeOn = (wantGroup) => {
      const r = bridge().placeOnPlane(wantGroup);
      if (r === 'none') bridge().status('먼저 ' + (wantGroup ? '그룹' : '부품 하나') + '을(를) 눌러서 고르세요.', 'warn');
      else if (r === 'wrong') bridge().status(wantGroup ? '그룹이 아니라 부품 하나를 골랐어요. 부품은 [부품 평면에 놓기] 를 쓰세요.' : '부품이 아니라 그룹을 골랐어요. 그룹은 [그룹 평면에 놓기] 를 쓰세요.', 'warn');
    };
    $('asmPlacePart').addEventListener('click', () => placeOn(false));
    $('asmPlaceGroup').addEventListener('click', () => placeOn(true));
    $('asmReset').addEventListener('click', () => { stop(); go(step); });
    $('asmOrderList').addEventListener('click', async (e) => {
      const b = e.target.closest('button[data-step]');
      if (!b) return;
      stop();
      const n = Number(b.dataset.step);
      if (!viewing) await open();
      if (viewing) go(n);
    });
    $('asmStagePrev').addEventListener('click', stopPlayClick(() => go(step - 1)));
    {
      const row = document.querySelector('#asmStageBar .asm-stage-row');
      if (row && !$('asmCamRead')) { // 현재 카메라: 방향(좌우)·높이(위아래 각도)·보고 있는 쪽·부품까지 거리 — 실시간(사용자 지시 2026-10-03)
        const bar = $('asmStageBar');
        const rd = document.createElement('div');
        rd.id = 'asmCamRead'; rd.style.cssText = 'font-size:11px; color:#6b7280; margin:3px 2px 0; line-height:1.3;';
        bar.appendChild(rd);
        let last = '';
        rd.hidden = true;
        setInterval(() => {
          rd.hidden = !isAdm(); if (rd.hidden) return;   // 카메라 정보 줄은 관리자만(사용자 2026-11-30)
          if (!viewing) return;
          const b3 = bridge(); if (!b3 || !b3.camState || !b3.camDistance) return;
          const c = b3.camState(), d = b3.camDistance();
          const deg = (r) => r * 180 / Math.PI;
          const wrap = (a) => ((a + 180) % 360 + 360) % 360 - 180;
          const f0 = (v) => Math.round(v);
          const posOf = (th, ph, tg, r) => [tg[0] + r * Math.sin(ph) * Math.sin(th), tg[1] + r * Math.cos(ph), tg[2] + r * Math.sin(ph) * Math.cos(th)];
          const sideOf = (th) => { const x = Math.sin(th), z = Math.cos(th); return (Math.abs(x) > 0.38 ? (x > 0 ? '+X' : '-X') : '') + (Math.abs(z) > 0.38 ? (z > 0 ? '+Z' : '-Z') : ''); };
          const line = (title, th, ph, pos, ctr, tail) => title + ' · 방향 ' + f0(wrap(deg(th))) + '° · 높이각 ' + f0(90 - deg(ph)) + '° · ' + sideOf(th) + ' 쪽에서 봄 · 카메라 x ' + f0(pos[0]) + ' y(높이) ' + f0(pos[1]) + ' z ' + f0(pos[2]) + ' / 보는 중심 x ' + f0(ctr[0]) + ' y ' + f0(ctr[1]) + ' z ' + f0(ctr[2]) + (tail || '');
          const lines = [];
          if (baseCam && baseCam.step === step) {
            const srcTxt = ''; // 카메라 출처 문구(눈대중·계산 등)는 화면에 적지 않는다 — 모든 카메라는 당연히 교재와 비슷하게 맞춘 것이다(사용자 지시 2026-10-04)
            lines.push(line('교재 시점', baseCam.th, baseCam.ph, posOf(baseCam.th, baseCam.ph, baseCam.target, baseCam.radius), baseCam.target, srcTxt ? ' · ' + srcTxt : ''));
          }
          lines.push(line('지금 시점', c.theta, c.phi, d.pos, d.center, ' · ' + (d.toPart ? d.label + '까지 ' : '화면 중심까지 ') + f0(d.mm) + 'mm'));
          if (baseCam && baseCam.step === step) {
            const dAz = wrap(deg(c.theta) - deg(baseCam.th)), dEl = (90 - deg(c.phi)) - (90 - deg(baseCam.ph));
            lines.push(Math.abs(dAz) < 1 && Math.abs(dEl) < 1 ? '교재 시점과 같은 각도입니다' : '교재 시점과 차이: 방향 ' + (dAz >= 0 ? '+' : '') + f0(dAz) + '° · 높이각 ' + (dEl >= 0 ? '+' : '') + f0(dEl) + '°');
          }
          const txt = lines.join('|');
          if (txt !== last) { rd.innerHTML = ''; lines.forEach((t) => { const dv = document.createElement('div'); dv.textContent = t; rd.appendChild(dv); }); last = txt; }
        }, 250);
      }
      if (row && !$('asmCamCopy')) { // 📷: 지금 보는 각도를 "카메라 N단계: theta … phi …"로 복사 — 교재와 같은 각도로 돌린 뒤 눌러 알려 주면 그 단계 카메라로 저장한다(camSrc user)
        const cb = document.createElement('button');
        cb.type = 'button'; cb.id = 'asmCamCopy'; cb.textContent = '📷 카메라';
        cb.style.cssText = 'padding:6px 12px;font-size:12px;font-weight:600;border-radius:999px;background:var(--panel);border:1px solid var(--panel-border);color:var(--ink);'; // 위 줄 버튼들과 같은 모양
        cb.title = '지금 각도를 이 단계 카메라로 복사'; cb.setAttribute('aria-label', '지금 카메라 각도 복사');
        cb.title = '지금 보이는 모습(방향·높이각·밀기·확대)을 이 단계의 시점으로 저장 — 관리자 전용';
        cb.addEventListener('click', async () => {
          const b2 = bridge(); if (!b2 || !b2.camState) return;
          const c = b2.camState(); const txt = '카메라 ' + step + '단계: theta ' + c.theta.toFixed(3) + ' phi ' + c.phi.toFixed(3);
          try { if (navigator.clipboard) navigator.clipboard.writeText(txt).catch(() => {}); } catch (e) { /* 복사 못 해도 상관없다 */ }
          if (!(window.__ivsIsAdmin && window.__ivsIsAdmin()) || !b2.camStore) { b2.status(txt + ' (복사됨)', 'success'); return; }
          const r3 = (v) => Math.round(v * 1000) / 1000, r1 = (v) => Math.round(v * 10) / 10;
          const cam = { theta: r3(c.theta), phi: r3(c.phi), radius: r1(c.radius), target: c.target.map(r1) };
          const myStep = step;
          try {
            await b2.camStore.save(def.id, myStep, cam);
            savedCams[myStep] = cam; paintStatus();
            baseCam = { step: myStep, th: cam.theta, ph: cam.phi, target: cam.target, radius: cam.radius, src: 'admin' };
            b2.status(myStep + '단계 시점을 저장했습니다. 이제 이 단계를 열면 이 모습으로 보여요.', 'success');
            notice('교재 샷이 저장되었습니다.');
          } catch (e) { b2.status('시점 저장에 실패했어요: ' + e.message, 'error'); }
        });
        { // 📷 카메라는 위 줄(체크·모습 기록 버튼이 있는 줄)로 옮겼다 — 체크 → 카메라 → 모습 기록 순서
          const host = $('asmMarkMove2'), fz = $('asmFreezeBtn'), st0 = $('asmStatusBtn');
          if (host) host.parentNode.insertBefore(cb, fz && fz.parentNode === host.parentNode ? fz : host); else row.appendChild(cb);
          if (st0 && fz && st0.parentNode === fz.parentNode) fz.parentNode.insertBefore(st0, cb);
          paintStatus();
        }
      }
    }
    $('asmStageNext').addEventListener('click', stopPlayClick(() => go(step + 1)));
    $('asmStageSteps').addEventListener('click', (e) => {
      const b = e.target.closest('button[data-step]');
      if (b) { stop(); go(Number(b.dataset.step)); }
    });
    // 이론보기 = 로봇이론(robot-theory.html)의 그 차시 항목을 모달로 연다(값 = 로봇이론의 교재 열쇠). 영상보기 = 차시에 연결한 유튜브 재생, 관리자는 링크 입력·바꾸기(사용자 2026-12-22)
    if ($('asmTheoryBtn')) $('asmTheoryBtn').addEventListener('click', () => { if (lessonCtx) showBox('robot-theory.html?embed&cat=' + encodeURIComponent(lessonCtx.cat) + '&vol=' + lessonCtx.volume + '&no=' + lessonCtx.session, ['다음: 🎥 영상보기', openVideo], 'width:min(96vw,1100px);height:calc(100vh - 80px);'); });
    if ($('asmVideoBtn')) $('asmVideoBtn').addEventListener('click', openVideo);
    $('asmSteps').addEventListener('click', async (e) => {
      const b = e.target.closest('button[data-step]');
      if (!b) return;
      stop();
      const n = Number(b.dataset.step);
      if (!viewing) await open();
      if (viewing) { go(n); }
    });
  });

  // 차시 카드에서 카테고리·권·차시를 바꿀 때마다 design.html이 알려준다 — 맞는 조립 데이터가 있을 때만 버튼을 보여준다.
  window.__ivsAsmId = () => (def && def.id) || '';
  window.__ivsAsmBrand = () => (catAny && catAny.name) || '';
  // 하단 칩(사용자 2026-12-19): 메인보드 조립도의 케이블·완성 화면, 고무줄이 나오는 조립도의 고무줄이 빠졌는지. 해당 없으면 null(칩 안 보임)
  window.__ivsAsmChecked = () => !!(def && (def.prepDone || def.toolPose || def.toolPre || def.violations));   // 빌드가 검사 결과를 담은 조립도인지(하단 칩이 거짓 초록이 안 되게)
  // 큐보 전용(사용자 2026-12-28): DC모터 색 — 메인보드 쪽 플러그·선 L 빨강·R 파랑, 모터 2개면 돌기도 빨강·파랑(5_부품사전 DC모터 색 규칙). 선 판정은 cubo_finish.motor_color_errors 와 같은 식.
  // null = 해당 없음, {bad:[글], unsure:글}
  window.__ivsMotorColor = (d) => {
    const L = 0xef4444, R = 0x38a3ff, sub = (a, b) => a.map((v, i) => v - b[i]), dot = (a, b) => a.reduce((t, v, i) => t + v * b[i], 0), unit = (a) => { const n = Math.hypot(...a) || 1; return a.map((v) => v / n); };
    const n = d.steps.reduce((t, s) => t + (s.parts || []).filter((p) => p.n === 'DC모터').length, 0);
    if (!n) return null;
    const bad = [], lastB = d.finalBands || (d.steps[d.steps.length - 1] || {}).bands || []; let plugs = 0;
    d.steps.map((s, i) => [i + 1 + '번', s.bands || []]).concat([['완성', lastB]]).forEach(([where, b]) => {
      const pl = b.map((q, i) => [q, b[i + 1]]).filter(([q, w]) => q.r === 2.3 && q.pts.length === 3 && w && w.r === 1.4);
      plugs += pl.length;
      if (pl.some(([q, w]) => (q.color !== L && q.color !== R) || w.color !== q.color)) { bad.push(where + ' 선 색 없음'); return; }
      if (pl.length !== 2) return;
      const [q, w] = pl[0], x = unit(sub(q.pts[0], q.pts[1])), dn = sub(w.pts[w.pts.length - 1], w.pts[0]), k = dot(dn, x), y = unit(dn.map((v, i) => k * x[i] - v));
      const z = dot(sub(q.pts[0], pl[1][0].pts[0]), [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]]);
      if (pl[1][0].color === q.color || (Math.abs(Math.abs(z) - 1) < 0.2 && (z > 0) !== (q.color === L))) bad.push(where + ' 선 L·R 바뀜');
    });
    if (n === 2 && ![L, R].every((c) => lastB.some((q) => q.r === 2.75 && q.color === c))) bad.push('모터 돌기 색 없음');
    return { bad, unsure: plugs ? '' : '선 그림 확인 필요' };
  };
  window.__ivsAsmMissing = () => {
    if (!def || !def.steps) return null;
    const steps = def.steps, bands = steps.flatMap((s) => s.bands || []).concat(def.finalBands || []);
    const board = steps.some((s) => (s.parts || []).some((p) => String(p.n || '').startsWith('메인보드')));
    const rubber = /고무밴드|고무줄/.test(String(def.listNote || '') + steps.map((s) => s.note || '').join(' '));
    return { motor: catAny && catAny.name === '큐보' ? window.__ivsMotorColor(def) : null, cable: board ? bands.some((b) => b.r === 0.9) : null, band: rubber ? bands.some((b) => b.color === 0xfacc15) : null, finish: board ? !!(def.finalMark || DRIVE[def.id]) : null,
      // 처음 정리: 칩을 항목별로 따로(사용자 2026-12-23). [이름, 됐는지] — 모터·센서는 그 부품이 있는 작품만(null = 칩 없음), 화면 표시(MARKS)가 붙는지로 본다
      prep: (() => {
        const pd = def.prepDone || {}, marked = (re) => { const ns = steps.flatMap(stepNames).filter((n) => re.test(n)); return ns.length ? ns.every((n) => MARKS.some((m) => m[0] === n)) : null; };
        return [['부품', !!pd.parts], ['창고', !!pd.slots], ['문구', !!(pd.phrases || []).length], ['모터', marked(catAny && catAny.name === '메타' ? /^(DC|서보)모터$/ : /모터(?!혼|선)/)], ['센서', marked(/센서/)]].filter((x) => x[1] !== null);
      })() };
  };
  window.__ivsAssembly = {
    onLessonChange(cat, volume, chapterTitle, session) {
      const box = $('assemblyBox');
      if (!box) return;
      const title = String(chapterTitle || '').trim();
      // 한 차시에 완성작품이 둘 이상이면(스카이 2차시 "말, 로봇") 조립도의 lesson 이 교재 차시 이름이고 work 가 작품 이름이다 — 번호 줄 위 작품 버튼으로 고른다
      const matches = (window.IVS_ASSEMBLIES || []).filter((a) => a.category === cat.name && Number(a.volume) === Number(volume) && (a.lesson || a.chapter) === title);
      const pickKey = cat.name + '|' + volume + '|' + title;
      const picks = window.__ivsWorkPicks = window.__ivsWorkPicks || {};
      const found = matches.find((a) => a.id === picks[pickKey]) || matches[0] || null;
      { const old = $('asmWorkPick'); if (old) old.remove();
        if (matches.length > 1 && $('asmSteps')) {
          const bar = document.createElement('div'); bar.id = 'asmWorkPick'; bar.style.cssText = 'display:flex; gap:6px; margin:0 0 8px;';
          matches.forEach((a) => { const b = document.createElement('button'); b.type = 'button'; b.className = a === found ? '' : 'ghost'; b.textContent = a.work || a.chapter; b.style.cssText = 'flex:1;'; b.dataset.asmWork = a.id;
            b.addEventListener('click', () => { if (a === found) return; picks[pickKey] = a.id; window.__ivsAssembly.onLessonChange(cat, volume, chapterTitle, session); }); bar.appendChild(b); });
          $('asmSteps').parentNode.insertBefore(bar, $('asmSteps'));
        } }
      if (found !== def) closeDrive();
      if (viewing && found !== def) close();
      if (found !== def) { stepStatus = {}; checkVerdicts = {}; posesDB = {}; savedCams = {}; }   // 앞 차시의 ✓·판정·❄·📷 를 새 번호 줄에 그리지 않는다(사용자 2026-12-30, 디펜더 ✓ 가 파워 클리니에 보임)
      def = found; paintDone();
      window.__asmListNote = (found && found.listNote) || ''; // 필요 부품 카드가 안 맞을 때 이유로 보여 준다
      window.__asmQtyOverride = (found && found.qtyOverride) || null;// 조립도 쪽 부품 개수가 책과 다를 때 {부품 이름: 개수}(design.html 의 필요 부품·사용 부품이 이 개수를 기준으로 하고 책 개수는 괄호로만 알린다)
      catId = found ? cat.id : null;
      catAny = cat;
      if (typeof window.__ivsRenderRuleBar === 'function') window.__ivsRenderRuleBar(); // 하단 규칙 바 칩은 브랜드마다 다르다
      lessonSession = Number(session);
      lessonFound = !!found;
      lessonCtx = DESIGN_ONLY ? null : { cat: cat.name, volume: Number(volume), session: Number(session), title };   // 조립도가 없는 차시(0차시 등)도 라벨은 보여 준다
      paintTopCtx();
      syncAllPartsBtn();
      ['asmOrderHead', 'asmOrderList', 'asmSteps'].forEach((id) => { if ($(id)) $(id).style.display = found ? '' : 'none'; });
      if ($('asmTheory')) $('asmTheory').style.display = found || (lessonCtx && lessonCtx.session > 0) ? '' : 'none';
      buildOrderList();
      loadRefs(); // 관리자 전용 교재 참고 그림 버튼(🖼) — 로그인 정보가 늦게 오면 조립 보기를 열 때 한 번 더 시도한다
      if (def) buildStepButtons(); // 번호 줄도 조립 보기를 열기 전부터 보인다
      $('asmRules').innerHTML = (window.IVS_ASSEMBLY_RULES || []).map((r) => '<li>' + r + '</li>').join('');
    },
    isViewing() { return viewing; },
    isAssemblyScreen() { return !DESIGN_ONLY && (ASSEMBLY_ONLY || viewing || lessonFound); },   // 조립도가 있는 차시를 고른 상태 = 조립도 화면(번호를 누르기 전에도) — 위쪽 나가기 버튼·라벨 기준(사용자 2026-10-26)
    setViewSlot(n) { if (!viewing || !def || step < 1 || step >= last()) return; viewSlot = (n === slotOfStep(step) || n === viewSlot) ? null : n; render(); },
    home() { if (!viewing || !def) return; stop(); go(step); },   // 위쪽 "⌂ 처음": 이 번호를 처음 눌렀을 때 모습(부품·시점)으로(사용자 2026-11-30)
  };
  // 지금 고른 차시·번호 — 👩‍🎓 학생 미리보기가 같은 곳을 열 때 쓴다(사용자 2026-12-01 "왜 다른 곳으로 가")
  window.__ivsAsmPlace = () => ({ sel: [...document.querySelectorAll('select')].slice(0, 3).map((x) => x.value), step: viewing ? step : 0 });
  // 분류·권·차시를 고르면 바로 기억한다(0차시처럼 번호가 없는 곳 포함). 목록이 다 바뀐 뒤 읽는다
  document.addEventListener('change', (e) => { if ([...document.querySelectorAll('select')].slice(0, 3).includes(e.target)) setTimeout(saveLast, 0); });
  // 새로고침 버튼으로 다시 열었으면, 보던 차시(분류·권·차시 선택)와 단계를 자동으로 다시 연다
  (function restoreAfterReload() {
    let st = null; try { st = JSON.parse(sessionStorage.getItem('ivs-asm-restore') || 'null'); sessionStorage.removeItem('ivs-asm-restore'); } catch (e) { st = null; }
    if (!st) { try { st = JSON.parse(localStorage.getItem('ivs-asm-last') || 'null'); } catch (e) { st = null; } } // 일반 새로고침: 마지막으로 보던 위치
    // 주소로 바로 열기(?asm=<조립도 id>&step=N — "조립도 띄워줘"): 교재 차시 목록이 도착하면 분류·권·차시를 이 조립도 것으로 맞춘다. 모르는 id·차시를 못 찾으면 그냥 기본 화면.
    const qp = new URLSearchParams(location.search), wantAsm = qp.get('asm');
    if (wantAsm) st = { sel: null, step: Math.max(1, parseInt(qp.get('step'), 10) || 1), asm: wantAsm };
    if (!st || (!wantAsm && !Array.isArray(st.sel))) return;
    let tries = 0;
    const asmSel = () => {   // 조립도 id → [분류 값, 권, 차시 번호]. 아직 모르면(교재 목록 전) null
      const d = (window.IVS_ASSEMBLIES || []).find((x) => x.id === wantAsm);
      if (!d || !window.__ivsFindSession) return null;
      const s0 = document.querySelectorAll('select')[0], o = s0 && [...s0.options].find((x) => x.textContent === d.category);
      const i = o ? window.__ivsFindSession(o.value, d.volume, d.lesson || d.chapter) : -1;
      return i >= 0 ? [o.value, String(d.volume), String(i)] : null;
    };
    const timer = setInterval(() => {
      tries++;
      if (wantAsm && !st.sel) { st.sel = asmSel(); if (!st.sel) { if (tries > 120) clearInterval(timer); return; } }
      const sels = [...document.querySelectorAll('select')].slice(0, 3);
      const ready = sels.length === 3 && sels[2].options.length > 1 && sels[0].querySelector('option[value="' + st.sel[0] + '"]:not([data-nobook="1"])');   // 교재 없는 로봇은 다시 열지 않는다
      if (ready) {
        clearInterval(timer);
        [0, 1, 2].forEach((k) => { if (sels[k].value !== st.sel[k]) { sels[k].value = st.sel[k]; sels[k].dispatchEvent(new Event('change', { bubbles: true })); } });
        let t2 = 0; const timer2 = setInterval(() => { t2++; const b = document.querySelector('#asmSteps button[data-step="' + st.step + '"]'); if (b) { clearInterval(timer2); b.click(); } else if (t2 > 40) clearInterval(timer2); }, 250);
      } else if (tries > 60) clearInterval(timer);
    }, 250);
  })();
})();
