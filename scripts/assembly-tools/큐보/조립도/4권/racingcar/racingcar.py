# 큐보 4권 레이싱 자동차(교재 92~100쪽) — 조립 프로그램(asmlib)으로 만든다.
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 30개 종류):
#   2단블록 15
#   3단블록 10
#   15프레임 4
#   17프레임 3
#   19프레임 3
#   115프레임 2
#   25프레임 7
#   29프레임 1
#   35프레임 8
#   39프레임 3
#   59프레임 4
#   515프레임 4
#   713프레임 1
#   리벳 36
#   부시 12
#   T축 1
#   축 4
#   큰기어 2
#   DC모터 2
#   메인보드 1
#   리모컨 1
#   중간바퀴 4
#   너트 10
#   8볼트 9
#   12볼트 1
#   서보모터 1
#   서보고정볼트 1
#   서보혼 1
#   리튬인산철 SET 1
#   5볼트 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib import *

A = Asm("cubo-4-racingcar", "레이싱 자동차", "교재 92~100쪽 · 레이싱 자동차 (1~45단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="리모컨·리튬인산철 SET 은 조립 번호에 나오지 않는 부품이라 조립 개수에 없어요", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("racingcar_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("racingcar_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.

_PAGE = {1: 92, 2: 92, 3: 93, 4: 93, 5: 93, 6: 93, 7: 93, 8: 93, 9: 94, 10: 94, 11: 94, 12: 94, 13: 94, 14: 94, 15: 95, 16: 95, 17: 95, 18: 95, 19: 95, 20: 95, 21: 96, 22: 96, 23: 96, 24: 96, 25: 96, 26: 96, 27: 97, 28: 97, 29: 97, 30: 97, 31: 97, 32: 97, 33: 98, 34: 98, 35: 98, 36: 98, 37: 98, 38: 98, 39: 99, 40: 99, 41: 99, 42: 99, 43: 99, 44: 99, 45: 100}
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True) for _n in range(1, 46)]
for _k in range(1, 46): A.steps[_k - 1].cam = (-0.79, 0.95, False, None, None, None); A.steps[_k - 1].camSrc = "guess"

# ── 1 ── 교재 92쪽 1: 검은 713프레임(긴 방향 Z, 13칸 = +Z 앞 끝, 줄1 = +X)에 리벳 4개, 흰 19프레임 2개를 긴 쪽 나란히 얹는다.
#   격자 P(0.9px)·cellmap 링: 리벳 = 판 열9·열12 × 줄2·줄6 = 프레임 h1·h4. 프레임 h5 = 판 끝줄(열13)에서 8볼트(위)·너트(판 아래). 앞 4칸은 판 밖(5칸 = 겹침).
import moves as mv
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 검은 713프레임에 리벳 4개를 꽂고 흰 19프레임 2개를 얹어요. 판 끝에서 5칸이 겹치게 하고, 끝 구멍에 8볼트를 위에서 넣고 판 아래에서 너트로 조여요."
_RZ = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float)   # 긴 방향(로컬 X) → +Z
P713 = s1.place("713프레임", _RZ, (0, 2.5, 0))
RV_L, F_L = mv.rivet_join(s1, P713, [(9, 2), (12, 2)], "19프레임", _RZ, ["h1", "h4"])   # +X(왼쪽) 프레임
RV_R, F_R = mv.rivet_join(s1, P713, [(9, 6), (12, 6)], "19프레임", _RZ, ["h1", "h4"])   # -X(오른쪽) 프레임
BT1 = [s1.attach("8볼트", np.eye(3), {"p1": (_f, "h5")}, joinOrder=3) for _f in (F_L, F_R)]
NT1 = [s1.attach("너트", np.eye(3), {"p1": (P713, _h)}, joinOrder=4) for _h in ("h26", "h78")]   # 열13 줄2·줄6, 판 아래에서
for _b in BT1: _b.extra["pegDepth"] = _b.conn["pegs"][0]["len"]   # 긴 나사 길이(5_부품사전 볼트 ⑤)
s1.cam = (0.47, 0.84, False, None, None, None); s1.camSrc = "fit"

# ── 2 ── 교재 92쪽 2: 서보모터 영점 잡기 안내(결합 없음). 눕힌 서보(출력축 위·선 먼 쪽)와 메인보드(OUTPUT 3 먼 쪽)를 나란히. 1번 판은 이 안내 그림에서만 숨긴다.
NL = chr(10)
s2 = SKEL[1]; s2.kw.pop("noPart", None); s2.kw["guideOnly"] = True; s2.kw["hideMade"] = {"1": "영점 안내 그림"}
s2.note = "[교재 2] ※ 서보모터 영점 잡기" + NL + "- 케이블의 검정색 선이 화살표 방향에 위치하도록 연결" + NL + "- 메인보드 OUT3에 서보모터를 연결한 다음 전원 켜기" + NL + "- 영점 조절이 끝나면 메인보드와 분리한 다음 조립 진행"
_half = lambda n, R: np.abs(np.array(R, float)) @ (np.array(partlib.get(n)["size"], float) / 2)
R_SV1 = np.diag([-1.0, 1.0, -1.0])   # 출력축 위, 로컬 +z(선) → -Z(먼 쪽)
SV1 = s2.place("서보모터", R_SV1, (0, float(_half("서보모터", R_SV1)[1]), 0))
MB1 = s2.place("메인보드", np.eye(3), (-float(_half("서보모터", R_SV1)[0] + _half("메인보드", np.eye(3))[0]) - 40.0, float(_half("메인보드", np.eye(3))[1]), 0))
SV1.extra["loose"] = True; MB1.extra["loose"] = True
import cubo_finish as _cf
s2.kw["bands"] = _cf.board_cables((np.array(MB1.p, float), np.array(MB1.R, float)), (np.array(SV1.p, float), np.array(SV1.R, float)), [], port="3")
s2.kw["bookMark"] = {"type": "caution", "label": "케이블의 검정색 선이 화살표 방향에 위치하도록 연결 · 메인보드 OUT3에 서보모터를 연결한 다음 전원 켜기 · 영점 조절이 끝나면 메인보드와 분리한 다음 조립 진행"}
for _k in range(3, 46): A.steps[_k - 1].kw.setdefault("hideMade", {})["2:%d" % s2.parts.index(MB1)] = "2번 메인보드(영점 뒤 분리, 44번에서 다시 쓴다)"
s2.cam = (0.0, 0.7, False, None, None, None); s2.camSrc = "eye"   # ⚠ 카메라: 판·구멍 줄 없음

# ── 3 ── 교재 93쪽 3: 2번 서보를 세워(출력축 위·선 +Z) 713프레임 가운데 줄(줄4) 끝 세 칸에 얹고 판 아래에서 서보고정볼트.
#   격자 P(1.2px)·cellmap: 초록 링 = 열13·열11 × 줄4(돌기 p2·p4), 노랑 = 열12 줄4(볼트, 서보 s2).
s3 = SKEL[2]; s3.kw.pop("noPart", None); s3.kw["bandsEnd"] = True
s3.note = "[교재 3] 서보모터를 검은 판 가운데 줄 끝에 끼우고, 판 아래에서 서보고정볼트를 넣어 조여요. 선은 앞쪽(19프레임이 나간 쪽)이에요."
_hv3 = mv._len_along(SV1, np.array([0.0, -1.0, 0.0])) + mv.auto_hover.__defaults__[0]   # 띄움 = 자기 길이 + 기본 간격
_g3 = Group("서보모터", [SV1])
s3.move_made(_g3, np.eye(3) @ SV1.R.T, pivot=tuple(float(v) for v in SV1.p), dir=[0, 1, 0], hover=round(_hv3, 1), group="3servo")   # 먼저 돌리고
s3.move_made(_g3, np.eye(3), shift=merge_shift(SV1, "p2", P713, "h52"), dir=[0, 1, 0], hover=round(_hv3, 1), group="3servo")   # 돌기 p2 → 열13 줄4
s3.kw["moveMade"]["2:%d" % s2.parts.index(SV1)]["marks"] = [m for m in join_marks(SV1, [P713]) if np.linalg.norm(np.array(m, float)[[0, 2]] - P713.hole("h51")["pos"][[0, 2]]) > 1]   # 가운데(p3)는 볼트 자리 — 책은 초록 2 + 노랑 1
BT3 = s3.attach("서보고정볼트", np.diag([1.0, -1.0, -1.0]), {"p1": (P713, "h51")}, dir=[0, -1, 0], joinOrder=2, hover=2 * mv.plate_hover())   # 열12 줄4, 판 아래에서 — 판에 가리지 않게 책처럼 멀리
s3.cam = (0.78, 0.91, False, None, None, None); s3.camSrc = "fit"

# ── 4 ── 교재 93쪽 4: 검은 515프레임(긴 방향 Z, 5줄 = X)을 19프레임이 713 앞으로 나온 h6~h9 아래에 받친다("4칸" = 뒤 끝 4줄 겹침, 뒤 끝줄 = h6).
#   격자 P(0.3px): 리벳 = 515 뒤에서 2·4번째 칸 × 줄1·줄5(19프레임 h7·h9), 노랑 = 3번째 칸(h8) — 8볼트(위)·너트(515 아래). 리벳은 515에 꽂힌 채 같이 올라온다(carriedByHost).
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 검은 판에 리벳 4개를 꽂아 흰 19프레임 아래에서 끼워요. 판 끝에서 4칸이 겹치게 하고, 가운데 칸에 8볼트를 위에서 넣고 판 아래에서 너트로 조여요."
_D = [0, -1, 0]
RV4 = [s4.attach("리벳", np.eye(3), {"돌기면 +y 1": (_f, _h)}, rivet=True, dir=_D) for _f in (F_L, F_R) for _h in ("h7", "h9")]
P515 = s4.recv("515프레임", _RZ, {"홀면 +y 열%d·줄%d" % (_c, _r): (RV4[_i], "돌기면 -y 1") for _i, (_c, _r) in enumerate([(2, 1), (4, 1), (2, 5), (4, 5)])}, dir=_D, hover=mv.plate_hover(), joinOrder=1)
for _r4 in RV4: _r4.extra.update(joinOrder=1, hover=P515.extra["hover"], carriedByHost=True)
BT4 = [s4.attach("8볼트", np.eye(3), {"p1": (_f, "h8")}, joinOrder=3) for _f in (F_L, F_R)]
NT4 = [s4.attach("너트", np.eye(3), {"p1": (P515, "홀면 -y 열3·줄%d" % _r)}, joinOrder=4, hover=3 * mv.plate_hover()) for _r in (1, 5)]   # 책처럼 두 너트가 515 아래로 보이게
for _b in BT4: _b.extra["pegDepth"] = _b.conn["pegs"][0]["len"]   # 긴 나사 길이(5_부품사전 볼트 ⑤)
s4.cam = (1.00, 0.84, False, [(-15, 0, -25), (15, 80, 195)], None, None); s4.camSrc = "fit"   # focus 2점 = 화면 거리(판이 안 잘리고 책처럼 크게)

# ── 5 ── 교재 93쪽 5: 흰 115프레임(긴 방향 X)을 515 아래에 가로로 받친다. 링(격자 P 0.48px) = 515 앞(+Z) 끝에서 7번째 칸(열9) × 줄2·줄4 → 115 h9·h7, 노랑 = 줄3(h8) 8볼트(위)·너트(115 아래). 115 는 판 양옆으로 5칸씩.
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 검은 판 아래에 리벳 2개를 꽂고 흰 115프레임을 가로로 끼워요. 가운데 칸에 8볼트를 위에서 넣고 프레임 아래에서 너트로 조여요."
RV5 = [s5.attach("리벳", np.eye(3), {"돌기면 +y 1": (P515, "홀면 -y 열9·줄%d" % _r)}, rivet=True, dir=_D) for _r in (2, 4)]
for _r5 in RV5: _r5.extra["joinOrder"] = 1
P115 = s5.recv("115프레임", np.eye(3), {"h9": (RV5[0], "돌기면 -y 1"), "h7": (RV5[1], "돌기면 -y 1")}, dir=_D, hover=mv.plate_hover(), joinOrder=2)
BT5 = s5.attach("8볼트", np.eye(3), {"p1": (P515, "홀면 +y 열9·줄3")}, joinOrder=3)
NT5 = s5.attach("너트", np.eye(3), {"p1": (P115, "h8")}, joinOrder=4, hover=2 * mv.plate_hover())
BT5.extra["pegDepth"] = BT5.conn["pegs"][0]["len"]   # 긴 나사 길이(5_부품사전 볼트 ⑤)
s5.cam = (0.92, 0.87, False, [(-15, 0, -25), (15, 60, 195)], None, None); s5.camSrc = "fit"   # focus 2점 = 화면 거리(판이 안 잘리고 책처럼 크게)

