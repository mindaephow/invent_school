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

# ── 1 ── 교재 104쪽 1 (3권 다른 조립도 1번과 같은 장면) 서보모터를 메인보드 OUTPUT 3 단자에 연결해 영점 조절하는 안내 그림 — 새로 결합하는 부품 없음, 메인보드·서보모터를 나란히 보여 준다
#   책 1번 그림에는 초록 링·화살표가 없다. 메인보드(윗면 위, OUTPUT 3 단자가 먼 쪽, 노란 버튼 줄이 가까운 쪽)는 서보 왼쪽, 서보는 눕혀 출력축·MS-800 글자 면이 위(+y), 케이블 쪽이 책 위쪽(−Z). 케이블은 3D 부품이 없어 줄(bands)로 그린다: 서보 선은 서보에서 바로 나와 메인보드 OUTPUT 3 에만 잭이 꽂힌 모습(잭 + 잭에서 짧게 나오는 검정·흰·흰, 긴 중간 선 없음). 2번부터 숨긴다(서보는 3번, 메인보드는 54번에서 부품 수를 센다).
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 서보모터를 메인보드 OUTPUT 3 단자에 연결하고 전원을 켜서 영점을 맞춰요. 영점 조절이 끝나면 메인보드와 분리한 다음 2번부터 조립해요. (메인보드 옆에 서보모터를 나란히 보여 줘요. 서보모터 선 잭은 메인보드 OUTPUT 3 단자에 꽂혀 있어요.)"
def _foot1(n, R): return np.abs(np.array(R, float)) @ (np.array(partlib.get(n)["size"], float) / 2)   # 부품 상자 반치수(세계 축) — 바닥에 닿게·옆에 나란히 놓는 계산(손 좌표 아님)
R_SV1 = np.diag([-1.0, 1.0, -1.0])   # 책 1번(위에서 내려다본 시점): 서보가 눕혀져 출력축·글자 면이 위(+y), 케이블(모델 +z)이 책 위쪽(−Z)
SV1 = s1.place("서보모터", R_SV1, (0, float(_foot1("서보모터", R_SV1)[1]), 0))   # 앞 부품이 없는 첫 부품 — 바닥에 닿게(상자 반치수 계산)
s1.kw["guideOnly"] = True   # 결합 없는 안내 그림(구멍 없는 두 부품을 나란히) — hand_placed 가 ✋ 로 안 잡는 예외
SV1.extra["loose"] = True   # 아직 아무것에도 끼우지 않은 첫 부품(3번에서 판에 끼운다) — 허공 검사 제외
_fm1 = _foot1("메인보드", np.eye(3)); _fs1 = _foot1("서보모터", R_SV1)
MB1 = s1.place("메인보드", np.eye(3), (-float(_fm1[0] + _fs1[0]) - 40.0, float(_fm1[1]), 0))   # 서보 왼쪽에 상자 폭 + 간격 40. 윗면 위·OUTPUT 3 단자 −Z(먼 쪽)·노란 버튼 줄 +Z(가까운 쪽)
MB1.extra["loose"] = True
# 3P 케이블(5_부품사전 "3P 케이블"): 메인보드 OUTPUT 3 에만 꽂힌 잭 + 짧은 3선(검정·흰·흰). 핀 줄은 메인보드 로컬 z 방향(검정 = 맨 위 줄 = −Z 바깥). 모범 = 3권 완성 조립도의 `_cables`(줄 방향만 x→z).
def _cable1():
    OR = 0xf59e0b; import cable3 as _c3
    # OUTPUT 3 핀 = 메인보드 부품 DB 도형(금색 핀 wheel): 열 x −13(OUTPUT 1~4 = x −17·−15·−13·−11), 줄 z −26(검정, 맨 위)·−23.5·−21, 핀 가운데 y 37.1 → 로컬 16.0(윗면 20.35 아래 단자 홈)
    base = np.array(MB1.p, float) + np.array([-13.0, 37.1 - 21.1 + 1.0, -23.5])   # 잭 아래면 = 핀 가운데 위 1mm(꽂힌 모습)
    rows = ((-2.5, 0x111111), (0.0, 0xffffff), (2.5, 0xffffff))
    r_ = lambda v: [round(float(c), 2) for c in v]
    out = [{"pts": [r_(base + [0, 0, dz]), r_(base + [0, 7, dz])], "closed": False, "r": 1.1, "color": 0x111111} for dz, _c in rows]   # 꽂힌 듀폰 암 잭(윗면에서 짧게)
    out += [{"pts": [r_(base + [x, y, dz]) for x, y in ((0, 7), (0, 15), (3, 21), (10, 24))], "closed": False, "r": 0.9, "color": c} for dz, c in rows]   # 잭에서 짧게 나오는 3선
    return out + _c3.port_mark(MB1.p, MB1.R, "3", OR)
s1.kw["bands"] = _cable1()
s1.kw["bookMark"] = {"type": "caution", "label": "메인보드 OUT3에 서보모터를 연결한 다음 전원켜기 · 영점 조절이 끝나면 메인보드와 분리한 다음 조립 진행"}
A.steps[0].cam = (0.06, 0.21, False, [[-118.0, 20.0, 0.0], [14.0, 20.0, 0.0]], None, None); A.steps[0].camSrc = "eye"   # 책에서 읽은 눈 카메라(⚠ 카메라: 판·구멍 줄이 없어 axes_fit 불가) — 책 1번은 거의 위에서 내려다본 시점. focus 두 점 = 메인보드 왼쪽 끝·서보 오른쪽 끝

# ── 2 ── 교재 104쪽 2: 37프레임(가로 긴 방향 = X, 왼쪽 −X, 가까운 쪽 +Z, 줄1 = z−10). 초록 링 = 칸1·칸3 × 줄1·줄3 리벳 4, 칸7 × 줄1·줄3 = 오른쪽 3단블록 돌기 / 노랑 링 = 칸2 × 줄1·줄3 = 12볼트 2 + 아래 너트 2.
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.kw["bandsEnd"] = True   # 1번 3P 케이블 줄은 1번에서만 보이고 2번부터 푼다(안 풀면 모든 번호에 따라 보인다)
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

# ── 6 ── 교재 105쪽 6: 5번 위에 39프레임을 얹는다(5번과 같이 X축 180도 뒤집은 화면). 초록 링 = 줄2 칸3·칸4(서보혼 돌기 p4·p3)·칸6(끝 구멍 리벳 p1), 노랑 = 칸2 줄2 = 8볼트가 판 구멍을 지나 서보혼 hex 안의 서보 s1 으로.
#   책 6번: 서보혼 hex 가 칸2, 돌기 둘이 칸3·칸4, 리벳이 칸6(칸 사이 10mm × 4 = 서보혼 h1 까지 40mm 중 hex↔p4 10·p4↔p3 10·p3↔h1 20).
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 서보혼 돌기 2개와 리벳 위에 검은 39프레임을 얹고, 8볼트를 판 왼쪽 구멍에서 서보혼을 지나 서보모터 축에 조여요. (뒤집어 놓은 채예요.)"
R_PL6 = np.diag([1.0, -1.0, -1.0])   # 제자리 좌표(5번 앞 자세) 기준: 서보혼 돌기가 아래를 보므로 판은 홀이 위를 향한 채 아래에서 받는다(화면은 아래 poseAt 로 뒤집힌다)
PL6 = s6.recv("39프레임", R_PL6, {"h8": (HN5, "p4"), "h11": (HN5, "p3"), "h17": (RV5, "p1")}, joinOrder=2)
BT6 = s6.attach("8볼트", R_PL6, {"p1": (SV3, "s1")}, dir=[0, -1, 0], joinOrder=3)   # 8볼트 p1 → 서보 s1(서보 → 서보혼 → 판 → 볼트 순서)
_fh6, _s1h6 = PL6.hole("h5"), SV3.hole("s1")   # attach 는 볼트를 s1 입구에 놓는다 — 머리가 판 h5(칸2 줄2) 바깥면에 오도록 구멍 연결점 차이만큼 옮긴다(손값 아님)
BT6.p = BT6.p + (_fh6["pos"] - _fh6["dir"] * _fh6["len"] / 2) - (_s1h6["pos"] - _s1h6["dir"] * _s1h6["len"] / 2)

