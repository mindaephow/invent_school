# 메타 3권 배틀로봇 터치배틀(교재 17~24쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 24개 종류):
#   메인프레임 2
#   22브라켓 8
#   5볼트 46
#   30서포트 8
#   10서포트 6
#   20서포트 8
#   DC모터 4
#   23브라켓 4
#   너트 22
#   서보모터 2
#   8볼트 18
#   323프레임 3
#   17프레임 2
#   모터 혼 2
#   작은바퀴 2
#   40서포트 2
#   5서포트 2
#   중간바퀴 4
#   32볼트 4
#   315프레임 2
#   터치센서 2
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

A = Asm("met-3-met24", "배틀로봇 터치배틀", "교재 17~24쪽 · 배틀로봇 터치배틀 (1~23단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="리모컨은 조립하지 않는 부품이에요. 번호 조립은 아직 시작 전이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met24_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met24_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 17, 2: 17, 3: 17, 4: 18, 5: 18, 6: 18, 7: 19, 8: 19, 9: 19, 10: 20, 11: 20, 12: 20, 13: 21, 14: 21, 15: 21, 16: 22, 17: 22, 18: 22, 19: 23, 20: 23, 21: 23, 22: 24, 23: 24}
_USED = {1: '메인프레임 1, 22브라켓 6, 5볼트 12', 2: '30서포트 4, 22브라켓 2', 3: '10서포트 4, 20서포트 4, 5볼트 4', 4: 'DC모터 4, 5볼트 16', 5: '23브라켓 2, 너트 4', 6: '서보모터 1, 8볼트 2, 너트 2', 7: '323프레임 1, 17프레임 1, 모터 혼 1, 8볼트 2, 너트 2', 8: '작은바퀴 1, 10서포트 1, 5볼트 1, 너트 1', 9: '40서포트 2, 5서포트 2, 너트 2', 10: '8볼트 1', 11: '323프레임 1, 작은바퀴 1, 10서포트 1, 5볼트 1, 너트 1', 12: '5볼트 2', 13: '서보모터 1, 23브라켓 2, 8볼트 2, 너트 2', 14: '30서포트 4', 15: '중간바퀴 4, 32볼트 4', 16: '323프레임 1, 17프레임 1, 모터 혼 1, 22브라켓 2, 8볼트 2, 너트 2, 5볼트 4', 17: '8볼트 1', 18: '메인프레임 1, 5볼트 4', 19: '315프레임 2, 20서포트 2, 너트 2', 20: '20서포트 2, 5볼트 2', 21: '터치센서 2, 건전지 케이스 1, 메인보드1 1, 8볼트 4, 너트 4', 22: '8볼트 4', 23: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 2, 8: 2, 9: 2, 10: 1, 11: 3, 12: 1, 13: 4, 14: 1, 15: 1, 16: 5, 17: 1, 18: 1, 19: 6, 20: 1, 21: 7, 22: 1, 23: 1}
_HIST = {2: '1번 조립을 뒤집기', 7: '새 묶음은 창고 2에서 시작', 10: '창고 2 묶음을 불러와 창고 1 묶음과 합침', 11: '새 묶음은 창고 3에서 시작', 12: '창고 3 묶음을 불러와 창고 1 묶음과 합침', 13: '새 묶음은 창고 4에서 시작', 14: '창고 4 묶음을 불러와 창고 1 묶음과 합침', 16: '새 묶음은 창고 5에서 시작', 17: '창고 5 묶음을 불러와 창고 1 묶음과 합침', 19: '새 묶음은 창고 6에서 시작', 20: '창고 6 묶음을 불러와 창고 1 묶음과 합침', 21: '새 묶음은 창고 7에서 시작', 22: '창고 7 묶음을 불러와 창고 1 묶음과 합침'}
for _n in range(1, 24):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# 04 창고 정리(A3a): 책 그림에 안 보이는 앞 창고 번호는 hideMade(새 묶음 번호는 그 앞 전부), 합쳐 보이는 번호는 showMade
for _k, _last in ((7, 6), (8, 6), (9, 6), (11, 10), (13, 12), (16, 15), (19, 18), (21, 20)):
    A.steps[_k - 1].kw["hideMade"] = {str(_m): "%d번(다른 창고)" % _m for _m in range(1, _last + 1)}
