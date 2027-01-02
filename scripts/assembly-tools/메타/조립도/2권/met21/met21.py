# 메타 2권 배틀로봇 파워봇(교재 137~145쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 24개 종류):
#   22브라켓 6
#   115프레임 3
#   315프레임 4
#   5볼트 32
#   8볼트 34
#   DC모터 2
#   40서포트 4
#   서보모터 1
#   17프레임 5
#   너트 49
#   10서포트 8
#   111프레임 1
#   모터 혼 1
#   링크볼트 2
#   135브라켓 7
#   메인프레임 2
#   20서포트 4
#   경첩 2
#   23브라켓 1
#   중간바퀴 2
#   32모터볼트 2
#   건전지 케이스 1
#   메인보드1 1
#   리모컨 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib_meta.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib_meta import *
import moves_meta as mv

A = Asm("met-2-met21", "배틀로봇 파워봇", "교재 137~145쪽 · 배틀로봇 파워봇 (1~25단계)", camera={"target": [0, 30, 0], "radius": 380, "theta": 0.75, "phi": 0.85},
        listNote="리모컨은 조립하지 않는 부품이에요. 번호 조립은 아직 시작 전이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met21_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met21_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 137, 2: 137, 3: 137, 4: 138, 5: 138, 6: 138, 7: 139, 8: 139, 9: 139, 10: 140, 11: 140, 12: 140, 13: 141, 14: 141, 15: 141, 16: 142, 17: 142, 18: 142, 19: 143, 20: 143, 21: 143, 22: 144, 23: 144, 24: 144, 25: 145}
_USED = {1: '22브라켓 2, 115프레임 1, 315프레임 2, 5볼트 2, 8볼트 2', 2: '22브라켓 2, 115프레임 1, 5볼트 2, 8볼트 2', 3: 'DC모터 2, 5볼트 8', 4: '40서포트 4', 5: '서보모터 1, 17프레임 2, 8볼트 4, 너트 4', 6: '22브라켓 2, 5볼트 4', 7: '5볼트 4', 8: '115프레임 1, 10서포트 2, 5볼트 2', 9: '너트 2', 10: '111프레임 1, 17프레임 1, 모터 혼 1, 링크볼트 1, 8볼트 1, 너트 2', 11: '8볼트 1', 12: '17프레임 2, 135브라켓 2, 8볼트 4, 너트 4', 13: '메인프레임 1, 8볼트 4, 너트 4', 14: '10서포트 4, 135브라켓 2, 5볼트 4, 8볼트 2, 너트 2', 15: '315프레임 2, 20서포트 2, 5볼트 2, 8볼트 2, 너트 2', 16: '20서포트 2, 경첩 2, 5볼트 2, 8볼트 2, 너트 2', 17: '너트 4', 18: '메인프레임 1, 135브라켓 3, 8볼트 6, 너트 6', 19: '23브라켓 1, 10서포트 2, 5볼트 2, 너트 2', 20: '8볼트 4, 너트 4', 21: '링크볼트 1, 너트 1', 22: '중간바퀴 2, 32모터볼트 2, 너트 2', 23: '건전지 케이스 1, 너트 4', 24: '메인보드1 1, 너트 4', 25: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 1, 5: 2, 6: 2, 7: 1, 8: 3, 9: 1, 10: 4, 11: 1, 12: 5, 13: 5, 14: 5, 15: 5, 16: 5, 17: 1, 18: 6, 19: 6, 20: 1, 21: 1, 22: 1, 23: 1, 24: 1, 25: 1}
_HIST = {5: '새 묶음은 창고 2에서 시작', 7: '창고 2 묶음을 불러와 창고 1 묶음과 합침', 8: '새 묶음은 창고 3에서 시작', 9: '창고 3 묶음을 불러와 창고 1 묶음과 합침', 10: '새 묶음은 창고 4에서 시작', 11: '창고 4 묶음을 불러와 창고 1 묶음과 합침', 12: '새 묶음은 창고 5에서 시작', 17: '창고 5 묶음을 불러와 창고 1 묶음과 합침', 18: '새 묶음은 창고 6에서 시작', 20: '창고 6 묶음을 불러와 창고 1 묶음과 합침'}
for _n in range(1, 26):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
SKEL = A.steps
# ── 04 창고 정리 — 번호마다 책 그림에 없는 앞 번호는 숨기고(hideMade), 합치는 번호에는 합쳐 오는 번호를 적는다(showMade) ──
_HIDE = {5: range(1, 5), 6: range(1, 5), 8: range(1, 8), 10: range(1, 10), 12: range(1, 12), 13: range(1, 12), 14: range(1, 12), 15: range(1, 12), 16: range(1, 12), 18: range(1, 18), 19: range(1, 18)}
_SHOW = {7: (5, 6), 9: (8,), 11: (10,), 17: range(12, 17), 20: (18, 19)}
for _n, _r in _HIDE.items(): A.steps[_n - 1].kw["hideMade"] = {str(_j): 1 for _j in _r}
for _n, _r in _SHOW.items(): A.steps[_n - 1].kw["showMade"] = [str(_j) for _j in _r]

# ── 1·2 공통 ── 315프레임 두 장(길이 = 앞뒤, 줄1 = 앞 +Z, 열 A = -X)을 115프레임이 잇는다. 볼트는 아래에서 위로(315 + 115 + 22브라켓 3겹).
#   315 구멍: 줄 r 의 열 A = h(30+r), 열 C = h r. 115 구멍 1·3 = 왼쪽 315 의 A·C, 13·15 = 오른쪽 315 의 A·C.
_R315 = rot_y(90)          # 로컬 x(긴 쪽) → 세계 -Z
_RUP = rot_x(180)          # 볼트 돌기가 위로(머리가 아래)
_R22L, _R22R = rot_y(180), np.eye(3)   # 22브라켓 세운 면이 바깥(-X / +X), 바닥 날개 2구멍이 115 위에

def _joint(sN, row):
    """315 의 줄 row 에 115프레임 1개 + 22브라켓 2개를 아래에서 올린 볼트 4개(바깥 5볼트, 안쪽 8볼트)로 조립. 반환: (왼쪽 안 8볼트, 오른쪽 안 8볼트, 왼쪽 브라켓, 오른쪽 브라켓).
    재생 순서 joinOrder = 115(1) → 22브라켓(2) → 볼트(3, 아래에서 위로)."""
    a, c = "h%d" % (30 + row), "h%d" % row
    b1 = sN.attach("5볼트", _RUP, {"p1": (_L315, a)}, joinOrder=3)   # 왼쪽 바깥(A)
    b2 = sN.attach("8볼트", _RUP, {"p1": (_L315, c)}, joinOrder=3)   # 왼쪽 안(C)
    b3 = sN.attach("8볼트", _RUP, {"p1": (_R315_, a)}, joinOrder=3)  # 오른쪽 안(A)
    b4 = sN.attach("5볼트", _RUP, {"p1": (_R315_, c)}, joinOrder=3)  # 오른쪽 바깥(C)
    w = sN.recv("115프레임", np.eye(3), {"h1": (b1, "p1"), "h3": (b2, "p1"), "h13": (b3, "p1"), "h15": (b4, "p1")}, dir=[0, 1, 0], against=(_L315, a), joinOrder=1)
    l = sN.recv("22브라켓", _R22L, {"h1": (b1, "p1"), "h2": (b2, "p1")}, dir=[0, 1, 0], against=(w, "h1"), holeThick=True, joinOrder=2)
    r = sN.recv("22브라켓", _R22R, {"h2": (b3, "p1"), "h1": (b4, "p1")}, dir=[0, 1, 0], against=(w, "h15"), holeThick=True, joinOrder=2)
    return b2, b3, l, r

# ── 1 ── 교재 139쪽 1번: 315프레임 2장 뒤 끝(줄15)에 115프레임 + 22브라켓 2 (5볼트 2·8볼트 2)
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 315프레임 두 장의 뒤 끝(줄 15)에 115프레임을 가로로 얹고, 양 끝 위에 22브라켓을 세운 면이 바깥을 보게 올린 뒤 아래에서 위로 볼트를 끼워요. 바깥 구멍은 5볼트, 안쪽 구멍은 8볼트예요."
_w = partlib.get("115프레임")["holes"]
_half = (_w[13]["pos"][0] - _w[1]["pos"][0]) / 2                      # 두 315 가운데 줄 사이 = 115 구멍 2 ↔ 14
_head = partlib.get("5볼트")["size"][1] - partlib.get("5볼트")["pegs"][0]["len"]   # 볼트 머리 두께(315 아래로 나온다)
_L315 = s1.place("315프레임", _R315, (-_half, _head + partlib.get("315프레임")["size"][1] / 2, 0))
_R315_ = s1.place_next("315프레임", _R315, "h1", _L315, "h1", (2 * _half, 0, 0))
j1 = _joint(s1, 15)
s1.cam = (0.21, 0.57, False, None, None, None); s1.camSrc = "fit"

# ── 2 ── 교재 139쪽 2번: 같은 315 두 장의 줄5에 115프레임 + 22브라켓 2 (5볼트 2·8볼트 2)
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 315프레임의 앞에서 다섯째 줄(5번)에 115프레임을 하나 더 가로로 얹고, 22브라켓을 1번처럼 올려 아래에서 위로 볼트를 끼워요. 바깥은 5볼트, 안쪽은 8볼트예요."
j2 = _joint(s2, 5)
s2.cam = (0.24, 0.63, False, None, None, None); s2.camSrc = "fit"

# ── 3 ── 교재 139쪽 3번: DC모터 2개를 22브라켓 4개의 세운 면 바깥에 대고 5볼트 8개(책 아이콘 "8")로. 축은 로봇 좌우 바깥(±X), 선 쪽(축 쪽 끝)은 뒤(-Z).
#   모터 로컬: 축 +y · 길이(귀) x ±25 · 귀 구멍 두 개 z ±5(세우면 위아래). 귀 두께 3 + 브라켓 1 = 5볼트 몸통 5(나사산이라 너트 없음).
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] DC모터 두 개를 22브라켓의 세운 면 바깥에 대고, 모터 축이 로봇 바깥(왼쪽·오른쪽)을 보게 해요. 선은 뒤쪽으로 빼고 5볼트 8개로 조여요."
_ML = np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], float)   # 로컬 x → -Z, y(축) → -X, z → +Y
_MR = np.array([[0, 1, 0], [0, 0, -1], [-1, 0, 0]], float)   # 로컬 x → -Z, y(축) → +X, z → -Y
def _motor(sN, R, out, br_front, br_back, mine, hole):
    """브라켓 세운 면 바깥에 모터 귀를 댄다(위치 = 브라켓 구멍 + (두 구멍 길이 합)/2 바깥) 뒤 귀 구멍 4곳에 5볼트. mine/hole = (모터 귀 구멍 4개, 브라켓 구멍 4개)."""
    _h = partlib.get("DC모터")["holes"]
    gap = (next(h["len"] for h in _h if h["id"] == mine[0]) + partlib.get("22브라켓")["holes"][2]["len"]) / 2
    o = np.array((out, 0, 0), float)
    hosts = [br_front, br_front, br_back, br_back]
    faces_ = [hosts[i].hole(hole[i]) for i in range(4)]
    m = sN.place_next("DC모터", R, mine[0], hosts[0], hole[0], tuple(o * gap), joinOrder=1)
    m.extra.update({"recv": True, "dir": [out, 0, 0], "marks": [rnd(f["pos"] + o * f["len"] / 2) for f in faces_]})
    for q in mine:
        sN.attach("5볼트", rot_z(-90 * out), {"p1": (m, q)}, joinOrder=3)
    return m
