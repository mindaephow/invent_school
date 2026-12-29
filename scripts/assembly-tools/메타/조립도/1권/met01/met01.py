# 메타 1권 배틀로봇 디펜더(교재 11~15쪽, PDF 13~17쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 17개 종류):
#   DC모터 2
#   메인보드1 1
#   건전지 케이스 1
#   작은바퀴 2
#   메인프레임 1
#   111프레임 1
#   315프레임 2
#   22브라켓 2
#   39브라켓 2
#   135브라켓 4
#   10서포트 4
#   20서포트 4
#   30서포트 4
#   5볼트 18
#   8볼트 20
#   너트 16
#   리모컨 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib_meta.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib_meta import *

A = Asm("met-1-met01", "배틀로봇 디펜더", "교재 11~15쪽 · 배틀로봇 디펜더 (1~13단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="리모컨은 조립하지 않는 부품이라 0/1 로 보여요. 조립 부품은 모두 맞아요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met01_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met01_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

_PAGE = {**{n: 11 for n in (1, 2, 3)}, **{n: 12 for n in (4, 5, 6)}, **{n: 13 for n in (7, 8, 9)}, **{n: 14 for n in (10, 11, 12)}, 13: 15}
for _n in range(1, 14): A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True)
for _s in A.steps: _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"

SKEL = A.steps
# ── 처음 1·2번: 모터 조립. 로봇 앞 = +Z, 왼쪽 = +X(축), 위 = +Y ──
def cols(x, y, z): return np.column_stack([x, y, z]).astype(float)
def behind(st, n, R, motor, pairs, shaft):
    """브라켓을 모터 귀 뒤(축 반대쪽)에 붙인다: 귀에 먼저 꽂은 볼트를 브라켓 구멍이 받고 귀 뒷면에 닿는다. pairs = [(브라켓 구멍, 볼트, 귀 구멍), …]."""
    return st.recv(n, R, {m: (b, "p1") for m, b, _h in pairs}, dir=[float(v) for v in -np.array(shaft)], against=(motor, pairs[0][2]), holeThick=True, joinOrder=2)
def motor_unit(k, left):
    """k번: DC모터 + 39브라켓(8볼트2·너트2, 앞 +Z) + 22브라켓(5볼트2, 뒤 -Z). left = 로봇 왼쪽(축 +X)."""
    st = SKEL[k - 1]; st.kw.pop("noPart", None)
    X = np.array([1.0, 0, 0]) if left else np.array([-1.0, 0, 0]); Y = np.array([0, 1.0, 0]); Zf = np.array([0, 0, 1.0])
    R_m = cols(-Zf, X, np.cross(-Zf, X))                      # 모터: 긴 축(귀) 앞뒤, 육각 축 바깥
    mo = st.place("DC모터", R_m, (0, partlib.get("DC모터")["size"][2] / 2, 0))
    top, bot = ("h5", "h4") if left else ("h4", "h5")          # 뒤(-Z) 귀 구멍 위·아래
    ftop, fbot = ("h3", "h2") if left else ("h2", "h3")        # 앞(+Z) 귀 구멍 위·아래
    R_b = cols(np.cross(X, Y), X, np.cross(np.cross(X, Y), X))  # 볼트: 머리 바깥(축 쪽), 끝이 안쪽
    b8 = [st.attach("8볼트", R_b, {"p1": (mo, h)}, joinOrder=1) for h in (ftop, fbot)]
    b5 = [st.attach("5볼트", R_b, {"p1": (mo, h)}, joinOrder=1) for h in (top, bot)]
    behind(st, "22브라켓", cols(X, -Y, np.cross(X, -Y)), mo, [("h3", b5[0], top), ("h4", b5[1], bot)], X)
    R39 = cols(Y, -X, np.cross(Y, -X))                         # 39: 9구 면이 귀에 닿고 3구 날개가 위에서 안쪽으로
    behind(st, "39브라켓", R39, mo, [("h3" if left else "h1", b8[0], ftop), ("h9" if left else "h7", b8[1], fbot)], X)
    R_n = cols(R_b[:, 0], -X, np.cross(R_b[:, 0], -X))         # 너트: 넓은 면(-y)이 브라켓 쪽
    for b in b8: st.recv("너트", R_n, {"h1": (b, "p1")}, joinOrder=3)
    st.cam = (1.95 if left else -1.95, 1.0, False, None, None, None); st.camSrc = "eye"
    return st
