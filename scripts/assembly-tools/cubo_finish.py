"""큐보 케이블 표시·완성 화면 도구(사용자 2026-12-19, 모범 = 3권 autocatapult). 조립도 스크립트는 좌표만 주고 모양은 여기서 만든다.
wires(길들) 짧은 3선(검정·흰·흰) · ties(점, 색) 짝 색 띠 · plugs(시작, 끝) 듀폰 잭 — step.kw["bands"] 에 더한다. 단자 표시는 cable3.port_mark.
finish(A, 마지막 step, 메인보드, 모드 번호들, 리모컨 자리) 완성 화면: 모드칸 파랑(카드·3D 리모컨 없음). 먼저 A.meta["finalBands"] 를 채워 둔다."""
import base64, os
import numpy as np
import cable3

GREEN, ORANGE = 0x22c55e, 0xf59e0b
_HERE = os.path.dirname(os.path.abspath(__file__))


# 선이 달리는 부품의 표(사용자 2026-12-26 "선을 그려야 되는 것들을 선정해서 정해놓기") — 값 = 조립도에서 부품 쪽에도 선을 그리나.
# 부품 도형(DB spec)에 선이 이미 있으면 덧그리지 않는다. 확인: 서보모터 = '케이블선' 3줄(모델 +z), DC모터 = 흰 선 출구 토막(그 끝에서 이어 그림),
# IR·LED·터치센서 = 핀 소켓만(선 없음), 메인보드 = 핀만(선 없음). 리튬인산철 SET 는 미확인이라 표에 없다. DC모터 L/R 은 DC모터와 spec 크기가 같다.
PART_WIRES = {"서보모터": False, "DC모터": True, "DC모터 L": True, "DC모터 R": True,
              "IR센서": True, "LED센서": True, "터치센서": True, "메인보드": True}


def part_end(name):
    """부품 name 쪽에도 선을 그리나. 표에 없는 부품이면 멈춘다(부품 도형에 선이 있는지 확인하고 PART_WIRES 에 더한다)."""
    if name not in PART_WIRES:
        raise KeyError("%s: 선 표(cubo_finish.PART_WIRES)에 없다 — 부품 도형에 선이 있는지 확인하고 표에 더한 뒤 그린다" % name)
    return PART_WIRES[name]


def wires(paths):
    return [{"pts": [[a[0] + dx, a[1], a[2]] for a in path], "closed": False, "r": 0.9, "color": c}
            for path in paths for dx, c in ((2.5, 0x111111), (0.0, 0xffffff), (-2.5, 0xffffff))]


def ties(items):
    """색 띠 = (자리, 색[, 방향]). 방향은 그 자리 3선이 늘어선 쪽(잭의 3핀 줄) — 안 주면 가로(x). 방향을 준 띠는 옆 단자를 안 덮게 가늘다."""
    out = []
    for (x, y, z), c, *d in items:
        u, h, r = (d[0], 3.5, 1.3) if d else ((1.0, 0.0, 0.0), 4.0, 1.7)
        out.append({"pts": [[round(float(v - h * a), 2) for v, a in zip((x, y, z), u)], [round(float(v + h * a), 2) for v, a in zip((x, y, z), u)]], "closed": False, "r": r, "color": c})
    return out


def plugs(pairs):
    return [{"pts": [[a[0] + dx, a[1], a[2]], [b[0] + dx, b[1], b[2]]], "closed": False, "r": 1.3, "color": 0x111111} for a, b in pairs for dx in (2.5, 0.0, -2.5)]


