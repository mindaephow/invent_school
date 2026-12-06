# 큐보 2권 배틀로봇(교재 60~66쪽, 59쪽은 전자부품-저항 설명) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 25개 종류):
#   2단블록 10
#   3단블록 4
#   15프레임 1
#   17프레임 2
#   25프레임 5
#   29프레임 2
#   39프레임 1
#   315프레임 1
#   59프레임 3
#   515프레임 2
#   713프레임 1
#   135도 프레임 4
#   리벳 35
#   부시 8
#   T축 4
#   축 2
#   작은기어 4
#   큰기어 4
#   DC모터 2
#   메인보드 1
#   리모컨 1
#   중간바퀴 2
#   너트 10
#   8볼트 5
#   12볼트 5
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, 'asmlib.py')) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib import *
import moves as mv

A = Asm("cubo-2-battlerobot", "배틀로봇", "교재 60~66쪽 · 배틀로봇 (1~37단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
A.seat_nuts = True   # 너트를 볼트가 지나는 판 묶음 맨 아래 홀 테두리에 앉힌다(asmlib._seat_nut, 사용자 2026-11-03)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("battlerobot2_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("battlerobot2_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 번호 등록: 교재 60~66쪽을 훑어 정리 — 모든 번호를 noPart 뼈대로 둔다(2026-10-17).
# 쪽 표: 59쪽 7차시 쪽(전자부품-저항 설명) — 단계 없음 / 60쪽 완성품 사진·LIST·1~2 / 61쪽 3~8 / 62쪽 9~14 / 63쪽 15~20 / 64쪽 21~26 / 65쪽 27~32 / 66쪽 33~37+완성 / 67쪽 리모컨 사용법 — 단계 없음.
_PAGE = {**{n: 60 for n in (1, 2)}, **{n: 61 for n in range(3, 9)}, **{n: 62 for n in range(9, 15)}, **{n: 63 for n in range(15, 21)}, **{n: 64 for n in range(21, 27)}, **{n: 65 for n in range(27, 33)}, **{n: 66 for n in range(33, 38)}}
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True) for _n in range(1, 38)]
for _k in range(1, 38): A.steps[_k - 1].cam = (-0.79, 0.95, False, None, None, None); A.steps[_k - 1].camSrc = "guess"

# ── 창고 정리(04, 2026-10-17): 교재 60쪽부터 번호 순서대로 훑어 정했다(추정 — 번호를 만들 때 확정). 창고 0 = 메인, 1~5 = 따로 만드는 자리.
#   1~11번 첫째 바퀴 유닛(창고 1) / 12~21번 둘째 유닛(창고 2, 책이 "반대로 돌리기"로 거울 방향 조립) / 22번 "11 + 21" 두 유닛 합침(번호가 작은 창고 1) / 23~25번 몸 아래 판·옆 판(창고 1)
#   26~28번 135도 프레임 날개(왼·오른쪽 따로 만듦, 창고 2) / 29번 날개 판을 몸에 합침(창고 1) / 30~31번 검은 큰 판 조립(창고 2) / 32번 합침(창고 1) / 33~35번 앞 큰 판(창고 2) / 36~37번 몸에 합침·메인보드(창고 1)
_SLOT_BR = {**{i: 1 for i in range(1, 12)}, **{i: 2 for i in range(12, 22)}, **{i: 1 for i in range(22, 24)}, 24: 2, 25: 1, 26: 2, 27: 2, 28: 2, 29: 1, 30: 2, 31: 2, 32: 1, 33: 2, 34: 2, 35: 2, 36: 1, 37: 1}
for _i, _sl in _SLOT_BR.items(): A.steps[_i - 1].kw["slot"] = _sl
_HIST_BR = {12: "📦 첫째 바퀴 유닛(1~11번)을 창고 1에 두고, 창고 2에서 둘째 유닛을 새로 시작", 22: "창고 2의 둘째 유닛(21번)을 가져와 창고 1의 첫째 유닛(11번)과 합쳐요 — 번호표 '11 + 21', 번호가 작은 창고 1 에서 합친다",
            24: "📦 몸(1~23번)을 창고 1에 두고, 창고 2에서 25프레임 띠를 새로 시작", 25: "창고 2의 띠(24번)를 가져와 창고 1의 몸(23번)과 합쳐요 — 모터 옆돌기 둘에 띠 끝 구멍을 끼운다",
            26: "📦 몸(1~25번)을 창고 1에 두고, 창고 2에서 135도 프레임 날개를 새로 시작", 29: "창고 2의 날개 판(28번)을 가져와 창고 1의 몸에 합쳐요(그림으로 판단)",
            30: "📦 몸(1~29번)을 창고 1에 두고, 창고 2에서 검은 큰 판을 새로 시작", 32: "창고 2의 큰 판(31번)을 가져와 창고 1의 몸에 합쳐요", 33: "📦 몸을 창고 1에 두고, 창고 2에서 앞 큰 판 조립을 새로 시작", 36: "창고 2의 앞 큰 판(35번)을 가져와 창고 1의 몸에 합쳐요(그림으로 판단)"}
