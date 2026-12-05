# EQ로봇 키즈 1권 3차시 "로봇친구"(강사용 조립도 PDF 6쪽: 2~4쪽 1~11번 + 5쪽 완성(12번 팔 달기, 13번 세우기), 6쪽 사용부품 목록)
# LIST: 5단 3, 4단 2, 2단 2, 주황 5칸 2, 파랑 판(소) 2, 노랑 L자 2, 초록 5칸 2, 큰바퀴 1, 50mm축(중) 1, 축연결부싱 1, 6면 돌기 2, 4면 돌기 2, 1구부싱 2
# 눕힌 좌표: 머리 −x, 발 +x. 1~4번은 등이 위, 5번에서 뒤집어 앞이 위. 축 쌓기: 연결부싱 13 + 바퀴 15 + 1구부싱 3.5 + 목 브릭 12.8 + 1구부싱 3.5 = 47.8 (축 50).
import os as _o, sys as _s
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, 'asmlib.py')) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
from eqlib import *

A = start("eqk03", "로봇친구", "로봇친구 조립도 PDF 2~5쪽 · 로봇친구 (1~13단계)", {"target": [10, 70, 0], "radius": 380, "theta": 0.7, "phi": 0.8}, __name__ == "__main__")
I = np.eye(3)
FL = Rx(180)
R2 = R_cols((0, 1, 0), (0, 0, 1))       # 세운 2단: 돌기 좌우, 구멍 앞뒤
LF = R_cols((-1, 0, 0), (0, 0, 1))      # 옆면의 노랑 L자: 한 팔은 다리 따라, 한 팔은 위로

def step(n, note, slot=1, history=None, hide=()):
    s = A.step("[교재 %s] %s" % (n, note)); s.kw["slot"] = slot
    if history: s.kw["history"] = history
    if hide: s.kw["hideMade"] = {str(k): g for k, g in hide}
    return s

s = step(1, "큰바퀴에 중간 축(50mm)을 끼우고 앞쪽에 축연결부싱을 끼웁니다.", 1, "창고 1에서 조립 → 그룹 1")
W = s.place("큰바퀴", I, (-19.5, 80.5, 0))
BS = s.place_rest("축연결부싱", I, "h1", W, "h1", (0, -1, 0), dir=(0, -1, 0), hover=30)
AX = s.attach("50mm축(중)", Rz(90), {"p1": (BS, "h1")}, hover=58, pegDepth=50)     # 축 밑동 = 부싱 아래 면
s = step(2, "뒤쪽 축에 1구부싱, 5단브릭(끝에서 두 번째 구멍), 1구부싱 순서로 끼웁니다.")
def thread(n, R, mine, host, hole, fy, th, hov, order):
    """축 위쪽에서 끼우는 부품: 앞 부품 면에 닿게 놓고, 화살표 머리는 자기 구멍(fy = 구멍 윗면 높이)에 찍는다."""
    return s.place_rest(n, R, mine, host, hole, (0, 1, 0), recv=True, via=(AX, "p1"), dir=(0, 1, 0), hover=hov, joinOrder=order, faceMarks=[(-19.5, fy, 0)], thick=th)
U1 = thread("1구부싱", I, "h1", W, "h1", 91.5, 3.5, 40, 1)
N = thread("5단브릭", Rx(90), "h2", U1, "h1", 104.3, 12.8, 55, 2)
U2 = thread("1구부싱", I, "h1", N, "h2", 107.8, 3.5, 70, 3)
s = step(3, "4단브릭 2개를 5단브릭 아래쪽 양옆에 대고 옆 돌기를 4단브릭 구멍에 끼웁니다.")
Q1 = s.recv("4단브릭", I, {"h1": (N, "p4"), "h3": (N, "p5")}, hover=30)      # +z
Q2 = s.recv("4단브릭", I, {"h1": (N, "p9"), "h3": (N, "p10")}, hover=30)     # −z
s = step(4, "5단브릭 2개를 4단브릭 바깥에 대어 다리를 만듭니다.")
G1 = s.attach("5단브릭", Rx(90), {"p6": (Q1, "h5"), "p7": (Q1, "h7")}, hover=30)   # +z
G2 = s.attach("5단브릭", Rx(90), {"p1": (Q2, "h5"), "p2": (Q2, "h7")}, hover=30)   # −z

