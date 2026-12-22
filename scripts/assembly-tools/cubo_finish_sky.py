# 스카이 로보 전용 사본 — cubo_finish.py 에서 갈라냈다(2026-12-20). 원본(큐보) 수정은 자동으로 들어오지 않는다.
# 분류 ② 결합 방식 의존 — 미적용(큐보 값·큐보 결합 방식 그대로라 스카이 판정으로 믿지 말 것): 큐보 케이블·리모컨 모양 — 스카이 부품에 맞춘 것 아님.
"""스카이 로보 케이블 표시·완성 화면 도구(사용자 2026-12-19, 모범 = 3권 autocatapult). 조립도 스크립트는 좌표만 주고 모양은 여기서 만든다.
wires(길들) 짧은 3선(검정·흰·흰) · ties(점, 색) 짝 색 띠 · plugs(시작, 끝) 듀폰 잭 — step.kw["bands"] 에 더한다. 단자 표시는 cable3.port_mark.
finish(A, 메인보드, ["R2"]) 완성 화면: 켜지는 LED + "리모컨 모드"·L-M·R-M 그림."""
import numpy as np
import cable3_sky as cable3

GREEN, ORANGE = 0x22c55e, 0xf59e0b
MZ = 28.0   # 메인보드 모터 단자 가운데의 부품 좌표 z (DB 모양의 J2 금색 핀에서 잼, 2026-12-22)


def wires(paths):
    return [{"pts": [[a[0] + dx, a[1], a[2]] for a in path], "closed": False, "r": 0.9, "color": c}
            for path in paths for dx, c in ((2.5, 0x111111), (0.0, 0xffffff), (-2.5, 0xffffff))]


def ties(items):
    return [{"pts": [[x - 4.0, y, z], [x + 4.0, y, z]], "closed": False, "r": 1.7, "color": c} for (x, y, z), c in items]


def motor_leads(items):
    """DC모터에서 나온 선을 세운 2X9 아래 틈으로 빼서 중간에서 끊고, 좌우 색 띠를 두른다(사용자 2026-12-22, 책 로켓카 3·4번). items = [(모터, "L"|"R"), …] (모터 = .p .R).
    부품 안의 선 토막 끝(부품 좌표, make-metasky-parts.mjs skyDcMotor)에서 이어 그린다 — 선 모양이 바뀌면 같이 고친다.
    왼쪽 모터는 위아래 뒤집혀 있어 부품 모양 하나로는 두 쪽 다 아래로 못 보내므로 조립도 bands 로 그린다. 내려가는 높이 = 모터 가운데 − 6(판 윗면 + 4)."""
    out = []
    F = lambda q: [round(float(v), 2) for v in q]
    for m, side in items:
        p, R = np.array(m.p, float), np.array(m.R, float)
        y, ends = p[1] - 6.0, [p + R @ np.array([19.25, h, 11.0]) for h in (1.0, -1.0)]
        z = float(ends[0][2]); zo = z + (-4.0 if side == "L" else 4.0)
        for e, dz, color in ((ends[0], 1.2, 0xb5232c), (ends[1], -1.2, 0x111214)):
            path = [e, (e[0] - 0.4, y, z + dz), (e[0] - 7.0, y, z + dz), (e[0] - 15.0, y, zo + dz)]
            out += [{"pts": [F(a), F(b)], "closed": False, "r": 0.8, "color": color} for a, b in zip(path, path[1:])]
        c, v = np.array([ends[0][0] - 9.5, y, z + (zo - z) * 2.5 / 8]), np.array([-8.0, 0.0, zo - z]); v = v / np.linalg.norm(v)
        out.append({"pts": [F(c - 2 * v), F(c + 2 * v)], "closed": False, "r": 2.4, "color": {"L": 0xe0182d, "R": 0x2563eb}[side]})
    return out


