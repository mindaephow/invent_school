# 큐보 4권 4륜구동 자동차(교재 28~35쪽) — 조립 프로그램(asmlib)으로 만든다.
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 23개 종류):
#   2단블록 8
#   3단블록 10
#   15프레임 5
#   115프레임 2
#   27프레임 4
#   35프레임 2
#   37프레임 2
#   39프레임 1
#   515프레임 4
#   713프레임 1
#   리벳 14
#   부시 16
#   T축 6
#   축 4
#   작은기어 4
#   큰기어 6
#   DC모터 2
#   메인보드 1
#   리모컨 1
#   중간바퀴 4
#   LED센서 2
#   3P 케이블 2
#   리튬인산철 SET 2
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib import *

A = Asm("cubo-4-fourwheel", "4륜구동 자동차", "교재 28~35쪽 · 4륜구동 자동차 (1~39단계)", camera={"target": [37.5, 55, 15], "radius": 430, "theta": 0.45, "phi": 1.0},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("fourwheel_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("fourwheel_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# 쪽 표(01): 28쪽 완성품·LIST·1~2 / 29쪽 3~8 / 30쪽 9~14 / 31쪽 15~20 / 32쪽 21~26 / 33쪽 27~32 / 34쪽 33~38 / 35쪽 39+완성 (36쪽 작동방법, 37쪽 동작 프로그램)
_PAGE = {1: 28, 2: 28, **{n: 29 + (n - 3) // 6 for n in range(3, 39)}, 39: 35}
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_PAGE[_n], _PAGE[_n]), noPart=True) for _n in range(1, 40)]
for _k in range(1, 40): A.steps[_k - 1].cam = (-0.79, 0.95, False, None, None, None); A.steps[_k - 1].camSrc = "guess"

# 04 창고 정리(1차) — 창고 1 = 첫째 옆판·몸통, 2 = 둘째 옆판(10~17), 3 = 블록 2개+27프레임 2장(24), 4 = 앞 판 묶음(28·29)
_SLOT = {**{n: 1 for n in range(1, 40)}, **{n: 2 for n in range(10, 18)}, 24: 3, 28: 4, 29: 4}
_HIST = {1: "창고 1에서 시작", 10: "창고 2에서 새 묶음(둘째 옆판)", 18: "창고 2의 10~17번 묶음을 창고 1 로 가져와 조립", 19: "창고 1에서 조립", 24: "창고 3에서 새 묶음(3단블록과 27프레임)",
         25: "창고 3의 24번 묶음을 창고 1 로 가져와 조립", 28: "창고 4에서 새 묶음(앞 판)", 30: "창고 4의 28~29번 묶음을 창고 1 로 가져와 조립"}
_HIDE = {**{n: range(1, 10) for n in range(10, 18)}, 24: range(1, 24), 28: range(1, 28), 29: range(1, 28)}
_SHOW = {n: list(range(10, 18)) + ([24] if n >= 25 else []) + ([28, 29] if n >= 30 else []) for n in range(18, 40) if _SLOT[n] == 1}
for _k in range(1, 40):
    _st = A.steps[_k - 1]; _st.kw["slot"] = _SLOT[_k]
    if _k in _HIST: _st.kw["history"] = _HIST[_k]
    if _k in _HIDE: _st.kw["hideMade"] = {str(j): True for j in _HIDE[_k]}
    if _k in _SHOW: _st.kw["showMade"] = _SHOW[_k]

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.

# 번호 블록 — 첫 옆판(로봇 오른쪽 -X, 칸 +Z=앞·줄1=위): 판 로컬 +y(홀면) = -X(바깥, 기어 쪽), 모터·블록은 +X(안쪽)
import moves as mv
R_P = np.column_stack([(0, 0, 1), (-1, 0, 0), (0, -1, 0)])      # 515프레임·기어 자세(로컬 y=-X, 로컬 x=+Z)
R_MOT = np.column_stack([(0, 0, -1), (-1, 0, 0), (0, 1, 0)])    # DC모터: 돌기·십자 면(+y) = -X, 케이블(+z) = 위
R_B2 = np.column_stack([(0, 1, 0), (0, 0, -1), (-1, 0, 0)])     # 2단블록: 긴 변 세로, p3·p4(+z) = -X
R_TS = np.column_stack([(0, -1, 0), (1, 0, 0), (0, 0, 1)])      # T축·축: 꽂는 끝(+y) = +X
def _h(col, row): return "h%d" % ((row - 1) * 15 + col)
def _gear(s, col, kind, hole):
    return s.place_rest(kind, R_P, hole, P1, _h(col, 4), (-1, 0, 0), dir=[-1, 0, 0])

# ── 1 ── 교재 28쪽: 515프레임 + DC모터(5칸 1·5줄) + 2단블록 2(8칸·15칸 1·2줄)
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 515프레임(첫째 옆판)의 안쪽에 DC모터(5칸 1·5줄)와 2단블록 2개(8칸·15칸 1·2줄)를 꽂는다."
PY = 46 / 2 + 10   # 큰기어 반지름(부품 크기 46) + 판 가운데와 4줄의 거리 10 — 큰기어가 바닥에 닿는 높이(A4)
P1 = s1.place("515프레임", R_P, (0, PY, 0))
M1 = s1.attach("DC모터", R_MOT, {"p1": (P1, _h(5, 1)), "p2": (P1, _h(5, 5))})
B1 = s1.attach("2단블록", R_B2, {"p4": (P1, _h(8, 1)), "p3": (P1, _h(8, 2))})
B2 = s1.attach("2단블록", R_B2, {"p4": (P1, _h(15, 1)), "p3": (P1, _h(15, 2))})

# ── 2 ── 교재 28쪽: 작은기어 + T축(5칸 4줄 = 모터 축 구멍과 동축)
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 바깥쪽에서 작은기어를 5칸 4줄에 대고 T축을 기어와 판에 꿰어 모터 축 구멍에 끼운다."
G1 = _gear(s2, 5, "작은기어", "h1")
G1.R, _d1 = mv.mesh_gear(G1.R, G1.p, R_P, G1.p + np.array([0, 0, 30.0]))
T1 = s2.attach("T축", G1.R @ R_P.T @ R_TS, {"p1": (G1, "h1")}, dir=[-1, 0, 0], horizontal=True, joinOrder=2)

# ── 3 ── 교재 29쪽: 큰기어+T축(8칸 4줄), 작은기어+T축(11칸 4줄), 안쪽 부시 2
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 큰기어는 8칸 4줄, 작은기어는 11칸 4줄에 T축으로 끼우고 안쪽에서 부시 2개로 잡는다."
G2 = _gear(s3, 8, "큰기어", "h3")
G3 = _gear(s3, 11, "작은기어", "h1")
G3.R, _d3 = mv.mesh_gear(G3.R, G3.p, G2.R, G2.p)
T2 = s3.attach("T축", R_TS, {"p1": (G2, "h3")}, dir=[-1, 0, 0], horizontal=True, joinOrder=2)
T3 = s3.attach("T축", G3.R @ R_P.T @ R_TS, {"p1": (G3, "h1")}, dir=[-1, 0, 0], horizontal=True, joinOrder=2)
mv.on_shaft(s3, "부시", T2, "+x", against=P1, joinOrder=3)
mv.on_shaft(s3, "부시", T3, "+x", against=P1, joinOrder=3)

# ── 4 ── 교재 29쪽: 큰기어+축(14칸 4줄), 안쪽 부시 1
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 큰기어를 14칸 4줄에 대고 긴 축을 꿴 뒤 안쪽에서 부시로 잡는다."
G4 = _gear(s4, 14, "큰기어", "h3")
X4 = s4.attach("축", R_TS, {"p1": (G4, "h3")}, dir=[-1, 0, 0])
mv.slide_end(X4, "+x", 2.5 + 5.5)   # 축 안쪽 끝 = 안쪽 부시 바깥 면(판 면 2.5 + 부시 두께 5.5)
X4.extra["pegDepth"] = round(2.5 + 5.5 - X4.extra["marks"][0][0], 3)   # 화살표 = 큰기어 바깥 면 → 축 안쪽 끝(G12)
mv.on_shaft(s4, "부시", X4, "+x", against=P1, joinOrder=2)

# ── 5 ── 교재 29쪽: 큰기어+축(2칸 4줄, 앞 번호 4번과 같은 방식), 안쪽 부시 1 (책 5번 링 = 2.02칸 4.06줄)
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 큰기어를 2칸 4줄에 대고 긴 축을 꿴 뒤 안쪽에서 부시로 잡는다."
G5 = _gear(s5, 2, "큰기어", "h3")
X5 = s5.attach("축", R_TS, {"p1": (G5, "h3")}, dir=[-1, 0, 0])
mv.slide_end(X5, "+x", 2.5 + 5.5)   # 축 안쪽 끝 = 안쪽 부시 바깥 면(4번과 같게)
X5.extra["pegDepth"] = round(2.5 + 5.5 - X5.extra["marks"][0][0], 3)
mv.on_shaft(s5, "부시", X5, "+x", against=P1, joinOrder=2)

# ── 6 ── 교재 29쪽: 3단블록 2개(긴 변 앞뒤)를 판 바깥에서 줄1에 — 뒤 2·4칸, 앞 12·14칸 (책 6번 링 = 2.03·4.06·12.03·13.89칸 1줄)
R_B3 = np.column_stack([(0, 0, -1), (0, 1, 0), (1, 0, 0)])     # 3단블록: 긴 변 Z, 구멍 위(+Y), 돌기 면(p3~p5) = +X(판 쪽), p6~p8 = -X(7번 둘째 판 쪽)
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 3단블록 2개를 첫째 옆판 바깥쪽 맨 윗줄(2·4칸, 12·14칸)에 꽂는다."
K1 = s6.attach("3단블록", R_B3, {"p3": (P1, _h(2, 1)), "p5": (P1, _h(4, 1))})
K2 = s6.attach("3단블록", R_B3, {"p3": (P1, _h(12, 1)), "p5": (P1, _h(14, 1))})
K1.extra["skipMates"] = K2.extra["skipMates"] = ["3단블록.p4"]   # 교재 6은 블록 바깥 돌기 2곳만 화살표(가운데 돌기도 같이 꽂히지만 안 그린다)

# ── 7 ── 교재 29쪽: 둘째 515프레임(첫째 옆판과 평행)을 3단블록 바깥 돌기에 — 링 2·4·12·14칸 1줄, 긴 축 2개는 2·14칸 4줄 구멍을 지난다
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 둘째 515프레임을 3단블록 바깥 돌기(2·4칸, 12·14칸 1줄)에 맞춰 끼운다. 긴 축 2개는 2칸·14칸 4줄 구멍으로 빠져나온다."
P2 = s7.recv("515프레임", R_P, {_h(2, 1): (K1, "p7"), _h(4, 1): (K1, "p8"), _h(12, 1): (K2, "p7"), _h(14, 1): (K2, "p8")})
P2.extra["skipMates"] = ["3단블록.p6"]   # 교재 7은 블록마다 바깥 돌기 2곳만 화살표
P2.extra["faceMarks"] = [list(m) for m in P2.extra["marks"]]
for _x, _col in ((X5, 2), (X4, 14)):   # 축 통과 안내: 꼬리 = 축 바깥 끝, 머리 = 둘째 판의 받는 구멍(링 = 머리 - dir×두께/2 = 구멍 가운데)
    P2.extra["marks"].append([round(float(mv._box(_x)[0][0]), 3), round(float(_x.p[1]), 3), round(float(_x.p[2]), 3)])
    _c = P2.hole(_h(_col, 4))["pos"]; P2.extra["faceMarks"].append([round(float(v), 3) for v in _c + np.array(P2.extra["dir"], float) * 2.5])

# ── 8 ── 교재 29쪽: 둘째 판 바깥으로 나온 두 축 끝에 부시(좁은 쪽이 판을 향함)
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 둘째 판 바깥으로 나온 두 축 끝에 부시를 끼워 판에 닿게 민다."
U1 = mv.on_shaft(s8, "부시", X4, "-x", against=P2)
U2 = mv.on_shaft(s8, "부시", X5, "-x", against=P2)

# ── 9 ── 교재 30쪽: 35프레임(5칸 X·3줄 Y)을 DC모터 뒤(-Z) 옆 돌기 p3(위)·p4(아래)에 — 판 -X 끝 열의 3줄·1줄(h3·h1, 책 링 2쌍 = 화면 오른쪽 끝 열 위·아래)
R_35 = np.column_stack([(1, 0, 0), (0, 0, -1), (0, 1, 0)])     # 35프레임: 긴 변 X(+X 로 뻗음), 면 ±Z, 줄3 위
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 35프레임을 DC모터 뒤쪽 옆 돌기 2개에 끼운다. 판은 모터에서 안쪽(옆판 반대쪽)으로 뻗는다."
F9 = s9.recv("35프레임", R_35, {"h3": (M1, "p3"), "h1": (M1, "p4")})

# ── 10 ── 교재 30쪽: 둘째 옆판(1번의 X 거울, 창고 2) — 홀면 = +X(바깥), 1열 = +Z(앞). DC모터(11칸 1·5줄)·2단블록(1칸·8칸 1·2줄)은 -X 쪽에서 (책 링 6쌍)
R_P2 = np.column_stack([(0, 0, -1), (1, 0, 0), (0, -1, 0)])     # 515프레임: 로컬 y=+X, 로컬 x=-Z
R_MOT2 = np.column_stack([(0, 0, 1), (1, 0, 0), (0, 1, 0)])     # DC모터: 돌기·십자 면(+y) = +X, 케이블 = 위
R_B22 = np.column_stack([(0, 1, 0), (0, 0, 1), (1, 0, 0)])      # 2단블록: 긴 변 세로, p3·p4(+z) = +X
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 둘째 515프레임의 안쪽에 DC모터(11칸 1·5줄)와 2단블록 2개(1칸·8칸 1·2줄)를 꽂는다. 첫째 옆판의 거울쌍."
P10 = s10.place("515프레임", R_P2, (0, PY, 0))
M10 = s10.attach("DC모터", R_MOT2, {"p1": (P10, _h(11, 1)), "p2": (P10, _h(11, 5))})
B10 = [s10.attach("2단블록", R_B22, {"p4": (P10, _h(c, 1)), "p3": (P10, _h(c, 2))}) for c in (1, 8)]

# ── 11 ── 교재 30쪽: 2번의 X 거울 — 둘째 옆판 바깥(+X) 11칸 4줄(10번 모터 축 구멍과 동축)에 작은기어, T축(꽂는 끝 = -X)
R_TS2 = np.column_stack([(0, 1, 0), (-1, 0, 0), (0, 0, 1)])    # T축: 꽂는 끝(+y) = -X
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 바깥쪽에서 작은기어를 11칸 4줄에 대고 T축을 기어와 판에 꿰어 모터 축 구멍에 끼운다."
G11 = s11.place_rest("작은기어", R_P2, "h1", P10, _h(11, 4), (1, 0, 0), dir=[1, 0, 0])
G11.R, _d11 = mv.mesh_gear(G11.R, G11.p, R_P2, G11.p + np.array([0, 0, 30.0]))
T11 = s11.attach("T축", G11.R @ R_P2.T @ R_TS2, {"p1": (G11, "h1")}, dir=[1, 0, 0], horizontal=True, joinOrder=2)

# ── 12 ── 교재 30쪽: 3번의 X 거울 — 둘째 옆판 바깥(+X) 큰기어 8칸 4줄·작은기어 5칸 4줄(책 12 링이 5.4·8.4칸), T축(꽂는 끝 -X), 안쪽(-X) 부시 2
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 큰기어는 8칸 4줄, 작은기어는 5칸 4줄에 T축으로 끼우고 안쪽에서 부시 2개로 잡는다."
def _gear2(col, kind, hole):
    return s12.place_rest(kind, R_P2, hole, P10, _h(col, 4), (1, 0, 0), dir=[1, 0, 0])
G12 = _gear2(8, "큰기어", "h3")          # 11번 작은기어가 이 자세의 큰기어에 맞물리게 맞춰져 있다
S12 = _gear2(5, "작은기어", "h1")
S12.R, _d12 = mv.mesh_gear(S12.R, S12.p, G12.R, G12.p)
T12 = s12.attach("T축", R_TS2, {"p1": (G12, "h3")}, dir=[1, 0, 0], horizontal=True, joinOrder=2)
T13 = s12.attach("T축", S12.R @ R_P2.T @ R_TS2, {"p1": (S12, "h1")}, dir=[1, 0, 0], horizontal=True, joinOrder=2)
mv.on_shaft(s12, "부시", T12, "-x", against=P10, joinOrder=3)
mv.on_shaft(s12, "부시", T13, "-x", against=P10, joinOrder=3)

# ── 13·14 ── 교재 30쪽: 4·5번의 X 거울 — 둘째 옆판 바깥(+X) 2칸 4줄(13)·14칸 4줄(14)에 큰기어+긴 축(꽂는 끝 -X), 안쪽(-X) 부시 1
def _wheel(s, col):
    g = s.place_rest("큰기어", R_P2, "h3", P10, _h(col, 4), (1, 0, 0), dir=[1, 0, 0])
    x = s.attach("축", R_TS2, {"p1": (g, "h3")}, dir=[1, 0, 0])
    mv.slide_end(x, "-x", 2.5 + 5.5)   # 축 안쪽 끝 = 안쪽 부시 바깥 면(4·5번의 거울)
    x.extra["pegDepth"] = round(x.extra["marks"][0][0] + 2.5 + 5.5, 3)
    mv.on_shaft(s, "부시", x, "-x", against=P10, joinOrder=2)
    return g, x
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 큰기어를 2칸 4줄에 대고 긴 축을 꿴 뒤 안쪽에서 부시로 잡는다."
G13, X13 = _wheel(s13, 2)
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 큰기어를 14칸 4줄에 대고 긴 축을 꿴 뒤 안쪽에서 부시로 잡는다."
G14, X14 = _wheel(s14, 14)

# ── 15 ── 교재 31쪽: 6번의 X 거울 — 둘째 옆판 바깥(+X) 맨 윗줄에 3단블록 2개(앞 2·4칸, 뒤 12·14칸). 판 쪽(-X) p6~p8, 바깥(+X) p3~p5. 양 끝 모양(Z 방향)은 6번과 같은 회전
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 3단블록 2개를 둘째 옆판 바깥쪽 맨 윗줄(2·4칸, 12·14칸)에 꽂는다."
K15a = s15.attach("3단블록", R_B3, {"p8": (P10, _h(2, 1)), "p7": (P10, _h(4, 1))})
K15b = s15.attach("3단블록", R_B3, {"p8": (P10, _h(12, 1)), "p7": (P10, _h(14, 1))})
K15a.extra["skipMates"] = K15b.extra["skipMates"] = ["3단블록.p6"]   # 교재 15는 블록마다 2곳만 화살표

# ── 16 ── 교재 31쪽: 7번의 X 거울 — 바깥 515프레임을 3단블록 바깥 돌기에, 긴 축 2개는 2칸·14칸 4줄을 지난다
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 바깥 515프레임을 3단블록 바깥 돌기(2·4칸, 12·14칸 1줄)에 맞춰 끼운다. 긴 축 2개는 2칸·14칸 4줄 구멍으로 빠져나온다."
P16 = s16.recv("515프레임", R_P2, {_h(2, 1): (K15a, "p5"), _h(4, 1): (K15a, "p3"), _h(12, 1): (K15b, "p5"), _h(14, 1): (K15b, "p3")})
P16.extra["skipMates"] = ["3단블록.p4"]
P16.extra["faceMarks"] = [list(m) for m in P16.extra["marks"]]
for _x, _col in ((X13, 2), (X14, 14)):   # 축 통과 안내(7번과 같게)
    P16.extra["marks"].append([round(float(mv._box(_x)[1][0]), 3), round(float(_x.p[1]), 3), round(float(_x.p[2]), 3)])
    _c = P16.hole(_h(_col, 4))["pos"]; P16.extra["faceMarks"].append([round(float(v), 3) for v in _c + np.array(P16.extra["dir"], float) * 2.5])

# ── 17 ── 교재 31쪽: 8번의 X 거울 — 바깥 515프레임(16번) 밖(+X)으로 나온 긴 축 2개(2칸·14칸 4줄) 끝에 부시(좁은 쪽이 판을 향함)
s17 = SKEL[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 바깥 515프레임 밖으로 나온 두 축 끝에 부시를 끼워 판에 닿게 민다."
U3 = mv.on_shaft(s17, "부시", X13, "+x", against=P16)
U4 = mv.on_shaft(s17, "부시", X14, "+x", against=P16)

CAM = {1: (-1.50, 0.86), 2: (-1.13, 1.02), 3: (-1.08, 0.89), 4: (-0.84, 1.02), 5: (-2.20, 1.08), 6: (-2.04, 1.11), 7: (-2.11, 1.10), 8: (-2.09, 1.04), 9: (2.82, 1.05), 10: (1.85, 0.86), 11: (2.08, 1.09), 12: (1.04, 0.92), 13: (0.85, 0.99), 14: (2.17, 1.05), 15: (2.19, 1.10), 16: (2.20, 1.18), 17: (1.98, 0.96), 18: (2.81, 1.07), 19: (2.52, 1.00), 20: (2.53, 1.04)}
D16 = 318   # 16번 책 카메라 거리(mkfit3d 풀이값)
for _n, _c in CAM.items():
    A.steps[_n - 1].cam = (_c[0], _c[1], False, None, None, None); A.steps[_n - 1].camSrc = "fit"

# 3~5번 부시 띄움(G1c "결합되는 부분이 가리지 않을 만큼"): 그 번호 책 카메라에서 판 위·옆으로 온전히 드러나는 최소 거리를 계산한다(손 hover 없음)
def _shown(pt, at, cam, D=None, body=SKEL[0]):   # D = 책 카메라 거리(원근, mkfit3d 풀이값)
    # 부품 상자 모서리 8개에서 카메라 쪽으로 쏜 선이 판 상자를 지나지 않는가
    th, ph = cam; c = np.array([np.sin(ph) * np.sin(th), np.cos(ph), np.sin(ph) * np.cos(th)])
    lo, hi = mv._box(pt, at)
    for plo, phi in (mv._box(x) for x in body.parts):   # 1번 몸(판·모터·블록) 상자 — 모터·블록은 제자리로 본다
        for i in range(8):
            q = np.where([i & 1, i & 2, i & 4], hi, lo)
            u = c if D is None else (np.array((0, PY, 0)) + D * c - q); u = u / np.linalg.norm(u)
            t = np.sort(np.stack([(plo - q) / u, (phi - q) / u]), axis=0)
            if t[0].max() < t[1].min() and t[1].min() > 0: return False
    return True
for _n in (3, 4, 5):
    for _b in SKEL[_n - 1].parts:
        if _b.n != "부시": continue
        _d = np.array(_b.extra["dir"], float); _h = 1.0
        while _h < 200 and not _shown(_b, _b.p + _d * _h, CAM[_n], 313 if _n == 5 else None): _h += 1.0
        assert _h < 200, "부시가 책 카메라에서 안 드러난다"
        _b.extra["hover"] = _h

# 5번 큰기어 띄움(G1c): 책 카메라(원근, 거리 313)에서 받는 구멍(2칸 4줄, 지름 = 반 피치 둘레)이 기어 원판에 가려지지 않는 최소 거리
def _hole_seen(gear, at, hole, cam, D, r=5.0):
    th, ph = cam; eye = np.array((0, PY, 0)) + D * np.array([np.sin(ph) * np.sin(th), np.cos(ph), np.sin(ph) * np.cos(th)])
    lo, hi = mv._box(gear, at); R = (hi[1] - lo[1]) / 2
    for a in np.linspace(0, 2 * np.pi, 24, endpoint=False):
        q = hole + r * np.array((0, np.cos(a), np.sin(a))); u = eye - q
        for x in np.linspace(lo[0], hi[0], 10):
            v = q + u * (x - q[0]) / u[0]
            if np.hypot(v[1] - at[1], v[2] - at[2]) < R: return False
    return True
_d = np.array(G5.extra["dir"], float); _h = 1.0
_hole = np.array((-2.5, G5.p[1], G5.p[2]))   # 판 바깥 면의 받는 구멍(기어 축 줄)
while _h < 200 and not _hole_seen(G5, G5.p + _d * _h, _hole, CAM[5], 313): _h += 1.0
assert _h < 200, "받는 구멍이 큰기어에 가려진다"
G5.extra["hover"] = _h

# 7번 둘째 판·8번 부시 띄움: 긴 축 바깥 끝을 최소 간격만큼 벗어나는 거리(축에서 계산). 7번은 3단블록 바깥 돌기 끝 4곳과 가까운 긴 축이 책 카메라에서 판에 가리지 않을 때까지 더 띄운다
import hovercheck
_tip = float(min(mv._box(x)[0][0] for x in (X4, X5)))
def _clear(q): return float(mv._box(q)[1][0]) - _tip + hovercheck.MIN_GAP
def _covered(pt, box, cam, D=352):   # D = 7번 책 카메라 거리(원근, mkfit3d 풀이값)
    th, ph = cam; u = np.array((0, PY, 0)) + D * np.array([np.sin(ph) * np.sin(th), np.cos(ph), np.sin(ph) * np.cos(th)]) - pt; u = u / np.linalg.norm(u)
    t = np.sort(np.stack([(box[0] - 5 - pt) / u, (box[1] + 5 - pt) / u]), axis=0)   # 5 = 구멍 반 칸(점 둘레까지 보이게, 5번 큰기어와 같게)
    return t[0].max() < t[1].min() and t[1].min() > 0
_h = _clear(P2); _d = np.array(P2.extra["dir"], float)
_see = [k.peg(c)["pos"] + k.peg(c)["dir"] * 2.5 for k in (K1, K2) for c in ("p7", "p8")]
_see += [np.array((x, X5.p[1], X5.p[2]), float) for x in (mv._box(X5)[0][0], mv._box(G5)[0][0])]   # 가까운 쪽 긴 축: 바깥 끝과 큰기어에서 나오는 자리도 보여야 한다(교재 7)
while _h < 200 and any(_covered(q, mv._box(P2, P2.p + _d * _h), CAM[7]) for q in _see): _h += 1.0
assert _h < 200, "3단블록 돌기가 둘째 판에 가려진다"
P2.extra["hover"] = round(_h, 1)
for _b in (U1, U2): _b.extra["hover"] = round(_clear(_b), 1)

# 9번 35프레임 띄움(G1c): 책 카메라에서 모터 옆 돌기 2개가 판에 가리지 않는 최소 거리
_d = np.array(F9.extra["dir"], float); _h = 1.0
_see = [M1.peg(c)["pos"] + M1.peg(c)["dir"] * M1.peg(c)["len"] / 2 for c in ("p3", "p4")]
while _h < 200 and any(_covered(q, mv._box(F9, F9.p + _d * _h), CAM[9]) for q in _see): _h += 1.0
assert _h < 200, "모터 돌기가 35프레임에 가려진다"
F9.extra["hover"] = _h
print("9번 35프레임 hover", _h)

# 10번 모터·블록 띄움(G1c): 책 카메라에서 새 부품(상자 모서리 8곳)이 둘째 옆판에 가리지 않는 최소 거리 — D=300 = 책 화각 25°·구멍 간격 60px 에서 역산한 거리
for _b in [M10] + B10:
    _d = np.array(_b.extra["dir"], float); _h = 1.0
    def _cn(h, b=_b, d=_d):
        lo, hi = mv._box(b, b.p + d * h); return [np.where([i & 1, i & 2, i & 4], hi, lo) for i in range(8)]
    while _h < 200 and any(_covered(q, mv._box(P10), CAM[10], 300) for q in _cn(_h)): _h += 1.0
    assert _h < 200, "새 부품이 둘째 옆판에 가려진다"
    _b.extra["hover"] = _h
print("10번 hover", [b.extra["hover"] for b in [M10] + B10])

# 11번 작은기어 띄움(G1c): 책 카메라(원근, D=323 = 화각 25°·구멍 간격 55px 에서 역산)에서 받는 구멍(11칸 4줄)이 기어에 가려지지 않는 최소 거리
_d = np.array(G11.extra["dir"], float); _h = 1.0
while _h < 200 and not _hole_seen(G11, G11.p + _d * _h, np.array((2.5, G11.p[1], G11.p[2])), CAM[11], 323): _h += 1.0
assert _h < 200, "받는 구멍이 작은기어에 가려진다"
G11.extra["hover"] = _h
print("11번 작은기어 hover", _h)

# 12번 띄움(G1c): 부시는 3번과 같은 _shown(몸 = 10번 둘째 옆판), 기어는 11번과 같은 _hole_seen — D=252 = 12번 책 화각 40°·구멍 간격 43px 에서 역산
for _b in s12.parts:
    if _b.n != "부시": continue
    _d = np.array(_b.extra["dir"], float); _h = 1.0
    while _h < 200 and not _shown(_b, _b.p + _d * _h, CAM[12], 252, SKEL[9]): _h += 1.0
    assert _h < 200, "부시가 12번 책 카메라에서 안 드러난다"
    _b.extra["hover"] = _h
for _g in (G12, S12):
    _d = np.array(_g.extra["dir"], float); _h = 1.0
    _lo, _hi = mv._box(G11)   # 책 12: 먼저 끼운 11번 작은기어도 새 기어에 가리지 않고 온전히 보인다
    while _h < 200 and not (_hole_seen(_g, _g.p + _d * _h, np.array((2.5, _g.p[1], _g.p[2])), CAM[12], 252) and _hole_seen(_g, _g.p + _d * _h, np.array((_hi[0], G11.p[1], G11.p[2])), CAM[12], 252, (_hi[1] - _lo[1]) / 2)): _h += 1.0
    assert _h < 200, "받는 구멍이 기어에 가려진다"
    _g.extra["hover"] = _h
print("12번 hover", [b.extra.get("hover") for b in s12.parts])

# 13·14 띄움(G1c): 부시는 12번과 같은 _shown(몸 = 10번 둘째 옆판). 큰기어는 책 카메라(원근, D = mkfit3d 풀이값)에서 새 기어 원판이 판의 어느 구멍도 가리지 않는 최소 거리(책처럼 판에서 완전히 떨어져 보인다)
for _s, _n, _g, _D in ((s13, 13, G13, 357), (s14, 14, G14, 393)):
    for _b in _s.parts:
        if _b.n != "부시": continue
        _d = np.array(_b.extra["dir"], float); _h = 1.0
        def _gapped(h):   # 책처럼 부시가 판에서 떨어져 보인다: 부시 상자 모서리 8곳이 판·모터·블록(5mm 넓힌 상자)에 가리지 않는다
            lo, hi = mv._box(_b, _b.p + _d * h); return _shown(_b, _b.p + _d * h, CAM[_n], _D, SKEL[9]) and not any(_covered(np.where([i & 1, i & 2, i & 4], hi, lo), mv._box(_x), CAM[_n], _D) for i in range(8) for _x in SKEL[9].parts)
        while _h < 200 and not _gapped(_h): _h += 1.0
        assert _h < 200, "부시가 책 카메라에서 안 드러난다"
        _b.extra["hover"] = _h
    _d = np.array(_g.extra["dir"], float); _h = 1.0
    _plate = [np.array((2.5, PY + 10.0 * (3 - _r), 10.0 * (8 - _c))) for _c in range(1, 16) for _r in range(1, 6)] + [np.array((2.5, PY - 25.0, 5.0 * _k)) for _k in range(-15, 16)]   # 판 바깥 면 구멍 75곳 + 아래 테두리
    while _h < 200 and not all(_hole_seen(_g, _g.p + _d * _h, _q, CAM[_n], _D) for _q in _plate): _h += 1.0
    assert _h < 200, "큰기어가 판을 가린다"
    _g.extra["hover"] = _h
    print(_n, "번 hover", [b.extra.get("hover") for b in _s.parts])

# 16번 바깥 판 띄움(G1c): 7번의 X 거울 — 긴 축 바깥 끝(+X)을 벗어나고, 책 카메라에서 블록 바깥 돌기 4곳과 가까운 긴 축(14칸)이 판에 가리지 않을 때까지
_tip2 = float(max(mv._box(x)[1][0] for x in (X13, X14)))
_h = _tip2 - float(mv._box(P16)[0][0]) + hovercheck.MIN_GAP; _d = np.array(P16.extra["dir"], float)
_see = [k.peg(c)["pos"] + k.peg(c)["dir"] * 2.5 for k in (K15a, K15b) for c in ("p3", "p5")]
_see += [np.array((x, X14.p[1], X14.p[2]), float) for x in (mv._box(X14)[1][0], mv._box(G14)[1][0])]
while _h < 200 and any(_covered(q, mv._box(P16, P16.p + _d * _h), CAM[16], D16) for q in _see): _h += 1.0
assert _h < 200, "3단블록 돌기가 바깥 판에 가려진다"
P16.extra["hover"] = round(_h, 1)
print("16번 hover", _h)

# 17번 부시 띄움(G1c): 8번의 X 거울 — 긴 축 바깥 끝(+X)을 최소 간격만큼 벗어나는 거리
for _b in (U3, U4): _b.extra["hover"] = round(_tip2 - float(mv._box(_b)[0][0]) + hovercheck.MIN_GAP, 1)
print("17번 hover", U3.extra["hover"], U4.extra["hover"])

# ── 18 ── 교재 31쪽: 둘째 옆판 묶음(10~17번, 창고 2)을 35프레임(9번)에 — 둘째 DC모터의 뒤(-Z) 옆 돌기 p5(위)·p6(아래)가 35프레임 반대쪽 끝 열 위·아래(h15·h13). 첫째 묶음(1~9)은 그대로.
# 위 띄움 계산이 옮기기 전 자리를 읽으므로 이 블록은 그 뒤에 둔다.
s18 = SKEL[17]; s18.kw["madeNoPart"] = True   # 새 부품 없이 합치기 — noPart 는 둔다(05_조립 197줄)
s18.note = "[교재 18] 둘째 옆판 묶음을 35프레임 반대쪽 끝에 가져와 DC모터 옆 돌기 2개를 끝 열 위·아래 구멍에 끼운다."
_g2 = Group("둘째 옆판 묶음", [q for st in SKEL[9:17] for q in st.parts])
_first = [q for st in SKEL[:9] for q in st.parts]
_sh = merge_shift(M10, "p5", F9, "h15")
# 띄움(G1c): 빼는 방향(+Z, 돌기 축)으로 책 카메라(D=367)에서 옮기는 모터의 옆 돌기가 첫째 묶음에, 35프레임 받는 구멍이 옮기는 묶음에 가리지 않는 최소 거리
_pg = [M10.peg(c)["pos"] + _sh + M10.peg(c)["dir"] * M10.peg(c)["len"] / 2 for c in ("p5", "p6")]
_hl = [F9.hole(c)["pos"] - F9.hole(c)["dir"] * 2.5 for c in ("h15", "h13")]
_h = M10.peg("p5")["len"] + hovercheck.MIN_GAP
while _h < 200 and (any(_covered(q + np.array((0, 0, _h)), mv._box(x), CAM[18], 367) for q in _pg for x in _first)
                    or any(_covered(q, mv._box(x, x.p + _sh + np.array((0, 0, _h))), CAM[18], 367) for q in _hl for x in _g2.parts)): _h += 1.0
assert _h < 200, "18번 결합 자리가 가려진다"
_mk = [[round(float(v), 3) for v in F9.hole(h)["pos"] - M10.peg(c)["dir"] * F9.hole(h)["len"] / 2] for c, h in (("p5", "h15"), ("p6", "h13"))]   # 안내점 = 돌기가 들어가는 구멍 입구(join_marks 는 len 없는 구멍에서 멈춘다)
s18.move_made(_g2, np.eye(3), shift=_sh, dir=[0, 0, 1], hover=round(_h, 1), marks={id(M10): _mk})
print("18번 hover", _h, "shift", _sh)

# ── 19 ── 교재 31쪽: 2단블록 2개를 35프레임 앞(-Z) 쪽, 좌우 안쪽 옆판(P1·P10) 끝 열 1·2줄에 — 옆 돌기 p4(위)·p3(아래)가 바깥(판)을 향해. 책 19 링 = P1 칸1·1,2줄(853,335·850,375), P10 칸15 바깥 면(595,472·597,517), 19 카메라 투영 오차 3px 안
# (_h 는 위 띄움 계산이 덮었으므로 구멍 id 를 그대로 적는다: 1줄 h1~h15, 2줄 h16~h30. P1 은 칸1 = -Z, P10 은 칸15 = -Z)
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 2단블록 2개를 좌우 안쪽 옆판의 뒤쪽 끝 열(위 1·2줄)에 끼운다. 옆 돌기 2개가 바깥을 향해 판 구멍에 들어간다."
B19a = s19.attach("2단블록", R_B2, {"p4": (P1, "h1"), "p3": (P1, "h16")})
B19b = s19.attach("2단블록", R_B22, {"p4": (P10, "h15"), "p3": (P10, "h30")}, hostPose=True)
for _b in (B19a, B19b): _b.extra["hover"] = round(_b.peg("p3")["len"] + hovercheck.MIN_GAP, 1)   # 돌기가 판에서 빠지는 거리(18번과 같은 식) — 두 블록이 마주 떠서 겹치지 않는다(책 19 도 판에서 약 15mm)

# ── 20 ── 교재 31쪽: 리벳 4개를 19번 두 블록의 뒤(-Z) 앞면 구멍에, 그 위에 27프레임(7칸×2줄)을 1열·7열로 (책 링: 블록 리벳 4·판 1칸·7칸 2줄). 구멍 축 6피치 = 블록이 옆판에 붙은 자리(19번 검산)
R_27 = np.column_stack([(1, 0, 0), (0, 0, -1), (0, 1, 0)])     # 27프레임: 긴 변 X, 면 ±Z
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] 블록 앞 구멍에 리벳 4개를 꽂고 27프레임을 1칸·7칸 구멍에 맞춰 얹는다."
rv20 = mv.rivets(s20, B19a, ["h1", "h2"], R=R_27) + mv.rivets(s20, B19b, ["h1", "h2"], R=R_27)
F20 = mv.plate_on_rivets(s20, "27프레임", R_27, rv20, ["h1", "h2", "h13", "h14"])

# ── 21 ── 교재 32쪽: 20번 조립을 돌리고 713프레임(긴 13칸=Z)을 옆판 블록 4개의 윗돌기에 얹는다. 뒤(-Z) 반대쪽 +Z 끝이 4칸(링 구멍 포함) 튀어나온다 — 책 격자 링 (4,1)(11,1)(4,7)(11,7), 링 줄 간격 7피치 = 블록 z 0·70
R_LONGZ = np.column_stack([(0, 0, 1), (0, 1, 0), (-1, 0, 0)])   # 긴 변(로컬 x) = +Z, 면 ±Y
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 21] 조립을 돌리고 713프레임(긴 변 앞뒤)을 옆판 블록 윗돌기 4개에 얹는다. 앞쪽 끝이 4칸 튀어나온다."
s21.kw["bookMark"] = {"type": "rotate", "label": "20 돌리기"}
F21 = mv.plate_on(s21, "713프레임", R_LONGZ, [(B2, "p1", "h88"), (B1, "p1", "h81"), (B10[0], "p1", "h10"), (B10[1], "p1", "h3")], hostPose=True)
A.steps[20].cam = (1.07, 0.8, False, None, None, None); A.steps[20].camSrc = "fit"

