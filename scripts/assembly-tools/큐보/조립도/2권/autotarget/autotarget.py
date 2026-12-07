# 큐보 2권 오토타깃(교재 69~78쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 33개 종류):
#   2단블록 12
#   3단블록 13
#   15프레임 4
#   17프레임 1
#   19프레임 3
#   115프레임 3
#   25프레임 2
#   27프레임 3
#   215프레임 2
#   35프레임 3
#   37프레임 4
#   39프레임 4
#   315프레임 4
#   59프레임 2
#   713프레임 1
#   리벳 47
#   부시 11
#   T축 7
#   축 2
#   2열브라켓 2
#   작은기어 3
#   큰기어 4
#   DC모터 1
#   메인보드 1
#   리모컨 1
#   고무밴드 2
#   중간바퀴 1
#   LED센서 1
#   IR센서 1
#   3P 케이블 2
#   너트 11
#   8볼트 7
#   12볼트 4
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, 'asmlib.py')) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys, copy
import math
import numpy as np
from asmlib import *

A = Asm("cubo-2-autotarget", "오토타깃", "교재 69~78쪽 · 오토타깃 (1~55단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": -2.34, "phi": 1.05},
        listNote="3P 케이블·리모컨은 3D 부품 모델이 없어 조립도에 그리지 않고, 고무밴드는 줄로 그린다(리모컨은 조립 단계에 안 나오는 부품)", guideMode="mates", qtyOverride={"리모컨": 0})   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = True   # 위치 잠금 기록은 매번 새로 계산한다(이름으로 잠그면 같은 자리에 겹쳐 놓인 다른 창고 부품이 호스트로 잡혀 번호를 지나며 옛 위치로 끌려갔다, 2026-10-18)   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("autotarget_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("autotarget_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)
# 쪽 표(2026-10-18 읽음): 69쪽 완성품·LIST·1~2 / 70쪽 3~8 / 71쪽 9~14 / 72쪽 15~20 / 73쪽 21~26 / 74쪽 27~32 / 75쪽 33~38 / 76쪽 39~44 / 77쪽 45~50 / 78쪽 51~55+완성
_PAGE = {}
for _p, _rg in ((69, range(1, 3)), (70, range(3, 9)), (71, range(9, 15)), (72, range(15, 21)), (73, range(21, 27)), (74, range(27, 33)), (75, range(33, 39)), (76, range(39, 45)), (77, range(45, 51)), (78, range(51, 56))):
    for _n in _rg: _PAGE[_n] = _p
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True) for _n in range(1, 56)]
for _k in range(1, 56): A.steps[_k - 1].cam = (-0.79, 0.95, False, None, None, None); A.steps[_k - 1].camSrc = "guess"

# 창고 계획(2026-10-18, 교재 69~78쪽을 보고 정함 — 번호판의 주황 번호 "N + M" 과 "새 세트가 앞 세트 없이 시작하는 번호"를 기준):
#   1~3번 215프레임 막대 조립(창고 1) / 4~11번 L자 팔·기어 조립(창고 2) / 12번 "3 + 11" 합침(창고 1) 12~16번 고무줄 총 완성(창고 1에 보관) / 17~19번 흰 판·713프레임 바닥(창고 2) / 20번 회색 판 둘(창고 3) / 21번 합침·22~25번 바닥에 판·DC모터·앞 벽(창고 2)
#   26~27번 브래킷 조립 둘(창고 3, 둘째 벌은 30번에 씀) / 28번 합침(창고 2) / 29번 기어·T축(창고 4) / 30~31번 둘째 브래킷에 기어(창고 3) / 32번 "28 + 31" 합침(창고 2) / 33번(창고 3) → 34번 합침(창고 2) / 35번(창고 3) → 36번 "34 + 35" 합침·37번 기둥(창고 2)
#   38번 IR센서 판(창고 3) → 39번 합침(창고 2)·40번 / 41번(창고 3) → 42번 합침(창고 2) / 43~44번 흰 막대·기어(창고 3) / 45~46번 블록·판(창고 4) / 47번 합침·48~49번(창고 3) / 50번 기둥에 합침·51번(창고 2) / 52번 바퀴 판(창고 3) → 53번 합침·54~55번 메인보드·LED(창고 2)
_SLOT_AT = {}
for _rg, _sl in ((range(1, 4), 1), (range(4, 6), 2), ((6,), 3), ((7,), 2), ((8,), 3), (range(9, 12), 2), (range(12, 17), 1), (range(17, 20), 2), ((20,), 3), (range(21, 26), 2), ((26, 27), 3), ((28,), 2), ((29,), 4), ((30, 31), 3), ((33,), 3), ((32,), 2), ((33,), 3), ((34,), 2), ((35,), 3), ((36,), 2), ((37,), 2), ((36, 37), 2), ((38,), 3),
                 ((39, 40), 2), ((41,), 3), ((42,), 2), ((43, 44), 3), ((45, 46), 4), ((47, 48, 49), 3), ((50, 51), 2), ((52,), 3), ((53, 54, 55), 2)):
    for _i in _rg: _SLOT_AT[_i] = _sl
for _i, _sl in _SLOT_AT.items(): A.steps[_i - 1].kw["slot"] = _sl
_HIST_AT = {36: "창고 3의 긴 판 조립(35번)을 가져와 창고 2의 34번 조립 가운데 블록 돌기에 꽂아요 — 번호표 '34 + 35'", 35: "📦 34번 합침 조립을 창고 2에 두고, 창고 3에서 긴 회색 판 위 블록 조립을 새로 시작", 33: "📦 28+31 합친 조립을 창고 2에 두고, 창고 3에서 검은 27프레임 위 3단블록 조립을 새로 시작", 4: "📦 1~3번 막대 조립을 창고 1에 두고, 창고 2에서 L자 팔 조립을 새로 시작", 6: "📦 L자 팔(4~5번)을 창고 2에 두고, 창고 3에서 축·기어 조립을 새로 시작", 7: "창고 3의 축 조립(6번)을 가져와 창고 2의 L자 팔에 꽂아요", 8: "📦 L자 팔을 창고 2에 두고, 창고 3에서 빨간 프레임 블록 조립을 새로 시작", 9: "창고 3의 빨간 프레임 블록 조립(8번)을 가져와 창고 2의 L자 팔에 얹어요", 12: "창고 2의 L자 팔(11번)을 가져와 창고 1의 막대 조립(3번)과 합쳐요 — 번호표 '3 + 11', 번호가 작은 창고 1 에서 합친다",
            17: "📦 고무줄 총(12~16번)을 창고 1에 두고, 창고 2에서 바닥 판 조립을 새로 시작", 20: "창고 3에서 회색 판 조립을 새로 시작", 21: "창고 3의 회색 판 조립(20번)을 가져와 창고 2의 바닥 판에 합쳐요",
            26: "창고 3에서 브래킷 조립 둘을 새로 시작(둘째 벌은 30번에 써요)", 28: "창고 3의 기어 브래킷(27번)을 가져와 창고 2의 바닥에 합쳐요 — 번호표 '28'", 29: "창고 4에서 기어·T축 조립을 새로 시작",
            30: "창고 4의 기어(29번)를 가져와 창고 3에 남은 둘째 브래킷(26번)에 달아요", 32: "창고 3의 31번 조립을 가져와 창고 2의 28번 조립에 합쳐요 — 번호표 '28 + 31'", 33: "창고 3에서 새 조립(27프레임·블록)을 시작",
            34: "창고 3의 33번 조립을 가져와 창고 2에 합쳐요", 35: "창고 3에서 315프레임 기둥 조립을 새로 시작", 36: "창고 3의 35번 조립을 가져와 창고 2의 34번 조립에 합쳐요 — 번호표 '34 + 35'",
            38: "창고 3에서 적외선 센서 판 조립을 새로 시작", 39: "창고 3의 38번 조립을 가져와 창고 2의 기둥에 합쳐요", 41: "창고 3에서 빨간 15프레임 블록 조립을 새로 시작", 42: "창고 3의 41번 조립을 가져와 창고 2에 합쳐요",
            43: "창고 3에서 흰 막대·블록 조립을 새로 시작", 45: "창고 4에서 블록 조립을 새로 시작", 47: "창고 4의 46번 조립을 가져와 창고 3의 44번 조립에 합쳐요", 50: "창고 3의 49번 조립을 가져와 창고 2의 기둥에 합쳐요 — 번호표 '50'",
            52: "창고 3에서 바퀴 판 조립을 새로 시작", 53: "창고 3의 52번 조립을 가져와 창고 2에 합쳐요"}
