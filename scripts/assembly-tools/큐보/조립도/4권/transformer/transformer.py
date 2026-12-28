# 큐보 4권 트랜스포머(교재 38~45쪽) — 조립 프로그램(asmlib)으로 만든다.  (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 30개 종류):
#   2단블록 4
#   3단블록 11
#   15프레임 1
#   17프레임 4
#   115프레임 1
#   27프레임 1
#   29프레임 4
#   35프레임 4
#   37프레임 3
#   39프레임 3
#   315프레임 2
#   59프레임 3
#   515프레임 1
#   713프레임 2
#   리벳 43
#   부시 10
#   축 4
#   DC모터 2
#   메인보드 1
#   리모컨 1
#   중간바퀴 2
#   스프라켓 2
#   캐터필러 28
#   너트 6
#   8볼트 4
#   12볼트 3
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

A = Asm("cubo-4-transformer", "트랜스포머", "교재 38~45쪽 · 트랜스포머 (1~41단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("transformer_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("transformer_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)
A.meta["moveGroupPerStep"] = True   # 4번 묶음이 5번·7번에서 각각 옮겨진다 — 번호마다의 묶음 이름을 쓴다

# 쪽 표(01): 38쪽 완성품·LIST·1~2 / 39쪽 3~8 / 40쪽 9~14 / 41쪽 15~20 / 42쪽 21~26 / 43쪽 27~32 / 44쪽 33~38 / 45쪽 39~41+완성 (46~47쪽 작동방법·프로그램)
_PAGE = {**{n: 38 for n in (1, 2)}, **{n: 39 + (n - 3) // 6 for n in range(3, 39)}, **{n: 45 for n in (39, 40, 41)}}
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True) for _n in range(1, 42)]
for _k in range(1, 42): A.steps[_k - 1].cam = (-0.79, 0.95, False, None, None, None); A.steps[_k - 1].camSrc = "guess"

import moves as mv
import partlib, hovercheck
NL = chr(10)

# ── 1 ── 교재 38쪽 1: 서보모터 영점 잡기 안내(결합 없음). 서보(출력축 위·선 먼 쪽)를 먼저, 메인보드(OUTPUT 3 먼 쪽)를 왼쪽에 나중에 놓는다.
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
A.steps[0].cam = (0.0, 0.7, False, None, None, None); A.steps[0].camSrc = "eye"

# ── 2 ── 교재 38쪽 2: 39프레임(9×3, 긴 방향 Z)을 눕힌 서보 위에 얹고 서보고정볼트 2개(가운데 줄 칸3·8, 칸1 = +Z 끝 = 선 반대쪽). 서보는 출력축 +X·선 -Z.
s2 = SKEL[1]; s2.kw.pop("noPart", None); s2.kw["bandsEnd"] = True
s2.note = "[교재 2] 서보모터를 눕히고 그 위에 39프레임을 얹은 다음, 서보고정볼트 2개를 가운데 줄 구멍으로 넣어 서보 나사 구멍에 조여요. 서보모터 방향(출력축은 옆, 선은 뒤)에 주의해요."
R_SV2 = np.column_stack([[0, 1, 0], [1, 0, 0], [0, 0, -1]]).astype(float)   # 로컬 x(나사 면) → 위, 로컬 y(출력축) → +X, 로컬 z(선) → -Z
s2.move_made(Group("서보모터", [SV1]), R_SV2 @ SV1.R.T, pivot=tuple(float(v) for v in SV1.p), shift=(0.0, float(_half("서보모터", R_SV2)[1] - _half("서보모터", R_SV1)[1]), 0.0), hover=0.01, noGuide=True, group="2servo")
R_Z = np.column_stack([[0, 0, -1], [0, 1, 0], [1, 0, 0]]).astype(float)   # 프레임 긴 방향: 칸1 = +Z
PL2 = s2.place_rest("39프레임", R_Z, "h8", SV1, "s11", (0, 1, 0), hostPose=True, dir=(0, 1, 0), joinOrder=1)
BT2 = [s2.attach("서보고정볼트", np.eye(3), {"p1": (PL2, _h)}, dir=[0, 1, 0], joinOrder=2) for _h in ("h8", "h23")]
A.steps[1].cam = (0.92, 0.79, False, None, None, None); A.steps[1].camSrc = "fit"

# ── 3 ── 교재 39쪽 3: 리벳 4개(39프레임 칸1·칸8의 바깥 두 줄) 위에 315프레임(칸7·14), 8볼트는 칸7 가운데, 너트는 39 아래.
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 39프레임 구멍 네 곳에 리벳을 꽂고 315프레임을 얹어요. 8볼트를 위에서 넣고 아래에서 너트로 조여요."
RV3 = mv.rivets(s3, PL2, ["h1", "h3", "h22", "h24"])
PL3 = mv.plate_on_rivets(s3, "315프레임", R_Z, RV3, ["h19", "h21", "h40", "h42"], faceFromHole=True)
BT3 = s3.attach("8볼트", np.eye(3), {"p1": (PL3, "h20")}, dir=[0, 1, 0], joinOrder=3)
BT3.extra["pegDepth"] = BT3.conn["pegs"][0]["len"]
NT3 = s3.recv("너트", np.eye(3), {"h1": (BT3, "p1")}, dir=[0, -1, 0], joinOrder=4)
A.steps[2].cam = (0.82, 0.87, False, None, None, None); A.steps[2].camSrc = "fit"

# ── 4 ── 교재 39쪽 4(창고 2): 흰 59프레임(9×5, 긴 방향 X) 네 모서리에 리벳, 17프레임 2개를 1·9열에 얹고(17 구멍 1·5, 먼 쪽 -Z 로 2칸 나옴), 8볼트는 아래·너트는 17 위.
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 흰 59프레임 네 모서리에 리벳을 꽂고 17프레임 2개를 얹어요. 8볼트를 판 아래에서 올리고 17프레임 위에서 너트로 조여요. 볼트와 너트 방향에 주의해요."
PL4 = s4.place("59프레임", np.eye(3), (0, float(_half("59프레임", np.eye(3))[1]), 0))
RV4a = mv.rivets(s4, PL4, ["h5", "h1"]); RV4b = mv.rivets(s4, PL4, ["h45", "h41"])
FR4a = mv.plate_on_rivets(s4, "17프레임", R_Z, RV4a, ["h1", "h5"], faceFromHole=True)
FR4b = mv.plate_on_rivets(s4, "17프레임", R_Z, RV4b, ["h1", "h5"], faceFromHole=True)
_FLIP = np.diag([1.0, -1.0, -1.0])
BT4 = [s4.attach("8볼트", _FLIP, {"p1": (PL4, _h)}, dir=[0, -1, 0], joinOrder=3) for _h in ("h3", "h43")]
for _b in BT4: _b.extra["pegDepth"] = _b.conn["pegs"][0]["len"]
NT4 = [s4.recv("너트", _FLIP, {"h1": (_b, "p1")}, dir=[0, 1, 0], joinOrder=4) for _b in BT4]
A.steps[3].cam = (0.71, 0.85, False, None, None, None); A.steps[3].camSrc = "fit"

# ── 5 ── 교재 39쪽 5: 검정 29프레임(2×9, 긴 방향 X)이 59 옆 -Z 에 놓이고 네 모서리에 리벳 4, 4번 묶음(59+17 2개+볼트·너트)이 위에서 내려와 17 의 6·7번째 구멍이 리벳에 얹힌다.
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 검정 29프레임 네 모서리에 리벳 4개를 꽂고, 4번에서 만든 묶음을 위에서 내려 17프레임 끝 구멍(6·7번째)을 리벳에 끼워요."
_G4 = [q for q in s4.parts]                                                    # 4번 묶음(제자리 그대로 — 위로 들었다가 내려온다)
PL5 = s5.place_next("29프레임", np.eye(3), "h2", PL4, "h1", offset=(0, 0, -PITCH), noGuide=True)   # 29 의 -Z 줄 옆(59 와 같은 높이·같은 중심 x). 책에 29 로 가는 화살표 없음(먼저 놓인 판)
PL5.extra["hover"] = 0.01
RV5 = mv.rivets(s5, PL5, ["h1", "h2", "h17", "h18"])
for _r in RV5: _r.extra["joinOrder"] = 0.1   # 사람 손 순서: 리벳을 29 에 먼저 → 4번 묶음(move_made 는 1)
s5.move_made(Group("4번 묶음", _G4), np.eye(3), pivot=np.zeros(3), dir=[0, 1, 0], hover=mv.plate_hover(), group="4묶음",
             marks={id(q): join_marks(q, RV5 + [PL5]) for q in (FR4a, FR4b)}, recv=(FR4a, FR4b))
A.steps[4].cam = (2.54, 0.73, False, None, None, None); A.steps[4].camSrc = "fit"

# ── 6 ── 교재 39쪽 6: 29프레임의 2·8번째 열에 리벳 4, 검정 27프레임(2×7)을 두 17 사이(2~8열, 17 과 같은 층)에 얹는다.
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 29프레임 구멍 네 곳에 리벳 4개를 꽂고 검정 27프레임을 두 17프레임 사이에 얹어요."
RV6 = mv.rivets(s6, PL5, ["h3", "h4", "h15", "h16"])
PL6 = mv.plate_on_rivets(s6, "27프레임", np.eye(3), RV6, ["h1", "h2", "h13", "h14"], faceFromHole=True)
A.steps[5].cam = (2.54, 0.73, False, None, None, None); A.steps[5].camSrc = "fit"

# ── 7 ── 교재 39쪽 7: 315 의 -Z 끝(39 와 겹치는 칸15) 바깥 두 줄에 리벳 2, 6번 묶음을 돌리지 않고 위에서 내려 59 의 +Z 줄 칸4·6 을 리벳에 얹는다. 12볼트는 59 칸5 → 315 h44 → 39 h26, 너트는 39 아래.
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 315프레임 끝 구멍 두 곳에 리벳을 꽂고, 6번에서 만든 묶음을 위에서 내려 끼워요. 12볼트를 위에서 넣고 39프레임 아래에서 너트로 조여요."
RV7 = mv.rivets(s7, PL3, ["h43", "h45"])
for _r in RV7: _r.extra["joinOrder"] = 0.1   # 리벳 먼저 → 6번 묶음(1) → 12볼트 → 너트
_G6 = [q for _s in (s4, s5, s6) for q in _s.parts]                             # 6번까지 만든 창고 2 묶음 전부
_up = np.array((0.0, (PL3.hole("h43")["len"] + PL4.hole("h20")["len"]) / 2, 0.0))   # 315 위에 59 가 포개진다(두 판 두께의 반씩 — 구멍 연결점)
_sh7 = PL3.hole("h43")["pos"] + _up - PL4.hole("h20")["pos"]                    # 59 h20(칸4·+Z 줄) ↔ 315 h43
_mk7 = {}
_keep = (PL4.p.copy(), PL4._base); PL4.p = PL4.p + _sh7; _mk7[id(PL4)] = join_marks(PL4, RV7); PL4.p = _keep[0]   # 안내점 = 옮긴 자리의 리벳 끝(결합에서 계산)
s7.move_made(Group("6번 묶음", _G6), np.eye(3), pivot=np.zeros(3), shift=tuple(float(v) for v in _sh7), dir=[0, 1, 0], hover=mv.plate_hover(), group="6묶음",
             marks=_mk7, recv=(PL4,))
BT7 = s7.attach("12볼트", np.eye(3), {"p1": (PL4, "h25")}, dir=[0, 1, 0], joinOrder=3, hostPose=True)
BT7.extra["pegDepth"] = BT7.conn["pegs"][0]["len"]
NT7 = s7.recv("너트", np.eye(3), {"h1": (BT7, "p1")}, dir=[0, -1, 0], joinOrder=4)
A.steps[6].cam = (1.09, 0.83, False, None, None, None); A.steps[6].camSrc = "fit"

# ── 8 ── 교재 39쪽 8: 315 의 긴 끝(+Z) 칸1·칸5 바깥 두 줄에 리벳 4, 새 흰 59프레임(9×5, 긴 방향 X)의 칸4·6 × 줄1·5 를 얹는다.
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 315프레임의 긴 끝 구멍 네 곳에 리벳 4개를 꽂고 흰 59프레임을 얹어요."
RV8 = mv.rivets(s8, PL3, ["h1", "h3", "h13", "h15"])
PL8 = mv.plate_on_rivets(s8, "59프레임", np.eye(3), RV8, ["h20", "h30", "h16", "h26"], faceFromHole=True)
A.steps[7].cam = (0.63, 0.87, False, None, None, None); A.steps[7].camSrc = "fit"

# ── 9 ── 교재 40쪽 9: 리벳 6(7번 PL4 윗면 4, 8번 PL8 윗면 2) 위에 515프레임(15×5, 긴 방향 Z, 칸1 = +Z 끝)을 6곳 동시에 얹고, 12볼트는 515 칸1 가운데 → PL8 h21 → 315 h14, 너트는 315 아래.
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 흰 판 두 곳 구멍 여섯 곳에 리벳 6개를 꽂고, 검정 515프레임을 위에서 내려 끼워요. 12볼트를 위에서 넣고 315프레임 아래에서 너트로 조여요."
RV9 = mv.rivets(s9, PL4, [(3, 1), (7, 1), (3, 5), (7, 5)]) + mv.rivets(s9, PL8, [(3, 1), (7, 1)])
PL9 = mv.plate_on_rivets(s9, "515프레임", R_Z, RV9, ["h15", "h75", "h11", "h71", "h1", "h61"], faceFromHole=True)
BT9 = s9.attach("12볼트", np.eye(3), {"p1": (PL9, "h31")}, dir=[0, 1, 0], joinOrder=3)
BT9.extra["pegDepth"] = BT9.conn["pegs"][0]["len"]
NT9 = s9.recv("너트", np.eye(3), {"h1": (BT9, "p1")}, dir=[0, -1, 0], joinOrder=4)
A.steps[8].cam = (1.09, 1.0, False, None, None, None); A.steps[8].camSrc = "fit"

# ── 10 ── 교재 40쪽 10(창고 2): 세운 3단블록(긴 방향 Y, 끼움 핀 면 +X)의 맨 아래 구멍(h1)에 뒤(-Z)에서 2단블록(긴 방향 Z, 핀 위·아래)의 끝 돌기(p1)를 끼운다 — ㄴ 모양.
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 10)}   # 새 창고 — 앞 번호 부품이 결합 검사·띄움의 장애물로 읽히지 않게 놓기 전에 숨긴다
s10.note = "[교재 10] 3단블록을 세우고, 2단블록의 끝 돌기를 3단블록 맨 아래 옆 구멍에 뒤에서 끼워 ㄴ 모양을 만들어요."
R_B10 = np.column_stack([[0, 1, 0], [0, 0, 1], [1, 0, 0]]).astype(float)   # 긴 방향(로컬 x) → 위, 구멍(로컬 y) → +Z, 옆 핀(로컬 z) → +X
B3_10 = s10.place("3단블록", R_B10, (0, float(_half("3단블록", R_B10)[1]), 0))
R_B2 = np.column_stack([[0, 0, 1], [1, 0, 0], [0, 1, 0]]).astype(float)    # 긴 방향 → +Z(p1 이 3단블록 쪽), 구멍 → +X, 핀 → 위·아래
B2_10 = s10.attach("2단블록", R_B2, {"p1": (B3_10, "h1")}, dir=[0, 0, -1])
A.steps[9].cam = (0.82, 1.13, False, None, None, None); A.steps[9].camSrc = "fit"

