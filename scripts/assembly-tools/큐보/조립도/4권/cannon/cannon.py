# 큐보 4권 캐논(교재 103~113쪽) — 조립 프로그램(asmlib)으로 만든다.
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 36개 종류):
#   2단블록 18
#   3단블록 15
#   15프레임 5
#   17프레임 3
#   19프레임 1
#   115프레임 2
#   25프레임 4
#   29프레임 2
#   215프레임 1
#   35프레임 1
#   37프레임 2
#   39프레임 3
#   315프레임 6
#   59프레임 3
#   515프레임 4
#   713프레임 2
#   90도 프레임 5
#   리벳 65
#   부시 12
#   T축 6
#   축 4
#   작은기어 4
#   큰기어 2
#   DC모터 2
#   메인보드 1
#   중간바퀴 4
#   IR센서 1
#   3P 케이블 1
#   너트 10
#   8볼트 8
#   12볼트 2
#   서보모터 1
#   서보고정볼트 1
#   서보혼 1
#   리튬인산철 SET 1
#   5볼트 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys, copy
import obb
import numpy as np
import partlib, faces
from asmlib import *

A = Asm("cubo-4-cannon", "캐논", "교재 103~113쪽 · 캐논 (1~56단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 3.1416, "phi": 0.5},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("cannon_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("cannon_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.

_PAGE = {1: 103, 2: 103, 3: 104, 4: 104, 5: 104, 6: 104, 7: 104, 8: 104, 9: 105, 10: 105, 11: 105, 12: 105, 13: 105, 14: 105, 15: 106, 16: 106, 17: 106, 18: 106, 19: 106, 20: 106, 21: 107, 22: 107, 23: 107, 24: 107, 25: 107, 26: 107, 27: 108, 28: 108, 29: 108, 30: 108, 31: 108, 32: 108, 33: 109, 34: 109, 35: 109, 36: 109, 37: 109, 38: 109, 39: 110, 40: 110, 41: 110, 42: 110, 43: 110, 44: 110, 45: 111, 46: 111, 47: 111, 48: 111, 49: 111, 50: 111, 51: 112, 52: 112, 53: 112, 54: 112, 55: 112, 56: 112}
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True) for _n in range(1, 57)]
for _k in range(1, 57): A.steps[_k - 1].cam = (-0.79, 0.95, False, None, None, None); A.steps[_k - 1].camSrc = "guess"

import moves as mv, hovercheck

# ── 1 ── 교재 103쪽 1번: 검정 515 두 장(긴 축 Z, 앞=+Z=책 위왼쪽 끝) + 회색 315 1장(긴 축 X)을 리벳 8로. 리벳은 검정 판의 앞에서 6·8번째 줄(책 6칸/8칸), 폭 바깥 두 줄(줄1·줄5), 회색 판 1·5·11·15번째·바깥 줄
_R515 = np.array([[0.0, 0, 1], [0, 1, 0], [-1, 0, 0]])   # 판 긴 축(로컬 x) → 세계 -Z (열1 = 앞 +Z), 줄1 → -X
_g = partlib.get("315프레임")["holes"]
_gx = lambda c: next(h["pos"][0] for h in _g if h["id"] == faces.resolve_item(partlib.get("315프레임"), "홀면 +y 열%d·줄1" % c)[0])
_xB = (_gx(1) + _gx(5)) / 2; _xA = (_gx(11) + _gx(15)) / 2   # 회색 판 1·5번째/11·15번째 구멍의 가운데 = 검정 판 중심(±50)
_yp = partlib.get("515프레임")["size"][1] / 2
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 검정 515프레임 2장에 리벳을 꽂고 회색 315프레임을 가로질러 끼운다(판 끝에서 6칸·8칸)."
bA = s1.place("515프레임", _R515, (_xA, _yp, 0))   # +X(왼쪽) 판
bB = s1.place("515프레임", _R515, (_xB, _yp, 0))   # -X(오른쪽) 판
_H = [(6, 1), (6, 5), (8, 1), (8, 5)]
rvA = mv.rivets(s1, bA, _H); rvB = mv.rivets(s1, bB, _H)
g1 = mv.plate_on_rivets(s1, "315프레임", np.eye(3), rvA + rvB, [(11, 3), (15, 3), (11, 1), (15, 1), (1, 3), (5, 3), (1, 1), (5, 1)])
s1.cam = (2.53, 0.71, False, None, None, None); s1.camSrc = "fit"

# ── 2 ── 교재 103쪽 2번: 회색 판 양끝(1·15번째) 가운데 줄에 8볼트(위), 아래 너트 2
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 회색 판 양 끝을 8볼트 2개와 너트 2개로 조인다."
for _c in (1, 15):
    _v = s2.attach("8볼트", np.eye(3), {"p1": (g1, "홀면 +y 열%d·줄2" % _c)})
    _v.extra["pegDepth"] = _v.conn["pegs"][0]["len"]   # 8볼트 나사 길이(연결점)
    _n = s2.recv("너트", np.eye(3), {"h1": (_v, "p1")})
    _n.extra["joinOrder"] = 2
s2.cam = (2.50, 0.74, False, None, None, None); s2.camSrc = "fit"

# ── 3 ── 교재 104쪽 3번: 왼쪽(+X) 검정 515 의 11·12번째 줄(z=-30·-40) 바깥 두 줄에 리벳 4, 그 위에 검정 25프레임(긴 축 X) — 회색 판과는 두 줄(20mm) 떨어짐
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 왼쪽 검정 판에 리벳 4개를 꽂고 25프레임을 끼운다(회색 판 옆 두 칸 띄워)."
rv3 = mv.rivets(s3, bA, [(11, 1), (11, 5), (12, 1), (12, 5)])
f25 = mv.plate_on_rivets(s3, "25프레임", np.eye(3), rv3, ["h2", "h10", "h1", "h9"])
s3.cam = (2.50, 0.77, False, None, None, None); s3.camSrc = "fit"

# ── 4 ── 교재 104쪽 4번: 25프레임 바깥(-Z) 줄의 2·4번째 구멍에 3단블록(긴 축 X, 돌기 위아래) 양끝 돌기를 꽂는다
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 25프레임에 3단블록 1개를 꽂는다."
b4 = s4.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"p5": (f25, "h3"), "p3": (f25, "h7")})
b4.extra["joinOrder"] = 3   # 받는 25프레임(joinOrder 2)보다 커야 화살표가 책처럼 블록 → 구멍
b4.extra["skipMates"] = ["3단블록.p4"]   # 가운데 돌기도 꽂히지만 책은 양끝 2개만 그린다
s4.cam = (2.66, 0.90, False, None, None, None); s4.camSrc = "fit"

# ── 5 ── 교재 104쪽 5번(새 창고 2): 똑같은 두 벌이 한 그림(왼쪽 앞·오른쪽 뒤). 아래 15프레임+2단블록 2개(5칸 중 1·2, 4·5번, 가운데 3번은 빔)는 이미 끼워진 바탕, 위 15프레임만 블록 윗돌기 4개에 끼운다(한 벌 4개, 총 화살표 8)
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 15프레임 위에 2단블록을 꽂고 위에 15프레임을 덮는다(똑같이 두 벌)."
_R2 = orient("2단블록", {"돌기면 +z": "위", "홀면 +y": "-Z"})   # 긴 축 X(프레임과 평행), 윗·아랫돌기 위아래, 옆 구멍 축 Z
_fb1 = s5.place("15프레임", np.eye(3), (0, partlib.get("15프레임")["size"][1] / 2, 0))
_fb2 = s5.place_next("15프레임", np.eye(3), "h1", _fb1, "h1", (75, 0, 0))   # 둘째 벌은 책처럼 떨어뜨려(긴 축 방향 옆, 책 그림 링 PnP 75mm)
for _fb in (_fb1, _fb2):
    _bk = [s5.attach("2단블록", _R2, {"p6": (_fb, _h), "p5": (_fb, _g)}, hover=0.01) for _h, _g in (("h1", "h2"), ("h4", "h5"))]
    for _b in _bk: _b.extra["noGuide"] = True; _b.extra["seated"] = True; _b.extra["joinOrder"] = 1   # 책 5번에 블록 아래 화살표 없음(이미 끼워진 바탕)
    _ft = s5.recv("15프레임", np.eye(3), {"h1": (_bk[0], "p3"), "h2": (_bk[0], "p4"), "h4": (_bk[1], "p3"), "h5": (_bk[1], "p4")}, faceFromHole=True)
    _ft.extra["joinOrder"] = 2
s5.cam = (-0.52, 0.80, False, None, None, None); s5.camSrc = "fit"

# ── 6 ── 교재 104쪽 6번: 5번의 두 샌드위치를 옆 구멍 축(Z)으로 마주 보게 벌리고(책에 이동 화살표 없음), 그 사이에서 3단블록 끝 돌기를 양쪽의 가장 끝 옆 구멍(+X 끝 블록 h2)에 꽂는다(거울 두 벌)
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 마주 보는 두 벌의 끝 옆 구멍에 3단블록 끝 돌기를 1개씩 꽂는다."
_sA = [s5.parts[i] for i in (0, 2, 3, 4)]; _sB = [s5.parts[i] for i in (1, 5, 6, 7)]   # [아래 15, 2단(h1h2), 2단(h4h5), 위 15]
_D = partlib.get("3단블록")["size"][0] * 2 + 30   # 벌리는 거리(결합 위치와 무관한 작업대 배치): 뜬 3단블록 둘이 서로 겹치지 않는 간격
s6.move_made(A.group("6번 A", _sA), np.eye(3), pivot=np.zeros(3), shift=(0, 0, _D), hover=0.01, group="샌드위치 A", noGuide=True)
s6.move_made(A.group("6번 B", _sB), np.eye(3), pivot=np.zeros(3), shift=(-_sB[0].p[0], 0, -_D), hover=0.01, group="샌드위치 B", noGuide=True)
for _sw, _d in ((_sA, "+Z"), (_sB, "-Z")):   # A(+Z 쪽)는 -Z 에서 들어가 돌기가 +Z, B 는 그 거울
    _k = s6.attach("3단블록", orient("3단블록", {"홀면 +y": "위", "돌기면 +x": _d}), {"p1": (_sw[2], "h2")})
    _k.extra["joinOrder"] = 3
s6.cam = (1.00, 0.85, False, None, None, None); s6.camSrc = "eye"

# ── 7 ── 교재 104쪽 7번: 6번의 두 묶음(샌드위치+3단블록)을 세워(긴 축 X → 아래, 3단블록은 안쪽) 회색 315 가운데 줄에 꽂는다. 링: 탑 끝 돌기 1(열14·열2) + 3단블록 양끝 돌기 2(열13·11 / 3·5), 가운데 돌기는 책에 링 없음
s7 = SKEL[6]; s7.kw.pop("noPart", None); s7.kw["madeNoPart"] = True
s7.note = "[교재 7] 두 묶음을 세워 회색 315프레임에 꽂는다(3단블록은 서로 안쪽)."
_R7 = obb.align_R({(0, 0, 1): (1, 0, 0), (1, 0, 0): (0, -1, 0)})   # 옆 구멍 축(+Z) → +X(3단블록 안쪽), 긴 축(+X, 3단블록 꽂은 끝) → 아래
_base = [q for st in A.steps[:4] for q in st.parts]
for _sw, _k7, _col in ((_sA, s6.parts[0], 14), (_sB, s6.parts[1], 2)):
    _g = _sw + [_k7]; _end = _sw[2]
    _t = copy.copy(_end); _t.p, _t.R = _R7 @ _end.p, _R7 @ _end.R
    _sh = merge_shift(_t, "p1", g1, faces.resolve_item(partlib.get("315프레임"), "홀면 +y 열%d·줄2" % _col)[0])
    s7.move_made(A.group("7번 %d" % _col, _g), _R7, pivot=np.zeros(3), shift=_sh, group="탑 %d" % _col)
    _mid = _k7.peg("p4")["pos"] if _k7.peg("p4")["dir"][1] < -0.9 else _k7.peg("p6")["pos"]   # 아래쪽 가운데 돌기 — 책에 링 없음
    _k7.extra["skipMates"] = ["3단블록.p4" if _k7.peg("p4")["dir"][1] < -0.9 else "3단블록.p6"]
    for _q in _g: _q.extra["settleOrder"] = 3   # 옮겨 오는 묶음이 판(joinOrder 2)보다 커야 화살표가 책처럼 판 구멍을 향한다
    for _q in _g:
        _m = [m for m in join_marks(_q, _base) if not (_q is _k7 and abs(m[0] - _mid[0]) < 1)]
        if _m: s7.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["marks"] = _m
s7.cam = (2.59, 0.76, False, None, None, None); s7.camSrc = "fit"

# ── 8 ── 교재 104쪽 8번: 두 검정 판의 -Z 끝(책에서 가까운 끝) 아래에 중간바퀴를 대고, 판 위에서 T축을 판 구멍(열14, 바깥에서 둘째 줄) → 바퀴 가운데 구멍으로 밀어 넣는다(좌우 거울)
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 검정 판 끝 아래에 중간바퀴를 대고 T축 2개를 위에서 끼운다."
for _pl, _row in ((bA, 4), (bB, 2)):   # bA(+X) 바깥에서 둘째 줄 = 줄4, bB(-X) = 줄2
    _t = s8.attach("T축", Rx(180.0), {"p1": (_pl, "홀면 +y 열14·줄%d" % _row)}, dir=[0, 1, 0])   # 둥근 머리가 위, 십자 끝이 아래
    _t.extra["joinOrder"] = 3   # 받는 판보다 커야 한다
    _w = s8.recv("중간바퀴", np.eye(3), {"h1": (_t, "p1")}, dir=[0, -1, 0], against=_pl)   # 판 아랫면에 닿게
    _w.extra["joinOrder"] = 4   # T축 다음에 바퀴
    # 책 8번 선은 두 토막: T축 → 판 구멍(아래로), 바퀴 → 판 구멍(위로). 바퀴↔T축 맞물림 화살표는 위를 보는 긴 선이 되어 T축 화살표를 가리므로 끄고, 바퀴 → 판 구멍 화살표를 따로 둔다
    _w.extra["skipMates"] = ["중간바퀴.h1"]
    _w.extra["arrowFrom"] = {"name": _pl.n, "hole": faces.resolve_item(partlib.get("515프레임"), "홀면 +y 열14·줄%d" % _row)[0], "myHole": "h1",
                             "step": _pl.step.index, "key": "%d:%d" % (_pl.step.index, _pl.step.parts.index(_pl)), "into": True}
