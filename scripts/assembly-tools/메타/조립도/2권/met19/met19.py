# 메타 2권 투석기로봇 캐터(교재 107~115쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 30개 종류):
#   메인프레임 1
#   40서포트 4
#   39브라켓 1
#   너트 54
#   5볼트 32
#   경첩 1
#   37프레임 2
#   8볼트 30
#   10서포트 12
#   115프레임 3
#   20서포트 6
#   315프레임 7
#   30서포트 6
#   터치센서 2
#   중간바퀴 2
#   32볼트 2
#   건전지 케이스 1
#   135브라켓 2
#   5서포트 4
#   22브라켓 2
#   323프레임 2
#   17프레임 2
#   노란고무줄 2
#   작은바퀴 2
#   111프레임 1
#   모터 혼 1
#   서보모터 1
#   메인보드1 1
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

A = Asm("met-2-met19", "투석기로봇 캐터", "교재 107~115쪽 · 투석기로봇 캐터 (1~25단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="리모컨은 조립하지 않는 부품이에요. 번호 조립은 아직 시작 전이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met19_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met19_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 107, 2: 107, 3: 107, 4: 108, 5: 108, 6: 108, 7: 109, 8: 109, 9: 109, 10: 110, 11: 110, 12: 110, 13: 111, 14: 111, 15: 111, 16: 112, 17: 112, 18: 112, 19: 113, 20: 113, 21: 113, 22: 114, 23: 114, 24: 114, 25: 115}
_USED = {1: '메인프레임 1, 40서포트 4, 39브라켓 1, 너트 4, 5볼트 4', 2: '경첩 1, 5볼트 2', 3: '37프레임 2, 8볼트 6, 너트 6', 4: '10서포트 8', 5: '10서포트 2, 너트 2', 6: '115프레임 2, 8볼트 4, 너트 4', 7: '20서포트 6, 315프레임 2, 너트 6, 5볼트 6', 8: '30서포트 4, 너트 2', 9: '터치센서 2, 8볼트 4, 너트 4', 10: '중간바퀴 2, 32볼트 2, 10서포트 2', 11: '너트 2', 12: '건전지 케이스 1, 30서포트 2, 너트 2', 13: '315프레임 1, 135브라켓 2, 5서포트 2, 5볼트 2, 8볼트 2, 너트 2', 14: '315프레임 1, 22브라켓 2, 5볼트 4, 8볼트 2, 너트 2', 15: '315프레임 1, 115프레임 1, 5볼트 4', 16: '315프레임 1, 323프레임 1, 5서포트 2, 5볼트 2, 8볼트 2, 너트 2', 17: '315프레임 1, 너트 4', 18: '323프레임 1, 17프레임 1, 8볼트 6, 너트 6', 19: '8볼트 2, 너트 2', 20: '노란고무줄 2', 21: '작은바퀴 2, 115프레임 1, 5볼트 2, 너트 2', 22: '17프레임 1, 모터 혼 1, 서보모터 1, 8볼트 2, 너트 2', 23: '5볼트 2', 24: '메인보드1 1, 5볼트 4', 25: '3P 케이블 2'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 1, 9: 1, 10: 2, 11: 1, 12: 1, 13: 3, 14: 3, 15: 3, 16: 3, 17: 3, 18: 3, 19: 1, 20: 1, 21: 1, 22: 4, 23: 1, 24: 1, 25: 1}
_HIST = {10: '새 묶음은 창고 2에서 시작', 11: '창고 2 묶음을 불러와 창고 1 묶음과 합침', 13: '새 묶음은 창고 3에서 시작', 19: '창고 3 묶음을 불러와 창고 1 묶음과 합침', 22: '새 묶음은 창고 4에서 시작', 23: '창고 4 묶음을 불러와 창고 1 묶음과 합침'}
for _n in range(1, 26):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# 04 창고 정리 2차 — 번호별 책 그림(refs/met19/NN.jpg)에서 읽은 값(A3a): 안 보이는 앞 창고 번호 = hideMade(값 = 보관 이름), 합쳐서 보이는 다른 창고 번호 = showMade
_HIDE = {10: (range(1, 10), "그룹 1"), **{n: (range(1, 13), "그룹 1") for n in range(13, 19)}, 22: (range(1, 22), "그룹 1")}
_ARM = list(range(13, 19))   # 창고 3 의 팔(13~18번), 19번에서 본체에 합친다
_SHOW = {11: [10], 12: [10], 19: [10] + _ARM, 20: [10] + _ARM, 21: [10] + _ARM, 23: [10] + _ARM + [22], 24: [10] + _ARM + [22], 25: [10] + _ARM + [22]}
for _n, (_r, _name) in _HIDE.items(): A.steps[_n - 1].kw["hideMade"] = {str(_j): _name for _j in _r}
for _n, _v in _SHOW.items(): A.steps[_n - 1].kw["showMade"] = _v

