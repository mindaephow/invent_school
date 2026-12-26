# 큐보 4권 리모컨 선풍기(교재 ?~?쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 31개 종류):
#   2단블록 8
#   3단블록 12
#   15프레임 1
#   17프레임 2
#   115프레임 2
#   29프레임 2
#   215프레임 4
#   35프레임 6
#   37프레임 1
#   39프레임 1
#   59프레임 3
#   515프레임 2
#   713프레임 2
#   리벳 14
#   부시 1
#   T축 5
#   큰기어 1
#   DC모터 2
#   메인보드 1
#   리모컨 1
#   중간바퀴 4
#   너트 18
#   5볼트 8
#   8볼트 4
#   12볼트 3
#   135도 브라켓 2
#   서보모터 1
#   서보고정볼트 1
#   둥근서보혼 1
#   EVA 스펀지 2
#   리튬인산철 SET 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib import *

A = Asm("cubo-4-remotefan", "리모컨 선풍기", "교재 19~25쪽 · 리모컨 선풍기 (1~33단계)", camera={"target": [0, 110, 0], "radius": 640, "theta": 2.2, "phi": 1.12},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("remotefan_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("remotefan_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.

# 쪽 표(01): 19쪽 완성품·LIST·1~2 / 20쪽 3~8 / 21쪽 9~14 / 22쪽 15~20 / 23쪽 21~26 / 24쪽 27~32 / 25쪽 33+완성 (26~27쪽 작동방법·프로그램)
_PAGE = {**{n: 19 for n in (1, 2)}, **{n: 20 + (n - 3) // 6 for n in range(3, 33)}, 33: 25}
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True) for _n in range(1, 34)]
for _k in range(1, 34): A.steps[_k - 1].cam = (-0.79, 0.95, False, None, None, None); A.steps[_k - 1].camSrc = "guess"

# ── 1 ── 교재 19쪽 1번: 713프레임 2장(긴 13칸 = Z, X 로 1칸 틈), 안쪽 끝 열에 2단블록 2개씩(블록 축 = Z, Z 4·5열과 9·10열), 37프레임(긴 7칸 = Z)이 윗돌기 8개에 내려온다.
# 1.P 격자(왼판): 블록이 가리는 구멍 3~5열·8~10열(안쪽 줄7) → 블록은 4·5 와 9·10. 블록·판은 책에서 이미 끼워진 모습(seated), 37프레임만 화살표.
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 713프레임 2장을 1칸 띄워 놓고 2단블록 4개를 안쪽 끝에 꽂은 뒤 위에서 37프레임을 끼워 두 판을 잇습니다.\n▣ 사용 부품: " + "713프레임 2, 2단블록 4, 37프레임 1"
_P = Ry(90)   # 713·37프레임: 긴 방향 = Z
import moves as mv   # 37프레임 띄움 = plate_hover()(formula1 19번과 같은 식) — 자동 최소(25mm)로는 먼 쪽 블록 돌기·화살표가 판에 가린다
_B = orient("2단블록", {"돌기면 +z": "위", "돌기면 +x": "+Z"})
pl1 = s1.place("713프레임", _P, (0, 2.5, 0))                                              # 왼판(새 창고 첫 부품, 뒤에 recenter_set)
b1 = s1.attach("2단블록", _B, {"p5": (pl1, "h87"), "p6": (pl1, "h88")}, seated=True)     # 왼판 안쪽 먼 쪽
b2 = s1.attach("2단블록", _B, {"p5": (pl1, "h82"), "p6": (pl1, "h83")}, seated=True)     # 왼판 안쪽 가까운 쪽
top = s1.recv("37프레임", _P, {"h19": (b1, "p3"), "h16": (b1, "p4"), "h4": (b2, "p3"), "h1": (b2, "p4")}, joinOrder=2, hover=mv.plate_hover())   # 화살표: 판에 끼워진 블록 윗돌기 → 내려오는 37프레임(G12 순서)
b3 = s1.attach("2단블록", _B, {"p3": (top, "h21"), "p4": (top, "h18")}, seated=True)      # 오른판 안쪽 먼 쪽(자리는 37프레임 구멍에서)
b4 = s1.attach("2단블록", _B, {"p3": (top, "h6"), "p4": (top, "h3")}, seated=True)        # 오른판 안쪽 가까운 쪽
pl2 = s1.recv("713프레임", _P, {"h9": (b3, "p5"), "h10": (b3, "p6"), "h4": (b4, "p5"), "h5": (b4, "p6")}, seated=True)
s1.cam = (-0.70, 0.68, False, None, None, None); s1.camSrc = "fit"
# ── 2·3 ── 교재 20쪽: 판 바깥 모서리 구멍(판 끝 1번째 칸, 바깥에서 2번째 열, x=±60·z=±60)에 위에서 T축, 판 아래에서 중간바퀴(허브 구멍 면이 위=판 쪽). 2번 = +Z 끝, 3번 = -Z 끝(격자 02_P·03_P 링 칸).
_RW = orient("중간바퀴", {"홀면 -y": "-Y"})   # 책 2·3번: 위(판 쪽)에 보이는 면 = 창이 뚫린 살 무늬 면(모델 +y) → 구멍 면(-y)은 아래(화면 아래에서 본 모습으로 대조)
for _n, _holes in ((2, ((pl1, "h14"), (pl2, "h66"))), (3, ((pl1, "h26"), (pl2, "h78")))):
    s = SKEL[_n - 1]; s.kw.pop("noPart", None)
    s.note = "[교재 %d] 판 %s쪽 바깥 모서리 구멍에 T축을 위에서 끼우고 판 아래에서 중간바퀴에 꿰어 바퀴를 답니다." % (_n, "한" if _n == 2 else "반대")
    for _pl, _h in _holes:
        _ax = s.attach("T축", mv.bush_R("+y"), {"p1": (_pl, _h)}, dir=[0, 1, 0], joinOrder=1)   # 머리(모델 -y)가 위, 십자 끝이 아래
        _wt = _ax.peg("p1"); _ax.extra["pegDepth"] = round(float(np.array(_ax.extra["dir"], float) @ (np.array(_ax.extra["marks"][0], float) - _wt["pos"])) + _wt["len"] / 2, 3)   # 안내 화살표 꼬리 = 떠 있는 T축 끝(십자 끝)
        mv.on_shaft(s, "중간바퀴", _ax, "-y", R=_RW, against=_pl, joinOrder=2)
SKEL[1].cam = (-0.31, 0.94, False, None, None, None); SKEL[1].camSrc = "fit"
SKEL[2].cam = (-2.79, 0.94, False, None, None, None); SKEL[2].camSrc = "fit"
# ── 4 ── 교재 20쪽: 판 윗면 앞뒤 끝에 블록 8개(축 = Z). 왼판(-X) 3단블록 4 = x -70·-30 열, 오른판(+X) 2단블록 4 = x 10·70 열. 양 끝 면이 판 끝(z=±70)에 맞는다.
# 칸 근거: 판 윗면 링 16곳 + T축 머리 4곳의 평면 대응(카메라 04_U 0.82px)
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 판 앞뒤 끝에 왼판에는 3단블록 4개, 오른판에는 2단블록 4개를 위에서 꽂습니다."
for _h in ((pl1, "h13", "h11"), (pl1, "h3", "h1"), (pl1, "h65", "h63"), (pl1, "h55", "h53")):   # 3단블록: 아랫돌기 p8(-Z)·p7(+Z), 가운데 p6 은 책에 화살표 없음
    s4.attach("3단블록", _B, {"p8": (_h[0], _h[1]), "p7": (_h[0], _h[2])}).extra["skipMates"] = ["3단블록.p6"]
for _h in ((pl2, "h13", "h12"), (pl2, "h2", "h1"), (pl2, "h91", "h90"), (pl2, "h80", "h79")):   # 2단블록: 아랫돌기 p6(-Z)·p5(+Z)
    s4.attach("2단블록", _B, {"p6": (_h[0], _h[1]), "p5": (_h[0], _h[2])})
s4.cam = (0.68, 0.81, False, None, None, None); s4.camSrc = "fit"
# ── 5 ── 교재 20쪽: 115프레임 2장(긴 15칸 = X)을 블록 바깥 끝돌기에 앞(+Z)·뒤(−Z)에서 끼운다. 구멍 1·5·9·15칸 = 블록 x −70·−30·10·70(책 링 4개).
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 블록 8개의 바깥 끝돌기에 115프레임 2장을 앞뒤에서 끼웁니다."
s5.recv("115프레임", Rx(90), {"h1": ("3단블록 2번", "p1"), "h5": ("3단블록 4번", "p1"), "h9": ("2단블록 6번", "p1"), "h15": ("2단블록 8번", "p1")})   # 앞(+Z)
s5.recv("115프레임", Rx(90), {"h1": ("3단블록 1번", "p2"), "h5": ("3단블록 3번", "p2"), "h9": ("2단블록 5번", "p2"), "h15": ("2단블록 7번", "p2")})   # 뒤(−Z)
s5.cam = (0.45, 1.00, False, None, None, None); s5.camSrc = "fit"
# ── 6 ── 교재 20쪽: 215프레임 2장(긴 15칸 = X)을 블록 윗돌기 z=±50·±60 두 줄에 위에서, 흰 59프레임(5칸 = X, 9칸 = Z)을 왼쪽 3단블록 안쪽 윗돌기(x −70·−30, z ±40)에 위에서 끼운다(책 링 20개).
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 앞뒤 윗돌기에 215프레임 2장을, 왼쪽 안쪽 윗돌기에 59프레임을 위에서 끼웁니다."
def _on(tbl): return {_h: (_b, _p) for _b, _ps in tbl for _h, _p in _ps}
s6.recv("215프레임", np.eye(3), _on((("3단블록 2번", (("h1", "p4"), ("h16", "p3"))), ("3단블록 4번", (("h5", "p4"), ("h20", "p3"))), ("2단블록 6번", (("h9", "p3"), ("h24", "p4"))), ("2단블록 8번", (("h15", "p3"), ("h30", "p4"))))))   # 앞(+Z): z 50·60
s6.recv("215프레임", np.eye(3), _on((("3단블록 1번", (("h1", "p5"), ("h16", "p4"))), ("3단블록 3번", (("h5", "p5"), ("h20", "p4"))), ("2단블록 5번", (("h9", "p3"), ("h24", "p4"))), ("2단블록 7번", (("h15", "p3"), ("h30", "p4"))))))   # 뒤(−Z): z −60·−50
s6.recv("59프레임", Ry(90), {"h1": ("3단블록 2번", "p5"), "h5": ("3단블록 4번", "p5"), "h41": ("3단블록 1번", "p3"), "h45": ("3단블록 3번", "p3")})
s6.cam = (0.39, 0.65, False, None, None, None); s6.camSrc = "fit"
# ── 7 ── 교재 20쪽: 새 창고 2. 흰 59프레임(9칸 = Z, 5칸 = X)의 −Z 끝 둘째 줄 2·4번째 칸(20mm 간격)에 DC모터 아랫돌기 2개. 십자 구멍 면 = +Z, 케이블 면 = +X, 윗돌기 = 위(격자 07_U 링 2칸 2줄·2칸 4줄).
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 59프레임의 한쪽 끝 둘째 줄에 DC모터를 위에서 꽂습니다. 모터 방향에 주의합니다(빨간 십자 구멍 면이 판의 긴 쪽, 선은 옆)."
pl3 = s7.place("59프레임", Ry(90), (0, 2.5, 0))   # 새 창고 첫 부품. 긴 9칸 = Z
s7.attach("DC모터", orient("DC모터", {"홀면 +y": "+Z", "돌기면 +x": "위"}), {"p5": (pl3, "h39"), "p6": (pl3, "h37")})
s7.cam = (0.79, 0.69, False, None, None, None); s7.camSrc = "fit"
# ── 8 ── 교재 20쪽: 35프레임(+X 쪽)과 39프레임(−X 쪽)을 평평하게(긴 쪽 = Z) 놓고 3단블록 4개의 아랫돌기 2개씩을 위에서 끼운다(35: 1·5번째 칸 = 양 끝, 39: +Z 끝에서 1·5번째 칸).
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 35프레임 양 끝과 39프레임의 첫째·다섯째 칸에 3단블록을 하나씩 위에서 꽂습니다."
pa = s8.place("35프레임", Ry(90), (0, 2.5, 0))
pb = s8.place_next("39프레임", Ry(90), "h1", pa, "h1", (-70, 0, -20))   # 책 8번 두 판의 배치(39 가 −X·−Z 쪽)
_B8 = orient("3단블록", {"돌기면 +z": "위", "돌기면 +x": "+X"})   # 긴 축 = 판의 3칸 방향
for _pl, _c in ((pa, ("h1", "h3")), (pa, ("h13", "h15")), (pb, ("h1", "h3")), (pb, ("h13", "h15"))):
    s8.attach("3단블록", _B8, {"p8": (_pl, _c[0]), "p7": (_pl, _c[1])}).extra["skipMates"] = ["3단블록.p6"]   # 가운데 p6 은 책에 화살표 없음
s8.cam = (2.09, 0.69, False, None, None, None); s8.camSrc = "fit"
# ── 9 ── 교재 21쪽: 8번의 두 판(블록 4개)을 세워 7번 59프레임에 끼운다. 판은 긴 쪽 = Z 그대로, 블록은 판의 +X 쪽(책 9·10번: 두 판 모두 블록이 +X 쪽), 끝돌기가 아래. 링 4개 = 59프레임 1·5열(x=±20), +Z 끝에서 1·5번째 칸(z=40·0).
s9 = SKEL[8]; s9.kw.pop("noPart", None); s9.kw["madeNoPart"] = True
s9.note = "[교재 9] 블록을 끼운 두 판을 세워 블록 아래 끝돌기 4개를 59프레임 바깥 줄 구멍에 위에서 끼웁니다."
s9.cam = (0.92, 0.81, False, None, None, None); s9.camSrc = "fit"
import moves as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
mv.recenter_set(A, [1, 3, 4, 5, 6], slot=1, follow=(2,))   # 바퀴 몸(창고 1) 가운데를 원점으로(A4). 2번은 바퀴가 한쪽 끝에만 달려 중심이 치우쳐 뺀다(1번 화면 그대로)
import asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.meta["lift"][str(len(A.steps) + 1)] = A.meta["lift"][str(len(A.steps))]   # 완성 화면(34)도 바퀴가 바닥에 닿게 33번과 같은 올림(큐보는 floor_lift_all 이 완성 화면을 안 잰다)
import stepchecks; stepchecks.apply(A, "remotefan")

# ── 03 부품 정리(1차, 책 그림에서 읽음). LIST 와 다른 것은 진행기록.md 메모
_NONE = "없음(합치는 단계)"
USED = {1: "713프레임 2, 2단블록 4, 37프레임 1", 2: "T축 2, 중간바퀴 2", 3: "T축 2, 중간바퀴 2", 4: "3단블록 4, 2단블록 4", 5: "115프레임 2",
        6: "215프레임 2, 59프레임 1", 7: "DC모터 1, 59프레임 1", 8: "35프레임 1, 39프레임 1, 3단블록 4", 9: _NONE, 10: "리벳 4, 35프레임 1",
        11: "59프레임 1", 12: "서보모터 1, 메인보드 1 (영점 잡기 안내, 조립 아님 — 13번·31번에서 이 부품을 쓴다)", 13: "둥근서보혼 1", 14: "리벳 2, 35프레임 1, 12볼트 1", 15: _NONE,
        16: "35프레임 1, 서보고정볼트 1", 17: "3단블록 2", 18: "515프레임 1", 19: "35프레임 1, 3단블록 2", 20: _NONE, 21: "515프레임 1", 22: _NONE,
        23: "135도 브라켓 2, 35프레임 1, 5볼트 4, 너트 4", 24: "리벳 2, 큰기어 1, 12볼트 2, 너트 2",
        25: "215프레임 2, EVA 스펀지 2, 29프레임 2, 8볼트 4, 너트 4 (2벌)", 26: "리벳 4, 17프레임 2 (2벌)",
        27: "5볼트 2, 너트 2", 28: "5볼트 2, 너트 2", 29: "부시 1, T축 1", 30: "리벳 2, 15프레임 1", 31: "리튬인산철 SET 1", 32: _NONE, 33: _NONE}
for _i, _u in USED.items():
    A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

# ── 04 창고 정리(1차): 1 = 바퀴 몸, 2 = 머리(모터·서보), 3 = 따로 만드는 묶음. 둘째 날개 복사(copy_to_slot 창고 4)는 26번을 만들 때
_SLOT = {**{i: 1 for i in range(1, 7)}, **{i: 2 for i in range(7, 13)}, 13: 3, 14: 3, **{i: 2 for i in range(15, 19)}, 19: 3, 20: 2, 21: 2, 22: 1,
         23: 2, 24: 2, 25: 3, 26: 3, 27: 2, 28: 2, **{i: 1 for i in range(29, 34)}}
for _i, _sl in _SLOT.items(): A.steps[_i - 1].kw["slot"] = _sl
_HIST = {1: "창고 1에서 시작 → 그룹 1", 7: "창고 2에서 새로 조립", 13: "창고 3에서 새로 조립", 15: "창고 3에서 불러와서 창고 2 조립품(11번)과 합침",
         19: "창고 3에서 새로 조립", 20: "창고 3에서 불러와서 창고 2 조립품과 합침", 22: "창고 2에서 불러와서 6번 + 21번 합침", 23: "창고 2에서 새로 조립",
         25: "창고 3에서 새로 조립(2개 만들기)", 27: "창고 3에서 불러와서 24번 조립품과 합침", 28: "창고 4에서 둘째 날개를 불러와서 합침", 29: "창고 2에서 불러와서 본체와 합침"}
for _i, _h in _HIST.items(): A.steps[_i - 1].kw["history"] = _h
_R = lambda a, b: set(range(a, b + 1))
_HEAD = _R(7, 11) | _R(13, 18)
_SHOW = {**{k: _R(1, k - 1) for k in range(1, 7)}, **{k: _R(7, k - 1) for k in range(7, 12)}, 12: set(), 13: set(), 14: {13}, 15: _R(7, 11) | {13, 14},
         **{k: {j for j in _HEAD if j < k} for k in range(16, 19)}, 19: set(), 20: _HEAD | {19}, 21: _HEAD | {19, 20}, 22: _R(1, 21), 23: set(), 24: {23},
         25: set(), 26: {25}, 27: _R(23, 26), 28: _R(23, 27), **{k: _R(1, k - 1) for k in range(29, 34)}}
_SHOW[8] = set()   # 8번은 모터·59프레임 없이 두 판만(책 8번)
for _k, _v in _SHOW.items():
    if _k > 12: _v = (_v | {12}) if (_k == 13 or 13 in _v) else (_v - {12})   # 12번 서보모터는 13번부터 서보혼 조립에 따라다닌다(메인보드는 아래에서 숨김, 31번에서 다시 씀)
    _hd = {str(_j): "다른 창고 조립품" for _j in range(1, _k) if _j not in _v}
    if 12 < _k < 31 and 12 in _v: _hd["12:1"] = "메인보드 (31번에서 사용)"   # 31번부터는 붙어 있어 보인다
    if _hd: A.steps[_k - 1].kw["hideMade"] = _hd
    _sm = [_j for _j in sorted(_v) if _SLOT[_j] != _SLOT[_k] or (_j == 12 and _k > 12)]   # 13번에서 창고 3 조립에 들어간 서보(12번 부품)는 뒤 번호에서 꺼내 보인다
    if _sm: A.steps[_k - 1].kw["showMade"] = _sm

mv.recenter_set(A, [8], slot=2)   # 두 판 묶음 가운데를 원점으로(A4) — 창고·숨김(위)을 정한 뒤에 불러야 8번 화면 부품만 센다
# 9번 이동(위 9번 블록): 8번 묶음을 가운데로 옮긴 뒤의 자세에서 계산한다(recenter_set 뒤에 불러야 함).
_Rz = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], float)   # +Y(블록 윗돌기) → +X, +X 끝돌기 → 아래
class _Turned:   # 돌린 뒤 블록의 돌기 위치(merge_shift 용)
    def __init__(s, q): s.q = q
    def peg(s, n): g = s.q.peg(n); return {"pos": _Rz @ g["pos"], "dir": _Rz @ g["dir"], "len": g["len"]}