motor_unit(1, True).note = "[교재 1] DC모터 귀 앞쪽에 39브라켓을 8볼트 2개와 너트 2개(넓은 면이 브라켓)로, 뒤쪽에 22브라켓을 5볼트 2개(너트 없음)로 조립해요."
motor_unit(2, False).note = "[교재 2] 두 번째 DC모터를 1번과 반대 방향(거울)으로 조립해요. DC모터 방향에 주의해요."
# ── 3번: 앞판(창고 3, 책처럼 눕혀 놓음) — 긴 쪽 = Z, 뒤(-Z) 짧은 변 양 모서리 아래에 135브라켓 ──
s3 = SKEL[2]; s3.kw.pop("noPart", None)
X = np.array([1.0, 0, 0]); Y = np.array([0, 1.0, 0]); Z = np.array([0, 0, 1.0])
pl = s3.place("메인프레임", cols(Z, Y, -X), (0, 30, 0))
h2 = np.sqrt(0.5); O = -Z                                    # O = 판 바깥(뒤)
ex, ey = (O - Y) * h2, (-Y - O) * h2
R135 = cols(ex, ey, np.cross(ex, ey))                        # 평평한 3구 = 판 밑, 2구 날개 = 바깥·아래로 45도
R_dn = np.eye(3); R_nu = cols(X, -Y, np.cross(X, -Y))        # 볼트 머리 위 / 너트 넓은 면 위(브라켓)
br135 = []
for o_, i_ in (("h1", "h2"), ("h105", "h106")):              # (바깥 끝 구멍, 두 칸 안쪽)
    b_o = s3.attach("8볼트", R_dn, {"p1": (pl, o_)}, joinOrder=1); b_i = s3.attach("8볼트", R_dn, {"p1": (pl, i_)}, joinOrder=1)
    br135.append(s3.recv("135브라켓", R135, {"h3": (b_o, "p1"), "h5": (b_i, "p1")}, dir=[0, -1, 0], against=(pl, o_), holeThick=True, joinOrder=2))
    for b_ in (b_o, b_i): s3.recv("너트", R_nu, {"h1": (b_, "p1")}, joinOrder=3)
if float(br135[0].hole("h1")["pos"][0]) < 0: br135.reverse()   # br135[0] = 왼쪽(+X)
s3.cam = (2.2, 0.9, False, None, None, None); s3.camSrc = "eye"
s3.note = "[교재 3] 메인프레임 짧은 쪽 끝 밑에 135브라켓 2개를 8볼트 4개와 너트 4개로 조립해요."
# ── 4번: 모터 2개(1·2번)와 앞판(3번)을 합치고 20서포트 4·5볼트 2 ── 자리는 전부 구멍에서 계산
s4 = SKEL[3]; s4.kw.pop("noPart", None)
st1, st2 = SKEL[0], SKEL[1]
# 모터를 얼마나 올려야 45도 앞판 끝이 바닥 위인지: 판 상자의 가장 낮은 점(39 윗날개 ↔ 135 자리 기준, 부품 크기에서 계산)
_sz = lambda q: np.array(partlib.get(q.n)["size"], float) / 2
def part(st, n, i=0): return [q for q in st.parts if q.n == n][i]
def rear_front(br): v = sorted((br.hole(h) for h in ("h10", "h12")), key=lambda g: g["pos"][2]); return v[0], v[1]
f1, f2 = part(st1, "39브라켓"), part(st2, "39브라켓")
Rx45 = np.array([[1, 0, 0], [0, h2, -h2], [0, h2, h2]])      # 2구 날개가 수평이 되게 앞판을 45도 세운다(앞판은 앞·아래로)
_a = br135[0].hole("h1")["pos"]
_low = float((Rx45 @ (pl.p - _a))[1] - np.abs((Rx45 @ pl.R)[1]) @ _sz(pl))     # 135 h1 기준 판의 가장 낮은 점
_up = float(np.ceil(-(rear_front(f1)[1]["pos"][1] + br135[0].hole("h1")["len"] / 2 + f1.hole("h10")["len"] / 2 + _low)))
for st_, br39, b135, nm in ((st1, f1, br135[0], "1번 모터"), (st2, f2, br135[1], "2번 모터")):
    dx = float(b135.hole("h1")["pos"][0] - rear_front(br39)[1]["pos"][0])   # 39 윗날개 구멍 x = 135브라켓 구멍 x
    s4.move_made(Group(nm, list(st_.parts)), np.eye(3), pivot=(0, 0, 0), shift=(dx, _up, 0), hover=0.01, group=nm, noGuide=True)