for _k, _v in {10: [7, 8, 9], 12: [11], 14: [13], 17: [16], 20: [19], 22: [21]}.items(): A.steps[_k - 1].kw["showMade"] = _v

# ── 1~3번 (메인프레임 몸통). 긴 변 = X(열 1 이 -X), 1번은 금색 면(판 로컬 +y)이 위, H 줄 = +Z ──
def cols(x, y, z): return np.column_stack([x, y, z]).astype(float)
def hid(q, x, z):
    """부품 로컬 (x, z) 자리의 구멍 id."""
    return min(q.conn["holes"], key=lambda h: (h["pos"][0] - x) ** 2 + (h["pos"][2] - z) ** 2)["id"]
I3 = np.eye(3); FLIP = cols((1, 0, 0), (0, -1, 0), (0, 0, -1))        # FLIP = 긴 축(X)으로 뒤집기 / 볼트 머리 아래·서포트 수나사 위
def cam(st, t, p): st.cam = (t, p, False, None, None, None); st.camSrc = "fit"
# ── 1 ── 교재 17쪽 1번: 금색 면 긴 변 바깥 6자리(H1·G1, H6·G6, H7·G7, H12·G12, B1·A1, B6·A6)에 22브라켓, 5볼트 12개는 아래(검정 면)에서
s1 = A.steps[0]; s1.kw.pop("noPart", None); s1.note = "[교재 1] 메인프레임 긴 쪽 가장자리 6곳에 22브라켓을 얹고, 아래에서 5볼트 12개로 조여요(너트 없음)."
pl = s1.place("메인프레임", I3, (0, 1, 0))
R_H = cols((0, 0, 1), (0, 1, 0), (-1, 0, 0)); R_A = cols((0, 0, -1), (0, 1, 0), (1, 0, 0))   # 세로 날개(로컬 +x)가 판 바깥, 위로
for x, sg in [(-55, 1), (-5, 1), (5, 1), (55, 1), (-55, -1), (-5, -1)]:
    b_o = s1.attach("5볼트", FLIP, {"p1": (pl, hid(pl, x, 35 * sg))}, joinOrder=2)
    b_i = s1.attach("5볼트", FLIP, {"p1": (pl, hid(pl, x, 25 * sg))}, joinOrder=2)
    s1.recv("22브라켓", R_H if sg > 0 else R_A, {"h1": (b_o, "p1"), "h2": (b_i, "p1")}, dir=[0, 1, 0], against=(pl, hid(pl, x, 35 * sg)), holeThick=True, joinOrder=1)
cam(s1, 1.09, 0.84)
# ── 2 ── 교재 17쪽 2번: 1번을 뒤집고(검정 면 위, 브라켓 날개 아래) 30서포트 4 를 A7·B7, A12·B12 에 꽂아 판 밑 새 22브라켓 2개에 조여요
s2 = A.steps[1]; s2.kw.pop("noPart", None); s2.note = "[교재 2] 1번을 뒤집고 30서포트 4개를 꽂아, 판 밑의 22브라켓 2개에 조여요."
s2.kw["bookMark"] = {"type": "flip", "label": "01번 뒤집기"}
s2.move_made(Group("1번 조립", list(s1.parts)), FLIP, pivot=pl.p.copy(), shift=(0, 0, 0), hover=0.01, group="1번 조립", noGuide=True)
def hw(x, z): return hid(pl, x, -z)      # 뒤집은 뒤 화면 z → 판 구멍(로컬 z 는 반대)
R_Af = cols((0, 0, 1), (0, -1, 0), (1, 0, 0))     # 뒤집은 A 쪽 브라켓: 세로 날개 +Z 바깥, 아래로
for x in (5, 55):
    sa = s2.attach("30서포트", I3, {"p1": (pl, hw(x, 35))}, hostPose=True, joinOrder=3)
    sb = s2.attach("30서포트", I3, {"p1": (pl, hw(x, 25))}, hostPose=True, joinOrder=3)
    s2.place_rest("22브라켓", R_Af, "h1", pl, hw(x, 35), toward=(0, -1, 0), via=(sa, "p1"), dir=[0, -1, 0], recv=True, hostPose=True, holeFace=True, joinOrder=2)   # 서포트 돌기에 끼우는 브라켓은 recv 면 판 속에 묻힌다 → 판 밑면에 앉힌다
