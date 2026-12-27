# 큐보 4권 불도저(교재 60~67쪽) — 조립 프로그램(asmlib)으로 만든다.
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 30개 종류):
#   2단블록 10
#   3단블록 12
#   15프레임 1
#   17프레임 6
#   19프레임 2
#   27프레임 6
#   215프레임 2
#   35프레임 2
#   37프레임 7
#   315프레임 2
#   59프레임 1
#   713프레임 3
#   리벳 31
#   부시 14
#   축 4
#   T축 4
#   1열브라켓 3
#   데코바퀴 2
#   큰기어 2
#   DC모터 2
#   메인보드 1
#   리모컨 1
#   중간바퀴 2
#   너트 6
#   8볼트 6
#   12볼트 1
#   서보모터 1
#   서보고정볼트 2
#   서보혼 1
#   리튬인산철 SET 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib import *

A = Asm("cubo-4-bulldozer", "불도저", "교재 60~67쪽 · 불도저 (1~43단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("bulldozer_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("bulldozer_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.

_PAGE = {1: 60, 2: 60, 3: 61, 4: 61, 5: 61, 6: 61, 7: 61, 8: 61, 9: 62, 10: 62, 11: 62, 12: 62, 13: 62, 14: 62, 15: 63, 16: 63, 17: 63, 18: 63, 19: 63, 20: 63, 21: 64, 22: 64, 23: 64, 24: 64, 25: 64, 26: 64, 27: 65, 28: 65, 29: 65, 30: 65, 31: 65, 32: 65, 33: 66, 34: 66, 35: 66, 36: 66, 37: 66, 38: 66, 39: 67, 40: 67, 41: 67, 42: 67, 43: 67}
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True) for _n in range(1, 44)]
for _k in range(1, 44): A.steps[_k - 1].cam = (-0.79, 0.95, False, None, None, None); A.steps[_k - 1].camSrc = "guess"

import moves as mv
NL = chr(10)

# ── 1 ── 교재 60쪽 1: 서보모터 영점 잡기 안내(결합 없음). 눕힌 서보(출력축 위·선 먼 쪽)를 먼저, 메인보드(OUTPUT 3 먼 쪽)를 왼쪽에 나중에 놓는다.
s1 = SKEL[0]; s1.kw.pop("noPart", None); s1.kw["guideOnly"] = True
s1.note = "[교재 1] ※ 서보모터 영점 잡기" + NL + "- 케이블의 검정색 선이 화살표 방향에 위치하도록 연결" + NL + "- 메인보드 OUT3에 서보모터를 연결한 다음 전원 켜기" + NL + "- 영점 조절이 끝나면 메인보드와 분리한 다음 조립 진행"
R_SV1 = np.diag([-1.0, 1.0, -1.0])   # 출력축 p1 위, 로컬 +z(선) → -Z(먼 쪽)
_half = lambda n, R: np.abs(np.array(R, float)) @ (np.array(partlib.get(n)["size"], float) / 2)
SV1 = s1.place("서보모터", R_SV1, (0, float(_half("서보모터", R_SV1)[1]), 0))
MB1 = s1.place("메인보드", np.eye(3), (-float(_half("서보모터", R_SV1)[0] + _half("메인보드", np.eye(3))[0]) - 40.0, float(_half("메인보드", np.eye(3))[1]), 0))
SV1.extra["loose"] = True; MB1.extra["loose"] = True

def _cable1():   # OUT3 잭 = cubo_finish.board_cables(공용 도구). 긴 중간 선은 그리지 않는다(5_부품사전 3P 케이블)
    import cubo_finish as _cf
    return _cf.board_cables((np.array(MB1.p, float), np.array(MB1.R, float)), (np.array(SV1.p, float), np.array(SV1.R, float)), [], port="3")
s1.kw["bands"] = _cable1()
s1.kw["bookMark"] = {"type": "caution", "label": "케이블의 검정색 선이 화살표 방향에 위치하도록 연결 · 메인보드 OUT3에 서보모터를 연결한 다음 전원 켜기 · 영점 조절이 끝나면 메인보드와 분리한 다음 조립 진행"}