for _i, _h in _HIST_AT.items(): A.steps[_i - 1].kw["history"] = _h
import moves as mv
import hovercheck
import asmlib
import partlib
# ── 1 ── 교재 69쪽 1: 2단블록 둘. 오른쪽 블록의 끝 돌기(p2)가 왼쪽 블록의 구멍(h2)에 끼워져 T자.
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 2단블록 하나의 옆 구멍에 다른 2단블록의 끝 돌기를 끼워 T자로 이어요."
R_B1 = orient("2단블록", {"돌기면 +z": "위", "홀면 -y": "+Z"})
R_B1B = orient("2단블록", {"홀면 +y": "위", "돌기면 +x": "+Z"})
B1A = s1.place("2단블록", R_B1, (0.0, float(partlib.get("2단블록")["size"][2]) / 2, 0.0))   # 새 창고 첫 부품(원점, 아래 돌기 끝이 바닥)
B1B = s1.attach("2단블록", R_B1B, {"p2": (B1A, "h2")})
# ── 2 ── 교재 69쪽 2: 215프레임(막대) 먼 줄 칸1·2 에 3단블록, 먼 줄 칸14·15 에 T자 블록의 아래 돌기 둘, 가까운 줄 칸15 에 리벳(T자 오른쪽 블록 아래 구멍이 받음)
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 215프레임 막대 왼쪽 끝에 3단블록을 끼우고, 오른쪽 끝에 리벳을 꽂아 1번에서 만든 T자 블록을 얹어요."
STR2 = s2.place_by("215프레임", np.eye(3), {"h15": (B1A, "p5"), "h14": (B1A, "p6")})   # 막대 자리 = T자 블록 아래 돌기 둘이 칸14·15 줄1(책 링)
R_3B = orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"})
BL2 = s2.attach("3단블록", R_3B, {"p4": (STR2, "h1"), "p3": (STR2, "h2")})
RV2 = mv.rivets(s2, STR2, ["h30"])[0]
s2.move_made(A.group("T자 블록(1번)", [B1A, B1B]), np.eye(3), pivot=B1A.p.copy(), dir=[0, 1, 0], hover=mv.plate_hover(), group="mm2tblock", marks="auto")
# ── 3 ── 교재 69쪽 3: 새 리벳을 T자 오른쪽 블록 위 구멍에, 두 번째 215프레임을 3단블록 위 돌기 둘·T자 왼쪽 블록 위 돌기 둘·리벳 끝에 얹기
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 리벳 하나를 T자 블록 위 구멍에 꽂고, 두 번째 215프레임을 얹어 양 끝을 이어요."
RV3 = s3.attach("리벳", np.eye(3), {"p1": (B1B, "h1")}, rivet=True, joinOrder=1)
STR3 = s3.recv("215프레임", np.eye(3), {"h1": (BL2, "p6"), "h2": (BL2, "p7"), "h14": (B1A, "p3"), "h15": (B1A, "p4"), "h30": (RV3, "p2")}, joinOrder=2)
# ── 4 ── 교재 70쪽 4(새 창고 2): 뒤 3단블록(긴 쪽 Z, 구멍 면 -X, 돌기 위)의 구멍 1·3 에, 왼쪽 3단블록·오른쪽 2단블록의 끝 돌기 p1 을 -X 쪽에서 끼운다(링 2·화살표 2)
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 3단블록의 옆 구멍 첫째에는 3단블록을, 셋째에는 2단블록을 끝 돌기로 끼워요. 돌기는 모두 위를 향해요."
R_T4 = orient("3단블록", {"돌기면 +z": "위", "홀면 -y": "-X"})
T4 = s4.place("3단블록", R_T4, (0.0, float(partlib.get("3단블록")["size"][2]) / 2, 0.0))   # 새 창고 첫 부품(원점, 아래 돌기 끝이 바닥)
B4L = s4.attach("3단블록", orient("3단블록", {"돌기면 +x": "+X", "돌기면 +z": "위"}), {"p1": (T4, "h1")})   # 먼 쪽(-Z)
B4R = s4.attach("2단블록", orient("2단블록", {"돌기면 +x": "+X", "돌기면 +z": "위"}), {"p1": (T4, "h3")})   # 가까운 쪽(+Z)
A.steps[3].cam = (-0.72, 0.79, False, None, None, None); A.steps[3].camSrc = "fit"   # mkfit3d 04_axes.json
# ── 5 ── 교재 70쪽 5: 315프레임(긴 쪽 X)과 39프레임(긴 쪽 +Z)이 ㄱ자. 링 10개: 315 칸1 줄1·3(왼쪽 3단블록), 315 칸14 줄1·칸15 줄3 + 39 칸1·3 의 줄2·3(4번 블록 셋), 39 칸9 줄1·3(오른쪽 3단블록)
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 315프레임과 39프레임을 ㄱ자로 놓고, 4번에서 만든 블록 셋을 모서리에 얹어요. 315프레임 왼쪽 끝과 39프레임 끝에 3단블록을 하나씩 꽂아요."
STR5 = s5.place_by("315프레임", np.eye(3), {"h40": (B4L, "p8"), "h45": (B4R, "p6")})   # 판 자리 = 4번 블록 아래 돌기(책 링)
PL5 = s5.place_by("39프레임", Ry(-90), {"h2": (T4, "p8"), "h8": (T4, "p7"), "h3": (B4L, "p7"), "h9": (B4R, "p5")})
BL5 = s5.attach("3단블록", R_T4, {"p8": (STR5, "h1"), "p7": (STR5, "h3")})
BR5 = s5.attach("3단블록", orient("3단블록", {"돌기면 +x": "+X", "돌기면 +z": "위"}), {"p8": (PL5, "h27"), "p7": (PL5, "h25")})
for _q in (T4, B4L, BL5, BR5): _q.extra["skipMates"] = ["3단블록.p6"]   # 책 5번은 블록 가운데 돌기에 화살표를 그리지 않는다(바깥 돌기만, 링 10개)
_mk5 = {id(_q): [m for m in join_marks(_q, [STR5, PL5]) if not (_q in (T4, B4L) and np.linalg.norm((np.array(m) - _q.peg("p6")["pos"])[[0, 2]]) < 1)] for _q in (T4, B4L, B4R)}   # 안내점 = 판 구멍과의 결합에서 계산, 가운데 돌기는 뺀다(책)
s5.move_made(A.group("블록 셋(4번)", [T4, B4L, B4R]), np.eye(3), pivot=T4.p.copy(), dir=[0, 1, 0], hover=mv.plate_hover(), group="mm5cluster", marks=_mk5)
A.steps[4].cam = (-0.43, 0.75, False, None, None, None); A.steps[4].camSrc = "fit"   # axes_fit 05_axes.json
# ── 6 ── 교재 70쪽 6(새 창고 3): 세로 축에 아래에서 작은기어(먼저)·부시(나중)를 끼운다(링 2·화살표 1줄). 작은 그림: 부시 아래로 축 끝이 조금(부시 두께 절반) 나온다
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 축 아래쪽에서 작은기어를 끼우고, 그 아래에 부시를 끼워 고정해요."
_AXL, _BUH = float(partlib.get("축")["size"][1]), float(partlib.get("부시")["size"][1])
AX6 = s6.place("축", np.eye(3), (0.0, float(partlib.get("축")["size"][1]) / 2, 0.0))   # 새 창고 첫 부품(원점)
mv.slide_end(AX6, "+y", _AXL + _BUH * 1.5, end="+")   # 아래에 기어·부시가 들어갈 만큼 축을 올려 놓고 끼운 뒤 다시 내린다(바닥 위, A4)
G6 = s6.recv("작은기어", np.eye(3), {"h1": (AX6, "p1")}, dir=[0, -1, 0], joinOrder=1, thick=float(partlib.get("작은기어")["size"][1]))   # 축 아래 끝에 맞춰 놓인다
G6.extra["faceMarks"] = [list(m) for m in G6.extra["marks"]]   # 화살표 끝 = 기어 아랫면(옮기기 전 축 끝)
BU6 = mv.on_shaft(s6, "부시", AX6, "-y", against=G6, joinOrder=2)   # 기어 아랫면에 닿게, 좁은 쪽이 기어 쪽(G5)
mv.slide_end(AX6, "-y", 0.0, end="+")   # 축 아래 끝(바닥) = 부시 밖으로 부시 두께 절반(G21 길이 방향만 옮김)
for _q in (G6, BU6): _q.extra["marks"] = [rnd(AX6.p - np.array([0.0, _AXL / 2, 0.0]))]   # 안내점 = 옮긴 축의 아래 끝
A.steps[5].cam = (-0.43, 1.15, False, None, None, None); A.steps[5].camSrc = "fit"   # mkfit3d 06_axes.json
# ── 7 ── 교재 70쪽 7: 6번 축 조립이 315프레임 줄1 칸6(h16) 구멍 아래에서 올라오고(작은기어 윗면이 판 아랫면), 위에서 큰기어 가운데 구멍(h3)이 같은 축에 끼워진다(링 2: 큰기어 허브·판 h16)
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 6번에서 만든 축 조립을 315프레임 구멍에 아래에서 끼우고, 위로 나온 축에 큰기어를 끼워요."
_sh7 = s7.rest_shift(G6, "h1", STR5, "h16", (0, -1, 0))   # 작은기어 구멍이 판 h16 아래, 기어 몸통이 판 아랫면에 닿게(면 규칙)
_H7 = STR5.hole("h16"); _UPF7 = np.array([0.0, _H7["len"] / 2, 0.0])
_mk7 = {id(AX6): [rnd(_H7["pos"] - _UPF7)], id(G6): [], id(BU6): []}   # 안내점 = 판 h16 구멍 아랫면 입구(부품 DB 구멍 위치·길이에서 계산)
s7.move_made(A.group("축 조립(6번)", [AX6, G6, BU6]), np.eye(3), pivot=np.zeros(3), shift=tuple(_sh7), dir=[0, -1, 0], hover=float(partlib.get("축")["size"][1] + partlib.get("315프레임")["size"][2]), group="mm7axle", marks=_mk7)   # 띄움 = 축 길이 + 판 폭(축 위 끝이 판 가장자리 아래로 보이게)
BG7 = s7.recv("큰기어", np.eye(3), {"h3": (AX6, "p1")}, dir=[0, 1, 0], against=STR5)   # 같은 축에 위에서, 판 윗면에 닿게(G21). 안내점 = 축 위 끝
A.steps[6].cam = (-0.23, 0.66, False, None, None, None); A.steps[6].camSrc = "fit"   # axes_fit 07_axes.json
# ── 8 ── 교재 70쪽 8(새 창고 3): 가운데 3단블록(구멍 위·돌기 앞뒤)의 뒤 바깥 돌기 둘에 17프레임 구멍 3·5, 앞 바깥 돌기 둘에 15프레임 구멍 1·3. 왼쪽 3단블록(긴 쪽 Z)의 뒤 끝 돌기가 17프레임 구멍 1(링 5·화살표 5)
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 3단블록 뒤에 17프레임, 앞에 15프레임을 끼우고, 17프레임 첫째 구멍에는 또 하나의 3단블록 끝 돌기를 끼워요."
M8 = s8.place("3단블록", np.eye(3), (0.0, float(partlib.get("3단블록")["size"][1]) / 2, 0.0))   # 새 창고 첫 부품(원점, 바닥)
F17 = s8.recv("17프레임", Rx(90), {"h3": (M8, "p8"), "h5": (M8, "p7")}, joinOrder=1)
L8 = s8.attach("3단블록", orient("3단블록", {"돌기면 +x": "-Z", "홀면 +y": "위"}), {"p1": (F17, "h1")}, joinOrder=2)
F15 = s8.recv("15프레임", Rx(90), {"h1": (M8, "p5"), "h3": (M8, "p3")}, joinOrder=1)
F17.extra["skipMates"] = ["3단블록.p6"]; F15.extra["skipMates"] = ["3단블록.p4"]   # 책 8번은 블록 가운데 돌기에 화살표를 그리지 않는다(링 5)
A.steps[7].cam = (0.45, 1.02, False, None, None, None); A.steps[7].camSrc = "fit"   # mkfit3d 08_axes.json
# ── 9 ── 교재 71쪽 9: 8번 팔을 왼쪽 블록의 17프레임 쪽 끝 구멍(h3)이 315 줄1 칸11(h31) 위에 오게 돌려 얹고, T축을 판 아래에서 그 구멍들로 올린다(링 2·화살표 한 줄)
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 8번에서 만든 팔을 긴 판 위에 얹고, 판 아래에서 T축을 올려 팔의 블록 구멍까지 끼워요. 팔은 T축을 중심으로 돌아요."
_H11 = STR5.hole("h31")
_top9 = _H11["pos"] + np.array([0.0, _H11["len"] / 2, 0.0])   # 판 h31 구멍 윗면 입구
_pv9 = L8.hole("h3")["pos"]
_sh9 = _top9 + np.array([0.0, float(partlib.get("3단블록")["size"][1]) / 2, 0.0]) - _pv9   # 블록이 판 윗면에 닿는 높이
_mk9 = {id(M8): [], id(F17): [], id(F15): [], id(L8): [rnd(_top9)]}
s9.move_made(A.group("빨간 프레임 팔(8번)", [M8, F17, L8, F15]), Ry(-66.4), pivot=_pv9, shift=tuple(_sh9), dir=[0, 1, 0],
             hover=float(partlib.get("T축")["size"][1] + partlib.get("315프레임")["size"][1] + partlib.get("3단블록")["size"][1]), group="mm9arm", marks=_mk9)   # 방향 -66.4° = 책 9번 팔 점 13개에서 푼 값. 띄움 = T축 길이 + 판 두께 + 블록 높이
T9 = s9.attach("T축", np.eye(3), {"p1": (STR5, "h31")}, dir=[0, -1, 0])   # 머리(−y)가 판 아랫면, 위로 블록 구멍까지
T9.extra["headDown"] = True   # 책 9번: T축은 판 아래에서 올라와 접시 머리가 아래
A.steps[8].cam = (-0.32, 0.58, False, None, None, None); A.steps[8].camSrc = "fit"   # axes_fit 09_axes.json
# ── 10 ── 교재 71쪽 10: 위 315프레임과 39프레임을 아래 판과 같은 칸에 얹는다(링 12: 315 칸1 줄1·3, 칸6 줄1(축), 칸11 줄1(T축), 칸14 줄1, 칸15 줄3 / 39 칸1·3 의 줄2·3, 칸9 줄1·3)
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 위에 315프레임과 39프레임을 아래 판과 같은 모양으로 덮어요. 축과 T축이 315프레임 구멍을 지나요."
U315 = s10.recv("315프레임", np.eye(3), {"h1": (BL5, "p5"), "h3": (BL5, "p3"), "h40": (B4L, "p5"), "h45": (B4R, "p3"), "h16": (AX6, "p1"), "h31": (T9, "p1")}, against=B4L, skipMates=["3단블록.p4"])
U39 = s10.recv("39프레임", Ry(-90), {"h2": (T4, "p5"), "h8": (T4, "p3"), "h3": (B4L, "p3"), "h9": (B4R, "p4"), "h25": (BR5, "p3"), "h27": (BR5, "p5")}, skipMates=["3단블록.p4"])
U315.extra["faceMarks"] = [[m[0], rnd(U315.hole("h1")["pos"] + np.array([0.0, U315.hole("h1")["len"] / 2, 0.0]))[1], m[2]] for m in U315.extra["marks"]]   # 화살표 끝 = 떠 있는 자기 구멍(축·T축은 돌기 끝이 판 위로 길어 안내점과 구멍 면 높이가 다르다, G21)
# 띄움: auto_hover 는 옮겨 온 축(6번)을 만든 번호 자리에서 읽어 축 끝을 못 비킨다 → 지금 축 위 끝에서 계산(축 끝 위로 기어 두께 둘)
_axtop = float(AX6.p[1]) + float(partlib.get("축")["size"][1]) / 2; _gh = float(partlib.get("작은기어")["size"][1]); _pt = float(partlib.get("315프레임")["size"][1])
U315.extra["hover"] = round(_axtop - (float(U315.p[1]) - _pt / 2) + 2 * _gh, 1); U39.extra["hover"] = U315.extra["hover"] + 2 * _pt   # 책 10번: 39프레임이 315보다 조금 높다
# ── 11 ── 교재 71쪽 11: 축 위에서 작은기어 → 부시, T축 위에서 부시(링 4·화살표 2줄)
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 축 위쪽에 작은기어를 끼우고 부시로 고정해요. T축 위에도 부시를 끼워요."
G11 = s11.recv("작은기어", np.eye(3), {"h1": (AX6, "p1")}, dir=[0, 1, 0], against=U315, joinOrder=1)
G11.extra["hover"] = round(_axtop - (float(G11.p[1]) - _gh / 2) + 2 * _gh, 1)
BU11 = mv.on_shaft(s11, "부시", AX6, "+y", against=G11, joinOrder=2)
BU11T = mv.on_shaft(s11, "부시", T9, "+y", against=U315, joinOrder=1)
A.steps[9].cam = (-0.63, 0.79, False, None, None, None); A.steps[9].camSrc = "fit"   # axes_fit 10_axes.json
A.steps[10].cam = (-0.68, 0.84, False, None, None, None); A.steps[10].camSrc = "fit"   # mkfit3d 11_axes.json
A.steps[0].cam = (-0.56, 1.14, False, None, None, None); A.steps[0].camSrc = "fit"   # mkfit3d 01_axes.json
A.steps[1].cam = (-0.56, 0.66, False, None, None, None); A.steps[1].camSrc = "fit"   # axes_fit 02_axes.json
A.steps[2].cam = (-0.53, 0.69, False, None, None, None); A.steps[2].camSrc = "fit"   # axes_fit 03_axes.json
for _n in range(4, 56):   # 창고 1 이 아닌 뼈대 번호는 1~3번 조립을 숨긴다(A3)
    if A.steps[_n - 1].kw.get("slot") != 1: A.steps[_n - 1].kw["hideMade"] = {str(_i): "막대 조립(1~3번, 창고 1)" for _i in (1, 2, 3)}
for _n in range(6, 56):   # 창고 2 가 아닌 뒤 번호와 17번부터(이 몸은 12번에서 창고 1 로 합쳐진 뒤 17번부터 숨김)는 L자 팔(4~7번 부품)도 숨긴다(A3)
    if (A.steps[_n - 1].kw.get("slot") != 2 and _n not in range(12, 17)) or _n >= 17:   # 12~16번은 창고 1 에 합쳐진 몸이 보인다
        A.steps[_n - 1].kw.setdefault("hideMade", {}).update({str(_i): "L자 팔(4~11번, 창고 2)" for _i in (4, 5, 6, 7, 8, 9, 10, 11) if _i < _n})
for _n in range(17, 56):   # 13·15번에서 더한 부품도 같은 몸
    A.steps[_n - 1].kw.setdefault("hideMade", {}).update({"13": "고무줄 총(13번 빨간 프레임)", "15": "고무줄 총(15번 흰 프레임·리벳)"})
mv.auto_hover(A)   # 결합 전 띄움 거리 — 규칙으로 계산(손값 0)
mv.recenter_set(A, [1, 2, 3], slot=1)   # 창고 1 세트를 원점 가운데로(A4)
_d2 = mv.recenter_set(A, [4, 5, 7], slot=2, follow=(9, 10, 11))   # 창고 2 L자 팔 세트
for _q in (AX6, G6, BU6, M8, F17, L8, F15): _q.p = _q.p + _d2   # 옮겨 온 묶음(6·8번)의 지금 자리도 같은 만큼(만든 번호의 _base 는 그대로) — 안 하면 검사·뒤 번호가 가운데 맞추기 전 자리를 읽는다
# ── 12 ── 교재 71쪽 12 '3 + 11': 창고 1 의 215 막대 조립이 L자 팔 왼쪽 끝에 다가와 붙는다(책 화살표 꼬리 = 막대 돌기). 왼쪽 끝 3단블록 옆 구멍 h1·h3(책 링 2·화살표 2) ← T자 블록 +X 돌기(B1A p1, B1B p5), 가운데 h2 ← B1B p6 는 책에 화살표 없음.
#   두 몸을 같은 만큼 옮겨 6번 축 아래 끝이 바닥 위, 합친 몸이 원점 가운데가 되게 한다(G24·A4) — 숫자는 부품 상자에서 계산.
s12 = SKEL[11]; s12.kw["madeNoPart"] = True
s12.note = "[교재 12] 3번에서 만든 긴 막대의 T자 블록 돌기를, 11번에서 만든 ㄱ자 팔 왼쪽 끝 블록의 옆 구멍에 끼워 합쳐요."
_ROD = [_q for _q in A.parts if _q.step.index <= 3]; _ARM = [_q for _q in A.parts if 4 <= _q.step.index <= 11]
_j12 = recv_shift(BL5, "h1", B1A, "p1")   # 블록 구멍 h1 이 T자 블록 돌기를 받는 자리
_pts12 = np.array([_c for _q in _ROD for _c in asmlib._corners(_q)] + [_c + _j12 for _q in _ARM for _c in asmlib._corners(_q)])
_lo12, _hi12 = _pts12.min(axis=0), _pts12.max(axis=0)
_to12 = np.array([-(_lo12[0] + _hi12[0]) / 2, float(np.ceil(-_lo12[1])), -(_lo12[2] + _hi12[2]) / 2])
s12.move_made(A.group("ㄱ자 팔(11번)", _ARM), np.eye(3), pivot=np.zeros(3), shift=tuple(_j12 + _to12), noGuide=True, hover=0.01)
_mk12 = {id(_q): [] for _q in _ROD}
for _q, _pg, _h in ((B1A, "p1", "h1"), (B1B, "p5", "h3")):   # 안내점 = 팔 블록 구멍 입구(돌기 쪽 면)
    _hole12 = BL5.hole(_h); _mk12[id(_q)] = [rnd(_hole12["pos"] - _q.peg(_pg)["dir"] * _hole12["len"] / 2)]
