# 메타 1권 청소로봇 클리니(교재 47~53쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 24개 종류):
#   메인프레임 1
#   23브라켓 4
#   8볼트 18
#   너트 24
#   20서포트 4
#   DC모터 2
#   10서포트 6
#   22브라켓 4
#   5볼트 28
#   315프레임 4
#   135브라켓 2
#   17프레임 2
#   30서포트 4
#   데코바퀴 2
#   작은기어 2
#   큰기어 2
#   15서포트 2
#   39브라켓 2
#   링크너트 2
#   작은바퀴 2
#   서포트 와셔 2
#   건전지 케이스 1
#   메인보드1 1
#   리모컨 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib_meta.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import stepchecks_meta as stepchecks
import numpy as np
from asmlib_meta import *

A = Asm("met-1-met04", "청소로봇 클리니", "교재 47~53쪽 · 청소로봇 클리니 (1~18단계)", camera={"target": [0, 45, 30], "radius": 400, "theta": 0.67, "phi": 0.9},
        listNote="리모컨은 조립하지 않는 부품이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met04_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met04_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 47, 2: 47, 3: 47, 4: 48, 5: 48, 6: 48, 7: 49, 8: 49, 9: 49, 10: 50, 11: 50, 12: 50, 13: 51, 14: 51, 15: 51, 16: 52, 17: 52, 18: 53}
_USED = {1: '메인프레임 1, 23브라켓 4, 8볼트 8, 너트 8', 2: '20서포트 4, 너트 4', 3: 'DC모터 2, 8볼트 4, 너트 4', 4: '10서포트 4, 22브라켓 2', 5: '5볼트 4', 6: '315프레임 2, 22브라켓 2, 5볼트 4', 7: '5볼트 4', 8: '315프레임 2, 10서포트 2, 너트 2 (8~10번 2개 만들기)', 9: '135브라켓 2, 17프레임 2, 30서포트 4, 5볼트 4, 8볼트 2, 너트 2', 10: '너트 4', 11: '5볼트 4', 12: '데코바퀴 2, 5볼트 2', 13: '작은기어 2', 14: '큰기어 2, 15서포트 2, 39브라켓 2, 링크너트 2', 15: '5볼트 4', 16: '작은바퀴 2, 서포트 와셔 2, 5볼트 2', 17: '건전지 케이스 1, 메인보드1 1, 8볼트 4', 18: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 2, 5: 1, 6: 3, 7: 1, 8: 4, 9: 6, 10: 4, 11: 1, 12: 1, 13: 1, 14: 5, 15: 1, 16: 1, 17: 1, 18: 1}
_HIST = {4: '새 묶음: 22브라켓에 10서포트를 끼워요', 5: '브라켓 묶음(창고 2)을 몸체(창고 1)에 합쳐요', 6: '새 묶음: 앞 프레임을 따로 만들어요', 7: '앞 프레임(창고 3)을 몸체(창고 1)에 합쳐요', 8: '새 묶음: 팔을 따로 만들기 시작해요', 9: '새 묶음: 팔 아래 받침을 따로 만들어요', 10: '받침 묶음(창고 6)을 팔 프레임(창고 4)에 합쳐요', 11: '팔 2개(창고 4)를 몸체(창고 1)에 합쳐요', 14: '새 묶음: 큰기어 축을 따로 만들어요', 15: '큰기어 묶음(창고 5)을 몸체(창고 1)에 합쳐요'}
for _n in range(1, 19):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# ── 1 ── 교재 47쪽: 메인프레임에 23브라켓 4개(C줄·H줄의 2~3칸·10~11칸), 8볼트 8(아래에서 위로) + 너트 8(브라켓 위)
# 좌표: 칸 1~6 = x -55..-5, 칸 7~12 = x 5..55(가운데 x=0 줄은 번호 없음) / 줄 H = z +35(앞), C = z -15
s1 = A.steps[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 메인프레임 양쪽 끝에 23브라켓 4개를 8볼트 8개와 너트 8개로 조립해요. 세운 날개는 바깥쪽 위로 가요."
_pl = s1.place("메인프레임", np.eye(3), (0, 2.2, 0))   # 바닥 = 판 밑 볼트 머리 끝(반두께 1 + 머리 1.2)
_Rb = np.diag([1.0, -1.0, -1.0])          # 볼트 머리 아래(판 밑), 끝 위
_RL, _RR = np.diag([-1.0, 1.0, -1.0]), np.eye(3)   # 세운 날개가 바깥(왼쪽 -X / 오른쪽 +X)
for _R, _h1, _h2 in ((_RL, "h80", "h81"), (_RR, "h90", "h89"), (_RL, "h2", "h3"), (_RR, "h12", "h11")):   # (브라켓 h1 이 가는 판 구멍, h2 가 가는 판 구멍)
    _bs = [s1.attach("8볼트", _Rb, {"p1": (_pl, _h)}, joinOrder=2) for _h in (_h1, _h2)]
    s1.recv("23브라켓", _R, {"h1": (_bs[0], "p1"), "h2": (_bs[1], "p1")}, dir=[0, 1, 0], against=(_pl, _h1), holeThick=True, joinOrder=1)
    for _b in _bs: s1.recv("너트", np.eye(3), {"h1": (_b, "p1")}, joinOrder=3)
s1.cam = (0.0, 0.73, False, None, None, None); s1.camSrc = "fit"

# ── 2 ── 교재 47쪽: 1번 조립을 뒤집어(검정 면 위, 브라켓 아래, 볼트 머리 위) 3·10칸의 A줄·G줄에 20서포트 4개, 아래에서 너트 4개.
#        좌우(x) 뒤집기 — 뒤집은 뒤에도 책 2번의 볼트 머리가 C줄·H줄에 보인다(앞뒤(z)로 뒤집으면 줄이 달라진다). 칸·줄은 holefit P 격자(3.1·10.1·3.7·10.7)
s2 = A.steps[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 1번 조립을 뒤집고, 메인프레임 3번 칸과 10번 칸의 A줄과 G줄에 20서포트 4개를 세우고 아래에서 너트 4개로 조여요."
s2.move_made(Group("1번 조립", list(s1.parts)), np.diag([-1, -1, 1]), pivot=(0, 2.2, 0), dir=[0, 1, 0], hover=0.01, group="2번 조립 뒤집기", noGuide=True)
s2.kw["bookMark"] = {"type": "flip", "label": "1 뒤집기"}
for _h in ("h107", "h115", "h16", "h24"):   # x −35(3칸)·x 35(10칸), 줄 A(z −35)·G(z 25)
    _sp = s2.attach("20서포트", np.eye(3), {"p1": (_pl, _h)}, hostPose=True, joinOrder=2)
    # 너트: 넓은 면이 판 아랫면에 닿게(place_rest), 안내점 = 서포트 수나사
    s2.place_rest("너트", np.diag([1.0, -1.0, -1.0]), "h1", _pl, _h, (0, -1, 0), via=(_sp, "p1"), recv=True, dir=[0, -1, 0], joinOrder=3, hostPose=True)
s2.cam = (0.02, 0.76, False, None, None, None); s2.camSrc = "fit"

# ── 3 ── 교재 47쪽: DC모터 2개를 판 아래, 브라켓 3구 날개 바깥쪽에 댄다. 귀 가운데 구멍(h6·h7, 분홍 원) ↔ 브라켓 맨 끝 구멍(h5),
#        8볼트(머리 바깥) → 귀 → 브라켓 → 너트(안쪽). 축은 바깥(±X)·뒤(-Z) 쪽(13번·완성 그림의 작은기어 자리)
s3 = A.steps[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] DC모터 2개를 메인프레임 아래 양쪽 브라켓 바깥에 대고 8볼트 4개와 너트 4개로 고정해요(모터마다 둘씩). 모터 축은 바깥을 보고 뒤쪽에 있어요."
for _side in (1, -1):   # +1 = +X 쪽 모터, -1 = -X 쪽
    _out = np.array([_side, 0.0, 0.0])
    _Rm = np.column_stack([(0, 0, -1), _out, np.cross((0, 0, -1), _out)])   # 로컬 x(귀) → -Z, 로컬 y(축) → 바깥
    _bks = sorted([q for q in s1.parts if q.n == "23브라켓" and q.p[0] * _side > 0], key=lambda q: q.p[2])   # 뒤(-Z), 앞(+Z)
    _th = partlib.get("DC모터")["holes"]; _ear = next(h for h in _th if h["id"] == "h7")["len"]; _h5 = _bks[0].hole("h5")
    _off = _out * (_h5["len"] + _ear) / 2                                   # 귀 안쪽 면 = 브라켓 바깥 면
    _mt = s3.place_next("DC모터", _Rm, "h7", _bks[0], "h5", _off, joinOrder=1, dir=rnd(_out))   # 책에 모터 화살표 없음(분홍 원만)
    for _h in ("h7", "h6"):   # h7 = 뒤 브라켓, h6 = 앞 브라켓
        _bt = s3.attach("8볼트", Rz(90 * -_side), {"p1": (_mt, _h)}, joinOrder=2)
        s3.recv("너트", Rz(90 * _side), {"h1": (_bt, "p1")}, joinOrder=3)
s3.cam = (1.07, 1.27, False, None, None, None); s3.camSrc = "fit"

# ── 4 ── 교재 48쪽(새 창고 2): 22브라켓 2개의 한쪽 팔 구멍 2개(분홍 링)에 10서포트 2개씩, 수나사를 뒤(-Z)에서 앞(+Z)으로. 너트·볼트 없음.
#        자세: 구멍 팔은 앞을 보고 세로로 서고, 다른 팔은 +X 끝에서 앞(+Z = 나사 끝 쪽)으로 꺾인다(5번 그림에서 서포트 아래 세로 팔이 나사 끝 쪽)
s4 = A.steps[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 22브라켓 2개의 구멍 2개에 10서포트를 2개씩 뒤에서 끼워 조여요. 수나사 끝이 브라켓 앞으로 나와요. 같은 것을 2개 만들어요."
_Rb4 = np.column_stack([(1, 0, 0), (0, 0, 1), (0, -1, 0)])   # 브라켓 로컬 x(모서리 쪽) → +X, 로컬 y(다른 팔) → +Z
_T4 = -0.83                                                  # 책 시점 theta(mkfit3d 22브라켓 점 7개, 평균 2.3px)
_gap = 3 * partlib.get("22브라켓")["size"][0] * np.array([np.sin(_T4), 0.0, np.cos(_T4)])   # 둘째 묶음 = 책 그림 아래 → 바닥에서 앞쪽(띄우지 않는다)
_br4 = [s4.place("22브라켓", _Rb4, rnd(-_gap / 2 + (0, 4.5, 0)), joinOrder=1)]
_br4.append(s4.place_next("22브라켓", _Rb4, "h1", _br4[0], "h1", _gap, joinOrder=1))
for _br in _br4:
    for _h in ("h1", "h2"):
        s4.attach("10서포트", rot_x(-90), {"p1": (_br, _h)}, dir=[0, 0, -1], joinOrder=2)
s4.cam = (_T4, 1.1, False, None, None, None); s4.camSrc = "fit"

# ── 5 ── 교재 48쪽: 4번의 22브라켓 묶음 2개를 판 아래에서 5칸·8칸의 G·H줄에 대고, 위에서 5볼트 4개로 10서포트 암나사에 조여요(격자 P: 링 5·8칸, 아래 두 줄).
#        자세 = 서포트 세로(암나사 위, 수나사 아래), 브라켓 다른 팔은 앞(+Z) 끝에서 아래로.
s5 = A.steps[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 4번의 브라켓 묶음 2개를 메인프레임 아래 5번 칸과 8번 칸의 G줄·H줄에 대고, 위에서 5볼트 4개로 조여요."
_R5 = rot_y(-90) @ rot_x(90)
for _k, _holes in enumerate((("h22", "h9"), ("h18", "h5"))):   # 0 = 화면 왼쪽(5칸, x −15), 1 = 오른쪽(8칸, x +15) — 뒤집힌 판이라 판 부품 번호는 좌우 반대, (G줄, H줄)
    _br = _br4[_k]; _sps = [q for q in s4.parts if q.n == "10서포트"][2 * _k:2 * _k + 2]   # h1(앞 = H줄), h2(G줄) 순
    for _h in _holes: s5.attach("5볼트", np.eye(3), {"p1": (_pl, _h)}, hostPose=True, joinOrder=2)
    _top = _sps[0].hole("h1"); _pv = _top["pos"] + _top["dir"] * _top["len"] / 2   # 앞(H줄) 서포트 암나사 면
    _to = _pl.hole(_holes[1])["pos"] - np.array((0, _pl.hole(_holes[1])["len"] / 2, 0))   # 판 아랫면
    s5.move_made(Group("브라켓 묶음 %d" % (_k + 1), [_br] + _sps), _R5, pivot=_pv, shift=tuple(float(v) for v in (_to - _pv)), dir=[0, -1, 0],
                 group="브라켓 묶음 %d" % (_k + 1), marks="auto", recv=_sps)
s5.cam = (0.0, 0.88, False, None, None, None); s5.camSrc = "fit"

# ── 6 ── 교재 48쪽(새 창고 3): 315프레임 2개를 눕혀 좌우로 나란히, 22브라켓 2개를 각 바깥 끝에서 둘째 열(앞·뒤 줄)에 얹고 아래에서 5볼트 4. 22브라켓은 나사산(너트 없음).
#        둘째 프레임 간격 = 7번 책: 몸체 브라켓(x ∓15)에 왼 프레임 13열 · 오른 프레임 3열이 붙는다 → 중심 ∓40(틈 2)
s6 = A.steps[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 315프레임 2개를 나란히 놓고, 바깥 끝에서 둘째 칸의 앞뒤 구멍에 22브라켓을 얹어 아래에서 5볼트 4개로 조여요. 브라켓의 다른 팔은 뒤쪽에서 위로 서요."
_fL = s6.place("315프레임", np.eye(3), (-40, 2.2, 0), joinOrder=1)
_fR = s6.place_next("315프레임", np.eye(3), "h1", _fL, "h1", np.array((2 * (15 + 25), 0, 0)), joinOrder=1)
_R6 = rot_y(90)   # 눕힌 팔 = 앞뒤(±Z), 세운 팔 = 뒤(-Z) 끝에서 위로
for _f, _col in ((_fL, 2), (_fR, 14)):
    _bf = s6.attach("5볼트", np.diag([1.0, -1.0, -1.0]), {"p1": (_f, "h%d" % _col)}, joinOrder=2)          # 앞 줄
    _bb = s6.attach("5볼트", np.diag([1.0, -1.0, -1.0]), {"p1": (_f, "h%d" % (30 + _col))}, joinOrder=2)   # 뒤 줄
    s6.recv("22브라켓", _R6, {"h1": (_bb, "p1"), "h2": (_bf, "p1")}, dir=[0, 1, 0], against=(_f, "h%d" % (30 + _col)), holeThick=True, joinOrder=1)
s6.cam = (0.0, 0.74, False, None, None, None); s6.camSrc = "fit"

# ── 7 ── 교재 49쪽: 6번 앞 프레임 묶음(창고 3)을 세워(X +90도, 황토 윗면이 앞) 4·5번 브라켓의 앞 팔에 대고, 앞에서 5볼트 4(너트 없음).
#        링: 왼 프레임 13열·오른 3열의 1·3줄(07 확대에서 링 왼쪽/오른쪽 구멍 수로 셈). 세운 22브라켓 팔은 위 모서리에서 앞으로
s7 = A.steps[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 6번 앞 프레임을 세워 황토색 면이 앞을 보게 하고, 왼쪽 프레임 13열과 오른쪽 프레임 3열을 몸체 브라켓에 대고 앞에서 5볼트 4개로 조여요."
_R7 = rot_x(90)
_pv7 = _fL.hole("h28")["pos"]                                   # 왼 프레임 13열 가운데 줄
_h3, _h4 = _br4[0].hole("h3"), _br4[0].hole("h4")                # 5칸(x -15) 브라켓의 앞 팔 구멍 2개
_to7 = (_h3["pos"] + _h4["pos"]) / 2 + np.array((0, 0, (_h3["len"] + _fL.hole("h28")["len"]) / 2))
s7.move_made(Group("앞 프레임", list(A.steps[5].parts)), _R7, pivot=_pv7, shift=tuple(float(v) for v in (_to7 - _pv7)), dir=[0, 0, 1],
             group="앞 프레임", marks="auto", recv=_br4)
for _f, _hs in ((_fL, ("h13", "h43")), (_fR, ("h3", "h33"))):
    for _h in _hs: s7.attach("5볼트", _R7, {"p1": (_f, _h)}, hostPose=True, joinOrder=2)
s7.cam = (0.0, 1.06, False, None, None, None); s7.camSrc = "fit"

# ── 8 ── 교재 49쪽(새 창고 4): 315프레임을 눕혀 1열이 오른쪽(책 글자 거꾸로), 14열 B줄(h29)에 10서포트를 위에서 끼우고 아래에서 너트.
#        "8~10번 2개 만들기" = 한 벌만 만들고 둘째 벌은 10번에서 copy_to_slot
s8 = A.steps[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 315프레임을 1열이 오른쪽에 오게 눕히고, 14열 가운데 줄에 10서포트를 위에서 끼운 뒤 아래에서 너트 1개로 조여요. 8번부터 10번까지는 똑같이 2개 만들어요."
s8.kw["bookMark"] = {"type": "twice", "label": "8~10 2개 만들기"}
_f8 = s8.place("315프레임", rot_y(180), (0, 2.2, 0), joinOrder=1)
_sp8 = s8.attach("10서포트", np.eye(3), {"p1": (_f8, "h29")}, joinOrder=2)
s8.place_rest("너트", np.diag([1.0, -1.0, -1.0]), "h1", _f8, "h29", (0, -1, 0), via=(_sp8, "p1"), recv=True, dir=[0, -1, 0], joinOrder=3)
s8.cam = (0.02, 0.86, False, None, None, None); s8.camSrc = "fit"

# ── 9 ── 교재 49쪽(새 창고 6): 17프레임을 눕혀 1번 구멍이 오른쪽(책 글자 거꾸로), 1번·7번 아래에 30서포트 2(암나사 위),
#        135브라켓 3구 팔(h3~h5)을 위 1~3번에 겹치고 꺾인 팔은 1번 쪽 바깥 아래. 볼트: 은색 5(브라켓 h3+1번), 검정 8(브라켓 h5+3번, 아래 너트), 은색 5(7번).
#        "8~10번 2개 만들기" = 한 벌만 만든다(둘째 벌은 10번 뒤 copy_to_slot)
s9 = A.steps[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 17프레임의 1번과 7번 아래에 30서포트 2개를 대고, 위 1~3번에 135브라켓을 얹어 5볼트 2개와 8볼트 1개, 너트 1개로 조여요."
_y9 = partlib.get("30서포트")["size"][1] + partlib.get("17프레임")["size"][1] / 2   # 서포트 수나사 끝이 바닥
_f17 = s9.place("17프레임", rot_y(180), (0, _y9, 0), joinOrder=1)
_c = np.cos(np.pi / 4)
_Rbr = np.column_stack([(_c, -_c, 0), (-_c, -_c, 0), (0, 0, -1)])   # 3구 팔(h3~h5) 수평, 2구 팔은 +X 끝에서 아래로 45도
_h35 = [h for h in partlib.get("135브라켓")["holes"] if h["id"] == "h3"][0]["len"]
_br9 = s9.place_next("135브라켓", _Rbr, "h3", _f17, "h1", (0, (_h35 + _f17.hole("h1")["len"]) / 2, 0), dir=[0, 1, 0], joinOrder=1)
_b1 = s9.attach("5볼트", np.eye(3), {"p1": (_br9, "h3")}, joinOrder=2)
_b3 = s9.attach("8볼트", np.eye(3), {"p1": (_br9, "h5")}, joinOrder=2)
_b7 = s9.attach("5볼트", np.eye(3), {"p1": (_f17, "h7")}, joinOrder=2)
for _b, _h in ((_b1, "h1"), (_b7, "h7")):
    s9.place_rest("30서포트", np.eye(3), "h1", _f17, _h, (0, -1, 0), via=(_b, "p1"), recv=True, dir=[0, -1, 0], joinOrder=1)
s9.place_rest("너트", np.diag([1.0, -1.0, -1.0]), "h1", _f17, "h3", (0, -1, 0), via=(_b3, "p1"), recv=True, dir=[0, -1, 0], joinOrder=3)
s9.cam = (0.01, 0.96, False, [(-30, -60, 0), (30, 190, 0)], None, None); s9.camSrc = "fit"

# ── 10 ── 교재 50쪽: 9번 받침(창고 6)을 앞뒤축(z)으로 180도 돌려(서포트 수나사 위, 브라켓 왼쪽 위) 8번 315프레임 아래에서 B줄 11칸(h26)·5칸(h20)에 끼우고 위에서 너트 2.
#        "8~10번 한번 더" = 여기서 copy_to_slot(책 오른쪽 칸처럼 두 벌이 앞뒤로 보임)
s10 = A.steps[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 9번 받침을 뒤집어 서포트 수나사가 위로 가게 하고, 315프레임 아래에서 가운데 줄 11칸과 5칸에 끼운 뒤 위에서 너트를 조여요. 8번부터 10번까지 똑같이 2개 만들어요."
s10.kw["bookMark"] = {"type": "twice", "label": "8~10 2개 만들기"}
_sp9 = [q for q in s9.parts if q.n == "30서포트"]                       # 17프레임 1번(돌리면 왼쪽 = 11칸), 7번(5칸)
_g = _sp9[0].peg("p1"); _h = _f8.hole("h26")
_to = _h["pos"] + np.array((0, (_g["len"] - _h["len"]) / 2, 0))          # 돌린 뒤 돌기(+Y) 밑동 = 판 아랫면
_sub = Group("9번 받침", list(s9.parts))
s10.move_made(_sub, rot_z(180), pivot=_g["pos"], shift=tuple(float(v) for v in (_to - _g["pos"])))
_up = (0.0, -float(_sub.lowest()), 0.0)                                   # 받침 바닥이 y=0 이 되게 팔 전체를 올린다(G24)
s10.move_made(Group("8번 팔", list(s8.parts)), np.eye(3), pivot=(0, 0, 0), shift=_up, dir=[0, 1, 0], hover=0.01, group="8번 팔", noGuide=True)
s10.move_made(_sub, np.eye(3), pivot=(0, 0, 0), shift=_up, dir=[0, -1, 0], group="9번 받침", marks="auto")
for _sp, _hid in zip(_sp9, ("h26", "h20")):
    s10.place_rest("너트", np.eye(3), "h1", _f8, _hid, (0, 1, 0), via=(_sp, "p1"), recv=True, dir=[0, 1, 0], joinOrder=3, hostPose=True)
_arm = list(s8.parts) + list(s9.parts) + list(s10.parts)
_sh = np.array((0.0, 0.0, -4 * partlib.get("315프레임")["size"][2]))      # 둘째 벌 = 뒤쪽(책 오른쪽 칸의 위) — 앞에 두면 아래에서 올라오는 받침이 가려진다
_copy = s10.copy_to_slot(Group("8~10번 한 벌", _arm), 4, "팔 둘째 벌", until=10, shift=tuple(float(v) for v in _sh))
for _c, _o in zip(_copy.parts, _arm): _c.p, _c.R = _o.p + _sh, _o.R.copy()   # copy_to_slot 은 옮기기 전 자세(_base)를 복사한다 → 합친 자세로
s10.cam = (0.01, 0.95, False, None, None, None); s10.camSrc = "fit"

# ── 11 ── 교재 50쪽: 팔 2벌(창고 4)을 앞 프레임 양 끝 22브라켓의 앞 팔 위에 얹고 위에서 5볼트 4(팔마다 2개, 너트 없음 = 브라켓 나사산).
#        팔 315프레임은 앞뒤축으로 눕혀 10서포트가 앞쪽 끝, 뒤쪽 끝 가운데 줄 구멍 2개(분홍 링, h16·h18)가 브라켓 h3·h4 에 맞는다. 팔이 브라켓 위(볼트는 위에서, 나사산이 아래)
s11 = A.steps[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 팔 2벌을 서포트가 앞쪽 끝에 오게 놓고, 뒤쪽 끝 구멍 2개를 앞 프레임 양 끝 브라켓에 맞춘 뒤 위에서 5볼트를 2개씩 조여요."
_br11 = sorted([q for q in A.steps[5].parts if q.n == "22브라켓"], key=lambda q: q.p[0])      # 앞 프레임 양 끝(왼, 오)
_dy = _arm[0].p[1] - (_br11[0].hole("h3")["pos"][1] + (_br11[0].hole("h3")["len"] + _arm[0].hole("h16")["len"]) / 2)
# 팔 바닥이 y=0 이므로 팔을 내리지 않고 몸체를 팔 높이까지 올린다(10번과 같은 방식, G24)
s11.move_made(Group("몸체", [q for _s in A.steps[:7] for q in _s.parts]), np.eye(3), pivot=(0, 0, 0), shift=(0, float(_dy), 0), dir=[0, 1, 0], hover=0.01, group="몸체", noGuide=True)
for _set, _br, _side, _nm in ((_arm, _br11[0], -1, "왼팔"), (list(_copy.parts), _br11[1], 1, "오른팔")):
    _f = [q for q in _set if q.n == "315프레임"][0]
    _pv11 = _f.hole("h16")["pos"]                                  # 뒤쪽 끝이 될 가운데 줄 첫 구멍
    _h = _br.hole("h3")
    _to11 = _h["pos"] + np.array((0, (_h["len"] + _f.hole("h16")["len"]) / 2, 0))
    s11.move_made(Group(_nm, _set), rot_y(90), pivot=_pv11, shift=tuple(float(v) for v in (_to11 - _pv11)), dir=[_side, 0, 0],
                  group=_nm, marks="auto", recv=[_br])
    for _hid in ("h16", "h18"): s11.attach("5볼트", np.eye(3), {"p1": (_f, _hid)}, hostPose=True, joinOrder=2)
s11.cam = (-0.02, 0.72, False, [(-170, 40, 0), (170, 40, 0)], None, None); s11.camSrc = "fit"

# ── 12 ── 교재 50쪽: 데코바퀴 2개를 눕혀(축 세로) 양쪽 팔 앞 끝 10서포트에 씌우고 위에서 5볼트 2(너트 없음 = 서포트 암나사).
#        아래 = 육각 홈(서포트), 위 = 볼트 머리 구멍. 바퀴 자세 = 서포트 자세(육각 각도 맞춤)
s12 = A.steps[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 데코바퀴 2개를 양쪽 팔 앞 끝의 10서포트에 씌우고, 위에서 5볼트를 1개씩 조여요."
for _set in (_arm, list(_copy.parts)):
    _sp, _f = _set[_arm.index(_sp8)], _set[_arm.index(_f8)]
    _bt = s12.attach("5볼트", np.eye(3), {"p1": (_sp, "h1")}, hostPose=True, joinOrder=2)
    s12.recv("데코바퀴", _sp.R, {"h1": (_bt, "p1")}, dir=[0, 1, 0], against=(_f, "h29"), holeThick=True, joinOrder=1)
s12.cam = (0.9, 0.94, False, [(-150, 147, 49), (150, 147, 49)], None, None); s12.camSrc = "fit"

# ── 13 ── 교재 51쪽: 작은기어 2개를 DC모터 2개의 축(p1)에 바깥에서 끼운다(책: 축 끝 링 ↔ 기어 구멍 링, 양쪽 모터). 볼트 없음.
s13 = A.steps[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 작은기어 2개를 양쪽 DC모터 축에 바깥에서 끝까지 끼워요."
for _mt in [q for q in A.steps[2].parts if q.n == "DC모터"]:
    _d = np.sign(_mt.peg("p1")["dir"][0])   # +1 = +X 쪽 모터
    s13.recv("작은기어", rot_z(-90 * _d), {"h1": (_mt, "p1")}, dir=[float(_d), 0, 0], joinOrder=1)
s13.cam = (1.44, 0.98, False, None, None, None); s13.camSrc = "fit"

# ── 14 ── 교재 51쪽(새 창고 5): 큰기어 2벌. 큰기어 육각 구멍에 15서포트(육각 몸통, 수나사 위) → 수나사에 39브라켓 아랫판 가운데 열 맨 앞 줄 구멍(h8, 분홍 원) → 링크너트.
#        날개 3구는 뒤 끝에서 위(기어 반대쪽)로 선다(책 왼쪽 칸: 날개 구멍은 둥글고 아랫판 구멍은 납작). 15번에서 날개가 메인프레임 밑으로 들어간다.
#        간격: 큰기어 9(서포트 몸통 15 중) — 16번에서 서포트 끝에 와셔, 작은바퀴 육각 보스가 서포트를 감싼다
s14 = A.steps[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 큰기어 가운데 육각 구멍에 15서포트를 끼우고, 수나사에 39브라켓과 링크너트를 끼워요. 링크너트는 꽉 조인 다음 기어가 잘 돌 수 있게 약간만 풀어요(너무 많이 풀면 바퀴가 휘어져요). 같은 것을 2개 만들어요."
_Rs14 = rot_x(180)   # 서포트 수나사가 위
_sc = partlib.get("15서포트"); _sh, _sp14 = _sc["holes"][0], _sc["pegs"][0]
_shoulder = np.array(_sp14["pos"], float) - np.array(_sp14["dir"], float) * _sp14["len"] / 2   # 서포트 몸통 끝(수나사 뿌리) — 큰기어 윗면에 맞춘다
_off14 = _Rs14 @ (np.array(_sh["pos"], float) - _shoulder) + np.array((0, partlib.get("큰기어")["holes"][0]["len"] / 2, 0))
_W14 = partlib.get("큰기어")["size"][0] * 1.25   # 두 벌 간격(책: 좌우 나란히)
_sps14 = [s14.place("15서포트", _Rs14, (-_W14 / 2, _sc["size"][1] / 2, 0), joinOrder=1)]
_sps14.append(s14.place_next("15서포트", _Rs14, "h1", _sps14[0], "h1", (_W14, 0, 0), joinOrder=1))
for _s in _sps14:
    _g = s14.place_next("큰기어", np.eye(3), "h1", _s, "h1", -_off14, dir=[0, -1, 0], joinOrder=2)
    _pg = _s.peg("p1"); _bl14 = next(h["len"] for h in partlib.get("39브라켓")["holes"] if h["id"] == "h8")
    # faceMarks(화살표 끝) = 구멍 윗면 — 1mm 판이라 돌기 끝 기준이면 화살표 끝이 구멍 축에서 벗어난다
    s14.recv("39브라켓", rot_y(90), {"h8": (_s, "p1")}, dir=[0, 1, 0], joinOrder=3, thick=_bl14, faceMarks=[rnd(_pg["pos"] - _pg["dir"] * (_pg["len"] / 2 - _bl14))])
    _br = s14.parts[-1]
    # place_rest 는 ㄱ자 브라켓의 날개 높이를 면으로 읽고 recv(against) 는 너트를 판 속에 묻어서, 두께를 부품 구멍 길이에서 계산해 놓는다
    _nl, _bl = partlib.get("링크너트")["holes"][0]["len"], _br.hole("h8")["len"]
    s14.place_next("링크너트", np.eye(3), "h1", _br, "h8", (0, (_bl + _nl) / 2, 0), recv=True, thick=_nl, marks=[rnd(_s.peg("p1")["pos"] + _s.peg("p1")["dir"] * _s.peg("p1")["len"] / 2)], dir=[0, 1, 0], joinOrder=4)
s14.cam = (0.06, 0.95, False, [(-125, 45, 0), (125, 45, 0)], None, None); s14.camSrc = "fit"

# ── 15 ── 교재 51쪽: 큰기어 2벌(창고 5)을 메인프레임 뒤쪽 양 끝에 붙인다. 39브라켓 날개를 판 밑 x ±55 열, 뒤 끝 두 줄(z −35·−25)에 대고 위에서 5볼트 4(너트 없음 = 브라켓 나사산).
#        날개 끝 구멍 2개(h10·h12, 간격 10) ↔ 판 링 2개. 큰기어는 판 바깥, 서포트는 안쪽. 큰기어 중심 높이 = 모터 축(판 밑 15.5)
s15 = A.steps[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 큰기어 2벌의 브라켓 날개를 메인프레임 뒤쪽 양 끝 밑에 대고, 위에서 5볼트를 2개씩 조여요. 큰기어가 작은기어에 맞물려요."
_mf = A.steps[0].parts[0]
_mp, _mR = stepchecks.pose_at(A, _mf, 15)
_mh = {h["id"]: np.array(_mp) + np.array(_mR) @ np.array(h["pos"], float) for h in partlib.get("메인프레임")["holes"]}
_at = lambda x, z: min(_mh, key=lambda i: abs(_mh[i][0] - x) + abs(_mh[i][2] - z))
for _k, _side, _nm in ((0, -1, "왼 큰기어"), (1, 1, "오른 큰기어")):
    _set = [_sps14[_k]] + [q for q in s14.parts if q.n in ("큰기어", "39브라켓", "링크너트") and np.sign(q.p[0]) == _side]
    _br = next(q for q in _set if q.n == "39브라켓")
    _R15 = np.column_stack(((0, 0, _side), (-_side, 0, 0), (0, -1, 0)))   # 14번 +y(서포트 수나사) → 안쪽, 14번 −z(날개) → 위
    _h10 = _br.hole("h10")
    _fid = _at(55 * _side, -30 + 5 * _side)
    _to = _mh[_fid] - np.array((0, (_h10["len"] + partlib.get("메인프레임")["holes"][0]["len"]) / 2, 0))
    s15.move_made(Group(_nm, _set), _R15, pivot=_h10["pos"], shift=tuple(float(v) for v in (_to - _h10["pos"])), dir=[_side, 0, 0],
                  group=_nm, marks="auto", recv=[_mf])
    for _z in (-35, -25): s15.attach("5볼트", np.eye(3), {"p1": (_mf, _at(55 * _side, _z))}, hostPose=True, joinOrder=2)
import moves_meta as mv
for _sg in [q for q in s13.parts if q.n == "작은기어"]:   # 톱니 엇갈림: 작은기어를 반 피치 돌린다(큰기어는 육각 서포트에 물려 못 돌림)
    _bg = next(q for q in s14.parts if q.n == "큰기어" and np.sign(q.p[0]) == np.sign(_sg.p[0]))
    _bp, _bR = stepchecks.pose_at(A, _bg, 15)
    _sg.R = mv.mesh_gear(_sg.R, _sg.p, _bR, _bp)[0]
s15.cam = (-3.13, 0.57, False, [(-215, 40, -30), (215, 40, -30)], None, None); s15.camSrc = "fit"

# ── 16 ── 교재 52쪽: 큰기어 밖으로 나온 15서포트 끝에 서포트 와셔 → 작은바퀴 → 5볼트, 양쪽 바깥에서. 자리는 전부 부품 연결점에서 계산한다:
#        와셔는 서포트 끝(구멍 h1 끝면), 작은바퀴는 바깥 원판 안쪽 면(작은 구멍 h2 아래 면)이 와셔에 닿고 육각 보스가 서포트를 감싼다, 5볼트는 바퀴 가운데 구멍으로 서포트 암나사에
s16 = A.steps[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 큰기어 밖으로 나온 서포트 끝에 서포트 와셔와 작은바퀴를 끼우고 5볼트를 1개씩 조여요. 양쪽 똑같이 해요."
import copy as _cp
_h2 = next(h for h in partlib.get("작은바퀴")["holes"] if h["id"] == "h2"); _under = _h2["pos"][1] - _h2["len"] / 2
_wt = partlib.get("서포트 와셔")["holes"][0]["len"]
for _sup in _sps14:
    _h = _cp.copy(_sup); _h.p, _h.R = (np.array(v, float) for v in stepchecks.pose_at(A, _sup, 16))   # 15번에서 옮긴 자세. 도구한계: place_next 에 hostPose 가 없어 pose_at 으로 읽는다
    _out = np.round(_h.R @ (0.0, 1.0, 0.0), 6); _Rw = rot_z(-90 * np.sign(_out[0])); _sl = _h.hole("h1")["len"]
    _wa = s16.place_next("서포트 와셔", _Rw, "h1", _h, "h1", _out * (_sl + _wt) / 2, dir=_out.tolist(), joinOrder=1)
    _wl = s16.place_next("작은바퀴", _Rw, "h1", _wa, "h1", _out * (_wt / 2 - _under), dir=_out.tolist(), joinOrder=2)
    s16.attach("5볼트", _Rw, {"p1": (_wl, "h1")}, joinOrder=3)
s16.cam = (3.14, 0.6, False, [(-215, 40, -30), (215, 40, -30)], None, None); s16.camSrc = "fit"

# ── 17 ── 교재 52쪽: 건전지 케이스(날개가 위, 몸통은 아래)를 20서포트 4개(2번) 위에 놓고 그 날개 위에 메인보드1 날개를 겹쳐, 위에서 8볼트 4(너트 없음 = 서포트 암나사).
#        방향(책 17 오른쪽 칸·18·완성): 메인보드 버튼 쪽(로컬 +z)과 케이스 전원선 면(로컬 +z) 모두 뒤(-Z). 겹친 날개 2+2 라 8볼트
s17 = A.steps[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 건전지 케이스를 날개가 위로 가게 20서포트 4개 위에 놓고, 그 위에 메인보드를 겹친 뒤 8볼트 4개를 위에서 조여요. 전원선과 버튼 쪽은 뒤를 향해요. 리모컨 모드는 1번이에요."
_sup17 = []
for _q in [q for q in s2.parts if q.n == "20서포트"]:
    _h = _cp.copy(_q); _h.p, _h.R = (np.array(v, float) for v in stepchecks.pose_at(A, _q, 17)); _sup17.append(_h)   # 도구한계: place_next 에 hostPose 가 없어 pose_at 으로 읽는다
_sup17.sort(key=lambda q: (round(float(q.p[0])), float(q.p[2])))   # [0] = -X 뒤
_hl = lambda n, i: next(h["len"] for h in partlib.get(n)["holes"] if h["id"] == i)
_case = s17.place_next("건전지 케이스", rot_x(180), "h1", _sup17[0], "h1", (0, (_sup17[0].hole("h1")["len"] + _hl("건전지 케이스", "h1")) / 2, 0), dir=[0, 1, 0], joinOrder=1)
_mb = s17.place_next("메인보드1", rot_y(180), "h1", _case, "h14", (0, (_hl("건전지 케이스", "h14") + _hl("메인보드1", "h1")) / 2, 0), dir=[0, 1, 0], joinOrder=2)
for _h in ("h1", "h13", "h14", "h26"): s17.attach("8볼트", np.eye(3), {"p1": (_mb, _h)}, joinOrder=3)
# 전원선 = 짧은 토막만(케이스 뒤 면). 모드 불(리모컨 모드 1번) = 메타 메인보드 1번 칸(부품사전: x -15.5, z -15.5, 높이 6.3 — cable3_meta.mode_mark 는 큐보 좌표)
_on17 = lambda q, v: [round(float(a), 2) for a in q.p + q.R @ np.array(v, float)]
s17.kw["bands"] = [
    {"pts": [_on17(_case, v) for v in ((0, 0, 35.5), (0, 0.5, 41.0), (1.0, 2.0, 46.0))], "closed": False, "r": 1.2, "color": 0x111111, "follow": "17:%d" % s17.parts.index(_case)},
    {"pts": [_on17(_mb, (-15.5 + d, 6.3, -15.5)) for d in (-1.6, 1.6)], "closed": False, "r": 1.45, "color": 0x29a9e0, "follow": "17:%d" % s17.parts.index(_mb)}]
s17.cam = (2.72, 0.67, False, None, None, None); s17.camSrc = "fit"

# ── 18 ── 교재 53쪽: 새 부품 없이 케이블만. 양 끝 잭 + 짧은 선(긴 중간 선은 그리지 않는다), 같은 짝은 같은 색 띠.
#        로봇 앞 = +Z(팔) → 로봇 왼쪽 = +X. 보드 인쇄 L(로컬 x -21.5)이 +X, R(+21.5)이 -X. 검정 선이 위(평평한 보드라 책 그림의 위 = 버튼 쪽 = 보드 로컬 +z)
_line = lambda P, r, c: {"pts": [[round(float(v), 2) for v in p] for p in P], "closed": False, "r": r, "color": c}
def _round(P, n=6):                                                # 꺾은 점을 부드럽게
    Q = [P[0]] + P + [P[-1]]
    return [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]) for t in np.linspace(0, 1, n, endpoint=False)] + [P[-1]]
BLK, WHT, L_C, R_C, PW_C = 0x111214, 0xeee3c0, 0xef4444, 0x38a3ff, 0xff2d75   # 짝 띠 색: 왼쪽 모터 빨강 · 오른쪽 모터 파랑 · 전원
_v = lambda q, x, y, z: q.p + q.R @ np.array((x, y, z), float)
_tie = lambda c, u, h, r, col: _line([c - u * h, c + u * h], r, col)   # 색 띠 = 핀 줄 방향 u 로, 핀 수만큼만
_mos = []
for _q in [q for q in A.steps[2].parts if q.n == "DC모터"]:
    _h = _cp.copy(_q); _h.p, _h.R = (np.array(v, float) for v in stepchecks.pose_at(A, _q, 18)); _mos.append(_h)
_mo_l, _mo_r = max(_mos, key=lambda q: q.p[0]), min(_mos, key=lambda q: q.p[0])
_mode1 = dict(s17.kw["bands"][1]); _mode1["follow"] = "17:%d" % s17.parts.index(_mb)
cables = [_mode1]
for _lx, _mo, _col in ((-21.5, _mo_l, L_C), (21.5, _mo_r, R_C)):
    _s = 1 if _lx > 0 else -1                                      # 선은 보드 바깥쪽으로 휜다
    for _z, _c, _d in ((-6.4, BLK, 0.0), (-8.6, WHT, 2.0)):       # 로컬 +z = 버튼 쪽(위) → 검정
        cables.append(_line(_round([_v(_mb, _lx + _s * x, y, _z - dz) for x, y, dz in ((0, 11.5, 0), (5 + _d, 15.5 + _d, 0), (12 + _d, 16 + _d, 1), (18 + _d, 12 + _d, 4))]), 0.9, _c))
    cables.append(_line([_v(_mb, _lx, 6.4, -7.5), _v(_mb, _lx, 11.5, -7.5)], 2.4, BLK))   # 꽂힌 2핀 플러그
    cables.append(_tie(_v(_mb, _lx + _s * 1.8, 13, -7.5), _mb.R[:, 2], 2.4, 1.8, _col))
    cables.append(_tie(_v(_mo, 27.0, -14.0, 0.0), _mo.R[:, 2], 2.6, 1.8, _col))           # 모터 부품의 선 토막 끝에 같은 색 띠
for _q, _loc, _way in ((_mb, (-16.5, 1.5, 35.5), ((0, 0), (4, 1), (6, 7), (6, 13))), (_case, (0, 0, 35.5), ((0, 0), (4, -1), (6, -6), (6, -11)))):   # 전원: 건전지 케이스 뒤 면 ↔ 메인보드 BAT 잭
    _j = _v(_q, *_loc); _out = _q.R @ np.array((0.0, 0.0, 1.0)); _end = _j + _out * 6
    _P = [_end + _out * a + np.array((0.0, b, 0.0)) for a, b in _way]
    cables += [_line([_j, _end], 2.4, BLK), _line(_round(_P), 1.2, BLK)]
    cables.append(_tie(_P[-1] - (_P[-1] - _P[-2]) * 0.6, _q.R[:, 0], 1.1, 1.7, PW_C))   # 잭 핀 줄(가로) 폭만
s18 = A.steps[17]                                                   # 새 부품이 없는 번호 — noPart 는 그대로 둔다
s18.note = "[교재 18] 전원 케이블을 연결하고, 왼쪽 DC모터 선은 메인보드 왼쪽(L) 커넥터, 오른쪽 DC모터 선은 오른쪽(R) 커넥터에 검정색 선이 위(버튼 쪽)로 오게 꽂아요.\n※ DC모터 케이블 방향주의"
s18.kw["bands"] = cables; s18.kw["madeNoPart"] = True
s18.cam = (0.67, 0.9, False, [(x, y, z) for x in (-75, 75) for y in (60, 125) for z in (-45, 45)], None, None); s18.camSrc = "eye"   # 00·18 책 그림은 같은 시점 — 00.jpg 점 6개 PnP: theta 0.665·phi 0.905(3.7px)
A.meta["finalBands"] = list(cables)
A.meta["finalSlot"] = 0

# 04 창고 정리: 책 그림에 안 보이는 앞 창고 번호는 숨기고(hideMade), 합쳐서 보이는 번호는 showMade
for _k, _ms, _nm in ((4, range(1, 4), "1~3번 몸체"), (6, range(1, 6), "1~5번 몸체"), (8, range(1, 8), "1~7번 몸체"),
                     (9, range(1, 9), "1~8번 조립"), (10, range(1, 8), "1~7번 몸체"), (14, range(1, 14), "1~13번 몸체")):
    A.steps[_k - 1].kw["hideMade"] = {str(_m): _nm for _m in _ms}
for _k, _ms in ((5, [4]), (7, [6]), (10, [9]), (11, [8, 9, 10]), (15, [14])): A.steps[_k - 1].kw["showMade"] = _ms
import moves_meta as mv; mv.auto_hover(A)   # 결합 전 띄움 거리
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 모든 번호 바닥 위로(G24)
import stepchecks_meta; stepchecks_meta.apply(A, "met04")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.meta["lift"]["18"] = A.meta["lift"]["19"] = float(np.ceil(-asmlib._view_low(A, 18)[0] - 1e-9))   # 18번·완성 = 띄운 부품이 없으므로 다 붙은 로봇이 바닥에 서는 높이
print("lift", {k: A.meta["lift"].get(k) for k in ("17", "18", "19")})
for _q in A.steps[2].parts:   # 3번 너트는 볼트 끝(안쪽)에서 제 길이+여유만큼만 — auto_hover 의 '순서 쌓기'가 반대편 모터(같은 방향으로 뜸) 바깥까지 밀어 123mm 떠 반대편을 뚫는다
    if _q.n == "너트": _q.extra["hover"] = round(mv._len_along(_q, mv._v(_q.extra["dir"])) + mv.auto_hover.__defaults__[0], 1)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met04_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met04_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