# ── 7 ── 교재 105쪽 7: "6 뒤집기" — 5·6번 조립을 다시 뒤집어 1~4번의 원래 자세(서보가 판 아래, 케이블 왼쪽 −X)로 놓는다(5·6번만 poseAt 로 뒤집었으니 7번은 제자리 좌표 그대로).
#   검은 39프레임 칸8 × 줄1·줄3 = 리벳 2(위로 돌기), 그 위에 35프레임(긴 쪽 = Z)을 가운데 줄 2·4번째 구멍으로 얹는다(초록 링 2). 판은 기존 조립 오른쪽(+X)으로 삐져나간다.
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 6번 조립을 뒤집어 놓고, 검은 판 오른쪽 구멍 2곳에 리벳을 꽂은 뒤 그 위에 회색 35프레임을 얹어요."
RV7 = mv.rivets(s7, PL6, ["h22", "h24"])   # 39프레임 칸8 줄1·줄3
TOP7 = mv.plate_on_rivets(s7, "35프레임", rot_y(-90), RV7, ["h11", "h5"], faceFromHole=True)   # 35프레임 가운데 줄 칸2·칸4(긴 방향이 Z)

# ── 8 ── 교재 105쪽 8: 새 창고(앞 7번 조립은 오른쪽 위 작은 그림으로 줄고 숨김). 검은 39프레임(칸1이 왼쪽 −X, 줄1 = 먼 쪽, 줄3 = 가까운 쪽 +Z) 양끝에 2열브라켓 2개(위 면이 위, 긴 쪽=다리가 아래·바깥).
#   초록 링 4 = 칸1·칸2 줄3(왼쪽 리벳 2)·칸8·칸9 줄3(오른쪽 리벳 2) → 브라켓 구멍 / 노랑 링 2 = 칸2·칸8 × 줄2 = 8볼트가 브라켓→판을 지나 아래 너트(x2). 칸1·칸9 줄2 의 브라켓 구멍은 비어 있다.
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 새 작업대의 검은 39프레임 양끝에 리벳을 꽂고 2열브라켓을 얹어요(긴 쪽이 아래·바깥). 8볼트를 브라켓과 판에 지나 아래에서 너트로 조여요."
PL8 = s8.place("39프레임", np.eye(3), (0.0, float(partlib.get("39프레임")["size"][1]) / 2, 0.0))   # 새 창고 첫 부품(A4): 원점, 바닥에 닿게
RVL8 = mv.rivets(s8, PL8, ["h3", "h6"])      # 칸1·칸2 줄3
RVR8 = mv.rivets(s8, PL8, ["h24", "h27"])    # 칸8·칸9 줄3
R_BL8 = orient("2열브라켓", {"홀면 -y": "위", "홀면 -z": "-X"})   # 왼쪽: 구멍면이 위, 다리(−z 쪽)가 왼쪽 바깥(−X)·아래로
R_BR8 = orient("2열브라켓", {"홀면 -y": "위", "홀면 -z": "+X"})   # 오른쪽: 다리가 오른쪽 바깥(+X)
BL8 = mv.plate_on_rivets(s8, "2열브라켓", R_BL8, RVL8, ["h3", "h4"], faceFromHole=True)    # 바깥 칸1 줄3 = h3, 안쪽 칸2 줄3 = h4
BRK8 = mv.plate_on_rivets(s8, "2열브라켓", R_BR8, RVR8, ["h2", "h1"], faceFromHole=True)   # 리벳 순서 = 칸8·칸9: 안쪽 칸8 줄3 = h2, 바깥 칸9 줄3 = h1
for _bk, _bh, _nh in ((BL8, "h2", "h5"), (BRK8, "h4", "h23")):   # 안쪽 칸 줄2
    _bt = s8.attach("8볼트", np.eye(3), {"p1": (_bk, _bh)}, dir=[0, 1, 0], joinOrder=3); _bt.extra["pegDepth"] = _bt.conn["pegs"][0]["len"]
    s8.attach("너트", np.eye(3), {"p1": (PL8, _nh)}, dir=[0, -1, 0], joinOrder=3)

# ── 9 ── 교재 106쪽 9: 8번 판(창고 2)이 7번 몸으로 와서 35프레임 위에 얹힌다. 35프레임 가운데 줄 칸1·칸5 에 새 리벳 2(링 초록 2) → 8번 판 가운데 줄 칸3·칸7 구멍이 받는다(판 긴 방향 = Z, 브라켓은 +X 쪽 줄, 줄1 은 몸 쪽 −X).
#   노랑 링 2 = 12볼트가 8번 판 가운데 칸5 → 35프레임 칸3 → 7번 39프레임 칸8 줄2 를 지나 아래 너트(1). 35프레임 칸2·4 의 옛 리벳(7번)은 그대로.
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 7번 몸의 회색 35프레임 가운데 줄 양끝 구멍에 리벳 2개를 꽂고, 8번 브라켓 판을 얹은 뒤 12볼트를 위에서 넣고 아래에서 너트로 조여요."
RV9 = mv.rivets(s9, TOP7, ["h2", "h14"])   # 35프레임 가운데 줄 칸1·칸5(칸1 이 +Z 쪽)
for _r in RV9: _r.extra["joinOrder"] = 0.1   # 묶음(joinOrder 1)보다 먼저 35프레임에 꽂는다(재생 순서: 리벳 → 8번 판 묶음 → 너트·볼트)
_G8 = A.group("8번 판 묶음(창고 2)", list(s8.parts))
_R9 = rot_y(-90)   # 책 9번: 브라켓 리벳 줄(줄3)이 몸 쪽(−X, 책에서 뒤), 줄1 이 바깥(+X, 앞), 칸 늘어나는 쪽이 +Z (⚠ 이전 rot_y(90)은 줄3 이 +X 로 책과 반대였음 — 10번 작업 때 9번 비교 그림으로 확인)
_pv9 = PL8.p.copy()
_p9, _ = s9._rest_pos(PL8.n, _R9 @ PL8.R, "h14", TOP7, "h8", (0, 1, 0))   # 판 칸5 줄2 가 35프레임 칸3 위, 면이 맞닿게
_sh9 = _p9 - (_R9 @ (PL8.p - _pv9) + _pv9)
_mk9 = {id(_q): [] for _q in _G8.parts}
_mk9[id(PL8)] = [rnd(_r.peg("p2")["pos"] + _r.peg("p2")["dir"] * _r.peg("p2")["len"] / 2) for _r in RV9]
s9.move_made(_G8, _R9, pivot=_pv9, shift=tuple(_sh9), dir=[0, 1, 0], hover=mv.plate_hover(), group="mm9plate", marks=_mk9, recv=[PL8])
NUT9 = s9.attach("너트", np.eye(3), {"p1": (PL6, "h23")}, dir=[0, -1, 0], joinOrder=3)   # 7번 39프레임 칸8 줄2 아래
BOLT9 = s9.attach("12볼트", np.eye(3), {"p1": (PL8, "h14")}, dir=[0, 1, 0], joinOrder=3)   # 8번 판 칸5 줄2 위에서
_wb9 = BOLT9.peg("p1"); BOLT9.extra["pegDepth"] = round(float(np.array(BOLT9.extra["dir"], float) @ (np.array(BOLT9.extra["marks"][0], float) - _wb9["pos"])) + _wb9["len"] / 2, 3)   # 세 장을 꿰는 볼트

