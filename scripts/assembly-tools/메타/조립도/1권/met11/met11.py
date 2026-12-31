# 메타 1권 배틀로봇 맨티스(교재 144~151쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 25개 종류):
#   메인프레임 1
#   DC모터 2
#   22브라켓 4
#   5볼트 26
#   23브라켓 4
#   8볼트 20
#   너트 34
#   20서포트 6
#   작은기어 2
#   링크너트 2
#   39브라켓 2
#   큰기어 2
#   15서포트 4
#   10서포트 6
#   작은바퀴 2
#   서포트 와셔 2
#   315프레임 2
#   115프레임 6
#   17프레임 2
#   링크볼트 6
#   데코바퀴 2
#   135브라켓 2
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

A = Asm("met-1-met11", "배틀로봇 맨티스", "교재 144~151쪽 · 배틀로봇 맨티스 (1~22단계)", camera={"target": [0, 72, -20], "radius": 420, "theta": -0.9, "phi": 0.95},
        listNote="리모컨은 조립하지 않는 부품이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met11_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met11_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 144, 2: 144, 3: 144, 4: 145, 5: 145, 6: 145, 7: 146, 8: 146, 9: 146, 10: 147, 11: 147, 12: 147, 13: 148, 14: 148, 15: 148, 16: 149, 17: 149, 18: 149, 19: 150, 20: 150, 21: 150, 22: 151}
_USED = {1: '메인프레임 1, DC모터 2, 22브라켓 4, 5볼트 16', 2: '23브라켓 2, 8볼트 2, 너트 2', 3: '23브라켓 2, 8볼트 4, 너트 4', 4: '20서포트 2, 너트 2', 5: '작은기어 2', 6: '링크너트 2, 39브라켓 2, 큰기어 2, 15서포트 2', 7: '5볼트 4', 8: '10서포트 2, 작은바퀴 2, 너트 2', 9: '서포트 와셔 2, 5볼트 2', 10: '315프레임 1, 115프레임 1, 17프레임 1, 15서포트 1, 8볼트 4, 너트 5', 11: '링크볼트 1', 12: '115프레임 2, 링크볼트 2', 13: '315프레임 1, 115프레임 1, 17프레임 1, 15서포트 1, 8볼트 4, 너트 5', 14: '링크볼트 1', 15: '115프레임 2, 링크볼트 2', 16: '10서포트 2, 너트 2', 17: '데코바퀴 2, 5볼트 2', 18: '135브라켓 2, 8볼트 4, 너트 4', 19: '건전지 케이스 1, 20서포트 2, 8볼트 4, 너트 2', 20: '20서포트 2, 10서포트 2, 5볼트 2', 21: '메인보드1 1, 너트 4', 22: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 2, 7: 1, 8: 3, 9: 1, 10: 4, 11: 1, 12: 1, 13: 5, 14: 1, 15: 1, 16: 1, 17: 1, 18: 1, 19: 1, 20: 1, 21: 1, 22: 1}
_HIST = {6: '새 묶음(큰기어)이라 창고 2에서 시작해요', 7: '창고 2를 창고 1에 합쳐요', 8: '새 묶음(바퀴)이라 창고 3에서 시작해요', 9: '창고 3의 바퀴를 창고 1에 합쳐요', 10: '새 묶음(앞다리)이라 창고 4에서 시작해요', 11: '창고 4를 창고 1에 합쳐요', 13: '새 묶음(반대쪽 앞다리)이라 창고 5에서 시작해요', 14: '창고 5를 창고 1에 합쳐요'}
for _n in range(1, 23):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# 04 창고 정리: 새 창고를 여는 번호는 앞 번호를 모두 숨기고, 합치는 번호는 가져오는 번호를 showMade 에 적는다(책 그림 기준)
for _n, _name in {6: "창고 1 본체", 8: "창고 1 본체", 10: "창고 1 본체", 13: "창고 1 본체"}.items():
    A.steps[_n - 1].kw["hideMade"] = {str(_j): _name for _j in range(1, _n)}
for _n, _j in {7: 6, 9: 8, 11: 10, 14: 13}.items(): A.steps[_n - 1].kw["showMade"] = [_j]

# 완성품 앞 = +Z, 왼쪽 = +X, 위 = +Y. 책 1번 시점은 -X 쪽(화면 오른쪽 = +Z, 먼 쪽 = +X). 메인프레임 긴 방향(로컬 x) = Z.
def cols(x, y, z): return np.column_stack([x, y, z]).astype(float)
X, Y, Z = np.eye(3)
import partlib_meta as partlib
_hlnut = next(h for h in partlib.get("너트")["holes"] if h["id"] == "h1")["len"]
_hl23 = next(h for h in partlib.get("23브라켓")["holes"] if h["id"] == "h1")["len"]
# ── 1 ── 교재 144쪽 1번: 메인프레임에 22브라켓 4개(5볼트 8, 밑에서), DC모터 2개를 브라켓 바깥에 대고 5볼트 8개.
#        책 링 = 프레임 열 x -15·35(모터 귀 간격 50), 깊이 ±15·±25 / 귀 구멍 위·아래 ↔ 브라켓 세운 날개 h3·h4. 육각 축은 앞뒤(-X·+X), 선은 둘 다 -Z.
s1 = A.steps[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 메인프레임에 22브라켓 4개를 세우고 DC모터 2개를 브라켓 바깥쪽에 대요. 브라켓의 모든 구멍에 5볼트를 조여요(프레임 밑에서 8개, 모터 귀에서 8개). 모터 선은 둘 다 같은 쪽으로 나가요."
pl = s1.place("메인프레임", cols(Z, -Y, X), (0, 1, 0))
R_up = cols(X, -Y, -Z)                                        # 볼트 머리 아래(프레임 밑), 나사 위
br = {}
for s, holes in ((-X, ("h96", "h83", "h102", "h89")), (X, ("h18", "h31", "h24", "h37"))):   # (바깥 ±25, 안 ±15) x2
    R_b = cols(s, Y, np.cross(s, Y))                          # 22브라켓: 세운 날개가 바깥(s)
    for k, (o_, i_) in enumerate(((holes[0], holes[1]), (holes[2], holes[3]))):
        b_o = s1.attach("5볼트", R_up, {"p1": (pl, o_)}, joinOrder=2); b_i = s1.attach("5볼트", R_up, {"p1": (pl, i_)}, joinOrder=2)
        br[(float(s[0]), k)] = s1.recv("22브라켓", R_b, {"h1": (b_o, "p1"), "h2": (b_i, "p1")}, dir=[0, 1, 0], against=(pl, o_), holeThick=True, joinOrder=1)
for s in (-X, X):
    R_m = cols(-Z, s, np.cross(-Z, s))                        # DC모터: 육각 축 바깥(s), 선 -Z. 뒤 모터는 앞 모터를 위아래로 뒤집은 자세
    b35 = br[(float(s[0]), 1)]; b15 = br[(float(s[0]), 0)]    # holes[0..1] = x -15(k=0), holes[2..3] = x 35(k=1)
    low, up = ("h5", "h4") if s[0] < 0 else ("h4", "h5")      # k=0(Z -15, 로컬 +x 귀) 아래·위 구멍
    low2, up2 = ("h3", "h2") if s[0] < 0 else ("h2", "h3")    # k=1(Z +35, 로컬 -x 귀)
    ear = next(h for h in partlib.get("DC모터")["holes"] if h["id"] == "h2")["len"]
    mo = s1.place_next("DC모터", R_m, low, b15, "h3", offset=tuple(float(v) for v in s * (b15.hole("h3")["len"] + ear) / 2),
                       dir=[float(v) for v in s], joinOrder=3)
    R_h = cols(Z, s, np.cross(Z, s))                          # 볼트 머리 바깥
    for h in (low, up, low2, up2): s1.attach("5볼트", R_h, {"p1": (mo, h)}, joinOrder=4)
s1.cam = (-1.57, 0.69, False, None, None, None); s1.camSrc = "fit"
# ── 2 ── 교재 144쪽 2번: 23브라켓 2개를 +Z 끝 아랫면에 대고(세운 날개 끝 쪽·아래로), 8볼트 2개를 밑에서 → 윗면에서 너트(넓은 면 아래).
#        책 링 = 프레임 B·G 줄(X=∓25) 맨 끝 열(Z=55) ↔ 브라켓 평평한 날개의 날개 쪽 구멍 h1.
Y3 = np.array([0, 1.0, 0])
R_2u = cols(Z, -Y3, X)                                        # 평평한 날개가 판 아래, 세운 날개(+x) 는 +Z 끝에서 아래로
s2 = A.steps[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 메인프레임 앞쪽 끝 아랫면에 23브라켓 2개를 날개가 아래로 가게 대고, 밑에서 8볼트 2개를 넣어 윗면에서 너트(넓은 면이 프레임 쪽)로 조여요."
br2 = {}
for sd, hp in ((1, "h26"), (-1, "h104")):                     # 월드 X=+25 / -25, Z=55
    bk = s2.place_next("23브라켓", R_2u, "h1", pl, hp, offset=(0, -(pl.hole(hp)["len"] + _hl23) / 2, 0), dir=[0, -1, 0], joinOrder=1)
    bt2 = s2.attach("8볼트", R_up, {"p1": (bk, "h1")}, joinOrder=2)
    s2.recv("너트", np.eye(3), {"h1": (bt2, "p1")}, dir=[0, 1, 0], against=(pl, hp), holeThick=True, joinOrder=3)
    br2[sd] = bk
s2.cam = (-0.26, 0.98, False, None, None, None); s2.camSrc = "fit"
# ── 3 ── 교재 144쪽 3번: 23브라켓 2개를 윗면에(평평한 날개가 X 방향, 세운 날개가 바깥 끝에서 위로), 8볼트 4개를 밑에서 → 위에서 너트 4.
#        Z=45 열: 바깥 구멍 X=±35(h1), 안 구멍 X=±25(h2) — 안 볼트는 2번 브라켓 h2 를 함께 지난다.
s3 = A.steps[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 메인프레임 앞쪽 윗면에 23브라켓 2개를 날개가 바깥에서 위로 서게 올리고, 밑에서 8볼트 4개를 넣어 위에서 너트(넓은 면이 브라켓 쪽)로 조여요."
br3 = {}
for sd, h_in, h_out in ((1, "h25", "h12"), (-1, "h103", "h116")):   # (안 X=±25, 바깥 ±35), Z=45
    R_3 = cols(sd * X, Y3, np.cross(sd * X, Y3))
    bk = s3.place_next("23브라켓", R_3, "h2", pl, h_in, offset=(0, (pl.hole(h_in)["len"] + _hl23) / 2, 0), dir=[0, 1, 0], joinOrder=1)
    b_i = s3.attach("8볼트", R_up, {"p1": (br2[sd], "h2")}, joinOrder=2)
    b_o = s3.attach("8볼트", R_up, {"p1": (pl, h_out)}, joinOrder=2)
    s3.recv("너트", np.eye(3), {"h1": (b_i, "p1")}, dir=[0, 1, 0], against=(bk, "h2"), holeThick=True, joinOrder=3)
    s3.recv("너트", np.eye(3), {"h1": (b_o, "p1")}, dir=[0, 1, 0], against=(bk, "h1"), holeThick=True, joinOrder=3)
    br3[sd] = bk
s3.cam = (-0.55, 0.9, False, None, None, None); s3.camSrc = "fit"
# ── 4 ── 교재 145쪽 4번: 3번 브라켓 세운 날개 맨 위 구멍(h5)에 20서포트를 바깥에서 끼우고(수나사 안쪽) 안쪽에서 너트(넓은 면이 브라켓 쪽).
s4 = A.steps[3]; s4.kw.pop("noPart", None)
import moves_meta as mv
s4.note = "[교재 4] 3번 브라켓의 맨 위 구멍에 20서포트 2개를 바깥에서 끼우고 안쪽에서 너트(넓은 면이 브라켓 쪽)로 조여요."
for sd in (1, -1):
    o = sd * X
    sp = s4.attach("20서포트", cols(Z, o, np.cross(Z, o)), {"p1": (br3[sd], "h5")}, joinOrder=1)
    hw, g = br3[sd].hole("h5"), sp.peg("p1")                 # 너트 자리: 날개 안쪽 면(두 두께의 절반), 안내점 = 서포트 수나사 끝 (recv 는 날개 속에 묻고 place_rest 는 L 브라켓 상자 면으로 밀어내서 place_next 로 계산)
    nt = s4.place_next("너트", cols(Z, -o, np.cross(Z, -o)), "h1", br3[sd], "h5", offset=tuple(float(v) for v in -o * (hw["len"] + _hlnut) / 2),
                  recv=True, dir=[float(v) for v in -o], marks=[[float(v) for v in g["pos"] + g["dir"] * g["len"] / 2]], thick=_hlnut, joinOrder=2)
    nt.extra["hover"] = _hlnut + mv.auto_hover.__defaults__[0]   # 띄움 = 자기 길이 + 규칙 간격: auto_hover 는 L 브라켓 상자를 '끼워질 축'으로 읽어 두 너트가 가운데(X=0)에서 맞붙는다
s4.cam = (-0.63, 1.01, False, None, None, None); s4.camSrc = "fit"
# ── 5 ── 교재 145쪽 5번: 판을 뒤집어(검은 밑면 위, 23브라켓 끝 +Z 는 그대로 오른쪽) 작은기어 2개를 DC모터 2개의 육각 축(p1)에 바깥에서 끼운다(분홍 링 = 축 끝 ↔ 기어 구멍). 볼트 없음.
import stepchecks_meta
s5 = A.steps[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 로봇을 뒤집어 놓고 작은기어 2개를 양쪽 DC모터의 육각 축에 바깥에서 끝까지 끼워요."
Q5 = rot_z(180)                                                # 뒤집기: 긴 방향(Z) 둘레 180° — 앞뒤(+Z)는 그대로, 위아래·좌우가 바뀐다
_body = [q for _s in A.steps[:4] for q in _s.parts]
_ay = 2 * pl.p[1] - next(q for q in s1.parts if q.n == "DC모터").p[1]   # 뒤집은 뒤 모터 축 높이
s5.move_made(Group("몸통", _body), Q5, pivot=(0, pl.p[1], 0), shift=(0, partlib.get("큰기어")["size"][0] / 2 - _ay, 0), hover=0.01, noGuide=True, group="몸통")   # 책 5번은 뒤집은 그림이라 이동 화살표가 없다. 7번 큰기어가 바닥 위에 오게 올린다(G24)
for _mo in [q for q in s1.parts if q.n == "DC모터"]:            # 1번 순서: 원래 -X 모터(뒤집힌 뒤 +X) → +X 모터
    _mp, _mR = stepchecks_meta.pose_at(A, _mo, 5)
    _d = float(np.sign(_mp[0]))                                # 육각 축은 모터가 놓인 바깥쪽
    s5.recv("작은기어", rot_z(-90 * _d), {"h1": (_mo, "p1")}, dir=[_d, 0, 0], hostPose=True, joinOrder=1)
s5.cam = (-1.59, 0.84, False, None, None, None); s5.camSrc = "fit"
# ── 6 ── 교재 145쪽 6번(새 창고 2): 큰기어 2벌을 좌우로. 큰기어 육각 구멍에 15서포트를 아래에서(수나사 위) → 수나사에 39브라켓 3×3 면 가운데 구멍(h5) → 링크너트. 날개(3구)는 뒤(-Z)에서 위로 선다.
s6 = A.steps[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 큰기어 가운데 육각 구멍에 15서포트를 아래에서 끼우고, 수나사에 39브라켓의 가운데 구멍을 걸고 링크너트를 끼워요. 링크너트는 꽉 조인 다음 기어가 잘 돌 수 있게 약간 풀어요(너무 많이 풀면 바퀴가 휘어져요). 같은 것을 2개 만들어요."
_R6 = rot_x(180)                                               # 서포트 수나사가 위
_sc = partlib.get("15서포트"); _sh, _sg6 = _sc["holes"][0], _sc["pegs"][0]
_shoulder = np.array(_sg6["pos"], float) - np.array(_sg6["dir"], float) * _sg6["len"] / 2   # 서포트 몸통 끝(수나사 뿌리) = 큰기어 윗면
_off6 = _R6 @ (np.array(_sh["pos"], float) - _shoulder) + np.array((0, partlib.get("큰기어")["holes"][0]["len"] / 2, 0))
_W6 = partlib.get("큰기어")["size"][0] * 1.25                    # 두 벌 간격(책: 좌우 나란히)
_gy = _sc["size"][1] / 2 - _off6[1]                          # 서포트 아래 끝이 바닥에 닿는 큰기어 높이
_gs6 = [s6.place("큰기어", np.eye(3), (-_W6 / 2, _gy, 0), joinOrder=1)]   # 받는 쪽(큰기어)이 바닥, 서포트가 아래에서 올라온다(책 6번)
_gs6.append(s6.place_next("큰기어", np.eye(3), "h1", _gs6[0], "h1", (_W6, 0, 0), joinOrder=1))
_sps6 = [s6.place_next("15서포트", _R6, "h1", _g, "h1", _off6, dir=[0, -1, 0], joinOrder=2) for _g in _gs6]
for _s in _sps6:
    _pg = _s.peg("p1"); _bl6 = next(h["len"] for h in partlib.get("39브라켓")["holes"] if h["id"] == "h5")
    _br = s6.recv("39브라켓", rot_y(90), {"h5": (_s, "p1")}, dir=[0, 1, 0], joinOrder=3, thick=_bl6, faceMarks=[rnd(_pg["pos"] - _pg["dir"] * (_pg["len"] / 2 - _bl6))])
    _nl = partlib.get("링크너트")["holes"][0]["len"]
    s6.place_next("링크너트", np.eye(3), "h1", _br, "h5", (0, (_br.hole("h5")["len"] + _nl) / 2, 0), recv=True, thick=_nl, marks=[rnd(_pg["pos"] + _pg["dir"] * _pg["len"] / 2)], dir=[0, 1, 0], joinOrder=4)
s6.cam = (0.11, 0.64, False, None, None, None); s6.camSrc = "fit"
# ── 7 ── 교재 146쪽 7번: 6번 두 벌(창고 2)을 판 양옆에. 39브라켓 3구 날개(나사산)를 판 금색 면(모터 쪽)에 대고 검은 밑면에서 5볼트 2개씩(너트 없음).
#        책 링 = 바깥 열 x ±35, 선 나온 끝(-Z) 쪽 3·4번째 줄 z -35·-25. 큰기어 중심 = 모터 축 높이(판 밑 10.5), 작은기어와 축 거리 31 → 맞물림.
import moves_meta as mv
s7 = A.steps[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 큰기어 2벌의 브라켓 날개를 선이 나온 쪽 끝 양옆에 대고, 검은 밑면에서 5볼트를 2개씩 조여요. 큰기어가 작은기어에 맞물려야 해요."
_mp, _mR = stepchecks_meta.pose_at(A, pl, 7); _p0, _R0 = pl._base; _Q = _mR @ _R0.T   # 판이 지금 놓인 자세(5번에서 뒤집음)
_drawn = lambda v: _mp + _Q @ (np.array(v, float) - _p0)          # 뒤집기 전 좌표 → 지금 좌표
_ph = partlib.get("메인프레임")["holes"]
_orig = {h["id"]: _p0 + _R0 @ np.array(h["pos"], float) for h in _ph}
_at = lambda x, z: min(_orig, key=lambda i: abs(_orig[i][0] - x) + abs(_orig[i][2] - z))
_sets = [[_sup] + [q for q in s6.parts if q.n in ("큰기어", "39브라켓", "링크너트") and np.sign(q.p[0]) == np.sign(_sup.p[0])] for _sup in _sps6]   # 옮기기 전에 벌을 나눈다
for _sup, _set, _nm in zip(_sps6, _sets, ("왼 큰기어", "오른 큰기어")):
    _side = -float(np.sign(_sup.p[0]))                             # 뒤집기 전 판에서의 쪽 — 뒤집힌 뒤 창고 2 와 같은 쪽에 온다
    _br = next(q for q in _set if q.n == "39브라켓")
    _Rt = _Q @ cols((0, -1, 0), (-_side, 0, 0), (0, 0, -_side))     # 날개 법선(로컬 x)=판 쪽, 서포트 수나사(로컬 y)=안쪽
    _h10 = _br.hole("h10")
    _fid = _at(35 * _side, -30 - 5 * _side)
    _to = _drawn(_orig[_fid] + np.array((0, (_h10["len"] + _ph[0]["len"]) / 2, 0)))
    s7.move_made(Group(_nm, _set), _Rt @ _br.R.T, pivot=_h10["pos"], shift=tuple(float(v) for v in (_to - _h10["pos"])),
                 dir=[float(v) for v in _Q @ np.array((_side, 0, 0), float)], group=_nm, marks="auto", recv=[pl])
    for _z in (-35, -25):
        s7.attach("5볼트", _Q @ R_up, {"p1": (pl, _at(35 * _side, _z))}, hostPose=True, joinOrder=2)
for _sg in [q for q in s5.parts if q.n == "작은기어"]:              # 톱니 엇갈림: 작은기어를 자기 축으로 돌린다(큰기어는 육각 서포트에 물려 못 돌림). 메타 작은기어는 이 가운데가 로컬 +x 에서 9.75°(STL 측정)
    _bg = next(q for q in s6.parts if q.n == "큰기어" and np.sign(stepchecks_meta.pose_at(A, q, 7)[0][0]) == np.sign(_sg.p[0]))
    _bp, _bR = stepchecks_meta.pose_at(A, _bg, 7)
    _off = rot_y(9.75)
    _sg.R = mv.mesh_gear(_sg.R @ _off, _sg.p, _bR, _bp)[0] @ _off.T
s7.cam = (3.06, 0.37, False, [(-190, 40, -30), (190, 40, -30), (0, 40, 60), (0, 40, -60)], None, None); s7.camSrc = "fit"
# ── 8 ── 교재 146쪽 8번(새 창고 3): 작은바퀴 2개를 눕히고 12시(-Z) 쪽 작은 구멍(h5)에 10서포트 수나사를 위에서 꽂은 뒤 뒷면에서 너트.
s8 = A.steps[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 작은바퀴 2개를 눕히고, 위쪽 작은 구멍 1곳에 10서포트를 꽂은 다음 뒷면에서 너트를 조여요. 같은 것을 2개 만들어요."
_ws = partlib.get("작은바퀴")["size"]; _W8 = _ws[0] * 8 / 7                # 바퀴 가운데 간격 = 지름의 8/7(책: 좌우 좁은 틈)
_wheels = [s8.place("작은바퀴", rot_y(-90), (-_W8 / 2, _ws[1] / 2, 0))]
_wheels.append(s8.place_next("작은바퀴", rot_y(-90), "h1", _wheels[0], "h1", (_W8, 0, 0)))
for _w in _wheels:
    _sp8 = s8.attach("10서포트", np.eye(3), {"p1": (_w, "h5")}, joinOrder=1)
    # 도구한계: place_rest 는 바퀴 몸통(타이어 두께 9)에 닿게 놓아 원판에서 너트가 뜬다 → 원판 구멍 길이·너트 구멍 길이로 계산
    _pg8 = _sp8.peg("p1"); _wl = _w.hole("h5")["len"]; _nl8 = partlib.get("너트")["holes"][0]["len"]
    s8.place_next("너트", rot_x(180), "h1", _w, "h5", (0, -(_wl + _nl8) / 2, 0), recv=True, thick=_nl8, marks=[rnd(_pg8["pos"] + _pg8["dir"] * _pg8["len"] / 2)], dir=[0, -1, 0], joinOrder=2)
s8.cam = (0.24, 0.73, False, None, None, None); s8.camSrc = "fit"
# ── 9 ── 교재 146쪽 9번: 창고 3의 바퀴 2벌을 큰기어 바깥에. 서포트 끝 암나사(h1) → 서포트 와셔 → 바퀴(10서포트 면이 바깥, 너트 면이 기어 쪽) → 5볼트.
#        바퀴 안쪽 원판(작은 구멍 h2 아래 면)이 와셔에 닿고 가운데 보스가 서포트를 감싼다. 10서포트 각도는 책 윗그림: -X 바퀴는 앞 위 30°, +X 바퀴는 뒤 아래(210°).
s9 = A.steps[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 큰기어 밖으로 나온 서포트 끝에 서포트 와셔와 바퀴를 끼우고(10서포트가 바깥) 5볼트를 1개씩 조여요. 양쪽 똑같이 해요."
_wsh = partlib.get("서포트 와셔")["holes"][0]["len"]
_h2 = next(h for h in partlib.get("작은바퀴")["holes"] if h["id"] == "h2"); _under = _h2["pos"][1] - _h2["len"] / 2
_hv9 = mv.auto_hover.__defaults__[0] + _wsh                       # 와셔 띄움 = 규칙 간격 + 자기 두께, 바퀴는 그 바깥
for _w, _sup, _a in zip(_wheels, _sps6, (30, 210)):               # 창고 3 의 -X 바퀴 → -X 큰기어
    _set = [_w] + [q for q in s8.parts if q.n in ("10서포트", "너트") and np.sign(q.p[0]) == np.sign(_w.p[0])]
    _hs = _sup.hole("h1"); _out = _sup.R[:, 1].copy()             # 서포트 암나사가 열린 바깥 방향(±X)
    _wc = _hs["pos"] + _out * (_hs["len"] / 2 + _wsh / 2)                  # 와셔 자리 = 서포트 끝면 바깥
    _d = np.array((0.0, np.sin(np.radians(_a)), np.cos(np.radians(_a))))   # 축에서 10서포트(로컬 -x, 구멍 h5) 쪽
    _to = _wc + _out * (_wsh / 2 - _under)
    s9.move_made(Group("바퀴", _set), cols(-_d, _out, np.cross(-_d, _out)) @ _w.R.T, pivot=_w.p.copy(), shift=tuple(float(v) for v in _to - _w.p),
                 dir=[float(v) for v in _out], hover=_hv9 + partlib.get("작은바퀴")["size"][1] + mv.auto_hover.__defaults__[0], group="바퀴%s" % ("L" if _out[0] > 0 else "R"), marks="auto", recv=[_w])
    for _q in _set: s9.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["order"] = 2   # 결합 순서: 와셔(1) → 바퀴 벌(2) → 5볼트(3)
    _bt = s9.attach("5볼트", cols(np.cross(_out, Z), _out, Z), {"p1": (_w, "h1")}, joinOrder=3)
    _wa = s9.recv("서포트 와셔", cols(np.cross(_out, Z), _out, Z), {"h1": (_bt, "p1")}, dir=[float(v) for v in _out], against=(_sup, "h1"), holeThick=True, joinOrder=1)
    _wa.extra["hover"] = _hv9
s9.cam = (3.14, 0.42, False, [(-150, 23, -30), (150, 23, -30), (0, 23, 60), (0, 23, -60)], None, None); s9.camSrc = "fit"
# ── 10 ── 교재 147쪽 10번(새 창고 4): 315프레임을 눕혀(앞면 위) 왼쪽 끝에 115프레임을 뒤(아래)에, 오른쪽 끝에 17프레임을 앞(위)에 대고 8볼트 4개(앞에서)·너트. 115 아래 끝(h15)에 15서포트 + 너트.
#        책 링 = 315 1·15열의 1·3번째 줄 ↔ 115·17 의 위 끝 1·3번 구멍. 겹치는 순서는 책 오른쪽 그림(왼쪽은 315 가 115 를 덮고, 오른쪽은 17 이 315 를 덮는다).
s10 = A.steps[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 315프레임 왼쪽 끝 뒤에 115프레임을, 오른쪽 끝 앞에 17프레임을 대고 앞에서 8볼트 4개를 넣어 뒤에서 너트로 조여요. 115프레임 아래 끝 구멍에는 15서포트를 앞에서 끼우고 너트로 조여요."
_Rv = cols(Z, Y, -X)                                           # 세로 막대: 구멍 1번이 위(-Z)
_t = partlib.get("315프레임")["holes"][0]["len"]                # 프레임 한 장 두께(두 장 중심 간격)
_fw = s10.place("315프레임", np.eye(3), (0, 0, 0), joinOrder=1)
_fl = s10.place_next("115프레임", _Rv, "h1", _fw, "h31", offset=(0, -_t, 0), dir=[0, -1, 0], joinOrder=1)
_fr = s10.place_next("17프레임", _Rv, "h1", _fw, "h45", offset=(0, _t, 0), dir=[0, 1, 0], joinOrder=1)
_sp10 = s10.attach("15서포트", np.eye(3), {"p1": (_fl, "h15")}, joinOrder=1)
for _top, _th, _bot, _bh in ((_fw, "h31", _fl, "h1"), (_fw, "h1", _fl, "h3"), (_fr, "h1", _fw, "h45"), (_fr, "h3", _fw, "h15")):
    _bt = s10.attach("8볼트", np.eye(3), {"p1": (_top, _th)}, joinOrder=2)
    s10.recv("너트", rot_x(180), {"h1": (_bt, "p1")}, dir=[0, -1, 0], against=(_bot, _bh), holeThick=True, joinOrder=3)
_g10 = _sp10.peg("p1")                                          # 서포트 수나사 너트: 4번처럼 place_next(recv against 는 서포트에서 무시된다)
s10.place_next("너트", rot_x(180), "h1", _fl, "h15", offset=(0, -(_t + _hlnut) / 2, 0), recv=True, dir=[0, -1, 0],
               marks=[rnd(_g10["pos"] + _g10["dir"] * _g10["len"] / 2)], thick=_hlnut, joinOrder=3)
s10.cam = (-0.16, 0.63, False, None, None, None); s10.camSrc = "fit"
# ── 11 ── 교재 147쪽 11번: 창고 4의 앞다리를 -X 쪽 20서포트 바깥 끝에 세워 링크볼트 1개(115프레임 아래 끝에서 4칸 띄운 구멍 h10 = 회전축).
s11 = A.steps[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 앞다리를 세워 115프레임의 아래에서 4칸 띄운 구멍을 20서포트 끝에 대고 링크볼트를 끼워요. 링크볼트는 다리가 흔들릴 수 있게 살짝 여유를 둬요."
def _face(part, no, hole="h1"):   # 암나사 열린 끝면 가운데(구멍 중심 + 구멍 축 반 길이), no번 화면 자세
    _p, _R = stepchecks_meta.pose_at(A, part, no); _h = next(h for h in partlib.get(part.n)["holes"] if h["id"] == hole)
    return _p + _R @ np.array(_h["pos"], float) + _R[:, 1] * _h["len"] / 2
_sp20 = next(q for q in s4.parts if q.n == "20서포트" and stepchecks_meta.pose_at(A, q, 11)[0][0] < 0)
_f20 = _face(_sp20, 11); _o = -X
_Q11 = cols(Z, -X, -Y)                                          # 앞면(작업대 위) → 바깥(-X), 다리 위 끝 → 위, 17프레임 쪽 → 앞(+Z)
_h10 = _fl.hole("h10")["pos"].copy(); _pv = _f20 + _o * _fl.hole("h10")["len"] / 2
_leg = list(s10.parts)
s11.move_made(Group("앞다리", _leg), _Q11, pivot=_h10, shift=tuple(float(v) for v in _pv - _h10), dir=[-1, 0, 0], group="앞다리",
              marks={id(_fl): [rnd(_f20)]}, recv=[_fl])
for _q in _leg: s11.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["order"] = 1
_lb11 = s11.attach("링크볼트", _Q11, {"p1": (_fl, "h10")}, hostPose=True, joinOrder=2)
s11.cam = (-2.35, 1.46, False, None, None, None); s11.camSrc = "fit"
# ── 12 ── 교재 147쪽 12번: 115프레임 2장을 겹쳐 링크볼트 2개로 -X 바퀴의 10서포트 끝 ↔ 앞다리의 15서포트 끝.
#        두 끝 거리 = 115프레임 양 끝 구멍 거리(70)가 되게 앞다리를 링크볼트 축(X)으로 흔든다(계산). 두 끝면의 X 가 9mm 달라 막대 2장은 그만큼 비스듬하다(링크볼트 여유).
s12 = A.steps[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 115프레임 2장을 겹쳐 한 끝은 바퀴의 10서포트 끝에, 다른 끝은 앞다리의 15서포트 끝에 링크볼트로 연결해요."
_sp10w = next(q for q in s8.parts if q.n == "10서포트" and stepchecks_meta.pose_at(A, q, 12)[0][0] < 0)
_W = _face(_sp10w, 12); _S0 = _face(_sp10, 11)
_L = float(np.linalg.norm(np.array(_fl.hole("h15")["pos"]) - _fl.hole("h1")["pos"]))
_S = lambda a: rot_x(a) @ (_S0 - _pv) + _pv
_lo, _hi = 0.0, 45.0                                           # 흔드는 각(도): 거리가 막대 길이가 되는 값을 이분법으로
for _i in range(50):
    _a = (_lo + _hi) / 2
    _lo, _hi = (_a, _hi) if np.linalg.norm(_S(_a) - _W) > _L else (_lo, _a)
assert abs(np.linalg.norm(_S(_a) - _W) - _L) < 0.01, "앞다리를 흔들어도 연결봉 길이가 맞지 않는다"
s12.move_made(Group("앞다리", _leg + [_lb11]), rot_x(_a), pivot=_pv, noGuide=True, hover=0.01, group="앞다리")
_u = (_S(_a) - _W) / _L; _n = _o - (_o @ _u) * _u; _n = _n / np.linalg.norm(_n)
_Rr = cols(_u, _n, np.cross(_u, _n))
_rods = []
for _k in (0, 1):
    _hp = _W + _n * _t * (_k + 0.5)                              # 안쪽 장이 끝면에 닿고 바깥 장이 그 위
    _rods.append(s12.place_next("115프레임", _Rr, "h1", _sp10w, "h1", offset=tuple(float(v) for v in _hp - _sp10w.hole("h1")["pos"]),
                                dir=[float(v) for v in _n], joinOrder=_k + 1))
for _h in ("h1", "h15"):
    s12.attach("링크볼트", _Rr, {"p1": (_rods[1], _h)}, joinOrder=3)
s12.cam = (-1.9, 1.16, False, None, None, None); s12.camSrc = "fit"
# ── 13 ── 교재 148쪽 13번(새 창고 5): 10번의 거울 벌 — 315프레임 왼쪽 끝 앞(위)에 17프레임, 오른쪽 끝 뒤(아래)에 115프레임. 8볼트 4(앞에서)·너트, 115 아래 끝(h15)에 15서포트 + 너트.
#        책 13번 그림: 왼쪽 17 테두리가 315 를 덮고(17 이 앞), 오른쪽은 315 글자 B·테두리가 보여 115 가 뒤. 링은 315 1·15열 1·3번째 줄.
s13 = A.steps[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 10번과 반대로 한 벌 더 만들어요. 315프레임 왼쪽 끝 앞에 17프레임을, 오른쪽 끝 뒤에 115프레임을 대고 앞에서 8볼트 4개를 넣어 뒤에서 너트로 조여요. 115프레임 아래 끝 구멍에는 15서포트를 앞에서 끼우고 너트로 조여요."
_fw2 = s13.place("315프레임", np.eye(3), (0, 0, 0), joinOrder=1)
_fr2 = s13.place_next("17프레임", _Rv, "h1", _fw2, "h31", offset=(0, _t, 0), dir=[0, 1, 0], joinOrder=1)
_fl2 = s13.place_next("115프레임", _Rv, "h1", _fw2, "h45", offset=(0, -_t, 0), dir=[0, -1, 0], joinOrder=1)
_sp13 = s13.attach("15서포트", np.eye(3), {"p1": (_fl2, "h15")}, joinOrder=1)
for _top, _th, _bot, _bh in ((_fr2, "h1", _fw2, "h31"), (_fr2, "h3", _fw2, "h1"), (_fw2, "h45", _fl2, "h1"), (_fw2, "h15", _fl2, "h3")):
    _bt = s13.attach("8볼트", np.eye(3), {"p1": (_top, _th)}, joinOrder=2)
    s13.recv("너트", rot_x(180), {"h1": (_bt, "p1")}, dir=[0, -1, 0], against=(_bot, _bh), holeThick=True, joinOrder=3)
_g13 = _sp13.peg("p1")
s13.place_next("너트", rot_x(180), "h1", _fl2, "h15", offset=(0, -(_t + _hlnut) / 2, 0), recv=True, dir=[0, -1, 0],
               marks=[rnd(_g13["pos"] + _g13["dir"] * _g13["len"] / 2)], thick=_hlnut, joinOrder=3)
s13.cam = (-0.14, 0.62, False, None, None, None); s13.camSrc = "fit"
# ── 14 ── 교재 148쪽 14번: 창고 5의 반대쪽 앞다리를 +X 쪽 20서포트 바깥 끝에 세워 링크볼트 1개(115 h10, 11번의 거울).
s14 = A.steps[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 반대쪽 앞다리를 세워 115프레임의 아래에서 4칸 띄운 구멍을 20서포트 끝에 대고 링크볼트를 끼워요. 링크볼트는 다리가 흔들릴 수 있게 살짝 여유를 둬요."
_sp20r = next(q for q in s4.parts if q.n == "20서포트" and stepchecks_meta.pose_at(A, q, 14)[0][0] > 0)
_f20r = _face(_sp20r, 14)
_Q14 = cols(-Z, X, -Y)                                          # 11번의 거울: 앞면 → 바깥(+X), 다리 위 끝 → 위, 17프레임 쪽 → 앞(+Z)
_h10r = _fl2.hole("h10")["pos"].copy(); _pvr = _f20r + X * _fl2.hole("h10")["len"] / 2
_leg2 = list(s13.parts)
s14.move_made(Group("앞다리2", _leg2), _Q14, pivot=_h10r, shift=tuple(float(v) for v in _pvr - _h10r), dir=[1, 0, 0], group="앞다리2",
              marks={id(_fl2): [rnd(_f20r)]}, recv=[_fl2])
for _q in _leg2: s14.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["order"] = 1
_lb14 = s14.attach("링크볼트", _Q14, {"p1": (_fl2, "h10")}, hostPose=True, joinOrder=2)
s14.cam = (2.23, 1.55, False, [(150, -10, 240), (150, 110, 240), (150, -10, -60), (-60, -10, -60)], None, None); s14.camSrc = "fit"
# ── 15 ── 교재 148쪽 15번: 12번의 반대쪽 — 115프레임 2장을 겹쳐 링크볼트 2개로 +X 바퀴의 10서포트 끝 ↔ 새 앞다리의 15서포트 끝.
#        책 15번은 +X 바퀴의 10서포트가 앞 아래(축에서 330°)에 있다(9번에 놓은 값은 뒤 아래 210°). 바퀴는 손으로 돌리면 도므로 연결할 때 바퀴 묶음을 축(X) 둘레로 120° 돌려 맞춘 뒤 앞다리를 흔든다.
s15 = A.steps[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 바퀴를 돌려 10서포트가 앞 아래에 오게 하고, 115프레임 2장을 겹쳐 한 끝은 바퀴의 10서포트 끝에, 다른 끝은 앞다리의 15서포트 끝에 링크볼트로 연결해요."
_onR = lambda q: stepchecks_meta.pose_at(A, q, 15)[0][0] > 0
_wset = [q for _sx in (s6, s8, s9) for q in _sx.parts if q.n != "39브라켓" and _onR(q)]
_axis = next(q for q in _wset if q.n == "15서포트")
s15.move_made(Group("오른바퀴", _wset), rot_x(-120), pivot=stepchecks_meta.pose_at(A, _axis, 15)[0], noGuide=True, hover=0.01, group="오른바퀴")
_sp10r = next(q for q in s8.parts if q.n == "10서포트" and _onR(q))
_Wr = _face(_sp10r, 15); _S0r = _face(_sp13, 14)
_Sr = lambda a: rot_x(a) @ (_S0r - _pvr) + _pvr
_lo, _hi = 0.0, 45.0
for _i in range(50):
    _a = (_lo + _hi) / 2
    _lo, _hi = (_a, _hi) if np.linalg.norm(_Sr(_a) - _Wr) > _L else (_lo, _a)
assert abs(np.linalg.norm(_Sr(_a) - _Wr) - _L) < 0.01, "반대쪽 앞다리를 흔들어도 연결봉 길이가 맞지 않는다"
_aR = _a
s15.move_made(Group("앞다리2", _leg2 + [_lb14]), rot_x(_aR), pivot=_pvr, noGuide=True, hover=0.01, group="앞다리2")
_u = (_Sr(_aR) - _Wr) / _L; _n = X - (X @ _u) * _u; _n = _n / np.linalg.norm(_n)
_Rr2 = cols(_u, _n, np.cross(_u, _n))
_rods2 = []
for _k in (0, 1):
    _hp = _Wr + _n * _t * (_k + 0.5)
    _rods2.append(s15.place_next("115프레임", _Rr2, "h1", _sp10r, "h1", offset=tuple(float(v) for v in _hp - _sp10r.hole("h1")["pos"]),
                                 dir=[float(v) for v in _n], joinOrder=_k + 1))
for _h in ("h1", "h15"):
    s15.attach("링크볼트", _Rr2, {"p1": (_rods2[1], _h)}, joinOrder=3)
s15.cam = (1.79, 1.21, False, [(130, -10, 150), (130, 100, 150), (130, -10, -60), (-60, -10, -60)], None, None); s15.camSrc = "fit"
# ── 16 ── 교재 149쪽 16번: 2번 23브라켓(뒤집어 세운 날개가 앞 끝 +Z 에서 위)의 맨 위 구멍(h5)에 10서포트를 바깥(+Z)에서 끼우고 안쪽(판 쪽)에서 너트 2.
s16 = A.steps[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 앞 끝에 세워진 브라켓의 맨 위 구멍에 10서포트 2개를 바깥에서 끼우고 안쪽에서 너트(넓은 면이 브라켓 쪽)로 조여요."
_R16 = cols(X, Z, np.cross(X, Z)); _N16 = cols(X, -Z, np.cross(X, -Z))
for _sd in (1, -1):
    _bk = br2[_sd]; _bp, _bR = stepchecks_meta.pose_at(A, _bk, 16)
    _h5 = next(h for h in partlib.get("23브라켓")["holes"] if h["id"] == "h5")
    _hc = _bp + _bR @ np.array(_h5["pos"], float)                  # 날개 맨 위 구멍 가운데(지금 자세)
    _sp = s16.attach("10서포트", _R16, {"p1": (_bk, "h5")}, hostPose=True, joinOrder=1)
    _g = _sp.peg("p1")
    _nt = s16.place_next("너트", _N16, "h1", _sp, "h1", offset=tuple(float(v) for v in _hc - Z * (_h5["len"] + _hlnut) / 2 - _sp.hole("h1")["pos"]),
                         recv=True, dir=[0, 0, -1], marks=[rnd(_g["pos"] + _g["dir"] * _g["len"] / 2)], thick=_hlnut, joinOrder=2)
    _nt.extra["hover"] = _hlnut + mv.auto_hover.__defaults__[0]     # 4번과 같은 띄움(L 브라켓 상자를 축으로 읽는 것 피함)
s16.cam = (-2.36, 0.85, False, None, None, None); s16.camSrc = "fit"
# ── 17 ── 교재 149쪽 17번: 16번 10서포트 2개의 바깥(+Z) 끝 암나사에 데코바퀴(육각 홈이 서포트 쪽, 바깥 면에 5볼트 머리 자리)를 끼우고 가운데 구멍에서 5볼트 1개씩 조인다.
#        책 17번 링 = 서포트 끝 2(육각)·바퀴 가운데 2. 바퀴 중심 X ±25(지름 48, 둘 사이 2), 옆면은 브라켓 날개에 닿음.
s17 = A.steps[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 10서포트 끝에 데코바퀴를 끼우고 바깥에서 5볼트로 조여요. 바퀴 2개가 앞에 나란히 달려요."
for _sp in [q for q in s16.parts if q.n == "10서포트"]:
    _bk = br2[1 if _sp.hole("h1")["pos"][0] < 0 else -1]          # 같은 쪽 23브라켓(날개)
    _bt = s17.attach("5볼트", _R16, {"p1": (_sp, "h1")}, hostPose=True, joinOrder=2)
    s17.recv("데코바퀴", _R16, {"h1": (_bt, "p1")}, dir=[0, 0, 1], against=(_bk, "h5"), holeThick=True, hostPose=True, joinOrder=1)
s17.cam = (-0.01, 0.92, False, None, None, None); s17.camSrc = "fit"
# ── 18 ── 교재 149쪽 18번: 뒤(-Z) 끝 양 모서리 밑(모터 쪽)에 135브라켓 3구 날개(h3·h5)를 대고, 위에서 8볼트 2개씩 → 밑에서 너트. 2구 날개는 끝 밖으로 뒤·위 45도.
#        책 링 = 바깥 열 x ±35, z -55·-45. 오른쪽 그림에 판 위로 브라켓이 안 보이고 검은 볼트 머리만 있다(브라켓은 밑). 2구 구멍 투영은 위로 꺾임이 맞는다(오차 0.5~2.7px, 아래로 2~9px).
s18 = A.steps[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] 메인프레임 뒤쪽 끝 양 모서리 밑에 135브라켓의 구멍 3개 쪽을 대요. 구멍 2개 쪽은 끝 밖에서 위로 꺾여요. 위에서 8볼트 4개를 넣고 밑에서 너트(넓은 면이 브라켓 쪽)로 조여요."
_mp, _mR = stepchecks_meta.pose_at(A, pl, 18); _Q = _mR @ _R0.T     # 판이 지금 놓인 자세(5번에서 뒤집음)
_now = {h["id"]: _mp + _mR @ np.array(h["pos"], float) for h in _ph}
_hole = lambda x, z: min(_now, key=lambda i: abs(_now[i][0] - x) + abs(_now[i][2] - z))
_s2 = 0.5 ** 0.5
_R135 = cols((0, _s2, -_s2), (0, _s2, _s2), X)                     # 3구 날개(h3→h5)는 +Z 로 평평, 2구 날개(+x)는 뒤·위
for _x in (-35, 35):
    _ho, _hi = _hole(_x, -55), _hole(_x, -45)
    _bts = [s18.attach("8볼트", _Q @ R_up, {"p1": (pl, _h)}, hostPose=True, joinOrder=2) for _h in (_ho, _hi)]
    _br = s18.recv("135브라켓", _R135, {"h3": (_bts[0], "p1"), "h5": (_bts[1], "p1")}, dir=[0, -1, 0], against=(pl, _ho), holeThick=True, hostPose=True, joinOrder=1)
    _br.extra["hover"] = 30     # 직접 지정: auto_hover 는 45도 날개의 상자가 판에 걸린다고 읽어 164 로 밀어낸다(실제 모양은 판 끝 밖 — 곧게 내려가도 안 걸림)
    for _b, _bh in zip(_bts, ("h3", "h5")):
        _nt = s18.recv("너트", rot_x(180), {"h1": (_b, "p1")}, dir=[0, -1, 0], against=(_br, _bh), holeThick=True, joinOrder=3)
        _nt.extra["hover"] = _br.extra["hover"] + _hlnut + mv.auto_hover.__defaults__[0]   # 브라켓 띄움 바깥에 4번과 같은 간격
s18.cam = (-2.8, 0.45, False, None, None, None); s18.camSrc = "eye"
# ── 19 ── 교재 150쪽 19번: 18번 135브라켓 2구 날개(45도)에 건전지 케이스 날개를 얹고(전원선 = 뒤), 프레임 쪽 끝 구멍(h13·h26) 위에 20서포트(수나사 위·암나사 아래)를 세워 브라켓 h1 밑에서 8볼트로 잡는다.
#        한 칸 건너(h11·h24, 브라켓 h2)는 8볼트를 위에서 넣어 밑에서 너트. 놓은 수 8볼트 4·너트 2.
#        ⚠ 책 아이콘은 8볼트 2·너트 4(두 숫자가 바뀐 것으로 봄, 감독 판정) — 책 19 서포트 윗끝이 수나사이고 21번 너트 4개가 그 위에 걸려야 한다.
s19 = A.steps[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 건전지 케이스를 선이 뒤로 가게 135브라켓의 구멍 2개 쪽에 얹어요. 앞쪽 끝 구멍에는 20서포트를 수나사가 위로 가게 세우고, 8볼트 4개 중 반은 밑에서 서포트에 조이고 반은 그 뒤 구멍에 위에서 넣어 밑에서 너트(넓은 면이 브라켓 쪽)로 조여요."
_N = np.array([0.0, _s2, _s2]); _W = np.array([0.0, _s2, -_s2])            # 2구 날개 윗면 방향 · 날개가 뻗는 방향(뒤·위)
_R19 = cols(-X, _N, _W)                                                    # 케이스: 윗면 = 날개 윗면, 전원선(로컬 +z) = 뒤
_brs = sorted([q for q in s18.parts if q.n == "135브라켓"], key=lambda q: -q.hole("h1")["pos"][0])   # [+X 쪽, -X 쪽]
_Rsp = cols(X, _N, np.cross(X, _N)); _Rnt = cols(X, -_N, np.cross(X, -_N))  # _Rsp: 8볼트 머리 위(위에서 넣음)·너트 넓은 면 = 브라켓 쪽(_Rnt)
_Rup = _Rnt   # 로컬 y = -N: 8볼트는 머리가 밑(밑에서 넣음), 20서포트는 수나사가 위
_case = s19.place_next("건전지 케이스", _R19, "h13", _brs[0], "h1", offset=tuple(float(v) for v in _N * 1.5), dir=[float(v) for v in _N], joinOrder=1)   # 1.5 = (케이스 날개 2 + 브라켓 1) / 2
for _br, _hf, _hr in zip(_brs, ("h13", "h26"), ("h11", "h24")):
    for _cid, _bh in ((_hf, "h1"), (_hr, "h2")):
        assert np.linalg.norm(_case.hole(_cid)["pos"] - _N * 1.5 - _br.hole(_bh)["pos"]) < 0.05, "케이스 구멍과 브라켓 구멍이 어긋남"
    _bu = s19.attach("8볼트", _Rup, {"p1": (_br, "h1")}, joinOrder=3)                  # 브라켓 밑에서 서포트 암나사로
    s19.recv("20서포트", _Rup, {"h1": (_bu, "p1")}, dir=[float(v) for v in _N], against=(_case, _hf), holeThick=True, joinOrder=2)
    _b = s19.attach("8볼트", _Rsp, {"p1": (_case, _hr)}, joinOrder=2)
    _g = _b.peg("p1")                                                  # 너트 자리: 브라켓 밑면(recv·place_rest 는 기운 L 브라켓에서 면을 못 읽어 16번처럼 두 두께의 절반)
    _nt = s19.place_next("너트", _Rnt, "h1", _br, "h2", offset=tuple(float(v) for v in -_N * (_br.hole("h2")["len"] + _hlnut) / 2),
                         recv=True, dir=[float(v) for v in -_N], marks=[rnd(_g["pos"] + _g["dir"] * _g["len"] / 2)], thick=_hlnut, joinOrder=3)
    _nt.extra["hover"] = _hlnut + mv.auto_hover.__defaults__[0]
s19.cam = (-0.9, 0.75, False, None, None, None); s19.camSrc = "eye"   # 책 왼쪽(결합 전) 그림 눈 카메라. 19_axes.json 은 오른쪽 평면도용
# ── 20 ── 교재 150쪽 20번: 케이스 뒤(전원선) 끝 양 구멍(h1·h14) 위에 20서포트(수나사 위·암나사 아래), 밑에서 10서포트(수나사가 구멍을 지나 20서포트 암나사로), 10서포트 밑 암나사에 5볼트.
s20 = A.steps[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] 건전지 케이스의 선 쪽 끝 구멍 2개 위에 20서포트를 수나사가 위로 가게 세우고, 밑에서 10서포트를 구멍에 통과시켜 조여요. 10서포트 밑에는 5볼트를 조여요."
for _h in ("h1", "h14"):
    _s10 = s20.attach("10서포트", _Rup, {"p1": (_case, _h)}, joinOrder=1)          # 밑에서: 수나사가 케이스 구멍을 지난다
    _g = _s10.peg("p1")   # 20서포트: 케이스 윗면에 암나사 끝이 닿게(recv 의 against 는 메타 볼트 돌기만 읽고, place_rest 는 45도 기운 면을 상자로 잘못 잰다)
    s20.place_next("20서포트", _Rup, "h1", _case, _h, offset=tuple(float(v) for v in _N * (_case.hole(_h)["len"] / 2 + 10)), recv=True,
                   dir=[float(v) for v in _N], marks=[rnd(_g["pos"] + _g["dir"] * _g["len"] / 2)], thick=partlib.get("20서포트")["holes"][0]["len"], joinOrder=2)
    s20.attach("5볼트", _Rup, {"p1": (_s10, "h1")}, joinOrder=3)
s20.cam = (3.14, 0.35, False, [[-35.0, 138.0, -47.0], [35.0, 13.0, -172.0], [-35.0, 63.0, -80.0], [35.0, 63.0, -80.0]], None, None); s20.camSrc = "eye"   # 화면으로 고름: 케이스 윗면·선이 아래·바퀴 위(φ 0.8 은 윗면이 모서리로 보임). focus = 띄운 20서포트·5볼트·케이스
# ── 21 ── 교재 150쪽 21번: 20서포트 4개(19·20번) 수나사 위에 메인보드1 날개 모서리 구멍 4개(h1·h13·h14·h26)를 얹고 위에서 너트 4개. 책 아이콘 너트 4 = 링 4.
#        방향: 노랑 버튼·BAT(로컬 +z) = 뒤(건전지 케이스 선 쪽), 핀 커넥터(OUTPUT·INPUT, 로컬 -z) = 프레임 쪽 → 케이스와 같은 자세 _R19. L 글자 = 로봇 왼쪽(+X).
s21 = A.steps[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 21] 메인보드를 핀 커넥터가 앞(프레임 쪽), 노랑 버튼이 뒤로 가게 서포트 4개 위에 얹고 위에서 너트 4개(넓은 면이 메인보드 쪽)로 조여요."
_mb = s21.place_next("메인보드1", _R19, "h13", _case, "h13", recv=True, offset=tuple(float(v) for v in _N * (_case.hole("h13")["len"] / 2 + partlib.get("20서포트")["holes"][0]["len"] + partlib.get("메인보드1")["holes"][0]["len"] / 2)), dir=[float(v) for v in _N], marks=[rnd(q.peg("p1")["pos"] + q.peg("p1")["dir"] * q.peg("p1")["len"] / 2) for q in s19.parts + s20.parts if q.n == "20서포트"], joinOrder=1)
_sups = [q for q in s19.parts + s20.parts if q.n == "20서포트"]
assert len(_sups) == 4
for _hid in ("h1", "h13", "h14", "h26"):
    _sp = min(_sups, key=lambda q: np.linalg.norm(np.cross(q.hole("h1")["pos"] - _mb.hole(_hid)["pos"], _N)))
    _g = _sp.peg("p1")
    assert np.linalg.norm(np.cross(_g["pos"] - _mb.hole(_hid)["pos"], _N)) < 0.05, "서포트 수나사와 메인보드 구멍이 어긋남"
    _nt = s21.place_next("너트", _Rsp, "h1", _mb, _hid, offset=tuple(float(v) for v in _N * (_mb.hole(_hid)["len"] + _hlnut) / 2),
                         recv=True, dir=[float(v) for v in _N], marks=[rnd(_g["pos"] + _g["dir"] * _g["len"] / 2)], thick=_hlnut, joinOrder=2)
    _nt.extra["hover"] = _hlnut + mv.auto_hover.__defaults__[0]
s21.cam = (-2.4, 0.6, False, None, None, None); s21.camSrc = "eye"   # 책 왼쪽 그림 눈 카메라(뒤·왼쪽 위에서, 프레임이 화면 위)
A.meta["finalBands"] = [{"pts": [[round(float(v), 2) for v in _mb.p + _mb.R @ np.array([-15.5 + dx, 6.3, -15.5])] for dx in (-1.6, 1.6)], "closed": False, "r": 1.45, "color": 0x29a9e0}]   # 모드 1번 불(메타 메인보드1 칸 x -15.5·z -15.5, 5_부품사전)
s21.kw["bands"] = [dict(A.meta["finalBands"][0], follow="%d:%d" % (_mb.step.index, _mb.step.parts.index(_mb)))]   # 메인보드를 놓는 번호부터 모드 불(띄운 보드를 따라간다)
# ── 22 ── 교재 151쪽 22번 "케이블 연결"(새 부품 없음): 전원선 = 케이스 뒤 → 메인보드 BAT, 왼쪽(+X) 모터 → L(빨강), 오른쪽 → R(파랑). 책: 검정 선이 위(= 보드 로컬 +z, 45도 판의 버튼 쪽).
#        잭 자리(메타 메인보드1 로컬): 모터 (±21.5, 6.4, -7.5), 전원 (-16.5, 1.5, 35.5). 양 끝 잭 + 짧은 선만(긴 중간 선 없음, 5_부품사전).
s22 = A.steps[21]; s22.kw["madeNoPart"] = True   # 새 부품 없는 번호 — noPart 는 그대로 둔다
s22.note = "[교재 22] 케이블 연결\n1. 전원 케이블을 연결합니다.\n2. 왼쪽 DC모터 케이블은 메인보드 왼쪽 커넥터에 연결합니다.\n3. 오른쪽 DC모터 케이블은 메인보드 오른쪽 커넥터에 연결합니다.\n▶ 검정색 선이 위로 오게 연결합니다.\n※ DC모터 케이블 방향주의"
def _ln(p_, R_, pts, r, c): return {"pts": [[round(float(x), 2) for x in p_ + R_ @ np.array(v, float)] for v in pts], "closed": False, "r": r, "color": c}
_w22 = [_ln(_case.p, _case.R, [(0, 0, 35.5), (0, 0, 41)], 2.2, 0x111111), _ln(_case.p, _case.R, [(0, 0, 41), (0, 0, 47)], 1.2, 0x111111),
        _ln(_mb.p, _mb.R, [(-16.5, 1.5, 35.5), (-16.5, 1.5, 41)], 2.2, 0x111111), _ln(_mb.p, _mb.R, [(-16.5, 1.5, 41), (-16.5, 1.5, 47)], 1.2, 0x111111)]
for _x, _c in ((-21.5, 0xef4444), (21.5, 0x38a3ff)):   # 보드 L(로컬 -x = 세계 +X = 로봇 왼쪽) 빨강, R 파랑
    _o = 1 if _x > 0 else -1
    for _dz, _wc in ((1.25, 0x111111), (-1.25, 0xf2f2f2)):
        _w22.append(_ln(_mb.p, _mb.R, [(_x, 6, -7.5 + _dz), (_x, 9.5, -7.5 + _dz)], 1.2, 0x222222))
        _w22.append(_ln(_mb.p, _mb.R, [(_x, 9.5, -7.5 + _dz), (_x, 14, -7.5 + _dz), (_x + 5 * _o, 17, -7.5 + _dz)], 0.9, _wc))
    _w22.append(_ln(_mb.p, _mb.R, [(_x, 8, -10), (_x, 8, -5)], 1.5, _c))   # 색 띠(2핀 줄 = 로컬 z)
for _q in [q for q in s1.parts if q.n == "DC모터"]:   # 모터 쪽 토막 선은 부품에 있다 — 끝에 같은 색 띠만(왼쪽 = 뒤집은 뒤 X>0)
    _p, _R = stepchecks_meta.pose_at(A, _q, 22)
    _w22.append(_ln(_p, _R, [(27, -14, -2.6), (27, -14, 2.6)], 1.8, 0xef4444 if (_p + _R @ np.array([27.0, -14.0, 0.0]))[0] > 0 else 0x38a3ff))
s22.kw["bands"] = A.meta["finalBands"] + _w22
A.meta["finalBands"] = s22.kw["bands"]
A.meta["finalSlot"] = 0
s22.cam = (-0.9, 0.75, False, None, None, None); s22.camSrc = "eye"   # 화면으로 고른 책 22번 눈 카메라: 버튼·BAT 줄이 왼쪽 위, 다리가 오른쪽 아래
import stepchecks_meta; stepchecks_meta.apply(A, "met11")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
# 완성 자세(책 완성 사진): 건전지 케이스가 구동축보다 뒤라 뒤가 내려앉는다 — 큰기어(바닥)와 케이스 밑 5볼트가 함께 바닥에 닿을 때까지 구동축(y=23·z=-30) 둘레로 앞을 든다(약 44°, 45° 브라켓의 메인보드가 거의 수평).
_piv = np.array((0.0, float(_gs6[0].p[1]), -30.0))
_low = [p + R @ (np.array(q.conn["size"], float) / 2 * np.array(s)) - _piv for q in A.parts if q.n in ("5볼트", "건전지 케이스", "135브라켓")
        for p, R in [tuple(np.array(v, float) for v in stepchecks_meta.pose_at(A, q, 22))] if p[2] < -60 for s in np.ndindex(2, 2, 2) for s in [np.array(s) * 2 - 1]]
_lo, _hi = 0.0, 60.0
for _i in range(40):
    _th = (_lo + _hi) / 2
    _lo, _hi = (_th, _hi) if min((rot_x(-_th) @ c)[1] for c in _low) + _piv[1] > 0 else (_lo, _th)
_Mx = rot_x(-_th)
A.meta["xform"] = [{"at": len(A.steps) + 1, "m": [[round(float(v), 6) for v in r] for r in _Mx], "t": [round(float(v), 2) for v in _piv - _Mx @ _piv]}]
print("완성 기울임(도):", round(float(_th), 1))
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.meta["lift"].pop("23", None)   # 완성은 올림 0: 큰기어·5볼트가 y=0(계산). floor_lift_all 은 기운 큰기어(원판)를 상자로 재서 10mm 를 잘못 올린다(도구 틈)
_ly = asmlib._view_low(A, 22)[0];A.meta["lift"]["22"] = float(np.ceil(-_ly))   # 22번은 새 부품이 없어 자기 높이만 올린다(앞 번호의 큰 올림을 이어받지 않는다)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met11_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met11_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