for _i, _h in _HIST_BR.items(): A.steps[_i - 1].kw["history"] = _h
# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.

# ── 1 ── 교재 60쪽 1 (읽은 것 2026-10-17 — 흰 59프레임(9칸×5줄)이 서 있고 구멍 면이 카메라 쪽, DC모터는 판 뒤에서 위·아래 돌기 둘이 칸8 줄1·줄5 구멍으로 들어간다)
#   방향 카드(DC모터): 돌기 둘(p1 z +18.5·p2 z −21.5, 40mm 간격)과 빨간 십자(z −11.5, p2 쪽)가 모델 +y 면. 책 그림에서 위 돌기 = p1, 아래 돌기 = p2(십자가 아래 돌기 쪽) → 모델 y→+Z(판 쪽), 모델 z→+Y(위가 p1), 모델 x→−X(오른손 법칙).
#   카메라: 01_P holefit(DoG 32점 평균 0.78px) → axes_fit(칸 +X·줄 −Y) 오차 1.21px, roll 0.0°, theta 0.95·phi 1.13.
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 서 있는 흰 59프레임 뒤에서 DC모터를 끼워요. 모터의 빨간 십자·돌기 둘이 있는 면이 판을 향하고, 돌기 둘이 판의 칸8 위 줄(줄1)과 아래 줄(줄5) 구멍에 들어가요. 십자가 아래 돌기 쪽이에요."
R_X90 = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, 1.0, 0.0]])   # x축 90°: 프레임 구멍 방향(−y)이 −Z → 판이 서고 구멍 면이 카메라 쪽(+Z), 줄 1 이 위
R_DC1 = np.array([[-1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, 1.0, 0.0]])   # 모터 +y 면(돌기·십자)이 +Z(판 쪽), 모델 z(p1)가 위(+Y), 모델 x 가 −X
PL1 = s1.place("59프레임", R_X90, (0, 0, 0))
DC1 = s1.attach("DC모터", R_DC1, {"p1": (PL1, "h36"), "p2": (PL1, "h40")})
A.steps[0].cam = (0.94, 1.11, False, None, None, None); A.steps[0].camSrc = "eye"   # 01_P fit_from_grid: 오차 0.97px(32점, fov 27), roll 0.1°
# ── 2 ── 교재 60쪽 2 (작은기어를 판 칸8 줄4 구멍 앞에 대고, T축을 기어 가운데 구멍과 판 구멍으로 지나 판 뒤 모터 십자 구멍까지 끼운다 — 링 둘: 판 칸8 줄4 h39, 작은기어 허브 h1)
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 판 앞쪽에서 T축을 작은기어 가운데 구멍에 꿰어 판의 칸8 줄4 구멍으로 밀어 넣어요. T축 끝이 판 뒤 모터의 십자 구멍에 들어가요."
GE2 = s2.place_rest("작은기어", euler_to_R([90, 0, 0]), "h1", PL1, "h39", (0, 0, 1), dir=[0, 0, 1], joinOrder=1,
                    arrowFrom={"name": "59프레임", "hole": "h39", "myHole": "h1", "step": 1})   # 판 구멍(h39) → 작은기어 허브 구멍(h1): 구멍끼리라 arrowFrom
TS2 = s2.attach("T축", euler_to_R([-90, 0, 0]), {"p1": (GE2, "h1")}, joinOrder=2, horizontal=True)   # 머리(모델 −y) = +Z 바깥, 십자 끝(+y) = −Z 모터 쪽
A.steps[1].cam = (0.72, 1.16, False, None, None, None); A.steps[1].camSrc = "fit"   # 02_P axes_fit(02_axes.json): 오차 2.28px
# ── 3 ── 교재 61쪽 3 (큰기어를 판 칸5 줄4 구멍 앞에 대고, T축을 기어 가운데 구멍과 판 구멍으로 끼운다 — 링 둘: 판 칸5 줄4 h24, 큰기어 가운데 구멍 h3. 큰기어가 작은기어(칸8 줄4)와 맞물린다)
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 판 앞에서 T축을 큰기어 가운데 구멍에 꿰어 판의 칸5 줄4 구멍에 밀어 넣어요. 큰기어가 작은기어와 맞물려요."
GE3 = s3.place_rest("큰기어", euler_to_R([90, 0, 0]), "h3", PL1, "h24", (0, 0, 1), dir=[0, 0, 1], joinOrder=1,
                    arrowFrom={"name": "59프레임", "hole": "h24", "myHole": "h3", "step": 1})   # 판 구멍(h24) → 큰기어 가운데 구멍(h3)
