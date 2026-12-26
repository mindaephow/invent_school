# 큐보 4권 블레이드 배틀로봇(교재 10~16쪽) — 조립 프로그램(asmlib)으로 만든다.
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 24개 종류):
#   2단블록 4
#   3단블록 10
#   25프레임 4
#   215프레임 1
#   35프레임 2
#   37프레임 2
#   315프레임 4
#   59프레임 3
#   515프레임 3
#   리벳 24
#   부시 19
#   축 7
#   작은바퀴 2
#   큰기어 2
#   DC모터 2
#   메인보드 1
#   리모컨 1
#   중간바퀴 4
#   너트 1
#   12볼트 2
#   서보모터 1
#   서보고정볼트 1
#   둥근서보혼 1
#   리튬인산철 SET 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib import *

A = Asm("cubo-4-bladebattle", "블레이드 배틀로봇", "교재 10~16쪽 · 블레이드 배틀로봇 (1~33단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": -1.0, "phi": 0.9},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("bladebattle_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("bladebattle_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# 쪽 표: 10쪽 완성품·LIST·1~2 / 11쪽 3~8 / 12쪽 9~14 / 13쪽 15~20 / 14쪽 21~26 / 15쪽 27~32 / 16쪽 33+완성 (17쪽 작동방법, 18쪽 프로그램)
_PAGE = {**{n: 10 for n in (1, 2)}, **{n: 11 for n in range(3, 9)}, **{n: 12 for n in range(9, 15)}, **{n: 13 for n in range(15, 21)}, **{n: 14 for n in range(21, 27)}, **{n: 15 for n in range(27, 33)}, 33: 16}
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True) for _n in range(1, 34)]
for _k in range(1, 34): A.steps[_k - 1].cam = (-0.79, 0.95, False, None, None, None); A.steps[_k - 1].camSrc = "guess"

# 04 창고 정리(1차) — 책 그림 기준. 창고 1 = 몸통, 2 = 따로 만드는 판 묶음(6·10·11·13·14·23~29), 3 = 바퀴 묶음(12·21)
_SLOT = {**{n: 1 for n in range(1, 34)}, **{n: 2 for n in (6, 10, 11, 13, 14)}, 12: 3, 21: 3, **{n: 2 for n in range(23, 30)}}
_HIST = {1: "창고 1에서 시작", 6: "창고 2에서 새 묶음(옆판 315프레임과 3단블록)", 7: "창고 2의 6번 묶음을 창고 1 로 가져와 조립", 10: "창고 2에서 새 묶음(25프레임과 2단블록)",
         12: "창고 3에서 새 묶음(작은바퀴와 축)", 13: "창고 3의 바퀴를 창고 2 로 가져와 조립", 15: "창고 1에서 불러와서 조립", 16: "창고 2의 10~14번 묶음을 창고 1 로 가져와 조립",
         21: "창고 3에서 새 묶음(중간바퀴와 축)", 22: "창고 3의 바퀴를 창고 1 로 가져와 조립", 23: "창고 2에서 새 묶음(315프레임과 큰기어)", 30: "창고 2의 23~29번 묶음을 창고 1 로 가져와 조립"}
_HIDE = {6: range(1, 6), 10: range(1, 10), 11: range(1, 10), 12: range(1, 12), 13: range(1, 10), 14: range(1, 10), 15: range(10, 15), 21: range(1, 21), **{n: range(1, 23) for n in range(23, 30)}}
_SHOW = {7: [6], 13: [12], 14: [12], 16: [10, 11, 12, 13, 14], 22: [21], 30: list(range(23, 30))}
for _k in range(1, 34):
    _st = A.steps[_k - 1]; _st.kw["slot"] = _SLOT[_k]
    if _k in _HIST: _st.kw["history"] = _HIST[_k]
    if _k in _HIDE: _st.kw["hideMade"] = {str(j): True for j in _HIDE[_k]}
    if _k in _SHOW: _st.kw["showMade"] = _SHOW[_k]

import moves as mv, partlib


# ── 1 ── 교재 10쪽 1: 서보모터 영점 잡기 안내(결합 없음) — 메인보드(OUTPUT 3 단자 먼 쪽·노란 버튼 가까운 쪽)와 눕힌 서보모터(출력축·글자 면 위, 케이블 먼 쪽)를 나란히 보여 준다
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] ※ 서보모터 영점 잡기" + chr(10) + "- 케이블의 검정색 선이 화살표 방향에 위치하도록 연결" + chr(10) + "- 메인보드 OUT3에 서보모터를 연결한 다음 전원 켜기" + chr(10) + "- 영점 조절이 끝나면 메인보드와 분리한 다음 조립 진행"
def _foot1(n, R): return np.abs(np.array(R, float)) @ (np.array(partlib.get(n)["size"], float) / 2)
R_SV1 = np.diag([-1.0, 1.0, -1.0])
SV1 = s1.place("서보모터", R_SV1, (0, float(_foot1("서보모터", R_SV1)[1]), 0))
s1.kw["guideOnly"] = True
SV1.extra["loose"] = True
_fm1 = _foot1("메인보드", np.eye(3)); _fs1 = _foot1("서보모터", R_SV1)
MB1 = s1.place("메인보드", np.eye(3), (-float(_fm1[0] + _fs1[0]) - 40.0, float(_fm1[1]), 0))
MB1.extra["loose"] = True
for _k in range(2, 31): A.steps[_k - 1].kw.setdefault("hideMade", {})["1:%d" % s1.parts.index(MB1)] = "1번 메인보드(영점 뒤 분리, 31번 작업 때 같은 객체를 다시 올리고 그 번호부터 숨김을 뺀다)"   # 서보(SV1)는 2번에서 그대로 옮겨 쓴다
def _cable1():   # 5_부품사전 3P 케이블: OUTPUT 3 에 꽂은 잭 + 짧은 3선(검정·흰·흰) + 단자 색 테두리
    import cable3 as _c3
    base = np.array(MB1.p, float) + np.array([-13.0, 37.1 - 21.1 + 1.0, -23.5])
    rows = ((-2.5, 0x111111), (0.0, 0xffffff), (2.5, 0xffffff))
    r_ = lambda v: [round(float(c), 2) for c in v]
    out = [{"pts": [r_(base + [0, 0, dz]), r_(base + [0, 7, dz])], "closed": False, "r": 1.1, "color": 0x111111} for dz, _c in rows]
    out += [{"pts": [r_(base + [x, y, dz]) for x, y in ((0, 7), (0, 15), (3, 21), (10, 24))], "closed": False, "r": 0.9, "color": c} for dz, c in rows]
    return out + _c3.port_mark(MB1.p, MB1.R, "3", 0xf59e0b)
s1.kw["bands"] = _cable1()
s1.kw["bookMark"] = {"type": "caution", "label": "메인보드 OUT3에 서보모터를 연결한 다음 전원 켜기 · 영점 조절이 끝나면 메인보드와 분리한 다음 조립 진행"}
A.steps[0].cam = (0.03, 0.35, False, [[-118.0, 20.0, 0.0], [14.0, 20.0, 0.0]], None, None); A.steps[0].camSrc = "eye"   # ⚠ 카메라: 판·구멍 줄 없음

# ── 2 ── 교재 10쪽 2: 59프레임(9칸×5줄, 긴 방향 X). 초록 링 = 줄3 칸6·칸8(서보 돌기 p4·p2), 노랑 = 줄3 칸7(서보고정볼트). 서보는 판 아래(돌기 위), 케이블 +X(판 오른쪽 끝 바깥).
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.kw["bandsEnd"] = True
s2.note = "[교재 2] 흰 59프레임 아래에서 서보모터 돌기를 구멍 두 곳에 끼우고(케이블은 오른쪽), 가운데 구멍에 위에서 서보고정볼트를 넣어 조여요. 케이블 방향에 주의해요."
R_SV2 = orient("서보모터", {"돌기면 -y": "위", "홀면 +x": "+Z"})   # 로컬 +z(케이블) → +X
# 1번에서 영점을 잡은 서보(SV1)를 그대로 돌려 세워 바닥에 닿게 옮기고(자리 = 상자 반치수 차이), 판은 그 돌기에서 계산해 받는다(seated — 책에서 안 움직이는 쪽)
_sh2 = (0.0, float(_foot1("서보모터", R_SV2)[1] - _foot1("서보모터", R_SV1)[1]), 0.0)
_t2 = Part(SV1.n, R_SV2, SV1.p, s2, {})
_hv2 = mv._len_along(_t2, np.array([0.0, -1.0, 0.0])) + mv.auto_hover.__defaults__[0]   # 띄움 = auto_hover 와 같은 식(자기 길이 + 기본 간격)
s2.move_made(Group("서보모터", [SV1]), R_SV2 @ SV1.R.T, pivot=tuple(float(v) for v in SV1.p), shift=_sh2, dir=[0, -1, 0], hover=round(_hv2, 1), group="2servo")
PL2 = s2.recv("59프레임", np.eye(3), {"h38": (SV1, "p2"), "h33": (SV1, "p3"), "h28": (SV1, "p4")}, seated=True, noGuide=True, joinOrder=1)
s2.kw["moveMade"]["1:%d" % s1.parts.index(SV1)]["marks"] = join_marks(SV1, [PL2])   # 초록·노랑 링 = 판 구멍, 화살표 = 서보 돌기 끝에서
SV2 = SV1
BT2 = s2.attach("서보고정볼트", np.eye(3), {"p1": (PL2, "h33")}, dir=[0, 1, 0], joinOrder=2)

