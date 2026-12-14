# 큐보 3권 석궁봇(교재 62~70쪽) — 조립 프로그램(asmlib)으로 만든다.
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 33개 종류):
#   2단블록 13
#   3단블록 16
#   15프레임 1
#   17프레임 4
#   19프레임 1
#   25프레임 2
#   37프레임 6
#   39프레임 5
#   315프레임 2
#   59프레임 1
#   515프레임 1
#   713프레임 2
#   135도프레임 4
#   리벳 7
#   부시 12
#   T축 4
#   축 4
#   작은기어 2
#   큰기어 2
#   DC모터 2
#   메인보드 1
#   리모컨 1
#   고무밴드 1
#   중간바퀴 2
#   캐터필러 28
#   스프라켓 2
#   3P케이블 1
#   큐보너트 2
#   8볼트 3
#   터치센서 1
#   서보모터 1
#   서보고정볼트 2
#   서보혼 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, 'asmlib.py')) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import copy, json, sys
import numpy as np
from asmlib import *
import asmlib

A = Asm("cubo-3-crossbowbot", "석궁봇", "교재 62~70쪽 · 석궁봇 (1~46단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("crossbowbot_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("crossbowbot_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.

# ── 01 번호 등록(뼈대) ── 쪽 표: 62쪽 완성품·LIST·1~2 / 63쪽 3~8 / 64쪽 9~14 / 65쪽 15~20 / 66쪽 21~26 / 67쪽 27~32 / 68쪽 33~38 / 69쪽 39~44 / 70쪽 45+완성
_PAGE = {1: 62, 2: 62, **{n: 63 + (n - 3) // 6 for n in range(3, 45)}, 45: 70, 46: 70}
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True) for _n in range(1, 47)]
for _s in SKEL: _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"

import moves as mv

# ── 1 ── 교재 62쪽 1(창고 1, 첫 번호): 아래 작은 37프레임(3×7)을 누이고(긴 쪽이 Z), 그 위에 315프레임(3×15, 긴 쪽 X)을 얹는다.
#   책: 37 의 리벳 2개(주황) 가 315 의 초록 링 2개에 꽂힌다. 315 칸3·줄2 ↔ 37 칸2·줄1, 315 칸2·줄3 ↔ 37 칸3·줄2. 가운데(315 칸2·줄2 = 37 칸2·줄2) 노랑 링 = 8볼트(위에서) + 너트(아래에서).
#   37 은 315 에 직각(37 칸 = Z 방향, 37 줄 = -X 방향): 37 칸k 가 315 줄k 의 Z 에, 37 줄1~3 이 315 칸3~1 에 겹친다. 격자 01_P(315)·01_U(37).
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = ("[교재 1] 작은 판(3×7)을 눕히고 그 위에 긴 판(3×15)을 얹어요. 작은 판의 리벳 2개가 긴 판 구멍에 꽂히고, 가운데 구멍에는 위에서 8볼트를 넣고 아래에서 너트로 조여요.")
R_FL = orient("37프레임", {"홀면 +y": "위"})                     # 눕힌 판: 칸 +X, 줄1 이 먼 쪽(−Z)
R_U1 = euler_to_R([0, -90, 0]) @ R_FL                          # 37 은 칸이 +Z 로(315 와 직각): 줄 증가 = −X
PL1 = s1.place("37프레임", R_U1, (0.0, partlib.get("37프레임")["size"][1] / 2, 0.0))   # 새 창고의 첫 부품(A4): 판 두께의 절반 = 바닥에 놓음
RV1, PU1 = mv.rivet_join(s1, PL1, [(2, 1), (3, 2)], "315프레임", orient("315프레임", {"홀면 +y": "위"}), [(3, 2), (2, 3)])
BO1 = s1.attach("8볼트", np.eye(3), {"p1": (PU1, "홀면 +y 열2·줄2")})   # 8볼트: 위에서 315 칸2·줄2 구멍으로
BO1.extra["pegDepth"] = BO1.conn["pegs"][0]["len"]   # 볼트 화살표 꼬리가 돌기 끝에서 떨어진다는 mark 위반 방지(5_부품사전 볼트 ⑤)
BO1.extra["joinOrder"] = 3   # 떠 있는 315(joinOrder 2)보다 나중 — auto_hover 가 315 띄움 바깥으로 계산(5_부품사전 볼트)
NT1 = s1.attach("너트", np.eye(3), {"p1": (PL1, "홀면 -y 열2·줄2")})   # 너트: 37 아래에서 몸통이 구멍으로 올라온다(G3 — 볼트와 같은 회전)
NT1.extra["joinOrder"] = 3   # 너트는 315 판·8볼트 쪽(손 순서: 리벳 → 판 → 볼트·너트)
A.steps[0].cam = (0.55, 0.84, False, None, None, None); A.steps[0].camSrc = "fit"   # 01_P axes_fit: 오차 0.86px(45점), roll 1.1° (01_U 해 θ 0.81 은 화면에서 작은 판 방향이 책과 20° 달라 쓰지 않음)

# ── 2 ── 교재 62쪽 2(창고 1): 3단블록 4개를 1번 판(315) 위에 세운다. 블록 돌기(3개 중 바깥 2개, p3·p5)가 315 구멍 초록 링 2개(줄1·줄3)에 아래로 든다.
#   책 02: 315 칸1(작은 판 위 왼쪽 끝) · 칸8 · 칸10 · 칸15(오른쪽 끝) — 모두 줄1·줄3. 블록은 판 폭(Z) 방향으로 길고 구멍(홀면)은 X 쪽을 본다.
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 3단블록 4개를 긴 판 위에 세워요. 블록 돌기 2개가 긴 판의 구멍 두 줄(바깥 줄)에 들어가요. 하나는 왼쪽 끝(작은 판과 겹친 곳), 둘은 가운데 가까이, 하나는 오른쪽 끝이에요."
R_B3 = orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+X"})
B3S = [mv.pegs_into(s2, "3단블록", R_B3, PU1, [(_c, 3), (_c, 1)], peg_face="+z", hole_face="+y", pegs=["돌기면 +z 1", "돌기면 +z 3"]) for _c in (1, 8, 10, 15)]
A.steps[1].cam = (0.55, 0.73, False, None, None, None); A.steps[1].camSrc = "fit"   # 02_P axes_fit: 오차 0.62px(45점), roll 1.4°

# ── 3 ── 교재 63쪽 3(창고 1): 1~2번 조립(작은 판+315프레임+블록 4개)을 가로축(X)으로 +90° 세워(구멍면 +Y → +Z, 줄 +Z → −Y, 작은 판이 아래로 늘어짐) 블록 끝 돌기 p2(아래쪽)가 흰 59프레임 위를 향한다.
#   책 03: 59프레임 구멍 초록 링 2개 = 칸1·줄1, 칸8·줄1(책 03 확대에서 직접 셈, 두 링 간격 7칸 = 70mm = 블록 칸1·칸8 간격. 격자 03_P 는 한 칸 밀려 읽음). 왼쪽 끝 블록 → 칸1, 오른쪽 가운데쪽 블록(칸8) → 칸8.
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 앞에서 만든 조립을 옆으로 세워요(작은 판이 아래로 늘어져요). 블록 두 개의 아래쪽 끝 돌기가 흰 판 구멍 두 곳에 끼워져요."
G3 = A.group("1~2번 조립", [q for q in A.parts if q.step.index in (1, 2)])
_Rx3 = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, 1.0, 0.0]])   # python tiltjoin.py R "0,1,0=0,0,1" "0,0,1=0,-1,0" (구멍면 +Y→+Z, 줄 +Z→−Y)
_pv3 = G3.center()
_lo3 = min(float((_Rx3 @ (q.p - _pv3) + _pv3)[1]) - float(np.abs((_Rx3 @ q.R)[1]) @ (np.array(q.conn["size"], float) / 2)) for q in G3.parts if q.conn and q.conn.get("size"))   # 세운 뒤 가장 낮은 점(작은 판 끝) — 바닥 위로 올리는 양을 계산한다(G24, 손 숫자 없음)
s3.move_made(G3, _Rx3, pivot=_pv3, shift=(0.0, -_lo3, 0.0), dir=[0, 1, 0], hover=0.01, group="1~2번 조립 세우기", noGuide=True)   # 책에서 이 이동의 화살표는 없다(59프레임 링 2개만)
F59_3 = s3.recv("59프레임", orient("59프레임", {"홀면 +y": "위"}), {"홀면 +y 열1·줄1": (B3S[0], "p2"), "홀면 +y 열8·줄1": (B3S[1], "p2")}, hostPose=True)
A.steps[2].cam = (0.56, 0.86, False, None, None, None); A.steps[2].camSrc = "fit"   # 03_P axes_fit: 오차 1.18px(45점), roll -7.7°

