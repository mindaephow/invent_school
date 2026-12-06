# 큐보 2권 어보이더(교재 50~55쪽) — 조립 프로그램(asmlib)으로 만든다.
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 26개 종류):
#   2단블록 8
#   3단블록 6
#   15프레임 5
#   115프레임 2
#   27프레임 3
#   29프레임 3
#   35프레임 2
#   37프레임 6
#   39프레임 4
#   315프레임 2
#   59프레임 2
#   리벳 49
#   부시 6
#   T축 4
#   축 2
#   2열브라켓 2
#   눈블록 2
#   작은바퀴 2
#   작은기어 4
#   큰기어 4
#   DC모터 2
#   메인보드 1
#   IR센서 2
#   3P 케이블 2   (3D 모델 없음 — 조립도에 넣지 않는다)
#   너트 4
#   8볼트 4
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, 'asmlib.py')) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib import *
import moves as mv
import hovercheck

A = Asm("cubo-2-avoider", "어보이더", "교재 50~55쪽 · 어보이더 (1~30단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.45, "phi": 1.05},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("avoider_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("avoider_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.

# ── 번호 등록(01, 2026-11-30 교재 PDF 49~56쪽에서 다시 확인): 모든 번호를 noPart 뼈대로 둔다.
# 쪽 표: 50쪽 완성품 사진·LIST·1~2 / 51쪽 3~8 / 52쪽 9~14 / 53쪽 15~20 / 54쪽 21~26(이 쪽의 인쇄 쪽 번호는 "55"로 잘못 찍혀 있다) / 55쪽 27~30+완성. (49쪽 원리·56쪽 작동방법은 단계 없음)
_PAGE = {**{n: 50 for n in (1, 2)}, **{n: 51 for n in range(3, 9)}, **{n: 52 for n in range(9, 15)}, **{n: 53 for n in range(15, 21)},
         **{n: 54 for n in range(21, 27)}, **{n: 55 for n in range(27, 31)}}
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True) for _n in range(1, 31)]
for _k in range(1, 31): A.steps[_k - 1].cam = (-0.79, 0.95, False, None, None, None); A.steps[_k - 1].camSrc = "guess"
# ── 창고 정리(04, 2026-11-30): 교재 50쪽부터 번호 순서대로 훑어 정했다. 창고 0 = 메인, 1~5 = 따로 만드는 자리.
#   1~5번(창고 1, 그룹 1) / 6~7번 벽 판 새 세트(창고 2) → 8번 "5 + 7" 합침(창고 1) / 9번 바퀴 새 세트(창고 2) → 10번 합침(창고 1) / 11~14번(창고 1)
#   "1~14번까지 2개 만들기": 한 벌만 만들고 14번 작업 때 s14.copy_to_slot(Group("그룹 1", 1~14번 부품), 2, "그룹 2", until=15) → 15번에서 둘이 나란히(창고 1)
#   15~16번(창고 1) / 17번 팔 둘 새 세트(창고 2) → 18번 합침(창고 1) / 19~20번(창고 1) / 21~25번 머리 새 세트(창고 2) → 26번 "20 + 25" 합침(창고 1) / 27~30번(창고 1)
_SLOT_AV = {**{i: 1 for i in range(1, 6)}, 6: 2, 7: 2, 8: 1, 9: 2, **{i: 1 for i in range(10, 17)}, 17: 2, **{i: 1 for i in (18, 19, 20)},
            **{i: 2 for i in range(21, 26)}, **{i: 1 for i in range(26, 31)}}
for _i, _sl in _SLOT_AV.items(): A.steps[_i - 1].kw["slot"] = _sl
_HIST_AV = {6: "📦 그룹 1(1~5번)을 창고 1에 두고, 창고 2에서 벽 판을 새로 시작 → 그룹 2",
            8: "창고 2에서 불러온 7번(그룹 2)을 창고 1의 5번(그룹 1)에 합쳐요 — 번호표 '5 + 7' → 그룹 1",
            9: "📦 그룹 1(1~8번)을 창고 1에 두고, 창고 2에서 바퀴 세트를 새로 시작 → 그룹 2",
            10: "창고 2에서 불러온 9번(그룹 2)을 창고 1의 그룹 1에 조립 → 그룹 1",
            14: "1~14번까지 2개 만들기 — 한 벌 더(복사)를 창고 2에 보관 → 그룹 2",
            15: "창고 2에 보관한 그룹 2(둘째 벌)를 불러와 창고 1의 그룹 1과 합쳐요 → 그룹 1",
            17: "📦 그룹 1(1~16번)을 창고 1에 두고, 창고 2에서 팔 두 개를 새로 시작 → 그룹 2",
            18: "창고 2에서 불러온 17번(그룹 2)을 창고 1의 그룹 1에 조립 → 그룹 1",
            21: "📦 그룹 1(1~20번)을 창고 1에 두고, 창고 2에서 머리를 새로 시작 → 그룹 2",
            26: "창고 2에서 불러온 25번(그룹 2)을 창고 1의 20번(그룹 1)과 합쳐요 — 번호표 '20 + 25' → 그룹 1"}
for _i, _h in _HIST_AV.items(): A.steps[_i - 1].kw["history"] = _h
# 새 세트를 만드는 번호(창고 2)에는 창고 1에 둔 앞 번호를 모두 숨긴다(A3a) — 번호마다 그 번호 책 그림에 나오는 부품만 남긴다. 번호 작업 때 화면을 책과 비교해 다시 확인한다.
_HIDE_AV = {6: range(1, 6), 7: range(1, 6), 9: range(1, 9), 17: range(1, 17), **{i: range(1, 21) for i in range(21, 26)}}
for _i, _r in _HIDE_AV.items(): A.steps[_i - 1].kw["hideMade"] = {str(_n): "창고 1의 그룹 1(%d~%d번)" % (_r[0], _r[-1]) for _n in _r}

# ── 번호별 사용 부품(03, 2026-11-30 교재 PDF 를 확대해 다시 읽음). 1~14번은 "2개 만들기"라 여기 개수는 2배(한 벌 × 2).
#   프레임 종류는 구멍 줄·칸을 세어 확정: 6번 아래 37(3×7)·위 39(3×9) / 7번 35(3×5) / 12번 115(1×15) / 13번 15(1×5) / 15번 37 / 16번 검정 27(2×7)·회색 37 / 17번 29(2×9) 둘
#   19번 27(2×7) 둘 / 20번 39 / 21번 37 둘 / 22·23번 59(5×9) / 24번 15 / 25번 뒤 29(2×9)·앞 39(3×9). 리벳은 그림 옆 숫자.
USED = {1: "315프레임 2, DC모터 2 (1~14번 2개 만들기)", 2: "T축 2, 작은기어 2 (2벌)", 3: "2단블록 4, 3단블록 2 (2벌)", 4: "큰기어 2, T축 2 (2벌)", 5: "작은기어 2, 부시 2 (2벌)",
        6: "37프레임 2, 39프레임 2, 리벳 4 (그림 옆 2), 8볼트 2, 너트 2 (2벌)", 7: "35프레임 2, 리벳 8 (그림 옆 4) (2벌)", 8: "없음(합치는 단계)",
        9: "축 2, 작은바퀴 2, 부시 2 (2벌)", 10: "없음(합치는 단계)", 11: "큰기어 2, 부시 2 (2벌)", 12: "115프레임 2, 리벳 6 (그림 옆 3) (2벌)",
        13: "15프레임 4, 리벳 8 (그림 옆 4) (2벌)", 14: "2단블록 4 (2벌)",
        15: "37프레임 1", 16: "37프레임 1, 27프레임 1", 17: "29프레임 2, 2열브라켓 2, 8볼트 2, 너트 2, 리벳 4 (그림 옆 4)", 18: "없음(합치는 단계)",
        19: "27프레임 2, 리벳 8 (그림 옆 8)", 20: "39프레임 1", 21: "3단블록 4, 37프레임 2, 리벳 8 (그림 옆 8)", 22: "59프레임 1", 23: "59프레임 1",
        24: "눈블록 2, 15프레임 1, 리벳 3 (그림 옆 3)", 25: "29프레임 1, 39프레임 1", 26: "없음(합치는 단계)", 27: "메인보드 1",
        28: "없음(DC모터 전선을 메인보드에 연결 — 전선 모델 없음)", 29: "IR센서 2", 30: "3P 케이블 2 (3D 모델 없음)"}
for _i, _u in USED.items():
    _pp = A.steps[_i - 1].note.split("\n▣ 사용 부품:")
    _tail = ("\n" + _pp[1].split("\n", 1)[1]) if len(_pp) > 1 and "\n" in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + "\n▣ 사용 부품: " + _u + _tail

# ── 1 ── 교재 50쪽 1 (※ 모터 방향 주의): 서 있는 검은 315프레임 뒤에서 DC모터 돌기 둘이 판 가운데 줄 5번째·9번째 구멍에 들어간다.
#   책: 초록 링 4개(모터 돌기 2·판 구멍 2), 화살촉이 모터 돌기 쪽 → 움직이는 쪽 = 판. 모터 검은 큰 면(돌기 2 + 빨간 십자)이 판 쪽(+Z), 십자는 오른쪽 돌기 가까이,
#   전선(모델 +z 끝)은 왼쪽, 작은 돌기 둘이 보이는 옆면(−x)이 위. 링 칸: 격자 01_P 로 오른쪽 링 9.32칸 2.11줄 = 칸9·줄2, 왼쪽 링 (466,520) = 칸5·줄2, 모터 돌기 간격 40mm = 4칸과 일치.
#   1~14번은 "2개 만들기" — 여기서는 첫 벌만(둘째 벌은 14번에서 copy_to_slot).
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = ("[교재 1] DC모터의 돌기 두 개를 315프레임 가운데 줄의 5번째·9번째 구멍에 끼워요. 모터의 빨간 십자가 있는 면이 판 쪽, 십자는 오른쪽, 전선은 왼쪽이에요. ※ 모터 방향 주의."
           + s1.note[s1.note.index("\n▣"):])
R_M1 = orient("DC모터", {"돌기면 +y": "+Z", "돌기면 -x": "위"})   # 돌기 p1·p2·십자 면(+y) → 판 쪽(+Z), 옆돌기 p5·p6 면(−x) → 위, 모델 +z(전선 끝) → −X(왼쪽)
R_F1 = orient("315프레임", {"홀면 +y": "+Z"})                       # 서 있는 판: 칸 +X, 줄1 이 위
MO1 = s1.place("DC모터", R_M1, (0.0, partlib.get("DC모터")["size"][0] / 2, 0.0))   # 새 창고의 첫 부품(앞 부품 없음, A4): 옆돌기 방향 크기의 절반 = 바닥에 놓음
PL1 = mv.plate_on(s1, "315프레임", R_F1, [(MO1, "p1", "h14"), (MO1, "p2", "h26")], hover=mv.plate_hover())   # h14 = 칸5·줄2, h26 = 칸9·줄2. 띄움은 도구 값(auto_hover 최소값은 책 시점에서 화살표 선이 서 있는 판에 모두 가려짐)
A.steps[0].cam = (-0.63, 0.97, False, None, None, None); A.steps[0].camSrc = "fit"   # 01_P axes_fit: 오차 0.89px(45점), roll 1.8°

# ── 2 ── 교재 50쪽 2: 작은기어를 315프레임 앞면(+Z) 칸8·줄2 구멍에 대고, T축을 기어 십자홀에 꽂아 판 구멍을 지나 DC모터 십자 구멍까지 끼운다.
#   책: 초록 링 2개(판 칸8·줄2 h23, 작은기어 십자홀 h1), 화살표 선 한 직선(T축 → 기어 → 판). 격자 02_P 로 판 링 8.06칸 2.15줄. 모터 cross 연결점이 h23 바로 뒤.
#   기어 자리 = 판 구멍 끝면에 몸통이 닿게(place_rest, G21), T축 = 기어 구멍에 attach(작은기어는 머리가 기어 위에 남게 도구가 올림, K0). 띄움은 auto_hover(기어 먼저·T축 바깥).
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = ("[교재 2] 작은기어를 315프레임 가운데 구멍(8번째·가운데 줄) 앞에 대고, T축을 기어와 판 구멍에 차례로 지나 DC모터 십자 구멍까지 끼워요. T축의 둥근 머리가 바깥이에요."
           + s2.note[s2.note.index("\n▣"):])
GE1 = s2.place_rest("작은기어", euler_to_R([90, 0, 0]), "h1", PL1, "h23", (0, 0, 1), dir=[0, 0, 1], joinOrder=1,
                    arrowFrom={"name": "315프레임", "hole": "h23", "myHole": "h1", "step": 1})   # 책의 둘째 선: 판 구멍(h23) → 작은기어 십자홀. 구멍끼리라 맞물림 화살표가 없어 뷰어의 기존 arrowFrom(교재의 구멍→구멍 안내). 기어에는 손 안내점(marks)을 적지 않는다(mates 화면은 DB 연결점으로 그림)
TS1 = s2.attach("T축", euler_to_R([-90, 0, 0]), {"p1": (GE1, "h1")}, joinOrder=2, horizontal=True)   # 머리(모델 −y) = +Z 바깥, 십자 끝(+y) = −Z 모터 쪽. horizontal: 눕힌 T축(접시 머리 위 검사 제외)
A.steps[1].cam = (-0.53, 1.05, False, None, None, None); A.steps[1].camSrc = "fit"   # 02_P axes_fit: 오차 0.30px(45점), roll 0.5°

