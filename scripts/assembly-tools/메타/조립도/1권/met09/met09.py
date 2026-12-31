# 메타 1권 전투로봇 샷건(교재 115~122쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 20개 종류):
#   315프레임 4
#   10서포트 5
#   5볼트 15
#   8볼트 18
#   너트 26
#   20서포트 6
#   115프레임 1
#   작은바퀴 2
#   DC모터 2
#   30서포트 5
#   111프레임 1
#   모터 혼 2
#   메인프레임 1
#   22브라켓 1
#   17프레임 4
#   39브라켓 1
#   23브라켓 1
#   메인보드1 1
#   건전지 케이스 1
#   리모컨 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib_meta.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib_meta import *
import partlib_meta as partlib

A = Asm("met-1-met09", "전투로봇 샷건", "교재 115~122쪽 · 전투로봇 샷건 (1~21단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": -2.19, "phi": 1.1},
        listNote="리모컨은 조립하지 않는 부품이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met09_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met09_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 115, 2: 115, 3: 115, 4: 116, 5: 116, 6: 116, 7: 117, 8: 117, 9: 117, 10: 118, 11: 118, 12: 118, 13: 119, 14: 119, 15: 119, 16: 120, 17: 120, 18: 120, 19: 121, 20: 121, 21: 122}
_USED = {1: '315프레임 1, 10서포트 2, 5볼트 2', 2: '315프레임 2, 8볼트 4, 너트 4', 3: '20서포트 2, 115프레임 1, 5볼트 2, 너트 2', 4: '작은바퀴 2, 10서포트 2, 5볼트 2', 5: '너트 2', 6: 'DC모터 1, 30서포트 3, 5볼트 3', 7: '111프레임 1, 모터 혼 1, 8볼트 2, 너트 1', 8: '너트 2', 9: '메인프레임 1, 20서포트 4, 너트 4', 10: '22브라켓 1, 30서포트 2', 11: '5볼트 2', 12: '17프레임 4, 315프레임 1, 8볼트 4, 너트 4', 13: '5볼트 2', 14: 'DC모터 1, 39브라켓 1, 8볼트 2, 너트 2', 15: '23브라켓 1, 모터 혼 1, 8볼트 1, 너트 1', 16: '10서포트 1, 너트 1', 17: '8볼트 1', 18: '5볼트 2', 19: '너트 3', 20: '메인보드1 1, 건전지 케이스 1, 8볼트 4', 21: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 2, 5: 1, 6: 3, 7: 3, 8: 1, 9: 4, 10: 5, 11: 4, 12: 6, 13: 4, 14: 7, 15: 8, 16: 8, 17: 7, 18: 4, 19: 1, 20: 1, 21: 1}
_HIST = {4: '새 묶음이라 창고 2에서 만들어요', 5: '창고 2의 바퀴를 창고 1에 합쳐요', 6: '새 묶음이라 창고 3에서 만들어요', 8: '창고 3의 모터를 창고 1에 합쳐요', 9: '새 묶음이라 창고 4에서 만들어요', 10: '새 묶음이라 창고 5에서 만들어요', 11: '창고 5의 묶음을 창고 4에 합쳐요', 12: '새 묶음이라 창고 6에서 만들어요', 13: '창고 6의 총열을 창고 4에 합쳐요', 14: '새 묶음이라 창고 7에서 만들어요', 15: '새 묶음이라 창고 8에서 만들어요', 17: '창고 8의 묶음을 창고 7에 합쳐요', 18: '창고 7의 모터를 창고 4에 합쳐요', 19: '창고 4의 몸통을 창고 1에 합쳐요'}
for _n in range(1, 22):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
SKEL = A.steps
# 04 창고 정리(A3) — 책 그림 기준: 합치는 번호는 합쳐 보이는 번호(showMade), 그 밖의 앞 다른 창고 번호는 숨긴다(hideMade)
_SHOW = {5: [4], 8: [6, 7], 11: [10], 13: [12], 17: [15, 16], 18: [14, 15, 16, 17], 19: list(range(9, 19))}
def _shown(j, k): return any(j in _SHOW.get(m, ()) and _SLOT[m] == _SLOT[k] for m in range(j + 1, k + 1))
for _k in range(2, 22):
    _hide = [j for j in range(1, _k) if _SLOT[j] != _SLOT[_k] and not _shown(j, _k)]
    if _hide: A.steps[_k - 1].kw["hideMade"] = {str(j): "%d번(다른 창고)" % j for j in _hide}
    if _k in _SHOW: A.steps[_k - 1].kw["showMade"] = _SHOW[_k]