s12.move_made(A.group("막대 조립(3번)", _ROD), np.eye(3), pivot=np.zeros(3), shift=tuple(_to12), dir=[-1, 0, 0], hover=mv.plate_hover(), marks=_mk12)
BL5.extra["skipMates"] = BL5.extra.get("skipMates", []) + ["3단블록.h2"]   # 가운데 돌기도 들어가지만 책에 화살표가 없다
# ── 13 ── 교재 71쪽 13: 합친 자리 앞면 돌기 둘(T자 블록 B1B p1, 팔 블록 BL5 p1)에 15프레임 구멍 1·2(링 2·화살표 2). 프레임은 팔 쪽으로 뻗는다.
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 합친 자리 앞쪽에 나온 돌기 둘에 빨간 15프레임의 첫째·둘째 구멍을 끼워요."
F13 = s13.recv("15프레임", Rx(90), {"h1": (B1B, "p1"), "h2": (BL5, "p1")}, dir=[0, 0, 1])
# ── 14 ── 교재 72쪽 14 '고무밴드 조립하기'(새 부품 없음): 사용자 확정 — 왼쪽 2단블록 2번(B1B) p4 몸통 ↔ 오른쪽 3단블록 6번(M8) p1 몸통, 둥근 관·팽팽한 직선·돌기 안쪽에 건다. 두 가닥은 위·아래 판과 빨간 프레임 바깥.
s14 = SKEL[13]; s14.kw["madeNoPart"] = True
s14.note = "[교재 14] 고무밴드를 합친 자리의 왼쪽 돌기에 걸고, 위·아래로 지나 빨간 프레임 팔의 끝 돌기에 걸어요."
def _chaikin(_P, _n=1):
    _P = [np.array(_q, float) for _q in _P]
    for _ in range(_n):
        _Q = []
        for _k in range(len(_P)):
            _a, _b = _P[_k], _P[(_k + 1) % len(_P)]; _Q += [0.75 * _a + 0.25 * _b, 0.25 * _a + 0.75 * _b]
        _P = _Q
    return _P
def _band(_P): return {"pts": [[round(float(_v), 2) for _v in _q] for _q in _P], "closed": True, "r": 0.8, "tight": True, "color": 0xfacc15}
_pL, _pR = B1B.peg("p4"), M8.peg("p1")
_L, _R, _aR = _pL["pos"], _pR["pos"], _pR["dir"]
_up = np.array([0.0, 1.0, 0.0]); _far = np.array([_aR[2], 0.0, -_aR[0]]); _phi = np.linspace(0.0, math.pi, 9)
_ringL = [_L + np.array([0.5, 5.2 * math.cos(_f), -5.2 * math.sin(_f)]) for _f in _phi]                       # 왼쪽 돌기 몸통을 뒤쪽으로 반 바퀴(위 → 아래)
_ringR = [_R + _aR * 1.5 + 4.3 * (math.cos(_f) * _up + math.sin(_f) * _far) for _f in _phi[::-1]]              # 오른쪽 돌기 몸통을 먼 쪽으로 반 바퀴(아래 → 위)
_PB, _PT = _R + _aR * 1.0 + np.array([0.0, -8.5, 0.0]), _R + np.array([0.0, 8.5, 0.0])
_mB, _mT = _L + np.array([30.0, -13.5, 5.3]), _L + np.array([30.0, 11.8, 5.3])
_band14 = _chaikin([*_ringL, _L + np.array([10.0, -11.0, 2.3]), _mB, *[_PB * _t + _mB * (1 - _t) for _t in (0.25, 0.5, 0.75)], _PB, *_ringR, _PT,
                    *[_PT * _t + _mT * (1 - _t) for _t in (0.75, 0.5, 0.25)], _mT, _L + np.array([10.0, 11.5, 2.3])])
s14.kw["bands"] = [_band(_band14)]
# ── 15 ── 교재 72쪽 15 '리벳 (2)': 본체를 세워(뒷면 −Z 이 위) 본다(move_made, 17번부터 숨김). 흰 115프레임 구멍 1·13 은 리벳 둘(왼쪽 끝 3단블록 h3, T자 블록 h1), 구멍 15 는 팔 블록 BL5 의 뒤 돌기 p2(링 3)
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 몸을 세워 뒷면이 위로 오게 하고, 리벳 둘을 막대 구멍에 꽂은 뒤 흰 115프레임을 얹어요. 프레임 끝 구멍은 팔 블록의 돌기에 끼워요."
# 16번 둘째 밴드 점(몸을 세우기 전 좌표)
_E = BL2.peg("p2")["pos"]; _zf = _E[2] - 7.5   # 가닥이 지나는 평면 = 흰 프레임 가운데(블록 가운데에서 7.5 뒤)
_G = BG7.p; _rg = float(partlib.get("큰기어")["size"][0]) / 2; _chord = math.sqrt(_rg ** 2 - (_G[2] - _zf) ** 2)
_ringL16 = [_E + np.array([-0.1, 5.2 * math.cos(_f), 5.2 * math.sin(_f)]) for _f in np.linspace(-0.5, math.pi + 0.5, 12)]
_capG16 = [np.array([_G[0] + _chord - 4.5 + 6.2 * math.cos(_t), _E[1] + 6.2 * math.sin(_t), _zf]) for _t in np.linspace(-math.pi / 2, math.pi / 2, 9)]
_line = lambda _x, _dy: np.array([_x, _E[1] + _dy, _zf])
_band16 = _chaikin([*_ringL16, _line(_E[0] + 12, -6.2), _line(_E[0] + 97, -6.2), _line(_G[0] - 40, -6.2), *_capG16,
                    _line(_G[0] - 40, 6.2), _line(_E[0] + 97, 6.2), _line(_E[0] + 12, 6.4)])
_RST = Rx(90)
_BODY = [_q for _q in A.parts if _q.step.index <= 13]
_LST = float(np.ceil(-min(float((_RST @ _c)[1]) for _q in _BODY for _c in asmlib._corners(_q))))   # 세운 몸이 바닥 위
def _stand(_v): return _RST @ np.array(_v, float) + np.array([0.0, _LST, 0.0])
s15.move_made(A.group("고무줄 총(13번까지)", _BODY), _RST, pivot=np.zeros(3), shift=(0.0, _LST, 0.0), noGuide=True, hover=0.01)
RV15A = s15.attach("리벳", np.eye(3), {"p1": (BL2, "h3")}, rivet=True, joinOrder=1)
RV15B = s15.attach("리벳", np.eye(3), {"p1": (B1A, "h1")}, rivet=True, joinOrder=1)
F115 = s15.recv("115프레임", np.eye(3), {"h1": (RV15A, "p2"), "h13": (RV15B, "p2"), "h15": (BL5, "p2")}, joinOrder=2, hover=mv.plate_hover())
s15.kw["bands"] = [_band([_stand(_q) for _q in _band14])]
# ── 16 ── 교재 72쪽 16 '고무줄 장전'(새 부품 없음): 사용자 확정 — 둘째 밴드(14번 밴드는 그대로, 합치지 않음). 왼쪽 끝 3단블록 1번(BL2) p2 몸통 ↔ 큰기어가 뒷면 밖으로 나온 단면
s16 = SKEL[15]; s16.kw["madeNoPart"] = True
s16.note = "[교재 16] 둘째 고무밴드를 막대 맨 왼쪽 끝 돌기에 걸고, 흰 프레임 양옆으로 팽팽하게 당겨 큰기어에 걸어요(고무줄 장전)."
s16.kw["bands"] = [s15.kw["bands"][0], _band([_stand(_q) for _q in _band16])]
s16.kw["bandsHideAt"] = list(range(17, 57))   # 17번부터 이 몸(고무줄 총)은 창고에 — 밴드도 숨김
A.steps[11].cam = (-0.72, 0.88, False, None, None, None); A.steps[11].camSrc = "fit"   # mkfit3d 12_axes.json
A.steps[12].cam = (-0.71, 0.87, False, None, None, None); A.steps[12].camSrc = "fit"   # mkfit3d 13_axes.json
A.steps[13].cam = (-0.51, 0.89, False, None, None, None); A.steps[13].camSrc = "fit"   # mkfit3d 14_axes.json
A.steps[14].cam = (-0.83, 0.95, False, None, None, None); A.steps[14].camSrc = "fit"   # mkfit3d 15_axes.json
A.steps[15].cam = (-0.94, 1.00, False, None, None, None); A.steps[15].camSrc = "fit"   # mkfit3d 16_axes.json
A.steps[16].cam = (0.58, 0.58, False, None, None, None); A.steps[16].camSrc = "fit"   # axes_fit 17_axes.json
A.steps[17].cam = (0.47, 0.73, False, None, None, None); A.steps[17].camSrc = "fit"   # axes_fit 18_axes.json
A.steps[18].cam = (0.63, 1.00, False, None, None, None); A.steps[18].camSrc = "fit"   # mkfit3d 19_axes.json
A.steps[19].cam = (-0.54, 0.64, False, None, None, None); A.steps[19].camSrc = "fit"   # axes_fit 20_axes.json
# ── 17 ── 교재 72쪽 17(새 창고 2): 흰 59프레임 먼 줄 양 끝 구멍(칸1·9 줄1)에 리벳 둘, 그 위에 19프레임 구멍 1·9(링 2)
s17 = SKEL[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 흰 59프레임의 한쪽 긴 가장자리 양 끝 구멍에 리벳을 꽂고, 19프레임을 위에서 끼워요."
P59A = s17.place("59프레임", np.eye(3), (0.0, float(partlib.get("59프레임")["size"][1]) / 2, 0.0))   # 새 창고 첫 부품(원점, 바닥)
RV17, F19 = mv.rivet_join(s17, P59A, [(1, 1), (9, 1)], "19프레임", np.eye(3), ["h1", "h9"])
# ── 18 ── 교재 73쪽 18: 아래 판 줄2·줄5 양 끝에 리벳 넷, 둘째 59프레임 구멍(칸1·9 의 줄1·4)을 얹는다(링 4). 위 판은 19프레임 옆(같은 높이)에 맞닿고 앞으로 한 줄 나온다
s18 = SKEL[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] 아래 판에 리벳 넷을 더 꽂고, 둘째 59프레임을 19프레임 옆에 붙여 덮어요. 위 판은 앞으로 한 줄 나와요."
RV18, P59B = mv.rivet_join(s18, P59A, [(1, 2), (9, 2), (1, 5), (9, 5)], "59프레임", np.eye(3), [(1, 1), (9, 1), (1, 4), (9, 4)])
# ── 19 ── 교재 73쪽 19: 검은 713프레임 줄1 칸5·13 에 리벳 둘 → 흰 판 세트(위 판 줄5 칸1·9, 아래 판 밖으로 나온 줄)를 얹고, 8볼트(위 판 칸5 줄5 → 검은 판 칸9 줄1)와 너트로 조인다(링: 초록 2·노랑 1)
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 검은 713프레임에 리벳 둘을 꽂고 흰 판 묶음의 앞으로 나온 줄을 끼운 뒤, 8볼트를 위에서 넣고 아래에서 너트로 조여요."
P713 = s19.place_next("713프레임", np.eye(3), "홀면 +y 열5·줄1", P59B, "홀면 +y 열1·줄5", (0.0, -float(partlib.get("59프레임")["size"][1]), 0.0), seated=True)   # 위 판 줄5 바로 아래(면이 맞닿음). 책의 바탕 판 — 이미 놓여 있고 흰 판 세트가 다가온다
RV19 = mv.rivets(s19, P713, [(5, 1), (13, 1)])
_tip19 = [rnd(_r.peg("p2")["pos"] + _r.peg("p2")["dir"] * _r.peg("p2")["len"] / 2) for _r in RV19]
_SW = [_q for _q in A.parts if _q.step.index in (17, 18)]
_mk19 = {id(_q): [] for _q in _SW}; _mk19[id(P59B)] = _tip19
s19.move_made(A.group("흰 판 세트(17·18번)", _SW), np.eye(3), pivot=P59A.p.copy(), dir=[0, 1, 0], hover=mv.plate_hover(), group="mm19white", marks=_mk19, recv=[P59B])
NUT19 = s19.attach("너트", np.eye(3), {"p1": (P713, "홀면 -y 열9·줄1")})
BOLT19 = s19.attach("8볼트", np.eye(3), {"p1": (P59B, "홀면 +y 열5·줄5")}, joinOrder=3)
# ── 20 ── 교재 73쪽 20(새 창고 3): 회색 35프레임 칸1 줄1·3, 칸5 줄2 에 리벳 셋, 그 위에 37프레임 칸3 줄1·3, 칸7 줄2(링 3)
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] 회색 35프레임에 리벳 셋을 꽂고, 회색 37프레임을 위에서 끼워요. 37프레임은 왼쪽으로 두 칸 나와요."
for _n in range(20, 56): A.steps[_n - 1].kw.setdefault("hideMade", {}).update({str(_i): "바닥 판(17~19번, 창고 2)" for _i in (17, 18, 19)} if A.steps[_n - 1].kw.get("slot") != 2 else {})
P35 = s20.place("35프레임", np.eye(3), (0.0, float(partlib.get("35프레임")["size"][1]) / 2, 0.0))   # 새 창고 첫 부품(원점, 바닥)
RV20, P37 = mv.rivet_join(s20, P35, [(1, 1), (1, 3), (5, 2)], "37프레임", np.eye(3), [(3, 1), (3, 3), (7, 2)])
mv.auto_hover(A)
mv.recenter_set(A, [17, 18, 19], slot=2)   # 창고 2 바닥 판 세트를 원점 가운데로(A4)
mv.recenter_set(A, [20], slot=3)
NUT19.extra["hover"] = BOLT19.extra["hover"]   # 책 19번: 너트도 볼트만큼 멀리 아래에 — 기본 띄움이면 검은 판에 가려 안 보인다(값은 볼트 띄움에서)
_wb19 = BOLT19.peg("p1"); BOLT19.extra["pegDepth"] = round(float(np.array(BOLT19.extra["dir"], float) @ (np.array(BOLT19.extra["marks"][0], float) - _wb19["pos"])) + _wb19["len"] / 2, 3)   # 두 장을 꿰는 볼트 — 화살표 꼬리 = 떠 있는 나사 끝(안내점·돌기에서 계산, 5_부품사전 볼트 ⑤)
for _n in range(21, 56):   # 20번 회색 판 둘은 21번에서 창고 2 바닥 판에 합쳐진다 — 창고 2 가 아닌 뒤 번호에서만 숨긴다
    if A.steps[_n - 1].kw.get("slot") != 2: A.steps[_n - 1].kw.setdefault("hideMade", {})["20"] = "회색 판 둘(20번, 21번에서 바닥 판에 합침)"