# ── 3 ── 교재 11쪽 3: 검은 515프레임(15칸×5줄) 오른쪽 끝 마름모(칸13·15 × 줄2·4)에 리벳 4개, 그 위에 2번 흰 판 묶음을 덮는다(흰 판 초록 링 = 칸1·3 × 줄2·4).
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 검은 515프레임 오른쪽 끝에 리벳 4개를 마름모 모양으로 꽂고, 2번에서 만든 흰 판을 위에서 덮어 끼워요."
BK3 = s3.place_rest("515프레임", np.eye(3), "h30", PL2, "h12", (0, -1, 0), seated=True, noGuide=True)   # 검은 판(책: 바탕, 화살표 없음) 칸15·줄2 가 흰 판 칸3·줄2 바로 아래(면이 맞닿음)
RV3 = mv.rivets(s3, BK3, ["h28", "h58", "h30", "h60"])   # 칸13 줄2·줄4, 칸15 줄2·줄4
for _r in RV3: _r.extra["joinOrder"] = 0.1   # 리벳 먼저, 흰 판 묶음(move_made = 순서 1)은 그 뒤에(규칙 '재생 순서')
BK3.extra["joinOrder"] = 0.05   # 바탕(안 움직임)은 리벳보다 앞 — 아니면 화면이 순서가 큰 검은 판을 '움직이는 쪽'으로 봐 리벳 화살표가 위로 뒤집힌다
_tip = lambda r: rnd(r.peg("p2")["pos"] + r.peg("p2")["dir"] * r.peg("p2")["len"] / 2)
_G2 = A.group("2번 흰 판 묶음", [PL2, SV2, BT2])
s3.move_made(_G2, np.eye(3), dir=[0, 1, 0], hover=2 * mv.plate_hover(), group="mm3white", marks={id(PL2): [_tip(r) for r in RV3]}, recv=[PL2])

# ── 4 ── 교재 11쪽 4: 흰 판 네 모서리에 리벳 4, 둘째 흰 59프레임을 덮고, 리벳 마름모 가운데(흰 칸2·줄3 = 검은 칸14·줄3)에 12볼트를 위에서 → 아래 너트.
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 흰 판 네 모서리에 리벳 4개를 꽂고 둘째 흰 59프레임을 덮어요. 가운데 구멍에 12볼트를 위에서 넣어 아래에서 너트로 조여요."
RV4 = mv.rivets(s4, PL2, ["h1", "h5", "h41", "h45"])
PL4 = mv.plate_on_rivets(s4, "59프레임", np.eye(3), RV4, ["h1", "h5", "h41", "h45"], faceFromHole=True)
BT4 = s4.attach("12볼트", np.eye(3), {"p1": (PL4, "h8")}, dir=[0, 1, 0], joinOrder=3); BT4.extra["pegDepth"] = BT4.conn["pegs"][0]["len"]
NUT4 = s4.attach("너트", np.eye(3), {"p1": (BK3, "h44")}, dir=[0, -1, 0], joinOrder=3, hover=2 * mv.plate_hover())   # 검은 판 아래에서 보이게(책처럼 멀리)

# ── 5 ── 교재 11쪽 5: 분홍 "4 뒤집기" — 4번 조립 전부를 긴 축(X) 180° 뒤집어 검은 515프레임이 위, 흰 판·서보가 +X 쪽. DC모터는 위에서 검은 판 자유 끝(-X) 3·5칸 × 줄3 (초록 링 2개).
#   모터 방향: 홀면 -y(구멍+빨간 십자) = +Z, 돌기면 +x(p3·p4) = 아래, 로컬 +z = +X(서보 쪽). 따라서 십자 쪽 p4 = 3칸, p3 = 5칸.
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 4번에서 만든 것을 뒤집어 검은 판이 위로 오게 한 뒤, DC모터의 돌기 2개를 검은 판 왼쪽 끝에서 3번째·5번째 칸 가운데 줄 구멍에 끼워요. 빨간 십자 구멍이 앞쪽 왼편에 보이게 해요."
_G4 = A.group("4번 조립", [q for q in A.parts if q.step.index <= 4 and q is not MB1])
_Rf5 = np.diag([1.0, -1.0, -1.0])   # 긴 축(X) 둘레 180°
_pv5 = _G4.center(); _lo5 = _G4.lowest()
_sv5 = [(q.p.copy(), q.R.copy()) for q in _G4.parts]
for _q in _G4.parts: _q.p = _Rf5 @ (_q.p - _pv5) + _pv5; _q.R = _Rf5 @ _q.R
_dy5 = float(_lo5 - _G4.lowest())   # 뒤집기 전과 같은 바닥 높이(계산값)
for _q, (_p0, _R0) in zip(_G4.parts, _sv5): _q.p, _q.R = _p0, _R0
s5.move_made(_G4, _Rf5, pivot=_pv5, shift=(0.0, _dy5, 0.0), dir=[0, 1, 0], hover=0.01, group="4번 뒤집기", noGuide=True)
s5.kw["bookMark"] = {"type": "flip", "label": "4 뒤집기"}
R_MOT5 = orient("DC모터", {"홀면 -y": "+Z", "돌기면 +x": "아래"})
MO5 = s5.attach("DC모터", R_MOT5, {"p4": (BK3, "h33"), "p3": (BK3, "h35")}, dir=[0, 1, 0])
A.steps[4].cam = (-0.47, 0.75, False, None, None, None); A.steps[4].camSrc = "fit"

for _k, _c in ((2, (-0.36, 0.89)), (3, (-0.49, 0.59)), (4, (-0.43, 0.71))):
    A.steps[_k - 1].cam = (_c[0], _c[1], False, None, None, None); A.steps[_k - 1].camSrc = "fit"

# ── 6 ── 교재 11쪽 6: 창고 2 새 묶음. 검은 315프레임 2장을 세워 마주 보게 하고 안쪽에 3단블록 8개(프레임당 4개). 블록 열 = 프레임 -X 끝부터 1·9·13·15칸(분홍 "5칸" = 9~13칸 포함 세기).
#   블록: 긴 방향 세로(위·아래 돌기), 구멍 축 X(8번 리벳이 -X 끝 면에 꽂힘), 옆 돌기 ±Z. 책 화살표 = 프레임이 블록 옆 돌기로(화살촉이 블록 쪽), 블록마다 위·아래 2곳(가운데 돌기는 같이 들어가지만 안 그림).
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 검은 315프레임 2개를 세워 마주 보게 하고, 안쪽에서 3단블록을 4개씩 옆돌기(위·아래)로 끼워요. 블록은 왼쪽 끝에서 1번째·9번째·13번째·15번째 칸(9~13번째는 5칸)."
R_B6 = orient("3단블록", {"돌기면 +x": "위", "홀면 +y": "+X"})
R_F6 = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, 1.0, 0.0]])   # 세운 판(X축 90°): 긴 방향 X, 줄 방향 세로, 두께 Z
_h6 = lambda c, r: BK3.hole("h%d" % ((r - 1) * 15 + c))["pos"]   # 7번에서 블록 아래 돌기가 들어갈 검은 515 구멍(줄 1·5) — 블록 간격을 여기서 읽는다
_C6 = (1, 9, 13, 15)
_x0 = -float(_h6(15, 1)[0] - _h6(1, 1)[0]) / 2; _z0 = float(_h6(1, 1)[2] - _h6(1, 5)[2]) / 2
_y0 = float(partlib.get("3단블록")["size"][0]) / 2   # 아래 돌기 끝이 바닥
BL6 = [s6.place("3단블록", R_B6, (_x0, _y0, _z0))]   # 새 창고 첫 부품(원점 중심)
for _r in (1, 5):
    for _c in _C6:
        if _r == 1 and _c == 1: continue
        _d = _h6(_c, _r) - _h6(1, 1)
        BL6.append(s6.place_next("3단블록", R_B6, "h2", BL6[0], "h2", offset=tuple(float(v) for v in _d)))
def _wall6(blocks, top, bot, mid):
    _lk = {}
    for _c, _b in zip(_C6, blocks):
        _lk["h%d" % ((_c - 1) * 3 + 1)] = (_b, top); _lk["h%d" % ((_c - 1) * 3 + 3)] = (_b, bot)
    f = s6.recv("315프레임", R_F6, _lk, joinOrder=1); f.extra["skipMates"] = ["3단블록.%s" % mid]; return f
FR6a = _wall6(BL6[:4], "p7", "p8", "p6")   # 앞(+Z) 벽
FR6b = _wall6(BL6[4:], "p3", "p5", "p4")   # 뒤(-Z) 벽
A.steps[5].cam = (-0.64, 0.94, False, None, None, None); A.steps[5].camSrc = "fit"

