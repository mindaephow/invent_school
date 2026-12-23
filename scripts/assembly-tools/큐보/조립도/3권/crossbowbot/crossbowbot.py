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

A = Asm("cubo-3-crossbowbot", "석궁봇", "교재 62~70쪽 · 석궁봇 (1~46단계)", camera={"target": [33.7, 121.5, 10], "radius": 605, "theta": 2.65, "phi": 0.40},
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
B18a = s18.attach("2단블록", _rb18(np.array([0.0, 0, 1])), {"p3": (FL18, "h8"), "p4": (FL18, "h9")}, joinOrder=1)   # 사용자 2026-12-15: 블록은 아래 프레임에서 떨어진 채 시작
B18b = s18.attach("2단블록", _rb18(_u18), {"p3": (FL18, "h4"), "p4": (FL18, "h3")}, joinOrder=1)   # 사용자 2026-12-15: 블록은 아래 프레임에서 떨어진 채 시작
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
A.steps[25].cam = (-2.26, 1.20, False, None, None, None); A.steps[25].camSrc = "fit"   # 26_P(가까운 벽 바깥면) axes_fit: 오차 1.03px(21점), roll -1.8°
A.steps[24].cam = (2.58, 0.83, False, None, None, None); A.steps[24].camSrc = "fit"   # 25_P mkfit3d: 바닥 713프레임 구멍 10점, 오차 0.38px, roll -2.2°(그림 가운데를 원점으로)

# ── 26 ── 교재 66쪽 26(창고 1): 25번까지 묶음을 X축 180° 뒤집고(515 판 위→아래), 먼 쪽(+Z) 옆벽 가운데 열의 위에서 2번째 구멍(h17)에 축·스프라켓 바퀴(캐터필러 14)를 바깥에서 끼우고 양쪽에 부시.
#   책 26: 좌상단 "25 뒤집기" 분홍 화살표. 카메라는 −X·−Z 쪽(빨간 17프레임이 벽 오른쪽 끝)이라 먼 벽 = +Z. 링·선 = 바퀴 허브·벽 구멍·부시. 바깥에서부터 부시(축 끝) - 스프라켓 - 벽 - 부시(벽 안쪽). 27번은 반대쪽 벽의 거울 세트.
_bd25 = _band24()   # 뒤집기 전 25번 밴드(아래에서 25번 kw 에 쓴다)
s26 = SKEL[25]; s26.kw.pop("noPart", None)
s26.note = "[교재 26] 25번 조립을 뒤집어요. 먼 쪽 옆벽의 위에서 둘째 구멍에 축을 꽂고 바깥에 톱니바퀴를 끼운 뒤, 바깥과 안쪽에서 빨간 부시로 고정해요."
G26 = A.group("1~25번 조립", [q for q in A.parts if q.step.index <= 25])
s26.move_made(G26, np.diag([1.0, -1.0, -1.0]), pivot=G26.center(), dir=[0, 1, 0], hover=0.01, group="25번 조립 뒤집기", noGuide=True)
s26.kw["bookMark"] = {"type": "flip", "label": "25 뒤집기"}
OUT26, IN26 = A.steps[7].parts[2], A.steps[0].parts[0]   # 뒤집은 뒤 먼 쪽(+Z) 벽: 8번 바깥 37프레임(바깥), 1번 37프레임(안쪽)
assert OUT26.n == IN26.n == "37프레임" and OUT26.hole("h17")["pos"][2] > IN26.hole("h17")["pos"][2], "26번: 먼 쪽 벽이 +Z 가 아니다"
_h26, _hi26 = OUT26.hole("h17"), IN26.hole("h17")
_face26 = _h26["pos"] + np.array([0.0, 0.0, _h26["len"] / 2])   # 바깥 벽 바깥면의 구멍 입구
_wc26 = _face26 + np.array([0.0, 0.0, partlib.get("캐터필러")["size"][0] / 2 - 9.0])   # G6: 캐터필러 안쪽 끝(가운데에서 9, 길이 반)이 벽 바깥면에 닿는 스프라켓 가운데
SP26, TR26 = s26.sprocket_wheel(tuple(_wc26))
_ry26 = np.diag([-1.0, 1.0, -1.0])   # G6: 몸통이 −Z 쪽 — 세트를 세로축(Y)으로 180° 돌려 허브 관이 벽을 보게 한다
for _q in [SP26] + TR26: _q.p = _ry26 @ (_q.p - _wc26) + _wc26; _q.R = _ry26 @ _q.R
AX26 = s26.attach("축", np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]]), {"p1": (OUT26, "h17")}, dir=[0, 0, 1], hostPose=True, joinOrder=1)   # 축 길이(로컬 y) → Z, 돌기 방향 −Z(들어가는 쪽)
_end26 = _wc26[2] + partlib.get("스프라켓")["size"][1] / 2 + partlib.get("부시")["size"][1]   # 바깥 부시의 바깥 끝 = 축 끝(G21: 축 길이 방향 자리는 끼워지는 부품이 정한다)
mv.slide_end(AX26, "+z", _end26, end="+")
BU26a = mv.on_shaft(s26, "부시", AX26, "+z", against=SP26, hostPose=True, joinOrder=2)
BU26b = mv.on_shaft(s26, "부시", AX26, "-z", against=IN26, hostPose=True, joinOrder=2)
AX26.extra["holeMarks"] = [rnd(_hi26["pos"] - np.array([0.0, 0.0, _hi26["len"] / 2])), rnd(np.array([_wc26[0], _wc26[1], _wc26[2] + partlib.get("스프라켓")["size"][1] / 2]))]   # 책 링: 벽 안쪽 구멍·바퀴 허브 바깥면(marks 에 넣으면 화살표가 늘어 링만)
AX26.extra["pegDepth"] = round(float(AX26.conn["pegs"][0]["len"] / 2 + _face26[2] - AX26.p[2]), 2)   # 축 화살표 꼬리 = 띄운 축의 들어가는 끝(구멍 입구 안쪽으로 들어가 있는 길이)