# ── 11 ── 교재 40쪽 11(창고 3): 서보혼(긴 방향 X, 둥근 끝 +X)의 구멍 h1·h2 에 뒤(-Z)에서 3단블록의 옆 핀 2개, 앞(+Z)의 15프레임 3·4번 구멍이 서보혼 돌기(p3·p4)를 받는다.
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 11)}   # 새 창고 — 앞 번호 부품이 결합 검사·띄움의 장애물로 읽히지 않게 놓기 전에 숨긴다
s11.note = "[교재 11] 서보혼의 끝 두 구멍에 3단블록의 핀 2개를 끼우고, 반대쪽에서 15프레임의 3·4번째 구멍을 서보혼 돌기 2개에 끼워요."
R_HN = np.column_stack([[1, 0, 0], [0, 0, -1], [0, 1, 0]]).astype(float)   # 긴 방향 X, 돌기(로컬 -y) → +Z
HN11 = s11.place("서보혼", R_HN, (0, float(B2_10.p[1]), 0))   # 높이 = 10번 2단블록 끝 돌기 높이(12번에서 수평으로 끼움)
B3_11 = s11.attach("3단블록", np.eye(3), {"p4": (HN11, "h1"), "p3": (HN11, "h2")}, dir=[0, 0, -1], joinOrder=2)
FR11 = s11.recv("15프레임", R_HN, {"h3": (HN11, "p3"), "h4": (HN11, "p4")}, dir=[0, 0, 1], joinOrder=1)   # 프레임 먼저(12번에서 화살표가 10번 묶음→프레임 쪽이 되게 순서 1)
A.steps[10].cam = (0.57, 0.89, False, None, None, None); A.steps[10].camSrc = "fit"

# ── 12 ── 교재 40쪽 12(10 + 11): 10번 묶음을 돌리지 않고, 2단블록의 남은 끝 돌기(p2)를 15프레임 앞면의 왼쪽에서 2번째 구멍(h2)에 끼운다.
s12 = SKEL[11]; s12.kw.pop("noPart", None); s12.kw["madeNoPart"] = True
s12.note = "[교재 12] 10번에서 만든 묶음의 2단블록 끝 돌기를 11번 15프레임의 왼쪽에서 2번째 구멍에 끼워요."
_sh12 = merge_shift(B2_10, "p2", FR11, "h2")
_keep = (B2_10.p.copy(), B2_10._base); B2_10.p = B2_10.p + _sh12; _mk12 = {id(B2_10): join_marks(B2_10, [FR11])}; B2_10.p = _keep[0]
s12.move_made(Group("10번 묶음", [B3_10, B2_10]), np.eye(3), pivot=np.zeros(3), shift=tuple(float(v) for v in _sh12), dir=[0, 0, 1], hover=mv.plate_hover(), group="10묶음", marks=_mk12)
A.steps[11].cam = (0.49, 0.89, False, None, None, None); A.steps[11].camSrc = "fit"