TS3 = s3.attach("T축", euler_to_R([-90, 0, 0]), {"p1": (GE3, "h3")}, joinOrder=2, horizontal=True)   # 머리 +Z 바깥, 십자 끝 −Z 판 쪽
A.steps[2].cam = (0.72, 1.14, False, None, None, None); A.steps[2].camSrc = "fit"   # 03_P axes_fit(03_axes.json): 오차 1.54px
# ── 4 ── 교재 61쪽 4 ("3 반대로 돌리기": 판 뒤(모터 쪽)에서 본다 — 판 뒤로 나온 큰기어 T축 끝에 작은기어를 판 뒤면에 닿게, 그 바깥에 부시를 끼운다. 링: T축 끝, 작은기어 허브, 부시)
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 3번 조립을 뒤집어 모터 쪽에서 봐요. 판 뒤로 나온 큰기어 T축 끝에 작은기어를 끼우고, 그 바깥에 빨간 부시를 끼워요."
GE4 = mv.on_shaft(s4, "작은기어", TS3, "-z", R=euler_to_R([90, 0, 0]), against=PL1, joinOrder=1)
BU4 = mv.on_shaft(s4, "부시", TS3, "-z", against=GE4, joinOrder=2)   # 좁은 쪽이 기어 쪽(G5)
A.steps[3].cam = (-2.64, 1.09, False, None, None, None); A.steps[3].camSrc = "fit"   # 04_P: 4점 PnP 오차 2.96px, 판 한 장이라 방향각만 믿는다
# ── 5 ── 교재 61쪽 5 ("4 반대로 돌리기": 판 앞에서 본다 — 축이 판 칸2 줄4 구멍(h9, 큐보 링 = 큰기어 칸5 줄4 왼쪽 30mm)을 앞에서 지나고, 부시가 축 앞 끝에 판 앞면에 닿게 끼워진다. 링: 판 칸2 줄4, 부시)
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 판 앞에서 긴 축을 판의 칸2 줄4 구멍으로 밀어 넣고, 축의 앞 끝에 빨간 부시를 판 앞면에 닿게 끼워요."
AX5 = s5.attach("축", euler_to_R([-90, 0, 0]), {"p1": (PL1, "h9")}, joinOrder=1, dir=[0, 0, 1], horizontal=True)   # 앞(+Z)에서 −Z 로 판 구멍을 지난다
_zf5 = float(PL1.p[2]) + mv._len_along(PL1, np.array([0.0, 0.0, 1.0])) / 2   # 판 앞면
mv.slide_end(AX5, "+z", _zf5 + float(partlib.get("부시")["size"][1]) - 1.75)   # G21: 축 앞 끝 = 부시 바깥 면(판 앞면 + 부시 두께, ⚠ 책에서 못 잼) — 부시를 끼우기 전에 맞춘다. 사용자 승인 2026-12-06: 양쪽 부시(5·9번)가 축 길이 안에 들도록 1.75mm 뒤로(축 위치 칩 33.25>33.0)
_d5 = np.array([0.0, 0.0, 1.0]); AX5.extra["pegDepth"] = round(_zf5 - (float(AX5.p[2]) - mv._len_along(AX5, _d5) / 2), 1)   # 안내점(판 앞면) → 축 앞서 들어가는 끝(긴 축, G21)
AX5.extra["hover"] = round(AX5.extra["pegDepth"] + 20.0, 1)   # 앞서 들어가는 끝이 판 앞면에서 20mm 밖(G1c, 규칙 계산)
BU5 = mv.on_shaft(s5, "부시", AX5, "+z", against=PL1, joinOrder=2)   # 좁은 쪽이 판 쪽(G5)
A.steps[4].cam = (0.49, 0.99, False, None, None, None); A.steps[4].camSrc = "fit"   # 05_P axes_fit(05_axes.json): 오차 1.75px
# ── 6 ── 교재 61쪽 6 ("5 반대로 돌리기": 판 뒤(모터 쪽)에서 본다 — 2단블록 돌기 둘(+Z)이 판 줄1 칸2·칸3 구멍으로, 큰기어가 판 뒤로 나온 축 끝에 판 뒤면에 닿게. 링: 판 줄1 둘, 큰기어 허브)
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 5번을 뒤집어 모터 쪽에서 봐요. 판 뒤 맨 위 줄 칸2·칸3 구멍에 2단블록 돌기 둘을 꽂고, 판 뒤로 나온 축에 큰기어를 끼워 작은기어와 맞물려요."
BK6 = s6.attach("2단블록", np.eye(3), {"p3": (PL1, "h6"), "p4": (PL1, "h11")}, joinOrder=1)   # 판 줄1: 칸2 = h6, 칸3 = h11
GE6 = mv.on_shaft(s6, "큰기어", AX5, "-z", R=euler_to_R([90, 0, 0]), hole="h3", against=PL1, joinOrder=2)
A.steps[5].cam = (-2.59, 1.11, False, None, None, None); A.steps[5].camSrc = "fit"   # 06_P axes_fit(06_axes.json): 오차 2.83px
# ── 7 ── 교재 61쪽 7 (판 뒤 비스듬히 — 서 있는 25프레임(5칸이 위아래·2줄이 좌우) 위 둘레 구멍 둘을 2단블록 뒤 돌기 둘이, 4번째 칸 구멍 하나를 축 끝이 받는다. 링 셋)
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 판 뒤에서 검은 25프레임을 세워 2단블록 뒤 돌기 둘(맨 위 칸)과 축 끝(위에서 4번째 칸)에 끼워요."
R_F7 = np.array([[0.0, 0.0, 1.0], [-1.0, 0.0, 0.0], [0.0, -1.0, 0.0]])   # 프레임 긴 쪽(x)이 아래(−Y), 구멍 열림(−y)이 +Z(블록 쪽), z 가 +X
FR7 = s7.recv("25프레임", R_F7, {"h1": (BK6, "p6"), "h2": (BK6, "p5")}, joinOrder=1)   # 축 끝은 h7 구멍(X −30, Y −10)을 지나지만 축 안내점(끝)은 구멍 위가 아니라 쌍에 넣지 않는다
A.steps[6].cam = (2.37, 1.29, False, None, None, None); A.steps[6].camSrc = "fit"   # 07_P axes_fit(07_axes.json): 오차 3.37px
# ── 8 ── 교재 61쪽 8 (7번과 같은 구도 — 25프레임이 끼워진 모습, 축이 프레임을 지나 뒤로 나온다. 새 부품 = 부시: 프레임 뒤면에 닿게 축에 끼운다(9번 책에서 부시가 프레임 뒤면에 닿아 있음). 링: 축이 프레임을 지나는 곳, 부시)
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 25프레임이 끼워진 모습 그대로, 프레임 뒤로 나온 축에 빨간 부시를 프레임 뒤면에 닿게 끼워요."
BU8 = mv.on_shaft(s8, "부시", AX5, "-z", against=FR7, joinOrder=1)   # 좁은 쪽이 프레임 쪽(G5)
A.steps[7].cam = (2.51, 1.35, False, None, None, None); A.steps[7].camSrc = "fit"   # 08_P axes_fit(08_axes.json): 오차 3.48px
# ── 9 ── 교재 62쪽 9 (오른쪽 아래에서 — 중간바퀴 허브가 축 끝에 끼워지고 안쪽 면이 8번 부시에 닿고, 바퀴 바깥 축 끝에 부시. 링: 바퀴 허브, 부시)
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 프레임 뒤로 나온 축 끝에 중간바퀴를 무늬가 바깥이 되게 끼우고, 바퀴 바깥 축 끝에 빨간 부시를 끼워요."
WH9 = mv.on_shaft(s9, "중간바퀴", AX5, "-z", R=orient("중간바퀴", {"홀면 -y": "+Z"}), against=BU8, joinOrder=1)   # 허브(구멍 면)가 +Z(프레임 쪽), 무늬 면이 −Z 바깥
BU9 = mv.on_shaft(s9, "부시", AX5, "-z", against=WH9, joinOrder=2)
A.steps[8].cam = (2.77, 1.34, False, None, None, None); A.steps[8].camSrc = "fit"   # 09_P axes_fit(09_axes.json): 오차 5.15px