def board_cables(board, servo, motors, port="3"):
    """메인보드 케이블(모범 = 3권 cubobike 55번): 서보 선(검정·흰·흰) → OUTPUT port, DC모터 선(흰 굵은 선) → 옆면 L(빨강)/R(파랑) 소켓, 짝 색 띠.
    board·servo = (p, R) 화면에 그리는 자세, motors = [((p, R), "L"|"R"), …] — 어느 모터가 L/R 인지는 교재 작동방법 쪽."""
    mp, mR = board; sp, sR = servo or (None, None)   # servo=None: 서보 없는 작품(모터 선만)
    part_end("메인보드")
    W = lambda p, R, v: [round(float(c), 2) for c in p + R @ np.array(v, float)]
    line = lambda pts, color, r: {"pts": pts, "closed": False, "r": r, "color": color}
    px = -18.5 + 3 * "1234".index(port)   # OUTPUT 핀 자리(cable3.port_mark 와 같은 x)
    pin = -13 if port == "3" else px
    out = []
    for dx, dz, c in ((-2.5, -26.0, 0x111111), (0.0, -23.5, 0xffffff), (2.5, -21.0, 0xffffff)) if servo else ():
        if part_end("서보모터"):   # 서보 쪽 선은 부품 도형에 있다
            out.append(line([W(sp, sR, (dx, -11.5, 36)), W(sp, sR, (dx, -11.5, 42)), W(sp, sR, (dx, -16, 48))], c, 0.9))
        out.append(line([W(mp, mR, (pin, 17, dz)), W(mp, mR, (pin, 24, dz))], 0x111111, 1.1))
        out.append(line([W(mp, mR, (pin, 24, dz)), W(mp, mR, (pin, 31, dz)), W(mp, mR, (pin + dx, 34, dz - 8)), W(mp, mR, (pin + dx, 34, dz - 14))], c, 0.9))
    if servo:
        out += ties(([(W(sp, sR, (0, -11.5, 40)), ORANGE)] if part_end("서보모터") else []) + [(W(mp, mR, (pin, 27, -23.5)), ORANGE, mR[:, 2])]) + cable3.port_mark(mp, mR, port, ORANGE)
    for (p, R), side in motors:
        part_end("DC모터")
        s, col, z = (-1, 0xef4444, 10) if side == "L" else (1, 0x38a3ff, 9)
        out += [line([W(mp, mR, (s * 37.25, 13.6, z)), W(mp, mR, (s * 42, 13.6, z)), W(mp, mR, (s * 42, 6, z))], 0xffffff, 2.3),
                line([W(mp, mR, (s * 42, 6, z)), W(mp, mR, (s * 44, -2, z)), W(mp, mR, (s * 44, -8, z))], 0xffffff, 1.4),
                line([W(p, R, (0, -16.5, 26.5)), W(p, R, (0, -16.5, 33)), W(p, R, (0, -10, 39))], 0xffffff, 1.4)]
        out += ties([(W(mp, mR, (s * 42, 9, z)), col), (W(p, R, (0, -16.5, 30)), col)])
    return out


def sensor_cable(board, sensor, port, color, name="터치센서"):
    """센서(터치센서·LED센서) 3P 선: 센서 끝에서 짧게 나온 3선 + 단자(INPUT A~D · OUTPUT 1~4)에 꽂힌 잭. 선이 나오는 끝 = 두 센서 모두 로컬 +z(점 3개 쪽)."""
    mp, mR = board; p, R = sensor
    draw_end = part_end(name); part_end("메인보드")
    W = lambda o, M, v: [round(float(c), 2) for c in o + M @ np.array(v, float)]
    line = lambda pts, col, r: {"pts": pts, "closed": False, "r": r, "color": col}
    px = -18.5 + 3 * "1234".index(port) if port in "1234" else 15.5 + 3 * "ABCD".index(port)
    out = []
    for dx, dz, c in ((-2.5, -26.0, 0x111111), (0.0, -23.5, 0xffffff), (2.5, -21.0, 0xffffff)):
        if draw_end:
            out.append(line([W(p, R, (dx, 0, 20)), W(p, R, (dx, 0, 26)), W(p, R, (dx, 4, 32))], c, 0.9))
        out.append(line([W(mp, mR, (px, 17, dz)), W(mp, mR, (px, 24, dz))], 0x111111, 1.1))
        out.append(line([W(mp, mR, (px, 24, dz)), W(mp, mR, (px, 31, dz)), W(mp, mR, (px + dx, 34, dz - 8)), W(mp, mR, (px + dx, 34, dz - 14))], c, 0.9))
    return out + ties(([(W(p, R, (0, 0, 24)), color)] if draw_end else []) + [(W(mp, mR, (px, 27, -23.5)), color, mR[:, 2])]) + cable3.port_mark(mp, mR, port, color)