# ── 2 ── 교재 60쪽 2: 1번 서보를 눕혀 뒷면(Cubo 음각·나사 구멍)을 위로, 그 위에 37프레임(7×3, 긴 방향 X)을 얹고 서보고정볼트 2개(가운데 줄 칸2·칸7 = h5·h20). 선은 오른쪽(+X), 출력축은 앞(+Z).
s2 = SKEL[1]; s2.kw.pop("noPart", None); s2.kw["bandsEnd"] = True
s2.note = "[교재 2] 서보모터를 눕히고 그 위에 37프레임을 얹은 다음, 서보고정볼트 2개를 가운데 줄 구멍으로 넣어 서보 나사 구멍에 조여요. 서보모터 방향(출력축은 앞, 선은 오른쪽)에 주의해요."
R_SV2 = np.column_stack([[0, 1, 0], [0, 0, 1], [1, 0, 0]]).astype(float)   # 로컬 x(나사 면) → 위, 로컬 y(출력축) → +Z(앞), 로컬 z(선) → +X(오른쪽)
s2.move_made(Group("서보모터", [SV1]), R_SV2 @ SV1.R.T, pivot=tuple(float(v) for v in SV1.p), shift=(0.0, float(_half("서보모터", R_SV2)[1] - _half("서보모터", R_SV1)[1]), 0.0), hover=0.01, noGuide=True, group="2servo")
PL2 = s2.place_rest("37프레임", np.eye(3), "h5", SV1, "s11", (0, 1, 0), hostPose=True, dir=(0, 1, 0), joinOrder=1)
BT2 = [s2.attach("서보고정볼트", np.eye(3), {"p1": (PL2, _h)}, dir=[0, 1, 0], joinOrder=2) for _h in ("h5", "h20")]
A.steps[0].cam = (0.0, 0.7, False, None, None, None); A.steps[0].camSrc = "eye"
A.steps[1].cam = (-0.43, 0.89, False, None, None, None); A.steps[1].camSrc = "fit"

# ── 3 ── 교재 61쪽 3: 새 창고. 713프레임(긴 13칸 = Z, 가까운 짧은 끝 = +Z) 위, 가까운 끝에서 5번째 줄에 3단블록(짧은 변과 나란히). 격자 P: 리벳 5칸 2·4줄, 볼트 5칸 3줄(줄1 = -X 긴 변).
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 검은 713프레임의 가까운 끝에서 5번째 줄에 리벳 2개를 꽂고 3단블록을 얹은 다음, 12볼트를 위에서 넣고 판 아래에서 너트로 조여요."
R_P = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)   # 로컬 x(긴 13칸) → -Z, 로컬 z(7줄) → +X
P713 = s3.place("713프레임", R_P, (0, float(_half("713프레임", R_P)[1]), 0))
RV3 = [s3.attach("리벳", np.eye(3), {"p1": (P713, _h)}, rivet=True, joinOrder=1) for _h in ("h18", "h44")]   # 5칸 2줄·4줄
BK3 = mv.plate_on_rivets(s3, "3단블록", np.eye(3), RV3, ["h1", "h3"], faceFromHole=True)
BT3 = s3.attach("12볼트", np.eye(3), {"p1": (BK3, "h2")}, joinOrder=3)
BT3.extra["pegDepth"] = BT3.conn["pegs"][0]["len"]   # 긴 볼트 화살표 꼬리(5_부품사전 볼트 ⑤)
NT3 = s3.attach("너트", np.eye(3), {"p1": (P713, "h31")}, joinOrder=4)   # 5칸 3줄, 판 아래에서

