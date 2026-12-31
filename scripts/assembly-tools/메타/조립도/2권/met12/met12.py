# 메타 2권 레이싱카 스피드레이서(교재 6~14쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 19개 종류):
#   39브라켓 4
#   315프레임 3
#   8볼트 18
#   너트 22
#   10서포트 6
#   데코바퀴 2
#   5볼트 30
#   37프레임 1
#   메인프레임 1
#   20서포트 4
#   26브라켓 2
#   22브라켓 6
#   DC모터 2
#   중간바퀴 2
#   32모터볼트 2
#   323프레임 1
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

A = Asm("met-2-met12", "레이싱카 스피드레이서", "교재 6~14쪽 · 레이싱카 스피드레이서 (1~24단계)", camera={"target": [55, 75, 0], "radius": 450, "theta": -0.62, "phi": 0.78},   # 완성 화면 = 완성 사진 구도(앞·작은 바퀴가 왼쪽 아래)

        listNote="리모컨은 조립하지 않는 부품이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met12_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met12_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 6, 2: 6, 3: 6, 4: 7, 5: 7, 6: 7, 7: 8, 8: 8, 9: 8, 10: 9, 11: 9, 12: 9, 13: 10, 14: 10, 15: 10, 16: 11, 17: 11, 18: 11, 19: 12, 20: 12, 21: 12, 22: 13, 23: 13, 24: 14}
_USED = {1: '39브라켓 1, 315프레임 1, 8볼트 2, 너트 2', 2: '10서포트 2', 3: '10서포트 1, 너트 1', 4: '데코바퀴 1, 5볼트 1', 5: '37프레임 1, 5볼트 2', 6: '315프레임 1, 8볼트 4, 너트 4', 7: '315프레임 1, 39브라켓 1, 8볼트 2, 너트 2', 8: '10서포트 2', 9: '10서포트 1, 너트 1', 10: '데코바퀴 1, 5볼트 1', 11: '5볼트 2', 12: '메인프레임 1, 8볼트 2, 너트 2', 13: '20서포트 4, 너트 4', 14: '26브라켓 2, 22브라켓 2, 5볼트 4', 15: '8볼트 4, 너트 4', 16: '22브라켓 2, 5볼트 4', 17: '22브라켓 2, 5볼트 4', 18: 'DC모터 1, 5볼트 2', 19: 'DC모터 1, 5볼트 2', 20: '중간바퀴 2, 32모터볼트 2, 너트 2', 21: '323프레임 1, 39브라켓 2, 5볼트 4', 22: '5볼트 4', 23: '건전지 케이스 1, 메인보드1 1, 8볼트 4', 24: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 2, 8: 2, 9: 2, 10: 2, 11: 1, 12: 1, 13: 1, 14: 3, 15: 1, 16: 1, 17: 1, 18: 1, 19: 1, 20: 1, 21: 4, 22: 1, 23: 1, 24: 1}
_HIST = {7: '새 묶음(반대쪽 바퀴 팔)은 창고 2에서 시작', 11: '창고 2의 바퀴 팔을 불러와 창고 1 묶음과 합침', 14: '새 묶음(날개 받침)은 창고 3에서 시작', 15: '창고 3의 받침을 불러와 창고 1 몸통과 합침', 21: '새 묶음(날개)은 창고 4에서 시작', 22: '창고 4의 날개를 불러와 창고 1 몸통과 합침'}
for _n in range(1, 25):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# 창고 1차(04): 끝 번호까지 안 보일 앞 창고 번호(hideMade)와 합쳐서 보이는 번호(showMade) — 책 7·14·21번(새 묶음), 11·15·22번(합치기)
_HIDE = {**{n: range(1, 7) for n in range(7, 11)}, 14: range(1, 14), 21: range(1, 21)}
_SHOW = {11: [7, 8, 9, 10], 15: [14], 22: [21]}
for _i, _v in _HIDE.items(): A.steps[_i - 1].kw["hideMade"] = {str(k): "%d번(다른 창고)" % k for k in _v}
for _i, _v in _SHOW.items(): A.steps[_i - 1].kw["showMade"] = _v
# ── 1 ~ 3 ── (창고 1, 왼쪽 바퀴 팔) 조립 코드 좌표(파일 끝에서 Y +90° 돌리기 전): 팔 앞 = +Z, 위 = +Y. 1번 때 브라켓은 프레임 왼쪽(-X, 책 15열) 끝 위, 날개는 앞(+Z)에서 아래로
def cols(x, y, z): return np.column_stack([x, y, z]).astype(float)
_X, _Y, _Z = np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
R_UPSIDE = cols(_X, -_Y, -_Z)        # X축 180°: 너트 넓은 면(-y)이 위, 서포트 돌기가 위
R_39 = cols(_Z, -_Y, _X)             # 39브라켓: 9구 면이 아래(프레임에 닿음), 3구 날개가 +Z 쪽에서 아래로
# ── 1 ── 교재 6쪽: 315프레임(B줄 15·13열 = h30·h28) 위에 39브라켓(가운데 줄 h6·h4), 위에서 8볼트 2, 아래에서 너트 2(넓은 면이 프레임)
s1 = A.steps[0]; s1.kw.pop("noPart", None); s1.note = "[교재 1] 315프레임 왼쪽 끝에 39브라켓을 얹고 8볼트 2개와 너트 2개로 조립해요. 너트는 넓은 면이 프레임을 향해요."
f315 = s1.place("315프레임", cols(-_X, _Y, -_Z), (0, 1, 0))   # 책처럼 15열이 왼쪽(-X): h30=(B,15열), h28=(B,13열), h16=(B,1열)
br39 = s1.place_next("39브라켓", R_39, "h6", f315, "h30", offset=(0, (f315.hole("h30")["len"] + partlib.get("39브라켓")["holes"][5]["len"]) / 2, 0), dir=[0, 1, 0], joinOrder=1)
for _h in ("h6", "h4"):
    _b = s1.attach("8볼트", np.eye(3), {"p1": (br39, _h)}, joinOrder=2)
    s1.recv("너트", R_UPSIDE, {"h1": (_b, "p1")}, joinOrder=3)
# ── 2 ── 교재 6쪽: 39브라켓 날개 양끝 구멍(h10·h12)에 10서포트 2 를 바깥(+Z)에서 꽂는다(너트 없음)
s2 = A.steps[1]; s2.kw.pop("noPart", None); s2.note = "[교재 2] 39브라켓 날개의 양끝 구멍에 10서포트 2개를 바깥에서 끼워요."
for _h in ("h10", "h12"):
    s2.attach("10서포트", cols(_X, _Z, -_Y), {"p1": (br39, _h)}, joinOrder=1)
# ── 3 ── 교재 6쪽: 책이 너트 면을 위로 보여 준다(좌우로 뒤집음) — 프레임 반대쪽 끝(B줄 1열 = h16)에 위에서 10서포트, 아래(브라켓 쪽)에서 너트
s3 = A.steps[2]; s3.kw.pop("noPart", None); s3.note = "[교재 3] 조립한 것을 뒤집어, 프레임 반대쪽 끝에 10서포트를 끼우고 뒤에서 너트로 조여요."
s3.move_made(Group("왼쪽팔", list(s1.parts) + list(s2.parts)), cols(-_X, -_Y, _Z), pivot=(0, 1, 0), hover=0.01, group="왼쪽팔", noGuide=True)
_sup = s3.attach("10서포트", np.eye(3), {"p1": (f315, "h16")}, joinOrder=1)
s3.place_rest("너트", R_UPSIDE, "h1", f315, "h16", toward=(0, -1, 0), via=(_sup, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)
s1.cam = (0.01, 0.74, False, None, None, None); s2.cam = (0.05, 0.79, False, None, None, None); s3.cam = (0.08, 0.75, False, None, None, None)
for _s in (s1, s2, s3): _s.camSrc = "fit"
# ── 4 ── 교재 7쪽: 3번 10서포트 끝에 데코바퀴(육각 홈이 프레임 쪽)를 끼우고 바깥(위)에서 5볼트 1개로 고정(바퀴는 프레임 h16 구멍에서 도는 관절 — met12_joints.py)
s4 = A.steps[3]; s4.kw.pop("noPart", None); s4.note = "[교재 4] 10서포트 끝에 데코바퀴를 끼우고 바깥에서 5볼트 1개로 고정해요."
_b4 = s4.attach("5볼트", np.eye(3), {"p1": (_sup, "h1")}, joinOrder=2)
s4.recv("데코바퀴", _sup.R, {"h1": (_b4, "p1")}, dir=[0, 1, 0], against=(f315, "h16"), holeThick=True, joinOrder=1)
# ── 5 ── 교재 7쪽: 볼트 머리 면이 보이게 다시 돌려 팔을 세운다(팔 앞면 +Z, 서포트 위, 바퀴 뒤). 37프레임 짧은 판의 끝 1열 A·C 구멍을 2번 서포트 2개 끝에 얹고 5볼트 2
s5 = A.steps[4]; s5.kw.pop("noPart", None); s5.note = "[교재 5] 팔을 돌려 세우고, 서포트 2개 위에 37프레임 끝을 얹어 5볼트 2개로 고정해요."
s5.move_made(Group("왼쪽팔", list(s1.parts) + list(s2.parts) + list(s3.parts) + list(s4.parts)), cols(_X, -_Z, _Y), pivot=(0, 1, 0), hover=0.01, group="왼쪽팔", noGuide=True)
_sups = sorted(s2.parts, key=lambda p: p.hole("h1")["pos"][0])      # 왼쪽(-X) 서포트 먼저
R_37 = cols(-_Z, _Y, _X)             # 37프레임: 1열이 서포트 위, 판은 뒤(-Z)로, A줄 왼쪽(-X)
f37 = s5.place_next("37프레임", R_37, "h15", _sups[0], "h1", offset=(0, (_sups[0].hole("h1")["len"] + partlib.get("37프레임")["holes"][0]["len"]) / 2, 0), dir=[0, 1, 0], joinOrder=1)
for _h, _sp in (("h15", _sups[0]), ("h1", _sups[1])):
    s5.attach("5볼트", np.eye(3), {"p1": (f37, _h)}, joinOrder=2)
# ── 6 ── 교재 7쪽: 새 315프레임을 37프레임 아래에 직각으로(옆 +X) 겹치고 8볼트 4(위)·너트 4(아래). 37의 3·5열 A·C ↔ 315의 1·3열 A·C
s6 = A.steps[5]; s6.kw.pop("noPart", None); s6.note = "[교재 6] 37프레임 아래에 315프레임을 옆으로 겹쳐 대고 8볼트 4개와 너트 4개로 조립해요. 너트는 넓은 면이 프레임을 향해요."
f315b = s6.place_next("315프레임", np.eye(3), "h31", f37, "h19", offset=(0, -(f37.hole("h19")["len"] + partlib.get("315프레임")["holes"][30]["len"]) / 2, 0), dir=[0, -1, 0], joinOrder=1)
for _h in ("h19", "h5", "h17", "h3"):
    _b = s6.attach("8볼트", np.eye(3), {"p1": (f37, _h)}, joinOrder=2)
    s6.recv("너트", R_UPSIDE, {"h1": (_b, "p1")}, joinOrder=3)
s4.cam = (-0.05, 0.76, False, None, None, None); s5.cam = (-0.09, 0.81, False, None, None, None); s6.cam = (-0.19, 0.80, False, None, None, None)
for _s in (s4, s5, s6): _s.camSrc = "fit"

# ── 7 ── 교재 8쪽: 1번의 거울(창고 2). 새 315프레임(15열 왼쪽, 1열 오른쪽) 1·3열 B줄(h16·h18)에 39브라켓 가운데 줄 양끝(h4·h6), 위에서 8볼트 2, 아래에서 너트 2
s7 = A.steps[6]; s7.kw.pop("noPart", None); s7.note = "[교재 7] 새 315프레임 오른쪽 끝에 39브라켓을 얹고 8볼트 2개와 너트 2개로 조립해요. 1번의 반대쪽 팔이에요."
g315 = s7.place("315프레임", cols(-_X, _Y, -_Z), (0, 1, 0))
br39b = s7.place_next("39브라켓", R_39, "h4", g315, "h16", offset=(0, (g315.hole("h16")["len"] + partlib.get("39브라켓")["holes"][3]["len"]) / 2, 0), dir=[0, 1, 0], joinOrder=1)
for _h in ("h4", "h6"):
    _b = s7.attach("8볼트", np.eye(3), {"p1": (br39b, _h)}, joinOrder=2)
    s7.recv("너트", R_UPSIDE, {"h1": (_b, "p1")}, joinOrder=3)
# ── 8 ── 교재 8쪽: 39브라켓 날개 양끝(h10·h12)에 10서포트 2 를 바깥(+Z)에서(2번의 거울, 너트 없음)
s8 = A.steps[7]; s8.kw.pop("noPart", None); s8.note = "[교재 8] 39브라켓 날개의 양끝 구멍에 10서포트 2개를 바깥에서 끼워요."
for _h in ("h10", "h12"):
    s8.attach("10서포트", cols(_X, _Z, -_Y), {"p1": (br39b, _h)}, joinOrder=1)
s7.cam = (0.13, 0.70, False, None, None, None); s8.cam = (0.09, 0.75, False, None, None, None)
for _s in (s7, s8): _s.camSrc = "fit"


# ── 9 ── 교재 8쪽: 책이 너트 면을 위로 보여 준다(앞뒤로 뒤집음, X축 180° — 브라켓은 오른쪽 그대로, 날개는 뒤에서 위로) — 브라켓 반대쪽 끝(B줄, 뒷면 인쇄 1열 = h30)에 위에서 10서포트, 아래(브라켓 쪽)에서 너트
s9 = A.steps[8]; s9.kw.pop("noPart", None); s9.note = "[교재 9] 조립한 것을 뒤집어, 프레임 반대쪽 끝에 10서포트를 끼우고 뒤에서 너트로 조여요."
s9.move_made(Group("오른쪽팔", list(s7.parts) + list(s8.parts)), R_UPSIDE, pivot=(0, 1, 0), hover=0.01, group="오른쪽팔", noGuide=True)
_sup9 = s9.attach("10서포트", np.eye(3), {"p1": (g315, "h30")}, joinOrder=1)
s9.place_rest("너트", R_UPSIDE, "h1", g315, "h30", toward=(0, -1, 0), via=(_sup9, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)
s9.cam = (-0.01, 0.70, False, None, None, None); s9.camSrc = "fit"


# ── 10 ── 교재 9쪽: 9번 10서포트 끝에 데코바퀴(육각 홈이 프레임 쪽)를 끼우고 바깥(위)에서 5볼트 1개로 고정(4번의 거울, 바퀴는 프레임 h30 구멍에서 도는 관절 — met12_joints.py)
s10 = A.steps[9]; s10.kw.pop("noPart", None); s10.note = "[교재 10] 10서포트 끝에 데코바퀴를 끼우고 바깥에서 5볼트 1개로 고정해요."
_b10 = s10.attach("5볼트", np.eye(3), {"p1": (_sup9, "h1")}, joinOrder=2)
s10.recv("데코바퀴", _sup9.R, {"h1": (_b10, "p1")}, dir=[0, 1, 0], against=(g315, "h30"), holeThick=True, joinOrder=1)
s10.cam = (-0.09, 0.73, False, None, None, None); s10.camSrc = "fit"


# ── 11 ── 교재 9쪽: 창고 2의 오른쪽 팔을 5번의 거울 자세로 세워(X축 +90°: 서포트 위, 바퀴는 안쪽 +Z) 37프레임 반대쪽 끝(7열 A·C = h7·h21) 아래에 서포트 2개를 대고, 37프레임 위에서 5볼트 2
s11 = A.steps[10]; s11.kw.pop("noPart", None); s11.note = "[교재 11] 반대쪽 바퀴 팔을 가져와 서포트 2개를 37프레임 반대쪽 끝에 대고 5볼트 2개로 고정해요. 두 바퀴가 나란히 마주 봐요."
R_M = cols(_X, _Z, -_Y)
_s8 = sorted(s8.parts, key=lambda p: p.hole("h1")["pos"][0])      # 왼쪽(-X) 서포트 먼저 — 37프레임 h21(x=25)·h7(x=35)
_pv = _s8[0].hole("h1")["pos"].copy()
_tg = f37.hole("h21")["pos"] - _Y * (_s8[0].hole("h1")["len"] + f37.hole("h21")["len"]) / 2
s11.move_made(Group("오른쪽팔", list(s7.parts) + list(s8.parts) + list(s9.parts) + list(s10.parts)), R_M, pivot=_pv, shift=tuple(float(v) for v in (_tg - _pv)),
              dir=[0, 0, -1], group="오른쪽팔",
              marks={id(q): [[float(v) for v in f37.hole(h)["pos"] - _Y * f37.hole(h)["len"] / 2]] for q, h in zip(_s8, ("h21", "h7"))})
for _h in ("h21", "h7"):
    s11.attach("5볼트", np.eye(3), {"p1": (f37, _h)}, joinOrder=2)
# ── 12 ── 교재 9쪽: 메인프레임(긴 변이 두 팔과 직각, 가운데 줄이 팔 중심선)을 6번 315프레임의 뻗은 끝(5열 A·C = h5·h35) 위에 얹고 8볼트 2(위)·너트 2(아래)
s12 = A.steps[11]; s12.kw.pop("noPart", None); s12.note = "[교재 12] 315프레임의 뻗은 끝 위에 메인프레임을 얹고 8볼트 2개와 너트 2개로 조립해요. 너트는 넓은 면이 프레임을 향해요."
R_MAIN = cols(-_Z, _Y, _X)          # 긴 변(로컬 x 118)이 세계 Z, 로컬 z(-35 = 팔 쪽 첫 열)가 +X
mf = s12.place_next("메인프레임", R_MAIN, "h110", f315b, "h5", offset=(0, (f315b.hole("h5")["len"] + partlib.get("메인프레임")["holes"][109]["len"]) / 2, 0), dir=[0, 1, 0], joinOrder=1)
for _h in ("h110", "h112"):
    _b = s12.attach("8볼트", np.eye(3), {"p1": (mf, _h)}, joinOrder=2)
    s12.recv("너트", R_UPSIDE, {"h1": (_b, "p1")}, joinOrder=3)
# ── 13 ── 교재 10쪽: 메인프레임 위(글자 면)에 20서포트 4 를 세우고(로컬 x ±35, z -35·+15) 아래에서 너트 4
s13 = A.steps[12]; s13.kw.pop("noPart", None); s13.note = "[교재 13] 메인프레임 위에 20서포트 4개를 세우고 아래에서 너트 4개로 조여요."
for _h in ("h107", "h115", "h29", "h37"):
    _sp = s13.attach("20서포트", np.eye(3), {"p1": (mf, _h)}, joinOrder=1)
    s13.place_rest("너트", R_UPSIDE, "h1", mf, _h, toward=(0, -1, 0), via=(_sp, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)


# ── 14 ── 교재 10쪽: 창고 3 — 26브라켓 2개(책처럼 옆으로 눕힘)의 긴 변 끝 2구멍 바깥면에 22브라켓을 대고 안쪽에서 5볼트 2(22브라켓 구멍은 나사산이라 너트 없음)
_LIE = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])      # X축 +90°: 서 있는 조립 자세 → 작업대에 옆으로 눕힌 자세(책 14번)
R26 = cols(-_Y, -_X, -_Z)          # 조립 자세: 긴 변(h1~h6) 위로, 2구멍 날개(h7·h8) 안쪽(-X)
R22 = cols(_Y, _X, -_Z)            # 조립 자세: 긴 변이 26의 위 끝 바깥면에, 날개는 바깥(+X)
R_B5 = cols(_Y, -_X, _Z)           # 5볼트 나사가 +X 로 들어간다(머리는 26 안쪽 면)
s14 = A.steps[13]; s14.kw.pop("noPart", None); s14.note = "[교재 14] 26브라켓 2개의 긴 쪽 끝에 22브라켓을 1개씩 대고 5볼트 4개로(받침마다 2개씩) 조여요. 22브라켓은 구멍에 나사산이 있어 너트를 쓰지 않아요."
_br26, _u14 = [], []
for _k in (0, 1):
    if _k == 0: b6 = s14.place("26브라켓", _LIE @ R26, (0, partlib.get("26브라켓")["size"][2] / 2, 0))     # 새 창고 첫 부품(폭 9 를 세워 눕힘)
    else: b6 = s14.place_next("26브라켓", _LIE @ R26, "h1", _br26[0], "h1", offset=(-33, 0, 28))
    br = s14.place_next("22브라켓", _LIE @ R22, "h1", b6, "h6", offset=(1, 0, 0), dir=[1, 0, 0], joinOrder=1)
    bts = [s14.attach("5볼트", R_B5, {"p1": (b6, _h)}, joinOrder=2) for _h in ("h6", "h5")]
    _br26.append(b6); _u14.append([b6, br] + bts)

# ── 15 ── 교재 10쪽: 창고 3의 받침 2개를 세워 메인프레임 먼 쪽 끝(팔 반대, +X)의 h11·h24 / h3·h16 위에 2구멍 날개를 얹고 8볼트 4(위)·너트 4(아래)
s15 = A.steps[14]; s15.kw.pop("noPart", None); s15.note = "[교재 15] 받침 2개를 메인프레임 끝에 올리고 8볼트 4개와 너트 4개로 조여요."
def _h7(b): return next(h["pos"] for h in partlib.get(b.n)["holes"] if h["id"] == "h7")
_END = [("h11", "h24"), ("h3", "h16")]      # 먼 쪽(-Z) 받침, 가까운 쪽(+Z) 받침 — h7 이 바깥 구멍(x=115), h8 이 안쪽(x=105)
for _k, (_o, _in) in enumerate(_END):
    b6 = _br26[_k]
    _c = mf.hole(_o)["pos"] + _Y * (mf.hole(_o)["len"] + b6.hole("h7")["len"]) / 2 - R26 @ np.array(_h7(b6), float)
    _pv = b6.p.copy()
    s15.move_made(Group("받침%d" % _k, _u14[_k]), _LIE.T, pivot=_pv, shift=tuple(float(v) for v in (_c - _pv)), dir=[1, 0, 0], group="받침%d" % _k,
                  marks={id(b6): [[float(v) for v in mf.hole(_h)["pos"] + _Y * mf.hole(_h)["len"] / 2] for _h in (_o, _in)]})
for _k in (0, 1):
    for _h, _mh in zip(("h7", "h8"), _END[_k]):
        _b = s15.attach("8볼트", np.eye(3), {"p1": (_br26[_k], _h)}, joinOrder=1)
        s15.place_rest("너트", R_UPSIDE, "h1", mf, _mh, toward=(0, -1, 0), via=(_b, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)

# ── 16 ── 교재 11쪽: 메인프레임 옆 모서리(+Z) 아래에 22브라켓 2개(날개는 바깥에서 아래로)를 대고 위에서 5볼트 4(22브라켓 나사산, 너트 없음)
s16 = A.steps[15]; s16.kw.pop("noPart", None); s16.note = "[교재 16] 메인프레임 옆 모서리 아래에 22브라켓 2개를 대고 위에서 5볼트 4개로 조여요."
R16 = cols(_Z, -_Y, _X)
for _a, _b_ in (("h79", "h80"), ("h1", "h2")):      # (바깥 구멍 z=36.5, 안쪽 z=26.5) — x=65 / x=115
    br = s16.place_next("22브라켓", R16, "h1", mf, _a, offset=(0, -(mf.hole(_a)["len"] + 1) / 2, 0), dir=[0, -1, 0], joinOrder=1)
    for _h in (_a, _b_):
        s16.attach("5볼트", np.eye(3), {"p1": (mf, _h)}, joinOrder=2)


# ── 17 ── 교재 11쪽: 반대쪽 모서리(-Z) 아래에 22브라켓 2개(16번의 거울)를 대고 위에서 5볼트 4(너트 없음). 링 = h91·h90(x=65)·h13·h12(x=115)
s17 = A.steps[16]; s17.kw.pop("noPart", None); s17.note = "[교재 17] 반대쪽 모서리 아래에도 22브라켓 2개를 대고 위에서 5볼트 4개로 조여요."
R17 = cols(-_Z, -_Y, -_X)
_br17 = []
for _a, _b_ in (("h91", "h90"), ("h13", "h12")):      # (바깥 구멍 z=-73.5, 안쪽 z=-63.5)
    br = s17.place_next("22브라켓", R17, "h1", mf, _a, offset=(0, -(mf.hole(_a)["len"] + 1) / 2, 0), dir=[0, -1, 0], joinOrder=1)
    _br17.append(br)
    for _h in (_a, _b_):
        s17.attach("5볼트", np.eye(3), {"p1": (mf, _h)}, joinOrder=2)


# ── 18 ── 교재 11쪽: DC모터를 17번 22브라켓 날개 아래 구멍(h4)에 댄다(귀 가운데 구멍 h6·h7, 축은 -Z, 라벨은 축의 -X 쪽) → 5볼트 2(바깥에서 +Z 로, 22브라켓 나사산)
R_M18 = cols(_X, -_Z, _Y)
s18 = A.steps[17]; s18.kw.pop("noPart", None); s18.note = "[교재 18] 두 22브라켓 아래 구멍에 DC모터를 대고 5볼트 2개로 조여요."
_mt = s18.place_next("DC모터", R_M18, "h6", _br17[0], "h4", offset=(0, 0, -(3 + 1) / 2), dir=[0, 0, -1], joinOrder=1)
for _h in ("h6", "h7"):
    s18.attach("5볼트", R_M18, {"p1": (_mt, _h)}, joinOrder=2)


# 12번은 큰 판이 화면 밖으로 잘려 focus(판 모서리·바퀴 바깥 끝, 계산값)를 준다
_half = lambda p: np.abs(p.R) @ (np.array(partlib.get(p.n)["size"], float) / 2)
_wh = s4.parts[1]
_foc = [list(mf.p + _half(mf) * np.array([sx, 0, sz])) for sx in (-1, 1) for sz in (-1, 1)] + [list(_wh.p - np.array([_half(_wh)[0], 0, 0]))]
s11.cam = (0.40, 0.75, False, None, None, None); s12.cam = (-0.52, 0.83, False, _foc, None, None); s13.cam = (-0.84, 0.72, False, None, None, None)
for _s in (s11, s12, s13): _s.camSrc = "fit"
# 14~16: mkfit3d 값(14_axes~16_axes)
_top = [float(mf.p[0]) + 60, 84.0, float(mf.p[2])]          # 받침 22브라켓 날개 끝(화면 밖으로 잘리지 않게)
s14.cam = (-0.82, 0.84, False, None, None, None); s15.cam = (-0.69, 0.75, False, _foc + [_top], None, None); s16.cam = (-0.14, 0.72, False, _foc + [_top], None, None)
for _s in (s14, s15, s16): _s.camSrc = "fit"

s17.cam = (-2.99, 0.75, False, _foc + [_top], None, None); s17.camSrc = "fit"   # mkfit3d 17_axes
s18.cam = (-3.08, 1.28, False, _foc + [_top, [290.0, 6.0, -82.0]], None, None); s18.camSrc = "fit"   # mkfit3d 18_axes


# ── 19 ── 교재 12쪽: 두 번째 DC모터를 16번 22브라켓(+Z 쪽) 날개 아래 구멍(h4)에 댄다(18번을 X축 180° 뒤집은 자세: 축은 +Z, +X 쪽, 라벨 -X 쪽) → 5볼트 2(바깥에서 -Z 로, 22브라켓 나사산)
R_M19 = cols(_X, _Z, -_Y)
s19 = A.steps[18]; s19.kw.pop("noPart", None); s19.note = "[교재 19] 반대쪽 두 22브라켓 아래 구멍에도 DC모터를 대고 5볼트 2개로 조여요."
_br16 = [p for p in s16.parts if p.n == "22브라켓"]
_mt19 = s19.place_next("DC모터", R_M19, "h6", _br16[0], "h4", offset=(0, 0, (3 + 1) / 2), dir=[0, 0, 1], joinOrder=1)
for _h in ("h6", "h7"):
    s19.attach("5볼트", R_M19, {"p1": (_mt19, _h)}, joinOrder=2)
s19.cam = (-0.04, 1.20, False, _foc + [_top], None, None); s19.camSrc = "fit"   # mkfit3d 19_axes(0.54 px)


# ── 20 ── 교재 12쪽: 두 DC모터 육각 축에 중간바퀴(살 면 +y 가 바깥)를 끼우고, 너트를 먼저 끼운 32모터볼트를 바깥에서 바퀴를 지나 축 나사 구멍에 조인다(너트 = 볼트 머리와 바퀴 사이, 넓은 면 -y 가 바퀴 쪽). 바퀴는 모터 축과 함께 도는 관절(met12_joints.py)
s20 = A.steps[19]; s20.kw.pop("noPart", None); s20.note = "[교재 20] DC모터 축에 바퀴를 끼우고, 32모터볼트에 너트를 먼저 끼운 뒤 바깥에서 조여요."
_tail20 = []
for _m, _out, _R in ((_mt, -_Z, cols(_X, -_Z, _Y)), (_mt19, _Z, cols(_X, _Z, -_Y))):
    _w = s20.recv("중간바퀴", _R, {"h1": (_m, "p1")}, dir=list(_out), joinOrder=1)
    _n = s20.place_next("너트", _R, "h1", _w, "h1", offset=tuple(float(v) for v in _out * (partlib.get("중간바퀴")["holes"][0]["len"] + partlib.get("너트")["holes"][0]["len"]) / 2), dir=list(_out), joinOrder=2)
    _b = s20.attach("32모터볼트", _R, {"p1": (_n, "h1")}, joinOrder=2)
    _i = s20.parts.index(_n); s20.parts[_i:_i + 2] = [_b, _n]   # 재생 순서: noGuide 너트는 목록 바로 앞 부품에 실려 오므로 볼트 → 너트(배치는 그대로)
    _tail20.append((_n, _b))
_wpts = [list(np.array([99.0, 5.95, z])) for z in (-135.0, 98.0)]      # 끌어낸 볼트 끝(화면 밖으로 잘리지 않게)
s20.cam = (-1.05, 0.81, False, _foc + [_top] + _wpts, None, None); s20.camSrc = "fit"   # mkfit3d 20_axes(0.98 px)

# ── 21 ── 교재 12쪽: 창고 4 — 뒷날개. 323프레임(1열 왼쪽, 번호가 앞에서 읽힘) 양 끝 아래에 39브라켓 3구 날개의 양끝(h10·h12)을 대고(9구 면은 바깥에서 위로) 위에서 5볼트 4(브라켓 나사산, 너트 없음)
s21 = A.steps[20]; s21.kw.pop("noPart", None); s21.note = "[교재 21] 긴 프레임 양 끝 아래에 39브라켓을 대고 5볼트 4개로 위에서 조여요."
_th = (partlib.get("323프레임")["holes"][0]["len"] + partlib.get("39브라켓")["holes"][9]["len"]) / 2      # 구멍 중심 사이(프레임 두께+브라켓 두께)/2
wing = s21.place("323프레임", np.eye(3), (0, partlib.get("323프레임")["holes"][0]["len"] / 2 + partlib.get("39브라켓")["holes"][9]["len"], 0))
for _R, _h, _d in ((cols(-_Y, _X, _Z), "h1", -_X), (cols(-_Y, -_X, -_Z), "h69", _X)):      # 왼쪽(1열), 오른쪽(23열)
    s21.place_next("39브라켓", _R, "h10", wing, _h, offset=(0, -_th, 0), dir=list(_d), joinOrder=1)
for _h in ("h1", "h47", "h23", "h69"):
    s21.attach("5볼트", np.eye(3), {"p1": (wing, _h)}, joinOrder=2)
s21.cam = (0.02, 0.93, False, None, None, None); s21.camSrc = "fit"   # axes_fit 21_P(0.48 px)


# ── 22 ── 교재 13쪽: 창고 4 뒷날개를 가져와 긴 변이 좌우(Z)로 오게 돌려(Y축 -90°, 1열 -Z — 완성 사진의 글자가 앞에서 읽히는 방향) 받침 22브라켓 날개(h3·h4) 위에 323프레임 5·19열 A·C 를 얹고 5볼트 4(22브라켓 나사산, 너트 없음)
s22 = A.steps[21]; s22.kw.pop("noPart", None); s22.note = "[교재 22] 날개를 가져와 받침 2개 위에 올리고 5볼트 4개로 위에서 조여요."
R_W = cols(_Z, _Y, -_X)
_b22 = [p for p in s14.parts if p.n == "22브라켓"]      # [0] z=-53.5(1열 쪽), [1] z=16.5
_W22 = (("h5", _b22[0], "h3"), ("h51", _b22[0], "h4"), ("h19", _b22[1], "h3"), ("h65", _b22[1], "h4"))      # (날개 구멍, 받침, 받침 구멍)
_top22 = [b.hole(h)["pos"] + _Y * b.hole(h)["len"] / 2 for _, b, h in _W22]
_pv = wing.hole("h5")["pos"].copy()
_tg = _top22[0] + _Y * wing.hole("h5")["len"] / 2
s22.move_made(Group("날개", list(s21.parts)), R_W, pivot=_pv, shift=tuple(float(v) for v in (_tg - _pv)), dir=[0, 1, 0], group="날개",
              marks={id(wing): [[float(v) for v in q] for q in _top22]})
for _h, _, _ in _W22:
    s22.attach("5볼트", np.eye(3), {"p1": (wing, _h)}, joinOrder=2)
s22.cam = (-1.13, 0.90, False, _foc + [_top, [131.0, 93.2, -80.0], [131.0, 93.2, 43.0]], None, None); s22.camSrc = "fit"   # mkfit3d 22_axes(2.31 px)


# ── 23 ── 교재 13쪽: 20서포트 4개 위에 건전지 케이스(날개 위·몸통 아래)를 얹고 그 날개 위에 메인보드1, 위에서 8볼트 4(서포트 암나사, 너트 없음). 노란 버튼 = 뒤(+X), 핀 커넥터 = 앞(-X), L 모터 잭 = +Z(24번 위에서 본 그림)
s23 = A.steps[22]; s23.kw.pop("noPart", None); s23.note = "[교재 23] 서포트 4개 위에 건전지 케이스를 놓고 그 위에 메인보드를 겹쳐 올린 뒤 8볼트 4개로 조여요. 노란 버튼이 뒤(날개 쪽)를 향해요."
R_MB = cols(-_Z, _Y, _X)          # 로컬 +z(버튼·BAT) → +X(뒤), 로컬 +x(R 잭) → -Z
R_CASE = cols(_Z, -_Y, _X)        # 케이스는 뒤집어 날개가 위·몸통이 아래(전원 단자는 메인보드 BAT 와 같은 +X)
_sp23 = next(p for p in s13.parts if p.n == "20서포트" and p.p[0] < mf.p[0] and p.p[2] > mf.p[2])
_hl23 = lambda n, h: next(x["len"] for x in partlib.get(n)["holes"] if x["id"] == h)
case = s23.place_next("건전지 케이스", R_CASE, "h26", _sp23, "h1", offset=(0, (_sp23.hole("h1")["len"] + _hl23("건전지 케이스", "h26")) / 2, 0), dir=[0, 1, 0], joinOrder=1)
mb = s23.place_next("메인보드1", R_MB, "h13", case, "h26", offset=(0, (_hl23("건전지 케이스", "h26") + _hl23("메인보드1", "h13")) / 2, 0), dir=[0, 1, 0], joinOrder=2)
for _h in ("h13", "h26", "h3", "h16"):
    s23.attach("8볼트", np.eye(3), {"p1": (mb, _h)}, joinOrder=3)
s23.cam = (-1.03, 0.70, False, _foc + [_top], None, None); s23.camSrc = "fit"   # mkfit3d 23_axes(1.36 px)


# ── 24 ── 교재 14쪽: 케이블 연결(새 부품 없음). 양 끝 잭 + 짧게 휘는 선(긴 중간 선은 그리지 않는다), 짝은 같은 색 띠, 네모 테두리 없음.
#   왼쪽 모터(19번, +Z) → 보드 L(로컬 x -21.5), 오른쪽(18번, -Z) → R. 검정 선이 아래(보드 로컬 +z = 버튼 쪽). 전원 = 건전지 케이스 뒤 면 → 보드 BAT.
_line = lambda P, r, c: {"pts": [[round(float(v), 2) for v in p] for p in P], "closed": False, "r": r, "color": c}
def _round(P, n=6):                                                # 꺾은 점을 부드럽게
    Q = [P[0]] + P + [P[-1]]
    return [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]) for t in np.linspace(0, 1, n, endpoint=False)] + [P[-1]]
BLK, WHT, L_C, R_C, PW_C = 0x111214, 0xeee3c0, 0xef4444, 0x38a3ff, 0xff2d75   # 왼쪽 모터 빨강 · 오른쪽 모터 파랑 · 전원
_v = lambda q, x, y, z: q.p + q.R @ np.array((x, y, z), float)
_tie = lambda c, u, h, r, col: _line([c - u * h, c + u * h], r, col)   # 색 띠 = 핀 줄 방향 u 로, 핀 수만큼만
_mode = _line([_v(mb, -15.5 + _d, 6.3, -15.5) for _d in (-1.6, 1.6)], 1.45, 0x29a9e0)   # 리모컨 모드 1번 불(메타 보드 1번 칸)
cables = [_mode]
for _lx, _mo, _col in ((-21.5, _mt19, L_C), (21.5, _mt, R_C)):
    _s = 1 if _lx > 0 else -1                                      # 선은 보드 바깥쪽으로 고리를 그리며 휜다
    for _z, _c, _d in ((-6.4, BLK, 0.0), (-8.6, WHT, 2.0)):        # 로컬 +z = 아래 → 검정이 아래
        cables.append(_line(_round([_v(mb, _lx + _s * x, y, _z - dz) for x, y, dz in ((0, 11.5, 0), (3 + _d, 22 + _d, 0), (12 + _d, 27 + _d, 1), (21 + _d, 22 + _d, 3), (25 + _d, 13 + _d, 6))]), 0.9, _c))
    cables.append(_line([_v(mb, _lx, 6.4, -7.5), _v(mb, _lx, 11.5, -7.5)], 2.4, BLK))   # 꽂힌 2핀 플러그
    cables.append(_tie(_v(mb, _lx + _s * 1.2, 15, -7.5), mb.R[:, 2], 2.4, 1.8, _col))
    for _z, _c in ((1.44, BLK), (-1.44, WHT)):                     # 모터 쪽: 부품 선 토막 끝(로컬 x 31)에서 조금 더 이어 보이게
        cables.append(_line([_v(_mo, 31.0, -15.5, _z), _v(_mo, 44.0, -15.5, _z)], 0.9, _c))
    cables.append(_tie(_v(_mo, 38.0, -15.5, 0.0), _mo.R[:, 2], 2.6, 1.8, _col))
for _q, _loc, _way in ((mb, (-16.5, 1.5, 35.5), ((0, 0), (4, 1), (6, 7), (6, 13))), (case, (0, 0, 35.5), ((0, 0), (4, -1), (6, -6), (6, -11)))):
    _j = _v(_q, *_loc); _out = _q.R @ np.array((0.0, 0.0, 1.0))
    _end = _j + _out * 6
    cables += [_line([_j, _end], 2.4, BLK), _line(_round([_end + _out * a + np.array((0.0, b, 0.0)) for a, b in _way]), 1.2, BLK)]
    cables.append(_tie(_end + _out * _way[-1][0] + np.array((0.0, _way[-1][1] * 0.8, 0.0)), _q.R[:, 0], 1.1, 1.7, PW_C))
# 모드 불은 메인보드를 놓는 23번부터 켠다(결합 전에는 메인보드와 같이 뜬다)
s23.kw["bands"] = [dict(_mode, follow="23:%d" % s23.parts.index(mb))]
s24 = A.steps[23]                                                  # 새 부품이 없는 번호 — noPart 는 그대로 둔다
s24.note = "[교재 24] 전원 케이블을 연결하고, 왼쪽 DC모터 선은 메인보드 왼쪽, 오른쪽 선은 오른쪽 커넥터에 검정색 선이 아래로 오게 꽂아요."
s24.kw["bands"] = cables; s24.kw["madeNoPart"] = True
s24.cam = (1.57, 0.05, False, _foc + [_top, [150.0, 90.0, 40.0], [150.0, 90.0, -77.0]], None, None); s24.camSrc = "fit"   # mkfit3d 24_axes(0.48 px): 위에서, 화면 위 = 앞(-X)
A.meta["finalBands"] = list(cables)


import stepchecks_meta; stepchecks_meta.apply(A, "met12")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
for _n, _b in _tail20: _n.extra["hover"] = _b.extra["hover"]; _n.extra["carriedByHost"] = True; _n.extra["noGuide"] = True   # 책 20: 너트를 먼저 볼트에 끼운 채 함께 들어간다(너트 화살표는 책에도 없다)
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.meta["finalSlot"] = 0      # 완성 화면은 작업 창고(감독.md 완성 마무리 2)
A.meta["lift"][str(len(A.steps) + 1)] = A.meta["lift"].get(str(len(A.steps)), 0.0)   # 완성은 마지막 번호와 같은 높이 — 도구-화면 자세가 같아진다
# ── 전체를 Y축 +90° 돌리기(사용자 2027-01-01, 방향선 00_1.jpg: 앞 = +Z, 왼쪽 = +X) ──
# 위의 조립 코드는 앞 = -X, 왼쪽 = +Z 좌표 그대로 두고, 내보내기 직전에 전체(부품·안내점·화살표·옮김·띠·카메라)를 한 번만 돌린다: -X→+Z, +Z→+X.
_RY = np.array([[0.0, 0, 1], [0, 1, 0], [-1, 0, 0]])
_tp = lambda q: [round(float(v), 3) + 0.0 for v in _RY @ np.array(q, float)]
_tps = lambda L: [_tp(q) for q in L]
_tr = lambda r: R_to_euler(_RY @ euler_to_R(r))
def _turn_d(e):                                      # 안내 정보 한 벌(부품 extra · moveMade 항목 · move) — 새 목록을 만든다(같은 목록을 여러 곳이 같이 쓴다)
    if "p" in e: e["p"], e["r"] = _tp(e["p"]), _tr(e["r"])
    if e.get("dir") is not None: e["dir"] = _tp(e["dir"])
    for k in ("marks", "faceMarks", "holeMarks", "settleMarks"):
        if k in e: e[k] = _tps(e[k].resolve(e["_pt"]) if isinstance(e[k], LazyMarks) else e[k])
_tl = lambda L: [dict(b, pts=_tps(b["pts"])) for b in L]
for _pt in A.parts:
    _pt.p, _pt.R = _RY @ _pt.p, _RY @ _pt.R
    if getattr(_pt, "_base", None): _pt._base = (_RY @ _pt._base[0], _RY @ _pt._base[1])
    _pt.extra["_pt"] = _pt; _turn_d(_pt.extra); del _pt.extra["_pt"]
    if "move" in _pt.extra: _pt.extra["move"] = dict(_pt.extra["move"]); _turn_d(_pt.extra["move"])
_turn = np.pi / 2
for _s in A.steps:
    for _e in _s.kw.get("moveMade", {}).values(): _turn_d(_e)
    if "bands" in _s.kw: _s.kw["bands"] = _tl(_s.kw["bands"])
    _c = list(_s.cam); _c[0] = float(np.angle(np.exp(1j * (_c[0] + _turn))))
    if len(_c) > 3 and _c[3]: _c[3] = _tps(_c[3])
    if len(_c) > 4 and _c[4]: _c[4] = _tp(_c[4])
    if len(_c) > 5 and _c[5]: _c[5] = _tps(_c[5])
    _s.cam = tuple(_c)
A.meta["finalBands"] = _tl(A.meta["finalBands"])
A.camera = dict(A.camera, target=_tp(A.camera["target"]), theta=round(A.camera["theta"] + _turn, 4))
A.save_links()                                    #이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met12_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met12_entry.js", "w", encoding="utf-8").write(js_entry(A))
    _def = json.load(open("met12_def.json", encoding="utf-8")); _def["lift"] = A.meta.get("lift") or {}   # 검증(check_local)은 _def.json 의 lift 만 읽는다 — 계산값을 그대로 넘긴다
    json.dump(_def, open("met12_def.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