# ── 22 ── 교재 32쪽: 3단블록(6·15번) 바깥쪽 윗구멍(z ±60)에 리벳 4개, 그 위에 115프레임 2장(긴 변 Z)을 2칸·14칸에 (책 링: 판 양 끝에서 둘째 구멍)
s22 = SKEL[21]; s22.kw.pop("noPart", None)
s22.note = "[교재 22] 3단블록 윗구멍에 리벳 4개를 꽂고 115프레임 2장을 2칸·14칸 구멍에 맞춰 얹는다."
rv22L = mv.rivets(s22, K1, ["h3"]) + mv.rivets(s22, K2, ["h1"])
rv22R = mv.rivets(s22, K15b, ["h3"]) + mv.rivets(s22, K15a, ["h1"])
F22a = mv.plate_on_rivets(s22, "115프레임", R_LONGZ, rv22L, ["h2", "h14"])
F22b = mv.plate_on_rivets(s22, "115프레임", R_LONGZ, rv22R, ["h2", "h14"])
A.steps[21].cam = (0.76, 0.58, False, None, None, None); A.steps[21].camSrc = "fit"

# ── 23 ── 교재 32쪽: 2단블록 2개(긴 축 X)의 아래 돌기 2개씩을 713 판 모터 쪽 끝(-Z, 1칸)의 1·2줄과 6·7줄에 (격자 P: 링 4개 = 1칸 1·2·6·7줄)
R_B2X = np.column_stack([(1, 0, 0), (0, 0, 1), (0, -1, 0)])     # 2단블록: 긴 축 X, p3·p4 = 아래
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 조립을 돌리고 2단블록 2개를 713프레임의 모터 쪽 끝 첫 칸(1·2줄, 6·7줄)에 꽂는다."
s23.kw["bookMark"] = {"type": "rotate", "label": "22 돌리기"}
B23a = s23.attach("2단블록", R_B2X, {"p4": (F21, "h1"), "p3": (F21, "h14")})
B23b = s23.attach("2단블록", R_B2X, {"p4": (F21, "h66"), "p3": (F21, "h79")})
A.steps[22].cam = (-2.30, 0.70, False, None, None, None); A.steps[22].camSrc = "fit"