s8.cam = (2.60, 0.95, False, None, None, None); s8.camSrc = "fit"

# ── 9 ── 교재 105쪽 9번: IR센서 돌기 p1·p3 를 25프레임 위 3단블록(4번)의 -Z 옆 구멍 h1·h3(양끝)에 -Z 바깥에서 끼운다(링 2, 가운데 링 없음). 렌즈 끝(센서 -z, 5_부품사전 IR센서 방향)은 책 화면 오른쪽 = -X, 글자 끝(+z)은 +X
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 적외선 센서를 3단블록 옆 구멍에 끼운다."
_ir = s9.attach("IR센서", orient("IR센서", {"돌기면 -y": "+Z", "축 +z": "+X"}), {"p1": (b4, "h1"), "p3": (b4, "h3")}, dir=[0, 0, -1])
_ir.extra["joinOrder"] = 4   # 받는 3단블록(joinOrder 3)보다 커야 화살표가 책처럼 센서 → 구멍
_ir.extra["skipMates"] = ["IR센서.p2"]   # 가운데 돌기도 꽂히지만 책은 양끝 2개만 그린다
s9.cam = (2.61, 1.09, False, None, None, None); s9.camSrc = "fit"

# ── 10 ── 교재 105쪽 10번(새 창고 2): 315프레임 위 3단블록 4개(긴 축 = 폭 방향, 끝 돌기 ±Z, 옆 구멍 ±X)를 1·5·11·15번째 구멍 줄에 세우고 위 315프레임을 덮는다. 아래 판+블록은 책에 화살표가 없는 바탕. 링: 블록마다 양끝 윗돌기 2(가운데 링 없음) 총 8
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 315프레임에 3단블록 4개를 꽂고 위에 315프레임을 덮는다."
_low = s10.place("315프레임", np.eye(3), (0, partlib.get("315프레임")["size"][1] / 2, 0))
_R10 = orient("3단블록", {"돌기면 +z": "위", "홀면 +y": "+X"})
_bk10 = [s10.attach("3단블록", _R10, {"p8": (_low, "홀면 +y 열%d·줄1" % _c), "p7": (_low, "홀면 +y 열%d·줄3" % _c)}, hover=0.01) for _c in (1, 5, 11, 15)]
for _b in _bk10:
    _b.extra["noGuide"] = True; _b.extra["seated"] = True; _b.extra["joinOrder"] = 1
    _b.extra["skipMates"] = ["3단블록.p4"]   # 가운데 돌기도 꽂히지만 책은 양끝 2개만 그린다
_top = s10.recv("315프레임", np.eye(3), {"홀면 -y 열%d·줄%d" % (_c, _r10): (_b, _p) for _b, _c in zip(_bk10, (1, 5, 11, 15)) for _r10, _p in ((1, "p5"), (3, "p3"))}, faceFromHole=True, hover=mv.plate_hover())   # 뒤 줄 돌기 링이 판에 안 가리게(G12 식)
_top.extra["joinOrder"] = 2
s10.cam = (-0.59, 0.78, False, None, None, None); s10.camSrc = "fit"

# ── 11 ── 교재 105쪽 11번: 10번 묶음을 90° 세워(끝 돌기 p1 이 위) 두 검정 515 의 +Z 끝(바퀴 반대쪽) 바깥 두 줄(줄1·줄5)에 아래에서 끼운다(링 4)
s11 = SKEL[10]; s11.kw.pop("noPart", None); s11.kw["madeNoPart"] = True
s11.note = "[교재 11] 10번 묶음을 두 검정 515프레임 끝 아래에 끼운다."
_R11 = Rx(-90.0)   # +Z(블록 끝 돌기) → +Y
_g11 = [_low] + _bk10 + [_top]
_t = copy.copy(_bk10[2]); _t.p, _t.R = _R11 @ _bk10[2].p, _R11 @ _bk10[2].R   # 11번째 줄 블록(x=+30) → +X 판 줄1
_sh = merge_shift(_t, "p1", bA, faces.resolve_item(partlib.get("515프레임"), "홀면 -y 열1·줄1")[0])
_base11 = [q for st in A.steps[:9] for q in st.parts]
s11.move_made(A.group("10번 묶음", _g11), _R11, pivot=np.zeros(3), shift=_sh, dir=[0, -1, 0], group="10번 묶음")
for _q in _g11:
    _q.extra["settleOrder"] = 3
    _m = join_marks(_q, _base11)
    if _m: s11.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["marks"] = _m
s11.cam = (0.66, 0.87, False, None, None, None); s11.camSrc = "fit"

# ── 12 ── 교재 105쪽 12번: 두 검정 515 의 +Z 끝 줄(열1, 11번 블록 돌기가 아래에서 든 줄) 줄2·줄4에 리벳 4(판마다 2), 그 위에 흰 115프레임(긴 축 X) — 프레임 2·4·12·14번째 구멍. 책은 리벳을 꽂은 모양이지만 리벳은 결합 전(G1)
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 두 검정 판 끝 줄에 리벳 4개를 꽂고 흰 115프레임을 끼운다."
rv12 = mv.rivets(s12, bB, [(1, 2), (1, 4)]) + mv.rivets(s12, bA, [(1, 2), (1, 4)])
f115 = mv.plate_on_rivets(s12, "115프레임", np.eye(3), rv12, ["h2", "h4", "h12", "h14"])
s12.cam = (0.55, 0.82, False, [(-90, 90, -20), (60, 110, 70)], None, None); s12.camSrc = "fit"

# ── 13 ── 교재 105쪽 13번(새 창고 2): 515(긴 축 X, 줄1=-Z) 줄2 열1·3 / 열13·15 에 DC모터 2. 두 모터 모두 카메라(+Z) 면 = 로컬 -y(빨간 십자), 케이블(로컬 +z)은 바깥
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 515프레임에 DC모터 2개를 꽂는다(빨간 십자가 보이는 면이 같은 쪽, 선은 바깥쪽)."
s13.cam = (-0.50, 0.65, False, [(-105, 0, -30), (90, 100, 25)], None, None); s13.camSrc = "fit"
p13 = s13.place("515프레임", np.eye(3), (0, partlib.get("515프레임")["size"][1] / 2, 0))
_ML = obb.align_R({(1, 0, 0): (0, 1, 0), (0, 1, 0): (0, 0, -1)})   # 왼쪽(-X): 로컬 x→+Y, y→-Z, z→-X
_MR = obb.align_R({(1, 0, 0): (0, -1, 0), (0, 1, 0): (0, 0, -1)})  # 오른쪽(+X): 로컬 x→-Y, y→-Z, z→+X
m13L = mv.pegs_into(s13, "DC모터", _ML, p13, [(1, 2), (3, 2)], hole_face="+y", pegs=["p5", "p6"], dir=[0, 1, 0])
m13R = mv.pegs_into(s13, "DC모터", _MR, p13, [(13, 2), (15, 2)], hole_face="+y", pegs=["p4", "p3"], dir=[0, 1, 0])
for _m in (m13L, m13R): _m.extra["joinOrder"] = 2

# ── 14 ── 교재 105쪽 14번: 39프레임을 515 의 +Z 앞에 같은 높이로 붙여 놓고, 3단블록 4(긴 축 Z, 돌기 위아래)를 39판 열1·4·6·9(= 515 열4·7·9·12)에 꽂는다. 블록마다 아래 돌기 3: z=20 은 515 줄5, z=30·40 은 39판 (링 12)
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 39프레임을 앞에 붙여 놓고 3단블록 4개를 두 판에 걸쳐 꽂는다."
s14.cam = (-0.67, 0.79, False, None, None, None); s14.camSrc = "fit"
p14 = s14.place_next("39프레임", np.eye(3), "홀면 +y 열1·줄1", p13, "홀면 +y 열4·줄5", (0, 0, 10), loose=True)
p14.extra["noGuide"] = True; p14.extra["seated"] = True
_R14 = orient("3단블록", {"돌기면 +z": "위", "홀면 +y": "+X"})
bk14 = [s14.attach("3단블록", _R14, {"p8": (p13, "홀면 +y 열%d·줄5" % (_c + 3)), "p6": (p14, "홀면 +y 열%d·줄1" % _c), "p7": (p14, "홀면 +y 열%d·줄2" % _c)}, dir=[0, 1, 0]) for _c in (1, 4, 6, 9)]
for _b in bk14:
    _b.extra["joinOrder"] = 2
    _b.extra["skipMates"] = ["3단블록.p4"]   # 15번: 가운데 윗돌기도 꽂히지만 책은 양끝 2개만 그린다

# ── 15 ── 교재 106쪽 15번: 39프레임을 블록 4개의 양끝 윗돌기에 덮는다(링 8). 아래 39판보다 한 줄(10mm) 뒤(-Z)
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 3단블록 4개 위에 39프레임을 덮는다."
s15.cam = (-0.62, 0.94, False, None, None, None); s15.camSrc = "fit"
p15 = s15.recv("39프레임", np.eye(3), {"홀면 -y 열%d·줄%d" % (_c, _r): (_b, _p) for _b, _c in zip(bk14, (1, 4, 6, 9)) for _r, _p in ((1, "p5"), (3, "p3"))}, faceFromHole=True, hover=mv.plate_hover())
p15.extra["joinOrder"] = 3

# ── 16 ── 교재 106쪽 16번(새 창고 3): 3단블록 2(긴 축 X, 돌기 ±Z) 각각의 앞뒤 끝 돌기 2개에 90도 프레임을 끼운다(두 벌 모두 세로 팔이 -X·위, 거울 아님, 링 8). 블록은 책에 화살표 없는 바탕
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 3단블록 2개의 앞뒤에 90도 프레임을 끼운다(똑같이 두 벌)."
s16.cam = (0.70, 1.00, False, None, None, None); s16.camSrc = "eye"
_R16 = orient("3단블록", {"돌기면 +z": "+Z", "홀면 +y": "위"})
k16a = s16.place("3단블록", _R16, (0, partlib.get("3단블록")["size"][1] / 2, 0))
k16b = s16.place_next("3단블록", _R16, "h1", k16a, "h1", (70, 0, 0))   # 둘째 벌은 책처럼 오른쪽에 떨어뜨려
_L16 = obb.align_R({(1, 0, 0): (1, 0, 0), (0, 0, 1): (0, 1, 0)})   # 판 x→+X(가로 팔), z→+Y(세로 팔), 두께→Z
for _k in (k16a, k16b):
    _k.extra["skipMates"] = ["3단블록.p4", "3단블록.p6"]   # 가운데 돌기도 꽂히지만 책은 양끝만
    for _pa, _pb in (("p5", "p3"), ("p8", "p7")):
        _f = s16.recv("90도 프레임", _L16, {"h1": (_k, _pa), "h5": (_k, _pb)}, faceFromHole=True)
        _f.extra["joinOrder"] = 2

