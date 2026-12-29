# 큐보 4권 발칸포(교재 70~79쪽) — 조립 프로그램(asmlib)으로 만든다.
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 35개 종류):
#   2단블록 15
#   3단블록 10
#   15프레임 12
#   17프레임 3
#   19프레임 1
#   115프레임 1
#   25프레임 1
#   27프레임 3
#   29프레임 3
#   35프레임 3
#   37프레임 7
#   39프레임 5
#   315프레임 2
#   59프레임 3
#   515프레임 1
#   713프레임 4
#   리벳 61
#   부시 16
#   T축 2
#   축 7
#   데코바퀴 2
#   작은기어 4
#   큰기어 2
#   DC모터 2
#   메인보드 1
#   중간바퀴 4
#   3P 케이블 1
#   너트 3
#   8볼트 3
#   터치센서 1
#   서보모터 1
#   서보고정볼트 1
#   서보혼 1
#   리튬인산철 SET 1
#   5볼트 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib import *

A = Asm("cubo-4-vulcan", "발칸포", "교재 70~79쪽 · 발칸포 (1~53단계)", camera={"target": [0, 20, -40], "radius": 420, "theta": 0.55, "phi": 1.3},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("vulcan_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("vulcan_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.

_PAGE = {1: 70, 2: 70, 3: 71, 4: 71, 5: 71, 6: 71, 7: 71, 8: 71, 9: 72, 10: 72, 11: 72, 12: 72, 13: 72, 14: 72, 15: 73, 16: 73, 17: 73, 18: 73, 19: 73, 20: 73, 21: 74, 22: 74, 23: 74, 24: 74, 25: 74, 26: 74, 27: 75, 28: 75, 29: 75, 30: 75, 31: 75, 32: 75, 33: 76, 34: 76, 35: 76, 36: 76, 37: 76, 38: 76, 39: 77, 40: 77, 41: 77, 42: 77, 43: 77, 44: 77, 45: 78, 46: 78, 47: 78, 48: 78, 49: 78, 50: 78, 51: 79, 52: 79, 53: 79}
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True) for _n in range(1, 54)]
for _k in range(1, 54): A.steps[_k - 1].cam = (-0.79, 0.95, False, None, None, None); A.steps[_k - 1].camSrc = "guess"

import moves as mv
# ── 1 ── (교재 70쪽 1번: 315프레임 2장(긴 옆벽, 3줄이 높이) 사이에 DC모터 2개. 모터 옆면 돌기 2개(2칸 간격)가 프레임 가운데 줄 2·4칸, 12·14칸에. 십자축 면이 위·가운데 쪽, 케이블은 바깥)
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 315프레임 2개 사이에 DC모터 2개를 끼운다"
R_F = rot_x(90)   # 프레임 세우기: 구멍 축(로컬 y) → +Z, 줄(로컬 z) → 위아래
# 첫 부품(새 창고 바탕, A4): y=18 = 모터 밑면(−19)이 바닥에 닿는 높이에서 옆 돌기 높이(−1), z=−17.5 = 모터 몸 반폭 15 + 프레임 반두께 2.5 (원점 중심)
back = s1.place("315프레임", R_F, (0, 18, -17.5))
mL = s1.attach("DC모터", orient("DC모터", {"돌기면 +y": "위", "돌기면 +x": "+Z"}), {"p5": (back, "h5"), "p6": (back, "h11")})       # 왼쪽(−X) 모터: 2·4칸
mR = s1.attach("DC모터", orient("DC모터", {"돌기면 +y": "위", "돌기면 +x": "-Z"}), {"p3": (back, "h41"), "p4": (back, "h35")})      # 오른쪽(+X) 모터: 14·12칸
front = s1.recv("315프레임", R_F, {"h5": (mL, "p3"), "h11": (mL, "p4"), "h35": (mR, "p6"), "h41": (mR, "p5")}, joinOrder=2)
s1.cam = (-0.56, 1.06, False, None, None, None); s1.camSrc = "fit"
mv.auto_hover(A)

# ── 2 ── (교재 70쪽 2번: 713프레임(검정 7×13) 1장 + 17프레임(빨강 1×7) 2장을 위에서. 713 은 315 의 2~14칸, 모터 안쪽 윗돌기 2개(x=±30)가 가운데 줄 4·10칸(링). 17프레임은 1·15칸(x=±70)에서 폭 방향, 가운데 4번째 구멍에 모터 바깥 윗돌기)
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 713프레임과 17프레임 2개를 모터 윗돌기에 끼운다"
top = s2.recv("713프레임", np.eye(3), {"h43": (mL, "p2"), "h49": (mR, "p2")}, hover=68.0)   # 책처럼 모터 윗면이 보이게 띄움
f17L = s2.recv("17프레임", rot_y(90), {"h4": (mL, "p1")}, hover=68.0)
f17R = s2.recv("17프레임", rot_y(90), {"h4": (mR, "p1")}, hover=68.0)
s2.cam = (-0.36, 0.83, False, None, None, None); s2.camSrc = "fit"