# ── 24 ── 교재 32쪽: 새 묶음(창고 3) — 27프레임 2장(긴 변 X)을 맞닿게 나란히 놓고 3단블록 2개(긴 축 Z)를 1칸·7칸에. 책 링: 블록마다 앞(-Z) 판 1개 + 뒤(+Z) 판 2개
R_27F = np.column_stack([(1, 0, 0), (0, 1, 0), (0, 0, 1)])      # 27프레임: 긴 변 X, 면 ±Y
R_B3Z = np.column_stack([(0, 0, 1), (-1, 0, 0), (0, -1, 0)])    # 3단블록: 긴 축 Z, p3~p5 = 아래
s24 = SKEL[23]; s24.kw.pop("noPart", None)
s24.note = "[교재 24] 27프레임 2장을 나란히 놓고 3단블록 2개를 양 끝 칸에 얹어 두 판을 잇는다."
F24a = s24.place("27프레임", R_27F, (0, 2.5, -10))
F24b = s24.place_next("27프레임", R_27F, "h1", F24a, "h2", (0, 0, 10))   # 한 칸 옆 = 두 판 틈 0
F24b.extra.update({"dir": [0, 1, 0], "hover": 20.0})   # 같은 판 2장: 옆으로 벌리지 않고 결합 거리(높이)를 다르게 — 먼 판을 20mm 띄움(규칙 ⑦, 사용자 2026-12-27)
B24a = s24.attach("3단블록", R_B3Z, {"p5": (F24a, "h14"), "p4": (F24b, "h13"), "p3": (F24b, "h14")})
B24b = s24.attach("3단블록", R_B3Z, {"p5": (F24a, "h2"), "p4": (F24b, "h1"), "p3": (F24b, "h2")})
A.steps[23].cam = (-2.38, 0.70, False, None, None, None); A.steps[23].camSrc = "fit"

