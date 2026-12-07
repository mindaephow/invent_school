# 큐보 2권 바이킹(교재 81~87쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 29개 종류):
#   2단블록 14
#   3단블록 14
#   15프레임 7
#   115프레임 2
#   25프레임 5
#   29프레임 4
#   215프레임 4
#   35프레임 6
#   39프레임 2
#   315프레임 6
#   59프레임 2
#   515프레임 1
#   713프레임 2
#   90도 프레임 4
#   135도 프레임 4
#   리벳 62
#   부시 8
#   T축 4
#   축 2
#   2열브라켓 4
#   작은바퀴 2
#   작은기어 2
#   큰기어 2
#   DC모터 2
#   메인보드 1
#   리모컨 1
#   중간바퀴 2
#   너트 10
#   8볼트 10
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, 'asmlib.py')) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib import *
import moves as mv

A = Asm("cubo-2-viking", "바이킹", "교재 81~87쪽 · 바이킹 (1~36단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 4.34, "phi": 1.0},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("viking_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("viking_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.

# ── 번호 등록: 교재 81~87쪽을 훑어 정리 — 모든 번호를 noPart 뼈대로 둔다. (88쪽은 작동방법이라 단계가 아니다)
# 쪽 표: 81쪽 완성품 사진·LIST·1~2 / 82쪽 3~8 / 83쪽 9~14 / 84쪽 15~20 / 85쪽 21~26 / 86쪽 27~32 / 87쪽 33~36+완성.
# 번호표: "6~9번까지 2개 만들기"(9번 그림), "5+9"(10번), "9+10"(11번), "13~16번까지 2개 만들기"(16번), "12+16"(17번), "16+17"(18번),
#         "20~23번까지 2개 만들기"(23번, 22번에 "1번째 뒤집기" 화살표), "19+23"(24번), "23+24"(25번), "11+27"(28번), 36번 "메인보드 왼쪽/오른쪽에 DC모터 연결".
_PAGE = {**{n: 81 for n in (1, 2)}, **{n: 82 for n in range(3, 9)}, **{n: 83 for n in range(9, 15)}, **{n: 84 for n in range(15, 21)},
         **{n: 85 for n in range(21, 27)}, **{n: 86 for n in range(27, 33)}, **{n: 87 for n in range(33, 37)}}
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True) for _n in range(1, 37)]
for _k in range(1, 37): A.steps[_k - 1].cam = (-0.79, 0.95, False, None, None, None); A.steps[_k - 1].camSrc = "guess"

# ── 창고 정리(04, 2026-10-20): 교재 81쪽부터 번호 순서대로 훑어 정했다. 창고 0 = 메인(완성), 1~5 = 따로 만드는 자리. 근거는 번호표("5 + 9" 등)로 확인한 번호와 그림 모양으로만 판단한 번호를 나눠 적는다.
#   번호표로 확인: 9(6~9번 2개 만들기) · 10(5+9) · 11(9+10) · 16(13~16번 2개) · 17(12+16) · 18(16+17) · 23(20~23번 2개) · 24(19+23) · 25(23+24) · 28(11+27)
#   그림 모양으로 판단: 1~5(블록·판을 이어 쌓는 첫째 몸통 → 창고 1) / 6(앞과 이어지지 않는 새 판·막대 → 새 창고 2) / 12(새 판·막대·블록 → 새 창고 2) / 13(새 판·막대·블록 → 새 창고 3) / 20(새 판 → 새 창고 3) / 26(바퀴 세트 → 새 창고 3) / 27(바퀴를 배 몸통에 합침 → 창고 2)
#   1~5번 몸통(창고 1) / 6~9번 문틀(창고 2, 둘째 벌은 9번 뒤 창고 3 에 복사) → 10번 5+9 합침(창고 1) → 11번 9+10 합침(창고 1, 둘째 벌 사용)
#   12번 바닥판(창고 2) / 13~16번 팔 한 벌(창고 3, 둘째 벌은 16번 뒤 창고 4 에 복사) → 17번 12+16 합침(창고 2) → 18번 16+17 합침(창고 2, 둘째 벌 사용) / 19번 브라켓(창고 2)
#   20~23번 옆판 한 벌(창고 3, 둘째 벌은 23번 뒤 창고 4 에 복사) → 24번 19+23 합침(창고 2) → 25번 23+24 합침(창고 2, 둘째 벌 사용) / 26번 바퀴 세트(창고 3) → 27번 합침(창고 2) → 28번 11+27 합침(작은 번호 창고 1) / 29~36번(창고 1)
_SLOT_VK = {**{i: 1 for i in range(1, 6)}, 6: 2, 7: 2, 8: 3, 9: 2, 10: 1, 11: 1, 12: 2, **{i: 3 for i in range(13, 17)}, 17: 2, 18: 2, 19: 2,
            **{i: 3 for i in range(20, 24)}, 24: 2, 25: 2, 26: 3, 27: 2, **{i: 1 for i in range(28, 37)}}
for _i, _sl in _SLOT_VK.items(): A.steps[_i - 1].kw["slot"] = _sl
_HIST_VK = {6: "📦 몸통(1~5번)을 창고 1에 두고, 창고 2에서 문틀(6~9번)을 새로 시작(6~9번은 2개 만들기)",
            8: "📦 H틀(6~7번)을 창고 2에 두고, 창고 3에서 35프레임·3단블록 세트 둘을 새로 시작(그림에 7번 틀이 안 보인다)",
            9: "창고 3의 세트 둘(8번)을 가져와 창고 2의 H틀(7번)에 세워 얹어요 — 번호가 작은 창고 2 에서 합친다",
            10: "창고 2의 문틀(9번)을 가져와 창고 1의 몸통(5번)과 합쳐요 — 번호표 '5 + 9', 번호가 작은 창고 1 에서 합친다",
            11: "둘째 문틀(9번 복사본)을 가져와 창고 1의 10번과 합쳐요 — 번호표 '9 + 10'",
            12: "📦 합친 몸통(1~11번)을 창고 1에 두고, 창고 2에서 바닥판을 새로 시작",
            13: "📦 바닥판(12번)을 창고 2에 두고, 창고 3에서 팔(13~16번)을 새로 시작(13~16번은 2개 만들기)",
            17: "창고 3의 팔(16번)을 가져와 창고 2의 바닥판(12번)과 합쳐요 — 번호표 '12 + 16'",
            18: "둘째 팔(16번 복사본)을 가져와 창고 2의 17번과 합쳐요 — 번호표 '16 + 17'",
            20: "📦 바닥판 몸(12~19번)을 창고 2에 두고, 창고 3에서 옆판(20~23번)을 새로 시작(20~23번은 2개 만들기)",
            24: "창고 3의 옆판(23번)을 가져와 창고 2의 19번과 합쳐요 — 번호표 '19 + 23'",
            25: "둘째 옆판(23번 복사본)을 가져와 창고 2의 24번과 합쳐요 — 번호표 '23 + 24'",
            26: "📦 배 몸통(25번)을 창고 2에 두고, 창고 3에서 바퀴 세트를 새로 시작",
            27: "창고 3의 바퀴 세트(26번)를 가져와 창고 2의 배 몸통에 합쳐요(그림으로 판단)",
            28: "창고 2의 배 몸통(27번)을 가져와 창고 1의 문틀 몸통(11번)과 합쳐요 — 번호표 '11 + 27', 번호가 작은 창고 1 에서 합친다"}
for _i, _h in _HIST_VK.items(): A.steps[_i - 1].kw["history"] = _h

# ── 1 ── 교재 81쪽 1 (읽은 것 2026-10-20 — 2단블록 둘·3단블록 둘, 두 벌: 3단블록의 한쪽 끝 십자 돌기가 2단블록 옆 구멍(링)에 끼워진다)
#   책 1번: 왼쪽 벌은 2단블록 왼쪽 구멍(h1)에, 위쪽 벌은 2단블록 오른쪽 구멍(h2)에 링이 있다(블록이 좌우 대칭이라 모델은 같은 모양). 두 블록 모두 돌기 면(+z 면)이 위, 구멍 면(−y 면)이 카메라 쪽.
#   방향: 창고 1은 원점. 2단블록 local x→세계 X(오른쪽), z→세계 Y(위), −y→세계 +Z(카메라 쪽, 완성품 기준 앞 +Z). 3단블록: local x→세계 Z(구멍 축), z→세계 Y(돌기 면 위), −x 끝(p2)이 2단블록 구멍으로 들어간다.
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 2단블록 옆 구멍에 3단블록의 끝 돌기를 끼워 T자로 이어요(두 벌)."
R_2B = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, -1.0, 0.0]])   # 2단블록: local x→X, y→−Z, z→Y (구멍 면이 +Z)
R_3B1 = np.array([[0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [1.0, 0.0, 0.0]])   # 3단블록: local x→+Z, y→+X, z→+Y (돌기 면 위)
T1 = []
for _k, (_x, _h) in enumerate(((0.0, "h1"), (90.0, "h2"))):
    _b2 = s1.place("2단블록", R_2B, (0, 10.0, 0)) if _k == 0 else s1.place_next("2단블록", R_2B, "h1", T1[0][0], "h1", (_x, 0, 0))   # 둘째 벌은 첫째 벌 옆(책 1번에 두 벌이 떨어져 그려짐, 2번 move_made 가 X+90 가정)
    _b3 = s1.attach("3단블록", R_3B1, {"p2": (_b2, _h)}, dir=[0, 0, 1])
    T1.append((_b2, _b3))
A.steps[0].cam = (-0.58, 1.04, False, None, None, None); A.steps[0].camSrc = "eye"   # 책에서 읽은 값: 구멍 축(+Z)이 화면 오른쪽 아래 38°, 2단블록 긴 쪽이 오른쪽 위 17°로 향하는 시점 → θ -0.58 φ 1.04 (처음 점 6개 PnP θ -0.32 는 오차 3.69px fov 14 라 화면 비교로 고침) — ⚠ 2.0 초과(판 격자 없음·블록 렌더가 흐려 점 읽기 한계, 2단블록 5점만으로도 3.1px)

# ── 2 ── 교재 81쪽 2 (2026-12-07 새로 읽음 — 검은 판 713프레임(13칸×7줄) 위에 1번 T자 두 벌, 흰 판 59프레임(9칸×5줄)은 검은 판 긴 쪽 줄7 바로 뒤(줄8~16, 칸5~9)에 이어 놓이고 단독 2단블록 둘이 흰 판 줄16 에)
#   링(cellmap, 검은 판 격자 P 0.50px·흰 판 격자 W 1.24px): 검은 판 5·6줄6 / 6칸 줄6 / 5칸 줄7 (왼쪽 T자), 8칸·9칸 줄6 / 9칸 줄7 (오른쪽 T자), 흰 판 줄2 칸1·칸5 (T자 3단블록 먼 쪽 돌기, 줄 = 흰 판 자체 칸1줄1 이 검은 판 칸5·줄8), 단독 2단블록 링 4 = 흰 판 줄9 칸1·2 / 4·5.
#   T자 한 벌 = 2단블록 아래 돌기 2(줄6) + 3단블록 아래 돌기 3(줄7·8·9, 한 칸 열) — 책 화살표는 한 벌에 4개라 가운데(줄8) 돌기는 화살표가 없다(⚠ 근거 약함: 책이 안 그림, 판이 이어져 구멍은 있어 끼워진 것으로 둠).
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 713프레임 검은 판 위에 1번 T자 두 벌을 올리고, 옆에 59프레임 흰 판을 놓아 3단블록 끝 돌기와 2단블록 둘을 끼워요."
R_59 = np.array([[0.0, 0.0, -1.0], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0]])   # 59프레임: local x(9칸) → +Z, local z(5줄) → −X
def _bk(c, r): return "h%d" % ((r - 1) * 13 + c)        # 713프레임 구멍 id: 칸 c(1~13)·줄 r(1~7), 칸 → +X·줄 → +Z
def _wh(c, r): return "h%d" % ((r - 8) * 5 + 10 - c)    # 59프레임(R_59) 구멍 id: 검은 판 칸 c(5~9)·줄 r(8~16)에 이어진 자리
_L2, _L3 = T1[0]   # 왼쪽 T자(1번에서 놓인 그대로): 2단블록 아래 돌기 p6·p5 → 검은 판 칸5·6 줄6, 3단블록 아래 돌기 p8·p6·p7 → 칸5 줄7(검은 판)·줄8·9(흰 판)
for _t3 in (T1[0][1], T1[1][1]): _t3.extra["skipMates"] = ["3단블록.p6"]   # 책 링 없음: 3단블록 가운데 돌기(줄8) — 물리적으로는 끼워지는 자리, 화살표·링만 안 그린다
PL7 = s2.recv("713프레임", np.eye(3), {_bk(5, 6): (_L2, "p6"), _bk(6, 6): (_L2, "p5"), _bk(5, 7): (_L3, "p8")}, dir=[0, -1, 0])   # 검은 판이 왼쪽 T자 돌기를 받는다(아래에서 올라옴)
PL5 = s2.recv("59프레임", R_59, {_wh(5, 8): (_L3, "p6"), _wh(5, 9): (_L3, "p7")}, dir=[0, -1, 0])   # 흰 판은 검은 판 줄7 바로 뒤에 이어져 같은 3단블록의 먼 돌기 둘을 받는다
_R2, _R3 = T1[1]   # 오른쪽 T자는 판 위로 내려온다 — 돌기가 판 구멍에 들어가는 이동량을 결합에서 계산(손값 없음)
_lk = ((_R2, "p6", PL7, _bk(8, 6)), (_R2, "p5", PL7, _bk(9, 6)), (_R3, "p8", PL7, _bk(9, 7)), (_R3, "p6", PL5, _wh(9, 8)), (_R3, "p7", PL5, _wh(9, 9)))
_sh = merge_shift(*_lk[0])
for _l in _lk: assert np.linalg.norm(merge_shift(*_l) - _sh) < 1.0, ("오른쪽 T자 돌기가 한 이동량에 안 맞음", _l[1], merge_shift(*_l), _sh)
s2.move_made(A.group("T자 2(1번)", [_R2, _R3]), np.eye(3), pivot=_R2.p.copy(), shift=tuple(_sh), dir=[0, 1, 0], hover=0.01, group="vk2t2", marks="auto")   # 판이 아래로 띄워져 있어 오른쪽 T자도 왼쪽처럼 판 위 같은 간격 — T자는 판에 맞는 자리에서 안 띄운다(hover 0.01)
SG = [mv.pegs_into(s2, "2단블록", R_2B, PL5, [_wh(c0, 16), _wh(c0 + 1, 16)], pegs=["p6", "p5"], dir=[0, 1, 0]) for c0 in (5, 8)]   # 단독 2단블록 둘: 흰 판 줄16(끝 줄) 칸5·6 / 칸8·9
A.steps[1].cam = (-0.58, 0.85, False, None, None, None); A.steps[1].camSrc = "fit"   # 02_axes.json 검은 판 P 격자 axes_fit 0.65px(91점)


# ── 3 ── 교재 82쪽 3 (2026-12-07 — 2번의 T자 두 벌·단독 2단블록 위 돌기에 25프레임 검은 판과 59프레임 흰 판이 결합 전으로 내려온다)
#   책 링 12개: 25프레임 6(칸5·6 줄6, 칸5 줄7 / 칸8·9 줄6, 칸9 줄7 — 2번 T자 위 돌기), 59프레임 6(T자 3단블록 위 돌기 줄8 칸5·9 둘 + 단독 2단블록 위 돌기 줄16 칸5·6·8·9 넷). T자 3단블록 줄9 위 돌기는 링이 책에 없다(skipMates).
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 25프레임 검은 판을 T자 위 돌기 6개에, 59프레임 흰 판을 T자 3단블록 돌기와 단독 2단블록 위 돌기에 얹어요."
def _bl(c, r): return "h%d" % (2 * (c - 5) + (r - 5))     # 25프레임(np.eye) 구멍 id: 칸 c(5~9)·줄 r(6~7) — 칸 → +X, 줄 → +Z
_SB = [q for q in A.parts if q.name.startswith("2단블록") and q is not T1[0][0] and q is not T1[1][0]]   # 2번 단독 2단블록 둘(왼쪽 → 오른쪽)
_SB = sorted(_SB, key=lambda q: q.p[0])
PL25 = s3.recv("25프레임", np.eye(3), {_bl(5, 6): (T1[0][0], "p3"), _bl(6, 6): (T1[0][0], "p4"), _bl(5, 7): (T1[0][1], "p5"),
                                    _bl(8, 6): (T1[1][0], "p3"), _bl(9, 6): (T1[1][0], "p4"), _bl(9, 7): (T1[1][1], "p5")}, dir=[0, 1, 0])