# ── 3 ── 교재 51쪽 3: 2단블록 둘(눕혀서 긴 쪽 좌우)과 3단블록 하나(세워서)의 뒤쪽 돌기를 315프레임 앞면(+Z) 구멍에 끼운다.
#   책: 초록 링 6개 — 위 2단블록 → 칸4·5 줄1(h10·h13), 아래 2단블록 → 칸4·5 줄3(h12·h15), 3단블록 → 칸15 줄1·줄3(h43·h45). 격자 03_P 로 확인(칸4·줄1 링만 화살촉에 가려 눈으로 읽음).
#   2단블록: 돌기 면(±z)이 앞뒤, 끝 돌기(±x)가 좌우, 구멍이 위아래 = 모델 그대로. 3단블록: 끝 돌기가 위아래, 돌기 면이 앞뒤, 구멍 면이 좌우.
#   3단블록 가운데 돌기(p6)도 칸15·줄2(h44)에 들어가지만 책은 화살표를 그리지 않는다(skipMates). 1~14번은 "2개 만들기" — 첫 벌만.
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = ("[교재 3] 2단블록 두 개는 눕혀서 315프레임 앞면의 4·5번째 구멍(윗줄·아랫줄)에, 3단블록 하나는 세워서 오른쪽 끝(15번째) 구멍에 돌기를 끼워요."
           + s3.note[s3.note.index("\n▣"):])
R_B2 = np.eye(3)                                                                  # 2단블록 모델 그대로: 긴 쪽 X, 돌기 면 ±Z, 구멍 ±Y
R_B3 = orient("3단블록", {"돌기면 +x": "위", "돌기면 +z": "+Z"})                       # 3단블록 세움: p1 위·p2 아래, 돌기 면 ±Z, 구멍 ±X
B2U = mv.pegs_into(s3, "2단블록", R_B2, PL1, ["h10", "h13"], pegs=["p6", "p5"])
B2D = mv.pegs_into(s3, "2단블록", R_B2, PL1, ["h12", "h15"], pegs=["p6", "p5"])
B3R = mv.pegs_into(s3, "3단블록", R_B3, PL1, ["h43", "h44", "h45"], pegs=["p7", "p6", "p8"], skipMates=["3단블록.p6"])
A.steps[2].cam = (-0.63, 1.07, False, None, None, None); A.steps[2].camSrc = "fit"   # 03_P axes_fit: 오차 0.76px(45점), roll -0.3°

# ── 4 ── 교재 51쪽 4: 큰기어를 315프레임 앞면(+Z) 칸11·줄2 구멍에 대고, T축을 기어 가운데 십자홀(h3)에 꽂아 판 구멍을 지나게 끼운다.
#   책: 초록 링 2개(판 칸11·줄2 h32, 큰기어 가운데 홀), 화살표 선 한 직선(T축 → 기어 → 판). 격자 04_P cellmap 링 11.10칸 2.03줄. 작은기어(칸8)와 30mm = 맞물림.
#   2번과 같은 방식: 기어 = place_rest + arrowFrom(판 h32 → 기어 h3), T축 = 기어에 attach(큰기어는 머리가 기어 면과 같다, K0). 1~14번은 "2개 만들기" — 첫 벌만.
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = ("[교재 4] 큰기어를 315프레임 가운데 줄의 11번째 구멍 앞에 대고, T축을 기어 가운데 구멍과 판 구멍에 차례로 끼워요. T축의 둥근 머리가 바깥이에요."
           + s4.note[s4.note.index("\n▣"):])
GE2 = s4.place_rest("큰기어", euler_to_R([90, 0, 0]), "h3", PL1, "h32", (0, 0, 1), dir=[0, 0, 1], joinOrder=1,
                    arrowFrom={"name": "315프레임", "hole": "h32", "myHole": "h3", "step": 1})
TS2 = s4.attach("T축", euler_to_R([-90, 0, 0]), {"p1": (GE2, "h3")}, joinOrder=2, horizontal=True)   # 머리(모델 −y) = +Z 바깥, 십자 끝(+y) = −Z 판 쪽
A.steps[3].cam = (-0.62, 1.10, False, None, None, None); A.steps[3].camSrc = "fit"   # 04_P mkfit3d: 평균 1.19px(12점), roll -0.7°

# ── 5 ── 교재 51쪽 5(번호표 4 + 반대로 돌리기): 판 뒤(−Z)로 나온 4번 T축 끝에 작은기어를 판에 닿게 끼우고, 그 바깥에 부시를 끼운다.
#   책: 초록 링 3개(판 칸11·줄2 구멍의 T축 밑동, 작은기어 십자홀, 부시 홀), 선 하나가 부시 → 기어 → T축 끝(화살촉). 뒤에서 보면 3단블록(칸15)이 왼쪽 끝, 링은 왼쪽에서 5번째 = 칸11.
#   작은기어 = mv.on_shaft(T축 −z 끝, against=판), 부시 = mv.on_shaft(같은 끝, against=작은기어, 좁은 쪽이 기어·판 쪽 G5). 1~14번은 "2개 만들기" — 첫 벌만.
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = ("[교재 5] 반대로 돌려서, 판 뒤로 나온 T축에 작은기어를 끼우고 그 바깥에 빨간 부시를 끼워요. 부시의 좁은 쪽이 기어 쪽이에요."
           + s5.note[s5.note.index("\n▣"):])
GE3 = mv.on_shaft(s5, "작은기어", TS2, "-z", R=euler_to_R([90, 0, 0]), against=PL1, joinOrder=1)
BU1 = mv.on_shaft(s5, "부시", TS2, "-z", against=GE3, joinOrder=2)
A.steps[4].cam = (2.64, 1.02, False, None, None, None); A.steps[4].camSrc = "fit"   # 05_P mkfit3d: 평균 2.15px(16점), roll -2.8° — 뒤(−Z)에서 본 모습

# ── 6 ── 교재 51쪽 6(창고 2, 새 벽 판 세트 — 1~5번은 hideMade): 회색 37프레임(3×7)에 리벳 2개(칸4 줄1·줄3), 검은 39프레임(3×9)을 칸1 줄1·줄3 으로 얹고 8볼트(39 칸4·줄2 → 37 칸7·줄2)를 위에서, 너트를 아래에서.
#   책: 초록 링 4개(39 칸1 줄1·줄3, 리벳 자리 37 칸4 줄1·줄3), 노랑 링 2개(39 칸4·줄2, 37 칸7·줄2). 격자 06_P·06_U. 39 칸1 = 37 칸4(37 이 왼쪽으로 3칸 — 7번 책과 같다). 줄1 = 먼 쪽(−Z). 1~14번은 "2개 만들기" — 첫 벌만.
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = ("[교재 6] 회색 37프레임의 4번째 칸 윗줄·아랫줄에 리벳 2개를 끼우고, 검은 39프레임의 첫 칸 두 구멍을 얹어요. 8볼트를 검은 판 4번째 칸 가운데 줄에서 회색 판까지 지나 아래에서 너트로 조여요."
           + s6.note[s6.note.index("\n▣"):])
R_FL = orient("37프레임", {"홀면 +y": "위"})                         # 눕힌 판: 칸 +X, 줄1 이 먼 쪽(−Z)
PL6 = s6.place("37프레임", R_FL, (0.0, partlib.get("37프레임")["size"][1] / 2, 0.0))   # 새 창고(2)의 첫 부품(A4): 판 두께의 절반 = 바닥에 놓음
RV6, PU6 = mv.rivet_join(s6, PL6, [(4, 1), (4, 3)], "39프레임", R_FL, [(1, 1), (1, 3)])
BO6 = s6.attach("8볼트", np.eye(3), {"p1": (PU6, "홀면 +y 열4·줄2")})   # 8볼트: 위에서 검은 39프레임 칸4·줄2(= 37 칸7·줄2) 구멍으로
BO6.extra["joinOrder"] = 3   # 떠 있는 39프레임(joinOrder 2)보다 나중 — auto_hover 가 39 띄움 바깥으로 계산(5_부품사전 볼트, speedbike 10번)
NT6 = s6.attach("너트", np.eye(3), {"p1": (PL6, "홀면 -y 열7·줄2")})   # 너트: 37프레임 아래에서 몸통이 구멍으로 올라온다(G3 — 볼트와 같은 회전)
A.steps[5].cam = (-0.40, 0.67, False, None, None, None); A.steps[5].camSrc = "fit"   # 06_P axes_fit: 오차 0.59px(21점), roll 1.9°

# ── 7 ── 교재 51쪽 7(창고 2, 6번 벽 판에 이어 붙임): 39프레임 아래에서 올라오는 리벳 4개(39 칸5·칸8 의 줄1·줄3)에 회색 35프레임(3×5)을 아래에서 받는다.
#   책: 초록 링 8개(39 윗면 4개 = 칸5 줄1·줄3, 칸8 줄1·줄3 / 35 의 리벳 밑동 4개 = 칸1·칸4 의 줄1·줄3), 선 4개(39 구멍 → 리벳). 격자 07_P(39) cellmap 링 5.19칸 1.04줄·4.84칸 2.93줄·8.18칸 1.11줄·8.14칸 3.11줄.
#   35 칸1 = 39 칸5 → 35 는 39 칸5~9 아래, 왼쪽의 37(39 칸-2~4)과 같은 층에서 맞닿는다. 책은 리벳이 35 에 꽂힌 모습이지만 리벳은 결합 전(G1)이라 39 아래에 띄운다. 1~14번은 "2개 만들기" — 첫 벌만.
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = ("[교재 7] 회색 35프레임에 리벳 4개(1번째·4번째 칸의 윗줄·아랫줄)를 끼워, 검은 39프레임의 5번째·8번째 칸 구멍에 아래에서 붙여요."
           + s7.note[s7.note.index("\n▣"):])
RV7 = mv.rivets(s7, PU6, [(5, 1), (5, 3), (8, 1), (8, 3)], face="-y", R=euler_to_R([180, 0, 0]))   # 리벳을 뒤집어 '돌기면 -y 1' 이 39 아랫면 구멍으로 올라간다
P35 = mv.plate_on_rivets(s7, "35프레임", R_FL, RV7, [(1, 1), (1, 3), (4, 1), (4, 3)], face="+y")   # 35 윗면 구멍이 리벳의 다른 끝을 받는다(결합 전·joinOrder 2)
A.steps[6].cam = (-0.36, 0.91, False, None, None, None); A.steps[6].camSrc = "fit"   # 07_P(infer_grid) axes_fit: roll -0.1°

# ── 9 ── 교재 52쪽 9(창고 2, 새 바퀴 세트 — 1~8번은 hideMade): 세운 축(65) 위에 작은바퀴를 끼우고 그 위에 부시.
#   책: 아래부터 축 · 작은바퀴 · 부시가 한 줄로 떠 있고 초록 링 2개(부시 구멍 윗면, 바퀴 가운데 구멍), 화살표 선 한 줄이 부시 → 바퀴 → 축 위 끝. 바퀴의 살 창이 보이는 면이 부시 쪽 = 구멍 h3(열린 살 창 면, 모델 −y)이 위,
#   부시는 넓은 테두리가 위(바깥)·좁은 쪽이 바퀴 쪽(G5, mv.on_shaft). 오른쪽 위 완성 그림: 축이 부시 위로 조금, 아래로 길게. 1~14번은 "2개 만들기" — 첫 벌만.
#   축 길이 방향 자리(G21): 부시 위로 나오는 길이는 책에 숫자가 없어 부품 두께로 계산 — 10번에 바퀴가 벽 바깥면(39+35+3단블록+315)에 닿고 11번 큰기어+부시가 315 뒤에서 축 안쪽 끝과 평평해진다고 둔 값. 10번 작업 때 11번 책을 카메라로 풀어(16점 평균 1.9px) 대조: 바퀴 윤곽 위 끝 높이는 벽에 닿은 위치와 맞고(가로는 구별 안 됨) 축 안쪽 끝은 계산(315 뒷면에서 14.5)보다 약 1mm 더 나온 것으로 보임(측정 오차 범위) → 값 그대로.
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = ("[교재 9] 새로 시작해요. 축을 세우고 작은바퀴를 살이 보이는 면이 위로 가게 끼운 뒤, 그 위에 빨간 부시를 끼워요. 부시의 좁은 쪽이 바퀴 쪽이에요."
           + s9.note[s9.note.index("\n▣"):])
_sz9 = lambda n, i=1: float(partlib.get(n)["size"][i])
_WB9 = _sz9("작은바퀴") + _sz9("부시")
_TIP9 = _sz9("축") - _WB9 - (_sz9("39프레임") + _sz9("35프레임") + _sz9("3단블록", 2) - 2 * partlib.get("3단블록")["pegs"][2]["len"] + _sz9("315프레임")) - (_sz9("큰기어") + _sz9("부시"))   # 축이 부시 위로 나오는 길이
AX9 = s9.place("축", np.eye(3), (0.0, _sz9("축") / 2, 0.0))   # 새 창고의 첫 부품(A4): 바닥에 세움
WH9 = s9.recv("작은바퀴", rot_x(180), {"h3": (AX9, "p1")}, dir=[0.0, 1.0, 0.0], joinOrder=1)   # 축 아래 끝 자리에 끼운 뒤
mv.slide_end(AX9, UP, float(WH9.p[1]) + _sz9("작은바퀴") / 2 + _sz9("부시") + _TIP9)   # G21: 축만 길이 방향으로 옮겨 위 끝을 맞춘다
_dy9 = np.array(UP, float) * (float(AX9.p[1]) - _sz9("축") / 2); AX9.p = AX9.p - _dy9; WH9.p = WH9.p - _dy9   # 두 부품을 같이 내려 축 아래 끝을 바닥(y 0)에(계산값)
_tip9 = AX9.p + np.array(UP, float) * _sz9("축") / 2
_f9 = min(_sz9("작은바퀴") / 2, float(WH9.hole("h3")["len"]) / 2 + 2.5)   # asmlib recv(against=) 와 같은 식: 촉은 자기 구멍 길이 안쪽, 링(촉 − thick/2)은 구멍 가운데
WH9.extra.update({"marks": [rnd(_tip9)], "thick": 2 * _f9,
                  "faceMarks": [rnd(WH9.hole("h3")["pos"] + np.array(UP, float) * _f9)],   # 화살표 촉 = 바퀴 h3 위(자기 구멍 연결점), 꼬리 = 옮긴 축 위 끝(DB 돌기 끝) — mantis 37 방식
                  "hover": round(float(_tip9[1] - (WH9.p[1] - _sz9("작은바퀴") / 2)) + hovercheck.HOVER + hovercheck.MIN_GAP, 1)})   # 바퀴 아랫면이 축 위 끝보다 도구 값(HOVER+MIN_GAP) 위 — MIN_GAP 만이면 책 시점에서 축 끝·화살표가 바퀴에 가린다(composefit 풀이의 책 간격 약 29)
