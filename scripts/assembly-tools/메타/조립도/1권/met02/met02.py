# 메타 1권 강아지로봇 퍼피(교재 22~27쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 19개 종류):
#   DC모터 2
#   22브라켓 4
#   23브라켓 4
#   5볼트 28
#   8볼트 20
#   너트 26
#   10서포트 8
#   메인프레임 1
#   111프레임 1
#   135브라켓 1
#   17프레임 2
#   모터 혼 2
#   작은바퀴 2
#   메인보드1 1
#   315프레임 4
#   39브라켓 2
#   건전지 케이스 1
#   20서포트 4
#   리모컨 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib_meta.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib_meta import *

import moves_meta as mv
A = Asm("met-1-met02", "강아지로봇 퍼피", "교재 22~27쪽 · 강아지로봇 퍼피 (1~15단계)", camera={"target": [0, 85, -20], "radius": 430, "theta": 0.55, "phi": 1.17},
        listNote="리모컨은 조립하지 않는 부품이에요. 조립 부품은 모두 맞아요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met02_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met02_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 22, 2: 22, 3: 22, 4: 23, 5: 23, 6: 23, 7: 24, 8: 24, 9: 24, 10: 25, 11: 25, 12: 25, 13: 26, 14: 26, 15: 27}
_USED = {1: 'DC모터 2, 22브라켓 2, 23브라켓 2, 5볼트 4, 8볼트 4, 너트 4', 2: '10서포트 6, 너트 2', 3: '메인프레임 1, 111프레임 1, 135브라켓 1, 8볼트 4, 너트 4', 4: '5볼트 6', 5: '17프레임 2, 10서포트 2, 모터 혼 2, 8볼트 2, 너트 4', 6: '작은바퀴 2, 5볼트 2', 7: '8볼트 2', 8: '23브라켓 2, 8볼트 4, 너트 4', 9: '메인보드1 1, 315프레임 2, 8볼트 2, 너트 2', 10: '8볼트 2, 너트 2', 11: '315프레임 2, 39브라켓 2, 22브라켓 2, 5볼트 8', 12: '건전지 케이스 1, 5볼트 4', 13: '20서포트 4, 5볼트 4', 14: '너트 4', 15: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 2, 4: 1, 5: 3, 6: 3, 7: 1, 8: 1, 9: 4, 10: 1, 11: 5, 12: 5, 13: 5, 14: 1, 15: 1}
_HIST = {4: '창고 2 묶음(메인프레임)을 불러와 창고 1(모터) 묶음과 합침', 5: '새 묶음은 창고 3에서 시작', 7: '창고 3의 바퀴 묶음을 불러와 창고 1 몸통과 합침', 9: '새 묶음(얼굴)은 창고 4에서 시작', 10: '창고 4의 얼굴 묶음을 불러와 창고 1 몸통과 합침', 11: '새 묶음(앞다리)은 창고 5에서 시작', 14: '창고 5의 앞다리 묶음을 불러와 창고 1 몸통과 합침'}
for _n in range(1, 16):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# ── 1·2번: 모터 2개(거울)와 브라켓. 로봇 앞 = +Z, 왼쪽 = +X, 위 = +Y. 축 있는 끝이 뒤(-Z), 육각 축은 바깥.
SKEL = A.steps
def cols(x, y, z): return np.column_stack([x, y, z]).astype(float)
Y = np.array([0, 1.0, 0]); Zf = np.array([0, 0, 1.0])
def R_mo(X): return cols(-Zf, X, np.cross(-Zf, X))
def R22(X): return cols(X, -Y, np.cross(X, -Y))        # h3 위·h4 아래, 수평 날개는 위에서 안쪽(h1 바깥·h2 안쪽)
def R23(X): return cols(Y, -X, np.cross(Y, -X))        # h1 위·h2 아래, 3구 날개는 위에서 안쪽(h3 바깥·h5 안쪽)
_h = lambda n, i: next(h for h in partlib.get(n)["holes"] if h["id"] == i)
# 모터 좌우 자리: 4번에서 합칠 때 22 h2·23 h5 가 X=±15 — 1·2번은 책처럼 조금 더 벌려 ±20 (모터 귀 안쪽 면·브라켓 두께·구멍 자리에서 계산)
# 1번의 간격은 책 1번(결합 전 그림)보다 넓다. 책처럼 가깝게 모으는 것은 2번 시작에서 한다.
_HALF = 66.0   # 결합 전에 안쪽으로 띄운 좌우 23브라켓·너트가 서로 겹치지 않는 가장 작은 간격(±20 은 너트가 반대쪽 모터를 지나간다)
_ear = _h("DC모터", "h3")["pos"][1] - _h("DC모터", "h3")["len"] / 2
_face = _h("22브라켓", "h3")["pos"][0] + _h("22브라켓", "h3")["len"] / 2
_x0 = _HALF - (_ear - _face + _h("22브라켓", "h2")["pos"][0])

# ── 1 ── 교재 22쪽 1번: 앞(+Z) 귀 = 22브라켓 + 5볼트 2(너트 없음), 뒤(-Z) 귀 = 23브라켓 + 8볼트 2 + 너트 2
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] DC모터 2개를 서로 거울로 놓아요. 앞쪽 귀에는 22브라켓을 5볼트로(모두 5볼트 4개, 너트 없음), 뒤쪽 귀에는 23브라켓을 8볼트와 너트로(모두 8볼트 4개, 너트 4개, 넓은 면이 브라켓) 조립해요."
XL = np.array([1.0, 0, 0])
moL = s1.place("DC모터", R_mo(XL), (_x0, partlib.get("DC모터")["size"][2] / 2, 0))
moR = s1.place_next("DC모터", R_mo(-XL), "h2", moL, "h3", offset=(-2 * float(moL.hole("h3")["pos"][0]), 0, 0))
br22, br23 = [], []
for mo, X, fr, re_ in ((moL, XL, ("h3", "h2"), ("h5", "h4")), (moR, -XL, ("h2", "h3"), ("h4", "h5"))):   # (위, 아래) 귀 구멍
    R_b = cols(np.cross(X, Y), X, np.cross(np.cross(X, Y), X))      # 볼트: 머리 바깥(축 쪽)
    b5 = [s1.attach("5볼트", R_b, {"p1": (mo, h)}, joinOrder=1) for h in fr]
    b8 = [s1.attach("8볼트", R_b, {"p1": (mo, h)}, joinOrder=1) for h in re_]
    br22.append(s1.recv("22브라켓", R22(X), {"h3": (b5[0], "p1"), "h4": (b5[1], "p1")}, dir=[float(v) for v in -X], against=(mo, fr[0]), holeThick=True, joinOrder=2))
    br23.append(s1.recv("23브라켓", R23(X), {"h1": (b8[0], "p1"), "h2": (b8[1], "p1")}, dir=[float(v) for v in -X], against=(mo, re_[0]), holeThick=True, joinOrder=2))
    R_n = cols(R_b[:, 0], -X, np.cross(R_b[:, 0], -X))              # 너트: 넓은 면(-y)이 브라켓 쪽
    for b in b8: s1.recv("너트", R_n, {"h1": (b, "p1")}, joinOrder=3)