PL59 = s3.recv("59프레임", R_59, {_wh(5, 8): (T1[0][1], "p4"), _wh(5, 9): (T1[0][1], "p3"), _wh(9, 8): (T1[1][1], "p4"), _wh(9, 9): (T1[1][1], "p3"),
                                  _wh(5, 16): (_SB[0], "p3"), _wh(6, 16): (_SB[0], "p4"), _wh(8, 16): (_SB[1], "p3"), _wh(9, 16): (_SB[1], "p4")}, dir=[0, 1, 0])
PL59.extra["skipMates"] = ["3단블록.p3"]   # 책 링 없음: T자 3단블록 줄9 위 돌기 — 화살표·링만 안 그린다
A.steps[2].cam = (-0.91, 0.97, False, None, None, None); A.steps[2].camSrc = "fit"   # 03_axes.json mkfit3d(검은 판 구멍 7 + T자 위 돌기 링 8, 2.46px)


# ── 4 ── 교재 82쪽 4 (2026-12-07 — 3번까지의 묶음 양옆에 215프레임 막대 둘이 놓여 있고, 단독 2단블록 둘이 막대와 검은 판 구멍을 잇도록 내려온다. 링 4)
#   책 링 4개: 왼쪽 블록 = 왼쪽 막대 구멍 1 + 검은 판 칸1 구멍 1 / 오른쪽 블록 = 검은 판 칸13 구멍 1 + 오른쪽 막대 구멍 1 (막대는 판 바로 옆 같은 높이, 구멍 안쪽 줄이 판 옆 칸). 블록 돌기 p5·p6(아래 돌기, 피치 10).
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 검은 판 양옆의 215프레임 막대 둘과 검은 판 구멍을 2단블록 둘로 이어요."
_ROW4 = 4   # 블록이 앉는 판 줄(책 링 위치로 읽음)
BLK4 = []
for _pc, _dx, _pegPlate, _pegRod, _rodHole in ((1, -10, "p5", "p6", "h14"), (13, 10, "p6", "p5", "h29")):
    _r = s4.place_next("215프레임", R_59, _rodHole, PL7, _bk(_pc, _ROW4), (_dx, 0, 0))   # 막대 안쪽 구멍이 판 가장자리 구멍 바로 옆(피치 10) — 막대는 판과 같은 높이로 놓여 있다
    _r.extra["seated"] = True   # 막대는 책에서 판 옆에 이미 놓인 모습(화살표 없음) — 끼워진 채 시작 검사 대상 아님
    _b = s4.attach("2단블록", R_2B, {_pegPlate: (PL7, _bk(_pc, _ROW4)), _pegRod: (_r, _rodHole)}, dir=[0, 1, 0])
    BLK4.append((_b, _r))
A.steps[3].cam = (-0.91, 0.97, False, None, None, None); A.steps[3].camSrc = "eye"   # 3번과 같은 묶음·같은 구도(책 4번 판 긴 쪽·줄 방향이 3번과 같다) — 임시


# ── 5 ── 교재 82쪽 5 (2026-12-07 — 4번까지의 묶음 위쪽(−Z)에 새 검은 713프레임이 양옆 막대 사이에 이미 놓여 있고, 2단블록 둘이 막대 첫 구멍과 새 판 가장자리 구멍을 잇도록 내려온다. 링 4)
#   책 링 4개(판 격자 05_N.json, holefit 0.36px 90구멍): 왼쪽 블록 = 왼쪽 막대 안쪽 줄 둘째 구멍(h2, z −120) + 새 판 칸1 줄2 / 오른쪽 블록 = 새 판 칸13 줄2 + 오른쪽 막대 안쪽 줄 둘째 구멍(h17). 블록 돌기 p5·p6(4번과 같은 자세).
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 막대 사이에 놓인 새 검은 판과 양옆 막대를 2단블록 둘로 이어요."
_RL, _RR = BLK4[0][1], BLK4[1][1]   # 4번에서 놓은 왼쪽·오른쪽 215프레임 막대
PLN = s5.place_next("713프레임", np.eye(3), _bk(1, 2), _RL, "h2", (10, 0, 0))   # 새 판 칸1 줄2 가 왼쪽 막대 안쪽 구멍 바로 옆(피치 10) — 막대 사이 앞쪽(−Z)에 이미 놓인 판
PLN.extra["seated"] = True   # 책에서 이미 놓여 있고 화살표 없음
BLK5 = []
for _pc, _pegPlate, _pegRod, _rod, _rh in ((1, "p5", "p6", _RL, "h2"), (13, "p6", "p5", _RR, "h17")):
    BLK5.append(s5.attach("2단블록", R_2B, {_pegPlate: (PLN, _bk(_pc, 2)), _pegRod: (_rod, _rh)}, dir=[0, 1, 0]))
A.steps[4].cam = (-0.47, 0.69, False, None, None, None); A.steps[4].camSrc = "fit"   # 05_axes.json axes_fit 새 판 격자 N 0.37px(91점)


# ── 6 ── 교재 82쪽 6 (2026-12-07 — 창고 2 새 조립(6~9번 2개 만들기 첫 벌): 39프레임 검은 판 위 리벳 둘(칸8 줄1·줄3)에 215프레임을 가로로 얹고, 8볼트(215 칸8 줄1 → 39 칸9 줄2)·너트로 조인다)
#   책 링 6개(격자 06_P.json holefit 0.20px 24구멍): 39프레임 바닥 — 리벳 둘 칸8 줄1·줄3, 노란(볼트 구멍) 칸9 줄2, 너트가 그 아래. 215프레임 위 — 초록 둘 = 리벳 끝(줄2 칸7·9), 노란 = 볼트(줄1 칸8). 39프레임 구멍 id: h = (칸-1)*3 + 줄, 215프레임(R_59) 구멍 id: h = (줄-1)*15 + 칸.
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 39프레임 검은 판의 리벳 둘에 215프레임을 얹고 8볼트와 너트로 조여요(6~9번은 두 벌 만들기)."
s6.kw["hideMade"] = {str(_i): "1~5번 몸통(창고 1)" for _i in range(1, 6)}
P39A = s6.place("39프레임", np.eye(3), (0, 2.5, 0))   # 창고 2 새 조립의 첫 부품(앞 부품 없음)
RV6 = [s6.attach("리벳", np.eye(3), {"p1": (P39A, "h%d" % ((8 - 1) * 3 + _r))}, rivet=True) for _r in (1, 3)]   # 리벳은 결합 전(G1)
for _r in RV6: _r.extra["joinOrder"] = 1
P215A = s6.recv("215프레임", R_59, {"h%d" % (15 + 7): (RV6[0], "p2"), "h%d" % (15 + 9): (RV6[1], "p2")}, dir=[0, 1, 0]); P215A.extra["joinOrder"] = 2
BOLT6 = s6.attach("8볼트", np.eye(3), {"p1": (P215A, "h8")}); BOLT6.extra["joinOrder"] = 3; BOLT6.extra["pegDepth"] = BOLT6.conn["pegs"][0]["len"]   # 긴 나사 길이(5_부품사전 볼트 ⑤)
NUT6 = s6.attach("너트", np.eye(3), {"p1": (P39A, "h%d" % ((9 - 1) * 3 + 2))}); NUT6.extra["joinOrder"] = 3
A.steps[5].cam = (-0.47, 0.75, False, None, None, None); A.steps[5].camSrc = "fit"   # 06_axes.json axes_fit 39프레임 격자 P 0.29px(27점)


# ── 7 ── 교재 82쪽 7 (2026-12-07 — 창고 2: 6번 조립(39프레임+215프레임+리벳 둘+볼트+너트)이 새 315프레임 둘 사이를 가로질러 내려온다. 315프레임 둘은 긴 쪽 +X 로 같은 방향이고 z 간격 120(215 칸 13·15 / 1·3 줄2 리벳, 215 줄1 칸14 / 칸2 볼트))
#   책 링 12개(격자 07_L.json holefit 0.22px 42구멍): 315프레임마다 바닥 — 리벳 둘 칸1 줄1·줄3, 노란(볼트·너트 구멍) 칸2 줄2 / 215프레임 위 — 초록 둘 = 리벳 끝(줄2, 왼쪽 판 칸15·13 / 오른쪽 판 칸3·1), 노란 = 볼트(줄1 칸14 / 칸2). 315프레임 구멍 id h = (칸-1)*3 + 줄, 215프레임(R_59) h = (줄-1)*15 + 칸.
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 315프레임 둘의 리벳에 6번 조립(39프레임+215프레임)을 가로로 걸쳐 올리고 8볼트 둘과 너트 둘로 조여요(7~9번은 두 벌 만들기)."
s7.kw["hideMade"] = {str(_i): "1~5번 몸통(창고 1)" for _i in range(1, 6)}
_h215 = lambda r, c: "h%d" % ((r - 1) * 15 + c)
_ch = ((13, 15), (1, 3))   # 215 줄2 에서 리벳이 올라가는 칸: 왼쪽 판(앞, +Z 쪽) 칸13·15 / 오른쪽 판(뒤) 칸1·3 — 판 줄1·줄3 이 각각 이 칸 아래
RV7 = [s7.attach("리벳", np.eye(3), {"p2": (P215A, _h215(2, _c))}, rivet=True) for _cc in _ch for _c in _cc]   # 리벳 둘씩 215 구멍에 끝을 대고 결합 전으로 아래에 둔다(G1)
for _r in RV7: _r.extra["joinOrder"] = 1
PL7L = s7.recv("315프레임", np.eye(3), {"h1": (RV7[0], "p1"), "h3": (RV7[1], "p1")}, dir=[0, -1, 0])   # 왼쪽 판: 칸1 줄1·줄3 이 리벳 p1 을 받는다(6번 조립은 그대로 — 판이 아래에서 올라와 215 를 받친다)
PL7R = s7.recv("315프레임", np.eye(3), {"h1": (RV7[2], "p1"), "h3": (RV7[3], "p1")}, dir=[0, -1, 0])   # 오른쪽 판: 같은 자세, z −120
for _pl in (PL7L, PL7R): _pl.extra["joinOrder"] = 2
BOLT7 = [s7.attach("8볼트", np.eye(3), {"p1": (P215A, _h215(1, _c))}) for _c in (14, 2)]
for _b in BOLT7: _b.extra["joinOrder"] = 3; _b.extra["pegDepth"] = _b.conn["pegs"][0]["len"]
NUT7 = [s7.attach("너트", np.eye(3), {"p1": (_pl, "h5")}) for _pl in (PL7L, PL7R)]   # 315 칸2 줄2
for _n in NUT7: _n.extra["joinOrder"] = 3
A.steps[6].cam = (0.78, 0.60, False, None, None, None); A.steps[6].camSrc = "fit"   # 07_axes.json axes_fit 왼쪽 315프레임 격자 L 0.25px(45점)


# ── 8 ── 교재 82쪽 8 (2026-12-07 — 창고 3 새 조립: 35프레임 판 둘(구멍 면 위)이 바닥에 놓이고 판마다 3단블록 둘이 눕혀(긴 쪽이 판 긴 쪽, 돌기 면 아래) 위에서 내려온다. 링 8)
#   책 링 8개(격자 08_L·08_R holefit 1.34·0.96px, 판마다 같은 칸): 3단블록 아래 돌기 셋이 판 칸3·4·5 에 줄1·줄3(책 링은 칸3·칸5 의 줄1·줄3 넷, 가운데 칸4 는 링 없음). 35프레임 구멍 id h = (칸-1)*3 + 줄(줄1 = −Z 먼 쪽, 줄3 = +Z 가까운 쪽). 두 세트는 서로 같은 자세·같은 모양(거울 아님).
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 35프레임 판 둘에 3단블록 둘씩을 눕혀 돌기가 칸3~5 구멍(줄1·줄3)에 들어가게 꽂아요(7~9번은 두 벌 만들기)."
s8.kw["hideMade"] = {str(_i): "1~7번(창고 1·2)" for _i in range(1, 8)}
R_3B8 = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, 1.0, 0.0]])   # 3단블록: local x→X, y→Z, z→−Y (돌기 면 p3~p5 가 아래, 구멍은 ±Z 로 뚫림)
SETS8 = []
for _k in (0, 1):
    _pl = s8.place("35프레임", np.eye(3), (0, 2.5, 0)) if _k == 0 else s8.place_next("35프레임", np.eye(3), "h1", SETS8[0][0], "h1", (22.5, 0, -58.7))   # 첫 판 = 창고 3 첫 부품, 둘째 판은 책 그림 자리(오른쪽 위·뒤)
    _bk = [s8.attach("3단블록", R_3B8, {"p3": (_pl, "h%d" % (4 * 3 + _r)), "p4": (_pl, "h%d" % (3 * 3 + _r)), "p5": (_pl, "h%d" % (2 * 3 + _r))}, dir=[0, 1, 0]) for _r in (3, 1)]   # 줄3(가까운 쪽)·줄1(먼 쪽) 블록, p3 → 칸5 · p4 → 칸4 · p5 → 칸3
    for _b in _bk: _b.extra["skipMates"] = ["3단블록.p4"]   # 책 링 없음: 가운데 돌기(칸4)
    SETS8.append((_pl, _bk))
A.steps[7].cam = (0.97, 0.81, False, None, None, None); A.steps[7].camSrc = "fit"   # 08_axes.json axes_fit 왼쪽 판 격자 L 1.36px(15점)


