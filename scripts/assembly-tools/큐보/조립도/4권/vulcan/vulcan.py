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

A = Asm("cubo-4-vulcan", "발칸포", "교재 70~79쪽 · 발칸포 (1~53단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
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
top = s2.recv("713프레임", np.eye(3), {"h43": (mL, "p2"), "h49": (mR, "p2")})
f17L = s2.recv("17프레임", rot_y(90), {"h4": (mL, "p1")})
f17R = s2.recv("17프레임", rot_y(90), {"h4": (mR, "p1")})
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

import stepchecks; stepchecks.apply(A, "vulcan")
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
    36: "창고 2에서 다리 2개 조립", 41: "창고 2의 40번 다리를 창고 1로 가져와 조립", 47: "창고 2에서 장전 손잡이 조립", 51: "창고 3에서 발사체 조립",
    52: "창고 3의 발사체를 창고 2의 장전 손잡이에 끼움", 53: "창고 2의 장전 손잡이·발사체를 창고 1로 가져와 장전"}
# 합치기: 번호 -> 그 번호에 다른 창고에서 옮겨 오는 앞 번호
MERGE = {6: [5], 9: [7, 8], 14: [10, 11, 12, 13], 23: [19, 20, 21, 22], 25: [24], 30: [28, 29], 32: [31], 41: [36, 37, 38, 39, 40], 52: [51], 53: [47, 48, 49, 50, 51]}
# 작업장(책 그림에 함께 보이는 묶음): 본체 = "main", 나머지는 시작 번호
_BENCH = {5: 5, 7: 7, 8: 7, 10: 10, 11: 10, 12: 10, 13: 10, 17: 17, 19: 19, 20: 19, 21: 19, 22: 19, 24: 24, 28: 28, 29: 28, 31: 31, 36: 36, 37: 36, 38: 36, 39: 36, 40: 36, 47: 47, 48: 47, 49: 47, 50: 47, 51: 51, 52: 47}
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

A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("vulcan_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("vulcan_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