# ── 2 ── 교재 22쪽 2번: 10서포트 6개를 위에서(돌기 아래), 23브라켓 가장 안쪽 h5 두 곳만 밑에서 너트(넓은 면 위)
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 22브라켓 윗날개 구멍 4곳과 23브라켓 안쪽 구멍 2곳에 10서포트 6개를 위에서 꽂고, 23브라켓 쪽 2곳은 밑에서 너트(넓은 면 위)로 조여요."
# 두 모터 묶음을 안쪽으로: 22브라켓 h2·23브라켓 h5 가 X=±15 (이동량은 구멍 자리에서 계산)
for sg, br, nm in ((1, br22[0], "왼쪽 모터"), (-1, br22[1], "오른쪽 모터")):
    dx = sg * 15.0 - float(br.hole("h2")["pos"][0])
    s2.move_made(Group(nm, [q for q in s1.parts if q.p[0] * sg > 0]), np.eye(3), pivot=(0, 0, 0), shift=(dx, 0, 0), hover=0.01, group=nm, noGuide=True)
for br in br22:
    for h in ("h1", "h2"): s2.attach("10서포트", np.eye(3), {"p1": (br, h)}, joinOrder=1)
R_nup = cols(XL, -Y, np.cross(XL, -Y))
for br in br23:
    sp = s2.attach("10서포트", np.eye(3), {"p1": (br, "h5")}, joinOrder=1)
    s2.place_rest("너트", R_nup, "h1", br, "h5", (0, -1, 0), via=(sp, "p1"), dir=[0.0, -1.0, 0.0], recv=True, holeFace=True, joinOrder=2)   # 너트는 ㄱ자 브라켓 바닥 날개 아랫면에 앉는다(묻힘 1mm 고침)
for _s in (s1, s2): _s.cam = (2.3, 0.9, False, None, None, None); _s.camSrc = "eye"

# ── 3 ── 교재 22쪽 3번: 창고 2 — 메인프레임(12칸 쪽 뒤 -Z) 밑에 135브라켓 2구 날개(8볼트 2·너트 2), 3구 날개(뒤·위 45도) 윗면에 111프레임(8볼트 2·너트 2)
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 메인프레임 뒤쪽 끝 밑에 135브라켓을 조립하고, 위로 올라간 날개에 111프레임(꼬리)을 조립해요. 8볼트 4개와 너트 4개를 써요."
pl = s3.place("메인프레임", cols(-Zf, Y, XL), (0, 1, 0))
R_nd = R_nup                                   # 너트 넓은 면 위(브라켓 쪽)
b_pl = [s3.attach("8볼트", np.eye(3), {"p1": (pl, h)}, joinOrder=1) for h in ("h65", "h64")]
br135 = s3.recv("135브라켓", cols(Zf, Y, -XL), {"h1": (b_pl[0], "p1"), "h2": (b_pl[1], "p1")}, dir=[0, -1, 0], against=(pl, "h65"), holeThick=True, joinOrder=2)
for b_ in b_pl: s3.recv("너트", R_nd, {"h1": (b_, "p1")}, joinOrder=3)
_h2 = float(np.sqrt(0.5)); nv = np.array([0, _h2, _h2]); ax = np.array([0, -_h2, _h2])   # nv = 3구 날개 윗면 법선, ax = 날개를 따라 꺾임 쪽
R111 = cols(ax, nv, np.cross(ax, nv))
_th = lambda q, h: q.hole(h)["len"]
f111 = s3.place_next("111프레임", R111, "h11", br135, "h3", offset=tuple(nv * (_th(br135, "h3") + _h("111프레임", "h11")["len"]) / 2), dir=[0, 1, 0], joinOrder=4)
R_bt = cols(XL, nv, np.cross(XL, nv))
b_t = [s3.attach("8볼트", R_bt, {"p1": (f111, h)}, joinOrder=5) for h in ("h11", "h9")]
import moves_meta as _mv, hovercheck_meta as _hc
f111.extra["hover"] = 28.0   # 꼬리는 책처럼 위로 조금 띄우고, 꼬리 볼트·너트는 그 앞·브라켓 밑에서 시작한다(끼우는 방향과 25도 안 — guidecheck)
def _ride(q, base, u, gap):   # 떠 있는 상대(base 만큼 옮겨 간 꼬리·브라켓) 앞에 u 방향으로 gap 만큼 더 떨어져 시작 — 볼트가 꼬리 앞이 아니라 판 위에 뜨던 것 고침(감독 2026-12-30)
    v = np.asarray(base, float) + np.asarray(u, float) * gap; q.extra["hover"] = round(float(np.linalg.norm(v)), 1); q.extra["dir"] = [round(float(x), 4) for x in v / np.linalg.norm(v)]
    return v / np.linalg.norm(v)
