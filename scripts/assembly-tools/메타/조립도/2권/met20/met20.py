# 메타 2권 레이싱로봇 포뮬러(교재 122~130쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 32개 종류):
#   메인프레임 2
#   22브라켓 4
#   5볼트 22
#   20서포트 4
#   너트 45
#   DC모터 2
#   37프레임 2
#   링크볼트 5
#   115프레임 1
#   17프레임 2
#   8볼트 35
#   23브라켓 2
#   작은바퀴 2
#   5서포트 2
#   링크너트 2
#   중간바퀴 2
#   32모터볼트 2
#   315프레임 2
#   111프레임 2
#   서보모터 1
#   135브라켓 2
#   모터 혼 1
#   10서포트 1
#   30서포트 4
#   LED 2
#   메인보드1 1
#   건전지 케이스 1
#   40서포트 2
#   323프레임 1
#   39브라켓 2
#   3P 케이블 2
#   리모컨 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib_meta.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib_meta import *
import partlib_meta as partlib

A = Asm("met-2-met20", "레이싱로봇 포뮬러", "교재 122~130쪽 · 레이싱로봇 포뮬러 (1~25단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="리모컨은 조립하지 않는 부품이에요. 3P 케이블은 25번에서 선으로 보여 줘요. 8볼트·너트는 조립도 개수가 기준이에요.", guideMode="mates", qtyOverride={"8볼트": 37, "너트": 47})   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met20_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met20_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 122, 2: 122, 3: 122, 4: 123, 5: 123, 6: 123, 7: 124, 8: 124, 9: 124, 10: 125, 11: 125, 12: 125, 13: 126, 14: 126, 15: 126, 16: 127, 17: 127, 18: 127, 19: 128, 20: 128, 21: 128, 22: 129, 23: 129, 24: 129, 25: 130}
_USED = {1: '메인프레임 1, 22브라켓 4, 5볼트 8', 2: '20서포트 4, 너트 4', 3: 'DC모터 2, 5볼트 4', 4: '37프레임 2, 링크볼트 2, 너트 2', 5: '115프레임 1, 17프레임 1, 8볼트 2, 너트 2', 6: '링크볼트 2, 너트 2', 7: '23브라켓 2, 8볼트 4, 너트 4', 8: '작은바퀴 2, 5서포트 2, 5볼트 2', 9: '링크너트 2', 10: '중간바퀴 2, 32모터볼트 2, 너트 2', 11: '315프레임 2, 111프레임 2, 8볼트 8, 너트 8', 12: '서보모터 1, 8볼트 3, 너트 3', 13: '135브라켓 2, 8볼트 4, 너트 4', 14: '17프레임 1, 모터 혼 1, 8볼트 1, 너트 1', 15: '10서포트 1, 너트 1', 16: '8볼트 1', 17: '30서포트 4, 5볼트 4', 18: '너트 4, 링크볼트 1', 19: '메인프레임 1, 8볼트 4, 너트 4', 20: 'LED 2, 8볼트 4, 너트 4', 21: '메인보드1 1, 건전지 케이스 1, 40서포트 2, 8볼트 2', 22: '8볼트 4', 23: '323프레임 1, 39브라켓 2, 5볼트 4', 24: '너트 2', 25: '3P 케이블 2'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 1, 5: 2, 6: 1, 7: 1, 8: 3, 9: 1, 10: 1, 11: 4, 12: 4, 13: 4, 14: 5, 15: 5, 16: 4, 17: 4, 18: 1, 19: 1, 20: 1, 21: 6, 22: 1, 23: 7, 24: 1, 25: 1}
_HIST = {5: '새 묶음은 창고 2에서 시작', 6: '창고 2 묶음을 불러와 창고 1 묶음과 합침', 8: '새 묶음은 창고 3에서 시작', 9: '창고 3 묶음을 불러와 창고 1 묶음과 합침', 11: '새 묶음은 창고 4에서 시작', 14: '새 묶음은 창고 5에서 시작', 16: '창고 5 묶음을 불러와 창고 4 묶음과 합침', 18: '창고 4 묶음을 불러와 창고 1 묶음과 합침', 21: '새 묶음은 창고 6에서 시작', 22: '창고 6 묶음을 불러와 창고 1 묶음과 합침', 23: '새 묶음은 창고 7에서 시작', 24: '창고 7 묶음을 불러와 창고 1 묶음과 합침'}
for _n in range(1, 26):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# 창고 정리(04): 책 그림 기준. hideMade = 책에 안 보이는 앞 창고 번호, showMade = 이 번호에서 합쳐 보이는 번호(6·9·16·18·22·24번 합치기)
_HIDE = {5: range(1, 5), 8: range(1, 8), 11: range(1, 11), 12: range(1, 11), 13: range(1, 11), 14: range(1, 14), 15: range(1, 14), 16: range(1, 11), 17: range(1, 11), 21: range(1, 21), 23: range(1, 23)}
_SHOW = {6: [5], 9: [8], 16: [14, 15], 18: [11, 12, 13, 14, 15, 16, 17], 22: [21], 24: [23]}
for _n, _js in _HIDE.items(): A.steps[_n - 1].kw["hideMade"] = {str(_j): "창고 %d" % _SLOT[_j] for _j in _js}
for _n, _js in _SHOW.items(): A.steps[_n - 1].kw["showMade"] = _js
# ── 1 ── (교재 124쪽 1번) 메인프레임(검은 면 위)의 분홍 링에 22브라켓 4개, 5볼트 8개를 아랫면(금색 면)에서 브라켓 나사산 구멍에 조인다
s1 = A.steps[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 메인프레임의 분홍 링 구멍에 22브라켓 4개를 올리고 5볼트 8개를 아래에서 조여요."
_b = partlib.get("5볼트"); _head = _b["size"][1] - _b["pegs"][0]["len"]   # 아랫면에서 조인 볼트 머리 두께(부품 DB)
base = s1.place("메인프레임", Ry(90), (0, 1 + _head, 0))   # 긴 쪽 = Z, 볼트 머리가 바닥에 닿게 긴 쪽 = Z, 열1 끝 = -Z(뒤), 행A 쪽 = +X
# 브라켓마다 (R, 바깥 구멍(브라켓 h1), 안쪽 구멍(h2)) — 날개가 긴 가장자리 쪽(±X)
for R_br, out_h, in_h in ((Ry(180), "h104", "h91"), (Ry(180), "h99", "h86"), (Ry(0), "h21", "h34"), (Ry(0), "h26", "h39")):
    b1 = s1.attach("5볼트", Rx(180), {"p1": (base, out_h)}, dir=[0, -1, 0], joinOrder=2)
    b2 = s1.attach("5볼트", Rx(180), {"p1": (base, in_h)}, dir=[0, -1, 0], joinOrder=2)
    s1.recv("22브라켓", R_br, {"h1": (b1, "p1"), "h2": (b2, "p1")}, dir=[0, 1, 0], against=(base, out_h), holeThick=True, joinOrder=1)
# ── 2 ── 교재 122쪽 2번: 1번 묶음을 긴 축(Z) 둘레로 180° 뒤집어 금색 면·볼트 머리가 위, 브라켓은 아래. 20서포트 4개를 위에서 판 구멍에 세우고(수나사가 아래로 지나감) 판 아래에서 너트 4개.
#   분홍 링 4곳(holefit 02_P 격자): 2·7열의 줄1·줄8 = 뒤집은 판의 x ±35, z -45·+5 = 판 구멍 h12·h116·h6·h110. 책에는 뒤집기 화살표가 없지만 그림이 뒤집혀 있어 뒤집기 장면을 둔다.
s2 = A.steps[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 1번 조립을 뒤집어 금색 면이 위로 오게 놓아요. 20서포트 4개를 메인프레임 구멍에 위에서 끼우고, 판 아래에서 너트 4개로 조여요."
_FZ = np.diag([-1.0, -1.0, 1.0]); _piv = base.p.copy()
_ylo = min(float((_FZ @ (q.p - _piv))[1] + _piv[1] - (np.abs(_FZ @ q.R) @ (np.array(q.conn.get("size") or partlib.get(q.n)["size"], float) / 2))[1]) for q in s1.parts)   # 뒤집었을 때 가장 낮은 면(22브라켓 날개)을 바닥에
s2.move_made(Group("1번 조립", list(s1.parts)), _FZ, pivot=_piv, shift=(0, -_ylo, 0), dir=[0, 1, 0], hover=0.01, group="1번 조립 뒤집기", noGuide=True)
s2.kw["bookMark"] = {"type": "flip", "label": "1 뒤집기"}
for _h in ("h12", "h116", "h6", "h110"):
    _sp = s2.attach("20서포트", np.eye(3), {"p1": (base, _h)}, hostPose=True, joinOrder=3)
    s2.place_rest("너트", np.diag([1.0, -1.0, -1.0]), "h1", base, _h, toward=(0, -1, 0), via=(_sp, "p1"), recv=True, dir=[0, -1, 0], joinOrder=4, hostPose=True)
s2.cam = (0.93, 0.71, False, None, None, None); s2.camSrc = "fit"   # axes_fit 02_P 0.76px
# ── 3 ── 교재 122쪽 3번: 아래로 내려온 22브라켓 4개 바깥 면에 DC모터 2개의 귀를 대고 5볼트 4개(모터마다 2개)를 귀 → 브라켓 순서로 조인다(너트 없음).
#   분홍 링: 브라켓 아래 구멍(h4) ↔ 모터 귀 가운데 구멍(h6·h7). 모터 두 개 모두 케이블(몸통 +x 끝)이 책 그림 오른쪽 = -Z, 육각 축은 바깥(±X).
s3 = A.steps[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] DC모터 2개를 22브라켓 바깥에 대고 5볼트 4개로 조여요(모터마다 2개씩). 두 모터 모두 케이블이 뒤(-Z)로 나가고 육각 축은 바깥을 봐요."
_brk = [q for q in s1.parts if q.n == "22브라켓"]
_Z = np.array([0.0, 0.0, 1.0])
for _sg in (1.0, -1.0):   # +X 모터(책 앞쪽), -X 모터(책 뒤쪽)
    _X = np.array([_sg, 0.0, 0.0])
    _mine = sorted([q for q in _brk if q.p[0] * _sg > 0], key=lambda q: q.p[2])   # [뒤(-Z) 브라켓, 앞 브라켓]
    _R = np.column_stack([-_Z, _X, np.cross(-_Z, _X)])   # 몸통 +x(케이블·축 쪽 끝) = -Z, 육각 축(+y) = 바깥
    _ear = partlib.get("DC모터"); _hb = _mine[0].hole("h4")
    _off = _X * (next(h["len"] for h in _ear["holes"] if h["id"] == "h7") + _hb["len"]) / 2   # 귀 두께·브라켓 두께의 절반씩(부품 DB) — 귀 안쪽 면이 브라켓 바깥 면에 닿는다
    _mo = s3.place_next("DC모터", _R, "h7", _mine[0], "h4", offset=_off, dir=[float(v) for v in _X], joinOrder=1)
    for _h in ("h7", "h6"):
        s3.attach("5볼트", np.column_stack([np.cross(_X, [0.0, 1.0, 0.0]), _X, np.cross(np.cross(_X, [0.0, 1.0, 0.0]), _X)]), {"p1": (_mo, _h)}, joinOrder=2)
s3.cam = (1.6, 1.2, False, None, None, None); s3.camSrc = "fit"   # axes_fit 03_P 0.46px
# ── 4 ── 교재 123쪽 4번: 앞(+Z) 끝 모서리 구멍 2곳(A·H열, 메인프레임 h1·h105) 밑에 37프레임을 대고 링크볼트를 위에서, 너트를 아래에서. 링크볼트가 조향 바퀴 틀의 회전축.
#   분홍 링: 메인프레임 앞 끝 모서리 h1·h105 ↔ 왼쪽 37프레임 C열 7행(h7) · 오른쪽 37프레임 A열 7행(h21). 프레임 긴 쪽 = Z, 인쇄 1행이 앞(+Z).
s4 = A.steps[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 37프레임 2개를 메인프레임 앞쪽 모서리 구멍 밑에 대고, 링크볼트를 위에서 끼운 뒤 아래에서 너트로 조여요. 37프레임이 돌 수 있어야 해요."
for _mh, _fh in (("h1", "h7"), ("h105", "h21")):   # -X(화면 왼쪽), +X(화면 오른쪽)
    _lb = s4.attach("링크볼트", np.eye(3), {"p1": (base, _mh)}, hostPose=True, dir=[0, 1, 0], joinOrder=2)
    _fr = s4.recv("37프레임", Ry(90), {_fh: (_lb, "p1")}, dir=[0, -1, 0], against=(base, _mh), holeThick=True, hostPose=True, joinOrder=1)
    s4.place_rest("너트", np.diag([1.0, -1.0, -1.0]), "h1", _fr, _fh, toward=(0, -1, 0), via=(_lb, "p1"), recv=True, dir=[0, -1, 0], joinOrder=3, hostPose=True)
s4.cam = (0.0, 0.84, False, None, None, None); s4.camSrc = "fit"   # mkfit3d 04_P 0.72px
# ── 5 ── 교재 123쪽 5번: 새 창고 — 115프레임 밑에 17프레임을 대고(115 5·11열 ↔ 17 1·7열), 8볼트를 위에서 2개, 너트를 아래에서 2개.
#   분홍 링: 115프레임 5열·11열(h5·h11) ↔ 17프레임 1열·7열(h1·h7). 두 프레임 모두 1열이 화면 왼쪽(-X).
s5 = A.steps[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 115프레임 5열·11열 밑에 17프레임 1열·7열을 맞대고, 8볼트 2개를 위에서 끼운 뒤 아래에서 너트로 조여요."
_f115 = s5.place("115프레임", np.eye(3), (0, 7.0, 0))   # 새 창고 첫 부품: 볼트 끝이 바닥에 오는 높이
_b5 = [s5.attach("8볼트", np.eye(3), {"p1": (_f115, _h)}, dir=[0, 1, 0], joinOrder=2) for _h in ("h5", "h11")]
_f17 = s5.recv("17프레임", np.eye(3), {"h1": (_b5[0], "p1"), "h7": (_b5[1], "p1")}, dir=[0, -1, 0], against=(_f115, "h5"), holeThick=True, joinOrder=1)
for _b, _h in zip(_b5, ("h1", "h7")):
    s5.place_rest("너트", np.diag([1.0, -1.0, -1.0]), "h1", _f17, _h, toward=(0, -1, 0), via=(_b, "p1"), recv=True, dir=[0, -1, 0], joinOrder=3, holeFace=True)
s5.cam = (0.02, 0.81, False, None, None, None); s5.camSrc = "fit"   # mkfit3d 05_P 0.38px
# ── 6 ── 교재 123쪽 6번: 5번 묶음(115·17프레임)을 두 37프레임 앞 끝 위에 얹고(115 1·15열 ↔ 왼쪽 37 C열 1행 · 오른쪽 37 A열 1행), 링크볼트 2개를 위에서, 너트 2개를 아래에서.
#   분홍 링 4곳: 115프레임 1·15열(h1·h15) ↔ 왼쪽 37프레임 h1 · 오른쪽 37프레임 h15. 링크볼트 한 곳씩이라 연결대가 돌 수 있다(조향 링크).
s6 = A.steps[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 5번에서 만든 115·17프레임을 두 37프레임 앞쪽 끝 위에 얹고, 링크볼트 2개를 위에서 끼운 뒤 아래에서 너트로 조여요. 연결대가 돌 수 있어야 해요."
_fr4 = [q for q in s4.parts if q.n == "37프레임"]   # [왼쪽, 오른쪽]
import moves_meta as mv
_ha, _hb = _f115.hole("h1"), _fr4[0].hole("h1")
s6.move_made(Group("5번 조립", list(s5.parts)), np.eye(3), shift=_hb["pos"] + np.array([0, (_ha["len"] + _hb["len"]) / 2, 0]) - _ha["pos"], dir=[0, 1, 0], hover=mv._len_along(_f115, np.array([0.0, 1.0, 0.0])) + mv.auto_hover.__defaults__[0], group="연결대 올리기", noGuide=True)   # 띄움 = G1c(자기 길이 + 기본 여유)
for _fr, _fh, _bh in ((_fr4[0], "h1", "h1"), (_fr4[1], "h15", "h15")):
    _lb = s6.attach("링크볼트", np.eye(3), {"p1": (_f115, _bh)}, dir=[0, 1, 0], joinOrder=2)
    s6.place_rest("너트", np.diag([1.0, -1.0, -1.0]), "h1", _fr, _fh, toward=(0, -1, 0), via=(_lb, "p1"), recv=True, dir=[0, -1, 0], joinOrder=3, hostPose=True)
s6.cam = (-0.02, 0.86, False, None, None, None); s6.camSrc = "fit"   # mkfit3d 06_M 2.02px(10점, 왼쪽 칸 중심)
# ── 7 ── 교재 124쪽 7번: 6번 묶음을 긴 축(Z) 둘레로 180° 뒤집어 아랫면(검은 면)이 위. 23브라켓 2개의 눕힌 날개(h1·h2)를 두 37프레임 가운데 줄(z=70) 바깥 두 열에 대고, 8볼트 4개(프레임 → 브라켓), 너트 4개(브라켓 위).
#   분홍 링: 브라켓 h1(바깥)·h2(안) ↔ 오른쪽 37프레임 h4·h18, 왼쪽 37프레임 h18·h4 (x ±35·±45, z 70). 세운 날개는 바깥 끝. 책에 뒤집기 화살표는 없지만 그림이 뒤집혀 있어 뒤집기 장면을 둔다.
s7 = A.steps[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 조립을 뒤집어 검은 면이 위로 오게 놓아요. 23브라켓 2개를 37프레임 가운데 줄에 올리고, 8볼트 4개를 아래에서 끼운 뒤 위에서 너트로 조여요. 세운 날개는 바깥쪽이에요."
_all7 = list(A.parts); _piv7 = base.p.copy()
_ylo7 = min(float((_FZ @ (q.p - _piv7))[1] + _piv7[1] - (np.abs(_FZ @ q.R) @ (np.array(q.conn.get("size") or partlib.get(q.n)["size"], float) / 2))[1]) for q in _all7)
s7.move_made(Group("6번 조립", _all7), _FZ, pivot=_piv7, shift=(0, -_ylo7, 0), dir=[0, 1, 0], hover=0.01, group="6번 조립 뒤집기", noGuide=True)
s7.kw["bookMark"] = {"type": "flip", "label": "7 뒤집기"}
for _fr, _R0, _ho, _hi in ((_fr4[1], np.diag([1.0, -1.0, -1.0]), "h4", "h18"), (_fr4[0], np.diag([-1.0, -1.0, 1.0]), "h18", "h4")):   # (프레임, 원래 자세, 바깥 구멍, 안 구멍)
    _bo = s7.attach("8볼트", _FZ, {"p1": (_fr, _ho)}, hostPose=True, dir=[0, -1, 0], joinOrder=2)
    _bi = s7.attach("8볼트", _FZ, {"p1": (_fr, _hi)}, hostPose=True, dir=[0, -1, 0], joinOrder=2)
    _br = s7.recv("23브라켓", _FZ @ _R0, {"h1": (_bo, "p1"), "h2": (_bi, "p1")}, dir=[0, 1, 0], against=(_fr, _ho), holeThick=True, hostPose=True, joinOrder=1)
    for _b, _h in ((_bo, "h1"), (_bi, "h2")):
        s7.place_rest("너트", _FZ @ np.diag([1.0, -1.0, -1.0]), "h1", _br, _h, toward=(0, 1, 0), via=(_b, "p1"), recv=True, holeFace=True, dir=[0, 1, 0], joinOrder=3)
s7.cam = (0.0, 0.84, False, None, None, None); s7.camSrc = "fit"   # mkfit3d 07_M 2.06px(16점)
# ── 8 ── 교재 124쪽 8번: 새 창고 — 작은바퀴 2개(보스가 위, 바깥 면이 아래). 5서포트(2)를 위에서 보스 육각에 앉히고(수나사 위) 5볼트 2개를 아래에서 바퀴 가운데 구멍으로 서포트 암나사에 조인다.
#   자리: 5서포트 수나사 뿌리 = 원판 안쪽 면(작은 구멍 h2 아래 면) + 암나사 길이(몸통이 원판에 닿음), 볼트 머리 = 메타 작은바퀴 h1 자리(asmlib _HEAD_SEAT). 수나사는 9번에서 23브라켓 구멍 → 링크너트.
s8 = A.steps[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 작은바퀴 2개를 튀어나온 가운데가 위로 가게 놓아요. 5서포트를 위에서 끼우고(나사가 위), 아래에서 5볼트로 조여요. 같은 것을 2개 만들어요."
_wR = Rx(180)
_w8 = [s8.place("작은바퀴", _wR, (-24.0, 4.5, 0))]
_w8.append(s8.place_next("작은바퀴", _wR, "h1", _w8[0], "h1", (48.0, 0, 0)))
_h2w = next(h for h in partlib.get("작은바퀴")["holes"] if h["id"] == "h2"); _under8 = _h2w["pos"][1] - _h2w["len"] / 2   # 원판 안쪽 면 높이(바퀴 로컬)
_sl8 = partlib.get("5서포트")["holes"][0]["len"]; _sh8 = partlib.get("5서포트")["holes"][0]["pos"][1]
for _w in _w8:
    _bt = s8.attach("5볼트", _wR, {"p1": (_w, "h1")}, dir=[0, -1, 0], joinOrder=2)
    _pg8 = _bt.peg("p1")   # 서포트 안내점 = 볼트 끝(암나사에 들어가는 자리)
    s8.place_next("5서포트", _wR, "h1", _w, "h1", (0, -_under8 + _sl8 - _sh8, 0), dir=[0, 1, 0], marks=[[round(float(v), 3) for v in _pg8["pos"] + _pg8["dir"] * _pg8["len"] / 2]], recv=True, joinOrder=1)
s8.cam = (-0.01, 0.88, False, None, None, None); s8.camSrc = "fit"   # mkfit3d 08_P 1.29px(16점, 오른쪽 칸 중심. 간격·허브 높이는 composefit 으로 함께 풂)
# ── 9 ── 교재 124쪽 9번: 8번 바퀴 묶음(작은바퀴·5서포트·5볼트)의 수나사를 23브라켓 세운 날개 끝 구멍(h5)에 바깥에서 안쪽으로 넣고, 안쪽에서 링크너트 2개. 좌우 거울. 바퀴가 돌 수 있게 너트는 살짝 푼다.
#   분홍 링: 바퀴 가운데(5서포트 수나사) ↔ 날개의 프레임에서 가장 먼 구멍(h5, 그 아래 h4·h3 은 책에 빈 구멍) ↔ 링크너트
s9 = A.steps[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 8번에서 만든 바퀴 2개의 나사를 23브라켓 세운 날개 끝 구멍에 바깥에서 끼우고, 안쪽에서 링크너트로 조여요. 꽉 조인 다음 바퀴가 잘 돌도록 약간 풀어줘요."
import copy
_br9 = sorted([q for q in s7.parts if q.n == "23브라켓"], key=lambda q: q.p[0])   # [-X, +X]
for _k, (_sg, _br) in enumerate(zip((-1.0, 1.0), _br9)):
    _unit = [_w8[_k]] + [q for q in s8.parts if q.n in ("5서포트", "5볼트") and abs(q.p[0] - _w8[_k].p[0]) < 1.0]
    _sup = next(q for q in _unit if q.n == "5서포트")
    _R9 = Rz(90.0 * _sg)   # 서포트 수나사(위) → 차체 안쪽(-sg X)
    _c = copy.copy(_sup); _c.R = _R9 @ _sup.R
    _sh = merge_shift(_c, "p1", _br, "h5")
    s9.move_made(Group("8번 바퀴 %d" % (_k + 1), _unit), _R9, pivot=_sup.p.copy(), shift=_sh, dir=[_sg, 0, 0], hover=mv._len_along(_sup, np.array([0.0, 1.0, 0.0])) + mv.auto_hover.__defaults__[0], group="바퀴 %d" % (_k + 1), marks="auto")
    s9.place_rest("링크너트", Rz(90.0 * _sg), "h1", _br, "h5", toward=(-_sg, 0, 0), via=(_sup, "p1"), recv=True, holeFace=True, dir=[-_sg, 0, 0], joinOrder=3)
s9.cam = (0.80, 1.09, False, [(-95.0, 15.0, 70.0), (75.0, 15.0, 70.0), (0.0, 75.0, -60.0), (0.0, 0.0, -50.0)], None, None); s9.camSrc = "fit"   # mkfit3d 09_M 0.78px(8점, 왼쪽 칸)
# ── 10 ── 교재 125쪽 10번: 차체를 긴 축(Z) 둘레로 다시 180° 뒤집어 금색 면이 위. DC모터 2개의 육각 축(±X)에 중간바퀴를 끼우고, 너트를 먼저 끼운 32모터볼트를 바깥에서 넣어 모터 축에 조인다.
#   분홍 선 = 모터 축 방향: 볼트(+너트) → 바퀴 가운데 구멍 → 모터 육각 축. 너트 바깥 면에 볼트 머리, 너트 안 면이 바퀴 허브 끝면.
s10 = A.steps[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 조립을 다시 뒤집어 금색 면이 위로 오게 놓아요. 중간바퀴를 DC모터 육각 축에 끼우고, 너트를 먼저 끼운 32모터볼트를 바깥에서 넣어 모터 축에 조여요. 양쪽을 똑같이 해요."
_all10 = list(A.parts); _piv10 = base.p.copy()
_ylo10 = min(float((_FZ @ (q.p - _piv10))[1] + _piv10[1] - (np.abs(_FZ @ q.R) @ (np.array(q.conn.get("size") or partlib.get(q.n)["size"], float) / 2))[1]) for q in _all10)
s10.move_made(Group("9번 조립", _all10), _FZ, pivot=_piv10, shift=(0, -_ylo10, 0), dir=[0, 1, 0], hover=0.01, group="9번 조립 뒤집기", noGuide=True)
s10.kw["bookMark"] = {"type": "flip", "label": "10 뒤집기"}
_nuts10 = []
for _mo in [q for q in s3.parts if q.n == "DC모터"]:
    _sg = float(np.sign(_mo.peg("p1")["dir"][0])); _out = [_sg, 0, 0]; _Rw = Rz(-90.0 * _sg)   # 부품 +y(바퀴 축·볼트 머리) → 바깥
    _wh = s10.recv("중간바퀴", _Rw, {"h1": (_mo, "p1")}, dir=_out, hostPose=True, joinOrder=1)
    _nt = s10.place_rest("너트", _Rw, "h1", _wh, "h1", toward=tuple(_out), recv=True, dir=_out, joinOrder=2)
    _bt = s10.attach("32모터볼트", _Rw, {"p1": (_nt, "h1")}, dir=_out, joinOrder=2)
    _ent = _wh.hole("h1")["pos"] + np.array(_out) * _wh.hole("h1")["len"] / 2   # 바퀴 구멍 바깥 입구(너트는 볼트와 함께 떠 있어 안내점이 될 수 없다)
    _bt.extra["marks"] = [[round(float(v), 3) for v in _ent]]
    _nuts10.append((_nt, _bt))
for _nt, _bt in _nuts10:   # 재생은 noGuide 너트를 목록 바로 앞 볼트에 실어 움직인다: 순서를 볼트 → 너트로. 뒤 번호의 move_made 가 "10:부품순서" 를 적기 전에 여기서 바꾼다
    _i = s10.parts.index(_nt); s10.parts[_i:_i + 2] = [_bt, _nt]
s10.cam = (-3.12, 0.77, False, [(-175.0, 23.0, -39.0), (175.0, 23.0, -39.0), (0.0, 75.0, 90.0), (0.0, 0.0, -50.0)], None, None); s10.camSrc = "fit"   # mkfit3d 10_M 1.86px(10점, 왼쪽 칸)
# ── 11 ── 교재 125쪽 11번: 새 창고 — 315프레임 2개(앞뒤 나란히) 위에 111프레임 2개를 세로(앞뒤)로 얹어 ㅁ 모양. 8볼트 8개를 아래에서, 너트 8개를 111프레임 위에서.
#   분홍 링: 315 는 두 개 모두 책 왼쪽에서 5·15번째 열의 A·C행, 111 은 1·3·9·11 번 구멍(1 = 가까운 쪽). 가까운 315 는 책 글자가 거꾸로(15…1)라 180° 돌려 놓는다.
s11 = A.steps[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 315프레임 2개를 앞뒤로 놓고 그 위에 111프레임 2개를 양옆에 세로로 얹어요. 8볼트 8개를 아래에서 끼운 뒤 위에서 너트로 조여요."
_y315 = 1 + (partlib.get("8볼트")["size"][1] - partlib.get("8볼트")["pegs"][0]["len"])   # 아랫면 볼트 머리가 바닥에
_ff = s11.place("315프레임", np.eye(3), (0, _y315, -20.0))   # 먼 쪽(책 위)
_fn = s11.place_next("315프레임", Ry(180), "h11", _ff, "h5", (0, 0, 30.0))   # 가까운 쪽(책 아래): 111 의 h3·h9 거리(30)만큼, 왼쪽에서 5번째 열이 같은 x
for _fa, _fb, _na, _nb in (("h35", "h5", "h11", "h41"), ("h45", "h15", "h1", "h31")):   # (먼 A행, 먼 C행, 가까운 C행, 가까운 A행): 왼쪽 111, 오른쪽 111
    _links = [(_fn, _nb, "h1"), (_fn, _na, "h3"), (_ff, _fb, "h9"), (_ff, _fa, "h11")]
    _bs = [s11.attach("8볼트", Rx(180), {"p1": (_f, _h)}, dir=[0, -1, 0], joinOrder=2) for _f, _h, _ in _links]
    _f111 = s11.recv("111프레임", Ry(90), {_m: (_b, "p1") for _b, (_f, _h, _m) in zip(_bs, _links)}, dir=[0, 1, 0], against=(_links[0][0], _links[0][1]), holeThick=True, joinOrder=1)
    for _b, (_f, _h, _m) in zip(_bs, _links):
        s11.place_rest("너트", np.eye(3), "h1", _f111, _m, toward=(0, 1, 0), via=(_b, "p1"), recv=True, dir=[0, 1, 0], joinOrder=3)
s11.cam = (0.0, 0.68, False, None, None, None); s11.camSrc = "fit"   # axes_fit 11_P 0.20px
# ── 12 ── 교재 126쪽 12번: 11번 ㅁ 틀 가운데에 서보모터(DS-800)를 아래에서 넣어 귀가 111프레임 밑에 닿게 하고, 8볼트 3개를 아래에서 귀→111 순으로, 너트 3개를 위에서.
#   분홍 링: 왼쪽(-X) 111 의 h5·h7 ↔ 귀 구멍 2개, 오른쪽 111 의 h6 ↔ 귀 구멍 1개. 출력축(육각)은 위·-X 쪽, DS-800 스티커는 +X 쪽, 선은 -X 쪽.
s12 = A.steps[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 서보모터를 틀 아래에서 넣고 8볼트 3개를 아래에서 끼운 뒤 위에서 너트로 조여요. 서보모터는 메인보드 OUT3에 연결해 영점을 잡은 뒤 끼워요."
_L12, _R12 = sorted([q for q in s11.parts if q.n == "111프레임"], key=lambda q: q.p[0])
_h6 = _R12.hole("h6")
_ear = [h for h in partlib.get("서보모터")["holes"] if h["id"] == "h6"][0]["len"]   # 귀 두께
_sv = s12.place_next("서보모터", Ry(180), "h6", _R12, "h6", (0, -(_h6["len"] + _ear) / 2, 0), dir=[0, -1, 0], joinOrder=1)   # 안내 화살표는 이 귀 구멍을 지나는 8볼트가 그린다(구멍끼리라 서보 자체 안내점 없음)
for _f, _h, _m in ((_L12, "h5", "h5"), (_L12, "h7", "h4"), (_R12, "h6", "h6")):   # (111, 111 구멍, 귀 구멍)
    _b = s12.attach("8볼트", Rx(180), {"p1": (_sv, _m)}, dir=[0, -1, 0], joinOrder=2)
    s12.place_rest("너트", np.eye(3), "h1", _f, _h, toward=(0, 1, 0), via=(_b, "p1"), recv=True, dir=[0, 1, 0], joinOrder=3)
s12.cam = (1.08, 0.69, False, None, None, None); s12.camSrc = "fit"   # mkfit3d 12_M 2.46px(11점, 왼쪽 칸)
# ── 13 ── 교재 126쪽 13번: 12번 틀을 뒤집어(서보 몸통이 위) 315프레임 두 장의 -X 끝 아래에 135브라켓 2개를 대고, 8볼트를 위에서 브라켓마다 2개(1·3열, 바깥 행) + 너트 아래.
#   아이콘·LIST 는 8볼트 2·너트 2 인데 책 분홍 링과 오른쪽 칸 볼트 머리는 4곳 — 그림대로 4개.
s13 = A.steps[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 틀을 뒤집고 양쪽 끝 아래에 135브라켓을 대요. 8볼트를 위에서 끼우고 아래에서 너트로 조여요."
_all13 = list(s11.parts) + list(s12.parts)
_f13 = [q for q in s11.parts if q.n == "315프레임"]
s13.move_made(Group("12번 조립", _all13), np.diag([1.0, -1.0, -1.0]), pivot=np.mean([q.p for q in _f13], axis=0), dir=[0, 1, 0], hover=0.01, group="12번 조립 뒤집기", noGuide=True)
_zc = np.mean([q.p[2] for q in _f13])
for _f in _f13:
    _hs = [(h["id"], _f.hole(h["id"])) for h in partlib.get("315프레임")["holes"]]
    _xmin = min(v["pos"][0] for _, v in _hs)
    _side = 1 if _f.p[2] > _zc else -1
    _zo = max(_side * v["pos"][2] for _, v in _hs)
    _c1, _c3 = [next(i for i, v in _hs if abs(v["pos"][0] - (_xmin + d)) < 0.1 and abs(_side * v["pos"][2] - _zo) < 0.1) for d in (0, 10)]
    _bh = [h for h in partlib.get("135브라켓")["holes"] if h["id"] == "h1"][0]["len"]
    _br = s13.place_next("135브라켓", Rx(180), "h1", _f, _c1, (0, -(_f.hole(_c1)["len"] + _bh) / 2, 0), dir=[0, -1, 0], joinOrder=1)
    for _h, _m in ((_c1, "h1"), (_c3, "h2")):
        _b = s13.attach("8볼트", np.eye(3), {"p1": (_f, _h)}, dir=[0, 1, 0], joinOrder=2)
        s13.place_rest("너트", Rx(180), "h1", _br, _m, toward=(0, -1, 0), via=(_b, "p1"), recv=True, dir=[0, -1, 0], joinOrder=3, holeFace=True)
s13.kw["bookMark"] = {"type": "flip", "label": "13 뒤집기"}
s13.cam = (-0.88, 0.87, False, None, None, None); s13.camSrc = "fit"   # mkfit3d 13_M 1.93px(12점)
# ── 14 ── 교재 126쪽 14번: 새 창고 — 17프레임 3번 구멍 밑에 모터 혼(h1)을 대고 8볼트를 위에서, 너트를 아래에서. 혼 보스(h3)는 아래, 프레임 1번 쪽(+X) 끝.
s14 = A.steps[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 17프레임 3번 구멍 밑에 모터 혼을 대요. 8볼트를 위에서 끼우고 아래에서 너트로 조여요."
_f17 = s14.place("17프레임", Ry(180), (0, 1, 0))   # 책 글자 그대로 1번 구멍(h1)이 화면 오른쪽(+X)
_mh1 = [h for h in partlib.get("모터 혼")["holes"] if h["id"] == "h1"][0]["len"]
_horn = s14.place_next("모터 혼", Rx(180), "h1", _f17, "h3", (0, -(_f17.hole("h3")["len"] + _mh1) / 2, 0), dir=[0, -1, 0], joinOrder=1)   # 안내 화살표는 이 구멍을 지나는 8볼트가 그린다
_b14 = s14.attach("8볼트", np.eye(3), {"p1": (_f17, "h3")}, dir=[0, 1, 0], joinOrder=2)
s14.place_rest("너트", Rx(180), "h1", _horn, "h1", toward=(0, -1, 0), via=(_b14, "p1"), recv=True, dir=[0, -1, 0], joinOrder=3, holeFace=True)
s14.cam = (-0.07, 0.91, False, None, None, None); s14.camSrc = "fit"   # mkfit3d 14_M 1.76px
# ── 15 ── 교재 126쪽 15번: 같은 17프레임 7번 구멍 위에 10서포트(수나사 아래), 아래에서 너트 1개.
s15 = A.steps[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 17프레임 7번 구멍에 10서포트를 위에서 끼우고 아래에서 너트로 조여요."
_sp = s15.attach("10서포트", np.eye(3), {"p1": (_f17, "h7")}, dir=[0, 1, 0], joinOrder=1)
s15.place_rest("너트", Rx(180), "h1", _f17, "h7", toward=(0, -1, 0), via=(_sp, "p1"), recv=True, dir=[0, -1, 0], joinOrder=2)
s15.cam = (-0.03, 0.79, False, None, None, None); s15.camSrc = "fit"   # mkfit3d 15_M 2.19px
# ── 16 ── 교재 127쪽 16번: 12·13번 틀을 다시 뒤집어(서보 출력축 위, 너트 위) 14·15번 혼 묶음(창고 5)의 혼 육각 구멍(h3)을 출력축에 끼우고 8볼트를 위에서(17프레임 h1·혼 h2 를 지나 축에).
s16 = A.steps[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 틀을 다시 뒤집어 서보모터 축이 위로 오게 해요. 모터 혼을 축에 끼우고 8볼트를 위에서 조여요."
_turn = list(s11.parts) + list(s12.parts) + list(s13.parts)
s16.move_made(Group("13번 조립", _turn), np.diag([1.0, -1.0, -1.0]), pivot=np.mean([q.p for q in _f13], axis=0), dir=[0, 1, 0], hover=0.01, group="13번 조립 뒤집기", noGuide=True)
s16.kw["bookMark"] = {"type": "flip", "label": "16 뒤집기"}
_hg = list(s14.parts) + list(s15.parts)
_d16 = -merge_shift(_sv, "p1", _horn, "h3")   # 혼 육각 구멍(h3) 이 출력축(p1)에 앉는 이동량
s16.move_made(Group("혼 묶음", _hg), np.eye(3), pivot=(0, 0, 0), shift=tuple(float(v) for v in _d16), dir=[0, 1, 0], group="혼 묶음", recv=(_horn,))
s16.kw["moveMade"]["%d:%d" % (_horn.step.index, _horn.step.parts.index(_horn))]["marks"] = join_marks(_horn, [_sv])
s16.attach("8볼트", np.eye(3), {"p1": (_f17, "h1")}, dir=[0, 1, 0], joinOrder=2, hostPose=True)
s16.cam = (-0.05, 0.62, False, None, None, None); s16.camSrc = "fit"   # mkfit3d 16_M 1.62px(14점, 오른쪽 칸)
# ── 17 ── 교재 127쪽 17번: 30서포트 4개를 315프레임 안쪽 줄(5번째 줄 간격: 가운데·+20mm 칸)에 세우고(암나사 아래, 수나사 위) 5볼트 4개를 틀 아래에서 올려 조인다. 카메라 mkfit3d 17_M 1.63px 로 분홍 링 4곳 → 315 h8·h4(가까운 쪽) / h8·h12(먼 쪽).
s17 = A.steps[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 30서포트 4개를 315프레임 구멍 위에 세우고, 틀 아래에서 5볼트 4개를 올려 조여요."
for _f, _hs in ((_ff, ("h8", "h12")), (_fn, ("h8", "h4"))):
    for _h in _hs:
        _b = s17.attach("5볼트", Rx(180), {"p1": (_f, _h)}, dir=[0, -1, 0], joinOrder=2, hostPose=True)
        s17.recv("30서포트", Rx(180), {"h1": (_b, "p1")}, dir=[0, 1, 0], against=(_f, _h), holeThick=True, joinOrder=1, hostPose=True)
s17.cam = (0.93, 0.47, False, None, None, None); s17.camSrc = "fit"   # mkfit3d 17_M 1.63px(12점)
# ── 18 ── 교재 127쪽 18번: 차체(창고 1)를 긴 축(Z) 둘레로 180° 뒤집어 검은 면이 위, 그 밑에 조향 묶음(창고 4, 11~17번)을 올려 30서포트 수나사 4개를 메인프레임 구멍(뒤집은 뒤 -X h79·h81, +X h27·h29)에 넣고 너트 4개. 링크볼트 1개는 위에서 연결대(17·115프레임 가운데 h4)를 지나 서보 팔 끝 10서포트 암나사에.
#   분홍 링: 앞 가장자리 줄(z=55)과 두 칸 뒤(z=35), x ±15(링 사이 30). 묶음은 서보 팔(-X)이 앞(+Z)을 보게 90° 돌려 놓는다. 서보 축(묶음 x=1)이 구멍 격자와 1mm 어긋나 팔 끝이 연결대 구멍보다 1mm 뒤(⚠ 서보 부품 치수, 추정).
s18 = A.steps[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] 차체를 뒤집어 검은 면이 위로 오게 하고, 아래에 조향 묶음을 붙여 30서포트 나사를 구멍 4곳에 올려 너트 4개로 조여요. 링크볼트를 위에서 끼워 연결대와 서보 팔을 이어요."
_all18 = [q for _i in range(10) for q in A.steps[_i].parts]; _piv18 = base.p.copy()
_ylo18 = min(float((_FZ @ (q.p - _piv18))[1] + _piv18[1] - (np.abs(_FZ @ q.R) @ (np.array(q.conn.get("size") or partlib.get(q.n)["size"], float) / 2))[1]) for q in _all18)
s18.move_made(Group("10번 조립", _all18), _FZ, pivot=_piv18, shift=(0, -_ylo18, 0), dir=[0, 1, 0], hover=0.01, group="10번 조립 뒤집기", noGuide=True)
s18.kw["bookMark"] = {"type": "flip", "label": "18 뒤집기"}
_unit18 = [q for _i in range(10, 17) for q in A.steps[_i].parts]
_sps18 = sorted([q for q in s17.parts if q.n == "30서포트"], key=lambda q: (round(q.p[0]), round(q.p[2])))   # [(x0,z-15), (x0,z+15), (x20,z-15), (x20,z+15)]
_a = _sps18[0]
_c = copy.copy(_a); _c.R = Ry(90) @ _a.R
_sh18 = merge_shift(_c, "p1", base, "h79")   # 첫 서포트 수나사 → 구멍 h79(뒤집은 뒤 -X·앞 줄). 나머지 3개는 간격으로 h81·h27·h29
_down = mv._len_along(_a, np.array([0.0, 1.0, 0.0])) + mv.auto_hover.__defaults__[0]
s18.move_made(Group("조향 묶음", _unit18), Ry(90), pivot=_a.p.copy(), shift=tuple(float(v) for v in _sh18), dir=[0, -1, 0], hover=_down, group="조향 묶음", marks="auto")
for _sp18 in _sps18:
    _pg = _sp18.peg("p1")
    _h = base.hole_near(_pg["pos"], axis=_pg["dir"])[0]["id"]
    s18.place_rest("너트", np.eye(3), "h1", base, _h, toward=(0, 1, 0), via=(_sp18, "p1"), recv=True, dir=[0, 1, 0], joinOrder=3)
_f17t = next(q for q in s5.parts if q.n == "17프레임")
s18.attach("링크볼트", np.eye(3), {"p1": (_f17t, "h4")}, dir=[0, 1, 0], joinOrder=2, hostPose=True)
s18.cam = (0.67, 0.72, False, None, None, None); s18.camSrc = "fit"   # mkfit3d 18_M 2.19px(7점, 오른쪽 칸)
# ── 19 ── 교재 128쪽 19번: 차체를 다시 뒤집어(금색 면 위) 두 번째 메인프레임을 앞쪽 135브라켓 2개의 비스듬한 날개 위에 얹고, 8볼트를 위에서 브라켓마다 2개 + 너트 아래.
#   분홍 링: 브라켓 날개 구멍 h3·h5(10mm) ↔ 메인프레임 위쪽 가장자리 줄과 그 다음 줄(z=-35·-25), x=±25: h108·h95 / h114·h101. 날개가 앞으로 내려가므로 판도 같은 각도.
s19 = A.steps[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 차체를 다시 뒤집어 금색 면이 위로 오게 해요. 앞쪽 135브라켓 2개의 비스듬한 곳에 메인프레임을 대고, 8볼트를 위에서 끼운 뒤 아래에서 너트로 조여요."
_all19 = [q for _i in range(18) for q in A.steps[_i].parts]; _piv19 = base.p.copy()
_ylo19 = min(float((_FZ @ (q.p - _piv19))[1] + _piv19[1] - (np.abs(_FZ @ q.R) @ (np.array(q.conn.get("size") or partlib.get(q.n)["size"], float) / 2))[1]) for q in _all19)
s19.move_made(Group("18번 조립", _all19), _FZ, pivot=_piv19, shift=(0, -_ylo19, 0), dir=[0, 1, 0], hover=0.01, group="18번 조립 뒤집기", noGuide=True)
s19.kw["bookMark"] = {"type": "flip", "label": "19 뒤집기"}
_brs = sorted([q for q in s13.parts if q.n == "135브라켓"], key=lambda q: -q.p[0])   # [+X, -X]
_w = _brs[0].hole("h5")["pos"] - _brs[0].hole("h3")["pos"]; _w = _w / np.linalg.norm(_w)   # 날개를 따라 앞·아래
_n19 = np.array([0.0, _w[2], -_w[1]])   # 날개 면의 바깥(위·앞) 법선
_R19 = np.column_stack(([-1.0, 0.0, 0.0], -_n19, _w))
_mfh, _nh = (partlib.get(_k)["holes"][0]["len"] for _k in ("메인프레임", "너트"))
_mf2 = s19.place_next("메인프레임", _R19, "h108", _brs[0], "h3", tuple(float(v) for v in (_brs[0].hole("h3")["len"] + _mfh) / 2 * _n19), dir=[float(v) for v in _n19], joinOrder=1)   # 띄움 = 두 구멍 두께 절반 합, 안내 화살표는 8볼트가 그린다
_Rb = np.array([[1, 0, 0], [0, _n19[1], -_n19[2]], [0, _n19[2], _n19[1]]], float)   # 볼트 +y -> 법선
for _br, _pairs in zip(_brs, ((("h3", "h108"), ("h5", "h95")), (("h3", "h114"), ("h5", "h101")))):
    for _bh, _mh in _pairs:
        _b = s19.attach("8볼트", _Rb, {"p1": (_mf2, _mh)}, dir=[float(v) for v in _n19], joinOrder=2)
        _g = _b.peg("p1")
        s19.place_next("너트", _Rb @ Rx(180), "h1", _br, _bh, tuple(float(v) for v in -(_br.hole(_bh)["len"] + _nh) / 2 * _n19), dir=[float(v) for v in -_n19], joinOrder=3, recv=True, thick=_nh, marks=[rnd(_g["pos"] + _g["dir"] * _g["len"] / 2)])
s19.cam = (0.99, 0.69, False, None, None, None); s19.camSrc = "fit"   # mkfit3d 19_M 0.84px(13점)
# ── 20 ── 교재 128쪽 20번: 두 번째 메인프레임 뒤 가장자리 줄(A 줄) 좌우 끝에 LED 2개를 겹쳐 얹고(LED 아래 구멍 줄이 판 위, 기판은 뒤로), 8볼트를 위에서 LED 양 끝 구멍(h1·h5)에 끼우고 아래에서 너트.
#   분홍 링: LED 구멍 1·5 ↔ 메인프레임 열 1·3(왼쪽, h117·h115) / 열 10·12(오른쪽, h107·h105). 화면 왼쪽 = -X.
s20 = A.steps[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] LED 2개를 메인프레임 뒤쪽 가장자리 좌우 끝에 겹쳐 대고, 8볼트를 위에서 끼운 뒤 아래에서 너트로 조여요."
_R20 = np.column_stack(([1.0, 0.0, 0.0], _n19, _w))   # LED +y = 판 바깥 법선, +z = 날개를 따라(구멍 줄이 판 위, 기판은 뒤로)
_ledh = partlib.get("LED")["holes"][0]["len"]
for _mhs in (("h117", "h115"), ("h107", "h105")):
    _led = s20.place_next("LED", _R20, "h1", _mf2, _mhs[0], tuple(float(v) for v in (_mfh + _ledh) / 2 * _n19), dir=[float(v) for v in _n19], joinOrder=1)
    for _lh, _mh in (("h1", _mhs[0]), ("h5", _mhs[1])):
        _b = s20.attach("8볼트", _Rb, {"p1": (_led, _lh)}, dir=[float(v) for v in _n19], joinOrder=2)
        _g = _b.peg("p1")
        s20.place_next("너트", _Rb @ Rx(180), "h1", _mf2, _mh, tuple(float(v) for v in -(_mfh + _nh) / 2 * _n19), dir=[float(v) for v in -_n19], joinOrder=3, recv=True, thick=_nh, marks=[rnd(_g["pos"] + _g["dir"] * _g["len"] / 2)])
s20.cam = (-0.01, 0.98, False, None, None, None); s20.camSrc = "fit"   # mkfit3d 20_M 0.24px(11점)
# ── 21 ── 교재 128쪽 21번(창고 6, 새 묶음): 건전지 케이스(날개가 위, 몸은 아래) 날개 위에 메인보드1 날개를 겹치고, 40서포트 2 를 버튼 쪽 양 모서리에 세워(수나사 위) 아래에서 8볼트 2.
#   분홍 링 4곳 = 두 날개의 버튼 쪽 모서리 구멍(메인보드 h1·h14, 케이스 h14·h1). 버튼·전원선 = 차의 뒤(-Z, 22번 그림) → 22번은 평행 이동만.
s21 = A.steps[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 21] 건전지 케이스 날개 위에 메인보드 날개를 겹치고, 버튼 쪽 양 모서리에 40서포트를 세운 뒤 아래에서 8볼트 2개를 조여요."
_cs21 = s21.place("건전지 케이스", Rx(180), (0, partlib.get("건전지 케이스")["size"][1] / 2, 0), joinOrder=1)
_b21 = [s21.attach("8볼트", Rx(180), {"p1": (_cs21, _h)}, joinOrder=3) for _h in ("h1", "h14")]   # 케이스 h1(-X)·h14(+X) = 메인보드 h14·h1 아래
_mb21 = s21.recv("메인보드1", Ry(180), {"h14": (_b21[0], "p1"), "h1": (_b21[1], "p1")}, dir=[0, 1, 0], against=(_cs21, "h1"), holeThick=True, joinOrder=1)
for _b, _h in zip(_b21, ("h14", "h1")):
    s21.recv("40서포트", Rx(180), {"h1": (_b, "p1")}, dir=[0, 1, 0], against=(_mb21, _h), holeThick=True, joinOrder=2)
# 건전지 선 = 짧은 토막만(케이스 버튼 쪽 면 로컬 (0,0,35.5), 모터선 표시 규칙)
_c21 = _cs21.p + _cs21.R @ np.array([0.0, 0.0, 35.5])
s21.kw["bands"] = [{"pts": [[round(float(v), 2) for v in _c21 + np.array(_o, float)] for _o in ((0, 0, 0), (0, -1.0, -5.5), (-2.0, -3.5, -10.5))], "closed": False, "r": 1.2, "color": 0x111111, "follow": "21:%d" % s21.parts.index(_cs21)}]
# 모드 불: 리모컨 10번 = 2·3·4번 칸(교재 131쪽). 메타 메인보드1 모드칸 = 부품 x -15.5·-5.5·5.5·15.5, 높이 6.3, z -15.5(메타 부품 생성기 metaMainboard). cable3_meta.mode_mark 는 큐보 좌표라 쓰지 않는다
_band = lambda P, r, c: {"pts": [[round(float(v), 2) for v in q] for q in P], "closed": False, "r": r, "color": c}
_mbw = lambda x, y, z: _mb21.p + _mb21.R @ np.array([x, y, z], float)
def _modes(): return [dict(_band([_mbw(x - 1.6, 6.3, -15.5), _mbw(x + 1.6, 6.3, -15.5)], 1.45, 0x29a9e0), follow="21:%d" % s21.parts.index(_mb21)) for x in (-5.5, 5.5, 15.5)]
s21.kw["bands"] = s21.kw["bands"] + _modes()
s21.cam = (2.77, 0.66, False, None, None, None); s21.camSrc = "fit"   # mkfit3d 21_M 2.45px(7점)
# ── 22 ── 교재 129쪽 22번: 21번 묶음(창고 6)을 그대로(회전 없이, 버튼·전원선 = 뒤 -Z) 20서포트 4개 위에 얹고 8볼트 4개를 위에서.
#   분홍 링·위에서 본 그림: 날개 13칸 중 앞 끝 구멍(메인보드 h26·h13)과 거기서 10칸 뒤(h16·h3). 40서포트는 맨 뒤 끝(h1·h14)이라 두 칸 뒤에 남는다. 두 볼트 간격 50 = 20서포트 z 간격.
s22 = A.steps[21]; s22.kw.pop("noPart", None)
s22.note = "[교재 22] 메인보드·건전지 케이스 묶음을 20서포트 4개 위에 올리고 8볼트 4개를 위에서 조여요. 전원선과 버튼은 뒤쪽이에요."
_sl22 = next(q for q in s2.parts if q.n == "20서포트" and q.p[0] < 0 and q.p[2] > -20)   # 왼쪽 앞 서포트
_h22, _c22 = _sl22.hole("h1"), _cs21.hole("h13")   # 서포트 암나사 ↔ 케이스 날개 앞 끝 구멍(x -35)
_d22 = _h22["pos"] + np.array([0, (_h22["len"] + _c22["len"]) / 2, 0]) - _c22["pos"]
s22.move_made(Group("21번 조립", list(s21.parts)), np.eye(3), shift=tuple(float(v) for v in _d22), dir=[0, 1, 0], hover=mv._len_along(_cs21, np.array([0.0, 1.0, 0.0])) + mv.auto_hover.__defaults__[0], group="보드 올리기", noGuide=True)
for _h in ("h26", "h16", "h13", "h3"):
    s22.attach("8볼트", np.eye(3), {"p1": (_mb21, _h)}, dir=[0, 1, 0], joinOrder=2, hostPose=True)
s22.kw["bands"] = [dict(b, pts=[[round(float(v), 2) for v in np.array(q, float) + _d22] for q in b["pts"]]) for b in s21.kw["bands"]]   # 전원선 토막도 케이스와 함께 옮긴다(줄은 부품 이동을 스스로 따라가지 않는다)
s22.cam = (2.62, 0.60, False, None, None, None); s22.camSrc = "fit"   # mkfit3d 22_M 0.88px(7점)
# ── 23 ── 교재 129쪽 23번(창고 7, 새 묶음): 323프레임(검은 면 위) 양 끝 열 1·23 밑에 39브라켓의 3구 날개(나사산, 너트 없음)를 대고 위에서 5볼트 4개. 9구 면은 프레임 끝 바깥에서 위로 선다.
#   분홍 링: 프레임 열 1·23 의 줄 z=±5 (h1·h47 / h23·h69) ↔ 날개 구멍 h10·h12(가운데 h11 은 링 없음). 브라켓은 볼트 축 방향(프레임 아래)에서 올라오고, 볼트는 위에서 끼운다.
s23 = A.steps[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 323프레임 양 끝 아래에 39브라켓의 구멍 3개짜리 날개를 대고, 위에서 5볼트 4개를 조여요. 구멍 9개짜리 면은 끝에서 위로 세워요."
_ffh, _tabh = partlib.get("323프레임")["holes"][0]["len"], partlib.get("39브라켓")["holes"][-1]["len"]
_f323 = s23.place("323프레임", np.eye(3), (0, _ffh / 2, 0), joinOrder=1)
_R23 = np.column_stack(([0.0, -1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, -1.0]))   # 오른쪽 끝: 날개(로컬 +x 끝)가 수평, 9구 면이 바깥 끝에서 위로
for _R, _pairs in ((_R23, (("h10", "h69"), ("h12", "h23"))), (Ry(180) @ _R23, (("h10", "h1"), ("h12", "h47")))):
    s23.place_next("39브라켓", _R, _pairs[0][0], _f323, _pairs[0][1], (0, -(_ffh + _tabh) / 2, 0), dir=[0, -1, 0], joinOrder=1)
    for _bh, _fh in _pairs:
        s23.attach("5볼트", np.eye(3), {"p1": (_f323, _fh)}, dir=[0, 1, 0], joinOrder=2)
s23.kw["bands"] = []   # 새 작업대(창고 7): 앞 번호의 전원선 토막은 보이지 않는다
s23.cam = (0.03, 0.83, False, None, None, None); s23.camSrc = "fit"   # mkfit3d 23_M 1.87px(13점)
# ── 24 ── 교재 129쪽 24번: 23번 묶음을 회전 없이 40서포트 2개 수나사 위에 얹고(프레임 열 5·19, 로봇 쪽 줄 z=+5) 위에서 너트 2개.
s24 = A.steps[23]; s24.kw.pop("noPart", None)
s24.note = "[교재 24] 날개 묶음을 40서포트 2개의 나사 위에 올리고, 위에서 너트 2개로 조여요."
_sps24 = sorted([q for q in s21.parts if q.n == "40서포트"], key=lambda q: q.p[0])   # [왼쪽(-X), 오른쪽]
_s24h, _f24h = _sps24[0].hole("h1"), _f323.hole("h5")
_d24 = _s24h["pos"] + np.array([0, (_s24h["len"] + _f24h["len"]) / 2, 0]) - _f24h["pos"]
s24.move_made(Group("23번 조립", list(s23.parts)), np.eye(3), shift=tuple(float(v) for v in _d24), dir=[0, 1, 0], hover=mv._len_along(_f323, np.array([0.0, 1.0, 0.0])) + mv.auto_hover.__defaults__[0], group="날개 올리기", noGuide=True)
for _sp, _h in zip(_sps24, ("h5", "h19")):
    s24.place_rest("너트", np.eye(3), "h1", _f323, _h, toward=(0, 1, 0), via=(_sp, "p1"), recv=True, dir=[0, 1, 0], joinOrder=2)
s24.kw["bands"] = s22.kw["bands"]   # 전원선 토막(케이스는 그대로)을 다시 보인다
s24.cam = (0.00, 0.85, False, None, None, None); s24.camSrc = "fit"   # mkfit3d 24_M 1.38px(15점)
# ── 25 ── 교재 130쪽 25번: 선 연결(새 결합 부품 없음). 긴 중간 선은 그리지 않고 양 끝 잭 + 짧은 선(5_부품사전 "메인보드 연결·모드·작동방법 표시").
#   책(위에서 본 그림, 아래 = 뒤 -Z, 왼쪽 = +X): DC 왼쪽(+X) = 메인보드 L(빨강), 오른쪽 = R(파랑), 검정 선 아래(-Z). LED 좌(+X) → OUT1, 우 → OUT2, 서보 → OUT3, 검정 선 위(+Z). LED 쪽은 두 센서 모두 안쪽 핀헤더, 검정 선 = 바깥 핀(±14.74).
s25 = A.steps[24]   # 새 부품 없는 번호: 뼈대의 noPart 는 그대로 두고 madeNoPart 를 켠다
s25.note = "[교재 25] 전원 케이블을 연결해요. DC모터 케이블은 같은 쪽 커넥터에 검정 선이 아래로, 왼쪽 LED는 OUT1 · 오른쪽 LED는 OUT2 · 서보모터는 OUT3에 검정 선이 위로 오게 꽂아요. 센서 쪽은 검정 선이 바깥이에요."
def _smooth(P, n=7):
    P = [np.array(a, float) for a in P]; Q = [P[0]] + P + [P[-1]]; out = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]
_on = lambda q, v: q.p + q.R @ np.array(v, float)
_BLK, _WHT, _IVO = 0x111214, 0xffffff, 0xe8dfc4
_cab = []
for _mo in [q for q in s3.parts if q.n == "DC모터"]:
    _lx, _col = (-21.5, 0xef4444) if _mo.p[0] > 0 else (21.5, 0x38a3ff)   # 세계 +X 모터(로봇 왼쪽) = 메인보드 L
    _sg = np.sign(_lx); _out = _mo.R @ np.array([1.0, 0, 0])
    _ends = sorted([_on(_mo, (31.0, -15.5, o)) for o in (1.44, -1.44)], key=lambda q: q[1])   # [아래, 위] — 검정 선이 아래
    for _dz, _e, _wc in ((1.3, _ends[0], _BLK), (-1.3, _ends[1], _WHT)):
        _z = -7.5 + _dz
        _w = [_mbw(_lx, 9, _z), _mbw(_lx, 13, _z), _mbw(_lx + _sg * 4, 15, _z + 5), _mbw(_lx + _sg * 7, 14, _z + 14)]
        _cab += [_band([_mbw(_lx, 6, _z), _w[0]], 1.2, 0x161616), _band(_smooth(_w), 0.9, _wc), _band([_e, _e + _out * 14], 0.9, _wc)]
    _cab.append(_band([_mbw(_lx, 9.2, -9.6), _mbw(_lx, 9.2, -5.4)], 1.5, _col))   # 색 띠: 2핀 줄만
    _c = _mo.p + _mo.R @ np.array([31.0, -15.5, 0]) + _out * 8; _zv = _mo.R @ np.array([0, 0, 1.0])
    _cab.append(_band([_c - _zv * 2.2, _c + _zv * 2.2], 1.5, _col))
# 메인보드 OUT 3핀(부품 글자 123456 순서: OUT1 x -18.9 · OUT2 -17.15 · OUT3 -15.4, 핀 z -24·-26·-28). 옆 줄 간격 1.75 라 잭 굵기를 줄 간격에 맞춘다
_OUT = {"OUT1": (-18.9, 0x22c55e, 1), "OUT2": (-17.15, 0xa855f7, 1), "OUT3": (-15.4, 0xf59e0b, -1)}
for _ox, _col, _go in _OUT.values():
    _cab.append(_band([_mbw(_ox, 6.5, -26), _mbw(_ox, 12.5, -26)], 0.85, 0x111111))
    for _z, _wc in ((-28, _BLK), (-26, _IVO), (-24, _IVO)):
        _cab.append(_band(_smooth([_mbw(_ox, 12.5, _z), _mbw(_ox, 17, _z), _mbw(_ox - 1, 19, _z + _go * 5), _mbw(_ox - 3, 18, _z + _go * 11)]), 0.5, _wc))
    _cab.append(_band([_mbw(_ox, 13.2, -28), _mbw(_ox, 13.2, -24)], 0.85, _col))
# LED 쪽: 안쪽 핀헤더(부품 핀 끝 y 2.25 · z -13.7, 방향 -z)
for _led in [q for q in s20.parts if q.n == "LED"]:
    _sg = -float(np.sign(_led.p[0]))   # 안쪽 헤더 = 차 가운데 쪽
    _col = _OUT["OUT1" if _led.p[0] > 0 else "OUT2"][1]
    for _ax, _wc in ((14.74, _BLK), (12.2, _IVO), (9.66, _IVO)):
        _x = _sg * _ax
        _cab += [_band([_on(_led, (_x, 2.25, -13.2)), _on(_led, (_x, 2.25, -21))], 1.25, 0x111111),
                 _band(_smooth([_on(_led, (_x, 2.25, -21)), _on(_led, (_x, 2.25, -25)), _on(_led, (_x, 0.5, -29))]), 0.6, _wc)]
    _cab.append(_band([_on(_led, (_sg * 14.74, 3.8, -17)), _on(_led, (_sg * 9.66, 3.8, -17))], 1.2, _col))
_cab.append(_band([_on(_sv, (29.0, -14.0, -3.4)), _on(_sv, (29.0, -14.0, 3.4))], 1.4, _OUT["OUT3"][1]))   # 서보 선(부품에 붙은 토막) 색 띠
# 전원: 메인보드 뒤 옆면 BAT 잭 + 케이스 뒤 선 토막
_j = _mbw(-16.5, 1.5, 35.5)
_cab += [_band([_j, _mbw(-16.5, 1.5, 40.5)], 2.2, 0x111111), _band(_smooth([_mbw(-16.5, 1.5, 40.5), _mbw(-16, 0, 44), _mbw(-12, -4, 46), _mbw(-8, -7, 45)]), 1.4, 0x111111)]
_cj = _on(_cs21, (0, 0, 35.5)); _cf = _cs21.R @ np.array([0, 0, 1.0])
_cab += [_band([_cj, _cj + _cf * 5], 2.2, 0x111111), _band(_smooth([_cj + _cf * 5, _cj + _cf * 9 + (0, -1, 0), _cj + _cf * 10 + (3, -4, 0), _cj + _cf * 9 + (6, -6, 0)]), 1.4, 0x111111)]
s25.kw["bands"] = _cab + _modes(); s25.kw["madeNoPart"] = True
s25.kw["bookMark"] = {"type": "caution", "label": "DC 왼쪽 L · 오른쪽 R(검정 아래) · LED OUT1/OUT2 · 서보 OUT3(검정 위)"}
s25.cam = (-3.14, 0.1, False, None, None, None); s25.camSrc = "eye"
A.meta["finalBands"] = s25.kw["bands"]
A.meta["finalSlot"] = 0
A.steps[0].cam = (0.92, 0.70, False, None, None, None); A.steps[0].camSrc = "fit"
import stepchecks_meta; stepchecks_meta.apply(A, "met20")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
for _nt, _bt in _nuts10:   # 10번: 너트를 먼저 끼운 볼트(5_부품사전 "너트를 먼저 끼우고 조립") — 너트는 볼트에 실려 들어온다
    _nt.extra["hover"] = _bt.extra["hover"]; _nt.extra["carriedByHost"] = True; _nt.extra["noGuide"] = True
# 20번 띄움: 도구한계: auto_hover 가 옮겨진 앞 부품(19번 뒤집기)을 처음 자리(_base)로 재서 20번 너트·볼트를 59·91mm 로 띄워 바퀴를 지나감(sweep). 같은 식(부품 길이 + gap, 볼트는 LED 바깥 + MIN_GAP)만 다시 계산한다.
import hovercheck_meta as _hc
_gap20 = mv.auto_hover.__defaults__[0]
for _q in sorted(s20.parts, key=lambda q: q.extra["joinOrder"]):
    _h = mv._len_along(_q, mv._v(_q.extra["dir"])) + _gap20
    if _q.n == "8볼트": _h = max(_h, s20.parts[0].extra["hover"] + _ledh + _hc.MIN_GAP)
    _q.extra["hover"] = round(float(_h), 1)
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.meta["lift"]["26"] = A.meta["lift"].get("25", 0.0)   # 완성 화면 = 25번 높이(감독.md 완성 마무리 2)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met20_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met20_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