a = br135[0].hole("h1")["pos"].copy(); t = rear_front(f1)[1]["pos"] + Y * (br135[0].hole("h1")["len"] + f1.hole("h10")["len"]) / 2
s4.move_made(Group("앞판", list(s3.parts)), Rx45, pivot=a, shift=tuple(t - a), hover=0.01, group="앞판", noGuide=True)
R_sp = np.eye(3)
for b135, br22 in ((br135[0], part(st1, "22브라켓")), (br135[1], part(st2, "22브라켓"))):
    s4.attach("20서포트", R_sp, {"p1": (br22, "h1")}, joinOrder=1)      # 뒤: 22브라켓 바깥 구멍
    s4.attach("20서포트", R_sp, {"p1": (b135, "h1")}, joinOrder=1)      # 앞: 135+39 앞 구멍
    s4.attach("5볼트", R_sp, {"p1": (b135, "h2")}, joinOrder=1)         # 앞판 고정: 135+39 뒤 구멍
s4.cam = (-1.57, 0.6, False, None, None, None); s4.camSrc = "eye"
s4.note = "[교재 4] 1번·2번 모터와 3번 앞판을 20서포트 4개와 5볼트 2개로 합쳐 조립해요."
# ── 5~11번(2026-12-23): 3·4번에서 옮겨진 자리를 그대로 읽어 결합한다. M = 앞판이 45도 선 회전 ──
M = Rx45; R_fl = cols(X, -Y, -Z)          # R_fl = 위아래 뒤집기(볼트 머리 아래 / 서포트 암나사 아래)
V = lambda v: [float(a) for a in v]
def hid(q, x, z):
    """부품 로컬 (x, z) 자리의 구멍 id."""
    return min(q.conn["holes"], key=lambda h: (h["pos"][0] - x) ** 2 + (h["pos"][2] - z) ** 2)["id"]
def begin(k, note, cam):
    st = SKEL[k - 1]; st.kw.pop("noPart", None); st.note = note + st.note[st.note.find("\n▣"):] if "\n▣" in st.note else note
    st.cam = (cam[0], cam[1], False, None, None, None); st.camSrc = "eye"; return st
# 5번: 111프레임 양 끝(1·11번) → 22브라켓 안쪽 구멍, 5볼트 2
s5 = begin(5, "[교재 5] 두 DC모터 뒤쪽 22브라켓 위에 111프레임을 5볼트 2개로 조립해요.", (3.14, 0.75))
h22a, h22b = part(st1, "22브라켓"), part(st2, "22브라켓")
pa, pb = h22a.hole("h2")["pos"], h22b.hole("h2")["pos"]
up111 = Y * (h22a.hole("h2")["len"] + 2.0) / 2
f111 = s5.place_next("111프레임", np.eye(3), "h6", h22a, "h2", offset=tuple((pa + pb) / 2 - pa + up111), dir=[0, 1, 0], joinOrder=1)
for c_ in (-25, 25): s5.attach("5볼트", np.eye(3), {"p1": (f111, hid(f111, c_, 0))}, joinOrder=2)
# 6번: 앞판 가운데 양옆에 135브라켓 2(3구 날개가 판 밑, 2구 날개 바깥·아래), 8볼트 4·너트 4
s6 = begin(6, "[교재 6] 앞판 가운데 양옆 밑에 135브라켓 2개를 8볼트 4개와 너트 4개로 조립해요.", (-0.6, 0.6))
side135 = {}
for sg in (1, -1):
    O = X * sg; ex, ey = (O - Y) * h2, (-Y - O) * h2; R13 = M @ cols(ex, ey, np.cross(ex, ey))
    o_, i_ = hid(pl, -5, -35 * sg), hid(pl, -5, -25 * sg)
    b_o = s6.attach("8볼트", M, {"p1": (pl, o_)}, joinOrder=1); b_i = s6.attach("8볼트", M, {"p1": (pl, i_)}, joinOrder=1)
    side135[sg] = s6.recv("135브라켓", R13, {"h3": (b_o, "p1"), "h5": (b_i, "p1")}, dir=V(-(M @ Y)), against=(pl, o_), holeThick=True, joinOrder=2)
    for b_ in (b_o, b_i): s6.recv("너트", M @ R_nu, {"h1": (b_, "p1")}, joinOrder=3)