for b_ in b_t: b_.extra["pegDepth"] = round(8.0 * float(_ride(b_, Y * 28.0, nv, 32.0) @ nv), 2)
for b_ in b_t: _ride(s3.recv("너트", cols(XL, -nv, np.cross(XL, -nv)), {"h1": (b_, "p1")}, joinOrder=6), -Y * (br135.extra.get("hover") or 34.5), -nv, 36.0)
s3.cam = (1.57, 0.7, False, None, None, None); s3.camSrc = "eye"

# ── 4 ── 교재 23쪽 4번: 3번 묶음을 10서포트 6개 위에 얹고 5볼트 6개
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 메인프레임 묶음을 10서포트 6개 위에 올리고 5볼트 6개로 조립해요."
sups = [q for q in s2.parts if q.n == "10서포트"]
_tops = [q.hole("h1")["pos"] + Y * q.hole("h1")["len"] / 2 for q in sups]
_holes = ("h21", "h34", "h86", "h99", "h39", "h91")
_at = {}
for h in _holes:
    hp = pl.hole(h)["pos"]
    _at[h] = min(range(6), key=lambda i: abs(_tops[i][0] - hp[0]) + (0 if (_tops[i][2] > np.mean([t[2] for t in _tops])) == (h not in ("h39", "h91")) else 1000))
_d = [_tops[_at[h]] - pl.hole(h)["pos"] for h in _holes]
_shift = np.mean(_d, axis=0) + Y * pl.hole("h21")["len"] / 2
_err = [float(np.hypot(d[0] - _shift[0], d[2] - _shift[2])) for d in _d]
print("4번 구멍 6곳 오차(mm):", {h: round(e, 2) for h, e in zip(_holes, _err)}, "높이차", [round(float(d[1]), 2) for d in _d], "서포트", len(set(_at.values())))
_pl_after = [pl.hole(h)["pos"] + _shift for h in _holes]
s4.move_made(Group("꼬리판", list(s3.parts)), np.eye(3), pivot=(0, 0, 0), shift=tuple(float(v) for v in _shift), dir=[0, 1, 0], group="꼬리판",
             marks={id(pl): [[float(v) for v in _tops[_at[h]]] for h in _holes]})
for h in _holes: s4.attach("5볼트", np.eye(3), {"p1": (pl, h)}, joinOrder=1)
s4.cam = (2.2, 0.8, False, None, None, None); s4.camSrc = "eye"