# ── 21 ── 교재 73쪽 21: 검은 713프레임 줄5·7 칸13 에 리벳 둘, 20번 회색 판 세트의 37프레임 칸2 줄1·3 을 끼우고(35프레임은 판 끝 밖), 8볼트(37 칸2 줄2 → 검은 판 칸13 줄6)와 너트로 조인다(링 초록 2·노랑 1)
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 21] 검은 판 끝에 리벳 둘을 꽂고 회색 판 묶음을 끼운 뒤, 8볼트를 위에서 넣고 아래에서 너트로 조여요."
RV21 = mv.rivets(s21, P713, [(13, 5), (13, 7)])
_gray = [P35, *RV20, P37]
_sh21 = s21.rest_shift(P37, "홀면 -y 열2·줄1", P713, "홀면 +y 열13·줄5", (0, 1, 0))   # 37 칸2 줄1 이 검은 판 칸13 줄5 위, 면이 맞닿게(리벳이 둘을 잇는다)
_mk21 = {id(_q): [] for _q in _gray}
_mk21[id(P37)] = [rnd(_r.peg("p2")["pos"] + _r.peg("p2")["dir"] * _r.peg("p2")["len"] / 2) for _r in RV21]
s21.move_made(A.group("회색 판 세트(20번)", _gray), np.eye(3), pivot=P37.p.copy(), shift=tuple(_sh21), dir=[0, 1, 0], hover=mv.plate_hover(), group="mm21gray", marks=_mk21, recv=[P37])
NUT21 = s21.attach("너트", np.eye(3), {"p1": (P713, "홀면 -y 열13·줄6")})
BOLT21 = s21.attach("8볼트", np.eye(3), {"p1": (P37, "홀면 +y 열2·줄2")}, joinOrder=3)
A.steps[20].cam = (-0.39, 0.82, False, None, None, None); A.steps[20].camSrc = "fit"   # axes_fit 21_axes.json
# ── 22 ── 교재 73쪽 22: 검은 판 칸2·8 의 줄5·7 에 리벳 넷, 검은 39프레임 칸2·8 의 줄1·3 을 얹는다(링 4) — 39 칸1줄1 이 검은 판 칸1줄5 위
s22 = SKEL[21]; s22.kw.pop("noPart", None)
s22.note = "[교재 22] 검은 판 앞쪽에 리벳 넷을 꽂고 검은 39프레임을 위에서 끼워요."
RV22, P39A = mv.rivet_join(s22, P713, [(2, 5), (2, 7), (8, 5), (8, 7)], "39프레임", np.eye(3), [(2, 1), (2, 3), (8, 1), (8, 3)])
A.steps[21].cam = (0.39, 0.79, False, None, None, None); A.steps[21].camSrc = "fit"   # mkfit3d 22_axes.json
# ── 23 ── 교재 73쪽 23: 39프레임 네 모서리에 리벳, 둘째 39프레임을 같은 칸으로 얹고(링 초록 4), 12볼트(둘째 칸7 줄2 → 검은 판 칸7 줄6)와 너트(링 노랑 1)
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 39프레임 네 모서리에 리벳을 꽂고 39프레임 하나를 더 얹은 뒤, 12볼트를 위에서 넣고 아래에서 너트로 조여요."
RV23, P39B = mv.rivet_join(s23, P39A, [(1, 1), (1, 3), (9, 1), (9, 3)], "39프레임", np.eye(3), [(1, 1), (1, 3), (9, 1), (9, 3)], joinOrder=P39A.extra["joinOrder"] + 2)
for _r in RV23: _r.extra["joinOrder"] = P39A.extra["joinOrder"] + 1   # 앞 번호 판의 순서보다 뒤 — 아니면 화면이 앞 판을 움직이는 쪽으로 보고 화살표를 거꾸로 그린다
NUT23 = s23.attach("너트", np.eye(3), {"p1": (P713, "홀면 -y 열7·줄6")})
BOLT23 = s23.attach("12볼트", np.eye(3), {"p1": (P39B, "홀면 +y 열7·줄2")}, joinOrder=P39B.extra["joinOrder"] + 1)
A.steps[22].cam = (0.30, 0.88, False, None, None, None); A.steps[22].camSrc = "fit"   # mkfit3d 23_axes.json
# ── 24 ── 교재 73쪽 24 '※ DC모터 방향 주의': 모터 +x 면 옆돌기 p3·p4 를 맨 위 39프레임 칸3·5 줄2 에. 빨간 십자 면은 앞(+Z), 십자는 오른쪽(+X)
s24 = SKEL[23]; s24.kw.pop("noPart", None)
s24.note = "[교재 24] DC모터의 옆 돌기 둘을 맨 위 39프레임에 꽂아요. 빨간 십자가 앞을 보고 오른쪽에 오게 해요."
DC24 = mv.pegs_into(s24, "DC모터", orient("DC모터", {"돌기면 +x": "아래", "홀면 +y": "+Z"}), P39B, [(3, 2), (5, 2)], hole_face="+y", pegs=["p3", "p4"], joinOrder=P39B.extra["joinOrder"] + 1)
A.steps[23].cam = (-0.49, 0.94, False, None, None, None); A.steps[23].camSrc = "fit"   # mkfit3d 24_axes.json
for _n in range(22, 56):   # 창고 2 바닥 판 위에 쌓은 부품은 다른 창고 번호에서 숨긴다(A3)
    if A.steps[_n - 1].kw.get("slot") != 2: A.steps[_n - 1].kw.setdefault("hideMade", {}).update({str(_i): "바닥 판 세트(21~24번, 창고 2)" for _i in (21, 22, 23, 24, 25) if _i < _n})
mv.auto_hover(A)
for _nut, _bolt in ((NUT21, BOLT21), (NUT23, BOLT23)):   # 19번과 같다: 너트도 볼트만큼 아래에, 화살표 꼬리 = 떠 있는 나사 끝
    _nut.extra["hover"] = _bolt.extra["hover"]
    _wb = _bolt.peg("p1"); _bolt.extra["pegDepth"] = round(float(np.array(_bolt.extra["dir"], float) @ (np.array(_bolt.extra["marks"][0], float) - _wb["pos"])) + _wb["len"] / 2, 3)
# ── 25 ── 교재 73쪽 25: 모터 앞 큰 돌기 둘(p1·p2)에 37프레임 줄2 칸1·5, T축이 작은기어·프레임 칸4 를 지나 모터 십자에
s25 = SKEL[24]; s25.kw.pop("noPart", None)
s25.note = "[교재 25] 모터 앞 돌기 둘에 회색 37프레임을 끼우고, 작은기어를 대고 T축을 넣어 모터 십자에 꽂아요."
R_ST = np.array([[1.0, 0, 0], [0, 0, -1], [0, 1, 0]])   # 서 있는 자세: 모델 +y(홀면·돌기) → +Z(앞)
_o25 = DC24.extra["joinOrder"] + 1   # 앞 번호 모터보다 뒤 순서(화살표 방향)
FR25 = s25.recv("37프레임", R_ST, {"홀면 -y 열1·줄2": (DC24, "p1"), "홀면 -y 열5·줄2": (DC24, "p2")}, dir=[0, 0, 1], joinOrder=_o25, hover=mv.plate_hover())   # 책처럼 모터 앞 돌기가 보이게 띄운다
T25 = s25.attach("T축", mv.bush_R("+z"), {"p1": (DC24, "cross")}, dir=[0, 0, 1], horizontal=True, joinOrder=_o25 + 1,
                 hover=2 * mv.plate_hover() + float(partlib.get("T축")["size"][1]) + hovercheck.HOVER)
mv.slide_end(T25, "+z", float(FR25.p[2]) + float(partlib.get("37프레임")["size"][1]) / 2 + float(partlib.get("작은기어")["size"][1]) + 1.0)   # 사용자 지시: T축 접시 머리는 작은기어 앞면 밖 1mm
G25 = s25.recv("작은기어", R_ST, {"h1": (T25, "p1")}, dir=[0, 0, 1], against=FR25, joinOrder=_o25 + 2, hover=2 * mv.plate_hover())   # 기어 안에 T축이 떠 있다 — 기어 순서가 T축보다 크다(G12)
_tp = T25.peg("p1"); T25.extra["pegDepth"] = round(float(np.array(T25.extra["dir"], float) @ (np.array(T25.extra["marks"][0], float) - _tp["pos"])) + _tp["len"] / 2, 3)   # 화살표 꼬리 = 떠 있는 T축 끝
# ── 26 ── 교재 73쪽 26(새 창고 3): 25프레임 칸5 두 줄에 리벳, 2열브라켓 2×2 면(h3·h1), 8볼트(h4 → 칸4 줄1)·너트. 책에 두 벌이 함께 있어 둘 다 만든다
s26 = SKEL[25]; s26.kw.pop("noPart", None)
s26.note = "[교재 26] 25프레임 끝 칸에 리벳 둘을 꽂고 2열브라켓(긴 쪽 가로)을 끼운 뒤, 8볼트를 넣고 뒤에서 너트로 조여요. 같은 것을 둘 만들어요."
R_BR = np.array([[0.0, 0, -1], [1, 0, 0], [0, -1, 0]])   # 2열브라켓: 2×2 면이 앞(+Z), 긴 쪽 가로, 꺾인 벽이 오른쪽에서 뒤로
_len26, _hh26 = float(partlib.get("25프레임")["size"][0]), float(partlib.get("25프레임")["size"][2]) / 2
_y26 = max(_hh26, float(partlib.get("큰기어")["size"][0]) / 2 - 5.0)   # 27번 큰기어(가운데 = 윗줄, 가운데 높이 + 반 칸)가 바닥 아래로 안 가게 조립 전체를 올림
SET26 = []
for _o in ((0.0, 0.0, 0.0), (_len26 + 10.0, 0.0, -_len26)):   # 둘째 벌 = 첫째 판에서 책처럼 오른쪽 뒤로(부품 크기만큼)
    _pl = s26.place("25프레임", R_ST, (0.0, _y26, 0.0)) if not SET26 else s26.place_next("25프레임", R_ST, "홀면 +y 열1·줄1", SET26[0][0], "홀면 +y 열1·줄1", _o)
    _rv = mv.rivets(s26, _pl, [(5, 1), (5, 2)], face="+y", R=R_ST)
    _br = mv.plate_on_rivets(s26, "2열브라켓", R_BR, _rv, ["h3", "h1"], faceFromHole=True)
    _nu = s26.attach("너트", R_ST, {"p1": (_pl, "홀면 -y 열4·줄1")})
    _bo = s26.attach("8볼트", R_ST, {"p1": (_br, "h4")}, joinOrder=3)
    SET26.append((_pl, _rv, _br, _nu, _bo))
# ── 27 ── 교재 73쪽 27: 첫째 벌 25프레임 뒤에 큰기어(리벳 칸1·3 줄1), 12볼트(칸2 줄2 → 기어 h4)·너트
s27 = SKEL[26]; s27.kw.pop("noPart", None)
s27.note = "[교재 27] 큰기어에 리벳 둘을 꽂아 25프레임 뒤에 끼우고, 12볼트를 앞에서 넣어 기어 뒤에서 너트로 조여요."
PL27, RV26a, BR26a, NU26a, BO26a = SET26[0]
RV27 = mv.rivets(s27, PL27, [(1, 1), (3, 1)], face="-y", R=R_ST @ np.diag([1.0, -1, -1]))   # 판 뒤에서 꽂는다
GE27 = s27.recv("큰기어", R_ST, {"h1": (RV27[0], "돌기면 +y 1"), "h5": (RV27[1], "돌기면 +y 1")}, dir=[0, 0, -1], faceFromHole=True, joinOrder=2, hover=mv.plate_hover())
BO27 = s27.attach("12볼트", R_ST, {"p1": (PL27, "홀면 +y 열2·줄2")}, joinOrder=3)
NU27 = s27.attach("너트", R_ST, {"p1": (GE27, "h4")}, joinOrder=3)
for _q in [SET26[1][0], *SET26[1][1], *SET26[1][2:]]:   # 26번 둘째 벌은 27~29번에 안 보인다 — 창고 5 보관(30번에서 씀)
    _q.extra["hideAt"] = [27, 28, 29]; _q.extra["store"] = "26번 둘째 조립(30번에서 씀)"; _q.extra["slot"] = 5
for _n in range(29, 56):   # 28번에서 창고 2 로 간 25~28번 몸은 다른 창고 번호에서 숨긴다(A3)
    if A.steps[_n - 1].kw.get("slot") != 2:
        _hm = A.steps[_n - 1].kw.setdefault("hideMade", {})
        _hm.update({"27": "기어 브래킷(27번, 28번에서 창고 2 로)", "28": "28번 T축·부시(창고 2)"})
        if _n in (30, 31): _hm.update({"26:%d" % _i: "26번 첫째 조립(창고 2 로)" for _i in range(len(SET26[1][1]) + 4)})
        else: _hm["26"] = "26번 조립"
mv.auto_hover(A)
for _nut, _bolt in [(SET26[0][3], SET26[0][4]), (SET26[1][3], SET26[1][4])]:   # 19번과 같다: 너트도 볼트만큼 멀리, 화살표 꼬리 = 떠 있는 나사 끝
    _nut.extra["hover"] = _bolt.extra["hover"]
    _wb = _bolt.peg("p1"); _bolt.extra["pegDepth"] = round(float(np.array(_bolt.extra["dir"], float) @ (np.array(_bolt.extra["marks"][0], float) - _wb["pos"])) + _wb["len"] / 2, 3)
BO27.extra["hover"] = 2 * mv.plate_hover(); NU27.extra["hover"] = GE27.extra["hover"] + mv.plate_hover() + float(partlib.get("큰기어")["size"][1])   # 책 27번: 볼트·너트가 멀리 보인다
_wb = BO27.peg("p1"); BO27.extra["pegDepth"] = round(float(np.array(BO27.extra["dir"], float) @ (np.array(BO27.extra["marks"][0], float) - _wb["pos"])) + _wb["len"] / 2, 3)
mv.recenter_set(A, [26], slot=3, follow=(27,))
# ── 28 ── 교재 74쪽 28: 27번 조립을 세워(꺾인 벽이 위) 큰기어를 37프레임 앞에 대고(칸7 줄2), T축을 앞에서, 부시를 모터 쪽에서
s28 = SKEL[27]; s28.kw.pop("noPart", None)
s28.note = "[교재 28] 27번 조립을 세워 큰기어를 37프레임에 대고, T축을 판·기어·프레임으로 꿴 뒤 뒤에서 부시를 끼워요."
_unit = [PL27, *RV26a, BR26a, NU26a, BO26a, *RV27, GE27, BO27, NU27]
_H28 = mv.plate_hover()
_sh28 = s28.rest_shift(GE27, "h3", FR25, "홀면 +y 열7·줄2", (0, 0, 1))
s28.move_made(A.group("기어 브래킷(27번)", _unit), np.array([[0.0, -1, 0], [1, 0, 0], [0, 0, 1]]), pivot=GE27.p.copy(), shift=tuple(_sh28),
              dir=[0, 0, 1], hover=_H28, group="mm28gear", noGuide=True)
