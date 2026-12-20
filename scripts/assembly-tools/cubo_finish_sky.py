# 스카이 로보 전용 사본 — cubo_finish.py 에서 갈라냈다(2026-12-20). 원본(큐보) 수정은 자동으로 들어오지 않는다.
# 분류 ② 결합 방식 의존 — 미적용(큐보 값·큐보 결합 방식 그대로라 스카이 판정으로 믿지 말 것): 큐보 케이블·리모컨 모양 — 스카이 부품에 맞춘 것 아님.
"""스카이 로보 케이블 표시·완성 화면 도구(사용자 2026-12-19, 모범 = 3권 autocatapult). 조립도 스크립트는 좌표만 주고 모양은 여기서 만든다.
wires(길들) 짧은 3선(검정·흰·흰) · ties(점, 색) 짝 색 띠 · plugs(시작, 끝) 듀폰 잭 — step.kw["bands"] 에 더한다. 단자 표시는 cable3.port_mark.
finish(A, 마지막 step, 메인보드, 모드 번호들, 리모컨 자리) 완성 화면: 모드칸 파랑 + "모드 N번"·리모컨 그림 + 3D 리모컨. 먼저 A.meta["finalBands"] 를 채워 둔다."""
import base64, os
import numpy as np
import cable3_sky as cable3

GREEN, ORANGE = 0x22c55e, 0xf59e0b
_HERE = os.path.dirname(os.path.abspath(__file__))


def wires(paths):
    return [{"pts": [[a[0] + dx, a[1], a[2]] for a in path], "closed": False, "r": 0.9, "color": c}
            for path in paths for dx, c in ((2.5, 0x111111), (0.0, 0xffffff), (-2.5, 0xffffff))]


def ties(items):
    return [{"pts": [[x - 4.0, y, z], [x + 4.0, y, z]], "closed": False, "r": 1.7, "color": c} for (x, y, z), c in items]


def plugs(pairs):
    return [{"pts": [[a[0] + dx, a[1], a[2]], [b[0] + dx, b[1], b[2]]], "closed": False, "r": 1.3, "color": 0x111111} for a, b in pairs for dx in (2.5, 0.0, -2.5)]


def finish(A, step, mb, modes, remote_p, mode_no):
    """modes = 켜지는 칸 번호(책 작동방법 쪽), mode_no = 모드 번호, remote_p = 3D 리모컨 가운데(y = 바닥 + 7.5)."""
    for n in modes:
        A.meta["finalBands"] += cable3.mode_mark(mb.p, mb.R, n)
    step.place("리모컨", np.array([[0.0, 0, -1], [0, 1, 0], [1, 0, 0]]), np.array(remote_p, float), finalOnly=True, loose=True)
    img = base64.b64encode(open(os.path.join(_HERE, "cubo_remote.svg"), "rb").read()).decode()
    A.meta["finalMark"] = {"type": "caution", "label": "모드 %d번" % mode_no, "modes": list(modes), "img": "data:image/svg+xml;base64," + img}