# ── 3 ── (교재 71쪽 3번: 713 판의 끝 열(315 의 14칸 = 끝에서 2칸), 폭 양 끝 줄(1·7줄, h13·h91)에 2단블록 2개 — 링 2곳 13칸 1줄·13칸 7줄. 27프레임은 블록 바깥(+X) 옆 돌기에 붙인 채(책 그림: 이미 붙어 있음) 함께 내린다)
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 2단블록 2개에 27프레임을 붙여 713프레임 끝에서 2번째 칸(폭 양 끝)에 끼운다"
R_B = orient("2단블록", {"돌기면 +x": "위", "돌기면 +z": "+X"})   # 끝 돌기 = 위아래, 옆 돌기 = 안팎(±X), 구멍 = 앞뒤(±Z)
bk1 = s3.attach("2단블록", R_B, {"p2": (top, "h13")})
bk2 = s3.attach("2단블록", R_B, {"p2": (top, "h91")})
R_F27 = np.array([[0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [1.0, 0.0, 0.0]])   # 긴 쪽 ±Z, 구멍 축 ±X, 폭 ±Y
f27 = s3.recv("27프레임", R_F27, {"h1": (bk1, "p3"), "h2": (bk1, "p4"), "h13": (bk2, "p3"), "h14": (bk2, "p4")}, dir=[0, 1, 0])
s3.cam = (-0.71, 0.82, False, None, None, None); s3.camSrc = "fit"
mv.auto_hover(A)
f27.extra["hover"] = bk1.extra["hover"]; f27.extra.pop("marks", None)   # 블록과 함께 같은 거리를 내려온다(책: 27프레임 화살표 없음)
f27.extra["noGuide"] = True; f27.extra["explode"] = {"step": 3, "offset": [0, 0, 0]}   # 블록에 붙은 채 함께 내려옴: 화살표 없음(noGuide), 블록 돌기(±X)와 내려오는 방향(+Y)이 달라 방향 검사 제외(explode, 꼬마기사 13번 방식)
for _p in (bk1, bk2, f27):   # 책 3번은 블록 2 + 27프레임이 한 묶음 — lift(합쳐지는 묶음, design-assembly.js playOrders together)라야 재생 때 동시에 내려온다
    _p.extra["lift"] = {"at": 3, "dir": _p.extra["dir"], "hover": _p.extra["hover"], "marks": _p.extra.get("marks", [])}

# ── 4 ── (교재 71쪽 4번: 큰기어 2개를 713 판 위 모터 십자축 자리(가운데 줄 3·11칸, x=±40)에 올리고 T축 2개를 기어 가운데 → 판 구멍 → 모터 십자 구멍(cross)에 꽂는다. ※ 모터 축에 조립. 재생: 기어 → T축)
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 큰기어 2개를 모터 축 자리에 올리고 T축 2개를 기어 가운데로 모터에 꽂는다"
R_T = rot_x(180)   # T축: 머리(−y)가 위, 십자 끝이 아래(모터 쪽)
for _m, _h in ((mL, "h42"), (mR, "h50")):
    _g = s4.place_rest("큰기어", np.eye(3), "h3", top, _h, (0, 1, 0), dir=[0, 1, 0], joinOrder=1)
    _t = s4.attach("T축", R_T, {"p1": (_g, "h3")}, dir=[0, 1, 0], joinOrder=2)
    _p1 = _t.peg("p1"); _g.extra["recv"] = True; _g.extra["marks"] = [rnd(_p1["pos"] - np.array(UP, float) * _p1["len"] / 2)]   # 기어 안내점 = 그 T축의 아래 끝(G21 축에 끼우는 기어, 모터 십자 안)
    _g.extra["faceMarks"] = [rnd(top.hole(_h)["pos"] + np.array(UP, float) * top.hole(_h)["len"] / 2)]   # 화살표가 닿는 자리 = 713 구멍 윗면(책 초록 링, 기어 아랫면)
s4.cam = (-0.67, 0.81, False, None, None, None); s4.camSrc = "fit"
mv.auto_hover(A)

# ── 5 ── (교재 71쪽 5번: 따로 만드는 자리(창고 2)에 축 2개를 세우고 아래 끝에서 작은기어 2개씩(총 4) 끼운다. 화살표 아래→위, 기어는 축 아래 끝보다 더 아래에 떠 있다. 확대 칸: 축 65mm = 아래 15 + 기어 2개 16 + 위 34)
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 축 2개에 아래쪽에서 작은기어를 2개씩 끼운다"
_hz = float(partlib.get("축")["size"][1]) / 2                                    # 축 절반 길이
_BELOW = 15.0                                                                  # 책 5번 확대 칸: 축 아래 끝 → 아래 기어 밑면(458px=65mm 중 102px)
_dx5 = top.hole("h50")["pos"] - top.hole("h42")["pos"]                          # 두 축 간격 = 6번 자리(713 3칸·11칸)
_dz5 = top.hole("h81")["pos"] - top.hole("h42")["pos"]                          # 큰기어 중심(가운데 줄) → 축 줄(+Z 30) = 큰46·작은17.6 피치 합
_BIG = [q for q in s4.parts if q.n == "큰기어"]
R_G5 = mv.mesh_gear(np.eye(3), _BIG[0].p + _dz5, _BIG[0].R, _BIG[0].p)[0]       # 큰기어와 이빨이 엇갈리게(축 십자도 같은 각도)
AX5, GE5 = [], []
for _sg in (-0.5, 0.5):                                                        # 새 창고 첫 부품: 원점 중심(A4) — 둘 사이 가운데가 원점
    _ax = s5.place("축", R_G5, tuple(_dx5 * _sg + np.array((0.0, _hz, 0.0))), dir=[0, 1, 0], joinOrder=1)
    _gl = s5.place_hang("작은기어", R_G5, "h1", _ax, "p1", _BELOW, (0, 1, 0), dir=[0, -1, 0], recv=True, joinOrder=3)   # 아래 기어(나중에 끼움)
    _gu = s5.place_rest("작은기어", R_G5, "h1", _gl, "h1", (0, 1, 0), dir=[0, -1, 0], recv=True, via=(_ax, "p1"), joinOrder=2)   # 위 기어 = 아래 기어에 맞붙음
    for _o in (_gl, _gu):
        _h = _o.world("hole", next(c for c in _o.conn["holes"] if c["id"] == "h1")); _o.extra["faceMarks"] = [rnd(_h["pos"] + np.array(_o.extra["dir"], float) * _o.extra["thick"] / 2)]
    AX5.append(_ax); GE5 += [_gl, _gu]
s5.cam = (-0.55, 0.93, False, None, None, None); s5.camSrc = "eye"
mv.auto_hover(A)

# ── 6 ── (교재 71쪽 6번: 창고 2의 기어 축 2벌을 가져와 713 판의 폭 바깥 줄 +Z 30 구멍(끝에서 4칸 = x ±40)에 위에서 통과시키고, 판 아래에서 빨간 부시 2개를 아래→위로 끼운다)
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 기어 축 2벌을 713프레임에 꽂고 아래에서 부시로 고정한다"
_ytop = float(top.hole("h81")["pos"][1] + top.hole("h81")["len"] / 2)           # 713 윗면
_sh6 = np.array([0.0, _ytop - float(GE5[0].p[1] - partlib.get("작은기어")["size"][1] / 2), float(_dz5[2])])   # 아래 기어 밑면이 판 윗면에 앉는 이동량
_bot6 = float(AX5[0].p[1] - _hz + _sh6[1])                                       # 옮긴 뒤 축 아래 끝
s6.move_made(Group("5번 기어 축", AX5 + GE5), np.eye(3), pivot=(0.0, 0.0, 0.0), shift=tuple(float(v) for v in _sh6), dir=[0, 1, 0], hover=round(_ytop - _bot6 + 20.0, 1), group="mm6axle",
             marks={id(_a): [rnd(np.array((float(_a.p[0]), _ytop, float(_a.p[2] + _sh6[2]))))] for _a in AX5})   # 20 = 규칙 G1c(관통 길이 + 20), 화살표는 축 끝 → 판 윗면 구멍
BU6 = [mv.on_shaft(s6, "부시", _a, (0, -1, 0), against=top, joinOrder=2) for _a in AX5]
s6.cam = (-0.58, 1.04, False, None, None, None); s6.camSrc = "fit"
mv.auto_hover(A)

# ── 7 ── (교재 71쪽 7번: 따로 만드는 자리(창고 2)에서 2단블록 2개를 ㄱ자로. 뒤 블록 = 구멍이 보는 쪽(-X), 옆 돌기 위아래, 긴 쪽 Z. 앞 블록 = 구멍 위, 옆 돌기 ±Z, 긴 쪽 X — 끝 돌기(+X)가 뒤 블록의 보는 쪽 오른쪽(+Z) 구멍으로(화살표 1개, 결합 전))
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.kw["slot"] = 2   # 창고 2(끝의 슬롯 배정과 같은 값) — auto_hover 가 본체(창고 1) 부품을 장애물로 보지 않게 미리 정한다
s7.note = "[교재 7] 2단블록 끝 돌기를 다른 2단블록 구멍에 끼워 ㄱ자로 만든다"
R_BK = orient("2단블록", {"돌기면 +z": "위", "홀면 +y": "-X"})
bkB = s7.place("2단블록", R_BK, (-20, 10, 0))   # 새 창고 첫 부품(A4): y10 = 아래 돌기 끝이 바닥. x=-20 = 8번 29프레임이 원점에 오는 자리(3칸)
bkF = s7.attach("2단블록", np.eye(3), {"p1": (bkB, "h1")})
s7.cam = (-0.68, 0.84, False, None, None, None); s7.camSrc = "eye"
mv.auto_hover(A)

# ── 8 ── (교재 71쪽 8번: 29프레임을 눕히고 -X 끝 앞 줄(+Z) 구멍에 리벳 1개. 7번 ㄱ자 묶음이 내려와 앞 블록 첫 구멍이 리벳 위에, 뒤 블록 아래 돌기 2개가 3칸 두 줄에. 새 2단블록은 +X 끝 9칸 두 줄에)
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.kw["slot"] = 2   # 창고 2(끝의 슬롯 배정과 같은 값) — auto_hover 가 본체(창고 1) 부품을 장애물로 보지 않게 미리 정한다
s8.note = "[교재 8] 29프레임에 리벳을 꽂고 7번 묶음과 2단블록을 끼운다"
f29 = s8.recv("29프레임", np.eye(3), {"h5": (bkB, "p5"), "h6": (bkB, "p6")})
f29.extra["noGuide"] = True
for _k in ("recv", "dir", "marks"): f29.extra.pop(_k, None)
rv8 = mv.rivets(s8, f29, ["h2"])[0]
bkN = s8.attach("2단블록", R_BK, {"p5": (f29, "h17"), "p6": (f29, "h18")}, joinOrder=3)
s8.move_made(Group("7번 ㄱ자 묶음", [bkB, bkF]), np.eye(3), pivot=(0.0, 0.0, 0.0), dir=[0, 1, 0], hover=round(mv.plate_hover(), 1), group="mm8L", marks="auto", recv=(bkF,))   # G12: 리벳 위에 얹는 높이
for _q in (bkB, bkF): _q.extra["settleOrder"] = 2   # 재생 순서: 리벳(1) → ㄱ자 묶음(2, 옮겨 오는 묶음은 화면이 joinOrder 가 아니라 settleOrder 를 읽는다) → 새 블록(3)
s8.cam = (-0.54, 0.79, False, None, None, None); s8.camSrc = "fit"
mv.auto_hover(A)

# ── 9 ── (교재 72쪽 9번 "6 + 8": 8번 묶음을 창고 1 로. 29프레임을 세워(리벳 줄이 위, 블록 면이 713 판 안쪽, 긴 쪽이 판 폭 방향) 3번 블록 반대쪽 끝 1열·폭 양 끝 줄(링 2곳)에 2단블록 아래 끝돌기 2개, 화살표 2개·결합 전)
s9 = SKEL[8]; s9.kw.pop("noPart", None); s9.kw["madeNoPart"] = True
s9.kw["slot"] = 1
s9.note = "[교재 9] 8번에서 만든 29프레임 묶음을 세워 713프레임 끝 1열(폭 양 끝 줄)에 끼운다"
import obb
_R9 = obb.align_R({(0, 0, 1): (0, 1, 0), (0, 1, 0): (1, 0, 0)})   # 8번의 +Z(리벳 줄) → 위, +Y(블록 면) → 판 안쪽(+X)
_t9 = Part("2단블록", _R9 @ bkB.R, _R9 @ bkB.p, s9, {})   # 이동량 계산용(놓지 않음): 3칸 블록 아래 끝돌기 p1 → 713 판 h1(1열 1줄)
_sh9 = merge_shift(_t9, "p1", top, "h1")
_g9 = [bkB, bkF, f29, rv8, bkN]
_z9 = [w["pos"][2] + k * w["len"] / 2 for q in _g9 for c in q.conn["pegs"] for w in (q.peg(c["id"]),) for k in (-abs(w["dir"][2]), abs(w["dir"][2]))]   # 묶음 높이(세운 뒤 위아래 = 8번의 Z)
s9.move_made(Group("8번 묶음", _g9), _R9, pivot=(0.0, 0.0, 0.0), shift=tuple(float(v) for v in _sh9), dir=[0, 1, 0], hover=round(float(max(_z9) - min(_z9)) + 20.0, 1), group="mm9side", marks="auto")
for _q in _g9: _q.extra["settleOrder"] = 2   # 재생: 묶음 전체가 함께 내려온다
s9.cam = (-0.87, 1.06, False, None, None, None); s9.camSrc = "fit"
mv.auto_hover(A)

# ── 10 ── (교재 72쪽 10번: 창고 2에서 뒤집어 붙일 윗판. 검정 515프레임(긴 축 X, 아래) 위에 713프레임(긴 축 Z)을 L 자로. 리벳 2개는 515 +X 끝 열(15칸)의 1·5줄 = 713 의 -X 쪽 2번째 줄 5·9칸. 8볼트(위)·너트(아래)는 515 15칸 3줄 = 713 2번째 줄 7칸)
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.kw["slot"] = 2; s10.kw["hideMade"] = {str(_m): "" for _m in (5, 7, 8)}   # auto_hover 가 옮겨 간 앞 창고 2 부품을 장애물로 보지 않게(끝의 숨김 배정이 덮어쓴다)
s10.note = "[교재 10] 515프레임에 713프레임을 리벳 2개와 8볼트·너트로 붙인다"
f515 = s10.place("515프레임", np.eye(3), (0, 2.5, 0))   # 새 창고 첫 부품(A4)
R_713 = rot_y(90)   # 713 긴 쪽(13칸) = Z, 7줄 = X(1줄이 -X)
rv10 = mv.rivets(s10, f515, ["h15", "h75"])
f713 = mv.plate_on_rivets(s10, "713프레임", R_713, rv10, ["h22", "h18"], faceFromHole=True)
bt10 = s10.attach("8볼트", np.eye(3), {"p1": (f713, "h20")}, joinOrder=3)   # 재생 순서: 리벳 → 판 → 8볼트 → 너트
bt10.extra["pegDepth"] = bt10.conn["pegs"][0]["len"]
nt10 = s10.recv("너트", np.eye(3), {"h1": (bt10, "p1")}, joinOrder=4)
nt10.extra["hover"] = round(2 * mv.plate_hover(), 1)   # 책처럼 판 아래로 보이게 멀리 띄움(G12 계산값, auto_hover 기본은 판에 가려짐)
s10.cam = (-0.56, 0.74, False, None, None, None); s10.camSrc = "fit"
mv.auto_hover(A)

floor_lift(A, 10)

# ── 11 ── (교재 72쪽 11번: 흰 59프레임(5×9)을 515 위에 긴 축 같게, 713 옆에 맞닿게(515 5~13칸). 59 가까운 줄(5줄)이 515 먼 줄(1줄)에 얹혀 59 는 -Z 로 튀어나온다. 리벳 515 1줄 5칸·11칸(책 "5칸"), 8볼트·너트 515 1줄 8칸 = 59 5줄 4칸)
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.kw["slot"] = 2; s11.kw["hideMade"] = {str(_m): "" for _m in (5, 7, 8)}
s11.note = "[교재 11] 흰 59프레임을 515프레임에 리벳 2개와 8볼트·너트로 붙인다"
rv11 = mv.rivets(s11, f515, ["h5", "h11"])
f59 = mv.plate_on_rivets(s11, "59프레임", np.eye(3), rv11, ["h5", "h35"], faceFromHole=True)
bt11 = s11.attach("8볼트", np.eye(3), {"p1": (f59, "h20")}, joinOrder=3)
bt11.extra["pegDepth"] = bt11.conn["pegs"][0]["len"]
nt11 = s11.recv("너트", np.eye(3), {"h1": (bt11, "p1")}, joinOrder=4)
nt11.extra["hover"] = round(2 * mv.plate_hover(), 1)   # 책처럼 판 아래로 보이게 멀리 띄움(G12 계산값, auto_hover 기본은 판에 가려짐)
s11.cam = (-0.55, 0.79, False, None, None, None); s11.camSrc = "fit"
mv.auto_hover(A)
floor_lift(A, 11)

# ── 12 ── (교재 72쪽 12번: 회색 37프레임(3×7)을 515 1~7칸·2~4줄에(흰 판 옆 같은 층). 리벳 4개 = 515 1칸 2·4줄, 7칸 2·4줄. 8볼트·너트 = 가운데 515 4칸 3줄)
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.kw["slot"] = 2; s12.kw["hideMade"] = {str(_m): "" for _m in (5, 7, 8)}
s12.note = "[교재 12] 회색 37프레임을 515프레임에 리벳 4개와 8볼트·너트로 붙인다"
rv12 = mv.rivets(s12, f515, ["h16", "h46", "h22", "h52"])
f37 = mv.plate_on_rivets(s12, "37프레임", np.eye(3), rv12, ["h1", "h3", "h19", "h21"], faceFromHole=True)
bt12 = s12.attach("8볼트", np.eye(3), {"p1": (f37, "h11")}, joinOrder=3)
bt12.extra["pegDepth"] = bt12.conn["pegs"][0]["len"]
nt12 = s12.recv("너트", np.eye(3), {"h1": (bt12, "p1")}, joinOrder=4)
nt12.extra["hover"] = round(mv.plate_hover(), 1)   # 책처럼 판 아래로 보이게 멀리 띄움(G12 계산값, auto_hover 기본은 판에 가려짐)
s12.cam = (-0.55, 0.79, False, None, None, None); s12.camSrc = "eye"
mv.auto_hover(A)
floor_lift(A, 12)

# ── 13 ── (교재 72쪽 13번: 3단블록 2개를 긴 축 Z 로 세워 끝돌기 아래 2개(±10)를 회색 37(x=-20: h16·h18)과 713(x=60: h8·h6)에, 그 위 39프레임(긴 축 X, x=-20~60)의 네 모서리 구멍을 블록 위 끝돌기 4개에. 셋 다 결합 전)
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.kw["slot"] = 2; s13.kw["hideMade"] = {str(_m): "" for _m in (5, 7, 8)}
s13.note = "[교재 13] 3단블록 2개를 37프레임·713프레임에 끼우고 그 위에 39프레임을 얹는다"
R_B13 = orient("3단블록", {"돌기면 +z": "위", "돌기면 +x": "+Z"})   # 옆 돌기 위아래, 긴 쪽 Z, 구멍 ±X
bkL13 = s13.attach("3단블록", R_B13, {"p8": (f37, "h16"), "p7": (f37, "h18")}, joinOrder=3)
bkR13 = s13.attach("3단블록", R_B13, {"p8": (f713, "h8"), "p7": (f713, "h6")}, joinOrder=3)
f39 = s13.recv("39프레임", np.eye(3), {"h1": (bkL13, "p5"), "h3": (bkL13, "p3"), "h25": (bkR13, "p5"), "h27": (bkR13, "p3")}, joinOrder=4)
for _b in (bkL13, bkR13): _b.extra["skipMates"] = ["3단블록.p4", "3단블록.p6"]   # 책 13번은 블록 양끝 돌기만 화살표(가운데 돌기도 꽂히지만 안 그린다)
s13.cam = (-0.55, 0.79, False, None, None, None); s13.camSrc = "eye"
mv.auto_hover(A)
floor_lift(A, 13)

# ── 14 ── (교재 72쪽 14번 "13 뒤집기": 창고 2의 10~13번 윗판 묶음을 뒤집어 본체 위에. 39프레임·3단블록이 아래, 515 가 맨 위. 713 의 긴 쪽 = 본체 긴 쪽(X), 515 의 713 끝(+X) = +Z, 흰 59 = -X. 링 8곳 = 왼쪽 벽 블록 돌기 3(z -50·-40 은 흰 59, -30 은 713) + 앞 2 + 오른쪽 3(축 2개가 713 구멍 통과), 결합 전)
s14 = SKEL[13]; s14.kw.pop("noPart", None); s14.kw["madeNoPart"] = True
s14.kw["slot"] = 1
s14.note = "[교재 14] 13번 윗판 묶음을 뒤집어 본체 블록 돌기와 기어 축에 끼운다"
_R14 = obb.align_R({(1, 0, 0): (0, 0, 1), (0, 1, 0): (0, -1, 0)})   # 뒤집기: 8번의 +X(515 의 713 끝) → +Z, 윗면 → 아래
_g14 = [q for _n in (10, 11, 12, 13) for q in SKEL[_n - 1].parts]
_hb = min(f713.conn["holes"], key=lambda c: float(np.linalg.norm(f713.world("hole", c)["pos"] - (f713.p + np.array((30.0, 0.0, 60.0))))))   # 713 모서리 쪽 구멍(8번 좌표 x+30, z+60 → 본체 (+60, +30))
_tp = bk2.peg("p1")["pos"]   # 3번 블록(오른쪽 +Z) 위 끝돌기
_sh14 = tuple(float(v) for v in (_tp - _R14 @ f713.world("hole", _hb)["pos"]))
_y14 = [w["pos"] for q in _g14 for c in q.conn["holes"] + q.conn["pegs"] for w in (q.world("hole" if c in q.conn["holes"] else "peg", c),)]
_low14 = min((_R14 @ p)[1] + _sh14[1] for p in _y14)                                            # 옮긴 뒤 묶음의 가장 낮은 점
_h14 = round(float(max(_a.world("peg", c)["pos"][1] + _a.world("peg", c)["len"] / 2 for _a in AX5 for c in _a.conn["pegs"]) - _low14) + 20.0, 1)   # G1c: 가장 높은 장애물(기어 축 끝) 위로 + 20
s14.move_made(Group("13번 윗판 묶음", _g14), _R14, pivot=(0.0, 0.0, 0.0), shift=_sh14, dir=[0, 1, 0], hover=_h14, group="mm14lid", marks="auto", recv=(f713, f59))
for _q in _g14: _q.extra["settleOrder"] = 2   # 재생: 묶음 전체가 함께 내려온다
s14.kw["bookMark"] = {"type": "flip", "label": "13 뒤집기"}
s14.cam = (-0.59, 0.79, False, None, None, None); s14.camSrc = "fit"
mv.auto_hover(A)
floor_lift(A, 14)

# ── 15 ── (교재 73쪽 15번: 뚜껑 713 판 위로 나온 작은기어 축 2개에 빨간 부시를 위에서 아래로, 판 윗면에 닿게. 결합 전, 화살표 2개)
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 기어 축 2개에 위에서 부시를 끼운다"
BU15 = [mv.on_shaft(s15, "부시", _a, (0, 1, 0), against=f713, joinOrder=2) for _a in AX5]   # 책의 앞 검정 판 = 14번에서 뒤집어 온 713(축이 통과)
for _b, _a in zip(BU15, AX5): _b.extra["hover"] = round(float((_a.p[1] + _hz) - (_b.p[1] - partlib.get("부시")["size"][1] / 2)) + 20.0, 1)   # G1c: 판 위로 나온 축 길이 + 20(축 끝 위에 완전히 떠 보이게, auto_hover 기본은 축 끝에 붙어 화살표가 안 보임)
s15.cam = (-0.62, 0.90, False, None, None, None); s15.camSrc = "fit"
mv.auto_hover(A)
floor_lift(A, 15)

# ── 16 ── (교재 73쪽 16번: 같은 축 2개에 중간바퀴를 눕혀 위에서, 살 보이는 면이 위·허브(구멍 면 -y)가 아래, 부시 위에 앉음. 결합 전, 화살표 2개)
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 기어 축 2개에 위에서 중간바퀴를 끼운다"
WH16 = [mv.on_shaft(s16, "중간바퀴", _a, (0, 1, 0), R=orient("중간바퀴", {"홀면 -y": "아래"}), against=_b, joinOrder=3) for _a, _b in zip(AX5, BU15)]
for _b, _a in zip(WH16, AX5): _b.extra["hover"] = round(float((_a.p[1] + _hz) - (_b.p[1] - partlib.get("중간바퀴")["size"][1] / 2)) + partlib.get("중간바퀴")["size"][1] + 20.0, 1)   # G1c: 축 위로 나온 길이 + 바퀴 두께 + 20(눕힌 바퀴가 화살표를 가려 책처럼 높이 띄움)
s16.cam = (-0.65, 0.95, False, None, None, None); s16.camSrc = "fit"
mv.auto_hover(A)
floor_lift(A, 16)

# ── 17 ── (교재 73쪽 17번: ※ 서보모터 영점 잡기 안내(결합 없음). 창고 2에 서보모터(세워서 출력축 위·선 먼 쪽)와 그 왼쪽 메인보드(윗면 위·OUTPUT 3 먼 쪽), 케이블 OUT3. 영점 뒤 분리 — 서보는 18번, 메인보드는 45번에서 이 부품을 옮겨 쓴다)
s17 = SKEL[16]; s17.kw.pop("noPart", None); s17.kw["guideOnly"] = True
s17.kw["slot"] = 2
_NL = chr(10)
s17.note = "[교재 17] ※ 서보모터 영점 잡기" + _NL + "- 케이블의 검정색 선이 화살표 방향에 위치하도록 연결" + _NL + "- 메인보드 OUT3에 서보모터를 연결한 다음 전원 켜기" + _NL + "- 영점 조절이 끝나면 메인보드와 분리한 다음 조립 진행"
R_SV17 = np.diag([-1.0, 1.0, -1.0])   # 출력축 위, 로컬 +z(선) → -Z(먼 쪽)
_half = lambda n, R: np.abs(np.array(R, float)) @ (np.array(partlib.get(n)["size"], float) / 2)
SV17 = s17.place("서보모터", R_SV17, (0, float(_half("서보모터", R_SV17)[1]), 0))   # 새 창고 첫 부품(바닥에 닿게)
MB17 = s17.place("메인보드", np.eye(3), (-float(_half("서보모터", R_SV17)[0] + _half("메인보드", np.eye(3))[0]) - 40.0, float(_half("메인보드", np.eye(3))[1]), 0))
SV17.extra["loose"] = True; MB17.extra["loose"] = True
import cubo_finish as _cf17
s17.kw["bands"] = _cf17.board_cables((np.array(MB17.p, float), np.array(MB17.R, float)), (np.array(SV17.p, float), np.array(SV17.R, float)), [], port="3")   # OUT3 잭(긴 중간 선은 그리지 않는다)
s17.kw["bookMark"] = {"type": "caution", "label": "케이블의 검정색 선이 화살표 방향에 위치하도록 연결 · 메인보드 OUT3에 서보모터를 연결한 다음 전원 켜기 · 영점 조절이 끝나면 메인보드와 분리한 다음 조립 진행"}
s17.cam = (0.0, 0.5, False, None, None, None); s17.camSrc = "eye"   # 책: 정면에서 약간 내려다봄(mkfit3d 17_P 거친 해 θ −0.27~0.18, φ 0.47~0.51)

# ── 18 ── (교재 73쪽 18번: 17번 서보(창고 2)를 창고 1 본체로 옮겨, 뒤집힌 흰 59프레임의 -X 끝 줄(x=-60) z=-90·-70 구멍(초록 링 2)에 아래 돌기 p2·p4, 가운데 z=-80 구멍(노랑 링)으로 서보고정볼트를 판 아래에서 올려 서보 s2 에. 출력축 위·혼 쪽 끝 -Z(바퀴에서 먼 쪽) = 17번 자세 그대로 평행 이동. 메인보드는 창고 2)
s18 = SKEL[17]; s18.kw.pop("noPart", None)
s18.kw["slot"] = 1; s18.kw["hideMade"] = {"17:1": "창고 2 보관"}
s18.note = "[교재 18] ※ 모터 방향 주의. 서보모터를 흰 59프레임 위에 세워 아래 돌기 둘을 구멍에 끼우고, 판 아래에서 서보고정볼트를 올려 조여요."
_hz18 = lambda z: next(c["id"] for c in f59.conn["holes"] if np.allclose(f59.world("hole", c)["pos"][[0, 2]], (-60.0, z), atol=0.5))   # 흰 59 -X 끝 줄 구멍
_t18 = Part("서보모터", SV17.R, SV17.p, s18, {})
_sh18 = merge_shift(_t18, "p2", f59, _hz18(-90.0))
s18.move_made(Group("서보모터", [SV17]), np.eye(3), pivot=(0.0, 0.0, 0.0), shift=tuple(float(v) for v in _sh18), dir=[0, 1, 0], hover=round(mv.plate_hover(), 1), group="mm18servo", marks="auto")
_m18 = s18.kw["moveMade"]["%d:%d" % (SV17.step.index, SV17.step.parts.index(SV17))]
_m18["marks"] = [m for m in _m18["marks"] if abs(m[2] - f59.world("hole", next(c for c in f59.conn["holes"] if c["id"] == _hz18(-80.0)))["pos"][2]) > 1]   # 가운데 자리 화살표는 볼트가 그린다(책 초록 2 + 노랑 1)
BT18 = s18.attach("서보고정볼트", np.diag([1.0, -1.0, -1.0]), {"p1": (f59, _hz18(-80.0))}, dir=[0, -1, 0], joinOrder=2, hostPose=True)   # 머리가 판 아래, 몸통이 가운데 구멍을 지나 서보 나사 구멍(s2)으로
BT18.extra["pegDepth"] = float(BT18.conn["pegs"][0]["len"])
s18.kw["bookMark"] = {"type": "caution", "label": "모터 방향 주의"}
s18.cam = (-2.13, 0.91, False, None, None, None); s18.camSrc = "fit"
mv.auto_hover(A)
floor_lift(A, 18)

# ── 19 ── (교재 73쪽 19번, 19~21번은 2벌 — 둘째 벌은 21번에서 복사: 창고 2 옆판. 37프레임 2장을 긴 변끼리 나란히(긴 축 Z, 3칸 폭 = X), 각 가운데 줄 3·5칸에 리벳, 그 위 35프레임(긴 축 X, 가로질러 이음매에 걸침)의 2·5칸 1·3줄. 결합 전, 화살표 4개)
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.kw["slot"] = 2; s19.kw["hideMade"] = {str(_m): "" for _m in (5, 7, 8, 10, 11, 12, 13)}; s19.kw["hideMade"]["17:1"] = "창고 2 보관"
s19.note = "[교재 19] 37프레임 2개를 나란히 놓고 리벳을 2개씩 꽂은 뒤 35프레임을 걸쳐 끼운다"
R_37 = rot_y(90)   # 37 긴 쪽(7칸) = Z, 3줄 = X
_w37 = float(partlib.get("37프레임")["size"][2])
fa19 = s19.place("37프레임", R_37, (-_w37 / 2, float(partlib.get("37프레임")["size"][1]) / 2, 0))   # 새 작업대 첫 판(A4): 두 장을 합친 폭이 원점 중심
fb19 = s19.place_next("37프레임", R_37, "h11", fa19, "h11", (_w37, 0, 0))   # 오른쪽 판: 긴 변끼리 맞닿게
rvA19 = mv.rivets(s19, fa19, ["h8", "h14"])   # 가운데 줄 3·5칸(z=+10, -10)
rvB19 = mv.rivets(s19, fb19, ["h8", "h14"])
# 규칙 ⑦(같은 부품은 결합 전에 붙여 두지 않는다, 옆으로 벌리지 않고 높이만): 오른쪽 판과 그 리벳을 위로. 리벳 띄움 = 판 띄움 + 리벳 기본 띄움
fb19.extra.update(dir=[0, 1, 0], hover=round(mv.plate_hover(), 1), noGuide=True, joinOrder=0.5, lifted=True)
for _r in rvB19: _r.extra["hover"] = round(fb19.extra["hover"] + mv.hovercheck.HOVER, 1)
f35 = mv.plate_on_rivets(s19, "35프레임", np.eye(3), rvA19 + rvB19, ["h6", "h4", "h15", "h13"], faceFromHole=True)   # 35 2칸·5칸(책 초록 링), 1칸(-X) 끝이 왼쪽 37
s19.cam = (-0.70, 0.68, False, None, None, None); s19.camSrc = "fit"
mv.auto_hover(A)
floor_lift(A, 19)

# ── 20 ── (교재 73쪽 20번: 35프레임 -X 끝 1칸 줄(1·3줄)에 리벳 2개, 그 위 3단블록(긴 축 Z, 구멍 위, 옆 돌기 ±X)의 바깥 두 구멍 h1·h3. 결합 전, 화살표 2개)
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.kw["slot"] = 2; s20.kw["hideMade"] = dict(s19.kw["hideMade"])
s20.note = "[교재 20] 35프레임 끝에 리벳 2개를 꽂고 3단블록을 끼운다"
rv20 = mv.rivets(s20, f35, ["h1", "h3"])   # 35 1칸(-X 끝) 1·3줄
bk20 = mv.plate_on_rivets(s20, "3단블록", rot_y(90), rv20, ["h3", "h1"], faceFromHole=True)   # 블록 긴 쪽 Z
s20.cam = (-0.71, 0.84, False, None, None, None); s20.camSrc = "fit"
mv.auto_hover(A)
floor_lift(A, 20)

# ── 21 ── (교재 74쪽 21번: 37 두 장 아래면(-y)에서 빨간 15프레임 2개(긴 축 X, 이음매를 가로지름, 양 끝 줄 z=±30)를 리벳 6개로. 1·3·5칸 = x -15·5·25(블록 쪽 -X 끝 열은 비움, 책 링 2·4·6칸 × 1·7줄). 결합 전, 화살표 6개)
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.kw["slot"] = 2; s21.kw["hideMade"] = dict(s19.kw["hideMade"])
s21.note = "[교재 21] 빨간 15프레임에 리벳을 3개씩 꽂아 37프레임 아래에서 끼운다. 19~21번을 2개 만든다"
_R180 = np.diag([1.0, -1.0, -1.0])   # 리벳을 아래에서 위로 끼우는 자세
_RED = [(("h2", "h1", "h3")), (("h20", "h19", "h21"))]   # 왼쪽 37 2줄(x=-15), 오른쪽 37 1·3줄(x=5·25) — 앞 = z +30, 뒤 = z -30
f15 = []
for _fa_h, _fb_h1, _fb_h3 in _RED:
    _rv = mv.rivets(s21, fa19, [_fa_h], face="-y", R=_R180) + mv.rivets(s21, fb19, [_fb_h1, _fb_h3], face="-y", R=_R180)
    f15.append(mv.plate_on_rivets(s21, "15프레임", np.eye(3), _rv, ["h1", "h3", "h5"], face="+y", faceFromHole=True))
# 19~21번 둘째 벌은 새로 만들지 않고 복사해 창고 4 에 보관, 22번에서 꺼낸다(A3)
_cp21 = s21.copy_to_slot(Group("19~21번 옆판 한 벌", [q for _s in (s19, s20, s21) for q in _s.parts]), 4, "19~21번 둘째 벌", until=22, shift=(0.0, 0.0, 100.0))
s21.cam = (-1.05, 0.96, False, None, None, None); s21.camSrc = "fit"
mv.auto_hover(A)
floor_lift(A, 21)
# ── 22 ── (교재 74쪽 22번: 옆판 두 벌을 세워(3단블록 = -X 끝이 아래) 빨간 프레임끼리 마주 보게. 첫 벌은 -X 쪽(블록 면 -X 바깥, 빨강 +X), 둘째 벌(창고 4)은 +X 쪽(빨강 -X, 블록 면 +X 바깥). 새 리벳 4 = 빨간 15프레임 2·4칸, 가로 방향, 결합 전 화살표)
s22 = SKEL[21]; s22.kw.pop("noPart", None)
s22.kw["slot"] = 2; s22.kw["hideMade"] = dict(s19.kw["hideMade"])
s22.note = "[교재 22] 옆판 두 벌을 세워 빨간 프레임이 마주 보게 놓고 리벳 4개로 끼운다"
_set1 = Group("19~21번 옆판 첫 벌", [q for _s in (s19, s20, s21) for q in _s.parts if "copyOf" not in q.extra])
_R1 = rot_z(90)   # 원래 +X → 위, 블록 면(+Y) → -X, 빨강(-Y) → +X
_up = -min(float((_R1 @ q.p)[1] - np.abs((_R1 @ q.R)[1]) @ (np.array(q.conn["size"], float) / 2)) for q in _set1.parts)   # 세운 뒤 가장 낮은 점이 바닥(y=0)
s22.move_made(_set1, _R1, pivot=(0.0, 0.0, 0.0), shift=(0.0, _up, 0.0), hover=0.01, noGuide=True)
rv22 = [r for _f in f15 for r in mv.rivets(s22, _f, ["h2", "h4"], face="-y", R=_R1 @ _R180, hover=2 * mv.hovercheck.HOVER)]   # 첫 벌 빨간 프레임의 +X 면. 책처럼 리벳이 먼 판 가까이(첫 벌 뒤에 가려지지 않게)
_R22 = rot_y(180) @ _R1   # 둘째 벌: 3단블록 아래 그대로, 빨강 -X · 블록 면 +X
_red2 = [q for q in _cp21.parts if q.n == "15프레임"]
# 둘째 벌 자리: 빨간 프레임의 2칸 구멍이 그 자리 리벳의 바깥 돌기를 받는다(recv 의 리벳 규칙과 같다: 판 면이 리벳 가운데에 닿는다)
_t22 = min([Part("15프레임", _R22 @ q.R, _R22 @ q.p, s22, {}) for q in _red2], key=lambda t: t.p[2])   # z 가 작은 쪽을 z 가 작은 리벳 자리에
_r22 = min(rv22, key=lambda r: (r.p[2], r.p[1]))
_sh22 = np.array(_r22.p, float) + np.array([_t22.hole("h2")["len"] / 2, 0.0, 0.0]) - _t22.hole("h2")["pos"]
s22.move_made(_cp21, _R22, pivot=(0.0, 0.0, 0.0), shift=tuple(float(v) for v in _sh22), dir=[1, 0, 0], hover=round(mv.plate_hover() + mv.hovercheck.HOVER, 1), group="mm22side", marks={id(q): [] for q in _cp21.parts}, recv=tuple(_red2))   # 책처럼 두 벌 사이를 넓게
for _q in _red2: s22.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["marks"] = join_marks(_q, rv22)   # 초록 링 = 빨간 프레임 구멍, 화살표 = 리벳 끝에서(G23)
for _q in _cp21.parts: _q.extra["settleOrder"] = 2   # 재생: 리벳 → 둘째 벌
s22.cam = (-0.74, 1.24, False, None, None, None); s22.camSrc = "fit"   # mkfit3d 22_U 평균 2.64px. 책: -X 쪽에서 약간 앞·위 — 왼쪽 판 블록 면, 오른쪽 판 빨간 면
mv.auto_hover(A)
floor_lift(A, 22)

# ── 23 ── (교재 74쪽 23번: 22번 옆판 묶음(창고 2)을 창고 1 로. 두 3단블록 아래 바깥 돌기를 맨 위 515 판의 x=±20 열, z=-30·-50 구멍에(책 초록 링 4 = 판의 주황 리벳 x=±20 z=-20 바로 다음 칸). 가운데 돌기도 z=-40 에 들어가지만 책은 링을 안 그린다. 새 부품 없음, 결합 전 화살표 4개)
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 22번 옆판 묶음의 3단블록 돌기를 검정 515프레임 구멍에 끼운다"
_set23 = Group("22번 옆판 묶음", [q for _s in (s19, s20, s21, s22) for q in _s.parts])
_h515 = next(c["id"] for c in f515.conn["holes"] if np.allclose(f515.world("hole", c)["pos"][[0, 2]], (-20.0, -50.0), atol=0.5))
_sh23 = merge_shift(bk20, "p7", f515, _h515)
_mk23 = {id(q): [] for q in _set23.parts}
for _q in _set23.parts:
    if _q.n != "3단블록": continue
    _q.extra["skipMates"] = ["3단블록.p6"]   # 화면 맞물림 화살표에서 가운데 돌기를 뺀다
    _t = Part(_q.n, _q.R, _q.p + _sh23, s23, {})
    _mk23[id(_q)] = [m for m in join_marks(_t, [f515]) if abs(m[2] + 40.0) > 1]   # 가운데 돌기(z=-40)는 책에 링이 없다
s23.move_made(_set23, np.eye(3), pivot=(0.0, 0.0, 0.0), shift=tuple(float(v) for v in _sh23), dir=[0, 1, 0], hover=round(mv.plate_hover(), 1), group="mm23side", marks=_mk23)
s23.cam = (1.90, 0.88, False, None, None, None); s23.camSrc = "fit"   # mkfit3d 23_P 9점 평균 0.63px
mv.auto_hover(A)
floor_lift(A, 23)

# ── 24 ── (교재 74쪽 24번: 새 작업대(창고 2). 흰 59프레임 위 네 모서리에 2단블록 4개(긴 축 X, 1·2칸과 8·9칸, 1·5줄, 책에 이미 끼운 모양)를 두고 같은 59프레임을 블록 위 끝돌기 8개에. 결합 전 화살표 8)
s24 = SKEL[23]; s24.kw.pop("noPart", None)
s24.kw["slot"] = 2; s24.kw["hideMade"] = {str(_m): "" for _m in range(1, 24)}
s24.note = "[교재 24] 흰 59프레임 네 모서리에 2단블록 4개를 끼우고 그 위에 59프레임을 덮는다"
f59a = s24.place("59프레임", np.eye(3), (0, float(partlib.get("59프레임")["size"][1]) / 2, 0))   # 새 작업대 첫 판(A4)
R_B24 = rot_x(-90)   # 2단블록: 긴 축 X, 옆 돌기 위아래, 구멍 ±Z
BK24 = [mv.pegs_into(s24, "2단블록", R_B24, f59a, [(_c, _r), (_c + 1, _r)], hole_face="+y", pegs=["p6", "p5"], seated=True) for _c in (1, 8) for _r in (1, 5)]
f59b = mv.plate_on(s24, "59프레임", np.eye(3), [(_b, _p, (_c + _k, _r)) for _b, (_c, _r) in zip(BK24, [(_c, _r) for _c in (1, 8) for _r in (1, 5)]) for _k, _p in enumerate(("p3", "p4"))], joinOrder=2, hover=round(2 * mv.plate_hover(), 1))   # 책처럼 두 판 사이를 넓게(뒤 블록·화살표 8개가 보이게)
s24.cam = (-0.65, 0.77, False, None, None, None); s24.camSrc = "eye"   # axes_fit 24_P 45점 0.98px θ −0.36 φ 0.77, 롤 11° 라 책 모서리 기울기에 맞춘 눈 카메라
mv.auto_hover(A)
floor_lift(A, 24)

# ── 25 ── (교재 74쪽 25번: 24번 흰 샌드위치(창고 2)를 창고 1 로. 판 긴 축을 세워(위 = 24번 +X 끝), 위 끝 블록 2개(1줄·5줄)의 끝돌기를 515 팔 끝 가운데 열 z=-120·-160 (515 아래 37프레임 구멍 h14·h2)에 아래에서. 초록 링 2, 새 부품 없음)
s25 = SKEL[24]; s25.kw.pop("noPart", None); s25.kw["madeNoPart"] = True
s25.kw["slot"] = 1
s25.note = "[교재 25] 24번에서 만든 흰 판 묶음을 세워 검정 515프레임 끝 아래에 끼운다"
_set25 = Group("24번 흰 판 묶음", list(s24.parts))
_R25 = obb.align_R({(1, 0, 0): (0, 1, 0), (0, 1, 0): (-1, 0, 0)})   # 24번의 +X(긴 축) → 위, 판 면 = ±X, 폭 5줄 = Z
_top25 = BK24[2:]   # x=+35 끝의 블록 [1줄, 5줄] — 바깥 끝돌기 p1 이 위로
_t25 = Part("2단블록", _R25 @ _top25[0].R, _R25 @ _top25[0].p, s25, {})
_h37 = next(c["id"] for c in f37.conn["holes"] if np.allclose(f37.world("hole", c)["pos"][[0, 2]], (0.0, -160.0), atol=0.5))
_sh25 = merge_shift(_t25, "p1", f37, _h37)
_mk25 = {id(q): [] for q in _set25.parts}
for _q in _top25: _mk25[id(_q)] = join_marks(Part(_q.n, _R25 @ _q.R, _R25 @ _q.p + _sh25, s25, {}), [f37])
for _b in BK24: _b.extra.update(moveGuide=True, noGuide=True)   # G1d: 24번에서 끼운 채(seated)인 블록도 함께 옮긴다
s25.move_made(_set25, _R25, pivot=(0.0, 0.0, 0.0), shift=tuple(float(v) for v in _sh25), dir=[0, -1, 0], hover=round(2 * mv.plate_hover(), 1), group="mm25side", marks=_mk25)
for _q in _set25.parts: _q.extra["settleOrder"] = 2
s25.cam = (2.25, 0.93, False, None, None, None); s25.camSrc = "fit"   # mkfit3d 25_P 8점 0.93px, 롤 0.2
mv.auto_hover(A)
floor_lift(A, 25)

# ── 26 ── (교재 74쪽 26번: 검정 515 팔 윗면에 29프레임 2장을 긴 축 나란히(515 폭 -20·-10 줄과 +10·+20 줄, 가운데 너트 줄은 비움, 515 -X 끝 1~9칸). 장마다 리벳 4개 = 양끝 2칸씩 비스듬히(1칸 바깥 줄+2칸 안쪽 줄, 8칸 안쪽 줄+9칸 바깥 줄). 초록 링 8, 결합 전 화살표 8. 리벳 자리는 책 링 8개를 515 윗면 기존 리벳·너트에 맞춘 평면 투영으로 읽음: 1칸1줄·2칸2줄·1칸5줄·2칸4줄·9칸1줄·8칸2줄·9칸5줄·8칸4줄)
s26 = SKEL[25]; s26.kw.pop("noPart", None)
s26.note = "[교재 26] 515프레임 팔 윗면에 리벳 8개를 꽂고 29프레임 2장을 얹는다"
_R29 = np.array([[0, 0, 1], [0, -1, 0], [1, 0, 0]], float)   # 515 와 같은 자세(칸 = 세계 +Z, 줄 = +X)
_f29 = []   # 27번 리벳 받침
for _h515s, _h29s in ((("h61", "h47", "h53", "h69"), ("h2", "h3", "h15", "h18")), (("h1", "h17", "h23", "h9"), ("h1", "h4", "h16", "h17"))):
    _rv26 = mv.rivets(s26, f515, list(_h515s), face="-y", hostPose=True)
    _f29.append(mv.plate_on_rivets(s26, "29프레임", _R29, _rv26, list(_h29s), face="+y", hover=round(2 * mv.plate_hover(), 1)))   # 책처럼 판을 리벳 위로 넓게
s26.cam = (-2.11, 0.56, False, None, None, None); s26.camSrc = "fit"   # mkfit3d 26_P 9점 평균 0.68px
mv.auto_hover(A)
floor_lift(A, 26)
import asmlib as _al26
_low26 = _al26._view_low(A, 26)[0]   # 25번에서 세운 흰 묶음은 새 부품이 아니라 floor_lift 가 못 본다
if _low26 is not None and _low26 < 0: A.meta["lift"] = {**A.meta["lift"], "26": float(np.ceil(-_low26 - 1e-9))}

# ── 27 ── (교재 75쪽 27번: 29프레임 2장의 515 -X 끝 8·9칸(세운 판 바로 앞)에 리벳 4개(장마다 2개, 26번 리벳과 반대 대각)를 꽂고 25프레임 1장을 두 장을 가로질러 얹는다. 결합 전 화살표 4. 칸은 26번 515 격자를 27 그림(26번과 평행이동 -49,-52)에 맞춰 링 4개를 투영해 읽음: x=+20 8칸, x=±10 9칸, x=-20 8칸)
s27 = SKEL[26]; s27.kw.pop("noPart", None)
s27.note = "[교재 27] 29프레임 2장에 리벳 4개를 꽂고 25프레임을 가로질러 얹는다"
_rv27 = mv.rivets(s27, _f29[0], ["h16", "h17"], face="-y", hostPose=True) + mv.rivets(s27, _f29[1], ["h18", "h15"], face="-y", hostPose=True)
mv.plate_on_rivets(s27, "25프레임", np.eye(3), _rv27, ["h9", "h8", "h4", "h1"], hover=round(2 * mv.plate_hover(), 1))
s27.cam = (-2.08, 0.54, False, None, None, None); s27.camSrc = "fit"   # mkfit3d 27_P 9점 평균 0.25px
mv.auto_hover(A)
floor_lift(A, 27)
_low27 = _al26._view_low(A, 27)[0]   # 26번과 같은 이유(25번에서 세운 흰 묶음)
if _low27 is not None and _low27 < 0: A.meta["lift"] = {**A.meta["lift"], "27": float(np.ceil(-_low27 - 1e-9))}

# ── 28 ── (교재 75쪽 28번: 새 작업대(창고 2). 115프레임(눕힘, 긴 쪽 Z)의 -Z 끝 1칸과 7칸에 2단블록 2개(긴 축 세로, 구멍 ±Z, 책에 이미 끼운 모양)를 세우고, 27프레임 2장(긴 쪽 Z, 마주 보게)을 블록 양옆 돌기 8개에. 결합 전 화살표 8)
s28 = SKEL[27]; s28.kw.pop("noPart", None)
s28.note = "[교재 28] 115프레임의 2단블록 2개 양옆에 27프레임 2장을 끼운다"
f115 = s28.place("115프레임", rot_y(-90), (0, 2.5, 0))   # 새 창고 첫 부품(A4): 로컬 x(긴 쪽) → +Z, 1칸 = -Z 끝
_bk28 = [s28.attach("2단블록", R_B, {"p2": (f115, _h)}, seated=True) for _h in ("h1", "h7")]
for _x, _pl, _pu in ((1, "p3", "p4"), (-1, "p6", "p5")):   # +X 면 돌기 p3(아래)·p4, -X 면 p6(아래)·p5
    s28.recv("27프레임", R_F27, {"h1": (_bk28[0], _pl), "h2": (_bk28[0], _pu), "h13": (_bk28[1], _pl), "h14": (_bk28[1], _pu)}, dir=[_x, 0, 0], joinOrder=2, hover=mv.plate_hover())   # 책처럼 판이 블록을 가리지 않게(자동 25 는 앞 판이 블록을 덮음)
s28.kw["slot"] = 2; s28.kw["hideMade"] = {str(_m): "창고 2 보관" for _m in range(1, 28)}   # auto_hover 가 앞 부품을 장애물로 보지 않게(아래 03·04 묶음이 같은 값으로 다시 적는다)
s28.cam = (-2.31, 0.98, False, None, None, None); s28.camSrc = "fit"   # mkfit3d 28_U 11점 평균 1.99px
mv.auto_hover(A)

# ── 29 ── (교재 75쪽 29번: 28번 묶음(창고 2) 위에 빨간 17프레임(눕힘, 긴 쪽 Z = 115 방향) 1·7칸을 2단블록 2개의 윗돌기(p1)에. 결합 전 화살표 2)
s29 = SKEL[28]; s29.kw.pop("noPart", None)
s29.note = "[교재 29] 2단블록 2개의 윗돌기에 17프레임을 얹는다"
s29.recv("17프레임", rot_y(-90), {"h1": (_bk28[0], "p1"), "h7": (_bk28[1], "p1")}, hover=mv.plate_hover())   # 책처럼 블록에서 크게 띄움(자동 25 는 책보다 낮음)
s29.kw["slot"] = 2; s29.kw["hideMade"] = {str(_m): "창고 2 보관" for _m in range(1, 28)}
s29.cam = (-1.98, 0.99, False, [(0, 0, 60), (0, 75, -75)], None, None); s29.camSrc = "fit"   # mkfit3d 29_U 9점 평균 2.04px   # focus: 띄운 17프레임까지 화면 안
mv.auto_hover(A)

# ── 30 ── (교재 75쪽 30번 "27번에 29번 끼워넣기": 29번 묶음(창고 2)을 돌리지 않고 창고 1 로 평행이동. 115프레임이 515 팔 위 29프레임 2장 사이 가운데 줄(25프레임 아래)에 들어가는 슬라이더 — 115 아랫면 = 515 윗면, 블록 쪽 +Z 끝 = 515 -Z 끝. 결합 전 = -Z 로 빼 놓음, 책에 화살표 없음)
s30 = SKEL[29]; s30.kw.pop("noPart", None); s30.kw["madeNoPart"] = True
s30.note = "[교재 30] 29번 묶음의 115프레임을 27번 팔의 29프레임 2장 사이에 끼워 넣는다"
_set29 = Group("29번 묶음", s28.parts + s29.parts)
_half = lambda q: np.abs(q.R) @ (np.array(q.conn["size"], float) / 2)
_blockZ = max(q.p[2] + _half(q)[2] for q in _set29.parts if q is not f115)   # 묶음의 블록 쪽 +Z 끝
_sh30 = (f515.p[0] - f115.p[0], f515.p[1] + _half(f515)[1] - (f115.p[1] - _half(f115)[1]), f515.p[2] - _half(f515)[2] - _blockZ)
for _b in _bk28: _b.extra.update(moveGuide=True, noGuide=True)   # G1d: 28번에서 끼운 채(seated)인 블록도 함께 옮긴다
s30.move_made(_set29, np.eye(3), pivot=(0.0, 0.0, 0.0), shift=tuple(float(v) for v in _sh30), dir=[0, 0, -1], hover=round(float(f115.p[2] + _half(f115)[2] - _blockZ), 1), group="mm30slide", noGuide=True)   # 빼 놓는 거리 = 블록 앞으로 나온 115 길이(책: 막대 끝이 팔 끝)
for _q in _set29.parts: _q.extra["settleOrder"] = 2
s30.cam = (-2.74, 0.99, False, None, None, None); s30.camSrc = "fit"   # mkfit3d 30_P 12점 평균 1.70px
mv.auto_hover(A)
floor_lift(A, 30)
_low30 = _al26._view_low(A, 30)[0]   # 26번과 같은 이유(25번에서 세운 흰 묶음)
if _low30 is not None and _low30 < 0: A.meta["lift"] = {**A.meta["lift"], "30": float(np.ceil(-_low30 - 1e-9))}

# ── 31 ── (교재 75쪽 31번: 새 작업대(창고 2). 눕힌 19프레임의 +X 끝 구멍(h9)에 리벳을 위에서 꽂고, 서보혼(돌기 위, 둥근 허브가 반대쪽)의 허브 반대쪽 끝 구멍(h1)을 얹는다. 서보혼 긴 축은 19프레임과 42도(리벳 축으로 도는 링크, 링 점 13개를 함께 풀어 평균 1.9px). 결합 전 화살표 2)
s31 = SKEL[30]; s31.kw.pop("noPart", None)
s31.note = "[교재 31] 19프레임 끝 구멍에 리벳을 꽂고 서보혼의 끝 구멍(둥근 쪽 반대)을 얹는다. 서보혼은 비스듬히 둔다"
s31.kw["slot"] = 2; s31.kw["hideMade"] = {str(_m): "창고 2 보관" for _m in range(1, 31)}
f19 = s31.place("19프레임", np.eye(3), (0, 2.5, 0))   # 새 창고 첫 부품(A4)
_rv31 = mv.rivets(s31, f19, ["h9"], face="+y")
HN31 = mv.plate_on_rivets(s31, "서보혼", rot_y(-42) @ rot_x(180), _rv31, ["h1"])   # rot_x(180) = 돌기(p3·p4) 위
s31.cam = (-0.50, 0.73, False, None, None, None); s31.camSrc = "fit"   # mkfit3d 31_U 13점
mv.auto_hover(A)

# ── 32 ── (교재 75쪽 32번 "※ 45도 각도로 서보혼 체결": 31번 링크(창고 2)를 창고 1로. 서보혼 육각 구멍(둥근 쪽)을 18번 서보 출력축에, 긴 축은 서보 몸통 긴 축(Z)과 45도(허브→끝 구멍 = +X·-Z). 19프레임 반대 끝은 29번 17프레임 가운데 칸(h4, 새 리벳)으로. 5볼트를 위에서. 결합 전: 리벳 → 링크 → 5볼트)
# 슬라이더(29번 묶음)의 z 는 링크가 정한다: 45도 서보혼 끝 ↔ 17프레임 h4 리벳 = 19프레임 80mm 가 되는 자리(30번의 '블록 = 팔 끝' 자리에서 +Z, 블록은 29프레임 윗면을 타고 들어감 — 감독 판정 2026-12-28)
s32 = SKEL[31]; s32.kw.pop("noPart", None)
s32.note = "[교재 32] 17프레임 가운데 구멍에 리벳을 꽂고, 31번 링크를 가져와 서보혼을 서보모터에 45도로 끼운 뒤 5볼트로 조인다. ※ 45도 각도로 서보혼 체결"
s32.kw["slot"] = 1; s32.kw["hideMade"] = {"17:1": "창고 2 보관"}
_f17 = next(q for q in s29.parts if q.n == "17프레임")
_Rh32 = rot_y(-135) @ rot_x(180)   # 45도: 육각 구멍 → h1 = (+X, -Z), 돌기 위
_th = Part("서보혼", _Rh32, HN31.p, s32, {})
_sh_h = recv_shift(_th, "hex", SV17, "p1"); _th.p = _th.p + _sh_h
_h1w = np.array(_th.hole("h1")["pos"], float)   # 옮긴 서보혼 끝 구멍
_h4w = np.array(_f17.hole("h4")["pos"], float)
_link = float(np.linalg.norm(np.array(f19.hole("h9")["pos"], float) - np.array(f19.hole("h1")["pos"], float)))
_dz32 = float(_h1w[2] - np.sqrt(_link ** 2 - (_h1w[0] - _h4w[0]) ** 2) - _h4w[2])
s32.move_made(Group("29번 묶음", s28.parts + s29.parts), np.eye(3), pivot=(0.0, 0.0, 0.0), shift=(0.0, 0.0, _dz32), dir=[0, 0, -1], hover=0.01, noGuide=True)
_rv32 = mv.rivets(s32, _f17, ["h4"], face="+y")
_h4w = np.array(_f17.hole("h4")["pos"], float)
_v = _h1w - _h4w; _psi = np.degrees(np.arctan2(-_v[2], _v[0]))   # 19프레임 h1→h9 가 h4 → 서보혼 끝 방향
_Rf = rot_y(_psi)
_e9 = np.array(f19.hole("h9")["pos"], float)
_shf = np.array([_h1w[0], _h4w[1] + float(f19.hole("h9")["len"]), _h1w[2]]) - _e9   # 19프레임이 17프레임 위에 얹힘
s32.move_made(Group("31번 서보혼", [HN31]), _Rh32 @ HN31.R.T, pivot=HN31.p.copy(), shift=tuple(float(v) for v in _th.p - HN31.p), dir=[0, 1, 0], hover=round(2 * mv.plate_hover(), 1), group="mm32link")
s32.move_made(Group("31번 19프레임", [f19] + _rv31), _Rf @ f19.R.T, pivot=_e9, shift=tuple(float(v) for v in _shf), dir=[0, 1, 0], hover=round(2 * mv.plate_hover(), 1), group="mm32link")
for _q in [HN31, f19] + _rv31: _q.extra["settleOrder"] = 2
_mm32 = s32.kw["moveMade"]; _key = lambda q: "%d:%d" % (q.step.index, q.step.parts.index(q))
_mm32[_key(HN31)].update(recv=True, marks=[rnd(HN31.hole("hex")["pos"])])   # 초록 링 = 서보 축이 들어오는 육각 구멍
_mm32[_key(f19)].update(recv=True, marks=[rnd(f19.hole("h1")["pos"])])      # 초록 링 = 17프레임 리벳이 들어갈 끝 구멍
_bt32 = s32.attach("5볼트", np.eye(3), {"p1": (SV17, "s1")}, dir=[0, 1, 0], joinOrder=3, hostPose=True)   # 출력축 윗끝 나사 구멍
_top32 = max(c["pos"][1] + c["len"] / 2 for c in (HN31.hole("h1"),))   # 서보혼 윗면
_bt32.p = _bt32.p + np.array([0.0, _top32 - (float(_bt32.p[1]) + float(_bt32.conn["size"][1]) / 2), 0.0])   # 머리 윗면 = 서보혼 윗면(steercar 19번 방식)
_bt32.extra["pegDepth"] = _bt32.conn["pegs"][0]["len"]
s32.cam = (-2.03, 0.88, False, None, None, None); s32.camSrc = "fit"   # mkfit3d 32_P 7점 평균 2.35px
mv.auto_hover(A)
_bt32.extra["hover"] = round(float(_mm32[_key(HN31)]["hover"] + mv.plate_hover()), 1)   # 뜬 서보혼보다 위에 떠 있다가 마지막에 내려온다
floor_lift(A, 32)
_low32 = _al26._view_low(A, 32)[0]
if _low32 is not None and _low32 < 0: A.meta["lift"] = {**A.meta["lift"], "32": float(np.ceil(-_low32 - 1e-9))}

# ── 33 ── (교재 76쪽 33번: 24번 흰 판 다리의 아래 끝 구멍(책 초록 링 = -X 면 5×9 격자의 -Z 쪽에서 2칸·맨 아래 줄, holefit 점 2.9 = h2)에 축을 통과시키고 -X 쪽 바깥에서 데코바퀴(살 보이는 면 바깥) → 부시(넓은 쪽 바깥). 축은 두 판 가운데(34번 반대쪽 바퀴·부시 자리). 결합 전 화살표 3, 책처럼 한 줄)
s33 = SKEL[32]; s33.kw.pop("noPart", None)
s33.note = "[교재 33] 다리 아래 끝 구멍에 축을 통과시키고 데코바퀴와 부시를 끼운다"
s33.kw["slot"] = 1; s33.kw["hideMade"] = {"17:1": "창고 2 보관"}
_h33 = "h2"   # 맨 아래 줄, -Z 쪽에서 2칸(f59a·f59b 같은 구멍)
_ax33 = s33.attach("축", rot_z(-90), {"p1": (f59b, _h33)}, dir=[-1, 0, 0], joinOrder=1, hostPose=True)
mv.slide_end(_ax33, "+x", float((f59a.p[0] + f59b.p[0]) / 2) + _hz, end="+")   # 축 가운데 = 두 판 가운데
_ax33.extra["pegDepth"] = round(float(_ax33.p[0] + _hz - _ax33.extra["marks"][0][0]), 2)   # 화살표 끝 = 구멍 입구, 축은 거기서 끝까지 들어가는 길이
_wh33 = mv.on_shaft(s33, "데코바퀴", _ax33, "-x", R=rot_z(90), against=f59b, joinOrder=2, hostPose=True)   # 살 보이는 면(모델 +y) = -X 바깥. -y 는 보스 있는 뒷면(사용자 2026-12-29 뒤집힘 지적)
_bu33 = mv.on_shaft(s33, "부시", _ax33, "-x", against=_wh33, joinOrder=3, hostPose=True)
s33.cam = (-2.06, 1.15, False, None, None, None); s33.camSrc = "fit"   # mkfit3d 33_P 10점 평균 2.71px
mv.auto_hover(A)
floor_lift(A, 33)
_low33 = _al26._view_low(A, 33)[0]   # 26번과 같은 이유(25번에서 세운 흰 묶음)
if _low33 is not None and _low33 < 0: A.meta["lift"] = {**A.meta["lift"], "33": float(np.ceil(-_low33 - 1e-9))}
for _k in (52, 53, 54):   # 임시: 뒤 번호(52·53·완성)는 아직 뼈대 — 바퀴가 바닥 아래로 안 가게 33번 올림만큼, 그 번호 작업 때 다시
    A.meta["lift"] = {**A.meta["lift"], str(_k): max(float(A.meta["lift"].get(str(_k), 0)), float(A.meta["lift"].get("33", 0)))}

# ── 34 ── (교재 76쪽 34번: 33번 축의 +X 끝(다리 반대쪽)에 데코바퀴(살 보이는 면 바깥) → 부시(넓은 쪽 바깥). 33번 -X 쪽의 거울 대칭, 결합 전 화살표 2 한 줄)
s34 = SKEL[33]; s34.kw.pop("noPart", None)
s34.note = "[교재 34] 축의 반대쪽 끝에 데코바퀴와 부시를 끼운다"
s34.kw["slot"] = 1; s34.kw["hideMade"] = {"17:1": "창고 2 보관"}
_wh34 = mv.on_shaft(s34, "데코바퀴", _ax33, "+x", R=rot_z(-90), against=f59a, joinOrder=1, hostPose=True)   # 살 보이는 면(모델 +y) = +X 바깥
_bu34 = mv.on_shaft(s34, "부시", _ax33, "+x", against=_wh34, joinOrder=2, hostPose=True)
s34.cam = (2.23, 1.22, False, None, None, None); s34.camSrc = "fit"   # mkfit3d 34_P 14점 평균 1.86px
mv.auto_hover(A)
floor_lift(A, 34)
_low34 = _al26._view_low(A, 34)[0]
if _low34 is not None and _low34 < 0: A.meta["lift"] = {**A.meta["lift"], "34": float(np.ceil(-_low34 - 1e-9))}
A.meta["lift"] = {**A.meta["lift"], "34": max(float(A.meta["lift"].get("34", 0)), float(A.meta["lift"].get("33", 0)))}   # 33번과 같은 흰 다리 묶음

# ── 35 ── (교재 76쪽 35번: 터치센서를 +X 흰 판(f59a) 바깥면에. 책 초록 링 2 = 위에서 4줄째, +Z 끝에서 1·3칸(h30·h28), 가운데 돌기 p2 는 h29(링 없음). rot_z(-90) = 돌기 −X(판 쪽)·점 3개/단자 +Z(책 왼쪽)·둥근 검은 버튼 −Z)
s35 = SKEL[34]; s35.kw.pop("noPart", None)
s35.note = "[교재 35] 터치센서를 흰 판 다리의 바깥면에 끼운다"
s35.kw["slot"] = 1; s35.kw["hideMade"] = {"17:1": "창고 2 보관"}
ts35 = s35.attach("터치센서", rot_z(-90), {"p1": (f59a, "h28"), "p3": (f59a, "h30")}, dir=[1, 0, 0], hostPose=True)
ts35.extra["skipMates"] = ["터치센서.p2"]   # 책은 양 끝 링 2개만 그린다
s35.cam = (2.10, 1.12, False, None, None, None); s35.camSrc = "fit"   # mkfit3d 35_P 13점 평균 0.56px
mv.auto_hover(A)
floor_lift(A, 35)
_low35 = _al26._view_low(A, 35)[0]
if _low35 is not None and _low35 < 0: A.meta["lift"] = {**A.meta["lift"], "35": float(np.ceil(-_low35 - 1e-9))}
A.meta["lift"] = {**A.meta["lift"], "35": max(float(A.meta["lift"].get("35", 0)), float(A.meta["lift"].get("34", 0)))}   # 34번과 같은 흰 다리 묶음

# ── 36 ── (교재 76쪽 36번: 새 작업대(창고 2). 3단블록(긴 축 Z, 위·아래 돌기, 구멍 ±X)의 +X 면 양 끝 구멍(h1·h3, 가운데 빔)에 2단블록 2개(긴 축 X, 3단블록과 직각)의 끝 돌기. 결합 전 화살표 2. 36~39번 다리 2벌 중 한 벌만 — 둘째 벌은 39번에서 copy_to_slot)
s36 = SKEL[35]; s36.kw.pop("noPart", None)
s36.note = "[교재 36] 3단블록 옆 구멍 양 끝에 2단블록 2개의 끝 돌기를 끼운다"
s36.kw["slot"] = 2; s36.kw["hideMade"] = {str(_m): "창고 2 보관" for _m in range(1, 36)}
bk36 = s36.place("3단블록", orient("3단블록", {"돌기면 +z": "위", "돌기면 +x": "+Z"}), (-12.5, 10, 0))   # 새 창고 첫 부품(A4), 조립 전체가 원점 둘레
R_B36 = orient("2단블록", {"돌기면 +z": "위", "돌기면 +x": "+X"})
_bk36 = [s36.attach("2단블록", R_B36, {"p2": (bk36, _h)}, dir=[1, 0, 0]) for _h in ("h1", "h3")]
s36.cam = (0.93, 1.04, False, None, None, None); s36.camSrc = "fit"   # mkfit3d 36_U 11점 평균 2.26px
mv.auto_hover(A)

# ── 37 ── (교재 76쪽 37번: 39프레임(눕힘, 긴 쪽 X 9칸, 폭 3줄 Z)에 새 3단블록(긴 축 Z)을 3칸에, 36번 묶음(3단블록 7칸 + 2단블록 2개 8·9칸 앞·뒤 줄)을 함께 위에서. 가운데 줄은 링 없음. 결합 전 화살표 8. 둘째 벌은 39번에서 copy_to_slot)
s37 = SKEL[36]; s37.kw.pop("noPart", None)
s37.note = "[교재 37] 39프레임에 3단블록과 36번에서 만든 묶음을 끼운다"
s37.kw["slot"] = 2; s37.kw["hideMade"] = {str(_m): "창고 2 보관" for _m in range(1, 36)}
f39a = s37.recv("39프레임", np.eye(3), {"h19": (bk36, "p8"), "h21": (bk36, "p7")})   # 새 바탕판: 36번 묶음 아래 돌기에서 자리만 계산(7칸)
f39a.extra["noGuide"] = True
for _k in ("recv", "dir", "marks"): f39a.extra.pop(_k, None)
bk37 = s37.attach("3단블록", bk36.R.copy(), {"p8": (f39a, "h7"), "p7": (f39a, "h9")}, dir=[0, 1, 0], joinOrder=2, hover=round(mv.plate_hover(), 1))
f39a.extra["skipMates"] = ["39프레임.h8", "39프레임.h20"]   # 책은 두 3단블록의 가운데 줄(3칸·7칸)에 링·선을 그리지 않는다
s37.move_made(Group("36번 묶음", [bk36] + _bk36), np.eye(3), pivot=(0.0, 0.0, 0.0), dir=[0, 1, 0], hover=round(mv.plate_hover(), 1), group="mm37leg", marks="auto")
_mk37 = s37.kw["moveMade"]["%d:%d" % (bk36.step.index, bk36.step.parts.index(bk36))]
_mk37["marks"] = [m for m in _mk37["marks"] if abs(m[2] - float(bk36.p[2])) > 1]   # 가운데 돌기(p6)는 책에 링 없음
for _q in [bk36] + _bk36: _q.extra["settleOrder"] = 2
s37.cam = (0.45, 0.70, False, None, None, None); s37.camSrc = "fit"   # axes_fit 37_U 27점 평균 1.05px
mv.auto_hover(A)

# ── 38 ── (교재 76쪽 38번: 37번에서 세운 블록들의 위 돌기 위에 39프레임(아래판과 같은 방향)을 덮는다. 링 3·7·8·9칸 × 앞·뒤 줄 8, 가운데 줄 없음, 결합 전 화살표 8. 둘째 벌은 39번에서 copy_to_slot)
s38 = SKEL[37]; s38.kw.pop("noPart", None)
s38.note = "[교재 38] 블록 위 돌기에 39프레임을 덮는다"
s38.kw["slot"] = 2; s38.kw["hideMade"] = {str(_m): "창고 2 보관" for _m in range(1, 36)}
_bm38, _bp38 = sorted(_bk36, key=lambda q: float(q.p[2]))   # 2단블록 뒤(-Z) 줄, 앞(+Z) 줄
f39b = s38.recv("39프레임", np.eye(3), {"h7": (bk37, "p5"), "h9": (bk37, "p3"), "h19": (bk36, "p5"), "h21": (bk36, "p3"),
                "h22": (_bm38, "p3"), "h24": (_bp38, "p3"), "h25": (_bm38, "p4"), "h27": (_bp38, "p4")}, dir=[0, 1, 0], joinOrder=3)
f39b.extra["skipMates"] = ["39프레임.h8", "39프레임.h20"]   # 책은 3단블록 가운데 줄에 링·선을 그리지 않는다
s38.cam = (0.43, 0.89, False, None, None, None); s38.camSrc = "fit"   # axes_fit 38_U 27점 평균 1.48px
mv.auto_hover(A)

# ── 39 ── (교재 77쪽 39번: 37·38번 다리 상자를 세워(위 = 3단블록 긴 축, 앞 = 아래 39프레임 f39a 면) 1칸 가운데 줄 h2 두 구멍에 축을 앞에서 통과시키고 두 판 바깥면에 부시 1개씩. 결합 전 화살표 3. 축 앞 끝은 앞 부시 바깥면과 나란히(40번 그림의 십자 끝), 뒤로 길게. 36~39번 둘째 벌은 판 가운데 면(z=0) 거울 복사 — 40번 그림에서 두 다리의 축이 바깥쪽으로 서로 반대)
s39 = SKEL[38]; s39.kw.pop("noPart", None)
s39.note = "[교재 39] 다리 끝 구멍에 축을 통과시키고 두 판 바깥에 부시를 끼운다. 36~39번을 2개 만든다"
s39.kw["slot"] = 2; s39.kw["hideMade"] = {str(_m): "창고 2 보관" for _m in range(1, 36)}
_leg39 = Group("39번 다리 상자", [q for _s in (s36, s37, s38) for q in _s.parts])
_R39 = rot_x(-90)   # 옛 +Z → 위, 아래 39프레임 면(-Y) → +Z(앞)
_low39 = min(float((_R39 @ q.p)[1] - np.abs((_R39 @ q.R)[1]) @ (np.array(q.conn["size"], float) / 2)) for q in _leg39.parts)
s39.move_made(_leg39, _R39, pivot=(0.0, 0.0, 0.0), shift=(0.0, -_low39, -float((_R39 @ (f39a.p + f39b.p))[2]) / 2), hover=0.01, noGuide=True)   # 앞뒤 가운데 = z 0
_ax39 = s39.attach("축", rot_x(-90), {"p1": (f39a, "h2")}, dir=[0, 0, 1], joinOrder=1)
_face39 = float(f39a.p[2]) + float(partlib.get("39프레임")["size"][1]) / 2   # 앞판 바깥면
mv.slide_end(_ax39, "+z", _face39 + float(partlib.get("부시")["size"][1]), end="+")   # 축 앞 끝 = 앞 부시 바깥면
_ax39.extra["pegDepth"] = round(float(_ax39.extra["marks"][0][2] - (_ax39.p[2] - _hz)), 2)   # 화살표 끝 = 구멍 입구
_bb39 = mv.on_shaft(s39, "부시", _ax39, "-z", against=f39b, joinOrder=2)
_bf39 = mv.on_shaft(s39, "부시", _ax39, "+z", against=f39a, joinOrder=3)
_cp39 = s39.copy_to_slot(Group("36~39번 다리 한 벌", _leg39.parts + [_ax39, _bb39, _bf39]), 4, "36~39번 둘째 벌", until=40, shift=(0.0, 0.0, 100.0), current=True, mirror=(2, 0.0))
s39.cam = (-0.79, 1.10, False, None, None, None); s39.camSrc = "fit"   # mkfit3d 39_F 10점 평균 1.79px
mv.auto_hover(A)
floor_lift(A, 39)

# ── 40 ── (교재 77쪽 40번: 713프레임(눕힘, 긴 쪽 Z 13칸·폭 X 7줄) 위에 다리 두 벌을 세워 올린다. 다리마다 3단블록 아래 돌기 2개 = 판 1·5줄, 1칸(-Z)·13칸(+Z) — 링 4. 결합 전 화살표 4)
s40 = SKEL[39]; s40.kw.pop("noPart", None)
s40.note = "[교재 40] 713프레임 위에 다리 두 벌의 3단블록 아래 돌기를 끼운다"
s40.kw["slot"] = 2; s40.kw["hideMade"] = {str(_m): "창고 2 보관" for _m in range(1, 36)}
_legA = _leg39.parts + [_ax39, _bb39, _bf39]; _legB = _cp39.parts
for _q in _legB:   # 복사본은 noGuide 라 화살표가 없다 — 링이 있는 3단블록만 푼다
    if _q.n == "3단블록": _q.extra.pop("noGuide", None)
_col40 = max(abs(c["pos"][0]) for c in partlib.get("713프레임")["holes"])   # 1칸·13칸
_dzA, _dzB = [float(np.mean([q.p[2] for q in g if q.n == "3단블록"])) for g in (_legA, _legB)]
_mvA = Group("40번 왼쪽 다리(-Z)", _legA); _mvB = Group("40번 오른쪽 다리(+Z)", _legB)
s40.move_made(_mvA, np.eye(3), pivot=(0.0, 0.0, 0.0), shift=(0.0, 0.0, -_col40 - _dzA), dir=[0, 1, 0], hover=round(mv.plate_hover(), 1), group="mm40legA")
s40.move_made(_mvB, np.eye(3), pivot=(0.0, 0.0, 0.0), shift=(0.0, 0.0, _col40 - _dzB), dir=[0, 1, 0], hover=round(mv.plate_hover(), 1), group="mm40legB")
def _foot40(parts, x):   # 다리 블록의 아래 돌기 (부품, 돌기 id), x = 블록 위치
    b = [q for q in parts if q.n == "3단블록" and abs(float(q.p[0]) - x) < 1][0]
    return (b, [c["id"] for c in b.conn["pegs"] if b.world("peg", c)["dir"][1] < -0.9][0])
_xs40 = sorted(float(q.p[0]) for q in _legA if q.n == "3단블록")
_R40 = rot_y(90)
_hole40 = lambda lx, lz: [c["id"] for c in partlib.get("713프레임")["holes"] if abs(c["pos"][0] - lx) < 0.1 and abs(c["pos"][2] - lz) < 0.1][0]
pl40 = s40.recv("713프레임", _R40, {_hole40(60, -30): _foot40(_legA, _xs40[0]), _hole40(60, 10): _foot40(_legA, _xs40[1]),
                                    _hole40(-60, -30): _foot40(_legB, _xs40[0]), _hole40(-60, 10): _foot40(_legB, _xs40[1])}, hostPose=True)
pl40.extra["noGuide"] = True
for _k in ("recv", "dir", "marks"): pl40.extra.pop(_k, None)
for _q in _legA + _legB:
    _m40 = join_marks(_q, [pl40])
    if _m40: s40.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["marks"] = _m40
    s40.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["order"] = 1   # 37번 settleOrder=2 가 남은 36번 블록이 같은 다리와 함께 내려오게
s40.cam = (-0.90, 0.74, False, None, None, None); s40.camSrc = "fit"   # axes_fit 40_P 91점 평균 0.54px
mv.auto_hover(A)
floor_lift(A, 40)

# ── 41 ── (교재 77쪽 41번 "35+40": 40번 묶음을 다리가 아래로 늘어지게 세워 2단블록 끝 돌기 4개(다리당 2)를 DC모터 아랫면 양 끝(x=±60, z=±10)에 아래에서. 713판은 -Z 쪽, 축은 ±X 바깥. 새 부품 없음, 링·화살표 4)
s41 = SKEL[40]; s41.kw.pop("noPart", None)
s41.note = "[교재 41] 40번 다리 묶음을 본체 아랫면에 끼운다"
_unit = _legA + _legB + [pl40]
_motors = [q for q in A.parts if q.n == "DC모터"]
for _q in _legB:   # 복사본은 noGuide 라 화살표가 없다 — 링이 있는 2단블록만 푼다
    if _q.n == "2단블록": _q.extra.pop("noGuide", None)
_R41 = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float)   # 다리 긴 쪽(+X, 2단블록 끝 돌기) → 위, 713판 → -Z
_b41 = [q for q in _legA if q.n == "2단블록"][0]   # 기준: 왼쪽 다리 2단블록의 끝 돌기 → 왼쪽 모터 아랫면 구멍
_pg41 = [_b41.world("peg", c) for c in _b41.conn["pegs"] if _b41.world("peg", c)["dir"][0] > 0.9][0]
_h41 = [_motors[0].world("hole", c) for c in _motors[0].conn["holes"] if c["id"] == "b3"][0]
_at41 = _h41["pos"] + np.array([0.0, _pg41["len"] / 2, 0.0])
_mk41 = {id(q): [] for q in _unit}
s41.move_made(Group("40번 다리 묶음", _unit), _R41, pivot=(0.0, 0.0, 0.0), shift=tuple(float(v) for v in _at41 - _R41 @ _pg41["pos"]), dir=[0, -1, 0], hover=round(mv.plate_hover(), 1), group="mm41legs", marks=_mk41)
for _q in _unit:
    _e = s41.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]
    _e["order"] = 1
    if _q.n == "2단블록":   # DC모터 구멍은 len 이 없어 join_marks 를 못 쓴다(구멍 점 = 아랫면) — 위로 간 끝 돌기의 밑동 = 구멍 입구
        _g = [w for w in (_q.world("peg", c) for c in _q.conn["pegs"]) if w["dir"][1] > 0.9][0]
        _e["marks"] = [[round(float(v), 2) for v in _g["pos"] - _g["dir"] * _g["len"] / 2]]