_o28 = max(_q.extra.get("joinOrder") or 1 for _q in [*_unit, FR25]) + 1
T28 = s28.attach("T축", mv.bush_R("+z"), {"p1": (PL27, "홀면 +y 열2·줄1")}, dir=[0, 0, 1], horizontal=True, joinOrder=_o28,
                 hover=_H28 + float(partlib.get("T축")["size"][1]) + hovercheck.MIN_GAP)
mv.slide_end(T28, "+z", float(PL27.p[2]) + float(partlib.get("25프레임")["size"][1]) / 2)   # 접시 머리는 판 구멍에 들어가 판 면과 같다(K0)
_tp = T28.peg("p1"); T28.extra["pegDepth"] = round(float(np.array(T28.extra["dir"], float) @ (np.array(T28.extra["marks"][0], float) - _tp["pos"])) + _tp["len"] / 2, 3)
BU28 = mv.on_shaft(s28, "부시", T28, "-z", against=FR25, joinOrder=_o28 + 1)
# ── 29 ── 교재 74쪽 29(새 창고 4): 큰기어 가운데(h3)에 T축을 앞에서, 뒤로 나온 끝에 부시
s29 = SKEL[28]; s29.kw.pop("noPart", None)
s29.note = "[교재 29] 큰기어 가운데에 T축을 앞에서 넣고, 기어 뒤로 나온 끝에 부시를 끼워요."
GE29 = s29.place("큰기어", R_ST, (0.0, float(partlib.get("큰기어")["size"][0]) / 2, 0.0))
T29 = s29.attach("T축", mv.bush_R("+z"), {"p1": (GE29, "h3")}, dir=[0, 0, 1], horizontal=True, joinOrder=2)
BU29 = mv.on_shaft(s29, "부시", T29, "-z", against=GE29, joinOrder=3)
T29.extra["hover"] = 2 * mv.plate_hover(); BU29.extra["hover"] = mv.plate_hover()   # 책 29번: T축·부시가 기어에서 멀리 떨어져 보인다
_tp = T29.peg("p1"); T29.extra["pegDepth"] = round(float(np.array(T29.extra["dir"], float) @ (np.array(T29.extra["marks"][0], float) - _tp["pos"])) + _tp["len"] / 2, 3)   # 화살표 꼬리 = 떠 있는 T축 끝(30번에서 옮기기 전에 계산)
BU29.extra["skipMates"] = ["부시.h1"]   # 부시↔T축 맞물림 화살표는 T축 끝을 향해 책과 반대로 읽힌다 — 끄고 아래 기어 구멍 안내로
BU29.extra["arrowFrom"] = {"name": GE29.n, "hole": "h3", "myHole": "h1", "step": GE29.step.index, "key": "%d:%d" % (GE29.step.index, GE29.step.parts.index(GE29)), "into": True}   # 책 29번: 부시는 뒤에서 기어 가운데 구멍 쪽으로
# ── 30 ── 교재 74쪽 30(창고 3): 26번 둘째 벌을 z축 180° 돌려(브라켓 왼쪽), 29번 기어를 판 뒤에. 리벳 둘(기어 h1·h5), 12볼트(판 칸2 줄1 → 기어 h4)·너트
s30 = SKEL[29]; s30.kw.pop("noPart", None)
s30.note = "[교재 30] 29번 큰기어에 리벳 둘을 꽂아 남은 브라켓 판 뒤에 끼우고, 12볼트를 앞에서 넣어 기어 뒤에서 너트로 조여요."
PL30 = SET26[1][0]
_set30 = [PL30, *SET26[1][1], *SET26[1][2:]]
_pv30 = PL30.p.copy()
_H30 = mv.plate_hover()
s30.move_made(A.group("둘째 브래킷(26번)", _set30), np.diag([-1.0, -1, 1]), pivot=_pv30, shift=(-float(_pv30[0]), 0.0, -float(_pv30[2])), dir=[0, 0, 1], hover=_H30, group="mm30br", recv=[PL30])
_sh30 = s30.rest_shift(GE29, "h3", PL30, "홀면 -y 열2·줄2", (0, 0, -1))
s30.move_made(A.group("큰기어 조립(29번)", [GE29, T29, BU29]), np.eye(3), pivot=GE29.p.copy(), shift=tuple(_sh30), dir=[0, 0, 1], hover=0.01, group="mm30gear", noGuide=True)
RV30 = mv.rivets(s30, GE29, ["h1", "h5"], R=R_ST)
s30.kw["moveMade"]["%d:%d" % (PL30.step.index, PL30.step.parts.index(PL30))]["marks"] = join_marks(PL30, RV30)   # 판 구멍 ← 기어에 꽂은 리벳 끝(결합에서 계산)
BO30 = s30.attach("12볼트", R_ST, {"p1": (PL30, "홀면 +y 열2·줄1")}, joinOrder=3)
NU30 = s30.attach("너트", R_ST, {"p1": (GE29, "h4")}, joinOrder=3)
# ── 31 ── 교재 74쪽 31(창고 3, 책은 기어 뒤에서 본다): 기어 뒤로 나온 T축에 3단블록 가운데 구멍(돌기 줄 위·아래), 그 뒤 부시
s31 = SKEL[30]; s31.kw.pop("noPart", None)
s31.note = "[교재 31] 기어 뒤로 나온 T축에 3단블록의 가운데 구멍을 끼우고, 부시를 끼워 막아요."
BK31 = s31.recv("3단블록", orient("3단블록", {"홀면 +y": "+Z", "돌기면 +z": "위"}), {"h2": (T29, "p1")}, dir=[0, 0, -1], against=BU29, joinOrder=1)
BU31 = mv.on_shaft(s31, "부시", T29, "-z", against=BK31, joinOrder=2)
mv.auto_hover(A)
NU30.extra["hover"] = mv.plate_hover()   # 책 30번: 너트가 기어 뒤로 멀리 보인다
for _nut, _bolt in ((NU30, BO30),):   # 27번과 같다: 화살표 꼬리 = 떠 있는 나사 끝
    _wb = _bolt.peg("p1"); _bolt.extra["pegDepth"] = round(float(np.array(_bolt.extra["dir"], float) @ (np.array(_bolt.extra["marks"][0], float) - _wb["pos"])) + _wb["len"] / 2, 3)
# ── 32 ── 교재 74쪽 32("28 + 31"): 31번 조립을 돌려(블록 세로, 브라켓 위) 블록 아래 끝 돌기를 위 39프레임 칸8 줄1 에 꽂는다(32_4: 링 7.89칸 1.05줄)
s32 = SKEL[31]; s32.kw.pop("noPart", None); s32.kw["madeNoPart"] = True
s32.note = "[교재 32] 31번 조립을 세워 3단블록 아래 끝 돌기를 모터 뒤 39프레임 구멍에 꽂아요."
_M32 = np.array([[0.0, -1, 0], [-1, 0, 0], [0, 0, -1]])   # 블록 긴 쪽 세로, 브라켓 위, 기어가 블록 뒤(−Z)
_tb32 = copy.copy(BK31); _tb32.R = _M32 @ BK31.R   # 돌린 뒤 자세의 블록으로 이동량을 결합에서 계산
_sh32 = merge_shift(_tb32, "p2", P39B, asmlib._item(P39B, "홀면 +y 열8·줄1", "홀")[0])
_u32 = [*_set30, *RV30, BO30, NU30, GE29, T29, BU29, BU31]
_pv32 = BK31.p.copy()
s32.move_made(A.group("31번 조립", _u32), _M32, pivot=_pv32, shift=tuple(_sh32), dir=[0, 1, 0], hover=mv.plate_hover(), group="mm32", noGuide=True)
s32.move_made(A.group("31번 블록", [BK31]), _M32, pivot=_pv32, shift=tuple(_sh32), dir=[0, 1, 0], hover=mv.plate_hover(), group="mm32")
s32.kw["moveMade"]["%d:%d" % (BK31.step.index, BK31.step.parts.index(BK31))]["marks"] = join_marks(BK31, [P39B])
for _n in range(33, 56):   # 32번에서 창고 2 로 간 29~31번 몸은 다른 창고 번호에서 숨긴다(A3)
    if A.steps[_n - 1].kw.get("slot") != 2:
        A.steps[_n - 1].kw.setdefault("hideMade", {}).update({str(_i): "31번 조립(32번에서 창고 2 로)" for _i in (29, 30, 31)})
A.steps[28].cam = (0.62, 1.00, False, None, None, None); A.steps[28].camSrc = "fit"   # mkfit3d 29_axes.json
A.steps[29].cam = (0.57, 0.81, False, None, None, None); A.steps[29].camSrc = "fit"   # mkfit3d 30_axes.json
A.steps[30].cam = (2.64, 1.07, False, None, None, None); A.steps[30].camSrc = "fit"   # mkfit3d 31_axes.json
A.steps[31].cam = (0.79, 0.84, False, None, None, None); A.steps[31].camSrc = "fit"   # mkfit3d 32_axes.json
A.steps[24].cam = (-0.38, 0.91, False, None, None, None); A.steps[24].camSrc = "fit"   # mkfit3d 25_axes.json
A.steps[25].cam = (-0.17, 0.94, False, None, None, None); A.steps[25].camSrc = "fit"   # mkfit3d 26_axes.json
A.steps[26].cam = (-0.77, 0.83, False, None, None, None); A.steps[26].camSrc = "fit"   # mkfit3d 27_axes.json
A.steps[27].cam = (2.43, 1.05, False, None, None, None); A.steps[27].camSrc = "fit"   # mkfit3d 28_axes.json
# ── 33 ── 교재 75쪽 33(새 창고 3): 검은 27프레임(긴 쪽 Z) 먼 줄(-X) 칸3·5 에 리벳, 3단블록(구멍 위·돌기 앞뒤)을 얹고 칸4 로 12볼트·아래 너트(33_P: 링 (3,1)(5,1), 노랑 (4,1))
s33 = SKEL[32]; s33.kw.pop("noPart", None)
s33.note = "[교재 33] 27프레임에 리벳 둘을 꽂고 3단블록을 얹은 뒤, 12볼트를 위에서 넣고 아래에서 너트로 조여요."
P33 = s33.place("27프레임", Ry(90), (0.0, float(partlib.get("27프레임")["size"][1]) / 2, 0.0), joinOrder=4)   # 새 창고 첫 부품(원점). 순서 4: 34번 새 리벳(3)보다 뒤에 내려온다
RV33 = mv.rivets(s33, P33, ["h5", "h9"])
for _r in RV33: _r.extra["joinOrder"] = 5
B33 = mv.plate_on_rivets(s33, "3단블록", Ry(90), RV33, ["h1", "h3"], faceFromHole=True, joinOrder=6)
BO33 = s33.attach("12볼트", np.eye(3), {"p1": (B33, "h2")}, joinOrder=7)
NU33 = s33.attach("너트", np.eye(3), {"p1": (P33, "h7")}, joinOrder=5)
_wb = BO33.peg("p1"); BO33.extra["pegDepth"] = round(float(np.array(BO33.extra["dir"], float) @ (np.array(BO33.extra["marks"][0], float) - _wb["pos"])) + _wb["len"] / 2, 3)   # 화살표 꼬리 = 떠 있는 나사 끝(23번과 같다, 34번에서 옮기기 전에 계산)
# ── 34 ── 교재 75쪽 34(창고 2): 두 브래킷 윗면 바깥 열에 리벳 둘씩, 33번 조립을 얹고(27프레임 칸1·7 두 줄), 앞줄 칸2·6 으로 8볼트·아래 너트
s34 = SKEL[33]; s34.kw.pop("noPart", None)
s34.note = "[교재 34] 두 브래킷 위에 리벳을 둘씩 꽂고 33번 조립을 얹은 뒤, 8볼트 둘을 위에서 넣고 브래킷 아래에서 너트로 조여요."
BR34A, BR34B = SET26[0][2], SET26[1][2]   # 앞(+Z)·뒤(-Z) 브래킷
RV34 = mv.rivets(s34, BR34A, ["h5", "h6"], hostPose=True) + mv.rivets(s34, BR34B, ["h5", "h6"], hostPose=True)
for _r in RV34: _r.extra["joinOrder"] = 3
_sh34 = (s34.rest_shift(P33, "h1", BR34A, "h6", (0, 1, 0)) + s34.rest_shift(P33, "h13", BR34B, "h5", (0, 1, 0))) / 2   # 두 브래킷 간격(58.5)과 판 칸1↔7(60)의 차이 1.5 를 반씩
_u34 = [P33, *RV33, B33, BO33, NU33]
_mk34 = {id(_q): [] for _q in _u34}
_mk34[id(P33)] = [rnd(_r.peg("p2")["pos"] + _r.peg("p2")["dir"] * _r.peg("p2")["len"] / 2) for _r in RV34]
s34.move_made(A.group("33번 조립", _u34), np.eye(3), pivot=P33.p.copy(), shift=tuple(_sh34), dir=[0, 1, 0], hover=mv.plate_hover(), group="mm34", marks=_mk34, recv=[P33])
NUT34 = [s34.attach("너트", np.eye(3), {"p1": (_br, _h)}, joinOrder=3, hostPose=True) for _br, _h in ((BR34A, "h7"), (BR34B, "h8"))]
BOLT34 = [s34.attach("8볼트", np.eye(3), {"p1": (P33, _h)}, joinOrder=5, hostPose=True) for _h in ("h4", "h12")]
for _b in BOLT34:
    _wb = _b.peg("p1"); _b.extra["pegDepth"] = round(float(np.array(_b.extra["dir"], float) @ (np.array(_b.extra["marks"][0], float) - _wb["pos"])) + _wb["len"] / 2, 3)
