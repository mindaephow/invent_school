# 큐보 3권 장갑차(교재 ?~?쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 28개 종류):
#   2단블록 2
#   3단블록 6
#   17프레임 2
#   115프레임 2
#   27프레임 2
#   35프레임 2
#   315프레임 2
#   515프레임 2
#   713프레임 2
#   리벳 16
#   부시 6
#   축 4
#   2열브라켓 2
#   큰기어 2
#   DC모터 2
#   메인보드 1
#   리모컨 1
#   고무밴드 2
#   중간바퀴 2
#   캐터필러 28
#   스프라켓 2
#   너트 4
#   8볼트 4
#   12볼트 1
#   서보모터 1
#   서보고정볼트 1
#   둥근서보혼 1
#   육각큰기어 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, 'asmlib.py')) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib import *

A = Asm("cubo-3-armoredcar", "장갑차", "교재 42~47쪽 · 장갑차 (1~31단계)", camera={"target": [27.5, 55.7, -29.4], "radius": 440, "theta": 2.35, "phi": 0.95},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates", qtyOverride={"고무밴드": 0})   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("armoredcar_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("armoredcar_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.

# 쪽 표: 42쪽 완성품(0)·LIST·1~2 / 43쪽 3~8 / 44쪽 9~14 / 45쪽 15~20 / 46쪽 21~26 / 47쪽 27~31+완성(99, 단계 아님)
# 48쪽 "고무밴드 장전하기" 1·2, 49·50쪽 작동·프로그램은 완성 뒤 안내라 단계로 만들지 않음
_PAGE = {**{n: 42 for n in (1, 2)}, **{n: 43 for n in range(3, 9)}, **{n: 44 for n in range(9, 15)}, **{n: 45 for n in range(15, 21)}, **{n: 46 for n in range(21, 27)}, **{n: 47 for n in range(27, 32)}}
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True) for _n in range(1, 32)]
for _k in range(1, 32): A.steps[_k - 1].cam = (-0.79, 0.95, False, None, None, None); A.steps[_k - 1].camSrc = "guess"
# ── 1 ── 교재 42쪽 1: 515프레임을 세워(구멍면이 카메라 쪽 +Z, 줄1이 위) 놓고, 리벳 3개를 칸15·줄3 / 칸14·줄4 / 칸15·줄4 에 앞에서 꽂는다(책 링 cellmap).
#   2열브라켓(세로벽 h1~h4가 판 쪽, 짧은 쪽 발이 앞·아래)이 리벳 3개 p2 에 h2·h3·h1 로 결합, 남은 위-왼 구멍 h4 ↔ 판 칸14·줄3 은 8볼트(앞→뒤)+너트(판 뒤).
import moves as mv
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 42쪽 1] 515프레임을 세우고 리벳 3개를 꽂아 2열브라켓(짧은 쪽이 앞·아래)을 대고, 남은 구멍은 8볼트+너트로 고정해요."
p1 = s1.place("515프레임", orient("515프레임", {"홀면 +y": "+Z"}), (0, 25, 0))
rv1 = mv.rivets(s1, p1, [(15, 3), (14, 4), (15, 4)], face="+y", R=orient("리벳", {"돌기면 +y": "+Z"}))
R_BR1 = orient("2열브라켓", {"홀면 +y": "+Z", "홀면 +z": "위"})
br1 = mv.plate_on_rivets(s1, "2열브라켓", R_BR1, rv1, ["h2", "h3", "h1"], face="-y", faceFromHole=True)
R_BT1 = orient("8볼트", {"돌기면 -y": "-Z"})
bt1 = s1.attach("8볼트", R_BT1, {"p1": (br1, "h4")}, dir=[0, 0, 1], joinOrder=3); bt1.extra["pegDepth"] = bt1.conn["pegs"][0]["len"]   # 볼트 화살표 꼬리 = 나사 길이(G 볼트 5)
nt1 = s1.attach("너트", R_BT1, {"p1": (p1, "홀면 -y 열14·줄3")}, dir=[0, 0, -1], joinOrder=3)
A.steps[0].cam = (0.72, 1.34, False, None, None, None); A.steps[0].camSrc = "fit"
# ── 2 ── 교재 42쪽 2: 1번 조립(515프레임 오른쪽 끝에 브라켓) 그대로. 리벳 2개를 판 앞면 칸1·줄3 / 칸7·줄3 에 앞에서 꽂고(구멍 6칸 간격, 책 링 cellmap·hf 격자),
#   빨간 17프레임(구멍 7개)의 양 끝 구멍 h1·h7 이 리벳 p2 에 앞에서 끼워진다(초록 링 2개).
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 42쪽 2] 리벳 2개를 판 왼쪽 앞(칸1·칸7, 줄3)에 꽂고 빨간 17프레임의 양 끝 구멍을 끼워요."
rv2 = mv.rivets(s2, p1, [(1, 3), (7, 3)], face="+y", R=orient("리벳", {"돌기면 +y": "+Z"}))
R_BAR2 = orient("17프레임", {"홀면 +y": "+Z"})
bar2 = mv.plate_on_rivets(s2, "17프레임", R_BAR2, rv2, ["h1", "h7"], face="-y", faceFromHole=True)
A.steps[1].cam = (0.43, 0.98, False, None, None, None); A.steps[1].camSrc = "fit"
# ── 3 ── 교재 43쪽 3: 새 창고(창고 2) 첫 부품 = 세로로 선 3단블록(돌기 3개가 +Z 쪽, 위 끝 돌기 p1 이 위). 가로 3단블록(돌기 3개 +Z, 끝 돌기 p1 오른쪽)의 오른쪽 끝 구멍 h3 이 그 위 끝 돌기에 위에서 아래로 끼워진다(초록 링 1개).
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 43쪽 3] 세로로 세운 3단블록의 위 끝 돌기에 가로 3단블록의 오른쪽 끝 구멍을 위에서 끼워요."
blkA3 = s3.place("3단블록", orient("3단블록", {"돌기면 +z": "+Z", "돌기면 +x": "위"}), (0, 20, 0))   # 새 창고 첫 부품(원점 중심, 예외)
blkB3 = s3.recv("3단블록", np.eye(3), {"h3": (blkA3, "p1")}, joinOrder=2)
_h3 = [h for h in blkB3.conn["holes"] if h["id"] == "h3"][0]; _hc = np.array(blkB3.world("hole", _h3)["pos"], float)   # 블록 끝 돌기를 받는 구멍: 링이 구멍 중심에 오도록 구멍 연결점(길이 10)에서 계산(faceFromHole 은 리벳 전용)
blkB3.extra["thick"] = float(_h3["len"]); blkB3.extra["faceMarks"] = [[round(float(v), 2) for v in _hc + np.array([0, 1.0, 0]) * float(_h3["len"]) / 2]]
A.steps[2].cam = (0.43, 0.98, False, None, None, None); A.steps[2].camSrc = "eye"
# ── 4 ── 교재 43쪽 4: 판을 뒤집어 뒤쪽(−Z)에서 본 그림. 창고 2 의 L자 묶음(3번)을 판 뒤쪽에 붙이고, 새 2단블록 2개도 뒤쪽에 붙인다.
#   책(뒤에서 본 칸, 왼쪽 첫 열=1 → 판 자체 열 = 16−뒤 칸): L자 묶음 가로 3단블록 돌기 3개 → 판 열15·14·13 줄2, 세로 3단블록 돌기 3개 → 판 열13 줄3·4·5(링 6개).
#   위 2단블록 돌기 2개 → 판 열2·1 줄2, 아래 2단블록 돌기 2개 → 판 열2·1 줄4(링 4개; hf 격자 04_P 로 센 값). 3단블록은 양쪽 면에 돌기가 있어 3번에서 안 쓰던 −Z 쪽 돌기 면이 판으로 들어간다.
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 43쪽 4] 판을 뒤집어 뒤쪽에서 봐요. L자 묶음(3번)의 돌기 6개를 판 뒤쪽 구멍에, 2단블록 2개의 돌기 4개도 판 뒤쪽 구멍에 끼워요."
G4 = A.group("3번 L자 묶음(창고 2)", [blkA3, blkB3])
_R4 = np.array([[-1.0, 0, 0], [0, 1.0, 0], [0, 0, -1.0]])   # tiltjoin.py R "0,0,1=0,0,-1" "0,1,0=0,1,0" — 묶음을 위아래축으로 180° 돌려 3번에서 −Z 를 보던 돌기 면이 판(+Z) 쪽을 보게 한다
_pv4 = G4.center(); _sv4 = [(q.p.copy(), q.R.copy()) for q in G4.parts]
for _q in G4.parts: _q.p = _R4 @ (_q.p - _pv4) + _pv4; _q.R = _R4 @ _q.R
_sh4 = merge_shift(blkA3, "p7", p1, "h43")   # 세로 블록 위 돌기(p7) → 판 열13·줄3 (구멍 id h43)
for _q, (_p0, _R0) in zip(G4.parts, _sv4): _q.p, _q.R = _p0, _R0
s4.move_made(G4, _R4, pivot=_pv4, shift=tuple(float(v) for v in _sh4), dir=[0, 0, -1], group="3번 L자 묶음", marks="auto")   # 뒤쪽(−Z)에서 가져와 판 뒤에 붙인다
R_B4 = orient("2단블록", {"돌기면 +z": "+Z", "홀면 +y": "위"})
bkU4 = mv.pegs_into(s4, "2단블록", R_B4, p1, [(1, 2), (2, 2)], peg_face="+z", hole_face="-y")
bkL4 = mv.pegs_into(s4, "2단블록", R_B4, p1, [(1, 4), (2, 4)], peg_face="+z", hole_face="-y")
A.steps[3].cam = (-3.09, 1.09, False, None, None, None); A.steps[3].camSrc = "fit"
# ── 5 ── 교재 43쪽 5: 새 창고(창고 2) 첫 부품 = 713프레임(검은 판, 구멍면 위). 서보모터를 출력축(금색)이 위, 돌기 3개가 아래, 케이블이 −Z(뒤·오른쪽 위)로 나가게 세워 얹는다.
#   책 링(hf 격자 05_P): 초록 2 = 판 칸7·줄4 / 칸7·줄6 이 서보 돌기 p2·p4 를 받고, 가운데 노랑 = 칸7·줄5 구멍에 서보고정볼트를 판 아래에서 올려 서보 나사 구멍(s2)에 조인다.
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 43쪽 5] 검은 713프레임 위에 서보모터를 세워 돌기 3개를 판 구멍에 끼우고, 판 아래에서 서보고정볼트를 올려 조여요."
PL5 = s5.place("713프레임", orient("713프레임", {"홀면 +y": "위"}), (0, 2.5, 0))   # 새 창고 첫 부품(원점 중심, 예외)
R_SV5 = orient("서보모터", {"돌기면 -y": "아래", "홀면 +x": "-X"})   # 출력축 위, 케이블(로컬 +z)이 −Z, 라벨(나사) 면이 +X 반대쪽
SV5 = s5.attach("서보모터", R_SV5, {"p2": (PL5, "홀면 +y 열7·줄4"), "p4": (PL5, "홀면 +y 열7·줄6")})
BT5 = s5.attach("서보고정볼트", np.diag([1.0, -1.0, -1.0]), {"p1": (PL5, "홀면 -y 열7·줄5")}, dir=[0, -1, 0])
A.steps[4].cam = (0.51, 0.81, False, None, None, None); A.steps[4].camSrc = "fit"
# ── 6 ── 교재 43쪽 6: 5번 서보 판(창고 2)을 몸(창고 1)에 합친다. 몸 오른쪽 아래 세로 3단블록의 아래 돌기 p2(초록 링 1개)가 판 칸1·줄4 구멍으로, 2열브라켓 짧은 발의 바깥 아래 구멍 h8(노랑 링)이 판 칸2·줄7 구멍과 일직선이 된다.
#   노란 링 = 8볼트를 위에서 브라켓 h8 → 판 칸2·줄7 로, 판 아래에서 너트가 받는다(책 확대·hf 격자 06_P·06_U 로 센 값). 판(서보 얹힌 채)은 제자리, 몸이 위에서 내려와 합친다(책 화살표 꼬리 = 몸 돌기).
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 43쪽 6] 서보 판을 몸 아래에 합쳐요. 몸의 아래 돌기 하나가 판 구멍에 들어가고, 브라켓 발 구멍은 8볼트를 위에서 끼워 판 아래 너트로 조여요."
G6 = A.group("1~4번 몸(창고 1)", [q for q in A.parts if q.step.index <= 4]); G6p = A.group("5번 서보 판(창고 2)", [PL5, SV5, BT5])
_C6 = (55.0, 0.0, 0.0)   # 합친 모습이 작업대 원점 가까이 오게 두 묶음을 같이 옮기는 평행 이동(중심 위치 검사 ±100) — 몸과 판의 상대 위치는 결합(merge_shift)이 정한다
_sh6 = merge_shift(blkA3, "p2", PL5, "h40")   # 몸 세로 3단블록 아래 돌기 p2 → 판 칸1·줄4 구멍 h40
s6.move_made(G6, np.eye(3), pivot=G6.center(), shift=tuple(float(v) + c for v, c in zip(_sh6, _C6)), dir=[0, 1, 0], group="1~4번 몸", marks="auto")   # 책: 몸이 판 위에서 내려와 합친다
s6.move_made(G6p, np.eye(3), pivot=G6p.center(), shift=_C6, dir=[0, 1, 0], hover=0.01, group="5번 서보 판", noGuide=True)   # 판은 책에서 제자리(화살표 없음)
for _q in G6p.parts: _q.extra["loose"] = True; _q.extra["noMarkCheck"] = True
R_BT6 = orient("8볼트", {"돌기면 -y": "아래"})
bt6 = s6.attach("8볼트", R_BT6, {"p1": (br1, "h8")}, dir=[0, 1, 0], joinOrder=3, hostPose=True); bt6.extra["pegDepth"] = bt6.conn["pegs"][0]["len"]
nt6 = s6.attach("너트", R_BT6, {"p1": (PL5, "홀면 -y 열2·줄7")}, dir=[0, -1, 0], joinOrder=3)
A.steps[5].cam = (-0.01, 0.98, False, None, None, None); A.steps[5].camSrc = "fit"
# ── 7 ── 교재 43쪽 7: 1번과 좌우 반대. 새 창고(창고 2) 첫 부품 = 515프레임을 세워(구멍면이 카메라 쪽 +Z, 줄1이 위) 놓고, 리벳 3개를 칸1·줄3 / 칸1·줄4 / 칸2·줄4 에 앞에서 꽂는다(책 링 cellmap·hf 격자 07_P).
#   2열브라켓은 1번과 같은 자세(좌우 대칭 부품이라 거울은 구멍 id 만 바뀐다): 세로벽 h4(위-왼)·h3(아래-왼)·h1(아래-오른)이 리벳 p2 에, 남은 위-오른 구멍 h2 ↔ 판 칸2·줄3 은 8볼트(앞→뒤)+너트(판 뒤).
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 43쪽 7] 1번과 좌우 반대로, 515프레임을 세우고 리벳 3개(왼쪽 아래)를 꽂아 2열브라켓(짧은 쪽이 앞·아래)을 대고, 남은 구멍은 8볼트+너트로 고정해요."
p7 = s7.place("515프레임", orient("515프레임", {"홀면 +y": "+Z"}), (0, 25, 0))   # 새 창고 첫 부품(원점 중심, 예외)
rv7 = mv.rivets(s7, p7, [(1, 3), (1, 4), (2, 4)], face="+y", R=orient("리벳", {"돌기면 +y": "+Z"}))
br7 = mv.plate_on_rivets(s7, "2열브라켓", R_BR1, rv7, ["h4", "h3", "h1"], face="-y", faceFromHole=True)
bt7 = s7.attach("8볼트", R_BT1, {"p1": (br7, "h2")}, dir=[0, 0, 1], joinOrder=3); bt7.extra["pegDepth"] = bt7.conn["pegs"][0]["len"]
nt7 = s7.attach("너트", R_BT1, {"p1": (p7, "홀면 -y 열2·줄3")}, dir=[0, 0, -1], joinOrder=3)
A.steps[6].cam = (-0.77, 1.35, False, None, None, None); A.steps[6].camSrc = "fit"
s7.kw["hideMade"] = {str(_k): "앞 창고 부품(책 7번 그림에 없음)" for _k in range(1, 7)}   # 아래 hideMade 표(_HIDE_SC)와 같은 값 — stepchecks.apply 가 그보다 먼저 돌아 리벳 틈 점검에 숨긴 1번 판이 끼지 않게 미리 적는다
# ── 8 ── 교재 43쪽 8: 2번과 같은 장면을 7번 판(창고 2)에서. 리벳 2개를 판 앞면 칸9·줄3 / 칸15·줄3 에 앞에서 꽂고(구멍 6칸 간격, 책 링 cellmap·hf 격자 08_P),
#   빨간 17프레임(구멍 7개)의 양 끝 구멍 h1·h7 이 리벳 p2 에 앞에서 끼워진다(초록 링 2개). 7번 판·브라켓·리벳 3·8볼트·너트는 제자리.
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 43쪽 8] 리벳 2개를 판 오른쪽 앞(칸9·칸15, 줄3)에 꽂고 빨간 17프레임의 양 끝 구멍을 끼워요."
rv8 = mv.rivets(s8, p7, [(9, 3), (15, 3)], face="+y", R=orient("리벳", {"돌기면 +y": "+Z"}))
bar8 = mv.plate_on_rivets(s8, "17프레임", R_BAR2, rv8, ["h1", "h7"], face="-y", faceFromHole=True)
A.steps[7].cam = (-0.37, 1.04, False, None, None, None); A.steps[7].camSrc = "fit"
s8.kw["hideMade"] = {str(_k): "앞 창고 부품(책 8번 그림에 없음)" for _k in range(1, 7)}   # 아래 hideMade 표(_HIDE_SC)와 같은 값 — 7번과 같은 이유(리벳 틈 점검에 숨긴 1번 판이 끼지 않게 미리)
# ── 9 ── 교재 44쪽 9: 책 "6 돌리기" — 6번 조립(몸 1~4번 + 서보 판 + 볼트)을 위아래축으로 180° 돌려 몸 판 안쪽(블록 면)이 카메라 쪽을 보게 한 것이 먼 벽, 7~8번 판(창고 2)이 가까운 벽이다.
#   먼 벽 블록의 반대쪽 돌기가 가까운 벽 구멍에 끼워진다(링 10개, 책 확대로 센 값): 왼쪽 L자 = 가로 3단블록 돌기 3(가까운 벽 줄2 칸1·2·3) + 세로 3단블록 돌기 3(칸3 줄3·4·5), 오른쪽 2단블록 2개 = 돌기 2씩(줄2 칸14·15, 줄4 칸14·15).
#   먼 벽 열 c 는 돌리면 가까운 벽 열 16−c 와 같은 줄에 마주 선다(두 벽 모두 515프레임 15칸×5줄). 화살표 꼬리 = 먼 벽 블록 돌기 → 몸+서보 판 묶음이 움직이고 7~8번 판은 제자리.
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 44쪽 9] 6번 조립을 180° 돌려 블록이 안쪽을 보게 하고, 블록 돌기 10개(왼쪽 L자 6개·오른쪽 2단블록 4개)를 7~8번 판 구멍에 끼워요."
s9.kw["bookMark"] = {"type": "rotate", "label": "6 돌리기"}   # 책 9번 왼쪽 위 파란 곡선 화살표 "6 …리기"(돌리기)
G9 = A.group("1~6번 몸+서보 판(창고 1)", [q for q in A.parts if q.step.index <= 6]); G9p = A.group("7~8번 판(창고 2)", [q for q in A.parts if q.step.index in (7, 8)])
_R9 = np.diag([-1.0, 1.0, -1.0])   # 위아래축 180° — 몸 판의 블록 면(−Z)이 +Z(카메라·가까운 벽) 쪽을 보게
_pv9 = G9.center(); _sv9 = [(q.p.copy(), q.R.copy()) for q in G9.parts]
for _q in G9.parts: _q.p = _R9 @ (_q.p - _pv9) + _pv9; _q.R = _R9 @ _q.R
_sh9 = merge_shift(blkA3, "p4", p7, "h48")   # 세로 3단블록 바깥 돌기 p4(몸 판 줄4) → 가까운 벽 칸3·줄4 구멍 h48
for _q, (_p0, _R0) in zip(G9.parts, _sv9): _q.p, _q.R = _p0, _R0
_dy9 = -float(_sh9[1])   # 합치면 몸이 아래로 내려가 서보 판이 바닥(y=0) 아래로 가므로, 7~8번 판을 그만큼 위로 같이 올려 몸은 높이를 그대로 둔다(결합이 정한 높이 차)
s9.move_made(G9p, np.eye(3), pivot=G9p.center(), shift=(0.0, _dy9, 0.0), dir=[0, 1, 0], hover=0.01, group="7~8번 판", noGuide=True)   # 책에서 제자리(화살표 없음)
s9.move_made(G9, _R9, pivot=_pv9, shift=(float(_sh9[0]), 0.0, float(_sh9[2])), dir=[0, 0, -1], group="6번 조립 돌리기", marks="auto")   # 몸+서보 판이 뒤(−Z)에서 와서 가까운 벽에 붙는다
A.steps[8].cam = (-0.37, 1.04, False, None, None, None); A.steps[8].camSrc = "fit"
# ── 10 ── 교재 44쪽 10: 9번 완성 모습 그대로. 가까운 벽(7번 515프레임) 왼쪽 아래의 2열브라켓(7번 것) 짧은 발이 서보 판 위에 얹혀 있고, 그 발의 바깥(앞) 아래-오른쪽 구멍 h7 ↔ 서보 판 칸2·줄1 구멍(노랑 링 1개).
#   8볼트를 위에서 브라켓 h7 → 판 칸2·줄1 로 넣고 판 아래에서 너트가 받는다(6번 몸 브라켓 h8 ↔ 판 칸2·줄7 와 같은 동작). 책 확대·hf 격자 10_U(서보 판 13×7, 칸1 = 벽 쪽 오른쪽 끝, 줄1 = 앞 가장자리)로 센 값.
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 44쪽 10] 앞 벽 왼쪽 아래 브라켓 발 구멍에 8볼트를 위에서 넣어 서보 판 구멍을 지나, 판 아래에서 너트로 조여요."
bt10 = s10.attach("8볼트", R_BT6, {"p1": (br7, "h7")}, dir=[0, 1, 0], joinOrder=3, hostPose=True); bt10.extra["pegDepth"] = bt10.conn["pegs"][0]["len"]
nt10 = s10.attach("너트", R_BT6, {"p1": (PL5, "홀면 -y 열2·줄1")}, dir=[0, -1, 0], joinOrder=3, hostPose=True)
A.steps[9].cam = (-0.57, 0.93, False, None, None, None); A.steps[9].camSrc = "fit"
# ── 11 ── 교재 44쪽 11: 10번 완성 모습 그대로. 두 벽 사이 블록 위 구멍 두 곳에 리벳 2개를 위에서 꽂고(왼쪽 = 가로 3단블록 위 구멍 h2, 오른쪽 = 위 2단블록 위 구멍 h2, 구멍 간격 120mm),
#   흰 115프레임(구멍 15개)이 그 위에서 내려와 리벳 윗돌기 2개에 2번째·14번째 구멍 h2·h14 로 끼워진다(초록 링 2개). 리벳 먼저(joinOrder 1)·바 나중(joinOrder 2).
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 44쪽 11] 두 벽 사이 블록 위 구멍 두 곳에 리벳 2개를 꽂고, 흰 긴 바(15프레임)의 2번째·14번째 구멍을 그 위에 끼워요."
rvL11 = mv.rivets(s11, blkB3, ["h2"], face="+y", hostPose=True)
rvR11 = mv.rivets(s11, bkU4, ["h2"], face="+y", hostPose=True)
R_BAR11 = orient("115프레임", {"홀면 +y": "위"})
bar11 = mv.plate_on_rivets(s11, "115프레임", R_BAR11, rvL11 + rvR11, ["h2", "h14"], face="-y", faceFromHole=True)
A.steps[10].cam = (-0.71, 0.48, False, None, None, None); A.steps[10].camSrc = "fit"
# ── 12 ── 교재 44쪽 12: 11번 완성 모습 그대로(흰 바가 두 리벳 위에 앉아 있고 그 사이 벽 안쪽에 보인다). 리벳 2개를 그 바 양 끝 구멍(h1·h15)에 위에서 꽂고
#   (바 끝 구멍 안에서 큰 머리가 위로 솟은 모양 — 11번 리벳은 구멍 안에 낮게 들어가 있다), 두 번째 흰 115프레임(구멍 15개)이 그 위에서 내려와 리벳 윗돌기 2개에 자기 h1·h15 로 끼워진다(초록 링 2개).
#   책 11번의 반대쪽 같은 장면: 11번은 가운데쪽 구멍(2·14번째), 12번은 끝 구멍(1·15번째). 리벳 먼저(joinOrder 1)·바 나중(joinOrder 2).
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 44쪽 12] 앞 번호의 흰 바 양 끝 구멍에 리벳 2개를 꽂고, 흰 긴 바(15프레임) 하나를 더 그 위에 끼워요."
rv12 = mv.rivets(s12, bar11, ["h1", "h15"], face="+y", hostPose=True)
bar12 = mv.plate_on_rivets(s12, "115프레임", R_BAR11, rv12, ["h1", "h15"], face="-y", faceFromHole=True)
A.steps[11].cam = (-0.71, 0.48, False, None, None, None); A.steps[11].camSrc = "fit"
# ── 13 ── 교재 44쪽 13: 새 창고(창고 2) 첫 부품 = 315프레임(구멍면 위, 3줄×15칸, 칸1 = 왼쪽 끝·줄1 = 뒤). DC모터를 위에서 내려 판 구멍 2개(초록 링 2개, 책 확대·hf 격자 13_P: 칸1·줄2 / 칸5·줄2, 40mm)에 끼운다.
#   모터 자세(책 13 + DB 연결점): 빨간 십자·구멍 8개 면(−y, cross_back)이 위, 판에 끼는 돌기 p1·p2(+y 면, 피치 40)가 아래, 케이블 쪽(모델 +z)이 왼쪽(−X). 책에서 앞면 아래에 보이는 원통 2개는 옆면 돌기 p5·p6(피치 20, 쓰지 않음)이고 화살표는 아래 면 p1·p2 에서 나간다.
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 44쪽 13] 검은 315프레임(3줄×15칸) 위에 DC모터를 내려 아래 돌기 2개를 판 왼쪽 끝 칸1·칸5(줄2) 구멍에 끼워요."
P13 = s13.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (0, 2.5, 0))   # 새 창고 첫 부품(원점 중심, 예외)
R_DC13 = orient("DC모터", {"돌기면 +y": "아래", "돌기면 +x": "-Z"})   # 십자 면(−y)이 위, 돌기 p1·p2 면(+y)이 판 쪽(아래), 케이블(모델 +z)이 −X(책 왼쪽), 옆돌기 p5·p6 면(−x)이 카메라 쪽 +Z
MO13 = mv.pegs_into(s13, "DC모터", R_DC13, P13, [(1, 2), (5, 2)], pegs=["p1", "p2"], hole_face="+y")
A.steps[12].cam = (-0.33, 0.65, False, None, None, None); A.steps[12].camSrc = "fit"
s13.kw["slot"] = 2; s13.kw["hideMade"] = {str(_k): "앞 창고 부품(책 13번 그림에 없음)" for _k in range(1, 13)}   # 아래 _SLOT_SC·hideMade 표와 같은 값 — auto_hover 가 그보다 먼저 돌아 앞 창고 515프레임이 띄움 장애물로 끼지 않게 미리 적는다(14번과 같은 방식)
# ── 14 ── 교재 44쪽 14: 새 창고(창고 3) 첫 부품 = 35프레임(구멍면 위, 5칸×3줄, 칸1 = 왼쪽 끝(−X)·줄1 = 뒤(−Z)). 3단블록 2개가 위에서 내려와 각 블록 아래 면 돌기 2개(양 끝 p5·p3, 피치 20)씩 판 네 모서리 구멍(초록 링 4개, 책 확대·hf 격자 14_P: 칸1·줄1 / 칸1·줄3 / 칸5·줄1 / 칸5·줄3)에 끼운다.
#   블록 자세(책 14): 긴 쪽이 줄 방향(Z), 돌기 3개 면이 위·반대 면(p6~p8 쪽 아닌 p3~p5 면)이 아래, 큰 구멍 면이 −X(책 왼쪽 아래), 끝 돌기 p1 이 +Z(줄3) 쪽. 두 블록은 같은 자세다(책에서 둘 다 큰 구멍 면이 왼쪽·끝 원통이 오른쪽 아래).
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 44쪽 14] 35프레임(5칸×3줄) 위에 3단블록 2개를 내려 각 블록 아래 돌기 2개씩을 판 왼쪽 끝(칸1)·오른쪽 끝(칸5)의 줄1·줄3 구멍에 끼워요."
P14 = s14.place("35프레임", orient("35프레임", {"홀면 +y": "위"}), (0, 2.5, 0))   # 새 창고 첫 부품(원점 중심, 예외)
R_BK14 = orient("3단블록", {"돌기면 +z": "아래", "돌기면 +x": "+Z"})   # 돌기 3개 면(+z)이 아래, 끝 돌기 p1(+x)이 +Z(줄3 쪽)
BKL14 = mv.pegs_into(s14, "3단블록", R_BK14, P14, [(1, 1), (1, 3)], pegs=["p5", "p3"], hole_face="+y")
BKR14 = mv.pegs_into(s14, "3단블록", R_BK14, P14, [(5, 1), (5, 3)], pegs=["p5", "p3"], hole_face="+y")
A.steps[13].cam = (-0.63, 0.77, False, None, None, None); A.steps[13].camSrc = "fit"
s14.kw["slot"] = 3; s14.kw["hideMade"] = {str(_k): "앞 창고 부품(책 14번 그림에 없음)" for _k in range(1, 14)}   # 아래 _SLOT_SC·hideMade 표와 같은 값 — auto_hover 가 그보다 먼저 돌아 앞 창고 판(515프레임)이 띄움 장애물로 끼지 않게 미리 적는다(안 적으면 블록이 160mm 로 뜬다)
# ── 15 ── 교재 45쪽 15: 14번 조립(35프레임 + 3단블록 2개, 창고 3)을 13번 조립(315프레임 + DC모터, 창고 2)에 합친다. 책 15번은 13번 조립이 세워져 있다(315프레임 구멍면이 카메라 쪽 +Z, 줄1이 위, 칸1 = 왼쪽 끝 — hf 격자 15_P 에서 칸11·15 의 링 4개를 센 값, axes_fit 줄 −Y θ −0.45 φ 1.00).
#   13번 조립을 가로축(X)으로 +90° 세워(구멍면 +Y → +Z, 줄 +Z → −Y) 모터 십자 면이 카메라 쪽·케이블이 왼쪽(−X)이 되게 하고(책 15: 모터 위 회색 면에 돌기 2개 = 뒤쪽 −Z 면 p3·p4), 14번 조립은 그 앞(+Z)에서 가로축으로 180° 뒤집어(35프레임이 바깥 = 카메라 쪽, 블록 윗돌기 3개씩이 315프레임 쪽) 와서 끼운다.
#   링 4개 = 칸11·줄1 / 칸11·줄3 / 칸15·줄1 / 칸15·줄3, 블록 가운데 돌기는 링 없이 줄2 구멍 위(14번과 같은 방식). 블록 큰 구멍 면 −X 는 그대로 왼쪽, 끝 돌기 p1 은 뒤집으면 판 쪽 줄1 방향이라 세운 뒤 위(+Y)를 본다(책 오른쪽 블록 위 끝 기둥).
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 45쪽 15] 13번 조립(315프레임+DC모터)을 세우고, 14번 조립(35프레임+3단블록 2개)을 뒤집어 블록 윗돌기 3개씩을 315프레임 오른쪽 끝 칸11·칸15 구멍에 끼워요."
G15a = A.group("13번 판+모터(창고 2)", [q for q in A.parts if q.step.index == 13]); G15b = A.group("14번 판+블록(창고 3)", [q for q in A.parts if q.step.index == 14])
_Ra15 = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, 1.0, 0.0]])   # python tiltjoin.py R "0,1,0=0,0,1" "0,0,1=0,-1,0" (구멍면 +Y→+Z, 줄 +Z→−Y)
_Rb15 = _Ra15 @ np.array([[1.0, 0.0, 0.0], [0.0, -1.0, 0.0], [0.0, 0.0, -1.0]])   # 세운 뒤 다시 판 쪽에서 가로축 180° 뒤집기
_pva = G15a.center(); _pvb = G15b.center()
_sva = [(q.p.copy(), q.R.copy()) for q in G15a.parts]; _svb = [(q.p.copy(), q.R.copy()) for q in G15b.parts]
for _q in G15a.parts: _q.p = _Ra15 @ (_q.p - _pva) + _pva; _q.R = _Ra15 @ _q.R
for _q in G15b.parts: _q.p = _Rb15 @ (_q.p - _pvb) + _pvb; _q.R = _Rb15 @ _q.R
_sh15 = merge_shift(BKL14, "p7", P13, "h31")   # 왼쪽 블록 윗돌기 p7(뒤집으면 줄1 쪽) → 315프레임 칸11·줄1 구멍
for _q in G15b.parts: _q.p = _q.p + _sh15
_hosts15 = [q for q in A.parts if all(q is not x for x in G15b.parts)]
_mk15 = {}
for _q in G15b.parts:   # 책 링은 블록마다 바깥 돌기 2개(줄1·줄3)뿐 — 가운데 돌기(줄2) 안내점은 뺀다(14번과 같은 방식)
    _mk = join_marks(_q, _hosts15)
    if _mk: _mk15[id(_q)] = [m for m in _mk if abs(float(m[1]) - float(P13.p[1])) > 3.0]
