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

A = Asm("cubo-2-battlerobot", "배틀로봇", "교재 60~66쪽 · 배틀로봇 (1~37단계)", camera={"target": [25, 45, 27.5], "radius": 520, "theta": 0.53, "phi": 0.89},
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
TS2 = s2.attach("T축", euler_to_R([-90, 0, 0]), {"p1": (GE2, "h1")}, joinOrder=2, dir=[0, 0, 1], horizontal=True)   # 머리(모델 −y) = +Z 바깥, 십자 끝(+y) = −Z 모터 쪽
A.steps[1].cam = (0.72, 1.16, False, None, None, None); A.steps[1].camSrc = "fit"   # 02_P axes_fit(02_axes.json): 오차 2.28px
# ── 3 ── 교재 61쪽 3 (큰기어를 판 칸5 줄4 구멍 앞에 대고, T축을 기어 가운데 구멍과 판 구멍으로 끼운다 — 링 둘: 판 칸5 줄4 h24, 큰기어 가운데 구멍 h3. 큰기어가 작은기어(칸8 줄4)와 맞물린다)
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 판 앞에서 T축을 큰기어 가운데 구멍에 꿰어 판의 칸5 줄4 구멍에 밀어 넣어요. 큰기어가 작은기어와 맞물려요."
GE3 = s3.place_rest("큰기어", euler_to_R([90, 0, 0]), "h3", PL1, "h24", (0, 0, 1), dir=[0, 0, 1], joinOrder=1,
                    arrowFrom={"name": "59프레임", "hole": "h24", "myHole": "h3", "step": 1})   # 판 구멍(h24) → 큰기어 가운데 구멍(h3)
TS3 = s3.attach("T축", euler_to_R([-90, 0, 0]), {"p1": (GE3, "h3")}, joinOrder=2, dir=[0, 0, 1], horizontal=True)   # 머리 +Z 바깥, 십자 끝 −Z 판 쪽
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
TS13 = s13.attach("T축", euler_to_R([-90, 0, 0]), {"p1": (GE13, "h1")}, joinOrder=2, dir=[0, 0, 1], horizontal=True)
A.steps[12].cam = (-0.55, 0.94, False, None, None, None); A.steps[12].camSrc = "fit"  # 13_P holefit axes_fit(13_axes.json): 오차 1.11px, 45점
# ── 14 ── 교재 63쪽 14 (3번과 같은 모양 — 큰기어를 판 칸5 줄4 구멍 앞에 대고 T축으로. 링 2)
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.kw["hideMade"] = {str(_n): "1~11번 조립(창고 1)" for _n in range(1, 12)}
s14.note = "[교재 14] 판 앞에서 T축을 큰기어 가운데 구멍에 꿰어 판의 칸5 줄4 구멍에 밀어 넣어요. 큰기어가 작은기어와 맞물려요."
GE14 = s14.place_rest("큰기어", euler_to_R([90, 0, 0]), "h3", PL12, "h24", (0, 0, 1), dir=[0, 0, 1], joinOrder=1,
                      arrowFrom={"name": "59프레임", "hole": "h24", "myHole": "h3", "step": 12})
TS14 = s14.attach("T축", euler_to_R([-90, 0, 0]), {"p1": (GE14, "h3")}, joinOrder=2, dir=[0, 0, 1], horizontal=True)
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

# ── 22 ── 교재 64쪽 22 ("11 + 21": 둘째 유닛(21번 결과)을 세로축으로 180° 돌려 첫째 유닛과 마주 보게 하고, 둘째 유닛 아래 블록(칸9 줄4·5)의 아래 돌기 p1 을 11번 빨간 15프레임 끝(5번) 구멍에 끼운다. 링 1)
s22 = SKEL[21]; s22.kw["madeNoPart"] = True
s22.note = "[교재 22] 21번 둘째 바퀴 유닛을 돌려 첫째 유닛과 마주 보게 하고, 둘째 유닛 아래 블록의 아래 돌기를 빨간 15프레임의 끝 구멍에 끼워요."
R_Y180 = np.array([[-1.0, 0, 0], [0, 1.0, 0], [0, 0, -1.0]])   # 둘째 유닛: 세로축 180° — 판 앞(블록 쪽)이 서로 마주 보고 바퀴는 바깥
_p22 = np.array(BK21B.world("peg", next(c for c in BK21B.conn["pegs"] if c["id"] == "p1"))["pos"], float)
_t22 = Part(BK21B.n, R_Y180 @ np.array(BK21B.R, float), R_Y180 @ (np.array(BK21B.p, float) - _p22) + _p22, s22, {})   # 돌린 뒤의 아래 블록(위치는 p1 기준)
_sh22 = merge_shift(_t22, "p1", FR11, "h5")                                         # 블록 돌기 p1 → 15프레임 5번 구멍 결합으로 옮길 양(손값 아님)
G22 = A.group("둘째 유닛(12~21번, 창고 2)", [q for q in A.parts if 12 <= q.step.index <= 21])
class _Marks22(dict):   # 옮긴 직후 아래 블록의 안내점을 결합 규칙으로 계산한다(join_marks — 손 좌표 없음)
    def __contains__(self, k): return k == id(BK21B)
    def __getitem__(self, k): return join_marks(BK21B, [FR11])
s22.move_made(G22, R_Y180, pivot=_p22, shift=tuple(float(v) for v in _sh22), dir=[0, 1, 0], group="22번 둘째 유닛", marks=_Marks22(), recv=())   # 위에서 내려와 끼움 — 책 22 화살표 1개(꼬리 = 블록 아래 돌기, 촉 = 15프레임 5번 구멍)
BK21B.extra["moveGuide"] = True
A.steps[21].cam = (-2.11, 0.92, False, None, None, None); A.steps[21].camSrc = "eye"   # 책 22 구도 — 두 유닛·15프레임이 함께 보이는 쪽(읽기 표 '방향')
# ── 23 ── 교재 66쪽 23 (리벳 4: 두 유닛 아래 블록의 가로 구멍(h1·h2)에 주황 리벳 둘씩 꽂고 그 끝에 검은 25프레임을 끼운다 — 프레임 칸1·칸5 의 줄1·2. 링 4+4)
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 두 유닛 아래 블록의 가로 구멍 둘씩에 주황 리벳을 꽂고, 그 끝에 검은 25프레임(2×5)의 양끝 구멍 네 개를 끼워요."
R_RV23 = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])   # 리벳 돌기 p1(−y)이 +X 로 구멍에 들어가고 p2 가 −X(바깥, 카메라 쪽)로 나온다
RV23 = [s23.attach("리벳", R_RV23, {"p1": (_b, _h)}, rivet=True, hostPose=True, joinOrder=1) for _b in (BK10B, BK21B) for _h in ("h1", "h2")]
R_F23 = np.array([[0.0, -1.0, 0.0], [0.0, 0.0, -1.0], [1.0, 0.0, 0.0]])    # 25프레임: 칸이 +Z 로 늘고 구멍이 ±X, 줄1이 위 줄
FR23 = s23.recv("25프레임", R_F23, {"h1": (RV23[0], "p2"), "h2": (RV23[1], "p2"), "h9": (RV23[2], "p2"), "h10": (RV23[3], "p2")}, joinOrder=2, hostPose=True)
A.steps[22].cam = (-1.56, 0.89, False, None, None, None); A.steps[22].camSrc = "eye"   # 책 23 구도 — −X 쪽에서 위로 본다(읽기 표 '방향')