# ── 17 ── 교재 106쪽 17번(새 창고 3): 315프레임(긴 축 X) 2·14번째 줄의 줄1·줄3 에 리벳 4, 16번의 두 벌(3단블록+90도 프레임 2)을 긴 축 Z(폭 방향)로 돌려 리벳에 꽂고(블록 끝 구멍 h1·h3), 가운데 구멍에 12볼트 2·판 밑 너트 2. 세로 팔은 둘 다 -Z(책에서 먼 쪽)
s17 = SKEL[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 315프레임에 리벳 4개를 꽂고 16번의 두 벌을 올린 뒤 12볼트 2개와 너트 2개로 조인다."
s17.cam = (0.77, 0.83, False, None, None, None); s17.camSrc = "fit"
_y315 = partlib.get("315프레임")["size"][1] / 2
p17 = s17.place_next("315프레임", np.eye(3), "홀면 +y 열8·줄2", s16.parts[0], "h2", (0, -2 * _y315 - s16.parts[0].p[1], 0))   # 작업대 바닥판: 16번 블록·프레임보다 아래에 둔다(처음부터 끼워진 채 시작하지 않게, 바닥 올림은 floor_lift_all)
p17.extra["noGuide"] = True; p17.extra["seated"] = True   # 책 17번에 판 화살표 없음(작업대 바탕)
rv17 = mv.rivets(s17, p17, [(2, 1), (2, 3), (14, 1), (14, 3)])
_Q = np.array([[0.0, 0, -1], [0, 1, 0], [1, 0, 0]])   # 16번 자세에서 Y 축 -90°: 블록 긴 축 X → +Z, 세로 팔(-X 끝) → -Z
for _col, _ids, _rv in ((2, (0, 2, 3), rv17[0]), (14, (1, 4, 5), rv17[2])):
    _g = [s16.parts[i] for i in _ids]; _blk = _g[0]
    _t = copy.copy(_blk); _t.p, _t.R = _Q @ _blk.p, _Q @ _blk.R
    _h = _t.hole("h1")
    _sh = _rv.p + _rv.peg("p2")["dir"] * _h["len"] / 2 - _h["pos"]   # recv 의 리벳 규칙: 받는 쪽 면이 리벳 몸통 가운데에 닿는다
    s17.move_made(A.group("17번 %d" % _col, _g), _Q, pivot=np.zeros(3), shift=_sh, hover=mv.plate_hover(), group="블록 %d" % _col, recv=(_blk,))
    for _q in _g: _q.extra["settleOrder"] = 2
    _m = join_marks(_blk, rv17)
    if _m: s17.kw["moveMade"]["%d:%d" % (_blk.step.index, _blk.step.parts.index(_blk))]["marks"] = _m
for _col, _blk in ((2, s16.parts[0]), (14, s16.parts[1])):
    _bo = s17.attach("12볼트", np.eye(3), {"p1": (_blk, "h2")}, hostPose=True, joinOrder=3)
    _bo.extra["pegDepth"] = _bo.conn["pegs"][0]["len"]   # 나사 길이(연결점, 2번 8볼트와 같게)
    s17.attach("너트", np.eye(3), {"p1": (p17, "홀면 -y 열%d·줄2" % _col)}, joinOrder=3)

# ── 18 ── 교재 106쪽 18번: 둘째 315프레임을 아래에 놓고 4·12번째 줄 줄1·줄3 에 리벳 4, 17번 묶음을 '17 돌리기'(Y 축 180°)로 돌려 위에서 덮는다(링 4)
s18 = SKEL[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] 둘째 315프레임에 리벳 4개를 꽂고 17번 묶음을 돌려 덮는다."
s18.kw["bookMark"] = {"type": "rotate", "label": "17 돌리기"}
s18.cam = (-0.64, 0.83, False, None, None, None); s18.camSrc = "eye"
p18 = s18.place_next("315프레임", np.eye(3), "홀면 +y 열8·줄2", p17, "홀면 +y 열8·줄2", (0, -4 * _y315, 0))   # 새 바탕판: 17번 묶음(판 밑 너트 포함) 아래에 둔다
p18.extra["noGuide"] = True; p18.extra["seated"] = True   # 책 18번에 아래 판 화살표 없음(바탕)
rv18 = mv.rivets(s18, p18, [(4, 1), (4, 3), (12, 1), (12, 3)])
_Q2 = np.diag([-1.0, 1, -1])
_g18 = s17.parts + s16.parts   # 17번의 판·리벳·볼트·너트 + 16번 두 벌
_t = copy.copy(p17); _t.p, _t.R = _Q2 @ p17.p, _Q2 @ p17.R
_h = _t.hole(faces.resolve_item(partlib.get("315프레임"), "홀면 -y 열12·줄3")[0])   # 돌리면 원래 12열 줄3 이 새 판 4열 줄1 자리
_sh = rv18[0].p + rv18[0].peg("p2")["dir"] * _h["len"] / 2 - _h["pos"]   # recv 의 리벳 규칙(위)
s18.move_made(A.group("17번 묶음", _g18), _Q2, pivot=np.zeros(3), shift=_sh, hover=mv.plate_hover(), group="17번 묶음", recv=(p17,))
for _q in _g18: _q.extra["settleOrder"] = 2
_m = join_marks(p17, rv18)
if _m: s18.kw["moveMade"]["%d:%d" % (p17.step.index, p17.step.parts.index(p17))]["marks"] = _m

# ── 19 ── 교재 106쪽 19번 "15+18"(새 부품 없음): 창고 3 의 두 겹 판 묶음(16~18번)을 창고 2 로 불러와 DC모터 2개의 윗돌기 4개에 덮는다(링 4 = 모터마다 2). 자리 = 아래 315프레임 1번째 구멍(가운데 줄) ← 왼쪽 모터 p3
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 두 겹 판 묶음을 DC모터 2개의 윗돌기에 덮는다."
s19.kw["madeNoPart"] = True
s19.cam = (-0.60, 0.85, False, None, None, None); s19.camSrc = "eye"
_g19 = s18.parts + s17.parts + s16.parts
for _q in _g19: _q.extra["settleOrder"] = 2   # 옮기는 묶음은 한 덩어리로 내려온다(18번의 아래 판·리벳은 새 부품이라 18번 재생에는 영향 없음)
_sh19 = -merge_shift(m13L, "p3", p18, faces.resolve_item(partlib.get("315프레임"), "홀면 -y 열1·줄2")[0])
s19.move_made(A.group("18번 묶음", _g19), np.eye(3), pivot=np.zeros(3), shift=_sh19, hover=mv.plate_hover(), group="18번 묶음", recv=(p18,))
_m = join_marks(p18, [m13L, m13R])
if _m: s19.kw["moveMade"]["%d:%d" % (p18.step.index, p18.step.parts.index(p18))]["marks"] = _m

# ── 20 ── 교재 106쪽 20번: "19 뒤집기"(X 축 90° — 윗면 +Y → 앞 +Z, 모터 빨간 십자 면 -Z → 위) 후 흰 59프레임 2장(긴 축 Z, 폭 5구멍)을 양끝에 덮는다. 판마다 모터 돌기 2(5번째 줄) + 3단블록 끝 돌기 1(8번째 줄 가운데) = 링 3, 앞으로 2칸 나온다
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] 뒤집은 뒤 흰 59프레임 2장을 모터 돌기 2개와 블록 끝 돌기 1개에 덮는다."
s20.kw["bookMark"] = {"type": "flip", "label": "19 뒤집기"}
s20.cam = (-0.55, 0.80, False, None, None, None); s20.camSrc = "eye"
_F20 = np.array([[1.0, 0, 0], [0, 0, -1], [0, 1, 0]])   # X 축 +90°
_g20 = [q for _s in (s13, s14, s15, s16, s17, s18) for q in _s.parts]
_low20 = min((_F20 @ q.p)[1] - (np.abs(_F20 @ q.R) @ np.array(partlib.get(q.n)["size"], float))[1] / 2 for q in _g20)   # 뒤집은 뒤 가장 낮은 점을 바닥(y=0)에
s20.move_made(A.group("19번 묶음", _g20), _F20, pivot=np.zeros(3), shift=(0, -_low20, 0), noGuide=True, hover=0.01, group="19번 묶음")
_R59 = obb.align_R({(1, 0, 0): (0, 0, 1), (0, 1, 0): (0, 1, 0)})   # 판 긴 축 → +Z, 줄1 → +X
for _m, _k, _near, _far in ((m13L, s16.parts[1], 5, 1), (m13R, s16.parts[0], 1, 5)):   # 왼쪽(-X)·오른쪽(+X): 모터 p1 = 바깥, p2 = 안쪽
    s20.recv("59프레임", _R59, {"홀면 -y 열5·줄%d" % _near: (_m, "p1"), "홀면 -y 열5·줄%d" % _far: (_m, "p2"), "홀면 -y 열8·줄3": (_k, "p1")}, faceFromHole=True, hostPose=True, hover=mv.plate_hover())

# ── 21 ── 교재 107쪽 21번 "모터 축에 조립": 59프레임 안쪽(왼판 열5·줄2, 오른판 열5·줄4 — 바로 아래가 DC모터 빨간 십자) 위에 큰기어를 눕히고 T축(머리 위)을 기어 h3 → 판 구멍 → 모터 십자에 꽂는다(기어마다 링 2)
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 21] 큰기어를 판 위에 놓고 T축을 꽂아 모터 축에 조립한다."
s21.cam = (-0.55, 0.80, False, None, None, None); s21.camSrc = "eye"
_RT = np.diag([1.0, -1, -1])   # T축 머리(-y)가 위, 십자 끝이 아래
for _f, _row in ((s20.parts[0], 2), (s20.parts[1], 4)):
    _g = s21.place_rest("큰기어", np.eye(3), "h3", _f, "홀면 +y 열5·줄%d" % _row, (0, 1, 0), hostPose=True)
    _g.extra.update({"dir": [0, 1, 0], "joinOrder": 2})   # 기어 안내는 T축 돌기가 h3·판 구멍을 지나는 맞물림에서 나온다
    s21.attach("T축", _RT, {"p1": (_g, "h3")}, dir=[0, 1, 0], joinOrder=3)

# ── 22 ── 교재 107쪽 22번 "21 돌리기"(부품은 그대로, 보는 방향만 돌림): 판마다 긴 축을 큰기어 중심에서 뒤(-Z) 3칸 구멍에 위에서 꽂고, 판 아래에서 부시(좁은 쪽이 판), 위에서 작은기어 2개. 큰기어와 맞물림
s22 = SKEL[21]; s22.kw.pop("noPart", None)
s22.note = "[교재 22] 판에 긴 축을 꽂고 아래에서 부시로 잡은 뒤 작은기어를 2개씩 겹쳐 끼운다."
s22.kw["bookMark"] = {"type": "rotate", "label": "21 돌리기"}
s22.cam = (-2.38, 0.90, False, None, None, None); s22.camSrc = "fit"
_bot22 = lambda f: float(f.p[1]) - partlib.get(f.n)["size"][1] / 2   # 판 아랫면 높이
for _f, _row, _big in ((s20.parts[0], 2, s21.parts[0]), (s20.parts[1], 4, s21.parts[2])):
    _hp = _f.hole(faces.resolve_item(partlib.get("59프레임"), "홀면 +y 열2·줄%d" % _row)[0])["pos"]
    _Rg, _deg = mv.mesh_gear(np.eye(3), (_hp[0], _big.p[1], _hp[2]), _big.R, _big.p)   # 큰기어 이끝-골 엇갈림(5_부품사전 기어)
    _ax = s22.attach("축", euler_to_R([0, _deg, 0]) @ _RT, {"p1": (_f, "홀면 +y 열2·줄%d" % _row)}, dir=[0, 1, 0], joinOrder=1, hostPose=True)
    mv.slide_end(_ax, (0, -1, 0), -(_bot22(_f) - partlib.get("부시")["size"][1]))   # 축 아래 끝 = 부시 바깥 면(G21)
    _top = float(_f.p[1]) + partlib.get(_f.n)["size"][1] / 2   # 화살표 끝 = 판 윗면 구멍(책 22번 링), 화살표 시작 = 떠 있는 축 아래 끝(G12)
    _ax.extra["marks"] = [[round(float(_ax.p[0]), 2), round(_top, 2), round(float(_ax.p[2]), 2)]]
    _ax.extra["pegDepth"] = round(_top - (float(_ax.p[1]) - partlib.get("축")["size"][1] / 2), 2)
    mv.on_shaft(s22, "부시", _ax, "-y", against=_f, joinOrder=2)
    _g1 = mv.on_shaft(s22, "작은기어", _ax, "+y", R=_Rg, against=_f, joinOrder=3)
    mv.on_shaft(s22, "작은기어", _ax, "+y", R=_Rg, against=_g1, joinOrder=4)

# ── 23 ── 교재 107쪽 23번: 2단블록 4개를 판 안쪽 줄 구멍(앞 1번째·뒤 9번째 열)에 세워 끼운다. 앞 것은 세로축 둘레 45° 돌려 끼운다(좌우 거울: +X 옆 돌기 (1,0,-1), -X 옆 돌기 (1,0,1)), 뒤 것은 옆 돌기 ±Z(책 "조립 모양 주의")
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 2단블록 4개를 판에 세워 끼운다. 앞쪽 2개는 45° 비스듬히(좌우 거울), 뒤쪽 2개는 옆 돌기가 앞뒤를 향하게 끼운다."
s23.cam = (-2.80, 0.75, False, [(sx * 90, y, z) for sx in (-1, 1) for y, z in ((80, -40), (80, 75), (170, 20))], None, None); s23.camSrc = "fit"   # 처음 화면 잘림 방지(focus)
_RBx = obb.align_R({(1, 0, 0): (0, 1, 0), (0, 0, 1): (1, 0, 0)})   # 긴 축 세움, 옆 돌기 ±X(앞 블록은 여기서 세로축 ±45°)
_RBz = obb.align_R({(1, 0, 0): (0, 1, 0), (0, 0, 1): (0, 0, 1)})   # 긴 축 세움, 옆 돌기 ±Z
for _f, _row, _yaw in ((s20.parts[0], 1, -45.0), (s20.parts[1], 5, 45.0)):   # parts[0] = -X 판, parts[1] = +X 판
    for _col, _R in ((1, euler_to_R([0, _yaw, 0]) @ _RBx), (9, _RBz)):
        mv.pegs_into(s23, "2단블록", _R, _f, [(_col, _row)], pegs=["p2"], hole_face="+y", hostPose=True)

# ── 24 ── 교재 107쪽 24번(새 창고 3): 검정 29프레임 2장(긴 축 Z, 폭 2줄), 장마다 양 끝에 2단블록(긴 축 = 프레임 폭)의 옆 돌기 2개를 끝 구멍 2개에 꽂는다(링 8)
s24 = SKEL[23]; s24.kw.pop("noPart", None)
s24.note = "[교재 24] 29프레임 2장의 양 끝에 2단블록을 1개씩 끼운다."
s24.cam = (-2.45, 0.76, False, [(sx * 90, y, sz * 55) for sx in (-1, 1) for y in (0, 60) for sz in (-1, 1)], None, None); s24.camSrc = "fit"
_RF24 = obb.align_R({(1, 0, 0): (0, 0, 1), (0, 1, 0): (0, 1, 0)})
_RB24 = obb.align_R({(1, 0, 0): (1, 0, 0), (0, 0, 1): (0, 1, 0)})   # 긴 축 X, 옆 돌기 위아래
_fa = s24.place("29프레임", _RF24, (30, partlib.get("29프레임")["size"][1] / 2, 0))
_fb = s24.place_next("29프레임", _RF24, "h1", _fa, "h1", (-60, 0, 0))
for _f in (_fa, _fb):
    _f.extra.update({"noGuide": True, "seated": True})   # 책 24번에 프레임 화살표 없음(바탕)
    for _holes in (["h1", "h2"], ["h17", "h18"]):
        mv.pegs_into(s24, "2단블록", _RB24, _f, _holes, pegs=["p5", "p6"], hole_face="+y")

