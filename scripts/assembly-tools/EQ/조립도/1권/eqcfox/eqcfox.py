# EQ로봇교실 1단계 2차시 "여우 (추가모델)"(강사용 조립도 PDF 4쪽: 1쪽 완성품·1~3번, 2쪽 4·5번·END, 3쪽 사용부품 목록, 4쪽 키트 구성)
# Asm("eqclass-1-eqcfox", ...) — eqlib.start() 가 만든다(도구가 id 를 찾는 줄)
# LIST: 2×7 프레임(파랑 판) 1, 1×2 둔각프레임(초록 꺾임) 3, M4×12볼트(대) 1, M4×8볼트(소) 4, 2단브릭 1, 3단브릭 2, 1×5 프레임(주황 5칸) 4, 1×3 프레임(주황 3칸) 2,
#       25mm 부싱축 1, 1구 부싱(회색 둥근) 1, 6mm 스페이서(대)(파랑 부싱) 1, 1×6 둥근 프레임(노랑 곡선) 1 — 합계 22 (12종)
# 번호: 책 1~5 + END 칸(노랑 곡선 꼬리 1개를 더 다는 칸이라 6번으로 만든다)
# 부품 판정(1차, 아이콘 확대): 파랑 판 = 2×7(목록표 아이콘 폭이 강아지 2×7 과 같음), 초록 = 둔각(강아지 둔각 아이콘과 같은 모양), 작은 회색 브릭 = 2단(아이콘 돌기 2·옆 구멍 3),
#   긴 회색 = 3단(아이콘 돌기 3·옆 구멍 5, 2026-12-06 구멍 셈으로 고침), 파랑 육각 부싱 = 6mm 스페이서(대)·회색 둥근 = 1구 부싱(DB 이름 추정), 노랑 곡선 = 1×6 둥근 프레임 — 추정
import os as _o, sys as _s
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, 'asmlib.py')) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
from eqlib import *
import moves as mv

A = start("eqcfox", "여우 (추가모델)", "여우 조립도 PDF 1~2쪽 (1~6단계, 6 = END 칸)", {"target": [0, 20, 0], "radius": 420, "theta": 0.6, "phi": 1.0}, __name__ == "__main__")

def step(n, note, slot=1, history=None, hide=()):
    s = A.step("[교재 %s] %s" % (n, note), noPart=True); s.kw["slot"] = slot
    if history: s.kw["history"] = history
    if hide: s.kw["hideMade"] = {str(k): g for k, g in hide}
    return s