BU9 = mv.on_shaft(s9, "부시", AX9, "+y", against=WH9, joinOrder=2)
A.steps[8].cam = (0.0, 0.90, False, None, None, None); A.steps[8].camSrc = "eye"   # ⚠ 판 없음: composefit(refs/avoider/09_compose.json, 띄움 간격 자유) 평균 2.83·최대 7.09px(fov 20) 미달 → 그 풀이의 θ 0·φ 0.90 을 씀

mv.auto_hover(A)
_wb6 =BO6.peg("p1"); BO6.extra["pegDepth"] = round(float(np.array(BO6.extra["dir"], float) @ (np.array(BO6.extra["marks"][0], float) - _wb6["pos"])) + _wb6["len"] / 2, 3)   # 8볼트는 두 장을 꿰는 돌기 — 화살표 꼬리가 떠 있는 나사 끝에 오도록(speedbike 10번과 같은 식, 손 숫자 아님)
TS1.extra["hover"] = GE1.extra["hover"] + mv.plate_hover()   # 2번: auto_hover 값(T축 길이+20)이면 십자 끝이 띄운 작은기어 속에 묻혀 T축→기어 화살표가 안 보인다 — 기어 띄움 + 도구 값(plate_hover), 손 숫자 없음
GE2.extra["hover"] = mv.plate_hover()   # 4번: auto_hover 값이면 판 구멍 → 큰기어 선이 지름 큰 기어에 거의 다 가려진다 — 도구 값(plate_hover)
TS2.extra["hover"] = GE2.extra["hover"] + mv.plate_hover()   # 4번: 2번과 같은 이유(T축 → 큰기어 화살표가 보이게)
mv.recenter_set(A, [1], slot=1, follow=[2, 3, 4, 5])   # 이동량은 1번 세트로만 계산(1번 저장값 그대로), 2~5번 부품은 같은 만큼 따라간다
PU6.extra["hover"] = mv.plate_hover() + hovercheck.HOVER   # 6번: plate_hover(42)·+MIN_GAP(52) 이면 띄운 39프레임이 책 시점에서 띄운 뒤 리벳을 가린다 — 도구 값 둘의 합(리벳 기본 띄움만큼 더)
BO6.extra["hover"] = PU6.extra["hover"] + hovercheck.HOVER   # 6번: 8볼트가 띄운 39프레임 위에 떠 보이게(책 노랑 선)
NT6.extra["hover"] = mv.plate_hover()   # 6번: auto_hover 값(24)이면 너트가 37프레임에 가려 안 보인다 — 도구 값(plate_hover)
mv.recenter_set(A, [6], slot=2, follow=[7])   # 창고 2의 벽 판 세트(6번)를 화면 가운데로(A4) — 이어 붙이는 7번은 같은 만큼 따라간다
for _r in RV7: _r.extra["hover"] = mv.plate_hover()   # 7번: 리벳 기본 띄움(22)이면 뒤 리벳이 39프레임에 가린다 — 6번과 같은 도구 값(plate_hover)만큼 39 아래로
P35.extra["hover"] = mv.plate_hover() + (mv.plate_hover() - hovercheck.HOVER)   # 7번: 35프레임은 띄운 리벳보다 리벳 길이+최소 간격(plate_hover − 기본 띄움)만큼 더 아래(G12)

# ── 8 ── 교재 51쪽 8(번호표 '5 + 7'): 창고 2의 6·7번 벽 판(번호표 7)을 세워 창고 1의 5번 몸(번호표 5) 앞면(+Z) 블록 돌기에 끼운다. 새 부품 없음(합치는 번호).
#   책: 초록 링 — 블록 돌기 6개(위·아래 2단블록 앞돌기 2개씩, 3단블록 앞돌기 위·아래)와 벽 판 구멍 6개, 화살표 6개(벽 판 구멍 → 돌기). 3단블록 가운데 돌기는 링·화살표 없음.
#   벽 판 자세: 39 윗면(리벳·볼트 머리, 책에서 보이는 면)이 바깥 +Z, 줄1 이 위, 칸 +X. 37 칸1·칸2 줄1·3 ↔ 2단블록 돌기(315 칸4·5), 35 칸5(=39 칸9 아래) 줄1·3 ↔ 3단블록(315 칸15).
#   위치는 37 칸1·줄1 구멍(h1) ← 위 2단블록 돌기 p3 결합(merge_shift)에서 계산하고, 나머지 다섯 쌍이 같이 맞는지 assert 로 확인한다(손 좌표 없음).
s8 = SKEL[7]; s8.kw["madeNoPart"] = True   # 새 부품 없음(noPart 유지) — 05_조립 197줄
s8.note = ("[교재 8] 7번에서 만든 벽 판을 세워서, 5번 몸 앞의 2단블록 돌기 4개와 3단블록 위·아래 돌기에 끼워요. 주황 리벳과 나사 머리가 바깥이에요."
           + s8.note[s8.note.index("\n▣"):])
R8 = euler_to_R([90, 0, 0])   # 눕힌 벽 판을 세움: 윗면(+y) → +Z, 줄1(−z) → 위, 칸 +X 그대로
_pv8 = np.array(PL6.hole("h1")["pos"], float)
_sh8 = -merge_shift(B2U, "p3", Part(PL6.n, R8 @ PL6.R, R8 @ (PL6.p - _pv8) + _pv8, s8, {}), "h1")
G8 = A.group("7번 벽 판(창고 2)", [PL6, *RV6, PU6, BO6, NT6, *RV7, P35])
_PAIR8 = {id(PL6): [(B2U, "p3", "h1"), (B2U, "p4", "h4"), (B2D, "p3", "h3"), (B2D, "p4", "h6")], id(P35): [(B3R, "p3", "h13"), (B3R, "p5", "h15")]}
def _tip8(b, p):
    g = b.peg(p); return rnd(g["pos"] + g["dir"] * g["len"] / 2)
s8.move_made(G8, R8, pivot=_pv8, shift=tuple(float(v) for v in _sh8), dir=[0, 0, 1], hover=mv.plate_hover(), group="8번 벽 판",
             marks={k: [_tip8(b, p) for b, p, _h in v] for k, v in _PAIR8.items()}, recv=[PL6, P35])
for _q in (PL6, P35):
    for _b, _p, _h in _PAIR8[id(_q)]:
        assert np.linalg.norm(np.array(_q.hole(_h)["pos"], float) - np.array(_b.peg(_p)["pos"], float)) < 0.6, (_q.n, _h, _b.n, _p, _q.hole(_h)["pos"], _b.peg(_p)["pos"])
A.steps[7].cam = (0.41, 0.99, False, None, None, None); A.steps[7].camSrc = "fit"   # 08_P(mkfit3d, 5번 몸 연결점 8개): 평균 1.94·최대 4.13px, roll 2.8°
# ── 10 ── 교재 52쪽 10: 창고 2의 9번 바퀴 세트를 눕혀, 창고 1 몸의 벽 판 39프레임 바깥 면 칸8·줄2(= 315프레임 칸14·줄2) 구멍에 축을 끼운다. 새 부품 없음(합치는 번호).
#   책: 초록 링 1개(39 앞면, 오른쪽 끝에서 둘째 칸 가운데 줄 — 격자 10_P cellmap 8.02칸 2.24줄), 화살표 1개(축 안쪽 끝 → 링). 바퀴 살 창 면(9번에서 위)·부시·축 끝이 바깥(+Z).
#   위치 = 축이 구멍 중심선, 바퀴 안쪽 면이 39 바깥 면에 닿음(리벳 머리는 판 면과 같은 높이). 이때 축 안쪽 끝은 315 뒷면에서 11번 큰기어+부시 두께만큼 나온다(9번 _TIP9 계산, 11번 책 대조는 읽기 표 판단과정).
s10 = SKEL[9]; s10.kw["madeNoPart"] = True   # 새 부품 없음(noPart 유지) — 05_조립 197줄
s10.note = ("[교재 10] 9번에서 만든 바퀴 세트를 눕혀서, 긴 축을 검은 벽 판의 오른쪽에서 두 번째 칸 가운데 줄 구멍에 끼워요. 부시가 바깥이에요."
            + s10.note[s10.note.index("\n▣"):])
R10 = euler_to_R([90, 0, 0])   # 세운 바퀴 세트를 눕힘: 위(+y, 부시 쪽) → +Z 바깥
_Z = np.array((0.0, 0.0, 1.0)); _pv10 = np.array(AX9.p, float)
_h10 = PU6.hole("h23")   # 39 칸8·줄2
_face10 = np.array(_h10["pos"], float) + _Z * _h10["len"] / 2
_to10 = lambda pt: R10 @ (np.array(pt, float) - _pv10) + _pv10
_sh10 = _face10 - _to10(WH9.p - np.array(UP, float) * _sz9("작은바퀴") / 2)   # 바퀴 안쪽 면 가운데 → 구멍 바깥 면
_dep10 = float(_face10[2] - (_to10(AX9.p - np.array(UP, float) * _sz9("축") / 2) + _sh10)[2])   # 축이 39 바깥 면 안쪽으로 들어가는 길이
AX9.extra["pegDepth"] = round(_dep10, 3)   # 화살표 꼬리 = 떠 있는 축 안쪽 끝(speedbike 10번·6번 볼트와 같은 식)
s10.move_made(A.group("9번 바퀴 세트(창고 2)", [AX9, WH9, BU9]), R10, pivot=_pv10, shift=tuple(float(v) for v in _sh10), dir=[0, 0, 1],
              hover=round(_dep10 + mv.plate_hover(), 3), group="10번 바퀴 세트", marks={id(_q): [rnd(_face10)] for _q in (AX9,)})   # 안내점 = 39 h23 바깥 면(연결점에서 계산 — 8번과 같은 모양)
for _p_, _h_ in ((PU6, "h23"), (PL1, "h41")):   # 축이 39 칸8·줄2 와 315 칸14·줄2 구멍 중심선을 지난다
    assert np.linalg.norm((np.array(_p_.hole(_h_)["pos"], float) - AX9.p)[:2]) < 0.6, (_p_.n, _h_, _p_.hole(_h_)["pos"], AX9.p)
A.steps[9].cam = (0.53, 1.05, False, None, None, None); A.steps[9].camSrc = "fit"   # 10_P(39 앞면) axes_fit: 오차 1.25px(27점), roll -0.7°
# ── 11 ── 교재 52쪽 11(번호표 10 + 반대로 돌리기): 뒤(−Z)에서 본다. 315프레임 뒷면 칸14·줄2 밖으로 나온 9번 축의 안쪽 끝에 큰기어를 판에 닿게 끼우고, 그 바깥에 부시.
#   책: 초록 링 3개(판 칸14·줄2 구멍의 축 밑동 — 격자 11_P 2칸·2줄, 큰기어 가운데 홀, 부시 홀), 선 하나가 부시 → 큰기어 → 축 끝(화살촉은 축 끝). 왼쪽 끝 3단블록(칸15), 칸11 의 5번 작은기어·부시, 오른쪽 DC모터 뒷면.
#   큰기어(칸14)와 5번 작은기어(칸11)는 30mm = 맞물림. 축은 10번에 옮겨진 부품이라 hostPose=True. 1~14번은 "2개 만들기" — 첫 벌만.
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = ("[교재 11] 반대로 돌려서, 판 뒤로 나온 긴 축 끝에 큰기어를 끼우고 그 바깥에 빨간 부시를 끼워요. 부시의 좁은 쪽이 기어 쪽이에요."
            + s11.note[s11.note.index("\n▣"):])
