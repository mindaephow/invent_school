# 프로보 테크닉 1권 2차시 에어크래프트(교재 22~29쪽, PDF 24~31쪽) — 조립 프로그램(asmlib)으로 만든다.  (PDF 쪽 = 교재 쪽 + 2)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 16개 종류):
#   DC모터(R-120) 2
#   11프레임 2
#   15프레임 2
#   3X15프레임 2
#   CPU보드 1
#   L2X2 4
#   배터리 케이스 1
#   타이어 1
#   8mm볼트 22
#   5mm볼트 7
#   휠 2
#   10mm서포트 2
#   20mm서포트 4
#   30mm서포트 4
#   8X12프레임 1
#   플랜지너트 27
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib_technic.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib_technic import *

A = Asm("prt-1-prt02", "에어크래프트", "교재 24~27쪽 · 에어크래프트 (1~12단계)", camera={"target": [0, 60, 0], "radius": 420, "theta": 0.75, "phi": 1.15},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("prt02_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("prt02_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

_PAGE = {n: 24 + (n - 1) // 3 for n in range(1, 13)}   # 교재 쪽(PDF 26~29쪽)
for _n in range(1, 13): A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True)
for _s in A.steps: _s.cam = (0.8, 1.0, False, None, None, None); _s.camSrc = "guess"
SKEL = A.steps
X = np.array([1.0, 0, 0]); Y = np.array([0, 1.0, 0]); Z = np.array([0, 0, 1.0])   # 로봇 앞(프로펠러) = +Z, 왼쪽 = +X, 위 = +Y

def cols(x, y, z): return np.column_stack([x, y, z]).astype(float)
def hid(n, x, z):   # 부품 로컬 (x, z) 자리의 구멍 id
    return min(partlib.get(n)["holes"], key=lambda h: (h["pos"][0] - x) ** 2 + (h["pos"][2] - z) ** 2)["id"]
def cell(c, r): return hid("8X12프레임", 55 - 10 * (c - 1), 35 - 10 * (r - 1))   # c = 앞(+Z)부터 1~12, r = 로봇 오른쪽(-X)부터 1~8
def begin(k, note):
    st = SKEL[k - 1]; st.kw.pop("noPart", None); st.note = note + "\n" + st.note[st.note.index("▣"):] if "▣" in st.note else note; return st
def one(k, n): return [q for q in SKEL[k - 1].parts if q.n == n]
R_pl = cols(Z, Y, -X)          # 8X12 판: 긴 쪽(부품 x) = 앞(+Z), 윗면 = +Y
R_up = np.diag([1.0, -1.0, -1.0])   # 뒤집기(돌기 위 / 너트 넓은 면 아래쪽 판 밑)
YP = 70                        # 판 가운데 높이: 아래에 30mm서포트·모터·바퀴(5·6번)가 매달린다
# ── 1 ── 교재 24쪽: 8X12프레임 밑 양옆 3X15프레임, 8mm볼트 4(밑) → 20mm서포트 4(위, 칸 3·4, 줄 1·8), 10mm서포트 2(칸 10, 줄 1·8, 밑 플랜지너트)
s1 = begin(1, "[교재 1] 8X12프레임 밑에 3X15프레임 2개를 양옆으로 대고, 밑에서 8mm볼트 4개를 끼워 20mm서포트 4개로 조여요. 뒤쪽에는 10mm서포트 2개를 위에서 끼우고 밑에서 플랜지너트로 조여요.")
plate = s1.place("8X12프레임", R_pl, (0, YP, 0))
for r, sx in ((1, -1), (8, 1)):   # sx = 그 줄의 바깥 방향(-X 오른쪽, +X 왼쪽)
    R_fr = cols(X * sx, Y, Z * sx)   # 3X15: 긴 쪽(부품 x)이 바깥, 안쪽 끝 구멍(부품 x=-35)이 판 가장자리 줄
    fr = s1.place_next("3X15프레임", R_fr, hid("3X15프레임", -35, 5 * sx), plate, cell(3, r), offset=(0, -2, 0), dir=[0, -1, 0], joinOrder=1)
    for c in (3, 4):   # 3X15의 3줄 중 양쪽 끝 줄(10mm 간격) = 판의 3·4번 칸
        h = hid("3X15프레임", -35, sx * (5 if c == 3 else -5))
        b = s1.attach("8mm볼트", R_up, {"p1": (fr, h)}, joinOrder=2)
        s1.recv("20mm서포트", R_up, {"h1": (b, "p1")}, dir=[0, 1, 0], against=(plate, cell(c, r)), holeThick=True, joinOrder=1)
for r in (1, 8):
    sup = s1.attach("10mm서포트", np.eye(3), {"p1": (plate, cell(10, r))}, joinOrder=1)
    s1.recv("플랜지너트", R_up, {"h1": (sup, "p1")}, dir=[0, -1, 0], against=(plate, cell(10, r)), holeThick=True, joinOrder=2)
# ── 2 ── 교재 24쪽: 창고 2. DC모터 귀 뒤에 L2X2 2개(눕힌 면 아래·뒤로), 뒤에서 8mm볼트 4, 앞에서 플랜지너트 4
s2 = begin(2, "[교재 2] DC모터 양쪽 귀 뒤에 L2X2 2개를 대고(눕힌 면은 아래), 뒤에서 8mm볼트 4개를 끼워 앞에서 플랜지너트 4개로 조여요.")
R_mot = cols(X, Z, -Y)                  # 출력축(부품 +y) = 앞(+Z), 부품 +x = 로봇 왼쪽(+X), 홈(부품 -z) = 위
motor = s2.place("DC모터(R-120)", R_mot, (0, 10, 0))
R_L = cols(Z, Y, -X)                    # L2X2: 세운 면(부품 +x 끝)이 앞, 눕힌 면이 아래에서 뒤로
for sx in (-1, 1):
    lo, up = (hid("DC모터(R-120)", 25 * sx, 5), hid("DC모터(R-120)", 25 * sx, -5))   # 부품 z +5 = 아래 구멍
    mh = motor.hole(lo)
    lt = s2.place_next("L2X2", R_L, "h3", motor, lo, offset=(0, 0, -(mh["len"] + 1) / 2), dir=[0, 0, -1], joinOrder=1)
    for lh, m in (("h3", lo), ("h4", up)):
        b = s2.attach("8mm볼트", cols(X, -Z, Y), {"p1": (lt, lh)}, joinOrder=2)
        s2.recv("플랜지너트", cols(X, Z, -Y), {"h1": (b, "p1")}, dir=[0, 0, 1], against=(motor, m), holeThick=True, joinOrder=3)
# ── 3 ── 교재 24쪽: 창고 2 모터를 창고 1 판 앞 위로. L 눕힌 구멍 = 칸 1·2, 줄 1·6 (출력축이 앞 가장자리 밖, 판 가운데 줄)
s3 = begin(3, "[교재 3] 모터를 판 앞쪽 위에 올리고 위에서 8mm볼트 4개를 끼워 밑에서 플랜지너트 4개로 조여요. 출력축은 앞을 향해요.")
lts = [q for q in s2.parts if q.n == "L2X2"]   # [0] = -X, [1] = +X
lh = lts[0].hole("h1")                    # 눕힌 앞 구멍
move_ = plate.hole(cell(1, 1))["pos"] + Y * ((lh["len"] + plate.hole(cell(1, 1))["len"]) / 2) - lh["pos"]
s3.move_made(Group("위 모터", list(s2.parts)), np.eye(3), pivot=motor.p.copy(), shift=tuple(move_), dir=[0, 1, 0], marks="auto", recv=lts)
for lt, r in zip(lts, (1, 6)):
    for h_, c in (("h1", 1), ("h2", 2)):
        b = s3.attach("8mm볼트", np.eye(3), {"p1": (lt, h_)}, hostPose=True, joinOrder=1)
        s3.recv("플랜지너트", R_up, {"h1": (b, "p1")}, dir=[0, -1, 0], against=(plate, cell(c, r)), holeThick=True, joinOrder=2)
for lt in lts:   # 옮긴 L의 눕힌 구멍 안내점 = 이번 번호 볼트 돌기 끝
    s3.kw["moveMade"]["2:%d" % s2.parts.index(lt)]["marks"] = join_marks(lt, [q for q in s3.parts if q.n == "8mm볼트"])
# ── 4 ── 교재 25쪽(판을 아래에서 본 그림): 위에서 5mm볼트 4 → 판 밑 30mm서포트 4(칸 4·9, 줄 4·5)
s4 = begin(4, "[교재 4] 판 위에서 5mm볼트 4개를 끼우고 판 밑에서 30mm서포트 4개를 돌려 조여요. (그림은 밑에서 본 모습이에요)")
for c in (4, 9):
    for r in (4, 5):
        b = s4.attach("5mm볼트", np.eye(3), {"p1": (plate, cell(c, r))}, joinOrder=2)
        s4.recv("30mm서포트", np.eye(3), {"h1": (b, "p1")}, dir=[0, -1, 0], against=(plate, cell(c, r)), holeThick=True, joinOrder=1)
# ── 5 ── 교재 25쪽(아래에서 본 그림): 아래 모터(출력축 아래, 귀 긴 방향 = 앞뒤)를 4번 30mm서포트 수나사에 끼우고 밑에서 플랜지너트 4
s5 = begin(5, "[교재 5] 판 밑의 30mm서포트 4개에 DC모터를 끼우고 밑에서 플랜지너트 4개로 조여요. 모터 축은 아래를 향해요. (그림은 밑에서 본 모습이에요)")
R_low = cols(Z, -Y, X)                 # 아래(바퀴) 모터: 부품 x = 앞(+Z)(축이 앞으로 9mm), 출력축(부품 +y) = 아래
sups = [q for q in s4.parts if q.n == "30mm서포트"]
ear = [hid("DC모터(R-120)", 25 * np.sign(q.p[2]), 5 * np.sign(q.p[0])) for q in sups]   # 귀 구멍 = 서포트가 있는 쪽(앞뒤 = 부품 x, 좌우 = 부품 z)
low = s5.recv("DC모터(R-120)", R_low, {h: (q, "p1") for h, q in zip(ear, sups)}, dir=[0, -1, 0], joinOrder=1)
for h, q in zip(ear, sups):
    s5.recv("플랜지너트", R_up, {"h1": (q, "p1")}, dir=[0, -1, 0], against=(low, h), holeThick=True, joinOrder=2)
# ── 6 ── 교재 25쪽: 바퀴(휠+타이어)를 아래 모터 축에 끼우고 밑에서 8mm볼트 1. 휠 바퀴살 면(부품 +y)이 아래
s6 = begin(6, "[교재 6] 바퀴를 아래 모터 축에 끼우고 밑에서 8mm볼트 1개를 끼워 조여요.")
rim = s6.recv("휠", R_up, {"h1": (low, "p1")}, dir=[0, -1, 0], joinOrder=1)
tire = s6.recv("타이어", R_up, {"h1": (low, "p1")}, dir=[0, -1, 0], joinOrder=1)   # 휠과 같은 축에 꿴다(휠 10 · 타이어 9, 윗면이 같음)
s6.attach("8mm볼트", R_up, {"p1": (rim, "h1")}, joinOrder=2)   # 볼트 머리가 휠 아랫면에 걸리고 끝이 모터 축 구멍에 든다
# ── 7 ── 교재 26쪽: 창고 3 꼬리. L2X2 2개 세운 면을 x=0 에서 등 맞대고(눕힌 팔은 아래·바깥) 옆에서 5mm볼트 1·플랜지너트 1,
#   눕힌 팔 안쪽 구멍(h1)마다 위에서 8mm볼트 → L → 11프레임 끝 구멍(h11) → 밑에서 플랜지너트. 11프레임 2개는 앞(+Z)으로 V 자
s7 = begin(7, "[교재 7] L2X2 2개를 등 맞대고 5mm볼트 1개를 끼워요. 눕힌 면 밑에 11프레임 2개의 끝 구멍을 대고 위에서 8mm볼트 2개를 끼워요. 플랜지너트 3개로 옆 1곳과 밑 2곳을 조여요.")
_th = lambda n: partlib.get(n)["holes"][0]["len"]
_tail_in, _tail_out, _tail_len = 5.0, 15.0, 50.0   # V 끝 구멍 x(L 쪽 ±5 = h1, 판 쪽 ±15 = 8번 줄 3·6), 11프레임 끝 구멍 사이 50
_tail_d = float(np.sqrt(_tail_len ** 2 - (_tail_out - _tail_in) ** 2)); _tail_z = -_tail_d / 2   # 창고 원점 중심
_tail_y = _th("플랜지너트") + _th("11프레임") / 2   # 11프레임 가운데 높이: 밑 너트가 바닥 위
_R_lp, _R_lm = cols(-X, Y, -Z), np.eye(3)   # +X 쪽 L(눕힌 팔 +X), -X 쪽 L
_h1 = np.array([h for h in partlib.get("L2X2")["holes"] if h["id"] == "h1"][0]["pos"], float)
lp = s7.place("L2X2", _R_lp, tuple(np.array([_tail_in, _tail_y + (_th("11프레임") + _th("L2X2")) / 2, _tail_z]) - _R_lp @ _h1))
lm = s7.place_next("L2X2", _R_lm, "h4", lp, "h4", offset=(-_th("L2X2"), 0, 0))
_b5 = s7.attach("5mm볼트", cols(-Y, X, Z), {"p1": (lp, "h4")}, joinOrder=2)
s7.recv("플랜지너트", cols(Y, -X, Z), {"h1": (_b5, "p1")}, dir=[-1, 0, 0], against=(lm, "h4"), holeThick=True, joinOrder=3)
for lt, sx in ((lm, -1), (lp, 1)):
    b = s7.attach("8mm볼트", np.eye(3), {"p1": (lt, "h1")}, joinOrder=2)
    u = np.array([sx * (_tail_out - _tail_in), 0, _tail_d]) / _tail_len   # L 끝 → 판 끝
    fr = s7.recv("11프레임", cols(-u, Y, np.cross(-u, Y)), {"h11": (b, "p1")}, dir=[0, -1, 0], against=(lt, "h1"), holeThick=True, joinOrder=1)
    s7.recv("플랜지너트", R_up, {"h1": (b, "p1")}, dir=[0, -1, 0], against=(fr, "h11"), holeThick=True, joinOrder=3)
# ── 8 ── 교재 26쪽: 꼬리를 판 뒤에. 11프레임 h1 구멍 = 판 칸 12·줄 3·6 밑, 위에서 8mm볼트 2 → 판 → 프레임, 밑에서 플랜지너트 2
s8 = begin(8, "[교재 8] 꼬리를 판 뒤쪽 밑에 대고 위에서 8mm볼트 2개를 끼워 밑에서 플랜지너트 2개로 조여요.")
frs = [q for q in s7.parts if q.n == "11프레임"]   # [0] = -X, [1] = +X
_fh = frs[0].hole("h1"); _ph = plate.hole(cell(12, 3))
move8 = _ph["pos"] - Y * ((_fh["len"] + _ph["len"]) / 2) - _fh["pos"]
s8.move_made(Group("꼬리", list(s7.parts)), np.eye(3), pivot=lp.p.copy(), shift=tuple(move8), dir=[0, -1, 0], recv=frs)
for fr, r in zip(frs, (3, 6)):
    b = s8.attach("8mm볼트", np.eye(3), {"p1": (plate, cell(12, r))}, joinOrder=1)
    s8.recv("플랜지너트", R_up, {"h1": (b, "p1")}, dir=[0, -1, 0], against=(fr, "h1"), holeThick=True, joinOrder=2)
for fr in frs:   # 옮긴 11프레임 안내점 = 이번 번호 볼트 돌기 끝
    s8.kw["moveMade"]["7:%d" % s7.parts.index(fr)]["marks"] = join_marks(fr, [q for q in s8.parts if q.n == "8mm볼트"])
# ── 9 ── 교재 27쪽(뒤에서 본 그림): 배터리 케이스 날개 구멍을 4번 뒤 10mm서포트(칸 10, 줄 1·8) 위에, 위에서 5mm볼트 2. 스위치 면 = 뒤(-Z)
s9 = begin(9, "[교재 9] 배터리 케이스를 뒤쪽 10mm서포트 2개 위에 얹고 위에서 5mm볼트 2개로 조여요. 스위치가 뒤를 향해요.")
R_bat = np.diag([-1.0, 1.0, -1.0])
sups9 = [q for q in s1.parts if q.n == "10mm서포트"]   # [0] = -X, [1] = +X
_bh5, _bh18 = "h7", "h20"   # 날개 구멍(부품 x ∓35, z 0 = 케이스 중심 z=-35) — h5·h18(z=-25)은 11번 CPU보드(뒤 끝 z=1)와 겹친다
_sh9 = sups9[0].hole("h1")
case = s9.place_next("배터리 케이스", R_bat, _bh18, sups9[0], "h1", offset=(0, (_sh9["len"] + 2) / 2, 0), dir=[0, 1, 0], joinOrder=1)
for h_ in (_bh18, _bh5):
    s9.attach("5mm볼트", np.eye(3), {"p1": (case, h_)}, joinOrder=2)
# ── 10 ── 교재 27쪽: 창고 4 프로펠러. 휠 앞면(부품 +y = +Z)에 15프레임 2개를 점대칭(반대쪽으로 길게)으로, 앞에서 8mm볼트 4 → 프레임 → 휠, 뒤에서 플랜지너트 4
s10 = begin(10, "[교재 10] 휠 앞면에 15프레임 2개를 서로 반대쪽으로 길게 뻗게 대고, 앞에서 8mm볼트 4개를 끼워 휠 뒤에서 플랜지너트 4개로 조여요.")
_th10 = np.radians(-22); _d = np.array([np.cos(_th10), np.sin(_th10), 0])   # 책 그림: 프레임이 왼쪽 위 → 오른쪽 아래
_nup = np.array([-_d[1], _d[0], 0])
_nA = np.array([0.5, 0, -np.sqrt(3) / 2])   # 휠 부품에서 아래·왼쪽 프레임(h3·h2) 쪽
R_wh = cols(-_nup, Z, np.cross(-_nup, Z)) @ cols(_nA, Y, np.cross(_nA, Y)).T
wheel10 = s10.place("휠", R_wh, (0, 70, 0))
for u_, hs_ in ((-_d, (("h3", "h1"), ("h2", "h3"))), (_d, (("h5", "h1"), ("h4", "h3")))):   # (휠 구멍, 프레임 구멍): 프레임 안쪽 끝 1·3번 구멍
    wh0, fh0 = hs_[0]
    fr = s10.place_next("15프레임", cols(u_, Z, np.cross(u_, Z)), fh0, wheel10, wh0, offset=(0, 0, 2), dir=[0, 0, 1], joinOrder=1)
    for wh, fh in hs_:
        b = s10.attach("8mm볼트", cols(X, Z, -Y), {"p1": (fr, fh)}, joinOrder=2)
        s10.recv("플랜지너트", cols(X, -Z, Y), {"h1": (b, "p1")}, dir=[0, 0, -1], against=(wheel10, wh), holeThick=True, joinOrder=3)
# ── 11 ── 교재 27쪽: CPU보드를 1번 20mm서포트 4개(칸 3·4, 줄 1·8) 위에(보드 옆 구멍 앞에서 5·7번째) 얹고 플랜지너트 4, 창고 4 프로펠러를 위 모터 축에 끼우고 앞에서 8mm볼트 1
s11 = begin(11, "[교재 11] 20mm서포트 4개 위에 CPU보드를 올리고 플랜지너트 4개로 조여요. 프로펠러를 위 모터 축에 끼우고 앞에서 8mm볼트 1개로 조여요.")
R_cpu = np.diag([-1.0, 1.0, -1.0])      # 전화선 잭 = 로봇 오른쪽(-X), POWER = 앞 왼쪽(+X), M1 앞 · M2 뒤
sups11 = [q for q in s1.parts if q.n == "20mm서포트"]
_local = lambda q: R_cpu.T @ (q.peg("p1")["pos"] - np.array([0, 0, 30.0]))   # 보드 가운데 z = 30(서포트 z 35·25 = 옆 구멍 5·7번째)
cpu = s11.recv("CPU보드", R_cpu, {hid("CPU보드", 35 * np.sign(_local(q)[0]), 5 * np.sign(_local(q)[2])): (q, "p1") for q in sups11}, dir=[0, 1, 0], joinOrder=1)
for q in sups11:
    s11.recv("플랜지너트", np.eye(3), {"h1": (q, "p1")}, dir=[0, 1, 0], joinOrder=2)
_pk = motor.peg("p1")
_shift = _pk["pos"] + _pk["dir"] * (_pk["len"] / 2) - wheel10.hole("h1")["pos"]   # 6번 바퀴와 같은 깊이
s11.move_made(Group("프로펠러", list(s10.parts)), np.eye(3), pivot=wheel10.p.copy(), shift=tuple(_shift), dir=[0, 0, 1], recv=[wheel10])
_b11 = s11.attach("8mm볼트", cols(X, Z, -Y), {"p1": (wheel10, "h1")}, hostPose=True, joinOrder=2)
s11.kw["moveMade"]["10:%d" % s10.parts.index(wheel10)]["marks"] = join_marks(wheel10, [motor, _b11])
# ── 12 ── 교재 27쪽: 전원선(배터리 케이스 → POWER), 모터선 M1(아래 바퀴 모터)·M2(위 프로펠러 모터). 긴 선은 그리지 않는다(양 끝 잭 + 토막)
s12 = begin(12, "[교재 12] 배터리 케이스 전원선을 CPU보드 POWER 에, 아래 모터선을 M1 에, 위 모터선을 M2 에 꽂아요.")
s12.kw["madeNoPart"] = True; s12.kw["noPart"] = True   # 새 부품 없는 번호
import cubo_finish_technic as cf
WHITE, RED, G1, G2 = 0xffffff, 0xd42020, 0x6f7276, 0xc9ccce
_T = float(cpu.p[1]) + 5.0      # 보드 윗면
_bp = lambda x, z: (float(cpu.p[0]) - x, float(cpu.p[2]) - z)   # 부품 로컬(x, z) → 세계(x, z), 보드 180° 돌림
def _jack(x, z, hx, hz, color):   # 네모 잭: 가는 원기둥을 겹친다
    nx, nz = int(np.ceil(hx / 0.8)), int(np.ceil(hz / 0.8))
    return [{"pts": [[x + i * (hx - 1) / max(nx, 1), _T - 4.3, z + j * (hz - 1) / max(nz, 1)], [x + i * (hx - 1) / max(nx, 1), _T + 4.7, z + j * (hz - 1) / max(nz, 1)]], "closed": False, "r": 1.0, "color": color} for i in range(-nx, nx + 1) for j in range(-nz, nz + 1)]
def _stub(p, v, cols_, side=(1, 0, 0)):   # p = 선이 나오는 곳, v = 방향·길이, cols_ = 두 가닥 색
    return [{"pts": [[p[k] + d * side[k] for k in range(3)], [p[k] + d * side[k] + v[k] for k in range(3)]], "closed": False, "r": 0.9, "color": c} for d, c in zip((1.0, -1.0), cols_)]
def _box(x, z, hx, hz, color=0xff2d75):
    pts = [[x - hx, _T + 0.3, z - hz], [x + hx, _T + 0.3, z - hz], [x + hx, _T + 0.3, z + hz], [x - hx, _T + 0.3, z + hz], [x - hx, _T + 0.3, z - hz]]
    return [{"pts": [a_, b_], "closed": False, "r": 0.45, "color": color} for a_, b_ in zip(pts, pts[1:])]
_pw, _m1, _m2 = _bp(-23.6, -25.0), _bp(2.75, -24.0), _bp(2.75, 22.0)
case_ = [q for q in s9.parts if q.n == "배터리 케이스"][0]
_cz = float(case_.p[2]) - 35.5      # 케이스 뒤 끝면
_low = [q for q in s5.parts if q.n == "DC모터(R-120)"][0]
_e1 = (float(_low.p[0]), float(_low.p[1]) + 13.0, float(_low.p[2]) + 18.5)    # 아래 모터 앞 끝면(책 12번: M1 선이 앞쪽으로 들어간다)
_e2 = (float(motor.p[0]), float(motor.p[1]) - 5.0, float(motor.p[2]) - 18.5)  # 위 모터 뒤 끝면
_cables = (_jack(*_pw, 3.0, 3.0, WHITE) + _stub((_pw[0], _T + 4.7, _pw[1]), (0, 8, 0), (0x111111, RED))
    + _jack(*_m1, 4.0, 3.0, 0x111111) + _stub((_m1[0], _T + 4.7, _m1[1]), (0, 8, 0), (G1, G2), (0, 0, 1))
    + _jack(*_m2, 4.0, 3.0, 0x111111) + _stub((_m2[0], _T + 4.7, _m2[1]), (0, 8, 0), (G1, G2), (0, 0, 1))
    + _stub((float(case_.p[0]), float(case_.p[1]), _cz), (0, 0, -13.5), (0x111111, RED))
    + _stub(_e1, (0, 0, 10), (G1, G2)) + _stub(_e2, (0, 0, -10), (G1, G2))
    + cf.ties([((_pw[0], _T + 11, _pw[1]), cf.ORANGE), ((float(case_.p[0]), float(case_.p[1]), _cz - 11.5), cf.ORANGE),
               ((_m1[0], _T + 11, _m1[1]), cf.GREEN), ((_e1[0], _e1[1], _e1[2] + 8), cf.GREEN), ((_m2[0], _T + 11, _m2[1]), 0x1d7fe0), ((_e2[0], _e2[1], _e2[2] - 8), 0x1d7fe0)])
    + _box(*_pw, 4.0, 3.8) + _box(*_m1, 5.0, 4.0) + _box(*_m2, 5.0, 4.0))
s12.kw["bands"] = _cables
A.meta["finalBands"] = _cables + _box(*_bp(-23.5, -0.4), 5.0, 5.0, color=0xe0182d) + _box(*_bp(-22.8, 10.9), 4.5, 3.4, color=0x1d7fe0)   # 전원 버튼 빨강, 시작(S) 버튼 파랑(교재 30쪽)
for _i, (_th, _ph) in enumerate([(0.96, 1.05), (0.81, 1.08), (0.79, 1.05), (2.18, 2.09), (2.18, 2.09), (2.18, 2.09), (0.77, 1.06), (2.37, 1.06), (2.86, 1.14), (0.83, 1.2), (0.74, 1.03), (2.3, 1.09)]):   # 책 그림 카메라(prt02_cam.py → refs/prt02/NN_axes.json). 4~6번은 책이 밑에서 올려다본 그림
    A.steps[_i].cam = (_th, _ph, False, None, None, None); A.steps[_i].camSrc = "fit"
A.meta["finalSlot"] = 0
for _s5 in (s5, s6): _s5.kw["hideMade"] = {"2": "창고 2 원래 자리"}   # 띄움 계산에서만: 2번 모터는 3번에서 판 위로 옮겨졌다(창고 번호는 아래에서 붙어 옛 자리를 장애물로 읽는다)
s7.kw["hideMade"] = {str(k): "다른 창고" for k in range(1, 7)}; s10.kw["hideMade"] = {str(k): "다른 창고" for k in range(1, 10)}; s8.kw["hideMade"] = {"2": "창고 2 원래 자리", "7": "창고 3 원래 자리"}   # 위와 같은 이유
s11.kw["hideMade"] = {"2": "창고 2 원래 자리", "7": "창고 3 원래 자리", "10": "창고 4 원래 자리"}
import moves_technic as mv; mv.auto_hover(A)   # 결합 전 띄움 거리는 규칙(G1c)으로 계산
for _s5 in (s5, s6, s7, s8, s10, s11): del _s5.kw["hideMade"]
for _n10 in ("15프레임", "8mm볼트", "플랜지너트"):   # 10번: 같은 종류는 같은 높이(책: 프레임 2·볼트 4·너트 4 가 각각 나란히)
    _q = [q for q in s10.parts if q.n == _n10]; _mh10 = max(q.extra["hover"] for q in _q)
    for q in _q: q.extra["hover"] = _mh10
_mh8 = max(m["hover"] for m in s8.kw["moveMade"].values())   # 8번: 꼬리 묶음이 내려가 뜬 만큼 밑 너트는 더 아래(책: 판 → 프레임 → 너트 순)
for q in s8.parts:
    if q.n == "플랜지너트": q.extra["hover"] += _mh8
A.meta["lift"] = {**(A.meta.get("lift") or {}), "8": floor_lift(A, 8)}
_bh = [q for q in s3.parts if q.n == "8mm볼트"]; _mh = max(q.extra["hover"] for q in _bh)   # 3번 볼트 4개는 같은 높이(책: 모터 위에 나란히)
for q in _bh: q.extra["hover"] = _mh
_sh = max(q.extra["hover"] for q in s4.parts)   # 4번 볼트는 밑에서 본 책처럼 판 위에 서포트만큼 띄운다(판에 가려지지 않게)
for q in s4.parts: q.extra["hover"] = _sh
tire.extra["hover"] = rim.extra["hover"]   # 타이어와 휠은 한 덩어리(바퀴)로 같이 움직인다
_mh11 = max(m["hover"] for m in s11.kw["moveMade"].values())   # 11번: 프로펠러가 _mh11 만큼 떠 있다 — 앞에서 끼우는 8mm볼트는 그보다 더 앞(계산값)
_b11.extra["hover"] = round(_b11.extra["hover"] + _mh11, 1)
import asmlib_technic as asmlib; A.meta["lift"]["11"] = floor_lift(A, 11); A.meta["lift"]["12"] = floor_lift(A, 12); A.meta["lift"]["13"] = A.meta["lift"]["12"]
import stepchecks_technic as stepchecks; stepchecks.apply(A, "prt02")
# ── 처음 정리(03 부품·04 창고) 1차 — 책 그림에서 센 값(LIST 16종 합과 일치) ──
USED = {1: "8X12프레임 1, 3X15프레임 2, 8mm볼트 4, 20mm서포트 4, 10mm서포트 2, 플랜지너트 2", 2: "DC모터(R-120) 1, L2X2 2, 8mm볼트 4, 플랜지너트 4",
        3: "8mm볼트 4, 플랜지너트 4", 4: "5mm볼트 4, 30mm서포트 4", 5: "DC모터(R-120) 1, 플랜지너트 4", 6: "타이어 1, 휠 1, 8mm볼트 1",
        7: "11프레임 2, L2X2 2, 8mm볼트 2, 5mm볼트 1, 플랜지너트 3", 8: "8mm볼트 2, 플랜지너트 2", 9: "배터리 케이스 1, 5mm볼트 2",
        10: "휠 1, 15프레임 2, 8mm볼트 4, 플랜지너트 4", 11: "CPU보드 1, 플랜지너트 4, 8mm볼트 1", 12: "없음(선 연결: 전원선 POWER, 모터선 M1·M2)"}
for _i, _u in USED.items():
    _pp = A.steps[_i - 1].note.split("\n▣ 사용 부품:")
    _tail = ("\n" + _pp[1].split("\n", 1)[1]) if len(_pp) > 1 and "\n" in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + "\n▣ 사용 부품: " + _u + _tail
# 창고: 1번 몸통(1) → 2번 아래 모터(2) → 3번 몸통에 합침 / 7번 꼬리(3) → 8번 합침 / 10번 프로펠러(4) → 11번 합침
SLOT = {1: 1, 2: 2, 3: 1, 4: 1, 5: 1, 6: 1, 7: 3, 8: 1, 9: 1, 10: 4, 11: 1, 12: 1}
HIST = {2: "창고 2에서 DC모터에 L2X2 2개 조립", 3: "창고 2의 모터를 창고 1로 불러와 조립", 7: "창고 3에서 꼬리(11프레임·L2X2) 조립",
        8: "창고 3의 꼬리를 창고 1로 불러와 조립", 10: "창고 4에서 프로펠러(휠·15프레임) 조립", 11: "창고 4의 프로펠러를 창고 1로 불러와 조립"}
HIDE = {2: [1], 7: [1, 2, 3, 4, 5, 6], 10: [1, 2, 3, 4, 5, 6, 7, 8, 9]}
SHOW = {3: [2], 4: [2], 5: [2], 6: [2], 8: [2, 7], 9: [2, 7], 11: [2, 7, 10], 12: [2, 7, 10]}
for _i, _v in SLOT.items():
    _kw = A.steps[_i - 1].kw; _kw["slot"] = _v
    if _i in HIST: _kw["history"] = HIST[_i]
    if _i in HIDE: _kw["hideMade"] = {str(k): "%s번(다른 창고)" % k for k in HIDE[_i]}
    if _i in SHOW: _kw["showMade"] = SHOW[_i]
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("prt02_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("prt02_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