# ── 7 ── 교재 11쪽 7: 6번 묶음(벽 2장 + 블록 8개)을 창고 1 로 가져와 검은 515 위에 내려 끼운다. 블록 아래 돌기 → 검은 판 줄1·줄5, 칸1·9·13·15(초록 링 8). 모터는 그대로.
s7 = SKEL[6]; s7.kw["madeNoPart"] = True
s7.note = "[교재 7] 6번에서 만든 양쪽 벽을 검은 515프레임 위에 내려요. 블록 아래 돌기를 바깥 두 줄의 왼쪽 끝에서 1번째·9번째·13번째·15번째 칸 구멍에 끼워요. 모터는 그대로 두어요."
_G6 = A.group("6번 벽 묶음", BL6 + [FR6a, FR6b])
_sh7 = merge_shift(BL6[0], "p2", BK3, "h1")   # 첫 블록 아래 돌기 → 검은 판 칸1·줄1 구멍
_low7 = min(float(mv._box(q)[0][1]) for q in BL6) + float(_sh7[1])
_hv7 = float(mv._box(MO5)[1][1]) - _low7 + mv.auto_hover.__defaults__[0]   # 벽 아래가 모터 위로 지나가게 = 모터 윗면 - 벽 맨 아래 + 기본 간격
s7.move_made(_G6, np.eye(3), shift=tuple(float(v) for v in _sh7), dir=[0, 1, 0], hover=round(_hv7, 1), group="mm7walls", marks="auto")
A.steps[6].cam = (-0.67, 0.68, False, None, None, None); A.steps[6].camSrc = "fit"

# ── 8 ── 교재 11쪽 8: 7번 벽의 -X 끝(1칸) 3단블록 2개의 -X 면 구멍(블록마다 아래 h1·위 h3, 가운데 h2 는 비움)에 리벳 4개를 먼저 꽂고, 35프레임(5칸×3줄, 세워서 긴 방향 Z)을 -X 쪽에서 네 모서리 구멍으로 끼운다(초록 링 4·화살표 4).
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 벽 왼쪽 끝 블록 2개의 옆 구멍(위·아래)에 리벳 4개를 꽂고, 검은 35프레임을 세워 네 모서리 구멍으로 끼워요."
R_RV8 = orient("리벳", {"돌기면 -y": "+X"})   # 리벳: 돌기 p1 이 블록 -X 면 구멍에 +X 로 든다
RV8 = mv.rivets(s8, BL6[4], ["h1", "h3"], R=R_RV8) + mv.rivets(s8, BL6[0], ["h1", "h3"], R=R_RV8)   # 뒤(-Z) 블록 아래·위, 앞(+Z) 블록 아래·위
R_F8 = np.array([[0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [1.0, 0.0, 0.0]])   # 세운 35프레임: 긴 방향(5칸) Z, 줄(3칸) 세로, 두께 X
PL8 = mv.plate_on_rivets(s8, "35프레임", R_F8, RV8, ["h1", "h3", "h13", "h15"], faceFromHole=True)

A.steps[7].cam = (-1.25, 1.16, False, None, None, None); A.steps[7].camSrc = "fit"

# ── 9 ── 교재 12쪽 9: 흰 59프레임(9칸×5줄, 긴 방향 X)을 -X 쪽 블록 4개(1·9칸 × 줄1·5) 위돌기에, 35프레임(3칸×5줄, 긴 방향 Z)을 13·15칸 블록 4개 위돌기에 위에서 내려 끼운다(초록 링 8·화살표 8).
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 흰 59프레임을 모터 쪽 블록 4개 위에, 35프레임을 가로질러 서보 쪽 블록 4개 위에 내려 끼워요."
PL9 = mv.plate_on(s9, "59프레임", np.eye(3), [(BL6[4], "p1", "h1"), (BL6[0], "p1", "h5"), (BL6[5], "p1", "h41"), (BL6[1], "p1", "h45")], faceFromHole=True)
PL9.extra["skipMates"] = ["DC모터.p5", "DC모터.p6"]   # 모터 윗돌기도 판 구멍에 들지만 책은 네 모서리 링 4개만 그린다
R_F9 = np.array([[0.0, 0.0, 1.0], [0.0, 1.0, 0.0], [-1.0, 0.0, 0.0]])   # 눕힌 35프레임: 5칸 방향 Z, 3줄 방향 X, 두께 Y
PT9 = mv.plate_on(s9, "35프레임", R_F9, [(BL6[2], "p1", "h1"), (BL6[3], "p1", "h3"), (BL6[6], "p1", "h13"), (BL6[7], "p1", "h15")], faceFromHole=True)
A.steps[8].cam = (0.79, 0.67, False, None, None, None); A.steps[8].camSrc = "fit"

# ── 10 ── 교재 12쪽 10: 창고 2 새 묶음 2벌. 벌마다 검은 25프레임(긴 방향 Z, 5칸×2줄) 위에 2단블록 2개(1·5칸, 끝돌기 ±X)가 이미 꽂혀 있고, 위 25프레임이 위에서 내려온다(벌마다 링 4 + 4, 화살표 4).
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 검은 25프레임에 2단블록을 1번째·5번째 칸에 꽂은 묶음 위로, 25프레임을 하나 더 내려 끼워요. 똑같이 2벌 만들어요."
R_F10 = np.array([[0.0, 0.0, -1.0], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0]])   # 눕힌 25프레임: 긴 방향(5칸) Z, 2줄 X, 두께 Y
R_B10 = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, -1.0, 0.0]])   # 2단블록: 끝돌기 X, ±z 돌기 2개씩이 위·아래, 관통 구멍 Z
FA10 = s10.place("25프레임", R_F10, (0, float(partlib.get("25프레임")["size"][1]) / 2, 0))   # 앞(+Z) 벌 — 새 묶음 첫 부품
FB10 = s10.place_next("25프레임", R_F10, "h1", FA10, "h1", offset=(0, 0, -60))   # 뒤(-Z) 벌: 긴 방향으로 한 칸 띄움(책 그림 composefit -60.8 → 격자 -60)
def _pair10(fr):
    bl = [mv.pegs_into(s10, "2단블록", R_B10, fr, [a, b], pegs=["p5", "p6"], seated=True) for a, b in (("h1", "h2"), ("h9", "h10"))]
    top = mv.plate_on(s10, "25프레임", R_F10, [(bl[0], "p3", "h2"), (bl[0], "p4", "h1"), (bl[1], "p3", "h10"), (bl[1], "p4", "h9")], faceFromHole=True, joinOrder=2)   # 꽂힌 블록(1) 다음에 내려온다(G12)
    return bl, top
BLA10, TA10 = _pair10(FA10)
BLB10, TB10 = _pair10(FB10)
A.steps[9].cam = (1.02, 0.71, False, None, None, None); A.steps[9].camSrc = "fit"

# ── 11 ── 교재 12쪽 11: 검은 515프레임(15칸×5줄, 긴 방향 X) 1장. 10번 묶음 2벌을 Z축 90° 돌려 세우고(25프레임이 YZ 면, 블록 끝돌기 위·아래),
#   아래 끝돌기(p2)를 1칸·15칸 × 줄1·줄5(네 모서리, 초록 링 4·화살표 4)에 위에서 내려 끼운다. 515 는 책에서 안 움직이는 바탕(화살표 없음).
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 10번에서 만든 묶음 2개를 세워, 검은 515프레임의 양쪽 끝(1번째·15번째 칸) 네 모서리 구멍에 블록 아래 돌기를 끼워요."
R_Z11 = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])   # Z축 90°: 끝돌기 p2 가 아래, 폭(X)이 위·아래(Y)
_U11 = [A.group("10번 묶음 %d" % (_i + 1), [_f] + _b + [_t]) for _i, (_f, _b, _t) in enumerate(((FA10, BLA10, TA10), (FB10, BLB10, TB10)))]
def _turned11(g):
    """g 를 R_Z11 로 세웠을 때의 (바닥에 닿게 올릴 높이, 높이) 와 그 자세를 잠깐 적용한 상태의 계산값 — 원래 자세로 되돌린다."""
    pv = g.center(); sv = [(q.p.copy(), q.R.copy()) for q in g.parts]
    for q in g.parts: q.p = R_Z11 @ (q.p - pv) + pv; q.R = R_Z11 @ q.R
    lo = g.lowest(); hi = max(float(mv._box(q)[1][1]) for q in g.parts)
    return pv, sv, -float(lo), hi - float(lo)
def _restore11(g, sv):
    for q, (p0, R0) in zip(g.parts, sv): q.p, q.R = p0, R0
def _by_z11(bls): return sorted(bls, key=lambda q: float(q.p[2]))   # [줄1(-Z), 줄5(+Z)]
_pv1, _sv1, _dy1, _h11 = _turned11(_U11[0]); _restore11(_U11[0], _sv1)
_hv11 = round(_h11 + mv.auto_hover.__defaults__[0], 1)
s11.move_made(_U11[0], R_Z11, pivot=_pv1, shift=(0.0, _dy1, 0.0), dir=[0, 1, 0], hover=_hv11, group="mm11")
_a1, _a5 = _by_z11(BLA10)
BK11 = s11.recv("515프레임", np.eye(3), {"h1": (_a1, "p2"), "h61": (_a5, "p2")}, seated=True, noGuide=True)   # -X 끝 벌에서 판 자리를 계산
BK11.extra["joinOrder"] = 0.05
_pv2, _sv2, _dy2, _ = _turned11(_U11[1])
_sh2u = merge_shift(_by_z11(BLB10)[0], "p2", BK11, "h15")   # +X 끝 벌: 15칸·줄1 구멍
_restore11(_U11[1], _sv2)
s11.move_made(_U11[1], R_Z11, pivot=_pv2, shift=tuple(float(v) for v in _sh2u), dir=[0, 1, 0], hover=_hv11, group="mm11")
for _b in BLA10 + BLB10:   # 초록 링 = 515 구멍 입구, 화살표 = 블록 아래 끝돌기
    s11.kw["moveMade"]["%d:%d" % (_b.step.index, _b.step.parts.index(_b))]["marks"] = join_marks(_b, [BK11])

