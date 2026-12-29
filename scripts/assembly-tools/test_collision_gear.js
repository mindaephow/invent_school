// node scripts/assembly-tools/test_collision_gear.js — 큐보 기어 옆 블록 겹침 판정: 대각선 옆칸은 통과, 바로 옆칸·기어 위는 겹침
const assert = require('assert'), fs = require('fs'), path = require('path');
global.window = {};
eval(fs.readFileSync(path.join(__dirname, '../../public/design-collision.js'), 'utf8'));
const C = window.IVS_COLLISION, q = { x: 0, y: 0, z: 0, w: 1 };
const gear = C.coreBoxes('작은기어', [17.6, 8, 17.6]), block = [{ c: [0, 0, 0], h: [5, 10, 5] }];
const hit = (x, z) => C.boxesOverlap(gear, { x: 0, y: 0, z: 0 }, q, block, { x, y: 0, z }, q, 0.3);
assert(!hit(10, 10), '대각선 옆칸은 통과');
assert(hit(10, 0), '바로 옆칸은 겹침');
assert(hit(0, 0), '기어 위는 겹침');
console.log('ok');