cam(s2, 0.72, 0.87)
# ── 3 ── 교재 17쪽 3번: 1열(x=-55)·6열(x=-5)의 D·E 줄에 아래에서 5볼트, 그 위에 10서포트(수나사 위), 20서포트
s3 = A.steps[2]; s3.kw.pop("noPart", None); s3.note = "[교재 3] 10서포트 4개를 아래에서 5볼트로 고정하고 그 위에 20서포트 4개를 조립해요."
for x in (-55, -5):
    for z in (5, -5):
        b = s3.attach("5볼트", FLIP, {"p1": (pl, hw(x, z))}, hostPose=True, joinOrder=3)
        s10 = s3.place_rest("10서포트", FLIP, "h1", pl, hw(x, z), toward=(0, 1, 0), via=(b, "p1"), dir=[0, 1, 0], recv=True, hostPose=True, joinOrder=1)
        s3.recv("20서포트", FLIP, {"h1": (s10, "p1")}, joinOrder=2)
cam(s3, 0.71, 0.82)

# ── 4 ── 교재 18쪽 4번: 긴 변 양쪽에 DC모터 2개씩. 플랜지 바깥 구멍(위·아래)을 22브라켓 세로 날개 2구멍에 겹치고, 모터 쪽에서 5볼트(16개). 축은 바깥, 두 모터의 축·선은 서로 먼 끝
s4 = A.steps[3]; s4.kw.pop("noPart", None); s4.note = "[교재 4] DC모터 4개를 긴 변 양쪽의 22브라켓에 5볼트 16개로 달아요. 모터 축은 바깥, 두 모터의 축은 서로 먼 끝 쪽이에요."
def wh(br, k):
    """브라켓 세로 날개 구멍(로컬 +x 면) 중 k(0 = 위, 1 = 아래) 번째."""
    return sorted((h for h in br.conn["holes"] if abs(h["dir"][0]) > 0.5), key=lambda h: -(br.p + br.R @ np.array(h["pos"]))[1])[k]["id"]
def brk(x, sz):
    return min((q for q in A.parts if q.n == "22브라켓"), key=lambda q: (q.p[0] - x) ** 2 + (q.p[2] - sz * 30) ** 2)
EAR = {h["id"]: h for h in partlib.get("DC모터")["holes"]}
def mh(R_m, end, k):
    """모터 귀 바깥 구멍: end = +1(축 쪽 귀)·-1(반대 귀), k = 0(위)·1(아래)."""
    return next(i for i, h in EAR.items() if abs(h["pos"][0] - 25 * end) < 1 and (R_m @ np.array(h["pos"]))[1] * (1 - 2 * k) > 1 and abs(h["pos"][2]) > 1)
for sz in (1, -1):
    for sx in (-1, 1):                       # sx = 모터가 있는 쪽 끝(로봇 길이 방향). 로컬 +x(축·선 쪽) = 그 끝, 로컬 +y(육각 축) = 바깥
        X = np.array((sx, 0, 0)); Y = np.array((0, 0, sz)); R_m = cols(X, Y, np.cross(X, Y))
        bo, bi = brk(55 * sx, sz), brk(5 * sx, sz)          # 끝 쪽·가운데 쪽 브라켓
        hb = bo.hole(wh(bo, 0))
        off = Y * 0.5 * (EAR[mh(R_m, 1, 0)]["len"] + hb["len"])      # 귀 안쪽 면이 날개 바깥 면에 닿는다(두 구멍 길이의 절반씩)
        m = s4.place_next("DC모터", R_m, mh(R_m, 1, 0), bo, wh(bo, 0), offset=tuple(float(v) for v in off), dir=[float(v) for v in Y], joinOrder=1)
        Rb = cols((1, 0, 0), Y, np.cross((1, 0, 0), Y))        # 볼트 머리 바깥, 나사가 로봇 안쪽
        for end in (1, -1):
            for k in (0, 1):
                s4.attach("5볼트", Rb, {"p1": (m, mh(R_m, end, k))}, joinOrder=2)
cam(s4, 0.29, 1.05)