A.steps[10].cam = (-0.66, 0.81, False, None, None, None); A.steps[10].camSrc = "fit"

# ── 12 ── 교재 12쪽 12: 창고 3 새 묶음 2벌. 작은바퀴를 눕혀(축 Y) 두 개 나란히 놓은 바탕(안 움직임)에, 벌마다 축은 아래에서 위로(화살표 1),
#   부시 2개는 위에서 내려와 바퀴 윗면에 차례로 2층(화살표 2). 링 = 바퀴 가운데 구멍·부시. 확대 그림: 축 끝이 맨 위 부시 위로 조금, 긴 쪽은 바퀴 아래.
#   축 위치(G21): 13·14번에서 축이 25프레임 묶음(T)을 지나 안쪽에 부시 2개를 더 끼우므로, 위로 나온 길이 = (축 − 바깥 부시 2 − 바퀴 − T − 안쪽 부시 2)/2 (양 끝 같게, 부품 크기에서 계산).
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 작은바퀴 2개를 눕혀 놓아요. 바퀴마다 축을 아래에서 가운데 구멍에 끼우고, 위에서 부시를 두 개씩(부시 4개) 끼워요."
R_W12 = np.diag([1.0, -1.0, -1.0])   # 눕힌 작은바퀴: 열린 살 면(h3)이 위, h4 면이 아래
_wh = float(partlib.get("작은바퀴")["size"][1]); _bh = float(partlib.get("부시")["size"][1]); _al = float(partlib.get("축")["size"][1])
_T13 = float(mv._box(TB10)[1][1] - mv._box(FB10)[0][1])   # 13번에서 축이 지나는 10번 묶음 두께
_tip12 = _wh + 2 * _bh + (_al - (_wh + 4 * _bh + _T13)) / 2   # 축 위 끝의 높이(바퀴 바닥 0 기준)
_low12 = _al - _tip12   # 축이 바퀴 아래로 뻗는 길이 — 축 아래 끝이 바닥(y=0)에 닿게 바퀴를 그만큼 올려 놓는다(A4)
WA12 = s12.place("작은바퀴", R_W12, (0, _low12 + _wh / 2, 0))   # 새 묶음 첫 부품
WB12 = s12.place_next("작은바퀴", R_W12, "h4", WA12, "h4", offset=(60, 0, 0))
_pd12 = float(partlib.get("축")["pegs"][0]["len"]) / 2
AXL12, BSH12 = [], []
for _w in (WA12, WB12):
    _ax = s12.attach("축", np.eye(3), {"p1": (_w, "h4")}, dir=[0, -1, 0])
    mv.slide_end(_ax, "+y", float(_w.p[1]) - _wh / 2 + _tip12)
    _ax.extra["joinOrder"] = 1
    _ax.extra["pegDepth"] = _pd12   # 긴 축의 화살표 꼬리 = 축 끝(G12)
    _b1 = mv.on_shaft(s12, "부시", _ax, "+y", against=_w, joinOrder=2)
    _b2 = mv.on_shaft(s12, "부시", _ax, "+y", against=_b1, joinOrder=3)
    AXL12.append(_ax); BSH12 += [_b1, _b2]
A.steps[11].cam = (-0.45, 0.8, False, None, None, None); A.steps[11].camSrc = "eye"

# ── 13 ── 교재 12쪽 13: 창고 3 의 바퀴 벌 하나(작은바퀴·축·부시 2 = WB12)를 창고 2 로 가져와 눕혀(축 X, +X 끝이 바깥) 10번 묶음(FB10 = 바깥 25프레임) 가운데 칸·아래 줄(h6)에 바깥(+X)에서 -X 로 꽂고,
#   안쪽(TB10 -X 면)에서 부시 2개를 -X 쪽부터 차례로 끼운다(초록 링 = TB10 구멍·부시, 화살표: 축 1 + 부시 2). 바퀴 안쪽 면은 FB10 바깥 면에 닿는다. 축 긴 쪽이 안, 열린 살 면·12번 부시 2개는 바깥.
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 작은바퀴와 축을 눕혀 검은 25프레임의 가운데 칸 아래 줄 구멍에 바깥에서 끼우고, 안쪽에서 부시 2개를 차례로 끼워 빠지지 않게 해요."
R_M13 = np.array([[0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])   # Z축 -90°: 축(+Y)이 +X 를 향하게
_WG13 = A.group("13번 바퀴 벌", [WB12, AXL12[1]] + BSH12[2:4])
_h13 = FB10.hole("h6")   # 바깥 25프레임 가운데 칸·아래 줄
_face13 = np.array(_h13["pos"], float) + np.array([float(_h13["len"]) / 2, 0.0, 0.0])   # FB10 바깥 면
_to13 = _face13 + np.array([_wh / 2, 0.0, 0.0])
_hv13 = round(float(_low12) + mv.auto_hover.__defaults__[0], 1)   # 축 안쪽 끝까지 FB10 밖으로
s13.move_made(_WG13, R_M13, pivot=np.array(WB12.p, float), shift=tuple(float(v) for v in (_to13 - np.array(WB12.p, float))), dir=[1, 0, 0], hover=_hv13, group="mm13", marks={id(AXL12[1]): [rnd(_face13)]})
BSH13a = mv.on_shaft(s13, "부시", AXL12[1], "-x", against=TB10, joinOrder=2)
BSH13b = mv.on_shaft(s13, "부시", AXL12[1], "-x", against=BSH13a, joinOrder=3)
s13.kw.setdefault("hideMade", {}).update({"12:%d" % s12.parts.index(_q): "13번에는 바퀴 벌 하나만(다른 벌은 14번)" for _q in [WA12, AXL12[0]] + BSH12[0:2]})
A.steps[12].cam = (-0.57, 0.82, False, None, None, None); A.steps[12].camSrc = "fit"

# ── 14 ── 교재 12쪽 14: 13번의 거울 짝. 창고 3 에 남은 바퀴 벌(WA12·축·부시 2)을 창고 2 로 가져와 눕혀(축 X, -X 끝이 바깥) -X 끝 10번 묶음의 바깥 25프레임(TA10, x=-7.5) 가운데 칸·아래 줄(h6)에 -X 에서 +X 로 꽂고,
#   안쪽(FA10 +X 면)에서 부시 2개를 +X 쪽부터 차례로 끼운다(초록 링 = FA10 구멍·부시, 화살표: 축 1 + 부시 2). -X 끝 묶음은 515 에 세운 방향이 같아서 바깥 판이 TA10 이다(+X 끝은 FB10).
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 남은 작은바퀴와 축을 반대쪽 검은 25프레임의 가운데 칸 아래 줄 구멍에 바깥에서 끼우고, 안쪽에서 부시 2개를 차례로 끼워 빠지지 않게 해요."
R_M14 = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])   # Z축 +90°: 축(+Y)이 -X 를 향하게
_WG14 = A.group("14번 바퀴 벌", [WA12, AXL12[0]] + BSH12[0:2])
_h14 = TA10.hole("h6")   # -X 끝 바깥 25프레임 가운데 칸·아래 줄
_face14 = np.array(_h14["pos"], float) - np.array([float(_h14["len"]) / 2, 0.0, 0.0])   # TA10 바깥 면
_to14 = _face14 - np.array([_wh / 2, 0.0, 0.0])
s14.move_made(_WG14, R_M14, pivot=np.array(WA12.p, float), shift=tuple(float(v) for v in (_to14 - np.array(WA12.p, float))), dir=[-1, 0, 0], hover=_hv13, group="mm14", marks={id(AXL12[0]): [rnd(_face14)]})
BSH14a = mv.on_shaft(s14, "부시", AXL12[0], "+x", against=FA10, joinOrder=2)
BSH14b = mv.on_shaft(s14, "부시", AXL12[0], "+x", against=BSH14a, joinOrder=3)
A.steps[13].cam = (0.79, 0.86, False, None, None, None); A.steps[13].camSrc = "fit"

# ── 15 ── 교재 13쪽 15: 창고 1 의 서보모터 출력축에 둥근서보혼 1개를 위에서 끼운다(초록 링 = 서보혼 가운데 구멍·출력축, 화살표 1).
#   확대 그림·분홍 글: 구멍 4개(가운데에서 10mm)가 서보 기준 12·3·6·9시 = 서보 긴 축(X)과 직각 방향(Z). 45° 아님.
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 둥근서보혼을 서보모터의 금색 축에 위에서 끼워요. 구멍 4개가 12시·3시·6시·9시 방향이 되게 맞춰요."
HN15 = s15.recv("둥근서보혼", orient("둥근서보혼", {"홀면 +y": "아래"}), {"hex": (SV2, "p1")}, hostPose=True)
A.steps[14].cam = (1.10, 0.83, False, None, None, None); A.steps[14].camSrc = "fit"