for _pl, _hole, _gn in ((pa, "h5", "35프레임 조립"), (pb, "h1", "39프레임 조립")):   # +Z 끝 블록 → 59프레임 +Z 끝 줄 1·5열(x=±20)
    _bk = sorted([q for q in A.steps[7].parts if q.n == "3단블록" and (q.p[0] > 0) == (_pl.p[0] > 0)], key=lambda q: -q.p[2])
    s9.move_made(Group(_gn, [_pl] + _bk), _Rz, pivot=np.zeros(3), shift=tuple(merge_shift(_Turned(_bk[0]), "p1", pl3, _hole)), group=_gn, marks="auto")
    for q in _bk:   # 안내점은 받는 59프레임 구멍만(auto 는 숨긴 다른 창고 부품의 돌기까지 잡음)
        s9.kw["moveMade"]["%d:%d" % (q.step.index, q.step.parts.index(q))]["marks"] = join_marks(q, [pl3])
# ── 10 ── 교재 21쪽: +Z 끝 3단블록 2개(x=±20)의 +Z 면 위·아래 구멍(h1·h3, 가운데 없음)에 리벳 4개, 그 앞에서 35프레임(5칸 = X, 3칸 = 세로)의 네 모서리 구멍을 끼운다.
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 앞쪽 3단블록 2개의 위·아래 구멍에 리벳 4개를 꽂고 35프레임을 세워 끼웁니다.\n▣ 사용 부품: " + USED[10]
_fb = sorted([q for q in A.steps[7].parts if q.n == "3단블록" and q.p[2] > 30], key=lambda q: q.p[0])   # 9번에서 옮긴 뒤 +Z 끝 블록: [-X, +X]
_rv = []
for _b in _fb: _rv += mv.rivets(s10, _b, ["h1", "h3"], R=Rx(90), hostPose=True)   # 리벳 -y 끝이 -Z 로 블록 구멍에
mv.plate_on_rivets(s10, "35프레임", Rx(90), _rv, ["h1", "h3", "h13", "h15"])
s10.cam = (0.51, 0.99, False, None, None, None); s10.camSrc = "fit"
# ── 11 ── 교재 21쪽: 흰 59프레임(긴 9칸 = Z)을 위에서. 링 6개 = 3단블록 4개의 위 끝돌기(p2)와 DC모터 윗돌기 2개(p3·p4).
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 59프레임을 위에서 덮어 3단블록 4개의 윗돌기와 DC모터 윗돌기 2개에 끼웁니다.\n▣ 사용 부품: " + USED[11]
_bk = [q for q in A.steps[7].parts if q.n == "3단블록"]   # 9번에서 옮긴 뒤 자세
_bk = {(round(float(q.p[0])), round(float(q.p[2]))): q for q in _bk}
_mo = [q for q in A.steps[6].parts if q.n == "DC모터"][0]
_top = s11.recv("59프레임", Ry(90), {"h1": (_bk[(-20, 40)], "p2"), "h5": (_bk[(20, 40)], "p2"), "h21": (_bk[(-20, 0)], "p2"), "h25": (_bk[(20, 0)], "p2"),
                                     "h37": (_mo, "p4"), "h39": (_mo, "p3")}, hostPose=True, hover=mv.plate_hover() + mv.hovercheck.HOVER)   # 책 11번처럼 화살표 6개가 다 보이게 띄움(계산값)