# ── 1 ── 교재 117쪽 1번: 315프레임(긴 쪽 가로, 평평) B3·B13(분홍 링)에 10서포트를 위에서 세우고(수나사 위) 아래에서 5볼트로 조인다. 열 = +X, A줄 = 먼 쪽(−Z).
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 315프레임의 B3·B13 구멍에 10서포트 2개를 세우고 아래에서 5볼트로 조여요."
_pl = s1.place("315프레임", np.eye(3), (0, 1, 0))
for _h in ("h18", "h28"):   # B3·B13 (가운데 줄 3·13번째)
    _b = s1.attach("5볼트", rot_x(180), {"p1": (_pl, _h)}, joinOrder=1)   # 머리 아래, 나사는 위로
    s1.recv("10서포트", rot_x(180), {"h1": (_b, "p1")}, dir=[0, 1, 0], against=(_pl, _h), holeThick=True, joinOrder=2)   # 암나사 아래, 판 윗면에 닿게
s1.cam = (0.09, 0.64, False, None, None, None); s1.camSrc = "fit"
# ── 2 ── 교재 115쪽 2번: 세로 315프레임 2개(긴 쪽 Z, 1열이 +Z)를 가로판 아래에. 가로판 A·C줄의 1·15열(분홍 링 4)에 8볼트를 위에서, 세로판 7·9열(왼쪽 판은 C줄, 오른쪽 판은 A줄)을 지나 아래에서 너트.
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 가로 315프레임의 양 끝 구멍 아래에 세로 315프레임 2개를 대고 8볼트 4개와 너트 4개로 조여요."
_vf = {}
for _side, _links in (("L", (("h1", "h7"), ("h31", "h9"))), ("R", (("h15", "h37"), ("h45", "h39")))):
    _bts = [s2.attach("8볼트", np.eye(3), {"p1": (_pl, _h)}, joinOrder=1) for _h, _ in _links]
    _vf[_side] = s2.recv("315프레임", rot_y(90), {_v: (_b, "p1") for _b, (_, _v) in zip(_bts, _links)}, dir=[0, -1, 0], against=(_pl, _links[0][0]), holeThick=True, joinOrder=2)
    for _b in _bts: s2.recv("너트", rot_x(180), {"h1": (_b, "p1")}, joinOrder=3)   # 넓은 면이 위(세로판 밑면)
s2.cam = (-0.13, 0.56, False, None, None, None); s2.camSrc = "fit"
# ── 3 ── 교재 115쪽 3번(뒤에서 본 그림): 세로판 15열(−Z 끝, 왼쪽 판 C줄·오른쪽 판 A줄) 아래에서 20서포트(수나사 위)를 끼우고 위에서 너트, 서포트 아래에 115프레임을 대고 5볼트.
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 세로판 끝에 20서포트 2개를 너트로 고정하고, 그 아래에 115프레임을 5볼트 2개로 조여요."
_sp = []
for _side, _h in (("L", "h15"), ("R", "h45")):
    _p = s3.attach("20서포트", rot_x(180), {"p1": (_vf[_side], _h)}, joinOrder=1)
    s3.place_rest("너트", np.eye(3), "h1", _vf[_side], _h, toward=(0, 1, 0), via=(_p, "p1"), dir=[0, 1, 0], recv=True, joinOrder=2)   # 넓은 면이 아래(세로판 윗면)
    _sp.append(_p)
_f115 = s3.place_rest("115프레임", np.eye(3), "h1", _sp[0], "h1", toward=(0, -1, 0), dir=[0, -1, 0], joinOrder=3)
for _h in ("h1", "h15"): s3.attach("5볼트", rot_x(180), {"p1": (_f115, _h)}, joinOrder=4)
s3.cam = (3.04, 0.92, False, None, None, None); s3.camSrc = "fit"
# ── 4 ── 교재 116쪽 4번(창고 2): 작은바퀴 2개(보스·육각 면이 위, 살·구멍 6개 면이 아래)의 육각 구멍에 위에서 10서포트(수나사 위)를 끼우고 아래(살 면)에서 5볼트.
from asmlib_meta import _HEAD_SEAT
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 작은바퀴 2개의 가운데 육각 구멍에 10서포트를 끼우고 반대쪽에서 5볼트로 조여요."
_hx = [float(_vf[_s].hole("h16")["pos"][0]) for _s in ("L", "R")]   # 5번에서 서포트가 들어갈 세로판 B1 — 두 바퀴 간격
_w1 = s4.place("작은바퀴", rot_x(180), (_hx[0], 4.5, 0))
_w2 = s4.place_next("작은바퀴", rot_x(180), "h1", _w1, "h1", offset=(_hx[1] - _hx[0], 0, 0))
for _w in (_w1, _w2):
    _b = s4.attach("5볼트", rot_x(180), {"p1": (_w, "h1")}, joinOrder=1)   # 머리 아래(살 면)
    _floor = float(_w.p[1] + _w.R[1, 1] * (_HEAD_SEAT[("작은바퀴", "h1")] - 0.8))   # 허브 바닥(두께 0.8)의 보스 쪽 면 — 볼트 머리 반대편
    s4.place_hang("10서포트", rot_x(180), "h1", _b, "p1", face=_floor, toward=(0, 1, 0), dir=[0, 1, 0], recv=True, joinOrder=2)   # 수나사 위(보스 면)
