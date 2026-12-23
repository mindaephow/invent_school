# 큐보 3권 9차시 집게로봇 (교재 83~92쪽, 조립 1~40번+완성) — 꼬미가 준비 작업(01·03·04·문구 1차)까지 마치고 뼈대를 등록한 상태다.
# 번호별 부품(USED)과 쪽 표는 진행기록.md 와 같은 내용이다. 1~40번 조립 코드 초안 작성됨(2026-12-17, 꼬미).
# 2026-12-17 결합 어긋남 수정 + 1~9번 둘째 벌 복사 넣음(집게로봇-코드수정.md). build 검사에서 결합 어긋남 0건. 화면 확인은 아직 못 했다.
# 교재 LIST(29종, 총 125개)는 gripper_list.json 에 있다. 모델 부품 121개 — 남은 합계 차이: 27프레임 1/3, 3단블록 16/17, 리모컨은 조립도에 넣지 않음.
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib import *
import moves as mv

A = Asm("cubo-3-gripper", "집게로봇", "교재 83~90쪽 · 집게로봇 (1~40단계)", camera={"target": [55, 50, -37], "radius": 470, "theta": 2.3, "phi": 0.85},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")
RELOCK = "--relock" in sys.argv
if not RELOCK: A.load_fixes("gripper_fixes.json")

# 쪽 표: 83쪽 완성품·LIST·1~2 / 84쪽 3~8 / 85쪽 9~14 / 86쪽 15~20 / 87쪽 21~26 / 88쪽 27~32 / 89쪽 33~38 / 90쪽 39~40·완성
_PAGE = {**{n: 83 for n in (1, 2)}, **{n: 84 for n in range(3, 9)}, **{n: 85 for n in range(9, 15)},
         **{n: 86 for n in range(15, 21)}, **{n: 87 for n in range(21, 27)}, **{n: 88 for n in range(27, 33)},
         **{n: 89 for n in range(33, 39)}, **{n: 90 for n in (39, 40)}}

# 03 부품정리(2026-12-18 책 재대조): 번호별 사용 부품 (한 벌 기준, 1~9번은 2개 만들기라 합계에서 2배). 근거·남은 ⚠ = 진행기록.md
USED = {
    1: "315프레임 1, 35프레임 1, 3단블록 3",
    2: "DC모터 1",
    3: "T축 1, 작은기어 1",
    4: "축 1, 부시 1",
    5: "큰기어 1",
    6: "39프레임 1, 3단블록 2",
    7: "없음(합치는 단계)",
    8: "부시 1",
    9: "중간바퀴 1, 부시 1",
    10: "데코바퀴 2, 큰기어 2, 부시 2, 축 2",
    11: "부시 1",
    12: "37프레임 2",
    13: "부시 1",
    14: "없음(합치는 단계)",
    15: "713프레임 1, 27프레임 1",
    16: "27프레임 1, 리벳 4",
    17: "29프레임 1, 리벳 4",
    18: "29프레임 2, 2단블록 4",
    19: "3단블록 1",
    20: "59프레임 1, 39프레임 1, 리벳 2",
    21: "713프레임 1, 리벳 2, 12볼트 1, 큐보너트 1",
    22: "37프레임 1, 3단블록 2",
    23: "없음(합치는 단계)",
    24: "27프레임 1",
    25: "서보모터 1, 메인보드 1",
    26: "서보고정볼트 1",
    27: "115프레임 2, 리벳 2",
    28: "25프레임 2, 2단블록 8",
    29: "25프레임 2",
    30: "없음(합치는 단계)",
    31: "15프레임 2, 리벳 4",
    32: "29프레임 2, 리벳 2",
    33: "35프레임 2, 3단블록 4",
    34: "없음(합치는 단계)",
    35: "둥근서보혼 1",
    36: "15프레임 1, 12볼트 1, 리벳 2",
    37: "15프레임 2, 리벳 4",
    38: "없음(합치는 단계)",
    39: "없음(25번 메인보드를 다시 붙임)",
    40: "없음(연결 단계)",
}

SKEL = []
for _n in range(1, 41):
    _note = "[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다.\n▣ 사용 부품: %s" % (_n, _PAGE[_n], USED[_n])
    if _n == 1:
        _note += " (1~9번 2개 만들기)"
    elif 2 <= _n <= 9:
        _note += " (2벌)"
    SKEL.append(A.step(_note, noPart=True))
for _k in range(1, 41):
    A.steps[_k - 1].cam = (-0.79, 0.95, False, None, None, None)
    A.steps[_k - 1].camSrc = "guess"
A.steps[0].cam = (-0.13, 0.57, False, None, None, None); A.steps[0].camSrc = "fit"   # 01_axes.json axes_fit(누운 판 칸 +X, 줄 +Z)
A.steps[1].cam = (0.04, 0.83, False, None, None, None); A.steps[1].camSrc = "fit"
A.steps[2].cam = (0.59, 1.08, False, None, None, None); A.steps[2].camSrc = "fit"   # 03_axes.json axes_fit(03_P 오차 0.62px, 칸 +X 줄 +Y)
A.steps[3].cam = (0.14, 1.01, False, None, None, None); A.steps[3].camSrc = "fit"   # 04_axes.json axes_fit(04_P 오차 0.93px)   # 02_axes.json axes_fit(선 벽 칸 +X, 줄 +Y, 02_P 오차 0.73px)
A.steps[4].cam = (0.23, 1.0, False, None, None, None); A.steps[4].camSrc = "fit"   # 05_axes.json axes_fit(05_P 오차 0.73px, 칸 +X 줄 +Y)
A.steps[5].cam = (0.01, 0.69, False, None, None, None); A.steps[5].camSrc = "fit"   # 06_axes.json axes_fit(06_P 오차 0.77px, 누운 판 칸 +X 줄 +Z)
A.steps[6].cam = (0.44, 0.81, False, None, None, None); A.steps[6].camSrc = "fit"   # 07_axes.json axes_fit(07_P 오차 0.8px)

# ── 1 ── 교재 83쪽 1: 315프레임(칸15×줄3)을 바닥에 홀면 위로 놓고, 블록 3개를 칸2·칸11·칸15(추정)에 세운 뒤
#   35프레임(칸5×줄3)을 오른쪽 블록 둘 위에 얹는다. 책 링 4 = 35프레임 네 모서리 구멍(칸1·5 × 줄1·3).
#   ⚠ 블록은 돌기가 3개로 보여 3단블록으로 읽었다(준비 기록의 2단블록 3과 다름 — LIST 합계 재확인 필요).
#   ⚠ 블록 칸 위치(2·11·15)와 3단블록 윗돌기 이름(p3·p5)은 그림에서 센 추정이다. get_part_connectors로 확정해야 한다.
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 315프레임 위에 블록 세 개를 세우고, 오른쪽 블록 둘 위에 35프레임을 얹어요. (1~9번 2개 만들기)\n▣ 사용 부품: 315프레임 1, 35프레임 1, 3단블록 3 (1~9번 2개 만들기)"
def _foot1(n, R): return np.abs(np.array(R, float)) @ (np.array(partlib.get(n)["size"], float) / 2)
# 책 1번: 315프레임은 책상에 눕고(홀면 위 +Y, 칸 +X, 줄 +Z), 블록 3개가 위로 서고, 35프레임이 오른쪽 블록 둘 위로 내려온다.
#   G_BODY = 누운 판(홀면 +Y, 줄 +Z)을 세우는 회전(홀면 -Z, 줄 +Y) — 책 2번부터 판이 선 벽이라 2번 시작에서 한 번 쓴다.
G_BODY = np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]])
BASE1 = s1.place("315프레임", np.eye(3), (0.0, float(_foot1("315프레임", np.eye(3))[1]), 0.0))   # 첫 부품, 바닥(y=0)에 닿게
R_B1 = orient("3단블록", {"돌기면 +z": "위", "홀면 +y": "-X"})   # 블록 돌기면(p3·p4·p5)이 위, 아래 돌기 p7·p6·p8 이 판 줄1·2·3 구멍으로, 긴 쪽은 줄 방향(Z)
BK1 = []
for _c in (2, 11, 15):   # 책 그림에서 센 칸: 왼쪽 끝 열1 옆 열2, 사이 8칸 뒤 열11, 사이 3칸 뒤 열15(오른쪽 끝)
    _ids = ["h%d" % (3 * (_c - 1) + _r) for _r in (1, 2, 3)]
    BK1.append(mv.pegs_into(s1, "3단블록", R_B1, BASE1, _ids, pegs=["p7", "p6", "p8"]))
TOP1 = s1.recv("35프레임", np.eye(3),
               {"h1": (BK1[1], "p3"), "h3": (BK1[1], "p5"), "h13": (BK1[2], "p3"), "h15": (BK1[2], "p5")},
               joinOrder=2, hover=mv.plate_hover())   # 책 링 4 = 35프레임 네 모서리(칸1·5 × 줄1·3) ← 열11·열15 블록 바깥 돌기 p3·p5

for _q in BK1: _q.extra["seated"] = True; _q.extra["noGuide"] = True   # 책 1번: 블록 셋은 이미 315프레임에 꽂혀 서 있고 화살표는 35프레임 4개뿐

# ── 2 ── 교재 83쪽 2: DC모터를 315프레임 가운데 줄(줄2) 구멍 2곳에 끼운다. ※ 모터 케이블 방향 주의.
#   책 2번 그림은 판이 서 있는 벽이다(holefit 02_P 격자: 판이 선 벽 = 칸 +X·줄 +Y 오차 0.73px, 누운 판 = 7.78px). 벽의 뒷면(-Z)에 1번의 블록·35프레임이 있고,
#   모터도 그 뒤(-Z)에서 돌기 p1·p2 를 벽 구멍에 꽂는다. 1번 그림(누운 판)에서 벽으로 세우는 이동은 책에 화살표가 없다 → move_made(noGuide).
#   세우는 R = tiltjoin R "0,1,0=0,0,-1" "0,0,1=0,1,0" (누운 판 홀면 +Y→-Z, 줄 +Z→+Y). 모터 돌기 p1·p2(간격 40)=칸10·칸6 줄2(링 2), 십자(로컬 z=-11.5)가 화면 왼쪽, 케이블은 오른쪽(+X).
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] DC모터를 35프레임 위에 얹어요. 케이블 방향을 주의해요. (2벌)\n▣ 사용 부품: DC모터 1 (2벌)"
_g2 = Group("1번 묶음", [BASE1] + BK1 + [TOP1]); _pv2 = _g2.center()
_sh2 = np.array([0.0, float(_foot1("315프레임", G_BODY)[1]), 0.0]) - (G_BODY @ (BASE1.p - _pv2) + _pv2)
s2.move_made(_g2, G_BODY, pivot=tuple(float(v) for v in _pv2), shift=tuple(float(v) for v in _sh2), dir=[0, 1, 0], hover=0.01, group="1번 세우기", noGuide=True)
R_MOT2 = orient("DC모터", {"돌기면 +y": "+Z", "돌기면 +x": "위"})   # 돌기 p1·p2 면이 벽 쪽(+Z)을 보고 윗면 돌기 p3·p4 가 위
MOT2 = mv.pegs_into(s2, "DC모터", R_MOT2, BASE1, ["h29", "h17"], pegs=["p1", "p2"])   # p1→칸10·줄2, p2→칸6·줄2

# ── 3 ── 교재 84쪽 3: T축에 작은기어를 끼우고, 315프레임 가운데 줄 구멍(칸8 추정)에 꽂는다.
#   책 링 2 = 작은기어 중심 구멍과 315프레임 구멍. 기어는 판 바깥쪽에 온다.
#   (칸7·줄2 = 책 링 격자 6.93칸 1.78줄로 확정)
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] T축에 작은기어를 끼우고 315프레임 구멍에 꽂아요. (2벌)\n▣ 사용 부품: T축 1, 작은기어 1 (2벌)"
# 책 3: 작은기어를 벽 앞면(+Z)에 몸통이 닿게 놓고(place_rest, 구멍 = 칸7·줄2 h20), T축은 기어 구멍에 끝까지(머리 2mm 남음 — attach 가 계산). 가는 끝은 벽 구멍·모터 십자 구멍(-Z).
#   책 링 2: 기어 구멍(T축→기어) · 판 구멍 칸7·줄2(기어+T축→벽). 기어가 벽 앞에 먼저 놓여 있고 T축이 바깥에서 기어·벽 구멍을 지나 모터 십자 구멍으로 들어간다.
GEAR3 = s3.place_rest("작은기어", orient("작은기어", {"홀면 -y": "-Z"}), "h1", BASE1, "h20", (0, 0, 1), dir=[0, 0, 1], recv=True, hostPose=True, joinOrder=1)
SHAFT3 = s3.attach("T축", G_BODY, {"p1": (GEAR3, "h1")}, dir=[0, 0, 1], joinOrder=2)   # T축 로컬 +y(십자 끝) → -Z
SHAFT3.extra["horizontal"] = True   # 누운(앞뒤로 향한) T축 — 접시 머리 위 검사 제외(벽에 수직으로 꽂힘)
GEAR3.extra["marks"] = join_marks(GEAR3, [SHAFT3])   # 기어 안내점 = 기어 구멍에 든 T축 돌기 끝(DB 점) 하나 — 기어가 먼저 벽 앞으로(링 2), T축이 그다음 더 앞에서 기어·벽 구멍을 지나 모터 십자 구멍으로(링 1)
GEAR3.extra["faceMarks"] = [rnd(np.array(GEAR3.hole("h1")["pos"], float) + np.array(GEAR3.extra["dir"], float) * float(GEAR3.extra.get("thick") or 8) / 2)]   # 화살표 머리 = 기어 구멍 입구(DB 구멍 중심 + 두께/2)
GEAR3.extra["hover"] = round(mv._len_along(GEAR3, np.array(GEAR3.extra["dir"], float)) + 20.0, 1)   # 띄움은 규칙 계산(G1c 자기 길이 + 20): 기어가 먼저 벽 앞으로
SHAFT3.extra["hover"] = round(GEAR3.extra["hover"] + mv._len_along(SHAFT3, np.array(SHAFT3.extra["dir"], float)) + 20.0, 1)   # T축은 기어 띄움 바깥(기어 위에서 시작) — 기어 구멍→판 구멍→모터 십자 구멍을 차례로 지난다

