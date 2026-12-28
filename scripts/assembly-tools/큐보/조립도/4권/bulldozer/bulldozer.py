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

A = Asm("cubo-4-bulldozer", "불도저", "교재 60~67쪽 · 불도저 (1~43단계)", camera={"target": [0, 50, -60], "radius": 520, "theta": 2.25, "phi": 1.1},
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

# ── 10 ── 교재 62쪽 10: 새 창고(3). 27프레임(7×2, 긴 방향 X)에 리벳 6개(1·4·7칸 두 줄) → 가까운 줄에 17프레임, 먼 줄에 59프레임(9×5, 2·5·8칸) → 59프레임 가까운 줄 1·9칸에 리벳 2개(11번 브라켓용, 윗돌기 남음).
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 리벳 8개가 필요해요. 검은 27프레임의 1·4·7칸 두 줄에 꽂고, 가까운 줄에는 빨간 17프레임, 먼 줄에는 흰 59프레임을 얹어요. 남은 것은 59프레임의 가까운 줄 양쪽 끝에 꽂아 둬요."
P10 = s10.place("27프레임", np.eye(3), (0, float(_half("27프레임", np.eye(3))[1]), 0))
P10.extra["noGuide"] = True   # 새 작업대의 바탕판
RV10 = mv.rivets(s10, P10, ["h1", "h2", "h7", "h8", "h13", "h14"])   # 짝수 = 가까운 줄(+Z), 홀수 = 먼 줄
FR10 = mv.plate_on_rivets(s10, "17프레임", np.eye(3), RV10[1::2], ["h1", "h4", "h7"], faceFromHole=True)
PL10 = mv.plate_on_rivets(s10, "59프레임", np.eye(3), RV10[0::2], ["h10", "h25", "h40"], faceFromHole=True)
RT10 = [s10.attach("리벳", np.eye(3), {"p1": (PL10, _h)}, rivet=True, openEnd=True, joinOrder=3) for _h in ("h5", "h45")]   # 윗돌기는 11번 브라켓 다리에
A.steps[9].cam = (0.71, 1.0, False, None, None, None); A.steps[9].camSrc = "fit"

# ── 11 ── 교재 62쪽 11: 10번 묶음을 세워(흰 판 앞면 = +Z, 빨간 판·검은 판 아래, 검은 판 뒤) 9번 1열브라켓 다리 뒤에서 붙인다. 리벳 2개(10번에서 꽂음) → 다리 아래 구멍 h3, 8볼트는 앞에서 h4, 너트는 뒤에서 59프레임 h4·h44.
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.kw["hideMade"] = {str(j): "보관 중" for j in (*range(1, 9), 10)}   # auto_hover 가 보관한 앞 번호(10번은 아래 move_made 가 옮긴 자리)를 장애물로 읽지 않게 — 아래 04 창고 정리가 다시 적는다
s11.note = "[교재 11] 10번에서 만든 판을 세워 리벳을 브라켓 다리의 아래 구멍에 끼운 다음, 앞에서 8볼트를 넣고 뒤에서 너트로 조여요."
_R11 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)   # +Y(윗면) → +Z(앞), +Z(가까운 쪽) → -Y(아래)
_h11 = BR9[0].hole("h3")
_d11 = _R11 @ np.array(partlib.get("리벳")["pegs"][1]["dir"], float)   # 돌린 뒤 리벳 p2 방향(+Z)
_t11 = np.array(_h11["pos"], float) - _d11 * _h11["len"] / 2 - _R11 @ np.array(RT10[0].p, float)   # 리벳 가운데(= 흰 판 앞면) 가 다리 뒷면에
s11.move_made(Group("10번 묶음", [P10] + RV10 + [FR10, PL10] + RT10), _R11, pivot=(0.0, 0.0, 0.0), shift=tuple(_t11), dir=[0, 0, -1], group="11up", marks="auto")
_Rz = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)   # 볼트·너트: 로컬 +y → +Z
BT11 = [s11.attach("8볼트", _Rz, {"p1": (_b, "h4")}, joinOrder=2) for _b in BR9]
for _q in BT11: _q.extra["pegDepth"] = _q.conn["pegs"][0]["len"]   # 화살표 꼬리(5_부품사전 볼트 ⑤)
NT11 = [s11.attach("너트", _Rz, {"p1": (PL10, _h)}, hostPose=True, joinOrder=3) for _h in ("h4", "h44")]
A.steps[10].cam = (0.77, 0.83, False, None, None, None); A.steps[10].camSrc = "fit"

# ── 12 ── 교재 62쪽 12: 새 창고(3). 좌우 대칭 옆벽 두 벌(책 그림에 함께 그려져 둘 다 만든다). 검은 27프레임 2장(긴 방향 Z), 가까운 끝에 리벳 2개 → 가까운 2단블록, 먼 끝에는 2단블록 돌기를 바로, 바깥 옆에서 빨간 17프레임.
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 12)}   # auto_hover 가 보관한 앞 번호를 장애물로 읽지 않게 — 아래 04 창고 정리가 다시 적는다
s12.note = "[교재 12] 리벳 4개가 필요해요. 검은 27프레임 2장의 가까운 끝에 리벳을 2개씩 꽂고 2단블록을 얹은 다음, 먼 끝에는 2단블록의 돌기를 바로 꽂아요. 빨간 17프레임은 바깥 옆에서 블록의 옆 돌기에 끼워요. 좌우가 거울 모양이에요."
_W12 = 75.0   # 두 판 가운데 사이(책 12 링 8점 PnP: 75mm 가 가장 맞음)
P12L = s12.place("27프레임", R_P, (-_W12 / 2, float(_half("27프레임", R_P)[1]), 0))
P12R = s12.place_next("27프레임", R_P, "h1", P12L, "h1", offset=(_W12, 0, 0))
P12L.extra["noGuide"] = True; P12R.extra["noGuide"] = True   # 새 작업대의 바탕판
NB12, FB12, SF12 = [], [], []
_Fx = {"R": np.column_stack([[0, 0, -1], [1, 0, 0], [0, -1, 0]]).astype(float), "L": np.column_stack([[0, 0, -1], [-1, 0, 0], [0, 1, 0]]).astype(float)}   # 17프레임: 긴 방향 Z(h1 = 가까운 끝), 홀면 X
for _side, _pl in (("R", P12R), ("L", P12L)):
    _m = _side == "L"
    _rv = mv.rivets(s12, _pl, ["h1", "h2"])
    _nb = mv.plate_on_rivets(s12, "2단블록", np.diag([-1.0, 1.0, -1.0]) if _m else np.eye(3), _rv[::-1] if _m else _rv, ["h1", "h2"], faceFromHole=True)
    _Rf = np.column_stack([[-1, 0, 0], [0, 0, -1], [0, -1, 0]] if _m else [[1, 0, 0], [0, 0, 1], [0, -1, 0]]).astype(float)   # 돌기 p3·p4 아래(-Y)
    _fb = s12.attach("2단블록", _Rf, {"p3": (_pl, "h14" if _m else "h13"), "p4": (_pl, "h13" if _m else "h14")}, joinOrder=2)
    NB12.append(_nb); FB12.append(_fb)
    SF12.append(s12.recv("17프레임", _Fx[_side], {"h1": (_nb, "p1"), "h7": (_fb, "p1")}, joinOrder=3))
A.steps[11].cam = (0.68, 0.91, False, None, None, None); A.steps[11].camSrc = "fit"

# ── 13 ── 교재 62쪽 13: 새 부품 없음. 12번 옆벽 두 벌을 창고 3에서 가져와 각각 세워 713프레임 양쪽 짧은 끝에 위에서 끼운다(빨간 17프레임이 맨 위, 검은 27프레임이 바깥). 링 4 = 네 모서리.
s13 = SKEL[12]; s13.kw.pop("noPart", None); s13.kw["madeNoPart"] = True; s13.kw["noPart"] = True
s13.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 9)}
s13.note = "[교재 13] 12번에서 만든 옆벽 2개를 세워 검은 713프레임의 양쪽 짧은 끝에 위에서 끼워요. 빨간 17프레임이 위, 검은 27프레임이 바깥쪽이에요. 블록 돌기가 네 모서리 구멍에 들어가요."
for _side, _M, _hn in (("L", np.column_stack([[0, -1, 0], [1, 0, 0], [0, 0, 1]]).astype(float), "h79"), ("R", np.column_stack([[0, 1, 0], [-1, 0, 0], [0, 0, 1]]).astype(float), "h91")):
    _pl = P12L if _side == "L" else P12R
    _k = 1 if _side == "L" else 0
    _grp = [_pl] + [p for p in s12.parts if p.n == "리벳" and abs(float(p.p[0] - _pl.p[0])) < 20] + [NB12[_k], FB12[_k], SF12[_k]]
    _nb = NB12[_k]
    _old = (_nb.p.copy(), _nb.R.copy()); _nb.p, _nb.R = _M @ _nb.p, _M @ _nb.R
    _sh = merge_shift(_nb, "p2", P9, _hn)
    _nb.p, _nb.R = _old
    s13.move_made(Group("12번 옆벽 " + _side, _grp), _M, pivot=(0.0, 0.0, 0.0), shift=tuple(_sh), dir=[0, 1, 0], group="13" + _side, marks="auto")
A.steps[12].cam = (0.72, 0.84, False, None, None, None); A.steps[12].camSrc = "fit"