s = step(5, "바퀴 앞면이 보이게 뒤집고, 4면 돌기 2개를 4단브릭 바깥 구멍에 끼웁니다.")
body = [BS, W, AX, U1, N, U2, Q1, Q2, G1, G2]
s.move_made(A.group("그룹 1", body), FL, pivot=(0, 85, 0), hover=0.01, group="그룹 1", noGuide=True)
LP, LM, GP, GM = Q2, Q1, G2, G1        # 뒤집은 뒤 +z / −z 쪽
JP = s.attach("4면 돌기", Ry(90), {"p1": (LP, "h1")}, hover=30)
JM = s.attach("4면 돌기", Ry(90), {"p2": (LM, "h1")}, hover=30)
s = step(6, "주황 5칸 프레임 2개를 양옆에 대고 4면 돌기와 다리 돌기에 끼웁니다.")
OP = s.recv("주황 5칸 프레임", Rx(90), {"h2": (JP, "p2"), "h4": (GP, "p6"), "h5": (GP, "p7")}, hover=30)
OM = s.recv("주황 5칸 프레임", Rx(90), {"h2": (JM, "p1"), "h4": (GM, "p1"), "h5": (GM, "p2")}, hover=30)
s = step(7, "파랑 판(소) 1개를 바퀴 바로 아래 몸통에 얹어 돌기에 끼웁니다.")
s.recv("파랑 판(소)", Ry(90), {"h2": (JP, "p3"), "h10": (JM, "p3"), "h4": (LP, "p5"), "h3": (LP, "p6"), "h8": (LM, "p5"), "h7": (LM, "p6")}, hover=30)
P1 = A.parts[-1]
s = step(8, "파랑 판(소) 1개를 이어서 얹습니다.")
P2 = s.recv("파랑 판(소)", Ry(90), {"h4": (LP, "p7"), "h3": (LP, "p8"), "h8": (LM, "p7"), "h7": (LM, "p8")}, hover=30)

hide9 = [(k, "그룹 1") for k in range(1, 9)]
s = step(9, "노랑 L자 프레임에 2단브릭을 끼운 발을 2개 만듭니다.", 2, "창고 2에서 조립 → 그룹 2", hide9)
YP = s.place_next("노랑 L자 프레임", LF, "h2", OP, "h5", (26, 40, 0))
TP = s.attach("2단브릭", R2, {"p1": (YP, "h4"), "p2": (YP, "h5")}, hover=30)
YM = s.place_next("노랑 L자 프레임", LF, "h2", OM, "h5", (26, 40, 0))
TM = s.attach("2단브릭", R2, {"p3": (YM, "h4"), "p4": (YM, "h5")}, hover=30)
s = step(10, "발 2개를 양옆에서 대고 다리 끝 옆 돌기에 끼웁니다.", 1, "창고 2에서 불러와서 그룹 1에 합침")
for g, ps, z in (("오른발", [YP, TP], 1), ("왼발", [YM, TM], -1)):   # 옆 돌기라 옆에서 민다(사용자 2026-12-05)
    s.move_made(A.group(g, ps), I, pivot=(0, 0, 0), shift=(0, -40, 0), dir=(0, 0, z), hover=40, group=g, marks="auto", recv=(ps[0],))

s = step(11, "초록 5칸 프레임 끝에 6면 돌기를 끼워 팔을 2개 만듭니다.", 3, "창고 3에서 조립 → 그룹 3", [(k, "그룹 1") for k in range(1, 11)])
HP = s.place_next("초록 5칸 프레임(가운데 돌기)", Rx(90), "h1", OP, "h1", (0, 47.9, 12.9))
KP = s.attach("6면 돌기", I, {"p5": (HP, "h1")}, hover=25)
HM = s.place_next("초록 5칸 프레임(가운데 돌기)", Rx(-90), "h1", OM, "h1", (0, 47.9, -12.9))
KM = s.attach("6면 돌기", I, {"p6": (HM, "h1")}, hover=25)
s = step(12, "팔 2개를 양옆에서 대고 6면 돌기를 주황 프레임 맨 위 구멍에 끼웁니다.", 1, "창고 3에서 불러와서 그룹 1에 합침")
for g, ps, z in (("오른팔", [HP, KP], 1), ("왼팔", [HM, KM], -1)):
    s.move_made(A.group(g, ps), I, pivot=(0, 0, 0), shift=(0, -47.9, 0), dir=(0, 0, z), hover=40, group=g, marks="auto")
s = step("완성", "일으켜 세우면 로봇친구가 완성됩니다.", 1, "그룹 1을 세움")
ALL = [*body, JP, JM, OP, OM, P1, P2, YP, TP, YM, TM, HP, KP, HM, KM]
s.move_made(A.group("그룹 1", ALL), R_cols((0, -1, 0), (0, 0, 1)), pivot=(0, 0, 0), shift=(0, 97.4, -72), hover=0.01, group="그룹 1", noGuide=True)

finish(A, "eqk03",
       {1: "큰바퀴 1, 50mm축(중) 1, 축연결부싱 1", 2: "5단브릭 1, 1구부싱 2", 3: "4단브릭 2", 4: "5단브릭 2", 5: "4면 돌기 2", 6: "주황 5칸 프레임 2",
        7: "파랑 판(소) 1", 8: "파랑 판(소) 1", 9: "노랑 L자 프레임 2, 2단브릭 2", 10: "없음(합치는 단계)", 11: "초록 5칸 프레임(가운데 돌기) 2, 6면 돌기 2", 12: "없음(합치는 단계)", 13: "없음(세우는 단계)"},
       {1: (0.5, 1.0), 2: (0.7, 0.75), 11: (0.5, 0.8), 12: (0.7, 0.75), 13: (0.45, 1.15)})