# ── 5 ── 교재 18쪽 5번: 3번의 20서포트 두 쌍(x=-55, x=-5) 윗 수나사에 23브라켓 가로 2구멍(h1=+Z, h2=-Z), 위에서 너트 4. 세로 3구멍 날개는 위, 두 브라켓 모두 +Z(앞) 끝
s5 = A.steps[4]; s5.kw.pop("noPart", None); s5.note = "[교재 5] 23브라켓 2개의 가로 구멍 2곳을 20서포트 위에 끼우고 너트 4개로 조여요. 세로 날개는 위, 앞쪽 끝이에요."
def top20(x, z):
    return min((q for q in A.parts if q.n == "20서포트"), key=lambda q: (q.p[0] - x) ** 2 + (q.p[2] - z) ** 2)
R_23 = cols((0, 0, 1), (0, 1, 0), (-1, 0, 0))     # 가로 날개 h1(+Z)·h2(-Z), 세로 날개(로컬 +x)는 +Z
BR23 = {}
for x in (-55, -5):
    sa, sb = top20(x, 5), top20(x, -5)
    br = s5.recv("23브라켓", R_23, {"h1": (sa, "p1"), "h2": (sb, "p1")}, dir=[0, 1, 0], faceFromHole=True, joinOrder=1)
    BR23[x] = br
    for sup, h in ((sa, "h1"), (sb, "h2")):
        s5.place_next("너트", I3, "h1", br, h, offset=(0, 0.5 * (br.hole(h)["len"] + partlib.get("너트")["holes"][0]["len"]), 0), dir=[0, 1, 0], joinOrder=2, recv=True, thick=partlib.get("너트")["holes"][0]["len"],
                     marks=join_marks(Part("너트", I3, br.hole(h)["pos"], s5), [sup]))   # 날개 윗면에 앉는다(두 구멍 길이의 절반씩), 화살표 꼬리 = 서포트 수나사 끝(연결점)
cam(s5, 0.73, 0.87)
# ── 6 ── 교재 18쪽 6번: 서보모터 플랜지 가운데 구멍(h6·h7) ↔ 두 23브라켓 세로 날개 맨 위 구멍(h5). 축·선은 +Z 바깥, 축은 -X 끝. 8볼트 2(서보 쪽에서), 너트 2(브라켓 뒤)
s6 = A.steps[5]; s6.kw.pop("noPart", None); s6.note = "[교재 6] 서보모터를 23브라켓 2개의 맨 위 구멍에 8볼트 2개와 너트 2개로 달아요. 서보 축은 DC모터 축과 같은 바깥쪽이에요."
R_sv = cols((-1, 0, 0), (0, 0, 1), (0, 1, 0))     # 로컬 +y(축) → +Z, 로컬 +x(축이 치우친 쪽) → -X
sv = s6.place_next("서보모터", R_sv, "h6", BR23[-5], "h5", offset=(0, 0, 2.0), dir=[0, 0, 1], joinOrder=1)
for br, h in ((BR23[-5], "h6"), (BR23[-55], "h7")):
    bt = s6.attach("8볼트", cols((1, 0, 0), (0, 0, 1), (0, -1, 0)), {"p1": (sv, h)}, joinOrder=2)
    s6.recv("너트", cols((1, 0, 0), (0, 0, -1), (0, 1, 0)), {"h1": (bt, "p1")}, dir=[0, 0, -1], against=(br, "h5"), holeThick=True, joinOrder=3)
cam(s6, 0.19, 1.18)