GE4 = mv.on_shaft(s11, "큰기어", AX9, "-z", R=euler_to_R([90, 0, 0]), against=PL1, hole="h3", joinOrder=1, hostPose=True)
BU10 = mv.on_shaft(s11, "부시", AX9, "-z", against=GE4, joinOrder=2, hostPose=True)
GE4.extra["hover"] = mv.plate_hover() + hovercheck.HOVER; BU10.extra["hover"] = GE4.extra["hover"] + mv.plate_hover()   # 이 블록은 위 auto_hover 뒤(10번 move_made 가 끝나야 축 자리가 정해짐). plate_hover(+MIN_GAP)만이면 책 시점에서 큰기어가 축 끝 화살촉을 가려 도구 값 HOVER 를 더함(6번 39프레임과 같은 합), 부시는 그 바깥에 plate_hover 더(손 숫자 없음)
A.steps[10].cam = (2.70, 1.09, False, None, None, None); A.steps[10].camSrc = "fit"   # 11_P axes_fit: 오차 1.07px(18점), roll -2.9° — 뒤(−Z)에서 본 모습
# ── 12 ── 교재 52쪽 12: 315프레임 오른쪽 끝(칸15) 3단블록의 바깥 옆면(+X) 구멍 셋에 리벳 3개를 꽂고, 긴 115프레임(1×15)을 세워 가운데 구멍 7·8·9번째를 리벳에 끼운다.
#   책: 초록 링 6개(3단블록 구멍의 리벳 밑동 3, 115프레임 구멍 3 = 위에서 7·8·9번째, 위·아래에 6칸씩), 화살표 3개(115 구멍 → 리벳). 카메라는 +X·−Z 쪽(큰기어가 앞, 바퀴가 뒤).
#   115프레임 자세 = 3단블록과 같은 회전(긴 쪽 위아래, 구멍이 ±X). 책은 리벳이 블록에 꽂힌 모습이지만 리벳은 결합 전(G1)이라 블록 밖에 띄운다. 1~14번은 "2개 만들기" — 첫 벌만.
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.note = ("[교재 12] 앞에 붙인 3단블록의 바깥 옆면 구멍 세 곳에 리벳 3개를 끼우고, 긴 115프레임을 세워서 가운데 세 구멍(위에서 7·8·9번째)을 리벳에 끼워요."
            + s12.note[s12.note.index("\n▣"):])
RV12 = mv.rivets(s12, B3R, ["h1", "h2", "h3"], R=euler_to_R([0, 0, -90]))   # 리벳 축을 X 로: '돌기면 -y 1' 이 블록 +X 면 구멍(h1 아래·h2 가운데·h3 위)으로
P115 = mv.plate_on_rivets(s12, "115프레임", R_B3, RV12, ["h7", "h8", "h9"], faceFromHole=True)   # h7 아래 ↔ 블록 h1. 띄움은 도구 값(plate_hover) — auto_hover 줄 뒤의 블록
A.steps[11].cam = (2.24, 1.16, False, None, None, None); A.steps[11].camSrc = "fit"   # 12_P mkfit3d: 평균 1.70·최대 4.05px(14점), roll 0.3°
# ── 13 ── 교재 52쪽 13: 세운 115프레임의 바깥 면(+X) 구멍 1·5·11·15번째에 리벳 4개를 꽂고, 빨간 15프레임(1×5) 둘을 양 끝 구멍으로 위·아래에 끼운다.
#   책: 초록 링 8개(115 리벳 밑동 4 = 위에서 1·5·11·15번째, 15프레임 끝 구멍 4), 화살표 4개(15프레임 구멍 → 리벳). 7~9번째에는 12번 리벳 끝이 보인다. 카메라는 12번과 같은 +X·−Z 쪽.
#   15프레임 자세 = 115프레임과 같은 회전(긴 쪽 위아래, 구멍 ±X). 모델 h1 이 아래라 위 15프레임 = 115 h11·h15, 아래 = h1·h5(위아래 대칭). 1~14번은 "2개 만들기" — 첫 벌만.
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = ("[교재 13] 긴 115프레임의 바깥 면에 리벳 4개(위에서 1·5·11·15번째 구멍)를 끼우고, 빨간 15프레임 두 개를 위와 아래에 각각 양 끝 구멍으로 끼워요."
            + s13.note[s13.note.index("\n▣"):])
RV13 = mv.rivets(s13, P115, ["h11", "h15", "h1", "h5"], R=euler_to_R([0, 0, -90]))   # 12번과 같은 리벳 자세(축 X, '돌기면 -y 1' 이 115 +X 면 구멍으로)
P15U = mv.plate_on_rivets(s13, "15프레임", R_B3, RV13[:2], ["h1", "h5"], faceFromHole=True)   # 위: h1 ← 115 h11 리벳, h5 ← h15. 띄움은 도구 값(plate_hover) — auto_hover 줄 뒤의 블록
P15D = mv.plate_on_rivets(s13, "15프레임", R_B3, RV13[2:], ["h1", "h5"], faceFromHole=True)   # 아래: h1 ← 115 h1 리벳, h5 ← h5
A.steps[12].cam = (2.22, 1.16, False, None, None, None); A.steps[12].camSrc = "fit"   # 13_P mkfit3d: 평균 1.85·최대 3.22px(16점), roll 1.3°
# ── 14 ── 교재 52쪽 14: 315프레임 뒷면(−Z)의 −X 끝(전선 쪽) 칸1·칸2 의 윗줄·아랫줄에 2단블록 둘(눕혀서 긴 쪽 좌우)의 +Z 돌기를 끼운다. "1~14번까지 2개 만들기" — 둘째 벌은 여기서 복사해 창고 2 에 보관.
#   책: 초록 링 4개(315 뒷면 칸1·칸2 의 줄1·줄3), 화살표 4개(블록 → 구멍). 격자 14_P(mkfit3d) cellmap 링 = 칸1·2 줄1·3. 카메라는 −X·−Z 쪽(모터 뒷면과 전선 쪽이 보이고 큰기어·115 막대가 왼쪽).
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.note = ("[교재 14] 2단블록 두 개를 눕혀서, 검은 315프레임 뒷면의 모터 전선 쪽 끝 첫째·둘째 칸 윗줄과 아랫줄 구멍에 돌기를 끼워요. 여기까지(1~14번) 똑같이 한 벌 더 만들어요."
            + s14.note[s14.note.index("\n▣"):])
B2U14 = mv.pegs_into(s14, "2단블록", R_B2, PL1, ["h1", "h4"], pegs=["p3", "p4"])   # 위: p3(−X) → 칸1·줄1, p4 → 칸2·줄1 (뒤에서 끼움)
B2D14 = mv.pegs_into(s14, "2단블록", R_B2, PL1, ["h3", "h6"], pegs=["p3", "p4"])   # 아래: 칸1·줄3, 칸2·줄3
for _q in (B2U14, B2D14): _q.extra["hover"] = mv.plate_hover()   # 이 블록은 auto_hover 줄 뒤 — 도구 값(손 숫자 없음)
A.steps[13].cam = (-2.35, 1.31, False, None, None, None); A.steps[13].camSrc = "fit"   # 14_P mkfit3d: 평균 2.08·최대 3.90px(14점), roll -1.9°
# "1~14번까지 2개 만들기"(A3): 한 벌만 만들고 둘째 벌은 복사해 창고 2 에 보관, 15번에서 꺼낸다(mantis 4번·bowling 35번 방식)
_G14 = Group("그룹 1", [_q for _q in A.parts if _q.step.index <= 14])
_zext = [(float(_q.p[2]) - float(np.abs(_q.R[2]) @ np.array(_q.conn["size"], float)) / 2, float(_q.p[2]) + float(np.abs(_q.R[2]) @ np.array(_q.conn["size"], float)) / 2) for _q in _G14.parts]
_SH14 = np.eye(3)[2] * (max(_b for _a, _b in _zext) - min(_a for _a, _b in _zext) + hovercheck.MIN_GAP)   # 보관 거리 = 한 벌의 앞뒤(Z) 폭 + 도구 최소 간격(계산값). 기본 300 이면 복사본이 보이는 15번부터 화면 중심이 +173 벗어난다(center). 15번 블록(아래)에서 책 자리로 옮긴다
CP14 = s14.copy_to_slot(_G14, 2, "그룹 2", until=15, shift=tuple(float(_v) for _v in _SH14))
for _c, _o in zip(CP14.parts, _G14.parts):   # copy_to_slot 는 move_made 로 옮기기 전 자세(_base)를 복사하므로(8·10번에 합친 부품) 지금 자세로 덮어쓴다(bowling 35번)
    _c.p = np.array(_o.p, float) + _SH14; _c.R = np.array(_o.R, float).copy()
# ── 15 ── 교재 53쪽 15: 창고 2의 둘째 벌(14번 복사본)을 길이 축(X)으로 180° 돌려 첫 벌 옆(−Z)에 모터끼리 마주 보게 놓고, 회색 37프레임(3×7)을 두 DC모터 윗돌기 4개에 얹는다.
#   책: 초록 링 8개(37 구멍 4 = 칸2·칸6 × 줄1·줄3, 모터 윗돌기 4), 화살표 4개(37 구멍 → 모터 돌기). 두 벌을 합치는 화살표는 없다. 카메라는 +X(115 막대 쪽) 위에서 본 모습.
#   둘째 벌 자세 = 회전(거울 아님): 두 벌 모두 115 막대가 +X, 바퀴 바깥, 모터 안쪽. 부품 배치가 판 가운데 줄에 위아래 대칭이고 DC모터는 양 옆면(±x)에 같은 자리 돌기가 둘씩이라 180° 돌리면 책 15 의 두 벌과 같다.
#   자리(손값 0): 첫 벌 모터 p5·p6 ← 37 칸2(h4·h6), 돌린 둘째 벌 모터 윗돌기 p3·p4 → 37 칸6(h16·h18). 이동량 = 첫 벌 p5 자리 + 37 의 h4→h16 간격 − 돌린 둘째 벌 p3 자리(연결점 계산, 모터 등 사이 틈 4mm 가 여기서 나온다).
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.note = ("[교재 15] 하나 더 만들어 둔 조립품을 돌려서 첫째 것 옆에 모터끼리 마주 보게 놓고, 회색 37프레임을 두 모터의 윗돌기 4개에 끼워요. 두 쪽 모두 긴 막대가 앞, 바퀴가 바깥이에요."
            + s15.note[s15.note.index("\n▣"):])
MO1B = CP14.parts[_G14.parts.index(MO1)]   # 둘째 벌의 DC모터(복사본)
R37_15 = rot_y(90)   # 눕힌 37: 칸 → −Z(칸1 이 첫 벌 쪽 +Z), 줄1 → −X(먼 쪽)
R15 = rot_x(180)
_hl = {_c["id"]: np.array(_c["pos"], float) for _c in partlib.get("37프레임")["holes"]}
_pv15 = np.array(MO1B.p, float)
_sh15 = (MO1.peg("p5")["pos"] + R37_15 @ (_hl["h16"] - _hl["h4"])) - (R15 @ (MO1B.peg("p3")["pos"] - _pv15) + _pv15)
s15.move_made(CP14, R15, pivot=_pv15, shift=tuple(float(_v) for _v in _sh15), hover=0.01, group="15번 둘째 벌(창고 2)", noGuide=True)   # 책에 합치는 화살표 없음(G1b) — 처음부터 제자리
P37_15 = s15.recv("37프레임", R37_15, {"h4": (MO1, "p5"), "h6": (MO1, "p6"), "h16": (MO1B, "p3"), "h18": (MO1B, "p4")}, hostPose=True, joinOrder=1)
P37_15.extra["hover"] = mv.plate_hover()   # 이 블록은 auto_hover 줄 뒤 — 도구 값(손 숫자 없음)
for _m, _pg, _h in ((MO1, "p5", "h4"), (MO1, "p6", "h6"), (MO1B, "p3", "h16"), (MO1B, "p4", "h18")):
    assert np.linalg.norm((P37_15.hole(_h)["pos"] - _m.peg(_pg)["pos"])[[0, 2]]) < 0.6 and _m.peg(_pg)["dir"][1] > 0.98, (_m.n, _pg, _h, P37_15.hole(_h)["pos"], _m.peg(_pg)["pos"])
A.steps[14].cam = (1.12, 0.79, False, None, None, None); A.steps[14].camSrc = "fit"   # 15_Q mkfit3d(두 벌 모델 연결점 19개): 평균 1.51·최대 4.19px, roll 0.8°
# ── 16 ── 교재 53쪽 16(왼쪽 위 '15 뒤집기'): 15번 조립품을 길이 축(X)으로 180° 뒤집어, 모터 반대 옆면 돌기 4개가 위로 온다. 회색 37프레임(3×7)과 검은 27프레임(2×7)을 눕혀 얹는다.
#   책: 새 판 위 초록 링 4개(37 = 칸2·칸6 가운데 줄2, 27 = 칸2·칸6 가까운 줄2), 모터 윗돌기 링 4개, 화살표 4개(판 → 돌기). 27 이 뒤(전선 쪽 −X) 돌기 줄, 37 이 앞(+X) 돌기 줄. 격자 16_P(37)·16_Q(27) cellmap.
#   뒤집기 = A.meta xform(16번부터 화면 전체, mantis·speedbike 방식). 새 부품은 뒤집기 전 좌표(스크립트)에서 모터의 아래 돌기에 받는다(화면에서는 위). 회전축 = 두 모터 가운데(계산값). 15번 37프레임은 뒤집으면 아래로 간다.
#   ⚠ 이 xform 은 17번부터에도 이어진다 — 17번(창고 2 새 세트)·18번(몸 세우기) 작업 때 그 번호의 xform 항목을 목록에 덧붙인다.
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.note = ("[교재 16] 15번 조립품을 뒤집어서 두 모터의 반대쪽 돌기가 위로 오게 해요. 뒤(전선 쪽) 돌기 두 개에는 검은 27프레임을, 앞 돌기 두 개에는 회색 37프레임을 가운데 줄로 끼워요."
            + s16.note[s16.note.index("\n▣"):])
