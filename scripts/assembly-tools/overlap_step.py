"""겹침을 적을 번호: 두 부품이 지금(마지막)과 같은 상대 거리가 되어 끝까지 가는 첫 번호.
뒤에서 묶음째 옮겨도(뒤집기) 거리는 같으므로 옮긴 번호가 아니라 생긴 번호가 나온다(사용자 2026-12-29 발칸포: 50번 겹침이 53번에 표시)."""
import math


def pose_at(steps, k, i, s):
    """k번에서 만든 i번째(0부터) 부품이 s번에서 놓여 있는 자리."""
    for j in range(s, k - 1, -1):
        e = (steps[j - 1].get("moveMade") or {}).get("%d:%d" % (k, i))
        if e and e.get("p"):
            return e["p"]
    return steps[k - 1]["parts"][i]["p"]


def first_step(steps, ka, ia, kb, ib):
    gap = lambda s: math.dist(pose_at(steps, ka, ia, s), pose_at(steps, kb, ib, s))
    s, lo = len(steps), max(ka, kb)
    end = gap(s)
    while s > lo and abs(gap(s - 1) - end) < 0.1:
        s -= 1
    return s
