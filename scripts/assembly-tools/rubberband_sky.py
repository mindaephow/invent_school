# 스카이 로보 전용 사본 — rubberband.py 에서 갈라냈다(2026-12-20). 원본(큐보) 수정은 자동으로 들어오지 않는다.
# 분류 ① 결합 방식과 무관한 도구(이름·경로만 바꿈). 함께 쓰는 asmlib_sky·stepchecks_sky·violations_sky 의 결합 규칙은 따로다.
"""고무줄 도구: 걸 구멍과 축만 주면 부드러운 U자 고리 점을 만든다(조립도 step.kw["bands"]·meta finalBands).
loop(hole, axle, r, x_axle) → 구멍 점 → 곧은 가닥 → 축을 r 로 감는 U → 곧은 가닥 → 구멍 점. 축은 x 방향, 감는 면은 y-z.
pair(a, b) 처럼 두 고리를 이으려면 loop(...) + loop(...) 를 closed=True 로 준다."""
import numpy as np


def loop(hole, axle, r, x_axle, step=4.0):
    H = np.array(hole, float)
    c = np.array(axle, float)[1:]
    v = H[1:] - c
    d = float(np.linalg.norm(v))
    assert d > r, "구멍이 감는 반지름 안에 있다"
    b, t = float(np.arctan2(v[0], v[1])), float(np.arccos(r / d))
    a0, a1 = b + t, b + 2 * np.pi - t
    arc = [np.array([x_axle, c[0] + r * np.sin(f), c[1] + r * np.cos(f)]) for f in np.linspace(a0, a1, max(12, int((a1 - a0) * r / (step / 2)) + 1))]

    def line(p, q):   # 점 간격을 고르게 해야 곡선이 곧은 가닥에서 휘지 않는다
        n = max(2, int(np.linalg.norm(q - p) / step) + 1)
        return [p + (q - p) * k / n for k in range(n)]

    return line(H, arc[0]) + arc + line(arc[-1], H)[1:] + [H]


if __name__ == "__main__":
    pts = loop((0, 0, 0), (0, 100, 0), 5.0, 3.0)
    assert np.allclose(pts[0], (0, 0, 0)) and np.allclose(pts[-1], (0, 0, 0))
    assert abs(max(p[1] for p in pts) - 105.0) < 0.1
    assert max(np.linalg.norm(b - a) for a, b in zip(pts, pts[1:])) < 4.6
    print("rubberband OK", len(pts))