def connect(A, plan, modes):
    """케이블 연결 번호 → 그 번호까지 꽂은 것. plan = {번호: {"servo": "3", "motors": True, "sensors": [("터치센서", "A"), …]}}.
    같은 이름 센서가 둘이면 메인보드 로컬 x 작은 것부터 적은 순서대로 단자를 준다. DC모터 L/R = 메인보드 로컬 x 의 −/+ 쪽.
    가장 뒤 번호의 연결이 완성 화면(+ 모드 불 modes)이 된다. 원래 있던 줄(고무밴드)은 그대로 이어지게 되돌려 놓는다."""
    import copy, violations as V
    last = len(A.steps)

    def carried(n):   # 화면 bandsAt 과 같은 계산(원래 줄)
        for k in range(min(n, last), 0, -1):
            kw = A.steps[k - 1].kw
            if kw.get("guideOnly") and k != n: continue   # 안내 그림 번호의 선은 그 번호에서만
            if kw.get("bands"):
                return [] if n in (kw.get("bandsHideAt") or []) else copy.deepcopy(kw["bands"])
            if kw.get("bandsEnd"):
                return []
        return []

    def cables(n, spec):
        k = min(n, last)
        def pose(q):
            pa = (q.extra or {}).get("poseAt", {}).get(str(n)) if n > last else None
            if pa:
                import asmlib
                return np.array(pa["p"], float), np.array(asmlib.euler_to_R(pa["r"]), float)
            return tuple(np.array(v, float) for v in V._drawn_pose(A, q, k))
        shown = lambda nm, k: [q for q in A.parts if q.n == nm and q.step.index <= k and not V._hidden_at(q, k)]
        k = next(j for j in range(k, 0, -1) if shown("메인보드", j))   # 마지막 번호가 따로 만드는 조립(발사체)이면 본체가 보이는 앞 번호 = 완성 화면
        live = lambda nm: shown(nm, k)
        mb = pose(live("메인보드")[0])
        lx = lambda q: float((mb[1].T @ (pose(q)[0] - mb[0]))[0])
        motors = [(pose(q), "L" if lx(q) < 0 else "R") for q in live("DC모터")] if spec.get("motors") else []
        if motors:
            print("%d번 DC모터 메인보드 로컬 x:" % n, [round(lx(q), 1) for q in live("DC모터")])
            assert sorted(s for _, s in motors) == ["L", "R"], "DC모터가 좌우로 안 나뉨"
        out = []
        if spec.get("servo"):   # 센서 선만 먼저 꽂는 번호(4권 cubogun 47번)는 서보 선·OUTPUT 표시 없음
            out = board_cables(mb, pose(live("서보모터")[0]), motors, spec["servo"])
        else:
            assert not motors, "DC모터 선은 board_cables 가 서보와 함께 그린다 — servo 없이 motors 는 지원 안 함"
        used = {}
        for i, (nm, port) in enumerate(spec.get("sensors", [])):
            q = sorted(live(nm), key=lx)[used.get(nm, 0)]
            used[nm] = used.get(nm, 0) + 1
            out += sensor_cable(mb, pose(q), port, (GREEN, 0xa855f7)[i % 2], name=nm)
        return out, mb

    orig = {n: carried(n) for n in range(1, last + 2)}
    for n, spec in plan.items():
        A.steps[n - 1].kw["bands"] = orig[n] + cables(n, spec)[0]
    for n in plan:
        if n < last and n + 1 not in plan and not A.steps[n].kw.get("bands"):
            if orig[n + 1]:
                A.steps[n].kw["bands"] = orig[n + 1]
            else:
                A.steps[n].kw["bandsEnd"] = True
    out, mb = cables(last + 1, plan[max(plan)])
    A.meta["finalBands"] = orig[last + 1] + out
    for m in modes:
        A.meta["finalBands"] += cable3.mode_mark(mb[0], mb[1], m)


def finish(A, step, mb, modes, remote_p=None, mode_no=None):
    """완성 화면: 메인보드 모드 불만 켠다. 분홍 안내 카드·3D 리모컨은 넣지 않는다(모든 로봇, 사용자 2026-12-23·12-26). 먼저 A.meta["finalBands"] 를 채워 둔다."""
    for n in modes:
        A.meta["finalBands"] += cable3.mode_mark(mb.p, mb.R, n)


if __name__ == "__main__":   # 작은 검사: 서보 쪽 선을 덧그리지 않고, 표에 없는 부품은 멈춘다
    pose = (np.zeros(3), np.eye(3))
    far = (np.array([-500.0, 0.0, 0.0]), np.eye(3))   # 메인보드를 멀리 둬서 서보 근처 점과 구분
    assert board_cables(far, None, []) == [], "서보 없으면 단자 선도 없어야 한다"
    assert not [b for b in board_cables(far, pose, []) for q in b["pts"] if q[0] > -250], "서보 쪽에 덧선이 있다"
    try:
        sensor_cable(far, pose, "A", GREEN, name="없는센서"); raise SystemExit("표에 없는 부품이 그려졌다")
    except KeyError:
        pass
    print("ok")
