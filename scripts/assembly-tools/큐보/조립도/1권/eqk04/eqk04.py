# EQ로봇 키즈 1권 4차시 "움직이는 얼굴"(강사용 조립도 PDF 6쪽: 2~5쪽 1~12번 + 완성(사진), 6쪽 사용부품 목록)
# LIST: 8×9 프레임 1, 큰기어 2, 작은기어 2, 보조바퀴 2, 스프로킷 2, 초록 5칸 2, 초록 계단 1, 노랑 곡선 1, 3구 부싱 2, 2구 부싱 1, 25mm 부싱축 8
# 판 앞면 = +y, 이마 = −z. 큰기어 축 (±19.5, −52), 작은기어 축 (±45.5, −52), 코 축 (0, −6.5)·(0, −32.5), 입 축 (±6.5, 26). 판 앞면 y = 43.5.
import os as _o, sys as _s
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, 'asmlib.py')) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
from eqlib import *
import moves as mv

# 도구가 id 를 읽는 줄(dbimgcheck·number_start·rulecheck 의 정규식): Asm("eqkids-1-eqk04", ...) — 실제 생성은 아래 start()
A = start("eqk04", "움직이는 얼굴", "움직이는 얼굴 조립도 PDF 2~5쪽 (1~12단계)", {"target": [0, 45, -15], "radius": 360, "theta": 0.35, "phi": 0.75}, __name__ == "__main__")
I = np.eye(3)
DOWN = Rz(-90)      # 25mm 부싱축: 머리가 위(앞면)
UP = Rz(90)         # 25mm 부싱축: 머리가 아래(뒷면)
# 눈 프레임은 교재 사진처럼 좌우 대칭으로 비스듬하게(아래 끝이 바깥, 약 55° 는 사진 추정). 눈 축을 돌리면 맞물린 기어도 같이 돈다(큰기어 30 : 작은기어 10 = 1/3) → 이빨 맞물림 유지
EYE = 55
EYE_M, EYE_P = Ry(EYE), Ry(-EYE)              # −x 눈, +x 눈
BIG_M, BIG_P = Ry(-EYE / 3), Ry(EYE / 3)      # −x 큰기어, +x 큰기어

def step(n, note, slot=1, history=None, hide=()):
    s = A.step("[교재 %s] %s" % (n, note)); s.kw["slot"] = slot
    if history: s.kw["history"] = history
    if hide: s.kw["hideMade"] = {str(k): g for k, g in hide}
    return s

def below(s, n, R, mine, host, hole, axle, mark, th, **kw):
    """뒷면(−y)에서 축에 끼우는 부품: 앞 부품 면에 닿게, 화살표 머리는 자기 구멍."""
    return s.place_rest(n, R, mine, host, hole, (0, -1, 0), recv=True, via=(axle, "p1"), dir=(0, -1, 0), faceMarks=[mark], thick=th, **kw)

def above(s, n, R, mine, host, hole, axle, mark, th, **kw):
    return s.place_rest(n, R, mine, host, hole, (0, 1, 0), recv=True, via=(axle, "p1"), dir=(0, 1, 0), faceMarks=[mark], thick=th, **kw)