# ── 9 ── 교재 83쪽 9 (2026-12-07 — 창고 2: 7번 H틀에 8번 세트 둘(35프레임+3단블록 둘)을 판 세워 얹는다: 판은 세로로 서서 H틀 안쪽(−X) 쪽, 블록은 판 +X 쪽에 긴 쪽이 세로로 서고 아래 끝 돌기 p1 둘이 315프레임 먼 끝 칸15 줄1·줄3 구멍에 들어간다. 링 4)
#   세트 자세: 8번 세트를 회전만(X→−Y, Y→+X, Z→+Z)해 세운다 — 판이 −X 쪽, 블록 바깥 돌기면이 +X 쪽, 블록 끝 돌기 p1 이 아래. 315프레임 구멍 id h = (칸-1)*3 + 줄.
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 8번에서 만든 세트 둘을 세워서 7번 H틀 315프레임 먼 끝 구멍에 블록 아래 끝 돌기를 끼워요(6~9번은 두 벌 만들기)."
s9.kw["hideMade"] = {str(_i): "1~5번 몸통(창고 1)" for _i in range(1, 6)}
s9.kw["madeNoPart"] = True   # 새 부품 없이 8번 세트를 옮겨 합치고 둘째 벌만 복사하는 번호(16번과 같다) — 8번(창고 3)은 이 번호에 와서 보인다
R_SET9 = np.array([[0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])   # 세트 X→−Y(아래), Y→+X
for _k, (_set, _fr) in enumerate(zip(SETS8, (PL7L, PL7R))):
    _pl, _bk = _set; _pv = _pl.p.copy(); _top = max(_bk, key=lambda _b: _b.p[2])
    _pg = next(q for q in _top.conn["pegs"] if q["id"] == "p1"); _pp = np.array(_top.world("peg", _pg)["pos"], float)
    _hole = np.array(_fr.hole("h45")["pos"], float)   # 가장 +z 블록이 줄3(칸15) 구멍으로
    _sh = tuple(float(v) for v in (_hole - (R_SET9 @ (_pp - _pv) + _pv)))
    _g = A.group("세트 %d(8번)" % (_k + 1), [_pl] + list(_bk))
    s9.move_made(_g, R_SET9, pivot=_pv, shift=_sh, dir=[0, 1, 0], group="mm9set%d" % (_k + 1), marks="auto")
A.steps[8].cam = (1.00, 0.84, False, None, None, None); A.steps[8].camSrc = "fit"   # 09_axes.json mkfit3d 215프레임 리벳 6·볼트 머리 3·315프레임 칸15 링 4 점 fov 35 평균 2.30px(최대 4.37)
# 6~9번 "2개 만들기" 둘째 벌: 새로 만들지 않고 복사해 창고 3 에 보관한다(10번에서 꺼낸다). 옮겨진 부품은 옮긴 뒤 자세로 복사한다.
_g69 = [_q for _q in A.parts if _q.step.index in (6, 7, 8)]
_bases = {id(_q): _q._base for _q in _g69}
for _q in _g69: _q._base = None
_g69c = s9.copy_to_slot(Group("6~9번 한 벌", _g69), 3, "6~9번 둘째 벌", until=11)
for _q in _g69: _q._base = _bases[id(_q)]


# ── 10 ── 교재 83쪽 10 (2026-12-07 — 창고 1: 6~9번 H틀(315프레임 둘 다리 + 215프레임 가로대 + 다리 끝 세트 둘)을 세워 5번까지의 바닥 위로 내린다. 세트 아래(+X 쪽) 블록 돌기 p6~p8 이 바닥 구멍(왼쪽 215프레임 막대 안쪽 줄 + 713프레임 칸1·2)으로, 바닥 2단블록 위 돌기 둘이 세트 판 구멍으로 들어간다)
s10 = SKEL[9]; s10.kw.pop("noPart", None); s10.kw["madeNoPart"] = True   # 새 부품 없는 합치는 번호
s10.note = "[교재 10] 9번까지 만든 H틀을 세워서 5번까지 만든 바닥 위로 내려, 세트 블록 아래 돌기를 바닥 구멍에 끼워요."
R_DOOR10 = np.array([[0.0, -1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, -1.0]])   # H틀 X(다리 긴 쪽)→−Y(세트 쪽 끝이 아래), Y(리벳 면)→−X(카메라 쪽), Z→−Z
_door = [_q for _q in _g69]   # 6~9번 첫 벌(창고 2)
_blk10 = sorted([_q for _q in _door if _q.name.startswith("3단블록")], key=lambda _q: (R_DOOR10 @ _q.p)[2])
_p8 = next(_c for _c in _blk10[0].conn["pegs"] if _c["id"] == "p8"); _p8w = _blk10[0].world("peg", _p8)
_pegp = R_DOOR10 @ np.array(_p8w["pos"], float)
_rod = next(_q for _q in A.parts if _q.step.index == 4 and _q.name.startswith("215프레임") and _q.p[0] < 0)   # 왼쪽 막대
_rh = min(_rod.conn["holes"], key=lambda _c: np.linalg.norm((np.array(_rod.world("hole", _c)["pos"], float) - np.array([-55.0, 2.5, -150.0]))))
_hw = _rod.world("hole", _rh); assert np.linalg.norm(np.array(_hw["pos"], float) - np.array([-55.0, 2.5, -150.0])) < 0.5, _hw["pos"]
_dd = np.array(R_DOOR10 @ np.array(_p8w["dir"], float), float)
_surf = np.array(_hw["pos"], float) - _dd * (_hw["len"] / 2)
_tgt = _surf + _dd * _p8["len"] / 2
_sh10 = _tgt - _pegp
s10.move_made(A.group("H틀(6~9번)", _door), R_DOOR10, pivot=np.zeros(3), shift=tuple(float(_v) for _v in _sh10), dir=[0, 1, 0], group="mm10door", marks="auto", recv=[_q for _q in _door if _q.name.startswith("35프레임")])
A.steps[9].cam = (-2.18, 1.10, False, None, None, None); A.steps[9].camSrc = "fit"   # 10_axes.json mkfit3d H틀 왼쪽 기둥 구멍 18 + 가로대 리벳 머리 6, fov 44 평균 1.46px

# ── 11 ── 교재 83쪽 11 (2026-12-07 — 창고 1: 9번 뒤 창고 3 에 복사해 둔 6~9번 둘째 벌 H틀을 10번 H틀과 같은 모양으로 세워 몸통 반대쪽 끝에 내린다 — 10번 H틀을 몸통 가운데(x 15, z −80) 둘레로 180° 돌린 자리: 세트 블록 아래 돌기 p6~p8 이 오른쪽 215프레임 막대 안쪽 줄 + 713프레임 칸12·13 구멍으로, 바닥 2단블록 위 돌기 둘이 세트 판 구멍으로 들어간다. 링 16)
s11 = SKEL[10]; s11.kw.pop("noPart", None); s11.kw["madeNoPart"] = True   # 새 부품 없는 합치는 번호
s11.note = "[교재 11] 9번에서 복사해 둔 둘째 H틀을 세워서 몸통 반대쪽 끝에 내려, 세트 블록 아래 돌기를 바닥 구멍에 끼워요."
_RY180 = np.diag([-1.0, 1.0, -1.0]); _C11 = np.array([15.0, 0.0, -80.0])   # 몸통 가운데(215프레임 막대 x −60·90 가운데 x 15, 바닥 구멍 z −150~−10 가운데 z −80)
_R11 = _RY180 @ R_DOOR10
_cq0, _dq0 = _g69c.parts[0], _door[0]   # 복사본과 첫 벌은 같은 순서
_want0 = _RY180 @ (_dq0.p - _C11) + _C11   # 첫 벌 부품이 10번에서 놓인 자리를 가운데 둘레 180° 돌린 자리
_sh11 = tuple(float(_v) for _v in (_want0 - _R11 @ _cq0.p))
s11.move_made(Group("H틀 둘째 벌(6~9번 복사)", list(_g69c.parts)), _R11, pivot=np.zeros(3), shift=_sh11, dir=[0, 1, 0], group="mm11door", marks="auto", recv=[_q for _q in _g69c.parts if _q.name.startswith("35프레임")])
A.steps[10].cam = (2.18, 1.176, False, None, None, None); A.steps[10].camSrc = "eye"   # 11_axes.json 없음 — 책 11번은 10번과 몸통 반대 끝에서 본다, 화면에서 책과 맞춰 정함

# ── 12 ── 교재 83쪽 12 (2026-12-07 — 창고 2 새 조립: 515프레임 검은 판(15칸×5줄, 구멍 위) 칸8 줄1·2 / 줄4·5 구멍에 2단블록 둘이 눕혀(긴 쪽 = 줄 방향) 아래 돌기 p6·p5 로 꽂히고, 그 위 돌기 p3·p4 를 빨간 15프레임 h1·h2 / h4·h5 가 받는다. 링 8)
#   책 링 8개(격자 12_P.json holefit 0.48px 75구멍, cellmap): 판 칸8 줄1·2·4·5 4개 + 15프레임 위 4개(가운데 h3 은 블록 사이 틈이라 링 없음).
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 515프레임 검은 판 위에 2단블록 둘을 세워 꽂고, 그 위 돌기에 빨간 15프레임을 얹어요."
s12.kw["hideMade"] = {str(_i): "1~11번(창고 1·2·3)" for _i in range(1, 12)}
P515 = s12.place("515프레임", np.eye(3), (0, 2.5, 0))   # 창고 2 새 조립의 첫 부품(앞 부품 없음)
def _h515(c, r): return "h%d" % ((r - 1) * 15 + c)   # 515프레임 구멍 id: 칸 c(1~15) → +X, 줄 r(1~5) → +Z
BLK12 = [s12.attach("2단블록", R_3B1, {"p6": (P515, _h515(8, _r0)), "p5": (P515, _h515(8, _r0 + 1))}, dir=[0, 1, 0]) for _r0 in (1, 4)]
for _b in BLK12: _b.extra["joinOrder"] = 1
R_15F12 = np.array([[0.0, 0.0, 1.0], [0.0, -1.0, 0.0], [1.0, 0.0, 0.0]])   # 15프레임: local x(5칸) → +Z, 구멍이 아래(−Y)
RED12 = s12.recv("15프레임", R_15F12, {"h1": (BLK12[0], "p3"), "h2": (BLK12[0], "p4"), "h4": (BLK12[1], "p3"), "h5": (BLK12[1], "p4")}, dir=[0, 1, 0], joinOrder=2)
A.steps[11].cam = (-0.69, 0.74, False, None, None, None); A.steps[11].camSrc = "fit"   # 12_axes.json axes_fit 판 격자 P 0.45px(75점)

# ── 13 ── 교재 83쪽 13 (2026-12-07 — 창고 3 새 조립(13~16번 2개 만들기 중 한 벌): 25프레임 검은 판(5칸×2줄, 구멍 위) 줄1 옆 이웃 줄에 빨간 15프레임이 나란히 놓이고, 3단블록 둘이 눕혀(긴 쪽 = 줄 방향) 칸1·칸5 에서 아래 돌기 p6·p7 이 판 줄1·줄2, p8 이 15프레임 구멍으로 꽂힌다. 링 6)
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 검은 25프레임 판과 빨간 15프레임을 나란히 놓고, 3단블록 둘을 눕혀서 아래 돌기를 판과 빨간 막대 구멍에 꽂아요."
s13.kw["hideMade"] = {str(_i): "1~12번(창고 1·2·3)" for _i in range(1, 13)}
P25_13 = s13.place("25프레임", np.eye(3), (0, 2.5, 0))   # 창고 3 새 조립의 첫 부품(앞 부품 없음)
def _h25(c, r): return "h%d" % (2 * (c - 1) + r)   # 25프레임(np.eye) 구멍 id: 칸 c(1~5) → +X, 줄 r(1~2) → +Z
RED13 = s13.place_next("15프레임", np.eye(3), "h1", P25_13, _h25(1, 1), (0, 0, -10))   # 판 줄1 옆 이웃 줄(z −10 한 줄 바깥)
BLK13 = [s13.attach("3단블록", R_3B1, {"p6": (P25_13, _h25(_c, 1)), "p7": (P25_13, _h25(_c, 2)), "p8": (RED13, "h%d" % _c)}, dir=[0, 1, 0]) for _c in (1, 5)]
for _b in BLK13: _b.extra["joinOrder"] = 1; _b.extra["skipMates"] = ["3단블록.p6"]   # 교재 13은 블록 바깥 돌기 둘(p7·p8)만 화살표(가운데 p6 은 판 줄1 링만 있고 화살표 없음)
A.steps[12].cam = (0.89, 0.81, False, None, None, None); A.steps[12].camSrc = "fit"   # 13_axes.json axes_fit 판 격자 P 1.51px(10점)

# ── 14 ── 교재 83쪽 14 (13번 조립 위에 25프레임 검은 판과 15프레임 빨강이 결합 전으로 얹힌다 — 블록마다 위 돌기 p3(판 줄2)·p4(판 줄1)·p5(15프레임), 링 12 · 화살표 4(가운데 p4 는 링만))
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.kw["hideMade"] = {str(_i): "1~12번(창고 1·2·3 앞 조립)" for _i in range(1, 13)}   # 13번과 같은 창고 3 — 앞 창고 부품은 계속 숨긴다
s14.note = "[교재 14] 13번에서 만든 조립 위에 검은 25프레임과 빨간 15프레임을 얹어요. 3단블록 위 돌기가 판과 빨간 막대 구멍으로 들어가요."
TOP14 = s14.recv("25프레임", np.eye(3), {_h25(_c, _r): (BLK13[_i], _p) for _i, _c in enumerate((1, 5)) for _r, _p in ((1, "p4"), (2, "p3"))}, dir=[0, 1, 0], joinOrder=2)
RED14 = s14.recv("15프레임", np.eye(3), {"h%d" % _c: (BLK13[_i], "p5") for _i, _c in enumerate((1, 5))}, dir=[0, 1, 0], joinOrder=3)   # 책 14: 빨간 15프레임은 검은 판보다 한 단 더 위에 떠 있다
TOP14.extra["skipMates"] = ["3단블록.p4"]   # 교재 14는 블록 위 돌기 중 가운데 p4(판 줄1)에는 링만 있고 화살표가 없다(바깥 p3·p5 만)
A.steps[13].cam = (0.64, 0.78, False, None, None, None); A.steps[13].camSrc = "fit"   # 14_axes.json mkfit3d 블록 위 돌기 링 6 + 13번 판 구멍 4, 평균 0.56px(10점)

# ── 15 ── 교재 84쪽 15 (2026-12-07 — 창고 3 새 조립: 135도 프레임 둘이 같은 자세로 떨어져 그려진다(책이 두 개를 따로 그림). 프레임마다 긴 팔 끝 구멍 h9·h7 에 리벳 둘, 짧은 팔 끝 구멍 h1·h2 에 리벳 둘을 낀 2단블록이 옆(구멍 열린 면 쪽)에서 들어간다. 리벳 8 · 링 4/프레임)
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 135도 프레임 둘(같은 모양)의 긴 팔 끝 구멍에 리벳 둘씩을 꽂고, 짧은 팔 끝 두 구멍에는 2단블록을 옆에서 끼워요(13~16번은 두 벌 만들기)."
s15.kw["hideMade"] = {str(_i): "1~14번(창고 1·2·3 앞 조립)" for _i in range(1, 15)}   # 창고 3 이어지는 번호도 앞 부품은 계속 숨긴다
R_FA = np.array([[0.0, 1.0, 0.0], [0.0, 0.0, -1.0], [-1.0, 0.0, 0.0]])    # 135도 프레임: local x(긴 팔 끝 h9 쪽)→−Z, y(구멍 열린 면)→+X, z→−Y(짧은 팔이 위로 꺾임)
R_RV15 = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])   # 리벳: local y(p2)→−X(구멍 안으로), p1 이 +X 로 나온다(책: 리벳·블록이 카메라 쪽 위로 솟는다)
_c45 = 1 / np.sqrt(2)
R_BK15 = np.column_stack([[0.0, -_c45, -_c45], [1.0, 0.0, 0.0], [0.0, -_c45, _c45]])   # 2단블록: local x→(0,−1,−1)/√2(프레임 h1→h2 방향), y→+X, z→(0,−1,1)/√2
_RY180_15 = np.array([[-1.0, 0, 0], [0, 1.0, 0], [0, 0, -1.0]])   # Y(세로)축 180°
FR15, RV15, BK15 = [], [], []
for _k in range(2):
    _M = np.eye(3) if _k == 0 else _RY180_15   # 책 15: 두 팔은 x 거울쌍 — 프레임은 두께면 대칭이라 둘 다 같은 자세 R_FA(긴 팔 −Z, 짧은 팔 위, 같은 V 모양)이고, 둘째 팔의 리벳·블록만 반대쪽(−X)으로 나온다(리벳·블록 자세 = 첫째에 Y축 180°, det=+1)
    if _k == 0: _f = s15.place("135도 프레임", R_FA, (0, partlib.get("135도 프레임")["size"][2] / 2, 0))   # 창고 3 새 조립의 첫 부품(앞 부품 없음)
    else: _f = s15.place_next("135도 프레임", R_FA, "h1", FR15[0], "h1", (170.0, 0, 0))   # 첫째 팔 오른쪽(+X)에 거울쌍으로(결합 전 서로 마주 본다, 화면 중심이 원점 ±100 안)
    FR15.append(_f)
    _long = [s15.attach("리벳", _M @ R_RV15, {"p2": (_f, _h)}, rivet=True) for _h in ("h9", "h7")]
    _short = [s15.attach("리벳", _M @ R_RV15, {"p2": (_f, _h)}, rivet=True) for _h in ("h1", "h2")]
    for _r in _long + _short: _r.extra["joinOrder"] = 1
    for _r in _long: _r.extra["openEnd"] = True   # 긴 팔 리벳은 바깥 끝이 열린 채(16번에서 상자 블록이 받는다) — 이 번호에서는 한쪽 끝만 구멍에 든다
    _b = s15.recv("2단블록", R_BK15 if _k == 0 else R_BK15 @ np.diag([1.0, -1.0, -1.0]), {"h1": (_short[0], "p1"), "h2": (_short[1], "p1")}, dir=[1, 0, 0] if _k == 0 else [-1, 0, 0], joinOrder=2, faceFromHole=True)
    RV15.append(_long + _short); BK15.append(_b)
A.steps[14].cam = (-0.96, 0.74, False, None, None, None); A.steps[14].camSrc = "fit"   # 15_axes.json mkfit3d 프레임 구멍 4점 1.11px(거울 해는 땅 밑이라 위에서 보는 해)