# 7번: 창고 4 — 315프레임 2벌에 30서포트(3번 칸)·10서포트(13번 칸), 아래에서 5볼트 4
s7 = begin(7, "[교재 7] 315프레임 2개에 각각 30서포트(3번 칸)와 10서포트(13번 칸)를 5볼트로 조립해요(2벌).", (0.0, 0.75))
f315a = s7.place("315프레임", np.eye(3), (0, 1, 0))
f315b = s7.place_next("315프레임", np.eye(3), hid(f315a, 0, 0), f315a, hid(f315a, 0, 0), offset=(0, 0, partlib.get("315프레임")["size"][2] + 20.0))
side_parts = {}
for f_ in (f315a, f315b):
    grp = [f_]
    for c_, nm in ((-25, "30서포트"), (25, "10서포트")):
        hh = hid(f_, c_, 0); b_ = s7.attach("5볼트", R_fl, {"p1": (f_, hh)}, joinOrder=1)
        grp += [b_, s7.recv(nm, R_fl, {"h1": (b_, "p1")}, dir=[0, 1, 0], against=(f_, hh), holeThick=True, joinOrder=2)]
    side_parts[f_] = grp
# 8·9번: 옆판을 135브라켓 2구 날개 윗면에(8 = 로봇 오른쪽 -X, 9 = 왼쪽 +X), 8볼트 2·너트 2
O_cam = lambda sg: X * sg
for k, sg, f_, camT in ((8, -1, f315a, -2.4), (9, 1, f315b, 2.4)):
    nv_ = M @ (Y * (1 + h2) + O_cam(sg) * h2); nv_ = nv_ / np.linalg.norm(nv_)   # 책 8·9번: 판 윗면과 옆판이 함께 보이는 쪽(두 면 법선의 합)
    st = begin(k, "[교재 %d] 옆판(315프레임)의 8번 칸 두 구멍을 %s 135브라켓에 8볼트 2개와 너트 2개로 조립해요." % (k, "오른쪽" if sg < 0 else "왼쪽"), (float(np.arctan2(nv_[0], nv_[2])), float(np.arccos(nv_[1]))))
    br = side135[sg]; O = X * sg
    n_w = M @ ((Y + O) * h2); a_w = M @ Z
    Rf = cols(a_w, n_w, np.cross(a_w, n_w))
    zsg = {"h1": 5 * sg, "h2": -5 * sg}                        # 브라켓 h1(꺾임 쪽)·h2(끝) ↔ 판의 두 줄
    fh = hid(f_, 0, zsg["h1"]); piv = f_.hole(fh)["pos"].copy()
    tgt = br.hole("h1")["pos"] + n_w * (br.hole("h1")["len"] + 2.0) / 2
    st.move_made(Group("옆판%d" % k, side_parts[f_]), Rf, pivot=piv, shift=tuple(tgt - piv), dir=V(n_w), group="옆판%d" % k,
                 marks={id(f_): [V(br.hole(h_)["pos"] + n_w * br.hole(h_)["len"] / 2) for h_ in ("h1", "h2")]})
    Rn = cols(a_w, -n_w, np.cross(a_w, -n_w))
    for bh in ("h1", "h2"):
        fh = hid(f_, 0, zsg[bh])
        b_ = st.attach("8볼트", Rf, {"p1": (f_, fh)}, joinOrder=1)
        st.recv("너트", Rn, {"h1": (b_, "p1")}, joinOrder=2)