s = step(1, "큰기어 2개에 25mm 부싱축을 하나씩 끼웁니다.", 1, "창고 1에서 조립 → 그룹 1")
# ── 1 ── 교재 1번: 링·화살표 없는 사진. 같은 조립(큰기어+25mm 부싱축) 두 벌을 다른 자세로 보여 준다 — 왼쪽 = 머리 면이 보이게 기운 벌, 오른쪽 = 눕힌 기어에 머리 아래·축 위.
#    제자리(p)는 2번에서 파랑 판에 끼우는 자리(판 부품 DB 구멍 h27·h54 의 x·z). 1번 화면의 책 자세는 poseAt["1"] 로만 준다(뒤 번호는 제자리).
_pb = {h["id"]: np.array(h["pos"], float) for h in partlib.get("8×9 프레임")["holes"]}; _h27, _h54 = _pb["h27"], _pb["h54"]
_GY = 45.5   # 작업 높이: 판(두께 3.5, 가운데 41.75) 위에 큰기어(두께 4)가 닿는 높이
G1 = s.place("큰기어", BIG_M, (_h27[0], _GY, _h27[2]))
A1 = s.attach("25mm 부싱축", BIG_M @ DOWN, {"p1": (G1, "h1")})
G2 = s.place_next("큰기어", BIG_P @ Ry(90), "h1", G1, "h1", tuple(_h54 - _h27))   # 축에 90° 돌려 끼움 = 이빨이 반 피치 어긋나 옆 기어와 엇갈린다(십자 축 방향은 그대로)
A2 = s.attach("25mm 부싱축", BIG_P @ DOWN, {"p1": (G2, "h1")})
# 책 자세(01.jpg 한 장의 PnP: 두 기어의 둥근 구멍 8·가운데 2·머리 면·축 끝 2 = 점 13개, fov 15, 평균 1.9px·최대 3.1px — fits/01_P·01_U, 01_axes.json)
_BOOK1_R = (np.array((21.381, 5.0, -6.605)), Rx(180))   # 오른쪽 벌: 기어 가운데(머리 바닥 = 바닥 0), 눕힌 채 머리 아래
_BOOK1_L = (np.array((-21.381, 15.852, 6.605)), np.array(((0.62356, 0.686325, 0.374341), (-0.736009, 0.676808, -0.014865), (-0.263559, -0.266249, 0.927172))))   # 왼쪽 벌: 머리가 위·앞으로 기움
def _book1(gear, axle, pose, side):
    """제자리의 (기어+축) 한 벌을 그대로 책 자세로(강체 이동). side = 축이 끼워지는 쪽(+1 = 기어 자기 머리 쪽, 화면에서 축을 그 방향으로 띄운다)."""
    p, Rg = pose; Q = Rg @ gear.R.T
    for q in (gear, axle):
        q.extra["poseAt"] = {"1": {"p": rnd(p + Q @ (q.p - gear.p)), "r": R_to_euler(Q @ q.R)}}
    axle.extra["dir"] = rnd(Q @ np.array((0.0, side, 0.0)))
    axle.extra["pegDepth"] = axle.conn["pegs"][0]["len"]   # 안내점 = 머리 쪽 구멍 입구, 끝까지 꿰이므로 화살표 꼬리 = 돌기 끝(부품 DB 돌기 길이)
    axle.extra["marks"] = [rnd(p + Q @ (np.array(m) - gear.p)) for m in axle.extra["marks"]]
_book1(G1, A1, _BOOK1_L, 1.0)
_book1(G2, A2, _BOOK1_R, 1.0)
s = step(2, "8×9 프레임을 두 축에 끼워 기어에 붙입니다. 방향과 위치를 잘 보세요.")
# ── 2 ── 교재 2번(뒷면이 위): 빨간 화살표 두 개 = 오른쪽 축 구멍 · 판 모서리 홈. 책 격자(구멍 41점 호모그래피, 평균 0.9px)로 세면 축 줄(끝 줄)에서 홈 → 2칸 → 오른쪽 축 → 3칸 → 왼쪽 축 → 2칸 → 반대 홈.
#    = 모서리 홈 구멍 h72·h9(x ±45.5, z −52), 두 축 h54·h27(x ±19.5). 판 구멍 2개를 두 25mm 부싱축 돌기에 받고 큰기어 구멍 면까지 밀어 넣는다(위치·안내점은 도구 계산, 띄움은 auto_hover).
PL = s.recv("8×9 프레임", I, {"h27": (A1, "p1"), "h54": (A2, "p1")}, dir=(0, -1, 0), against=(G1, "h1"))
# 2번 화면만 뒤집는다(교재가 뒷면을 위로 그림 — 카메라를 땅 밑으로 보내지 않는다). t 의 y = 이 번호에 보이는 기어·25mm 부싱축의 가장 높은 y(뒤집으면 바닥)
_top2 = max(float(q.p[1] + (np.abs(q.R) @ (np.array(partlib.get(q.n)["size"], float) / 2))[1]) for q in (G1, A1, G2, A2))
A.meta["xform"] = [{"at": 2, "m": [[1.0, 0.0, 0.0], [0.0, -1.0, 0.0], [0.0, 0.0, -1.0]], "t": [0.0, rnd((_top2,))[0], 0.0]},
                   {"at": 3, "m": [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]], "t": [0.0, 0.0, 0.0]}]

