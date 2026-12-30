# 메타 1권 바이크로봇 할리할리(교재 34~39쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 18개 종류):
#   메인프레임 1
#   23브라켓 4
#   22브라켓 4
#   5볼트 18
#   8볼트 32
#   너트 34
#   20서포트 4
#   DC모터 2
#   작은바퀴 2
#   135브라켓 2
#   315프레임 3
#   10서포트 2
#   115프레임 4
#   데코바퀴 2
#   17프레임 2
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

A = Asm("met-1-met03", "바이크로봇 할리할리", "교재 34~39쪽 · 바이크로봇 할리할리 (1~15단계)", camera={"target": [90, 45, 0], "radius": 430, "theta": 2.55, "phi": 0.75},
        listNote="리모컨은 조립하지 않는 부품이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met03_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met03_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 34, 2: 34, 3: 34, 4: 35, 5: 35, 6: 35, 7: 36, 8: 36, 9: 36, 10: 37, 11: 37, 12: 37, 13: 38, 14: 38, 15: 39}
_USED = {1: '메인프레임 1, 23브라켓 2, 22브라켓 2, 5볼트 4, 8볼트 4, 너트 4', 2: '20서포트 4, 너트 4', 3: 'DC모터 2, 5볼트 2, 8볼트 2, 너트 2', 4: '작은바퀴 2, 5볼트 2', 5: '135브라켓 2, 8볼트 4, 너트 4', 6: '23브라켓 2, 8볼트 4, 너트 4', 7: '315프레임 1, 8볼트 2, 너트 2', 8: '10서포트 1, 115프레임 2, 8볼트 2, 너트 3', 9: '22브라켓 1, 5볼트 2', 10: '데코바퀴 2, 5볼트 4, 10서포트 1, 115프레임 2, 8볼트 2, 너트 3, 22브라켓 1', 11: '315프레임 2, 17프레임 2, 8볼트 6, 너트 6', 12: '5볼트 4', 13: '8볼트 2, 너트 2', 14: '건전지 케이스 1, 메인보드1 1, 8볼트 4', 15: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 2, 9: 2, 10: 2, 11: 3, 12: 2, 13: 1, 14: 1, 15: 1}
_HIST = {8: '새 묶음: 앞바퀴 지지대를 따로 만들기 시작해요', 11: '새 묶음: T자 틀을 따로 만들기 시작해요', 12: 'T자 틀(창고 3)을 바퀴 지지대(창고 2)에 합쳐요', 13: '앞바퀴 묶음(창고 2)을 몸체(창고 1)에 합쳐요'}
for _n in range(1, 16):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# 창고 1차: 책 8~13번 그림 — 8~10번(창고 2 바퀴 지지대)·11번(창고 3 T자 틀)에는 몸체가 안 보이고, 12번은 T자 틀(11)을, 13번은 앞바퀴 묶음(8~12)을 가져와 보인다.
HIDE = {**{n: range(1, 8) for n in (8, 9, 10, 12)}, 11: range(1, 11)}
SHOW = {12: [11], 13: [8, 9, 10, 11, 12]}
for _i, _v in HIDE.items(): A.steps[_i - 1].kw["hideMade"] = {str(k): "%d번(다른 창고)" % k for k in _v}
for _i, _v in SHOW.items(): A.steps[_i - 1].kw["showMade"] = _v
# ── 1 ── 교재 34쪽: 메인프레임 검은 면(+y)에 브라켓 4개. 왼쪽 3번 칸 = 23브라켓(8볼트를 아래에서, 위에서 너트), 오른쪽 8번 칸 = 22브라켓(나사산, 5볼트를 아래에서).
#        칸·줄 = 책 분홍 링: 위 B·C 줄, 아래 F·G 줄. 세운 날개는 A·H 쪽 끝.
s1 = A.steps[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 메인프레임 3번 칸에 23브라켓 2개를 8볼트 4개와 너트 4개로, 8번 칸에 22브라켓 2개를 5볼트 4개로 조립해요."
pl = s1.place("메인프레임", np.eye(3), (0, 1, 0))
X = np.array([1.0, 0, 0]); Y = np.array([0, 1.0, 0]); Z = np.array([0, 0, 1.0])
def cols(x, y, z): return np.column_stack([x, y, z]).astype(float)
R_up = cols(X, -Y, -Z)                                   # 볼트 머리 아래(프레임 뒷면), 나사산 위
R_top, R_bot = cols(-Y, Z, -X), cols(-Y, -Z, X)          # 브라켓: 평평한 날개가 판 위, 세운 날개가 A(−z)·H(+z) 쪽
for br, bolt, R, h3, h2, hole2 in (("23브라켓", "8볼트", R_top, "h94", "h81", "h5"), ("23브라켓", "8볼트", R_bot, "h16", "h29", "h5"),
                                   ("22브라켓", "5볼트", R_top, "h100", "h87", "h4"), ("22브라켓", "5볼트", R_bot, "h22", "h35", "h4")):
    jo = 1 if bolt == "8볼트" else 3   # 22브라켓은 나사산 — 브라켓을 먼저 대고 5볼트를 아래에서 돌려 넣는다
    b_a = s1.attach(bolt, R_up, {"p1": (pl, h3)}, joinOrder=jo); b_b = s1.attach(bolt, R_up, {"p1": (pl, h2)}, joinOrder=jo)
    k = s1.recv(br, R, {"h3": (b_a, "p1"), hole2: (b_b, "p1")}, dir=[0, 1, 0], against=(pl, h3), holeThick=True, joinOrder=2)
    if bolt == "8볼트":
        for b_ in (b_a, b_b): s1.recv("너트", np.eye(3), {"h1": (b_, "p1")}, dir=[0, 1, 0], against=(k, "h3"), holeThick=True, joinOrder=3)
s1.cam = (0.0, 0.55, False, None, None, None); s1.camSrc = "eye"
# ── 2 ── 교재 34쪽: 1번 조립을 앞뒤(X축)로 뒤집어 브라켓이 아래(볼트 머리가 위). 책 분홍 링 = 1번·7번 칸의 A줄·H줄 네 곳.
#        20서포트 4개의 수나사를 위에서 프레임에 넣고, 아래에서 너트 4개(넓은 면이 프레임 쪽)로 조인다.
s2 = A.steps[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 1번 조립을 뒤집고, 메인프레임 1번·7번 칸의 A줄과 H줄에 20서포트 4개를 세우고 아래에서 너트 4개로 조여요."
s2.move_made(Group("1번 조립", list(s1.parts)), np.diag([1, -1, -1]), pivot=(0, 1, 0), dir=[0, 1, 0], hover=0.01, group="1번 조립 뒤집기", noGuide=True)
s2.kw["bookMark"] = {"type": "flip", "label": "1 뒤집기"}
for h in ("h1", "h105", "h8", "h112"):   # x −55(1번 칸)·x 5(7번 칸), 줄 A·H
    sp = s2.attach("20서포트", np.eye(3), {"p1": (pl, h)}, hostPose=True, joinOrder=2)
    # 너트: 서포트 수나사에 꿴 너트는 recv 의 against 가 판 면에 앉히지 않는다 → 몸통 면이 프레임 구멍 아랫면에 닿는 place_rest 로 계산(안내점 = 서포트 돌기 끝)
    s2.place_rest("너트", cols(X, -Y, -Z), "h1", pl, h, (0, -1, 0), via=(sp, "p1"), recv=True, dir=[0, -1, 0], joinOrder=3)
s2.cam = (0.0, 0.75, False, None, None, None); s2.camSrc = "eye"
# ── 3 ── 교재 34쪽: DC모터 2개를 프레임 아래 브라켓에 단다(앞 +Z 1, 뒤 -Z 1, 육각 축은 둘 다 왼쪽 -X). 모터 귀 왼쪽 = 8볼트+너트(23브라켓), 오른쪽 = 5볼트(22브라켓 나사산).
#        책 분홍 링 = 귀 가운데 구멍(h7 왼쪽·h6 오른쪽) ↔ 브라켓 세운 날개 아래 구멍(h2). 모터는 앞뒤 X축 180° 관계(축 높이 같음).
s3 = A.steps[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 프레임 아래 앞뒤 브라켓에 DC모터 2개를 대고, 왼쪽 귀는 8볼트와 너트로, 오른쪽 귀는 5볼트로 고정해요."
import copy, violations_meta as violations, partlib_meta as partlib
def drawn(q):   # 2번에서 뒤집어 놓은 뒤의 자세(3번 화면)
    c = copy.copy(q); c.p, c.R = (np.array(v, float) for v in violations._drawn_pose(A, q, 3)); return c
for front in (True, False):
    O = Z if front else -Z                                     # O = 모터가 바깥으로 나가는 쪽
    br = {n: next(q for q in s1.parts if q.n == n and float(drawn(q).p @ O) > 0) for n in ("23브라켓", "22브라켓")}
    R_m = cols(-X, O, np.cross(-X, O))                          # 모터: 육각 축 바깥·왼쪽(-X)
    hL, hR = drawn(br["23브라켓"]).hole("h2"), drawn(br["22브라켓"]).hole("h2")
    # 모터 귀 가운데 구멍 h7(로컬 +x = 왼쪽 -X)의 뒷면이 23브라켓 날개 바깥 면에 닿는다(위치 = 두 구멍 연결점 + 두 두께의 절반). 책처럼 모터 화살표는 없고 볼트·너트 화살표만
    ear = next(h for h in partlib.get("DC모터")["holes"] if h["id"] == "h7")["len"]
    mo = s3.place_next("DC모터", R_m, "h7", drawn(br["23브라켓"]), "h2", offset=tuple(float(v) for v in O * (hL["len"] + ear) / 2),
                       dir=[float(v) for v in O], joinOrder=1)
    R_b = cols(X, O, np.cross(X, O))                            # 볼트: 머리 바깥
    bl = s3.attach("8볼트", R_b, {"p1": (mo, "h7")}, joinOrder=2)
    s3.attach("5볼트", R_b, {"p1": (mo, "h6")}, joinOrder=2)
    s3.recv("너트", cols(X, -O, np.cross(X, -O)), {"h1": (bl, "p1")}, dir=[float(v) for v in -O], against=(drawn(br["23브라켓"]), "h2"), holeThick=True, joinOrder=3)
s3.cam = (-0.09, 1.24, False, None, None, None); s3.camSrc = "fit"
# ── 4 ── 교재 35쪽: 앞뒤 DC모터 육각 축에 작은바퀴 2개(살 3·구멍 6 면이 바깥)를 끼우고 바깥에서 5볼트로 모터 축 나사 구멍에 조인다.
s4 = A.steps[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 앞뒤 DC모터 축에 작은바퀴를 끼우고 5볼트 2개로 고정해요."
for mo in [q for q in s3.parts if q.n == "DC모터"]:
    ax = mo.R[:, 1]                                            # 모터 육각 축이 나가는 쪽
    R_w = cols(X, ax, np.cross(X, ax))                          # 작은 구멍 6개 원판(+y)이 바깥
    # 바퀴 가운데 구멍 ← 모터 육각 돌기(안내점·화살표는 결합에서)
    s4.recv("작은바퀴", R_w, {"h1": (mo, "p1")}, dir=[float(v) for v in ax], joinOrder=1)
    s4.attach("5볼트", cols(X, ax, np.cross(X, ax)), {"p1": (mo, "h1")}, joinOrder=2)
s4.cam = (-0.1, 0.73, False, None, None, None); s4.camSrc = "fit"
# ── 5 ── 교재 35쪽: 프레임 +X 끝(12·13번째 칸) 가운데 줄 z=±5 윗면에 135브라켓 2개. 평평한 날개(h1 바깥·h2 안쪽) 구멍 2개씩, 꺾인 날개는 +X 바깥에서 위로.
#        8볼트 4개는 위에서, 너트 4개는 아래에서(넓은 면이 판 쪽). 책 분홍 링 = 프레임 구멍 4곳(10mm 간격 2칸 x 5mm 건너 두 줄) ↔ 브라켓 구멍 4곳.
s5 = A.steps[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 메인프레임 오른쪽 끝 가운데 줄에 135브라켓 2개를 올리고, 위에서 8볼트 4개를 넣어 아래에서 너트 4개로 조여요."
plate = copy.copy(pl); plate.p, plate.R = (np.array(v, float) for v in violations._drawn_pose(A, pl, 5))
R_135 = cols(-X, Y, -Z)                                        # 평평한 날개는 판 위, 꺾인 날개는 +X 로 위를 향한다
for hIn in ("h51", "h77"):                                     # 뒤집힌 판의 로컬 z = -세계 z: h51·h52 = 세계 z -5 줄, h77·h78 = z +5 줄 (칸 x 45·55)
    hOut = "h%d" % (int(hIn[1:]) + 1)
    k = s5.place_next("135브라켓", R_135, "h2", plate, hIn, offset=(0, (plate.hole(hIn)["len"] + 1) / 2, 0), dir=[1, 0, 0], joinOrder=1)
    for hk, hp in (("h2", hIn), ("h1", hOut)):
        bl = s5.attach("8볼트", np.eye(3), {"p1": (k, hk)}, joinOrder=2)
        s5.recv("너트", cols(X, -Y, -Z), {"h1": (bl, "p1")}, dir=[0, -1, 0], against=(plate, hp), holeThick=True, joinOrder=3)
s5.cam = (0.09, 0.69, False, None, None, None); s5.camSrc = "fit"
# ── 6 ── 교재 35쪽: 프레임 +X 끝 두 모서리(가장 바깥 줄 z=±35, 칸 x 45·55)의 아랫면에 23브라켓 2개. 평평한 날개(h1 x55·h2 x45)가 판 아래, 세운 날개(구멍 3)는 +X 끝에서 아래로.
#        8볼트 4개는 위에서, 너트 4개는 아래(브라켓 쪽). 책 분홍 링 = 격자 P 11·12열 × 1·8줄. 7번 315프레임 C줄 1↔15칸 간격 70 = 두 브라켓 간격 70.
s6 = A.steps[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 메인프레임 오른쪽 끝 두 모서리 아래에 23브라켓 2개를 대고, 위에서 8볼트 4개를 넣어 아래에서 너트 4개로 조여요."
plate6 = copy.copy(pl); plate6.p, plate6.R = (np.array(v, float) for v in violations._drawn_pose(A, pl, 6))
R_23u = cols(X, -Y, -Z)                                        # 평평한 날개가 판 아래, 세운 날개는 +X 에서 아래로
for h45, h55 in (("h12", "h13"), ("h116", "h117")):            # 뒤집힌 판의 로컬 z = -세계 z: h12·h13 = 세계 z -35, h116·h117 = z +35
    k = s6.place_next("23브라켓", R_23u, "h1", plate6, h55, offset=(0, -(plate6.hole(h55)["len"] + 1) / 2, 0), dir=[1, 0, 0], joinOrder=1)
    for hk, hp in (("h1", h55), ("h2", h45)):
        bl = s6.attach("8볼트", np.eye(3), {"p1": (pl, hp)}, hostPose=True, joinOrder=2)
        s6.recv("너트", cols(X, -Y, -Z), {"h1": (bl, "p1")}, dir=[0, -1, 0], against=(k, hk), holeThick=True, joinOrder=3)
s6.cam = (-0.5, 0.81, False, None, None, None); s6.camSrc = "fit"
# ── 7 ── 교재 36쪽: 315프레임(3줄×15칸)을 23브라켓 2개의 세운 날개 바깥(+X) 면에 세워 붙인다. 앞면 +X, A줄이 위, C줄이 아래, 1칸이 +Z(+X 에서 볼 때 왼쪽).
#        8볼트 2개는 +X 에서 C줄 1·15칸 → 브라켓 맨 아래 구멍(h5, 간격 70), 너트 2개는 브라켓 뒤(-X, 넓은 면이 브라켓 쪽).
s7 = A.steps[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 315프레임을 두 23브라켓의 세운 날개 앞에 세우고, C줄 1칸·15칸에 8볼트 2개를 넣어 뒤에서 너트 2개로 조여요."
br7 = sorted([q for q in s6.parts if q.n == "23브라켓"], key=lambda q: -float(q.p[2]))   # [+Z, -Z]
R_fr = cols(-Z, X, -Y)                                          # 앞면(+y) → +X, 칸 1(로컬 -x) → +Z, C줄(로컬 z=+5 = h1…h15) → 아래
t7 = (br7[0].hole("h5")["len"] + partlib.get("315프레임")["holes"][0]["len"]) / 2
fr = s7.place_next("315프레임", R_fr, "h1", br7[0], "h5", offset=(t7, 0, 0), dir=[1, 0, 0], joinOrder=1)
for hf, k in (("h1", br7[0]), ("h15", br7[1])):
    bl = s7.attach("8볼트", cols(-Y, X, Z), {"p1": (fr, hf)}, joinOrder=2)   # 머리 +X, 나사 -X
    s7.recv("너트", cols(Y, -X, Z), {"h1": (bl, "p1")}, dir=[-1, 0, 0], against=(k, "h5"), holeThick=True, joinOrder=3)
s7.cam = (1.66, 0.89, False, None, None, None); s7.camSrc = "fit"
# ── 8 ── 교재 36쪽: 창고 2(앞바퀴 지지대) 첫 조립. 115프레임 2장을 글자 면 위로 눕혀 일직선으로 겹친다 — a(왼쪽, 위)의 12칸↔b(오른쪽, 아래)의 1칸, a 15칸↔b 4칸.
#        8볼트 2개는 아래에서, 너트 2개는 위에서. 10서포트는 a 1칸 위에 세우고 아래에서 너트 1개. 책 분홍 링 = a 1·12·15칸, b 1·4칸. 둘째 벌은 10번에서 복사(8~10번 한 벌만 만든다).
s8 = A.steps[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 115프레임 2개를 12칸·15칸과 1칸·4칸이 겹치게 8볼트 2개로 이어요. 왼쪽 끝 1칸에는 10서포트를 세워요. 겹친 두 곳은 위에서, 서포트는 아래에서 너트 3개로 조여요."
# 새 창고의 첫 부품(b)만 place — 두 프레임을 합친 가운데가 원점이 되게(12칸↔1칸 결합에서 b 가운데 = +27.5)
_h115 = {h["id"]: h for h in partlib.get("115프레임")["holes"]}
_th = _h115["h1"]["len"]                                       # 프레임 두께 = 구멍 길이
fb = s8.place("115프레임", np.eye(3), ((_h115["h12"]["pos"][0] - _h115["h1"]["pos"][0]) / 2, _th / 2, 0))
fa = s8.place_next("115프레임", np.eye(3), "h12", fb, "h1", offset=(0, _th, 0), dir=[0, 1, 0], joinOrder=1)
for hb, ha in (("h1", "h12"), ("h4", "h15")):
    bl = s8.attach("8볼트", cols(X, -Y, -Z), {"p1": (fb, hb)}, joinOrder=2)   # 머리 아래, 나사산 위
    s8.recv("너트", np.eye(3), {"h1": (bl, "p1")}, dir=[0, 1, 0], against=(fa, ha), holeThick=True, joinOrder=3)
sp8 = s8.attach("10서포트", np.eye(3), {"p1": (fa, "h1")}, joinOrder=2)
s8.place_rest("너트", cols(X, -Y, -Z), "h1", fa, "h1", (0, -1, 0), via=(sp8, "p1"), recv=True, dir=[0, -1, 0], joinOrder=3)
s8.cam = (0.51, 0.88, False, None, None, None); s8.camSrc = "fit"
# ── 9 ── 교재 36쪽: 22브라켓 평평한 날개를 b 13·15칸 아랫면에 대고 위에서 5볼트 2개(브라켓 나사산). 세운 날개는 b 먼 끝(+X)에서 위로.
s9 = A.steps[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 아래 프레임 13칸·15칸 밑에 22브라켓을 대고 위에서 5볼트 2개로 조여요. 세운 날개는 끝에서 위를 향해요."
bt13 = s9.attach("5볼트", np.eye(3), {"p1": (fb, "h13")}, joinOrder=3)   # 브라켓을 먼저 대고 5볼트를 위에서 돌려 넣는다(머리 위)
bt15 = s9.attach("5볼트", np.eye(3), {"p1": (fb, "h15")}, joinOrder=3)
s9.recv("22브라켓", np.eye(3), {"h2": (bt13, "p1"), "h1": (bt15, "p1")}, dir=[0, -1, 0], against=(fb, "h13"), holeThick=True, joinOrder=2)
s9.cam = (0.19, 0.81, False, None, None, None); s9.camSrc = "fit"
# ── 10 ── 교재 37쪽: 데코바퀴 가운데 육각 홈에 a 1칸 10서포트를 끼워(바퀴 옆면이 프레임에 닿음, 바퀴 축 = 서포트 축 = +Y) 반대쪽에서 5볼트 1개를 서포트 암나사에 돌려 넣는다(머리는 바퀴 가운데 구멍 안).
#        책 10번 오른쪽 = 두 벌이 나란히("8번부터 10번까지 한번 더"). 둘째 벌은 새로 만들지 않고 복사해 화면 가까운 쪽(+Z, 책의 아래쪽)에 바로 보이게 둔다(until=10 = 숨김 없음).
s10 = A.steps[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 데코바퀴 육각 홈에 10서포트를 끼우고 반대쪽에서 5볼트로 고정해요. 8번부터 10번까지 한번 더 만들어 똑같은 지지대를 2개 준비해요."
_hs = sp8.hole("h1"); _top = _hs["pos"] + np.array((0.0, _hs["len"] / 2, 0.0))   # 10서포트 위 끝 구멍 입구
bt10 = s10.attach("5볼트", np.eye(3), {"p1": (sp8, "h1")}, joinOrder=2)   # 머리는 서포트 끝(암나사 면) = 바퀴 반대쪽 둥근 구멍 안
s10.recv("데코바퀴", np.eye(3), {"h1": (bt10, "p1")}, dir=[0, 1, 0], against=(fa, "h1"), holeThick=True, joinOrder=1)   # 육각 홈에 서포트가 끼워지고 바퀴 옆면이 프레임 윗면에 닿는다
_wd = partlib.get("데코바퀴")["size"][0]                          # 둘째 벌 간격 = 바퀴 지름의 1.5배(책 10번 오른쪽 위·아래 간격)
copy10 = s10.copy_to_slot(Group("8~10번 한 벌", list(s8.parts) + list(s9.parts) + list(s10.parts)), 2, "앞바퀴 지지대 둘째 벌", until=10, shift=(0, 0, 1.5 * _wd))
s10.cam = (0.17, 0.97, False, [[-130.0, 0.0, -25.0], [70.0, 0.0, 100.0], [-62.5, 70.0, 0.0]], None, None); s10.camSrc = "fit"   # 4번째 = 화면에 담을 상자(둘째 벌이 왼쪽 부품 패널 뒤로 안 들어가게)
# ── 11 ── 교재 37쪽: 창고 3 T자 틀. 책 분홍 링 = 가로 315프레임 1·15칸의 A·C줄, C줄 7·9칸 / 17프레임 1·3칸 / 세로 315프레임 1칸 C·A줄.
#        층은 아래부터 세로 315 → 가로 315(세로 1칸을 덮음) → 양 끝 17 2장(가로 1·15칸을 덮음). 8볼트 6(머리 위), 너트 6(아래).
s11 = A.steps[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 가로 315프레임 아래에 세로 315프레임을, 가로 프레임 양 끝 위에 17프레임 2개를 대고 8볼트 6개를 위에서 넣어 아래에서 너트 6개로 조여요."
R_long = cols(Z, Y, -X)                                        # 긴 방향 +Z(1칸이 먼 쪽), C줄이 -X(왼쪽)
_h315 = partlib.get("315프레임"); _t = _h315["holes"][0]["len"]
# 새 창고 첫 부품(세로 315)만 place — T 전체(가로 판 끝 ~ 세로 판 끝)의 앞뒤 가운데가 원점이 되게
_hz = {h["id"]: h["pos"] for h in _h315["holes"]}
_zmin = _hz["h1"][0] - _hz["h7"][2] - _h315["size"][2] / 2
fv = s11.place("315프레임", R_long, (0, _t / 2, -(_zmin + _h315["size"][0] / 2) / 2))
fh = s11.place_next("315프레임", np.eye(3), "h7", fv, "h1", offset=(0, _t, 0), dir=[0, 1, 0], joinOrder=1)
ends = [(s11.place_next("17프레임", R_long, "h1", fh, ha, offset=(0, _t, 0), dir=[0, 1, 0], joinOrder=2), ha, hc) for ha, hc in (("h31", "h1"), ("h45", "h15"))]
for k, ha, hc in ends:                                          # 17프레임 1·3칸 ↔ 가로 판 A·C줄
    for hk, hp in (("h1", ha), ("h3", hc)):
        bl = s11.attach("8볼트", np.eye(3), {"p1": (k, hk)}, joinOrder=3)
        s11.recv("너트", cols(X, -Y, -Z), {"h1": (bl, "p1")}, dir=[0, -1, 0], against=(fh, hp), holeThick=True, joinOrder=4)
for hp, hv in (("h7", "h1"), ("h9", "h31")):                     # 가로 판 C줄 7·9칸 ↔ 세로 판 1칸 C·A줄
    bl = s11.attach("8볼트", np.eye(3), {"p1": (fh, hp)}, joinOrder=3)
    s11.recv("너트", cols(X, -Y, -Z), {"h1": (bl, "p1")}, dir=[0, -1, 0], against=(fv, hv), holeThick=True, joinOrder=4)
s11.cam = (0.0, 0.12, False, None, None, None); s11.camSrc = "eye"
# ── 12 ── 교재 37쪽: 8~10번 두 벌을 T자 틀 아래에 세로로 세워 22브라켓 세운 날개를 가로 315 아랫면에 대고 5볼트 4개(머리 위)를 브라켓 나사구멍에 돌려 넣는다.
#        책 분홍 링 = 가로 판 A줄(세로 판 반대쪽 바깥 끝줄) 5·7·9·11칸(h35·h37·h39·h41) ↔ 브라켓 세운 날개 구멍(h3·h4). 두 벌은 날개·바퀴가 가운데를 향해 마주 본다(세로축 180°).
import hovercheck
s12 = A.steps[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 앞바퀴 지지대 2개를 T자 틀 가로 프레임 아래에 대고, 위에서 5볼트 4개를 22브라켓 나사구멍에 조여요."
s12.move_made(Group("11번 T자 틀", list(s11.parts)), np.eye(3), pivot=(0, 0, 0), dir=[0, 1, 0], hover=0.01, group="T자 틀", noGuide=True)
_unit = [q for st_ in (s8, s9, s10) for q in st_.parts if q not in copy10.parts]   # s10.parts 에는 둘째 벌 복사본도 들어 있다 — 왼쪽 벌에서 뺀다
# 벌 = (부품, 원점, 자세, 브라켓 구멍 → 가로 판 A줄 구멍). 로컬 +x(브라켓 쪽) → 위, 로컬 +y(서포트·바퀴 쪽) → 가운데
for _name, _parts, _org, _R, _h3 in (("왼쪽 지지대", _unit, np.zeros(3), cols(Y, X, -Z), "h35"),
                                     ("오른쪽 지지대", list(copy10.parts), copy10.parts[0].p - s8.parts[0].p, cols(Y, -X, Z), "h41")):
    br_ = next(q for q in _parts if q.n == "22브라켓"); g3 = br_.hole("h3")
    under = fh.hole(_h3)["pos"] - Y * (fh.hole(_h3)["len"] + g3["len"]) / 2       # 날개 구멍 가운데 = 가로 판 아랫면 바로 아래
    s12.move_made(Group(_name, _parts), _R, pivot=_org, shift=tuple(float(v) for v in under - _R @ (g3["pos"] - _org) - _org),
                  dir=[0, -1, 0], hover=hovercheck.HOVER, group=_name, noGuide=True)
for _h in ("h35", "h37", "h39", "h41"):
    s12.attach("5볼트", np.eye(3), {"p1": (fh, _h)}, joinOrder=2)
s12.cam = (-2.51, 0.66, False, None, None, None); s12.camSrc = "eye"
# ── 13 ── 교재 38쪽: 12번 T 묶음(T 틀+앞바퀴 지지대)을 본체 +X 끝 135브라켓 2개의 꺾인 날개 위에 올린다. 책 분홍 링 = 세로 315 끝에서 둘째 칸(14칸)의 가운데 빈 줄 양옆 2곳(h14·h44) ↔ 브라켓 날개 가운데 구멍(h4).
#        T 가 위·브라켓이 아래, 8볼트 2는 위에서·너트 2는 아래. 자세는 브라켓 날개 방향(h3→h5)과 날개 구멍 축에서 계산한다(각도 손값 없음).
s13 = A.steps[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 앞바퀴 묶음의 긴 프레임 끝을 메인프레임 오른쪽 끝 135브라켓 위에 올리고, 위에서 8볼트 2개를 넣어 아래에서 너트 2개로 조여요."
brs = sorted([q for q in s5.parts if q.n == "135브라켓"], key=lambda q: float(q.p[2]))   # [-Z, +Z]
_unitv = lambda v: np.array(v, float) / np.linalg.norm(v)
u13 = _unitv(brs[0].hole("h5")["pos"] - brs[0].hole("h3")["pos"])                         # 날개가 뻗는 방향(위·바깥)
n13 = _unitv(brs[0].R @ np.array(next(h for h in partlib.get("135브라켓")["holes"] if h["id"] == "h4")["dir"], float))   # 날개 구멍 축(위쪽 면)
d_now = _unitv(fv.hole("h15")["pos"] - fv.hole("h1")["pos"]); n_now = fv.R[:, 1]         # T: 가로 프레임 → 세로 끝, 윗면
_basis = lambda a, b: np.column_stack([a, b, np.cross(a, b)])
R13 = _basis(-u13, n13) @ _basis(d_now, n_now).T
tips = sorted([fv.hole(h) for h in ("h14", "h44")], key=lambda h: float((R13 @ h["pos"])[2]))   # [-Z, +Z]
_hw = brs[0].hole("h4")
target = _hw["pos"] + n13 * (_hw["len"] + _t) / 2                                       # T 구멍 가운데 = 날개 위에 닿는 자리
_tgroup = [q for st_ in (s8, s9, s10, s11, s12) for q in st_.parts]                     # s10.parts 안에 둘째 벌 복사본(copy10)이 들어 있다
_tgroup += [q for q in copy10.parts if q not in _tgroup]
s13.move_made(Group("12번 T 묶음", _tgroup), R13, pivot=tips[0]["pos"], shift=tuple(float(v) for v in target - tips[0]["pos"]),
              dir=[float(v) for v in n13], hover=hovercheck.HOVER, group="T 묶음", noGuide=True)
for br_ in brs:
    hv = min(("h14", "h44"), key=lambda h: float(np.linalg.norm(fv.hole(h)["pos"] - br_.hole("h4")["pos"])))
    bl = s13.attach("8볼트", R13, {"p1": (fv, hv)}, joinOrder=2)
    s13.recv("너트", R13 @ cols(X, -Y, -Z), {"h1": (bl, "p1")}, dir=[float(v) for v in -n13], against=(br_, "h4"), holeThick=True, joinOrder=3)
s13.cam = (-1.02, 0.85, False, [[-130.0, 0.0, -90.0], [-130.0, 0.0, 70.0], [240.0, 0.0, 0.0], [150.0, 110.0, -45.0]], None, None); s13.camSrc = "fit"
# ── 14 ── 교재 38쪽: 2번 20서포트 4개 위에 건전지 케이스(날개 위·몸통 아래) → 메인보드1(날개 아래·몸통 위) → 8볼트 4(위에서 메인보드 날개 → 케이스 날개 → 서포트 윗구멍).
#        모서리 구멍(±35, ±30)을 Y 90°로 돌리면 세계 x -55·5, z ±35 = 서포트 4곳. 메인보드 노란 버튼(로컬 +z) = -X, 검은 핀 단자 = +X(T 쪽).
s14 = A.steps[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 서포트 4개 위에 건전지 케이스를 날개가 위로 가게 올리고, 그 위에 메인보드를 겹친 뒤 8볼트 4개로 네 귀퉁이를 조여요."
sups = [q for q in s2.parts if q.n == "20서포트"]
sup = min(sups, key=lambda q: (float(q.p[0]), -float(q.p[2])))      # x 가 작은 쪽, z +35
sh = sup.hole("h1")
R_case = cols(-Z, -Y, -X)                                          # 뒤집어서 날개가 위, 몸통이 아래
case = s14.place_next("건전지 케이스", R_case, "h1", sup, "h1", offset=(0, (sh["len"] + 2) / 2, 0), dir=[0, 1, 0], joinOrder=1)
mb = s14.place_next("메인보드1", cols(Z, Y, -X), "h1", case, "h14", offset=(0, case.hole("h14")["len"], 0), dir=[0, 1, 0], joinOrder=2)
for _h in ("h1", "h13", "h14", "h26"):
    s14.attach("8볼트", np.eye(3), {"p1": (mb, _h)}, joinOrder=3)
s14.cam = (-1.08, 0.62, False, None, None, None); s14.camSrc = "fit"
# ── 케이블·모드 (교재 39쪽 15번, 40쪽 작동방법) ── 모터선은 검정+흰 2선이라 cubo_finish 의 3선 중 가운데 줄만 쓴다. 자리는 메타 부품 3D(make-metasky-parts metaMainboard)에서 읽은 것:
#   메인보드 부품 로컬 = L·R 2핀 (∓21.5, 윗면 6, -7.5) / 모드 1번 칸 (-15.5, 6, -15.5) / 아랫면 옆 BAT 잭 (-16.5, 1.5, 35.5). 로컬 +z = 버튼 쪽(세계 -X), 로컬 x = 세계 z.
import cubo_finish_meta as fin
_on = lambda q, x, y, z: q.p + q.R @ np.array((x, y, z), float)
_line = lambda P, r, c: {"pts": [[round(float(v), 2) for v in p] for p in P], "closed": False, "r": r, "color": c}
_segs = lambda P, r, c: [_line([a, b], r, c) for a, b in zip(P, P[1:])]
def _round(P, n=6):                                                # 꺾은 점을 부드럽게
    Q = [P[0]] + P + [P[-1]]
    return [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]) for t in np.linspace(0, 1, n, endpoint=False)] + [P[-1]]
BLK, L_C, R_C, PW_C = 0x111214, 0x22c55e, 0xf59e0b, 0xff2d75       # 짝 색: 왼쪽 모터 · 오른쪽 모터 · 전원
def mode_mark(q): return _line([_on(q, -15.5 + d, 6.3, -15.5) for d in (-1.6, 1.6)], 1.45, 0x29a9e0)   # 리모컨 모드 1번 칸
mode1 = mode_mark(mb)
s14.kw["bands"] = [dict(mode1, follow="14:1")]                     # 14번에서 메인보드가 떠 있으면 같이 뜬다
cables = [mode1]
for lx, col in ((-21.5, L_C), (21.5, R_C)):                         # -21.5 = 왼쪽(-Z) L, +21.5 = 오른쪽(+Z) R
    # 책 15번 "검정색 선이 아래": 버튼 쪽(로컬 +z)으로 휘는 고리의 안쪽(아래) 줄이 검정
    blk = _round([_on(mb, lx, *p) for p in ((11.5, -6.4), (16, -6.4), (17.5, -2), (17, 4), (13, 9))])
    wht = _round([_on(mb, lx, *p) for p in ((11.5, -8.6), (18, -8.6), (20, -2), (19.3, 5), (15, 11))])
    w = fin.wires([blk, wht])
    cables += [dict(w[1], color=BLK), w[4]]
    cables += [_line([_on(mb, lx, 6.4, -7.5), _on(mb, lx, 11.5, -7.5)], 2.4, BLK)]     # 꽂힌 2핀 플러그
    cables += fin.ties([(tuple(_on(mb, lx, 14, -7.5)), col)])
    c_ = [_on(mb, lx + dx, 6.7, -7.5 + dz) for dx, dz in ((-3.4, -3), (3.4, -3), (3.4, 3), (-3.4, 3))]
    cables += _segs(c_ + c_[:1], 0.45, col)                                             # 단자 테두리
    # 모터 쪽: 부품에 있는 선 토막(몸통 -X 끝)에 같은 색 띠. 플러그는 그리지 않는다
    mo = next(q for q in s3.parts if q.n == "DC모터" and float(drawn(q).p[2]) * lx > 0)
    e = drawn(mo); e = e.p + e.R @ np.array((27.0, -14.0, 0.0))
    cables += [_line([e + (0, -3, 0), e + (0, 3, 0)], 1.7, col)]
# 전원 케이블: 건전지 케이스 -X 쪽 면 ↔ 메인보드 -X 쪽 면 BAT 잭. 양 끝 플러그 + 짧은 선(긴 중간 선은 그리지 않는다)
for q, loc, way in ((mb, (-16.5, 1.5, 35.5), ((0, 0, 0), (4, 1, 0), (6, 7, 0), (6, 13, 0))),
                    (case, (0, 0, 35.5), ((0, 0, 0), (4, -1, 0), (6, -6, 0), (6, -11, 0)))):
    j = _on(q, *loc); out = q.R @ np.array((0.0, 0.0, 1.0))
    end = j + out * 6
    P = [end + out * a + np.array((0.0, b, 0.0)) for a, b, _ in way]
    cables += [_line([j, end], 2.4, BLK)] + [dict(fin.wires([_round(P)])[1], color=BLK, r=1.2)]
    cables += fin.ties([(tuple(P[-1] - (P[-1] - P[-2]) * 0.6), PW_C)])
    c_ = [_on(q, loc[0] + dx, loc[1] + dy, loc[2] + 0.2) for dx, dy in ((-2.8, -2.8), (2.8, -2.8), (2.8, 2.8), (-2.8, 2.8))]
    cables += _segs(c_ + c_[:1], 0.45, PW_C)
# ── 15 ── 교재 39쪽: 새 부품 없이 케이블만
s15 = A.steps[14]                                                     # 새 부품이 없는 번호 — noPart 는 그대로 둔다
s15.note = "[교재 15] 전원 케이블을 연결하고, 왼쪽 DC모터 선은 메인보드 왼쪽(L), 오른쪽 선은 오른쪽(R) 커넥터에 검정색 선이 아래로 오게 꽂아요."
s15.kw["bands"] = cables; s15.kw["madeNoPart"] = True
s15.cam = (2.75, 0.8, False, [[-70.0, 0.0, -60.0], [-70.0, 0.0, 60.0], [70.0, 0.0, -60.0], [-60.0, 90.0, 0.0]], None, None); s15.camSrc = "fit"
A.meta["finalSlot"] = 0
A.meta["finalBands"] = list(cables)
import hovercheck
import stepchecks_meta; stepchecks_meta.apply(A, "met03")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
# 도구한계: auto_hover 의 '순서 쌓기'가 마주 보는 반대쪽 모터(-Z/+Z)를 같은 길의 먼저 끼우는 부품으로 읽어 3번 너트를 123mm 띄운다(반대쪽 모터를 뚫고 온다) → 받는 부품 기본 띄움(hovercheck.HOVER_RECV)으로 되돌린다
import hovercheck
for _q in A.steps[2].parts:
    if _q.n == "너트": _q.extra["hover"] = hovercheck.HOVER_RECV
# 도구한계: auto_hover 가 45° 로 들린 T 묶음 위 13번 8볼트를 89mm 까지 띄운다 → T 띄움 + 받는 부품 기본 띄움
for _q in s13.parts:
    if _q.n == "8볼트": _q.extra["hover"] = hovercheck.HOVER + hovercheck.HOVER_RECV
for _q in copy10.parts: _q.extra["hover"] = 0.01   # 둘째 벌은 이미 만든 모습(책 10번 오른쪽)이라 띄우지 않는다
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met03_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met03_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