# ── 10 ── 교재 62쪽 10 ("9 반대로 돌리기": 판 앞(+Z, 구멍 면)에서 본다 — 2단블록 셋의 돌기 둘이 판 같은 칸의 인접 두 줄 구멍에: 왼쪽 끝 칸1 줄1·2, 칸1 줄4·5, 오른쪽 끝 칸9 줄1·2. 링 6)
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 판 앞에서 2단블록 셋을 꽂아요. 블록마다 돌기 둘이 판의 같은 칸 위아래 두 구멍에 들어가요: 왼쪽 끝 칸 맨 위 두 줄, 왼쪽 끝 칸 맨 아래 두 줄, 오른쪽 끝 칸 맨 위 두 줄."
R_BK10 = np.array([[0.0, -1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, -1.0]])   # 돌기 p3·p4(모델 +z)가 −Z(판 쪽), p3→p4 가 아래(−Y, 줄이 내려간다)
BK10A = s10.attach("2단블록", R_BK10, {"p3": (PL1, "h1"), "p4": (PL1, "h2")}, joinOrder=1)
BK10B = s10.attach("2단블록", R_BK10, {"p3": (PL1, "h4"), "p4": (PL1, "h5")}, joinOrder=2)
BK10C = s10.attach("2단블록", R_BK10, {"p3": (PL1, "h41"), "p4": (PL1, "h42")}, joinOrder=3)
A.steps[9].cam = (-0.65, 1.16, False, None, None, None); A.steps[9].camSrc = "eye"  # 10번 axes(10_axes.json, 옛 손 점 PnP 5.65px — 격자 ⚠ 라 책 구도로 읽음)
# ── 11 ── 교재 62쪽 11 (10번 왼쪽 아래 블록(칸1 줄4·5)의 아래 끝 돌기 → 빨간 15프레임 첫 구멍. 링 1)
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 왼쪽 아래 블록의 아래쪽 돌기를 빨간 15프레임의 첫 구멍에 끼워요. 프레임은 블록 아래에 누워 앞쪽(+Z)으로 뻗어요."
R_F11 = np.array([[0.0, 0.0, 1.0], [0.0, -1.0, 0.0], [1.0, 0.0, 0.0]])   # 구멍 면(−y)이 위, 긴 쪽 첫 구멍이 판 쪽·끝이 앞(+Z)
FR11 = s11.recv("15프레임", R_F11, {"h1": (BK10B, "p1")}, joinOrder=1)
A.steps[10].cam = (-1.05, 1.06, False, None, None, None); A.steps[10].camSrc = "eye"  # 11번 axes(11_axes.json, 4점 3.39px — 격자 ⚠ 라 책 구도로 읽음)
# ── 12 ── 교재 63쪽 12 (둘째 유닛 시작, 창고 2 — 1번과 같은 모양: 59프레임 판에 DC모터 돌기 위(p1)·아래(p2)가 칸8 줄1·줄5. 링 2)
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.kw["hideMade"] = {str(_n): "1~11번 조립(창고 1)" for _n in range(1, 12)}   # 새 세트를 창고 2 에서 만드는 동안 앞 번호 조립은 창고 1 에 둔다(22번에서 합칠 때 다시 보임)
s12.note = "[교재 12] 둘째 바퀴 유닛 시작. 서 있는 흰 59프레임 뒤에서 DC모터를 끼워요. 돌기 둘이 판의 칸2 위 줄(줄1)과 아래 줄(줄5) 구멍에 들어가요."
PL12 = s12.place("59프레임", R_X90, (0, 0, 0))
DC12 = s12.attach("DC모터", R_DC1, {"p1": (PL12, "h6"), "p2": (PL12, "h10")})
A.steps[11].cam = (2.63, 1.09, False, None, None, None); A.steps[11].camSrc = "fit"   # 12_P holefit axes_fit(12_axes.json): 오차 2.59px, 32점