s12.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 10)}
# ── 13 ── 교재 40쪽 13: 검정 713프레임(13×7, 긴 방향 Z) 위에 12번 묶음을 돌리지 않고 내려 끼운다. 책 시점 앞쪽 긴 변(+X) 1줄의 1~3칸(1칸 = +Z 끝) = 3단블록 아래 핀 1 + 2단블록 아래 핀 2, 12볼트 = 2줄 5칸(11번 3단블록 가운데 구멍), 너트는 713 아래.
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 10)}
s13.note = "[교재 13] 검정 713프레임의 앞줄 구멍 세 곳에 12번 묶음의 아래 핀 3개를 끼우고, 12볼트를 3단블록 위에서 넣어 판 아래에서 너트로 조여요."
_G13 = s10.parts + s11.parts                                                   # 12번 묶음(돌리지 않음)
PL13 = s13.recv("713프레임", R_Z, {"h79": (B3_10, "p2"), "h80": (B2_10, "p5"), "h81": (B2_10, "p6")}, dir=[0, -1, 0], noGuide=True, joinOrder=0.1, hover=0.01)
_mk13 = {id(_q): join_marks(_q, [PL13]) for _q in (B3_10, B2_10)}
_h13 = PL13.hole("h70"); _mk13[id(B3_11)] = [[round(float(v), 2) for v in _h13["pos"] + np.array((0.0, _h13["len"] / 2, 0.0))]]   # 볼트가 지나는 판 구멍 입구(노란 링)
s13.move_made(Group("12번 묶음", _G13), np.eye(3), pivot=np.zeros(3), dir=[0, 1, 0], hover=mv.plate_hover(), group="12묶음", marks=_mk13)
BT13 = s13.attach("12볼트", np.eye(3), {"p1": (B3_11, "h2")}, dir=[0, 1, 0], joinOrder=3)
BT13.extra["pegDepth"] = BT13.conn["pegs"][0]["len"]
NT13 = s13.recv("너트", np.eye(3), {"h1": (BT13, "p1")}, dir=[0, -1, 0], joinOrder=4)
A.steps[12].cam = (0.98, 0.79, False, None, None, None); A.steps[12].camSrc = "fit"

# ── 14 ── 교재 40쪽 14: DC모터를 713 위에서 내려 아래 돌기 2개를 2칸의 4줄·6줄(한 줄 건너)에 끼운다. 십자+보스 면 = +Z(713 짧은 변 바깥), 윗돌기 2개 = +Y, 케이블 = +X.
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] DC모터의 아래 돌기 2개를 713프레임 끝에서 2번째 칸의 구멍 두 곳(한 칸 건너)에 위에서 끼워요. 빨간 십자 구멍은 판 바깥쪽, 선은 옆(1줄 쪽)으로 나와요."
R_DC14 = orient("DC모터", {"홀면 +y": "+Z", "돌기면 -x": "아래"})
MO14 = s14.attach("DC모터", R_DC14, {"p5": (PL13, "h41"), "p6": (PL13, "h15")}, dir=[0, 1, 0])
A.steps[13].cam = (0.60, 0.84, False, None, None, None); A.steps[13].camSrc = "fit"

# ── 15 ── 교재 41쪽 15: 10번 3단블록의 +Z 면 위·아래 구멍에 리벳 2(가운데 구멍은 빔), 회색 37프레임(세로 3줄 × 가로 7칸 X)을 +Z 에서 밀어 끼운다. 가운데 줄 1·5칸 = 모터 보스 2, 7칸(+X) 위·아래 = 리벳 2.
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 3단블록의 위·아래 구멍에 리벳 2개를 꽂고, 37프레임을 앞에서 밀어 모터 돌기 2개와 리벳에 끼워요."
R_Z15 = np.column_stack([[1, 0, 0], [0, 0, 1], [0, -1, 0]]).astype(float)   # 로컬 y(구멍·리벳 축) → +Z, 3줄 → 세로
RV15 = mv.rivets(s15, B3_10, ["h1", "h3"], R=R_Z15, dir=[0, 0, 1])
PL15 = s15.recv("37프레임", R_Z15, {"h2": (MO14, "p2"), "h14": (MO14, "p1"), "h19": (RV15[1], "돌기면 +y 1"), "h21": (RV15[0], "돌기면 +y 1")}, dir=[0, 0, 1], joinOrder=2, hover=mv.plate_hover())
A.steps[14].cam = (0.59, 0.91, False, None, None, None); A.steps[14].camSrc = "fit"

# ── 16 ── 교재 41쪽 16(창고 3): 회색 37프레임(세로 3줄 × 가로 7칸 X) +Z 면에, 가운데 줄 1·5칸(-X 끝부터)에 DC모터 보스 2(15번의 거울), 7칸에 3단블록 뒤쪽 핀 3(p8·p6·p7). 모터 = 14번 자세를 월드 X 둘레 180도(보스·십자 -Z, 윗돌기 +Y, 케이블 +X).
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 16)}   # 새 창고 — 앞 번호 부품이 결합 검사·띄움의 장애물로 읽히지 않게 놓기 전에 숨긴다
s16.note = "[교재 16] 새 37프레임의 7번째 칸에 3단블록의 핀 3개를 끼우고, DC모터의 앞 돌기 2개를 가운데 줄 1번째·5번째 구멍에 끼워요. 빨간 십자 구멍은 바깥쪽, 선은 옆으로 나와요."
R_Z16 = np.column_stack([[1, 0, 0], [0, 0, -1], [0, 1, 0]]).astype(float)   # 로컬 -y(모터 쪽 홀면) → +Z, 3줄 → 세로
R_DC16 = orient("DC모터", {"홀면 +y": "-Z", "돌기면 -x": "위"})
PL16 = s16.place("37프레임", R_Z16, (0, float(_half("DC모터", R_DC16)[1]), 0))   # 높이 = 모터(프레임 가운데 줄에 붙음)의 아래가 바닥(A4)
R_B16 = np.column_stack([[0, 1, 0], [-1, 0, 0], [0, 0, 1]]).astype(float)   # 긴 방향 → 위, 구멍 → ±X, 옆 핀 → ±Z
B3_16 = s16.attach("3단블록", R_B16, {"p8": (PL16, "h19"), "p6": (PL16, "h20"), "p7": (PL16, "h21")}, dir=[0, 0, 1], joinOrder=1)
MO16 = s16.attach("DC모터", R_DC16, {"p2": (PL16, "h2"), "p1": (PL16, "h14")}, dir=[0, 0, 1], joinOrder=2)
A.steps[15].cam = (0.4, 0.95, False, None, None, None); A.steps[15].camSrc = "fit"

# ── 17 ── 교재 41쪽 17(15 + 16): 16번 묶음을 돌리지 않고 713 -Z 끝에 내려 끼운다. 모터 아래 돌기 2 = -Z 끝에서 2번째 칸의 4·6줄(14번의 거울), 3단블록 아래 핀 1 = 1줄(+X) 끝 칸.
s17 = SKEL[16]; s17.kw.pop("noPart", None); s17.kw["madeNoPart"] = True
s17.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 10)}
s17.note = "[교재 17] 16번에서 만든 묶음을 713프레임의 반대쪽 끝에 내려, 모터 아래 돌기 2개와 3단블록 아래 핀 1개를 끼워요."
_sh17 = merge_shift(MO16, "p3", PL13, "h51")
_keep = [(_q, _q.p.copy(), _q._base) for _q in (B3_16, MO16)]
for _q, _p0, _b0 in _keep: _q.p = _p0 + _sh17
_mk17 = {id(_q): join_marks(_q, [PL13]) for _q in (B3_16, MO16)}
for _q, _p0, _b0 in _keep: _q.p = _p0
s17.move_made(Group("16번 묶음", [PL16, B3_16, MO16]), np.eye(3), pivot=np.zeros(3), shift=tuple(float(v) for v in _sh17), dir=[0, 1, 0], hover=mv.plate_hover(), group="16묶음", marks=_mk17)
A.steps[16].cam = (0.70, 0.69, False, None, None, None); A.steps[16].camSrc = "fit"

# ── 18 ── 교재 41쪽 18(창고 3): 눕힌 39프레임(9×3, 긴 방향 Z, 칸1 = +Z 끝)의 3칸·7칸에 3단블록 2개를 위에서, 아래쪽 옆 핀 3개(p8·p6·p7)를 1~3줄에 끼운다.
s18 = SKEL[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] 39프레임을 눕혀 놓고, 3단블록 2개의 옆 핀 3개를 끝에서 3번째 칸과 7번째 칸에 위에서 끼워요."
s18.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 18)}   # 새 창고 — 놓기 전에 숨겨야 띄움 계산이 앞 창고 부품을 장애물로 읽지 않는다
R_B18 = np.column_stack([[1, 0, 0], [0, 0, -1], [0, 1, 0]]).astype(float)   # 긴 방향 X(프레임 3줄), 옆 핀 -z → 아래, 구멍 → 프레임 긴 방향
PL18 = s18.place("39프레임", R_Z, (0, float(_half("39프레임", R_Z)[1]), 0))
B18 = [s18.attach("3단블록", R_B18, {"p8": (PL18, "h%d" % _h), "p6": (PL18, "h%d" % (_h + 1)), "p7": (PL18, "h%d" % (_h + 2))}, dir=[0, 1, 0], joinOrder=1) for _h in (7, 19)]
for _b in B18: _b.extra["skipMates"] = ["3단블록.p6"]   # 교재 18은 바깥 핀(1·3줄)만 화살표(가운데 핀도 같이 꽂히지만 안 그린다)
A.steps[17].cam = (1.20, 0.68, False, None, None, None); A.steps[17].camSrc = "fit"