# ── 4 ── 교재 61쪽 4: 2번 묶음을 세워(37프레임 7칸 = 위아래, 출력축 +X, 선 위) 맨 아래 줄 1·3칸을 3번 블록의 옆 돌기에 끼우고, 2단블록 2개를 앞면 위쪽에 꽂는다.
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 2번에서 만든 서보모터를 세워서 3단블록의 옆 돌기에 끼우고, 2단블록 2개를 37프레임 앞면 위쪽 구멍에 꽂아요."
_M4 = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float)   # +Z(출력축) → +X, +X(선) → +Y, +Y(홀면) → +Z(앞)
_sv4 = (PL2.p.copy(), PL2.R.copy()); PL2.p = np.zeros(3); PL2.R = _M4 @ np.array(PL2.R, float)   # 37프레임을 4번 자세로 원점에 잠깐 둔다
_cf4 = -merge_shift(BK3, "p8", PL2, "h1")   # 블록 옆 돌기 p8 이 프레임 h1 에 드는 자리(연결점에서 계산)
PL2.p, PL2.R = _sv4
_c4 = PL2.p.copy()
s4.move_made(Group("2번 묶음", [PL2, SV1] + BT2), _M4, pivot=tuple(_c4), shift=tuple(_cf4 - _c4), dir=[0, 0, -1], group="2up", recv=(PL2,), marks="auto")
_e4 = s4.kw["moveMade"]["%d:%d" % (PL2.step.index, PL2.step.parts.index(PL2))]   # 책 4번 화살표는 1·3칸 두 개(가운데 돌기 화살표는 책에 없음)
_e4["marks"] = [m for m in _e4["marks"] if abs(m[0] - float(BK3.p[0])) > 1.0]
BK3.extra["skipMates"] = ["3단블록.p6"]   # 가운데 옆 돌기(-Z) 화살표는 책 4번에 없음
R_B4 = orient("2단블록", {"돌기면 +x": "위", "돌기면 +z": "+Z"})
BK4 = [s4.attach("2단블록", R_B4, {"p5": (PL2, _a), "p6": (PL2, _b)}, hostPose=True, joinOrder=2) for _a, _b in (("h19", "h16"), ("h21", "h18"))]

# ── 5 ── 교재 61쪽 5: 2단블록 2개의 바깥 옆면(±X) 위 구멍(h2)에 리벳을 먼저 꽂고, 17프레임(7칸)을 세로로 붙인다. 위 끝 = 리벳, 아래 끝 = 3단블록 ±X 끝 돌기(p2·p1).
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 2단블록 바깥 옆면의 위 구멍에 리벳을 1개씩 꽂은 다음, 17프레임 2개를 좌우에 세로로 붙여요. 위 끝 구멍은 리벳에, 아래 끝 구멍은 3단블록의 끝 돌기에 끼워요."
_Y_px = np.column_stack([[0, -1, 0], [1, 0, 0], [0, 0, 1]]).astype(float)   # 로컬 y → +X
_Y_mx = np.column_stack([[0, 1, 0], [-1, 0, 0], [0, 0, 1]]).astype(float)    # 로컬 y → -X
RV5 = [s5.attach("리벳", _R, {"p1": (_b, "h2")}, rivet=True, joinOrder=1) for _b, _R in ((BK4[0], _Y_mx), (BK4[1], _Y_px))]
_R17 = np.column_stack([[0, 1, 0], [-1, 0, 0], [0, 0, 1]]).astype(float)    # 로컬 x(7칸) → +Y
FR5 = [s5.recv("17프레임", _R17, {"h7": (_r, "p2"), "h1": (BK3, _pg)}, joinOrder=2, faceFromHole=True) for _r, _pg in ((RV5[0], "p2"), (RV5[1], "p1"))]

# ── 6 ── 교재 61쪽 6: 37프레임(3×7)을 세로로 블록 탑 앞(+Z)에. 2단블록 앞 돌기 4개(위 2줄 1·3칸) + 3단블록 앞 돌기 2개(맨 아래 줄 1·3칸).
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 37프레임을 세로로 세워 블록 탑 앞에 끼워요. 2단블록의 앞 돌기 4개는 위 2줄의 1·3칸에, 3단블록의 앞 돌기 2개는 맨 아래 줄의 1·3칸에 들어가요."
_R37 = np.column_stack([[0, 1, 0], [0, 0, 1], [1, 0, 0]]).astype(float)     # 로컬 x(7칸) → +Y, 로컬 y(두께) → +Z, 로컬 z(3줄) → +X
PL6 = s6.recv("37프레임", _R37, {"h19": (BK4[0], "p4"), "h16": (BK4[0], "p3"), "h21": (BK4[1], "p4"), "h18": (BK4[1], "p3"), "h1": (BK3, "p5"), "h3": (BK3, "p3")}, faceFromHole=True)
PL6.extra["skipMates"] = ["3단블록.p4"]   # 가운데 앞 돌기는 책 6번에 화살표 없음