_motor(s3, _ML, -1, j2[2], j1[2], ("h3", "h2", "h5", "h4"), ("h3", "h4", "h3", "h4"))   # 왼쪽(-X): 앞(줄5) 아래·위, 뒤(줄15) 아래·위
_motor(s3, _MR, 1, j2[3], j1[3], ("h2", "h3", "h4", "h5"), ("h3", "h4", "h3", "h4"))    # 오른쪽(+X)

s3.cam = (-1.58, 0.92, False, None, None, None); s3.camSrc = "fit"

# ── 4 ── 교재 140쪽 4번: 1·2번에서 위로 튀어나온 8볼트 4개에 40서포트를 돌려 끼운다(암나사가 아래, 수나사가 위)
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 위로 튀어나온 8볼트 4개에 40서포트를 돌려 끼워요. 서포트의 튀어나온 나사가 위로 가게 해요."
for _b2, _b3, _l, _r in (j2, j1):
    for _bolt, _br in ((_b2, _l), (_b3, _r)):
        s4.recv("40서포트", rot_x(180), {"h1": (_bolt, "p1")}, dir=[0, 1, 0], against=(_br, "h2"), holeThick=True, joinOrder=1)
s4.cam = (-1.09, 0.4, False, None, None, None); s4.camSrc = "fit"

# ── 5~7 서보 묶음 자리 = 7번 결합에서 거꾸로 계산: 22브라켓 바닥 날개가 115 두 장의 구멍 7·9 위에 앉고, 그 세운 면 뒤(-X)에 17프레임, 그 뒤에 서보 귀
_X = np.array((1, 0, 0), float)
_RS = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float)   # 서보: 로컬 x(귀 길이·선) → +Z(앞), y(출력축) → +X, z → +Y
_RF = rot_z(-90)                                          # 17프레임: 구멍 줄 h1 → h7 이 아래로, 구멍 축 = X
_W1 = next(q for q in s1.parts if q.n == "115프레임")     # 뒤 115(315 줄15)
_W2 = next(q for q in s2.parts if q.n == "115프레임")     # 앞 115(315 줄5)
def _h(n, i): return next(h for h in partlib.get(n)["holes"] if h["id"] == i)
_bcx = _W1.hole("h7")["pos"][0] + _h("22브라켓", "h1")["pos"][0]                                 # 뒤집은 브라켓의 h1 = cx - 로컬 x
_bcy = _W1.hole("h7")["pos"][1] + _h("115프레임", "h7")["len"] / 2 + _h("22브라켓", "h1")["len"] / 2 - _h("22브라켓", "h1")["pos"][1]
_fx = _bcx - _h("22브라켓", "h3")["pos"][0] - (_h("22브라켓", "h3")["len"] + _h("17프레임", "h7")["len"]) / 2   # 프레임 = 브라켓 세운 면 뒤
_fy = _bcy + _h("22브라켓", "h3")["pos"][1] + _h("17프레임", "h7")["pos"][0]                    # 브라켓 h3 = 프레임 h7
_sp = (_fx - (_h("17프레임", "h1")["len"] + _h("서보모터", "h2")["len"]) / 2 - _h("서보모터", "h2")["pos"][1],
       _fy - _h("17프레임", "h1")["pos"][0] - _h("서보모터", "h2")["pos"][2],                    # 프레임 h1 = 서보 귀 위 구멍
       (_W1.p[2] + _W2.p[2]) / 2)

