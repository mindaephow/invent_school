# 메타 1권 복싱로봇 알리(교재 99~107쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 26개 종류):
#   메인프레임 1
#   22브라켓 4
#   23브라켓 4
#   5볼트 26
#   8볼트 18
#   너트 30
#   DC모터 2
#   작은기어 2
#   큰기어 2
#   15서포트 2
#   39브라켓 2
#   링크너트 2
#   작은바퀴 2
#   10서포트 6
#   서포트 와셔 2
#   30서포트 2
#   111프레임 2
#   20서포트 4
#   315프레임 2
#   17프레임 4
#   데코바퀴 2
#   링크볼트 6
#   115프레임 4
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

A = Asm("met-1-met08", "복싱로봇 알리", "교재 99~107쪽 · 복싱로봇 알리 (1~24단계)", camera={"target": [0, 25, 0], "radius": 380, "theta": -1.0, "phi": 1.25},
        listNote="리모컨은 조립하지 않는 부품이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met08_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met08_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 99, 2: 99, 3: 99, 4: 100, 5: 100, 6: 100, 7: 101, 8: 101, 9: 101, 10: 102, 11: 102, 12: 102, 13: 103, 14: 103, 15: 103, 16: 104, 17: 104, 18: 104, 19: 105, 20: 105, 21: 105, 22: 106, 23: 106, 24: 107}
_USED = {1: '메인프레임 1, 22브라켓 2, 23브라켓 2, 5볼트 4, 8볼트 4, 너트 4', 2: 'DC모터 2, 5볼트 2, 8볼트 2, 너트 2', 3: '작은기어 2', 4: '큰기어 2, 15서포트 2, 39브라켓 2, 링크너트 2', 5: '5볼트 4', 6: '작은바퀴 2, 10서포트 2, 너트 2', 7: '서포트 와셔 2, 5볼트 2', 8: '30서포트 2, 5볼트 2', 9: '22브라켓 2, 5볼트 4', 10: '111프레임 2, 20서포트 2, 5볼트 2, 너트 2', 11: '5볼트 4', 12: '23브라켓 2, 8볼트 4, 너트 4', 13: '10서포트 2, 너트 2', 14: '315프레임 1, 17프레임 2, 10서포트 1, 20서포트 1, 8볼트 2, 너트 4', 15: '데코바퀴 1, 5볼트 1', 16: '링크볼트 1', 17: '115프레임 2, 링크볼트 2', 18: '315프레임 1, 17프레임 2, 10서포트 1, 20서포트 1, 8볼트 2, 너트 4', 19: '데코바퀴 1, 5볼트 1', 20: '링크볼트 1', 21: '115프레임 2, 링크볼트 2', 22: '건전지 케이스 1, 너트 2', 23: '메인보드1 1, 8볼트 4, 너트 4', 24: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 2, 5: 1, 6: 3, 7: 1, 8: 1, 9: 1, 10: 4, 11: 1, 12: 1, 13: 1, 14: 5, 15: 5, 16: 1, 17: 1, 18: 6, 19: 6, 20: 1, 21: 1, 22: 1, 23: 1, 24: 1}
_HIST = {4: '새 묶음: 큰기어 축을 따로 만들어요', 5: '큰기어 묶음(창고 2)을 몸체(창고 1)에 합쳐요', 6: '새 묶음: 바퀴를 따로 준비해요', 7: '바퀴 묶음(창고 3)을 몸체(창고 1)에 합쳐요', 10: '새 묶음: 발 받침을 따로 만들어요', 11: '발 받침(창고 4)을 몸체(창고 1)에 합쳐요', 14: '새 묶음: 팔 하나를 따로 만들어요', 16: '팔(창고 5)을 몸체(창고 1)에 합쳐요', 18: '새 묶음: 반대쪽 팔을 따로 만들어요', 20: '반대쪽 팔(창고 6)을 몸체(창고 1)에 합쳐요'}
for _n in range(1, 25):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# ── 1 ── 교재 99쪽 1번: 메인프레임에 22브라켓 2(x=-25)·23브라켓 2(x=+25). 가로 다리 구멍 2곳은 z 방향(±15·±25), 세로 다리는 바깥(±z) 끝에서 위로.
#   볼트는 아래에서 위로: 22 = 5볼트(나사 구멍, 너트 없음), 23 = 8볼트 + 윗면 너트. 링 자리는 책 그림의 평면 변환(구멍 71개 일치)으로 읽었다.
s1 = A.steps[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 메인프레임 위에 22브라켓 2개와 23브라켓 2개를 세워요. 아래에서 볼트를 넣고, 23브라켓은 너트로 조여요."
s1.cam = (0.67, 0.80, False, None, None, None); s1.camSrc = "fit"
base = s1.place("메인프레임", np.eye(3), (0, 1, 0))   # 부품은 양면 금색(사용자 2026-12-30) — 책 1번의 검정 바탕과 색만 다르다
# (브라켓 회전: 모델 +x = 세로 다리 쪽 → 뒤(-z) 두 곳 Ry(90), 앞(+z) 두 곳 Ry(-90))
for _br, _bolt, _R, _h_out, _h_in in (("22브라켓", "5볼트", Ry(90), "h95", "h82"), ("22브라켓", "5볼트", Ry(-90), "h17", "h30"),
                                      ("23브라켓", "8볼트", Ry(90), "h101", "h88"), ("23브라켓", "8볼트", Ry(-90), "h23", "h36")):
    _b1 = s1.attach(_bolt, Rx(180), {"p1": (base, _h_out)}, joinOrder=2)
    _b2 = s1.attach(_bolt, Rx(180), {"p1": (base, _h_in)}, joinOrder=2)
    s1.recv(_br, _R, {"h1": (_b1, "p1"), "h2": (_b2, "p1")}, dir=[0, 1, 0], against=(base, _h_out), holeThick=True, joinOrder=1)
    if _br == "23브라켓":
        for _b in (_b1, _b2): s1.recv("너트", np.eye(3), {"h1": (_b, "p1")}, joinOrder=3)

# ── 04 창고 정리(1차): 번호 화면에서 숨길 앞 창고 번호 / 합쳐서 보이는 번호 (책 4~21번 그림) ──
_HIDE = {4: range(1, 4), 6: range(1, 6), 10: range(1, 10), 14: range(1, 14), 15: range(1, 14), 18: range(1, 18), 19: range(1, 18)}
_SHOW = {5: [4], 7: [6], 11: [10], 16: [14, 15], 20: [18, 19]}
for _n, _js in _HIDE.items(): A.steps[_n - 1].kw["hideMade"] = {str(_j): "창고 %d" % _SLOT[_j] for _j in _js}
for _n, _js in _SHOW.items(): A.steps[_n - 1].kw["showMade"] = _js

# ── 2 ── 교재 99쪽 2번 "01번 뒤집기": 1번 조립을 x 축으로 180° 뒤집어 브라켓이 아래(흰 볼트의 22브라켓은 그대로 -X). DC모터 2개를 앞(+Z)·뒤(-Z) 세로 다리 바깥면에 귀를 댄다.
#   책 분홍 링 = 귀 가운데 구멍(x=±25) ↔ 세로 다리의 판에서 가장 먼 구멍(22 = h4, 23 = h5, 판에서 15.5mm). 모터 선·축 치우침은 둘 다 -X, 뒤 모터는 앞 모터를 x 축으로 180° 돌린 자세.
#   -X 귀 = 5볼트(22브라켓 나사산, 너트 없음), +X 귀 = 8볼트 + 너트(다리 안쪽).
import copy, violations_meta as violations, partlib_meta as partlib
def cols(x, y, z): return np.column_stack([x, y, z]).astype(float)
X = np.array([1.0, 0, 0]); Z = np.array([0, 0, 1.0])
s2 = A.steps[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 1번 조립을 뒤집고, 앞뒤 브라켓에 DC모터 2개를 대요. 왼쪽 귀(사진에서 흰 볼트 쪽)는 5볼트로, 오른쪽 귀는 8볼트와 너트로 고정해요."
s2.move_made(Group("1번 조립", list(s1.parts)), np.diag([1, -1, -1]), pivot=(0, 1, 0), dir=[0, 1, 0], hover=0.01, group="1번 조립 뒤집기", noGuide=True)
s2.kw["bookMark"] = {"type": "flip", "label": "1 뒤집기"}
def drawn(q):   # 뒤집어 놓은 뒤의 자세(2번 화면)
    c = copy.copy(q); c.p, c.R = (np.array(v, float) for v in violations._drawn_pose(A, q, 2)); return c
_ear = next(h for h in partlib.get("DC모터")["holes"] if h["id"] == "h7")["len"]
for _front in (True, False):
    O = Z if _front else -Z                                    # O = 모터가 바깥으로 나가는 쪽
    br = {n: drawn(next(q for q in s1.parts if q.n == n and float(drawn(q).p @ O) > 0)) for n in ("22브라켓", "23브라켓")}
    R_m = cols(-X, O, np.cross(-X, O))                         # 모터: 육각 축 바깥, 선·축 치우침 -X
    mo = s2.place_next("DC모터", R_m, "h7", br["22브라켓"], "h4", offset=tuple(float(v) for v in O * (br["22브라켓"].hole("h4")["len"] + _ear) / 2),
                       dir=[float(v) for v in O], joinOrder=1)
    R_b = cols(X, O, np.cross(X, O))                           # 볼트: 머리 바깥
    s2.attach("5볼트", R_b, {"p1": (mo, "h7")}, joinOrder=2)
    bl = s2.attach("8볼트", R_b, {"p1": (mo, "h6")}, joinOrder=2)
    s2.recv("너트", cols(X, -O, np.cross(X, -O)), {"h1": (bl, "p1")}, dir=[float(v) for v in -O], against=(br["23브라켓"], "h5"), holeThick=True, joinOrder=3)
s2.cam = (0.0, 1.13, False, None, None, None); s2.camSrc = "fit"

# ── 3 ── 교재 99쪽 3번: 작은기어 2개를 DC모터 2개의 육각 축(p1)에 바깥에서 끼운다(분홍 링 = 축 끝 ↔ 기어 구멍). 앞(+Z) 모터는 앞에서, 뒤(-Z) 모터는 뒤에서. 볼트 없음.
s3 = A.steps[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 작은기어 2개를 앞뒤 DC모터의 육각 축에 바깥에서 끝까지 끼워요."
for _mt in [q for q in s2.parts if q.n == "DC모터"]:
    _d = float(np.sign(_mt.peg("p1")["dir"][2]))   # +1 = 앞(+Z) 모터
    s3.recv("작은기어", rot_x(90 * _d), {"h1": (_mt, "p1")}, dir=[0, 0, _d], joinOrder=1)
s3.cam = (-0.0, 0.96, False, None, None, None); s3.camSrc = "fit"

# ── 4 ── 교재 100쪽 4번(새 창고 2): 큰기어 2벌을 좌우로. 큰기어 육각 구멍에 15서포트(육각 몸통, 수나사 위) → 수나사에 39브라켓 9구 면의 가운데 열 · 날개에서 먼 줄(h8, 분홍 원) → 링크너트. 볼트 없음.
#        날개 3구는 뒤(-Z)에서 위로 선다(5번에서 날개 끝 구멍 2개가 판 11·12줄 밑에 댄다). 서포트 몸통 끝(수나사 뿌리)을 큰기어 윗면에 맞춘다(부품 연결점 계산).
s4 = A.steps[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 큰기어 가운데 육각 구멍에 15서포트를 끼우고, 수나사에 39브라켓을 걸고 링크너트를 끼워요. 링크너트는 꽉 조인 다음 기어가 잘 돌 수 있게 약간 풀어요(너무 많이 풀면 바퀴가 휘어져요). 같은 것을 2개 만들어요."
_R4 = rot_x(180)   # 서포트 수나사가 위
_sc = partlib.get("15서포트"); _sh, _sp = _sc["holes"][0], _sc["pegs"][0]
_shoulder = np.array(_sp["pos"], float) - np.array(_sp["dir"], float) * _sp["len"] / 2   # 서포트 몸통 끝(수나사 뿌리)
_off4 = _R4 @ (np.array(_sh["pos"], float) - _shoulder) + np.array((0, partlib.get("큰기어")["holes"][0]["len"] / 2, 0))
_W4 = partlib.get("큰기어")["size"][0] * 1.5   # 두 벌 간격(책: 좌우 나란히)
_sps4 = [s4.place("15서포트", _R4, (-_W4 / 2, _sc["size"][1] / 2, 0), joinOrder=1)]
_sps4.append(s4.place_next("15서포트", _R4, "h1", _sps4[0], "h1", (_W4, 0, 0), joinOrder=1))
for _s in _sps4:
    s4.place_next("큰기어", np.eye(3), "h1", _s, "h1", -_off4, dir=[0, -1, 0], joinOrder=2)
    _pg = _s.peg("p1"); _bl4 = next(h["len"] for h in partlib.get("39브라켓")["holes"] if h["id"] == "h8")
    s4.recv("39브라켓", rot_y(90), {"h8": (_s, "p1")}, dir=[0, 1, 0], joinOrder=3, thick=_bl4, faceMarks=[rnd(_pg["pos"] - _pg["dir"] * (_pg["len"] / 2 - _bl4))])
    _br = s4.parts[-1]
    _nl, _bl = partlib.get("링크너트")["holes"][0]["len"], _br.hole("h8")["len"]
    s4.place_next("링크너트", np.eye(3), "h1", _br, "h8", (0, (_bl + _nl) / 2, 0), recv=True, thick=_nl, marks=[rnd(_pg["pos"] + _pg["dir"] * _pg["len"] / 2)], dir=[0, 1, 0], joinOrder=4)
s4.cam = (0.0, 0.67, False, [(-105, 45, 0), (105, 45, 0)], None, None); s4.camSrc = "fit"

# ── 5 ── 교재 100쪽 5번: 큰기어 2벌(창고 2)을 메인프레임 -X 끝 양옆 밑에 댄다. 39브라켓 날개를 판 밑 x -45·-35 열, 양옆 바깥 줄(z ±35)에 대고 위에서 5볼트 4(너트 없음 = 브라켓 나사산).
#        날개 끝 구멍 2개(h10·h12, 간격 10) ↔ 판 구멍 2개. 큰기어는 판 바깥, 서포트 황동 끝이 바깥. 큰기어 중심 높이 = 모터 축(판 밑 15.5), 작은기어와 중심 거리 31.
#        ⚠ 책 5번 왼쪽 칸 링은 끝 두 줄(x -55·-45)에 찍혀 있지만 오른쪽 칸·7번의 조인 볼트는 x -45·-35 이고, -55·-45 면 중심 거리 41 로 기어가 안 맞물린다 → 완성 그림을 따른다.
import stepchecks_meta, moves_meta as mv
s5 = A.steps[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 큰기어 2벌의 브라켓 날개를 메인프레임의 모터 선이 나온 쪽 끝 양옆 밑에 대고, 위에서 5볼트를 2개씩 조여요. 큰기어가 작은기어에 맞물려요."
_mf = A.steps[0].parts[0]
_mp, _mR = stepchecks_meta.pose_at(A, _mf, 5)
_mh = {h["id"]: np.array(_mp) + np.array(_mR) @ np.array(h["pos"], float) for h in partlib.get("메인프레임")["holes"]}
_at = lambda x, z: min(_mh, key=lambda i: abs(_mh[i][0] - x) + abs(_mh[i][2] - z))
for _sup, _side, _nm in zip(_sps4, (-1, 1), ("왼 큰기어", "오른 큰기어")):   # 4번의 x<0 벌 = 화면 왼쪽 = -Z
    _set = [_sup] + [q for q in s4.parts if q.n in ("큰기어", "39브라켓", "링크너트") and np.sign(q.p[0]) == np.sign(_sup.p[0])]
    _br = next(q for q in _set if q.n == "39브라켓")
    _R5 = cols((-_side, 0, 0), (0, 0, -_side), (0, -1, 0))   # 4번 +y(서포트 수나사) → 안쪽, 4번 -z(날개) → 위
    _h10 = _br.hole("h10")
    _fid = _at(-40 - 5 * _side, 35 * _side)
    _to = _mh[_fid] - np.array((0, (_h10["len"] + partlib.get("메인프레임")["holes"][0]["len"]) / 2, 0))
    s5.move_made(Group(_nm, _set), _R5, pivot=_h10["pos"], shift=tuple(float(v) for v in (_to - _h10["pos"])), dir=[-1, 0, 0],   # 책 5번 왼쪽 칸: 판 -X 끝 바깥에서 같은 z 로 들어온다
                 group=_nm, marks="auto", recv=[_mf])
    for _x in (-45, -35): s5.attach("5볼트", np.eye(3), {"p1": (_mf, _at(_x, 35 * _side))}, hostPose=True, joinOrder=2)
import copy as _cp
for _sg in [q for q in s3.parts if q.n == "작은기어"]:   # 톱니 엇갈림: 작은기어를 자기 축으로 돌린다(큰기어는 육각 서포트에 물려 못 돌림). 메타 작은기어는 이 가운데가 로컬 +x 에서 9.75°(STL 측정)
    _bg = next(q for q in s4.parts if q.n == "큰기어" and np.sign(stepchecks_meta.pose_at(A, q, 5)[0][2]) == np.sign(_sg.p[2]))
    _bp, _bR = stepchecks_meta.pose_at(A, _bg, 5)
    _off = rot_y(9.75)
    _sg.R = mv.mesh_gear(_sg.R @ _off, _sg.p, _bR, _bp)[0] @ _off.T
s5.cam = (-1.63, 0.70, False, None, None, None); s5.camSrc = "fit"

# ── 6 ── 교재 100쪽 6번(새 창고 3): 작은바퀴 2개를 평평한 면(+y)이 위로 좌우에 눕히고, 12시(-Z) 쪽 작은 구멍(h5)에 10서포트 수나사를 위에서 꽂은 뒤
#        아래(가운데 보스가 나온 오목한 면)에서 너트를 끼운다. 간격 48 = 책 그림(바퀴 지름 42 + 좁은 틈).
s6 = A.steps[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 작은바퀴 2개를 평평한 면이 위로 눕히고, 작은 구멍 1곳에 10서포트를 위에서 꽂은 다음 아래에서 너트를 조여요. 같은 것을 2개 만들어요."
_wheels = [s6.place("작은바퀴", rot_y(-90), (-24, 4.5, 0))]
_wheels.append(s6.place_next("작은바퀴", rot_y(-90), "h1", _wheels[0], "h1", (48, 0, 0)))
for _w in _wheels:
    _sp6 = s6.attach("10서포트", np.eye(3), {"p1": (_w, "h5")}, joinOrder=1)
    # 도구한계: place_rest 는 바퀴 몸통(타이어 두께 9)에 닿게 놓아 오목한 원판에서 너트가 뜬다 → 원판 구멍 길이·너트 구멍 길이로 계산(4번 링크너트와 같은 방식)
    _pg6 = _sp6.peg("p1"); _wl = _w.hole("h5")["len"]; _nl6 = partlib.get("너트")["holes"][0]["len"]
    s6.place_next("너트", rot_x(180), "h1", _w, "h5", (0, -(_wl + _nl6) / 2, 0), recv=True, thick=_nl6, marks=[rnd(_pg6["pos"] + _pg6["dir"] * _pg6["len"] / 2)], dir=[0, -1, 0], joinOrder=2)
s6.cam = (0.05, 0.71, False, None, None, None); s6.camSrc = "fit"

# ── 7 ── 교재 101쪽 7번: 6번 바퀴 2벌(창고 3)을 좌우 큰기어 바깥에. 15서포트 바깥 끝 → 서포트 와셔 → 바퀴 중심 구멍, 5볼트가 바깥에서 서포트 암나사로.
#        바퀴 평평한 면(10서포트가 선 면)이 바깥, 10서포트는 축 위. 바퀴 원판 안쪽 면(y=h5 아래 면)이 와셔에 닿는다.
s7 = A.steps[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 큰기어 바깥의 서포트 끝에 서포트 와셔를 끼우고, 6번 바퀴를 평평한 면이 바깥·10서포트가 위로 가게 끼운 뒤 바깥에서 5볼트를 조여요. 양쪽 똑같이 해요."
_h5 = next(h for h in partlib.get("작은바퀴")["holes"] if h["id"] == "h5"); _under7 = _h5["pos"][1] - _h5["len"] / 2
_wt7 = partlib.get("서포트 와셔")["holes"][0]["len"]
for _sup, _w, _nm in zip(_sps4, _wheels, ("왼 바퀴", "오른 바퀴")):   # 4번의 첫 벌 = 화면 왼쪽(-Z), 6번 왼쪽 바퀴
    _h = _cp.copy(_sup); _h.p, _h.R = (np.array(v, float) for v in stepchecks_meta.pose_at(A, _sup, 7))   # 도구한계: place_next 에 hostPose 가 없어 pose_at 으로 옮겨진 서포트 자세를 읽는다
    _out = np.round(_h.R @ (0.0, 1.0, 0.0), 6); _s7 = float(np.sign(_out[2])); _sl = _h.hole("h1")["len"]
    _wa = s7.place_next("서포트 와셔", rot_x(90 * _s7), "h1", _h, "h1", _out * (_sl + _wt7) / 2, dir=_out.tolist(), joinOrder=1,
                        hover=_wt7 + mv.auto_hover.__defaults__[0])   # 와셔는 바퀴보다 먼저(안쪽에) — 자기 길이 + 기본 간격. 자동 계산은 들어오는 바퀴 바깥으로 밀어 순서가 뒤집힌다
    _set = [_w] + [q for q in s6.parts if q is not _w and q.n in ("10서포트", "너트") and np.sign(q.p[0]) == np.sign(_w.p[0])]
    _R7 = cols((_s7, 0, 0), (0, 0, _s7), (0, -1, 0))   # 6번 +y(평평한 면) → 바깥, 6번 -z(10서포트 자리) → 위
    _to = _wa.p + _out * (_wt7 / 2 - _under7)
    s7.move_made(Group(_nm, _set), _R7, pivot=_w.p, shift=tuple(float(v) for v in (_to - _w.p)), dir=_out.tolist(), group=_nm)
    _bt = s7.attach("5볼트", rot_x(90 * _s7), {"p1": (_w, "h1")}, joinOrder=3)
    for _q in _set:
        _mk = join_marks(_q, [_bt, _wa])
        if _mk: s7.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["marks"] = _mk
    s7.kw["moveMade"]["%d:%d" % (_w.step.index, _w.step.parts.index(_w))]["recv"] = True
    for _q in _set: s7.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["order"] = 2   # 재생 순서: 와셔(1) → 바퀴(2) → 5볼트(3)
s7.cam = (-1.55, 0.69, False, None, None, None); s7.camSrc = "fit"

# ── 8 ── 교재 101쪽 8번: 30서포트 2개를 판 -X 끝 양 귀퉁이 구멍(h1 z -35 · h105 z +35, 책 분홍 링 = 끝 줄 A·H 열 바깥) 밑(DC모터 쪽)에 대고, 위에서 5볼트 2개.
#        서포트 암나사(h1)가 위(판에 닿음), 수나사(p1)가 아래.
s8 = A.steps[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 메인프레임의 바퀴 쪽 끝 양 귀퉁이 구멍 밑에 30서포트를 대고, 위에서 5볼트를 조여요. 양쪽 똑같이 2곳이에요."
for _hole in ("h1", "h105"):
    _b8 = s8.attach("5볼트", np.eye(3), {"p1": (_mf, _hole)}, hostPose=True, joinOrder=2)
    s8.recv("30서포트", np.eye(3), {"h1": (_b8, "p1")}, dir=[0, -1, 0], against=(_mf, _hole), holeThick=True, joinOrder=1)
s8.cam = (-1.57, 0.50, False, None, None, None); s8.camSrc = "fit"

# ── 9 ── 교재 101쪽 9번: 책이 조립을 뒤집어 모터 면이 위로 보인다(화살표 없음 → noGuide). 22브라켓 2개를 메인프레임 -X 끝 안쪽(끝 줄 x=-55 와 둘째 줄 x=-45, z ±25) 아래에 대고
#        위(모터 면)에서 5볼트 4(브라켓 나사산, 너트 없음). 세로 다리는 끝(-X) 바깥에서 아래로.
s9 = A.steps[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 조립을 뒤집어 모터가 위로 오게 해요. 바퀴 쪽 끝 판 밑에 22브라켓 2개를 대고, 위에서 5볼트를 2개씩 조여요. 브라켓 다리는 아래로 내려와요."
s9.move_made(Group("8번 조립", [q for st in A.steps[:8] for q in st.parts]), np.diag([1, -1, -1]), pivot=(0, 1, 0), dir=[0, 1, 0], hover=0.01, group="8번 조립 뒤집기", noGuide=True)
_mp9, _mR9 = stepchecks_meta.pose_at(A, _mf, 9)
_mh9 = {h["id"]: np.array(_mp9) + np.array(_mR9) @ np.array(h["pos"], float) for h in partlib.get("메인프레임")["holes"]}
_at9 = lambda x, z: min(_mh9, key=lambda i: abs(_mh9[i][0] - x) + abs(_mh9[i][2] - z))
for _z in (-25, 25):
    _bs = [s9.attach("5볼트", np.eye(3), {"p1": (_mf, _at9(_x, _z))}, hostPose=True, joinOrder=2) for _x in (-55, -45)]
    s9.recv("22브라켓", np.diag([-1.0, -1.0, 1.0]), {"h1": (_bs[0], "p1"), "h2": (_bs[1], "p1")}, dir=[0, -1, 0], against=(_mf, _at9(-55, _z)), holeThick=True, joinOrder=1)
s9.cam = (-0.91, 0.74, False, None, None, None); s9.camSrc = "fit"

# ── 10 ── 교재 102쪽 10번(새 창고 4): 111프레임 2개의 1번 구멍(h1)에 20서포트 수나사를 위에서 꽂고 아래에서 너트, 서포트 위 암나사에 5볼트. 같은 것 2벌.
s10 = A.steps[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 111프레임 1번 구멍에 20서포트를 위에서 꽂아 아래에서 너트로 조이고, 서포트 위에는 5볼트를 조여요. 같은 것을 2개 만들어요."
_fr = [s10.place("111프레임", np.eye(3), (0, 1, -10))]
_fr.append(s10.place_next("111프레임", np.eye(3), "h1", _fr[0], "h1", (0, 0, 20)))
_u10 = []
for _f in _fr:
    _sp = s10.attach("20서포트", np.eye(3), {"p1": (_f, "h1")}, joinOrder=1)
    _bt = s10.attach("5볼트", np.eye(3), {"p1": (_sp, "h1")}, joinOrder=2)
    _nt = s10.place_rest("너트", np.eye(3), "h1", _f, "h1", toward=(0, -1, 0), via=(_sp, "p1"), dir=[0, -1, 0], recv=True, joinOrder=3)
    _u10.append([_f, _sp, _bt, _nt])
s10.cam = (-0.00, 0.79, False, None, None, None); s10.camSrc = "fit"

# ── 11 ── 교재 102쪽 11번: 10번 2벌(창고 4)을 22브라켓 세로 다리 바깥(-X)면에 세로로 댄다. 서포트는 아래 끝, 프레임 위쪽 구멍 h11·h9 ↔ 다리 구멍 h3·h4, 바깥에서 5볼트 4.
s11 = A.steps[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 10번에서 만든 2개를 앞쪽 브라켓 다리에 대고, 5볼트를 2개씩 조여요. 서포트는 아래쪽에 와요."
_R11 = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]], float)   # 프레임 긴 쪽(1→11) 위로, 서포트 면 바깥(-X)
_brs = sorted([q for q in s9.parts if q.n == "22브라켓"], key=lambda q: q.p[2])
for _u, _br, _nm in zip(_u10, _brs, ("왼 받침", "오른 받침")):
    _f = _u[0]; _c = _cp.copy(_f); _c.R = _R11
    _sh = s11.rest_shift(_c, "h11", _br, "h3", (-1, 0, 0))
    s11.move_made(Group(_nm, _u), _R11, pivot=_f.p, shift=tuple(float(v) for v in _sh), dir=[-1, 0, 0], group=_nm)
    _bs = [s11.attach("5볼트", _R11, {"p1": (_f, _h)}, hostPose=True, joinOrder=2) for _h in ("h11", "h9")]
    for _q in _u:
        _mk = join_marks(_q, _bs)
        if _mk: s11.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["marks"] = _mk
        s11.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["order"] = 1
    s11.kw["moveMade"]["%d:%d" % (_f.step.index, _f.step.parts.index(_f))]["recv"] = True
s11.cam = (-1.55, 1.23, False, None, None, None); s11.camSrc = "fit"

# ── 12 ── 교재 102쪽 12번: 책이 로봇을 세워 보여 준다(9번의 뒤집기를 되돌리고 +X 끝이 위 = 완성 사진 자세, 화살표 없음 → noGuide). 금색 면이 -X(보는 쪽), 발 서포트가 아래.
#        23브라켓 2개를 위 끝 둘째 줄(판 x=35) 판 z ±25·±35 에 댄다(다리 3구는 판 바깥 z ±40 에서 보는 쪽으로). 8볼트 4 + 뒤(모터 쪽) 너트 4(23브라켓은 나사산 없음).
#        ⚠ 책 그림은 판이 서 있는 모습이라 눕힌 채로는 궤도 카메라로 그 각도(위에서 내려다봄)를 낼 수 없어 세웠다.
s12 = A.steps[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 로봇을 세워 금색 면이 보이게 해요. 위쪽 양옆에 23브라켓을 대고 8볼트를 끼운 뒤 뒤에서 너트를 조여요."
_Q = _R11   # 눕힌 좌표(x=판 긴 쪽, y=금색 면) → 세운 좌표: x→위, y→-X(보는 쪽)
s12.move_made(Group("11번 조립", [q for st in A.steps[:11] for q in st.parts]), _Q @ np.diag([1, -1, -1]), pivot=(0, 1, 0), dir=[0, 1, 0], hover=0.01, group="11번 조립 세우기", noGuide=True)
_mf12 = _cp.copy(_mf); _mf12.p, _mf12.R = (np.array(v, float) for v in stepchecks_meta.pose_at(A, _mf, 12))
_mh12 = {h["id"]: _Q.T @ (_mf12.R @ np.array(h["pos"], float)) for h in partlib.get("메인프레임")["holes"]}   # 판 가운데 기준 눕힌 좌표
_at12 = lambda x, z: min(_mh12, key=lambda i: abs(_mh12[i][0] - x) + abs(_mh12[i][2] - z))
_pt12 = partlib.get("메인프레임")["holes"][0]["len"]; _bt12 = next(h["len"] for h in partlib.get("23브라켓")["holes"] if h["id"] == "h1")
_nl12 = partlib.get("너트")["holes"][0]["len"]; _out12 = _Q @ np.array([0, 1.0, 0]); _br12 = []   # 금색 면 바깥(-X)
for _sd in (-1, 1):   # h1(x=4.25) = 바깥 구멍 z ±35, h2 = 안쪽 z ±25
    _br = s12.place_next("23브라켓", _Q @ Ry(-90 * _sd), "h1", _mf12, _at12(35, 35 * _sd), _out12 * (_pt12 + _bt12) / 2, thick=_bt12, dir=_out12.tolist(), joinOrder=1)
    _br12.append(_br)
    for _h, _z in (("h1", 35), ("h2", 25)):
        _b = s12.attach("8볼트", _Q, {"p1": (_br, _h)}, joinOrder=2)
        _pg = _b.peg("p1")
        s12.place_next("너트", _Q @ rot_x(180), "h1", _mf12, _at12(35, _z * _sd), -_out12 * (_pt12 + _nl12) / 2, recv=True, thick=_nl12,
                       marks=[rnd(_pg["pos"] + _pg["dir"] * _pg["len"] / 2)], dir=(-_out12).tolist(), joinOrder=3)
s12.cam = (-1.24, 1.31, False, None, None, None); s12.camSrc = "fit"

# ── 13 ── 교재 103쪽 13번: 23브라켓 2개의 바깥 다리, 판에서 가장 먼 구멍(h5, 분홍 링)에 10서포트를 바깥에서 꽂고 안쪽에서 너트 2.
s13 = A.steps[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 23브라켓 끝 구멍에 10서포트를 바깥에서 꽂고, 안쪽에서 너트를 조여요. 양쪽 똑같이 해요."
for _br, _sd in zip(_br12, (-1, 1)):
    _sp = s13.attach("10서포트", rot_x(90 * _sd), {"p1": (_br, "h5")}, joinOrder=1)
    _pg = _sp.peg("p1"); _nl13 = partlib.get("너트")["holes"][0]["len"]   # 너트는 브라켓 날개 면 위(두께로 계산, recv 는 서포트 돌기 뿌리에 묻힌다)
    _n = s13.place_next("너트", rot_x(-90 * _sd), "h1", _br, "h5", np.array([0, 0, -_sd]) * (_br.hole("h5")["len"] + _nl13) / 2, recv=True, thick=_nl13,
                        marks=[rnd(_pg["pos"] + _pg["dir"] * _pg["len"] / 2)], dir=[0, 0, -_sd], joinOrder=2)
    _n.extra["hover"] = round(float(abs(_n.p[2])) - (_nl13 + 10) / 2, 2)   # 양쪽 너트가 가운데에서 맞닿지 않게 10mm 남기고 멈춘다(자리에서 계산)
s13.cam = (-1.06, 1.45, False, None, None, None); s13.camSrc = "fit"

# ── 14 ── 교재 103쪽 14번(새 창고 5): 315프레임을 눕힌 팔. y축 180° 돌려 칸 15(-X) ~ 1(+X), 줄 A(+Z, 앞) · B · C(-Z, 뒤). 10서포트는 15칸 B줄(h30), 20서포트는 6칸 B줄(h21)에 수나사를 꽂고 밑에서 너트.
#        1칸에는 17프레임 2장을 판 밑에 겹쳐 판과 직각으로: h7 = A줄, h5 = C줄, h1~h4 는 C줄 바깥. 8볼트 2를 위에서, 밑에서 너트. 반대쪽 팔(18번)은 거울이라 창고를 따로 둔다.
s14 = A.steps[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 315프레임에 10서포트와 20서포트를 꽂고 뒤에서 너트를 조여요. 끝 1칸에는 17프레임 2장을 겹쳐 뒤에 직각으로 대고, 8볼트 2개와 너트로 조여요."
_arm = s14.place("315프레임", rot_y(180), (0, 1, 0))   # 인쇄 번호가 책처럼 왼쪽 15 → 오른쪽 1
_sps14 = []
for _sn, _h in (("10서포트", "h30"), ("20서포트", "h21")):
    _sp = s14.attach(_sn, np.eye(3), {"p1": (_arm, _h)}, joinOrder=1); _sps14.append(_sp)
    s14.place_rest("너트", rot_x(180), "h1", _arm, _h, toward=(0, -1, 0), via=(_sp, "p1"), dir=[0, -1, 0], recv=True, joinOrder=3)
_bA, _bC = (s14.attach("8볼트", np.eye(3), {"p1": (_arm, _h)}, joinOrder=3) for _h in ("h31", "h1"))
_f1 = s14.recv("17프레임", Ry(-90), {"h7": (_bA, "p1"), "h5": (_bC, "p1")}, dir=[0, -1, 0], against=(_arm, "h31"), holeThick=True, joinOrder=1)
_f2 = s14.recv("17프레임", Ry(-90), {"h7": (_bA, "p1"), "h5": (_bC, "p1")}, dir=[0, -1, 0], against=(_f1, "h7"), holeThick=True, joinOrder=2)
for _b, _h in ((_bA, "h7"), (_bC, "h5")):
    s14.recv("너트", rot_x(180), {"h1": (_b, "p1")}, dir=[0, -1, 0], against=(_f2, _h), holeThick=True, joinOrder=4)
s14.cam = (-0.07, 0.76, False, None, None, None); s14.camSrc = "fit"

# ── 15 ── 교재 103쪽 15번: 14번 10서포트를 데코바퀴 아랫면 육각 홈에 끼우고(바퀴 밑면이 판에 닿음), 위의 둥근 구멍으로 5볼트 1개를 서포트 암나사에 조인다. 살이 보이는 면이 위(책 그림).
s15 = A.steps[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 10서포트에 데코바퀴를 살이 보이는 면이 위로 오게 끼우고, 가운데에 5볼트를 조여요."
_bt15 = s15.attach("5볼트", np.eye(3), {"p1": (_sps14[0], "h1")}, joinOrder=2)
s15.recv("데코바퀴", np.eye(3), {"h1": (_bt15, "p1")}, dir=[0, 1, 0], against=(_arm, "h30"), holeThick=True, joinOrder=1)
s15.cam = (-0.05, 0.72, False, [(-85, 45, 0), (45, 0, 0)], None, None); s15.camSrc = "fit"

# ── 16 ── 교재 103~104쪽 16번: 팔(창고 5)을 세워 앞(+Z) 쪽 23브라켓의 10서포트 끝에 붙인다. 17프레임 위 끝 구멍(h1, 책 분홍 링 = 끝 1칸)에 링크볼트 1개 = 팔의 회전축.
#        눕힌 팔의 윗면(+Y) → 바깥(+Z), 17프레임 위 끝 → 위(+Y), 데코바퀴 쪽 → 앞(-X). 책 16번 카메라는 뒤(모터 쪽)·+Z 라 바퀴가 보이는 가까운 쪽 = +Z.
s16 = A.steps[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 팔을 세워서 바퀴가 보이는 쪽 브라켓의 10서포트 끝에 17프레임 위 끝 구멍을 대고, 링크볼트를 끼워요. 링크볼트는 팔이 흔들리는 축이 돼요."
def _end(q, step):   # 서포트 암나사 끝 면 가운데와 바깥 방향(이 번호 화면 자세)
    _c = _cp.copy(q); _c.p, _c.R = (np.array(v, float) for v in stepchecks_meta.pose_at(A, q, step))
    h = _c.hole("h1"); return h["pos"] + h["dir"] * h["len"] / 2, np.array(h["dir"], float)
_ffl = partlib.get("17프레임")["holes"][0]["len"]
_sp16 = next(q for q in s13.parts if q.n == "10서포트" and q.p[2] > 0)   # +Z 쪽
_e16, _o16 = _end(_sp16, 16)
_arm14 = list(s14.parts) + list(s15.parts)
_R16 = rot_x(90)
_pv = _f1.hole("h1")["pos"]
s16.move_made(Group("팔", _arm14), _R16, pivot=_pv, shift=tuple(float(v) for v in (_e16 + _o16 * 1.5 * _ffl - _pv)), dir=_o16.tolist(), group="팔", recv=[_f1, _f2])
_lb1 = s16.attach("링크볼트", _R16, {"p1": (_f1, "h1")}, joinOrder=2)
for _q in (_f1, _f2):   # 팔이 앉는 자리의 안내 = 서포트 끝(링크볼트가 지나는 17프레임 끝 구멍)
    _k = "%d:%d" % (_q.step.index, _q.step.parts.index(_q))
    s16.kw["moveMade"][_k]["marks"] = [rnd(_e16)]; s16.kw["moveMade"][_k]["order"] = 1
s16.cam = (0.56, 1.21, False, None, None, None); s16.camSrc = "fit"

# ── 17 ── 교재 104쪽 17번: 115프레임 2장을 겹쳐 링크볼트 2개로 팔의 20서포트 끝과 같은 쪽 바퀴의 10서포트 끝을 잇는다(연결봉: 큰기어 바퀴가 돌면 팔이 흔들린다).
#        바퀴는 책처럼 10서포트가 앞·아래(8시 쪽)에 오게 큰기어 톱니 6칸(36톱니 → 60°) 돌려 놓는다(맞물림 유지, 각은 책 그림 읽기). 팔은 두 서포트 사이 거리가 115프레임 양 끝 구멍 거리가 되게 링크볼트 축으로 돈다(계산).
s17 = A.steps[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 115프레임 2장을 겹쳐 한 끝은 팔의 20서포트 끝에, 다른 끝은 바퀴의 10서포트 끝에 링크볼트로 연결해요."
_spW = next(q for q in s6.parts if q.n == "10서포트" and q.p[2] > 0)
_bgW = next(q for q in s4.parts if q.n == "15서포트" and q.p[2] > 0)
_wset = [q for q in [*s4.parts, *s6.parts, *s7.parts] if q.n != "39브라켓" and stepchecks_meta.pose_at(A, q, 17)[0][2] > 0]
_cw = np.array(stepchecks_meta.pose_at(A, _bgW, 17)[0], float)
_Rw = rot_z(360.0 / 36 * 6)
for _q in _wset:
    _qp, _qR = stepchecks_meta.pose_at(A, _q, 17); _q.p, _q.R = np.array(_qp, float), np.array(_qR, float)
s17.move_made(Group("바퀴", _wset), _Rw, pivot=_cw, dir=[0, 0, 1], hover=0.01, group="바퀴 돌리기", noGuide=True)
_eW, _oW = _end(_spW, 17)
_sp20 = _sps14[1]
_eA, _ = _end(_sp20, 17)
_f115 = partlib.get("115프레임"); _h115 = {h["id"]: h for h in _f115["holes"]}
_L = float(np.linalg.norm(np.array(_h115["h15"]["pos"], float) - _h115["h1"]["pos"])); _t = _h115["h1"]["len"]
_P = np.array(_lb1.p, float)
_a, _w = (_eA - _P)[:2], (_eW - _P)[:2]
_d2 = _L ** 2 - (_eA[2] - _eW[2]) ** 2   # 두 서포트 끝의 앞뒤 차이(8mm)만큼 연결봉이 기운다
_c = (_a @ _a + _w @ _w - _d2) / (2 * np.linalg.norm(_a) * np.linalg.norm(_w))
_base = np.arctan2(_w[1], _w[0]) - np.arctan2(_a[1], _a[0])
_phi = min((float((_base + _s * np.arccos(_c) + np.pi) % (2 * np.pi) - np.pi) for _s in (-1, 1)), key=abs)
_arm17 = _arm14 + [_lb1]
s17.move_made(Group("팔", _arm17), rot_z(np.degrees(_phi)), pivot=_P, dir=[0, 0, 1], hover=0.01, group="팔 흔들기", noGuide=True)
_eA, _oA = _end(_sp20, 17)
_X = (_eA - _eW) / np.linalg.norm(_eA - _eW)
_Y = np.array([0, 0, 1.0]) - _X[2] * _X; _Y /= np.linalg.norm(_Y)
_Rf = cols(_X, _Y, np.cross(_X, _Y))
_fw = []
for _k in (0, 1):
    _fw.append(s17.place_next("115프레임", _Rf, "h1", _spW, "h1", _oW * _spW.hole("h1")["len"] / 2 + _Y * _t * (_k + 0.5), thick=_t,
                              dir=[0, 0, 1], joinOrder=1 + _k))
_lb2 = [s17.attach("링크볼트", rot_x(90), {"p1": (_fw[1], _h)}, joinOrder=3) for _h in ("h15", "h1")]
s17.cam = (0.56, 1.11, False, None, None, None); s17.camSrc = "fit"

# ── 18 ── 교재 104쪽 18번(새 창고 6): 14번의 거울 팔. 315프레임은 14번처럼 y축 180° (칸 15(-X) ~ 1(+X), 줄 A(+Z)·C(-Z)). 17프레임 2장 + 8볼트 2 는 왼쪽 끝(15칸 A·C줄, h45·h15),
#        20서포트는 10칸 B줄(h25), 10서포트는 오른쪽 끝(1칸 B줄 h16). 서포트 수나사는 밑에서 너트.
s18 = A.steps[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] 반대쪽 팔을 만들어요. 315프레임에 20서포트와 10서포트를 꽂고 뒤에서 너트를 조여요. 끝에는 17프레임 2장을 겹쳐 뒤에 직각으로 대고, 8볼트 2개와 너트로 조여요."
_arm2 = s18.place("315프레임", rot_y(180), (0, 1, 0))
_sps18 = []
for _sn, _h in (("10서포트", "h16"), ("20서포트", "h25")):
    _sp = s18.attach(_sn, np.eye(3), {"p1": (_arm2, _h)}, joinOrder=1); _sps18.append(_sp)
    s18.place_rest("너트", rot_x(180), "h1", _arm2, _h, toward=(0, -1, 0), via=(_sp, "p1"), dir=[0, -1, 0], recv=True, joinOrder=3)
_bA2, _bC2 = (s18.attach("8볼트", np.eye(3), {"p1": (_arm2, _h)}, joinOrder=3) for _h in ("h45", "h15"))
_g1 = s18.recv("17프레임", Ry(-90), {"h7": (_bA2, "p1"), "h5": (_bC2, "p1")}, dir=[0, -1, 0], against=(_arm2, "h45"), holeThick=True, joinOrder=1)
_g2 = s18.recv("17프레임", Ry(-90), {"h7": (_bA2, "p1"), "h5": (_bC2, "p1")}, dir=[0, -1, 0], against=(_g1, "h7"), holeThick=True, joinOrder=2)
for _b, _h in ((_bA2, "h7"), (_bC2, "h5")):
    s18.recv("너트", rot_x(180), {"h1": (_b, "p1")}, dir=[0, -1, 0], against=(_g2, _h), holeThick=True, joinOrder=4)
s18.cam = (-0.09, 0.73, False, None, None, None); s18.camSrc = "fit"

# ── 19 ── 교재 105쪽 19번: 15번의 거울. 18번 오른쪽 끝 10서포트를 데코바퀴 아랫면 육각 홈에 끼우고 위에서 5볼트 1개.
s19 = A.steps[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 반대쪽 팔의 10서포트에도 데코바퀴를 살이 보이는 면이 위로 오게 끼우고, 가운데에 5볼트를 조여요."
_bt19 = s19.attach("5볼트", np.eye(3), {"p1": (_sps18[0], "h1")}, joinOrder=2)
s19.recv("데코바퀴", np.eye(3), {"h1": (_bt19, "p1")}, dir=[0, 1, 0], against=(_arm2, "h16"), holeThick=True, joinOrder=1)
s19.cam = (0.15, 0.71, False, [(85, 45, 0), (-45, 0, 0)], None, None); s19.camSrc = "fit"

# ── 20 ── 교재 105쪽 20번: 16번의 거울. 반대쪽 팔(창고 6)을 세워 -Z 쪽 23브라켓의 10서포트 끝에 17프레임 위 끝 구멍(h1)을 대고 링크볼트 1개.
#        눕힌 팔의 윗면(+Y) → 바깥(-Z), 17프레임 위 끝 → 위(+Y), 데코바퀴 쪽 → 앞(-X).
s20 = A.steps[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] 반대쪽 팔도 세워서 브라켓의 10서포트 끝에 17프레임 위 끝 구멍을 대고, 링크볼트를 끼워요."
_sp20b = next(q for q in s13.parts if q.n == "10서포트" and q.p[2] < 0)
_e20, _o20 = _end(_sp20b, 20)
_arm18 = list(s18.parts) + list(s19.parts)
_R20 = cols((-1, 0, 0), (0, 0, -1), (0, -1, 0))
_pv20 = _g1.hole("h1")["pos"]
s20.move_made(Group("반대 팔", _arm18), _R20, pivot=_pv20, shift=tuple(float(v) for v in (_e20 + _o20 * 1.5 * _ffl - _pv20)), dir=_o20.tolist(), group="반대 팔", recv=[_g1, _g2])
_lb4 = s20.attach("링크볼트", rot_x(-90), {"p1": (_g1, "h1")}, joinOrder=2)
for _q in (_g1, _g2):
    _k = "%d:%d" % (_q.step.index, _q.step.parts.index(_q))
    s20.kw["moveMade"][_k]["marks"] = [rnd(_e20)]; s20.kw["moveMade"][_k]["order"] = 1
s20.cam = (2.69, 1.07, False, None, None, None); s20.camSrc = "fit"

# ── 21 ── 교재 105쪽 21번: 17번의 거울. 115프레임 2장을 겹쳐 링크볼트 2개로 반대쪽 팔의 20서포트 끝과 -Z 바퀴의 10서포트 끝을 잇는다. 바퀴 돌림 각은 책 21번 그림 읽기.
s21 = A.steps[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 21] 반대쪽도 115프레임 2장을 겹쳐 한 끝은 팔의 20서포트 끝에, 다른 끝은 바퀴의 10서포트 끝에 링크볼트로 연결해요."
_WHEEL21 = 70.0   # 책 21번 그림에서 읽은 바퀴 돌림(도, 큰기어 톱니 10° 단위)
_spW2 = next(q for q in s6.parts if q.n == "10서포트" and q.p[2] < 0)
_bgW2 = next(q for q in s4.parts if q.n == "15서포트" and q.p[2] < 0)
_wset2 = [q for q in [*s4.parts, *s6.parts, *s7.parts] if q.n != "39브라켓" and stepchecks_meta.pose_at(A, q, 21)[0][2] < 0]
_cw2 = np.array(stepchecks_meta.pose_at(A, _bgW2, 21)[0], float)
for _q in _wset2:
    _qp, _qR = stepchecks_meta.pose_at(A, _q, 21); _q.p, _q.R = np.array(_qp, float), np.array(_qR, float)
s21.move_made(Group("반대 바퀴", _wset2), rot_z(_WHEEL21), pivot=_cw2, dir=[0, 0, -1], hover=0.01, group="반대 바퀴 돌리기", noGuide=True)
_eW2, _oW2 = _end(_spW2, 21)
_sp20c = _sps18[1]
_eA2, _ = _end(_sp20c, 21)
_P2 = np.array(_lb4.p, float)
_a2, _w2 = (_eA2 - _P2)[:2], (_eW2 - _P2)[:2]
_d22 = _L ** 2 - (_eA2[2] - _eW2[2]) ** 2
_c2 = (_a2 @ _a2 + _w2 @ _w2 - _d22) / (2 * np.linalg.norm(_a2) * np.linalg.norm(_w2))
_base2 = np.arctan2(_w2[1], _w2[0]) - np.arctan2(_a2[1], _a2[0])
_phi2 = min((float((_base2 + _s * np.arccos(_c2) + np.pi) % (2 * np.pi) - np.pi) for _s in (-1, 1)), key=abs)
s21.move_made(Group("반대 팔", _arm18 + [_lb4]), rot_z(np.degrees(_phi2)), pivot=_P2, dir=[0, 0, -1], hover=0.01, group="반대 팔 흔들기", noGuide=True)
_eA2, _ = _end(_sp20c, 21)
_X2 = (_eA2 - _eW2) / np.linalg.norm(_eA2 - _eW2)
_Y2 = np.array([0, 0, -1.0]) + _X2[2] * _X2; _Y2 /= np.linalg.norm(_Y2)
_Rf2 = cols(_X2, _Y2, np.cross(_X2, _Y2))
_fw2 = []
for _k in (0, 1):
    _fw2.append(s21.place_next("115프레임", _Rf2, "h1", _spW2, "h1", _oW2 * _spW2.hole("h1")["len"] / 2 + _Y2 * _t * (_k + 0.5), thick=_t,
                               dir=[0, 0, -1], joinOrder=1 + _k))
_lb56 = [s21.attach("링크볼트", rot_x(-90), {"p1": (_fw2[1], _h)}, joinOrder=3) for _h in ("h15", "h1")]
s21.cam = (2.77, 1.19, False, None, None, None); s21.camSrc = "fit"

# ── 22 ── 교재 106쪽 22번: 책이 로봇을 앞(금색 면)으로 눕혀 모터 면을 위에서 보여 준다(위 = +X 모터 면, 로봇 머리 = -X 쪽. 화살표 없음 → noGuide). 8번 30서포트 2개의 남은 수나사에 건전지 케이스 구멍 줄의 끝 구멍(z=-30: h13·h26)을 끼우고 너트 2.
#        케이스 윗면(META 글자) = 바깥, 나사 표시·전원선 쪽(로컬 +z) = 로봇 머리 쪽, 구멍 줄 끝 구멍이 아래 = 발 쪽(책 왼쪽 칸 분홍 링).
s22 = A.steps[21]; s22.kw.pop("noPart", None)
s22.note = "[교재 22] 로봇을 눕혀 모터가 위로 오게 해요. 건전지 케이스 끝 구멍 2개를 30서포트 나사에 끼우고 너트로 조여요. DC모터 선이 케이스에 끼이지 않게 주의해요."
s22.move_made(Group("21번 조립", [q for st in A.steps[:21] for q in st.parts]), rot_z(90), pivot=(0, 1, 0), dir=[0, 1, 0], hover=0.01, group="21번 조립 눕히기", noGuide=True)
_sps22 = sorted((q for q in s8.parts if q.n == "30서포트"), key=lambda q: stepchecks_meta.pose_at(A, q, 22)[0][2])   # z -35, +35 순
_case = s22.recv("건전지 케이스", rot_y(-90), {"h13": (_sps22[0], "p1"), "h26": (_sps22[1], "p1")}, dir=[0, 1, 0], hostPose=True, joinOrder=1)
_nl22 = partlib.get("너트")["holes"][0]["len"]
for _q, _h in zip(_sps22, ("h13", "h26")):   # 너트는 케이스 날개(구멍) 윗면에 얹는다: recv(against=) 는 받침이 볼트가 아니면 무시돼 날개에 파묻히므로 place_next 로 두께에서 계산
    _pg = stepchecks_meta.pose_at(A, _q, 22); _s22 = _cp.copy(_q); _s22.p, _s22.R = (np.array(v, float) for v in _pg); _g = _s22.peg("p1")
    s22.place_next("너트", np.eye(3), "h1", _case, _h, np.array([0, 1.0, 0]) * (_case.hole(_h)["len"] + _nl22) / 2, recv=True, thick=_nl22,
                   marks=[rnd(_g["pos"] + _g["dir"] * _g["len"] / 2)], dir=[0, 1, 0], joinOrder=2)
s22.cam = (1.55, 0.57, False, None, None, None); s22.camSrc = "fit"

# ── 23 ── 교재 106쪽 23번: 22번에서 눕힌 로봇을 다시 세우고(noGuide) 금색 앞면(-X) 위쪽에 메인보드1 을 겹쳐 댄다. 보드 양옆 구멍 줄의 맨 아래·세 번째 칸(h1·h3, h14·h16) ↔ 메인프레임 바깥 줄 위 끝 2칸(x=45·55).
#        보드는 앞면이 앞(-X), 핀 커넥터 위·버튼 아래. 위에서 내려와 겹친다(책 왼쪽 칸). 8볼트 4(머리 앞) + 너트 4(판 뒤). 리모컨 모드 2번 불. 건전지 케이스 전원선(검정)은 양 끝 짧은 토막만.
s23 = A.steps[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 로봇을 다시 세워요. 금색 판 위쪽에 메인보드를 대고(버튼이 아래) 8볼트 4개를 앞에서 끼운 뒤 뒤에서 너트를 조여요. 리모컨 모드는 2번이에요."
s23.move_made(Group("22번 조립", [q for st in A.steps[:22] for q in st.parts]), rot_z(-90), pivot=(0, 1, 0), dir=[0, 1, 0], hover=0.01, group="22번 조립 세우기", noGuide=True)
_mf23 = _cp.copy(_mf); _mf23.p, _mf23.R = (np.array(v, float) for v in stepchecks_meta.pose_at(A, _mf, 23))
_wh23 = {h["id"]: _mf23.R @ np.array(h["pos"], float) + _mf23.p for h in partlib.get("메인프레임")["holes"]}
_top23 = sorted({round(float(v[1]), 1) for v in _wh23.values()}, reverse=True)[:2]   # 위 끝 2칸의 높이
_at23 = lambda y, sd: max((i for i, v in _wh23.items() if abs(v[1] - y) < 1), key=lambda i: sd * _wh23[i][2])
_R_mb = cols((0, 0, 1), (-1, 0, 0), (0, -1, 0))   # 보드 로컬 x→+Z, 앞면 +y→-X, 버튼 쪽 +z→아래
_out23 = np.array([-1.0, 0, 0])
_bt23 = partlib.get("메인보드1")["holes"][0]["len"]; _pt23 = partlib.get("메인프레임")["holes"][0]["len"]; _nl23 = partlib.get("너트")["holes"][0]["len"]
_mb = s23.place_next("메인보드1", _R_mb, "h1", _mf23, _at23(_top23[1], -1), _out23 * (_pt23 + _bt23) / 2, thick=_bt23, dir=[0, 1, 0], joinOrder=1)
for _hb, _y, _sd in (("h1", _top23[1], -1), ("h3", _top23[0], -1), ("h14", _top23[1], 1), ("h16", _top23[0], 1)):
    _b = s23.attach("8볼트", cols((0, 1, 0), (-1, 0, 0), (0, 0, 1)), {"p1": (_mb, _hb)}, joinOrder=2)
    _pg = _b.peg("p1")
    s23.place_next("너트", cols((0, -1, 0), (1, 0, 0), (0, 0, 1)), "h1", _mf23, _at23(_y, _sd), -_out23 * (_pt23 + _nl23) / 2, recv=True, thick=_nl23,
                   marks=[rnd(_pg["pos"] + _pg["dir"] * _pg["len"] / 2)], dir=(-_out23).tolist(), joinOrder=3)
# 리모컨 모드 2번 불(메타 메인보드1 2번 칸: x -5.5, z -15.5, 높이 6.3 — 부품사전)
_on23 = lambda q, lx, ly, lz: [round(float(v), 2) for v in q.p + q.R @ np.array([lx, ly, lz], float)]
_line23 = lambda pts, r, c: {"pts": pts, "closed": False, "r": r, "color": c}
_mode2 = _line23([_on23(_mb, -5.5 + d, 6.3, -15.5) for d in (-1.6, 1.6)], 1.45, 0x29a9e0)
_mode2["follow"] = "23:%d" % s23.parts.index(_mb)   # 결합 전에는 불이 메인보드와 같이 뜬다
# 결합 전 띄움: 보드 아래 끝이 금색 판 위 끝을 넘을 만큼만(책 23 왼쪽 칸) — 부품 상자에서 계산
_ext = lambda q: np.abs(q.R) @ (np.array(partlib.get(q.n)["size"], float) / 2)
_mb.extra["hover"] = round(float(_mf23.p[1] + _ext(_mf23)[1] - (_mb.p[1] - _ext(_mb)[1])) + _pt23 * 2, 1)
_cs23 = _cp.copy(_case); _cs23.p, _cs23.R = (np.array(v, float) for v in stepchecks_meta.pose_at(A, _case, 23))
_w0 = _cs23.p + _cs23.R @ np.array([0, 0, 35.5])   # 건전지 케이스 전원선 구멍
# 전원선(검정): 안 꽂은 끝은 그리지 않는다 — 케이스에서 나온 짧은 토막만(5_부품사전 '긴 중간 선은 그리지 않는다')
_stub0 = _line23([_w0.round(2).tolist(), (_w0 + _cs23.R @ np.array([0, 0, 8.0])).round(2).tolist()], 1.2, 0x111111)
s23.kw["bands"] = [_mode2, _stub0]
s23.cam = (-1.55, 1.39, False, [(-10, 215, 0), (-10, -55, 0)], None, None); s23.camSrc = "fit"

# ── 24 ── 교재 107쪽 24번 "케이블 연결": 전원 케이블 → BAT(보드 아래 끝), DC모터 선 왼쪽 → 왼쪽 커넥터(빨강 띠), 오른쪽 → 오른쪽(파랑 띠). 이 차시 책: 검정 선이 위.
#        잭 자리(메인보드 로컬): 모터 (±21.5, 6.4, -7.5), 전원 (-16.5, 1.5, 35.5). 선 모양(좌우 고리·오른쪽 큰 전원선 고리)은 책 24번 그림 눈 읽기.
s24 = A.steps[23]; s24.kw["madeNoPart"] = True   # 새 부품 없는 번호 — noPart 는 그대로 둔다
s24.note = "[교재 24] 케이블 연결\n1. 전원 케이블을 연결합니다.\n2. 왼쪽 DC모터 케이블은 메인보드 왼쪽 커넥터에 연결합니다.\n3. 오른쪽 DC모터 케이블은 메인보드 오른쪽 커넥터에 연결합니다.\n▶ 검정색 선이 위로 오게 연결합니다.\n※ DC모터 케이블 방향주의"
_at24 = lambda lx, ly, lz: _mb.p + _mb.R @ np.array([lx, ly, lz], float)
_bat = _at24(-16.5, 1.5, 35.5)
_seg24 = lambda pts, r, c: _line23([np.array(p, float).round(2).tolist() for p in pts], r, c)
_wires24 = [_seg24([_bat, _bat + [0, -5, 0]], 2.4, 0x111111), _seg24([_bat + [0, -5, 0], _bat + [-2, -12, 2]], 1.2, 0x111111), _stub0]
for _sd, _col in ((-1, 0xef4444), (1, 0x38a3ff)):   # -1 = 정면에서 왼쪽(-Z) L 빨강, +1 = 오른쪽 R 파랑
    _j = _at24(21.5 * _sd, 6.4, -7.5)
    _wires24.append(_seg24([_j, _j + [-4, 0, 0]], 2.4, 0x222222))   # 메인보드 쪽 잭
    for _dy, _c in ((1.3, 0x111111), (-1.3, 0xf2f2f2)):   # 검정 위·흰 아래, 짧은 선만
        _wires24.append(_seg24([_j + [-4, _dy, 0], _j + [-8, _dy, 0], _j + [-10, _dy - 5, 3 * _sd]], 0.9, _c))
    _wires24.append(_seg24([_j + [-3, -2.6, 0], _j + [-3, 2.6, 0]], 2.7, _col))   # 2핀 색 띠(핀 줄 = 세로)
for _q in [q for q in s2.parts if q.n == "DC모터"]:   # 모터 쪽 토막 선은 부품에 있다 — 끝에 같은 색 띠만(두 가닥 = 모터 로컬 z)
    _p, _R = stepchecks_meta.pose_at(A, _q, 24)
    _e = _p + _R @ np.array([27.0, -14.0, 0.0])
    _wires24.append(_seg24([_e - _R[:, 2] * 2.6, _e + _R[:, 2] * 2.6], 1.8, 0xef4444 if _e[2] < 0 else 0x38a3ff))
_mode24 = {k: v for k, v in _mode2.items() if k != "follow"}
s24.kw["bands"] = [_mode24] + _wires24
A.meta["finalBands"] = s24.kw["bands"]
s24.cam = (-1.28, 1.36, False, [(-10, 175, -66), (-10, 5, 80)], None, None); s24.camSrc = "eye"
A.meta["finalSlot"] = 0

import stepchecks_meta; stepchecks_meta.apply(A, "met08")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.meta["lift"]["25"] = A.meta["lift"].get("24", 0.0)   # 완성 = 마지막 번호 높이(감독.md 완성 마무리 2)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met08_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met08_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