for _q, (_p0, _R0) in zip(G15a.parts, _sva): _q.p, _q.R = _p0, _R0
for _q, (_p0, _R0) in zip(G15b.parts, _svb): _q.p, _q.R = _p0, _R0
s15.move_made(G15a, _Ra15, pivot=_pva, dir=[0, 1, 0], hover=0.01, group="13번 조립 세우기", noGuide=True)   # 책에서 제자리(화살표 없음) — 세워 놓은 자세
s15.move_made(G15b, _Rb15, pivot=_pvb, shift=tuple(float(v) for v in _sh15), dir=[0, 0, 1], group="14번 조립 뒤집어 합치기", marks=_mk15)   # 앞(+Z)에서 와서 13번 판에 끼운다
A.steps[14].cam = (-0.45, 1.0, False, None, None, None); A.steps[14].camSrc = "fit"
s15.kw["slot"] = 2; s15.kw["hideMade"] = {str(_k): "앞 창고 부품(책 15번 그림에 없음)" for _k in range(1, 13)}   # auto_hover 보다 먼저 적는다(13·14번과 같은 방식)
# ── 16 ── 교재 45쪽 16: 15번 조립(315프레임+DC모터+35프레임+블록 2개)은 제자리. 35프레임(5칸×3줄, 15번에서 뒤집어 카메라 쪽 바깥) 가운데 줄(줄2)의 칸4 구멍(h11 — 모터 쪽 끝에서 4번째, 책 링·cellmap 격자 P 4.17칸 1.92줄)에 축을 뒤쪽(−Z)에서 앞(+Z)으로 꿰고, 축 앞 끝에 빨간 캡(부시)을 끼운다.
#   책 16: 축은 뒤쪽 위(왼쪽 위 멀리)에서 비스듬히, 캡은 오른쪽 아래 앞에 떠 있고 둘 다 같은 초록 선 위(링 2개: 판 구멍 1·캡 1). 축은 앞쪽(캡 쪽) 끝이 캡 바깥 면과 맞는 자리까지 끼워진 모습을 제자리로 계산한다(G21: 축 위치는 끼워지는 부품이 정한다).
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 45쪽 16] 합친 15번 조립의 35프레임 가운데 줄 4번째 칸 구멍에 축을 뒤에서 앞으로 꿰고, 축 앞쪽 끝에 빨간 캡을 끼워요."
import violations as _vio, obb as _obb
R_AX16 = orient("축", {"돌기면 +y": "+Z"})   # 축 돌기 p1(모델 +y)이 +Z(앞, 카메라 쪽)를 향해 뒤(−Z)에서 구멍으로 들어간다
AX16 = s16.attach("축", R_AX16, {"p1": (P14, "h11")}, hostPose=True)   # 35프레임 칸4·줄2 (hostPose: 15번에서 뒤집어 옮긴 판)
_pp16, _PR16 = (np.array(_v, float) for _v in _vio._drawn_pose(A, P14, 16))
_front16 = _obb.span(_obb.corners(_pp16, _PR16, np.array(partlib.get("35프레임")["size"], float) / 2), np.array([0.0, 0.0, 1.0]))[1]   # 35프레임 앞면(카메라 쪽) Z
mv.slide_end(AX16, "+z", _front16 + float(partlib.get("부시")["size"][1]))   # 축 앞 끝 = 캡 바깥 면(캡 두께 = 부품 크기에서)
_pg16 = AX16.peg("p1"); AX16.extra["joinOrder"] = 1; AX16.extra["pegDepth"] = round(float(np.dot(np.array(_pg16["pos"], float) + np.array(_pg16["dir"], float) * _pg16["len"] / 2 - np.array(AX16.extra["marks"][0], float), np.array(_pg16["dir"], float))), 2)   # 축 앞 끝이 구멍 입구(안내점)에서 앞으로 나온 만큼 = 꼬리 보정(G12, 계산값)
CAP16 = mv.on_shaft(s16, "부시", AX16, "+z", against=P14, hostPose=True, joinOrder=2)   # 빨간 캡 = 부시: 좁은 쪽이 판을 향해 축 앞 끝에 끼운다(축보다 순서가 커야 한다, G12)
A.steps[15].cam = (-0.18, 1.05, False, None, None, None); A.steps[15].camSrc = "fit"
s16.kw["slot"] = 2; s16.kw["hideMade"] = {str(_k): "앞 창고 부품(책 16번 그림에 없음)" for _k in range(1, 13)}   # auto_hover 보다 먼저 적는다(15번과 같은 방식)
# ── 17 ── 교재 45쪽 17: 새 창고(창고 3)에 바퀴 2개(책에 두 벌이 함께 그려짐 — 복사하지 않고 둘 다 책 자리에 만든다). 바퀴 1개 = 스프라켓 1 + 캐터필러 14(기본 조립세트 sprocket_wheel: 둘레 톱니 사이사이에 돌기가 밖을 향해 빙 둘러 낀다). 화살표·링 없음, 합치기 아님.
#   책 17: 왼쪽 바퀴는 정면(스프라켓 육각 살 면이 카메라 쪽 +Z, 허브 관은 뒤쪽 −Z), 오른쪽 바퀴는 세로축(Y)으로 약 20° 돌려 오른쪽으로 비스듬히 보인다(왼쪽 가장자리에 캐터필러 층이 겹쳐 보임). 18번에서 바퀴 하나가 16번 축에 뒤(몸통) 쪽 허브 관부터 끼워지므로 스프라켓 중심 구멍 축은 바퀴 면에 수직이다.
s17 = SKEL[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 45쪽 17] 스프라켓에 캐터필러를 톱니 사이사이에 돌기가 밖을 향하게 빙 둘러(바퀴마다 14개, 모두 28개) 끼운 바퀴를 두 개 만들어요(오른쪽 바퀴는 비스듬히)."
def _wheel17(_c, _ang):
    _sp, _lk = s17.sprocket_wheel(_c); _cc = np.array(_c, float)
    _Rw = np.array([[np.cos(_ang), 0.0, np.sin(_ang)], [0.0, 1.0, 0.0], [-np.sin(_ang), 0.0, np.cos(_ang)]])   # 세로축(Y) 회전: 기본 세트는 허브 관이 +Z → 몸통이 −Z 쪽이라 180° 돌려 육각 살 면이 카메라 쪽(G6 방향 기본 규칙)
    for _q in [_sp] + _lk: _q.p = _Rw @ (_q.p - _cc) + _cc; _q.R = _Rw @ _q.R
    return _sp, _lk