# ── 13 ── 교재 63쪽 13 (2번과 같은 모양, 둘째 유닛 창고 2 — 작은기어를 판 칸8 줄4 구멍 앞에 대고 T축이 기어·판 구멍을 지나 뒤 모터 십자 구멍으로. 링 2)
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.kw["hideMade"] = {str(_n): "1~11번 조립(창고 1)" for _n in range(1, 12)}
s13.note = "[교재 13] 판 앞에서 T축을 작은기어 가운데 구멍에 꿰어 판의 칸2 줄4 구멍으로 밀어 넣어요. T축 끝이 판 뒤 모터의 십자 구멍에 들어가요."
GE13 = s13.place_rest("작은기어", euler_to_R([90, 0, 0]), "h1", PL12, "h9", (0, 0, 1), dir=[0, 0, 1], joinOrder=1,
                      arrowFrom={"name": "59프레임", "hole": "h9", "myHole": "h1", "step": 12})
TS13 = s13.attach("T축", euler_to_R([-90, 0, 0]), {"p1": (GE13, "h1")}, joinOrder=2, horizontal=True)
A.steps[12].cam = (-0.55, 0.94, False, None, None, None); A.steps[12].camSrc = "fit"  # 13_P holefit axes_fit(13_axes.json): 오차 1.11px, 45점
# ── 14 ── 교재 63쪽 14 (3번과 같은 모양 — 큰기어를 판 칸5 줄4 구멍 앞에 대고 T축으로. 링 2)
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.kw["hideMade"] = {str(_n): "1~11번 조립(창고 1)" for _n in range(1, 12)}
s14.note = "[교재 14] 판 앞에서 T축을 큰기어 가운데 구멍에 꿰어 판의 칸5 줄4 구멍에 밀어 넣어요. 큰기어가 작은기어와 맞물려요."
GE14 = s14.place_rest("큰기어", euler_to_R([90, 0, 0]), "h3", PL12, "h24", (0, 0, 1), dir=[0, 0, 1], joinOrder=1,
                      arrowFrom={"name": "59프레임", "hole": "h24", "myHole": "h3", "step": 12})