# ── 4 ── 교재 84쪽 4: 축 하나를 앞(+Z)에서 칸4·줄2 구멍(h11)으로 넣어 벽 뒤로 내고, 빨간 부시를 벽 뒤쪽 끝에 끼운다(링 2: 축→판 구멍, 부시→축 끝).
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 축을 315프레임 구멍에 꽂고 부시를 끼워요. (2벌)\n▣ 사용 부품: 축 1, 부시 1 (2벌)"
SHAFT4 = s4.attach("축", G_BODY, {"p1": (BASE1, "h11")}, dir=[0, 0, 1], hostPose=True)   # 칸4·줄2, 작은기어-큰기어 중심 간격 30mm
mv.slide_end(SHAFT4, "-z", float(partlib.get("315프레임")["size"][1]) / 2 - float(BASE1.p[2]) + float(partlib.get("부시")["size"][1]), end="+")   # G21: 축 뒤 끝 = 부시 바깥 면(벽 뒤 + 부시 두께)
SHAFT4.extra["pegDepth"] = float(partlib.get("315프레임")["size"][1]) + float(partlib.get("부시")["size"][1])   # 삽입 깊이 = 판 앞면에서 축 뒤 끝까지(판 두께 + 부시 두께, G21)
BUSH4 = mv.on_shaft(s4, "부시", SHAFT4, "-z", against=BASE1, hostPose=True, joinOrder=2)   # 부시는 판 뒤쪽(-Z, 책 빨간 표시)

# ── 5 ── 교재 84쪽 5: 큰기어를 4번 축 바깥 끝에 끼운다. 작은기어와 맞물리는 자리다.
#   큰기어는 4번 축 앞 끝(+Z)에 끼워 판 앞면에 닿는다 — 작은기어(칸7)와 같은 면에서 중심 간격 30mm 로 맞물린다(책 7번에서도 벽 바로 앞).
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 큰기어를 축 끝에 끼워요. 작은기어와 맞물리는지 봐요. (2벌)\n▣ 사용 부품: 큰기어 1 (2벌)"
GEAR5 = mv.on_shaft(s5, "큰기어", SHAFT4, "+z", R=euler_to_R([0, 0, 5]) @ orient("큰기어", {"홀면 -y": "-Z"}), against=BASE1, hole="h3")   # 큰기어 중심 구멍은 h3, 판 앞면에 닿는다. 36이 반 피치(5°) 돌려 작은기어(12이)와 이끝이 엇갈린다(5_부품사전 이끝 규칙, 3번 작은기어는 안 건드림)
GEAR5.extra["hover"] = round(float(SHAFT4.p[2]) + mv._len_along(SHAFT4, np.array([0.0, 0.0, 1.0])) / 2 - (float(GEAR5.p[2]) - float(GEAR5.extra.get("thick") or 9.0) / 2) + 20.0, 1)   # 띄움은 규칙 계산(G1c): 기어 뒷면이 축 앞 끝보다 20 바깥 — 책 5번 기어는 축 끝에서 떨어져 앞에 있다

# ── 6 ── 교재 84쪽 6 (새 창고 2): 39프레임(칸9×줄3)을 바닥에 홀면 위로 놓고, 3단블록 2개를 양 끝 칸에 세운다.
#   책 링 4 = 양 끝 칸 줄1·줄3 구멍. 블록 돌기가 위로 3개 보인다.
#   책 6번 확정: 링 4 = 칸1·칸9 의 줄1·줄3 구멍(cellmap), 블록 아래 돌기 양 끝(p7·p8 = 1번 BK1 과 같은 줄1·줄3 이름)이 들어간다. 블록은 떠 있고 화살표 4개.
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 39프레임 양 끝에 3단블록을 하나씩 세워요. (2벌)\n▣ 사용 부품: 39프레임 1, 3단블록 2 (2벌)"
PL6 = s6.place("39프레임", np.eye(3), (0.0, float(_foot1("39프레임", np.eye(3))[1]), 0.0))   # 새 창고의 첫 부품
BK6 = []
for _c in (1, 9):   # 책 링: 양 끝 칸 1·9
    BK6.append(mv.pegs_into(s6, "3단블록", R_B1, PL6,
                            ["h%d" % (3 * (_c - 1) + _r) for _r in (1, 2, 3)], pegs=["p7", "p6", "p8"]))   # 1번과 같은 방식: 아래 돌기 3개가 한 열 줄1·2·3 구멍에
PL6.extra["seated"] = True   # 책 6번: 39프레임은 바닥에 그대로, 블록 둘은 판 위에 떠서 화살표 4개(양 끝 칸 줄1·줄3)가 아래로
for _b in BK6: _b.extra["hover"] = round(mv._len_along(_b, np.array(_b.extra["dir"], float)) + 20.0, 1)   # 띄움은 규칙 계산(G1c 자기 길이 + 20)
for _b in BK6: _b.extra["skipMates"] = ["3단블록.p6"]   # 가운데 돌기(줄2)도 구멍에 들지만 책은 바깥 줄 링 4개만 그린다
for _q in [PL6] + BK6: _q.extra["moveGuide"] = True   # 7번에서 move_made로 옮긴다

# ── 7 ── 교재 84쪽 7 (합치기: 창고 2의 6번 → 몸체): 6번 묶음을 세워 몸체 앞쪽(+Z, 큰기어 쪽)에 붙인다.
#   책 링 5: 왼쪽 블록 바깥 돌기 둘 → 315프레임 칸1 줄1·줄3, 오른쪽 블록 바깥 돌기 둘 → 칸9 줄1·줄3(블록 사이 80mm = 39프레임 칸1·칸9), 4번 축 앞 끝 → 39프레임 칸4·줄2.
#   39프레임이 큰기어 앞의 벽이 되고 블록은 -Z(315 쪽)로 꽂힌다. 결합 전 묶음은 앞(+Z)으로 떠 있다. 가운데 돌기(p4)는 책 링 없음(skipMates).
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 6번에서 만든 묶음을 세워서 몸체 앞쪽에 붙여요. 큰기어가 두 판 사이에 와요. (2벌)\n▣ 사용 부품: 없음(합치는 단계) (2벌)"
R7 = G_BODY   # 누운 39프레임을 세로 벽으로(홀면 -Z), 블록은 판 뒤쪽(-Z, 315 쪽)에 온다
_g7 = Group("6번 묶음", [PL6] + BK6); _pv7 = _g7.center()
_tmp7 = Part(BK6[0].n, R7 @ BK6[0].R, R7 @ (BK6[0].p - _pv7) + _pv7, s7, {})
_sh7 = merge_shift(_tmp7, "p4", BASE1, "h2")   # 블록 윗돌기 가운데 p4 → 315프레임 칸1·줄2 구멍(두 블록 돌기 줄1·3 도 같은 이동으로 칸1·9 줄1·3 에 맞는다)
for _b in BK6: _b.extra["skipMates"] = ["3단블록.p6", "3단블록.p4"]   # 가운데 돌기는 책 링 없음
s7.move_made(_g7, R7, pivot=tuple(float(v) for v in _pv7), shift=tuple(float(v) for v in _sh7),
             dir=[0, 0, 1], hover=round(mv._len_along(_tmp7, np.array([0.0, 0.0, 1.0])) + 20.0, 1), group="7set", marks="auto")   # 띄움 = 블록 자기 길이 + 20(G1c, 3·5·6번과 같음)
import copy as _cp
_hosts7 = [q for q in A.parts if all(q is not pt for pt in _g7.parts)]
for _b in BK6:   # 책 링은 블록 바깥 돌기 둘뿐 — 가운데 돌기(p4)는 안내점에서 뺀다(자동 안내점 = join_marks, 가운데 것만 제외)
    _bb = _cp.copy(_b); _bb.conn = dict(_b.conn, pegs=[c for c in _b.conn["pegs"] if c["id"] not in ("p4", "p6")])
    s7.kw["moveMade"]["%d:%d" % (_b.step.index, _b.step.parts.index(_b))]["marks"] = join_marks(_bb, _hosts7)

# ── 8 ── 교재 84쪽 8: 부시(빨간 표시)를 축 바깥 끝에 끼운다. 축이 39프레임 벽을 지나 밖으로 나온 끝이다.
#   9번 그림에서 바퀴가 이 축에 붙고 부시가 바퀴 바깥에 온다. ⚠ 부시 멈춤 위치는 추정이다.
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 부시를 축 바깥 끝에 끼워요. (2벌)\n▣ 사용 부품: 부시 1 (2벌)"
BUSH8 = mv.on_shaft(s8, "부시", SHAFT4, "+z", against=PL6, hostPose=True)   # 4번과 같은 부시 결합: 좁은 쪽이 축에 먼저, 넓은 쪽 바깥(G5). 39프레임(7번에서 옮겨짐) 앞면에 닿는다
BUSH8.extra["hover"] = round(float(SHAFT4.p[2]) + mv._len_along(SHAFT4, np.array([0.0, 0.0, 1.0])) / 2 - (float(BUSH8.p[2]) - mv._len_along(BUSH8, np.array([0.0, 0.0, 1.0])) / 2) + 20.0, 1)   # 띄움은 규칙 계산(G1c, 5번 큰기어와 같은 식): 부시 안쪽 면이 축 앞 끝보다 20 바깥 — 책 8번 부시는 축 끝에서 떨어져 앞에 있다
A.steps[7].cam = (0.0, 0.94, False, None, None, None); A.steps[7].camSrc = "fit"   # 08_axes.json axes_fit(08_P 오차 1.89px, 315프레임 칸 +X 줄 -Y, 위에서 내려다보는 해)

# ── frag9_12.py (꼬미 조각 합침) ──
# 큐보 3권 9차시 집게로봇 조립 9~12번 코드 조각 (교재 85쪽) — gripper.py 1~8번 뒤에 부모가 합친다. 단독 실행용 아님.
# 변수 이어받기: BASE1·BK1·TOP1·MOT2·SHAFT3·GEAR3·SHAFT4·BUSH4·GEAR5·PL6·BK6·BUSH8, SKEL, _foot1, R_B1.
# ⚠ 전체 공통: 바퀴·기어의 축 위 자세와 멈춤 위치는 그림만으로 확정 못 했다. build 검사·화면에서 확정해야 한다.

# ── 9 ── 교재 85쪽 9: 중간바퀴를 4번 축 바깥 끝에 끼우고, 바퀴 바깥에 부시를 끼운다.
#   그림: 몸체 쪽 축에 8번 부시(빨간 표시)가 있고, 그 바깥에 중간바퀴, 맨 바깥에 새 부시. 초록 선이 축 중심을 지난다.
#   책 문구: "1 ~ 9번까지 2개 만들기" — 여기까지 만든 몸체를 같은 모양으로 하나 더 만든다.
#   ⚠ 중간바퀴 자세와 축에서 멈추는 위치, 8번 부시가 바퀴 안쪽 받침인지 여부는 추정이다.
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 중간바퀴를 축 바깥 끝에 끼우고 바퀴 바깥에 부시를 끼워요. 1~9번까지 2개 만들어요.\n▣ 사용 부품: 중간바퀴 1, 부시 1 (1~9번까지 2개 만들기)"
WHEEL9 = mv.on_shaft(s9, "중간바퀴", SHAFT4, "+z", R=orient("중간바퀴", {"홀면 -y": "-Z"}), against=BUSH8, hostPose=True, joinOrder=1)   # 허브 구멍 면(-y)이 판 쪽(-Z), 오목한 살 면(+y)이 카메라 쪽(+Z) — 8번 부시 바깥 면에 닿는다(앞 조립도 바퀴 자세와 같음)
_wc9 = partlib.get("중간바퀴"); _wh9 = next(_h for _h in _wc9["holes"] if _h["id"] == "h1")
_rc9 = float(_wc9["size"][1]) / 2 - (abs(float(_wh9["pos"][1])) + float(_wh9["len"]) / 2)   # 허브 관 끝이 바퀴 면보다 안쪽에 들어간 깊이(DB 계산 5mm) — 8번 부시가 그 움푹에 들어가고 허브 끝이 부시 바깥 면에 닿는다
_mv9 = mv.slide_end(WHEEL9, "+z", float(BUSH8.p[2]) + float(partlib.get("부시")["size"][1]) / 2 - _rc9, end="-")   # 바퀴 판 쪽 면을 부시 바깥 면보다 _rc9 안쪽에 둔다(길이 방향만 옮김)
if WHEEL9.extra.get("faceMarks"): WHEEL9.extra["faceMarks"] = [[float(_v) + (_mv9 if _k == 2 else 0.0) for _k, _v in enumerate(_m)] for _m in WHEEL9.extra["faceMarks"]]
_Z9 = np.array([0.0, 0.0, 1.0]); _tip9 = float(SHAFT4.p[2]) + mv._len_along(SHAFT4, _Z9) / 2   # 축 앞 끝
WHEEL9.extra["hover"] = round(_tip9 - (float(WHEEL9.p[2]) - float(_wc9["size"][1]) / 2 + _rc9) + 20.0, 1)   # 규칙 계산(G1c, 8번 부시와 같은 식): 바퀴 허브 안쪽 끝이 축 앞 끝보다 20 바깥 — 책 9번 바퀴는 축 끝에서 완전히 떨어져 있다
BUSH9 = mv.on_shaft(s9, "부시", SHAFT4, "+z", against=WHEEL9, hostPose=True, joinOrder=2)   # 부시 규칙(G5): 좁은 쪽이 축에 먼저, 넓은 쪽 바깥 — 바퀴 +y 면 바깥 평면에 닿는다(허브 움푹 안이 아님)
BUSH9.extra["hover"] = round(float(WHEEL9.extra["hover"]) + 20.0, 1)   # 부시는 바퀴보다 더 바깥(바퀴가 먼저 끼므로 그 띄움 + 간격 20, G12 순서)
A.steps[8].cam = (0.55, 1.03, False, None, None, None); A.steps[8].camSrc = "fit"   # 09_axes.json axes_fit(09_P 오차 1.15px, 315프레임 칸 +X 줄 -Y, 위에서 내려다보는 해)
# 둘째 벌 복사: 1~9번 부품을 같은 이름·자세로 복제해 slot 2 창고(원점 근처, z=0 거울 자리)에 보관한다(9~12번 숨김, 13번부터 보임).
# copy_to_slot 은 옮겨진 부품(6번 묶음)을 옮기기 전 자세로 복사해 조립 모양이 깨지므로, 현재 조립 자세(pt.p·pt.R) 그대로 Part 를 만들어 등록한다.
_body1 = [q for q in A.parts if q.step.index <= 9]
_MZ = np.diag([1.0, 1.0, -1.0]); _SX = np.diag([-1.0, 1.0, 1.0])
_copy = {}
for _q in _body1:
    _ex = {"hideAt": list(range(9, 13)), "store": "둘째 몸체", "slot": 2, "noGuide": True,
           "copyOf": "%d:%d" % (_q.step.index, _q.step.parts.index(_q))}
    _ex.update({_k: _q.extra[_k] for _k in ("horizontal", "headDown") if _k in _q.extra})   # 눕힌 T축 같은 자세 성격은 복사본도 같다(copy_to_slot 과 같게)
    _copy[id(_q)] = s9._add(Part(_q.n, _MZ @ np.array(_q.R, float) @ _SX, _MZ @ np.array(_q.p, float), s9, _ex), "copy")   # 둘째 벌 = 거울쌍(F9, z=0 거울): 책 13번 둘째 몸체는 첫 몸체와 좌우 거울(바깥에서 보아 판 왼쪽·바퀴 오른쪽). 모든 부품이 로컬 x 거울 대칭(연결점 대조)이라 R'=M·R·S(S=diag(-1,1,1))