# ── 4 ── 교재 63쪽 4(창고 2, 새 창고의 첫 번호): 1번과 같은 조립(작은 37프레임 위에 리벳 2로 315프레임 + 8볼트·너트)을 한 번 더 만든다. 책 04 는 1번과 좌우 반대 — 작은 판이 315 의 오른쪽(칸 증가 쪽) 끝 아래에 있다.
#   책 04: 격자 04_P(315, holefit 0.46px)·04_U(37, 0.65px). 링 — 315 위 초록 칸13·줄2 / 칸14·줄3, 노랑 칸14·줄2(8볼트). 37 위 초록 칸2·줄3 / 칸3·줄2(리벳 밑동), 노랑 칸2·줄2. 37 은 1번과 같은 자세(칸 +Z, 줄 증가 −X) — 315 칸이 늘어나는 쪽(+X)으로 작은 판이 붙어 있다.
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = ("[교재 4] 1번과 같은 조립을 한 번 더 만들어요(이번엔 작은 판이 긴 판 오른쪽 끝 아래에 있어요). 작은 판의 리벳 2개가 긴 판 구멍에 꽂히고, 가운데 구멍에는 위에서 8볼트를 넣고 아래에서 너트로 조여요.")
PL4 = s4.place("37프레임", R_U1, (0.0, partlib.get("37프레임")["size"][1] / 2, 0.0))   # 새 창고의 첫 부품(A4): 판 두께의 절반 = 바닥에 놓음
RV4, PU4 = mv.rivet_join(s4, PL4, [(2, 3), (3, 2)], "315프레임", orient("315프레임", {"홀면 +y": "위"}), [(13, 2), (14, 3)])
BO4 = s4.attach("8볼트", np.eye(3), {"p1": (PU4, "홀면 +y 열14·줄2")})
BO4.extra["pegDepth"] = BO4.conn["pegs"][0]["len"]
BO4.extra["joinOrder"] = 3
NT4 = s4.attach("너트", np.eye(3), {"p1": (PL4, "홀면 -y 열2·줄2")})
NT4.extra["joinOrder"] = 3
A.steps[3].cam = (-0.56, 0.86, False, None, None, None); A.steps[3].camSrc = "fit"   # 04_P axes_fit: 오차 0.99px(45점), roll -3.1°

# ── 5 ── 교재 63쪽 5(창고 2): 4번 조립(315프레임 위 오른쪽 끝 아래에 작은 판) 위에 3단블록 4개를 세운다. 2번의 좌우 거울상.
#   책 05: 315 칸1·6·8·15 의 줄1·줄3 초록 링 8개(holesearch 05_P 0.64px, cellmap 링 8개 모두 확인). 블록 돌기(3개 중 바깥 2개)가 아래로 든다.
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 3단블록 4개를 긴 판 위에 세워요. 블록 돌기 2개가 긴 판의 바깥 두 줄 구멍에 들어가요. 하나는 왼쪽 끝, 둘은 가운데 가까이, 하나는 작은 판과 겹친 오른쪽 끝이에요."
R_B5 = orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "-X"})   # 2번과 거울: 구멍면이 -X 를 봄(Y 둘레 180° → 돌기 p1 이 줄1 쪽)
B5S = [mv.pegs_into(s5, "3단블록", R_B5, PU4, [(_c, 1), (_c, 3)], peg_face="+z", hole_face="+y", pegs=["돌기면 +z 1", "돌기면 +z 3"]) for _c in (1, 6, 8, 15)]
A.steps[4].cam = (-0.59, 0.80, False, None, None, None); A.steps[4].camSrc = "fit"   # 05_P axes_fit: 오차 0.95px(45점), roll -0.7°

# ── 6 ── 교재 63쪽 6(창고 1): 창고 2의 4~5번 조립을 세워 3번 조립의 맞은편 벽으로 59프레임에 끼운다(두 벽의 블록이 서로 마주 봄, 작은 판은 둘 다 −X 끝 아래).
#   책 06(카메라 −Z 쪽, 화면 왼쪽 = +X): 59프레임 뒤쪽 줄(줄5)의 왼쪽에서 2번째 = 8칸, 맨 오른쪽 = 1칸에 초록 링 2개. 링 위 블록 = 315 8칸·15칸 블록의 아래 끝 돌기 p1.
s6 = SKEL[5]; s6.kw.pop("noPart", None); s6.kw["madeNoPart"] = True
s6.note = "[교재 6] 긴 판 조립을 하나 더 가져와 옆으로 세워요. 블록이 먼저 세운 벽을 마주 보게 하고, 블록 두 개의 아래쪽 끝 돌기를 흰 판 구멍 두 곳에 끼워요."
G6 = A.group("4~5번 조립", [q for q in A.parts if q.step.index in (4, 5)])
_R6 = np.array([[-1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, -1.0, 0.0]])   # python tiltjoin.py R "0,1,0=0,0,-1" "0,0,1=0,-1,0" (구멍면 +Y→−Z, 작은 판이 뻗은 +Z→−Y)
_pv6 = G6.center()
def _move6(q):   # 돌린 뒤의 복사본 — 끼우는 이동량을 결합(돌기 ↔ 구멍)에서 계산하기 위한 것
    c = copy.copy(q); c.p = _R6 @ (q.p - _pv6) + _pv6; c.R = _R6 @ q.R; return c
_sh6 = merge_shift(_move6(B5S[2]), "p1", F59_3, asmlib._item(F59_3, "홀면 +y 열8·줄5", "홀")[0])
assert np.allclose(_sh6, merge_shift(_move6(B5S[3]), "p1", F59_3, asmlib._item(F59_3, "홀면 +y 열1·줄5", "홀")[0]), atol=0.1), "6번: 두 블록 돌기가 두 링 구멍에 같이 들지 않는다"
s6.move_made(G6, _R6, pivot=_pv6, shift=_sh6, dir=[0, 1, 0], group="4~5번 조립", marks="auto")
A.steps[5].cam = (2.76, 0.75, False, None, None, None); A.steps[5].camSrc = "fit"   # 06_P(뒤 벽 315) axes_fit: 오차 0.98px(45점), roll -0.4°

# ── 7 ── 교재 63쪽 7(창고 1): 6번까지의 두 벽+59프레임 아래에 검은 713프레임(7×13, 긴 쪽 Z = 벽에 직각)을 받친다. 블록 아래 끝 돌기 4개 → 판 구멍 4개.
#   책 07: 격자 07_P(13칸×7줄, holefit 어두운판 0.33px). 링 = 칸5·줄1/줄6(+Z 벽), 칸9·줄1/줄6(−Z 벽). 줄1→줄6 = 50mm = 왼쪽 끝 블록(x=130)과 왼쪽에서 2번째 블록(x=80). 칸5↔칸9 = 40mm = 두 벽 돌기 간격.
#   칸은 −Z, 줄은 +X 로 는다(axes_fit). 판은 벽 앞뒤로 4칸씩 남고 +X 쪽으로 벽 끝보다 한 칸 더 나간다(59프레임 x=-10~70 옆 x=80~140).
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 두 벽 아래 왼쪽 끝에 검은 긴 판을 가로로 받쳐요. 블록 네 개의 아래쪽 끝 돌기가 판 구멍 네 곳에 끼워져요."
R_F713 = euler_to_R([0, 90, 0]) @ orient("713프레임", {"홀면 +y": "위"})   # 칸 → −Z, 줄 → +X
F713_7 = s7.recv("713프레임", R_F713, {"홀면 +y 열5·줄6": (B5S[0], "p1"), "홀면 +y 열5·줄1": (B5S[1], "p1"),
                                     "홀면 +y 열9·줄6": (B3S[3], "p2"), "홀면 +y 열9·줄1": (B3S[2], "p2")}, hostPose=True)
