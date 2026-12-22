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
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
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
HIDE = {2: [1], 3: [1, 2], 7: [1, 2, 3, 4, 5, 6], 10: [1, 2, 3, 4, 5, 6, 7, 8, 9]}
SHOW = {4: [2, 3], 8: [7], 9: [7], 11: [10]}
for _i, _v in SLOT.items():
    _kw = A.steps[_i - 1].kw; _kw["slot"] = _v
    if _i in HIST: _kw["history"] = HIST[_i]
    if _i in HIDE: _kw["hideMade"] = {str(k): "%d번(다른 창고)" % k for k in HIDE[_i]}
    if _i in SHOW: _kw["showMade"] = SHOW[_i]
import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met01_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met01_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