# ── 16 ── 교재 84쪽 16 (2026-12-07 — 창고 3: 13~14번 상자(판 둘+블록 둘)를 가운데 두고 15번 팔 둘이 양옆(±X)에서 긴 팔 끝 리벳 둘씩(결합 전)으로 끝 블록 옆 구멍 h1·h3 에 합쳐진다. 링 4 · 화살표 4. 팔 둘은 상자 가운데 면(x=0)을 사이에 둔 거울쌍 — 프레임·블록은 앞뒤가 같아 자세 R 그대로, 리벳만 Y축 180°)
s16 = SKEL[15]; s16.kw.pop("noPart", None); s16.kw["madeNoPart"] = True   # 새 부품 없는 합치는 번호
s16.note = "[교재 16] 13~14번에서 만든 상자 양옆에서, 15번에서 만든 팔 둘의 긴 팔 끝 리벳 둘씩을 상자 끝 블록 옆 구멍에 끼워요(13~16번은 두 벌 만들기)."
s16.kw["hideMade"] = {str(_i): "1~12번(창고 1·2·3 앞 조립)" for _i in range(1, 13)}   # 창고 3 이어지는 번호 — 12번까지만 숨기고 13~15번은 보인다
_ARM16 = [[FR15[_k]] + RV15[_k] + [BK15[_k]] for _k in range(2)]   # 팔 = 프레임 + 리벳 4(긴 팔 h9·h7, 짧은 팔 h1·h2) + 2단블록
_RY180 = np.array([[-1.0, 0, 0], [0, 1.0, 0], [0, 0, -1.0]])   # Y(세로)축 180°
_pv16 = np.array(FR15[1].p, float).copy()
_sv16 = [_q.p.copy() for _q in _ARM16[1]]
_prot16 = [np.diag([1.0, 1.0, -1.0]) @ (np.array(_q.p, float) - _pv16) + _pv16 for _q in _ARM16[1]]   # 가까운 팔(+X 끝): 15번에서 긴 팔이 −Z 인데 16번 최종은 +Z — 프레임 가운데 둘레 z 뒤집은 위치(리벳·블록은 15번에서 이미 −X 로 나오는 최종 방향이라 x 는 그대로)
for _q, _pp in zip(_ARM16[1], _prot16): _q.p = _pp
def _face_shift16(_rv, _blk, _h):   # 리벳으로 프레임과 블록을 잇는 곳은 두 부품이 딱 붙는다(규칙 8, asmlib.recv): 리벳 가운데(= 프레임 면)가 블록 구멍 입구 면에 닿는다 — 연결점에서 계산
    _d = np.array(_rv.peg("p1")["dir"], float); _hh = _blk.hole(_h)
    return (np.array(_hh["pos"], float) - _d * float(_hh["len"]) / 2) - np.array(_rv.p, float)
_sh16 = _face_shift16(RV15[1][0], BLK13[1], "h3")   # 긴 팔 끝 리벳 h9 가 +X 끝 블록 구멍 h3(z +5)에
assert np.linalg.norm(_face_shift16(RV15[1][1], BLK13[1], "h1") - _sh16) < 1.0, ("리벳 h7 이 블록 구멍 h1 에 안 맞음", _sh16)
_fin16 = [np.array(_q.p, float) + _sh16 for _q in _ARM16[1]]   # 가까운 팔 부품마다 제자리
for _q, _p0 in zip(_ARM16[1], _sv16): _q.p = _p0
for _k, _arm in enumerate(_ARM16):   # k=0 먼 팔(−X 끝): 가까운 팔의 거울(x=0) — 프레임·블록은 앞뒤가 같아 가까운 팔과 같은 자세, 리벳은 15번 자세 그대로(p1 이 +X)
    _kk = 1 - _k
    for _i, _q in enumerate(_arm):
        _t = _fin16[_i] if _k == 1 else np.array([-_fin16[_i][0], _fin16[_i][1], _fin16[_i][2]])
        _riv = _q.name.startswith("리벳")
        _Rr = (_RY180 if _i == 0 else (np.eye(3) if _riv else _RY180 @ R_BK15 @ np.diag([1.0, -1.0, -1.0]) @ R_BK15.T)) if _k == 1 else (np.eye(3) if _riv else _RY180)   # 가까운 팔은 프레임만 180°·블록은 15번 자세에서 최종 자세로(리벳은 15번에서 이미 최종 방향)
        _pv = np.array(_q.p, float).copy()   # 부품마다 제자리 회전 + 이동(위치는 _t 로 정해짐)
        _sh = _t - np.array(_q.p, float)
        s16.move_made(A.group("팔 %d(15번)" % (_k + 1), [_q]), _Rr, pivot=_pv, shift=tuple(float(_v) for _v in _sh),
                      dir=[-1, 0, 0] if _k == 0 else [1, 0, 0], group="vk16arm%d" % (_k + 1), noGuide=not (_riv and _i in (1, 2)))
        if _riv and _i in (1, 2):   # 긴 팔 리벳 p1 → 끝 블록 구멍 입구(화살표 4)
            s16.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["marks"] = join_marks(_q, [BLK13[_k]])
A.steps[15].cam = (2.15, 1.00, False, None, None, None); A.steps[15].camSrc = "fit"   # 16_axes.json mkfit3d 상자 위 15프레임 구멍 5·검은 판 구멍 2·끝 블록 링 2 점 평균 1.90px(fov 25)
# 13~16번 "2개 만들기" 둘째 벌: 새로 만들지 않고 복사해 창고 4 에 보관한다(17번에서 꺼낸다). 옮겨진 부품은 옮긴 뒤 자세로 복사한다.
_g1316 = [_q for _q in A.parts if _q.step.index in (13, 14, 15)]
_bases16 = {id(_q): _q._base for _q in _g1316}
for _q in _g1316: _q._base = None
_g1316c = s16.copy_to_slot(Group("13~16번 한 벌", _g1316), 4, "13~16번 둘째 벌", until=17)
for _q in _g1316: _q._base = _bases16[id(_q)]

# ── 17 ── 교재 84쪽 17 (2026-12-07 — "12 + 16": 창고 2 의 12번 조립(515프레임 판 + 15프레임 + 2단블록 둘)에 16번 둘째 벌(창고 4 복사본: 상자+팔 둘)을 뒤집어 얹는다. 상자는 판 왼쪽 끝(칸 낮은 쪽) 밖으로 걸치고, 팔 끝 2단블록 둘이 아래로 선 돌기 두 쌍을 판 칸3·4 줄1 / 줄5 구멍에 낸다. 링 4)
#   자세: 팔 끝 블록 돌기는 45° 기울어 있어 그 쌍을 곧게 아래로 세우는 45° 배수 회전 Ry(270°)·Rx(315°) 하나뿐이 상자가 판 위·왼쪽 끝 밖에 오는 해다(전수 검색, 네 돌기가 판 구멍 네 개에 0.0mm). 위치는 돌기 → 판 구멍 결합에서 계산.
s17 = SKEL[16]; s17.kw.pop("noPart", None); s17.kw["madeNoPart"] = True   # 새 부품 없는 합치는 번호
s17.note = "[교재 17] 12번에서 만든 515프레임 판 조립에, 16번에서 하나 더 만든 상자+팔 한 벌(둘째 벌)을 뒤집어 팔 끝 2단블록 돌기 두 쌍이 판 칸3·4 줄1·줄5 구멍으로 들어가게 합쳐요(상자는 판 왼쪽 끝 밖으로 걸쳐요)."
s17.kw["hideMade"] = {str(_i): "첫째 벌·앞 조립(창고 1·3)" for _i in list(range(1, 12)) + [13, 14, 15]}   # 12번(판 조립)만 보이고, 16번 뒤 창고 4 에 둔 둘째 벌 복사본(16번 부품)이 내려온다
_R17 = np.array([[0.0, 0.0, -1.0], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0]]) @ np.array([[1.0, 0.0, 0.0], [0.0, np.cos(np.radians(315)), -np.sin(np.radians(315))], [0.0, np.sin(np.radians(315)), np.cos(np.radians(315))]])   # Ry(270°)·Rx(315°)
_cb17 = [_g1316c.parts[_g1316.index(BK15[_k])] for _k in (0, 1)]   # 복사본 팔 끝 2단블록: 0 = 먼 팔(−X 끝) → 판 줄1, 1 = 가까운 팔(+X 끝) → 판 줄5
_pp17, _tt17 = [], []
for _k, _row in ((0, 1), (1, 5)):
    _dn = [_c for _c in _cb17[_k].conn["pegs"] if np.allclose(_R17 @ np.array(_cb17[_k].world("peg", _c)["dir"], float), [0, -1, 0], atol=1e-3)]   # 회전 뒤 아래를 보는 돌기(둘)
    _dn.sort(key=lambda _c: float((_R17 @ np.array(_cb17[_k].world("peg", _c)["pos"], float))[0]))   # 칸 낮은 쪽 돌기 → 칸3, 다음 → 칸4
    assert len(_dn) == 2, ("아래를 보는 돌기가 둘이 아님", _k, [_c["id"] for _c in _dn])
    for _j, _c in enumerate(_dn):
        _pp17.append(_R17 @ np.array(_cb17[_k].world("peg", _c)["pos"], float)); _tt17.append(np.array(P515.hole(_h515(3 + _j, _row))["pos"], float))
_sh17 = np.mean(np.array(_tt17) - np.array(_pp17), axis=0)
assert np.abs(np.array(_tt17) - np.array(_pp17) - _sh17).max() < 1.0, "돌기 네 개가 판 구멍 네 개에 안 맞음"
import hovercheck
s17.move_made(Group("13~16번 둘째 벌(창고 4 복사)", list(_g1316c.parts)), _R17, pivot=np.zeros(3), shift=tuple(float(_v) for _v in _sh17), dir=[0, 1, 0], hover=hovercheck.HOVER, group="mm17box", marks="auto")
A.steps[16].cam = (0.64, 0.73, False, None, None, None); A.steps[16].camSrc = "fit"   # 17_axes.json axes_fit 판 격자 P 0.76px(75점, roll 0.5°)

# ── 18 ── 교재 84쪽 18 (2026-12-07 — "16 + 17": 17번 결과(판 왼쪽에 첫 벌) 위 오른쪽에서 둘째 벌(16번 상자+팔 둘)이 내려온다. 링 4(판 칸12·13 줄1·줄5) · 화살표 4)
#   자세: 17번 세트와 같은 방법 — 45° 배수 회전 전수 검색에서 팔 끝 블록 돌기 쌍이 곧게 아래로 서고 네 돌기가 판 구멍 칸12·13 줄1·5 에 0.0mm 로 맞고 상자가 판 위·오른쪽 끝 밖에 오는 해는 Ry(90°)·Rx(315°) 하나(17번 자세를 판 세로축 둘레로 180° 돌린 것).
s18 = SKEL[17]; s18.kw.pop("noPart", None); s18.kw["madeNoPart"] = True   # 새 부품 없는 합치는 번호
s18.note = "[교재 18] 17번에서 만든 판 조립(왼쪽 끝에 상자+팔 한 벌)에, 16번에서 만든 상자+팔 한 벌을 뒤집어 팔 끝 2단블록 돌기 두 쌍이 판 칸12·13 줄1·줄5 구멍으로 들어가게 합쳐요(상자는 판 오른쪽 끝 밖으로 걸쳐요)."
s18.kw["hideMade"] = {str(_i): "앞 조립(창고 1)" for _i in range(1, 12)}   # 12번 판 조립·17번 첫째 벌(복사본)은 보이고 13·14·15번 원본이 내려온다
_R18 = np.array([[0.0, 0.0, 1.0], [0.0, 1.0, 0.0], [-1.0, 0.0, 0.0]]) @ np.array([[1.0, 0.0, 0.0], [0.0, np.cos(np.radians(315)), -np.sin(np.radians(315))], [0.0, np.sin(np.radians(315)), np.cos(np.radians(315))]])   # Ry(90°)·Rx(315°)
_cb18 = [_g1316[_g1316.index(BK15[_k])] for _k in (0, 1)]   # 팔 끝 2단블록: 0 = 먼 팔(−X 끝) → 판 줄5, 1 = 가까운 팔(+X 끝) → 판 줄1
_pp18, _tt18 = [], []
for _k, _row in ((0, 5), (1, 1)):
    _dn = [_c for _c in _cb18[_k].conn["pegs"] if np.allclose(_R18 @ np.array(_cb18[_k].world("peg", _c)["dir"], float), [0, -1, 0], atol=1e-3)]
    _dn.sort(key=lambda _c: float((_R18 @ np.array(_cb18[_k].world("peg", _c)["pos"], float))[0]))   # 칸 낮은 쪽 돌기 → 칸12, 다음 → 칸13
    assert len(_dn) == 2, ("아래를 보는 돌기가 둘이 아님", _k, [_c["id"] for _c in _dn])
    for _j, _c in enumerate(_dn):
        _pp18.append(_R18 @ np.array(_cb18[_k].world("peg", _c)["pos"], float)); _tt18.append(np.array(P515.hole(_h515(12 + _j, _row))["pos"], float))
_sh18 = np.mean(np.array(_tt18) - np.array(_pp18), axis=0)
assert np.abs(np.array(_tt18) - np.array(_pp18) - _sh18).max() < 1.0, "돌기 네 개가 판 구멍 네 개에 안 맞음"
s18.move_made(Group("13~16번 첫째 벌", list(_g1316)), _R18, pivot=np.zeros(3), shift=tuple(float(_v) for _v in _sh18), dir=[0, 1, 0], hover=hovercheck.HOVER, group="mm18box", marks="auto")
A.steps[17].cam = (-0.81, 0.84, False, None, None, None); A.steps[17].camSrc = "fit"   # 18_axes.json axes_fit 판 격자 P 1.21px(75점, roll 1.2°), 칸 +X·줄 +Z — 거울 해 θ 2.42 는 11px 라 버림

# ── 19 ── 교재 84쪽 19 (2026-12-07 — 18번 판 조립 양 끝 팔 끝 2단블록 넷의 위로 선 돌기 두 개마다 2열브라켓이 위에서 내려앉는다(결합 전). 브라켓 가로판(눕는 짧은 팔) 구멍 한 줄 둘이 블록 돌기 둘을 받고, 벽(긴 팔)은 상자 쪽 바깥으로 선다. 링 8 · 화살표 4쌍)
#   자세·구멍: 눕는 쪽 구멍 h5~h8(dir z → 위), 돌기 쌍 간격 10mm 와 맞는 구멍 쌍 = 로컬 y 로 10mm 떨어진 (h5,h7)·(h6,h8). 벽 방향은 블록 상자 쪽(첫째 벌 −X, 둘째 벌 +X), 구멍 줄은 블록 z 쪽(판 가운데에서 먼 줄) — 나머지 구멍 줄이 판 가운데 쪽으로 빈다.
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 18번에서 만든 판 양 끝 팔 끝 2단블록 넷에, 2열브라켓 넷을 위에서 끼워요(블록 위로 선 돌기 두 개씩, 브라켓 벽은 상자 쪽으로 서요)."
s19.kw["hideMade"] = {str(_i): "앞 조립(창고 1)" for _i in range(1, 12)}
_UP19 = [(_q, _sgn) for _q, _sgn in ((_cb17[0], -1), (_cb17[1], -1), (_cb18[0], 1), (_cb18[1], 1))]   # (블록, 벽 쪽 부호: 첫째 벌 −X, 둘째 벌 +X)
_BR19 = []
for _q, _w in _UP19:
    _ups = [_c for _c in _q.conn["pegs"] if _q.world("peg", _c)["dir"][1] > 0.9]
    assert len(_ups) == 2, ("위로 선 돌기가 둘이 아님", _q.name)
    _ups.sort(key=lambda _c: float(_q.world("peg", _c)["pos"][0]))
    _bz = float(_q.world("peg", _ups[0])["pos"][2])
    _ly = np.array([1.0 if _w < 0 else -1.0, 0, 0])   # 로컬 y 가 가리키는 세계 방향(벽 = 로컬 y −10 쪽이 바깥)
    _lz = np.array([0.0, 1.0, 0.0]); _lx = np.cross(_ly, _lz)
    _Rb = np.stack([_lx, _ly, _lz], axis=1)   # 로컬 z → 위(구멍 dir), 로컬 y → ±X
    _cand = {"h5": ([-5, -2.5, -12.5]), "h6": ([5, -2.5, -12.5]), "h7": ([-5, 7.5, -12.5]), "h8": ([5, 7.5, -12.5])}
    _pick = None
    for _pr in (("h5", "h7"), ("h6", "h8")):
        _o = [_Rb @ np.array(_cand[_h], float) for _h in _pr]
        if np.sign(_o[0][2]) == np.sign(_bz) and abs(_o[0][2]) > 1:
            _pick = sorted(zip(_pr, _o), key=lambda _t: float(_t[1][0]))
    assert _pick, ("구멍 줄을 못 고름", _q.name)
    _BR19.append(s19.recv("2열브라켓", _Rb, {_pick[0][0]: (_q, _ups[0]["id"]), _pick[1][0]: (_q, _ups[1]["id"])}, hostPose=True))