A.steps[6].cam = (2.67, 0.75, False, None, None, None); A.steps[6].camSrc = "fit"   # 07_P axes_fit: 오차 0.43px(91점), roll 0.8°

# ── 8 ── 교재 63쪽 8(창고 1): 1번 벽(−Z) 바깥면의 늘어진 작은 판에 3단블록 2개를 가로로 눕혀 꽂고(37 열1 = 315 높이, 열7 = 판 아래 끝), 그 블록 바깥 돌기에 새 37프레임(3×7, 긴 쪽 세로)의 네 귀퉁이를 끼운다.
#   책 08: 블록은 이미 꽂힌 모습(블록 화살표 없음), 링·화살표는 새 판 네 귀퉁이 4개. 링 가로 간격 2칸 = 블록 바깥 돌기 p7·p8(20mm), 세로 6칸 = 60mm.
#   블록 안쪽 돌기 p3·p4·p5 → 37 줄1·2·3. 늘어진 판의 리벳 두 줄 위가 열1, 아래로 흰 구멍 3줄 다음이 열7(책 08 확대에서 셈).
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 벽 끝에 늘어진 작은 판 바깥에 3단블록 2개를 가로로 끼우고(위·아래 끝), 블록 돌기에 작은 판(3×7)의 네 모서리 구멍을 끼워요."
BK8 = [mv.pegs_into(s8, "3단블록", np.eye(3), PL1, [(_c, 1), (_c, 2), (_c, 3)], peg_face="+z", hole_face="-y", pegs=["p3", "p4", "p5"], hostPose=True, hover=0.01, noGuide=True) for _c in (1, 7)]
PL8 = s8.recv("37프레임", PL1.R.copy(), {"홀면 +y 열1·줄1": (BK8[0], "p7"), "홀면 +y 열1·줄3": (BK8[0], "p8"), "홀면 +y 열7·줄1": (BK8[1], "p7"), "홀면 +y 열7·줄3": (BK8[1], "p8")}, hostPose=True)
PL8.extra["joinOrder"] = 2   # 꽂힌 블록(순서 1) 돌기 끝에서 화살표가 시작한다(G12)
PL8.extra["skipMates"] = ["3단블록.p6"]   # 가운데 돌기도 판 구멍에 들지만 책은 네 귀퉁이 화살표만 그린다
A.steps[7].cam = (-2.50, 1.12, False, None, None, None); A.steps[7].camSrc = "fit"   # 08_P mkfit3d: 오차 1.24px(6점), roll -1.0°

# ── 9 ── 교재 63쪽 9(창고 1): 8번의 거울 — 2번 벽(+Z) 바깥면. 2번 벽은 줄1 이 x=−10 이라 블록 p8(x=−10)·p6·p7(x=+10) → 줄1·2·3.
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 반대쪽 벽 바깥에도 똑같이, 3단블록 2개를 가로로 끼우고 블록 돌기에 작은 판(3×7)의 네 모서리 구멍을 끼워요."
BK9 = [mv.pegs_into(s9, "3단블록", np.eye(3), PL4, [(_c, 1), (_c, 2), (_c, 3)], peg_face="-z", hole_face="-y", pegs=["p8", "p6", "p7"], hostPose=True, hover=0.01, noGuide=True) for _c in (1, 7)]
PL9 = s9.recv("37프레임", PL4.R.copy(), {"홀면 +y 열1·줄1": (BK9[0], "p5"), "홀면 +y 열1·줄3": (BK9[0], "p3"), "홀면 +y 열7·줄1": (BK9[1], "p5"), "홀면 +y 열7·줄3": (BK9[1], "p3")}, hostPose=True)
PL9.extra["joinOrder"] = 2   # 꽂힌 블록(순서 1) 돌기 끝에서 화살표가 시작한다(G12)
PL9.extra["skipMates"] = ["3단블록.p4"]
A.steps[8].cam = (-0.67, 1.08, False, None, None, None); A.steps[8].camSrc = "fit"   # 09_U axes_fit: 오차 1.79px(21점), roll 0.3°

# ── 10 ── 교재 64쪽 10(창고 1): 빨간 17프레임(1×7) 2개를 세워 −X 끝(작은 판이 늘어진 쪽)의 끝면 돌기에 끼운다. 8번(−Z)·9번(+Z) 벽마다 하나씩.
#   책 10: 링 4개·화살표 4개. 프레임 칸1 = 위 블록(작은 판 열1)의 끝 돌기 p2, 칸7 = 아래 블록(열7)의 끝 돌기 p2 (60mm = 책 링 간격 7칸 중 6칸).
#   프레임 구멍 축 = X(돌기 축), 긴 쪽이 아래(−Y)로.
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 작은 판이 늘어진 쪽 끝에 빨간 긴 막대 2개를 세워 끼워요. 막대의 맨 위·맨 아래 구멍에 블록 끝 돌기가 하나씩 들어가요."
R_F17 = np.array([[0.0, -1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, -1.0]])   # python tiltjoin.py R "1,0,0=0,-1,0" "0,1,0=-1,0,0" (긴 쪽 → 아래, 홀면 +y → −X)
F17_10 = [s10.recv("17프레임", R_F17, {"홀면 -y 1": (_bk[0], "p2"), "홀면 -y 7": (_bk[1], "p2")}, hostPose=True) for _bk in (BK8, BK9)]
A.steps[9].cam = (-0.97, 1.11, False, None, None, None); A.steps[9].camSrc = "fit"   # 10_U(9번 벽 바깥 37프레임) axes_fit: 오차 1.35px(21점), roll -1.7°

# ── 11 ── 교재 64쪽 11(창고 2, 새 조립): 검은 515프레임(5×15)을 눕히고, 서보모터를 왼쪽(−X) 끝 뒤쪽 줄에 걸쳐 올려 판 아래에서 서보고정볼트 2개로 고정.
#   책 11: 격자 11_P(holefit 어두운판 0.29px). 노랑 링 = 판 줄1(먼 쪽)·칸1, 칸6 → 서보 아래 나사 구멍 s8·s10(간격 50mm = 5칸).
#   서보 방향: 금색 출력축 p1(로컬 +y) → +Z(보는 쪽), 케이블 쪽(로컬 +z) → +X(책의 검은 선이 오른쪽), 로컬 +x(위 나사 면) → +Y. 3P 선 모델은 만들지 않는다.
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 검은 긴 판(5×15)을 눕히고 왼쪽 끝 뒤쪽에 서보모터를 올려요. 판 아래에서 서보고정볼트 2개를 구멍에 넣어 서보모터에 조여요."
s11.kw["hideMade"] = {str(_j): "앞 창고 부품(책 11번 그림에 없음)" for _j in range(1, 11)}   # auto_hover 가 앞 작업대 부품을 장애물로 읽지 않게(아래 04 창고 정리와 같은 값)
PL11 = s11.place("515프레임", orient("515프레임", {"홀면 +y": "위"}), (0.0, partlib.get("515프레임")["size"][1] / 2, 0.0))   # 새 창고의 첫 부품(A4): 바닥에 놓음
R_SV11 = np.array([[0.0, 0.0, 1.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])   # 로컬 x→+Y, y→+Z, z→+X
SV11 = s11.place_rest("서보모터", R_SV11, "s8", PL11, "홀면 +y 열1·줄1", (0, 1, 0), dir=[0, 1, 0])   # 서보는 판에 꽂는 돌기가 없어 면에 닿게 놓는다
BT11 = [s11.attach("서보고정볼트", np.diag([1.0, -1.0, -1.0]), {"p1": (PL11, "홀면 -y 열%d·줄1" % _c)}, dir=[0, -1, 0], joinOrder=2) for _c in (1, 6)]   # 머리가 판 아래, 몸통이 구멍을 지나 서보 나사 구멍으로
A.steps[10].cam = (0.0, 0.79, False, None, None, None); A.steps[10].camSrc = "fit"   # 11_P axes_fit: 오차 0.81px(75점), roll 1.0°

# ── 12 ── 교재 64쪽 12(창고 2): 11번 515 판 위에 3단블록 2개를 판 폭(Z) 방향으로 세운다. 바깥 돌기 2개(p3·p5) → 칸10·줄2/줄4, 칸15·줄2/줄4.
#   책 12: 격자 12_P(holefit 어두운판 0.30px), cellmap 링 4개 = 10칸 2·4줄, 15칸 2·4줄. 블록 옆 구멍면은 보이는 쪽(-X) — 블록이 대칭이라 ±X 는 모양이 같다.
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 3단블록 2개를 검은 긴 판 위에 세워요. 블록 돌기 2개가 판의 둘째 줄·넷째 줄 구멍에 들어가요. 하나는 가운데 오른쪽, 하나는 오른쪽 끝이에요."
s12.kw["hideMade"] = dict(s11.kw["hideMade"])   # auto_hover 가 앞 작업대 부품을 장애물로 읽지 않게
R_B12 = orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "-X"})
B12 = [mv.pegs_into(s12, "3단블록", R_B12, PL11, [(_c, 2), (_c, 4)], peg_face="+z", hole_face="+y", pegs=["돌기면 +z 1", "돌기면 +z 3"]) for _c in (10, 15)]
for _b in B12: _b.extra["skipMates"] = ["3단블록.p4", "3단블록.p6"]   # 가운데 돌기(아래 p4·위 p6)도 구멍에 들지만 책 12·25 는 블록당 화살표 2개(바깥 돌기)만 그린다
A.steps[11].cam = (-0.50, 0.67, False, None, None, None); A.steps[11].camSrc = "fit"   # 12_P axes_fit: 오차 0.41px(75점), roll 0.3°

