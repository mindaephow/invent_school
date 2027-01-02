# 메타 3권 바이크로봇 메타바이크(교재 30~39쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 24개 종류):
#   22브라켓 6
#   17프레임 4
#   30서포트 2
#   5볼트 36
#   115프레임 2
#   10서포트 11
#   중간바퀴 3
#   링크너트 1
#   40서포트 3
#   너트 26
#   5서포트 5
#   서보모터 1
#   135브라켓 8
#   8볼트 20
#   315프레임 5
#   모터 혼 1
#   39브라켓 2
#   20서포트 2
#   LED 2
#   건전지 케이스 1
#   DC모터 2
#   32볼트 2
#   메인보드1 1
#   리모컨 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib_meta.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys, inspect
import numpy as np
from asmlib_meta import *

A = Asm("met-3-met25", "바이크로봇 메타바이크", "교재 30~39쪽 · 바이크로봇 메타바이크 (1~27단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="리모컨은 조립하지 않는 부품이에요. 번호 조립은 아직 시작 전이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met25_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met25_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 30, 2: 30, 3: 30, 4: 31, 5: 31, 6: 31, 7: 32, 8: 32, 9: 32, 10: 33, 11: 33, 12: 33, 13: 34, 14: 34, 15: 34, 16: 35, 17: 35, 18: 35, 19: 36, 20: 36, 21: 36, 22: 37, 23: 37, 24: 37, 25: 38, 26: 38, 27: 39}
_USED = {1: '22브라켓 2, 17프레임 1, 30서포트 2, 5볼트 2', 2: '115프레임 1, 5볼트 2', 3: '10서포트 1, 중간바퀴 1, 링크너트 1', 4: '40서포트 1, 너트 1', 5: '115프레임 1, 5서포트 1, 5볼트 1', 6: '5볼트 3', 7: '서보모터 1, 10서포트 2, 너트 2', 8: '135브라켓 4, 8볼트 4, 너트 4', 9: '315프레임 1, 8볼트 4, 너트 4', 10: '5볼트 2', 11: '315프레임 1, 17프레임 1, 모터 혼 1, 8볼트 1, 너트 1', 12: '8볼트 1', 13: '5볼트 2', 14: '315프레임 1, 39브라켓 2, 5서포트 4, 8볼트 4, 너트 4', 15: '17프레임 2, 40서포트 2, 20서포트 2, 8볼트 2', 16: '너트 2', 17: 'LED 2, 5볼트 4', 18: '건전지 케이스 1, 10서포트 6, 너트 4', 19: '315프레임 1, 22브라켓 4, 5볼트 4', 20: '315프레임 1, 135브라켓 2, 8볼트 4, 너트 4, 5볼트 4', 21: '135브라켓 2, 5볼트 4', 22: 'DC모터 2, 중간바퀴 2, 32볼트 2', 23: '5볼트 2', 24: '5볼트 2', 25: '10서포트 2', 26: '메인보드1 1, 5볼트 4', 27: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 1, 5: 2, 6: 1, 7: 3, 8: 4, 9: 4, 10: 3, 11: 5, 12: 3, 13: 1, 14: 6, 15: 6, 16: 1, 17: 1, 18: 1, 19: 7, 20: 7, 21: 7, 22: 8, 23: 7, 24: 7, 25: 1, 26: 1, 27: 1}
_HIST = {5: '새 묶음은 창고 2에서 시작', 6: '창고 2 묶음을 불러와 창고 1 묶음과 합침', 7: '새 묶음은 창고 3에서 시작', 8: '새 묶음은 창고 4에서 시작', 10: '창고 4 묶음을 불러와 창고 3 묶음과 합침', 11: '새 묶음은 창고 5에서 시작', 12: '창고 5 묶음을 불러와 창고 3 묶음과 합침', 13: '창고 3 묶음을 불러와 창고 1 묶음과 합침', 14: '새 묶음은 창고 6에서 시작', 16: '창고 6 묶음을 불러와 창고 1 묶음과 합침', 19: '새 묶음은 창고 7에서 시작', 21: '20번 조립을 뒤집기', 22: '새 묶음은 창고 8에서 시작', 23: '창고 8 묶음을 불러와 창고 7 묶음과 합침', 25: '창고 7 묶음을 불러와 창고 1 묶음과 합침'}
for _n in range(1, 28):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# ── 창고 보이기/숨기기(책 그림 기준) — SHOW = 그 번호에서 다른 창고 묶음을 가져와 같이 보이는 번호, 나머지 다른 창고 번호는 숨긴다
_SHOW = {6: [5], 10: [8, 9], 12: [11], 13: [7, 8, 9, 10, 11, 12], 16: [14, 15], 23: [22], 24: [22], 25: [19, 20, 21, 22, 23, 24]}
_loc = {}
for _n in range(1, 28):
    _kw = A.steps[_n - 1].kw
    for _m in _SHOW.get(_n, []): _loc[_m] = _SLOT[_n]
    if _n in _SHOW: _kw["showMade"] = list(_SHOW[_n])
    _h = {str(_j): "창고 %d" % _loc[_j] for _j in range(1, _n) if _loc[_j] != _SLOT[_n]}
    if _h: _kw["hideMade"] = _h
    _loc[_n] = _SLOT[_n]