# ── 6 ── 교재 93쪽 6: 35프레임 2장(X 3칸 × Z 5칸)을 115 양 끝(h1·h15) 위에 리벳 1개씩. 리벳은 판의 바깥쪽 열·앞(+Z) 끝 구멍, 판은 뒤(-Z)로·안쪽 3칸(h1~h3, h13~h15).
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 흰 115프레임 양 끝에 리벳을 1개씩 꽂고 35프레임을 1장씩 끼워요. 판은 뒤쪽으로 뻗어요."
RV6L, F35L = mv.rivet_join(s6, P115, ["h15"], "35프레임", _RZ, ["h13"])   # +X(로봇 왼쪽)
RV6R, F35R = mv.rivet_join(s6, P115, ["h1"], "35프레임", _RZ, ["h15"])    # -X(오른쪽)
s6.cam = (0.77, 0.62, False, None, None, None); s6.camSrc = "fit"

# ── 7 ── 교재 93쪽 7: DC모터 2개를 아래 35프레임 가운데 열의 앞에서 2·4번째 줄(h11·h5)에 꽂고 그 위에 35프레임을 1장씩 얹는다. ※ 모터 방향 주의 — 십자 소켓 앞(+Z)·선 뒤(-Z), 6구멍 면은 바깥.
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] DC모터 2개를 35프레임에 꽂고 그 위에 35프레임을 1장씩 얹어요. ※ 모터 방향 주의: 빨간 십자가 앞, 선이 뒤, 구멍 6개 면이 바깥이에요."
s7.kw["bookMark"] = {"type": "caution", "label": "모터 방향 주의"}
_DCL = orient("DC모터", {"홀면 -y": "+X", "돌기면 +x": "아래"})   # +X(로봇 왼쪽)
_DCR = orient("DC모터", {"홀면 -y": "-X", "돌기면 +x": "위"})     # -X(오른쪽)
M7L = mv.pegs_into(s7, "DC모터", _DCL, F35L, ["h11", "h5"], pegs=["p4", "p3"])
M7R = mv.pegs_into(s7, "DC모터", _DCR, F35R, ["h11", "h5"], pegs=["p6", "p5"])
T35L = mv.plate_on(s7, "35프레임", _RZ, [(M7L, "p6", "h11"), (M7L, "p5", "h5")], joinOrder=2)
T35R = mv.plate_on(s7, "35프레임", _RZ, [(M7R, "p4", "h11"), (M7R, "p3", "h5")], joinOrder=2)
s7.cam = (0.79, 0.67, False, None, None, None); s7.camSrc = "fit"
# 모터 흰 돌기(선이 나오는 곳, 5_부품사전) — +X(로봇 왼쪽) 모터 빨강, -X 파랑. 띄운 모터를 따라간다(follow). 새 창고 번호에서는 숨긴다.
def _nub(pt, col):
    return {"pts": [[round(float(v), 2) for v in pt.p + pt.R @ np.array((0, -16.5, z), float)] for z in (25.0, 28.4)], "closed": False, "r": 2.75, "color": col, "follow": "7:%d" % s7.parts.index(pt)}
s7.kw["bands"] = [_nub(M7L, 0xef4444), _nub(M7R, 0x38a3ff)]
s7.kw["bandsHideAt"] = [8, 10, 14, 17, 18, 19, 21, 24, 25, 27, 29, 30, 32, 33, 34, 35, 36]

# ── 8 ── 교재 93쪽 8: 새 창고. 진회색 35프레임(긴 쪽 X) 앞(+Z)에 검은 25프레임을 긴 변끼리 붙이고, 3단블록 2개를 양 끝 열에 Z 방향으로 꽂는다(돌기 1개는 35, 2개는 25).
s8 = SKEL[7]; s8.kw.pop("noPart", None); s8.kw["slot"] = 2; s8.kw["hideMade"] = {str(j): "다른 창고 조립품" for j in range(1, 8)}
s8.note = "[교재 8] 35프레임과 검은 25프레임을 긴 쪽끼리 붙여 놓고, 3단블록 2개를 양 끝에 꽂아요."
P35_8 = s8.place("35프레임", np.eye(3), (0, 2.5, 0))
P25_8 = s8.place_next("25프레임", np.eye(3), "h1", P35_8, "h3", (0, 0, 10))   # 긴 변끼리 붙음(한 칸 = 10mm)
_RB8 = orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+X"})
B8L = s8.attach("3단블록", _RB8, {"p3": (P35_8, "h15"), "p4": (P25_8, "h9"), "p5": (P25_8, "h10")})
B8R = s8.attach("3단블록", _RB8, {"p3": (P35_8, "h3"), "p4": (P25_8, "h1"), "p5": (P25_8, "h2")})
s8.cam = (-0.47, 0.86, False, None, None, None); s8.camSrc = "fit"

# ── 10 ── 교재 94쪽 10: 새 창고. 흰 115프레임(긴 쪽 X) 아래에 빨간 17프레임. 17 의 h1·h7 에 꽂은 리벳 2개가 115 의 h5·h11 에 아래에서 끼워지고(초록 링 2), 115 h8 = 17 h4 는 8볼트(위)·너트(17 아래)(노랑 1).
s10 = SKEL[9]; s10.kw.pop("noPart", None); s10.kw["slot"] = 2
s10.note = "[교재 10] 빨간 17프레임 양 끝에 리벳을 꽂아 흰 115프레임 아래에서 끼워요. 가운데 구멍에 8볼트를 위에서 넣고 빨간 프레임 아래에서 너트로 조여요."
P115_10 = s10.place("115프레임", np.eye(3), (0, 2.5 + partlib.get("17프레임")["size"][1], 0))   # 아래에 붙는 17 두께만큼 올려 17 이 바닥에 놓인다(A4)
RV10 = [s10.attach("리벳", np.eye(3), {"돌기면 +y 1": (P115_10, _h)}, rivet=True, dir=[0, -1, 0]) for _h in ("h5", "h11")]
P17_10 = s10.recv("17프레임", np.eye(3), {"h1": (RV10[0], "돌기면 -y 1"), "h7": (RV10[1], "돌기면 -y 1")}, dir=[0, -1, 0], hover=mv.plate_hover(), joinOrder=2)
for _r10 in RV10: _r10.extra.update(joinOrder=1, hover=P17_10.extra["hover"], carriedByHost=True)
BT10 = s10.attach("8볼트", np.eye(3), {"p1": (P115_10, "h8")}, joinOrder=3)
NT10 = s10.attach("너트", np.eye(3), {"p1": (P17_10, "h4")}, joinOrder=4, hover=2 * mv.plate_hover())
BT10.extra["pegDepth"] = BT10.conn["pegs"][0]["len"]   # 긴 나사 길이(5_부품사전 볼트 ⑤)
s10.cam = (0.51, 0.71, False, None, None, None); s10.camSrc = "fit"

mv.auto_hover(A)
mv.recenter_set(A, [8], slot=2)

# ── 9 ── 교재 94쪽 9: 8번 묶음을 세워(35 위·검은 25 아래, 블록은 앞 +Z) 아래 끝 돌기 2개를 4번 515 판 열9(5번 리벳·8볼트 줄) 줄1·줄5에 꽂는다(초록 링 2). 새 부품 없음.
s9 = SKEL[8]; s9.kw["madeNoPart"] = True
s9.note = "[교재 9] 8번에서 만든 것을 세워서, 3단블록 아래 돌기 2개를 검은 판의 리벳 2개 바깥 구멍에 끼워요. 세울 때 진회색 판이 위, 검은 판이 아래예요."
_R9 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)   # tiltjoin.py R "0,1,0=0,0,1" "0,0,1=0,-1,0" — 윗면 → +Z, 25(+Z) → 아래
_g9 = Group("8번 묶음", [P35_8, P25_8, B8L, B8R])
_hv9 = mv._len_along(B8L, mv._pose(B8L)[1] @ np.array((1.0, 0.0, 0.0))) + mv.auto_hover.__defaults__[0]   # 블록 긴 축(로컬 x) 길이 + 기본 간격
s9.move_made(_g9, _R9, pivot=tuple(float(v) for v in P35_8.p), dir=[0, 1, 0], hover=_hv9, group="9wall")   # 먼저 세우고
from asmlib import _item
_H9 = [_item(P515, mv._hole((9, _r), "+y"), "홀")[0] for _r in (1, 5)]
_near9 = lambda b: min(_H9, key=lambda h: abs(P515.hole(h)["pos"][0] - b.peg("p2")["pos"][0]))   # 블록과 같은 쪽 줄
s9.move_made(_g9, np.eye(3), shift=merge_shift(B8L, "p2", P515, _near9(B8L)), dir=[0, 1, 0], hover=_hv9, group="9wall")   # 아래 끝 돌기 p2 → 열9
s9.kw["moveMade"]["8:%d" % s8.parts.index(B8L)]["marks"] = join_marks(B8L, [P515])
s9.kw["moveMade"]["8:%d" % s8.parts.index(B8R)]["marks"] = join_marks(B8R, [P515])
s9.cam = (0.65, 0.72, False, None, None, None); s9.camSrc = "fit"

# ── 11 ── 교재 94쪽 11: 본체. 리벳 2개를 모터 위 35프레임 바깥 열·앞(+Z) 끝 구멍(x=±70)에 꽂고, 10번 묶음(115+17)을 위에서 내려 3단블록 윗 돌기 2개를 17 h2·h6 에, 리벳 2개를 115 h1·h15 에 끼운다(초록 링 4).
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 모터 위 35프레임 앞쪽 바깥 구멍에 리벳을 1개씩 꽂고, 10번에서 만든 프레임을 위에서 내려 3단블록 돌기와 리벳에 끼워요."
RV11L = mv.rivets(s11, T35L, ["h13"])[0]   # +X 모터 위
RV11R = mv.rivets(s11, T35R, ["h15"])[0]   # -X 모터 위
_g11 = Group("10번 묶음", [P115_10, P17_10] + RV10 + [BT10, NT10])
for _q in _g11.parts: _q.extra["settleOrder"] = 2   # 재생 순서: 새 리벳(1)이 먼저, 묶음이 그다음
s11.move_made(_g11, np.eye(3), shift=tuple(float(v) for v in -merge_shift(B8L, "p1", P17_10, "h6")), dir=[0, 1, 0], hover=mv.plate_hover(), group="11top", marks="auto", recv=(P115_10, P17_10))   # 블록 윗 돌기 → 17 구멍
s11.cam = (0.73, 0.90, False, None, None, None); s11.camSrc = "fit"

# ── 12 ── 교재 94쪽 12: 2단블록 2개를 앞(+Z)에서, 115 위로 올라온 35프레임 맨 윗줄 구멍(y=50) 1·2열과 4·5열에 끼운다(초록 링 4). 블록은 115 윗면에 앉고, 윗 구멍은 위, 앞 돌기 2개는 +Z(13번).
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 2단블록 2개를 앞에서 35프레임 맨 윗줄 구멍에 끼워요. 블록의 구멍 면이 위를 봐요."
_top35 = sorted([h for h in P35_8.conn["holes"] if P35_8.hole(h["id"])["pos"][1] > P35_8.p[1] + 5], key=lambda h: P35_8.hole(h["id"])["pos"][0])   # 맨 윗줄, -X 부터
_t = [h["id"] for h in _top35]
B12 = [s12.attach("2단블록", np.eye(3), {"p6": (P35_8, _t[_i]), "p5": (P35_8, _t[_i + 1])}) for _i in (0, 3)]
mv.auto_hover(A)
B12[0].extra["hover"] = B12[1].extra["hover"] + mv._len_along(B12[1], np.array((0.0, 0.0, 1.0))) + mv.hovercheck.MIN_GAP   # 책: 왼쪽(-X) 블록이 더 멀리 — 결합 전에 두 블록이 맞닿지 않게
s12.cam = (0.57, 0.90, False, None, None, None); s12.camSrc = "fit"