# ── 27 ── 교재 67쪽 27(창고 1): 26번 바퀴의 반대쪽(−Z) 옆벽(9번 바깥 37프레임 + 4번 37프레임)에 같은 세트를 같은 축선의 거울로 단다. 바깥에서부터 부시(축 끝) - 스프라켓 - 벽 - 부시(벽 안쪽).
#   책 27: 링 3(바퀴 허브·먼 벽 구멍(위 2번째, 가운데 열)·부시). 카메라가 −X·+Z 쪽이라 먼 벽 = −Z.
s27 = SKEL[26]; s27.kw.pop("noPart", None)
s27.note = "[교재 27] 반대쪽 옆벽의 위에서 둘째 구멍에도 축을 꽂고 바깥에 톱니바퀴를 끼운 뒤, 바깥과 안쪽에서 빨간 부시로 고정해요."
OUT27, IN27 = A.steps[8].parts[2], next(q for q in A.steps[3].parts if q.n == "37프레임")
assert OUT27.n == "37프레임" and OUT27.hole("h17")["pos"][2] < IN27.hole("h17")["pos"][2], "27번: 벽이 −Z 가 아니다"
_h27, _hi27 = OUT27.hole("h17"), IN27.hole("h17")
assert np.allclose(_h27["pos"][:2], _h26["pos"][:2], atol=0.1), "27번: 26번과 같은 축선이 아니다"
_face27 = _h27["pos"] - np.array([0.0, 0.0, _h27["len"] / 2])
_wc27 = _face27 - np.array([0.0, 0.0, partlib.get("캐터필러")["size"][0] / 2 - 9.0])
SP27, TR27 = s27.sprocket_wheel(tuple(_wc27))   # 몸통이 +Z 쪽 = 세트 그대로(허브 관이 +Z)
AX27 = s27.attach("축", np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]]), {"p1": (OUT27, "h17")}, dir=[0, 0, -1], hostPose=True, joinOrder=1)
_end27 = _wc27[2] - partlib.get("스프라켓")["size"][1] / 2 - partlib.get("부시")["size"][1]   # 바깥 부시의 바깥 끝 = 축 끝
mv.slide_end(AX27, "-z", -_end27, end="+")
BU27a = mv.on_shaft(s27, "부시", AX27, "-z", against=SP27, hostPose=True, joinOrder=2)
BU27b = mv.on_shaft(s27, "부시", AX27, "+z", against=IN27, hostPose=True, joinOrder=2)
AX27.extra["holeMarks"] = [rnd(_hi27["pos"] + np.array([0.0, 0.0, _hi27["len"] / 2])), rnd(np.array([_wc27[0], _wc27[1], _wc27[2] - partlib.get("스프라켓")["size"][1] / 2]))]
AX27.extra["pegDepth"] = round(float(AX27.conn["pegs"][0]["len"] / 2 + AX27.p[2] - _face27[2]), 2)

# ── 28 ── 교재 67쪽 28(창고 2, 새 조립 · 28~35번 2개 만들기 = 한 벌만, 둘째 벌은 35번에서 copy_to_slot): 세워 둔 37프레임(3×7)을 DC모터의 십자·돌기 2개 면에 끼운다.
#   책 28: 링 2 = 판 가운데 줄의 칸3·칸7(40mm) = 모터 면 돌기 p2·p1. 십자는 칸3 쪽, 케이블은 화면 오른쪽, 윗면 돌기 2개가 위. 모터 +y(십자 면) → +Z, +x → 위, +z(케이블) → +X.
s28 = SKEL[27]; s28.kw.pop("noPart", None)
s28.note = "[교재 28] 모터를 놓고, 작은 판(3×7)의 가운데 줄 구멍 두 곳을 모터 앞면의 돌기 2개에 끼워요. 빨간 십자 축 구멍이 있는 면이 판 쪽이에요."
s28.kw["hideMade"] = {str(_j): "앞 창고 부품(책 28번 그림에 없음)" for _j in range(1, 28)}   # auto_hover 가 앞 작업대 부품을 장애물로 읽지 않게
MO28 = s28.place("DC모터", orient("DC모터", {"돌기면 +y": "+Z", "돌기면 +x": "위"}), (0.0, partlib.get("DC모터")["size"][0] / 2, 0.0))   # 새 창고의 첫 부품(A4): 바닥에 놓음
PL28 = s28.recv("37프레임", orient("37프레임", {"홀면 +y": "+Z"}), {"홀면 -y 열3·줄2": (MO28, "p2"), "홀면 -y 열7·줄2": (MO28, "p1")})
A.steps[27].cam = (-0.10, 1.21, False, None, None, None); A.steps[27].camSrc = "fit"   # 28_P axes_fit: 오차 1.21px(21점), roll 1.4°

# ── 29 ── 교재 67쪽 29(창고 2): 판 바깥면(모터 반대쪽)의 케이블 쪽 끝 칸6·7, 줄1·줄3 에 2단블록 2개를 가로로 꽂는다.
s29 = SKEL[28]; s29.kw.pop("noPart", None)
s29.note = "[교재 29] 2단블록 2개를 판의 바깥쪽, 케이블이 나오는 쪽 끝에 끼워요. 하나는 윗줄, 하나는 아랫줄이에요."
s29.kw["hideMade"] = dict(s28.kw["hideMade"])
R_B29 = orient("2단블록", {"돌기면 +z": "-Z", "홀면 +y": "위"})
B29 = [mv.pegs_into(s29, "2단블록", R_B29, PL28, [(7, _r), (6, _r)], peg_face="+z", hole_face="+y") for _r in (1, 3)]
A.steps[28].cam = (-0.48, 1.13, False, None, None, None); A.steps[28].camSrc = "fit"   # 29_P axes_fit: 오차 1.81px(21점), roll 0.5°