import moves_meta as mv
SKEL = A.steps
FLIP = np.diag([1.0, -1.0, -1.0])                       # 볼트(아래에서 위로)·40서포트(수나사 위)
R_BR = np.diag([-1.0, 1.0, -1.0])                       # 39브라켓 — 세운 날개가 메인프레임 −x 끝 바깥쪽
I3 = np.eye(3)
# ── 1 ── 교재 107쪽 1번 (② 분홍 링 4구멍 = 메인프레임 열2·3(x −45·−35) × 줄D·E(z −5·+5), ① = 브라켓 네 모서리 구멍)
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 메인프레임을 눕혀 놓고 40서포트 4개를 5볼트로 밑에서 조인 뒤, 39브라켓을 얹고 너트 4개로 고정해요."
s1.cam = (0.45, 0.76, False, None, None, None); s1.camSrc = "fit"
_bp = partlib.get("5볼트"); _head = _bp["size"][1] - _bp["pegs"][0]["len"]          # 판 밑으로 나오는 볼트 머리 높이
mf = s1.place("메인프레임", I3, (0, partlib.get("메인프레임")["size"][1] / 2 + _head, 0))   # 머리가 바닥(y=0)에 닿게 판을 얹는다
_H = ["h67", "h41", "h68", "h42"]                          # (x,z) = (−45,−5)(−45,5)(−35,−5)(−35,5)
bolts = [s1.attach("5볼트", FLIP, {"p1": (mf, h)}, joinOrder=2) for h in _H]
sups = [s1.place_rest("40서포트", FLIP, "h1", mf, h, toward=(0, 1, 0), via=(b, "p1"), dir=[0, 1, 0], recv=True, joinOrder=1) for h, b in zip(_H, bolts)]
br = s1.recv("39브라켓", R_BR, {"h1": (sups[0], "p1"), "h3": (sups[1], "p1"), "h7": (sups[2], "p1"), "h9": (sups[3], "p1")}, dir=[0, 1, 0], faceFromHole=True, joinOrder=3)
for sp, h in zip(sups, ["h1", "h3", "h7", "h9"]):
    s1.place_rest("너트", I3, "h1", br, h, toward=(0, 1, 0), via=(sp, "p1"), dir=[0, 1, 0], recv=True, holeFace=True, joinOrder=4)
# ── 2 ── 교재 107쪽 2번 (분홍 링 = 브라켓 세운 날개의 양 끝 구멍 h10·h12, 경첩 아래 날개 h1·h3)
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 경첩을 브라켓 세운 날개 바깥면에 대고 5볼트 2개로 고정해요. 위쪽 날개는 위로 세워요."
s2.cam = (-0.66, 1.08, False, [(x, y, z) for x in (-110, 59) for y in (2, 75) for z in (-39, 39)], None, None); s2.camSrc = "fit"   # 초점 상자: 떠 있는 경첩·볼트까지 화면 안
R_HG = np.array([[0, -1, 0], [0, 0, -1], [1, 0, 0]], float)   # 경첩: 통 축 = 세계 z, h4~h6 날개(접는 쪽)가 위
_gap = -(br.hole("h10")["len"] + partlib.get("경첩")["holes"][0]["len"]) / 2   # 두 판 면이 닿는 구멍 가운데 거리
hg = s2.place_next("경첩", R_HG, "h1", br, "h10", offset=(_gap, 0, 0), dir=[-1, 0, 0], joinOrder=1)
R_BX = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]], float)   # 볼트 나사가 +x
for h in ("h1", "h3"):
    s2.attach("5볼트", R_BX, {"p1": (hg, h)}, joinOrder=2)