s41.cam = (0.89, 2.11, False, None, None, None); s41.camSrc = "fit"   # mkfit3d 41_P 8점 평균 1.40px
mv.auto_hover(A)
floor_lift(A, 41)
# 화면 화살표(guideMode mates)는 DC모터 구멍(len 없음)을 결합으로 못 봐 안 그린다 → extraGuides 로 결합 전 화살표 4 (화면이 띄움·lift 를 더하지 않으므로 여기서 더한다)
_lf41 = np.array([0.0, float((A.meta.get("lift") or {}).get("41", 0)), 0.0])
_eg41 = []
for _e in [s41.kw["moveMade"]["%d:%d" % (q.step.index, q.step.parts.index(q))] for q in _unit if q.n == "2단블록"]:
    for _m in _e["marks"]:
        _to = np.array(_m, float) + _lf41; _dn = np.array(_e["dir"], float)
        _eg41.append({"from": rnd(_to + _dn * (_e["hover"] - _pg41["len"])), "to": rnd(_to), "dir": [float(v) for v in _dn]})
s41.kw["extraGuides"] = _eg41

# ── 42 ── (교재 77쪽 42번: 41번 다리의 바깥으로 긴 축(+X 다리 = 39번 거울 복사본)에 중간바퀴(살 보이는 면 바깥) → 부시(좁은 쪽이 바퀴). 결합 전 화살표 2 한 줄)
s42 = SKEL[41]; s42.kw.pop("noPart", None)
s42.note = "[교재 42] 다리 바깥으로 나온 축에 중간바퀴와 부시를 끼운다"
_axR = [q for q in _cp39.parts if q.n == "축"][0]
_buR = max((q for q in _cp39.parts if q.n == "부시"), key=lambda q: float(q.p[0]))   # 축이 있는 +X 다리의 바깥 부시
_wh42 = mv.on_shaft(s42, "중간바퀴", _axR, "+x", R=rot_z(-90), against=_buR, joinOrder=1, hostPose=True)   # 모델 +y(살 보이는 면) = +X 바깥
_bu42 = mv.on_shaft(s42, "부시", _axR, "+x", against=(_wh42, "h1", "recess"), joinOrder=2, hostPose=True)   # 바퀴 허브 오목 바닥에 닿는다(asmlib RECESS_FLOOR_Y)
s42.cam = (0.91, 0.90, False, None, None, None); s42.camSrc = "fit"   # mkfit3d 42_P 6점 평균 1.32px
mv.auto_hover(A)
floor_lift(A, 42)
for _k in (52, 53, 54):   # 임시(33번과 같은 방식): 뒤 번호가 아직 뼈대 — 42번 올림만큼, 그 번호 작업 때 다시
    A.meta["lift"] = {**A.meta["lift"], str(_k): max(float(A.meta["lift"].get(str(_k), 0)), float(A.meta["lift"].get("42", 0)))}