# ── 14 ── 교재 62쪽 14: "13 돌리기" 로 9~13번 조립을 세로축 180° 돌리면 흰 59프레임 뒷면이 +Z. 3단블록 3개를 세워 뒷면 2·5·8칸의 위 1·2·3번째 줄에 꽂고(책은 꽂힌 모습, 화살표 없음),
#   그 앞 돌기 위(p3)·아래(p5)에 37프레임 1·4·7칸을 끼운다(링 6). 가운데 돌기 p4 는 화살표 없음. 격자 F(holesearch 1.02px)·axes_fit 0.78px.
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 9)}   # auto_hover 가 보관한 앞 번호를 장애물로 읽지 않게 — 아래 04 창고 정리가 다시 적는다
s14.kw["bookMark"] = {"type": "rotate", "label": "13 돌리기"}
s14.note = "[교재 14] 13번까지 만든 것을 돌려 흰 판 뒷면이 앞에 오게 해요. 3단블록 3개를 세워 흰 판에 꽂고, 그 앞 돌기에 37프레임을 끼워요."
_G13 = Group("13번 조립 돌리기", [q for _k in range(8, 13) for q in A.steps[_k].parts])
s14.move_made(_G13, np.diag([-1.0, 1.0, -1.0]), pivot=tuple(_G13.center()), dir=[0, 1, 0], hover=0.01, group="13번 조립 돌리기", noGuide=True)
_RB14 = np.column_stack([[0, 1, 0], [-1, 0, 0], [0, 0, 1]]).astype(float)   # 세운 3단블록: 로컬 x(끝 돌기 p1) → 위, 앞 돌기 p3~p5 → +Z, 뒤 돌기 p6~p8 → 흰 판
BK14 = [s14.attach("3단블록", _RB14, {"p7": (PL10, "h%d" % _h), "p6": (PL10, "h%d" % (_h + 1)), "p8": (PL10, "h%d" % (_h + 2))}, hostPose=True, hover=0.01, joinOrder=1) for _h in (36, 21, 6)]   # 화면 왼쪽(-X)부터: 흰 판 8·5·2칸
for _q in BK14: _q.extra["noGuide"] = True   # 책이 꽂힌 모습으로 그림(G19)
_RW14 = np.column_stack([[1, 0, 0], [0, 0, 1], [0, -1, 0]]).astype(float)   # 세운 37프레임: 긴 방향 X, 두께 Z, 줄1 = 위
FR14 = s14.recv("37프레임", _RW14, {"h%d" % (9 * _c + _r): (_b, _p) for _c, _b in enumerate(BK14) for _r, _p in ((1, "p3"), (3, "p5"))}, joinOrder=2)
FR14.extra["skipMates"] = ["3단블록.p4"]
A.steps[13].cam = (-0.96, 0.92, False, None, None, None); A.steps[13].camSrc = "fit"

# ── 15 ── 교재 63쪽 15: 새 창고(3). 37프레임(7×3, 긴 방향 X, 줄1 = 먼 -Z) 먼 줄 3칸에 리벳, 1열브라켓(발 = -X, 세운 다리 = +X 끝)을 얹고 8볼트(위)·너트(아래)를 먼 줄 2칸에. 격자 P(0.31px)·cellmap 링 = 3칸 1줄.
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 15)}   # auto_hover 가 보관한 앞 번호를 장애물로 읽지 않게 — 아래 04 창고 정리가 다시 적는다
s15.note = "[교재 15] 37프레임의 먼 줄 3번째 칸에 리벳을 꽂고 1열브라켓을 얹은 다음, 2번째 칸에 8볼트를 위에서 넣고 판 아래에서 너트로 조여요."
P15 = s15.place("37프레임", np.eye(3), (0, float(_half("37프레임", np.eye(3))[1]), 0))
P15.extra["noGuide"] = True   # 새 작업대의 바탕판
RV15 = s15.attach("리벳", np.eye(3), {"p1": (P15, "h7")}, rivet=True, joinOrder=1)   # 3칸 1줄
_RB15 = np.column_stack([[0, 0, 1], [0, 1, 0], [-1, 0, 0]]).astype(float)   # 발(로컬 +z) → -X, 세운 다리는 +X 끝에서 위로
BR15 = mv.plate_on_rivets(s15, "1열브라켓", _RB15, [RV15], ["h1"], faceFromHole=True)
BT15 = s15.attach("8볼트", np.eye(3), {"p1": (BR15, "h2")}, joinOrder=3)
BT15.extra["pegDepth"] = BT15.conn["pegs"][0]["len"]   # 화살표 꼬리(5_부품사전 볼트 ⑤)
NT15 = s15.attach("너트", np.eye(3), {"p1": (P15, "h4")}, joinOrder=4)   # 2칸 1줄, 판 아래에서
A.steps[14].cam = (-0.86, 0.78, False, None, None, None); A.steps[14].camSrc = "fit"

# ── 16 ── 교재 63쪽 16: 새 부품 없음. 15번 묶음이 그대로 위에서 내려와 14번 블록 윗돌기 p1 3개에 판 먼 줄 1·4·7칸(h1·h10·h19)을 끼운다. 링 3 = 격자 P(0.79px) 1칸·7칸 1줄 + 가운데(4칸)는 브라켓에 가려 화살표만.
s16 = SKEL[15]; s16.kw.pop("noPart", None); s16.kw["madeNoPart"] = True; s16.kw["noPart"] = True
s16.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 9)}
s16.note = "[교재 16] 15번에서 만든 브라켓 달린 37프레임을 위에서 내려 3단블록 3개의 윗돌기에 끼워요. 판의 먼 줄 1·4·7번째 칸이 돌기에 들어가요."
_D16 = recv_shift(P15, "h1", BK14[0], "p1")
s16.move_made(Group("15번 묶음", [P15, RV15, BR15, BT15, NT15]), np.eye(3), shift=tuple(_D16), dir=[0, 1, 0], group="16down", recv=(P15,), marks="auto")
A.steps[15].cam = (-0.96, 0.92, False, None, None, None); A.steps[15].camSrc = "eye"   # 14번과 같은 책 구도(16 격자 axes_fit 은 뜬 판이라 롤 -14°)

# ── 17 ── 교재 63쪽 17: 새 창고(3). 2단블록 2개를 눕혀(구멍 +Y, 긴 방향 Z) 27프레임 1칸·7칸 아래 자리에 두고 구멍 h1·h2 에 리벳 4개, 그 위에 27프레임(긴 7칸 = X). 격자 P(1.38px)·cellmap 링 = 1칸·7칸 두 줄.
s17 = SKEL[16]; s17.kw.pop("noPart", None)
s17.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 17)}   # auto_hover 가 보관한 앞 번호를 장애물로 읽지 않게 — 아래 04 창고 정리가 다시 적는다
s17.note = "[교재 17] 2단블록 2개에 리벳을 2개씩 꽂고 그 위에 검은 27프레임을 얹어요. 리벳은 프레임의 1번째 칸과 7번째 칸 두 줄에 들어가요."
_h27 = {h["id"]: h["pos"] for h in partlib.get("27프레임")["holes"]}
_W17 = float(_h27["h13"][0] - _h27["h1"][0])   # 판의 1칸 ↔ 7칸 구멍 거리
_R17 = np.column_stack([[0, 0, 1], [0, 1, 0], [-1, 0, 0]]).astype(float)   # 눕힌 2단블록: 긴 방향(로컬 x) → +Z, 구멍 위
B17A = s17.place("2단블록", _R17, (-_W17 / 2, float(_half("2단블록", _R17)[1]), 0))
B17B = s17.place_next("2단블록", _R17, "h1", B17A, "h1", offset=(_W17, 0, 0))
B17A.extra["noGuide"] = True; B17B.extra["noGuide"] = True   # 새 작업대의 바탕 블록
RV17 = mv.rivets(s17, B17A, ["h1", "h2"]) + mv.rivets(s17, B17B, ["h1", "h2"])
P17 = mv.plate_on_rivets(s17, "27프레임", np.eye(3), RV17, ["h1", "h2", "h13", "h14"])
A.steps[16].cam = (-0.77, 0.98, False, None, None, None); A.steps[16].camSrc = "fit"

# ── 18 ── 교재 63쪽 18: 새 부품 없음. 17번 묶음(말풍선 17)을 세워(27프레임 바깥면 = +Z, 2단블록 끝 돌기 p2 가 위) 아래에서 올려 16번 37프레임 앞줄 1·7칸(h3·h21)에 끼운다. 링 2·화살표 2.
s18 = SKEL[17]; s18.kw.pop("noPart", None); s18.kw["madeNoPart"] = True; s18.kw["noPart"] = True
s18.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 9)}   # auto_hover 가 보관한 앞 번호를 장애물로 읽지 않게 — 아래 04 창고 정리가 다시 적는다
s18.note = "[교재 18] 17번에서 만든 판을 세워 2단블록의 끝 돌기를 브라켓 판의 앞줄 1번째·7번째 칸에 아래에서 끼워요."
_R18 = np.column_stack([[1, 0, 0], [0, 0, 1], [0, -1, 0]]).astype(float)   # +Y → +Z, +Z → -Y
_old18 = (B17A.p.copy(), B17A.R.copy()); B17A.p, B17A.R = _R18 @ B17A.p, _R18 @ B17A.R
_sh18 = merge_shift(B17A, "p2", P15, "h3")
B17A.p, B17A.R = _old18
s18.move_made(Group("17번 묶음", [B17A, B17B] + RV17 + [P17]), _R18, pivot=(0.0, 0.0, 0.0), shift=tuple(_sh18), dir=[0, -1, 0], group="18up", marks="auto")
A.steps[17].cam = (-0.78, 0.91, False, None, None, None); A.steps[17].camSrc = "fit"