# ── 3 ── 교재 107쪽 3번 (분홍 링 = 메인프레임 (x25,z±35)·(x25,z±25)·(x35,z±25) 세 구멍씩, 37프레임 두 개는 밑면 양옆 x30·z∓40)
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 37프레임 2개를 메인프레임 밑면 양옆에 바깥으로 튀어나오게 대고, 8볼트 6개를 위에서 꽂아 밑에서 너트로 조여요."
s3.cam = (0.63, 0.88, False, None, None, None); s3.camSrc = "fit"
R_37 = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float)   # 37프레임 긴 변 = 세계 z
_F = []
for _mh, _fh in ((("h114", "h101", "h102"), ("h5", "h7", "h21")), (("h23", "h24", "h10"), ("h1", "h15", "h3"))):
    _b = [s3.attach("8볼트", I3, {"p1": (mf, h)}, joinOrder=2) for h in _mh]   # 재생 순서: 37프레임(1) → 8볼트(2) → 너트(3)
    _f = s3.recv("37프레임", R_37, {f: (b, "p1") for f, b in zip(_fh, _b)}, dir=[0, -1, 0], against=(mf, _mh[0]), holeThick=True, joinOrder=1)
    for b, f in zip(_b, _fh):
        s3.place_rest("너트", FLIP, "h1", _f, f, toward=(0, -1, 0), via=(b, "p1"), dir=[0, -1, 0], recv=True, holeFace=True, joinOrder=3)
    _F.append(_f)