# ── 30 ── 교재 67쪽 30(창고 2): 판 바깥면(+Z) 가운데 줄 칸4(모터 십자 소켓 바로 앞)에 작은기어를 대고, T축(머리 바깥)을 기어·판 구멍에 꿰어 모터 십자 구멍에 꽂는다.
#   책 30: 화살표 2(T축 → 기어 → 판 칸4·줄2), 셋이 한 직선. 작은기어는 홀 테두리가 없어 T축 머리가 기어 위에 남는다(attach 가 머리 두께만큼 올린다).
s30 = SKEL[29]; s30.kw.pop("noPart", None)
s30.note = "[교재 30] 작은 톱니바퀴를 판의 바깥쪽 가운데 줄, 모터 축 구멍 앞에 대고, 긴 T축을 톱니바퀴와 판에 통과시켜 모터 십자 구멍까지 꽂아요."
s30.kw["hideMade"] = dict(s28.kw["hideMade"])
_R30 = euler_to_R([0, 0, 15])   # 작은기어 12이의 반 피치: 안 돌리면 큰기어(36이)와 이끝끼리 마주 겹친다(사용자 2026-12-15). T축도 같이 돌려 십자를 맞춘다
GE30 = s30.place_rest("작은기어", _R30 @ euler_to_R([90, 0, 0]), "h1", PL28, "h11", (0, 0, 1), dir=[0, 0, 1], joinOrder=1)   # 판 앞면에 몸통이 닿게(손값 없음). 기어는 돌기가 없어 자기 화살표 대신 T축의 한 줄이 기어를 지나 판까지 간다
TA30 = s30.attach("T축", _R30 @ euler_to_R([-90, 0, 0]), {"p1": (GE30, "h1")}, dir=[0, 0, 1], horizontal=True, joinOrder=2)
_h30 = PL28.hole("h11")   # 책 30 의 판 링 = 구멍 h11(칸4·줄2)
TA30.extra["holeMarks"] = [rnd(_h30["pos"] - _h30["dir"] * _h30["len"] / 2)]   # 판 구멍의 기어 쪽(+Z) 입구 — 26·27번 축과 같은 방식
assert np.allclose(TA30.p[:2], MO28.hole("cross")["pos"][:2], atol=0.1), "30번: T축이 모터 십자 구멍과 같은 축선이 아니다"
A.steps[29].cam = (0.43, 1.00, False, None, None, None); A.steps[29].camSrc = "fit"   # 30_P axes_fit: 오차 1.64px(21점), roll 2.9°

# ── 31 ── 교재 67쪽 31(창고 2): 판의 케이블 반대쪽 끝 칸1·가운데 줄(h2)에 긴 축을 앞(+Z)에서 넣고, 판 뒤(-Z)에서 부시를 끼운다.
#   책 31: 링 2(판 h2·부시 구멍), 화살표 2(축·부시)가 한 직선. 축 안쪽 끝은 부시 바깥 면과 같다(32·34번 카메라로 잰 축 바깥 끝 z 72~74).
s31 = SKEL[30]; s31.kw.pop("noPart", None)
s31.note = "[교재 31] 긴 축을 판의 바깥쪽에서, 케이블 반대쪽 끝 가운데 줄 구멍에 끼워요. 판 안쪽에서는 빨간 부시를 축에 끼워 고정해요."
s31.kw["hideMade"] = dict(s28.kw["hideMade"])
AX31 = s31.attach("축", np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]]), {"p1": (PL28, "h2")}, dir=[0, 0, 1], joinOrder=1)   # 26번 축과 같은 자세(길이 Z, 돌기 방향 −Z)
_h31 = PL28.hole("h2")
_face31 = _h31["pos"] - _h31["dir"] * _h31["len"] / 2   # 판 앞면(+Z) 구멍 입구
_in31 = float(_face31[2] - _h31["len"] - partlib.get("부시")["size"][1])   # 축 안쪽 끝 = 판 뒤에 댄 부시의 바깥 면(G21)
mv.slide_end(AX31, "-z", -_in31, end="+")
BU31 = mv.on_shaft(s31, "부시", AX31, "-z", against=PL28, joinOrder=2)
AX31.extra["holeMarks"] = [rnd(_face31)]
AX31.extra["pegDepth"] = round(float(_face31[2] - _in31), 2)   # 축 화살표 꼬리 = 띄운 축의 들어가는 끝
A.steps[30].cam = (0.50, 0.86, False, None, None, None); A.steps[30].camSrc = "fit"   # 31_P mkfit3d: 평균 1.46px(8점), roll -1.4°

# ── 32 ── 교재 67쪽 32(창고 2): 31번 축에 큰기어를 앞(+Z)에서 끼워 판 앞면에 닿게 한다(작은기어와 축 간격 30mm 로 물림).
#   책 32: 링 2(기어 가운데 구멍·판의 축 자리), 화살표 1(기어 → 축 끝). 기어 구멍 4개는 가운데에서 위·아래·왼·오른(33번 그림).
s32 = SKEL[31]; s32.kw.pop("noPart", None)
s32.note = "[교재 32] 큰 톱니바퀴를 긴 축에 끼워 판까지 밀어 넣어요. 작은 톱니바퀴와 톱니가 서로 맞물려야 해요."
s32.kw["hideMade"] = dict(s28.kw["hideMade"])
GE32 = mv.on_shaft(s32, "큰기어", AX31, "+z", R=euler_to_R([90, 0, 0]), against=PL28, hole="h3", joinOrder=1)
A.steps[31].cam = (0.50, 1.09, False, None, None, None); A.steps[31].camSrc = "fit"   # 32_P mkfit3d: 평균 1.77px(12점), roll 0.1°

# ── 33 ── 교재 67쪽 33(창고 2): 39프레임(3×9)을 가로로, 29번 2단블록 2개의 앞 돌기 4개에 오른쪽 끝 칸8·9(줄1·줄3)를 끼운다. 31번 축은 칸3·줄2 를 지난다.
#   책 33: 링 = 블록 돌기 4 + 판 칸3·줄2 1. 판은 앞(+Z)에서 들어온다.
s33 = SKEL[32]; s33.kw.pop("noPart", None)
s33.note = "[교재 33] 긴 판(3×9)의 오른쪽 끝 구멍 4곳을 블록 돌기에 끼워요. 긴 축은 판의 왼쪽에서 셋째 칸 가운데 구멍으로 나와요."
s33.kw["hideMade"] = dict(s28.kw["hideMade"])
PL33 = mv.plate_on(s33, "39프레임", orient("39프레임", {"홀면 +y": "+Z"}), [(B29[0], "p5", (8, 1)), (B29[0], "p6", (9, 1)), (B29[1], "p5", (8, 3)), (B29[1], "p6", (9, 3))], dir=[0, 0, 1])
assert np.allclose(PL33.hole("h8")["pos"][:2], AX31.p[:2], atol=0.1), "33번: 31번 축이 새 판 칸3·줄2 를 지나지 않는다"
A.steps[32].cam = (0.34, 1.12, False, None, None, None); A.steps[32].camSrc = "fit"   # 33_P mkfit3d(모터·블록·기어·축 끝 7점): 평균 1.96px, roll -1.7°