# ── 13 ── 교재 64쪽 13(창고 1): 창고 2 의 11~12번 조립(515+서보+블록 2개)을 180° 돌려(서보가 713프레임 쪽 +X, 금색 축이 -Z) 두 벽의 블록 위 돌기 4개에 얹는다.
#   책 13: 초록 링 = 벽 돌기 4개(x=60·-10 두 자리 × 두 벽)와 515 구멍. 링 두 자리 간격 7칸, 515 왼쪽(서보) 끝에서 2칸·9칸(9칸 링은 칸10 블록 바로 옆, 책 13 확대에서 셈), 두 벽 간격 40mm = 줄1·줄5.
s13 = SKEL[12]; s13.kw.pop("noPart", None); s13.kw["madeNoPart"] = True
s13.note = "[교재 13] 서보모터를 올린 긴 판 조립을 가져와 돌려서 몸체 위에 얹어요. 벽 위로 나온 블록 돌기 네 개가 긴 판의 바깥 두 줄 구멍에 끼워져요."
G13 = A.group("11~12번 조립", [q for q in A.parts if q.step.index in (11, 12)])
_R13 = np.diag([-1.0, 1.0, -1.0])   # python tiltjoin.py R "0,1,0=0,1,0" "1,0,0=-1,0,0" (위는 그대로, 긴 쪽을 반대로)
_pv13 = G13.center()
def _move13(q):   # 돌린 뒤의 복사본 — 끼우는 이동량을 결합(돌기 ↔ 구멍)에서 계산하기 위한 것
    c = copy.copy(q); c.p = _R13 @ (q.p - _pv13) + _pv13; c.R = _R13 @ q.R; return c
_PAIRS13 = [(B3S[1], "p1", 2, 5), (B5S[2], "p2", 2, 1), (B3S[0], "p1", 9, 5), (B5S[3], "p2", 9, 1)]   # (벽 블록, 위 돌기, 515 열, 줄)
_sh13 = [-merge_shift(q, pg, _move13(PL11), asmlib._item(PL11, "홀면 -y 열%d·줄%d" % (c, r), "홀")[0]) for q, pg, c, r in _PAIRS13]
assert all(np.allclose(_sh13[0], v, atol=0.1) for v in _sh13), "13번: 벽 돌기 4개가 515 구멍 4개에 같이 들지 않는다 %s" % _sh13
s13.move_made(G13, _R13, pivot=_pv13, shift=_sh13[0], dir=[0, 1, 0], group="11~12번 조립", marks="auto", recv=(PL11,))
A.steps[12].cam = (2.87, 0.70, False, None, None, None); A.steps[12].camSrc = "fit"   # 13_U(바닥 713프레임) axes_fit: 오차 0.35px(91점), roll 0.5°

# ── 14 ── 교재 64쪽 14(창고 2, 새 조립): 검은 39프레임(3×9, 긴 쪽 X)을 눕히고 2단블록 3개를 칸1·5·8 의 가운데·가까운 줄(줄2·3)에 세운다.
#   책 14: 격자 14_P(holesearch 어두운판 0.68px). 링 6개 = 화살표 6개. 블록 둥근 끝 돌기는 보는 쪽(+Z), 옆 구멍은 판 길이 방향, 갈라진 돌기 2개가 위.
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 검은 긴 판(3×9)을 눕히고 2단블록 3개를 세워요. 블록 아래 돌기 2개가 가운데 줄과 앞줄 구멍에 들어가요. 왼쪽 끝, 가운데, 오른쪽에서 둘째 칸에 하나씩이에요."
s14.kw["hideMade"] = {str(_j): "앞 창고 부품(책 14번 그림에 없음)" for _j in range(1, 14)}   # auto_hover 가 앞 작업대 부품을 장애물로 읽지 않게
PL14 = s14.place("39프레임", orient("39프레임", {"홀면 +y": "위"}), (0.0, partlib.get("39프레임")["size"][1] / 2, 0.0))   # 새 창고의 첫 부품(A4): 바닥에 놓음
R_B14 = orient("2단블록", {"돌기면 +z": "아래", "홀면 +y": "-X"})
B14 = [mv.pegs_into(s14, "2단블록", R_B14, PL14, [(_c, 2), (_c, 3)], peg_face="+z", hole_face="+y") for _c in (1, 5, 8)]
A.steps[13].cam = (-0.36, 0.77, False, None, None, None); A.steps[13].camSrc = "fit"   # 14_P axes_fit: 오차 0.68px(27점), roll -0.3°

# ── 15 ── 교재 65쪽 15(창고 2): 14번 조립(39프레임+2단블록 3)을 X축 90° 로 세워(판이 뒤, 갈라진 돌기가 앞) 새 39프레임(눕힘) 위에 꽂는다.
#   책 15: 격자 15_P(새 판, holesearch 0.88px)·15_U(세운 판). 초록 링 3 = 화살표 3, 새 판 칸1·5·8 의 가운데 줄(줄2) ← 블록 아래 끝 돌기(14번에서 +Z 를 보던 p1).
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 14번에서 만든 조립을 세워요. 블록 아래 끝 돌기 3개를 새 검은 긴 판(3×9)의 가운데 줄 구멍에 꽂아요. 왼쪽 끝, 가운데, 오른쪽에서 둘째 칸이에요."
s15.kw["hideMade"] = {str(_j): "앞 창고 부품(책 15번 그림에 없음)" for _j in range(1, 14)}
R_PL15 = orient("39프레임", {"홀면 +y": "위"})
_PL15 = Part("39프레임", R_PL15, (0.0, partlib.get("39프레임")["size"][1] / 2, 0.0), s15)   # 새 판이 놓일 바닥 자리(이동량 계산용, 조립에는 안 넣음)
G15 = A.group("14번 조립", [q for q in A.parts if q.step.index == 14])
_R15 = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, 1.0, 0.0]])   # python tiltjoin.py R "0,1,0=0,0,1" "0,0,1=0,-1,0" (위 → 보는 쪽, 보는 쪽 → 아래)
_pv15 = G15.center()
def _move15(q):
    c = copy.copy(q); c.p = _R15 @ (q.p - _pv15) + _pv15; c.R = _R15 @ q.R; return c
_sh15 = [merge_shift(_move15(_b[0] if isinstance(_b, (list, tuple)) else _b), "p1", _PL15, asmlib._item(_PL15, "홀면 +y 열%d·줄2" % _c, "홀")[0]) for _b, _c in zip(B14, (1, 5, 8))]
assert all(np.allclose(_sh15[0], v, atol=0.1) for v in _sh15), "15번: 블록 끝 돌기 3개가 새 판 구멍 3개에 같이 들지 않는다 %s" % _sh15
s15.move_made(G15, _R15, pivot=_pv15, shift=_sh15[0], dir=[0, 1, 0], group="14번 조립")
for _b in G15.parts:   # 화살표는 새 판 구멍에 드는 블록 끝 돌기 3개만(앞 창고의 숨긴 부품은 받는 쪽이 아니다)
    _mk = join_marks(_b, [_PL15])
    if _mk: s15.kw["moveMade"]["%d:%d" % (_b.step.index, _b.step.parts.index(_b))]["marks"] = _mk