# ── 25 ── 교재 32쪽: 24번 묶음(창고 3)을 회전 없이 창고 1 로 가져와 19번 2단블록 윗돌기(p1)에 27프레임 첫 줄(-Z 끝) h1·h13 을 얹는다(책 링 2 = 블록 윗돌기 2곳). 새 부품 없음.
# 카메라 = axes_fit(25_P: 713 판 먼 쪽 8칸×7줄, 오차 0.3px)
A.steps[24].cam = (-2.53, 0.74, False, None, None, None); A.steps[24].camSrc = "fit"
s25 = SKEL[24]; s25.kw["madeNoPart"] = True
s25.note = "[교재 25] 24번 묶음을 가져와 뒤쪽 2단블록 윗돌기 2개에 27프레임 첫 줄 구멍을 끼워 얹는다."
_g25 = Group("24번 묶음", [F24a, F24b, B24a, B24b])
_pg25 = [(B19a, "h1"), (B19b, "h13")]
_sh25 = B19a.peg("p1")["pos"] - F24a.hole("h1")["pos"]     # 돌기 중심 = 판 두께 중심
assert np.allclose(B19b.peg("p1")["pos"], F24a.hole("h13")["pos"] + _sh25), "25번: h1·h13 두 쌍의 간격이 블록 돌기와 다르다"
_tips25 = [b.peg("p1")["pos"] + b.peg("p1")["dir"] * b.peg("p1")["len"] / 2 for b, _ in _pg25]
# 띄움(G1c): 책 카메라에서 받는 돌기 끝 2곳이 뜬 묶음에 가리지 않는 최소 거리 (D=367 = 18번 책 카메라 거리)
_h25 = B19a.peg("p1")["len"] + hovercheck.MIN_GAP
while _h25 < 200 and any(_covered(q, mv._box(x, x.p + _sh25 + np.array((0, _h25, 0))), (-2.53, 0.74), 367) for q in _tips25 for x in _g25.parts): _h25 += 1.0
assert _h25 < 200, "25번 블록 돌기가 가려진다"
s25.move_made(_g25, np.eye(3), shift=_sh25, dir=[0, 1, 0], hover=round(_h25, 1), marks={id(F24a): [[round(float(v), 3) for v in q] for q in _tips25]}, recv=(F24a,))
print("25번 hover", _h25, "shift", _sh25)

