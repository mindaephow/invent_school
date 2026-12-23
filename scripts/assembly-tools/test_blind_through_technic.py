# 프로보 테크닉 전용 사본 — test_blind_through.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# 막힌 구멍 뚫기 시험 — violations.blind_through: T축이 막힌(through=false) 구멍 바닥을 지나가면 1건, 관통 구멍이면 0건, 바닥 안에서 끝나면 0건.
#   python test_blind_through_technic.py     통과하면 OK  (가짜 부품·자세만 쓴다 — 조립도 파일을 안 읽는다)
import numpy as np
from types import SimpleNamespace as NS
import stepchecks_technic as stepchecks, violations_technic as V
def case(through, peglen):
    # 구멍 부품: 구멍 pos 가운데·깊이 4·방향 -y. 축 부품: 돌기가 +y 로 나가는 T축, 그 pos 는 길이의 가운데.
    horn = NS(n="서보혼", extra={}, conn={"pegs": [], "holes": [{"id": "hex", "pos": [0, 0, 0], "dir": [0, -1, 0], "len": 4, "r": 2.5, "through": through}]})
    rod = NS(n="T축", extra={}, conn={"holes": [], "pegs": [{"id": "p1", "pos": [0, 0, 0], "dir": [0, -1, 0], "len": peglen, "r": 3.5}]})
    A = NS(steps=[NS(parts=[horn, rod], kw={})]); horn.step = rod.step = NS(A=A, index=1, parts=[horn, rod])
    pose = {id(horn): (np.zeros(3), np.eye(3)), id(rod): (np.array([0, -(peglen / 2 - 2), 0.0]), np.eye(3))}   # 막대 끝이 구멍 입구(y=+2)에 오도록: 가운데 y = 2 − len/2 → 막대는 입구에서 아래(-y)로 뻗는다
    old = stepchecks.pose_at; stepchecks.pose_at = lambda A_, q, k: pose[id(q)]
    try: return V.blind_through(A, 1)
    finally: stepchecks.pose_at = old
assert len(case(False, 30)) == 1, case(False, 30)    # 막힌 구멍을 30mm 막대가 뚫고 나감 → 위반 1
assert len(case(True, 30)) == 0                       # 관통 구멍 → 0
assert len(case(False, 4)) == 0                       # 막대가 구멍 깊이(4) 안에서 끝남 → 0
print("OK 막힌 구멍 뚫기 시험: 막힘+긴 막대 1 · 관통 0 · 깊이 안 0")