A.steps[4].cam = (0.77, 1.02, False, None, None, None); A.steps[4].camSrc = "fit"
A.steps[5].cam = (0.63, 1.10, False, None, None, None); A.steps[5].camSrc = "fit"

A.steps[2].cam = (0.47, 0.82, False, None, None, None); A.steps[2].camSrc = "fit"
A.steps[3].cam = (0.88, 0.93, False, None, None, None); A.steps[3].camSrc = "fit"

# ── 7 ── 교재 61쪽 7: 새 창고. DC모터 2개(윗돌기 2개 위, 판 돌기가 좌우 벽 쪽)를 나란히 두고 315프레임 2장(긴 방향 Z, 좌우 벽)을 바깥에서 끼운다. -Z 끝은 벽마다 세운 3단블록 2개 + 35프레임.
#   링: 벽의 가까운 끝(+Z) 1·5칸 가운데 줄 = 모터 돌기, 11·15칸 1·3줄 = 블록 옆 돌기(가운데 돌기는 책에 화살표 없음). 격자 P(holefit 0.75px).
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] DC모터 2개를 나란히 놓고 좌우에 315프레임을 끼워요. 뒤쪽 끝에는 3단블록 4개과 35프레임을 세워 겹벽을 만들어요. 모터의 선은 뒤쪽, 빨간 십자 축은 벽 쪽이에요."
_R_M1 = np.column_stack([[0, -1, 0], [-1, 0, 0], [0, 0, -1]]).astype(float)   # 로컬 y(돌기 p1·p2 면) → -X(왼쪽 벽), -x 면(p5·p6) → 위, z(선) → -Z
_R_M2 = np.column_stack([[0, 1, 0], [1, 0, 0], [0, 0, -1]]).astype(float)     # 로컬 y → +X(오른쪽 벽), +x 면(p3·p4) → 위, z(선) → -Z
_RW = np.column_stack([[0, 0, 1], [-1, 0, 0], [0, -1, 0]]).astype(float)      # 세운 판: 긴 방향(로컬 x) → +Z, 두께 → X, 폭 → -Y (줄1 = 위)
_RB = np.column_stack([[0, 1, 0], [0, 0, 1], [1, 0, 0]]).astype(float)        # 세운 3단블록: 로컬 x(끝 돌기) → 위, z(옆 돌기) → ±X
_xs = sorted({round(float(h["pos"][2]), 3) for h in partlib.get("713프레임")["holes"]})   # 8번에 얹을 713프레임의 폭 방향 구멍 자리(7줄)
_wz = max(float(h["pos"][0]) for h in partlib.get("315프레임")["holes"])                  # 315프레임 끝 칸 자리(긴 방향)
_pm = {p["id"]: np.array(p["pos"], float) for p in partlib.get("DC모터")["pegs"]}
_t1 = (_R_M1 @ _pm["p5"]); _t2 = (_R_M2 @ _pm["p3"])                                     # 윗돌기 p5(왼)·p3(오른)의 세계 방향 자리
_mdx = (_xs[-2] - _xs[1]) - float(_t2[0] - _t1[0])                                         # 두 모터 윗돌기 = 713프레임 2·6줄
_my = float(_half("DC모터", _R_M1)[1])
MT1 = s7.place("DC모터", _R_M1, (-_mdx / 2, _my, _wz + float(_pm["p2"][2])))              # 새 창고 첫 부품. 뒤 돌기 p2 = 벽 끝 칸
_b2 = partlib.get("DC모터")["holes"]; _b2 = np.array([h for h in _b2 if h["id"] == "b2"][0]["pos"], float)
MT2 = s7.place_next("DC모터", _R_M2, "b2", MT1, "b2", offset=tuple(np.array([_mdx, 0.0, 0.0]) + _R_M2 @ _b2 - _R_M1 @ _b2))
LW = s7.recv("315프레임", _RW, {"h44": (MT1, "p2"), "h32": (MT1, "p1")}, joinOrder=1)
_p6 = np.array([p for p in partlib.get("3단블록")["pegs"] if p["id"] == "p6"][0]["pos"], float)
BKL = [s7.place_next("3단블록", _RB, "h2", LW, "h%d" % (3 * _c - 1), offset=tuple(-(_RB @ _p6)), dir=[-1, 0, 0], joinOrder=1) for _c in (1, 5)]   # 왼쪽 벽 끝(-Z)에서 1·5칸, p6~p8 이 벽에 든 채(책에 화살표 없음) 벽과 같이 뜬다
FL = s7.recv("35프레임", _RW, {"h1": (BKL[0], "p3"), "h3": (BKL[0], "p5"), "h13": (BKL[1], "p3"), "h15": (BKL[1], "p5")}, joinOrder=2)
BKR = [s7.place_next("3단블록", _RB, "h2", BKL[_i], "h2", offset=(_xs[-1] - _xs[0], 0, 0)) for _i in (0, 1)]   # 블록 윗끝 돌기 = 713프레임 1·7줄
FR = s7.recv("35프레임", _RW, {"h1": (BKR[0], "p7"), "h3": (BKR[0], "p8"), "h13": (BKR[1], "p7"), "h15": (BKR[1], "p8")}, hover=0.01, joinOrder=1)   # 블록에 붙은 모습(G19)
RW = s7.recv("315프레임", _RW, {"h44": (MT2, "p2"), "h32": (MT2, "p1"), "h1": (BKR[0], "p3"), "h3": (BKR[0], "p5"), "h13": (BKR[1], "p3"), "h15": (BKR[1], "p5")}, joinOrder=1)
FR.extra["skipMates"] = ["3단블록.p6", "3단블록.p7", "3단블록.p8"]                 # 오른쪽 블록·35프레임도 붙은 모습
FL.extra["skipMates"] = ["3단블록.p4"]; RW.extra["skipMates"] = ["3단블록.p4"]
for _q in (MT1, MT2, BKR[0], BKR[1], BKL[0], BKL[1]): _q.extra["noGuide"] = True   # 화살표는 벽·35프레임이 갖는다. 같은 창고 2의 숨긴 3번 부품과 좌표가 겹쳐 검사가 결합으로 읽음
A.steps[6].cam = (0.55, 0.84, False, None, None, None); A.steps[6].camSrc = "fit"