# ── 19 ── 교재 63쪽 19: 왼쪽 3단블록(BK14[0])의 바깥(-X) 옆 구멍 위 2칸(h3 맨 위·h2)에 리벳 2, 세운 215프레임(긴 방향 +Z, 두 줄 = 위·아래)을 왼쪽에서: 1칸 두 줄 = 리벳, 3칸 두 줄 = 18번 2단블록의 옆 돌기 p3(위)·p4(아래). 링 4.
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 9)}   # auto_hover 가 보관한 앞 번호를 장애물로 읽지 않게 — 아래 04 창고 정리가 다시 적는다
s19.note = "[교재 19] 리벳 2개가 필요해요. 왼쪽 3단블록 바깥 옆 구멍의 위 2칸에 리벳을 꽂고, 215프레임을 세워 왼쪽에서 끼워요. 1번째 칸은 리벳, 3번째 칸은 2단블록의 옆 돌기에 들어가요."
_Rr19 = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]], float)   # 리벳 로컬 -y(p1) → +X(블록 쪽), p2 → -X
RV19 = [s19.attach("리벳", _Rr19, {"p1": (BK14[0], _h)}, rivet=True, joinOrder=1) for _h in ("h3", "h2")]
_Rf19 = np.column_stack([[0, 0, 1], [-1, 0, 0], [0, -1, 0]]).astype(float)   # 215프레임: 긴 방향 +Z(h1 = 뒤 끝), 두께 X, h1~h15 = 윗줄
F19 = s19.recv("215프레임", _Rf19, {"h1": (RV19[0], "p2"), "h16": (RV19[1], "p2"), "h3": (B17A, "p3"), "h18": (B17A, "p4")}, hostPose=True, joinOrder=2)
A.steps[18].cam = (-0.94, 1.16, False, None, None, None); A.steps[18].camSrc = "fit"

# ── 20 ── 교재 63쪽 20: 새 창고(3). 왼쪽 3단블록(L3)·2단블록(L2)·2단블록(R2)·3단블록(R3)이 X 한 줄. 옆 돌기는 위·아래. L2 -X 끝 돌기 → L3 구멍 h3, R3 구멍 h3 ← R2 +X 끝 돌기. 좌우 거울 L 자 묶음 2개.
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 20)}   # auto_hover 가 보관한 앞 번호를 장애물로 읽지 않게 — 아래 04 창고 정리가 다시 적는다
s20.note = "[교재 20] 3단블록 2개와 2단블록 2개를 눕혀요. 왼쪽 2단블록의 끝 돌기는 왼쪽 3단블록 옆 구멍에, 오른쪽 3단블록의 옆 구멍은 오른쪽 2단블록 끝 돌기에 끼워 ㄴ 모양을 2개 만들어요."
_R3b = np.column_stack([[0, 0, 1], [1, 0, 0], [0, 1, 0]]).astype(float)   # 3단블록: 긴 방향 Z, 구멍 X, 옆 돌기 위·아래
_R2b = np.column_stack([[1, 0, 0], [0, 0, -1], [0, 1, 0]]).astype(float)   # 2단블록: 긴 방향 X, 구멍 Z, 옆 돌기 위·아래
L3 = s20.place("3단블록", _R3b, (0, float(_half("3단블록", _R3b)[1]), 0))
L2 = s20.attach("2단블록", _R2b, {"p2": (L3, "h3")}, joinOrder=1)
_len2 = float(partlib.get("2단블록")["size"][0])   # 2단블록 긴 길이
_gap20 = _len2 + mv.auto_hover.__defaults__[0]   # L2 가 뜨는 거리(auto_hover 규칙: 자기 길이 + 기본 간격)
_tip20 = 2 * float(partlib.get("2단블록")["pegs"][0]["len"])   # 두 끝 돌기 사이 틈 = 돌기 길이 2개(책 20 가운데 틈)
R2 = s20.place_next("2단블록", _R2b, "h1", L2, "h1", offset=(_gap20 + _len2 + _tip20, 0, 0))
L3.extra["noGuide"] = True; R2.extra["noGuide"] = True   # 새 작업대의 바탕 블록
R3 = s20.recv("3단블록", _R3b, {"h3": (R2, "p1")}, joinOrder=1)
A.steps[19].cam = (0.85, 0.98, False, None, None, None); A.steps[19].camSrc = "fit"

# ── 21 ── 교재 64쪽 21: 37프레임(긴 7칸 = X, h3 = 왼쪽 가까운 모서리)을 눕히고 20번 두 ㄴ 묶음이 위에서 내려온다. 링 8 = h1·h3·h6·h9 / h15·h18·h19·h21(3단블록 가운데 돌기 h2·h20 은 책에 가려 없음). 격자 P 0.36px.
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 20)}   # auto_hover 가 보관한 앞 번호를 장애물로 읽지 않게 — 아래 04 창고 정리가 다시 적는다
s21.note = "[교재 21] 검은 37프레임을 눕히고, 20번에서 만든 ㄴ 모양 블록 2개를 위에서 내려 끼워요."
F21 = s21.recv("37프레임", np.eye(3), {"h3": (L3, "p7")})   # 손 좌표 없이 왼쪽 묶음 돌기 밑에 계산(왼쪽 묶음 이동량 = 0, 오른쪽만 옆으로 온다)
F21.extra["noGuide"] = True   # 새 작업대의 바탕판(움직이는 것은 블록 묶음)
for _k in ("recv", "dir", "marks"): F21.extra.pop(_k, None)   # 위치만 recv 로 계산 — 바탕판은 움직이지 않는다(남기면 화면이 기본 띄움만큼 바닥 아래로 내린다)
F21.extra["skipMates"] = ["3단블록.p6"]   # 가운데 돌기(h2·h20)는 책에 링·화살표가 없다
_ent = lambda h: rnd(F21.hole(h)["pos"] - F21.hole(h)["dir"] * F21.hole(h)["len"] / 2)   # 프레임 윗면 구멍 입구
for _name, _grp, _lead, _peg, _hole, _marks in (
        ("21L", [L3, L2], L3, "p7", "h3", {id(L3): ("h1", "h3"), id(L2): ("h6", "h9")}),
        ("21R", [R2, R3], R3, "p7", "h21", {id(R2): ("h15", "h18"), id(R3): ("h19", "h21")})):
    s21.move_made(Group("20번 묶음 " + _name, _grp), np.eye(3), shift=tuple(merge_shift(_lead, _peg, F21, _hole)), dir=[0, 1, 0], group=_name,
                  marks={k: [_ent(h) for h in v] for k, v in _marks.items()})
A.steps[20].cam = (0.79, 0.76, False, None, None, None); A.steps[20].camSrc = "fit"

# ── 22 ── 교재 64쪽 22: 21번 묶음(창고 3 → 2)을 세워 +Z 끝에 가져온다. 왼쪽(-X) 기둥 R3 의 가운데 구멍 h2(책 '2칸' = 위에서 2번째) ↔ F19 h15(+Z 끝 윗줄). T축은 바깥(-X)에서 F19 → R3, 안쪽에 빨간 부시. 책 말풍선 21·19.
s22 = SKEL[21]; s22.kw.pop("noPart", None)
s22.note = "[교재 22] T축 1개와 부시 1개가 필요해요. 21번에서 만든 블록 틀을 세워, 215프레임 끝 윗줄 구멍과 블록 가운데 구멍(위에서 2번째 칸)을 겹치고 바깥에서 T축을 넣은 뒤 안쪽에 부시를 끼워요."
_R22 = np.array([[-1, 0, 0], [0, 0, -1], [0, -1, 0]], float)   # +Y → -Z(블록·돌기가 몸체 쪽), +Z → -Y(2단블록 줄이 맨 아래), +X → -X
_h15, _hr = F19.hole("h15"), R3.hole("h2")
_tg22 = np.array(_h15["pos"], float) + np.array(_h15["dir"], float) * (_h15["len"] + _hr["len"]) / 2   # R3 h2 가 앉을 자리 = F19 안쪽 면에 R3 바깥 면이 닿는 곳
_sh22 = _tg22 - _R22 @ np.array(_hr["pos"], float)
_mk22 = rnd(np.array(_h15["pos"], float) + np.array(_h15["dir"], float) * _h15["len"] / 2)   # F19 안쪽 구멍 입구 = R3 h2 화살표 끝
_bl22 = float(partlib.get("부시")["size"][1])   # 부시 길이
_hl3 = L3.hole("h2")
_in22 = (_R22 @ np.array(_hl3["pos"], float) + _sh22)[0] - _hl3["len"] / 2 - (_tg22[0] + _hr["len"] / 2)   # 두 기둥 사이 안쪽 폭(R3 안쪽 면 → L3 안쪽 면)
_Hbu22 = float(_in22 - 2 * _bl22)   # 부시가 뜨는 거리: 건너편 기둥 L3 에 걸리지 않는 안쪽
_Hmv22 = _Hbu22 / 2   # 블록 틀은 그 절반만 옆으로 떠서 부시가 틀 안쪽에 보인다
s22.move_made(Group("21번 묶음", [F21, L3, L2, R2, R3]), _R22, pivot=(0.0, 0.0, 0.0), shift=tuple(_sh22), dir=[1, 0, 0], hover=_Hmv22, group="22R", marks={id(R3): [_mk22]}, recv=(R3,))
_RT22 = np.column_stack([[0, -1, 0], [1, 0, 0], [0, 0, 1]]).astype(float)   # T축: 머리(-y) → -X, 십자 끝 → +X
T22 = s22.attach("T축", _RT22, {"p1": (F19, "h15")}, dir=[-1, 0, 0], joinOrder=1)
T22.extra["horizontal"] = True   # 가로로 꿰는 T축(접시 머리 위 검사 대상 아님)
BU22 = mv.on_shaft(s22, "부시", T22, [1, 0, 0], against=R3, joinOrder=2)
A.steps[21].cam = (-2.14, 0.99, False, None, None, None); A.steps[21].camSrc = "fit"

