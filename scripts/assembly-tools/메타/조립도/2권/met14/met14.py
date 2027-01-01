# 메타 2권 축구로봇 드리블(교재 35~41쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 25개 종류):
#   메인프레임 1
#   20서포트 4
#   너트 39
#   22브라켓 5
#   30서포트 2
#   5볼트 26
#   135브라켓 4
#   8볼트 36
#   323프레임 1
#   DC모터 2
#   315프레임 5
#   37프레임 2
#   10서포트 2
#   작은바퀴 2
#   데코바퀴 2
#   모터볼트 2
#   115프레임 1
#   모터 혼 1
#   39브라켓 1
#   서보모터 1
#   5서포트 2
#   LED 1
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

A = Asm("met-2-met14", "축구로봇 드리블", "교재 35~41쪽 · 축구로봇 드리블 (1~20단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="리모컨은 조립하지 않는 부품이에요. 번호 조립은 아직 시작 전이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met14_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met14_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 35, 2: 35, 3: 35, 4: 36, 5: 36, 6: 36, 7: 37, 8: 37, 9: 37, 10: 38, 11: 38, 12: 38, 13: 39, 14: 39, 15: 39, 16: 40, 17: 40, 18: 40, 19: 41, 20: 41}
_USED = {1: '메인프레임 1, 20서포트 4, 너트 4', 2: '22브라켓 1, 30서포트 2, 5볼트 2', 3: '135브라켓 2, 8볼트 4, 너트 4', 4: '323프레임 1, 8볼트 4, 너트 4', 5: 'DC모터 1, 315프레임 1, 37프레임 1, 8볼트 4, 너트 4', 6: '22브라켓 2, 5볼트 4', 7: '5볼트 4', 8: 'DC모터 1, 37프레임 1, 315프레임 1, 8볼트 4, 너트 4', 9: '22브라켓 2, 5볼트 4', 10: '5볼트 4', 11: '315프레임 1, 10서포트 1, 8볼트 4, 너트 5', 12: '315프레임 1, 10서포트 1, 8볼트 4, 너트 5', 13: '작은바퀴 2, 데코바퀴 2, 5볼트 2, 모터볼트 2', 14: '115프레임 1, 모터 혼 1, 39브라켓 1, 5볼트 2, 8볼트 1, 너트 1', 15: '315프레임 1, 135브라켓 2, 8볼트 6, 너트 6', 16: '서보모터 1, 8볼트 1', 17: '5볼트 2', 18: '5서포트 2, LED 1, 5볼트 2, 너트 2', 19: '건전지 케이스 1, 메인보드1 1, 8볼트 4', 20: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 1, 5: 2, 6: 2, 7: 1, 8: 3, 9: 3, 10: 1, 11: 1, 12: 1, 13: 1, 14: 4, 15: 4, 16: 4, 17: 1, 18: 1, 19: 1, 20: 1}
_HIST = {5: '새 묶음(한쪽 바퀴 팔)은 창고 2에서 시작', 7: '창고 2의 모터 팔을 불러와 창고 1 몸통과 합침', 8: '새 묶음(반대쪽 바퀴 팔)은 창고 3에서 시작', 10: '창고 3의 모터 팔을 불러와 창고 1 몸통과 합침', 14: '새 묶음(드리블 발)은 창고 4에서 시작', 17: '창고 4의 발 묶음을 불러와 창고 1 몸통과 합침'}
for _n in range(1, 21):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# 좌표: 앞 +Z(서보·드리블 발), 왼쪽 +X. 메인프레임은 긴 변(열 1~12)이 X, 행 A 가 -Z·행 H 가 +Z (책 1열 = -X). 책 구멍 이름 → id: A3=h107, A10=h115, G3=h16, G10=h24, H8=h9, H9=h10
def _cols(x, y, z): return np.column_stack([x, y, z]).astype(float)
R_UPSIDE = _cols((1, 0, 0), (0, -1, 0), (0, 0, -1))     # X축 180°: 너트 넓은 면이 위, 볼트 나사가 위, 서포트 수나사가 위
# ── 1 ── 교재 35쪽: 메인프레임 A3·A10·G3·G10 에 20서포트 4 를 위에서(수나사 아래), 판 아래에서 너트 4
s1 = A.steps[0]; s1.kw.pop("noPart", None); s1.note = "[교재 1] 메인프레임의 링 4곳에 20서포트 4개를 세우고 아래에서 너트 4개로 조여요."
mf = s1.place("메인프레임", np.eye(3), (0, 1, 0))
for _h in ("h107", "h115", "h16", "h24"):
    _sp = s1.attach("20서포트", np.eye(3), {"p1": (mf, _h)}, joinOrder=1)
    s1.place_rest("너트", R_UPSIDE, "h1", mf, _h, toward=(0, -1, 0), via=(_sp, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)
s1.cam = (0.19, 0.66, False, None, None, None); s1.camSrc = "fit"
# ── 2 ── 교재 35쪽: 30서포트 2(수나사 위)를 H8·H9 위에 세우고(판 아래 5볼트 2), 그 위에 22브라켓(가로 날개 구멍 2, 세운 면은 -X·위로). 책 ① 브라켓 → 서포트, ② 판
s2 = A.steps[1]; s2.kw.pop("noPart", None); s2.note = "[교재 2] ① 30서포트 2개의 나사 끝에 22브라켓을 끼우고 ② 메인프레임의 링 2곳 위에 세운 뒤 아래에서 5볼트 2개로 조여요."
_bt = [s2.attach("5볼트", R_UPSIDE, {"p1": (mf, _h)}, joinOrder=3) for _h in ("h9", "h10")]
_sp2 = [s2.recv("30서포트", R_UPSIDE, {"h1": (_b, "p1")}, dir=[0, 1, 0], against=(mf, _h), holeThick=True, joinOrder=1) for _b, _h in zip(_bt, ("h9", "h10"))]
br2 = s2.recv("22브라켓", _cols((-1, 0, 0), (0, 1, 0), (0, 0, -1)), {"h1": (_sp2[0], "p1"), "h2": (_sp2[1], "p1")}, dir=[0, 1, 0], joinOrder=2, faceFromHole=True)
s2.cam = (0.23, 0.70, False, None, None, None); s2.camSrc = "fit"
# ── 3 ── 교재 35쪽: 135브라켓 2 를 판 뒤(-Z) 가장자리 밑에. 3구 날개(평평)의 양 끝 h3·h5 = 판 A4·B4(x=-25) / A9·B9(x=+25) 구멍(10mm 간격), 2구 날개는 뒤·아래 45°. 8볼트 4(위) + 너트 4(밑)
s3 = A.steps[2]; s3.kw.pop("noPart", None); s3.note = "[교재 3] 메인프레임 뒤쪽 끝 밑에 135브라켓 2개를 대고, 위에서 8볼트 4개를 넣어 아래에서 너트 4개로 조여요."
_a = np.sqrt(0.5); _n = np.array((0.0, _a, -_a))   # _n = 2구 날개의 바깥(뒤·위) 면 방향
_u3, _n3 = np.array((-_a, _a, 0)), np.array((_a, _a, 0))   # 135브라켓 부품 좌표: 3구 날개 방향 · 면 법선
R135 = _cols((0, 0, 1), (0, -1, 0), (1, 0, 0)) @ _cols(_u3, _n3, np.cross(_u3, _n3)).T   # 3구 날개 = 판 밑(+Z 로), 2구 날개 = 뒤·아래
br135 = []
for _ha, _hb in (("h114", "h101"), ("h108", "h95")):     # (A, B) 구멍: +X 쪽(9열), -X 쪽(4열)
    _bs = [s3.attach("8볼트", np.eye(3), {"p1": (mf, _h)}, joinOrder=1) for _h in (_ha, _hb)]
    br135.append(s3.recv("135브라켓", R135, {"h3": (_bs[0], "p1"), "h5": (_bs[1], "p1")}, dir=[0, -1, 0], against=(mf, _ha), holeThick=True, joinOrder=2))
    for _b in _bs: s3.recv("너트", R_UPSIDE, {"h1": (_b, "p1")}, joinOrder=3)
s3.cam = (2.91, 0.69, False, None, None, None); s3.camSrc = "fit"
# ── 4 ── 교재 36쪽: 323프레임(긴 변 X, 1열 = +X)을 두 브라켓 2구 날개의 바깥(뒤·위)에. 7열·17열의 두 줄(10mm) = 날개 구멍 h1·h2. 8볼트 4(바깥) + 너트 4(안)
s4 = A.steps[3]; s4.kw.pop("noPart", None); s4.note = "[교재 4] 두 브라켓에 323프레임을 뒤에서 대고, 바깥에서 8볼트 4개를 넣어 안쪽에서 너트 4개로 조여요."
R323 = _cols((-1, 0, 0), _n, np.cross((-1, 0, 0), _n))
_h1 = br135[0].hole("h1")
fr323 = s4.place_next("323프레임", R323, "h53", br135[0], "h1", offset=tuple(_n * (_h1["len"] + 2) / 2), dir=list(_n), joinOrder=1)   # h53 = 7열 안쪽 줄
R_B4 = _cols((1, 0, 0), _n, np.cross((1, 0, 0), _n)); R_N4 = _cols((1, 0, 0), -_n, np.cross((1, 0, 0), -_n))   # 볼트 머리 바깥 / 너트 넓은 면이 브라켓 쪽
for _h in ("h53", "h7", "h63", "h17"):   # 7열(+X 브라켓) 두 줄, 17열(-X 브라켓) 두 줄
    _b = s4.attach("8볼트", R_B4, {"p1": (fr323, _h)}, joinOrder=2)
    s4.recv("너트", R_N4, {"h1": (_b, "p1")}, joinOrder=3)
s4.cam = (2.91, 0.69, False, None, None, None); s4.camSrc = "fit"

# ── 5 ── 교재 36쪽: 왼쪽(+X) 바퀴 팔(창고 2). DC모터 축 +X·선 뒤(-Z). 날개 안쪽(-X)에 315프레임(앞)·37프레임(뒤)의 끝 열 1·3줄, 8볼트 4(바깥) + 너트 4(안)
s5 = A.steps[4]; s5.kw.pop("noPart", None); s5.note = "[교재 5] DC모터 날개 안쪽에 앞으로 315프레임, 뒤로 37프레임을 대고, 바깥에서 8볼트 4개를 넣어 안쪽에서 너트 4개로 조여요."
R_MOT = _cols((0, 0, -1), (1, 0, 0), (0, -1, 0))   # 긴 변(귀) 앞뒤, 육각 축 +X, 선은 뒤·안쪽
R_FRX = _cols((0, 0, 1), (1, 0, 0), (0, 1, 0))     # 선 프레임: 긴 변 Z, 3줄은 위아래, 앞면 +X
R_BX = _cols((0, -1, 0), (1, 0, 0), (0, 0, 1)); R_NX = _cols((0, 1, 0), (-1, 0, 0), (0, 0, 1))   # 볼트 머리 +X / 너트 넓은 면 +X
mo5 = s5.place("DC모터", R_MOT, (0, partlib.get("DC모터")["size"][2] / 2, 0))
arm = []
for _nm, _ears, _holes in (("315프레임", ("h3", "h2"), ("h1", "h31")), ("37프레임", ("h5", "h4"), ("h7", "h21"))):   # (모터 날개 위·아래) ↔ (프레임 끝 열 1·3줄)
    _bs = [s5.attach("8볼트", R_BX, {"p1": (mo5, _e)}, joinOrder=2) for _e in _ears]
    _fr = s5.recv(_nm, R_FRX, {_holes[0]: (_bs[0], "p1"), _holes[1]: (_bs[1], "p1")}, dir=[-1, 0, 0], against=(mo5, _ears[0]), holeThick=True, joinOrder=1)
    for _b in _bs: s5.recv("너트", R_NX, {"h1": (_b, "p1")}, joinOrder=3)
    arm.append(_fr)
s5.cam = (1.80, 0.88, False, None, None, None); s5.camSrc = "fit"
# ── 6 ── 교재 36쪽: 22브라켓 2를 프레임 안쪽에(모터 쪽 끝 열에서 셋째 열, z=±35 = 7번 메인프레임 A·H 줄). 세운 면이 프레임에, 위 날개는 안쪽(-X). 바깥에서 5볼트 4
s6 = A.steps[5]; s6.kw.pop("noPart", None); s6.note = "[교재 6] 두 프레임 안쪽에 22브라켓 2개를 날개가 위·안쪽으로 가게 대고, 바깥에서 5볼트 4개로 조여요(너트 없음)."
R22W = _cols((1, 0, 0), (0, -1, 0), (0, 0, -1))
for _fr, _holes in zip(arm, (("h3", "h33"), ("h5", "h19"))):
    _bs = [s6.attach("5볼트", R_BX, {"p1": (_fr, _h)}, joinOrder=2) for _h in _holes]
    s6.recv("22브라켓", R22W, {"h3": (_bs[0], "p1"), "h4": (_bs[1], "p1")}, dir=[-1, 0, 0], against=(_fr, _holes[0]), holeThick=True, joinOrder=1)
s6.cam = (1.80, 0.88, False, None, None, None); s6.camSrc = "eye"   # 5번과 같은 구도(5번 fit)

# ── 7 ── 교재 37쪽: 창고 2 왼쪽 바퀴 팔을 몸통 +X 가장자리로 — 22브라켓 2 위 날개가 메인프레임 밑면 A·H 줄 끝 두 열(h13·h12, h117·h116) 아래. 위에서 5볼트 4(너트 없음)
s7 = A.steps[6]; s7.kw.pop("noPart", None); s7.note = "[교재 7] 바퀴 팔의 22브라켓 날개를 메인프레임 왼쪽 가장자리 밑에 대고, 위에서 5볼트 4개로 조여요(너트 없음)."
_brf, _brb = [q for q in s6.parts if q.n == "22브라켓"]   # 앞(+Z)·뒤
_bolts = [s7.attach("5볼트", np.eye(3), {"p1": (mf, _h)}, joinOrder=2) for _h in ("h13", "h12", "h117", "h116")]
_w, _m = _brf.hole("h1"), mf.hole("h13")
_sh7 = _m["pos"] - _w["pos"]; _sh7[1] -= (_m["len"] + _w["len"]) / 2; _sh7[2] = 0.0   # 날개 구멍 h1 → 판 h13 바로 밑에 닿게
_arm7 = list(s5.parts) + list(s6.parts)
_hv7 = round(float(mf.p[0] + mf.conn["size"][0] / 2 - (_brf.hole("h2")["pos"][0] + _sh7[0]) + 20), 1)   # 날개가 판 밖으로 다 빠지는 거리 + 20
s7.move_made(Group("왼쪽 바퀴 팔", _arm7), np.eye(3), pivot=(0, 0, 0), shift=tuple(float(v) for v in _sh7), dir=[1, 0, 0], hover=_hv7, group="왼쪽 바퀴 팔", marks="auto", recv=(_brf, _brb))
s7.cam = (2.00, 0.90, False, None, None, None); s7.camSrc = "fit"
# ── 8 ── 교재 37쪽: 오른쪽(-X) 바퀴 팔(창고 3) — 5번의 거울. DC모터 축 -X·선 뒤(-Z), 315프레임(앞)·37프레임(뒤)은 날개 안쪽(+X), 8볼트 4(바깥 -X) + 너트 4(안)
s8 = A.steps[7]; s8.kw.pop("noPart", None); s8.note = "[교재 8] 반대쪽 DC모터 날개 안쪽에 앞으로 315프레임, 뒤로 37프레임을 대고, 바깥에서 8볼트 4개를 넣어 안쪽에서 너트 4개로 조여요."
R_MOT8 = _cols((0, 0, -1), (-1, 0, 0), (0, 1, 0))   # 육각 축 -X, 선은 뒤·안쪽
R_FRX8 = _cols((0, 0, 1), (-1, 0, 0), (0, -1, 0))   # 긴 변 Z, 앞면 -X
mo8 = s8.place("DC모터", R_MOT8, (0, partlib.get("DC모터")["size"][2] / 2, 0))
arm8 = []
for _nm, _ears, _holes in (("315프레임", ("h2", "h3"), ("h31", "h1")), ("37프레임", ("h4", "h5"), ("h21", "h7"))):
    _bs = [s8.attach("8볼트", R_NX, {"p1": (mo8, _e)}, joinOrder=2) for _e in _ears]
    _fr = s8.recv(_nm, R_FRX8, {_holes[0]: (_bs[0], "p1"), _holes[1]: (_bs[1], "p1")}, dir=[1, 0, 0], against=(mo8, _ears[0]), holeThick=True, joinOrder=1)
    for _b in _bs: s8.recv("너트", R_BX, {"h1": (_b, "p1")}, joinOrder=3)
    arm8.append(_fr)
s8.cam = (-1.64, 1.00, False, None, None, None); s8.camSrc = "fit"

# ── 9 ── 교재 37쪽: 22브라켓 2를 오른쪽 팔 프레임 안쪽(+X)에 — 6번의 거울(모터 쪽 끝에서 셋째 열, 1·3줄). 세운 면이 프레임에, 위 날개는 안쪽(+X). 바깥(-X)에서 5볼트 4
s9 = A.steps[8]; s9.kw.pop("noPart", None); s9.note = "[교재 9] 반대쪽 바퀴 팔의 두 프레임 안쪽에 22브라켓 2개를 날개가 위·안쪽으로 가게 대고, 바깥에서 5볼트 4개로 조여요(너트 없음)."
R22E = _cols((-1, 0, 0), (0, -1, 0), (0, 0, 1))
for _fr, _holes in zip(arm8, (("h33", "h3"), ("h19", "h5"))):   # (윗줄, 아랫줄)
    _bs = [s9.attach("5볼트", R_NX, {"p1": (_fr, _h)}, joinOrder=2) for _h in _holes]
    s9.recv("22브라켓", R22E, {"h3": (_bs[0], "p1"), "h4": (_bs[1], "p1")}, dir=[1, 0, 0], against=(_fr, _holes[0]), holeThick=True, joinOrder=1)
s9.cam = (-1.76, 0.99, False, None, None, None); s9.camSrc = "fit"

# ── 10 ── 교재 38쪽: 창고 3 오른쪽 바퀴 팔을 몸통 -X 가장자리로 — 7번의 거울. 22브라켓 2 위 날개가 메인프레임 밑면 A·H 줄 끝 두 열(h105·h106, h1·h2) 아래. 위에서 5볼트 4(너트 없음)
s10 = A.steps[9]; s10.kw.pop("noPart", None); s10.note = "[교재 10] 반대쪽 바퀴 팔의 22브라켓 날개를 메인프레임 오른쪽 가장자리 밑에 대고, 위에서 5볼트 4개로 조여요(너트 없음)."
_brf8, _brb8 = [q for q in s9.parts if q.n == "22브라켓"]   # 앞(+Z)·뒤
_bolts10 = [s10.attach("5볼트", np.eye(3), {"p1": (mf, _h)}, joinOrder=2) for _h in ("h1", "h2", "h105", "h106")]
_w10 = min((_brf8.hole(_i) for _i in ("h1", "h2")), key=lambda _o: _o["pos"][0]); _m10 = mf.hole("h1")   # 바깥(-X) 날개 구멍 → 판 h1 바로 밑에 닿게
_sh10 = _m10["pos"] - _w10["pos"]; _sh10[1] -= (_m10["len"] + _w10["len"]) / 2; _sh10[2] = 0.0
_arm10 = list(s8.parts) + list(s9.parts)
_in10 = max(_brf8.hole(_i)["pos"][0] for _i in ("h1", "h2"))
_hv10 = round(float(_in10 + _sh10[0] - (mf.p[0] - mf.conn["size"][0] / 2) + 20), 1)   # 날개가 판 밖으로 다 빠지는 거리 + 20
s10.move_made(Group("오른쪽 바퀴 팔", _arm10), np.eye(3), pivot=(0, 0, 0), shift=tuple(float(v) for v in _sh10), dir=[-1, 0, 0], hover=_hv10, group="오른쪽 바퀴 팔", marks="auto", recv=(_brf8, _brb8))
s10.cam = (-1.97, 0.74, False, None, None, None); s10.camSrc = "fit"

# ── 11 ── 교재 38쪽: 오른쪽(-X) 팔 315프레임 앞 바깥에 315프레임 1개를 덧댄다(링: 새 판 1·7열 1·3줄 ↔ 기존 9·15열 1·3줄), 8볼트 4(바깥)+너트 4(안). 새 판 13열 아랫줄에 10서포트(바깥)+너트(안)
s11 = A.steps[10]; s11.kw.pop("noPart", None); s11.note = "[교재 11] 오른쪽 팔 앞 끝 바깥에 315프레임을 덧대고 8볼트 4개와 너트 5개로 조여요. 앞쪽 아랫줄의 10서포트도 너트로 조여요."
_o8 = arm8[0].hole("h9")   # 기존 팔 9열 아랫줄 = 새 판 1열 아랫줄(h1)
ext8 = s11.place_next("315프레임", R_FRX8, "h1", arm8[0], "h9", offset=(-_o8["len"], 0, 0), dir=[-1, 0, 0], joinOrder=1)
for _h in ("h1", "h31", "h7", "h37"):   # 새 판 1·7열 아랫줄·윗줄
    _b = s11.attach("8볼트", R_NX, {"p1": (ext8, _h)}, joinOrder=2)
    s11.recv("너트", R_BX, {"h1": (_b, "p1")}, joinOrder=3)
_sp11 = s11.attach("10서포트", R_NX, {"p1": (ext8, "h13")}, joinOrder=2)   # 13열 아랫줄, 서포트는 바깥
s11.place_rest("너트", R_BX, "h1", ext8, "h13", toward=(1, 0, 0), via=(_sp11, "p1"), dir=[1, 0, 0], recv=True, joinOrder=3)
s11.cam = (-1.61, 0.96, False, None, None, None); s11.camSrc = "fit"
# ── 12 ── 교재 38쪽: 왼쪽(+X) 팔에 11번의 거울(윗줄이 h1, 아랫줄이 h31)
s12 = A.steps[11]; s12.kw.pop("noPart", None); s12.note = "[교재 12] 왼쪽 팔 앞 끝 바깥에도 같은 방법으로 315프레임을 덧대고 8볼트 4개와 너트 5개로 조여요. 앞쪽 아랫줄의 10서포트도 너트로 조여요."
_o5 = arm[0].hole("h9")   # 기존 팔 9열 윗줄 = 새 판 1열 윗줄(h1)
ext5 = s12.place_next("315프레임", R_FRX, "h1", arm[0], "h9", offset=(_o5["len"], 0, 0), dir=[1, 0, 0], joinOrder=1)
for _h in ("h1", "h31", "h7", "h37"):
    _b = s12.attach("8볼트", R_BX, {"p1": (ext5, _h)}, joinOrder=2)
    s12.recv("너트", R_NX, {"h1": (_b, "p1")}, joinOrder=3)
_sp12 = s12.attach("10서포트", R_BX, {"p1": (ext5, "h43")}, joinOrder=2)   # 13열 아랫줄(왼쪽 판은 h31 줄이 아랫줄)
s12.place_rest("너트", R_NX, "h1", ext5, "h43", toward=(-1, 0, 0), via=(_sp12, "p1"), dir=[-1, 0, 0], recv=True, joinOrder=3)
s12.cam = (1.61, 0.97, False, None, None, None); s12.camSrc = "fit"

# ── 13 ── 교재 39쪽: DC모터 두 축에 작은바퀴(살 3·작은 구멍 6 면 = +y 가 바깥)를 끼우고 모터볼트 2, 앞 양 팔 끝 10서포트에 데코바퀴(육각 홈 -y 가 안쪽)를 씌우고 5볼트 2.
s13 = A.steps[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 뒤의 DC모터 축에 작은바퀴를 끼워 모터볼트로, 앞의 10서포트에 데코바퀴를 씌워 5볼트로 조여요. 양쪽 똑같이 해요."
for _mo, _d in ((mo5, 1), (mo8, -1)):
    s13.recv("작은바퀴", _mo.R, {"h1": (_mo, "p1")}, dir=[_d, 0, 0], joinOrder=1)
    s13.attach("모터볼트", _mo.R, {"p1": (_mo, "h1")}, joinOrder=2)
for _sp, _f, _h, _R in ((_sp12, ext5, "h43", R_BX), (_sp11, ext8, "h13", R_NX)):
    _bt = s13.attach("5볼트", _R, {"p1": (_sp, "h1")}, joinOrder=2)
    s13.recv("데코바퀴", _R, {"h1": (_bt, "p1")}, dir=[1 if _R is R_BX else -1, 0, 0], against=(_f, _h), holeThick=True, joinOrder=1)
s13.cam = (1.05, 0.83, False, None, None, None); s13.camSrc = "fit"

# ── 14 ── 교재 39쪽: 드리블 발 팔(창고 4). 115프레임(1열 = -Z) 뒤(+X)에 모터 혼(3열 h1 = 혼 h1, 1열 = 혼 축 구멍)과 39브라켓(3구 날개 = 13·15열, 9구 면은 위에서 뒤 +X). 볼트 머리 -X, 8볼트 1+너트 1, 5볼트 2(39브라켓 3구 날개에 나사산)
s14 = A.steps[13]; s14.kw.pop("noPart", None); s14.note = "[교재 14] 115프레임 뒤에 모터 혼을 대고 3열에 8볼트와 너트로, 39브라켓을 13·15열에 5볼트 2개로 조여요."
R115 = _cols((0, 0, 1), (-1, 0, 0), (0, -1, 0))     # 긴 변 Z(1열 = -Z), 홀 축 X
R_HORN = _cols((0, 0, -1), (1, 0, 0), (0, -1, 0))   # 긴 변 Z(축 구멍 -Z 쪽), 육각 주머니 +X(서보 쪽), 턱 -X(프레임 쪽)
R39 = _cols((-1, 0, 0), (0, -1, 0), (0, 0, 1))      # 3구 날개가 아래로(프레임 뒤에), 9구 면은 위에서 +X 로
fr115 = s14.place("115프레임", R115, (0, 4, 0))
_b14 = s14.attach("8볼트", R_NX, {"p1": (fr115, "h3")}, joinOrder=2)
horn = s14.recv("모터 혼", R_HORN, {"h1": (_b14, "p1")}, dir=[1, 0, 0], against=(fr115, "h3"), holeThick=True, joinOrder=1)
s14.recv("너트", R_BX, {"h1": (_b14, "p1")}, joinOrder=3)
_b39 = [s14.attach("5볼트", R_NX, {"p1": (fr115, _h)}, joinOrder=2) for _h in ("h13", "h15")]
br39 = s14.recv("39브라켓", R39, {"h12": (_b39[0], "p1"), "h10": (_b39[1], "p1")}, dir=[1, 0, 0], against=(fr115, "h13"), holeThick=True, joinOrder=1)
s14.cam = (-1.57, 1.12, False, None, None, None); s14.camSrc = "fit"

# ── 15 ── 교재 39쪽: 39브라켓 9구 면(가운데 줄 h4·h6) 위에 315프레임(발 판, 긴 변 X, 8열 A·C), 판 밑 양 끝(B1·B3, B13·B15)에 135브라켓 2(2구 면이 판에, 3구 날개는 바깥 위). 8볼트 6(위)+너트 6(밑)
s15 = A.steps[14]; s15.kw.pop("noPart", None); s15.note = "[교재 15] 39브라켓 위에 315프레임을 얹고 양 끝 밑에 135브라켓 2개를 대고, 위에서 8볼트 6개를 넣어 아래에서 너트 6개로 조여요."
R315F = _cols((-1, 0, 0), (0, 1, 0), (0, 0, -1))     # 긴 변 X(1열 = +X)
_h6 = br39.hole("h6")
foot = s15.place_next("315프레임", R315F, "h8", br39, "h6", offset=(0, (_h6["len"] + 2) / 2, 0), dir=[0, 1, 0], joinOrder=1)
for _h in ("h8", "h38"):   # 8열 A·C = 39브라켓 9구 면 가운데 줄
    _b = s15.attach("8볼트", np.eye(3), {"p1": (foot, _h)}, joinOrder=2)
    s15.recv("너트", R_UPSIDE, {"h1": (_b, "p1")}, joinOrder=3)
for _R, _pairs in ((_cols((-1, 0, 0), (0, 1, 0), (0, 0, -1)), (("h16", "h1"), ("h18", "h2"))), (np.eye(3), (("h30", "h1"), ("h28", "h2")))):   # (315 B줄 구멍, 135 2구 면 구멍): +X 끝, -X 끝
    _bs = [s15.attach("8볼트", np.eye(3), {"p1": (foot, _f)}, joinOrder=2) for _f, _ in _pairs]
    s15.recv("135브라켓", _R, {_pairs[0][1]: (_bs[0], "p1"), _pairs[1][1]: (_bs[1], "p1")}, dir=[0, -1, 0], against=(foot, _pairs[0][0]), holeThick=True, joinOrder=1)
    for _b in _bs: s15.recv("너트", R_UPSIDE, {"h1": (_b, "p1")}, joinOrder=3)
s15.cam = (-2.67, 0.88, False, None, None, None); s15.camSrc = "fit"

# ── 16 ── 교재 40쪽: 서보모터(라벨·축 면 -X, 긴 변 Z, 선 +Z)의 축(p1)에 모터 혼 육각 주머니(h3)를 끼우고 115프레임 1열에서 8볼트 1. 영점 각도 = 책 16 그림(팔이 수평에서 아래로 약 57°, 앞 +Z 쪽)
s16 = A.steps[15]; s16.kw.pop("noPart", None); s16.note = "[교재 16] 영점을 잡은 서보모터 축에 드리블 발의 모터 혼을 그림의 각도로 끼우고 8볼트로 조여요."
_a = fr115.hole("h1")["pos"]     # 서보 축이 될 자리(115프레임 1열)
_t = np.radians(57); Rx57 = _cols((1, 0, 0), (0, np.cos(_t), np.sin(_t)), (0, -np.sin(_t), np.cos(_t)))
s16.move_made(A.group("드리블 발", s14.parts + s15.parts), Rx57, pivot=_a, hover=0.01, noGuide=True)
R_SV = _cols((0, 0, 1), (-1, 0, 0), (0, -1, 0))     # 축(로컬 +y) = -X, 긴 변(로컬 x) = +Z, 귀 구멍 3개가 위아래
sv = s16.attach("서보모터", R_SV, {"p1": (horn, "h3")}, joinOrder=1)
s16.attach("8볼트", R_NX, {"p1": (fr115, "h1")}, joinOrder=2)
s16.cam = (-1.42, 1.08, False, None, None, None); s16.camSrc = "eye"

# ── 17 ── 교재 40쪽: 창고 4 드리블 발(14~16번)을 몸통 앞 22브라켓(2번)으로. 책처럼 앞(+Z)에서 밀어 옴(-X 로 띄우면 135브라켓이 앞 데코바퀴를 뚫는다). 서보 뒤쪽 귀 h2·h3 ↔ 브라켓 세운 판 h3·h4, -X 에서 5볼트 2(귀를 지나 브라켓에 나사, 너트 없음)
s17 = A.steps[16]; s17.kw.pop("noPart", None); s17.note = "[교재 17] 드리블 발의 서보모터 뒤쪽 귀를 몸통 앞 22브라켓의 세운 판에 대고, 바깥에서 5볼트 2개로 조여요(너트 없음)."
_h2, _b3 = sv.hole("h2"), br2.hole("h3")
_sh17 = _b3["pos"] - _b3["dir"] * (_b3["len"] + _h2["len"]) / 2 - _h2["pos"]   # 귀 h2 를 브라켓 h3 에 면 맞춤(-X 쪽)
_foot = list(s14.parts) + list(s15.parts) + list(s16.parts)
s17.move_made(Group("드리블 발", _foot), np.eye(3), pivot=(0, 0, 0), shift=tuple(float(v) for v in _sh17), dir=[0, 0, 1], hover=float(partlib.get("22브라켓")["size"][2] + _h2["len"]), group="드리블 발", marks="auto", recv=(sv,))
for _h in ("h2", "h3"):
    s17.attach("5볼트", R_NX, {"p1": (sv, _h)}, joinOrder=2, hostPose=True)
s17.cam = (-1.67, 1.24, False, None, None, None); s17.camSrc = "fit"

# ── 18 ── 교재 40쪽: 뒤 323프레임 바깥면 10·14열 윗줄(A)에 5서포트 2(수나사를 판에 꽂고 안쪽에서 너트), 그 끝에 LED센서(구멍 5 의 양 끝, 핀 쪽은 아래)를 대고 5볼트 2
# ⚠ 부품 DB 의 LED 는 연결점이 비어 있어 결합할 수 없다(있는 부품 행은 사용자 허락 없이 고치지 않는다). 구멍 5(STL 실측: ±y 관통 r1.5 len 2, x -10·-5·0·5·10, z 10)를 DB 에 등록한 뒤 다시 빌드하면 LED·5볼트 2·LED 선이 자동으로 들어간다
_LED_OK = bool(partlib.get("LED")["holes"])
s18 = A.steps[17]; s18.kw.pop("noPart", None); s18.note = "[교재 18] 뒤쪽 긴 프레임의 10번·14번 구멍에 5서포트 2개를 꽂아 안쪽에서 너트로 조이고, LED센서를 핀이 아래로 가게 대고 5볼트 2개로 조여요."
R_LED = _cols((1, 0, 0), _n, np.cross((1, 0, 0), _n))     # 인쇄면(로컬 +y) = 바깥, 구멍 줄(로컬 +z) = 위
_sp18 = []
for _h in ("h56", "h60"):   # 323 A줄 10열(+X)·14열(-X)
    _sp = s18.attach("5서포트", R_B4, {"p1": (fr323, _h)}, joinOrder=1)
    s18.place_next("너트", R_N4, "h1", fr323, _h, offset=tuple(-_n * (fr323.hole(_h)["len"] + partlib.get("너트")["holes"][0]["len"]) / 2), dir=list(-_n), joinOrder=2, recv=True, marks=[rnd(_sp.peg("p1")["pos"] + _sp.peg("p1")["dir"] * _sp.peg("p1")["len"] / 2)])   # 안내점 = 서포트 수나사 끝(연결점에서 계산, place_rest via 와 같은 식)
    _sp18.append(_sp)
led = None
if _LED_OK:
    _s1h = _sp18[0].hole("h1")
    led = s18.place_next("LED", R_LED, "h5", _sp18[0], "h1", offset=tuple(_n * (_s1h["len"] + 2) / 2), dir=list(_n), joinOrder=3)   # h5(+X) = 10열 서포트
    for _h in ("h5", "h1"):
        s18.attach("5볼트", R_B4, {"p1": (led, _h)}, joinOrder=4)
s18.cam = (-3.14, 0.52, False, None, None, None); s18.camSrc = "fit"

# ── 19 ── 교재 41쪽: 1번 20서포트 4개 위에 건전지 케이스(날개가 위, 몸통은 서포트 사이로 아래·선은 뒤), 그 날개 위에 메인보드1(핀 헤더 앞·노란 버튼 뒤). 8볼트 4(위)
s19 = A.steps[18]; s19.kw.pop("noPart", None); s19.note = "[교재 19] 20서포트 4개 위에 건전지 케이스(선이 뒤)를 올리고 그 위에 메인보드를 겹쳐 8볼트 4개로 조여요."
_sup = [q for q in s1.parts if q.n == "20서포트"]
def _supat(sx, sz): return [q for q in _sup if np.sign(q.p[0]) == sx and np.sign(q.p[2]) == sz][0]
R_MB = _cols((-1, 0, 0), (0, 1, 0), (0, 0, -1))        # 핀 헤더 +Z(앞)·버튼 -Z(뒤), 로컬 -x(왼쪽 모터 L) = 세계 +X
_sp19 = _supat(-1, -1)
case = s19.place_next("건전지 케이스", R_UPSIDE, "h1", _sp19, "h1", offset=(0, (_sp19.hole("h1")["len"] + partlib.get("건전지 케이스")["holes"][0]["len"]) / 2, 0), dir=[0, 1, 0], joinOrder=1)
mb = s19.place_next("메인보드1", R_MB, "h14", case, "h1", offset=(0, (case.hole("h1")["len"] + partlib.get("메인보드1")["holes"][13]["len"]) / 2, 0), dir=[0, 1, 0], joinOrder=2)
for _h in ("h1", "h13", "h14", "h26"):
    s19.attach("8볼트", np.eye(3), {"p1": (mb, _h)}, joinOrder=3)
s19.cam = (-3.14, 0.42, False, None, None, None); s19.camSrc = "fit"
# 모드 불: 교재 작동방법 6번 모드 = 1번 + 2번 불(design-assembly.js). 메타 보드 좌표 1번 칸 x -15.5, 2번 칸 x -5.5(z -15.5, 높이 6.3 — cable3_meta.mode_mark 는 큐보 좌표)
_band = lambda P, r, c: {"pts": [[round(float(v), 2) for v in q] for q in P], "closed": False, "r": r, "color": c}
_mbw = lambda x, y, z: mb.p + mb.R @ np.array([x, y, z], float)
def _modes(step, i): return [dict(_band([_mbw(x - 1.6, 6.3, -15.5), _mbw(x + 1.6, 6.3, -15.5)], 1.45, 0x29a9e0), follow="%d:%d" % (step, i)) for x in (-15.5, -5.5)]
s19.kw["bands"] = _modes(19, s19.parts.index(mb))

# ── 20 ── 교재 41쪽(위에서 본 그림, 그림 위 = +Z, 왼쪽 = +X): 선 연결(새 부품 없음). 긴 중간 선은 그리지 않고 양 끝 잭 + 짧은 선.
#   DC 왼쪽(+X) = 메인보드 L(로컬 x -21.5, 빨강), 오른쪽 = R(+21.5, 파랑), 검정 선 아래. LED → OUT1, 서보 → OUT3, 검정 선 위(= 앞 +Z). 전원 = 케이스 뒤 선 → 메인보드 뒤(버튼 쪽) 옆면.
#   ⚠ OUT1·OUT3 핀 자리는 추정: 메인보드 +X 쪽 6줄 핀(로컬 x -18.9…-10.1, z -24·-26·-28)의 바깥에서 첫째·셋째 줄(책 20 의 선 끝 위치)
s20 = A.steps[19]
s20.note = "[교재 20] 전원 케이블을 연결하고, DC모터 케이블은 같은 쪽 커넥터에 검정 선이 아래로, LED센서는 OUT1 · 서보모터는 OUT3 에 검정 선이 위로 오게 꽂아요."
def _smooth(P, n=7):
    P = [np.array(a, float) for a in P]; Q = [P[0]] + P + [P[-1]]; out = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]
_on = lambda q, v: q.p + q.R @ np.array(v, float)
cables = []
_BLK, _WHT, _IVO = 0x111214, 0xffffff, 0xe8dfc4
for _mo, _lx, _col in ((mo5, -21.5, 0xef4444), (mo8, 21.5, 0x38a3ff)):
    _sg = np.sign(_lx); _out = _mo.R @ np.array([1.0, 0, 0])
    _ends = sorted([_on(_mo, (31.0, -15.5, o)) for o in (1.44, -1.44)], key=lambda q: q[1])   # [아래, 위] — 검정 선이 아래
    for _dz, _e, _wc in ((1.3, _ends[0], _BLK), (-1.3, _ends[1], _WHT)):
        _z = -7.5 + _dz
        _w = [_mbw(_lx, 9, _z), _mbw(_lx, 13, _z), _mbw(_lx + _sg * 4, 15, _z + 5), _mbw(_lx + _sg * 7, 14, _z + 14)]
        cables += [_band([_mbw(_lx, 6, _z), _w[0]], 1.2, 0x161616), _band(_smooth(_w), 0.9, _wc), _band([_e, _e + _out * 14], 0.9, _wc)]
    cables.append(_band([_mbw(_lx, 9.2, -9.6), _mbw(_lx, 9.2, -5.4)], 1.5, _col))   # 색 띠: 2핀 줄만
    _c = _mo.p + _mo.R @ np.array([31.0, -15.5, 0]) + _out * 8; _zv = _mo.R @ np.array([0, 0, 1.0])
    cables.append(_band([_c - _zv * 2.2, _c + _zv * 2.2], 1.5, _col))
# 3핀: OUT1(LED, 초록 띠) · OUT3(서보, 주황 띠)
for _ox, _col, _go in ((-18.9, 0x22c55e, 1), (-15.4, 0xf59e0b, -1)):
    cables.append(_band([_mbw(_ox, 6.5, -26), _mbw(_ox, 12.5, -26)], 1.7, 0x111111))
    for _z, _wc in ((-28, _BLK), (-26, _IVO), (-24, _IVO)):
        cables.append(_band(_smooth([_mbw(_ox, 12.5, _z), _mbw(_ox, 17, _z), _mbw(_ox - 1, 19, _z + _go * 5), _mbw(_ox - 3, 18, _z + _go * 11)]), 0.6, _wc))
    cables.append(_band([_mbw(_ox, 13.2, -28), _mbw(_ox, 13.2, -24)], 1.3, _col))
if led:
    for _dx, _wc in ((-2.5, _BLK), (0.0, _IVO), (2.5, _IVO)):   # LED 쪽 잭(+X 핀 3개) + 짧은 선
        cables += [_band([_on(led, (11 + _dx, 3.5, -8)), _on(led, (11 + _dx, 3.5, -18))], 1.35, 0x111111),
                   _band(_smooth([_on(led, (11 + _dx, 3.5, -18)), _on(led, (11 + _dx, 4, -23)), _on(led, (11 + _dx, 8, -26))]), 0.6, _wc)]
    cables.append(_band([_on(led, (8, 5.2, -13)), _on(led, (14, 5.2, -13))], 1.2, 0x22c55e))
cables.append(_band([_on(sv, (29.0, -14.0, -3.4)), _on(sv, (29.0, -14.0, 3.4))], 1.4, 0xf59e0b))   # 서보 선(부품에 붙은 토막) 색 띠
# 전원: 메인보드 뒤 옆면 잭 + 케이스 뒤 선
_j = _mbw(-16.5, 1.5, 35.5)
cables += [_band([_j, _mbw(-16.5, 1.5, 40.5)], 2.2, 0x111111), _band(_smooth([_mbw(-16.5, 1.5, 40.5), _mbw(-16, 0, 44), _mbw(-12, -4, 46), _mbw(-8, -7, 45)]), 1.4, 0x111111)]
_cj = _on(case, (0, 0, 35.5)); _cf = case.R @ np.array([0, 0, 1.0])
cables += [_band([_cj, _cj + _cf * 5], 2.2, 0x111111), _band(_smooth([_cj + _cf * 5, _cj + _cf * 9 + (0, 1, 0), _cj + _cf * 10 + (3, 5, 0), _cj + _cf * 9 + (6, 9, 0)]), 1.4, 0x111111)]
s20.kw["bands"] = cables + _modes(19, A.steps[18].parts.index(mb)); s20.kw["madeNoPart"] = True
s20.kw["bookMark"] = {"type": "caution", "label": "DC 왼쪽 L · 오른쪽 R(검정 아래) · LED OUT1 · 서보 OUT3(검정 위)"}
s20.cam = (-3.14, 0.05, False, None, None, None); s20.camSrc = "eye"
A.meta["finalBands"] = s20.kw["bands"]
A.meta["finalSlot"] = 0

# 04 창고 정리:책 그림에 안 보이는 앞 창고 번호는 숨기고(hideMade), 합쳐서 보이는 번호는 showMade. 창고 2는 7번, 3은 10번, 4는 17번에 창고 1로 합쳐진다
for _n in range(2, 21):
    _h = {str(_m): "%d번(창고 %d)" % (_m, _SLOT[_m]) for _m in range(1, _n) if _SLOT[_m] != _SLOT[_n] and not (_SLOT[_n] == 1 and _n >= {2: 7, 3: 10, 4: 17}[_SLOT[_m]])}
    if _h: A.steps[_n - 1].kw["hideMade"] = _h
for _k, _ms in ((7, [5, 6]), (10, [8, 9]), (17, [14, 15, 16])): A.steps[_k - 1].kw["showMade"] = _ms
import stepchecks_meta; stepchecks_meta.apply(A, "met14")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
br2.extra["preJoin"] = {"order": 1, "then": 1, "hover": _sp2[0].extra["hover"]}   # 책 ①: 브라켓이 먼저 떠 있는 서포트에 끼워지고 ② 함께 내려온다
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.meta["lift"]["21"] = A.meta["lift"].get("20", 0.0)   # 완성 화면 = 20번 높이(감독.md 완성 마무리 2)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met14_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met14_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