# ── 34 ── 교재 68쪽 34(창고 2): 33번 39프레임을 지나 앞으로 나온 31번 축에 빨간 부시를 앞(+Z)에서 끼워 판 앞면에 닿게 한다.
#   책 34: 링 2(판의 축 자리 칸3·줄2, 부시 십자 구멍), 화살표 1(부시 → 축 바깥 끝).
s34 = SKEL[33]; s34.kw.pop("noPart", None)
s34.note = "[교재 34] 긴 판 앞으로 나온 축에 빨간 부시를 끼워 판에 닿을 때까지 밀어요."
s34.kw["hideMade"] = dict(s28.kw["hideMade"])
BU34 = mv.on_shaft(s34, "부시", AX31, "+z", against=PL33, joinOrder=1)
_h34 = PL33.hole("h8")
BU34.extra["holeMarks"] = [rnd(_h34["pos"] - _h34["dir"] * _h34["len"] / 2)]   # 책 34 의 판 링(앞면 구멍 입구)
A.steps[33].cam = (0.42, 0.98, False, None, None, None); A.steps[33].camSrc = "fit"   # 34_P mkfit3d(39프레임 앞면 구멍·축 끝 14점): 평균 1.88px, roll -2.2°

# ── 35 ── 교재 68쪽 35(창고 2): 31번 긴 축 앞에서 타이어 바퀴를 34번 부시에 닿게 끼우고, 바깥에 빨간 부시 1개(허브 오목 바닥에 닿음). "28~35번 2개 만들기" 둘째 벌은 여기서 창고 3 에 복사.
#   책 35: 링 3(34번 부시 앞면·바퀴 허브·바깥 부시 구멍), 화살표는 축 방향 한 직선. 순서 = 바퀴 → 부시. 바퀴는 바퀴살(오목) 면이 바깥.
s35 = SKEL[34]; s35.kw.pop("noPart", None)
s35.note = "[교재 35] 타이어 바퀴를 긴 축에 끼워 빨간 부시에 닿게 하고, 바깥에 빨간 부시를 하나 더 끼워요. 똑같은 것을 하나 더 만들어요."
s35.kw["hideMade"] = dict(s28.kw["hideMade"])
WH35 = mv.on_shaft(s35, "중간바퀴", AX31, "+z", R=orient("중간바퀴", {"홀면 -y": "-Z"}), against=BU34, joinOrder=1)
BU35 = mv.on_shaft(s35, "부시", AX31, "+z", against=(WH35, "h1", "recess"), joinOrder=2)
WH35.extra["holeMarks"] = [rnd(BU34.p + np.array([0.0, 0.0, partlib.get("부시")["size"][1] / 2]))]   # 책 35 의 34번 부시 앞면 링
A.steps[34].cam = (0.51, 1.05, False, None, None, None); A.steps[34].camSrc = "fit"   # 35_P mkfit3d(39프레임 앞면·축 끝·부시 앞면 12점): 평균 2.18px, roll -1.3°
G2835 = A.group("28~35번 바퀴 묶음", [q for q in A.parts if 28 <= q.step.index <= 35])
G2835b = s35.copy_to_slot(G2835, 3, "둘째 바퀴 묶음(28~35번)", until=37)

mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import hovercheck
# 26번: 책은 벽 - 축 - 바퀴 - 부시가 한 줄로 따로 떨어져 있다. 축 = 들어가는 끝이 벽 바깥면에서 20(G1c), 바퀴 = 허브 관 끝이 띄운 축 바깥 끝 너머, 바깥 부시 = 바퀴에서 바퀴 지름만큼
AX26.extra["hover"] = round(float(AX26.conn["pegs"][0]["len"] / 2 + _face26[2] - AX26.p[2]) + 20.0, 1)
for _q in [SP26] + TR26:   # 기본 조립세트는 auto_hover 가 안 본다
    _q.extra.update(dir=[0.0, 0.0, 1.0], hover=round(float(AX26.extra["hover"] + _end26 - (_wc26[2] - partlib.get("스프라켓")["size"][1] / 2)) + hovercheck.MIN_GAP, 1), joinOrder=2)
for _q in [SP26] + TR26: _q.extra["noGuide"] = True   # 바퀴 = 한 덩어리: 화면 재생(playOrders rides)이 캐터필러를 앞의 스프라켓과 같은 순번으로 함께 움직인다(27번도 같은 방식)
BU26a.extra.update(hover=round(SP26.extra["hover"] + partlib.get("스프라켓")["size"][0], 1), joinOrder=3)   # 책처럼 바퀴 밖으로 보이게 바퀴 지름만큼(가까우면 바퀴에 가린다)
# 31번 축: 26번과 같이 들어가는 끝이 판 앞면에서 20(G1c)
AX31.extra["hover"] = round(float(_face31[2] - _in31) + 20.0, 1)
BU31.extra["hover"] = round(BU31.extra["hover"] + partlib.get("부시")["size"][0], 1)   # 책처럼 판 뒤에서 부시 전체가 보이게 부시 지름만큼 더(auto_hover 는 가림을 안 본다)
# 32·33번: 책처럼 새 부품 전체가 31번 축의 바깥 끝 너머에 떨어져 보이게 — (축 끝 − 새 부품 뒷면) + 기어 지름 / 판 긴 변의 절반(책: 축 끝이 판 위로 떨어져 보이게)
_tip31 = float(AX31.p[2] + AX31.conn["pegs"][0]["len"] / 2)
GE32.extra["hover"] = round(_tip31 - float(GE32.p[2] - partlib.get("큰기어")["size"][1] / 2) + partlib.get("큰기어")["size"][0], 1)
PL33.extra["hover"] = round(_tip31 - float(PL33.p[2] - partlib.get("39프레임")["size"][1] / 2) + partlib.get("39프레임")["size"][0] / 2, 1)
# 34번: 부시 뒷면이 31번 축의 바깥 끝에서 20(G1c) 앞에 뜬다
BU34.extra["hover"] = round(_tip31 - float(BU34.p[2] - partlib.get("부시")["size"][1] / 2) + 20.0, 1)
# 35번: 바퀴 뒷면이 31번 축 바깥 끝에서 바퀴 반지름+20(G1c) 만큼, 바깥 부시는 바퀴에서 반지름+폭 절반만큼 더(책: 축 끝·바퀴·부시가 훤히 떨어져 보임)
_sw35 = partlib.get("중간바퀴")["size"]
WH35.extra["hover"] = round(_tip31 - float(WH35.p[2] - _sw35[1] / 2) + _sw35[0] / 2 + 20.0, 1)
BU35.extra["hover"] = round(WH35.extra["hover"] + _sw35[0] / 2 + _sw35[1] / 2, 1)
# 27번 = 26번의 거울(방향만 −Z)
AX27.extra["hover"] = round(float(AX27.conn["pegs"][0]["len"] / 2 + AX27.p[2] - _face27[2]) + 20.0, 1)
for _q in [SP27] + TR27:
    _q.extra.update(dir=[0.0, 0.0, -1.0], hover=round(float(AX27.extra["hover"] + (_wc27[2] + partlib.get("스프라켓")["size"][1] / 2) - _end27) + hovercheck.MIN_GAP, 1), joinOrder=2, noGuide=True)