# ── 26 ── 교재 32쪽: 24번 3단블록 바깥 옆 구멍(-Z 끝 h1)에 리벳 2개, 15프레임 2장(긴 축 Z)을 리벳과 23번 2단블록 바깥 옆돌기에 끼운다(구멍 h1·h5 = 40mm). 책 링: 판마다 양 끝 2곳
s26 = SKEL[25]; s26.kw.pop("noPart", None)
s26.note = "[교재 26] 뒤쪽 3단블록 바깥 구멍에 리벳을 꽂고, 15프레임 2장을 리벳과 2단블록 옆 돌기에 끼운다."
rv26, F26 = [], []
for _b3, _b2, _peg, _sx in ((B24a, B23a, "p1", 1), (B24b, B23b, "p2", -1)):   # +X 쪽, -X 쪽
    _Rr = np.column_stack([(0, _sx, 0), (_sx, 0, 0), (0, 0, -1)])     # 리벳: 로컬 y(+y 돌기) = 바깥(±X)
    _rv = mv.rivets(s26, _b3, ["h1"], R=_Rr, hostPose=True)[0]
    _Rf = np.column_stack([(0, 0, 1), (1, 0, 0), (0, 1, 0)])          # 15프레임: 긴 축 Z, 면 ±X
    rv26.append(_rv)
    F26.append(mv.plate_on(s26, "15프레임", _Rf, [(_rv, "돌기면 +y 1", "h1"), (_b2, _peg, "h5")], joinOrder=2, hover=mv.plate_hover()))