# ── 5 ── 서보 앞(출력축 쪽)에 17프레임 2개: 8볼트 4(머리 앞, 프레임 → 서보 귀) + 너트 4(귀 뒤)
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 새로 시작해요. 서보모터 영점을 먼저 잡고, 서보모터 앞면(축이 있는 면)의 귀에 17프레임 2개를 대요. 프레임의 1번·3번 구멍에 8볼트 4개를 앞에서 끼우고 뒤에서 너트로 조여요."
_srv = s5.place("서보모터", _RS, _sp)
_fr = []
for _hu, _hl in (("h2", "h3"), ("h4", "h5")):   # 뒤 귀, 앞 귀
    _gap = (_h("서보모터", _hu)["len"] + _h("17프레임", "h1")["len"]) / 2
    _f = s5.place_next("17프레임", _RF, "h1", _srv, _hu, (_gap, 0, 0), joinOrder=1)
    _f.extra.update({"recv": True, "thick": _h("17프레임", "h1")["len"], "dir": [1, 0, 0], "faceMarks": [rnd(_f.hole(q)["pos"] + _X * _h("17프레임", q)["len"] / 2) for q in ("h1", "h3")]})
    _fr.append(_f)
    for _fh, _sh in (("h1", _hu), ("h3", _hl)):
        _b = s5.attach("8볼트", rot_z(-90), {"p1": (_f, _fh)}, joinOrder=2)
        _g = _b.peg("p1"); _f.extra.setdefault("marks", []).append(rnd(_g["pos"] + _g["dir"] * _g["len"] / 2))   # 화살표 꼬리 = 걸리는 8볼트 끝
        s5.place_rest("너트", rot_z(90), "h1", _srv, _sh, toward=(-1, 0, 0), via=(_b, "p1"), dir=[-1, 0, 0], recv=True, holeFace=True, joinOrder=3)
s5.cam = (1.57, 1.45, False, None, None, None); s5.camSrc = "eye"

# ── 6 ── 22브라켓 2: 17프레임의 5번·7번 구멍, 5볼트 4(머리는 프레임 뒤, 브라켓은 앞)
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 서보모터 방향에 주의해요. 17프레임의 긴 쪽 끝(5번·7번 구멍)에 22브라켓을 하나씩, 날개가 출력축 쪽을 보게 대고 뒤에서 5볼트 4개로 조여요."
_br = []
for _f in _fr:
    _b1 = s6.attach("5볼트", rot_z(90), {"p1": (_f, "h7")}, joinOrder=2)
    _b2 = s6.attach("5볼트", rot_z(90), {"p1": (_f, "h5")}, joinOrder=2)
    _br.append(s6.recv("22브라켓", rot_y(180), {"h3": (_b1, "p1"), "h4": (_b2, "p1")}, dir=[1, 0, 0], against=(_f, "h7"), holeThick=True, joinOrder=1))
s6.cam = (-2.2, 1.05, False, None, None, None); s6.camSrc = "eye"

# ── 7 ── 서보 묶음을 차체에 내려놓고 5볼트 4(아래에서 위로: 115 구멍 7·9 → 브라켓)
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 차체를 뒤집어 놓고 서보모터 묶음을 합쳐요. 22브라켓의 날개를 115프레임 두 개의 7번·9번 구멍에 맞추고 5볼트 4개로 조여요."
for _w in (_W1, _W2):
    for _q in ("h7", "h9"):
        s7.attach("5볼트", _RUP, {"p1": (_w, _q)}, joinOrder=2)
s7.move_made(Group("서보묶음", list(s5.parts) + list(s6.parts)), np.eye(3), pivot=(0, 0, 0), dir=[0, 1, 0], group="서보묶음", marks="auto", recv=_br)
s7.cam = (0.3, 0.69, False, None, None, None); s7.camSrc = "fit"

# ── 8 ── 115프레임 + 10서포트 2(구멍 1·15) + 5볼트 2. 9번에서 315 앞 끝(줄1) 아래에 붙을 자리에 바로 만든다(서포트 수나사가 위)
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 새로 시작해요. 115프레임의 1번·15번 구멍에 10서포트를 대고 5볼트 2개로 조여요. 책처럼 뒤집어 놓고 만들어요."
_wy = _L315.p[1] - partlib.get("315프레임")["size"][1] / 2 - _h("10서포트", "h1")["len"] - partlib.get("115프레임")["size"][1] / 2
_W8 = s8.place("115프레임", rot_y(180), (_W1.p[0], _wy, _L315.hole("h1")["pos"][2]))
for _q in ("h1", "h15"):
    _b = s8.attach("5볼트", _RUP, {"p1": (_W8, _q)}, joinOrder=2)
    s8.recv("10서포트", rot_x(180), {"h1": (_b, "p1")}, dir=[0, 1, 0], against=(_W8, _q), holeThick=True, joinOrder=1)
s8.cam = (0.0, 1.0, False, None, None, None); s8.camSrc = "eye"

# ── 9 ── 교재 139쪽 9번: 8번 묶음을 315 앞 끝(줄1) 아래에서 올려 서포트 수나사를 A·C 바깥 구멍에 끼우고 위에서 너트 2
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 만들어 둔 115프레임을 합쳐요. 10서포트의 나사를 315프레임 앞 끝의 바깥 구멍에 아래에서 끼우고 위에서 너트 2개로 조여요."
s9.move_made(Group("앞연결", list(s8.parts)), np.eye(3), pivot=(0, 0, 0), dir=[0, -1, 0], group="앞연결", marks="auto")
_sups = [q for q in s8.parts if q.n == "10서포트"]
for _sp9 in _sups:
    _host = (_L315, "h31") if _sp9.p[0] < 0 else (_R315_, "h1")   # 왼쪽 바깥(A) / 오른쪽 바깥(C)
    s9.place_rest("너트", np.eye(3), "h1", _host[0], _host[1], toward=(0, 1, 0), via=(_sp9, "p1"), dir=[0, 1, 0], recv=True, holeFace=True, joinOrder=2)
s9.cam = (0.0, 1.0, False, None, None, None); s9.camSrc = "eye"

