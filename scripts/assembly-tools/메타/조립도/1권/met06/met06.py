# 메타 1권 자동차로봇 스피드(교재 75~80쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 19개 종류):
#   메인프레임 1
#   22브라켓 4
#   5볼트 16
#   20서포트 4
#   너트 30
#   DC모터 2
#   작은바퀴 2
#   23브라켓 2
#   8볼트 28
#   10서포트 2
#   115프레임 1
#   135브라켓 4
#   315프레임 4
#   데코바퀴 2
#   메인보드1 1
#   건전지 케이스 1
#   30서포트 2
#   17프레임 2
#   리모컨 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
_d0 = _d   # 이 조립도 폴더
while not _o.path.exists(_o.path.join(_d, "asmlib_meta.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib_meta import *

A = Asm("met-1-met06", "자동차로봇 스피드", "교재 75~80쪽 · 자동차로봇 스피드 (1~16단계)", camera={"target": [0, 40, 0], "radius": 380, "theta": -0.72, "phi": 0.9},
        listNote="리모컨은 조립하지 않는 부품이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met06_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met06_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 75, 2: 75, 3: 75, 4: 76, 5: 76, 6: 76, 7: 77, 8: 77, 9: 77, 10: 78, 11: 78, 12: 78, 13: 79, 14: 79, 15: 79, 16: 80}
_USED = {1: '메인프레임 1, 22브라켓 4, 5볼트 8', 2: '20서포트 4, 너트 4', 3: 'DC모터 2, 5볼트 4', 4: '작은바퀴 2, 5볼트 2', 5: '23브라켓 2, 8볼트 4, 너트 4', 6: '10서포트 2, 너트 2', 7: '115프레임 1, 135브라켓 2, 8볼트 4, 너트 4', 8: '315프레임 1, 135브라켓 2, 8볼트 4, 너트 4', 9: '8볼트 2, 너트 2', 10: '315프레임 1, 8볼트 2, 너트 2', 11: '데코바퀴 2, 5볼트 2', 12: '메인보드1 1, 건전지 케이스 1, 30서포트 2, 8볼트 2', 13: '8볼트 4', 14: '315프레임 2, 17프레임 2, 8볼트 6, 너트 6', 15: '너트 2', 16: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 2, 9: 1, 10: 1, 11: 1, 12: 3, 13: 1, 14: 4, 15: 1, 16: 1}
_HIST = {8: '새 묶음이라 창고 2에서 만들어요', 9: '창고 2의 범퍼를 창고 1에 합쳐요', 12: '새 묶음이라 창고 3에서 만들어요', 13: '창고 3의 묶음을 창고 1에 합쳐요', 14: '새 묶음이라 창고 4에서 만들어요', 15: '창고 4의 날개를 창고 1에 합쳐요'}
for _n in range(1, 17):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]

# ── 1 ── 교재 75쪽 1번: 메인프레임(책 = 검은 면이 위) 위에 22브라켓 4개, 5볼트 8개는 판 아래에서 판 구멍을 지나 브라켓 나사 구멍으로(너트 없음).
#   holefit(fits/01_P.json 0.16px) + 판 구멍 95점 사영(0.22px)으로 읽은 자리: 브라켓 구멍 = 판 x +5·+55 줄의 z ±15·±25. 세운 날개(구멍 2개)는 판 긴 변 바깥쪽.
s1 = A.steps[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 메인프레임 위에 22브라켓 4개를 올리고, 아래에서 5볼트 8개를 조여요(브라켓 구멍에 나사산이 있어 너트는 쓰지 않아요)."
base = s1.place("메인프레임", np.eye(3), (0, 1, 0))
_UPB = np.diag([1.0, -1.0, -1.0])   # 볼트 돌기가 위를 보게(머리는 판 아래)
_RBm = np.array([[0.0, 0, 1], [0, 1, 0], [-1, 0, 0]])   # 브라켓 세운 날개(로컬 +x)가 -Z
_RBp = np.array([[0.0, 0, -1], [0, 1, 0], [1, 0, 0]])   # 세운 날개가 +Z
# 재생 = 손 조립 순서: 브라켓이 먼저 판에 앉고(joinOrder 1) 볼트가 아래에서 나중에 들어간다(2)
for _R, _h1, _h2 in ((_RBm, "h99", "h86"), (_RBp, "h21", "h34"), (_RBm, "h104", "h91"), (_RBp, "h26", "h39")):   # (바깥 구멍, 안쪽 구멍)
    _b1 = s1.attach("5볼트", _UPB, {"p1": (base, _h1)}, joinOrder=2)
    _b2 = s1.attach("5볼트", _UPB, {"p1": (base, _h2)}, joinOrder=2)
    s1.recv("22브라켓", _R, {"h1": (_b1, "p1"), "h2": (_b2, "p1")}, dir=[0, 1, 0], against=(base, _h1), holeThick=True, joinOrder=1)
s1.cam = (0.80, 0.57, False, None, None, None); s1.camSrc = "fit"

# ── 2 ── 교재 75쪽 2번: 1번 묶음을 긴 축(X) 둘레로 180° 뒤집어 금색 면이 위·볼트 머리가 위, 브라켓은 아래. 20서포트 4개를 위에서 판 구멍에 세우고(수나사가 아래로 지나감) 판 아래에서 너트 4개.
#   링 4곳 = 볼트 8개와 함께 mkfit3d(02_P, 1.12px)로 읽은 자리: 뒤집은 판의 x -5·+45, z ±35(판 구멍 h6·h12·h110·h116). 책에는 뒤집기 화살표 표시가 없지만 그림이 뒤집혀 있어 뒤집기 장면을 둔다.
s2 = A.steps[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 뒤집어서 금색 면이 위로 오게 놓아요. 20서포트 4개를 판 구멍에 위에서 끼우고, 판 아래에서 너트 4개로 조여요."
s2.move_made(Group("1번", s1.parts), np.diag([1.0, -1.0, -1.0]), pivot=base.p, hover=0.01, noGuide=True)
s2.kw["bookMark"] = {"type": "flip", "label": "1 뒤집기"}
for _h in ("h6", "h12", "h110", "h116"):
    _sp = s2.attach("20서포트", np.eye(3), {"p1": (base, _h)}, hostPose=True, joinOrder=1)
    s2.place_rest("너트", np.eye(3), "h1", base, _h, toward=(0, -1, 0), via=(_sp, "p1"), recv=True, dir=[0, -1, 0], joinOrder=2)   # 판 아랫면에 닿게(recv 의 against 는 서포트 돌기에서는 안 먹는다)
s2.cam = (0.59, 0.84, False, None, None, None); s2.camSrc = "fit"

# ── 3 ── 교재 75쪽 3번: DC모터 2개를 판 아래 22브라켓 날개 바깥 면에 귀를 대고, 바깥에서 5볼트 4개(모터당 2개, 귀 가운데 구멍 → 날개의 판에서 먼 구멍)로 고정. 축은 바깥(±Z), 선은 두 모터 모두 +X 끝.
s3 = A.steps[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] DC모터 2개를 브라켓 바깥에 대고, 바깥에서 5볼트를 2개씩 조여요. 육각 축은 바깥을 향하고 선은 두 모터 모두 같은 쪽(오른쪽)으로 나와요."
import copy, violations_meta as _vio
import moves_meta as mv
def _drawn(h, i):   # 앞 번호에서 옮긴(뒤집은) 자세
    c = copy.copy(h); c.p, c.R = (np.array(v, float) for v in _vio._drawn_pose(A, h, i)); return c
_brk = [_drawn(q, s3.index) for q in s1.parts if q.n == "22브라켓"]
for _sg in (1, -1):   # +Z 모터, -Z 모터
    _Rm = np.column_stack([(1, 0, 0), (0, 0, _sg), (0, -_sg, 0)]).astype(float)
    _Rb = np.column_stack([(1, 0, 0), (0, 0, _sg), (0, -_sg, 0)]).astype(float)   # 볼트 머리 바깥
    _pair = sorted((q for q in _brk if q.p[2] * _sg > 0), key=lambda q: q.p[0])   # x 작은 것 = 귀 h6, 큰 것 = h7
    _hb, _hm = _pair[1].hole("h4"), partlib.get("DC모터")
    _ear = [h for h in _hm["holes"] if h["id"] == "h7"][0]
    _mo = s3.place_next("DC모터", _Rm, "h7", _pair[1], "h4", offset=(0, 0, _sg * (_hb["len"] + _ear["len"]) / 2), dir=[0, 0, _sg], joinOrder=1)
    for _h in ("h6", "h7"):
        s3.attach("5볼트", _Rb, {"p1": (_mo, _h)}, joinOrder=2)
s3.cam = (0.0, 1.05, False, None, None, None); s3.camSrc = "fit"

# ── 4 ── 교재 76쪽 4번: 작은바퀴를 양쪽 모터 축에 육각 보스로 끼우고(살·구멍 6개 면이 바깥) 바깥에서 5볼트 1개씩. 바퀴 보스 끝이 모터 앞 돌출면에 닿는다.
s4 = A.steps[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 작은바퀴를 양쪽 DC모터의 육각 축에 끼우고, 바깥에서 5볼트를 1개씩 조여요."
for _mo, _sg in zip([q for q in s3.parts if q.n == "DC모터"], (1, -1)):
    _Rw = np.column_stack([(1, 0, 0), (0, 0, _sg), (0, -_sg, 0)]).astype(float)   # 바퀴 +y(원판 면) = 바깥
    _pg, _sh = _mo.peg("p1"), [h for h in partlib.get("DC모터")["holes"] if h["id"] == "h1"][0]
    _boss = partlib.get("작은바퀴")["size"][1] / 2 + 1.0   # 도구한계: 보스 끝(로컬 y -5.5 = 타이어 반폭 4.5 + 보스 1, make-metasky-parts.mjs metaSmallWheel)은 연결점에 없다
    _c = _pg["pos"] + _pg["dir"] * (_boss - _pg["len"] / 2)   # 바퀴 가운데 = 모터 축 밑동 + 보스
    _wh = s4.place_next("작은바퀴", _Rw, "h1", _mo, "h1", offset=tuple(float(v) for v in _c - _mo.hole("h1")["pos"]), dir=[0, 0, _sg],
                        marks=[[float(v) for v in _pg["pos"] + _pg["dir"] * _pg["len"] / 2]], recv=True, joinOrder=1)
    s4.attach("5볼트", _Rw, {"p1": (_wh, "h1")}, joinOrder=2)
s4.cam = (1.58, 0.84, False, None, None, None); s4.camSrc = "fit"

# ── 5 ── 교재 78쪽 5번: 바퀴 반대쪽 앞 끝(판 x -55 줄)에 23브라켓 2개. 구멍 2개 탭은 판 아랫면, 구멍 3개 날개는 바깥(±Z)에서 아래로.
#   링 = 글자 A·B(z -35·-25) / G·H(z +25·+35) 4곳(mkfit3d 05_P 1.37px). 8볼트는 위에서(머리 위), 너트 4개는 탭 아래.
s5 = A.steps[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 바퀴 반대쪽 앞 끝에 23브라켓 2개를 판 아래에 대고, 위에서 8볼트를 끼워 아래에서 너트로 조여요. 구멍 3개 날개는 바깥에서 아래를 향해요."
for _sg, _hs in ((1, ("h105", "h92")), (-1, ("h1", "h14"))):   # (바깥 구멍, 안쪽 구멍). 2번에서 X축 180° 뒤집어 h1·h14 는 -Z, h105·h92 는 +Z
    _R = np.column_stack([(0, 0, _sg), (0, -1, 0), (_sg, 0, 0)]).astype(float)   # 탭(로컬 x)이 판 끝 줄 방향, 날개(+x)가 바깥
    _bs = [s5.attach("8볼트", np.eye(3), {"p1": (base, _h)}, hostPose=True, joinOrder=2) for _h in _hs]
    s5.recv("23브라켓", _R, {"h1": (_bs[0], "p1"), "h2": (_bs[1], "p1")}, dir=[0, -1, 0], against=(base, _hs[0]), holeThick=True, hostPose=True, joinOrder=1)
    for _b in _bs:
        s5.recv("너트", np.eye(3), {"h1": (_b, "p1")}, joinOrder=3)   # 볼트(2) 뒤 — 화살표가 볼트 끝에서 시작(G12)
s5.cam = (-1.58, 0.86, False, None, None, None); s5.camSrc = "fit"

# ── 6 ── 교재 76쪽 6번: 23브라켓 날개의 판에서 가장 먼 구멍(h5)에 바깥에서 10서포트 수나사를 끼우고, 날개 안쪽에서 너트. 링 = 양쪽 날개 맨 아래 구멍 2곳(책 확대).
s6 = A.steps[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 23브라켓 날개의 맨 아래 구멍에 바깥에서 10서포트를 끼우고, 날개 안쪽에서 너트로 조여요."
for _sg, _br in zip((1, -1), [q for q in s5.parts if q.n == "23브라켓"]):   # +Z, -Z
    _Rsp = np.column_stack([(1, 0, 0), (0, 0, _sg), (0, -_sg, 0)]).astype(float)   # 수나사(로컬 -y)가 안쪽
    _sp = s6.attach("10서포트", _Rsp, {"p1": (_br, "h5")}, joinOrder=1)
    _Rn = np.column_stack([(1, 0, 0), (0, 0, -_sg), (0, _sg, 0)]).astype(float)   # 너트 넓은 면(-y)이 날개 쪽
    _h, _nh = _br.hole("h5"), partlib.get("너트")["holes"][0]
    _wn = (_h["len"] + _nh["len"]) / 2   # 날개 두께·너트 두께의 반씩(연결점에서 계산)
    s6.place_next("너트", _Rn, "h1", _br, "h5", offset=(0, 0, -_sg * _wn), recv=True, dir=[0, 0, -_sg],
                  marks=[[float(v) for v in _sp.peg("p1")["pos"] + _sp.peg("p1")["dir"] * _sp.peg("p1")["len"] / 2]], joinOrder=2)
s6.cam = (-0.98, 1.22, False, None, None, None); s6.camSrc = "fit"

# ── 7 ── 교재 77쪽 7번: 판 앞 끝(x -55 줄) 바깥에 115프레임을 가로(±Z)로 같은 높이에 놓고, 135브라켓 2개의 탭을 둘 아래에 댄다.
#   링 = 판 x -55 줄 z ±15(5번 볼트 안쪽 C·F 옆 구멍)와 프레임 h5·h11(z ∓·±15). 8볼트 4 위에서, 너트 4 아래. 브라켓 다리는 앞 아래.
#   프레임 x 자리 = 브라켓 탭 두 구멍 간격(10)에서 계산 → 판 앞 끝과 2mm 틈(판 가장자리 여유 4 + 프레임 반폭 4 = 8).
s7 = A.steps[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 판 앞 끝에 115프레임을 나란히 대고, 135브라켓 2개를 판과 프레임 아래에 걸쳐요. 위에서 8볼트를 끼워 아래에서 너트로 조여요."
_RB7 = np.diag([1.0, -1.0, -1.0])   # 135브라켓: 탭(로컬 +x)이 뒤(판 쪽), 꺾인 다리는 앞 아래
_RF7 = np.column_stack([(0, 0, 1), (0, 1, 0), (-1, 0, 0)]).astype(float)   # 프레임 긴 축 = Z
for _ph, _fh in (("h27", "h5"), ("h79", "h11")):   # -Z, +Z
    _bp = s7.attach("8볼트", np.eye(3), {"p1": (base, _ph)}, hostPose=True, joinOrder=2)
    _br = s7.recv("135브라켓", _RB7, {"h2": (_bp, "p1")}, dir=[0, -1, 0], against=(base, _ph), holeThick=True, hostPose=True, joinOrder=1)
    if _fh == "h5":   # 프레임은 한 장 — 첫 브라켓의 앞 구멍(h1) 위에 앉힌다(두께 반씩)
        _lift = (_br.hole("h1")["len"] + partlib.get("115프레임")["holes"][0]["len"]) / 2
        _fr = s7.place_next("115프레임", _RF7, _fh, _br, "h1", offset=(0, _lift, 0), joinOrder=1)   # 책: 프레임은 띄우지 않고 제자리(앞 끝)에 그려져 있다
    _bf = s7.attach("8볼트", np.eye(3), {"p1": (_fr, _fh)}, joinOrder=2)
    s7.recv("너트", np.eye(3), {"h1": (_bp, "p1")}, joinOrder=3)
    s7.recv("너트", np.eye(3), {"h1": (_bf, "p1")}, joinOrder=3)
s7.cam = (-1.12, 0.98, False, None, None, None); s7.camSrc = "fit"

# ── 8 ── 교재 77쪽 8번(창고 2, 새 묶음): 315프레임 1 + 135브라켓 2(양 끝 아래) + 8볼트 4(위) + 너트 4(아래).
#   링 = 긴 방향 끝 열(1·15)의 A·C 줄(가운데 B 비움) = h1·h31, h15·h45. 탭은 프레임 폭 방향(10 = 두 구멍 간격), 다리는 C 쪽(앞 = -X)으로 아래.
s8 = A.steps[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 315프레임 양 끝 아래에 135브라켓을 대고, 위에서 8볼트 4개를 끼워 아래에서 너트로 조여요."
_fr8 = s8.place("315프레임", _RF7, (0, 1, 0))   # 긴 축 = Z, C 줄(로컬 z+5) = -X
for _hs in (("h1", "h31"), ("h15", "h45")):   # -Z 끝, +Z 끝 — (앞 C, 뒤 A)
    _bs = [s8.attach("8볼트", np.eye(3), {"p1": (_fr8, _h)}, joinOrder=2) for _h in _hs]
    _br8 = s8.recv("135브라켓", _RB7, {"h1": (_bs[0], "p1"), "h2": (_bs[1], "p1")}, dir=[0, -1, 0], against=(_fr8, _hs[0]), holeThick=True, joinOrder=1)
    for _b, _bh in zip(_bs, ("h1", "h2")):   # 너트는 브라켓 탭 아랫면에 닿게(두 구멍 두께의 반씩). recv 만 쓰면 C 줄 너트가 1mm 떴다(violations_meta 규칙9)
        _nl8 = partlib.get("너트")["holes"][0]["len"]
        s8.place_next("너트", np.eye(3), "h1", _br8, _bh, offset=(0, -(_br8.hole(_bh)["len"] + _nl8) / 2, 0), recv=True, dir=[0, -1, 0],
                      marks=[[float(v) for v in _b.peg("p1")["pos"] + _b.peg("p1")["dir"] * _b.peg("p1")["len"] / 2]], joinOrder=3)
s8.cam = (-1.01, 0.80, False, None, None, None); s8.camSrc = "fit"

# ── 9 ── 교재 77쪽 9번: 창고 2의 범퍼(8번 묶음)를 본체 앞 135브라켓 2개의 다리(45°)에 대고, 앞에서 8볼트 2·다리 뒤에서 너트 2.
#   링 = 다리의 맨 아래 구멍(h5) 2곳 ↔ 범퍼 프레임 C 줄(아래) 열 5·11(h5·h11, z ±15). 10번 책 정면 그림에서도 볼트가 아래 줄 열 5·11.
#   범퍼는 다리 면에 붙으므로 Z 축으로 45° 기울어 앞-위를 본다(그러면 범퍼 브라켓 다리가 곧게 아래로 = 책 그림과 같다).
s9 = A.steps[8]; s9.kw.pop("noPart", None)
import moves_meta as _mvk   # 범퍼 띄움 = 프레임 두께 + auto_hover 의 최소 간격(책 그림의 작은 틈)
s9.note = "[교재 9] 범퍼를 본체 앞 135브라켓 다리에 대고, 앞에서 8볼트 2개를 끼워 다리 뒤에서 너트로 조여요."
_c45 = 2 ** -0.5
_Rz45 = np.array([[_c45, -_c45, 0], [_c45, _c45, 0], [0, 0, 1.0]])
_n9 = _Rz45 @ np.array([0.0, 1, 0])   # 범퍼 앞면(다리 앞면) 방향 = 앞-위
_legs = sorted((q for q in s7.parts if q.n == "135브라켓"), key=lambda q: q.p[2])   # -Z, +Z
_fr9 = [q for q in s8.parts if q.n == "315프레임"][0]
_hf9, _hl9 = _fr9.hole("h5"), _legs[0].hole("h5")
_to = _hl9["pos"] + _n9 * (_hl9["len"] + _hf9["len"]) / 2   # 다리 앞면에 프레임 뒷면이 닿는 자리
_face = [_leg.hole("h5")["pos"] + _n9 * _leg.hole("h5")["len"] / 2 for _leg in _legs]
s9.move_made(Group("범퍼", list(s8.parts)), _Rz45, pivot=_hf9["pos"].copy(), shift=tuple(float(v) for v in _to - _hf9["pos"]),
             dir=[float(v) for v in _n9], hover=_hf9["len"] + _mvk.auto_hover.__defaults__[0], group="범퍼", recv=[_fr9], marks={id(_fr9): [[float(v) for v in m] for m in _face]})
_Rn9 = _Rz45 @ np.diag([1.0, -1.0, -1.0])   # 너트 넓은 면(-y)이 다리 쪽
for _leg, _fh in zip(_legs, ("h5", "h11")):
    _b = s9.attach("8볼트", _Rz45, {"p1": (_fr9, _fh)}, hostPose=True, joinOrder=2)
    _h, _nh = _leg.hole("h5"), partlib.get("너트")["holes"][0]
    s9.place_next("너트", _Rn9, "h1", _leg, "h5", offset=tuple(float(v) for v in -_n9 * (_h["len"] + _nh["len"]) / 2), recv=True, dir=[float(v) for v in -_n9],
                  marks=[[float(v) for v in _b.peg("p1")["pos"] + _b.peg("p1")["dir"] * _b.peg("p1")["len"] / 2]], joinOrder=3)
s9.cam = (-1.01, 0.93, False, None, None, None); s9.camSrc = "fit"

# ── 10 ── 교재 78쪽 10번: 범퍼(8번)의 135브라켓 2개(z ±35) 곧게 선 다리 가운데 구멍 h4 앞에 315프레임을 세워 대고, 앞에서 8볼트 2·다리 뒤에서 너트 2.
#   링 = 새 프레임 B 줄 1·15열(h16·h30, z ±35) ↔ 다리 h4. 프레임 A 줄이 위(책 글자 A·B·C).
s10 = A.steps[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 315프레임을 범퍼 브라켓 다리 앞에 대고, 앞에서 8볼트 2개를 끼워 다리 뒤에서 너트로 조여요."
_RF10 = np.column_stack([(0, 0, 1), (-1, 0, 0), (0, -1, 0)]).astype(float)   # 선 프레임: 긴 축 = Z, 두께 = X, C 줄 = 아래
_RB10 = np.array([[0.0, -1, 0], [1, 0, 0], [0, 0, 1]])   # 볼트: 앞(-X)에서 뒤로
_RN10 = _RB10 @ np.diag([1.0, -1.0, -1.0])   # 너트 넓은 면이 다리 쪽
_leg10 = sorted((q for q in s8.parts if q.n == "135브라켓"), key=lambda q: q.p[2])   # -Z, +Z (9번에서 옮긴 자세)
_n10 = np.array([-1.0, 0, 0])   # 다리 앞면 방향
_h4 = [_leg.hole("h4") for _leg in _leg10]
_hf10, _hn10 = partlib.get("315프레임")["holes"][15], partlib.get("너트")["holes"][0]
_off = _n10 * (_h4[0]["len"] + _hf10["len"]) / 2
_fr10 = s10.place_next("315프레임", _RF10, "h16", _leg10[0], "h4", offset=tuple(float(v) for v in _off), dir=[-1.0, 0, 0], joinOrder=1)   # 화살표·링은 볼트·너트가 그린다
for _leg, _fh, _h in zip(_leg10, ("h16", "h30"), _h4):
    _b = s10.attach("8볼트", _RB10, {"p1": (_fr10, _fh)}, joinOrder=2)
    s10.place_next("너트", _RN10, "h1", _leg, "h4", offset=tuple(float(v) for v in -_n10 * (_h["len"] + _hn10["len"]) / 2), recv=True, dir=[1.0, 0, 0],
                   marks=[[float(v) for v in _b.peg("p1")["pos"] + _b.peg("p1")["dir"] * _b.peg("p1")["len"] / 2]], joinOrder=3)
s10.cam = (-1.50, 0.88, False, None, None, None); s10.camSrc = "fit"

# ── 11 ── 교재 78쪽 11번: 앞 끝 옆(±Z)의 10서포트(6번) 2개에 바깥에서 데코바퀴를 끼우고(육각 홈 = 안쪽), 바깥에서 5볼트 1개씩 서포트 암나사에 조인다.
s11 = A.steps[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 앞쪽 10서포트 양쪽에 데코바퀴를 바깥에서 끼우고, 바깥에서 5볼트를 1개씩 조여요."
for _sg, _sp, _br in zip((1, -1), [q for q in s6.parts if q.n == "10서포트"], [q for q in s5.parts if q.n == "23브라켓"]):   # +Z, -Z
    _Rd = np.column_stack([(1, 0, 0), (0, 0, _sg), (0, -_sg, 0)]).astype(float)   # 바퀴·볼트 로컬 +y = 바깥(+y 면 = 볼트 머리 자리, -y 면 = 육각 홈)
    _bd = s11.attach("5볼트", _Rd, {"p1": (_sp, "h1")}, joinOrder=2)
    _wl = (_br.hole("h5")["len"] + [h for h in partlib.get("데코바퀴")["holes"] if h["id"] == "h1"][0]["len"]) / 2   # 바퀴 안쪽 면이 브라켓 면에 닿는다. 바퀴는 볼트가 아니라 서포트에 먼저 끼우므로 recv 를 쓰지 않는다(검증 '방향 어긋남')
    s11.place_next("데코바퀴", _Rd, "h1", _br, "h5", offset=(0, 0, _sg * _wl), dir=[0, 0, _sg], joinOrder=1)
s11.cam = (-1.50, 0.88, False, None, None, None); s11.camSrc = "eye"

# ── 12 ── 교재 78쪽 12번(창고 3, 새 묶음): 건전지 케이스(날개가 위, 몸은 아래) 날개 위에 메인보드1 날개를 겹치고, 30서포트 2 를 버튼 쪽(+X 뒤) 양 모서리에 세워 아래에서 8볼트 2 로 조인다.
#   링 = 두 날개의 모서리 구멍. 버튼·30서포트 = 차의 뒤(+X). 날개 긴 구멍 줄은 X 방향(z=±35).
s12 = A.steps[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 건전지 케이스 날개 위에 메인보드 날개를 겹치고, 버튼 쪽 양 모서리에 30서포트를 세운 뒤 아래에서 8볼트 2개를 조여요."
_R12c = np.column_stack([(0, 0, 1), (0, -1, 0), (1, 0, 0)]).astype(float)   # 케이스: 뒤집어 날개가 위
_R12m = np.column_stack([(0, 0, -1), (0, 1, 0), (1, 0, 0)]).astype(float)   # 메인보드: 버튼 쪽(로컬 +z)이 +X
_R12sp = np.diag([1.0, -1.0, -1.0])   # 30서포트: 수나사 위·암나사 아래
_cs12 = s12.place("건전지 케이스", _R12c, (0, partlib.get("건전지 케이스")["size"][1] / 2, 0), joinOrder=1)
_b12 = [s12.attach("8볼트", np.diag([1.0, -1.0, -1.0]), {"p1": (_cs12, _h)}, joinOrder=3) for _h in ("h14", "h1")]   # 케이스 h14·h1 = 메인보드 h1·h14 아래
_mb12 = s12.recv("메인보드1", _R12m, {"h1": (_b12[0], "p1"), "h14": (_b12[1], "p1")}, dir=[0, 1, 0], against=(_cs12, "h14"), holeThick=True, joinOrder=1)
for _b, _h in zip(_b12, ("h1", "h14")):
    s12.recv("30서포트", _R12sp, {"h1": (_b, "p1")}, dir=[0, 1, 0], against=(_mb12, _h), holeThick=True, joinOrder=2)
# 건전지 선 = 짧은 토막만(케이스 버튼 쪽 면에서 나온다, 모터선 표시 규칙)
_cy = float(_cs12.p[1])
s12.kw["bands"] = [{"pts": [[35.5, _cy, 0], [41.0, _cy - 1.0, 1.0], [46.0, _cy - 3.5, 3.0]], "closed": False, "r": 1.2, "color": 0x111111, "follow": "12:%d" % s12.parts.index(_cs12)}]
# 모드 불(리모컨 모드 1번) — 메타 메인보드 좌표의 1번 칸(부품사전: x -15.5, z -15.5, 높이 6.3). cable3_meta.mode_mark 는 큐보 좌표라 모양·색만 같게 둔다
s12.kw["bands"].append({"pts": [[round(float(v), 2) for v in _mb12.p + _mb12.R @ np.array([-15.5 + _dx, 6.3, -15.5])] for _dx in (-1.6, 1.6)], "closed": False, "r": 1.45, "color": 0x29a9e0, "follow": "12:%d" % s12.parts.index(_mb12)})   # follow = 메인보드가 떠 있는 결합 전 화면에서도 띠가 보드를 따라간다
s12.cam = (1.01, 0.84, False, None, None, None); s12.camSrc = "fit"

# ── 13 ── 교재 79쪽 13번: 창고 3 묶음을 본체 20서포트 4(2번) 위에 얹고 위에서 8볼트 4.
#   링 = 날개 구멍 X -5·+45, Z ±35(20서포트 끝과 가장 가까운 구멍을 계산).
s13 = A.steps[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 메인보드 묶음을 20서포트 4개 위에 얹고, 위에서 8볼트 4개를 끼워 조여요."
_sps = [q for q in s2.parts if q.n == "20서포트"]
_top = [q.hole("h1")["pos"] + np.array([0, q.hole("h1")["len"] / 2, 0]) for q in _sps]
_ref = _cs12.hole("h26")   # 케이스 h26 = 앞(-X 쪽) +Z 구멍
_at = min((t for t in _top), key=lambda t: (t[0], -t[2]))
_shift = _at - (_ref["pos"] - np.array([0, _ref["len"] / 2, 0]))
s13.move_made(Group("12번", list(s12.parts)), np.eye(3), pivot=_cs12.p.copy(), shift=tuple(float(v) for v in _shift), dir=[0, 1, 0],
              hover=float(partlib.get("건전지 케이스")["size"][1]) + mv.auto_hover.__defaults__[0], group="메인보드", recv=[_cs12], marks={id(_cs12): [[float(v) for v in t] for t in _top]})
_mhs = [min((c["id"] for c in partlib.get("메인보드1")["holes"]), key=lambda h: float(np.linalg.norm((_mb12.hole(h)["pos"] - t)[[0, 2]]))) for t in _top]
for _h in _mhs:
    s13.attach("8볼트", np.eye(3), {"p1": (_mb12, _h)}, hostPose=True, joinOrder=2)
s13.kw["bands"] = [dict(b, pts=[[float(v) for v in np.array(pt) + _shift] for pt in b["pts"]]) for b in s12.kw["bands"]]
s13.kw["bandsHideAt"] = [14]   # 14번은 새 창고(뒤 날개)라 본체의 선을 숨긴다
s13.cam = (-0.93, 0.63, False, None, None, None); s13.camSrc = "fit"

# ── 14 ── 교재 79쪽 14번(창고 4, 새 묶음 = 뒤 날개): 315프레임 2장(긴 축 Z, 3열 겹침, -Z 쪽이 위층) + 양 끝 위에 17프레임 2(뒤 +X 로 뻗음), 위에서 8볼트 6·아래에서 너트 6.
#   링 = 아래층 A(+Z) 열1·14, 위층 B(-Z) 열2·15 의 앞·뒤 줄, 17프레임 h1·h3. 책 15번 그림에서 날개 앞 줄 A 열7·B 열9 가 z=±35(30서포트 자리).
s14 = A.steps[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 315프레임 2장을 세 칸 겹치고, 양 끝 위에 17프레임을 올려요. 위에서 8볼트 6개를 끼워 아래에서 너트로 조여요."
_RW = np.column_stack([(0, 0, -1), (0, 1, 0), (1, 0, 0)]).astype(float)   # 날개 프레임: 열1 = +Z 끝, h1~h15 줄 = 뒤(+X)
_RNu = np.diag([1.0, -1.0, -1.0])   # 판 아래 너트: 넓은 면(-y)이 위(판 쪽, G3)
_wa = s14.place("315프레임", _RW, (0, partlib.get("315프레임")["size"][1] / 2, 30), joinOrder=1)   # 3열 겹침 = 27열(z -65~+65), 묶음 가운데가 원점
def _onto(_hole):   # 프레임 한 장 위에 얹는 높이 = 두 구멍 두께의 반씩(연결점에서 계산)
    return (0, (_hole["len"] + partlib.get("315프레임")["holes"][0]["len"]) / 2, 0)
_wb = s14.place_next("315프레임", _RW, "h2", _wa, "h14", offset=_onto(_wa.hole("h14")), dir=[0, 1, 0], joinOrder=1)   # B 열2 = A 열14
_ends = [s14.place_next("17프레임", np.eye(3), "h1", _fr, _h, offset=_onto(_fr.hole(_h)), dir=[0, 1, 0], joinOrder=2)
         for _fr, _h in ((_wa, "h31"), (_wb, "h45"))]   # +Z 끝(A 열1 앞 줄), -Z 끝(B 열15 앞 줄). 17프레임 h1 = 앞 줄, h3 = 뒤 줄
for _top, _hs in ((_wb, ("h32", "h2")), (_ends[0], ("h1", "h3")), (_ends[1], ("h1", "h3"))):   # 가운데(B 열2), +Z 끝, -Z 끝 — (앞 줄, 뒤 줄)
    for _h in _hs:
        _b = s14.attach("8볼트", np.eye(3), {"p1": (_top, _h)}, joinOrder=3)
        s14.recv("너트", _RNu, {"h1": (_b, "p1")}, joinOrder=4)
s14.cam = (1.32, 0.67, False, None, None, None); s14.camSrc = "fit"

# ── 15 ── 교재 79쪽 15번: 14번 뒤 날개(창고 4)를 본체 30서포트 2 수나사 위에 얹고 위에서 너트 2.
#   링 = 30서포트 수나사 2(z=±35) ↔ 날개 앞 줄(-X 줄) A 열7(h37)·B 열9(h39). 17프레임은 뒤(+X). A(아래층)가 서포트 윗면에 닿고 B 쪽은 프레임 두께만큼 뜬다.
s15 = A.steps[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 뒤 날개를 30서포트 2개의 수나사에 끼우고, 위에서 너트 2개로 조여요."
_sp15 = sorted((q for q in s12.parts if q.n == "30서포트"), key=lambda q: -q.p[2])   # +Z, -Z
_pg = _sp15[0].peg("p1")
_hA = _wa.hole("h37")
_sh15 = _pg["pos"] - _pg["dir"] * _pg["len"] / 2 + np.array([0, _hA["len"] / 2, 0]) - _hA["pos"]   # A 구멍 아랫면 = 수나사 밑동(서포트 윗면)
s15.move_made(Group("14번", list(s14.parts)), np.eye(3), pivot=_wa.p.copy(), shift=tuple(float(v) for v in _sh15), dir=[0, 1, 0],
              hover=float(_pg["len"]) + mv.auto_hover.__defaults__[0], group="뒤날개", recv=[_wa, _wb],
              marks={id(_f): [[float(v) for v in _q.peg("p1")["pos"] + _q.peg("p1")["dir"] * _q.peg("p1")["len"] / 2]] for _f, _q in ((_wa, _sp15[0]), (_wb, _sp15[1]))})
for _s, _fr, _h in ((_sp15[0], _wa, "h37"), (_sp15[1], _wb, "h39")):
    _nh = partlib.get("너트")["holes"][0]
    s15.place_next("너트", np.eye(3), "h1", _fr, _h, offset=(0, (_fr.hole(_h)["len"] + _nh["len"]) / 2, 0), recv=True, dir=[0, 1, 0],
                   marks=[[float(v) for v in _s.peg("p1")["pos"] + _s.peg("p1")["dir"] * _s.peg("p1")["len"] / 2]], joinOrder=2)
s15.cam = (1.57, 0.3, False, None, None, None); s15.camSrc = "eye"

# ── 16 ── 교재 80쪽 16번: 케이블 연결(부품 없음). 전원선 = 케이스 뒤 면 → 메인보드 BAT, 왼쪽(+Z) 모터 → L, 오른쪽(-Z) → R. 검정 선이 아래(보드 로컬 +z = 세계 +X).
#   좌표(16번 그려지는 자세): 모터 선 토막 끝 (61, -15.5, ±9.5) · L/R 잭 (17.5, 36.4, ±21.5) · BAT (60.5, 31.5, 16.5). 긴 중간 선은 그리지 않고 양 끝에서 짧게 나온다.
s16 = A.steps[15]; s16.kw["madeNoPart"] = True   # 부품 없이 선만 잇는 번호(noPart 는 둔다) — madeNoPart 가 없으면 화면이 "아직 안 만듦"으로 읽는다
s16.note = "[교재 16] 전원 케이블을 연결해요. 왼쪽 모터 선은 메인보드 왼쪽(L), 오른쪽 모터 선은 오른쪽(R)에 검정 선이 아래로 오게 꽂아요."
_line = lambda pts, c, r=0.7: {"pts": [[round(float(v), 2) for v in q] for q in pts], "closed": False, "r": r, "color": c}
_w16 = [_line([(60.5, 17.4, 0), (66, 18, 2), (68, 24, 9), (68, 30, 15), (64.5, 31.5, 16.5)], 0x111111, 1.2),   # 전원선
        _line([(60.5, 31.5, 16.5), (65, 31.5, 16.5)], 0x111111, 2.4)]                                            # BAT 잭
for _sg, _tie in ((1, 0xef4444), (-1, 0x38a3ff)):   # 긴 중간 선은 그리지 않는다(5_부품사전 "메인보드 연결" 2) — 양 끝 잭에서 짧게 나오는 2선만
    for _c, _my, _jx in ((0x111111, -15.5 - 1.44 * _sg, 19.0), (0xffffff, -15.5 + 1.44 * _sg, 16.0)):
        _w16.append(_line([(61, _my, 9.5 * _sg), (68, _my + 1, 10.5 * _sg)], _c, 0.9))            # 모터 쪽
        _w16.append(_line([(_jx, 41, 21.5 * _sg), (_jx, 46, 21.5 * _sg), (_jx + 3, 49, 22 * _sg)], _c, 0.9))   # 메인보드 잭 쪽
    _w16.append(_line([(_jx, 36.2, 21.5 * _sg), (_jx, 41.5, 21.5 * _sg)], 0x111111, 1.6))   # 2핀 잭
    _w16.append(_line([(16.0, 39, 21.5 * _sg), (19.0, 39, 21.5 * _sg)], _tie, 1.9))             # 색 띠(메인보드 쪽, 핀 줄 방향)
    _w16.append(_line([(62, -16.94, 9.5 * _sg), (62, -14.06, 9.5 * _sg)], _tie, 1.7))           # 색 띠(모터 쪽)
s16.kw["bands"] = _w16 + [{k: v for k, v in s13.kw["bands"][1].items() if k != "follow"}]   # 모드 불은 13번에서 옮긴 자리 그대로
A.meta["finalBands"] = s16.kw["bands"]
s16.cam = (-0.75, 0.9, False, None, None, None); s16.camSrc = "eye"

# ── 창고 정리(A3) — 책 그림 기준: 새 묶음 번호는 앞 창고를 숨기고(hideMade), 합치는 번호는 합쳐 보이는 번호(showMade)를 적는다 ──
_HIDE = {8: range(1, 8), 12: range(1, 12), 14: range(1, 14)}   # 8 = 315프레임 범퍼, 12 = 메인보드 묶음, 14 = 뒤 날개 — 책에 앞 조립품이 없다
_SHOW = {9: [8], 13: [12], 15: [14]}   # 9·13·15 책 그림 = 새 묶음을 본체에 합침
for _n, _v in _HIDE.items(): A.steps[_n - 1].kw["hideMade"] = {str(_k): 1 for _k in _v}
for _n, _v in _SHOW.items(): A.steps[_n - 1].kw["showMade"] = [str(_k) for _k in _v]
import stepchecks_meta; stepchecks_meta.apply(A, "met06")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
# 도구한계: auto_hover 의 '순서 쌓기'가 맞은편 서포트(같은 축, 같은 dir)를 아래에 먼저 낀 부품으로 읽어 6번 너트를 가운데 너머까지 띄운다(좌우 너트가 서로 지나침) → 6번 너트만 auto_hover 의 최소 규칙(자기 길이 + gap)으로 다시 계산
for _q in s6.parts:
    if _q.n == "너트": _q.extra["hover"] = round(float(mv._len_along(_q, np.array(_q.extra["dir"], float)) + mv.auto_hover.__defaults__[0]), 1)
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.meta["finalSlot"] = 0; A.meta["lift"]["17"] = A.meta["lift"].get("16", 0.0)   # 완성 화면: 창고 1, 16번과 같은 올림(감독.md 완성 마무리 2)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
_fdef = _o.path.join(_d0, "met06_def.json"); _df = json.load(open(_fdef, encoding="utf-8")); _df["lift"] = A.meta.get("lift") or {}   # 검사(design-verify 바닥 기준)가 화면과 같은 올림을 읽게
json.dump(_df, open(_fdef, "w", encoding="utf-8"), ensure_ascii=False)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met06_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met06_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