s = step(3, "1×5 서보굴절 프레임에 25mm 부싱축 2개를 끼웁니다.", 2, "창고 2에서 조립 → 그룹 2", [(1, "그룹 1"), (2, "그룹 1")])
# ── 3 ── 교재 3번(링·화살표 없는 사진): 돌기 칸(h5, 낮은 칸)과 3번째 칸(h2, 높은 칸)에 25mm 부싱축. 계단은 머리 쪽(+x)으로 높아지는 홈 쪽 3칸 = 사진에서 오른쪽 3칸이 보는 사람 쪽으로 내려앉아 보인다(반대로 뒤집으면 윤곽·점이 안 맞음).
LAY = Rz(-90)   # 교재 3번 구도: 프레임을 옆으로 세워 놓고 축 머리가 보는 사람 쪽(+x)
ST = s.place("1×5 서보굴절 프레임", LAY @ Ry(90), (0, partlib.get("1×5 서보굴절 프레임")["size"][2] / 2, 0))   # 새 창고 첫 부품: 긴 옆면이 바닥(폭의 절반)
_PEGL = partlib.get("25mm 부싱축")["pegs"][0]["len"]   # 안내점 = 머리 쪽 구멍 입구, 화살표 꼬리 = 돌기 끝(1번과 같음). 띄움은 auto_hover
B1 = s.attach("25mm 부싱축", LAY @ DOWN, {"p1": (ST, "h5")}, pegDepth=_PEGL)
B2 = s.attach("25mm 부싱축", LAY @ DOWN, {"p1": (ST, "h2")}, pegDepth=_PEGL)
s = step(4, "계단 프레임의 두 축을 판 앞면, 큰기어 사이에 끼웁니다.", 1, "창고 2에서 불러와서 그룹 1에 합침")
_pv = np.array(ST.p, float); _H = PL.hole("h101"); _h5 = ST.hole("h5")
_to = _H["pos"] + np.array((0, (_H["len"] + _h5["len"]) / 2, 0)) - LAY.T @ (np.array(_h5["pos"], float) - _pv)   # 눕힌 것을 세워 낮은 칸 돌기(h5)가 판 구멍 h101 에 닿게
s.move_made(A.group("그룹 2", [ST, B1, B2]), LAY.T, pivot=_pv, shift=_to - _pv, dir=(0, 1, 0), hover=35, group="그룹 2", marks="auto")
H = PL.hole("h101"); s.kw["moveMade"]["%d:%d" % (B1.step.index, B1.step.parts.index(B1))]["marks"] = [rnd(H["pos"] + np.array((0, H["len"] / 2, 0)))]   # 낮은 칸의 긴 25mm 부싱축은 auto 가 못 잡는다 → 판 구멍 입구
s = step(5, "뒷면으로 나온 두 축에 3구 부싱 2개를 겹쳐 끼웁니다.")
R1 = below(s, "3구 부싱", Ry(90), "h1", PL, "h101", B1, (0, 36.5, -6.5), 3.5, hover=22)
R2_ = below(s, "3구 부싱", Ry(90), "h1", R1, "h1", B1, (0, 33, -6.5), 3.5, hover=30)

s = step(6, "뒷면에서 25mm 부싱축을 꽂고 앞면 축에 작은기어를 끼워 큰기어와 맞물립니다. 양쪽 모두 합니다.")
C1 = s.attach("25mm 부싱축", EYE_P @ UP, {"p1": (PL, "h72")}, hover=30, pegDepth=22, joinOrder=1)
S1 = above(s, "작은기어", EYE_P, "h1", PL, "h72", C1, (45.5, 47.5, -52), 4, hover=30, joinOrder=2)
C2 = s.attach("25mm 부싱축", EYE_M @ UP, {"p1": (PL, "h9")}, hover=30, pegDepth=22, joinOrder=1)
S2 = above(s, "작은기어", EYE_M @ Ry(90), "h1", PL, "h9", C2, (-45.5, 47.5, -52), 4, hover=30, joinOrder=2)

