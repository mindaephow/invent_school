# EQ로봇 키즈 1권 2차시 "책상"(강사용 조립도 PDF 6쪽: 2~5쪽 1~12번 + 완성(바로 세움 → 13번), 6쪽 사용부품 목록)
# LIST: 8×9 프레임 1, 5단 4, 4단 4, 3단 4, 2단 4, 1단 4
# 다리 = 4단(바닥 가로) + 5단(기둥) + 3단 + 2단 + 1단. 1~5번은 같은 방향 2벌, 7~11번은 좌우 거울 2벌. 판을 아래에 두고 네 귀퉁이에 앉힌 뒤 뒤집어 세운다.
import os as _o, sys as _s
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, 'asmlib.py')) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
from eqlib import *

A = start("eqk02", "책상", "책상 조립도 PDF 2~5쪽 · 책상 (1~13단계)", {"target": [0, 55, 0], "radius": 360, "theta": 0.6, "phi": 1.0}, __name__ == "__main__")
I = np.eye(3)
RP = R_cols((0, 1, 0), (0, 0, 1))      # 세운 5단 기둥: 돌기 앞뒤, 구멍 좌우
RS = R_cols((0, 0, 1), (1, 0, 0))      # 앞뒤로 눕힌 3·1단: 돌기 좌우, 구멍 위아래
SIZE = ["4단브릭", "5단브릭", "3단브릭", "2단브릭", "1단브릭"]

def step(n, note, slot=1, history=None, hide=()):
    s = A.step("[교재 %s] %s" % (n, note)); s.kw["slot"] = slot
    if history: s.kw["history"] = history
    if hide: s.kw["hideMade"] = {str(k): g for k, g in hide}
    return s

def near(a, ids, b, jds):
    """a 의 ids 중 하나가 b 의 jds 중 하나에 든 쌍 → (a 쪽 id, b 쪽 id)"""
    W = lambda q, c: q.p + q.R @ np.array(c["pos"], float)
    D = lambda q, c: q.R @ np.array(c["dir"], float)
    for g in a.conn[ids]:
        for h in b.conn[jds]:
            v = W(b, h) - W(a, g); d = D(a, g); t = float(v @ d)
            if abs(float(d @ D(b, h))) > 0.98 and np.linalg.norm(v - t * d) < 0.8 and abs(t) < 6: return g["id"], h["id"]
    raise SystemExit("결합 없음: %s %s" % (a.n, b.n))

def turn(H, P, B3, B2, m):
    """2·3단은 서로 직각인 두 결합이라 곧게는 못 들어간다 → 기둥 쪽을 먼저 끼우고 그 돌기를 축으로 돌린다(사용자 지시 2026-12-05 "끼우고 돌리는 방식")."""
    hg, bh = near(H, "pegs", B3, "holes"); pg, ph = near(P, "holes", B3, "pegs")
    swing(B3, (P, pg), (H, hg), away=H.R @ np.array(next(c for c in H.conn["pegs"] if c["id"] == hg)["dir"], float))
    qg, qh = near(P, "pegs", B2, "holes"); b2g, b3h = near(B2, "pegs", B3, "holes")
    swing(B2, (P, qg), (B2, b2g), away=-(B2.R @ np.array(next(c for c in B2.conn["pegs"] if c["id"] == b2g)["dir"], float)))
    g = P.peg(qg); B2.extra.update(recv=True, marks=[rnd(g["pos"] + g["dir"] * g["len"] / 2)], faceMarks=[rnd(next(B2.p + B2.R @ np.array(c["pos"], float) for c in B2.conn["holes"] if c["id"] == qh) + np.array((0, 0, -6.4)))], thick=12.8)   # 링 = 2단 구멍 중심   # 2단이 먼저 끼우는 곳 = 기둥 돌기(구멍을 받는 부품)

def leg(first, m, slot, hide):
    """다리 한 벌. m=1: 기둥이 +x 끝, m=-1: 거울(−x 끝). first=None 이면 네 번호로 나눠 만들고, 번호면 한 번호에 다 만든다."""
    def S(i, note, hist=None):
        return step(first + i, note, slot, hist, hide)
    s = S(0, "4단브릭을 바닥에 놓고 5단브릭을 세워, 아래 돌기를 4단브릭 끝 구멍에 끼웁니다.", "창고 %d에서 조립 → 그룹 %d" % (slot, slot))
    H = s.place("4단브릭", I, (0, 49.9, 0))
    P = s.attach("5단브릭", RP, {"p1": (H, "h7" if m > 0 else "h1")}, hover=35)
    s = S(1, "3단브릭을 기울여 옆 돌기를 기둥 구멍에 먼저 끼우고, 돌려 내려 4단브릭 돌기에 끼웁니다.")
    B3 = s.attach("3단브릭", RS, {("p2" if m > 0 else "p5"): (P, "h3")}, hover=30)
    s = S(2, "2단브릭을 기울여 기둥 돌기에 먼저 끼우고, 돌려 올려 위 돌기를 3단브릭 구멍에 끼웁니다.")
    B2 = s.attach("2단브릭", I, {("p1" if m > 0 else "p2"): (B3, "h1")}, dir=(0, 0, -1), hover=30)
    turn(H, P, B3, B2, m)
    s = S(3, "1단브릭을 남은 빈칸에 넣어 돌기를 기둥 구멍에 끼웁니다.")
    B1 = s.attach("1단브릭", RS, {("p1" if m > 0 else "p2"): (P, "h1")}, hover=30)
    return [H, P, B3, B2, B1]