# ── 23 ── 교재 64쪽 23: 19번의 거울. 오른쪽 3단블록(BK14[2])의 바깥(+X) 옆 구멍 위 2칸(h3·h2)에 리벳 2, 세운 215프레임을 오른쪽에서: 1칸 두 줄 = 리벳, 3칸 두 줄 = 18번 오른쪽 2단블록의 +X 옆 돌기 p6(위)·p5(아래). 링 4.
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 리벳 2개가 필요해요. 오른쪽 3단블록 바깥 옆 구멍의 위 2칸에 리벳을 꽂고, 215프레임을 세워 오른쪽에서 끼워요. 1번째 칸은 리벳, 3번째 칸은 2단블록의 옆 돌기에 들어가요."
_Rr23 = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], float)   # 19번 리벳의 거울: p1 → -X(블록 쪽), p2 → +X
RV23 = [s23.attach("리벳", _Rr23, {"p1": (BK14[2], _h)}, rivet=True, joinOrder=1) for _h in ("h3", "h2")]
F23 = s23.recv("215프레임", _Rf19, {"h1": (RV23[0], "p2"), "h16": (RV23[1], "p2"), "h3": (B17B, "p6"), "h18": (B17B, "p5")}, hostPose=True, joinOrder=2)
A.steps[22].cam = (1.11, 1.00, False, None, None, None); A.steps[22].camSrc = "fit"

# ── 24 ── 교재 64쪽 24: 22번의 거울. T축을 바깥(+X)에서 F23 +Z 끝 윗줄 h15 → L3 가운데 구멍 h2(책 '2칸'), 안쪽에 부시.
s24 = SKEL[23]; s24.kw.pop("noPart", None)
s24.note = "[교재 24] T축 1개와 부시 1개가 필요해요. 215프레임 끝 윗줄 구멍과 블록 가운데 구멍(위에서 2번째 칸)을 겹치고 바깥에서 T축을 넣은 뒤 안쪽에 부시를 끼워요."
_RT24 = np.column_stack([[0, 1, 0], [-1, 0, 0], [0, 0, 1]]).astype(float)   # T축: 머리(-y) → +X, 십자 끝 → -X
T24 = s24.attach("T축", _RT24, {"p1": (F23, "h15")}, dir=[1, 0, 0], joinOrder=1)
T24.extra["horizontal"] = True
BU24 = mv.on_shaft(s24, "부시", T24, [-1, 0, 0], against=L3, joinOrder=2)
A.steps[23].cam = (2.10, 0.91, False, None, None, None); A.steps[23].camSrc = "fit"

# ── 25 ── 교재 64쪽 25: 새 부품 없음. 24번 묶음(창고 2 → 1, 9~24번 부품 전부)이 위에서 내려와 8번 묶음의 713프레임에 앉는다. 링 2 = 블록 틀 두 기둥의 아래 끝 돌기 → 713 +Z 끝에서 3번째 칸 1줄(h3, -X)·7줄(h81, +X).
s25 = SKEL[24]; s25.kw.pop("noPart", None); s25.kw["madeNoPart"] = True; s25.kw["noPart"] = True
s25.kw["hideMade"] = {"1:1": "메인보드 (42번에서 사용)"}   # auto_hover 가 숨긴 메인보드를 장애물로 읽지 않게
s25.note = "[교재 25] 24번까지 만든 버킷 팔을 위에서 내려, 블록 틀 두 기둥의 아래 돌기를 713프레임 앞 끝에서 3번째 칸의 양쪽 구멍에 끼워요. 서보모터 묶음이 두 팔 사이에 들어가요."
_G24 = Group("24번 묶음", [q for _k in range(8, 24) for q in A.steps[_k].parts])
_sh25 = merge_shift(L3, "p1", P713, "h81")
_mk25 = {id(_b): [rnd(P713.hole(_h)["pos"] - P713.hole(_h)["dir"] * P713.hole(_h)["len"] / 2)] for _b, _h in ((L3, "h81"), (R3, "h3"))}   # 책 화살표 2줄 = 기둥 아래 돌기 2곳
s25.move_made(_G24, np.eye(3), shift=tuple(_sh25), dir=[0, 1, 0], group="25down", recv=(P713,), marks=_mk25)
A.steps[24].cam = (1.00, 0.97, False, None, None, None); A.steps[24].camSrc = "fit"

# ── 26 ── 교재 64쪽 26: 새 창고(2). 흰 19프레임 2장 + 빨간 17프레임 1장을 X 로 나란히(긴 방향 Z, h1 = +Z 끝). 먼 흰(-X) 2·7칸 리벳 → 가운데 흰 2·7칸, 가운데 흰 3·8칸 리벳 → 빨강 1·6칸(빨강 = 가운데 흰 3~9칸).
s26 = SKEL[25]; s26.kw.pop("noPart", None)
s26.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 26)}   # auto_hover 가 보관한 앞 번호를 장애물로 읽지 않게 — 아래 04 창고 정리가 다시 적는다
s26.note = "[교재 26] 리벳 4개가 필요해요. 흰 막대 2개와 빨간 막대 1개를 나란히 겹쳐요. 뒤쪽 흰 막대의 2·7칸에 리벳을 꽂아 가운데 흰 막대를 끼우고, 가운데 흰 막대의 3·8칸에 리벳을 꽂아 빨간 막대를 끼워요."
_Rf26 = np.column_stack([[0, 0, -1], [1, 0, 0], [0, -1, 0]]).astype(float)   # 1줄 프레임: h1 = +Z 끝, 구멍 X
W26a = s26.place("19프레임", _Rf26, (0, float(_half("19프레임", _Rf26)[1]), 0))
RV26a = [s26.attach("리벳", _Rr23, {"p1": (W26a, _h)}, rivet=True, joinOrder=1) for _h in ("h2", "h7")]
W26b = s26.recv("19프레임", _Rf26, {"h2": (RV26a[0], "p2"), "h7": (RV26a[1], "p2")}, joinOrder=2, faceFromHole=True)
RV26b = [s26.attach("리벳", _Rr23, {"p1": (W26b, _h)}, rivet=True, joinOrder=3) for _h in ("h3", "h8")]
FR26 = s26.recv("17프레임", _Rf26, {"h1": (RV26b[0], "p2"), "h6": (RV26b[1], "p2")}, joinOrder=4, faceFromHole=True)
A.steps[25].cam = (2.20, 1.20, False, None, None, None); A.steps[25].camSrc = "eye"

# ── 27 ── 교재 65쪽 27: 26번 묶음(창고 2 → 1)을 1열브라켓 앞(+X)으로 가져와 T축(머리 = +X) → 빨강 7칸 → 가운데 흰 9칸 → 먼 흰 9칸 → 1열브라켓 윗구멍, 반대쪽(-X)에 부시.
s27 = SKEL[26]; s27.kw.pop("noPart", None)
s27.note = "[교재 27] T축 1개와 부시 1개가 필요해요. 26번 막대의 끝 구멍과 버킷의 흰 세로 막대 윗구멍을 맞추고, T축을 빨간 막대 쪽에서 넣은 뒤 반대쪽에 부시를 끼워요."
_h4 = BR15.hole("h4")
_tg27 = np.array(_h4["pos"], float) + np.array([1.0, 0, 0]) * (_h4["len"] + W26a.hole("h9")["len"]) / 2   # 먼 흰 h9 가 앉을 자리(브라켓 +X 면에 닿음)
_sh27 = _tg27 - np.array(W26a.hole("h9")["pos"], float)
_Hm27 = float(3 * partlib.get("19프레임")["size"][1] + mv.auto_hover.__defaults__[0])   # 26번 묶음이 옆으로 뜨는 거리 = 세 장 두께 + 기본 간격
_G26 = Group("26번 묶음", [W26a, W26b, FR26] + RV26a + RV26b)
s27.move_made(_G26, np.eye(3), shift=tuple(_sh27), dir=[1, 0, 0], hover=_Hm27, group="27beam", noGuide=True)
_RTx = np.column_stack([[0, 1, 0], [-1, 0, 0], [0, 0, 1]]).astype(float)   # T축: 머리(-y) → +X
T27 = s27.attach("T축", _RTx, {"p1": (FR26, "h7")}, dir=[1, 0, 0], joinOrder=1, hostPose=True)
T27.extra["horizontal"] = True; T27.extra["hover"] = _Hm27 + float(partlib.get("T축")["size"][1])   # 뜬 막대 바깥에서 시작
BU27 = mv.on_shaft(s27, "부시", T27, [-1, 0, 0], against=(BR15, "h4"), joinOrder=2, hostPose=True)   # 브라켓 상자 끝(발)이 아니라 구멍 면에 닿는다
A.steps[26].cam = (1.10, 1.05, False, None, None, None); A.steps[26].camSrc = "eye"

