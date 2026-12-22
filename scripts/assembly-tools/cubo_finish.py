"""큐보 케이블 표시·완성 화면 도구(사용자 2026-12-19, 모범 = 3권 autocatapult). 조립도 스크립트는 좌표만 주고 모양은 여기서 만든다.
wires(길들) 짧은 3선(검정·흰·흰) · ties(점, 색) 짝 색 띠 · plugs(시작, 끝) 듀폰 잭 — step.kw["bands"] 에 더한다. 단자 표시는 cable3.port_mark.
finish(A, 마지막 step, 메인보드, 모드 번호들, 리모컨 자리) 완성 화면: 모드칸 파랑 + "모드 N번"·리모컨 그림 + 3D 리모컨. 먼저 A.meta["finalBands"] 를 채워 둔다."""
import base64, os
import numpy as np
import cable3

GREEN, ORANGE = 0x22c55e, 0xf59e0b
_HERE = os.path.dirname(os.path.abspath(__file__))


def wires(paths):
    return [{"pts": [[a[0] + dx, a[1], a[2]] for a in path], "closed": False, "r": 0.9, "color": c}
            for path in paths for dx, c in ((2.5, 0x111111), (0.0, 0xffffff), (-2.5, 0xffffff))]


def ties(items):
    return [{"pts": [[x - 4.0, y, z], [x + 4.0, y, z]], "closed": False, "r": 1.7, "color": c} for (x, y, z), c in items]


def plugs(pairs):
    return [{"pts": [[a[0] + dx, a[1], a[2]], [b[0] + dx, b[1], b[2]]], "closed": False, "r": 1.3, "color": 0x111111} for a, b in pairs for dx in (2.5, 0.0, -2.5)]


def board_cables(board, servo, motors, port="3"):
    """메인보드 케이블(모범 = 3권 cubobike 55번): 서보 선(검정·흰·흰) → OUTPUT port, DC모터 선(흰 굵은 선) → 옆면 L(빨강)/R(파랑) 소켓, 짝 색 띠.
    board·servo = (p, R) 화면에 그리는 자세, motors = [((p, R), "L"|"R"), …] — 어느 모터가 L/R 인지는 교재 작동방법 쪽."""
    mp, mR = board; sp, sR = servo
    W = lambda p, R, v: [round(float(c), 2) for c in p + R @ np.array(v, float)]
    line = lambda pts, color, r: {"pts": pts, "closed": False, "r": r, "color": color}
    px = -18.5 + 3 * "1234".index(port)   # OUTPUT 핀 자리(cable3.port_mark 와 같은 x)
    pin = -13 if port == "3" else px
    out = []
    for dx, dz, c in ((-2.5, -26.0, 0x111111), (0.0, -23.5, 0xffffff), (2.5, -21.0, 0xffffff)):
        out.append(line([W(sp, sR, (dx, -11.5, 36)), W(sp, sR, (dx, -11.5, 42)), W(sp, sR, (dx, -16, 48))], c, 0.9))
        out.append(line([W(mp, mR, (pin, 17, dz)), W(mp, mR, (pin, 24, dz))], 0x111111, 1.1))
        out.append(line([W(mp, mR, (pin, 24, dz)), W(mp, mR, (pin, 31, dz)), W(mp, mR, (pin + dx, 34, dz - 8)), W(mp, mR, (pin + dx, 34, dz - 14))], c, 0.9))
    out += ties([(W(sp, sR, (0, -11.5, 40)), ORANGE), (W(mp, mR, (pin, 27, -23.5)), ORANGE)]) + cable3.port_mark(mp, mR, port, ORANGE)
    for (p, R), side in motors:
        s, col, z = (-1, 0xef4444, 10) if side == "L" else (1, 0x38a3ff, 9)
        out += [line([W(mp, mR, (s * 37.25, 13.6, z)), W(mp, mR, (s * 42, 13.6, z)), W(mp, mR, (s * 42, 6, z))], 0xffffff, 2.3),
                line([W(mp, mR, (s * 42, 6, z)), W(mp, mR, (s * 44, -2, z)), W(mp, mR, (s * 44, -8, z))], 0xffffff, 1.4),
                line([W(p, R, (0, -16.5, 26.5)), W(p, R, (0, -16.5, 33)), W(p, R, (0, -10, 39))], 0xffffff, 1.4)]
        out += ties([(W(mp, mR, (s * 42, 9, z)), col), (W(p, R, (0, -16.5, 30)), col)])
    return out


def finish(A, step, mb, modes, remote_p, mode_no):
    """modes = 켜지는 칸 번호(책 작동방법 쪽), mode_no = 모드 번호, remote_p = 3D 리모컨 가운데(y = 바닥 + 7.5)."""
    for n in modes:
        A.meta["finalBands"] += cable3.mode_mark(mb.p, mb.R, n)
    step.place("리모컨", np.array([[0.0, 0, -1], [0, 1, 0], [1, 0, 0]]), np.array(remote_p, float), finalOnly=True, loose=True)
    img = base64.b64encode(open(os.path.join(_HERE, "cubo_remote.svg"), "rb").read()).decode()
    A.meta["finalMark"] = {"type": "caution", "label": "모드 %d번" % mode_no, "modes": list(modes), "img": "data:image/svg+xml;base64," + img}
