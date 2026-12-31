# 메타 2권 중장비로봇 트레일러(교재 21~28쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 25개 종류):
#   DC모터 2
#   22브라켓 8
#   5볼트 42
#   315프레임 5
#   115프레임 2
#   20서포트 4
#   40서포트 4
#   너트 21
#   10서포트 9
#   111프레임 2
#   링크볼트 1
#   와셔 1
#   작은바퀴 2
#   모터볼트 2
#   323프레임 1
#   메인프레임 2
#   23브라켓 2
#   8볼트 12
#   중간바퀴 2
#   32볼트 2
#   링크너트 2
#   39브라켓 2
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

A = Asm("met-2-met13", "중장비로봇 트레일러", "교재 21~28쪽 · 중장비로봇 트레일러 (1~22단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="리모컨은 조립하지 않는 부품이에요. 번호 조립은 아직 시작 전이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met13_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met13_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 21, 2: 21, 3: 21, 4: 22, 5: 22, 6: 22, 7: 23, 8: 23, 9: 23, 10: 24, 11: 24, 12: 24, 13: 25, 14: 25, 15: 25, 16: 26, 17: 26, 18: 26, 19: 27, 20: 27, 21: 27, 22: 28}
_USED = {1: 'DC모터 2, 22브라켓 4, 5볼트 8', 2: '315프레임 1, 115프레임 1, 5볼트 6', 3: '20서포트 2, 40서포트 2, 너트 2', 4: '20서포트 2, 40서포트 2, 너트 2', 5: '10서포트 1, 너트 1', 6: '111프레임 2, 링크볼트 1, 와셔 1', 7: '115프레임 1, 10서포트 2, 5볼트 2, 너트 2', 8: '315프레임 1, 10서포트 2, 22브라켓 2, 5볼트 2', 9: '5볼트 2', 10: '작은바퀴 2, 모터볼트 2', 11: '323프레임 1, 22브라켓 2, 메인프레임 1, 5볼트 8', 12: '23브라켓 2, 8볼트 4, 너트 4', 13: '중간바퀴 2, 10서포트 2, 32볼트 2', 14: '링크너트 2', 15: '315프레임 1, 메인프레임 1, 8볼트 4, 너트 4', 16: '39브라켓 2, 5볼트 4', 17: '315프레임 2, 8볼트 4, 너트 4', 18: '10서포트 2, 너트 2', 19: '5볼트 2', 20: '건전지 케이스 1, 5볼트 4', 21: '메인보드1 1, 5볼트 4', 22: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 2, 9: 1, 10: 1, 11: 3, 12: 3, 13: 4, 14: 3, 15: 3, 16: 3, 17: 3, 18: 3, 19: 1, 20: 1, 21: 1, 22: 1}
_HIST = {8: '새 묶음(윗판)은 창고 2에서 시작', 9: '창고 2의 윗판을 불러와 창고 1 묶음과 합침', 11: '새 묶음(짐칸)은 창고 3에서 시작', 13: '새 묶음(뒷바퀴)은 창고 4에서 시작', 14: '창고 4의 바퀴를 불러와 창고 3 짐칸과 합침', 19: '창고 3의 짐칸을 불러와 창고 1 앞부분과 합침'}
for _n in range(1, 23):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# ── 1 ── 교재 21쪽 1번: DC모터 2개 + 모터마다 양쪽 귀에 22브라켓 1개·5볼트 2개(브라켓 4, 볼트 8, 너트 없음). 로봇 앞 = +Z(케이블), 왼쪽 = +X, 위 = +Y.
# 책 1번 왼쪽 그림은 +X 쪽에서 본다(그림 왼쪽 = +Z). 아래 모터 = 왼쪽(+X, 축·DC-300 스티커 면 +X), 위 모터 = 오른쪽(-X, 축 -X). 두 모터 케이블 = +Z. 같은 조립을 케이블 축(Z)으로 180도 돌린 것.
# 귀: 축 쪽(로컬 +y)에 볼트 머리, 몸통 쪽에 22브라켓(세로 날개가 귀 뒤, 가로 날개는 바닥에서 로봇 가운데 쪽 = 2번 315·115프레임 볼트 자리 X=±35·±25, Z=±25)
s1 = A.steps[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] DC모터 2개의 양쪽 귀에 22브라켓을 5볼트 8개로 조립해요. 브라켓은 귀 뒤(몸통 쪽), 볼트 머리는 축 쪽이에요. 두 모터의 축은 서로 반대쪽(바깥), 선은 둘 다 앞쪽이에요."
cols = lambda x, y, z: np.column_stack([x, y, z]).astype(float)
X3, Y3, Z3 = np.eye(3)
_xc = max(h["pos"][0] for h in partlib.get("315프레임")["holes"])   # 2번 315프레임 끝 열(1·15) = 모터 가운데 X
moL = s1.place("DC모터", cols(Z3, X3, Y3), (_xc, partlib.get("DC모터")["size"][2] / 2, 0))
moR = s1.place_next("DC모터", cols(Z3, -X3, -Y3), "h5", moL, "h4", offset=(-2 * float(moL.hole("h4")["pos"][0]), 0, 0))
# (아래 귀 구멍, 위 귀 구멍) — 앞(+Z) 귀, 뒤(-Z) 귀
for _mo, _out, _ears in ((moL, X3, (("h5", "h4"), ("h3", "h2"))), (moR, -X3, (("h4", "h5"), ("h2", "h3")))):
    _Rb = cols(np.cross(_out, Y3), _out, np.cross(np.cross(_out, Y3), _out))   # 볼트 머리 = 축 쪽
    for (_lo, _hi), _fz in zip(_ears, (1.0, -1.0)):   # _fz = 브라켓을 책 왼쪽 칸처럼 앞(+Z)·뒤(-Z) 바깥에 벌려 띄운다. 브라켓을 귀 뒤에 대고(place_next) 볼트를 귀 앞에서 조인다
        _br = s1.place_next("22브라켓", cols(_out, Y3, np.cross(_out, Y3)), "h3", _mo, _lo,
                            offset=tuple(float(v) for v in -_out * (_mo.hole(_lo)["len"] + partlib.get("22브라켓")["holes"][2]["len"]) / 2), dir=[0.0, 0.0, _fz], joinOrder=1)
        for _h in (_lo, _hi): s1.attach("5볼트", _Rb, {"p1": (_mo, _h)}, joinOrder=2)
s1.cam = (1.55, 0.75, False, None, None, None); s1.camSrc = "fit"

# 창고 정리(책 2~22번 그림): 창고 1 = 앞부분(1~7·9·10·19~22), 2 = 윗판(8), 3 = 짐칸(11·12·14~18), 4 = 뒷바퀴(13)
_HIDE = {8: list(range(1, 8)), 11: list(range(1, 11)), 12: list(range(1, 11)), 13: list(range(1, 13)), 14: list(range(1, 11)), 15: list(range(1, 11)), 16: list(range(1, 11)), 17: list(range(1, 11)), 18: list(range(1, 11))}
_SHOW = {9: [8], 14: [13], 19: list(range(11, 19))}   # 9: 윗판을 앞부분에, 14: 바퀴를 짐칸에, 19: 짐칸을 앞부분에 합친다
for _n, _js in _HIDE.items(): A.steps[_n - 1].kw["hideMade"] = {str(_j): "창고 %d" % _SLOT[_j] for _j in _js}
for _n, _js in _SHOW.items(): A.steps[_n - 1].kw["showMade"] = _js
import stepchecks_meta; stepchecks_meta.apply(A, "met13")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met13_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met13_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
