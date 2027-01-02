# 메타 2권 악어로봇 크로커(교재 92~100쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 31개 종류):
#   111프레임 4
#   22브라켓 8
#   5볼트 41
#   315프레임 2
#   37프레임 4
#   8볼트 45
#   너트 41
#   323프레임 1
#   135브라켓 1
#   20서포트 8
#   DC모터 2
#   작은기어 2
#   메인프레임 2
#   10서포트 7
#   23브라켓 5
#   서보모터 1
#   17프레임 2
#   모터 혼 1
#   링크볼트 2
#   경첩 2
#   39브라켓 4
#   30서포트 5
#   26브라켓 2
#   데코바퀴 2
#   15서포트 2
#   링크너트 2
#   큰기어 2
#   작은바퀴 2
#   메인보드1 1
#   건전지 케이스 1
#   리모컨 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib_meta.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib_meta import *

A = Asm("met-2-met18", "악어로봇 크로커", "교재 92~100쪽 · 악어로봇 크로커 (1~26단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="리모컨은 조립하지 않는 부품이에요. 번호 조립은 아직 시작 전이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met18_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met18_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 92, 2: 92, 3: 92, 4: 93, 5: 93, 6: 93, 7: 94, 8: 94, 9: 94, 10: 95, 11: 95, 12: 95, 13: 96, 14: 96, 15: 96, 16: 97, 17: 97, 18: 97, 19: 98, 20: 98, 21: 98, 22: 99, 23: 99, 24: 99, 25: 100, 26: 100}
_USED = {1: '111프레임 2, 22브라켓 4, 5볼트 4', 2: '315프레임 2, 37프레임 2, 8볼트 4, 너트 4', 3: '8볼트 4', 4: '323프레임 1, 135브라켓 1, 20서포트 2, 8볼트 6, 너트 8', 5: 'DC모터 2, 5볼트 4', 6: '작은기어 2', 7: '메인프레임 1, 10서포트 5, 20서포트 4, 5볼트 9', 8: '23브라켓 2, 너트 4', 9: '서보모터 1, 8볼트 2, 너트 2', 10: '17프레임 2, 모터 혼 1, 링크볼트 1, 8볼트 1, 너트 2', 11: '8볼트 1', 12: '22브라켓 2, 5볼트 4', 13: '경첩 2, 37프레임 2, 39브라켓 2, 5볼트 4, 8볼트 4, 너트 4', 14: '5볼트 4', 15: '메인프레임 1, 23브라켓 1, 30서포트 5, 8볼트 7, 너트 2', 16: '26브라켓 2, 8볼트 4, 너트 4', 17: '8볼트 4, 너트 4', 18: '링크볼트 1, 너트 1', 19: '데코바퀴 2, 10서포트 2, 5볼트 2, 너트 2', 20: '22브라켓 2, 5볼트 4', 21: '111프레임 2, 23브라켓 2, 8볼트 4, 너트 4', 22: '5볼트 4', 23: '15서포트 2, 39브라켓 2, 링크너트 2', 24: '20서포트 2, 큰기어 2, 작은바퀴 2, 5볼트 4', 25: '메인보드1 1, 건전지 케이스 1, 8볼트 4', 26: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 2, 3: 1, 4: 1, 5: 1, 6: 1, 7: 3, 8: 3, 9: 3, 10: 4, 11: 3, 12: 3, 13: 5, 14: 3, 15: 6, 16: 6, 17: 3, 18: 3, 19: 3, 20: 1, 21: 7, 22: 1, 23: 8, 24: 1, 25: 1, 26: 1}
_HIST = {2: '새 묶음은 창고 2에서 시작', 3: '창고 2 묶음을 불러와 창고 1 묶음과 합침', 7: '새 묶음은 창고 3에서 시작', 10: '새 묶음은 창고 4에서 시작', 11: '창고 4 묶음을 불러와 창고 3 묶음과 합침', 13: '새 묶음은 창고 5에서 시작', 14: '창고 5 묶음을 불러와 창고 3 묶음과 합침', 15: '새 묶음은 창고 6에서 시작', 17: '창고 6 묶음을 불러와 창고 3 묶음과 합침', 20: '창고 3 묶음을 불러와 창고 1 묶음과 합침', 21: '새 묶음은 창고 7에서 시작', 22: '창고 7 묶음을 불러와 창고 1 묶음과 합침', 23: '새 묶음은 창고 8에서 시작', 24: '창고 8 묶음을 불러와 창고 1 묶음과 합침'}
# 04 창고 정리(A3a) — 번호마다 책 그림(refs/met18/NN.jpg)을 보고 정한 값. SHOW = 그 번호 그림에 합쳐서 보이는 다른 창고 번호, HIDE = 그림에 없는 다른 창고 번호.
_r = lambda a, b: list(range(a, b + 1))
_SHOW = {3: [2], 11: [10], 14: [13], 17: [15, 16], 20: _r(7, 19), 22: [21], 24: [23]}
_HIDE = {2: [1], 7: _r(1, 6), 8: _r(1, 6), 9: _r(1, 6), 10: _r(1, 9), 11: _r(1, 6), 12: _r(1, 6), 13: _r(1, 12), 14: _r(1, 6), 15: _r(1, 14), 16: _r(1, 14),
         17: _r(1, 6), 18: _r(1, 6), 19: _r(1, 6), 21: _r(1, 20), 23: _r(1, 22)}
_LOC = {}   # 번호 -> 지금 있는 창고(숨긴 것의 보관 이름)
for _n in range(1, 27):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIDE: _s.kw["hideMade"] = {str(_j): "창고 %d 보관" % _LOC[_j] for _j in _HIDE[_n]}
    if _n in _SHOW: _s.kw["showMade"] = _SHOW[_n]
    for _j in _SHOW.get(_n, []) + [_n]: _LOC[_j] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# ── 1 ── 교재 92쪽 1번: 111프레임 2벌(나란히, z 50 — 책 그림 PnP 로 읽은 간격) + 각각 22브라켓 2개(밑, 세운 팔 바깥 끝) + 5볼트 2개(3·9번 구멍, 위에서). 너트 없음(22브라켓 나사산).
