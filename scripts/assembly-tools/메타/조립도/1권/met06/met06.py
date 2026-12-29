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
while not _o.path.exists(_o.path.join(_d, "asmlib_meta.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib_meta import *

A = Asm("met-1-met06", "자동차로봇 스피드", "교재 75~80쪽 · 자동차로봇 스피드 (1~16단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="리모컨은 조립하지 않는 부품이에요. 번호 조립은 아직 시작 전이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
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
import stepchecks_meta; stepchecks_meta.apply(A, "met06")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met06_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met06_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