# ── 13 ── 교재 94쪽 13: 리벳 2개를 2단블록 윗 구멍 바깥 칸(x=±20)에 위에서 꽂고, 진회색 35프레임(긴 쪽 X, 세워서)을 앞(+Z)에서 -Z 로 끼운다.
#   링: 35 윗줄 1·2·4·5열 = 2단블록 앞 돌기 4개, 아랫줄 1·5열 = 3단블록 앞 돌기 2개(y=30) — 초록 6.
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 2단블록 위 바깥 구멍에 리벳을 1개씩 꽂고, 진회색 35프레임을 앞에서 블록 돌기에 끼워요. 윗줄 4곳은 2단블록, 아랫줄 양 끝 2곳은 3단블록 돌기예요."
RV13 = mv.rivets(s13, B12[0], ["h1"]) + mv.rivets(s13, B12[1], ["h2"])
P35_13 = s13.recv("35프레임", _R9, {"h1": (B12[0], "p3"), "h4": (B12[0], "p4"), "h10": (B12[1], "p3"), "h13": (B12[1], "p4"), "h3": (B8R, "p7"), "h15": (B8L, "p7")}, dir=[0, 0, 1], hover=B12[0].extra["hover"], joinOrder=2)
mv.auto_hover(A)
s13.cam = (0.76, 1.04, False, None, None, None); s13.camSrc = "fit"
# ── 14 ── 교재 94쪽 14: 새 창고. 아래 59프레임(긴 쪽 X 9칸, 5줄 Z)에 2단블록 5개를 세우고 위 59프레임을 위에서 내린다. 위 초록 링 10 = 뒤 줄1·2의 열1·5·9, 앞 줄4·5의 열3·7.
#   블록: 위·아래 돌기 2개씩이 Z 로 나란히, 옆 돌기(p1·p2)는 앞뒤(±Z), 구멍 축은 X. 책은 블록이 아래 판에 꽂힌 모습(seated).
s14 = SKEL[13]; s14.kw.pop("noPart", None); s14.kw["slot"] = 2; s14.kw["hideMade"] = {str(j): "다른 창고 조립품" for j in range(1, 14)}
s14.note = "[교재 14] 흰 59프레임에 2단블록 5개를 세워 꽂고, 흰 59프레임을 위에서 덮어요. 블록은 뒤 3개, 앞 2개로 엇갈려요."
P59A14 = s14.place("59프레임", np.eye(3), (0, 2.5, 0))
_h59 = lambda c, r: "h%d" % ((c - 1) * 5 + r)   # 59프레임 구멍: 열1 = -X, 줄1 = 뒤(-Z)
_R14 = orient("2단블록", {"돌기면 +z": "위", "돌기면 +x": "+Z"})
_AT14 = [(1, 1), (5, 1), (9, 1), (3, 4), (7, 4)]   # (열, 두 줄 중 뒤 줄)
B14 = [s14.attach("2단블록", _R14, {"p6": (P59A14, _h59(c, r)), "p5": (P59A14, _h59(c, r + 1))}, seated=True) for c, r in _AT14]
P59B14 = s14.recv("59프레임", np.eye(3), {_h59(c, r + _d): (B14[_i], _pg) for _i, (c, r) in enumerate(_AT14) for _d, _pg in ((0, "p3"), (1, "p4"))}, joinOrder=2, hover=2 * mv.plate_hover())   # 책처럼 높이 띄워 블록 5개가 다 보이게
mv.auto_hover(A)
s14.cam = (-0.05, 0.64, False, None, None, None); s14.camSrc = "fit"

# ── 15 ── 교재 95쪽 15: 14번 묶음을 X축으로 90° 세워(14번의 +Z → 아래) 본체 515 판 앞(+Z) 끝에서 2번째 칸(열14) 줄1·줄5에 앞 블록 2개의 아래 돌기를 꽂는다(초록 링 2). 새 부품 없음.
s15 = SKEL[14]; s15.kw["madeNoPart"] = True
s15.note = "[교재 15] 14번에서 만든 것을 세워서, 아래로 온 블록 돌기 2개를 검은 판 앞에서 2번째 칸 구멍에 끼워요. 블록 3개의 돌기는 위를 봐요."
_g15 = Group("14번 묶음", [P59A14, P59B14] + B14)
_hv15 = mv._len_along(P59A14, np.array((0.0, 0.0, 1.0))) + mv.auto_hover.__defaults__[0]   # 세운 묶음 높이(59프레임 5줄) + 기본 간격 — 책처럼 판 아래로 화살표가 보이게
s15.move_made(_g15, _R9, pivot=tuple(float(v) for v in P59A14.p), dir=[0, 1, 0], hover=_hv15, group="15wall")   # 먼저 세우고
_H15 = [_item(P515, mv._hole((14, _r), "+y"), "홀")[0] for _r in (1, 5)]
_near15 = lambda b: min(_H15, key=lambda h: abs(P515.hole(h)["pos"][0] - b.p[0]))
_down15 = min(("p1", "p2"), key=lambda g: B14[3].peg(g)["pos"][1])   # 앞 블록의 아래로 온 옆 돌기
s15.move_made(_g15, np.eye(3), shift=merge_shift(B14[3], _down15, P515, _near15(B14[3])), dir=[0, 1, 0], hover=_hv15, group="15wall")
for _b in B14[3:]: s15.kw["moveMade"]["14:%d" % s14.parts.index(_b)]["marks"] = join_marks(_b, [P515])
s15.cam = (0.77, 0.82, False, None, None, None); s15.camSrc = "fit"

# ── 16 ── 교재 95쪽 16: 리벳 4개를 앞(+Z) 59프레임 앞면 양 끝 열(열1·열9)의 아래 두 줄(14번 줄4·줄5)에 꽂고, 검은 29프레임(긴 쪽 X 9칸, 2줄 세로)을 앞에서 끼운다(초록 링 4+4).
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 앞 흰 판 아래 양 끝에 리벳을 2개씩 꽂고, 검은 29프레임을 앞에서 끼워요."
RV16 = mv.rivets(s16, P59B14, [_h59(1, 4), _h59(1, 5), _h59(9, 4), _h59(9, 5)], R=_R9, hostPose=True)   # 책은 꽂힌 모양이지만 G1 대로 결합 전(띄움·화살표)으로
P29 = mv.plate_on_rivets(s16, "29프레임", _R9, RV16, ["h1", "h2", "h17", "h18"], hostPose=True, dir=[0, 0, 1], hover=mv._len_along(P59B14, np.array((0.0, 0.0, 1.0))))   # 띄움 = 59프레임 5줄 높이
mv.auto_hover(A)
s16.cam = (0.54, 1.14, False, None, None, None); s16.camSrc = "fit"
# ── 17 ── 교재 95쪽 17: 새 창고. 아래 빨간 15프레임(긴 쪽 X, 눕힘)의 2·4번 구멍에 리벳 2개, 같은 방향의 15프레임을 위에서 내려 2·4번 구멍에 받는다(초록 링 2). 18번 17프레임이 이 두 겹 위에 온다.
s17 = SKEL[16]; s17.kw.pop("noPart", None); s17.kw["slot"] = 2; s17.kw["hideMade"] = {str(j): "다른 창고 조립품" for j in range(1, 17)}
s17.note = "[교재 17] 빨간 15프레임의 두 번째·네 번째 구멍에 리벳을 꽂고, 같은 15프레임을 위에서 덮어요."
P15A17 = s17.place("15프레임", np.eye(3), (0, 2.5, 0))
RV17, P15B17 = mv.rivet_join(s17, P15A17, ["h2", "h4"], "15프레임", np.eye(3), ["h2", "h4"])
mv.auto_hover(A)
s17.cam = (-0.38, 0.83, False, None, None, None); s17.camSrc = "fit"
# ── 18 ── 교재 95쪽 18: 17번 두 겹(15+15)의 1·5번 구멍에 리벳 2개, 그 위에 빨간 17프레임(1~5번 구멍을 맞춰 6·7번이 +X 로 뻗음), 3번 구멍에 12볼트(위)·너트(아래). 링 초록 2 + 노랑 1.
s18 = SKEL[17]; s18.kw.pop("noPart", None); s18.kw["slot"] = 2; s18.kw["hideMade"] = {str(j): "다른 창고 조립품" for j in range(1, 17)}
s18.note = "[교재 18] 17번에서 만든 프레임의 첫 번째·다섯 번째 구멍에 리벳을 꽂고 17프레임을 덮어요. 세 번째 구멍에 12볼트를 위에서 넣고 아래에서 너트로 조여요."
RV18, P17_18 = mv.rivet_join(s18, P15B17, ["h1", "h5"], "17프레임", np.eye(3), ["h1", "h5"])
BT18 = s18.attach("12볼트", np.eye(3), {"p1": (P17_18, "h3")}, joinOrder=3)
BT18.extra["pegDepth"] = BT18.conn["pegs"][0]["len"]   # 긴 나사 길이(5_부품사전 볼트 ⑤)
NT18 = s18.attach("너트", np.eye(3), {"p1": (P15A17, "h3")}, joinOrder=4, hover=2 * mv.plate_hover())
mv.auto_hover(A)
s18.cam = (-0.44, 0.63, False, None, None, None); s18.camSrc = "fit"
# 19 재생 순서: 팔(서보혼·17프레임) → T축 → 부시 2개(손으로 끼우는 순서)
# ── 19 ── 교재 95쪽 19: T축(머리 위)이 위에서부터 ① 18번 묶음의 17프레임 끝(h7) ② 서보혼 끝(h1) ③ 새 17프레임 끝(h1) ④·⑤ 부시 순으로 지난다. 벌어진 방향은 책 19: 묶음 -X, 새 17프레임 +X, 서보혼 +Z(돌기 위). 움직이는 관절(T축).
s19 = SKEL[18]; s19.kw.pop("noPart", None); s19.kw["slot"] = 2; s19.kw["hideMade"] = {str(j): "다른 창고 조립품" for j in range(1, 17)}
s19.note = "[교재 19] T축을 18번 묶음의 끝 구멍, 서보혼 끝 구멍, 17프레임 끝 구멍에 차례로 꿰고 아래에서 부시 2개를 끼워요."
T19 = s19.attach("T축", np.diag([1.0, -1.0, -1.0]), {"p1": (P17_18, "h7")}, dir=[0, 1, 0], joinOrder=3)
mv.slide_end(T19, "+y", float(P17_18.hole("h7")["pos"][1]) + P17_18.hole("h7")["len"] / 2, end="+")   # 머리 윗면 = 17프레임 윗면(K0)
_RH19 = np.column_stack([(0, 0, 1), (0, -1, 0), (1, 0, 0)]).astype(float)   # 뒤집어 돌기 위, 긴 쪽(h1→육각)이 +Z
HN19 = s19.recv("서보혼", _RH19, {"h1": (T19, "p1")}, dir=[0, -1, 0], against=P17_18, holeThick=True, joinOrder=1)
F17_19 = s19.recv("17프레임", np.eye(3), {"h1": (T19, "p1")}, dir=[0, -1, 0], against=HN19, holeThick=True, joinOrder=2)
BU19A = mv.on_shaft(s19, "부시", T19, "-y", against=F17_19, joinOrder=4)
BU19B = mv.on_shaft(s19, "부시", T19, "-y", against=BU19A, joinOrder=5)
mv.auto_hover(A)
s19.cam = (0.88, 0.90, False, None, None, None); s19.camSrc = "fit"
# ── 20 ── 교재 95쪽 20: 조향 링크(17~19번)를 본체로 옮긴다. 링: 뒤-왼쪽(-X)·앞-오른쪽(+X) 35프레임의 뒤쪽 끝(-Z) 가운데 열(h2, x=±60)에 리벳(초록 2), 서보혼 육각 → 서보 축 + 5볼트(노랑 1).
#   격자 P(mkfit3d 2.25px): 리벳 = (±60, 110). 얇은 팔(17프레임) → -X 리벳, 두꺼운 팔(18번 묶음) → +X 리벳, 서보혼 = T축에서 서보 쪽(-Z). 팔 V 각도는 T축 둘레로 리벳을 향하게(길이·DB 그대로).
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] 모터 위 검은 판 2장의 뒤쪽 가운데 구멍에 리벳을 1개씩 꽂고, 17~19번에서 만든 조향 링크를 내려요. 얇은 팔은 왼쪽 리벳, 두꺼운 팔은 오른쪽 리벳에 끼우고, 서보혼을 서보모터 축에 끼운 뒤 5볼트로 조여요."
RV20L = mv.rivets(s20, T35R, ["h2"])[0]   # 뒤-왼쪽(-X)
RV20R = mv.rivets(s20, T35L, ["h2"])[0]   # 앞-오른쪽(+X)
_pv20 = np.array(T19.p, float)   # T축 = 관절 중심
_R180 = np.diag([-1.0, 1.0, -1.0])   # 위에서 본 반 바퀴: 서보혼이 서보 쪽(-Z), 17프레임이 -X
_tmp20 = Part("서보혼", _R180 @ HN19.R, _R180 @ (HN19.p - _pv20) + _pv20, s20)
_sh20 = SV1.peg("p1")["pos"] - _tmp20.hole("hex")["pos"]   # 육각 구멍 ↔ 서보 축
_T20 = _pv20 + _sh20
def _toward(d0, rv):
    """T축 둘레 회전: 지금 팔 방향 d0(수평)를 리벳 쪽으로."""
    d1 = np.array(rv.p, float) - _T20; d1[1] = 0; d1 /= np.linalg.norm(d1)
    a = np.arctan2(d0[2] * d1[0] - d0[0] * d1[2], d0[0] * d1[0] + d0[2] * d1[2])
    return np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
