// 메타 '경첩' 접기: 통 축(부품 로컬 x축) 둘레로 로컬 z<0 날개(h4~h6)를 deg 도 돌린다(+ = 로컬 -y 쪽). 각도 0 은 원래 부품 그대로다(이 파일을 안 탄다).
// 파이썬 조립 도구의 같은 식 = scripts/assembly-tools/partlib_meta.py folded(). 검사: node public/design-fold.js
(function (g) {
  const turn = (deg) => { const a = -deg * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); return (v) => [v[0], v[1] * c - v[2] * s, v[1] * s + v[2] * c]; };
  function connectors(conn, deg) {
    const R = turn(deg), fix = (v) => R(v).map((x) => Math.round(x * 1e4) / 1e4 + 0);
    return Object.assign({}, conn, { holes: ((conn || {}).holes || []).map((h) => (h.pos[2] < 0 ? Object.assign({}, h, { pos: fix(h.pos), dir: fix(h.dir) }) : h)) });
  }
  // 만들어진 3D 모델(점·면)에서 접는 날개의 삼각형만 돌린다 — 통(반지름 3)은 그대로, 날개 뿌리는 통 겉면 위를 따라 돈다
  function model(data, deg) {
    const R = turn(deg), b = data.bbox, ctr = [0, 1, 2].map((i) => (b.min[i] + b.max[i]) / 2);
    const idx = data.index || Array.from({ length: data.position.length / 3 }, (_, i) => i);
    const pos = new Float32Array(idx.length * 3), nor = new Float32Array(idx.length * 3);
    for (let t = 0; t < idx.length; t += 3) {
      const v = [0, 1, 2].map((k) => [0, 1, 2].map((i) => data.position[idx[t + k] * 3 + i] - ctr[i]));
      const wing = v[0][2] + v[1][2] + v[2][2] < 0 && v.some((p) => Math.hypot(p[1], p[2]) > 3.02);
      for (let k = 0; k < 3; k++) {
        const n = [0, 1, 2].map((i) => data.normal[idx[t + k] * 3 + i]);
        (wing ? R(v[k]) : v[k]).forEach((x, i) => { pos[(t + k) * 3 + i] = x + ctr[i]; });
        (wing ? R(n) : n).forEach((x, i) => { nor[(t + k) * 3 + i] = x; });
      }
    }
    const min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity];
    for (let i = 0; i < pos.length; i++) { min[i % 3] = Math.min(min[i % 3], pos[i]); max[i % 3] = Math.max(max[i % 3], pos[i]); }
    return Object.assign({}, data, { position: pos, normal: nor, index: null, bbox: { min, max }, center: ctr });   // center: 접어도 부품 자리(원점)는 통 축
  }
  // 겹침 검사용 상자: 고정 날개 · 통 · 접은 날개
  function boxes(deg) {
    const R = turn(deg), a = deg * Math.PI / 180, c = Math.abs(Math.cos(a)), s = Math.abs(Math.sin(a));
    return [{ c: [0, -0.75, 8.5], h: [15, 0.75, 5.5] }, { c: [0, 0, 0], h: [15, 2.5, 2.5] },
      { c: R([0, -0.75, -8.5]), h: [15, c * 0.75 + s * 5.5, s * 0.75 + c * 5.5] }];
  }
  g.IVS_FOLD = { connectors, model, boxes };
  if (typeof require !== 'undefined' && require.main === module) {
    const assert = require('assert');
    const conn = require('../scripts/assembly-tools/conn_brand_메타.json')['경첩'];
    assert.deepStrictEqual(connectors(conn, 0), conn);
    const f = connectors(conn, 90);
    assert.deepStrictEqual(f.holes.slice(0, 3), conn.holes.slice(0, 3));
    assert.deepStrictEqual(f.holes.slice(3).map((h) => h.pos), [[-5, -9, 0.75], [0, -9, 0.75], [5, -9, 0.75]]);
    const d = { position: new Float32Array([0, 0, -14, 1, 0, -14, 0, -1.5, -14]), normal: new Float32Array([0, 1, 0, 0, 1, 0, 0, 1, 0]), index: null, bbox: { min: [-15, -3, -14], max: [15, 3, 14] } };
    assert.deepStrictEqual(Array.from(model(d, 90).position.slice(0, 3)).map((x) => Math.round(x) + 0), [0, -14, 0]);
    console.log('경첩 접기 검사 통과');
  }
})(typeof window !== 'undefined' ? window : globalThis);
