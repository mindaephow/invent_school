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

A = Asm("met-1-met07", "전투로봇 파이터", "교재 87~92쪽 · 전투로봇 파이터 (1~16단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="리모컨은 조립하지 않는 부품이에요. 번호 조립은 아직 시작 전이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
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
_USED = {1: '메인프레임 1, 22브라켓 4, 5볼트 8', 2: '315프레임 2, 39브라켓 2, 5볼트 4', 3: '5볼트 4', 4: '115프레임 2, 23브라켓 2, 8볼트 4, 너트 4', 5: '5볼트 4', 6: '20서포트 4, 너트 4', 7: '23브라켓 4, 8볼트 8, 너트 8', 8: 'DC모터 1, 8볼트 2, 너트 2', 9: 'DC모터 1, 8볼트 2, 너트 2', 10: '111프레임 2, 10서포트 2, 너트 2', 11: '115프레임 2, 모터 혼 2, 10서포트 2, 8볼트 2, 너트 4', 12: '8볼트 4, 너트 4', 13: '데코바퀴 2, 작은바퀴 2, 5볼트 4', 14: '8볼트 2', 15: '건전지 케이스 1, 메인보드1 1, 8볼트 4', 16: '없음(합치는 단계·선 연결)'}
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

import stepchecks_meta; stepchecks_meta.apply(A, "met07")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met07_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met07_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