BODY2 = Group("둘째 몸체", [_copy[id(q)] for q in _body1])
BASE2, TOP2 = _copy[id(BASE1)], _copy[id(TOP1)]
BK2 = [_copy[id(q)] for q in BK1]
MOT2_2 = _copy[id(MOT2)]

# ── 10 ── 교재 85쪽 10 (새 창고): 큰기어+축+데코바퀴+부시 묶음을 두 벌 만든다. 축 방향은 위(Y), 큰기어가 아래(몸체 쪽).
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 축에 큰기어와 데코바퀴를 끼우고 부시로 막아요. 같은 묶음을 두 벌 만들어요.\n▣ 사용 부품: 데코바퀴 2, 큰기어 2, 부시 2, 축 2"
SHAFT10, GEAR10, WHEEL10, BUSH10 = [], [], [], []
for _k10 in (0, 1):   # 책 그림에 두 벌이 나란히 있다 → 한 번호에서 둘 다 만든다(둘째 벌 간격 75 는 책 그림 간격 추정)
    if _k10 == 0: _gr10 = s10.place("큰기어", np.eye(3), (-37.5, float(_foot1("큰기어", np.eye(3))[1]), 0.0))   # 새 창고 첫 부품(앵커)
    else: _gr10 = s10.place_next("큰기어", np.eye(3), "h3", GEAR10[0], "h3", (75.0, 0.0, 0.0))
    _sh10 = s10.attach("축", np.eye(3), {"p1": (_gr10, "h3")}, joinOrder=1)   # 큰기어 중심 구멍 h3 에 축이 아래에서 올라온다(책: 축이 기어 아래에 떨어져 있음)
    _D10 = (float(BASE1.p[2]) + float(partlib.get("315프레임")["size"][1]) / 2) - (float(TOP1.p[2]) - float(partlib.get("35프레임")["size"][1]) / 2 - float(partlib.get("부시")["size"][1]))   # 책 11번: 축이 벽(315프레임)과 그 앞 35프레임(TOP1)을 지나 35프레임 바깥에서 부시가 끼워진다 — 벽 앞면에서 안쪽 부시 바깥 면까지(G21: 축 끝 = 부시 바깥 면). 두 판은 G_BODY 로 세워져 얇은 쪽(size[1])이 Z
    mv.slide_end(_sh10, "+y", float(_gr10.p[1]) - float(partlib.get("큰기어")["size"][1]) / 2 - _D10, end="-")   # 책 10번: 축은 기어 아래로 길게 나온다(위로 솟지 않음) — 바퀴·부시 안내점이 이 축 끝을 따르도록 먼저 옮긴다
    _wh10 = mv.on_shaft(s10, "데코바퀴", _sh10, "+y", R=np.eye(3), against=_gr10, joinOrder=2)   # 데코바퀴 +y 면(STL +z: 살이 면과 같은 높이로 두툼한 평평한 면)이 위(바깥). ⚠ 부품 DB STL 은 양쪽 면 모두 가는 살 12갈래 메시라 책 10번 '큰 창 5개' 면이 없다(부품 모델 불일치, 면 선택 근거 = 살이 평평·허브 평평한 쪽이 책과 가깝다)
    _bu10 = mv.on_shaft(s10, "부시", _sh10, "+y", against=_wh10, joinOrder=3)   # 부시 규칙(G5): 넓은 쪽 바깥
    _up10 = np.array([0.0, 1.0, 0.0])
    _sh10.extra["pegDepth"] = float(partlib.get("축")["size"][1]) - _D10   # 안내 꼬리 = 축 앞서 들어가는 끝(기어 아래 면에서 축 위 끝까지, 긴 축은 pegDepth = 삽입 길이, G21)
    _sh10.extra["hover"] = round(mv._len_along(_sh10, _up10) + 20.0, 1)   # 규칙 계산(G1c 자기 길이 + 20): 축은 기어 아래에서
    _wh10.extra["hover"] = round(mv._len_along(_wh10, _up10) + 20.0, 1)
    _bu10.extra["hover"] = round(float(_wh10.extra["hover"]) + mv._len_along(_bu10, _up10) + 20.0, 1)   # 부시는 바퀴보다 더 바깥(G12 순서)
    SHAFT10.append(_sh10); GEAR10.append(_gr10); WHEEL10.append(_wh10); BUSH10.append(_bu10)

A.steps[9].cam = (0.0, 0.9, False, None, None, None); A.steps[9].camSrc = "eye"   # 눈 카메라: 큰기어 십자 구멍 비율(좌우 95px·위아래 60px)로 읽음, 격자 ⚠(판단과정)

def _move_deco(_idx, _step, _base, _hid, _sgn=1):
    # 데코 묶음을 rot_x(90)으로 세워(축 +Y→+Z 바깥쪽) 큰기어 안쪽 면이 315 벽 바깥면에 닿게 옮긴다. 기준 구멍 h37=칸13·줄1.
    _g = Group("데코 묶음", [SHAFT10[_idx], GEAR10[_idx], WHEEL10[_idx], BUSH10[_idx]]); _pv = _g.center()
    _Rm = rot_x(90 * _sgn); _out = _Rm @ np.array([0.0, 1, 0])   # _sgn=-1: 거울쌍 둘째 몸체는 바깥이 -Z
    _hp = [c for c in _base.conn["holes"] if c["id"] == _hid][0]
    _des = _base.world("hole", _hp)["pos"] + _out * (partlib.get(_base.n)["size"][1] / 2 + partlib.get("큰기어")["size"][1] / 2)
    _sh = _des - (_Rm @ (GEAR10[_idx].p - _pv) + _pv)
    _step.move_made(_g, _Rm, pivot=tuple(float(v) for v in _pv), shift=tuple(float(v) for v in _sh),
                    dir=[float(v) for v in _out], hover=mv.plate_hover(), group="deco%d" % _idx, marks="auto")
    _ax = SHAFT10[_idx]; _hw = _base.world("hole", _hp)   # 책 링: 축 끝이 들어가는 몸체 구멍 — 안내점 = 그 구멍 입구(축이 들어오는 +Z 쪽 면, join_marks 와 같은 계산)
    _s_mm = _step.kw["moveMade"]["%d:%d" % (_ax.step.index, _ax.step.parts.index(_ax))]
    _s_mm["marks"] = [rnd(np.array(_hw["pos"], float) + _out * float(_hw.get("len", _hp.get("len", 5.0))) / 2)]

# ── 11 ── 교재 85쪽 11: 데코 묶음 첫째 벌을 몸체 앞쪽 아래줄 구멍에 붙이고 안쪽 축 끝에 부시.
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 10번 데코 묶음 하나를 몸체 반대쪽 끝 구멍에 꽂고, 안쪽 축 끝에 부시를 끼워요.\n▣ 사용 부품: 부시 1"
_move_deco(0, s11, BASE1, "h40")   # 책 11번 링: 몸체 아래줄(줄1), 오른쪽 끝 블록(칸15) 옆 첫 빈 구멍 = 칸14 → h40(3×13+1)
BUSH11 = mv.on_shaft(s11, "부시", SHAFT10[0], "-z", against=TOP1, hostPose=True)   # 책 11번: 부시는 35프레임(TOP1) 바깥면에 닿는다(축이 벽·35프레임 구멍을 지난 끝)
A.steps[10].cam = (-2.71, 0.95, False, None, None, None); A.steps[10].camSrc = "eye"   # 11_axes.json axes_fit(11_P 5×3 오차 0.95px, 몸 뒤(-Z)에서 본다: 칸 -X 줄 -Y). 롤 -19.7° 라 눈 카메라(E11)

# ── 12 ── 교재 85쪽 12: 37프레임 2장을 몸체 아래에서 안쪽(-Z)으로 뻗게 붙인다. 모터 아래돌기·블록 아래 끝돌기가 판 구멍에 들어간다.
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 37프레임 두 장을 몸체 아래쪽에 나란히 붙여요.\n▣ 사용 부품: 37프레임 2"
R_PL12 = rot_y(90)   # 판 칸 방향 → -Z(안쪽), 홀면 위
PL12 = [s12.recv("37프레임", R_PL12, {"h5": (MOT2, "p6")}, joinOrder=2, hover=mv.plate_hover()),
        s12.recv("37프레임", R_PL12, {"h4": (MOT2, "p5"), "h3": (BK1[1], "p1")}, joinOrder=2, hover=mv.plate_hover())]
# 책 12번 링 3개(12_P·12_U 격자 확대로 센 값): 왼쪽 판(화면 왼쪽 = +X) 칸1·줄1 = 블록 아래 끝돌기 p1 → h3, 칸2·줄3 = 모터 p5 → h4 / 오른쪽 판 칸2·줄2 = 모터 p6 → h5(판 둘은 틈 없이 붙음)
A.steps[11].cam = (3.0, 0.82, False, None, None, None); A.steps[11].camSrc = "fit"   # 12_axes.json axes_fit(12_P 7×3 오차 0.24px, 칸 -Z 줄 -X, 몸 뒤(-Z)에서 본다)

# ── 13 ── 교재 85쪽 13: 둘째 몸체(뒤집기 전)에 데코 묶음 둘째 벌을 붙이고 안쪽 축 끝에 부시.
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 반대쪽 몸체 앞쪽 구멍에 데코바퀴 묶음의 축을 끼우고, 반대쪽 끝에 부시를 끼워요.\n▣ 사용 부품: 부시 1"
s13.move_made(BODY2, np.eye(3), pivot=tuple(float(v) for v in BODY2.center()), shift=(0.0, 0.0, 0.0), dir=[0, 1, 0], hover=0.01,
              group="13번 둘째 몸체 꺼냄", noGuide=True)   # 보관(copy)에서 이 번호에 꺼내 쓴다 — 자리는 그대로(복사 규칙 A3: 쓰는 번호에 moveMade)
_h40_w = BASE1.world("hole", [c for c in BASE1.conn["holes"] if c["id"] == "h40"][0])["pos"]   # 첫 몸체 h40 의 월드 자리를 z 거울로 옮긴 곳에 가장 가까운 둘째 몸체(거울쌍) 구멍 = 11번과 같은 칸
_h40_m = np.array([_h40_w[0], _h40_w[1], 0.0])
_hid13 = min(BASE2.conn["holes"], key=lambda c: float(np.linalg.norm(np.array(BASE2.world("hole", c)["pos"], float)[:2] - _h40_m[:2])))["id"]
_move_deco(1, s13, BASE2, _hid13, -1)   # 책 13번 링: 11번과 같은 칸 — 앞 판(35프레임) 아래줄 2번째(벽 아래줄) 구멍, 위 줄 창 3개도 같은 위치(둘째 몸체는 거울쌍이라 바깥이 -Z)
BUSH13 = mv.on_shaft(s13, "부시", SHAFT10[1], "+z", against=TOP2, hostPose=True)   # 11번과 같은 방식(거울): 부시는 35프레임(TOP2) 바깥면에 닿는다
A.steps[12].cam = (-3.08, 0.61, False, None, None, None); A.steps[12].camSrc = "fit"   # 13_axes.json axes_fit(13_P 18점 오차 0.85px, 칸 -X 줄 -Z). 둘째 몸체는 거울쌍(바깥 = -Z)이라 바깥(-Z)·바퀴 쪽(-X)에서 위로 본 구도 — 책 13번처럼 판 왼쪽·바퀴 오른쪽·모터 뒤

# ── 14 ── 교재 85쪽 14: 둘째 몸체를 X축 180° 뒤집어 37프레임 판들에 얹는다. 바퀴는 바깥쪽(-Z), 모터는 안쪽.
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 반대쪽 몸체를 들어서 37프레임 판 위에 얹어 양쪽 몸체를 합쳐요. 바퀴는 바깥쪽, 모터는 안쪽을 봐요.\n▣ 사용 부품: 없음(합치는 단계)"
R14 = np.eye(3)   # 둘째 몸체는 첫 몸체의 z 거울쌍(F9)이라 뒤집지 않고 z 방향으로 옮기기만 하면 판 반대쪽 끝에 얹힌다
_g14 = Group("둘째 몸체", BODY2.parts + [SHAFT10[1], GEAR10[1], WHEEL10[1], BUSH10[1], BUSH13]); _pv14 = _g14.center()
_sh14 = merge_shift(MOT2_2, "p3", PL12[1], "h16")   # 둘째 몸체 모터(거울 복사는 모터가 위아래 뒤집혀 아래돌기 = p3·p4, 첫 몸체의 p5·p6 자리): p3 → 판2 칸6·줄1(첫 몸체 p5→칸2 의 거울). p4 → 판1 칸6·줄2, 블록 p2 → 판2 칸7·줄3 도 같은 이동으로 맞는다
s14.move_made(_g14, R14, pivot=tuple(float(v) for v in _pv14), shift=tuple(float(v) for v in _sh14),
              dir=[0, 1, 0], hover=mv.plate_hover(), group="14set")