# ── 8 ── 교재 61쪽 8: 새 부품 없음. 7번 모터 틀(창고 2)은 바닥에 그대로 두고, 3~6번 서보 묶음(713프레임 위 전부)이 위에서 내려와 틀에 얹힌다(책 08 그림).
#   링 6: 713 뒤 끝 칸(-Z) 1·7줄과 9칸 1·7줄 = 3단블록 윗돌기 4, 앞 끝에서 2칸 2·6줄 = 모터 윗돌기 2.
s8 = SKEL[7]; s8.kw.pop("noPart", None); s8.kw["madeNoPart"] = True; s8.kw["noPart"] = True
s8.note = "[교재 8] 3~6번에서 만든 서보모터 묶음을 7번에서 만든 모터 틀 위에 얹어요. 713프레임의 구멍 6곳이 모터 윗돌기 2개와 3단블록 윗돌기 4개에 맞아요."
_d8 = recv_shift(P713, "h91", BKR[0], "p1")   # 713 뒤 끝 칸(13칸·7줄) ↔ 오른쪽 뒤 블록 윗돌기
s8.move_made(Group("3~6번 서보 묶음", [PL2, SV1] + BT2 + [P713] + RV3 + [BK3, BT3, NT3] + BK4 + RV5 + FR5 + [PL6]), np.eye(3), shift=tuple(_d8), dir=[0, 1, 0], group="8down", recv=(P713,), marks="auto")
A.steps[7].cam = (0.95, 1.0, False, None, None, None); A.steps[7].camSrc = "eye"