# ── 19 ── 교재 41쪽 19(17 + 18): 18번 묶음을 90도 세워(긴 방향 Z, 블록은 +X, 프레임은 바깥) 713 의 -X 긴 변(서보혼 반대쪽)에 내려, 블록 아래 핀 p1 2개를 713 h5·h9(z -10·-50)에 끼운다.
s19 = SKEL[18]; s19.kw.pop("noPart", None); s19.kw["madeNoPart"] = True
s19.note = "[교재 19] 18번에서 만든 묶음을 90도 세워, 713프레임의 긴 변(서보혼 반대쪽)에 내려 3단블록 2개의 아래 핀을 끼워요."
R19 = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], float)   # 18번의 위(+Y) → +X, 3줄 방향(+X) → 아래
_keep19 = [(_q, _q.p.copy(), _q.R.copy(), _q._base) for _q in [PL18] + B18]
for _q, _p0, _r0, _b0 in _keep19: _q.p = R19 @ _p0; _q.R = R19 @ _r0
_sh19 = merge_shift(B18[0], "p1", PL13, "h5")
for _q, _p0, _r0, _b0 in _keep19: _q.p = R19 @ _p0 + _sh19
_mk19 = {id(_q): join_marks(_q, [PL13]) for _q in B18}
for _q, _p0, _r0, _b0 in _keep19: _q.p = _p0; _q.R = _r0
s19.move_made(Group("18번 묶음", [PL18] + B18), R19, pivot=np.zeros(3), shift=tuple(float(v) for v in _sh19), dir=[0, 1, 0], hover=mv.plate_hover(), group="18묶음", marks=_mk19)
A.steps[18].cam = (1.14, 0.64, False, None, None, None); A.steps[18].camSrc = "fit"

# ── 20 ── 교재 41쪽 20: 새 검정 713프레임(13×7, 긴 방향 Z, 13번과 같은 방향)을 위에서 내려 덮는다. 링 8 = DC모터 윗돌기 4 + 3단블록 끝 돌기 4(10·16번 블록 2 + 18번 블록 2).
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 10)}
s20.note = "[교재 20] 새 713프레임을 위에서 내려 DC모터의 윗돌기 4개와 3단블록의 끝 돌기 4개에 한꺼번에 끼워요."
PL20 = s20.recv("713프레임", R_Z, {"h41": (MO14, "p3"), "h15": (MO14, "p4"), "h51": (MO16, "p5"), "h25": (MO16, "p6"), "h79": (B3_10, "p1"), "h91": (B3_16, "p1"), "h5": (B18[0], "p2"), "h9": (B18[1], "p2")}, dir=[0, 1, 0], joinOrder=1, hover=mv.plate_hover(), hostPose=True)
A.steps[19].cam = (1.04, 0.80, False, None, None, None); A.steps[19].camSrc = "fit"

# ── 21 ── 교재 42쪽 21: 20번까지의 묶음을 월드 X 둘레 180도 뒤집고(20번 713 이 아래, 13번 713 이 위, 서보혼은 +X 앞 그대로), 위에서 리벳 4(13번 713 의 -X 두 줄 3·11칸) → 검정 29(2×9) → 29 의 -X 줄 2·8번째 칸에 리벳 2 → 빨간 17(1×7).
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 10)}
s21.kw["bookMark"] = {"type": "flip", "label": "20 뒤집기"}
s21.note = "[교재 21] 20번까지 만든 것을 뒤집어요. 위로 온 713프레임에 리벳을 꽂고 29프레임을 얹은 다음, 29프레임에도 리벳을 꽂고 17프레임을 얹어요."
_G21 = [_q for _j in range(9, 20) for _q in A.steps[_j].parts]
s21.move_made(Group("20번 묶음", _G21), np.diag([1.0, -1.0, -1.0]), pivot=np.array((0.0, (PL13.p[1] + PL20.p[1]) / 2, PL13.p[2])), dir=[0, 1, 0], hover=0.01, group="뒤집기", noGuide=True)
RV21 = mv.rivets(s21, PL13, ["h3", "h16", "h11", "h24"], hostPose=True)
PL21 = mv.plate_on_rivets(s21, "29프레임", R_Z, RV21, ["h17", "h18", "h1", "h2"], faceFromHole=True)
RV21b = mv.rivets(s21, PL21, ["h3", "h15"])
for _r in RV21b: _r.extra["joinOrder"] = 3
FR21 = mv.plate_on_rivets(s21, "17프레임", R_Z, RV21b, ["h1", "h7"], faceFromHole=True, joinOrder=4)
A.steps[20].cam = (2.25, 0.65, False, None, None, None); A.steps[20].camSrc = "fit"

# ── 22 ── 교재 42쪽 22(9 + 21): 9번 본체(창고 1)는 그대로, 21번 묶음(10~21번 부품)을 돌려(29·17 이 위인 채 월드 Y 둘레 -90도) 서보혼 육각 구멍을 서보 출력축(+X)에 끼운다. 15프레임은 축에서 -Z 로 뻗는다. 8볼트 = 15프레임 끝 구멍 h5 → 서보혼 → 서보 출력축.
s22 = SKEL[21]; s22.kw.pop("noPart", None)
s22.note = "[교재 22] 21번까지 만든 묶음을 돌려 빨간 15프레임에 붙은 서보혼을 서보모터 출력축에 끼우고, 8볼트를 15프레임 끝 구멍으로 넣어 조여요."
_G22 = [_q for _j in range(9, 21) for _q in A.steps[_j].parts]
R22 = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float)   # 월드 Y 둘레 -90도: 서보혼 돌기(-Z) → +X, 긴 방향(+X) → +Z
_h22 = HN11.hole("hex")["pos"].copy()                        # 돌리는 중심 = 서보혼 육각 구멍
s22.move_made(Group("21번 묶음", _G22), R22, pivot=_h22, shift=tuple(float(v) for v in SV1.peg("p1")["pos"] - _h22), dir=[1, 0, 0], hover=mv.plate_hover(), group="서보축", noGuide=True)
R_BOLTX = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], float)   # 볼트 끝(로컬 -y) → -X
BT22 = s22.attach("8볼트", R_BOLTX, {"p1": (FR11, "h5")}, dir=[1, 0, 0], joinOrder=2)
BT22.extra["pegDepth"] = BT22.conn["pegs"][0]["len"]
A.steps[21].cam = (1.20, 1.05, False, None, None, None); A.steps[21].camSrc = "eye"

# ── 23 ── 교재 42쪽 23(창고 2, 2개 만들기 — 책에 두 벌이 함께 그려짐): 상자 = 뒤 35프레임(3×5, 긴 방향 X) + 양 끝 칸에 세운 3단블록 2개(긴 방향 Y, 옆 돌기 앞뒤) + 앞 35프레임. 안내선은 앞 판에만(네 모서리 ↔ 블록 앞면 옆 돌기 1·3줄).
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 35프레임 위에 3단블록을 양 끝에 세우고, 다른 35프레임을 앞에서 끼워 상자를 만들어요. 똑같은 상자를 두 개 만들어요."
s23.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 23)}   # 새 창고 — 놓기 전에 숨겨야 띄움 계산이 앞 창고 부품을 장애물로 읽지 않는다
R35 = np.column_stack([[1, 0, 0], [0, 0, 1], [0, -1, 0]]).astype(float)   # 판 긴 방향 X, 3줄 = 위아래(Y), 두께 = Z
R_BK = np.column_stack([[0, 1, 0], [-1, 0, 0], [0, 0, 1]]).astype(float)   # 블록 긴 방향 Y, 옆 돌기 ±Z, 구멍 ±X
def _box23(back):
    bl = s23.attach("3단블록", R_BK, {"p7": (back, "h1"), "p6": (back, "h2"), "p8": (back, "h3")}, dir=[0, 0, 1], hover=mv.plate_hover(), joinOrder=1)
    br = s23.attach("3단블록", R_BK, {"p7": (back, "h13"), "p6": (back, "h14"), "p8": (back, "h15")}, dir=[0, 0, 1], hover=mv.plate_hover(), joinOrder=1)
    fr = s23.recv("35프레임", R35, {"h1": (bl, "p3"), "h3": (bl, "p5"), "h13": (br, "p3"), "h15": (br, "p5")}, dir=[0, 0, 1], joinOrder=2)
    fr.extra["skipMates"] = ["3단블록.p4"]   # 책 23번은 가운데 돌기에 링·화살표를 그리지 않는다
    return bl, br, fr
BK23a = s23.place("35프레임", R35, (0, float(_half("3단블록", R_BK)[1]), 0))   # 블록 끝 돌기가 판보다 아래로 나오므로 바닥 높이는 블록 반높이
BL23a, BR23a, FR23a = _box23(BK23a)
BK23b = s23.place_next("35프레임", R35, "h2", BK23a, "h14", offset=(4 * PITCH, 0, 0), noGuide=True)   # 오른쪽 상자
BL23b, BR23b, FR23b = _box23(BK23b)
A.steps[22].cam = (-0.44, 0.95, False, None, None, None); A.steps[22].camSrc = "fit"