import copy as _cp14   # 안내점 = 판 구멍 입구(링 3개): 모터 아래돌기 p3·p4 + 블록 아래 끝돌기 p2 (marks="auto" 는 구멍 길이 없는 부품에서 join_marks 가 죽어 7번처럼 판만 대상으로 계산)
for _q14, _ids14 in ((MOT2_2, ("p3", "p4")), (BK2[1], ("p2",))):
    _qq14 = _cp14.copy(_q14); _qq14.conn = dict(_q14.conn, pegs=[c for c in _q14.conn["pegs"] if c["id"] in _ids14])
    s14.kw["moveMade"]["%d:%d" % (_q14.step.index, _q14.step.parts.index(_q14))]["marks"] = join_marks(_qq14, PL12)
# cam 4번째 값(focus 점)은 자동 거리가 판을 잘라 너무 가까운 번호(23·24·27)에서 거리만 넓힌다(사용자 2026-12-18) — 거리 = 1.4 x 대각선, 중심은 화면이 부품 가운데로 맞춘다
A.steps[13].cam = (-0.74, 0.53, False, None, None, None); A.steps[13].camSrc = "fit"   # 14_axes.json (14_W 구멍 18점 0.54px, 칸 +X 줄 +Z — 옛 14_P 해석은 90도 돌아가 있었음)

# ── 15 ── 교재 86쪽 15: 713프레임 큰 판 + 27프레임 작은 판을 차체 위에 얹는다. 위 돌기 10개(몸체마다 블록 3 + 모터 2)를 판이 직접 받는다(리벳 표기 없음).
#   책 링 10개(15.jpg 확대로 센 값): 큰 판 8(오른쪽 끝 모서리 2 = 맨 앞 블록, 가운데 줄 4 = 모터, 그 옆 블록 2) + 작은 판 2(왼쪽 끝 블록 둘, 판 길이 방향 양 끝 구멍).
#   713: 칸 13(X)·줄 7(Z), 줄1 = 둘째 몸체 블록 줄(z -67.5) … 줄7 = 첫 몸체 블록 줄(z -7.5), 오른쪽 끝(칸13) = x 70. 모터 줄 = 줄2·줄6. id=(줄-1)*13+칸.
#   27: 칸 7(Z 방향)·줄 2(X 방향), 줄2(x -60)가 큰 판 쪽, 양 끝 칸1·칸7 구멍. id=(칸-1)*2+줄. 둘째 몸체 모터(거울쌍)는 위 돌기가 p5·p6, 블록 BK2 는 p1(14번 아래돌기 p3·p4/p2 의 반대편).
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 차체 위에 큰 판과 작은 판을 얹어요. 블록과 모터 돌기가 판 구멍에 들어가요.\n▣ 사용 부품: 713프레임 1, 27프레임 1"
PL15 = s15.recv("713프레임", np.eye(3), {
    "h91": (BK1[2], "p2"), "h87": (BK1[1], "p2"), "h72": (MOT2, "p3"), "h70": (MOT2, "p4"),
    "h13": (BK2[2], "p1"), "h9": (BK2[1], "p1"), "h20": (MOT2_2, "p5"), "h18": (MOT2_2, "p6"),
}, joinOrder=2, hover=mv.plate_hover())
PL15S = s15.recv("27프레임", rot_y(90), {"h2": (BK1[0], "p2"), "h14": (BK2[0], "p1")}, joinOrder=2, hover=mv.plate_hover())
A.steps[14].cam = (-0.77, 1.26, False, None, None, None); A.steps[14].camSrc = "fit"   # 15_axes.json axes_fit(15_P 5×5 오차 1.65px, 칸 +X 줄 +Z)

# ── 16 ── 교재 86쪽 16: 양쪽 몸체 앞쪽 끝 블록(x=70) 끝면 아래 두 구멍에 리벳 2개씩, 27프레임(칸7×줄2)을 세워 양 끝 칸(1·7) 구멍 4개로 받는다.
#   책 16(앞 +X 쪽에서 봄): 왼쪽 = 첫 몸체(+Z), 오른쪽 = 둘째 몸체(-Z). 판 칸1 = 왼쪽(+Z), 칸7 = 오른쪽(-Z), 줄1 = 위. 27프레임 id=(칸-1)*2+줄 → 링 = h1·h2(칸1)·h13·h14(칸7).
#   블록 구멍(3단블록 x방향 관통): 첫 몸체 h1=y25·h2=y15·h3=y5, 둘째 몸체(거울) h1=y5·h2=y15·h3=y25. 리벳은 아래 두 구멍(y15·y5), 맨 위 구멍은 비어 있다(책 확대).
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 양쪽 몸체 앞면에 리벳을 두 개씩 꽂고, 27프레임을 세워서 그 리벳에 끼워요.\n▣ 사용 부품: 27프레임 1, 리벳 4"
R_RV16 = np.array([[0.0, 1, 0], [1, 0, 0], [0, 0, -1]])   # 리벳 로컬 y → +X(앞쪽)
RV16 = (mv.rivets(s16, BK1[2], ["h2", "h3"], R=R_RV16)
        + mv.rivets(s16, BK2[2], ["h2", "h1"], R=R_RV16))   # 둘째 몸체는 뒤집혀 있어 같은 높이가 h2·h1
R16 = np.array([[0.0, 1, 0], [0, 0, -1], [-1, 0, 0]])   # 판 칸 → -Z, 홀면 → +X, 줄 → -Y
PL16 = mv.plate_on_rivets(s16, "27프레임", R16, RV16, ["h1", "h2", "h13", "h14"], dir=[1, 0, 0])   # 위 리벳(y15) → 줄1, 아래(y5) → 줄2
A.steps[15].cam = (2.03, 1.23, False, None, None, None); A.steps[15].camSrc = "fit"   # 16_axes.json axes_fit(16_P 7×2 오차 1.27px, 칸 -Z 줄 -Y, +X 앞쪽에서 본다)

# ── 17 ── 교재 86쪽 17: 713 위 판 앞 끝(+X)에 리벳 4개를 꽂고 29프레임(칸9×줄2)을 폭 방향(Z)으로 얹는다.
#   책 링 4개 = 29프레임 칸2·줄2(h4)·칸3·줄1(h5)·칸7·줄1(h13)·칸8·줄2(h16) — 두 쌍이 서로 직각인 대각. 713 판(id=(줄-1)*13+칸)은
#   h12(칸12·줄1)·h26(칸13·줄2)·h78(칸13·줄6)·h90(칸12·줄7). 판에 비친 블록 돌기 h91·h13 까지 6점 카메라 풀이 0.47px.
s17 = SKEL[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 위 판 앞쪽에 리벳 네 개를 꽂고, 29프레임을 가로로 얹어 리벳을 받아요.\n▣ 사용 부품: 29프레임 1, 리벳 4"
RV17 = mv.rivets(s17, PL15, ["h12", "h26", "h78", "h90"])
PL17 = mv.plate_on_rivets(s17, "29프레임", rot_y(-90), RV17, ["h4", "h5", "h13", "h16"])
A.steps[16].cam = (2.51, 0.72, False, None, None, None); A.steps[16].camSrc = "fit"   # 17_axes.json mkfit3d(713 판 6점 0.47px, +X 앞·-Z 쪽에서 위로)

# ── 18 ── 교재 86쪽 18 (새 창고, 두 벌): 29프레임(칸9×줄2) 두 장을 바닥에 눕혀 나란히 놓고, 판마다 양 끝 칸(1·9) 위에 2단블록을 얹는다.
#   책 링 벌마다 4 = 양 끝 칸의 줄1·줄2 구멍(블록 아래 돌기 p5·p6). 블록: 갈라진 돌기 위, 긴 쪽이 판 폭 방향(끝 돌기 p1·p2 가 ∓Z), 옆 구멍 면이 판 긴 방향(±X).
#   두 판 중심 간격 60 = composefit(격자 18점 + 둘째 판 링 4점, 평균 0.66px) z −58.0 → 10mm 피치로 −60.
s18 = SKEL[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] 29프레임 두 장을 나란히 놓고, 판마다 양 끝에 블록을 하나씩 세워요. 같은 모양 두 벌이에요.\n▣ 사용 부품: 29프레임 2, 2단블록 4"
R_B18 = orient("2단블록", {"돌기면 +z": "위", "홀면 +y": "-X"})
PL18 = [s18.place("29프레임", np.eye(3), (0.0, float(_foot1("29프레임", np.eye(3))[1]), 0.0))]   # 새 창고의 첫 부품
PL18.append(s18.place_next("29프레임", np.eye(3), "h1", PL18[0], "h1", (0.0, 0, -60.0)))
BK18 = []
for _pl in PL18:
    for _c in (1, 9):   # 양 끝 칸, 줄1·줄2 (29프레임 구멍 id = 2(칸-1)+줄)
        BK18.append(mv.pegs_into(s18, "2단블록", R_B18, _pl,
                                 ["h%d" % (2 * (_c - 1) + 1), "h%d" % (2 * (_c - 1) + 2)], pegs=["p5", "p6"]))
for _b in BK18: _b.extra["hover"] = round(mv._len_along(_b, np.array(_b.extra["dir"], float)) + 20.0, 1)   # 띄움 = 블록 자기 길이 + 20(G1c, 6번과 같음)
A.steps[17].cam = (-0.96, 0.55, False, None, None, None); A.steps[17].camSrc = "fit"   # 18_axes.json (18_P holefit 0.42px)

# ── 19 ── 교재 86쪽 19: 18번 두 벌을 세워 713 위 판 양쪽 가장자리에 붙인다. 두 벽은 반대 회전, 블록은 안쪽 면.
#   책 링 6 = 벽 4(뒤끝 27프레임 h1·h13 = x -70, 713 판 h7·h85 = x 10 · 벽 사이 60mm = 판 바깥 두 줄) + 앞쪽 왼편에 따로 뜬 3단블록 2(713 h37·h63 = x 50, 가운데 h50 은 6번처럼 링 없음).
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 18번에서 만든 두 벌을 세워서 차체 위 판 양쪽에 붙여요. 블록이 아래로 와요. 앞쪽에는 블록 하나를 눕혀 붙여요.\n▣ 사용 부품: 3단블록 1"
for _k, (_R19, _pid19, _hid19) in enumerate([(rot_x(-90), "p1", "h1"), (rot_x(90), "p2", "h13")]):
    _g19 = Group("18번 묶음", [PL18[_k]] + BK18[2 * _k:2 * _k + 2]); _pv19 = _g19.center(); _bk19 = BK18[2 * _k]
    _tmp19 = Part(_bk19.n, _R19 @ _bk19.R, _R19 @ (_bk19.p - _pv19) + _pv19, s19, {})
    _sh19 = merge_shift(_tmp19, _pid19, PL15S, _hid19)
    s19.move_made(_g19, _R19, pivot=tuple(float(v) for v in _pv19), shift=tuple(float(v) for v in _sh19),
                  dir=[0, 1, 0], hover=mv.plate_hover(), group="19set%d" % _k, marks="auto", recv=[PL15, PL15S])
for _q in PL18 + BK18: _q.extra["settleOrder"] = 2   # 옮겨 붙는 묶음: 받는 판(joinOrder 2)보다 낮으면 화면이 판을 "움직이는 쪽"으로 봐 화살표가 거꾸로 그려진다(mateGuides)
BK19 = mv.pegs_into(s19, "3단블록", R_B1, PL15, ["h37", "h50", "h63"], pegs=["p7", "p6", "p8"], hover=mv.plate_hover(), joinOrder=2)   # 긴 쪽 Z, 아래 돌기 3개
BK19.extra["skipMates"] = ["3단블록.p6"]
A.steps[18].cam = (2.63, 0.86, False, None, None, None); A.steps[18].camSrc = "fit"   # 19_axes.json mkfit3d(19_U: 713 판 구멍 11점 평균 1.89px)

# ── 20 ── 교재 86쪽 20 (새 창고, 집게 베이스): 아래 회색 판 위에 검은 판을 얹고 리벳 2(그림에 (2) 표기)로 잇는다.
#   책 링: 리벳 2 = 흰 판(9칸×5줄) 칸1·칸9 줄2(줄1 = 먼 쪽 -Z) · 검은 판(9칸×3줄) 칸1·칸9 줄2(가운데 줄). 리벳 간격 80. 검은 판은 흰 판 줄1~3 을 덮는다(21번 책에서 흰 판이 앞쪽으로 2줄 남음).
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] 아래 흰 판(59프레임)에 긴 쪽 양 끝에 리벳 두 개를 꽂고, 검은 판(39프레임)을 위에 얹어 리벳을 받아요. 집게 베이스예요.\n▣ 사용 부품: 59프레임 1, 39프레임 1, 리벳 2"
BASE20 = s20.place("59프레임", np.eye(3), (0.0, float(_foot1("59프레임", np.eye(3))[1]), 0.0))   # 아래 흰 판 9칸×5줄, 새 창고의 첫 부품
RV20 = mv.rivets(s20, BASE20, [(1, 2), (9, 2)])
TOP20 = mv.plate_on_rivets(s20, "39프레임", np.eye(3), RV20, [(1, 2), (9, 2)])   # 위 검은 판 9칸×3줄, 화살표는 아래로
A.steps[19].cam = (-0.99, 0.79, False, None, None, None); A.steps[19].camSrc = "fit"   # 20_axes.json (20_P 45점 1.06px)

# ── frag21_24.py (꼬미 조각 합침) ──
# ── 21~24 조각 ── 부모가 gripper.py 에 합친다. 앞 변수 BASE20(집게 베이스, 20번 윗판으로 추정 ⚠)과
#   SKEL, _foot1, R_B1 을 쓴다고 가정한다. 축 가정: 베이스 긴 쪽 X, 폭 Z, 홀면 위(+Y).
#   ⚠ 준비 기록·USED 와 그림이 다르다: 21 윗판은 27프레임이 아니라 큰 판(713프레임 추정),
#     22 블록은 4개가 아니라 2개, 23 은 새 39프레임이 아니라 22번 묶음을 세워 합치는 단계로 읽었다.