A.steps[18].cam = (-0.40, 0.77, False, None, None, None); A.steps[18].camSrc = "fit"   # 19_axes.json mkfit3d 빨간 막대 구멍 5·블록 돌기 링 6·판 구멍 6 점 평균 2.39px(fov 45)

# ── 20 ── 교재 85쪽 20 (2026-12-07 — 창고 3 새 조립(20~23번 2개 만들기 한 벌): 315프레임 검은 판(15칸×3줄, 구멍 위) 앞 줄(줄3) 칸7·9 구멍에 리벳 둘이 결합 전으로 서고, 그 위에 35프레임 작은 판이 긴 쪽(5칸)을 −Z 로 뻗어 끝 칸 줄1·3 구멍으로 받는다. 8볼트가 작은 판 칸3 줄2 구멍으로 내려가 긴 판 칸8 줄1 구멍으로, 너트가 판 아래에서 받는다. 링 6)
#   책 링 6개(격자 20_L.json holefit 어두운판 0.23px 28구멍): 긴 판 앞 줄 칸7·9(리벳 밑), 줄1 칸8(노란, 볼트·너트). 315프레임 구멍 id h = (칸-1)*3 + 줄, 35프레임 h = (칸-1)*3 + 줄(칸 5 · 줄 3).
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] 검은 긴 판(315프레임) 앞 줄에 리벳 둘을 세우고 작은 판(35프레임)을 얹은 뒤, 8볼트를 위에서 끼우고 너트를 아래에서 조여요(20~23번은 두 벌 만들기)."
s20.kw["hideMade"] = {str(_i): "1~19번(창고 1·2·3)" for _i in range(1, 20)}
P315_20 = s20.place("315프레임", np.eye(3), (0, 2.5, 0))   # 창고 3 새 조립의 첫 부품(앞 부품 없음)
RV20 = [s20.attach("리벳", np.eye(3), {"p1": (P315_20, "h%d" % ((_c - 1) * 3 + 3))}, rivet=True) for _c in (7, 9)]   # 리벳은 결합 전(G1)
for _r in RV20: _r.extra["joinOrder"] = 1
R_35_20 = np.array([[0.0, 0.0, 1.0], [0.0, 1.0, 0.0], [-1.0, 0.0, 0.0]])   # 35프레임: local x(5칸) → −Z, local z(3줄) → +X
P35_20 = s20.recv("35프레임", R_35_20, {"h1": (RV20[0], "p2"), "h3": (RV20[1], "p2")}, dir=[0, 1, 0]); P35_20.extra["joinOrder"] = 2   # 끝 칸1 줄1·줄3 이 리벳 위 끝을 받는다
BOLT20 = s20.attach("8볼트", np.eye(3), {"p1": (P35_20, "h8")}); BOLT20.extra["joinOrder"] = 3; BOLT20.extra["pegDepth"] = BOLT20.conn["pegs"][0]["len"]   # 작은 판 칸3 줄2
NUT20 = s20.attach("너트", np.eye(3), {"p1": (P315_20, "h22")}); NUT20.extra["joinOrder"] = 3   # 긴 판 칸8 줄1
A.steps[19].cam = (-0.31, 0.84, False, None, None, None); A.steps[19].camSrc = "fit"   # 20_axes.json axes_fit 긴 판 격자 L 0.82px(45점)

# ── 21 ── 교재 85쪽 21 (2026-12-07 — 창고 3: 20번 조립은 그대로 두고, 작은 판(35프레임)이 긴 판 뒤(−Z)로 나온 끝 칸 칸4·칸5 의 줄1·줄3 구멍 네 개 아래에 리벳 넷이 결합 전으로 서고, 29프레임 검은 판 둘이 한 칸 비워 한 줄로 리벳 아래에서 받는다. 링 8 · 화살표 4)
#   책 링 8개(격자 21_A·21_B.json holefit 어두운판 0.12·0.44px): 29프레임(2줄×9칸) A 칸9 줄1·2 / B 칸1 줄1·2 가 리벳 밑, 위 작은 판 칸4·5 의 줄3(A 쪽)·줄1(B 쪽) 이 리벳 위 끝. 두 판은 같은 자세(Y축 180° — 칸 −X, 줄 −Z), 29프레임 구멍 id h = 2*(칸-1)+줄, 35프레임 h = (칸-1)*3+줄.
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 21] 20번 조립의 작은 판이 긴 판 뒤로 나온 구멍 네 개 아래에 리벳 넷을 세우고, 검은 29프레임 판 둘이 한 칸 띄워 받아요(20~23번은 두 벌 만들기)."
s21.kw["hideMade"] = {str(_i): "1~19번(창고 1·2·3)" for _i in range(1, 20)}   # 20번(같은 창고 3 조립)은 보인다
R_29_21 = np.array([[-1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, -1.0]])   # 29프레임: local x(9칸) → −X, local z(2줄) → −Z
_h35 = lambda c, r: "h%d" % ((c - 1) * 3 + r)
RV21 = [s21.attach("리벳", np.eye(3), {"p2": (P35_20, _h35(_c, _r))}, rivet=True) for _r in (1, 3) for _c in (4, 5)]   # 줄1 → 29프레임 B(−X 쪽), 줄3 → A(+X 쪽), 칸4 → 29 줄1, 칸5 → 29 줄2
for _r in RV21: _r.extra["joinOrder"] = 1
PB21 = s21.recv("29프레임", R_29_21, {"h1": (RV21[0], "p1"), "h2": (RV21[1], "p1")}, dir=[0, -1, 0])   # B: 칸1 줄1·2
PA21 = s21.recv("29프레임", R_29_21, {"h17": (RV21[2], "p1"), "h18": (RV21[3], "p1")}, dir=[0, -1, 0])   # A: 칸9 줄1·2
for _pl in (PA21, PB21): _pl.extra["joinOrder"] = 2
A.steps[20].cam = (2.88, 0.63, False, None, None, None); A.steps[20].camSrc = "fit"   # 21_axes.json axes_fit 29프레임 A 격자 0.32px(18점)

# ── 22 ── 교재 85쪽 22 (2026-12-07 — 창고 3: 21번 조립(315프레임 + 작은 판 + 검은 29프레임 둘) 위 양 끝에 리벳 네 개씩이 결합 전으로 서고, 90도 프레임(L자) 둘이 위에서 내려온다. 링 16 · 화살표 8)
#   책 링 16개: 리벳 밑 8(끝마다 315프레임 둘 + 검은 판 둘), 프레임 구멍 8(끝마다 모서리·긴 팔 둘·짧은 팔 끝, 가운데 큰 구멍 h4 는 링 없음). 모서리 h1 은 검은 판 앞줄(줄1)에, 긴 팔 h2·h3 는 315프레임 줄1·2 에, 짧은 팔 끝 h5 는 검은 판 줄1 에 선다.
#   +X 쪽: 315프레임 칸14(줄1·2)·29프레임 A 칸4(줄1, 모서리)·칸2(줄1, 끝) / −X 쪽: 315프레임 칸2(줄1·2)·29프레임 B 칸6(줄1, 모서리)·칸8(줄1, 끝). 315프레임 h=(칸-1)*3+줄, 29프레임 h=2*(칸-1)+줄.
s22 = SKEL[21]; s22.kw.pop("noPart", None)
s22.note = "[교재 22] 21번 조립 양 끝에 리벳 네 개씩을 세우고 90도 프레임(L자) 둘을 위에서 얹어요(20~23번은 두 벌 만들기)."
RV22A = [s22.attach("리벳", np.eye(3), {"돌기면 -y 1": (_pl, _h)}, rivet=True) for _pl, _h in ((PA21, "h7"), (P315_20, "h40"), (P315_20, "h41"), (PA21, "h3"))]   # +X 쪽: 모서리·긴 팔 둘·짧은 팔 끝
RV22B = [s22.attach("리벳", np.eye(3), {"돌기면 -y 1": (_pl, _h)}, rivet=True) for _pl, _h in ((PB21, "h11"), (P315_20, "h4"), (P315_20, "h5"), (PB21, "h15"))]   # −X 쪽
for _r in RV22A + RV22B: _r.extra["joinOrder"] = 1
R_FR_22A = np.eye(3)                                                  # 90도 프레임 +X 쪽: 모서리 h1, 긴 팔 h2·h3 → +Z, 짧은 팔 h4·h5 → +X
R_FR_22B = np.array([[-1.0, 0.0, 0.0], [0.0, -1.0, 0.0], [0.0, 0.0, 1.0]])   # −X 쪽: z축 180°(뒤집어 놓음) — 짧은 팔 → −X
FR22A = s22.recv("90도 프레임", R_FR_22A, {"h1": (RV22A[0], "p2"), "h2": (RV22A[1], "p2"), "h3": (RV22A[2], "p2"), "h5": (RV22A[3], "p2")})
FR22B = s22.recv("90도 프레임", R_FR_22B, {"h1": (RV22B[0], "p2"), "h2": (RV22B[1], "p2"), "h3": (RV22B[2], "p2"), "h5": (RV22B[3], "p2")})
for _fr in (FR22A, FR22B): _fr.extra["joinOrder"] = 2
A.steps[21].cam = (2.64, 0.70, False, None, None, None); A.steps[21].camSrc = "fit"   # 22_axes.json mkfit3d 검은 29프레임 A·B 구멍 36점 평균 0.42px(fov 40)

# ── 23 ── 교재 85쪽 23 (2026-12-07 — 창고 3 "22 뒤집기": 20~22번 조립을 z축 둘레 180° 로 뒤집어 놓고(바닥은 그대로), 작은 판(35프레임) 칸5 줄2 구멍에 리벳 하나가 결합 전으로 서고 그 위로 흰 115프레임이 −Z 로 길게 걸쳐 칸5(h2)로 받고 8볼트가 막대 h1 → 작은 판 칸4 줄2 로, 너트가 아래에서 받는다. 링 5)
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 20~22번 조립을 뒤집어 놓고, 작은 판 구멍에 리벳을 세운 뒤 긴 115프레임 막대를 얹어 8볼트·너트로 조여요(20~23번은 두 벌 만들기)."
_g2022 = A.group("20~22번 조립(뒤집기)", [_q for _q in A.parts if _q.step.index in (20, 21, 22)])
_ylo23 = min(float(_q.p[1]) - float(np.abs(_q.R[1]) @ (np.array((_q.conn or {}).get("size") or [0, 0, 0], float) / 2)) for _q in _g2022.parts)
_yhi23 = max(float(_q.p[1]) + float(np.abs(_q.R[1]) @ (np.array((_q.conn or {}).get("size") or [0, 0, 0], float) / 2)) for _q in _g2022.parts)
_RF23 = np.diag([-1.0, -1.0, 1.0])   # z축 둘레 180°
s23.move_made(_g2022, _RF23, pivot=np.array([0.0, (_ylo23 + _yhi23) / 2, 0.0]), shift=(0, 0, 0), dir=[0, 1, 0], hover=0.01, group="mm23flip", noGuide=True)   # 바닥(최저점)은 그대로
RV23 = s23.attach("리벳", np.eye(3), {"p1": (P35_20, "h14")}, rivet=True, hostPose=True); RV23.extra["joinOrder"] = 1   # 작은 판 칸5 줄2
BAR23 = s23.recv("115프레임", R_35_20, {"h2": (RV23, "p2")}, dir=[0, 1, 0], hostPose=True); BAR23.extra["joinOrder"] = 2   # 막대 칸2 구멍이 리벳 위 끝을 받는다
BOLT23 = s23.attach("8볼트", np.eye(3), {"p1": (BAR23, "h1")}, hostPose=True); BOLT23.extra["joinOrder"] = 3; BOLT23.extra["pegDepth"] = BOLT23.conn["pegs"][0]["len"]   # 막대 칸1 → 작은 판 칸4 줄2
NUT23 = s23.attach("너트", np.eye(3), {"p1": (P35_20, "h11")}, hostPose=True); NUT23.extra["joinOrder"] = 3   # 작은 판 칸4 줄2 아래
A.steps[22].cam = (-2.50, 0.84, False, None, None, None); A.steps[22].camSrc = "fit"   # 23_axes.json mkfit3d 뒤집은 조립 리벳 머리 14점 평균 1.07px(fov 38, 거울 해 16px)
# 20~23번 "2개 만들기" 둘째 벌: 새로 만들지 않고 복사해 창고 4 에 보관한다(25번에서 꺼낸다). 옮겨진 부품은 옮긴 뒤 자세로 복사한다.
_g2023 = [_q for _q in A.parts if _q.step.index in (20, 21, 22, 23)]
_bases23 = {id(_q): _q._base for _q in _g2023}
for _q in _g2023: _q._base = None
_g2023c = s23.copy_to_slot(Group("20~23번 한 벌", _g2023), 4, "20~23번 둘째 벌", until=25)
for _q in _g2023: _q._base = _bases23[id(_q)]

