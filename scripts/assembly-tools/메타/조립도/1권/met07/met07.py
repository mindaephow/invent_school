# 메타 1권 전투로봇 파이터(교재 87~92쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 19개 종류):
#   메인프레임 1
#   22브라켓 4
#   5볼트 24
#   315프레임 2
#   39브라켓 2
#   115프레임 4
#   23브라켓 6
#   8볼트 28
#   너트 30
#   20서포트 4
#   DC모터 2
#   111프레임 2
#   10서포트 4
#   모터 혼 2
#   데코바퀴 2
#   작은바퀴 2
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

A = Asm("met-1-met07", "전투로봇 파이터", "교재 87~92쪽 · 전투로봇 파이터 (1~16단계)", camera={"target": [0, 80, 0], "radius": 420, "theta": -0.46, "phi": 1.10},
        listNote="리모컨은 조립하지 않는 부품이에요. ", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met07_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met07_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 87, 2: 87, 3: 87, 4: 88, 5: 88, 6: 88, 7: 89, 8: 89, 9: 89, 10: 90, 11: 90, 12: 90, 13: 91, 14: 91, 15: 91, 16: 92}
_USED = {1: '메인프레임 1, 22브라켓 4, 5볼트 8', 2: '315프레임 2, 39브라켓 2, 5볼트 4', 3: '5볼트 4', 4: '115프레임 2, 23브라켓 2, 8볼트 4, 너트 4', 5: '5볼트 4', 6: '20서포트 4, 너트 4', 7: '23브라켓 4, 8볼트 8, 너트 8', 8: 'DC모터 1, 8볼트 2, 너트 2', 9: 'DC모터 1, 8볼트 2, 너트 2', 10: '111프레임 1, 10서포트 1, 너트 1', 11: '115프레임 1, 모터 혼 1, 10서포트 1, 8볼트 1, 너트 2', 12: '8볼트 2, 너트 2', 13: '데코바퀴 2, 작은바퀴 2, 5볼트 4, 111프레임 1, 115프레임 1, 모터 혼 1, 10서포트 2, 8볼트 3, 너트 5', 14: '8볼트 2', 15: '건전지 케이스 1, 메인보드1 1, 8볼트 4', 16: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 2, 3: 1, 4: 3, 5: 1, 6: 1, 7: 1, 8: 1, 9: 1, 10: 4, 11: 4, 12: 4, 13: 4, 14: 1, 15: 1, 16: 1}
_HIST = {2: '새 묶음(다리)이라 창고 2에서 시작해요', 3: '창고 2의 다리를 창고 1 몸체에 합쳐요', 4: '새 묶음(다리)이라 창고 3에서 시작해요', 5: '창고 3의 다리를 창고 1에 합쳐요', 10: '새 묶음(바퀴 막대)이라 창고 4에서 시작해요', 14: '창고 4의 바퀴 2묶음을 창고 1에 합쳐요'}
for _n in range(1, 17):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# ── 04 창고 정리: 책 그림에서 읽은 숨김·합침(안 만든 번호까지) ──
for _k, _ms in ((2, [1]), (4, [1, 2, 3]), (10, range(1, 10)), (11, range(1, 10)), (12, range(1, 10)), (13, range(1, 10))):
    A.steps[_k - 1].kw["hideMade"] = {str(_m): "%d번(다른 창고)" % _m for _m in _ms}
for _k, _ms in ((3, [2]), (5, [4]), (14, [10, 11, 12, 13])): A.steps[_k - 1].kw["showMade"] = _ms

