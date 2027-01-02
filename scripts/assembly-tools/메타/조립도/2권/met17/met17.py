# 메타 2권 로봇팔 메탈 글러브(교재 77~85쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 26개 종류):
#   메인프레임 2
#   22브라켓 6
#   39브라켓 2
#   40서포트 2
#   5볼트 32
#   8볼트 47
#   너트 56
#   315프레임 6
#   10서포트 12
#   터치센서 1
#   30서포트 2
#   3P 케이블 1
#   17프레임 5
#   모터 혼 1
#   5서포트 2
#   서보모터 1
#   37프레임 1
#   115프레임 7
#   111프레임 2
#   와셔 2
#   링크볼트 4
#   135브라켓 6
#   26브라켓 4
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

A = Asm("met-2-met17", "로봇팔 메탈 글러브", "교재 77~85쪽 · 로봇팔 메탈 글러브 (1~26단계)", camera={"target": [-70, 60, 49], "radius": 430, "theta": -0.85, "phi": 0.85},
        listNote="리모컨은 조립하지 않는 부품이에요. 3P 케이블은 부품 대신 선으로 그렸어요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met17_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met17_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 77, 2: 77, 3: 77, 4: 78, 5: 78, 6: 78, 7: 79, 8: 79, 9: 79, 10: 80, 11: 80, 12: 80, 13: 81, 14: 81, 15: 81, 16: 82, 17: 82, 18: 82, 19: 83, 20: 83, 21: 83, 22: 84, 23: 84, 24: 84, 25: 85, 26: 85}
_USED = {1: '메인프레임 1, 22브라켓 2, 39브라켓 1, 40서포트 2, 5볼트 6, 8볼트 2, 너트 2', 2: '315프레임 1, 10서포트 4, 5볼트 2', 3: '터치센서 1, 315프레임 1, 8볼트 2, 너트 2', 4: '30서포트 2, 3P 케이블 1, 너트 2', 5: '메인프레임 1, 22브라켓 2, 39브라켓 1, 5볼트 4, 8볼트 2, 너트 2', 6: '너트 2', 7: '17프레임 1, 모터 혼 1, 5서포트 2, 5볼트 2', 8: '서보모터 1, 10서포트 2, 8볼트 1, 너트 2', 9: '37프레임 1, 115프레임 1, 10서포트 2, 8볼트 2', 10: '115프레임 1, 8볼트 2, 너트 2', 11: '8볼트 2', 12: '111프레임 2, 17프레임 2, 10서포트 2, 5볼트 2, 8볼트 2, 너트 2', 13: '10서포트 2, 와셔 2, 링크볼트 2', 14: '315프레임 1, 17프레임 1, 링크볼트 1, 너트 1', 15: '135브라켓 3, 26브라켓 2, 315프레임 1, 115프레임 2, 8볼트 12, 너트 12', 16: '8볼트 4, 너트 4', 17: '너트 2', 18: '315프레임 1, 17프레임 1, 링크볼트 1, 너트 1', 19: '135브라켓 3, 26브라켓 2, 315프레임 1, 115프레임 2, 8볼트 12, 너트 12', 20: '8볼트 4, 너트 4', 21: '너트 2', 22: '115프레임 1, 22브라켓 2, 5볼트 4, 너트 2', 23: '5볼트 4', 24: '건전지 케이스 1, 5볼트 4', 25: '메인보드1 1, 5볼트 4', 26: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 2, 4: 1, 5: 3, 6: 1, 7: 4, 8: 4, 9: 5, 10: 5, 11: 4, 12: 6, 13: 4, 14: 7, 15: 8, 16: 7, 17: 4, 18: 9, 19: 10, 20: 9, 21: 4, 22: 4, 23: 1, 24: 1, 25: 1, 26: 1}
_HIST = {3: '새 묶음은 창고 2에서 시작', 4: '창고 2 묶음을 불러와 창고 1 묶음과 합침', 5: '새 묶음은 창고 3에서 시작', 6: '창고 3 묶음을 불러와 창고 1 묶음과 합침', 7: '새 묶음은 창고 4에서 시작', 9: '새 묶음은 창고 5에서 시작', 11: '창고 5 묶음을 불러와 창고 4 묶음과 합침', 12: '새 묶음은 창고 6에서 시작', 13: '창고 6 묶음을 불러와 창고 4 묶음과 합침', 14: '새 묶음은 창고 7에서 시작', 15: '새 묶음은 창고 8에서 시작', 16: '창고 8 묶음을 불러와 창고 7 묶음과 합침', 17: '창고 7 묶음을 불러와 창고 4 묶음과 합침', 18: '새 묶음은 창고 9에서 시작', 19: '새 묶음은 창고 10에서 시작', 20: '창고 10 묶음을 불러와 창고 9 묶음과 합침', 21: '창고 9 묶음을 불러와 창고 4 묶음과 합침', 23: '창고 4 묶음을 불러와 창고 1 묶음과 합침'}
for _n in range(1, 27):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# ── 04 창고 정리: 창고마다 들어 있는 번호를 따라가며 숨김(hideMade)·합침(showMade)을 정한다(책 1~26번 그림 순서) ──
_MERGE = {4: 2, 6: 3, 11: 5, 13: 6, 16: 8, 17: 7, 20: 10, 21: 9, 23: 4}   # 번호: 이 번호에서 합쳐 오는 창고
_IN = {}
for _n in range(1, 27):
    _here = _IN.setdefault(_SLOT[_n], [])
    if _n in _MERGE:
        _moved = _IN.pop(_MERGE[_n], [])
        A.steps[_n - 1].kw["showMade"] = sorted(_moved)
        _here += _moved
    _hid = {str(_j): "창고 %d" % _s for _s, _js in _IN.items() if _s != _SLOT[_n] for _j in _js}
    if _hid: A.steps[_n - 1].kw["hideMade"] = _hid
    _here.append(_n)

# ── 1 ── 교재 77쪽 1번: 창고 1 — 메인프레임 1장을 눕히고(책 시점: 긴 변이 가로, 1열 = 오른쪽 +X, A행 = 가까운 쪽 +Z). 책 분홍 링 8개를 homography 로 격자에 맞춰 읽음(구멍 75개, 평균 0.09px):
#   왼쪽 22브라켓 = 11열 H·I행, 오른쪽 22브라켓 = 4열 H·I행, 40서포트 2개 = 9·8열 A행, 39브라켓 볼트 = 5·4열 B행.
_Y, _X, _Z = np.array((0, 1, 0)), np.array((1, 0, 0)), np.array((0, 0, 1))
_cols = lambda x, y, z: np.column_stack([x, y, z]).astype(float)
_FLIP = np.diag([1.0, -1.0, -1.0])                      # 위아래 뒤집기(5볼트를 밑에서, 서포트 돌기 위, 너트 넓은 면 위)
SKEL = A.steps
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 메인프레임에 40서포트 2개와 22브라켓 2개를 밑에서 5볼트 6개로(22브라켓은 나사산이 있어 너트 없이), 오른쪽 앞에 39브라켓 1개를 위에서 8볼트 2개와 밑의 너트 2개로 조립해요."
_t = float(partlib.get("메인프레임")["size"][1])
_tip = float(partlib.get("8볼트")["pegs"][0]["len"]) - float(partlib.get("39브라켓")["holes"][0]["len"]) - _t   # 39브라켓 8볼트 끝이 판 밑으로 나오는 길이(돌기 − 브라켓 두께 − 판 두께)
pl = s1.place("메인프레임", np.eye(3), (0.0, _t / 2 + _tip, 0.0))   # 바닥 = 볼트 끝(A4)
def _h(col, row):   # 책의 열(1~13, 1=오른쪽)·행(A~I, A=앞) → 구멍 id
    x = [-55, -45, -35, -25, -15, -5, 0, 5, 15, 25, 35, 45, 55][13 - col]
    z = {"A": 35, "B": 25, "C": 15, "D": 5, "E": 0, "F": -5, "G": -15, "H": -25, "I": -35}[row]
    return next(c["id"] for c in pl.conn["holes"] if abs(c["pos"][0] - x) < 0.1 and abs(c["pos"][2] - z) < 0.1)
def _b5(col, row): return s1.attach("5볼트", _FLIP, {"p1": (pl, _h(col, row))}, joinOrder=2)   # 밑에서 위로(서포트·브라켓 다음)
_S40 = []
for _c, _r in ((9, "A"), (8, "A")):                    # 40서포트 2개(돌기 위)
    _b = _b5(_c, _r)
    _S40.append(s1.recv("40서포트", _FLIP, {"h1": (_b, "p1")}, dir=[0, 1, 0], against=(pl, _h(_c, _r)), joinOrder=1))
for _c in (11, 4):                                      # 22브라켓 2개(세운 날개가 뒤 = -Z)
    _bi, _bh = _b5(_c, "I"), _b5(_c, "H")
    s1.recv("22브라켓", _cols(-_Z, _Y, _X), {"h1": (_bi, "p1"), "h2": (_bh, "p1")}, dir=[0, 1, 0], against=(pl, _h(_c, "I")), holeThick=True, joinOrder=1)
br39 = s1.place_rest("39브라켓", _cols(_Z, _Y, -_X), "h7", pl, _h(5, "B"), toward=(0, 1, 0), dir=[0, 1, 0], joinOrder=1)   # 3구 날개가 앞(+Z)에서 위로
s1.cam = (0.46, 0.69, False, None, None, None); s1.camSrc = "fit"   # axes_fit (fits/01_P.json, 24점 0.14px)
br39.extra["arrowFrom"] = {"name": "메인프레임", "hole": _h(5, "B"), "myHole": "h7", "into": True}   # 39브라켓은 돌기가 없어 h7 구멍 → 판 구멍 안내 화살표를 이름으로 지정
for _hid in ("h7", "h9"):
    _b8 = s1.attach("8볼트", np.eye(3), {"p1": (br39, _hid)}, joinOrder=2)
    s1.recv("너트", _FLIP, {"h1": (_b8, "p1")}, joinOrder=3)

# ── 2 ── 교재 77쪽 2번: 315프레임의 앞 끝 A·C 줄 구멍(분홍 고리, 가운데 줄은 비움 = 10mm)을 40서포트 2개의 윗돌기에 끼워 뒤(-Z)로 뻗고,
#   윗면에 10서포트 2개를 40서포트 돌기에 돌려 끼우고, 뒤 끝 A·C 줄에는 10서포트 2개를 밑에서 올라온 5볼트 2개로 고정해요.
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 메인프레임을 세우고, 40서포트 2개의 끝에 315프레임 아래쪽 끝을 끼워 10서포트로 조여요. 315프레임 위쪽 끝에는 뒤에서 5볼트 2개를 끼워 서포트를 2개 더 달아요(10서포트는 모두 4개)."
_Q = _cols(_X, _Z, -_Y)   # 책 2번부터 메인프레임을 세운다(A행 = 아래, 윗면 = 앞 +Z). 책에 세우는 화살표가 없어 noGuide
_g1 = Group("1번", list(A.parts))
_lo = min(float((_Q @ q.p)[1] - np.abs((_Q @ q.R)[1]) @ (np.array(q.conn["size"], float) / 2)) for q in _g1.parts)   # 세운 뒤 가장 낮은 점(39브라켓)을 바닥에
s2.move_made(_g1, _Q, pivot=(0, 0, 0), shift=(0, -_lo, 0), noGuide=True, hover=0.01)
_fwd = [0, 0, 1]
_R315 = _Q @ _cols(-_Z, _Y, _X)   # 긴 변이 세로, 1열이 아래
def _fh(part, x, z): return next(c["id"] for c in part.conn["holes"] if abs(c["pos"][0] - x) < 0.1 and abs(c["pos"][2] - z) < 0.1)
_tmp = partlib.get("315프레임")
fr = s2.recv("315프레임", _R315, {next(c["id"] for c in _tmp["holes"] if c["pos"][0] == -35 and c["pos"][2] == _z): (_S40[_i], "p1") for _i, _z in ((0, -5), (1, 5))}, dir=_fwd, hostPose=True, joinOrder=1)   # A·C 줄(가운데 줄 비움)
for _i, _z in ((0, -5), (1, 5)):
    s2.place_rest("10서포트", _Q @ _FLIP, "h1", fr, _fh(fr, -35, _z), toward=(0, 0, 1), via=(_S40[_i], "p1"), dir=_fwd, recv=True, joinOrder=2)   # 40서포트 돌기에 끼워 프레임 앞면에 닿게(recv against 는 돌기 뿌리에 2mm 묻혔다)
for _z in (-5, 5):
    _bb = s2.attach("5볼트", _Q @ _FLIP, {"p1": (fr, _fh(fr, 35, _z))}, joinOrder=3)
    s2.recv("10서포트", _Q @ _FLIP, {"h1": (_bb, "p1")}, dir=_fwd, against=(fr, _fh(fr, 35, _z)), joinOrder=2)
s2.cam = (0.71, 1.22, False, None, None, None); s2.camSrc = "fit"   # mkfit3d (fits/02_P.json, 18점 1.16px)

# ── 3 ── 교재 77쪽 3번: 창고 2 — 315프레임을 눕히고(1열 = 오른쪽 +X, C행 = 먼 쪽 -Z) 터치센서의 1·5번 구멍을 C행 7·3열에 얹어 위에서 8볼트 2개, 밑에서 너트 2개.
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 315프레임 1개를 눕히고 터치센서를 올려, 터치센서 1·5번 구멍에 위에서 8볼트 2개를 끼우고 프레임 밑에서 너트 2개로 조여요."
_R3 = _cols(-_X, _Y, -_Z)
_t3 = float(partlib.get("315프레임")["size"][1])
_tip3 = float(partlib.get("8볼트")["pegs"][0]["len"]) - float(partlib.get("터치센서")["holes"][0]["len"]) - _t3   # 8볼트 끝이 프레임 밑으로 나오는 길이
fr3 = s3.place("315프레임", _R3, (0.0, _t3 / 2 + _tip3, 0.0))
def _col(c): return _fh(fr3, -35 + (c - 1) * 5, 5)   # C행(로컬 z=+5)의 c열
ts = s3.place_rest("터치센서", np.eye(3), "h1", fr3, _col(7), toward=(0, 1, 0), dir=[0, 1, 0], joinOrder=1)
ts.extra["arrowFrom"] = {"name": "315프레임", "hole": _col(7), "myHole": "h1", "into": True}
for _hid in ("h1", "h5"):
    _b = s3.attach("8볼트", np.eye(3), {"p1": (ts, _hid)}, joinOrder=2)
    s3.recv("너트", _FLIP, {"h1": (_b, "p1")}, joinOrder=3)
s3.cam = (-0.43, 0.70, False, None, None, None); s3.camSrc = "fit"   # mkfit3d (fits/03_P.json, 10점 1.29px)

# ── 4 ── 교재 78쪽 4번: 3번 묶음을 세워(긴 변 세로, 1열이 위, 터치센서가 바깥 +Z) 10서포트 돌기 4개에 앞에서 끼우고, 위는 너트 2개, 아래는 30서포트 2개로 조여요. 터치센서 핀에 3P 케이블.
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 3번 묶음을 10서포트 돌기에 앞에서 끼워, 위쪽은 너트 2개로, 아래쪽은 30서포트 2개로 조여요. 터치센서 핀에는 3P 케이블을 꽂아요."
_sup = [q for q in s2.parts if q.n == "10서포트"]
_pg = [(q, q.peg("p1")) for q in _sup]
_root = [g["pos"] - g["dir"] * g["len"] / 2 for _, g in _pg]                   # 돌기 뿌리 = 10서포트 앞 끝면
_goal = np.mean(_root, axis=0); _goal[2] += _t3 / 2                              # 315프레임 뒷면이 10서포트 끝면에 닿는 가운데
_R4 = _cols(-_Y, _Z, -_X)                                                        # 프레임 로컬 x(15열) = 아래, 윗면 = 앞 +Z
s4.move_made(Group("3번", list(s3.parts)), _R4 @ _R3.T, pivot=fr3.p.copy(), shift=_goal - fr3.p, dir=_fwd, marks="auto", recv=[fr3])
def _under(g): return min((h["id"] for h in fr3.conn["holes"]), key=lambda i: float(np.linalg.norm((fr3.hole(i)["pos"] - g["pos"])[:2])))
_mid_y = float(np.mean([g["pos"][1] for _, g in _pg]))
# 너트·30서포트는 옮겨 오는 묶음 바깥에 띄운다(규칙: 아래 부품의 띄움 + 돌기 길이 + 기본 띄움) — auto_hover 는 묶음에 닿기만 하는 부품의 이동 띄움을 못 읽는다
import moves_meta as _mv
import moves_meta as mv
_hv = max(m["hover"] for m in s4.kw["moveMade"].values()) + _pg[0][1]["len"] + _mv.auto_hover.__defaults__[0]
for _q, _g in _pg:
    if _g["pos"][1] > _mid_y:
        s4.place_rest("너트", _Q, "h1", fr3, _under(_g), toward=(0, 0, 1), via=(_q, "p1"), dir=_fwd, recv=True, joinOrder=3, hover=_hv)
    else:
        s4.place_rest("30서포트", _Q @ _FLIP, "h1", fr3, _under(_g), toward=(0, 0, 1), via=(_q, "p1"), dir=_fwd, recv=True, joinOrder=3, hover=_hv)
# 3P 케이블: 터치센서 핀(로컬 x=-11, 뒤 -Z 쪽)에 꽂은 잭 + 짧은 3선(검정·아이보리·아이보리) + 짝 색 띠(IN A 쪽에서 같은 색)
def _tw(x, y, z): return [round(float(v), 2) for v in ts.p + ts.R @ np.array((x, y, z), float)]
def _line(a, b, r, c): return {"pts": [a, b], "closed": False, "r": r, "color": c, "follow": "3:%d" % s3.parts.index(ts)}   # follow: 결합 전에는 센서와 같이 떠 있다
s4.kw["bands"] = ([_line(_tw(-11 + d, 4, -9), _tw(-11 + d, 4, -19), 1.3, 0x111111) for d in (-2.5, 0.0, 2.5)]
    + [_line(_tw(-11 + d, 4, -19), _tw(-11 + d, 4, -31), 0.7, c) for d, c in ((-2.5, 0x111111), (0.0, 0xe8dfc4), (2.5, 0xe8dfc4))]
    + [_line(_tw(-14.5, 4, -22), _tw(-7.5, 4, -22), 1.2, 0x22c55e)])
s4.kw["bandsHideAt"] = [_i + 1 for _i in range(4, 26) if "4" in A.steps[_i].kw.get("hideMade", {})]
s4.cam = (0.80, 1.22, False, None, None, None); s4.camSrc = "fit"   # mkfit3d (fits/04_P.json, 10점 1.73px)

# ── 5 ── 교재 78쪽 5번: 창고 3 — 반대쪽 옆판. 1번과 거울: 메인프레임을 눕히고(1열 = +X, A행 = 앞 +Z) 22브라켓 2개를 11열·4열의 A·B행(세운 날개가 앞 +Z, 책 그림의 왼쪽),
#   39브라켓은 5·4열 H행(3구 날개가 뒤 -Z 에서 위로). 분홍 링 6개를 판 모서리 4곳 homography 로 읽음(x=-35·+25 z=25·35, x=15·25 z=-25).
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 새 메인프레임에 22브라켓 2개를 밑에서 5볼트 4개로(나사산이 있어 너트 없이), 39브라켓 1개를 위에서 8볼트 2개와 밑의 너트 2개로 조립해요. 1번 옆판과 거울 모양이에요."
pl5 = s5.place("메인프레임", np.eye(3), (0.0, _t / 2 + _tip, 0.0))
def _h5(col, row): return next(c["id"] for c in pl5.conn["holes"] if abs(c["pos"][0] - (-55, -45, -35, -25, -15, -5, 0, 5, 15, 25, 35, 45, 55)[13 - col]) < 0.1 and abs(c["pos"][2] - {"A": 35, "B": 25, "H": -25, "I": -35}[row]) < 0.1)
for _c in (11, 4):                                      # 22브라켓 2개(세운 날개가 앞 = +Z)
    _ba, _bb5 = (s5.attach("5볼트", _FLIP, {"p1": (pl5, _h5(_c, _r))}, joinOrder=2) for _r in ("A", "B"))
    s5.recv("22브라켓", _cols(_Z, _Y, -_X), {"h1": (_ba, "p1"), "h2": (_bb5, "p1")}, dir=[0, 1, 0], against=(pl5, _h5(_c, "A")), holeThick=True, joinOrder=1)
br39b = s5.place_rest("39브라켓", _cols(-_Z, _Y, _X), "h7", pl5, _h5(4, "H"), toward=(0, 1, 0), dir=[0, 1, 0], joinOrder=1)   # 3구 날개가 뒤(-Z)에서 위로
br39b.extra["arrowFrom"] = {"name": "메인프레임", "hole": _h5(4, "H"), "myHole": "h7", "into": True}
for _hid in ("h7", "h9"):
    _b8 = s5.attach("8볼트", np.eye(3), {"p1": (br39b, _hid)}, joinOrder=2)
    s5.recv("너트", _FLIP, {"h1": (_b8, "p1")}, joinOrder=3)
s5.cam = (0.66, 0.70, False, None, None, None); s5.camSrc = "fit"   # mkfit3d (fits/05_P.json, 10점 1.49px)

# ── 6 ── 교재 78쪽 6번: 5번 묶음을 반대쪽 옆판으로 세워(검은 면이 안쪽 -Z, A행이 위) 아래 30서포트 2개의 돌기를 판 아래 구멍(9·8열 I행)에 끼우고 바깥에서 너트 2개.
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 5번 묶음을 검은 면이 안쪽을 보게 세워, 아래쪽 30서포트 2개의 돌기를 판 아래 구멍에 끼우고 바깥에서 너트 2개로 조여요."
_R6 = _cols(_X, -_Z, _Y)
_s30 = [q for q in s4.parts if q.n == "30서포트"]
_pg6 = [(q, q.peg("p1")) for q in _s30]
_root6 = np.mean([g["pos"] - g["dir"] * g["len"] / 2 for _, g in _pg6], axis=0)   # 30서포트 앞 끝면
_mx = float(np.mean([g["pos"][0] for _, g in _pg6])); _my = float(np.mean([g["pos"][1] for _, g in _pg6]))
_goal6 = np.array((0.0, _my - (_R6 @ np.array((0.0, 0.0, -35.0)))[1], _root6[2] + _t / 2))   # 판 I행(로컬 z=-35)이 돌기 높이에, 검은 면이 서포트 끝면에
assert abs(_mx - (-10.0)) < 0.5, "30서포트 돌기 x 가 9·8열(-15,-5)이 아니다: %s" % _mx
s6.move_made(Group("5번", list(s5.parts)), _R6, pivot=pl5.p.copy(), shift=_goal6 - pl5.p, dir=_fwd, marks="auto", recv=[pl5])
_hv6 = max(m["hover"] for m in s6.kw["moveMade"].values()) + _pg6[0][1]["len"] + _mv.auto_hover.__defaults__[0]
def _under6(g): return min((h["id"] for h in pl5.conn["holes"]), key=lambda i: float(np.linalg.norm((pl5.hole(i)["pos"] - g["pos"])[:2])))
for _q, _g in _pg6:
    s6.place_rest("너트", _Q, "h1", pl5, _under6(_g), toward=(0, 0, 1), via=(_q, "p1"), dir=_fwd, recv=True, joinOrder=3, hover=_hv6)
s6.cam = (-0.48, 1.30, False, None, None, None); s6.camSrc = "fit"   # mkfit3d (fits/06_P.json·06_U.json, 12점 1.43px)

# ── 7 ── 교재 79쪽 7번: 창고 4 — 17프레임(1번 = 왼쪽 -X)을 가로로 놓고 위에 5서포트 2개(암나사 아래·수나사 위, 구멍 2·6), 밑에 모터 혼(끝 구멍 h1 = 구멍 6, 육각 홈 h2·h3 = 구멍 4, 육각 홈 아래), 밑에서 5볼트 2개.
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 17프레임 아래에 모터 혼을 대고(혼의 옆 구멍이 6번, 육각 구멍이 4번 밑), 위에 5서포트 2개를 2번·6번 구멍에 올려 밑에서 5볼트 2개로 조여요."
fr7 = s7.place("17프레임", np.eye(3), (0.0, partlib.get("17프레임")["size"][1] / 2, 0.0))
_RH = np.diag([-1.0, -1.0, 1.0])                      # 모터 혼: 육각 홈이 아래, 끝 구멍(h1)이 +X
_under7 = (partlib.get("17프레임")["size"][1] + next(h for h in partlib.get("모터 혼")["holes"] if h["id"] == "h1")["len"]) / 2
horn7 = s7.place_next("모터 혼", _RH, "h1", fr7, "h6", offset=(0, -_under7, 0), dir=[0, -1, 0], joinOrder=1)
_b6 = s7.attach("5볼트", _FLIP, {"p1": (horn7, "h1")}, joinOrder=2)
s7.recv("5서포트", _FLIP, {"h1": (_b6, "p1")}, dir=[0, 1, 0], against=(fr7, "h6"), joinOrder=1)
_b2 = s7.attach("5볼트", _FLIP, {"p1": (fr7, "h2")}, joinOrder=2)
s7.recv("5서포트", _FLIP, {"h1": (_b2, "p1")}, dir=[0, 1, 0], against=(fr7, "h2"), joinOrder=1)
s7.cam = (-0.01, 0.88, False, None, None, None); s7.camSrc = "fit"   # mkfit3d (fits/07_P.json, 9점 1.78px)

# ── 8 ── 교재 79쪽 8번: 서보모터(출력축 위·왼쪽, 선 왼쪽)를 세우고 7번 묶음을 위에서 축에 얹어(혼 육각 홈) 8볼트 1개(프레임 4번 구멍), 오른쪽 귀에 10서포트 2개 + 밑에서 너트 2개.
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 서보모터를 메인보드 OUT 3에 꽂아 영점을 잡은 뒤, 7번 묶음을 축에 끼우고 위에서 8볼트로 조여요. 오른쪽 날개에는 10서포트 2개를 끼우고 밑에서 너트 2개로 조여요."
s8.kw["bookMark"] = {"type": "caution", "label": "서보모터 영점 잡기 → OUT 3"}
_RSV = np.diag([-1.0, 1.0, -1.0])                     # 서보: 출력축(로컬 +x)·선이 화면 왼쪽(-X)
_svc = partlib.get("서보모터")
_dy8 = float(_svc["pegs"][0]["pos"][1]) + float(_svc["size"][1]) / 2 - float(horn7.hole("h3")["pos"][1])   # 서보가 바닥에 서고 축에 혼이 끼워지는 높이
_moved8 = list(s7.parts)
s8.move_made(Group("7번", _moved8), np.eye(3), pivot=(0, 0, 0), shift=(0, _dy8, 0), dir=[0, 1, 0])
sv = s8.attach("서보모터", _RSV, {"p1": (horn7, "h3")}, hover=0.01, joinOrder=0)
_mm8 = s8.kw["moveMade"]["%d:%d" % (horn7.step.index, horn7.step.parts.index(horn7))]
_mm8["marks"] = join_marks(horn7, [sv]); _mm8["recv"] = True
_bundle_hv = _mm8["hover"]
for _h in ("h2", "h3"):                              # 오른쪽 귀(회전 뒤 +X) 앞뒤 구멍
    _sp = s8.attach("10서포트", np.eye(3), {"p1": (sv, _h)}, joinOrder=1)
    s8.place_rest("너트", _FLIP, "h1", sv, _h, toward=(0, -1, 0), via=(_sp, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2, holeFace=True)
_bt8 = s8.attach("8볼트", np.eye(3), {"p1": (fr7, "h4")}, joinOrder=3)
_bt8.extra["hover"] = _bundle_hv + float(partlib.get("8볼트")["pegs"][0]["len"]) + mv.auto_hover.__defaults__[0]
s8.cam = (-0.36, 0.70, False, None, None, None); s8.camSrc = "fit"   # mkfit3d (fits/08_P.json, 10점 1.99px)

# ── 9 ── 교재 79쪽 9번: 창고 5 — 115프레임을 가로로 눕히고(1열 = 오른쪽 +X) 그 위에 37프레임(A줄 = 가까운 +Z, 1열 = +X)의 A줄 1·7열을 115의 5·11열에 맞춰, 밑에서 8볼트 2개를 두 판에 지나 위의 10서포트 2개(암나사 아래)에 박는다.
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 115프레임 위에 37프레임을 올리고(37프레임 A줄 7열·1열이 115프레임 11열·5열), 밑에서 8볼트 2개를 끼워 위의 10서포트 2개에 돌려 조여요."
_head8 = float(partlib.get("8볼트")["size"][1]) - float(partlib.get("8볼트")["pegs"][0]["len"])   # 볼트 머리 높이 = 115 밑으로 나오는 만큼
pl9 = s9.place("115프레임", _R3, (0.0, float(partlib.get("115프레임")["size"][1]) / 2 + _head8, 0.0))
_b9 = [s9.attach("8볼트", _FLIP, {"p1": (pl9, "h%d" % _c)}, joinOrder=3) for _c in (11, 5)]
fr9 = s9.recv("37프레임", _R3, {"h21": (_b9[0], "p1"), "h15": (_b9[1], "p1")}, dir=[0, 1, 0], against=(pl9, "h11"), holeThick=True, joinOrder=1)
for _bt, _hid in zip(_b9, ("h21", "h15")):
    s9.recv("10서포트", _FLIP, {"h1": (_bt, "p1")}, dir=[0, 1, 0], against=(fr9, _hid), joinOrder=2)
s9.cam = (0.55, 0.84, False, None, None, None); s9.camSrc = "fit"   # axes_fit (fits/09_P.json, 21점 0.30px)

# ── 10 ── 교재 80쪽 10번: 두 번째 115프레임을 37프레임 C줄 위에 올려(115의 11·5열 ↔ 37 C줄 7·1열) 위에서 8볼트 2개, 37프레임 밑에서 너트 2개.
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 두 번째 115프레임을 37프레임 C줄 위에 올리고(115프레임 11열·5열), 위에서 8볼트 2개를 끼워 37프레임 밑에서 너트 2개로 조여요."
pl10 = s10.place_rest("115프레임", _R3, "h11", fr9, "h7", toward=(0, 1, 0), dir=[0, 1, 0], joinOrder=1)
pl10.extra["arrowFrom"] = {"name": "37프레임", "hole": "h7", "myHole": "h11", "into": True}
for _c, _hid in ((11, "h7"), (5, "h1")):
    _b10 = s10.attach("8볼트", np.eye(3), {"p1": (pl10, "h%d" % _c)}, joinOrder=2)
    s10.place_rest("너트", _FLIP, "h1", fr9, _hid, toward=(0, -1, 0), via=(_b10, "p1"), dir=[0, -1, 0], recv=True, joinOrder=3)
s10.cam = (0.63, 0.75, False, None, None, None); s10.camSrc = "fit"   # axes_fit (fits/10_P.json, 21점 0.44px)

# ── 11 ── 교재 80쪽 11번: 9·10번 묶음을 8번 묶음 위로(Y축 90° 돌려 115 긴 변이 앞뒤, 1열 = 앞 +Z). 37프레임 C줄 115의 9·7열 구멍을 서보 오른쪽 귀 10서포트 2개 위에 올리고 위에서 8볼트 2개.
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 9·10번에서 만든 묶음을 서보모터 오른쪽 날개의 10서포트 2개 위에 올리고, 115프레임 9열·7열 구멍에 8볼트 2개를 끼워 조여요."
_R11 = _cols(_Z, _Y, -_X)                                   # 긴 변(1열 +X) → 앞 +Z, A줄(10서포트 2개) → -X 서보 축 쪽
_sp8 = sorted((q for q in s8.parts if q.n == "10서포트"), key=lambda q: float(q.p[2]))   # [뒤(-Z), 앞(+Z)]
def _top(q): h = q.hole("h1"); return h["pos"] + h["dir"] * h["len"] / 2
_tops = [_top(q) for q in _sp8]
_c37 = [fr9.hole(i) for i in ("h5", "h3")]                  # 37프레임 C줄 = 115의 9열·7열
_rot = [_R11 @ (h["pos"] - fr9.p) + fr9.p for h in _c37]
_sh11 = np.mean([t + np.array((0.0, _c37[0]["len"] / 2, 0.0)) - r for t, r in zip(_tops, _rot)], axis=0)
for _t11, _r in zip(_tops, _rot): assert float(np.linalg.norm((_r + _sh11 - _t11)[[0, 2]])) < 0.3, "37 C줄과 서보 귀 서포트가 안 맞는다"
s11.move_made(Group("9·10번", list(s9.parts) + list(s10.parts)), _R11, pivot=fr9.p.copy(), shift=_sh11, dir=[0, 1, 0], marks={id(pl10): [rnd(t) for t in _tops]}, recv=[pl10])
_hv11 = max(m["hover"] for m in s11.kw["moveMade"].values()) + float(partlib.get("8볼트")["pegs"][0]["len"]) + mv.auto_hover.__defaults__[0]
for _hid in ("h9", "h7"):
    s11.attach("8볼트", np.eye(3), {"p1": (pl10, _hid)}, hostPose=True, joinOrder=2, hover=_hv11)
s11.cam = (-0.91, 0.72, False, [[-20.0, 0.0, 10.0], [38.0, 0.0, 0.0], [34.0, 150.0, -40.0], [34.0, 150.0, 40.0]], None, None); s11.camSrc = "fit"   # mkfit3d (fits/11_P.json, 9점 1.21px)

# ── 12 ── 교재 80쪽 12번: 창고 6 — 111프레임 위에 17프레임(1열 = 1열, 7열 = 7열)을 겹치고, 1열은 밑에서 5볼트 → 위 10서포트, 7열은 밑에서 8볼트 → 위 너트. 같은 묶음 2개(긴 변 가로, 1열 = 왼쪽 -X).
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 111프레임 위에 17프레임을 1열에 맞춰 겹치고, 1열은 밑에서 5볼트를 끼워 10서포트로, 7열은 밑에서 8볼트를 끼워 너트로 조여요. 같은 것을 2개 만들어요."
def _arm(fr):
    _b5 = s12.attach("5볼트", _FLIP, {"p1": (fr, "h1")}, joinOrder=3)
    _b8 = s12.attach("8볼트", _FLIP, {"p1": (fr, "h7")}, joinOrder=3)
    _f17 = s12.recv("17프레임", np.eye(3), {"h1": (_b5, "p1"), "h7": (_b8, "p1")}, dir=[0, 1, 0], against=(fr, "h1"), holeThick=True, joinOrder=1)
    s12.recv("10서포트", _FLIP, {"h1": (_b5, "p1")}, dir=[0, 1, 0], against=(_f17, "h1"), joinOrder=2)
    s12.recv("너트", np.eye(3), {"h1": (_b8, "p1")}, dir=[0, 1, 0], against=(_f17, "h7"), joinOrder=4)
fr12 = s12.place("111프레임", np.eye(3), (0.0, float(partlib.get("111프레임")["size"][1]) / 2 + _head8, 0.0))   # 뒤(-Z) 묶음
_arm(fr12)
fr12b = s12.place_next("111프레임", np.eye(3), "h1", fr12, "h1", offset=(20.0, 0, 3 * float(partlib.get("111프레임")["size"][2])))   # 앞(+Z) 묶음: 책 그림을 카메라(12_P)로 되돌려 읽은 자리(오른쪽 4칸·앞 24mm)
_arm(fr12b)
s12.cam = (-0.40, 0.68, False, None, None, None); s12.camSrc = "fit"   # mkfit3d (fits/12_P.json, 9점 0.82px)

# ── 13 ── 교재 81쪽 13번: 12번의 두 팔(111 11열)을 T 묶음 아래쪽 115(A줄 쪽 = -X, 11번의 pl9) 양 끝 구멍(15열·1열) 밑에 댄다. 책 분해 순서(아래→위) = 링크볼트 → 와셔 → 팔 → 115 → 10서포트.
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 12번에서 만든 팔 2개를 115프레임 양 끝(1열·15열) 밑에 대고, 아래에서 와셔를 끼운 링크볼트를 111프레임 11열과 115프레임에 통과시켜 위의 10서포트에 조여요. 팔은 링크볼트를 축으로 움직여요."
import moves_meta as mv
_gap13 = mv.auto_hover.__defaults__[0]
_hv_arm = 2 * _gap13                                        # 팔 묶음이 아래에서 올라오는 거리
_hv_w = _hv_arm + float(partlib.get("와셔")["size"][1]) + _gap13
_hv_lb = _hv_w + float(partlib.get("링크볼트")["pegs"][0]["len"]) + _gap13
for _nm, _parts, _hid in (("뒤 팔", s12.parts[0:6], "h15"), ("앞 팔", s12.parts[6:12], "h1")):
    _arm13 = _parts[0]; _h = pl9.hole(_hid)
    _bot = _h["pos"] - np.array((0.0, _h["len"] / 2, 0.0))   # 115 아랫면 구멍 입구
    _sh = _bot - np.array((0.0, float(partlib.get("111프레임")["size"][1]) / 2, 0.0)) - _arm13.hole("h11")["pos"]
    s13.move_made(Group(_nm, list(_parts)), np.eye(3), pivot=_arm13.p.copy(), shift=_sh, dir=[0, -1, 0], hover=_hv_arm, group=_nm, recv=[_arm13])
    _w = s13.place_rest("와셔", np.eye(3), "h1", _arm13, "h11", toward=(0, -1, 0), dir=[0, -1, 0], joinOrder=1, hover=_hv_w)
    _lb = s13.attach("링크볼트", _FLIP, {"p1": (_w, "h1")}, joinOrder=3, hover=_hv_lb)
    s13.recv("10서포트", _FLIP, {"h1": (_lb, "p1")}, dir=[0, 1, 0], against=(pl9, _hid), joinOrder=2)
    s13.kw["moveMade"]["%d:%d" % (_arm13.step.index, _arm13.step.parts.index(_arm13))]["marks"] = join_marks(_arm13, [_lb])   # 초록 링 = 111 11열이 링크볼트를 받는 자리(결합에서 계산)
s13.cam = (-1.22, 0.83, False, None, None, None); s13.camSrc = "fit"   # mkfit3d (fits/13_P.json, 11점 2.54px)

# ── 14 ── 교재 81쪽 14번: 창고 7 — 315프레임을 눕히고(1열 = -X, A줄 = 먼 쪽 -Z) 그 A줄 10열 구멍에 17프레임 1열을 올려(17은 A줄 바깥 = -Z 로 뻗음) 위에서 링크볼트 1개, 밑에서 너트 1개.
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 315프레임의 A줄 10열 위에 17프레임의 1열을 올리고, 위에서 링크볼트 1개를 끼워 밑에서 너트 1개로 조여요. 17프레임은 링크볼트를 축으로 움직여요."
_t14 = float(partlib.get("315프레임")["size"][1])
_tip14 = float(partlib.get("링크볼트")["pegs"][0]["len"]) - float(partlib.get("17프레임")["size"][1]) - _t14   # 링크볼트 끝이 315 밑으로 나오는 길이(너트 포함)
fr14 = s14.place("315프레임", np.eye(3), (0.0, _t14 / 2 + _tip14, 0.0))
_a10 = _fh(fr14, 10, -5)
f17_14 = s14.place_rest("17프레임", _cols(-_Z, _Y, _X), "h1", fr14, _a10, toward=(0, 1, 0), dir=[0, 1, 0], joinOrder=1)
f17_14.extra["arrowFrom"] = {"name": "315프레임", "hole": _a10, "myHole": "h1", "into": True}
_lb14 = s14.attach("링크볼트", np.eye(3), {"p1": (f17_14, "h1")}, joinOrder=2)
s14.place_rest("너트", _FLIP, "h1", fr14, _a10, toward=(0, -1, 0), via=(_lb14, "p1"), dir=[0, -1, 0], recv=True, joinOrder=3,
               hover=float(partlib.get("링크볼트")["pegs"][0]["len"]) + float(partlib.get("315프레임")["size"][2]) + mv.auto_hover.__defaults__[0])   # 315 폭 밖으로 나와 보이게(책 14번)
s14.cam = (0.87, 0.78, False, None, None, None); s14.camSrc = "fit"   # mkfit3d (fits/14_P.json, 11점 0.42px)

# ── 15 ── 교재 81쪽 15번: 창고 8 — 315프레임 1장(가까운 쪽 +Z)과 115프레임 2장을 20mm 간격으로 나란히(1열 = -X). 밑에 135브라켓 3개(1·3열, 꺾인 날개가 1열 바깥 위),
#   26브라켓 2개(9·15열, 끝 날개 아래·앞)가 세 장을 가로지른다(315 A줄 = 브라켓 h2, 115 = h4·h6). 밑에서 8볼트 12, 위에서 너트 12. 315 링: C1·C3·A9·A15.
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 315프레임 1개와 115프레임 2개를 나란히 놓고, 1·3열 밑에 135브라켓 3개, 9·15열 밑에 26브라켓 2개를 대요. 8볼트 12개를 밑에서 끼우고 위에서 너트 12개로 조여요."
_n15 = partlib.get
_t15 = float(_n15("315프레임")["size"][1])
def _bt15(bn, hid): return next(float(h["len"]) for h in _n15(bn)["holes"] if h["id"] == hid)
def _x15(c): return -35 + (c - 1) * 5
fr15 = s15.place("315프레임", np.eye(3), (0.0, float(_n15("26브라켓")["size"][1]) + _t15 / 2, 0.0))   # 26브라켓 끝 날개 아래가 바닥
_R26d = _cols(_Z, -_Y, _X)   # 긴 팔 = 앞(+Z), 끝 날개 아래
br26_15 = {}
for _c in (9, 15):
    br26_15[_c] = s15.place_next("26브라켓", _R26d, "h2", fr15, _fh(fr15, _x15(_c), -5), offset=(0, -(_t15 + _bt15("26브라켓", "h2")) / 2, 0), dir=[0, -1, 0], joinOrder=1)
_p115 = [s15.place_next("115프레임", np.eye(3), "h9", br26_15[9], _bh, offset=(0, (_t15 + _bt15("26브라켓", _bh)) / 2, 0), dir=[0, 1, 0], joinOrder=1) for _bh in ("h4", "h6")]
for _q in _p115: _q.extra["hover"] = 0.01   # 315와 같은 높이(브라켓이 밑에서 올라온다)
_joins15 = []   # (프레임, 구멍, 브라켓, 브라켓 구멍)
for _fr, _z in ((fr15, 5), (_p115[0], 0), (_p115[1], 0)):
    _h1, _h3 = _fh(_fr, _x15(1), _z), _fh(_fr, _x15(3), _z)
    _br = s15.place_next("135브라켓", np.eye(3), "h1", _fr, _h1, offset=(0, -(_t15 + _bt15("135브라켓", "h1")) / 2, 0), dir=[0, -1, 0], joinOrder=1)
    _joins15 += [(_fr, _h1, _br, "h1"), (_fr, _h3, _br, "h2")]
for _c in (9, 15):
    for _fr, _z, _bh in ((fr15, -5, "h2"), (_p115[0], 0, "h4"), (_p115[1], 0, "h6")):
        _joins15.append((_fr, _fh(_fr, _x15(_c), _z), br26_15[_c], _bh))
for _fr, _h, _br, _bh in _joins15:
    _b = s15.attach("8볼트", _FLIP, {"p1": (_br, _bh)}, joinOrder=2)
    s15.recv("너트", np.eye(3), {"h1": (_b, "p1")}, against=(_fr, _h), dir=[0, 1, 0], joinOrder=3)
s15.cam = (0.69, 0.67, False, None, None, None); s15.camSrc = "fit"   # axes_fit (fits/15_P.json, 45점 0.20px)

# ── 16 ── 교재 82쪽 16번: 창고 7 — 14번 판을 세워(A줄이 위, 17프레임이 위로) 15번 묶음의 26브라켓 끝 날개(앞 +Z 쪽)에 1·7열 × A·C 줄을 대고, 앞에서 8볼트 4, 날개 뒤에서 너트 4.
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 14번에서 만든 315프레임을 세워 1·7열의 A줄·C줄 구멍을 26브라켓 2개의 끝 날개에 대고, 8볼트 4개를 끼워 뒤에서 너트 4개로 조여요."
_Q16 = _cols(_X, _Z, -_Y)
_w7, _w8 = br26_15[9].hole("h7"), br26_15[9].hole("h8")
_goal16 = np.array((_x15(9) - _x15(1), (_w7["pos"][1] + _w8["pos"][1]) / 2, _w7["pos"][2] + _w7["len"] / 2 + _t15 / 2))
_gap16 = mv.auto_hover.__defaults__[0]
_hv16 = 2 * _gap16
s16.move_made(Group("15번", list(s15.parts)), np.eye(3), pivot=(0, 0, 0), shift=(0, 0, 0), hover=0.01, group="15번", noGuide=True)   # 창고 8 묶음을 창고 7 로(자리는 그대로)
s16.move_made(Group("14번", list(s14.parts)), _Q16, pivot=fr14.p.copy(), shift=_goal16 - fr14.p, dir=[0, 0, 1], hover=_hv16, group="14번", marks="auto", recv=[fr14])
_Rn16 = _cols(_X, -_Z, _Y)   # 너트 넓은 면(-y)이 앞(+Z) = 날개 쪽
_len16 = float(_n15("8볼트")["pegs"][0]["len"])
for _bc, _pc in ((9, 1), (15, 7)):
    for _z, _wh in ((-5, "h7"), (5, "h8")):
        _h = _fh(fr14, _x15(_pc), _z)
        _b = s16.attach("8볼트", _Q16, {"p1": (fr14, _h)}, hostPose=True, joinOrder=2, hover=_hv16 + _len16 + _gap16)
        s16.recv("너트", _Rn16, {"h1": (_b, "p1")}, against=(br26_15[_bc], _wh), dir=[0, 0, -1], joinOrder=3)
s16.cam = (-0.15, 0.79, False, None, None, None); s16.camSrc = "fit"   # mkfit3d (fits/16_P.json, 20점 0.80px)

# ── 17 ── 교재 82쪽 17번: 14~16번 손 묶음을 눕혀(315 인쇄면 위, C줄 = 앞) 앞 팔에 올린다. 315 C줄 5열 = 앞 팔 10서포트(너트), 15열 = 링크볼트 위 10서포트(너트 없음),
#   17프레임 7열 = 서보 혼 쪽 5서포트(너트). 링크 길이(30mm)가 맞도록 앞 팔이 링크볼트를 축으로 벌어지는 각은 결합 점에서 계산한다(손 각도 없음).
s17 = SKEL[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 손 묶음을 눕혀 315프레임 C줄 5열·15열 구멍을 앞 팔의 10서포트 2개에 끼우고, 17프레임 끝 구멍은 혼 위 5서포트에 끼워요. 5열과 17프레임 끝에 위에서 너트를 조여요."
_front = s12.parts[6:12] + [q for q in s13.parts if q.n == "와셔" and q.p[2] > 0]
_s10a = next(q for q in _front if q.n == "10서포트")                                            # 앞 팔 1열 서포트(책 분홍 링)
_s10p = next(q for q in s13.parts if q.n == "10서포트" and q.p[2] > 0)                          # 링크볼트 위 서포트(책 초록 링, 앞 팔의 축)
_s5 = next(q for q in s7.parts if q.n == "5서포트" and q.p[0] > 0)                              # 혼 위 5서포트(17프레임 끝)
def _root(q): g = q.peg("p1"); return g["pos"] - g["dir"] * g["len"] / 2                       # 돌기 뿌리 = 서포트 윗면
_up = np.array((0.0, 1.0, 0.0))
_half = float(partlib.get("17프레임")["size"][1]) / 2
_RX = np.array(((1.0, 0, 0), (0, 0, 1), (0, -1, 0)))                                          # 손 묶음 눕히기(A줄이 위 → A줄이 뒤)
_c5, _c15 = _fh(fr14, _x15(5), 5), _fh(fr14, _x15(15), 5)                                       # 315 C줄 5열·15열
_t17 = _root(_s10a) + _up * _t15 / 2 - _RX @ fr14.hole(_c5)["pos"]                              # C5 구멍 → 1열 서포트 윗면
def _lay(h): return _RX @ h["pos"] + _t17
assert np.linalg.norm((_lay(fr14.hole(_c15)) - _root(_s10p))[[0, 2]]) < 1.5, "315 C15 가 링크볼트 서포트 위가 아니다"
_piv = _root(_s10p) * np.array((1.0, 0.0, 1.0))
_h1, _h7 = _lay(f17_14.hole("h1")), _lay(f17_14.hole("h7"))
_S7 = _root(_s5) + _up * _half
_L, _S = (_h1 - _piv)[[0, 2]], (_S7 - _piv)[[0, 2]]
_hor = np.sqrt(np.linalg.norm(_h7 - _h1) ** 2 - (_S7[1] - _h1[1]) ** 2)                         # 끝이 서포트 높이만큼 들릴 때의 수평 길이
_th = np.arccos((_L @ _L + _S @ _S - _hor ** 2) / (2 * np.linalg.norm(_L) * np.linalg.norm(_S)))
_ang = lambda v: np.arctan2(v[1], v[0])
_phi = (_ang(_S) - _th - _ang(_L) + np.pi) % (2 * np.pi) - np.pi
_RY = np.array(((np.cos(_phi), 0, -np.sin(_phi)), (0, 1, 0), (np.sin(_phi), 0, np.cos(_phi))))
print("17번 앞 팔 벌어짐 각(도):", round(float(np.degrees(_phi)), 2))
_hand = list(s14.parts) + list(s15.parts) + list(s16.parts)
_R17 = _RY @ _RX
_sh17 = _RY @ (_t17 - _piv) + _piv                                                               # move_made(pivot=0): 새 자리 = R17·p + shift
_low = min(float((_R17 @ q.p + _sh17)[1] - np.abs((_R17 @ q.R)[1]) @ (np.array(q.conn["size"], float) / 2)) for q in _hand)
_lift = np.array((0.0, max(0.0, -_low), 0.0))                                                    # 손끝이 바닥 아래로 내려가는 만큼 팔·손 전체를 올린다
_bundle = [q for st in (s7, s8, s9, s10, s11, s12, s13) for q in st.parts if q not in _front]
s17.move_made(Group("몸통", _bundle), np.eye(3), pivot=(0, 0, 0), shift=_lift, hover=0.01, group="몸통", noGuide=True)
s17.move_made(Group("앞 팔", list(_front)), _RY, pivot=_piv, shift=_lift, hover=0.01, group="앞 팔", noGuide=True)   # 링크볼트를 축으로 벌어진다(책에 화살표 없음)
_hv17 = 2 * mv.auto_hover.__defaults__[0]
_marks17 = {id(fr14): [rnd(_root(_s10a)), rnd(_root(_s10p))], id(f17_14): [rnd(_root(_s5))]}   # 아래 이동 뒤 자리(_root 는 지금 자세를 읽는다)
_S7 = _S7 + _lift
s17.move_made(Group("손", _hand), _R17, pivot=(0, 0, 0), shift=_sh17 + _lift, dir=[0, 1, 0], hover=_hv17, group="손", marks=_marks17, recv=[fr14, f17_14])
_a, _b = f17_14.hole("h1")["pos"], f17_14.hole("h7")["pos"]                                     # 17프레임 연결대만 링크볼트 둘레로 5서포트까지(밑면 뒤 끝 모서리를 축으로 들린다)
_end = (float(partlib.get("17프레임")["size"][0]) - float(np.linalg.norm(_b - _a))) / 2          # 링크볼트 구멍 뒤로 남는 끝 길이
_ang17 = _ang((_S7 - _a)[[0, 2]]) - _ang((_b - _a)[[0, 2]])                                          # 먼저 링크볼트 축(세로)으로 5서포트 쪽을 향한다
_Ry17 = np.array(((np.cos(_ang17), 0, -np.sin(_ang17)), (0, 1, 0), (np.sin(_ang17), 0, np.cos(_ang17))))
s17.move_made(Group("17 연결대", [f17_14]), _Ry17, pivot=_a, dir=[0, 1, 0], hover=_hv17, group="손", marks=_marks17, recv=[f17_14])
_a, _b = f17_14.hole("h1")["pos"], f17_14.hole("h7")["pos"]
_u = (_b - _a) / np.linalg.norm(_b - _a)
_c0 = _a - _u * _end - _up * _half                                                             # 밑면 뒤 끝 모서리(315 윗면에 닿는 곳)
_from, _goal_dir = (_b - _c0) / np.linalg.norm(_b - _c0), (_S7 - _c0) / np.linalg.norm(_S7 - _c0)
_k = np.cross(_from, _goal_dir); _K = np.array(((0, -_k[2], _k[1]), (_k[2], 0, -_k[0]), (-_k[1], _k[0], 0)))
_Rt = np.eye(3) + _K + _K @ _K / (1 + _from @ _goal_dir)
s17.move_made(Group("17 연결대", [f17_14]), _Rt, pivot=_c0, dir=[0, 1, 0], hover=_hv17, group="손", marks=_marks17, recv=[f17_14])
_hvn = _hv17 + float(partlib.get("10서포트")["pegs"][0]["len"]) + mv.auto_hover.__defaults__[0]
for _fr, _hid, _sup in ((fr14, _c5, _s10a), (f17_14, "h7", _s5)):
    s17.place_rest("너트", np.eye(3), "h1", _fr, _hid, toward=(0, 1, 0), via=(_sup, "p1"), dir=[0, 1, 0], recv=True, joinOrder=3, hostPose=True, hover=_hvn)
s17.cam = (0.56, 0.78, False, None, None, None); s17.camSrc = "fit"   # mkfit3d (fits/17_P.json, 9점 1.82px)

# ── 18 ── 교재 82쪽 18번: 창고 9 — 14번의 거울. 315프레임을 눕히되 1열 = +X(A줄 = 가까운 +Z, C줄 = 먼 -Z), C줄 10열에 17프레임 1열(17은 -Z 로 뻗음), 링크볼트 1·밑 너트 1.
s18 = SKEL[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] 14번과 좌우가 반대예요. 두 번째 315프레임의 C줄 10열 위에 17프레임의 1열을 올리고, 위에서 링크볼트 1개를 끼워 밑에서 너트 1개로 조여요."
_M = _cols(-_X, _Y, -_Z)                                     # 1열이 +X 로 가게 돌린 자세(14~16번의 좌우 거울)
fr18 = s18.place("315프레임", _M, (0.0, _t14 / 2 + _tip14, 0.0))
_c10 = _fh(fr18, _x15(10), 5)
f17_18 = s18.place_rest("17프레임", _cols(-_Z, _Y, _X), "h1", fr18, _c10, toward=(0, 1, 0), dir=[0, 1, 0], joinOrder=1)
f17_18.extra["arrowFrom"] = {"name": "315프레임", "hole": _c10, "myHole": "h1", "into": True}
_lb18 = s18.attach("링크볼트", np.eye(3), {"p1": (f17_18, "h1")}, joinOrder=2)
s18.place_rest("너트", _FLIP, "h1", fr18, _c10, toward=(0, -1, 0), via=(_lb18, "p1"), dir=[0, -1, 0], recv=True, joinOrder=3,
               hover=float(partlib.get("링크볼트")["pegs"][0]["len"]) + float(partlib.get("315프레임")["size"][2]) + mv.auto_hover.__defaults__[0])
s18.cam = (-0.87, 0.75, False, None, None, None); s18.camSrc = "fit"   # mkfit3d (fits/18_P.json, 8점 1.27px)

# ── 19 ── 교재 83쪽 19번: 창고 10 — 15번의 거울(1열 = +X). 315 A줄(가까운 +Z)에 135브라켓, C줄에 26브라켓. 135브라켓 3(1·3열, 날개가 1열 바깥 +X), 26브라켓 2(9·15열), 8볼트 12·너트 12. 315 링: A1·A3·C9·C15.
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 15번과 좌우가 반대예요. 315프레임 1개와 115프레임 2개를 나란히 놓고, 1·3열 밑에 135브라켓 3개, 9·15열 밑에 26브라켓 2개를 대요. 8볼트 12개를 밑에서 끼우고 위에서 너트 12개로 조여요."
fr19 = s19.place("315프레임", _M, (0.0, float(_n15("26브라켓")["size"][1]) + _t15 / 2, 0.0))
br26_19 = {}
for _c in (9, 15):
    br26_19[_c] = s19.place_next("26브라켓", _R26d, "h2", fr19, _fh(fr19, _x15(_c), 5), offset=(0, -(_t15 + _bt15("26브라켓", "h2")) / 2, 0), dir=[0, -1, 0], joinOrder=1)
_p115b = [s19.place_next("115프레임", _M, "h9", br26_19[9], _bh, offset=(0, (_t15 + _bt15("26브라켓", _bh)) / 2, 0), dir=[0, 1, 0], joinOrder=1) for _bh in ("h4", "h6")]
for _q in _p115b: _q.extra["hover"] = 0.01
_joins19 = []
for _fr, _z in ((fr19, -5), (_p115b[0], 0), (_p115b[1], 0)):
    _h1, _h3 = _fh(_fr, _x15(1), _z), _fh(_fr, _x15(3), _z)
    _br = s19.place_next("135브라켓", _M, "h1", _fr, _h1, offset=(0, -(_t15 + _bt15("135브라켓", "h1")) / 2, 0), dir=[0, -1, 0], joinOrder=1)
    _joins19 += [(_fr, _h1, _br, "h1"), (_fr, _h3, _br, "h2")]
for _c in (9, 15):
    for _fr, _z, _bh in ((fr19, 5, "h2"), (_p115b[0], 0, "h4"), (_p115b[1], 0, "h6")):
        _joins19.append((_fr, _fh(_fr, _x15(_c), _z), br26_19[_c], _bh))
for _fr, _h, _br, _bh in _joins19:
    _b = s19.attach("8볼트", _FLIP, {"p1": (_br, _bh)}, joinOrder=2)
    s19.recv("너트", np.eye(3), {"h1": (_b, "p1")}, against=(_fr, _h), dir=[0, 1, 0], joinOrder=3)
s19.cam = (-0.63, 0.72, False, None, None, None); s19.camSrc = "fit"   # mkfit3d (fits/19_P.json, 9점 0.93px)

# ── 20 ── 교재 83쪽 20번: 창고 9 — 16번의 거울. 18번 판을 세워(C줄이 위) 19번 묶음 26브라켓 끝 날개에 1·7열 × A·C 줄, 앞에서 8볼트 4·날개 뒤 너트 4.
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] 18번에서 만든 315프레임을 세워 1·7열의 A줄·C줄 구멍을 26브라켓 2개의 끝 날개에 대고, 8볼트 4개를 끼워 뒤에서 너트 4개로 조여요."
_v7, _v8 = br26_19[9].hole("h7"), br26_19[9].hole("h8")
_goal20 = np.array((-(_x15(9) - _x15(1)), (_v7["pos"][1] + _v8["pos"][1]) / 2, _v7["pos"][2] + _v7["len"] / 2 + _t15 / 2))
s20.move_made(Group("19번", list(s19.parts)), np.eye(3), pivot=(0, 0, 0), shift=(0, 0, 0), hover=0.01, group="19번", noGuide=True)
s20.move_made(Group("18번", list(s18.parts)), _Q16, pivot=fr18.p.copy(), shift=_goal20 - fr18.p, dir=[0, 0, 1], hover=_hv16, group="18번", marks="auto", recv=[fr18])
for _bc, _pc in ((9, 1), (15, 7)):
    for _z, _wh in ((5, "h7"), (-5, "h8")):
        _h = _fh(fr18, _x15(_pc), _z)
        _b = s20.attach("8볼트", _Q16 @ _M, {"p1": (fr18, _h)}, hostPose=True, joinOrder=2, hover=_hv16 + _len16 + _gap16)
        s20.recv("너트", _Rn16, {"h1": (_b, "p1")}, against=(br26_19[_bc], _wh), dir=[0, 0, -1], joinOrder=3)
s20.cam = (0.13, 0.94, False, None, None, None); s20.camSrc = "fit"   # mkfit3d (fits/20_P.json, 10점 0.41px)

# ── 21 ── 교재 83쪽 21번: 17번의 좌우 거울(대칭면 z=0). 18~20번 손 묶음을 눕혀(315 인쇄면 위, C줄 = 안쪽 +Z, 1열 = -X) 뒤 팔에 올린다. 바깥 A줄 5열 = 뒤 팔 10서포트(너트),
#   A줄 15열 = 링크볼트 위 10서포트(초록, 너트 없음), 17프레임 7열 = 서보 혼 x<0 쪽 5서포트(너트). 뒤 팔이 벌어지는 각은 17번처럼 결합 점에서 계산한다(손 각도 없음).
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 21] 17번과 좌우가 반대예요. 두 번째 손 묶음을 눕혀 315프레임 A줄 5열·15열 구멍을 뒤 팔의 10서포트 2개에 끼우고, 17프레임 끝 구멍은 혼 위의 남은 5서포트에 끼워요. 5열과 17프레임 끝에 위에서 너트를 조여요."
_back = s12.parts[0:6] + [q for q in s13.parts if q.n == "와셔" and q.p[2] < 0]
_s10a2 = next(q for q in _back if q.n == "10서포트")                                              # 뒤 팔 1열 서포트(책 분홍 링)
_s10p2 = next(q for q in s13.parts if q.n == "10서포트" and q.p[2] < 0)                          # 링크볼트 위 서포트(책 초록 링, 뒤 팔의 축)
_s52 = next(q for q in s7.parts if q.n == "5서포트" and q.p[0] < 0)                              # 혼 위 남은 5서포트(17프레임 끝)
_R21h = _cols(-_X, _Z, _Y)                                                                        # 눕히기 + 앞뒤 돌리기(C줄이 위 → 안쪽 +Z, 1열 = -X)
_a5, _a15 = _fh(fr18, _x15(5), -5), _fh(fr18, _x15(15), -5)                                       # 315 A줄 5열·15열(오른손의 바깥 줄)
_t21 = _root(_s10a2) + _up * _t15 / 2 - _R21h @ fr18.hole(_a5)["pos"]
def _lay21(h): return _R21h @ h["pos"] + _t21
assert np.linalg.norm((_lay21(fr18.hole(_a15)) - _root(_s10p2))[[0, 2]]) < 1.5, "315 A15 가 링크볼트 서포트 위가 아니다"
_piv2 = _root(_s10p2) * np.array((1.0, 0.0, 1.0))
_h1, _h7 = _lay21(f17_18.hole("h1")), _lay21(f17_18.hole("h7"))
_S72 = _root(_s52) + _up * _half
_L, _S = (_h1 - _piv2)[[0, 2]], (_S72 - _piv2)[[0, 2]]
_hor = np.sqrt(np.linalg.norm(_h7 - _h1) ** 2 - (_S72[1] - _h1[1]) ** 2)
_th = np.arccos((_L @ _L + _S @ _S - _hor ** 2) / (2 * np.linalg.norm(_L) * np.linalg.norm(_S)))
_phi2 = (_ang(_S) + _th - _ang(_L) + np.pi) % (2 * np.pi) - np.pi                                 # 17번과 거울이라 각 부호가 반대
_RY2 = np.array(((np.cos(_phi2), 0, -np.sin(_phi2)), (0, 1, 0), (np.sin(_phi2), 0, np.cos(_phi2))))
print("21번 뒤 팔 벌어짐 각(도):", round(float(np.degrees(_phi2)), 2))
_hand2 = list(s18.parts) + list(s19.parts) + list(s20.parts)
_R21 = _RY2 @ _R21h
_sh21 = _RY2 @ (_t21 - _piv2) + _piv2
s21.move_made(Group("뒤 팔", list(_back)), _RY2, pivot=_piv2, hover=0.01, group="뒤 팔", noGuide=True)   # 링크볼트를 축으로 벌어진다(책에 화살표 없음)
_marks21 = {id(fr18): [rnd(_root(_s10a2)), rnd(_root(_s10p2))], id(f17_18): [rnd(_root(_s52))]}
s21.move_made(Group("손2", _hand2), _R21, pivot=(0, 0, 0), shift=_sh21, dir=[0, 1, 0], hover=_hv17, group="손2", marks=_marks21, recv=[fr18, f17_18])
_a, _b = f17_18.hole("h1")["pos"], f17_18.hole("h7")["pos"]                                     # 17프레임 연결대만 링크볼트 둘레로 5서포트까지(17번과 같은 계산)
_end = (float(partlib.get("17프레임")["size"][0]) - float(np.linalg.norm(_b - _a))) / 2
_ang21 = _ang((_S72 - _a)[[0, 2]]) - _ang((_b - _a)[[0, 2]])
_Ry21 = np.array(((np.cos(_ang21), 0, -np.sin(_ang21)), (0, 1, 0), (np.sin(_ang21), 0, np.cos(_ang21))))
s21.move_made(Group("17 연결대2", [f17_18]), _Ry21, pivot=_a, dir=[0, 1, 0], hover=_hv17, group="손2", marks=_marks21, recv=[f17_18])
_a, _b = f17_18.hole("h1")["pos"], f17_18.hole("h7")["pos"]
_u = (_b - _a) / np.linalg.norm(_b - _a)
_c0 = _a - _u * _end - _up * _half
_from, _goal_dir = (_b - _c0) / np.linalg.norm(_b - _c0), (_S72 - _c0) / np.linalg.norm(_S72 - _c0)
_k = np.cross(_from, _goal_dir); _K = np.array(((0, -_k[2], _k[1]), (_k[2], 0, -_k[0]), (-_k[1], _k[0], 0)))
_Rt2 = np.eye(3) + _K + _K @ _K / (1 + _from @ _goal_dir)
s21.move_made(Group("17 연결대2", [f17_18]), _Rt2, pivot=_c0, dir=[0, 1, 0], hover=_hv17, group="손2", marks=_marks21, recv=[f17_18])
for _fr, _hid, _sup in ((fr18, _a5, _s10a2), (f17_18, "h7", _s52)):
    s21.place_rest("너트", np.eye(3), "h1", _fr, _hid, toward=(0, 1, 0), via=(_sup, "p1"), dir=[0, 1, 0], recv=True, joinOrder=3, hostPose=True, hover=_hvn)
s21.cam = (1.97, 0.77, False, None, None, None); s21.camSrc = "fit"   # mkfit3d (fits/21_P.json, 8점 1.90px)

# ── 22 ── 교재 84쪽 22번: 115프레임 1개를 몸통 앞(손목 쪽 +X) 9번 115 위의 10서포트 2개에 가로로 얹어(5·11열, 1열 = 앞팔 쪽 +Z) 위에서 너트 2개.
#   아래 115(10번, x=34)의 1·3열과 13·15열 밑에 22브라켓 2개(날개는 바깥·아래)를 대고 위에서 5볼트 4개(브라켓 나사산, 너트 없음).
s22 = SKEL[21]; s22.kw.pop("noPart", None)
s22.note = "[교재 22] 새 115프레임의 5열·11열 구멍을 10서포트 2개에 끼우고 위에서 너트 2개로 조여요. 아래 115프레임 양 끝(1·3열, 13·15열) 밑에 22브라켓 2개를 날개가 아래로 가게 대고, 위에서 5볼트 4개를 끼워 조여요."
_sup22 = sorted((q for q in s9.parts if q.n == "10서포트"), key=lambda q: -float(q.p[2]))   # [+Z = 5열, -Z = 11열]
_t115 = float(partlib.get("115프레임")["size"][1])
pl22 = s22.recv("115프레임", pl9.R, {"h5": (_sup22[0], "p1"), "h11": (_sup22[1], "p1")}, dir=[0, 1, 0], hostPose=True, holeThick=True, joinOrder=1)
for _sup, _hid in zip(_sup22, ("h5", "h11")):
    s22.place_rest("너트", np.eye(3), "h1", pl22, _hid, toward=(0, 1, 0), via=(_sup, "p1"), dir=[0, 1, 0], recv=True, joinOrder=2, hostPose=True)
br22 = []
for _Rb, _h1, _h2 in ((_cols(_Z, -_Y, _X), "h1", "h3"), (_cols(-_Z, -_Y, -_X), "h15", "h13")):   # 앞(+Z, 1·3열) · 뒤(-Z, 15·13열)
    _br = s22.place_next("22브라켓", _Rb, "h1", pl10, _h1, offset=(0, -(_t115 + _bt15("22브라켓", "h1")) / 2, 0), dir=[0, -1, 0], joinOrder=1)
    br22.append(_br)
    for _hid in (_h1, _h2):
        s22.attach("5볼트", np.eye(3), {"p1": (pl10, _hid)}, hostPose=True, joinOrder=2)
s22.cam = (1.70, 0.75, False, None, None, None); s22.camSrc = "fit"   # mkfit3d (fits/22_P.json, 12점 1.78px)

# ── 23 ── 교재 84쪽 23번: 창고 4 팔 묶음 전체를 창고 1 옆판 상자의 왼쪽 끝(x=-55 열)으로 옮겨, 22브라켓 날개 구멍 2개씩을 양쪽 옆판 안쪽에 대고(B·C줄, 위에서 둘째·셋째 줄) 바깥에서 5볼트 4개.
#   날개 바깥 폭 81 < 옆판 안쪽 폭 83.9 → 양쪽 1.45mm 씩 남는다(팔을 가운데에 둠, 부품 규격 차이 추정).
import moves_meta as mv
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 팔 묶음을 옆판 상자의 끝에 넣어 22브라켓 2개의 세운 날개 구멍을 양쪽 옆판 끝 구멍(위에서 둘째·셋째 줄)에 맞추고, 바깥에서 5볼트 4개를 끼워 조여요."
_arm23 = [q for st in A.steps[:22] if st.index in s23.kw["showMade"] for q in st.parts]
_plates = (pl, pl5)                                              # 1번 옆판(뒤 z=6) · 5번 옆판(앞 z=92)
def _hole_at(plate, y): return min(plate.conn["holes"], key=lambda h: float(np.linalg.norm(plate.hole(h["id"])["pos"][:2] - np.array((-55.0, y)))))["id"]
_w = br22[0].hole("h3")["pos"]
_sh23 = np.array((-55.0 - _w[0], 65.5 - _w[1], (pl.p[2] + pl5.p[2]) / 2))
_marks23 = {}
for _br in br22:
    _plate = pl5 if _br.p[2] > 0 else pl
    _face = _plate.p[2] - np.sign(_br.p[2]) * _t / 2            # 옆판 안쪽 면
    _marks23[id(_br)] = [rnd(np.array((-55.0, float(_br.hole(_h)["pos"][1] + _sh23[1]), _face))) for _h in ("h3", "h4")]
s23.move_made(Group("팔", _arm23), np.eye(3), pivot=(0, 0, 0), shift=_sh23, dir=[-1, 0, 0], hover=3 * mv.auto_hover.__defaults__[0], group="팔", marks=_marks23, recv=br22)
for _plate, _Rb in ((pl, _cols(_X, -_Z, _Y)), (pl5, _cols(_X, _Z, -_Y))):
    for _y in (65.5, 55.5):
        s23.attach("5볼트", _Rb, {"p1": (_plate, _hole_at(_plate, _y))}, hostPose=True, joinOrder=2)
s23.cam = (0.06, 0.99, False, None, None, None); s23.camSrc = "fit"   # mkfit3d (fits/23_P.json, 10점 1.16px)

# ── 24 ── 교재 84쪽 24번: 책은 상자를 위아래 뒤집어(39브라켓이 위) 건전지 케이스를 두 39브라켓의 눕힌 날개(h10·h12, 10mm 간격)에 얹는다.
#   케이스 날개 구멍 = 선(손 -X) 쪽 끝에서 5·7번째(h5·h7 = 5번 옆판 쪽, h18·h20 = 1번 옆판 쪽). 5볼트 4개를 위(케이스 쪽)에서.
#   날개 구멍 폭 70 ↔ 39브라켓 구멍 폭 72.9 → 양쪽 1.45mm 어긋남(23번과 같은 부품 규격 차이, 가운데에 둠).
s24 = SKEL[23]; s24.kw.pop("noPart", None)
s24.note = "[교재 24] 로봇 상자를 뒤집어요. 건전지 케이스를 선이 손 쪽으로 가게 39브라켓 2개에 얹고, 케이스 날개 구멍(선 쪽에서 5·7번째)에 5볼트 4개를 끼워 조여요."
_all24 = [q for st in A.steps[:23] for q in st.parts]
_Hflip = max(float(q.p[1] + np.abs(q.R[1]) @ (np.array(q.conn["size"], float) / 2)) for q in _all24)
s24.move_made(Group("전체", _all24), _FLIP, pivot=(0, 0, 0), shift=(0, _Hflip, 0), noGuide=True, hover=0.01)
# 3P 케이블 줄(4번 bands)은 부품 이동을 따라오지 않는다 — 뒤집은 번호에서는 같은 줄을 뒤집은 좌표로 다시 적고, 25번에서 원래 좌표로 돌린다.
s24.kw["bands"] = [dict({k: v for k, v in b.items() if k != "follow"}, pts=[[round(float(v), 2) for v in _FLIP @ np.array(q, float) + (0, _Hflip, 0)] for q in b["pts"]]) for b in s4.kw["bands"]]
def _bl(part, h): return float(partlib.get(part)["holes"][[c["id"] for c in partlib.get(part)["holes"]].index(h)]["len"])
_h12 = br39.hole("h12")["pos"]
_zc24 = (br39.hole("h12")["pos"][2] + br39b.hole("h10")["pos"][2]) / 2
_Rc24 = _cols(_Z, _Y, -_X)   # 날개가 아래(브라켓 쪽), 선(+z) = 손(-X)
case = s24.place_next("건전지 케이스", _Rc24, "h20", br39, "h12", offset=(0, (_bl("39브라켓", "h12") + _bl("건전지 케이스", "h20")) / 2, _zc24 + 35 - _h12[2]), dir=[0, 1, 0], joinOrder=1)
for _hid in ("h18", "h20", "h5", "h7"):
    s24.attach("5볼트", np.eye(3), {"p1": (case, _hid)}, hostPose=True, joinOrder=2)
s24.cam = (0.42, 0.69, False, None, None, None); s24.camSrc = "fit"   # mkfit3d (fits/24_P.json, 10점 2.95px)

# ── 25 ── 교재 85쪽 25번: 상자를 다시 바로 세워 위 22브라켓 날개 4곳(x -35·+25)에 메인보드 네 모서리 구멍(h1·h13·h14·h26)을 대고 5볼트 4개. 노란 버튼 = +X(뒤).
s25 = SKEL[24]; s25.kw.pop("noPart", None)
s25.note = "[교재 25] 상자를 바로 세우고, 메인보드1을 위 22브라켓 4곳에 얹어 네 모서리 구멍에 5볼트 4개를 끼워 조여요. 노란 버튼이 뒤(손 반대쪽)를 향해요."
s25.move_made(Group("전체", _all24 + list(s24.parts)), _FLIP, pivot=(0, 0, 0), shift=(0, _Hflip, 0), noGuide=True, hover=0.01)
_wing = next(q for q in s1.parts if q.n == "22브라켓" and q.p[0] > 0)
_wing5 = next(q for st in A.steps[4:6] for q in st.parts if q.n == "22브라켓" and q.p[0] > 0)
_w0 = _wing.hole("h3")["pos"]
_zc25 = (_w0[2] + _wing5.hole("h3")["pos"][2]) / 2
_Rm25 = _cols(-_Z, _Y, _X)   # 버튼(로컬 +z) → +X
mb = s25.place_next("메인보드1", _Rm25, "h14", _wing, "h3", offset=(0, (_bl("22브라켓", "h3") + _bl("메인보드1", "h14")) / 2, _zc25 - 35 - _w0[2] if _w0[2] < _zc25 else _zc25 + 35 - _w0[2]), dir=[0, 1, 0], joinOrder=1)
for _hid in ("h1", "h13", "h14", "h26"):
    s25.attach("5볼트", np.eye(3), {"p1": (mb, _hid)}, hostPose=True, joinOrder=2)
s25.kw["bands"] = [{k: v for k, v in x.items() if k != "follow"} for x in s4.kw["bands"]]
s25.cam = (0.85, 0.48, False, None, None, None); s25.camSrc = "fit"   # mkfit3d (fits/25_P.json, 6점 2.68px)

# ── 26 ── 교재 85쪽 26번: 선 연결(부품 없음). 전원(건전지 케이스 → 메인보드 BAT) · 터치센서 → IN A · 서보모터 → OUT 3(검정 선 위).
#   선은 잭 + 짧은 토막만(5_부품사전 '3P 케이블'). 핀: OUT 3 = 로컬 x -15.4, IN A = INPUT 안쪽 첫 줄 x +10.2(책 26번 사진), z -27.75·-26·-24.25, 검정이 -z(책 위쪽).
_V = lambda q, x, y, z: [round(float(v), 2) for v in q.p + q.R @ np.array((x, y, z), float)]
def _ln(pts, r, c): return {"pts": pts, "closed": False, "r": r, "color": c}
def _tie3(q, x, y, z, c): return _ln([_V(q, x, y, z - 2.7), _V(q, x, y, z + 2.7)], 1.8, c)
def _jack(x, col, bend):   # 메인보드 3P 잭 + 짧은 3선 + 짝 색 띠
    out = [_ln([_V(mb, x, 6.4, -26.0), _V(mb, x, 11.5, -26.0)], 2.4, 0x111111)]
    for dz, c in ((-1.75, 0x111111), (0.0, 0xe8dfc4), (1.75, 0xe8dfc4)):
        out.append(_ln([_V(mb, x, 11.5, -26.0 + dz), _V(mb, x, 18, -27 + dz), _V(mb, x + bend, 22, -34 + dz), _V(mb, x + 2 * bend, 19, -41 + dz)], 0.7, c))
    return out + [_tie3(mb, x, 14.5, -26.0, col)]
_power = ([_ln([_V(mb, -16.5, 1.5, 35.5), _V(mb, -16.5, 1.5, 40.5)], 2.4, 0x111111), _ln([_V(mb, -16.5, 1.5, 40.5), _V(mb, -18, 0, 46), _V(mb, -22, -6, 49)], 1.2, 0x111111), _tie3(mb, -16.5, 1.5, 38.5, 0xff2d75),
           _ln([_V(case, 0, 0, 35.5), _V(case, 0, 0, 40.5)], 2.4, 0x111111), _ln([_V(case, 0, 0, 40.5), _V(case, 2, 0, 47)], 1.2, 0x111111), _tie3(case, 0, 0, 38.5, 0xff2d75)])
_cables = _power + _jack(10.2, 0x22c55e, 2.0) + _jack(-15.4, 0xef4444, -2.0) + [_ln([_V(sv, 42.0, -14.0, -2.7), _V(sv, 42.0, -14.0, 2.7)], 1.8, 0xef4444)]
for _z, _c in ((2.25, 0x111111), (0.0, 0xe8dfc4), (-2.25, 0xe8dfc4)):   # 서보 쪽: 부품 선 토막 끝(로컬 x 31.7)에서 이어 보이게
    _cables.append(_ln([_V(sv, 31.0, -14.0, _z), _V(sv, 42.0, -14.0, _z)], 0.8, _c))
# 모드 불 7번 = 2·3번 칸(design-assembly.js met17, leds [2,3]). 메타 보드 칸 x -5.5·+4.5, z -15.5, 높이 6.3
_mode = [_ln([_V(mb, x - 1.6, 6.3, -15.5), _V(mb, x + 1.6, 6.3, -15.5)], 1.45, 0x29a9e0) for x in (-5.5, 4.5)]
_base = s25.kw["bands"]
s25.kw["bands"] = _base + [dict(b, follow="25:%d" % s25.parts.index(mb)) for b in _mode]
s26 = SKEL[25]; s26.kw.pop("noPart", None); s26.kw["madeNoPart"] = True
s26.note = "[교재 26]\n1. 전원 케이블을 연결합니다.\n2. 터치센서 케이블은 IN A 에 연결합니다.\n3. 서보모터 케이블은 OUT 3 에 연결합니다.\n▶ 검정색 선이 위로 오게 연결합니다."
s26.kw["bands"] = _base + _mode + _cables
s26.cam = (1.5708, 0.05, False, None, None, None); s26.camSrc = "fit"
A.meta["finalBands"] = s26.kw["bands"]
A.meta["finalSlot"] = 0

import stepchecks_meta; stepchecks_meta.apply(A, "met17")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met17_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met17_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
