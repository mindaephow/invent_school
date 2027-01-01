# 메타 2권 덤프로봇 스카니아(교재 62~70쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 30개 종류):
#   메인프레임 2
#   23브라켓 3
#   315프레임 4
#   8볼트 47
#   너트 54
#   서보모터 1
#   22브라켓 6
#   5볼트 32
#   17프레임 2
#   모터 혼 1
#   링크볼트 2
#   경첩 2
#   37프레임 4
#   39브라켓 4
#   10서포트 2
#   5서포트 2
#   135브라켓 2
#   323프레임 2
#   DC모터 2
#   20서포트 6
#   40서포트 4
#   26브라켓 2
#   30서포트 4
#   111프레임 1
#   건전지 케이스 1
#   중간바퀴 2
#   데코바퀴 2
#   32모터볼트 2
#   메인보드1 1
#   리모컨 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib_meta.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib_meta import *

A = Asm("met-2-met16", "덤프로봇 스카니아", "교재 62~70쪽 · 덤프로봇 스카니아 (1~24단계)", camera={"target": [0, 60, -20], "radius": 420, "theta": -0.75, "phi": 1.05},
        listNote="리모컨은 조립하지 않는 부품이에요. 번호 조립은 아직 시작 전이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met16_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met16_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 62, 2: 62, 3: 62, 4: 63, 5: 63, 6: 63, 7: 64, 8: 64, 9: 64, 10: 65, 11: 65, 12: 65, 13: 66, 14: 66, 15: 66, 16: 67, 17: 67, 18: 67, 19: 68, 20: 68, 21: 68, 22: 69, 23: 69, 24: 70}
_USED = {1: '메인프레임 1, 23브라켓 2, 315프레임 1, 8볼트 6, 너트 6', 2: '서보모터 1, 8볼트 2, 너트 2', 3: '22브라켓 4, 5볼트 4, 8볼트 4', 4: '17프레임 2, 모터 혼 1, 8볼트 1, 링크볼트 1, 너트 1', 5: '8볼트 1', 6: '경첩 2, 37프레임 2, 39브라켓 2, 8볼트 8, 너트 8', 7: '22브라켓 2, 5볼트 4', 8: '5볼트 4', 9: '37프레임 2, 10서포트 2, 5볼트 4, 너트 2', 10: '메인프레임 1, 23브라켓 1, 5서포트 2, 5볼트 2, 너트 2', 11: '135브라켓 2, 39브라켓 2, 315프레임 1, 5볼트 4, 8볼트 8, 너트 8', 12: '8볼트 4, 너트 4', 13: '323프레임 2, 8볼트 4, 너트 4', 14: '링크볼트 1, 너트 1', 15: 'DC모터 2, 5볼트 8', 16: '20서포트 4, 40서포트 4', 17: '315프레임 2, 26브라켓 2, 8볼트 4, 너트 4', 18: '30서포트 4, 8볼트 4', 19: '20서포트 2, 너트 2', 20: '111프레임 1, 너트 2', 21: '건전지 케이스 1, 8볼트 2, 너트 2', 22: '중간바퀴 2, 데코바퀴 2, 32모터볼트 2, 너트 2, 5볼트 2', 23: '메인보드1 1, 너트 4', 24: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 2, 5: 1, 6: 3, 7: 3, 8: 1, 9: 1, 10: 4, 11: 4, 12: 1, 13: 1, 14: 1, 15: 1, 16: 1, 17: 5, 18: 5, 19: 1, 20: 1, 21: 1, 22: 1, 23: 1, 24: 1}
_HIST = {4: '새 묶음은 창고 2에서 시작', 5: '창고 2 묶음을 불러와 창고 1 묶음과 합침', 6: '새 묶음은 창고 3에서 시작', 8: '창고 3 묶음을 불러와 창고 1 묶음과 합침', 10: '새 묶음은 창고 4에서 시작', 12: '창고 4 묶음을 불러와 창고 1 묶음과 합침', 17: '새 묶음은 창고 5에서 시작', 19: '창고 5 묶음을 불러와 창고 1 묶음과 합침'}
for _n in range(1, 25):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# 04 창고 정리(끝 번호까지, 책 그림): 새 창고에서 만드는 번호는 앞 번호를 숨기고, 합치는 번호(5·8·12·19)는 불러오는 번호를 보인다
_HIDE = {4: range(1, 4), 6: range(1, 6), 7: range(1, 6), 10: range(1, 10), 11: range(1, 10), 17: range(1, 17), 18: range(1, 17)}
for _k, _js in _HIDE.items(): A.steps[_k - 1].kw["hideMade"] = {str(_j): "창고 %d 보관" % _SLOT[_j] for _j in _js if _j < _k and _SLOT[_j] != _SLOT[_k]}
for _k, _js in {5: [4], 8: [6, 7], 12: [10, 11], 19: [17, 18]}.items(): A.steps[_k - 1].kw["showMade"] = _js
def cols(x, y, z): return np.column_stack([x, y, z]).astype(float)
_X, _Y, _Z = np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
R_UPSIDE = cols(_X, -_Y, -_Z)          # 너트 넓은 면(-y)이 위(판 쪽)
R_MF = cols(_Z, _Y, -_X)               # 메인프레임 긴 변(로컬 x) = 앞(+Z)
R_315 = cols(-_X, _Y, -_Z)             # 315프레임 가로(로컬 x) = 좌우
R_23 = cols(-_X, _Y, -_Z)              # 23브라켓: 2구 날개는 바깥(+X), 3구 날개는 안쪽에서 위로
R_SV = cols(-_Z, -_X, _Y)              # 서보모터: 출력축(+y)=-X(안쪽), 로컬 x=-Z(앞뒤), 로컬 z=위
R_NUTX = cols(-_Y, _X, _Z)             # 볼트가 +X 로 지날 때 너트 넓은 면이 판(-X) 쪽
# ── 1 ── 교재 62쪽: 메인프레임 뒤 끝(열 x=-55) 아래에 315프레임(윗줄만 겹침), 위에 23브라켓 2(뒤 끝 = x-55, 가운데 옆 = x-5), 8볼트 6(위)·너트 6(아래)
s1 = A.steps[0]; s1.kw.pop("noPart", None); s1.note = "[교재 1] 메인프레임 뒤쪽 끝 아래에 315프레임을 대고, 위에 23브라켓 2개를 올려 8볼트 6개와 너트 6개로 조립해요. 너트는 넓은 면이 판을 향해요."
mf = s1.place("메인프레임", R_MF, (0, 3, 0))
f315 = s1.place_next("315프레임", R_315, "h31", mf, "h105", offset=(0, -(mf.hole("h105")["len"] + partlib.get("315프레임")["holes"][30]["len"]) / 2, 0), dir=[0, -1, 0], joinOrder=1)
_brs = []
for _h in ("h105", "h110"):            # h105 = 뒤 끝(x-55) 줄9, h110 = 가운데 옆(x-5) 줄9 (줄9 = 세계 +X 가장자리)
    _brs.append(s1.place_next("23브라켓", R_23, "h2", mf, _h, offset=(0, (mf.hole(_h)["len"] + partlib.get("23브라켓")["holes"][1]["len"]) / 2, 0), dir=[0, 1, 0], joinOrder=1))
for _host_, _h in ((_brs[0], "h2"), (_brs[0], "h1"), (_brs[1], "h2"), (_brs[1], "h1"), (mf, "h53"), (mf, "h1")):
    _b = s1.attach("8볼트", np.eye(3), {"p1": (_host_, _h)}, joinOrder=2)
    s1.recv("너트", R_UPSIDE, {"h1": (_b, "p1")}, joinOrder=3)
# ── 2 ── 교재 62쪽: 서보모터를 23브라켓 3구 날개의 맨 위 구멍(h5)에 귀 아래 구멍으로 8볼트 2(안쪽에서)·너트 2(바깥)
s2 = A.steps[1]; s2.kw.pop("noPart", None); s2.note = "[교재 2] 서보모터를 23브라켓 2개의 맨 위 구멍에 대고 8볼트 2개와 너트 2개로 조립해요. 서보모터는 메인보드 OUT 3 에 연결해 영점을 먼저 잡아요."
_h_r, _h_f = _brs[0].hole("h5"), _brs[1].hole("h5")
_sh = partlib.get("서보모터")["holes"]
_span = abs(_sh[3]["pos"][0] - _sh[1]["pos"][0])           # 서보 귀 구멍 간격(부품 DB 50 = 브라켓 간격)
sv = s2.place_next("서보모터", R_SV, "h5", _brs[0], "h5", offset=(-(_h_r["len"] + _sh[4]["len"]) / 2, 0, (float(_h_f["pos"][2] - _h_r["pos"][2]) - _span) / 2), dir=[0, 1, 0], joinOrder=1)
for _h in ("h5", "h3"):
    _b = s2.attach("8볼트", cols(_Y, -_X, _Z), {"p1": (sv, _h)}, joinOrder=2)
    s2.recv("너트", R_NUTX, {"h1": (_b, "p1")}, joinOrder=3)
s1.cam = (-2.37, 0.92, False, None, None, None); s2.cam = (-2.07, 1.00, False, None, None, None)
s1.camSrc = s2.camSrc = "fit"
# ── 3 ── 교재 62쪽: 22브라켓 4개를 서보 반대쪽(+Z) 사분면에. 링 칸: 열 x=±25·±15, 줄 z=5·55(책 03 PnP 0.45px). 검정 8볼트(x=±15)는 아래에서 올려 끝이 솟고, 은색 5볼트(x=±25)도 아래에서. 22브라켓은 나사산이 있어 너트 없음.
s3 = A.steps[2]; s3.kw.pop("noPart", None); s3.note = "[교재 3] 서보모터 반대쪽에 22브라켓 4개를 올리고, 메인프레임 아래에서 5볼트 4개(바깥쪽)와 8볼트 4개(안쪽)로 조여요. 8볼트 끝은 위로 솟아요."
_nm = lambda x, z: next(h["id"] for h in partlib.get("메인프레임")["holes"] if np.allclose(mf.hole(h["id"])["pos"][[0, 2]], (x, z), atol=0.1))
_b22 = partlib.get("22브라켓")["holes"]
for _sx in (1, -1):
    for _z in (5, 55):
        _R = np.eye(3) if _sx > 0 else rot_y(180)   # 세운 날개(로컬 +x)는 바깥쪽
        s3.place_next("22브라켓", _R, "h1", mf, _nm(25 * _sx, _z), offset=(0, (mf.hole(_nm(25 * _sx, _z))["len"] + _b22[0]["len"]) / 2, 0), dir=[0, 1, 0], joinOrder=1)
for _sx in (1, -1):
    for _z in (5, 55):
        s3.attach("5볼트", R_UPSIDE, {"p1": (mf, _nm(25 * _sx, _z))}, joinOrder=2)
        s3.attach("8볼트", R_UPSIDE, {"p1": (mf, _nm(15 * _sx, _z))}, joinOrder=2)
s3.cam = (-2.27, 0.76, False, None, None, None); s3.camSrc = "fit"
# ── 4 ── 교재 63쪽: 새 창고 2. 17프레임 2장을 눕혀 첫 판 7번 = 둘째 판 1번(링크볼트+너트, 둘째 판이 위), 첫 판 3번 = 모터 혼 h1(검정 8볼트, ⚠ 아이콘·LIST 에 없음), 혼 육각 홈은 아래(1번 칸 밑).
s4 = A.steps[3]; s4.kw.pop("noPart", None); s4.note = "[교재 4] 7칸 프레임 2장을 링크볼트와 너트로 이어요. 첫 판의 3번 칸에는 검정 볼트로 모터 혼을 아래에 달아요. 링크볼트는 두 판이 돌 수 있는 축이에요."
fr1 = s4.place("17프레임", np.eye(3), (0, 1, 0))
_bh = s4.attach("8볼트", np.eye(3), {"p1": (fr1, "h3")}, joinOrder=1)
horn = s4.recv("모터 혼", cols(-_X, -_Y, _Z), {"h1": (_bh, "p1")}, dir=[0, -1, 0], against=(fr1, "h3"), holeThick=True, joinOrder=2)
fr2 = s4.place_next("17프레임", np.eye(3), "h1", fr1, "h7", offset=(0, (fr1.hole("h7")["len"] + partlib.get("17프레임")["holes"][0]["len"]) / 2, 0), dir=[0, 1, 0], joinOrder=1)
_lb = s4.attach("링크볼트", np.eye(3), {"p1": (fr2, "h1")}, joinOrder=2)
s4.recv("너트", R_UPSIDE, {"h1": (_lb, "p1")}, against=(fr1, "h7"), dir=[0, -1, 0], joinOrder=3)
s4.cam = (-0.08, 0.82, False, None, None, None); s4.camSrc = "fit"
# ── 5 ── 교재 63쪽: 링크 묶음을 세워(판 바깥 = -X, 긴 축 = +Z) 모터 혼 육각 홈을 서보 육각 축에 끼우고 8볼트 1개(첫 판 1번 → 혼 h2).
s5 = A.steps[4]; s5.kw.pop("noPart", None); s5.note = "[교재 5] 링크 묶음의 모터 혼을 서보모터의 육각 축에 끼우고 8볼트 1개로 조여요."
_R5 = cols(_Z, -_X, -_Y)
s5.move_made(Group("링크 묶음", s4.parts), _R5, pivot=tuple(horn.hole("h3")["pos"]), shift=tuple(np.array(sv.peg("p1")["pos"], float) - horn.hole("h3")["pos"]), dir=[-1, 0, 0], recv=(horn,), marks="auto")
s5.attach("8볼트", cols(_Y, -_X, _Z), {"p1": (fr1, "h1")}, joinOrder=2)
s5.cam = (-2.20, 0.87, False, None, None, None); s5.camSrc = "fit"
# ── 6 ── 교재 63쪽: 새 창고 3(눕혀 조립). 다리 2벌 = 37프레임(긴 축 앞뒤, 위) 아래에 끝(-Z)은 경첩 날개, 앞(+Z)은 39브라켓(옆 날개는 아래로). 구멍은 판 네 귀(끝 열, 줄 A·C).
s6 = A.steps[5]; s6.kw.pop("noPart", None); s6.note = "[교재 6] 37프레임 2장에 한쪽 끝은 경첩, 다른 끝은 39브라켓을 아래에 대고 8볼트 8개와 너트 8개로 조립해요. 다리 2개는 좌우 대칭이에요."
_fh = lambda x, z: next(h["id"] for h in partlib.get("315프레임")["holes"] if np.allclose(f315.hole(h["id"])["pos"][[0, 2]], (x, z), atol=0.1))
_LEG = 30.0                                  # 다리 가운데 x: 8번에서 39 날개 구멍(10 간격)이 315프레임 끝줄 x=±25·±35 에 온다
R_37 = rot_y(90)                             # 긴 축(로컬 x) = 앞뒤, 로컬 -x 끝(열 1) = +Z(브라켓 쪽)
R_39 = cols(_Z, -_Y, _X)                     # 옆 날개(로컬 +x) = +Z(바깥 끝), 날개는 아래로
_legs = []
for _sx in (-1, 1):                          # -1 = 책 왼쪽 다리, +1 = 책 오른쪽 다리
    if not _legs: _bd = s6.place("37프레임", R_37, (_sx * _LEG, 1, 0))
    else: _bd = s6.place_next("37프레임", R_37, "h11", _legs[0]["bd"], "h11", offset=(2 * _LEG, 0, 0))
    _br = s6.place_next("39브라켓", R_39, "h7", _bd, "h1", offset=(0, -(_bd.hole("h1")["len"] + partlib.get("39브라켓")["holes"][6]["len"]) / 2, 0), dir=[0, -1, 0], joinOrder=1)
    # 경첩: 날개 구멍 x=+5(h3)를 37 h7 아래에 — 다른 날개 구멍(x=-5)이 h21 에 온다. 통은 판 끝 바깥(-Z)
    _hg = s6.place_next("경첩", np.eye(3), "h3", _bd, "h7", offset=(0, -(_bd.hole("h7")["len"] + partlib.get("경첩")["holes"][2]["len"]) / 2, 0), dir=[0, -1, 0], joinOrder=1)
    for _h in ("h1", "h15", "h7", "h21"):    # 앞 두 곳 = 브라켓 쪽(39 구멍까지), 뒤 두 곳 = 경첩 쪽
        _b = s6.attach("8볼트", np.eye(3), {"p1": (_bd, _h)}, joinOrder=2)
        _nk = {"against": (_hg, {"h7": "h3", "h21": "h1"}[_h]), "dir": [0, -1, 0]} if _h in ("h7", "h21") else {}   # 경첩 쪽 너트는 경첩 날개 아래
        s6.recv("너트", R_UPSIDE, {"h1": (_b, "p1")}, joinOrder=3, **_nk)
    _legs.append({"sx": _sx, "bd": _bd, "br": _br, "hg": _hg})
s6.cam = (0.23, 0.79, False, None, None, None); s6.camSrc = "fit"
# ── 7 ── 교재 64쪽: 22브라켓 2개를 39브라켓 평면의 날개 쪽 구멍 줄(h1·h3)에, 세운 날개는 바깥쪽. 5볼트 4(아래에서, 22브라켓 나사산이라 너트 없음).
s7 = A.steps[6]; s7.kw.pop("noPart", None); s7.note = "[교재 7] 39브라켓 위에 22브라켓을 세운 날개가 바깥을 보게 올리고, 아래에서 5볼트 4개로 조여요. 좌우 대칭이에요."
for _L in _legs:
    _br, _sx = _L["br"], _L["sx"]
    _r22 = np.eye(3) if _sx > 0 else rot_y(180)
    _h39 = "h1" if _sx > 0 else "h3"                                   # 바깥쪽 구멍
    _L["b22"] = s7.place_next("22브라켓", _r22, "h1", _br, _h39, offset=(0, (_br.hole(_h39)["len"] + partlib.get("22브라켓")["holes"][0]["len"]) / 2, 0), dir=[0, 1, 0], joinOrder=1)
    _L["v"] = [s7.attach("5볼트", R_UPSIDE, {"p1": (_br, _h)}, joinOrder=2) for _h in ("h1", "h3")]
s7.cam = (0.28, 0.92, False, None, None, None); s7.camSrc = "fit"
# ── 8 ── 교재 64쪽: 두 다리를 세워(경첩 위, 39 옆 날개가 아래에서 앞(+Z)으로) 메인프레임 뒤 끝 315프레임 끝줄(z=-65, x=±25·±35) 위에 39 날개를 대고 아래에서 5볼트 4개. 책은 아래에서 본 그림.
s8 = A.steps[7]; s8.kw.pop("noPart", None); s8.note = "[교재 8] 다리 2개를 세워 39브라켓 옆 날개를 315프레임 뒤쪽 끝 구멍 위에 대고, 아래에서 5볼트 4개로 조여요. 책 그림은 아래에서 올려다본 모습이에요."
_R8 = cols(-_X, -_Z, -_Y)                                            # 긴 축 -Z(경첩) → 위, 판 윗면 → 뒤(-Z), 39 날개 → 앞(+Z)
_ft = f315.hole(_fh(25, -65)); _ftop = _ft["pos"][1] + _ft["len"] / 2
for _L in _legs: _L["all"] = [p for p in s6.parts + s7.parts if np.sign(p.p[0]) == _L["sx"]]   # 옮기기 전에 다리별로 나눈다(옮기면 p 가 바뀐다)
for _L in _legs:
    _br, _sx, _gp = _L["br"], _L["sx"], _L["all"]
    _piv = np.array(_br.hole("h10")["pos"], float)                       # 39 날개 구멍(판 가운데에서 x+5)
    _xf = -_sx * _LEG - 5                                               # 세우면 좌우가 뒤집힌다(-X → +X)
    _to = np.array((_xf, _ftop + _br.hole("h10")["len"] / 2, -65.0))
    s8.move_made(Group("다리 %s" % ("왼" if _sx < 0 else "오른"), _gp), _R8, pivot=tuple(_piv), shift=tuple(_to - _piv), dir=[0, 1, 0], recv=(_br,), marks="auto")
for _x in (25, 35):
    for _sg in (1, -1):
        s8.attach("5볼트", R_UPSIDE, {"p1": (f315, _fh(_sg * _x, -65))}, joinOrder=2)
s8.cam = (2.60, 0.90, False, None, None, None); s8.camSrc = "eye"
# ── 9 ── 교재 64쪽: 37프레임(3×7) 2장을 세워(앞뒤·상하) 다리 아래 22브라켓 세운 날개 바깥에. 링: 윗줄 1·3칸 = 날개 구멍(h3·h4, 5볼트를 바깥에서), 아랫줄 6칸 = 10서포트(몸통 바깥, 안쪽에서 너트). 1칸이 앞(+Z), 뒤로 뻗는다. 좌우 거울.
s9 = A.steps[8]; s9.kw.pop("noPart", None); s9.note = "[교재 9] 22브라켓의 세운 날개 바깥에 37프레임을 대고 5볼트 4개(한쪽에 둘씩)로 조여요. 뒤쪽 아래 6번 칸에는 10서포트를 바깥에서 끼우고 안쪽에서 너트로 조여요. 좌우 대칭이에요."
for _L in _legs:
    _b = _L["b22"]; _out = 1 if _b.hole("h3")["pos"][0] > 0 else -1          # 바깥 방향(±X)
    _r37 = cols(-_Z, _out * _X, -_out * _Y)                                    # 긴 축(로컬 x) = 뒤(-Z), 윗면 = 바깥
    _top = ("h15", "h17", "h6") if _out > 0 else ("h1", "h3", "h20")          # 윗줄 1·3칸, 아랫줄 6칸
    _pl = s9.place_next("37프레임", _r37, _top[0], _b, "h3", offset=(_out * (_b.hole("h3")["len"] + partlib.get("37프레임")["holes"][0]["len"]) / 2, 0, 0), dir=[_out, 0, 0], joinOrder=1)
    _rx = cols(-_Y, _X, _Z) if _out > 0 else cols(_Y, -_X, _Z)                # 머리·몸통(+y) = 바깥
    for _h in _top[:2]:
        s9.attach("5볼트", _rx, {"p1": (_pl, _h)}, joinOrder=2)
    _sp = s9.attach("10서포트", _rx, {"p1": (_pl, _top[2])}, joinOrder=2)
    s9.place_rest("너트", cols(_Y, -_X, _Z) if _out > 0 else cols(-_Y, _X, _Z), "h1", _pl, _top[2], toward=(-_out, 0, 0), via=(_sp, "p1"), dir=[-_out, 0, 0], recv=True, joinOrder=3)   # 안쪽 면, 넓은 면이 판 쪽(부품사전 서포트 수나사 너트)
s9.cam = (1.94, 1.09, False, None, None, None); s9.camSrc = "fit"
# ── 10 ── 교재 65쪽: 새 창고 4. 두 번째 메인프레임(검은 면이 위) 뒤집기 전 자세. 책 10 구멍 79점 호모그래피로 링 칸 확정 = 열 x=+45, 줄 z=5·15(메인프레임 h51·h38, 세계 X=-5·-15, Z=+45).
#   아래에서 5볼트 2 → 5서포트 2(수나사가 위) → 23브라켓 2구 날개(긴 3구 날개는 판 가운데 줄에서 위) → 너트 2(넓은 면이 날개 쪽).
s10 = A.steps[9]; s10.kw.pop("noPart", None); s10.note = "[교재 10] 두 번째 메인프레임 아래에서 5볼트 2개를 끼워 5서포트 2개를 조이고, 그 위에 23브라켓의 짧은 날개를 얹어 너트 2개로 조여요. 긴 날개는 위로 서요."
mf2 = s10.place("메인프레임", R_MF, (0, 3, 0))
_sp = []
for _h in ("h51", "h38"):
    _b = s10.attach("5볼트", R_UPSIDE, {"p1": (mf2, _h)}, joinOrder=1)
    _sp.append(s10.recv("5서포트", R_UPSIDE, {"h1": (_b, "p1")}, dir=[0, 1, 0], against=(mf2, _h), holeThick=True, joinOrder=2))
br10 = s10.recv("23브라켓", np.eye(3), {"h1": (_sp[0], "p1"), "h2": (_sp[1], "p1")}, dir=[0, 1, 0], faceFromHole=True, joinOrder=3)
_nl = partlib.get("너트")["holes"][0]["len"]
for _s, _h in zip(_sp, ("h1", "h2")):                                    # 날개 윗면에 넓은 면(place_rest 는 브라켓 전체 높이를 면으로 잡아 못 씀)
    _g = _s.peg("p1")
    s10.place_next("너트", np.eye(3), "h1", br10, _h, offset=(0, (br10.hole(_h)["len"] + _nl) / 2, 0), dir=[0, 1, 0], recv=True, thick=_nl,
                   marks=[[float(v) for v in _g["pos"] + _g["dir"] * _g["len"] / 2]], joinOrder=4)
# ── 11 ── 교재 65쪽: 책은 화살표 없이 판을 뒤집어 그림(금색 면·5볼트 머리가 위, 23브라켓은 아래). 긴 축(Z)을 축으로 180도.
#   책 11 구멍 94점 호모그래피: 135브라켓 = 뒤 끝 두 모서리(열 x=-55·-45, 줄 z=±35), 39브라켓 = 가운데 옆(열 5·15, 줄 ±35), 5볼트 머리 = h51·h38(10번과 같은 곳, 확인).
s11 = A.steps[10]; s11.kw.pop("noPart", None); s11.note = "[교재 11] 메인프레임을 뒤집어 5볼트 머리가 위로 오게 해요. 뒤 끝에는 135브라켓 2개를 판 아래에 대고 315프레임을 비스듬히 달아 8볼트 8개와 너트 8개로 조여요. 가운데 양옆에는 39브라켓 2개를 옆 날개가 서게 아래에 대고 위에서 5볼트 4개로 조여요."
R_flip = cols(-_X, -_Y, _Z)
s11.move_made(Group("적재함 판", s10.parts), R_flip, pivot=tuple(mf2.p), dir=[0, 1, 0], hover=0.01, noGuide=True)
_mh = lambda x, z: next(h["id"] for h in partlib.get("메인프레임")["holes"] if np.allclose(h["pos"][::2], (x, z), atol=0.1))   # 판 자체 좌표(열 x, 줄 z)
_below = lambda hid, n, h: (0, -(mf2.hole(hid)["len"] + partlib.get(n)["holes"][h]["len"]) / 2, 0)
R_135 = R_MF                                                            # 긴 축 +Z, 3구 날개는 뒤(-Z) 위로 45도
_n135, _u135 = np.array([0, 1, 1]) / 2 ** 0.5, np.array([0, 1, -1]) / 2 ** 0.5   # 기운 날개의 윗면 방향, 오르막 방향
_b135 = {}
for _sx in (1, -1):                                                      # 세계 X=±35 (판 줄 z=±35)
    _z = 35 * _sx
    _h = _mh(-55, _z)
    _b135[_sx] = s11.place_next("135브라켓", R_135, "h1", mf2, _h, offset=_below(_h, "135브라켓", 0), dir=[0, 0, -1], joinOrder=1)   # 책처럼 뒤 바깥에서 밀어 넣음
_R315 = cols(-_X, _n135, _u135)
_p315 = np.array(partlib.get("315프레임")["holes"][0]["len"] / 2 + partlib.get("135브라켓")["holes"][4]["len"] / 2)
f315b = s11.place_next("315프레임", _R315, "h1", _b135[1], "h5", offset=tuple(_n135 * _p315), dir=[0, 1, 0], joinOrder=2)
for _h in (_mh(-55, 35), _mh(-45, 35), _mh(-55, -35), _mh(-45, -35)):      # 판 쪽 8볼트(위) + 너트(아래)
    _b = s11.attach("8볼트", np.eye(3), {"p1": (mf2, _h)}, joinOrder=3)
    s11.recv("너트", R_UPSIDE, {"h1": (_b, "p1")}, joinOrder=4)
for _h in ("h1", "h31", "h15", "h45"):                                    # 315프레임 양 끝(줄 ±5 = 날개 h5·h3)
    _b = s11.attach("8볼트", cols(_X, _n135, -_u135), {"p1": (f315b, _h)}, hover=float(partlib.get("315프레임")["size"][0]), joinOrder=3)   # 판 볼트의 띄운 자리와 안 닿게 315 길이만큼 띄움
    s11.recv("너트", cols(_X, -_n135, _u135), {"h1": (_b, "p1")}, joinOrder=4)
_b39 = partlib.get("39브라켓")["holes"]
for _sx in (1, -1):                                                      # 3×3 판은 바깥에 서고 1줄 날개(h10~h12)는 판 아래
    _R = cols(-_Y, -_sx * _X, -_sx * _Z)
    _z = 35 * _sx
    _ids = (_mh(5, _z), _mh(15, _z))
    _host = _ids[0] if _sx > 0 else _ids[1]
    s11.place_next("39브라켓", _R, "h10", mf2, _host, offset=_below(_host, "39브라켓", 9), dir=[_sx, 0, 0], joinOrder=1)   # 책처럼 옆 바깥에서
    for _h in _ids:
        s11.attach("5볼트", np.eye(3), {"p1": (mf2, _h)}, joinOrder=3)
s10.cam = (-0.68, 0.86, False, None, None, None); s11.cam = (0.57, 0.75, False, [[-190.0, 0.0, -100.0], [100.0, 0.0, -100.0], [-190.0, 60.0, 50.0], [100.0, 60.0, 50.0]], None, None)
s10.camSrc = s11.camSrc = "fit"
# ── 12 ── 교재 65쪽 '경첩에 결합': 창고 4 적재함 판을 다리 위 경첩에 얹는다. 링 = 판 열 -15, 줄 ±25·±35(책 12 판 네 귀 호모그래피) ↔ 경첩 날개 x=±25·±35.
#   경첩 h4~h6 날개를 뒤(-Z)로 90도 접어 그 위에 판을 얹는다(책 14 PnP: 39 볼트 z=-65/-57, 링크 끝 z=-21.5 ↔ 앞으로 접으면 18mm 앞으로 어긋남). 8볼트는 위에서 판·날개를 꿰고 너트는 날개 아래.
s12 = A.steps[11]; s12.kw.pop("noPart", None); s12.note = "[교재 12] 적재함 판을 다리 위 경첩에 대고 위에서 8볼트 4개를 꿰어 너트 4개로 조여요. 39브라켓의 3×3 판은 위로, 23브라켓은 아래로 가게 놓아요."
for _L in _legs: _L["hg"].fold(-90, s12)                                 # - = h4~h6 날개가 세운 다리에서 뒤(-Z)로 눕는다
_w = _legs[0]["hg"].hole("h5")
_tray = s10.parts + s11.parts
_cz = float(mf2.hole(_mh(-15, 25))["pos"][2] - mf2.p[2])
_dy = _w["pos"][1] + _w["len"] / 2 + mf2.hole(_mh(-15, 25))["len"] / 2 - mf2.p[1]
_hole_z = _w["pos"][2]
s12.move_made(Group("적재함", _tray), np.eye(3), pivot=tuple(mf2.p), shift=(0, float(_dy), float(_hole_z - _cz - mf2.p[2])), dir=[0, 1, 0], noGuide=True)
for _x in (25, 35):
    for _sg in (1, -1):
        _h = _mh(-15, _sg * _x)
        _b = s12.attach("8볼트", np.eye(3), {"p1": (mf2, _h)}, hostPose=True, joinOrder=1)
        _hw = next(L["hg"] for L in _legs if np.sign(L["hg"].p[0]) == np.sign(_b.p[0]))   # 같은 쪽 경첩 날개
        _wh = min(("h4", "h6"), key=lambda h: abs(_hw.hole(h)["pos"][0] - _b.p[0]))
        s12.recv("너트", R_UPSIDE, {"h1": (_b, "p1")}, against=(_hw, _wh), dir=[0, -1, 0], hostPose=True, joinOrder=2)
s12.cam = (-2.61, 0.96, False, [[140.0, 0.0, -190.0], [-70.0, 0.0, 60.0], [140.0, 130.0, -190.0], [-70.0, 130.0, 60.0]], None, None); s12.camSrc = "fit"
# ── 13 ── 교재 66쪽: 323프레임 2장을 39브라켓 3×3 판 바깥에 세워(앞뒤) 대고, 바깥에서 8볼트 2개씩, 안쪽 너트. 링 = 프레임 13·15번 칸 윗줄 ↔ 39 윗줄 앞뒤 끝 구멍(프레임 가운데 = 판 가운데).
s13 = A.steps[12]; s13.kw.pop("noPart", None); s13.note = "[교재 13] 323프레임 2장을 39브라켓 판 바깥에 대고, 바깥에서 8볼트 4개를 꿰어 안쪽에서 너트 4개로 조여요. 좌우 대칭이에요."
_f3 = lambda x, z: next(h["id"] for h in partlib.get("323프레임")["holes"] if np.allclose(h["pos"][::2], (x, z), atol=0.1))
_b39s = [p for p in s11.parts if p.n == "39브라켓"]
for _br in _b39s:
    _out = 1 if _br.p[0] > 0 else -1
    _top = [h["id"] for h in partlib.get("39브라켓")["holes"][:9] if abs(_br.hole(h["id"])["pos"][1] - max(_br.hole(k["id"])["pos"][1] for k in partlib.get("39브라켓")["holes"][:9])) < 0.1]
    _top.sort(key=lambda h: _br.hole(h)["pos"][2]); _rear, _front = _top[0], _top[-1]
    _R = cols(_Z, _out * _X, _out * _Y)                                        # 긴 축 = 앞(+Z), 윗면 = 바깥
    _zr = 5 * _out                                                          # 프레임 줄(로컬 z) 중 위쪽
    _gap = (_br.hole(_rear)["len"] + partlib.get("323프레임")["holes"][0]["len"]) / 2
    _fr = s13.place_next("323프레임", _R, _f3(5, _zr), _br, _rear, offset=(_out * _gap, 0, 0), dir=[_out, 0, 0], joinOrder=1)
    for _fx, _bh_ in ((5, _rear), (15, _front)):
        _b = s13.attach("8볼트", cols(-_Y, _X, _Z) if _out > 0 else cols(_Y, -_X, _Z), {"p1": (_fr, _f3(_fx, _zr))}, joinOrder=2)
        s13.recv("너트", cols(_Y, -_X, _Z) if _out > 0 else cols(-_Y, _X, _Z), {"h1": (_b, "p1")}, against=(_br, _bh_), dir=[-_out, 0, 0], joinOrder=3)
s13.cam = (-2.00, 0.94, False, [[60.0, 0.0, -250.0], [-60.0, 0.0, 70.0], [60.0, 130.0, -250.0], [-60.0, 130.0, 70.0]], None, None); s13.camSrc = "fit"
# ── 14 ── 교재 66쪽: 둘째 17프레임 끝 구멍(h7) ↔ 적재함 아래 23브라켓 맨 아래 구멍(h5), 링크볼트 1·너트 1. 서보 혼 축과 첫 링크볼트에서 두 프레임을 돌려 맞춘다.
s14 = A.steps[13]; s14.kw.pop("noPart", None); s14.note = "[교재 14] 서보 링크의 둘째 프레임 끝 구멍을 적재함 아래 23브라켓 구멍에 맞추고 링크볼트와 너트로 조여요. 링크볼트는 돌 수 있게 이어요."
def _rx(a): return np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
_S = np.array(sv.peg("p1")["pos"], float)
_J = np.array(fr2.hole("h1")["pos"], float)                                   # 첫 링크볼트 축 — 첫 프레임은 서보 영점(수평) 그대로
_r2 = float(np.linalg.norm((fr2.hole("h7")["pos"] - _J)[1:]))
_P = np.array(_legs[0]["hg"].p, float)                                        # 경첩 통 축(x 방향)
_T0 = np.array(br10.hole("h5")["pos"], float)
_lo, _hi = 0.0, np.radians(45)                                                # 둘째 프레임 길이 = 두 링크볼트 거리가 되는 적재함 앞 들림 각(책: 약 15도)
for _i in range(50):
    _th = (_lo + _hi) / 2
    _lo, _hi = (_th, _hi) if np.linalg.norm((_P + _rx(-_th) @ (_T0 - _P) - _J)[1:]) < _r2 else (_lo, _th)
s14.move_made(Group("적재함 들림", s10.parts + s11.parts + s12.parts + s13.parts), _rx(-_th), pivot=tuple(_P), dir=[0, 1, 0], hover=0.01, noGuide=True)
for _L in _legs: _L["hg"].fold(round(-90 - float(np.degrees(_th)), 2), s14)      # 뒤 날개도 적재함을 따라 내려간다
_T = np.array(br10.hole("h5")["pos"], float)
_ang = lambda w: float(np.arctan2(w[1], w[0]))
_be = _ang((_T - _J)[1:]) - _ang((fr2.hole("h7")["pos"] - _J)[1:])
_lnk = [fr2, _lb] + [p for p in s4.parts if p.n == "너트"]
s14.move_made(Group("연결판", _lnk), _rx(_be), pivot=tuple(_J), dir=[-1, 0, 0], hover=0.01, noGuide=True)
_lb2 = s14.attach("링크볼트", cols(_Y, -_X, _Z), {"p1": (fr2, "h7")}, hostPose=True, joinOrder=1)
s14.recv("너트", R_NUTX, {"h1": (_lb2, "p1")}, against=(br10, "h5"), dir=[1, 0, 0], hostPose=True, joinOrder=2)
s14.cam = (-1.57, 1.35, False, [[0.0, 0.0, -250.0], [0.0, 0.0, 60.0], [0.0, 120.0, -250.0], [0.0, 120.0, 60.0]], None, None); s14.camSrc = "eye"
print("14 링크: 적재함 들림 %.1f도, 둘째 프레임 %.1f도 회전, 끝 구멍-브라켓 구멍 %.2fmm" % (np.degrees(_th), np.degrees(_be), np.linalg.norm((fr2.hole("h7")["pos"] - _T)[1:])))
# ── 15 ── 교재 66쪽: DC모터 2개를 메인프레임 앞(+Z) 끝의 22브라켓 4개(3번) 세운 날개 바깥에 5볼트 8개(22브라켓 나사산, 너트 없음). 링: 날개 구멍 2개(높이 10) × 4 = 귀 구멍 h2~h5.
#   책 15 왼쪽 그림 날개 링 8점 PnP 0.57px. 육각 축은 좌우 바깥, 라벨 = 바깥(축) 면, 축·선은 앞(+Z) 끝.
s15 = A.steps[14]; s15.kw.pop("noPart", None); s15.note = "[교재 15] DC모터 2개를 22브라켓의 세운 날개 바깥에 대고 5볼트 8개로 조여요. 육각 축은 좌우 바깥의 앞쪽에 오고, 두 모터는 좌우 대칭이에요."
_w22 = {(int(np.sign(p.p[0])), 55 if p.hole("h1")["pos"][2] > 30 else 5): p for p in s3.parts if p.n == "22브라켓"}
_mh3 = {h["id"]: h for h in partlib.get("DC모터")["holes"]}
for _sx in (-1, 1):
    _R = cols(_Z, _sx * _X, _sx * _Y)                                     # 긴 축(로컬 x) = 앞, 축(로컬 y) = 바깥
    _br = _w22[(_sx, 5)]
    _bh = "h3" if _sx < 0 else "h4"
    _mo = s15.place_next("DC모터", _R, "h2", _br, _bh, offset=(_sx * (_br.hole(_bh)["len"] + _mh3["h2"]["len"]) / 2, 0, 0), dir=[_sx, 0, 0], joinOrder=1)
    _rx = cols(-_Y, _X, _Z) if _sx > 0 else cols(_Y, -_X, _Z)              # 머리 = 바깥
    for _h in ("h2", "h3", "h4", "h5"):
        s15.attach("5볼트", _rx, {"p1": (_mo, _h)}, joinOrder=2)
s15.cam = (-1.54, 0.94, False, None, None, None); s15.camSrc = "fit"
# ── 16 ── 교재 67쪽: 3번에서 아래에서 올린 8볼트 4개의 끝(x=±15, z=5·55, 22브라켓 위)에 40서포트 4개를 조이고(암나사 아래), 그 수나사에 20서포트 4개를 이어 쌓는다.
s16 = A.steps[15]; s16.kw.pop("noPart", None); s16.note = "[교재 16] 22브라켓 위로 솟은 검은 볼트 4개에 40서포트 4개를 조이고, 그 위에 20서포트 4개를 이어 끼워요."
for _b in [p for p in s3.parts if p.n == "8볼트"]:
    _br = _w22[(int(np.sign(_b.p[0])), 55 if _b.p[2] > 30 else 5)]
    _s40 = s16.recv("40서포트", R_UPSIDE, {"h1": (_b, "p1")}, dir=[0, 1, 0], against=(_br, "h2"), holeThick=True, joinOrder=1)
    s16.recv("20서포트", R_UPSIDE, {"h1": (_s40, "p1")}, dir=[0, 1, 0], against=(_s40, "h1"), holeThick=True, joinOrder=2)
s16.cam = (-0.6, 0.80, False, None, None, None); s16.camSrc = "eye"
# ── 17 ── 교재 67쪽: 새 창고 5. 26브라켓 2개(긴 팔 = 앞뒤, 앞 끝 날개는 아래로) 위에 315프레임 2장(가로). 링: 뒤 판은 앞 줄(A), 앞 판은 뒤 줄(C)의 양 끝 칸(1·15) ↔ 브라켓 구멍 뒤에서 2번째·5번째(h5·h2, 30 간격). 위에서 8볼트 4, 아래 너트 4.
s17 = A.steps[16]; s17.kw.pop("noPart", None); s17.note = "[교재 17] 26브라켓 2개 위에 315프레임 2장을 가로로 올리고, 위에서 8볼트 4개를 꿰어 브라켓 아래에서 너트 4개로 조여요. 브라켓의 꺾인 끝은 앞쪽에서 아래로 가요."
R_26 = cols(_Z, -_Y, _X)                                                  # 긴 팔(로컬 x) = 앞, 날개는 아래
_h315 = lambda pl, x, z: next(h["id"] for h in partlib.get("315프레임")["holes"] if np.allclose(h["pos"][::2], (x, z), atol=0.1))
_p17r = s17.place("315프레임", np.eye(3), (0, 1, -20))
_br26, _p17f = {}, None
for _sx in (-1, 1):
    _hh = _h315(_p17r, 35 * _sx, 5)
    _b = s17.attach("8볼트", np.eye(3), {"p1": (_p17r, _hh)}, joinOrder=2)
    _br26[_sx] = s17.recv("26브라켓", R_26, {"h5": (_b, "p1")}, against=(_p17r, _hh), dir=[0, -1, 0], holeThick=True, joinOrder=1)
    s17.recv("너트", R_UPSIDE, {"h1": (_b, "p1")}, joinOrder=3)
_br = _br26[-1]
_p17f = s17.place_next("315프레임", np.eye(3), _h315(None, -35, -5), _br, "h2", offset=(0, (_br.hole("h2")["len"] + 2) / 2, 0), dir=[0, 1, 0], joinOrder=1)
for _sx in (-1, 1):
    _hh = _h315(None, 35 * _sx, -5)
    _b = s17.attach("8볼트", np.eye(3), {"p1": (_p17f, _hh)}, joinOrder=2)
    s17.recv("너트", R_UPSIDE, {"h1": (_b, "p1")}, against=(_br26[_sx], "h2"), dir=[0, -1, 0], joinOrder=3)
s17.cam = (-0.63, 0.72, False, None, None, None); s17.camSrc = "fit"
# ── 18 ── 교재 67쪽: 30서포트 4개를 두 판의 바깥 줄(뒤 판 C, 앞 판 A) 양 끝 칸(1·15)에 세우고, 아래에서 8볼트 4(브라켓 h6·h1 구멍과 판을 꿰어 서포트 암나사에).
s18 = A.steps[17]; s18.kw.pop("noPart", None); s18.note = "[교재 18] 30서포트 4개를 315프레임 바깥쪽 네 귀에 세우고, 브라켓 아래에서 8볼트 4개로 조여요."
for _sx in (-1, 1):
    for _pl, _bh, _z in ((_p17r, "h6", -5), (_p17f, "h1", 5)):
        _b = s18.attach("8볼트", R_UPSIDE, {"p1": (_br26[_sx], _bh)}, joinOrder=1)
        s18.recv("30서포트", R_UPSIDE, {"h1": (_b, "p1")}, dir=[0, 1, 0], against=(_pl, _h315(None, 35 * _sx, _z)), holeThick=True, joinOrder=2)
s18.cam = (-0.63, 0.68, False, None, None, None); s18.camSrc = "fit"
# ── 19 ── 교재 67쪽: 17·18 받침판을 16번 서포트 4기둥(x=±15, z=5·55) 위에 얹는다(판 칸 5·11 의 바깥 줄). 뒤 판 = 20서포트 2, 앞 판 = 너트 2.
s19 = A.steps[18]; s19.kw.pop("noPart", None); s19.note = "[교재 19] 받침판을 22브라켓 위에 세운 서포트 4개에 얹어요. 뒤쪽 315프레임은 20서포트 2개로, 앞쪽 315프레임은 너트 2개로 조여요."
_top16 = {(int(np.sign(p.p[0])), 55 if p.p[2] > 30 else 5): p for p in s16.parts if p.n == "20서포트"}
_t = _top16[(-1, 5)].hole("h1"); _sy = float(_t["pos"][1] + _t["len"] / 2)       # 서포트 몸통 윗면
s19.move_made(Group("받침판", s17.parts + s18.parts), np.eye(3), pivot=tuple(_p17r.p), shift=(0, float(_sy + 1 - _p17r.p[1]), float(5 - _p17r.hole(_h315(None, -15, -5))["pos"][2])), dir=[0, 1, 0], noGuide=True)
_sp19 = {}
for _sx in (-1, 1):
    _sp19[_sx] = s19.recv("20서포트", R_UPSIDE, {"h1": (_top16[(_sx, 5)], "p1")}, dir=[0, 1, 0], against=(_p17r, _h315(None, 15 * _sx, -5)), hostPose=True, holeThick=True, joinOrder=1)
    s19.place_rest("너트", np.eye(3), "h1", _p17f, _h315(None, 15 * _sx, 5), toward=(0, 1, 0), via=(_top16[(_sx, 55)], "p1"), dir=[0, 1, 0], recv=True, joinOrder=1)
s19.cam = (-0.30, 0.68, False, None, None, None); s19.camSrc = "eye"
# ── 20 ── 교재 68쪽: 111프레임(가로)을 19번 20서포트 2개 위에 얹고 너트 2.
s20 = A.steps[19]; s20.kw.pop("noPart", None); s20.note = "[교재 20] 뒤쪽 20서포트 2개 위에 111프레임을 가로로 얹고 너트 2개로 조여요."
_f111 = s20.recv("111프레임", np.eye(3), {"h3": (_sp19[-1], "p1"), "h9": (_sp19[1], "p1")}, dir=[0, 1, 0], against=(_sp19[-1], "h1"), holeThick=True, joinOrder=1)
for _sx in (-1, 1):
    s20.place_rest("너트", np.eye(3), "h1", _f111, "h3" if _sx < 0 else "h9", toward=(0, 1, 0), via=(_sp19[_sx], "p1"), dir=[0, 1, 0], recv=True, joinOrder=2)
s20.cam = (-0.30, 0.68, False, None, None, None); s20.camSrc = "eye"
# ── 21 ── 교재 68쪽: 건전지 케이스(날개가 뒤, 몸은 앞 +Z, 선 구멍이 아래)의 옆 날개 아래에서 5번째 구멍(h5·h18) ↔ 26브라켓 앞 끝 날개의 아래 구멍(h8). 앞에서 8볼트 2, 날개 뒤 너트 2.
s21 = A.steps[20]; s21.kw.pop("noPart", None); s21.note = "[교재 21] 건전지 케이스를 앞쪽 브라켓의 내려온 날개에 대요. 케이스 아래에서 5번째 구멍을 맞추고 앞에서 8볼트 2개, 뒤에서 너트 2개로 조여요."
R_case = cols(_X, _Z, -_Y)                                              # 날개(로컬 -y) = 뒤, 선 구멍(로컬 +z) = 아래, h1~13 = 로컬 -x
_chl = lambda h: partlib.get("건전지 케이스")["holes"][int(h[1:]) - 1]["len"]
case = s21.place_next("건전지 케이스", R_case, "h5", _br26[-1], "h8", offset=(0, 0, (_br26[-1].hole("h8")["len"] + _chl("h5")) / 2), dir=[0, 0, 1], joinOrder=1)
for _sx, _ch in ((-1, "h5"), (1, "h18")):
    _b = s21.attach("8볼트", R_case, {"p1": (case, _ch)}, joinOrder=2)
    s21.recv("너트", cols(_X, -_Z, _Y), {"h1": (_b, "p1")}, against=(_br26[_sx], "h8"), dir=[0, 0, -1], hostPose=True, joinOrder=3)
s21.cam = (-0.62, 1.05, False, None, None, None); s21.camSrc = "eye"
# ── 22 ── 교재 69쪽: 중간바퀴 2 = DC모터 육각 축 + 너트를 먼저 끼운 32모터볼트(너트는 머리와 바퀴 사이). 데코바퀴 2 = 9번 10서포트에 씌우고(육각 홈 안쪽) 바깥에서 5볼트.
s22 = A.steps[21]; s22.kw.pop("noPart", None); s22.note = "[교재 22] DC모터 축에 중간바퀴를 끼우고 32모터볼트에 너트를 먼저 끼운 뒤 바깥에서 조여요. 뒤쪽 10서포트에는 데코바퀴를 끼우고 바깥에서 5볼트 2개를 하나씩 조여요."
_tail22 = []
for _m in [q for q in s15.parts if q.n == "DC모터"]:
    _out, _Rm = _m.R[:, 1].copy(), _m.R.copy()                             # 육각 축이 뻗는 바깥
    _w = s22.recv("중간바퀴", _Rm, {"h1": (_m, "p1")}, dir=[float(v) for v in _out], joinOrder=1)
    _n = s22.place_next("너트", _Rm, "h1", _w, "h1", offset=tuple(float(v) for v in _out * (partlib.get("중간바퀴")["holes"][0]["len"] + partlib.get("너트")["holes"][0]["len"]) / 2), dir=[float(v) for v in _out], joinOrder=2)
    _b = s22.attach("32모터볼트", _Rm, {"p1": (_n, "h1")}, joinOrder=2)
    _i = s22.parts.index(_n); s22.parts[_i:_i + 2] = [_b, _n]               # 재생: noGuide 너트는 바로 앞 볼트에 실려 온다
    _tail22.append((_n, _b))
for _sp in [q for q in s9.parts if q.n == "10서포트"]:
    _out = _sp.R[:, 1].copy()
    _pl = next(q for q in s9.parts if q.n == "37프레임" and np.sign(q.p[0]) == np.sign(_sp.p[0]))
    _bt = s22.attach("5볼트", _sp.R, {"p1": (_sp, "h1")}, joinOrder=2)
    s22.recv("데코바퀴", _sp.R, {"h1": (_bt, "p1")}, dir=[float(v) for v in _out], against=(_pl, "h15" if _out[0] > 0 else "h1"), holeThick=True, joinOrder=1)
s22.cam = (-0.70, 1.00, False, None, None, None); s22.camSrc = "eye"
# ── 23 ── 교재 69쪽: 18번 30서포트 4개의 수나사에 메인보드1 날개를 씌우고 너트 4. 핀 헤더 앞(+Z)·노란 버튼 뒤(-Z). 모드 6번 = 1·2번 칸 불.
s23 = A.steps[22]; s23.kw.pop("noPart", None); s23.note = "[교재 23] 앞쪽에 세운 30서포트 4개 위에 메인보드를 올려요. 핀이 앞, 노란 버튼이 뒤를 봐요. 너트 4개로 조여요."
R_MB = cols(-_X, _Y, -_Z)
_s30 = {(int(np.sign(q.p[0])), 55 if q.p[2] > 30 else 5): q for q in s18.parts if q.n == "30서포트"}
_mbh = lambda h: next(k for k in partlib.get("메인보드1")["holes"] if k["id"] == h)
_MBH = {(1, 5): "h2", (1, 55): "h12", (-1, 5): "h15", (-1, 55): "h25"}   # (세계 x 부호, z) → 보드 구멍
_sp0 = _s30[(1, 5)].hole("h1"); _stud = _s30[(1, 5)].peg("p1")
_top = float(_stud["pos"][1] - _stud["len"] / 2)                          # 수나사 밑동 = 서포트 몸통 윗면
_hp = np.array(_mbh("h2")["pos"], float)
mb = s23.place_next("메인보드1", R_MB, "h2", _s30[(1, 5)], "h1", offset=(0, float(_top + _mbh("h2")["len"] / 2 - _sp0["pos"][1]), 0), dir=[0, 1, 0], joinOrder=1,
                   recv=True,
                   marks=[[float(v) for v in q.peg("p1")["pos"] + q.peg("p1")["dir"] * q.peg("p1")["len"] / 2] for q in _s30.values()])
for _k, _q in _s30.items():
    _g = _q.peg("p1")
    s23.place_next("너트", np.eye(3), "h1", mb, _MBH[_k], offset=(0, (_mbh(_MBH[_k])["len"] + partlib.get("너트")["holes"][0]["len"]) / 2, 0), dir=[0, 1, 0], recv=True,
                   thick=partlib.get("너트")["holes"][0]["len"], marks=[[float(v) for v in _g["pos"] + _g["dir"] * _g["len"] / 2]], joinOrder=2)
s23.cam = (2.65, 0.70, False, None, None, None); s23.camSrc = "eye"
_band = lambda P, r, c: {"pts": [[round(float(v), 2) for v in q] for q in P], "closed": False, "r": r, "color": c}
_mbw = lambda x, y, z: mb.p + mb.R @ np.array([x, y, z], float)
def _modes(step, i): return [dict(_band([_mbw(x - 1.6, 6.3, -15.5), _mbw(x + 1.6, 6.3, -15.5)], 1.45, 0x29a9e0), follow="%d:%d" % (step, i)) for x in (-15.5, -5.5)]
s23.kw["bands"] = _modes(23, s23.parts.index(mb))
# ── 24 ── 교재 70쪽(책 25번, 위에서 본 그림, 그림 위 = +Z·왼쪽 = +X): 선 연결. 긴 중간 선은 그리지 않고 양 끝 잭 + 짧은 선.
#   DC 왼쪽(+X) = 메인보드 L(로컬 x -21.5, 빨강), 오른쪽 = R(+21.5, 파랑), 검정 선 아래(뒤). 서보 → OUT3, 검정 선 위(앞). 전원 = 케이스 선 → 메인보드 뒤 옆면.
#   ⚠ OUT3 핀 자리는 추정(메타 보드 +X 쪽 6줄 핀의 셋째 줄, 로컬 x -15.4, z -24·-26·-28)
s24 = A.steps[23]
s24.note = "[교재 24] 케이블 연결\n1. 전원 케이블을 연결합니다.\n2. 왼쪽 DC모터 케이블은 메인보드 왼쪽 커넥터에 연결합니다.\n3. 오른쪽 DC모터 케이블은 메인보드 오른쪽 커넥터에 연결합니다.\n▶ 검정색 선이 아래로 오게 연결합니다.\n4. 서보모터 케이블은 OUT 3 에 연결합니다.\n▶ 검정색 선이 위로 오게 연결합니다."
def _smooth(P, n=7):
    P = [np.array(a, float) for a in P]; Q = [P[0]] + P + [P[-1]]; out = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]