# ── 35 ── 교재 75쪽 35(창고 3): 회색 315프레임(긴 쪽 X) 칸8 줄1·3 에 3단블록(긴 쪽 폭 방향), 칸14·15 의 줄1·줄3 에 2단블록 둘(긴 쪽 X). 돌기 위(35_P: (8,1)(8,3)(14,1)(15,1)(14,3)(15,3))
s35 = SKEL[34]; s35.kw.pop("noPart", None)
s35.note = "[교재 35] 315프레임 가운데에 3단블록을 가로로, 오른쪽 끝에 2단블록 둘을 세로로 꽂아요."
FR35 = s35.place("315프레임", np.eye(3), (0.0, float(partlib.get("315프레임")["size"][1]) / 2, 0.0), joinOrder=7)   # 새 창고 첫 부품(원점). 순서 7: 36번에서 34번 블록(6)보다 뒤
B35M = s35.attach("3단블록", orient("3단블록", {"돌기면 +z": "위", "홀면 +y": "+X"}), {"p8": (FR35, "h22"), "p7": (FR35, "h24")}, joinOrder=8)
B35M.extra["skipMates"] = ["3단블록.p6"]   # 책은 가운데 돌기에 화살표를 그리지 않는다
_R2 = orient("2단블록", {"돌기면 +z": "위", "홀면 +y": "+Z"})
B35A = s35.attach("2단블록", _R2, {"p5": (FR35, "h40"), "p6": (FR35, "h43")}, joinOrder=8)
B35B = s35.attach("2단블록", _R2, {"p5": (FR35, "h42"), "p6": (FR35, "h45")}, joinOrder=8)
# ── 36 ── 교재 75쪽 36("34 + 35", 창고 2): 35번 조립을 세워(블록 앞=-X, 2단블록 위) 315프레임 아래 끝 칸1 줄1·3 을 34번 블록의 +X 돌기에
s36 = SKEL[35]; s36.kw.pop("noPart", None); s36.kw["madeNoPart"] = True
s36.note = "[교재 36] 35번 조립을 세워 315프레임 아래 끝 구멍 둘을 34번 조립의 3단블록 돌기에 꽂아요. 구멍 위치에 주의해요."
B33.extra["skipMates"] = ["3단블록.p4"]   # 책 36번 화살표는 바깥 구멍 둘
_u36 = [FR35, B35M, B35A, B35B]
_R36 = Rz(90); _pv36 = FR35.p.copy()
_sh36 = B33.peg("p3")["pos"] - (_R36 @ (FR35.hole("h1")["pos"] - _pv36) + _pv36)   # 프레임 h1 구멍 ← 블록 +X 면 p3
s36.move_made(A.group("35번 조립", _u36), _R36, pivot=_pv36, shift=tuple(_sh36), dir=[1, 0, 0], hover=mv.plate_hover(), group="mm36", recv=[FR35])
s36.kw["moveMade"]["%d:%d" % (FR35.step.index, FR35.step.parts.index(FR35))]["marks"] = [rnd(B33.peg(_k)["pos"] + B33.peg(_k)["dir"] * B33.peg(_k)["len"] / 2) for _k in ("p3", "p5")]
for _n in range(35, 56):   # 34번에서 창고 2 로 간 33번 조립과 34번 부품, 36번에서 합친 35번 조립은 다른 창고 번호에서 숨긴다(A3)
    if A.steps[_n - 1].kw.get("slot") != 2:
        A.steps[_n - 1].kw.setdefault("hideMade", {}).update({str(_i): "33·34번 조립(창고 2)" for _i in (33, 34)})
        if _n > 36: A.steps[_n - 1].kw["hideMade"]["35"] = "35번 조립(36번에서 창고 2 로)"
mv.auto_hover(A)
NU33.extra["hover"] = mv.plate_hover()   # 책 33번: 너트가 판 아래로 떨어져 보인다(30번과 같다). 34번 너트는 책처럼 브래킷 바로 아래(auto_hover)
A.steps[32].cam = (1.12, 0.92, False, None, None, None); A.steps[32].camSrc = "fit"   # axes_fit 33_axes.json
A.steps[34].cam = (-0.53, 0.86, False, None, None, None); A.steps[34].camSrc = "fit"   # axes_fit 35_axes.json
A.steps[33].cam = (1.14, 0.98, False, None, None, None); A.steps[33].camSrc = "fit"   # mkfit3d 34_axes.json
A.steps[35].cam = (-0.96, 0.94, False, None, None, None); A.steps[35].camSrc = "fit"   # mkfit3d 36_axes.json
# ── 37 ── 교재 75쪽 37(창고 2): 위 2단블록 둘의 바깥 구멍에 리벳을 하나씩, 115프레임 둘을 양옆에서 — 구멍 1(34번 블록 끝 돌기)·8(3단블록 끝 돌기)·15(리벳). 링 6
s37 = SKEL[36]; s37.kw.pop("noPart", None)
s37.note = "[교재 37] 위 2단블록 둘의 바깥 구멍에 리벳을 하나씩 꽂고, 115프레임 둘을 양옆에서 블록 끝 돌기와 리벳에 끼워요."
RV37L = mv.rivets(s37, B35A, ["h1"], R=Rx(-90))[0]; RV37R = mv.rivets(s37, B35B, ["h1"], R=Rx(90))[0]
for _r in (RV37L, RV37R): _r.extra["joinOrder"] = B35A.extra["joinOrder"] + 1
_R115 = np.array([[0.0, 0, 1], [1, 0, 0], [0, 1, 0]])   # 긴 쪽 세로(구멍 1 아래), 구멍 축 Z
BAR37L = s37.recv("115프레임", _R115, {"h1": (B33, "p1"), "h8": (B35M, "p2"), "h15": (RV37L, "p2")}, joinOrder=B35A.extra["joinOrder"] + 2, hover=mv.plate_hover())
BAR37R = s37.recv("115프레임", _R115, {"h1": (B33, "p2"), "h8": (B35M, "p1"), "h15": (RV37R, "p2")}, joinOrder=B35A.extra["joinOrder"] + 2, hover=mv.plate_hover())
# ── 38 ── 교재 75쪽 38(새 창고 3): 315프레임 칸3 줄1·3 에 리벳, 35프레임(칸5 줄1·3)을 얹고 칸4 줄2 로 8볼트(→ 315 칸2 줄2)·아래 너트, IR센서를 칸5·7 줄2 에(렌즈 끝이 칸15 쪽)
s38 = SKEL[37]; s38.kw.pop("noPart", None)
s38.note = "[교재 38] 315프레임에 리벳 둘을 꽂아 35프레임을 얹고 8볼트·너트로 조인 뒤, 적외선 센서를 꽂아요(렌즈 끝이 판 끝 쪽)."
_o38 = BAR37L.extra["joinOrder"] + 1   # 39번에서 기둥에 얹으므로 기둥 부품보다 뒤 순서
FR38 = s38.place("315프레임", np.eye(3), (0.0, float(partlib.get("315프레임")["size"][1]) / 2, 0.0), joinOrder=_o38)   # 새 창고 첫 부품(원점)
RV38 = mv.rivets(s38, FR38, ["h7", "h9"])
for _r in RV38: _r.extra["joinOrder"] = _o38 + 1
PL38 = mv.plate_on_rivets(s38, "35프레임", np.eye(3), RV38, ["h13", "h15"], joinOrder=_o38 + 2)
BO38 = s38.attach("8볼트", np.eye(3), {"p1": (PL38, "h11")}, joinOrder=_o38 + 3)
_wb = BO38.peg("p1"); BO38.extra["pegDepth"] = round(float(np.array(BO38.extra["dir"], float) @ (np.array(BO38.extra["marks"][0], float) - _wb["pos"])) + _wb["len"] / 2, 3)   # 화살표 꼬리 = 떠 있는 나사 끝(33번과 같다)
NU38 = s38.attach("너트", np.eye(3), {"p1": (FR38, "h5")}, joinOrder=_o38 + 1)
IR38 = s38.attach("IR센서", Ry(-90), {"p1": (FR38, "h20"), "p3": (FR38, "h14")}, joinOrder=_o38 + 1)
IR38.extra["skipMates"] = ["IR센서.p2"]   # 책은 가운데 돌기에 화살표를 그리지 않는다
FR38.extra["skipMates"] = ["315프레임.h2", "315프레임.h23"]   # 39번: 책은 블록 가운데 돌기에 화살표를 그리지 않는다
# ── 39 ── 교재 76쪽 39("37 + 38", 창고 2): 38번 조립을 세워(칸1 아래, 센서 면 바깥 −X) 기둥 블록 돌기 8 에 — 칸1(34번 블록)·8(3단블록)·14·15(2단블록 둘) 줄1·3
s39 = SKEL[38]; s39.kw.pop("noPart", None); s39.kw["madeNoPart"] = True
s39.note = "[교재 39] 38번 조립을 세워 315프레임 구멍을 기둥 블록의 돌기 여덟에 끼워요."
_u39 = list(s38.parts)
_R39 = Rz(90); _t39 = copy.copy(FR38); _t39.R = _R39 @ FR38.R
_sh39 = recv_shift(_t39, "h1", B33, "p7")
_pv39 = FR38.p.copy()
s39.move_made(A.group("38번 조립", _u39), _R39, pivot=_pv39, shift=tuple(_sh39), dir=[-1, 0, 0], hover=mv.plate_hover(), group="mm39", recv=[FR38])
s39.kw["moveMade"]["%d:%d" % (FR38.step.index, FR38.step.parts.index(FR38))]["marks"] = [rnd(_h.peg(_k)["pos"] + _h.peg(_k)["dir"] * _h.peg(_k)["len"] / 2)
    for _h, _k in ((B33, "p7"), (B33, "p8"), (B35M, "p5"), (B35M, "p3"), (B35A, "p4"), (B35B, "p4"), (B35A, "p3"), (B35B, "p3"))]
for _q in _u39: _q.extra["settleOrder"] = B35A.extra["joinOrder"] + 1   # 책 39번 화살표 촉 = 기둥 돌기 쪽(사용자 지시) — 합쳐 오는 묶음이 기둥 블록보다 뒤 순서(42번과 같다)
# ── 40 ── 교재 76쪽 40(창고 2): 37프레임 칸2·4 줄2 를 DC모터 윗돌기 p5·p6 에. 책은 기둥을 +X 로 눕힌 그림(기어 축 둘레 −90°, 40·42번만 poseAt)
s40 = SKEL[39]; s40.kw.pop("noPart", None)
s40.note = "[교재 40] 기둥을 눕히고, 37프레임을 DC모터 윗돌기 둘에 끼워요."
FR40 = s40.recv("37프레임", np.eye(3), {"h5": (DC24, "p5"), "h11": (DC24, "p6")}, joinOrder=DC24.extra["joinOrder"] + 1, hover=mv.plate_hover())
FR40.extra["skipMates"] = ["37프레임.h2", "37프레임.h14", "37프레임.h19"]   # h2·h14 = 42번 블록 가운데 돌기, h19 = 31번 3단블록 윗돌기(끼워지지만 책 40번 화살표는 모터 돌기 둘뿐, 42번 책에는 구멍 속 돌기가 보인다)
# ── 41 ── 교재 76쪽 41(새 창고 3): 3단블록 둘(돌기 위, 40mm 간격)의 양 끝 돌기에 빨간 15프레임, 위 돌기에 35프레임. 링 8
s41 = SKEL[40]; s41.kw.pop("noPart", None)
s41.note = "[교재 41] 3단블록 둘의 양 끝에 빨간 15프레임을 끼우고, 위 돌기에 35프레임을 끼워요."
_o41 = FR40.extra["joinOrder"] + 1   # 42번에서 37프레임에 얹으므로 그보다 뒤 순서
_RB41 = orient("3단블록", {"돌기면 +z": "위", "홀면 +y": "-Z"})
A41 = s41.place("3단블록", _RB41, (0.0, float(partlib.get("3단블록")["size"][2]) / 2, 0.0), joinOrder=_o41)   # 새 창고 첫 부품(원점, 바닥)
_R15 = np.array([[0.0, 1, 0], [0, 0, 1], [1, 0, 0]])   # 긴 쪽 Z, 구멍 축 X
F41L = s41.recv("15프레임", _R15, {"h1": (A41, "p2")}, joinOrder=_o41 + 1, hover=mv.plate_hover())
B41 = s41.attach("3단블록", _RB41, {"p2": (F41L, "h5")}, joinOrder=_o41)   # 둘째 블록 자리 = 같은 15프레임의 구멍5. 책에서 안 움직이는 바탕이라 안내는 지운다
for _k in ("dir", "marks", "hover"): B41.extra.pop(_k, None)
F41L.extra["marks"].append(rnd(B41.peg("p2")["pos"] + B41.peg("p2")["dir"] * B41.peg("p2")["len"] / 2))
F41R = s41.recv("15프레임", _R15, {"h1": (A41, "p1"), "h5": (B41, "p1")}, joinOrder=_o41 + 1, hover=mv.plate_hover())
PL41 = s41.recv("35프레임", np.array([[0.0, 0, -1], [0, 1, 0], [1, 0, 0]]), {"h1": (A41, "p3"), "h3": (A41, "p5"), "h13": (B41, "p3"), "h15": (B41, "p5")}, joinOrder=_o41 + 1, hover=mv.plate_hover())
PL41.extra["skipMates"] = ["35프레임.h2", "35프레임.h14"]
# ── 42 ── 교재 76쪽 42(창고 2): 41번 조립을 돌려(블록 간격 X) 모터 위 37프레임 칸1·5 줄1·3 에. 기둥은 40번처럼 눕힌 채
s42 = SKEL[41]; s42.kw.pop("noPart", None); s42.kw["madeNoPart"] = True
s42.note = "[교재 42] 41번 조립을 돌려 아래 돌기를 모터 위 37프레임에 끼워요."
_R42 = Ry(-90); _pv42 = A41.p.copy(); _t42 = copy.copy(A41); _t42.R = _R42 @ A41.R
_sh42 = merge_shift(_t42, "p7", FR40, "h15")
_mk42 = {id(_b): [rnd(FR40.hole(_h)["pos"] + np.array([0.0, FR40.hole(_h)["len"] / 2, 0.0])) for _h in _hs] for _b, _hs in ((A41, ("h13", "h15")), (B41, ("h1", "h3")))}
s42.move_made(A.group("41번 조립", [A41, B41, F41L, F41R, PL41]), _R42, pivot=_pv42, shift=tuple(_sh42), dir=[0, 1, 0], hover=mv.plate_hover(), group="mm42", marks=_mk42)
for _q in (A41, B41, F41L, F41R, PL41): _q.extra["settleOrder"] = FR40.extra["joinOrder"] + 1   # 합쳐 오는 묶음이 37프레임보다 뒤 순서 — 화살표가 블록 돌기에서 판 구멍으로(책 42번 촉 = 아래)
# 40·42번 눕힌 기둥(표시용): 기어 T축 둘레로 도는 쪽 = 브래킷 둘(26·27·30번)·큰기어 둘·33~38번 부품. T축·부시·31번 블록·바닥은 그대로
_ax = np.array([T28.p[0], T28.p[1], 0.0]); _RL = Rz(-90)
_lie = [_q for _q in A.parts if _q.step.index in (26, 27, 30, 33, 34, 35, 37, 38)] + [GE29]
for _q in _lie:
    _po = {"p": rnd(_RL @ (_q.p - _ax) + _ax), "r": R_to_euler(_RL @ _q.R)}
    _q.extra.setdefault("poseAt", {}).update({"40": _po, "42": dict(_po)})
# 눕힘을 이동으로도 적는다(화살표 없음) — 띄우는 길 검사는 poseAt 을 안 보고 앞 번호 자리를 장애물로 재서, 이동이 없으면 40번 37프레임이 세운 기둥을 뚫는다고 나온다. 다음 창고 2 번호인 50번에서 다시 세운다(43~49번은 다른 창고라 안 보인다). moveGroup 은 주지 않는다(주면 36·39번의 묶음 이름까지 덮인다)
_lg = A.group("눕힌 기둥", _lie)
s40.move_made(_lg, _RL, pivot=_ax, dir=[0, 1, 0], hover=0.01, noGuide=True)
SKEL[49].move_made(_lg, Rz(90), pivot=_ax, dir=[0, 1, 0], hover=0.01, noGuide=True)
for _n in range(38, 56):   # 창고 2 로 간 37~42번 부품은 다른 창고 번호에서 숨긴다(A3)
    if A.steps[_n - 1].kw.get("slot") != 2:
        A.steps[_n - 1].kw.setdefault("hideMade", {}).update({str(_i): _w for _i, _w in ((37, "37번 기둥 막대(창고 2)"), (38, "38번 센서 판(39번에서 창고 2 로)"), (40, "40번 37프레임(창고 2)"), (41, "41번 조립(42번에서 창고 2 로)")) if _i < _n and not (_i == 38 and _n == 38)})
