# 큐보 4권 장갑차(교재 82~88쪽) — 조립 프로그램(asmlib)으로 만든다.
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 33개 종류):
#   2단블록 11
#   3단블록 11
#   17프레임 2
#   115프레임 1
#   27프레임 2
#   35프레임 2
#   37프레임 4
#   39프레임 2
#   315프레임 2
#   515프레임 2
#   713프레임 1
#   리벳 14
#   부시 10
#   T축 2
#   축 4
#   2열브라켓 2
#   작은기어 2
#   큰기어 2
#   DC모터 2
#   메인보드 1
#   리모컨 1
#   고무밴드 4
#   중간바퀴 2
#   스프라켓 2
#   캐터필러 28
#   너트 4
#   8볼트 4
#   서보모터 1
#   서보고정볼트 2
#   리튬인산철 SET 1
#   기어 프레임 1
#   메타 모터혼 1
#   5볼트 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib import *
from asmlib import head_thickness

A = Asm("cubo-4-apc", "장갑차", "교재 82~88쪽 · 장갑차 (1~36단계)", camera={"target": [75, 50, -63], "radius": 470, "theta": 2.2, "phi": 1.0},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("apc_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("apc_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.

_PAGE = {1: 82, 2: 82, 3: 83, 4: 83, 5: 83, 6: 83, 7: 83, 8: 83, 9: 84, 10: 84, 11: 84, 12: 84, 13: 84, 14: 84, 15: 85, 16: 85, 17: 85, 18: 85, 19: 85, 20: 85, 21: 86, 22: 86, 23: 86, 24: 86, 25: 86, 26: 86, 27: 87, 28: 87, 29: 87, 30: 87, 31: 87, 32: 87, 33: 88, 34: 88, 35: 88, 36: 88}
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True) for _n in range(1, 37)]
for _k in range(1, 37): A.steps[_k - 1].cam = (-0.79, 0.95, False, None, None, None); A.steps[_k - 1].camSrc = "guess"

import moves as mv

# ── 1 ── 교재 82쪽 1번: 315프레임(1장, 눕힘)에 3단블록 2개(1열·5열, 아래 돌기)를 끼운 모습 → 35프레임을 블록 윗돌기(줄1·줄3)에 끼운다(화살표 4개). 1~7번 2개 만들기 = 한 벌만.
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 315프레임에 끼운 3단블록 2개(1열·5열) 위에 35프레임을 끼운다. (1~7번은 2개 만들기)"
F1 = s1.place("315프레임", np.eye(3), (0, 2.5, 0))
R_BK = orient("3단블록", {"돌기면 +z": "위", "홀면 +y": "-X"})   # 윗돌기 위, 긴 축이 판 폭(Z)
b1 = mv.pegs_into(s1, "3단블록", R_BK, F1, ["h1", "h2", "h3"], pegs=["p7", "p6", "p8"], hole_face="+y", hover=0.01)
b5 = mv.pegs_into(s1, "3단블록", R_BK, F1, ["h13", "h14", "h15"], pegs=["p7", "p6", "p8"], hole_face="+y", hover=0.01)
for _b in (b1, b5):
    _b.extra["joinOrder"] = 1
    _b.extra["skipMates"] = ["3단블록.p4"]   # 가운데 돌기는 35프레임에 들어가지만 책이 화살표를 그리지 않는다(화면의 부품 이름은 번호 없이 비교)
P1 = s1.recv("35프레임", np.eye(3), {"h1": (b1, "p3"), "h3": (b1, "p5"), "h13": (b5, "p3"), "h15": (b5, "p5")}, joinOrder=2)
A.steps[0].cam = (-0.61, 0.75, False, None, None, None); A.steps[0].camSrc = "fit"

# ── 2 ── 교재 82쪽 2번: DC모터(십자 있는 끝 +X·케이블 -X, 옆 돌기 2개 앞 +Z)를 315 가운데 줄 6열·10열에, 3단블록(윗돌기 위, 폭 3줄)을 끝에서 2칸(14열) 줄1·줄3에 끼운다(화살표 4개). 1~7번 2개 만들기 = 한 벌만.
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 315프레임 가운데 줄 6·10열에 DC모터를, 끝에서 2칸 자리에 3단블록을 끼운다. (모터 방향 주의, 1~7번은 2개 만들기)"
R_MOT = orient("DC모터", {"홀면 -y": "위", "돌기면 -x": "+Z"})   # 십자 있는 끝 +X, 케이블 -X, 옆 돌기 2개 +Z
m1 = mv.pegs_into(s2, "DC모터", R_MOT, F1, ["h17", "h29"], pegs=["p1", "p2"], hole_face="+y")
b14 = mv.pegs_into(s2, "3단블록", R_BK, F1, ["h40", "h41", "h42"], pegs=["p7", "p6", "p8"], hole_face="+y")
b14.extra["skipMates"] = ["3단블록.p6"]   # 가운데 줄 돌기는 315에 들어가지만 책이 화살표를 그리지 않는다
A.steps[1].cam = (-0.24, 0.86, False, None, None, None); A.steps[1].camSrc = "fit"

# ── 3 ── 교재 83쪽 3번: 2번까지의 조립을 세운다(윗면 +Y → 앞 +Z, 모터 -Z 옆 돌기가 위). 큰기어에 꿴 긴 축을 뒤에서 315 가운데 줄 12열(h35, 모터 십자 9열에서 +X 30mm = 큰기어-작은기어 중심 거리)에 통과시키고 앞(모터 쪽)에서 부시를 끼운다. 2개 만들기 = 한 벌만.
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 조립을 세우고, 뒤에서 큰기어를 끼운 긴 축을 315프레임 12열 가운데 구멍에 통과시킨 뒤 앞에서 부시를 끼운다. (1~7번은 2개 만들기)"
_built3 = [F1, b1, b5, P1, m1, b14]
# 세운 뒤 가장 낮은 점(앞 번호 조립의 +z 끝, 12열 큰기어의 반지름 중 큰 쪽)이 바닥에 닿는 높이
_dy3 = max(max(float(mv._box(_q)[1][2]) for _q in _built3), partlib.get("큰기어")["size"][0] / 2.0)
s3.move_made(A.group("2번까지", _built3), Rx(90), pivot=np.zeros(3), shift=(0.0, _dy3, 0.0), hover=0.01, group="mm3", noGuide=True)   # 책 3번은 이미 세운 모습 — 이 이동에는 화살표 없음
AX3 = s3.attach("축", Rx(90), {"p1": (F1, "h35")}, dir=[0, 0, -1], hostPose=True, joinOrder=1)
_h35 = F1.hole("h35")
_end3 = float(_h35["pos"][2]) + _h35["len"] / 2 + partlib.get("부시")["size"][1]   # 축의 앞 끝 = 부시 바깥 면(315 앞면 + 부시 두께)
mv.slide_end(AX3, "+z", _end3)
AX3.extra["pegDepth"] = round(_end3 - (float(_h35["pos"][2]) - _h35["len"] / 2), 3)
AX3.extra["horizontal"] = True
GE3 = mv.on_shaft(s3, "큰기어", AX3, "-z", R=euler_to_R([90, 0, 0]), hole="h3", against=F1, hostPose=True, joinOrder=1)
GE3.extra["noGuide"] = True; GE3.extra.pop("marks", None)   # 책 3번: 큰기어는 이미 축에 꿰어 뒤에 떠 있다 — 초록 선은 축 앞 끝(= 큰기어 앞면) → 315 구멍 하나뿐이라 큰기어 자기 화살표는 없다
BU3 = mv.on_shaft(s3, "부시", AX3, "+z", against=F1, hostPose=True, joinOrder=2)
A.steps[2].cam = (0.50, 0.81, False, None, None, None); A.steps[2].camSrc = "fit"

# ── 4 ── 교재 83쪽 4번: 3번까지를 세로축으로 180° 돌린다(책 "3 돌리기" — 큰기어·긴 축이 카메라 앞). T축(머리 있는 축)을 작은기어에 꿰어 315 가운데 줄 모터 십자 자리(h26)를 지나 DC모터 십자 소켓에 꽂는다. 2개 만들기 = 한 벌만.
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 조립을 돌린 뒤, 작은기어를 끼운 T축을 315프레임 구멍을 지나 DC모터 십자 축에 조립한다. 작은기어는 큰기어와 맞물린다. (1~7번은 2개 만들기)"
s4.kw["bookMark"] = {"type": "rotate", "label": "3 돌리기"}   # 책 4번 왼쪽 위 파란 곡선 화살표 "3 돌리기"
s4.move_made(A.group("3번까지", _built3 + [AX3, GE3, BU3]), Ry(180), hover=0.01, group="mm4", noGuide=True)
T4 = s4.attach("T축", Rx(-90), {"p1": (m1, "cross")}, dir=[0, 0, 1], hostPose=True, horizontal=True, joinOrder=2)
_h26 = F1.hole("h26")
mv.slide_end(T4, "+z", float(_h26["pos"][2]) + _h26["len"] / 2 + partlib.get("작은기어")["size"][1] + head_thickness("T축"))   # T축 머리 밑면 = 315 앞면 + 작은기어 두께(K0: 머리는 기어 구멍을 못 지난다)
GR4 = mv.on_shaft(s4, "작은기어", T4, "+z", R=euler_to_R([90, 0, 0]), against=F1, hostPose=True, joinOrder=1)
_R4, _ = mv.mesh_gear(GR4.R, GR4.p, GE3.R, GE3.p)   # 큰기어와 이가 엇갈리게(T축도 같은 각도)
T4.R = _R4 @ GR4.R.T @ T4.R; GR4.R = _R4
_front = float(_h26["pos"][2]) + _h26["len"] / 2   # 책 초록 링 = 315 앞면 h26 구멍
T4.extra["marks"] = [rnd(np.array([_h26["pos"][0], _h26["pos"][1], _front]))]
T4.extra["pegDepth"] = round(_front - (float(T4.p[2]) - partlib.get("T축")["size"][1] / 2), 3)   # 화살표 꼬리 = 뜬 T축 끝(링에서 제자리 T축 끝까지 깊이)
A.steps[3].cam = (0.45, 0.83, False, None, None, None); A.steps[3].camSrc = "fit"