# ── 25 ── 교재 107쪽 25번(새 부품 없음): 창고 3 의 24번 두 벌을 창고 2 로 불러와 벽 2장으로 세워(긴 축 Z 그대로, Z축 90° — 블록이 안쪽) 59프레임 바깥 끝 줄의 1·9번째 열에 블록 끝 돌기를 꽂는다(링 4 = 판마다 2)
s25 = SKEL[24]; s25.kw.pop("noPart", None)
s25.note = "[교재 25] 프레임과 블록 묶음 2개를 세워 판 바깥쪽 끝 구멍에 블록 끝 돌기를 꽂는다."
s25.kw["madeNoPart"] = True
s25.cam = (-2.45, 0.95, False, [(sx * 100, y, z) for sx in (-1, 1) for y, z in ((10, -40), (125, -30), (125, 75))], None, None); s25.camSrc = "eye"   # 책처럼 두 벽 면이 다 보이는 시점
for _ids, _f, _row, _deg, _peg, _name in (((1, 4, 5), s20.parts[0], 5, -90, "p1", "24번 왼쪽 벽"), ((0, 2, 3), s20.parts[1], 1, 90, "p2", "24번 오른쪽 벽")):
    _g = [s24.parts[i] for i in _ids]
    _Rw = euler_to_R([0, 0, _deg])
    _q = copy.copy(_g[1]); _q.p, _q.R = _Rw @ _q.p, _Rw @ _q.R   # 세운 뒤 자세의 아래 블록(-z) 끝 돌기 → 판 1열 구멍
    _sh = merge_shift(_q, _peg, _f, faces.resolve_item(partlib.get("59프레임"), "홀면 +y 열1·줄%d" % _row)[0])
    s25.move_made(A.group(_name, _g), _Rw, pivot=np.zeros(3), shift=_sh, hover=mv.plate_hover(), group=_name)
    for _b in _g[1:]:
        s25.kw["moveMade"]["%d:%d" % (s24.index, s24.parts.index(_b))]["marks"] = join_marks(_b, [_f])

# ── 26 ── 교재 107쪽 26번(새 창고 3): 흰 59프레임(긴 축 Z, 폭 5)과 검정 35프레임(긴 5칸 X, +Z 끝에 이어 붙음)의 -X 가장자리 줄에 리벳 4, 검정 713(긴 축 Z, 폭 7)을 그 줄에 한 줄 겹쳐 덮고 8볼트·너트로 조인다. 713 은 +Z 끝 한 칸(13번째)이 비어 있다(29번 벽 블록 = 713 1·9번째 칸)
s26 = SKEL[25]; s26.kw.pop("noPart", None)
s26.kw["hideMade"] = {str(j): "다른 창고 조립품" for j in range(1, 26)}   # 새 작업대: 같은 원점의 다른 창고 부품을 결합·장애물로 읽지 않게
s26.note = "[교재 26] 59프레임과 35프레임에 리벳 4개를 꽂고 713프레임을 한 줄 겹쳐 올린 뒤 8볼트와 너트로 조인다."
s26.cam = (0.93, 0.80, False, None, None, None); s26.camSrc = "fit"
p59_26 = s26.place("59프레임", _R59, (0, partlib.get("59프레임")["size"][1] / 2, 0))
p35_26 = s26.place_next("35프레임", np.eye(3), "h8", p59_26, "h23", (0, 0, 60))   # 35 는 59 의 +Z 끝에 이어 놓는다(5칸이 X)
for _f in (p59_26, p35_26):
    _f.extra.update({"noGuide": True, "seated": True})   # 책 26번에 아래 두 판 화살표 없음(바탕)
rv26 = mv.rivets(s26, p35_26, [(1, 1), (1, 3)]) + mv.rivets(s26, p59_26, [(1, 5), (9, 5)])
p713L = mv.plate_on_rivets(s26, "713프레임", _R59, rv26, [(10, 1), (12, 1), (1, 1), (9, 1)])
_v26 = s26.attach("8볼트", np.eye(3), {"p1": (p713L, "홀면 +y 열5·줄1")}, joinOrder=3)
_v26.extra["pegDepth"] = _v26.conn["pegs"][0]["len"]
s26.attach("너트", np.eye(3), {"p1": (p59_26, "홀면 -y 열5·줄5")}, joinOrder=3)

# ── 27 ── 교재 108쪽 27번: 둘째 713(긴 축 Z)을 +X 쪽에 거울 자리로 — 59 줄1(+X) 1·9번째, 35 5번째 칸 1·3줄에 리벳 4, 713 안쪽 줄(줄7)을 덮고 8볼트·너트
s27 = SKEL[26]; s27.kw.pop("noPart", None)
s27.kw["hideMade"] = {str(j): "다른 창고 조립품" for j in range(1, 26)}
s27.note = "[교재 27] 반대쪽에 리벳 4개를 꽂고 둘째 713프레임을 올린 뒤 8볼트와 너트로 조인다."
s27.cam = (-0.42, 0.69, False, None, None, None); s27.camSrc = "fit"
rv27 = mv.rivets(s27, p35_26, [(5, 1), (5, 3)]) + mv.rivets(s27, p59_26, [(1, 1), (9, 1)])
p713R = mv.plate_on_rivets(s27, "713프레임", _R59, rv27, [(10, 7), (12, 7), (1, 7), (9, 7)])
_v27 = s27.attach("8볼트", np.eye(3), {"p1": (p713R, "홀면 +y 열5·줄7")}, joinOrder=3)
_v27.extra["pegDepth"] = _v27.conn["pegs"][0]["len"]
s27.attach("너트", np.eye(3), {"p1": (p59_26, "홀면 -y 열5·줄1")}, joinOrder=3)

# ── 28 ── 교재 108쪽 28번: 두 713 사이로 드러난 35프레임 위에 90도 프레임(ㄱ자 모서리 +X·-Z, 팔 끝 -X 와 +Z)을 리벳 3개로
s28 = SKEL[27]; s28.kw.pop("noPart", None)
s28.kw["hideMade"] = {str(j): "다른 창고 조립품" for j in range(1, 26)}
s28.note = "[교재 28] 두 판 사이 35프레임에 리벳 3개를 꽂고 90도 프레임을 끼운다."
s28.cam = (-0.26, 0.83, False, None, None, None); s28.camSrc = "fit"
rv28 = mv.rivets(s28, p35_26, [(2, 1), (4, 1), (4, 3)])
mv.plate_on_rivets(s28, "90도 프레임", _R59, rv28, ["h3", "h1", "h5"])

# ── 29 ── 교재 108쪽 29번 "25+28"(새 부품 없음): 창고 3 의 26~28번 묶음(713 두 장)을 창고 2 로 불러와 블록 윗돌기 8개(2단블록 4 + 벽 블록 4)와 긴 축 2개 위에 덮는다(링 10). 자리 = 벽 블록 윗돌기 ← +X 713 끝 구멍 h1
s29 = SKEL[28]; s29.kw.pop("noPart", None)
s29.note = "[교재 29] 판 묶음을 블록 윗돌기와 축 위에 덮는다."
s29.kw["madeNoPart"] = True
s29.cam = (-2.25, 0.83, False, None, None, None); s29.camSrc = "fit"
_g29 = s26.parts + s27.parts + s28.parts
for _q in _g29: _q.extra["settleOrder"] = 2
_sh29 = -merge_shift(s24.parts[2], "p1", p713R, "h1")
s29.move_made(A.group("28번 묶음", _g29), np.eye(3), pivot=np.zeros(3), shift=_sh29, hover=mv.plate_hover(), group="28번 묶음", recv=(p713L, p713R))
for _p, _hosts in ((p713L, [s24.parts[4], s24.parts[5], s23.parts[0], s23.parts[1], s22.parts[0]]), (p713R, [s24.parts[2], s24.parts[3], s23.parts[2], s23.parts[3], s22.parts[4]])):
    _m = join_marks(_p, _hosts)
    if _m: s29.kw["moveMade"]["%d:%d" % (_p.step.index, _p.step.parts.index(_p))]["marks"] = _m

# ── 30 ── 교재 108쪽 30번: 713 위로 올라온 긴 축 2개에 부시를 1개씩 위에서 끼운다(좁은 쪽이 판)
s30 = SKEL[29]; s30.kw.pop("noPart", None)
s30.note = "[교재 30] 판 위로 올라온 긴 축 2개에 부시를 끼운다."
s30.cam = (-0.64, 0.83, False, None, None, None); s30.camSrc = "fit"
bu30 = [mv.on_shaft(s30, "부시", _ax, "+y", against=_pl, hostPose=True) for _ax, _pl in ((s22.parts[0], p713L), (s22.parts[4], p713R))]

# ── 31 ── 교재 108쪽 31번: 두 713 의 안쪽 가장자리 줄(흰 판 쪽) 6·8번째 칸 윗면에 리벳 2개씩 꽂는다(링 4)
s31 = SKEL[30]; s31.kw.pop("noPart", None)
s31.note = "[교재 31] 두 713프레임 안쪽 가장자리에 리벳을 2개씩 꽂는다."
s31.cam = (-0.59, 0.86, False, None, None, None); s31.camSrc = "fit"
rv31 = mv.rivets(s31, p713L, [(6, 1), (8, 1)], hostPose=True) + mv.rivets(s31, p713R, [(6, 7), (8, 7)], hostPose=True)

# ── 32 ── 교재 108쪽 32번: 부시 위 긴 축 2개에 중간바퀴를 위에서 끼운다(바퀴살 면이 위 = 바깥, 링 2)
s32 = SKEL[31]; s32.kw.pop("noPart", None)
s32.note = "[교재 32] 긴 축 2개에 중간바퀴를 끼운다."
s32.cam = (-0.66, 0.72, False, None, None, None); s32.camSrc = "fit"
for _ax, _bu in ((s22.parts[0], bu30[0]), (s22.parts[4], bu30[1])):
    mv.on_shaft(s32, "중간바퀴", _ax, "+y", R=np.eye(3), against=_bu, hostPose=True)

# ── 33 ── 교재 109쪽 33번 "32 뒤집기"(F8): 32번 묶음을 Z축으로 180° 뒤집어(바퀴가 아래, 713 이 아래쪽 판) 713 +Z 끝 줄(13번째 칸) 안쪽 줄 x=±20 에 리벳 2, 39프레임(긴 축 X)을 덮고 x=±40 에 8볼트·너트 2벌(링 4)
s33 = SKEL[32]; s33.kw.pop("noPart", None)
s33.note = "[교재 33] 뒤집은 뒤 리벳 2개를 꽂고 39프레임을 올려 8볼트와 너트로 조인다."
s33.kw["bookMark"] = {"type": "flip", "label": "32 뒤집기"}
s33.cam = (-0.44, 0.91, False, None, None, None); s33.camSrc = "fit"
_F33 = np.diag([-1.0, -1, 1])   # Z 축 180°(가까운 쪽 +Z 는 그대로)
_g33 = [q for _s in (s13, s14, s15, s16, s17, s18, s20, s21, s22, s23, s24, s26, s27, s28, s30, s31, s32) for q in _s.parts]
_low33 = min((_F33 @ q.p)[1] - (np.abs(_F33 @ q.R) @ np.array(partlib.get(q.n)["size"], float))[1] / 2 for q in _g33)
s33.move_made(A.group("32번 묶음", _g33), _F33, pivot=np.zeros(3), shift=(0, -_low33, 0), noGuide=True, hover=0.01, group="32번 묶음")
rv33 = mv.rivets(s33, p713R, [(13, 7)], face="-y", hostPose=True) + mv.rivets(s33, p713L, [(13, 1)], face="-y", hostPose=True)
p39_33 = mv.plate_on_rivets(s33, "39프레임", np.eye(3), rv33, [(3, 1), (7, 1)], hostPose=True)
for _col, _f, _row in ((1, p713R, 5), (9, p713L, 3)):
    _v33 = s33.attach("8볼트", np.eye(3), {"p1": (p39_33, "홀면 +y 열%d·줄1" % _col)}, joinOrder=3, hostPose=True)
    _v33.extra["pegDepth"] = _v33.conn["pegs"][0]["len"]
    s33.attach("너트", np.eye(3), {"p1": (_f, "홀면 +y 열13·줄%d" % _row)}, joinOrder=3, hostPose=True)

# ── 34 ── 교재 109쪽 34번: 39프레임 앞 줄(줄3, z=120) 아랫면에 리벳 2(x=±20)를 끼우고 515프레임(긴 축 X)을 아래에서 붙인 뒤 x=±40 에 8볼트(위)·너트(515 밑) 2벌(링 4 = 515 줄2)
s34 = SKEL[33]; s34.kw.pop("noPart", None)
s34.note = "[교재 34] 515프레임을 리벳 2개로 39프레임 아래에 붙이고 8볼트와 너트로 조인다."
s34.cam = (-0.47, 1.02, False, None, None, None); s34.camSrc = "fit"
rv34 = mv.rivets(s34, p39_33, [(3, 3), (7, 3)], face="-y", R=np.diag([1.0, -1, -1]), hostPose=True)
p515_34 = mv.plate_on_rivets(s34, "515프레임", np.eye(3), rv34, [(6, 2), (10, 2)], face="+y", hostPose=True)
for _col39, _col515 in ((1, 4), (9, 12)):
    _v34 = s34.attach("8볼트", np.eye(3), {"p1": (p39_33, "홀면 +y 열%d·줄3" % _col39)}, joinOrder=3, hostPose=True)
    _v34.extra["pegDepth"] = _v34.conn["pegs"][0]["len"]
    s34.attach("너트", np.eye(3), {"p1": (p515_34, "홀면 -y 열%d·줄2" % _col515)}, joinOrder=3, hostPose=True)