# ── 1 ── 교재 30쪽 1번: 17프레임(1~7 구멍) 위에 22브라켓 2개(날개 바깥·위). 아래에서 30서포트 2(h1·h7), 5볼트 2(h3·h5). 너트 없음.
def _rx(deg):
    c, s_ = np.cos(np.radians(deg)), np.sin(np.radians(deg)); return np.array([[1, 0, 0], [0, c, -s_], [0, s_, c]])
def _ry(deg):
    c, s_ = np.cos(np.radians(deg)), np.sin(np.radians(deg)); return np.array([[c, 0, s_], [0, 1, 0], [-s_, 0, c]])
I3 = np.eye(3)
s1 = A.steps[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 17프레임 위에 22브라켓 2개를 날개가 바깥·위로 가게 올리고, 아래에서 30서포트 2개(바깥 구멍)와 5볼트 2개(안쪽 구멍)를 끼워요.\n▣ 사용 부품: " + _USED[1]
f17 = s1.place("17프레임", I3, (0, 0, 0))
_Rup = _rx(180)   # 돌기(수나사)가 위를 보게
sp_l = s1.attach("30서포트", _Rup, {"p1": (f17, "h1")}, joinOrder=2)
sp_r = s1.attach("30서포트", _Rup, {"p1": (f17, "h7")}, joinOrder=2)
bt_l = s1.attach("5볼트", _Rup, {"p1": (f17, "h3")}, joinOrder=2)
bt_r = s1.attach("5볼트", _Rup, {"p1": (f17, "h5")}, joinOrder=2)
br_l = s1.recv("22브라켓", _ry(180), {"h2": (bt_l, "p1")}, dir=[0, 1, 0], against=(f17, "h3"), holeThick=True, joinOrder=1)
br_r = s1.recv("22브라켓", I3, {"h2": (bt_r, "p1")}, dir=[0, 1, 0], against=(f17, "h5"), holeThick=True, joinOrder=1)
s1.cam = (0.6, 1.1, False, None, None, None); s1.camSrc = "eye"

# ── 2 ── 교재 30쪽 2번: 115프레임을 세워 왼 브라켓 날개(구멍 2) 바깥에 대고 5볼트 2개(1번·3번 구멍)
s2 = A.steps[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 115프레임을 세워 왼쪽 브라켓 날개에 대고 바깥에서 1번·3번 구멍에 5볼트 2개를 조여요.\n▣ 사용 부품: " + _USED[2]
_Rfv = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]], float)   # 115프레임: 길이(로컬 x) → 위, 구멍 축 → -X/+X
_Rbx = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]], float)   # 5볼트: 돌기(-y) → +X (머리는 바깥 -X)
f115 = s2.place_rest("115프레임", _Rfv, "h1", br_l, "h3", (-1, 0, 0), holeFace=True, recv=True, dir=[-1, 0, 0], joinOrder=1)
b2a = s2.attach("5볼트", _Rbx, {"p1": (f115, "h1")}, joinOrder=2)
b2b = s2.attach("5볼트", _Rbx, {"p1": (f115, "h3")}, joinOrder=2)
f115.extra["marks"] = [rnd(b2a.peg("p1")["pos"] + b2a.peg("p1")["dir"] * b2a.peg("p1")["len"] / 2)]   # 화살표 끝점 = 볼트 끝(결합 연결점 계산, via 와 같은 식)
s2.cam = (-0.75, 1.2, False, None, None, None); s2.camSrc = "eye"