M16 = rot_x(180)
_c16 = (np.array(MO1.p, float) + np.array(MO1B.p, float)) / 2   # 뒤집는 축이 지나는 점 = 두 모터 가운데(계산값)
A.meta["xform"] = {"at": 16, "m": [[float(round(v)) for v in row] for row in M16], "t": rnd(_c16 - M16 @ _c16)}
R16 = M16.T @ rot_y(90)   # 화면에서 15번 37 과 같은 자세(긴 쪽 ±Z, 칸1 이 +Z, 줄1 이 먼 쪽 −X)
P37_16 = s16.recv("37프레임", R16, {"h5": (MO1B, "p6"), "h17": (MO1, "p4")}, hostPose=True, joinOrder=1)   # 칸2·줄2, 칸6·줄2 ← 앞 돌기(화면 x 0)
P27_16 = s16.recv("27프레임", R16, {"h4": (MO1B, "p5"), "h12": (MO1, "p3")}, hostPose=True, joinOrder=1)   # 칸2·줄2, 칸6·줄2 ← 뒤 돌기(화면 x −20)
P37_16.extra["hover"] = mv.plate_hover()   # 이 블록은 auto_hover 줄 뒤 — 도구 값(손 숫자 없음)
P27_16.extra["hover"] = mv.plate_hover() + hovercheck.HOVER   # 책 16: 검은 27 이 회색 37 보다 높이 떠 있음(화살표 선 길이 책 약 190px 대 140px) — 같은 높이면 두 판이 한 장처럼 붙어 보인다. 도구 값 둘의 합(6번 39프레임과 같은 방식)
for _q, _pairs in ((P37_16, ((MO1B, "p6", "h5"), (MO1, "p4", "h17"))), (P27_16, ((MO1B, "p5", "h4"), (MO1, "p3", "h12")))):
    for _m, _pg, _h in _pairs:
        assert np.linalg.norm((_q.hole(_h)["pos"] - _m.peg(_pg)["pos"])[[0, 2]]) < 0.6 and _m.peg(_pg)["dir"][1] < -0.98, (_q.n, _h, _m.n, _pg, _q.hole(_h)["pos"], _m.peg(_pg)["pos"])
A.steps[15].cam = (0.92, 0.79, False, None, None, None); A.steps[15].camSrc = "fit"   # 16_M mkfit3d(뒤집은 화면 좌표 연결점 16개): 평균 2.19·최대 4.12px, roll -1.1°
# ── 17 ── 교재 53쪽 17(창고 2, 새 팔 두 개 — 1~16번은 hideMade): 눕힌 검은 29프레임(2×9) 두 장의 오른쪽 끝(칸9) 두 줄에 리벳 2개씩, 그 위에 흰 2열브라켓("긴 쪽"을 끝에서 아래로)을 얹고, 칸8 에 8볼트(위)·너트(아래).
#   책: 팔마다 초록 링 4(판 칸9 줄1·줄2 의 리벳 밑동, 브라켓 구멍 2) + 노랑 링 2(브라켓 구멍, 판 칸8), 화살표 선 초록 2·노랑 1. 격자 17_P(가까운 팔) cellmap 링 9.23칸 = 칸9.
#   두 팔은 거울 배치: 먼 팔(−Z)은 8볼트가 칸8·줄1, 가까운 팔(+Z)은 칸8·줄2. 브라켓 빈 구멍은 안쪽(칸8) 의 다른 줄. 책이 두 벌을 함께 그려 여기서 둘 다 만든다(speedbike 27 방식).
#   브라켓 자세: 짧은 쪽(모델 z 얇은 판, 구멍 h5~h8)이 위 수평, 긴 쪽(h1~h4)이 판 끝(+X) 바깥에서 아래로. h5·h6(모서리 쪽 열) ← 칸9 리벳, h7·h8(안쪽 열) = 칸8.
#   16번 뒤집기 xform 은 몸에만 해당 — 17번 항목(그대로, 변환 없음)을 목록에 덧붙인다. ⚠ 이 항목은 18번 이후에도 걸리므로 18번 작업 때 몸 세우기 항목을 덧붙인다.
s17 = SKEL[16]; s17.kw.pop("noPart", None)
s17.note = ("[교재 17] 새로 시작해요. 검은 29프레임 2장의 오른쪽 끝 두 구멍에 리벳 4개를 나눠 끼우고, 흰 2열브라켓을 긴 쪽이 끝에서 아래로 가게 얹어요. 8볼트를 끝에서 두 번째 칸에 위에서 끼우고 아래에서 너트로 조여요(두 팔은 볼트 줄이 서로 반대)."
            + s17.note[s17.note.index("\n▣"):])
A.meta["xform"] = [A.meta["xform"], {"at": 17, "m": [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]], "t": [0.0, 0.0, 0.0]}]
R29 = orient("29프레임", {"홀면 +y": "위"})                           # 눕힌 판: 칸 +X, 줄1 이 먼 쪽(−Z)
R_BK17 = orient("2열브라켓", {"홀면 +z": "아래", "홀면 +y": "-X"})      # 짧은 쪽이 위 수평, 긴 쪽이 +X 끝에서 아래로
import os as _os17
_cf17 = [json.load(open(_os17.path.join(_d, "refs", "avoider", _f), encoding="utf-8"))["pts"] for _f in ("17_compose.json", "17_spec3d.json")]   # 책 17 두 팔 간격 = composefit 풀이(두 파일의 그룹 U 첫 점 차이, 평균 2.29px) — 숫자를 옮겨 적지 않는다
_i17 = next(_i for _i, _q in enumerate(_cf17[0]) if _q.get("group") == "U")
_SH17 = np.array(_cf17[1][_i17][0], float) - np.array(_cf17[0][_i17]["p"], float)
PL17 = [s17.place("29프레임", R29, (0.0, partlib.get("29프레임")["size"][1] / 2, 0.0))]   # 새 창고(2)의 첫 부품 = 가까운 팔(A4)
PL17.append(s17.place_next("29프레임", R29, "홀면 +y 열1·줄1", PL17[0], "홀면 +y 열1·줄1", tuple(float(_v) for _v in _SH17)))   # 먼 팔
RV17, BK17, BO17, NT17 = [], [], [], []
for _pl, _brow, _bh in ((PL17[0], 2, "h8"), (PL17[1], 1, "h7")):
    _rv = mv.rivets(s17, _pl, [(9, 1), (9, 2)])
    _bk = mv.plate_on_rivets(s17, "2열브라켓", R_BK17, _rv, ["h5", "h6"], faceFromHole=True)
    _bo = s17.attach("8볼트", np.eye(3), {"p1": (_bk, _bh)}); _bo.extra["joinOrder"] = 3   # 떠 있는 브라켓(joinOrder 2)보다 나중
    _nt = s17.attach("너트", np.eye(3), {"p1": (_pl, "홀면 -y 열8·줄%d" % _brow)})
    assert np.linalg.norm((_bk.hole(_bh)["pos"] - _pl.hole("h%d" % (14 + _brow))["pos"])[[0, 2]]) < 0.6, (_bh, _bk.hole(_bh)["pos"])
    RV17 += _rv; BK17.append(_bk); BO17.append(_bo); NT17.append(_nt)
for _q in BK17: _q.extra["hover"] = mv.plate_hover() + hovercheck.HOVER   # 이 블록은 auto_hover 줄 뒤 — 도구 값(6번 39프레임과 같은 합)
for _bo in BO17:
    _bo.extra["hover"] = BK17[0].extra["hover"] + hovercheck.HOVER
    _wb17 = _bo.peg("p1"); _bo.extra["pegDepth"] = round(float(np.array(_bo.extra["dir"], float) @ (np.array(_bo.extra["marks"][0], float) - _wb17["pos"])) + _wb17["len"] / 2, 3)   # 두 장을 꿰는 돌기 — 화살표 꼬리가 떠 있는 나사 끝(6번과 같은 식)
for _q in NT17: _q.extra["hover"] = mv.plate_hover()   # 6번과 같은 도구 값
mv.recenter_set(A, [17], slot=2)   # 창고 2의 새 팔 세트를 화면 가운데로(A4)
A.steps[16].cam = (-0.67, 0.78, False, None, None, None); A.steps[16].camSrc = "fit"   # 17_P axes_fit: 오차 0.53px(18점), roll -3.9°
# ── 18 ── 교재 53쪽 18(합치는 번호): 창고 2의 17번 팔 두 개를 창고 1의 몸(16번까지)에 얹는다. 몸은 바퀴를 아래로 세운 모습. 새 부품 없음.
#   책: 팔마다 판 위 초록 링 2개(29프레임 안쪽 줄의 끝에서 1·3번째 칸)와 블록 윗돌기 링, 화살표 2개(판 구멍 → 돌기). 브라켓 쪽이 앞. 8볼트는 두 팔 모두 바깥 줄.
#   세우기 = xform at 18(스크립트 +X → 화면 아래, −Y → 앞 +Z, +Z → 왼쪽 +X: 완성 사진 방향선 refs/avoider/00_1.jpg 의 앞 +Z·왼쪽 +X. 16번의 27(전선 쪽·위)·37(아래)이 앞면 = 완성 사진 앞면의 검정·회색 판).
#   받는 돌기 = 3번 2단블록(둘째 벌은 14번 복사본)의 전선 쪽(−X, 화면 위) 끝 돌기 p2 — 벌마다 두 블록(뒤·앞). 가까운 팔(17번 +Z 쪽 PL17[0], 볼트 줄2) → 화면 오른쪽 몸(−X, 둘째 벌), 먼 팔(PL17[1], 볼트 줄1) → 화면 왼쪽 몸(+X, 첫 벌): 두 팔 모두 볼트가 바깥 줄, 돌기는 안쪽 줄에 들어간다.
#   위치는 1번째 칸 구멍 ← 뒤 블록 돌기(merge_shift)에서 계산하고 3번째 칸 ← 앞 블록 돌기는 assert(손 좌표 없음).
#   ⚠ 이 xform 은 19번 이후에도 걸린다 — 21~25번(창고 2 머리)은 그 번호의 항목을 목록에 덧붙이고, 26번에서 다시 세우는 항목을 덧붙인다.
s18 = SKEL[17]; s18.kw["madeNoPart"] = True   # 새 부품 없음(noPart 유지) — 05_조립 197줄
s18.note = ("[교재 18] 몸을 바퀴가 아래로 가게 세워요. 17번에서 만든 팔 두 개를 흰 브라켓이 앞으로 가게 하여, 검은 판 뒤쪽 첫째·셋째 칸의 안쪽 구멍을 양옆 블록의 윗돌기에 끼워요. 8볼트는 바깥쪽 줄이에요."
            + s18.note[s18.note.index("\n▣"):])
M18 = np.array([[0.0, 0.0, 1.0], [-1.0, 0.0, 0.0], [0.0, -1.0, 0.0]])   # 화면 = M18 · 스크립트
R18 = M18.T @ rot_y(-90)   # 17번 팔(칸 +X = 브라켓, 위 +Y) → 화면에서 브라켓이 앞(+Z), 위 +Y
B2U_B, B2D_B = (CP14.parts[_G14.parts.index(_q)] for _q in (B2U, B2D))   # 둘째 벌의 3번 2단블록(복사본)
_UP18 = tuple(float(_v) for _v in M18.T @ np.array((0.0, 1.0, 0.0)))   # 화면 위 → 스크립트 방향
for _i, _row, _back, _front in ((0, 1, B2D_B, B2U_B), (1, 2, B2U, B2D)):   # (팔, 안쪽 줄, 뒤(+Y) 블록, 앞(−Y) 블록)
    _pl = PL17[_i]; _pv = np.array(_pl.p, float)
    _h1, _h3 = "h%d" % _row, "h%d" % (4 + _row)   # 29프레임 h(칸,줄) = (칸−1)×2+줄
    _sh = -merge_shift(_back, "p2", Part(_pl.n, R18 @ _pl.R, _pv, s18, {}), _h1)
    _grp = [_pl, *RV17[2 * _i:2 * _i + 2], BK17[_i], BO17[_i], NT17[_i]]
    s18.move_made(A.group("17번 팔 %d(창고 2)" % (_i + 1), _grp), R18, pivot=_pv, shift=tuple(float(_v) for _v in _sh), dir=list(_UP18), hover=mv.plate_hover(),
                  group="18번 팔 %d" % (_i + 1), marks="auto", recv=[_pl])   # 안내점 = 결합에서 계산(join_marks: 29 구멍에 들어오는 블록 돌기 끝)
    for _b, _h in ((_back, _h1), (_front, _h3)):
        assert np.linalg.norm(np.array(_pl.hole(_h)["pos"], float) - np.array(_b.peg("p2")["pos"], float)) < 0.6 and float(np.array(_b.peg("p2")["dir"]) @ np.array(_UP18)) > 0.98, (_pl.n, _h, _b.n, _pl.hole(_h)["pos"], _b.peg("p2")["pos"])
