# 메타 1권 전투로봇 샷건(교재 115~122쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 20개 종류):
#   315프레임 4
#   10서포트 5
#   5볼트 15
#   8볼트 18
#   너트 26
#   20서포트 6
#   115프레임 1
#   작은바퀴 2
#   DC모터 2
#   30서포트 5
#   111프레임 1
#   모터 혼 2
#   메인프레임 1
#   22브라켓 1
#   17프레임 4
#   39브라켓 1
#   23브라켓 1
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

A = Asm("met-1-met09", "전투로봇 샷건", "교재 115~122쪽 · 전투로봇 샷건 (1~21단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="리모컨은 조립하지 않는 부품이에요. 번호 조립은 아직 시작 전이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met09_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met09_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 115, 2: 115, 3: 115, 4: 116, 5: 116, 6: 116, 7: 117, 8: 117, 9: 117, 10: 118, 11: 118, 12: 118, 13: 119, 14: 119, 15: 119, 16: 120, 17: 120, 18: 120, 19: 121, 20: 121, 21: 122}
_USED = {1: '315프레임 1, 10서포트 2, 5볼트 2', 2: '315프레임 2, 8볼트 4, 너트 4', 3: '20서포트 2, 115프레임 1, 5볼트 2, 너트 2', 4: '작은바퀴 2, 10서포트 2, 5볼트 2', 5: '너트 2', 6: 'DC모터 1, 30서포트 3, 5볼트 3', 7: '111프레임 1, 모터 혼 1, 8볼트 2, 너트 1', 8: '너트 2', 9: '메인프레임 1, 20서포트 4, 너트 4', 10: '22브라켓 1, 30서포트 2', 11: '5볼트 2', 12: '17프레임 4, 315프레임 1, 8볼트 4, 너트 4', 13: '5볼트 2', 14: 'DC모터 1, 39브라켓 1, 8볼트 2, 너트 2', 15: '23브라켓 1, 모터 혼 1, 8볼트 1, 너트 1', 16: '10서포트 1, 너트 1', 17: '8볼트 1', 18: '5볼트 2', 19: '너트 3', 20: '메인보드1 1, 건전지 케이스 1, 8볼트 4', 21: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 2, 5: 1, 6: 3, 7: 3, 8: 1, 9: 4, 10: 5, 11: 4, 12: 6, 13: 4, 14: 7, 15: 8, 16: 8, 17: 7, 18: 4, 19: 1, 20: 1, 21: 1}
_HIST = {4: '새 묶음이라 창고 2에서 만들어요', 5: '창고 2의 바퀴를 창고 1에 합쳐요', 6: '새 묶음이라 창고 3에서 만들어요', 8: '창고 3의 모터를 창고 1에 합쳐요', 9: '새 묶음이라 창고 4에서 만들어요', 10: '새 묶음이라 창고 5에서 만들어요', 11: '창고 5의 묶음을 창고 4에 합쳐요', 12: '새 묶음이라 창고 6에서 만들어요', 13: '창고 6의 총열을 창고 4에 합쳐요', 14: '새 묶음이라 창고 7에서 만들어요', 15: '새 묶음이라 창고 8에서 만들어요', 17: '창고 8의 묶음을 창고 7에 합쳐요', 18: '창고 7의 모터를 창고 4에 합쳐요', 19: '창고 4의 몸통을 창고 1에 합쳐요'}
for _n in range(1, 22):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
SKEL = A.steps
# 04 창고 정리(A3) — 책 그림 기준: 합치는 번호는 합쳐 보이는 번호(showMade), 그 밖의 앞 다른 창고 번호는 숨긴다(hideMade)
_SHOW = {5: [4], 8: [6, 7], 11: [10], 13: [12], 17: [15, 16], 18: [14, 15, 16, 17], 19: list(range(9, 19))}
def _shown(j, k): return any(j in _SHOW.get(m, ()) and _SLOT[m] == _SLOT[k] for m in range(j + 1, k + 1))
for _k in range(2, 22):
    _hide = [j for j in range(1, _k) if _SLOT[j] != _SLOT[_k] and not _shown(j, _k)]
    if _hide: A.steps[_k - 1].kw["hideMade"] = {str(j): "%d번(다른 창고)" % j for j in _hide}
    if _k in _SHOW: A.steps[_k - 1].kw["showMade"] = _SHOW[_k]
# ── 1 ── 교재 117쪽 1번: 315프레임(긴 쪽 가로, 평평) B3·B13(분홍 링)에 10서포트를 위에서 세우고(수나사 위) 아래에서 5볼트로 조인다. 열 = +X, A줄 = 먼 쪽(−Z).
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 315프레임의 B3·B13 구멍에 10서포트 2개를 세우고 아래에서 5볼트로 조여요."
_pl = s1.place("315프레임", np.eye(3), (0, 1, 0))
for _h in ("h18", "h28"):   # B3·B13 (가운데 줄 3·13번째)
    _b = s1.attach("5볼트", rot_x(180), {"p1": (_pl, _h)}, joinOrder=1)   # 머리 아래, 나사는 위로
    s1.recv("10서포트", rot_x(180), {"h1": (_b, "p1")}, dir=[0, 1, 0], against=(_pl, _h), holeThick=True, joinOrder=2)   # 암나사 아래, 판 윗면에 닿게
s1.cam = (0.09, 0.64, False, None, None, None); s1.camSrc = "fit"
import stepchecks_meta; stepchecks_meta.apply(A, "met09")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met09_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met09_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