# ── 16 ── 교재 13쪽 16: 15번 둥근서보혼 구멍 4개(12·3·6·9시)에 리벳 4개를 꽂고, 창고 2의 10~14번 묶음(515 판 + 양끝 25프레임·2단블록 + 바퀴 벌 2개)을 창고 1로 가져와
#   긴 방향을 몸통(X)과 직각(Z)으로 돌려(뒤집지 않음) 리벳 위에 덮는다. 515 가운데(칸8·줄3, 노랑 링) + 마름모 4구멍(초록 링). 12볼트는 가운데 구멍에 위에서.
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 둥근서보혼의 구멍 4개에 리벳을 꽂고, 바퀴가 달린 검은 판 묶음을 몸통과 직각이 되게 돌려 리벳 위에 덮어요. 가운데 구멍에 12볼트를 위에서 넣어 서보 축에 조여요."
RV16 = mv.rivets(s16, HN15, ["h1", "h2", "h3", "h4"])
for _r in RV16: _r.extra["joinOrder"] = 0.5   # 리벳 → 판 묶음(옮김 = 순서 1) → 볼트
_G16 = A.group("10~14번 묶음", [BK11, FA10, TA10, FB10, TB10] + BLA10 + BLB10 + [WA12, AXL12[0], WB12, AXL12[1]] + BSH12 + [BSH13a, BSH13b, BSH14a, BSH14b])
R_Y16 = np.array([[0.0, 0.0, -1.0], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0]])   # Y축 -90°: 긴 방향 +X → +Z (13번 바퀴 끝이 앞쪽 왼편 = +Z)
_h16 = BK11.hole("h38")   # 515 가운데(칸8·줄3)
_hz16 = HN15.hole("h1")
_to16 = np.array(HN15.hole("hex")["pos"], float); _to16[1] = float(_hz16["pos"][1]) + float(_hz16["len"]) / 2 + float(_h16["len"]) / 2   # 판 아랫면 = 서보혼 윗면
_hv16 = round(2 * mv.plate_hover(), 1)
_tip16 = [rnd(r.peg("p2")["pos"] + r.peg("p2")["dir"] * r.peg("p2")["len"] / 2) for r in RV16]
s16.move_made(_G16, R_Y16, pivot=np.array(_h16["pos"], float), shift=tuple(float(v) for v in (_to16 - np.array(_h16["pos"], float))), dir=[0, 1, 0], hover=_hv16, group="mm16", marks={id(BK11): _tip16}, recv=[BK11])
BT16 = s16.attach("12볼트", np.eye(3), {"p1": (BK11, "h38")}, dir=[0, 1, 0], joinOrder=3, hover=round(_hv16 + float(partlib.get("12볼트")["size"][1]) + mv.auto_hover.__defaults__[0], 1), hostPose=True)
BT16.extra["pegDepth"] = BT16.conn["pegs"][0]["len"]
A.steps[15].cam = (0.97, 0.73, False, None, None, None); A.steps[15].camSrc = "fit"

# ── 17 ── 교재 13쪽 17: 515프레임(15칸×5줄, 16번 판과 같은 방향) 1장을 양 끝 2단블록 4개의 윗돌기(p1)에 위에서 덮는다(초록 링 4 = 네 모서리 1·15칸 × 줄1·5, 화살표 4). 아래 조립은 안 움직인다.
s17 = SKEL[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 검은 515프레임 1장을 양 끝 2단블록 4개의 윗돌기에 위에서 덮어요."
def _top17(h):   # 515 모서리 구멍 h(16번에 블록 아래 돌기 p2 가 꽂힌 자리) 바로 위 블록의 윗돌기
    _p = np.array(BK11.hole(h)["pos"], float)
    return (min(BLA10 + BLB10, key=lambda b: float(np.linalg.norm((np.array(b.peg("p2")["pos"], float) - _p)[[0, 2]]))), "p1")
BK17 = s17.recv("515프레임", BK11.R.copy(), {h: _top17(h) for h in ("h1", "h15", "h61", "h75")}, faceFromHole=True, hostPose=True)
A.steps[16].cam = (0.97, 0.71, False, None, None, None); A.steps[16].camSrc = "fit"

# ── 18 ── 교재 13쪽 18: 앞면(+X) 2단블록 2개(양 끝)의 옆 구멍 위(h2)·아래(h1) 4곳에 리벳을 꽂고, 215프레임(15칸×2줄, 긴 방향 Z, 세워서 2줄)의 양 끝 2구멍씩을 리벳에 끼운다(초록 링 4·화살표 4).
s18 = SKEL[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] 앞쪽 2단블록의 옆 구멍(양쪽 끝 위·아래)에 리벳 4개를 꽂고, 회색 215프레임의 양 끝 구멍을 리벳에 끼워요."
R_RV18 = np.array([[0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])   # 리벳 축(+Y) → +X(앞)
R_F18 = np.array([[0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [1.0, 0.0, 0.0]])   # 215: 긴 방향(x) → +Z, 2줄(z) → +Y(세움), 두께 X
_front18 = sorted([b for b in BLA10 + BLB10 if float(b.p[0]) > float(np.mean([q.p[0] for q in BLA10 + BLB10]))], key=lambda b: float(b.p[2]))   # [-Z 끝, +Z 끝] 앞 블록
RV18 = []
for _b in _front18:
    RV18 += mv.rivets(s18, _b, ["h1", "h2"], R=R_RV18, hostPose=True)
FR18 = mv.plate_on_rivets(s18, "215프레임", R_F18, RV18, ["h1", "h16", "h15", "h30"], faceFromHole=True)
A.steps[17].cam = (1.18, 1.02, False, None, None, None); A.steps[17].camSrc = "eye"

# ── 19 ── 교재 13쪽 19: 분홍 "18 뒤집기" — 18번까지 조립 전부를 긴 팔 축(X) 180° 뒤집어 바퀴 팔이 아래, 흰 판·서보가 위, 검은 515(3번)가 긴 팔 윗면.
#   DC모터(회전 모터)를 위에서 검은 판 자유 끝(-X) 2·6칸 × 줄3 (초록 링 2개, 책의 회색 원 2개 = 아래 5번 모터 돌기 3·5칸). 십자(홀면 -y) 위·팔 끝 쪽, 옆 돌기(±x) 면 = ±Z, 케이블(로컬 +z) = +X. p2 = 2칸, p1 = 6칸.
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 18번까지 만든 것을 뒤집어 바퀴가 아래로 가게 한 뒤, 긴 팔의 검은 판에 DC모터의 돌기 2개를 왼쪽 끝에서 2번째·6번째 칸 가운데 줄 구멍에 위에서 끼워요. 빨간 십자 구멍이 위를 보게 해요."
_G19 = A.group("18번까지 조립", [q for q in A.parts if q.step.index <= 18 and q is not MB1])
_Rf19 = np.diag([1.0, -1.0, -1.0])   # 긴 팔 축(X) 둘레 180°
_pv19 = _G19.center(); _lo19 = _G19.lowest()
_sv19 = [(q.p.copy(), q.R.copy()) for q in _G19.parts]
for _q in _G19.parts: _q.p = _Rf19 @ (_q.p - _pv19) + _pv19; _q.R = _Rf19 @ _q.R
_dy19 = float(_lo19 - _G19.lowest())   # 뒤집기 전과 같은 바닥 높이(계산값)
for _q, (_p0, _R0) in zip(_G19.parts, _sv19): _q.p, _q.R = _p0, _R0
s19.move_made(_G19, _Rf19, pivot=_pv19, shift=(0.0, _dy19, 0.0), dir=[0, 1, 0], hover=0.01, group="18번 뒤집기", noGuide=True)
s19.kw["bookMark"] = {"type": "flip", "label": "18 뒤집기"}
R_MOT19 = orient("DC모터", {"홀면 -y": "위", "돌기면 +x": "+Z"})
MO19 = s19.attach("DC모터", R_MOT19, {"p2": (BK3, "h32"), "p1": (BK3, "h36")}, dir=[0, 1, 0])
A.steps[18].cam = (-0.61, 0.72, False, None, None, None); A.steps[18].camSrc = "fit"

# ── 20 ── 교재 13쪽 20: 37프레임 2장(7칸×3줄, 긴 방향 X, 세움)을 모터 양옆(±Z) 옆 돌기 2개씩에 끼운다(초록 링 4·화살표 4). 프레임 가운데 줄 칸3·칸5(h8·h14) — 프레임 왼쪽 끝이 팔 자유 끝과 맞음.
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] 37프레임 2개를 세워, 모터 양옆의 회색 돌기 2개씩에 가운데 줄의 3번째·5번째 칸 구멍을 끼워요."
R_F20 = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, 1.0, 0.0]])   # 세운 판: 긴 방향 X, 줄 세로, 두께 Z
FR20a = s20.recv("37프레임", R_F20, {"h8": (MO19, "p4"), "h14": (MO19, "p3")}, faceFromHole=True, hover=2 * mv.plate_hover())   # 앞(+Z) — 책처럼 팔 벽 밖으로 벌려 보이게
FR20b = s20.recv("37프레임", R_F20, {"h8": (MO19, "p6"), "h14": (MO19, "p5")}, faceFromHole=True, hover=2 * mv.plate_hover())   # 뒤(-Z)
A.steps[19].cam = (-0.72, 0.96, False, None, None, None); A.steps[19].camSrc = "fit"

