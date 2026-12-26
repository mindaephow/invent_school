# 프로보 테크닉 전용 사본 — cubo_finish.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
"""큐보 케이블 표시·완성 화면 도구(사용자 2026-12-19, 모범 = 3권 autocatapult). 조립도 스크립트는 좌표만 주고 모양은 여기서 만든다.
wires(길들) 짧은 3선(검정·흰·흰) · ties(점, 색) 짝 색 띠 · plugs(시작, 끝) 듀폰 잭 — step.kw["bands"] 에 더한다. 단자 표시는 cable3.port_mark.
finish(A, 마지막 step, 메인보드, 모드 번호들, 리모컨 자리) 완성 화면: 모드칸 파랑(카드·3D 리모컨 없음). 먼저 A.meta["finalBands"] 를 채워 둔다."""
import base64, os
import numpy as np
import cable3_technic as cable3

GREEN, ORANGE = 0x22c55e, 0xf59e0b
_HERE = os.path.dirname(os.path.abspath(__file__))


def wires(paths):
    return [{"pts": [[a[0] + dx, a[1], a[2]] for a in path], "closed": False, "r": 0.9, "color": c}
            for path in paths for dx, c in ((2.5, 0x111111), (0.0, 0xffffff), (-2.5, 0xffffff))]


def ties(items):
    return [{"pts": [[x - 4.0, y, z], [x + 4.0, y, z]], "closed": False, "r": 1.7, "color": c} for (x, y, z), c in items]


def plugs(pairs):
    return [{"pts": [[a[0] + dx, a[1], a[2]], [b[0] + dx, b[1], b[2]]], "closed": False, "r": 1.3, "color": 0x111111} for a, b in pairs for dx in (2.5, 0.0, -2.5)]


def finish(A, step, mb, modes, remote_p=None, mode_no=None):
    """완성 화면: 메인보드 모드 불만 켠다. 분홍 안내 카드·3D 리모컨은 넣지 않는다(모든 로봇, 사용자 2026-12-23·12-26). 먼저 A.meta["finalBands"] 를 채워 둔다."""
    for n in modes:
        A.meta["finalBands"] += cable3.mode_mark(mb.p, mb.R, n)