s11.cam = (1.04, 0.70, False, None, None, None); s11.camSrc = "fit"
import partlib
# ── 12 ── 교재 21쪽 "서보모터 영점 잡기": 메인보드(왼쪽)와 서보모터(오른쪽, 출력축 위·선이 먼 쪽)를 나란히 보여 주는 안내 그림, OUT3 에 선. 결합 없음.
s12 = SKEL[11]; s12.kw.pop("noPart", None); s12.kw["guideOnly"] = True
s12.note = ("[교재 12] ※ 서보모터 영점 잡기\n- 케이블의 검정색 선이 화살표 방향에 위치하도록 연결\n- 메인보드 OUT3에 서보모터를 연결한 다음 전원 켜기\n- 영점 조절이 끝나면 메인보드와 분리한 다음 조립 진행"
            "\n▣ 사용 부품: " + USED[12])
def _foot(n, R): return np.abs(np.array(R, float)) @ (np.array(partlib.get(n)["size"], float) / 2)
_Rsv = np.diag([-1.0, 1.0, -1.0])   # 출력축 위, 선(모델 +z)이 -Z(책 위쪽)
_sv = s12.place("서보모터", _Rsv, (0.0, float(_foot("서보모터", _Rsv)[1]), 0.0))
_mb = s12.place("메인보드", np.eye(3), (-float(_foot("메인보드", np.eye(3))[0] + _foot("서보모터", _Rsv)[0]) - 40.0, float(_foot("메인보드", np.eye(3))[1]), 0.0))   # 상자 폭 + 간격 40
_sv.extra["loose"] = True; _mb.extra["loose"] = True
mv.recenter_set(A, [12], slot=2)   # 두 부품 가운데를 원점으로(A4)
import cubo_finish as _cf
s12.kw["bands"] = _cf.board_cables((_mb.p, _mb.R), (_sv.p, _sv.R), [], port="3")   # 메인보드 OUTPUT 3 잭(서보 쪽 선은 부품 도형에 있어 덧그리지 않는다, cubo_finish.PART_WIRES)
s12.cam = (0.22, 0.55, False, [(-69, 0, -34), (69, 48, 34), (0, 55, -48)], None, None); s12.camSrc = "fit"   # focus = 두 부품 전체가 화면 가운데
# ── 13 ── 교재 21쪽: 12번의 서보모터(출력축 위, 선 -Z)를 가져와 둥근서보혼의 육각 구멍을 출력축에 끼운다. 혼 구멍 4개는 12·3·6·9시(±X·±Z).
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 12번의 서보모터 출력축에 둥근서보혼을 끼웁니다. 혼의 구멍 4개가 12시, 3시, 6시, 9시 방향이 되게 합니다.\n▣ 사용 부품: " + USED[13]
s13.move_made(Group("서보모터", [_sv, _mb]), np.eye(3), pivot=_sv.p.copy(), shift=(-float(_sv.p[0]), 0.0, -float(_sv.p[2])), noGuide=True, hover=0.01)   # 책에 옮기는 화살표 없음 — 서보만 가운데로(A4). 숨긴 메인보드도 같이 밀어 상자가 겹치지 않게
_hn = s13.recv("둥근서보혼", orient("둥근서보혼", {"홀면 +y": "아래"}), {"hex": (_sv, "p1")}, hostPose=True)
s13.cam = (-0.15, 0.07, False, None, None, None); s13.camSrc = "fit"   # 바로 위에서 본 그림(화면 위 = -Z), mkfit3d 축 원점을 그림 가운데로
# ── 14 ── 교재 21쪽: 혼의 3시·9시 구멍(±X)에 리벳 2개, 그 위에 35프레임(긴 5칸 = Z, 3칸 = X)을 얹고 12볼트를 판 → 혼 가운데 → 서보 축에 박는다.
# 볼트 구멍 = 5칸 중 선 쪽(-Z) 끝에서 2번째 칸의 가운데 줄(h11) → 판은 축에서 +Z 로 3칸, -Z 로 1칸. 리벳 2개는 그 칸의 1·3줄(h10·h12).
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 혼의 3시·9시 구멍에 리벳 2개를 꽂고 35프레임을 얹은 뒤 12볼트로 서보모터 축에 고정합니다. 서보모터 방향에 주의합니다.\n▣ 사용 부품: " + USED[14]
_hx = sorted([h for h in ("h1", "h2", "h3", "h4") if abs(float(_hn.hole(h)["pos"][2] - _hn.hole("hex")["pos"][2])) < 1.0], key=lambda h: float(_hn.hole(h)["pos"][0]))   # 3시·9시 = 축과 같은 z, [-X, +X]
_rv14 = mv.rivets(s14, _hn, _hx, hostPose=True)
_pl14 = mv.plate_on_rivets(s14, "35프레임", Ry(90), _rv14, ["h10", "h12"])
_bt14 = s14.attach("12볼트", np.eye(3), {"p1": (_pl14, "h11")}, dir=[0, 1, 0], joinOrder=3)
_bt14.extra["pegDepth"] = _bt14.conn["pegs"][0]["len"]   # 화살표 꼬리 = 긴 볼트 나사 끝(G2 ⑤)
s14.cam = (2.26, 0.93, False, None, None, None); s14.camSrc = "fit"
_h14 = {id(q): q.extra.get("hover") for st in A.steps[:12] for q in st.parts}
mv.auto_hover(A)   # 13·14번 띄움(계산). 위 auto_hover 는 10번 앞에서 한 번 돌았다
for st in A.steps[:12]:   # 이미 끝낸 1~12번 띄움은 그대로 둔다
    for q in st.parts:
        if _h14[id(q)] is None: q.extra.pop("hover", None)
        else: q.extra["hover"] = _h14[id(q)]
