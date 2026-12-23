/* 종이(우드락) 키트의 단계별 3D. 좌표는 PPT 부품 배치 그림(1581x978)의 픽셀을 그대로 옮긴 것: X=앞, Y=위, Z=옆.
   window.ivsPaper3D(작품, 칸) → { show(단계), dispose() }. 그림에서 딴 모양이라 실물 치수는 아니다. */
(() => {
const T = 13, W = 5;                            // 우드락 두께: 동체 5mm, 파란 판(날개·가드·엔진·꼬리) 2mm. 1mm = 2.6px (그림의 홈 폭이 13px·6px)
const P = (s) => s.trim().split(/\s+/).map((p) => p.split(',').map(Number));
const map = (pts, f) => pts.map(([a, b]) => f(a, b));
const circle = (x, y, r) => Array.from({ length: 20 }, (_, i) => [x + r * Math.cos(i * Math.PI / 10), y + r * Math.sin(i * Math.PI / 10)]);

const BODY = (x, y) => [500 - y, x - 285];
const body = map(P(`258,119 266,123 266,145 279,145 279,123 286,119 300,122 310,132 318,150 335,165 348,190 355,215 356,240 356,430 325,430 318,423 318,380 303,380 303,595 330,596 342,605 348,645 340,660 330,664 318,658 318,630 312,630 312,882 268,882 244,812 217,811 217,781 231,760 222,710 217,620 217,254 237,244 237,231 233,228 222,232 217,226 217,200 225,157 240,135`), BODY);
const bodyHole = map(P(`267,262 285,266 272,338 262,344 255,335`), BODY);
const GD = (x, y) => [381 - (y - 194), x - 672.5];
const guard = map(P(`619,226 630,207 646,194 654,197 654,215 666,215 666,197 672,193 686,196 695,208 699,221 715,240 727,265 732,300 732,467 697,467 697,396 688.5,394 688.5,453 639,453 639,300 636,275 619,251`), GD);
const guardHoles = [250, 286, 322].map((y) => map(circle(689, y, 12), GD));
const TOP = (x, y) => [923 - x, y - 265.5];
const top = map(P(`777,220 800,212 850,206 1000,206 1100,211 1190,219 1273,229 1273,255.4 1210,255.4 1210,259.8 1315,259.8 1315,271.2 1210,271.2 1210,275.6 1273,275.6 1273,303 1190,315 1100,322 1000,325 850,325 800,319 777,311 777,275.5 837,275.5 837,274 855,274 866,272 866,260 855,258 837,257 837,255.5 777,255.5`), TOP);
const topHole = map(P(`1019.4,259.8 1081.7,259.8 1081.7,271.2 1019.4,271.2`), TOP);
const WG = (x, y) => [636 - y, x - 1037];
const wing = map(P(`991,490 1027,490 1027,550 1029,550 1029,574 1032,579 1043,579 1045,574 1045,550 1047,550 1047,490 1083,490 1092,520 1097,560 1097,580 1159.9,600 1159.9,654 1164.3,654 1164.3,602 1397,675 1420,690 1431,715 1431,773 1422,784 1097,757 1094,785 1042.7,785 1042.7,729 1031.3,729 1031.3,785 980,785 978,757 653,785 644,776 643,715 655,692 677,675 909.9,601 909.9,654 914.3,654 914.3,599 977,580 978,550 983,515`), WG);
const HT = (x, y) => [45 - y, x - 1037];
const htail = map(P(`1008,343 1027,343 1027,395 1030,400 1044,400 1047,395 1047,343 1067,343 1181,380 1200,392 1211,420 1211,478 1204,483 1087,461 1087,455 1058,449 1048,468 1037,472 1025,464 1015,448 987,452 987,461 871,483 864,478 864,420 874,395 893,380`), HT);
const FN = (x, y) => [y - 910, x - 658];
const fin = map(P(`634,479 677,479 683,503 688,507 810,475 824,477 826.4,481 826.4,538 830.8,539 830.8,478 835,478 840,500 842,530 838,565 828,592 808,593 690,649 684.8,647 684.8,592 680.4,590 680.4,650 663,658 642,658 618,600 618,522`), FN);
const engine = P(`-24,2.2 -20,22 0,31 40,32 75,24 100,8 106,-4 96,-14 60,-25 20,-27 -12,-20 -24,-2.2 34,-2.2 34,2.2`);   // 뒤쪽 홈에 날개가 끼워진다
const bumper = P(`346,-51 385,-51 402,-44 412,-30 416,0 412,30 402,44 385,51 346,51 346,12 386,12 386,-12 346,-12`);
const flap = (pts, f) => map(P(pts), f);

// 배치 그림에서 파란 판은 동체보다 작게 그려져 있다(교재 2번 그림: 가드 뒤끝 = 동체 앞 마디 끝) → 파란 부품만 K 배.
// 기준점: 가드는 코끝(x=381), 나머지는 동체 등 돌기(x=-128). 두께는 그대로
const K = 311 / 273;
const grow = (pts, x0, y0 = 0) => pts.map(([x, y]) => [x0 + (x - x0) * K, y0 + (y - y0) * K]);
[guard, ...guardHoles].forEach((pts) => pts.splice(0, pts.length, ...grow(pts, 381)));
[top, topHole, wing, htail].forEach((pts) => pts.splice(0, pts.length, ...grow(pts, -128)));
[fin].forEach((pts) => pts.splice(0, pts.length, ...grow(pts, -128, 18)));
engine.splice(0, engine.length, ...grow(engine, 40));
const GREEN = 0x00e000, BLUE = 0x0095ff, GRAY = 0xa9a9a9;
// [id, 처음 나오는 단계, 색, 외곽선, 구멍, 놓는 면('v' 세운 판 | 'h' 눕힌 판), 가운데 높이/옆 위치, 끼우는 방향, 두께]
const PARTS = [
  ['body', 1, GREEN, body, [bodyHole], 'v', 0, [0, 0, 0]],   // 동체는 놓여 있고 무게추만 끼운다
  ['guardL', 2, BLUE, guard, guardHoles, 'v', -(T + W) / 2, [0, 0, -110], W],
  ['guardR', 2, BLUE, guard, guardHoles, 'v', (T + W) / 2, [0, 0, 110], W],
  ['wing', 3, BLUE, wing, [], 'h', 18 + W / 2, [0, 0, 0], W],
  ['top', 3, BLUE, top, [topHole], 'h', 18 + W * 1.5, [0, 120, 0], W],
  ['bumper', 5, GRAY, bumper, [], 'h', -12, [120, 0, 0]],
  ['finL', 6, BLUE, fin, [], 'v', -(T + W) / 2, [-150, 40, -30], W],
  ['finR', 6, BLUE, fin, [], 'v', (T + W) / 2, [-150, 40, 30], W],
  ['htail', 8, BLUE, htail, [], 'h', 18 + 152.6 * K, [-130, 0, 0], W],
  ['engL', 9, BLUE, engine, [], 'v', -125 * K, [130, 0, -10], W],
  ['engR', 9, BLUE, engine, [], 'v', 125 * K, [130, 0, 10], W],
];
const TAPE = [ flap(`784,740 885,732 885,766 784,774`, WG), flap(`1189,732 1290,740 1290,774 1189,766`, WG), flap(`880,440 975,424 975,455 880,472`, HT), flap(`1100,424 1195,440 1195,472 1100,455`, HT) ].map((pts) => grow(pts, -128));
const CARGO = {
  join: 4, slide: 90,   // 4번은 두 번에 움직인다: ① 조금 뒤에 내려놓기 → ② 앞(코 쪽)으로 밀어 가드 홈에 끼우기
  drop: [0, 130, 0], up: { 0: 1, 7: 1, 10: 1, 11: 1 },   // up = 새 부품이 없는 단계
  parts: PARTS, tapes: TAPE,
  rows: [['body', 'guardL', 'guardR'], ['wing', 'top'], ['finL', 'finR', 'htail'], ['engL', 'engR', 'bumper', 'weight']],
  fix: (id, home, at) => {
    if (id === 'engL' || id === 'engR') home.set(-36, 18 + W / 2, at);   // 엔진 홈 끝 = 날개 홈 끝
    if (id === 'htail') home.x = -19;   // 가운데 홈 끝 = 수직 꼬리 홈 끝
  },
  extra: (THREE, add) => {
    const weight = new THREE.Mesh(new THREE.CylinderGeometry(9, 9, 80, 16), new THREE.MeshLambertMaterial({ color: 0x8c8c8c }));
    weight.rotation.z = Math.PI / 2; add('weight', 1, weight, [196, -15, 0], [0, 0, -90]);
  },
};

// ── F-16 워크홀스(3월 3차시) — PPT 30쪽 부품 배치 그림(1513x861)의 픽셀. 날개가 동체의 긴 홈을 가로지르는 중익기 ──
const F16 = (() => {
  const K2 = 1.09, PURPLE = 0xbb55e8, YELLOW = 0xffee00, T2 = 15, W2 = 9;   // 노란 판은 배치 그림에서 작게 그려져 K2 배. 홈 폭 = 끼우는 두께
  const body = map(P(`67,2 85,18 100,38 112,62 122,95 137,118 150,145 160,175 166,210 167,240 164,280 155,388 155,436 160,452 170,463 183,469 225,481 242,488 252,500 255,515 255,562 250,573 241,577 222,577 222,521 212,516 202,521 202,577 126,577 113,571 107,557 107,249 89,249 89,689 107,689 107,632 125,632 138,640 145,655 145,686 161,735 166,822 158,824 141,823 137,815 134,762 130,757 128,762 132,828 128,836 104,837 100,830 96,762 93,759 90,762 93,822 88,827 66,828 64,792 50,780 28,760 10,735 2,710 2,230 10,227 26,227 26,327 57,327 57,205 50,200 2,200 2,168 14,151 16,130 22,95 32,62 45,32`), (x, y) => [420 - y, x - 90]);
  const GD = (x, y) => [(y - 343.5) * K2 + 156.5, (x - 449) * K2 - 48.5];
  const guard = map(P(`411,249 496,249 496,405 486,405 486,500 505,505 520,512 529,517 520,550 505,575 490,593 476,606 455,575 440,545 430,505 426,465 411,444`), GD);
  const slot = map(P(`434,286 464,286 464,390 458,398 449,401 440,398 434,390`), GD);
  const wing = map(P(`907,371 934,371 937,395 955,395 957,371 984,371 996,437 1022,451 1045,480 1060,514 1425,640 1450,658 1464,682 1466,711 1459,797 1396,797 1393,772 1022,772 1021,791 964,791 957,798 957,829 934,829 934,798 927,791 871,791 869,772 498,772 495,797 432,797 425,711 428,682 442,658 466,640 831,514 846,480 869,451 895,437`), (x, y) => [(596.5 - y) * K2 - 49, (x - 946) * K2]);
  const top = map(P(`610,95 638,95 640,115 658,115 660,95 688,95 700,160 724,173 743,192 756,215 763,238 750,323 706,298 703,342 745,365 725,500 723,515 668,515 661,522 661,553 638,553 638,522 631,515 575,515 573,496 554,365 595,341 592,298 548,323 535,238 542,215 555,192 574,173 598,160`), (x, y) => [(318.5 - y) * K2 - 49, (x - 649) * K2]);
  const side = map(P(`411,87 463,73 548,73 548,98 503,98 503,107 560,107 560,137 503,137 503,146 548,146 548,172 463,172 411,158`), (x, y) => [-340 - (x - 503) * K2, 144.5 - y]);
  const htail = map(P(`767,73 967,73 967,122 972,126 978,122 991,73 1022,73 1022,120 1029,120 1029,73 1060,73 1073,122 1079,126 1084,122 1084,73 1285,73 1296,84 1296,140 1290,160 1278,175 1262,184 1095,244 1045,244 1045,214 1036,214 1036,232 1026,238 1015,232 1015,214 1006,214 1006,244 957,244 791,184 775,176 762,161 755,140 755,84`), (x, y) => [-340 + (y - 232) * K2, (x - 1025.5) * K2]);
  const lower = map(P(`791,243 817,243 817,274 826,274 826,261 836,251 847,261 847,274 856,274 856,243 883,243 883,370 871,414 842,414 842,358 833,358 833,414 802,414 791,370`), (x, y) => [-340 + (262 - y) * K2, (x - 837) * K2]);
  const fin = map(P(`1060,305 1264,356 1283,316 1330,316 1360,385 1360,441 1333,441 1333,403 1324,403 1324,429 1296,429 1296,403 1287,403 1287,441 1261,441 1261,525 1060,404`), (x, y) => [-462 + (y - 403) * K2, 1332.5 - x]);
  const z2 = (T2 + W2) / 2;
  return {
    join: 5, slide: 0, up: { 0: 1, 6: 1, 10: 1, 11: 1 },
    parts: [
      ['body', 1, PURPLE, body, [], 'v', 0, [0, 0, 0], T2],
      ['guardL', 3, YELLOW, guard, [slot], 'v', -z2, [0, 0, -120], W2],
      ['guardR', 3, YELLOW, guard, [slot], 'v', z2, [0, 0, 120], W2],
      ['wing', 4, YELLOW, wing, [], 'h', 3.5, [0, 0, 0], W2],
      ['top', 4, YELLOW, top, [], 'h', 3.5 + W2, [0, 130, 0], W2],
      ['sideL', 7, YELLOW, side, [], 'v', -z2, [0, 0, -120], W2],
      ['sideR', 7, YELLOW, side, [], 'v', z2, [0, 0, 120], W2],
      ['htail', 8, YELLOW, htail, [], 'h', 41.5, [-200, 0, 0], W2],
      ['lower', 8, YELLOW, lower, [], 'h', 3.5, [-200, 0, 0], W2],
      ['fin', 9, YELLOW, fin, [], 'v', 0, [-220, 0, 0], W2],
    ],
    rows: [['body', 'motor', 'cond'], ['wing', 'top'], ['guardL', 'guardR', 'sideL', 'sideR'], ['htail', 'lower', 'fin', 'prop']],
    extra: (THREE, add) => {
      const mat = (c) => new THREE.MeshLambertMaterial({ color: c });
      const rod = (r, len, c) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 18), mat(c)); m.rotation.z = Math.PI / 2; return m; };
      add('motor', 1, rod(13, 75, 0xc9ced6), [-120, 140, 20], [0, 0, 130]);
      add('prop', 1, new THREE.Mesh(new THREE.BoxGeometry(6, 170, 18), mat(0x333333)), [-171, 140, 20], [0, 0, 130]);
      const cond = rod(14, 95, 0xffd400), cap = new THREE.Mesh(new THREE.BoxGeometry(26, 34, 24), mat(0x222222)); cap.position.y = 60; cond.add(cap);   // 눕힌 원통이라 y 가 앞뒤 방향
      add('cond', 2, cond, [152, -48, 0], [0, 0, 150]);
      const wires = new THREE.Group();
      [[0xc0392b, 9], [0x14296b, -9]].forEach(([c, d]) => wires.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[92, -44], [72, 25], [30, 48], [-55, 55], [-72, 120], [-88, 140]].map(([x, y]) => new THREE.Vector3(x + d / 2, y + d / 2, 11))), 48, 3, 8), mat(c))));
      add('wires', 2, wires, [0, 0, 0], [0, 0, 0]);
    },
  };
})();
const MODELS = { '수송기': CARGO, 'F-16 워크홀스': F16 };