BU27a.extra.update(hover=round(SP27.extra["hover"] + partlib.get("스프라켓")["size"][0], 1), joinOrder=3)
A.steps[26].cam = (-0.72, 1.43, False, None, None, None); A.steps[26].camSrc = "fit"   # 27_M mkfit3d(10번 17프레임·4번 37프레임·26번 부시, 평면 셋): 오차 1.03px(6점), roll 0.6°
RV16.extra["openEnd"] = True   # 책 16~25: 막대 끝 리벳의 위쪽 끝은 아무것도 안 끼운다
RV16.extra["hover"] = round(BR16.extra["hover"] + partlib.get("19프레임")["size"][1] + 20.0, 1); RV16.extra["joinOrder"] = 1; BR16.extra["joinOrder"] = 2   # 16번: 리벳은 막대에서 떨어진 채 시작해 먼저 꽂힌다(사용자 2026-12-15 — 책의 꽂힌 그림보다 우선)
for _b in BT11: _b.extra["hover"] = round(_b.extra["hover"] + partlib.get("515프레임")["size"][2], 1)   # 11번 볼트는 판 아래에서 책 시점(45°)으로 보여야 한다 — auto_hover 는 판에 가리는 것을 안 보므로 판 폭만큼 더 띄운다(규칙대기)
PL17.extra["hover"] = round(PL17.extra["hover"] + partlib.get("2단블록")["size"][1], 1)   # 17번 새 판은 책 시점(45°)에서 블록 돌기 6개·화살표가 판 위로 보이고 뒤 조립과 흰 틈이 나야 한다 — auto_hover 는 가림을 안 보므로 블록 두께만큼 더 띄운다(11번 볼트와 같은 방식)
F17_10[0].extra["hover"] =F17_10[1].extra["hover"]   # 10번 두 막대는 거울 자리 — auto_hover 가 옮기기 전 자리(_base)의 4번 315 를 장애물로 읽어 8번 쪽만 멀리 띄운다(규칙대기)
PL28.extra["hover"] = round(PL28.extra["hover"] + partlib.get("37프레임")["size"][0], 1)   # 28번 판은 책 시점에서 모터 아래로 보여야 한다(돌기·십자가 안 가리게) — auto_hover 는 가림을 안 보므로 판 긴 쪽만큼 더 띄운다(11번 볼트와 같은 방식)
# ── 36 ── 교재 68쪽 36(창고 1): 27번까지 묶음을 X축 180° 뒤집고(27 뒤집기), 28~35번 바퀴 묶음을 뒤 713프레임 위(−Z, U 옆벽 바깥)에 내려 모터 아랫면 돌기 p5·p6 을 칸12·줄2·4 에 꽂는다.
#   책 36: 링 2 = 뒤 판의 먼 쪽(−Z)에서 둘째 줄, 석궁 쪽에서 2·4번째 구멍(격자 36_P 점 2.2·2.4). 모터: 윗돌기 위, 케이블 앞(−X), 바퀴 바깥(−Z), 빨간 점 면은 몸체 안쪽.
#   위의 띄움 계산(AX26.p 등)이 뒤집기 전 자리를 읽으므로 띄움 계산 뒤에 둔다.
_bd26 = _band24()   # 26·27번 밴드(36번에서 뒤집기 전 자리)
s36 = SKEL[35]; s36.kw.pop("noPart", None); s36.kw["madeNoPart"] = True
s36.note = "[교재 36] 27번까지 만든 것을 다시 뒤집어요. 바퀴 묶음을 뒤쪽 검은 긴 판의 바깥쪽에 올리고, 모터 아랫면의 돌기 2개를 판 구멍에 끼워요. 케이블은 석궁 쪽, 바퀴는 바깥쪽이에요."
G36 = A.group("1~27번 조립", [q for q in A.parts if q.step.index <= 27])
s36.move_made(G36, np.diag([1.0, -1.0, -1.0]), pivot=G36.center(), dir=[0, 1, 0], hover=0.01, group="27번 조립 뒤집기", noGuide=True)
s36.kw["bookMark"] = {"type": "flip", "label": "27 뒤집기"}
_R36 = np.diag([-1.0, 1.0, -1.0])   # 세로축 180°: 케이블 +X → −X(석궁 쪽), 바퀴 면 +Z → −Z
_pv36 = G2835.center()
def _move36(q):   # 돌린 뒤의 복사본 — 끼우는 이동량을 결합(돌기 ↔ 구멍)에서 계산하기 위한 것
    c = copy.copy(q); c.p = _R36 @ (q.p - _pv36) + _pv36; c.R = _R36 @ q.R; return c
_sh36 = [merge_shift(_move36(MO28), _p, F713_7, asmlib._item(F713_7, "홀면 +y 열12·줄%d" % _r, "홀")[0]) for _p, _r in (("p5", 2), ("p6", 4))]
assert np.allclose(_sh36[0], _sh36[1], atol=0.1), "36번: 모터 아랫돌기 2개가 판 구멍 2개에 같이 들지 않는다 %s" % _sh36
s36.move_made(G2835, _R36, pivot=_pv36, shift=_sh36[0], dir=[0, 1, 0], group="바퀴 묶음")
s36.kw["moveMade"]["%d:%d" % (MO28.step.index, MO28.step.parts.index(MO28))]["marks"] = join_marks(MO28, [F713_7])
A.steps[35].cam = (0.55, 0.47, False, None, None, None); A.steps[35].camSrc = "fit"   # 36_P axes_fit: 오차 0.35px(91점), roll -0.9°

