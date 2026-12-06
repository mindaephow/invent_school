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
  // 부품 이름과 3D 모델 크기(가운데 기준)로 몸통 상자 목록을 만든다. 규칙이 없는 부품은 null(검사 안 함).
  // 상자: { c: [x, y, z](부품 가운데 기준 중심), h: [반치수 x, y, z] } — 모델 로컬 좌표.
  function coreBoxes(name, dims) {
    const n = String(name || '');
    const sx = dims[0], sy = dims[1], sz = dims[2];
    const eqb = eqBoxes(n, sx, sy, sz); if (eqb) return eqb;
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
    if (/프레임/.test(n)) return [{ c: [0, 0, 0], h: [sx / 2, sy / 2, sz / 2] }];
    const block = n.match(/(\d+)단블록/);
    // N단블록: 몸통은 길이 10mm×N, 두께 10mm — 앞뒤 면의 돌기(양쪽 5mm)와 양 끝 돌기(5mm)는 제외
    if (block) return [{ c: [0, 0, 0], h: [Math.min(10 * Number(block[1]), sx) / 2, sy / 2, 5] }];
    // ㄴ자 브라켓: 바닥 팔(두께 5mm) + 세로 팔(두께 5mm, 모델 −z 끝). 안쪽 빈 공간은 비워 둔다.
    if (/브라켓/.test(n)) return [
      { c: [0, -sy / 2 + 2.5, 0], h: [sx / 2, 2.5, sz / 2] },
      { c: [0, 0, -sz / 2 + 2.5], h: [sx / 2, sy / 2, 2.5] },
    ];
    // 눈블록: 모델 아래쪽(y 0~2)의 둥근 판만 몸통 — 위쪽 돌기(프레임 구멍에 꽂는 쪽)는 제외. 판 두께는 등록 모델 실측 2mm(2026-11-05, 예전 2.5 는 프레임에 0.5mm 겹쳐 보였다)
    if (/눈블록/.test(n)) return [{ c: [0, -sy / 2 + 1, 0], h: [sx / 2, 1, sz / 2], rd: sx / 2 }];   // rd: 둥근 부품(원기둥 반지름, 축 = 모델 y) — 상자 모서리는 비어 있다
    // 기어: 이빨 끝까지 통짜 상자로 보면 맞물리는 두 기어(중심 간격 = 피치 반지름 합 < 상자 반폭 합)가 항상 겹쳐 막힌다 → 이빨 깊이(2.5mm)만큼 평면 반폭을 줄여 맞물림 높이까지 들어갈 수 있게 한다(사용자 지시 2026-10-12: 큰기어가 작은기어 높이까지 들어가야 한다).
    if (/기어/.test(n)) return [{ c: [0, 0, 0], h: [Math.max(sx / 2 - GEAR_TOOTH, 1), sy / 2, Math.max(sz / 2 - GEAR_TOOTH, 1)], rd: sx / 2, gear: true }];   // 상자는 이빨 깊이만큼 줄인 것(기어끼리 맞물림용), rd 는 이빨 끝까지의 실제 반지름 — 기어와 다른 부품은 원기둥으로 다시 본다
    if (/부시/.test(n)) return [{ c: [0, 0, 0], h: [sx / 2, sy / 2, sz / 2], rd: sx / 2 }];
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
  function gearOutline(z, w) {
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
    const A = gearOutline(a.teeth, wa).map(flat), B = gearOutline(b.teeth, wb).map(flat);
    const into = (P, Q) => {
      let worst = 0;
      P.forEach((p, i) => {
        const n = P[(i + 1) % P.length];
        for (let s = 0; s < 8; s++) {
          const x = p[0] + ((n[0] - p[0]) * s) / 8, y = p[1] + ((n[1] - p[1]) * s) / 8;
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

  // 겹친 부품 쌍의 설명: 어느 상자끼리(목록 번호)·가장 깊이 들어간 곳(월드 좌표)·침투 깊이. 안 겹치면 null. boxesOverlap 과 같은 판정이다.
  function boxesOverlapInfo(boxesA, posA, qA, boxesB, posB, qB, tol) {
    const axA = axesFromQuat(qA), axB = axesFromQuat(qB);
    let best = null;
    boxesA.forEach((a, ia) => {
      const wa = worldBox(a, posA, qA, axA);
      boxesB.forEach((b, ib) => {
        const wb = worldBox(b, posB, qB, axB);
        const gp = gearPair(a, wa, b, wb, tol);
        if (gp) { if (gp.hit && (!best || gp.depth > best.depth)) best = { ia, ib, depth: gp.depth, axis: gp.axis, at: gp.at }; return; }
        if (!obbOverlap(wa, wb, tol)) return;
        if (!!a.rd !== !!b.rd && !cylinderHit(a.rd ? wa : wb, a.rd ? a.rd : b.rd, a.rd ? wb : wa, tol)) return;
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
        if (gp) { if (gp.hit) return true; continue; }
        if (!obbOverlap(wa, wb, tol)) continue;
        if (!!a.rd !== !!b.rd && !cylinderHit(a.rd ? wa : wb, a.rd ? a.rd : b.rd, a.rd ? wb : wa, tol)) continue;   // 둥근 부품(기어·부시·눈블록)은 상자 모서리가 비어 있다 — 상대 상자가 원기둥 안에 들어와야 겹침(2026-11-08 로봇팽이 33번)
        return true;
      }
    }
    return false;
  }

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

  window.IVS_COLLISION = { gearPair, GEAR_TOOTH, GEAR_MESH_SLACK, coreBoxes, axesFromQuat, worldBox, obbOverlap, boxesOverlap, boxesOverlapInfo, obbPenetration };
})();