# ── 35 ── 교재 110쪽 35번(안내 그림, 창고 3): 서보모터 영점 잡기. 메인보드(왼쪽, 윗면 위·OUT 단자 먼 쪽)와 서보모터(오른쪽, 출력축·글자 면 위, 케이블 끝 먼 쪽)를 나란히 보여 준다(3권 서보 영점 장면과 같은 방식)
def _foot(n, R): return np.abs(np.array(R, float)) @ (np.array(partlib.get(n)["size"], float) / 2)   # 부품 상자 반치수(세계 축) — 바닥에 닿게·옆에 나란히 놓는 계산(손 좌표 아님)
s35 = SKEL[34]; s35.kw.pop("noPart", None)
s35.note = "[교재 35] ※ 서보모터 영점 잡기" + chr(10) + "- 케이블의 검정색 선이 화살표 방향에 위치하도록 연결" + chr(10) + "- 메인보드 OUT3에 서보모터를 연결한 다음 전원 켜기" + chr(10) + "- 영점 조절이 끝나면 메인보드와 분리한 다음 조립 진행"
s35.kw["guideOnly"] = True   # 결합 없는 안내 그림
_R_SV35 = np.diag([-1.0, 1.0, -1.0])   # 출력축(+y) 위, 케이블(모델 +z) 먼 쪽(−Z)
SV35 = s35.place("서보모터", _R_SV35, (0, float(_foot("서보모터", _R_SV35)[1]), 0))
_fm35 = _foot("메인보드", np.eye(3))
MB35 = s35.place("메인보드", np.eye(3), (-float(_fm35[0] + _foot("서보모터", _R_SV35)[0]) - 40.0, float(_fm35[1]), 0))   # 서보 왼쪽에 상자 폭 + 간격 40
for _q in (SV35, MB35): _q.extra["loose"] = True   # 아직 아무것에도 끼우지 않음(서보는 36번, 메인보드는 55번에서 다시 가져와 끼운다)
def _cable35():   # 3P 케이블(5_부품사전): 메인보드 OUTPUT 3 에 꽂힌 잭 + 짧은 검정·흰·흰(긴 중간 선 없음). 핀 자리는 메인보드 부품 금색 핀 값
    import cable3 as _c3
    base = np.array(MB35.p, float) + np.array([-13.0, 17.0, -23.5]); r_ = lambda v: [round(float(c), 2) for c in v]
    rows = ((-2.5, 0x111111), (0.0, 0xffffff), (2.5, 0xffffff))
    out = [{"pts": [r_(base + [0, 0, dz]), r_(base + [0, 7, dz])], "closed": False, "r": 1.1, "color": 0x111111} for dz, _c in rows]
    out += [{"pts": [r_(base + [x, y, dz]) for x, y in ((0, 7), (0, 15), (3, 21), (10, 24))], "closed": False, "r": 0.9, "color": c} for dz, c in rows]
    return out + _c3.port_mark(MB35.p, MB35.R, "3", 0xf59e0b)
s35.kw["bands"] = _cable35()
s35.kw["bookMark"] = {"type": "caution", "label": "검정색 선이 화살표 방향 · OUT3에 연결해 전원 켜기 · 영점 조절 후 분리"}
s35.cam = (0.0, 0.45, False, None, None, None); s35.camSrc = "eye"   # ⚠ 카메라: 판이 없어 책에서 읽은 눈 카메라(앞에서 위로 내려다봄)

# ── 36 ── 교재 110쪽 36번: 35번에서 영점 맞춘 서보를 -X 가장자리 줄(x=-70) 판 아래에서 올려 붙인다. 출력축 아래, 돌기 면 위, 긴 축 Z, 케이블 끝 +Z. 초록 2 = 돌기 p4(713 h25, z=90)·p2(515 h1, z=110), 노랑 = 713 h26(z=100) 에 위에서 서보고정볼트 → 서보 s2
s36 = SKEL[35]; s36.kw.pop("noPart", None)
s36.note = "[교재 36] 영점을 맞춘 서보모터를 판 아래에서 올려 돌기 2개를 판 구멍에 끼우고, 위에서 서보고정볼트로 조인다. 케이블은 책 방향(+Z)으로 나간다."
s36.cam = (-0.93, 1.10, False, None, None, None); s36.camSrc = "fit"
_R_SV36 = np.diag([-1.0, -1.0, 1.0])
_sh36 = merge_shift(Part(SV35.n, _R_SV36, SV35.p, s36, {}), "p4", p713R, "h25")
s36.move_made(Group("서보모터", [SV35]), _R_SV36 @ SV35.R.T, pivot=tuple(float(v) for v in SV35.p), shift=tuple(float(v) for v in _sh36), dir=[0, -1, 0], hover=mv.plate_hover(), group="36servo")
s36.kw["moveMade"]["%d:%d" % (s35.index, s35.parts.index(SV35))]["marks"] = join_marks(SV35, [p713R, p515_34])
_bt36 = s36.attach("서보고정볼트", np.eye(3), {"p1": (p713R, "h26")}, dir=[0, 1, 0], joinOrder=2, hostPose=True)
_bt36.extra["pegDepth"] = _bt36.conn["pegs"][0]["len"]

# ── 37 ── 교재 110쪽 37번(새 창고 3): 2단블록 4개를 윗돌기 위로 두 벌(서로 X 거울). 벌마다 받는 블록(긴 축 Z)의 -Z 옆 구멍에 끼우는 블록(긴 축 X)의 끝 돌기 — 벌1은 -X 쪽에서, 벌2는 +X 쪽에서
s37 = SKEL[36]; s37.kw.pop("noPart", None)
s37.note = "[교재 37] 2단블록의 끝 돌기를 다른 2단블록의 옆 구멍에 꽂아 ㄴ자 묶음 2개를 거울 모양으로 만든다."
s37.cam = (-0.96, 0.97, False, None, None, None); s37.camSrc = "eye"
_RA37 = orient("2단블록", {"돌기면 +z": "위", "홀면 +y": "+X"})   # 받는 블록: 긴 축 Z
a37 = s37.place("2단블록", _RA37, (0, 10, 0))
c37 = s37.place_next("2단블록", _RA37, "h1", a37, "h1", (-50, 0, 50))   # 둘째 벌의 받는 블록은 화면 오른쪽(+Z)에 나란히
for _q in (a37, c37): _q.extra.update({"noGuide": True, "seated": True})   # 책 37번: 받는 블록은 화살표 없음(바탕)
b37 = s37.attach("2단블록", _R2, {"p1": (a37, "h1")}, dir=[-1, 0, 0])
d37 = s37.attach("2단블록", _R2, {"p2": (c37, "h1")}, dir=[1, 0, 0])

# ── 38 ── 교재 110쪽 38번: 받는 블록의 +Z 옆 구멍에 긴 축 1개씩(긴 쪽이 벌1은 +X, 벌2는 -X), 축마다 부시 3개(짧은 쪽 2, 긴 쪽 1)
s38 = SKEL[37]; s38.kw.pop("noPart", None)
s38.note = "[교재 38] 묶음 2개의 옆 구멍에 긴 축 2개를 끼우고 부시 6개를 낀다(축마다 짧게 나온 쪽이 긴 쪽보다 하나 많다)."
s38.cam = (-0.96, 0.97, False, None, None, None); s38.camSrc = "eye"
_RAX38 = np.column_stack([(0.0, -1, 0), (1.0, 0, 0), (0, 0, 1)])   # 축 길이(로컬 y) → +X
_bu38 = []
for _f, _s in ((a37, 1.0), (c37, -1.0)):   # _s = 긴 쪽 방향(+X / -X)
    _ax = s38.attach("축", _RAX38, {"p1": (_f, "h2")})
    _ax.extra["seated"] = True   # 책 38번: 축은 이미 끼운 모양(화살표 없음) — dir 을 지우지 않으면 화살표가 중심에서 생긴다(G1b), 안내점은 남긴다
    _ax.extra.pop("dir", None)
    _face = float(_f.p[0]) - _s * partlib.get("2단블록")["size"][2] / 4   # 짧은 쪽 블록 옆면(몸통 폭 10 의 반)
    mv.slide_end(_ax, (-_s, 0, 0), -_s * _face + 3 * partlib.get("부시")["size"][1])   # 짧은 쪽 끝 = 옆면에서 부시 3개 두께(15mm) 밖
    _short, _long = ("-x", "+x") if _s > 0 else ("+x", "-x")
    _g = mv.on_shaft(s38, "부시", _ax, _short, against=_f, joinOrder=1)
    _bu38.append((mv.on_shaft(s38, "부시", _ax, _short, against=_g, joinOrder=2), _g, mv.on_shaft(s38, "부시", _ax, _long, against=_f, joinOrder=1)))

# ── 39 ── 교재 110쪽 39번 "※ 조립 방향 주의"(새 부품 없음): 창고 3 의 37~38번 두 묶음을 Y축 180° 돌려 515 앞 끝 줄(줄5, z=150)에 아랫돌기로 꽂는다. 긴 축의 긴 쪽이 좌우 바깥, ㄴ의 튀어나온 돌기는 바깥 끝의 뒤 줄. 링 = 묶음마다 4
s39 = SKEL[38]; s39.kw.pop("noPart", None)
s39.note = "[교재 39] ※ 조립 방향 주의 — 블록·축 묶음 2개를 판 앞 끝에 아랫돌기로 꽂는다(긴 축의 긴 쪽이 좌우 바깥)."
s39.kw["madeNoPart"] = True
s39.cam = (-0.50, 0.62, False, None, None, None); s39.camSrc = "fit"
_F39 = np.diag([-1.0, 1.0, -1.0])   # Y 축 180°
for _name, _g, _f, _col in (("37~38번 왼쪽 묶음", s37.parts[0:1] + s37.parts[2:3] + s38.parts[:4], a37, 1), ("37~38번 오른쪽 묶음", s37.parts[1:2] + s37.parts[3:4] + s38.parts[4:], c37, 15)):
    _t = Part(_f.n, _F39 @ _f.R, _F39 @ _f.p, s39, {})   # 돌린 뒤 아직 옮기기 전 자세(이동량 계산용)
    _sh = merge_shift(_t, "p6", p515_34, faces.resolve_item(partlib.get("515프레임"), "홀면 +y 열%d·줄5" % _col)[0])
    s39.move_made(A.group(_name, _g), _F39, pivot=np.zeros(3), shift=_sh, dir=[0, 1, 0], hover=mv.plate_hover(), group=_name)
    for _q in _g:
        _m = join_marks(_q, [p515_34])
        if _m: s39.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["marks"] = _m

# ── 40 ── 교재 110쪽 40번: 두 묶음의 윗돌기(앞 줄 z=150, 묶음마다 3개)에 115프레임(긴 축 X)을 덮고(링 6), 115 의 4·8·12번째 구멍에 리벳 3, 19프레임을 리벳에 끼운다(링 3 = 19 의 1·5·9번째)
s40 = SKEL[39]; s40.kw.pop("noPart", None)
s40.note = "[교재 40] 115프레임을 블록 윗돌기에 덮고 리벳 3개를 꽂아 19프레임을 끼운다."
s40.cam = (-0.50, 0.60, False, None, None, None); s40.camSrc = "fit"
p115_40 = s40.recv("115프레임", np.eye(3), {"h1": (a37, "p3"), "h15": (c37, "p3")}, faceFromHole=True, hostPose=True, hover=mv.plate_hover(), joinOrder=1)
rv40 = mv.rivets(s40, p115_40, ["h4", "h8", "h12"])
for _r in rv40: _r.extra["joinOrder"] = 2
mv.plate_on_rivets(s40, "19프레임", np.eye(3), rv40, ["h1", "h5", "h9"], joinOrder=3, faceFromHole=True)

# ── 41 ── 교재 110쪽 41번: 앞 빔(블록 묶음+115+19)의 앞면 블록 구멍에 리벳 2(x=±50)를 꽂고, 215프레임(긴 축 X, 2줄)을 세워 덮는다(링 4 = 215 아래 줄 1·3·13·15번째 ← 블록 돌기 x=±70, 리벳 x=±50)
s41 = SKEL[40]; s41.kw.pop("noPart", None)
s41.note = "[교재 41] 리벳 2개를 앞 옆면에 꽂고 215프레임을 세워 덮는다."
s41.cam = (-0.71, 0.68, False, None, None, None); s41.camSrc = "fit"
_RZ41 = np.array([[1.0, 0, 0], [0, 0, -1], [0, 1, 0]])   # 로컬 +y → +Z (리벳 축·판 두께가 앞을 향함, 판 줄 h16~ 은 아래)
rv41 = [s41.attach("리벳", _RZ41, {"돌기면 -y 1": (_b, _h)}, rivet=True, hostPose=True, joinOrder=1) for _b, _h in ((b37, "h1"), (d37, "h2"))]
p215_41 = s41.recv("215프레임", _RZ41, {"h18": (rv41[0], "p2"), "h28": (rv41[1], "p2"), "h16": (a37, "p2"), "h30": (c37, "p2")}, faceFromHole=True, hostPose=True, hover=mv.plate_hover(), joinOrder=2)

