# 큐보 4권 트랜스포머(교재 38~45쪽) — 조립 프로그램(asmlib)으로 만든다.  (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 30개 종류):
#   2단블록 4
#   3단블록 11
#   15프레임 1
#   17프레임 4
#   115프레임 1
#   27프레임 1
#   29프레임 4
#   35프레임 4
#   37프레임 3
#   39프레임 3
#   315프레임 2
#   59프레임 3
#   515프레임 1
#   713프레임 2
#   리벳 43
#   부시 10
#   축 4
#   DC모터 2
#   메인보드 1
#   리모컨 1
#   중간바퀴 2
#   스프라켓 2
#   캐터필러 28
#   너트 6
#   8볼트 4
#   12볼트 3
#   서보모터 1
#   서보고정볼트 2
#   서보혼 1
#   리튬인산철 SET 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib import *

A = Asm("cubo-4-transformer", "트랜스포머", "교재 38~45쪽 · 트랜스포머 (1~41단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("transformer_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("transformer_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# 쪽 표(01): 38쪽 완성품·LIST·1~2 / 39쪽 3~8 / 40쪽 9~14 / 41쪽 15~20 / 42쪽 21~26 / 43쪽 27~32 / 44쪽 33~38 / 45쪽 39~41+완성 (46~47쪽 작동방법·프로그램)
_PAGE = {**{n: 38 for n in (1, 2)}, **{n: 39 + (n - 3) // 6 for n in range(3, 39)}, **{n: 45 for n in (39, 40, 41)}}
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True) for _n in range(1, 42)]
for _k in range(1, 42): A.steps[_k - 1].cam = (-0.79, 0.95, False, None, None, None); A.steps[_k - 1].camSrc = "guess"

import moves as mv
NL = chr(10)

# ── 1 ── 교재 38쪽 1: 서보모터 영점 잡기 안내(결합 없음). 서보(출력축 위·선 먼 쪽)를 먼저, 메인보드(OUTPUT 3 먼 쪽)를 왼쪽에 나중에 놓는다.
s1 = SKEL[0]; s1.kw.pop("noPart", None); s1.kw["guideOnly"] = True
s1.note = "[교재 1] ※ 서보모터 영점 잡기" + NL + "- 케이블의 검정색 선이 화살표 방향에 위치하도록 연결" + NL + "- 메인보드 OUT3에 서보모터를 연결한 다음 전원 켜기" + NL + "- 영점 조절이 끝나면 메인보드와 분리한 다음 조립 진행"
R_SV1 = np.diag([-1.0, 1.0, -1.0])   # 출력축 p1 위, 로컬 +z(선) → -Z(먼 쪽)
_half = lambda n, R: np.abs(np.array(R, float)) @ (np.array(partlib.get(n)["size"], float) / 2)
SV1 = s1.place("서보모터", R_SV1, (0, float(_half("서보모터", R_SV1)[1]), 0))
MB1 = s1.place("메인보드", np.eye(3), (-float(_half("서보모터", R_SV1)[0] + _half("메인보드", np.eye(3))[0]) - 40.0, float(_half("메인보드", np.eye(3))[1]), 0))
SV1.extra["loose"] = True; MB1.extra["loose"] = True

def _cable1():   # OUT3 잭 = cubo_finish.board_cables(공용 도구). 긴 중간 선은 그리지 않는다(5_부품사전 3P 케이블)
    import cubo_finish as _cf
    return _cf.board_cables((np.array(MB1.p, float), np.array(MB1.R, float)), (np.array(SV1.p, float), np.array(SV1.R, float)), [], port="3")
s1.kw["bands"] = _cable1()
s1.kw["bookMark"] = {"type": "caution", "label": "케이블의 검정색 선이 화살표 방향에 위치하도록 연결 · 메인보드 OUT3에 서보모터를 연결한 다음 전원 켜기 · 영점 조절이 끝나면 메인보드와 분리한 다음 조립 진행"}
A.steps[0].cam = (0.0, 0.7, False, None, None, None); A.steps[0].camSrc = "eye"

# ── 2 ── 교재 38쪽 2: 39프레임(9×3, 긴 방향 Z)을 눕힌 서보 위에 얹고 서보고정볼트 2개(가운데 줄 칸3·8, 칸1 = +Z 끝 = 선 반대쪽). 서보는 출력축 +X·선 -Z.
s2 = SKEL[1]; s2.kw.pop("noPart", None); s2.kw["bandsEnd"] = True
s2.note = "[교재 2] 서보모터를 눕히고 그 위에 39프레임을 얹은 다음, 서보고정볼트 2개를 가운데 줄 구멍으로 넣어 서보 나사 구멍에 조여요. 서보모터 방향(출력축은 옆, 선은 뒤)에 주의해요."
R_SV2 = np.column_stack([[0, 1, 0], [1, 0, 0], [0, 0, -1]]).astype(float)   # 로컬 x(나사 면) → 위, 로컬 y(출력축) → +X, 로컬 z(선) → -Z
s2.move_made(Group("서보모터", [SV1]), R_SV2 @ SV1.R.T, pivot=tuple(float(v) for v in SV1.p), shift=(0.0, float(_half("서보모터", R_SV2)[1] - _half("서보모터", R_SV1)[1]), 0.0), hover=0.01, noGuide=True, group="2servo")
R_Z = np.column_stack([[0, 0, -1], [0, 1, 0], [1, 0, 0]]).astype(float)   # 프레임 긴 방향: 칸1 = +Z
PL2 = s2.place_rest("39프레임", R_Z, "h8", SV1, "s11", (0, 1, 0), hostPose=True, dir=(0, 1, 0), joinOrder=1)
BT2 = [s2.attach("서보고정볼트", np.eye(3), {"p1": (PL2, _h)}, dir=[0, 1, 0], joinOrder=2) for _h in ("h8", "h23")]
A.steps[1].cam = (0.92, 0.79, False, None, None, None); A.steps[1].camSrc = "fit"

# ── 3 ── 교재 39쪽 3: 리벳 4개(39프레임 칸1·칸8의 바깥 두 줄) 위에 315프레임(칸7·14), 8볼트는 칸7 가운데, 너트는 39 아래.
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 39프레임 구멍 네 곳에 리벳을 꽂고 315프레임을 얹어요. 8볼트를 위에서 넣고 아래에서 너트로 조여요."
RV3 = mv.rivets(s3, PL2, ["h1", "h3", "h22", "h24"])
PL3 = mv.plate_on_rivets(s3, "315프레임", R_Z, RV3, ["h19", "h21", "h40", "h42"], faceFromHole=True)
BT3 = s3.attach("8볼트", np.eye(3), {"p1": (PL3, "h20")}, dir=[0, 1, 0], joinOrder=3)
BT3.extra["pegDepth"] = BT3.conn["pegs"][0]["len"]
NT3 = s3.recv("너트", np.eye(3), {"h1": (BT3, "p1")}, dir=[0, -1, 0], joinOrder=4)
A.steps[2].cam = (0.82, 0.87, False, None, None, None); A.steps[2].camSrc = "fit"

# ── 4 ── 교재 39쪽 4(창고 2): 흰 59프레임(9×5, 긴 방향 X) 네 모서리에 리벳, 17프레임 2개를 1·9열에 얹고(17 구멍 1·5, 먼 쪽 -Z 로 2칸 나옴), 8볼트는 아래·너트는 17 위.
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 흰 59프레임 네 모서리에 리벳을 꽂고 17프레임 2개를 얹어요. 8볼트를 판 아래에서 올리고 17프레임 위에서 너트로 조여요. 볼트와 너트 방향에 주의해요."
PL4 = s4.place("59프레임", np.eye(3), (0, float(_half("59프레임", np.eye(3))[1]), 0))
RV4a = mv.rivets(s4, PL4, ["h5", "h1"]); RV4b = mv.rivets(s4, PL4, ["h45", "h41"])
FR4a = mv.plate_on_rivets(s4, "17프레임", R_Z, RV4a, ["h1", "h5"], faceFromHole=True)
FR4b = mv.plate_on_rivets(s4, "17프레임", R_Z, RV4b, ["h1", "h5"], faceFromHole=True)
_FLIP = np.diag([1.0, -1.0, -1.0])
BT4 = [s4.attach("8볼트", _FLIP, {"p1": (PL4, _h)}, dir=[0, -1, 0], joinOrder=3) for _h in ("h3", "h43")]
for _b in BT4: _b.extra["pegDepth"] = _b.conn["pegs"][0]["len"]
NT4 = [s4.recv("너트", _FLIP, {"h1": (_b, "p1")}, dir=[0, 1, 0], joinOrder=4) for _b in BT4]
A.steps[3].cam = (0.71, 0.85, False, None, None, None); A.steps[3].camSrc = "fit"

mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
import stepchecks; stepchecks.apply(A, "transformer")

# ── 03 부품 정리(1차, 책 그림에서 읽음). 합계 = LIST 와 일치(리모컨·리튬인산철 SET 은 조립하지 않음)
_NONE = "없음(합치는 단계)"
USED = {1: "서보모터 1, 메인보드 1 (영점 잡기 안내, 조립 아님 — 2번·39번에서 이 부품을 쓴다)", 2: "39프레임 1, 서보고정볼트 2",
        3: "315프레임 1, 리벳 4, 8볼트 1, 너트 1", 4: "59프레임 1, 17프레임 2, 리벳 4, 8볼트 2, 너트 2", 5: "29프레임 1, 리벳 4",
        6: "27프레임 1, 리벳 4", 7: "리벳 2, 12볼트 1, 너트 1", 8: "59프레임 1, 리벳 4", 9: "515프레임 1, 리벳 6, 12볼트 1, 너트 1",
        10: "3단블록 1, 2단블록 1", 11: "3단블록 1, 서보혼 1, 15프레임 1", 12: _NONE, 13: "713프레임 1, 12볼트 1, 너트 1", 14: "DC모터 1",
        15: "37프레임 1, 리벳 2", 16: "DC모터 1, 37프레임 1, 3단블록 1", 17: _NONE, 18: "39프레임 1, 3단블록 2", 19: _NONE, 20: "713프레임 1",
        21: "29프레임 1, 17프레임 1, 리벳 6", 22: "8볼트 1", 23: "35프레임 4, 3단블록 4 (2개)", 24: _NONE,
        25: "스프라켓 2, 캐터필러 28, 축 2, 부시 2", 26: "부시 2", 27: "59프레임 1", 28: "39프레임 1, 리벳 4",
        29: "3단블록 2, 17프레임 1", 30: "37프레임 1", 31: "축 1, 부시 1", 32: "중간바퀴 1, 부시 2", 33: "축 1, 부시 1",
        34: "중간바퀴 1, 부시 2", 35: "29프레임 2, 2단블록 3", 36: _NONE, 37: "315프레임 1, 115프레임 1, 리벳 3",
        38: _NONE, 39: _NONE, 40: _NONE, 41: _NONE}
for _i, _u in USED.items():
    _pp = A.steps[_i - 1].note.split("\n▣ 사용 부품:")
    _tail = ("\n" + _pp[1].split("\n", 1)[1]) if len(_pp) > 1 and "\n" in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + "\n▣ 사용 부품: " + _u + _tail

# ── 04 창고 정리(1차): 1 = 본체(서보·앞뒤 판), 2·3 = 따로 만드는 묶음(합칠 때 앞 번호 창고로 가져온다)
_SLOT = {**{i: 1 for i in (1, 2, 3, 7, 8, 9)}, 4: 2, 5: 2, 6: 2, 10: 2, 11: 3, 12: 2, 13: 2, 14: 2, 15: 2, 16: 3, 17: 2, 18: 3, 19: 2, 20: 2, 21: 2,
         22: 1, 23: 2, 24: 1, 25: 2, **{i: 1 for i in range(26, 35)}, 35: 2, 36: 1, 37: 2, **{i: 1 for i in range(38, 42)}}
for _i, _sl in _SLOT.items(): A.steps[_i - 1].kw["slot"] = _sl
_HIST = {1: "창고 1에서 시작 → 그룹 1", 4: "창고 2에서 새로 조립", 7: "창고 2(6번)에서 불러와서 창고 1(3번)과 합침", 10: "창고 2에서 새로 조립",
         11: "창고 3에서 새로 조립", 12: "창고 3(11번)에서 불러와서 10번과 합침", 16: "창고 3에서 새로 조립", 17: "창고 3(16번)에서 불러와서 15번과 합침",
         18: "창고 3에서 새로 조립", 19: "창고 3(18번)에서 불러와서 17번과 합침", 22: "창고 2(21번)에서 불러와서 창고 1(9번)과 합침",
         23: "창고 2에서 새로 조립(2개 만들기)", 24: "창고 2(23번)에서 불러와서 본체와 합침", 25: "창고 2에서 새로 조립(2개 만들기)",
         26: "창고 2(25번)에서 불러와서 본체와 합침", 35: "창고 2에서 새로 조립", 36: "창고 2(35번)에서 불러와서 본체와 합침",
         37: "창고 2에서 새로 조립", 38: "창고 2(37번)에서 불러와서 본체와 합침"}
for _i, _h in _HIST.items(): A.steps[_i - 1].kw["history"] = _h
_R = lambda a, b: set(range(a, b + 1))
_SHOW = {1: set(), 2: {1}, 3: {1, 2}, 4: set(), 5: {4}, 6: {4, 5}, 7: _R(1, 6), 8: _R(1, 7), 9: _R(1, 8), 10: set(), 11: set(),
         12: {10, 11}, 13: _R(10, 12), 14: _R(10, 13), 15: _R(10, 14), 16: set(), 17: _R(10, 16), 18: set(), 19: _R(10, 18), 20: _R(10, 19), 21: _R(10, 20),
         22: _R(1, 21), 23: set(), 24: _R(1, 23), 25: set(), **{k: _R(1, k - 1) for k in range(26, 35)}, 35: set(), 36: _R(1, 35),
         37: set(), **{k: _R(1, k - 1) for k in range(38, 42)}}
for _k, _v in _SHOW.items():
    _hd = {str(_j): "다른 창고 조립품" for _j in range(1, _k) if _j not in _v}
    if 1 < _k < 39 and 1 in _v and len(A.steps[0].parts) > 1: _hd["1:1"] = "메인보드 (39번에서 사용)"   # 1번에서 서보 다음에 메인보드를 놓는다
    if _hd: A.steps[_k - 1].kw["hideMade"] = _hd
    _sm = [_j for _j in sorted(_v) if _SLOT[_j] != _SLOT[_k]]
    if _sm: A.steps[_k - 1].kw["showMade"] = _sm

A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("transformer_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("transformer_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
