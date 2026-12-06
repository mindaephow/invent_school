# EQ로봇 키즈 1권 5차시 "가위"(강사용 조립도 PDF 4쪽: 2~3쪽 1~4번 + 완성(초록 2개 → 5번), 4쪽 사용부품 목록)
# LIST: 노랑 꺾임(긴) 2, 노랑 곡선 2, 초록 90° 2, 25mm 부싱축 5, 2구 부싱 2, 축 연결 부싱 1
# 평면(xz)에 놓는다. 두 날은 축(0,0)에서 엇갈린다: 손잡이는 +x, 날은 −x. 두 번째 벌은 첫 벌의 거울.
import os as _o, sys as _s
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, 'asmlib.py')) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
from eqlib import *

A = start("eqk05", "가위", "가위 조립도 PDF 2~3쪽 (1~5단계)", {"target": [-25, 40, 0], "radius": 380, "theta": 0.75, "phi": 0.7}, __name__ == "__main__")
DOWN = Rz(-90)
R1, C1R = Ry(57) @ Rx(180), Ry(-10.5)          # 첫 벌: 긴 꺾임, 곡선
R2, C2R = Ry(-57), Ry(10.5) @ Rx(180)          # 둘째 벌(거울)

def step(n, note, slot=1, history=None, hide=()):
    s = A.step("[교재 %s] %s" % (n, note)); s.kw["slot"] = slot
    if history: s.kw["history"] = history
    if hide: s.kw["hideMade"] = {str(k): g for k, g in hide}
    return s

def pins(s, C, L):
    a = s.attach("25mm 부싱축", DOWN, {"p1": (C, "h6")}, hover=30, pegDepth=22, joinOrder=1)
    b = s.attach("25mm 부싱축", DOWN, {"p1": (C, "h5")}, hover=30, pegDepth=22, joinOrder=1)
    return a, b

def under(s, n, R, mine, host, hole, axle, th, hov):
    p = host.hole(hole)["pos"]; bottom = p[1] - 1.75 - th
    return s.place_rest(n, R, mine, host, hole, (0, -1, 0), recv=True, via=(axle, "p1"), dir=(0, -1, 0), hover=hov, joinOrder=2, faceMarks=[(float(p[0]), float(bottom), float(p[2]))], thick=th)

h4 = np.array([-2.797, 0.0, 20.373])
s = step(1, "긴 꺾임 프레임 위에 곡선 프레임을 두 칸 겹쳐 올리고 25mm 부싱축 2개로 끼웁니다. 둥근 프레임이 위로 옵니다.", 1, "창고 1에서 조립 → 그룹 1")
L1 = s.place("1×9 굴절 프레임", R1, tuple(np.array([0.0, 41.75, 0.0]) - R1 @ h4))
K1 = s.place_next("1×6 둥근 프레임", C1R, "h6", L1, "h2", (0, 3.5, 0))
a1, b1 = pins(s, K1, L1)
s = step(2, "뒷면으로 나온 두 축에 2구 부싱을 끼웁니다.")
U1 = under(s, "2구 부싱", Ry(-123), "h1", L1, "h2", a1, 3.5, 30)

s = step(3, "마주 보도록 같은 것을 하나 더 만듭니다.", 2, "창고 2에서 조립 → 그룹 2", [(1, "그룹 1"), (2, "그룹 1")])
L2 = s.place_next("1×9 굴절 프레임", R2, "h4", L1, "h4", (0, -3.5, -90))
K2 = s.place_next("1×6 둥근 프레임", C2R, "h6", L2, "h2", (0, 3.5, 0))
a2, b2 = pins(s, K2, L2)
U2 = under(s, "2구 부싱", Ry(123), "h1", L2, "h2", a2, 3.5, 30)

s = step(4, "두 벌의 꺾인 곳 구멍을 겹치고 25mm 부싱축 1개를 끼운 뒤, 아래에서 축 연결 부싱으로 고정합니다.", 1, "창고 2에서 불러와서 그룹 1에 합침")
s.move_made(A.group("그룹 2", [L2, K2, a2, b2, U2]), np.eye(3), pivot=(0, 0, 0), shift=(0, 0, 90), dir=(0, 0, -1), hover=40, group="그룹 2", noGuide=True)
PV = s.attach("25mm 부싱축", DOWN, {"p1": (L1, "h4")}, hover=30, pegDepth=22, joinOrder=1)
under(s, "축 연결 부싱", np.eye(3), "h1", L2, "h4", PV, 13, 22)

s = step("완성", "1×2 직각프레임 2개를 두 날 끝에 끼우면 가위가 완성됩니다.")
for K, th in ((K1, -183), (K2, 183)):
    s.place_next("1×2 직각프레임", Ry(th), "h1", K, "h1", (0, 3.5, 0), loose=True, dir=(0, 1, 0), hover=30)   # 날 끝의 홈에 끼우는 결합(연결점 없음) → loose

finish(A, "eqk05",
       {1: "1×9 굴절 프레임 1, 1×6 둥근 프레임 1, 25mm 부싱축 2", 2: "2구 부싱 1", 3: "1×9 굴절 프레임 1, 1×6 둥근 프레임 1, 25mm 부싱축 2, 2구 부싱 1", 4: "25mm 부싱축 1, 축 연결 부싱 1", 5: "1×2 직각프레임 2"},
       {1: (0.75, 0.7), 2: (0.75, 2.3), 3: (0.75, 0.6), 4: (0.75, 0.75)})