for _k in (13, 14): asmlib.floor_lift(A, _k)

# 14번 화면 범위: 12볼트 머리(띄운 자리)가 위 '창고 3번' 라벨에 가리지 않게 볼트 위 30mm 까지 한 화면에(cam focus)
_top14 = float(_bt14.p[1]) + float(_bt14.extra["hover"]) + float(_bt14.conn["pegs"][0]["len"]) / 2 + 30.0
s14.cam = (2.26, 0.93, False, [(0, 0, 29), (0, 0, -29), (0, _top14, -7)], None, None)

# ── 15 ── 교재 22쪽: 14번 서보 묶음을 눕혀(출력축 -X = 몸 쪽, 선 -Z) 35프레임 네 모서리를 11번 몸 +X 면 블록 옆돌기(y 10·30 × z 0·40)에 끼운다. 책은 +X 면이 아래로 가게 돌려 본 모습(xform).
s15 = SKEL[14]; s15.kw.pop("noPart", None); s15.kw["madeNoPart"] = True
s15.note = "[교재 15] 14번에서 만든 서보모터 묶음을 몸에 끼웁니다. 35프레임의 네 모서리 구멍이 블록 옆 돌기에 들어갑니다. 케이블 방향에 주의합니다.\n▣ 사용 부품: " + USED[15]
_Rz15 = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]], float)   # +Y(출력축) → -X
class _Plate15:   # 눕힌 뒤 35프레임의 구멍 위치(recv_shift 용)
    def hole(s, n): h = _pl14.hole(n); return dict(h, pos=_Rz15 @ h["pos"])
_sh15 = recv_shift(_Plate15(), "h1", _bk[(20, 40)], "p3")
s15.move_made(Group("14번 서보 묶음", [_sv, _hn] + _rv14 + [_pl14, _bt14]), _Rz15, pivot=np.zeros(3), shift=tuple(_sh15), dir=[1, 0, 0], group="14번 서보 묶음", recv=[_pl14])
s15.kw["moveMade"]["%d:%d" % (_pl14.step.index, _pl14.step.parts.index(_pl14))]["marks"] = [m for m in join_marks(_pl14, list(_bk.values())) if abs(m[1] - 20) > 1]   # 책 링 4개 = 모서리(가운데 줄 y=20 은 화살표 없음)
_pl14.extra["skipMates"] = ["3단블록.p4"]
s15.cam = (2.22, 1.07, False, None, None, None); s15.camSrc = "fit"
_body15 = np.array([q.p for st in A.steps[6:11] for q in st.parts], float)
_M15 = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], float)   # 15번만: 책처럼 +X 면이 아래로(-X 가 위)
_t15 = -(_M15 @ ((_body15.min(0) + _body15.max(0)) / 2))
A.meta["xform"] = [{"at": 15, "m": _M15.tolist(), "t": [round(float(v), 1) for v in _t15]}, {"at": 16, "m": np.eye(3).tolist(), "t": [0.0, 0.0, 0.0]}]   # 16번부터 눕힌 자연 자세

# ── 16 ── 교재 22쪽: 서보 바닥(+X) 돌기 2개(z=10·30)에 35프레임(5칸 = Z, 3칸 = Y)의 가운데 줄 2·4번째 구멍, 가운데 구멍으로 서보고정볼트를 서보 나사 구멍(가운데 돌기 안)에.
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 서보모터 바닥의 돌기 2개에 35프레임을 끼우고 가운데 구멍으로 서보고정볼트를 박아 고정합니다.\n▣ 사용 부품: " + USED[16]
_pl16 = s16.recv("35프레임", _Rz15 @ Ry(90), {"h11": (_sv, "p2"), "h5": (_sv, "p4")}, hostPose=True, joinOrder=1)
_pl16.extra["skipMates"] = ["서보모터.p3"]   # 가운데 돌기(볼트 자리)는 책에 초록 화살표 없음
_bt16 = s16.attach("서보고정볼트", np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], float), {"p1": (_pl16, "h8")}, dir=[1, 0, 0], joinOrder=2)
_bt16.extra["pegDepth"] = _bt16.conn["pegs"][0]["len"]
s16.cam = (1.99, 1.04, False, None, None, None); s16.camSrc = "fit"
_h16 = {id(q): q.extra.get("hover") for st in A.steps[:14] for q in st.parts}
mv.auto_hover(A)
for st in A.steps[:14]:   # 1~14번 띄움은 그대로
    for q in st.parts:
        if _h16[id(q)] is None: q.extra.pop("hover", None)
        else: q.extra["hover"] = _h16[id(q)]
for _k in (14, 15, 16): asmlib.floor_lift(A, _k)