# ── 28 ── 교재 65쪽 28: 서보혼(돌기 p3·p4 = +X 바깥, hex = -X 서보 축 쪽, hex 가 아래) + 빨강 15프레임(바깥, 아래 3·2번째 칸에 돌기) + 8볼트(빨강 맨 아래 칸 → 서보혼 hex → 서보 출력축).
s28 = SKEL[27]; s28.kw.pop("noPart", None)
s28.note = "[교재 28] 서보혼 1개, 빨간 15프레임 1개, 8볼트 1개가 필요해요. 서보혼의 돌기 2개를 빨간 막대의 아래에서 2·3번째 칸에 끼우고, 서보혼 육각 구멍을 서보모터 축에 맞춰 8볼트로 고정해요."
_R28h = np.column_stack([[0, -1, 0], [-1, 0, 0], [0, 0, -1]]).astype(float)   # 서보혼: hex 아래, hex 입구(+y) → -X
_R28f = np.column_stack([[0, -1, 0], [1, 0, 0], [0, 0, 1]]).astype(float)   # 15프레임: h1 = 위, 구멍 X
HN28 = s28.recv("서보혼", _R28h, {"hex": (SV1, "p1")}, dir=[1, 0, 0], joinOrder=1, hostPose=True)
FR28 = s28.recv("15프레임", _R28f, {"h4": (HN28, "p4"), "h3": (HN28, "p3")}, dir=[1, 0, 0], joinOrder=2)
BT28 = s28.attach("8볼트", _Rr23, {"p1": (FR28, "h5")}, dir=[1, 0, 0], joinOrder=3)
BT28.extra["pegDepth"] = BT28.conn["pegs"][0]["len"]   # 화살표 꼬리(5_부품사전 볼트 ⑤)
A.steps[27].cam = (1.10, 1.05, False, None, None, None); A.steps[27].camSrc = "eye"

# ── 29 ── 교재 65쪽 29: T축(머리 = +X) → 빨강 15프레임 맨 위 → 서보혼 맨 위 h1 → 26번 묶음의 반대쪽 끝(흰 1칸 2장), 반대쪽에 부시.
#   책 그림의 연결이 닫히려면(막대 길이 80, 서보혼 세로) 버킷 팔이 22·24번 T축 둘레로 조금 들려야 한다 — 각도는 결합 거리에서 계산한다(손값 아님). 책에 이 이동 화살표는 없다.
s29 = SKEL[28]; s29.kw.pop("noPart", None)
s29.note = "[교재 29] T축 1개와 부시 1개가 필요해요. 빨간 막대와 서보혼의 맨 위 구멍에 T축을 넣어 26번 막대의 다른 쪽 끝을 연결하고 반대쪽에 부시를 끼워요."
_Cp = np.array(F19.hole("h15")["pos"], float)   # 팔 축(22번 T축)의 y·z
_Hp = np.array(HN28.hole("h1")["pos"], float)
_Bp = np.array(BR15.hole("h4")["pos"], float)
_L29 = float(np.linalg.norm(W26a.hole("h1")["pos"] - W26a.hole("h9")["pos"]))
_Rx = lambda t: np.array([[1, 0, 0], [0, np.cos(t), -np.sin(t)], [0, np.sin(t), np.cos(t)]])
_rot = lambda t: _Cp + _Rx(t) @ (_Bp - _Cp)   # 팔이 t 만큼 돈 뒤의 브라켓 윗구멍
_dist = lambda t: float(np.linalg.norm((_rot(t) - _Hp)[1:]) - _L29)
_ts = np.radians(np.arange(-45.0, 45.01, 0.25))
_br = [(a, b) for a, b in zip(_ts[:-1], _ts[1:]) if _dist(a) * _dist(b) <= 0]
_a, _b = min(_br, key=lambda ab: abs(ab[0]))
for _ in range(60):
    _m = (_a + _b) / 2
    if _dist(_a) * _dist(_m) <= 0: _b = _m
    else: _a = _m
_th29 = (_a + _b) / 2
_B2 = _rot(_th29)
_ARM = Group("버킷 팔", [q for _k in list(range(8, 19)) + [22] for q in A.steps[_k].parts] + [T27, BU27])
s29.move_made(_ARM, _Rx(_th29), pivot=tuple(_Cp), dir=[0, 1, 0], hover=0.01, group="29arm", noGuide=True)
_P1 = np.array(W26a.hole("h1")["pos"], float); _P9 = np.array(W26a.hole("h9")["pos"], float)
_v0 = (_P9 - _P1)[1:]; _v1 = (_B2 - _Hp)[1:]
_ph = float(np.arctan2(_v1[1], _v1[0]) - np.arctan2(_v0[1], _v0[0]))
_shb = np.array([0.0, _Hp[1] - _P1[1], _Hp[2] - _P1[2]])
s29.move_made(_G26, _Rx(_ph), pivot=tuple(_P1), shift=tuple(_shb), dir=[0, 1, 0], hover=0.01, group="29beam", noGuide=True)
T29 = s29.attach("T축", _RTx, {"p1": (FR28, "h1")}, dir=[1, 0, 0], joinOrder=1)
T29.extra["horizontal"] = True
BU29 = mv.on_shaft(s29, "부시", T29, [-1, 0, 0], against=W26a, joinOrder=2)
A.steps[28].cam = (0.70, 1.00, False, None, None, None); A.steps[28].camSrc = "eye"

# ── 30 ── 교재 65쪽 30: 새 창고(2). 같은 바퀴 묶음 2벌(책에 나란히 = 두 벌 모두). 한 벌 = 세운 축 → 큰기어 → 데코바퀴(모델 +y 위) → 부시(맨 위, 축 끝이 조금 나옴). 초록 링 3/벌.
s30 = SKEL[29]; s30.kw.pop("noPart", None)
s30.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 30)}   # auto_hover 가 보관한 앞 번호를 장애물로 읽지 않게 — 아래 04 창고 정리가 다시 적는다
s30.note = "[교재 30] 큰 기어 2개, 작은 검은 바퀴 2개, 축 2개, 부시 2개가 필요해요. 세운 축에 큰 기어, 바퀴, 빨간 부시 순서로 위에서 끼워요. 같은 것을 2벌 만들어요."
_R30g = euler_to_R([0, 45, 0])   # 큰기어: 축 +Y, 작은 구멍 4개가 책처럼 대각선
_R30w = np.eye(3)   # 데코바퀴: 모델 +y 면이 위(축에 끼우면 바깥) — 사용자 지적 2026-12-28 "바퀴 뒤집어져 있어"
_dx30 = 1.5 * float(partlib.get("데코바퀴")["size"][0])   # 두 벌 사이(바퀴 지름의 1.5배 — 책 그림 간격)
_W30 = []
for _sx in (-1.0, 1.0):
    _ax = s30.place("축", np.eye(3), (_sx * _dx30 / 2, float(_half("축", np.eye(3))[1]), 0))
    _gr = mv.on_shaft(s30, "큰기어", _ax, [0, 1, 0], R=_R30g, hole="h3", joinOrder=1)
    _wh = mv.on_shaft(s30, "데코바퀴", _ax, [0, 1, 0], R=_R30w, against=_gr, joinOrder=2)
    _bu = mv.on_shaft(s30, "부시", _ax, [0, 1, 0], against=_wh, joinOrder=3)
    _lb = float(partlib.get("부시")["size"][1])   # 축 끝이 부시 밖으로 나오는 길이 = 부시 한 길이(책 31 눈 비교, ⚠)
    _dy = mv.slide_end(_bu, [0, 1, 0], float(_ax.p[1] + _half("축", _ax.R)[1]) - _lb)   # 쌓인 것을 축 윗끝 쪽으로(긴 쪽은 기어 아래 = 본체 옆벽·안쪽 부시용, G21)
    mv.slide_stack((_gr, _wh), ("h3", "h1"), [0, 1, 0], _dy)   # 기어·바퀴를 부시와 같은 거리만큼, 화살표 끝도 함께
    mv.slide_stack((_bu,), ("h1",), [0, 1, 0], 0.0)
    _gr.extra["hover"] = float(_ax.p[1] + _half("축", _ax.R)[1] - (_gr.p[1] - _half("큰기어", _gr.R)[1])) + mv.auto_hover.__defaults__[0]   # 기어가 축 끝을 완전히 벗어나 뜨게(책) — 바퀴·부시는 auto_hover 가 그 바깥에 쌓는다
    _W30.append((_ax, _gr, _wh, _bu))
A.steps[29].cam = (-0.34, 1.03, False, None, None, None); A.steps[29].camSrc = "eye"

# 24번 부시 띄움 값(31번 뒤집기 전 자리로 계산): L3 안쪽 면에서 22번 T축 끝까지의 빈틈 안
_bl22 = float(partlib.get("부시")["size"][1])
_hl24 = L3.hole("h2")
_x24 = np.abs(T22.R) @ (np.array(partlib.get("T축")["size"], float) / 2)
_Hbu24 = float(np.array(_hl24["pos"], float)[0] - _hl24["len"] / 2 - 2 * _bl22 - (T22.p[0] + _x24[0]))   # 22번처럼 부시 한 길이만큼 남긴다