_on = lambda q, v: q.p + q.R @ np.array(v, float)
cables = []
_BLK, _WHT, _IVO = 0x111214, 0xffffff, 0xe8dfc4
for _mo in [q for q in s15.parts if q.n == "DC모터"]:
    _lx, _col = (-21.5, 0xef4444) if _mo.p[0] > 0 else (21.5, 0x38a3ff)
    _sg = np.sign(_lx); _out = _mo.R @ np.array([1.0, 0, 0])
    _ends = sorted([_on(_mo, (31.0, -15.5, o)) for o in (1.44, -1.44)], key=lambda q: q[1])   # [아래, 위]
    for _dz, _e, _wc in ((1.3, _ends[0], _BLK), (-1.3, _ends[1], _WHT)):
        _z = -7.5 + _dz
        _w = [_mbw(_lx, 9, _z), _mbw(_lx, 13, _z), _mbw(_lx + _sg * 4, 15, _z + 5), _mbw(_lx + _sg * 7, 14, _z + 14)]
        cables += [_band([_mbw(_lx, 6, _z), _w[0]], 1.2, 0x161616), _band(_smooth(_w), 0.9, _wc), _band([_e, _e + _out * 14], 0.9, _wc)]
    cables.append(_band([_mbw(_lx, 9.2, -9.6), _mbw(_lx, 9.2, -5.4)], 1.5, _col))   # 색 띠: 2핀 줄만
    _c = _mo.p + _mo.R @ np.array([31.0, -15.5, 0]) + _out * 8; _zv = _mo.R @ np.array([0, 0, 1.0])
    cables.append(_band([_c - _zv * 2.2, _c + _zv * 2.2], 1.5, _col))