# ── 5 ── 교재 83쪽 5번: 창고 2에서 새 덩어리. 3단블록 2개(긴 축 세로, 앞 돌기 +Z, 구멍면 ±X)가 바탕, 39프레임(세움, 홀면 ±Z)이 +Z에서 와서 블록 앞 돌기 위·아래(1열·9열의 줄1·줄3)에 끼워진다(화살표 4개). 1~7번 2개 만들기 = 한 벌만.
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.kw["slot"] = 2; s5.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 5)}   # 창고 2 새 덩어리 — auto_hover·recenter_set 이 앞 번호를 장애물·중심 계산에 넣지 않게 미리 적는다(04 창고 정리와 같은 값)
s5.note = "[교재 5] 39프레임 뒤에 3단블록 2개를 세워 끼운다. 블록의 앞 돌기 위·아래를 프레임 1열·9열의 1줄·3줄에 끼운다. (1~7번은 2개 만들기)"
R_B5 = orient("3단블록", {"돌기면 +z": "+Z", "홀면 +y": "-X"})   # 긴 축 세로(p3 위·p5 아래), 앞 돌기 +Z
R_F5 = Rx(90)   # 39프레임 세움(열 = X, 줄1 = 위)
_T5 = Part("39프레임", R_F5, (0.0, partlib.get("3단블록")["size"][0] / 2.0, 0.0), s5)   # 자리 계산용(부품에 넣지 않는다): 블록이 바닥에 서는 높이 = 블록 긴 길이의 절반
bL5 = s5.attach("3단블록", R_B5, {"p3": (_T5, "h1"), "p5": (_T5, "h3")}, hover=0.01, joinOrder=1)
bR5 = s5.attach("3단블록", R_B5, {"p3": (_T5, "h25"), "p5": (_T5, "h27")}, hover=0.01, joinOrder=1)
for _b in (bL5, bR5):
    _b.extra["noGuide"] = True; _b.extra.pop("marks", None)   # 블록이 바탕 — 움직이는 것은 39프레임
    _b.extra["skipMates"] = ["3단블록.p4"]   # 가운데 돌기는 프레임에 들어가지만 책이 화살표를 그리지 않는다
P5 = s5.recv("39프레임", R_F5, {"h1": (bL5, "p3"), "h3": (bL5, "p5"), "h25": (bR5, "p3"), "h27": (bR5, "p5")}, joinOrder=2,
             hover=float(partlib.get("3단블록")["size"][0]) + 20.0)   # G1c: 블록의 앞 돌기 면이 책 시점에서 프레임에 가리지 않게 — 블록 긴 길이 + auto_hover 여유 20(자동 25mm 는 블록 돌기를 가린다)
A.steps[4].cam = (-0.49, 1.15, False, None, None, None); A.steps[4].camSrc = "fit"

mv.auto_hover(A)
GE3.extra["hover"] = round(AX3.extra["hover"] - (_end3 - (float(_h35["pos"][2]) - _h35["len"] / 2)), 3)   # 뜬 모습에서 큰기어 앞면 = 축 앞 끝(책 3번: 축이 큰기어에 꿴 채 뒤에 떠 있다). noGuide 부품은 auto_hover 가 건너뛴다
mv.recenter_set(A, [5], slot=2)   # 창고 2 새 덩어리를 원점 가운데로(A4)

# ── 6 ── 교재 83쪽 6번: 창고 2의 5번 덩어리(39프레임 + 3단블록 2)를 창고 1로 가져와 315 큰기어 쪽(+Z)에 붙인다. 블록 뒤 돌기(p7·p8)가 315의 원래 15열(h43·h45)·7열(h19·h21) 1·3줄에 들어가고, 긴 축(12열)은 39프레임 4열 가운데 줄 구멍을 지난다(책 링 cellmap: 315 1·9칸, 39 4칸 2줄). 화살표 5개.
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 5번에서 만든 39프레임 덩어리를 315프레임의 큰기어 쪽에 붙인다. 블록의 뒤 돌기를 315프레임 1줄·3줄에 끼우고, 긴 축은 39프레임 구멍을 지난다. (1~7번은 2개 만들기)"
s6.kw["madeNoPart"] = True
for _b in (bL5, bR5): _b.extra["skipMates"] = ["3단블록.p4", "3단블록.p6"]   # 가운데 돌기는 앞뒤 모두 책 화살표가 없다(화면은 안내점이 아니라 맞물림으로 화살표를 그린다)
_sh6 = merge_shift(bL5, "p7", F1, "h43")   # 합치는 이동량 = 연결점에서 계산(손값 없음)
_tip6 = AX3.peg("p1")["pos"] - AX3.peg("p1")["dir"] * AX3.peg("p1")["len"] / 2   # 긴 축의 +Z 끝
_back6 = P5.world("hole", [c for c in P5.conn["holes"] if c["id"] == "h11"][0])   # 39프레임 4열 가운데 줄 구멍
_hv6 = round(float(_tip6[2] - (_back6["pos"][2] + _sh6[2] - _back6["len"] / 2)) + float(partlib.get("3단블록")["size"][0]), 2)   # 뜬 39프레임 뒷면이 축 끝보다 블록 긴 길이만큼 앞 — 책 시점에서 축 끝과 화살표가 프레임 윗변에 가리지 않게(5번과 같은 기준)
_mk6 = {id(P5): [rnd(_tip6)]}
for _b, _hs in ((bL5, ("h43", "h45")), (bR5, ("h19", "h21"))):
    _mk6[id(_b)] = [rnd(F1.hole(_h)["pos"] - _b.peg(_p)["dir"] * F1.hole(_h)["len"] / 2) for _p, _h in zip(("p7", "p8"), _hs)]   # 초록 링 = 315 앞면 구멍
s6.move_made(A.group("5번 덩어리", [bL5, bR5, P5]), np.eye(3), pivot=np.zeros(3), shift=tuple(float(v) for v in _sh6), dir=[0, 0, 1], hover=_hv6, group="mm6", marks=_mk6, recv=[P5])
A.steps[5].cam = (-0.47, 1.16, False, None, None, None); A.steps[5].camSrc = "fit"

# ── 7 ── 교재 83쪽 7번: 39프레임(4열 가운데 줄) 밖으로 나온 긴 축 끝에 부시 1개를 끼운다(좁은 쪽이 판, 화살표 1개). 그 뒤 "1~7번 2개 만들기" = 1~7번 전부를 복사해 둔 둘째 벌(9번부터 보임).
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 39프레임 밖으로 나온 긴 축 끝에 부시를 끼운다. (1~7번은 2개 만들기)"
BU7 = mv.on_shaft(s7, "부시", AX3, "+z", against=P5, hostPose=True, joinOrder=1)
_h7 = P5.world("hole", [c for c in P5.conn["holes"] if c["id"] == "h11"][0])   # 긴 축이 지나는 39프레임 4열 가운데 줄 구멍
_face7 = float(_h7["pos"][2]) + _h7["len"] / 2   # 39프레임 앞면
_tip7 = float(AX3.peg("p1")["pos"][2] - AX3.peg("p1")["dir"][2] * AX3.peg("p1")["len"] / 2)   # 긴 축 앞 끝
BU7.extra["hover"] = round(2.0 * (_tip7 - _face7), 2)   # 책 7번: 부시가 축 끝에서 축 나온 길이만큼 더 앞에 뜬다(계산값)
A.steps[6].cam = (-0.54, 1.01, False, None, None, None); A.steps[6].camSrc = "fit"
# 둘째 벌(1~7번): 첫째 벌의 좌우 거울상(책 9번: 두 긴 축은 바깥, 모터는 마주 봄, 케이블·315 끝 방향은 같음)으로 복사해 창고 2에 보관, 9번부터 보인다.
#   거울면 Z = 8번 37프레임 2장의 가운데 → 둘째 벌 모터 윗돌기는 판의 뒤에서 2번째 줄, 블록 윗돌기는 마지막 줄 구멍(판 두께 방향 손값 없음)
_h5 = [c for c in partlib.get("37프레임")["holes"] if c["id"] == "h5"][0]   # 거울면: 8번 판의 h5 가 첫째 벌 모터 p4 에 올 때의 판 가운데 Z
_zm = float(m1.peg("p4")["pos"][2]) - float((Ry(90) @ np.array(_h5["pos"], float))[2])
_unit7 = _built3 + [AX3, GE3, BU3, T4, GR4, bL5, bR5, P5, BU7]
_MIR7 = (2, _zm)
C7 = s7.copy_to_slot(A.group("1~7번 둘째 벌", _unit7), 2, "둘째 벌(1~7번)", until=9, current=True, shift=(0, 0, 0), mirror=_MIR7)
for _p in C7.parts: _p.extra["showFrom"] = 9   # 9번부터 받침으로 보인다(hidecheck)

# ── 8 ── 교재 83쪽 8번: 37프레임 2장(눕힘, 긴 축 앞뒤 Z, 3열x7줄, 줄1 = 앞)을 위에서 끼운다(화살표 3개). 왼쪽 판 가운데 열·앞에서 2번째 줄 = DC모터 윗돌기 왼쪽, 오른쪽 판 왼쪽 열 2번째 줄 = 모터 윗돌기 오른쪽, 오른쪽 판 오른쪽 열 1번째 줄 = 모터 옆 3단블록 윗돌기. 두 판은 옆면이 맞닿는다.
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] DC모터 윗돌기와 옆 3단블록 윗돌기에 37프레임 2장을 앞뒤로 긴 방향이 되게 위에서 끼운다."
R_F8 = Ry(90)   # 긴 축(7줄) = Z, 줄1이 앞(+Z), 열1이 왼쪽
PL8 = mv.plate_on(s8, "37프레임", R_F8, [(m1, "p4", "h5")], hostPose=True, joinOrder=1)
PR8 = mv.plate_on(s8, "37프레임", R_F8, [(m1, "p3", "h4"), (b5, "p1", "h3")], hostPose=True, joinOrder=1)
mv.auto_hover(A)   # 8번 판 띄움(G1c)
_w8 = float(partlib.get("37프레임")["size"][2])   # 판 너비. 책 8번: 왼쪽 판 화살표 약 40mm·오른쪽 판 약 60mm — 자동 띄움(25mm)에 너비의 절반·전체를 더한다
PR8.extra["hover"] = PL8.extra["hover"] + _w8        # 같은 높이면 두 판이 맞닿아 한 장으로 보인다(samepart)
PL8.extra["hover"] = PL8.extra["hover"] + _w8 / 2    # 왼쪽 판이 낮으면 화살표가 판 앞줄에 가린다
A.steps[7].cam = (-0.13, 0.80, False, None, None, None); A.steps[7].camSrc = "fit"

# ── 9 ── 교재 84쪽 9번: 8번 덩어리(첫째 벌 + 37프레임 2장)가 위에서 내려와 둘째 벌(거울상)의 모터 윗돌기 2개(p5·p6)·블록 윗돌기 1개(p2)에 앉는다(링·화살표 3개, 판이 움직임).
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 37프레임을 끼운 첫째 벌을 위에서 내려 둘째 벌의 DC모터 윗돌기 2개와 3단블록 윗돌기 1개에 끼운다."
s9.kw["madeNoPart"] = True
_m2, _bk2 = C7.parts[_unit7.index(m1)], C7.parts[_unit7.index(b5)]   # 둘째 벌의 DC모터·블록
_tip9 = lambda _q, _p: rnd(_q.peg(_p)["pos"] + _q.peg(_p)["dir"] * _q.peg(_p)["len"] / 2)   # 안내점 = 고정 돌기 끝(G21)
_mk9 = {id(PL8): [_tip9(_m2, "p6")], id(PR8): [_tip9(_m2, "p5"), _tip9(_bk2, "p2")]}
s9.move_made(A.group("8번까지 첫째 벌", _unit7 + [PL8, PR8]), np.eye(3), pivot=np.zeros(3), hover=float(partlib.get("DC모터")["size"][2]), group="mm9", marks=_mk9, recv=[PL8, PR8])
A.steps[8].cam = (-2.43, 0.72, False, None, None, None); A.steps[8].camSrc = "eye"   # 링·축 끝 8점 mkfit3d 값(평균 3.85px, 기준 미달 → 눈 카메라)