# ── 31 ── 교재 65쪽 31: "29 뒤집기"(본체를 Z 둘레 180°) 한 다음 30번 바퀴 묶음 1벌(창고 2)을 모터 반대쪽 끝 옆벽(315프레임 윗면 2칸 = z -60)에 바깥에서 끼우고, 안쪽 35프레임 면에 빨간 부시 1개.
#   카메라·칸: 블록·모터 윗돌기 8점 mkfit3d(2.2px) → 링(354,274) = 벽 끝에서 2번째 칸의 위 줄. 큰기어가 벽에 닿고 바퀴·부시는 바깥. 책 화살표 = 축 → 벽 구멍, 부시.
s31 = SKEL[30]; s31.kw.pop("noPart", None)
s31.kw["hideMade"] = {**{"30:%d" % _i: "둘째 바퀴 묶음(32번에서 사용)" for _i in range(4, 8)}, "1:1": "메인보드 (42번에서 사용)"}   # auto_hover 가 숨긴 부품을 장애물로 읽지 않게 — 아래 04 창고 정리에도 같이 적는다
s31.kw["bookMark"] = {"type": "flip", "label": "29 뒤집기"}
s31.note = "[교재 31] 부시 1개가 필요해요. 29번까지 만든 몸체를 뒤집고, 30번에서 만든 바퀴 1개를 옆벽 끝에서 2번째 칸 구멍에 바깥에서 끼운 다음 안쪽에 빨간 부시를 끼워요."
_BODY = [q for _k in range(0, 29) for _j, q in enumerate(A.steps[_k].parts) if (_k, _j) != (0, 1)]   # 1~29번 전부(메인보드 제외)
_H31 = max(float(q.p[1] + (np.abs(q.R) @ (np.array(partlib.get(q.n)["size"], float) / 2))[1]) for q in _BODY)   # 가장 높은 곳 → 뒤집으면 바닥
s31.move_made(Group("본체", _BODY), np.diag([-1.0, -1.0, 1.0]), pivot=(0.0, 0.0, 0.0), shift=(0.0, _H31, 0.0), dir=[0, 1, 0], hover=0.01, group="31flip", noGuide=True)
_ax31, _gr31, _wh31, _bu31 = _W30[0]
_R31 = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]], float)   # 축 +Y → -X(바깥): 부시가 바깥, 긴 쪽이 벽 안으로
_wall = RW.hole("h6")   # 옆벽 끝(블록 쪽)에서 2번째 칸, 뒤집힌 화면의 위 줄
_nw = np.array([-1.0, 0.0, 0.0])   # 벽 바깥 방향
_gh = _gr31.hole("h3")
_tg31 = np.array(_wall["pos"], float) + _nw * (_wall["len"] + _gh["len"]) / 2   # 큰기어 중심 = 벽 바깥 면 + 기어 반 두께
_sh31 = _tg31 - _R31 @ np.array(_gh["pos"], float)
_tip31 = float(np.dot(_R31 @ _ax31.p + _sh31, -_nw)) + float(_half("축", np.eye(3))[1])   # 옆벽 안으로 들어간 축 끝
_Hw31 = _tip31 - float(np.dot(np.array(_wall["pos"], float), -_nw)) + float(_wall["len"]) / 2 + mv.auto_hover.__defaults__[0]   # 축 끝이 벽 바깥 면을 벗어나고 기본 간격
_mk31 = rnd(np.array(_wall["pos"], float) + _nw * _wall["len"] / 2)   # 화살표 끝 = 벽 구멍 바깥 입구
s31.move_made(Group("30번 바퀴 1벌", [_ax31, _gr31, _wh31, _bu31]), _R31, pivot=(0.0, 0.0, 0.0), shift=tuple(_sh31), dir=list(_nw), hover=_Hw31, group="31wheel", marks={id(_ax31): [_mk31]})
BU31 = mv.on_shaft(s31, "부시", _ax31, [1, 0, 0], against=FR, hostPose=True, joinOrder=2)
A.steps[30].cam = (-0.95, 0.99, False, None, None, None); A.steps[30].camSrc = "fit"

# ── 32 ── 교재 65쪽 32: 30번 바퀴 둘째 벌(창고 2 → 1)을 31번 반대쪽 옆벽(+X) 같은 칸에 바깥에서 끼우고, 안쪽 35프레임 면에 빨간 부시 1개(31번 부시와 마주 봄).
#   31번을 X 로 거울: 큰기어가 벽쪽, 바퀴·30번 부시가 바깥. 책 링 = 벽 구멍 2곳 + 안쪽 부시.
s32 = SKEL[31]; s32.kw.pop("noPart", None)
s32.kw["hideMade"] = {"1:1": "메인보드 (42번에서 사용)"}
s32.note = "[교재 32] 부시 1개가 필요해요. 30번에서 만든 남은 바퀴 1개를 반대쪽 옆벽의 같은 칸 구멍에 바깥에서 끼운 다음 안쪽에 빨간 부시를 끼워요."
_ax32, _gr32, _wh32, _bu32 = _W30[1]
_R32 = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], float)   # 축 +Y → +X(바깥)
_wall32 = LW.hole("h6")   # 31번 RW.h6 과 같은 칸의 반대쪽 벽
_nw32 = np.array([1.0, 0.0, 0.0])
_gh32 = _gr32.hole("h3")
_tg32 = np.array(_wall32["pos"], float) + _nw32 * (_wall32["len"] + _gh32["len"]) / 2
_sh32 = _tg32 - _R32 @ np.array(_gh32["pos"], float)
_tip32 = float(np.dot(_R32 @ _ax32.p + _sh32, -_nw32)) + float(_half("축", np.eye(3))[1])
_Hw32 = _tip32 - float(np.dot(np.array(_wall32["pos"], float), -_nw32)) + float(_wall32["len"]) / 2 + mv.auto_hover.__defaults__[0]
_mk32 = rnd(np.array(_wall32["pos"], float) + _nw32 * _wall32["len"] / 2)
s32.move_made(Group("30번 바퀴 둘째 벌", [_ax32, _gr32, _wh32, _bu32]), _R32, pivot=(0.0, 0.0, 0.0), shift=tuple(_sh32), dir=list(_nw32), hover=_Hw32, group="32wheel", marks={id(_ax32): [_mk32]})
BU32 = mv.on_shaft(s32, "부시", _ax32, [-1, 0, 0], against=FL, hostPose=True, joinOrder=2)
A.steps[31].cam = (0.95, 0.78, False, None, None, None); A.steps[31].camSrc = "fit"

# ── 33 ── 교재 65쪽 33: 27프레임 2장을 위에서. 하나는 좌우 옆벽 끝 블록 윗돌기(z -30, 양끝 1·7칸)에, 하나는 DC모터 윗돌기 1개씩(z 60, 2·6칸)에 가로로. 줄(±5)은 33_F 카메라 투영으로 판 윤곽이 책과 맞는 쪽.
s33 = SKEL[32]; s33.kw.pop("noPart", None)
s33.kw["hideMade"] = {"1:1": "메인보드 (42번에서 사용)"}
s33.note = "[교재 33] 27프레임 2개가 필요해요. 하나는 양쪽 옆벽 끝 블록의 윗돌기에, 하나는 DC모터의 윗돌기에 가로로 끼워요."
FW33 = mv.plate_on(s33, "27프레임", np.eye(3), [(BKR[1], "p2", "h2"), (BKL[1], "p2", "h14")], hostPose=True, joinOrder=1)
FM33 = mv.plate_on(s33, "27프레임", np.eye(3), [(MT2, "p6", "h3"), (MT1, "p4", "h11")], hostPose=True, joinOrder=1)
A.steps[32].cam = (-0.68, 0.93, False, None, None, None); A.steps[32].camSrc = "fit"

# ── 34 ── 교재 66쪽 34: "33 뒤집기"(본체를 Z 둘레 180° — 31번을 되돌려 윗면이 위) 한 다음 37프레임 1장을 DC모터 윗돌기 2개(모터당 1개)에 가로로. 링 = 판 먼 줄(-Z) 2·6칸 + 모터 끝 쪽 돌기.
s34 = SKEL[33]; s34.kw.pop("noPart", None)
s34.kw["hideMade"] = {"1:1": "메인보드 (42번에서 사용)"}
s34.kw["bookMark"] = {"type": "flip", "label": "33 뒤집기"}
s34.note = "[교재 34] 37프레임 1개가 필요해요. 33번까지 만든 몸체를 다시 뒤집고, 37프레임을 두 DC모터의 윗돌기에 가로로 끼워요."
_BODY34 = [q for _k in range(0, 33) for _j, q in enumerate(A.steps[_k].parts) if (_k, _j) != (0, 1)]
_H34 = max(float(q.p[1] + (np.abs(q.R) @ (np.array(partlib.get(q.n)["size"], float) / 2))[1]) for q in _BODY34)   # 가장 높은 곳 → 뒤집으면 바닥
s34.move_made(Group("본체", _BODY34), np.diag([-1.0, -1.0, 1.0]), pivot=(0.0, 0.0, 0.0), shift=(0.0, _H34, 0.0), dir=[0, 1, 0], hover=0.01, group="34flip", noGuide=True)
F34 = mv.plate_on(s34, "37프레임", np.eye(3), [(MT1, "p6", "h4"), (MT2, "p4", "h16")], hostPose=True)
A.steps[33].cam = (-0.72, 1.00, False, None, None, None); A.steps[33].camSrc = "eye"

