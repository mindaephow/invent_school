// 프로보 테크닉 전용 사본 — test_play_order.mjs 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
// 재생은 부품을 한 개씩 결합한다 — design-assembly.js 의 playOrders 를 그대로 꺼내 확인
import fs from 'node:fs';
import assert from 'node:assert';
const src = fs.readFileSync(new URL('../../public/design-assembly.js', import.meta.url), 'utf8');
const body = src.match(/function playOrders\(list\) \{[\s\S]*?return out;\s*\}/)[0];
const playOrders = new Function(body + '; return playOrders;')();
const p = (o = {}) => ({ final: [0, 0, 0], playDir: '0,0,1', ...o });
assert.deepStrictEqual(playOrders([p(), p(), p()]), [1, 1.001, 1.002]);                       // 새 부품 셋 → 하나씩
assert.deepStrictEqual(playOrders([p({ order: 2 }), p(), p()]), [2, 1, 1.001]);              // joinOrder 는 그대로 앞선다
assert.deepStrictEqual(playOrders([p({ together: 'g|a|' }), p({ together: 'g|a|' }), p({ together: 'g|b|' })]), [1, 1, 1.001]); // 묶음은 같이
assert.deepStrictEqual(playOrders([p(), p({ rides: true }), p()]), [1, 1, 1.001]);           // 실려 오는 부품은 같이
assert.deepStrictEqual(playOrders([{ final: null }, p()]), [1, 1]);
console.log('ok');