# ── 10 ── 교재 84쪽 10번: "9 뒤집기"(9번까지를 앞뒤 축 X 둘레로 뒤집음 — 37프레임이 아래) → 앞(-X)쪽 3단블록(2번의 14열 블록, 두 벌) 앞면 구멍 위·아래에 리벳 4, 그 앞에서 37프레임(세움, 긴 7열 좌우 Z)을 1·7열의 1·3줄 구멍으로 끼운다(화살표 4개).
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 9번까지를 뒤집은 뒤, 앞쪽 3단블록 2개의 앞면에 리벳 4개를 끼우고 37프레임을 앞에서 끼운다."
s10.kw["bookMark"] = {"type": "flip", "label": "9 뒤집기"}
_all10 = _unit7 + list(C7.parts) + [PL8, PR8]
_bx10 = [mv._box(_q) for _q in _all10]
_top10 = max(float(b[1][1]) for b in _bx10)
_zc10 = (min(float(b[0][2]) for b in _bx10) + max(float(b[1][2]) for b in _bx10)) / 2.0
s10.move_made(A.group("9번까지", _all10), Rx(180), pivot=np.zeros(3), shift=(0.0, _top10, 2.0 * _zc10), hover=0.01, group="mm10", noGuide=True)   # 뒤집은 뒤 가장 낮은 점 = 바닥, 좌우 가운데는 그대로
_b14m = C7.parts[_unit7.index(b14)]
R_RV10 = orient("리벳", {"돌기면 +y": "-X"})
rv10 = []
for _b in sorted((b14, _b14m), key=lambda q: -float(q.p[2])):
    rv10 += mv.rivets(s10, _b, ["h1", "h3"], face="-y", R=R_RV10, hostPose=True)
PF10 = mv.plate_on_rivets(s10, "37프레임", Rz(90) @ Ry(90), rv10, [(1, 1), (1, 3), (7, 3), (7, 1)], hostPose=True)
A.steps[9].cam = (-2.08, 0.90, False, None, None, None); A.steps[9].camSrc = "fit"

# ── 11 ── 교재 84쪽 11번: 37프레임(눕힘, 긴 7열 좌우 Z, 3줄 앞뒤 X)을 10번에서 리벳·판을 단 앞쪽 3단블록 2개의 윗돌기에 위에서 끼운다. 링 = 양끝 열의 가운데 줄(화살표 2개).
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 앞쪽 3단블록 2개의 윗돌기에 37프레임을 눕혀 끼운다."
PL11 = mv.plate_on(s11, "37프레임", Ry(90), [(b14, "p2", "h20"), (_b14m, "p1", "h2")], hostPose=True,
                   hover=float(max(partlib.get("3단블록")["size"])) + 20.0)   # G1c: 블록 가장 긴 길이 + 여유 20 — 책 화살표 길이(윗돌기 간격과 비슷)
A.steps[10].cam = (-2.19, 0.72, False, None, None, None); A.steps[10].camSrc = "fit"

# ── 12 ── 교재 84쪽 12번: 창고 2에서 새 덩어리. 515프레임(세움, 15칸x5줄, 줄1 = 위) 앞(+Z)에 리벳 4(4줄 1·2열 = 브라켓, 3줄 9·15열 = 17프레임), 17프레임(가로)과 2열브라켓(짧은 팔이 바닥, 앞으로 나옴)을 끼우고, 브라켓 위 오른쪽 구멍(3줄 2열)에 8볼트(앞)·너트(뒤).
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 515프레임 앞에 리벳 4개를 끼우고 17프레임과 2열브라켓(짧은 쪽이 바닥)을 끼운 뒤, 브라켓 위 구멍을 8볼트와 너트로 조인다."
s12.kw["slot"] = 2; s12.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 12)}
P12 = s12.place("515프레임", Rx(90), (0.0, partlib.get("515프레임")["size"][2] / 2.0, 0.0))
rv12 = mv.rivets(s12, P12, ["h46", "h47", "h39", "h45"], face="+y", R=Rx(90))   # (1·4) (2·4) (9·3) (15·3)
F12 = mv.plate_on_rivets(s12, "17프레임", Rx(90), rv12[2:], ["h1", "h7"])
R_BR12 = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)   # 세운 면 = 모델 h1~h4 면(판에 닿음), 바닥 = h5~h8 면(짧은 팔, 앞으로)
BR12 = mv.plate_on_rivets(s12, "2열브라켓", R_BR12, rv12[:2], ["h3", "h1"])
BT12 = s12.attach("8볼트", Rx(90), {"p1": (BR12, "h2")}, hostPose=True, joinOrder=3)
BT12.extra["pegDepth"] = float(BT12.conn["pegs"][0]["len"])   # 화살표 꼬리 = 뜬 볼트 나사 끝
NT12 = s12.recv("너트", Rx(90), {"h1": (BT12, "p1")}, hostPose=True, joinOrder=4)
mv.auto_hover(A)
NT12.extra["hover"] = BR12.extra["hover"]   # 너트는 판 뒤 — 책 12번처럼 판 왼쪽 밖으로 보이게 앞쪽 판(브라켓) 띄움과 같게
mv.recenter_set(A, [12], slot=2)
A.steps[11].cam = (-0.72, 1.20, False, None, None, None); A.steps[11].camSrc = "fit"

# ── 13 ── 교재 84쪽 13번: 713프레임(눕힘, 긴 13칸 좌우 X = 515와 평행, 7줄 앞뒤 Z) +X 끝 6번째 줄 12·13열에 리벳 2, 12번 덩어리가 위에서 내려와 브라켓 바닥 뒤 줄 구멍(h6·h5)이 리벳에 앉는다. 브라켓 바닥 앞 구멍 h7 에 8볼트(위), 713 밑에 너트.
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 713프레임에 리벳 2개를 끼우고, 12번 덩어리를 위에서 내려 브라켓 바닥을 리벳에 끼운 뒤 8볼트와 너트로 조인다."
_grp13 = [P12, *rv12, F12, BR12, BT12, NT12]
_t13 = float(partlib.get("713프레임")["size"][1])
_lh13 = {h["id"]: np.array(h["pos"], float) for h in partlib.get("713프레임")["holes"]}
_p13 = (BR12.hole("h5")["pos"] - _lh13["h78"]) * np.array([1.0, 0.0, 1.0])   # 713 의 수평 가운데(작업대 가운데 맞춤 계산에만 씀)
_bx13 = [mv._box(_q) for _q in _grp13]
_lo13 = np.minimum(np.min([b[0] for b in _bx13], axis=0), _p13 - np.array(partlib.get("713프레임")["size"], float) / 2)
_hi13 = np.maximum(np.max([b[1] for b in _bx13], axis=0), _p13 + np.array(partlib.get("713프레임")["size"], float) / 2)
_off13 = -(_lo13 + _hi13) / 2.0 * np.array([1.0, 0.0, 1.0])   # 전체를 작업대 가운데로
_tip13 = []   # 리벳 윗돌기 끝(아래에서 채운다)
_H13 = float(partlib.get("515프레임")["size"][2]) + 20.0   # G1c: 내려오는 덩어리 높이 + 여유 20 (책 13번 화살표 길이)
s13.move_made(A.group("12번 덩어리", _grp13), np.eye(3), pivot=np.zeros(3), shift=tuple(_off13 + np.array([0.0, _t13, 0.0])), hover=_H13, group="mm13", marks={id(BR12): _tip13}, recv=[BR12])
P13 = s13.place_rest("713프레임", np.eye(3), "h78", BR12, "h5", toward=(0, -1, 0), noGuide=True)   # 바탕판(움직이지 않음, 안내 없음). 713 h78(13열·6줄) 윗면이 브라켓 바닥 h5 아래 면에 닿는다
rv13 = mv.rivets(s13, P13, ["h77", "h78"], face="+y")
_tip13 += [rnd(_q.peg("p2")["pos"] + _q.peg("p2")["dir"] * _q.peg("p2")["len"] / 2) for _q in rv13]
for _q in _grp13: _q.extra["settleOrder"] = 2
BT13 = s13.attach("8볼트", np.eye(3), {"p1": (BR12, "h7")}, hostPose=True, joinOrder=3)
BT13.extra["pegDepth"] = float(BT13.conn["pegs"][0]["len"])
NT13 = s13.recv("너트", np.eye(3), {"h1": (BT13, "p1")}, hostPose=True, joinOrder=4)
mv.auto_hover(A)
A.steps[12].cam = (-0.39, 0.75, False, None, None, None); A.steps[12].camSrc = "fit"

# ── 14 ── 교재 84쪽 14번: 창고 3 새 덩어리. 2단블록 B(긴 축 세로, 핀 ±Z, 2칸 구멍면이 좌우)의 위 칸 옆구멍에 2단블록 A(긴 축 좌우 X, 구멍 2개가 윗면, 핀 ±Z)의 +X 끝 돌기를 끼운다(화살표 1·링 1). 15번에서 A 가 B 위 칸에서 -X 로 뻗는 ㄱ자.
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.kw["slot"] = 3; s14.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 14)}   # 창고 3 새 덩어리(04 창고 정리와 같은 값)
s14.note = "[교재 14] 2단블록 끝 돌기를 세운 2단블록의 위 칸 옆구멍에 끼운다."
B14 = s14.place("2단블록", Rz(90), (0.0, 15.0, 0.0))   # 긴 축 세로(h2 = 위 칸), 아래 끝 돌기가 바닥
A14 = s14.attach("2단블록", np.eye(3), {"p1": (B14, "h2")})
mv.auto_hover(A)
mv.recenter_set(A, [14], slot=3)
A.steps[13].cam = (-0.41, 0.93, False, None, None, None); A.steps[13].camSrc = "fit"