cables.append(_band([_mbw(-15.4, 6.5, -26), _mbw(-15.4, 12.5, -26)], 1.7, 0x111111))
for _z, _wc in ((-28, _BLK), (-26, _IVO), (-24, _IVO)):
    cables.append(_band(_smooth([_mbw(-15.4, 12.5, _z), _mbw(-15.4, 17, _z), _mbw(-16.4, 19, _z - 5), _mbw(-18.4, 18, _z - 11)]), 0.6, _wc))
cables.append(_band([_mbw(-15.4, 13.2, -28), _mbw(-15.4, 13.2, -24)], 1.3, 0xf59e0b))
cables.append(_band([_on(sv, (29.0, -14.0, -3.4)), _on(sv, (29.0, -14.0, 3.4))], 1.4, 0xf59e0b))   # 서보 선(부품에 붙은 토막) 색 띠
_j = _mbw(-16.5, 1.5, 35.5)
cables += [_band([_j, _mbw(-16.5, 1.5, 40.5)], 2.2, 0x111111), _band(_smooth([_mbw(-16.5, 1.5, 40.5), _mbw(-16, 0, 44), _mbw(-12, -4, 46), _mbw(-8, -7, 45)]), 1.4, 0x111111)]
_cj = _on(case, (0, 0, 35.5)); _cf = case.R @ np.array([0, 0, 1.0])
cables += [_band([_cj, _cj + _cf * 5], 2.2, 0x111111), _band(_smooth([_cj + _cf * 5, _cj + _cf * 9, _cj + _cf * 10 + (3, 0, 0), _cj + _cf * 9 + (7, 0, 0)]), 1.4, 0x111111)]
s24.kw["bands"] = cables + _modes(23, A.steps[22].parts.index(mb)); s24.kw["madeNoPart"] = True
s24.kw["bookMark"] = {"type": "caution", "label": "DC 왼쪽 L · 오른쪽 R(검정 아래) · 서보 OUT3(검정 위)"}
s24.cam = (-3.14, 0.05, False, None, None, None); s24.camSrc = "eye"
A.meta["finalBands"] = s24.kw["bands"]
A.meta["finalSlot"] = 0
import stepchecks_meta; stepchecks_meta.apply(A, "met16")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
for _n, _b in _tail22:   # 22번: 너트를 먼저 끼운 채 들어온다(화살표 없음)
    _n.extra["hover"] = _b.extra["hover"]; _n.extra["carriedByHost"] = True; _n.extra["noGuide"] = True
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.meta["lift"]["25"] = A.meta["lift"].get("24", 0.0)   # 완성 화면 높이 = 마지막 번호
_fdef = _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "met16_def.json")
_df = json.load(open(_fdef, encoding="utf-8")); _df["lift"] = A.meta.get("lift") or {}; json.dump(_df, open(_fdef, "w", encoding="utf-8"), ensure_ascii=False)   # 검사(design-verify 바닥 기준)가 화면과 같은 올림을 읽게
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met16_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met16_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