# ── 42 ── 교재 110쪽 42번 "41 뒤집기"(F8): 41번 묶음을 Z축 180° 뒤집어(바퀴가 위, 앞 빔은 그대로 +Z) 아랫면이던 판 위에
s42 = SKEL[41]; s42.kw.pop("noPart", None)
s42.note = "[교재 42] 뒤집은 뒤 리벳 6개를 꽂고 17프레임 2개를 올린다."
s42.kw["bookMark"] = {"type": "flip", "label": "41 뒤집기"}
s42.cam = (-1.00, 0.83, False, None, None, None); s42.camSrc = "fit"
_F42 = np.diag([-1.0, -1, 1])   # Z 축 180°
_g42 = [q for _s in SKEL[12:41] if _s is not s35 for q in _s.parts] + [SV35]
_low42 = min((_F42 @ q.p)[1] - (np.abs(_F42 @ q.R) @ np.array(partlib.get(q.n)["size"], float))[1] / 2 for q in _g42)
s42.move_made(A.group("41번 묶음", _g42), _F42, pivot=np.zeros(3), shift=(0, -_low42, 0), noGuide=True, hover=0.01, group="41번 묶음")

# 17프레임 2장(긴 축 Z, x=±20): 515 판 윗면(뒤집은 뒤) 구멍 z=110·130·150 에 리벳 3개씩 — 책 링 = 17 의 3·5·7번째(카메라 점 7개 PnP 평균 1px 로 바닥 리벳 4점을 되읽음)
_R17 = np.array([[0.0, 0, -1], [0, 1, 0], [1, 0, 0]])   # 로컬 +x → +Z
for _ids in (("h10", "h40", "h70"), ("h6", "h36", "h66")):   # x = -20, +20 (515 자체 홀 이름, z = 110·130·150)
    _rv = [s42.attach("리벳", np.eye(3), {"돌기면 -y 1": (p515_34, _h)}, rivet=True, hostPose=True, joinOrder=1) for _h in _ids]
    s42.recv("17프레임", _R17, {h: (_r, "p2") for h, _r in zip(("h3", "h5", "h7"), _rv)}, faceFromHole=True, hostPose=True, hover=mv.plate_hover(), joinOrder=2)

# ── 43 ── 교재 110쪽 43번: 17프레임 2장의 비어 있는 바퀴 쪽 두 구멍(h1·h2, z=90·100)에 리벳 4개를 꽂고 25프레임(긴 축 X)을 덮는다(링 4 = 25 의 1·5번째 칸 두 줄)
s43 = SKEL[42]; s43.kw.pop("noPart", None)
s43.note = "[교재 43] 17프레임 2장의 바퀴 쪽 구멍에 리벳 4개를 꽂고 25프레임을 덮는다."
s43.cam = (-0.78, 0.69, False, None, None, None); s43.camSrc = "fit"
_f17a, _f17b = [q for q in s42.parts if q.n == "17프레임"]   # x = -20, +20
rv43 = mv.rivets(s43, _f17a, ["h1", "h2"], hostPose=True) + mv.rivets(s43, _f17b, ["h1", "h2"], hostPose=True)
mv.plate_on_rivets(s43, "25프레임", np.eye(3), rv43, ["h1", "h2", "h9", "h10"], faceFromHole=True, hostPose=True)

# ── 44 ── 교재 110쪽 44번(새 창고 3): 3단블록 2(긴 축 Z, 돌기 위아래·끝)를 60mm 벌려 두고 37프레임(긴 축 X, 폭 3)을 덮는다(링 4 = 블록마다 양끝 윗돌기 2, 가운데 돌기는 책에 링 없음)
s44 = SKEL[43]; s44.kw.pop("noPart", None)
s44.note = "[교재 44] 3단블록 2개를 벌려 놓고 37프레임을 덮는다."
s44.cam = (-0.61, 0.73, False, None, None, None); s44.camSrc = "fit"
_R44 = orient("3단블록", {"돌기면 +z": "위", "홀면 +y": "+X"})   # 로컬 x → +Z (긴 축 앞뒤), 로컬 z → 위
a44 = s44.place("3단블록", _R44, (0, 10, 0))
c44 = s44.place_next("3단블록", _R44, "h1", a44, "h1", (60, 0, 0))
for _q in (a44, c44): _q.extra.update({"noGuide": True, "seated": True, "skipMates": ["3단블록.p4"]})   # 블록은 책에 화살표 없는 바탕, 가운데 돌기는 링 없음
s44.recv("37프레임", np.eye(3), {"h1": (a44, "p5"), "h3": (a44, "p3"), "h19": (c44, "p5"), "h21": (c44, "p3")}, faceFromHole=True, hover=mv.plate_hover(), joinOrder=2)

# ── 45 ── 교재 111쪽 45번(새 부품 없음): 창고 3 의 44번 묶음(3단블록 2 + 37프레임)을 창고 2 로 불러와 판 바닥에 아랫돌기로 꽂는다(자세 그대로). 링 4 = 블록마다 끝 아랫돌기 2 → x=±30, z=90(713)·110(515). 블록이 25프레임 양옆에 선다. 책의 분홍 "5칸" 괄호는 앞 번호(1·20번)처럼 화면에 따로 넣지 않는다
s45 = SKEL[44]; s45.kw.pop("noPart", None)
s45.note = "[교재 45] 블록과 37프레임 묶음을 판에 꽂는다."
s45.kw["madeNoPart"] = True
s45.cam = (-0.43, 0.74, False, None, None, None); s45.camSrc = "fit"
_sh45 = merge_shift(a44, "p7", p515_34, "h11")   # h11 = x=-30, z=110
s45.move_made(A.group("44번 묶음", s44.parts), np.eye(3), pivot=np.zeros(3), shift=_sh45, hover=mv.plate_hover(), group="44번 묶음", recv=(p515_34, p713L, p713R))
for _b, _f in ((a44, p713L), (c44, p713R)):
    s45.kw["moveMade"]["%d:%d" % (s44.index, s44.parts.index(_b))]["marks"] = join_marks(_b, [p515_34, _f])

# ── 46 ── 교재 111쪽 46번(새 창고 3): 315프레임(긴 축 X, 3줄)의 +X 끝에 리벳 4(9열·15열의 줄1·줄3)를 꽂고 37프레임(3×7)을 덮는다(링 4 = 37 네 귀퉁이, 9~15열·끝과 일치)
s46 = SKEL[45]; s46.kw.pop("noPart", None)
s46.note = "[교재 46] 315프레임 끝에 리벳 4개를 꽂고 37프레임을 덮는다."
s46.cam = (-0.46, 0.61, False, None, None, None); s46.camSrc = "fit"
p315_46 = s46.place("315프레임", np.eye(3), (0, float(partlib.get("315프레임")["size"][1]) / 2, 0))
p315_46.extra.update({"noGuide": True, "seated": True})   # 책 46번: 바탕판
mv.rivet_join(s46, p315_46, [(9, 1), (9, 3), (15, 1), (15, 3)], "37프레임", np.eye(3), [(1, 1), (1, 3), (7, 1), (7, 3)], faceFromHole=True)

# ── 47 ── 교재 111쪽 47번(새 창고 4): 아래 25프레임(긴 축 X) 양끝 줄에 2단블록 2(긴 축 Z=폭, 윗돌기 위아래·끝 돌기 ±Z)가 이미 앉아 있고(책에 화살표 없는 바탕), 위 25프레임을 블록 윗돌기 4개에, 15프레임(세움)의 양끝 구멍을 블록 −Z 끝 돌기 2개에 끼운다(링 6, 블록 간격 40mm)
s47 = SKEL[46]; s47.kw.pop("noPart", None)
s47.note = "[교재 47] 블록 위에 25프레임을 덮고 블록 옆 돌기에 15프레임을 끼운다."
s47.cam = (-1.03, 0.86, False, None, None, None); s47.camSrc = "fit"
_R47 = orient("2단블록", {"돌기면 +z": "위", "홀면 +y": "+X"})   # 로컬 x → +Z(끝 돌기), 로컬 z → 위
f47 = s47.place("25프레임", np.eye(3), (0, partlib.get("25프레임")["size"][1] / 2, 0))
f47.extra.update({"noGuide": True, "seated": True})
b47 = [s47.attach("2단블록", _R47, {"p6": (f47, _h), "p5": (f47, _g)}, hover=0.01) for _h, _g in (("h1", "h2"), ("h9", "h10"))]
for _b in b47: _b.extra.update({"noGuide": True, "seated": True, "joinOrder": 1})
s47.recv("25프레임", np.eye(3), {"h1": (b47[0], "p3"), "h2": (b47[0], "p4"), "h9": (b47[1], "p3"), "h10": (b47[1], "p4")}, faceFromHole=True, hover=2 * mv.plate_hover(), joinOrder=2)
_R15_47 = np.array([[1.0, 0, 0], [0, 0, -1], [0, 1, 0]])   # 로컬 +y(구멍 축) → +Z, 긴 축 X
s47.recv("15프레임", _R15_47, {"h1": (b47[0], "p2"), "h5": (b47[1], "p2")}, faceFromHole=True, joinOrder=2)

# ── 48 ── 교재 111쪽 48번(새 부품 없음): 창고 4 의 47번 묶음을 창고 3 으로 불러와 X 축 +90° 돌려(15프레임이 위, 25프레임 면이 앞뒤) 아래쪽 블록 끝 돌기 2개를 46번 37프레임 가운데 줄 2열(h5)·6열(h17)에 꽂는다(링 2)
s48 = SKEL[47]; s48.kw.pop("noPart", None)
s48.note = "[교재 48] 47번 묶음을 돌려 판에 꽂는다."
s48.kw["madeNoPart"] = True
s48.cam = (-0.41, 0.68, False, None, None, None); s48.camSrc = "fit"
p37_46 = next(q for q in s46.parts if q.n == "37프레임")
_R48 = Rx(90.0)   # -Z(15프레임) → +Y, +Z(끝 돌기 p1) → -Y
_t = copy.copy(b47[0]); _t.p, _t.R = _R48 @ b47[0].p, _R48 @ b47[0].R
_sh48 = merge_shift(_t, "p1", p37_46, "h5")
s48.move_made(A.group("47번 묶음", s47.parts), _R48, pivot=np.zeros(3), shift=_sh48, hover=mv.plate_hover(), group="47번 묶음", recv=(p37_46,))
for _b in b47:
    s48.kw["moveMade"]["%d:%d" % (s47.index, s47.parts.index(_b))]["marks"] = join_marks(_b, [p37_46])

# ── 49 ── 교재 111쪽 49번(새 부품 없음, 큰 분홍 화살표): 창고 3 의 46~48번 묶음을 창고 2 로 불러와 315프레임 빈 끝이 바퀴 쪽(−Z)을 향하게 긴 축 Z 로 돌려, +Z 쪽에서 17프레임 2장 사이·25/37프레임 다리 밑으로 밀어 넣는다(515 윗면에 얹힘). 앞뒤 위치 = 17프레임 중심과 같은 z(50번 책 점으로 카메라를 풀어 되투영: 빈 끝 구멍 z=50·옆 리벳 z=130·190)
s49 = SKEL[48]; s49.kw.pop("noPart", None)
s49.note = "[교재 49] 46~48번 묶음을 315프레임 빈 끝부터 본체의 다리 밑으로 밀어 넣는다."
s49.kw["madeNoPart"] = True
s49.kw["bookMark"] = {"type": "push", "label": "46~48번 묶음 밀어 넣기"}
s49.cam = (-0.77, 0.88, False, None, None, None); s49.camSrc = "fit"
_R49 = np.array([[0.0, 0, -1], [0, 1, 0], [1, 0, 0]])   # Y 축: 315 긴 축 +X(37프레임 쪽) → +Z
_t315 = np.array([0.0, p515_34.p[1] + (partlib.get("515프레임")["size"][1] + partlib.get("315프레임")["size"][1]) / 2, _f17a.p[2]])
_front49 = p215_41.p[2] + (np.abs(p215_41.R) @ np.array(partlib.get("215프레임")["size"], float))[2] / 2   # 본체 +Z 끝면
_h49 = float(_front49 - (_t315[2] - partlib.get("315프레임")["size"][0] / 2) + mv.plate_hover())   # 빈 끝이 본체 밖에서 시작
s49.move_made(A.group("46~48번 묶음", s46.parts + s47.parts), _R49, pivot=np.zeros(3), shift=_t315 - _R49 @ p315_46.p, dir=[0, 0, 1], noGuide=True, hover=_h49, group="46~48번 묶음")

# ── 50 ── 교재 111쪽 50번: 다리 앞(바퀴 쪽)으로 나온 315프레임 빈 끝 구멍(끝 칸 가운데 줄)에 리벳 1을 위에서 꽂는다(315 가 빠지지 않는 걸림)
s50 = SKEL[49]; s50.kw.pop("noPart", None)
s50.note = "[교재 50] 다리 앞으로 나온 315프레임 끝 구멍에 리벳을 꽂는다."
s50.cam = (-0.93, 0.76, False, None, None, None); s50.camSrc = "fit"
mv.rivets(s50, p315_46, [(1, 2)], hostPose=True)