# 10번: 창고 5 — 작은바퀴 2개에 30서포트·10서포트, 뒤에서 5볼트 4
s10 = begin(10, "[교재 10] 작은바퀴 2개에 각각 30서포트와 10서포트를 5볼트로 조립해요(2벌).", (3.14, 0.7))
w1 = s10.place("작은바퀴", np.eye(3), (0, 4.5, 0))
w2 = s10.place_next("작은바퀴", np.eye(3), "h1", w1, "h1", offset=(partlib.get("작은바퀴")["size"][0] + 20.0, 0, 0))
wheels = {}
for w_ in (w1, w2):
    grp = [w_]
    for hh, nm in (("h5", "30서포트"), ("h2", "10서포트")):
        b_ = s10.attach("5볼트", R_fl, {"p1": (w_, hh)}, joinOrder=1)
        grp += [b_, s10.recv(nm, R_fl, {"h1": (b_, "p1")}, dir=[0, 1, 0], against=(w_, hh), holeThick=True, joinOrder=2)]
    wheels[w_] = grp
# 11번: 바퀴를 모터 축에 끼우고 5볼트 2 — 30서포트: 왼쪽 바퀴 뒤(-Z), 오른쪽 바퀴 앞(+Z) (교재 13 그림)
s11 = begin(11, "[교재 11] 바퀴 2개를 양쪽 DC모터 축에 끼우고 5볼트 2개로 고정해요.", (3.14, 0.6))
for st_, sg, w_ in ((st1, 1, w1), (st2, -1, w2)):
    mo = part(st_, "DC모터"); ax = X * sg; mh, wh = mo.hole("h1"), w_.hole("h1")
    tgt = mh["pos"] - ax * (wh["len"] - mh["len"]) / 2
    piv = wh["pos"].copy()
    s11.move_made(Group("바퀴%d" % (1 if sg > 0 else 2), wheels[w_]), cols(Z * sg, ax, Y), pivot=piv, shift=tuple(tgt - piv), dir=V(ax), group="바퀴%d" % (1 if sg > 0 else 2))
    s11.attach("5볼트", cols(np.cross(ax, Y), ax, np.cross(np.cross(ax, Y), ax)), {"p1": (mo, "h1")}, joinOrder=2)
# 12번: 건전지 케이스(날개 위·몸통 아래) + 메인보드1 을 20서포트 4개 위에, 8볼트 4
s12 = begin(12, "[교재 12] 20서포트 4개 위에 건전지 케이스와 메인보드를 겹쳐 올리고 8볼트 4개로 조립해요.", (-2.7, 0.7))
tops = [q.hole("h1")["pos"] + Y * q.hole("h1")["len"] / 2 for q in s4.parts if q.n == "20서포트"]
tf, tr = [t for t in tops if t[2] > 5], [t for t in tops if t[2] <= 5]
ang = np.arctan2(np.mean([t[1] for t in tf]) - np.mean([t[1] for t in tr]), np.mean([t[2] for t in tf]) - np.mean([t[2] for t in tr]))   # 앞뒤 지지대 높이 차만큼 기울인다
T = np.array([[1, 0, 0], [0, np.cos(ang), np.sin(ang)], [0, -np.sin(ang), np.cos(ang)]]); n12 = T @ Y
R_mb = T @ cols(-X, Y, -Z)                  # 메인보드: 핀 커넥터 앞(+Z)·버튼 뒤
sup = [q for q in s4.parts if q.n == "20서포트"]
sf = max(sup, key=lambda q: q.hole("h1")["pos"][0] + q.hole("h1")["pos"][2])   # 앞쪽 +X 지지대
R_c = T @ R_fl
_hl = lambda n, i: next(h["len"] for h in partlib.get(n)["holes"] if h["id"] == i)
hc = sf.hole("h1")["pos"] + Y * sf.hole("h1")["len"] / 2 + n12 * _hl("건전지 케이스", "h26") / 2   # 케이스 h26(앞쪽 +X 모서리) 날개가 지지대 끝에 닿는다
hm = hc + n12 * (_hl("건전지 케이스", "h26") + _hl("메인보드1", "h13")) / 2                          # 메인보드 h13 날개가 케이스 날개 위에 닿는다
case = s12.place_next("건전지 케이스", R_c, "h26", sf, "h1", offset=tuple(hc - sf.hole("h1")["pos"]), dir=V(n12), joinOrder=1)
mb = s12.place_next("메인보드1", R_mb, "h13", case, "h26", offset=tuple(hm - hc), dir=V(n12), joinOrder=2)
for wx in (35, -35):
    for wz in (30, -30):
        s12.attach("8볼트", T, {"p1": (mb, hid(mb, -wx, -wz))}, joinOrder=3)