# ── 21 ── 교재 87쪽 21: 검은 39프레임 앞 줄(칸2·칸8 줄3)에 새 리벳 2개를 꽂고(초록 링), 713프레임을 베이스와 직각(긴 쪽 Z)으로
#   위에서 받는다 — 713 앞 짧은 변(7칸)의 양 모서리 h1·h79 ↔ 리벳. 12볼트는 713 가운데(h42) → 39(칸5·줄1) → 59(h21)를 지나 아래 너트로.
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 21] 검은 판 앞 줄에 리벳 두 개를 꽂고, 큰 판을 베이스와 직각으로 얹어요. 가운데 구멍은 12볼트를 위에서 넣어 아래에서 너트로 조여요.\n▣ 사용 부품: 713프레임 1, 리벳 2, 12볼트 1, 큐보너트 1"
R21 = np.array([[0.0, 0, 1], [0, 1, 0], [-1, 0, 0]])   # 판 칸 방향(로컬 x) → -Z, 줄 방향(로컬 z) → +X, 홀면 위
RV21 = mv.rivets(s21, TOP20, ["h6", "h24"])   # 39프레임 칸2·줄3, 칸8·줄3
PL21 = mv.plate_on_rivets(s21, "713프레임", R21, RV21, ["h1", "h79"])
BT21 = s21.attach("12볼트", np.eye(3), {"p1": (PL21, "h42")}, dir=[0, 1, 0], joinOrder=3)
BT21.extra["pegDepth"] = BT21.conn["pegs"][0]["len"]
BT21.extra["hover"] = round(mv.plate_hover() + mv._len_along(BT21, np.array([0.0, 1, 0])) + mv.hovercheck.MIN_GAP, 1)   # 뜬 713 바깥
NT21 = s21.attach("너트", np.eye(3), {"p1": (BASE20, "h21")}, dir=[0, -1, 0], joinOrder=3)   # 59프레임 아래에서
NT21.extra["hover"] = round(2 * mv.plate_hover(), 1)   # 책처럼 흰 판 앞 가장자리 밖 아래로 보이게(리벳 판 띄움의 2배)
A.steps[20].cam = (-0.59, 0.97, False, None, None, None); A.steps[20].camSrc = "fit"   # 21_axes.json

# ── 22 ── 교재 87쪽 22 (새 묶음): 37프레임(칸7×줄3)을 바닥에 홀면 위로 놓고, 3단블록 2개를 칸2·칸6 에 폭 방향(줄1~3)으로
#   위에서 내려 끼운다. 책 링 4 = 블록마다 바깥 두 줄(줄1·줄3), 가운데 돌기는 링 없음.
s22 = SKEL[21]; s22.kw.pop("noPart", None)
s22.note = "[교재 22] 37프레임 위에 3단블록 두 개를 폭 방향으로 세워요. 블록 아래 돌기가 판 구멍에 들어가요.\n▣ 사용 부품: 37프레임 1, 3단블록 2"
PL22 = s22.place("37프레임", np.eye(3), (0.0, float(_foot1("37프레임", np.eye(3))[1]), 0.0))   # 새 묶음의 첫 부품, 바닥에 닿게
BK22 = []
for _c in (2, 6):
    _b = mv.pegs_into(s22, "3단블록", orient("3단블록", {"돌기면 +z": "위", "홀면 +y": "-X"}), PL22,
                      ["h%d" % (3 * (_c - 1) + _r) for _r in (1, 2, 3)], pegs=["p7", "p6", "p8"])
    _b.extra["skipMates"] = ["3단블록.p6"]   # 책 링 없는 가운데 돌기
    _b.extra["hover"] = round(mv._len_along(_b, np.array(_b.extra["dir"], float)) + 20.0, 1)   # 띄움 = 블록 자기 길이 + 20(G1c, 6·18번과 같음)
    BK22.append(_b)
for _q in [PL22] + BK22: _q.extra["settleOrder"] = 2   # 23번에서 옮겨 붙는 묶음(19번과 같음)
A.steps[21].cam = (-0.63, 0.72, False, None, None, None); A.steps[21].camSrc = "fit"   # 22_axes.json (22_P holefit 0.71px)

# ── 23 ── 교재 87쪽 23 (합치기: 22번 묶음 → 21번 베이스): 묶음을 판 긴 쪽(X) 둘레로 세워
#   37프레임이 벽이 되고 블록이 앞면(+Z)에 온다. 블록 아래 끝 돌기(p2로 추정) 둘이
#   큰 판(PL21) 구멍 둘(초록 링)에 꽂히고, 위 끝 돌기(p1)는 24번 판 자리로 비워 둔다.
#   책 23: 볼트 머리(h42)가 링 두 곳의 정확히 가운데 → 링 = h42 와 같은 칸(3), 양옆 줄 2·6 = h16·h68.
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 22번에서 만든 묶음을 세워서 큰 판 위에 붙여요. 블록 아래 끝 돌기 둘이 판 구멍 둘에 들어가요.\n▣ 사용 부품: 없음(합치는 단계)"
R23 = np.array([[1.0, 0, 0], [0, 0, -1], [0, 1, 0]])   # 판 칸 방향 X 그대로, 홀면(+Y) → 앞(+Z), 블록 긴 축(Z) → 세로. p2 쪽이 아래로 감 (추정)
_g23 = Group("22번 묶음", [PL22] + BK22); _pv23 = _g23.center()
_tmp23 = Part(BK22[0].n, R23 @ BK22[0].R, R23 @ (BK22[0].p - _pv23) + _pv23, s23, {})
_sh23 = merge_shift(_tmp23, "p2", PL21, "h16")   # -X 블록 p2 → h16(칸3·줄2), +X 블록 p2 → h68(칸3·줄6, 40mm 옆)
s23.move_made(_g23, R23, pivot=tuple(float(v) for v in _pv23), shift=tuple(float(v) for v in _sh23),
              dir=[0, 1, 0], hover=mv.plate_hover(), group="23set", marks="auto")
A.steps[22].cam = (-0.49, 0.71, False, [(176.0, 0.0, 0.0)], None, None); A.steps[22].camSrc = "fit"   # 23_axes.json (23_P 0.36px)

# ── 24 ── 교재 87쪽 24: 27프레임(칸7×줄2)을 눕혀 블록 위 끝 돌기 둘 위에 얹는다.
#   책 24 를 24_P 카메라로 되짚은 값: 왼쪽 끝 x=-35·오른쪽 끝 x=+35(블록 중심 기준) = 7칸, 링 = 칸2·칸6 의 먼 줄 → h3·h11.
#   (초안의 29프레임은 왼쪽 끝이 맞지 않음. 27프레임 LIST 3 = 15·16·24번)
s24 = SKEL[23]; s24.kw.pop("noPart", None)
s24.note = "[교재 24] 판을 블록 위 끝 돌기 둘 위에 얹어요.\n▣ 사용 부품: 27프레임 1"
PL24 = s24.recv("27프레임", np.eye(3), {"h3": (BK22[0], "p1"), "h11": (BK22[1], "p1")},
                joinOrder=1, hover=mv.plate_hover())
A.steps[23].cam = (-0.48, 0.75, False, [(176.0, 0.0, 0.0)], None, None); A.steps[23].camSrc = "fit"   # 24_axes.json (24_P 0.53px)

# ── frag25_28.py (꼬미 조각 합침) ──
# ── 25 ── 교재 87쪽 25 (별도 장면, 영점 조절): 메인보드(왼쪽, 윗면 위·OUT 단자 먼 쪽)와
#   서보모터(오른쪽, 눕혀서 출력축·MS-800 글자 면 위, 케이블 먼 쪽)를 나란히 보여 준다.
#   책 문구: "- 메인보드 OUT3에 서보모터를 연결한 다음 전원켜기 / - 영점 조절이 끝나면 메인보드와 분리한 다음 조립 진행"
#   결합은 없고 케이블은 3D로 그리지 않는다(bighand 1번과 같은 장면·계산).
#   ⚠ 메인보드는 26번부터 그림에 없고 39번에서 다시 붙는다 — hideMade(26~38번 숨김)는 부모가 창고정리에서 넣어야 한다.
s25 = SKEL[24]; s25.kw.pop("noPart", None)
s25.note = "[교재 25] 메인보드 OUT3에 서보모터를 연결한 다음 전원을 켜서 영점을 맞춰요. 영점 조절이 끝나면 메인보드와 분리한 다음 조립을 진행해요. (메인보드 옆에 서보모터를 나란히 보여 줘요. 케이블은 3D로 그리지 않아요.)\n▣ 사용 부품: 서보모터 1, 메인보드 1"
R_SV25 = np.diag([-1.0, 1.0, -1.0])   # 눕힌 서보: 출력축·글자 면 위(+y), 케이블(모델 +z) 먼 쪽(−Z) — bighand 1번 R_SV와 같다
SV25 = s25.place("서보모터", R_SV25, (0.0, float(_foot1("서보모터", R_SV25)[1]), 0.0))   # 별도 장면의 첫 부품 — 바닥에 닿게
s25.kw["guideOnly"] = True   # 결합 없는 안내 그림(영점 조절)
SV25.extra["loose"] = True   # 아직 아무것에도 끼우지 않음(26번에서 베이스 아래에 붙인다)
_fm25 = _foot1("메인보드", np.eye(3)); _fs25 = _foot1("서보모터", R_SV25)
MB25 = s25.place("메인보드", np.eye(3), (-float(_fm25[0] + _fs25[0]) - 40.0, float(_fm25[1]), 0.0))   # 서보 왼쪽에 상자 폭 + 간격 40
MB25.extra["loose"] = True   # 영점 조절 뒤 분리 — 26~38번 숨기고 39번에서 같은 보드를 다시 붙인다
for _k in range(26, 39):
    SKEL[_k - 1].kw.setdefault("hideMade", {})["25:%d" % s25.parts.index(MB25)] = True
A.steps[24].cam = (0.0, 0.38, False, None, None, None); A.steps[24].camSrc = "eye"   # 책 25: 정면·거의 위(윤곽 모서리 PnP 시선각 θ-0.04 φ0.38)

# ── 26 ── 교재 87쪽 26 (24 뒤집기, 분홍 화살표): 20~24번 집게 베이스 묶음을 뒤집어 흰 판(BASE20)이 위로 오게 하고, 서보모터를 판 아래에 붙인다.
#   책 26_P(9칸×5줄, 45점 0.68px): 뒤집은 뒤 칸은 +X, 줄은 +Z. 리벳이 칸1줄2·칸2줄3 에 비쳐 뒤집기 축은 Z(칸 방향이 거꾸로, 줄은 그대로).
#   링 = 가까운 쪽 끝 줄(줄5)의 칸3·4·5 (초록·노랑·초록) ← 서보 뒤 돌기 p4·p3·p2(케이블 쪽 p2 가 +X). 노랑(p3 자리)은 서보고정볼트가 위에서 내려와 s2 에 조인다.
s26 = SKEL[25]; s26.kw.pop("noPart", None)
s26.note = "[교재 26] 24번까지 만든 묶음을 뒤집어요(24 뒤집기). 서보모터를 판 아래에 대고, 서보고정볼트를 판 위 가운데 구멍으로 넣어 서보모터에 조여요.\n▣ 사용 부품: 서보고정볼트 1"
_g26 = Group("24번 묶음", [q for q in A.parts if q.step.index in (20, 21, 22, 23, 24)])
_pv26 = _g26.center()
s26.move_made(_g26, np.diag([-1.0, -1.0, 1.0]), pivot=tuple(float(v) for v in _pv26),
              dir=[0, 1, 0], hover=0.01, group="26번 조립 뒤집기", noGuide=True)
s26.kw["bookMark"] = {"type": "flip", "label": "24 뒤집기"}   # 책 분홍 화살표 표시 — 배지·뒤집기 애니메이션
R_SV26 = np.array([[0.0, 0, 1], [0, -1, 0], [1, 0, 0]])   # 뒤 돌기(-y)가 위, 케이블(모델 +z) 쪽이 +X — 출력축은 아래
_tmp26 = Part(SV25.n, R_SV26, SV25.p, s26, {})
_sh26 = merge_shift(_tmp26, "p2", BASE20, "h25")   # p2 → 칸5·줄5, p3·p4 는 10mm 씩 -X (칸4·3)
s26.move_made(Group("서보모터", [SV25]), R_SV26 @ SV25.R.T, pivot=tuple(float(v) for v in SV25.p),
              shift=tuple(float(v) for v in _sh26), dir=[0, -1, 0], hover=mv.plate_hover(), group="26servo", marks="auto")
BT26 = s26.attach("서보고정볼트", np.eye(3), {"p1": (BASE20, "h30")}, dir=[0, 1, 0], joinOrder=2)   # 칸4·줄5 = p3 자리
A.steps[25].cam = (-0.81, 0.83, False, None, None, None); A.steps[25].camSrc = "fit"   # 26_axes.json (26_P 45점 0.68px)

# ── 27 ── 교재 88쪽 27: 뒤집힌 베이스 흰 판 위에 리벳 2개를 꽂고, 115프레임 2개(집게 팔)를 나란히 얹는다.
#   책 링: 초록 2 = 팔 끝 구멍 2개, 리벳(2) 표기. 팔은 판을 가로질러 앞쪽으로 길게 뻗고, 서보는 판 아래 그대로다.
#   책 27_P(8열까지 잡은 격자 1.36px, 판은 9칸): 새 리벳 = 먼 쪽 끝 줄(z -20)의 책 칸2·칸8(20번 리벳이 책 칸1·9 줄2에 비치는 것과 같은 자), 60mm 간격.
#   판 자체 구멍 이름으로는 (열8·줄1)=h36 (세계 x -30), (열2·줄1)=h6 (x +30). 팔은 +Z(앞)로 뻗고 끝 구멍 h1(-70, 긴 축 -끝)이 리벳 위 돌기를 받는다.
s27 = SKEL[26]; s27.kw.pop("noPart", None)
s27.note = "[교재 27] 판 위에 리벳 두 개를 꽂고, 115프레임 두 개를 나란히 얹어 끝 구멍으로 리벳을 받아요. 두 팔이 앞쪽으로 길게 뻗어요.\n▣ 사용 부품: 115프레임 2, 리벳 2"
RV27 = mv.rivets(s27, BASE20, [(8, 1), (2, 1)], face="-y", hostPose=True)   # 뒤집힌 판이라 위에서 꽂는 면 = 홀면 -y
R_FR27 = rot_y(-90)   # 프레임 로컬 x(길이) → +Z
FR27 = [mv.plate_on_rivets(s27, "115프레임", R_FR27, [_r], ["h1"]) for _r in RV27]
A.steps[26].cam = (-0.75, 0.74, False, [(235.0, 0.0, 0.0)], None, None); A.steps[26].camSrc = "fit"   # 27_axes.json (27_P 40점 1.36px)