def leg_once(n, m, slot, hide):
    s = step(n, "%d~%d번을 한 번 더 해서 같은 다리를 하나 더 만듭니다." % (n - 4, n - 1), slot, "창고 %d에서 조립 → 그룹 %d" % (slot, slot), hide)
    H = s.place("4단브릭", I, (0, 49.9, 0))
    P = s.attach("5단브릭", RP, {"p1": (H, "h7" if m > 0 else "h1")}, hover=35)
    B3 = s.attach("3단브릭", RS, {("p2" if m > 0 else "p5"): (P, "h3")}, hover=30)
    B2 = s.attach("2단브릭", I, {("p1" if m > 0 else "p2"): (B3, "h1")}, dir=(0, 0, -1), hover=30)
    turn(H, P, B3, B2, m)
    B2.extra["joinOrder"] = 2   # 한 번호에 다 만들 때는 기둥·3단이 먼저 자리 잡고 2단이 기둥 돌기에 들어간다
    B1 = s.attach("1단브릭", RS, {("p1" if m > 0 else "p2"): (P, "h1")}, hover=30)
    return [H, P, B3, B2, B1]

def G(ids): return {str(k): g for k, g in ids}
G1 = leg(1, 1, 1, ())
G2 = leg_once(5, 1, 2, [(k, "그룹 1") for k in (1, 2, 3, 4)])

HALF = Ry(180)
s = step(6, "8×9 프레임을 깔고, 다리 두 벌을 마주 보는 두 귀퉁이에 앉혀 아래 돌기를 판 구멍에 끼웁니다.", 1, "창고 2에서 불러와서 그룹 1에 합침")
s.move_made(A.group("그룹 1", G1), I, pivot=(0, 0, 0), shift=(26, 0, 52), dir=(0, 1, 0), hover=40, group="그룹 1", noGuide=True)
s.move_made(A.group("그룹 2", G2), HALF, pivot=(0, 0, 0), shift=(-26, 0, -52), dir=(0, 1, 0), hover=40, group="그룹 2", noGuide=True)
PL = s.recv("8×9 프레임", I, {"h37": (G1[0], "p5"), "h64": (G1[0], "p8"), "h36": (G2[0], "p5"), "h9": (G2[0], "p8")}, hover=40)

done = [(k, "그룹 1") for k in range(1, 7)]
G3 = leg(7, -1, 3, done)
G4 = leg_once(11, -1, 4, done + [(k, "그룹 3") for k in (7, 8, 9, 10)])
s = step(12, "거울 모양 다리 두 벌을 남은 두 귀퉁이에 앉혀 판 구멍에 끼웁니다.", 1, "창고 3·4에서 불러와서 그룹 1에 합침")
s.move_made(A.group("그룹 3", G3), I, pivot=(0, 0, 0), shift=(-26, 0, 52), dir=(0, 1, 0), hover=40, group="그룹 3", marks="auto")
s.move_made(A.group("그룹 4", G4), HALF, pivot=(0, 0, 0), shift=(26, 0, -52), dir=(0, 1, 0), hover=40, group="그룹 4", marks="auto")

s = step("완성", "뒤집어 다리를 아래로 세우면 책상이 완성됩니다.", 1, "그룹 1을 뒤집어 세움")
s.move_made(A.group("그룹 1", [PL, *G1, *G2, *G3, *G4]), Rx(180), pivot=(0, 0, 0), shift=(0, 108.3, 0), hover=0.01, group="그룹 1", noGuide=True)

L = "4단브릭 1, 5단브릭 1, 3단브릭 1, 2단브릭 1, 1단브릭 1"
finish(A, "eqk02",
       {1: "4단브릭 1, 5단브릭 1", 2: "3단브릭 1", 3: "2단브릭 1", 4: "1단브릭 1", 5: L, 6: "8×9 프레임 1",
        7: "4단브릭 1, 5단브릭 1", 8: "3단브릭 1", 9: "2단브릭 1", 10: "1단브릭 1", 11: L, 12: "없음(합치는 단계)", 13: "없음(뒤집는 단계)"},
       {1: (-0.75, 1.0), 3: (-2.4, 0.9), 5: (-0.75, 1.0), 6: (-0.75, 0.85), 7: (0.75, 1.0), 9: (2.4, 0.9), 11: (0.75, 1.0), 12: (0.75, 0.85), 13: (0.6, 1.05)})