mv.auto_hover(A)
A.steps[36].cam = (-0.72, 1.17, False, None, None, None); A.steps[36].camSrc = "fit"   # mkfit3d 37_axes.json
A.steps[37].cam = (-0.53, 0.89, False, None, None, None); A.steps[37].camSrc = "fit"   # mkfit3d 38_axes.json
A.steps[38].cam = (-2.29, 1.21, False, None, None, None); A.steps[38].camSrc = "fit"   # mkfit3d 39_axes.json
A.steps[39].cam = (-2.51, 0.81, False, None, None, None); A.steps[39].camSrc = "fit"   # mkfit3d 40_axes.json
A.steps[40].cam = (-0.82, 0.83, False, None, None, None); A.steps[40].camSrc = "fit"   # mkfit3d 41_axes.json
A.steps[41].cam = (-2.45, 0.82, False, None, None, None); A.steps[41].camSrc = "fit"   # mkfit3d 42_axes.json
# ── 43 ── 교재 76쪽 43(새 창고 3): 19프레임 둘(긴 쪽 X, 구멍 축 Z). 뒤 막대 구멍 2·9 에 리벳, 앞 막대를 마주 붙이고, 양쪽 바깥에서 2단블록 돌기 둘을 구멍 7·8 에
s43 = SKEL[42]; s43.kw.pop("noPart", None)
s43.note = "[교재 43] 19프레임에 리벳 둘을 꽂아 다른 19프레임과 마주 붙이고, 양쪽에서 2단블록을 하나씩 꽂아요."
F43 = s43.place("19프레임", Rx(90), (0.0, float(partlib.get("19프레임")["size"][2]) / 2, 0.0))   # 새 창고 첫 부품(원점, 뒤 막대)
RV43 = mv.rivets(s43, F43, ["h2", "h9"], R=Rx(90))
N43 = mv.plate_on_rivets(s43, "19프레임", Rx(90), RV43, ["h2", "h9"])
NB43 = s43.attach("2단블록", np.eye(3), {"p6": (N43, "h7"), "p5": (N43, "h8")}, joinOrder=3)   # 앞(+Z) 블록, 큰 구멍 위
FB43 = s43.attach("2단블록", np.eye(3), {"p3": (F43, "h7"), "p4": (F43, "h8")}, joinOrder=2)   # 뒤(-Z) 블록
# ── 44 ── 교재 76쪽 44(창고 3): 큰기어를 블록 아래에, T축 둘(머리 아래)을 기어 마주 보는 구멍·블록 구멍(칸7 쪽)에, 위에서 부시. 화살표 촉 = T축 위끝(T축 순서가 가장 앞)
s44 = SKEL[43]; s44.kw.pop("noPart", None)
s44.note = "[교재 44] 큰기어를 블록 아래에 대고 T축 둘을 아래에서 끼운 뒤, 위로 나온 끝에 부시를 끼워요."
_gh44 = float(partlib.get("큰기어")["size"][1]); _bot44 = float(NB43.p[1]) - float(partlib.get("2단블록")["size"][1]) / 2
T44 = []
for _b in (NB43, FB43):
    _t = s44.attach("T축", np.eye(3), {"p1": (_b, "h1")}, dir=[0, -1, 0], joinOrder=1)
    _t.extra["headDown"] = True
    mv.slide_end(_t, "-y", -(_bot44 - _gh44), end="+")   # 접시 머리 = 기어 아랫면
    _tp = _t.peg("p1"); _t.extra["pegDepth"] = round(float(np.array(_t.extra["dir"], float) @ (np.array(_t.extra["marks"][0], float) - _tp["pos"])) + _tp["len"] / 2, 3)   # 화살표 꼬리 = 떠 있는 T축 끝
    T44.append(_t)
GE44 = s44.recv("큰기어", np.eye(3), {"h4": (T44[0], "p1"), "h2": (T44[1], "p1")}, dir=[0, -1, 0], against=NB43, joinOrder=2, hover=mv.plate_hover())
for _t in T44: _t.extra["hover"] = mv.plate_hover() + float(partlib.get("T축")["size"][1]) + 4 * hovercheck.MIN_GAP   # 책 44번: T축은 기어보다 더 아래
BU44 = [mv.on_shaft(s44, "부시", _t, "+y", against=_b, joinOrder=2) for _t, _b in zip(T44, (NB43, FB43))]
# ── 45 ── 교재 77쪽 45(새 창고 4): 2단블록 A(긴 쪽 X)의 첫 구멍에, 리벳 둘을 꽂은 2단블록 B(긴 쪽 Z)의 끝 돌기를 앞에서. 리벳은 B 에 꽂힌 채 같이 온다(책)
s45 = SKEL[44]; s45.kw.pop("noPart", None)
s45.note = "[교재 45] 2단블록의 옆 구멍에 리벳 둘을 꽂고, 그 블록의 끝 돌기를 다른 2단블록의 첫째 구멍에 끼워요."
A45 = s45.place("2단블록", orient("2단블록", {"돌기면 +z": "위", "홀면 +y": "+Z"}), (40.0, float(partlib.get("2단블록")["size"][2]) / 2 + 2.0, -90.0))   # 새 창고 첫 부품. 자리 = 49번까지 합친 조립이 앞 번호 몸(제자리)과 안 겹치는 원점 ±100 안(x 40·z -90). +2 = 47번 T축 머리(판 아랫면 밖 2mm, 사용자 지시)가 바닥 아래로 안 가게
R_B45 = orient("2단블록", {"돌기면 +z": "위", "홀면 +y": "-X"})
B45 = s45.attach("2단블록", R_B45, {"p1": (A45, "h2")}, joinOrder=2)   # A 의 -X 구멍(h2)
RV45 = mv.rivets(s45, B45, ["h1", "h2"], R=Rz(90))   # -X 면에서
# ── 46 ── 교재 77쪽 46(창고 4): 검은 27프레임(긴 쪽 X). 45번 조립을 칸1(두 줄 중 뒤 줄 칸1·2 = A, 앞 줄 칸1 = B)에, 새 2단블록을 칸7 두 줄에
s46 = SKEL[45]; s46.kw.pop("noPart", None)
s46.note = "[교재 46] 45번 조립을 27프레임 왼쪽 끝 구멍 셋에 끼우고, 오른쪽 끝에 2단블록 하나를 꽂아요."
P46 = s46.place_by("27프레임", np.eye(3), {"h1": (A45, "p5"), "h2": (B45, "p5")}, joinOrder=2)
C46 = s46.attach("2단블록", R_B45, {"p5": (P46, "h13"), "p6": (P46, "h14")}, joinOrder=3)
_u45 = [A45, B45, *RV45]
_mk45 = {id(A45): join_marks(A45, [P46]), id(B45): join_marks(B45, [P46]), **{id(_r): [] for _r in RV45}}
# ── 47 ── 교재 77쪽 47(창고 3): 44번 조립을 눕혀(막대 긴 쪽 +Z, 두 막대 위아래, T축 가로·기어가 +X) 구멍 1 을 판 칸5 뒤 줄 위에. 판 아래에서 T축
s47 = SKEL[46]; s47.kw.pop("noPart", None)
s47.note = "[교재 47] 44번 조립을 눕혀 흰 막대 끝 구멍을 46번 판 위에 맞추고, 판 아래에서 T축을 끼워요."
# ── 48 ── 49 ──
s48 = SKEL[47]; s48.kw.pop("noPart", None)
s48.note = "[교재 48] 두 번째 27프레임을 블록 돌기와 T축에 맞춰 위에서 끼워요."
s49 = SKEL[48]; s49.kw.pop("noPart", None)
s49.note = "[교재 49] T축 위에 부시를 끼워 고정해요."
mv.auto_hover(A)
for _r in RV45: _r.extra.update({"noGuide": True, "dir": list(B45.extra["dir"]), "hover": B45.extra["hover"]})   # 책 45번: 리벳은 B 에 꽂힌 채 B 와 같이 떠 있다
for _q in _u45 + [P46, C46]: _q.extra["settleOrder"] = 3   # 합쳐 오는 묶음이 받는 쪽보다 뒤(화살표 촉 방향)
s46.move_made(A.group("45번 조립", _u45), np.eye(3), pivot=A45.p.copy(), dir=[0, 1, 0], hover=mv.plate_hover() + float(partlib.get("2단블록")["size"][1]), group="mm46", marks=_mk45)
_u44 = [F43, *RV43, N43, NB43, FB43, *T44, GE44, *BU44]
for _q in _u44: _q.extra["settleOrder"] = 2
_R47 = np.array([[0.0, -1, 0], [0, 0, -1], [1, 0, 0]]); _pv47 = N43.p.copy(); _t47 = copy.copy(N43); _t47.R = _R47 @ N43.R
_sh47 = s47.rest_shift(_t47, "h1", P46, "h9", (0, 1, 0))   # 아래 막대 구멍1 = 판 h9 위, 판 윗면에 닿게
s47.move_made(A.group("44번 조립", _u44), _R47, pivot=_pv47, shift=tuple(_sh47), dir=[0, 1, 0], hover=0.01, group="mm47bar", noGuide=True)
s47.move_made(A.group("46번 조립", _u45 + [P46, C46]), np.eye(3), pivot=P46.p.copy(), dir=[0, 1, 0], hover=0.01, group="mm47base", noGuide=True)   # 창고 4 → 3
T47 = s47.attach("T축", np.eye(3), {"p1": (P46, "h9")}, dir=[0, -1, 0], joinOrder=1)
T47.extra["headDown"] = True
mv.slide_end(T47, "-y", -(float(P46.p[1]) - float(partlib.get("27프레임")["size"][1]) / 2 - head_thickness("T축")), end="+")   # 끝까지 끼움: 머리는 구멍을 못 지나가 판 아랫면에 닿고 머리 두께만 밖에 남는다(2026-12-07)
_tp = T47.peg("p1"); T47.extra["pegDepth"] = round(float(np.array(T47.extra["dir"], float) @ (np.array(T47.extra["marks"][0], float) - _tp["pos"])) + _tp["len"] / 2, 3)
P48 = s48.recv("27프레임", np.eye(3), {"h1": (A45, "p4"), "h3": (A45, "p3"), "h2": (B45, "p4"), "h13": (C46, "p4"), "h14": (C46, "p3")}, joinOrder=4)
P48.extra["hover"] = round(float(T47.p[1]) + float(partlib.get("T축")["size"][1]) / 2 - (float(P48.p[1]) - float(partlib.get("27프레임")["size"][1]) / 2) + mv.plate_hover(), 1)   # T축 위 끝 위로
BU49 = mv.on_shaft(s49, "부시", T47, "+y", against=P48, joinOrder=2)
# ── 50 ── 교재 77쪽 50(창고 2): 49번 조립을 세워(흰 막대 아래·큰기어 맨 아래, T축 머리 면이 +Z) 2단블록 A 끝 돌기를 센서 판 315프레임 칸15 줄2, 리벳 끝을 칸13 줄2 에(-X 에서). 초록 링 2. 가운데 리벳(칸14 줄2)은 책에 화살표가 없다. 기둥 다시 세우기는 위 SKEL[49] 눕힌 기둥 이동
s50 = SKEL[49]; s50.kw.pop("noPart", None); s50.kw["madeNoPart"] = True
s50.note = "[교재 50] 눕혔던 기둥을 다시 세우고, 49번 조립의 블록 끝 돌기와 리벳을 기둥 위쪽 구멍에 끼워요."
_u50 = _u44 + _u45 + [P46, C46, T47, P48, BU49]
_R50 = np.array([[-1.0, 0, 0], [0, 0, -1], [0, -1, 0]]); _t50 = copy.copy(A45); _t50.R = _R50 @ A45.R
_sh50 = merge_shift(_t50, "p1", FR38, "h44")
s50.move_made(A.group("49번 조립", _u50), _R50, pivot=A45.p.copy(), shift=tuple(_sh50), dir=[-1, 0, 0], hover=mv.plate_hover(), group="mm50")
for _q in _u50: _q.extra["settleOrder"] = FR38.extra["settleOrder"] + 1   # 합쳐 오는 묶음이 기둥 판보다 뒤 순서(화살표 촉 = 기둥 구멍, 39·42번과 같다)
RV45[1].extra["skipMates"] = ["리벳.p2"]   # 책 50번: 가운데 리벳(315프레임 칸14 줄2)에는 화살표가 없다
mv.auto_hover(A)
for _n in range(45, 56):   # 43·44번 조립(창고 3)은 창고 4 번호에서 숨긴다(A3)
    if A.steps[_n - 1].kw.get("slot") == 4: A.steps[_n - 1].kw.setdefault("hideMade", {}).update({"43": "43번 조립(창고 3)", "44": "44번 조립(창고 3)"})
for _n in range(51, 56):   # 50번에서 창고 2 로 간 43~49번 조립은 다른 창고 번호에서 숨긴다(A3)
    if A.steps[_n - 1].kw.get("slot") != 2: A.steps[_n - 1].kw.setdefault("hideMade", {}).update({str(_i): "43~49번 조립(50번에서 창고 2 로)" for _i in range(43, 50)})