# ── 15 ── 교재 85쪽 15번: "13 돌리기"(카메라가 515 뒷면) — 창고 3의 14번 ㄱ자 덩어리를 세로축 180° 돌려 가져와 515 뒷면 브라켓 반대쪽 끝에 끼운다. 앞면 기준 (열·줄): A 핀 (15·1), B 핀 (14·1)(14·2) — A 는 판 끝보다 한 칸 바깥. 새 2단블록(눕힘, 구멍 윗면)은 (14·5)(15·5). 링 3+2 = 화살표 5.
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 515프레임 뒷면 끝에 14번에서 만든 ㄱ자 블록을 끼우고, 아래 줄에 2단블록 1개를 눕혀 끼운다."
s15.kw["bookMark"] = {"type": "rotate", "label": "13 돌리기"}   # 책 15번 왼쪽 위 파란 곡선 화살표 "13 돌리기"
# 515 열·줄 = h(줄-1)*15+열
_all13 = _grp13 + [P13, *rv13, BT13, NT13]   # "13 돌리기" = 13번까지의 덩어리를 세로축 180°(제자리 가운데 둘레) — 18번 첫머리에서 같은 값으로 되돌린다
_bx15 = [mv._box(_q) for _q in _all13]
_c15 = (np.min([b[0] for b in _bx15], axis=0) + np.max([b[1] for b in _bx15], axis=0)) / 2.0
_turn15 = (2.0 * float(_c15[0]), 0.0, 2.0 * float(_c15[2]))
s15.move_made(A.group("13번까지", _all13), Ry(180), pivot=np.zeros(3), shift=_turn15, hover=0.01, group="mm15t", noGuide=True)
_t15 = Part("2단블록", B14.R, B14.p, s15)   # 이동량 계산용(부품에 넣지 않는다): ㄱ자 덩어리는 돌리지 않고 옮기기만 한다
_sh15 = merge_shift(_t15, "p5", P12, "h14")
C15 = s15.attach("2단블록", Ry(180), {"p3": (P12, "h74"), "p4": (P12, "h75")}, hostPose=True)
mv.auto_hover(A)
s15.move_made(A.group("14번 덩어리", [B14, A14]), np.eye(3), pivot=B14.p.copy(), shift=tuple(float(v) for v in _sh15), dir=[0, 0, 1], hover=C15.extra["hover"], group="mm15", marks="auto")
A.steps[14].cam = (-0.88, 1.19, False, None, None, None); A.steps[14].camSrc = "fit"

# ── 16 ── 교재 85쪽 16번: 15번 그대로(515 뒷면에서 봄) 새 블록 3개를 뒷면에 끼운다. 앞면 기준 (열·줄): 세운 2단블록 (1·1)(1·2), 눕힌 2단블록 (1·5)(2·5), 세운 3단블록 8열 줄1~3(링은 줄1·줄3). 링 6 = 화살표 6.
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.kw["slot"] = 2   # auto_hover 가 다른 창고·옛 자리를 장애물로 읽지 않게 먼저 둔다(04 창고 정리와 같은 값)
s16.note = "[교재 16] 515프레임 뒷면에 2단블록 2개(1열에 세워서, 아래 줄에 눕혀서)와 3단블록 1개(가운데 8열에 세워서)를 끼운다."
D16 = s16.attach("2단블록", Ry(180) @ Rz(90), {"p4": (P12, "h1"), "p3": (P12, "h16")}, hostPose=True)   # 세움: 위 p4 = 줄1
E16 = s16.attach("2단블록", Ry(180), {"p3": (P12, "h61"), "p4": (P12, "h62")}, hostPose=True)   # 눕힘: 15번 아래 블록의 거울 위치
G16 = s16.attach("3단블록", Ry(180) @ Rz(90), {"p3": (P12, "h8"), "p4": (P12, "h23"), "p5": (P12, "h38")}, hostPose=True)
G16.extra["skipMates"] = ["515프레임.h23"]   # 가운데 돌기도 줄2 구멍에 들어가지만 책이 화살표를 그리지 않는다
mv.auto_hover(A)
A.steps[15].cam = (-0.43, 1.22, False, None, None, None); A.steps[15].camSrc = "fit"

# ── 17 ── 교재 85쪽 17번: 창고 3 새 덩어리. 12번의 거울 판 — 515프레임 바깥면(-Z)에 리벳 4(앞면 기준 4줄 1·2열 = 브라켓, 3줄 9·15열 = 17프레임), 17프레임과 2열브라켓(짧은 팔 바닥, 바깥으로), 3줄 2열에 8볼트(바깥)·너트(안쪽).
s17 = SKEL[16]; s17.kw.pop("noPart", None)
s17.kw["slot"] = 3; s17.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 17)}   # 창고 3 새 덩어리(04 창고 정리와 같은 값)
s17.note = "[교재 17] 515프레임 바깥면에 리벳 4개를 끼우고 17프레임과 2열브라켓(짧은 쪽이 바닥)을 끼운 뒤, 브라켓 위 구멍을 8볼트와 너트로 조인다."
P17 = s17.place("515프레임", Rx(90), (0.0, partlib.get("515프레임")["size"][2] / 2.0, 0.0))
rv17 = mv.rivets(s17, P17, ["h46", "h47", "h39", "h45"], face="-y", R=Rx(-90))   # 12번과 같은 구멍, 반대 면
F17 = mv.plate_on_rivets(s17, "17프레임", Rx(-90), rv17[2:], ["h1", "h7"])
R_BR17 = Ry(180) @ R_BR12   # 12번 브라켓의 거울 자세: 세운 면이 판에 닿고 짧은 팔은 -Z
BR17 = mv.plate_on_rivets(s17, "2열브라켓", R_BR17, rv17[:2], ["h1", "h3"])
BT17 = s17.attach("8볼트", Rx(-90), {"p1": (BR17, "h4")}, hostPose=True, joinOrder=3)
BT17.extra["pegDepth"] = float(BT17.conn["pegs"][0]["len"])   # 화살표 꼬리 = 뜬 볼트 나사 끝
NT17 = s17.recv("너트", Rx(-90), {"h1": (BT17, "p1")}, hostPose=True, joinOrder=4)
mv.auto_hover(A)
NT17.extra["hover"] = BR17.extra["hover"]   # 너트는 판 안쪽 — 책 17번처럼 판 밖으로 보이게
mv.recenter_set(A, [17], slot=3)
A.steps[16].cam = (-2.36, 1.23, False, None, None, None); A.steps[16].camSrc = "fit"

# ── 18 ── 교재 85쪽 18번: 16 + 17 합치기. 17번 515 판(515 구멍)을 16번 쪽 블록의 -Z 핀 11개에 끼운다(앞면 기준 (열·줄) 1·1 1·2 1·5 2·5 8·1 8·3 14·1 14·2 14·5 15·1 15·5). 책 링 11 = 화살표 11. A14 의 판 바깥 핀·G16 줄2 핀은 안 그림.
s18 = SKEL[17]; s18.kw.pop("noPart", None)
s18.kw["madeNoPart"] = True; s18.kw["slot"] = 2
s18.note = "[교재 18] 16번까지의 블록 뒤쪽 핀에 17번에서 만든 515프레임 판을 끼운다."
_u18 = [P17, *rv17, F17, BR17, BT17, NT17]
_t17 = Part("515프레임", Ry(180) @ P17.R, P17.p, s18)   # 16번 덩어리가 180° 돌아 있으므로 17번 판도 같은 방향으로 놓는다(이동량 계산용)
_sh18 = -merge_shift(D16, "p5", _t17, "h1")   # 이동량 = 결합 짝(D16 줄1 핀 ↔ 17판 1열 1줄 구멍)
_tip18 = [rnd(_q.peg(_p)["pos"] + _q.peg(_p)["dir"] * _q.peg(_p)["len"] / 2) for _q, _p in
          [(D16, "p5"), (D16, "p6"), (E16, "p5"), (E16, "p6"), (G16, "p7"), (G16, "p8"), (A14, "p4"), (B14, "p3"), (B14, "p4"), (C15, "p5"), (C15, "p6")]]
s18.move_made(A.group("17번 판", _u18), Ry(180), pivot=P17.p.copy(), shift=tuple(float(v) for v in _sh18), dir=[0, 0, 1],
              hover=float(partlib.get("515프레임")["size"][2]) + 20.0, group="mm18", marks={id(P17): _tip18}, recv=[P17])
A.steps[17].cam = (0.80, 1.03, False, None, None, None); A.steps[17].camSrc = "fit"

# ── 19 ── 교재 85쪽 19번: 17번 2열브라켓 바닥의 바깥 줄 +X 쪽 구멍(h8, 13번 BR12 h7 의 거울 자리)에 8볼트를 위에서 넣고 713프레임 밑에서 너트. 노란 링 (668,515) = 화면 왼쪽(+X)·바깥(-Z) 구멍.
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.kw["slot"] = 2; s19.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 12)}   # 다른 창고(1~11번)를 점검·띄움 계산에서 뺀다(04 창고 정리와 같은 값)
s19.note = "[교재 19] 17번 2열브라켓 바닥 구멍에 8볼트를 위에서 넣고 713프레임 밑에서 너트로 조인다."
s19.move_made(A.group("18번까지", _all13 + [B14, A14, C15, D16, E16, G16] + _u18), Ry(180), pivot=np.zeros(3), shift=_turn15, hover=0.01, group="mm19t", noGuide=True)   # 15번에서 돌린 것을 원래 방향으로(19번부터 책 시점)
BT19 = s19.attach("8볼트", np.eye(3), {"p1": (BR17, "h8")}, hostPose=True, joinOrder=3)
BT19.extra["pegDepth"] = float(BT19.conn["pegs"][0]["len"])
NT19 = s19.recv("너트", np.eye(3), {"h1": (BT19, "p1")}, hostPose=True, joinOrder=4)
mv.auto_hover(A)
A.steps[18].cam = (-2.44, 1.00, False, None, None, None)
A.steps[18].camSrc = "fit"

# ── 20 ── 교재 85쪽 20번: 115프레임(눕힘, 긴 15칸 좌우 X)을 위에서 내려 세 블록의 윗돌기에 끼운다(화살표 3·링 3). 책 왼쪽(+X)부터 2·8·15번째 구멍 = 515 앞면 기준 14·8·1열 윗돌기(B14 · G16 · D16).
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.kw["slot"] = 2; s20.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 12)}   # 다른 창고(1~11번)를 점검·띄움 계산에서 뺀다(04 창고 정리와 같은 값)
s20.note = "[교재 20] 115프레임을 위에서 내려 2단블록 2개와 3단블록의 윗돌기 3개에 끼운다."
F20 = s20.recv("115프레임", np.eye(3), {"h1": (D16, "p1"), "h8": (G16, "p1"), "h14": (B14, "p1")}, hostPose=True, faceFromHole=True, hover=float(max(partlib.get("3단블록")["size"])) + 20.0)   # G1c(11번과 같은 식): 블록 긴 길이 + 여유 20
mv.auto_hover(A)
A.steps[19].cam = (-2.92, 0.73, False, None, None, None); A.steps[19].camSrc = "fit"