# ── 24 ── 교재 66쪽 24 (새 창고 2: 2단블록 둘이 위로 돌기를 세우고, 검은 25프레임 둘이 끝끼리 이어진다 — 왼쪽 판 칸5 줄1·2 와 오른쪽 판 칸1 줄1·2 가 블록 돌기 둘씩을 받는다. 링 4)
s24 = SKEL[23]; s24.kw.pop("noPart", None)
s24.kw["hideMade"] = {str(_n): "1~23번 조립(몸, 창고 1)" for _n in range(1, 24)}
s24.note = "[교재 24] 2단블록 둘의 돌기를 위로 세우고, 검은 25프레임 둘을 끝끼리 맞대어 얹어요. 왼쪽 판 오른쪽 끝 두 줄과 오른쪽 판 왼쪽 끝 두 줄의 구멍이 블록 돌기 넷에 끼워져요."
R_BLK24 = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, -1.0, 0.0]])    # 블록 돌기면(+z)이 위(+Y), 돌기 p3→p4 가 +X(왼쪽 판 → 오른쪽 판)
BL24A = s24.place("2단블록", R_BLK24, (0, 10, 0))
BL24B = s24.place_next("2단블록", R_BLK24, "h1", BL24A, "h1", (0, 0, PITCH))      # 줄2 쪽 블록: 줄 간격 한 칸 옆
FL24 = s24.recv("25프레임", np.eye(3), {"h9": (BL24A, "p3"), "h10": (BL24B, "p3")}, joinOrder=1)
FR24 = s24.recv("25프레임", np.eye(3), {"h1": (BL24A, "p4"), "h2": (BL24B, "p4")}, joinOrder=1)
A.steps[23].cam = (0.47, 0.74, False, None, None, None); A.steps[23].camSrc = "eye"   # 책 24 구도(읽기 표 '방향')

# ── 25 ── 교재 66쪽 25 (24번 띠(창고 2)를 몸(창고 1)에 합친다 — 띠 양끝 윗줄 구멍(링 2)이 두 모터 +x 쪽 아래 옆돌기에 끼워진다: 띠 칸1 ← 둘째 유닛 모터, 칸10 ← 첫째 유닛 모터. 블록 쪽이 모터 쪽)
s25 = SKEL[24]; s25.kw["madeNoPart"] = True
s25.note = "[교재 25] 24번 검은 띠를 몸 앞으로 가져와, 띠 양끝 윗줄 구멍을 두 모터 옆면 아래 돌기에 끼워요."
R_B25 = np.array([[0.0, 1.0, 0.0], [0.0, 0.0, -1.0], [-1.0, 0.0, 0.0]])   # 띠: 칸이 −Z 로 늘고(칸1 = 둘째 유닛 쪽), 구멍이 ±X, 윗줄이 줄1, 블록은 모터 쪽(−X)
_pv25 = np.array(FL24.p, float)
def _rot25b(q_): return Part(q_.n, R_B25 @ np.array(q_.R, float), R_B25 @ (np.array(q_.p, float) - _pv25) + _pv25, s25, {})
_sh25a = recv_shift(_rot25b(FL24), "h1", DC12, "p4")                                  # 띠 칸1 윗줄 구멍 ← 둘째 유닛 모터 아래 옆돌기(p4)
_sh25c = recv_shift(_rot25b(FR24), "h9", DC1, "p6")                                   # 띠 칸10 윗줄 구멍 ← 첫째 유닛 모터 아래 옆돌기(p6): 같은 양이어야 둘이 동시에 맞는다
assert np.allclose(_sh25a, _sh25c, atol=1.0), (_sh25a, _sh25c)
G25 = A.group("띠(24번, 창고 2)", [BL24A, BL24B, FL24, FR24])
class _Marks25(dict):   # 옮긴 직후 띠 판의 안내점을 결합 규칙으로 계산한다(join_marks — 손 좌표 없음)
    def __contains__(self, k): return k in (id(FL24), id(FR24))
    def __getitem__(self, k): return join_marks(FL24 if k == id(FL24) else FR24, [DC1, DC12])
s25.move_made(G25, R_B25, pivot=_pv25, shift=tuple(float(v) for v in _sh25a), dir=[1, 0, 0], group="25번 띠", marks=_Marks25(), recv=(FL24, FR24))   # 몸 +x 바깥에서 가져와 모터 옆돌기에 끼움 — 책 25 화살표 2개(꼬리 = 띠 끝 구멍, 촉 = 모터 돌기)
A.steps[24].cam = (1.18, 1.16, False, None, None, None); A.steps[24].camSrc = "eye"   # 책 25 구도 — +X 쪽(모터 옆돌기 면)에서 본다(읽기 표 '방향')