# ── 24 ── 교재 42쪽 24(22 뒤집기 + 23): 22번까지의 본체(창고 1)를 월드 Z 둘레 180도 뒤집고(8번 흰 59 = +Z 끝이 아래쪽, 315 가 그 위), 23번 상자 2개를 90도 돌려(긴 방향 Z) 흰 59 네 모서리 구멍에 아래 끝 돌기를 내려 끼운다.
s24 = SKEL[23]; s24.kw.pop("noPart", None); s24.kw["madeNoPart"] = True
s24.kw["hideMade"] = {"1:1": "메인보드 (39번에서 사용)"}
s24.kw["bookMark"] = {"type": "flip", "label": "22 뒤집기"}
s24.note = "[교재 24] 22번까지 만든 것을 뒤집어요. 23번에서 만든 상자를 흰 59프레임의 네 모서리 구멍에 위에서 내려 끼워요."
_G24 = [_q for _j in range(0, 22) for _q in A.steps[_j].parts if _q is not A.steps[0].parts[1]]
s24.move_made(Group("22번 묶음", _G24), np.diag([-1.0, -1.0, 1.0]), pivot=np.array((PL8.p[0], PL8.p[1], 0.0)), dir=[0, 1, 0], hover=0.01, group="뒤집기", noGuide=True)
R_Y90 = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)   # 상자 긴 방향 X → -Z
for _k, _box, _hl, _hr in (("상자 A", A.steps[22].parts[0:4], "h45", "h41"), ("상자 B", A.steps[22].parts[4:8], "h5", "h1")):
    _keep24 = [(_q, _q.p.copy(), _q.R.copy(), _q._base) for _q in _box]
    for _q, _p0, _r0, _b0 in _keep24: _q.p = R_Y90 @ _p0; _q.R = R_Y90 @ _r0
    _sh24 = merge_shift(_box[1], "p2", PL8, _hl)   # 상자 왼쪽 블록의 아래 끝 돌기 → 흰 59 모서리 구멍
    for _q, _p0, _r0, _b0 in _keep24: _q.p = R_Y90 @ _p0 + _sh24
    _mk24 = {id(_q): join_marks(_q, [PL8]) for _q in _box[1:3]}
    for _q, _p0, _r0, _b0 in _keep24: _q.p = _p0; _q.R = _r0
    s24.move_made(Group("23번 " + _k, _box), R_Y90, pivot=np.zeros(3), shift=tuple(float(v) for v in _sh24), dir=[0, 1, 0], hover=mv.plate_hover(), group=_k, marks=_mk24)
    print("24", _k, [len(v) for v in _mk24.values()])
A.steps[23].cam = (-0.77, 0.82, False, None, None, None); A.steps[23].camSrc = "fit"

# ── 25 ── 교재 42쪽 25(창고 2, 2개 만들기 — 책에 두 벌이 함께 그려짐): 눕힌 바퀴(스프라켓 1 + 캐터필러 14, 축 = 세계 Y, 허브 관 아래) + 아래에서 올리는 긴 축 + 위(바깥면)에서 끼우는 빨간 부시.
s25 = SKEL[24]; s25.kw.pop("noPart", None)
s25.note = "[교재 25] 스프라켓에 캐터필러를 빙 두른 바퀴의 가운데 구멍으로 긴 축을 아래(돌기 쪽)에서 끼우고, 위에서 부시를 끼워요. 똑같은 바퀴를 두 개 만들어요."
s25.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 25)}   # 새 창고 — 놓기 전에 숨겨야 띄움 계산이 앞 창고 부품을 장애물로 읽지 않는다
R_DN = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)   # 기본 조립세트(축 Z·허브 +Z)를 X 둘레 90도 눕힘 → 축 Y, 허브 관 아래
_szy = lambda n: float(partlib.get(n)["size"][1])
_W25 = 2 * (25.8 + float(partlib.get("캐터필러")["size"][1]) / 2) + PITCH   # 두 바퀴 가운데 사이 = 바퀴 지름 + 한 칸(겹치지 않게 나란히)
SP25, AX25, BU25 = [], [], []
_INS = 3.5   # G6: 스프라켓 허브 관 끝이 옆판 구멍에 들어가는 깊이
# 축에 끼우는 것 = 바깥 부시 + 스프라켓(허브가 판에 든 만큼 뺀다) + 상자(35프레임·3단블록·35프레임) + 안쪽 부시. 남는 길이는 양 끝에 절반씩(책 26~28 에서 부시 바깥으로 축 끝이 보임 — 절반씩은 추정, G21)
_rest = _szy("축") - (_szy("부시") + _szy("스프라켓") - _INS + _szy("35프레임") + _szy("3단블록") + _szy("35프레임") + _szy("부시"))
_out = _szy("스프라켓") / 2 + _szy("부시") + _rest / 2   # 바퀴 가운데 → 축 바깥 끝
_cy = _szy("축") - _out   # 축 아랫끝이 바닥(y=0)에 닿는 바퀴 가운데 높이
for _x in (0.0, _W25):
    _c = np.array((_x, _cy, 0.0))
    _sp, _lk = s25.sprocket_wheel(_c)
    for _q in [_sp] + _lk: _q.p = _c + R_DN @ (_q.p - _c); _q.R = R_DN @ _q.R
    _ax = s25.attach("축", np.eye(3), {"p1": (_sp, "h1")}, dir=[0, -1, 0], joinOrder=1)
    mv.slide_end(_ax, "+y", float(_sp.p[1]) + _out)   # 축 윗끝 = 부시 바깥면 + 남는 길이 절반
    _ax.extra["pegDepth"] = _out   # 구멍 안내점(스프라켓 가운데)에서 축 윗끝까지 깊이
    _bu = mv.on_shaft(s25, "부시", _ax, "+y", against=_sp, joinOrder=2)
    SP25.append(_sp); AX25.append(_ax); BU25.append(_bu)
A.steps[24].cam = (0.01, 0.88, False, None, None, None); A.steps[24].camSrc = "fit"

import asmlib
# ── 26 ── 교재 43쪽 26(25 + 본체): 25번 바퀴 2개를 양옆에서 23번 상자의 가운데 구멍(바깥 35프레임 h8 → 안쪽 35프레임 h8)으로 넣고, 상자 사이에서 빨간 부시 2개를 축 끝에 끼운다. 허브 관(25번의 아래)이 몸통 쪽.
s26 = SKEL[25]; s26.kw.pop("noPart", None)
s26.note = "[교재 26] 25번에서 만든 바퀴 두 개의 축을 양옆에서 상자의 가운데 구멍에 넣고, 두 상자 사이에서 부시X2 를 축 끝에 끼워요."
_box26 = [[BK23a, FR23a], [BK23b, FR23b]]
_midx = sum(q.p[0] for b in _box26 for q in b) / 4
for _k, _plates in enumerate(sorted(_box26, key=lambda b: b[0].p[0])):   # -X 상자 먼저
    _sign = -1.0 if _k == 0 else 1.0   # 바깥 방향(±X)
    _outer, _inner = sorted(_plates, key=lambda q: -_sign * q.p[0])
    _other = min((q for q in _box26[1 - (0 if _plates is _box26[0] else 1)]), key=lambda q: abs(q.p[0] - _midx))   # 맞은편 상자의 안쪽 판
    _h = _outer.hole("h8")
    _face = _h["pos"] + np.array((_sign, 0, 0)) * (_h["len"] / 2)
    _target = _face + np.array((_sign, 0, 0)) * (_szy("스프라켓") / 2 - _INS)   # 허브 관 끝이 판에 _INS 들어간 바퀴 가운데
    _k0 = A.steps[24].parts.index(SP25[_k]); _wheel = A.steps[24].parts[_k0:_k0 + 17]   # 스프라켓·캐터필러14·축·부시
    _Rz = np.array([[0, _sign, 0], [-_sign, 0, 0], [0, 0, 1]], float)   # 바깥(+Y) → 바깥 ±X
    _axle = AX25[_k]
    _mk26 = {id(_axle): [asmlib.rnd(_face)]}   # 화살표 끝 = 바깥 판 h8 구멍 입구(연결점에서 계산)
    s26.move_made(Group("바퀴 %d" % (_k + 1), _wheel), _Rz, pivot=SP25[_k].p.copy(), shift=tuple(_target - SP25[_k].p), dir=[_sign, 0, 0], hover=_szy("축"), group="바퀴%d" % (_k + 1), marks=_mk26)
    _bu = mv.on_shaft(s26, "부시", _axle, [-_sign, 0, 0], against=_inner, joinOrder=2)
    _gap = abs(_other.p[0] - _inner.p[0]) - _szy("35프레임")   # 두 안쪽 판 사이 빈 곳
    _bu.extra["hover"] = (_gap - 2 * _szy("부시")) / 3   # 부시 2개가 서로·판과 고르게 떨어져 뜬다
A.steps[25].cam = (-0.78, 0.93, False, None, None, None); A.steps[25].camSrc = "fit"

# ── 27 ── 교재 43쪽 27: 흰 59프레임(9×5, 긴 방향 X)을 위에서 내려 네 모서리 구멍(h1·h5·h41·h45)을 상자 3단블록 4개의 위 끝 돌기 p1 에 끼운다(24번에서 아래 끝 돌기가 p2 였으므로 위는 p1).
s27 = SKEL[26]; s27.kw.pop("noPart", None)
s27.note = "[교재 27] 흰 59프레임을 위에서 내려, 네 모서리 구멍을 3단블록 4개의 위 돌기에 끼워요."
PL27 = s27.recv("59프레임", np.eye(3), {"h1": (BR23a, "p1"), "h5": (BL23a, "p1"), "h41": (BR23b, "p1"), "h45": (BL23b, "p1")}, dir=[0, 1, 0], hostPose=True)
A.steps[26].cam = (-0.82, 0.90, False, None, None, None); A.steps[26].camSrc = "fit"

# ── 28 ── 교재 43쪽 28: 앞쪽(+Z) 3단블록 2개의 앞면 구멍 h1·h3(가운데 h2 는 비움)에 리벳 4개(책은 꽂힌 모습이지만 리벳은 항상 결합 전에서 시작 — 사용자 2026-12-28), 검정 39프레임(9×3, 긴 방향 X·세움)을 앞에서 네 모서리(h1·h3·h25·h27) 끼운다.
s28 = SKEL[27]; s28.kw.pop("noPart", None)
s28.note = "[교재 28] 앞쪽 3단블록의 맨 위·맨 아래 구멍에 리벳을 꽂고, 39프레임의 네 모서리 구멍을 리벳에 끼워요."
R_RVZ = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)   # 리벳 축 Y → 세계 Z (돌기 p1 이 -Z = 블록 구멍 쪽)
RV28 = mv.rivets(s28, BL23a, ["h1", "h3"], R=R_RVZ, hostPose=True, dir=[0, 0, 1]) + mv.rivets(s28, BL23b, ["h1", "h3"], R=R_RVZ, hostPose=True, dir=[0, 0, 1])
PL28 = mv.plate_on_rivets(s28, "39프레임", R35, RV28, ["h3", "h1", "h27", "h25"], faceFromHole=True, dir=[0, 0, 1])
A.steps[27].cam = (-0.58, 1.01, False, None, None, None); A.steps[27].camSrc = "fit"