# ── 24 ── 교재 85쪽 24 ("19 + 23", 2026-12-07 — 창고 2: 19번 판 조립(앞 팔 둘 + 가운데 빨간 막대 2단블록) 앞(+Z)에 23번 옆판 한 벌(창고 3 첫 벌)이 세워져 걸린다. 리벳 둘이 앞 팔 프레임 끝 구멍 h4 에 결합 전으로 서고, 판 맨 아래 줄(315프레임 줄3) 칸 양 끝·가운데 구멍 셋이 리벳 둘 + 가운데 2단블록 앞 돌기를 받는다. 링 3 · 화살표 3)
#   자세: 옆판의 위쪽(리벳·작은 판 쪽)이 +Z(카메라 쪽)을 보고 막대가 곧게 위(+Y)로 선다 = Rx(+90°). 위치는 리벳 p2·2단블록 돌기 → 판 구멍 결합(recv_shift)에서 계산.
s24 = SKEL[23]; s24.kw.pop("noPart", None); s24.kw["madeNoPart"] = True   # 리벳만 새 부품 — 옆판은 앞 번호 부품을 옮겨 합친다
s24.note = "[교재 24] 19번 판 조립 앞쪽에 23번 옆판(막대가 위로 선 판)을 세워 걸어요: 앞 팔 끝 구멍 둘에 리벳을 꽂고, 가운데 2단블록 돌기와 함께 판 맨 아래 줄 구멍 셋에 끼워요."
import asmlib as _al
_fr24 = [(_q, _h["id"]) for _q in A.parts if _q.name.startswith("135도 프레임") for _h in _q.conn["holes"] if abs(float(_q.world("hole", _h)["pos"][2]) - 27.5) < 0.6 and abs(float(_q.world("hole", _h)["pos"][1]) - 10) < 0.6 and abs(abs(float(_q.world("hole", _h)["pos"][0])) - 70) < 0.6]   # 앞 팔(+Z) 프레임 끝 구멍 둘(x ±70, y 10)
assert len(_fr24) == 2, [(_q.name, _i) for _q, _i in _fr24]
_fr24.sort(key=lambda _t: float(_t[0].hole(_t[1])["pos"][0]))   # [−X 쪽, +X 쪽]
_R_RV24 = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, 1.0, 0.0]])   # 리벳 p1 → −Z(프레임 구멍으로), p2 → +Z(판 쪽)
RV24 = [s24.attach("리벳", _R_RV24, {"p1": (_q, _i)}, rivet=True, hostPose=True) for _q, _i in _fr24]
for _r in RV24: _r.extra["joinOrder"] = 1
_mid24 = [_q for _q in A.parts if _q.step.index == 12 and _q.name.startswith("2단블록") and abs(float(_q.peg("p1")["pos"][2]) - 27.5) < 0.6][0]   # 12번 가운데 2단블록의 앞(+Z) 돌기 p1
_R24 = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, 1.0, 0.0]])   # 옆판: Rx(+90°) — 위쪽 면이 +Z, 막대(−Z 쪽)가 +Y
_g24 = Group("20~23번 옆판 한 벌", list(_g2023))
s24.move_made(_g24, _R24, pivot=np.zeros(3), shift=(0, 0, 0), dir=[0, 0, 1], hover=hovercheck.HOVER, group="mm24side", noGuide=True)   # 먼저 세운 자세만(자리는 아래에서 계산)
_pl24 = P315_20
_hs24 = sorted([_h["id"] for _h in _pl24.conn["holes"] if int(_h["id"][1:]) % 3 == 0], key=lambda _i: float(_pl24.hole(_i)["pos"][0]))   # 줄3(맨 아래 줄) 구멍을 x 순으로
assert abs(float(_pl24.hole(_hs24[0])["dir"][2])) > 0.9, "판 구멍 축이 Z 가 아님"
_lo24 = min(float(_pl24.hole(_i)["pos"][1]) for _i in (_h["id"] for _h in _pl24.conn["holes"]))   # 가장 낮은 줄(맨 아래 줄)의 y
_hs24 = [_i for _i in _hs24 if abs(float(_pl24.hole(_i)["pos"][1]) - _lo24) < 0.6]
assert len(_hs24) == 15, len(_hs24)
def _pick24(_x): return min(_hs24, key=lambda _i: abs(float(_pl24.hole(_i)["pos"][0]) - _x))
_sh24 = [_al.recv_shift(_pl24, _pick24(float(_r.peg("p2")["pos"][0])), _r, "p2") for _r in RV24]
_shm24 = _al.recv_shift(_pl24, _pick24(float(_mid24.peg("p1")["pos"][0])), _mid24, "p1")
assert np.abs(np.array(_sh24) - _sh24[0]).max() < 0.5, "리벳 둘이 판 구멍 둘에 같은 자리로 안 앉음"
_sh24 = np.array(_sh24[0], float)   # 구멍 가운데 x·y 는 recv_shift 에서
_ext24 = float(np.abs(_pl24.R[2]) @ (np.array(_pl24.conn["size"], float) / 2))   # 판 몸통의 Z 쪽 반 두께
_sh24[2] = (float(RV24[0].p[2]) + _ext24) - float(_pl24.p[2])   # 리벳으로 이은 프레임과 판은 딱 붙는다(규칙 8): 판 뒷면 = 리벳 가운데(= 프레임 바깥 면)
_in24 = lambda _pt, _h, _d: rnd(np.array(_pt.hole(_h)["pos"], float) + _sh24 + np.array(_d, float) * float(_pt.hole(_h)["len"]) / 2)   # 링이 자기 구멍 중심에 붙는 안내점 = 구멍 가운데 + 이동 방향 × 두께/2(G23, 판이 앉은 뒤 자리 기준)
_h35_24 = min([_c["id"] for _c in P35_20.conn["holes"]], key=lambda _i: float(np.linalg.norm(np.array(P35_20.hole(_i)["pos"], float) + _sh24 - np.array([0.0, 10.0, 27.5]))))   # 가운데 2단블록 돌기(x 0, y 10)를 받는 작은 판 구멍
_mk24 = {id(_pl24): [_in24(_pl24, _pick24(float(_r.peg("p2")["pos"][0])), [0, 0, 1]) for _r in RV24], id(P35_20): [_in24(P35_20, _h35_24, [0, 0, 1])]}   # 책 링 3: 리벳 둘 → 긴 판 맨 아래 줄 양 끝, 가운데 돌기 → 작은 판 구멍
_len24 = max(float(_q.p[2]) + float(np.abs(_q.R[2]) @ (np.array(_q.conn["size"], float) / 2)) for _q in _g24.parts) - min(float(_q.p[2]) - float(np.abs(_q.R[2]) @ (np.array(_q.conn["size"], float) / 2)) for _q in _g24.parts)   # 옆판 묶음의 +Z 방향 길이(세운 자세)
_hv24 = mv.plate_hover() + _len24 + 20.0   # 띄움 = 리벳 위(plate_hover: 화면 기본+리벳 길이+10) 바깥으로 묶음 자기 길이 + 여유 20(auto_hover 와 같은 식) — 판이 뜬 리벳 끝을 지나 앞에 떠 책처럼 화살표가 보인다
s24.move_made(_g24, np.eye(3), pivot=np.zeros(3), shift=tuple(float(_v) for _v in _sh24), dir=[0, 0, 1], hover=_hv24, group="mm24side", marks=_mk24, recv=(_pl24, P35_20))
A.steps[23].cam = (-0.49, 0.99, False, None, None, None); A.steps[23].camSrc = "fit"   # 24_axes.json mkfit3d 판 리벳 머리 15·링 3·앞 팔 리벳 2·막대 구멍 3 점 평균 1.75px(fov 40, 판 책 띄움 75 가정, 거울 해는 단서 점으로 가름)

# ── 25 ── 교재 85쪽 25 ("23 + 24", 2026-12-07 — 창고 2: 24번 결과 반대편(−Z, 뒤)에 20~23번 둘째 벌(창고 4 복사)이 세워져 걸린다. 리벳 둘이 뒤 팔 프레임 끝 구멍 h4 에 결합 전으로 서고, 판 맨 아래 줄 양 끝 구멍 둘과 가운데 2단블록 뒤 돌기 하나(작은 판 구멍)가 받는다. 링 3 · 화살표 3)
#   자세: 24번 옆판을 y축 둘레로 180° 돌린 것 — 옆판의 위쪽(리벳·작은 판 쪽)이 −Z, 막대가 +Y = Ry(180°)·Rx(+90°). 위치는 리벳 p2·2단블록 돌기 → 판 구멍 결합(recv_shift)에서 계산(24번 값 복사 없음).
s25 = SKEL[24]; s25.kw.pop("noPart", None); s25.kw["madeNoPart"] = True   # 리벳만 새 부품 — 둘째 옆판은 창고 4 복사본을 합친다
s25.note = "[교재 25] 24번에서 한쪽에 옆판을 붙인 판 조립의 반대쪽(뒤)에, 하나 더 만든 옆판(창고 4)을 세워 걸어요: 뒤 팔 끝 구멍 둘에 리벳을 꽂고, 가운데 2단블록 뒤 돌기와 함께 판 맨 아래 줄 구멍 셋에 끼워요."
_fr25 = [(_q, _h["id"]) for _q in A.parts if _q.name.startswith("135도 프레임") for _h in _q.conn["holes"] if abs(float(_q.world("hole", _h)["pos"][2]) + 27.5) < 0.6 and abs(float(_q.world("hole", _h)["pos"][1]) - 10) < 0.6 and abs(abs(float(_q.world("hole", _h)["pos"][0])) - 70) < 0.6]   # 뒤 팔(−Z) 프레임 끝 구멍 둘(x ±70, y 10)
assert len(_fr25) == 2, [(_q.name, _i) for _q, _i in _fr25]
_fr25.sort(key=lambda _t: float(_t[0].hole(_t[1])["pos"][0]))   # [−X 쪽, +X 쪽]
_R_RV25 = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, -1.0, 0.0]])   # 리벳 p1 → +Z(프레임 구멍으로), p2 → −Z(판 쪽)
RV25 = [s25.attach("리벳", _R_RV25, {"p1": (_q, _i)}, rivet=True, hostPose=True) for _q, _i in _fr25]
for _r in RV25: _r.extra["joinOrder"] = 1
_mid25b = [(_q, _c["id"]) for _q in A.parts if _q.step.index == 12 and _q.name.startswith("2단블록") for _c in _q.conn["pegs"] if abs(float(_q.peg(_c["id"])["pos"][2]) + 27.5) < 0.6 and abs(float(_q.peg(_c["id"])["pos"][1]) - 10) < 0.6]   # 12번 뒤쪽 2단블록의 뒤(−Z) 돌기(y 10)
assert len(_mid25b) == 1, [(_q.name, _i) for _q, _i in _mid25b]
_mid25, _midpeg25 = _mid25b[0]
_R25 = np.array([[-1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, -1.0, 0.0]])   # 옆판: Ry(180°)·Rx(+90°) — 위쪽 면이 −Z, 막대가 +Y
_g25 = Group("20~23번 옆판 둘째 벌", list(_g2023c.parts))
s25.move_made(_g25, _R25, pivot=np.zeros(3), shift=(0, 0, 0), dir=[0, 0, -1], hover=hovercheck.HOVER, group="mm25side", noGuide=True)   # 먼저 세운 자세만(자리는 아래에서 계산)
_pl25 = _g2023c.parts[_g2023.index(P315_20)]; _p35_25 = _g2023c.parts[_g2023.index(P35_20)]
_hs25 = sorted([_h["id"] for _h in _pl25.conn["holes"] if int(_h["id"][1:]) % 3 == 0], key=lambda _i: float(_pl25.hole(_i)["pos"][0]))
assert abs(float(_pl25.hole(_hs25[0])["dir"][2])) > 0.9, "판 구멍 축이 Z 가 아님"
_lo25 = min(float(_pl25.hole(_h["id"])["pos"][1]) for _h in _pl25.conn["holes"])   # 가장 낮은 줄의 y
_hs25 = [_i for _i in _hs25 if abs(float(_pl25.hole(_i)["pos"][1]) - _lo25) < 0.6]
assert len(_hs25) == 15, len(_hs25)
def _pick25(_x): return min(_hs25, key=lambda _i: abs(float(_pl25.hole(_i)["pos"][0]) - _x))
_sh25 = [_al.recv_shift(_pl25, _pick25(float(_r.peg("p2")["pos"][0])), _r, "p2") for _r in RV25]
assert np.abs(np.array(_sh25) - _sh25[0]).max() < 0.5, "리벳 둘이 판 구멍 둘에 같은 자리로 안 앉음"
_sh25 = np.array(_sh25[0], float)
_ext25 = float(np.abs(_pl25.R[2]) @ (np.array(_pl25.conn["size"], float) / 2))   # 판 몸통의 Z 쪽 반 두께
_sh25[2] = (float(RV25[0].p[2]) - _ext25) - float(_pl25.p[2])   # 리벳으로 이은 프레임과 판은 딱 붙는다(규칙 8): 판 앞면(+Z) = 리벳 가운데(= 프레임 바깥 면)
_in25 = lambda _pt, _h, _d: rnd(np.array(_pt.hole(_h)["pos"], float) + _sh25 + np.array(_d, float) * float(_pt.hole(_h)["len"]) / 2)
_h35_25 = min([_c["id"] for _c in _p35_25.conn["holes"]], key=lambda _i: float(np.linalg.norm(np.array(_p35_25.hole(_i)["pos"], float) + _sh25 - np.array([float(_mid25.peg(_midpeg25)["pos"][0]), 10.0, -27.5]))))   # 가운데 2단블록 뒤 돌기를 받는 작은 판 구멍
_mk25 = {id(_pl25): [_in25(_pl25, _pick25(float(_r.peg("p2")["pos"][0])), [0, 0, -1]) for _r in RV25], id(_p35_25): [_in25(_p35_25, _h35_25, [0, 0, -1])]}
_len25 = max(float(_q.p[2]) + float(np.abs(_q.R[2]) @ (np.array(_q.conn["size"], float) / 2)) for _q in _g25.parts) - min(float(_q.p[2]) - float(np.abs(_q.R[2]) @ (np.array(_q.conn["size"], float) / 2)) for _q in _g25.parts)
_hv25 = mv.plate_hover() + _len25 + 20.0   # 24번과 같은 식: 리벳 위 바깥으로 묶음 자기 길이 + 여유 20
s25.move_made(_g25, np.eye(3), pivot=np.zeros(3), shift=tuple(float(_v) for _v in _sh25), dir=[0, 0, -1], hover=_hv25, group="mm25side", marks=_mk25, recv=(_pl25, _p35_25))
A.steps[24].cam = (-2.60, 0.89, False, None, None, None); A.steps[24].camSrc = "fit"   # 25_axes.json mkfit3d 판 리벳 머리 15·링 2·뒤 팔 리벳 2 = 19점 평균 1.32px(fov 40, 판 책 띄움 75 가정)

# ── 26 ── 교재 85쪽 26 (2026-12-07 — 창고 3 새 조립: 바퀴 세트 둘이 나란히 분해돼 있다. 세트마다 작은바퀴(허브 돌기 위)가 바닥에 서고, 아래에서 T축이 올라와 바퀴 허브 구멍(h3)을 지나고 위에서 15프레임(가운데 칸3 구멍)·부시가 그 T축에 꿰인다. 링 6 · 화살표 6)
#   책: 세트마다 위에서 아래로 빨간 부시 → 빨간 15프레임(가운데 링) → 타이어 바퀴(허브 링) → 맨 아래 검은 T축. 초록 선이 한 줄. 판 없음 — 바퀴가 받는 쪽(바닥에 첫 부품), 나머지는 T축 → 프레임 → 부시 순으로 꿴다.
s26 = SKEL[25]; s26.kw.pop("noPart", None)
s26.note = "[교재 26] 새로 시작해요. 빨간 타이어 작은바퀴(허브가 위)를 세우고, 아래에서 검은 T축을 허브 구멍으로 올려 끼운 뒤, 위에서 15프레임 가운데 구멍과 부시를 그 T축에 끼워요. 같은 세트를 둘 만들어요."
s26.kw["hideMade"] = {str(_i): "1~25번(창고 1·2)" for _i in range(1, 26)}
WH26, TS26, FR26, BU26 = [], [], [], []
for _k in (0, 1):
    _w = s26.place("작은바퀴", np.eye(3), (0.0, float(partlib.get("작은바퀴")["size"][1]) / 2, 0.0)) if _k == 0 else s26.place_next("작은바퀴", np.eye(3), "h3", WH26[0], "h3", (61.2, 0, -3.1))   # 첫 바퀴 = 창고 3 첫 부품(원점), 둘째는 책 그림 자리(오른쪽 세트)
    _t = s26.attach("T축", np.eye(3), {"p1": (_w, "h3")}, dir=[0, -1, 0], joinOrder=1, headDown=True)   # T축 머리가 바퀴 아래 면에 닿고 아래에서 올라온다 — 책의 굵은 머리가 아래(검사의 "머리 위" 규칙 예외, mantis 6번 방식)
    _f = s26.recv("15프레임", np.eye(3), {"h3": (_t, "p1")}, dir=[0, 1, 0], against=_w, joinOrder=2)   # 프레임 가운데 칸3 구멍 ← T축, 허브 윗면 위
    _b = mv.on_shaft(s26, "부시", _t, "+y", against=_f, joinOrder=3)   # 좁은 쪽이 프레임 쪽
    WH26.append(_w); TS26.append(_t); FR26.append(_f); BU26.append(_b)
A.steps[25].cam = (-0.29, 1.01, False, None, None, None); A.steps[25].camSrc = "fit"   # 26_axes.json mkfit3d 프레임 구멍 6·부시 링 2·허브 링 2 = 10점 평균 2.35px(최대 4.06, fov 37, 책 띄움 프레임 +30·부시 +44 가정, 거울 해 16.7px 탈락)