# ── 43 ── (교재 77쪽 43번: 42번의 반대쪽(-X, 39번 원본 다리) 바깥으로 긴 축에 중간바퀴(살 보이는 면 바깥) → 부시(좁은 쪽이 바퀴). 결합 전 화살표 2 한 줄)
s43 = SKEL[42]; s43.kw.pop("noPart", None)
s43.note = "[교재 43] 반대쪽 다리 바깥으로 나온 축에 중간바퀴와 부시를 끼운다"
_buL = min((_bb39, _bf39), key=lambda q: float(q.p[0]))   # -X 다리의 바깥 부시
_wh43 = mv.on_shaft(s43, "중간바퀴", _ax39, "-x", R=rot_z(90), against=_buL, joinOrder=1, hostPose=True)   # 모델 +y(살 보이는 면) = -X 바깥
_bu43 = mv.on_shaft(s43, "부시", _ax39, "-x", against=(_wh43, "h1", "recess"), joinOrder=2, hostPose=True)
s43.cam = (-0.92, 1.32, False, None, None, None); s43.camSrc = "fit"   # mkfit3d 43_P 6점 평균 2.04px
mv.auto_hover(A)
floor_lift(A, 43)
for _k in (52, 53, 54):   # 임시: 뒤 번호가 아직 뼈대 — 43번 올림만큼, 그 번호 작업 때 다시
    A.meta["lift"] = {**A.meta["lift"], str(_k): max(float(A.meta["lift"].get(str(_k), 0)), float(A.meta["lift"].get("43", 0)))}