# ── 10 ── 교재 140쪽 10번(창고 4): 17프레임 한쪽 끝에 111프레임(위)을 링크볼트+너트, 반대 끝에 모터 혼(아래, 턱이 프레임 쪽·보스가 아래)을 8볼트+너트
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 새로 시작해요. 17프레임 끝 아래에 111프레임을 대고 링크볼트로 헐겁게 잇고 아래에서 너트를 끼워요. 17프레임 반대쪽 끝 아래에 모터 혼을 대고(방향 주의) 위에서 8볼트, 아래에서 너트로 조여요. ※ 111프레임 위치는 책과 다를 수 있으니 주의해요."
_f17 = s10.place("17프레임", np.eye(3), (0, 0, 0))                                   # h1 = 링크 끝, h7 = 혼 끝
_f111 = s10.place_next("111프레임", rot_y(-90), "h1", _f17, "h1", (0, -(_h("111프레임", "h1")["len"] + _h("17프레임", "h1")["len"]) / 2, 0), joinOrder=1)   # 사용자 2027-01-02: 책은 111이 위 — 21번 틈 때문에 17의 반대 면에 댐
_lk = s10.attach("링크볼트", np.eye(3), {"p1": (_f17, "h1")}, joinOrder=2)
s10.recv("너트", rot_x(180), {"h1": (_lk, "p1")}, dir=[0, -1, 0], against=(_f111, "h1"), holeThick=True, joinOrder=3)
_hb = s10.attach("8볼트", np.eye(3), {"p1": (_f17, "h7")}, joinOrder=2)
_horn = s10.recv("모터 혼", rot_z(180), {"h1": (_hb, "p1")}, dir=[0, -1, 0], against=(_f17, "h7"), holeThick=True, joinOrder=1)
s10.recv("너트", rot_x(180), {"h1": (_hb, "p1")}, dir=[0, -1, 0], against=(_horn, "h1"), holeThick=True, joinOrder=3)
s10.cam = (0.79, 0.6, False, None, None, None); s10.camSrc = "eye"

# ── 11 ── 교재 140쪽 11번: 10번 묶음의 혼 육각 홈(h3)을 서보 출력축(+X)에 씌우고 8볼트 1. 팔 각도 33° = 책 11 오른쪽 그림에 카메라를 맞춰 읽은 값(111은 17과 직각 그대로)
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 만들어 둔 팔을 합쳐요. 모터 혼을 서보모터 축에 씌우고 8볼트 1개로 조여요."
_a = np.radians(33)
_d11 = np.array((0, -np.cos(_a), -np.sin(_a)))                                        # 17프레임 링크 끝 → 혼 끝
_R11 = np.column_stack([_d11, (1, 0, 0), np.cross(_d11, (1, 0, 0))])
_pv = _horn.hole("h3")["pos"]
s11.move_made(Group("팔", list(s10.parts)), _R11, pivot=_pv, shift=_srv.peg("p1")["pos"] - _pv, dir=[1, 0, 0], group="팔", marks="auto", hover=4.5)   # 앞 DC모터까지 틈 9mm: 60 이면 팔이 모터를 뚫고 온다(겹침 검사 2027-01-02). 6 = 혼 육각 홈 5mm 를 벗어나는 거리
s11.attach("8볼트", rot_z(-90), {"p1": (_f17, "h5")}, joinOrder=2, hover=30)   # 멀리서 따로 들어온다(사용자 2027-01-02)
s11.cam = (1.97, 0.96, False, None, None, None); s11.camSrc = "eye"

# ── 12~16 ── 창고 5: 뒤 메인프레임 묶음. 책처럼 메인프레임을 눕혀 둔다(열 1~12 = -X→+X, 줄 A~H = -Z→+Z, 위 = +Y). 17번에서 통째로 돌려 얹는다.
#   135브라켓: 3구 날개(h3~h5)를 판 밑에 평평하게, 2구 날개(h1·h2)는 45°. 뒤 것은 위·바깥(-Z)으로, 앞 것은 아래·앞(+Z)으로.
def _cols(*c): return np.array(c, float).T
def _tail(part, bolt, hole):   # 안내 화살표: 꼬리 = 걸리는 볼트 끝, 끝 = 움직이는 부품 구멍의 면
    g = bolt.peg("p1"); h = part.hole(hole)
    part.extra["thick"] = h["len"]
    part.extra.setdefault("marks", []).append(rnd(g["pos"] + g["dir"] * g["len"] / 2))
    part.extra.setdefault("faceMarks", []).append(rnd(h["pos"] + np.array(part.extra["dir"]) * h["len"] / 2))
_q = 0.5 ** 0.5
_BRB = _cols((0, _q, -_q), (0, _q, _q), (1, 0, 0))     # 뒤 브라켓(h3→h5 = +Z)
_BRF = _cols((0, -_q, _q), (0, -_q, -_q), (1, 0, 0))   # 앞 브라켓(h3→h5 = -Z)
_T17 = (_h("135브라켓", "h5")["len"] + _h("17프레임", "h1")["len"]) / 2
_TMF = (_h("135브라켓", "h5")["len"] + _h("메인프레임", "h1")["len"]) / 2

# ── 12 ── 17프레임 1·3번 구멍 밑에 135브라켓 3구 날개, 8볼트 4(아래에서) + 너트 4
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 새로 시작해요. 17프레임의 1번·3번 구멍 아래에 135브라켓의 구멍 3개짜리 날개를 대고, 8볼트를 아래에서 끼워 너트로 조여요. 2개를 만들어요."
_arms = []
_span = float(_h("메인프레임", "h117")["pos"][0] - _h("메인프레임", "h105")["pos"][0])   # 두 프레임 사이 = 메인프레임 1열 ↔ 12열
for _side in (0, 1):
    _f = s12.place("17프레임", rot_y(-90), (0, 0, 0)) if not _side else s12.place_next("17프레임", rot_y(-90), "h1", _arms[0][0], "h1", (_span, 0, 0))
    _b = s12.place_next("135브라켓", _BRB, "h5", _f, "h3", (0, -_T17, 0), joinOrder=1)
    _b.extra.update({"recv": True, "dir": [0, -1, 0]})
    _g = [_f, _b]
    for _bh, _fh in (("h3", "h1"), ("h5", "h3")):
        _bt = s12.attach("8볼트", _RUP, {"p1": (_b, _bh)}, joinOrder=2); _tail(_b, _bt, _bh)
        _n = s12.place_rest("너트", np.eye(3), "h1", _f, _fh, toward=(0, 1, 0), via=(_bt, "p1"), dir=[0, 1, 0], recv=True, holeFace=True, joinOrder=3)
        _g += [_bt, _n]
    _arms.append(_g)
s12.cam = (0.75, 0.75, False, None, None, None); s12.camSrc = "eye"

# ── 13 ── 메인프레임 뒤(줄 A·B) 두 모서리 밑에 17프레임 5·7번 구멍, 8볼트 4(위에서) + 너트 4
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 메인프레임의 뒤쪽 두 모서리 아래에 12번 프레임의 5번·7번 구멍을 맞추고, 8볼트를 아래에서 위로 끼우고 위에서 너트로 조여요. 브라켓은 바깥 위로 꺾여요."
_fl, _fr13 = _arms[0][0], _arms[1][0]
_mf = s13.place_next("메인프레임", np.eye(3), "h105", _fl, "h5", (0, (_h("메인프레임", "h1")["len"] + _h("17프레임", "h5")["len"]) / 2, 0), joinOrder=1)
_mf.extra["noGuide"] = True   # 책 13: 바탕판은 가만히 있고 12번 팔이 옆에서 들어온다
# 사용자 2027-01-02: 볼트는 아래에서 위로, 결합되는 팔 프레임은 결합 전에도 볼트와 너트 사이(아래에서 올라옴)
s13.move_made(Group("왼쪽뒤팔", _arms[0]), np.eye(3), pivot=(0, 0, 0), dir=[0, -1, 0], group="왼쪽뒤팔", marks="auto")
s13.move_made(Group("오른쪽뒤팔", _arms[1]), np.eye(3), pivot=(0, 0, 0), dir=[0, -1, 0], group="오른쪽뒤팔", marks="auto")
_bolts13 = []
for _f, _pairs in ((_fl, (("h105", "h5"), ("h92", "h7"))), (_fr13, (("h117", "h5"), ("h104", "h7")))):
    for _m, _fh in _pairs:
        _bt = s13.attach("8볼트", rot_x(180), {"p1": (_f, _fh)}, joinOrder=2); _bolts13.append(_bt)
        s13.place_rest("너트", np.eye(3), "h1", _mf, _m, toward=(0, 1, 0), via=(_bt, "p1"), dir=[0, 1, 0], recv=True, holeFace=True, joinOrder=3)