s4.cam = (0.0, 0.7, False, [(_hx[0] - 60, 0, -30), (_hx[1] + 60, 0, 30)], None, None); s4.camSrc = "eye"   # 왼쪽 부품 패널에 바퀴가 가리지 않게 넓게
# ── 5 ── 교재 116쪽 5번: 4번 바퀴 2개+10서포트를 옮겨, 10서포트 수나사를 세로 315프레임 B1(h16) 아래에서 위로 끼우고(바퀴는 프레임 밑) 위에서 너트 2(넓은 면이 프레임). 바퀴 쪽이 앞(+Z).
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 바퀴의 10서포트 수나사를 세로 315프레임 B1 구멍에 아래에서 끼우고 위에서 너트 2개로 조여요."
_sw = [q for q in s4.parts if q.n == "10서포트"]
_g = _sw[0].peg("p1"); _h = _vf["L"].hole("h16")
_shoulder = _g["pos"] - _g["dir"] * _g["len"] / 2
_to = _h["pos"] - np.array((0.0, _h["len"] / 2, 0.0))   # 프레임 밑면에 서포트 윗면이 닿는다
s5.move_made(Group("바퀴 2개", list(s4.parts)), np.eye(3), pivot=tuple(_shoulder), shift=tuple(_to - _shoulder), dir=[0, -1, 0], group="바퀴", marks="auto")
for _side, _sup in zip(("L", "R"), _sw):
    s5.place_rest("너트", np.eye(3), "h1", _vf[_side], "h16", toward=(0, 1, 0), via=(_sup, "p1"), dir=[0, 1, 0], recv=True, joinOrder=2)
s5.cam = (0.0, 0.65, False, None, None, None); s5.camSrc = "eye"
# ── 6 ── 교재 116쪽 6번(창고 3): DC모터를 육각 축 위·전선 왼쪽으로 눕히고, 왼쪽 귀 바깥 구멍 2(h4·h5)·오른쪽 귀 가운데(h6)에 30서포트(암나사 위)를 대고 위에서 5볼트.
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] DC모터의 전선이 왼쪽으로 가게 놓고, 왼쪽 귀의 앞·뒤 구멍과 오른쪽 귀의 가운데 구멍에 30서포트 3개를 대고 5볼트로 조여요. DC모터 방향에 주의해요."
_mo = s6.place("DC모터", rot_y(180), (0, partlib.get("DC모터")["size"][1] / 2, 0))
for _h in ("h4", "h5", "h6"):
    _b = s6.attach("5볼트", np.eye(3), {"p1": (_mo, _h)}, joinOrder=1)
    s6.recv("30서포트", np.eye(3), {"h1": (_b, "p1")}, dir=[0, -1, 0], against=(_mo, _h), holeThick=True, joinOrder=2)
s6.cam = (0.0, 0.35, False, None, None, None); s6.camSrc = "eye"
# ── 7 ── 교재 117쪽 7번: 모터 혼(육각 홈 아래, h1 쪽 +Z)을 육각 축에 끼우고 111프레임(6번 칸 = 축, 4번 칸 = 혼 h1)을 얹어 8볼트 2, h1 밑에 너트 1. 111프레임 긴 축은 모터 긴 축과 직각.
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 모터 혼을 DC모터의 육각 축에 끼우고, 111프레임의 6번 칸을 축 위·4번 칸을 혼의 구멍에 맞춘 뒤 8볼트 2개로 조여요. 4번 칸 쪽은 아래에서 너트로 조여요."
_hn = s7.recv("모터 혼", rot_y(90) @ rot_x(180), {"h3": (_mo, "p1")}, dir=[0, 1, 0], joinOrder=1)
_h2 = _hn.hole("h2")
_fr = s7.place_next("111프레임", rot_y(90), "h6", _hn, "h2", offset=(0, (_h2["len"] + partlib.get("111프레임")["size"][1]) / 2, 0), dir=[0, 1, 0], joinOrder=2)
s7.attach("8볼트", np.eye(3), {"p1": (_fr, "h6")}, joinOrder=3)
_b4 = s7.attach("8볼트", np.eye(3), {"p1": (_fr, "h4")}, joinOrder=3)
_h1 = _hn.hole("h1")
s7.place_hang("너트", np.diag([1.0, -1.0, -1.0]), "h1", _b4, "p1", face=-float(_h1["pos"][1] - _h1["len"] / 2), toward=(0, -1, 0), dir=[0, 0, 1], recv=True, joinOrder=2)   # 모터 윗면이 바로 밑이라 옆(+Z)에서 밀어 넣고 볼트를 조인다
s7.cam = (0.7, 0.85, False, None, None, None); s7.camSrc = "eye"
# ── 8 ── 교재 117쪽 8번: 모터 묶음을 뒤집어(축 아래, 귀 2개 쪽 -Z, 30서포트 수나사 위, 혼 h1 쪽 +X) 111프레임 양 끝 h1·h11 을 1번 10서포트 수나사에 끼우고 너트 2.
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] DC모터를 육각 축이 아래로 가게 뒤집어, 111프레임 양 끝 구멍을 가로 315프레임의 10서포트 2개에 끼우고 너트 2개로 조여요."
_R8 = np.array([[0.0, 0, 1], [0, -1, 0], [1, 0, 0]])
_sups = sorted((q for q in s1.parts if q.n == "10서포트"), key=lambda q: -float(q.p[0]))   # +X 먼저 = 111프레임 h1
_g = _sups[0].peg("p1"); _e = _fr.hole("h1")
_to = _g["pos"] - _g["dir"] * _g["len"] / 2 + np.array((0.0, _e["len"] / 2, 0.0))
s8.move_made(Group("DC모터 묶음", list(s6.parts) + list(s7.parts)), _R8, pivot=tuple(_e["pos"]), shift=tuple(_to - _e["pos"]), dir=[0, 1, 0], group="모터", recv=(_fr,), marks="auto")
for _sup, _h in zip(_sups, ("h1", "h11")):
    s8.place_rest("너트", np.eye(3), "h1", _fr, _h, toward=(0, 1, 0), via=(_sup, "p1"), dir=[0, 1, 0], recv=True, joinOrder=2)