# ── 29 ── 교재 43쪽 29: 28번까지(창고 1, 메인보드 제외)를 월드 Z 둘레 180도 뒤집고(8번 흰 59 = PL8 이 윗면, 앞 +Z 는 그대로), PL8 앞쪽 2번째 줄의 3칸(h38~40·h8~10)에 눕힌 3단블록 2개(긴 방향 Z·아래 핀 3개 구멍·위 핀 3개)를 꽂고, 앞에서 빨간 17프레임의 양 끝 구멍(h1·h7)을 블록 앞 끝 돌기에 끼운다.
s29 = SKEL[28]; s29.kw.pop("noPart", None)
s29.note = "[교재 29] 28번까지 만든 것을 뒤집어요. 3단블록 2개를 흰 59프레임의 앞쪽에 눕혀 꽂고, 17프레임을 블록 앞 돌기에 끼워요."
s29.kw["hideMade"] = {"1:1": "메인보드 (39번에서 사용)"}
s29.kw["bookMark"] = {"type": "flip", "label": "28 뒤집기"}
_G29 = [_q for _j in range(0, 28) for _q in A.steps[_j].parts if _q is not A.steps[0].parts[1]]
s29.move_made(Group("28번 묶음", _G29), np.diag([-1.0, -1.0, 1.0]), pivot=np.array((PL8.p[0], PL8.p[1], 0.0)), dir=[0, 1, 0], hover=0.01, group="뒤집기", noGuide=True)
R_B29 = np.column_stack([[0, 0, 1], [1, 0, 0], [0, 1, 0]]).astype(float)   # 긴 방향(로컬 x) → +Z(p1 = 앞), 구멍(로컬 y) → +X, 옆 핀(로컬 ±z) → 위·아래
BL29a = s29.attach("3단블록", R_B29, {"p7": (PL8, "h40"), "p6": (PL8, "h39"), "p8": (PL8, "h38")}, dir=[0, 1, 0], hover=mv.plate_hover(), joinOrder=1, hostPose=True)
BL29b = s29.attach("3단블록", R_B29, {"p7": (PL8, "h10"), "p6": (PL8, "h9"), "p8": (PL8, "h8")}, dir=[0, 1, 0], hover=mv.plate_hover(), joinOrder=1, hostPose=True)
FR29 = s29.recv("17프레임", R35, {"h1": (BL29b, "p1"), "h7": (BL29a, "p1")}, dir=[0, 0, 1], joinOrder=2, hostPose=True)
A.steps[28].cam = (-0.66, 0.97, False, None, None, None); A.steps[28].camSrc = "fit"

# ── 30 ── 교재 43쪽 30: 진회색 37프레임(7×3, 긴 방향 X, 눕힘)을 위에서 내려, 네 모서리 구멍(h1·h3·h19·h21)을 29번 3단블록 2개의 위 핀 앞(p3)·뒤(p5)에 끼운다. 가운데 핀 p4 는 링 없음.
s30 = SKEL[29]; s30.kw.pop("noPart", None)
s30.note = "[교재 30] 37프레임을 위에서 내려, 네 모서리 구멍을 3단블록의 앞·뒤 위 돌기에 끼워요."
PL30 = s30.recv("37프레임", np.eye(3), {"h1": (BL29b, "p5"), "h3": (BL29b, "p3"), "h19": (BL29a, "p5"), "h21": (BL29a, "p3")}, dir=[0, 1, 0], hostPose=True)
PL30.extra["skipMates"] = ["3단블록.p4"]   # 가운데 핀은 가운데 줄 구멍에 들어가지만 책은 앞·뒤 핀 링 4개만 그린다
A.steps[29].cam = (-0.70, 0.90, False, None, None, None); A.steps[29].camSrc = "fit"

# ── 31 ── 교재 43쪽 31: 뒤·오른쪽(+X·-Z)에서 본다(30 돌리기 — 조립체는 안 돌린다). 긴 축을 37프레임 PL15 의 h5 구멍(축 X)을 지나 DC모터 MO14 의 십자 구멍에 +X 바깥에서 밀어 넣고, 빨간 부시를 PL15 바깥 면에 닿게 끼운다. 축 먼저, 그다음 부시.
s31 = SKEL[30]; s31.kw.pop("noPart", None)
s31.note = "[교재 31] 축을 옆판의 구멍에 지나 모터 십자 구멍에 끼우고, 부시를 판에 닿게 끼워요."
s31.kw["bookMark"] = {"type": "rotate", "label": "30 돌리기"}
_AXR31 = np.column_stack([[0, 1, 0], [-1, 0, 0], [0, 0, 1]]).astype(float)   # 로컬 y(돌기 방향) → -X (모터 쪽으로 밀어 넣는다)
_h31 = PL15.hole("h5")
_face31 = _h31["pos"] + np.array((1.0, 0, 0)) * (_h31["len"] / 2)   # PL15 바깥 면의 구멍 입구
_len31 = _szy("축")
_out31 = float(_face31[0]) + 3 * _szy("부시") + _szy("중간바퀴")   # 축 바깥 끝 = PL15 바깥 면 + 바깥 부품(31번 부시 + 32번 중간바퀴 + 부시 2) 합
_end31 = _out31 - _len31   # 축 안쪽 끝 = 바깥 끝 − 축 길이(모터 삽입 깊이는 계산 결과)
AX31 = s31.attach("축", _AXR31, {"p1": (MO14, "cross")}, dir=[1, 0, 0], hostPose=True, joinOrder=1)
mv.slide_end(AX31, "+x", _out31)
AX31.extra["marks"] = [asmlib.rnd(_face31)]   # 링·화살표 = PL15 h5
AX31.extra["pegDepth"] = float(_face31[0]) - _end31
BU31 = mv.on_shaft(s31, "부시", AX31, "+x", against=PL15, joinOrder=2)
A.steps[30].cam = (2.37, 1.13, False, None, None, None); A.steps[30].camSrc = "fit"

# ── 32 ── 교재 43쪽 32: 31번과 같은 시점. 31번 축의 바깥(+X)에서 중간바퀴(허브 구멍 면이 몸통 쪽, 무늬 면이 바깥)를 31번 부시에 닿게, 그다음 빨간 부시 2개를 차례로 끼운다(화살표 한 줄). 첫 부시는 바퀴 바깥 면에 닿고 둘째 부시는 첫 부시에 닿는다.
s32 = SKEL[31]; s32.kw.pop("noPart", None)
s32.note = "[교재 32] 축에 바퀴를 끼우고, 부시 2개를 차례로 끼워요."
WH32 = mv.on_shaft(s32, "중간바퀴", AX31, "+x", R=orient("중간바퀴", {"홀면 -y": "-X"}), against=BU31, joinOrder=1)
BU32a = mv.on_shaft(s32, "부시", AX31, "+x", against=WH32, joinOrder=2)
BU32b = mv.on_shaft(s32, "부시", AX31, "+x", against=BU32a, joinOrder=3)
WH32.extra["hover"] = partlib.get("중간바퀴")["size"][0] + hovercheck.MIN_GAP   # 책 시점에서 축 끝이 바퀴에 가려지지 않게 지름 + 최소 간격만큼 띄운다(부품 치수에서 계산)
A.steps[31].cam = (2.35, 1.10, False, None, None, None); A.steps[31].camSrc = "fit"

# ── 33 ── 교재 44쪽 33: 31번의 반대쪽(-X). 둘째 긴 축을 37프레임 PL16 의 h5 구멍을 지나 둘째 DC모터 MO16 의 십자 구멍에 -X 바깥에서 밀어 넣고, 빨간 부시를 PL16 바깥 면에 닿게 끼운다.
s33 = SKEL[32]; s33.kw.pop("noPart", None)
s33.note = "[교재 33] 반대쪽에도 축을 옆판의 구멍에 지나 모터 십자 구멍에 끼우고, 부시를 판에 닿게 끼워요."
_AXR33 = np.column_stack([[0, -1, 0], [1, 0, 0], [0, 0, 1]]).astype(float)   # 로컬 y(돌기 방향) → +X (모터 쪽으로 밀어 넣는다)
_h33 = PL16.hole("h5")
_face33 = _h33["pos"] - np.array((1.0, 0, 0)) * (_h33["len"] / 2)   # PL16 바깥 면의 구멍 입구
_out33 = float(_face33[0]) - (3 * _szy("부시") + _szy("중간바퀴"))   # 축 바깥 끝 (31번의 거울)
AX33 = s33.attach("축", _AXR33, {"p1": (MO16, "cross")}, dir=[-1, 0, 0], hostPose=True, joinOrder=1)
mv.slide_end(AX33, "-x", -_out33)   # slide_end 의 goal 은 끼우는 방향(-x) 좌표
AX33.extra["marks"] = [asmlib.rnd(_face33)]   # 링·화살표 = PL16 h5
AX33.extra["pegDepth"] = _out33 + _len31 - float(_face33[0])
BU33 = mv.on_shaft(s33, "부시", AX33, "-x", against=PL16, joinOrder=2)
A.steps[32].cam = (-2.17, 0.95, False, None, None, None); A.steps[32].camSrc = "fit"

