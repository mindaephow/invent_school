# 메타 2권 배틀로봇 더블샷건(교재 48~55쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 26개 종류):
#   서보모터 1
#   30서포트 7
#   5볼트 25
#   37프레임 1
#   17프레임 5
#   모터 혼 3
#   10서포트 10
#   8볼트 20
#   너트 36
#   315프레임 3
#   20서포트 10
#   323프레임 2
#   115프레임 1
#   40서포트 2
#   중간바퀴 2
#   32볼트 2
#   메인프레임 1
#   111프레임 4
#   22브라켓 2
#   23브라켓 2
#   DC모터 2
#   모터볼트 2
#   39브라켓 2
#   메인보드1 1
#   건전지 케이스 1
#   리모컨 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib_meta.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib_meta import *

A = Asm("met-2-met15", "배틀로봇 더블샷건", "교재 48~55쪽 · 배틀로봇 더블샷건 (1~23단계)", camera={"target": [-25, 75, 0], "radius": 420, "theta": -0.95, "phi": 0.9},
        listNote="리모컨은 조립하지 않는 부품이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met15_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met15_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 48, 2: 48, 3: 48, 4: 49, 5: 49, 6: 49, 7: 50, 8: 50, 9: 50, 10: 51, 11: 51, 12: 51, 13: 52, 14: 52, 15: 52, 16: 53, 17: 53, 18: 53, 19: 54, 20: 54, 21: 54, 22: 55, 23: 55}
_USED = {1: '서보모터 1, 30서포트 3, 5볼트 3', 2: '37프레임 1, 17프레임 1, 모터 혼 1, 10서포트 4, 5볼트 4, 8볼트 1, 너트 1', 3: '8볼트 1', 4: '315프레임 1, 20서포트 4, 너트 4', 5: '너트 4', 6: '323프레임 2, 5볼트 4', 7: '115프레임 1, 40서포트 2, 5볼트 2', 8: '너트 2', 9: '중간바퀴 2, 20서포트 2, 32볼트 2', 10: '너트 2', 11: '메인프레임 1, 20서포트 4, 너트 4', 12: '111프레임 4, 17프레임 4, 315프레임 2, 8볼트 8, 너트 8', 13: '22브라켓 2, 30서포트 4', 14: '5볼트 4', 15: '5볼트 4', 16: '모터 혼 2, 23브라켓 2, 10서포트 2, 8볼트 2, 너트 4', 17: 'DC모터 2, 모터볼트 2', 18: '39브라켓 2, 10서포트 4', 19: '8볼트 4, 너트 4', 20: '5볼트 4', 21: '너트 3', 22: '메인보드1 1, 건전지 케이스 1, 8볼트 4', 23: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 2, 3: 1, 4: 3, 5: 1, 6: 1, 7: 4, 8: 1, 9: 5, 10: 1, 11: 6, 12: 7, 13: 8, 14: 7, 15: 6, 16: 9, 17: 9, 18: 10, 19: 9, 20: 6, 21: 1, 22: 1, 23: 1}
_HIST = {2: '새 묶음은 창고 2에서 시작', 3: '창고 2 묶음을 불러와 창고 1 묶음과 합침', 4: '새 묶음은 창고 3에서 시작', 5: '창고 3 묶음을 불러와 창고 1 묶음과 합침', 7: '새 묶음은 창고 4에서 시작', 8: '창고 4 묶음을 불러와 창고 1 묶음과 합침', 9: '새 묶음은 창고 5에서 시작', 10: '창고 5 묶음을 불러와 창고 1 묶음과 합침', 11: '새 묶음은 창고 6에서 시작', 12: '새 묶음은 창고 7에서 시작', 13: '새 묶음은 창고 8에서 시작', 14: '창고 8 묶음을 불러와 창고 7 묶음과 합침', 15: '창고 7 묶음을 불러와 창고 6 묶음과 합침', 16: '새 묶음은 창고 9에서 시작', 18: '새 묶음은 창고 10에서 시작', 19: '창고 10 묶음을 불러와 창고 9 묶음과 합침', 20: '창고 9 묶음을 불러와 창고 6 묶음과 합침', 21: '창고 6 묶음을 불러와 창고 1 묶음과 합침'}
for _n in range(1, 24):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# 창고 정리(03·04): 책 그림 기준. _MERGE[k] = k번에서 (불러오는 창고, 합쳐지는 창고). 합쳐 온 번호는 showMade, 다른 창고에 남은 번호는 hideMade.
_MERGE = {3: (2, 1), 5: (3, 1), 8: (4, 1), 10: (5, 1), 14: (8, 7), 15: (7, 6), 19: (10, 9), 20: (9, 6), 21: (6, 1)}
_at = {}   # 번호 -> 지금 있는 창고
for _n in range(1, 24):
    if _n in _MERGE:
        _src, _dst = _MERGE[_n]
        _at = {_j: (_dst if _v == _src else _v) for _j, _v in _at.items()}
    _hide = {str(_j): "창고 %d" % _v for _j, _v in _at.items() if _v != _SLOT[_n]}
    _show = [_j for _j, _v in _at.items() if _v == _SLOT[_n] and _SLOT[_j] != _SLOT[_n]]
    if _hide: A.steps[_n - 1].kw["hideMade"] = _hide
    if _show: A.steps[_n - 1].kw["showMade"] = _show
    _at[_n] = _SLOT[_n]
# ── 1 ── 교재 48쪽 1번: 서보모터(육각 출력축 위·책 그림대로 왼쪽) 플랜지 구멍 3곳 밑에 30서포트 윗 암나사를 대고 위에서 5볼트 3개
#   자세 Ry(180): 출력축(로컬 +x)이 화면 왼쪽(−X). 앞(+Z)에서 본 그림. 링 = 왼쪽 뒤·앞(h4·h5) + 오른쪽 1곳.
#   오른쪽 1곳은 날개 가운데 구멍(h6 — Ry(180) 이라 로컬 −x 가 화면 오른쪽). 케이블 방향·가운데 구멍은 2027-01-01 고친 부품 기준.
s1 = A.steps[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 서보모터 날개 구멍 3곳 아래에 30서포트 3개를 대고, 위에서 5볼트 3개로 조여요. (서보모터는 먼저 메인보드 OUT 3에 연결해 영점을 잡아요.)"
sv = s1.place("서보모터", Ry(180), (0, 18.5, 0))   # 새 창고 첫 부품(높이는 floor_lift 가 바닥 위로 맞춘다)
s1.cam = (-0.06, 0.60, False, None, None, None); s1.camSrc = "fit"
for _h in ("h4", "h5", "h6"):
    _bt = s1.attach("5볼트", np.eye(3), {"p1": (sv, _h)}, joinOrder=2)
    s1.recv("30서포트", np.eye(3), {"h1": (_bt, "p1")}, dir=[0, -1, 0], against=(sv, _h), holeThick=True, joinOrder=1)

# ── 2 ── 교재 48쪽 2번(창고 2, 새 묶음): 눕힌 37프레임(열1 = −X, A줄 뒤 −Z·C줄 앞 +Z) 네 모서리 A1·A7·C1·C7 위에 10서포트(수나사 위), 밑에서 5볼트 4.
#   C4(h4) 위에서 8볼트 → 37프레임 → 17프레임 3번 구멍(긴 축 Z, 1번 뒤·7번 앞) → 모터 혼 h1(h2·육각 홈이 뒤 A줄 쪽, 3번에서 서보 축) → 너트
s2 = A.steps[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 37프레임 네 모서리 위에 10서포트를 대고 밑에서 5볼트 4개로 조여요. 37프레임 C줄 4번 구멍에 위에서 검은 8볼트를 넣고, 밑에 17프레임 3번 구멍과 모터 혼을 차례로 대고 너트로 조여요."
pl = s2.place("37프레임", np.eye(3), (0, partlib.get("모터 혼")["size"][1] + partlib.get("17프레임")["size"][1], 0))   # 새 창고 첫 부품(바닥 위로는 floor_lift_all)
s2.cam = (-0.64, 0.91, False, None, None, None); s2.camSrc = "fit"
for _h in ("h15", "h21", "h1", "h7"):   # A1 · A7 · C1 · C7
    _bt = s2.attach("5볼트", rot_x(180), {"p1": (pl, _h)}, joinOrder=2)
    s2.recv("10서포트", rot_x(180), {"h1": (_bt, "p1")}, dir=[0, 1, 0], against=(pl, _h), holeThick=True, joinOrder=1)
_b8 = s2.attach("8볼트", np.eye(3), {"p1": (pl, "h4")}, joinOrder=3)
st = s2.recv("17프레임", rot_y(-90), {"h3": (_b8, "p1")}, dir=[0, -1, 0], against=(pl, "h4"), holeThick=True, joinOrder=1)
s2.recv("모터 혼", rot_y(90) @ rot_x(180), {"h1": (_b8, "p1")}, dir=[0, -1, 0], against=(st, "h3"), holeThick=True, joinOrder=2)
s2.recv("너트", rot_x(180), {"h1": (_b8, "p1")}, joinOrder=4)

# ── 3 ── 교재 48쪽 3번: 2번 묶음(긴 축 Z, 1칸 앞·A줄 −X, 17프레임 7칸 +X)을 서보 출력축에 모터 혼 육각 홈으로 끼우고, 판 A4(h18) 위에서 8볼트 → 17프레임 1번 → 혼 h2 → 출력축
s3 = A.steps[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 2번에서 만든 묶음의 모터 혼 홈을 서보모터 출력축에 끼우고, 37프레임 A줄 4번 구멍에 검은 8볼트를 넣어 조여요."
s3.cam = (0.87, 0.83, False, None, None, None); s3.camSrc = "fit"
_horn = [q for q in s2.parts if q.n == "모터 혼"][0]
s3.move_made(Group("2번 묶음", list(s2.parts)), rot_y(90), pivot=_horn.hole("h3")["pos"].copy(), shift=tuple(float(v) for v in recv_shift(_horn, "h3", sv, "p1")), dir=[0, 1, 0], group="2번 묶음", marks="auto", recv=(_horn,))
s3.attach("8볼트", np.eye(3), {"p1": (pl, "h18")}, joinOrder=2)

# ── 4 ── 교재 49쪽 4번(창고 3, 새 묶음): 315프레임(1칸 앞 +Z·A줄 −X, 3번과 같은 방향) 네 모서리 A1·C1·A15·C15 밑에 20서포트(수나사 위), 위에서 너트 4
s4 = A.steps[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 315프레임 네 모서리 밑에서 20서포트의 나사를 끼우고, 위에서 너트 4개로 조여요."
s4.cam = (0.89, 0.83, False, None, None, None); s4.camSrc = "fit"
pl4 = s4.place("315프레임", rot_y(90), (0, partlib.get("20서포트")["holes"][0]["len"] + partlib.get("315프레임")["size"][1] / 2, 0))   # 새 창고 첫 부품(서포트 길이만큼 위)
for _h in ("h31", "h1", "h45", "h15"):   # A1 · C1 · A15 · C15
    _sp = s4.attach("20서포트", rot_x(180), {"p1": (pl4, _h)}, joinOrder=1)
    s4.place_rest("너트", np.eye(3), "h1", pl4, _h, [0, 1, 0], recv=True, via=(_sp, "p1"), dir=[0, 1, 0], joinOrder=2)

# ── 5 ── 교재 49쪽 5번: 4번 315프레임 묶음을 위에서 내려 A5·C5·A11·C11 구멍으로 3번 묶음의 10서포트 수나사 4개를 끼우고, 위에서 너트 4
s5 = A.steps[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 4번 묶음의 315프레임 A·C줄 5번, 11번 구멍을 아래 묶음의 10서포트 나사에 끼우고, 위에서 너트 4개로 조여요."
_sup = [q for q in s2.parts if q.n == "10서포트"]
def _under(h):   # 315프레임 구멍 h 밑의 10서포트(옆 위치가 가장 가까운 것)
    return min(_sup, key=lambda q: float(np.hypot(*(q.world("peg", q.conn["pegs"][0])["pos"] - pl4.hole(h)["pos"])[[0, 2]])))
_a5 = [q for q in _sup if q.world("peg", q.conn["pegs"][0])["pos"][2] > 0]; _a5 = min(_a5, key=lambda q: q.p[0])   # 앞(+Z)·A줄(−X)
s5.move_made(Group("4번 묶음", list(s4.parts)), np.eye(3), shift=tuple(float(v) for v in recv_shift(pl4, "h35", _a5, "p1")), dir=[0, 1, 0], group="4번 묶음", marks="auto", recv=(pl4,))
for _h in ("h35", "h5", "h41", "h11"):   # A5 · C5 · A11 · C11
    s5.place_rest("너트", np.eye(3), "h1", pl4, _h, [0, 1, 0], recv=True, via=(_under(_h), "p1"), dir=[0, 1, 0], joinOrder=2)

# ── 6 ── 교재 49쪽 6번: 5번까지 묶음을 뒤집고(옛 +X 가 앞 +Z, 315프레임 1번이 오른쪽 +X) 20서포트 4개 끝에 323프레임 2개를 얹어 5볼트 4(A줄 11·13)
s6 = A.steps[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 묶음을 뒤집어 20서포트가 위로 오게 해요. 양쪽 20서포트 위에 323프레임을 하나씩 얹고, A줄 11번, 13번 구멍에 흰 5볼트 4개로 조여요."
_FLIP = np.array([[0.0, 0, 1], [0, -1, 0], [1, 0, 0]])
_g5 = Group("5번 묶음", [q for s in (s1, s2, s3, s4, s5) for q in s.parts])
_pv = _g5.center()
_low = Group("뒤집은 자세", [Part(q.n, _FLIP @ q.R, _FLIP @ (q.p - _pv) + _pv, s6) for q in _g5.parts]).lowest()   # 뒤집은 뒤 가장 낮은 곳(높이 재기용 임시 부품)
s6.move_made(_g5, _FLIP, pivot=_pv, shift=(0, -float(_low), 0), dir=[0, 1, 0], hover=0.01, group="5번 묶음 뒤집기", noGuide=True)   # 바닥에 내려놓는다
_sp20 = [q for q in s4.parts if q.n == "20서포트"]
_cx = float(np.mean([q.p[0] for q in _sp20]))
for _side, _ry in ((1, 90), (-1, -90)):   # 오른쪽(+X) · 왼쪽(−X)
    _two = sorted([q for q in _sp20 if (q.p[0] - _cx) * _side > 0], key=lambda q: -q.p[2] * _side)   # A줄 11번 = 오른쪽은 앞(+Z), 왼쪽은 뒤(−Z)
    _f = s6.place_rest("323프레임", rot_y(_ry), "h57", _two[0], "h1", [0, 1, 0], dir=[0, 1, 0], joinOrder=2)
    for _h in ("h57", "h59"):   # A11 · A13
        s6.attach("5볼트", np.eye(3), {"p1": (_f, _h)}, joinOrder=3)
s5.cam = (1.02, 0.73, False, None, None, None); s5.camSrc = "fit"
s6.cam = (0.30, 0.75, False, None, None, None); s6.camSrc = "fit"

# ── 7 ── 교재 50쪽 7번(창고 4, 새 묶음): 115프레임 1·15번 구멍 밑에 40서포트 윗 암나사를 대고(수나사 아래) 위에서 흰 5볼트 2개
s7 = A.steps[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 115프레임 1번, 15번 구멍 밑에 40서포트를 대고, 위에서 흰 5볼트 2개로 조여요."
pl7 = s7.place("115프레임", np.eye(3), (0, partlib.get("40서포트")["size"][1] + partlib.get("115프레임")["size"][1] / 2, 0))   # 새 창고 첫 부품(서포트 길이만큼 위)
for _h in ("h1", "h15"):
    _bt = s7.attach("5볼트", np.eye(3), {"p1": (pl7, _h)}, joinOrder=2)
    s7.recv("40서포트", np.eye(3), {"h1": (_bt, "p1")}, dir=[0, -1, 0], against=(pl7, _h), holeThick=True, joinOrder=1)

# ── 8 ── 교재 50쪽 8번: 7번 묶음을 뒤집어(115프레임 아래, 수나사 위) 323프레임 2개의 A줄 끝 구멍(뒤 −Z 끝) 밑에 끼우고 위에서 너트 2
s8 = A.steps[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 7번 묶음을 뒤집어 40서포트 나사를 양쪽 323프레임 끝 구멍(A줄)에 밑에서 끼우고, 위에서 너트 2개로 조여요."
_fr, _fl = sorted([q for q in s6.parts if q.n == "323프레임"], key=lambda q: -q.p[0])   # 오른쪽(+X) · 왼쪽(−X)
_sl, _sr = sorted([q for q in s7.parts if q.n == "40서포트"], key=lambda q: q.p[0])   # 왼쪽 · 오른쪽
_g7 = Group("7번 묶음", list(s7.parts)); _pv7 = _g7.center(); _F = rot_x(180)
_tmp = Part("40서포트", _F @ _sr.R, _F @ (_sr.p - _pv7) + _pv7, s8)   # 뒤집은 뒤 오른쪽 서포트(이동량 재기용)
s8.move_made(_g7, _F, pivot=_pv7, shift=tuple(float(v) for v in -recv_shift(_fr, "h69", _tmp, "p1")), dir=[0, -1, 0], group="7번 묶음", marks="auto")
for _f, _h, _sp in ((_fr, "h69", _sr), (_fl, "h47", _sl)):   # 오른쪽 23번(A줄) · 왼쪽 1번(A줄)
    s8.place_rest("너트", np.eye(3), "h1", _f, _h, [0, 1, 0], recv=True, via=(_sp, "p1"), dir=[0, 1, 0], joinOrder=2)
s7.cam = (0.0, 0.64, False, None, None, None); s7.camSrc = "fit"
s8.cam = (-2.73, 0.75, False, None, None, None); s8.camSrc = "fit"

# ── 9 ── 교재 50쪽 9번(창고 5, 새 묶음): 눕힌 중간바퀴 2개(축 세로, 살 면 위)에 밑에서 32볼트(머리 아래), 바퀴 위에 20서포트(수나사 위)
#   두 바퀴 간격 = 10번에서 끼울 323프레임 두 구멍의 간격(왼쪽 h23 · 오른쪽 h1)
s9 = A.steps[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 중간바퀴 2개를 눕혀 놓고, 바퀴 가운데 위에 20서포트를 대고 밑에서 32볼트를 넣어 조여요."
_gap = float(_fr.hole("h1")["pos"][0] - _fl.hole("h23")["pos"][0])
_wl = s9.place("중간바퀴", np.eye(3), (0, 0, 0))   # 새 창고 첫 부품(바닥 위로는 floor_lift_all)
_wr = s9.place_next("중간바퀴", np.eye(3), "h1", _wl, "h1", (_gap, 0, 0))
_ax = []
for _w in (_wl, _wr):
    _bt = s9.attach("32볼트", rot_x(180), {"p1": (_w, "h1")}, joinOrder=2)
    _ax.append((_bt, s9.recv("20서포트", rot_x(180), {"h1": (_bt, "p1")}, dir=[0, 1, 0], against=(_w, "h1"), holeThick=True, joinOrder=1)))
s9.cam = (0.0, 1.05, False, None, None, None); s9.camSrc = "eye"

# ── 10 ── 교재 51쪽 10번: 바퀴 묶음 2개의 20서포트 수나사를 323프레임 앞(+Z) 끝 바깥 줄 구멍(왼쪽 h23 · 오른쪽 h1) 밑에 끼우고 위에서 너트 2
s10 = A.steps[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 바퀴 묶음의 20서포트 나사를 323프레임 40서포트 반대쪽 끝 바깥 줄 구멍에 밑에서 끼우고, 위에서 너트 2개로 조여요."
for _f, _h, _w, (_bt, _sp), _nm in ((_fl, "h23", _wl, _ax[0], "왼쪽 바퀴 묶음"), (_fr, "h1", _wr, _ax[1], "오른쪽 바퀴 묶음")):
    s10.move_made(Group(_nm, [_w, _bt, _sp]), np.eye(3), shift=tuple(float(v) for v in -recv_shift(_f, _h, _sp, "p1")), dir=[0, -1, 0], group=_nm, marks="auto")
    s10.place_rest("너트", np.eye(3), "h1", _f, _h, [0, 1, 0], recv=True, via=(_sp, "p1"), dir=[0, 1, 0], joinOrder=2)
s10.cam = (-0.12, 0.86, False, [(-70, 20, -55), (70, 60, -55), (-70, -30, 125), (70, -30, 125)], None, None); s10.camSrc = "fit"

# ── 11 ── 교재 51쪽 11번(창고 6, 새 묶음): 메인프레임(A줄 뒤 −Z·열 1 왼쪽 −X) A2·A8·H2·H8 위에 20서포트 4(수나사 아래), 밑에서 너트 4
s11 = A.steps[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 메인프레임 A줄과 H줄의 2번, 8번 구멍에 20서포트의 나사를 위에서 끼우고, 밑에서 너트 4개로 조여요."
s11.cam = (-0.02, 0.70, False, None, None, None); s11.camSrc = "fit"
pl11 = s11.place("메인프레임", np.eye(3), (0, partlib.get("너트")["size"][1] + partlib.get("메인프레임")["size"][1] / 2, 0))   # 새 창고 첫 부품(너트 두께만큼 위)
for _h in ("h106", "h113", "h2", "h9"):   # A2 · A8 · H2 · H8 (뒤 −Z = A, 왼쪽 −X = 1)
    _sp = s11.attach("20서포트", np.eye(3), {"p1": (pl11, _h)}, joinOrder=1)
    s11.place_rest("너트", rot_x(180), "h1", pl11, _h, [0, -1, 0], recv=True, via=(_sp, "p1"), dir=[0, -1, 0], joinOrder=2)

# ── 12 ── 교재 51쪽 12번(창고 7, 새 묶음 2벌 — 책에 위·아래로 둘 다 그려져 있음): 315프레임(A줄 뒤 −Z) 위아래에 111프레임(A줄, 111 의 2·11번 = 315 의 1·10번)과
#   17프레임(C줄, 17 의 2·7번 = 315 의 1·6번)을 대고 위에서 8볼트 4, 밑에서 너트 4
s12 = A.steps[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 315프레임 A줄 위아래에 111프레임, C줄 위아래에 17프레임을 대고, 한 벌마다 위에서 구멍 4곳에 8볼트를 넣고 밑에서 너트로 조여요. 똑같이 2개를 만들어요(8볼트 8개, 너트 8개)."
s12.cam = (-0.05, 0.77, False, None, None, None); s12.camSrc = "fit"
_y12 = partlib.get("너트")["size"][1] + partlib.get("111프레임")["size"][1] + partlib.get("315프레임")["size"][1] / 2
_p12 = [s12.place("315프레임", np.eye(3), (0, _y12, 0))]   # 뒤(책 위쪽) 벌 — 새 창고 첫 부품
_p12.append(s12.place_next("315프레임", np.eye(3), "h1", _p12[0], "h1", (0, 0, 4 * partlib.get("315프레임")["size"][2])))   # 앞(책 아래쪽) 벌
for _pl in _p12:
    for _n, _pairs in (("111프레임", (("h2", "h31"), ("h11", "h40"))), ("17프레임", (("h2", "h1"), ("h7", "h6")))):   # A1·A10 / C1·C6
        _up = s12.place_rest(_n, np.eye(3), _pairs[0][0], _pl, _pairs[0][1], [0, 1, 0], dir=[0, 1, 0], joinOrder=1)
        _bts = [s12.attach("8볼트", np.eye(3), {"p1": (_up, _a)}, joinOrder=3) for _a, _ in _pairs]
        s12.recv(_n, np.eye(3), {_pairs[0][0]: (_bts[0], "p1")}, dir=[0, -1, 0], against=(_pl, _pairs[0][1]), holeThick=True, joinOrder=2)
        for _bt in _bts:
            s12.recv("너트", rot_x(180), {"h1": (_bt, "p1")}, joinOrder=4)

# ── 13 ── 교재 52쪽 13번(창고 8, 새 묶음 2벌): 22브라켓(세운 날개 뒤 −Z·바닥 날개 앞 +Z) 바닥 날개 구멍 2곳 밑에서 30서포트 수나사를 끼운다(구멍에 나사산 — 너트 없음)
s13 = A.steps[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 22브라켓의 바닥 날개 구멍 2곳에 30서포트의 나사를 밑에서 끼워 돌려 조여요(너트 없음). 똑같이 2개를 만들어요."
s13.cam = (-0.90, 0.83, False, None, None, None); s13.camSrc = "fit"
_R13 = rot_y(90)
_bk = [s13.place("22브라켓", _R13, (0, partlib.get("30서포트")["holes"][0]["len"] + partlib.get("22브라켓")["size"][1] / 2, 0))]   # 왼쪽 벌 — 새 창고 첫 부품(서포트 길이만큼 위)
_bk.append(s13.place_next("22브라켓", _R13, "h1", _bk[0], "h1", (14, 0, 18)))   # 오른쪽 벌(13번 그림 시점에서 화면 옆자리 — 카메라 맞춤으로 읽은 간격, 결합 아님)
_sp30 = [[s13.attach("30서포트", rot_x(180), {"p1": (_b, _h)}, joinOrder=1) for _h in ("h1", "h2")] for _b in _bk]

# ── 14 ── 교재 52쪽 14번: 12번 판 2벌을 세우고(A줄 아래·너트 면이 앞 +Z, 책에 이동 화살표 없음) 13번 묶음을 뒤집어(서포트 위·세운 날개 아래) 315프레임 15번 A·C 구멍 바깥 면에 대고 5볼트 4
#   뒤 벌은 브라켓이 뒤(−Z)·볼트 머리 앞, 앞 벌은 브라켓이 앞(+Z)·볼트 머리 뒤(거울) — 14번 오른쪽 그림: 뒤 벌은 볼트 머리 2개가 보이고 앞 벌은 브라켓 면에 볼트 끝이 보인다
s14 = A.steps[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 12번에서 만든 2개를 세우고, 13번 묶음을 뒤집어 315프레임 오른쪽 끝 A·C줄 15번 구멍 바깥쪽에 대요. 안쪽에서 흰 5볼트 4개로 조여요(2개가 서로 마주 보게)."
s14.cam = (-0.55, 1.03, False, None, None, None); s14.camSrc = "fit"
_mid = float((_p12[0].p[2] + _p12[1].p[2]) / 2)
_Rb = [rot_x(180) @ _R13, rot_z(180) @ _R13]   # 뒤 벌 · 앞 벌 브라켓 자세
_h3 = {c["id"]: np.array(c["pos"], float) for c in _bk[0].conn["holes"]}
# 두 판은 12번 간격 그대로 세운다(14번 책 그림도 벌려 그림 — 15번 간격(17)으로 모으면 앞 벌 볼트가 뒤 판 구멍을 지나 떠 보인다). 15번에서 메인프레임 끝 구멍 2쌍에 맞춰 모은다
_side = [[q for q in s12.parts if (q.p[2] < _mid) == (_k == 0)] for _k in (0, 1)]
for _k in (0, 1):
    _pb = _p12[_k]; _pv = _pb.p.copy()
    _to = np.array([_pv[0], partlib.get("315프레임")["size"][2] / 2, _pv[2]])
    s14.move_made(Group(("뒤", "앞")[_k] + " 판 묶음 세우기", _side[_k]), rot_x(-90), pivot=_pv, shift=tuple(float(v) for v in _to - _pv), dir=[0, 1, 0], hover=0.01, group=("뒤", "앞")[_k] + " 판 묶음 세우기", noGuide=True)
for _k, _sg in enumerate((-1, 1)):
    _pb = _p12[_k]; _n3 = np.array([0.0, 0, _sg]); _b = _bk[_k]
    for _h in ("h15", "h45"):   # C15(위) · A15(아래) — 볼트 머리는 브라켓 반대쪽 판 면
        s14.attach("5볼트", rot_x(-90 * _sg), {"p1": (_pb, _h)}, joinOrder=2)
    _P = _pb.hole("h15")["pos"] + _n3 * (_pb.hole("h15")["len"] / 2 + _b.hole("h3")["len"] / 2) - _Rb[_k] @ _h3["h3"]
    _nm = ("뒤", "앞")[_k] + " 브라켓 묶음"
    s14.move_made(Group(_nm, [_b] + _sp30[_k]), _Rb[_k] @ _R13.T, pivot=_b.p.copy(), shift=tuple(float(v) for v in _P - _b.p), dir=[0, 0, _sg], group=_nm, marks="auto", recv=(_b,))

# ── 15 ── 교재 52쪽 15번: 11번 메인프레임 묶음을 뒤집어(20서포트 아래·너트 위·검은 면 위, 책에 뒤집기 배지·이동 화살표 없음) 14번 판 2벌의 30서포트 윗 암나사 4곳을 1번 열(왼쪽 끝) B·C·F·G 구멍 밑에 대고 위에서 흰 5볼트 4
#   두 판 간격은 14번의 72 → 17 (30서포트 z = ±15·±25 = 메인프레임 구멍 줄). 높이는 30서포트 윗면에 메인프레임 밑면이 닿게
s15 = A.steps[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 11번 묶음을 뒤집어 20서포트가 아래로 가게 해요. 14번에서 만든 2개를 모아 30서포트 4개를 메인프레임 왼쪽 끝 구멍 4곳 밑에 대고, 위에서 흰 5볼트 4개로 조여요(체결 모양 주의)."
_sp_h = _sp30[0][0].hole("h1")
_topy = float(_sp_h["pos"][1] + _sp_h["len"] / 2)   # 30서포트 윗면
_my = _topy + partlib.get("메인프레임")["size"][1] / 2
s15.move_made(Group("11번 메인프레임 묶음", list(s11.parts)), rot_x(180), pivot=pl11.p.copy(), shift=(0, _my - float(pl11.p[1]), 0), dir=[0, 1, 0], hover=0.01, group="메인프레임 뒤집기", noGuide=True)
def _mfhole(x, z):   # 뒤집힌 메인프레임에서 세계 (x, z) 에 가장 가까운 구멍 id
    return min(pl11.conn["holes"], key=lambda c: float(np.hypot(pl11.hole(c["id"])["pos"][0] - x, pl11.hole(c["id"])["pos"][2] - z)))["id"]
_mx = float(min(pl11.hole(c["id"])["pos"][0] for c in pl11.conn["holes"]))   # 왼쪽 끝 열
_h15 = [[_mfhole(_mx, -25), _mfhole(_mx, -15)], [_mfhole(_mx, 15), _mfhole(_mx, 25)]]   # 뒤 벌(B·C) · 앞 벌(F·G)
for _k in (0, 1):
    for _h in _h15[_k]:
        s15.attach("5볼트", np.eye(3), {"p1": (pl11, _h)}, hostPose=True, joinOrder=3)
for _k in (0, 1):
    _near = _sp30[_k][0].hole("h1")["pos"]; _tz = pl11.hole(_h15[_k][1 if _k == 0 else 0])["pos"]
    _nm = ("뒤", "앞")[_k] + " 판 묶음"
    s15.move_made(Group(_nm, _side[_k] + [_bk[_k]] + _sp30[_k] + s14.parts[2 * _k:2 * _k + 2]), np.eye(3), shift=(float(_tz[0] - _near[0]), 0, float(_tz[2] - _near[2])), dir=[0, -1, 0], hover=30, group=_nm, marks="auto", recv=tuple(_sp30[_k]))

# ── 16 ── 교재 53쪽 16번(창고 9, 새 묶음 — 16~19번 2개 만들기, 여기서는 한 벌): 23브라켓 세운 날개(2구, 뒤)의 아래 구멍 h1 뒤에 모터 혼 h1, 앞에서 8볼트 + 뒤 너트
#   바닥 날개(3구, 앞으로 뻗음) 가운데 h4 밑에 10서포트 수나사, 위에서 너트
s16 = A.steps[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 23브라켓 세운 날개 아래 구멍 뒤에 모터 혼을 대고, 앞에서 검은 8볼트를 넣어 뒤에서 너트로 조여요. 바닥 날개 가운데 구멍 밑에 10서포트 나사를 끼우고 위에서 너트로 조여요."
br16 = s16.place("23브라켓", np.array([[0.0, 0, -1], [-1, 0, 0], [0, 1, 0]]), (0, 20, 0))   # 새 창고 첫 부품: 2구 날개 뒤(−Z)에 세움·3구 날개 바닥에서 앞(+Z)
_b16 = s16.attach("8볼트", rot_x(90), {"p1": (br16, "h1")}, joinOrder=2)
s16.recv("모터 혼", np.array([[0.0, 0, -1], [1, 0, 0], [0, -1, 0]]), {"h1": (_b16, "p1")}, dir=[0, 0, -1], against=(br16, "h1"), holeThick=True, joinOrder=1)   # 축 쪽이 위, 턱 쪽이 브라켓
s16.recv("너트", rot_x(-90), {"h1": (_b16, "p1")}, joinOrder=3)
_s16 = s16.attach("10서포트", rot_x(180), {"p1": (br16, "h4")}, joinOrder=1)
s16.place_rest("너트", np.eye(3), "h1", br16, "h4", [0, 1, 0], recv=True, via=(_s16, "p1"), dir=[0, 1, 0], holeFace=True, joinOrder=2)

s15.cam = (-0.80, 0.91, False, None, None, None); s15.camSrc = "fit"
s16.cam = (-0.90, 1.05, False, None, None, None); s16.camSrc = "eye"

# ── 17 ── 교재 53쪽 17번(창고 9): DC모터(육각 축 위, 긴 축 X — 축·선 쪽이 +X) 위에 16번 묶음을 눕혀(2구 날개 = 바닥 수평·8볼트 머리 위, 3구 날개 = 뒤 −Z 에 세움·너트 앞) 모터 혼 육각 홈을 축에 끼우고,
#   모터볼트를 23브라켓 남은 구멍 h2 → 모터 혼 h2 → 축 가운데 나사 구멍에 위에서 조임
s17 = A.steps[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 16번에서 만든 것을 눕혀 모터 혼의 육각 홈을 DC모터 축에 끼우고, 위에서 모터볼트로 조여요."
s17.cam = (-0.63, 0.66, False, None, None, None); s17.camSrc = "fit"
_horn = [q for q in s16.parts if q.n == "모터 혼"][0]
_R17 = np.array([[-1.0, 0, 0], [0, 0, 1], [0, 1, 0]])   # 16번 자세 → 눕힘(뒤 −Z 세운 날개·앞 +Z 수평 날개)
s17.move_made(Group("16번 브라켓 묶음", list(s16.parts)), _R17, pivot=br16.p.copy(), dir=[0, 1, 0], group="16번 브라켓 묶음", marks="auto", recv=(_horn,))
m17 = s17.attach("DC모터", np.eye(3), {"p1": (_horn, "h3")}, hostPose=True, joinOrder=1)   # 자리는 결합에서 계산(작업대의 받침 부품 — 모터는 움직이지 않는다)
for _k in ("recv", "dir", "marks", "hover"): m17.extra.pop(_k, None)
m17.extra["noGuide"] = True
s17.attach("모터볼트", np.eye(3), {"p1": (br16, "h2")}, hostPose=True, joinOrder=3)

# ── 18 ── 교재 53쪽 18번(창고 10, 새 묶음 — 한 벌): 39브라켓(3×3 구멍 날개 바닥·3구 날개 뒤 −Z 에 세움) 세운 날개 양끝 구멍에 10서포트를 뒤에서 대고 수나사를 앞(+Z)으로
s18 = A.steps[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] 39브라켓 세운 날개의 양끝 구멍에 10서포트 2개의 나사를 뒤에서 끼워 조여요(가운데 구멍은 비워요)."
s18.cam = (0.0, 0.74, False, None, None, None); s18.camSrc = "fit"
bk18 = s18.place("39브라켓", rot_y(90), (0, partlib.get("39브라켓")["size"][1] / 2, 0))   # 새 창고 첫 부품(바닥에 날개)
_sp18 = [s18.attach("10서포트", rot_x(-90), {"p1": (bk18, _h)}, joinOrder=1) for _h in ("h10", "h12")]

# ── 19 ── 교재 54쪽 19번(창고 9): 18번 39브라켓 묶음을 눕힌 채 돌려(세운 날개 = 바깥 −X·수나사 +X) 3×3 날개를 DC모터 −X 귀(축에서 먼 쪽) 밑에 넣고,
#   위에서 8볼트 2 → 모터 귀 h2·h3 → 39브라켓 h9·h7(세운 날개에서 먼 줄의 양끝) → 밑에서 너트 2. 16~19번 둘째 벌은 copy_to_slot 으로 책처럼 앞(+Z)에 나란히(19번부터 보임)
s19 = A.steps[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 18번에서 만든 브라켓의 3×3 날개를 DC모터 날개 밑에 넣고, 위에서 검은 8볼트를 두 구멍에 넣어 밑에서 너트로 조여요. 16번부터 19번까지 똑같이 2개를 만들어요."
s19.cam = (-0.67, 0.99, False, None, None, None); s19.camSrc = "fit"
_bts19 = [s19.attach("8볼트", np.eye(3), {"p1": (m17, _h)}, joinOrder=2) for _h in ("h3", "h2")]
_R19 = rot_y(90) @ bk18.R
_local = {c["id"]: np.array(c["pos"], float) for c in bk18.conn["holes"]}
_P19 = m17.hole("h3")["pos"] - np.array([0.0, (m17.hole("h3")["len"] + bk18.hole("h7")["len"]) / 2, 0]) - _R19 @ _local["h7"]   # h7 이 모터 h3 바로 밑(날개 윗면이 귀 밑면)
s19.move_made(Group("18번 39브라켓 묶음", [bk18] + _sp18), rot_y(90), pivot=bk18.p.copy(), shift=tuple(float(v) for v in _P19 - bk18.p), dir=[0, -1, 0], hover=float(partlib.get("39브라켓")["size"][1] + m17.hole("h3")["len"]), group="18번 39브라켓 묶음", marks="auto", recv=(bk18,))   # 책: 날개가 귀 바로 아래(약 한 브라켓 높이)에서 올라온다
for _bt, _h in zip(_bts19, ("h7", "h9")):
    s19.place_rest("너트", rot_x(180), "h1", bk18, _h, [0, -1, 0], recv=True, via=(_bt, "p1"), dir=[0, -1, 0], holeFace=True, joinOrder=3)
_one = [q for s in (s16, s17, s18, s19) for q in s.parts]   # 16~19번 첫 벌
_sh19 = np.array([0.0, 0.0, 55.0])   # 둘째 벌 자리(책 19번 오른쪽 그림: 앞쪽에 나란히 — 눈으로 읽은 간격, 결합 아님)
_copy19 = s19.copy_to_slot(Group("16~19번 첫 벌", _one), 9, "DC모터 둘째 벌", until=19, shift=tuple(float(v) for v in _sh19))
for _c, _o in zip(_copy19.parts, _one): _c.p, _c.R = _o.p + _sh19, _o.R.copy()   # copy_to_slot 은 옮기기 전 자세(_base)를 복사한다 → 합친 자세로
s19.kw["bookMark"] = {"type": "twice", "label": "16~19번까지 2개 만들기"}

# ── 20 ── 교재 54쪽 20번(창고 6): 19번 두 모터 묶음을 세워(10서포트 위·선 아래·모터 축은 서로 마주 봄) 메인프레임 +X 끝(총열 반대쪽) 1번 반대 두 열(x 45·55)의 A·H 줄 밑에 대고 위에서 5볼트 4
#   첫 벌 = 왼쪽(+Z, motor_l), 둘째 벌 = 오른쪽(−Z). 두 23브라켓 날개는 책 20·21·23 처럼 축에서 +X 로(왼쪽 벌은 16~19번 자세에서 축을 반 바퀴 돌린 것)
s20 = A.steps[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] 19번에서 만든 모터 2개를 10서포트가 위로 가게 세워, 모터 축이 서로 마주 보게 메인프레임 끝 구멍 4곳 밑에 대고 위에서 흰 5볼트 4개로 조여요."
s20.cam = (1.01, 0.69, False, None, None, None); s20.camSrc = "fit"
_h20 = [[_mfhole(45, 35), _mfhole(55, 35)], [_mfhole(55, -35), _mfhole(45, -35)]]   # 왼쪽 벌 · 오른쪽 벌(각 벌의 낮은 z 서포트부터)
_R20 = np.array([[0.0, 0, 1], [-1, 0, 0], [0, -1, 0]])   # 왼쪽: 10서포트(−X) → 위, 모터 축(+Y) → −Z(가운데), 선(+X) → 아래
for _k, (_grp, _nm, _Rm, _spin) in enumerate(((_one, "왼쪽 모터 묶음", _R20, rot_y(180)), (_copy19.parts, "오른쪽 모터 묶음", rot_y(180) @ _R20, np.eye(3)))):
    for _h in _h20[_k]:
        s20.attach("5볼트", np.eye(3), {"p1": (pl11, _h)}, hostPose=True, joinOrder=3)
    _nb = len(s16.parts); _brk = _grp[:_nb] + [_grp[_nb + 1]]   # 16번 브라켓 묶음 + 모터볼트(축과 함께 돈다)
    _sps = [q for q in _grp[_nb + 2:] if q.n == "10서포트"]
    _sp = min(_sps, key=lambda q: float(q.p[2]))
    _c = _grp[_nb + 1].p.copy()   # 모터 축(모터볼트) 자리
    _tip = _sp.hole("h1")["pos"]; _out = _tip - _sp.p; _tip = _tip + _out / np.linalg.norm(_out) * _sp.hole("h1")["len"] / 2   # 서포트 암나사 끝면
    _hp = pl11.hole(_h20[_k][0])
    _sh = np.array([_hp["pos"][0], float(pl11.p[1]) - partlib.get("메인프레임")["size"][1] / 2, _hp["pos"][2]]) - _Rm @ _tip
    _kw = dict(dir=[0, -1, 0], hover=float(partlib.get("39브라켓")["size"][1] + partlib.get("10서포트")["size"][1]), group=_nm)
    s20.move_made(Group(_nm, [q for q in _grp if q not in _brk]), _Rm, pivot=np.zeros(3), shift=tuple(float(v) for v in _sh), marks="auto", recv=tuple(_sps), **_kw)
    s20.move_made(Group(_nm, _brk), _Rm @ _spin, pivot=np.zeros(3), shift=tuple(float(v) for v in _sh + _Rm @ (_c - _spin @ _c)), marks="auto", recv=tuple(q for q in _brk if q.n == "모터 혼"), **_kw)

# ── 21 ── 교재 55쪽 21번(창고 1): 2~10번 아래 묶음을 돌려(바퀴 = 모터 쪽 +X, 서보선 = 총열 쪽 −X) 두고, 20번 묶음을 뒤집어(모터 위) 위에서 내려
#   서보모터 30서포트 3개의 수나사(분홍 링: x −15 의 z ±5 두 곳 + x 35 한 곳 — 1번에서 플랜지 3곳에만 서포트)를 메인프레임 구멍에 끼우고 너트 3
s21 = A.steps[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 21] 20번에서 만든 것을 뒤집어 모터가 위로 가게 하고, 서보모터 위 30서포트의 나사 3개에 메인프레임 구멍을 끼운 뒤 위에서 너트 3개로 조여요."
s21.cam = (-0.46, 0.89, False, None, None, None); s21.camSrc = "fit"
_low21 = [q for s in A.steps[:10] for q in s.parts]
_up21 = [q for s in A.steps[10:20] for q in s.parts]
_sp1 = [q for q in s1.parts if q.n == "30서포트"]
_Y = rot_y(90)
def _mf21(R, pv, x, z):   # 돌린 메인프레임에서 세계 (x, z) 에 가장 가까운 구멍 id
    def w(c): return R @ (pl11.hole(c["id"])["pos"] - pv) + pv
    return min(pl11.conn["holes"], key=lambda c: float(np.hypot(w(c)[0] - x, w(c)[2] - z)))["id"]
def _tip(q, R, pv, sh):   # 아래 묶음을 돌리고 옮긴 뒤 30서포트 수나사 자리
    return R @ (q.peg("p1")["pos"] - pv) + pv + sh
_pvl = sv.p.copy()
_third = max(_sp1, key=lambda q: float(q.p[2]))   # 혼자 있는 쪽(돌리기 전 +Z)
_t = _tip(_third, _Y, _pvl, np.zeros(3))
_F = rot_x(180); _pvu = pl11.p.copy()
_h3 = _mf21(_F, _pvu, 35, 0)   # 책 분홍 링: 혼자 있는 나사 = 뒤집은 메인프레임 (35, 0) 구멍(앞의 두 곳은 x −15, z ±5)
_to = _F @ (pl11.hole(_h3)["pos"] - _pvu) + _pvu
_shl = np.array([_to[0] - _t[0], 0.0, _to[2] - _t[2]])
s21.move_made(Group("2~10번 아래 묶음", _low21), _Y, pivot=_pvl, shift=tuple(float(v) for v in _shl), dir=[0, 1, 0], hover=0.01, group="2~10번 아래 묶음 돌리기", noGuide=True)
_tmf = Part("메인프레임", _F @ pl11.R, _pvu, s21)
_shu = recv_shift(_tmf, _h3, _third, "p1")   # 뒤집은 메인프레임의 그 구멍이 나사를 받는 이동량
s21.move_made(Group("20번 메인프레임 묶음", _up21), _F, pivot=_pvu, shift=tuple(float(v) for v in _shu), dir=[0, 1, 0], group="20번 메인프레임 묶음", marks="auto", recv=(pl11,))
for _sp in _sp1:
    _tp = _sp.peg("p1")["pos"]
    _h = min(pl11.conn["holes"], key=lambda c: float(np.hypot(*(pl11.hole(c["id"])["pos"] - _tp)[[0, 2]])))["id"]
    s21.place_rest("너트", np.eye(3), "h1", pl11, _h, [0, 1, 0], recv=True, via=(_sp, "p1"), dir=[0, 1, 0], holeFace=True, joinOrder=2)

# ── 22 ── 교재 55쪽 22번(창고 1): 메인프레임 20서포트 4개 위에 건전지 케이스(날개가 위 — 몸통이 서포트 사이로 내려감), 그 날개 위에 메인보드1 날개를 겹치고 8볼트 4개로 네 모서리(분홍 링)를 서포트 암나사에 조임
#   노란 버튼 = +X(모터·바퀴 쪽), 핀 단자 = -X(총열 쪽). 리모컨 모드 5 = 모드칸 1·4번 불
s22 = A.steps[21]; s22.kw.pop("noPart", None)
s22.note = "[교재 22] 서포트 4개 위에 건전지 케이스를 올리고 그 위에 메인보드를 겹친 뒤, 검은 8볼트 4개를 네 모서리에 넣어 서포트에 조여요. 노란 버튼이 모터 쪽이에요."
s22.cam = (-0.60, 0.61, False, None, None, None); s22.camSrc = "fit"
_sp22 = {(int(np.sign(q.p[0] + 15)), int(np.sign(q.p[2]))): q for q in s11.parts if q.n == "20서포트"}   # 서포트 4개(x -45·15, z ±35)
_top = lambda q: q.hole("h1")["pos"] + np.array([0.0, q.hole("h1")["len"] / 2, 0])   # 서포트 윗 암나사 끝면
_Rm22 = rot_y(90)   # 버튼(로컬 +z) → +X
_Rc22 = _Rm22 @ rot_z(180)   # 건전지 케이스: 날개가 위, 전원 잭 면은 메인보드와 같은 +X
_blen = partlib.get("건전지 케이스")["holes"][0]["len"]; _mlen = partlib.get("메인보드1")["holes"][0]["len"]
_sA = _sp22[(1, -1)]
case = s22.place_next("건전지 케이스", _Rc22, "h1", _sA, "h1", (0, (_sA.hole("h1")["len"] + _blen) / 2, 0), dir=[0, 1, 0], joinOrder=1, marks=[[round(float(v), 2) for v in _top(q)] for q in _sp22.values()])
mb = s22.place_next("메인보드1", _Rm22, "h14", case, "h1", (0, (_blen + _mlen) / 2, 0), dir=[0, 1, 0], joinOrder=2, marks=[[round(float(v), 2) for v in case.hole(h)["pos"] + np.array([0.0, _blen / 2, 0])] for h in ("h1", "h13", "h14", "h26")])
_bt22 = [s22.attach("8볼트", np.eye(3), {"p1": (mb, _h)}, joinOrder=3) for _h in ("h1", "h13", "h14", "h26")]
for _q, _len in ((case, _blen), (mb, _mlen)):   # 상자에는 돌기가 없다 — 안내점 = 상자를 지나가는 8볼트 끝, 받는 면 = 그 자리 자기 구멍 윗면
    _ms = [g["pos"] + g["dir"] * g["len"] / 2 for g in (_b.peg("p1") for _b in _bt22)]
    _hs = [min((_q.hole(c["id"]) for c in _q.conn["holes"]), key=lambda h: float(np.hypot(*(h["pos"] - m)[[0, 2]]))) for m in _ms]
    _q.extra.update(recv=True, thick=_len, marks=[[round(float(v), 2) for v in m] for m in _ms], faceMarks=[[round(float(v), 2) for v in h["pos"] + np.array([0.0, _len / 2, 0])] for h in _hs])
def _line(pts, r, color): return {"pts": [[round(float(v), 2) for v in a] for a in pts], "closed": False, "r": r, "color": color}
_v = lambda q, x, y, z: q.p + q.R @ np.array((x, y, z), float)
_mode = [_line([_v(mb, _x + _d, 6.3, -15.5) for _d in (-1.6, 1.6)], 1.45, 0x29a9e0) for _x in (-15.5, 15.5)]   # 5번 모드 = 1·4번 칸
s22.kw["bands"] = [dict(_m, follow="22:%d" % s22.parts.index(mb)) for _m in _mode]

# ── 23 ── 교재 55쪽 23번: 케이블 연결(새 부품 없음). 짧은 토막선·플러그·좌우 색 띠(5_부품사전, 긴 중간 선은 그리지 않음)·모드 불
#   왼쪽(+Z) 모터 → 메인보드 왼쪽(L, 빨강), 오른쪽(-Z) → 오른쪽(R, 파랑), 검정 선 아래(로컬 +z) · 서보모터 → OUT 3(검정 선 위, 초록) · 전원(보드 BAT ↔ 건전지 케이스)
def _round(pts, n=8):   # 꺾은 점을 지나는 부드러운 곡선(Catmull-Rom)
    P = [np.array(a, float) for a in pts]; Q = [P[0]] + P + [P[-1]]
    return [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]) for t in np.linspace(0, 1, n, endpoint=False)] + [P[-1]]
BLK, WHT, L_C, R_C, SV_C, PW_C = 0x111214, 0xeee3c0, 0xef4444, 0x38a3ff, 0x22c55e, 0xff2d75
_tie = lambda c, u, h, r, col: _line([c - u * h, c + u * h], r, col)   # 색 띠 = 핀 줄 방향 u 로, 핀 수만큼만
_ms23 = sorted([q for q in A.parts if q.n == "DC모터"], key=lambda q: -float(q.p[2]))   # [왼쪽(+Z), 오른쪽(-Z)]
cables = list(_mode)
for _lx, _mo, _col in ((-21.5, _ms23[0], L_C), (21.5, _ms23[1], R_C)):
    _s = 1 if _lx > 0 else -1                                      # 선은 보드 바깥쪽으로 고리를 그리며 휜다
    for _z, _c, _d in ((-6.4, BLK, 0.0), (-8.6, WHT, 2.0)):        # 로컬 +z = 아래 → 검정이 아래
        cables.append(_line(_round([_v(mb, _lx + _s * x, y, _z - dz) for x, y, dz in ((0, 11.5, 0), (3 + _d, 22 + _d, 0), (12 + _d, 27 + _d, 1), (21 + _d, 22 + _d, 3), (25 + _d, 13 + _d, 6))]), 0.9, _c))
    cables.append(_line([_v(mb, _lx, 6.4, -7.5), _v(mb, _lx, 11.5, -7.5)], 2.4, BLK))   # 꽂힌 2핀 플러그
    cables.append(_tie(_v(mb, _lx + _s * 1.2, 15, -7.5), mb.R[:, 2], 2.4, 1.8, _col))
    for _z, _c in ((1.44, BLK), (-1.44, WHT)):                     # 모터 쪽: 부품 선 토막 끝(로컬 x 31)에서 조금 더 이어 보이게
        cables.append(_line([_v(_mo, 31.0, -15.5, _z), _v(_mo, 44.0, -15.5, _z)], 0.9, _c))
    cables.append(_tie(_v(_mo, 38.0, -15.5, 0.0), _mo.R[:, 2], 2.6, 1.8, _col))
# 서보모터 → OUT 3(메인보드1 OUTPUT 핀 x -15.4, z -27.75·-26·-24.25)
for _z, _c, _d in ((-27.75, BLK, 2.0), (-26.0, WHT, 1.0), (-24.25, WHT, 0.0)):
    cables.append(_line(_round([_v(mb, -15.4 + x, y, _z - dz) for x, y, dz in ((0, 11.5, 0), (0, 20 + _d, 1 + _d), (-2, 25 + _d, 6 + _d), (-5, 20 + _d, 10 + _d), (-7, 12 + _d, 12 + _d))]), 0.8, _c))
cables.append(_line([_v(mb, -15.4, 6.4, -26.0), _v(mb, -15.4, 11.5, -26.0)], 2.4, BLK))   # 꽂힌 3핀 플러그
cables.append(_tie(_v(mb, -15.4, 14.5, -26.0), mb.R[:, 2], 2.7, 1.8, SV_C))
for _z, _c in ((2.25, BLK), (0.0, WHT), (-2.25, WHT)):             # 서보 쪽: 부품 선 토막 끝(로컬 x 31.7)에서 이어 보이게
    cables.append(_line([_v(sv, 31.0, -14.0, _z), _v(sv, 42.0, -14.0, _z)], 0.8, _c))
cables.append(_tie(_v(sv, 37.0, -14.0, 0.0), sv.R[:, 2], 3.4, 1.8, SV_C))
# 전원선: 보드 BAT ↔ 건전지 케이스 (둘 다 로컬 +z 면)
for _q, _loc, _way in ((mb, (-16.5, 1.5, 35.5), ((0, 0), (4, 1), (6, 7), (6, 13))), (case, (0, 0, 35.5), ((0, 0), (4, -1), (6, -6), (6, -11)))):
    _j = _v(_q, *_loc); _out = _q.R @ np.array((0.0, 0.0, 1.0))
    _end = _j + _out * 6
    cables += [_line([_j, _end], 2.4, BLK), _line(_round([_end + _out * a + np.array((0.0, b, 0.0)) for a, b in _way]), 1.2, BLK)]
    cables.append(_tie(_end + _out * _way[-1][0] + np.array((0.0, _way[-1][1] * 0.8, 0.0)), _q.R[:, 0], 1.1, 1.7, PW_C))
s23 = A.steps[22]
s23.note = "[교재 23] 전원 케이블을 연결해요. 왼쪽 DC모터 선은 메인보드 왼쪽, 오른쪽 선은 오른쪽 커넥터에 검정색 선이 아래로 오게 꽂고, 서보모터 선은 OUT 3에 검정색 선이 위로 오게 꽂아요."
s23.kw["bands"] = cables; s23.kw["madeNoPart"] = True   # noPart 는 그대로 둔다
s23.cam = (-0.60, 0.70, False, None, None, None); s23.camSrc = "eye"

import stepchecks_meta; stepchecks_meta.apply(A, "met15")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u + (" (16~19번 2개 만들기)" if _i == 16 else "")

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
_bh = next(iter(s5.kw["moveMade"].values()))["hover"]   # 5번: 옮겨 오는 315프레임 묶음이 뜬 거리
for _q in s5.parts: _q.extra["hover"] = round(_bh + _q.extra["hover"], 1)   # 너트는 판 위에서 — 묶음 띄움 + 너트 자신의 띄움(auto_hover 값)
_mh = max(e["hover"] for e in s21.kw["moveMade"].values())   # 21번: 위에서 내려오는 메인프레임 묶음이 뜬 거리
for _q in s21.parts: _q.extra["hover"] = round(_mh + _q.extra["hover"], 1)   # 너트는 띄운 메인프레임 위에서(5번과 같은 방식)
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
def _wire_over(name):   # 부품 크기 상자 밖으로 +X 쪽에 나온 선 토막 길이 — floor_lift 는 상자만 재서 못 본다(부품 DB 의 STL 에서 계산)
    import base64, struct, partlib_meta
    shapes = partlib_meta._db("select=data&light->>category=eq." + partlib_meta.EQ_BRANDS["메타"] + "&light->>name=eq." + __import__("urllib.parse").parse.quote(name))[0]["data"]["spec"]["shapes"]
    xs = []
    for sh in shapes:
        raw = base64.b64decode(sh["fileDataUrl"].split(",", 1)[1])
        xs += [struct.unpack_from("<f", raw, 84 + 50 * t + 12 + 12 * v)[0] for t in range(struct.unpack_from("<I", raw, 80)[0]) for v in range(3)]
    return max(0.0, max(xs) - partlib.get(name)["size"][0] / 2)
A.meta["lift"]["20"] += float(np.ceil(_wire_over("DC모터")))   # 20번은 모터를 세워 선 쪽(+X)이 아래 — 결합 전에도 선이 바닥 위

# ── 완성 화면 ── 케이블(23번과 같게)·모드 5 불 + 책 완성 사진(48·55쪽)의 고무줄 2발: 총열 앞 끝을 감아 같은 쪽 모터의 23브라켓 끝에 건다(한 발 = 두 가닥)
#   ⚠ 걸이 자리는 글 설명이 없어 완성 사진 눈 읽기
def _band(s):   # s = +1 왼쪽(+Z), -1 오른쪽(-Z). 총열 앞 끝 x -129, 브라켓 날개 윗면 y 135
    pts = [(65, 135.3, 12), (-128, 111, 12), (-130, 111, 11), (-130, 111, 6), (-128, 111, 5), (65, 135.3, 5), (66.5, 135.8, 6), (66.5, 135.8, 11), (65, 135.3, 12)]
    return _line([np.array((x, y, s * z), float) for x, y, z in pts], 0.6, 0xd9922e)
A.meta["finalBands"] = cables + [_band(1), _band(-1)]
A.meta["finalSlot"] = 0      # 완성 화면은 작업 창고(감독.md 완성 마무리 2)
A.meta["lift"][str(len(A.steps) + 1)] = A.meta["lift"][str(len(A.steps))]   # 완성은 마지막 번호와 같은 높이
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
# ── 전체 돌리기(규칙 A10: 앞 +Z · 왼쪽 +X) ── 위 코드의 좌표·주석은 돌리기 전 "작업 좌표"(총열 −X, 왼쪽 +Z)다. 여기 한 곳에서 원점 둘레로 Y 90° 돌려 내보낸다
#   (작업 좌표 +X → −Z, +Z → +X. 잠금 기록 met15_links.json 은 작업 좌표라서 save_links 뒤에 둔다. 회전·안내점·화살표·옮기기·줄·카메라를 같이 돌린다)
def _turn_world(Q, dth):
    seen = set()
    def v(a): return rnd(Q @ np.array(a, float))
    def th(t): return round(float((t + dth + np.pi) % (2 * np.pi) - np.pi), 3)
    def pose(e):   # 부품 extra·moveMade 항목(p·r·dir·marks·faceMarks)
        if id(e) in seen: return
        seen.add(id(e))
        if "p" in e: e["p"] = v(e["p"])
        if "r" in e: e["r"] = R_to_euler(Q @ euler_to_R(e["r"]))
        if "dir" in e: e["dir"] = v(e["dir"])
        for k in ("marks", "faceMarks", "settleMarks", "holeMarks"):
            if e.get(k): e[k] = [v(m) for m in e[k]]
        assert not {"side", "move", "moves", "poseAt", "explode", "settleDir", "by"} & set(e), "돌리기에 없는 좌표 항목: %s" % sorted(e)
    def bands(bs): return [dict(b, pts=[v(m) for m in b["pts"]]) for b in bs]
    for q in A.parts:
        q.p, q.R = Q @ q.p, Q @ q.R
        if q._base is not None: q._base = (Q @ q._base[0], Q @ q._base[1])
        pose(q.extra)
    for s in A.steps:
        for e in (s.kw.get("moveMade") or {}).values(): pose(e)
        if s.kw.get("bands"): s.kw["bands"] = bands(s.kw["bands"])
        if s.cam:
            c = list(s.cam); c[0] = th(c[0])
            if len(c) > 3 and c[3]: c[3] = [v(m) for m in c[3]]
            assert not any(c[4:]), "돌리기에 없는 카메라 항목"
            s.cam = tuple(c)
    A.meta["finalBands"] = bands(A.meta["finalBands"])
    A.camera = dict(A.camera, target=v(A.camera["target"]), theta=th(A.camera["theta"]))
_turn_world(rot_y(90), np.pi / 2)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met15_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met15_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