_B15 = [_b[0] if isinstance(_b, (list, tuple)) else _b for _b in B14]
PL15 = s15.recv("39프레임", R_PL15, {"홀면 +y 열%d·줄2" % _c: (_b, "p1") for _b, _c in zip(_B15, (1, 5, 8))}, hover=0.01)   # 새 판 자리는 블록 끝 돌기에서 계산(책: 판은 바닥에 있고 위 조립이 내려온다)
A.steps[14].cam = (-0.04, 0.81, False, None, None, None); A.steps[14].camSrc = "fit"   # 15_P axes_fit: 오차 1.39px(27점), roll 1.6°

# ── 16 ── 교재 65쪽 16(창고 2): 밝은 회색 19프레임(1×9)을 눕혀(긴 쪽 X) 2단블록 3개의 위 끝 돌기(p2)에 칸1·5·8 을 끼운다. 새 리벳은 칸9 구멍.
#   책 16: 초록 링 4 = 블록 돌기 3 + 리벳 1, 화살표 3(리벳은 책이 꽂은 채로 그림 → 막대와 함께 들이는 리벳, carriedByHost, G1). 격자 16_U(세운 판)·16_L(막대).
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 흰 긴 막대를 눕혀 블록 세 개의 위쪽 돌기에 끼워요. 막대의 첫째·다섯째·여덟째 구멍에 돌기가 들어가요. 리벳은 막대 오른쪽 끝(아홉째) 구멍에 꽂혀 있어요."
s16.kw["hideMade"] = dict(s15.kw["hideMade"])   # auto_hover 가 앞 작업대 부품을 장애물로 읽지 않게
BR16 = s16.recv("19프레임", orient("19프레임", {"홀면 +y": "위"}), {"홀면 -y %d" % _c: (_b, "p2") for _b, _c in zip(_B15, (1, 5, 8))}, hostPose=True)
RV16 = s16.attach("리벳", np.eye(3), {"돌기면 -y 1": (BR16, "홀면 +y 9")}, rivet=True)
A.steps[15].cam = (0.02, 0.73, False, None, None, None); A.steps[15].camSrc = "fit"   # 16_U axes_fit: 오차 0.87px(27점), roll -0.5°

# ── 17 ── 교재 65쪽 17(창고 2): 새 39프레임(3×9)을 뒤 벽 판과 나란히 세워(긴 쪽 X) 블록 앞(+Z)에서 뒤로 밀어, 블록 앞쪽 갈라진 돌기 2개씩(p5·p6, 6개)에 아래 두 줄 칸1·5·8 을 끼운다(맨 윗줄은 비움).
#   책 17: 초록 링 판 6·블록 돌기 6, 화살표 6(앞에서 뒤로). 격자 17_P(새 판)·17_L(눕힌 15번 판). 19프레임·리벳은 16번 그대로.
s17 = SKEL[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 검은 긴 판(3×9)을 세워서 블록 앞쪽 돌기에 끼워요. 돌기 여섯 개가 판의 아래 두 줄, 왼쪽 끝과 가운데와 오른쪽에서 둘째 구멍에 들어가요."
s17.kw["hideMade"] = dict(s16.kw["hideMade"])   # auto_hover 가 앞 작업대 부품을 장애물로 읽지 않게
PL17 = s17.recv("39프레임", PL14.R, {"h%d" % (3 * (_c - 1) + _r): (_b, _p) for _b, _c in zip(_B15, (1, 5, 8)) for _r, _p in ((2, "p6"), (3, "p5"))}, hostPose=True)   # h(3(칸-1)+줄): 줄2 = 높은 돌기 p6, 줄3 = 낮은 돌기 p5
A.steps[16].cam = (0.00, 0.80, False, None, None, None); A.steps[16].camSrc = "fit"   # 17_L axes_fit: 오차 0.52px(27점), roll 0.4°

# ── 18 ── 교재 65쪽 18(창고 3, 새 조립): 135도 프레임 2장(눕힘, 긴 팔이 Z, 끝 구멍 h9 가 +Z, 꺾인 팔은 -Z 끝에서 +X) 사이에 2단블록 2개. 한 벌만(둘째 벌은 19번에서 복사).
#   책 18: 아래 프레임에는 블록이 이미 꽂혀 있고(화살표 없음), 위 프레임이 떠서 화살표 4개. 블록 아래 돌기 p3·p4 → 아래 프레임, 위 돌기 p5·p6 → 위 프레임. 구멍 h9·h8(긴 팔 끝 두 칸), h4·h3(모서리+다음).
s18 = SKEL[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] 회색 꺾인 막대 두 장 사이에 2단 블록 두 개를 끼워요. 블록은 곧은 쪽 끝 두 구멍과 꺾이는 자리 두 구멍에 들어가요."
s18.kw["hideMade"] = {str(_j): "앞 창고 부품(책 18번 그림에 없음)" for _j in range(1, 18)}   # auto_hover 가 앞 작업대 부품을 장애물로 읽지 않게
R_F18 = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float)   # 긴 팔(로컬 +x) → +Z, 짧은 팔(로컬 -z 쪽) → +X
FL18 = s18.place("135도 프레임", R_F18, (0, 2.5, 0))   # 새 창고의 첫 부품
_u18 = R_F18 @ (np.array([-1.0, 0, -1]) / np.sqrt(2))   # 짧은 팔 방향(모서리 h4 → h3)
def _rb18(x):   # 블록 로컬 x = 팔 방향, 로컬 z(돌기) = 아래
    z = np.array([0.0, -1, 0]); return np.column_stack([x, np.cross(z, x), z])
B18a = s18.attach("2단블록", _rb18(np.array([0.0, 0, 1])), {"p3": (FL18, "h8"), "p4": (FL18, "h9")}, hover=0.01, noGuide=True, joinOrder=1)
B18b = s18.attach("2단블록", _rb18(_u18), {"p3": (FL18, "h4"), "p4": (FL18, "h3")}, hover=0.01, noGuide=True, joinOrder=1)
FU18 = s18.recv("135도 프레임", R_F18, {"h9": (B18a, "p5"), "h8": (B18a, "p6"), "h3": (B18b, "p5"), "h4": (B18b, "p6")}, joinOrder=2)
A.steps[17].cam = (1.62, 0.90, False, None, None, None); A.steps[17].camSrc = "fit"   # 18_P mkfit3d: 오차 2.02px(14점), roll 1.4°

# ── 19 ── 교재 65쪽 19(창고 4, 새 조립): 빨간 17프레임(눕힘, 긴 쪽 X) 위에 2단블록(구멍 h1·h2, -X 쪽)과 3단블록(h5·h6·h7, +X 쪽). h3·h4 는 빈다. 한 벌만(둘째 벌 18+19 는 20번에서 복사).
#   책 19: 블록 2개가 프레임 위에 떠서 화살표 5개(아래 돌기 → 구멍). 블록은 갈라진 돌기가 위·아래, 옆 구멍이 앞(+Z).
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 빨간 막대에 2단 블록과 3단 블록을 위에서 꽂아요. 2단 블록은 왼쪽 끝 두 구멍, 3단 블록은 오른쪽 끝 세 구멍이에요. 가운데 두 구멍은 비워요."
s19.kw["hideMade"] = {str(_j): "앞 창고 부품(책 19번 그림에 없음)" for _j in range(1, 19)}   # auto_hover 가 앞 작업대 부품을 장애물로 읽지 않게
FR19 = s19.place("17프레임", np.eye(3), (0, 2.5, 0))   # 새 창고의 첫 부품
R_B19 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)   # 블록 로컬 x → +X, 로컬 z(돌기) → +Y
B19a = s19.attach("2단블록", R_B19, {"p6": (FR19, "h1"), "p5": (FR19, "h2")})
B19b = s19.attach("3단블록", R_B19, {"p8": (FR19, "h5"), "p6": (FR19, "h6"), "p7": (FR19, "h7")})
A.steps[18].cam = (0.00, 0.64, False, None, None, None); A.steps[18].camSrc = "fit"   # 19_P mkfit3d: 오차 1.44px(14점), roll 0.2°