# ── 51 ── 교재 112쪽 51번(새 창고 3): 빨간 17프레임(긴 축 X) 끝 구멍(h7)에 리벳 1, 그 위에 서보혼의 돌기 없는 끝 구멍(h1, 초록 링)을 끼운다. 서보혼은 돌기 3개가 위(뒤집음), 책 그림처럼 17 과 45° 벌어진 방향으로 놓는다(리벳 하나라 도는 결합)
s51 = SKEL[50]; s51.kw.pop("noPart", None)
s51.note = "[교재 51] 17프레임 끝 구멍에 리벳을 꽂고 서보혼의 돌기 없는 끝 구멍을 올린다(서보혼은 돌기가 위)."
s51.cam = (-0.79, 0.65, False, None, None, None); s51.camSrc = "eye"   # ⚠ 카메라: 17프레임·서보혼뿐이라 책 그림에서 읽은 눈 카메라
f17_51 = s51.place("17프레임", np.eye(3), (0, float(partlib.get("17프레임")["size"][1]) / 2, 0))
f17_51.extra.update({"noGuide": True, "seated": True})
rv51 = mv.rivets(s51, f17_51, ["h7"])
h51 = s51.recv("서보혼", Ry(-45.0) @ Rx(180.0), {"h1": (rv51[0], "p2")}, faceFromHole=True, hover=mv.plate_hover(), joinOrder=2)

# ── 52 ── 교재 112쪽 52번(창고 2): 51번 묶음을 불러와 서보혼의 육각 구멍을 서보 출력축(p1)에 씌워 5볼트로 조이고(5볼트 → 서보 s1), 17프레임 반대쪽 끝 구멍을 리벳 1개로 탑 위 15프레임 가운데 구멍(h3)에 잇는다. 서보혼은 책 글자대로 45°(-X·+Z 쪽).
# 탑(46~48번 묶음 + 50번 리벳)은 바닥판 위를 앞뒤로 미끄러지는 슬라이더 — 서보혼 45° 에서 17(양끝 구멍 60mm)이 닿는 앞뒤 위치를 연결점으로 계산해 옮긴다(책에 이 이동 화살표 없음; 완성 사진의 탑 위치와 일치)
s52 = SKEL[51]; s52.kw.pop("noPart", None)
s52.note = "[교재 52] 서보혼을 서보모터 축에 45도로 씌워 5볼트로 조이고, 17프레임 끝을 리벳으로 탑 위 15프레임에 잇는다."
s52.cam = (0.68, 0.66, False, None, None, None); s52.camSrc = "eye"   # ⚠ 카메라: 책 52번 점 5개 PnP(θ0.68 φ0.66, 평균 4.8px — 기준 3px 미달)
s52.kw["bookMark"] = {"type": "caution", "label": "※ 45도 각도로 조립"}
def _hw(q, hid): return q.p + q.R @ np.array([h for h in partlib.get(q.n)["holes"] if h["id"] == hid][0]["pos"], float)   # 구멍 id 의 현재 세계 좌표
_f15 = next(q for q in s47.parts if q.n == "15프레임")
_A52 = np.radians(45.0)
_u52 = np.array([-np.cos(_A52), 0.0, np.sin(_A52)])   # 서보혼 축(hex) → 끝 구멍(h1) 방향
_hex52 = SV35.p + SV35.R @ np.array([c for c in partlib.get("서보모터")["pegs"] if c["id"] == "p1"][0]["pos"], float)
_L52 = float(np.linalg.norm(_hw(f17_51, "h7") - _hw(f17_51, "h1")))   # 17 양끝 구멍 거리 60
_D52 = float(np.linalg.norm(_hw(h51, "hex") - _hw(h51, "h1")))   # 서보혼 hex↔h1 40
_e1 = _hex52 + _D52 * _u52   # 서보혼 끝 구멍(x,z)
_h3 = _hw(_f15, "h3")
_dz52 = float(_e1[2] + np.sqrt(_L52 ** 2 - (_e1[0] - _h3[0]) ** 2) - _h3[2])   # 탑이 미끄러진 거리(+Z)
s52.move_made(A.group("탑(46~48번 묶음)", s46.parts + s47.parts + s50.parts), np.eye(3), pivot=np.zeros(3), shift=(0, 0, _dz52), noGuide=True, hover=0.01, group="탑(46~48번 묶음)")
rv52 = mv.rivets(s52, _f15, ["h3"], hostPose=True)
_end1 = _hw(_f15, "h3"); _end7 = np.array([_e1[0], 0.0, _e1[2]])
_d = _end7 - np.array([_end1[0], 0.0, _end1[2]])
_R17_52 = Ry(float(np.degrees(np.arctan2(-_d[2], _d[0]))))   # 17 긴 축(h1→h7)이 탑 구멍 → 서보혼 끝 구멍
_c17 = (_end7 + np.array([_end1[0], 0.0, _end1[2]])) / 2
_c17[1] = _f15.p[1] + (partlib.get("15프레임")["size"][1] + partlib.get("17프레임")["size"][1]) / 2
_G = _R17_52 @ f17_51.R.T
for _q in (f17_51, rv51[0]): _q.extra["settleOrder"] = 2
s52.move_made(A.group("51번 17프레임", [f17_51, rv51[0]]), _G, pivot=f17_51.p.copy(), shift=_c17 - f17_51.p, dir=[0, 1, 0], hover=mv.plate_hover(), group="51번 17프레임", recv=(f17_51,))
s52.kw["moveMade"]["%d:%d" % (s51.index, s51.parts.index(f17_51))]["marks"] = join_marks(f17_51, [rv52[0]])
_Rh52 = Ry(45.0) @ Rx(180.0)   # 뒤집어(돌기 위) 육각 구멍이 아래, h1→hex = (+X,-Z) 45°
_ch52 = _hex52 - _Rh52 @ np.array([c for c in partlib.get("서보혼")["holes"] if c["id"] == "hex"][0]["pos"], float)
h51.extra["settleOrder"] = 3
s52.move_made(A.group("51번 서보혼", [h51]), _Rh52 @ h51.R.T, pivot=h51.p.copy(), shift=_ch52 - h51.p, dir=[0, 1, 0], hover=mv.plate_hover(), group="51번 서보혼", recv=(h51,))
s52.kw["moveMade"]["%d:%d" % (s51.index, s51.parts.index(h51))]["marks"] = join_marks(h51, [SV35, rv51[0]])
_bt52 = s52.attach("5볼트", np.eye(3), {"p1": (SV35, "s1")}, dir=[0, 1, 0], joinOrder=4, hostPose=True)
_bt52.extra["pegDepth"] = _bt52.conn["pegs"][0]["len"]

# ── 53 ── 교재 112쪽 53번(창고 1): 13~52번 윗몸통을 Y축 180° 돌려(바퀴가 +Z, 손잡이가 -Z — 완성 사진) 90도 프레임 두 장 사이에 탑이 들어가게 앉힌다. 바퀴 쪽 아래 팔 끝 구멍(h3)이 탑 위 2단블록 구멍(h1)과 한 줄(dy=0).
# +X 쪽에서 T축(머리 바깥)이 바깥 90도 프레임 → 탑 구멍 → 안쪽 90도 프레임을 지나고, 탑 안쪽에서 부시를 끝에 끼운다(좁은 쪽이 프레임 쪽, G5). 책에 윗몸통 이동 화살표 없음
s53 = SKEL[52]; s53.kw.pop("noPart", None)
s53.note = "[교재 53] 윗몸통을 본체 탑에 얹고 T축을 바깥에서 끼운 뒤 안쪽에서 부시를 끼운다."
s53.cam = (2.10, 1.21, False, None, None, None); s53.camSrc = "eye"   # ⚠ 카메라: 책 53번 점 6개 PnP(θ2.12 φ1.21, 평균 9px — 기준 3px 미달, 격자 판 없음)
_tw53 = s5.parts[2]   # +X 탑 꼭대기 2단블록(7번에서 세움)
_fo53, _fi53, _fo54, _fi54 = (s16.parts[i] for i in (5, 4, 2, 3))   # 윗몸통 90도 프레임: 돌린 뒤 +X 바깥·안, -X 바깥·안
_R53 = np.diag([-1.0, 1, -1])   # Y축 180°
_sh53 = _hw(_tw53, "h1") - _R53 @ _hw(_fo53, "h3"); _sh53[0] = 0.0
_up53 = [q for _i in range(13, 53) for q in A.steps[_i - 1].parts if q is not MB35]
# 수평이면 14번 3단블록 아래 돌기가 12번 리벳에 파묻힌다 → T축(탑 h1) 둘레로 바퀴 쪽(+Z)을 들어 돌기 밑면 가장자리(축에 가까운 쪽)가 리벳 윗면에 막 얹히는 각
_c53 = _hw(_tw53, "h1")
def _lift53():
    got = [0.0]
    rivets = [q for st in A.steps[:12] for q in st.parts if q.n == "리벳"]
    for q in [q for q in s14.parts if q.n == "3단블록"]:
        for c in q.conn["pegs"]:
            g = q.world("peg", c)
            tip, d = _R53 @ (g["pos"] + g["dir"] * g["len"] / 2) + _sh53, _R53 @ g["dir"]
            if d[1] > -0.9: continue
            dy, dz = tip[1] - _c53[1], tip[2] - c["r"] - _c53[2]
            for rv in rivets:
                top = rv.p[1] + _foot(rv.n, rv.R)[1]
                if abs(rv.p[0] - tip[0]) < c["r"] and abs(rv.p[2] - tip[2]) < c["r"] and top > tip[1]:
                    got.append(np.degrees(np.arctan2(-dy, dz) - np.arcsin((_c53[1] - top) / np.hypot(dy, dz))))
    return float(max(got))
TILT53 = _lift53()
assert 4.0 < TILT53 < 6.0, "윗몸통 기울기 %.2f도" % TILT53
_T53 = Rx(-TILT53)
s53.move_made(A.group("윗몸통(13~52번)", _up53), _T53 @ _R53, pivot=np.zeros(3), shift=_T53 @ (_sh53 - _c53) + _c53, noGuide=True, hover=0.01, group="윗몸통")
t53 = s53.attach("T축", Rz(90.0), {"p1": (_fo53, "h3")}, dir=[1, 0, 0], joinOrder=2, hostPose=True)
t53.extra["headDown"] = True   # 눕힌 T축(머리 바깥) — "접시 머리 위" 검사 대상 아님
mv.on_shaft(s53, "부시", t53, "-x", against=_fi53, joinOrder=3, hostPose=True)

# ── 54 ── 교재 112쪽 54번: '53 돌리기' — 반대쪽(-X) 탑에 T축 1 + 부시 1(53의 거울)
s54 = SKEL[53]; s54.kw.pop("noPart", None)
s54.note = "[교재 54] 돌려서 반대쪽 탑에 T축을 끼우고 안쪽에서 부시를 끼운다."
s54.kw["bookMark"] = {"type": "rotate", "label": "53 돌리기"}
s54.cam = (-2.10, 1.21, False, None, None, None); s54.camSrc = "eye"   # ⚠ 카메라: 53번 시점의 거울(책 54번 돌리기)
t54 = s54.attach("T축", Rz(-90.0), {"p1": (_fo54, "h3")}, dir=[-1, 0, 0], joinOrder=1, hostPose=True)
t54.extra["headDown"] = True
mv.on_shaft(s54, "부시", t54, "+x", against=_fi54, joinOrder=2, hostPose=True)

# ── 55 ── 교재 112쪽 55번(새 부품 없음): 35번 영점 안내의 메인보드(MB35)를 창고에서 가져와 +Z 쪽에서 끼운다. 윗면(버튼) +Z, 노란 버튼 줄 아래, 핀 단자 위(X 축 +90°).
# 돌기 p1 → 13번 515프레임 h53(y=45), p2 → 14번 39프레임 h13(y=25): 책 링 2개 = 두 판에 하나씩, 가로 가운데 열
s55 = SKEL[54]; s55.kw.pop("noPart", None)
s55.note = "[교재 55] 메인보드를 본체 바퀴 쪽 면에 끼운다(노란 버튼이 아래)."
s55.kw["madeNoPart"] = True
s55.cam = (-0.78, 1.40, False, None, None, None); s55.camSrc = "eye"   # ⚠ 카메라: 책 55번 점 6개 PnP(θ-0.78 φ1.40, 평균 6~8px — 기준 2.5px 미달)
_p515_55, _p39_55 = s13.parts[0], s14.parts[0]
assert (_p515_55.n, _p39_55.n) == ("515프레임", "39프레임")
_R55 = _T53 @ Rx(90.0)   # 윗몸통과 같이 기운 면
_t = copy.copy(MB35); _t.p, _t.R = _R55 @ MB35.p, _R55 @ MB35.R
_sh55 = merge_shift(_t, "p1", _p515_55, "h53")
assert np.linalg.norm(merge_shift(_t, "p2", _p39_55, "h13") - _sh55) < 0.01, "메인보드 둘째 돌기가 39프레임 h13 에 안 맞는다"
s55.move_made(A.group("35번 메인보드", [MB35]), _R55, pivot=np.zeros(3), shift=_sh55, dir=rnd(_T53 @ (0, 0, 1)), hover=mv.plate_hover(), group="메인보드", recv=(_p515_55, _p39_55))
_mbk = "35:%d" % s35.parts.index(MB35)
s55.kw["moveMade"][_mbk]["marks"] = join_marks(MB35, [_p515_55, _p39_55])
assert len(s55.kw["moveMade"][_mbk]["marks"]) == 2

# ── 56 ── 교재 113쪽 56번: ※ 케이블 연결(선·색·모드 불은 04 블록 뒤 cubo_finish)
s56 = SKEL[55]   # 새 부품 없음: noPart 는 그대로 둔다(검사 "부품이 하나도 없음" 통과)
s56.note = "[교재 56] ※ 케이블 연결" + chr(10) + "- 서보모터 → OUTPUT 3" + chr(10) + "- 적외선 센서 → INPUT A" + chr(10) + "- DC모터 → 메인보드 양옆 L(빨강)·R(파랑)"
s56.kw["madeNoPart"] = True
s56.kw["bookMark"] = {"type": "caution", "label": "※ 케이블 연결 · 서보모터 OUTPUT 3 · 적외선 센서 INPUT A"}
s56.cam = (0.0, 1.50, False, None, None, None); s56.camSrc = "eye"   # ⚠ 카메라: 판 격자 없는 정면 그림 — 책에서 읽은 눈 카메라