# ── 44 ── (교재 77쪽 44번: 새 713프레임(세움, 긴 쪽 X 13칸·높이 Y 7줄)을 다리 +Z 쪽 3단블록 옆 돌기 4곳(1·13칸 × 3·7줄)에 끼움. 40번 판의 반대 면이라 상자가 된다. 결합 전 화살표 4)
s44 = SKEL[43]; s44.kw.pop("noPart", None)
s44.note = "[교재 44] 다리 앞쪽에 713프레임을 대어 상자를 만든다"
import stepchecks
_A44 = sorted([q for q in _legA if q.n == "3단블록"], key=lambda q: -stepchecks.pose_at(A, q, 43)[0][1])   # 위 → 아래
_B44 = sorted([q for q in _legB if q.n == "3단블록"], key=lambda q: -stepchecks.pose_at(A, q, 43)[0][1])
def _pz44(q):
    R = stepchecks.pose_at(A, q, 43)[1]
    return q, [c["id"] for c in q.conn["pegs"] if (R @ np.array(c["dir"], float))[2] > 0.9][0]
_R44 = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)   # 긴 쪽 X, 두께 Z, 7줄 Y
pl44 = s44.recv("713프레임", _R44, {_hole40(60, 10): _pz44(_A44[0]), _hole40(60, -30): _pz44(_A44[1]),
                                    _hole40(-60, 10): _pz44(_B44[0]), _hole40(-60, -30): _pz44(_B44[1])}, hostPose=True)
