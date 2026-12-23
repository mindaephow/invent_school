// 프로보 테크닉 전용 사본 — test_band_follow.mjs 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
// 고무줄 follow — follow 없는 줄은 그대로, follow 있으면 부품이 제자리에서 벗어난 만큼 옮겨진다
import fs from 'node:fs';
import assert from 'node:assert';
const read = (f) => fs.readFileSync(new URL('../../public/' + f, import.meta.url), 'utf8');
const followBands = new Function(read('design-assembly.js').match(/function followBands\(bands, list\) \{[\s\S]*?\n  \}/)[0] + '; return followBands;')();
const bandFollow = (parts) => new Function('assemblyListParts', read('design.html').match(/function bandFollow\(m\)\{.*\}/)[0] + '; return bandFollow;')(parts);
const list = [{ key: '15:0', pos: [0, 60, 0], final: [0, 0, 0] }, { key: '1:0', pos: [5, 5, 5], final: null }];
const plain = { pts: [[0, 0, 0]] };
assert.strictEqual(followBands([plain], list)[0], plain);                                     // follow 없음 → 같은 객체
assert.deepStrictEqual(followBands([{ follow: '15:0' }], list)[0].follow, { i: 0, at: [0, 0, 0] });
assert.deepStrictEqual(followBands([{ follow: '1:0' }], list)[0].follow, { i: 1, at: [5, 5, 5] });   // 안 움직이는 부품 → 오프셋 0
assert.strictEqual(followBands([{ follow: '9:9' }], list)[0].follow, null);                    // 화면에 없는 부품 → 제자리
let got = null;
const mesh = { userData: { follow: { i: 0, at: [0, 0, 0] } }, position: { set: (...v) => { got = v; } } };
bandFollow([{ body: { position: { x: 0, y: 60, z: 0 } } }])(mesh);
assert.deepStrictEqual(got, [0, 60, 0]);
got = null; bandFollow([])({ userData: {}, position: mesh.position });
assert.strictEqual(got, null);
console.log('ok');