# ── 26 ── 교재 64쪽 26 (새 창고 2: 팔 둘 — 팔마다 서 있는 135도 프레임 둘이 마주 서고 그 사이에 3단블록 둘: 곧은 쪽 끝 가까이(h9·h7)와 꺾인 쪽(h3·h1)에 블록 바깥 돌기 둘(구멍 둘 건너)씩이 위·아래 프레임 구멍에 든다. 링 팔마다 8)
s26 = SKEL[25]; s26.kw.pop("noPart", None)
s26.kw["hideMade"] = {str(_n): "1~25번 조립(몸, 창고 1)" for _n in range(1, 26)}
s26.note = "[교재 26] 135도 프레임 둘을 마주 세우고 그 사이에 3단블록 둘을 끼워 팔을 만들어요. 블록 하나는 곧은 쪽 끝, 하나는 꺾인 쪽에서 돌기 둘(구멍 둘 건너)씩 위·아래 프레임 구멍에 들어가요. 같은 팔을 둘 만들어요."
R_W26 = np.array([[-1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, 1.0, 0.0]])   # 프레임이 서서 구멍 축이 ±Z, 곧은 쪽(h4~h9)이 위 가로로 자유 끝(h9)이 왼쪽(−X), 꺾인 쪽(h1~h3)이 오른쪽 아래(+X·−Y)로
R_B26b = np.array([[0.7071068, 0.7071068, 0.0], [-0.7071068, 0.7071068, 0.0], [0.0, 0.0, 1.0]])   # 꺾인 쪽 블록: 꺾인 팔 방향(오른쪽 아래 45°)으로 돌림
R_B26c = R_B26b @ np.diag([-1.0, 1.0, -1.0])   # 같은 블록을 구멍 축(블록 y)으로 180° 돌려, 블록 h3 가 꺾임 모서리(프레임 h4) 쪽에 오고 h1 이 안쪽 끝이 되게 한다(27번 책: h3 볼트가 판 칸1 = 모서리 쪽)
def _arm26(first, off):
    if first: F_b = s26.place("135도 프레임", R_W26, (0, float(partlib.get("135도 프레임")["size"][2]) / 2, 0))
    else: F_b = s26.place_next("135도 프레임", R_W26, "h1", ARM26[0][0], "h1", off)    # 둘째 팔: 첫째 팔에서 떨어진 작업 자리(결합 아님)
    B1 = s26.attach("3단블록", np.eye(3), {"p8": (F_b, "h9"), "p7": (F_b, "h7")}, joinOrder=1)
    B2 = s26.attach("3단블록", R_B26c, {"p5": (F_b, "h1"), "p3": (F_b, "h3")}, joinOrder=1)
    F_f = s26.recv("135도 프레임", R_W26, {"h9": (B1, "p5"), "h7": (B1, "p3"), "h3": (B2, "p7"), "h1": (B2, "p8")}, joinOrder=2)
    return (F_b, B1, B2, F_f)
ARM26 = [_arm26(True, None)]
ARM26.append(_arm26(False, (9 * PITCH, 0, -5 * PITCH)))
A.steps[25].cam = (0.48, 1.02, False, None, None, None); A.steps[25].camSrc = "eye"   # 책 26 구도(읽기 표 '방향')

