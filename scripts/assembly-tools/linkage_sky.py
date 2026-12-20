# 스카이 로보 전용 사본 — linkage.py 에서 갈라냈다(2026-12-20). 원본(큐보) 수정은 자동으로 들어오지 않는다.
# 분류 ① 결합 방식과 무관한 도구(이름·경로만 바꿈). 함께 쓰는 asmlib_sky·stepchecks_sky·violations_sky 의 결합 규칙은 따로다.
# 관절 맞춤: 결합한 자리는 붙여 둔 채 관절 각도를 한꺼번에 푼다(조향 링크·크랭크·2족 보행 다리).
# 쓰는 법
#   joints = {"이름": (부모관절 또는 None, 회전축이 지나는 점, 축 방향)}   점은 모두 "각도 0 인 자세"의 세계 좌표
#   pins   = [(관절A, 점A, 관절B, 점B)]  두 점이 (A 관절의 축 방향 차이는 빼고) 겹쳐야 한다. 관절 None = 몸(고정)
#   ang = solve(joints, pins, drive={"서보혼": 0.3})   # drive 로 정한 각도(라디안)는 고정, 나머지를 푼다
#   R, t = pose(joints, ang, "이름")                    # 새 자리 = R @ p + t
# 확인: python linkage_sky.py
import numpy as np


def _lm(fun, x0, iters=100):
    """작은 Levenberg–Marquardt(수치 미분). composefit_sky.py 의 것과 같은 방식 — 그 파일은 불러올 때 화면 출력 설정·cv2 까지 끌고 와서 조립 빌드용으로 따로 둔다."""
    x = np.array(x0, float); r = fun(x); c = float(r @ r); lam = 1e-2
    for _ in range(iters):
        J = np.empty((len(r), len(x)))
        for j in range(len(x)):
            xp = x.copy(); xp[j] += 1e-6; J[:, j] = (fun(xp) - r) / 1e-6
        dx = np.linalg.solve(J.T @ J + lam * np.eye(len(x)), -(J.T @ r))
        rn = fun(x + dx); cn = float(rn @ rn)
        if cn < c:
            done = c - cn < 1e-12 * max(c, 1e-12); x, r, c, lam = x + dx, rn, cn, max(lam / 3, 1e-9)
            if done: break
        else:
            lam *= 4
            if lam > 1e9: break
    return x


def rot(axis, a):
    x, y, z = np.array(axis, float) / np.linalg.norm(axis)
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * (K @ K)


def pose(joints, ang, name):
    R, t = np.eye(3), np.zeros(3)
    while name is not None:   # 끝 관절부터 부모 쪽으로 감싼다
        parent, pivot, axis = joints[name]
        Rj = rot(axis, ang[name]); pv = np.array(pivot, float)
        R, t = Rj @ R, Rj @ (t - pv) + pv
        name = parent
    return R, t


def gaps(joints, pins, ang):
    out = []
    for a, pa, b, pb in pins:
        Ra, ta = pose(joints, ang, a); Rb, tb = pose(joints, ang, b)
        d = (Ra @ np.array(pa, float) + ta) - (Rb @ np.array(pb, float) + tb)
        j = a if a is not None else b
        u = Ra @ np.array(joints[a][2], float) if a is not None else Rb @ np.array(joints[j][2], float)
        u = u / np.linalg.norm(u)
        out.append(d - (d @ u) * u)
    return out


def solve(joints, pins, drive=None, start=None, tol=0.05):
    drive = dict(drive or {}); free = [n for n in joints if n not in drive]
    def full(x): return {**drive, **dict(zip(free, x))}
    def res(x): return np.concatenate(gaps(joints, pins, full(x)) + [1e-4 * np.array(x)])   # 끝 항: 답이 여럿이면 덜 움직이는 쪽
    ang = full(_lm(res, [(start or {}).get(n, 0.0) for n in free]) if free else [])
    worst = max(float(np.linalg.norm(g)) for g in gaps(joints, pins, ang))
    if worst > tol: raise ValueError("관절을 돌려도 %.2fmm 가 남는다 — 관절이 빠졌거나 길이가 맞지 않는다" % worst)
    return ang


if __name__ == "__main__":
    Y = (0, 1, 0)
    # 1) 크랭크-로커(4절 링크): 크랭크를 돌리면 연결봉·로커가 따라온다
    j = {"크랭크": (None, (0, 0, 0), Y), "연결봉": ("크랭크", (20, 0, 0), Y), "로커": (None, (60, 0, 0), Y)}
    j["연결봉"] = ("크랭크", (20, 0, 0), Y)
    pins = [("연결봉", (60, 0, -40), "로커", (60, 0, -40))]
    prev = None
    for deg in range(0, 361, 30):
        prev = solve(j, pins, drive={"크랭크": np.radians(deg)}, start=prev)
    # 2) 조향 Y 링크: 리벳이 옆으로 10mm, 팔 60mm → 팔만 돌리면 0.83mm 남고, 모터 뭉치까지 돌리면 0
    arm = {"팔": (None, (33, 0, 0), Y)}
    pin_fixed = [("팔", (33, 0, 60), None, (43, 0, 60))]
    try:
        solve(arm, pin_fixed); raise AssertionError("팔만으로는 안 맞아야 한다")
    except ValueError:
        pass
    arm["모터"] = (None, (83, 0, 70), Y)
    a = solve(arm, [("팔", (33, 0, 60), "모터", (43, 0, 60))])
    assert abs(np.degrees(a["모터"])) < 3, a
    print("OK", {k: round(float(np.degrees(v)), 2) for k, v in a.items()})