# ── 7 ── 교재 19쪽 7번(새 창고 2): 323프레임 B17·B21(x=25·45) 아래에서 8볼트 2, 위에 17프레임 h1·h5, 그 위 모터 혼 h1(B21 볼트, 육각 구멍은 23번 끝 +X·위) → 너트 2
s7 = A.steps[6]; s7.kw.pop("noPart", None); s7.note = "[교재 7] 323프레임에 17프레임을 겹치고 모터 혼을 얹어 8볼트 2개와 너트 2개로 조여요. 육각 구멍이 23번 끝 쪽으로 가요."
f3 = s7.place("323프레임", I3, (0, 1, 0))
h17, h21 = hid(f3, 25, 0), hid(f3, 45, 0)
b17 = s7.attach("8볼트", FLIP, {"p1": (f3, h17)}, joinOrder=3)
b21 = s7.attach("8볼트", FLIP, {"p1": (f3, h21)}, joinOrder=3)
f17 = s7.recv("17프레임", I3, {"h1": (b17, "p1"), "h5": (b21, "p1")}, dir=[0, 1, 0], against=(f3, h17), holeThick=True, joinOrder=1)
horn = s7.recv("모터 혼", I3, {"h1": (b21, "p1")}, dir=[0, 1, 0], against=(f17, "h5"), holeThick=True, joinOrder=2)
_nl = partlib.get("너트")["holes"][0]["len"]
def nut_on(st, host, h, sup, **kw):
    """host 구멍 윗면에 앉는 너트(두 구멍 길이의 절반씩), 화살표 꼬리 = 볼트·서포트 수나사 끝."""
    return st.place_next("너트", I3, "h1", host, h, offset=(0, 0.5 * (host.hole(h)["len"] + _nl), 0), dir=[0, 1, 0], recv=True, thick=_nl,
                         marks=join_marks(Part("너트", I3, host.hole(h)["pos"], st), [sup]), **kw)
nut_on(s7, f17, "h1", b17, joinOrder=4)
nut_on(s7, horn, "h1", b21, joinOrder=4)
s7.cam = (0.37, 0.73, False, None, None, None); s7.camSrc = "fit"
# ── 8 ── 교재 19쪽 8번: 7번 묶음을 긴 축으로 세워(뒷면이 앞, A 줄이 아래) A1 구멍(뒷면 23번 끝)에 뒤에서 10서포트 수나사 → 앞에서 너트. 작은바퀴 육각 보스(로컬 -y)가 프레임 쪽, 바깥 원판에서 5볼트
s8 = A.steps[7]; s8.kw.pop("noPart", None); s8.note = "[교재 8] 7번에서 만든 것을 뒷면이 보이게 세워요. 끝 구멍 뒤에 작은바퀴를 10서포트로 달고, 앞은 너트, 바퀴 바깥은 5볼트로 조여요."
STAND = cols((1, 0, 0), (0, 0, -1), (0, 1, 0))      # 로컬 +y(앞면·머리) -> -Z(뒤), 로컬 -z(A 줄) -> 아래
_up = partlib.get("작은바퀴")["size"][0] / 2 + abs(f3.hole(hid(f3, -55, -5))["pos"][2]) - f3.p[1]   # 세우면 바퀴 밑이 바닥(y=0)
s8.move_made(Group("7번 조립", list(s7.parts)), STAND, pivot=f3.p.copy(), shift=(0, float(_up), 0), hover=0.01, group="7번 조립", noGuide=True)
ha1 = hid(f3, -55, -5)
sp = s8.attach("10서포트", STAND, {"p1": (f3, ha1)}, hostPose=True, joinOrder=1)
_wh = {h["id"]: h for h in partlib.get("작은바퀴")["holes"]}
_disk = _wh["h2"]["pos"][1] - _wh["h2"]["len"] / 2          # 바깥 원판의 안쪽 면(로컬 y) = 서포트 바깥 끝(볼트 머리는 오목 바닥에 앉는다, _HEAD_SEAT)
whl = s8.place_next("작은바퀴", STAND, "h1", sp, "h1", offset=(0, 0, _disk - sp.hole("h1")["len"] / 2), dir=[0, 0, -1], joinOrder=2)
s8.attach("5볼트", STAND, {"p1": (whl, "h1")}, joinOrder=3)
_nz = 0.5 * (f3.hole(ha1)["len"] + _nl)
_NZ = cols((1, 0, 0), (0, 0, 1), (0, -1, 0))
s8.place_next("너트", _NZ, "h1", f3, ha1, offset=(0, 0, _nz), dir=[0, 0, 1], recv=True, thick=_nl,
              marks=join_marks(Part("너트", _NZ, f3.hole(ha1)["pos"], s8), [sp]), joinOrder=3)
s8.cam = (0.55, 0.97, False, None, None, None); s8.camSrc = "fit"

import stepchecks_meta; stepchecks_meta.apply(A, "met24")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met24_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met24_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