# ── 37 ── 교재 68쪽 37(창고 1): 창고 3 의 둘째 바퀴 묶음(35번 복사본)을 뒤 713프레임의 반대쪽 옆(36번의 거울 자리, +Z)에 내려 모터 돌기 2개를 판 구멍에 꽂는다.
#   책 37: 링 2 = 판 구멍 2개, 화살표 2. 윗돌기 위, 케이블 앞(-X), 바퀴 바깥(+Z), 빨간 점 면 몸체 안쪽. 묶음을 앞뒤(Z축) 180° 돌리면 그 자세(모터 ±x 면 돌기가 같아 p3·p4 가 아래).
s37 = SKEL[36]; s37.kw.pop("noPart", None); s37.kw["madeNoPart"] = True
s37.note = "[교재 37] 똑같이 만든 두 번째 바퀴 묶음을 판의 반대쪽에 올리고, 모터의 돌기 2개를 판 구멍에 끼워요. 케이블은 석궁 쪽, 바퀴는 바깥쪽이에요."
_C37 = {q.extra["copyOf"]: q for q in G2835b.parts}
MO37 = _C37["%d:%d" % (MO28.step.index, MO28.step.parts.index(MO28))]
_R37 = np.diag([-1.0, -1.0, 1.0])
_pv37 = G2835b.center()
def _move37(q):
    c = copy.copy(q); c.p = _R37 @ (q.p - _pv37) + _pv37; c.R = _R37 @ q.R; return c
_sh37 = [merge_shift(_move37(MO37), _p, F713_7, asmlib._item(F713_7, "홀면 +y 열2·줄%d" % _r, "홀")[0]) for _p, _r in (("p3", 2), ("p4", 4))]
assert np.allclose(_sh37[0], _sh37[1], atol=0.1), "37번: 모터 돌기 2개가 판 구멍 2개에 같이 들지 않는다 %s" % _sh37
s37.move_made(G2835b, _R37, pivot=_pv37, shift=_sh37[0], dir=[0, 1, 0], group="둘째 바퀴 묶음")
MO37.extra.pop("noGuide")   # 도구한계: copy_to_slot 의 noGuide 가 이 이동의 화살표까지 지운다(22번과 같음)
s37.kw["moveMade"]["%d:%d" % (MO37.step.index, MO37.step.parts.index(MO37))]["marks"] = join_marks(MO37, [F713_7])
A.steps[36].cam = (2.88, 0.43, False, None, None, None); A.steps[36].camSrc = "fit"   # 37_P axes_fit: 오차 0.33px(91점), roll -0.7°

# ── 38 ── 교재 68쪽 38(창고 1): 둘째 검은 713프레임(7×13, 긴 쪽 Z = 좌우, 7칸 = 앞뒤)을 위에서 내려, 모터 윗돌기 4개 + 옆벽 3단블록 윗돌기 4개에 얹는다.
#   책 38: 링 8 = 윗판 열2·5·9·12(+Z 모터, +Z 벽, −Z 벽, −Z 모터), 줄1·2·4·6(줄1 = x80). 모터 돌기 = 줄2·4, 벽 돌기 = 줄1·6(50mm). 아래 판(7번)과 같은 자세. 안테나·케이블은 모델 없음.
s38 = SKEL[37]; s38.kw.pop("noPart", None)
s38.note = "[교재 38] 검은 긴 판을 하나 더 위에 얹어요. 모터 2개의 윗돌기와 양쪽 벽 블록의 윗돌기, 모두 8개를 판 구멍에 끼워요."
PL38 = mv.plate_on(s38, "713프레임", R_F713, [
    (MO37, "p5", (2, 2)), (MO37, "p6", (2, 4)), (B5S[1], "p2", (5, 1)), (B5S[0], "p2", (5, 6)),
    (B3S[2], "p1", (9, 1)), (B3S[3], "p1", (9, 6)), (MO28, "p3", (12, 2)), (MO28, "p4", (12, 4))], hostPose=True)
PL38.extra["hover"] = round(partlib.get("713프레임")["size"][2] + 2 * hovercheck.MIN_GAP, 1)   # 책 38: 판이 돌기에서 판 폭(7칸)보다 조금 더 높이 떠 있다(링 16점 composefit 94mm)
A.steps[37].cam = (1.89, 0.81, False, None, None, None); A.steps[37].camSrc = "fit"   # 38_P mkfit3d: 링 16점 평균 1.04px, roll -0.6°

# ── 39 ── 교재 69쪽 39(창고 1): 메인보드를 윗 713 판 가운데에 눕혀(버튼 면 위) 내려, 아랫면 돌기 2개를 판 구멍에 꽂는다.
#   책 39: 링 2 = 판 가운데 열(Z=10), 앞뒤로 20mm(X=100·120). 케이블 소켓(모델 -z)은 석궁(-X) 쪽, 노란 버튼 배치는 39·40(위에서 본 배치)과 일치. 안테나·흰 케이블은 모델 없음.
s39 = SKEL[38]; s39.kw.pop("noPart", None)
s39.note = "[교재 39] 메인보드를 검은 긴 판 위 가운데에 올리고, 아랫면의 돌기 2개를 판 구멍에 끼워요. 케이블 꽂는 곳은 석궁 쪽이에요."
MB39 = mv.pegs_into(s39, "메인보드", np.array([[0.0, 0.0, 1.0], [0.0, 1.0, 0.0], [-1.0, 0.0, 0.0]]), PL38,
                    [(7, 3), (7, 5)], hole_face="+y", pegs=["p1", "p2"], dir=[0, 1, 0])
MB39.extra["hover"] = round(partlib.get("메인보드")["size"][0] + 2 * hovercheck.MIN_GAP, 1)   # 책 39: 링 위로 98mm 안팎(버튼 4개 투영) — 보드 긴 쪽 + 2×최소 간격
A.steps[38].cam = (2.09, 0.70, False, None, None, None); A.steps[38].camSrc = "fit"   # 39_P mkfit3d: 판 돌기 끝 8 + 석궁·바퀴 부시 3, 평균 1.14px, roll -0.2°

# ── 40 ── 교재 69쪽 40(창고 1): 새 부품 없음. 서보모터 케이블을 메인보드 OUT3 에 연결하고 전원 켜기(케이블 모델 없음 — 그리지 않는다). 39번 상태 그대로, 위에서 내려다본 시점.
s40 = SKEL[39]; s40.kw["madeNoPart"] = True   # 새 부품이 없어 noPart 는 그대로(24번 방식)
s40.note = "[교재 40] ※ 서보모터를 OUT3에 연결한 다음 전원 켜기"
A.steps[39].cam = (2.66, 0.36, False, None, None, None); A.steps[39].camSrc = "fit"   # 40_P mkfit3d: 석궁 부시·17프레임 끝·바퀴 부시 7점 평균 1.22px, roll 0.1°