# ── 21 ── 교재 86쪽 21번: 11 + 20 합치기(창고 2 덩어리를 창고 1로). 차체(1~11번)는 제자리, 12~20번 덩어리(713 판 포함)를 위에서 내려 DC모터 윗돌기 4개(713 5·3열)와 뒤쪽 3단블록 윗돌기(713 12열 = 브라켓 바닥 구멍 아래, 분홍 "기준선")에 끼운다.
#   713 은 37프레임(11번) 끝에 맞닿고(12열), 브라켓 바닥 빈 구멍(12열)이 뒤 끝 블록 돌기 위에 온다. 돌기 2개(x 36.33)도 713 에 들어가지만 책이 화살표를 그리지 않는다. 책 22번 = 713 이 37프레임과 같은 높이로 맞닿음.
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.kw["madeNoPart"] = True
s21.note = "[교재 21] 20번까지 만든 덩어리를 11번 차체 위에 내려 DC모터 윗돌기에 끼운다. 2열브라켓 바닥 구멍이 차체 뒤 끝 블록 돌기 위에 오게 맞춘다(기준선)."
_grp21 = [P12, *rv12, F12, BR12, BT12, NT12, P13, *rv13, BT13, NT13, B14, A14, C15, D16, E16, G16, P17, *rv17, F17, BR17, BT17, NT17, BT19, NT19, F20]
_sh21 = -merge_shift(m1, "p5", P13, "h19")   # 이동량 = 결합 짝(차체 DC모터 윗돌기 ↔ 713 5열 2줄)
_b1m = C7.parts[_unit7.index(b1)]
_tip21 = [_tip9(m1, "p5"), _tip9(m1, "p6"), _tip9(_m2, "p3"), _tip9(_m2, "p4"), _tip9(b1, "p2"), _tip9(_b1m, "p1")]
P13.extra["skipMates"] = ["713프레임.h8", "713프레임.h86"]   # x 36 블록 돌기 2개: 713 에 들어가지만 책 화살표 없음
_bx21 = [mv._box(_q) for _q in _grp21]
_H21 = round(float(max(b[1][1] for b in _bx21) - min(b[0][1] for b in _bx21)) + 20.0, 2)   # G1c: 내려오는 덩어리 높이 + 여유 20 (책 21번 화살표 길이 ≈ 80mm)
for _q in _grp21: _q.extra["settleOrder"] = 2   # 13번에서 옮긴 부품은 이미 2 — 하나라도 다르면 재생이 두 덩어리로 나뉜다(전부 같게)
s21.move_made(A.group("20번 덩어리", _grp21), np.eye(3), pivot=np.zeros(3), shift=tuple(float(v) for v in _sh21), hover=_H21, group="mm21", marks={id(P13): _tip21}, recv=[P13])
A.steps[20].cam = (-2.41, 0.68, False, None, None, None); A.steps[20].camSrc = "fit"

# ── 22 ── 교재 86쪽 22번: 세운 2단블록 2개를 713프레임 윗면(17번 2열브라켓 바로 앞 -X 로 두 칸, 713 10열 1·2줄)에 아랫돌기 1개씩 끼운다(링 2 = 화살표 2). 긴 20mm 는 앞뒤(±X 면에 돌기), 구멍 면은 좌우(±Z), 두 블록은 폭 방향으로 맞닿는다.
s22 = SKEL[21]; s22.kw.pop("noPart", None)
s22.note = "[교재 22] 2단블록 2개를 세워 713프레임의 브라켓 앞 구멍 2개에 나란히 끼운다."
R22 = Ry(90) @ Rz(90)   # 긴 축 세로(p2 아래), 구멍 ±Z, 돌기면 ±X
H22 = s22.attach("2단블록", R22, {"p2": (P13, "h10")}, hostPose=True)
I22 = s22.attach("2단블록", R22, {"p2": (P13, "h23")}, hostPose=True)
mv.auto_hover(A)
I22.extra["hover"] = H22.extra["hover"] + float(max(partlib.get("2단블록")["size"])) + 2.0   # 같은 부품은 결합 전에 맞닿지 않게 끼우는 방향으로 높이 차(재생 순서·결합 전 모습 ⑦): 블록 긴 길이 + 2
A.steps[21].cam = (-2.40, 0.82, False, None, None, None); A.steps[21].camSrc = "fit"

# ── 23 ── 교재 86쪽 23번: 창고 2 새 덩어리. 27프레임(눕힘, 7칸x2줄) 양 끝 2열씩(1·2·6·7칸)에 2단블록 4개를 눕혀(긴 20mm = 프레임 폭 Z) 아랫돌기 2개씩 끼운다(링 8 = 화살표 8). 가운데 3칸x2줄은 빈다.
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.kw["slot"] = 2; s23.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 23)}   # 창고 2 새 덩어리(04 창고 정리와 같은 값)
s23.note = "[교재 23] 27프레임 양 끝 구멍에 2단블록 4개를 눕혀 한쪽에 둘씩 나란히 끼운다."
P23 = s23.place("27프레임", np.eye(3), (0.0, partlib.get("27프레임")["size"][1] / 2.0, 0.0))
R23 = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float)   # 긴 축(돌기 p1·p2) → Z, p5·p6 아래, 구멍 면 ±X
_blk23 = [s23.attach("2단블록", R23, {"p6": (P23, a), "p5": (P23, b)}) for a, b in (("h1", "h2"), ("h3", "h4"), ("h11", "h12"), ("h13", "h14"))]
mv.auto_hover(A)
for _q in (_blk23[0], _blk23[3]):   # 바깥쪽 블록을 더 높이(책 그림) — 옆 블록과 결합 전에 맞닿지 않게 블록 높이 + 2
    _q.extra["hover"] = _q.extra["hover"] + float(partlib.get("2단블록")["size"][2]) + 2.0
mv.recenter_set(A, [23], slot=2)
A.steps[22].cam = (-0.49, 0.70, False, None, None, None); A.steps[22].camSrc = "fit"

# ── 24 ── 교재 86쪽 24번: 23번 덩어리를 옆으로 세워(27프레임이 벽 = 긴 70mm 가 차폭 Z, 블록 긴 20mm 가 위아래) 창고 1 차체의 713 윗면 5열(x 6) 1·2·6·7줄에 블록 아랫돌기 p2 4개를 끼운다(링 4). 눕히던 때의 윗돌기(p3·p4)는 +X 쪽, 프레임은 -X 쪽.
s24 = SKEL[23]; s24.kw.pop("noPart", None)
s24.kw["madeNoPart"] = True
s24.note = "[교재 24] 23번에서 만든 판을 옆으로 세워 713프레임의 구멍에 블록 아랫돌기 4개를 끼운다."
_grp24 = [P23, *_blk23]
M24 = R23   # 눕힌 것(프레임 긴 X·돌기 위)을 프레임 긴 Z·블록 긴 축 위아래·윗돌기 +X 로 세우는 회전
_t24 = Part("2단블록", M24 @ _blk23[0].R, M24 @ (_blk23[0].p - P23.p) + P23.p, s24)   # 이동량 계산용(부품에 넣지 않는다)
_sh24 = merge_shift(_t24, "p2", P13, "h5")   # 이동량 = 결합 짝(1열 블록 아랫돌기 ↔ 713 5열 1줄)
_bx24 = [mv._box(Part(_q.n, M24 @ _q.R, M24 @ (_q.p - P23.p) + P23.p, s24)) for _q in _grp24]   # 세운 뒤 높이(눕힌 자세 높이가 아니다)
_H24 = round(float(max(b[1][1] for b in _bx24) - min(b[0][1] for b in _bx24)) + 20.0, 2)   # G1c: 내려오는 덩어리 높이 + 여유 20
s24.move_made(A.group("23번 덩어리", _grp24), M24, pivot=P23.p.copy(), shift=tuple(float(v) for v in _sh24), hover=_H24, group="mm24", marks="auto")
A.steps[23].cam = (-2.60, 0.68, False, None, None, None); A.steps[23].camSrc = "fit"

# ── 25 ── 교재 86쪽 25 (별도 장면, 서보모터 영점 잡기 — 조립 아님): 메인보드(왼쪽, 윗면 위·OUT 단자 줄이 먼 쪽)와
#   서보모터(오른쪽, 눕힘: MS-800 글자 면·출력축 위, 출력축·케이블 쪽이 먼 쪽)를 나란히. 케이블은 검정·흰·흰 3선(서보 먼 끝 → OUT 3) + OUT 3 표시.
def _foot1(n, R): return np.abs(np.array(R, float)) @ (np.array(partlib.get(n)["size"], float) / 2)
s25 = SKEL[24]; s25.kw.pop("noPart", None)
s25.note = "[교재 25] 서보모터 영점 잡기: 메인보드 OUT3에 서보모터를 연결하고 전원을 켜요. 영점 조절이 끝나면 메인보드와 분리한 다음 조립해요."
R_SV25 = orient("서보모터", {"돌기면 -y": "아래", "홀면 +x": "-X"})   # 출력축(+y) 위, 케이블(모델 +z) 먼 쪽(-Z)
SV25 = s25.place("서보모터", R_SV25, (0.0, float(_foot1("서보모터", R_SV25)[1]), 8.0))   # 책: 서보가 메인보드보다 살짝 앞(+Z)
_fm25 = _foot1("메인보드", np.eye(3)); _fs25 = _foot1("서보모터", R_SV25)
MB25 = s25.place("메인보드", np.eye(3), (-float(_fm25[0] + _fs25[0]) - 25.0, float(_fm25[1]), 0.0))   # 서보 왼쪽, 책 간격 약 25mm
s25.kw["guideOnly"] = True   # 결합 없는 안내 그림(영점 잡기) — 선도 이 번호에서만
for _q in (SV25, MB25): _q.extra["loose"] = True
import cubo_finish
s25.kw["bands"] = cubo_finish.board_cables((MB25.p, MB25.R), (SV25.p, SV25.R), [], "3")
s25.kw["bookMark"] = {"type": "caution", "label": "- 케이블의 검정색 선이 화살표 방향에 위치하도록 연결\n- 메인보드 OUT3에 서보모터를 연결한 다음 전원 켜기\n- 영점 조절이 끝나면 메인보드와 분리한 다음 조립 진행"}
A.steps[24].cam = (0.0, 0.55, False, None, None, None); A.steps[24].camSrc = "eye"   # 책 25번: 앞에서 위로 내려다본 구도(격자 없는 안내 그림)