# ── 10 ── 교재 106쪽 10: 8번 판(몸 위) 양끝 브라켓 옆 줄1(몸 쪽) 구멍에 2단블록(2) 돌기를 위로 세워 꽂고, 그 돌기 2개(초록 링 2)에 135도 프레임이 한 끝(긴 팔 h6·h7)으로 내려온다.
#   칸1·2 쪽(−Z) 블록·프레임과 칸8·9 쪽(+Z) 블록·프레임이 서로 거울(긴 팔은 몸 쪽 안으로, 꺾인 짧은 팔은 바깥·브라켓 줄 쪽=−X). 책은 블록을 이미 판에 꽂은 모양(화살표 없음)으로 그려 seated, 화살표는 프레임→블록 돌기 4개뿐(11번 책에서 블록 위에 프레임 모양).
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 8번 판 양끝 브라켓 옆 몸 쪽 줄에 2단블록 2개를 돌기가 위로 오게 꽂고, 꺾인 135도 프레임 2개를 그 돌기에 끼워요(긴 팔이 몸 쪽, 꺾인 팔은 바깥)."
R_B10 = orient("2단블록", {"돌기면 +z": "위", "돌기면 +x": "-Z"})   # 돌기 둘은 위로, 판에 꽂는 돌기 둘(p5·p6)은 아래로, 긴 쪽은 Z
BLK10L = s10.attach("2단블록", R_B10, {"p5": (PL8, "h1"), "p6": (PL8, "h4")}, joinOrder=1, seated=True)    # 칸1·칸2 줄1
BLK10R = s10.attach("2단블록", R_B10, {"p5": (PL8, "h22"), "p6": (PL8, "h25")}, joinOrder=1, seated=True)  # 칸8·칸9 줄1
FR10L = s10.recv("135도 프레임", rot_y(-90) @ np.diag([1.0, -1.0, -1.0]), {"h6": (BLK10L, "p4"), "h7": (BLK10L, "p3")}, faceFromHole=True, joinOrder=2)   # 긴 팔 h4→h9 가 몸 쪽(+Z), 꺾인 팔이 바깥(−Z)·−X
FR10R = s10.recv("135도 프레임", rot_y(90), {"h6": (BLK10R, "p3"), "h7": (BLK10R, "p4")}, faceFromHole=True, joinOrder=2)   # 거울: 긴 팔이 몸 쪽(−Z), 꺾인 팔이 바깥(+Z)·−X

# ── 11 ── 교재 106쪽 11: 10번 135도 프레임 위에 블록 3개가 아래 돌기로 내려온다(초록 링 6). ① 2단블록(+Z 쪽 프레임 짧은 팔 끝 구멍 h1·h2, 팔 방향으로 비스듬히) ② 2단블록(−Z 쪽 프레임 짧은 팔 끝 h1·h2) ③ 3단블록(바깥 돌기 p7·p8 = 두 프레임 긴 팔 끝 h9 둘, 20mm 간격, 가운데 돌기 하나는 빈 채).
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 두 135도 프레임 짧은 팔 끝 구멍 둘에 2단블록 2개(돌기 아래), 두 프레임 긴 팔 끝 구멍에 3단블록 1개를 위에서 꽂아요."
def _R_arm(fr, ha, hb):   # 프레임 팔을 따라 블록 긴 쪽을 눕히고(돌기 p5→ha, p6→hb) 위 돌기 p3·p4 는 위(+Y)로
    u = fr.hole(hb)["pos"] - fr.hole(ha)["pos"]; u[1] = 0.0; u = u / np.linalg.norm(u); xc = -u; Y = np.array([0.0, 1.0, 0.0])
    return np.column_stack([xc, np.cross(Y, xc), Y])
BLK11A = s11.attach("2단블록", _R_arm(FR10R, "h1", "h2"), {"p5": (FR10R, "h1"), "p6": (FR10R, "h2")}, joinOrder=1)   # +Z 쪽(책 왼쪽) 프레임 짧은 팔 끝
BLK11B = s11.attach("2단블록", _R_arm(FR10L, "h1", "h2"), {"p5": (FR10L, "h1"), "p6": (FR10L, "h2")}, joinOrder=1)   # −Z 쪽(책 오른쪽) 프레임 짧은 팔 끝
BLK11C = s11.attach("3단블록", R_B10, {"p7": (FR10L, "h9"), "p8": (FR10R, "h9")}, joinOrder=1)   # R_B10: 돌기면 +z 위, +x 끝이 −Z → p7(x=+10)이 −Z 쪽 프레임 칸4, p8 이 +Z 쪽 프레임 칸6

# ── 12 ── 교재 106쪽 12: 11번 블록 위로 새 135도 프레임 2개가 내려온다(초록 링 6). 10번 프레임과 같은 자리·같은 자세로 한 층 위에서, 짧은 팔 끝 h1·h2 → 2단블록 위 돌기 p4·p3, 긴 팔 끝 h9 → 3단블록 위 바깥 돌기(−Z 쪽 프레임 p3, +Z 쪽 프레임 p5).
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 블록 위로 꺾인 135도 프레임 2개를 내려요: 짧은 팔 끝 구멍 둘은 2단블록 위 돌기에, 긴 팔 끝 구멍은 3단블록 위 돌기에 끼워요."
FR12R = s12.recv("135도 프레임", rot_y(90), {"h1": (BLK11A, "p4"), "h2": (BLK11A, "p3"), "h9": (BLK11C, "p5")}, faceFromHole=True, joinOrder=2)   # +Z 쪽(책 왼쪽)
FR12L = s12.recv("135도 프레임", rot_y(-90) @ np.diag([1.0, -1.0, -1.0]), {"h1": (BLK11B, "p4"), "h2": (BLK11B, "p3"), "h9": (BLK11C, "p3")}, faceFromHole=True, joinOrder=2)   # −Z 쪽(책 오른쪽)

# ── 13 ── 교재 106쪽 13: 12번 두 135도 프레임 긴 팔 위로 3단블록 4개(2개씩 나란히 붙은 쌍 2벌)가 끝 돌기 하나씩(링 4)으로 내려온다. 긴 팔 끝 h9 에서 3·4번째 구멍 h7·h6.
#   블록은 긴 쪽을 세우고(끝 돌기 p1 이 아래) 돌기 3개 달린 옆면이 카메라(+X) 쪽, 쌍은 프레임 긴 팔(Z) 방향으로 붙는다. +Z 쪽(책 왼쪽) h7·h6, −Z 쪽(책 오른쪽) h7·h6.
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 두 135도 프레임 긴 팔 위로 3단블록 4개를 세워 끝 돌기를 구멍에 꽂아요."
R_B13 = orient("3단블록", {"돌기면 +x": "아래", "돌기면 +z": "+X"})   # 끝 돌기 p1 이 아래, 돌기 3개 달린 면이 +X(카메라 쪽)
BLK13A = s13.attach("3단블록", R_B13, {"p1": (FR12R, "h7")}, joinOrder=1)   # +Z 쪽(책 왼쪽) 프레임, 몸 쪽에서 3번째
BLK13B = s13.attach("3단블록", R_B13, {"p1": (FR12R, "h6")}, joinOrder=1)   # +Z 쪽 4번째(바깥 쪽 이웃)
BLK13C = s13.attach("3단블록", R_B13, {"p1": (FR12L, "h7")}, joinOrder=1)   # −Z 쪽(책 오른쪽) 프레임 3번째
BLK13D = s13.attach("3단블록", R_B13, {"p1": (FR12L, "h6")}, joinOrder=1)   # −Z 쪽 4번째

# ── 14 ── 교재 106쪽 14: 새 창고 2(원점). 검은 39프레임(칸1이 위쪽 먼 쪽 −X, 칸9가 가까운 오른쪽 +X, 줄1 = 먼 쪽 −Z) 끝 칸9 의 줄1·줄3 에 리벳 2(책은 꽂은 모양, 화면은 결합 전), 그 위로 흰 19프레임이 판 폭(Z)을 가로질러 내려온다.
#   초록 링 2 = 프레임 h4(줄3 쪽, +Z)·h6(줄1 쪽, −Z) ← 리벳 위 돌기 / 노랑 링 2 = 8볼트가 프레임 h5 → 판 칸9 줄2 → 아래 너트. 프레임 h1 이 +Z 끝(화면 왼쪽 아래), h9 가 −Z 끝(오른쪽 위).
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 새 작업대의 검은 39프레임 끝(칸9) 양쪽 구멍에 리벳을 꽂고, 흰 19프레임을 판 폭 방향으로 얹어 8볼트와 너트로 조여요."
PL14 = s14.place("39프레임", np.eye(3), (0.0, float(partlib.get("39프레임")["size"][1]) / 2, 0.0))   # 새 창고 첫 부품(A4): 원점, 바닥에 닿게
RV14 = mv.rivets(s14, PL14, ["h25", "h27"])   # 칸9 줄1·줄3 — 책은 꽂은 모양이지만 리벳은 항상 결합 전(G1, seated 는 화살표 끝점 점검이 막는다)
FR14 = mv.plate_on_rivets(s14, "19프레임", rot_y(90), [RV14[1], RV14[0]], ["h4", "h6"], faceFromHole=True)   # h4 = 줄3(+Z) 리벳, h6 = 줄1(−Z) 리벳
BT14 = s14.attach("8볼트", np.eye(3), {"p1": (FR14, "h5")}, dir=[0, 1, 0], joinOrder=3); BT14.extra["pegDepth"] = BT14.conn["pegs"][0]["len"]
s14.attach("너트", np.eye(3), {"p1": (PL14, "h26")}, dir=[0, -1, 0], joinOrder=3)