for _s, _slot, _see in ((s13, 2, ()), (s14, 2, (13,)), (s15, 2, (13, 14)), (s16, 3, ()), (s17, 3, (16,)), (s18, 3, (16, 17)), (s19, 2, range(13, 19)), (s20, 2, range(13, 20)), (s21, 2, range(13, 21)), (s22, 2, range(13, 22)), (s23, 2, range(13, 23)), (s24, 3, ()), (s26, 3, ()), (s27, 3, (26,)), (s28, 3, (26, 27)), (s29, 2, range(13, 29)), (s30, 2, range(13, 30)), (s31, 2, range(13, 31)), (s32, 2, range(13, 32)), (s33, 2, range(13, 33)), (s34, 2, range(13, 34)), (s35, 3, ()), (s36, 2, range(13, 35)), (s37, 3, ()), (s38, 3, (37,)), (s39, 2, set(range(13, 39)) - {35}), (s40, 2, set(range(13, 40)) - {35}), (s41, 2, set(range(13, 41)) - {35}), (s42, 2, set(range(13, 42)) - {35}), (s43, 2, set(range(13, 43)) - {35}), (s44, 3, ()), (s45, 2, set(range(13, 45)) - {35}), (s46, 3, ()), (s47, 4, ()), (s48, 3, (46, 47)), (s49, 2, set(range(13, 49)) - {35}), (s50, 2, set(range(13, 50)) - {35}), (s51, 3, ()), (s52, 2, set(range(13, 52)) - {35}), (s53, 1, set(range(1, 53)) - {35}), (s54, 1, set(range(1, 54)) - {35})):   # 작업대 번호: 띄움 계산이 다른 창고 부품을 장애물로 읽지 않게(04 블록과 같은 값)
    _s.kw["slot"] = _slot; _s.kw["hideMade"] = {str(j): "다른 창고 조립품" for j in range(1, _s.index) if j not in _see}
mv.auto_hover(A)
for _q in (s23.parts[0], s23.parts[2]): _q.extra["hover"] = s23.parts[1].extra["hover"]   # 45° 돌린 앞 블록의 상자가 커져 도구가 기어 위까지 올린다 — 책 23번은 앞뒤 블록이 비슷한 높이
for _q in s34.parts:
    if _q.n == "너트": _q.extra["hover"] = 2 * mv.plate_hover() + hovercheck.HOVER   # 책 34번: 너트가 515 아래에 떨어져 보이고 노란 선이 보인다(도구 값 합 — 2배만이면 책 시점에서 515 앞 가장자리에 걸림)
_bt36.extra["hover"] = mv.plate_hover() + hovercheck.HOVER   # 책 36번: 볼트가 판 위로 멀리 떠 있다(도구 값 둘의 합)
_lift17 = {k: v for k, v in (A.meta.get("lift") or {}).items() if int(k) < 8}
floor_lift_all(A)   # 판 아래에 달리는 바퀴가 바닥 아래로 가는 번호부터 화면 전체를 올린다(G24)
A.meta["lift"] = {**{k: v for k, v in A.meta["lift"].items() if int(k) >= 8}, **_lift17}   # 1~7번(승인분)의 올림은 그대로 둔다
A.meta["lift"][str(len(A.steps) + 1)] = A.meta["lift"][str(len(A.steps))]   # 완성 화면도 마지막 번호와 같은 값(floor_lift_all 은 큐보 완성 번호를 안 채운다)
A.meta["finalSlot"] = 0   # 완성 화면 = 작업대 전체(감독.md "마지막 번호 뒤")
import stepchecks; stepchecks.apply(A, "cannon")

# ── 03 부품 정리 (1차): 번호별 사용 부품(교재 103~112쪽에서 읽음). 합계는 LIST 36종 중 리튬인산철 SET(조립 번호 없음)만 빼고 일치
USED = {
    1: "515프레임 2, 315프레임 1, 리벳 8", 2: "8볼트 2, 너트 2", 3: "25프레임 1, 리벳 4", 4: "3단블록 1", 5: "15프레임 4, 2단블록 4", 6: "3단블록 2",
    7: "없음(합치는 단계)", 8: "T축 2, 중간바퀴 2", 9: "IR센서 1", 10: "315프레임 2, 3단블록 4", 11: "없음(합치는 단계)", 12: "115프레임 1, 리벳 4",
    13: "515프레임 1, DC모터 2", 14: "39프레임 1, 3단블록 4", 15: "39프레임 1", 16: "90도 프레임 4, 3단블록 2", 17: "315프레임 1, 12볼트 2, 너트 2, 리벳 4",
    18: "315프레임 1, 리벳 4", 19: "없음(합치는 단계)", 20: "59프레임 2", 21: "큰기어 2, T축 2", 22: "축 2, 부시 2, 작은기어 4", 23: "2단블록 4",
    24: "29프레임 2, 2단블록 4", 25: "없음(합치는 단계)", 26: "713프레임 1, 59프레임 1, 35프레임 1, 리벳 4, 8볼트 1, 너트 1", 27: "713프레임 1, 리벳 4, 8볼트 1, 너트 1",
    28: "90도 프레임 1, 리벳 3", 29: "없음(합치는 단계)", 30: "부시 2", 31: "리벳 4", 32: "중간바퀴 2", 33: "39프레임 1, 리벳 2, 8볼트 2, 너트 2",
    34: "515프레임 1, 리벳 2, 8볼트 2, 너트 2", 35: "없음(서보모터 영점 잡기)", 36: "서보모터 1, 서보고정볼트 1", 37: "2단블록 4", 38: "축 2, 부시 6", 39: "없음(합치는 단계)",
    40: "115프레임 1, 19프레임 1, 리벳 3", 41: "215프레임 1, 리벳 2", 42: "17프레임 2, 리벳 6", 43: "25프레임 1, 리벳 4", 44: "37프레임 1, 3단블록 2",
    45: "없음(합치는 단계)", 46: "315프레임 1, 37프레임 1, 리벳 4", 47: "25프레임 2, 15프레임 1, 2단블록 2", 48: "없음(합치는 단계)", 49: "없음(합치는 단계)",
    50: "리벳 1", 51: "17프레임 1, 서보혼 1, 리벳 1", 52: "5볼트 1, 리벳 1", 53: "부시 1, T축 1", 54: "부시 1, T축 1", 55: "메인보드 1", 56: "3P 케이블 1",
}
for _i, _u in USED.items():
    _pp = A.steps[_i - 1].note.split("\n▣ 사용 부품:")
    _tail = ("\n" + _pp[1].split("\n", 1)[1]) if len(_pp) > 1 and "\n" in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + "\n▣ 사용 부품: " + _u + _tail

# ── 04 창고 정리 (1차): 번호마다 (창고, 그 그림에 함께 있는 앞 번호). 1 = 본체, 2 = 큰 따로 묶음, 3·4 = 작은 따로 묶음
def _r(a, b): return set(range(a, b + 1))
_P = {1: (1, set())}
_P.update({n: (1, _r(1, n - 1)) for n in (2, 3, 4)})
_P.update({5: (2, set()), 6: (2, {5}), 7: (1, _r(1, 6)), 8: (1, _r(1, 7)), 9: (1, _r(1, 8)), 10: (2, set()), 11: (1, _r(1, 10)), 12: (1, _r(1, 11))})
_P.update({13: (2, set()), 14: (2, {13}), 15: (2, {13, 14}), 16: (3, set()), 17: (3, {16}), 18: (3, {16, 17}), 19: (2, _r(13, 18))})
_P.update({n: (2, _r(13, n - 1)) for n in (20, 21, 22, 23)})
_P.update({24: (3, set()), 25: (2, _r(13, 24)), 26: (3, set()), 27: (3, {26}), 28: (3, {26, 27}), 29: (2, _r(13, 28))})
_P.update({n: (2, _r(13, n - 1)) for n in range(30, 35)})
_P.update({35: (3, set()), 36: (2, _r(13, 34)), 37: (3, set()), 38: (3, {37}), 39: (2, (_r(13, 38) - {35}))})
_P.update({n: (2, _r(13, n - 1) - {35}) for n in range(40, 44)})
_P.update({44: (3, set()), 45: (2, _r(13, 44) - {35}), 46: (3, set()), 47: (4, set()), 48: (3, {46, 47}), 49: (2, _r(13, 48) - {35}), 50: (2, _r(13, 49) - {35}), 51: (3, set()), 52: (2, _r(13, 51) - {35})})
_P.update({n: (1, (_r(1, n - 1) - {35})) for n in range(53, 57)})
_HIST = {1: "창고 1에서 새로 시작 → 그룹 1", 5: "창고 2에서 새로 시작 → 그룹 1·2", 7: "창고 2의 5~6번 묶음을 창고 1로 불러와 본체에 합침", 10: "창고 2에서 새로 시작 → 그룹 1", 11: "창고 2의 10번 묶음을 창고 1로 불러와 본체에 합침",
         13: "창고 2에서 새로 시작 → 그룹 1", 16: "창고 3에서 새로 시작 → 그룹 1", 19: "창고 3의 16~18번 묶음을 창고 2로 불러와 15번 묶음에 합침", 24: "창고 3에서 새로 시작 → 그룹 1", 25: "창고 3의 24번 묶음을 창고 2로 불러와 합침",
         26: "창고 3에서 새로 시작 → 그룹 1", 29: "창고 3의 26~28번 묶음을 창고 2로 불러와 합침", 35: "창고 3에서 서보모터 영점 잡기", 36: "창고 2에서 조립 이어감", 37: "창고 3에서 새로 시작 → 그룹 1·2",
         39: "창고 3의 37~38번 묶음을 창고 2로 불러와 합침", 44: "창고 3에서 새로 시작 → 그룹 1", 45: "창고 3의 44번 묶음을 창고 2로 불러와 합침", 46: "창고 3에서 새로 시작 → 그룹 1", 47: "창고 4에서 새로 시작 → 그룹 1",
         48: "창고 4의 47번 묶음을 창고 3으로 불러와 46번 묶음에 합침", 49: "창고 3의 46~48번 묶음을 창고 2로 불러와 합침", 51: "창고 3에서 새로 시작 → 그룹 1", 52: "창고 3의 51번 묶음을 창고 2로 불러와 합침",
         53: "창고 2의 52번 묶음을 창고 1로 불러와 12번 본체에 합침"}
for _n in range(1, 57):
    _kw = A.steps[_n - 1].kw
    _slot, _see = _P[_n]
    _kw["slot"] = _slot
    _hm = {str(j): "다른 창고 조립품" for j in range(1, _n) if j not in _see}
    if _hm: _kw["hideMade"] = _hm
    _sm = [j for j in sorted(_see) if _P[j][0] != _slot]
    if _sm: _kw["showMade"] = _sm
    if _n in _HIST: _kw["history"] = _HIST[_n]
# 35번(창고 3)의 서보는 36번에서 가져와 끼우므로 36번이 보이는 번호에서는 같이 보이고, 35번 메인보드는 55번 전까지 숨긴다
_sv35, _mb35 = "35:%d" % s35.parts.index(SV35), "35:%d" % s35.parts.index(MB35)
for _n in range(36, 57):
    _kw = A.steps[_n - 1].kw; _hm = _kw.get("hideMade") or {}
    if (_n == 36 or "36" not in _hm) and "35" in _hm: _hm.pop("35"); _hm[_mb35] = "35번 영점 메인보드(55번에서 다시 씀)"
    if _n > 36 and "36" not in _hm and _kw["slot"] != 3: _kw["showMade"] = list(_kw.get("showMade") or []) + [_sv35]
    if _n >= 55: _hm.pop(_mb35, None); _kw["showMade"] = list(_kw.get("showMade") or []) + [_mb35]   # 55번부터 그 메인보드를 쓴다
# ── 56 케이블 · 55번부터 모드 불(모드 10번 = 칸 2·4) · DC모터 돌기 색(L 빨강 = -X 모터, R 파랑 = +X 모터)
import cubo_finish, cable3, violations as _V
cubo_finish.connect(A, {56: {"servo": "3", "motors": True, "sensors": [("IR센서", "A")]}}, (2, 4))
_mp, _mR = _V._drawn_pose(A, MB35, 55)
_lamps = [b for _m in (2, 4) for b in cable3.mode_mark(_mp, _mR, _m)]
for _s in (s55, s56): _s.kw["bands"] = list(_s.kw.get("bands") or []) + _lamps
def _motor_peg_colors():
    """DC모터 선 출구의 흰 돌기(부품 도형의 흰 원통, 로컬 (0, -16.5, 25) 반지름 2.45·길이 3.1)에 색을 덧입힌다(반지름 2.75)."""
    out = []
    for q in [q for q in A.parts if q.n == "DC모터"]:
        p, R = _V._drawn_pose(A, q, 56)
        col = 0xef4444 if p[0] < _mp[0] else 0x38a3ff
        out.append({"pts": [[round(float(x), 2) for x in p + R @ np.array((0.0, -16.5, z))] for z in (23.3, 26.7)], "closed": False, "r": 2.75, "color": col})
    return out
_pegs = _motor_peg_colors()
assert sorted(b["color"] for b in _pegs) == sorted([0xef4444, 0x38a3ff])
s56.kw["bands"] += _pegs
A.meta["finalBands"] += _pegs
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("cannon_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("cannon_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
