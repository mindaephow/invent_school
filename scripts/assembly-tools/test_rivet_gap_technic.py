# 프로보 테크닉 전용 사본 — test_rivet_gap.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# 서보혼 리벳 틈 시험 — stepchecks.rivet_gaps 는 서보혼을 상자 높이 10 이 아니라 몸통 5(y0~5, 돌기 제외)로 잰다.
#   python test_rivet_gap_technic.py     통과하면 OK  (가짜 부품만 쓴다 — 조립도 파일을 안 읽는다)
import numpy as np
from types import SimpleNamespace as NS
import stepchecks_technic as stepchecks
def case(lift, side=1):   # side=+1: 프레임이 돌기 쪽(minidump 24, 서보혼 뒤집힘) / -1: 구멍 면 쪽. lift = 몸통 면에서 띄운 거리(음수=겹침)
    R = np.diag([1.0, -1, -1]) if side == 1 else np.eye(3)   # 서보혼 p=원점: 뒤집으면 몸통 y -5~0, 돌기 0~5
    horn = NS(n="서보혼", extra={}, p=np.zeros(3), R=R)
    face = 0.0 if side == 1 else 5.0
    frame = NS(n="17프레임", extra={}, p=np.array([0, face + lift + 2.5, 0]), R=np.eye(3))
    mid = face + lift / 2
    rivet = NS(n="리벳", extra={}, p=np.array([-20.0, mid, 0]), R=np.eye(3), conn={"pegs": [{"id": "p1", "pos": [0, -2.5, 0]}, {"id": "p2", "pos": [0, 2.5, 0]}]})
    st = NS(parts=[horn, frame, rivet], kw={})
    for q in st.parts: q.step = NS(index=1, parts=st.parts)
    old = stepchecks.pose_at; stepchecks.pose_at = lambda A_, q, k: (q.p, q.R)
    try: return stepchecks.rivet_gaps(NS(steps=[st]), 1)
    finally: stepchecks.pose_at = old
for side in (1, -1):
    assert case(0, side) == [], case(0, side)                                   # 붙음 → 통과
    assert [x[3] for x in case(1.0, side)] == [1.0], case(1.0, side)            # 1mm 뜸 → 잡힘
    assert [x[3] for x in case(-2.0, side)] == [-2.0], case(-2.0, side)         # 2mm 겹침 → 잡힘
print("OK 서보혼 리벳 틈: 붙음 통과 · 1mm 뜸 · 2mm 겹침 잡힘")