SP17a, LK17a = _wheel17((0.0, 40.0, 0.0), np.pi)            # 왼쪽 바퀴: 정면
SP17b, LK17b = _wheel17((85.0, 40.0, 0.0), np.pi + 0.35)    # 오른쪽 바퀴: 약 20° 오른쪽으로 비스듬히
A.steps[16].cam = (0.0, 1.3, False, None, None, None); A.steps[16].camSrc = "eye"
s17.kw["slot"] = 3; s17.kw["hideMade"] = {str(_k): "앞 창고 부품(책 17번 그림에 없음)" for _k in range(1, 17)}   # auto_hover 보다 먼저 적는다(13·14번과 같은 방식)
# ── 18 ── 교재 45쪽 18: 책 "16 돌리기"(왼쪽 위 파란 곡선 화살표) — 16번 조립(315프레임+DC모터+35프레임·블록 2+축+빨간 캡)을 위아래축(Y)으로 180° 돌려 315프레임 바깥면(축 뒤 끝이 나온 쪽)이 카메라 쪽, 모터가 오른쪽(+X)·축 끝이 카메라 쪽 왼쪽 앞으로 나오게 놓는다(책: 판 오른쪽 위·모터 오른쪽 뒤·축 끝 왼쪽 앞).
#   그 축 끝(315프레임 뒤로 나온 부분)에 17번 바퀴 하나(창고 3, 허브 관이 몸통 쪽 −Z, 중심 구멍 축이 면에 수직)를 끼우고(허브 관 끝이 315프레임 구멍에 3.5 들어간다, G6) 바퀴 바깥쪽 축 끝에 빨간 캡(부시)을 끼운다. 책 초록 링 3개 = 315프레임 칸14·줄2 구멍(허브 관 끝) · 바퀴 중심 구멍 · 캡 구멍.
#   "13~18번 2개 만들기": 한 벌만 만들고 둘째 벌은 마지막 번호(18)에서 copy_to_slot 으로 창고 4 에 복사해 19번부터 보이게 한다.
s18 = SKEL[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 45쪽 18] 16번 조립을 위아래축으로 180° 돌려 축 뒤 끝이 카메라 쪽으로 나오게 하고, 그 축 끝에 바퀴(스프라켓+캐터필러 14개)를 끼운 뒤 바깥쪽 축 끝에 빨간 캡을 끼워요."
s18.kw["bookMark"] = {"type": "rotate", "label": "16 돌리기"}   # 책 18번 왼쪽 위 파란 곡선 화살표 "16 …리기"(돌리기)
G18 = A.group("13~16번 바퀴 몸통(창고 2)", [q for q in A.parts if q.step.index in (13, 14, 15, 16)]); G18w = A.group("17번 바퀴 하나(창고 3)", [SP17a] + LK17a)
_R18 = np.diag([-1.0, 1.0, -1.0])   # 위아래축 180°
_pv18 = G18.center()
_pf18, _PRf18 = (np.array(_v, float) for _v in _vio._drawn_pose(A, P13, 18))   # 315프레임(16번까지 화면 자세)
_pf18, _PRf18 = _R18 @ (_pf18 - _pv18) + _pv18, _R18 @ _PRf18                   # 돌린 뒤 315프레임
_out18 = _obb.span(_obb.corners(_pf18, _PRf18, np.array(partlib.get("315프레임")["size"], float) / 2), np.array([0.0, 0.0, 1.0]))[1]   # 315프레임 카메라 쪽 면 Z(축 뒤 끝이 나온 바깥면)
_ax18 = _R18 @ (np.array(_vio._drawn_pose(A, AX16, 18)[0], float) - _pv18) + _pv18   # 돌린 뒤 축 위치(축은 Z 방향이라 x·y 가 바퀴 중심 구멍 줄)
s18.move_made(G18, _R18, pivot=_pv18, dir=[0, 1, 0], hover=0.01, group="16번 조립 돌리기", noGuide=True)   # 책 파란 곡선 화살표(돌리기) — 앞 번호 부품 이동
_hub18 = float(partlib.get("스프라켓")["size"][1]) / 2 - 3.5   # 스프라켓 가운데에서 허브 관 끝까지(13.5) 중 판 구멍에 들어가는 3.5 를 뺀 거리(G6)
_tg18 = np.array([_ax18[0], _ax18[1], _out18 + _hub18]); _sh18w = _tg18 - np.array(SP17a.p, float)
s18.move_made(G18w, np.eye(3), pivot=G18w.center(), shift=tuple(float(v) for v in _sh18w), dir=[0, 0, 1], group="17번 바퀴 끼우기", marks={id(SP17a): [[float(_ax18[0]), float(_ax18[1]), float(_out18)]]})   # 앞(+Z)에서 와서 축 끝에 끼운다(안내점 = 315프레임 바깥면의 축 구멍 입구 — 스프라켓 구멍은 통과 구멍이라 join_marks 가 못 읽음)
for _i18, _dr in ((2, 0.0002), (7, -0.0002), (9, 0.0002), (14, -0.0002)):   # 뷰어 우회(규칙대기 참고): 화면은 자세 쿼터니언을 4~5자리로 반올림해 "회전이 바뀐 부품"을 가려내는데, 이 네 캐터필러는 반올림 때문에 같은 자세도 바뀐 것으로 읽혀 돌리기에 같이 돈다 — 자세를 0.0002° 비껴 적어 돌리지 않는 부품으로 읽히게 한다(눈에 안 보이는 차이)
    _e18 = s18.kw["moveMade"]["17:%d" % _i18]; _e18["r"] = [round(_e18["r"][0] + _dr, 4), _e18["r"][1], _e18["r"][2]]