_thick20 = [P15A17] + RV17 + [P15B17] + RV18 + [P17_18, BT18, NT18]
_hv20 = mv.plate_hover()
def _play(end, rv, R):
    """팔 h1↔h7(60mm)보다 T축↔리벳이 조금 멀다(0.8mm) — 구멍 여유를 T축 쪽과 리벳 쪽이 반씩 나눈다."""
    d = np.array(rv.p, float) - (R @ (end - _pv20) + _pv20 + _sh20); d[1] = 0
    return d / 2
_RT = _toward(np.array((1.0, 0, 0)), RV20R) @ _R180
_RF = _toward(np.array((-1.0, 0, 0)), RV20L) @ _R180
for _ps, _R, _d in ((_thick20, _RT, _play(P15A17.hole("h1")["pos"], RV20R, _RT)), ([F17_19], _RF, _play(F17_19.hole("h7")["pos"], RV20L, _RF)), ([HN19, T19, BU19A, BU19B], _R180, 0.0)):
    for _q in _ps: _q.extra["settleOrder"] = 2   # 재생 순서: 리벳(1) → 조향 링크(2) → 5볼트(3)
    s20.move_made(Group("조향 링크", _ps), _R, pivot=tuple(float(v) for v in _pv20), shift=tuple(float(v) for v in _sh20 + _d), dir=[0, 1, 0], hover=_hv20, group="20link")
for _q in (P15A17, F17_19, HN19):
    _k = "%d:%d" % (_q.step.index, _q.step.parts.index(_q))
    s20.kw["moveMade"][_k]["marks"] = join_marks(_q, [RV20L, RV20R, SV1]); s20.kw["moveMade"][_k]["recv"] = True
BT20 = s20.attach("5볼트", np.eye(3), {"p1": (SV1, "s1")}, joinOrder=3, hover=2 * mv.plate_hover())
mv.slide_end(BT20, "+y", float(HN19.hole("h1")["pos"][1]) + HN19.hole("h1")["len"] / 2, end="+")   # 머리 윗면 = 서보혼 윗면(K0)
BT20.extra["pegDepth"] = BT20.conn["pegs"][0]["len"]
mv.auto_hover(A)
s20.cam = (1.17, 0.72, False, None, None, None); s20.camSrc = "fit"
# ── 21 ── 교재 96쪽 21: 새 창고. 아래 25프레임(긴 쪽 X, 5열×2줄, 눕힘)에 2단블록 4개를 꽂은 모습(양 끝 돌기 ±X, 가운데 열3에서 마주 봄), 위 25프레임을 위에서 내린다. 초록 링 8 = 열1·2·4·5 × 2줄.
#   격자 U(위 판, holefit 0.48px)·P(mkfit3d 2.03px, 블록 윗돌기 링 8 + 앞면 구멍 4).
s21 = SKEL[20]; s21.kw.pop("noPart", None); s21.kw["slot"] = 2; s21.kw["hideMade"] = {str(j): "다른 창고 조립품" for j in range(1, 21)}
s21.note = "[교재 21] 25프레임에 2단블록 4개를 좌우 2개씩 꽂고, 25프레임을 위에서 덮어요. 블록의 끝 돌기는 양옆을 향하고 가운데 칸은 비어요."
P25A21 = s21.place("25프레임", np.eye(3), (0, 2.5, 0))
_h25 = lambda c, r: "h%d" % ((c - 1) * 2 + r)   # 25프레임 구멍: 열1 = -X, 줄1 = 뒤(-Z)
_R21 = orient("2단블록", {"돌기면 +z": "위", "돌기면 +x": "+X"})
_AT21 = [(1, 1), (1, 2), (4, 1), (4, 2)]   # (왼 열, 줄)
B21 = [s21.attach("2단블록", _R21, {"p6": (P25A21, _h25(c, r)), "p5": (P25A21, _h25(c + 1, r))}, seated=True) for c, r in _AT21]
P25B21 = s21.recv("25프레임", np.eye(3), {_h25(c + _d, r): (B21[_i], _pg) for _i, (c, r) in enumerate(_AT21) for _d, _pg in ((0, "p3"), (1, "p4"))}, joinOrder=2, hover=2 * mv.plate_hover())
mv.auto_hover(A)
s21.cam = (-0.44, 0.65, False, None, None, None); s21.camSrc = "fit"

# ── 22 ── 교재 96쪽 22: 21번 묶음을 Z축 둘레로 90° 세워(긴 X → 위아래, +X 블록이 위) 713 판 뒤(-Z) 끝에서 4·5번째 칸 × 가운데 줄(줄4)에 아래 끝 돌기 2개를 꽂는다(초록 링 2). 새 부품 없음.
#   격자 P(713 13×7, 0.34px)·카메라 0.73px: 링 = 칸4·5 줄4 = h43·h44, 분홍 "4칸" = 뒤 끝에서 4번째 칸.
s22 = SKEL[21]; s22.kw["madeNoPart"] = True
s22.note = "[교재 22] 21번에서 만든 것을 세워서, 아래로 온 블록 끝 돌기 2개를 검은 판 뒤 끝에서 4번째와 5번째 칸 가운데 줄 구멍에 끼워요."
_R22 = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]], float)   # 긴 방향 X → 위(+Y)
_g22 = Group("21번 묶음", [P25A21, P25B21] + B21)
_hv22 = mv._len_along(P25A21, np.array((1.0, 0.0, 0.0))) + mv.auto_hover.__defaults__[0]   # 세운 묶음 높이(25프레임 5칸) + 기본 간격
s22.move_made(_g22, _R22, pivot=tuple(float(v) for v in P25A21.p), dir=[0, 1, 0], hover=_hv22, group="22wall")   # 먼저 세우고
_down22 = min(("p1", "p2"), key=lambda g: B21[0].peg(g)["pos"][1])   # 아래로 온 끝 돌기
s22.move_made(_g22, np.eye(3), shift=merge_shift(B21[0], _down22, P713, _item(P713, mv._hole((4, 4), "+y"), "홀")[0]), dir=[0, 1, 0], hover=_hv22, group="22wall")   # 앞줄(-Z) 블록 돌기 → 뒤 끝 4번째 칸
for _b in B21[:2]: s22.kw["moveMade"]["21:%d" % s21.parts.index(_b)]["marks"] = join_marks(_b, [P713])
s22.cam = (2.42, 0.85, False, None, None, None); s22.camSrc = "fit"
# ── 23 ── 교재 96쪽 23: 검은 515프레임(긴 쪽 X, 5줄 = Z)을 713 뒤(-Z) 끝 아래에 받친다. 713 뒤 2칸(열1·열2)이 515 앞(+Z) 2줄(줄4·줄5)과 겹치고 515 는 뒤로 3줄 나온다.
#   격자 U(515, holefit 0.44px) 직접 셈: 리벳 = 515 열5·열11("5칸") × 줄4·줄5 = 713 줄1·줄7, 노랑 = 515 열8·줄4 = 713 h40(열1·줄4) 8볼트(위)·너트(515 아래). 리벳은 515에 꽂힌 채 같이 올라온다(carriedByHost).
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 검은 판에 리벳 4개를 꽂아 큰 검은 판 뒤 끝 아래에서 끼워요. 2칸이 겹치게 하고, 가운데 칸에 8볼트를 위에서 넣고 판 아래에서 너트로 조여요."
_D23 = [0, -1, 0]
_AT23 = [("h79", 5, 4), ("h80", 5, 5), ("h1", 11, 4), ("h2", 11, 5)]   # (713 구멍, 515 열, 515 줄)
RV23 = [s23.attach("리벳", np.eye(3), {"돌기면 +y 1": (P713, _h)}, rivet=True, dir=_D23) for _h, _c, _r in _AT23]
P515_23 = s23.recv("515프레임", np.eye(3), {"홀면 +y 열%d·줄%d" % (_c, _r): (RV23[_i], "돌기면 -y 1") for _i, (_h, _c, _r) in enumerate(_AT23)}, dir=_D23, hover=mv.plate_hover(), joinOrder=1)
for _r23 in RV23: _r23.extra.update(joinOrder=1, hover=P515_23.extra["hover"], carriedByHost=True)
BT23 = s23.attach("8볼트", np.eye(3), {"p1": (P713, "h40")}, joinOrder=3)
NT23 = s23.attach("너트", np.eye(3), {"p1": (P515_23, "홀면 -y 열8·줄4")}, joinOrder=4, hover=3 * mv.plate_hover())   # 책처럼 너트가 515 아래로 보이게(4번과 같음)
BT23.extra["pegDepth"] = BT23.conn["pegs"][0]["len"]   # 긴 나사 길이(5_부품사전 볼트 ⑤)
mv.auto_hover(A)
s23.cam = (2.44, 0.79, False, None, None, None); s23.camSrc = "fit"
# ── 24 ── 교재 96쪽 24: 새 창고. 진회색 35프레임(긴 쪽 X 5칸, 3줄 = Z) 양 끝 열에 3단블록 2개를 눕혀 꽂은 모습(긴 축 Z, ±z 돌기면 위·아래, 관통 구멍 ±X), 위에서 뒤 2줄 25프레임·앞 1줄 15프레임을 내린다.
#   격자 P(35 5×3, holefit 0.56px). 초록 링 6 = 블록 윗돌기 2×3 = 25의 열1·5 × 2줄 + 15의 열1·5. 24~25번 2개 만들기 = 한 벌만(둘째 벌은 25·26번 몫).
s24 = SKEL[23]; s24.kw.pop("noPart", None); s24.kw["slot"] = 2; s24.kw["hideMade"] = {str(j): "다른 창고 조립품" for j in range(1, 24)}
s24.note = "[교재 24] 35프레임 양 끝에 3단블록 2개를 눕혀 꽂고, 위에서 뒤 2줄에는 25프레임, 앞 1줄에는 15프레임을 끼워요."
P35A24 = s24.place("35프레임", np.eye(3), (0, 2.5, 0))
_R24 = orient("3단블록", {"돌기면 +z": "위", "돌기면 +x": "+Z"})
B24 = [s24.attach("3단블록", _R24, {"p8": (P35A24, "h%d" % _h), "p6": (P35A24, "h%d" % (_h + 1)), "p7": (P35A24, "h%d" % (_h + 2))}, seated=True) for _h in (1, 13)]   # 왼(-X) 열1, 오른(+X) 열5
P25_24 = s24.recv("25프레임", np.eye(3), {"h1": (B24[0], "p5"), "h2": (B24[0], "p4"), "h9": (B24[1], "p5"), "h10": (B24[1], "p4")}, joinOrder=2, hover=2 * mv.plate_hover())
P15_24 = s24.recv("15프레임", np.eye(3), {"h1": (B24[0], "p3"), "h5": (B24[1], "p3")}, joinOrder=2, hover=mv.plate_hover())
mv.auto_hover(A)
s24.cam = (-0.52, 0.63, False, None, None, None); s24.camSrc = "fit"

# ── 25 ── 교재 96쪽 25: 24번 묶음을 세워(35 = 뒤 -Z, 검은 25 + 아래 빨간 15 = 앞 +Z) 35 가운데(h8)·25 아랫줄 가운데(h6) 구멍에 축을 관통(책이 꽂힌 모습, 긴 쪽이 35 바깥), 양쪽 면에 부시 1개씩. 24~25번 2개 만들기 = 둘째 벌은 창고 3 에 복사 보관(26번에서 꺼낸다).
s25 = SKEL[24]; s25.kw.pop("noPart", None)
s25.note = "[교재 25] 24번에서 만든 것을 세워서, 가운데 구멍에 축을 꽂고 양쪽 바깥에서 부시를 1개씩 끼워요. 24~25번까지 2개 만들어요."
s25.kw["bookMark"] = {"type": "twice", "label": "24~25번까지 2개 만들기"}
_g25 = Group("24번 묶음", [P35A24, P25_24, P15_24] + B24)
s25.move_made(_g25, _R9, pivot=tuple(float(v) for v in P35A24.p), noGuide=True, hover=0.01)   # 세우기(윗면 → +Z)
_low25 = _g25.lowest()
for _q in _g25.parts:   # 책상 위에 세운 높이(가장 낮은 돌기 끝 = 바닥)
    _e = s25.kw["moveMade"]["24:%d" % s24.parts.index(_q)]; _q.p = _q.p + np.array((0.0, -_low25, 0.0)); _e["p"] = rnd(_q.p)