# ── 4 ── 교재 108쪽 4번 (분홍 링 4구멍 = (x−25,z∓35)·(x35,z∓35). 위 서포트 수나사가 판을 지나 밑 서포트에 박힌다 — x35 쪽은 37프레임도 지난다)
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 10서포트 8개를 써요. 위 절반은 메인프레임 위에서 아래로 꽂고, 나머지는 밑에서 수나사에 돌려 끼워요."
s4.cam = (0.72, 0.92, False, None, None, None); s4.camSrc = "fit"
for _h, _host in (("h108", (mf, "h108")), ("h4", (mf, "h4")), ("h115", (_F[0], "h19")), ("h11", (_F[1], "h17"))):
    _up = s4.attach("10서포트", I3, {"p1": (mf, _h)}, joinOrder=1)
    s4.place_rest("10서포트", I3, "h1", _host[0], _host[1], toward=(0, -1, 0), via=(_up, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)
# ── 5 ── 교재 108쪽 5번 (분홍 링 2구멍 = (x55,z35)·(x55,z25))
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 10서포트 2개를 메인프레임 한쪽 모서리에 위에서 꽂고 밑에서 너트로 조여요."
s5.cam = (0.71, 0.9, False, None, None, None); s5.camSrc = "fit"
for _h in ("h13", "h26"):
    _sp = s5.attach("10서포트", I3, {"p1": (mf, _h)}, joinOrder=1)
    s5.place_rest("너트", FLIP, "h1", mf, _h, toward=(0, -1, 0), via=(_sp, "p1"), dir=[0, -1, 0], recv=True, holeFace=True, joinOrder=2)
# ── 6 ── 교재 108쪽 6번: 책이 밑면을 위로 본 장면(검은 면) → 긴 축(X) 둘레 180° 뒤집는다. 분홍 링 = 밑면 (x15,z±5)·(x55,z±5) 4구멍(판 부품 로컬 z 는 뒤집혀 h48↔h74, h52↔h78)
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 뒤집어서 밑면(검은 면)이 위로 오게 놓아요. 115프레임 2개를 밑면에 대고 끝이 바깥으로 길게 나오게 한 뒤, 8볼트 4개를 끼우고 너트 4개로 조여요."
s6.cam = (0.76, 0.77, False, None, None, None); s6.camSrc = "fit"
FL = np.diag([1.0, -1.0, -1.0])
_body = [q for st in A.steps[:5] for q in st.parts]
_pv = np.array([0.0, mf.p[1], 0.0])
_ylo = min(float((FL @ (q.p - _pv))[1] + _pv[1] - (np.abs(FL @ q.R) @ (np.array(q.conn.get("size") or partlib.get(q.n)["size"], float) / 2))[1]) for q in _body)   # 뒤집었을 때 가장 낮은 면 → 바닥 y=0
_sh = (0.0, -_ylo, 0.0)
s6.move_made(Group("1~5번 몸판", _body), FL, pivot=_pv, shift=_sh, hover=0.01, group="몸판 뒤집기", noGuide=True)
s6.kw["bookMark"] = {"type": "flip", "label": "5 뒤집기"}
_F115 = []
for _a, _b in (("h74", "h78"), ("h48", "h52")):        # 세계 z=+5 줄 · z=−5 줄 (x15, x55)
    _bs = [s6.attach("8볼트", FLIP, {"p1": (mf, h)}, hostPose=True, joinOrder=2) for h in (_a, _b)]
    _f = s6.recv("115프레임", I3, {"h1": (_bs[0], "p1"), "h9": (_bs[1], "p1")}, dir=[0, 1, 0], against=(mf, _a), holeThick=True, hostPose=True, joinOrder=1)
    for b, h in zip(_bs, ("h1", "h9")):
        s6.place_rest("너트", I3, "h1", _f, h, toward=(0, 1, 0), via=(b, "p1"), dir=[0, 1, 0], recv=True, holeFace=True, joinOrder=3)
    _F115.append(_f)
# ── 7 ── 교재 109쪽 7번: 다시 바로 세운다(금색 면 위). 20서포트 6개 수나사를 37프레임 밑에서 통과시켜 위에서 너트, 서포트 밑에 315프레임 2개를 5볼트로.
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 다시 바로 놓아요. 20서포트 6개의 수나사를 37프레임 아래에서 위로 통과시켜 너트로 조이고, 서포트 밑에 315프레임 2개를 대고 5볼트 6개를 밑에서 조여요."
s7.cam = (1.55, 1.0, False, None, None, None); s7.camSrc = "fit"
s7.move_made(Group("6번까지 몸판", _body + s6.parts), FL, pivot=_pv, shift=_sh, hover=0.01, group="몸판 뒤집기", noGuide=True)
s7.kw["bookMark"] = {"type": "flip", "label": "6 뒤집기"}
for _f37, _hs, _cz in ((_F[1], ("h6", "h21", "h19"), 50), (_F[0], ("h2", "h15", "h17"), -50)):   # 세계 (x25,|z|50) · (x35,|z|55) · (x35,|z|45)
    _sps = [s7.attach("20서포트", FLIP, {"p1": (_f37, h)}, hostPose=True, joinOrder=1) for h in _hs]
    _h315 = ("h16", "h3" if _cz > 0 else "h33", "h33" if _cz > 0 else "h3")
    _f3 = s7.place_rest("315프레임", I3, "h16", _sps[0], "h1", toward=(0, -1, 0), dir=[0, -1, 0], recv=True, joinOrder=2)
    _bs = [s7.attach("5볼트", FLIP, {"p1": (_f3, h)}, joinOrder=3) for h in _h315]
    _f3.extra["marks"] = join_marks(_f3, _bs)
    for sp, h in zip(_sps, _hs):
        s7.place_rest("너트", I3, "h1", _f37, h, toward=(0, 1, 0), via=(sp, "p1"), dir=[0, 1, 0], recv=True, holeFace=True, hostPose=True, joinOrder=3)
# ── 8 ── 교재 109쪽 8번 (분홍 링 = 경첩 쪽 끝 모서리 (x−55,z±35)). 30서포트 2개씩 위아래로 이어 긴 다리 2개
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 30서포트를 2개씩 위아래로 이어 긴 다리 2개를 만들어요. 위 서포트의 수나사를 메인프레임 모서리 구멍 아래에서 위로 통과시키고 위에서 너트 2개로 조여요."
s8.cam = (-1.05, 0.96, False, [(x, y, z) for x in (-55, 95) for y in (-60, 75) for z in (-85, 60)], None, None); s8.camSrc = "fit"
for _h in ("h1", "h105"):
    _up = s8.attach("30서포트", FLIP, {"p1": (mf, _h)}, hostPose=True, joinOrder=1)
    s8.attach("30서포트", FLIP, {"p1": (_up, "h1")}, joinOrder=2)
    s8.place_rest("너트", I3, "h1", mf, _h, toward=(0, 1, 0), via=(_up, "p1"), dir=[0, 1, 0], recv=True, holeFace=True, hostPose=True, joinOrder=3)
# ── 9 ── 교재 109쪽 9번 (분홍 링: 115프레임 바깥 끝 구멍 x85 두 곳 ↔ 센서 5구멍 줄의 2·4번째, 오른쪽 315프레임 바깥 열 x50·x70 ↔ 센서 1·5번째)
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 터치센서 2개를 가운데 115프레임 두 개의 끝 구멍 위와, 90도 돌려 오른쪽 315프레임 위에 얹고, 8볼트 4개와 너트 4개로 조여요."
s9.cam = (1.57, 0.87, False, None, None, None); s9.camSrc = "fit"
R_TC = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float)   # 가운데 센서: 구멍 줄이 몸판 쪽(−x), 줄이 세계 z
_f115m = [q for q in _F115 if q.p[2] < 0][0]; _f115p = [q for q in _F115 if q.p[2] > 0][0]
_f315p, _f315m = (sorted([q for q in s7.parts if q.n == "315프레임"], key=lambda q: -q.p[2]))
_tc = s9.place_rest("터치센서", R_TC, "h2", _f115m, "h15", toward=(0, 1, 0), dir=[0, 1, 0], pegTarget=True, hostPose=True, joinOrder=1)
_tr = s9.place_rest("터치센서", I3, "h1", _f315m, "h36", toward=(0, 1, 0), dir=[0, 1, 0], pegTarget=True, joinOrder=1)
for _sn, _sh, _fr, _fh, _hp in ((_tc, "h2", _f115m, "h15", True), (_tc, "h4", _f115p, "h15", True), (_tr, "h1", _f315m, "h36", False), (_tr, "h5", _f315m, "h40", False)):
    _b = s9.attach("8볼트", I3, {"p1": (_sn, _sh)}, joinOrder=2)
    _hl = _fr.hole(_fh); _sn.extra["marks"] = (_sn.extra.get("marks") or []) + [rnd(_hl["pos"] + np.array((0.0, _hl["len"] / 2, 0.0)))]   # 화살표 = 받는 프레임 구멍 윗면 → 센서 구멍
    s9.place_rest("너트", FLIP, "h1", _fr, _fh, toward=(0, -1, 0), via=(_b, "p1"), dir=[0, -1, 0], recv=True, holeFace=True, hostPose=_hp, joinOrder=3)
