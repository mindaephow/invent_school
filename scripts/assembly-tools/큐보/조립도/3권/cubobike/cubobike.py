# 큐보 3권 큐보바이크(교재 104~113쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 30개 종류):
#   2단블록 18
#   3단블록 16
#   15프레임 5
#   17프레임 4
#   19프레임 1
#   115프레임 4
#   29프레임 2
#   215프레임 1
#   35프레임 2
#   37프레임 6
#   39프레임 6
#   59프레임 2
#   515프레임 1
#   135도 프레임 8
#   리벳 52
#   부시 4
#   T축 2
#   축 2
#   2열브라켓 2
#   큰기어 3
#   DC모터 2
#   메인보드 1
#   리모컨 1
#   중간바퀴 4
#   너트 13
#   8볼트 8
#   12볼트 6
#   서보모터 1
#   서보고정볼트 1
#   서보혼 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib import *

A = Asm("cubo-3-cubobike", "큐보바이크", "교재 104~113쪽 · 큐보바이크 (1~55단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("cubobike_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("cubobike_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# 쪽 표: 104쪽 완성품·LIST·1~2 / 105쪽 3~8 / 106쪽 9~14 / 107쪽 15~20 / 108쪽 21~26 / 109쪽 27~32 / 110쪽 33~38 / 111쪽 39~44 / 112쪽 45~50 / 113쪽 51~55+완성
_PAGE = {1: 104, 2: 104, **{n: 105 + (n - 3) // 6 for n in range(3, 51)}, **{n: 113 for n in range(51, 56)}}
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True) for _n in range(1, 56)]
for _k in range(1, 56): A.steps[_k - 1].cam = (-0.79, 0.95, False, None, None, None); A.steps[_k - 1].camSrc = "guess"

# ── 04 창고 정리 1차 ── 창고가 바뀌는 곳: 8(브라켓 판)·14(긴 바)·16~26(앞바퀴 포크)·31~37(뒤쪽 틀)·41~44(범퍼 판)·46~48(DC모터 2벌)·51~52(빨간 프레임 판)
_SLOT = {**{n: 1 for n in range(1, 56)}, 8: 2, 14: 2, **{n: 2 for n in range(16, 27)}, 31: 2, 32: 2, 33: 3, 34: 2, 35: 2, 36: 3, 37: 2,
         **{n: 2 for n in range(41, 45)}, **{n: 2 for n in range(46, 49)}, 51: 2, 52: 2}
_HISTORY = {8: "새 창고 2에서 검은 판에 2열브라켓 2개", 9: "창고 2의 8번 판을 창고 1로 불러와서 조립", 14: "새 창고 2에서 긴 바와 검은 판",
            15: "13번 + 14번 합침 → 창고 1", 16: "새 창고 2에서 앞바퀴 포크 만들기", 27: "15번 + 26번 합침 → 창고 1", 31: "새 창고 2에서 블록 묶음 만들기",
            33: "새 창고 3에서 빨간 프레임 판 만들기", 34: "32번 + 33번 합침 → 창고 2", 36: "새 창고 3에서 흰 59프레임 판 만들기", 37: "35번 + 36번 합침 → 창고 2",
            38: "30번 + 37번 합침 → 창고 1", 41: "새 창고 2에서 범퍼 판 만들기", 45: "40번 + 44번 합침 → 창고 1", 46: "새 창고 2에서 DC모터 2벌 만들기",
            49: "창고 2의 46~48번 모터를 창고 1로 불러와서 조립", 51: "새 창고 2에서 빨간 프레임 판 만들기", 53: "50번 + 52번 합침 → 창고 1"}
_MERGE = {9: [8], 15: [14], 27: list(range(16, 27)), 34: [33], 37: [36], 38: list(range(31, 38)), 45: list(range(41, 45)), 49: list(range(46, 49)), 53: [51, 52]}   # 그 번호에서 다른 창고 → 이 번호 창고로 합쳐지는 앞 번호
# 같은 창고지만 그 번호 책 그림에 안 보이는 것: 1번 영점 조절 장면(2번부터), 17~19번 쪽 포크(20·21번은 반대쪽만). 16번의 반쪽별 숨김은 16번을 만든 뒤 "16:부품순서" 키로 더한다.
_loc = {}
for _k in range(1, 56):
    _st = A.steps[_k - 1]; _sl = _SLOT[_k]; _show = _MERGE.get(_k, [])
    for j in _show: _loc[j] = _sl
    _st.kw["slot"] = _sl
    if _k in _HISTORY: _st.kw["history"] = _HISTORY[_k]
    _hide = {str(j): "%d번 묶음(창고 %d)" % (j, _loc[j]) for j in range(1, _k) if _loc[j] != _sl}
    if _k > 1: _hide["1"] = "1번 영점 조절 안내 장면"
    if _k in (20, 21): _hide.update({str(j): "%d번(반대쪽 포크)" % j for j in (17, 18, 19)})
    if _hide: _st.kw["hideMade"] = _hide
    if _show: _st.kw["showMade"] = _show
    _loc[_k] = _sl
# 책 문구(1차) 중 화면 배지로 보이는 것
for _k, _m in {7: ("flip", "6 뒤집기"), 25: ("rotate", "24 돌리기"), 40: ("flip", "39 뒤집기"), 48: ("twice", "46~48번 2개 만들기"), 54: ("flip", "53 뒤집기")}.items():
    A.steps[_k - 1].kw["bookMark"] = {"type": _m[0], "label": _m[1]}

import moves as mv, partlib

# ── 2 ── 교재 104쪽 2: 37프레임(가로 긴 방향 = X, 왼쪽 −X, 가까운 쪽 +Z, 줄1 = z−10). 초록 링 = 칸1·칸3 × 줄1·줄3 리벳 4, 칸7 × 줄1·줄3 = 오른쪽 3단블록 돌기 / 노랑 링 = 칸2 × 줄1·줄3 = 12볼트 2 + 아래 너트 2.
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 37프레임에 리벳 4개를 꽂고 3단블록 3개 중 2개를 가로로 얹고 12볼트와 너트로 조인 뒤, 남은 하나를 오른쪽 끝에 클립 돌기가 위로 오게 세워요."
PL2 = s2.place("37프레임", np.eye(3), (0.0, float(partlib.get("37프레임")["size"][1]) / 2, 0.0))   # 새 창고 첫 부품(A4): 원점, 바닥에 닿게
RV2 = mv.rivets(s2, PL2, ["h1", "h3", "h7", "h9"])   # 칸1줄1·칸1줄3·칸3줄1·칸3줄3
BF2 = mv.plate_on_rivets(s2, "3단블록", np.eye(3), [RV2[0], RV2[2]], ["h1", "h3"], faceFromHole=True)   # 먼 쪽(줄1) 블록: 구멍이 위아래, 옆 돌기 ±Z
BN2 = mv.plate_on_rivets(s2, "3단블록", np.eye(3), [RV2[1], RV2[3]], ["h1", "h3"], faceFromHole=True)   # 가까운 쪽(줄3) 블록
R_BR2 = orient("3단블록", {"돌기면 +z": "위", "홀면 +y": "-X"})   # 로컬 x → −Z, +z 돌기 위(p3·p4·p5), −z 돌기 아래(p7·p6·p8)
BR2 = s2.attach("3단블록", R_BR2, {"p7": (PL2, "h19"), "p6": (PL2, "h20"), "p8": (PL2, "h21")}, joinOrder=2)   # 오른쪽 끝 칸7
BR2.extra["skipMates"] = ["37프레임.h20", "3단블록.p6"]   # 책 링은 줄1·줄3 둘만 — 가운데 돌기도 같이 들어간다
for _bk, _nh in ((BF2, "h4"), (BN2, "h6")):   # 칸2 줄1·줄3
    _bt = s2.attach("12볼트", np.eye(3), {"p1": (_bk, "h2")}, dir=[0, 1, 0], joinOrder=3); _bt.extra["pegDepth"] = _bt.conn["pegs"][0]["len"]
    s2.attach("너트", np.eye(3), {"p1": (PL2, _nh)}, dir=[0, -1, 0], joinOrder=3)

# ── 3 ── 교재 105쪽 3: 판 밑에서 서보모터(돌기 위, 케이블 왼쪽 −X). 초록 링 = 줄2 칸3·칸5(서보 돌기 p2·p4), 노랑 = 줄2 칸4(서보고정볼트를 위에서 p3 자리 나사 구멍 s2 로).
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 판 밑에서 서보모터의 돌기 3개를 가운데 줄에 끼우고(케이블은 왼쪽), 위에서 서보고정볼트를 넣어 조여요."
R_SV3 = orient("서보모터", {"돌기면 -y": "위", "홀면 +x": "-Z"})   # 로컬 +z(케이블 쪽 p2) → −X
SV3 = s3.attach("서보모터", R_SV3, {"p2": (PL2, "h8"), "p3": (PL2, "h11"), "p4": (PL2, "h14")}, dir=[0, -1, 0], joinOrder=1)
BT3 = s3.attach("서보고정볼트", np.eye(3), {"p1": (PL2, "h11")}, dir=[0, 1, 0], joinOrder=2)

# ── 4 ── 교재 105쪽 4: 위에서 37프레임. 네 모서리 — 왼쪽은 블록 왼쪽 구멍에 꽂은 리벳 2개, 오른쪽은 칸7 블록의 위 돌기.
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 블록 왼쪽 구멍에 리벳 2개를 꽂고, 37프레임을 위에서 덮어 네 모서리를 끼워요."
RV4 = mv.rivets(s4, BF2, ["h1"]) + mv.rivets(s4, BN2, ["h1"])
TOP4 = s4.recv("37프레임", np.eye(3), {"h1": (RV4[0], "돌기면 +y 1"), "h3": (RV4[1], "돌기면 +y 1"), "h19": (BR2, "p3"), "h21": (BR2, "p5")}, faceFromHole=True, joinOrder=2, hover=mv.plate_hover())
TOP4.extra["skipMates"] = ["37프레임.h20", "3단블록.p4"]   # 책 링은 네 모서리만 — 가운데 돌기도 같이 들어간다

# ── 5 ── 교재 105쪽 5: 서보 출력축(p1)에 서보혼 육각 구멍(hex)을 끼운다(초록 링 = 축·hex). 혼의 아래 돌기 p3·p4 는 서보 반대쪽, 끝 구멍 h1 의 리벳도 서보 반대쪽으로 나온다. 리벳을 먼저 혼에 꽂고 함께 축에 끼운다(preJoin).
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 리벳을 서보혼 끝 구멍에 먼저 꽂고, 서보혼의 육각 구멍을 서보모터 축에 끼워요. (5·6번은 뒤집어 놓고 조립해요.)"
HN5 = s5.recv("서보혼", rot_y(180), {"hex": (SV3, "p1")}, joinOrder=2)
RV5 = s5.attach("리벳", np.eye(3), {"돌기면 +y 1": (HN5, "h1")}, rivet=True, joinOrder=3)

A.steps[1].cam = (-0.37, 0.86, False, None, None, None); A.steps[1].camSrc = "eye"
A.steps[2].cam = (0.02, 0.73, False, None, None, None); A.steps[2].camSrc = "fit"
A.steps[3].cam = (0.03, 0.81, False, None, None, None); A.steps[3].camSrc = "fit"
A.steps[4].cam = (0.15, 0.44, False, None, None, None); A.steps[4].camSrc = "fit"
mv.auto_hover(A)
RV5.extra["preJoin"] = {"order": 1, "then": HN5.extra["joinOrder"], "hover": HN5.extra["hover"]}   # 리벳은 떠 있는 서보혼에 먼저 꽂힌 뒤 함께 축으로 내려온다
RV5.extra["guideShift"] = [float(x) * HN5.extra["hover"] for x in HN5.extra["dir"]]   # 리벳 화살표는 떠 있는 서보혼 구멍으로
# ── 5·6번: 책이 4번까지의 조립을 X축 180도 뒤집어(서보 위, 케이블은 그대로 −X) 조립한다(05_조립.md 5-7 ④). 제자리 좌표는 그대로 두고 화면 자세만 poseAt 으로 뒤집는다.
_old = [q for st in A.steps[:5] for q in st.parts]
_ys = [y for st in A.steps[:4] for q in st.parts for y in (float(q.p[1]) - float(np.abs(q.R[1]) @ np.array(q.conn["size"])) / 2, float(q.p[1]) + float(np.abs(q.R[1]) @ np.array(q.conn["size"])) / 2)]
_F = np.diag([1.0, -1.0, -1.0]); _c = np.array([0.0, (min(_ys) + max(_ys)) / 2, 0.0])   # 뒤집기 중심 = 1~4번 조립 높이 가운데(뒤집어도 차지하는 자리가 같다)
_flip = lambda v: [round(float(x), 3) + 0.0 for x in _c + _F @ (np.array(v, float) - _c)]
for q in _old:
    q.extra["poseAt"] = {k: {"p": _flip(q.p), "r": R_to_euler(_F @ q.R)} for k in ("5", "6")}
for q in A.steps[4].parts:   # 새 부품의 안내점·띄움 방향은 뒤집힌 자세 기준
    for _k in ("marks", "faceMarks"):
        if _k in q.extra: q.extra[_k] = [_flip(m) for m in q.extra[_k]]
    for _k in ("dir", "guideShift"):
        if _k in q.extra: q.extra[_k] = [round(float(x), 3) + 0.0 for x in _F @ np.array(q.extra[_k], float)]
floor_lift_all(A)   # 3번 서보모터가 판 밑으로 뻗어 바닥 아래가 되는 번호부터 화면 전체를 올린다(G24, 손 숫자 없음)
A.meta['lift']['56'] = A.meta['lift']['55']   # 완성 화면(마지막+1)은 floor_lift 가 못 세어(부품이 놓인 번호로 기록) 마지막 번호의 계산값을 그대로 쓴다

import stepchecks; stepchecks.apply(A, "cubobike")

# ── 03 부품 정리 1차 ── 번호별 사용 부품(책 그림에서 읽음, 46~48번은 2벌을 46번에 "(46~48번 2개 만들기)"로 2배 적음)
USED = {1: "없음(영점 조절 안내)", 2: "37프레임 1, 3단블록 3, 리벳 4, 12볼트 2, 너트 2", 3: "서보모터 1, 서보고정볼트 1", 4: "37프레임 1, 리벳 2", 5: "서보혼 1, 리벳 1",
    6: "39프레임 1, 8볼트 1", 7: "35프레임 1, 리벳 2", 8: "39프레임 1, 2열브라켓 2, 리벳 4, 8볼트 2, 너트 2", 9: "리벳 2, 12볼트 1, 너트 1", 10: "135도 프레임 2, 2단블록 2",
    11: "2단블록 2, 3단블록 1", 12: "135도 프레임 2", 13: "3단블록 4", 14: "39프레임 1, 19프레임 1, 리벳 2, 8볼트 1, 너트 1", 15: "리벳 1",
    16: "115프레임 2, 3단블록 4, 2단블록 2", 17: "29프레임 1, 리벳 1, 8볼트 1, 너트 1", 18: "T축 1, 부시 1", 19: "중간바퀴 1", 20: "T축 1, 부시 1", 21: "중간바퀴 1",
    22: "리벳 1, 8볼트 1, 너트 1", 23: "115프레임 1", 24: "17프레임 1, 15프레임 1, 리벳 4", 25: "115프레임 1", 26: "17프레임 1, 15프레임 1, 리벳 4", 27: "없음(합치는 단계)",
    28: "12볼트 2, 너트 2", 29: "29프레임 1, 59프레임 1, 리벳 2", 30: "큰기어 1, 리벳 4", 31: "3단블록 1, 2단블록 2", 32: "135도 프레임 1",
    33: "15프레임 1, 35프레임 1, 3단블록 2, 리벳 2", 34: "없음(합치는 단계)", 35: "135도 프레임 1", 36: "59프레임 1, 3단블록 1, 리벳 2, 12볼트 1, 너트 1", 37: "리벳 2",
    38: "135도 프레임 2", 39: "39프레임 1, 리벳 2", 40: "2단블록 4", 41: "2단블록 6", 42: "15프레임 2", 43: "515프레임 1", 44: "39프레임 2", 45: "없음(합치는 단계)",
    46: "DC모터 2, 37프레임 2 (46~48번 2개 만들기)", 47: "큰기어 2, 축 2", 48: "중간바퀴 2, 부시 2", 49: "없음(합치는 단계)", 50: "없음(합치는 단계)",
    51: "17프레임 2, 37프레임 2, 리벳 6", 52: "215프레임 1, 리벳 4, 8볼트 2, 너트 2", 53: "없음(합치는 단계)", 54: "메인보드 1", 55: "없음(케이블 연결)"}
for _i, _u in USED.items():
    _pp = A.steps[_i - 1].note.split("\n▣ 사용 부품:")
    _tail = ("\n" + _pp[1].split("\n", 1)[1]) if len(_pp) > 1 and "\n" in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + "\n▣ 사용 부품: " + _u + _tail

A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("cubobike_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("cubobike_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