s13 = SKEL[12]; s13.note = "[교재 13] 전원 케이블을 연결하고, 왼쪽·오른쪽 DC모터 케이블을 메인보드의 같은 쪽 커넥터에 검정 선이 아래로 오게 꽂아요."
s13.cam = (3.14, 0.35, False, None, None, None); s13.camSrc = "eye"
# 13번 케이블(줄 bands, 큐보 _cables 와 같은 형식): 모터선 검정(아래)·흰색 2가닥 — 모터에서 나온 토막 끝 → 메인보드 L·R 커넥터, 전원선 = 케이스 → 메인보드 BAT
def _smooth(P, n=7):
    P = [np.array(a, float) for a in P]; Q = [P[0]] + P + [P[-1]]; out = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [[round(float(v), 2) for v in q] for q in out + [P[-1]]]
def _band(P, r, color): return {"pts": P, "closed": False, "r": r, "color": color}
on_mb = lambda x, y, z: mb.p + R_mb @ np.array([x, y, z], float)
cables = []
# 메타 DC모터선 = 검정·흰색 2선 + 2핀(부품규격.md). 표시 형식은 스카이(cubo_finish_sky motor_leads·motor_mb_ends): 양쪽 토막선 + 좌우 색 띠 + 단자 테두리. 큐보 3선·흰 선을 쓰지 않는다.
BLK, WHT = 0x111214, 0xffffff
seg = lambda P, r, c: [_band([[round(float(v), 2) for v in a_], [round(float(v), 2) for v in b_]], r, c) for a_, b_ in zip(P, P[1:])]
for st_, sg, col in ((st1, 1, 0xe0182d), (st2, -1, 0x2563eb)):     # 왼쪽 모터 = L(빨강 띠), 오른쪽 = R(파랑 띠)
    mo = part(st_, "DC모터"); lx = -21.5 * sg; out = mo.R @ np.array([1.0, 0, 0])   # out = 선이 모터에서 나가는 쪽(뒤)
    for dz, o, wc in ((1.3, -1.0, BLK), (-1.3, 1.0, WHT)):         # 책 13번: 검정색 선이 아래(버튼 쪽)
        w = [on_mb(lx, 9, -7.5 + dz), on_mb(lx, 15, -7.5 + dz), on_mb(lx - 9 * sg, 17, -7.5 + dz), on_mb(lx - 20 * sg, 14, -7.5 + dz)]
        cables += seg([on_mb(lx, 4, -7.5 + dz), w[0]], 1.2, 0x161616) + seg(w, 0.9, wc)           # 꽂힌 2핀 플러그 + 짧은 선
        e = mo.p + mo.R @ np.array([31.0, -15.5, -1.44 * o])                                      # 모터 부품의 선 토막 끝(축 쪽 끝·아랫면, make-metasky-parts pinWire)
        cables += seg([e, e + out * 16], 0.9, wc)
    cables += seg([on_mb(lx - 11 * sg, 16.6, -7.5), on_mb(lx - 15 * sg, 15.6, -7.5)], 2.6, col)     # 색 띠(보드 쪽)
    z_ = mo.p + mo.R @ np.array([31.0, -15.5, 0])
    cables += seg([z_ + out * 6, z_ + out * 10], 2.6, col)                                         # 색 띠(모터 쪽)
    c_ = [on_mb(lx + dx, 6.3, -7.5 + dz) for dx, dz in ((-3.4, -3.0), (3.4, -3.0), (3.4, 3.0), (-3.4, 3.0))]
    cables += seg(c_ + c_[:1], 0.45, col)                                                          # 단자 테두리