s13.cam = (0.75, 0.65, False, None, None, None); s13.camSrc = "eye"

# ── 14 ── 10서포트 4(뒤 A줄 3·10열, 앞 G줄 3·10열) + 5볼트 4(아래에서), 앞 135브라켓 2(H·G줄 밑) + 8볼트 2(H줄, 위에서) + 너트 2
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 메인프레임 위에 10서포트 4개를 세워요(5볼트는 아래에서). 앞쪽 두 곳에는 135브라켓을 아래에 대고 서포트 볼트를 함께 끼워요. 브라켓의 다른 구멍은 8볼트를 위에서 끼우고 너트로 조여요."
for _m in ("h107", "h115"):   # 뒤 서포트
    _bt = s14.attach("5볼트", _RUP, {"p1": (_mf, _m)}, joinOrder=3)
    s14.recv("10서포트", rot_x(180), {"h1": (_bt, "p1")}, dir=[0, 1, 0], against=(_mf, _m), holeThick=True, joinOrder=2)
_brf = []
for _g14, _h14 in (("h16", "h3"), ("h24", "h11")):   # (G줄, H줄)
    _b = s14.place_next("135브라켓", _BRF, "h5", _mf, _g14, (0, -_TMF, 0), joinOrder=1)
    _b.extra.update({"recv": True, "dir": [0, -1, 0]})
    _brf.append(_b)
    _bt = s14.attach("5볼트", _RUP, {"p1": (_b, "h5")}, joinOrder=3)
    s14.recv("10서포트", rot_x(180), {"h1": (_bt, "p1")}, dir=[0, 1, 0], against=(_mf, _g14), holeThick=True, joinOrder=2)
    _bt = s14.attach("8볼트", np.eye(3), {"p1": (_mf, _h14)}, joinOrder=2); _tail(_b, _bt, "h3")
    s14.place_rest("너트", rot_x(180), "h1", _b, "h3", toward=(0, -1, 0), via=(_bt, "p1"), dir=[0, -1, 0], recv=True, holeFace=True, joinOrder=3)
s14.cam = (0.4, 0.75, False, None, None, None); s14.camSrc = "eye"

# ── 15 ── 315프레임 2: 앞 브라켓 2구 날개 바깥 면에 바깥 열의 1·3번 줄. 20서포트 2(3번 줄) + 5볼트 2(브라켓 뒤에서) + 8볼트 2(1번 줄, 앞에서) + 너트 2
_N = np.array((0, _q, _q))             # 다리(315) 바깥 면 법선
_V = np.array((0, -_q, _q))            # 다리가 내려가는 방향
_R315L = _cols(_V, _N, np.cross(_V, _N))
def _ry(to): return _cols((1, 0, 0), to, np.cross((1, 0, 0), to))   # 부품 +y → to
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 315프레임 2개를 앞 브라켓의 날개에 비스듬히 붙여요. 바깥 줄 1번 구멍은 8볼트와 너트, 3번 구멍은 20서포트와 5볼트로 조여요."
_legs = []
for _b, (_r1, _r3) in zip(_brf, (("h1", "h3"), ("h31", "h33"))):
    _b5 = s15.attach("5볼트", _ry(-_N), {"p1": (_b, "h2")}, joinOrder=2)
    _l = s15.recv("315프레임", _R315L, {_r3: (_b5, "p1")}, dir=list(_N), against=(_b, "h2"), holeThick=True, joinOrder=1)
    _bt = s15.attach("8볼트", _ry(_N), {"p1": (_l, _r1)}, joinOrder=2)
    s15.recv("너트", _ry(-_N), {"h1": (_bt, "p1")}, dir=list(-_N), against=(_b, "h1"), holeThick=True, joinOrder=3)
    s15.recv("20서포트", _ry(-_N), {"h1": (_b5, "p1")}, dir=list(_N), against=(_l, _r3), holeThick=True, joinOrder=3)
    _legs.append(_l)
s15.cam = (0.5, 0.95, False, [(-110, 110, 70), (180, 110, 70)], None, None); s15.camSrc = "eye"

# ── 16 ── 경첩 2: 315 아래 끝(15번 줄) 뒷면. 20서포트 2(바깥 열) + 5볼트 2(뒤에서) + 8볼트 2(안쪽 열, 앞에서) + 너트 2
_RHG = _cols((-1, 0, 0), _N, -_V)       # 경첩 축 = 좌우, 붙는 날개(+z)가 다리 위쪽
_TH = (_h("경첩", "h1")["len"] + _h("315프레임", "h1")["len"]) / 2
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 315프레임 아래 끝 뒤에 경첩을 대요. 바깥 구멍은 20서포트와 5볼트, 안쪽 구멍은 8볼트와 너트로 조여요."
for _l, (_out, _in, _ho, _hi) in zip(_legs, (("h15", "h45", "h3", "h1"), ("h45", "h15", "h1", "h3"))):
    _hg = s16.place_next("경첩", _RHG, _ho, _l, _out, tuple(-_N * _TH), joinOrder=1)
    _hg.extra.update({"recv": True, "dir": list(-_N)})
    _b5 = s16.attach("5볼트", _ry(-_N), {"p1": (_hg, _ho)}, joinOrder=2); _tail(_hg, _b5, _ho)
    _bt = s16.attach("8볼트", _ry(_N), {"p1": (_l, _in)}, joinOrder=2)
    s16.recv("너트", _ry(-_N), {"h1": (_bt, "p1")}, dir=list(-_N), against=(_hg, _hi), holeThick=True, joinOrder=3)
    s16.recv("20서포트", _ry(-_N), {"h1": (_b5, "p1")}, dir=list(_N), against=(_l, _out), holeThick=True, joinOrder=3)
s16.cam = (0.25, 1.15, False, None, None, None); s16.camSrc = "eye"