# ── 17 ── 교재 22쪽: 3단블록 2개(긴 축 = 세로)를 16번 35프레임 바깥 면(+X) 네 모서리에 — 블록 하나당 링 2개(그 열의 윗줄·아랫줄, 5칸 방향 1열·5열). 가운데 옆돌기는 화살표 없음.
s17 = SKEL[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 3단블록 2개의 옆 돌기를 35프레임의 네 모서리 구멍에 끼웁니다.\n▣ 사용 부품: " + USED[17]
_B17 = orient("3단블록", {"돌기면 +x": "위", "돌기면 -z": "-X"})   # 긴 축 = 세로, 옆 돌기가 프레임 쪽(-X), 구멍 면 = ±Z
_b17 = []
for _lo, _hi in (("h1", "h3"), ("h13", "h15")):   # z=40 열, z=0 열 (아랫줄 y=10, 윗줄 y=30)
    _q = s17.attach("3단블록", _B17, {"p8": (_pl16, _lo), "p7": (_pl16, _hi)}, hostPose=True)
    _q.extra["skipMates"] = ["3단블록.p6"]   # 가운데 옆돌기는 책에 초록 화살표 없음
    _b17.append(_q)
s17.cam = (1.94, 1.05, False, None, None, None); s17.camSrc = "eye"
_h17 = {id(q): q.extra.get("hover") for st in A.steps[:16] for q in st.parts}
mv.auto_hover(A)
for st in A.steps[:16]:   # 1~16번 띄움은 그대로
    for q in st.parts:
        if _h17[id(q)] is None: q.extra.pop("hover", None)
        else: q.extra["hover"] = _h17[id(q)]
for _k in (15, 16, 17): asmlib.floor_lift(A, _k)

# ── 18 ── 교재 22쪽: 515프레임(폭 5칸=Z, 길이 15칸=X)을 두 블록 아래 끝돌기(p2)에. 서보 쪽(-X) 끝에서 5번째 칸(책 '5칸' 괄호), 폭 1·5열. 격자 18_U 링 = 11칸(+X 끝부터) 1·5줄.
s18 = SKEL[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] 515프레임의 끝에서 5칸 자리에 두 블록의 아래 돌기를 끼웁니다.\n▣ 사용 부품: " + USED[18]
_pl18 = s18.recv("515프레임", np.eye(3), {"h65": (_b17[0], "p2"), "h5": (_b17[1], "p2")}, hostPose=True)
s18.cam = (2.34, 0.71, False, None, None, None); s18.camSrc = "fit"
_h18 = {id(q): q.extra.get("hover") for st in A.steps[:17] for q in st.parts}
mv.auto_hover(A)
for st in A.steps[:17]:   # 1~17번 띄움은 그대로
    for q in st.parts:
        if _h18[id(q)] is None: q.extra.pop("hover", None)
        else: q.extra["hover"] = _h18[id(q)]
for _k in (17, 18): asmlib.floor_lift(A, _k)

# ── 19 ── 교재 22쪽: 창고 3 에서 17번과 같은 벌(35프레임 + 3단블록 2)을 새로 만든다. 프레임은 세워서(5칸 = Z, 3칸 = Y, 구멍 축 X — 16·17번 프레임과 같은 방향), 블록은 +X 쪽에서 네 모서리에.
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 3단블록 2개의 옆 돌기를 35프레임의 네 모서리 구멍에 끼워 한 벌을 더 만듭니다.\n▣ 사용 부품: " + USED[19]
_pl19 = s19.place("35프레임", _Rz15 @ Ry(90), (0, 15.0, 0))   # 새 창고 첫 부품. 세운 높이 30 의 절반 = 바닥에 닿음
_b19 = []
for _lo, _hi in (("h1", "h3"), ("h13", "h15")):   # z=40 열 쪽, z=0 열 쪽(17번과 같은 짝)
    _q = s19.attach("3단블록", _B17, {"p8": (_pl19, _lo), "p7": (_pl19, _hi)})
    _q.extra["skipMates"] = ["3단블록.p6"]   # 가운데 옆돌기는 책에 초록 화살표 없음
    _b19.append(_q)
s19.cam = (2.11, 0.92, False, None, None, None); s19.camSrc = "fit"
_h19 = {id(q): q.extra.get("hover") for st in A.steps[:18] for q in st.parts}
mv.auto_hover(A)
for st in A.steps[:18]:   # 1~18번 띄움은 그대로
    for q in st.parts:
        if _h19[id(q)] is None: q.extra.pop("hover", None)
        else: q.extra["hover"] = _h19[id(q)]
asmlib.floor_lift(A, 19)

# ── 20 ── 교재 22쪽: 19번 벌을 515프레임의 서보에서 가장 먼 끝 줄(+X, 15번째 칸) 폭 1·5열에 블록 아래 끝돌기(p2)로 끼운다(격자 20_U 링 = 끝 줄 1·5열). 방향은 17번 벌과 같다(돌리지 않고 옮기기만).
s20 = SKEL[19]; s20.kw.pop("noPart", None); s20.kw["madeNoPart"] = True
s20.note = "[교재 20] 19번에서 만든 묶음을 515프레임의 반대쪽 끝 줄에 끼웁니다. 두 블록의 아래 돌기가 양 옆 끝 구멍에 들어갑니다.\n▣ 사용 부품: " + USED[20]
_sh20 = merge_shift(_b19[0], "p2", _pl18, "h75")
s20.move_made(Group("19번 벌", [_pl19] + _b19), np.eye(3), pivot=np.zeros(3), shift=tuple(_sh20), dir=[0, 1, 0], group="19번 벌")
for q in _b19:   # 안내점은 받는 515프레임 구멍만
    s20.kw["moveMade"]["%d:%d" % (q.step.index, q.step.parts.index(q))]["marks"] = join_marks(q, [_pl18])
asmlib.floor_lift(A, 20)
# 20번 화면 범위: 떠 있는 벌이 왼쪽 칩에 가리지 않게, 이 번호에 보이는 부품 전체(떠 있는 벌 포함)의 상자를 한 화면에(cam focus, 14번 방식 — 점은 부품 상자에서 계산)
_up20 = {id(q): np.array([0.0, s20.kw["moveMade"]["%d:%d" % (q.step.index, q.step.parts.index(q))]["hover"], 0.0]) for q in [_pl19] + _b19}
_bx20 = [(q.p + _up20.get(id(q), 0), np.abs(q.R) @ (mv._size(q) / 2)) for _j in _SHOW[20] for _i, q in enumerate(A.steps[_j - 1].parts) if "%d:%d" % (_j, _i) not in s20.kw["hideMade"]]
_lo20 = np.min([c - h for c, h in _bx20], axis=0); _hi20 = np.max([c + h for c, h in _bx20], axis=0)
_set20 = [(q.p, np.abs(q.R) @ (mv._size(q) / 2)) for q in [_pl19] + _b19]
_pad20 = float(np.max(np.max([c + h for c, h in _set20], axis=0) - np.min([c - h for c, h in _set20], axis=0)))   # 왼쪽 칩 자리만큼의 여유 = 떠 있는 벌의 가장 긴 변
_lo20[0] -= _pad20; _hi20[0] += _pad20   # 화면 중심은 보이는 부품 가운데로 자동이라 양쪽에 같이 준다
s20.cam = (2.50, 0.77, False, [(x, y, z) for x in (_lo20[0], _hi20[0]) for y in (_lo20[1], _hi20[1]) for z in (_lo20[2], _hi20[2])], None, None); s20.camSrc = "fit"

# ── 21 ── 교재 23쪽: 515프레임 1장(18번 아래판과 같은 x 범위)을 두 블록 벌의 위 끝돌기(p1) 4개에 위에서. 격자 21_U 링 = +X 끝 줄(1번째 칸)·11번째 칸의 폭 1·5열.
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 21] 515프레임을 네 블록의 위 돌기에 끼웁니다. ※ 케이블 모양 주의.\n▣ 사용 부품: " + USED[21]
_pl21 = s21.recv("515프레임", np.eye(3), {"h65": (_b17[0], "p1"), "h5": (_b17[1], "p1"), "h75": (_b19[0], "p1"), "h15": (_b19[1], "p1")}, hostPose=True)
s21.cam = (2.57, 1.05, False, None, None, None); s21.camSrc = "fit"
_h21 = {id(q): q.extra.get("hover") for st in A.steps[:20] for q in st.parts}
mv.auto_hover(A)
for st in A.steps[:20]:   # 1~20번 띄움은 그대로
    for q in st.parts:
        if _h21[id(q)] is None: q.extra.pop("hover", None)
        else: q.extra["hover"] = _h21[id(q)]
for _k in (20, 21): asmlib.floor_lift(A, _k)

# ── 22 ── 교재 23쪽 "6 + 21": 7~21번 묶음(12번 메인보드 제외)을 세워(515프레임 긴 방향 = 위아래, 서보·모터 쪽이 위, 19번 벌 끝이 아래) 19번 블록 2개의 바깥 옆돌기 p3·p5 4개를 바닥 713프레임(+X 판) 구멍 x=30·70 × z=±10 에.
# 방향 근거: 22.jpg 에서 6번 59프레임(-X)이 왼쪽 → 카메라 +Z 쪽. 머리가 기둥의 오른쪽(+X)으로 튀어나오고 DC모터 뒷면(cross_back, 옛 -Z 끝)이 +X = 29·30번 기어 면(00.jpg 기어가 메인보드 반대쪽). 링 4개 ↔ 바닥 구멍 투영(카메라 22_P).
s22 = SKEL[21]; s22.kw.pop("noPart", None); s22.kw["madeNoPart"] = True
s22.note = "[교재 22] 6번 바퀴 몸과 21번 묶음을 합칩니다. 묶음을 세워서 맨 아래 블록의 옆 돌기 4개를 바퀴 몸 바닥 판의 구멍에 끼웁니다.\n▣ 사용 부품: " + USED[22]
_R22 = np.array([[0, 0, -1], [-1, 0, 0], [0, 1, 0]], float)   # 옛 +X → 아래(-Y), 옛 +Z → -X, 옛 +Y → +Z
class _Turned22:   # 세운 뒤 블록의 돌기 위치(merge_shift 용)
    def __init__(s, q): s.q = q
    def peg(s, n): g = s.q.peg(n); return {"pos": _R22 @ g["pos"], "dir": _R22 @ g["dir"], "len": g["len"]}
_head = [q for j in range(7, 22) if j != 12 for q in A.steps[j - 1].parts] + [A.steps[11].parts[0]]   # 12:0 = 서보모터
_sh22 = merge_shift(_Turned22(_b19[0]), "p5", pl2, "h34")
s22.move_made(Group("머리·목 묶음", _head), _R22, pivot=np.zeros(3), shift=tuple(_sh22), dir=[0, 1, 0], group="머리·목 묶음")
for q in _head:   # 안내점은 책 링 4개(19번 블록 바깥 옆돌기 → 바닥 구멍)만
    s22.kw["moveMade"]["%d:%d" % (q.step.index, q.step.parts.index(q))]["marks"] = [m for m in join_marks(q, [pl2]) if abs(m[2]) > 1] if q in _b19 else []   # 가운데 p4(z=0)는 책에 화살표 없음
s22.cam = (0.38, 0.72, False, None, None, None); s22.camSrc = "fit"
_h22 = {id(q): q.extra.get("hover") for st in A.steps[:21] for q in st.parts}
mv.auto_hover(A)
for st in A.steps[:21]:   # 1~21번 띄움은 그대로
    for q in st.parts:
        if _h22[id(q)] is None: q.extra.pop("hover", None)
        else: q.extra["hover"] = _h22[id(q)]
for _k in (21, 22): asmlib.floor_lift(A, _k)
_low22 = asmlib._view_low(A, 22)[0]   # 22번은 앞 번호 바퀴 몸이 같이 보인다(바퀴 y<0) — 화면에 보이는 모든 부품 기준 올림
if _low22 is not None and _low22 < 0: A.meta["lift"]["22"] = max(float(np.ceil(-_low22 - 1e-9)), A.meta["lift"].get("22", 0))