# ── 41 ── 교재 69쪽 41(창고 2, 새 조립): 서보혼(왼쪽 끝 둥근 축 구멍, 구멍 2·3 에 돌기가 위)의 돌기에 15프레임(5칸) 구멍 2·3 을 위에서 꽂는다. 프레임 첫 칸이 축 구멍 위.
s41 = SKEL[40]; s41.kw.pop("noPart", None)
s41.note = "[교재 41] 서보혼의 돌기 2개에 15프레임의 두 번째·세 번째 구멍을 위에서 끼워요. 프레임 첫 번째 칸이 서보혼의 둥근 축 구멍 위에 와요."
HN41 = s41.place("서보혼", np.diag([-1.0, -1.0, 1.0]), (0.0, partlib.get("서보혼")["size"][1] / 2, 0.0))   # 새 창고의 첫 부품(A4): 돌기 포함 높이의 절반 = 몸통 바닥이 바닥에, 축 구멍(hex)이 -X, 돌기 p3·p4 가 위
FR41 = s41.recv("15프레임", orient("15프레임", {"홀면 +y": "위"}), {"h2": (HN41, "p4"), "h3": (HN41, "p3")})
A.steps[40].cam = (0.01, 0.80, False, None, None, None); A.steps[40].camSrc = "fit"   # 41_P mkfit3d: 서보혼·프레임 구멍 12점 평균 1.84px, roll 0.4°
# ── 42 ── 교재 69쪽 42(창고 1, 합치기 41): 창고 2 의 41번 묶음(서보혼+15프레임)을 몸체 서보모터 출력축(p1, -Z 쪽)에 서보혼 hex 로 끼우고, 8볼트 1개를 막대 칸1 바깥에서 +Z 로 막대·혼 hex 를 지나 서보 출력축 끝 나사 구멍(s1)에 조인다.
#   책 42: 말풍선 '8볼트'. 빨간 막대는 서보 축에서 석궁 쪽 -X 로 뻗고, 막대가 서보 -Z 쪽 면 바깥에 있다. 묶음 자세 = 41번 자세를 돌려 혼 돌기 방향(로컬 -y) -Z, 막대 방향(hex → 돌기 쪽) -X.
s42 = SKEL[41]; s42.kw.pop("noPart", None)
s42.note = "[교재 42] 서보혼에 빨간 막대를 끼운 묶음을 서보모터 축에 끼우고, 8볼트로 서보모터 축 끝에 조여요."
G42 = A.group("41번 서보혼+15프레임", [HN41, FR41])
_R42 = np.array([[-1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, -1.0, 0.0]])   # 혼 +x(구멍→돌기 쪽)→-X, 혼 돌기 방향 +y→-Z (z→-Y)
_pv42 = G42.center()
def _move42(q):
    c = copy.copy(q); c.p = _R42 @ (q.p - _pv42) + _pv42; c.R = _R42 @ q.R; return c