# ── 5 ── 교재 23쪽 5번(창고 3, 한 벌만): 눕힌 17프레임(h1 왼쪽 −X) 위에서 h1 에 10서포트(밑 너트), h5 에 8볼트 → 프레임 밑에서 모터 혼 h1(보스 아래, h2 는 프레임 h7) → 너트
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 17프레임 1번 구멍에 위에서 10서포트를 꽂고 밑에서 너트로 조여요. 5번 구멍에는 위에서 8볼트를 넣고, 밑에 모터 혼(둥근 보스가 아래)을 대고 너트로 조여요."
_hn = partlib.get("모터 혼"); _hf = next(h for h in _hn["holes"] if h["id"] == "h1")
_under = _hn["size"][1] / 2 - (_hf["pos"][1] - _hf["len"] / 2)   # 프레임 밑면 아래로 내려오는 혼 높이(프레임에 닿는 면 ~ 보스 끝) — 가장 낮은 부품이 바닥(y=0)
fr5 = s5.place("17프레임", np.eye(3), (0, partlib.get("17프레임")["size"][1] / 2 + float(_under), 0))
sp5 = s5.attach("10서포트", np.eye(3), {"p1": (fr5, "h1")}, joinOrder=1)
s5.place_rest("너트", R_nup, "h1", fr5, "h1", toward=(0, -1, 0), via=(sp5, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)   # 너트는 프레임 밑면에 — 면 규칙으로 계산(recv 는 서포트 돌기 뿌리(프레임 속)에 앉힌다)
b5_ = s5.attach("8볼트", np.eye(3), {"p1": (fr5, "h5")}, joinOrder=1)
horn = s5.recv("모터 혼", cols(XL, -Y, np.cross(XL, -Y)), {"h1": (b5_, "p1")}, dir=[0, -1, 0], against=(fr5, "h5"), holeThick=True, joinOrder=2)
s5.recv("너트", R_nup, {"h1": (b5_, "p1")}, joinOrder=3)
s5.cam = (0.55, 0.85, False, None, None, None); s5.camSrc = "eye"

# ── 6 ── 교재 23쪽 6번: 작은바퀴(바깥 원판 위)를 서포트 위 끝이 안쪽 원판에 닿게, 위에서 5볼트. 5~6번을 한 벌 더(복사)
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 작은바퀴를 바깥 면이 위로 가게 10서포트에 끼우고 위에서 5볼트로 조여요. 5번부터 6번까지 한 번 더 만들어요(2개)."
_wh = {h["id"]: h for h in partlib.get("작은바퀴")["holes"]}
_h1 = sp5.hole("h1"); _spTop = _h1["pos"] + Y * _h1["len"] / 2
_c1 = np.array(_wh["h1"]["pos"], float)
_in = _wh["h2"]["pos"][1] - _wh["h2"]["len"] / 2   # 원판 안쪽 면(바퀴 로컬 y, 작은 구멍 연결점)
_wp = _spTop - Y * _in   # 바퀴 원점
whl = s6.place_next("작은바퀴", np.eye(3), "h1", sp5, "h1", offset=tuple(float(v) for v in (_wp + _c1 - _h1["pos"])),
                    dir=[0, 1, 0], marks=[[float(v) for v in _spTop]], pegTarget=True, joinOrder=1,   # 화살표 = 바퀴 육각 입구 → 고정된 서포트 위 끝(pegTarget). 10서포트 연결점에 위 끝 돌기가 없어 recv 로는 못 적는다
                    pegDepth=float(_in + partlib.get("작은바퀴")["size"][1] / 2))
b6_ = s6.attach("5볼트", np.eye(3), {"p1": (whl, "h1")}, joinOrder=2)
# 둘째 벌(책 오른쪽 칸에 두 벌이 나란히) — 화면 가로(+X)로 한 벌 폭 + 프레임 구멍 1칸
_ext = []
for q in s5.parts + s6.parts:
    _half = float(np.abs(q.R[0]) @ (np.array(q.conn["size"], float) / 2)); _ext += [float(q.p[0]) - _half, float(q.p[0]) + _half]
_pitch = float(fr5.hole("h2")["pos"][0] - fr5.hole("h1")["pos"][0])
_leg1 = list(s5.parts) + list(s6.parts)
_leg2 = s6.copy_to_slot(Group("5~6번", _leg1), 3, "둘째 바퀴 다리", until=6, shift=(max(_ext) - min(_ext) + _pitch, 0, 0))
s6.kw["bookMark"] = {"type": "twice", "label": "5~6번까지 2개 만들기"}
s6.cam = (0.0, 0.95, False, None, None, None); s6.camSrc = "eye"

# ── 7 ── 교재 24쪽 7번(뒤에서 봄): 창고 3의 두 묶음을 불러와 모터 양쪽에 — 모터 혼 h3(육각 주머니)을 모터 축 p1 에, 프레임은 똑바로 아래(h7 위)·바퀴는 바깥, 8볼트를 바깥에서 h7+혼 h2+모터 h1 로
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 두 바퀴 다리를 불러와 모터 혼의 육각 구멍을 양쪽 DC모터 축에 끼워요. 프레임은 아래로, 바퀴는 바깥으로 두고 바깥에서 8볼트로 모터 축에 조여요."
_w = lambda a: np.array([a, 0, 0], float)
for _X, _mo, _leg, _nm in ((XL, moL, _leg2.parts, "왼쪽 바퀴 다리"), (-XL, moR, _leg1, "오른쪽 바퀴 다리")):
    _hn_ = next(q for q in _leg if q.n == "모터 혼"); _fr = next(q for q in _leg if q.n == "17프레임")
    R7 = cols(Y, _X, np.cross(Y, _X))   # 프레임 로컬 x(h1→h7) = 위, 로컬 y(바퀴 쪽) = 바깥
    _p1 = _mo.peg("p1"); _h3 = _hn_.hole("h3")
    _tip = _p1["pos"] + _X * _p1["len"] / 2                 # 모터 축 끝
    _tgt = _tip + _X * (-_h3["len"] / 2)                    # 주머니 바닥(바깥 끝)에 축 끝이 닿는 혼 h3 중심
    _lenx = mv._len_along(_hn_, R7.T @ _X)                  # 혼의 끼우는 방향 길이(옮긴 뒤 X = 옮기기 전 R7ᵀX)
    s7.move_made(Group(_nm, _leg), R7, pivot=_h3["pos"].copy(), shift=tuple(float(v) for v in (_tgt - _h3["pos"])),
                 dir=[float(v) for v in _X], hover=round(float(_lenx) + 20.0, 1), group=_nm, marks="auto", recv=(_hn_,))
for _X, _leg in ((XL, _leg2.parts), (-XL, _leg1)):
    _fr = next(q for q in _leg if q.n == "17프레임")
    _b = s7.attach("8볼트", cols(Y, _X, np.cross(Y, _X)), {"p1": (_fr, "h7")}, dir=[float(v) for v in _X], joinOrder=2)
    # 도구한계: auto_hover 는 앞 부품을 옮기기 전 자세(1번 모터 자리)로 봐서 볼트를 145mm 로 띄운다 — 볼트 안쪽 끝이 뜬 묶음의 가장 바깥을 MIN_GAP 넘게 같은 식으로 계산
    _out7 = lambda q: float(q.p @ _X + np.abs(_X) @ (np.abs(q.R) @ (np.array(q.conn["size"], float) / 2)))
    _g = next(v["hover"] for k, v in s7.kw["moveMade"].items() if v["moveGroup"] == ("왼쪽 바퀴 다리" if _X[0] > 0 else "오른쪽 바퀴 다리"))
    _in7 = float(_b.p @ _X - mv._len_along(_b, _X) / 2)
    _b.extra["hover"] = round(max(_out7(q) for q in _leg) + _g - _in7 + _hc.MIN_GAP, 1)
s7.cam = (3.14, 1.15, False, None, None, None); s7.camSrc = "eye"

# ── 8 ── 교재 24쪽 8번(뒤에서 봄): 23브라켓 2개의 2구 날개를 메인프레임 윗면 앞쪽 양 끝(맨 끝 열의 앞 두 줄)에 얹고 3구 날개는 앞 끝에서 위로. 8볼트 4(위)·너트 4(밑)
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 메인프레임 앞쪽 양 끝에 23브라켓을 3구 날개가 위로 서게 올리고, 8볼트 4개를 위에서 꽂아 밑에서 너트(넓은 면 위)로 조여요."
R8 = cols(Zf, Y, -XL)          # 2구 날개 h1 = 앞줄(+Z)·h2 = 둘째 줄, 3구 날개는 앞에서 위로
_dz = (_h("메인프레임", "h1")["len"] + _h("23브라켓", "h1")["len"]) / 2      # 2구 날개 밑면 = 판 윗면
for _hs in (("h1", "h2"), ("h105", "h106")):   # 왼쪽(+X)·오른쪽(-X): (앞줄, 둘째 줄)
    # 볼트 머리가 브라켓 윗면에 앉아야 해서 브라켓을 먼저 판 구멍 위에 놓고 볼트를 브라켓 구멍에 꽂는다
    _br = s8.place_next("23브라켓", R8, "h1", pl, _hs[0], offset=tuple(float(v) for v in Y * _dz), dir=[0, 1, 0], joinOrder=1)
    for _bh in ("h1", "h2"):
        _b = s8.attach("8볼트", np.eye(3), {"p1": (_br, _bh)}, joinOrder=2)
        s8.recv("너트", R_nup, {"h1": (_b, "p1")}, joinOrder=3)
s8.cam = (3.14, 0.8, False, None, None, None); s8.camSrc = "eye"

# ── 9 ── 교재 24쪽 9번(정면에서 본 그림, 창고 4 "얼굴"): 메인보드1(핀 커넥터 위·버튼 아래·앞 +Z) 날개 뒷면에 315프레임 2개(귀)를 대고 8볼트(앞)·너트(뒤)
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 메인보드 날개 뒤에 315프레임 2개를 귀처럼 아래가 벌어지게 대고, 맨 위 구멍에 8볼트를 앞에서 넣어 뒤에서 너트(넓은 면이 프레임 쪽)로 조여요."
R_mb = cols(XL, Zf, -Y)
_tilt = np.arctan(293 / 921)   # 책 09.jpg 오른쪽 칸 오른쪽 귀 바깥 구멍 줄(4배 확대 픽셀 (328,152)→(621,1073)) = 17.6도, 왼쪽 귀(410,152)→(118,1073) 17.6도
def _Rz(t): return np.array([[np.cos(t), -np.sin(t), 0], [np.sin(t), np.cos(t), 0], [0, 0, 1.0]])
def R_ear(X): return _Rz(_tilt * X[0]) @ cols(-Y, Zf, -XL)   # 1번 열이 위, 아래 끝이 바깥(+X 귀는 +X)
_EARS = ((XL, "h26", "h1"), (-XL, "h13", "h31"))             # (쪽, 보드 날개 맨 위 구멍, 귀 1번 열의 안쪽 구멍)
def _low(n, R, p): return float(p[1] - np.abs(R[1]) @ (np.array(partlib.get(n)["size"], float) / 2))
def _mb_y():   # 보드 원점 높이: 보드와 두 귀 중 가장 낮은 점이 바닥(y=0)
    lows = [_low("메인보드1", R_mb, (0, 0, 0))]
    for X, hb, he in _EARS:
        R = R_ear(X); lows.append(_low("315프레임", R, R_mb @ np.array(_h("메인보드1", hb)["pos"], float) - R @ np.array(_h("315프레임", he)["pos"], float)))
    return -min(lows)
mb = s9.place("메인보드1", R_mb, (0, _mb_y(), 0))
R_bf = cols(XL, Zf, np.cross(XL, Zf))      # 볼트: 머리 앞(+Z)
R_nr = cols(XL, -Zf, np.cross(XL, -Zf))    # 너트: 넓은 면이 앞(귀 쪽)
for X, hb, he in _EARS:
    _b = s9.attach("8볼트", R_bf, {"p1": (mb, hb)}, joinOrder=2)
    s9.place_next("315프레임", R_ear(X), he, mb, hb, offset=(0, 0, -(_h("메인보드1", hb)["len"] + _h("315프레임", he)["len"]) / 2), dir=[float(v) for v in X], joinOrder=1)
    s9.recv("너트", R_nr, {"h1": (_b, "p1")}, joinOrder=3)
s9.cam = (0.0, 1.57, False, None, None, None); s9.camSrc = "eye"

# ── 10 ── 교재 25쪽 10번(정면): 창고 4의 얼굴 묶음을 불러와 8번 23브라켓 2개의 앞면(+Z)에 보드 날개 뒷면을 대고, 보드 아래에서 두 번째 구멍(h15·h2) ↔ 브라켓 맨 위 h5, 8볼트(앞)·너트(뒤)
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 얼굴 묶음을 불러와 앞쪽 23브라켓 2개의 앞면에 메인보드 날개를 대고, 보드 아래에서 두 번째 구멍에 8볼트를 앞에서 넣어 뒤에서 너트(넓은 면이 브라켓 쪽)로 조여요."
_brf = [q for q in s8.parts if q.n == "23브라켓"]       # 8번에서 올린 순서: 왼쪽(+X), 오른쪽(-X)
_P10 = (("h15", _brf[0]), ("h2", _brf[1]))
_d10 = [br.hole("h5")["pos"] + Zf * (br.hole("h5")["len"] + mb.hole(h)["len"]) / 2 - mb.hole(h)["pos"] for h, br in _P10]
_sh10 = np.mean(_d10, axis=0)
print("10번 보드↔브라켓 구멍 2곳 어긋남(mm):", [round(float(np.linalg.norm(d - _sh10)), 2) for d in _d10])
s10.move_made(Group("얼굴", list(s9.parts)), np.eye(3), pivot=(0, 0, 0), shift=tuple(float(v) for v in _sh10), dir=[0, 1, 0], group="얼굴",
              marks={id(mb): [[float(v) for v in br.hole("h5")["pos"]] for _h_, br in _P10]}, recv=(mb,))
for h, _br_ in _P10:
    _b = s10.attach("8볼트", R_bf, {"p1": (mb, h)}, joinOrder=1)
    s10.recv("너트", R_nr, {"h1": (_b, "p1")}, joinOrder=2)
s10.cam = (0.0, 1.45, False, None, None, None); s10.camSrc = "eye"

# ── 11 ── 교재 25쪽 11번(창고 5, 다리 2개를 눕혀 나란히): X = 1번 열 → 15번 열, Z = 책에서 가까운 쪽. 먼 다리(-Z)는 A줄, 가까운 다리(+Z)는 C줄에 22브라켓(거울).
#   39브라켓 3구 날개(h10·h12)를 프레임 밑면 1번 열 C·A(h1·h31)에, 22브라켓 h1·h2 를 15번·13번 열 밑면에. 5볼트 8개 모두 위에서, 너트 없음.
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 315프레임 2개를 눕혀 놓아요. 1번 열 밑에 39브라켓의 3구 날개를, 13·15번 열 밑에 22브라켓을 대고(두 다리는 거울) 위에서 5볼트 8개로 조여요."
_t = lambda n, h: _h(n, h)["len"]
_fz = partlib.get("315프레임")["size"][2] / 2 + float(_h("315프레임", "h2")["pos"][0] - _h("315프레임", "h1")["pos"][0])   # 두 다리 중심 ±(프레임 반폭 + 구멍 1칸)
_fy = partlib.get("22브라켓")["size"][1] + partlib.get("315프레임")["size"][1] / 2   # 22브라켓 아래 날개 끝이 바닥
fr_f = s11.place("315프레임", np.eye(3), (0, float(_fy), -float(_fz)))
fr_n = s11.place_next("315프레임", np.eye(3), "h1", fr_f, "h1", offset=(0, 0, 2 * float(_fz)))
R39 = cols(-Y, XL, Zf)          # 9구 면은 프레임 끝 바깥에서 위로, 3구 날개는 프레임 밑
R22b = cols(XL, -Y, -Zf)        # 수평 날개가 프레임 밑, 다른 날개는 15번 끝에서 아래로
for fr, h13, h15 in ((fr_f, "h43", "h45"), (fr_n, "h13", "h15")):
    s11.place_next("39브라켓", R39, "h10", fr, "h1", offset=tuple(float(v) for v in -Y * (_t("315프레임", "h1") + _t("39브라켓", "h10")) / 2), dir=[-1, 0, 0], joinOrder=1)
    s11.place_next("22브라켓", R22b, "h1", fr, h15, offset=tuple(float(v) for v in -Y * (_t("315프레임", h15) + _t("22브라켓", "h1")) / 2), dir=[1, 0, 0], joinOrder=1)
    for h in ("h31", "h1", h15, h13): s11.attach("5볼트", np.eye(3), {"p1": (fr, h)}, joinOrder=2)
s11.cam = (0.06, 0.65, False, None, None, None); s11.camSrc = "fit"

# ── 12 ── 교재 25쪽 12번: 11번의 두 다리를 세우고(11번 X→위, Y→앞, Z→+X) 22브라켓 윗날개 위에 건전지 케이스를 위에서 얹어 5볼트 4개(케이스 h13·h11 = +X, h26·h24 = -X ↔ 22브라켓 h3·h4)
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 다리 2개를 세워 놓고 22브라켓 윗날개 위에 건전지 케이스를 얹어 위에서 5볼트 4개로 조여요."
M12 = cols(Y, Zf, XL)
_near = [q for q in s11.parts if q.p[2] > 0]; _far = [q for q in s11.parts if q.p[2] < 0]
_cz = lambda h: float(np.array(_h("건전지 케이스", h)["pos"], float) @ cols(-XL, Y, -Zf).T @ np.array([1.0, 0, 0]))   # 케이스 구멍의 월드 X(케이스 중심 0)
_CASE_Z = float((cols(-XL, Y, -Zf) @ np.array(_h("건전지 케이스", "h13")["pos"], float))[2])   # 케이스 중심이 Z=0 일 때 h13 의 월드 Z
_legs = []
for _nm, _g, _hole in (("가까운 다리", _near, "h13"), ("먼 다리", _far, "h26")):
    _b22 = next(q for q in _g if q.n == "22브라켓")
    _h3p = M12 @ _b22.hole("h3")["pos"]
    _low = min(float((M12 @ q.p)[1] - np.abs((M12 @ q.R)[1]) @ (np.array(q.conn["size"], float) / 2)) for q in s11.parts)
    _sh = np.array([_cz(_hole) - _h3p[0], -_low, _CASE_Z - _h3p[2]])
    s12.move_made(Group(_nm, _g), M12, pivot=(0, 0, 0), shift=tuple(float(v) for v in _sh), hover=0.01, group=_nm, noGuide=True)
    _legs.append(_b22)
_bn, _bf = _legs
R_case = cols(-XL, Y, -Zf)
case = s12.place_next("건전지 케이스", R_case, "h13", _bn, "h3", offset=tuple(float(v) for v in Y * (_t("건전지 케이스", "h13") + _t("22브라켓", "h3")) / 2), dir=[0, 1, 0], joinOrder=1)   # 화살표는 guideMode="mates" 가 5볼트 결합에서 그린다(케이스 구멍 → 22브라켓)
for h in ("h13", "h11", "h26", "h24"): s12.attach("5볼트", np.eye(3), {"p1": (case, h)}, joinOrder=2)
print("12번 케이스↔22브라켓 구멍 어긋남(mm):", [round(float(np.linalg.norm((case.hole(c)["pos"] - br.hole(h)["pos"])[[0, 2]])), 2) for c, br, h in (("h13", _bn, "h3"), ("h11", _bn, "h4"), ("h26", _bf, "h3"), ("h24", _bf, "h4"))])
s12.cam = (0.55, 0.95, False, None, None, None); s12.camSrc = "eye"

# ── 13 ── 교재 26쪽 13번(뒤에서 +X 쪽·위): 20서포트 4개를 뒤집어(돌기 위) 케이스 날개 윗면에 세우고 날개 밑에서 5볼트(머리 아래). 케이스 h7·h1(+X), h20·h14(-X)
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 20서포트 4개를 돌기가 위로 가게 케이스 양쪽 날개에 세우고, 날개 밑에서 5볼트 4개를 올려 조여요."
R_sp = cols(XL, -Y, -Zf); R_bu = R_sp       # 서포트 돌기 위 · 5볼트 머리 아래(돌기가 위로)
for h in ("h7", "h1", "h20", "h14"):
    s13.place_next("20서포트", R_sp, "h1", case, h, offset=tuple(float(v) for v in Y * (_t("건전지 케이스", h) + _t("20서포트", "h1")) / 2), dir=[0, 1, 0], joinOrder=1)   # 화살표는 5볼트 결합에서(mates): 볼트 → 날개 구멍 → 서포트
    s13.attach("5볼트", R_bu, {"p1": (case, h)}, dir=[0, -1, 0], joinOrder=2)
s13.cam = (2.3, 0.8, False, None, None, None); s13.camSrc = "eye"

# ── 14 ── 교재 26쪽 14번(뒤에서 +X 쪽·위): 몸통(1~10번 부품 전부)을 위에서 내려 다리의 20서포트 돌기 4개를 메인프레임 구멍에 지나게 하고 윗면에서 너트(넓은 면 아래)
#   케이스 h7 의 서포트 → 메인프레임 h3, h1 → h6, h20 → h107, h14 → h110. 서포트 몸통 윗면(돌기 뿌리) = 메인프레임 밑면.
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 몸통을 위에서 내려 다리 위 20서포트 돌기 4개를 메인프레임 구멍에 끼우고, 위에서 너트(넓은 면이 판 쪽) 4개로 조여요."
_sp14 = [q for q in s13.parts if q.n == "20서포트"]          # 13번에서 세운 순서 = 케이스 h7, h1, h20, h14
_H14 = ("h3", "h6", "h107", "h110")
_peg = [sp.peg("p1") for sp in _sp14]
_root = [p["pos"] - Y * p["len"] / 2 for p in _peg]           # 서포트 몸통 윗면
_d14 = [r - (pl.hole(h)["pos"] - Y * pl.hole(h)["len"] / 2) for r, h in zip(_root, _H14)]
_sh14 = np.mean(_d14, axis=0)
print("14번 서포트↔메인프레임 구멍 4곳 어긋남(mm):", {h: round(float(np.linalg.norm(d - _sh14)), 2) for h, d in zip(_H14, _d14)})
s14.move_made(Group("몸통", [q for st in A.steps[:10] for q in st.parts]), np.eye(3), pivot=(0, 0, 0), shift=tuple(float(v) for v in _sh14), dir=[0, 1, 0], group="몸통",
              marks={id(pl): [[float(v) for v in p["pos"] + Y * p["len"] / 2] for p in _peg]}, recv=(pl,))
for h, sp in zip(_H14, _sp14): s14.place_rest("너트", np.eye(3), "h1", pl, h, toward=(0, 1, 0), via=(sp, "p1"), dir=[0, 1, 0], recv=True, joinOrder=2)   # 너트는 판 윗면에 — 면 규칙으로 계산(recv 는 서포트 돌기 뿌리(판 속)에 앉힌다)
# 너트는 몸통 다음에 — 뜬 메인프레임보다 위에서 시작한다(auto_hover 는 옮기는 묶음이 제자리에서 겹칠 때만 비켜 주는데 너트는 판 윗면에 닿기만 해서, 같은 식(묶음 띄움 + 길이 + MIN_GAP)으로 여기서 계산)
_g14 = next(iter(s14.kw["moveMade"].values()))["hover"]
for q in s14.parts: q.extra["hover"] = round(_g14 + mv._len_along(q, Y) + _hc.MIN_GAP, 1)
s14.cam = (2.18, 0.78, False, None, None, None); s14.camSrc = "fit"

# ── 15 ── 교재 27쪽 15번: 케이블 연결(새 부품 없음). 케이블 줄은 met01 13번과 같은 형식(bands: 짧은 토막선·좌우 색 띠·단자 테두리·모드 불).
#   로봇 왼쪽 = +X. 메인보드는 앞(+Z)을 보므로 L 커넥터(부품 x -21.5)는 -X 쪽 — 왼쪽 모터(+X) = L(빨강), 오른쪽 모터(-X) = R(파랑). 검정 선이 아래(버튼 쪽).
s15 = SKEL[14]   # noPart 뼈대 그대로(새 부품 없음)
s15.note = "[교재 15] 전원 케이블을 연결하고, 왼쪽·오른쪽 DC모터 케이블을 메인보드의 같은 쪽 커넥터(L·R)에 검정 선이 아래로 오게 꽂아요."
s15.cam = (0.55, 1.17, False, None, None, None); s15.camSrc = "eye"
def _smooth(P, n=7):
    P = [np.array(a, float) for a in P]; Q = [P[0]] + P + [P[-1]]; out = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [[round(float(v), 2) for v in q] for q in out + [P[-1]]]
def _band(P, r, color): return {"pts": P, "closed": False, "r": r, "color": color}
on_mb = lambda x, y, z: mb.p + R_mb @ np.array([x, y, z], float)
cables = []
BLK, WHT = 0x111214, 0xffffff                                   # 메타 DC모터선 = 검정·흰색 2선 + 2핀(부품규격.md)
seg = lambda P, r, c: [_band([[round(float(v), 2) for v in a_], [round(float(v), 2) for v in b_]], r, c) for a_, b_ in zip(P, P[1:])]
for mo, lx, col in ((moL, -21.5, 0xe0182d), (moR, 21.5, 0x2563eb)):      # 왼쪽 모터 = L(빨강 띠), 오른쪽 = R(파랑 띠)
    out = mo.R @ np.array([1.0, 0, 0])                                   # 선이 모터에서 나가는 쪽(뒤)
    for dz, o, wc in ((1.3, -1.0, BLK), (-1.3, 1.0, WHT)):               # 검정 선이 아래(부품 +z = 버튼 쪽)
        z = -7.5 + dz
        w = [on_mb(lx, 9, z), on_mb(lx, 13, z), on_mb(lx - 4, 15, z + 6), on_mb(lx - 7, 14, z + 16)]
        cables += seg([on_mb(lx, 4, z), w[0]], 1.2, 0x161616) + seg(w, 0.9, wc)       # 꽂힌 2핀 플러그 + 짧은 선
        e = mo.p + mo.R @ np.array([31.0, -15.5, -1.44 * o])             # 모터 부품의 선 토막 끝(make-metasky-parts pinWire)
        cables += seg([e, e + out * 16], 0.9, wc)
    cables += seg([on_mb(lx - 1.6, 13.8, -7.5 + 2.4), on_mb(lx - 3.2, 14.6, -7.5 + 4.8)], 2.6, col)   # 색 띠(보드 쪽)
    z_ = mo.p + mo.R @ np.array([31.0, -15.5, 0])
    cables += seg([z_ + out * 6, z_ + out * 10], 2.6, col)               # 색 띠(모터 쪽)
    c_ = [on_mb(lx + dx, 6.3, -7.5 + dz) for dx, dz in ((-3.4, -3.0), (3.4, -3.0), (3.4, 3.0), (-3.4, 3.0))]
    cables += seg(c_ + c_[:1], 0.45, col)                                # 단자 테두리
j = on_mb(-9.5, 1.5, 35.5)                                               # BAT 구멍(버튼 쪽 옆면) → 건전지 케이스 뒤쪽
# 양 끝 짧은 선만(긴 중간 선은 그리지 않는다): 메인보드 쪽 = 플러그에서 케이스 위까지, 케이스 쪽 = 케이스 뒤에서 나온 토막
for w_ in ([j + (0, -6, 4), j + (0, -11, 7), j + (1, -13, 4), j + (4, -12, -6)], [j + (9.5, -11, -66), j + (9.5, -13, -73), j + (9.5, -19, -73), j + (9.5, -23, -69)]):
    cables.append(_band(_smooth(w_), 1.4, 0x111111))
for a_, b_ in ((j + (0, 1, 0), j + (0, -6, 0)), (j + (0, -6, 0), j + (0, -6, 4))):   # ㄱ자 플러그(앞에서 보이게 앞으로 꺾임)
    cables += seg([a_, b_], 2.2, 0x111111)
# 작동방법 = 2번 모드(교재 28쪽) — 메인보드 모드칸 왼쪽에서 두 번째 회색 칸(부품 x -5.5·z -15.5) 파랑
cables += seg([on_mb(-5.5 - 1.6, 6.3, -15.5), on_mb(-5.5 + 1.6, 6.3, -15.5)], 1.45, 0x29a9e0)
s15.kw["bands"] = cables; s15.kw["madeNoPart"] = True
s15.kw["bookMark"] = {"type": "caution", "label": "모터선 왼쪽 L(빨강) · 오른쪽 R(파랑) · 검정 선 아래"}
A.meta["finalBands"] = list(cables); A.meta["finalSlot"] = 0

_HIDE = {3: [1, 2], 5: [1, 2, 3, 4], 6: [1, 2, 3, 4], 9: [1, 2, 3, 4, 5, 6, 7, 8], **{n: list(range(1, 11)) for n in (11, 12, 13)}}   # 04 창고 정리: 안 보이는 앞 번호
_SHOW = {4: [3], 7: [5, 6], 10: [9], 14: [11, 12, 13]}   # 불러와 합치는 번호
for _i, _v in _HIDE.items(): A.steps[_i - 1].kw["hideMade"] = {str(k): "%d번(다른 창고)" % k for k in _v}
for _i, _v in _SHOW.items(): A.steps[_i - 1].kw["showMade"] = _v
import stepchecks_meta; stepchecks_meta.apply(A, "met02")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
# 15번과 완성 화면: 앞발과 뒷바퀴가 같이 바닥에 닿게 X 축으로 기울인다 — 책 완성 사진의 로봇이 뒤로 13도쯤 기울어 서 있다(카메라 풀이, 2026-12-30). 15번 그림은 완성 사진을 1.84배 확대한 같은 그림이다. 14번 그림은 기울지 않았다(roll 2.2도). 계산은 met01 과 같다
import stepchecks_meta as sc_
def _low(th):   # (바퀴 가장 낮은 y, 나머지 가장 낮은 y)
    M_ = np.array([[1, 0, 0], [0, np.cos(th), -np.sin(th)], [0, np.sin(th), np.cos(th)]]); w_, o_ = [], []
    for q in A.parts:
        if not q.conn or not q.conn.get("size"): continue
        p_, R_ = (np.array(v, float) for v in sc_.pose_at(A, q, len(A.steps)))
        R_ = M_ @ R_; p_ = M_ @ p_; sz = np.array(q.conn["size"], float) / 2
        if q.n == "작은바퀴": ax = R_[:, 1]; w_.append(p_[1] - (sz[1] * abs(ax[1]) + max(sz[0], sz[2]) * np.sqrt(max(0.0, 1 - ax[1] ** 2))))
        else: o_.append(p_[1] - np.abs(R_[1]) @ sz)
    return min(w_), min(o_), M_
_d = lambda th: _low(th)[0] - _low(th)[1]
_th = min((t for t in np.radians(np.arange(-45, 45.05, 0.1)) if abs(_d(t)) < 0.3), key=abs)
_w, _o, _Mx = _low(_th)
A.meta["xform"] = [{"at": len(A.steps), "m": [[round(float(v), 6) for v in r] for r in _Mx], "t": [0.0, round(float(-min(_w, _o)), 2), 0.0]}]
print("완성 기울임(도):", round(float(np.degrees(_th)), 1), "t", A.meta["xform"][0]["t"])
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.meta["lift"] = {k: v for k, v in A.meta["lift"].items() if not 14 <= int(k) <= len(A.steps)}   # 14번부터는 다리로 바닥에 선다 — 다리가 없던 10번의 올림(41mm)을 이어받지 않는다
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met02_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met02_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