def eye(n, axle, small, x, R):
    s = step(n, "작은기어 축에 풀리를 끼웁니다.")
    P = above(s, "보조바퀴", R, "h1", small, "h1", axle, (x, 52.5, -52), 5, hover=30)
    s = step(n + 1, "스프로킷을 끼우고 초록 프레임을 가운데에 맞춰 올립니다. 좌우가 대칭이 되게 합니다.")
    K = above(s, "캐터필러 스프로킷", R, "h1", P, "h1", axle, (x, 56.5, -52), 4, hover=30, joinOrder=1)
    F = above(s, "1×5 서보프레임", R, "h5", K, "h1", axle, (x, 61.5, -52), 5, hover=45, joinOrder=2)
    return [P, K, F]
E2 = eye(7, C2, S2, -45.5, EYE_M)   # 교재 7·8번이 −x 눈 먼저
E1 = eye(9, C1, S1, 45.5, EYE_P)

s = step(11, "1×6 둥근 프레임을 입 자리에 대고 25mm 부싱축 2개로 끼웁니다.")
MO = s.place_next("1×6 둥근 프레임", Ry(-38), "h3", PL, "h30", (-0.35, 3.5, 0))
M1 = s.attach("25mm 부싱축", DOWN, {"p1": (MO, "h3")}, hover=30, pegDepth=22)
M2 = s.attach("25mm 부싱축", DOWN, {"p1": (MO, "h4")}, hover=30, pegDepth=22)
s = step(12, "뒷면으로 나온 입 축 2개에 2구 부싱을 끼우면 움직이는 얼굴이 완성됩니다.")
below(s, "2구 부싱", I, "h1", PL, "h30", M1, (-6.5, 36.5, 26), 3.5, hover=28)

# 번호별 카메라: 2번 = mkfit3d(fits/02_P.json, 뒤집은 화면 좌표), 뒷면(5·12)은 판 전체가, 눈 번호(6~10)는 교재처럼 이마 쪽에서 기어 줄과 띄운 부품이 다 보이게
BACK = [(x, 40, z) for x in (-80, 80) for z in (-85, 65)]
FRONT = [(x, 45, z) for x in (-90, 90) for z in (-85, 25)] + [(-45, 105, -52), (45, 105, -52)]
BOOK1 = [(x, y, z) for x in (-42, 42) for y in (0, 30) for z in (-24, 24)]
CAMS = {1: (0.37, 0.77, BOOK1), 2: (0.0, 0.7), 3: (0.85, 0.46, [(x, 6.4, z) for x in (-20, 40) for z in (-33, 33)]),   # 3번 카메라 = mkfit3d(fits/03_L·03_H.json, 03_axes.json)
        4: (0.4, 0.75), 5: (-0.9, 1.8, BACK),
        6: (-2.6, 0.75, FRONT), 7: (-2.6, 0.75, FRONT), 8: (-2.6, 0.75, FRONT), 9: (2.4, 0.75, FRONT), 10: (2.4, 0.75, FRONT),
        11: (0.35, 0.7), 12: (-2.35, 1.85, BACK)}
mv.auto_hover(A)   # 띄움 거리를 안 적은 부품(1번 25mm 부싱축)은 규칙(G1c)으로 계산
finish(A, "eqk04",
       {1: "큰기어 2, 25mm 부싱축 2", 2: "8×9 프레임 1", 3: "1×5 서보굴절 프레임 1, 25mm 부싱축 2", 4: "없음(합치는 단계)", 5: "3구 부싱 2", 6: "25mm 부싱축 2, 작은기어 2",
        7: "보조바퀴 1", 8: "캐터필러 스프로킷 1, 1×5 서보프레임 1", 9: "보조바퀴 1", 10: "캐터필러 스프로킷 1, 1×5 서보프레임 1", 11: "1×6 둥근 프레임 1, 25mm 부싱축 2", 12: "2구 부싱 1"},
       CAMS, fit={1, 2, 3})   # 1번: fits/01_U.json·01_axes.json (mkfit3d, theta 0.37 phi 0.77), 2번: fits/02_P.json·02_axes.json, 3번: 03_axes.json
if __name__ == "__main__":   # 검사(check_local)가 xform 을 읽도록 _def.json 에도 같은 값(avoider.py 방식)
    _df = json.load(open("eqk04_def.json", encoding="utf-8"))
    _df["xform"] = A.meta["xform"]
    if A.meta.get("lift"): _df["lift"] = A.meta["lift"]
    json.dump(_df, open("eqk04_def.json", "w", encoding="utf-8"), ensure_ascii=False)