A.steps[49].cam = (-0.87, 1.35, False, None, None, None); A.steps[49].camSrc = "fit"   # mkfit3d 50_axes.json
A.steps[42].cam = (0.75, 0.9, False, None, None, None); A.steps[42].camSrc = "fit"   # mkfit3d 43_axes.json
A.steps[43].cam = (0.84, 0.85, False, None, None, None); A.steps[43].camSrc = "fit"   # mkfit3d 44_axes.json
A.steps[44].cam = (-0.68, 0.86, False, None, None, None); A.steps[44].camSrc = "fit"   # mkfit3d 45_axes.json
A.steps[45].cam = (-0.69, 0.73, False, None, None, None); A.steps[45].camSrc = "fit"   # mkfit3d 46_axes.json
A.steps[46].cam = (-0.74, 0.85, False, None, None, None); A.steps[46].camSrc = "fit"   # mkfit3d 47_axes.json
A.steps[47].cam = (-0.74, 0.78, False, None, None, None); A.steps[47].camSrc = "fit"   # mkfit3d 48_axes.json
A.steps[48].cam = (-0.77, 0.8, False, None, None, None); A.steps[48].camSrc = "fit"   # mkfit3d 49_axes.json
# ── 51 ── 교재 78쪽 51(창고 2): 바닥 끝 회색 37프레임(20번)에 위에서 2단블록 둘(긴 쪽 X, 칸6·7 의 줄1·줄3)과 3단블록(긴 쪽 Z, 칸1 줄1·3). 링 6·화살표 6, 3단블록 가운데 돌기(칸1 줄2)는 책에 화살표가 없다
s51 = SKEL[50]; s51.kw.pop("noPart", None)
s51.note = "[교재 51] 바닥 끝의 회색 판에 2단블록 둘과 3단블록 하나를 위에서 끼워요. 옆 돌기는 2단블록이 앞뒤 끝, 3단블록이 좌우 끝을 향해요."
_o51 = max(P37.extra.get("joinOrder", 0), P37.extra.get("settleOrder", 0)) + 1   # 받는 판보다 뒤 순서(화살표 촉 = 판 구멍)
R_B51 = orient("2단블록", {"돌기면 +z": "위", "홀면 +y": "+Z"})
for _r in (3, 1): mv.pegs_into(s51, "2단블록", R_B51, P37, [(6, _r), (7, _r)], hole_face="+y", pegs=["p5", "p6"], joinOrder=_o51)
T51 = mv.pegs_into(s51, "3단블록", orient("3단블록", {"돌기면 +z": "위", "홀면 +y": "-X"}), P37, [(1, 1), (1, 3)], hole_face="+y", pegs=["p7", "p8"], joinOrder=_o51)
T51.extra["skipMates"] = ["3단블록.p6"]
A.steps[50].cam = (2.48, 0.70, False, None, None, None); A.steps[50].camSrc = "fit"   # mkfit3d 51_axes.json
# ── 52 ── 교재 78쪽 52(새 창고 3): 중간바퀴에 허브 쪽(+Z)에서 축을 끼우고, 그 축 끝으로 37프레임(칸5 줄2 — 책 링이 7칸 중 다섯째, cellmap)과 부시, 반대쪽(-Z) 끝에 부시. 축 방향 = 책 그대로 가로(+Z), 53번에서 세운다
s52 = SKEL[51]; s52.kw.pop("noPart", None)
s52.note = "[교재 52] 중간바퀴 허브 쪽에서 축을 끼운 뒤, 그 축 끝에 37프레임과 빨간 부시를 차례로 끼우고, 반대쪽 축 끝에도 빨간 부시를 끼워요. 37프레임은 가운데가 아니라 한쪽 끝에서 셋째 칸 구멍이에요."
WH52 = s52.place("중간바퀴", orient("중간바퀴", {"홀면 -y": "+Z"}), (0.0, float(partlib.get("중간바퀴")["size"][0]) / 2, 0.0))   # 새 창고 첫 부품(원점, 바닥). 허브가 면까지 나온 -y 면이 판 쪽(+Z)
AX52 = s52.attach("축", Rx(-90), {"p1": (WH52, "h1")}, dir=[0, 0, 1], joinOrder=1)   # 사용자 지시 2026-12-07: 축은 조립 전 모습(바퀴 밖에 띄움)으로 시작해 허브 쪽에서 끼운다
mv.slide_end(AX52, "+z", float(WH52.p[2]) + float(partlib.get("중간바퀴")["size"][1]) / 2 + 20.5)   # 다 끼운 자리: 바퀴 허브 쪽 면 밖 20.5(이 조립도 고유 사실, 진행기록)
_ap = AX52.peg("p1"); AX52.extra["pegDepth"] = round(float(np.array(AX52.extra["dir"], float) @ (np.array(AX52.extra["marks"][0], float) - _ap["pos"])) + _ap["len"] / 2, 3)   # 안내점에서 축 안쪽 끝까지(T47 과 같은 식)
AX52.extra["hover"] = round(AX52.extra["pegDepth"] + hovercheck.MIN_GAP, 1)   # 안쪽 끝이 바퀴 면 밖으로 빠지는 만큼 + 최소 간격
PL52 = s52.recv("37프레임", Rx(-90), {"홀면 -y 열5·줄2": (AX52, "p1")}, dir=[0, 0, 1], against=WH52, joinOrder=2)
mv.on_shaft(s52, "부시", AX52, "+z", against=PL52, joinOrder=3)
mv.on_shaft(s52, "부시", AX52, "-z", against=WH52, joinOrder=2, hover=mv.plate_hover())   # 바퀴 뒤 부시는 책처럼 바퀴에 안 가리게(자동 띄움으로는 타이어 뒤에 숨는다)
for _n in range(52, 56):   # 51번 블록(창고 2)은 다른 창고 번호에서 숨긴다(A3)
    if A.steps[_n - 1].kw.get("slot") != 2: A.steps[_n - 1].kw.setdefault("hideMade", {})["51"] = "51번 블록(창고 2)"
mv.auto_hover(A)
A.steps[51].cam = (0.73, 0.79, False, None, None, None); A.steps[51].camSrc = "fit"   # mkfit3d 52_axes.json
# ── 53 ── 교재 78쪽 53(창고 2): 52번 조립을 세워(축 세로·바퀴 위·판 아래) 판 구멍 칸1·6·7 의 줄1·줄3 을 51번 블록 윗돌기 6개에. 링·화살표 6, 3단블록 가운데 윗돌기(칸1 줄2)는 책에 화살표가 없다
s53 = SKEL[52]; s53.kw.pop("noPart", None); s53.kw["madeNoPart"] = True
s53.note = "[교재 53] 바퀴 조립을 세워(바퀴가 위, 판이 아래) 판 구멍을 51번 블록 윗돌기 6개에 끼워요."
_R53 = Rx(90); _t53 = copy.copy(PL52); _t53.R = _R53 @ PL52.R
_sh53 = -merge_shift(T51, "p3", _t53, asmlib._item(_t53, "홀면 -y 열1·줄1", "홀")[0])   # 판 칸1 줄1 구멍 ← 3단블록 윗돌기
PL52.extra["skipMates"] = ["37프레임." + asmlib._item(_t53, "홀면 -y 열1·줄2", "홀")[0]]
_hv53 = mv.plate_hover() + float(partlib.get("2단블록")["size"][2]); _pv53 = PL52.p.copy()   # 띄움: 책 판 구멍 링 ↔ 블록 돌기 링의 세로 거리와 같다(53_P 투영 62mm)
_t53.p = _pv53 + _sh53
_mk53 = [_m for _m in join_marks(_t53, list(s51.parts)) if abs(_m[2] - float(T51.p[2])) > 1 or abs(_m[0] - float(T51.p[0])) > 1]   # 3단블록 가운데 돌기(칸1 줄2)는 뺀다
s53.move_made(A.group("52번 바퀴·축·부시", [_q for _q in s52.parts if _q is not PL52]), _R53, pivot=_pv53, shift=tuple(_sh53), dir=[0, 1, 0], hover=_hv53, group="mm53", noGuide=True)   # 판에 꽂힌 채 같이 온다(책 화살표 없음)
s53.move_made(A.group("52번 판", [PL52]), _R53, pivot=_pv53, shift=tuple(_sh53), dir=[0, 1, 0], hover=_hv53, group="mm53", marks={id(PL52): _mk53}, recv=[PL52])
A.steps[52].cam = (-0.53, 0.70, False, None, None, None); A.steps[52].camSrc = "fit"   # mkfit3d 53_axes.json
# ── 54 ── 교재 78쪽 54(창고 2): 메인보드를 흰 59프레임 칸5 줄1·3 에(버튼이 앞 −Z, 금색 단자가 뒤 — 드롭체커 33번 규칙), LED센서를 검은 713프레임 칸1 줄1·3 에(렌즈 끝이 뒤 +Z, 글자 끝이 앞). 링 4(54_P 투영: 흰 판 (10,−27.5)(10,−7.5), 검은 판 (−70,12.5)(−70,32.5))
s54 = SKEL[53]; s54.kw.pop("noPart", None)
s54.note = "[교재 54] 메인보드를 흰 판 가운데 줄 구멍 둘에 얹고(노란 버튼이 앞쪽), LED센서를 검은 판 끝 줄 구멍에 위에서 끼워요."
_R54 = np.diag([-1.0, 1.0, -1.0])   # y 축 180°: 모델 +z(메인보드 버튼 쪽·센서 글자 끝) → −Z(앞)
_o54 = max(max(_h.extra.get("joinOrder", 0), _h.extra.get("settleOrder", 0)) for _h in (A.steps[17].parts[4], A.steps[18].parts[0])) + 1   # 받는 판보다 뒤 순서(화살표 촉 = 판 구멍)
mv.pegs_into(s54, "메인보드", _R54, A.steps[17].parts[4], [(5, 3), (5, 1)], hole_face="+y", pegs=["p1", "p2"], joinOrder=_o54)
LED54 = mv.pegs_into(s54, "LED센서", _R54, A.steps[18].parts[0], [(1, 3), (1, 1)], hole_face="+y", pegs=["p1", "p3"], joinOrder=_o54)
LED54.extra["skipMates"] = ["LED센서.p2"]   # 책 54번: 가운데 돌기에는 화살표가 없다
mv.auto_hover(A)
A.steps[53].cam = (-2.29, 0.73, False, None, None, None); A.steps[53].camSrc = "fit"   # mkfit3d 54_axes.json
# ── 55 ── 교재 78쪽 55(창고 2, 완성): 새 3D 부품 없음 — 3P 케이블 2·리모컨은 3D 모델이 없어 설명으로만(드롭체커 34·35번 방식)
s55 = SKEL[54]; s55.kw["madeNoPart"] = True
s55.note = "[교재 55] 3P 케이블로 IR센서는 INPUT A, LED센서는 OUTPUT 1 에 연결하고, DC모터 선은 메인보드 오른쪽에 연결해요. (케이블·리모컨은 3D 모델이 없어 그리지 않아요.)"
A.steps[54].cam = (-2.34, 0.78, False, None, None, None); A.steps[54].camSrc = "eye"   # mkfit3d 시도 4.34px(기준 미달) 값 — 54번 구도와 같다
floor_lift_all(A)   # 판 아래로 나오는 축 조립이 바닥 밑이면 그 번호(와 같은 창고의 뒤 번호) 화면 전체를 올린다(G24)
A.meta["lift"]["56"] = A.meta["lift"]["55"]   # 완성 화면(번호 len+1)도 55번만큼 올린다 — 화면은 def.lift[56] 을 읽는데 큐보 floor_lift_all 은 안 넣어 72mm 낮게 그려지고 '≠ 도구-화면' 파랑이 됐다
# ── 부품 체크(03 B, 2026-10-18): 번호별 새 부품(교재 69~78쪽 번호별 그림에서 읽음). "(추정)" = 그림만으로 블록 단 수(2단·3단)가 덜 확실 — 그 번호를 만들 때 확정한다. 합계는 LIST 와 대조해 전부 맞다(2단블록 12·3단블록 13 은 4·5번 블록 읽기를 그렇게 정했을 때).
USED = {1: "2단블록 2", 2: "3단블록 1, 215프레임 1, 리벳 1", 3: "215프레임 1, 리벳 1", 4: "3단블록 2, 2단블록 1 (추정)", 5: "315프레임 1, 39프레임 1, 3단블록 2 (추정)", 6: "축 1, 작은기어 1, 부시 1", 7: "큰기어 1",
        8: "17프레임 1, 15프레임 1, 3단블록 2", 9: "T축 1", 10: "315프레임 1, 39프레임 1", 11: "작은기어 1, 부시 2", 12: "없음(합치는 단계 3 + 11)", 13: "15프레임 1", 14: "고무밴드 1 (3D 모델 없음)", 15: "115프레임 1, 리벳 2",
        16: "고무밴드 1 (3D 모델 없음, 고무줄 장전)", 17: "59프레임 1, 19프레임 1, 리벳 2", 18: "59프레임 1, 리벳 4", 19: "713프레임 1, 8볼트 1, 너트 1, 리벳 2", 20: "37프레임 1, 35프레임 1, 리벳 3", 21: "8볼트 1, 너트 1, 리벳 2",
        22: "39프레임 1, 리벳 4", 23: "39프레임 1, 12볼트 1, 너트 1, 리벳 4", 24: "DC모터 1", 25: "37프레임 1, 작은기어 1, T축 1", 26: "25프레임 2, 2열브라켓 2, 8볼트 2, 너트 2, 리벳 4", 27: "큰기어 1, 12볼트 1, 너트 1, 리벳 2",
        28: "T축 1, 부시 1", 29: "큰기어 1, T축 1, 부시 1", 30: "12볼트 1, 너트 1, 리벳 2", 31: "3단블록 1, 부시 1", 32: "없음(합치는 단계 28 + 31)", 33: "27프레임 1, 3단블록 1, 12볼트 1, 너트 1, 리벳 2", 34: "8볼트 2, 너트 2, 리벳 4",
        35: "315프레임 1, 3단블록 1, 2단블록 2", 36: "없음(합치는 단계 34 + 35)", 37: "115프레임 2, 리벳 2", 38: "315프레임 1, 35프레임 1, IR센서 1, 8볼트 1, 너트 1, 리벳 2", 39: "없음(합치는 단계 37 + 38)", 40: "37프레임 1",
        41: "35프레임 1, 3단블록 2, 15프레임 2", 42: "없음(합치는 단계)", 43: "19프레임 2, 2단블록 2, 리벳 2", 44: "큰기어 1, T축 2, 부시 2", 45: "2단블록 2, 리벳 2", 46: "27프레임 1, 2단블록 1", 47: "T축 1", 48: "27프레임 1", 49: "부시 1",
        50: "없음(합치는 단계)", 51: "2단블록 2, 3단블록 1", 52: "중간바퀴 1, 축 1, 부시 2, 37프레임 1", 53: "없음(합치는 단계)", 54: "메인보드 1, LED센서 1", 55: "3P 케이블 2, 리모컨 1 (완성: IR센서 INPUT A·LED OUTPUT 1 연결, DC모터는 메인보드 오른쪽, 3D 모델 없음)"}
for _i, _u in USED.items():
    _NL = chr(10); _pp = A.steps[_i - 1].note.split(_NL + "▣ 사용 부품:")
    _tail = (_NL + _pp[1].split(_NL, 1)[1]) if len(_pp) > 1 and _NL in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + _NL + "▣ 사용 부품: " + _u + _tail
import stepchecks; stepchecks.apply(A, "autotarget")   # 모든 번호를 만든 뒤에 돌려야 번호 설명 끝에 작업 점검 블록이 붙는다(2026-10-19 수정: 전에는 파일 맨 앞, 1번도 채우기 전에 있어 모든 번호가 noPart 상태로 건너뛰어졌다 — 작업점검 블록이 하나도 안 붙던 원인)
A.meta["finalSlot"] = 0   # 완성 화면 = 창고 0 (관리자 지시 2026-10-04, 다른 큐보 조립도와 같다)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("autotarget_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    import os
    _df = json.load(open("autotarget_def.json", encoding="utf-8")) if os.path.exists("autotarget_def.json") else {}
    if A.meta.get("lift"): _df["lift"] = A.meta["lift"]   # 검사(check_local)가 단계별로 띄운 값을 반영해 바닥 아래 여부를 잰다
    json.dump(_df, open("autotarget_def.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("autotarget_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
