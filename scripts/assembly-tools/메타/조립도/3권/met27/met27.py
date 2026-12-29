# 메타 3권 자동차로봇 스티어(교재 62~68쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 20개 종류):
#   서보모터 2
#   37프레임 3
#   8볼트 44
#   너트 60
#   323프레임 6
#   30서포트 4
#   111프레임 2
#   모터 혼 2
#   링크볼트 10
#   20서포트 8
#   5볼트 8
#   DC모터 4
#   23브라켓 8
#   와셔 8
#   중간바퀴 4
#   32볼트 4
#   메인프레임 1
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

A = Asm("met-3-met27", "자동차로봇 스티어", "교재 62~68쪽 · 자동차로봇 스티어 (1~18단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="리모컨은 조립하지 않는 부품이에요. 번호 조립은 아직 시작 전이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met27_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met27_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 62, 2: 62, 3: 62, 4: 63, 5: 63, 6: 63, 7: 64, 8: 64, 9: 64, 10: 65, 11: 65, 12: 65, 13: 66, 14: 66, 15: 66, 16: 67, 17: 67, 18: 68}
_USED = {1: '서보모터 2, 37프레임 1, 8볼트 4, 너트 4', 2: '323프레임 2, 8볼트 4, 너트 4', 3: '323프레임 1, 8볼트 6, 너트 6', 4: '323프레임 1, 8볼트 6, 너트 6', 5: '30서포트 4, 너트 4', 6: '111프레임 2, 모터 혼 2, 8볼트 2, 너트 2', 7: '37프레임 2, 링크볼트 2, 너트 2', 8: '323프레임 2, 20서포트 4, 너트 4', 9: '5볼트 4', 10: '8볼트 2', 11: 'DC모터 4, 23브라켓 8, 8볼트 16, 너트 16', 12: '링크볼트 2, 와셔 2, 너트 2', 13: '링크볼트 6, 와셔 6, 너트 6', 14: '중간바퀴 4, 32볼트 4', 15: '메인프레임 1, 20서포트 4, 너트 4', 16: '5볼트 4', 17: '건전지 케이스 1, 메인보드1 1, 8볼트 4', 18: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 2, 7: 2, 8: 3, 9: 2, 10: 1, 11: 4, 12: 1, 13: 1, 14: 1, 15: 5, 16: 1, 17: 1, 18: 1}
_HIST = {6: '새 묶음은 창고 2에서 시작', 8: '새 묶음은 창고 3에서 시작', 9: '창고 3 묶음을 불러와 창고 2 묶음과 합침', 10: '창고 2 묶음을 불러와 창고 1 묶음과 합침', 11: '새 묶음은 창고 4에서 시작', 12: '창고 4 묶음을 불러와 창고 1 묶음과 합침', 15: '새 묶음은 창고 5에서 시작', 16: '창고 5 묶음을 불러와 창고 1 묶음과 합침'}
for _n in range(1, 19):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
import stepchecks_meta; stepchecks_meta.apply(A, "met27")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met27_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met27_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