# ── 9 ── 교재 62쪽 9: 새 창고. 713프레임(긴 13칸 = X, 줄1 = 먼 -Z 긴 변) 위에 1열브라켓 2개(발 = 짧은 방향, 세운 다리 = 먼 쪽 끝).
#   격자 P(cellmap·hf 점): 리벳 3칸·11칸 2줄(h16·h24), 8볼트·너트 3칸·11칸 3줄(h29·h37). 다리 뒷면이 판 먼 변과 맞는다.
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 검은 713프레임의 양쪽 끝에서 3번째 칸에 리벳을 꽂고 1열브라켓 2개를 세워 얹은 다음, 8볼트를 위에서 넣고 판 아래에서 너트로 조여요."
P9 = s9.place("713프레임", np.eye(3), (0, float(_half("713프레임", np.eye(3))[1]), 0))
P9.extra["noGuide"] = True   # 새 작업대의 바탕판 — 같은 창고 2의 숨긴 7번 틀과 좌표가 겹쳐 검사가 결합으로 읽음
RV9 = [s9.attach("리벳", np.eye(3), {"p1": (P9, _h)}, rivet=True, joinOrder=1) for _h in ("h16", "h24")]   # 3칸·11칸 2줄(713 구멍 id = 줄마다 13개씩)
BR9 = [mv.plate_on_rivets(s9, "1열브라켓", np.eye(3), [_r], ["h1"], faceFromHole=True) for _r in RV9]   # 다리 = -Z(먼 쪽), 발 구멍 h1·h2 가 2·3줄
BT9 = [s9.attach("8볼트", np.eye(3), {"p1": (_b, "h2")}, joinOrder=3) for _b in BR9]
for _q in BT9: _q.extra["pegDepth"] = _q.conn["pegs"][0]["len"]   # 화살표 꼬리(5_부품사전 볼트 ⑤)
NT9 = [s9.attach("너트", np.eye(3), {"p1": (P9, _h)}, joinOrder=4) for _h in ("h29", "h37")]   # 3칸·11칸 3줄, 판 아래에서
A.steps[8].cam = (0.90, 0.97, False, None, None, None); A.steps[8].camSrc = "fit"

mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
for _q in BKL + [FL]: _q.extra["hover"] = LW.extra["hover"]   # 벽에 붙은 블록은 벽과 같은 거리, 35프레임도 같은 거리(더 띄우면 오른쪽 35프레임을 통과)
import asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
import stepchecks; stepchecks.apply(A, "bulldozer")

# ── 03 부품 정리(1차) — 번호별 사용 부품(책 p60~67 그림). 서보혼·15프레임(28번)·리튬(42번)은 추정 ──
USED = {1: "서보모터 1, 메인보드 1 (영점 잡기 안내, 조립 아님 — 2번·42번에서 이 부품을 쓴다)", 2: "37프레임 1, 서보고정볼트 2", 3: "713프레임 1, 3단블록 1, 리벳 2, 12볼트 1, 너트 1", 4: "2단블록 2",
        5: "17프레임 2, 리벳 2", 6: "37프레임 1", 7: "315프레임 2, DC모터 2, 35프레임 2, 3단블록 4", 8: "없음(합치는 단계)",
        9: "713프레임 1, 1열브라켓 2, 리벳 2, 8볼트 2, 너트 2", 10: "27프레임 1, 17프레임 1, 59프레임 1, 리벳 8", 11: "리벳 2, 8볼트 2, 너트 2",
        12: "27프레임 2, 17프레임 2, 2단블록 4, 리벳 4", 13: "없음(합치는 단계)", 14: "3단블록 3, 37프레임 1", 15: "37프레임 1, 1열브라켓 1, 8볼트 1, 너트 1, 리벳 1",
        16: "없음(합치는 단계)", 17: "27프레임 1, 2단블록 2, 리벳 4", 18: "없음(합치는 단계)", 19: "215프레임 1, 리벳 2", 20: "3단블록 2, 2단블록 2",
        21: "37프레임 1", 22: "T축 1, 부시 1", 23: "215프레임 1, 리벳 2", 24: "T축 1, 부시 1", 25: "없음(합치는 단계)",
        26: "19프레임 2, 17프레임 1, 리벳 4", 27: "T축 1, 부시 1", 28: "서보혼 1, 15프레임 1, 8볼트 1", 29: "T축 1, 부시 1",
        30: "데코바퀴 2, 큰기어 2, 축 2, 부시 2", 31: "부시 1", 32: "부시 1", 33: "27프레임 2", 34: "37프레임 1", 35: "37프레임 1, 3단블록 2",
        36: "없음(합치는 단계)", 37: "축 1, 부시 1", 38: "중간바퀴 1, 부시 2", 39: "축 1, 부시 1", 40: "중간바퀴 1, 부시 2", 41: "713프레임 1",
        42: "리튬인산철 SET 1 (3D 모델 없음, 메인보드는 1번에서 센 것을 다시 씀)", 43: "없음(케이블 연결 단계)"}