_ys18 = [float(_q.p[1]) + _s * float(np.abs(_q.R[1]) @ np.array(_q.conn["size"], float)) / 2 for _q in A.parts for _s in (-1, 1)]
_zs18 = [float(_q.p[2]) + _s * float(np.abs(_q.R[2]) @ np.array(_q.conn["size"], float)) / 2 for _q in A.parts for _s in (-1, 1)]
_xmax18 = max(float(_q.p[0]) + float(np.abs(_q.R[0]) @ np.array(_q.conn["size"], float)) / 2 for _q in A.parts)   # 세우면 화면 아래가 되는 쪽(스크립트 +X) 끝
A.meta["xform"] = A.meta["xform"] + [{"at": 18, "m": M18.tolist(), "t": rnd((-(min(_zs18) + max(_zs18)) / 2, _xmax18, (min(_ys18) + max(_ys18)) / 2))}]   # t = 좌우·앞뒤 가운데를 원점에, 맨 아래를 바닥(y 0)에(모두 계산값)
A.steps[17].cam = (-0.86, 0.97, False, None, None, None); A.steps[17].camSrc = "fit"   # 18_M mkfit3d(팔 판 링·블록 돌기 밑동 링·브라켓 구멍 14점, refs/avoider/18_spec3d.json): 평균 2.06·최대 3.46px, roll 1.0°
# ── 19 ── 교재 53쪽 19: 양옆 벽 위로 솟은 14번 2단블록 4개의 앞면(앞 블록 둘)·뒷면(뒤 블록 둘) 구멍 2개씩에 리벳 8개, 그 위로 검은 27프레임(2×7) 2장을 앞과 뒤에서 끼운다.
#   책: 앞 블록의 리벳 4개 밑동 링 + 앞 판의 빈 링 4(칸1·7 × 줄1·2), 뒤 판에는 리벳 4개가 판 쪽에 링과 함께 그려짐, 화살표 8. 격자 19_P(앞 판)·19_U(뒤 판) cellmap 링 = 칸1·7 줄1·2. 리벳은 G1 대로 네 곳 모두 결합 전(띄움).
#   블록: 화면 오른쪽(-X) 벽 = 14번 둘째 벌 복사본, 왼쪽(+X) = 첫 벌. 앞(+Z) 블록 = 첫 벌 B2D14·둘째 벌 B2U14 복사본, 뒤 = 첫 벌 B2U14·둘째 벌 B2D14 복사본. 판 칸1 = -X, 칸7 = +X(열 간격 60 = 두 벽 블록 구멍 간격).
#   새 부품은 세우기 전(스크립트) 좌표에서 블록 구멍 id 로 결합 — 화면 방향은 18번 xform(M18)으로 적는다.
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.note = ("[교재 19] 양옆 위로 솟은 2단블록의 앞면과 뒷면 구멍에 리벳을 두 개씩(모두 8개) 끼우고, 검은 27프레임 두 장을 앞과 뒤에서 양 끝 구멍으로 끼워 두 벽을 이어요."
            + s19.note[s19.note.index("\n▣"):])
_cp14 = lambda _q: CP14.parts[_G14.parts.index(_q)]
PL19 = []
for _ang, _blocks, _holes in ((90, (_cp14(B2U14), B2D14), ("h1", "h2", "h13", "h14")),      # 앞 판: 줄1 이 위
                              (-90, (_cp14(B2D14), B2U14), ("h2", "h1", "h14", "h13"))):    # 뒤 판: 줄2 가 위
    _Rv = M18.T @ rot_x(_ang)                      # 리벳 '+y' 와 판 '+y' = 블록 바깥쪽(앞 +Z / 뒤 -Z)
    _rv = [_r for _b in _blocks for _r in mv.rivets(s19, _b, ["h1", "h2"], R=_Rv, hostPose=True)]   # -X 블록 위·아래, +X 블록 위·아래
    _pl = mv.plate_on_rivets(s19, "27프레임", _Rv, _rv, list(_holes), faceFromHole=True)           # 띄움은 도구 값(plate_hover) — auto_hover 줄 뒤의 블록
    _out = np.array(_Rv, float) @ np.array((0.0, 1.0, 0.0))
    for _r, _h in zip(_rv, _holes):
        _d = _pl.hole(_h)["pos"] - _r.peg("p2")["pos"]
        assert np.linalg.norm(_d - _out * float(_d @ _out)) < 0.6, (_pl.n, _h, _pl.hole(_h)["pos"], _r.peg("p2")["pos"])
    PL19.append(_pl)
A.steps[18].cam = (-0.73, 1.15, False, None, None, None); A.steps[18].camSrc = "fit"   # 19_P mkfit3d(블록 윗돌기 4·브라켓 구멍 8·앞 판 링 4, refs/avoider/19_spec3d.json): 평균 1.18·최대 2.61px, roll 0.3°
# ── 20 ── 교재 53쪽 20: 위로 솟은 14번 2단블록 4개의 윗돌기에 검은 39프레임(3×9) 한 장을 눕혀 위에서 끼운다.
#   책: 판 위 초록 링 4개(칸2·칸8 × 줄1·줄3 = h4·h6·h22·h24), 블록 윗돌기 밑동 링 4개, 화살표 4개(판 구멍 → 돌기). 줄1 = 뒤(-Z), 칸1 = 로봇 오른쪽(-X). 가운데 줄·나머지 구멍은 비움. 칸 간격 6 = 60mm = 두 벽 블록 구멍 x ±30, 줄 간격 2 = 20mm = 앞뒤 블록 간격.
#   새 부품은 세우기 전(스크립트) 좌표에서 블록 돌기 id 로 받는다 — 화면 방향은 18번 xform(M18)으로 적는다(19번과 같은 방식). 위치는 h4 ← 오른쪽 뒤 블록 돌기에서 계산, 나머지 셋은 assert(손 좌표 없음).
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.note = ("[교재 20] 검은 39프레임을 눕혀서, 위로 솟은 2단블록 네 개의 윗돌기에 위에서 끼워요. 양 끝에서 둘째 칸의 앞줄과 뒷줄 구멍이에요."
            + s20.note[s20.note.index("\n▣"):])
_LK20 = {"h4": (_cp14(B2D14), "p2"), "h6": (_cp14(B2U14), "p2"), "h22": (B2U14, "p2"), "h24": (B2D14, "p2")}   # 오른쪽 뒤·앞, 왼쪽 뒤·앞
P39_20 = s20.recv("39프레임", M18.T, _LK20, hostPose=True, joinOrder=1)
P39_20.extra["hover"] = mv.plate_hover()   # 이 블록은 auto_hover 줄 뒤 — 도구 값(손 숫자 없음)
for _h, (_b, _pg) in _LK20.items():
    _d = P39_20.hole(_h)["pos"] - _b.peg(_pg)["pos"]; _a = _b.peg(_pg)["dir"]
    assert np.linalg.norm(_d - _a * float(_d @ _a)) < 0.6 and float((M18 @ _a)[1]) > 0.98, (_h, _b.n, P39_20.hole(_h)["pos"], _b.peg(_pg)["pos"])
A.steps[19].cam = (-0.63, 0.85, False, None, None, None); A.steps[19].camSrc = "fit"   # 20_P mkfit3d(블록 윗돌기 4·브라켓 윗면 구멍 4·앞 판 리벳 4·새 판 링 4, refs/avoider/20_spec3d.json): 평균 2.11·최대 4.15px, roll 1.2°
# ── 21 ── 교재 54쪽 21(창고 2, 새 머리 세트 — 1~20번은 hideMade): 눕힌 검은 37프레임(3×7) 두 장의 칸3·칸7(칸1 = 왼쪽 아래 끝) × 줄1·줄3 에 리벳 4개씩, 그 위에 3단블록 4개를 눕혀(긴 쪽 = 판의 3줄 방향, 구멍 위아래) 양 끝 구멍 h1·h3 으로 받는다.
#   책: 판마다 리벳 밑동 초록 링 4개 + 블록 끝 구멍 링 4개, 화살표 4개(블록 → 리벳). 격자 21_P(왼쪽 판)·21_U(오른쪽 판) cellmap 링 = 칸3·칸7 × 줄1·3. 두 판은 같은 방향(둘 다 책에 그려져 있어 여기서 둘 다 만든다).
#   블록은 앞뒤·좌우·위아래 대칭(p1/p2, 옆돌기 3+3, 구멍 3)이라 긴 쪽·구멍 축만 정하면 자세가 정해진다. 두 판 간격 = composefit 21_compose → 21_spec3d 그룹 U 이동(17번 방식, 손 숫자 없음).
#   xform: 18번 몸 세우기는 머리에 걸리면 안 되므로 at 21 = 그대로(단위 행렬). 26~30번 뼈대는 지금까지처럼 18번 값(at 26 = 18번 항목 복사)을 둔다 — 26번 작업 때 다시 정한다.
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.note = ("[교재 21] 새로 시작해요. 검은 37프레임 2장에 리벳을 4개씩(모두 8개), 한쪽 끝에서 3번째와 7번째 칸의 앞줄·뒷줄 구멍에 끼워요. 3단블록 4개를 눕혀서 양 끝 구멍을 리벳에 끼워요."
            + s21.note[s21.note.index("\n▣"):])
_X18 = A.meta["xform"][-1]
A.meta["xform"] = A.meta["xform"] + [{"at": 21, "m": [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]], "t": [0.0, 0.0, 0.0]}, {**_X18, "at": 26}]
_cf21 = [json.load(open(_os17.path.join(_os17.path.dirname(mv.__file__), "refs", "avoider", _f), encoding="utf-8"))["pts"] for _f in ("21_compose.json", "21_spec3d.json")]   # 책 21 두 판 간격 = composefit 풀이(평균 1.06px)
_i21 = next(_i for _i, _q in enumerate(_cf21[0]) if _q.get("group") == "U")
_SH21 = np.array(_cf21[1][_i21][0], float) - np.array(_cf21[0][_i21]["p"], float)
PL21 = [s21.place("37프레임", R_FL, (0.0, partlib.get("37프레임")["size"][1] / 2, 0.0))]   # 새 창고(2)의 첫 부품 = 왼쪽 판(A4)
PL21.append(s21.place_next("37프레임", R_FL, "홀면 +y 열1·줄1", PL21[0], "홀면 +y 열1·줄1", tuple(float(_v) for _v in _SH21)))   # 오른쪽 판
R_B21 = rot_y(90)   # 눕힌 3단블록: 긴 쪽(모델 x) = 판의 줄 방향(h1 → 앞 +Z 줄3, h3 → 뒤 -Z 줄1), 구멍 축 위아래
RV21, B21 = [], []
for _pl in PL21:
    for _c in (3, 7):
        _rv = mv.rivets(s21, _pl, [(_c, 3), (_c, 1)])
        _b = mv.plate_on_rivets(s21, "3단블록", R_B21, _rv, ["h1", "h3"], faceFromHole=True)   # 띄움은 도구 값(plate_hover) — auto_hover 줄 뒤의 블록
        for _r, _h in zip(_rv, ("h1", "h3")):
            assert np.linalg.norm((_b.hole(_h)["pos"] - _r.peg("p2")["pos"])[[0, 2]]) < 0.6, (_b.n, _h, _b.hole(_h)["pos"], _r.peg("p2")["pos"])
        RV21 += _rv; B21.append(_b)
mv.recenter_set(A, [21], slot=2)   # 창고 2의 머리 세트를 화면 가운데로(A4)
A.steps[20].cam = (-0.44, 0.70, False, None, None, None); A.steps[20].camSrc = "fit"   # 21_M mkfit3d(두 판 holefit 구멍 27점, refs/avoider/21_spec3d.json): 평균 1.06·최대 2.27px, roll -1.6°
# ── 22 ── 교재 54쪽 22: 21번의 두 벌(판+리벳 4+3단블록 2)을 블록이 안쪽을 보게 마주 세워, 눕힌 흰 59프레임(5×9)의 네 모서리 구멍(h1·h5·h41·h45)에 블록 아래 끝 돌기를 끼운다.
#   책: 59 네 모서리 초록 링 4개, 화살표 4개(블록 아래 끝 돌기 → 링). 리벳은 두 판의 바깥 면, 판의 두 칸 넘침(칸1·2)은 두 벽 모두 같은 쪽(59 의 줄1 쪽 = 먼 쪽).
#   세우기: 두 벌 모두 칸 +X → +Z(칸7 블록이 가까운 모서리), 블록 면(+Y) → 안쪽(왼벽 +X, 오른벽 -X) — 회전만(거울 아님). 위치 = 59 를 바닥에 눕힌 자리의 모서리 구멍에 아래 돌기를 맞춘 merge_shift 계산값(손 좌표 없음), 59 는 네 돌기에서 recv 로 받아 같은 자리인지 assert.
s22 = SKEL[21]; s22.kw.pop("noPart", None)
s22.note = ("[교재 22] 21번에서 만든 두 개를 리벳이 바깥에 보이게 마주 세워서, 3단블록의 아래 끝 돌기를 흰 59프레임의 네 모서리 구멍에 끼워요."
            + s22.note[s22.note.index("\n▣"):])
_TF22 = Part("59프레임", R_FL, (0.0, partlib.get("59프레임")["size"][1] / 2, 0.0), s22, {})   # 59 를 바닥 가운데에 눕힌 자리(계산 기준 — 아래 recv 결과와 같은지 assert)
_G22 = []
for _i, _cols, _holes in ((0, (np.array((0.0, 0.0, 1.0)), np.array((1.0, 0.0, 0.0))), ("h1", "h5")),      # 왼벽: 칸 → +Z, 블록 면 → +X
                          (1, (np.array((0.0, 0.0, 1.0)), np.array((-1.0, 0.0, 0.0))), ("h41", "h45"))):  # 오른벽: 칸 → +Z, 블록 면 → -X
    _Rg = np.column_stack([_cols[0], _cols[1], np.cross(_cols[0], _cols[1])])   # 세운 회전 = [칸 방향, 블록 면 방향, 줄 방향(오른손)]
    _pl = PL21[_i]; _blk = B21[2 * _i:2 * _i + 2]; _pv = np.array(_pl.p, float)
    _tmp = [Part(_b.n, _Rg @ _b.R, _Rg @ (_b.p - _pv) + _pv, s22, {}) for _b in _blk]
    _low = [next(_g for _g in ("p1", "p2") if _t.peg(_g)["dir"][1] < -0.98) for _t in _tmp]   # 아래를 향한 끝 돌기
    _shs = [merge_shift(_t, _g, _TF22, _h) for _t, _g, _h in zip(_tmp, _low, _holes)]
    assert np.linalg.norm(_shs[0] - _shs[1]) < 0.6, _shs
    _mk = {id(_b): join_marks(Part(_t.n, _t.R, _t.p + _shs[0], s22, {}), [_TF22]) for _b, _t in zip(_blk, _tmp)}   # 안내점 = 59 구멍 입구(결합 계산)
    _G22.append((_i, _Rg, _pv, _shs[0], _mk, [_pl, *RV21[4 * _i:4 * _i + 4], *_blk], list(zip(_holes, _blk, _low))))