# ── 28 ── 교재 88쪽 28 (새 묶음 두 벌): 벌마다 검은 25프레임(칸5×줄2)을 바닥에 홀면 위로 놓고,
#   2단블록 4개를 위에서 내려 끼운다. 책 링 벌마다 초록 8 = 칸1·2와 칸4·5의 줄1·줄2(가운데 칸3 비움).
#   블록마다 아래 돌기 p6·p5(간격 10mm)가 이웃한 두 칸 구멍에 들어가고, 윗돌기 p3·p4 는 위를 본다. 블록은 결합 전(떠 있음·화살표).
s28 = SKEL[27]; s28.kw.pop("noPart", None)
s28.note = "[교재 28] 검은 25프레임 위에 2단블록 네 개를 내려 끼워요. 블록마다 아래 돌기 둘이 판 구멍 둘(이웃한 두 칸)에 들어가고, 가운데 칸은 비어요. 같은 모양을 두 벌 만들어요.\n▣ 사용 부품: 25프레임 2, 2단블록 8"
R_PL28 = rot_y(90)   # 판 로컬 x(칸) → −Z, 로컬 z(줄) → +X, 홀면 위(bighand 5번 R_PL5와 같다)
R_B28 = orient("2단블록", {"돌기면 +z": "위", "홀면 +y": "-X"})   # 윗돌기 위, 긴 축은 판 긴 쪽 (2단블록: 윗돌기 p3·p4, 아래 돌기 p5·p6)
PL28 = [s28.place("25프레임", R_PL28, (0.0, float(_foot1("25프레임", R_PL28)[1]), 0.0))]   # 새 묶음의 첫 부품(바닥에 닿게)
PL28.append(s28.place_next("25프레임", R_PL28, "h1", PL28[0], "h1", (-50.0, 0, 0)))   # 둘째 벌 = 첫 벌 옆(−X)으로 판 폭 20 + 간격 30
BK28 = []
for _pl in PL28:
    for _r in (1, 2):
        for _c1, _c2 in ((1, 2), (4, 5)):
            BK28.append(mv.pegs_into(s28, "2단블록", R_B28, _pl,
                                     ["h%d" % (2 * (_c1 - 1) + _r), "h%d" % (2 * (_c2 - 1) + _r)],
                                     pegs=["p6", "p5"], hover=mv.plate_hover()))   # 아래 돌기 p6·p5 간격 10mm, 판 칸 방향과 같은 순서. 띄움 = 19번 블록과 같은 계산값(책처럼 판 구멍이 보이게)
for _q in PL28: _q.extra["seated"] = True; _q.extra.update({"moveGuide": True, "noGuide": True})   # 30번에서 move_made로 옮긴다
A.steps[27].cam = (0.68, 0.54, False, None, None, None); A.steps[27].camSrc = "fit"   # 28_axes.json (28_P 10점 0.52px, 칸 -Z 줄 +X)

# ── frag29_32.py (꼬미 조각 합침) ──
# ── 조각 29~32 ── 부모가 gripper.py 에 합친다. 앞 조각 변수 가정(⚠ 부모 확인):
#   FR27 = 27번 115프레임 팔 2개(list), PL28 = 28번 25프레임 아래 판 2장(list),
#   BK28 = 28번 블록 8개(list, 벌마다 4개·bighand 5번 순서: 줄1 칸1·2 / 칸4·5, 줄2 칸1·2 / 칸4·5),
#   BODY27 = 27번까지의 집게 베이스 몸체 대표 부품(32번 리벳 호스트용).
#   ⚠ 위 변수 이름·BK28 순서가 앞 조각과 다르면 부모가 맞춘다.

# ── 29 ── 교재 88쪽 29: 28번 두 벌 위에 25프레임 한 장씩 덮는다. 판 구멍 8개(칸1·2·4·5 × 줄1·2,
#   가운데 칸3 비움)가 블록 윗돌기 8개를 받는다. 아래 판과 칸·줄이 겹친다(bighand 6번과 같은 모양).
#   책 링: 벌마다 판 쪽 8 + 블록 윗돌기 쪽 8. 판은 결합 전(블록 위에 떠 있고 세로 화살표 8개). 블록은 2단블록(윗돌기 p3·p4).
s29 = SKEL[28]; s29.kw.pop("noPart", None)
s29.note = "[교재 29] 검은 25프레임을 블록 위에서 덮어요. 블록 윗돌기 여덟 개가 판 구멍 여덟 개(칸1·2·4·5, 가운데 칸 비움)로 들어가요. 두 벌 모두 같게 해요.\n▣ 사용 부품: 25프레임 2"
PT29 = []
for _k in range(2):
    _lk29 = {}
    for _r in (1, 2):
        for _j, (_c1, _c2) in enumerate(((1, 2), (4, 5))):
            _b29 = BK28[_k * 4 + (_r - 1) * 2 + _j]
            _lk29["h%d" % (2 * (_c1 - 1) + _r)] = (_b29, "p3")
            _lk29["h%d" % (2 * (_c2 - 1) + _r)] = (_b29, "p4")
    PT29.append(s29.recv("25프레임", PL28[_k].R, _lk29, hover=mv.plate_hover()))
for _q in PL28: _q.extra["seated"] = True; _q.extra.update({"moveGuide": True, "noGuide": True})   # 바닥판은 꽂힌 채(30번에서 move_made 로 옮긴다). 윗판 PT29 는 29번에서 결합 전이라 붙이지 않는다
A.steps[28].cam = (0.82, 0.82, False, None, None, None); A.steps[28].camSrc = "fit"   # 29_axes.json (29_P 10점 0.53px, 칸 -Z 줄 +X)

# ── 30 ── 교재 88쪽 30 (합치기, 책 문구 "27 뒤집기" 분홍 화살표): 27번 묶음을 뒤집어 서보가 위로 오게 하고,
#   28~29번 두 벌을 세워(판 긴 쪽이 세로) 아래 끝 블록의 옆돌기 둘이 115프레임 팔 구멍 둘에 하나씩 꽂힌다.
#   책 링: 팔마다 이웃한 구멍 2개 = 팔 끝(+Z, h15)에서 링 뒤로 6칸 남음 → h8·h9. 31번 그림처럼 판 폭(2줄)이 팔 방향,
#   판 긴 쪽이 세로, 블록 옆구멍 면이 팔 끝을 본다. 긴 끝의 끝 돌기(z=-15 쪽 블록의 p1)가 아래로 간다.
s30 = SKEL[29]; s30.kw.pop("noPart", None)
s30.note = "[교재 30] 27 뒤집기 — 27번에서 만든 묶음을 뒤집어요(서보모터가 위로 와요). 29번에서 만든 세트 둘을 세워서, 아래 끝 블록 둘의 끝 돌기를 115프레임 팔의 이웃한 구멍 둘에 하나씩 꽂아요.\n▣ 사용 부품: 없음(합치는 단계)"
s30.kw["bookMark"] = {"type": "flip", "label": "27 뒤집기"}   # 책 분홍 화살표 "27 뒤집기"
_g30f = Group("27번 묶음", [q for q in A.parts if q.step.index in (20, 21, 22, 23, 24, 26, 27)] + [SV25])
_pv30f = _g30f.center()
s30.move_made(_g30f, np.diag([-1.0, -1.0, 1.0]), pivot=tuple(float(v) for v in _pv30f),
              dir=[0, 1, 0], hover=0.01, group="30번 조립 뒤집기", noGuide=True)   # 앞 A(-Z) 유지, 위아래 교체 — 서보 출력축이 위로
R30 = np.array([[0.0, 1, 0], [0, 0, 1], [1, 0, 0]])   # 판 긴 쪽 Z→위(Y), 판 폭 X→팔 방향(Z), 판 면 Y→옆(X)
for _k in range(2):
    _g30 = Group("29번 세트", [PL28[_k], PT29[_k]] + BK28[4 * _k:4 * _k + 4]); _pv30 = _g30.center()
    _end30 = BK28[4 * _k + 1]   # 아래 끝(z=-15 쪽) 줄1 블록 — 줄2 블록(+3)의 p1 은 h9 에 함께 들어간다
    _tmp30 = Part(_end30.n, R30 @ _end30.R, R30 @ (_end30.p - _pv30) + _pv30, s30, {})
    _sh30 = merge_shift(_tmp30, "p1", FR27[_k], "h8")   # 끝 돌기 p1 → 팔 h8 (줄2 블록 p1 → h9)
    s30.move_made(_g30, R30, pivot=tuple(float(v) for v in _pv30), shift=tuple(float(v) for v in _sh30),
                  dir=[0, 1, 0], hover=mv.plate_hover(), group="30set%d" % _k, marks="auto")
A.steps[29].cam = (-0.98, 0.80, False, None, None, None); A.steps[29].camSrc = "fit"   # 30_axes.json (30_P 팔 구멍 18점 1.13px)

# ── 31 ── 교재 88쪽 31: 빨간 15프레임 2장을 탑 팔 끝 쪽 면(블록 옆구멍 면, +Z) 앞에 세로로 세우고 리벳 4개로 잇는다.
#   탑마다 앞줄(z=60) 블록의 옆구멍 위(1번째)·아래(5번째, 간격 40)에 리벳을 꽂고, 15프레임 h5(위)·h1(아래)이 리벳 다른 끝을 받는다.
#   책 링: 탑 쪽 리벳 2개씩 + 빨간 프레임 구멍 2개씩, 화살표는 수평(팔 방향). 리벳 (4) 표기.
s31 = SKEL[30]; s31.kw.pop("noPart", None)
s31.note = "[교재 31] 탑의 팔 끝 쪽 면에 리벳을 위아래로 두 개씩 꽂고, 빨간 15프레임을 세로로 세워 양 끝 구멍으로 리벳을 받아요. 두 탑 모두 같게 해요.\n▣ 사용 부품: 15프레임 2, 리벳 4"
R_F31 = np.array([[0.0, 0, 1], [1, 0, 0], [0, 1, 0]])   # 프레임 긴 쪽 세로(로컬 x→위), 구멍 축 = 팔 방향
RV31, FR31 = [], []
for _k in range(2):
    _top31 = mv.rivets(s31, BK28[4 * _k + 2], ["h1"], R=rot_x(90))   # 위 앞 블록 옆구멍 1번째(높이 52.3)
    _bot31 = mv.rivets(s31, BK28[4 * _k + 3], ["h2"], R=rot_x(90))   # 아래 앞 블록 옆구멍 5번째(높이 12.3)
    RV31 += _top31 + _bot31
    FR31.append(s31.recv("15프레임", R_F31, {"h1": (_bot31[0], "p2"), "h5": (_top31[0], "p2")},
                         joinOrder=2, hover=mv.plate_hover()))
A.steps[30].cam = (-0.89, 0.91, False, None, None, None); A.steps[30].camSrc = "fit"   # 31_axes.json (31_T 탑 옆구멍·윗돌기·팔 구멍 14점 2.17px)

# ── 32 ── 교재 88쪽 32: 검은 29프레임(칸9×줄2) 2장을 좌우에 하나씩 팔 방향(+Z)으로 위에서 덮는다. 리벳 2(프레임마다 1).
#   리벳은 27프레임(24번, 윗면 y=57.3 = 탑 윗면과 같은 높이) 양 끝 칸의 줄1(z=-20) h1·h13. 프레임 뒤 끝 칸1 이 리벳, 칸8·칸9 가 탑 윗돌기(z=50·60).
#   책 링: 프레임마다 칸1 하나 + 칸8·칸9 둘(한 줄). 링이 있는 줄 = 탑·리벳 x, 다른 줄은 바깥(27프레임 끝보다 10mm 밖).
s32 = SKEL[31]; s32.kw.pop("noPart", None)
s32.note = "[교재 32] 리벳 두 개를 판 위에 꽂고, 검은 29프레임 두 장을 좌우에 하나씩 덮어요. 뒤쪽 끝 구멍은 리벳을, 앞쪽 끝 구멍 둘은 탑 위쪽 돌기 둘을 받아요.\n▣ 사용 부품: 29프레임 2, 리벳 2"
RV32 = mv.rivets(s32, PL24, ["h13", "h1"], hostPose=True)   # [0]=+X 쪽, [1]=-X 쪽
R32 = rot_y(-90)   # 프레임 로컬 x(칸) → +Z, 로컬 z(줄) → -X
PL32 = [s32.recv("29프레임", R32, {"h2": (RV32[0], "p2"), "h16": (BK28[0], "p2"), "h18": (BK28[2], "p2")},
                 joinOrder=2, hover=mv.plate_hover(), hostPose=True),
        s32.recv("29프레임", R32, {"h1": (RV32[1], "p2"), "h15": (BK28[4], "p2"), "h17": (BK28[6], "p2")},
                 joinOrder=2, hover=mv.plate_hover(), hostPose=True)]
A.steps[31].cam = (-0.98, 0.84, False, None, None, None); A.steps[31].camSrc = "fit"   # 32_axes.json (32_P 18점 1.61px)

# ── frag33_36.py (꼬미 조각 합침) ──
# ── 33~36 조각 ── 부모가 gripper.py 에 합친다. SKEL·USED·_foot1·R_B1 은 앞부분에 있다고 가정한다.
# ⚠ 앞 번호 변수명 가정: 27번 115프레임 둘 = FR27(리스트), 25번 서보모터 = SV25. 합칠 때 실제 이름으로 맞춘다.