_sh42 = recv_shift(_move42(HN41), "hex", SV11, "p1")
s42.move_made(G42, _R42, pivot=_pv42, shift=_sh42, dir=[0, 0, -1], group="41번 묶음(서보혼+15프레임)", recv=(HN41,))
s42.kw["moveMade"]["%d:%d" % (HN41.step.index, HN41.step.parts.index(HN41))]["marks"] = join_marks(HN41, [SV11])
BO42 = s42.attach("8볼트", np.array([[1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, -1.0, 0.0]]), {"p1": (SV11, "s1")}, dir=[0, 0, -1], hostPose=True, joinOrder=2)   # 8볼트 p1 → 서보 s1(서보혼을 서보에 고정). 결합 순서: 서보혼 묶음 → 8볼트
_fh42, _sh42s = FR41.hole("h1"), SV11.hole("s1")   # attach 는 볼트를 s1 입구에 놓는다 — 머리가 막대 바깥면에 오도록 막대 구멍 h1 입구까지 -Z 로 구멍 연결점 차이만큼 뺀다(손값 아님)
BO42.p = BO42.p + (_fh42["pos"] - _fh42["dir"] * _fh42["len"] / 2) - (_sh42s["pos"] - _sh42s["dir"] * _sh42s["len"] / 2)
BO42.extra["marks"] = [rnd(_fh42["pos"] - _fh42["dir"] * _fh42["len"] / 2)]   # 화살표는 볼트가 처음 들어가는 막대 구멍 h1 입구로(그다음 혼 hex·서보 s1 을 지난다)
BO42.extra["pegDepth"] = BO42.conn["pegs"][0]["len"]   # 화살표 꼬리가 돌기 끝에서 떨어진다는 mark 위반(긴 볼트, 부품사전 G2 ⑤)
# 볼트는 묶음(떠 있는 41번 혼+프레임, hover 60)이 들어오는 길 바깥에서 시작 — 볼트 안쪽 끝(+Z)이 묶음 바깥면(-Z)의 뜬 자리보다 MIN_GAP 이상 바깥(auto_hover 는 묶음 상자를 안 봐서 크기로 계산, 규칙집 G2 joinOrder 문장)
_mm42 = s42.kw["moveMade"]; _zlo42 = min(float(m["p"][2]) - float((np.abs(euler_to_R(m["r"])) @ (np.asarray(partlib.get(_q.n)["size"], float) / 2))[2]) for _q, m in ((HN41, _mm42["41:0"]), (FR41, _mm42["41:1"])))
_zbolt42 = float(BO42.p[2]) + float((np.abs(BO42.R) @ (np.asarray(partlib.get("8볼트")["size"], float) / 2))[2])
BO42.extra["hover"] = round(_zbolt42 - _zlo42 + float(_mm42["41:0"]["hover"]) + hovercheck.MIN_GAP, 1)
A.steps[41].cam = (2.88, 0.76, False, None, None, None); A.steps[41].camSrc = "eye"   # 42: mkfit3d 6점 평균 26px 미달 → 책 42 와 눈으로 맞춘 시점(θ 2.88 φ 0.76)
# ── 43 ── 교재 69쪽 43(창고 1): 터치센서를 -Z 쪽 벽(스프라켓 SP26 바퀴 쪽) 위 3단블록(8번 BK8[0])의 윗구멍 h1·h2·h3 위에 얹어 센서 아랫돌기 p1·p2·p3 을 꽂는다(결합 전, 위에 떠 있음).
#   책 43: 초록 링 2개 = 블록 윗구멍 바깥 둘(양끝, 나머지 가운데 돌기도 같이 들어감), 센서 긴 쪽 = 판 방향(X), 둥근 버튼 쪽 = 석궁(-X), 빨간 라벨 쪽 = 메인보드(+X).
s43 = SKEL[42]; s43.kw.pop("noPart", None)
s43.note = "[교재 43] 터치센서를 옆 벽의 검은 블록 위에 올리고, 센서 아랫면 돌기 3개를 블록 윗구멍에 끼워요. 빨간 라벨 쪽이 메인보드 쪽이에요."
TS43 = s43.attach("터치센서", np.array([[0.0, 0.0, 1.0], [0.0, 1.0, 0.0], [-1.0, 0.0, 0.0]]), {"p1": (BK8[0], "h1"), "p2": (BK8[0], "h2"), "p3": (BK8[0], "h3")}, hostPose=True)
TS43.extra["hover"] = round(partlib.get("터치센서")["size"][1] + 2 * hovercheck.MIN_GAP, 1)   # 도구한계: auto_hover 가 26번에 뒤집힌 앞 부품(스프라켓·캐터필러)을 옛 자세로 읽어 185mm 로 띄움 — 센서 높이 + 2×최소 간격(39번 메인보드와 같은 식)
TS43.extra["skipMates"] = ["터치센서.p2"]   # 책은 양끝 링 2개만 그린다(가운데 돌기도 구멍에 들어감)
A.steps[42].cam = (2.88, 0.76, False, None, None, None); A.steps[42].camSrc = "eye"   # 43: 42번과 같은 시점(책 43·42 구도 같음)
# ── 44 ── 교재 70쪽 44(창고 1): 새 부품 없음. 터치센서 케이블을 메인보드 INPUT A 에 연결(3P케이블은 모델이 없어 그리지 않는다). 43번에서 센서가 블록에 끼워진 상태, 43과 같은 시점.
s44 = SKEL[43]; s44.kw["madeNoPart"] = True   # 새 부품이 없어 noPart 는 그대로(40번 방식)
s44.note = "[교재 44] ※ 터치센서 INPUT A에 연결"
A.steps[43].cam = (2.88, 0.76, False, None, None, None); A.steps[43].camSrc = "eye"   # 44: 43번과 같은 시점(책 44·43 구도 같음)
# ── 45 ── 교재 70쪽 45(창고 1): 새 부품 없음. DC모터 케이블 2개를 메인보드에 연결(글 없음, 그림으로만; 케이블 모델 없음). 44번 상태 그대로.
s45 = SKEL[44]; s45.kw["madeNoPart"] = True
s45.note = "[교재 45] DC모터 케이블을 메인보드에 연결해요."
A.steps[44].cam = (2.65, 0.40, False, None, None, None); A.steps[44].camSrc = "eye"   # 45: 책 45 는 44보다 위에서(φ 0.40) 시계 반대로 약간 돌려 본 구도 — 화면과 나란히 보고 맞춘 시점
# ── 46 ── 교재 70쪽 번호 없는 칸 '※ 발사체 만들기'(창고 2, 새 조립): 아래 25프레임(2×5, 구멍 위)의 구멍 칸1·줄1, 칸5·줄2(대각선 두 곳)에 리벳 2개가 서 있고, 위 25프레임이 같은 방향으로 위에 떠서 같은 칸(칸1·줄1, 칸5·줄2)으로 내려와 리벳에 든다.
#   책 46: 격자 46_P(아래)·46_U(위) holesearch 0.26·0.53px. 초록 링 2개 = 위 판 칸1·줄1 / 칸5·줄2 (cellmap), 리벳은 아래 판 같은 칸. 책 그림 오른쪽 아래 배지 '완성'.
s46 = SKEL[45]; s46.kw.pop("noPart", None)
s46.note = "[교재 46] ※ 발사체 만들기 — 아래 판의 대각선 구멍 두 곳에 리벳 2개가 서 있고, 같은 모양의 위 판이 위에서 내려와 리벳에 끼워져요."
R_P46 = orient("25프레임", {"홀면 +y": "위"})
PL46 = s46.place("25프레임", R_P46, (0.0, partlib.get("25프레임")["size"][1] / 2, 0.0))   # 새 창고의 첫 부품(A4): 판 두께의 절반 = 바닥에 놓음
RV46, PU46 = mv.rivet_join(s46, PL46, [(1, 1), (5, 2)], "25프레임", R_P46, [(1, 1), (5, 2)])
A.steps[45].cam = (-0.26, 0.68, False, None, None, None); A.steps[45].camSrc = "fit"   # 46_P axes_fit: 오차 0.31px(10점), roll 0.6°
import asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
# 고무밴드(24번~): 25번부터 내려앉은 자리에, 25번은 석궁(15번 판)을 따라 뜨고 내려온다(화면은 마지막 bands 를 뒤 번호에 이어 그린다). 석궁이 안 보이는 번호에는 숨긴다.
s25.kw["bands"] = [dict(_bd25, follow="15:%d" % PL15.step.parts.index(PL15))]
SKEL[35].kw["bands"] = [_band24()]
SKEL[25].kw["bands"] = [_bd26]; SKEL[25].kw["bandsHideAt"] = list(range(28, 36)) + [41, 46]
A.meta["finalState"] = 45   # 완성 화면은 45번(본체) 상태로 그린다(뷰어 finalState)
A.meta["finalSlot"] = 0   # 완성 화면 = 창고 0
A.meta["lift"][str(len(A.steps) + 1)] = A.meta["lift"].get("45", 0.0)   # 완성 화면(47)은 본체(창고 1)의 마지막 번호 45 와 같은 높이 — 마지막 번호 46 은 창고 2 발사체라 완성 사진에 없으므로 45 를 잇는다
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

# 케이블(교재 69쪽 40번 서보 → OUT3 · 44번 터치센서 → INPUT A · 70쪽 45번 DC모터)과 완성 화면 모드 불(71쪽 12번 모드 = 2·3·4번)
import cubo_finish as _cfn
_cfn.connect(A, {40: {"servo": "3"}, 44: {"servo": "3", "sensors": [("터치센서", "A")]}, 45: {"servo": "3", "sensors": [("터치센서", "A")], "motors": True}}, (2, 3, 4))
A.save_links()                                   # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("crossbowbot_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("crossbowbot_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