# 카메라 = mkfit3d(26_P: 22번 리벳·-X 부시·축 끝, 평균 2.4px)
A.steps[25].cam = (-2.55, 0.94, False, None, None, None); A.steps[25].camSrc = "fit"

# ── 27 ── 교재 33쪽: 검정 27프레임(앞 2줄)·회색 37프레임(뒤 3줄, 긴 변 X)을 맞닿게 3단블록 윗돌기(z -60·-50·-40)와 2단블록 윗돌기(z -20)에 얹는다. 책 링 8 = 1·7칸의 27 2줄 + 37 1·3줄
s27 = SKEL[26]; s27.kw.pop("noPart", None)
s27.note = "[교재 27] 검정 27프레임과 회색 37프레임을 맞닿게 블록 윗돌기에 얹는다. 케이블 모양 주의."
F27a = s27.recv("27프레임", R_27F, {"h1": (B24b, "p8"), "h2": (B24b, "p6"), "h13": (B24a, "p8"), "h14": (B24a, "p6")}, hostPose=True)
F27b = s27.recv("37프레임", R_27F, {"h1": (B24b, "p7"), "h3": (B23b, "p6"), "h19": (B24a, "p7"), "h21": (B23a, "p5")}, hostPose=True)
# 띄움(G1c, 25번과 같은 식): 책 카메라에서 받는 돌기 끝 8곳이 뜬 두 판에 가리지 않는 최소 거리, 두 판은 같이 뜬다
_tips27 = [b.peg(k)["pos"] + b.peg(k)["dir"] * b.peg(k)["len"] / 2 for b, ks in ((B24a, ("p8", "p6", "p7")), (B24b, ("p8", "p6", "p7")), (B23a, ("p5",)), (B23b, ("p6",))) for k in ks]
_h27 = B24a.peg("p8")["len"] + hovercheck.MIN_GAP
while _h27 < 200 and any(_covered(q, mv._box(x, x.p + np.array((0, _h27, 0))), (-2.40, 0.71), 391) for q in _tips27 for x in (F27a, F27b)): _h27 += 1.0
assert _h27 < 200, "27번 블록 돌기가 가려진다"
F27a.extra["hover"] = F27b.extra["hover"] = round(_h27, 1)
print("27번 hover", _h27)
# 카메라 = mkfit3d(27_P: 블록 윗돌기 링 8, 평균 1.9px)
A.steps[26].cam = (-2.40, 0.71, False, None, None, None); A.steps[26].camSrc = "fit"

# ── 28 ── 교재 33쪽: 새 묶음(창고 4) — 회색 37프레임(바닥) 위 1·7칸에 3단블록 2개(긴 축 Z, p3~p5 아래), 그 위에 검정 39프레임 2·8칸. 책 링: 판마다 1·3줄 4곳씩
s28 = SKEL[27]; s28.kw.pop("noPart", None)
s28.note = "[교재 28] 37프레임 위에 3단블록 2개를 양 끝 칸에 세우고 39프레임을 블록 윗돌기에 얹는다."
F28a = s28.place("37프레임", R_27F, (0, 2.5, 0))
B28a = s28.attach("3단블록", R_B3Z, {"p5": (F28a, "h1"), "p4": (F28a, "h2"), "p3": (F28a, "h3")})     # 1칸
B28b = s28.attach("3단블록", R_B3Z, {"p5": (F28a, "h19"), "p4": (F28a, "h20"), "p3": (F28a, "h21")})  # 7칸
F28b = s28.recv("39프레임", R_27F, {"h4": (B28a, "p8"), "h5": (B28a, "p6"), "h6": (B28a, "p7"), "h22": (B28b, "p8"), "h23": (B28b, "p6"), "h24": (B28b, "p7")}, joinOrder=2)
for _b in (B28a, B28b): _b.extra["skipMates"] = ["37프레임.h2", "37프레임.h20"]   # 책은 1·3줄에만 화살표
F28b.extra["skipMates"] = ["3단블록.p6"]
# 카메라 = axes_fit(28_U: 39프레임 27점, 1.8px)
A.steps[27].cam = (0.70, 0.98, False, None, None, None); A.steps[27].camSrc = "fit"

# ── 29 ── 교재 33쪽: 39프레임 3칸·7칸의 가운데(z 0)·먼(z -10) 줄에 리벳 4개, 빨간 15프레임 2장(긴 변 X)을 h1·h5 로 얹는다. 29번 책에서 가까운 줄(+Z)은 비어 있다
s29 = SKEL[28]; s29.kw.pop("noPart", None)
s29.note = "[교재 29] 39프레임 3칸·7칸에 리벳 4개를 꽂고 15프레임 2장을 얹는다."
rv29 = [mv.rivets(s29, F28b, ["h7", "h19"]), mv.rivets(s29, F28b, ["h8", "h20"])]
F29 = [mv.plate_on_rivets(s29, "15프레임", R_27F, _rv, ["h1", "h5"]) for _rv in rv29]
_far29 = min(F29, key=lambda q: float(q.p[2])); _far29.extra["hover"] = float(_far29.extra.get("hover") or hovercheck.HOVER) + 25.0   # 같은 판 2장은 결합 전에 떨어뜨림(책 29번: 먼 판이 더 높음, 규칙 ⑦)
print("29번 판 hover", [(float(q.p[2]), q.extra.get("hover"), q.extra.get("dir")) for q in F29])
# 카메라 = mkfit3d(29_U: 39프레임 구멍 9 + 블록 끝돌기 1, 평균 1.4px)
A.steps[28].cam = (0.50, 0.66, False, None, None, None); A.steps[28].camSrc = "fit"