CAP18 = mv.on_shaft(s18, "부시", AX16, "+z", against=SP17a, hostPose=True, joinOrder=2)   # 빨간 캡: 바퀴 바깥면에 닿게 축 끝에 끼운다(바퀴보다 순서가 커야 한다, G12)
_src18 = list(G18.parts) + [SP17a] + list(LK17a) + [CAP18]
_cp18 = s18.copy_to_slot(A.group("13~18번 둘째 벌 원본", _src18), 4, "13~18번 둘째 벌", until=19, shift=(0, 0, 100))   # "13~18번 2개 만들기" 둘째 벌 = 복사(창고 4, 19번부터 보임). 복사는 저장 자세(_base)를 읽으므로 돌린 뒤 자세로 맞춘다
for _c, _q in zip(_cp18.parts, _src18): _c.p = np.array(_q.p, float) + np.array([0.0, 0.0, 100.0]); _c.R = np.array(_q.R, float)
for _c, _q in zip(_cp18.parts, _src18):
    if (_q.extra or {}).get("loose"): _c.extra["loose"] = True   # 바퀴 기본 세트(스프라켓·캐터필러)는 DB 에 서로 끼우는 연결점이 없어 loose — 복사본도 같다
_lo18 = [y for (_st, _n, y, _w) in floor_check(A, tol=0.0) if _st == 18]   # 복사본은 화면 올림(lift)이 안 걸리므로 바닥 아래로 간 만큼 계산해 같이 올린다
if _lo18:
    for _c in _cp18.parts: _c.p = _c.p + np.array([0.0, float(np.ceil(-min(_lo18) - 1e-9)), 0.0])