AX25 = s25.attach("축", orient("축", {"돌기면 +y": "-Z"}), {"p1": (P35A24, "h8")}, hostPose=True, seated=True)
_front25 = float(P25_24.p[2]) + float(partlib.get("25프레임")["size"][1]) / 2   # 검은 25 바깥(+Z) 면
_back25 = float(P35A24.p[2]) - float(partlib.get("35프레임")["size"][1]) / 2    # 35 바깥(-Z) 면
_bu25 = float(partlib.get("부시")["size"][1])
mv.slide_end(AX25, "+z", _front25 + _bu25, "+")   # 짧은 쪽 끝 = 앞 부시 바깥 면(책 확대 그림)
BU25F = mv.on_shaft(s25, "부시", AX25, "+z", against=P25_24, joinOrder=2)
BU25B = mv.on_shaft(s25, "부시", AX25, "-z", against=P35A24, joinOrder=2)
mv.auto_hover(A)
for _b, _d, _end in ((BU25F, 1.0, _front25 + _bu25), (BU25B, -1.0, float(AX25.p[2]) - float(partlib.get("축")["size"][1]) / 2)):   # 띄운 부시는 축 끝 바로 바깥(G12)
    _b.extra["hover"] = round(_d * (_end - float(_b.p[2])) + _bu25 / 2 + mv.plate_hover(), 2)
_CP25 = s25.copy_to_slot(Group("24~25번 한 벌", _g25.parts + [AX25, BU25F, BU25B]), 3, "24~25번 둘째 벌", until=26, current=True)
s25.cam = (-0.82, 0.96, False, None, None, None); s25.camSrc = "fit"

# ── 26 ── 교재 96쪽 26: 합치기. 25번 한 벌(창고 2)과 둘째 벌(창고 3 복사본)을 23번 515 판 양 끝(열1·열15)에 마주 세워 3단블록 아래 끝 돌기 2개씩(줄1·줄5)을 끼운다(초록 링 4). 35프레임 = 바깥, 25+빨간15 = 안쪽, 빨간 줄 아래. 두 벌은 Y축 ±90°.
s26 = SKEL[25]; s26.kw.pop("noPart", None); s26.kw["madeNoPart"] = True
s26.note = "[교재 26] 25번에서 만든 것 2개를 검은 판 양 끝에 마주 세워요. 진회색 프레임이 바깥, 축의 긴 쪽이 바깥이에요. 블록 아래 돌기를 판 끝 구멍 2개에 끼워요."
_W26 = _g25.parts + [AX25, BU25F, BU25B]
for _sx, _col, _ps in ((-1.0, 1, _W26), (1.0, 15, _CP25.parts)):   # -X 끝 = 25번 원본, +X 끝 = 복사본
    _Ry = np.array([[0, 0, -_sx], [0, 1, 0], [_sx, 0, 0]], float)   # 35(-Z) → 바깥(±X)
    _gw = Group("25번 벌 %+d" % _sx, _ps)
    _blk = [q for q in _ps if q.n == "3단블록"]
    _hv26 = mv._len_along(_blk[0], mv._pose(_blk[0])[1] @ np.array((1.0, 0.0, 0.0))) + mv.auto_hover.__defaults__[0]   # 블록 긴 축(벽 높이) + 기본 간격
    s26.move_made(_gw, _Ry, pivot=tuple(float(v) for v in _ps[0].p), dir=[0, 1, 0], hover=_hv26, group="26wall%d" % _col)
    _dn = [(b, min(("p1", "p2"), key=lambda g: b.peg(g)["pos"][1])) for b in _blk]   # 아래로 온 끝 돌기
    _H = [_item(P515_23, mv._hole((_col, r), "+y"), "홀")[0] for r in (1, 5)]
    _dn.sort(key=lambda t: t[0].peg(t[1])["pos"][2]); _H.sort(key=lambda h: P515_23.hole(h)["pos"][2])
    _sh = [merge_shift(b, g, P515_23, h) for (b, g), h in zip(_dn, _H)]
    assert np.allclose(_sh[0], _sh[1], atol=0.2), _sh
    s26.move_made(_gw, np.eye(3), shift=tuple(float(v) for v in _sh[0]), dir=[0, 1, 0], hover=_hv26, group="26wall%d" % _col)
    for b in _blk:
        b.extra.pop("noGuide", None)   # 복사본도 책처럼 화살표 2개
        s26.kw["moveMade"]["%d:%d" % (b.step.index, b.step.parts.index(b))]["marks"] = join_marks(b, [P515_23])
s26.cam = (2.31, 0.77, False, None, None, None); s26.camSrc = "fit"

# ── 27 ── 교재 97쪽 27: 새 창고. 검은 39프레임(긴 쪽 X 9칸, 3줄 = Z)을 눕히고, 3단블록 2개를 양 끝 열에 눕혀(긴 축 Z, ±z 돌기면 위·아래) 위에서 꽂는다. 초록 링 4 = 열1·열9 × 줄1·줄3(가운데 돌기에는 화살표 없음).
#   격자 P(39 9×3, holefit 0.56px)·카메라 0.72px. 블록 자세는 24번과 같다. 28번에서 이 묶음을 세워 515 에 합친다.
s27 = SKEL[26]; s27.kw.pop("noPart", None); s27.kw["slot"] = 2; s27.kw["hideMade"] = {str(j): "다른 창고 조립품" for j in range(1, 27)}
s27.note = "[교재 27] 검은 판 양 끝에 3단블록 2개를 가로로 눕혀, 아래 돌기를 끝 줄 구멍에 끼워요."
P39A27 = s27.place("39프레임", np.eye(3), (0, 2.5, 0))
B27 = [s27.attach("3단블록", _R24, {"p8": (P39A27, "h%d" % _h), "p6": (P39A27, "h%d" % (_h + 1)), "p7": (P39A27, "h%d" % (_h + 2))}) for _h in (1, 25)]   # 왼(-X) 열1, 오른(+X) 열9
for _b in B27: _b.extra["skipMates"] = ["3단블록.p6"]   # 책 27번은 끝 두 줄에만 링·화살표
mv.auto_hover(A)
s27.cam = (-0.61, 0.68, False, None, None, None); s27.camSrc = "fit"

# ── 28 ── 교재 97쪽 28: 합치기. 27번 묶음을 세워(39 = 뒤 -Z 바깥, 3단블록 = 판 앞쪽, 블록 긴 축 ±Y) 블록 아래 끝 돌기 2개를 515 뒤끝 줄1 의 열4·열12 에 끼운다(초록 링 2). 링 칸 = 책 구멍 격자(713 리벳 줄4·5 = 515 열5 와 대조).
s28 = SKEL[27]; s28.kw.pop("noPart", None); s28.kw["madeNoPart"] = True
s28.note = "[교재 28] 27번에서 만든 것을 세워서, 블록 아래 돌기를 큰 검은 판 뒤 끝 줄의 구멍 2개에 끼워요. 검은 판이 뒤쪽이에요."
_g28 = Group("27번 묶음", [P39A27] + B27)
_hv28 = mv._len_along(B27[0], mv._pose(B27[0])[1] @ np.array((1.0, 0.0, 0.0))) + mv.auto_hover.__defaults__[0]   # 블록 긴 축(벽 높이) + 기본 간격
s28.move_made(_g28, _R9, pivot=tuple(float(v) for v in P39A27.p), dir=[0, 1, 0], hover=_hv28, group="28wall")   # 먼저 세우고
_dn28 = [(b, min(("p1", "p2"), key=lambda g: b.peg(g)["pos"][1])) for b in B27]   # 아래로 온 끝 돌기
_H28 = [_item(P515_23, mv._hole((_c, 1), "+y"), "홀")[0] for _c in (4, 12)]
_dn28.sort(key=lambda t: t[0].peg(t[1])["pos"][0]); _H28.sort(key=lambda h: P515_23.hole(h)["pos"][0])
_sh28 = [merge_shift(b, g, P515_23, h) for (b, g), h in zip(_dn28, _H28)]
assert np.allclose(_sh28[0], _sh28[1], atol=0.2), _sh28
s28.move_made(_g28, np.eye(3), shift=tuple(float(v) for v in _sh28[0]), dir=[0, 1, 0], hover=_hv28, group="28wall")
for b in B27: s28.kw["moveMade"]["%d:%d" % (b.step.index, b.step.parts.index(b))]["marks"] = join_marks(b, [P515_23])
s28.cam = (2.66, 0.89, False, None, None, None); s28.camSrc = "fit"

# ── 29 ── 교재 97쪽 29: 새 창고. 검은 25프레임(긴 쪽 X 5칸, 2줄 = Z) 2장을 눕혀 놓고, 각 장의 양 끝 열(열1·열5)에 2단블록(긴 축 Z, 아래 돌기 2개 = 줄1·2, 윗 돌기 위, 관통 구멍 X)을 꽂는다. 초록 링 8.
#   두 벌 다 책 자리대로(왼·오른). 30번에서 Group([판] + 블록) 를 세워 515 에 합친다. 격자 P·U(holefit 0.98·0.90px), 카메라 두 판 17점 1.07px.
s29 = SKEL[28]; s29.kw.pop("noPart", None); s29.kw["slot"] = 2; s29.kw["hideMade"] = {str(j): "다른 창고 조립품" for j in range(1, 29)}
s29.note = "[교재 29] 검은 25프레임 2개를 놓고, 2단블록을 양 끝에 1개씩 아래 돌기로 꽂아요. 똑같이 2개를 만들어요."
P29L = s29.place("25프레임", np.eye(3), (0, 2.5, 0))
P29R = s29.place_next("25프레임", np.eye(3), "h1", P29L, "h1", (55, 0, 40))   # 책 그림의 오른쪽 판 자리(두 판 점 17개로 푼 이동 55·38mm)
_R29 = orient("2단블록", {"돌기면 +z": "위", "돌기면 +x": "+Z"})
B29L, B29R = ([s29.attach("2단블록", _R29, {"p6": (_P, "h%d" % _h), "p5": (_P, "h%d" % (_h + 1))}) for _h in (1, 9)] for _P in (P29L, P29R))   # 열1, 열5
mv.auto_hover(A)
s29.cam = (-0.70, 0.75, False, None, None, None); s29.camSrc = "fit"

# ── 30 ── 교재 97쪽 30: 합치기. 29번 두 벌을 세워(25 = 바깥 ±X, 블록 윗돌기 2개 = 안쪽, 블록 긴 축 ±Y) 새 515 판 열6(왼)·열10(오른) × 줄1·줄5 에 블록 아래 끝 돌기를 꽂는다(초록 링 4, "6칸" = 왼 끝에서 6번째).
#   격자 U(515 15×5, holefit 0.45px)·카메라 0.57px.
s30 = SKEL[29]; s30.kw.pop("noPart", None)
s30.note = "[교재 30] 29번에서 만든 것 2개를 세워서(검은 프레임이 바깥, 블록 윗돌기는 마주 보게), 블록 아래 돌기를 큰 검은 판 왼쪽 끝에서 6번째와 10번째 칸에 끼워요."
_walls30 = []
for _sx, _P, _Bs, _col in ((-1.0, P29L, B29L, 6), (1.0, P29R, B29R, 10)):
    _y = np.array((-_sx, 0.0, 0.0)); _x = np.array((0.0, 0.0, 1.0))   # 판 윗면(블록 쪽) → 안쪽, 판 긴 쪽(X) → Z
    _R30 = np.column_stack([_x, _y, np.cross(_x, _y)])
    _g = Group("29번 벌 %+d" % _sx, [_P] + _Bs)
    _hv30 = mv._len_along(_Bs[0], mv._pose(_Bs[0])[1] @ np.array((1.0, 0.0, 0.0))) + mv.auto_hover.__defaults__[0]   # 블록 긴 축(벽 높이) + 기본 간격
    s30.move_made(_g, _R30, pivot=tuple(float(v) for v in _P.p), dir=[0, 1, 0], hover=_hv30, group="30wall%d" % _col)   # 먼저 세우고
    _dn = [(b, min(("p1", "p2"), key=lambda g: b.peg(g)["pos"][1])) for b in _Bs]   # 아래로 온 끝 돌기
    _dn.sort(key=lambda t: t[0].peg(t[1])["pos"][2])
    _walls30.append((_g, _Bs, _dn, _col, _hv30))