# ── 23 ── 교재 23쪽: 새 창고 2. 35프레임(5칸 = X, 3칸 = Z)의 윗면에 135도 브라켓 2개(점대칭: 1·2번째 칸 × 1번째 줄, 4·5번째 칸 × 3번째 줄, 꺾인 팔은 긴 쪽 바깥으로 비스듬히 위)를 얹고 5볼트 4개(위)·너트 4개(아래)로 조인다. 링 4곳 = 격자 23_P.
import partlib
s23 = SKEL[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 35프레임 양 끝에 135도 브라켓 2개를 서로 반대쪽 줄에 놓고 5볼트 4개와 너트 4개로 조입니다. 브라켓의 꺾인 팔은 바깥쪽 위로 향합니다.\n▣ 사용 부품: " + USED[23]
pl23 = s23.place("35프레임", np.eye(3), (0, 2.5, 0))   # 새 창고 첫 부품. 긴 5칸 = X
_br23 = []
for _R23, _holes in ((Ry(180) @ Rz(45), ("h1", "h4")), (Rz(45), ("h15", "h12"))):   # 45° 돌려 구멍 3개 다리를 판에 눕힌다(꺾임에 가까운 h3 가 판 끝 칸, h5 가 안쪽 칸). 구멍 2개 다리(h1·h2)가 바깥 위로 뻗는다
    _off23 = (pl23.hole(_holes[0])["len"] + next(h for h in partlib.get("135도 브라켓")["holes"] if h["id"] == "h3")["len"]) / 2   # 판 구멍 + 브라켓 구멍 길이의 절반씩(계산값). 비스듬한 몸통은 place_rest 의 상자 높이로 재면 뜬다
    _br = s23.place_next("135도 브라켓", _R23, "h3", pl23, _holes[0], (0, _off23, 0), joinOrder=1, dir=[0, 1, 0])   # 구멍끼리 겹침(브라켓에 돌기 없음) — 안내선은 볼트가 낸다
    _br23.append(_br)
_bt23 = [s23.attach("5볼트", np.eye(3), {"p1": (_br, _h)}, joinOrder=2) for _br in _br23 for _h in ("h3", "h5")]
for _b in _bt23:
    _b.extra["pegDepth"] = _b.conn["pegs"][0]["len"]
_nt23 = [s23.recv("너트", np.eye(3), {"h1": (_b, "p1")}, joinOrder=3) for _b in _bt23]
s23.cam = (-0.96, 0.90, False, None, None, None); s23.camSrc = "fit"
# ── 24 ── 교재 23쪽: 판 아래에 큰기어. 리벳 2개를 기어의 마주 보는 둘레 구멍(±X)에 먼저 꽂고 23번 판 묶음을 얹은 뒤, 12볼트 2개를 판(3번째 칸의 1·3줄)에서 기어의 남은 둘레 구멍(±Z)으로 넣고 아래 너트 2개로 조인다.
s24 = SKEL[23]; s24.kw.pop("noPart", None)
s24.note = "[교재 24] 큰기어에 리벳 2개를 꽂고 23번 판을 올린 뒤 12볼트 2개와 너트 2개로 고정합니다. 기어는 판 아래에 있습니다.\n▣ 사용 부품: " + USED[24]
_gr24 = s24.place_rest("큰기어", np.eye(3), "h3", pl23, "h8", (0, -1, 0), dir=[0, -1, 0], hover=0.01)   # 바탕(작업대) — 판이 위에서 내려온다(G19 0.01)
_rv24 = mv.rivets(s24, _gr24, ["h1", "h5"])
for _r in _rv24: _r.extra["joinOrder"] = 0.1   # 사람 손 순서: 리벳을 기어에 먼저 → 판 묶음(move_made 는 1) → 12볼트 → 너트
s24.move_made(Group("판 묶음", list(s23.parts)), np.eye(3), pivot=np.zeros(3), dir=[0, 1, 0], group="판 묶음", recv=[pl23])
for _q in s23.parts:   # 안내점은 판이 리벳 위로 내려오는 곳(책 초록 링)만
    s24.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["marks"] = join_marks(_q, _rv24) if _q is pl23 else []
s24.nutGear = True
_bt24 = [s24.attach("12볼트", np.eye(3), {"p1": (pl23, _h)}, dir=[0, 1, 0], joinOrder=3) for _h in ("h7", "h9")]
for _b in _bt24:
    _b.extra["pegDepth"] = _b.conn["pegs"][0]["len"]
_nt24 = [s24.recv("너트", np.eye(3), {"h1": (_b, "p1")}, joinOrder=4) for _b in _bt24]
s24.cam = (-0.65, 0.89, False, None, None, None); s24.camSrc = "eye"
_h24 = {id(q): q.extra.get("hover") for st in A.steps[:22] for q in st.parts}
mv.auto_hover(A)
for st in A.steps[:22]:   # 1~22번 띄움은 그대로
    for q in st.parts:
        if _h24[id(q)] is None: q.extra.pop("hover", None)
        else: q.extra["hover"] = _h24[id(q)]
for _b in _nt24: _b.extra["hover"] += 2 * partlib.get("큰기어")["size"][1]   # 아래 너트가 큰기어에 가려지지 않게 기어 두께의 2배만큼 더 내린다(계산값)
for _k in (23, 24): asmlib.floor_lift(A, _k)

# ── 25 ── 교재 23쪽: 새 창고 3. 29프레임(바닥) / EVA 스펀지 / 215프레임, 8볼트 2(위) · 너트 2(아래). 215 먼 줄(-Z) 7·15번째 칸 = 스펀지 1·9번째 구멍 = 29프레임 1·9번째 칸.
s25 = SKEL[24]; s25.kw.pop("noPart", None)
s25.note = "[교재 25] 215프레임, EVA 스펀지, 29프레임을 겹치고 8볼트 2개와 너트 2개로 고정합니다. 215프레임의 끝에서 7번째 칸부터 볼트를 넣습니다.\n▣ 사용 부품: " + USED[25]
_pl29 = s25.place("29프레임", np.eye(3), (0, 2.5, 0))
_sp25 = s25.place_rest("EVA 스펀지", np.eye(3), "h1", _pl29, "h1", (0, 1, 0), dir=[0, 1, 0], joinOrder=1)
_pl215 = s25.place_rest("215프레임", np.eye(3), "h7", _sp25, "h1", (0, 1, 0), dir=[0, 1, 0], joinOrder=2)
_bt25 = [s25.attach("8볼트", np.eye(3), {"p1": (_pl215, _h)}, dir=[0, 1, 0], joinOrder=3) for _h in ("h7", "h15")]
for _b in _bt25:
    _b.extra["pegDepth"] = _b.conn["pegs"][0]["len"]
_nt25 = [s25.recv("너트", np.eye(3), {"h1": (_b, "p1")}, joinOrder=4) for _b in _bt25]
mv.recenter_set(A, [25], slot=3)
s25.cam = (-0.15, 0.74, False, None, None, None); s25.camSrc = "fit"
# ── 26 ── 교재 23쪽: 215프레임 먼 줄 8·14번째 칸에 리벳 2, 17프레임(1×7) 1·7번째 구멍. 25~26번 2개 만들기 = 둘째 벌은 창고 4 에 복사(28번에서 씀).
s26 = SKEL[25]; s26.kw.pop("noPart", None)
s26.note = "[교재 26] 215프레임에 리벳 4개(2벌)를 꽂고 17프레임을 끼웁니다. 25~26번까지 2개 만듭니다.\n▣ 사용 부품: " + USED[26]
_rv26 = mv.rivets(s26, _pl215, ["h8", "h14"])
_pl17 = mv.plate_on_rivets(s26, "17프레임", np.eye(3), _rv26, ["h1", "h7"])
s26.cam = (-0.06, 0.71, False, None, None, None); s26.camSrc = "fit"
_cp26 = s26.copy_to_slot(Group("25~26번 한 벌", [q for q in A.parts if q.step.index in (25, 26)]), 4, "25~26번 둘째 벌", until=28)
_h26 = {id(q): q.extra.get("hover") for st in A.steps[:24] for q in st.parts}
mv.auto_hover(A)
for st in A.steps[:24]:   # 1~24번 띄움은 그대로
    for q in st.parts:
        if _h26[id(q)] is None: q.extra.pop("hover", None)
        else: q.extra["hover"] = _h26[id(q)]
for _q in [_sp25, _pl215] + _bt25: _q.extra["hover"] += partlib.get("EVA 스펀지")["size"][2] / 2   # 책 25번처럼 아래 29프레임이 75폭 스펀지에 가려지지 않게 위 묶음을 스펀지 폭의 절반만큼 더 띄운다(계산값)
for _k in (25, 26): asmlib.floor_lift(A, _k)
# 책처럼 215프레임 양 끝까지 한 화면에(cam focus) — 215 두 끝, 스펀지 +X 끝, 띄운 맨 위 부품
for _st, _tops in ((s25, _bt25), (s26, [_pl17])):
    _L = float(partlib.get("215프레임")["size"][0]) / 2; _S = float(partlib.get("EVA 스펀지")["size"][0]) / 2
    _top = max(float(q.p[1]) + float(q.extra.get("hover") or 0) for q in _tops)
    _fp = np.array([(float(_pl215.p[0]) - _L, 0, 0), (float(_sp25.p[0]) + _S, 0, 0), (float(_sp25.p[0]), _top, 0)])
    _fp = _fp.mean(0) + (_fp - _fp.mean(0)) * (1.0 if _st is s25 else 0.7)   # 화면이 focus 둘레에 여백을 크게 두므로 0.7 배로 좁힌다
    _st.cam = (_st.cam[0], _st.cam[1], False, [tuple(round(float(v), 1) for v in q) for q in _fp], None, None)

# ── 27·28 ── 교재 24쪽: 25~26번 날개를 135도 브라켓의 꺾인 팔(구멍 2개) h1·h2 에 붙인다. 215 자유 끝에서 3번째 칸의 두 줄(h18·h3)이 h1·h2 에 겹치고, 215 의 17프레임 면이 팔 뒤(바깥)에 닿는다. 5볼트 머리는 브라켓 앞, 너트는 215 뒤. 둘째 날개는 점대칭.
def _axes(x, y):   # 부품 로컬 x·y 축이 볼 세계 방향으로 회전행렬(z = x × y)
    x, y = np.array(x, float), np.array(y, float)
    return np.column_stack([x, y, np.cross(x, y)])
def _wing(n, br, wing, group, joinW):
    s = SKEL[n - 1]; s.kw.pop("noPart", None)
    pl = [q for q in wing if q.n == "215프레임"][0]
    ah, wh = br.hole("h1"), pl.hole("h18")
    nb = np.array(ah["dir"], float)   # 팔 뒤(바깥) 면 방향
    Rw = _axes(br.R @ np.array([0.0, 0, 1]), -nb)   # 215 긴 축(자유 끝→반대 끝) = 판 Z, 17프레임 면(+y) → 팔
    tgt = ah["pos"] + nb * (ah["len"] + wh["len"]) / 2
    s.move_made(Group(group, wing), Rw, pivot=wh["pos"], shift=tuple(tgt - wh["pos"]), dir=[float(v) for v in nb], group=group, recv=[pl])
    Rb = _axes(br.R @ np.array([0.0, 0, -1]), -nb)    # 볼트 축(-y) = 팔 뒤 쪽
    bts = [s.attach("5볼트", Rb, {"p1": (br, h)}, joinOrder=joinW + 1) for h in ("h1", "h2")]
    for b in bts:
        b.extra["pegDepth"] = b.conn["pegs"][0]["len"]
    nts = [s.recv("너트", Rb, {"h1": (b, "p1")}, joinOrder=joinW + 2) for b in bts]
    for q in wing:   # 안내점은 215 의 링 2곳(책 초록 링)만
        s.kw["moveMade"]["%d:%d" % (q.step.index, q.step.parts.index(q))]["marks"] = join_marks(q, bts) if q is pl else []
    return s, bts, nts
# 책 27·28 은 24번 기어 판 묶음을 손에 들어 기울인 구도다. 카메라(화면 roll 0)가 아니라 모델 자세를 돌린다(3_번호하나 '부품 방향이 다르면', G14 move_made + tiltjoin 의 obb.align_R).
# 아래 up·right = 27_P / 28_U 격자 카메라(mkfit3d)가 푼 책 화면의 위·오른쪽(눕힌 원래 모델 좌표, up 은 right 에 직각인 가장 덜 기울인 값). 그 up 을 세계 +Y 로, right 를 수평으로 보내는 회전.
import obb
def _tilt(up, right): return obb.align_R({tuple(up): np.array([0.0, 1, 0]), tuple(right): np.array([right[0], 0.0, right[2]])})
_T27 = _tilt((0.2514, 0.8803, -0.4024), (-0.4664, 0.4744, 0.7466))
_T28 = _tilt((-0.156, 0.9449, -0.2877), (0.4504, 0.3273, 0.8307))
_panel = list(s23.parts) + list(s24.parts)
_pv = np.array(pl23.p, float)   # 회전 중심 = 35프레임 가운데
def _turn(s, M, parts): s.move_made(Group("판 묶음", parts), M, pivot=_pv, dir=[0, 1, 0], hover=0.01, group="판 묶음", noGuide=True)
_w1 = [q for q in A.parts if q.step.index in (25, 26) and not q.extra.get("copyOf")]
_turn(SKEL[26], _T27, _panel)
s27, _bt27, _nt27 = _wing(27, _br23[1], _w1, "첫 날개", 1)
s27.note = "[교재 27] 25~26번에서 만든 날개를 135도 브라켓의 꺾인 팔에 대고 5볼트 2개와 너트 2개로 조입니다. 팔의 구멍 2곳에 모두 넣습니다.\n▣ 사용 부품: " + USED[27]
s27.cam = (-2.11, 0.16, False, None, None, None); s27.camSrc = "fit"
_h27 = {id(q): q.extra.get("hover") for st in A.steps[:26] for q in st.parts}
mv.auto_hover(A)
for st in A.steps[:26]:   # 1~26번 띄움은 그대로
    for q in st.parts:
        if _h27[id(q)] is None: q.extra.pop("hover", None)
        else: q.extra["hover"] = _h27[id(q)]
asmlib.floor_lift(A, 27)
def _frame_all(st, old):   # 긴 날개 양 끝까지 한 화면에(cam focus) — 그 번호에 보이는 부품 상자(떠 있는 만큼 포함)에서 계산
    hid = st.kw.get("hideMade") or {}; mm = st.kw.get("moveMade") or {}; pts = []
    for s2 in A.steps[:st.index]:
        for i, q in enumerate(s2.parts):
            if "%d:%d" % (s2.index, i) in hid or str(s2.index) in hid or (q.extra.get("hideAt") and st.index in q.extra["hideAt"]): continue
            m = mm.get("%d:%d" % (s2.index, i)); e = m if m else (q.extra if s2 is st else {})
            up = np.array(e.get("dir") or [0, 0, 0], float) * float(e.get("hover") or 0)
            h = np.abs(q.R) @ (mv._size(q) / 2); pts += [q.p + up - h, q.p + up + h]
    lo, hi = np.min(pts, axis=0), np.max(pts, axis=0); mid = (lo + hi) / 2; half = (hi - lo) / 2 * old
    st.cam = (st.cam[0], st.cam[1], False, [tuple(round(float(v), 1) for v in (mid + half * np.array(c))) for c in ((x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1))], None, None)
_frame_all(s27, 1.0)
_w2 = [q for q in A.parts if q.step.index == 26 and q.extra.get("copyOf")]
_turn(SKEL[27], _T28 @ _T27.T, _panel + _w1 + _bt27 + _nt27)   # 첫 날개가 붙은 묶음째 28번 책 자세로
s28, _bt28, _nt28 = _wing(28, _br23[0], _w2, "둘째 날개", 1)
s28.note = "[교재 28] 창고의 둘째 날개를 반대쪽 135도 브라켓의 꺾인 팔에 대고 5볼트 2개와 너트 2개로 조입니다. 첫 날개와 반대 방향(풍차 날개 모양)이 됩니다.\n▣ 사용 부품: " + USED[28]
s28.cam = (-1.04, 1.69, False, None, None, None); s28.camSrc = "fit"
_h28 = {id(q): q.extra.get("hover") for st in A.steps[:27] for q in st.parts}
mv.auto_hover(A)
for st in A.steps[:27]:   # 1~27번 띄움은 그대로
    for q in st.parts:
        if _h28[id(q)] is None: q.extra.pop("hover", None)
        else: q.extra["hover"] = _h28[id(q)]
asmlib.floor_lift(A, 28)
_frame_all(s28, 0.65)

# ── 29 ── 교재 24쪽: 창고 2 의 기어 판 묶음(23~28번)을 세워 머리의 DC모터 뒷면 cross_back 에 붙인다. 축 = 세계 X: 35프레임(pl23) +Y(볼트·브라켓 면) → +X(앞), 긴 5칸(X) → +Y, Z → -Z.
# 순서(안→밖) 모터 → 부시 → 큰기어+판 → T축(머리가 판 앞면과 같음). 자리는 cross_back 구멍 + 부시 길이 + 기어 h3 구멍 길이로만 계산한다.
s29 = SKEL[28]; s29.kw.pop("noPart", None)
s29.note = "[교재 29] 부시를 DC모터 뒷면 구멍 앞에 두고 23~28번에서 만든 날개 판을 대고 T축을 판과 큰기어, 부시에 지나 모터 구멍에 끼웁니다.\n▣ 사용 부품: " + USED[29]
_cb29 = np.array(_mo.hole("cross_back")["pos"], float)
_bush_h = float(partlib.get("부시")["size"][1])   # 부시 두께(부품 크기)
def _ortho(R):   # 앞 번호 기울임을 이어 곱하며 생긴 직교 오차(1e-4)를 지운다 — 안 지우면 90° 근처 오일러 변환이 0.7° 넘게 틀려 화면에서 볼트가 어긋난다
    u, _, vt = np.linalg.svd(R); return u @ vt
for _q in _panel + _w1 + _bt27 + _nt27 + _w2 + _bt28 + _nt28:
    if _q._base is None: _q._base = (_q.p.copy(), _q.R.copy())   # 만든 번호(28) 자세는 그대로 두고 29번 이동만 정리한 값으로 계산
    _q.R = _ortho(_q.R)
_M29 = np.array([[0, 1, 0], [1, 0, 0], [0, 0, -1]], float) @ pl23.R.T
_gc29 = _cb29 + np.array([_bush_h + float(_gr24.hole("h3")["len"]) / 2, 0, 0])   # 큰기어 가운데 = 부시 바깥 면 + 기어 구멍 반길이
_sh29 = _gc29 - (_M29 @ (_gr24.p - pl23.p) + pl23.p)
_grp29 = _panel + _w1 + _bt27 + _nt27 + _w2 + _bt28 + _nt28
_hv29 = _bush_h + mv.hovercheck.HOVER   # 띄움: 부시 → 판 묶음 → T축 순으로 서로 떨어지게
_hp29 = _hv29 + _bush_h + mv.hovercheck.HOVER
s29.move_made(Group("판 묶음", _grp29), _M29, pivot=pl23.p.copy(), shift=tuple(_sh29), dir=[1, 0, 0], hover=_hp29, group="판 묶음", recv=[pl23])
for _q in _grp29:
    s29.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["marks"] = [rnd(_cb29)] if _q is pl23 else []
_tx29 = s29.attach("T축", np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]], float), {"p1": (pl23, "h8")}, dir=[1, 0, 0], horizontal=True, joinOrder=3, hover=_hp29 + float(partlib.get("T축")["size"][1]) + mv.hovercheck.HOVER)
_bs29 = s29.recv("부시", mv.bush_R([-1, 0, 0]), {"h1": (_tx29, "p1")}, dir=[1, 0, 0], against=_mo, joinOrder=0.1, hover=_hv29)   # 사람 손 순서: 부시를 모터 구멍 앞에 먼저(24번 리벳과 같은 0.1) → 판 묶음(move_made 는 1) → T축(3)
s29.cam = (0.93, 1.21, False, None, None, None); s29.camSrc = "fit"
asmlib.floor_lift(A, 29)
_low29 = asmlib._view_low(A, 29)[0]   # 앞 번호 바퀴 몸도 같이 보인다(22번과 같은 방식)
if _low29 is not None and _low29 < 0: A.meta["lift"]["29"] = max(float(np.ceil(-_low29 - 1e-9)), A.meta["lift"].get("29", 0))
_frame_all(s29, 0.8)