# ── 27 ── 교재 65쪽 27 (리벳 2 + 12볼트 + 너트: 26번 팔 하나를 세로축으로 180° 돌려(곧은 쪽 끝이 오른쪽, 꺾인 쪽이 왼쪽 아래) 놓고, 3단블록 위 구멍 둘(h2·h1)에 리벳을 꽂아 그 위에 흰 59프레임을 얹는다 — 판 줄3 칸2·3. 판 칸1 줄3 ↔ 블록 h3 은 12볼트가 지나 아래 너트로 조인다. 링: 초록 2 + 노랑 1)
s27 = SKEL[26]; s27.kw.pop("noPart", None)
s27.kw["hideMade"] = {str(_n): "1~25번 조립(몸, 창고 1)" for _n in range(1, 26)}
s27.note = "[교재 27] 26번 팔 하나를 돌려 놓고, 3단블록 위 구멍 둘에 주황 리벳을 꽂아 흰 59프레임을 얹어요. 12볼트를 판 맨 왼쪽 구멍으로 넣어 블록 구멍을 지나 아래 너트로 조여요."
G27a = A.group("팔 1(26번)", list(ARM26[0]))
_c45 = float(np.sqrt(0.5))
R_Z45 = np.array([[_c45, -_c45, 0.0], [_c45, _c45, 0.0], [0.0, 0.0, 1.0]])   # 세로 방향 +45°: 꺾인 다리(블록 쪽)가 수평이 되어 판 아래에 눕고 곧은 다리가 바깥 아래로 내려온다(책 27·28)
s27.move_made(G27a, R_Z45, pivot=G27a.center(), dir=[0, 1, 0], hover=0.01, group="팔 1 돌리기", noGuide=True)   # 책 27번에는 이 돌림의 화살표가 없다 — 이 이동에만 noGuide
BLK27 = ARM26[0][2]   # 꺾인 쪽 3단블록(h3·h1 이 꺾인 다리 끝) — 판이 이 블록 위에 앉는다
RV27 = [s27.attach("리벳", np.eye(3), {"p1": (BLK27, _h)}, rivet=True, hostPose=True, joinOrder=1) for _h in ("h1", "h2")]
PL27 = s27.recv("59프레임", np.eye(3), {"h13": (RV27[0], "p2"), "h8": (RV27[1], "p2")}, joinOrder=2, hostPose=True)   # 판 줄3: 칸3 ← 블록 h1, 칸2 ← 블록 h2(돌린 팔은 h3 가 왼쪽)
BO27 = s27.attach("12볼트", np.eye(3), {"p1": (PL27, "h3")}, joinOrder=3)
NU27 = s27.attach("너트", np.eye(3), {"p1": (BLK27, "h3")}, hostPose=True, joinOrder=3)
BO27.extra["pegDepth"] = BO27.conn["pegs"][0]["len"]   # 볼트는 끝까지 꿰인다
A.steps[26].cam = (-0.59, 0.90, False, None, None, None); A.steps[26].camSrc = "eye"   # 책 27 구도(읽기 표 '방향')
# ── 28 ── 교재 65쪽 28 (리벳 2 + 12볼트 + 너트: 반대쪽 팔 둘째(26번)의 3단블록 위 구멍 둘(h1·h2)에 리벳을 꽂고, 27번의 판(+팔 1)을 내려 판 줄3 칸7·8 을 받게 한다. 판 칸9 줄3 ↔ 블록 h3 은 12볼트·너트. 링: 초록 2 + 노랑 1)
s28 = SKEL[27]; s28.kw.pop("noPart", None)
s28.kw["hideMade"] = {str(_n): "1~25번 조립(몸, 창고 1)" for _n in range(1, 26)}
s28.note = "[교재 28] 반대쪽 팔의 3단블록 위 구멍 둘에 주황 리벳을 꽂고, 판(왼쪽 팔이 달린 것)의 오른쪽 끝 구멍을 끼워요. 12볼트를 판 맨 오른쪽 구멍으로 넣어 아래 너트로 조여요."
G28b = A.group("팔 2(26번)", list(ARM26[1]))
R_ARM28 = R_Z45.T @ R_Y180   # 팔 2: 세로축 180° 뒤 −45° — 꺾인 다리가 안쪽(왼쪽)으로 수평, 곧은 다리가 오른쪽 바깥 아래(책 28)
s28.move_made(G28b, R_ARM28, pivot=G28b.center(), dir=[0, 1, 0], hover=0.01, group="팔 2 돌리기", noGuide=True)   # 책 28번에는 이 돌림의 화살표가 없다 — 이 이동에만 noGuide
BLK28 = ARM26[1][2]   # 꺾인 쪽 3단블록
RV28 = [s28.attach("리벳", np.eye(3), {"p1": (BLK28, _h)}, rivet=True, hostPose=True, joinOrder=1) for _h in ("h1", "h2")]
G28 = A.group("판+팔 1(27번)", [PL27, *RV27, BO27, NU27, *ARM26[0]])
_r28 = np.array(PL27.p, float) - np.array(BLK27.p, float)                              # 27번에서 판이 팔 1 블록 위에 앉은 자리(결합 결과) — 팔 2 는 좌우 대칭이라 x 만 뒤집어 같은 앉음새를 쓴다
_sh28 = (np.array(BLK28.p, float) + _r28 * np.array([-1.0, 1.0, 1.0])) - np.array(PL27.p, float)
assert np.allclose(_sh28, recv_shift(PL27, "h33", RV28[0], "p2"), atol=2.0)           # 판 칸7 줄3 구멍이 리벳 p2 를 받는 결합 계산과 같아야 한다(앉음새 차 2mm 이내)
class _Marks28(dict):   # 옮긴 직후 판의 안내점을 결합 규칙으로 계산한다(join_marks — 손 좌표 없음)
    def __contains__(self, k): return k == id(PL27)
    def __getitem__(self, k): return join_marks(PL27, RV28)
s28.move_made(G28, np.eye(3), pivot=np.zeros(3), shift=tuple(float(v) for v in _sh28), dir=[0, 1, 0], group="28번 판 내리기", marks=_Marks28(), recv=(PL27,))   # 위에서 내려와 끼움 — 책 28 화살표(꼬리 = 판 구멍, 촉 = 리벳)
BO28 = s28.attach("12볼트", np.eye(3), {"p1": (PL27, "h43")}, hostPose=True, joinOrder=3)
NU28 = s28.attach("너트", np.eye(3), {"p1": (BLK28, "h3")}, joinOrder=3)
BO28.extra["pegDepth"] = BO28.conn["pegs"][0]["len"]   # 볼트는 끝까지 꿰인다
A.steps[27].cam = (-0.32, 0.94, False, None, None, None); A.steps[27].camSrc = "eye"   # 책 28 구도(읽기 표 '방향')
# ── 29 ── 교재 66쪽 29 (28번 판+팔 조립(창고 2)을 몸(창고 1) 위에 얹는다 — 판 네 구석 구멍(칸1·9 × 줄1·5, 링 4)이 두 유닛 위 블록의 윗 돌기 p2 네 개(x ±40, z 7.5·47.5)에 든다)
s29 = SKEL[28]; s29.kw["madeNoPart"] = True
s29.note = "[교재 29] 28번에서 만든 판+팔을 몸 위로 가져와, 판 네 구석 구멍을 두 유닛 위 블록의 윗 돌기 네 개에 끼워요."
def _blk_top29(sx, zhi):   # 위 블록(10·21번 2단블록 중 칸1·9 의 윗쪽 둘) 가운데 x 부호·z 크기로 윗 돌기(p2) 찾기
    c_ = [q for q in A.parts if q.n == "2단블록" and q.step.index in (10, 21) and float(q.world("peg", next(g for g in q.conn["pegs"] if g["id"] == "p2"))["pos"][1]) > 10]
    c_ = [q for q in c_ if (float(q.p[0]) > 0) == (sx > 0)]; c_.sort(key=lambda q: float(q.p[2]))
    return c_[-1 if zhi else 0]
TOP29 = {"h1": _blk_top29(-1, False), "h5": _blk_top29(-1, True), "h41": _blk_top29(1, False), "h45": _blk_top29(1, True)}   # 판 구석(칸1 줄1·줄5, 칸9 줄1·줄5)
_sh29 = recv_shift(PL27, "h1", TOP29["h1"], "p2")
for _h, _b in TOP29.items(): assert np.allclose(_sh29, recv_shift(PL27, _h, _b, "p2"), atol=1.0), (_h, _sh29)
G29 = A.group("판+팔(26~28번)", [q for q in A.parts if 26 <= q.step.index <= 28])
class _Marks29(dict):
    def __contains__(self, k): return k == id(PL27)
    def __getitem__(self, k): return join_marks(PL27, list(TOP29.values()))