# ── 3 ── 교재 30쪽 3번: 책이 앞 번호 조립을 눕혀 그렸다(서포트가 오른쪽, 115프레임이 왼쪽). 중간바퀴에 10서포트, 115프레임 15번 구멍, 바깥에서 링크너트
s3 = A.steps[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 앞에서 만든 것을 눕히고, 중간바퀴에 10서포트를 꽂아 115프레임 끝(15번) 구멍에 끼운 뒤 바깥에서 링크너트를 조여요. 링크너트는 꽉 조인 다음 바퀴가 잘 돌아가도록 살짝 풀어요.\n▣ 사용 부품: " + _USED[3]
_M = np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], float)   # 조립 좌표: 길이(+y) → -X, 왼 날개 바깥(-x) → +Z(앞), 17프레임 폭(+z) → +Y
_G = A.group("1·2번 조립", list(s1.parts) + list(s2.parts))
s3.move_made(_G, _M, pivot=f17.p, hover=0.01, noGuide=True)
_w = lambda v: _M @ np.array(v, float)
_Rsup = _M @ np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], float)   # 10서포트: 수나사(-y) → 바깥(+Z)
_sup_c = f115.hole("h15")["pos"]   # 바퀴 가운데 = 15번 구멍 축 위, 포크 가운데(17프레임 4번)
_c = np.array([_sup_c[0], _sup_c[1], f17.hole("h4")["pos"][2]])   # 큐보 규격 폭 32 바퀴는 포크 가운데(사용자 2027-01-02)
whl = s3.place_next("중간바퀴", _rx(90), "h1", f17, "h4", offset=tuple(_c - f17.hole("h4")["pos"]), dir=[0, 0, -1], joinOrder=2, noGuide=True)   # 육각 허브 결합이라 돌기↔구멍 연결점이 없어 화살표 없이 띄운다(G1b)
sup3 = s3.attach("10서포트", _Rsup, {"p1": (f115, "h15")}, joinOrder=1)
lnk = s3.place_rest("링크너트", _rx(90), "h1", f115, "h15", (0, 0, 1), holeFace=True, via=(sup3, "p1"), recv=True, dir=[0, 0, 1], joinOrder=3)
s3.cam = (0.55, 1.2, False, None, None, None); s3.camSrc = "eye"