# ── 30 ── 교재 24쪽: 세운 35프레임(pl23) 앞면(+X) 가운데 줄 h2·h14 에 리벳 2, 15프레임(긴 쪽 세로 +Y)의 h1·h5. h5·h11 리벳(24번)과 T축 머리(h8)는 15프레임이 덮는다.
s30 = SKEL[29]; s30.kw.pop("noPart", None)
s30.note = "[교재 30] 35프레임 앞면에 리벳 2개를 꽂고 15프레임을 세로로 끼웁니다.\n▣ 사용 부품: " + USED[30]
_R30 = _ortho(pl23.R)   # 35프레임 로컬 축: x → +Y, y(앞면) → +X
_rv30 = mv.rivets(s30, pl23, ["h2", "h14"], R=_R30)
_fr30 = mv.plate_on_rivets(s30, "15프레임", _R30, _rv30, ["h1", "h5"])
s30.cam = (0.95, 1.18, False, None, None, None); s30.camSrc = "fit"
asmlib.floor_lift(A, 30)
_low30 = asmlib._view_low(A, 30)[0]
if _low30 is not None and _low30 < 0: A.meta["lift"]["30"] = max(float(np.ceil(-_low30 - 1e-9)), A.meta["lift"].get("30", 0))
_frame_all(s30, 0.8)