for _i, _u in USED.items():
    _pp = A.steps[_i - 1].note.split("\n▣ 사용 부품:")
    _tail = ("\n" + _pp[1].split("\n", 1)[1]) if len(_pp) > 1 and "\n" in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + "\n▣ 사용 부품: " + _u + _tail

# ── 04 창고 정리(1차) — 번호별 창고(slot)와 그 번호 책 그림에 보이는 앞 번호(_VIS) ──
_SLOT = {n: 1 for n in range(1, 44)}
_SLOT.update({n: 2 for n in (3, 7, 9, 11, 13, 14, 16, 18, 19, 22, 23, 24, 26, 30, 35)})
_SLOT.update({n: 3 for n in (10, 12, 15, 17, 20, 21)})
_VIS = {n: set(range(1, n + 1)) for n in range(1, 44)}
for _n in (3, 7, 9, 10, 12, 15, 17, 20, 26, 30, 35): _VIS[_n] = {_n}
_VIS[11] = {9, 10, 11}
_VIS[21] = {20, 21}
for _n in (13, 14, 16, 18, 19, 22, 23, 24): _VIS[_n] = set(range(9, _n + 1))
_HIST = {3: "창고 2에서 새로 조립 → 그룹 2", 4: "창고 2의 그룹 2를 창고 1로 가져와 합침", 7: "창고 2에서 새로 조립 → 그룹 2 (그룹 1 보관)",
         8: "창고 2의 모터 틀을 창고 1로 가져와 합침", 9: "창고 2에서 새로 조립 → 그룹 2 (그룹 1 보관)", 10: "창고 3에서 새로 조립 → 그룹 3",
         11: "창고 3의 그룹 3을 창고 2로 가져와 합침", 12: "창고 3에서 새로 조립 → 그룹 3", 13: "창고 3의 그룹 3을 창고 2로 가져와 합침",
         15: "창고 3에서 새로 조립 → 그룹 3", 16: "창고 3의 그룹 3을 창고 2로 가져와 합침", 17: "창고 3에서 새로 조립 → 그룹 3",
         18: "창고 3의 그룹 3을 창고 2로 가져와 합침", 20: "창고 3에서 새로 조립 → 그룹 3", 22: "창고 3의 그룹 3을 창고 2로 가져와 합침",
         25: "창고 2의 그룹 2를 창고 1로 가져와 합침", 26: "창고 2에서 새로 조립 → 그룹 2", 27: "창고 2의 그룹 2를 창고 1로 가져와 합침",
         30: "창고 2에서 새로 조립 → 그룹 2 (바퀴 2개)", 31: "창고 2의 바퀴 1개를 창고 1로 가져와 합침", 35: "창고 2에서 새로 조립 → 그룹 2",
         36: "창고 2의 그룹 2를 창고 1로 가져와 합침"}
for _n in range(1, 44):
    _kw = A.steps[_n - 1].kw; _kw["slot"] = _SLOT[_n]
    if _n in _HIST: _kw["history"] = _HIST[_n]
    _hide = {str(j): "보관 중" for j in range(1, _n) if j not in _VIS[_n]}
    if 1 < _n < 42 and 1 in _VIS[_n]: _hide["1:1"] = "메인보드 (42번에서 사용)"   # 1번에서 서보 다음에 메인보드를 놓는다
    if _hide: _kw["hideMade"] = _hide
    _show = [j for j in sorted(_VIS[_n]) if j < _n and _SLOT[j] != _SLOT[_n]]
    if _show: _kw["showMade"] = _show
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("bulldozer_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("bulldozer_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