# ── 26 ── 교재 86쪽 26: 25번에서 영점 잡은 서보를 눕혀 설치(CubO 양각 면 위, 돌기 면 앞, 출력축 뒤, 케이블 -X). 그 위에 27프레임(눕힘 7x2)을 얹고
#   서보고정볼트 2개를 프레임 위에서 넣는다: 앞줄 2열(h4) → 서보 s12, 뒷줄 7열(h13) → 서보 s4(대각 2곳, 링은 프레임 구멍·서보 구멍).
s26 = SKEL[25]; s26.kw.pop("noPart", None)
s26.note = "[교재 26] 서보모터 위에 27프레임을 얹고 서보고정볼트 2개로 고정한다."
s26.kw["slot"] = 2; s26.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 25)}   # auto_hover 가 다른 창고를 장애물로 읽지 않게(04 창고 정리와 같은 값)
s26.kw["hideMade"]["25:%d" % s25.parts.index(MB25)] = "영점 잡기용(분리)"
R_SV26 = orient("서보모터", {"돌기면 -y": "+Z", "홀면 +x": "위"})   # 돌기 앞, CubO 면(+x) 위 → 출력축 뒤(-Z), 케이블(+z) 왼쪽(-X)
s26.move_made(A.group("서보", [SV25]), R_SV26 @ R_SV25.T, pivot=SV25.p.copy(), shift=tuple(float(v) for v in (np.array((0.0, float(_foot1("서보모터", R_SV26)[1]), 0.0)) - SV25.p)), hover=0.01, noGuide=True)
F26 = s26.place_rest("27프레임", np.eye(3), "h4", SV25, "s12", (0, 1, 0))
F26.extra.update({"dir": [0, 1, 0], "joinOrder": 1})
for _h, _sh in (("h4", "s12"), ("h13", "s4")):
    _b26 = s26.attach("서보고정볼트", np.eye(3), {"p1": (F26, _h)})
    _e26 = SV25.hole(_sh)
    _b26.extra["joinOrder"] = 2
    _b26.extra["marks"].append([round(float(v), 2) for v in (_e26["pos"] - _e26["dir"] * _e26["len"] / 2)])   # 링·화살표: 볼트마다 프레임 구멍 + 서보 나사 구멍
mv.auto_hover(A)
A.steps[25].cam = (-0.22, 0.74, False, None, None, None); A.steps[25].camSrc = "fit"

from asmlib import rnd
# ── 27 ── 교재 87쪽 27: 눕힌 기어 프레임(가운데 긴 홈 2개, 긴 축 X)에 메타 모터혼을 위에서 넣는다(육각 구멍 위·+X 쪽, 판은 -X 로, 아래 날개 2장이 홈 2곳에).
s27 = SKEL[26]; s27.kw.pop("noPart", None)
s27.note = "[교재 27] 기어 프레임의 긴 홈 2곳에 메타 모터혼을 위에서 끼운다."
s27.kw["slot"] = 3; s27.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 27)}; s27.kw["hideMade"]["25:%d" % s25.parts.index(MB25)] = "영점 잡기용(분리)"   # auto_hover 가 다른 번호를 장애물로 읽지 않게(04 창고 정리와 같은 값)
F27 = s27.place("기어 프레임", np.eye(3), (0.0, partlib.get("기어 프레임")["size"][1] / 2.0, 0.0))   # 새 창고 첫 부품(A4)
_h27 = F27.hole("h2")   # 가운데 구멍 — 모터혼 육각 구멍(h2)과 같은 축(28번 5볼트가 둘을 지난다)
_mh27 = [h for h in partlib.get("메타 모터혼")["holes"] if h["id"] == "h2"][0]
# 도구한계: 긴 홈(11×1)과 모터혼 날개는 연결점에 없어 place_rest 는 날개를 판 위에 얹는다 → 두 구멍을 포개는(판끼리 맞닿는) 간격을 구멍 길이에서 계산
H27 = s27.place_next("메타 모터혼", np.eye(3), "h2", F27, "h2", (0.0, (_h27["len"] + _mh27["len"]) / 2.0, 0.0))
H27.extra.update({"dir": [0, 1, 0], "joinOrder": 1, "skipMates": ["메타 모터혼.h2"]})   # 책은 홈 2곳 화살표뿐 — 구멍↔구멍 자동 안내선은 그리지 않는다
for _q in (F27, H27): _q.extra["loose"] = True   # 도구한계: 홈·날개 결합은 연결점에 없어 "허공" 검사에서 뺀다
mv.auto_hover(A)
A.steps[26].cam = (0.92, 0.85, False, None, None, None); A.steps[26].camSrc = "fit"
# 책 27번 안내(긴 홈은 연결점이 아니라 화면이 계산 못 한다 → 번호에 extraGuides 로 적는다): 홈 2곳 초록 테두리 + 모터혼 날개 → 홈 화살표 2개. 홈 자리 = 부품 DB 상세내역 "홈"
_top27 = float(F27.p[1]) + partlib.get("기어 프레임")["size"][1] / 2.0 + 0.3   # 판 윗면
_wing27 = float(H27.p[1]) - partlib.get("메타 모터혼")["size"][1] / 2.0 + H27.extra.get("hover", 22)   # 떠 있는 모터혼 아랫면(날개 끝), 22 = 화면 기본 띄움(HOVER)
_eg27 = []
for _sl in partlib.load_details()["기어 프레임"]["홈"]["목록"]:
    _cx, _cz = float(F27.p[0]) + _sl["위치"][0], float(F27.p[2]) + _sl["위치"][2]
    _hx, _hz = _sl["길이_x"] / 2.0 + 0.6, _sl["폭_z"] / 2.0 + 0.6
    _eg27.append({"path": [rnd([_cx + i * _hx, _top27, _cz + k * _hz]) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "closed": True})
    _ax = float(H27.hole("h2")["pos"][0])
    _eg27.append({"path": [rnd([_ax, _wing27, _cz]), rnd([_ax, _top27, _cz])], "arrow": True})
    _eg27.append({"path": [rnd([_ax + i * _sl["길이_x"] / 2.0, _wing27 - 0.3, _cz + k * _hz]) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "closed": True})   # 모터혼 아래 날개 끝 테두리(날개가 들어갈 홈 크기)
s27.kw["extraGuides"] = _eg27

# ── 28 ── 교재 87쪽 28: 26번 덩어리를 뒤집고(X축 180° — 프레임 아래, 출력축 앞 +Z, 케이블 왼쪽), 서보 출력축에 27번 덩어리를 앞에서 끼운 뒤(모터혼 육각 구멍이 축에) 5볼트 1개를 프레임 가운데 구멍으로 넣는다.
s28 = SKEL[27]; s28.kw.pop("noPart", None)
s28.note = "[교재 28] 26번을 뒤집고 서보 출력축에 27번의 기어 프레임을 끼운 뒤 5볼트로 고정한다."
s28.kw["bookMark"] = {"type": "flip", "label": "26 뒤집기"}   # 책 28번 왼쪽 위 분홍 화살표
s28.kw["slot"] = 2; s28.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 25)}
s28.kw["hideMade"]["25:%d" % s25.parts.index(MB25)] = "영점 잡기용(분리)"
_grp26 = [SV25, *s26.parts]
_Rf = np.diag([1.0, -1.0, -1.0]); _pv = SV25.p.copy()
_low = min([float(mv._box(Part(_q.n, _Rf @ _q.R, _Rf @ (_q.p - _pv) + _pv, s28))[0][1]) for _q in _grp26]
           + [float((_Rf @ (SV25.peg("p1")["pos"] - _pv) + _pv)[1]) - float(partlib.get("기어 프레임")["size"][0]) / 2.0])   # 출력축에 끼울 톱니 원판(지름 68)까지 바닥 위(A4)
s28.move_made(A.group("26번 덩어리", _grp26), _Rf, pivot=_pv, shift=(0.0, -_low, 0.0), hover=0.01, group="mm28a", noGuide=True)
_sh = SV25.peg("p1")   # 뒤집은 뒤의 서보 출력축
_base = _sh["pos"] - _sh["dir"] * _sh["len"] / 2   # 축 뿌리(서보 면)
R28 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)   # 27번의 위(+y, 모터혼 쪽) → 서보 쪽(-Z), 긴 축 X 그대로
_tgt = _base - R28 @ np.array((_mh27["pos"][0], partlib.get("메타 모터혼")["size"][1] / 2.0, 0.0))   # 도구한계: 육각 소켓은 돌기 결합이 아니라 — 소켓 축(h2 x)을 출력축에, 보스 끝면을 축 뿌리에
_sh28 = _tgt - H27.p
_grp27 = [F27, H27]
_bx28 = [mv._box(Part(_q.n, R28 @ _q.R, R28 @ (_q.p - H27.p) + H27.p + _sh28, s28)) for _q in _grp27]
_H28 = max(round(float(max(b[1][2] for b in _bx28) - min(b[0][2] for b in _bx28)) + 20.0, 2), float(partlib.get("기어 프레임")["size"][0]))   # G1c: 덩어리 두께 + 20 이상, 책처럼 노란 선이 톱니에 가려지지 않게 톱니 지름만큼
s28.move_made(A.group("27번 덩어리", _grp27), R28, pivot=H27.p.copy(), shift=tuple(float(v) for v in _sh28), dir=(0, 0, 1), hover=_H28, group="mm28b")   # 책의 톱니→출력축 노란 선은 연결점 결합이 아니라 화면(mates)이 못 그린다
B28 = s28.attach("5볼트", np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float), {"p1": (F27, "h2")}, hostPose=True)
B28.extra["joinOrder"] = 2
mv.auto_hover(A)
A.steps[27].cam = (-0.6, 1.09, False, None, None, None); A.steps[27].camSrc = "fit"
# 책 28번 안내: 노란 선(톱니 가운데 → 서보 출력축)과 링 2개(출력축 뿌리, 톱니 가운데). 5볼트 → 톱니 선은 화면(mates)이 결합에서 그린다
_g28 = F27.hole("h2"); _fz = np.array((0.0, 0.0, 1.0)); _gc = _g28["pos"] + _fz * _H28   # 떠 있는 톱니 가운데 구멍
_tip = _sh["pos"] + _sh["dir"] * _sh["len"] / 2
def _circle28(c, r): return {"path": [rnd(c + r * np.array((np.cos(a), np.sin(a), 0.0))) for a in np.linspace(0, 2 * np.pi, 24, endpoint=False)], "closed": True, "color": 0xfacc15}
s28.kw["extraGuides"] = [{"path": [rnd(_gc - _fz * _g28["len"] / 2), rnd(_tip)], "arrow": True, "color": 0xfacc15},
                         _circle28(_base + _fz * 0.3, _sh["r"] + 1.5),
                         _circle28(_gc + _fz * (_g28["len"] / 2 + 0.3), _g28["r"] + 2.0)]

# ── 29 ── 교재 87쪽 29: 24 + 28 합치기. 서보 덩어리(28번)를 창고 1로 가져와 27프레임 1·6칸(2줄씩, h1·h2·h11·h12)을 22번 블록 2개·23번 블록 2개(가까운 쪽 z 쌍)의 윗돌기 p1 4개에 위에서 끼운다(링·화살표 4).
#   2·7칸은 26번 서보고정볼트(h4·h13)가 있어 못 쓴다. 톱니 원판은 +Z(카메라 -Z 에서 먼 쪽).
s29 = SKEL[28]; s29.kw.pop("noPart", None)
s29.kw["madeNoPart"] = True
s29.note = "[교재 29] 24번과 28번을 합친다. 서보모터 밑 프레임의 구멍을 블록 윗돌기 4개에 끼운다."
_grp29 = [*_grp26, *_grp27, B28]
_sh29 = -np.array(merge_shift(_blk23[1], "p1", F26, "h1"))   # 끼우는 돌기 쪽(블록)은 제자리 — 구한 이동량의 반대로 프레임을 옮긴다
_bx29 = [mv._box(Part(_q.n, _q.R, _q.p + _sh29, s29)) for _q in _grp29]
_H29 = round(float(max(b[1][1] for b in _bx29) - min(b[0][1] for b in _bx29)) + 20.0, 2)   # G1c: 내려오는 덩어리 높이 + 여유 20
s29.move_made(A.group("28번 덩어리", _grp29), np.eye(3), pivot=F26.p.copy(), shift=tuple(float(v) for v in _sh29), hover=_H29, group="mm29", marks="auto", recv=(F26,))
A.steps[28].cam = (-2.60, 0.68, False, None, None, None); A.steps[28].camSrc = "eye"   # 책 29번은 24번과 같은 구도(24번 fit 값)