# 새 바탕판 자리는 세운 왼쪽 벽의 돌기에서 계산한다(3_번호하나 7단계 바탕판 recv). 책상 아래로 내려간 만큼은 뒤의 floor_lift 가 화면을 올린다
P515_30 = s30.recv("515프레임", np.eye(3), {"홀면 +y 열6·줄%d" % _r: _t for _r, _t in zip((1, 5), _walls30[0][2])}, noGuide=True)
for _k30 in ("recv", "dir", "marks"): P515_30.extra.pop(_k30, None)
for _g, _Bs, _dn, _col, _hv30 in _walls30:
    _H = [_item(P515_30, mv._hole((_col, r), "+y"), "홀")[0] for r in (1, 5)]
    _H.sort(key=lambda h: P515_30.hole(h)["pos"][2])
    _sh = [merge_shift(b, g, P515_30, h) for (b, g), h in zip(_dn, _H)]
    assert np.allclose(_sh[0], _sh[1], atol=0.2), _sh
    s30.move_made(_g, np.eye(3), shift=tuple(float(v) for v in _sh[0]), dir=[0, 1, 0], hover=_hv30, group="30wall%d" % _col)
    for b in _Bs: s30.kw["moveMade"]["%d:%d" % (b.step.index, b.step.parts.index(b))]["marks"] = join_marks(b, [P515_30])
mv.auto_hover(A)
s30.cam = (-0.47, 0.84, False, None, None, None); s30.camSrc = "fit"

# ── 31 ── 교재 97쪽 31: 합치기. 29~30번 조립(515 + 벽 2개, 벽이 위)을 본체 위에서 내려 덮는다. 위로 향한 끝 돌기 6개(26번 벽 4 = 515 열1·15 × 줄1·5, 28번 묶음 2 = 열4·12 × 줄1)가 515 구멍에 들어간다(초록 링·화살표 6).
s31 = SKEL[30]; s31.kw.pop("noPart", None); s31.kw["madeNoPart"] = True
s31.note = "[교재 31] 29~30번에서 만든 것을 검은 프레임이 아래로 가게 그대로 들어, 아래 블록 위 돌기 6개에 끼워 덮어요."
_blk31 = [q for q in _W26 + _CP25.parts + B27 if q.n == "3단블록"]
_top31 = [(b, max(("p1", "p2"), key=lambda g: b.peg(g)["pos"][1])) for b in _blk31]   # 위로 향한 끝 돌기
_H31 = [_item(P515_30, mv._hole(c, "+y"), "홀")[0] for c in ((1, 1), (1, 5), (15, 1), (15, 5), (4, 1), (12, 1))]
_xz = lambda v: (round(float(v[0])), round(float(v[2])))
_top31.sort(key=lambda t: _xz(t[0].peg(t[1])["pos"])); _H31.sort(key=lambda h: _xz(P515_30.hole(h)["pos"]))
_sh31 = [-merge_shift(b, g, P515_30, h) for (b, g), h in zip(_top31, _H31)]
assert len(_sh31) == 6 and np.allclose(_sh31, _sh31[0], atol=0.2), _sh31
_g31 = Group("29~30번 묶음", [P515_30] + [q for _g, *_r in _walls30 for q in _g.parts])
_hv31 = mv._len_along(_blk31[0], mv._pose(_blk31[0])[1] @ np.array((1.0, 0.0, 0.0))) + mv.auto_hover.__defaults__[0]   # 블록 긴 축(벽 높이) + 기본 간격
s31.move_made(_g31, np.eye(3), shift=tuple(float(v) for v in _sh31[0]), dir=[0, 1, 0], hover=_hv31, group="31top", recv=(P515_30,))
s31.kw["moveMade"]["%d:%d" % (P515_30.step.index, P515_30.step.parts.index(P515_30))]["marks"] = join_marks(P515_30, _blk31)
mv.auto_hover(A)
s31.cam = (2.60, 0.88, False, None, None, None); s31.camSrc = "fit"

# ── 32 ── 교재 97쪽 32: 새 창고. 흰 59프레임(긴 쪽 Z 9칸, 5줄 = X, 줄1 = +X)의 515 쪽 끝 줄 3·7번에 리벳 2개, 검은 515프레임(긴 쪽 X 15칸)의 열1·줄1·줄5 를 얹고, 515 열1 줄3 = 59 끝 줄 5번을 8볼트(위)·너트(아래).
#   초록 링 2(515 열1 줄1·5) + 노랑 1(줄3). 겹치는 것은 515 열1 한 줄.
_HM32 = {str(j): "다른 창고 조립품" for j in range(1, 32)}
s32 = SKEL[31]; s32.kw.pop("noPart", None); s32.kw["slot"] = 2; s32.kw["hideMade"] = dict(_HM32)
s32.note = "[교재 32] 흰 판 끝 줄의 구멍 2개에 리벳을 꽂고, 큰 검은 판의 끝 줄을 얹어 끼워요. 가운데 구멍에 8볼트를 위에서 넣고 판 아래에서 너트로 조여요."
P59_32 = s32.place("59프레임", _RZ, (0, 2.5, 0))
RV32, P515_32 = mv.rivet_join(s32, P59_32, [(3, 1), (7, 1)], "515프레임", np.eye(3), [(1, 1), (1, 5)])
BT32 = s32.attach("8볼트", np.eye(3), {"p1": (P515_32, "홀면 +y 열1·줄3")}, joinOrder=3)
NT32 = s32.attach("너트", np.eye(3), {"p1": (P59_32, "홀면 -y 열5·줄1")}, joinOrder=4, hover=2 * mv.plate_hover())   # 책처럼 너트가 판 아래로 보이게
BT32.extra["pegDepth"] = BT32.conn["pegs"][0]["len"]   # 긴 나사 길이(5_부품사전 볼트 ⑤)
mv.auto_hover(A)
s32.cam = (-0.45, 0.85, False, [(0, 0, -20), (200, 40, 20)], None, None); s32.camSrc = "fit"   # focus 2점 = 화면 거리(판이 안 잘리고 책처럼 크게)

# ── 33 ── 교재 98쪽 33: 검은 39프레임(긴 쪽 Z)을 59 의 515 반대쪽(-X)에 맞대어 놓고, 3단블록 2개(긴 축 X)를 양 끝 열(1·9)에 꽂는다. 블록 아래 돌기 3개 = 39 두 줄 + 59 끝 줄 1개(초록 링 6).
s33 = SKEL[32]; s33.kw.pop("noPart", None); s33.kw["slot"] = 2; s33.kw["hideMade"] = dict(_HM32)
s33.note = "[교재 33] 검은 프레임을 흰 판 옆에 붙여 놓고, 3단블록 2개를 양 끝에 가로로 꽂아 흰 판과 검은 프레임을 이어요."
_R33 = orient("3단블록", {"돌기면 +z": "위", "돌기면 +x": "+X"})
B33 = [s33.attach("3단블록", _R33, {"p7": (P59_32, "h%d" % _h59w)}) for _h59w in (5, 45)]   # 59 끝 줄(-X) 열1(-Z), 열9(+Z)
# 39 자리는 두 블록의 남은 아래 돌기 2개씩에서 계산한다(3_번호하나 7단계 바탕판 recv — 이미 놓인 판이라 화살표는 블록 것만)
P39_33 = s33.recv("39프레임", _RZ, {"h%d" % (_c39 + _i): (_b, _pg) for _b, _c39 in zip(B33, (1, 25)) for _i, _pg in enumerate(("p6", "p8"))}, noGuide=True)
for _k33 in ("recv", "dir", "marks"): P39_33.extra.pop(_k33, None)
for _b in B33: _b.extra["marks"] = join_marks(_b, [P59_32, P39_33])
mv.auto_hover(A)
s33.cam = (-0.43, 0.76, False, [(0, 0, -20), (200, 40, 20)], None, None); s33.camSrc = "fit"   # focus 2점 = 화면 거리(판이 안 잘리고 책처럼 크게)

# ── 34 ── 교재 98쪽 34: 흰 19프레임(긴 쪽 Z, 구멍 축 X)을 세워 1번·9번 구멍을 두 3단블록의 바깥(-X) 끝 돌기에 옆에서 끼운다(초록 링 2).
s34 = SKEL[33]; s34.kw.pop("noPart", None); s34.kw["slot"] = 2; s34.kw["hideMade"] = dict(_HM32)
s34.note = "[교재 34] 흰 19프레임의 양 끝 구멍을 두 블록의 옆 돌기에 끼워요."
_R34 = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float)   # 긴 쪽(로컬 x) → +Z, 구멍 축(로컬 y) → +X, 폭(로컬 z) → 위
P19_34 = s34.recv("19프레임", _R34, {"h1": (B33[0], "p2"), "h9": (B33[1], "p2")})
mv.auto_hover(A)
s34.cam = (-1.14, 1.08, False, [(-40, 0, -20), (150, 20, 20)], None, None); s34.camSrc = "fit"   # focus 2점 = 화면 거리(판이 안 잘리고 책처럼 크게)

# ── 35 ── 교재 98쪽 35: 검은 39프레임(긴 쪽 Z)을 두 3단블록 윗돌기 3개씩 위에 덮는다. 책 링·화살표는 양 바깥 돌기 4개뿐(가운데 돌기도 들어간다).
s35 = SKEL[34]; s35.kw.pop("noPart", None); s35.kw["slot"] = 2; s35.kw["hideMade"] = dict(_HM32)
s35.note = "[교재 35] 검은 39프레임을 두 블록 위에 덮어 끼워요."
P39T35 = s35.recv("39프레임", _RZ, {"h%d" % (_o + _i): (B33[_b], _pg) for _b, _o in ((0, 1), (1, 25)) for _i, _pg in enumerate(("p3", "p4", "p5"))}, hover=2 * mv.plate_hover())   # 책처럼 높이 띄워 블록이 다 보이게
P39T35.extra["skipMates"] = ["3단블록.p4"]   # 책 35번은 바깥 돌기에만 링·화살표
mv.auto_hover(A)
s35.cam = (-1.09, 0.86, False, [(-40, 0, -20), (150, 60, 20)], None, None); s35.camSrc = "fit"   # focus 2점 = 화면 거리(판이 안 잘리고 책처럼 크게)

# ── 36 ── 교재 98쪽 36: 35번 묶음을 돌려 515 의 빈 끝(+X, 열15) 아래에 새 흰 59(긴 쪽 X 9칸, 5줄 = Z — 515 와 같은 방향)를 받친다. 515 열15 가 59 열1 한 줄과 겹치고 59 는 515 밖(+X)으로 뻗는다.
#   격자 P(59 9×5, holefit 0.93px)·U(515 15×5, 0.27px)·cellmap 링: 리벳 = 515 열15·줄1·줄5 = 59 열1·줄1·줄5, 노랑 = 515 열15·줄3 = 59 열1·줄3 에 8볼트(위)·너트(아래). 리벳은 59 에 꽂힌 채 같이 올라온다(carriedByHost, 23번 방식).
s36 = SKEL[35]; s36.kw.pop("noPart", None); s36.kw["slot"] = 2; s36.kw["hideMade"] = dict(_HM32)
s36.note = "[교재 36] 35번 묶음을 돌려요. 새 흰 판 끝 줄에 리벳 2개를 꽂아 큰 검은 판의 반대쪽 끝 아래에서 끼우고, 가운데 구멍에 8볼트를 위에서 넣고 판 아래에서 너트로 조여요."
s36.kw["bookMark"] = {"type": "rotate", "label": "35 돌리기"}
_D36 = [0, -1, 0]
RV36 = [s36.attach("리벳", np.eye(3), {"돌기면 +y 1": (P515_32, "홀면 -y 열15·줄%d" % _r)}, rivet=True, dir=_D36) for _r in (1, 5)]
P59_36 = s36.recv("59프레임", np.eye(3), {"홀면 +y 열1·줄%d" % _r: (RV36[_i], "돌기면 -y 1") for _i, _r in enumerate((1, 5))}, dir=_D36, hover=mv.plate_hover(), joinOrder=1)   # 515(joinOrder 2)보다 작게 — 책처럼 화살표가 검은 판에서 흰 판 리벳 쪽으로
for _r36 in RV36: _r36.extra.update(joinOrder=1, hover=P59_36.extra["hover"], carriedByHost=True)
BT36 = s36.attach("8볼트", np.eye(3), {"p1": (P515_32, "홀면 +y 열15·줄3")}, joinOrder=3)
NT36 = s36.attach("너트", np.eye(3), {"p1": (P59_36, "홀면 -y 열1·줄3")}, joinOrder=4, hover=3 * mv.plate_hover())   # 책처럼 너트가 판 아래로 보이게
BT36.extra["pegDepth"] = BT36.conn["pegs"][0]["len"]   # 긴 나사 길이(5_부품사전 볼트 ⑤)
mv.auto_hover(A)
s36.cam = (2.29, 0.81, False, [(-40, 0, -20), (220, 60, 20)], None, None); s36.camSrc = "fit"   # focus 2점 = 화면 거리(판이 안 잘리고 책처럼 크게)

