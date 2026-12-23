# 프로보 테크닉 전용 사본 — test_stacked.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# EQ 얹기만 한 결합 점검(violations.stacked_loose) — eqcfox 2번 귀(사용자 2026-12-06)
import numpy as np, partlib_technic as partlib
from types import SimpleNamespace as N
from asmlib_technic import Part
from violations_technic import stacked_loose
partlib.use_brand("EQ")
s1 = N(index=1, kw={}, parts=[]); A = N(steps=[s1], brand="EQ")
F = Part("1×3 프레임", np.eye(3), (0, 0, 0), s1); s1.parts.append(F)
def ear(R, p, **ex):
    q = Part("1×2 둔각프레임", R, p, s1, dict(loose=True, **ex)); q._on = F; s1.parts[1:] = [q]; return stacked_loose(A)
h3 = F.hole("h3")["pos"]
assert len(ear(np.eye(3), h3 + np.array([10.8, 3.5 + 6.6, 0]))) == 1      # 판 위에 평행으로 얹음 → 걸림
Rx = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)                     # 귀 판을 세움(직각) = 홈 결합
assert ear(Rx, h3 - Rx @ np.array([-10.8, -6.6, 0])) == []
A.brand = "프로보 테크닉"; assert ear(np.eye(3), h3 + np.array([10.8, 10.1, 0])) == []   # 큐보는 보지 않는다
print("ok")