# ── 15 ── 교재 107쪽 15: 14번 묶음(창고 2: 검은 39프레임 + 리벳 2 + 19프레임 + 8볼트 + 너트)이 14번 자세 그대로 13번 몸 위로 내려온다.
#   초록 링 4 = 19프레임 h1·h2(+Z 쪽 3단블록 쌍 위 돌기)·h8·h9(−Z 쪽 쌍 위 돌기) ← 13번 3단블록 위 돌기 p2 / 새 리벳(1) 1개 = 몸의 37프레임 칸3 줄2 구멍에 꽂혀 위로 판 칸2 줄2 구멍이 받는다(책 확대: 판 먼 쪽 둘째 칸 가운데 줄 링).
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 14번에서 만든 검은 판+흰 19프레임 묶음을 몸 위로 옮겨, 19프레임 구멍 4곳을 3단블록 쌍 위 돌기에 끼우고 판 끝은 37프레임에 리벳으로 이어요."
RV15 = mv.rivets(s15, TOP4, ["h8"])   # 37프레임 칸3 줄2(판 칸2 줄2 바로 아래)
for _r in RV15: _r.extra["joinOrder"] = 0.1   # 묶음(joinOrder 1)보다 먼저 37프레임에 꽂는다
_G14 = A.group("14번 묶음(창고 2)", list(s14.parts))
_sh15 = recv_shift(FR14, "h1", BLK13B, "p2")   # 19프레임 h1 이 +Z 쪽 바깥 3단블록 위 돌기를 받는 자리(h2·h8·h9 도 같은 이동으로 맞는다)
s15.move_made(_G14, np.eye(3), pivot=PL14.p.copy(), shift=tuple(_sh15), dir=[0, 1, 0], hover=mv.plate_hover(), group="mm15plate", marks="auto", recv=[FR14, PL14])