# ── 34 ── 교재 44쪽 34: 32번의 거울. 33번 축의 바깥(-X)에서 중간바퀴(허브 구멍 면이 몸통 쪽)를 33번 부시에 닿게, 빨간 부시 2개를 차례로 끼운다.
s34 = SKEL[33]; s34.kw.pop("noPart", None)
s34.note = "[교재 34] 축에 바퀴를 끼우고, 부시 2개를 차례로 끼워요."
WH34 = mv.on_shaft(s34, "중간바퀴", AX33, "-x", R=orient("중간바퀴", {"홀면 -y": "+X"}), against=BU33, joinOrder=1)
BU34a = mv.on_shaft(s34, "부시", AX33, "-x", against=WH34, joinOrder=2)
BU34b = mv.on_shaft(s34, "부시", AX33, "-x", against=BU34a, joinOrder=3)
WH34.extra["hover"] = partlib.get("중간바퀴")["size"][0] + hovercheck.MIN_GAP   # 32번과 같은 띄움
A.steps[33].cam = (-2.09, 0.91, False, None, None, None); A.steps[33].camSrc = "fit"

# ── 35 ── 교재 44쪽 35(창고 2): 검정 29(2×9) 2장 사이에 2단블록 3개. 블록은 긴 방향 Z(판의 두 줄 방향), 위·아래 돌기 2개씩이 1·5·9번째 열 두 줄에, 양 끝 돌기는 ±Z(36번에서 +Z 끝이 본체로).
s35 = SKEL[34]; s35.kw.pop("noPart", None)
s35.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 35)}   # 새 창고 — 놓기 전에 숨겨야 띄움 계산이 앞 창고 부품을 장애물로 읽지 않는다
s35.note = "[교재 35] 29프레임 2장 사이에 2단블록 3개를 1·5·9번째 칸에 끼워요. 블록의 위·아래 돌기 2개씩을 두 판의 구멍에 넣고, 끝 돌기는 앞뒤를 향해요."
PB35 = s35.place("29프레임", np.eye(3), (0, float(_half("29프레임", np.eye(3))[1]), 0))
BK35 = [mv.pegs_into(s35, "2단블록", R_B2, PB35, [(_c, 1), (_c, 2)], hole_face="+y", pegs=["p6", "p5"], joinOrder=1) for _c in (1, 5, 9)]
PT35 = s35.recv("29프레임", np.eye(3), {"h1": (BK35[0], "p3"), "h2": (BK35[0], "p4"), "h9": (BK35[1], "p3"), "h10": (BK35[1], "p4"), "h17": (BK35[2], "p3"), "h18": (BK35[2], "p4")}, dir=[0, 1, 0], joinOrder=2)
A.steps[34].cam = (-0.45, 0.70, False, None, None, None); A.steps[34].camSrc = "fit"

# ── 36 ── 교재 44쪽 36(35 + 본체): 35번 묶음을 돌리지 않고, 블록 3개의 +Z 끝 돌기를 본체 뒤쪽(-Z) 39프레임 윗줄의 1·5·9번째 구멍에 끼운다.
s36 = SKEL[35]; s36.kw.pop("noPart", None); s36.kw["madeNoPart"] = True
s36.note = "[교재 36] 35번에서 만든 묶음의 블록 돌기 3개를 뒤쪽 39프레임 윗줄 구멍 세 곳(1·5·9번째)에 끼워요."
_PL18 = next(q for q in A.steps[17].parts if q.n == "39프레임")
_h36 = [_PL18.hole_near(np.array((float(b.p[0]) - 4.2, 10.0, -104.5)))[0]["id"] for b in BK35]   # 윗줄(y=10) 1·5·9번째 = 블록 x 자리
_sh36 = merge_shift(BK35[0], "p1", _PL18, _h36[0])
_keep36 = [(b.p.copy(), getattr(b, "_base", None)) for b in BK35]
_mk36 = {}
for _b, _hh in zip(BK35, _h36):
    _b.p = _b.p + _sh36; _h = _PL18.hole(_hh); _mk36[id(_b)] = [asmlib.rnd(_h["pos"] - np.array((0.0, 0.0, _h["len"] / 2)))]; _b.p = _b.p - _sh36
s36.move_made(Group("35번 묶음", [PB35] + BK35 + [PT35]), np.eye(3), pivot=np.zeros(3), shift=tuple(float(v) for v in _sh36), dir=[0, 0, -1], hover=mv.plate_hover(), group="35묶음", marks=_mk36)
A.steps[35].cam = (3.05, 1.06, False, None, None, None); A.steps[35].camSrc = "fit"

# ── 37 ── 교재 44쪽 37(창고 2 새 조립): 진회색 315(3×15, 세움·긴 방향 X) 윗줄 1·8·15번째 구멍의 리벳 3개(책에 이미 꽂힌 모습 — 화살표 없음)에 흰 115(1×15)를 뒤(-Z, 보는 쪽)에서 끼운다. 38번에서 그대로 평행 이동하는 자세로 만든다.
s37 = SKEL[36]; s37.kw.pop("noPart", None)
s37.note = "[교재 37] 315프레임 윗줄의 1·8·15번째 구멍에 리벳을 꽂고, 115프레임의 구멍을 리벳에 끼워요."
s37.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 37)}   # 새 창고 — 놓기 전에 숨겨야 띄움 계산이 앞 창고 부품을 장애물로 읽지 않는다
PD37 = s37.place("315프레임", R35, (0, float(_half("315프레임", R35)[1]), 0))
R_RV37 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)   # 리벳 축 Y → 세계 -Z (돌기 p1 이 +Z = 판 구멍 쪽)
RV37 = mv.rivets(s37, PD37, ["h1", "h22", "h43"], face="-y", R=R_RV37, dir=[0, 0, -1])   # h1·h22·h43 = 윗줄 1·8·15번째
PW37 = mv.plate_on_rivets(s37, "115프레임", R35, RV37, ["h1", "h8", "h15"], face="+y", dir=[0, 0, -1])
A.steps[36].cam = (2.89, 1.14, False, None, None, None); A.steps[36].camSrc = "fit"

# ── 38 ── 교재 44쪽 38(37 + 본체): 37번 묶음을 돌리지 않고, 315 아랫줄 4·8·12번째 구멍을 35번 2단블록 3개의 뒤(-Z) 끝 돌기 p2 에 끼운다(흰 프레임이 바깥·윗줄).
s38 = SKEL[37]; s38.kw.pop("noPart", None); s38.kw["madeNoPart"] = True
s38.note = "[교재 38] 37번에서 만든 묶음의 315프레임 아랫줄 구멍 세 곳(4·8·12번째)을 뒤쪽 블록 돌기 3개에 끼워요."
_sh38 = -merge_shift(BK35[0], "p2", PD37, "h12")   # 아랫줄 4번째 = 첫째 블록
_p38 = PD37.p.copy(); PD37.p = _p38 + _sh38
_mk38 = join_marks(PD37, BK35)
PD37.p = _p38
s38.move_made(Group("37번 묶음", [PD37] + RV37 + [PW37]), np.eye(3), pivot=np.zeros(3), shift=tuple(float(v) for v in _sh38), dir=[0, 0, -1], hover=mv.plate_hover(), group="37묶음", marks={id(PD37): _mk38}, recv=(PD37,))
print("38", len(_mk38), _sh38)
A.steps[37].cam = (2.93, 0.98, False, None, None, None); A.steps[37].camSrc = "fit"

# ── 39 ── 교재 45쪽 39: 1번에서 놓은 메인보드를 검정 515 상판의 가운데 줄 뒤쪽 구멍 2곳(책 링 2개)에 위에서 끼운다. 버튼 쪽이 뒤(-Z), 단자(OUTPUT) 핀 쪽이 앞(+Z).
s39 = SKEL[38]; s39.kw.pop("noPart", None); s39.kw["madeNoPart"] = True
s39.note = "[교재 39] 메인보드를 검정 상판 뒤쪽의 구멍 두 곳에 끼워요. 노란 버튼이 뒤쪽을 향해요."
_PL9 = next(q for q in A.steps[8].parts if q.n == "515프레임")
R39 = np.diag([-1.0, 1.0, -1.0])   # 버튼(로컬 +z) → 뒤(-Z), OUTPUT(로컬 -x) → 왼쪽(+X)
_h39 = [_PL9.hole_near(np.array((float(_PL9.p[0]), float(_PL9.p[1]), _z)))[0]["id"] for _z in (-55.0, -75.0)]
_keep39 = (MB1.p.copy(), MB1.R.copy())
MB1.R = R39; MB1.p = np.zeros(3)
_t39 = merge_shift(MB1, "p1", _PL9, _h39[0])
MB1.p = _t39; _mk39 = join_marks(MB1, [_PL9])
MB1.p, MB1.R = _keep39
s39.move_made(Group("메인보드", [MB1]), R39, pivot=tuple(float(v) for v in MB1.p), shift=tuple(float(v) for v in (_t39 - MB1.p)), dir=[0, 1, 0], hover=mv.plate_hover(), group="메인보드", marks={id(MB1): _mk39})
print("39", _h39, _mk39, _t39)
A.steps[38].cam = (2.61, 0.97, False, None, None, None); A.steps[38].camSrc = "fit"