s8.cam = (0.0, 0.75, False, None, None, None); s8.camSrc = "eye"
# ── 9 ── 교재 117쪽 9번(창고 4): 메인프레임(평평, 인쇄 열 1→12 = +X, A줄 = -Z)의 A2·A8·H2·H8(분홍 링 4)에 20서포트를 수나사 아래로 위에서 끼우고 아래에서 너트 4(넓은 면이 판).
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 메인프레임의 A2·A8·H2·H8 구멍에 20서포트 4개를 위에서 끼우고 아래에서 너트 4개로 조여요."
_mf = s9.place("메인프레임", np.eye(3), (0, partlib.get("메인프레임")["size"][1] / 2, 0))
for _h in ("h106", "h113", "h2", "h9"):   # A2·A8·H2·H8
    _p = s9.attach("20서포트", np.eye(3), {"p1": (_mf, _h)}, joinOrder=1)
    s9.place_rest("너트", rot_x(180), "h1", _mf, _h, toward=(0, -1, 0), via=(_p, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)
s9.cam = (-0.02, 0.63, False, [(-140, 0, -40), (80, 80, 40)], None, None); s9.camSrc = "fit"
# ── 10 ── 교재 118쪽 10번(창고 5): 22브라켓 가로 다리 구멍 2개에 30서포트 2개(수나사 위)를 아래에서 끼운다(나사산이 있어 너트 없음). 11번 최종 자세(가로 다리 = Z, 세로 다리 = +Z 끝(11번 책: 세로 다리가 앞쪽), 판 면이 +Z)로 만든다.
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 22브라켓의 구멍 2개에 30서포트 2개의 수나사를 아래에서 끼워요. 너트는 쓰지 않아요."
_br = s10.place("22브라켓", rot_y(-90), (0, partlib.get("30서포트")["size"][1] - partlib.get("30서포트")["pegs"][0]["len"] + partlib.get("22브라켓")["size"][1] / 2, 0))
_s30 = [s10.attach("30서포트", rot_x(180), {"p1": (_br, _h)}, joinOrder=1) for _h in ("h1", "h2")]
s10.cam = (1.57, 1.2, False, [(0, 0, -30), (0, 130, 70)], None, None); s10.camSrc = "eye"
# ── 11 ── 교재 118쪽 11번: 창고 5 묶음을 창고 4 로 — 30서포트 아래 암나사를 E1(h40)·D1(h66) 위에 올리고 아래에서 5볼트 2.
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 브라켓을 단 30서포트 2개를 메인프레임 D1·E1 구멍 위에 올리고 아래에서 5볼트 2개로 조여요."
_h = _s30[0].hole("h1"); _t = _mf.hole("h40")
_bottom = _h["pos"] - np.array((0.0, _h["len"] / 2, 0.0))
_to = _t["pos"] + np.array((0.0, _t["len"] / 2, 0.0))
s11.move_made(Group("브라켓 묶음", list(s10.parts)), np.eye(3), pivot=tuple(_bottom), shift=tuple(_to - _bottom), dir=[0, 1, 0], group="브라켓", recv=(_mf,), marks="auto")
for _hh, _sup in zip(("h40", "h66"), _s30):
    _b = s11.attach("5볼트", rot_x(180), {"p1": (_mf, _hh)}, joinOrder=2)
s11.cam = (-0.04, 0.65, False, [(-140, 0, -40), (80, 130, 40)], None, None); s11.camSrc = "fit"
# ── 12 ── 교재 118쪽 12번(창고 6, 총열): 세운 315프레임(판 면 +Z, 긴 쪽 +X, A줄 위)의 A1·A6·C1·C6(분홍 링)에 17프레임 2·7번 구멍 — 17프레임 4개(앞 A·C줄, 뒤 A·C줄, 왼쪽으로 한 칸 튀어나옴). 앞에서 8볼트 4, 뒤에서 너트 4(넓은 면이 판).
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 315프레임의 A1·A6·C1·C6 구멍에 맞춰 앞뒤로 17프레임 4개(2번·7번 구멍)를 대고 8볼트 4개와 너트 4개로 조여요."
_gun = s12.place("315프레임", rot_x(90), (0, partlib.get("315프레임")["size"][2] / 2, 0))
for _rh, _h6 in (("h31", "h36"), ("h1", "h6")):   # A줄(위), C줄(아래) 1·6열
    _th = (_gun.hole(_rh)["len"] + partlib.get("17프레임")["holes"][1]["len"]) / 2
    _ff, _fb = (s12.place_next("17프레임", rot_x(90), "h2", _gun, _rh, offset=(0, 0, _z * _th), dir=[0, 0, _z], joinOrder=1) for _z in (1, -1))
    for _m, _g in (("h2", _rh), ("h7", _h6)):
        _b = s12.attach("8볼트", rot_x(90), {"p1": (_ff, _m)}, joinOrder=2)
        s12.place_rest("너트", rot_x(-90), "h1", _fb, _m, toward=(0, 0, -1), via=(_b, "p1"), dir=[0, 0, -1], recv=True, joinOrder=3)
s12.cam = (0.1, 1.15, False, [(-130, 0, -40), (45, 30, 40)], None, None); s12.camSrc = "fit"
# ── 13 ── 교재 119쪽 13번: 창고 6 총열을 창고 4 로 — 회전 없이 평행 이동해 315프레임 15열(A줄 h45·C줄 h15) 뒷면을 22브라켓 세로 다리(h4 위·h3 아래, +Z 면)에 대고 앞에서 5볼트 2(분홍 링).
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 총열의 315프레임 15열 A·C줄 구멍을 브라켓 세로 다리 앞에 대고 5볼트 2개로 조여요."
_a, _c = _br.hole("h3"), _gun.hole("h15")
_to = _a["pos"] + np.array((0.0, 0.0, _a["len"] / 2))
_from = _c["pos"] - np.array((0.0, 0.0, _c["len"] / 2))
s13.move_made(Group("총열", list(s12.parts)), np.eye(3), pivot=tuple(_from), shift=tuple(_to - _from), dir=[-1, 0, 0], group="총열", noGuide=True)   # 책 13번에는 이동 화살표가 없다(분홍 링만) — 링은 5볼트 결합에서
for _h in ("h45", "h15"):   # A줄·C줄
    s13.attach("5볼트", rot_x(90), {"p1": (_gun, _h)}, hostPose=True, joinOrder=2, skipMates=["315프레임.h45", "315프레임.h15"])   # 볼트→떠 있는 총열의 긴 화살표는 거꾸로 읽혀 뺀다(브라켓 쪽 안내만)
s13.cam = (-0.17, 1.22, False, [(-260, 0, -40), (80, 130, 40)], None, None); s13.camSrc = "fit"
# ── 14 ── 교재 119쪽 14번(창고 7): DC모터를 눕히고(육각 축 +Y·+X 쪽, 전선 +X) 왼쪽 귀 1·3번 구멍(h2·h3) 밑에 39브라켓 오른쪽 열(h7·h9)을 댄다. 꺾인 다리는 왼쪽 아래. 위에서 8볼트 2, 아래에서 너트 2.
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] DC모터의 왼쪽 귀 앞·뒤 구멍 밑에 39브라켓을 대고 8볼트 2개와 너트 2개로 조여요. DC모터 방향에 주의해요."
_mo2 = s14.place("DC모터", np.eye(3), (0, partlib.get("DC모터")["size"][1] / 2, 0))
_bk = s14.place_next("39브라켓", rot_z(180), "h7", _mo2, "h2", offset=(0, -(_mo2.hole("h2")["len"] + partlib.get("39브라켓")["holes"][6]["len"]) / 2, 0), dir=[-1, 0, 0], joinOrder=1)
for _mh, _bh in (("h2", "h7"), ("h3", "h9")):
    _b = s14.attach("8볼트", np.eye(3), {"p1": (_mo2, _mh)}, joinOrder=2)
    s14.recv("너트", rot_x(180), {"h1": (_b, "p1")}, dir=[0, -1, 0], against=(_bk, _bh), holeThick=True, joinOrder=3)   # 브라켓은 꺾인 다리까지 몸통 상자라 place_rest 를 못 쓴다