# ── 17 ── 창고 5 묶음(메인프레임·다리)을 X축 -45° 돌려 315를 수평으로(경첩 쪽 = 앞 +Z), 40서포트 4개 위에 안쪽 열 3·13번 줄을 끼우고 위에서 너트 4
s17 = SKEL[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 만들어 둔 묶음을 합쳐요. 315프레임 안쪽 줄의 3번·13번 구멍을 40서포트의 나사에 끼우고 위에서 너트 4개로 조여요. 경첩이 앞쪽이에요."
_s40 = sorted((q for q in s4.parts if q.n == "40서포트"), key=lambda q: (q.p[0] > 0, q.p[2]))   # 왼쪽 뒤·앞, 오른쪽 뒤·앞
_ll, _lr = _legs                                                              # 왼쪽(-X)·오른쪽(+X) 다리
_seat = [(_ll, "h33"), (_ll, "h43"), (_lr, "h3"), (_lr, "h13")]
_g = _s40[0].peg("p1"); _pv = _ll.hole("h33")["pos"]
s17.move_made(Group("뒤판", [p for s in (s12, s13, s14, s15, s16) for p in s.parts]), rot_x(-45), pivot=tuple(_pv),
              shift=tuple(_g["pos"] + _g["dir"] * (_ll.hole("h33")["len"] - _g["len"]) / 2 - _pv), dir=[0, 1, 0], group="뒤판", marks="auto", recv=_s40)
for _sp17, (_l, _hn) in zip(_s40, _seat):
    s17.place_rest("너트", np.eye(3), "h1", _l, _hn, toward=(0, 1, 0), via=(_sp17, "p1"), dir=[0, 1, 0], recv=True, holeFace=True, joinOrder=2)
s17.cam = (1.1, 0.85, False, None, None, None); s17.camSrc = "eye"

# ── 18 ── 창고 6: 둘째 메인프레임 위 A·B줄 1·가운데·12열에 135브라켓 3(2구 날개를 판에, 3구 날개는 뒤(-Z)·위로) + 8볼트 6(아래에서) + 너트 6
s18 = SKEL[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] 새로 시작해요. 메인프레임의 A·B줄 왼쪽 끝·가운데·오른쪽 끝에 135브라켓의 구멍 2개짜리 날개를 올리고, 8볼트를 아래에서 끼워 너트 6개로 조여요. 긴 날개는 뒤쪽 위로 서요."
_mf2 = s18.place("메인프레임", np.eye(3), (0, 0, 0))
for _ma, _mb in (("h105", "h92"), ("h111", "h98"), ("h117", "h104")):   # A줄, B줄
    _b = s18.place_next("135브라켓", rot_y(-90), "h1", _mf2, _ma, (0, _TMF, 0), joinOrder=1)
    _b.extra.update({"recv": True, "dir": [0, 1, 0]})
    for _bh, _m in (("h1", _ma), ("h2", _mb)):
        _bt = s18.attach("8볼트", _RUP, {"p1": (_mf2, _m)}, joinOrder=2); _tail(_b, _bt, _bh)
        s18.place_rest("너트", np.eye(3), "h1", _b, _bh, toward=(0, 1, 0), via=(_bt, "p1"), dir=[0, 1, 0], recv=True, holeFace=True, joinOrder=3)
s18.cam = (0.0, 0.65, False, None, None, None); s18.camSrc = "eye"

# ── 19 ── 18번 판을 뒤집어(검은 면 위, 브라켓은 앞 +Z 아래) 10서포트 2를 오른쪽 반 가운데 선 옆(15줄 쪽)에 5볼트 2로 아래에서 고정, 23브라켓을 얹고 너트 2(책 ①브라켓→②판 순서)
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 판을 뒤집어 검은 면이 위로 오게 해요. 23브라켓을 10서포트 2개의 나사에 끼워 너트로 조인 다음(①), 판의 오른쪽 가운데 구멍에 얹고 아래에서 5볼트 2개로 조여요(②)."
s19.move_made(Group("앞판", list(s18.parts)), rot_x(180), pivot=tuple(_mf2.p), dir=[0, 1, 0], group="앞판", hover=0.01, noGuide=True)
_sp19 = []
for _m in ("h34", "h35"):
    _bt = s19.attach("5볼트", _RUP, {"p1": (_mf2, _m)}, hostPose=True, joinOrder=4)
    _sp19.append(s19.recv("10서포트", rot_x(180), {"h1": (_bt, "p1")}, dir=[0, 1, 0], against=(_mf2, _m), holeThick=True, joinOrder=1))
_b23 = s19.recv("23브라켓", rot_y(180), {"h1": (_sp19[0], "p1"), "h2": (_sp19[1], "p1")}, dir=[0, 1, 0], holeThick=True, joinOrder=2)
_b23.extra["faceMarks"] = [rnd(_b23.hole(h)["pos"] + np.array((0, _b23.hole(h)["len"] / 2, 0))) for h in ("h1", "h2")]   # 화살표 끝 = 날개 구멍 윗면(1mm 날개라 서포트 돌기 끝이 구멍보다 위로 나온다)
for _p19, _bh in zip(_sp19, ("h1", "h2")):
    s19.place_rest("너트", np.eye(3), "h1", _b23, _bh, toward=(0, 1, 0), via=(_p19, "p1"), dir=[0, 1, 0], recv=True, holeFace=True, joinOrder=3)
s19.cam = (0.4, 0.8, False, None, None, None); s19.camSrc = "eye"

# ── 20 ── 19번 판을 앞 경첩의 자유 날개(45° 아래로 접음) 위에 얹어 8볼트 4(위에서) + 너트 4. 검은 면 아래·금색 위, 브라켓이 앞 끝
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] 만들어 둔 판을 합쳐요. 금색 면이 위, 브라켓이 앞쪽 아래가 되게 앞쪽 경첩 2개에 얹고 8볼트 4개를 위에서 끼워 너트 4개로 조여요."
_hgs = sorted((q for q in s16.parts if q.n == "경첩"), key=lambda q: q.p[0])   # 왼쪽(-X), 오른쪽(+X)
for _hg in _hgs: _hg.fold(45, s20)
_n20 = np.array((0, _q, _q))            # 판 위 면 법선(앞 아래로 45°)
_pairs20 = [(_hgs[0], "h4", "h10"), (_hgs[0], "h6", "h11"), (_hgs[1], "h4", "h3"), (_hgs[1], "h6", "h4")]   # (경첩, 날개 구멍, 판 구멍)
_pv20 = _mf2.hole("h10")["pos"]
_to20 = _hgs[0].hole("h4")["pos"] + _n20 * (_hgs[0].hole("h4")["len"] + _mf2.hole("h10")["len"]) / 2
s20.move_made(Group("앞판합침", list(s18.parts) + list(s19.parts)), rot_x(45) @ rot_y(180) @ rot_x(180).T, pivot=tuple(_pv20), shift=tuple(_to20 - _pv20), dir=list(_n20), group="앞판합침", marks="auto")
for _hg, _hh, _mh in _pairs20:
    _bt = s20.attach("8볼트", rot_x(45), {"p1": (_mf2, _mh)}, hostPose=True, joinOrder=2)
    s20.recv("너트", _ry(-_n20), {"h1": (_bt, "p1")}, dir=list(-_n20), against=(_hg, _hh), holeThick=True, joinOrder=3)
s20.cam = (0.6, 0.75, False, None, None, None); s20.camSrc = "eye"