# ── 33 ── 교재 89쪽 33 (새 창고 4, 집게 끝 두 벌): 벌마다 35프레임(칸5×줄3)을 홀면 위로 바닥에 놓고,
#   3단블록 둘을 양 끝 칸(칸1·칸5)에 올린다. 블록 긴 축 = 판 줄 방향, 돌기면 위, 아래 돌기 p7·p6·p8 이 줄1~3 구멍으로.
#   책 링 4/벌 = 판 네 모서리 구멍(cellmap: 33_P·33_U 모두 칸1·5 × 줄1·3) — 가운데 줄2 돌기 p6 는 링 없이 함께 들어간다. 블록은 떠 있고 화살표 4+4.
#   35프레임 구멍 id = 칸 열 우선(h1~h3 = 칸1 줄1~3). 둘째 판은 긴 축(+X)으로 75mm 옆(33_P 호모그래피로 둘째 판 칸1 = 첫 판 칸8.4, 줄 어긋남 0).
s33 = SKEL[32]; s33.kw.pop("noPart", None)
s33.note = "[교재 33] 35프레임 위 양 끝 칸에 3단블록을 하나씩 올려요. 블록 아래 돌기 셋이 판 구멍 셋으로 들어가요. 같은 모양을 두 벌 만들어요.\n▣ 사용 부품: 35프레임 2, 3단블록 4"
PL33, BK33 = [], []
for _k in range(2):
    if _k == 0: _pl = s33.place("35프레임", np.eye(3), (0.0, float(_foot1("35프레임", np.eye(3))[1]), 0.0))   # 새 창고의 첫 부품(바닥에 닿게)
    else: _pl = s33.place_next("35프레임", np.eye(3), "h8", PL33[0], "h8", (75.0, 0, 0))
    PL33.append(_pl)
    _bk = []
    for _c in (1, 5):
        _ids = ["h%d" % (3 * (_c - 1) + _r) for _r in (1, 2, 3)]
        _bk.append(mv.pegs_into(s33, "3단블록", R_B1, _pl, _ids, pegs=["p7", "p6", "p8"], hover=mv.plate_hover()))
    BK33.append(_bk)
for _q in [b for _l in BK33 for b in _l]: _q.extra["skipMates"] = ["3단블록.p6"]   # 책 링 없는 가운데 돌기
for _q in PL33: _q.extra["seated"] = True; _q.extra.update({"moveGuide": True, "noGuide": True})   # 34번에서 move_made 로 옮긴다
for _q in [b for _l in BK33 for b in _l]: _q.extra["moveGuide"] = True
A.steps[32].cam = (-0.35, 0.62, False, None, None, None); A.steps[32].camSrc = "fit"   # 33_axes.json (33_P 15점 0.76px, 칸 +X 줄 +Z)

# ── 34 ── 교재 89쪽 34 (합치기: 창고 4 의 33번 두 벌 → 집게 팔 끝): 벌마다 세워(판 긴 쪽 = 팔 방향 Z, 판이 세로 벽) 블록 끝 옆돌기 p1 둘을
#   115프레임 팔 구멍 h15(맨 끝)·h11(4칸 뒤)에 아래에서 위로 꽂는다. 두 벌은 거울 배치: 판이 바깥, 블록 윗돌기 3개가 안쪽(서로 마주 봄).
#   책 링 벌마다 2(팔 구멍) + 2(블록 끝 돌기), 화살표 4개(블록당 p1 하나).
s34 = SKEL[33]; s34.kw.pop("noPart", None)
s34.note = "[교재 34] 33번에서 만든 두 벌을 세워서, 블록 끝 돌기 둘을 115프레임 끝쪽 구멍 둘에 아래에서 꽂아요. 판은 바깥, 블록 윗돌기는 서로 마주 보게 해요.\n▣ 사용 부품: 없음(합치는 단계)"
_R34 = {1: np.array([[0.0, 1, 0], [0, 0, -1], [-1, 0, 0]]),   # 팔 -X(FR27[1]): 윗돌기(+Y) → +X(안쪽), 블록 p1(그룹 -Z) → 위, 판 칸(+X) → -Z
        0: np.array([[0.0, -1, 0], [0, 0, -1], [1, 0, 0]])}   # 팔 +X(FR27[0]): 윗돌기 → -X(안쪽), 판 칸(+X) → +Z
for _k, _a in ((0, 1), (1, 0)):   # 33번 왼쪽 벌 → 왼쪽 팔(-X, FR27[1]), 오른쪽 벌 → +X 팔(FR27[0])
    _R = _R34[_a]
    _g34 = Group("33번 묶음", [PL33[_k]] + BK33[_k]); _pv34 = _g34.center()
    _tip = BK33[_k][0 if _a == 1 else 1]   # 옮긴 뒤 z 가 큰(팔 끝 쪽) 블록
    _tmp34 = Part(_tip.n, _R @ _tip.R, _R @ (_tip.p - _pv34) + _pv34, s34, {})
    _sh34 = merge_shift(_tmp34, "p1", FR27[_a], "h15")
    s34.move_made(_g34, _R, pivot=tuple(float(v) for v in _pv34), shift=tuple(float(v) for v in _sh34),
                  dir=[0, -1, 0], hover=mv.plate_hover(), group="34set%d" % _k, marks="auto")
A.steps[33].cam = (-0.59, 0.92, False, None, None, None); A.steps[33].camSrc = "fit"   # 34_axes.json (34_P 25점 1.18px, 칸 +Z 줄 -X)

# ── 35 ── 교재 89쪽 35: 둥근서보혼을 서보모터 출력축 위에 끼운다. 책 문구: "홀의 위치가 12시, 3시, 6시, 9시 방향에 위치"
#   — 바깥 큰 구멍 4개가 십자(12·3·6·9시)에 오게 돌려서 끼운다. 책 링 2 = 서보혼 가운데 육각 구멍 + 서보 출력축.
s35 = SKEL[34]; s35.kw.pop("noPart", None)
s35.note = "[교재 35] 둥근서보혼을 서보모터 출력축 위에 끼워요. 홀의 위치가 12시, 3시, 6시, 9시 방향에 위치하게 돌려요.\n▣ 사용 부품: 둥근서보혼 1"
HORN35 = s35.recv("둥근서보혼", orient("둥근서보혼", {"홀면 +y": "아래"}), {"hex": (SV25, "p1")}, hostPose=True, hover=mv.plate_hover())   # bighand 15번 패턴: 육각 구멍 hex ← 출력축 p1
# ⚠ 서보 출력축이 위(+Y)를 본다는 가정(26번 뒤집기 뒤 자세) — 축 방향이 다르면 orient 를 맞춘다.
# ⚠ 큰 구멍 id 방향 추정(bighand 기준): h1·h3 = 3시·9시(±X), h2·h4 = 12시·6시(∓Z). 12·3·6·9시 배치가 되도록 36번에서 이 쌍을 쓴다.

A.steps[34].cam = (3.14, 0.75, False, None, None, None); A.steps[34].camSrc = "eye"   # 책 35: 정면(-Z 쪽, 아래 가로 막대)에서 내려다봄. 35_axes 는 롤 37°라 눈 카메라

# ── 36 ── 교재 89쪽 36: 서보혼 12시·6시 큰 구멍에 리벳 2를 꽂고, 빨간 15프레임(앞뒤 방향으로 눕힘)의 2번째·4번째
#   구멍(h2·h4)이 그 리벳 윗돌기를 받는다. 12볼트는 프레임 가운데 h3 → 서보혼 가운데 → 서보모터 s1 에 박힌다.
#   책 링: 프레임 h2·h4 초록 2(↔ 리벳 2), 프레임 h3·서보혼 가운데 노랑 2(볼트 한 줄). 리벳 (2)·"12볼트" 표기.
#   37번 그림에서 이 프레임이 앞뒤 방향이고 양 끝 리벳에 링크가 이어지므로, 리벳 쌍은 3·9시가 아닌 12·6시로 잡았다(bighand 16번의 90° 회전판).
s36 = SKEL[35]; s36.kw.pop("noPart", None)
s36.note = "[교재 36] 서보혼의 12시·6시 큰 구멍에 리벳 둘을 꽂고, 빨간 15프레임의 2번째·4번째 구멍으로 그 리벳을 받은 뒤, 12볼트를 가운데 구멍으로 넣어 서보혼을 지나 서보모터에 조여요.\n▣ 사용 부품: 15프레임 1, 12볼트 1, 리벳 2"
_hz36 = sorted(("h2", "h4"), key=lambda i: float(HORN35.hole(i)["pos"][2]))   # 12시·6시 큰 구멍을 -Z → +Z 순으로
RV36 = [s36.attach("리벳", np.eye(3), {"돌기면 -y 1": (HORN35, _h)}, rivet=True, hostPose=True) for _h in _hz36]
for _r in RV36: _r.extra["joinOrder"] = 1
FR36 = s36.recv("15프레임", rot_y(90), {"h2": (RV36[1], "p2"), "h4": (RV36[0], "p2")}, joinOrder=2, hover=mv.plate_hover(), hostPose=True)   # h2(+Z 쪽 구멍) ← +Z 쪽 리벳, h4 ← -Z 쪽 리벳 (간격 20)
BT36 = s36.attach("12볼트", np.eye(3), {"p1": (FR36, "h3")}, dir=[0, 1, 0], hostPose=True, joinOrder=3)   # 머리가 프레임 h3 윗면 → 서보혼 가운데 → 서보 s1 (한 줄 위)
BT36.extra["pegDepth"] = BT36.conn["pegs"][0]["len"]   # 볼트 끝까지가 결합 깊이(프레임 5 + 서보혼·서보)
BT36.extra["hover"] = mv.plate_hover() + BT36.conn["pegs"][0]["len"] + mv.hovercheck.MIN_GAP   # 떠 있는 판(plate_hover) 위로 나사 끝이 나오게 — 손값 아님

A.steps[35].cam = (-1.9, 0.55, False, None, None, None); A.steps[35].camSrc = "fit"   # 36_axes.json (36_P 20점 0.32px, 칸 +Z 줄 -X)

# ── frag37_40.py (꼬미 조각 합침) ──
# ── 조각 37~40 ── gripper.py 에 36번 뒤에 붙인다 (SKEL·USED·mv·np·Group·merge_shift/recv_shift 는 앞부분에서 온다)
# ⚠ 앞 조각 변수 이름 가정 — 합칠 때 실제 이름으로 바꾼다:
#   RV36 = 36번에서 빨간 15프레임 양 끝 구멍에 꽂은 리벳 2개 [왼쪽, 오른쪽] (36번 리벳 (2) 표기)
#   ARM37 = [(왼쪽 판, 구멍 id), (오른쪽 판, 구멍 id)] — 37번 새 리벳이 꽂히는 양쪽 검은 판과 그 구멍
#   DECK38 = 집게 상부의 큰 판(38번에서 차체 위로 내려앉는 판), CH_RV38 = 차체 윗판에 서 있는 리벳(38번 초록 링 자리)
#   위 이름·구멍 id 가 실제 앞 조각과 다르면 이 조각만으로는 실행이 안 된다. 부모가 합치며 맞춘다.

# ── 37 ── 교재 89쪽 37: 빨간 15프레임 링크 2장. 링크마다 한쪽 끝은 36번 15프레임 끝 구멍(h1 먼 쪽 / h5 가까운 쪽)의 새 리벳, 다른 끝은
#   바깥 29프레임 바깥 열 4번째 칸(z=20, +X h9 / -X h10)의 새 리벳. 리벳 4개(책 말풍선은 (2) 이지만 링 4곳 · LIST 남은 리벳 4).
#   책 37 그림의 29프레임 두 장은 앞쪽(+Z)으로 모여 있다 — 팔·탑·29프레임·집게 끝 한 벌이 뒤쪽 리벳(32번)을 축으로 안쪽으로 돈다.
#   각도는 손값이 아니라 "바깥 리벳 ↔ 15프레임 끝 구멍 = 링크 끝 구멍 간격(40mm)"에서 푼다(약 6.9°·8.4°). 37_W 카메라 맞춤이 평행일 때 7.6px → 0.97px 로 확인.
s37 = SKEL[36]; s37.kw.pop("noPart", None)
s37.note = "[교재 37] 양쪽 검은 29프레임과 빨간 15프레임 양 끝 구멍에 리벳을 꽂고, 빨간 15프레임 링크 두 장을 비스듬히 내려서 끼워요. 링크가 닿도록 양쪽 팔이 안쪽으로 모여요.\n▣ 사용 부품: 15프레임 2, 리벳 4"
_HID37 = ("h9", "h10"); _END37 = ("h1", "h5")   # 0 = +X 팔 ↔ 15프레임 먼 쪽 끝, 1 = -X 팔 ↔ 가까운 쪽 끝
_LEN37 = float(np.linalg.norm(FR36.hole("h1")["pos"] - FR36.hole("h5")["pos"]))   # 링크(15프레임) 끝 구멍 간격
for _k in range(2):
    _sg = 1 if _k == 0 else -1
    _piv = np.array(RV32[_k].p, float); _o = PL32[_k].hole(_HID37[_k])["pos"] - _piv; _e = FR36.hole(_END37[_k])["pos"] - _piv
    _lo, _hi = 0.0, 25.0   # 안쪽으로 도는 각(도) — 클수록 끝 구멍에 가까워진다
    for _ in range(40):
        _m = (_lo + _hi) / 2; _q = rot_y(-_sg * _m) @ _o
        if np.hypot(_q[0] - _e[0], _q[2] - _e[2]) > _LEN37: _lo = _m
        else: _hi = _m
    _jaw = [FR27[_k], PL28[_k], PT29[_k], PL32[_k], FR31[_k], PL33[1 - _k]] + BK28[4 * _k:4 * _k + 4] + RV31[2 * _k:2 * _k + 2] + BK33[1 - _k]
    s37.move_made(Group("집게 팔", _jaw), rot_y(-_sg * _lo), pivot=tuple(float(v) for v in _piv), dir=[0, 1, 0], hover=0.01, group="37jaw%d" % _k, noGuide=True)