A.steps[17].cam = (0.41, 1.15, False, None, None, None); A.steps[17].camSrc = "fit"
s18.kw["slot"] = 2; s18.kw["hideMade"] = {str(_k): "앞 창고 부품(책 18번 그림에 없음)" for _k in range(1, 13)}
# ── 19 ── 교재 45쪽 19: 13~18번 두 벌(첫째 벌 = 창고 2, 둘째 벌 = 18번에서 복사해 둔 창고 4)이 거울쌍으로 마주 서고(315프레임이 양옆 벽·바퀴가 바깥, 두 DC모터가 가운데에 맞닿음, 35프레임·3단블록이 벽 왼쪽 끝),
#   그 위에 713프레임(검은 큰 판, 구멍면 위·칸1 = 왼쪽 끝·줄1 = 먼 벽 쪽)이 위에서 내려와 윗돌기 6개를 받는다(초록 링 6개, 책 확대·hf 격자 19_P 로 센 값):
#   블록 끝 돌기 p1(윗돌기) 4개 = 칸1·칸5 × 줄1(먼 벽)·줄7(가까운 벽), 모터 윗돌기 2개 = 칸12 × 줄2(먼 벽 모터)·줄6(가까운 벽 모터). 모터 둘째 윗돌기(칸14)는 판 밖에 남는다(책 그림도 판 오른쪽 끝 밖에 돌기가 보임).
#   둘째 벌은 첫째 벌을 가로축(X) 180° 돌린 모습(위아래·앞뒤가 뒤집힌 같은 조립 — 블록·모터는 위아래 돌기가 같은 간격이라 윗돌기는 블록 p2·모터 p6). 자리는 판 구멍이 정한다: 첫째 벌 돌기 3개로 판을 놓고 그 구멍에 둘째 벌 돌기가 들어가는 만큼 옮긴다.
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 45쪽 19] 13~18번 조립 두 벌을 거울로 마주 세우고(바퀴가 바깥, 모터가 가운데), 그 위에 큰 검은 판(713프레임)을 덮어 블록 돌기 4개·모터 돌기 2개를 판 구멍에 끼워요."
import asmlib as _al
_setB19 = list(_cp18.parts); _pairB19 = lambda _q: _cp18.parts[_src18.index(_q)]   # 둘째 벌 부품 = 첫째 벌 부품의 복사본(순서 같다)
_blkA19 = sorted([_q for _q in G18.parts if _q.n == "3단블록"], key=lambda _q: float(_vio._drawn_pose(A, _q, 19)[0][0])); _blkB19 = [_pairB19(_q) for _q in _blkA19]   # 칸1 쪽(x 작은) → 칸5 쪽
R_PL19 = orient("713프레임", {"홀면 +y": "위"})
_g19 = lambda _c, _r: "홀면 -y 열%d·줄%d" % (_c, _r)
_Rx19 = np.diag([1.0, -1.0, -1.0])   # 가로축 180°
_axB19 = np.array(_vio._drawn_pose(A, _pairB19(AX16), 19)[0], float); _pvB19 = _cp18.center().copy(); _pvB19[1] = _axB19[1]   # 축 높이를 지나는 가로축 둘레(높이는 그대로)
_tmp19 = s19.recv("713프레임", R_PL19, {_g19(1, 7): (_blkA19[0], "p1"), _g19(5, 7): (_blkA19[1], "p1"), _g19(12, 6): (MO13, "p4")}, hostPose=True)   # 첫째 벌 돌기 3개로 판 자리를 먼저 구한다(둘째 벌 자리 계산용, 아래서 지우고 6개로 다시 놓는다)
_svB19 = [(_q.p.copy(), _q.R.copy()) for _q in _setB19]
for _q in _setB19: _q.p = _Rx19 @ (_q.p - _pvB19) + _pvB19; _q.R = _Rx19 @ _q.R
_shB19 = merge_shift(_blkB19[0], "p2", _tmp19, _al._item(_tmp19, _g19(1, 1), "홀")[0])   # 먼 벽 칸1 블록 윗돌기(p2) → 판 칸1·줄1 구멍
for _q, (_p0, _R0) in zip(_setB19, _svB19): _q.p, _q.R = _p0, _R0
s19.parts.remove(_tmp19); A.parts.remove(_tmp19)
s19.move_made(_cp18, _Rx19, pivot=_pvB19, shift=tuple(float(_v) for _v in _shB19), dir=[0, 1, 0], hover=0.01, group="13~18번 둘째 벌", noGuide=True)   # 책에서 제자리(화살표 없음) — 첫째 벌을 가로축으로 돌려 마주 보게 놓은 자세
PL19 = s19.recv("713프레임", R_PL19, {_g19(1, 7): (_blkA19[0], "p1"), _g19(5, 7): (_blkA19[1], "p1"), _g19(12, 6): (MO13, "p4"),
                                      _g19(1, 1): (_blkB19[0], "p2"), _g19(5, 1): (_blkB19[1], "p2"), _g19(12, 2): (_pairB19(MO13), "p6")}, hostPose=True)
A.steps[18].cam = (-0.71, 0.94, False, None, None, None); A.steps[18].camSrc = "fit"
s19.kw["slot"] = 2; s19.kw["hideMade"] = {str(_k): "앞 창고 부품(책 19번 그림에 없음)" for _k in range(1, 13)}   # auto_hover 보다 먼저 적는다(18번과 같은 방식)
# ── 20 ── 교재 45쪽 20: 19번에서 덮은 큰 판(713프레임) 오른쪽 끝에서 판 밖으로 남은 모터 윗돌기 2개(두 모터의 p3·p5, 칸14 쪽 — 19번 마지막 줄에 "판 밖에 남는다"고 적은 그것)에 27프레임(2줄×7칸, 긴 쪽이 두 모터를 잇는 Z 방향)을 위에서 내린다(초록 링 2개 = 판 칸2·칸6 의 줄1 구멍, 피치 40 = 4칸 간격, 책 확대·hf 격자 20_U 로 센 값). 나머지는 제자리.
#   27프레임 구멍 h(2k-1)=칸k 줄1(로컬 z -5), h(2k)=줄2. 판을 긴 쪽 Z 가 되게 세로축 90° 돌리면(Ry90) 줄1 이 −X 쪽(큰 판 쪽) 줄이 된다 — 책에서 링이 큰 판에 가까운 줄(hf 20_U 의 줄1)에 있다.
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 45쪽 20] 큰 판 오른쪽 끝 밖으로 나온 두 DC모터의 윗돌기 2개에 구멍 뚫린 작은 판(27프레임)을 위에서 끼워요."
R_SM20 = Ry(90) @ orient("27프레임", {"홀면 +y": "위"})   # 홀면 위(19번 큰 판과 같은 면), 긴 쪽을 X→Z 로 90°
SM20 = s20.recv("27프레임", R_SM20, {"h3": (MO13, "p3"), "h11": (_pairB19(MO13), "p5")}, hostPose=True)
A.steps[19].cam = (-0.41, 0.65, False, None, None, None); A.steps[19].camSrc = "fit"
s20.kw["slot"] = 2; s20.kw["hideMade"] = {str(_k): "앞 창고 부품(책 20번 그림에 없음)" for _k in range(1, 13)}   # auto_hover 보다 먼저 적는다(19번과 같은 방식)
# ── 21 ── 교재 46쪽 21: 책 "20 뒤집기"(오른쪽 위 분홍 곡선 화살표) + "12 + 20"(왼쪽 아래) — 20번 조립(13~20번: 바퀴 2개·모터 2개·큰 판·작은 판)을 수평축(Z)으로 180° 뒤집어 큰 판이 아래·모터·블록 돌기가 위를 보게 하고,
#   12번 조립(1~12번: 서보가 선 검은 판 + 벽)이 위에서 내려와 판 구멍이 뒤집힌 조립의 위 돌기 6개를 받는다(초록 링 6개 — 블록 끝 돌기 4개 = 먼·가까운 벽 블록 2개씩, 모터 돌기 2개). 작은 판(20번)은 뒤집히면 모터 아래쪽 면에 매달려 책 그림에 안 보인다.
#   12번 조립은 돌리지 않고 내려오기만 한다 — 판 칸13·칸9(블록)·칸2(모터)가 돌기 위에 온다 — 구멍 자리는 돌기 위치와 판 구멍을 숫자로 맞춰 정한다.
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 46쪽 21] 20번 조립을 뒤집고, 12번 조립(서보가 선 판+벽)을 위에서 내려 판 구멍 6개에 뒤집힌 조립의 위 돌기(블록 4·모터 2)를 끼워요."
s21.kw["bookMark"] = {"type": "flip", "label": "20 뒤집기"}   # 책 21번 오른쪽 위 분홍 곡선 화살표 "20 …집기"(뒤집기)
G21lo = A.group("13~20번 조립(창고 2)", [q for q in A.parts if 13 <= q.step.index <= 20 and all(q is not x for x in [SP17b] + list(LK17b))])
G21up = A.group("1~12번 조립(창고 1)", [q for q in A.parts if q.step.index <= 12])
_Rf21 = np.diag([-1.0, -1.0, 1.0])   # 수평축(Z) 180° — 큰 판이 아래로, 모터·블록 돌기가 위로(책에서 도는 것은 20번 조립 하나뿐, 12번 조립은 돌지 않고 내려오기만 한다)
_pvL21 = G21lo.center(); _pvU21 = G21up.center()
_svL21 = [(q.p.copy(), q.R.copy()) for q in G21lo.parts]; _svU21 = [(q.p.copy(), q.R.copy()) for q in G21up.parts]
for _q in G21lo.parts: _q.p = _Rf21 @ (_q.p - _pvL21) + _pvL21; _q.R = _Rf21 @ _q.R
_blk21 = [q for q in G21lo.parts if q.name == "3단블록 4번"][0]   # 먼 쪽 벽 칸1 쪽 블록(뒤집으면 윗돌기 p2)
_hs21 = sorted(PL5.conn["holes"], key=lambda h: (-round(float(PL5.world("hole", h)["pos"][0]), 1), -round(float(PL5.world("hole", h)["pos"][2]), 1)))[0]   # 위아래축 180° 뒤 x 가 가장 작은 끝 열·가장 작은 z 줄의 구멍 = 판 칸13(끝)
_sh21 = -merge_shift(_blk21, "p2", PL5, _hs21["id"])   # 판이 블록 윗돌기 쪽으로 내려오는 이동(= 돌기를 구멍으로 옮기는 이동의 반대)
_mk21 = {}
for _q, (_p0, _R0) in zip(G21up.parts, _svU21): _q.p = _q.p + _sh21
_hosts21 = list(G21lo.parts)
for _q in G21up.parts:
    _mk = join_marks(_q, _hosts21)
    if _mk: _mk21[id(_q)] = _mk