s14.cam = (-0.03, 0.89, False, [(-90, 0, -30), (40, 60, 30)], None, None); s14.camSrc = "eye"
# ── 15 ── 교재 119쪽 15번(창고 8): 모터 혼(보스 아래·+X 끝, 긴 쪽 X) 위에 23브라켓(세로 다리 -X 끝에서 위). 브라켓 가로 다리의 세로 다리 쪽 구멍 h1(분홍 링)을 혼 끝 구멍 h1 에 맞춰 위에서 8볼트, 아래에서 너트.
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 모터 혼의 끝 구멍 위에 23브라켓 구멍을 맞추고 8볼트 1개와 너트 1개로 조여요. 브라켓의 세운 쪽이 혼의 둥근 부분 반대쪽이에요."
_hn2 = s15.place("모터 혼", rot_x(180), (0, partlib.get("모터 혼")["size"][1] / 2, 0))
_br23 = s15.place_next("23브라켓", rot_y(180), "h1", _hn2, "h1", offset=(0, (_hn2.hole("h1")["len"] + partlib.get("23브라켓")["holes"][0]["len"]) / 2, 0), dir=[0, 1, 0], joinOrder=1)
_b15 = s15.attach("8볼트", np.eye(3), {"p1": (_br23, "h1")}, joinOrder=2)
s15.recv("너트", rot_x(180), {"h1": (_b15, "p1")}, dir=[0, -1, 0], against=(_hn2, "h1"), holeThick=True, joinOrder=3)
s15.cam = (0.37, 1.05, False, [(-60, 0, -20), (30, 95, 20)], None, None); s15.camSrc = "fit"
# ── 16 ── 교재 120쪽 16번(창고 8): 23브라켓 세로 다리 가운데 구멍 h4(분홍 링)에 10서포트 수나사를 바깥(-X)에서 +X 로 끼우고 안쪽에서 너트(넓은 면이 브라켓).
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 브라켓의 세운 쪽 가운데 구멍에 10서포트의 수나사를 바깥에서 끼우고 안쪽에서 너트 1개로 조여요."
_sp16 = s16.attach("10서포트", rot_z(90), {"p1": (_br23, "h4")}, joinOrder=1)
_h4 = _br23.hole("h4")   # 받침이 서포트라 recv(against=) 는 무시되고, 꺾인 브라켓은 상자 끝이 구멍 면이 아니라 place_rest 도 못 쓴다
s16.place_hang("너트", rot_z(-90), "h1", _sp16, "p1", face=float(_h4["pos"][0] + _h4["len"] / 2), toward=(1, 0, 0), dir=[1, 0, 0], recv=True, joinOrder=2)
s16.cam = (0.37, 1.05, False, [(-60, 0, -20), (30, 95, 20)], None, None); s16.camSrc = "eye"
# ── 17 ── 교재 120쪽 17번: 창고 8 묶음(모터 혼·23브라켓·10서포트)을 창고 7 로 — 혼의 육각 주머니 h3 을 14번 DC모터 육각 축 p1 에 올린다. 혼 긴 축은 모터 긴 축(X)과 직각(Z), h1 끝(세로 다리·서포트 바깥쪽)은 먼 쪽 -Z. 브라켓 h2 → 혼 h2 → 모터 축에 8볼트 1.
s17 = SKEL[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 브라켓을 단 모터 혼을 DC모터의 육각 축에 끼우고 8볼트 1개로 조여요. 브라켓의 세운 쪽이 뒤로 가게 해요."
_h3 = _hn2.hole("h3")
s17.move_made(Group("혼 묶음", list(s15.parts) + list(s16.parts)), rot_y(-90), pivot=tuple(_h3["pos"]), shift=tuple(_mo2.peg("p1")["pos"] - _h3["pos"]), dir=[0, 1, 0], group="혼", recv=(_hn2,), marks="auto")
_b17 = s17.attach("8볼트", np.eye(3), {"p1": (_br23, "h2")}, hostPose=True, joinOrder=2)
s17.cam = (-0.03, 0.89, False, [(-100, 0, -30), (40, 95, 30)], None, None); s17.camSrc = "eye"
# ── 18 ── 교재 120쪽 18번(창고 4): 창고 7 모터 묶음을 세워(전선 위, 축·혼은 뒤 -Z) 39브라켓의 남은 다리 h10·h12 를 메인프레임 총 반대쪽 끝 H12·H11(h13·h12, 분홍 링 2)에 올리고 아래에서 5볼트 2.
s18 = SKEL[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] DC모터를 전선이 위로 가게 세우고, 브라켓의 남은 구멍 2개를 메인프레임 H11·H12 구멍에 맞춰 아래에서 5볼트 2개로 조여요."
_R18 = np.array([[0.0, 0, -1], [1, 0, 0], [0, -1, 0]])
_k = _bk.hole("h10"); _t = _mf.hole("h12")
_to = _t["pos"] + np.array((0.0, (_t["len"] + _k["len"]) / 2, 0.0))
s18.move_made(Group("발사 모터 묶음", list(s14.parts) + list(s15.parts) + list(s16.parts) + list(s17.parts)), _R18, pivot=tuple(_k["pos"]), shift=tuple(_to - _k["pos"]), dir=[0, 1, 0], group="발사모터", noGuide=True)   # 책 18번에는 이동 화살표가 없다(분홍 링만) — 링은 5볼트 결합에서
for _h in ("h12", "h13"):   # H11·H12
    s18.attach("5볼트", rot_x(180), {"p1": (_mf, _h)}, joinOrder=2)
s18.cam = (-0.61, 0.86, False, [(-190, 0, -45), (75, 110, 45)], None, None); s18.camSrc = "fit"
# ── 19 ── 교재 121쪽 19번: 창고 4 몸통(9~18번)을 -90° 돌려(총 쪽 -Z, 발사 모터 쪽 +Z) 6번 DC모터 위 30서포트 3개에 위에서 앉힌다. 분홍 링 = 메인프레임 (-25,±5)·(+25,0) 구멍. 위에서 너트 3.
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 총과 발사 모터를 단 메인프레임의 구멍 3개를 DC모터 위의 30서포트 3개에 끼우고 너트 3개로 조여요."
_s30m = [q for q in s6.parts if q.n == "30서포트"]
_body = [q for s in SKEL[8:18] for q in s.parts]
_lo = _s30m[0].peg("p1")
_root = float((_lo["pos"] - _lo["dir"] * _lo["len"] / 2)[1])   # 서포트 수나사 뿌리 = 판 밑면이 닿는 높이
_shift = np.array((-_mf.p[0], _root + partlib.get("메인프레임")["size"][1] / 2 - _mf.p[1], float(np.mean([q.peg("p1")["pos"][2] for q in _s30m])) + 25 / 3 - _mf.p[2]))
s19.move_made(Group("몸통", _body), rot_y(-90), pivot=tuple(_mf.p), shift=tuple(_shift), dir=[0, 1, 0], group="몸통", recv=tuple(_s30m), marks="auto")
for _sup in _s30m:
    _g = _sup.peg("p1")["pos"]
    _h = min(("h69", "h43", "h62"), key=lambda h: float(np.hypot(*(_mf.hole(h)["pos"] - _g)[[0, 2]])))
    s19.place_rest("너트", np.eye(3), "h1", _mf, _h, toward=(0, 1, 0), via=(_sup, "p1"), dir=[0, 1, 0], recv=True, joinOrder=2)
s19.cam = (-1.68, 0.78, False, None, None, None); s19.camSrc = "fit"
# ── 20 ── 교재 121쪽 20번: 20서포트 4개 위에 건전지 케이스(날개 위·몸통 아래) → 메인보드1(날개 아래) → 8볼트 4. 메인보드 노란 버튼(로컬 +z) = 발사 모터 쪽(+Z), 2x6 커넥터 = 총 쪽(-Z).
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] 서포트 4개 위에 건전지 케이스를 날개가 위로 가게 올리고, 그 위에 메인보드를 겹친 뒤 8볼트 4개로 조여요. 노란 버튼이 발사 모터 쪽이에요."
_s20 = [q for q in s9.parts if q.n == "20서포트"]
_sup20 = min(_s20, key=lambda q: (float(q.p[0]), -float(q.p[2])))   # x -, z + 서포트 = 케이스 h14(뒤집으면 -X)
_sh = _sup20.hole("h1")
_case = s20.place_next("건전지 케이스", rot_z(180), "h14", _sup20, "h1", offset=(0, (_sh["len"] + 2) / 2, 0), dir=[0, 1, 0], joinOrder=1)
_mb = s20.place_next("메인보드1", np.eye(3), "h1", _case, "h14", offset=(0, _case.hole("h14")["len"], 0), dir=[0, 1, 0], joinOrder=2)
for _h in ("h1", "h13", "h14", "h26"):
    s20.attach("8볼트", np.eye(3), {"p1": (_mb, _h)}, joinOrder=3)