# ── 35 ── 교재 66쪽 35: 새 창고(2). 세운 3단블록 2개(윗돌기 위·밑 아래, 옆 돌기는 앞 +Z)에 세운 37프레임(가로 7칸 X × 높이 3줄)을 앞에서 끼운다. 링 = 판 네 모서리 구멍(1·7열, 1·3줄) + 블록 옆 돌기 4.
s35 = SKEL[34]; s35.kw.pop("noPart", None)
s35.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 35)}   # auto_hover 가 보관한 앞 번호를 장애물로 읽지 않게 — 아래 04 창고 정리가 다시 적는다
s35.note = "[교재 35] 37프레임 1개와 3단블록 2개가 필요해요. 3단블록 2개를 세우고, 옆 돌기를 37프레임의 네 모서리 구멍에 끼워요."
_R35b = np.column_stack([[0, 1, 0], [-1, 0, 0], [0, 0, 1]]).astype(float)   # 3단블록: 긴 방향 +Y, 옆 돌기 p3~p5 앞(+Z), 구멍 축 X
_R35f = np.column_stack([[1, 0, 0], [0, 0, 1], [0, -1, 0]]).astype(float)   # 37프레임: 긴 방향 X, 줄1(h1) 위, 두께 Z
_h35 = {h["id"]: np.array(h["pos"], float) for h in partlib.get("37프레임")["holes"]}
BL35 = s35.place("3단블록", _R35b, (float(_h35["h1"][0]), float(_half("3단블록", _R35b)[1]), 0))
BR35 = s35.place_next("3단블록", _R35b, "h2", BL35, "h2", offset=(float(_h35["h19"][0] - _h35["h1"][0]), 0, 0))
BL35.extra["noGuide"] = True; BR35.extra["noGuide"] = True   # 새 작업대의 바탕 블록(움직이는 것은 판)
F35 = s35.recv("37프레임", _R35f, {"h1": (BL35, "p3"), "h3": (BL35, "p5"), "h19": (BR35, "p3"), "h21": (BR35, "p5")})
F35.extra["skipMates"] = ["3단블록.p4"]   # 가운데 돌기(h2·h20)는 책에 링·화살표가 없다
A.steps[34].cam = (-0.63, 0.94, False, None, None, None); A.steps[34].camSrc = "fit"

# ── 36 ── 교재 66쪽 36: 35번 묶음(창고 2 → 1)을 34번 누운 37프레임 위에 내려 끼운다. 블록 2개의 밑 돌기 p2 → 판 +Z 줄 1·7칸(h3·h21, 격자 U 1.88px 의 1.3·7.3). 새 부품 없음.
s36 = SKEL[35]; s36.kw.pop("noPart", None); s36.kw["madeNoPart"] = True; s36.kw["noPart"] = True
s36.kw["hideMade"] = {"1:1": "메인보드 (42번에서 사용)"}
s36.note = "[교재 36] 35번에서 만든 묶음을 34번에서 끼운 37프레임 위에 내려 끼워요. 3단블록 2개의 밑 돌기가 판 양끝 구멍에 들어가요."
_d36 = merge_shift(BL35, "p2", F34, "h3")
s36.move_made(Group("35번 묶음", [BL35, BR35, F35]), np.eye(3), shift=tuple(_d36), dir=[0, 1, 0], group="36down", marks="auto")
A.steps[35].cam = (-0.80, 0.85, False, None, None, None); A.steps[35].camSrc = "fit"

# ── 37 ── 교재 66쪽 37: 모터 쪽 끝에서 2번째 칸 가운데 줄(격자 W 링 2.2) = 왼쪽 벽 h41 구멍에 축을 바깥에서(-X) 끼워 DC모터 십자 구멍까지, 벽 바깥에 빨간 부시 1개.
s37 = SKEL[36]; s37.kw.pop("noPart", None)
s37.kw["hideMade"] = {"1:1": "메인보드 (42번에서 사용)"}
s37.note = "[교재 37] 축 1개와 부시 1개가 필요해요. 모터 쪽 옆벽 구멍에 빨간 부시를 끼운 축을 바깥에서 끼워 DC모터까지 넣어요."
AX37 = s37.attach("축", np.column_stack([[0, -1, 0], [1, 0, 0], [0, 0, 1]]).astype(float), {"p1": (MT1, "cross")}, dir=[-1, 0, 0], hostPose=True, joinOrder=2)
AX37.extra["horizontal"] = True
mv.slide_end(AX37, [1, 0, 0], float(MT1.hole("cross")["pos"][0]) + 10.0)   # 안쪽 끝 = 모터 십자 구멍 입구에서 10mm(깊이는 추정, 38번 책 축 길이로 맞춤)
BU37 = mv.on_shaft(s37, "부시", AX37, [-1, 0, 0], against=LW, hostPose=True, joinOrder=1)
_mk37 = rnd(np.array(LW.hole("h41")["pos"], float) - np.array([float(LW.hole("h41")["len"]) / 2, 0.0, 0.0]))   # 벽 h41 바깥 입구(책 37 링)
AX37.extra["marks"] = [_mk37]
AX37.extra["pegDepth"] = round(float(AX37.p[0] + _half("축", AX37.R)[0] - _mk37[0]), 3)   # 링에서 축 안쪽 끝까지(화살표 시작 = 떠 있는 축 끝)
A.steps[36].cam = (-0.86, 1.00, False, None, None, None); A.steps[36].camSrc = "fit"

# ── 38 ── 교재 66쪽 38: 37번 축 바깥 끝에서 중간바퀴(바퀴통 구멍)를 BU37 쪽으로, 그 바깥에 빨간 부시 2개. 링 = 바퀴 허브 구멍 + 부시 2개, 안내선은 축 끝으로.
def _wheel38(s, ax, bu_in, end):
    """38번(-X)·40번(+X 거울) 공용: end = 축 바깥 끝 방향. 바퀴는 허브 구멍 면(모델 -y)이 바깥, 부시 2개는 그 허브 면부터 차례로 닿는다."""
    wh = mv.on_shaft(s, "중간바퀴", ax, end, R=orient("중간바퀴", {"홀면 -y": "-X" if end[0] > 0 else "+X"}), against=bu_in, hostPose=True, joinOrder=1)
    # 파인 면(-y)이 몸 쪽: 테두리는 BU37 를 지나 벽 앞까지 가고, 부시에 닿는 것은 그 안쪽의 가운데 허브 끝(구멍 h1 의 -y 입구) — 테두리 면과 허브 끝의 차이만큼 더 들어간다
    _h = wh.hole("h1"); _hw = partlib.get("중간바퀴")["holes"][0]
    _in = -np.asarray(end, float) * (partlib.get("중간바퀴")["size"][1] / 2 + _hw["pos"][1] - _hw["len"] / 2)
    wh.p = np.asarray(wh.p, float) + _in
    wh.extra["faceMarks"] = [[round(float(x), 2) for x in np.asarray(m, float) + _in] for m in wh.extra["faceMarks"]]
    b1 = mv.on_shaft(s, "부시", ax, end, against=wh, hostPose=True, joinOrder=2)   # 바깥(살 보이는) 면에 닿는다 — 책 00·41: 빨간 부시 2개가 바퀴 면 밖으로 나온다
    b2 = mv.on_shaft(s, "부시", ax, end, against=b1, hostPose=True, joinOrder=3)
    # 결합 전: 바퀴 안쪽 면이 축 바깥 끝에서 바퀴 반지름 + 기본 간격만큼 더 바깥(책 38·40: 축 끝과 바퀴 사이에 틈). 부시 2개는 auto_hover 가 순서대로 그 바깥에 쌓는다.
    e = np.asarray(end, float)
    tip = float(np.dot(ax.p, e) + np.dot(_half("축", ax.R), np.abs(e)))
    inner = float(np.dot(wh.p, e) - np.dot(_half("중간바퀴", wh.R), np.abs(e)))
    wh.extra["hover"] = round(tip - inner + partlib.get("중간바퀴")["size"][0] / 2 + mv.auto_hover.__defaults__[0], 1)
    return wh, b1, b2
s38 = SKEL[37]; s38.kw.pop("noPart", None)
s38.kw["hideMade"] = {"1:1": "메인보드 (42번에서 사용)"}
s38.note = "[교재 38] 중간바퀴 1개와 부시 2개가 필요해요. 37번에서 끼운 축에 중간바퀴를 끼우고, 그 바깥에 빨간 부시 2개를 차례로 끼워요."
WH38, BU38a, BU38b = _wheel38(s38, AX37, BU37, [-1, 0, 0])
A.steps[37].cam = (-0.91, 1.13, False, None, None, None); A.steps[37].camSrc = "fit"

# ── 39 ── 교재 67쪽 39: 37번의 거울 — 오른쪽 벽(+X) 같은 칸(h41)에 부시 낀 축을 바깥에서 +X DC모터 십자 구멍까지.
s39 = SKEL[38]; s39.kw.pop("noPart", None)
s39.kw["hideMade"] = {"1:1": "메인보드 (42번에서 사용)"}
s39.note = "[교재 39] 축 1개와 부시 1개가 필요해요. 반대쪽 옆벽 같은 구멍에 빨간 부시를 끼운 축을 바깥에서 끼워 DC모터까지 넣어요."
AX39 = s39.attach("축", np.column_stack([[0, 1, 0], [-1, 0, 0], [0, 0, 1]]).astype(float), {"p1": (MT2, "cross")}, dir=[1, 0, 0], hostPose=True, joinOrder=2)
AX39.extra["horizontal"] = True
mv.slide_end(AX39, [-1, 0, 0], -(float(MT2.hole("cross")["pos"][0]) - 10.0))   # 안쪽 끝 = 모터 십자 구멍 입구에서 10mm(37번과 같은 깊이)
BU39 = mv.on_shaft(s39, "부시", AX39, [1, 0, 0], against=RW, hostPose=True, joinOrder=1)
_mk39 = rnd(np.array(RW.hole("h41")["pos"], float) + np.array([float(RW.hole("h41")["len"]) / 2, 0.0, 0.0]))   # 벽 h41 바깥 입구(책 39 링)
AX39.extra["marks"] = [_mk39]
AX39.extra["pegDepth"] = round(float(_mk39[0] - (AX39.p[0] - _half("축", AX39.R)[0])), 3)
A.steps[38].cam = (1.11, 0.98, False, None, None, None); A.steps[38].camSrc = "fit"