# ── 30 ── 교재 87쪽 30: 창고 2 새 덩어리 — 궤도바퀴 2개(스프라켓 1 + 캐터필러 14, 기본 조립세트), 각각 아래에서 검은 축을, 위에서 빨간 부시를 끼운다(화살표 2+2).
#   바퀴 축 = 세로. 허브 관(+y)은 아래(31번에서 축이 나와 몸통으로 들어가는 쪽, G6), 위는 평평한 살대 면.
from asmlib import floor_lift
s30 = SKEL[29]; s30.kw.pop("noPart", None)
s30.note = "[교재 30] 스프라켓에 캐터필러를 14개씩 두른 바퀴 2개를 만들고, 아래에서 축을 넣고 위에서 빨간 부시를 끼운다."
s30.kw["slot"] = 2; s30.kw["hideMade"] = {str(j): "보관 중" for j in range(1, 30)}; s30.kw["hideMade"]["25:%d" % s25.parts.index(MB25)] = "영점 잡기용(분리)"   # auto_hover 가 다른 창고를 장애물로 읽지 않게(04 창고 정리와 같은 값)
_hs30, _hb30, _la30 = (partlib.get(n)["size"][1] for n in ("스프라켓", "부시", "축"))
_cy30 = float(_la30 - _hs30 / 2 - _hb30)   # 첫 바퀴: 축 아래 끝(= 가운데 + 스프라켓 반 + 부시 - 축 길이)이 바닥에 닿는 높이
_D30 = round(2 * (25.8 + partlib.get("캐터필러")["size"][1] / 2) + 20.0, 2)   # 둘째 바퀴 = 지름 + 20 옆, 책처럼 조금 뒤
_R30 = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])   # 기본 세트(축 Z, 허브 관 +Z)를 X 둘레 90° — 허브 관이 아래(-Y)
AX30, BU30 = [], []
for _c30 in (np.array((0.0, _cy30, 0.0)), np.array((_D30, _cy30, -_D30 / 2))):
    _sp, _lk = s30.sprocket_wheel(tuple(_c30))
    for _q in [_sp, *_lk]: _q.p = _R30 @ (_q.p - _c30) + _c30; _q.R = _R30 @ _q.R
    _top = float(_c30[1] + _hs30 / 2)
    _ax = s30.attach("축", np.eye(3), {"p1": (_sp, "h1")}, dir=[0, -1, 0], joinOrder=1)
    mv.slide_end(_ax, "+y", _top + _hb30, end="+")   # 부시 바깥 끝 = 축 끝(G21)
    _ax.extra["pegDepth"] = round(float(_ax.p[1] + _la30 / 2 - _c30[1]), 2)   # 안내점(구멍 가운데)에서 축 끝까지 — 화살표 꼬리가 떠 있는 축 끝에서 시작(G21)
    _bu = mv.on_shaft(s30, "부시", _ax, "+y", against=_sp, joinOrder=2)
    _ax.extra["holeMarks"] = [rnd(np.array((_c30[0], _top, _c30[2])))]   # 책 링: 허브 윗면 구멍
    AX30.append(_ax); BU30.append(_bu)
mv.auto_hover(A)
floor_lift(A, 30)
A.steps[29].cam = (0.0, 0.85, False, None, None, None); A.steps[29].camSrc = "eye"   # 책 30: 격자 없는 바퀴 그림 — 위에서 비스듬히 본 구도

# ── 31 ── 교재 87쪽 31: 29번 결과를 뒤집고(X축 180°), 30번 바퀴 1개를 바깥에서 차 옆벽 315프레임 14열 2줄 구멍(x 66.3)에 축으로 넣은 뒤 벽 안쪽에서 부시를 끼운다(화살표 = 축→구멍, 부시→축 끝).
#   구멍 근거: 책 31 흰 판(37프레임) 모서리 4점 + 톱니 부시 1점 PnP(평균 2.2px, θ -2.80 φ 0.89)에서 x 66.3 투영이 링(533,305)에서 4px. 31·32 책은 반대쪽 벽 대칭, 34 책 작은 바퀴는 2열브라켓 옆(x 66 부근).
s31 = SKEL[30]; s31.kw.pop("noPart", None)
s31.note = "[교재 31] 29번을 뒤집고 바퀴 1개의 축을 옆벽 구멍에 넣은 뒤 안쪽에서 빨간 부시를 끼워요."
s31.kw["bookMark"] = {"type": "flip", "label": "29 뒤집기"}   # 책 31번 왼쪽 위 분홍 화살표
_grp31 = [q for st in A.steps[:29] for q in st.parts if q is not MB25]   # 29번 결과 전체(25번 영점용 메인보드 제외)
_Rf31 = np.diag([1.0, -1.0, -1.0]); _pv31 = P13.p.copy()
_low31 = min(float(mv._box(Part(_q.n, _Rf31 @ _q.R, _Rf31 @ (_q.p - _pv31) + _pv31, s31))[0][1]) for _q in _grp31)
s31.move_made(A.group("29번 결과", _grp31), _Rf31, pivot=_pv31, shift=(0.0, -_low31, 0.0), hover=0.01, group="mm31a", noGuide=True)
_F31, _F35 = A.steps[6].parts[1], A.steps[6].parts[4]   # 7번에서 복사한 둘째 벌의 315프레임(바깥 벽)·35프레임(안 벽) — 뒤집으면 -Z 쪽
_near = _F31.hole("h41")   # 뒤집은 뒤 바깥 벽 14열 2줄(위 주석의 링 자리), 구멍 축 = 바깥(-Z)
_ent31 = rnd(_near["pos"] + _near["dir"] * _near["len"] / 2)   # 바깥면 구멍 입구
_wh = s30.parts[:17]   # 30번 바퀴 1개(스프라켓 + 캐터필러 14 + 축 + 부시)
_sp31, _ax31 = _wh[0], AX30[0]
_Rw = np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]])   # 허브 관(-y) → +Z(몸통 쪽)
_sp0 = _sp31.p.copy()
_bw = [mv._box(Part(_q.n, _Rw @ _q.R, _Rw @ (_q.p - _sp0) + _sp0, s31)) for _q in _wh]
_lk_in = max(float(b[1][2]) for _q, b in zip(_wh, _bw) if _q.n == "캐터필러") - float(_sp0[2])   # 캐터필러 안쪽 끝(허브 관 쪽) = 옆판 바깥면(sprocket_wheel 기본 조립세트)
_tgt31 = _near["pos"] + _near["dir"] * (_near["len"] / 2 + _lk_in)
_d31 = float(max(b[1][2] for b in _bw) - min(b[0][2] for b in _bw))
s31.move_made(A.group("30번 바퀴", _wh), _Rw, pivot=_sp0, shift=tuple(float(v) for v in (_tgt31 - _sp0)), dir=(0, 0, -1), hover=round(_d31 + 20.0, 2), group="mm31b", marks={id(_ax31): [_ent31]})
B31 = mv.on_shaft(s31, "부시", _ax31, "+z", against=_F35, joinOrder=2)
s31.kw["hideMade"] = {"30:%d" % i: "보관 중" for i in range(17, len(s30.parts))}   # 둘째 바퀴는 32번에서 가져온다
mv.auto_hover(A)
A.steps[30].cam = (-2.80, 0.89, False, None, None, None); A.steps[30].camSrc = "eye"


# ── 32 ── 교재 87쪽 32: 둘째 바퀴(30번)를 31번의 거울 자리(+Z 벽 315프레임 14열 2줄)에 바깥에서 넣고 안쪽 35프레임 안면에 부시. 뒤집기 없음.
s32 = SKEL[31]; s32.kw.pop("noPart", None)
s32.note = "[교재 32] 남은 바퀴의 축을 반대쪽 옆벽 구멍에 넣은 뒤 안쪽에서 빨간 부시를 끼워요."
_near2 = F1.hole("h5")   # 31번 F31 h41 의 거울 구멍(x 66.3, y 89), 구멍 축 = 바깥(+Z)
_ent32 = rnd(_near2["pos"] + _near2["dir"] * _near2["len"] / 2)
_wh2 = s30.parts[17:]
_sp32, _ax32 = _wh2[0], AX30[1]
_Rw2 = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])   # 허브 관(-y) → -Z(몸통 쪽)
_sp2 = _sp32.p.copy()
_bw2 = [mv._box(Part(_q.n, _Rw2 @ _q.R, _Rw2 @ (_q.p - _sp2) + _sp2, s32)) for _q in _wh2]
_lk2 = float(_sp2[2]) - min(float(b[0][2]) for _q, b in zip(_wh2, _bw2) if _q.n == "캐터필러")
_tgt32 = _near2["pos"] + _near2["dir"] * (_near2["len"] / 2 + _lk2)
_d32 = float(max(b[1][2] for b in _bw2) - min(b[0][2] for b in _bw2))
s32.move_made(A.group("30번 둘째 바퀴", _wh2), _Rw2, pivot=_sp2, shift=tuple(float(v) for v in (_tgt32 - _sp2)), dir=(0, 0, 1), hover=round(_d32 + 20.0, 2), group="mm32", marks={id(_ax32): [_ent32]})
B32 = mv.on_shaft(s32, "부시", _ax32, "-z", against=A.steps[0].parts[3], joinOrder=2)
A.steps[31].cam = (-2.55, 0.75, False, None, None, None); A.steps[31].camSrc = "eye"