# ── 16 ── 교재 107쪽 16: 새 창고 2(원점). 흰 115프레임 2개(앞=가까운 쪽 z=0, 뒤 = −Z 로 60 떨어져 나란히, 긴 방향 X)가 각각 블록 3개 위로 내려온다(초록 링 12 = 프레임마다 6).
#   프레임마다 구멍 h1·h3 ← 3단블록 위 바깥 돌기 2(20mm 간격, 가운데 돌기 하나는 빈 채) / h8·h9 ← 2단블록 위 돌기 2 / h13·h15 ← 3단블록 위 바깥 돌기 2. 두 프레임 배치가 같다(거울 아님). 블록은 돌기 쪽이 위(+z 면).
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 새 작업대에서 3단블록·2단블록·3단블록 한 줄 3개 위로 흰 115프레임을 내려요(프레임 둘, 같은 배치): 구멍 1·3 / 8·9 / 13·15 번이 블록 돌기에 끼워져요."
R_B16 = orient("3단블록", {"돌기면 +z": "위", "돌기면 +x": "+X"})   # 돌기 3개 달린 면이 위, 긴 쪽이 X(프레임 길이 방향)
R_B16s = orient("2단블록", {"돌기면 +z": "위", "돌기면 +x": "+X"})
_y16 = lambda n, R: float(np.abs(np.array(R, float))[1] @ np.array(partlib.get(n)["size"], float)) / 2   # 새 창고 첫 부품: 바닥에 닿게(A4)
M16A = s16.place("2단블록", R_B16s, (0.0, _y16("2단블록", R_B16s), 0.0))   # 가운데 블록(구멍 8·9 아래), 새 창고 첫 부품
L16A = s16.place_next("3단블록", R_B16, "h2", M16A, "h1", (-60.0, 0, 0))    # 구멍 1·3 아래: 프레임 구멍 2 가 블록 가운데(가운데 구멍 h2)
R16A = s16.place_next("3단블록", R_B16, "h2", M16A, "h2", (50.0, 0, 0))     # 구멍 13·15 아래: 프레임 구멍 14 가 블록 가운데
M16B = s16.place_next("2단블록", R_B16s, "h1", M16A, "h1", (0, 0, -60.0))   # 뒤 프레임 쪽 같은 배치(−Z 60)
L16B = s16.place_next("3단블록", R_B16, "h2", L16A, "h2", (0, 0, -60.0))
R16B = s16.place_next("3단블록", R_B16, "h2", R16A, "h2", (0, 0, -60.0))
FR16A = s16.recv("115프레임", np.eye(3), {"h1": (L16A, "p5"), "h3": (L16A, "p3"), "h8": (M16A, "p3"), "h9": (M16A, "p4"), "h13": (R16A, "p5"), "h15": (R16A, "p3")}, faceFromHole=True, joinOrder=2)
FR16B = s16.recv("115프레임", np.eye(3), {"h1": (L16B, "p5"), "h3": (L16B, "p3"), "h8": (M16B, "p3"), "h9": (M16B, "p4"), "h13": (R16B, "p5"), "h15": (R16B, "p3")}, faceFromHole=True, joinOrder=2)
for _f16 in (FR16A, FR16B): _f16.extra["skipMates"] = ["3단블록.p4"]   # 교재 16 은 3단블록 바깥 돌기 둘에만 링·화살표(가운데 돌기도 같이 꽂히지만 안 그린다, airplane 17번 방식)
# ── 17 ── 교재 107쪽 17: 16번 두 프레임 중 블록 3개 달린 한쪽(앞, 뒤 프레임 묶음은 17~19번에서 숨김)에 검은 29프레임이 가로로 걸쳐 T자로 얹힌다.
#   프레임 h7 에 새 리벳 1(책은 꽂은 모양, 화면은 결합 전) → 판 끝 칸 구멍이 받는다(초록 링 1) / 노랑 링 1 = 8볼트가 판 끝 칸의 다른 구멍 → 프레임 h6 → 아래 너트. 판 긴 쪽은 +Z(보는 쪽), 끝 칸 둘이 프레임 h6(−X)·h7(+X) 위.
s17 = SKEL[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 블록 세 군데로 이어진 흰 115프레임에 리벳을 꽂고, 검은 29프레임 끝을 프레임 위에 가로로 얹은 뒤 8볼트를 판에서 프레임으로 넣어 아래에서 너트로 조여요."
s17.kw["hideMade"].update({"16:%d" % _i: "16번 뒤 프레임 묶음(20·21번에서 쓴다)" for _i in (3, 4, 5, 7)})   # M16B·L16B·R16B·FR16B — 한쪽 프레임만 보인다
RV17 = mv.rivets(s17, FR16A, ["h7"])   # 프레임 칸7(h7) — 책은 꽂은 모양이지만 리벳은 항상 결합 전(G1)
PL17 = mv.plate_on_rivets(s17, "29프레임", rot_y(90), RV17, ["h18"], faceFromHole=True)   # 판 끝 칸(h17 −X·h18 +X) 중 h18 이 리벳을 받는다, 판은 +Z 로 뻗는다
BOLT17 = s17.attach("8볼트", np.eye(3), {"p1": (PL17, "h17")}, dir=[0, 1, 0], joinOrder=3)   # 판 h17 위에서 → 프레임 h6
_wb17 = BOLT17.peg("p1"); BOLT17.extra["pegDepth"] = round(float(np.array(BOLT17.extra["dir"], float) @ (np.array(BOLT17.extra["marks"][0], float) - _wb17["pos"])) + _wb17["len"] / 2, 3)   # 판과 프레임 두 장을 꿰는 볼트
NUT17 = s17.attach("너트", np.eye(3), {"p1": (FR16A, "h6")}, dir=[0, -1, 0], joinOrder=3)   # 프레임 h6 아래
def _hub_sink(w, depth=2.5):
    """중간바퀴 w 의 프레임 쪽 면은 허브(y −11)보다 테(y −16)가 5mm 더 나와 오목하다 — 부시 바깥 끝이 그 오목 안으로 depth(mm)만큼 들어가 두 바퀴가 맞닿는다(책 22번, 중간바퀴 폭 32 → 판 사이 바퀴 중심 간격 ≥ 32). 끼우는 방향(dir)의 반대(프레임 쪽)로 바퀴와 구멍 안내 끝(faceMarks)을 같이 옮긴다."""
    u = -np.array(w.extra["dir"], float); u = u / np.linalg.norm(u)
    w.p = np.array(w.p, float) + u * depth
    if w.extra.get("faceMarks"): w.extra["faceMarks"] = [[round(float(c), 3) for c in np.array(m, float) + u * depth] for m in w.extra["faceMarks"]]

# ── 18 ── 교재 107쪽 18: 17번 결과 그대로. 프레임 왼끝 3단블록(L16A)의 맨 왼쪽 구멍 h1(블록 앞뒤=Z 로 뚫린 구멍)에 T축이 뒤(−Z)에서 들어가 십자 끝(+Z)이 나오고, 앞(+Z)에서 빨간 부시가 T축 끝에 끼워진다(초록 링 2). 책 글: T축이 잘 돌도록 부시를 느슨하게.
s18 = SKEL[17]; s18.kw.pop("noPart", None)
s18.kw["hideMade"] = dict(s17.kw["hideMade"])   # 17번과 같이 뒤 프레임 묶음은 숨긴다
s18.note = "[교재 18] 프레임 왼끝 블록 구멍에 T축을 뒤쪽에서 끼우고 앞쪽에서 빨간 부시를 T축에 끼워요. 부시는 느슨하게(T축이 잘 돌아가도록)."
TS18 = s18.attach("T축", mv.bush_R("-z"), {"p1": (L16A, "h1")}, dir=[0, 0, -1], joinOrder=1, horizontal=True); _wTS18 = TS18.peg("p1"); TS18.extra["pegDepth"] = round(float(np.array(TS18.extra["dir"], float) @ (np.array(TS18.extra["marks"][0], float) - _wTS18["pos"])) + _wTS18["len"] / 2, 3)   # 안내 화살표 꼬리 = 떠 있는 T축 끝(돌기 길이만큼 구멍 속으로 들어가는 깊이)   # 머리(−y)는 뒤(−Z), 십자 끝(+y)은 앞(+Z)
BU18 = mv.on_shaft(s18, "부시", TS18, "+z", against=L16A, joinOrder=2)
# ── 19 ── 교재 107쪽 19: 18번 결과 그대로. T축 십자 끝(+Z, 부시 밖으로 나온 끝)에 중간바퀴 하나가 허브 쪽(−Z, 프레임 쪽 면)에서 끼워진다(초록 링 1 = 바퀴 가운데 허브 구멍). 책 글: 손으로 바퀴를 돌렸을 때 잘 돌아가야 함.
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.kw["hideMade"] = dict(s17.kw["hideMade"])   # 17·18번과 같이 뒤 프레임 묶음은 숨긴다(hideMade 는 번호로 상속되지 않는다)
s19.note = "[교재 19] T축 끝에 중간바퀴를 끼워요. 손으로 바퀴를 돌렸을 때 잘 돌아가야 해요."
WH19 = mv.on_shaft(s19, "중간바퀴", TS18, "+z", R=orient("중간바퀴", {"홀면 -y": "-Z"}), against=BU18, joinOrder=1)   # 허브(구멍 면)가 프레임 쪽(−Z)
_hub_sink(WH19)   # 부시 끝이 바퀴 오목에 2.5mm 들어간다 — 22번 두 바퀴 맞닿음
# ── 20 ── 교재 107쪽 20: 16번의 다른 쪽(뒤) 115프레임 묶음만 보이고(17~19번 부품과 앞 프레임 묶음은 숨김) 18번의 거울: 프레임 왼끝 3단블록(L16B)의 맨 왼쪽 구멍 h1 에 T축이 앞(+Z)에서 들어가 십자 끝이 뒤(−Z)로 나오고, 뒤(−Z)에서 빨간 부시가 T축 끝에 끼워진다(초록 링 2). 책 글: T축이 잘 돌도록 부시를 느슨하게.
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.kw["hideMade"].update({"16:%d" % _i: "16번 앞 프레임 묶음(17~19번에서 쓴 쪽)" for _i in (0, 1, 2, 6)})   # M16A·L16A·R16A·FR16A — 뒤 프레임 묶음만 보인다
s20.note = "[교재 20] 뒤쪽 프레임 왼끝 블록 구멍에 T축을 앞쪽에서 끼우고 뒤쪽에서 빨간 부시를 T축에 끼워요. 부시는 느슨하게(T축이 잘 돌아가도록)."
TS20 = s20.attach("T축", mv.bush_R("+z"), {"p1": (L16B, "h1")}, dir=[0, 0, 1], joinOrder=1, horizontal=True); _wTS20 = TS20.peg("p1"); TS20.extra["pegDepth"] = round(float(np.array(TS20.extra["dir"], float) @ (np.array(TS20.extra["marks"][0], float) - _wTS20["pos"])) + _wTS20["len"] / 2, 3)   # 안내 화살표 꼬리 = 떠 있는 T축 끝(돌기 길이만큼 구멍 속으로 들어가는 깊이)   # 머리(−y)는 앞(+Z), 십자 끝(+y)은 뒤(−Z) — 18번의 거울
BU20 = mv.on_shaft(s20, "부시", TS20, "-z", against=L16B, joinOrder=2)
# ── 21 ── 교재 108쪽 21: 20번 결과 그대로(앞 프레임 묶음·17~19번 부품은 숨김). 뒤 프레임 왼끝 T축(TS20) 십자 끝(−Z, 부시 BU20 밖으로 나온 끝)에 중간바퀴 하나가 허브 쪽(+Z, 프레임 쪽 면)에서 끼워진다(초록 링 1 = 바퀴 가운데 허브 구멍). 19번의 거울. 책 글: 손으로 바퀴를 돌렸을 때 잘 돌아가야 함.
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.kw["hideMade"] = dict(s20.kw["hideMade"])   # 20번과 같이 앞 프레임 묶음·17~19번 부품은 숨긴다(hideMade 는 번호로 상속되지 않는다)
s21.note = "[교재 21] T축 끝에 중간바퀴를 끼워요. 손으로 바퀴를 돌렸을 때 잘 돌아가야 해요."
WH21 = mv.on_shaft(s21, "중간바퀴", TS20, "-z", R=orient("중간바퀴", {"홀면 -y": "+Z"}), against=BU20, joinOrder=1)   # 허브(구멍 면)가 프레임 쪽(+Z) — 19번의 거울
_hub_sink(WH21)
# ── 22 ── 교재 108쪽 22: 19 + 21 합치기. 17번 검은 29프레임(앞 프레임 묶음, 17~19번)이 +Z 로 뻗은 반대 끝 칸 두 구멍(h2 = +X 초록 링, h1 = −X 노랑 링)이 뒤 프레임 묶음(20·21번) 위로 내려온다: 새 리벳 1 이 뒤 프레임 h7 에 꽂혀 판 h2 를 받고, 8볼트가 판 h1 → 뒤 프레임 h6 → 아래 너트. 두 바퀴는 두 프레임 사이에서 나란히 겹쳐 보인다.
#   뒤 프레임은 제자리(−Z 60) 그대로 두고 앞 묶음이 판 길이(80mm)만큼 −Z 로 옮겨 내려온다(15번 방식, 상대 자리는 같다).
s22 = SKEL[21]; s22.kw.pop("noPart", None)
s22.note = "[교재 22] 19번 앞 바퀴 묶음의 검은 판 반대쪽 끝을 21번 뒤 바퀴 프레임 위로 내려요: 새 리벳이 판 구멍을 받고 8볼트를 판에서 프레임으로 넣어 아래에서 너트로 조여요."
RV22 = mv.rivets(s22, FR16B, ["h7"])   # 뒤 프레임 칸7 — 책은 꽂은 모양이지만 리벳은 항상 결합 전(G1)
_G17 = A.group("17~19번 앞 프레임 묶음", [s16.parts[_i] for _i in (0, 1, 2, 6)] + list(s17.parts) + list(s18.parts) + list(s19.parts))
_sh22 = recv_shift(PL17, "h2", RV22[0], "p2"); _sh22[1] = 0.0   # 판 끝 칸 h2(+X)가 새 리벳 위 돌기 p2 를 받는 자리 — 두 프레임은 같은 높이라 판이 앞 리벳 위에 앉은 높이(17번 faceFromHole)는 그대로(수평 이동만)
s22.move_made(_G17, np.eye(3), pivot=PL17.p.copy(), shift=tuple(_sh22), dir=[0, 1, 0], hover=mv.plate_hover(), group="mm22plate", marks="auto", recv=[PL17])
BOLT22 = s22.attach("8볼트", np.eye(3), {"p1": (PL17, "h1")}, dir=[0, 1, 0], joinOrder=3)   # 판 h1 위에서 → 뒤 프레임 h6
_wb22 = BOLT22.peg("p1"); BOLT22.extra["pegDepth"] = round(float(np.array(BOLT22.extra["dir"], float) @ (np.array(BOLT22.extra["marks"][0], float) - _wb22["pos"])) + _wb22["len"] / 2, 3)   # 판과 프레임 두 장을 꿰는 볼트(17번과 같다)
NUT22 = s22.attach("너트", np.eye(3), {"p1": (FR16B, "h6")}, dir=[0, -1, 0], joinOrder=3)   # 뒤 프레임 h6 아래
# ── 23 ── 교재 108쪽 23: 22번 결과 그대로(숨김 없음). 가까운 쪽 프레임(FR16B, 바퀴 21번 쪽·블록 3개 달린 쪽) 아래에서 새 흰 115프레임이 올라와 블록 아래 돌기 6개를 받는다(초록 링 6): 프레임 구멍 h1·h3 ← 왼쪽 3단블록(L16B) 아래 바깥 돌기 2 / h8·h9 ← 2단블록(M16B) 아래 돌기 2 / h13·h15 ← 오른쪽 3단블록(R16B) 아래 바깥 돌기 2. 새 프레임은 구멍 면이 위(+Y)가 되게 뒤집힌다(16번 프레임의 X축 180°).
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 앞쪽(가까운 쪽) 프레임 밑의 블록 세 군데 아래에서 흰 115프레임을 올려요: 구멍 1·3 / 8·9 / 13·15 번이 블록 아래 돌기에 끼워져요."
FR23 = s23.recv("115프레임", rot_x(180), {"h1": (L16B, "p8"), "h3": (L16B, "p7"), "h8": (M16B, "p6"), "h9": (M16B, "p5"), "h13": (R16B, "p8"), "h15": (R16B, "p7")}, faceFromHole=True, joinOrder=2)
FR23.extra["skipMates"] = ["3단블록.p6"]   # 교재 23 도 3단블록 바깥 돌기 둘에만 링(가운데 돌기도 같이 꽂히지만 안 그린다, 16번과 같다)
# ── 24 ── 교재 108쪽 24: 23번 결과 그대로(숨김 없음). 가까운 쪽 프레임(FR16B) 블록의 앞쪽(+Z) 구멍 4곳에 리벳 4개(주황 (4))를 꽂고, 그 앞(+Z)에 빨간 프레임 둘이 서서 리벳을 받는다(초록 링 4):
#   긴 17프레임(구멍 7) h1·h7 ← 왼쪽 3단블록(L16B) 가운데 구멍 h2 리벳 · 2단블록(M16B) 왼쪽 구멍 h1 리벳(간격 60) / 짧은 15프레임(구멍 5) h1·h5 ← 2단블록 오른쪽 구멍 h2 리벳 · 오른쪽 3단블록(R16B) 왼쪽 구멍 h1 리벳(간격 40). 블록 구멍 id 는 간격 60·40 으로 정함.
s24 = SKEL[23]; s24.kw.pop("noPart", None)
s24.note = "[교재 24] 앞쪽 프레임 밑 블록 구멍 네 곳에 리벳을 꽂고, 빨간 17프레임과 15프레임을 리벳 두 개씩 걸쳐 끼워요."
R24 = rot_x(90)   # 블록 구멍 면(+Z 쪽)에서 리벳·프레임이 앞(+Z)으로 나온다
RV24 = [s24.attach("리벳", R24, {"돌기면 -y 1": (_b, _h)}, rivet=True) for _b, _h in ((L16B, "h2"), (M16B, "h1"), (M16B, "h2"), (R16B, "h1"))]
for _r in RV24: _r.extra["joinOrder"] = 1
FRL24 = mv.plate_on_rivets(s24, "17프레임", R24, [RV24[0], RV24[1]], ["h1", "h7"], faceFromHole=True)
FRS24 = mv.plate_on_rivets(s24, "15프레임", R24, [RV24[2], RV24[3]], ["h1", "h5"], faceFromHole=True)
# ── 25 ── 교재 108쪽 25: "24 돌리기" — 24번 결과 전체를 세로축(Y)으로 180° 돌려 바퀴가 오른쪽으로 오고, 17번 판이 얹힌 쪽 프레임(FR16A, 바퀴 19번 쪽)이 가까워진다. 빨간 프레임 둘은 뒤로 간다.
#   새 흰 115프레임이 가까운 프레임(FR16A) 블록 아래 돌기 6개를 아래에서 받는다(초록 링 6 = 23번과 같은 칸): 구멍 h1·h3 ← L16A 아래 바깥 돌기 2 / h8·h9 ← M16A 아래 돌기 2 / h13·h15 ← R16A 아래 바깥 돌기 2.
s25 = SKEL[24]; s25.kw.pop("noPart", None)
s25.note = "[교재 25] 24번 조립을 돌려 놓고, 앞쪽(가까운 쪽) 프레임 밑의 블록 세 군데 아래에서 흰 115프레임을 올려요: 구멍 1·3 / 8·9 / 13·15 번이 블록 아래 돌기에 끼워져요."
_G25 = A.group("24번까지 만든 조립 전체(돌리기)", [_q for _s in (s16, s17, s18, s19, s20, s21, s22, s23, s24) for _q in _s.parts])
s25.move_made(_G25, np.diag([-1.0, 1.0, -1.0]), dir=[0, 1, 0], hover=0.01, group="25번 조립 돌리기", noGuide=True)   # 세로축 180° — 가운데 기준
FR25 = s25.recv("115프레임", np.diag([-1.0, -1.0, 1.0]), {"h1": (L16A, "p8"), "h3": (L16A, "p7"), "h8": (M16A, "p6"), "h9": (M16A, "p5"), "h13": (R16A, "p8"), "h15": (R16A, "p7")}, faceFromHole=True, joinOrder=2, hostPose=True)
FR25.extra["skipMates"] = ["3단블록.p6"]   # 23번과 같이 3단블록 바깥 돌기 둘에만 링
# ── 26 ── 교재 108쪽 26: 25번 결과 그대로(숨김 없음). 24번과 같은 일을 돌려 놓은 쪽(가까워진 FR16A 블록)에: 앞(+Z) 구멍 4곳에 리벳 4개(피치 4·1·6칸 = 왼 블록 1·가운데 블록 2·바퀴쪽 블록 1)를 꽂고 그 앞에 빨간 프레임 둘이 선다(초록 링 4).
#   돌려서 X 가 뒤집혔다: 왼쪽 15프레임(구멍 5) h1·h5 ← R16A h1 리벳 · M16A h2 리벳(간격 40) / 오른쪽 17프레임(구멍 7) h1·h7 ← M16A h1 리벳 · L16A h2 리벳(간격 60). 24번과 같은 구멍 id(블록 쪽 id 는 그대로).
s26 = SKEL[25]; s26.kw.pop("noPart", None)
s26.note = "[교재 26] 돌려 놓은 조립의 앞쪽 프레임 밑 블록 구멍 네 곳에 리벳을 꽂고, 빨간 15프레임과 17프레임을 리벳 두 개씩 걸쳐 끼워요."
RV26 = [s26.attach("리벳", R24, {"돌기면 -y 1": (_b, _h)}, rivet=True, hostPose=True) for _b, _h in ((L16A, "h2"), (M16A, "h1"), (M16A, "h2"), (R16A, "h1"))]
for _r in RV26: _r.extra["joinOrder"] = 1
FRL26 = mv.plate_on_rivets(s26, "17프레임", R24, [RV26[1], RV26[0]], ["h1", "h7"], faceFromHole=True, hostPose=True)
FRS26 = mv.plate_on_rivets(s26, "15프레임", R24, [RV26[3], RV26[2]], ["h1", "h5"], faceFromHole=True, hostPose=True)
# ── 27 ── 교재 109쪽 27: 15 + 26 합치기. 15번 몸(창고 1: 서보·37프레임·아치 135도 프레임·8번 판 묶음)이 26번 뒤 차체(창고 2: 긴 흰 프레임 둘·바퀴·빨간 프레임) 두 긴 프레임 앞쪽 끝 위로 내려온다(초록 링 2 = 8번 판 양끝 2열브라켓 다리 아랫줄 구멍 ↔ 앞쪽 끝 3단블록(R16A·R16B) 가운데 구멍 h2, 구멍 축이 서로 일치). 볼트·너트는 28번.
#   뒤 차체를 몸 쪽 창고 1 좌표로 옮긴다: 브라켓 다리 구멍 ↔ 블록 구멍 두 쌍의 평균 차이(손 좌표 없음). 두 쪽은 같은 방향(앞 = −X, 바퀴 = +X, 위 = +Y)이라 회전 없음.
s27 = SKEL[26]; s27.kw.pop("noPart", None)
s27.note = "[교재 27] 15번에서 만든 앞 묶음(서보·아치 프레임·8번 판)을 26번 뒤 차체의 두 긴 프레임 앞쪽 끝 위로 내려요: 8번 판 양끝 브라켓 다리 아랫줄 구멍이 앞쪽 끝 블록의 가운데 구멍과 만나요. 볼트와 너트는 28번에서 조여요."
_G26 = A.group("16~26번 뒤 차체(창고 2)", [_q for _s in (s16, s17, s18, s19, s20, s21, s22, s23, s24, s25, s26) for _q in _s.parts])
_R27 = np.diag([-1.0, 1.0, -1.0])   # 책 27번: 앞바퀴 포크(뒤 차체)는 8번 판 긴 쪽(Z)을 따라 앞 묶음 판이 뻗은 쪽으로 바퀴가 가도록 세로축 180° 돌려 만난다
_pv27 = (R16A.p + R16B.p) / 2
_pairs27 = ((BL8, "h8", R16A, "h2"), (BRK8, "h7", R16B, "h2"))   # 다리 구멍(브라켓 안쪽 칸) ↔ 앞쪽 끝 블록 가운데 구멍
_shs27 = [_a.hole(_ah)["pos"] - (_R27 @ (_b.hole(_bh)["pos"] - _pv27) + _pv27) for _a, _ah, _b, _bh in _pairs27]
assert np.linalg.norm((_shs27[0] - _shs27[1])[:2]) < 0.5, _shs27   # 두 쌍의 구멍 축(x·y)이 같은 이동으로 맞아야 한다(옆(z)은 다리·블록 두께가 달라 평균 = 두 쪽이 좌우 같은 간격)
_sh27 = sum(_shs27) / len(_shs27)
_mk27 = {id(_q): [] for _q in _G26.parts}
for _a, _ah, _b, _bh in _pairs27: _mk27[id(_b)] = [rnd(_R27 @ (_b.hole(_bh)["pos"] - _pv27) + _pv27 + _sh27 + np.array([0.0, -1.0, 0.0]) * float(_b.extra.get("thick") or 5) / 2)]   # 초록 링 = 옮긴 뒤 블록 구멍 가운데(DB 연결점; 뷰어는 받는 쪽 링을 화살표 끝 − 방향×두께/2 에 그리므로 끝 = 구멍 + 방향×두께/2)
s27.move_made(_G26, _R27, pivot=_pv27, shift=tuple(_sh27), dir=[0, -1, 0], hover=mv.plate_hover(), group="mm27body", marks=_mk27, recv=[R16A, R16B])   # 뒤 차체가 앞 묶음 아래에서 올라와 만난다(앞 묶음이 내려오는 것과 같은 상대 움직임)
# ── 28 ── 교재 109쪽 28: 27번에서 합친 앞 묶음과 뒤 차체를 12볼트 2개와 너트 2개로 고정한다. 노랑 링 2 = 12볼트가 바깥(앞·뒤 ±Z)에서 8번 판 브라켓 다리 아랫줄 구멍(BL8 h8 / BRK8 h7)을 지나 앞쪽 끝 3단블록 구멍(R16A·R16B h2)으로, 너트는 블록 안쪽(8번 판 쪽)에서 받는다. 구멍 짝은 27번 그대로.
s28 = SKEL[27]; s28.kw.pop("noPart", None)
s28.note = "[교재 28] 합친 앞 묶음과 뒤 차체를 12볼트로 고정해요: 8번 판 브라켓 다리 바깥에서 12볼트를 넣고 앞쪽 끝 3단블록 구멍을 지나 안쪽에서 너트로 조여요(양쪽 하나씩)."
_RB28 = {1: R24, -1: np.diag([-1.0, 1.0, -1.0]) @ R24}   # +Z 쪽 볼트·너트 / −Z 쪽(세로축 180°)
BT28, NT28 = [], []
for _lg, _lh, _bk, _sg in ((BL8, "h8", R16A, -1), (BRK8, "h7", R16B, 1)):   # _sg = 그 쪽 바깥 방향(±Z)
    BT28.append(s28.attach("12볼트", _RB28[_sg], {"p1": (_lg, _lh)}, dir=[0, 0, _sg], joinOrder=3, hostPose=True))
    _pl28 = PL6.p[2] + _sg * (np.abs(PL6.R) @ (mv._size(PL6) / 2))[2]   # 안쪽에서 오는 너트 길의 끝 = 가운데 39프레임(6번)의 이쪽 면 — 블록 안쪽 면에서 그 면까지가 너트가 떠 있을 수 있는 자리
    _free28 = abs(_pl28 - (_bk.p[2] - _sg * (np.abs(_bk.R) @ (mv._size(_bk) / 2))[2])) - partlib.get("너트")["size"][1] / 2   # 블록 안쪽 면 − 39프레임 면 − 너트 반 두께(너트 몸이 면에 닿지 않게)
    NT28.append(s28.attach("너트", _RB28[_sg], {"p1": (_bk, "h2")}, dir=[0, 0, -_sg], joinOrder=3, hostPose=True, hover=round(_free28, 1)))
    _w28 = BT28[-1].peg("p1"); BT28[-1].extra["pegDepth"] = round(float(np.array(BT28[-1].extra["dir"], float) @ (np.array(BT28[-1].extra["marks"][0], float) - _w28["pos"])) + _w28["len"] / 2, 3)   # 다리·블록 두 장을 꿰는 볼트(9번과 같은 식)
# ── 29 ── 교재 109쪽 29: 앞 묶음 3단블록 4개(13번: +Z 쪽 BLK13A·B = z30·40, −Z 쪽 BLK13C·D = z−30·−40) 앞(+X) 면 돌기 3×2 두 곳(y0·10·20)에 판 둘이 +X 쪽에서 내려온다(링 = 검은 29프레임 8: 줄 둘(y10·20)×양끝 칸 2개씩 / 흰 59프레임 돌기 4: 줄(y0)×양끝 칸 2개씩 + 리벳 2).
#   흰 59프레임은 y0 줄 바깥(−y)으로 5줄(y0~−40)이 뻗어 y−30 줄(줄2) 양끝 칸(z±40)이 2단블록(10번 BLK10L·R) 앞(+X) 구멍에 꽂힌 리벳 위 돌기를 받는다. 판 긴 쪽 = Z, 칸 1 = −Z, 줄이 늘면 +Y.
s29 = SKEL[28]; s29.kw.pop("noPart", None)
s29.note = "[교재 29] 앞 묶음 블록 앞면 돌기 위로 검은 29프레임과 흰 59프레임을 나란히 내려요(검은 판 돌기 8곳·흰 판 돌기 4곳). 흰 판 양끝은 2단블록 구멍에 꽂은 리벳 2개가 받아요."
R_PL29 = np.array([[0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [1.0, 0.0, 0.0]])   # 판 긴 쪽(칸) → +Z, 줄 → +Y, 구멍 면 −y → −X(블록 쪽)
RV29 = mv.rivets(s29, BLK10R, ["h1"], R=rot_z(-90)) + mv.rivets(s29, BLK10L, ["h2"], R=rot_z(-90))   # 리벳 위 돌기 → +X (z+40 / z−40 쪽)
BK29 = mv.plate_on(s29, "29프레임", R_PL29, [(BLK13B, "p4", (9, 1)), (BLK13B, "p5", (9, 2)), (BLK13A, "p4", (8, 1)), (BLK13A, "p5", (8, 2)),
                                          (BLK13D, "p4", (1, 1)), (BLK13D, "p5", (1, 2)), (BLK13C, "p4", (2, 1)), (BLK13C, "p5", (2, 2))], joinOrder=2, hover=mv.plate_hover())
WH29 = s29.recv("59프레임", R_PL29, {"홀면 -y 열9·줄5": (BLK13B, "p3"), "홀면 -y 열8·줄5": (BLK13A, "p3"), "홀면 -y 열1·줄5": (BLK13D, "p3"), "홀면 -y 열2·줄5": (BLK13C, "p3"),
                                     "홀면 -y 열9·줄2": (RV29[0], "돌기면 +y 1"), "홀면 -y 열1·줄2": (RV29[1], "돌기면 +y 1")}, joinOrder=2, hover=mv.plate_hover())
A.steps[28].cam = (-2.84, 0.75, False, None, None, None); A.steps[28].camSrc = "eye"   # ⚠ 격자 없음 — 책 29번은 28번과 같은 쪽(−Z 쪽 위, 앞 묶음이 왼쪽 위)에서 본 구도(눈 카메라)
A.steps[27].cam = (-2.84, 0.75, False, None, None, None); A.steps[27].camSrc = "eye"   # ⚠ 격자 없음 — 책 28번은 −Z 쪽 위에서 바퀴(−X)가 오른쪽, 앞 묶음(아치 프레임)이 왼쪽 뒤인 구도(눈 카메라)
A.steps[26].cam = (-1.9, 0.7, False, None, None, [rnd(_a.hole(_ah)["pos"] + np.array([0.0, float(floor_lift(A, 27)), 0.0])) for _a, _ah, _b, _bh in _pairs27]);   # cam.rings 는 뷰어가 번호 lift 를 얹지 않는다 → 그 번호 lift 를 직접 더한다 A.steps[26].camSrc = "eye"   # ⚠ 격자 없음 — 책 27번은 −X 쪽 위에서 포크 바퀴가 가까이, 앞 묶음이 멀리 보이는 구도(눈 카메라)
A.steps[25].cam = (0.05, 0.65, False, None, None, None); A.steps[25].camSrc = "eye"   # ⚠ 격자 없음 — 책 26번은 24·25번과 같은 쪽(+Z, 위)에서 본 구도라 눈 카메라
A.steps[24].cam = (0.05, 0.65, False, None, None, None); A.steps[24].camSrc = "eye"   # ⚠ 격자 없음 — 책 25번은 24번과 같은 쪽(+Z, 위)에서 본 구도라 눈 카메라
A.steps[23].cam = (0.05, 0.65, False, None, None, None); A.steps[23].camSrc = "eye"   # ⚠ 격자 없음 — 책 24번은 23번과 같은 구도라 눈 카메라
A.steps[22].cam = (0.05, 0.65, False, None, None, None); A.steps[22].camSrc = "eye"   # ⚠ 격자 없음 — 책 23번은 22번과 같은 구도(+Z 쪽 위에서, 프레임 가로)라 눈 카메라
A.steps[21].cam = (0.05, 0.65, False, None, None, None); A.steps[21].camSrc = "eye"   # ⚠ 격자 없음 — 책 22번은 위에서 본 구도(프레임 가로, 판 세로, 아래쪽 +Z 에서)라 눈 카메라
A.steps[20].cam = (0.82, 0.82, False, None, None, None); A.steps[20].camSrc = "eye"   # ⚠ 격자 없음(바퀴 허브 하나) — 책 21번은 20번과 같은 쪽(+Z)에서 본 구도(눈 카메라)
A.steps[19].cam = (0.82, 0.82, False, None, None, None); A.steps[19].camSrc = "eye"   # ⚠ 격자 없음(블록 구멍 한 줄) — 책 20번은 18번과 같은 쪽(+Z)에서 본 구도(눈 카메라)
A.steps[17].cam = (0.82, 0.82, False, None, None, None); A.steps[17].camSrc = "eye"
A.steps[18].cam = (0.45, 0.85, False, None, None, None); A.steps[18].camSrc = "eye"   # ⚠ 격자 없음 — 책 19번은 바퀴 면이 거의 정면으로 보이는 구도(프레임 오른쪽·판 왼쪽 아래, 눈 카메라)
A.steps[16].cam = (0.82, 0.82, False, None, None, None); A.steps[16].camSrc = "fit"
A.steps[15].cam = (0.62, 0.78, False, None, None, None); A.steps[15].camSrc = "eye"   # ⚠ composefit 평균 3.33px(기준 미달) — 책 16번 구도를 눈 카메라로
A.steps[13].cam = (1.13, 0.72, False, None, None, None); A.steps[13].camSrc = "fit"
A.steps[14].cam = (1.13, 0.72, False, None, None, None); A.steps[14].camSrc = "eye"   # 책 15번도 13·14번과 같은 +X 쪽에서 본 구도(⚠ 격자 없음 — 눈 카메라)
A.steps[1].cam = (-0.37, 0.86, False, None, None, None); A.steps[1].camSrc = "eye"
A.steps[2].cam = (0.02, 0.73, False, None, None, None); A.steps[2].camSrc = "fit"
A.steps[3].cam = (0.03, 0.81, False, None, None, None); A.steps[3].camSrc = "fit"
A.steps[4].cam = (0.15, 0.44, False, None, None, None); A.steps[4].camSrc = "fit"
A.steps[5].cam = (0.30, 0.79, False, None, None, None); A.steps[5].camSrc = "fit"
A.steps[6].cam = (0.47, 0.52, False, None, None, None); A.steps[6].camSrc = "fit"
A.steps[7].cam = (0.48, 0.68, False, None, None, None); A.steps[7].camSrc = "fit"
A.steps[8].cam = (1.12, 0.86, False, None, None, None); A.steps[8].camSrc = "fit"
A.steps[9].cam = (1.12, 0.86, False, None, None, None); A.steps[9].camSrc = "eye"   # 책 10번은 9번과 같은 쪽에서 본 구도(⚠ 격자 미달 — 눈 카메라)
A.steps[10].cam = (1.12, 0.86, False, None, None, None); A.steps[10].camSrc = "eye"   # 책 11번도 10번과 같은 쪽에서 본 구도(⚠ 격자 없음 — 눈 카메라)
A.steps[11].cam = (1.12, 0.86, False, None, None, None); A.steps[11].camSrc = "eye"   # 책 12번도 11번과 같은 쪽에서 본 구도(⚠ 격자 없음 — 눈 카메라)
A.steps[12].cam = (1.12, 0.86, False, None, None, None); A.steps[12].camSrc = "eye"   # 책 13번도 12번과 같은 쪽에서 본 구도(⚠ 격자 없음 — 눈 카메라)
mv.auto_hover(A)
RV5.extra["preJoin"] = {"order": 1, "then": HN5.extra["joinOrder"], "hover": HN5.extra["hover"]}   # 리벳은 떠 있는 서보혼에 먼저 꽂힌 뒤 함께 축으로 내려온다
RV5.extra["guideShift"] = [float(x) * HN5.extra["hover"] for x in HN5.extra["dir"]]   # 리벳 화살표는 떠 있는 서보혼 구멍으로
# ── 5·6번: 책이 4번까지의 조립을 X축 180도 뒤집어(서보 위, 케이블은 그대로 −X) 조립한다(05_조립.md 5-7 ④). 제자리 좌표는 그대로 두고 화면 자세만 poseAt 으로 뒤집는다.
_old = [q for st in A.steps[:6] for q in st.parts]
_ys = [y for st in A.steps[:4] for q in st.parts for y in (float(q.p[1]) - float(np.abs(q.R[1]) @ np.array(q.conn["size"])) / 2, float(q.p[1]) + float(np.abs(q.R[1]) @ np.array(q.conn["size"])) / 2)]
_F = np.diag([1.0, -1.0, -1.0]); _c = np.array([0.0, (min(_ys) + max(_ys)) / 2, 0.0])   # 뒤집기 중심 = 1~4번 조립 높이 가운데(뒤집어도 차지하는 자리가 같다)
_flip = lambda v: [round(float(x), 3) + 0.0 for x in _c + _F @ (np.array(v, float) - _c)]
for q in _old:
    q.extra["poseAt"] = {k: {"p": _flip(q.p), "r": R_to_euler(_F @ q.R)} for k in (("6",) if q.step.index == 6 else ("5", "6"))}
for q in A.steps[4].parts + A.steps[5].parts:   # 새 부품의 안내점·띄움 방향은 뒤집힌 자세 기준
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