def motor_mb_ends(mb_p, mb_R, top=7.5):
    """메인보드 L-MOTOR·R-MOTOR 단자 쪽 모터 케이블 끝: 꽂힌 2핀 플러그 + 짧은 선(검정 −x·빨강 +x, 책 26번) + 좌우 색 띠 + 단자 테두리(큐보 케이블 규칙).
    mb_p·mb_R = 메인보드 부품의 p·R, top = 메인보드 부품 좌표의 윗면 높이(y). 단자 자리 = make-metasky-parts.mjs J2 (x ∓21.3, y −28, 홈 6×4)."""
    out = []
    W = lambda q: [round(float(v), 2) for v in np.array(mb_p, float) + np.array(mb_R, float) @ np.array(q, float)]
    line = lambda a, b, r, c: out.append({"pts": [W(a), W(b)], "closed": False, "r": r, "color": c})
    for x, color in ((-21.3, 0xe0182d), (21.3, 0x2563eb)):
        for d, wc in ((-1.27, 0x111214), (1.27, 0xb5232c)):
            line((x + d, top - 3, MZ), (x + d, top + 6, MZ), 1.2, 0x161616)
            line((x + d, top + 6, MZ), (x + d, top + 16, MZ), 0.8, wc)
        line((x, top + 9, MZ), (x, top + 13, MZ), 2.5, color)
        c = [(x - 3.6, top + 0.2, MZ - 2.6), (x + 3.6, top + 0.2, MZ - 2.6), (x + 3.6, top + 0.2, MZ + 2.6), (x - 3.6, top + 0.2, MZ + 2.6)]
        for a, b in zip(c, c[1:] + c[:1]): line(a, b, 0.45, color)
    return out


def power_mb_ends(mb_p, mb_R, top=7.5):
    """메인보드 가운데 POWER 잭 2개에 꽂힌 빨간 2핀 플러그(건전지케이스 전원 케이블 2개, 책 25·완성 사진) + 짧은 선(빨강+·검정−). 긴 선은 안 그린다.
    잭 자리 = make-metasky-parts.mjs JP (생성 좌표 x ∓5.6, y -27.2 → 부품 z +27.2)."""
    out = []
    W = lambda q: [round(float(v), 2) for v in np.array(mb_p, float) + np.array(mb_R, float) @ np.array(q, float)]
    line = lambda a, b, r, c: out.append({"pts": [W(a), W(b)], "closed": False, "r": r, "color": c})
    for x in (-5.6, 5.6):
        for d, wc in ((-1.27, 0x111214), (1.27, 0xb5232c)):
            line((x + d, top - 3, 27.2), (x + d, top + 6, 27.2), 1.2, 0xe0182d)
            line((x + d, top + 6, 27.2), (x + d, top + 16, 27.2), 0.8, wc)
    return out


def case_plug(case_p, case_R, follow=None):
    """건전지케이스 2핀 단자(부품 x +33 끝면 음각, 가운데 y +1.5·z 0, 핀 z ∓1.45 — make-metasky-parts.mjs '건전지케이스')에 꽂힌 빨간 2핀 플러그 + 짧은 선(빨강 +·검정 −, 사용자 2026-12-22).
    긴 선은 그리지 않는다. + 쪽(부품 z +)은 추정. follow = "번호:부품순서" 면 케이스가 날아올 때 같이 움직인다."""
    out = []
    W = lambda q: [round(float(v), 2) for v in np.array(case_p, float) + np.array(case_R, float) @ np.array(q, float)]
    def line(a, b, r, c): out.append(dict({"pts": [W(a), W(b)], "closed": False, "r": r, "color": c}, **({"follow": follow} if follow else {})))
    for z, wc in ((1.45, 0xb5232c), (-1.45, 0x111214)):
        line((29.0, 1.5, z), (38.0, 1.5, z), 2.2, 0xe0182d)
        line((38.0, 1.5, z), (46.0, 1.5, z * 1.6), 0.8, wc)
        line((46.0, 1.5, z * 1.6), (50.0, -3.0, z * 2.2), 0.8, wc)
    return out


def plugs(pairs):
    return [{"pts": [[a[0] + dx, a[1], a[2]], [b[0] + dx, b[1], b[2]]], "closed": False, "r": 1.3, "color": 0x111111} for a, b in pairs for dx in (2.5, 0.0, -2.5)]


def finish(A, mb, leds, label="리모컨 모드", ports=("L-M", "R-M"), step=None, remote_p=None):
    """완성 화면(책 완성 쪽의 모드 그림): 켜지는 LED 덧그리기 + 글(label)·LED 칸 그림·모터 단자(ports). 값은 전부 책에 나온 대로 준다.
    leds = ["R2"] 처럼 색+숫자. 3D 리모컨은 책에 있을 때만 step·remote_p(가운데, y = 바닥 + 7.5)를 준다.
    finalBands 가 있으면 완성 화면은 그것만 그리므로 케이블 줄은 먼저 A.meta["finalBands"] 에 채워 둔다."""
    A.meta.setdefault("finalBands", []).extend(cable3.mode_mark(mb.p, mb.R, leds))
    if remote_p is not None:
        step.place("리모컨", np.array([[0.0, 0, -1], [0, 1, 0], [1, 0, 0]]), np.array(remote_p, float), finalOnly=True, loose=True)
    A.meta["finalMark"] = {"type": "caution", "label": label, "leds": list(leds), "ports": list(ports)}