# ── 20 ── 교재 65쪽 20(창고 3): 19번 묶음(창고 4)을 세워(갈라진 돌기 +Z, 3단블록 -X 쪽, 17프레임이 블록 뒤) 3단블록의 -X 끝 돌기를 18번 +Z 끝 2단블록의 +X 면 옆 구멍(h2, +Z 쪽)에 끼운다. 링 1·화살표 1.
#   책 20: 회색은 그대로, 빨간 묶음이 +X 쪽에서 -X 로 들어온다. 회색 끝 돌기 1 + 3단블록 돌기 3 이 X 10mm 간격으로 나란히 선다. "18~19번까지 2개 만들기" → 합친 묶음을 창고 5 로 복사(22번에서 씀).
s20 = SKEL[19]; s20.kw.pop("noPart", None); s20.kw["madeNoPart"] = True
s20.note = "[교재 20] 빨간 막대 묶음을 세워서 회색 팔 끝에 옆으로 끼워요. 3단 블록의 끝 돌기가 2단 블록 옆 구멍에 들어가요. 18~19번은 2개 만들어요."
G19 = A.group("19번 묶음", [q for q in A.parts if q.step.index == 19])
_R20 = np.array([[-1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, 1.0, 0.0]])   # python tiltjoin.py R "1,0,0=-1,0,0" "0,1,0=0,0,1" (긴 쪽을 반대로, 위 돌기 → +Z)
_pv20 = G19.center()
def _move20(q):
    c = copy.copy(q); c.p = _R20 @ (q.p - _pv20) + _pv20; c.R = _R20 @ q.R; return c
_sh20 = merge_shift(_move20(B19b), "p1", B18a, "h2")
s20.move_made(G19, _R20, pivot=_pv20, shift=_sh20, dir=[1, 0, 0], group="19번 묶음")
s20.kw["moveMade"]["19:%d" % s19.parts.index(B19b)]["marks"] = join_marks(B19b, [B18a])   # 화살표는 책처럼 이 결합 1개만(숨긴 앞 창고 부품은 받는 쪽이 아니다)
_G20 = Group("18~19번 묶음", s18.parts + s19.parts)
_bases20 = [q._base for q in _G20.parts]
for _q in _G20.parts: _q._base = None   # 도구한계: copy_to_slot 은 move_made 전 자세(_base)를 복사한다 — 책은 합친 모양 2벌이라 복사하는 동안만 지운다(규칙대기)
s20.copy_to_slot(_G20, 5, "둘째 팔(18~19번)", until=22)
for _q, _bs in zip(_G20.parts, _bases20): _q._base = _bs
A.steps[19].cam = (1.03, 1.02, False, None, None, None); A.steps[19].camSrc = "fit"   # 20_P mkfit3d: 오차 1.79px(13점), roll -2.8°

# ── 21 ── 교재 66쪽 21(창고 2): 20번에서 합친 팔 묶음(18+19)을 17번 모델의 뒤 벽(39프레임, -Z) 바깥에서 +Z 로 꽂는다(자세 그대로, 평행이동만).
#   책 21: 뒤 벽 맨 윗줄(줄1) 칸1 ← 회색 끝 돌기, 칸2·3·4 ← 3단블록 돌기, 칸7·8 ← 2단블록 돌기. 링·화살표는 5개(칸3 은 책에 없음).
s21 = SKEL[20]; s21.kw.pop("noPart", None); s21.kw["madeNoPart"] = True
s21.note = "[교재 21] 팔 묶음을 가져와 뒤쪽 검은 판의 맨 윗줄에 뒤에서 꽂아요. 왼쪽 네 칸과 일곱째·여덟째 칸에 돌기가 들어가요."
_sh21 = [merge_shift(_q, _p, PL14, "h%d" % (3 * (_c - 1) + 1)) for _q, _p, _c in ((B18a, "p1", 1), (B19b, "p3", 2), (B19b, "p4", 3), (B19b, "p5", 4), (B19a, "p4", 7), (B19a, "p3", 8))]
assert all(np.allclose(_sh21[0], v, atol=0.1) for v in _sh21), "21번: 팔 돌기 6개가 뒤 벽 윗줄 구멍에 같이 들지 않는다 %s" % _sh21
s21.move_made(_G20, np.eye(3), shift=_sh21[0], dir=[0, 0, -1], group="18~19번 묶음")
_no21 = PL14.hole("h7"); _no21 = _no21["pos"] - np.array([0.0, 0.0, 1.0]) * _no21["len"] / 2   # 칸3 입구(책에 링 없음)
for _q in (B18a, B19a, B19b):
    s21.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["marks"] = [m for m in join_marks(_q, [PL14]) if np.linalg.norm(np.array(m) - _no21) > 1]
B19b.extra["skipMates"] = ["3단블록.p4"]   # 화면 화살표는 맞물림(mates) 방식이라 marks 만으론 안 빠진다 — 칸3 돌기 p4 는 19·20번에선 안 맞물린다(19번 증거는 재서명, H3)
A.steps[20].cam = (0.89, 0.94, False, None, None, None); A.steps[20].camSrc = "fit"   # 21_P mkfit3d: 오차 1.57px(11점), roll -7.8°

# ── 22 ── 교재 66쪽 22(창고 2): 창고 5 의 둘째 팔(20번 복사본)을 X축 180° 돌려 17번 모델의 앞 벽(39프레임, +Z) 바깥에서 -Z 로 꽂는다(21번의 앞뒤 대칭).
#   책 22: 앞 벽 윗줄(줄1) 칸1 ← 2단블록, 칸2·3·4 ← 3단블록, 칸7·8 ← 2단블록. 링·화살표 6(21번과 달리 칸3 도 있다).
s22 = SKEL[21]; s22.kw.pop("noPart", None); s22.kw["madeNoPart"] = True
s22.note = "[교재 22] 두 번째 팔 묶음을 앞쪽 검은 판의 맨 윗줄에 앞에서 꽂아요. 왼쪽 네 칸과 일곱째·여덟째 칸에 돌기가 들어가요."
_C22 = {q.extra["copyOf"]: q for q in s20.parts if "copyOf" in q.extra}
cB18a, cB19a, cB19b = (_C22["%d:%d" % (q.step.index, q.step.parts.index(q))] for q in (B18a, B19a, B19b))
G22 = Group("둘째 팔(18~19번)", list(_C22.values()))
_R22 = np.diag([1.0, -1.0, -1.0])   # 긴 벽 축(X) 180°: 돌기 +Z → -Z, 긴 팔 -Z → +Z, 꺾인 쪽 X 는 그대로
_pv22 = G22.center()
def _move22(q):
    c = copy.copy(q); c.p = _R22 @ (q.p - _pv22) + _pv22; c.R = _R22 @ q.R; return c
_sh22 = [merge_shift(_move22(_q), _p, PL17, "h%d" % (3 * (_c - 1) + 1)) for _q, _p, _c in ((cB18a, "p1", 1), (cB19b, "p3", 2), (cB19b, "p4", 3), (cB19b, "p5", 4), (cB19a, "p4", 7), (cB19a, "p3", 8))]
assert all(np.allclose(_sh22[0], v, atol=0.1) for v in _sh22), "22번: 팔 돌기 6개가 앞 벽 윗줄 구멍에 같이 들지 않는다 %s" % _sh22
s22.move_made(G22, _R22, pivot=_pv22, shift=_sh22[0], dir=[0, 0, 1], group="둘째 팔")
for _q in (cB18a, cB19a, cB19b):
    _q.extra.pop("noGuide")   # 도구한계: copy_to_slot 의 noGuide 가 이 이동의 화살표까지 지운다(규칙대기). 복사본은 20·21번에서 숨겨져 있어 다른 번호에는 안 보인다
    s22.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["marks"] = join_marks(_q, [PL17])