# ── 31 ── 교재 24쪽: 12번에서 쓰고 떼어 둔 메인보드(12:1)를 바퀴 몸의 -X 쪽 흰 59프레임(6번) 위에. 링 2개 = 격자 31_P 5번째 칸(z=0, 9칸 가운데)의 2·4번째 줄(x=-60·-40) = 메인보드 아래 돌기 p1·p2.
# 방향(32.jpg): OUTPUT 핀 줄이 기둥 쪽(+X), 큰 노란 버튼이 -X·-Z, DC모터 선 자리가 +Z. 모드 불 = 교재 26쪽 작동방법 "2번 MODE".
s31 = SKEL[30]; s31.kw.pop("noPart", None); s31.kw["madeNoPart"] = True
s31.note = "[교재 31] 바퀴 몸의 흰 59프레임에 메인보드를 위에서 끼웁니다. OUTPUT 단자 쪽이 선풍기 기둥을 향하게 합니다.\n▣ 사용 부품: " + USED[31]
_pl6 = next(q for q in A.steps[5].parts if q.n == "59프레임")
_R31 = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float)   # 12번 자세에서 Y축으로 -90°: OUTPUT(-Z) → +X, 큰 버튼(-X) → -Z
class _Turned31:   # 돌린 뒤 메인보드의 돌기 위치(merge_shift 용)
    def __init__(s, q): s.q = q
    def peg(s, n): g = s.q.peg(n); return {"pos": _R31 @ (g["pos"] - s.q.p) + s.q.p, "dir": _R31 @ g["dir"], "len": g["len"]}
_sh31 = merge_shift(_Turned31(_mb), "p1", _pl6, "h24")   # p1 → x=-40, p2 → x=-60(h22)
s31.move_made(Group("메인보드", [_mb]), _R31, pivot=_mb.p.copy(), shift=tuple(_sh31), dir=[0, 1, 0], hover=float(partlib.get("메인보드")["size"][1]) + mv.hovercheck.HOVER, group="메인보드")
s31.kw["moveMade"]["12:1"]["marks"] = join_marks(_mb, [_pl6])
import cable3 as _c3
s31.kw["bands"] = [dict(_b, follow="12:1") for _b in _c3.mode_mark(_mb.p, _mb.R, 2)]   # 모드 2 (교재 26쪽)
s31.cam = (-0.59, 0.92, False, None, None, None); s31.camSrc = "fit"
asmlib.floor_lift(A, 31)
_low31 = asmlib._view_low(A, 31)[0]
if _low31 is not None and _low31 < 0: A.meta["lift"]["31"] = max(float(np.ceil(-_low31 - 1e-9)), A.meta["lift"].get("31", 0))
_hw31 = max(float(np.abs(q.p[0])) + float(np.abs(q.R @ np.array(partlib.get(q.n)["size"], float))[0]) / 2 for st in A.steps[:6] for q in st.parts if q.n in ("215프레임", "중간바퀴"))   # 책 31번은 바퀴 몸만 크게 보인다(날개·기어는 화면 밖): 바퀴 몸 상자 + 뜬 메인보드
_top31 = float(_mb.p[1]) + float(partlib.get("메인보드")["size"][1]) * 2
s31.cam = (s31.cam[0], s31.cam[1], False, [(x, y, z) for x in (-_hw31, _hw31) for y in (-float(A.meta["lift"]["31"]), _top31) for z in (-_hw31, _hw31)], None, None)

# ── 32 ── 교재 24쪽: 새 부품·링 없음. 서보모터(12:0) 선을 메인보드(12:1)의 OUTPUT 3 핀에(분홍 글 '서보모터 OUT3'). 선은 부품 도형에 있는 것만 두고 보드 쪽 잭·짧은 3선만 그린다(cubo_finish.PART_WIRES).
s32 = SKEL[31]; s32.kw["madeNoPart"] = True   # 새 부품 없음(noPart 유지, 05_조립)
s32.note = "[교재 32] ※ 서보모터 OUT3\n서보모터 케이블을 메인보드의 OUT3 단자에 꽂습니다.\n▣ 사용 부품: " + USED[32]
s32.kw["bands"] = [dict(_b) for _b in _c3.mode_mark(_mb.p, _mb.R, 2)] + _cf.board_cables((_mb.p, _mb.R), (_sv.p, _sv.R), [], port="3")
s32.kw["bookMark"] = {"type": "caution", "label": "서보모터 OUT3"}
asmlib.floor_lift(A, 32)
_low32 = asmlib._view_low(A, 32)[0]
if _low32 is not None and _low32 < 0: A.meta["lift"]["32"] = max(float(np.ceil(-_low32 - 1e-9)), A.meta["lift"].get("32", 0))
s32.cam = (-1.63, 0.43, False, [(x, y, z) for x in (-_hw31, _hw31) for y in (-float(A.meta["lift"]["31"]), _top31) for z in (-_hw31, _hw31)], None, None); s32.camSrc = "fit"   # 32_P(1.3px): 위에서 내려다봄, 위 = +X, 오른쪽 = +Z

# ── 33 ── 교재 25쪽: 새 부품·링 없음. DC모터(7:0) 선을 메인보드(12:1) 옆면 R MOTOR(로컬 +x = 세계 +Z)에(분홍 글 '오른쪽에 DC모터 연결'). 32번의 서보 OUT3 선·모드 2 불은 그대로.
import violations as _vv
s33 = SKEL[32]; s33.kw["madeNoPart"] = True   # 새 부품 없음(noPart 유지)
s33.note = "[교재 33] ※ 오른쪽에 DC모터 연결\nDC모터 선을 메인보드 오른쪽의 R MOTOR 단자에 꽂습니다.\n▣ 사용 부품: " + USED[33]
_mo33 = tuple(np.array(v, float) for v in _vv._drawn_pose(A, _mo, 33))   # 29번 이동 뒤 화면 자세
s33.kw["bands"] = [dict(_b) for _b in _c3.mode_mark(_mb.p, _mb.R, 2)] + _cf.board_cables((_mb.p, _mb.R), (_sv.p, _sv.R), [(_mo33, "R")], port="3")
s33.kw["bookMark"] = {"type": "caution", "label": "DC모터 → R MOTOR"}
asmlib.floor_lift(A, 33)
_low33 = asmlib._view_low(A, 33)[0]
if _low33 is not None and _low33 < 0: A.meta["lift"]["33"] = max(float(np.ceil(-_low33 - 1e-9)), A.meta["lift"].get("33", 0))
s33.cam = (-1.09, 0.74, False, [(x, y, z) for x in (-_hw31, _hw31) for y in (-float(A.meta["lift"]["31"]), _top31) for z in (-_hw31, _hw31)], None, None); s33.camSrc = "fit"   # 33_P(1.1px): 위에서 비스듬히, 위 = +X, 오른쪽 = +Z

# ── 완성 ── 교재 25쪽 완성 사진(00.jpg) + 26쪽 작동방법(2번 MODE, 리모컨)
A.meta["finalSlot"] = 0   # 완성 화면 = 창고 0
A.meta["lift"]["34"] = A.meta["lift"]["33"]
A.meta["finalBands"] = _cf.board_cables((_mb.p, _mb.R), (_sv.p, _sv.R), [(_mo33, "R")], port="3")
_cf.finish(A, s33, _mb, [2], (60.0, 7.5 - float(A.meta["lift"]["34"]), -float(_hw31) - 60.0), 2)
import base64, os   # 안내판 그림의 버튼 이름을 이 작품 작동방법(26쪽)대로 바꾼다
_svg = open(os.path.join(os.path.dirname(_cf.__file__), "cubo_remote.svg"), encoding="utf-8").read()
for _a, _b in ((">전진<", ">켜기<"), (">후진<", ">끄기<"), (">발사<", ">회전 멈춤<"), ('x="352" y="16"', 'x="262" y="16"'), (">미세 조종<", ">F1~F3 = 1~3단 · F4 = 회전<")):
    assert _a in _svg; _svg = _svg.replace(_a, _b)
A.meta["finalMark"]["img"] = "data:image/svg+xml;base64," + base64.b64encode(_svg.encode("utf-8")).decode()

A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("remotefan_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("remotefan_entry.js", "w", encoding="utf-8").write(js_entry(A))
    import os
    _df = json.load(open("remotefan_def.json", encoding="utf-8")) if os.path.exists("remotefan_def.json") else {}
    _df["xform"] = A.meta["xform"]; _df["lift"] = A.meta["lift"]   # 검사(바닥 기준)가 화면과 같은 세계로 잰다
    json.dump(_df, open("remotefan_def.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