# 리모컨 모드 3 — 메타 모드칸은 왼쪽부터 x -15.5·-5.5·4.5(5_부품사전)
_mode3 = {"pts": [[round(float(v), 2) for v in _mb.p + _mb.R @ np.array((4.5 + d, 6.3, -15.5))] for d in (-1.6, 1.6)], "closed": False, "r": 1.45, "color": 0x29a9e0}
s20.kw["bands"] = [dict(_mode3, follow="20:1")]
A.meta["finalBands"] = [_mode3]
s20.cam = (-2.33, 0.58, False, None, None, None); s20.camSrc = "fit"
# ── 21 ── 교재 122쪽 21번: 케이블 연결(새 부품 없음). 양 끝 잭 + 짧게 휘는 선(긴 중간 선은 그리지 않는다), 같은 짝은 같은 색 띠(met07 16번 방식).
#   보드 L(로컬 x -21.5 = 세계 -X) → 발사 모터(14번), R(+21.5) → 바닥 회전 모터(6번)(교재 124쪽 프로그램 DC1(왼,오른): UP 은 왼쪽, LEFT·RIGHT 는 오른쪽). 검정 선이 아래(보드 로컬 +z). 전원 = 건전지 케이스 +Z 면 → 보드 BAT.
_line = lambda P, r, c: {"pts": [[round(float(v), 2) for v in p] for p in P], "closed": False, "r": r, "color": c}
def _round(P, n=6):                                                # 꺾은 점을 부드럽게
    Q = [P[0]] + P + [P[-1]]
    return [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]) for t in np.linspace(0, 1, n, endpoint=False)] + [P[-1]]