s44.cam = (0.68, 1.20, False, None, None, None); s44.camSrc = "fit"   # axes_fit 44_U 91점 평균 0.27px
mv.auto_hover(A)
floor_lift(A, 44)
A.meta["lift"] = {**A.meta["lift"], "44": max(float(A.meta["lift"].get("44", 0)), float(A.meta["lift"].get("43", 0)))}   # 앞 번호 바퀴가 계속 보인다 — 43번 올림을 이어받는다
for _k in (52, 53, 54):   # 임시: 뒤 번호가 아직 뼈대 — 44번 올림만큼, 그 번호 작업 때 다시
    A.meta["lift"] = {**A.meta["lift"], str(_k): max(float(A.meta["lift"].get(str(_k), 0)), float(A.meta["lift"].get("44", 0)))}

# ── 45 ── (교재 78쪽 45번: 17번의 메인보드(창고 2)를 창고 1로 옮겨 44번 713프레임 +Z 면에 아래 돌기 2개를 끼움. 링 = 7칸 1줄·3줄(mkfit3d 45_P 평균 1.62px, 다른 칸·줄 후보는 6px 이상). 윗면(단자·노란 버튼) → +Z, 버튼 줄 → 아래, 결합 전 화살표 2. 리튬인산철 SET 는 3D 모델이 없어 메인보드 안(그리지 않음))
s45 = SKEL[44]; s45.kw.pop("noPart", None)
s45.kw["slot"] = 1
s45.note = "[교재 45] 메인보드를 다리 앞 713프레임에 끼워요. 버튼 쪽이 아래, 단자가 있는 면이 바깥이에요."
R_MB45 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)   # local +y(윗면) → +Z, local +z(버튼 줄) → -Y, local +x → +X
_h45 = lambda y: next(c["id"] for c in pl44.conn["holes"] if np.allclose(pl44.world("hole", c)["pos"][[0, 1]], (0.0, y), atol=0.5))   # 713 앞판 7칸(x=0)
_t45 = Part("메인보드", R_MB45, MB17.p, s45, {})
_sh45 = merge_shift(_t45, "p1", pl44, _h45(-5.0))
s45.move_made(Group("메인보드", [MB17]), R_MB45, pivot=tuple(float(v) for v in MB17.p), shift=tuple(float(v) for v in _sh45), dir=[0, 0, 1], hover=round(mv.plate_hover(), 1), group="mm45board", marks="auto")
s45.cam = (0.67, 1.27, False, None, None, None); s45.camSrc = "fit"   # mkfit3d 45_P 6점 평균 1.62px
mv.auto_hover(A)
floor_lift(A, 45)
A.meta["lift"] = {**A.meta["lift"], "45": max(float(A.meta["lift"].get("45", 0)), float(A.meta["lift"].get("44", 0)))}   # 앞 번호 올림을 이어받는다
for _k in (52, 53, 54):   # 임시: 뒤 번호가 아직 뼈대 — 45번 올림만큼, 그 번호 작업 때 다시
    A.meta["lift"] = {**A.meta["lift"], str(_k): max(float(A.meta["lift"].get(str(_k), 0)), float(A.meta["lift"].get("45", 0)))}
