# 메타 전용 사본 — test_sweep_bad.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# 결합 전 → 제자리 이동 길 통과 시험 — violations.sweep_bad: steercar 18번 모양(T축·서보혼·17프레임, 가짜 연결점·실제 dims_meta.json 크기)
#   python test_sweep_bad_meta.py     통과하면 OK  (조립도 파일을 안 읽는다)
#   ① 서보혼 먼저·17프레임 나중, 둘 다 T축 밑동(머리) 쪽에서 올라옴 → 걸림   ② 서보혼 먼저·17프레임 나중, 둘 다 끝 쪽에서 내려옴(프레임이 서보혼 몸통을 지남) → 걸림
#   ③ 아래부터(17프레임 먼저·서보혼 나중), 둘 다 T축 끝 쪽에서 내려옴 → 0건
import numpy as np
from types import SimpleNamespace as NS
import violations_meta as V

def build(order):   # order: {이름: (joinOrder, dir y, hover)}
    parts = []
    def mk(n, p, R, pegs, holes, **ex): parts.append(NS(n=n, extra=ex, conn={"pegs": pegs, "holes": holes}, _pose=(np.array(p, float), np.array(R, float))))
    mk("T축", [40, 15, 0], np.eye(3), [{"id": "p1", "pos": [0, 0, 0], "dir": [0, 1, 0], "len": 30, "r": 3.5}], [], dir=[0, -order["T축"][1], 0], hover=order["T축"][2], joinOrder=order["T축"][0])
    mk("서보혼", [40, 10, 20], [[0, 0, 1], [0, -1, 0], [1, 0, 0]], [{"id": "p3", "pos": [0, -2.5, 0], "dir": [0, -1, 0], "len": 5, "r": 3.4}], [{"id": "h1", "pos": [-20, 2.5, 0], "dir": [0, -1, 0], "len": 5, "through": True}], dir=[0, order["서보혼"][1], 0], hover=order["서보혼"][2], joinOrder=order["서보혼"][0], recv=True)
    mk("17프레임", [70, 2.5, 0], np.eye(3), [], [{"id": "h1", "pos": [-30, 0, 0], "dir": [0, -1, 0], "len": 5, "through": True}], dir=[0, order["17프레임"][1], 0], hover=order["17프레임"][2], joinOrder=order["17프레임"][0], recv=True)
    A = NS(steps=[NS(parts=parts, kw={}, index=1)])
    for q in parts: q.step = NS(A=A, index=1, parts=parts)
    return A

def run(order):
    A = build(order); old = V._drawn_pose
    V._drawn_pose = lambda A_, q, k: q._pose
    try: return V.sweep_bad(A, 1)
    finally: V._drawn_pose = old

# T축은 늘 밑에서 올라온다(dir −y). 부품 dir: −1 = 밑에서 올라옴(T축 머리 쪽), +1 = 위에서 내려옴(T축 끝 쪽)
bad1 = run({"T축": (1, 1, 125), "서보혼": (3, -1, 105), "17프레임": (2, -1, 90)})   # 머리 쪽에서 올라옴
assert len(bad1) >= 2, bad1
bad2 = run({"T축": (1, 1, 125), "서보혼": (2, 1, 90), "17프레임": (3, 1, 110)})      # 서보혼 먼저, 프레임이 서보혼 몸통을 지나 내려옴
assert any("17프레임" in m and "서보혼" in m for _, m in bad2), bad2
good = run({"T축": (1, 1, 125), "17프레임": (2, 1, 90), "서보혼": (3, 1, 105)})      # 아래부터, 끝 쪽에서
assert good == [], good
far = build({"T축": (1, 1, 125), "17프레임": (2, 1, 90), "서보혼": (3, 1, 105)})   # ④ 돌기가 구멍 깊이에 끝까지 안 닿으면(축 위쪽 멀리) 거꾸로 끼움이 아니다
far.steps[0].parts[:] = [q for q in far.steps[0].parts if q.n == "17프레임"]
_s = NS(n="서보혼", extra={"dir": [0, 1, 0], "hover": 20, "joinOrder": 3}, conn={"pegs": [{"pos": [0, 40, 0], "dir": [0, 1, 0], "len": 5}], "holes": []}, _pose=(np.array([40.0, 2.5, 0]), np.eye(3)), step=far.steps[0].parts[0].step)
far.steps[0].parts.append(_s)
_old = V._drawn_pose; V._drawn_pose = lambda A_, q, k: q._pose
try: assert not any("거꾸로" in m for _, m in V.sweep_bad(far, 1))
finally: V._drawn_pose = _old
print("OK 이동 길 통과 시험: 머리 쪽 %d · 순서 거꾸로 %d · 아래부터 0" % (len(bad1), len(bad2)))
