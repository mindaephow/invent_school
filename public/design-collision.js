// 부품끼리 겹침 검사 — 설계 화면에서 부품이 서로를 통과하지 못하게 한다(사용자 지시: "홀에 돌기가 끼워질 순
// 있지만 그 이상의 겹쳐짐은 안 된다"). 부품 몸통을 기울어진 상자(OBB)로 근사해서 검사하고, 돌기·리벳·축처럼
// 홀에 들어가는 부분은 몸통에 넣지 않는다(= 홀에 끼우는 것은 겹침으로 세지 않는다). three.js에 의존하지 않는 순수 수학.
(function () {
  // 기어 물림 — 큐보 기어는 이빨 끝 지름이 모델 크기(dims)로 나오고(큰기어 46·작은기어 17.6), 이빨 깊이는 약 2.5mm(GEAR_TOOTH, 위 coreBoxes 가 상자 반폭을 줄이는 값과 같다).
  //   피치 반지름 합 = 끝 반지름 합 − 이빨 깊이(강아지 30번 실측: 22+7.9=29.9, 끝 합 31.8). 두 기어가 같은 축 방향(평행)이고 중심 거리가 이 피치 합보다 GEAR_MESH_SLACK 넘게 짧지 않으면(= 파고든 깊이 ≤ 이빨 깊이+여유) 정상 물림이라 겹침이 아니다.
  //   상자(회전한 정사각 판)로 재면 비스듬한 모서리가 이웃 기어를 파고들어 5mm 오탐이 났다(2026-11 강아지 30·36번) → 기어끼리는 원판 두 개로 잰다.
  const GEAR_TOOTH = 2.5, GEAR_MESH_SLACK = 0.5, GEAR_PARALLEL = 0.996;
  // EQ로봇(큐보와 같은 방식: 돌기를 뺀 몸통만, 사용자 2026-12-05). 평면 프레임은 x·z 평면, 두께 y. 프레임 가장자리 2.1mm(홈 반지름)는 다른 프레임 홈이 무는 자리라 몸통에서 뺀다.
  const EQ_NOTCH = 2.1, EQ_SLOT = 1.75;   // 끝 홈은 판 두께(3.5)를 눌러 문다(홈 2.9) → 판 반두께까지는 겹침이 아니다
  // 꺾인·둥근 프레임: [구멍 x, z, 칸 방향(도, 로컬 y축)] — 부품 DB 연결점 좌표. 양 끝 칸은 홈(갈라진 두 갈래)
  const EQ_CHAINS = {
    '1×9 굴절 프레임': [[-44.42, 26.84, 0], [-31.42, 26.84, 0], [-18.42, 26.84, 0], [-2.8, 20.37, 45], [6.39, 11.18, 45], [15.59, 1.99, 45], [24.78, -7.2, 45], [33.97, -16.4, 45], [43.16, -25.59, 45]],
    '1×6 굴절 프레임': [[-30.63, 13.05, 0], [-17.63, 13.05, 0], [-4.63, 13.05, 0], [10.99, 6.58, 45], [20.18, -2.61, 45], [29.38, -11.8, 45]],
    '1×6 둥근 프레임': [[-25.85, 19.95, 0], [-12.25, 18.15, 15], [0.43, 12.9, 30], [11.32, 4.55, 45], [19.68, -6.34, 60], [24.93, -19.02, 75]],
  };
  // EQ 치수는 교재 사진 추정이고 브릭 몸통 12.8 ↔ 구멍 간격 13 차이가 쌓이므로, 상자 반치수를 EQ_FIT 만큼 줄여 0.7mm 까지의 맞닿음은 겹침으로 세지 않는다(2026-12-05 실제 3D 모양 계산에서 0.6mm 이하만 나온 1·4차시).
  const EQ_FIT = 0.35;
  function eqBoxes(n, sx, sy, sz) {
    const list = eqShapes(n, sx, sy, sz);
    return list && list.map((b) => ({ ...b, h: b.h.map((v) => Math.max(v - EQ_FIT, 0.3)), ...(b.rd ? { rd: b.rd - EQ_FIT } : {}) }));
  }
  function eqShapes(n, sx, sy, sz) {
    const one = (c, h, more) => ({ c, h, ...more }), W = 6.4 - EQ_NOTCH, T = 1.75;
    const is = (a, b, c) => Math.abs(sx - a) < 0.2 && Math.abs(sy - b) < 0.2 && Math.abs(sz - c) < 0.2;   // 큐보와 이름이 같은 부품은 EQ 크기일 때만
    const round = (r, hy) => [one([0, 0, 0], [r, hy, r], { rd: r })];
    if (/^\d+×\d+판$|삼각형 판$|반원형 판$/.test(n)) {
      if (/삼각|반원/.test(n)) {
        const at = /정삼각/.test(n) ? [[-13, 13], [0, 13], [13, 13], [-6.5, 1.7], [6.5, 1.7], [0, -9.5]]
          : /3×3 직삼각형/.test(n) ? [[-16.4, 16.4], [-3.4, 16.4], [9.6, 16.4], [-16.4, 3.4], [-3.4, 3.4], [-16.4, -9.6]]
          : /3×4 직삼각형/.test(n) ? [[-20.4, 15.8], [-7.4, 15.8], [5.6, 15.8], [18.6, 15.8], [-20.4, 2.8], [-7.4, 2.8], [5.6, 2.8], [-20.4, -10.2]]
          : [[-13, 9.7], [0, 9.7], [13, 9.7], [0, 0], [0, -9.1], [-11, -3.3], [11, -3.3]];
        return at.map(([x, z]) => one([x, 0, z], [5, 0.75, 5]));
      }
      return [one([0, 0, 0], [sx / 2, 0.75, sz / 2])];
    }
    if (/^1구 부싱$/.test(n)) return round(4.25, T);
    if (/^[23]구 부싱$/.test(n)) return [one([0, 0, 0], [sx / 2, T, 4.25])];
    if (n === '축 연결 부싱') return round(4, 6.5);
    if (n === '고무링') return round(4.7, 2.5);
    if (n === '기둥연결부') return round(5, 8);
    if (n === '캐터필러 롤러') return round(13.5, 8);
    if (n === '캐터필러 마디') return [one([0, 0, 0], [5, 1.25, 13])];
    if (n === '캐터필러 스프로킷') return round(27, 2);
    if (n === '보조바퀴' && is(27, 5, 27)) return round(13.5, 2.5);
    if (n === '큰바퀴' && is(67, 15, 67)) return round(33.5, 7.5);
    if (n === '중간바퀴' && is(52, 14, 52)) return round(26, 7);
    if (n === '큰기어' && is(41.5, 4, 41.6)) return [one([0, 0, 0], [18.25, 2, 18.25], { rd: 20.75, gear: true, teeth: 30 })];
    if (n === '작은기어' && is(15.2, 4, 15.6)) return [one([0, 0, 0], [5.1, 2, 5.1], { rd: 7.6, gear: true, teeth: 10 })];
    if (n === '고무신발' && is(27, 8, 22)) return [one([0, 0, 0], [13.5, 4, 11])];
    if (n === 'DC모터' && is(59, 29.5, 45)) return [one([0, -1.75, 0], [26, 13, 19])];
    if (/^(IR센서|적외선\(IR\)센서|LED모듈|리모컨수신센서|부저모듈)$/.test(n) && is(38, 17, 12.8)) return [one([0, 1.75, 0], [19, 6.75, 6.4])];
    if (n === '터치센서' && is(47.1, 19.8, 25.6)) return [one([-4.05, 0, 0], [19, 6.4, 6.4])];
    if (n === '건전지 박스' && is(62, 18, 70)) return [one([0, 0, 0], [31, 9, 35])];
    if (n === '유선리모컨') return [one([0, 0, 0], [26, 10, 63])];
    if (n === '25mm 부싱축') return [one([-11, 0, 0], [1.5, 3.75, 3.75])];
    // 구멍에 끼우는 부분뿐인 부품과 휘는 선·공구는 몸통이 없다
    if (/^(축\(소\)|50mm 축\(중\)|75mm 축\(대\)|DC 모터 축|프레임 연결핀|모터 연결선|건전지팩 연결선|드라이버|스패너|핀빼기 공구|M4×8볼트\(소\)|M4×12볼트\(대\))$/.test(n)) return [];
    if (n === '3×3 ㄱ자 프레임') return [one([0, 0, -13], [19.4, T, W]), one([-13, 0, 0], [W, T, 19.4])];
    if (n === '2×3 T자 프레임') return [one([0, 0, 6.5], [19.4, T, W]), one([0, 0, -6.5], [W, T, 6.4])];
    if (n === '5×5 십자 프레임') return [one([0, 0, 0], [32.4, T, W]), one([0, 0, 0], [W, T, 32.4])];
    if (n === '1×5 서보굴절 프레임') return [one([-20.45, -1.75, 0], [11.95, T, W]), one([13.9, 1.75, 0], [18.5, T, W])];
    // 끝 홈(두 갈래): 끝 구멍 중심에서 바깥 끝까지(6.4)는 가운데 홈 폭 2·EQ_SLOT(판 두께 3.5)를 비운 두 갈래 — 홈끼리 직각으로 무는 EQ 기본 결합이 겹침으로 안 나오게(EQ_CHAINS 끝 칸과 같은 식, 사용자 2026-12-05)
    const prongs = (c, h, ax, wAx) => [-1, 1].map((k) => { const cc = c.slice(), hh = h.slice(); cc[wAx] = c[wAx] + k * (EQ_SLOT + h[wAx]) / 2; hh[wAx] = (h[wAx] - EQ_SLOT) / 2; return one(cc, hh); });
    if (n === '1×2 직각프레임') return [one([1.4, -8.82, 0], [5.6, T, W]), ...prongs([-7.4, -8.82, 0], [3.2, T, W], 0, 2),
      one([8.82, -1.4, 0], [T, 5.6, W]), ...prongs([8.82, 7.4, 0], [T, 3.2, W], 1, 2)];
    if (n === '1×2 둔각프레임') {   // 평평한 팔 끝(h1 → 끝)과 꺾인 팔 끝(h2 → 끝)도 두 갈래 홈(90° 와 같음, 강아지 앞발 2026-12-05)
      const fork = (c, hx, o) => [-1, 1].map((k) => one([c[0], c[1], k * (EQ_SLOT + W) / 2], [hx, T, (W - EQ_SLOT) / 2], o));
      return [one([-4.3, -6.6, 0], [6.5, T, W]), ...fork([-14, -6.6], 3.2),
        one([7.209, -1.591, 0], [5.925, T, W], { rz: 45 }), ...fork([13.29, 4.49], 2.675, { rz: 45 })];
    }
    if (/^\d단브릭$/.test(n)) return [{ c: [0, 0, 0], h: [sx / 2, 6.4, sz / 2] }];   // 위아래 돌기 제외
    if (n === '4면 돌기' || n === '6면 돌기') return [[6.4, 3.5, 4.7], [3.5, 6.4, 4.7], [4.9, 4.9, 4.7]].map((h) => ({ c: [0, 0, 0], h }));   // 같은 몸통(두께 9.4, 두께 방향 모서리를 깎은 8각)
    if (/^(작은|큰) 기둥$/.test(n)) return [{ c: [0, 0, 0], h: [sx / 2 - 3.5, sy / 2, sz / 2] }];
    if (/^[2-9]×\d+ 프레임$/.test(n)) return [{ c: [0, 0, 0], h: [sx / 2, 1.75, sz / 2] }];
    const chain = EQ_CHAINS[n], w = 6.4 - EQ_NOTCH;
    if (chain) return chain.flatMap(([x, z, a], i) => {
      const r = a * Math.PI / 180, at = (u, v) => [x + u * Math.cos(r) + v * Math.sin(r), 0, z - u * Math.sin(r) + v * Math.cos(r)];
      const out = i === 0 ? -1 : i === chain.length - 1 ? 1 : 0;
      if (!out) return [{ c: [x, 0, z], h: [6.4, 1.75, w], ry: a }];
      return [{ c: at(-3.2 * out, 0), h: [3.2, 1.75, w], ry: a }, ...[-1, 1].map((k) => ({ c: at(3.2 * out, k * (EQ_SLOT + w) / 2), h: [3.2, 1.75, (w - EQ_SLOT) / 2], ry: a }))];
    });
    if (/^1×\d+ (서보)?프레임$/.test(n)) {   // 돌기(위로 나온 둥근 부분)는 제외, 양 끝 칸 바깥 절반(끝 구멍 → 끝 6.4)은 두 갈래 홈
      const cy = -(sy - 3.5) / 2, mid = Math.max(sx / 2 - 6.4, 0.3);
      return [one([0, cy, 0], [mid, 1.75, w]), ...[-1, 1].flatMap((s) => prongs([s * (mid + 3.2), cy, 0], [3.2, 1.75, w], 0, 2))];
    }
    if (/^1×\d+ (서보)?링크 프레임$/.test(n)) return [{ c: [0, -(sy - 3.5) / 2, 0], h: [sx / 2, 1.75, w] }];
    return undefined;
  }
  // 속이 빈 원통(바퀴 테·허브 관·스프라켓 고리)을 반지름 방향 쐐기 상자로 근사한다(큐보 바퀴류·보어, 사용자 지시 2026-12-10: 부시가 중간바퀴 허브 속에 들어가도 경고가 없었다). 축 = 모델 y, 반지름 rIn~rOut, y0~y1.
  //   층마다 바깥 모서리가 반지름 rOut 원 위에 오고(상자 바깥 면 = rOut·cos(π/n), 접선 반폭 = rOut·sin(π/n)) 안쪽 면은 rIn 원에 접한다 → 상자는 항상 고리 안에만 있다(빈 구멍·바깥으로 삐져나오지 않음 = 오탐 0). 대신 비는 곳은 바깥 호 쪽 최대 rOut·(1−cos(π/n))(n=24 에서 0.0086·rOut, 반지름 38 이면 0.33mm)와 안쪽 접선 면과 원 사이 쐐기(≈반폭²/2rIn).
  //   rIn ≤ 0 이면 꽉 찬 원판(rd 원기둥). 층 = 안/바깥 반지름 비 1.5(r 12 이하는 2.2) 이하로 나눈다.
  function ringBoxes(rIn, rOut, y0, y1, n) {
    const yc = (y0 + y1) / 2, hy = (y1 - y0) / 2;
    if (rIn <= 0) return [{ c: [0, yc, 0], h: [rOut, hy, rOut], rd: rOut }];
    n = n || (rOut > 12 ? 24 : 16);
    const k = Math.max(1, Math.ceil(Math.log(rOut / rIn) / Math.log(rIn > 12 ? 1.5 : 2.2))), out = [], half = Math.PI / n;
    for (let l = 0; l < k; l++) {
      const a = rIn * Math.pow(rOut / rIn, l / k), b = rIn * Math.pow(rOut / rIn, (l + 1) / k), ob = b * Math.cos(half), w = b * Math.sin(half);
      const rm = (a + ob) / 2;
      for (let i = 0; i < n; i++) {
        const phi = ((i + 0.5) * 2 * Math.PI) / n;
        out.push({ c: [rm * Math.cos(phi), yc, rm * Math.sin(phi)], h: [(ob - a) / 2, hy, w], ry: (-phi * 180) / Math.PI });
      }
    }
    return out;
  }
  // 부품 이름과 3D 모델 크기(가운데 기준)로 몸통 상자 목록을 만든다. 규칙이 없는 부품은 null(검사 안 함).
  // 상자: { c: [x, y, z](부품 가운데 기준 중심), h: [반치수 x, y, z] } — 모델 로컬 좌표.
  let HOLES = null;   // 이름 → 연결점 구멍 목록(부품 DB conn) — 호출자가 setHoles 로 넣는다
  function setHoles(conn) { HOLES = {}; for (const k of Object.keys(conn || {})) if (conn[k] && conn[k].holes && conn[k].holes.length) HOLES[k] = conn[k].holes; }
  function coreBoxes(name, dims) {
    const b = coreBoxesRaw(name, dims), hs = HOLES && HOLES[String(name || '')];
    if (b && hs) b.forEach((x) => { x.holes = hs; });
    return b;
  }
  // ── 메타 부품(사용자 2027-01-02 "부품은 부품규격 그대로 그 모양대로"): 부품 DB STL 을 잰 모양 — 둥근 바퀴·빈 속·꺾임·두께 그대로, 돌기(서포트 수나사)는 뺀다. 크기가 0.3 안으로 맞는 메타 부품만(같은 이름의 큐보·EQ 부품은 안 건드린다).
  //   이동 길 검사(violations_meta.py)도 이 목록을 그대로 읽는다(brand_shapes.js) — 화면과 검사가 같은 모양을 본다.
  // y 축 원통(반지름 r, y0~y1)을 상자 3개로(모서리가 모두 원 위 → 원 밖으로 안 나간다)
  const disc = (r, y0, y1, more) => [22.5, 45, 67.5].map((a) => Object.assign({ c: [0, (y0 + y1) / 2, 0], h: [r * Math.cos(a * Math.PI / 180), (y1 - y0) / 2, r * Math.sin(a * Math.PI / 180)] }, more));
  // 육각(평평한 면 ±z, 꼭짓점 ±x): 반지름 안 rIn(0=꽉 참) ~ 면 거리 af
  const hexRing = (rIn, af, y0, y1) => [0, 60, 120, 180, 240, 300].map((d) => { const a = d * Math.PI / 180, rm = (rIn + af) / 2; return { c: [rm * Math.sin(a), (y0 + y1) / 2, rm * Math.cos(a)], h: [af / Math.sqrt(3), (y1 - y0) / 2, (af - rIn) / 2], ry: d }; });
  const bx = (c, h, more) => Object.assign({ c, h }, more);
  // 얇은 판 상자(반두께 1.5 이하)에 부품 DB 구멍을 뚫는다 — 판 법선과 같은 방향의 구멍을 같은 넓이의 네모(반폭 0.886r)로 비우고 남은 띠를 상자로 나눈다
  function drill(box, holes) {
    const h = box.h, t = [0, 1, 2].reduce((a, i) => (h[i] < h[a] ? i : a), 0);
    if (h[t] > 1.5 || box.pin || !holes) return [box];
    const u = t === 0 ? 1 : 0, v = t === 2 ? 1 : 2;
    const z = (box.rz || 0) * Math.PI / 180, cs = Math.cos(z), sn = Math.sin(z);
    const inv = (p) => [cs * p[0] + sn * p[1], cs * p[1] - sn * p[0], p[2]], fwd = (p) => [cs * p[0] - sn * p[1], sn * p[0] + cs * p[1], p[2]];
    const cut = [];
    for (const o of holes) {
      const p = inv(o.pos.map((x, i) => x - box.c[i])), d = inv(o.dir), a = 0.886 * o.r;
      if (Math.abs(d[t]) < 0.99 || Math.abs(p[t]) > h[t] + (o.len || 0) / 2 + 0.5 || Math.abs(p[u]) >= h[u] || Math.abs(p[v]) >= h[v]) continue;
      cut.push([p[u] - a, p[u] + a, p[v] - a, p[v] + a]);
    }
    if (!cut.length) return [box];
    const edges = [...new Set([-h[v], h[v], ...cut.flatMap((c) => [c[2], c[3]])].map((x) => Math.round(Math.max(-h[v], Math.min(h[v], x)) * 100) / 100))].sort((a, b) => a - b);
    const out = [];
    for (let k = 0; k + 1 < edges.length; k++) {
      const v0 = edges[k], v1 = edges[k + 1], mid = (v0 + v1) / 2; if (v1 - v0 < 0.02) continue;
      let at = -h[u];
      const row = cut.filter((c) => c[2] < mid && c[3] > mid).sort((a, b) => a[0] - b[0]);
      for (const c of [...row, [h[u], h[u]]]) {
        if (c[0] - at > 0.02) {
          const p = [0, 0, 0], hh = [0, 0, 0]; p[u] = (at + c[0]) / 2; p[v] = mid; hh[u] = (c[0] - at) / 2; hh[v] = (v1 - v0) / 2; hh[t] = h[t];
          out.push(Object.assign({}, box, { c: fwd(p).map((x, i) => x + box.c[i]), h: hh }));
        }
        at = Math.max(at, c[1]);
      }
    }
    return out;
  }
  function metaShapes(n, sx, sy, sz) {
    const b = metaSolid(n, sx, sy, sz);
    return b && n !== '중간바퀴' && HOLES && HOLES[n] ? b.flatMap((x) => drill(x, HOLES[n])) : b;
  }
  function metaSolid(n, sx, sy, sz) {
    const is = (a, b, c) => Math.abs(sx - a) < 0.3 && Math.abs(sy - b) < 0.3 && Math.abs(sz - c) < 0.3;
    const pitch = (x) => Math.abs((x + 2) / 10 - Math.round((x + 2) / 10)) < 0.02;   // 메타 프레임 = 두께 2 · 가로세로 10k−2
    if ((n === '메인프레임' || /^\d+프레임$/.test(n)) && Math.abs(sy - 2) < 0.05 && pitch(sx) && pitch(sz)) return [bx([0, 0, 0], [sx / 2, 1, sz / 2])];
    if ((n === '22브라켓' || n === '23브라켓') && is(19.5, 19.5, 9)) return [bx([0, -9.25, 0], [9.75, 0.5, 4.5]), bx([9.25, 0, 0], [0.5, 9.75, 4.5])];
    if (n === '26브라켓' && is(59.5, 19.5, 9)) return [bx([0, -9.25, 0], [29.75, 0.5, 4.5]), bx([29.25, 0, 0], [0.5, 9.75, 4.5])];
    if (n === '39브라켓' && is(19.5, 9.5, 19)) return [bx([0, -4.25, 0], [9.75, 0.5, 9.5]), bx([9.25, 0, 0], [0.5, 4.75, 9.5])];
    if (n === '135브라켓' && is(33.3, 14.5, 9)) return [bx([6.89, -6.75, 0], [9.75, 0.5, 4.5]), bx([-9.96, 0.57, 0], [8.95, 0.5, 4.5], { rz: 135 })];   // 45° 날개는 둥근 꺾임만큼 짧게
    if (/^(5볼트|8볼트|링크볼트|32모터볼트)$/.test(n) && Math.abs(sx - 5) < 0.3 && Math.abs(sz - 5) < 0.3) {   // 머리 1.2(r2.5 0.6 + r1.9 0.6) · 몸통 r1.5. 구멍을 지나는 겹침만 뺀다(pin)
      if (!HOLES) return null;
      const t = sy / 2, b = t - 1.2, pin = { pin: true };
      return [...disc(2.5, b, b + 0.6, pin), ...disc(1.9, b + 0.6, t, pin), ...disc(1.5, -t, b, pin)];
    }
    if (n === '너트' && is(5, 2, 4.3)) return hexRing(1.5, 2.15, -1, 1);
    if (/^\d+서포트$/.test(n) && Math.abs(sx - 5) < 0.3 && Math.abs(sz - 4.3) < 0.3) return hexRing(1.5, 2.15, -sy / 2 + 4.95, sy / 2);   // 육각 기둥(위는 암나사 r1.5), 아래 수나사(돌기)는 뺀다
    if (n === '중간바퀴' && is(64, 24, 64)) return [...ringBoxes(21, 32, -12, 12), ...ringBoxes(19, 21, -11, 11), ...ringBoxes(4.5, 19, 8, 11), ...ringBoxes(2.3, 4.5, -11.5, 11.5)];   // 타이어 · 휠 통 · 바깥(+y) 살 판 · 축 관. 안쪽(−y)은 비어 있다
    if (n === '작은바퀴' && is(42, 9, 42)) return [bx([0, 2.5, 0], [15, 1, 15]), ...[1, -1].map((s) => bx([s * 18, 0, 0], [3, 4.5, 21])), ...[1, -1].map((s) => bx([0, 0, s * 18], [15, 4.5, 3])),
      ...[1, -1].map((s) => bx([s * 3.55, -2, 0], [1.05, 3.5, 4.6])), ...[1, -1].map((s) => bx([0, -2, s * 3.55], [2.5, 3.5, 1.05]))];
    if (n === 'DC모터' && is(57, 37, 20)) return [bx([0, -1.5, 0], [18.5, 17, 10]), bx([25, 7, 0], [3.5, 1.5, 10]), bx([-25, 7, 0], [3.5, 1.5, 10])];   // 몸통 + 귀 2
    if (n === '서보모터' && is(57, 36, 20)) return [bx([0, -1, 0], [20, 17, 10]), bx([23.5, 7.5, 0], [3.5, 1.5, 10]), bx([-23.5, 7.5, 0], [3.5, 1.5, 10])];
    if (n === '모터 혼' && is(22, 9, 12.2)) return [bx([0, -1.5, 0], [11, 1, 6.1]), bx([5.5, -3.5, 5.35], [5.5, 1, 0.75]), bx([5.5, -3.5, -5.35], [5.5, 1, 0.75]), ...ringBoxes(2.5, 6, -0.5, 4.5).map((x) => Object.assign(x, { c: [x.c[0] + 4.7, x.c[1], x.c[2]] }))];   // 판 2 · 아래 턱 2 · 둥근 보스(r6, 육각 홈)
    if (n === '경첩' && is(30, 6, 28)) return [bx([0, -0.75, 8.5], [15, 0.75, 5.5]), ...[22.5, 45, 67.5].map((a) => bx([0, 0, 0], [15, 3 * Math.sin(a * Math.PI / 180), 3 * Math.cos(a * Math.PI / 180)])), bx([0, -0.75, -8.5], [15, 0.75, 5.5])];   // 날개 1.5 · 통 r3 · 날개
    if (n === '건전지 케이스' && is(75, 13, 71)) return [bx([0, -5.5, 0], [37.5, 1, 32.5]), bx([0, 1, 0], [32, 5.5, 35.5])];   // 구멍 날개 + 몸통
    if ((n === '메인보드1' || n === '메인보드2') && is(75, 12, 71)) return [bx([0, -5, 0], [37.5, 1, 32.5]), bx([0, 0.5, 0], [32, 5.5, 35.5])];
    return null;
  }
  function coreBoxesRaw(name, dims) {
    const n = String(name || '');
    const sx = dims[0], sy = dims[1], sz = dims[2];
    const eqb = eqBoxes(n, sx, sy, sz); if (eqb) return eqb;
    const metab = metaShapes(n, sx, sy, sz); if (metab) return metab;
    if (n === '기어 프레임') { const r = sx / 2 - GEAR_TOOTH; return [{ c: [0, 0, 0], h: [r, sy / 2, r], rd: r }]; }   // 톱니 원판 — 정사각 상자면 빈 모서리가 이웃 블록·프레임을 파고든 것으로 나온다(장갑차 29번, 2026-12-28)
    // 꺾인 프레임은 정사각·직사각 통상자로 보면 빈 모서리까지 몸통으로 계산돼 이웃 부품과 겹친 것으로 나온다 → 팔마다 상자로 나눈다.
    //   90도 프레임(30×5×30): 구멍 열이 x=−10(z 방향 팔)·z=−10(x 방향 팔), 팔 너비 10mm.
    if (/^90도 프레임/.test(n)) return [{ c: [-sx / 2 + 5, 0, 0], h: [5, sy / 2, sz / 2] }, { c: [0, 0, -sz / 2 + 5], h: [sx / 2, sy / 2, 5] }];
    //   135도 프레임(83.3×5×33.3): 곧은 팔 = 구멍 h4~h9(z=11.5, x −13.5~36.5), 꺾인 팔 = h4→h1 방향 45°(−0.707, −0.707)로 29.7mm + 끝 여백 5mm. 팔 너비 10mm. (연결점 구멍 좌표 기준)
    if (/^135도 프레임/.test(n)) return [{ c: [14.142, 0, 11.642], h: [27.5, sy / 2, 5] }, { c: [-25.732, 0, -0.732], h: [17.5, sy / 2, 5], ry: -45 }];   // 2026-11-17: 상자를 연결점 구멍 좌표 그대로로 고침(구멍 줄 z 11.642·h4 x −13.358·h9 x 36.642+5) — 예전 z 11.5 는 0.142mm 판 쪽으로 치우쳐 판 가장자리에 붙은 프레임이 판과 0.14mm 겹친 것으로 나왔다(포뮬러원 9번~)   // 긴 팔 상자는 꺾임 구멍 h4(x −13.36)에서 시작한다 — 뒤로 5mm 더 두면 상자 모서리가 실제 둥근 꺾임보다 2mm 나와 판 위의 프레임이 판과 겹친다고 나왔다(배틀로봇 7·8번, 2026-11-13)
    //   반원프레임(약 70×5×32): 통상자로 보면 호 안쪽 빈 곳까지 몸통이 돼 그 안에 들어온 직선 프레임이 겹친 것으로 나온다 → 호 띠를 짧은 상자(접선 방향으로 기울인 것) 여러 개 + 양 끝 발 상자로 나눈다.
    //   호: 구멍 9개가 현 10mm 간격(반지름 R≈31.27), 양 끝 구멍 x=±30, 띠 폭 = 가로 크기/2−30 (구멍 중심 ±W). 꼭대기(x=0)가 모델 −z 쪽, 호 중심 z = −sz/2 + R + W. 점은 (x, z)=(R·sin a, zc − R·cos a), 접선 상자는 ry=−a.
    if (/^반원프레임/.test(n)) {
      const R = 31.27, W = Math.max(sx / 2 - 30, 1), chord = 10, delta = 2 * Math.asin(chord / 2 / R), phiEnd = 4 * delta, zc = -sz / 2 + R + W, seg = 2 * 4 * 2, boxes = [];
      for (let i = 0; i < seg; i++) {
        const a0 = -phiEnd + (2 * phiEnd * i) / seg, a1 = -phiEnd + (2 * phiEnd * (i + 1)) / seg, am = (a0 + a1) / 2;
        boxes.push({ c: [R * Math.sin(am), 0, zc - R * Math.cos(am)], h: [(R - W) * Math.tan((a1 - a0) / 2), sy / 2, W], ry: (-am * 180) / Math.PI });
      }
      const zh = zc - R * Math.cos(phiEnd), foot = sz / 2 - zh; // 끝 구멍 아래로 곧은 발(폭 2W)
      if (foot > 0.1) for (const sgn of [-1, 1]) boxes.push({ c: [sgn * R * Math.sin(phiEnd), 0, zh + foot / 2], h: [W, sy / 2, foot / 2] });
      return boxes;
    }
    // 스카이 로보 ㄱ 프레임(39×3.5×39): 팔 너비 13 — h1~h3 줄(z=−13, x 방향 팔)과 h3~h5 줄(x=13, z 방향 팔)만 몸통, 안쪽 빈 곳은 비운다
    if (n === 'ㄱ 프레임') return [{ c: [0, 0, -13], h: [sx / 2, sy / 2, 6.5] }, { c: [13, 0, 6.5], h: [6.5, sy / 2, 13] }];
    // 스카이 로보 굴절 프레임(114.2×3.5×40): 곧은 팔 = h1 끝 여백~꺾이는 점(h6 에서 9.2mm 뒤: x 23.577, z −13.519), 꺾인 팔 = 그 점에서 45° 41.7mm(h7 은 9.2mm, 끝 여백 6.5mm). 팔 너비 13mm(연결점 구멍 좌표 기준) — L자 안쪽 빈 곳은 비운다
    // 스카이 1열 1구 프레임 커넥터(ㄱ자 19×19×13): 윗판(y −9.5~−6.5)과 옆벽(x −9.5~−6.5) 두 조각 — 안쪽 빈 곳은 비운다
    if (n === '1열 1구 프레임 커넥터' && Math.abs(sx - 19) < 1.5 && Math.abs(sy - 19) < 1.5) return [{ c: [0, -8, 0], h: [9.5, 1.5, 6.5] }, { c: [-8, 0, 0], h: [1.5, 9.5, 6.5] }, { c: [-5, -5, 0], h: [1.5, 1.5, 6.5] }];   // 셋째 = 안쪽 모서리 턱
    if (/^굴절 프레임/.test(n) && Math.abs(sx - 114.2) < 1.5) return [{ c: [-16.77, 0, -13.519], h: [40.35, sy / 2, 6.484] }, { c: [38.32, 0, 1.22], h: [20.85, sy / 2, 6.484], ry: -45 }];
    if (/프레임/.test(n)) return [{ c: [0, 0, 0], h: [sx / 2, sy / 2, sz / 2] }];
    const block = n.match(/(\d+)단블록/);
    // N단블록: 몸통은 길이 10mm×N, 두께 10mm — 앞뒤 면의 돌기(양쪽 5mm)와 양 끝 돌기(5mm)는 제외
    if (block) return [{ c: [0, 0, 0], h: [Math.min(10 * Number(block[1]), sx) / 2, sy / 2, 5] }];
    // ㄴ자 브라켓: 바닥 팔(두께 5mm) + 세로 팔(두께 5mm, 모델 −z 끝). 안쪽 빈 공간은 비워 둔다.
    // 큐보 135도 브라켓(43×18.5×10): 1mm 판 두 장 — 눕힌 날개(구멍 h1·h2)와 45° 꺾인 날개(h3~h5). ㄴ자 상자로 보면 꺾인 날개에 붙인 프레임이 겹침으로 나온다(remotefan 27·28번)
    if (n === '135도 브라켓' && Math.abs(sx - 43) < 1.5 && Math.abs(sy - 18.5) < 1.5 && Math.abs(sz - 10) < 1.5) return [{ c: [9.02, -8.766, 0], h: [12.5, 0.5, 5] }, { c: [-12.32, 0.073, 0], h: [12.5, 0.5, 5], rz: -45 }];
    if (/브라켓/.test(n)) return [
      { c: [0, -sy / 2 + 2.5, 0], h: [sx / 2, 2.5, sz / 2] },
      { c: [0, 0, -sz / 2 + 2.5], h: [sx / 2, sy / 2, 2.5] },
    ];
    // 눈블록: 모델 아래쪽(y 0~2)의 둥근 판만 몸통 — 위쪽 돌기(프레임 구멍에 꽂는 쪽)는 제외. 판 두께는 등록 모델 실측 2mm(2026-11-05, 예전 2.5 는 프레임에 0.5mm 겹쳐 보였다)
    if (/눈블록/.test(n)) return [{ c: [0, -sy / 2 + 1, 0], h: [sx / 2, 1, sz / 2], rd: sx / 2 }];   // rd: 둥근 부품(원기둥 반지름, 축 = 모델 y) — 상자 모서리는 비어 있다
    // 기어: 이빨 끝까지 통짜 상자로 보면 맞물리는 두 기어(중심 간격 = 피치 반지름 합 < 상자 반폭 합)가 항상 겹쳐 막힌다 → 이빨 깊이(2.5mm)만큼 평면 반폭을 줄여 맞물림 높이까지 들어갈 수 있게 한다(사용자 지시 2026-10-12: 큰기어가 작은기어 높이까지 들어가야 한다).
    if (/기어/.test(n)) return [{ c: [0, 0, 0], h: [Math.max(sx / 2 - GEAR_TOOTH, 1), sy / 2, Math.max(sz / 2 - GEAR_TOOTH, 1)], rd: sx / 2, gear: true, ...(CUBO_GEAR[n] && Math.abs(sx - CUBO_GEAR[n].d) < 0.3 ? { teeth: CUBO_GEAR[n].teeth, prof: CUBO_GEAR[n].prof } : {}) }];   // 상자는 이빨 깊이만큼 줄인 것(기어끼리 맞물림용), rd 는 이빨 끝까지의 실제 반지름 — 기어와 다른 부품은 원기둥으로 다시 본다
    if (/부시/.test(n)) return [{ c: [0, 0, 0], h: [sx / 2, sy / 2, sz / 2], rd: sx / 2 }];
    // ── 큐보 나머지 부품(2026-12-10, 사용자 지시 "겹침 칩에 부품 리스트에서 빠진 부품을 모두 추가"): 몸통 = 3D 모델 실측(STL 단면, 가운데 기준) − 돌기(연결점 pegs 가 있는 쪽). 크기가 다른 브랜드 같은 이름 부품은 건드리지 않는다.
    const near = (a, b, c) => Math.abs(sx - a) < 1.5 && Math.abs(sy - b) < 1.5 && Math.abs(sz - c) < 1.5;
    // 구멍에 끼우는 부품(리벳·너트·볼트·T축·축, 사용자 2026-12-10 "겹침 칩에 모든 부품"): 몸통 = 부품 전체 원기둥(축 = 모델 y), pin 표시.
    //   프레임·블록·기어 몸통 상자는 구멍 없는 속 찬 상자라 구멍을 지나는 이 부품이 늘 겹쳐 보인다 → pin 은 상대 부품의 구멍 축선을 지나는 겹침만 뺀다(pinThroughHole: 돌기 축이 상대 구멍 축과 평행·거리 0.6 미만 = design.html pegInHole 과 같은 기준, 구멍 목록은 부품 DB 연결점 그대로). 구멍 없는 면을 뚫거나 구멍을 비껴 끼면 겹침이다.
    //   구멍 목록(setHoles)을 넣어 주지 않은 호출자(화면 등)는 예전처럼 몸통 없음.
    if (HOLES && /^(리벳|너트|8볼트|12볼트|서보고정볼트|T축|축)$/.test(n) && ((n === '리벳' && near(6.6, 10, 6.6)) || (/볼트$/.test(n) && near(6.8, sy, 6.8) && sy < 14) || (n === '너트' && near(6.8, 4, 6.8)) || (n === 'T축' && near(7, 30, 7)) || (n === '축' && near(5, 65, 5)))) return [{ c: [0, 0, 0], h: [sx / 2, sy / 2, sz / 2], rd: sx / 2, pin: true }];
    // 서보혼(50×5×10)·둥근서보혼(Ø30×5): 납작한 판(구멍은 볼트·서보 축이 지나가는 곳)
    if (n === '서보혼' && near(50, 5, 10)) return [{ c: [0, 0, 0], h: [25, 2.5, 5] }];
    if (n === '둥근서보혼' && near(30, 5, 30)) return [{ c: [0, 0, 0], h: [15, 2.5, 15], rd: 15 }];
    // DC모터: 몸통 30(x)×28(y)×50(z, 가운데 z −1.5). 위 돌기 2·옆 돌기 4(5mm)와 아래 축은 뺀다.
    if (n === 'DC모터' && near(40, 38, 53)) return [{ c: [0, 0, -1.5], h: [15, 14, 25] }];
    // 메인보드: 몸통 71(x, 가로 78 − 커넥터 3.5×2)×36(y, −16.1~19.9)×67(z). 아래 돌기 2(5mm)는 뺀다. (옆 커넥터 x ±45 은 3.5mm 튀어나온 부분이라 뺀다)
    if (n === '메인보드' && near(78, 42.2, 67)) return [{ c: [0, 1.9, 0], h: [sx / 2 - 3.5, 18, 33.5] }];   // 2026-12-13 가로 90→78(armoredcar 27번 두 벽 바깥면 간격 80 안): 옆 커넥터 3.5 를 뺀 몸통 반길이 = sx/2−3.5(=35.5)
    // IR센서·LED센서(같은 틀): 몸통 14(x)×14(y, −4.5~9.5)×40(z), 아래 돌기 3(5mm)는 뺀다.
    if ((n === 'IR센서' || n === 'LED센서') && near(14, 19, 40)) return [{ c: [0, 2.5, 0], h: [7, 7, 20] }];
    // 서보모터: 아래 돌기 3·위 축(horn 쪽 y 20~24)은 뺀다. 몸통 = 아래 통(y −19.2~12.8)이지만 가운데(y −0.3~3.8)는 양 끝 귀(|z| 20.5 넘는 곳)가 홈으로 파여 있어 그 높이만 짧게, 위 혹(y 12.8~18.8)은 폭 20×길이 40.
    // 2026-12-11 몸통 폭을 모델에서 24→20 으로 줄였다(양쪽 2mm — 17프레임 면이 서보 중심에서 10mm 에 붙는다, 사용자 지시 steercar 24번). 크기 가로 20.
    if (n === '서보모터' && near(20, 48.5, 58)) return [
      { c: [0, -9.75, -0.5], h: [10, 9.45, 28] }, { c: [0, 1.75, -0.55], h: [10, 2.05, 19.95] }, { c: [0, 8.3, -0.5], h: [10, 4.5, 28] }, { c: [0, 15.8, -0.5], h: [10, 3, 20] }];
    // 캐터필러 한 마디(실측 단면, 속이 빈 틀이라 통상자로 두면 이웃 마디와 겹친다): 판 = 가장자리 두 줄(z 0~2·6~8, y −2.1~1.9, x ±19) + 가운데 얇은 바닥(z 2~6, y −2.1~−0.5). 위 돌기 2(y 1.9~7.7)는 뺀다.
    //   안쪽 턱(x ±7 얇은 벽 두 장, y −7.5~−2.1, z −8~0, 스프라켓 고리를 양쪽에서 끼는 부분)은 의도적으로 뺀다 — 휘어 도는 구간에서 이웃 마디의 벽끼리 실제 3D 모양도 맞물려 겹친다(드롭체커 12.2↔12.3 0.5mm 격자 24점, 몸통 벽 상자로 두면 마디마다 1.1mm 겹침이 나왔다). 체인↔스프라켓 맞물림 높이는 스프라켓 이빨 영역(몸통에서 뺌)과 같은 이유.
    if (n === '캐터필러' && near(38, 15.5, 16)) return [{ c: [0, -0.1, 1], h: [19, 2, 1] }, { c: [0, -0.1, 7], h: [19, 2, 1] }, { c: [0, -1.3, 4], h: [19, 0.8, 2] }];
    // 바퀴류: 속이 빈 구조(테 + 허브 관, 살은 얇아 뺀다)를 고리 쐐기 상자로 근사(ringBoxes).
    //   중간바퀴(Ø76×32, 사용자 측정): 테 r 25.4~38(y ±16) · 허브 y −11~+4 r 3.34(십자 구멍)~10.2 · 허브 관 y +4~15.17 r 5.08(보어 5.007~5.081)~10.2 · 입구 고리 y 15.17~16 r 8.2~11.5
    if (n === '중간바퀴' && near(76, 32, 76)) return [...ringBoxes(25.4, 38, -16, 16), ...ringBoxes(3.34, 10.2, -11, 4), ...ringBoxes(5.08, 10.2, 4, 15.17), ...ringBoxes(8.2, 11.5, 15.17, 16)];
    if (n === '중간바퀴' && near(46, 18, 46)) return [...ringBoxes(19, 23, -9, 9), ...ringBoxes(3.3, 19, -9, 9)];   // 스카이 로보(지름 46·두께 18): 타이어 + 양면 3 들어간 휠 판
    //   작은바퀴(Ø50×16, 실측 면·원통 벽): 테 r 20~23.5(y ±8) + 양쪽 턱 r 23.5~25(y ±6~8) · 얇은 살 r 15~20(y −6.7~−0.2) · 허브 판 r 4.0(보어 h3)~15.8(y −8~1) · 위 허브 관 r 3.3~4.5(y 1~8, 보어 h4)
    if (n === '작은바퀴' && near(50, 16, 50)) return [...ringBoxes(20, 23.5, -8, 8), ...ringBoxes(23.5, 25, -8, -6), ...ringBoxes(23.5, 25, 6, 8), ...ringBoxes(15.03, 20, -6.7, -0.2), ...ringBoxes(4.0, 15.8, -8, 1), ...ringBoxes(3.3, 4.5, 1, 8)];
    //   데코바퀴(Ø48×16, 메타도 같은 모양·허브 육각 홈): 테 r 17~24 · 허브 관 r 3.3~6.5(구멍 h1 r 3.3)
    if (n === '데코바퀴' && near(48, 16, 48)) return [...ringBoxes(17, 24, -sy / 2, sy / 2), ...ringBoxes(3.3, 6.5, -sy / 2, sy / 2)];
    //   스프라켓(Ø49.8×27, 이빨 15개): 이빨 고리는 이빨 뿌리 반지름 19.5(실측 최소)까지만 몸통 — 이빨(r 19.5~25)은 체인 마디 사이로 들어가는 자리라 몸통에서 뺀다(통으로 r 24.9 까지 두면 맞물린 캐터필러 14마디가 전부 겹침으로 나왔다). 고리 r 13~19.5(y −13.5~−5.3) · 몸통 벽 r 13~18(y −5.3~1.5), r 16~18(y 1.5~4.5) · 가운데 관 r 3.35~4.5(y −13.5~4.5).
    //   위쪽 보스(관 Ø9, y 4.5~13.5)는 뺀다 — 프레임 구멍에 끼우는 부분인데 연결점(pegs)에 등록돼 있지 않아 몸통에 넣으면 정상 결합이 겹침으로 나온다(스피드바이크 215프레임·트레일러 315프레임 2.5~3.5mm).
    if (n === '스프라켓' && near(49.82, 27, 49.74)) return [...ringBoxes(13, 19.5, -13.5, -5.3), ...ringBoxes(13, 18, -5.3, 1.5), ...ringBoxes(16, 18, 1.5, 4.5), ...ringBoxes(3.35, 4.5, -13.5, 4.5)];
    return null;
  }

  // 쿼터니언 {x,y,z,w} → 회전 행렬의 열(= 모델 x·y·z축이 세계에서 향하는 방향)
  function axesFromQuat(q) {
    const x = q.x, y = q.y, z = q.z, w = q.w;
    return [
      [1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w)],
      [2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w)],
      [2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)],
    ];
  }
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const crs = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

  // 로컬 상자를 세계 기울어진 상자로
  function worldBox(box, pos, q, axes) {
    const ax = axes || axesFromQuat(q);
    const c = [pos.x, pos.y, pos.z];
    for (let k = 0; k < 3; k++) for (let i = 0; i < 3; i++) c[i] += ax[k][i] * box.c[k];
    if (box.rz) { // 상자 하나만 부품 로컬 z축으로 돌린 것(두께 방향으로 꺾인 EQ 프레임의 다리)
      const r = box.rz * Math.PI / 180, cs = Math.cos(r), sn = Math.sin(r);
      return { c, axes: [[0, 1, 2].map((i) => cs * ax[0][i] + sn * ax[1][i]), [0, 1, 2].map((i) => cs * ax[1][i] - sn * ax[0][i]), ax[2]], h: box.h };
    }
    if (box.rx) { // 상자 하나만 부품 로컬 x축으로 돌린 것(접은 메타 경첩 날개)
      const r = box.rx * Math.PI / 180, cs = Math.cos(r), sn = Math.sin(r);
      return { c, axes: [ax[0], [0, 1, 2].map((i) => cs * ax[1][i] + sn * ax[2][i]), [0, 1, 2].map((i) => cs * ax[2][i] - sn * ax[1][i])], h: box.h };
    }
    if (box.ry) { // 상자 하나만 부품 로컬 y축으로 돌린 것(꺾인 프레임의 비스듬한 팔)
      const r = box.ry * Math.PI / 180, cs = Math.cos(r), sn = Math.sin(r);
      return { c, axes: [[0, 1, 2].map((i) => cs * ax[0][i] - sn * ax[2][i]), ax[1], [0, 1, 2].map((i) => sn * ax[0][i] + cs * ax[2][i])], h: box.h };
    }
    return { c, axes: ax, h: box.h };
  }

  // 두 기울어진 상자가 tol(mm)보다 더 깊이 겹치는가 — 분리축 검사(SAT). 맞닿기만 하면 겹침이 아니다.
  function obbOverlap(A, B, tol) {
    const d = [B.c[0] - A.c[0], B.c[1] - A.c[1], B.c[2] - A.c[2]];
    const cand = [];
    for (let i = 0; i < 3; i++) { cand.push(A.axes[i]); cand.push(B.axes[i]); }
    for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) {
      const c = crs(A.axes[i], B.axes[j]);
      const len = Math.hypot(c[0], c[1], c[2]);
      if (len > 1e-6) cand.push([c[0] / len, c[1] / len, c[2] / len]);
    }
    for (const L of cand) {
      let ra = 0, rb = 0;
      for (let k = 0; k < 3; k++) { ra += A.h[k] * Math.abs(dot(L, A.axes[k])); rb += B.h[k] * Math.abs(dot(L, B.axes[k])); }
      if (ra + rb - Math.abs(dot(L, d)) <= tol) return false; // 이 축으로 떨어져 있다
    }
    return true;
  }

  // 겹친 두 상자가 얼마나 깊이 들어갔나(mm) — 분리축 검사에서 가장 얕게 겹친 축의 겹침 길이 = 이만큼만 밀면 떨어진다. 설명용이라 판정(obbOverlap)과 따로 둔다.
  function obbPenetration(A, B) {
    const d = [B.c[0] - A.c[0], B.c[1] - A.c[1], B.c[2] - A.c[2]];
    const cand = [];
    for (let i = 0; i < 3; i++) { cand.push(A.axes[i]); cand.push(B.axes[i]); }
    for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) {
      const c = crs(A.axes[i], B.axes[j]);
      const len = Math.hypot(c[0], c[1], c[2]);
      if (len > 1e-6) cand.push([c[0] / len, c[1] / len, c[2] / len]);
    }
    let best = Infinity, axis = null;
    for (const L of cand) {
      let ra = 0, rb = 0;
      for (let k = 0; k < 3; k++) { ra += A.h[k] * Math.abs(dot(L, A.axes[k])); rb += B.h[k] * Math.abs(dot(L, B.axes[k])); }
      const ov = ra + rb - Math.abs(dot(L, d));
      if (ov < best) { best = ov; axis = L; }
    }
    return { depth: best, axis };
  }

  // 기어↔기어(둘 다 gear 상자, 축 평행): 원판 두 개로 잰다. 해당 없으면 null(기존 상자 검사), 있으면 {hit, depth, axis, at}. depth = 끝 반지름 합 − 평면 중심 거리(그만큼 떼면 닿기만 한다).
  // 이빨 위상: 이빨 수(teeth)를 아는 기어(EQ)는 중심 거리만이 아니라 실제 이빨 윤곽끼리 겹치는지 본다 — 이빨이 마주 찌르면(엇갈리지 않으면) 겹침(사용자 2026-12-05). 윤곽 식은 app/lib/eq-wheel-shapes.js gear() 와 같다.
  const TEETH_TOL = 0.5;
  // 큐보 기어 이빨 윤곽(2026-12-15, 부품 DB STL 윗면을 재서 만든 값): 큰기어 36이·작은기어 12이(모듈 1.25, 중심 거리 30). prof = 이 한 개를 가운데(−½~+½ 피치) 24칸으로 나눈 바깥 반지름(mm), 이 가운데 = 부품 로컬 +x.
  const CUBO_GEAR = {
    '큰기어': { d: 46, teeth: 36, prof: [21.05, 21.13, 21.13, 21.2, 21.35, 21.65, 22.4, 22.63, 22.78, 22.85, 22.93, 22.93, 22.93, 22.93, 22.85, 22.78, 22.63, 22.4, 21.65, 21.35, 21.2, 21.13, 21.13, 21.05] },
    '작은기어': { d: 17.6, teeth: 12, prof: [6.7, 6.7, 6.77, 6.85, 6.92, 7.07, 7.37, 8.12, 8.5, 8.65, 8.72, 8.72, 8.72, 8.72, 8.65, 8.5, 8.12, 7.37, 7.07, 6.92, 6.85, 6.77, 6.7, 6.7] },
  };
  function gearOutline(z, w, prof) {
    if (prof) {   // 큐보: 실측 윤곽(이 가운데가 로컬 +x, 한 바퀴 z 개)
      const out = [];
      for (let i = 0; i < z; i++) prof.forEach((r, k) => {
        const g = ((i + (k + 0.5) / prof.length - 0.5) * 2 * Math.PI) / z, x = r * Math.cos(g), v = -r * Math.sin(g);
        out.push([0, 1, 2].map((q) => w.c[q] + x * w.axes[0][q] + v * w.axes[2][q]));
      });
      return out;
    }
    const m = 52 / 40, ro = (m * (z + 2)) / 2, rr = (m * (z - 2.5)) / 2, pts = [];
    for (let i = 0; i < z; i++) for (const [f, r] of [[0, rr], [0.18, rr], [0.34, ro], [0.62, ro], [0.78, rr]]) {
      const g = ((i + f) * 2 * Math.PI) / z, x = r * Math.cos(g), v = -r * Math.sin(g);
      pts.push([0, 1, 2].map((k) => w.c[k] + x * w.axes[0][k] + v * w.axes[2][k]));
    }
    return pts;
  }
  // 두 윤곽 중 한쪽 테두리 점이 다른 쪽 안으로 가장 깊이 들어간 길이(mm) — 첫 기어 평면의 2차원에서 잰다
  function teethDepth(a, wa, b, wb) {
    const flat = (p) => { const d = [p[0] - wa.c[0], p[1] - wa.c[1], p[2] - wa.c[2]]; return [dot(d, wa.axes[0]), dot(d, wa.axes[2])]; };
    const A = gearOutline(a.teeth, wa, a.prof).map(flat), B = gearOutline(b.teeth, wb, b.prof).map(flat);
    const into = (P, Q) => {
      let worst = 0; const steps = P.length > 400 ? 4 : 8;   // 큐보 윤곽은 점이 많아 한 변을 덜 쪼갠다
      P.forEach((p, i) => {
        const n = P[(i + 1) % P.length];
        for (let s = 0; s < steps; s++) {
          const x = p[0] + ((n[0] - p[0]) * s) / steps, y = p[1] + ((n[1] - p[1]) * s) / steps;
          let inside = false, near = Infinity;
          for (let j = 0, k = Q.length - 1; j < Q.length; k = j++) {
            const q = Q[j], r = Q[k], ex = r[0] - q[0], ey = r[1] - q[1];
            if ((q[1] > y) !== (r[1] > y) && x < q[0] + (ex * (y - q[1])) / ey) inside = !inside;
            const h = Math.max(0, Math.min(1, ((x - q[0]) * ex + (y - q[1]) * ey) / (ex * ex + ey * ey || 1)));
            near = Math.min(near, Math.hypot(x - q[0] - h * ex, y - q[1] - h * ey));
          }
          if (inside && near > worst) worst = near;
        }
      });
      return worst;
    };
    return Math.max(into(A, B), into(B, A));
  }

  function gearPair(a, wa, b, wb, tol) {
    if (!a.gear || !b.gear) return null;
    const ya = wa.axes[1], yb = wb.axes[1];
    if (Math.abs(dot(ya, yb)) < GEAR_PARALLEL) return null;
    const d = [wb.c[0] - wa.c[0], wb.c[1] - wa.c[1], wb.c[2] - wa.c[2]], al = dot(d, ya);
    const pl = [d[0] - al * ya[0], d[1] - al * ya[1], d[2] - al * ya[2]], dist = Math.hypot(pl[0], pl[1], pl[2]);
    const axial = Math.abs(al) < wa.h[1] + wb.h[1] - tol;
    const depth = a.rd + b.rd - dist;
    let hit = axial && depth > Math.max(tol, GEAR_TOOTH + GEAR_MESH_SLACK), deep = depth;
    if (!hit && axial && depth > 0 && a.teeth && b.teeth) { const td = teethDepth(a, wa, b, wb); if (td > TEETH_TOL) { hit = true; deep = td; } }
    return { hit, depth: deep, axis: dist > 1e-6 ? pl.map((v) => v / dist) : [1, 0, 0], at: [(wa.c[0] + wb.c[0]) / 2, (wa.c[1] + wb.c[1]) / 2, (wa.c[2] + wb.c[2]) / 2] };
  }

  // pin 상자(wa)가 상대 부품(원점 posO·회전 axO, 구멍 holes)의 구멍을 지나는가: 구멍 축이 평행(0.999)하고 축선 사이 거리 0.6 미만, 구멍 구간이 pin 길이와 겹침
  function pinThroughHole(wa, holes, posO, axO) {
    const u = wa.axes[1];
    return holes.some((h) => {
      const dir = [0, 1, 2].map((i) => axO[0][i] * h.dir[0] + axO[1][i] * h.dir[1] + axO[2][i] * h.dir[2]);
      if (Math.abs(dot(dir, u)) < 0.999) return false;
      const pos = [0, 1, 2].map((i) => [posO.x, posO.y, posO.z][i] + axO[0][i] * h.pos[0] + axO[1][i] * h.pos[1] + axO[2][i] * h.pos[2]);
      const d = [pos[0] - wa.c[0], pos[1] - wa.c[1], pos[2] - wa.c[2]], al = dot(d, u);
      return Math.hypot(d[0] - al * u[0], d[1] - al * u[1], d[2] - al * u[2]) < 0.6 && Math.abs(al) < wa.h[1] + (h.len || 0) / 2;
    });
  }
  const pinSkip = (a, wa, posA, axA, b, wb, posB, axB) => (a.pin && (b.holes ? pinThroughHole(wa, b.holes, posB, axB) : !b.pin)) || (b.pin && (a.holes ? pinThroughHole(wb, a.holes, posA, axA) : !a.pin));   // 구멍 목록이 없는 상대(서보·모터 등)는 구멍 위치를 알 수 없어 판정하지 않는다

  // 겹친 부품 쌍의 설명: 어느 상자끼리(목록 번호)·가장 깊이 들어간 곳(월드 좌표)·침투 깊이. 안 겹치면 null. boxesOverlap 과 같은 판정이다.
  function boxesOverlapInfo(boxesA, posA, qA, boxesB, posB, qB, tol) {
    const axA = axesFromQuat(qA), axB = axesFromQuat(qB);
    let best = null;
    boxesA.forEach((a, ia) => {
      const wa = worldBox(a, posA, qA, axA);
      boxesB.forEach((b, ib) => {
        const wb = worldBox(b, posB, qB, axB);
        const gp = gearPair(a, wa, b, wb, tol);
        if (!gp && pinSkip(a, wa, posA, axA, b, wb, posB, axB)) return;
        if (gp) { if (gp.hit && (!best || gp.depth > best.depth)) best = { ia, ib, depth: gp.depth, axis: gp.axis, at: gp.at }; return; }
        if (!obbOverlap(wa, wb, tol)) return;
        if (!!a.rd !== !!b.rd && !cylinderHit(a.rd ? wa : wb, solidR(a.rd ? a : b), a.rd ? wb : wa, tol)) return;
        const pn = obbPenetration(wa, wb);
        if (!best || pn.depth > best.depth) best = { ia, ib, depth: pn.depth, axis: pn.axis, at: [(wa.c[0] + wb.c[0]) / 2, (wa.c[1] + wb.c[1]) / 2, (wa.c[2] + wb.c[2]) / 2] };
      });
    });
    return best;
  }

  // 부품 하나(몸통 상자 목록 + 위치 + 회전)끼리 겹치는가
  function boxesOverlap(boxesA, posA, qA, boxesB, posB, qB, tol) {
    const axA = axesFromQuat(qA), axB = axesFromQuat(qB);
    for (const a of boxesA) {
      const wa = worldBox(a, posA, qA, axA);
      for (const b of boxesB) {
        const wb = worldBox(b, posB, qB, axB);
        const gp = gearPair(a, wa, b, wb, tol);
        if (!gp && pinSkip(a, wa, posA, axA, b, wb, posB, axB)) continue;
        if (gp) { if (gp.hit) return true; continue; }
        if (!obbOverlap(wa, wb, tol)) continue;
        if (!!a.rd !== !!b.rd && !cylinderHit(a.rd ? wa : wb, solidR(a.rd ? a : b), a.rd ? wb : wa, tol)) continue;   // 둥근 부품(기어·부시·눈블록)은 상자 모서리가 비어 있다 — 상대 상자가 원기둥 안에 들어와야 겹침(2026-11-08 로봇팽이 33번)
        return true;
      }
    }
    return false;
  }

  // 둥근 부품을 상대 상자와 볼 때의 속 찬 반지름. 이 윤곽을 아는 큐보 기어는 이 골까지 — 이 끝까지 잡으면 책대로 놓은 대각선 옆칸 블록(축에서 7.1mm)이 늘 겹침이 된다(캐논 23번). 바로 옆칸(5mm)은 계속 겹침.
  const solidR = (x) => (x.prof ? Math.min(...x.prof) : x.rd);

  // 원기둥(상자 wc 의 중심·모델 y축, 반지름 R, 반길이 wc.h[1])과 상자 wo 가 tol(mm)보다 깊이 겹치는가 — wo 를 1mm 격자로 훑어 원기둥 안에 드는 점이 있으면 겹침
  function cylinderHit(wc, R, wo, tol) {
    const y = wc.axes[1], r = R - tol, t = wc.h[1] - tol;
    const nx = Math.max(1, Math.ceil(wo.h[0] * 2)), ny = Math.max(1, Math.ceil(wo.h[1] * 2)), nz = Math.max(1, Math.ceil(wo.h[2] * 2));
    for (let a = 0; a <= nx; a++) for (let b = 0; b <= ny; b++) for (let c = 0; c <= nz; c++) {
      const u0 = (a / nx * 2 - 1) * wo.h[0], u1 = (b / ny * 2 - 1) * wo.h[1], u2 = (c / nz * 2 - 1) * wo.h[2];
      const dx = wo.c[0] + u0 * wo.axes[0][0] + u1 * wo.axes[1][0] + u2 * wo.axes[2][0] - wc.c[0];
      const dy = wo.c[1] + u0 * wo.axes[0][1] + u1 * wo.axes[1][1] + u2 * wo.axes[2][1] - wc.c[1];
      const dz = wo.c[2] + u0 * wo.axes[0][2] + u1 * wo.axes[1][2] + u2 * wo.axes[2][2] - wc.c[2];
      const al = dx * y[0] + dy * y[1] + dz * y[2];
      if (Math.abs(al) >= t) continue;
      if (Math.hypot(dx - al * y[0], dy - al * y[1], dz - al * y[2]) < r) return true;
    }
    return false;
  }

  window.IVS_COLLISION = { setHoles, gearPair, GEAR_TOOTH, GEAR_MESH_SLACK, coreBoxes, axesFromQuat, worldBox, obbOverlap, boxesOverlap, boxesOverlapInfo, obbPenetration };
})();