# ── 46 ── (교재 78쪽 46번 "※ 케이블 연결": 서보 → OUTPUT 3, 터치센서 → INPUT A, DC모터 2 → 메인보드 양옆 L·R MOTOR(화면 왼쪽 = L). 결합 부품 없음)
s46 = SKEL[45]   # 새 부품 없는 번호: noPart 는 그대로 둔다(빌드 검사 "부품이 하나도 없음" 통과)
s46.kw["slot"] = 1; s46.kw["madeNoPart"] = True
s46.note = "[교재 46] 케이블을 연결해요. 서보모터는 OUTPUT 3, 터치센서는 INPUT A, DC모터는 메인보드 양옆(L·R MOTOR)에 꽂아요."
s46.cam = (0.39, 1.38, False, None, None, None); s46.camSrc = "fit"   # mkfit3d 46_P 10점 평균 2.01px
floor_lift(A, 46)
for _k in (46, 52, 53, 54):   # 45번 올림을 이어받는다(52~54 는 뒤 번호가 뼈대라 임시)
    A.meta["lift"] = {**A.meta["lift"], str(_k): max(float(A.meta["lift"].get(str(_k), 0)), float(A.meta["lift"].get("45", 0)))}

# ── 47 ── (교재 78쪽 47번: 새 작업대(창고 2), 장전 손잡이 시작. 37프레임(눕힘, 긴 쪽 X 7칸, 폭 3줄 Z)의 1칸·7칸에 3단블록(긴 축 Z, 위·아래 돌기, 옆 구멍 ±X)을 위에서. 링은 1·3줄 4곳, 가운데 줄은 링 없음. 결합 전 화살표 4)
s47 = SKEL[46]; s47.kw.pop("noPart", None)
s47.note = "[교재 47] 37프레임 양 끝(1칸·7칸)에 3단블록 2개를 위에서 끼워요."
s47.kw["slot"] = 2; s47.kw["hideMade"] = {str(_m): "창고 2 보관" for _m in range(1, 47)}
f37h = s47.place("37프레임", np.eye(3), (0, 2.5, 0))   # 새 작업대 첫 부품(A4)
R_B47 = orient("3단블록", {"돌기면 +z": "위", "돌기면 +x": "+Z"})   # 아래 돌기 p8(-Z)·p6(가운데)·p7(+Z)
bk47 = [mv.pegs_into(s47, "3단블록", R_B47, f37h, _h, pegs=["p8", "p7"], hole_face="+y", dir=[0, 1, 0]) for _h in (["h1", "h3"], ["h19", "h21"])]
f37h.extra["skipMates"] = ["37프레임.h2", "37프레임.h20"]   # 책은 가운데 줄에 링·선을 그리지 않는다
s47.cam = (-0.81, 0.79, False, None, None, None); s47.camSrc = "fit"   # axes_fit 47_P 21점 평균 0.68px
mv.auto_hover(A)

# ── 48 ── (교재 78쪽 48번 "장전 손잡이": 37프레임 가운데 줄 3칸·5칸에 축 2개를 세로로 끼우고 판 위·아래에 부시 1개씩. 부시는 넓은 테가 판 반대쪽(확대 칸, G5). 축 아래 끝은 아래 부시 바깥으로 판 두께의 절반만 나온다(확대 칸 약 2mm). 결합 전 화살표 6)
s48 = SKEL[47]; s48.kw.pop("noPart", None)
s48.note = "[교재 48] 37프레임에 축 2개를 끼우고 위아래에 부시를 끼워요."
s48.kw["slot"] = 2; s48.kw["hideMade"] = {str(_m): "창고 2 보관" for _m in range(1, 47)}
_t48 = float(partlib.get("37프레임")["size"][1]); _bh48 = float(partlib.get("부시")["size"][1])
_low48 = float(f37h.p[1]) - _t48 / 2 - _bh48 - _t48 / 2   # 축 아래 끝 = 아래 부시 바깥면에서 판 두께 절반 더
ax48 = []; bu48 = []
for _h in ("h8", "h14"):   # 3칸·5칸 가운데 줄
    _a = s48.attach("축", rot_x(180), {"p1": (f37h, _h)}, dir=[0, 1, 0], joinOrder=1)
    mv.slide_end(_a, "+y", _low48, end="-")
    _a.extra["pegDepth"] = round(float(_a.extra["marks"][0][1] - (_a.p[1] - float(partlib.get("축")["size"][1]) / 2)), 2)
    ax48.append(_a)
    bu48.append(mv.on_shaft(s48, "부시", _a, "+y", against=f37h, joinOrder=2))
    bu48.append(mv.on_shaft(s48, "부시", _a, "-y", against=f37h, joinOrder=2))
s48.cam = (-0.28, 0.81, False, None, None, None); s48.camSrc = "fit"   # mkfit3d 48_P 15점 평균 0.97px
mv.auto_hover(A)
floor_lift(A, 48)

# ── 49 ── (교재 78쪽 49번: 옆 새 작업대(창고 2). 35프레임(5칸×3줄) 가운데 줄 1칸·5칸에 리벳 2개, 그 위에 37프레임(7칸×3줄)을 가운데를 맞춰 덮음(37 가운데 줄 2칸·6칸). 결합 전)
s49 = SKEL[48]; s49.kw.pop("noPart", None)
s49.note = "[교재 49] 35프레임에 리벳 2개를 꽂고 37프레임을 덮어요."
s49.kw["slot"] = 2; s49.kw["hideMade"] = {str(_m): "창고 2 보관" for _m in range(1, 49)}
f35h = s49.place("35프레임", np.eye(3), (0, 2.5, 0))   # 새 작업대 첫 부품(A4)
rv49 = mv.rivets(s49, f35h, ["h2", "h14"])   # 35 가운데 줄 1칸·5칸
f37t = mv.plate_on_rivets(s49, "37프레임", np.eye(3), rv49, ["h5", "h17"], faceFromHole=True)   # 37 가운데 줄 2칸·6칸
s49.cam = (0.02, 0.64, False, None, None, None); s49.camSrc = "fit"   # mkfit3d 49_P 15점 평균 1.13px
mv.auto_hover(A)
floor_lift(A, 49)

# ── 50 ── (교재 78쪽 50번 "※ 장전 손잡이 완성": 49번 묶음(37 위·35 아래)을 48번 위에 내려 끼움. 37 네 모서리(h1·h3·h19·h21) → 3단블록 위 돌기 양 끝, 37 가운데 줄 3칸·5칸(h8·h14) → 축 2개(35 는 2칸·4칸). 가운데 돌기는 링 없음. 링·화살표 6쌍)
s50 = SKEL[49]   # 새 부품 없는 번호: noPart 는 그대로 둔다
s50.kw["slot"] = 2; s50.kw["madeNoPart"] = True
s50.kw["hideMade"] = {str(_m): "창고 2 보관" for _m in range(1, 47)}
s50.note = "[교재 50] 49번에서 만든 판을 내려 끼워 장전 손잡이를 완성해요."
_set49 = [f35h] + rv49 + [f37t]
_pg50 = next(c["id"] for c in bk47[0].conn["pegs"] if np.allclose(bk47[0].world("peg", c)["pos"][2], -10, atol=0.5) and bk47[0].world("peg", c)["dir"][1] > 0.9)
_sh50 = -merge_shift(bk47[0], _pg50, f37t, "h1")   # 블록 위 돌기가 37 구멍(h1)에 들어가는 이동의 반대 = 판 묶음이 내려갈 양
_top50 = max(float(_a.p[1]) + float(partlib.get("축")["size"][1]) / 2 for _a in ax48)
_low50 = float(f35h.p[1]) + float(_sh50[1]) - float(partlib.get("35프레임")["size"][1]) / 2
_hov50 = round(_top50 - _low50 + mv.plate_hover(), 1)   # 축 위 끝보다 위에서 내려온다
s50.move_made(Group("49번 판 묶음", _set49), np.eye(3), pivot=(0.0, 0.0, 0.0), shift=tuple(float(v) for v in _sh50), dir=[0, 1, 0], hover=_hov50, group="mm50plate", marks="auto", recv=(f37t,))
_e50 = s50.kw["moveMade"]["%d:%d" % (f37t.step.index, f37t.step.parts.index(f37t))]
for _q in _set49[:-1]: s50.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))].update({"noGuide": True, "marks": []})   # 책 화살표·링은 37 판에만 (35·리벳은 선 없음)
_e50["marks"] = [m for m in _e50["marks"] if abs(m[0]) > 20 and abs(m[2]) > 1] + [[float(_a.p[0]), round(float(_a.p[1]) + float(partlib.get("축")["size"][1]) / 2, 2), float(_a.p[2])] for _a in ax48]   # 책 링: 네 모서리 돌기 + 축 2개 위 끝(가운데 돌기는 링 없음)
f37t.extra["skipMates"] = ["37프레임.h2", "37프레임.h20"]   # 책은 두 3단블록의 가운데 돌기에 링·선을 그리지 않는다
s50.cam = (-0.53, 0.79, False, None, None, None); s50.camSrc = "fit"   # mkfit3d 50_P 6점(블록 돌기 링 4·부시 윗면 2) 평균 0.87px
mv.auto_hover(A)
floor_lift(A, 50)
from asmlib import _view_low as _vl50
A.meta["lift"] = {**A.meta["lift"], "50": float(np.ceil(-min(0.0, _vl50(A, 50)[0])))}   # 48번에서 만든 축 끝이 보이는 만큼 화면을 올린다

# ── 51 ── (교재 79쪽 51번 "발사체": 창고 3. 15프레임 2장씩 4벌(총 8장). 벌마다 아래판 1칸·5칸에 리벳 2개, 위판을 덮음. 긴 축 Z, 네 벌을 X 방향으로 나란히(간격 = 책 그림의 벌 간격: mkfit3d 51_P 8점으로 잰 35·40·40mm). 결합 전 화살표 8)
s51 = SKEL[50]; s51.kw.pop("noPart", None)
s51.note = "[교재 51] 15프레임 2장씩 리벳으로 이어 발사체 4벌을 만들어요."
s51.kw["slot"] = 3; s51.kw["hideMade"] = {str(_m): "창고 %d 보관" % (2 if _m >= 47 else 1) for _m in range(1, 51)}
_R51 = rot_y(90)   # 긴 쪽 Z
low51 = [s51.place("15프레임", _R51, (-57.5, 2.5, 0))]   # 새 작업대 첫 부품(A4)
for _dx in (35.0, 75.0, 115.0):
    _q = s51.place_next("15프레임", _R51, "h3", low51[0], "h3", (_dx, 0.0, 0.0)); _q.extra["noGuide"] = True; low51.append(_q)
up51 = []; rv51 = []
for _lo in low51:
    _rv = mv.rivets(s51, _lo, ["h1", "h5"]); rv51 += _rv
    up51.append(mv.plate_on_rivets(s51, "15프레임", _R51, _rv, ["h1", "h5"], faceFromHole=True))
s51.cam = (-0.29, 0.78, False, None, None, None); s51.camSrc = "fit"   # mkfit3d 51_P 8점 평균 1.65px
mv.auto_hover(A)
floor_lift(A, 51)