# ── 33 ── 교재 87쪽 33: 32번 결과를 다시 뒤집고(X축 180°), 3번의 긴 축(부시가 끼워진 끝, 뒤집은 뒤 -Z)에 중간바퀴 1 + 새 부시 1.
s33 = SKEL[32]; s33.kw.pop("noPart", None)
s33.note = "[교재 33] 32번을 뒤집고 긴 축에 바퀴를 끼운 뒤 바깥에서 빨간 부시를 끼워요."
s33.kw["bookMark"] = {"type": "flip", "label": "32 뒤집기"}
_grp33 = [q for st in A.steps[:32] for q in st.parts if q is not MB25]
_low33 = min(float(mv._box(Part(_q.n, _Rf31 @ _q.R, _Rf31 @ (_q.p - _pv31) + _pv31, s33))[0][1]) for _q in _grp33)
_low33 = min(_low33, float((_Rf31 @ (AX3.p - _pv31) + _pv31)[1]) - float(partlib.get("중간바퀴")["size"][0]) / 2)   # 이 번호에서 끼우는 중간바퀴(반지름 38)가 바닥에 닿게
s33.move_made(A.group("32번 결과", _grp33), _Rf31, pivot=_pv31, shift=(0.0, -_low33, 0.0), hover=0.01, group="mm33", noGuide=True)
def _big_wheel(s, ax, stopper, end, body):   # 긴 축에 중간바퀴(허브 -y 가 몸 쪽) + 바깥 부시(허브 오목 바닥)
    w = mv.on_shaft(s, "중간바퀴", ax, end, R=orient("중간바퀴", {"홀면 -y": body}), against=stopper, joinOrder=1)
    b = mv.on_shaft(s, "부시", ax, end, against=(w, "h1", "recess"), joinOrder=2)
    return w, b
WH33, BU33 = _big_wheel(s33, AX3, BU7, "-z", "+Z")

# ── 34 ── 교재 88쪽 34: 반대쪽 긴 축(둘째 벌 = 뒤집은 뒤 +Z)에 같은 방식. 뒤집기 없음(책 시점만 반대쪽).
s34 = SKEL[33]; s34.kw.pop("noPart", None)
s34.note = "[교재 34] 반대쪽 긴 축에도 바퀴를 끼운 뒤 바깥에서 빨간 부시를 끼워요."
WH34, BU34 = _big_wheel(s34, A.steps[6].parts[7], A.steps[6].parts[15], "+z", "-Z")
mv.auto_hover(A)
A.steps[32].cam = (-2.45, 1.05, False, None, None, None); A.steps[32].camSrc = "eye"
A.steps[33].cam = (-0.65, 1.05, False, None, None, None); A.steps[33].camSrc = "eye"

# ── 35 ── 교재 88쪽 35: 25번에서 분리해 둔 메인보드를 앞쪽 37프레임(11번, 눕힘) 가운데 칸의 앞·뒤 줄(h12·h10)에 위에서 끼운다(링 2). 버튼 줄 앞(-X)·단자 줄 뒤(+X, 서보 쪽) — 36번 그림.
#   모드 8번 = 모드칸 3·4(design-assembly 의 cubo-4-apc). 리튬인산철 SET 는 3D 모델이 없어 그리지 않는다.
import cable3
s35 = SKEL[34]; s35.kw.pop("noPart", None)
s35.kw["madeNoPart"] = True
s35.note = "[교재 35] 메인보드를 바퀴 쪽 프레임의 구멍 2곳에 위에서 끼워요."
F11 = A.steps[10].parts[0]
R35 = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float)   # 버튼 줄(+z) 앞(-X), 단자 줄(-z) 뒤(+X)
_t35 = Part("메인보드", R35, MB25.p, s35)   # 이동량 계산용(부품에 넣지 않는다)
_sh35 = merge_shift(_t35, "p1", F11, "h12")
_H35 = round(float(partlib.get("메인보드")["size"][1]) + 20.0, 2)   # G1c: 내려오는 높이 + 여유 20
s35.move_made(A.group("메인보드", [MB25]), R35 @ MB25.R.T, pivot=MB25.p.copy(), shift=tuple(float(v) for v in _sh35), hover=_H35, group="mm35", marks="auto", recv=(F11,))
_mode35 = lambda up: [b for m in (3, 4) for b in cable3.mode_mark(MB25.p + np.array((0.0, up, 0.0)), MB25.R, m)]
s35.kw["bands"] = _mode35(_H35)   # 떠 있는 메인보드 위에 그린다
A.steps[34].cam = (-0.6, 0.85, False, None, None, None); A.steps[34].camSrc = "eye"
# ── 36 ── 교재 88쪽 36: 케이블 연결(DC모터 2 → L·R MOTOR, 서보모터 → OUTPUT 3). 선은 아래 04 창고 정리 뒤 cubo_finish.connect 가 그린다.
s36 = SKEL[35]; s36.kw["noPart"] = True   # 부품 없는 케이블 연결 번호(madeNoPart 와 함께 — 없으면 "부품이 하나도 없음")
s36.kw["madeNoPart"] = True
s36.note = "[교재 36] 메인보드 왼쪽·오른쪽에 DC모터 선을, OUTPUT 3에 서보모터 선을 연결해요."
s36.kw["bands"] = _mode35(0.0); s36.kw["bookMark"] = {"type": "caution", "label": "- 메인보드 왼쪽 / 오른쪽에 DC모터 연결\n- 서보모터 OUTPUT 3"}   # 책 36번 글
A.steps[35].cam = (-0.9, 0.8, False, None, None, None); A.steps[35].camSrc = "eye"

import stepchecks; stepchecks.apply(A, "apc")

# ── 03 부품 정리(1차) — 번호별 사용 부품(책 p82~88 그림). 리튬(35번)은 추정 ──
USED = {1: "315프레임 2, 3단블록 4, 35프레임 2 (1~7번 2개 만들기)", 2: "DC모터 2, 3단블록 2 (2벌)", 3: "큰기어 2, 축 2, 부시 2 (2벌)",
        4: "작은기어 2, T축 2 (2벌)", 5: "39프레임 2, 3단블록 4 (2벌)", 6: "없음(합치는 단계)", 7: "부시 2 (2벌)",
        8: "37프레임 2", 9: "없음(합치는 단계)", 10: "37프레임 1, 리벳 4", 11: "37프레임 1",
        12: "515프레임 1, 17프레임 1, 2열브라켓 1, 리벳 4, 8볼트 1, 너트 1", 13: "713프레임 1, 리벳 2, 8볼트 1, 너트 1",
        14: "2단블록 2", 15: "2단블록 1", 16: "2단블록 2, 3단블록 1", 17: "515프레임 1, 17프레임 1, 2열브라켓 1, 리벳 4, 8볼트 1, 너트 1",
        18: "없음(합치는 단계)", 19: "8볼트 1, 너트 1", 20: "115프레임 1", 21: "없음(합치는 단계)", 22: "2단블록 2",
        23: "27프레임 1, 2단블록 4", 24: "없음(합치는 단계)", 25: "서보모터 1, 메인보드 1", 26: "27프레임 1, 서보고정볼트 2",
        27: "기어 프레임 1, 메타 모터혼 1", 28: "5볼트 1", 29: "없음(합치는 단계)", 30: "스프라켓 2, 캐터필러 28, 축 2, 부시 2",
        31: "부시 1", 32: "부시 1", 33: "중간바퀴 1, 부시 1", 34: "중간바퀴 1, 부시 1", 35: "리튬인산철 SET 1 (3D 모델 없음)",
        36: "없음(케이블 연결 단계)"}
for _i, _u in USED.items():
    _pp = A.steps[_i - 1].note.split("\n▣ 사용 부품:")
    _tail = ("\n" + _pp[1].split("\n", 1)[1]) if len(_pp) > 1 and "\n" in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + "\n▣ 사용 부품: " + _u + _tail

# ── 04 창고 정리(1차) — 번호별 창고(slot)와 그 번호 책 그림에 보이는 앞 번호(_VIS) ──
_SLOT = {n: 1 for n in range(1, 37)}
_SLOT.update({n: 2 for n in (5, 12, 13, 15, 16, 18, 19, 20, 23, 25, 26, 28, 30)})
_SLOT.update({n: 3 for n in (14, 17, 27)})
_VIS = {n: set(range(1, n + 1)) for n in range(1, 37)}
for _n in (5, 12, 14, 17, 23, 25, 26, 27, 30): _VIS[_n] = {_n}
_VIS[13] = {12, 13}
for _n in (15, 16, 18, 19, 20): _VIS[_n] = set(range(12, _n + 1))
_VIS[26] = {25, 26}   # 25번의 서보를 그대로 설치(보드는 아래에서 숨김)
_VIS[28] = {25, 26, 27, 28}
_HIST = {5: "창고 2에서 새로 조립 → 그룹 2 (그룹 1 보관)", 6: "창고 2의 그룹 2를 창고 1로 가져와 합침", 12: "창고 2에서 새로 조립 → 그룹 2 (그룹 1 보관)", 14: "창고 3에서 새로 조립 → 그룹 3", 15: "창고 3의 그룹 3을 창고 2로 가져와 합침",
         17: "창고 3에서 새로 조립 → 그룹 3", 18: "창고 3의 그룹 3을 창고 2로 가져와 합침", 21: "창고 2의 그룹 2를 창고 1로 가져와 합침",
         23: "창고 2에서 새로 조립 → 그룹 2", 24: "창고 2의 그룹 2를 창고 1로 가져와 합침", 25: "창고 2에서 서보모터 영점 잡기",
         27: "창고 3에서 새로 조립 → 그룹 3", 28: "창고 3의 그룹 3을 창고 2로 가져와 합침", 29: "창고 2의 그룹 2를 창고 1로 가져와 합침",
         30: "창고 2에서 새로 조립 → 그룹 2 (바퀴 2개)", 31: "창고 2의 바퀴 1개를 창고 1로 가져와 합침"}
for _n in range(1, 37):
    _kw = A.steps[_n - 1].kw; _kw["slot"] = _SLOT[_n]
    if _n in _HIST: _kw["history"] = _HIST[_n]
    _hide = {str(j): "보관 중" for j in range(1, _n) if j not in _VIS[_n]}
    if _hide: _kw["hideMade"] = _hide
    _show = [j for j in sorted(_VIS[_n]) if j < _n and _SLOT[j] != _SLOT[_n]]
    if _show: _kw["showMade"] = _show
for _k in range(26, 35):   # 25번 영점용 메인보드는 잠깐 연결한 것 — 뒤 번호에서 숨긴다(35번에서 같은 보드를 가져와 붙일 때 35번부터 이 키를 뺀다)
    A.steps[_k - 1].kw.setdefault("hideMade", {})["25:%d" % s25.parts.index(MB25)] = "영점 잡기용(분리)"
# 36번 케이블(숨김이 정해진 뒤에 계산). 완성 화면 키도 함께 만든다. 큐보 규칙: DC모터 선의 메인보드 쪽은 L 빨강·R 파랑.
import cubo_finish
cubo_finish.connect(A, {36: {"servo": "3", "motors": True}}, [])
for _bands in (s36.kw["bands"], A.meta["finalBands"]):
    for _m in (_bands[-10:-5], _bands[-5:]):   # 모터마다 5개(선 3 + 띠 2), 앞 2개가 메인보드 쪽
        _m[0]["color"] = _m[1]["color"] = _m[3]["color"]
A.meta["finalSlot"] = 0
A.meta.setdefault("lift", {})["37"] = A.meta.get("lift", {}).get("36", 0.0)   # 완성 화면(감독.md 완성 마무리 2)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("apc_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("apc_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