for _q, (_p0, _R0) in zip(G21lo.parts, _svL21): _q.p, _q.R = _p0, _R0
for _q, (_p0, _R0) in zip(G21up.parts, _svU21): _q.p, _q.R = _p0, _R0
s21.move_made(G21lo, _Rf21, pivot=_pvL21, dir=[0, 1, 0], hover=0.01, group="20번 조립 뒤집기", noGuide=True)   # 책 분홍 곡선 화살표(뒤집기) — 앞 번호 부품 이동
s21.move_made(G21up, np.eye(3), pivot=_pvU21, shift=tuple(float(_v) for _v in _sh21), dir=[0, 1, 0], group="12번 조립 합치기", marks=_mk21, recv=[PL5])   # 12번 조립이 위에서 내려와 뒤집힌 조립의 돌기를 판 구멍에 받는다
A.steps[20].cam = (-2.74, 0.83, False, None, None, None); A.steps[20].camSrc = "fit"
s21.kw["slot"] = 1; s21.kw["hideMade"] = {"17:%d" % s17.parts.index(_q): "17번 둘째 바퀴(둘째 벌 복사본에 바퀴가 이미 들어 있어 17번에서 따로 만든 이 바퀴는 쓰지 않는다)" for _q in [SP17b] + list(LK17b)}
# ── 22 ── 교재 46쪽 22: 21번 조립은 제자리(책 문구·돌리기 없음). 오른쪽 위에서 27프레임(2줄×7칸) 작은 판이 내려와, 모터 두 개의 위로 드러난 돌기(DC모터 1번 p5·2번 p3, 20번 작은 판이 끼었던 반대쪽 돌기, 칸2·칸6 피치 40)에 끼운다(초록 링 2개 = 판 위쪽 구멍 줄2 칸2·칸6, hf 22_U 2.1·6.1).
#   20번과 같은 판·같은 방향(Ry90, 구멍면 위): 칸이 −Z 쪽으로 늘고 줄2 가 +X(몸 쪽) 줄이다 — 돌기 x=-93.5 가 판의 몸 쪽 줄(줄2), 바깥 줄1 은 모터 끝 밖으로 한 칸 내민다(책: 판이 오른쪽 끝 밖으로 걸침).
s22 = SKEL[21]; s22.kw.pop("noPart", None)
s22.note = "[교재 46쪽 22] 21번 조립은 그대로 두고, 구멍 뚫린 작은 판(27프레임)을 위에서 내려 두 DC모터 위로 드러난 돌기 2개에 끼워요."
R_SM22 = Ry(90) @ orient("27프레임", {"홀면 +y": "위"})
SM22 = s22.recv("27프레임", R_SM22, {"h4": (MO13, "p5"), "h12": (_pairB19(MO13), "p3")}, hostPose=True)
A.steps[21].cam = (-2.78, 0.76, False, None, None, None); A.steps[21].camSrc = "fit"
# ── 23 ── 교재 46쪽 23: 22번 조립은 제자리(책 문구·돌리기·뒤집기 없음). 오른쪽 위에서 메인보드(90×42.2×67)가 위로 떠서 내려와, 아래 돌기 p1·p2(로컬 z ±10, 간격 20)를 큰 판(713프레임)의 가운데 줄(줄4) 칸11·칸13 구멍(x −63.5·−83.5, 초록 링 2개, 간격 2칸)에 끼운다.
#   방향(책 23·24번): 윗면(노란 버튼·헤더)이 위, 버튼 4개(로컬 +z 가장자리 쪽 줄 3개 + 로컬 x 끝 한 개)가 있는 가장자리(+z)가 바깥(오른쪽 끝 = 월드 −X), 버튼 줄은 로컬 +x → 월드 +Z. 돌기면 −y → 아래, 축 +z → −X.
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 46쪽 23] 22번 조립은 그대로 두고, 메인보드를 위에서 내려 돌기 2개를 큰 판 구멍 2개에 끼워요."
R_MB23 = orient("메인보드", {"돌기면 -y": "아래", "축 +z": "-X"})
_h23 = lambda _k, _r: "h%d" % (13 * (_r - 1) + _k)   # 713프레임 구멍 id: 칸k(x = 36.5-10(k-1))·줄r(z = 0.6-10(r-1)), 21번 자세
MB23 = s23.attach("메인보드", R_MB23, {"p1": (PL5, _h23(11, 4)), "p2": (PL5, _h23(13, 4))}, hostPose=True)
A.steps[22].cam = (-3.00, 0.61, False, None, None, None); A.steps[22].camSrc = "fit"
# ── 24 ── 교재 46쪽 24: 새 부품·화살표·링 없음. '※ 서보 모터를 OUT3에 연결한 다음 전원을 켠다.' 안내 번호 — 23번 조립(메인보드가 큰 판 줄4 칸11·13 에 끼움)이 제자리이고 책 시점만 앞쪽 대각선으로 바뀐다(서보 흰 케이블 고리는 책 안내 그림, 모델에 없음).
s24 = SKEL[23]; s24.kw["madeNoPart"] = True   # 새 부품 없는 안내 번호(noPart 는 지우지 않는다)
s24.note = "[교재 46쪽 24] 23번 조립 그대로 — 서보 모터를 OUT3에 연결한 다음 전원을 켜요."
A.steps[23].cam = (-2.45, 1.00, False, None, None, None); A.steps[23].camSrc = "eye"   # 책 24번: 앞쪽 대각선(−X·−Z 사이) — 격자·점이 없어 화면 비교로 정한 눈 카메라
# ── 25 ── 교재 46쪽 25: 24번 조립은 제자리(뒤집기·돌리기 없음). 둥근서보혼이 서보 출력축(금색 축, 서보모터 p1, 위를 봄) 위에서 내려와 가운데 육각 구멍(hex)에 끼운다(초록 링 2개 = 혼 가운데 윗면·서보 축 끝, 화살표 1개). 말풍선 '홀의 위치가 12시, 3시, 6시, 9시 방향' = 혼 구멍 h1~h4 가 ±X·±Z 십자(대각선 아님) — 부품 기본 자세가 그렇다. hex 구멍의 입구(DB 기본 +y 쪽 면)가 아래를 봐 서보 축 위로 덮는다.
s25 = SKEL[24]; s25.kw.pop("noPart", None)
s25.note = "[교재 46쪽 25] 24번 조립은 그대로 두고, 둥근서보혼을 서보모터 출력축 위에서 내려 가운데 육각 구멍을 축에 끼워요. 홀 4개가 12·3·6·9시 방향에 오게 해요."
R_HN25 = orient("둥근서보혼", {"홀면 +y": "아래"})
HN25 = s25.recv("둥근서보혼", R_HN25, {"hex": (SV5, "p1")}, hostPose=True)
A.steps[24].cam = (-1.57, 0.35, False, None, None, None); A.steps[24].camSrc = "eye"   # 책 25번: 거의 위에서 보고 긴 흰 바가 위(+X), 메인보드가 아래(−X) — 격자·점이 없어 화면 비교로 정한 눈 카메라
# ── 26 ── 교재 46쪽 26: 25번 조립은 제자리(뒤집기·돌리기·합치기 없음, 말풍선 '육각 큰 기어'·'12볼트'). 리벳 2개가 둥근서보혼의 마주 보는 구멍 2개(월드 ±X, 25번 12·6시)에 꽂혀 있고(초록 링 = 리벳 윗돌기), 육각큰기어가 그 위에서 내려와 기어 구멍 2개로 리벳 윗돌기를 받는다(초록 링 2·화살표 2). 12볼트는 기어 가운데 육각 구멍을 지나 혼 가운데 육각 구멍·서보 출력축에 위에서 박힌다(노란 링 1·화살표 1).
#   순서(사람 손): 혼 위 리벳 → 육각큰기어 → 12볼트. 기어 구멍은 관통이라 리벳 윗돌기를 아래 면(홀면 -y)으로 받는다.
s26 = SKEL[25]; s26.kw.pop("noPart", None)
s26.note = "[교재 46쪽 26] 25번 조립은 그대로 두고, 혼의 마주 보는 구멍 2개에 리벳을 꽂고 육각큰기어를 위에서 얹은 뒤 12볼트로 가운데를 박아요."
R_GR26 = orient("육각큰기어", {"홀면 +y": "위"})   # 관통 구멍 — 리벳 윗돌기는 아래 면(홀면 -y)으로 들어온다
RV26 = mv.rivets(s26, HN25, ["h1", "h3"], hostPose=True)
GR26 = mv.plate_on_rivets(s26, "육각큰기어", R_GR26, RV26, ["h5", "h1"], face="-y", faceFromHole=True)
BT26 = s26.attach("12볼트", np.eye(3), {"p1": (GR26, "h3")}, joinOrder=3)
_w26 = BT26.peg("p1"); BT26.extra["pegDepth"] = round(float(np.array(BT26.extra["dir"], float) @ (np.array(BT26.extra["marks"][0], float) - _w26["pos"])) + _w26["len"] / 2, 3)   # 12볼트는 기어+혼을 꿰는 긴 돌기 — 화살표 꼬리가 떠 있는 나사 끝에 오도록 안내점·돌기 길이에서 계산(손 숫자 아님, 5_부품사전 258줄 ⑤)   # 기어 가운데 육각 구멍 h3 에 위에서 — 머리는 구멍에 묻히고 나사는 혼 hex·서보 축으로 들어간다(서보 s1 에 직접 걸면 머리가 8.8mm 더 묻혀 기어 밖 안내 꼬리가 어긋난다)
A.steps[25].cam = (-2.45, 1.00, False, None, None, None); A.steps[25].camSrc = "eye"   # 책 26번: 앞쪽 대각선 위(왼쪽 흰 바·오른쪽 메인보드) — 격자·점이 없어 화면 비교로 정한 눈 카메라(24번과 같은 구도에서 시작)
# ── 27 ── 교재 46쪽 27: 26번 조립은 제자리(뒤집기·돌리기 없음). 카메라 쪽(−Z) 옆벽 315프레임 2번의 가운데 줄 구멍에 축을 밖(−Z)에서 안으로 꽂고, 그 축에 큰기어(주황 30니)를 가운데 구멍으로 끼워 벽에 붙인다(링 2: 벽 구멍 1·기어 가운데 1, 초록 선 하나). 사람 손 순서 = 축 → 기어.
#   책 27: 바퀴(왼쪽, 빨간 캡)와 메인보드(오른쪽) 사이 벽 가운데 줄. 구멍은 `pegprobe 후보 27` 로 비어 드러난 315프레임 2번 줄2 칸(h17·h20·h23·h26·h29; h29 는 바퀴 캐터필러와 기어가 겹쳐 h26) 중 책 27·28 에서 센 칸으로 정한다.
s27 = SKEL[26]; s27.kw.pop("noPart", None)
s27.note = "[교재 46쪽 27] 26번 조립은 그대로 두고, 카메라 쪽 옆벽(3줄 프레임) 가운데 줄 구멍에 축을 꽂고 주황 큰기어를 그 축에 끼워요."
P18b = next(_q for _q in A.parts if _q.n == "315프레임" and _q is not P13)   # 18번에서 복사한 둘째 벌 315프레임(카메라 쪽 −Z 벽)
R_AX27 = orient("축", {"돌기면 +y": "+Z"})   # 축 돌기 p1 이 +Z(몸 안쪽)를 향해 벽 밖(−Z)에서 구멍으로 들어간다
MOT27 = next(_q for _q in A.parts if _q.n == "DC모터" and _q.step.index == 18)   # 18번에서 복사한 둘째 벌 DC모터(카메라 쪽 벽 안쪽, 출력 십자 소켓 cross 가 벽 구멍 h11 과 같은 선)
AX27 = s27.attach("축", R_AX27, {"p1": (MOT27, "cross")}, hostPose=True, joinOrder=2)   # 책 27번: 기어가 벽 가까이, 축이 맨 바깥에서 기어 가운데를 지나 벽 구멍으로 — 기어가 먼저(joinOrder 1)
_ax2 = _cp18.parts[_src18.index(AX16)]   # 18번에서 복사한 둘째 축(이 벽의 바퀴 축) — 같은 만큼 벽 밖으로 나온다
_pa27, _Ra27 = (np.array(_v, float) for _v in _vio._drawn_pose(A, _ax2, 27))
mv.slide_end(AX27, "-z", -_obb.span(_obb.corners(_pa27, _Ra27, np.array(partlib.get("축")["size"], float) / 2), np.array([0.0, 0.0, 1.0]))[0])   # 축 밖 끝 = 둘째 축 밖 끝(−Z 끝 Z 좌표)
_pg27 = AX27.peg("p1"); AX27.extra["pegDepth"] = round(float(np.dot(np.array(_pg27["pos"], float) + np.array(_pg27["dir"], float) * _pg27["len"] / 2 - np.array(AX27.extra["marks"][0], float), np.array(_pg27["dir"], float))), 2)   # 축 밖 끝이 구멍 입구(안내점)에서 밖으로 나온 만큼 = 꼬리 보정(16번과 같은 계산값)
R_GR27 = orient("큰기어", {"홀면 -y": "+Z"})
GR27 = mv.on_shaft(s27, "큰기어", AX27, "-z", R=R_GR27, against=P18b, hole="h3", hostPose=True, joinOrder=1)
A.steps[26].cam = (-2.45, 1.00, False, None, None, None); A.steps[26].camSrc = "eye"   # 책 27번: 격자·점이 없어 눈 카메라(26번과 같은 구도에서 시작)
# ── 28 ── 교재 47쪽 28: 27번 조립은 제자리(뒤집기·합치기 없음). 카메라 쪽(−Z) 벽을 지나 큰기어에 꽂힌 축 바깥 끝에 큰 바퀴(중간바퀴, 허브 쪽이 벽을 향함)를 끼우고, 바퀴 바깥쪽 축 끝에 빨간 캡(부시)을 끼운다(초록 링 2: 바퀴 가운데 구멍 1·캡 1, 같은 선 위). 사람 손 순서 = 바퀴 → 캡.
s28 = SKEL[27]; s28.kw.pop("noPart", None)
s28.note = "[교재 47쪽 28] 27번 조립은 그대로 두고, 벽 바깥으로 나온 축 끝에 큰 바퀴를 끼운 뒤 바퀴 바깥쪽 축 끝에 빨간 캡을 끼워요."
R_WH28 = orient("중간바퀴", {"홀면 -y": "+Z"})   # 허브가 나온 -y 면이 벽(+Z) 쪽
WH28 = mv.on_shaft(s28, "중간바퀴", AX27, "-z", R=R_WH28, against=GR27, hostPose=True, joinOrder=1)   # 타이어는 큰기어 바깥 면에 닿는다(책 00·28·31번)
CAP28 = mv.on_shaft(s28, "부시", AX27, "-z", against=(WH28, "h1", "recess"), hostPose=True, joinOrder=2)   # 빨간 캡: 타이어 허브 오목 바닥에 앉힌다(책 28·00번)(바퀴보다 순서가 커야 한다, G12)
A.steps[27].cam = (-2.45, 1.00, False, None, None, None); A.steps[27].camSrc = "eye"   # 책 28번: 격자·점이 없어 눈 카메라(27번과 같은 구도에서 시작)
# ── 29 ── 교재 47쪽 29: 28번 조립은 제자리(뒤집기·합치기 없음). 27번의 거울 — 반대쪽(+Z, 18번 첫째 벌) 벽 315프레임(P13) 바깥면 앞에 큰기어(주황 30니)가 떠 있고, 축이 기어 가운데를 지나 벽 가운데 줄·모터 끝에서 4번째 구멍(h11 = 모터 출력 십자 소켓 cross 와 같은 선, 책 29 확대에서 세어 4번째·가운데 줄)을 통과해 안쪽 DC모터(MO13)의 십자 소켓에 꽂힌다(링 2: 벽 구멍 1·기어 가운데 1, 초록 선 하나). 사람 손 순서 = 기어 → 축.
s29 = SKEL[28]; s29.kw.pop("noPart", None)
s29.note = "[교재 47쪽 29] 28번 조립은 그대로 두고, 반대쪽 옆벽(3줄 프레임) 가운데 줄 구멍에 축을 꽂고 주황 큰기어를 그 축에 끼워요."
R_AX29 = orient("축", {"돌기면 +y": "-Z"})   # 축 돌기 p1 이 −Z(몸 안쪽)를 향해 벽 밖(+Z)에서 구멍으로 들어간다(27번의 거울)
AX29 = s29.attach("축", R_AX29, {"p1": (MO13, "cross")}, hostPose=True, joinOrder=2)   # 모터 십자 소켓 — 27번 AX27 과 같은 방식
_pa29, _Ra29 = (np.array(_v, float) for _v in _vio._drawn_pose(A, AX16, 29))   # 16번 첫째 벌 축(이 벽의 바퀴 축) — 같은 만큼 벽 밖으로 나온다
mv.slide_end(AX29, "+z", _obb.span(_obb.corners(_pa29, _Ra29, np.array(partlib.get("축")["size"], float) / 2), np.array([0.0, 0.0, 1.0]))[1])   # 축 밖 끝 = 첫째 축 밖 끝(+Z 끝 Z 좌표)
_pg29 = AX29.peg("p1"); AX29.extra["pegDepth"] = round(float(np.dot(np.array(_pg29["pos"], float) + np.array(_pg29["dir"], float) * _pg29["len"] / 2 - np.array(AX29.extra["marks"][0], float), np.array(_pg29["dir"], float))), 2)   # 27번과 같은 꼬리 보정 계산
R_GR29 = orient("큰기어", {"홀면 -y": "-Z"})
GR29 = mv.on_shaft(s29, "큰기어", AX29, "+z", R=R_GR29, against=P13, hole="h3", hostPose=True, joinOrder=1)
A.steps[28].cam = (-0.69, 1.00, False, None, None, None); A.steps[28].camSrc = "eye"   # 책 29번: 반대쪽(+Z) 벽 바깥에서 보고 모터가 왼쪽 — 27번 눈 카메라의 거울
# ── 30 ── 교재 47쪽 30: 29번 조립은 제자리(뒤집기·합치기 없음). 28번의 거울 — 반대쪽(+Z) 벽을 지나 큰기어에 꽂힌 축 바깥 끝에 큰 바퀴(중간바퀴, 허브 쪽이 벽을 향함)를 끼우고, 바퀴 바깥쪽 축 끝에 빨간 캡(부시)을 끼운다(초록 링 2: 바퀴 가운데 구멍 1·캡 1, 같은 선 위). 사람 손 순서 = 바퀴 → 캡.
s30 = SKEL[29]; s30.kw.pop("noPart", None)
s30.note = "[교재 47쪽 30] 29번 조립은 그대로 두고, 반대쪽 벽 바깥으로 나온 축 끝에 큰 바퀴를 끼운 뒤 바퀴 바깥쪽 축 끝에 빨간 캡을 끼워요."
R_WH30 = orient("중간바퀴", {"홀면 -y": "-Z"})   # 28번의 거울: 허브가 나온 -y 면이 벽(-Z) 쪽
WH30 = mv.on_shaft(s30, "중간바퀴", AX29, "+z", R=R_WH30, against=GR29, hostPose=True, joinOrder=1)   # 타이어는 큰기어 바깥 면에 닿는다(책 30번)
CAP30 = mv.on_shaft(s30, "부시", AX29, "+z", against=(WH30, "h1", "recess"), hostPose=True, joinOrder=2)   # 빨간 캡: 타이어 허브 오목 바닥에 앉힌다(28번과 같은 방식)
A.steps[29].cam = (-0.69, 1.00, False, None, None, None); A.steps[29].camSrc = "eye"   # 책 30번: 29번 눈 카메라와 같은 구도(+Z 벽 바깥에서, 모터가 왼쪽)
# ── 31 ── 교재 47쪽 31: 새 부품 없음 — 03 USED "없음(메인보드에 DC모터 연결 안내)". 책은 완성 차를 모터 쪽(−X)에서 위 앞 대각선으로 본 그림 + 흰 케이블 2가닥(각 DC모터 윗면 단자 → 메인보드 옆 포트)만 더 그렸다(글귀 "※ 메인보드 왼쪽 / 오른쪽에 DC모터 연결"). 케이블은 부품 DB 에도 다른 조립도에도 3D 모델이 없다 → 모델 없이 안내만(안내 번호 방식, 05_조립 5-8)
s31 = SKEL[30]; s31.kw["madeNoPart"] = True   # 새 부품 없는 안내 번호(noPart 는 지우지 않는다)
s31.note = "[교재 47쪽 31] 30번 조립 그대로 — 메인보드 왼쪽·오른쪽에 DC모터를 케이블로 연결해요."
A.steps[30].cam = (-1.10, 0.95, False, None, None, None); A.steps[30].camSrc = "eye"   # ⚠ 카메라: 판 격자·화살표가 없어 axes_fit 불가 — 책 31번(모터 쪽 −X 에서 위 앞 대각선, 오른쪽 앞에 30번 빨간 캡 바퀴)과 뷰어 비교로 정한 눈 카메라
import moves as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import hovercheck as _hc18
# 책 18번: 바퀴·캡은 16번 조립에서 멀리 떠 있고(돌리기에 묶이지 않음), 조립이 먼저 돌아간 뒤 끼워진다 — 띄움 = 조립이 도는 반지름 + 바퀴 반지름 + 최소 간격만큼 돌리는 중심에서 떨어진 자리(계산값)
_rad18 = max(float(np.hypot(_c[0] - _pv18[0], _c[2] - _pv18[2])) for _q in G18.parts for _c in _obb.corners(*(np.array(_v, float) for _v in _vio._drawn_pose(A, _q, 18)), np.array(partlib.get(_q.n)["size"], float) / 2))   # 돌리는 묶음의 가장 먼 모서리(돌리는 중심 기준, 가로 평면)
_wr18 = float(partlib.get("스프라켓")["size"][0]) / 2 + float(partlib.get("캐터필러")["size"][1])   # 바퀴 반지름(스프라켓 반지름 + 캐터필러 높이)
_dx18 = float(_tg18[0] - _pv18[0]); _zc18 = float(np.sqrt(max((_rad18 + _wr18 + float(_hc18.MIN_GAP)) ** 2 - _dx18 ** 2, 0.0)))   # 바퀴 가운데가 돌리는 원 밖에 있으려면 필요한 z(돌리는 중심 기준)
_hw18 = max(float(_hc18.HOVER), _zc18 + float(_pv18[2]) - float(_tg18[2]))
for _e in s18.kw["moveMade"].values():
    if _e.get("moveGroup") == "17번 바퀴 끼우기": _e["hover"] = round(_hw18, 2)