# ── 27 ── 교재 86쪽 27 (2026-12-07 — 창고 2: 25번까지의 배(12~25번) 양 끝에 26번 바퀴 세트 둘이 떠서 내려온다. 끝마다 기운 3단블록 둘(15·16번, 위 끝 돌기 p1·간격 40)이 세트의 15프레임 양 끝 구멍 h1·h5 를 받는다. 링 4(배 끝 돌기 끝) · 화살표 4)
#   자세: 세트의 프레임 쪽(+y)이 배(돌기 반대쪽)를 보고 바퀴가 돌기 방향 바깥에 뜬다. 프레임 긴 쪽 = Z. 위치는 recv_shift(프레임 구멍 ← 블록 돌기)로 계산, 띄움은 plate_hover + 묶음 자기 길이 + 20.
s27 = SKEL[26]; s27.kw.pop("noPart", None); s27.kw["madeNoPart"] = True   # 새 부품 없는 합치는 번호
s27.note = "[교재 27] 26번에서 만든 바퀴 세트 둘을 배의 앞·뒤 끝에 붙여요: 세트의 15프레임 양 끝 구멍이 끝 3단블록의 위 돌기 둘을 받아요."
_pg27 = sorted([_q for _q in A.parts if _q.name.startswith("3단블록") and abs(float(_q.peg("p1")["pos"][0])) > 100 and float(_q.peg("p1")["pos"][1]) > 45], key=lambda _q: (-float(_q.peg("p1")["pos"][0]), float(_q.peg("p1")["pos"][2])))
assert len(_pg27) == 4, [(_q.step.index, _q.p.tolist()) for _q in _pg27]   # 끝마다 기운 3단블록 둘(z −20·+20), 끝 = +X(책 왼쪽)·−X(책 오른쪽)
for _k in (0, 1):
    _bl27 = _pg27[2 * _k:2 * _k + 2]
    _d27 = np.array(_bl27[0].peg("p1")["dir"], float)   # 끝 돌기 방향(바깥·위로 기움)
    assert np.abs(_d27 - np.array(_bl27[1].peg("p1")["dir"], float)).max() < 1e-3
    _xx = np.array([0.0, 0.0, 1.0]); _yy = -_d27; _zz = np.cross(_xx, _yy)
    _R27 = np.array([_xx, _yy, _zz]).T   # 세트: 긴 쪽 x → Z, 프레임 쪽 y → 돌기 반대(배 쪽), 바퀴는 바깥
    _set27 = [WH26[_k], TS26[_k], FR26[_k], BU26[_k]]
    _gs27 = Group("바퀴 세트 %d(26번)" % (_k + 1), _set27)
    s27.move_made(_gs27, _R27, pivot=np.zeros(3), shift=(0, 0, 0), dir=_d27.tolist(), hover=hovercheck.HOVER, group="mm27set%d" % (_k + 1), noGuide=True)   # 먼저 세운 자세만(자리는 아래에서 계산)
    _hz27 = sorted(["h1", "h5"], key=lambda _i: float(FR26[_k].hole(_i)["pos"][2]))   # 프레임 양 끝 구멍(간격 40)을 z 순으로
    _sh27 = [_al.recv_shift(FR26[_k], _hz27[_j], _bl27[_j], "p1") for _j in (0, 1)]
    assert np.abs(np.array(_sh27[0]) - np.array(_sh27[1])).max() < 0.5, ("프레임 양 끝 구멍이 돌기 둘에 같은 자리로 안 앉음", _sh27)
    _sh27 = np.array(_sh27[0], float)
    _pj27 = [float(_q.p @ _d27) + float(np.abs(_d27 @ _q.R) @ (np.array(_q.conn["size"], float) / 2)) for _q in _set27] + [float(_q.p @ _d27) - float(np.abs(_d27 @ _q.R) @ (np.array(_q.conn["size"], float) / 2)) for _q in _set27]
    _len27 = max(_pj27) - min(_pj27)   # 세트의 돌기 방향 길이
    _hv27 = mv.plate_hover() + _len27 + 20.0
    s27.move_made(_gs27, np.eye(3), pivot=np.zeros(3), shift=tuple(float(_v) for _v in _sh27), dir=_d27.tolist(), hover=_hv27, group="mm27set%d" % (_k + 1), marks="auto", recv=[FR26[_k]])
A.steps[26].cam = (2.34, 0.92, False, None, None, None); A.steps[26].camSrc = "fit"   # 27_axes.json mkfit3d 배 끝 돌기 링 4·막대 구멍 4 = 8점 평균 3.91px(최대 7.0, fov 36, 허용 4)

# ── 28 ── 교재 86쪽 28 ("11 + 27", 2026-12-07 — 창고 1: 27번까지의 배(12~27번)가 11번 문틀 안에 걸려 있고(화살표 없음), 큰기어 둘이 문틀 양쪽 39프레임 검은 판 바깥에서 T축(머리 바깥)과 함께, 판 안쪽 배 옆판 흰 115프레임 위 끝 구멍을 지나 빨간 부시 둘이 T축 끝에 꿰인다. 링 8 · 화살표 한 줄)
#   배 자세: 배 Z(옆판 둘 사이)가 문틀 X(두 39프레임 판 사이), 배 가운데가 문틀 가운데(z −80). 위치는 115프레임 맨 위 구멍 h15 ↔ 39프레임 39프레임 판 맨 위 줄 가운데 구멍(책: 축이 판 윗 끝 구멍을 지난다) 결합(구멍 연결점)에서 계산.
s28 = SKEL[27]; s28.kw.pop("noPart", None); s28.kw["madeNoPart"] = True   # 큰기어·T축·부시만 새 부품 — 배(12~27번)는 앞 번호 부품을 옮겨 합친다(24·25번과 같은 방식)
s28.note = "[교재 28] 27번 배를 11번 문틀 안에 걸고(문틀 양쪽 판 구멍과 배 옆 막대 맨 위 구멍이 한 줄), 문틀 바깥에서 큰기어 둘을 T축으로 꿰고 안쪽 끝에 부시를 끼워요."
_BR28 = -1.0   # 배를 Y축 둘레로 −90° 돌린다: 배 길이 방향(+X, 책 28번 바퀴가 오른쪽 아래) → 문틀 +Z, 배 옆 막대 둘 → 문틀 X (옛 28번 리벳 22개 PnP 로 정한 방향)
_c28, _s28 = 0.0, _BR28
R_BOAT28 = np.array([[_c28, 0.0, _s28], [0.0, 1.0, 0.0], [-_s28, 0.0, _c28]])   # Ry(±90°)
_boat28 = Group("배(12~27번)", [_q for _q in A.parts if 12 <= _q.step.index <= 27])
assert len(_boat28.parts) == 108, len(_boat28.parts)
_pl28 = sorted([_q for _q in A.parts if _q.name.startswith("39프레임")], key=lambda _q: float(_q.p[0]))   # [−X 쪽 판, +X 쪽 판]
assert len(_pl28) == 2
_bars28 = [_q for _q in _boat28.parts if _q.name.startswith("115프레임") and abs(abs(float(_q.p[2])) - 32.5) < 0.6]   # 배 옆 흰 막대 둘(옆판 20~23번, 둘째 벌 복사본 포함 — 이동 전 자리 기준 z ±32.5)
assert len(_bars28) == 2, [(_q.step.index, _q.p.tolist()) for _q in _bars28]
def _top28(_q): return max(_q.conn["holes"], key=lambda _c: float(_q.hole(_c["id"])["pos"][1]))["id"]   # 막대 맨 위 구멍
_bars28.sort(key=lambda _q: float((R_BOAT28 @ np.array(_q.hole(_top28(_q))["pos"], float))[0]))   # 돌린 뒤 [−X 쪽, +X 쪽]
def _hole28(_q, _y, _z): return min(_q.conn["holes"], key=lambda _c: float(np.linalg.norm(np.array(_q.hole(_c["id"])["pos"], float) - np.array([float(_q.p[0]), _y, _z]))))["id"]
_ph28 = [_hole28(_q, 220.0, -80.0) for _q in _pl28]   # 판 맨 위 줄(y 220, 책: 축이 판 윗 끝 구멍을 지난다) 가운데 칸(z −80) 구멍
_sh28 = [np.array(_pl28[_i].hole(_ph28[_i])["pos"], float) - R_BOAT28 @ np.array(_bars28[_i].hole(_top28(_bars28[_i]))["pos"], float) for _i in (0, 1)]
assert np.abs((_sh28[0] - _sh28[1])[1:]).max() < 0.5, ("배 옆 막대 둘이 판 구멍 둘에 같은 높이·칸으로 안 앉음", _sh28)   # 막대 둘 사이(65)가 판 둘 사이(85)보다 좁아 판 안쪽에 5mm 씩 틈을 두고 가운데로 앉는다 — 축 방향(X)은 두 결합의 가운데
_sh28 = (_sh28[0] + _sh28[1]) / 2
s28.move_made(_boat28, R_BOAT28, pivot=np.zeros(3), shift=tuple(float(_v) for _v in _sh28), dir=[0, 1, 0], hover=0.01, group="mm28boat", noGuide=True)   # 책 28번에 배를 옮기는 화살표 없음(이미 제자리) — 이 이동에만 noGuide
GE28, TA28, BU28 = [], [], []
for _i, _sg in ((0, -1.0), (1, 1.0)):   # _sg: 문틀 바깥 쪽(−X 판 −1, +X 판 +1)
    _out = np.array([_sg, 0.0, 0.0]); _R = np.array([[0.0, -_sg, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, _sg]])   # 모델 y(T축 십자 끝·기어 구멍 방향) → 안쪽(−_sg X), x → +Y
    _g = s28.place_rest("큰기어", _R, "h3", _pl28[_i], _ph28[_i], tuple(_out), hostPose=True, dir=list(_out), joinOrder=1)   # 판 바깥 면에 닿게(자석), 구멍은 판 구멍 위
    _t = s28.attach("T축", _R, {"p1": (_g, "h3")}, dir=list(_out), joinOrder=2)   # T축: 머리 바깥(기어 바깥 면과 같음), 십자 끝이 기어·판·배 옆 막대 구멍을 지나 안쪽으로
    _t.extra["horizontal"] = True
    _b = mv.on_shaft(s28, "부시", _t, [-_sg, 0.0, 0.0], against=_bars28[_i], joinOrder=3, hostPose=True, hover=hovercheck.HOVER)   # 좁은 쪽이 막대 쪽. 두 부시가 서로를 향해 뜨니 기본 띄움(22) — 자동 계산은 옮기기 전 배 자리를 장애물로 봐 109 까지 늘려 반대편 판을 뚫는다
    GE28.append(_g); TA28.append(_t); BU28.append(_b)
A.steps[27].cam = (-0.85, 0.82, False, None, None, None); A.steps[27].camSrc = "fit"   # 28_axes.json bookcam 몸통 윤곽 IoU 0.83 + 리벳 머리 22짝 + 축 링 4 = 25점 PnP 평균 2.39px(fov 34, 주점 이동, 윤곽 해 θ -0.86 φ 0.82 와 같음) — 오른쪽 판 격자만으로는 한 평면이라 mkfit3d 가 불안정했다

# ── 29 ── 교재 86쪽 29 (2026-12-07 — 창고 1: 28번까지의 문틀+배는 그대로, 바닥 왼쪽(−X) 215프레임 막대(4번)의 같은 줄 구멍 둘에 DC모터가 검은 윗면(빨간 십자 소켓)을 위로 하고 돌기 p1·p2(간격 40)를 아래로 해 내려온다. 링 2 · 화살표 2)
#   모터 자세: 책은 십자 소켓 면이 위 → 모델 +y 돌기 면이 아래로 오게 Rz180°(케이블 쪽 +z 는 그대로, 책에서도 오른쪽 +z). 돌기 p1(z +18.5 쪽)이 막대 h11(z −50), p2 가 h7(z −90) — 책 링 둘(385,603)·(515,648)을 29번 카메라(bookcam 23점 2.19px)로 투영해 링 높이 y 8 에서 8px 이내인 구멍(다른 구멍은 24px 이상)을 골랐다.
s29 = SKEL[28]; s29.kw.pop("noPart", None)
s29.note = "[교재 29] DC모터를 십자 소켓이 위로 오게 뒤집어, 돌기 둘을 바닥 왼쪽 막대의 같은 줄 구멍 둘에 꽂아요."
_bar29 = min([_q for _q in A.parts if _q.name.startswith("215프레임") and _q.step.index == 4], key=lambda _q: float(_q.p[0]))   # 바닥 왼쪽(−X) 막대
DC29 = s29.attach("DC모터", np.diag([-1.0, -1.0, 1.0]), {"p1": (_bar29, "h11"), "p2": (_bar29, "h7")}, dir=[0, 1, 0], hover=hovercheck.HOVER)
A.steps[28].cam = (-1.16, 1.02, False, None, None, None); A.steps[28].camSrc = "fit"   # 29_axes.json bookcam 몸통 윤곽 IoU 0.86 + 리벳 머리 등 23점 PnP 평균 2.19px(fov 40, 주점 이동)

# ── 30 ── 교재 86쪽 30 (2026-12-07 — 창고 1: 29번 그대로. 모터 윗면 빨간 십자 소켓(cross_back) 위로 긴 검은 축이 서서 내려와 꽂히고, 축 위에 빨간 부시가 결합 전으로 떠 있다. 초록 선 하나(부시 링 → 소켓 링), 링 2)
#   책 30번: 선이 부시 위에서 시작해 부시 링을 지나 축 옆으로 내려와 소켓 링 위에서 화살촉으로 끝난다 — 축이 소켓으로 내려오는 화살표 하나. 부시는 축 윗끝에 이미 끼워져(화살표 없음) 같이 내려온다.
s30 = SKEL[29]; s30.kw.pop("noPart", None)
s30.note = "[교재 30] 긴 축을 모터 윗면 십자 소켓에 꽂고, 축 윗끝에 빨간 부시를 끼워요."
T30 = s30.attach("축", np.diag([1.0, -1.0, -1.0]), {"p1": (DC29, "cross_back")}, joinOrder=1, hover=hovercheck.HOVER)   # 축 돌기 p1 이 모터 윗면 십자 소켓 연결점(cross_back)에 — 도구는 축 전체(65)를 구멍에 묻는 자리를 주니 아래에서 소켓 깊이만 남기고 위로 민다
_sock30 = float(partlib.get("DC모터")["size"][1]) / 2 - abs(float(next(_h for _h in partlib.get("DC모터")["holes"] if _h["id"] == "cross")["pos"][1]))   # 소켓 깊이 = 모터 반 높이 − 십자 구멍 연결점 높이(DB: 19 − 14 = 5)
mv.slide_end(T30, [0, 1, 0], float(T30.extra["marks"][0][1]) - _sock30, end="-")   # 축 아래 끝이 소켓 입구에서 소켓 깊이만큼만 들어간다(G21: 위쪽은 뒤 번호 부품이 정한다)
BU30 = mv.on_shaft(s30, "부시", T30, [0.0, 1.0, 0.0], joinOrder=2)   # 축 윗끝에 끼우는 부시 — 축 바로 위에 결합 전으로 뜬다(책: 부시 링에서 시작한 선이 축 옆으로 내려와 소켓 링으로 이어짐, 띄움은 auto_hover)
A.steps[29].cam = (-1.17, 0.93, False, None, None, None); A.steps[29].camSrc = "fit"   # 30_axes.json bookcam 몸통 윤곽 IoU 0.87 + 리벳 머리 27점 PnP 평균 2.93px(fov 42, 주점 이동, 윤곽 해 θ -1.14 φ 0.93 와 같음)

# ── 31 ── 교재 86쪽 31 (2026-12-07 — 창고 1: 30번 그대로. 같은 축(모터 윗면 소켓에서 서 있는 검은 축) 위에 중간바퀴(허브 면이 아래, 무늬 면 위)·작은기어·부시가 차례로 끼워진다. 초록 선 하나가 부시 링 → 기어 링 → 축이 바퀴 허브에서 나오는 링으로 이어짐, 링 3)
s31 = SKEL[30]; s31.kw.pop("noPart", None)
s31.note = "[교재 31] 모터 위 축에 중간바퀴(무늬 면이 위)를 끼우고, 그 위로 작은기어와 부시를 차례로 끼워요."
_top31 = float(DC29.p[1]) + float(partlib.get("DC모터")["size"][1]) / 2   # 모터 윗면 높이
_dy31 = (_top31 + float(partlib.get("부시")["size"][1]) / 2) - float(BU30.p[1])   # 30번 부시를 축을 따라 모터 윗면까지 내린다 — 책 30번 선이 부시 링에서 소켓 링까지 이어진 그 미끄러짐(31번 책: 축 윗끝은 비어 있고 부시는 바퀴 아래 허브 쪽)
s31.move_made(Group("30번 부시", [BU30]), np.eye(3), pivot=np.zeros(3), shift=(0.0, _dy31, 0.0), dir=[0, 1, 0], hover=0.01, group="mm31bush", noGuide=True)   # 책 31번에 이 이동 화살표 없음(30번 선이 이미 그 미끄러짐) — 이 이동에만 noGuide
WH31 = mv.on_shaft(s31, "중간바퀴", T30, [0.0, 1.0, 0.0], R=orient("중간바퀴", {"홀면 -y": "아래"}), against=BU30, joinOrder=1, seated=True)   # 허브(구멍 면 −y)가 아래(모터 쪽), 무늬 면이 위
GR31 = mv.on_shaft(s31, "작은기어", T30, [0.0, 1.0, 0.0], R=orient("작은기어", {"홀면 -y": "아래"}), against=WH31, joinOrder=2)
BU31 = mv.on_shaft(s31, "부시", T30, [0.0, 1.0, 0.0], against=GR31, joinOrder=3)
A.steps[30].cam = (-1.14, 0.86, False, None, None, None); A.steps[30].camSrc = "fit"   # 31_axes.json bookcam 몸통 윤곽 IoU 0.87 + 리벳 머리 18점 PnP 평균 2.20px(fov 34, 주점 이동, 윤곽 해 θ -1.145 φ 0.877 와 같음), 격자 W holesearch 1.03px