# ── 21 ── 23브라켓 날개의 아래 구멍(h5) ↔ 111프레임 링크 끝(h11): 링크볼트(111 쪽에서) + 너트. 링크 길이 50 에 맞게 서보 팔을 축(X) 둘레로, 111 을 링크볼트 축 둘레로 돌린다(각도는 계산)
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 21] 111프레임 끝(11번)의 구멍을 23브라켓의 아래 구멍에 대고 링크볼트와 너트로 이어요."
_T21 = _b23.hole("h5")["pos"]; _S = _srv.peg("p1")["pos"]
def _yz(v): return np.array((v[1], v[2]))
def _rxa(a): return np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
_J = _f111.hole("h1")["pos"]
_L21 = float(np.linalg.norm(_yz(_f111.hole("h11")["pos"] - _J)))
_err = lambda a: float(np.linalg.norm(_yz(_S + _rxa(a) @ (_J - _S) - _T21))) - _L21
_as = np.radians(np.arange(-90, 90.01, 0.25))
_roots = [(x, y) for x, y in zip(_as[:-1], _as[1:]) if _err(x) * _err(y) <= 0]
_lo, _hi = min(_roots, key=lambda r: abs(r[0]))
for _ in range(40):
    _m = (_lo + _hi) / 2
    _lo, _hi = (_m, _hi) if _err(_lo) * _err(_m) > 0 else (_lo, _m)
_da = (_lo + _hi) / 2
s21.move_made(Group("팔돌림", list(s10.parts) + list(s11.parts)), _rxa(_da), pivot=tuple(_S), dir=[1, 0, 0], group="팔돌림", hover=0.01, noGuide=True)
_J = _f111.hole("h1")["pos"]
_ang = lambda w: float(np.arctan2(w[2], w[1]))
_db = _ang(_T21 - _J) - _ang(_f111.hole("h11")["pos"] - _J)
s21.move_made(Group("링크돌림", [_f111, _lk]), _rxa(_db), pivot=tuple(_J), dir=[1, 0, 0], group="링크돌림", hover=0.01, noGuide=True)
A.meta["arm21"] = [round(float(np.degrees(_da)), 2), round(float(np.degrees(_db)), 2)]
_lk21 = s21.attach("링크볼트", rot_z(-90), {"p1": (_f111, "h11")}, hostPose=True, joinOrder=1)
s21.recv("너트", rot_z(90), {"h1": (_lk21, "p1")}, dir=[-1, 0, 0], against=(_b23, "h5"), holeThick=True, joinOrder=2)
s21.cam = (1.57, 1.35, False, None, None, None); s21.camSrc = "eye"

# ── 22 ── 두 DC모터 축에 중간바퀴(+y 가 바깥), 너트를 먼저 끼운 32모터볼트를 바깥에서
s22 = SKEL[21]; s22.kw.pop("noPart", None)
s22.note = "[교재 22] 두 DC모터 축에 중간바퀴를 끼우고, 32모터볼트에 너트를 먼저 끼운 뒤 바깥에서 조여요."
_tail22 = []
for _m in sorted((q for q in s3.parts if q.n == "DC모터"), key=lambda q: q.p[0]):
    _o = _m.peg("p1")["dir"]; _RW = rot_z(-90 * int(np.sign(_o[0])))
    _wh = s22.recv("중간바퀴", _RW, {"h1": (_m, "p1")}, dir=list(_o), joinOrder=1)
    _n = s22.place_next("너트", _RW, "h1", _wh, "h1", offset=tuple(float(v) for v in _o * (_h("중간바퀴", "h1")["len"] + _h("너트", "h1")["len"]) / 2), dir=list(_o), joinOrder=2)
    _b = s22.attach("32모터볼트", _RW, {"p1": (_n, "h1")}, joinOrder=2)
    _i = s22.parts.index(_n); s22.parts[_i:_i + 2] = [_b, _n]   # 재생: noGuide 너트는 바로 앞 볼트에 실려 온다
    _tail22.append((_n, _b))
s22.cam = (0.0, 0.7, False, None, None, None); s22.camSrc = "eye"

# ── 23 ── 건전지 케이스를 뒤 메인프레임의 10서포트 4개에(날개 아래·몸통 바깥, 전원선 면 = 위·앞) + 너트 4
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 건전지 케이스를 뒤 판의 10서포트 4개에 끼우고 너트 4개로 조여요. 전원선이 나오는 쪽이 몸통(위)을 향해요."
_N23 = np.array((0, _q, -_q)); _V23 = np.array((0, _q, _q))
_sp23 = sorted((q for q in s14.parts if q.n == "10서포트"), key=lambda q: (q.p[0] > 0, -q.p[1]))   # -X 위·아래, +X 위·아래
_hc23 = ("h1", "h13", "h14", "h26")
case = s23.recv("건전지 케이스", _cols((1, 0, 0), _N23, _V23), {h: (p, "p1") for h, p in zip(_hc23, _sp23)}, dir=list(_N23), holeThick=True, joinOrder=1)
for _hh, _p in zip(_hc23, _sp23):
    _n = s23.place_next("너트", _ry(_N23), "h1", case, _hh, tuple(_N23 * (_h("건전지 케이스", _hh)["len"] + _h("너트", "h1")["len"]) / 2), dir=list(_N23), joinOrder=2)   # 날개 윗면에 앉힌다
    _g = _p.peg("p1"); _n.extra.update({"recv": True, "marks": [rnd(_g["pos"] + _g["dir"] * _g["len"] / 2)]})
s23.cam = (3.14, 0.85, False, None, None, None); s23.camSrc = "eye"

# ── 24 ── 메인보드1 을 위 20서포트 4개에(버튼 줄 = 뒤 -Z) + 너트 4. 리모컨 모드 1번 불
s24 = SKEL[23]; s24.kw.pop("noPart", None)
s24.note = "[교재 24] 메인보드를 위쪽 서포트 4개에 끼우고 너트 4개로 조여요. 주황 버튼이 뒤쪽을 향해요. 리모컨 모드는 1번이에요."
_sp24 = sorted((q for s in (s15, s16) for q in s.parts if q.n == "20서포트"), key=lambda q: (q.p[0] < 0, q.p[2]))   # +X 뒤·앞, -X 뒤·앞
mb = s24.recv("메인보드1", rot_y(180), {h: (p, "p1") for h, p in zip(_hc23, _sp24)}, dir=[0, 1, 0], holeThick=True, joinOrder=1)
for _hh, _p in zip(_hc23, _sp24):
    s24.place_rest("너트", np.eye(3), "h1", mb, _hh, toward=(0, 1, 0), via=(_p, "p1"), dir=[0, 1, 0], recv=True, holeFace=True, joinOrder=2)
def _line(pts, r, color): return {"pts": [[round(float(v), 2) for v in a] for a in pts], "closed": False, "r": r, "color": color}
_v = lambda q, x, y, z: q.p + q.R @ np.array((x, y, z), float)
_mode = [_line([_v(mb, -15.5 + _d, 6.3, -15.5) for _d in (-1.6, 1.6)], 1.45, 0x29a9e0)]   # 리모컨 모드 1번 칸
s24.kw["bands"] = [dict(_m, follow="24:%d" % s24.parts.index(mb)) for _m in _mode]
s24.cam = (1.57, 0.2, False, None, None, None); s24.camSrc = "eye"

# ── 25 ── 케이블 연결(새 부품 없음): 짧은 토막선·플러그·색 띠
def _round(pts, n=8):   # 꺾은 점을 지나는 곡선(Catmull-Rom)
    P = [np.array(a, float) for a in pts]; Q = [P[0]] + P + [P[-1]]
    return [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]) for t in np.linspace(0, 1, n, endpoint=False)] + [P[-1]]