# ── 1 ── 교재 89쪽 1번: 메인프레임(금색 면 위) 위에 22브라켓 4개, 5볼트 8개는 판 아래에서 판 구멍을 지나 브라켓 나사 구멍으로(너트 없음, 오른쪽 완료 그림의 브라켓 위 은색은 나사 끝).
#   링: 앞(A 가장자리, +Z) = 4·9번 칸 A·B / 뒤(H 가장자리, -Z) = 1·12번 칸 G·H. 1번 칸이 +X. 세운 날개는 긴 가장자리 바깥쪽에서 위로.
s1 = A.steps[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 메인프레임 위에 22브라켓 4개를 올리고, 아래에서 5볼트 8개를 조여요(브라켓 구멍에 나사산이 있어 너트는 쓰지 않아요)."
base = s1.place("메인프레임", np.diag([-1.0, 1.0, -1.0]), (0, 1, 0))   # A 글자 가장자리가 +Z(앞)
_UPB = np.diag([1.0, -1.0, -1.0])   # 볼트 돌기가 위를 보게(머리는 판 아래)
_RBm = np.array([[0.0, 0, 1], [0, 1, 0], [-1, 0, 0]])   # 브라켓 세운 날개(로컬 +x)가 -Z
_RBp = np.array([[0.0, 0, -1], [0, 1, 0], [1, 0, 0]])   # 세운 날개가 +Z
# 재생 = 손 조립 순서: 브라켓이 먼저 판에 앉고(joinOrder 1) 볼트가 아래에서 나중에 들어간다(2)
for _R, _h1, _h2 in ((_RBp, "h114", "h101"), (_RBp, "h108", "h95"), (_RBm, "h1", "h14"), (_RBm, "h13", "h26")):   # (바깥 구멍, 안쪽 구멍)
    _b1 = s1.attach("5볼트", _UPB, {"p1": (base, _h1)}, joinOrder=2)
    _b2 = s1.attach("5볼트", _UPB, {"p1": (base, _h2)}, joinOrder=2)
    s1.recv("22브라켓", _R, {"h1": (_b1, "p1"), "h2": (_b2, "p1")}, dir=[0, 1, 0], against=(base, _h1), holeThick=True, joinOrder=1)
s1.cam = (0.86, 0.80, False, None, None, None); s1.camSrc = "fit"

# ── 2 ── 교재 87쪽 2번(창고 2): 315프레임 2개(칸 1~15·줄 A~C)의 15번 칸 A·C 구멍에 39브라켓을 5볼트 2개씩. 머리는 프레임 위(프레임→브라켓 나사산 구멍), 너트 없음.
#   링: 15번 칸 A·C. 브라켓 3구 날개(h10~h12)는 프레임 밑, 9구 면은 프레임 끝에서 위로. 책 위 칸 = 뒤(-Z), 아래 칸 = 앞(+Z), 1번 칸 -X, A줄 -Z.
s2 = A.steps[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 315프레임 15번 칸 A·C 구멍에 39브라켓을 달아요. 프레임 위에서 5볼트 4개를 조여요(2개 만들기). 브라켓 날개에 나사산이 있어 너트는 쓰지 않아요."
_sz315 = partlib.get("315프레임")["size"]
_gap2 = 3 * _sz315[2]   # 두 벌 사이(프레임 폭의 3배 — 책 그림 비율)
_R39 = np.array([[0.0, -1, 0], [-1, 0, 0], [0, 0, -1]])   # 9구 면이 프레임 끝(+X)에서 위로, 3구 날개가 프레임 밑
_legs = []
for _i in range(2):
    if _i == 0: _fr = s2.place("315프레임", np.eye(3), (0, _sz315[1] / 2, -_gap2 / 2))
    else: _fr = s2.place_next("315프레임", np.eye(3), "h1", _legs[0][0], "h1", offset=(0, 0, _gap2))
    _bc = s2.attach("5볼트", np.eye(3), {"p1": (_fr, "h15")}, joinOrder=2)   # C줄
    _ba = s2.attach("5볼트", np.eye(3), {"p1": (_fr, "h45")}, joinOrder=2)   # A줄
    _br = s2.recv("39브라켓", _R39, {"h10": (_ba, "p1"), "h12": (_bc, "p1")}, dir=[0, -1, 0], against=(_fr, "h15"), holeThick=True, joinOrder=1)
    _legs.append((_fr, _br, _bc, _ba))
s2.cam = (0.20, 0.67, False, None, None, None); s2.camSrc = "fit"

# ── 3 ── 교재 87쪽 3번: 몸체를 뒤집어(Z축 180°, A 가장자리 +Z 유지) 22브라켓 팔이 아래로. 책은 H 가장자리(-Z) 쪽에서 본 그림이고, 다리 2개는 그쪽 모서리 브라켓(1·12번 칸)에.
#   다리 = 1번 칸이 위, 9구 면(발)이 -Z. 바깥 줄(+X 다리는 C줄, -X 다리는 A줄) 1·3번 칸 ↔ 브라켓 팔 구멍 h3(위)·h4(아래). 5볼트 4개는 다리 바깥(-Z)에서.
s3 = A.steps[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 몸체를 뒤집어 놓고, 2번에서 만든 다리 2개를 22브라켓 2개에 5볼트 4개로 달아요. 볼트 머리는 다리 바깥쪽이에요."
_RF = np.diag([-1.0, -1.0, 1.0])
_RL = np.array([[0.0, 0, 1], [-1, 0, 0], [0, -1, 0]])   # 프레임 1번 칸 위, 윗면 -Z, C줄 +X
_back = sorted([q for q in s1.parts if q.n == "22브라켓" and q.p[2] < 0], key=lambda q: q.p[0])   # 뒤집기 전 x 작은 것 = 뒤집으면 +X
_plan = []
for _br, _leg, _h1, _h3, _nm in zip(_back, _legs, ("h1", "h31"), ("h3", "h33"), ("왼쪽 다리", "오른쪽 다리")):
    _fr = _leg[0]; _hb = _br.hole("h3")
    _tgt = _RF @ _hb["pos"] + np.array([0, 0, -(_hb["len"] + _fr.hole(_h1)["len"]) / 2])   # 다리 뒷면이 브라켓 팔 바깥면에 닿는 자리
    _plan.append((_leg, _h1, _h3, _nm, _tgt - _fr.hole(_h1)["pos"], _fr.hole(_h1)["pos"].copy()))
_low = min(float((_RL @ (q.p - p0) + p0 + sh)[1] - np.abs((_RL @ q.R)[1]) @ (np.array(q.conn["size"], float) / 2)) for _leg, _h1, _h3, _nm, sh, p0 in _plan for q in _leg)
_up = np.array([0.0, -_low, 0.0])   # 다리 발이 바닥(y=0)에 오게 전체를 올린다
s3.move_made(Group("몸체", list(s1.parts)), _RF, pivot=(0, 0, 0), shift=tuple(float(v) for v in _up), hover=0.01, group="몸체", noGuide=True)
for _leg, _h1, _h3, _nm, _sh, _p0 in _plan:
    s3.move_made(Group(_nm, list(_leg)), _RL, pivot=_p0, shift=tuple(float(v) for v in (_sh + _up)), dir=[0, 0, -1], group=_nm, marks="auto", recv=(_leg[0],))
for _leg, _h1, _h3, _nm, _sh, _p0 in _plan:
    for _h in (_h1, _h3): s3.attach("5볼트", _RL, {"p1": (_leg[0], _h)}, dir=[0, 0, -1], joinOrder=2)
s3.cam = (3.00, 1.08, False, None, None, None); s3.camSrc = "fit"

# ── 4 ── 교재 88쪽 4번(창고 3): 115프레임 2개(1줄 15칸)의 13·15번 칸에 23브라켓을 8볼트 2개(위→아래)로, 너트는 브라켓 밑. 2벌.
#   링: 13·15번 칸. 브라켓 2구 팔(h1·h2)은 프레임 밑, 3구 날개는 15번 끝에서 위로. 1번 칸 -X. 책 위 프레임 = 뒤(-Z), 아래 = 앞(+Z).
s4 = A.steps[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 115프레임 13·15번 칸에 23브라켓을 달아요. 위에서 8볼트를 넣고 브라켓 밑에서 너트로 조여요(2개 만들기)."
_sz115 = partlib.get("115프레임")["size"]
_gap4 = 5 * _sz115[2]   # 두 벌 사이(프레임 폭의 5배 — 책 그림 비율)
_NUTUP = np.diag([1.0, -1.0, -1.0])   # 너트 넓은 면(-y)이 위(브라켓 쪽)
_legs4 = []
_y4 = partlib.get("8볼트")["pegs"][0]["len"] - _sz115[1] / 2   # 프레임 가운데 높이: 8볼트 끝이 바닥(y=0)에 오게
for _i in range(2):
    if _i == 0: _fr = s4.place("115프레임", np.eye(3), (0, _y4, -_gap4 / 2))
    else: _fr = s4.place_next("115프레임", np.eye(3), "h1", _legs4[0][0], "h1", offset=(0, 0, _gap4))
    _b13 = s4.attach("8볼트", np.eye(3), {"p1": (_fr, "h13")}, joinOrder=2)
    _b15 = s4.attach("8볼트", np.eye(3), {"p1": (_fr, "h15")}, joinOrder=2)
    _br = s4.recv("23브라켓", np.eye(3), {"h1": (_b15, "p1"), "h2": (_b13, "p1")}, dir=[0, -1, 0], against=(_fr, "h15"), holeThick=True, joinOrder=1)
    _n13 = s4.recv("너트", _NUTUP, {"h1": (_b13, "p1")}, joinOrder=3)
    _n15 = s4.recv("너트", _NUTUP, {"h1": (_b15, "p1")}, joinOrder=3)
    _legs4.append((_fr, _br, _b13, _b15, _n13, _n15))
s4.cam = (0.01, 0.75, False, None, None, None); s4.camSrc = "fit"

# ── 5 ── 교재 88쪽 5번: 4번 다리 2개(창고 3)를 세워 A 가장자리(+Z) 22브라켓 팔(4·9번 칸)에 앞에서 5볼트 4개. 3번과 같은 방식.
#   다리 = 1번 칸이 위(15번 끝의 23브라켓 발이 아래), 8볼트 머리(4번의 +Y 면)가 +Z(책 앞), 발(3구 날개)은 +Z 로 나감. 115프레임 1·3번 칸(h1·h3) ↔ 브라켓 팔 h3·h4.
s5 = A.steps[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 4번에서 만든 다리 2개를 세워 22브라켓 팔에 달아요. 앞에서 5볼트 4개를 조여요. 볼트 머리는 다리 바깥쪽이에요."
_RL5 = np.array([[0.0, 0, -1], [-1, 0, 0], [0, 1, 0]])   # 프레임 1번 칸 위, 볼트 머리 면 +Z
_front = sorted([q for q in s1.parts if q.n == "22브라켓" and q.p[2] > 0], key=lambda q: q.p[0])   # x 작은 것 = 왼쪽
_plan5 = []
for _br, _leg, _nm in zip(_front, _legs4, ("왼쪽 앞다리", "오른쪽 앞다리")):
    _fr = _leg[0]; _hb = _br.hole("h3")
    _tgt = _hb["pos"] + np.array([0, 0, (_hb["len"] + _fr.hole("h1")["len"]) / 2])   # 다리 뒷면이 브라켓 팔 바깥면에 닿는 자리
    _p0 = _fr.hole("h1")["pos"].copy()
    _plan5.append((_leg, _nm, _tgt - _p0, _p0))
for _leg, _nm, _sh, _p0 in _plan5:
    s5.move_made(Group(_nm, list(_leg)), _RL5, pivot=_p0, shift=tuple(float(v) for v in _sh), dir=[0, 0, 1], group=_nm, marks="auto", recv=(_leg[0],))
for _leg, _nm, _sh, _p0 in _plan5:
    for _h in ("h1", "h3"): s5.attach("5볼트", _RL5, {"p1": (_leg[0], _h)}, dir=[0, 0, 1], joinOrder=2)
s5.cam = (0.00, 0.93, False, None, None, None); s5.camSrc = "fit"

# ── 6 ── 교재 88쪽 6번: 메인프레임 윗면에 20서포트 4개(수나사 아래)를 꽂고 판 밑에서 너트 4개. 링: 1번 칸 쪽(-X)·12번 칸 쪽(+X) × 뒤(z=-25)·앞(z=+35).
#   앞뒤는 대칭이 아니다(책 링을 판 위 볼트 8개 기준 평면 변환으로 센 값, 평균 0.6px).
s6 = A.steps[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 메인프레임 윗면에 20서포트 4개를 꽂고 판 밑에서 너트 4개로 조여요."
_sps = [(_h, s6.attach("20서포트", np.eye(3), {"p1": (base, _h)}, joinOrder=1)) for _h in ("h16", "h24", "h107", "h115")]
for _h, _sp in _sps:
    s6.place_rest("너트", np.diag([1.0, -1.0, -1.0]), "h1", base, _h, toward=(0, -1, 0), via=(_sp, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)
s6.cam = (-0.68, 1.02, False, None, None, None); s6.camSrc = "fit"

# ── 7 ── 교재 89쪽 7번: 메인프레임 네 귀퉁이 밑에 23브라켓 4개. 2구 면이 판 밑, 3구 날개는 판의 좌우 끝(±X) 바깥에서 아래로. 8볼트는 위에서, 너트는 브라켓 밑.
#   링: 좌우 끝 2칸(x=±45·±55). 뒷줄 z=-15(h27·h28·h38·h39), 앞줄 z=+35(h105·h106·h116·h117). 앞뒤 비대칭 — 링 8개를 z=-15 로 카메라를 풀면 12점 평균 1.06px(-25 는 4.7px).
s7 = A.steps[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 메인프레임 네 귀퉁이 밑에 23브라켓을 대고, 위에서 8볼트를 넣어 브라켓 밑에서 너트로 조여요."
_t23 = [h for h in partlib.get("23브라켓")["holes"] if h["id"] == "h1"][0]["len"]   # 2구 면 두께
_R23R = np.diag([1.0, -1.0, -1.0])    # 2구 면이 위(판 밑), 3구 날개가 +X 끝에서 아래로
_R23L = np.diag([-1.0, -1.0, 1.0])    # 같은 모양, 날개가 -X 끝
for _R, _out, _inn, _dx in ((_R23L, "h27", "h28", -1), (_R23R, "h39", "h38", 1), (_R23L, "h105", "h106", -1), (_R23R, "h117", "h116", 1)):   # (날개, 바깥 구멍, 안쪽 구멍) — 브라켓 h1 은 어느 쪽이든 바깥 구멍
    s7.place_next("23브라켓", _R, "h1", base, _out, offset=(0, -(base.hole(_out)["len"] + _t23) / 2, 0), dir=[_dx, 0, 0], joinOrder=1)
    for _h in (_out, _inn):
        _b = s7.attach("8볼트", np.eye(3), {"p1": (base, _h)}, joinOrder=2)
        s7.recv("너트", _NUTUP, {"h1": (_b, "p1")}, joinOrder=3)
s7.cam = (0.02, 0.72, False, None, None, None); s7.camSrc = "fit"

# ── 8·9 ── 교재 89쪽 8·9번: 7번 23브라켓 3구 날개(±X 끝) 바깥면에 DC모터 플랜지를 대고, 바깥에서 8볼트 2(머리 = 플랜지 바깥면), 날개 안쪽에서 너트 2.
#   링: 플랜지 아랫줄 구멍 ↔ 날개 끝 구멍(h5). 육각 축 바깥(8번 +X, 9번 -X), 전선·축 치우친 쪽 -Z(뒤). 모터 로컬: 긴 축 +x(전선·축 치우침), 육각 축 +y, 플랜지 구멍 로컬 z=±5.
_R_m8 = np.array([[0.0, 1, 0], [0, 0, -1], [-1, 0, 0]])   # 로컬 x → -Z, y → +X, z → -Y (아랫줄 = 로컬 z +5 = h2·h4)
_R_m9 = np.diag([-1.0, -1.0, 1.0]) @ _R_m8                # 8번을 Z축 180°: x → -Z, y → -X, z → +Y (아랫줄 = 로컬 z -5 = h3·h5, 라벨이 뒤집혀 보임)
_earM = partlib.get("DC모터")["holes"][1]["len"]          # 플랜지 두께(h2)
for _n, _sx, _Rm, _hb_, _hf in ((8, 1, _R_m8, "h4", "h2"), (9, -1, _R_m9, "h5", "h3")):   # (번호, ±X, 자세, 뒤 브라켓에 맞는 모터 구멍, 앞 브라켓 구멍)
    _s = A.steps[_n - 1]; _s.kw.pop("noPart", None)
    _s.note = "[교재 %d] DC모터의 육각 축이 바깥을 보고 전선이 뒤쪽(H줄 쪽)으로 가게 해서, 양쪽 귀의 아랫구멍을 %s 끝 23브라켓 날개의 끝 구멍에 대고 바깥에서 8볼트를 넣어 안쪽에서 너트로 조여요. DC모터 방향에 주의해요." % (_n, "한쪽" if _n == 8 else "반대쪽")
    _br = sorted((q for q in s7.parts if q.n == "23브라켓" and float(q.p[0]) * _sx > 0), key=lambda q: float(q.p[2]))   # (뒤 -Z, 앞 +Z)
    _wing = _br[0].hole("h5")["len"]
    _mo = _s.place_next("DC모터", _Rm, _hb_, _br[0], "h5", offset=(_sx * (_wing + _earM) / 2, 0, 0), dir=[_sx, 0, 0], joinOrder=1)
    _Rb = np.array([[0.0, _sx, 0], [-_sx, 0, 0], [0, 0, 1]])   # 볼트 머리(+y)가 바깥
    _Rn = np.array([[0.0, -_sx, 0], [_sx, 0, 0], [0, 0, 1]])   # 너트 넓은 면(-y)이 바깥(날개 쪽)
    for _mh in (_hf, _hb_):
        _b = _s.attach("8볼트", _Rb, {"p1": (_mo, _mh)}, joinOrder=2)
        _s.recv("너트", _Rn, {"h1": (_b, "p1")}, joinOrder=3)
    _s.cam = (1.54 if _n == 8 else -1.54, 1.14 if _n == 8 else 1.21, False, None, None, None); _s.camSrc = "fit"   # mkfit3d NN_P: 8번 1.46px, 9번 1.94px

# ── 10 ── 교재 90쪽 10번(창고 4, 새 바퀴 막대): 111프레임(1번 칸 -X) 2번 칸에 10서포트를 위에서(수나사 아래), 프레임 밑에서 너트 1. 13번에서 한 벌 더(copy_to_slot).
s10 = A.steps[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 111프레임 2번 칸에 10서포트를 위에서 꽂고 프레임 밑에서 너트로 조여요."
_sz111 = partlib.get("111프레임")["size"]
_y10 = partlib.get("10서포트")["pegs"][0]["len"] - _sz111[1] / 2   # 서포트 수나사 끝이 바닥(y=0)에 오게
_fr10 = s10.place("111프레임", np.eye(3), (0, _y10, 0))
_sp10 = s10.attach("10서포트", np.eye(3), {"p1": (_fr10, "h2")}, joinOrder=1)
s10.place_rest("너트", np.diag([1.0, -1.0, -1.0]), "h1", _fr10, "h2", toward=(0, -1, 0), via=(_sp10, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)
s10.cam = (-0.01, 0.95, False, None, None, None); s10.camSrc = "fit"

# ── 11 ── 교재 90쪽 11번(창고 4, 팔 1벌): 115프레임(1번 칸 -X) 7번 칸에 위에서 8볼트 → 판 밑 모터 혼 h1(끝 구멍) → 너트. 혼(둥근 보스가 아래, 긴 축 = 프레임 긴 축)은 1번 칸 쪽에서 밀어 끼워 4~7칸 밑.
#   15번 칸에 10서포트를 위에서(수나사 아래), 밑에서 너트. 링: 7번·15번 칸. 둘째 벌은 13번에서.
#   10번 111프레임 뒤(-Z)에 따로 만든다(12번에서 111 9·11번 칸 ↔ 115 1·3번 칸이므로 x 만 맞춰 둔다).
s11 = A.steps[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 115프레임 7번 칸에 위에서 8볼트를 넣고, 밑에 모터 혼(둥근 보스가 아래)을 1번 칸 쪽에서 밀어 끼워 너트로 조여요. 15번 칸에는 위에서 10서포트를 꽂고 밑에서 너트로 조여요."
_RH = np.diag([-1.0, -1.0, 1.0])   # 혼: 보스 아래, 끝 구멍(h1)이 7번 칸·육각 쪽(h2)이 5번 칸
_hn = partlib.get("모터 혼"); _hh = next(h for h in _hn["holes"] if h["id"] == "h1")
_under = (partlib.get("115프레임")["size"][1] + _hh["len"]) / 2   # 판 두께 절반 + 혼 구멍 길이 절반 = 혼이 판 밑에 닿는 자리
_fy = _hn["size"][1] / 2 + _under - float(np.array(_hh["pos"], float)[1])   # 혼 보스 끝이 바닥(y=0)
_gap11 = 3 * partlib.get("115프레임")["size"][2]   # 12번에서 10번 묶음(원점)과 겹치지 않게 프레임 폭의 3배 뒤(-Z)
s11.kw["hideMade"] = {str(_m): "%d번(다른 창고)" % _m for _m in range(1, 11)}   # 책 11번은 팔만 그린다 — 10번 바퀴 막대는 12번에서 다시 보인다
_fr11 = s11.place("115프레임", np.eye(3), (0, _fy, -_gap11))   # 화면에 앞 부품이 없는 새 묶음의 첫 부품
_horn = s11.place_next("모터 혼", _RH, "h1", _fr11, "h7", offset=(0, -_under, 0), dir=[-1, 0, 0], joinOrder=1)
_sp11 = s11.attach("10서포트", np.eye(3), {"p1": (_fr11, "h15")}, joinOrder=1)
_b7 = s11.attach("8볼트", np.eye(3), {"p1": (_fr11, "h7")}, joinOrder=2)
s11.recv("너트", np.diag([1.0, -1.0, -1.0]), {"h1": (_b7, "p1")}, joinOrder=3)
s11.place_rest("너트", np.diag([1.0, -1.0, -1.0]), "h1", _fr11, "h15", toward=(0, -1, 0), via=(_sp11, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)
s11.cam = (0.02, 0.94, False, None, None, None); s11.camSrc = "fit"

# ── 12 ── 교재 90쪽 12번(창고 4): 10번 바퀴 막대(111프레임)를 11번 팔의 115프레임 밑에 겹친다 — 111 9·11번 칸 ↔ 115 1·3번 칸. 8볼트 2는 위에서, 너트 2는 111 밑.
#   책에 이동 화살표가 없어 noGuide, 링(9·11 ↔ 1·3)만 있다.
s12 = A.steps[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 바퀴 막대의 111프레임을 115프레임 밑에 겹쳐(111의 9·11번 칸 ↔ 115의 1·3번 칸) 위에서 8볼트를 넣고 111 밑에서 너트로 조여요."
_h111 = _fr10.hole("h9"); _h115 = _fr11.hole("h1")
_sh12 = _h115["pos"] - np.array([0, (_h115["len"] + _h111["len"]) / 2, 0]) - _h111["pos"]   # 111 윗면이 115 밑면에 닿는 자리
s12.move_made(Group("바퀴 막대", list(s10.parts)), np.eye(3), pivot=(0, 0, 0), shift=tuple(float(v) for v in _sh12), dir=[0, -1, 0], group="바퀴 막대", noGuide=True, recv=(_fr10,))
for _h in ("h1", "h3"):
    _b = s12.attach("8볼트", np.eye(3), {"p1": (_fr11, _h)}, joinOrder=2)
    s12.recv("너트", np.diag([1.0, -1.0, -1.0]), {"h1": (_b, "p1")}, joinOrder=3)
_box12 = [_fr10.hole("h1")["pos"] - np.array([partlib.get("111프레임")["size"][0], 0, 0]), _fr11.hole("h15")["pos"]]   # 왼쪽 부품 패널에 111 묶음이 가리지 않게 111 길이만큼 왼쪽 여유
s12.cam = (-0.13, 0.78, False, _box12, None, None); s12.camSrc = "fit"

# ── 13 ── 교재 91쪽 13번(창고 4): 왼쪽(111 끝) 10서포트에 데코바퀴, 오른쪽(115 끝) 10서포트에 작은바퀴 — 바깥(위)에서 5볼트 1개씩. 바퀴는 육각 홈·보스가 아래, 볼트 머리 면(작은바퀴는 작은 구멍 6 원판)이 위.
#   "※ 10~13번 한번 더 만들기" = 완성한 팔을 copy_to_slot 로 한 벌 더(책처럼 앞쪽 +Z 에 나란히).
s13 = A.steps[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 왼쪽 서포트에 데코바퀴, 오른쪽 서포트에 작은바퀴를 끼우고 바깥에서 5볼트로 조여요. 10번부터 13번까지 한 번 더 만들어요."
_b = s13.attach("5볼트", np.eye(3), {"p1": (_sp10, "h1")}, joinOrder=2)
s13.recv("데코바퀴", np.eye(3), {"h1": (_b, "p1")}, dir=[0, 1, 0], against=(_fr10, "h2"), holeThick=True, joinOrder=1)
# 작은바퀴: 서포트 윗면에 원판 밑면이 얹히고(원판 밑면 = 작은 구멍 h2 의 아래 끝), 볼트 머리는 가운데 오목 바닥에 앉는다(attach 가 _HEAD_SEAT 로 자리 계산)
_h2s = next(h for h in partlib.get("작은바퀴")["holes"] if h["id"] == "h2")
_disc = float(np.array(_h2s["pos"], float)[1]) - _h2s["len"] / 2
_sw = s13.place_next("작은바퀴", np.eye(3), "h1", _sp11, "h1", offset=(0, _sp11.hole("h1")["len"] / 2 - _disc, 0), dir=[0, 1, 0], joinOrder=1)
s13.attach("5볼트", np.eye(3), {"p1": (_sw, "h1")}, joinOrder=2)
_gap13 = 2 * partlib.get("데코바퀴")["size"][2]   # 두 팔 사이(바퀴 지름의 2배 — 책 13번 그림 비율)
_z13 = np.array([0.0, 0.0, _gap13])
s13.copy_to_slot(Group("팔 둘째 벌(바퀴 막대)", list(s10.parts)), 4, "팔 둘째 벌", 13, shift=tuple(float(v) for v in (_sh12 + _z13)))   # 10번 부품은 옮기기 전 자세(_base)로 복사되므로 12번 이동량을 더한다
s13.copy_to_slot(Group("팔 둘째 벌", list(s11.parts) + list(s12.parts) + list(s13.parts[:4])), 4, "팔 둘째 벌", 13, shift=tuple(float(v) for v in _z13))
s13.cam = (-0.04, 0.89, False, None, None, None); s13.camSrc = "fit"

# ── 14 ── 교재 92쪽 14번: 창고 4의 팔 2벌을 몸체(창고 1)에 — 모터 혼 육각 홈을 DC모터 육각 축(8번 +X, 9번 -X)에 바깥에서 끼우고 8볼트 1개씩. 바퀴 바깥, 팔은 평평(기울기 0, 책 14번 바퀴 4곳 맞춤 오차 2px), 데코바퀴(네모 홈) -Z, 작은바퀴(V홈) +Z.
s14 = A.steps[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 팔 2개의 모터 혼을 양쪽 DC모터의 육각 축에 끼워요. 바퀴가 바깥을 보고, 네모 홈 바퀴가 뒤쪽, V홈 바퀴가 앞쪽이에요. 바깥에서 8볼트를 하나씩 조여요."
for _sx, _n, _arm, _gn in ((1, 8, list(s10.parts) + list(s11.parts) + list(s12.parts) + list(s13.parts[:4]), "왼쪽 팔"), (-1, 9, list(s13.parts[4:]), "오른쪽 팔")):
    _mo = next(q for q in A.steps[_n - 1].parts if q.n == "DC모터")
    _hn = next(q for q in _arm if q.n == "모터 혼"); _fr = next(q for q in _arm if q.n == "115프레임")
    _Ra = np.array([[0.0, _sx, 0], [0, 0, _sx], [1, 0, 0]])   # 팔 긴 축 → +Z, 바깥면(+Y) → ±X
    _h3 = np.array(_hn.hole("h3")["pos"], float)
    s14.move_made(Group(_gn, _arm), _Ra, pivot=tuple(_h3), shift=tuple(np.array(_mo.peg("p1")["pos"], float) - _h3), dir=[_sx, 0, 0], group=_gn, recv=(_hn,), marks="auto")
    s14.attach("8볼트", np.array([[0.0, _sx, 0], [-_sx, 0, 0], [0, 0, 1]]), {"p1": (_fr, "h5")}, joinOrder=2)
s14.cam = (-2.98, 0.96, False, [(270, 0, -50), (-125, 105, 80)], None, None); s14.camSrc = "fit"   # mkfit3d 14_P 0.8px 의 높이각. 좌우각도 맞춤값. focus 상자는 거리만 넓힌다(가운데는 뷰어 fitCenter 가 다시 잡는다) — 1400x900 에서 결합 전 팔이 부품 패널 밖에 보이게

# ── 15 ── 교재 91쪽 15번: 6번 20서포트 4개 위에 건전지 케이스(날개가 위·몸통 아래) → 메인보드1(날개가 아래) → 8볼트 4(위에서 두 날개를 지나 서포트 윗구멍, 너트 없음).
#   링: 서포트 윗구멍 4 ↔ 케이스·메인보드 날개 모서리(h1·h13·h14·h26). 주황 버튼 = 뒤(-Z), 센서 커넥터 = 앞(+Z), 보드의 L = +X(로봇 왼쪽). 케이스 전원선 면도 뒤(-Z).
s15 = A.steps[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 서포트 4개 위에 건전지 케이스를 날개가 위로 가게 올리고, 그 위에 메인보드를 겹친 뒤 8볼트 4개로 조여요. 주황 버튼이 뒤쪽을 향해요. 리모컨 모드는 1번이에요."
_sup = next(q for q in A.steps[5].parts if q.n == "20서포트" and q.p[0] < 0 and q.p[2] < 0)
_wing = partlib.get("건전지 케이스")["holes"][0]["len"]
_case = s15.place_next("건전지 케이스", rot_x(180), "h1", _sup, "h1", offset=(0, (_sup.hole("h1")["len"] + _wing) / 2, 0), dir=[0, 1, 0], joinOrder=1)
_mb = s15.place_next("메인보드1", rot_y(180), "h14", _case, "h1", offset=(0, _case.hole("h1")["len"], 0), dir=[0, 1, 0], joinOrder=2)
for _h in ("h1", "h13", "h14", "h26"):
    s15.attach("8볼트", np.eye(3), {"p1": (_mb, _h)}, joinOrder=3)
# 리모컨 모드 1번 불(메타 메인보드 1번 칸: x -15.5, z -15.5, 높이 6.3 — cable3_meta.mode_mark 는 큐보 좌표). follow = 결합 전에는 메인보드(15번 둘째 부품)와 같이 뜬다
s15.kw["bands"] = [{"pts": [[round(float(v), 2) for v in (np.array(_mb.p, float) + _mb.R @ np.array([-15.5 + _d, 6.3, -15.5]))] for _d in (-1.6, 1.6)], "closed": False, "r": 1.45, "color": 0x29a9e0, "follow": "15:1"}]
s15.cam = (-2.78, 0.83, False, None, None, None); s15.camSrc = "fit"   # mkfit3d 15_P 0.75px

# ── 16 ── 교재 92쪽 16번: 케이블 연결(새 부품 없음). 양 끝 잭 + 짧게 휘는 선(긴 중간 선은 그리지 않는다), 같은 짝은 같은 색 띠.
#   왼쪽 모터(8번, +X) → 보드 L(로컬 x -21.5 = 세계 +X), 오른쪽(9번, -X) → R. 검정 선이 아래(보드 로컬 +z). 전원 = 건전지 케이스 뒤 면 → 보드 BAT.
_line = lambda P, r, c: {"pts": [[round(float(v), 2) for v in p] for p in P], "closed": False, "r": r, "color": c}
def _round(P, n=6):                                                # 꺾은 점을 부드럽게
    Q = [P[0]] + P + [P[-1]]
    return [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]) for t in np.linspace(0, 1, n, endpoint=False)] + [P[-1]]
BLK, WHT, L_C, R_C, PW_C = 0x111214, 0xeee3c0, 0xef4444, 0x38a3ff, 0xff2d75   # 짝 띠 색: 왼쪽 모터 빨강 · 오른쪽 모터 파랑 · 전원
_v = lambda q, x, y, z: q.p + q.R @ np.array((x, y, z), float)
_tie = lambda c, u, h, r, col: _line([c - u * h, c + u * h], r, col)   # 색 띠 = 핀 줄 방향 u 로, 핀 수만큼만
_mode = _line([_v(_mb, -15.5 + _d, 6.3, -15.5) for _d in (-1.6, 1.6)], 1.45, 0x29a9e0)   # 리모컨 모드 1번 불
_mo8, _mo9 = (next(q for q in A.steps[_n - 1].parts if q.n == "DC모터") for _n in (8, 9))
cables = [_mode]
for _lx, _mo, _col in ((-21.5, _mo8, L_C), (21.5, _mo9, R_C)):
    _s = 1 if _lx > 0 else -1                                      # 선은 보드 바깥쪽으로 고리를 그리며 휜다
    for _z, _c, _d in ((-6.4, BLK, 0.0), (-8.6, WHT, 2.0)):       # 로컬 +z = 아래 → 검정이 아래
        cables.append(_line(_round([_v(_mb, _lx + _s * x, y, _z - dz) for x, y, dz in ((0, 11.5, 0), (3 + _d, 22 + _d, 0), (12 + _d, 27 + _d, 1), (21 + _d, 22 + _d, 3), (25 + _d, 13 + _d, 6))]), 0.9, _c))
    cables.append(_line([_v(_mb, _lx, 6.4, -7.5), _v(_mb, _lx, 11.5, -7.5)], 2.4, BLK))   # 꽂힌 2핀 플러그
    cables.append(_tie(_v(_mb, _lx + _s * 1.2, 15, -7.5), _mb.R[:, 2], 2.4, 1.8, _col))
    cables.append(_tie(_v(_mo, 27.0, -14.0, 0.0), _mo.R[:, 2], 2.6, 1.8, _col))           # 모터 쪽 선 토막 끝에 같은 색 띠
for _q, _loc, _way in ((_mb, (-16.5, 1.5, 35.5), ((0, 0), (4, 1), (6, 7), (6, 13))), (_case, (0, 0, 35.5), ((0, 0), (4, -1), (6, -6), (6, -11)))):
    _j = _v(_q, *_loc); _out = _q.R @ np.array((0.0, 0.0, 1.0))
    if _out[2] > 0: _out = -_out                                   # 잭은 뒤(-Z) 면 밖으로
    _end = _j + _out * 6
    _P = [_end + _out * a + np.array((0.0, b, 0.0)) for a, b in _way]
    cables += [_line([_j, _end], 2.4, BLK), _line(_round(_P), 1.2, BLK)]
    cables.append(_tie(_P[-1] - (_P[-1] - _P[-2]) * 0.6, _q.R[:, 0], 1.1, 1.7, PW_C))
s16 = A.steps[15]                                                  # 새 부품이 없는 번호 — noPart 는 그대로 둔다
s16.note = "[교재 16] 전원 케이블을 연결하고, 왼쪽 DC모터 선은 메인보드 왼쪽(L), 오른쪽 선은 오른쪽(R) 커넥터에 검정색 선이 아래로 오게 꽂아요."
s16.kw["bands"] = cables; s16.kw["madeNoPart"] = True
s16.cam = (-0.46, 1.10, False, [[x, y, z] for x in (-55, 55) for y in (60, 160) for z in (-50, 40)], None, None); s16.camSrc = "fit"   # mkfit3d 16_P: 점 7개 평균 1.47px
A.meta["finalBands"] = list(cables)
A.meta["finalSlot"] = 0

import stepchecks_meta; stepchecks_meta.apply(A, "met07")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.meta.setdefault("lift", {})["17"] = A.meta.get("lift", {}).get("16", 0.0)   # 완성 화면 높이 = 16번과 같게
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met07_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met07_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