# ── 30 ── 교재 33쪽: 28~29번 묶음을 X축 +90° 돌려(39프레임 면 = 앞 +Z, 28의 -Z 끝돌기 p2 = 위) 713 앞 끝(z 100) 모서리 구멍 2곳(x 7.5·67.5)에 아래에서 끼운다.
# 방향 근거: 31번 책 카메라(PnP 1.2px)에서 빨간 리벳 4곳이 판의 위·가운데 줄에 겹친다(가운데·아래 줄 가설은 34px 어긋남). 새 부품 없음.
s30 = SKEL[29]; s30.kw["madeNoPart"] = True
s30.note = "[교재 30] 조립을 돌리고 앞 판 묶음의 블록 끝 돌기 2개를 713프레임 앞 모서리 구멍에 아래에서 끼운다."
s30.kw["bookMark"] = {"type": "rotate", "label": "27 돌리기"}
_g30 = Group("앞 판 묶음", [F28a, B28a, B28b, F28b] + rv29[0] + rv29[1] + F29)
_R30 = np.column_stack([(1, 0, 0), (0, 0, 1), (0, -1, 0)])
_up = np.array((0, 1, 0))
_sh30, _mk30, _tips30 = None, {}, []
for _b, _hid in ((B28a, "h91"), (B28b, "h13")):
    _g, _hh = _b.peg("p2"), F21.hole(_hid)
    _surf = _hh["pos"] - _up * (_hh["len"] / 2)                     # 713 아랫면 구멍 입구
    _s = _surf + _up * _g["len"] / 2 - _R30 @ _g["pos"]             # 돌기 밑동이 입구 면에 닿게(merge_shift 와 같은 규칙, 회전 뒤)
    assert _sh30 is None or np.allclose(_s, _sh30), "30번: 두 돌기의 이동량이 다르다"
    _sh30 = _s; _mk30[id(_b)] = [[round(float(v), 3) for v in _surf]]; _tips30.append(_surf + _up * _g["len"])
# 띄움(G1c, 25번과 같은 식): 아래로 띄운 상태의 돌기 끝 2곳이 713 판에 가리지 않는 최소 거리
_h30 = B28a.peg("p2")["len"] + hovercheck.MIN_GAP
while _h30 < 200 and any(_covered(q - _up * _h30, mv._box(F21), (0.61, 0.94), 310) for q in _tips30): _h30 += 1.0
assert _h30 < 200, "30번 블록 돌기가 가려진다"
s30.move_made(_g30, _R30, pivot=np.zeros(3), shift=_sh30, dir=[0, -1, 0], hover=round(_h30, 1), marks=_mk30)
print("30번 hover", _h30, "shift", _sh30)
# 카메라 = mkfit3d(30_P: 713 모서리 구멍 2 + 115프레임 리벳 3, 평균 1.3px)
A.steps[29].cam = (0.61, 0.94, False, None, None, None); A.steps[29].camSrc = "fit"

# ── 31 ── 교재 33쪽: 30번에 세운 39프레임 앞면(+Z) 1·9칸의 위·아래 줄에 LED센서 돌기(p1·p3, 가운데 p2 는 가운데 줄)를 앞에서 끼운다. 책 링 4.
s31 = SKEL[30]; s31.kw.pop("noPart", None)
s31.note = "[교재 31] LED센서 2개를 앞 39프레임 양 끝 칸에 앞에서 끼운다. 렌즈가 위, 선 나오는 끝이 아래."
R_LED = np.column_stack([(1, 0, 0), (0, 0, 1), (0, -1, 0)])     # 돌기(-y) = 뒤(-Z), 선 끝(+z) = 아래
for _h in (("h1", "h2", "h3"), ("h25", "h26", "h27")):
    s31.attach("LED센서", R_LED, {"p1": (F28b, _h[0]), "p2": (F28b, _h[1]), "p3": (F28b, _h[2])}, hostPose=True).extra["skipMates"] = ["39프레임." + _h[1]]
# 카메라 = mkfit3d(31_P: LED 구멍 4 + 리벳 7, 평균 2.2px)
A.steps[30].cam = (0.65, 0.91, False, None, None, None); A.steps[30].camSrc = "fit"

# ── 32 ── 교재 33쪽: 3단블록 2개(긴 축 Z, p3~p5 아래)를 713 앞 끝 2칸·6칸(x 17.5·57.5)의 z 80·90·100 구멍에. 책 링 4 = 블록마다 양 끝 돌기 p5·p3.
s32 = SKEL[31]; s32.kw.pop("noPart", None)
s32.note = "[교재 32] 3단블록 2개를 713프레임 앞 끝에 앞뒤 방향으로 꽂는다."
B32 = []
for _h in (("h76", "h77", "h78"), ("h24", "h25", "h26")):
    B32.append(s32.attach("3단블록", R_B3Z, {"p5": (F21, _h[0]), "p4": (F21, _h[1]), "p3": (F21, _h[2])}))
    B32[-1].extra["skipMates"] = ["713프레임." + _h[1]]
# 카메라 = mkfit3d(32_P: 713 앞 끝 돌기·29번·115 리벳 11점, 평균 1.6px)
A.steps[31].cam = (0.58, 0.89, False, None, None, None); A.steps[31].camSrc = "fit"

# ── 33 ── 교재 34쪽: 빨간 15프레임(긴 변 X)을 32번 3단블록 2개의 앞(+Z) 끝 돌기 p1 에 앞에서 끼운다(h1·h5 = 40mm). 책 링 2 = 판 양 끝 구멍.
s33 = SKEL[32]; s33.kw.pop("noPart", None)
s33.note = "[교재 33] 빨간 15프레임을 3단블록 2개의 앞 끝 돌기에 끼운다."
_ba, _bb = sorted(B32, key=lambda b: float(b.p[0]))
R_F15X = np.column_stack([(1, 0, 0), (0, 0, 1), (0, -1, 0)])     # 15프레임: 긴 축 X, 면 ±Z
F33 = mv.plate_on(s33, "15프레임", R_F15X, [(_ba, "p1", "h1"), (_bb, "p1", "h5")])
# 카메라 = mkfit3d(33_P: 블록 p1 2 + 115프레임 리벳 3 + 앞 15프레임 리벳 4, 평균 1.55px)
A.steps[32].cam = (0.54, 0.98, False, None, None, None); A.steps[32].camSrc = "fit"
# 띄움(G1c): 30번의 앞 15프레임 리벳 4곳이 새 판에 가리지 않는 최소 거리(책 33번에서 다 보인다)
_see33 = [r.p + np.array((0, 0, 5.0)) for _rv in rv29 for r in _rv]
_h = float(mv._box(F33)[1][2] - mv._box(F33)[0][2]) + 20.0
while _h < 200 and any(_covered(q, mv._box(F33, F33.p + np.array((0, 0, _h))), (0.54, 0.98), 500) for q in _see33): _h += 1.0
assert _h < 200, "30번 리벳이 15프레임에 가려진다"
F33.extra["hover"] = round(_h, 1); print("33번 hover", _h)

# ── 34 ── 교재 34쪽: 회색 35프레임(5칸=긴 축 X, 3줄=Z)을 32번 3단블록 2개의 윗돌기(끝 p8 z80·p7 z100)에 위에서 얹는다. 책 초록 선 4 = 네 모서리.
s34 = SKEL[33]; s34.kw.pop("noPart", None)
s34.note = "[교재 34] 회색 35프레임을 3단블록 2개의 윗돌기 앞·뒤 끝에 얹는다."
F34 = mv.plate_on(s34, "35프레임", R_27F, [(_ba, "p8", "h1"), (_ba, "p7", "h3"), (_bb, "p8", "h13"), (_bb, "p7", "h15")])
F34.extra["skipMates"] = ["3단블록.p6"]   # 가운데 돌기는 책에 화살표 없음
# 카메라 = mkfit3d(34_P: 블록 윗돌기 링 4 + 29번 리벳 4 + 115프레임 리벳 2, 평균 2.05px)
A.steps[33].cam = (0.78, 0.71, False, None, None, None); A.steps[33].camSrc = "fit"
# 띄움(G1c): 책 카메라에서 받는 돌기 4곳과 앞 끝의 33번 15프레임·31번 LED 가 뜬 판에 가리지 않는 최소 거리(카메라 거리 450 = 36장 근사)
_see34 = [b.peg(k)["pos"] + np.array((0, 2.5, 0)) for b in (_ba, _bb) for k in ("p7", "p8")] + [F33.p + np.array((x, 2.5, 2.5)) for x in (-25.0, 0.0, 25.0)]
_h = _ba.peg("p8")["len"] + hovercheck.MIN_GAP
while _h < 200 and any(_covered(q, mv._box(F34, F34.p + np.array((0, _h, 0))), (0.78, 0.71), 450) for q in _see34): _h += 1.0
assert _h < 200, "34번 돌기가 가려진다"
F34.extra["hover"] = round(_h, 1); print("34번 hover", _h)