CAP18.extra["hover"] = round(_hw18 + float(_hc18.MIN_GAP), 2)   # 바퀴가 먼저 끼우므로 캡은 그보다 최소 간격만큼 바깥(G12 순서)
import asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.meta["lift"][str(len(A.steps) + 1)] = A.meta["lift"].get(str(len(A.steps)), 0.0)   # 완성 칸은 마지막 번호와 같게 띄운다(큐보는 asmlib 가 완성 lift 를 안 만든다, 감독.md 완성 마무리 2)
A.meta["finalSlot"] = 0   # 완성 칸 슬롯(감독.md 완성 마무리 2). 케이블 2가닥은 3D 모델이 DB 에 없어 생략(31번 판단과정 ⚠) — 완성 칸에도 없다
import stepchecks; stepchecks.apply(A, "armoredcar")

# 03 부품 정리(1차) — 번호별 사용 부품. 13~18번은 2개 만들기라 2배로 적었다(첫 번호에 표시, 나머지는 2벌).
# 추정: 17번(스프라켓·캐터필러 개수는 LIST 합계로 맞춤), 26번 리벳 2(번호 위 (n) 아이콘이 잘려 LIST 남은 2개를 26번에 배정)
# 리모컨·고무밴드는 1~31번 그림에 나오지 않는다(48~50쪽 안내 부분) — LIST 와 합계 불일치로 보고
USED = {1: "515프레임 1, 2열브라켓 1, 리벳 3, 8볼트 1, 너트 1", 2: "17프레임 1, 리벳 2", 3: "3단블록 2", 4: "2단블록 2",
        5: "713프레임 1, 서보모터 1, 서보고정볼트 1", 6: "8볼트 1, 너트 1",
        7: "515프레임 1, 2열브라켓 1, 리벳 3, 8볼트 1, 너트 1", 8: "17프레임 1, 리벳 2", 9: "없음(합치는 단계)", 10: "8볼트 1, 너트 1",
        11: "115프레임 1, 리벳 2", 12: "115프레임 1, 리벳 2",
        13: "315프레임 2, DC모터 2 (13~18번 2개 만들기)", 14: "35프레임 2, 3단블록 4 (2벌)", 15: "없음(합치는 단계)",
        16: "축 2, 부시 2 (2벌)", 17: "스프라켓 2, 캐터필러 28 (2벌)", 18: "부시 2 (2벌)",
        19: "713프레임 1", 20: "27프레임 1", 21: "없음(합치는 단계)", 22: "27프레임 1", 23: "메인보드 1",
        24: "없음(서보모터 OUT3 연결·전원 켜기 안내)", 25: "둥근서보혼 1", 26: "육각큰기어 1, 12볼트 1, 리벳 2",
        27: "큰기어 1, 축 1", 28: "중간바퀴 1, 부시 1", 29: "큰기어 1, 축 1", 30: "중간바퀴 1, 부시 1",
        31: "없음(메인보드에 DC모터 연결 안내)"}