for _i, _Rg, _pv, _sh, _mk, _parts, _lk in _G22:
    s22.move_made(A.group("21번 머리 %d" % (_i + 1), _parts), _Rg, pivot=_pv, shift=tuple(float(_v) for _v in _sh), dir=[0, 1, 0], hover=mv.plate_hover(),
                  group="22번 벽 %d" % (_i + 1), marks=_mk)
P59_22 = s22.recv("59프레임", R_FL, {_h: (_b, _g) for _x in _G22 for _h, _b, _g in _x[6]}, hostPose=True, noGuide=True, hover=0.01)   # 받는 바닥판 — 책에서 움직이지 않는다(화살표는 위 move_made 의 4개)
assert np.linalg.norm(np.array(P59_22.p, float) - _TF22.p) < 0.6, (P59_22.p, _TF22.p)
A.steps[21].cam = (-0.74, 0.75, False, None, None, None); A.steps[21].camSrc = "fit"   # 22_P mkfit3d(59 모서리 링 4·왼벽 바깥 리벳 4·블록 윗돌기 4, 벽 띄움 42mm 훑어 맞춤, refs/avoider/22_spec3d.json): 평균 2.05·최대 3.30px, roll -0.7°
# ── 23 ── 교재 54쪽 23: 흰 59프레임(5×9) 한 장을 눕혀, 22번 두 벽의 3단블록 네 개의 윗돌기에 네 모서리 구멍(h1·h5·h41·h45)으로 위에서 끼운다.
#   책: 새 판 네 모서리 초록 링 4개, 블록 윗돌기 밑동 링 4개, 화살표 4개(판 구멍 → 돌기). 격자 23_U(새 판) = 9칸 × 5줄. 바닥 59 와 같은 방향(R_FL, 줄1 = 먼 -Z).
#   돌기 id = 22번에서 아래(바닥 59)에 꽂은 돌기의 반대쪽 끝 돌기. 위치는 h1 돌기에서 계산, 나머지 셋은 assert(손 좌표 없음).
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.note = ("[교재 23] 흰 59프레임 한 장을 눕혀서, 3단블록 네 개의 윗돌기에 위에서 끼워요. 판의 네 모서리 구멍이에요."
            + s23.note[s23.note.index("\n▣"):])
_LK23 = {_h: (_b, {"p1": "p2", "p2": "p1"}[_g]) for _x in _G22 for _h, _b, _g in _x[6]}
P59_23 = s23.recv("59프레임", R_FL, _LK23, hostPose=True, joinOrder=1)
P59_23.extra["hover"] = mv.plate_hover()   # 이 블록은 auto_hover 줄 뒤 — 도구 값(손 숫자 없음)
for _h, (_b, _pg) in _LK23.items():
    _d = P59_23.hole(_h)["pos"] - _b.peg(_pg)["pos"]; _a = _b.peg(_pg)["dir"]
    assert np.linalg.norm(_d - _a * float(_d @ _a)) < 0.6 and float(_a[1]) > 0.98, (_h, _b.n, P59_23.hole(_h)["pos"], _b.peg(_pg)["pos"])
A.steps[22].cam = (-0.66, 0.71, False, None, None, None); A.steps[22].camSrc = "fit"   # 23_U mkfit3d(새 59 모서리 링 4·블록 윗돌기 밑동 링 3·왼벽 바깥 리벳 4, 판 띄움 42mm 를 훑어 맞춤 = plate_hover, refs/avoider/23_spec3d.json): 평균 1.25·최대 3.63px, roll -0.5°
# ── 24 ── 교재 54쪽 24: 23번에서 덮은 흰 59프레임 윗면에 리벳 3개 · 빨간 15프레임(1×5) 1 · 눈블록(흰 둥근 원판) 2.
#   책에는 화살표가 없고 다 꽂은 모습이다 — 리벳은 늘 결합 전(G1)이라 새 부품을 모두 띄워 보인다(hover 는 도구 값).
#   칸(59 윗면, 칸1 = -X, 줄1 = 먼 -Z): 15프레임 = 줄5 의 칸3~칸7(양 끝 구멍에 리벳), 가운데 리벳 = 칸5·줄3, 눈블록 = 칸3·줄2 와 칸7·줄2. 책 확대에서 모서리 구멍 4곳으로 편 칸 좌표와 25번 책·완성 사진으로 확인.
#   눈블록은 연결점이 돌기 p1(모델 +y) 하나 — rot_x(180) 으로 돌기를 아래(판 구멍), 원판을 위(바깥)로.
s24 = SKEL[23]; s24.kw.pop("noPart", None)
s24.note = ("[교재 24] 덮은 흰 59프레임 위에 꾸며요. 먼저 앞줄의 3번째·7번째 구멍에 리벳을 꽂고 그 위에 15프레임을 끼워요. 나머지 리벳은 판 한가운데 구멍에 꽂아 코를 만들고, 눈블록 2개는 둘째 줄의 3번째·7번째 구멍에 끼워요."
            + s24.note[s24.note.index("\n▣"):])
RV24 = mv.rivets(s24, P59_23, [(3, 5), (7, 5), (5, 3)])   # 앞 둘 = 15프레임용, 마지막 = 가운데(코) 리벳
P15_24 = mv.plate_on_rivets(s24, "15프레임", R_FL, RV24[:2], ["h1", "h5"], faceFromHole=True)   # 띄움은 도구 값(plate_hover) — auto_hover 줄 뒤의 블록
RV24[2].extra["openEnd"] = True   # 가운데 리벳은 책이 한쪽 끝만 꽂아 둔다(코 — 위에 얹는 부품 없음, 25번·완성 사진 같음)
assert np.linalg.norm((P15_24.hole("h5")["pos"] - RV24[1].peg("p2")["pos"])[[0, 2]]) < 0.6, (P15_24.hole("h5")["pos"], RV24[1].peg("p2")["pos"])
EY24 = [s24.attach("눈블록", rot_x(180), {"p1": (P59_23, "홀면 +y 열%d·줄2" % _c)}, joinOrder=1) for _c in (3, 7)]
for _q in EY24: _q.extra["hover"] = mv.plate_hover()   # 도구 값(손 숫자 없음)
A.steps[23].cam = (-0.63, 0.54, False, None, None, None); A.steps[23].camSrc = "fit"   # 24_P mkfit3d(59 모서리 구멍 4·눈블록 윗면 2·15프레임 리벳 머리 2·왼벽 바깥 리벳 4, 다 꽂은 책 모습, refs/avoider/24_spec3d.json): 평균 1.59·최대 2.99px, roll 0.0°
# ── 25 ── 교재 54쪽 25: 24번까지 만든 머리를 눈이 앞을 보게 세우고(눈 판 = 앞), 윗면(블록 옆돌기 3개씩이 위로 향함)에 검은 29프레임(2×9)·39프레임(3×9)을 위에서 끼운다.
#   책: 초록 링 4개(판 양 끝 칸1·칸9 의 먼 줄 구멍 2 + 판마다 하나), 화살표 4개(판 구멍 → 위 블록 옆돌기). 뒤 판 = 29프레임(2줄) → 위 블록 뒤쪽 돌기, 앞 판 = 39프레임(3줄) → 앞쪽 돌기. 가운데 돌기는 링 없음.
#   세우기 = xform at 25: 스크립트 +Y(눈 판 = 위 59) → 화면 앞 +Z, 스크립트 −Z(15프레임 반대 = 줄1 쪽) → 화면 위. 줄 1 = 화면 뒤. 새 판은 세우기 전(스크립트) 좌표에서 블록 옆돌기(−Z 쪽) 로 받는다.
#   두 판은 서로 맞닿는다(뒤 판 줄1·2 = 뒤·가운데 돌기 높이, 앞 판 줄1~3 = 앞 돌기부터 앞으로 한 줄 반 넘침).
s25 = SKEL[24]; s25.kw.pop("noPart", None)
s25.note = ("[교재 25] 머리를 앞으로 세워요. 위에 솟은 3단블록 옆돌기에 검은 29프레임(뒤)과 39프레임(앞)을 한 장씩 위에서 끼워요. 판의 양 끝 칸의 가장 먼 줄 구멍이에요."
            + s25.note[s25.note.index("\n▣"):])
M25 = rot_x(90)   # 화면 = M25 · 스크립트 (눈 판 +Y → 앞 +Z, 줄1 쪽 −Z → 위 +Y)
_hp25 = [_q for _j in range(21, 25) for _q in A.steps[_j - 1].parts if (_q.conn or {}).get("size")]
_ex25 = np.array([[float((M25 @ np.array(_q.p, float))[_k]) + _s * float((np.abs(M25 @ np.array(_q.R, float)) @ (np.array(_q.conn["size"], float) / 2))[_k]) for _q in _hp25 for _s in (-1, 1)] for _k in range(3)])
A.meta["xform"] = A.meta["xform"] + [{"at": 25, "m": M25.tolist(), "t": rnd((-(_ex25[0].min() + _ex25[0].max()) / 2, -_ex25[1].min(), -(_ex25[2].min() + _ex25[2].max()) / 2))}]   # t = 좌우·앞뒤 가운데를 원점에, 맨 아래를 바닥에(계산값)
_pg25 = {}   # (블록 x 부호, 옆돌기 y 순서) → (블록, 돌기 id): −Z 쪽(화면 위)을 향한 옆돌기
for _b in B21:
    _lst = sorted(((float(_b.peg(_g)["pos"][1]), _g) for _g in ("p3", "p4", "p5", "p6", "p7", "p8") if float(_b.peg(_g)["dir"][2]) < -0.98 and float(_b.p[2]) < 0), key=lambda _t: _t[0])
    if _lst: _pg25[1 if float(_b.p[0]) > 0 else 0] = [(_b, _g) for _y, _g in _lst]   # 0 = 왼쪽(−X), 1 = 오른쪽(+X); 목록 = 뒤(y 작음) → 앞
assert sorted(_pg25) == [0, 1] and all(len(_v) == 3 for _v in _pg25.values()), _pg25
_LK25B = {"h1": _pg25[0][0], "h17": _pg25[1][0]}    # 29프레임: 칸1·칸9 의 줄1(먼 줄) ← 뒤쪽 돌기
_LK25F = {"h1": _pg25[0][2], "h25": _pg25[1][2]}    # 39프레임: 칸1·칸9 의 줄1(먼 줄) ← 앞쪽 돌기
P29_25 = s25.recv("29프레임", M25.T, _LK25B, hostPose=True, joinOrder=1)
P39_25 = s25.recv("39프레임", M25.T, _LK25F, hostPose=True, joinOrder=1)
for _pl, _lk in ((P29_25, _LK25B), (P39_25, _LK25F)):
    _pl.extra["hover"] = mv.plate_hover() + (hovercheck.HOVER if _pl is P29_25 else 0.0)   # 도구 값(손 숫자 없음) — 책은 뒤 판이 앞 판보다 한 층 더 높이 떠 있다(11번과 같은 방식)
    for _h, (_b, _pg) in _lk.items():
        _d = _pl.hole(_h)["pos"] - _b.peg(_pg)["pos"]; _a = _b.peg(_pg)["dir"]
        assert np.linalg.norm(_d - _a * float(_d @ _a)) < 0.6 and float((M25 @ _a)[1]) > 0.98, (_pl.n, _h, _b.n, _pl.hole(_h)["pos"], _b.peg(_pg)["pos"])
A.steps[24].cam = (-0.52, 0.84, False, None, None, None); A.steps[24].camSrc = "fit"   # 25_P mkfit3d(앞 블록 옆돌기 링 2·뒤 오른쪽 링 1·눈 원판 2·15프레임 리벳 1·왼벽 바깥 리벳 3, refs/avoider/25_spec3d.json): 평균 1.90·최대 4.33px, roll 2.1°
# ── 26 ── 교재 54쪽 26(번호표 '20 + 25'): 창고 2의 25번 머리를 창고 1의 20번 몸 맨 위 검은 39프레임 위로 옮겨, 머리 아래쪽 블록 옆돌기 4개를 39 구멍 4개에 끼운다. 새 부품 없음(합치는 번호).
#   책: 39 위 초록 링 4개(양 끝 칸1·칸9 × 줄1·줄3 = h1·h3·h25·h27), 화살표 4개(머리 아래 → 링). 25번 두 판(29·39)은 이미 꽂힌 모습.
#   머리 아래쪽 = 25번 세우기에서 아래(−Y 화면)를 보는 옆돌기 = 스크립트 +Z 쪽 블록 둘(왼·오른 벽)의 옆돌기 3개 중 양 끝 둘(20mm 간격 = 줄1·줄3).
#   자세 = 25번 머리 모습 그대로(M25) 를 26번 xform(= 18번 몸 세우기 M18)에서 같게 보이도록 R26 = M18ᵀ·M25. 위치는 첫 돌기 ↔ 39 구멍 결합(merge_shift)에서 계산하고 나머지 셋은 assert(손 좌표 없음).
s26 = SKEL[25]; s26.kw["madeNoPart"] = True   # 새 부품 없음(noPart 유지) — 05_조립 197줄
s26.note = ("[교재 26] 25번에서 만든 머리를 20번 몸 위로 옮겨, 머리 아래의 블록 돌기 네 개를 몸 맨 위 검은 39프레임의 네 모서리 구멍(양 끝 칸의 앞줄·뒷줄)에 끼워요."
            + s26.note[s26.note.index("\n▣"):])