j = on_mb(-8, 0, 36)                                                              # BAT 잭(버튼 쪽 옆면)
cables.append(_band(_smooth([j, j + (0, -1, -5), j + (6, -16, -11), j + (-6, -26, -12), j + (-16, -18, -7), j + (-12, -12, 3)]), 1.4, 0x111111))
cables.append(_band([[round(float(v), 2) for v in j + (0, 0, k)] for k in (1.0, -5.0)], 2.2, 0x111111))
s13.kw["bands"] = cables; s13.kw["madeNoPart"] = True
s13.kw["bookMark"] = {"type": "caution", "label": "모터선 왼쪽 L(빨강) · 오른쪽 R(파랑)"}
# 완성 화면·13번: 작동방법 = 1번 모드(교재 1단계 16쪽) — 메인보드 모드칸 1(왼쪽 첫 회색 칸, 부품 x -15.5·z -15.5) 파랑
cables.append(_band([[round(float(v), 2) for v in on_mb(-15.5 + dx, 6.3, -15.5)] for dx in (-1.6, 1.6)], 1.45, 0x29a9e0))
s13.kw["bands"] = cables
A.meta["finalBands"] = list(cables)
import stepchecks_meta; stepchecks_meta.apply(A, "met01")
# ── 처음 정리(03 부품·04 창고) 1차 — 책 그림에서 센 값(LIST 합과 일치) ──
USED = {1: "DC모터 1, 39브라켓 1, 22브라켓 1, 5볼트 2, 8볼트 2, 너트 2", 2: "DC모터 1, 39브라켓 1, 22브라켓 1, 5볼트 2, 8볼트 2, 너트 2",
        3: "메인프레임 1, 135브라켓 2, 8볼트 4, 너트 4", 4: "20서포트 4, 5볼트 2", 5: "111프레임 1, 5볼트 2", 6: "135브라켓 2, 8볼트 4, 너트 4",
        7: "315프레임 2, 30서포트 2, 10서포트 2, 5볼트 4", 8: "8볼트 2, 너트 2", 9: "8볼트 2, 너트 2", 10: "작은바퀴 2, 30서포트 2, 10서포트 2, 5볼트 4",
        11: "5볼트 2", 12: "메인보드1 1, 건전지 케이스 1, 8볼트 4", 13: "없음(합치는 단계)"}
for _i, _u in USED.items():
    _pp = A.steps[_i - 1].note.split("\n▣ 사용 부품:")
    _tail = ("\n" + _pp[1].split("\n", 1)[1]) if len(_pp) > 1 and "\n" in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + "\n▣ 사용 부품: " + _u + _tail
# 창고: 1·2번 = 모터 조립 2벌(창고 1·2), 3번 = 앞판(창고 3), 4번부터 창고 1로 합침. 7번(옆판 2장)=창고 4, 10번(바퀴)=창고 5.
SLOT = {1: 1, 2: 2, 3: 3, 4: 1, 5: 1, 6: 1, 7: 4, 8: 1, 9: 1, 10: 5, 11: 1, 12: 1, 13: 1}
HIST = {2: "창고 2에서 두 번째 모터 조립", 3: "창고 3에서 앞판 조립", 4: "1번·2번 모터 조립과 3번 앞판을 창고 1로 불러와 합침", 7: "창고 4에서 옆판 2벌 조립", 8: "창고 4의 옆판을 창고 1로 불러와 조립", 10: "창고 5에서 바퀴 2벌 조립", 11: "창고 5의 바퀴를 창고 1로 불러와 조립"}
HIDE = {8: ["7:%d" % s7.parts.index(q_) for q_ in side_parts[f315b]], 2: [1], 3: [1, 2], 7: [1, 2, 3, 4, 5, 6], 10: [1, 2, 3, 4, 5, 6, 7, 8, 9]}
SHOW = {4: [2, 3], 8: [7], 9: [7], 11: [10]}
for _i, _v in SLOT.items():
    _kw = A.steps[_i - 1].kw; _kw["slot"] = _v
    if _i in HIST: _kw["history"] = HIST[_i]
    if _i in HIDE: _kw["hideMade"] = {str(k): "%s번(다른 창고)" % str(k).split(":")[0] for k in HIDE[_i]}
    if _i in SHOW: _kw["showMade"] = SHOW[_i]
import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
# 완성 화면만: 바퀴와 앞판 끝이 같이 바닥에 닿게 X 축으로 기울인다(사용자 2026-12-23 "기울여서 바닥수평에 맞춰")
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
_ths = np.radians(np.arange(-45, 45.05, 0.1)); _th = min((t for t in _ths if abs(_d(t)) < 0.3), key=abs)
_w, _o, _Mx = _low(_th)
A.meta["xform"] = [{"at": len(A.steps) + 1, "m": [[round(float(v), 6) for v in r] for r in _Mx], "t": [0.0, round(float(-min(_w, _o)), 2), 0.0]}]
print("완성 기울임(도):", round(float(np.degrees(_th)), 1))
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met01_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met01_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
