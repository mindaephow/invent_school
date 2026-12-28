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

A = Asm("cubo-4-cannon", "캐논", "교재 103~113쪽 · 캐논 (1~56단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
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

import moves as mv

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
s12.cam = (0.55, 0.82, False, None, None, None); s12.camSrc = "fit"

mv.auto_hover(A)
_lift17 = {k: v for k, v in (A.meta.get("lift") or {}).items() if int(k) < 8}
floor_lift_all(A)   # 판 아래에 달리는 바퀴가 바닥 아래로 가는 번호부터 화면 전체를 올린다(G24)
A.meta["lift"] = {**{k: v for k, v in A.meta["lift"].items() if int(k) >= 8}, **_lift17}   # 1~7번(승인분)의 올림은 그대로 둔다
A.meta["lift"][str(len(A.steps) + 1)] = A.meta["lift"][str(len(A.steps))]   # 완성 화면도 마지막 번호와 같은 값(floor_lift_all 은 큐보 완성 번호를 안 채운다)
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
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("cannon_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("cannon_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