R26 = M18.T @ M25   # 화면 = M18 · 스크립트 → 머리가 25번 화면 자세(눈이 앞, 위 = 15프레임 반대쪽) 그대로
_HEAD26 = [_q for _j in range(21, 26) for _q in A.steps[_j - 1].parts]
_bot26 = [_b for _b in B21 if float(_b.p[2]) > 0]   # 아래를 보게 되는(스크립트 +Z) 블록 둘
_pv26 = np.mean([np.array(_b.p, float) for _b in _bot26], axis=0)
_tmp26 = [Part(_b.n, R26 @ _b.R, R26 @ (np.array(_b.p, float) - _pv26) + _pv26, s26, {}) for _b in _bot26]
_pg26 = []   # (임시 블록, 원래 블록, 돌기 id) — 아래(화면 −Y)를 보는 옆돌기 중 양 끝
for _t, _b in zip(_tmp26, _bot26):
    _lst = sorted(((float((M18 @ _t.peg(_g)["pos"])[2]), _g) for _g in ("p3", "p4", "p5", "p6", "p7", "p8") if float((M18 @ _t.peg(_g)["dir"])[1]) < -0.98), key=lambda _v: _v[0])
    assert len(_lst) == 3, (_b.n, _lst)
    _pg26 += [(_t, _b, _lst[0][1]), (_t, _b, _lst[2][1])]
_key26 = lambda _v: (round(float(_v[0]), 1), round(float(_v[2]), 1))
_pg26.sort(key=lambda _e: _key26(M18 @ _e[0].peg(_e[2])["pos"]))   # 화면 (좌우, 앞뒤) 순서
_hl26 = sorted(("h1", "h3", "h25", "h27"), key=lambda _h: _key26(M18 @ P39_20.hole(_h)["pos"]))   # 39 네 모서리 구멍도 같은 순서
_sh26 = merge_shift(_pg26[0][0], _pg26[0][2], P39_20, _hl26[0])
for _e, _h in zip(_pg26, _hl26):
    _d = P39_20.hole(_h)["pos"] - (_e[0].peg(_e[2])["pos"] + _sh26); _a = _e[0].peg(_e[2])["dir"]
    assert np.linalg.norm(_d - _a * float(_d @ _a)) < 0.6 and float((M18 @ _a)[1]) < -0.98, (_h, _e[1].n, _d)   # 돌기가 구멍 중심선 위, 아래를 향함
_mk26 = {id(_b): [rnd(P39_20.hole(_h)["pos"] - _e[0].peg(_e[2])["dir"] * P39_20.hole(_h)["len"] / 2) for _e, _h in zip(_pg26, _hl26) if _e[1] is _b] for _b in _bot26}   # 안내점 = 책 링 4개(양 끝 돌기 → 39 구멍 입구, 결합 계산). 가운데 돌기도 줄2 구멍에 들어가지만 책에 링 없음
s26.move_made(A.group("25번 머리(창고 2)", _HEAD26), R26, pivot=_pv26, shift=tuple(float(_v) for _v in _sh26), dir=[float(_v) for _v in M18.T @ np.array((0.0, 1.0, 0.0))], hover=mv.plate_hover(),
              group="26번 머리", marks=_mk26)
A.steps[25].cam = (-0.46, 0.82, False, None, None, None); A.steps[25].camSrc = "fit"   # 26_P mkfit3d(39프레임 책 링 4·앞 27프레임 리벳 머리 4·머리 15프레임 리벳 머리 2·왼벽 바깥 리벳 3, refs/avoider/26_spec3d.json): 평균 2.01·최대 3.88px, roll -2.2°
# ── 27 ── 교재 55쪽 27: 몸 뒤(−Z, 머리 눈 반대쪽 = 메인보드가 붙는 쪽)를 보는 회색 37프레임(15번에서 두 모터 윗돌기에 얹은 판)의 가운데 칸(칸4)·줄1과 줄3 구멍 둘에 메인보드 아래 돌기 둘을 앞에서 끼운다. 흰 DC모터 전선은 3D 모델 없음(⚠).
#   책: 초록 링 2개(37 칸4 줄1·줄3, 세로로 한 칸 건너), 화살표 2개(메인보드 돌기 → 링). 메인보드 = 돌기 면이 판 쪽(화면 +Z), 버튼 면이 바깥(−Z), 단자(핀 헤더)가 위·노란 버튼이 아래(모델 z 쪽 = 버튼 쪽 → 화면 아래), 긴 쪽(90)이 가로.
s27 = SKEL[26]; s27.kw.pop("noPart", None)
s27.note = ("[교재 27] 메인보드의 아래 돌기 두 개를 두 모터 바깥의 회색 37프레임 가운데 칸의 첫 줄·셋째 줄 구멍에 끼워요. 노란 버튼이 바깥·아래쪽, 단자가 위쪽이에요. 흰 전선은 3D 모델이 없어요."
            + s27.note[s27.note.index("\n▣"):])
R27 = M18.T @ np.array([[-1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, -1.0, 0.0]])   # 화면 자세: 모델 +y(버튼 면) → 바깥 −Z, 모델 +z(버튼 쪽) → 아래, 모델 x → −X 를 스크립트 좌표로 바꿈
_hu27 = sorted(("h10", "h12"), key=lambda _h: -float((M18 @ P37_15.hole(_h)["pos"])[1]))   # 화면에서 위 구멍 먼저(돌기 p1 = 단자 쪽 = 위)
MB27 = mv.pegs_into(s27, "메인보드", R27, P37_15, _hu27, pegs=["p1", "p2"], hover=mv.plate_hover(), dir=(0, 1, 0))
A.steps[26].cam = (2.46, 1.35, False, None, None, None); A.steps[26].camSrc = "fit"   # 27_M mkfit3d(37프레임 바깥면 구멍 18점, 몸 뒤 −Z 쪽에서): 평균 0.85·최대 1.67px, 거울 해는 바퀴 허브 단서로 가름(6.4px 대 120px), roll -0.5°
# ── 28 ── 교재 55쪽 28: 새 부품 없음 — 메인보드 왼쪽·오른쪽 단자에 흰 DC모터 전선을 꽂는다(전선은 3D 모델이 없어 그리지 않는다, dropchecker 34·soccer 24 와 같은 방식).
s28 = SKEL[27]; s28.kw["madeNoPart"] = True   # 새 부품 없음(noPart 유지) — 05_조립 197줄
s28.note = ("[교재 28] 메인보드 왼쪽·오른쪽 단자에 DC모터의 흰 전선을 연결해요. (전선은 3D 모델이 없어 그리지 않아요.)"
            + s28.note[s28.note.index("\n▣"):])
A.steps[27].cam = (2.65, 1.16, False, None, None, None); A.steps[27].camSrc = "fit"   # 28_M mkfit3d(뒤 회색 59프레임 모서리 4점, 몸 뒤 −Z 쪽에서): 평균 1.23·최대 1.60px, 거울 해는 단서 점으로 가름(24.6px 대 98.7px)
# ── 29 ── 교재 55쪽 29: 몸 앞(눈이 보이는 쪽)에서 본다. IR센서 2개를 양팔 끝 흰 2열브라켓의 앞면 구멍(안쪽 줄 둘)에 센서마다 돌기 2개로 꽂는다. 왼쪽(화면 왼쪽) = INPUT B, 오른쪽 = INPUT A. 결합 전이라 센서는 앞으로 떠 있다.
#   책: 브라켓마다 초록 링 2개(세로 두 구멍, 안쪽 = 몸 쪽 줄), 화살표 4. 센서 = IR 창(흰 원)이 위, SENSOR 글자 면이 앞. 돌기 3개 중 위 둘(p1·p2)이 들어간다(렌즈 끝 = 모델 −z = 위, 글자·케이블 끝 = 모델 +z = 아래).
#   자세: 화면에서 모델 +y(글자 면) → 앞(+Z), −z(렌즈 쪽) → 위, 돌기(−y) → 뒤(브라켓 쪽). 두 팔은 거울 배치지만 센서는 책에서 둘 다 같은 자세(F9: 브라켓 구멍 자체가 거울이라 안쪽 줄만 고른다).
s29 = SKEL[28]; s29.kw.pop("noPart", None)
s29.note = ("[교재 29] 몸 양쪽 팔 끝의 흰 브라켓 앞면 구멍 두 개에 IR센서를 꽂아요. 센서의 렌즈(흰 원) 쪽이 위, SENSOR 글자 면이 앞이에요. 화면 왼쪽 센서는 INPUT B, 오른쪽은 INPUT A 예요."
            + s29.note[s29.note.index("\n▣"):])
R29IR = M18.T @ np.array([[1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, 1.0, 0.0]])   # 화면 자세(위 설명)를 스크립트 좌표로 바꿈
_FR29 = tuple(float(_v) for _v in M18.T @ np.array((0.0, 0.0, 1.0)))   # 화면 앞 → 스크립트 방향(센서를 앞으로 띄움)
import violations as _vi29
IR29 = []
for _bk in BK17:
    _bp, _bR = _vi29._drawn_pose(A, _bk, 29)
    _cb = type("P", (), {})(); _cb.p, _cb.R = _bp, _bR
    _sp = [(_h["id"], M18 @ (_bp + _bR @ np.array(_h["pos"], float))) for _h in _bk.conn["holes"][:4]]   # h1~h4 = 앞면 구멍(화면 위치)
    _in = sorted(_sp, key=lambda _v: abs(float(_v[1][0])))[:2]   # 안쪽(몸 쪽) 줄 두 구멍
    _top, _low = sorted(_in, key=lambda _v: -float(_v[1][1]))    # 화면에서 위 구멍 먼저
    IR29.append(s29.attach("IR센서", R29IR, {"p1": (_bk, _top[0]), "p2": (_bk, _low[0])}, hostPose=True, hover=mv.plate_hover(), dir=_FR29))
# ── 30 ── 교재 55쪽 30 (※ 센서 케이블 연결): 새 부품 없음 — IR센서 둘의 3P 케이블을 메인보드 단자에 꽂는다(케이블은 3D 모델이 없어 그리지 않는다, 28번과 같은 방식). 몸 뒤(−Z)에서 본다.
s30 = SKEL[29]; s30.kw["madeNoPart"] = True   # 새 부품 없음 — 05_조립 197줄
s30.note = ("[교재 30] 두 IR센서의 케이블을 메인보드 단자에 연결해요. (케이블은 3D 모델이 없어 그리지 않아요.)"
            + s30.note[s30.note.index("\n▣"):])
A.steps[29].cam = (2.69, 1.40, False, None, None, None); A.steps[29].camSrc = "fit"   # 30_M mkfit3d(뒤 회색 59프레임 모서리 4점, 28번과 같은 점, refs/avoider/30_spec3d.json): 평균 0.86·최대 0.96px, 거울 해 6.28px 로 가름
A.steps[28].cam = (0.37, 1.2, False, None, None, None); A.steps[28].camSrc = "fit"   # 29_M mkfit3d(브라켓 앞면 구멍 8점·윗면 리벳 머리 4점, refs/avoider/29_spec3d.json): 평균 2.41·최대 3.91px, roll 0.0°
floor_lift_all(A)   # 4번 큰기어(지름 46)가 바닥 아래로 내려가는 만큼만 4번부터(같은 창고에서 보이는 번호) 화면을 올린다(G24). 1~3번은 0 그대로
A.meta["lift"] = {**A.meta["lift"], "6": A.meta["lift"]["6"] + hovercheck.HOVER}   # 6번: 바닥에 딱 맞춰 올리면 띄운 너트가 화면 원점 표시(검은 원)에 가려진다 — 도구 값(HOVER)만큼 더 올림
A.meta["lift"] = {_k: _v for _k, _v in A.meta["lift"].items() if int(_k) < 18 or 21 <= int(_k) <= 24}   # 18~20·26번부터는 xform 이 세운 몸을 이미 바닥에 놓는다 — floor_lift_all 이 16번에서 이어받는 올림(55)을 더하면 몸이 떠서 지운다. 21~25번(창고 2 머리, 세우지 않음)은 계산값을 둔다
_LF = A.meta.get("lift") or {}
if str(len(A.steps)) in _LF: A.meta["lift"] = {**_LF, str(len(A.steps) + 1): _LF[str(len(A.steps))]}   # 완성 화면(마지막+1)은 floor_lift_all 이 계산하지 않는다 — 마지막 번호 값을 이어받는다(mantis.py 와 같은 방식)
import stepchecks; stepchecks.apply(A, "avoider")   # 모든 번호를 만든 뒤에 돌려야 번호 설명 끝에 작업 점검 블록이 붙는다
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("avoider_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    import os
    _df = json.load(open("avoider_def.json", encoding="utf-8")) if os.path.exists("avoider_def.json") else {}
    if A.meta.get("xform"): _df["xform"] = A.meta["xform"]
    if A.meta.get("lift"): _df["lift"] = A.meta["lift"]   # 검사(check_local)가 단계별로 띄운 값을 반영해 바닥 아래 여부를 잰다
    json.dump(_df, open("avoider_def.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("avoider_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