# ── 37 ── 교재 98쪽 37: 31 + 36 합치기. 32~36번 묶음을 긴 쪽이 본체 앞뒤(Z)가 되게 돌려(59_36 = 뒤 -Z, 59_32 = 앞 +Z, 39 = 39_33 쪽이 본체 -X) 위에서 내려 덮는다.
#   위로 향한 돌기 11개: 59_36 ← 29~30번 벽 2단블록 4 + 21번 블록 2(책 초록 링 6, 격자 P 9×5 의 2.3·3.3·5.1·5.5·9.1·9.5), 59_32 ← 13번 리벳 2, 39 ← 14번 뒷줄 2단블록 3(39 프레임에 가려 링이 안 보임).
import copy as _copy37
s37 = SKEL[36]; s37.kw.pop("noPart", None); s37.kw["madeNoPart"] = True
s37.note = "[교재 37] 32~36번에서 만든 것을 그대로 들어, 본체 위로 향한 돌기 11개(뒤 6, 앞 5)에 끼워 덮어요."
def _at37(q):   # 36번 시점 본체 부품(31번에서 옮긴 것 반영)의 복사본
    r = stepchecks37.pose_at(A, q, 36); c = _copy37.copy(q); c.p, c.R = np.array(r[0], float), np.array(r[1], float); return c
import stepchecks as stepchecks37
_R37 = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)   # +X → -Z
_g37 = Group("32~36번 묶음", [P59_32] + RV32 + [P515_32, BT32, NT32] + B33 + [P39_33, P19_34, P39T35] + RV36 + [P59_36, BT36, NT36])
_pk37 = []   # (본체 부품, 위로 향한 돌기, 자리): 29~30번 벽 블록, 21번 블록, 13번 리벳, 14번 뒷줄 블록
for _q in B29L + B29R + [q for q in A.steps[20].parts if q.n == "2단블록"] + [q for q in A.steps[12].parts if q.n == "리벳"] + B14:
    _c = _at37(_q)
    for _pg in _c.conn["pegs"]:
        _w = _c.world("peg", _pg)
        if _w["dir"][1] > 0.9 and _w["pos"][1] > mv._len_along(_c, np.array((0.0, 1.0, 0.0))) * 1.5: _pk37.append((_c, _pg["id"], _w["pos"], _q))
_top37 = max(float(t[2][1]) for t in _pk37)
_pk37 = [t for t in _pk37 if float(t[2][1]) > _top37 - 1.5]   # 같은 높이의 윗면 돌기만(아래 층 블록 제외)
assert len(_pk37) == 11, [(t[0].name, t[1], t[2].round(1).tolist()) for t in _pk37]
_piv37 = P515_32.p.copy()
def _turned37(q, sh):
    c = _copy37.copy(q); c.p = _R37 @ (q.p - _piv37) + _piv37 + sh; c.R = _R37 @ q.R; return c
# 기준 쌍 = 새 59(36번) 열2·줄3(책 초록 링 · 격자 P 2.3) ← 21번 블록 돌기 중 앞(+Z) 것
_a37 = max((t for t in _pk37 if t[3] in A.steps[20].parts), key=lambda t: float(t[2][2]))
_h37 = _item(P59_36, mv._hole((2, 3), "-y"), "홀")[0]
_shift37 = recv_shift(_turned37(P59_36, np.zeros(3)), _h37, _a37[0], _a37[1])
_tp37 = [_turned37(_p, _shift37) for _p in (P59_36, P59_32, P39_33)]
for _c, _pg, _w, _q in _pk37:   # 나머지 10곳도 판 구멍에 정확히 하나씩 들어가야 한다
    _hit = [1 for P in _tp37 for h in P.conn["holes"] if np.linalg.norm((P.hole(h["id"])["pos"] - _w)[[0, 2]]) < 1]
    assert len(_hit) == 1, ("37 구멍", _c.name, _pg, np.round(_w, 1), len(_hit))
_hv37 = mv._len_along(B14[2], mv._pose(B14[2])[1] @ np.array((1.0, 0.0, 0.0))) + 2 * mv.auto_hover.__defaults__[0]
_hosts37 = [_at37(q) for _k in range(1, 32) for q in A.steps[_k - 1].parts if _k != 2]
_marks37 = {id(_o): join_marks(_turned37(_o, _shift37), _hosts37) for _o in (P59_36, P59_32, P39_33)}
s37.move_made(_g37, _R37, pivot=tuple(float(v) for v in _piv37), shift=tuple(float(v) for v in _shift37), dir=[0, 1, 0], hover=_hv37, group="37top", marks=_marks37, recv=(P59_36, P59_32, P39_33))
s37.cam = (1.42, 0.96, False, [(-70, 10, -100), (70, 130, 360)], None, None); s37.camSrc = "fit"

# ── 38 ── 교재 98쪽 38: 앞 모터(+X, 카메라 쪽) 바깥 십자 구멍(cross_back)에 축을 꽂고 부시를 끼워 모터 면에 붙인다. 화살표 2(부시 → 축 → 모터). 41번이 반대쪽(-X) 모터.
#   축 삽입 깊이 = 축 길이 − 바깥 부품(부시 38 · 중간바퀴 39 · 큰기어 40 · 부시 40) 길이 합(G12 긴 축). 카메라 mkfit3d(515 윗 리벳 4·모터 구멍·뒤 부시·축 끝, 2.0px).
s38 = SKEL[37]; s38.kw.pop("noPart", None)
s38.note = "[교재 38] 앞 모터의 바깥 구멍에 축을 꽂고, 부시를 끼워 모터에 붙여요."
_blen = lambda n: float(partlib.get(n)["size"][1])
_in38 = _blen("축") - (2 * _blen("부시") + _blen("중간바퀴") + _blen("큰기어"))   # 모터 속에 드는 길이
_face38 = float(M7L.p[0]) + mv._len_along(M7L, np.array((1.0, 0.0, 0.0))) / 2   # 모터 바깥(+X) 면
AX38 = s38.attach("축", orient("축", {"돌기면 +y": "-X"}), {"p1": (M7L, "cross_back")}, dir=[1, 0, 0], hostPose=True)
mv.slide_end(AX38, (1, 0, 0), _face38 - _in38 + _blen("축"), "+")
AX38.extra.update(pegDepth=_in38, hover=_in38 + mv.auto_hover.__defaults__[0], horizontal=True, joinOrder=1)
BU38 = mv.on_shaft(s38, "부시", AX38, (1, 0, 0), against=M7L, hostPose=True, joinOrder=2)
BU38.extra["hover"] = round(float(AX38.p[0]) + _blen("축") / 2 + AX38.extra["hover"] - float(BU38.p[0]) + _blen("부시") / 2 + mv.plate_hover(), 2)   # 띄운 축 끝 바로 바깥(G12)
s38.cam = (0.94, 0.99, False, [(40, -10, -90), (215, 90, 170)], None, None); s38.camSrc = "fit"   # focus 2점 = 띄운 부시까지

# ── 39 ── 교재 98쪽 39: 중간바퀴 2개를 카메라 쪽(+X) 두 축에 바깥에서 끼운다. 앞 = 38번 축(부시에 닿게), 뒤 = 25번 축(바깥 부시에 닿게). 바퀴살 오목 면(로컬 +y)이 바깥. 화살표 2.
s39 = SKEL[38]; s39.kw.pop("noPart", None)
s39.note = "[교재 39] 중간바퀴 2개를 앞뒤 축에 바깥에서 끼워요. 바퀴살이 보이는 면이 바깥이에요."
_RW39 = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], float)   # 로컬 +y(바퀴살 면) → +X
_AXR = [q for q in _CP25.parts if q.n == "축"][0]
_BUR = max((q for q in _CP25.parts if q.n == "부시"), key=lambda q: float(q.p[0]))   # 뒤 +X 바깥 부시
WH39F = mv.on_shaft(s39, "중간바퀴", AX38, (1, 0, 0), R=_RW39, against=BU38, hostPose=True)
WH39R = mv.on_shaft(s39, "중간바퀴", _AXR, (1, 0, 0), R=_RW39, against=_BUR, hostPose=True)
for _w, _a in ((WH39F, AX38), (WH39R, _AXR)):
    _w.extra.update(hover=round(float(_a.p[0]) + _blen("축") / 2 - float(_w.p[0]) + _blen("중간바퀴") / 2 + mv.plate_hover(), 2), horizontal=True)
s39.cam = (1.15, 1.02, False, [(40, -30, -120), (210, 90, 180)], None, None); s39.camSrc = "fit"

# ── 40 ── 교재 99쪽 40: 앞 바퀴 바깥에 큰기어(바퀴에 닿게)·부시(기어에 닿게), 뒤 바퀴 바깥 허브 오목에 부시 1. 화살표 3. 큰기어는 앞뒤 대칭 모양(가운데 h3, 구멍 4개가 ±Y·±Z = 책 40).
s40 = SKEL[39]; s40.kw.pop("noPart", None)
s40.note = "[교재 40] 앞 바퀴 바깥에 큰기어와 부시를, 뒤 바퀴 바깥에 부시를 끼워요."
GR40 = mv.on_shaft(s40, "큰기어", AX38, (1, 0, 0), R=_RW39, against=WH39F, hole="h3", hostPose=True, joinOrder=1)
BU40F = mv.on_shaft(s40, "부시", AX38, (1, 0, 0), against=GR40, hostPose=True, joinOrder=2)
BU40R = mv.on_shaft(s40, "부시", _AXR, (1, 0, 0), against=(WH39R, "h1", "recess"), hostPose=True, joinOrder=1)
_tip40 = float(AX38.p[0]) + _blen("축") / 2; _tipR40 = float(_AXR.p[0]) + _blen("축") / 2
GR40.extra.update(hover=round(_tip40 - float(GR40.p[0]) + _blen("큰기어") / 2 + mv.plate_hover(), 2), horizontal=True)   # 띄운 기어가 축 끝 바깥
BU40F.extra.update(hover=round(_tip40 + mv.plate_hover() + _blen("큰기어") + mv.plate_hover() + _blen("부시") / 2 - float(BU40F.p[0]), 2), horizontal=True)   # 띄운 기어 바깥
BU40R.extra.update(hover=round(_tipR40 - float(BU40R.p[0]) + _blen("부시") / 2 + mv.plate_hover(), 2), horizontal=True)
s40.cam = (0.90, 0.98, False, [(40, -30, -120), (230, 90, 180)], None, None); s40.camSrc = "fit"   # focus 2점 = 띄운 부시까지

# ── 41 ── 교재 99쪽 41: 38번의 거울쪽. 앞 모터(-X) 바깥 십자 구멍(cross_back)에 축을 꽂고 부시를 끼워 모터 면에 붙인다. 화살표 2(부시 → 축 → 모터). 카메라 mkfit3d(515 윗 리벳·볼트 5, -X 모터 구멍, -X 뒤 부시 0.85px).
s41 = SKEL[40]; s41.kw.pop("noPart", None)
s41.note = "[교재 41] 반대쪽 앞 모터의 바깥 구멍에 축을 꽂고, 부시를 끼워 모터에 붙여요."
_face41 = -float(M7R.p[0]) + mv._len_along(M7R, np.array((1.0, 0.0, 0.0))) / 2   # 모터 바깥(-X) 면(-X 방향 좌표)
AX41 = s41.attach("축", orient("축", {"돌기면 +y": "+X"}), {"p1": (M7R, "cross_back")}, dir=[-1, 0, 0], hostPose=True)
mv.slide_end(AX41, (-1, 0, 0), _face41 - _in38 + _blen("축"), "+")
AX41.extra.update(pegDepth=_in38, hover=_in38 + mv.auto_hover.__defaults__[0], horizontal=True, joinOrder=1)
BU41 = mv.on_shaft(s41, "부시", AX41, (-1, 0, 0), against=M7R, hostPose=True, joinOrder=2)
BU41.extra["hover"] = round(-float(AX41.p[0]) + _blen("축") / 2 + AX41.extra["hover"] + float(BU41.p[0]) + _blen("부시") / 2 + mv.plate_hover(), 2)   # 띄운 축 끝 바로 바깥(G12)
s41.cam = (-0.89, 1.00, False, [(-215, 90, 170), (-40, -10, -90)], None, None); s41.camSrc = "fit"   # focus 2점 = 띄운 부시까지