s29.move_made(G29, np.eye(3), pivot=np.zeros(3), shift=tuple(float(v) for v in _sh29), dir=[0, 1, 0], group="29번 판+팔", marks=_Marks29(), recv=(PL27,))   # 위에서 내려와 끼움 — 책 29 화살표(꼬리 = 판 구석 구멍, 촉 = 블록 돌기)
A.steps[28].cam = (0.73, 0.78, False, None, None, None); A.steps[28].camSrc = "eye"   # 책 29 구도(읽기 표 '방향')
# ── 30 ── 교재 66쪽 30 (새 창고 2: 리벳 6 — 검은 29프레임 둘(누워 긴 쪽이 판 줄 방향) 맨 끝 칸에 리벳 둘 + 4칸 뒤 하나씩 꽂고, 그 위에 검은 515프레임(15칸×5줄)을 얹는다: 판 왼쪽 끝 칸1·2 줄1 + 칸1 줄5, 오른쪽 끝 칸14·15 줄1 + 칸15 줄5. 링 6)
s30 = SKEL[29]; s30.kw.pop("noPart", None)
s30.kw["hideMade"] = {str(_n): "1~29번 조립(몸, 창고 1)" for _n in range(1, 30)}
s30.note = "[교재 30] 검은 29프레임 둘을 눕혀 놓고 구멍 세 개씩에 주황 리벳을 꽂아, 그 위에 큰 검은 판(515프레임)의 양 끝 구멍 여섯 개를 끼워요."
R_S30 = np.array([[0.0, 0.0, -1.0], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0]])   # 29프레임: 긴 쪽이 +Z(판 줄 방향), 구멍이 위, 모델 줄 z 는 −X
S30A = s30.place("29프레임", R_S30, (0, float(partlib.get("29프레임")["size"][1]) / 2, 0))
S30B = s30.place_next("29프레임", R_S30, "h2", S30A, "h2", (13 * PITCH, 0, 0))     # 오른쪽 끝(칸14·15) 아래 프레임: 판 칸 간격 13 만큼 옆(결합 전 작업 자리)
RV30A = [s30.attach("리벳", np.eye(3), {"p1": (S30A, _h)}, rivet=True, joinOrder=1) for _h in ("h2", "h1", "h10")]
RV30B = [s30.attach("리벳", np.eye(3), {"p1": (S30B, _h)}, rivet=True, joinOrder=1) for _h in ("h2", "h1", "h9")]
PL30 = s30.recv("515프레임", np.eye(3), {"h1": (RV30A[0], "p2"), "h2": (RV30A[1], "p2"), "h61": (RV30A[2], "p2"), "h14": (RV30B[0], "p2"), "h15": (RV30B[1], "p2"), "h75": (RV30B[2], "p2")}, joinOrder=2)
A.steps[29].cam = (-0.67, 0.92, False, None, None, None); A.steps[29].camSrc = "eye"   # 책 30 구도(읽기 표 '방향')

# ── 31 ── 교재 66쪽 31 (리벳 6: 30번 조립의 29프레임 둘이 판 밖으로 튀어나온 턱(칸6~9)에 리벳을 꽂고(프레임마다 칸6 하나 + 칸9 이웃 둘), 그 위에 두 번째 검은 515프레임을 얹는다 — 새 판 칸1 줄1 + 칸1·2 줄4 / 칸15 줄1 + 칸14·15 줄4. 링 6)
s31 = SKEL[30]; s31.kw.pop("noPart", None)
s31.kw["hideMade"] = {str(_n): "1~29번 조립(몸, 창고 1)" for _n in range(1, 30)}
s31.note = "[교재 31] 30번 조립(큰 검은 판 + 아래 29프레임 둘)의 프레임 턱 구멍마다 주황 리벳을 꽂고(프레임마다 3개), 그 위에 두 번째 큰 검은 판(515프레임)의 양 끝 구멍 여섯 개를 끼워요."
RV31A = [s31.attach("리벳", np.eye(3), {"p1": (S30A, _h)}, rivet=True, joinOrder=1) for _h in ("h12", "h18", "h17")]
RV31B = [s31.attach("리벳", np.eye(3), {"p1": (S30B, _h)}, rivet=True, joinOrder=1) for _h in ("h11", "h18", "h17")]
PL31 = s31.recv("515프레임", np.eye(3), {"h1": (RV31A[0], "p2"), "h46": (RV31A[1], "p2"), "h47": (RV31A[2], "p2"), "h15": (RV31B[0], "p2"), "h59": (RV31B[1], "p2"), "h60": (RV31B[2], "p2")}, joinOrder=2)
A.steps[30].cam = (-2.28, 0.84, False, None, None, None); A.steps[30].camSrc = "fit"   # 책 31 구도(31_axes.json, 리벳 12점 PnP 3.18px)