# ── 10 ── 교재 110쪽 10번: 새 묶음(창고 2). 중간바퀴 2개를 나란히(축 세로), 32볼트를 밑에서 꿰어 위의 10서포트 암나사에 조인다
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 32볼트 2개를 중간바퀴 밑에서 꿰어 위의 10서포트에 조여요. 10서포트의 돌기는 위를 향해요."
s10.cam = (1.57, 0.85, False, [(x, y, z) for x in (-40, 40) for y in (0, 80) for z in (-115, 115)], None, None); s10.camSrc = "eye"
_wd = partlib.get("중간바퀴"); _bp32 = partlib.get("32볼트")
_wy = _wd["holes"][0]["len"] / 2 + _bp32["size"][1] - _bp32["pegs"][0]["len"]          # 볼트 머리가 바닥에 닿는 높이
_wp = s10.place("중간바퀴", I3, (0, _wy, (_wd["size"][2] + 12) / 2))                    # 화면 왼쪽 = +z
_wm = s10.place_next("중간바퀴", I3, "h1", _wp, "h1", offset=(0, 0, -(_wd["size"][2] + 12)), joinOrder=1)
_WB = []
for _wh in (_wp, _wm):
    _bt = s10.attach("32볼트", FLIP, {"p1": (_wh, "h1")}, joinOrder=2)
    _sp = s10.recv("10서포트", FLIP, {"h1": (_bt, "p1")}, dir=[0, 1, 0], against=(_wh, "h1"), holeThick=True, joinOrder=1)
    _WB.append((_wh, _bt, _sp))