# ── 42 ── 교재 99쪽 42: 39번의 거울쪽. 중간바퀴 2개를 -X 두 축에 바깥에서 끼운다. 앞 = 41번 축(부시에 닿게), 뒤 = 25번 -X 원본 축(바깥 부시에 닿게). 바퀴살 오목 면(로컬 +y)이 바깥. 화살표 2.
s42 = SKEL[41]; s42.kw.pop("noPart", None)
s42.note = "[교재 42] 반대쪽 앞뒤 축에도 중간바퀴 2개를 바깥에서 끼워요. 바퀴살이 보이는 면이 바깥이에요."
_RW42 = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]], float)   # 로컬 +y(바퀴살 면) → -X
_AXL = [q for q in _W26 if q.n == "축"][0]
_BUL = min((q for q in _W26 if q.n == "부시"), key=lambda q: float(q.p[0]))   # 뒤 -X 바깥 부시
WH42F = mv.on_shaft(s42, "중간바퀴", AX41, (-1, 0, 0), R=_RW42, against=BU41, hostPose=True)
WH42R = mv.on_shaft(s42, "중간바퀴", _AXL, (-1, 0, 0), R=_RW42, against=_BUL, hostPose=True)
for _w, _a in ((WH42F, AX41), (WH42R, _AXL)):
    _w.extra.update(hover=round(-float(_a.p[0]) + _blen("축") / 2 + float(_w.p[0]) + _blen("중간바퀴") / 2 + mv.plate_hover(), 2), horizontal=True)
s42.cam = (-0.94, 1.02, False, [(-230, -30, -220), (-40, 90, 180)], None, None); s42.camSrc = "fit"

# ── 43 ── 교재 99쪽 43: 40번의 거울쪽. -X 앞 바퀴 바깥에 큰기어(바퀴에 닿게)·부시(기어에 닿게), -X 뒤 바퀴 바깥 허브 오목에 부시 1. 화살표 3. 큰기어 로컬 +y = -X, 구멍 4개가 ±Y·±Z.
s43 = SKEL[42]; s43.kw.pop("noPart", None)
s43.note = "[교재 43] 반대쪽 앞 바퀴 바깥에 큰기어와 부시를, 뒤 바퀴 바깥에 부시를 끼워요."
GR43 = mv.on_shaft(s43, "큰기어", AX41, (-1, 0, 0), R=_RW42, against=WH42F, hole="h3", hostPose=True, joinOrder=1)
BU43F = mv.on_shaft(s43, "부시", AX41, (-1, 0, 0), against=GR43, hostPose=True, joinOrder=2)
BU43R = mv.on_shaft(s43, "부시", _AXL, (-1, 0, 0), against=(WH42R, "h1", "recess"), hostPose=True, joinOrder=1)
_tip43 = -float(AX41.p[0]) + _blen("축") / 2; _tipR43 = -float(_AXL.p[0]) + _blen("축") / 2   # -X 방향 좌표
GR43.extra.update(hover=round(_tip43 + float(GR43.p[0]) + _blen("큰기어") / 2 + mv.plate_hover(), 2), horizontal=True)   # 띄운 기어가 축 끝 바깥
BU43F.extra.update(hover=round(_tip43 + mv.plate_hover() + _blen("큰기어") + mv.plate_hover() + _blen("부시") / 2 + float(BU43F.p[0]), 2), horizontal=True)   # 띄운 기어 바깥
BU43R.extra.update(hover=round(_tipR43 + float(BU43R.p[0]) + _blen("부시") / 2 + mv.plate_hover(), 2), horizontal=True)
s43.cam = (-0.99, 1.02, False, [(-240, -30, -220), (-40, 90, 180)], None, None); s43.camSrc = "fit"   # focus 2점 = 띄운 부시까지

# ── 44 ── 교재 100쪽 44: 2번에서 영점을 잡고 분리해 둔 메인보드를 뒤(-Z) 흰 59프레임에 올린다. 밑 돌기 2개 → 가운데 줄, 바깥 끝에서 3·5번째 구멍(책 초록 링 2). 노란 버튼 위·바깥쪽, 단자 줄은 모터 쪽(+Z).
import cubo_finish as _cf44, cable3 as _c344
s44 = SKEL[43]; s44.kw.pop("noPart", None)
s44.note = "[교재 44] 메인보드의 밑 돌기 2개를 뒤쪽 흰 프레임에 끼워 올려요. 노란 버튼이 위, 선 꽂는 자리가 앞(모터 쪽)이에요."
for _k in (44, 45): A.steps[_k - 1].kw["hideMade"].pop("2:%d" % s2.parts.index(MB1))
_R44 = np.diag([-1.0, 1.0, -1.0])
_c44 = _copy37.copy(MB1); _c44.R = _R44 @ MB1.R
_P44 = _tp37[0]   # 36번 59프레임의 37번에서 덮은 뒤 자리
def _h44(z): return min(_P44.conn["holes"], key=lambda h: np.linalg.norm(_P44.hole(h["id"])["pos"][[0, 2]] - (0.0, z)))["id"]
_sh44 = merge_shift(_c44, "p2", _P44, _h44(-70.0))
_c44.p = MB1.p + _sh44
assert np.linalg.norm((_c44.peg("p1")["pos"] - _P44.hole(_h44(-50.0))["pos"])[[0, 2]]) < 1, "44 p1"
s44.move_made(Group("메인보드", [MB1]), _R44, pivot=tuple(float(v) for v in MB1.p), shift=tuple(float(v) for v in _sh44), dir=[0, 1, 0],
              hover=round(mv._len_along(MB1, np.array((0.0, 1.0, 0.0))) + mv.auto_hover.__defaults__[0], 1), group="44mb", marks={id(MB1): join_marks(_c44, [_P44])}, recv=(P59_36,))
s44.cam = (-2.06, 0.88, False, None, None, None); s44.camSrc = "eye"
_prev44 = next((A.steps[_k].kw["bands"] for _k in range(42, 1, -1) if A.steps[_k].kw.get("bands")), [])
s44.kw["bands"] = list(_prev44) + _c344.mode_mark(_c44.p, _c44.R, 1) + _c344.mode_mark(_c44.p, _c44.R, 3)   # 9번 모드
# ── 45 ── 교재 100쪽 45: 케이블 연결(DC모터 → L·R MOTOR, 서보 → OUTPUT 3). 책 시점 = 위에서(모터 쪽이 위).
s45 = SKEL[44]; s45.kw["madeNoPart"] = True
s45.note = "[교재 45] 모터 선 2개를 메인보드 양옆 L·R MOTOR에, 서보모터 선을 OUTPUT 3에 꽂아요."
s45.cam = (3.14, 0.32, False, [(-50, 0, -90), (50, 60, 200)], None, None); s45.camSrc = "eye"   # focus 2점 = 화면 거리, 메인보드 뒤 옆면이 조금 보이게

A.meta["lift"] = {**(A.meta.get("lift") or {}), "3": floor_lift(A, 3)}   # 3번 볼트가 판 아래로 멀리 있어 화면 전체를 올린다(G24)
for _k in (4, 5, 6): A.meta["lift"] = {**A.meta["lift"], str(_k): floor_lift(A, _k)}
from asmlib import _view_low
for _k in range(7, 47):   # 5번 115·리벳·너트가 515 아래(y<0)라 뒤 번호·완성(46)도 보이는 가장 낮은 점만큼 올린다
    _low = _view_low(A, _k)[0]
    if _low is not None and _low < 0: A.meta["lift"][str(_k)] = float(np.ceil(-_low))
floor_lift(A, 10)   # 10번 결합 전 띄운 17·너트가 바닥 아래 — 화면 전체를 올린다(G24)
floor_lift(A, 18)   # 18번 아래에서 올라오는 너트가 바닥 아래 — 화면 전체를 올린다(G24)
floor_lift(A, 19)   # 19번 아래로 띄운 서보혼·17프레임·부시가 바닥 아래 — 화면 전체를 올린다(G24)
floor_lift(A, 23)   # 23번 아래에서 올라오는 515·너트가 바닥 아래 — 화면 전체를 올린다(G24)
floor_lift(A, 32)   # 32번 아래에서 올라오는 너트가 바닥 아래 — 화면 전체를 올린다(G24)
floor_lift(A, 36)   # 36번 아래에서 올라오는 59·너트가 바닥 아래 — 화면 전체를 올린다(G24)
A.meta["finalSlot"] = 0   # 완성 화면 = 본체 창고
import stepchecks; stepchecks.apply(A, "racingcar")
_cf44.connect(A, {45: {"servo": "3", "motors": True}}, [])   # 모드 불은 44번 bands 에서 이어진다

# ── 03 부품 정리 (1차): 번호별 사용 부품(교재 92~100쪽에서 읽음)
USED = {
    1: "713프레임 1, 19프레임 2, 리벳 4, 8볼트 2, 너트 2", 2: "없음(서보모터 영점 잡기)", 3: "서보모터 1, 서보고정볼트 1",
    4: "515프레임 1, 리벳 4, 8볼트 2, 너트 2", 5: "115프레임 1, 리벳 2, 8볼트 1, 너트 1", 6: "35프레임 2, 리벳 2", 7: "DC모터 2, 35프레임 2",
    8: "35프레임 1, 25프레임 1, 3단블록 2", 9: "없음(합치는 단계)", 10: "115프레임 1, 17프레임 1, 리벳 2, 8볼트 1, 너트 1", 11: "리벳 2", 12: "2단블록 2", 13: "35프레임 1, 리벳 2",
    14: "59프레임 2, 2단블록 5", 15: "없음(합치는 단계)", 16: "29프레임 1, 리벳 4", 17: "15프레임 2, 리벳 2", 18: "17프레임 1, 리벳 2, 12볼트 1, 너트 1", 19: "서보혼 1, 17프레임 1, T축 1, 부시 2",
    20: "리벳 2, 5볼트 1", 21: "2단블록 4, 25프레임 2", 22: "없음(합치는 단계)", 23: "515프레임 1, 리벳 4, 8볼트 1, 너트 1",
    24: "35프레임 2, 3단블록 4, 25프레임 2, 15프레임 2 (24~25번 2개 만들기)", 25: "축 2, 부시 4 (2벌)", 26: "없음(합치는 단계)",
    27: "39프레임 1, 3단블록 2", 28: "없음(합치는 단계)", 29: "25프레임 2, 2단블록 4", 30: "515프레임 1", 31: "없음(합치는 단계)",
    32: "59프레임 1, 515프레임 1, 리벳 2, 8볼트 1, 너트 1", 33: "39프레임 1, 3단블록 2", 34: "19프레임 1", 35: "39프레임 1", 36: "59프레임 1, 리벳 2, 8볼트 1, 너트 1",
    37: "없음(합치는 단계)", 38: "축 1, 부시 1", 39: "중간바퀴 2", 40: "큰기어 1, 부시 2", 41: "축 1, 부시 1", 42: "중간바퀴 2", 43: "큰기어 1, 부시 2", 44: "메인보드 1", 45: "없음(케이블 연결)",
}
for _i, _u in USED.items():
    _pp = A.steps[_i - 1].note.split("\n▣ 사용 부품:")
    _tail = ("\n" + _pp[1].split("\n", 1)[1]) if len(_pp) > 1 and "\n" in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + "\n▣ 사용 부품: " + _u + _tail

# ── 04 창고 정리 (1차): 1 = 본체(메인), 2 = 따로 만드는 자리. 합치는 번호에서 1 로 가져온다
_SUB = [(8,), (10,), (14,), (17, 18, 19), (21,), (24, 25), (27,), (29, 30), (32, 33, 34, 35, 36)]   # 따로 만드는 묶음(책 번호)
_SUBN = {n: g for g in _SUB for n in g}
for _n in range(1, 46):
    _kw = A.steps[_n - 1].kw
    _g = _SUBN.get(_n)
    _kw["slot"] = 2 if _g else 1
    if _g:
        _kw["hideMade"] = {str(j): "다른 창고 조립품" for j in range(1, _n) if j not in _g}
    else:
        _sm = [j for j in range(1, _n) if j in _SUBN]
        if _sm: _kw["showMade"] = _sm
    _prev = 2 if _SUBN.get(_n - 1) else 1
    if _n == 1: _kw["history"] = "창고 1에서 새로 시작 → 그룹 1"
    elif _g and (_prev == 1 or _SUBN.get(_n - 1) != _g): _kw["history"] = "창고 2에서 새로 시작 → 그룹 1"
    elif not _g and _prev == 2: _kw["history"] = "창고 2에서 만든 %d~%d번 묶음을 창고 1로 불러와 본체에 합침" % (_SUBN[_n - 1][0], _SUBN[_n - 1][-1])
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("racingcar_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("racingcar_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