# ── 21 ── 교재 14쪽 21: 창고 3 새 묶음 2벌. 벌마다 중간바퀴를 세워(축 Z, 살 면 +Z) 두 개 나란히 놓고(바탕, 화살표 없음), 축과 바깥 빨간 부시는 이미 끼워진 모습, 안쪽 부시만 -Z 축 끝에서 들어온다(벌마다 화살표 1).
#   축 위치(G21): 바깥 끝 = 바깥 부시 바깥 면(부시 · 바퀴 상자 크기에서 계산). 22번에서 안쪽 끝이 모터 십자 구멍 바닥에 닿는다.
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 21] 중간바퀴 2개를 세워 나란히 놓아요. 바퀴마다 축(바깥 빨간 부시가 끼워져 있어요)의 안쪽 끝에 빨간 부시를 하나 더 끼워요. 똑같이 2벌 만들어요."
R_W21 = orient("중간바퀴", {"홀면 -y": "-Z"})   # 로컬 +y(살 면) → +Z
R_AX21 = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, 1.0, 0.0]])   # 축(+y) → +Z
_wd = float(partlib.get("중간바퀴")["size"][0]); _wt = float(partlib.get("중간바퀴")["size"][1])
WA21 = s21.place("중간바퀴", R_W21, (0, _wd / 2, 0))   # 새 묶음 첫 부품(원점, 바닥)
WB21 = s21.place_next("중간바퀴", R_W21, "h1", WA21, "h1", offset=(-81.0, 0, 10.0))   # 둘째 벌: 옆에 나란히(책 그림 왼쪽 뒤, mkfit3d 구도 맞춤 — 새 묶음 배치)
AXL21, BSH21 = [], []
for _w in (WA21, WB21):
    _ax = s21.attach("축", R_AX21, {"p1": (_w, "h1")}, seated=True, noGuide=True)   # 책: 축은 이미 바퀴를 지난 모습(화살표 없음)
    mv.slide_end(_ax, "+z", float(_w.p[2]) + _wt / 2 + _bh)   # 바깥 끝 = 바깥 부시 바깥 면
    _ax.extra["pegDepth"] = _pd12
    _bo = mv.on_shaft(s21, "부시", _ax, "+z", against=_w, noGuide=True, hover=0.01)   # 바깥 부시: 책에 이미 끼워져 있다(화살표·띄움 없음)
    _bi = mv.on_shaft(s21, "부시", _ax, "-z", against=_w, joinOrder=2)   # 안쪽 부시: 화살표(축 안쪽 끝에서)
    AXL21.append(_ax); BSH21 += [_bo, _bi]
A.steps[20].cam = (1.36, 0.78, False, None, None, None); A.steps[20].camSrc = "fit"

# ── 22 ── 교재 14쪽 22: 창고 3 의 바퀴 2벌을 창고 1 로 가져와, 긴 팔 벽(315)의 구멍을 지나 5번 구동 DC모터의 십자 구멍(±Z 양쪽)에 끼운다(분홍 "DC모터 축에 조립", 링 2·화살표 2). 새 부품 없음.
s22 = SKEL[21]; s22.kw.pop("noPart", None); s22.kw["madeNoPart"] = True
s22.note = "[교재 22] 바퀴 2개를 가져와 벽의 구멍을 지나 DC모터의 빨간 십자 구멍(앞뒤 양쪽)에 축을 끝까지 끼워요."
_DEP22 = 6.0   # 모터 축 소켓 깊이(부품 DB DC모터 설명 "축 소켓 깊이 6")
_g22 = mv.auto_hover.__defaults__[0]
for _n22, (_w, _ax, _bs, _hole, _sgn, _wall) in enumerate((
        (WA21, AXL21[0], BSH21[0:2], "cross", 1.0, max((FR6a, FR6b), key=lambda f: float(f.p[2]))),
        (WB21, AXL21[1], BSH21[2:4], "cross_back", -1.0, min((FR6a, FR6b), key=lambda f: float(f.p[2]))))):
    _H = MO5.hole(_hole)
    _bot = np.array(_H["pos"], float) + np.array(_H["dir"], float) * _DEP22   # 소켓 바닥(축 안쪽 끝 자리)
    _R22 = np.eye(3) if _sgn > 0 else np.diag([-1.0, 1.0, -1.0])   # -Z 벌은 Y축 180° (살 면이 바깥)
    _half = float(partlib.get("축")["size"][1]) / 2
    _rel = _R22 @ (np.array(_ax.p, float) - np.array(_w.p, float)) - np.array([0.0, 0.0, _sgn * _half])   # 바퀴 → 축 안쪽 끝
    _to = _bot - _rel
    _wh22 = [h for h in _wall.conn["holes"] if float(np.linalg.norm((np.array(_wall.hole(h["id"])["pos"], float) - _bot)[[0, 1]])) < 1.0]
    _face = np.array(_wall.hole(_wh22[0]["id"])["pos"], float) + np.array([0.0, 0.0, _sgn * float(_wall.hole(_wh22[0]["id"])["len"]) / 2])   # 벽 바깥 면 구멍(초록 링)
    _hv = round(abs(float(_face[2] - _bot[2])) + _g22, 1)   # 축 안쪽 끝이 벽 밖에서 시작
    s22.move_made(Group("21번 바퀴 벌 %d" % (_n22 + 1), [_w, _ax] + _bs), _R22, pivot=np.array(_w.p, float), shift=tuple(float(v) for v in (_to - np.array(_w.p, float))), dir=[0, 0, _sgn], hover=_hv, group="mm22%s" % "ab"[_n22], marks={id(_ax): [rnd(_face)]})
A.steps[21].cam = (-0.92, 1.01, False, None, None, None); A.steps[21].camSrc = "fit"

# ── 23 ── 교재 14쪽 23: 창고 2 새 묶음. 315프레임(15칸×3줄, 긴 방향 X) 1장을 눕혀 바탕으로 두고, 가운데 구멍(8칸·2줄)을 둘러싼 마름모 4구멍(7칸·9칸 × 2줄, 8칸 × 1·3줄)에 리벳 4, 그 위에 큰기어 1개를 덮는다(링 = 리벳·기어 구멍, 화살표 4).
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 검은 315프레임의 가운데 구멍 둘레 4곳(마름모 모양)에 리벳을 꽂고, 큰기어를 위에서 덮어 끼워요."
PL23 = s23.place("315프레임", np.eye(3), (0, float(partlib.get("315프레임")["size"][1]) / 2, 0))   # 새 묶음 첫 부품(원점, 바닥)
PL23.extra["joinOrder"] = 0.05   # 바탕(안 움직임) — 리벳보다 앞(3번과 같음)
RV23 = mv.rivets(s23, PL23, ["h20", "h26", "h22", "h24"])   # 7칸·2줄, 9칸·2줄, 8칸·1줄, 8칸·3줄 (315 구멍 id = (칸-1)*3+줄)
for _r in RV23: _r.extra["joinOrder"] = 0.1
GR23 = mv.plate_on_rivets(s23, "큰기어", np.eye(3), RV23, ["h1", "h5", "h2", "h4"], faceFromHole=True)
A.steps[22].cam = (-0.36, 0.63, False, None, None, None); A.steps[22].camSrc = "fit"

# ── 24 ── 교재 14쪽 24: 그 판의 양 끝 2번째 칸(2칸·14칸, 분홍 "1칸" = 끝에서 1칸 남김)에 3단블록 2개를 위에서 끼운다. 블록 긴 방향 = 판 폭(Z), 돌기 위, 아래 돌기가 1·3줄(블록마다 링 2·화살표 2).
s24 = SKEL[23]; s24.kw.pop("noPart", None)
s24.note = "[교재 24] 판 양 끝에서 1칸씩 남기고, 3단블록 2개를 판 폭 방향으로 눕혀 아래 돌기를 바깥 두 줄 구멍에 끼워요. 블록 체결 위치에 주의해요."
R_B24 = orient("3단블록", {"돌기면 +z": "위", "홀면 +y": "+X"})   # 긴 방향(로컬 x) → +Z
BL24 = []
for _lo, _hi, _mid in (("h4", "h6", "h5"), ("h40", "h42", "h41")):   # 2칸, 14칸
    _b = s24.attach("3단블록", R_B24, {"p8": (PL23, _lo), "p7": (PL23, _hi)}, dir=[0, 1, 0])
    _b.extra["skipMates"] = ["315프레임.%s" % _mid]   # 가운데 돌기도 2줄 구멍에 들지만 책은 1·3줄 링만 그린다
    BL24.append(_b)
A.steps[23].cam = (-0.36, 0.72, False, None, None, None); A.steps[23].camSrc = "fit"

# ── 25 ── 교재 14쪽 25: 315프레임 1장을 판과 평행하게(긴 방향 X, 눕힘) 위에서 덮는다. 블록 윗돌기 4곳 ← 315 구멍 2칸·14칸의 1·3줄(h4·h6·h40·h42), 링 4·화살표 4.
s25 = SKEL[24]; s25.kw.pop("noPart", None)
s25.note = "[교재 25] 검은 315프레임을 위에서 덮어, 양 끝 3단블록의 윗돌기에 끼워요."
PL25 = s25.recv("315프레임", np.eye(3), {"h4": (BL24[0], "p5"), "h6": (BL24[0], "p3"), "h40": (BL24[1], "p5"), "h42": (BL24[1], "p3")}, dir=[0, 1, 0])
PL25.extra["skipMates"] = ["3단블록.p4"]   # 가운데 돌기도 2줄 구멍에 들지만 책은 1·3줄 링만 그린다
A.steps[24].cam = (-0.37, 0.70, False, None, None, None); A.steps[24].camSrc = "fit"