# ── 11 ── 교재 110쪽 11번 (분홍 링 = 315프레임 두 개의 끝 바깥 구멍 x95·z±55): 바퀴 묶음의 서포트 수나사를 밑에서 위로 통과, 너트 2
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 바퀴 묶음의 서포트 수나사를 315프레임 끝 구멍 밑에서 위로 통과시키고 위에서 너트로 조여요."
s11.cam = (1.58, 0.97, False, [(x, y, z) for x in (-60, 150) for y in (-125, 75) for z in (-90, 90)], None, None); s11.camSrc = "fit"
for (_wh, _bt, _sp), _fr, _fh, _nm in ((_WB[0], _f315p, "h15", "왼쪽"), (_WB[1], _f315m, "h45", "오른쪽")):
    _sft = merge_shift(_sp, "p1", _fr, _fh)
    s11.move_made(Group(_nm + " 바퀴 묶음", [_wh, _bt, _sp]), I3, pivot=tuple(float(v) for v in _wh.p), shift=tuple(float(v) for v in _sft), dir=[0, -1, 0], group=_nm + " 바퀴", marks="auto")
    s11.place_rest("너트", I3, "h1", _fr, _fh, toward=(0, 1, 0), via=(_sp, "p1"), dir=[0, 1, 0], recv=True, holeFace=True, joinOrder=2)
# ── 12 ── 교재 110쪽 12번: 뒤집어(밑면 위) 건전지 케이스를 4번 밑 10서포트의 아래로 나온 수나사 4곳에 얹는다. x35 두 곳은 30서포트, x−25 두 곳은 너트
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 뒤집어서 밑면이 위로 오게 놓아요. 건전지 케이스를 서포트 수나사 4곳에 얹고, 바퀴 쪽 2곳은 30서포트를 돌려 끼우고 경첩 쪽 2곳은 너트로 조여요."
s12.cam = (-1.58, 0.51, False, None, None, None); s12.camSrc = "fit"
_all = [q for st in A.steps[:11] for q in st.parts]
_ylo12 = min(float((FL @ (q.p - _pv))[1] + _pv[1] - (np.abs(FL @ q.R) @ (np.array(q.conn.get("size") or partlib.get(q.n)["size"], float) / 2))[1]) for q in _all)
s12.move_made(Group("11번까지 몸판", _all), FL, pivot=_pv, shift=(0.0, -_ylo12, 0.0), hover=0.01, group="몸판 뒤집기", noGuide=True)
s12.kw["bookMark"] = {"type": "flip", "label": "11 뒤집기"}
_low = [s4.parts[i] for i in (1, 3, 5, 7)]                      # 4번 밑 10서포트(뒤집으면 수나사가 위)
_x35 = sorted([q for q in _low if q.p[0] > 0], key=lambda q: -q.p[2]); _x25 = sorted([q for q in _low if q.p[0] < 0], key=lambda q: -q.p[2])
R_CASE = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)   # 날개 긴 변 = 세계 x, 손잡이 나사가 바퀴 쪽(+x)
_case = s12.recv("건전지 케이스", R_CASE, {"h1": (_x35[0], "p1"), "h14": (_x35[1], "p1")}, dir=[0, 1, 0], faceFromHole=True, joinOrder=1)
for _sp, _h in ((_x35[0], "h1"), (_x35[1], "h14")):
    s12.place_rest("30서포트", FLIP, "h1", _case, _h, toward=(0, 1, 0), via=(_sp, "p1"), dir=[0, 1, 0], recv=True, holeFace=True, joinOrder=2)
for _sp, _h in ((_x25[0], "h13"), (_x25[1], "h26")):
    s12.place_rest("너트", I3, "h1", _case, _h, toward=(0, 1, 0), via=(_sp, "p1"), dir=[0, 1, 0], recv=True, holeFace=True, joinOrder=2)