# ── 4 ── 교재 31쪽 4번: 40서포트를 115프레임 뒤에서 5번 구멍에 수나사로 끼우고 앞에서 너트 1
s4 = A.steps[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 40서포트를 115프레임 뒤에서 5번 구멍에 끼우고 앞에서 너트를 조여요.\n▣ 사용 부품: " + _USED[4]
sup4 = s4.attach("40서포트", _Rsup, {"p1": (f115, "h5")}, joinOrder=1)
nut4 = s4.place_rest("너트", _rx(90), "h1", f115, "h5", (0, 0, 1), holeFace=True, via=(sup4, "p1"), recv=True, dir=[0, 0, 1], joinOrder=2)
s4.cam = (0.55, 1.2, False, None, None, None); s4.camSrc = "eye"

# ── 5 ── 교재 31쪽 5번(새 창고 2): 둘째 115프레임(1번이 바퀴 쪽 -X). 안쪽에 5서포트(암나사가 프레임 면, 수나사는 바퀴 쪽), 바깥에서 1번 구멍에 5볼트
s5 = A.steps[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 115프레임 1번 구멍 안쪽에 5서포트를 대고(수나사가 안쪽) 바깥에서 5볼트로 조여요.\n▣ 사용 부품: " + _USED[5]
_Rf2 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)   # 둘째 115프레임: 1번 → -X(바퀴 쪽), 인쇄면 바깥(-Z)
_Rbz = _rx(-90)   # 5볼트: 돌기(-y) → +Z (머리는 바깥 -Z)
f2 = s5.place("115프레임", _Rf2, (0, 0, 0))
bt5 = s5.attach("5볼트", _Rbz, {"p1": (f2, "h1")}, joinOrder=2)
sup5 = s5.place_rest("5서포트", _Rsup, "h1", f2, "h1", (0, 0, 1), holeFace=True, recv=True, via=(bt5, "p1"), dir=[0, 0, 1], joinOrder=1)
s5.cam = (2.6, 1.15, False, None, None, None); s5.camSrc = "eye"

# ── 6 ── 교재 31쪽 6번: 창고 2 묶음을 1~4번 조립의 반대편(-Z)에 붙인다. 5서포트는 바퀴 가운데, 5볼트 3 = ① 40서포트(h11) ② ③ 왼 브라켓 맞은편 브라켓 날개(h13·h15)
s6 = A.steps[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 5번에서 만든 프레임을 반대편에 대고, 5서포트는 바퀴 가운데에 넣어요. 바깥에서 5볼트 3개를 ① 40서포트 ② ③ 브라켓 순서대로 조여요.\n▣ 사용 부품: " + _USED[6]
_h13, _wg = f2.hole("h13"), br_r.hole("h4")   # 반대편 브라켓 날개 바깥 면에 둘째 프레임 안쪽 면이 닿는다(h13 ↔ 날개 구멍). 40서포트 끝과는 1mm 남는다(날개 바깥 폭 41, 서포트 40)
_to = _wg["pos"] + np.array([0, 0, -1], float) * (_wg["len"] / 2 + _h13["len"] / 2)
_wh = whl.hole("h1")   # 5서포트 수나사가 들어가는 곳 = 바퀴 가운데 홈의 5번 묶음 쪽 입구
s6.move_made(Group("5번 묶음", [q for q in s5.parts if q is not sup5]), np.eye(3), pivot=tuple(_h13["pos"]), shift=tuple(_to - _h13["pos"]), dir=[0, 0, -1], group="5번", recv=(f2,), marks="auto")
s6.move_made(Group("5번 서포트", [sup5]), np.eye(3), pivot=tuple(_h13["pos"]), shift=tuple(_to - _h13["pos"]), dir=[0, 0, -1], group="5번", marks={id(sup5): [rnd(_wh["pos"] + np.array([0, 0, -1], float) * _wh["len"] / 2)]})
for _jo, _hh in ((2, "h11"), (3, "h13"), (4, "h15")):
    s6.attach("5볼트", _Rbz, {"p1": (f2, _hh)}, joinOrder=_jo)
s6.cam = (2.55, 1.15, False, None, None, None); s6.camSrc = "eye"

# ── 7 ── 교재 32쪽 7번(새 창고 3): 서보모터(노란 출력축 위, 선 왼쪽) 오른쪽 귀 구멍 2개에 위에서 10서포트 수나사, 아래에서 너트 2
s7 = A.steps[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 서보모터는 메인보드 전원을 켜서 OUT3에 연결하여 영점을 잡아요. 오른쪽 귀 구멍 2개에 위에서 10서포트 2개를 끼우고 아래에서 너트를 조여요.\n▣ 사용 부품: " + _USED[7]
svo = s7.place("서보모터", _ry(180), (0, 0, 0))   # 출력축이 왼쪽(-X), 지지 구멍이 있는 귀가 오른쪽(+X)
for _h in ("h2", "h3"):
    _sp = s7.attach("10서포트", I3, {"p1": (svo, _h)}, joinOrder=1)
    s7.place_rest("너트", _rx(180), "h1", svo, _h, (0, -1, 0), holeFace=True, via=(_sp, "p1"), recv=True, dir=[0, -1, 0], joinOrder=2)
s7.cam = (0.7, 1.0, False, None, None, None); s7.camSrc = "eye"

# ── 8 ── 교재 32쪽 8번(새 창고 4): 135브라켓 두 장의 납작한 부분(구멍 2)을 겹쳐 아래에서 8볼트 2, 위에 너트 2. 두 벌.
#   아래 장은 날개가 오른쪽(+X)·위, 위 장은 날개가 왼쪽(-X)·아래
s8 = A.steps[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 135브라켓 두 장의 납작한 부분을 겹쳐 아래에서 8볼트를 끼우고 위에서 너트를 조여요. 같은 것을 2벌 만들어서 8볼트 4개, 너트 4개를 써요.\n▣ 사용 부품: " + _USED[8]
_Rlow, _Rtop = _ry(180), _rx(180)
_low = [s8.place("135브라켓", _Rlow, (0, 0, 0))]
_low.append(s8.place_next("135브라켓", _Rlow, "h1", _low[0], "h1", offset=(0, 0, 2 * float(_low[0].conn["size"][2]))))   # 둘째 벌은 폭 한 칸 띄워 앞(+Z)에
for _lo in _low:
    _b = {_h: s8.attach("8볼트", _rx(180), {"p1": (_lo, _h)}, joinOrder=2) for _h in ("h1", "h2")}
    _up = s8.recv("135브라켓", _Rtop, {"h1": (_b["h2"], "p1"), "h2": (_b["h1"], "p1")}, dir=[0, 1, 0], against=(_lo, "h1"), holeThick=True, joinOrder=1)
    for _h, _o in (("h1", "h2"), ("h2", "h1")):
        _nt = s8.place_rest("너트", I3, "h1", _up, _h, (0, 1, 0), holeFace=True, via=(_b[_o], "p1"), recv=True, dir=[0, 1, 0], joinOrder=3)
        _nh = _nt.hole("h1"); _nt.extra["faceMarks"] = [rnd(_nh["pos"] + _nh["dir"] * _nh["len"] / 2)]   # 8볼트 끝이 너트 위로 4mm 남아, 화살표 머리는 너트 구멍 윗면(연결점에서 계산)
s8.cam = (-0.7, 0.9, False, None, None, None); s8.camSrc = "eye"

# ── 9 ── 교재 32쪽 9번(창고 4): 315프레임(길이 X) 위에 8번의 135브라켓 2벌을 폭 방향으로 나란히. 아래 납작한 끝 구멍 1·3(h3·h5) ↔ 프레임 C·A 줄, 한 벌은 7열·한 벌은 9열.
#   8번 묶음을 45도 세워 아래 끝이 바닥에 눕게 돌린다(아래 장 날개 → +Z, 겹친 부분 → -Z·위, 위 장 날개 → -Z 로 다시 수평). 8볼트 4 위에서, 너트 4 아래
s9 = A.steps[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 8번에서 만든 브라켓 2벌을 45도 세워 315프레임의 7번과 9번 칸에 나란히 올리고, A·C 줄에 8볼트를 끼워 아래에서 너트로 조여요.\n▣ 사용 부품: " + _USED[9]
_a = 2 ** -0.5
_R9 = np.array([[0, 0, -1], [-_a, _a, 0], [_a, _a, 0]], float)
_pairs = [[q for q in s8.parts if (q.p[2] > 9) == bool(_i)] for _i in (0, 1)]
_br = _low   # 프레임에 닿는 장 = 8번의 아래 장(너트 면이 위로 간다)
f9 = s9.place_next("315프레임", _ry(180), "h7", _br[0], "h3", offset=(0, -(_br[0].hole("h3")["len"] + f17.hole("h1")["len"]) / 2, 0), joinOrder=0, preJoin=True)   # 받침 판(작업대에 눕혀 둔 것, 책에 이 판의 화살표 없음) — 브라켓 2벌이 위에서 내려와 앉는다
for _i, _fh in enumerate(("h7", "h9")):
    _h3 = _br[_i].hole("h3")
    _pv = _h3["pos"].copy()
    _to = f9.hole(_fh)["pos"] + np.array([0, 1, 0], float) * (f9.hole(_fh)["len"] + _h3["len"]) / 2
    s9.move_made(A.group("8번 %s 벌" % ("첫", "둘째")[_i], _pairs[_i]), _R9, pivot=tuple(_pv), shift=tuple(_to - _pv), dir=[0, 1, 0], group=("첫 벌", "둘째 벌")[_i], marks="auto")
for _b, _hs in ((_br[0], ("h7", "h37")), (_br[1], ("h9", "h39"))):
    for _h, _fh in zip(("h3", "h5"), _hs):
        _bt = s9.attach("8볼트", I3, {"p1": (_b, _h)}, joinOrder=2)
        s9.place_rest("너트", _rx(180), "h1", f9, _fh, (0, -1, 0), holeFace=True, via=(_bt, "p1"), recv=True, dir=[0, -1, 0], joinOrder=3)
s9.cam = (-0.6, 0.85, False, None, None, None); s9.camSrc = "eye"

# ── 10 ── 교재 33쪽 10번: 창고 4(8·9번 묶음)를 불러와 7번 서보 묶음의 10서포트 2개(윗면 암나사)에 위 장 브라켓의 꺾임쪽 첫 구멍(h3)을 얹고 5볼트 2
s10 = A.steps[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 9번 묶음을 불러와 브라켓 위 끝의 첫 구멍을 서보모터의 10서포트 위에 얹고 5볼트 2개로 조여요. 서보모터 선은 브라켓 반대쪽이에요.\n▣ 사용 부품: " + _USED[10]
_sps = [s7.parts[1], s7.parts[3]]   # 10서포트(-Z), 10서포트(+Z)
_ups = [q for q in s8.parts if q.n == "135브라켓" and q not in _low]
_g10 = [q for st in (s8, s9) for q in st.parts]
_Rv = _ry(90)
_h3 = _ups[0].hole("h3")
_tops = [sp.hole("h1")["pos"] + np.array([0, 1, 0], float) * sp.hole("h1")["len"] / 2 for sp in _sps]
_sh = _tops[0] + np.array([0, 1, 0], float) * _h3["len"] / 2 - _h3["pos"]
s10.move_made(A.group("9번 묶음", _g10), _Rv, pivot=tuple(_h3["pos"]), shift=tuple(_sh), dir=[0, 1, 0], group="9번", recv=tuple(_ups), marks={id(_ups[0]): [rnd(_tops[0])], id(_ups[1]): [rnd(_tops[1])]})
for _u in _ups:
    s10.attach("5볼트", I3, {"p1": (_u, "h3")}, joinOrder=2)
s10.cam = (0.0, 0.55, False, None, None, None); s10.camSrc = "eye"

# ── 11 ── 교재 33쪽 11번(새 창고 5): 315프레임(길이 X) 위에 17프레임을 직각(폭 방향), 그 위에 모터 혼(육각 홈 위). 8볼트 1이 혼 h1 → 17프레임 1번 → 315프레임 8번 칸 C 줄, 아래에서 너트 1
s11 = A.steps[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 315프레임 위에 17프레임을 직각으로 올리고, 그 위에 모터 혼을 육각 홈이 위로 가게 얹어요. 혼 끝 구멍으로 8볼트를 넣어 17프레임 1번과 315프레임 8번 칸을 지나 아래에서 너트로 조여요.\n▣ 사용 부품: " + _USED[11]
f11 = s11.place("315프레임", _ry(180), (0, 1, 0))
g11 = s11.place_rest("17프레임", _ry(-90), "h1", f11, "h8", (0, 1, 0), holeFace=True, dir=[0, 1, 0], joinOrder=1, noGuide=True)   # 책에 화살표 없음(분홍 원만) — 17프레임·혼은 돌기가 없어 화살표를 만들 수 없다(8볼트가 나중에 온다)
_hl = next(h for h in partlib.get("모터 혼")["holes"] if h["id"] == "h1")["len"]
hn = s11.place_next("모터 혼", _ry(-90), "h1", g11, "h1", offset=(0, (g11.hole("h1")["len"] + _hl) / 2, 0), dir=[0, 1, 0], joinOrder=1, noGuide=True)   # 17프레임과 같이 위에서 내려온다(책: 두 장이 나란히 떠 있음, 화살표 없음)
_bt11 = s11.attach("8볼트", I3, {"p1": (hn, "h1")}, joinOrder=3)
s11.place_rest("너트", _rx(180), "h1", f11, "h8", (0, -1, 0), holeFace=True, via=(_bt11, "p1"), recv=True, dir=[0, -1, 0], joinOrder=4)
s11.cam = (-0.8, 0.8, False, None, None, None); s11.camSrc = "eye"

# ── 12 ── 교재 33쪽 12번: 창고 5(11번 묶음)를 뒤집어(육각 홈 아래) 서보모터 노란 육각 축에 끼우고 8볼트 1이 315+17 프레임 구멍 → 축 암나사. 17프레임의 남는 쪽은 브라켓 쪽(+X)
s12 = A.steps[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 11번 묶음을 뒤집어 모터 혼의 육각 홈을 서보모터 축에 끼우고, 315프레임 위에서 8볼트를 넣어 축에 조여요.\n▣ 사용 부품: " + _USED[12]
_R12 = np.array([[0, 0, 1], [0, -1, 0], [1, 0, 0]], float)
_pv12 = hn.hole("h3")["pos"].copy()
_sh12 = svo.peg("p1")["pos"] - _pv12
s12.move_made(A.group("11번 묶음", list(s11.parts)), _R12, pivot=tuple(_pv12), shift=tuple(_sh12), dir=[0, 1, 0], group="11번", recv=(hn,), marks="auto")
s12.attach("8볼트", I3, {"p1": (f11, "h38")}, joinOrder=2)
s12.cam = (0.8, 0.9, False, None, None, None); s12.camSrc = "eye"

import stepchecks_meta; stepchecks_meta.apply(A, "met25")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
whl.extra["hover"] = sup3.extra["hover"] + float(sup3.conn["size"][1]) + inspect.signature(mv.auto_hover).parameters["gap"].default   # 바퀴는 서포트 뒤(G1c: 아래 것 띄움 + 길이 + 간격) — 안내 없는 부품이라 auto_hover 가 계산하지 않는다
import hovercheck_meta as _hc; _gap = inspect.signature(mv.auto_hover).parameters["gap"].default   # 11번: 315·17프레임·모터 혼이 따로 뜬다(책) — noGuide 부품은 auto_hover 가 계산하지 않아 여기서 아래부터 쌓는다
g11.extra["hover"] = _hc.HOVER
hn.extra["hover"] = g11.extra["hover"] + float(g11.conn["size"][1]) + _gap
_bt11.extra["hover"] = hn.extra["hover"] + float(hn.conn["size"][1]) + _gap   # 8볼트는 혼보다 위에서 온다
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
def _focus(k):   # 처음 화면 잘림 방지: 이 번호에 보이는 부품(띄운 자리 포함)을 감싸는 상자를 화면에 담는다(cam 4번째 값)
    hide = A.steps[k - 1].kw.get("hideMade") or {}; lf = float((A.meta.get("lift") or {}).get(str(k), 0)); pts = []
    for j in range(1, k + 1):
        if str(j) in hide: continue
        for q in A.steps[j - 1].parts:
            qp, qR = stepchecks_meta.pose_at(A, q, k)
            size = np.array(q.conn.get("size") or [0, 0, 0], float); ext = np.abs(qR) @ (size / 2)
            cs = [qp - ext, qp + ext]
            if j == k and q.extra.get("hover") and q.extra.get("dir"): cs += [c + np.array(q.extra["dir"], float) * q.extra["hover"] for c in list(cs)]
            pts += cs
    lo = np.min(pts, axis=0); hi = np.max(pts, axis=0)
    st = A.steps[k - 1]; st.cam = (st.cam[0], st.cam[1], False, [[float(x), float(y) + lf, float(z)] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], None, None)
for _k in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12): _focus(_k)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met25_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met25_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