_PAGE = {n: 1 + n // 4 for n in range(1, 7)}   # 4칸 배치: 1쪽 1~3, 2쪽 4~6(END)
for _n in range(1, 7):
    _t = "(작성 전) 조립도 PDF %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % _PAGE[_n]
    if _n == 1: step(1, _t, 1, "창고 1에서 조립 → 그룹 1")
    elif _n == 2: step(2, _t, 2, "창고 2에서 조립 → 그룹 2", [(1, "그룹 1")])                       # 책 2번: 머리만 따로(몸통 안 보임)
    elif _n == 3: step(3, _t, 1, "창고 2에서 불러와서 그룹 1에 합침")                              # 3번: 머리를 몸통에 합침
    elif _n == 4: step(4, _t, 2, "창고 2에서 조립 → 그룹 2", [(k, "그룹 1") for k in range(1, 4)])   # 책 4번: 다리 두 벌만 따로(두 벌이 함께 그려져 둘 다 만든다)
    elif _n == 5: step(5, _t, 1, "창고 2에서 불러와서 그룹 1에 합침")                              # 5번: 다리를 몸통에 합침
    else: step(_n, _t)                                                                         # 6번: 창고 1 꼬리

# 03 부품 정리(1차): 번호별 사용 부품 = LIST 합계 22
USED = {1: "2×7 프레임 1, 1×2 둔각프레임 1, 6mm 스페이서(대) 1, M4×12볼트(대) 1",
        2: "2단브릭 1, 1×3 프레임 2, 1×2 둔각프레임 2",
        3: "25mm 부싱축 1, 1구 부싱 1",
        4: "1×5 프레임 4, 3단브릭 2, M4×8볼트(소) 4",
        5: "없음(합치는 단계)",
        6: "1×6 둥근 프레임 1"}

# ── 1 ── 교재 1번(2쪽 사진): 파랑 2×7 프레임을 바닥에 눕히고, 연두 1×2 둔각프레임의 첫 구멍(h1, 평평한 쪽)을 판 한쪽 끝 줄 가운데 구멍(h20)에 얹는다 — 굽은 쪽은 판 밖(+X)으로 뻗어 위로 꺾인다.
#   M4×12볼트(대)가 위에서 둔각프레임 h1 → 판 h20 을 지나 판 아래 6mm 스페이서(대, 너트 역할)에 들어간다(E8: 볼트는 프레임 구멍에 attach, E3: 결합 전 모습).
s1 = A.steps[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 파랑 2×7 프레임 끝에 연두 둔각프레임을 얹고 M4×12볼트(대)와 스페이서로 고정합니다."
_sp = partlib.get("6mm 스페이서(대)")["size"][1]   # 판 아래 스페이서(너트) 두께만큼 판을 띄워 스페이서가 바닥에 닿게 한다(바닥 y=0)
PL = s1.place("2×7 프레임", np.eye(3), (0, _sp + partlib.get("2×7 프레임")["size"][1] / 2, 0))   # 새 창고 첫 부품(원점 중심)
OB = s1.place_rest("1×2 둔각프레임", np.eye(3), "h1", PL, "h20", (0, 1, 0), loose=True)
BO = s1.attach("M4×12볼트(대)", np.eye(3), {"p1": (OB, "h1")})
BO.extra["pegDepth"] = BO.conn["pegs"][0]["len"]   # 볼트는 끝까지 꿰인다(E3)
SP = s1.place_rest("6mm 스페이서(대)", np.eye(3), "h1", PL, "h20", (0, -1, 0), recv=True, via=(BO, "p1"), dir=(0, -1, 0), joinOrder=2)   # 너트 역할: 판 아래면에 닿게, 볼트 끝을 받는다

# ── 2 ── 교재 2번(2쪽 사진): 회색 3단브릭을 눕혀(돌기 위) 놓고, 그 위에 주황 1×3 프레임 둘을 나란히 얹어 2×3 판처럼 만든 뒤, 판 한쪽 끝(+X)에 연두 1×2 둔각프레임 귀 둘을 얹는다(굽은 쪽이 밖 +X 로 뻗어 위로 꺾임).
#   책 사진: 브릭 긴 옆면(관통 구멍 3개)과 한쪽 끝(나사 구멍)이 보이고, 브릭은 앞쪽 프레임 줄 아래에 있다 → 두 프레임이 반 칸이 아니라 한 칸(13) 엇갈려 나란히 놓이고, 브릭 돌기 p1·p2·p3 가 두 프레임 가장자리 홈(뒤 h5·h7, 앞 h4·h6)에 들어간다(EQ 홈 결합 — 사진 속 판 가장자리가 엇갈린 것으로 추정, ⚠ 근거 약함).
#   귀는 나사 없이 프레임 끝 구멍(h3) 위에 얹힌다 — 사진에 귀가 어느 구멍에 맞는지·고정 부품이 안 보임(⚠ 근거 약함).
s2 = A.steps[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 2단브릭 위에 주황 1×3 프레임 둘을 나란히 얹고, 한쪽 끝 프레임 홈에 연두 둔각프레임 귀 둘을 세워 끼웁니다(V자)."
BR = s2.place("2단브릭", np.eye(3), (0, partlib.get("2단브릭")["size"][1] / 2, 0))   # 새 창고 첫 부품(원점 중심, 바닥 위)
_RF = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)   # 프레임 긴 축 = 브릭 긴 축에 직각(±Z): 책 2번 — 귀가 프레임 긴 축 끝에서 화면 오른쪽(−Z)으로 뻗고, 브릭 돌기 p1~p3 가 모두 홈에 들어가려면 프레임이 반 칸씩 엇갈려야 한다
FA = s2.recv("1×3 프레임", _RF, {"h2": (BR, "p1")})   # 먼(−X) 프레임: 가운데 둥근 구멍 h2 에 브릭 돌기 p2 — 계산 카메라(02_B)로 겹쳐 보니 h1 짝이면 끝 구멍 h3 가 책의 흰 바탕에 찍혀 한 칸 넘침, h2 면 끝 구멍이 먼 귀 밑(책)
FB = s2.recv("1×3 프레임", _RF, {"h2": (BR, "p2")})   # 가까운(+X) 프레임: 가운데 둥근 구멍 h2 에 돌기 p3 — −Z 로 한 칸 뻗어 FA 와 엇갈린다
# 귀 = 세워진 판(책 2번: 두 주황 프레임 끝이 나란하고, 귀 한쪽 끝(둔각 평평한 쪽 끝 구멍 h1)이 프레임 끝 구멍 h3(화면 오른쪽 끝)과 직각으로 엇갈려 물리며 자유 끝(두 갈래)은 오른쪽 −Z 로 뻗는다).
#   EQ 홈 결합 = 끝 홈끼리(EQ_조립규칙 2절) — 옆 가장자리 홈(프레임 h4~h7·귀 h3~h6) 금지. 먼 귀 = FA 끝, 가까운 귀 = FB 끝, 꺾임은 먼 귀 −X·가까운 귀 +X. 들어오는 방향은 notch_join 이 정한다.
E1 = mv.notch_join(s2, "1×2 둔각프레임", R_cols((0, 0, -1), (-1, 0, 0)), "h1", FA, "h3", joinOrder=2)
E2 = mv.notch_join(s2, "1×2 둔각프레임", R_cols((0, 0, -1), (1, 0, 0)), "h1", FB, "h3", joinOrder=2)

# ── 3 ── 교재 3번: 창고 2 머리(2번)를 창고 1 몸통(1번)에 합친다. 책 03(계산 카메라 03_B): 부싱축은 가로로 누워 머리(둥근 머리)가 둔각프레임 굽은 다리 볼록한 바깥면, 1구 부싱이 브릭 너머 오른쪽 —
#   브릭은 다리 안쪽(오목한 쪽, 판 쪽)에 붙고 주황 프레임·귀는 다리 반대쪽(오른쪽)으로 뻗는다. 다리 끝 구멍 h2 와 브릭 옆 관통 구멍 h3 을 같은 줄에 놓고 축이 꿴다(E3 결합 전 모습).
#   ⚠ 근거 약함: 브릭 돌기 줄이 다리 방향과 나란한 것(ψ=0)은 03_B 기울기로 정함, 브릭 구멍(h3, 깊이 방향)은 사진에서 못 센다. 귀 하나(근접 귀 8)가 책 아래 귀 자리보다 크게 벗어남 — 2번 귀 배치 의심(보고).
s3 = A.steps[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 머리를 몸통 둔각프레임에 합치고, 25mm 부싱축을 둔각프레임 바깥에서 둔각프레임·2단브릭에 꿰어 1구 부싱으로 고정합니다."
_h2 = OB.hole("h2"); _ax = np.array(OB.R @ np.array(_h2["dir"], float)); _ax /= np.linalg.norm(_ax)   # 둔각 굽은 다리 구멍의 축
_dout = _ax if np.dot(_ax, np.array([1.0, -1.0, 0])) > 0 else -_ax                                   # 둔각 굽은 다리의 볼록한 바깥면 방향 — 축 머리가 이쪽, 머리(브릭)는 오목한 안쪽(−_dout, 책 03: 브릭이 다리 오른쪽 = 판 쪽)
_UP = (0.7071067811865476, 0.7071067811865476, 0)   # 둔각 굽은 다리가 뻗는 위쪽(바깥 방향과 직각)
TILT_DEG = 0.0   # 머리는 부싱축 하나로 달려 축 둘레로 돌 수 있다 — 책 03: 브릭 돌기 줄(로컬 y)이 다리 방향(_UP)과 나란함(계산 카메라 03_B 에서 같은 기울기)
_TILT = np.radians(TILT_DEG); _K = np.array([[0, -_dout[2], _dout[1]], [_dout[2], 0, -_dout[0]], [-_dout[1], _dout[0], 0]])
_Rt = np.eye(3) + np.sin(_TILT) * _K + (1 - np.cos(_TILT)) * _K @ _K
_Rh = _Rt @ R_cols((0, 0, -1), _UP)   # 머리 자세: 브릭 긴 축(로컬 x) = 판 폭 방향 −Z(나사 끝면이 카메라 쪽 −Z 를 봄), 돌기·주황 판(로컬 y) = 위(둔각 굽은 다리 방향), 브릭 옆 관통 구멍(로컬 z) = 부싱축 방향(+_dout, 귀는 로컬 −z = 다리 반대쪽)
assert np.allclose(_Rh @ np.array([0, 0, 1.0]), _dout, atol=1e-6)   # 축 둘레 회전이라 브릭 옆 관통 구멍 방향은 그대로
_bh = BR.hole("h2")["pos"] - np.array(BR.p, float)   # 축이 지나는 브릭 옆 관통 구멍 = 가운데 h2(사용자 2026-12-06: 책 03 축 머리–브릭–부싱이 일렬, 브릭 중심이 축 위)
_tgt = np.array(_h2["pos"], float) - _dout * (_h2["len"] / 2 + partlib.get("2단브릭")["size"][2] / 2) - _Rh @ _bh   # 브릭 구멍 줄이 둔각 안쪽면에 닿는 자리(축 위)
_g2 = A.group("그룹 2", [BR, FB, FA, E1, E2])
s3.move_made(_g2, _Rh, pivot=tuple(BR.p), shift=tuple(_tgt - np.array(BR.p, float)), dir=tuple(-_dout), group="그룹 2", marks="auto", noGuide=True)
BX = s3.attach("25mm 부싱축", R_cols(-_dout, (0, 0, 1)), {"p1": (OB, "h2")})   # 축 머리는 둔각 바깥(볼록한 면), 줄기가 다리·브릭을 안쪽으로 꿴다
BX.extra["pegDepth"] = BX.conn["pegs"][0]["len"]   # E3
BU = s3.recv("1구 부싱", R_cols((0, 0, 1), -_dout), {"h1": (BX, "p1")}, dir=tuple(-_dout), against=BR, joinOrder=2)

# ── 4 ── 교재 4번(창고 2): 다리 두 벌(책에 두 벌이 함께 그려져 둘 다 만든다). 한 벌 = 5단브릭(관통 구멍 위, 길이 ±X)의 양 끝면 나사 구멍(h10 +X·h11 −X)에 주황 1×5 프레임 첫 구멍(h1)을 대고
#   M4×8볼트(소)로 고정한다(E8: 볼트는 프레임 구멍 h1 에 attach). 프레임은 아래(−Y)로 늘어진다. 둘째 벌은 첫 벌 옆(+X)에 나란히.
#   ⚠ 근거 약함: 책 사진의 왼쪽 벌은 프레임 1개만 달렸고 가운데 따로 놓인 프레임·볼트 1벌이 그 벌의 나머지(완성 상태로 만듦). 프레임을 볼트 구멍 h1 로 달았는지(끝 구멍)는 책 사진에서 구멍을 못 세어 EQ E8 관례.
s4 = A.steps[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 3단브릭 양 끝 나사 구멍에 주황 1×5 프레임을 대고 M4×8볼트(소)로 고정해 다리를 만듭니다(두 벌)."
RB5 = R_cols((1, 0, 0), (0, 0, -1))   # 5단: 길이 ±X, 관통 구멍 위(+Y), 돌기 ±Z
LEG_TILT = 0.9   # 프레임은 볼트 하나로 달려 볼트 축(X) 둘레로 돈다 — 책 4번: 다리가 아래로 늘어지되 카메라 쪽(+Z)으로 기운다(오른쪽 벌 프레임 끝 2점 + 브릭 점 9개 mkfit3d 가 같은 값 0.8~0.9rad 로 풀림, 평균 1.67px)
_Xt = np.array([[1, 0, 0], [0, np.cos(-LEG_TILT), -np.sin(-LEG_TILT)], [0, np.sin(-LEG_TILT), np.cos(-LEG_TILT)]])   # X 축 둘레 −LEG_TILT: (0,−1,0) → (0,−cos,+sin)
def _leg(s, brick, host_hole, sgn):
    Rf = _Xt @ R_cols((0, -1, 0), (sgn, 0, 0))             # 프레임: 길이 아래(−Y)에서 카메라 쪽으로 LEG_TILT 기울고, 면이 ±X 를 봄(끝면에 붙음)
    fr = s.place_rest("1×5 프레임", Rf, "h1", brick, host_hole, (sgn, 0, 0), loose=True, dir=(sgn, 0, 0), joinOrder=1)
    h = brick.hole(host_hole); fr.extra["faceMarks"] = [[round(float(v), 3) for v in np.array(h["pos"], float) - np.array(h["dir"], float) * (h["len"] or 0.0) / 2]]
    bo = s.attach("M4×8볼트(소)", R_cols((0, 0, sgn), (sgn, 0, 0)), {"p1": (fr, "h1")})
    bo.extra["pegDepth"] = bo.conn["pegs"][0]["len"]   # E3
    return fr, bo
_f5 = partlib.get("1×5 프레임"); _yc = _f5["size"][0] / 2 + abs(_f5["holes"][0]["pos"][0])   # 다리 프레임 끝이 바닥에 닿는 브릭 높이(프레임 길이 절반 + 첫 구멍 자리)
B4a = s4.place("3단브릭", RB5, (0, _yc, 0))   # 새 창고 첫 부품(원점 중심)
F4a1, V4a1 = _leg(s4, B4a, "h6", 1); F4a2, V4a2 = _leg(s4, B4a, "h7", -1)
B4b = s4.place_next("3단브릭", RB5, "h3", B4a, "h3", tuple(np.array(PL.hole("h15")["pos"], float) - np.array(PL.hole("h20")["pos"], float)))   # 둘째 벌 = 첫 벌에서 5번에 합칠 자리 간격(판 구멍 h20→h15)만큼 옆(손값 아님, eqc02 11번 방식)
F4b1, V4b1 = _leg(s4, B4b, "h6", 1); F4b2, V4b2 = _leg(s4, B4b, "h7", -1)
LEFT_DX = -29.0   # 책 4번 사진에서 왼쪽 벌은 오른쪽 벌보다 더 떨어져 있다(왼쪽 다리 프레임이 책에서 모델보다 약 112px = 29mm 더 왼쪽, 겹침 사진 04_ov 로 잼) — 제자리는 5번에 합칠 자리 간격 그대로 두고 4번 화면 자세만 옮긴다(EQ_조립규칙 3절 6단계 poseAt)
for _q in (B4b, F4b1, V4b1, F4b2, V4b2):
    _q.extra["poseAt"] = {"4": {"p": rnd(np.array(_q.p, float) + np.array([LEFT_DX, 0, 0])), "r": R_to_euler(np.array(_q.R, float))}}

# ── 5 ── 교재 5번: 창고 2 다리 두 벌을 몸통 파랑 판 아래에 합친다 — 벌마다 5단브릭이 판 폭 방향(±Z)으로 들어가 브릭 윗돌기 p2·p3·p4 가 판 구멍(z −13·0·13 줄)에 위로 끼워진다.
#   앞 벌(A) = 머리(+X) 쪽 끝에서 둘째 칸 줄(x 32.5: h32·h20·h33), 뒤 벌(B) = 꼬리(−X) 쪽 끝 줄(x −32.5: h22·h15·h23). 다리 프레임은 아래(−Y), 볼트 머리는 ±Z 바깥(여우 옆면).
#   4번에서 프레임은 브릭 구멍 축(−z)으로 늘어졌고, 5번 책 그림은 브릭 돌기가 위·프레임이 아래라 프레임·볼트를 볼트 축(브릭 길이 축) 둘레로 90° 돌려 놓는다(⚠ 근거 약함: 책 4·5번 사이 프레임 방향 차이).
s5 = A.steps[4]; s5.kw.pop("noPart", None)
s5.kw["madeNoPart"] = True
s5.note = "[교재 5] 다리 두 벌을 몸통 파랑 판 아래에 판 폭 방향으로 끼웁니다(브릭 돌기가 판 구멍에 위로, 프레임은 아래로)."
_RN = R_cols((0, 0, 1), (0, 1, 0))                                        # 5단: 길이 ±Z, 돌기 위(+Y), 관통 구멍 ±X
_b = np.pi - np.arctan2(-np.cos(LEG_TILT), -np.sin(LEG_TILT)); _c = np.cos(_b); _sn = np.sin(_b); _RX = np.array([[1, 0, 0], [0, _c, -_sn], [0, _sn, _c]])   # 브릭 길이 축 둘레: 4번에서 기운 프레임 방향을 5번의 바로 아래(브릭 로컬 −y)로 되돌린다
def _leg_to_plate(s, brick, pairs, hole):
    Rb0 = np.array(brick.R, float); b0 = np.array(brick.p, float)
    p3 = Rb0.T @ (np.array(brick.peg("p2")["pos"], float) - b0); tgt = np.array(PL.hole(hole)["pos"], float)   # p3: 브릭 로컬 좌표(peg() 는 세계 좌표)
    C = tgt - _RN @ p3
    parts = [(brick, _RN @ Rb0.T, C)]
    for fr, bo in pairs:
        for q in (fr, bo):
            loc = Rb0.T @ (np.array(q.p, float) - b0); parts.append((q, _RN @ _RX @ Rb0.T, C + _RN @ (_RX @ loc)))
    for q, Rr, newp in parts:
        s.move_made(A.group("그룹 2", [q]), Rr, pivot=tuple(np.array(q.p, float)), shift=tuple(newp - np.array(q.p, float)), dir=(0, -1, 0), group="그룹 2", marks="auto" if q is brick else None, noGuide=(q is not brick))
_leg_to_plate(s5, B4a, [(F4a1, V4a1), (F4a2, V4a2)], "h20")
_leg_to_plate(s5, B4b, [(F4b1, V4b1), (F4b2, V4b2)], "h15")

# ── 6 ── END: 노랑 1×6 둥근 프레임을 판 꼬리 쪽 끝에 얹고 첫 구멍 h1 을 뒤 벌 5단브릭 돌기에 끼운다(꼬리는 뒤(−X)로 뻗는다).
#   ⚠ 근거 약함: 책 06번 꼬리는 위로 휘어 올라가는데 판 위 돌기는 위로 서 있어 프레임을 눕혀(구멍 위) 끼움 — 휘는 방향·세움은 사진 모습과 다를 수 있음.
s6 = A.steps[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 노랑 1×6 둥근 프레임 첫 끝 구멍을 파란 판 뒤 끝 구멍에 홈 결합하고 꼬리를 위로 휘게 세웁니다."
_RT = R_cols((-1, 0, 0), (0, 0, -1))   # 꼬리(책 06 홈 결합): 판이 파란 판에 직각인 세로 판(긴 축 포함, 면이 ∓Z), 첫 구멍 h1 이 파란 판 뒤 끝 구멍 h1 과 같은 자리, 뒤(−X)로 뻗다가 위(+Y)로 휜다
#   책 06: 꼬리는 구멍이 보이는 세로 판(면이 카메라 ±Z), 첫 칸이 판 뒤 끝에 겹쳐 시작해 뒤(−X)로 뻗다 위로 휜다 → 꼬리 밑동 끝 구멍 h1 ↔ 판 뒤 끝 홈 h21 을 엇갈려 끼움(귀와 같은 EQ 홈 결합; 옆 가장자리 홈 h7~h16 은 쓰지 않는다 — 사용자 2026-12-06).
TL = mv.notch_join(s6, "1×6 둥근 프레임", _RT, "h1", PL, "h21")

mv.auto_hover(A)
_lf = floor_lift_all(A)
finish(A, "eqcfox", USED, {1: (0.01, 0.64), 2: (1.15, 1.04), 3: (-1.97, 1.28), 4: (-0.07, 1.00), 5: (2.71, 0.90), 6: (2.79, 1.09)}, fit=(1, 2, 4, 5, 6), eye=(3,))
