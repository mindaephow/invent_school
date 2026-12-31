# 메타 2권 중장비로봇 트레일러(교재 21~28쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 25개 종류):
#   DC모터 2
#   22브라켓 8
#   5볼트 42
#   315프레임 5
#   115프레임 2
#   20서포트 4
#   40서포트 4
#   너트 21
#   10서포트 9
#   111프레임 2
#   링크볼트 1
#   와셔 1
#   작은바퀴 2
#   모터볼트 2
#   323프레임 1
#   메인프레임 2
#   23브라켓 2
#   8볼트 12
#   중간바퀴 2
#   32볼트 2
#   링크너트 2
#   39브라켓 2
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

A = Asm("met-2-met13", "중장비로봇 트레일러", "교재 21~28쪽 · 중장비로봇 트레일러 (1~22단계)", camera={"target": [-25, 50, -35], "radius": 550, "theta": 0.65, "phi": 0.9},
        listNote="리모컨은 조립하지 않는 부품이에요. 조립 부품은 모두 맞아요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met13_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met13_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 21, 2: 21, 3: 21, 4: 22, 5: 22, 6: 22, 7: 23, 8: 23, 9: 23, 10: 24, 11: 24, 12: 24, 13: 25, 14: 25, 15: 25, 16: 26, 17: 26, 18: 26, 19: 27, 20: 27, 21: 27, 22: 28}
_USED = {1: 'DC모터 2, 22브라켓 4, 5볼트 8', 2: '315프레임 1, 115프레임 1, 5볼트 6', 3: '20서포트 2, 40서포트 2, 너트 2', 4: '20서포트 2, 40서포트 2, 너트 2', 5: '10서포트 1, 너트 1', 6: '111프레임 2, 링크볼트 1, 와셔 1', 7: '115프레임 1, 10서포트 2, 5볼트 2, 너트 2', 8: '315프레임 1, 10서포트 2, 22브라켓 2, 5볼트 2', 9: '5볼트 2', 10: '작은바퀴 2, 모터볼트 2', 11: '323프레임 1, 22브라켓 2, 메인프레임 1, 5볼트 8', 12: '23브라켓 2, 8볼트 4, 너트 4', 13: '중간바퀴 2, 10서포트 2, 32볼트 2', 14: '링크너트 2', 15: '315프레임 1, 메인프레임 1, 8볼트 4, 너트 4', 16: '39브라켓 2, 5볼트 4', 17: '315프레임 2, 8볼트 4, 너트 4', 18: '10서포트 2, 너트 2', 19: '5볼트 2', 20: '건전지 케이스 1, 5볼트 4', 21: '메인보드1 1, 5볼트 4', 22: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 2, 9: 1, 10: 1, 11: 3, 12: 3, 13: 4, 14: 3, 15: 3, 16: 3, 17: 3, 18: 3, 19: 1, 20: 1, 21: 1, 22: 1}
_HIST = {8: '새 묶음(윗판)은 창고 2에서 시작', 9: '창고 2의 윗판을 불러와 창고 1 묶음과 합침', 11: '새 묶음(짐칸)은 창고 3에서 시작', 13: '새 묶음(뒷바퀴)은 창고 4에서 시작', 14: '창고 4의 바퀴를 불러와 창고 3 짐칸과 합침', 19: '창고 3의 짐칸을 불러와 창고 1 앞부분과 합침'}
for _n in range(1, 23):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# ── 1 ── 교재 21쪽 1번: DC모터 2개 + 모터마다 양쪽 귀에 22브라켓 1개·5볼트 2개(브라켓 4, 볼트 8, 너트 없음). 로봇 앞 = +Z(케이블), 왼쪽 = +X, 위 = +Y.
# 책 1번 왼쪽 그림은 +X 쪽에서 본다(그림 왼쪽 = +Z). 아래 모터 = 왼쪽(+X, 축·DC-300 스티커 면 +X), 위 모터 = 오른쪽(-X, 축 -X). 두 모터 케이블 = +Z. 같은 조립을 케이블 축(Z)으로 180도 돌린 것.
# 귀: 축 쪽(로컬 +y)에 볼트 머리, 몸통 쪽에 22브라켓(세로 날개가 귀 뒤, 가로 날개는 바닥에서 로봇 가운데 쪽 = 2번 315·115프레임 볼트 자리 X=±35·±25, Z=±25)
s1 = A.steps[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] DC모터 2개의 양쪽 귀에 22브라켓을 5볼트 8개로 조립해요. 브라켓은 귀 뒤(몸통 쪽), 볼트 머리는 축 쪽이에요. 두 모터의 축은 서로 반대쪽(바깥), 선은 둘 다 앞쪽이에요."
cols = lambda x, y, z: np.column_stack([x, y, z]).astype(float)
X3, Y3, Z3 = np.eye(3)
_xc = max(h["pos"][0] for h in partlib.get("315프레임")["holes"])   # 2번 315프레임 끝 열(1·15) = 모터 가운데 X
moL = s1.place("DC모터", cols(Z3, X3, Y3), (_xc, partlib.get("DC모터")["size"][2] / 2, 0))
moR = s1.place_next("DC모터", cols(Z3, -X3, -Y3), "h5", moL, "h4", offset=(-2 * float(moL.hole("h4")["pos"][0]), 0, 0))
# (아래 귀 구멍, 위 귀 구멍) — 앞(+Z) 귀, 뒤(-Z) 귀
for _mo, _out, _ears in ((moL, X3, (("h5", "h4"), ("h3", "h2"))), (moR, -X3, (("h4", "h5"), ("h2", "h3")))):
    _Rb = cols(np.cross(_out, Y3), _out, np.cross(np.cross(_out, Y3), _out))   # 볼트 머리 = 축 쪽
    for (_lo, _hi), _fz in zip(_ears, (1.0, -1.0)):   # _fz = 브라켓을 책 왼쪽 칸처럼 앞(+Z)·뒤(-Z) 바깥에 벌려 띄운다. 브라켓을 귀 뒤에 대고(place_next) 볼트를 귀 앞에서 조인다
        _br = s1.place_next("22브라켓", cols(_out, Y3, np.cross(_out, Y3)), "h3", _mo, _lo,
                            offset=tuple(float(v) for v in -_out * (_mo.hole(_lo)["len"] + partlib.get("22브라켓")["holes"][2]["len"]) / 2), dir=[0.0, 0.0, _fz], joinOrder=1)
        for _h in (_lo, _hi): s1.attach("5볼트", _Rb, {"p1": (_mo, _h)}, joinOrder=2)
s1.cam = (1.55, 0.75, False, None, None, None); s1.camSrc = "fit"

# ── 2 ── 교재 21쪽 2번(위에서 본 그림): 315프레임(선 쪽 +Z)·115프레임(반대쪽 -Z)을 1번 브라켓 가로 날개 위에 얹고 5볼트 6개. 볼트 머리 = 프레임 위(3번 그림), 브라켓 구멍은 나사산이 있어 너트 없음.
# 인쇄면: 번호 1 = +X(그림 아래), 15 = -X, 315 의 C열 = 안쪽(Z 25)·A열 = 바깥(Z 35). 구멍 h1~h15 = C열 1~15, h31~h45 = A열 1~15.
# 날개 위 자리 = 브라켓 h1(X ±35). 높이는 브라켓 구멍 길이(1)와 판 두께(2)의 반씩.
s2 = A.steps[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 315프레임(선 있는 앞쪽)과 115프레임(뒤쪽)을 브라켓 위에 올리고 5볼트 6개로 조여요. 315프레임은 C열 1·3·13·15번, 115프레임은 1·15번 구멍이에요."
Rf = cols(-X3, Y3, -Z3)
_brs = [p for p in s1.parts if p.n == "22브라켓"]   # 순서: 왼쪽(+X) 앞·뒤, 오른쪽(-X) 앞·뒤
_up = lambda br, fr: (0.0, (br.hole("h1")["len"] + partlib.get(fr)["holes"][0]["len"]) / 2, 0.0)
f315 = s2.place_next("315프레임", Rf, "h1", _brs[0], "h1", offset=_up(_brs[0], "315프레임"), dir=[0.0, 1.0, 0.0], joinOrder=1)
f115 = s2.place_next("115프레임", Rf, "h1", _brs[1], "h1", offset=_up(_brs[1], "115프레임"), dir=[0.0, 1.0, 0.0], joinOrder=1)
for _f, _hs in ((f315, ("h1", "h3", "h13", "h15")), (f115, ("h1", "h15"))):
    for _h in _hs: s2.attach("5볼트", np.eye(3), {"p1": (_f, _h)}, joinOrder=2)
s2.cam = (1.57, 0.05, False, None, None, None); s2.camSrc = "fit"   # axes_fit(02_P) 카메라의 화면 위 방향 = -X (위에서 내려다봄). axes_fit 의 theta 0.04 는 정수직 시점에서 방위각이 뜻이 없는 값이라 up 벡터에서 구한 1.57 을 쓴다

# ── 3 ── 교재 21쪽 3번: 315프레임 A열(바깥) 5번·11번에 40서포트를 세우고 아래에서 너트, 그 위에 20서포트를 돌려 끼운다.
s3 = A.steps[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 315프레임 A열 5번·11번 구멍에 40서포트를 세우고 아래에서 너트로 조여요. 그 위에 20서포트를 돌려 끼워요."
_Rn = np.diag([1.0, -1.0, -1.0])   # 너트: 넓은 면(-y)이 프레임 쪽(위)
for _h in ("h35", "h41"):
    _s40 = s3.attach("40서포트", np.eye(3), {"p1": (f315, _h)}, joinOrder=1)
    s3.place_rest("너트", _Rn, "h1", f315, _h, (0, -1, 0), via=(_s40, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)
    s3.attach("20서포트", np.eye(3), {"p1": (_s40, "h1")}, joinOrder=3)
s3.cam = (0.44, 0.69, False, None, None, None); s3.camSrc = "fit"

# ── 4 ── 교재 22쪽 4번(-Z 쪽에서 본 그림): 115프레임 5번·11번 구멍에 40서포트 + 아래 너트, 위에 20서포트(3번과 같은 방식). 링 칸 = 책 확대로 왼쪽 볼트(1번)부터 센 5·11번.
s4 = A.steps[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 115프레임 5번·11번 구멍에 40서포트를 세우고 아래에서 너트로 조여요. 그 위에 20서포트를 돌려 끼워요."
for _h in ("h5", "h11"):
    _s40 = s4.attach("40서포트", np.eye(3), {"p1": (f115, _h)}, joinOrder=1)
    s4.place_rest("너트", _Rn, "h1", f115, _h, (0, -1, 0), via=(_s40, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)
    s4.attach("20서포트", np.eye(3), {"p1": (_s40, "h1")}, joinOrder=3)
s4.cam = (2.44, 0.77, False, None, None, None); s4.camSrc = "fit"

# ── 5 ── 교재 22쪽 5번: 115프레임 가운데 8번 구멍(5·11번 사이 한가운데)에 10서포트 1개 + 아래 너트 1개.
s5 = A.steps[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 115프레임 가운데 8번 구멍에 10서포트를 세우고 아래에서 너트로 조여요."
sup10 = s5.attach("10서포트", np.eye(3), {"p1": (f115, "h8")}, joinOrder=1)
s5.place_rest("너트", _Rn, "h1", f115, "h8", (0, -1, 0), via=(sup10, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)
s5.cam = (2.49, 0.76, False, None, None, None); s5.camSrc = "fit"

# ── 6 ── 교재 22쪽 6번(-Z 쪽에서 본 그림, 화면 왼쪽 = +X): 10서포트 위에 111프레임 2개(11번 구멍)를 V자로 겹치고(아래 = -X 쪽, 위 = +X 쪽 — 오른쪽 칸에서 +X 프레임 모서리가 위로 지나감), 와셔, 링크볼트 순으로 쌓아 링크볼트를 서포트 암나사에 조인다.
#   벌린 각 _TH = 프레임이 X 축에서 뒤(-Z)로 벌어진 각(책 그림을 카메라로 풀어 읽은 값)
s6 = A.steps[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 111프레임 2개의 11번 구멍을 10서포트 위에 V자로 겹쳐 놓고 와셔를 올린 뒤 링크볼트를 조여요. 두 프레임은 링크볼트를 중심으로 돌 수 있어요."
_TH = np.radians(45.0)
_f111 = lambda sg: cols(np.array([sg * np.cos(_TH), 0.0, np.sin(_TH)]), Y3, np.cross(np.array([sg * np.cos(_TH), 0.0, np.sin(_TH)]), Y3))   # local +x(11번 쪽) = 바깥 끝 → 링크볼트 쪽. sg=+1: -X 프레임, -1: +X 프레임
# 프레임·와셔는 받는 돌기가 없어(10서포트는 암나사) 손 안내점을 두지 않는다 — 링크볼트 돌기가 꿰는 맞물림으로 화면이 안내점을 정한다
link_r = s6.place_rest("111프레임", _f111(1.0), "h11", sup10, "h1", (0, 1, 0), dir=[0, 1, 0], joinOrder=1)
link_l = s6.place_rest("111프레임", _f111(-1.0), "h11", link_r, "h11", (0, 1, 0), dir=[0, 1, 0], joinOrder=2)
_wa = s6.place_rest("와셔", np.eye(3), "h1", link_l, "h11", (0, 1, 0), dir=[0, 1, 0], joinOrder=3)
lbolt = s6.attach("링크볼트", np.eye(3), {"p1": (_wa, "h1")}, joinOrder=4)
s6.cam = (-3.14, 0.80, False, None, None, None); s6.camSrc = "fit"

# ── 7 ── 교재 23쪽 7번(-Z 쪽에서 본 그림): 115프레임 1개를 4번의 20서포트(115프레임 5·11번) 위에 올려 5볼트 2개로 조이고, 끝 구멍 1·15번에 10서포트를 위로 세워 아래에서 너트.
#   근거: 책 07 왼쪽 칸 링 = 올라가는 판 1·5·11·15번 + 가까운(-Z) 서포트 두 개의 윗구멍. 먼 쪽(+Z, 315 A열) 서포트는 판 뒤에 더 높이 서 있다.
s7 = A.steps[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 115프레임을 뒤쪽 20서포트 2개 위에 올리고 5볼트 2개를 5번·11번 구멍에 조여요. 끝의 1번·15번 구멍에는 10서포트를 세우고 아래에서 너트로 조여요."
_s20 = [p for p in s4.parts if p.n == "20서포트"]   # 순서: h5(+X), h11(-X)
_on = lambda sup: (0.0, (sup.hole("h1")["len"] + partlib.get("115프레임")["holes"][0]["len"]) / 2, 0.0)
f115b = s7.place_next("115프레임", Rf, "h5", _s20[0], "h1", offset=_on(_s20[0]), dir=[0.0, 1.0, 0.0], joinOrder=1)
for _h in ("h5", "h11"): s7.attach("5볼트", np.eye(3), {"p1": (f115b, _h)}, joinOrder=2)
for _h in ("h1", "h15"):
    _s10 = s7.attach("10서포트", np.eye(3), {"p1": (f115b, _h)}, joinOrder=2)
    s7.place_rest("너트", _Rn, "h1", f115b, _h, (0, -1, 0), via=(_s10, "p1"), dir=[0, -1, 0], recv=True, joinOrder=3)
s7.cam = (-3.13, 0.86, False, None, None, None); s7.camSrc = "fit"

# ── 8 ── 교재 23쪽 8번(+Z 쪽 위에서 본 그림, 화면 오른쪽 = +X): 새 묶음(윗판, 창고 2). 315프레임 양 끝(1·15번 열) 밑에 22브라켓 1개씩(세로 날개가 A열 긴 변에서 아래로),
#   A열 구멍에 10서포트(브라켓 나사산에 조임), C열 구멍에 5볼트. 22브라켓은 구멍에 나사산이 있어 너트 없음. 판 자세는 2번 315프레임과 같음(1번 열 = +X, A열 = +Z).
s8 = A.steps[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 315프레임 양 끝 밑에 22브라켓을 대고, A열 구멍은 10서포트로, C열 구멍은 5볼트로 조여요. 브라켓의 다른 날개는 A열 쪽에서 아래로 내려가요."
f315b = s8.place("315프레임", Rf, (0.0, partlib.get("315프레임")["size"][1] / 2 + partlib.get("22브라켓")["size"][1], 0.0))   # 아래로 내려가는 브라켓 높이만큼 올려 바닥 위(A4)
_Ab = Rf @ np.array([0.0, 0.0, -1.0])   # C열 → A열 방향(세계)
_Rb8 = cols(_Ab, -Y3, np.cross(_Ab, -Y3))   # local +x(세로 날개) = A열 쪽, local -y(가로 날개) = 위(판 밑면에 닿음)
for _a, _c in (("h31", "h1"), ("h45", "h15")):
    _br = s8.place_next("22브라켓", _Rb8, "h1", f315b, _a, offset=(0.0, -(partlib.get("22브라켓")["holes"][0]["len"] + f315b.hole(_a)["len"]) / 2, 0.0), dir=[0.0, -1.0, 0.0], joinOrder=1)
    s8.attach("10서포트", np.eye(3), {"p1": (f315b, _a)}, joinOrder=2)
    s8.attach("5볼트", np.eye(3), {"p1": (f315b, _c)}, joinOrder=2)
s8.cam = (0.62, 0.85, False, None, None, None); s8.camSrc = "fit"

# ── 9 ── 교재 23쪽 9번(+Z 쪽 위에서 본 그림): 8번 윗판 묶음(창고 2)을 수직으로 내려 앞 20서포트 2개(3번, 315 A열 5·11번 위)에 올리고, 윗판 A열 5·11번에 5볼트 2개를 조인다.
#   근거: 책 09 왼쪽 그림의 분홍 링 = 윗판 A열 구멍 2곳과 앞 20서포트 윗면 2곳(화면에서 수직으로 같은 거리만큼 위). 판 방향은 바닥 315프레임과 같음.
import hovercheck_meta as hovercheck
s9 = A.steps[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 8번 윗판을 앞쪽 20서포트 2개 위에 올리고 A열 5번·11번 구멍에 5볼트 2개를 조여요."
_sf = [p for p in s3.parts if p.n == "20서포트"]   # 순서: h35(+X), h41(-X)
_tops = [_sf[i].hole("h1")["pos"] + np.array((0.0, _sf[i].hole("h1")["len"] / 2, 0.0)) for i in (0, 1)]
_move = _sf[0].hole("h1")["pos"] + np.array((0.0, (_sf[0].hole("h1")["len"] + f315b.hole("h35")["len"]) / 2, 0.0)) - f315b.hole("h35")["pos"]
s9.move_made(Group("8번 윗판 묶음", list(s8.parts)), np.eye(3), pivot=(0, 0, 0), shift=tuple(float(v) for v in _move), dir=[0, 1, 0], hover=hovercheck.HOVER,
             group="윗판", marks={id(f315b): [[float(v) for v in t] for t in _tops]}, recv=[f315b])
for _h in ("h35", "h41"): s9.attach("5볼트", np.eye(3), {"p1": (f315b, _h)}, hostPose=True, joinOrder=2)
s9.cam = (0.50, 0.72, False, None, None, None); s9.camSrc = "fit"

# ── 10 ── 교재 24쪽 10번(+Z 정면 그림): 두 DC모터의 바깥 육각 축에 작은바퀴를 바깥에서 끼우고(구멍 6개 면 = 바깥) 모터볼트로 조인다. 분홍 선 = 축(X) 방향, 좌우 대칭.
s10 = A.steps[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 작은바퀴 2개를 DC모터 바깥쪽 축에 끼우고 모터볼트 2개로 조여요. 바퀴의 작은 구멍 6개가 있는 면이 바깥이에요."
for _mo, _out in ((moL, X3), (moR, -X3)):
    _Rw = cols(np.cross(_out, Y3), _out, np.cross(np.cross(_out, Y3), _out))   # local +y(구멍 6개 면·볼트 머리) = 바깥
    _wh = s10.recv("작은바퀴", _Rw, {"h1": (_mo, "p1")}, dir=[float(v) for v in _out], joinOrder=1)
    s10.attach("모터볼트", _Rw, {"p1": (_wh, "h1")}, joinOrder=2)
s10.cam = (0.01, 0.86, False, None, None, None); s10.camSrc = "fit"

# ── 11 ── 교재 24쪽 11번(+Z 쪽 위에서 뒤를 본 그림, 화면 오른쪽 = +X): 새 묶음(짐칸, 창고 3). 메인프레임(12열 X 방향, 1열 -X, A줄 -Z, 바닥에 눕힘) 뒤 끝에 323프레임(1번 -X, A줄 위, 글자면 +Z)을 22브라켓 2개로 세운다.
#   브라켓: 가로 날개는 메인프레임 윗면 1열/12열의 A·B줄 2구멍, 세로 날개는 323 앞면 1열/23열의 A·C줄 2구멍(구멍에 나사산 → 너트 없음). 볼트 머리 = 323 뒷면(-Z)·메인프레임 아랫면(-Y): 책 오른쪽 그림의 브라켓 구멍에는 작은 나사 끝만 보인다.
s11 = A.steps[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 메인프레임 뒤쪽 끝에 323프레임을 22브라켓 2개로 세워요. 5볼트 8개를 메인프레임은 아래에서, 323프레임은 뒤에서 브라켓 구멍에 조여요."
_bh = partlib.get("5볼트")["size"][1] - partlib.get("5볼트")["pegs"][0]["len"]   # 볼트 머리 높이
mf = s11.place("메인프레임", np.eye(3), (0.0, partlib.get("메인프레임")["size"][1] / 2 + _bh, 0.0))   # 아랫면 볼트 머리만큼 올려 바닥 위(A4)
_R22 = cols(-Z3, Y3, X3)   # local +x(세로 날개) = 뒤(-Z), local -y(가로 날개) = 아래(판 윗면에 닿음)
_br11 = [s11.place_next("22브라켓", _R22, "h1", mf, _a, offset=(0.0, (partlib.get("22브라켓")["holes"][0]["len"] + mf.hole(_a)["len"]) / 2, 0.0), dir=[0.0, 1.0, 0.0], joinOrder=1) for _a in ("h105", "h117")]
f323 = s11.place_next("323프레임", cols(X3, Z3, -Y3), "h47", _br11[0], "h4", offset=(0.0, 0.0, -(_br11[0].hole("h4")["len"] + partlib.get("323프레임")["holes"][0]["len"]) / 2), dir=[0.0, 0.0, -1.0], joinOrder=2)
for _h in ("h47", "h1", "h69", "h23"): s11.attach("5볼트", cols(X3, -Z3, Y3), {"p1": (f323, _h)}, joinOrder=3)
for _h in ("h105", "h92", "h117", "h104"): s11.attach("5볼트", np.diag([1.0, -1.0, -1.0]), {"p1": (mf, _h)}, joinOrder=3)
s11.cam = (0.0, 0.88, False, None, None, None); s11.camSrc = "fit"

# ── 12 ── 교재 24쪽 12번(+Z 쪽 위에서 뒤를 본 그림, 화면 오른쪽 = +X): 메인프레임 양옆에 23브라켓 1개씩. 2구멍 날개를 아랫면의 1·2열(왼쪽)/11·12열(오른쪽) 가운데 줄(3줄 촘촘한 줄의 가운데, z=0: h53·h54 / h64·h65)에 대고, 3구멍 날개는 판 바깥에서 위로.
#   8볼트 4개는 위에서(머리 = 윗면), 너트 4개는 브라켓 아래(23브라켓은 나사산 없음). 근거: 책 12 왼쪽 칸 분홍 링 = y250(촘촘한 줄 241·250·258의 가운데), 1·2·11·12열.
s12 = A.steps[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 23브라켓 2개의 2구멍 날개를 메인프레임 아랫면 양끝 가운데 줄에 대고 8볼트 4개를 위에서 끼워 아래에서 너트로 조여요. 3구멍 날개는 바깥에서 위로 서요."
_under = lambda br, hole: (0.0, -(br["holes"][0]["len"] + mf.hole(hole)["len"]) / 2, 0.0)
_b23 = partlib.get("23브라켓")
for _R, _sg, _outer, _inner in ((cols(-X3, Y3, -Z3), -1.0, "h53", "h54"), (np.eye(3), 1.0, "h65", "h64")):
    _br = s12.place_next("23브라켓", _R, "h1", mf, _outer, offset=_under(_b23, _outer), dir=[_sg, 0.0, 0.0], joinOrder=1)
    for _h, _bh23 in ((_outer, "h1"), (_inner, "h2")):
        _bt = s12.attach("8볼트", np.eye(3), {"p1": (mf, _h)}, joinOrder=2)
        s12.place_rest("너트", _Rn, "h1", _br, _bh23, (0, -1, 0), via=(_bt, "p1"), dir=[0, -1, 0], recv=True, joinOrder=3)
s12.cam = (0.01, 0.92, False, [[-125.0, 0.0, 0.0], [125.0, 0.0, 0.0], [0.0, 0.0, 45.0], [0.0, 45.0, -40.0]], None, None); s12.camSrc = "fit"

# ── 13 ── 교재 25쪽 13번(앞 위에서 본 그림): 새 묶음(뒷바퀴, 창고 4). 중간바퀴 2개를 나란히(축 세로), 32볼트를 아래에서 꿰어 위의 10서포트 암나사에 조인다. 서포트 수나사 돌기는 위(바퀴 반대쪽).
#   바퀴 면: 부품의 살 있는 면(+y)을 서포트 쪽(위)으로 — 책 13 윗면에 살·분홍 육각이 보인다(부품 육각 구멍은 양쪽 관통이라 육각으로는 면이 갈리지 않는다. ⚠ 추정). 14번에서 이 묶음을 축 X 로 눕혀 옮긴다.
s13 = A.steps[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 32볼트 2개를 중간바퀴 아래에서 꿰어 위의 10서포트에 조여요. 10서포트의 돌기는 위를 향해요."
_wd = partlib.get("중간바퀴")
_wy = _wd["holes"][0]["len"] / 2 + _bh   # 볼트 머리가 바닥에 닿는 높이(A4)
wheel_a = s13.place("중간바퀴", np.eye(3), (0.0, _wy, 0.0))
wheel_b = s13.place_next("중간바퀴", np.eye(3), "h1", wheel_a, "h1", offset=(_wd["size"][0] + 4.0, 0.0, 0.0), joinOrder=1)   # 책 13 두 바퀴 중심 간격 245px = 지름 232px 의 1.06배
_Rup = np.diag([1.0, -1.0, -1.0])   # 볼트 머리 아래 · 10서포트 암나사 아래, 수나사 위
for _wh in (wheel_a, wheel_b):
    _bt = s13.attach("32볼트", _Rup, {"p1": (_wh, "h1")}, joinOrder=2)
    s13.recv("10서포트", _Rup, {"h1": (_bt, "p1")}, dir=[0, 1, 0], against=(_wh, "h1"), holeThick=True, joinOrder=1)
s13.cam = (0.0, 0.75, False, [[-45.0, 0.0, 0.0], [113.0, 0.0, 0.0], [34.0, 90.0, 0.0], [34.0, -25.0, 0.0]], None, None); s13.camSrc = "eye"

# ── 14 ── 교재 25쪽 14번(+Z 쪽 위에서 뒤를 본 그림): 13번 바퀴 묶음 2개(창고 4)를 눕혀(축 X) 23브라켓 3구멍 날개의 맨 위 구멍(h5)에 10서포트 수나사를 바깥에서 끼우고, 안쪽에서 링크너트 1개씩.
#   근거: 책 14 왼쪽 칸 분홍 링 = 날개의 세 구멍(y 191·199·207px) 중 맨 위 y191. 바퀴 바깥면(볼트 머리) 바깥, 서포트가 안쪽. 링크너트는 책 문구대로 꽉 조인 뒤 살짝 풀어 바퀴가 돈다(관절 등록).
import copy as _cp
s14 = A.steps[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 뒷바퀴 2개를 23브라켓 3구멍 날개의 맨 위 구멍에 바깥에서 끼우고 안쪽에서 링크너트로 조여요. 꽉 조인 다음 바퀴가 잘 돌게 살짝 풀어요."
_br12 = [p for p in s12.parts if p.n == "23브라켓"]   # 순서: 왼쪽(-X), 오른쪽(+X)
_sup = [p for p in s13.parts if p.n == "10서포트"]; _bolt = [p for p in s13.parts if p.n == "32볼트"]
for _k, (_wh, _br, _ox, _ko) in enumerate(((wheel_a, _br12[0], -1.0, "왼쪽"), (wheel_b, _br12[1], 1.0, "오른쪽"))):
    _Rm = cols(_ox * Y3, -_ox * X3, Z3)   # 서포트 수나사 방향(+Y) → 차 가운데 쪽(-_ox·X)
    _sp = _sup[_k]; _pv = np.array(_wh.p, float)
    _tmp = _cp.copy(_sp); _tmp.p = _Rm @ (_sp.p - _pv) + _pv; _tmp.R = _Rm @ _sp.R
    _sh = merge_shift(_tmp, "p1", _br, "h5")
    s14.move_made(Group(_ko + " 뒷바퀴 묶음", [_wh, _bolt[_k], _sp]), _Rm, pivot=tuple(float(v) for v in _pv), shift=tuple(float(v) for v in _sh),
                  dir=[_ox, 0.0, 0.0], hover=hovercheck.HOVER, group=_ko + " 뒷바퀴", marks="auto")
    _t = np.array((-_ox, 0.0, 0.0)); _h5 = _br.hole("h5")   # 안쪽 면 = h5 가운데 + 날개 두께/2
    s14.place_hang("링크너트", cols(_ox * Y3, -_ox * X3, Z3), "h1", _sp, "p1", float(np.dot(_h5["pos"], _t)) + _h5["len"] / 2, _t, dir=[-_ox, 0.0, 0.0], recv=True, joinOrder=3)
s14.cam = (0.58, 0.96, False, [[-140.0, 0.0, 0.0], [95.0, 0.0, 0.0], [0.0, 0.0, 45.0], [0.0, 45.0, -45.0]], None, None); s14.camSrc = "fit"

# ── 15 ── 교재 25쪽 15번(+Z 쪽 위에서 뒤를 본 그림): 둘째 메인프레임을 첫 메인프레임 +Z 끝에 평평하게 잇고, 315프레임 1개를 두 판 아래 이음매에 가로(긴 쪽 X = 메인 3~10열)로 댄다. 8볼트 4개 위에서, 너트 4개 아래.
#   근거: 책 15 분홍 링 = 앞판 끝줄 3·10열(165,186)·(320,186)px, 315 양끝 A·C 줄(163,213)·(163,230)·(322,213)·(322,230)px, 뒤판 첫 줄 3·10열(159,255)·(326,255)px.
#   315 의 A·C 줄 간격 10mm 가 구멍 결합을 정한다(메인프레임 모델 폭 78·줄 ±35 → 판 사이 2mm).
s15 = A.steps[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 두 번째 메인프레임을 첫 메인프레임 뒤에 평평하게 잇고 315프레임을 두 판 아래에 대요. 8볼트 4개를 위에서 끼워 너트 4개로 조여요."
_fd = partlib.get("315프레임"); _ft = _fd["holes"][0]["len"]
_dn = lambda hole: (0.0, -(_ft + mf.hole(hole)["len"]) / 2, 0.0)
f315u = s15.place_next("315프레임", np.eye(3), "h31", mf, "h3", offset=_dn("h3"), dir=[0.0, 0.0, 1.0], joinOrder=1)   # h31 = 315 왼쪽 끝 첫 줄(-Z), 메인 h3 = 3열 끝줄(+Z)
mf2 = s15.place_next("메인프레임", np.eye(3), "h107", f315u, "h1", offset=(0.0, (_ft + mf.hole("h3")["len"]) / 2, 0.0), dir=[0.0, 0.0, 1.0], joinOrder=2)   # h107 = 3열 첫 줄(-Z), 315 h1 = 왼쪽 끝 끝줄(+Z)
for _pl, _ph, _fh in ((mf, "h3", "h31"), (mf, "h11", "h45"), (mf2, "h107", "h1"), (mf2, "h115", "h15")):
    _bt = s15.attach("8볼트", np.eye(3), {"p1": (_pl, _ph)}, joinOrder=3)
    s15.place_rest("너트", _Rn, "h1", f315u, _fh, (0, -1, 0), via=(_bt, "p1"), dir=[0, -1, 0], recv=True, joinOrder=4)
s15.cam = (-0.04, 0.63, False, [[-135.0, 0.0, 0.0], [100.0, 0.0, 0.0], [0.0, 0.0, 190.0], [0.0, 45.0, -45.0]], None, None); s15.camSrc = "fit"

# ── 16 ── 교재 26쪽 16번(+Z 쪽 위에서 뒤를 본 그림): 39브라켓 2개의 3구 날개(나사산 있음)를 둘째 메인프레임 윗면 1열/12열의 z=+5·-5 줄(3줄 촘촘한 줄의 첫·셋째)에 대고 9구 면은 바깥 가장자리에서 위로.
#   5볼트 4개는 판 아래에서(너트 없음). 근거: 책 16 분홍 링 = 1열 (126,311)·(124,330)px, 12열 (370,311)·(373,330)px — 촘촘한 줄 y311·320·329 의 첫·셋째.
s16 = A.steps[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 39브라켓 2개를 두 번째 메인프레임 양옆에 대요. 3구 날개를 판 위에 놓고 5볼트 4개를 판 아래에서 조여요."
_w39 = (partlib.get("39브라켓")["holes"][0]["len"] + mf2.hole("h40")["len"]) / 2
_br16 = []
for _R, _pairs in ((cols(-Y3, X3, Z3), (("h10", "h40"), ("h12", "h66"))), (cols(-Y3, -X3, -Z3), (("h10", "h78"), ("h12", "h52")))):
    _br = s16.place_next("39브라켓", _R, _pairs[0][0], mf2, _pairs[0][1], offset=(0.0, _w39, 0.0), dir=[0.0, 1.0, 0.0], joinOrder=1)
    _br16.append(_br)
    for _bh39, _ph in _pairs: s16.attach("5볼트", np.diag([1.0, -1.0, -1.0]), {"p1": (mf2, _ph)}, joinOrder=2)
s16.cam = (0.0, 0.62, False, [[-135.0, 0.0, 0.0], [100.0, 0.0, 0.0], [0.0, 0.0, 190.0], [0.0, 45.0, -45.0]], None, None); s16.camSrc = "fit"

# ── 17 ── 교재 26쪽 17번(+X +Z 쪽 위에서 본 그림): 315프레임 2개를 39브라켓 9구 면 바깥에 세워 옆벽(긴 쪽 Z, 3줄 위아래). 315 가운데 줄 7·9열 ↔ 브라켓 9구 면 가운데 줄 양끝(h4·h6).
#   8볼트 4개는 315 바깥에서, 너트 4개는 브라켓 안쪽(39브라켓 9구 면은 나사산 없음). 근거: 책 17 분홍 링 = 315 가운데 칸막이(8열) 양옆 가운데 줄, 브라켓 9구 면 가운데 줄 양끝.
s17 = A.steps[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 315프레임 2개를 39브라켓 바깥에 세워 옆벽을 만들어요. 8볼트 4개를 바깥에서 끼우고 안쪽에서 너트로 조여요."
_w315 = (_br16[0].hole("h4")["len"] + partlib.get("315프레임")["holes"][0]["len"]) / 2
for _br, _sg, _R315, _Rb, _Rnu, _pairs in (
        (_br16[0], -1.0, cols(Z3, -X3, -Y3), cols(Y3, -X3, Z3), cols(-Y3, X3, Z3), (("h24", "h4"), ("h22", "h6"))),
        (_br16[1], 1.0, cols(-Z3, X3, -Y3), cols(-Y3, X3, Z3), cols(Y3, -X3, Z3), (("h24", "h4"), ("h22", "h6")))):
    _w = s17.place_next("315프레임", _R315, _pairs[0][0], _br, _pairs[0][1], offset=(_sg * _w315, 0.0, 0.0), dir=[_sg, 0.0, 0.0], joinOrder=1)
    for _fh, _bh39 in _pairs:
        _bt = s17.attach("8볼트", _Rb, {"p1": (_w, _fh)}, joinOrder=2)
        _t = np.array((-_sg, 0.0, 0.0)); _h = _br.hole(_bh39)   # 9구 면 안쪽 = 구멍 가운데 + 날개 두께/2 (place_rest 는 3구 날개 끝에 얹혀 8mm 뜬다)
        s17.place_hang("너트", _Rnu, "h1", _bt, "p1", float(np.dot(_h["pos"], _t)) + _h["len"] / 2, _t, dir=[-_sg, 0.0, 0.0], recv=True, joinOrder=3)
s17.cam = (1.19, 0.87, False, [[-135.0, 0.0, 0.0], [100.0, 0.0, 0.0], [0.0, 0.0, 190.0], [0.0, 45.0, -45.0]], None, None); s17.camSrc = "fit"

# ── 18 ── 교재 26쪽 18번(+Z 쪽 위에서 뒤를 본 그림): 10서포트 2개를 둘째 메인프레임 +Z 끝 줄의 3·10열(h3·h11)에 위로 세우고 아래에서 너트.
#   근거: 책 18 분홍 링 = 열 번호 3·10 (154,378)·(333,378)px, 맨 끝 줄(열 번호 글자 바로 위).
s18 = A.steps[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] 두 번째 메인프레임 뒤쪽 끝 줄 3번·10번 구멍에 10서포트를 세우고 아래에서 너트로 조여요."
for _h in ("h3", "h11"):
    _s10 = s18.attach("10서포트", np.eye(3), {"p1": (mf2, _h)}, joinOrder=1)
    s18.place_rest("너트", _Rn, "h1", mf2, _h, (0, -1, 0), via=(_s10, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)
s18.cam = (0.04, 0.67, False, [[-135.0, 0.0, 0.0], [100.0, 0.0, 0.0], [0.0, 0.0, 190.0], [0.0, 45.0, -45.0]], None, None); s18.camSrc = "fit"

# ── 19 ── 교재 27쪽 19번(+Z 쪽 위에서 뒤를 본 그림): 창고 3 짐칸 전체를 -Z 쪽에서 앞부분으로 밀어 뒤쪽 10서포트 2개(18번)를 111프레임 두 끝 구멍(h1) 밑에 대고 5볼트 2개를 위에서 111 을 지나 서포트 암나사에 조인다.
#   근거: 책 19 분홍 링 = 111 두 끝 구멍과 서포트 윗면. 111 끝 간격 70.8mm(45도)·서포트 간격 70mm(±0.4mm). 111 두 장은 링크볼트에서 겹쳐 끝 높이가 2mm 다르다 — 아래쪽(-X 끝) 면에 맞추고 +X 111 은 끝을 기울여 내려 서포트에 닿게 한다(아래 move_made).
s19 = A.steps[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 짐칸의 10서포트 2개를 111프레임 끝 구멍 밑에 대고 5볼트 2개를 위에서 끼워 조여요."
_s18 = [p for p in s18.parts if p.n == "10서포트"]   # 순서: h3(-X), h11(+X)
_top = lambda s: s.hole("h1")["pos"] + np.array((0.0, s.hole("h1")["len"] / 2, 0.0))
_tips = [link_r.hole("h1"), link_l.hole("h1")]   # -X 끝, +X 끝
_mid = (_tips[0]["pos"] + _tips[1]["pos"]) / 2 - (_top(_s18[0]) + _top(_s18[1])) / 2
_mv = np.array((_mid[0], _tips[0]["pos"][1] - _tips[0]["len"] / 2 - _top(_s18[0])[1], _mid[2]))
_marks = {id(p): [[float(v) for v in _top(p) + _mv]] for p in _s18}
s19.move_made(Group("짐칸 묶음", [p for _st in A.steps[10:18] for p in _st.parts]), np.eye(3), pivot=(0, 0, 0), shift=tuple(float(v) for v in _mv),
              dir=[0, 0, -1], hover=hovercheck.HOVER, group="짐칸", marks=_marks, recv=_s18)
# +X 111(link_l)은 링크볼트에서 겹친 만큼 끝이 높다 — 헐거운 링크볼트라 끝이 내려가 서포트에 닿는다. 회전축 = link_r 과 겹친 네모의 끝 쪽 가장자리(link_l 아랫면), 각도는 구멍 좌표에서 계산
_h1, _h11 = link_l.hole("h1"), link_l.hole("h11")
_u = (_h1["pos"] - _h11["pos"]) * np.array((1.0, 0.0, 1.0)); _len = np.linalg.norm(_u); _u /= _len
_half = sorted(partlib.get("111프레임")["size"])[1] / 2   # 프레임 폭의 절반
_hinge = _h11["pos"] + _u * _half - np.array((0.0, _h11["len"] / 2, 0.0))
_a = np.arcsin((_h1["pos"][1] - _tips[0]["pos"][1]) / (_len - _half))
_k = np.cross(Y3, _u); _K = np.array([[0.0, -_k[2], _k[1]], [_k[2], 0.0, -_k[0]], [-_k[1], _k[0], 0.0]])
_Rt = np.eye(3) + np.sin(_a) * _K + (1 - np.cos(_a)) * _K @ _K
s19.move_made(Group("+X 111프레임", [link_l]), _Rt, pivot=tuple(float(v) for v in _hinge), dir=[0, -1, 0], hover=0.01, noGuide=True)
for _f111end, _Rb19 in ((link_r, np.eye(3)), (link_l, _Rt)): s19.attach("5볼트", _Rb19, {"p1": (_f111end, "h1")}, joinOrder=2)
s19.cam = (-0.03, 0.31, False, [[-115.0, 0.0, 0.0], [115.0, 0.0, 0.0], [0.0, 0.0, -140.0], [0.0, 0.0, 75.0]], None, None); s19.camSrc = "fit"

# ── 20 ── 교재 27쪽 20번(+Z 앞 위에서 본 그림): 건전지 케이스를 앞부분 앞면에 대고 5볼트 4개를 케이스 양옆 날개의 위에서 3·5번째 구멍(작은 그림)으로 끼워 8번 윗판의 22브라켓 앞 날개 구멍(나사산, 너트 없음)에 조인다. 선(part +z)은 위.
#   근거: 책 20 왼쪽 그림 분홍 링 = 위 흰 브라켓 날개 2곳씩(315 프레임 바로 아래, 세로 10mm = 8번 브라켓 h3·h4) + 케이스 날개 2곳씩. 1번 브라켓에는 앞을 보는 구멍이 없다.
s20 = A.steps[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] 건전지 케이스를 선이 위로 가게 앞에 대고 5볼트 4개를 날개 구멍(위에서 3·5번째)으로 끼워 22브라켓에 조여요."
_br8 = [p for p in s8.parts if p.n == "22브라켓"]   # 순서: +X, -X
_Rcase = cols(-X3, Z3, Y3)   # local +y(글자·나사 면) = 앞(+Z), local +z(선) = 위, 날개(-y) = 브라켓 쪽
_case = s20.place_next("건전지 케이스", _Rcase, "h3", _br8[0], "h3", offset=(0.0, 0.0, (_br8[0].hole("h3")["len"] + partlib.get("건전지 케이스")["holes"][2]["len"]) / 2), dir=[0.0, 0.0, 1.0], joinOrder=1)
for _h in ("h3", "h5", "h16", "h18"): s20.attach("5볼트", cols(X3, Z3, -Y3), {"p1": (_case, _h)}, joinOrder=2)
s20.cam = (-0.05, 1.18, False, None, None, None); s20.camSrc = "fit"

# ── 21 ── 교재 27쪽 21번(+Z +X 쪽 위에서 뒤를 본 그림 / 오른쪽 = 결합 후 앞): 메인보드1 을 10서포트 4개(7번 115프레임 1·15번 2개 + 8번 윗판 315 A열 2개) 위에 올리고 5볼트 4개를 모서리 구멍에 조인다.
#   방향: 노란 버튼 = 짐칸(-Z), 핀 헤더 = 건전지(+Z) — 책 21 오른쪽·22 그림. 보드 로컬 +z = 버튼 쪽이므로 y 축 180도.
s21 = A.steps[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 21] 메인보드를 10서포트 4개 위에 올리고(핀 단자가 건전지 쪽, 노란 버튼이 짐칸 쪽) 5볼트 4개를 모서리 구멍에 끼워 조여요."
_s7 = [p for p in s7.parts if p.n == "10서포트"]   # 순서: h1(+X), h15(-X)
Rmb = cols(-X3, Y3, -Z3)
mb = s21.place_next("메인보드1", Rmb, "h1", _s7[0], "h1", offset=(0.0, (_s7[0].hole("h1")["len"] + partlib.get("메인보드1")["holes"][0]["len"]) / 2, 0.0), dir=[0.0, 1.0, 0.0], joinOrder=1)
for _h in ("h1", "h13", "h14", "h26"): s21.attach("5볼트", np.eye(3), {"p1": (mb, _h)}, joinOrder=2)
s21.cam = (0.64, 0.79, False, [[-170.0, 0.0, 130.0], [110.0, 0.0, -130.0], [0.0, 90.0, 0.0]], None, None); s21.camSrc = "fit"

# ── 22 ── 교재 28쪽 22번(위에서 본 그림, 그림 위 = +Z, 그림 왼쪽 = +X): 선 연결(새 부품 없음). 긴 중간 선은 그리지 않고 양 끝 잭 + 짧은 선.
#   메인보드 로컬 x=-21.5(=세계 +X) = L(빨강 띠) = 왼쪽 모터, x=+21.5 = R(파랑 띠) = 오른쪽 모터, 검정 선 아래(버튼 쪽 = -Z). 전원(BAT) = 버튼 쪽 옆면 → 건전지 케이스 앞면.
s22 = A.steps[21]   # noPart 뼈대 그대로
s22.note = "[교재 22] 전원 케이블을 연결하고, 왼쪽·오른쪽 DC모터 케이블을 메인보드의 같은 쪽 커넥터에 검정 선이 아래로 오게 꽂아요."
def _smooth(P, n=7):
    P = [np.array(a, float) for a in P]; Q = [P[0]] + P + [P[-1]]; out = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]
_band = lambda P, r, c: {"pts": [[round(float(v), 2) for v in q] for q in P], "closed": False, "r": r, "color": c}
_mbw = lambda x, y, z: mb.p + Rmb @ np.array([x, y, z], float)
cables = []
_BLK, _WHT = 0x111214, 0xffffff                                   # 메타 DC모터선 = 검정·흰색 2선 + 2핀
for _mo, _lx, _col in ((moL, -21.5, 0xef4444), (moR, 21.5, 0x38a3ff)):   # 왼쪽 모터 = L(빨강), 오른쪽 = R(파랑)
    _sg = np.sign(_lx)                                               # 보드 바깥쪽(로컬 x)
    _out = _mo.R @ np.array([1.0, 0, 0])                             # 선이 모터에서 나가는 쪽(앞)
    _ends = [_mo.p + _mo.R @ np.array([31.0, -15.5, o]) for o in (1.44, -1.44)]
    _ends.sort(key=lambda q: q[1])                                   # [아래, 위] — 검정 선이 아래
    for _dz, _e, _wc in ((1.3, _ends[0], _BLK), (-1.3, _ends[1], _WHT)):   # 보드 쪽: 검정 = 로컬 +z(버튼 쪽)
        _z = -7.5 + _dz
        _w = [_mbw(_lx, 9, _z), _mbw(_lx, 13, _z), _mbw(_lx + _sg * 4, 15, _z - 6), _mbw(_lx + _sg * 7, 14, _z - 16)]
        cables += [_band([_mbw(_lx, 4, _z), _w[0]], 1.2, 0x161616), _band(_smooth(_w), 0.9, _wc), _band([_e, _e + _out * 16], 0.9, _wc)]
    cables.append(_band([_mbw(_lx, 8.2, -9.6), _mbw(_lx, 8.2, -5.4)], 1.5, _col))   # 색 띠(보드 쪽): 2핀 줄(로컬 z)만
    _c = _mo.p + _mo.R @ np.array([31.0, -15.5, 0]) + _out * 8
    _zv = _mo.R @ np.array([0, 0, 1.0])
    cables.append(_band([_c - _zv * 2.2, _c + _zv * 2.2], 1.5, _col))   # 색 띠(모터 쪽)
_j = _mbw(-16.5, 1.5, 35.5)                                        # 전원 단자(버튼 쪽 옆면)
cables += [_band([_j, _mbw(-16.5, 1.5, 40.5)], 2.2, 0x111111),
           _band(_smooth([_mbw(-16.5, 1.5, 40.5), _mbw(-16.0, 4, 45), _mbw(-12, 9, 46.5), _mbw(-6, 12, 45)]), 1.4, 0x111111)]
_cj = _case.p + _case.R @ np.array([0.0, 6.5, 25.0])               # 케이스 앞면의 선 구멍(위쪽 둥근 자리)
_cf = _case.R @ np.array([0.0, 1.0, 0.0])                          # 케이스 앞면이 보는 쪽(+Z)
cables += [_band([_cj, _cj + _cf * 5], 2.2, 0x111111),
           _band(_smooth([_cj + _cf * 5, _cj + _cf * 9 + (0, 4, 0), _cj + _cf * 8 + (0, 12, 0), _cj + _cf * 2 + (0, 18, 0)]), 1.4, 0x111111)]
s22.kw["bands"] = cables; s22.kw["madeNoPart"] = True
s22.kw["bookMark"] = {"type": "caution", "label": "모터선 왼쪽 L(빨강) · 오른쪽 R(파랑) · 검정 선 아래"}
s22.cam = (-3.08, 0.01, False, None, None, None); s22.camSrc = "fit"
# 완성: 케이블 + 리모컨 모드 1번 칸 불(메타 보드 좌표 — cable3_meta.mode_mark 는 큐보 좌표라 쓰지 않는다)
A.meta["finalBands"] = cables + [_band([_mbw(-15.5 - 1.6, 6.3, -15.5), _mbw(-15.5 + 1.6, 6.3, -15.5)], 1.45, 0x29a9e0)]
A.meta["finalSlot"] = 0

# 창고 정리(책 2~22번 그림): 창고 1 =앞부분(1~7·9·10·19~22), 2 = 윗판(8), 3 = 짐칸(11·12·14~18), 4 = 뒷바퀴(13)
_HIDE = {8: list(range(1, 8)), 11: list(range(1, 11)), 12: list(range(1, 11)), 13: list(range(1, 13)), 14: list(range(1, 11)), 15: list(range(1, 11)), 16: list(range(1, 11)), 17: list(range(1, 11)), 18: list(range(1, 11))}
_SHOW = {9: [8], 14: [13], 19: list(range(11, 19))}   # 9: 윗판을 앞부분에, 14: 바퀴를 짐칸에, 19: 짐칸을 앞부분에 합친다
for _n, _js in _HIDE.items(): A.steps[_n - 1].kw["hideMade"] = {str(_j): "창고 %d" % _SLOT[_j] for _j in _js}
for _n, _js in _SHOW.items(): A.steps[_n - 1].kw["showMade"] = _js
import stepchecks_meta; stepchecks_meta.apply(A, "met13")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.meta.setdefault("lift", {}); A.meta["lift"][str(len(A.steps) + 1)] = A.meta["lift"].get(str(len(A.steps)), 0.0)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met13_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met13_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