# ── 52 ── (교재 79쪽 52번 "※ 50번에 51번을 끼워 넣기": 발사체 4벌(8장)을 긴 쪽이 X 인 방향으로 돌려 한 줄로 쌓고, 2칸·4칸 구멍을 손잡이의 축 2개(37 가운데 줄 3·5칸)에 꿰어 37 윗면에 붙인다. 책 분홍 화살표 = 위에서 아래로. 초록 링 = 맨 위 판 2칸·4칸)
s52 = SKEL[51]   # 새 부품 없는 번호: noPart 는 그대로 둔다
s52.kw["slot"] = 2; s52.kw["madeNoPart"] = True
s52.kw["hideMade"] = {str(_m): "창고 2 보관" for _m in range(1, 47)}
s52.note = "[교재 52] 발사체를 장전 손잡이의 축에 위에서 끼워 넣어요."
_y52 = float(f37t.p[1]) + float(partlib.get("37프레임")["size"][1]) / 2   # 37 윗면
_hov52 = round(_top50 - _y52 + mv.plate_hover(), 1)   # 축 위 끝보다 위에서
_th52 = float(partlib.get("15프레임")["size"][1])
for _i in range(4):
    _lo, _up = low51[_i], up51[_i]
    _set = [_lo, rv51[2 * _i], rv51[2 * _i + 1], _up]
    _to = np.array([0.0, _y52 + _th52 * (2 * _i + 0.5), 0.0])
    s52.move_made(Group("발사체 %d벌" % (_i + 1), _set), rot_y(-90), pivot=tuple(float(v) for v in _lo.p), shift=tuple(float(v) for v in _to - _lo.p), dir=[0, 1, 0], hover=_hov52, group="mm52stack", noGuide=True)
_e52 = s52.kw["moveMade"]["%d:%d" % (up51[3].step.index, up51[3].step.parts.index(up51[3]))]
_e52.pop("noGuide"); _e52["recv"] = True
_e52["marks"] = [[float(_a.p[0]), round(_top50, 2), float(_a.p[2])] for _a in ax48]   # 책 링: 맨 위 판 2칸·4칸 (축 위 끝에서)
s52.cam = (-0.49, 0.85, False, None, None, None); s52.camSrc = "fit"   # mkfit3d 52_P 13점 평균 2.21px
mv.auto_hover(A)
floor_lift(A, 52)
A.meta["lift"] = {**A.meta["lift"], "52": max(float(A.meta["lift"].get("52", 0)), float(A.meta["lift"].get("45", 0)))}   # 본체(1~45번) 올림을 이어받는다 — 바닥 검사는 끝 두 번호를 본체 전체로 잰다

# ── 53 ── (교재 79쪽 53번 "※ 발사체를 장전 후 장전손잡이를 분리합니다": 52번 묶음을 뒤집어(손잡이 위·발사체 아래) 긴 쪽을 Z 로 돌려 발사 바퀴 뒤 옆판 두 장 사이 상자에 위에서 넣는다. 37프레임(52번의 위 판)이 옆판 윗면에 얹힌다. 책은 분홍 화살표만 — 초록 링·선 없음)
s53 = SKEL[52]   # 새 부품 없는 번호
s53.kw["slot"] = 1; s53.kw["madeNoPart"] = True
s53.note = "[교재 53] 발사체를 뒤집어 상자에 넣어 장전해요. 장전한 뒤 손잡이는 분리해요."
_walls53 = [q for _s in (A.steps[18], A.steps[20]) for q in _s.parts if q.n == "37프레임"]   # 19·21번 옆판(상자 벽)
_wtop53 = max(float(q.p[1] + np.abs(q.R[1]) @ (np.array(q.conn["size"], float) / 2)) for q in _walls53)
_zc53 = float(np.mean([q.p[2] for q in _walls53]))
_R53 = rot_y(90) @ rot_x(180)
_shift53 = np.array([0.0, _wtop53 + float(f37t.p[1]) + float(partlib.get("37프레임")["size"][1]) / 2, _zc53])   # 뒤집힌 37(위 판) 바닥 = 옆판 윗면
_load53 = [f37h] + bk47 + ax48 + bu48 + [f35h] + rv49 + [f37t] + low51 + up51 + rv51
_hov53 = round(_wtop53 - (_shift53[1] - (_y52 + 4 * 2 * _th52)) + mv.plate_hover(), 1)   # 발사체 아래 끝이 상자 위로 올라온다
s53.move_made(Group("장전 손잡이·발사체", _load53), _R53, pivot=(0.0, 0.0, 0.0), shift=tuple(float(v) for v in _shift53), dir=[0, 1, 0], hover=_hov53, group="mm53load", noGuide=True)
s53.cam = (1.37, 1.27, False, None, None, None); s53.camSrc = "eye"   # ⚠ 카메라: mkfit3d 6점 평균 6.45px(책 그림이 25도 기울어 그려짐) — 화면 방향 = +X 쪽에서
mv.auto_hover(A)
floor_lift(A, 53)
A.meta["lift"] = {**A.meta["lift"], "53": max(float(A.meta["lift"].get("53", 0)), float(A.meta["lift"].get("45", 0))), "54": float(A.meta["lift"].get("45", 0))}
for _q in [f37h] + bk47 + ax48 + bu48 + [f35h] + rv49 + [f37t]: _q.extra["finalHide"] = True   # 교재 53번 "장전 후 장전손잡이를 분리합니다" — 완성 사진(00.jpg)에 손잡이가 없다
A.meta["finalSlot"] = 0

# 완성 = 바닥에 세운 모습: 큰 바퀴와 작은 바퀴가 함께 바닥에 닿게 큰 바퀴 축 기준으로 전체를 기울인다(사용자 2026-12-29 "완성에서 바퀴들이 수평이 맞아야지"). 선 계산(cubo_finish)보다 먼저.
import violations as _Vg, asmlib as _al
_end = len(A.steps)
_at = lambda q: tuple(np.array(v, float) for v in _Vg._drawn_pose(A, q, _end))
_bw = min((q for q in A.parts if q.n == "중간바퀴"), key=lambda q: _at(q)[0][1])
_sw = min((q for q in A.parts if q.n == "데코바퀴"), key=lambda q: _at(q)[0][1])
_pv = _at(_bw)[0]; _d = _at(_sw)[0] - _pv
_dr = float(max(_sw.conn["size"][0], _sw.conn["size"][2]) - max(_bw.conn["size"][0], _bw.conn["size"][2])) / 2   # 두 축 높이 차 = 반지름 차
_L = float(np.hypot(_d[1], _d[2]))
_tilt = float(np.degrees(np.arctan2(_d[1], _d[2]) - np.arctan2(_dr, np.copysign(np.sqrt(_L ** 2 - _dr ** 2), _d[2]))))
_tilt = (_tilt + 180) % 360 - 180
_Rg = _al.euler_to_R((_tilt, 0, 0))
def _ground(p):
    return [round(float(v), 2) for v in _pv + _Rg @ (np.array(p, float) - _pv)]
for _q in A.parts:
    _p, _R = _at(_q)
    _q.extra.setdefault("poseAt", {})[str(_end + 1)] = {"p": _ground(_p), "r": _al.R_to_euler(_Rg @ _R)}
print("완성 기울기 %.1f도" % _tilt)
import cubo_finish as _cf46   # 46번 선 + 완성 화면(7번 MODE = 모드칸 2·3, design-assembly 의 cubo-4-vulcan)
_cf46.connect(A, {46: {"servo": "3", "motors": True, "sensors": [("터치센서", "A")]}}, [2, 3])
import violations as _V46   # DC모터 흰 돌기 색(5_부품사전: 메인보드 로컬 -x 쪽 모터 = L 빨강, +x = R 파랑 — 선 색과 같은 짝)
_mbp, _mbR = (np.array(v, float) for v in _V46._drawn_pose(A, MB17, 46))
for _q in [q for q in A.parts if q.n == "DC모터"]:
    _p, _R = (np.array(v, float) for v in _V46._drawn_pose(A, _q, 46))
    _peg = {"pts": [[round(float(c), 2) for c in _p + _R @ np.array((0.0, -16.5, z), float)] for z in (25.0, 28.4)], "closed": False, "r": 2.75, "color": 0xef4444 if float((_mbR.T @ (_p - _mbp))[0]) < 0 else 0x38a3ff}
    A.steps[45].kw["bands"].append(_peg); A.meta["finalBands"].append(dict(_peg, pts=[_ground(v) for v in _peg["pts"]]))
# ── 03·04 1차(2026-12-27, 교재 70~79쪽) — 번호별 사용 부품·창고·숨김 ──
USED = {
    1: "315프레임 2, DC모터 2", 2: "713프레임 1, 17프레임 2", 3: "2단블록 2, 27프레임 1", 4: "T축 2, 큰기어 2", 5: "축 2, 작은기어 4", 6: "부시 2",
    7: "2단블록 2", 8: "2단블록 1, 29프레임 1, 리벳 1", 9: "없음(합치는 단계)", 10: "515프레임 1, 713프레임 1, 리벳 2, 8볼트 1, 너트 1",
    11: "59프레임 1, 리벳 2, 8볼트 1, 너트 1", 12: "37프레임 1, 리벳 4, 8볼트 1, 너트 1", 13: "39프레임 1, 3단블록 2", 14: "없음(합치는 단계)",
    15: "부시 2", 16: "중간바퀴 2", 17: "없음(서보 영점 잡기)", 18: "서보모터 1, 서보고정볼트 1",
    19: "35프레임 2, 37프레임 4, 리벳 8 (19~21번 2개 만들기)", 20: "3단블록 2, 리벳 4 (2벌)", 21: "15프레임 4, 리벳 12 (2벌)", 22: "리벳 4",
    23: "없음(합치는 단계)", 24: "59프레임 2, 2단블록 4", 25: "없음(합치는 단계)", 26: "29프레임 2, 리벳 8", 27: "25프레임 1, 리벳 4",
    28: "115프레임 1, 2단블록 2, 27프레임 2", 29: "17프레임 1", 30: "없음(합치는 단계)", 31: "19프레임 1, 서보혼 1, 리벳 1", 32: "리벳 1, 5볼트 1",
    33: "축 1, 데코바퀴 1, 부시 1", 34: "데코바퀴 1, 부시 1", 35: "터치센서 1",
    36: "3단블록 2, 2단블록 4 (36~39번 2개 만들기)", 37: "39프레임 2, 3단블록 2 (2벌)", 38: "39프레임 2 (2벌)", 39: "축 2, 부시 4 (2벌)",
    40: "713프레임 1", 41: "없음(합치는 단계)", 42: "중간바퀴 1, 부시 1", 43: "중간바퀴 1, 부시 1", 44: "713프레임 1",
    45: "메인보드 1, 리튬인산철 SET 1", 46: "3P 케이블 1", 47: "3단블록 2, 37프레임 1", 48: "축 2, 부시 4", 49: "37프레임 1, 35프레임 1, 리벳 2",
    50: "없음(합치는 단계)", 51: "15프레임 8, 리벳 8", 52: "없음(합치는 단계)", 53: "없음(합치는 단계)"}
for _i, _u in USED.items():
    _pp = A.steps[_i - 1].note.split("\n▣ 사용 부품:")
    _tail = ("\n" + _pp[1].split("\n", 1)[1]) if len(_pp) > 1 and "\n" in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + "\n▣ 사용 부품: " + _u + _tail

# 창고: 1 = 본체, 2 = 따로 만드는 자리, 3 = 발사체(51번, 2번 창고에 장전 손잡이가 있어서)
_SLOT2 = [5, 7, 8, 10, 11, 12, 13, 17, 19, 20, 21, 22, 24, 28, 29, 31, 36, 37, 38, 39, 40, 47, 48, 49, 50, 52]
SLOT = {n: (2 if n in _SLOT2 else 3 if n == 51 else 1) for n in range(1, 54)}
HISTORY = {5: "창고 2에서 기어 축 2개 조립", 6: "창고 2의 기어 축을 창고 1로 가져와 조립", 7: "창고 2에서 블록 묶음 조립", 9: "창고 2의 8번 묶음을 창고 1로 가져와 조립",
    10: "창고 2에서 윗판 조립", 14: "창고 2의 13번 윗판을 뒤집어 창고 1로 가져와 조립", 15: "창고 1에서 이어서 조립", 17: "창고 2에서 서보모터 영점 잡기", 18: "창고 1로 돌아와 서보모터 설치",
    19: "창고 2에서 옆판 2개 조립", 23: "창고 2의 22번 묶음을 창고 1로 가져와 조립", 24: "창고 2에서 흰 판 묶음 조립", 25: "창고 2의 24번 묶음을 창고 1로 가져와 조립",
    28: "창고 2에서 총열 묶음 조립", 30: "창고 2의 29번 묶음을 창고 1로 가져와 끼움", 31: "창고 2에서 서보혼 링크 조립", 32: "창고 2의 31번 링크를 창고 1로 가져와 조립",
    36: "창고 2에서 다리 2개 조립", 41: "창고 2의 40번 다리를 창고 1로 가져와 조립", 45: "창고 2의 메인보드를 창고 1로 가져와 조립", 47: "창고 2에서 장전 손잡이 조립", 51: "창고 3에서 발사체 조립",
    52: "창고 3의 발사체를 창고 2의 장전 손잡이에 끼움", 53: "창고 2의 장전 손잡이·발사체를 창고 1로 가져와 장전"}
# 합치기: 번호 -> 그 번호에 다른 창고에서 옮겨 오는 앞 번호
MERGE = {6: [5], 9: [7, 8], 14: [10, 11, 12, 13], 18: [17], 23: [19, 20, 21, 22], 25: [24], 30: [28, 29], 32: [31], 41: [36, 37, 38, 39, 40], 50: [49], 52: [51], 53: [47, 48, 49, 50, 51]}
# 작업장(책 그림에 함께 보이는 묶음): 본체 = "main", 나머지는 시작 번호
_BENCH = {5: 5, 7: 7, 8: 7, 10: 10, 11: 10, 12: 10, 13: 10, 17: 17, 19: 19, 20: 19, 21: 19, 22: 19, 24: 24, 28: 28, 29: 28, 31: 31, 36: 36, 37: 36, 38: 36, 39: 36, 40: 36, 47: 47, 48: 47, 49: 49, 50: 47, 51: 51, 52: 47}
_at = {}   # 앞 번호 -> 지금 있는 작업장
for _n in range(1, 54):
    _b = _BENCH.get(_n, "main")
    for _m in MERGE.get(_n, []): _at[_m] = _b
    _at[_n] = _b
    _kw = A.steps[_n - 1].kw
    _kw["slot"] = SLOT[_n]
    if _n in HISTORY: _kw["history"] = HISTORY[_n]
    _hide = {str(_m): "창고 %d 보관" % SLOT[_m] for _m in range(1, _n) if _at[_m] != _b}
    if _hide: _kw["hideMade"] = _hide
    if _n in MERGE: _kw["showMade"] = MERGE[_n]
    if 18 <= _n < 45 and "17" not in _kw.get("hideMade", {}): _kw.setdefault("hideMade", {})["17:1"] = "창고 2 보관"   # 18번에서 서보만 본체로, 메인보드(17:1)는 창고 2 (45번에서 메인보드를 옮긴 뒤는 숨기지 않는다)

import stepchecks; stepchecks.apply(A, "vulcan")   # 창고 배정(hideMade) 뒤에 — 다른 창고 부품을 점검 상대로 잡지 않게
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("vulcan_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("vulcan_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