# ── 13 ── 교재 111쪽 13번: 새 묶음(창고 3). 315프레임 −x 끝 위에 135브라켓 2개(A·C열 1·3칸), 1칸 8볼트+너트, 3칸 5볼트+5서포트(수나사 위)
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 315프레임 끝 위에 135브라켓 2개를 꺾인 쪽이 밖(위)을 보게 놓고, 1칸은 검정 8볼트와 너트, 3칸은 흰 5볼트를 밑에서 끼워 5서포트로 조여요."
s13.cam = (0.0, 0.65, False, None, None, None); s13.camSrc = "eye"
_arm = s13.place("315프레임", I3, (0, 5, 0))
_BR = []
for _h1, _h3 in (("h31", "h33"), ("h1", "h3")):                  # A열(먼 쪽)·C열
    _br = s13.place_rest("135브라켓", I3, "h1", _arm, _h1, toward=(0, 1, 0), dir=[0, 1, 0], joinOrder=1)
    _BR.append(_br)
    _b8 = s13.attach("8볼트", FLIP, {"p1": (_arm, _h1)}, joinOrder=2)
    s13.place_rest("너트", I3, "h1", _br, "h1", toward=(0, 1, 0), via=(_b8, "p1"), dir=[0, 1, 0], recv=True, holeFace=True, joinOrder=3)
    _b5 = s13.attach("5볼트", FLIP, {"p1": (_arm, _h3)}, joinOrder=2)
    s13.place_rest("5서포트", FLIP, "h1", _br, "h2", toward=(0, 1, 0), via=(_b5, "p1"), dir=[0, 1, 0], recv=True, holeFace=True, joinOrder=3)
# ── 14 ── 교재 111쪽 14번: 브라켓 꺾인 부분(h4)의 바깥 면에 315프레임을 가로(z)로 대고 8볼트 2·너트 2(7·9칸 가운데 줄), 양끝 A·C열에 22브라켓 2개를 5볼트 4개로
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 브라켓 꺾인 끝에 315프레임을 가로로 대고 8볼트 2개와 너트 2개로 조여요. 양쪽 끝에는 22브라켓을 5볼트 4개로 달아요."
s14.cam = (-1.57, 2.4, False, None, None, None); s14.camSrc = "eye"
_c = 0.5 ** 0.5
_N = (_c, _c, 0.0); _NM = (-_c, -_c, 0.0)
R_X = np.array([[0, _c, -_c], [0, _c, _c], [1, 0, 0]], float)     # 가로 프레임: 긴 축 → z, 윗면 → 브라켓 안쪽 법선, 폭 → 꺾인 끝 방향
R_22 = np.array([[-_c, -_c, 0], [_c, -_c, 0], [0, 0, 1]], float)  # 22브라켓: 눕는 다리 → 폭 방향, 선 다리 → 바깥(볼트 머리 쪽)
_OFF = (-1.5 * _c, -1.5 * _c, 0.0)                              # 맞닿는 면: 브라켓 반두께 0.5 + 프레임 반두께 1
_x = s14.place_next("315프레임", R_X, "h22", _BR[0], "h4", offset=_OFF, dir=list(_NM), joinOrder=1)
for _br, _fh in ((_BR[0], "h22"), (_BR[1], "h24")):
    _b = s14.attach("8볼트", R_22, {"p1": (_x, _fh)}, joinOrder=2)
    s14.recv("너트", R_X, {"h1": (_b, "p1")}, dir=list(_N), against=(_br, "h4"), holeThick=True, joinOrder=3)
for _h1, _h2 in (("h1", "h31"), ("h15", "h45")):
    _b22 = s14.place_next("22브라켓", R_22, "h1", _x, _h1, offset=_OFF, dir=list(_NM), joinOrder=1)
    for _fh in (_h1, _h2):
        s14.attach("5볼트", R_X, {"p1": (_x, _fh)}, joinOrder=2)
mv.auto_hover(A)
floor_lift_all(A)
_fdef = _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "met19_def.json")
_df = json.load(open(_fdef, encoding="utf-8")); _df["lift"] = A.meta.get("lift") or {}; json.dump(_df, open(_fdef, "w", encoding="utf-8"), ensure_ascii=False)   # 검사(design-verify 바닥 기준)가 화면과 같은 올림을 읽게
import stepchecks_meta; stepchecks_meta.apply(A, "met19")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met19_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met19_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
