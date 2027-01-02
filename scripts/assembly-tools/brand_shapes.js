// 이동 길 검사(violations_*.py)가 화면 검사와 같은 부품 모양을 읽는다: design-collision.js coreBoxes 를 그대로 JSON 으로 낸다.
//   node brand_shapes.js <conn json> <dims json>   → {부품 이름: 상자 목록} (모양 규칙이 없는 부품은 빠진다)
const fs = require('fs'), path = require('path');
global.window = {};
eval(fs.readFileSync(path.join(__dirname, '..', '..', 'public', 'design-collision.js'), 'utf8'));
const C = window.IVS_COLLISION, [conn, dims] = process.argv.slice(2).map((f) => JSON.parse(fs.readFileSync(path.resolve(__dirname, f), 'utf8')));
C.setHoles(conn);
const out = {};
for (const n of Object.keys(dims)) { const b = C.coreBoxes(n, dims[n]); if (b) out[n] = b.map((x) => ({ c: x.c, h: x.h, ry: x.ry || 0, rz: x.rz || 0 })); }
process.stdout.write(JSON.stringify(out));