s1 = A.steps[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 111프레임 2개에 22브라켓을 2개씩 아래에 대고, 3번과 9번 구멍에 5볼트로 조여요. 너트는 쓰지 않아요." + s1.note[s1.note.find("\n▣"):]
_I = np.eye(3)
_hl = lambda n, h="h1": next(k for k in partlib.get(n)["holes"] if k["id"] == h)["len"]   # 구멍 연결점 두께
_face = lambda host, hh, n, ph="h1": (host.hole(hh)["len"] + _hl(n, ph)) / 2   # 두 판이 면으로 닿을 때 구멍 가운데 사이
_head = lambda n: partlib.get(n)["size"][1] - partlib.get(n)["pegs"][0]["len"]   # 볼트 머리 두께
_col = lambda n, a, b: float(np.linalg.norm(np.subtract(*[next(k for k in partlib.get(n)["holes"] if k["id"] == h)["pos"] for h in (a, b)])))   # 두 구멍 거리
_f1 = s1.place("111프레임", _I, (0, partlib.get("111프레임")["size"][1] / 2 + partlib.get("22브라켓")["size"][1], 0))   # 브라켓 날개 끝이 바닥(y=0)
_f2 = s1.place_next("111프레임", _I, "h1", _f1, "h1", offset=(0, 0, _col("315프레임", "h1", "h11")))   # 315의 1칸·11칸 간격 — 둘째 벌 — 책처럼 앞(+Z)에 나란히
for _f in (_f1, _f2):
    for _side, _hole in ((-1, "h3"), (1, "h9")):
        _bt = s1.attach("5볼트", _I, {"p1": (_f, _hole)}, joinOrder=2)   # 너트 없음: 브라켓 먼저(1), 볼트 마지막(2)
        _R = np.column_stack([(_side, 0, 0), (0, -1, 0), np.cross((_side, 0, 0), (0, -1, 0))]).astype(float)   # 팔은 위(프레임 밑), 세운 날개는 아래·바깥 끝
        s1.recv("22브라켓", _R, {"h2": (_bt, "p1")}, dir=[0, -1, 0], against=(_f, _hole), holeThick=True, joinOrder=1)
s1.cam = (-0.35, 0.79, False, None, None, None); s1.camSrc = "fit"

# ── 2 ── 교재 94쪽 2번: 315프레임(위) 1~3열 밑에 37프레임 5~7열을 겹치고, 315의 3열 A·C(h33·h3) = 37의 7열 A·C(h21·h7)에 8볼트를 위에서, 너트(넓은 면이 프레임)를 아래에서. 같은 것 2벌(창고 2, z 50 — 1번 두 벌과 같음, 책 2번 구멍 점 PnP 51.5).
s2 = A.steps[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 315프레임 밑에 37프레임을 3칸 겹치고, 315프레임 3번 줄 A·C 구멍에 8볼트를 넣어 아래에서 너트로 조여요. 같은 것을 2개 만들어요." + s2.note[s2.note.find("\n▣"):]
_t = partlib.get("37프레임")["size"][1]
_a1 = s2.place("315프레임", _I, (0, partlib.get("8볼트")["pegs"][0]["len"] - _t / 2, 0))   # 8볼트 끝이 바닥(y=0)에 닿는 높이
_a2 = s2.place_next("315프레임", _I, "h1", _a1, "h1", offset=(0, 0, _col("315프레임", "h1", "h11")))
_Rn = np.diag([1.0, -1.0, -1.0])   # 너트 넓은 면(-y)이 위(프레임 쪽)
for _a in (_a1, _a2):
    _bts = [s2.attach("8볼트", _I, {"p1": (_a, _h)}, joinOrder=2) for _h in ("h33", "h3")]
    _b = s2.recv("37프레임", _I, {"h21": (_bts[0], "p1"), "h7": (_bts[1], "p1")}, dir=[0, -1, 0], against=(_a, "h33"), holeThick=True, joinOrder=1)
    for _bt, _h in zip(_bts, ("h21", "h7")):
        s2.recv("너트", _Rn, {"h1": (_bt, "p1")}, dir=[0, -1, 0], against=(_b, _h), holeThick=True, joinOrder=3)
s2.cam = (-0.16, 0.34, False, None, None, None); s2.camSrc = "fit"

# ── 3 ── 교재 92쪽 3번: 2번의 315+37 두 벌을 90° 돌려(315 1열이 -Z) 1번 111 두 개 위에 내려 315의 1열·11열(5칸) = 111의 양 끝 구멍 h1·h11, 8볼트 4개(위에서, 22브라켓 나사산·너트 없음). 315 앞(-X) 벌은 A줄, 뒤(+X) 벌은 C줄.
s3 = A.steps[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 315프레임 두 벌을 111프레임 두 개 위에 가로질러 놓고, 끝에서 5칸 자리(1칸과 11칸)를 8볼트 4개로 22브라켓에 조여요." + s3.note[s3.note.find("\n▣"):]
_t111 = partlib.get("111프레임")["size"][1]
# 37이 315 밑 1~3열에만 있어 11칸 쪽 315 아래는 2mm 뜬다(111 두 개는 같은 높이, 37 두께 — 추정)
_Ry = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float)   # 315의 +x(칸 번호) → +Z
_rails = []
_sets = [[q for q in s2.parts if abs(q.p[2] - _a.p[2]) < 20] for _a in (_a2, _a1)]   # 옮기기 전에 두 벌을 나눠 둔다
for _k, (_a, _h_col1, _h_col11, _side) in enumerate(((_a2, "h31", "h41", "h1"), (_a1, "h1", "h11", "h11"))):   # (2번 앞 벌=앞(-X)·A줄, 뒤 벌=뒤(+X)·C줄, 111의 구멍)
    _g = _sets[_k]
    _hp = _f1.hole(_side)["pos"]
    _at = lambda h: _a.p + _Ry @ (h["pos"] - _a.p)   # 돌린 뒤 구멍 자리
    _ha = _at(_a.hole(_h_col1)); _mv = _hp - _ha   # 315 1칸 구멍을 111 구멍 축에
    _p37 = next(q for q in _g if q.n == "37프레임")
    _h = min((_p37.hole(c["id"]) for c in _p37.conn["holes"]), key=lambda h: float(np.linalg.norm((_at(h) + _mv - _hp)[[0, 2]])))
    _mv[1] = (_hp[1] + _f1.hole(_side)["len"] / 2) - (_at(_h)[1] - _h["len"] / 2)   # 37 구멍 아랫면 = 111 구멍 윗면(면 결합)
    _mk = [rnd(_f1.hole(_side)["pos"] + np.array([0, _t111 / 2, 0])), rnd(_f2.hole(_side)["pos"] + np.array([0, _t111 / 2, 0]))]
    s3.move_made(Group("레일%d" % _k, _g), _Ry, pivot=_a.p.copy(), shift=tuple(float(v) for v in _mv), dir=[0, 1, 0], group="레일%d" % _k, marks={id(_a): _mk})
    _rails.append((_a, _h_col1, _h_col11))
for _a, _h_col1, _h_col11 in _rails:
    for _h in (_h_col1, _h_col11):
        s3.attach("8볼트", _I, {"p1": (_a, _h)}, joinOrder=2, hostPose=True)
s3.cam = (-0.77, 0.55, False, None, None, None); s3.camSrc = "fit"

# ── 4 ── 교재 93쪽 4번: 323프레임(1열이 -Z, A줄이 +X)을 두 111 위에 315와 나란히(가운데, 111 구멍 h5·h7), 8볼트 4(1·11열 A·C)·너트 4.
# 끝 21·23열 B줄 위에 135브라켓(2구 날개, 3구 날개는 +Z 바깥·위) 8볼트 2·너트 2. 315 두 벌의 5열 바깥 줄(h35·h5)에 20서포트 2 수나사 + 아래 너트 2.
s4 = A.steps[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 323프레임을 111프레임 두 개 위 가운데에 8볼트와 너트로 조이고, 끝에 135브라켓을 8볼트와 너트로 달아요(8볼트는 모두 6개). 315프레임 5칸 바깥 줄에는 20서포트를 세우고 아래에서 너트로 조여요." + s4.note[s4.note.find("\n▣"):]
_D = (0, -1, 0)
_f323 = s4.place_rest("323프레임", _Ry, "h47", _f1, "h7", toward=UP, dir=list(UP), joinOrder=1)
for _h, _hf, _f in (("h47", "h7", _f1), ("h1", "h5", _f1), ("h57", "h7", _f2), ("h11", "h5", _f2)):   # (323 구멍, 111 구멍, 111)
    _bt = s4.attach("8볼트", _I, {"p1": (_f323, _h)}, joinOrder=2)
    s4.place_rest("너트", _Rn, "h1", _f, _hf, toward=_D, via=(_bt, "p1"), dir=list(_D), recv=True, joinOrder=3)
_R135 = _Ry.T   # 2구 날개 local x → -Z(21·23열), 3구 날개는 +Z 바깥·위
_br = s4.place_rest("135브라켓", _R135, "h1", _f323, "h46", toward=UP, dir=list(UP), joinOrder=1)
for _hb, _hf in (("h1", "h46"), ("h2", "h44")):
    _bt = s4.attach("8볼트", _I, {"p1": (_br, _hb)}, joinOrder=2)
    s4.place_rest("너트", _Rn, "h1", _f323, _hf, toward=_D, via=(_bt, "p1"), dir=list(_D), recv=True, joinOrder=3)
for _a, _h in ((_a1, "h35"), (_a2, "h5")):
    _sp = s4.attach("20서포트", _I, {"p1": (_a, _h)}, joinOrder=1)
    s4.place_rest("너트", _Rn, "h1", _a, _h, toward=_D, via=(_sp, "p1"), dir=list(_D), recv=True, joinOrder=3)
s4.cam = (-1.25, 0.74, False, None, None, None); s4.camSrc = "fit"

# ── 5 ── 교재 93쪽 5번: DC모터 2개를 양 끝(±X) 22브라켓 세운 팔 바깥에 대고(귀 간격 50 = 브라켓 간격) 아래 구멍(h4)에 5볼트 2개씩(너트 없음, 22브라켓 나사산).
# 축은 바깥(±X), 두 모터 모두 축·모터선 쪽 끝이 +Z(책 5·6번) — 그래서 +X 모터는 뒤집혀 있다. 볼트는 귀의 가운데 구멍.
s5 = A.steps[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] DC모터 2개를 양 끝 22브라켓 아래 구멍에 대고 5볼트로 2개씩 조여요. 두 모터의 축은 바깥 좌우를 향하고, 너트는 쓰지 않아요." + s5.note[s5.note.find("\n▣"):]
_brks = [q for q in s1.parts if q.name.startswith("22브라켓")]
for _sx in (-1, 1):   # -X 모터(책 앞), +X 모터(책 뒤)
    _out = np.array([_sx, 0, 0], float)
    _Rm = np.column_stack([(0, 0, 1), _out, np.cross((0, 0, 1), _out)]).astype(float)   # local x(귀) → +Z, y(축) → 바깥
    _pair = sorted([q for q in _brks if q.p[0] * _sx > 0], key=lambda q: q.p[2])
    _hm = ("h6", "h7")   # (-Z 귀, +Z 귀) 의 가운데 구멍(책 5번 왼쪽 링)
    _th = (_pair[0].hole("h4")["len"] + next(h["len"] for h in partlib.get("DC모터")["holes"] if h["id"] == _hm[0])) / 2   # 귀 안쪽 면 = 브라켓 날개 바깥 면
    _m = s5.place_next("DC모터", _Rm, _hm[0], _pair[0], "h4", offset=tuple(_out * _th), dir=list(_out), joinOrder=1)
    _Rb = np.column_stack([np.cross(_out, (0, 0, 1)), _out, (0, 0, 1)]).astype(float)   # 볼트 머리가 바깥
    for _h in _hm:
        s5.attach("5볼트", _Rb, {"p1": (_m, _h)}, joinOrder=2)
s5.cam = (-2.03, 1.08, False, None, None, None); s5.camSrc = "fit"

# ── 6 ── 교재 93쪽 6번: 작은기어 2개를 두 DC모터의 육각 축(p1, ±X 바깥)에 바깥에서 끼운다(책 6번: 축 끝 링 ↔ 기어 구멍 링). 볼트 없음.
s6 = A.steps[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 작은기어 2개를 양쪽 DC모터의 육각 축에 바깥에서 끝까지 끼워요." + s6.note[s6.note.find("\n▣"):]
for _mt in [q for q in s5.parts if q.n == "DC모터"]:
    _d = float(np.sign(_mt.peg("p1")["dir"][0]))   # +1 = +X 쪽 모터
    s6.recv("작은기어", rot_z(-90 * _d), {"h1": (_mt, "p1")}, dir=[_d, 0, 0], joinOrder=1)
s6.cam = (-1.55, 0.92, False, None, None, None); s6.camSrc = "fit"

# ── 7 ── 교재 94쪽 7번: 새 창고(3) 메인프레임(긴 쪽 ±X, A줄 -Z, 1열 -X)에 10서포트 5개(책 링: 1열 A·중앙줄·H, 5열 A·H)와 20서포트 4개(7·12열 × 중앙줄·그 아래 줄),
# 수나사 위. 아래에서 5볼트 9개가 암나사에 조인다(서포트 먼저 1, 볼트 2). 구멍 id 는 책 링 픽셀을 구멍 9점 호모그래피·mkfit3d(평균 1.02px)로 대조.
s7 = A.steps[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 메인프레임 위에 10서포트 5개와 20서포트 4개를 세우고, 아래에서 5볼트 9개로 조여요. 서포트의 수나사가 위를 향해요." + s7.note[s7.note.find("\n▣"):]
_pl7 = s7.place("메인프레임", _I, (0, _hl("메인프레임") / 2 + _head("5볼트"), 0))   # 바닥 = 판 밑 볼트 머리 끝
_Rd = rot_x(180)   # 볼트 머리 아래 / 서포트 암나사 아래·수나사 위
for _name, _holes in (("10서포트", ("h105", "h53", "h1", "h109", "h5")), ("20서포트", ("h47", "h34", "h52", "h39"))):
    for _h in _holes:
        _bt = s7.attach("5볼트", _Rd, {"p1": (_pl7, _h)}, joinOrder=2)
        s7.recv(_name, _Rd, {"h1": (_bt, "p1")}, dir=[0, 1, 0], against=(_pl7, _h), holeThick=True, joinOrder=1)
s7.cam = (0.90, 0.74, False, None, None, None); s7.camSrc = "fit"

# ── 8 ── 교재 94쪽 8번: 7번 20서포트 쌍(7·12열의 z 5·15) 수나사에 23브라켓 2구 날개를 위에서 끼우고 너트 4(넓은 면이 브라켓). 3구 날개는 -Z(A줄) 끝에서 위로.
s8 = A.steps[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 20서포트 2개씩 위에 23브라켓의 짧은 날개를 끼우고 너트 4개로 조여요. 구멍 3개짜리 날개는 위로 서요." + s8.note[s8.note.find("\n▣"):]
_sps = {(round(float(q.p[0])), round(float(q.p[2]))): q for q in s7.parts if q.n == "20서포트"}
for _x in (5, 55):
    _a, _b = _sps[(_x, 5)], _sps[(_x, 15)]
    _br = s8.recv("23브라켓", _Ry.T, {"h1": (_a, "p1"), "h2": (_b, "p1")}, dir=[0, 1, 0], faceFromHole=True, joinOrder=1)
    for _h, _sp in (("h1", _a), ("h2", _b)):
        s8.place_rest("너트", _I, "h1", _br, _h, toward=UP, via=(_sp, "p1"), dir=list(UP), recv=True, holeFace=True, joinOrder=2)
s8.cam = (0.91, 0.72, False, None, None, None); s8.camSrc = "fit"

# ── 9 ── 교재 94쪽 9번: 서보모터를 8번 23브라켓 두 개의 3구 날개 바깥(-Z) 면에 대고 귀 위 구멍(h2·h4) ↔ 날개 맨 위 구멍(h5) 을 8볼트 2(앞에서)·너트 2(뒤, 넓은 면이 브라켓).
# 출력축 -Z(local +y), 축·선 쪽(local +x)은 +X(책 화면 왼쪽). 볼트 겹침 = 귀 3 + 날개 1 + 너트 2.
s9 = A.steps[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 서보모터 귀의 위쪽 구멍을 두 23브라켓 맨 위 구멍에 대고, 8볼트 2개와 너트 2개로 조여요. 서보모터는 먼저 메인보드 OUT 3 에 연결해 영점을 잡아요." + s9.note[s9.note.find("\n▣"):]
_brs = {round(float(q.p[0])): q for q in s8.parts if q.n == "23브라켓"}
_Rsv = np.column_stack([(1, 0, 0), (0, 0, -1), (0, 1, 0)]).astype(float)   # 서보 local x=+X, y(축)=-Z, z=+Y
_th = (_brs[55].hole("h5")["len"] + next(h["len"] for h in partlib.get("서보모터")["holes"] if h["id"] == "h4")) / 2
_sv = s9.place_next("서보모터", _Rsv, "h4", _brs[55], "h5", offset=(0, 0, -_th), dir=[0, 0, -1], joinOrder=1)
_Rnb = np.column_stack([(1, 0, 0), (0, 0, 1), (0, -1, 0)]).astype(float)   # 너트 넓은 면(-y)이 -Z(브라켓 쪽)
for _x, _h in ((5, "h2"), (55, "h4")):
    _bt = s9.attach("8볼트", _Rsv, {"p1": (_sv, _h)}, joinOrder=2)   # 머리 앞(-Z), 나사 +Z
    s9.place_rest("너트", _Rnb, "h1", _brs[_x], "h5", toward=(0, 0, 1), via=(_bt, "p1"), dir=[0, 0, 1], recv=True, holeFace=True, joinOrder=3)
s9.cam = (2.60, 0.89, False, None, None, None); s9.camSrc = "fit"

# ── 10 ── 교재 95쪽 10번(새 창고 4, 링크 부분 조립): 가로 17프레임 1번 칸을 세로 17프레임 1번 칸 위에 겹쳐 링크볼트로, 5번 칸을 모터 혼 끝 구멍 h1 위에 겹쳐 8볼트로. 너트 2(밑, 넓은 면이 프레임 쪽).
# 혼은 둥근 보스가 아래(책 10번), 긴 축 = 프레임 긴 축, 축 구멍 h2 는 프레임 7번 칸 밑(11번 8볼트 자리). 가로 프레임 1번 칸 = +X, 세로 프레임 1번 칸 = -Z.
s10 = A.steps[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 가로 17프레임 1번 구멍을 세로 17프레임 1번 구멍 위에 겹쳐 링크볼트로 잇고, 5번 구멍 밑에는 모터 혼(둥근 보스가 아래)을 대고 8볼트로 조여요. 두 볼트 모두 밑에서 너트로 조여요. 링크볼트 자리는 돌 수 있어야 해요." + s10.note[s10.note.find("\n▣"):]
_H = s10.place("17프레임", rot_y(180), (0, partlib.get("링크볼트")["pegs"][0]["len"] - _hl("17프레임") / 2, 0))   # 1번 칸(h1) = +X
_lb = s10.attach("링크볼트", _I, {"p1": (_H, "h1")}, joinOrder=2)
_V = s10.recv("17프레임", rot_y(-90), {"h1": (_lb, "p1")}, dir=[0, -1, 0], against=(_H, "h1"), holeThick=True, joinOrder=1)
_b8 = s10.attach("8볼트", _I, {"p1": (_H, "h5")}, joinOrder=2)
_hn10 = s10.recv("모터 혼", rot_z(180), {"h1": (_b8, "p1")}, dir=[0, -1, 0], against=(_H, "h5"), holeThick=True, joinOrder=1)
for _bt, _u in ((_lb, (_V, "h1")), (_b8, (_hn10, "h1"))):
    s10.recv("너트", _Rn, {"h1": (_bt, "p1")}, dir=[0, -1, 0], against=_u, holeThick=True, joinOrder=3)
s10.cam = (-0.27, 0.85, False, None, None, None); s10.camSrc = "fit"

# ── 11 ── 교재 95쪽 11번: 10번 링크 묶음(창고 4)을 옮겨 모터 혼 둥근 보스 육각 구멍(h3)을 서보 출력축(p1, -Z)에 끼우고, 가로 17프레임 7번 칸 → 혼 h2 → 축 나사 구멍에 8볼트 1(검은 볼트 아이콘).
# 묶음 자세: local +y(볼트 머리) → -Z, +z(세로 프레임) → -Y, +x(혼→링크볼트) → -X. 위치는 혼 h3 ↔ 서보 p1 결합(recv_shift)에서 계산.
s11 = A.steps[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 10번에서 만든 링크를 서보모터 축에 혼의 육각 구멍으로 끼우고, 검은 8볼트 1개로 가운데를 조여 고정해요. 서보모터는 먼저 영점을 잡은 상태예요." + s11.note[s11.note.find("\n▣"):]
_Rm = np.array([[-1, 0, 0], [0, 0, -1], [0, -1, 0]], float)
_piv = _hn10.hole("h3")["pos"].copy()
_S = _sv.peg("p1")["pos"].copy(); _sh = _S - _piv   # recv 규칙(구멍 길이 = 돌기 길이)이면 구멍 가운데 = 돌기 가운데
# 링크 각도(손값 아님): 책 11 처럼 세로 프레임 아래 끝이 메인프레임 윗면에 닿는 각도를 부품 치수·구멍 자리로 푼다
_d = _Rm @ (_lb.p - _piv)   # 수평일 때 서보 축 → 링크볼트
_below = partlib.get("17프레임")["size"][0] / 2 + float(np.linalg.norm(_V.hole("h1")["pos"] - _V.p))   # 링크볼트 축 → 세로 프레임 아래 끝
_h11 = _pl7.p[1] + _hl("메인프레임") / 2 + _below - _S[1]
_th11 = float(np.degrees(np.arcsin(_h11 / np.hypot(_d[0], _d[1])) - np.arctan2(_d[1], -_d[0])))
print("11번 링크 각도 %.1f도 (책 사진 약 12도)" % _th11)
_Rg = rot_z(-_th11) @ _Rm
s11.move_made(Group("링크", [q for q in s10.parts if q is not _V]), _Rg, pivot=_piv, shift=tuple(float(v) for v in _sh), dir=[0, 0, -1], group="링크", marks={id(_hn10): [rnd(_S)]}, recv=(_hn10,))
s11.move_made(Group("세로11", [_V]), _Rm, pivot=_piv, shift=tuple(float(v) for v in _sh + rot_z(-_th11) @ _d - _d), dir=[0, 0, -1], group="링크", noGuide=True)   # 세로 프레임은 링크볼트에 매달려 수직
s11.attach("8볼트", _Rsv, {"p1": (_H, "h7")}, joinOrder=2, hostPose=True)   # 가로 17프레임 7번 칸(맨 위) → 혼 h2 → 서보 축 나사 구멍 (겹침 2+2+4 = 8)
s11.cam = (2.71, 1.13, False, None, None, None); s11.camSrc = "fit"

# ── 12 ── 교재 95쪽 12번: 조립품 전체를 뒤집어(X축 180°, +X 끝이 앞 그대로) 서보가 판 밑. +X 끝 두 모서리 밑에 22브라켓 2개(날개가 판 밑, 세운 팔은 +X 끝에서 아래로) + 5볼트 4개(위에서, 너트 없음).
# 구멍(뒤집기 전 이름): 12열·11열 × A·H 두 줄 끝 = 뒤집은 뒤 z=±35 의 x=45·55.
s12 = A.steps[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 지금까지 만든 것을 뒤집어요. 메인프레임 한쪽 끝 두 모서리 밑에 22브라켓을 1개씩 대고, 위에서 5볼트 4개(한쪽에 2개씩)로 조여요. 너트는 쓰지 않아요." + s12.note[s12.note.find("\n▣"):]
_body = [q for _st in A.steps[6:11] for q in _st.parts]   # 7~11번에서 만든 창고 3 조립품 전부
_g12 = Group("판", _body)
s12.move_made(_g12, rot_x(180), pivot=_pl7.p.copy(), group="판", noGuide=True)
s12.move_made(_g12, _I, pivot=_pl7.p.copy(), shift=(0, -_g12.lowest(), 0), group="판", noGuide=True)   # 뒤집은 뒤 가장 낮은 부품(서보)이 바닥에
s12.kw["bookMark"] = {"type": "flip", "label": "12 뒤집기"}
_Rbk = np.diag([1.0, -1.0, -1.0])   # 날개 local +y → 아래, 세운 팔(local +x) → +X
_holes_by = {(round(float(h["pos"][0])), round(float(h["pos"][2]))): h["id"] for h in (_pl7.hole(c["id"]) for c in _pl7.conn["holes"])}
for _z in (35, -35):
    _hs = [_holes_by[(55, _z)], _holes_by[(45, _z)]]
    _bts = [s12.attach("5볼트", _I, {"p1": (_pl7, _h)}, joinOrder=2, hostPose=True) for _h in _hs]
    s12.recv("22브라켓", _Rbk, {"h1": (_bts[0], "p1"), "h2": (_bts[1], "p1")}, dir=[0, -1, 0], against=(_pl7, _hs[0]), holeThick=True, joinOrder=1, hostPose=True)
s12.cam = (2.00, 0.87, False, None, None, None); s12.camSrc = "fit"

# ── 13 ── 교재 96쪽 13번(새 창고 5): 같은 묶음 2개. 눕힌 37프레임(1칸 -X)의 1칸 A·C 위에 경첩 날개를 8볼트 2(위에서)·너트 2(밑), 3칸 A·C 에 39브라켓 3구 날개를 대고 밑에서 5볼트 2(날개 나사산, 너트 없음).
# 39브라켓 9구 면은 2칸 자리에 위로 선다(책 13 오른쪽 그림). 경첩은 편 상태, 핀은 1칸 바깥(-X). 링 = 프레임 A1·C1(경첩)·A3·C3(브라켓).
s13 = A.steps[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 37프레임 1번 줄 위에 경첩을 대고 검은 8볼트로 조인 뒤 아래에서 너트로 조여요. 3번 줄에는 39브라켓의 구멍 3개 날개를 대고 아래에서 5볼트로 조여요. 같은 것을 2개 만들어요(8볼트 4개·너트 4개·5볼트 4개, 묶음마다 2개씩)." + s13.note[s13.note.find("\n▣"):]
_t37 = partlib.get("37프레임")["size"][1]
_R39 = np.column_stack([(0, -1, 0), (1, 0, 0), (0, 0, 1)]).astype(float)   # 3구 날개(local x+)는 아래, 9구 면은 위로
_bundles = []
_w37 = partlib.get("37프레임")["size"][2]
for _front in (True, False):   # 앞 묶음, 뒤 묶음
    _n0 = len(s13.parts)
    _pl = (s13.place("37프레임", _I, (0, partlib.get("8볼트")["pegs"][0]["len"] - _hl("경첩") - _t37 / 2, 0)) if _front   # 8볼트 끝이 바닥
           else s13.place_next("37프레임", _I, "h1", _bundles[0][0], "h1", offset=(0, 0, -2 * _w37)))
    _hg = s13.place_next("경첩", rot_y(90), "h1", _pl, "h1", offset=(0, _face(_pl, "h1", "경첩"), 0), dir=[0, 1, 0], joinOrder=1)
    _br = s13.place_next("39브라켓", _R39, "h10", _pl, "h3", offset=(0, _face(_pl, "h3", "39브라켓", "h10"), 0), dir=[0, 1, 0], joinOrder=1)
    for _h in ("h3", "h17"):
        s13.attach("5볼트", rot_x(180), {"p1": (_pl, _h)}, joinOrder=2)
    for _hh, _hp in (("h1", "h1"), ("h3", "h15")):
        _bt = s13.attach("8볼트", _I, {"p1": (_hg, _hh)}, joinOrder=2)
        s13.place_rest("너트", _Rn, "h1", _pl, _hp, toward=_D, via=(_bt, "p1"), dir=list(_D), recv=True, joinOrder=3)
    _bundles.append((_pl, s13.parts[_n0:]))
s13.cam = (-0.28, 0.64, False, None, None, None); s13.camSrc = "fit"

# ── 14 ── 교재 96쪽 14번: 13번 묶음 2개를 세워(7칸 위, 경첩·9구 면이 바깥 +X) 12번 22브라켓 세운 팔 바깥에 대고 5칸·7칸을 5볼트 2개씩(밖에서, 너트 없음). +Z 묶음은 A/C 중 바깥(+Z) 줄, -Z 묶음은 바깥(-Z) 줄.
s14 = A.steps[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 13번에서 만든 묶음 2개를 세워서(7번 줄이 위) 22브라켓의 아래로 내려온 팔에 대고, 5번·7번 줄 구멍에 5볼트 4개(묶음마다 2개씩)로 조여요. 너트는 쓰지 않아요." + s14.note[s14.note.find("\n▣"):]
_R14 = np.column_stack([(0, 1, 0), (1, 0, 0), (0, 0, -1)]).astype(float)
_arms = {int(np.sign(q.p[2])): q for q in s12.parts if q.n == "22브라켓"}
_R5o = np.column_stack([(0, -1, 0), (1, 0, 0), (0, 0, 1)]).astype(float)   # 볼트 머리 바깥(+X)
# 묶음 구멍을 22브라켓 팔 구멍에 면으로 맞춘다. 들어 올리는 높이 = 세운 묶음의 가장 낮은 끝이 바닥에 닿게(화살표 없음)
_legs = []
for _k, (_zs, _holes) in enumerate(((1, ("h19", "h21")), (-1, ("h5", "h7")))):
    _pl, _g = _bundles[_k]
    _at = lambda h: _pl.p + _R14 @ (h["pos"] - _pl.p)
    _ha = max((_pl.hole(h) for h in _holes), key=lambda h: _at(h)[1])   # 위 구멍 ↔ 팔 위 구멍 h3
    _top = _arms[_zs].hole("h3")
    _mv = _top["pos"] - _at(_ha); _mv[0] += (_top["len"] + _ha["len"]) / 2
    _low14 = min(float((_R14 @ (q.p - _pl.p))[1] - np.abs(_R14 @ q.R)[1] @ np.array(partlib.get(q.n)["size"], float) / 2) for q in _g) + _pl.p[1] + _mv[1]
    _legs.append((_zs, _holes, _pl, _g, _mv, _low14))
_lift = -min(l[5] for l in _legs)
s14.move_made(Group("몸", _body + [q for q in s12.parts]), _I, pivot=_pl7.p.copy(), shift=(0, float(_lift), 0), group="몸", noGuide=True)
for _k, (_zs, _holes, _pl, _g, _mv, _low14) in enumerate(_legs):
    _top = _arms[_zs].hole("h3")["pos"].copy(); _low = _arms[_zs].hole("h4")["pos"].copy()
    _mv = _mv + np.array((0, _lift, 0))
    s14.move_made(Group("다리%d" % _k, list(_g)), _R14, pivot=_pl.p.copy(), shift=tuple(float(v) for v in _mv), dir=[1, 0, 0], group="다리%d" % _k, marks={id(_pl): [rnd(_low), rnd(_top)]}, recv=(_arms[_zs],))
    for _h in _holes:
        s14.attach("5볼트", _R5o, {"p1": (_pl, _h)}, joinOrder=2, hostPose=True)
s14.cam = (2.01, 1.08, False, None, None, None); s14.camSrc = "fit"

# ── 15 ── 교재 96쪽 15번(새 창고 6): 둘째 메인프레임(긴 쪽 ±X, A줄 -Z, 1열 -X)에 30서포트 5개(링 = 7번 10서포트 5곳: 1열 A·중앙줄·H, 5열 A·H)를 수나사 위로 세우고 밑에서 8볼트 5개.
# 23브라켓 2구 날개를 8열 E·F(x15, z5·15) 위에 대고 밑에서 8볼트 2·너트 2(위, 넓은 면이 브라켓). 3구 날개는 H줄(+Z) 쪽 끝에서 위로. 구멍은 책 15 구멍 68점 PnP(0.24px)로 대조.
s15 = A.steps[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 새 메인프레임 위에 30서포트 5개를 세우고 아래에서 검은 8볼트로 조여요. 23브라켓의 구멍 2개 날개를 올리고 아래에서 8볼트를 넣어 위에서 너트 2개로 조여요." + s15.note[s15.note.find("\n▣"):]
_pl15 = s15.place("메인프레임", _I, (0, _hl("메인프레임") / 2 + _head("8볼트"), 0))
for _h in ("h105", "h53", "h1", "h109", "h5"):
    _bt = s15.attach("8볼트", _Rd, {"p1": (_pl15, _h)}, joinOrder=2)
    s15.recv("30서포트", _Rd, {"h1": (_bt, "p1")}, dir=[0, 1, 0], against=(_pl15, _h), holeThick=True, joinOrder=1)
_bts = [s15.attach("8볼트", _Rd, {"p1": (_pl15, _h)}, joinOrder=2) for _h in ("h35", "h48")]
_br15 = s15.recv("23브라켓", _Ry, {"h1": (_bts[0], "p1"), "h2": (_bts[1], "p1")}, dir=[0, 1, 0], against=(_pl15, "h35"), holeThick=True, joinOrder=1)
for _h, _bt in zip(("h1", "h2"), _bts):
    s15.place_rest("너트", _I, "h1", _br15, _h, toward=UP, via=(_bt, "p1"), dir=list(UP), recv=True, holeFace=True, joinOrder=3)
s15.cam = (2.39, 0.69, False, None, None, None); s15.camSrc = "fit"

# ── 16 ── 교재 97쪽 16번: 15번 조립품을 뒤집어(X축 180°, 1열이 -X 그대로) 서포트가 아래. 12열 쪽 A·H 두 긴 가장자리에 26브라켓의 2구 날개를 판 위에 대고(10·11열), 8볼트 4개를 위에서, 너트 4개는 판 밑.
# 긴 6구 날개는 2구 날개의 -X 쪽 끝에서 위로. 링 = 뒤집은 뒤 x35·45, z±35.
s16 = A.steps[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 15번에서 만든 것을 뒤집어요. 메인프레임 한쪽 끝 두 가장자리에 26브라켓의 구멍 2개 날개를 대고, 위에서 검은 8볼트를 넣어 아래에서 너트로 조여요(8볼트 4개, 너트 4개). 긴 날개는 위로 서요." + s16.note[s16.note.find("\n▣"):]
_g16 = Group("판15", list(s15.parts))
s16.move_made(_g16, rot_x(180), pivot=_pl15.p.copy(), group="판15", noGuide=True)
s16.move_made(_g16, _I, pivot=_pl15.p.copy(), shift=(0, -_g16.lowest(), 0), group="판15", noGuide=True)
s16.kw["bookMark"] = {"type": "flip", "label": "16 뒤집기"}
_at16 = {(round(float(h["pos"][0])), round(float(h["pos"][2]))): h["id"] for h in (_pl15.hole(c["id"]) for c in _pl15.conn["holes"])}
_R26 = np.column_stack([(0, -1, 0), (1, 0, 0), (0, 0, 1)]).astype(float)   # 2구 날개(local x+)는 아래로 눕고, 6구 날개는 위로
for _z in (35, -35):
    _hs = (_at16[(35, _z)], _at16[(45, _z)])
    _br = s16.place_next("26브라켓", _R26, "h7", _pl15, _hs[0], offset=(0, _face(_pl15, _hs[0], "26브라켓", "h7"), 0), dir=[0, 1, 0], joinOrder=1)
    for _hb, _hp in zip(("h7", "h8"), _hs):
        _bt = s16.attach("8볼트", _I, {"p1": (_br, _hb)}, joinOrder=2)
        s16.place_rest("너트", _Rn, "h1", _pl15, _hp, toward=_D, via=(_bt, "p1"), dir=list(_D), recv=True, hostPose=True, joinOrder=3)
s16.cam = (2.35, 0.71, False, None, None, None); s16.camSrc = "fit"

# ── 17 ── 교재 97쪽 17번: 창고 3 조립품을 다시 뒤집어(X축 180°, +X 끝이 앞 그대로) 메인프레임이 밑·다리(경첩)가 위, 경첩 윗날개(h4~h6)를 90° 접어 안(-X)으로 눕히고,
# 창고 6 위판(15·16번)을 그 위에 얹는다. 위판 12열 x55 z±35·±25 (책 링 = 격자 17P 의 12열 1·2·7·8줄) ↔ 경첩 날개 h4·h6. 8볼트 4(위에서)·너트 4(날개 밑, 넓은 면이 경첩).
s17 = A.steps[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 16번까지 만든 위판을 가져와 경첩 위에 얹어요. 경첩 윗날개는 안쪽으로 눕히고, 위판 한쪽 끝 좌우 모서리 2구멍씩을 날개 구멍에 맞춰 위에서 검은 8볼트 4개를 넣고 날개 밑에서 너트 4개로 조여요." + s17.note[s17.note.find("\n▣"):]
_low3 = Group("몸17", [q for _st in A.steps[6:14] for q in _st.parts])   # 7~14번에서 만든 창고 3 조립품
s17.move_made(_low3, rot_x(180), pivot=_pl7.p.copy(), group="몸17", noGuide=True, hover=0.01)
s17.move_made(_low3, _I, pivot=_pl7.p.copy(), shift=(0, -_low3.lowest(), 0), group="몸17", noGuide=True, hover=0.01)
s17.kw["bookMark"] = {"type": "flip", "label": "17 뒤집기"}
_hg = [q for _pl, _g in _bundles for q in _g if q.n == "경첩"]
for _h in _hg:
    _h.fold(90, s17)
_wing = [h.hole(c) for h in _hg for c in ("h4", "h6")]   # 접은 윗날개 구멍(가운데 두께)
_tb = partlib.get("메인프레임")["size"][1]
_tgt_y = _wing[0]["pos"][1] + (_wing[0]["len"] + _pl15.hole("h1")["len"]) / 2   # 날개 윗면에 위판 밑면
_up = Group("위판", list(s15.parts) + list(s16.parts))
s17.move_made(_up, _I, pivot=_pl15.p.copy(), shift=(0, float(_tgt_y - _pl15.p[1]), 0), dir=[0, 1, 0], group="위판", marks={id(_pl15): [rnd(w["pos"] + np.array([0, 0.75, 0])) for w in _wing]}, recv=tuple(_hg))
_at17 = {(round(float(h["pos"][0])), round(float(h["pos"][2]))): h["id"] for h in (_pl15.hole(c["id"]) for c in _pl15.conn["holes"])}
for _h in _hg:
    for _c in ("h4", "h6"):
        _z = round(float(_h.hole(_c)["pos"][2]))
        _bt = s17.attach("8볼트", _I, {"p1": (_pl15, _at17[(55, _z)])}, joinOrder=2, hostPose=True)
        s17.recv("너트", _Rn, {"h1": (_bt, "p1")}, dir=list(_D), against=(_h, _c), holeThick=True, hostPose=True, joinOrder=3)
s17.cam = (2.32, 0.80, False, None, None, None); s17.camSrc = "fit"

# ── 18 ── 교재 97쪽 18번: 위판 묶음(15~17번)이 경첩 핀을 축으로 열리고, 매달린 23브라켓 3구 날개 끝 구멍(h5)을 링크 세로 프레임 끝 구멍(h7)에 링크볼트 1·너트 1 로 잇는다.
# 경첩 각도·세로 프레임 각도는 두 구멍이 만나게 linkage_meta.solve 로 푼다(손 각도 아님). 핀 = 경첩 원점, 세로 프레임 축 = 10번 링크볼트.
import linkage_meta as lk
s18 = A.steps[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] 위판을 경첩을 축으로 비스듬히 들어 올리고, 서보 링크의 세로 17프레임을 위로 돌려 위판 아래 23브라켓 구멍에 맞춰요. 링크볼트로 잇고 뒤에서 너트로 조여요. 이 자리는 돌 수 있어야 해요." + s18.note[s18.note.find("\n▣"):]
_H18 = _hg[0].p.copy(); _L0 = _lb.p.copy(); _S18 = _sv.peg("p1")["pos"].copy()
# 서보가 돌아 가로 링크가 수평(11번의 12도 올림 → 0도). 책 18 PnP: 서포트·판·링크볼트 13점이 h5·서보 0도에서 평균 2px(12도면 6px)
_L18 = rot_z(_th11) @ (_L0 - _S18) + _S18
_P18 = _br15.hole("h5")["pos"].copy(); _Q18 = _V.hole("h7")["pos"] + (_L18 - _L0)
_ang = lk.solve({"경첩": (None, tuple(_H18), (0, 0, 1)), "세로": (None, tuple(_L18), (0, 0, 1))}, [("경첩", _P18, "세로", _Q18)], start={"경첩": -0.7, "세로": 3.1})
_th18, _tv18 = float(np.degrees(_ang["경첩"])), float(np.degrees(_ang["세로"]))
print("18번 경첩 %.1f도 · 세로 프레임 %.1f도" % (_th18, _tv18))
for _h in _hg: _h.fold(90 + _th18, s18)
# 면 맞춤: 링크 전체를 앞뒤로 옮겨 세로 프레임(두께 2) 앞면이 23브라켓 날개(두께 1) 뒷면에 닿게 한다
_dz = (float(_P18[2]) + _br15.hole("h5")["len"] / 2) - (float(_V.hole("h7")["pos"][2]) - _V.hole("h7")["len"] / 2)
print("18번 면 맞춤 z %+.2f" % _dz)
s18.move_made(Group("위판18", list(s15.parts) + list(s16.parts) + list(s17.parts)), rot_z(_th18), pivot=(float(_H18[0]), float(_H18[1]), 0), group="위판18", noGuide=True, hover=0.01)
s18.move_made(Group("링크18", [q for q in s10.parts + s11.parts if q is not _V]), rot_z(_th11), pivot=_S18, shift=(0, 0, _dz), group="링크18", noGuide=True, hover=0.01)
s18.move_made(Group("세로18", [_V]), rot_z(_tv18), pivot=_L0, shift=tuple(float(v) for v in _L18 - _L0 + np.array((0, 0, _dz))), group="세로18", noGuide=True, hover=0.01)
_Rlb = rot_x(-90)   # 링크볼트 머리 -Z, 돌기 +Z
_lb18 = s18.attach("링크볼트", _Rlb, {"p1": (_br15, "h5")}, joinOrder=1, hostPose=True)
s18.recv("너트", _Rlb @ _Rn, {"h1": (_lb18, "p1")}, dir=[0, 0, 1], against=(_V, "h7"), holeThick=True, hostPose=True, joinOrder=2)
s18.cam = (2.66, 1.51, False, None, None, None); s18.camSrc = "fit"

# ── 19 ── 교재 97쪽 19번: 26브라켓 긴 날개 위에서 3번째 구멍(h4, 분홍 링)에 10서포트 수나사를 -X 쪽에서 끼워 +X 쪽에서 너트로 조이고, 데코바퀴를 서포트에 씌워 5볼트로 고정(책 아이콘은 짧은 흰 볼트 = 5볼트, 링크볼트가 아니다). 두 날개 같다.
s19 = A.steps[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 26브라켓 긴 날개의 분홍 표시 구멍에 10서포트를 대고 반대쪽에서 너트로 조여요. 서포트에 데코바퀴를 씌우고 5볼트로 고정해요. 양쪽에 똑같이 해요." + s19.note[s19.note.find("\n▣"):]
_Rw = rot_z(_th18) @ rot_z(90)   # 로컬 +y(암나사·바퀴 축) → 날개에서 -X 쪽
_n19 = _Rw[:, 1]
for _br19 in sorted((q for q in s16.parts if q.n == "26브라켓"), key=lambda q: q.p[2]):
    _sp = s19.attach("10서포트", _Rw, {"p1": (_br19, "h4")}, joinOrder=1, hostPose=True)
    s19.place_rest("너트", _Rw @ _Rn, "h1", _br19, "h4", toward=tuple(float(v) for v in -_n19), via=(_sp, "p1"), dir=[float(v) for v in -_n19], recv=True, hostPose=True, holeFace=True, joinOrder=2)
    _lbw = s19.attach("5볼트", _Rw, {"p1": (_sp, "h1")}, joinOrder=4)
    # 바퀴는 날개 면에 닿게(서포트가 바퀴 가운데 육각 홈 안): 자리 = 날개 구멍 + 날개 반두께 + 바퀴 구멍 반길이(연결점 값). place_rest 는 기운 축에서 상자 폭이 커져 못 쓴다.
    # 육각 홈·보스(로컬 -y) = 서포트 쪽(+X), 둥근 구멍(볼트 머리 자리, +y) = 바깥 — 책 19. 안내점 = 서포트 암나사 끝 면(= 5볼트 머리 밑, 연결점, pegTarget)
    _wh = _br19.hole("h4"); _wl = partlib.get("데코바퀴")["holes"][0]["len"]; _g = _lbw.peg("p1")
    s19.place_next("데코바퀴", _Rw, "h1", _br19, "h4", offset=tuple(float(v) for v in _n19 * (_wh["len"] + _wl) / 2), dir=[float(v) for v in _n19], pegTarget=True, marks=[rnd(_g["pos"] - _g["dir"] * _g["len"] / 2)], joinOrder=3)
s19.cam = (-2.61, 0.67, False, None, None, None); s19.camSrc = "fit"

# ── 20 ── 교재 98쪽 20번: 창고 1 차대(1~6번)를 90° 돌려(37 끝이 -X) 14번에서 세운 39브라켓 9구 면 밑에 넣고, 22브라켓 2개를 그 밑 바깥에 대고 5볼트 4개(위에서, 22브라켓 나사산·너트 없음).
# 겹침(위→아래) 39 면 → 37 끝 2칸 줄 → 22브라켓. 링 = 39 면 가운데 줄(x73) 양 끝 열, 37 2칸 A·C, 브라켓 2구. 카메라 mkfit3d(16점 1.63px).
s20 = A.steps[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] 1~6번에서 만든 차대를 가져와 경첩 아래 39브라켓 면 밑에 끝을 겹쳐요. 그 밑 바깥쪽에 22브라켓을 대고, 위에서 5볼트 4개(한쪽에 2개씩)로 함께 조여요. 22브라켓의 세운 팔은 바깥에서 위로 서요. 너트는 쓰지 않아요." + s20.note[s20.note.find("\n▣"):]
_chas = [q for _st in A.steps[0:6] for q in _st.parts]
_c37 = sorted((q for q in _chas if q.n == "37프레임"), key=lambda q: -q.p[0])   # (+X 벌 → 돌리면 z-, -X 벌 → z+)
_b39 = sorted((q for q in s13.parts if q.n == "39브라켓"), key=lambda q: q.p[2])
_hole_at = lambda pt, x, z: min((c["id"] for c in pt.conn["holes"] if abs(pt.hole(c["id"])["dir"][1]) > 0.9), key=lambda i: (pt.hole(i)["pos"][0] - x) ** 2 + (pt.hole(i)["pos"][2] - z) ** 2)
_mk20 = {id(_c): [rnd(_b.hole(_hole_at(_b, 73, _s * _z))["pos"]) for _z in (35, 25)] for _c, _b, _s in zip(_c37, _b39, (-1, 1))}
_y20 = _b39[0].hole("h4")["pos"][1] - (_b39[0].hole("h4")["len"] + partlib.get("37프레임")["size"][1]) / 2   # 37 윗면 = 39 면 밑
_x20 = _b39[0].hole(_hole_at(_b39[0], 73, -35))["pos"][0] - (rot_y(90) @ _c37[0].hole("h2")["pos"])[0]   # 37의 2칸 구멍 ↔ 39 면 구멍
print("20번 차대 x %.2f" % _x20)
s20.move_made(Group("몸20", [q for _st in A.steps[6:19] for q in _st.parts]), _I, pivot=(0, 0, 0), group="몸20", noGuide=True, hover=0.01)   # 몸체(창고 3)는 제자리 — 차대 창고 1 에 같이 놓인 것으로 센다
s20.move_made(Group("차대", _chas), rot_y(90), pivot=(0, 0, 0), shift=(float(_x20), float(_y20 - _c37[0].p[1]), 0), dir=[1, 0, 0], group="차대", marks=_mk20, recv=tuple(_c37))
for _c, _b, _s in zip(_c37, _b39, (-1, 1)):
    _bts = [s20.attach("5볼트", _I, {"p1": (_b, _hole_at(_b, 73, _s * _z))}, joinOrder=2, hostPose=True) for _z in (35, 25)]   # 바깥, 안
    _R22 = np.column_stack([(0, 0, _s), (0, 1, 0), (-_s, 0, 0)]).astype(float)   # 두 구 날개는 아래에 눕고 세운 팔은 바깥(z)에서 위로
    s20.recv("22브라켓", _R22, {"h1": (_bts[0], "p1"), "h2": (_bts[1], "p1")}, dir=[0, -1, 0], against=(_c, _hole_at(_c, 73, _s * 35)), holeThick=True, hostPose=True, joinOrder=1)
s20.cam = (1.05, 0.65, False, None, None, None); s20.camSrc = "fit"

# ── 21 ── 교재 98쪽 21번(새 창고 7): 111프레임 2개(1칸 +X) 각각 11·9번 구멍에 23브라켓 3구 날개(가운데 구멍은 10번 위)를 대고 8볼트 2(위에서)·너트 2(밑, 넓은 면이 프레임). 선 2구 날개는 11번 끝(-X)에서 위로.
# 두 벌은 같은 방향(책 두 그림이 같음). 카메라 mkfit3d(위 벌 12점 0.70px — 책 두 벌은 따로 그려 합친 그림).
s21 = A.steps[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 21] 111프레임 11번·9번 구멍에 23브라켓의 구멍 3개 날개를 올리고, 검은 8볼트를 위에서 넣어 아래에서 너트로 조여요. 구멍 2개 날개는 11번 끝에서 위로 서요. 같은 것을 2개 만들어요(8볼트 4개, 너트 4개)." + s21.note[s21.note.find("\n▣"):]
_c111 = partlib.get("111프레임")["size"][1]
_w111 = partlib.get("111프레임")["size"][2]
for _z in (-2 * _w111, 2 * _w111):
    _f = s21.place("111프레임", rot_y(180), (0, partlib.get("8볼트")["pegs"][0]["len"] - _c111, _z))   # 8볼트 끝이 바닥(y=0)
    _br = s21.place_next("23브라켓", _R39, "h3", _f, "h11", offset=(0, _face(_f, "h11", "23브라켓", "h3"), 0), dir=[0, 1, 0], joinOrder=1)
    for _hb, _hf in (("h3", "h11"), ("h5", "h9")):
        _bt = s21.attach("8볼트", _I, {"p1": (_br, _hb)}, joinOrder=2)
        s21.place_rest("너트", _Rn, "h1", _f, _hf, toward=_D, via=(_bt, "p1"), dir=list(_D), recv=True, joinOrder=3)
s21.cam = (0.03, 0.75, False, None, None, None); s21.camSrc = "fit"

# ── 22 ── 교재 99쪽 22번: 21번 두 벌(창고 7)을 세워(23브라켓이 아래 발, 바깥) 20번 22브라켓 선 팔 바깥에 대고 111 구멍 3·5번(h3·h5) ↔ 팔 구멍(h4·h3), 5볼트 4개(바깥에서, 22브라켓 나사산·너트 없음).
# 책 22: 분홍 링이 111 끝에서 3번째·5번째 구멍(볼트 h9·h11 위로 확대해 셈), 22브라켓 2구.
s22 = A.steps[21]; s22.kw.pop("noPart", None)
s22.note = "[교재 22] 21번에서 만든 것 2개를 세워서(브라켓이 아래 발, 바깥쪽) 22브라켓의 선 팔 바깥에 대고, 111프레임 3번·5번 구멍에 5볼트 4개로 조여요. 너트는 쓰지 않아요." + s22.note[s22.note.find("\n▣"):]
_ar22 = {int(np.sign(q.p[2])): q for q in s20.parts if q.n == "22브라켓"}
_f111 = {int(np.sign(q.p[2])): q for q in s21.parts if q.n == "111프레임"}
for _s in (-1, 1):
    _f, _br = _f111[_s], _ar22[_s]
    _g = [q for q in s21.parts if int(np.sign(q.p[2])) == _s]
    _R = np.column_stack([(0, 1, 0), (0, 0, _s), (_s, 0, 0)]).astype(float)   # 111 1번 칸 = 위, 볼트 머리·브라켓 면 = 바깥
    _out = np.array([0, 0, _s], float); _th = (_br.hole("h3")["len"] + _f.hole("h5")["len"]) / 2
    _tgt = _br.hole("h3")["pos"] + _out * _th
    _mk = [rnd(_br.hole(_h)["pos"] + _out * _br.hole(_h)["len"] / 2) for _h in ("h3", "h4")]
    _piv = _f.hole("h5")["pos"].copy()
    s22.move_made(Group("세움%d" % _s, _g), _R, pivot=_piv, shift=tuple(float(v) for v in (_tgt - _piv)), dir=[0, 0, _s], group="세움%d" % _s, marks={id(_f): _mk}, recv=(_f,))
    _Rb = np.column_stack([(1, 0, 0), (0, 0, _s), (0, -_s, 0)]).astype(float)   # 볼트 머리 바깥
    for _h in ("h5", "h3"):
        s22.attach("5볼트", _Rb, {"p1": (_f, _h)}, joinOrder=2, hostPose=True)
s22.cam = (0.40, 0.99, False, None, None, None); s22.camSrc = "fit"

# ── 23 ── 교재 99쪽 23번(새 창고 8): 39브라켓 9구 면 가운데 줄 맨 아래 구멍(h8, 날개 반대쪽)에 15서포트 수나사를 꽂고 반대쪽(날개가 뻗는 쪽)에서 링크너트. 두 벌(책 두 그림이 같은 방향).
# 링크너트는 꽉 조인 뒤 살짝 풀어 서포트가 돈다(관절 axle1·2).
s23 = A.steps[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 39브라켓의 9구 면 가운데 아래 구멍에 15서포트의 수나사를 꽂고, 반대쪽에서 링크너트를 끼워요. 링크너트는 꽉 조인 다음 서포트가 잘 돌 수 있게 약간 풀어줘요(서포트는 큰 기어로 잡고 돌려요). 너무 많이 풀면 바퀴가 휘어져요. 같은 것을 2개 만들어요(링크너트 2개)." + s23.note[s23.note.find("\n▣"):]
_R39b = lambda s: np.column_stack([(0, 1, 0), (0, 0, -s), (-s, 0, 0)]).astype(float)   # 날개 = 위, 날개가 뻗는 쪽 = -s z, 서포트 = +s z
_Raxl = lambda s: np.column_stack([(1, 0, 0), (0, 0, s), (0, -s, 0)]).astype(float)   # local +y = +s z (서포트·바퀴·볼트 머리 바깥)
_ax23 = []
for _k, _x in enumerate((-15, 15)):
    _br = s23.place("39브라켓", _R39b(1), (_x, partlib.get("39브라켓")["size"][0] / 2, 0))
    _sp = s23.attach("15서포트", _Raxl(1), {"p1": (_br, "h8")}, joinOrder=1)
    _ln = s23.place_rest("링크너트", _Raxl(-1), "h1", _br, "h8", toward=(0, 0, -1), via=(_sp, "p1"), dir=[0, 0, -1], recv=True, holeFace=True, joinOrder=2)
    _ax23.append((_br, _sp, _ln))
s23.cam = (2.29, 1.26, False, None, None, None); s23.camSrc = "fit"

# ── 24 ── 교재 100쪽 24번: 23번 두 벌(창고 8)을 차대 끝 좌우 315 밑에(① 39브라켓 날개가 315 끝에서 11·15번 칸 밑, 서포트 바깥) — 위에서 20서포트(15칸)·5볼트(13칸, 책 조립 뒤 그림의 은색 나사)로 날개 나사산에 조인다.
# ② 15서포트에 큰기어·작은바퀴(원판 바깥)를 끼우고 5볼트. 칸은 mkfit3d(2.5px) 역투영: 링 x≈148·158, z≈±35. 큰기어 축(153, y 17.7) ↔ 작은기어 축 31.3 = 두 기어 이끝이 2mm 남짓 물림.
s24 = A.steps[23]; s24.kw.pop("noPart", None)
s24.note = "[교재 24] ① 23번에서 만든 것을 차대 끝 좌우 315프레임 밑에 대고(서포트가 바깥), 위에서 20서포트와 5볼트로 조여요. ② 15서포트에 큰 기어와 바퀴를 차례로 끼우고 5볼트로 고정해요. 5볼트는 모두 4개예요." + s24.note[s24.note.find("\n▣"):]
_r315 = {int(np.sign(q.p[2])): q for q in s2.parts if q.n == "315프레임"}
_gl = partlib.get("큰기어")["holes"][0]["len"]; _wl = partlib.get("작은바퀴")["size"][1]; _sl = partlib.get("15서포트")["holes"][0]["len"]
# 큰기어가 바닥 아래로 내려가지 않게 앞 번호 전체를 먼저 들어 올린다(12·14번 방식). 축 높이 = 315 밑면 - 날개 구멍~서포트 구멍 높이 차
_br0 = _ax23[0][0]
_axy = _r315[1].hole("h15")["pos"][1] - (_r315[1].hole("h15")["len"] + _br0.hole("h10")["len"]) / 2 - (_br0.hole("h10")["pos"][1] - _br0.hole("h8")["pos"][1])
_lift24 = float(partlib.get("큰기어")["size"][0] / 2 - _axy)
s24.move_made(Group("몸24", [q for _st in A.steps[0:22] for q in _st.parts]), _I, pivot=(0, 0, 0), shift=(0, _lift24, 0), group="몸24", noGuide=True, hover=0.01)
for (_br, _sp, _ln), _s in zip(_ax23, (1, -1)):
    _f = _r315[_s]; _Rt = _I if _s > 0 else rot_y(180)
    _hn = lambda x: min((c["id"] for c in _f.conn["holes"]), key=lambda i: abs(_f.hole(i)["pos"][0] - x) + abs(_f.hole(i)["pos"][2] - 35 * _s))
    _hsp, _hsc = _hn(158), _hn(148)
    _wsp, _wsc = ("h12", "h10") if _s > 0 else ("h10", "h12")
    _piv = _br.hole(_wsp)["pos"].copy(); _now = _Rt @ (np.zeros(3))
    _tgt = _f.hole(_hsp)["pos"] - np.array([0, (_f.hole(_hsp)["len"] + _br.hole(_wsp)["len"]) / 2, 0])
    _mk = [rnd(_f.hole(_h)["pos"] - np.array([0, _f.hole(_h)["len"] / 2, 0])) for _h in (_hsp, _hsc)]
    s24.move_made(Group("바퀴축%d" % _s, [_br, _sp, _ln]), _Rt, pivot=_piv, shift=tuple(float(v) for v in (_tgt - _piv)), dir=[0, -1, 0], group="바퀴축%d" % _s, marks={id(_br): _mk}, recv=(_br,))
    s24.attach("20서포트", _I, {"p1": (_f, _hsp)}, joinOrder=1, hostPose=True)
    s24.attach("5볼트", _I, {"p1": (_f, _hsc)}, joinOrder=1, hostPose=True)
    _out = np.array([0, 0, _s], float)
    _bg = s24.place_next("큰기어", _Raxl(_s), "h1", _br, "h8", offset=tuple(_out * (_br.hole("h8")["len"] + _gl) / 2), dir=list(_out), joinOrder=2)   # 기어 안쪽 면 = 39브라켓 바깥 면
    _wh = s24.place_next("작은바퀴", _Raxl(_s), "h1", _bg, "h1", offset=tuple(_out * (_gl + _wl) / 2), dir=list(_out), joinOrder=3)
    s24.attach("5볼트", _Raxl(_s), {"p1": (_wh, "h1")}, joinOrder=4, hostPose=True)
s24.cam = (0.92, 0.80, False, None, None, None); s24.camSrc = "fit"

# ── 25 ── 교재 100쪽 25번: 뒤 20서포트 4개(4번 2개·24번 2개, x108·158 z±35) 윗면에 건전지 케이스(날개가 위, 몸은 두 줄 서포트 사이로 아래, 선 구멍 꼬리 +X)와
# 메인보드1(핀 2줄 앞 -X, 노란 버튼 꼬리 +X)의 날개를 겹쳐 얹고 위에서 8볼트 4개(너트 없음). 책 25 확대: 분홍 링이 메인보드 날개·케이스 윗날개·서포트 3층.
s25 = A.steps[24]; s25.kw.pop("noPart", None)
s25.note = "[교재 25] 건전지 케이스 위에 메인보드를 겹쳐요. 두 날개 구멍을 뒤쪽 20서포트 4개 위에 맞추고 위에서 검은 8볼트 4개로 조여요. 핀은 앞(경첩 쪽), 노란 버튼은 뒤를 봐요." + s25.note[s25.note.find("\n▣"):]
R_CS = np.column_stack([(0, 0, 1), (0, -1, 0), (1, 0, 0)]).astype(float)   # 케이스: 날개(로컬 -y) 위, 선 구멍(로컬 +z) 꼬리 +X
R_MB = np.column_stack([(0, 0, -1), (0, 1, 0), (1, 0, 0)]).astype(float)   # 메인보드: 핀(로컬 -z) 앞 -X, L 단자(로컬 -x) 왼쪽 +Z
_sups = [q for q in s4.parts + s24.parts if q.n == "20서포트"]
_sup = {(round(float(q.p[0])), int(np.sign(q.p[2]))): q for q in _sups}
_tops = [q.hole("h1")["pos"] + np.array([0, q.hole("h1")["len"] / 2, 0]) for q in _sups]
_CSH = {(158, 1): "h15", (158, -1): "h2", (108, 1): "h25", (108, -1): "h12"}   # (서포트 x, z 부호) → 케이스 날개 구멍
_MBH = {(158, 1): "h2", (158, -1): "h15", (108, 1): "h12", (108, -1): "h25"}   # 같은 자리의 메인보드 날개 구멍
_fl = lambda n, h: next(k for k in partlib.get(n)["holes"] if k["id"] == h)["len"]
_s0 = _sup[(158, 1)]
case = s25.place_next("건전지 케이스", R_CS, _CSH[(158, 1)], _s0, "h1", offset=(0, (_s0.hole("h1")["len"] + _fl("건전지 케이스", "h1")) / 2, 0), dir=[0, 1, 0], joinOrder=1, pegTarget=True)
mb = s25.place_next("메인보드1", R_MB, _MBH[(158, 1)], case, _CSH[(158, 1)], offset=(0, (_fl("건전지 케이스", "h1") + _fl("메인보드1", "h1")) / 2, 0), dir=[0, 1, 0], joinOrder=2, pegTarget=True)
for _k in _MBH:
    s25.attach("8볼트", _I, {"p1": (mb, _MBH[_k])}, joinOrder=3)
# 받는 서포트에는 돌기가 없다 → 안내점 = 두 날개가 맞닿는 면의 구멍 자리(8볼트가 지나는 길, 케이스 구멍 연결점에서 계산)
case.extra["marks"] = mb.extra["marks"] = [rnd(case.hole(h)["pos"] + np.array([0, _fl("건전지 케이스", h) / 2, 0])) for h in _CSH.values()]
s25.cam = (1.05, 1.0, False, None, None, None); s25.camSrc = "eye"
_band = lambda P, r, c: {"pts": [[round(float(v), 2) for v in q] for q in P], "closed": False, "r": r, "color": c}
_mbw = lambda x, y, z: mb.p + mb.R @ np.array([x, y, z], float)
def _modes(step, i): return [dict(_band([_mbw(x - 1.6, 6.3, -15.5), _mbw(x + 1.6, 6.3, -15.5)], 1.45, 0x29a9e0), follow="%d:%d" % (step, i)) for x in (5.5, 15.5)]   # 8번 모드 = 3·4번 칸
s25.kw["bands"] = _modes(25, s25.parts.index(mb))
# ── 26 ── 교재 26번: 선 연결(새 부품 없음). 긴 중간 선은 그리지 않고 양 끝 잭 + 짧은 선.
#   왼쪽(+Z) DC → 메인보드 L(로컬 x -21.5, 빨강), 오른쪽 → R(+21.5, 파랑), 검정 선 아래. 서보 → OUT3, 검정 선 위. 전원 = 케이스 꼬리 선 구멍 → 메인보드 뒤 옆면.
#   ⚠ OUT3 핀 자리는 추정(앞 차시와 같은 로컬 x -15.4, z -24·-26·-28)
s26 = A.steps[25]
s26.note = "[교재 26] 케이블 연결\n1. 전원 케이블을 연결합니다.\n2. 왼쪽 DC모터 케이블은 메인보드 왼쪽 커넥터에 연결합니다.\n3. 오른쪽 DC모터 케이블은 메인보드 오른쪽 커넥터에 연결합니다.\n▶ 검정색 선이 아래로 오게 연결합니다.\n5. 서보모터 케이블은 OUT 3 에 연결합니다.\n▶ 검정색 선이 위로 오게 연결합니다." + s26.note[s26.note.find("\n▣"):]
def _smooth(P, n=7):
    P = [np.array(a, float) for a in P]; Q = [P[0]] + P + [P[-1]]; out = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]
_on = lambda q, v: q.p + q.R @ np.array(v, float)
cables = []
_BLK, _WHT, _IVO = 0x111214, 0xffffff, 0xe8dfc4
for _mo in [q for q in s5.parts if q.n == "DC모터"]:
    _lx, _col = (-21.5, 0xef4444) if _mo.p[2] > 0 else (21.5, 0x38a3ff)
    _sg = np.sign(_lx); _out = _mo.R @ np.array([1.0, 0, 0])
    _ends = sorted([_on(_mo, (31.0, -15.5, o)) for o in (1.44, -1.44)], key=lambda q: q[1])   # [아래, 위]
    for _dz, _e, _wc in ((1.3, _ends[0], _BLK), (-1.3, _ends[1], _WHT)):
        _z = -7.5 + _dz
        _w = [_mbw(_lx, 9, _z), _mbw(_lx, 13, _z), _mbw(_lx + _sg * 4, 15, _z + 5), _mbw(_lx + _sg * 7, 14, _z + 14)]
        cables += [_band([_mbw(_lx, 6, _z), _w[0]], 1.2, 0x161616), _band(_smooth(_w), 0.9, _wc), _band([_e, _e + _out * 14], 0.9, _wc)]
    cables.append(_band([_mbw(_lx, 9.2, -9.6), _mbw(_lx, 9.2, -5.4)], 1.5, _col))
    _c = _mo.p + _mo.R @ np.array([31.0, -15.5, 0]) + _out * 8; _zv = _mo.R @ np.array([0, 0, 1.0])
    cables.append(_band([_c - _zv * 2.2, _c + _zv * 2.2], 1.5, _col))
sv = next(q for q in s9.parts if q.n == "서보모터")
cables.append(_band([_mbw(-15.4, 6.5, -26), _mbw(-15.4, 12.5, -26)], 1.7, 0x111111))
for _z, _wc in ((-28, _BLK), (-26, _IVO), (-24, _IVO)):
    cables.append(_band(_smooth([_mbw(-15.4, 12.5, _z), _mbw(-15.4, 17, _z), _mbw(-16.4, 19, _z - 5), _mbw(-18.4, 18, _z - 11)]), 0.6, _wc))
cables.append(_band([_mbw(-15.4, 13.2, -28), _mbw(-15.4, 13.2, -24)], 1.3, 0xf59e0b))
cables.append(_band([_on(sv, (29.0, -14.0, -3.4)), _on(sv, (29.0, -14.0, 3.4))], 1.4, 0xf59e0b))
_j = _mbw(-16.5, 1.5, 35.5)
cables += [_band([_j, _mbw(-16.5, 1.5, 40.5)], 2.2, 0x111111), _band(_smooth([_mbw(-16.5, 1.5, 40.5), _mbw(-16, 0, 44), _mbw(-12, -4, 46), _mbw(-8, -7, 45)]), 1.4, 0x111111)]
_cj = _on(case, (0, 0, 35.5)); _cf = case.R @ np.array([0, 0, 1.0])
cables += [_band([_cj, _cj + _cf * 5], 2.2, 0x111111), _band(_smooth([_cj + _cf * 5, _cj + _cf * 9, _cj + _cf * 10 + (0, 0, 3), _cj + _cf * 9 + (0, 0, 7)]), 1.4, 0x111111)]
s26.kw["bands"] = cables + _modes(25, A.steps[24].parts.index(mb)); s26.kw["madeNoPart"] = True
s26.kw["bookMark"] = {"type": "caution", "label": "DC 왼쪽 L · 오른쪽 R(검정 아래) · 서보 OUT3(검정 위)"}
s26.cam = (1.57, 0.05, False, None, None, None); s26.camSrc = "eye"
A.meta["finalBands"] = s26.kw["bands"]
A.meta["finalSlot"] = 0

import stepchecks_meta; stepchecks_meta.apply(A, "met18")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
# 17번 너트: auto_hover 가 옮긴 앞 부품을 옮기기 전 자세로 재서 z±35 두 개만 66mm(아래판·22브라켓을 지남)가 된다 — 안쪽 너트와 같은 계산값으로 맞춘다
_n17 = [q for q in s17.parts if q.n == "너트"]
for _q in _n17: _q.extra["hover"] = min(q.extra["hover"] for q in _n17)
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.meta["lift"]["27"] = A.meta["lift"].get("26", 0.0)   # 완성 화면 높이 = 마지막 번호
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met18_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met18_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