RV37 = [mv.rivets(s37, PL32[_k], [_HID37[_k]], hostPose=True)[0] for _k in range(2)]
RV37F = mv.rivets(s37, FR36, list(_END37), hostPose=True)
LK37 = []
for _k in range(2):
    _a = RV37[_k]; _f = RV37F[_k]
    _d = _f.world("peg", [c for c in _f.conn["pegs"] if c["id"] == "p2"][0])["pos"] - _a.world("peg", [c for c in _a.conn["pegs"] if c["id"] == "p2"][0])["pos"]
    _d = np.array([_d[0], 0.0, _d[2]]); _d = _d / np.linalg.norm(_d)   # 링크 긴 쪽(로컬 +x: h1→h5)
    _Rl = np.column_stack([_d, [0.0, 1.0, 0.0], np.cross(_d, [0.0, 1.0, 0.0])])
    LK37.append(s37.recv("15프레임", _Rl, {"h1": (_a, "p2"), "h5": (_f, "p2")}, joinOrder=2, hover=mv.plate_hover(), hostPose=True))
A.steps[36].cam = (3.14, 0.60, False, None, None, None); A.steps[36].camSrc = "fit"   # 37_axes.json (37_W 15점 0.97px)

# ── 38 ── 교재 89쪽 38 (합치기: 집게 상부 → 차체): 20~37번에서 만든 집게 상부 전체를 들어 차체 위에 내려앉힌다.
#   책 링: 큰 판(713) 뒤쪽 네 곳 = 18번 2단블록 윗돌기 4개(80×60), 앞쪽 2곳 = 19번 3단블록 윗돌기. 팔 끝은 차체 앞(+X).
#   큰 판 열5·열13 × 줄1·7 = h5·h13·h83·h91 (39 책 그림에서 돌기 끝이 판 네 모서리에 보임). 59프레임 h18·h23·h28 이 3단블록 p5·p4·p3 를 받는다.
s38 = SKEL[37]; s38.kw.pop("noPart", None)
s38.note = "[교재 38] 집게 상부를 통째로 들어서 차체 위에 내려앉혀요. 큰 판 네 구멍은 벽 블록 돌기를, 앞쪽 구멍은 앞 블록 돌기를 받아요.\n▣ 사용 부품: 없음(합치는 단계)"
_up38 = [q for q in A.parts if 20 <= q.step.index <= 37 and q.n != "메인보드"]
_g38 = Group("집게 상부", _up38); _pv38 = _g38.center()
R38 = rot_y(90)   # 상부 팔(+Z) → 차체 앞(+X)
_tmp38 = Part(PL21.n, R38 @ PL21.R, R38 @ (PL21.p - _pv38) + _pv38, s38, {})
_sh38 = recv_shift(_tmp38, "h5", BK18[1], "p2")
s38.move_made(_g38, R38, pivot=tuple(float(v) for v in _pv38), shift=tuple(float(v) for v in _sh38),
              dir=[0, 1, 0], hover=mv.plate_hover(), group="38set", marks="auto", recv=[PL21, BASE20])
_m38 = s38.kw["moveMade"]["20:0"]; _m38["marks"] = [_m38["marks"][0], _m38["marks"][-1]]   # 59프레임 앞 링은 책이 바깥 2곳뿐(가운데 p4 제외)
A.steps[37].cam = (-2.51, 0.81, False, None, None, None); A.steps[37].camSrc = "eye"   # 38_axes.json axes_fit(38_P 24점 0.71px, 칸 -X 줄 -Z) — 롤 -13°라 눈 카메라(E11)

# ── 39 ── 교재 90쪽 39: 25번에서 영점 조절한 메인보드를 차체 뒤쪽 큰 판 위에 다시 붙인다. 노란 버튼은 뒤(-X), 단자는 집게 쪽.
#   책 링 2 = 큰 판 가운데 줄(줄4) 열9·열11(h48·h50) — 39 책 그림에서 판 네 모서리 돌기 끝 4점으로 평면 환산(x -30·-50).
s39 = SKEL[38]; s39.kw.pop("noPart", None)
s39.note = "[교재 39] 25번에서 영점을 맞춘 메인보드를 차체 뒤쪽 판 위에 내려앉혀요. 노란 버튼이 뒤쪽, 단자가 집게 쪽을 보게 해요.\n▣ 사용 부품: 없음(25번 메인보드 다시 붙이기)"
R_MB39 = rot_y(-90)   # 25번 자세(버튼 +Z)에서 버튼이 -X(뒤)를 보게
_tmp39 = Part(MB25.n, R_MB39, MB25.p, s39, {})
_sh39 = merge_shift(_tmp39, "p1", PL21, "h48")   # 아래 돌기 p1·p2(20mm) → h48·h50
s39.move_made(Group("메인보드", [MB25]), R_MB39 @ MB25.R.T, pivot=tuple(float(v) for v in MB25.p),
              shift=tuple(float(v) for v in _sh39), dir=[0, 1, 0], hover=mv.plate_hover(), group="39set", marks="auto")
A.steps[38].cam = (-2.97, 0.79, False, None, None, None); A.steps[38].camSrc = "fit"   # 39_axes.json (39_P 27점 0.72px, 칸 -X 줄 -Z)

# ── 40 ── 교재 90쪽 40 (연결 단계): 새 부품 없이 케이블만 연결한다. 3P 케이블은 3D 모델이 없어 그리지 않는다.
s40 = SKEL[39]
s40.kw["madeNoPart"] = True
s40.note = "[교재 40] 케이블을 연결해요. ※ 서보모터는 OUT3에 연결하고, 양쪽 모터의 흰 케이블은 메인보드 양옆 단자에 꽂아요.\n▣ 사용 부품: 없음(연결 단계)"
A.steps[39].cam = (-2.37, 0.73, False, None, None, None); A.steps[39].camSrc = "fit"   # 40_axes.json (40_P 27점 0.94px, 칸 -X 줄 -Z)

# ── 04 창고 정리 (2026-12-18 책 재대조) ── 슬롯 0 은 쓰지 않는다: 1번 몸체가 그대로 차체가 되고(A3 ③ 합치기는 앞 번호 창고로) 38번 집게 상부도 차체 창고(1)로 합친다.
#   창고 1=몸체→차체(1~5·7~9·11·12·14~17·19·38~40), 2=작은 세트(6·10·13 둘째 몸체·18), 3=집게 베이스·팔(20·21·23·24·26·27·30~32·34~37),
#   4=집게 부속 세트(22·28·29·33), 5=25번 영점 장면. 안 보이는 번호는 번호마다 책 그림에 나오는 것만 남기고 모두 hideMade.
_R = lambda a, b: list(range(a, b + 1))
_SLOT = {n: 1 for n in _R(1, 40)}
_SLOT.update({n: 2 for n in (6, 10, 13, 18)}); _SLOT.update({n: 3 for n in (20, 21, 23, 24, 26, 27, 30, 31, 32, 34, 35, 36, 37)})
_SLOT.update({n: 4 for n in (22, 28, 29, 33)}); _SLOT[25] = 5
_SEE = {n: _R(1, n - 1) for n in _R(1, 40)}   # 번호 n 의 책 그림에 보이는 앞 번호(통째)
_SEE.update({6: [], 10: [], 13: [9, 10], 18: [], 20: [], 21: [20], 22: [], 23: _R(20, 22), 24: _R(20, 23), 25: [],
             26: _R(20, 25), 27: _R(20, 26), 28: [], 29: [28], 30: _R(20, 29), 31: _R(20, 30), 32: _R(20, 31),
             33: [], 34: _R(20, 33), 35: _R(20, 34), 36: _R(20, 35), 37: _R(20, 36)})
# 10번은 두 벌 그림(부품 0~3 첫째 묶음, 4~7 둘째 묶음). 11·12번 그림에는 첫째만, 13번 그림에는 둘째만 보인다.
_PART_HIDE = {11: ["10:%d" % i for i in range(4, 8)], 12: ["10:%d" % i for i in range(4, 8)], 13: ["10:%d" % i for i in range(0, 4)] + ["9:%d" % _i for _i, _q in enumerate(s9.parts) if "copyOf" not in _q.extra]}   # 13번: 9번 부품 중 첫째 벌(복사 아닌 것)은 숨기고 둘째 몸체 복사본만 보인다
_HIST = {6: "창고 2에서 새로 조립", 7: "창고 2의 6번을 창고 1로 불러와 몸체에 조립", 10: "창고 2에서 새로 조립",
         11: "창고 2의 10번 데코 묶음을 창고 1로 불러와 몸체에 조립", 13: "창고 2에서 둘째 몸체(1~9번 복사본)에 데코 묶음 조립",
         14: "창고 2의 둘째 몸체를 창고 1로 불러와 양쪽 몸체 합침", 18: "창고 2에서 새로 조립", 19: "창고 2의 18번을 창고 1로 불러와 차체에 조립",
         20: "창고 3에서 새로 조립", 22: "창고 4에서 새로 조립", 23: "창고 4의 22번을 창고 3으로 불러와 베이스에 조립",
         25: "창고 5에서 영점 조절", 26: "창고 5의 서보를 창고 3으로 불러와 베이스에 조립", 28: "창고 4에서 새로 조립",
         30: "창고 4의 28~29번을 창고 3으로 불러와 팔에 조립", 33: "창고 4에서 새로 조립",
         34: "창고 4의 33번을 창고 3으로 불러와 팔 끝에 조립", 38: "창고 3의 집게 상부를 창고 1로 불러와 차체에 조립"}
for _k in _R(1, 40):
    _s = A.steps[_k - 1]; _s.kw["slot"] = _SLOT[_k]
    if _k in _HIST: _s.kw["history"] = _HIST[_k]
    _hide = {str(_j): "앞 창고 부품(책 %d번 그림에 없음)" % _k for _j in _R(1, _k - 1) if _j not in _SEE[_k]}
    _hide.update({_key: "책 %d번 그림에 없는 부품" % _k for _key in _PART_HIDE.get(_k, [])})
    _hm = {**(_s.kw.get("hideMade") or {}), **_hide}
    if _hm: _s.kw["hideMade"] = _hm
    _show = [_j for _j in _SEE[_k] if _SLOT[_j] != _SLOT[_k]]
    if _show: _s.kw["showMade"] = _show
# ▣ 사용 부품 줄은 USED 하나로 통일(위 각 번호 블록의 줄은 옛 값이라 여기서 덮는다)
import re as _re
for _i, _u in USED.items():
    _suf = " (1~9번 2개 만들기)" if _i == 1 else (" (2벌)" if 2 <= _i <= 9 else "")
    A.steps[_i - 1].note = _re.sub(r"▣ 사용 부품:.*$", lambda _m: "▣ 사용 부품: " + _u + _suf, A.steps[_i - 1].note, flags=_re.S)
# 바닥: 첫 부품은 _foot1로 바닥 y=0. 뒤 번호 올림은 floor_lift_all이 보이는 부품·띄운 자리로 계산한다(손 값 아님)
floor_lift_all(A)
# ── 완성 화면(41) 자세: 책 00 은 집게가 벌어진 모습(사용자 2026-12-18). 서보혼·가운데 15프레임을 90° 돌리면 링크(40mm)를 따라 양팔이 평행에서 30°씩 벌어진다(37~40번 책 모습은 그대로).
from asmlib import R_to_euler
def _open41(q, ang, piv, shift=(0, 0, 0)):
    Q = rot_y(ang); piv = np.array(piv, float)
    q.extra.setdefault("poseAt", {})["41"] = {"p": [round(float(v), 3) for v in Q @ (np.array(q.p, float) - piv) + piv + np.array(shift, float)], "r": R_to_euler(Q @ q.R)}
_H = np.array(HORN35.p, float); _new = {}
for _k in range(2):
    _piv = np.array(RV32[_k].p, float); _a = np.array(RV37[_k].p, float); _f = np.array(RV37F[_k].p, float)
    _f2 = rot_y(90) @ (_f - _H) + _H
    # 팔 바깥 리벳이 새 끝 구멍에서 40mm 가 되는 팔 각(바깥으로 벌어지는 쪽)
    _sg = 1 if _k == 0 else -1; _lo, _hi = 0.0, 90.0
    for _ in range(50):
        _m = (_lo + _hi) / 2; _d = rot_y(_sg * _m) @ (_a - _piv) + _piv - _f2
        _lo, _hi = (_m, _hi) if np.hypot(_d[0], _d[2]) <= _LEN37 else (_lo, _m)
    _ang = _sg * _lo
    _jaw = [FR27[_k], PL28[_k], PT29[_k], PL32[_k], FR31[_k], PL33[1 - _k], RV37[_k]] + BK28[4 * _k:4 * _k + 4] + RV31[2 * _k:2 * _k + 2] + BK33[1 - _k]
    for _q in _jaw: _open41(_q, _ang, _piv)
    _a2 = rot_y(_ang) @ (_a - _piv) + _piv
    _o = _f - _a; _n = _f2 - _a2
    _turn = np.degrees(np.arctan2(_o[2], _o[0]) - np.arctan2(_n[2], _n[0]))   # rot_y(+) 는 atan2(z,x) 를 줄인다
    _open41(LK37[_k], _turn, _a, _a2 - _a)
for _q in [HORN35, FR36, BT36] + RV36 + RV37F: _open41(_q, 90, _H)
A.meta["finalSlot"] = 0   # 완성 화면 = 창고 0
A.meta["moveGroupPerStep"] = True   # 옮길 때마다의 묶음 이름을 그 번호에서 쓴다 — 38번 묶음이 26번 안내 화살표를 지우지 않게
A.meta["lift"] = {**(A.meta.get("lift") or {}), "41": (A.meta.get("lift") or {}).get("40", 0.0)}   # 완성 화면은 40번과 같은 올림
import stepchecks
stepchecks.apply(A, "gripper")
# 케이블(교재 90쪽 40번 서보 → OUT3 · DC모터 양옆)과 완성 화면 모드 불(91쪽 3번 모드)
import cubo_finish as _cfn
_cfn.connect(A, {40: {"servo": "3", "motors": True}}, (3,))
A.save_links()
A.check_fixes()
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("gripper_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("gripper_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