TS14 = s14.attach("T축", euler_to_R([-90, 0, 0]), {"p1": (GE14, "h3")}, joinOrder=2, horizontal=True)
A.steps[13].cam = (-0.73, 1.10, False, None, None, None); A.steps[13].camSrc = "fit"   # 14_P holefit axes_fit(14_axes.json): 오차 1.37px, 20점
# ── 15 ── 교재 63쪽 15 ("14 반대로 돌리기": 판 뒤에서 본다 — 판 뒤로 나온 큰기어 T축 끝에 작은기어를 판 뒤면에 닿게, 그 바깥에 부시. 링 2)
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.kw["hideMade"] = {str(_n): "1~11번 조립(창고 1)" for _n in range(1, 12)}
s15.note = "[교재 15] 14번을 뒤집어 모터 쪽에서 봐요. 판 뒤로 나온 큰기어 T축 끝에 작은기어를 끼우고, 그 바깥에 빨간 부시를 끼워요."
GE15 = mv.on_shaft(s15, "작은기어", TS14, "-z", R=euler_to_R([90, 0, 0]), against=PL12, joinOrder=1)
BU15 = mv.on_shaft(s15, "부시", TS14, "-z", against=GE15, joinOrder=2)
A.steps[14].cam = (2.67, 1.08, False, None, None, None); A.steps[14].camSrc = "eye"  # 15번 axes(15_axes.json, 4점 2.84px — 격자 ⚠ 라 책 구도로 읽음)
# ── 16 ── 교재 63쪽 16 ("15 반대로 돌리기": 판 앞에서 본다 — 5번의 거울: 축이 판 칸8 줄4 구멍(h39)을 앞에서 지나고, 부시가 축 앞 끝에 판 앞면에 닿게. 링 2)
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.kw["hideMade"] = {str(_n): "1~11번 조립(창고 1)" for _n in range(1, 12)}
s16.note = "[교재 16] 판 앞에서 긴 축을 판의 칸8 줄4 구멍으로 밀어 넣고, 축의 앞 끝에 빨간 부시를 판 앞면에 닿게 끼워요."
AX16 = s16.attach("축", euler_to_R([-90, 0, 0]), {"p1": (PL12, "h39")}, joinOrder=1, dir=[0, 0, 1], horizontal=True)
_zf16 = float(PL12.p[2]) + mv._len_along(PL12, np.array([0.0, 0.0, 1.0])) / 2   # 판 앞면
mv.slide_end(AX16, "+z", _zf16 + float(partlib.get("부시")["size"][1]) - 1.75)   # 5번과 같은 규칙(G21)
_d16 = np.array([0.0, 0.0, 1.0]); AX16.extra["pegDepth"] = round(_zf16 - (float(AX16.p[2]) - mv._len_along(AX16, _d16) / 2), 1)
AX16.extra["hover"] = round(AX16.extra["pegDepth"] + 20.0, 1)
BU16 = mv.on_shaft(s16, "부시", AX16, "+z", against=PL12, joinOrder=2)
A.steps[15].cam = (-0.60, 1.15, False, None, None, None); A.steps[15].camSrc = "fit"   # 16_P holesearch → fit_from_grid(16_axes.json): 오차 1.20px, 19점
# ── 17 ── 교재 64쪽 17 ("16 반대로 돌리기": 판 뒤에서 본다 — 6번의 거울: 2단블록 돌기 둘이 판 줄1 칸7·칸8 구멍으로, 큰기어가 판 뒤로 나온 축 끝에. 링 넷)
s17 = SKEL[16]; s17.kw.pop("noPart", None)
s17.kw["hideMade"] = {str(_n): "1~11번 조립(창고 1)" for _n in range(1, 12)}
s17.note = "[교재 17] 16번을 뒤집어 모터 쪽에서 봐요. 판 뒤 맨 위 줄 칸7·칸8 구멍에 2단블록 돌기 둘을 꽂고, 판 뒤로 나온 축에 큰기어를 끼워 작은기어와 맞물려요."
BK17 = s17.attach("2단블록", np.eye(3), {"p3": (PL12, "h31"), "p4": (PL12, "h36")}, joinOrder=1)   # 판 줄1: 칸7 = h31, 칸8 = h36
GE17 = mv.on_shaft(s17, "큰기어", AX16, "-z", R=euler_to_R([90, 0, 0]), hole="h3", against=PL12, joinOrder=2)
A.steps[16].cam = (-2.49, 1.21, False, None, None, None); A.steps[16].camSrc = "eye"   # 17번: 판이 모터에 가려 격자 미달 — 책 구도로 읽음
# ── 18 ── 교재 64쪽 18 (7번의 거울 — 서 있는 25프레임 위 둘레 구멍 둘을 2단블록 뒤 돌기 둘이, 축 끝이 한 칸을 지난다. 링 셋)
s18 = SKEL[17]; s18.kw.pop("noPart", None)
s18.kw["hideMade"] = {str(_n): "1~11번 조립(창고 1)" for _n in range(1, 12)}
s18.note = "[교재 18] 판 뒤에서 검은 25프레임을 세워 2단블록 뒤 돌기 둘(맨 위 칸)과 축 끝(위에서 4번째 칸)에 끼워요."
FR18 = s18.recv("25프레임", R_F7, {"h1": (BK17, "p6"), "h2": (BK17, "p5")}, joinOrder=1)
A.steps[17].cam = (-2.51, 1.20, False, None, None, None); A.steps[17].camSrc = "eye"   # 17번과 같은 구도
# ── 19 ── 교재 64쪽 19 (8번의 거울 — 프레임 뒤로 나온 축에 부시를 프레임 뒤면에 닿게. 링 2)
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.kw["hideMade"] = {str(_n): "1~11번 조립(창고 1)" for _n in range(1, 12)}
s19.note = "[교재 19] 25프레임이 끼워진 모습 그대로, 프레임 뒤로 나온 축에 빨간 부시를 프레임 뒤면에 닿게 끼워요."
BU19 = mv.on_shaft(s19, "부시", AX16, "-z", against=FR18, joinOrder=1)
A.steps[18].cam = (-2.43, 1.16, False, None, None, None); A.steps[18].camSrc = "eye"   # 17번과 같은 구도
# ── 20 ── 교재 65쪽 20 (9번의 거울 — 중간바퀴 허브가 축 끝에 끼워지고, 바퀴 바깥 축 끝에 부시. 링 2)
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.kw["hideMade"] = {str(_n): "1~11번 조립(창고 1)" for _n in range(1, 12)}
s20.note = "[교재 20] 프레임 뒤로 나온 축 끝에 중간바퀴를 무늬가 바깥이 되게 끼우고, 바퀴 바깥 축 끝에 빨간 부시를 끼워요."
WH20 = mv.on_shaft(s20, "중간바퀴", AX16, "-z", R=orient("중간바퀴", {"홀면 -y": "+Z"}), against=BU19, joinOrder=1)
BU20 = mv.on_shaft(s20, "부시", AX16, "-z", against=WH20, joinOrder=2)
A.steps[19].cam = (-2.43, 1.13, False, None, None, None); A.steps[19].camSrc = "eye"   # 17번과 같은 구도
# ── 21 ── 교재 65쪽 21 ("20 반대로 돌리기": 판 앞에서 본다 — 10번의 거울: 2단블록 셋: 오른쪽 끝 칸9 줄1·2, 칸9 줄4·5, 왼쪽 끝 칸1 줄1·2. 링 6)
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.kw["hideMade"] = {str(_n): "1~11번 조립(창고 1)" for _n in range(1, 12)}
s21.note = "[교재 21] 판 앞에서 2단블록 셋을 꽂아요. 블록마다 돌기 둘이 판의 같은 칸 위아래 두 구멍에 들어가요: 오른쪽 끝 칸 맨 위 두 줄, 오른쪽 끝 칸 맨 아래 두 줄, 왼쪽 끝 칸 맨 위 두 줄."
BK21A = s21.attach("2단블록", R_BK10, {"p3": (PL12, "h41"), "p4": (PL12, "h42")}, joinOrder=1)
BK21B = s21.attach("2단블록", R_BK10, {"p3": (PL12, "h44"), "p4": (PL12, "h45")}, joinOrder=2)
BK21C = s21.attach("2단블록", R_BK10, {"p3": (PL12, "h1"), "p4": (PL12, "h2")}, joinOrder=3)
A.steps[20].cam = (0.80, 1.20, False, None, None, None); A.steps[20].camSrc = "eye"   # 21번: 격자 미달(2.2px) — 책 구도로 읽음