A.steps[21].cam = (0.62, 0.82, False, None, None, None); A.steps[21].camSrc = "fit"   # 22_P mkfit3d: 오차 1.22px(11점), roll -2.0°

# ── 23 ── 교재 66쪽 23(창고 2): 두 팔의 꺾인 끝 구멍(h1)에 T축을 아래에서 위로(머리 아래) 아래 프레임 → 위 프레임으로 지나게 끼우고, 위 끝에 부시(넓은 대가리 위).
#   책 23: 팔마다 초록 링 3(아래 프레임 구멍·위 프레임 구멍·부시), 화살표 2(T축·부시).
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 두 팔의 꺾인 끝 구멍에 T축을 아래에서 위로 끼워요. 튀어나온 T축 끝에는 빨간 부시를 위에서 끼워요."
cFL18, cFU18 = _C22["18:%d" % s18.parts.index(FL18)], _C22["18:%d" % s18.parts.index(FU18)]
for _lo, _up in ((FL18, FU18), (cFU18, cFL18)):   # (아래 프레임, 위 프레임) — 복사본은 X축 180° 돌아 위아래가 바뀌었다
    _t = s23.attach("T축", np.eye(3), {"p1": (_lo, "h1")}, dir=[0, -1, 0], hostPose=True, joinOrder=1, headDown=True)   # 책: 둥근 접시 머리가 아래
    mv.on_shaft(s23, "부시", _t, "+y", against=_up, hostPose=True, joinOrder=2)
    _h = _up.hole("h1"); _t.extra["holeMarks"] = [rnd(_h["pos"] + np.array([0.0, _h["len"] / 2, 0.0]))]   # 위 프레임 끝 구멍 윗면(책 링) — marks 에 넣으면 화살표가 하나 더 생겨 링만 칠하는 holeMarks 로
A.steps[22].cam = (1.58, 0.57, False, None, None, None); A.steps[22].camSrc = "fit"   # 23_P mkfit3d: 오차 2.29px(14점), roll 0.2°