BLK, WHT, L_C, R_C, PW_C = 0x111214, 0xeee3c0, 0xef4444, 0x38a3ff, 0xff2d75   # 짝 띠 색: 왼쪽 모터 빨강 · 오른쪽 모터 파랑 · 전원
_v = lambda q, x, y, z: q.p + q.R @ np.array((x, y, z), float)
_tie = lambda c, u, h, r, col: _line([c - u * h, c + u * h], r, col)   # 색 띠 = 핀 줄 방향 u 로, 핀 수만큼만
cables = [_mode3]
for _lx, _m, _col in ((-21.5, _mo2, L_C), (21.5, _mo, R_C)):
    _s = 1 if _lx > 0 else -1                                      # 선은 보드 바깥쪽으로 고리를 그리며 휜다
    for _z, _c, _d in ((-6.4, BLK, 0.0), (-8.6, WHT, 2.0)):       # 로컬 +z = 아래 → 검정이 아래
        cables.append(_line(_round([_v(_mb, _lx + _s * x, y, _z - dz) for x, y, dz in ((0, 11.5, 0), (3 + _d, 22 + _d, 0), (12 + _d, 27 + _d, 1), (21 + _d, 22 + _d, 3), (25 + _d, 13 + _d, 6))]), 0.9, _c))
    cables.append(_line([_v(_mb, _lx, 6.4, -7.5), _v(_mb, _lx, 11.5, -7.5)], 2.4, BLK))   # 꽂힌 2핀 플러그
    cables.append(_tie(_v(_mb, _lx + _s * 1.2, 15, -7.5), _mb.R[:, 2], 2.4, 1.8, _col))
    cables.append(_tie(_v(_m, 27.0, -14.0, 0.0), _m.R[:, 2], 2.6, 1.8, _col))           # 모터 쪽 선 토막 끝에 같은 색 띠