for _i, _u in USED.items():
    _pp = A.steps[_i - 1].note.split("\n▣ 사용 부품:")
    _tail = ("\n" + _pp[1].split("\n", 1)[1]) if len(_pp) > 1 and "\n" in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + "\n▣ 사용 부품: " + _u + _tail

# ── 04 창고 정리(1차) — 책 그림 refs/armoredcar/01~31.jpg 를 번호 순서로 본 판단. 번호표가 없어 그림 모양으로만 판단(추정은 번호로 적는다).
#   그룹 1 = 1~2번 판(몸, 창고 1: 검정 713 판 + 17프레임 + 브라켓).  3번 블록 조립(그룹 2, 창고 2) → 4번에 그룹 1 에 합침.  5번 서보 판(그룹 3, 창고 2) → 6번에 합침.
#   7~8번 판(그룹 4, 창고 2) → 9번에 합침(책 9번에 6번 조립 + 7~8번 판이 같이 그려짐).  10~12번 창고 1.
#   13~16번 바퀴 몸통(그룹 5, 창고 2) · 14번 판+블록(그룹 6, 창고 3 → 15번에 창고 2 로 합침) · 17번 바퀴(그룹 7, 창고 3 → 18번에 창고 2 로 합침) · 19~20번 창고 2.  21번 "12 + 20" 합침 → 창고 1, 22~31번 창고 1.
#   "13~18번 2개 만들기": 한 벌(13~18번)만 만들고 둘째 벌은 18번에서 copy_to_slot(…, 창고 4, until=19) 으로 보관한다 — 부품이 생기는 번호 작업 때(17번 그림에는 바퀴 둘이 같이 있으나 18번은 바퀴 하나만 몸통에 끼운다).
_SLOT_SC = {1: 1, 2: 1, 3: 2, 4: 1, 5: 2, 6: 1, 7: 2, 8: 2, 9: 1, 10: 1, 11: 1, 12: 1, 13: 2, 14: 3, 15: 2, 16: 2, 17: 3, 18: 2, 19: 2, 20: 2, **{i: 1 for i in range(21, 32)}}
for _i, _sl in _SLOT_SC.items(): A.steps[_i - 1].kw["slot"] = _sl
_HIST_SC = {3: "📦 그룹 1(1~2번 판)을 창고 1에 두고, 창고 2에서 3단블록 조립을 새로 시작 → 그룹 2",
            4: "창고 2에서 불러와서 조립 → 그룹 2(3번 블록)를 그룹 1(1~2번 판)에 합침",
            5: "📦 그룹 1(1~4번)을 창고 1에 두고, 창고 2에서 서보모터 판 조립을 새로 시작 → 그룹 3",
            6: "창고 2에서 불러와서 조립 → 그룹 3(5번 서보 판)을 그룹 1(4번 판)에 합침",
            7: "📦 그룹 1(1~6번)을 창고 1에 두고, 창고 2에서 둘째 검정 판 조립을 새로 시작 → 그룹 4",
            9: "창고 2에서 불러와서 조립 → 그룹 4(7~8번 판)를 그룹 1(6번)에 합침 (책 \"6 돌리기\")",
            13: "📦 그룹 1(1~12번)을 창고 1에 두고, 창고 2에서 DC모터 + 315프레임 조립을 새로 시작 → 그룹 5 (13~18번 2개 만들기)",
            14: "📦 그룹 5(13번)를 창고 2에 두고, 창고 3에서 35프레임 + 3단블록 조립을 새로 시작 → 그룹 6",
            15: "창고 3에서 불러와서 조립 → 그룹 6(14번)을 그룹 5(13번)에 합침",
            17: "📦 그룹 5(13~16번)를 창고 2에 두고, 창고 3에서 바퀴(스프라켓 + 캐터필러)를 새로 시작 → 그룹 7",
            18: "창고 3에서 불러와서 조립 → 그룹 7(17번 바퀴)을 그룹 5(16번)에 끼움 (13~18번 2개 만들기)",
            21: "창고 2에서 불러와서 조립 → 그룹 5(13~20번 바퀴 몸통)를 그룹 1(12번)에 합침 — 책 \"12 + 20\""}
for _i, _h in _HIST_SC.items(): A.steps[_i - 1].kw["history"] = _h
# ── hideMade(A3a): 번호마다 그 번호 책 그림에 나오는 부품만 남긴다(2026-12-12 책 1~31번 대조). 값 = 숨기는 만든 번호들의 이름표. 창고 1 에서 이어 만드는 번호(2·10~12·22~31)와 합치는 번호는 책에 앞 번호가 나오므로 숨기지 않는다.
#   새 세트를 시작하는 번호(3·5·7·8·13~17)는 책에 앞 몸이 없다 → 그 시점까지 몸(합쳐 간 번호 포함)을 숨긴다. 15~16·18~20번은 창고 2 에서 몸(1~12번)만 숨긴다.
_HIDE_SC = {3: 2, 5: 4, 7: 6, 8: 6, 13: 12, 14: 13, 15: 12, 16: 12, 17: 16, 18: 12, 19: 12, 20: 12}   # 번호: 숨길 마지막 번호(1~그 번호)
for _i, _m in _HIDE_SC.items(): A.steps[_i - 1].kw["hideMade"] = {str(_k): "앞 창고 부품(책 %d번 그림에 없음)" % _i for _k in range(1, _m + 1)}
# showMade: 책 그림에 일부러 보이는 다른 창고 번호(합치는 번호). 합친 뒤 번호는 같은 창고 뒤 번호에서 자동으로 합쳐진 것으로 본다(hidecheck merged_in).
_SHOW_SC = {4: [3], 6: [5], 9: [7, 8], 15: [14], 18: [17], 21: list(range(13, 21))}
for _k, _l in _SHOW_SC.items(): A.steps[_k - 1].kw["showMade"] = _l

for _k18 in (18, 19, 20): A.steps[_k18 - 1].kw["hideMade"].update({"17:%d" % s17.parts.index(_q): "17번 둘째 바퀴(%s)" % ("책 18번 그림에는 바퀴 하나뿐 — 둘째 벌은 복사본이 19번부터" if _k18 == 18 else "둘째 벌 복사본에 바퀴가 이미 들어 있어 17번에서 따로 만든 이 바퀴는 쓰지 않는다") for _q in [SP17b] + list(LK17b)})   # 20번(아직 안 만듦)도 같이 숨겨 hidecheck 의 앞 창고 번호 검사를 맞춘다
for _k22 in range(22, 32): A.steps[_k22 - 1].kw.setdefault("hideMade", {}).update({"17:%d" % s17.parts.index(_q): "17번 둘째 바퀴(둘째 벌 복사본에 바퀴가 이미 들어 있어 17번에서 따로 만든 이 바퀴는 쓰지 않는다)" for _q in [SP17b] + list(LK17b)})   # 21번과 같은 숨김을 22~31번에도(hidecheck)
A.steps[17].kw["showMade"] = ["17:%d" % s17.parts.index(_q) for _q in [SP17a] + list(LK17a)]   # 책 18번에 보이는 17번 부품 = 바퀴 하나(a)뿐 — 둘째 바퀴(b)는 위 hideMade 로 숨김
# 케이블(교재 46쪽 24번 서보 → OUT3 · 47쪽 31번 DC모터 좌우)과 완성 화면 모드 불(49쪽 2번 모드)
import cubo_finish as _cfn
_cfn.connect(A, {24: {"servo": "3"}, 31: {"servo": "3", "motors": True}}, (2,))
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("armoredcar_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("armoredcar_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