# ── 40 ── 교재 67쪽 40: 38번의 거울 — 39번 축에 중간바퀴(오목한 허브 면 바깥)와 빨간 부시 2개.
s40 = SKEL[39]; s40.kw.pop("noPart", None)
s40.kw["hideMade"] = {"1:1": "메인보드 (42번에서 사용)"}
s40.note = "[교재 40] 중간바퀴 1개와 부시 2개가 필요해요. 39번에서 끼운 축에 중간바퀴를 끼우고, 그 바깥에 빨간 부시 2개를 차례로 끼워요."
WH40, BU40a, BU40b = _wheel38(s40, AX39, BU39, [1, 0, 0])
A.steps[39].cam = (1.05, 1.05, False, None, None, None); A.steps[39].camSrc = "fit"

# ── 41 ── 교재 67쪽 41: 713프레임(13×7, 긴 방향 X)을 블록 윗돌기 4개에 위에서. 격자 P(0.44px) 링 = 4·10칸 × 1줄(앞 블록 2개)·6줄(뒤 끝 벽 블록 2개). 줄1 = 앞(-Z).
s41 = SKEL[40]; s41.kw.pop("noPart", None)
s41.kw["hideMade"] = {"1:1": "메인보드 (42번에서 사용)"}
s41.note = "[교재 41] 713프레임 1개가 필요해요. 713프레임을 바퀴 쪽 윗부분에 가로로 얹고, 블록 윗돌기 4개를 끼워요."
# 띄움 70 = 책 41 에서 읽은 값(7칸): 격자 P 91점으로 카메라를 풀고(fov 25, 0.25px) 뒤 돌기 링 (230,495)·(375,563) 에서 수직으로 판 구멍까지 = 69.0~69.5mm. auto_hover 최소 25 는 책 시점에서 돌기·선이 판에 가린다.
PL41 = mv.plate_on(s41, "713프레임", np.eye(3), [(L3, "p2", "h10"), (R3, "p2", "h4"), (BL35, "p1", "h69"), (BR35, "p1", "h75")], hostPose=True, hover=70)
A.steps[40].cam = (0.68, 0.78, False, None, None, None); A.steps[40].camSrc = "fit"

# ── 42 ── 교재 67쪽 42: 1번의 메인보드(OUTPUT 핀 면 = -Z 배토판 쪽)를 713프레임 위에서. 격자 P(1.68px) 링 = 7칸 3줄(h33)·5줄(h59). 리튬인산철 SET 는 3D 모델 없음.
s42 = SKEL[41]; s42.kw.pop("noPart", None); s42.kw["madeNoPart"] = True; s42.kw["noPart"] = True
s42.note = "[교재 42] 메인보드를 713프레임 위에서 내려, 아래 돌기 2개를 판 가운데 줄(7칸)의 앞에서 3번째·5번째 구멍에 끼워요. 리튬인산철 배터리 SET 도 준비해요."
s42.move_made(Group("메인보드", [MB1]), np.eye(3), shift=tuple(merge_shift(MB1, "p1", PL41, "h33")), dir=[0, 1, 0], group="42board", marks="auto")
A.steps[41].cam = (0.71, 0.89, False, None, None, None); A.steps[41].camSrc = "fit"

# ── 43 ── 교재 67쪽 43: ※ 케이블 연결 — 새 부품 없음. 서보 OUT 3, DC모터 2개 = 메인보드 양옆 L·R(선은 finalBands 까지, cubo_finish.connect 는 stepchecks 뒤).
s43 = SKEL[42]; s43.kw.pop("noPart", None); s43.kw["madeNoPart"] = True; s43.kw["noPart"] = True
s43.note = "[교재 43] 케이블을 연결해요. 서보모터는 메인보드 OUTPUT 3에, DC모터 2개는 메인보드 왼쪽(L MOTOR)과 오른쪽(R MOTOR)에 꽂아요."
s43.kw["bookMark"] = {"type": "caution", "label": "서보모터 OUTPUT 3 · ※ 케이블 연결"}
A.steps[42].cam = (0.3, 0.8, False, None, None, None); A.steps[42].camSrc = "eye"

mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
BU32.extra["hover"] = abs(float(BU32.p[0]))   # 32번 부시는 두 축 끝 사이(가운데 x 0)에서 시작 — 기본 띄움이면 반대편 31번 축 끝에 걸려 보인다(사용자 지적 2026-12-28)
BU22.extra["hover"] = _Hbu22
BU24.extra["hover"] = _Hbu24
for _nb, _fb in zip(NB12, FB12): _fb.extra["hover"] = _nb.extra["hover"]   # 12번: 먼 블록은 가까운 블록과 같은 높이로 뜬다(책 12)
for _q in BKL + [FL]: _q.extra["hover"] = LW.extra["hover"]   # 벽에 붙은 블록은 벽과 같은 거리, 35프레임도 같은 거리(더 띄우면 오른쪽 35프레임을 통과)
import asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
import stepchecks; stepchecks.apply(A, "bulldozer")
import cubo_finish as _cfn
_cfn.connect(A, {43: {"servo": "3", "motors": True}}, (1, 2))   # 43번 케이블 + 완성 화면(6번 MODE = 불 1·2번, design-assembly.js drive(6,[1,2])) — 자리 계산(lift) 뒤에 둔다
# 메인보드 쪽 DC모터 플러그·선 = L 빨강·R 파랑(5_부품사전, 사용자 2026-12-28). r 2.3 흰 플러그와 바로 다음 선, 메인보드 로컬 x −=L
for _bands in (A.steps[42].kw["bands"], A.meta["finalBands"]):
    _plug = [_i for _i, _b in enumerate(_bands) if _b["color"] == 0xffffff and _b["r"] == 2.3]
    assert len(_plug) == 2, "board_cables 모터 선 모양이 바뀜"
    for _i in _plug:
        _col = 0xef4444 if _bands[_i]["pts"][0][0] < MB1.p[0] else 0x38a3ff
        _bands[_i]["color"] = _bands[_i + 1]["color"] = _col
        _q0, _q1 = (np.array(_v, float) for _v in _bands[_i + 2]["pts"][:2]); _u = (_q1 - _q0) / np.linalg.norm(_q1 - _q0)   # 모터 흰 돌기 = 모터 선이 나오는 곳
        _bands.append({"pts": [(_q0 - 1.5 * _u).round(2).tolist(), (_q0 + 1.9 * _u).round(2).tolist()], "closed": False, "r": 2.75, "color": _col})   # 흰 돌기도 같은 색(5_부품사전)

# ── 03 부품 정리(1차) — 번호별 사용 부품(책 p60~67 그림). 서보혼·15프레임(28번)·리튬(42번)은 추정 ──
USED = {1: "서보모터 1, 메인보드 1 (영점 잡기 안내, 조립 아님 — 2번·42번에서 이 부품을 쓴다)", 2: "37프레임 1, 서보고정볼트 2", 3: "713프레임 1, 3단블록 1, 리벳 2, 12볼트 1, 너트 1", 4: "2단블록 2",
        5: "17프레임 2, 리벳 2", 6: "37프레임 1", 7: "315프레임 2, DC모터 2, 35프레임 2, 3단블록 4", 8: "없음(합치는 단계)",
        9: "713프레임 1, 1열브라켓 2, 리벳 2, 8볼트 2, 너트 2", 10: "27프레임 1, 17프레임 1, 59프레임 1, 리벳 8", 11: "8볼트 2, 너트 2",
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
         30: "창고 2에서 새로 조립 → 그룹 2 (바퀴 2개)", 31: "창고 2의 바퀴 1개를 창고 1로 가져와 합침", 32: "창고 2의 남은 바퀴 1개를 창고 1로 가져와 합침", 35: "창고 2에서 새로 조립 → 그룹 2",
         36: "창고 2의 그룹 2를 창고 1로 가져와 합침"}
for _n in range(1, 44):
    _kw = A.steps[_n - 1].kw; _kw["slot"] = _SLOT[_n]
    if _n in _HIST: _kw["history"] = _HIST[_n]
    _hide = {str(j): "보관 중" for j in range(1, _n) if j not in _VIS[_n]}
    if 1 < _n < 42 and 1 in _VIS[_n]: _hide["1:1"] = "메인보드 (42번에서 사용)"   # 1번에서 서보 다음에 메인보드를 놓는다
    if _n == 31: _hide.update({"30:%d" % _i: "둘째 바퀴 묶음(32번에서 사용)" for _i in range(4, 8)})
    if _hide: _kw["hideMade"] = _hide
    _show = [j for j in sorted(_VIS[_n]) if j < _n and _SLOT[j] != _SLOT[_n]]
    if _show: _kw["showMade"] = _show
A.meta["finalSlot"] = 0   # 완성 화면(44) = 창고 0, 띄움은 43번과 같게
A.meta.setdefault("lift", {})["44"] = A.meta.get("lift", {}).get("43", 0.0)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("bulldozer_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("bulldozer_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