# ── 26 ── 교재 14쪽 26: 덮은 판 묶음에 축 1개(세로)를 위 315 가운데 구멍(8칸·2줄) → 큰기어 십자 → 아래 315 가운데 구멍으로 넣고, 아래 판 밑에서 부시 1개를 축에 끼운다(링 = 위 판 가운데 구멍 1 + 부시 1, 화살표 2: 축 위→아래, 부시 아래→위).
s26 = SKEL[25]; s26.kw.pop("noPart", None)
s26.note = "[교재 26] 축을 위 판의 가운데 구멍에서 큰기어를 지나 아래 판까지 넣고, 아래에서 빨간 부시를 끼워요."
AX26 = s26.attach("축", np.diag([1.0, -1.0, -1.0]), {"p1": (PL25, "h23")}, dir=[0, 1, 0])   # 돌기를 아래로(위에서 넣는다)
# 축 길이 방향 위치(G21): 27번 옆모습 — 위 판 + 큰기어 + 부시 2개를 얹었을 때 윗 부시 위로 약 4mm 나온다(책에서 잰 값, ⚠ 근거 약함)
mv.slide_end(AX26, "+y", float(PL25.p[1]) + float(partlib.get("315프레임")["size"][1]) / 2 + float(partlib.get("큰기어")["size"][1]) + 2 * float(partlib.get("부시")["size"][1]) + 4.0, end="+")
AX26.extra["pegDepth"] = round(float(AX26.extra["marks"][0][1]) - (float(AX26.p[1]) - float(partlib.get("축")["size"][1]) / 2), 2)   # 화살표 꼬리 = 떠 있는 축 아래 끝(G21)
BU26 = mv.on_shaft(s26, "부시", AX26, "-y", against=PL23, joinOrder=2)   # 아래 판 밑면에 닿게, 좁은 쪽이 판 쪽(G5)
A.steps[25].cam = (-0.55, 0.77, False, None, None, None); A.steps[25].camSrc = "fit"

# ── 27 ── 교재 15쪽 27: 26번 축의 윗부분에 큰기어 1개(가운데 십자 구멍, 아래 기어와 같은 방향)를 끼워 위 315 윗면에 얹고, 그 위에 부시 2개를 차례로 쌓는다(링 = 위 판 축 구멍 1·기어 가운데 1·부시 2, 화살표 위→아래).
s27 = SKEL[26]; s27.kw.pop("noPart", None)
s27.note = "[교재 27] 축에 큰기어를 끼우고, 그 위에 빨간 부시 2개를 차례로 끼워요."
GR27 = mv.on_shaft(s27, "큰기어", AX26, "+y", R=np.eye(3), against=PL25, hole="h3", joinOrder=1)
BU27a = mv.on_shaft(s27, "부시", AX26, "+y", against=GR27, joinOrder=2)   # 좁은 쪽이 기어 쪽(G5)
BU27b = mv.on_shaft(s27, "부시", AX26, "+y", against=BU27a, joinOrder=3)
A.steps[26].cam = (-0.60, 0.74, False, None, None, None); A.steps[26].camSrc = "fit"

# ── 28 ── 교재 15쪽 28: 창고 2에서 새 바퀴 2벌(29번에 판 끝 구멍으로 감). 중간바퀴를 눕혀(살 면 +y 위) 나란히 놓은 바탕에, 벌마다 축은 아래에서 위로(화살표 1),
#   부시 1개는 위에서 바퀴 윗면에(화살표 1). 링 = 바퀴 가운데 구멍 2·부시 2. 앞의 판 묶음(23~27)은 책에 안 보여 숨긴다(29번에서 다시 보인다).
#   축 위치(G21): 29번에서 축이 25·23 두 판 묶음(두께 T)을 지나 아래에 부시 1개를 더 끼우므로, 위아래로 나온 길이 = (축 − 부시 2 − 바퀴 − T)/2 (부품 크기에서 계산).
s28 = SKEL[27]; s28.kw.pop("noPart", None)
s28.note = "[교재 28] 중간바퀴 2개를 눕혀 놓아요. 바퀴마다 축을 아래에서 가운데 구멍에 끼우고, 위에서 부시를 1개 끼워요. 똑같이 2벌 만들어요."
s28.kw.setdefault("hideMade", {}).update({str(j): True for j in range(23, 28)})
_wh28 = float(partlib.get("중간바퀴")["size"][1])
_T28 = float(mv._box(PL25)[1][1] - mv._box(PL23)[0][1])   # 29번에서 축이 지나는 판 묶음 두께
_top28 = _wh28 + _bh + (_al - (_wh28 + 2 * _bh + _T28)) / 2   # 축 위 끝 높이(바퀴 바닥 0 기준)
_wd28 = float(partlib.get("중간바퀴")["size"][0]); _sep28 = round(_wd28 * 1.46, 1)   # 책 그림 간격 = 바퀴 너비의 약 1.46배
# 새 묶음(축 아래 끝이 바닥). 같은 창고 원점에는 숨긴 판 묶음이 있어 바퀴 지름만큼 +Z 앞에 둔다(29번에서 판 끝 구멍으로 옮김)
WA28 = s28.place("중간바퀴", np.eye(3), (-_sep28 / 2, _al - _top28 + _wh28 / 2, _wd28))
WB28 = s28.place_next("중간바퀴", np.eye(3), "h1", WA28, "h1", offset=(_sep28, 0, 0))
AXL28, BSH28 = [], []
for _w in (WA28, WB28):
    _ax = s28.attach("축", np.eye(3), {"p1": (_w, "h1")}, dir=[0, -1, 0])
    mv.slide_end(_ax, "+y", float(_w.p[1]) - _wh28 / 2 + _top28)
    _ax.extra["joinOrder"] = 1   # 축 먼저, 부시 나중(손 순서)
    _ax.extra["pegDepth"] = _pd12
    AXL28.append(_ax); BSH28.append(mv.on_shaft(s28, "부시", _ax, "+y", against=_w, joinOrder=2))
A.steps[27].cam = (0.0, 1.05, False, None, None, None); A.steps[27].camSrc = "eye"

# ── 29 ── 교재 15쪽 29: 28번 바퀴 벌 2개를 23~27번 판 묶음 긴 방향 양끝 가운데 줄 구멍(h2 = 1칸·2줄, h44 = 15칸·2줄)에 위에서 내려 끼운다(축이 위·아래 315 두 구멍을 지나고 바퀴 아랫면이 위 판 윗면에 닿음).
#   아래 315 밑면에서 부시 1개씩을 축에 끼운다(아래→위, 좁은 쪽이 판 쪽). 링 = 위 판 구멍 2·부시 2, 화살표 바퀴 벌 2·부시 2.
s29 = SKEL[28]; s29.kw.pop("noPart", None)
s29.note = "[교재 29] 바퀴 2개의 축을 판 양 끝 가운데 구멍에 위에서 끼워 내리고, 아래에서 빨간 부시를 하나씩 끼워요."
_top29 = float(mv._box(PL25)[1][1])   # 위 판 윗면
_g29 = mv.auto_hover.__defaults__[0]
for _n29, (_w, _ax, _bs, _hole) in enumerate(((WA28, AXL28[0], BSH28[0], "h2"), (WB28, AXL28[1], BSH28[1], "h44"))):
    _H = PL25.hole(_hole)
    _sh = np.array(_H["pos"], float) - np.array(_ax.p, float)   # 축 → 구멍 중심(가로)
    _sh[1] = _top29 - float(mv._box(_w)[0][1])   # 바퀴 아랫면 → 위 판 윗면
    _face = np.array(_H["pos"], float) + np.array([0.0, float(_H["len"]) / 2, 0.0])   # 초록 링 = 위 판 구멍 윗면
    _hv = round(float(_face[1]) - float(mv._box(_ax)[0][1] + _sh[1]) + _g29, 1)   # 떠 있는 축 아래 끝이 판 위
    s29.move_made(Group("28번 바퀴 벌 %d" % (_n29 + 1), [_w, _ax, _bs]), np.eye(3), pivot=np.array(_w.p, float), shift=tuple(float(v) for v in _sh), dir=[0, 1, 0], hover=_hv, group="mm29%s" % "ab"[_n29], marks={id(_ax): [rnd(_face)]})
BU29 = [mv.on_shaft(s29, "부시", _ax, "-y", against=PL23, joinOrder=2) for _ax in AXL28]   # 아래 판 밑면에 닿게, 좁은 쪽이 판 쪽(G5)
A.steps[28].cam = (-0.29, 0.77, False, None, None, None); A.steps[28].camSrc = "fit"