# ── 32 ── 교재 66쪽 32 (리벳 1 + 12볼트 2 + 너트 2: 31번 큰 판 조립(창고 2)을 몸(창고 1) 앞 팔 끝 3단블록(꺾인 쪽, x +84)에 단다 — 블록 가운데 구멍 h2 에 리벳을 꽂아 판 칸8 줄5 가 받고, 판 칸8 줄4·줄6(둘째 판 줄1)에 12볼트가 들어가 블록 h1·h3 아래에서 너트로 조인다. 링: 초록 1 + 노랑 2 (+ 너트 쪽 노랑 2))
s32 = SKEL[31]; s32.kw.pop("noPart", None)
s32.note = "[교재 32] 31번에서 만든 큰 검은 판 조립을 몸 앞 팔(꺾인 쪽) 끝 3단블록에 달아요. 블록 가운데 구멍에 주황 리벳을 꽂아 판 가운데 구멍이 받게 하고, 12볼트 둘을 판 구멍(리벳 위·아래)으로 넣어 블록 구멍을 지나 너트로 조여요."
B2_32 = ARM26[1][1]   # 앞 팔(x +84)의 곧은 다리 자유 끝 3단블록(책 32: 바깥 아래로 내려온 다리 끝, 구멍 h1 위·h2·h3 아래)
R_BL32 = np.array(B2_32.R, float)
RV32 = s32.attach("리벳", R_BL32, {"p1": (B2_32, "h2")}, rivet=True, hostPose=True, joinOrder=1)
G32 = A.group("큰 판 조립(30·31번)", [q for q in A.parts if q.step.index in (30, 31)])
_n32 = np.array(B2_32.world("hole", next(h for h in B2_32.conn["holes"] if h["id"] == "h2"))["dir"], float) * -1.0   # 구멍 입구가 보는 쪽 = 판이 다가오는 쪽
_d32 = np.array(B2_32.world("hole", next(h for h in B2_32.conn["holes"] if h["id"] == "h3"))["pos"], float) - np.array(B2_32.world("hole", next(h for h in B2_32.conn["holes"] if h["id"] == "h1"))["pos"], float); _d32 /= np.linalg.norm(_d32)   # 줄 방향: 줄4(h1)→줄6(h3)
_c32 = np.cross(_n32, _d32)   # 판 칸 방향(= 모델 판의 +x 가 가는 쪽: y×z = x 이므로 판 +y→법선, +z→줄 방향이면 x = n×d)
R_PL32 = np.column_stack([_c32, _n32, _d32])
assert abs(np.linalg.det(R_PL32) - 1) < 1e-6
_pv32 = np.array(PL30.hole("h68")["pos"], float)   # 판 칸8 줄5(첫 판 줄5) 구멍 — 리벳 p2 를 받는 구멍
_rel27 = np.array(PL27.world("hole", next(h for h in PL27.conn["holes"] if h["id"] == "h33"))["pos"], float) - np.array(RV28[0].world("peg", next(g_ for g_ in RV28[0].conn["pegs"] if g_["id"] == "p2"))["pos"], float)   # 27·28번에서 판이 리벳 p2 에 앉는 결합 결과(판 구멍 가운데 − 리벳 p2) — 같은 리벳·판이라 같은 앉음새
_L27 = np.array(BLK28.R, float).T @ _rel27   # 판이 리벳에 앉는 결합 결과를 블록 자기 좌표로(27·28번 3단블록 = 같은 부품)
_sh32 = np.array(RV32.world("peg", next(g_ for g_ in RV32.conn["pegs"] if g_["id"] == "p2"))["pos"], float) + R_BL32 @ _L27 - _pv32
assert np.allclose(_sh32, recv_shift(PL30, "h68", RV32, "p2"), atol=1.5)
class _Marks32(dict):
    def __contains__(self, k): return k == id(PL30)
    def __getitem__(self, k): return join_marks(PL30, [RV32])
s32.move_made(G32, R_PL32, pivot=_pv32, shift=tuple(float(v) for v in _sh32), dir=[float(v) for v in _n32], group="32번 큰 판", marks=_Marks32(), recv=(PL30,))   # 책 32 화살표(꼬리 = 판 구멍, 촉 = 리벳)
BO32 = [s32.attach("12볼트", R_BL32, {"p1": (_pl, _h)}, hostPose=True, joinOrder=3) for _pl, _h in ((PL30, "h53"), (PL31, "h8"))]
NU32 = [s32.attach("너트", R_BL32, {"p1": (B2_32, _h)}, hostPose=True, joinOrder=3) for _h in ("h1", "h3")]
for _b in BO32: _b.extra["pegDepth"] = _b.conn["pegs"][0]["len"]   # 볼트는 끝까지 꿰인다
A.steps[31].cam = (0.22, 1.19, False, None, None, None); A.steps[31].camSrc = "fit"   # 책 32 구도(32_axes.json, 확인 뒤 고친다)

# ── 33 ── 교재 66쪽 33 (새 창고 2: 리벳 4 + 8볼트 2 + 너트 2 — 빨간 17프레임 둘을 눕혀(긴 쪽 = z) 막대마다 구멍 5·7 에 리벳을 꽂고, 위에 검은 39프레임(9칸×3줄)을 얹는다: 판 칸1 줄1·3 / 칸9 줄1·3 이 리벳 p2 를 받고, 판 칸1·칸9 줄2 에 8볼트가 막대 구멍 6 을 지나 아래 너트로 조인다. 링: 초록 4 + 노랑 2)
s33 = SKEL[32]; s33.kw.pop("noPart", None)
s33.kw["hideMade"] = {str(_n): "1~32번 조립(몸, 창고 1)" for _n in range(1, 33)}
s33.note = "[교재 33] 빨간 17프레임 둘을 눕혀 놓고 구멍 둘씩에 주황 리벳을 꽂아, 그 위에 검은 39프레임의 양 끝 구멍 여섯 개(리벳 넷 + 8볼트 둘 자리)를 끼워요. 8볼트는 판 가운데 줄 구멍에서 막대 구멍을 지나 아래 너트로 조여요."
S33A = s33.place("17프레임", R_S30, (0, float(partlib.get("17프레임")["size"][1]) / 2, 0))
S33B = s33.place_next("17프레임", R_S30, "h2", S33A, "h2", (8 * PITCH, 0, 0))     # 판 칸9 쪽 막대: 판 칸 간격 8 만큼 옆(결합 전 작업 자리)
RV33A = [s33.attach("리벳", np.eye(3), {"p1": (S33A, _h)}, rivet=True, joinOrder=1) for _h in ("h5", "h7")]
RV33B = [s33.attach("리벳", np.eye(3), {"p1": (S33B, _h)}, rivet=True, joinOrder=1) for _h in ("h5", "h7")]
PL33 = s33.recv("39프레임", np.eye(3), {"h1": (RV33A[0], "p2"), "h3": (RV33A[1], "p2"), "h25": (RV33B[0], "p2"), "h27": (RV33B[1], "p2")}, joinOrder=2)
BO33 = [s33.attach("8볼트", np.eye(3), {"p1": (PL33, _h)}, joinOrder=3) for _h in ("h2", "h26")]
NU33 = [s33.attach("너트", np.eye(3), {"p1": (_b, "h6")}, joinOrder=3) for _b in (S33A, S33B)]
for _b in BO33: _b.extra["pegDepth"] = _b.conn["pegs"][0]["len"]   # 볼트는 끝까지 꿰인다
A.steps[32].cam = (-0.72, 0.89, False, None, None, None); A.steps[32].camSrc = "fit"   # 책 33 구도(33_axes.json, 막대 구멍 7점 PnP 2.37px)

