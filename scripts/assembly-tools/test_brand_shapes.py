"""메타 부품 모양 시험: 화면 검사(design-collision.js)와 이동 길 검사(violations_meta.py)가 같은 모양을 같게 본다. python test_brand_shapes.py"""
import json, subprocess
import numpy as np
import violations_meta as v

WHEEL, NUT = v._shapes()["중간바퀴"], v._shapes()["너트"]
I, Z = np.eye(3), np.zeros(3)
# (설명, 너트를 두는 자리, 닿아야 하나) — 바퀴는 축(y) 방향으로 60 위에서 내려온다
CASES = [("둥근 바퀴의 네모 모서리 자리(반지름 38) 통과", (27, 0, 27), False),
         ("타이어(반지름 28) 관통", (20, 0, 20), True),
         ("휠 안쪽 빈 속(반지름 10, y -6) 에 이미 있는 너트", (10, -6, 0), None)]
for name, at, want in CASES[:2]:
    hit = v._path_hit(WHEEL, Z, I, np.array((0.0, 1.0, 0.0)), 60.0, NUT, np.array(at, float), I, 0.05, 0.5)
    assert (hit is not None) == want, ("py", name, hit)

JS = """
global.window={};eval(require('fs').readFileSync('../../public/design-collision.js','utf8'));
const C=window.IVS_COLLISION,d=JSON.parse(require('fs').readFileSync('dims_meta.json'));
const w=C.coreBoxes('중간바퀴',d['중간바퀴']),n=C.coreBoxes('너트',d['너트']),q={x:0,y:0,z:0,w:1},o={x:0,y:0,z:0};
const at=(p)=>C.boxesOverlap(w,o,q,n,{x:p[0],y:p[1],z:p[2]},q,0.05);
console.log(JSON.stringify([at([27,0,27]),at([20,0,20]),at([10,-6,0])]));
"""
got = json.loads(subprocess.run(["node", "-e", JS], capture_output=True, text=True, encoding="utf-8", cwd=v.HERE, check=True).stdout)
assert got == [False, True, False], ("js", got)   # 셋째 = 휠 안쪽은 비어 있다
print("메타 부품 모양 시험 통과")