# ── 32 ── 교재 87쪽 32 (2026-12-07 — 창고 1: 31번 그대로, 책 시점은 31번 반대쪽(+X 쪽 뒤). 둘째 DC모터가 십자 소켓을 위로 하고 돌기 p1·p2(간격 40)를 아래로 해 바닥 오른쪽(+X) 215프레임 막대(4번)의 안쪽 줄 구멍 둘에 내려온다. 링 2 · 화살표 2)
#   29번 첫째 모터(왼쪽 막대 h11·h7)와 좌우 대칭 자리 — 오른쪽 막대의 안쪽 줄(x 85)에서 같은 칸(z −50·−90)은 h26·h22. 자세는 29번과 같은 Rz180°(십자 소켓 위, 케이블 +z).
s32 = SKEL[31]; s32.kw.pop("noPart", None)
s32.note = "[교재 32] 둘째 DC모터를 십자 소켓이 위로 오게 뒤집어, 돌기 둘을 바닥 오른쪽 막대의 같은 줄 구멍 둘에 꽂아요."
_bar32 = max([_q for _q in A.parts if _q.name.startswith("215프레임") and _q.step.index == 4], key=lambda _q: float(_q.p[0]))   # 바닥 오른쪽(+X) 막대
DC32 = s32.attach("DC모터", np.diag([-1.0, -1.0, 1.0]), {"p1": (_bar32, "h26"), "p2": (_bar32, "h22")}, dir=[0, 1, 0], hover=hovercheck.HOVER)
A.steps[31].cam = (0.94, 0.99, False, None, None, None); A.steps[31].camSrc = "fit"   # 32_axes.json bookcam 몸통 윤곽 IoU 0.85 + 리벳 머리 19점 PnP 평균 2.60px(fov 40, 주점 이동, 윤곽 해 θ 0.90 φ 0.99), 격자 B holesearch 0.48px

# ── 33 ── 교재 87쪽 33 (2026-12-08 — 창고 1: 32번 그대로, 책 시점은 32번과 같은 +X 쪽 뒤. 둘째 DC모터 윗면 빨간 십자 소켓(cross_back) 위로 긴 검은 축이 내려와 꽂히고 축 윗끝에 빨간 부시가 결합 전으로 떠 있다. 초록 선 하나(부시 링 → 소켓 링), 링 2 — 30번과 같은 종류, 반대쪽 모터)
#   책 33번: 선이 부시 위에서 시작해 부시 링을 지나 축 옆으로 내려와 소켓 링 위에서 화살촉으로 끝난다. 부시는 축 윗끝에 끼워져 같이 내려온다(31번처럼 부시를 모터 위로 내리는 이동은 34번 몫).
s33 = SKEL[32]; s33.kw.pop("noPart", None)
s33.note = "[교재 33] 긴 축을 둘째 모터 윗면 십자 소켓에 꽂고, 축 윗끝에 빨간 부시를 끼워요."
T33 = s33.attach("축", np.diag([1.0, -1.0, -1.0]), {"p1": (DC32, "cross_back")}, joinOrder=1, hover=hovercheck.HOVER)   # 축 돌기 p1 이 둘째 모터 윗면 십자 소켓 연결점(cross_back)에
mv.slide_end(T33, [0, 1, 0], float(T33.extra["marks"][0][1]) - _sock30, end="-")   # 30번과 같은 소켓 깊이(DB 모터 반 높이 − 십자 연결점 높이)만 남기고 위로
BU33 = mv.on_shaft(s33, "부시", T33, [0.0, 1.0, 0.0], joinOrder=2)   # 축 윗끝 바로 위에 결합 전으로
A.steps[32].cam = (0.98, 0.94, False, None, None, None); A.steps[32].camSrc = "fit"   # 33_axes.json bookcam 몸통 윤곽 IoU 0.84 + 리벳 머리 24점 PnP 평균 5.31px(fov 40, 주점 이동, 윤곽 해 θ 0.91 φ 0.99 와 4° 안)

# ── 34 ── 교재 87쪽 34 (2026-12-08 — 창고 1: 33번 그대로, 책 시점은 33번과 같은 +X 쪽 뒤. 31번과 같은 종류, 반대쪽(둘째) 모터: 둘째 모터 위 축을 따라 중간바퀴(허브 면이 아래, 무늬 면 위)·작은기어·부시가 한 줄로 끼워진다. 초록 선 하나가 부시 링 → 기어 링 → 축이 바퀴 허브에서 나오는 링으로 이어짐, 링 3)
#   책 34번: 축 윗끝은 바퀴 허브 위로 조금만 나와 있고(부시 없음) 33번 부시는 바퀴 밑으로 내려가 있다 — 31번과 같은 판단: 33번 부시를 축을 따라 모터 윗면까지 내린다(noGuide, 책 33번 선이 부시 링에서 소켓 링까지 이어진 그 미끄러짐).
s34 = SKEL[33]; s34.kw.pop("noPart", None)
s34.note = "[교재 34] 둘째 모터 위 축에 중간바퀴(무늬 면이 위)를 끼우고, 그 위로 작은기어와 부시를 차례로 끼워요."
_top34 = float(DC32.p[1]) + float(partlib.get("DC모터")["size"][1]) / 2   # 둘째 모터 윗면 높이
_dy34 = (_top34 + float(partlib.get("부시")["size"][1]) / 2) - float(BU33.p[1])   # 33번 부시를 축을 따라 모터 윗면까지
s34.move_made(Group("33번 부시", [BU33]), np.eye(3), pivot=np.zeros(3), shift=(0.0, _dy34, 0.0), dir=[0, 1, 0], hover=0.01, group="mm34bush", noGuide=True)   # 책 34번에 이 이동 화살표 없음 — 이 이동에만 noGuide
WH34 = mv.on_shaft(s34, "중간바퀴", T33, [0.0, 1.0, 0.0], R=orient("중간바퀴", {"홀면 -y": "아래"}), against=BU33, joinOrder=1, seated=True)   # 허브(구멍 면 −y)가 아래(모터 쪽), 무늬 면이 위
GR34 = mv.on_shaft(s34, "작은기어", T33, [0.0, 1.0, 0.0], R=orient("작은기어", {"홀면 -y": "아래"}), against=WH34, joinOrder=2)
BU34 = mv.on_shaft(s34, "부시", T33, [0.0, 1.0, 0.0], against=GR34, joinOrder=3)
A.steps[33].cam = (0.98, 0.90, False, None, None, None); A.steps[33].camSrc = "fit"   # 34_axes.json bookcam 몸통 윤곽 IoU 0.85 + 리벳 머리 20점 PnP 평균 3.79px(fov 28, 주점 이동, 윤곽 해 θ 0.90 φ 0.91), 격자 L(뒤 문틀 다리 3×5 holefit 0.21px) axes_fit θ 1.13 φ 0.96 과 8° 안

# ── 35 ── 교재 87쪽 35 (2026-12-08 — 창고 1: 34번 그대로. 문틀 앞으로 나온 바닥 흰 판(59프레임 2번, 5×9) 위로 메인보드가 돌기 둘을 아래로 하고 초록 선 둘로 내려온다. 링 2 · 화살표 2)
#   책 링 둘(격자 P holefit DoG 41/45 1.14px): 흰 판 긴 쪽 끝(+Z)에서 칸 2·칸 4 의 가운데 줄(줄 3) — 간격 2칸 = 돌기 피치 20. 판 칸은 책 왼쪽 끝(월드 z 100)이 1 이라 칸2 = z 90 = h38, 칸4 = z 70 = h28(59프레임 구멍 id h = 칸(z 20 쪽부터)*5 형식).
s35 = SKEL[34]; s35.kw.pop("noPart", None)
s35.note = "[교재 35] 메인보드를 돌기가 아래로 가게 해서, 문틀 앞으로 나온 흰 판 위 구멍 둘에 꽂아요."
_pl35 = next(_q for _q in A.parts if _q.name == "59프레임 2번")   # 3번에서 얹은 흰 판(바닥 59프레임 위)
MB35 = s35.attach("메인보드", np.eye(3), {"p1": (_pl35, "h28"), "p2": (_pl35, "h38")}, dir=[0, 1, 0], hover=hovercheck.HOVER)
A.steps[34].cam = (0.92, 1.09, False, None, None, None); A.steps[34].camSrc = "fit"   # 35_axes.json bookcam 몸통 윤곽 IoU 0.79 + 흰 판 격자 점 23 + 리벳 머리 PnP 31점 평균 1.83px(fov 34, 주점 이동, 윤곽 해 θ 0.92 φ 1.08), 판 격자 G(holefit DoG 41/45 1.14px) axes_fit θ 1.06 φ 0.90 은 한 평면이라 참고

# ── 36 ── 교재 87쪽 36 (2026-12-08 — 창고 1: 새 부품·화살표 없는 완성 번호. 35번 결과(문틀+배+두 모터 위 바퀴·기어·부시+흰 판 위 메인보드)가 모두 끼워진 모습이고, 하단 글 "메인보드 왼쪽 / 오른쪽에 DC모터 연결" 은 흰 전선으로 두 모터와 메인보드를 잇는 안내다. 부품 DB 에 전선 모델이 없어 전선은 그리지 않는다.)
s36 = SKEL[35]   # 새 부품이 없는 번호 — noPart 는 그대로 둔다(formula1 33·soccer 24 방식). 앞 번호 부품은 번호가 지나면 결합 후 자리에 앉는다.
s36.note = "[교재 36] 메인보드 왼쪽·오른쪽 단자에 두 DC모터의 전선을 연결하면 완성이에요(전선은 3D 모델이 없어 그리지 않아요)."
s36.kw["madeNoPart"] = True
A.steps[35].cam = (0.92, 0.95, False, None, None, None); A.steps[35].camSrc = "fit"   # 36_axes.json bookcam 몸통 윤곽 IoU 0.76 + 리벳 머리 8점 PnP 평균 2.29px(fov 42, 주점 이동, 윤곽 해 θ 0.89 φ 0.94), 격자 L(뒤 문틀 왼쪽 다리 3×5 holefit 어두운판 0.37px) axes_fit θ 1.04 φ 1.02 와 7° 안

# ── 22~36 창고 정리(04, 2026-12-07) — 부품은 만들지 않고 번호마다 책 그림에 나오는 앞 번호만 남기도록 숨김만 정한다(근거: 번호표·_SLOT_VK·_HIST_VK·진행기록 창고 절).
#   22·23(창고 3, 20~23번 옆판 한 벌): 20·21번만 보이고 1~19번(창고 1·2) 전부 숨긴다. 26번(창고 3 새 바퀴 세트): 1~25번 전부 숨긴다.
#   24·25(19+23, 23+24)·27(바퀴 세트를 배에 합침): 책에 배(12~19번 판 조립, 옆판 20~23번)만 나오므로 1~11번 몸통·문틀(창고 1)만 숨긴다. 28번(11+27)부터는 몸통과 배가 함께 나오므로 숨기는 번호가 없다.
for _n, _hide, _why in ((22, range(1, 20), "1~19번(창고 1·2·3)"), (23, range(1, 20), "1~19번(창고 1·2·3)"), (24, range(1, 12), "몸통·문틀(창고 1)"),
                        (25, range(1, 12), "몸통·문틀(창고 1)"), (26, range(1, 26), "1~25번(창고 1·2)"), (27, range(1, 12), "몸통·문틀(창고 1)")):
    SKEL[_n - 1].kw["hideMade"] = {str(_i): _why for _i in _hide}

# ── 3~36 ── 옛 본문은 viking_old_3_36.txt 로 치웠다(옛 구멍 번호로 멈춰 build 불가, 2026-12-07 재작업). 번호 작업 때 책에서 새로 만든다.

_AH = mv.auto_hover(A)   # 결합 전 띄움 거리 — 규칙(G1c)으로 계산, 손값 hover 없음
floor_lift_all(A)   # 바닥 아래로 내려가는 번호만 화면 전체를 계산해 올린다(G24)
if (A.meta.get("lift") or {}).get(str(len(A.steps))): A.meta["lift"][str(len(A.steps) + 1)] = A.meta["lift"][str(len(A.steps))]   # 완성 화면(37)도 마지막 번호(36)와 같은 높이로 띄운다(A11) — 안 하면 완성에서 도구 자세와 25mm 어긋나 188개 부품이 위반색(연파랑)으로 칠해진다(사용자 지적 2026-12-08)
import stepchecks; stepchecks.apply(A, "viking")   # 모든 번호를 만든 뒤에 돌려야 번호 설명 끝에 작업 점검 블록이 붙는다

# ── 부품 체크(03 B, 2026-10-20) — 이 줄 앞까지가 번호별 조립 코드다(_mates_table.py 가 여기서 자른다)
# 번호별 사용 부품(03, 2026-10-20): 쪽 그림에서 번호마다 센 값. 6~9·13~16·20~23번은 "2개 만들기"라 2벌 합(한 벌 값 ×2)으로 적는다(규칙 A2, 2026-12-07 고침 — 한 벌 값으로 적어 build 합계가 LIST 와 안 맞았다). 리모컨은 3D 모델이 없어 제외.
#   검산: 부품 28종 합 188개 = 교재 LIST 189개 − 리모컨 1개(전 종류 일치, 2026-10-20 스크립트로 대조). 리벳은 그림 옆 (n) 숫자 그대로(한 벌 값 6:2·7:4·15:8·20:2·21:4·22:8·23:1, 2벌 번호는 ×2 로 적음 · 24:2·25:2).
USED = {1: "2단블록 2, 3단블록 2", 2: "713프레임 1, 59프레임 1, 2단블록 2", 3: "25프레임 1, 59프레임 1", 4: "215프레임 2, 2단블록 2", 5: "713프레임 1, 2단블록 2",
        6: "215프레임 2, 39프레임 2, 리벳 4, 8볼트 2, 너트 2 (6~9번 2개 만들기)", 7: "315프레임 4, 리벳 8, 8볼트 4, 너트 4 (2벌)", 8: "35프레임 4, 3단블록 8 (2벌)", 9: "없음(합치는 단계) (2벌)",
        10: "없음(합치는 단계)", 11: "없음(합치는 단계)", 12: "515프레임 1, 15프레임 1, 2단블록 2", 13: "25프레임 2, 15프레임 2, 3단블록 4 (13~16번 2개 만들기)",
        14: "25프레임 2, 15프레임 2 (2벌)", 15: "135도 프레임 4, 2단블록 4, 리벳 16 (2벌)", 16: "없음(합치는 단계) (2벌)", 17: "없음(합치는 단계)", 18: "없음(합치는 단계)", 19: "2열브라켓 4",
        20: "315프레임 2, 35프레임 2, 리벳 4, 8볼트 2, 너트 2 (20~23번 2개 만들기)", 21: "29프레임 4, 리벳 8 (2벌)", 22: "90도 프레임 4, 리벳 16 (2벌)", 23: "115프레임 2, 리벳 2, 8볼트 2, 너트 2 (2벌)",
        24: "리벳 2", 25: "리벳 2", 26: "15프레임 2, 작은바퀴 2, 부시 2, T축 2", 27: "없음(합치는 단계)", 28: "큰기어 2, T축 2, 부시 2", 29: "DC모터 1", 30: "축 1, 부시 1",
        31: "작은기어 1, 중간바퀴 1, 부시 1", 32: "DC모터 1", 33: "축 1, 부시 1", 34: "작은기어 1, 중간바퀴 1, 부시 1", 35: "메인보드 1", 36: "없음(메인보드 전선 연결, 리모컨은 3D 모델 없음)"}
for _i, _u in USED.items():
    _pp = A.steps[_i - 1].note.split("\n▣ 사용 부품:")   # 점검 체크박스(stepchecks)가 ▣ 줄 아래에 이미 붙어 있으니 그 부분은 남긴다
    _tail = ("\n" + _pp[1].split("\n", 1)[1]) if len(_pp) > 1 and "\n" in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + "\n▣ 사용 부품: " + _u + _tail
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("viking_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    import os
    _df = json.load(open("viking_def.json", encoding="utf-8")) if os.path.exists("viking_def.json") else {}
    if A.meta.get("lift"): _df["lift"] = A.meta["lift"]   # 검사(check_local)가 단계별로 띄운 값을 반영해 바닥 아래 여부를 잰다
    json.dump(_df, open("viking_def.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("viking_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