# ── 24 ── 교재 66쪽 24(창고 2): 노란 고무밴드 1개를 한 번 꼬아(X 모양) 두 팔의 빨간 부시(대가리 아래 몸통)에 건다. 새 부품·화살표·링 없음.
#   고무밴드는 3D 모델이 없다 → kw["bands"] 노란 관. 점은 부시 부품 좌표·몸통 지름에서 계산(손 좌표 아님).
def _band24(r=0.8):
    ts, bs = ([q for q in s23.parts if q.n == n] for n in ("T축", "부시"))   # 지금 부품 자리(25번에서 옮기면 옮긴 자리)
    c = [np.array(t.p, float) * (1.0, 0.0, 1.0) for t in ts]   # 평면 자리(높이는 y 하나)
    y = bs[0].p[1]   # 부시 가운데 = 넓은 대가리(위 1.5) 아래 좁은 몸통
    R = partlib.load_details()["부시"]["대가리_몸통"]["몸통 지름_mm"] / 2 + r   # 부시 몸통 바깥 반지름 + 줄 반지름
    u = (c[1] - c[0]) * np.array([1.0, 0.0, 1.0]); d = np.linalg.norm(u); u /= d; v = np.cross([0.0, 1.0, 0.0], u)
    a = 2 * R / d; b = np.sqrt(1 - a * a); th = np.arccos(a)   # 두 원의 안쪽 공통접선(X 로 엇갈림)
    at = lambda i, t: c[i] + R * (np.cos(t) * u + np.sin(t) * v)
    def line(p, q, dy):   # 곧은 가닥(고른 간격 — CatmullRom 이 불거지지 않게). 가운데 엇갈림은 위아래로 r 만큼 벌린다
        n = int(np.linalg.norm(q - p) // 6)
        return [p + (q - p) * k / n + np.array([0.0, dy * np.sin(np.pi * k / n), 0.0]) for k in range(1, n)]
    wrap = lambda i, t0, t1: [at(i, t) for t in np.linspace(t0, t1, 9)]
    w1 = wrap(1, th - np.pi, np.pi - th)      # 둘째 T축: 바깥(+u)을 돌아
    w0 = wrap(0, 2 * np.pi - th, th)          # 첫째 T축: 바깥(-u)을 돌아
    pts = line(w0[-1], w1[0], r) + w1 + line(w1[-1], w0[0], -r) + w0
    return {"pts": [[round(float(q[0]), 2), round(float(y + q[1]), 2), round(float(q[2]), 2)] for q in pts], "closed": True, "r": r, "tight": True, "color": 0xfacc15}
s24 = SKEL[23]; s24.kw["madeNoPart"] = True   # 새 부품이 없어 noPart 는 그대로(검사 "부품이 하나도 없음" 통과)
s24.note = "[교재 24] 노란 고무밴드를 한 번 꼬아 X 모양으로 만든 뒤, 두 팔 끝의 빨간 부시에 걸어요. 고무밴드는 3D 부품 모델이 없어서 노란 줄로 그렸어요."
s24.kw["bands"] = [_band24()]
A.steps[23].cam = (1.58, 0.57, False, None, None, None); A.steps[23].camSrc = "fit"   # 책 24 = 23번과 같은 시점(23_P mkfit3d)

# ── 25 ── 교재 66쪽 25(창고 1): 13 + 24. 창고 2 의 석궁 팔 조립(14~24번, 밴드 포함)을 13번 본체의 12번 3단블록 2개 위 돌기 4개에 위에서 얹는다.
#   책 25: 링·화살표 4. 리벳 끝이 서보모터 쪽(+X), 팔이 515 판 바깥 끝(-X) → 지금 자세 그대로 평행이동. 39프레임 칸9(리벳 끝)쪽 첫 열에 링 → 칸4·9 의 줄1·3.
s25 = SKEL[24]; s25.kw.pop("noPart", None); s25.kw["madeNoPart"] = True
s25.note = "[교재 25] 고무밴드를 건 석궁 팔 조립을 가져와 몸체의 긴 판 위에 얹어요. 3단 블록 두 개의 위쪽 돌기 네 개가 석궁 아래 검은 판 구멍에 들어가요."
_B12 = [_b[0] if isinstance(_b, (list, tuple)) else _b for _b in B12]   # [칸10 블록, 칸15(바깥 끝) 블록]
_sh25 = [-merge_shift(_B12[_k], _p, PL15, asmlib._item(PL15, "홀면 -y 열%d·줄%d" % (_c, _r), "홀")[0]) for _k, _c in ((1, 4), (0, 9)) for _p, _r in (("p7", 1), ("p8", 3))]
assert all(np.allclose(_sh25[0], v, atol=0.1) for v in _sh25), "25번: 블록 위 돌기 4개가 39프레임 구멍 4개에 같이 들지 않는다 %s" % _sh25
G25 = A.group("14~23번 석궁", [q for q in A.parts if 14 <= q.step.index <= 23])
s25.move_made(G25, np.eye(3), shift=_sh25[0], dir=[0, 1, 0], group="석궁", recv=(PL15,))
s25.kw["moveMade"]["15:%d" % PL15.step.parts.index(PL15)]["marks"] = [m for m in join_marks(PL15, _B12) if abs(m[2] - _B12[0].p[2]) > 1]   # 가운데 돌기(p6)는 책에 링 없음
A.steps[24].cam = (2.58, 0.83, False, None, None, None); A.steps[24].camSrc = "fit"   # 25_P mkfit3d: 바닥 713프레임 구멍 10점, 오차 0.38px, roll -2.2°(그림 가운데를 원점으로)

mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
RV16.extra["openEnd"] = True   # 책 16~25: 막대 끝 리벳의 위쪽 끝은 아무것도 안 끼운다
RV16.extra.update(hover=BR16.extra["hover"], carriedByHost=True, noGuide=True); RV16.extra["joinOrder"] = BR16.extra["joinOrder"] = 1   # 16번: 책이 리벳을 막대에 꽂은 채 함께 들인다(G1) — 리벳 hover = 막대 hover
for _b in BT11: _b.extra["hover"] = round(_b.extra["hover"] + partlib.get("515프레임")["size"][2], 1)   # 11번 볼트는 판 아래에서 책 시점(45°)으로 보여야 한다 — auto_hover 는 판에 가리는 것을 안 보므로 판 폭만큼 더 띄운다(규칙대기)
PL17.extra["hover"] = round(PL17.extra["hover"] + partlib.get("2단블록")["size"][1], 1)   # 17번 새 판은 책 시점(45°)에서 블록 돌기 6개·화살표가 판 위로 보이고 뒤 조립과 흰 틈이 나야 한다 — auto_hover 는 가림을 안 보므로 블록 두께만큼 더 띄운다(11번 볼트와 같은 방식)
F17_10[0].extra["hover"] =F17_10[1].extra["hover"]   # 10번 두 막대는 거울 자리 — auto_hover 가 옮기기 전 자리(_base)의 4번 315 를 장애물로 읽어 8번 쪽만 멀리 띄운다(규칙대기)
import asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
# 고무밴드(24번~): 25번부터 내려앉은 자리에, 25번은 석궁(15번 판)을 따라 뜨고 내려온다(화면은 마지막 bands 를 뒤 번호에 이어 그린다). 석궁이 안 보이는 번호에는 숨긴다.
s25.kw["bands"] = [dict(_band24(), follow="15:%d" % PL15.step.parts.index(PL15))]
SKEL[25].kw["bands"] = [_band24()]; SKEL[25].kw["bandsHideAt"] = list(range(28, 36)) + [41, 46]
import stepchecks; stepchecks.apply(A, "crossbowbot")

# ── 03 부품 정리(1차) ── 번호별 새로 쓰는 부품(책 그림 1~45 에서 읽음). "2개 만들기"(18~19, 28~35번)는 2배로 센 개수.
#   추정: 26·27번 바퀴 둘레 톱니는 캐터필러로 보고 바퀴당 14개(LIST 28 = 14×2, 그림에서 개수는 정확히 못 셈).
#   3D 모델 없음: 고무밴드(24)·3P케이블(44)·리모컨(조립에 안 쓰임). 안 맞는 것: 25프레임(LIST 2, 책 0)·리벳(LIST 7, 책 5).
_NONE = "없음(합치는 단계)"
USED = {1: "315프레임 1, 37프레임 1, 리벳 2, 8볼트 1, 큐보너트 1", 2: "3단블록 4", 3: "59프레임 1",
        4: "315프레임 1, 37프레임 1, 리벳 2, 8볼트 1, 큐보너트 1", 5: "3단블록 4", 6: _NONE, 7: "713프레임 1",
        8: "37프레임 1, 3단블록 2", 9: "37프레임 1, 3단블록 2", 10: "17프레임 2", 11: "515프레임 1, 서보모터 1, 서보고정볼트 2",
        12: "3단블록 2", 13: _NONE, 14: "39프레임 1, 2단블록 3", 15: "39프레임 1", 16: "19프레임 1, 리벳 1", 17: "39프레임 1",
        18: "135도프레임 4, 2단블록 4 (18~19번 2개 만들기)", 19: "17프레임 2, 2단블록 2, 3단블록 2 (2벌)", 20: _NONE, 21: _NONE, 22: _NONE,
        23: "T축 2, 부시 2", 24: "고무밴드 1 (3D 모델 없음)", 25: _NONE,
        26: "스프라켓 1, 캐터필러 14, 축 1, 부시 2", 27: "스프라켓 1, 캐터필러 14, 축 1, 부시 2",
        28: "DC모터 2, 37프레임 2 (28~35번 2개 만들기)", 29: "2단블록 4 (2벌)", 30: "작은기어 2, T축 2 (2벌)", 31: "축 2, 부시 2 (2벌)",
        32: "큰기어 2 (2벌)", 33: "39프레임 2 (2벌)", 34: "부시 2 (2벌)", 35: "중간바퀴 2, 부시 2 (2벌)", 36: _NONE, 37: _NONE,
        38: "713프레임 1", 39: "메인보드 1", 40: "없음(서보모터 케이블 OUT3 연결)", 41: "서보혼 1, 15프레임 1", 42: "8볼트 1",
        43: "터치센서 1", 44: "3P케이블 1 (3D 모델 없음, 터치센서 INPUT A 연결)", 45: "없음(DC모터 케이블 연결)", 46: "25프레임 2, 리벳 2"}
for _i, _u in USED.items():
    _pp = A.steps[_i - 1].note.split("\n▣ 사용 부품:")
    _tail = ("\n" + _pp[1].split("\n", 1)[1]) if len(_pp) > 1 and "\n" in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + "\n▣ 사용 부품: " + _u + _tail

# ── 04 창고 정리(1차) ── 번호마다 창고(slot)·history·hideMade/showMade (2026-12-14 책 1~45 그림). 번호 작업 때 고치고 보완한다(A3a).
#   창고 1 = 몸체(1~3, 6~10, 13, 25~27, 36~45), 2 = 작은 세트(4~5, 11~12, 14~17 → 21~24, 28~35, 41), 3 = 18 → 20, 4 = 19.
#   합치기: 6(3+5) 13(10+12) 20(18+19) 21(17+20) 25(13+24) 36(27+모듈) 42(몸체+41) — 합치는 번호는 앞(작은 번호) 창고.
#   2개 만들기: 18~19번 둘째 벌 = 20번에서 copy_to_slot(→창고 5, until=22), 28~35번 둘째 벌 = 35번에서 copy_to_slot(→창고 3, until=37). 부품이 아직 없어 번호 작업 때 적는다.
_R = lambda a, b: list(range(a, b + 1))
_SLOT = {**{n: 1 for n in _R(1, 45)}, 4: 2, 5: 2, 11: 2, 12: 2, **{n: 2 for n in _R(14, 17)}, 18: 3, 19: 4, 20: 3, **{n: 2 for n in _R(21, 24)},
         **{n: 2 for n in _R(28, 35)}, 41: 2, 46: 2}
_HIST = {4: "창고 2에서 새로 조립", 6: "창고 2의 5번을 창고 1로 불러와 3번과 합침", 11: "창고 2에서 새로 조립", 13: "창고 2의 12번을 창고 1로 불러와 10번과 합침",
         14: "창고 2에서 새로 조립", 18: "창고 3에서 새로 조립(18~19번 2개 만들기)", 19: "창고 4에서 새로 조립",
         20: "창고 4의 19번을 창고 3으로 불러와 18번과 합침(둘째 벌 18~19번은 이 번호에서 창고 5로 복사)", 21: "창고 3의 20번을 창고 2로 불러와 17번과 합침", 22: "창고 5의 둘째 벌(18~19번)을 창고 2로 불러와 합침",
         25: "창고 2의 24번을 창고 1로 불러와 13번과 합침", 28: "창고 2에서 새로 조립(28~35번 2개 만들기)", 36: "창고 2의 35번을 창고 1로 불러와 27번과 합침",
         46: "창고 2에서 새로 조립(발사체, 70쪽 번호 없는 칸)", 37: "창고 3의 둘째 벌(28~35번)을 창고 1로 불러와 합침", 41: "창고 2에서 새로 조립", 42: "창고 2의 41번을 창고 1로 불러와 합침"}
_SEE = {**{n: _R(1, n - 1) for n in _R(1, 45)}, 46: [], 4: [], 5: [4], 11: [], 12: [11], 14: [], 15: [14], 16: _R(14, 15), 17: _R(14, 16), 18: [], 19: [],
        20: [18, 19], 21: _R(14, 20), 22: _R(14, 21), 23: _R(14, 22), 24: _R(14, 23), 28: [], 29: [28], 30: _R(28, 29), 31: _R(28, 30), 32: _R(28, 31),
        33: _R(28, 32), 34: _R(28, 33), 35: _R(28, 34), 41: []}
for _k, _s in enumerate(A.steps, 1):
    _s.kw["slot"] = _SLOT[_k]
    if _k in _HIST: _s.kw["history"] = _HIST[_k]
    _hide = {str(_j): "앞 창고 부품(책 %d번 그림에 없음)" % _k for _j in _R(1, _k - 1) if _j not in _SEE[_k]}
    if _hide: _s.kw["hideMade"] = _hide
    _show = [_j for _j in _SEE[_k] if _SLOT[_j] != _SLOT[_k]]
    if _show: _s.kw["showMade"] = _show

A.save_links()                                   # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("crossbowbot_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("crossbowbot_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