window.ivsPaper3D = (name) => {
  const cfg = MODELS[name];
  if (!cfg || !window.THREE) return null;
  // 스케치북(mm) 장면에 그대로 올리는 모델. 화면 그리기·돌려 보기는 스케치북이 한다
  const THREE = window.THREE, group = new THREE.Group(), model = new THREE.Group();
  model.scale.setScalar(1 / 2.6); group.add(model);

  const solid = (pts, holes, color, depth) => {
    const shape = new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y)));
    holes.forEach((h) => shape.holes.push(new THREE.Path(h.map(([x, y]) => new THREE.Vector2(x, y)))));
    const geo = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: false });
    geo.translate(0, 0, -depth / 2);
    const mesh = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color }));
    // 테두리는 외곽선·구멍 모양만 그린다(면을 나눈 삼각형 선은 안 그린다)
    const lines = [];
    [pts, ...holes].forEach((loop) => loop.forEach(([x, y], i) => {
      const [nx, ny] = loop[(i + 1) % loop.length], [px, py] = loop[(i + loop.length - 1) % loop.length];
      [-depth / 2, depth / 2].forEach((z) => lines.push(x, y, z, nx, ny, z));
      let turn = Math.abs(Math.atan2(ny - y, nx - x) - Math.atan2(y - py, x - px)); if (turn > Math.PI) turn = 2 * Math.PI - turn;
      if (turn > 0.44) lines.push(x, y, -depth / 2, x, y, depth / 2);   // 꺾인 모서리만 세로선
    }));
    const edge = new THREE.BufferGeometry(); edge.setAttribute('position', new THREE.Float32BufferAttribute(lines, 3));
    mesh.add(new THREE.LineSegments(edge, new THREE.LineBasicMaterial({ color: 0x1b2a3a })));
    return mesh;
  };
  const items = cfg.parts.map(([id, step, color, pts, holes, plane, at, from, depth = T]) => {
    const mesh = solid(pts, holes, color, depth), home = new THREE.Vector3();
    if (plane === 'h') { mesh.rotation.x = Math.PI / 2; home.y = at; } else home.z = at;
    if (cfg.fix) cfg.fix(id, home, at);
    model.add(mesh); return { id, step, mesh, home, from: new THREE.Vector3(...from) };
  });
  cfg.extra(THREE, (id, step, mesh, home, from) => { model.add(mesh); items.push({ id, step, mesh, extra: true, home: new THREE.Vector3(...home), from: new THREE.Vector3(...from) }); });
  const tapes = (cfg.tapes || []).map((pts, i) => { const m = new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y)))), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.6, side: THREE.DoubleSide })); m.rotation.x = Math.PI / 2; if (i >= 2) m.position.x = -19; m.position.y = i < 2 ? 18 + W + 0.5 : 18 + 152.6 * K + W / 2 + 0.5; model.add(m); return m; });

  // 0단계: 부품을 겹치지 않게 줄지어 바닥에 펼쳐 놓는다(줄 = 앞뒤 X, 칸 = 옆 Z)
  const flat = () => {
    let x = 0;
    cfg.rows.forEach((row) => {
      const boxes = row.map((id) => {
        const it = items.find((v) => v.id === id);
        it.mesh.visible = true; it.mesh.rotation.x = it.extra ? 0 : Math.PI / 2; it.mesh.position.set(0, 0, 0);
        model.updateMatrixWorld(true);
        const b3 = new THREE.Box3().setFromObject(it.mesh), c = model.worldToLocal(b3.getCenter(new THREE.Vector3())), size = b3.getSize(new THREE.Vector3()).multiplyScalar(2.6);
        return { it, c, size };
      });
      const depth = Math.max(...boxes.map((b) => b.size.x));
      let z = -(boxes.reduce((sum, b) => sum + b.size.z + 40, -40)) / 2;
      boxes.forEach(({ it, c, size }) => { it.mesh.position.set(x - depth / 2 - c.x, 0, z + size.z / 2 - c.z); z += size.z + 40; });
      x -= depth + 40;
    });
  };

  let step = 1, raf = 0, arrows = [], heard = 0;
  // 끼우는 방향을 가리키는 노란 화살표(교재 그림처럼). 부품 앞에 가려지지 않게 맨 위에 그린다
  const arrow = (tail, head) => {
    const g = new THREE.Group(), dir = head.clone().sub(tail), len = dir.length(), mat = new THREE.MeshBasicMaterial({ color: 0xffd400, depthTest: false });
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(6, 6, len * 0.62, 12), mat), tip = new THREE.Mesh(new THREE.ConeGeometry(16, len * 0.38, 16), mat);
    stem.position.y = len * 0.31; tip.position.y = len * 0.81; stem.renderOrder = tip.renderOrder = 10;
    g.add(stem, tip); g.position.copy(tail); g.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize()); model.add(g);
    return g;
  };
  // 화살표에 붙이는 번호표(①②) — 항상 화면 쪽을 보고 맨 위에 그린다
  const tag = (text, at) => {
    const c = document.createElement('canvas'); c.width = c.height = 128;
    const g = c.getContext('2d'); g.fillStyle = '#ffd400'; g.beginPath(); g.arc(64, 64, 60, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#1b2a3a'; g.font = 'bold 82px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 64, 70);
    const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), depthTest: false }));
    sprite.scale.set(52, 52, 1); sprite.position.copy(at); sprite.renderOrder = 11; return sprite;
  };
  // 새 부품: 떨어진 채 화살표(1.6초) → 끼우기(1초) → 붙은 모습(1.6초) 을 되풀이한다
  // 4번 = 합: 3번에서 따로 만든 날개 덩어리를 통째로 위에서 동체에 얹는다
  // 합 번호(join)에서는 바로 앞 번호에 따로 만든 덩어리를 통째로 옮긴다
  const J = cfg.join, SLIDE = cfg.slide, DROP = new THREE.Vector3(...(cfg.drop || [0, 0, 620]));
  const moving = (it) => it.step === (step === J ? J - 1 : step), way = (it) => (step === J ? DROP : it.from), twice = () => step === J && SLIDE > 0;
  // 시각 t(ms) 의 부품 위치와 보일 화살표(second = 2번째 움직임의 화살표)
  const ease = (from, t) => Math.max(0, Math.min(1, (from + 1000 - t) / 1000)) ** 2;   // from 부터 1초 동안 1 → 0
  const move = (t) => {
    const down = ease(1600, t), slide = twice() ? ease(3600, t) : 0;
    items.forEach((it) => { if (moving(it)) { it.mesh.position.copy(it.home).addScaledVector(way(it), down); it.mesh.position.x -= SLIDE * slide; } });
    arrows.forEach((a) => { a.visible = ctl.quiet ? false : a.userData.second ? t === 0 || (t >= 2600 && t < 4600) : t < 2600; });   // 멈춰 있을 때(t=0)는 ①②를 같이 보여 준다
  };
  // 시계는 속도·잠시 멈춤을 따른다. once = 재생(한 번 끼우고 멈춘다). 재생이 아니면 떨어진 채 화살표만 보인다
  const ctl = { speed: 1, paused: false, once: false, clock: 0, end: 4200 };
  const anim = () => {
    let last = performance.now();
    const tick = (now) => {
      if (!ctl.paused) ctl.clock += (now - last) * ctl.speed;
      last = now;
      if (arrows.length) {
        const t = ctl.once ? Math.min(ctl.clock, ctl.end - 1) : 0; move(t);
        // 부품이 붙는 순간에 로봇 조립도와 같은 결합 소리(4번은 내려놓을 때·끼울 때 두 번)
        [2600, ...(twice() ? [4600] : [])].forEach((hit) => { if (heard < hit && t >= hit && window.__ivsPlaySnap) window.__ivsPlaySnap(); });
        heard = t;
      }
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
  };
  // 단계를 보여 주고, 화면을 맞출 수 있게 가운데와 크기(mm)를 돌려준다
  const show = (n) => {
    cancelAnimationFrame(raf); step = n;
    items.forEach((it) => {
      it.mesh.rotation.x = cfg.parts.find((p) => p[0] === it.id)?.[5] === 'h' ? Math.PI / 2 : 0;
      it.mesh.position.copy(it.home);
      it.mesh.visible = n >= it.step && !(n === J - 1 && it.step < J - 1);   // 합 바로 앞 번호는 날개만 따로 만든다
    });
    tapes.forEach((m) => { m.visible = false; });   // 테이프 표시는 우선 뺐다(사용자 지시 2026-12-24)
    if (n === 0) flat();
    group.position.set(0, 0, 0); group.updateMatrixWorld(true);
    const bb = new THREE.Box3(); items.forEach((it) => { if (it.mesh.visible) bb.expandByObject(it.mesh); });
    if (n === J && !SLIDE) items.filter(moving).forEach((it) => bb.union(new THREE.Box3().setFromObject(it.mesh).translate(DROP.clone().divideScalar(2.6))));   // 옆에서 오는 덩어리까지 화면에
    group.position.y = 2 - bb.min.y;   // 바닥 위에 올린다
    const center = bb.getCenter(new THREE.Vector3()); center.y += group.position.y;
    const size = bb.getSize(new THREE.Vector3()).length();
    arrows.forEach((x) => model.remove(x)); arrows = [];
    if (n > 0 && !cfg.up[n]) {
      model.updateMatrixWorld(true);
      if (twice()) {
        [0, -190].forEach((x) => {
          const down = arrow(new THREE.Vector3(x, 140, 0), new THREE.Vector3(x, 45, 0)), ahead = arrow(new THREE.Vector3(x - 10, 45, 0), new THREE.Vector3(x + 80, 45, 0));
          ahead.userData.second = true; arrows.push(down, ahead);
          if (x === 0) {   // 번호표는 앞쪽 화살표에만
            const one = tag('1', new THREE.Vector3(x, 175, 0)), two = tag('2', new THREE.Vector3(x + 125, 45, 0));
            two.userData.second = true; model.add(one, two); arrows.push(one, two);
          }
        });
      }
      items.filter((it) => !twice() && moving(it) && way(it).lengthSq()).forEach((it) => {
        const c = model.worldToLocal(new THREE.Box3().setFromObject(it.mesh).getCenter(new THREE.Vector3()));
        arrows.push(arrow(c.clone().addScaledVector(way(it), 0.8), c.clone().addScaledVector(way(it), 0.15)));
      });
      move(0);
    }
    ctl.clock = 0; heard = 0; ctl.paused = false; ctl.once = false; ctl.end = twice() ? 5200 : 4200; anim();
    return { center, size };
  };
  return { group, show, ctl, merge: [J], moves: SLIDE ? { [J]: ['① 위에서 내려놓기', '② 앞(코 쪽)으로 밀어 끼우기'] } : {}, stop: () => cancelAnimationFrame(raf) };
};
})();