# ── 34 ── 교재 66쪽 34 (리벳 4 + 8볼트 2 + 너트 2: 33번 조립 위로 큰 검은 판(713프레임, 13칸×7줄)이 내려온다 — 빨간 17프레임 막대마다 판 밖으로 튀어나온 끝 구멍 1·4 에 리벳을 꽂고(막대 구멍 2 는 비움), 판 칸3·칸11 줄4·줄7 이 리벳 p2 를 받고, 칸3·칸11 줄6 에 8볼트가 막대 구멍 3 을 지나 아래 너트로 조인다. 링: 초록 4 + 노랑 2)
s34 = SKEL[33]; s34.kw.pop("noPart", None)
s34.kw["hideMade"] = {str(_n): "1~32번 조립(몸, 창고 1)" for _n in range(1, 33)}
s34.note = "[교재 34] 33번 조립(작은 검은 판 + 빨간 막대 둘) 위로 큰 검은 판(713프레임)을 얹어요. 빨간 막대 끝 구멍 1·4 에 주황 리벳을 꽂아 큰 판이 받게 하고, 8볼트를 큰 판 구멍에서 막대 구멍 3 을 지나 아래 너트로 조여요."
RV34A = [s34.attach("리벳", np.eye(3), {"p1": (S33A, _h)}, rivet=True, joinOrder=1) for _h in ("h1", "h4")]
RV34B = [s34.attach("리벳", np.eye(3), {"p1": (S33B, _h)}, rivet=True, joinOrder=1) for _h in ("h1", "h4")]
PL34 = s34.recv("713프레임", np.eye(3), {"h42": (RV34A[0], "p2"), "h81": (RV34A[1], "p2"), "h50": (RV34B[0], "p2"), "h89": (RV34B[1], "p2")}, joinOrder=2)   # 칸3 줄4·7 / 칸11 줄4·7 (작은 판 끝에 큰 판 줄7 이 맞닿는다)
BO34 = [s34.attach("8볼트", np.eye(3), {"p1": (PL34, _h)}, joinOrder=3) for _h in ("h68", "h76")]
NU34 = [s34.attach("너트", np.eye(3), {"p1": (_b, "h3")}, joinOrder=3) for _b in (S33A, S33B)]
for _b in BO34: _b.extra["pegDepth"] = _b.conn["pegs"][0]["len"]   # 볼트는 끝까지 꿰인다
A.steps[33].cam = (-0.71, 0.98, False, None, None, None); A.steps[33].camSrc = "fit"   # 책 34 구도(34_axes.json, 막대·판 점 9개 PnP)

# ── 35 ── 교재 66쪽 35 (리벳 4 + 8볼트 1 + 너트 1: 34번 큰 판 줄1·2(책에서 가까운 쪽 가장자리) 양 끝 칸1·13 에 리벳을 꽂고, 그 위에 회색 315프레임(15칸×3줄)이 내려온다 — 회색 판 칸2·14 줄2·3(리벳 넷)이 리벳 p2 를 받고 줄1 은 큰 판 앞으로 한 줄 튀어나온다. 8볼트는 회색 판 칸8 줄2 에서 큰 판 칸7 줄1 구멍을 지나 아래 너트. 링: 초록 4 + 노랑 2)
s35 = SKEL[34]; s35.kw.pop("noPart", None)
s35.kw["hideMade"] = {str(_n): "1~32번 조립(몸, 창고 1)" for _n in range(1, 33)}
s35.note = "[교재 35] 34번 조립(큰 검은 판 위에 작은 판·막대) 위로 회색 315프레임을 얹어요. 큰 판 양 끝 가장자리 두 줄 구멍에 주황 리벳을 꽂아 회색 판이 받게 하고, 8볼트를 회색 판 가운데 구멍에서 큰 판 구멍을 지나 아래 너트로 조여요."
RV35 = [s35.attach("리벳", np.eye(3), {"p1": (PL34, _h)}, rivet=True, joinOrder=1) for _h in ("h1", "h14", "h13", "h26")]
PL35 = s35.recv("315프레임", np.eye(3), {"h5": (RV35[0], "p2"), "h6": (RV35[1], "p2"), "h41": (RV35[2], "p2"), "h42": (RV35[3], "p2")}, joinOrder=2)   # 회색 판 칸2·14 줄2·3 (줄1 은 큰 판 밖으로 튀어나옴)
BO35 = s35.attach("8볼트", np.eye(3), {"p1": (PL35, "h23")}, joinOrder=3)
NU35 = s35.attach("너트", np.eye(3), {"p1": (PL34, "h7")}, joinOrder=3)
BO35.extra["pegDepth"] = BO35.conn["pegs"][0]["len"]   # 볼트는 끝까지 꿰인다
A.steps[34].cam = (-2.80, 0.82, False, None, None, None); A.steps[34].camSrc = "fit"   # 책 35 구도(35_axes.json, 리벳 고리 6점 PnP 1.68px — 34번과 반대쪽에서 봄)