# ── 30 ── 교재 15쪽 30: 23~29번 묶음(판 2장·큰기어 2·바퀴 벌 2·부시)을 창고 1로 가져와, 긴 방향을 옆바퀴 축(±Z)과 나란히 돌려 위에서 내려,
#   26번 축의 아래 끝을 19번 회전 DC모터(MO19)의 위쪽 십자 구멍(cross_back)에 끼운다(초록 링 1·화살표 1). 책의 검은 블록(양옆 벽 = 37프레임 2장, 흰 케이블)이 MO19.
s30 = SKEL[29]; s30.kw.pop("noPart", None); s30.kw["madeNoPart"] = True
s30.note = "[교재 30] 바퀴 2개가 달린 판 묶음을 가져와, 가운데 축의 아래 끝을 위쪽 DC모터의 빨간 십자 구멍에 위에서 끼워요."
_G30 = A.group("23~29번 묶음", [q for q in A.parts if 23 <= q.step.index <= 29])
R_Y30 = np.array([[0.0, 0.0, 1.0], [0.0, 1.0, 0.0], [-1.0, 0.0, 0.0]])   # Y축 90°: 판 긴 방향 ±X → ±Z(옆바퀴 축과 나란함), 위(+Y) 그대로
_H30 = MO19.hole("cross_back")
_bot30 = np.array(_H30["pos"], float) + np.array(_H30["dir"], float) * _DEP22   # 소켓 바닥(축 아래 끝 자리, 22번과 같은 깊이)
_half30 = float(partlib.get("축")["size"][1]) / 2
_tail30 = np.array(AX26.p, float) - np.array([0.0, _half30, 0.0])   # 축 아래 끝
_face30 = np.array(_H30["pos"], float)   # 초록 링 = 십자 구멍 윗면
_hv30 = round(float(_DEP22) + mv.plate_hover(), 1)   # 떠 있는 축 아래 끝이 모터 윗면에서 판 묶음 띄움만큼 위(책 30번의 벌어진 거리와 같은 정도)
s30.move_made(_G30, R_Y30, pivot=_tail30, shift=tuple(float(v) for v in (_bot30 - _tail30)), dir=[0, 1, 0], hover=_hv30, group="mm30", marks={id(AX26): [rnd(_face30)]})
A.steps[29].cam = (0.67, 0.52, False, None, None, None); A.steps[29].camSrc = "fit"

# ── 31 ── 교재 15쪽 31: 1번에서 분리해 둔 메인보드를 흰 59프레임(4번 위 판) 가운데 줄 5칸·7칸 구멍(h23·h33, 뒤=바퀴 쪽 끝이 1칸)에 돌기 2개로 위에서 끼운다(초록 링 2·화살표 2).
#   방향: 단자(로컬 -z) 뒤(-X, 바퀴·기어 쪽), 노란 버튼(로컬 +z) 앞(+X, 블레이드 쪽). 모드 1번 불.
import cable3 as _c3
s31 = SKEL[30]; s31.kw.pop("noPart", None)
s31.note = "[교재 31] 메인보드를 흰 판 가운데 줄 구멍 두 곳에 위에서 끼워요. 케이블 꽂는 곳이 뒤(바퀴 쪽), 노란 버튼이 앞(블레이드 쪽)이에요."
R_MB31 = np.array([[0.0, 0.0, 1.0], [0.0, 1.0, 0.0], [-1.0, 0.0, 0.0]])   # 로컬 +z(버튼) → +X
_t31 = Part(MB1.n, R_MB31, MB1.p, s31, {})
_sh31 = merge_shift(_t31, "p1", PL4, "h23")
s31.move_made(Group("메인보드", [MB1]), R_MB31 @ MB1.R.T, pivot=tuple(float(v) for v in MB1.p), shift=tuple(float(v) for v in _sh31), dir=[0, 1, 0], hover=mv.plate_hover(), group="mb31", marks="auto")
_MODE31 = _c3.mode_mark(MB1.p, MB1.R, 1)
for _b in _MODE31: _b["follow"] = "1:%d" % s1.parts.index(MB1)   # 띄운 메인보드를 따라 같이 뜬다
s31.kw["bands"] = _MODE31
A.steps[30].cam = (0.51, 0.75, False, None, None, None); A.steps[30].camSrc = "fit"

# ── 32 ── 교재 15쪽 32: 새 부품 없음. 앞쪽 서보모터(SV1, 2번)의 흰 케이블을 메인보드 OUTPUT 3 에 꽂는다 — 양 끝 잭 + 짧은 3선(긴 중간 선은 안 그림, 5_부품사전 3P 케이블), 단자 3 색 테두리, 말풍선 'OUTPUT 3'·'※ 서보모터: OUT3'.
from cubo_finish import board_cables
s32 = SKEL[31]; s32.kw["madeNoPart"] = True   # 새 부품이 없는 번호 — noPart 는 그대로 둔다
s32.note = "[교재 32] 앞쪽 서보모터의 케이블을 메인보드 OUTPUT 3 단자에 꽂아요.\n※ 서보모터: OUT3"
s32.kw["bands"] = _c3.mode_mark(MB1.p, MB1.R, 1) + board_cables((np.array(MB1.p, float), np.array(MB1.R, float)), (np.array(SV1.p, float), np.array(SV1.R, float)), [], "3")
s32.kw["bookMark"] = {"type": "caution", "label": "OUTPUT 3 · ※ 서보모터: OUT3"}
A.steps[31].cam = (1.43, 0.58, False, None, None, None); A.steps[31].camSrc = "eye"   # 책 32번: 블레이드가 앞·아래, 큰바퀴가 뒤·위(축선 격자 없음)

# ── 33 ── 교재 16쪽 33: 새 부품 없음. DC모터 케이블 2개를 메인보드 양옆 소켓에 — 회전 모터(19번 MO19, 위쪽 기어 쪽) = L MOTOR, 구동 모터(5번 MO5) = R MOTOR.
#   좌우를 메인보드 로컬 x 로 못 나눠(두 모터 모두 x≈0) board_cables 에 직접 적는다. 32번 서보 선(OUT3)은 그대로 남는다.
s33 = SKEL[32]; s33.kw["madeNoPart"] = True
s33.note = "[교재 33] 모터 케이블 2개를 메인보드 양옆에 꽂아요. 위쪽 회전 모터는 L MOTOR, 아래쪽 구동 모터는 R MOTOR 예요.\n※ 모터 연결 위치 주의"
_P33 = lambda q: (np.array(q.p, float), np.array(q.R, float))
s33.kw["bands"] = _c3.mode_mark(MB1.p, MB1.R, 1) + board_cables(_P33(MB1), _P33(SV1), [(_P33(MO19), "L"), (_P33(MO5), "R")], "3")
s33.kw["bookMark"] = {"type": "caution", "label": "회전 모터 · 구동 모터 · ※ 모터 연결 위치 주의"}
A.steps[32].cam = (1.0, 0.6, False, None, None, None); A.steps[32].camSrc = "eye"   # 책 33번: 블레이드가 앞·아래, 큰바퀴가 뒤·위(축선 격자 없음)

mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
import stepchecks; stepchecks.apply(A, "bladebattle")
# 완성 화면: 33번까지의 케이블 + 모드 1번 불(카드·3D 리모컨 없음), 완성 사진(00.jpg) 방향(감독.md "마지막 번호 뒤")
A.meta["finalSlot"] = 0
A.meta["lift"][str(len(A.steps) + 1)] = A.meta["lift"].get(str(len(A.steps)), 0.0)
A.meta["finalBands"] = board_cables(_P33(MB1), _P33(SV1), [(_P33(MO19), "L"), (_P33(MO5), "R")], "3") + _c3.mode_mark(MB1.p, MB1.R, 1)

# 03 부품 정리(1차) — 책 그림에서 읽은 번호별 사용 부품(합계 = LIST 100개, 리모컨 1·리튬인산철 SET 1 은 조립하지 않음)
USED = {1: "서보모터 1", 2: "59프레임 1, 서보고정볼트 1", 3: "515프레임 1, 리벳 4", 4: "59프레임 1, 리벳 4, 12볼트 1, 너트 1",
        5: "DC모터 1", 6: "315프레임 2, 3단블록 8", 7: "없음(합치는 단계)", 8: "35프레임 1, 리벳 4", 9: "59프레임 1, 35프레임 1",
        10: "25프레임 4, 2단블록 4", 11: "515프레임 1", 12: "작은바퀴 2, 축 2, 부시 4", 13: "부시 2", 14: "부시 2", 15: "둥근서보혼 1", 16: "리벳 4, 12볼트 1",
        17: "515프레임 1", 18: "215프레임 1, 리벳 4", 19: "DC모터 1", 20: "37프레임 2", 21: "중간바퀴 2, 축 2, 부시 4", 22: "없음(합치는 단계)",
        23: "315프레임 1, 리벳 4, 큰기어 1", 24: "3단블록 2", 25: "315프레임 1", 26: "축 1, 부시 1", 27: "큰기어 1, 부시 2", 28: "중간바퀴 2, 축 2, 부시 2",
        29: "부시 2", 30: "없음(합치는 단계)", 31: "메인보드 1", 32: "없음(서보모터 케이블 연결)", 33: "없음(DC모터 케이블 연결)"}
for _i, _u in USED.items():
    _pp = A.steps[_i - 1].note.split("\n▣ 사용 부품:")
    _tail = ("\n" + _pp[1].split("\n", 1)[1]) if len(_pp) > 1 and "\n" in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + "\n▣ 사용 부품: " + _u + _tail

A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("bladebattle_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("bladebattle_entry.js", "w", encoding="utf-8").write(js_entry(A))
    _df = json.load(open("bladebattle_def.json", encoding="utf-8")) if _o.path.exists("bladebattle_def.json") else {}
    _df["lift"] = A.meta.get("lift") or {}   # 검사(design-verify.js 바닥 기준)가 번호별 화면 올림을 알도록 — 값은 floor_lift_all 계산값
    json.dump(_df, open("bladebattle_def.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