# ── 부품 체크(03 B, 2026-10-17): 번호별 새 부품(교재 그림 60~66쪽에서 읽음). "(추정)" = 그림만으로 이름·개수가 덜 확실 — 그 번호를 만들 때 확정하고 고친다. 합계는 LIST 와 대조(끝에서).
USED_BR = {1: "59프레임 1, DC모터 1", 2: "작은기어 1, T축 1", 3: "큰기어 1, T축 1", 4: "작은기어 1, 부시 1", 5: "축 1, 부시 1", 6: "큰기어 1, 2단블록 1", 7: "25프레임 1 (추정)", 8: "부시 1", 9: "중간바퀴 1, 부시 1",
           10: "2단블록 3", 11: "15프레임 1",
           12: "59프레임 1, DC모터 1", 13: "작은기어 1, T축 1", 14: "큰기어 1, T축 1", 15: "작은기어 1, 부시 1", 16: "축 1, 부시 1", 17: "큰기어 1, 2단블록 1 (추정)", 18: "25프레임 1 (추정)", 19: "부시 1", 20: "중간바퀴 1, 부시 1", 21: "2단블록 3",
           22: "없음(합치는 단계 11 + 21)", 23: "25프레임 1, 리벳 4", 24: "25프레임 2, 2단블록 2", 25: "없음(합치는 단계)", 26: "135도 프레임 4, 3단블록 4",
           27: "59프레임 1, 12볼트 1, 너트 1, 리벳 2", 28: "12볼트 1, 너트 1, 리벳 2", 29: "없음(합치는 단계, 추정)", 30: "515프레임 1, 29프레임 2, 리벳 6", 31: "515프레임 1, 리벳 6",
           32: "12볼트 2, 너트 2, 리벳 1", 33: "39프레임 1, 17프레임 2, 8볼트 2, 너트 2, 리벳 4", 34: "713프레임 1, 8볼트 2, 너트 2, 리벳 4", 35: "315프레임 1, 8볼트 1, 너트 1, 리벳 4", 36: "12볼트 1, 너트 1, 리벳 2", 37: "메인보드 1, 리모컨 (3D 모델 없음)"}