# ── 36 ── 교재 66쪽 36 (리벳 2 + 12볼트 1 + 너트 1: 35번까지 만든 삽 조립(창고 2, 33~35번)을 몸(창고 1) 왼쪽(x −84) 팔 끝 3단블록(꺾인 쪽)에 단다 — 블록 위·아래 구멍 h1·h3 에 리벳을 꽂아 판 구멍 둘(39프레임 칸5 줄1 / 큰 판 칸7 줄6)이 받고, 블록 가운데 h2 와 큰 판 칸7 줄7 을 12볼트가 지나 아래 너트로 조인다. 링: 초록 2 + 노랑 1)
s36 = SKEL[35]; s36.kw.pop("noPart", None)
s36.note = "[교재 36] 33~35번에서 만든 삽(작은 판·큰 판·회색 띠)을 몸 왼쪽 팔 끝 3단블록에 달아요. 블록 위·아래 구멍에 주황 리벳을 꽂아 삽 판이 받게 하고, 12볼트를 판 구멍에서 블록 가운데 구멍을 지나 아래 너트로 조여요."
B2_36 = ARM26[0][1]   # 왼쪽 팔(x −84)의 곧은 다리 자유 끝 3단블록(책 36: 바깥 아래로 내려온 다리 끝, 구멍 h1 위·h2·h3 아래)
R_BL36 = np.array(B2_36.R, float)
RV36 = [s36.attach("리벳", R_BL36, {"p1": (B2_36, _h)}, rivet=True, hostPose=True, joinOrder=1) for _h in ("h1", "h3")]
G36 = A.group("삽 조립(33~35번)", [q for q in A.parts if q.step.index in (33, 34, 35)])
_hp36 = lambda h_: np.array(B2_36.world("hole", next(x_ for x_ in B2_36.conn["holes"] if x_["id"] == h_))["pos"], float)
_n36 = -np.array(B2_36.world("hole", next(x_ for x_ in B2_36.conn["holes"] if x_["id"] == "h2"))["dir"], float)   # 구멍 입구가 보는 쪽 = 판이 다가오는 쪽
_d36 = _hp36("h3") - _hp36("h1"); _d36 /= np.linalg.norm(_d36)                                              # 블록 긴 쪽: h1(위)→h3(아래)
R_SH36 = np.column_stack([-np.cross(_n36, -_d36), _n36, _d36])   # 삽 줄 번호(33~35번의 +z)가 블록 h1→h3 쪽으로 커지고(빨간 프레임·작은 판 = h3 쪽, 큰 판 줄6 = h1, 회색 판 = 몸에서 먼 쪽 — 사용자 2026-12-07 "뒤 삽이 위아래로 뒤집혔다", 책 36), 판 윗면(리벳 머리가 보이는 쪽)이 바깥을 본다
assert abs(np.linalg.det(R_SH36) - 1) < 1e-6
_pv36 = np.array(PL34.hole("h72")["pos"], float)   # 큰 판 칸7 줄6 — 위 리벳(h1) p2 를 받는 구멍(작은 판 줄1 이 아래 리벳 h3 을 받는다)
_sh36 = np.array(RV36[0].world("peg", next(g_ for g_ in RV36[0].conn["pegs"] if g_["id"] == "p2"))["pos"], float) + R_BL36 @ _L27 - _pv36   # 판이 리벳 p2 에 앉는 결합 결과(27·28번과 같은 앉음새)
assert np.allclose(_sh36, recv_shift(PL34, "h72", RV36[0], "p2"), atol=1.5)
class _Marks36(dict):
    def __contains__(self, k): return k in (id(PL34), id(PL33))
    def __getitem__(self, k): return join_marks(PL34 if k == id(PL34) else PL33, RV36)
s36.move_made(G36, R_SH36, pivot=_pv36, shift=tuple(float(v) for v in _sh36), dir=[float(v) for v in _n36], group="36번 삽", marks=_Marks36(), recv=(PL34, PL33))   # 책 36 화살표(꼬리 = 판 구멍, 촉 = 리벳)
BO36 = s36.attach("12볼트", R_BL36, {"p1": (PL34, "h85")}, hostPose=True, joinOrder=3)
NU36 = s36.attach("너트", R_BL36, {"p1": (B2_36, "h2")}, hostPose=True, joinOrder=3)
BO36.extra["pegDepth"] = BO36.conn["pegs"][0]["len"]   # 볼트는 끝까지 꿰인다
A.steps[35].cam = (-0.47, 1.03, False, None, None, None); A.steps[35].camSrc = "fit"   # 책 36 구도(36_axes.json, 몸 위 흰 59프레임 격자 45점 1.24px)

# ── 37 ── 교재 66쪽 37 (메인보드: 몸 위 흰 59프레임(27·28번 판) 가운데 줄(줄3)의 칸4·칸6 구멍 둘에 메인보드 아래 돌기 둘(간격 20)이 든다. 링: 초록 2. 리모컨은 3D 모델이 없고 67쪽 설명서를 따른다)
s37 = SKEL[36]; s37.kw.pop("noPart", None)
s37.note = "[교재 37] 몸 위 흰 판 가운데 줄 구멍 둘에 메인보드 아래 돌기 둘을 끼워요. 노란 버튼과 단자가 있는 면이 위예요."
R_MB37 = np.array([[0.0, 0.0, -1.0], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0]])   # 메인보드: 돌기 면(모델 −y)이 아래, 돌기 줄(모델 z)이 판 긴 쪽(−x, 뒤쪽)을 따라, 버튼 면(모델 +y)이 위 — 3핀 단자가 앞(+x, 경사판 쪽), 노란 버튼 줄이 뒤(책 37·완성 사진)
MB37 = s37.attach("메인보드", R_MB37, {"p1": (PL27, "h28"), "p2": (PL27, "h18")}, hostPose=True, dir=(0, 1, 0))   # 판 칸4 줄3 · 칸6 줄3
A.steps[36].cam = (0.40, 1.14, False, None, None, None); A.steps[36].camSrc = "fit"   # 책 37 구도(37_axes.json, 흰 59프레임 격자 45점 0.80px)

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