for _q, _loc, _way in ((_mb, (-16.5, 1.5, 35.5), ((0, 0), (4, 1), (6, 7), (6, 13))), (_case, (0, 0, 35.5), ((0, 0), (4, -1), (6, -6), (6, -11)))):
    _j = _v(_q, *_loc); _out = np.array((0.0, 0.0, 1.0))           # 잭은 +Z(노란 버튼 쪽) 면 밖으로
    _end = _j + _out * 6
    _P = [_end + _out * a + np.array((0.0, b, 0.0)) for a, b in _way]
    cables += [_line([_j, _end], 2.4, BLK), _line(_round(_P), 1.2, BLK)]
    cables.append(_tie(_P[-1] - (_P[-1] - _P[-2]) * 0.6, _q.R[:, 0], 1.1, 1.7, PW_C))
s21 = SKEL[20]                                                  # 새 부품이 없는 번호 — noPart 는 그대로 둔다
s21.note = "[교재 21] 전원 케이블을 연결하고, 왼쪽 DC모터 선은 메인보드 왼쪽(L), 오른쪽 선은 오른쪽(R) 커넥터에 검정색 선이 아래로 오게 꽂아요."
s21.kw["bands"] = cables; s21.kw["madeNoPart"] = True
s21.cam = (-2.19, 1.1, False, None, None, None); s21.camSrc = "eye"   # mkfit3d 점 6개 평균 3.34px(기준 2.5 미달)라 눈 값으로 둔다
A.meta["finalBands"] = list(cables)
A.meta["finalSlot"] = 0
import stepchecks_meta; stepchecks_meta.apply(A, "met09")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
if "21" in A.meta.get("lift", {}): A.meta["lift"]["22"] = A.meta["lift"]["21"]   # 완성 화면 높이 = 21번(안 맞으면 도구-화면 위반)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met09_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met09_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