# ── 40 ── 교재 45쪽 40: 서보 선을 메인보드 OUT 3 에 연결(글 "OUTPUT 3"·"※ 서보모터 : OUT 3"). 긴 중간 선은 그리지 않는다(5_부품사전). 메인보드 4번 모드(교재 46쪽). 새 부품 없음 — 39번과 같은 구도.
def _cables(k, motors):
    import cubo_finish as _cf, cable3, stepchecks as _sc
    mb = _sc.pose_at(A, MB1, k)
    out = _cf.board_cables(mb, _sc.pose_at(A, SV1, k), [(_sc.pose_at(A, m, k), side) for m, side in motors], port="3")
    # 메인보드 쪽 DC모터 플러그·선 = L 빨강·R 파랑(사용자 2026-12-28). 모터마다 선 3 + 띠 2, 앞 2개가 메인보드 쪽
    for _i, (_m, side) in enumerate(motors):
        for _b in out[len(out) - 5 * (len(motors) - _i):][:2]:
            assert _b["color"] == 0xffffff, "board_cables 순서가 바뀜"
            _b["color"] = 0xef4444 if side == "L" else 0x38a3ff
    return out + cable3.mode_mark(mb[0], mb[1], 4)
s40 = SKEL[39]; s40.kw["madeNoPart"] = True   # 선 연결만 — noPart 는 두고 번호 작업 표시(madeNoPart)만
s40.note = "[교재 40] 서보모터 선을 메인보드의 OUT 3에 연결해요. 검은색 선의 위치를 확인해요."
s40.kw["bands"] = _cables(40, [])
s40.kw["bookMark"] = {"type": "caution", "label": "서보모터 : OUT 3"}
A.steps[39].cam = (2.61, 0.97, False, None, None, None); A.steps[39].camSrc = "eye"

# ── 41 ── 교재 45쪽 41: DC모터 선 2개를 메인보드 왼쪽(L MOTOR)·오른쪽(R MOTOR)에 연결. 39번 자세에서 L 소켓(메인보드 로컬 -x) = 세계 +X 이므로 +X 쪽 모터 → L, -X 쪽 모터 → R(선이 엇갈리지 않는다).
from stepchecks import pose_at as _sc_pose
_side41 = [(m, "L" if float(_sc_pose(A, m, 41)[0][0]) > float(_sc_pose(A, MB1, 41)[0][0]) else "R") for m in (MO14, MO16)]
s41 = SKEL[40]; s41.kw["madeNoPart"] = True
s41.note = "[교재 41] DC모터 선 2개를 메인보드 양옆에 연결해요. 왼쪽 모터는 L, 오른쪽 모터는 R에 꽂아요."
s41.kw["bands"] = _cables(41, _side41)
s41.kw["bookMark"] = {"type": "caution", "label": "메인보드 왼쪽 / 오른쪽에 DC모터 연결"}
A.steps[40].cam = (2.61, 0.97, False, None, None, None); A.steps[40].camSrc = "eye"
print("41", [(side, _sc_pose(A, m, 41)[0].round(1).tolist()) for m, side in _side41])

mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
if str(len(A.steps)) in (A.meta.get("lift") or {}): A.meta["lift"][str(len(A.steps) + 1)] = A.meta["lift"][str(len(A.steps))]   # A11: 완성 화면도 마지막 번호와 같은 올림
import stepchecks; stepchecks.apply(A, "transformer")

# ── 03 부품 정리(1차, 책 그림에서 읽음). 합계 = LIST 와 일치(리모컨·리튬인산철 SET 은 조립하지 않음)
_NONE = "없음(합치는 단계)"
USED = {1: "서보모터 1, 메인보드 1 (영점 잡기 안내, 조립 아님 — 2번·39번에서 이 부품을 쓴다)", 2: "39프레임 1, 서보고정볼트 2",
        3: "315프레임 1, 리벳 4, 8볼트 1, 너트 1", 4: "59프레임 1, 17프레임 2, 리벳 4, 8볼트 2, 너트 2", 5: "29프레임 1, 리벳 4",
        6: "27프레임 1, 리벳 4", 7: "리벳 2, 12볼트 1, 너트 1", 8: "59프레임 1, 리벳 4", 9: "515프레임 1, 리벳 6, 12볼트 1, 너트 1",
        10: "3단블록 1, 2단블록 1", 11: "3단블록 1, 서보혼 1, 15프레임 1", 12: _NONE, 13: "713프레임 1, 12볼트 1, 너트 1", 14: "DC모터 1",
        15: "37프레임 1, 리벳 2", 16: "DC모터 1, 37프레임 1, 3단블록 1", 17: _NONE, 18: "39프레임 1, 3단블록 2", 19: _NONE, 20: "713프레임 1",
        21: "29프레임 1, 17프레임 1, 리벳 6", 22: "8볼트 1", 23: "35프레임 4, 3단블록 4 (2개)", 24: _NONE,
        25: "스프라켓 2, 캐터필러 28, 축 2, 부시 2", 26: "부시 2", 27: "59프레임 1", 28: "39프레임 1, 리벳 4",
        29: "3단블록 2, 17프레임 1", 30: "37프레임 1", 31: "축 1, 부시 1", 32: "중간바퀴 1, 부시 2", 33: "축 1, 부시 1",
        34: "중간바퀴 1, 부시 2", 35: "29프레임 2, 2단블록 3", 36: _NONE, 37: "315프레임 1, 115프레임 1, 리벳 3",
        38: _NONE, 39: _NONE, 40: _NONE, 41: _NONE}
for _i, _u in USED.items():
    _pp = A.steps[_i - 1].note.split("\n▣ 사용 부품:")
    _tail = ("\n" + _pp[1].split("\n", 1)[1]) if len(_pp) > 1 and "\n" in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + "\n▣ 사용 부품: " + _u + _tail

# ── 04 창고 정리(1차): 1 = 본체(서보·앞뒤 판), 2·3 = 따로 만드는 묶음(합칠 때 앞 번호 창고로 가져온다)
_SLOT = {**{i: 1 for i in (1, 2, 3, 7, 8, 9)}, 4: 2, 5: 2, 6: 2, 10: 2, 11: 3, 12: 2, 13: 2, 14: 2, 15: 2, 16: 3, 17: 2, 18: 3, 19: 2, 20: 2, 21: 2,
         22: 1, 23: 2, 24: 1, 25: 2, **{i: 1 for i in range(26, 35)}, 35: 2, 36: 1, 37: 2, **{i: 1 for i in range(38, 42)}}
for _i, _sl in _SLOT.items(): A.steps[_i - 1].kw["slot"] = _sl
_HIST = {1: "창고 1에서 시작 → 그룹 1", 4: "창고 2에서 새로 조립", 7: "창고 2(6번)에서 불러와서 창고 1(3번)과 합침", 10: "창고 2에서 새로 조립",
         11: "창고 3에서 새로 조립", 12: "창고 3(11번)에서 불러와서 10번과 합침", 16: "창고 3에서 새로 조립", 17: "창고 3(16번)에서 불러와서 15번과 합침",
         18: "창고 3에서 새로 조립", 19: "창고 3(18번)에서 불러와서 17번과 합침", 22: "창고 2(21번)에서 불러와서 창고 1(9번)과 합침",
         23: "창고 2에서 새로 조립(2개 만들기)", 24: "창고 2(23번)에서 불러와서 본체와 합침", 25: "창고 2에서 새로 조립(2개 만들기)",
         26: "창고 2(25번)에서 불러와서 본체와 합침", 35: "창고 2에서 새로 조립", 36: "창고 2(35번)에서 불러와서 본체와 합침",
         37: "창고 2에서 새로 조립", 38: "창고 2(37번)에서 불러와서 본체와 합침"}
for _i, _h in _HIST.items(): A.steps[_i - 1].kw["history"] = _h
_R = lambda a, b: set(range(a, b + 1))
_SHOW = {1: set(), 2: {1}, 3: {1, 2}, 4: set(), 5: {4}, 6: {4, 5}, 7: _R(1, 6), 8: _R(1, 7), 9: _R(1, 8), 10: set(), 11: set(),
         12: {10, 11}, 13: _R(10, 12), 14: _R(10, 13), 15: _R(10, 14), 16: set(), 17: _R(10, 16), 18: set(), 19: _R(10, 18), 20: _R(10, 19), 21: _R(10, 20),
         22: _R(1, 21), 23: set(), 24: _R(1, 23), 25: set(), **{k: _R(1, k - 1) for k in range(26, 35)}, 35: set(), 36: _R(1, 35),
         37: set(), **{k: _R(1, k - 1) for k in range(38, 42)}}
for _k, _v in _SHOW.items():
    _hd = {str(_j): "다른 창고 조립품" for _j in range(1, _k) if _j not in _v}
    if 1 < _k < 39 and 1 in _v and len(A.steps[0].parts) > 1: _hd["1:1"] = "메인보드 (39번에서 사용)"   # 1번에서 서보 다음에 메인보드를 놓는다
    if _hd: A.steps[_k - 1].kw["hideMade"] = _hd
    _sm = [_j for _j in sorted(_v) if _SLOT[_j] != _SLOT[_k]]
    if _sm: A.steps[_k - 1].kw["showMade"] = _sm

A.meta["finalSlot"] = 0   # 완성 화면은 전체 보기
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    _df = json.load(open("transformer_def.json", encoding="utf-8")); _df["lift"] = A.meta.get("lift") or {}   # 검사(check_local)의 바닥 기준이 화면과 같은 올림을 읽게
    json.dump(_df, open("transformer_def.json", "w", encoding="utf-8"), ensure_ascii=False)
    json.dump({"steps": steps}, open("transformer_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("transformer_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