BLK, WHT, L_C, R_C, SV_C, PW_C = 0x111214, 0xeee3c0, 0xef4444, 0x38a3ff, 0x22c55e, 0xff2d75
_tie = lambda c, u, h, r, col: _line([c - u * h, c + u * h], r, col)
_ms25 = sorted((q for q in s3.parts if q.n == "DC모터"), key=lambda q: -q.p[0])   # [왼쪽(+X), 오른쪽(-X)]
cables = list(_mode)
for _lx, _mo, _col in ((-21.5, _ms25[0], L_C), (21.5, _ms25[1], R_C)):
    _s = 1 if _lx > 0 else -1
    for _z, _c, _d in ((-6.4, BLK, 0.0), (-8.6, WHT, 2.0)):   # 로컬 +z = 아래 → 검정이 아래
        cables.append(_line(_round([_v(mb, _lx + _s * x, y, _z - dz) for x, y, dz in ((0, 11.5, 0), (3 + _d, 22 + _d, 0), (12 + _d, 27 + _d, 1), (21 + _d, 22 + _d, 3), (25 + _d, 13 + _d, 6))]), 0.9, _c))
    cables.append(_line([_v(mb, _lx, 6.4, -7.5), _v(mb, _lx, 11.5, -7.5)], 2.4, BLK))
    cables.append(_tie(_v(mb, _lx + _s * 1.2, 15, -7.5), mb.R[:, 2], 2.4, 1.8, _col))
    for _z, _c in ((1.44, BLK), (-1.44, WHT)):
        cables.append(_line([_v(_mo, 31.0, -15.5, _z), _v(_mo, 44.0, -15.5, _z)], 0.9, _c))
    cables.append(_tie(_v(_mo, 38.0, -15.5, 0.0), _mo.R[:, 2], 2.6, 1.8, _col))
for _z, _c, _d in ((-27.75, BLK, 2.0), (-26.0, WHT, 1.0), (-24.25, WHT, 0.0)):   # 서보 → OUT 3, 검정 선 위(앞)
    cables.append(_line(_round([_v(mb, -15.4 + x, y, _z - dz) for x, y, dz in ((0, 11.5, 0), (0, 20 + _d, 1 + _d), (-2, 25 + _d, 6 + _d), (-5, 20 + _d, 10 + _d), (-7, 12 + _d, 12 + _d))]), 0.8, _c))
cables.append(_line([_v(mb, -15.4, 6.4, -26.0), _v(mb, -15.4, 11.5, -26.0)], 2.4, BLK))
cables.append(_tie(_v(mb, -15.4, 14.5, -26.0), mb.R[:, 2], 2.7, 1.8, SV_C))
for _z, _c in ((2.25, BLK), (0.0, WHT), (-2.25, WHT)):   # 서보 쪽 선 토막 이어 보이게
    cables.append(_line([_v(_srv, 31.0, -14.0, _z), _v(_srv, 42.0, -14.0, _z)], 0.8, _c))
cables.append(_tie(_v(_srv, 37.0, -14.0, 0.0), _srv.R[:, 2], 3.4, 1.8, SV_C))
for _qq, _loc, _way in ((mb, (-16.5, 1.5, 35.5), ((0, 0), (4, 1), (6, 7), (6, 13))), (case, (0, 0, 35.5), ((0, 0), (4, 1), (6, 5), (6, 10)))):   # 전원: 케이스 ↔ 보드 BAT
    _j = _v(_qq, *_loc); _out = _qq.R @ np.array((0.0, 0.0, 1.0)); _end = _j + _out * 6
    cables += [_line([_j, _end], 2.4, BLK), _line(_round([_end + _out * a + np.array((0.0, b, 0.0)) for a, b in _way]), 1.2, BLK)]
    cables.append(_tie(_end + _out * _way[-1][0] + np.array((0.0, _way[-1][1] * 0.8, 0.0)), _qq.R[:, 0], 1.1, 1.7, PW_C))
s25 = SKEL[24]
s25.note = "[교재 25] 케이블 연결\n1. 전원 케이블을 연결해요.\n2. 왼쪽 DC모터 케이블은 메인보드 왼쪽 커넥터에, 오른쪽 케이블은 오른쪽 커넥터에 검정색 선이 아래로 오게 꽂아요.\n3. 서보모터 케이블은 OUT 3에 검정색 선이 위로 오게 꽂아요."
s25.kw["bands"] = cables; s25.kw["madeNoPart"] = True
s25.kw["bookMark"] = {"type": "caution", "label": "DC 왼쪽 L · 오른쪽 R(검정 아래) · 서보 OUT3(검정 위)"}
s25.cam = (3.14, 0.12, False, None, None, None); s25.camSrc = "eye"
A.meta["finalBands"] = list(cables); A.meta["finalSlot"] = 0

# 5~8번은 책이 위아래를 뒤집어 그렸다 — 화면에서만 앞뒤 축으로 뒤집어 보인다(부품 좌표는 그대로), 9번부터 바로 세움
_FLIP = [[1, 0, 0], [0, -1, 0], [0, 0, -1]]
_tz = round(float(2 * _sp[2]), 2)
A.meta["xform"] = [{"at": 5, "m": _FLIP, "t": [0.0, 50.0, _tz]}, {"at": 7, "m": _FLIP, "t": [0.0, 115.0, _tz]},
                   {"at": 8, "m": _FLIP, "t": [0.0, 12.0, _tz]}, {"at": 9, "m": [[1, 0, 0], [0, 1, 0], [0, 0, 1]], "t": [0.0, 0.0, 0.0]}]

import stepchecks_meta; stepchecks_meta.apply(A, "met21")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
mv.auto_hover(A)
# 17번: 판이 내려오며 너트를 뚫지 않게, 너트는 내려오는 묶음보다 더 높이 띄운다(묶음 띄움 + 너트 기본 띄움) (사용자 2027-01-02)
_mh17 = max(m["hover"] for m in s17.kw["moveMade"].values())
_mh13 = max(m["hover"] for m in s13.kw["moveMade"].values())   # 13번: 볼트는 올라오는 팔보다 더 아래에서
for _q in _bolts13: _q.extra["hover"] = round(_q.extra["hover"] + _mh13, 2)
for _q in s17.parts:
    if _q.n == "너트": _q.extra["hover"] = round(_q.extra["hover"] + _mh17, 2)
# 13번은 아래에서 올라오므로 13번부터 화면을 올려 출발 자리가 바닥 위가 되게 한다
_up13 = float(np.ceil(max(_q.extra["hover"] - _q.p[1] for _q in _bolts13) + 10))
for _k in range(13, len(A.steps) + 1):
    A.meta["lift"][str(_k)] = max(A.meta["lift"].get(str(_k), 0.0), _up13)
for _n, _b in _tail22: _n.extra["hover"] = _b.extra["hover"]; _n.extra["carriedByHost"] = True; _n.extra["noGuide"] = True   # 책 22: 너트를 먼저 끼운 채 함께 들어간다
A.meta["lift"][str(len(A.steps) + 1)] = A.meta["lift"].get(str(len(A.steps)), 0.0)   # 완성 = 마지막 번호와 같은 높이
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met21_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met21_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
