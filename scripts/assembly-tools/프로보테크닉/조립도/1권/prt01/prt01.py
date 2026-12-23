# 프로보 테크닉 1권 새요(교재 12~14쪽, PDF 14~16쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 16개 종류):
#   CPU보드 1
#   파랑LED센서 1
#   L탭2X3 2
#   배터리 케이스 1
#   타이어 2
#   11프레임 2
#   3X15프레임 2
#   8mm볼트 4
#   5mm볼트 12
#   휠 2
#   10mm서포트 4
#   20mm서포트 2
#   30mm서포트 4
#   8X12프레임 1
#   플랜지너트 8
#   3핀 케이블 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib_technic.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib_technic import *

A = Asm("prt-1-prt01", "새요", "교재 12~14쪽 · 새요 (1~9단계)", camera={"target": [0, 90, 20], "radius": 420, "theta": 0.4, "phi": 1.2},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("prt01_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("prt01_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

_PAGE = {1: 12, 2: 12, 3: 12, 4: 13, 5: 13, 6: 13, 7: 14, 8: 14, 9: 14}
for _n in range(1, 10): A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True)
for _s in A.steps: _s.cam = (0.8, 1.0, False, None, None, None); _s.camSrc = "guess"
SKEL = A.steps
def cols(x, y, z): return np.column_stack([x, y, z]).astype(float)
X = np.array([1.0, 0, 0]); Y = np.array([0, 1.0, 0]); Z = np.array([0, 0, 1.0])   # 로봇 앞 = +Z, 왼쪽 = +X, 위 = +Y
# ── 1 ── 교재 12쪽: 배터리 케이스(귀 판 위) 양옆에 L탭2X3, 아래에서 30mm서포트(앞 구멍)·5mm볼트(뒤 구멍)
s1 = SKEL[0]; s1.kw.pop("noPart", None)
case = s1.place("배터리 케이스", np.diag([1.0, -1.0, -1.0]), (0, 27.5 + 1.25, 0))   # 귀 판이 위, 빨간 스위치는 뒤(책 앞면에는 없음), 서포트 끝 y=3.25(3번의 3X15프레임 두께 2 + 5mm볼트 머리 1.25 자리)
R_up = np.diag([1.0, -1.0, -1.0])          # 서포트·볼트: 돌기(나사)가 위
R_tab = cols(Z, Y, -X)                     # L탭: 세운 3구가 앞(+Z), 눕힌 2구가 뒤로
for h_s, h_b in (("h26", "h24"), ("h13", "h11")):   # (앞 구멍 z=+30, 뒤 구멍 z=+20) — 로봇 왼쪽(+X), 오른쪽(-X)
    sup = s1.attach("30mm서포트", R_up, {"p1": (case, h_s)}, joinOrder=1)
    bolt = s1.attach("5mm볼트", R_up, {"p1": (case, h_b)}, joinOrder=1)
    s1.recv("L탭2X3", R_tab, {"h2": (bolt, "p1"), "h1": (sup, "p1")}, dir=[0, 1, 0], against=(case, h_s), holeThick=True, joinOrder=2)
s1.note = "[교재 1] 배터리 케이스 양옆 귀 위에 L탭2X3 2개를 올리고, 아래에서 30mm서포트 2개와 5mm볼트 2개로 고정해요."
s1.cam = (0.8, 0.95, False, None, None, None); s1.camSrc = "eye"
def begin(k, note):
    st = SKEL[k - 1]; st.kw.pop("noPart", None); st.note = note; st.cam = (0.8, 0.95, False, None, None, None); st.camSrc = "eye"; return st
def hid(R, n, x, z):   # 부품 로컬 (x, z) 자리의 구멍 id
    return min(partlib.get(n)["holes"], key=lambda h: (h["pos"][0] - x) ** 2 + (h["pos"][2] - z) ** 2)["id"]
def one(k, n): return [q for q in SKEL[k - 1].parts if q.n == n]
# ── 2 ── 교재 12쪽: 뒤 귀 구멍(z=0, 앞에서 4번째)에 아래 30mm서포트 · 위 20mm서포트
s2 = begin(2, "[교재 2] 배터리 케이스 뒤쪽 귀 구멍에 아래에서 30mm서포트 2개를 끼우고 위에서 20mm서포트 2개를 돌려 끼워요.")
for h_ in ("h20", "h7"):   # 로봇 왼쪽(+X), 오른쪽(-X) — z=0
    lo = s2.attach("30mm서포트", R_up, {"p1": (case, h_)}, joinOrder=1)
    s2.recv("20mm서포트", R_up, {"h1": (lo, "p1")}, dir=[0, 1, 0], against=(case, h_), holeThick=True, joinOrder=2)
# ── 3 ── 교재 12쪽: 30mm서포트 밑에 3X15프레임 2개(긴 쪽 앞뒤, 가운데 줄), 아래에서 5mm볼트 4개
s3 = begin(3, "[교재 3] 30mm서포트 4개 밑에 3X15프레임 2개를 긴 쪽이 앞뒤가 되게(서포트는 안쪽 줄) 대고 아래에서 5mm볼트 4개로 조립해요.")
R_fr = cols(Z, Y, -X)                       # 프레임: 긴 쪽(부품 x) = 앞(+Z)
for front, rear, zin in zip(one(1, "30mm서포트"), one(2, "30mm서포트"), (5, -5)):   # zin = 프레임 안쪽 줄(로봇 몸 쪽). 왼쪽(+X) 프레임은 부품 z +5, 오른쪽은 -5
    g = front.hole("h1"); h = hid(R_fr, "3X15프레임", 15, zin)   # 교재 03 6배 확대: 15칸 × 3줄, 앞 서포트 = 안쪽 줄 앞에서 5번째 칸, 뒤 서포트 = 11번째 칸(6칸 = 30mm)
    low = g["pos"] - Y * (g["len"] / 2)     # 서포트 밑면
    f = s3.place_next("3X15프레임", R_fr, h, front, "h1", offset=tuple(low - g["pos"] - Y * (partlib.get("3X15프레임")["holes"][0]["len"] / 2)), dir=[0, -1, 0], joinOrder=1)
    for x_ in (15, -15):
        s3.attach("5mm볼트", R_up, {"p1": (f, hid(R_fr, "3X15프레임", x_, zin))}, joinOrder=2)
# ── 4 ── 교재 13쪽: 20mm서포트 위에 CPU보드(전화선 잭 앞 오른쪽 = 로봇 +X, 전원 버튼 -X), 플랜지너트 2
s4 = begin(4, "[교재 4] 20mm서포트 2개 위에 CPU보드를 올리고 플랜지너트 2개로 조여요.")
left, right = one(2, "20mm서포트")   # 로봇 왼쪽(+X), 오른쪽(-X)
cpu = s4.recv("CPU보드", np.eye(3), {hid(np.eye(3), "CPU보드", 35, 0): (left, "p1"), hid(np.eye(3), "CPU보드", -35, 0): (right, "p1")}, dir=[0, 1, 0], joinOrder=1)
for sup in (left, right):
    s4.recv("플랜지너트", np.eye(3), {"h1": (sup, "p1")}, dir=[0, 1, 0], joinOrder=2)
# ── 5 ── 교재 13쪽: 창고 2에서 앞판. 8X12프레임(가로 12칸·세로 8칸) 앞(+Z)에 10mm서포트 4, 뒤에서 플랜지너트 4
s5 = begin(5, "[교재 5] 8X12프레임 앞에 10mm서포트 4개를 끼우고 뒤에서 플랜지너트 4개로 조여요. 위 2개는 가운데 띠 좌우, 아래 2개는 세로 띠 아래에 나란히.")
R_pl = cols(X, Z, -Y)                       # 판을 세움: 긴 쪽(부품 x)=로봇 좌우, 판 앞면(부품 +y)=+Z
plate = s5.place("8X12프레임", R_pl, (0, 39, 0))   # 창고 2 바닥에 세움(높이 78의 절반)
_xs = sorted({h["pos"][0] for h in partlib.get("8X12프레임")["holes"]})
_zs = sorted({h["pos"][2] for h in partlib.get("8X12프레임")["holes"]})
def cell(c, r): return hid(R_pl, "8X12프레임", _xs[c - 1], _zs[r - 1])   # c = 왼쪽(-X)부터 1~12, r = 위부터 1~8
sup5 = {}
for c, r in ((3, 4), (10, 4), (6, 7), (7, 7)):
    sup5[(c, r)] = s5.attach("10mm서포트", R_pl, {"p1": (plate, cell(c, r))}, joinOrder=1)
for sup in sup5.values():
    s5.recv("플랜지너트", cols(X, -Z, Y), {"h1": (sup, "p1")}, dir=[0, 0, -1], joinOrder=2)
s5.cam = (0.95, 1.15, False, None, None, None)
# ── 6 ── 교재 13쪽: 앞판 아래 10mm서포트 2개(6·7칸, 7줄) 앞에 파랑LED센서(귀가 아래, 몸통이 위), 앞에서 5mm볼트 2개
s6 = begin(6, "[교재 6] 아래쪽 10mm서포트 2개 앞에 파랑LED센서의 귀를 대고 앞에서 5mm볼트 2개로 조여요. 센서 몸통은 위로 가요.")
R_led = cols(-Y, Z, -X)                     # 센서 귀(부품 +x)가 아래, 몸통 두께 방향(+y)이 앞(+Z), 귀 구멍 2개(부품 z)는 좌우
led = s6.place_rest("파랑LED센서", R_led, "h1", sup5[(6, 7)], "h1", toward=(0, 0, 1), dir=[0, 0, 1], joinOrder=1)
for h_ in ("h1", "h2"):
    s6.attach("5mm볼트", R_pl, {"p1": (led, h_)}, joinOrder=2)
s6.cam = (0.95, 1.15, False, None, None, None)
# ── 7 ── 교재 14쪽: 창고 2 앞판을 L탭 세운 구멍 위 2개(3·10칸 7·8줄)에 앞에서 5mm볼트 4개, 앞판 위 가운데(1줄 6·7칸)에 11프레임 2개(V자)를 8mm볼트+플랜지너트로
s7 = begin(7, "[교재 7] 11프레임 2개를 앞판 위 가운데에 V자로 8mm볼트 2개·뒤 플랜지너트 2개로 조이고, 앞판을 L탭 세운 구멍에 앞에서 5mm볼트 4개로 조립해요.")
ltab_l, ltab_r = one(1, "L탭2X3")   # +X, -X
h_ = ltab_r.hole("h4"); move_ = h_["pos"] + Z * ((h_["len"] + plate.hole(cell(3, 8))["len"]) / 2) - plate.hole(cell(3, 8))["pos"]   # 앞판 8줄 = L탭 가운데 구멍(h4), 7줄 = 위 구멍(h5)
front = Group("앞판", [q for k in (5, 6) for q in SKEL[k - 1].parts])
s7.move_made(front, np.eye(3), pivot=plate.p.copy(), shift=tuple(move_), dir=[0, 0, 1], noGuide=True)
th = np.radians(35)   # 더듬이 벌어진 각: 교재 완성 사진(00)의 양쪽 프레임 기울기(왼 26°·오른 41°, 원근) 평균 — 추정
for sgn, c in ((-1, 6), (1, 7)):   # 왼쪽 화면(-X) 프레임은 6칸, 오른쪽(+X)은 7칸
    u = np.array([sgn * np.sin(th), np.cos(th), 0.0])
    fr = s7.place_rest("11프레임", cols(u, Z, np.cross(u, Z)), "h1", plate, cell(c, 1), toward=(0, 0, 1), dir=[0, 0, 1], joinOrder=1)
    b8 = s7.attach("8mm볼트", R_pl, {"p1": (fr, "h1")}, joinOrder=2)
    s7.recv("플랜지너트", cols(X, -Z, Y), {"h1": (b8, "p1")}, dir=[0, 0, -1], against=(plate, cell(c, 1)), joinOrder=3)
for c in (3, 10):
    for r in (7, 8):
        s7.attach("5mm볼트", R_pl, {"p1": (plate, cell(c, r))}, joinOrder=4)
s7.cam = (0.95, 1.15, False, None, None, None)
# ── 8 ── 교재 14쪽: 위쪽 10mm서포트 2개 앞에 바퀴(휠+타이어), 앞에서 8mm볼트 2개
s8 = begin(8, "[교재 8] 위쪽 10mm서포트 2개에 바퀴 2개를 대고 앞에서 8mm볼트 2개로 조여요.")
for c in (3, 10):
    wheel = s8.place_rest("바퀴", R_pl, "h1", sup5[(c, 4)], "h1", toward=(0, 0, 1), dir=[0, 0, 1], joinOrder=1)
    s8.attach("8mm볼트", R_pl, {"p1": (wheel, "h1")}, joinOrder=2)   # 머리는 휠 뒤쪽 3mm 턱에 걸리고 끝 5mm 가 10mm서포트에 들어간다
s8.cam = (0.8, 1.1, False, None, None, None)
# ── 9 ── 교재 14쪽: 전원선(배터리 케이스 → CPU보드 POWER), 3핀 케이블(파랑LED센서 윗면 → B1). 긴 선은 그리지 않는다(양 끝 잭 + 토막)
s9 = begin(9, "[교재 9] 배터리 케이스 전원선을 CPU보드 POWER 에 꽂고, 파랑LED센서를 3핀 케이블로 B1 에 연결해요.")
s9.kw["madeNoPart"] = True
import cubo_finish_technic as cf   # 선은 긴 중간 선 없이 양 끝 잭 + 짧은 토막만(5_부품사전 "3P 케이블"). 색은 교재 09 확대: 전원 검정·빨강, 3핀 검정·아이보리·아이보리
IVORY, RED = 0xeee3c0, 0xd42020
def _stub(p, v, cols_):   # p = 잭 끝 가운데, v = 선이 나오는 쪽(8mm), cols_ = 색 순서(X 로 2.5 간격)
    dx = [2.5, 0.0, -2.5] if len(cols_) == 3 else [1.25, -1.25]
    return [{"pts": [[p[0] + d, p[1], p[2]], [p[0] + d + v[0], p[1] + v[1], p[2] + v[2]]], "closed": False, "r": 0.9, "color": c} for d, c in zip(dx, cols_)]
def _flat(bands, x, z):   # 메인보드 쪽 잭·선·띠는 가로(Z, 3핀 줄 방향)로 나란히(사용자 2026-12-24): X 벌림을 Z 벌림으로 90° 돌린다
    return [dict(b, pts=[[x - (q[2] - z), q[1], z + (q[0] - x)] for q in b["pts"]]) for b in bands]
def _sq(x, y0, y1, z):   # 3핀 듀폰 사각 잭(검정, 사용자 2026-12-24): 가는 원기둥을 겹쳐 7.6×3.2 네모로
    return [{"pts": [[x + i, y0, z + j], [x + i, y1, z + j]], "closed": False, "r": 1.0, "color": 0x111111} for i in (-2.8, -1.9, -0.9, 0.0, 0.9, 1.9, 2.8) for j in (-0.6, 0.0, 0.6)]
def _box(x, z, hx, hz, y=65.3, color=0xff2d75):   # CPU보드 윗면 포트 테두리(cable3.port_mark 와 같은 모양 — 그쪽 좌표는 큐보 보드 전용이라 CPU보드 포트 자리로 직접)
    pts = [[x - hx, y, z - hz], [x + hx, y, z - hz], [x + hx, y, z + hz], [x - hx, y, z + hz], [x - hx, y, z - hz]]
    return [{"pts": [a_, b_], "closed": False, "r": 0.45, "color": color} for a_, b_ in zip(pts, pts[1:])]
_bk3 = (0x111111, IVORY, IVORY)
_cables = (_sq(0.0, 82.25, 87.0, 53.45) + _flat(_sq(25.6, 61.0, 70.0, 22.0), 25.6, 22.0)   # 3핀 잭 2개(센서 윗면, B1)
    + [{"pts": [[-23.6 + i * 0.8, 61.0, -25.0 + j * 0.8], [-23.6 + i * 0.8, 70.0, -25.0 + j * 0.8]], "closed": False, "r": 1.0, "color": 0xffffff} for i in (-2, -1, 0, 1, 2) for j in (-1, 0, 1)]   # PW 끝만 네모난 흰 잭(사용자 2026-12-24)
    + _stub((0.0, 87.0, 53.45), (0, 8, 0), _bk3) + _flat(_stub((25.6, 70.0, 22.0), (0, 8, 0), _bk3), 25.6, 22.0)
    + _stub((-23.6, 70.0, -25.0), (0, 8, 0), (0x111111, RED)) + _stub((0.0, 28.75, -35.5), (0, 0, -13.5), (0x111111, RED))
    + cf.ties([((0.0, 93.0, 53.45), cf.GREEN), ((0.0, 28.75, -47.0), cf.ORANGE)])
    + _flat(cf.ties([((25.6, 76.0, 22.0), cf.GREEN)]), 25.6, 22.0) + cf.ties([((-23.6, 76.0, -25.0), cf.ORANGE)])
    + _box(-23.6, -25.0, 4.0, 3.8) + _box(25.6, 22.0, 1.1, 3.8) + _box(26.4, 13.2, 1.9, 2.5))
s9.kw["bands"] = _cables
s9.cam = (2.3, 0.95, False, None, None, None)
A.meta["finalBands"] = _cables + _box(-23.5, -0.4, 5.0, 5.0, color=0xe0182d) + _box(-22.8, 10.9, 4.5, 3.4, color=0x1d7fe0)   # 동작 표시: 전원 버튼 빨강, 시작(S) 버튼 파랑(교재 15쪽)
A.meta["finalSlot"] = 0
for _i, (_th, _ph) in enumerate([(0.81, 1.04), (0.80, 1.05), (0.80, 1.06), (0.79, 1.03), (0.97, 1.14), (0.97, 1.15), (0.98, 1.24), (0.79, 1.01), (2.35, 1.03)]):   # 책 그림 카메라(prt01_cam.py → refs/prt01/NN_axes.json)
    A.steps[_i].cam = (_th, _ph, False, None, None, None); A.steps[_i].camSrc = "fit"
import stepchecks_technic as stepchecks; stepchecks.apply(A, "prt01")
# ── 처음 정리(03 부품·04 창고) 1차 — 책 그림에서 센 값(LIST 합과 일치) ──
USED = {1: "배터리 케이스 1, L탭2X3 2, 30mm서포트 2, 5mm볼트 2", 2: "20mm서포트 2, 30mm서포트 2", 3: "3X15프레임 2, 5mm볼트 4",
        4: "CPU보드 1, 플랜지너트 2", 5: "8X12프레임 1, 10mm서포트 4, 플랜지너트 4", 6: "파랑LED센서 1, 5mm볼트 2",
        7: "11프레임 2, 8mm볼트 2, 플랜지너트 2, 5mm볼트 4", 8: "휠 2, 타이어 2, 8mm볼트 2", 9: "3핀 케이블 1"}
for _i, _u in USED.items():
    _pp = A.steps[_i - 1].note.split("\n▣ 사용 부품:")
    _tail = ("\n" + _pp[1].split("\n", 1)[1]) if len(_pp) > 1 and "\n" in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + "\n▣ 사용 부품: " + _u + _tail
# 창고: 1~4번 = 몸통(창고 1), 5·6번 = 앞판(창고 2), 7번에서 창고 1로 합침
SLOT = {1: 1, 2: 1, 3: 1, 4: 1, 5: 2, 6: 2, 7: 1, 8: 1, 9: 1}
HIST = {5: "창고 2에서 앞판(8X12프레임) 조립", 7: "창고 2의 앞판을 창고 1로 불러와 조립"}
HIDE = {5: [1, 2, 3, 4], 6: [1, 2, 3, 4]}
SHOW = {7: [5, 6]}
for _i, _v in SLOT.items():
    _kw = A.steps[_i - 1].kw; _kw["slot"] = _v
    if _i in HIST: _kw["history"] = HIST[_i]
    if _i in HIDE: _kw["hideMade"] = {str(k): "%s번(다른 창고)" % k for k in HIDE[_i]}
    if _i in SHOW: _kw["showMade"] = SHOW[_i]
import moves_technic as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
_mh = max(e["hover"] for e in s7.kw["moveMade"].values())   # 7번 앞판은 _mh 만큼 떠 있다 — 앞에서 붙는 11프레임·8mm볼트는 그보다 더 앞에 뜬다(계산값)
for q in s7.parts:
    if q.n in ("11프레임", "8mm볼트"): q.extra["hover"] = round(q.extra["hover"] + _mh, 1)
import asmlib_technic as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.meta["lift"][str(len(A.steps) + 1)] = A.meta["lift"].get(str(len(A.steps)), 0.0)   # 완성 화면도 9번과 같은 올림(감독.md 완성 마무리 2) — 안 하면 도구-화면 칩·부품 파란 칠
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
# ── 부품 체크 (여기까지가 조립 — _mates_table_technic.py 가 여기서 자른다)
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("prt01_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("prt01_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