for _i, _u in USED_BR.items():
    _NL = chr(10); _pp = A.steps[_i - 1].note.split(_NL + "▣ 사용 부품:")
    _tail = (_NL + _pp[1].split(_NL, 1)[1]) if len(_pp) > 1 and _NL in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + _NL + "▣ 사용 부품: " + _u + _tail
A.meta["axisNames"] = [{"at": 1, "until": 32, "X": ["Z", 1], "Z": ["X", -1]}, {"at": 33, "until": 35, "X": ["X", 1], "Z": ["Z", 1]}, {"at": 36, "X": ["Z", 1], "Z": ["X", -1]}]   # 화면 방향선 이름: 1~32·36~37번은 완성 사진(00_1) 기준(앞 +Z = 모델 +x, 왼쪽 +X = 모델 −z); 33~35번(창고 2 판 조립)은 판의 긴 쪽(칸) 홀라인 = X선, 줄 방향 = Z선(사용자 2026-10-18 "315프레임의 홀라인이 X선과 맞아야 해")
_AH = mv.auto_hover(A)   # 결합 전 띄움 거리 — 규칙으로 계산(G1c)
floor_lift_all(A)   # 번호마다 바닥 아래 올림을 계산한다(G24, 손값 아님)
A.meta["lift"]["38"] = A.meta["lift"].get("37", 0)   # 완성 화면(38)은 마지막 번호와 같은 올림
import stepchecks; stepchecks.apply(A, "battlerobot2")   # 모든 번호를 만든 뒤에 돌려야 번호 설명 끝에 작업 점검 블록이 붙는다
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("battlerobot2_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    import os
    _df = json.load(open("battlerobot2_def.json", encoding="utf-8")) if os.path.exists("battlerobot2_def.json") else {}
    if A.meta.get("lift"): _df["lift"] = A.meta["lift"]   # 검사(check_local)가 단계별로 띄운 값을 반영해 바닥 아래 여부를 잰다
    json.dump(_df, open("battlerobot2_def.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("battlerobot2_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