# ── 35·36 ── 교재 34쪽: 옆판 바깥으로 나온 긴 축 2개 끝에 중간바퀴(허브 −y 쪽이 판 쪽, 살 무늬가 바깥)를 8·17번 부시에 닿게 끼우고 바깥에 부시. 책 초록 선 = 축 방향 직선, 링 2쌍.
# 35 = 첫째 옆판(−X): 35 책은 LED센서(앞 +Z)가 화면 오른쪽, 모터선이 왼쪽 뒤 → 보이는 옆면 = −X. 36 = 반대쪽(+X, LED 가 왼쪽).
def _wheels(n, axles, inner, side):
    s = SKEL[n - 1]; s.kw.pop("noPart", None)
    out = "-x" if side < 0 else "+x"
    R_W = orient("중간바퀴", {"홀면 -y": "+X" if side < 0 else "-X"})
    s.note = "[교재 %d] %s 옆판 바깥의 긴 축 2개에 중간바퀴를 끼우고 바퀴 바깥에 부시를 끼운다." % (n, "첫째" if side < 0 else "둘째")
    for _x, _u in zip(axles, inner):
        _w = mv.on_shaft(s, "중간바퀴", _x, out, R=R_W, against=_u, joinOrder=1)
        mv.on_shaft(s, "부시", _x, out, against=(_w, "h1", "recess"), joinOrder=2)   # 바퀴 가운데 허브 오목 바닥에 닿게(asmlib RECESS_FLOOR_Y)
    return s
_wheels(35, (X4, X5), (U1, U2), -1)
_wheels(36, (X13, X14), (U3, U4), 1)
# 카메라 = mkfit3d(35_P: 긴 축 끝 2·안쪽 부시 2·115 리벳 2, 평균 1.8px / 36_P: 같은 방식 + 115 리벳 1, 평균 1.7px)
A.steps[34].cam = (-0.83, 1.08, False, None, None, None); A.steps[34].camSrc = "fit"
A.steps[35].cam = (2.41, 1.05, False, None, None, None); A.steps[35].camSrc = "fit"

# ── 37 ── 교재 34쪽: 메인보드를 뒤 판(37·27프레임) 가운데 구멍 2곳에 위에서 얹는다. 책 링 2(PnP: z -30 = 회색 37프레임 h11, z -50 = 검정 27프레임 h8). OUTPUT 단자(로컬 -x·-z) = +X·+Z, 큰 전원 버튼 = 뒤.
s37 = SKEL[36]; s37.kw.pop("noPart", None)
s37.note = "[교재 37] 메인보드를 뒤쪽 판 위에 얹어 아래 돌기 2개를 구멍에 끼운다. 큰 전원 버튼이 뒤쪽."
R_MB37 = np.diag([-1.0, 1.0, -1.0])
MB37 = s37.attach("메인보드", R_MB37, {"p1": (F27b, "h11"), "p2": (F27a, "h8")}, hostPose=True)
# 카메라 = mkfit3d(37_P: 115 리벳 4 + 링 2 + 바퀴 부시 2, 평균 2.6px)
A.steps[36].cam = (2.27, 1.00, False, None, None, None); A.steps[36].camSrc = "fit"

# ── 38 ── 교재 34쪽: LED센서 3P 선 2개를 메인보드 OUTPUT 1(+X LED)·2(-X LED)에. 새 결합 없음.
s38 = SKEL[37]; s38.kw["madeNoPart"] = True
s38.note = "[교재 38] LED센서 케이블을 메인보드에 꽂는다. +X 쪽 LED = OUTPUT 1, -X 쪽 LED = OUTPUT 2."
# 카메라 = mkfit3d(38_P: 115 리벳·끝 구멍 6 + 바퀴 부시 1, 평균 1.45px)
A.steps[37].cam = (2.49, 0.56, False, None, None, None); A.steps[37].camSrc = "fit"

# ── 39 ── 교재 34쪽: DC모터 선 2개를 뒤로 고리를 그려 메인보드 옆 L-MOTOR(+X)·R-MOTOR(-X)에.
s39 = SKEL[38]; s39.kw["madeNoPart"] = True
s39.note = "[교재 39] DC모터 선을 뒤로 돌려 메인보드 옆에 꽂는다. +X 쪽 = L-MOTOR, -X 쪽 = R-MOTOR."
A.steps[38].cam = (3.11, 0.34, False, None, None, None); A.steps[38].camSrc = "fit"   # 책 39번: 뒤에서 위로 내려다봄(위 = +Z), mkfit3d 39_P

import moves as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)

# ── 37~39 케이블 ── 5_부품사전 "3P 케이블": 긴 중간 선은 그리지 않는다 — 부품 쪽 짧은 선 + 단자 잭, 짝은 같은 색 띠·단자 테두리
import cable3, cubo_finish as _cf
_pose = lambda q: (np.array(q.p, float), np.array(q.R, float))
_mL, _mR = sorted((M1, M10), key=lambda m: -float(m.p[0]))   # L = +X 모터
_leds = sorted((q for q in A.parts if q.n == "LED센서"), key=lambda q: -float(q.p[0]))   # +X = OUTPUT 1, -X = OUTPUT 2 (책 38)
_led = [w for q, port, col in zip(_leds, "12", (_cf.GREEN, 0xa855f7)) for w in _cf.sensor_cable(_pose(MB37), _pose(q), port, col, name="LED센서")]
_motor = _cf.board_cables(_pose(MB37), None, [(_pose(_mL), "L"), (_pose(_mR), "R")])
# 메인보드 쪽 플러그 전체를 L 빨강·R 파랑으로(사용자 지시 2026-12-28). board_cables 는 모터마다 선 3 + 띠 2, 앞 2개가 플러그다.
for _k, _col in ((0, 0xef4444), (1, 0x38a3ff)):
    for _b in _motor[5 * _k:5 * _k + 2]:
        assert _b["r"] in (2.3, 1.4) and _b["color"] == 0xffffff, "board_cables 순서가 바뀜"
        _b["color"] = _col
_mode = cable3.mode_mark(MB37.p, MB37.R, 3)   # 교재 36쪽 작동방법 = MODE 3
_up = np.array(MB37.extra.get("dir", (0, 1, 0)), float) * float(MB37.extra.get("hover") or 0)   # 37번은 메인보드가 결합 전에 떠 있다 — 모드 불도 같이
s37.kw["bands"] = cable3.mode_mark(MB37.p + _up, MB37.R, 3)
s38.kw["bands"] = _led + _mode
s39.kw["bands"] = _motor + _led + _mode
A.meta["finalBands"] = list(s39.kw["bands"])
print("37번 메인보드 hover", MB37.extra.get("hover"), MB37.extra.get("dir"))
if A.meta.get("lift", {}).get("39"): A.meta["lift"]["40"] = A.meta["lift"]["39"]   # 완성 화면(40)도 39번과 같이 올린다 — 35·36번 바퀴(반지름 38 > 축 높이 23)가 바닥 아래로 나간다
import stepchecks; stepchecks.apply(A, "fourwheel")

# 03 부품 정리(1차) — 책 그림에서 읽은 번호별 사용 부품(합계 100개 = LIST 103개 - 리모컨 1 - 리튬인산철 SET 2)
USED = {1: "515프레임 1, DC모터 1, 2단블록 2", 2: "작은기어 1, T축 1", 3: "큰기어 1, 작은기어 1, T축 2, 부시 2", 4: "큰기어 1, 축 1, 부시 1", 5: "큰기어 1, 축 1, 부시 1",
        6: "3단블록 2", 7: "515프레임 1", 8: "부시 2", 9: "35프레임 1", 10: "515프레임 1, DC모터 1, 2단블록 2", 11: "작은기어 1, T축 1", 12: "큰기어 1, 작은기어 1, T축 2, 부시 2",
        13: "큰기어 1, 축 1, 부시 1", 14: "큰기어 1, 축 1, 부시 1", 15: "3단블록 2", 16: "515프레임 1", 17: "부시 2", 18: "없음(합치는 단계)", 19: "2단블록 2", 20: "27프레임 1, 리벳 4",
        21: "713프레임 1", 22: "115프레임 2, 리벳 4", 23: "2단블록 2", 24: "27프레임 2, 3단블록 2", 25: "없음(합치는 단계)", 26: "15프레임 2, 리벳 2", 27: "37프레임 1, 27프레임 1",
        28: "39프레임 1, 37프레임 1, 3단블록 2", 29: "15프레임 2, 리벳 4", 30: "없음(합치는 단계)", 31: "LED센서 2", 32: "3단블록 2", 33: "15프레임 1", 34: "35프레임 1",
        35: "중간바퀴 2, 부시 2", 36: "중간바퀴 2, 부시 2", 37: "메인보드 1", 38: "3P 케이블 2", 39: "없음(DC모터 케이블 연결)"}
for _i, _u in USED.items():
    _pp = A.steps[_i - 1].note.split("\n▣ 사용 부품:")
    _tail = ("\n" + _pp[1].split("\n", 1)[1]) if len(_pp) > 1 and "\n" in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + "\n▣ 사용 부품: " + _u + _tail

A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("fourwheel_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("fourwheel_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
