"""같은 부품 붙음(사용자 지시 2026-12-27, 규칙 '재생 순서·결합 전 모습' ⑦) — 전 브랜드 violations*.py 공용.
이번 번호에 새로 놓는 같은 이름 부품 둘이 결합 전 모습에서 맞닿아 있으면 한 부품처럼 보인다.
python samepart.py = 자체 검사"""
import numpy as np

GAP = 1.0   # 이 안이면 '맞닿음'(옆 구멍 리벳처럼 틈이 보이는 것은 통과)

def bad(pre, k, pen=None):
    """pre = violations._prestate(A, k) 의 반환값. [(화면 부품 키들, 설명)]"""
    if pen is None:
        import cubo_joint_check as cj
        pen = cj._pen
    cur, st, key, _ = pre
    new = [(q, st[id(q)]) for q in cur if id(q) in st and q.step.index == k]
    out = []
    for i, (a, (pa, Ra, ha, *_r)) in enumerate(new):
        for b, (pb, Rb, hb, *_s) in new[i + 1:]:
            if getattr(a, "extra", {}).get("seated") and getattr(b, "extra", {}).get("seated"): continue   # 둘 다 꽂힌 모습 = 결합 전이 아니다(책대로 맞닿는다)
            if a.n == b.n and pen(pa, Ra, ha + GAP / 2, pb, Rb, hb + GAP / 2) > 0:
                out.append(([key(a), key(b)], "같은 부품 %s 2개가 결합 전에 맞닿아 한 부품처럼 보임 — 10mm 이상 띄운다(dir·hover)" % a.n))
    return out

if __name__ == "__main__":
    from types import SimpleNamespace as N
    pen = lambda pa, Ra, ha, pb, Rb, hb: float(np.min(ha + hb - np.abs(pa - pb)))
    s = N(index=1); a, b = N(n="판", step=s), N(n="판", step=s)
    st = lambda z: {id(a): (np.zeros(3), None, np.array((40, 2, 10.0)), 0), id(b): (np.array((0, 0, z)), None, np.array((40, 2, 10.0)), 0)}
    run = lambda z: bad(([a, b], st(z), lambda q: "x", {}), 1, pen)
    assert len(run(20.0)) == 1 and run(30.0) == []
    a.extra = b.extra = {"seated": True}
    assert run(20.0) == []
    print("ok")
