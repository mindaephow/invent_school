# 스카이 로보 1단계 0차시 "준비" 첫 실습 "안경"(교재 10쪽, 조립 1~4번). 목적: 스카이 부품(프레임·블록·볼트·너트)이 책대로 결합되는지 검증한다.
# LIST: 2단 블록 1, 둥근 프레임 2, 3단 블록 1, ㄱ 프레임 2, 1열 3구 프레임(파랑) 2, 긴 볼트 4, 너트 2, 4단 블록 2, 굴절 프레임(파랑) 2  (책 부품리스트 4쪽 / 1권 안경)
import os as _o, sys as _s
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, 'asmlib.py')) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
from skylib import *

A = start("sky01", "안경", "스카이 로보 1권 10쪽 안경 (1~3단계)", {"target": [0, 20, 0], "radius": 300, "theta": 0.6, "phi": 1.0}, __name__ == "__main__")

# ── 1 ── 2단 블록 하나를 가운데 두고 둥근 프레임 둘이 위·아래 돌기에 끼워진다(책 1번 화살표).
s1 = A.step("[교재 1] 2단 블록의 앞 돌기 2개에 둥근 프레임 둘을 끝 구멍으로 하나씩 끼웁니다(좌우로 올라가는 아치).")
s1.kw["slot"] = 1; s1.kw["history"] = "창고 1에서 1번 모델(2단 블록 + 둥근 프레임 2)을 만든다"
RX = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.0]])   # x 둘레 +90°: 블록 돌기 면이 앞(+z)을 향하고, 둥근 프레임은 세로 평면에 서서 끝 구멍이 아래·가운데가 위(⌒)
B2 = s1.place("2단 블록", RX, (0, 16, 0))
ArcA = s1.recv("둥근 프레임", RX, {"h6": (B2, "p1")})   # 책 1번: 둥근 프레임 둘이 블록 앞 돌기에 끝 구멍 하나씩으로 끼워져 좌우로 올라가는 아치(⌒⌒)를 이룬다
ArcB = s1.recv("둥근 프레임", RX, {"h1": (B2, "p2")})

# ── 2 ── 책 2번(위에서 본 그림, 오른쪽이 +x·아래가 +z): 3단 블록 윗돌기 p1·p3 에 ㄱ 프레임(노랑) 둘이 끝 구멍(h5) 하나씩으로 걸리고, 각 ㄱ 다른 팔 끝(h1)에 파랑 1×3 을 긴 볼트·너트로 잇는다.
#   블록은 오른쪽 아래로 18° 기울고(p1→p3), 왼쪽 ㄱ 은 뒤집어(앞뒤 반대) 20° 올라간 모양, 오른쪽 ㄱ 은 똑바로 선 모양 — 한 돌기에만 걸려 둘 다 그 돌기를 축으로 돈다(책 각도).
s2 = A.step("[교재 2] 3단 블록 위 돌기에 ㄱ 프레임 둘을 걸고, 각 ㄱ 프레임 끝에 파랑 1×3 프레임을 긴 볼트·너트로 잇습니다.")
s2.kw["slot"] = 2; s2.kw["history"] = "창고 2에서 2번 모델(3단 블록 + ㄱ 프레임 2 + 파랑 1×3 2)을 따로 만든다"
s2.kw["hideMade"] = {"1": "그룹 1"}   # 책 2번 그림에는 1번 모델이 없다(창고 2 는 비어 있다)
RB3 = Ry(-18.3)   # 블록 길이 방향 p1→p3 이 책에서 오른쪽 아래로 18° (돌기는 위 +y 그대로)
B3 = s2.place("3단 블록", RB3, (0, 9.9, 0))   # 새 창고 첫 부품(앵커): 아래 돌기 끝이 바닥(y 0)에 닿는다
def Rflip(a): return np.array([[np.cos(a), 0, np.sin(a)], [0, -1, 0], [np.sin(a), 0, -np.cos(a)]])   # 가로축 둘레 180°(뒤집기) — ㄱ 의 B 팔(h3→h5)이 (sin a, −cos a) 방향
RL = Rflip(np.radians(70))   # 왼쪽 ㄱ: B 팔(큰 구멍 h4)이 오른쪽 위 20°로 블록 p1 에 닿고 A 팔(h3→h1)이 위로
RR = np.diag([-1, 1, -1.0])   # 오른쪽 ㄱ: B 팔이 위(−z)로 블록 p3 에 닿고 A 팔이 오른쪽(+x)으로
L1 = s2.recv("ㄱ 프레임", RL, {"h5": (B3, "p1")})
L2 = s2.recv("ㄱ 프레임", RR, {"h5": (B3, "p3")})
# 파랑 1×3: ㄱ A 팔 끝(h1) 바로 아래(뒤)에 닿게 놓고(면 규칙 place_rest), 팔 방향 바깥으로 뻗는다. 긴 볼트는 ㄱ 위에서 두 판을 꿰고, 너트는 파랑 아래에서 볼트 끝을 받는다.
_hw2 = []; F3 = []
for _L, _R in ((L1, RL), (L2, RR)):
    _F = s2.place_rest("1열 3구 프레임(파랑)", R_cols(-_R[:, 0], (0, 1, 0)), "h1", _L, "h1", (0, -1, 0), dir=(0, -1, 0), joinOrder=2)   # 결합 전: ㄱ 아래로 떨어져 있다가 올라와 붙는다
    _bt = s2.attach("긴 볼트", np.eye(3), {"p1": (_L, "h1")}, joinOrder=3, pegDepth=partlib.get("긴 볼트")["pegs"][0]["len"])   # 볼트 몸통 전체(12)가 구멍에 든다 — 화살표 꼬리는 뜬 볼트 끝
    _nt = s2.place_rest("너트", np.eye(3), "h1", _F, "h1", (0, -1, 0), recv=True, via=(_bt, "p1"), dir=(0, -1, 0), joinOrder=4)
    _bg = _bt.peg("p1"); _tip = np.array(_bg["pos"], float) + np.array(_bg["dir"], float) * _bg["len"] / 2   # 볼트 끝(책 화살표가 닿는 곳) — 너트 몸통 밖으로 더 나와 있다
    _nt.extra["thick"] = round(2 * float(np.dot(_tip - np.array(_nt.hole("h1")["pos"], float), (0, -1, 0))), 3)   # 링 = 화살표 끝 − 방향×두께/2 가 너트 구멍 중심에 오게 두께를 계산한다(손값 아님, 3번 thick=_nut_len 과 같은 방식)
    F3.append(_F); _hw2 += [_bt, _nt]
F3a, F3b = F3

# ── 3 ── 책 3번(완성 사진으로 확인): 안경 앞면은 세워 놓은 한 평면(xy, 보는 쪽 +z). 2번 모델(ㄱ 둘 + 파랑 1×3 둘 + 3단 블록)을 세워 1번 모델(둥근 프레임 둘 + 2단 블록) 뒤에 대고,
#   두 아치의 바깥 끝 구멍이 파랑 1×3 의 바깥 끝 구멍과 겹치게 한다. 그 끝(아치+파랑)에 긴 볼트를 박아 뒤로 뻗은 4단 블록 끝 나사 구멍에 고정한다(안경다리).
s3 = A.step("[교재 3] 2번 모델을 세워 1번 모델 뒤에 대고, 양쪽 끝(아치 + 파랑 1×3)을 긴 볼트로 4단 블록 끝에 고정합니다.")
s3.kw["showMade"] = ["2"]; s3.kw["slot"] = 1; s3.kw["history"] = "창고 1의 1번 모델에 창고 2의 2번 모델을 합친다(책 3번)"
_g1 = A.group("그룹 1", [B2, ArcA, ArcB])
_piv = np.array(B3.p, float)
_stand = lambda v: RX @ (np.array(v, float) - _piv) + _piv   # 2번 모델을 세운다(회전만 책 방향)
def _Rzz(a): return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1.0]])
_lf = min(("h1", "h3"), key=lambda h: _stand(F3a.hole(h)["pos"])[0]); _rf = max(("h1", "h3"), key=lambda h: _stand(F3b.hole(h)["pos"])[0])
_a0L = np.array(ArcA.hole("h1")["pos"], float); _a0R = np.array(ArcB.hole("h6")["pos"], float)   # 1번 모델 아치 바깥 끝 구멍(옮기기 전)
# 안경은 좌우 대칭·수평(책 1번 ⌒⌒ · 4번 나란한 안경다리): 2번 모델을 세운 뒤 3단 블록을 수평으로 놓고, ㄱ 은 블록 돌기 하나에만 걸려 그 돌기를 축(z)으로 돌므로(2번 해설)
# 각 ㄱ 묶음(ㄱ+파랑+볼트·너트)을 파랑 바깥 끝 구멍 사이가 아치 바깥 끝 사이(133.1)와 같아지는 각으로 돌린다 — ㄱ 은 V 모양. 모두 구멍에서 계산한다.
_d3 = _stand(B3.peg("p3")["pos"]) - _stand(B3.peg("p1")["pos"]); _Rb0 = _Rzz(-np.arctan2(_d3[1], _d3[0]))
_lvl = lambda v: _Rb0 @ (_stand(v) - _piv) + _piv
_cL = _lvl(B3.peg("p1")["pos"]); _cR = _lvl(B3.peg("p3")["pos"]); _Larc = float(np.linalg.norm(_a0R - _a0L)); _half = (_cR[0] - _cL[0]) / 2
def _swing(c0, hole, side):   # side −1 왼쪽, +1 오른쪽: 파랑 바깥 끝이 블록 가운데에서 side×아치길이/2, 돌기보다 위
    v = _lvl(hole["pos"]) - c0; ph = np.arccos((_Larc / 2 - _half) / np.hypot(v[0], v[1]))
    return (ph if side > 0 else np.pi - ph) - np.arctan2(v[1], v[0])
_alL = _swing(_cL, F3a.hole(_lf), -1); _alR = _swing(_cR, F3b.hole(_rf), 1)
_hing = {id(q): (_alL, _cL) for q in (L1, F3a, _hw2[0], _hw2[1])}; _hing.update({id(q): (_alR, _cR) for q in (L2, F3b, _hw2[2], _hw2[3])})
_lo = 1e9
for _q in [B3, L1, L2, F3a, F3b] + _hw2:
    _al, _c0 = _hing.get(id(_q), (0.0, _cL)); _Rq = _Rzz(_al) @ _Rb0 @ RX @ np.array(_q.R, float); _c = _Rzz(_al) @ (_lvl(_q.p) - _c0) + _c0
    _lo = min(_lo, float(_c[1]) - float(np.abs(_Rq[1]) @ (np.array(partlib.get(_q.n)["size"], float) / 2)))
_fr = partlib.get("굴절 프레임(파랑)"); _Pr0 = _Rzz(_alR) @ (_lvl(F3b.hole(_rf)["pos"]) - _cR) + _cR
_lo = min(_lo, float(_Pr0[1]) - _fr["size"][2] / 2 + _fr["holes"][0]["pos"][2])   # 4번 안경다리의 꺾인 끝(블록 옆 돌기에서 아래로)이 바닥 위 — 3·4번 높이가 같게
_sh0 = np.array([0.0, -_lo, 0.0])
def _hmove(name, parts, al, c0):
    s3.move_made(A.group(name, parts), _Rzz(al) @ _Rb0 @ RX, pivot=tuple(_piv), shift=tuple(_Rzz(al) @ (_piv - c0) + c0 + _sh0 - _piv), dir=(0, 0, -1), group="그룹 2", noGuide=True)
_hmove("그룹 2 블록", [B3], 0.0, _cL)   # 2번 모델을 세운다(위치는 바닥에 닿게 계산)
_hmove("그룹 2 왼쪽", [L1, F3a, _hw2[0], _hw2[1]], _alL, _cL)
_hmove("그룹 2 오른쪽", [L2, F3b, _hw2[2], _hw2[3]], _alR, _cR)
_Pl = np.array(F3a.hole(_lf)["pos"], float); _Pr = np.array(F3b.hole(_rf)["pos"], float)   # 세운 2번 모델의 파랑 바깥 끝 구멍 둘
_th = np.arctan2((_Pr - _Pl)[1], (_Pr - _Pl)[0]) - np.arctan2((_a0R - _a0L)[1], (_a0R - _a0L)[0])   # 아치 끝 둘을 잇는 선이 파랑 끝 둘을 잇는 선과 나란해지게 돌린다
Rz = _Rzz(_th)
_mid0 = (_a0L + _a0R) / 2
_zf = max(float(q.p[2]) + float(np.abs(np.array(q.R, float)[2]) @ (np.array(partlib.get(q.n)["size"], float) / 2)) for q in (L1, L2))   # ㄱ 앞면. 책 3번: 아치와 ㄱ 은 같은 층(둘 다 파랑 1×3 위에 얹힌다)
_sh1 = (_Pl + _Pr) / 2 - _mid0; _sh1[2] = (_zf - float(partlib.get(ArcA.n)["size"][1]) / 2) - float(ArcA.hole("h1")["pos"][2])
print("[3번 합치기] 왼쪽 ㄱ 돌림 %.1f°, 오른쪽 ㄱ 돌림 %.1f°, 1번 모델 돌림 %.1f°, 아치 길이 %.1f ↔ 파랑 간격 %.1f mm" % (np.degrees(_alL), np.degrees(_alR), np.degrees(_th), _Larc, np.linalg.norm(_Pr - _Pl)))
s3.move_made(_g1, Rz, pivot=tuple(_mid0), shift=tuple(float(v) for v in _sh1), dir=(0, 0, -1), hover=0.01, noGuide=True, group="그룹 1", marks="auto")   # 받는 모델은 제자리(책 3번 화살표 없음)
Rb = R_cols((0, 0, -1), (1, 0, 0))   # 블록: 길이가 뒤(−z)로, 돌기가 양옆(±x) — 책 4번: 프레임이 블록 바깥 옆면에 붙고 구멍 뚫린 면이 위
Rbolt = R_cols((1, 0, 0), (0, 0, 1))   # 볼트: 머리 앞(+z), 끝이 뒤(−z)
_bt3 = [s3.attach("긴 볼트", Rbolt, {"p1": (_arc, _ah)}, hostPose=True, joinOrder=3, pegDepth=partlib.get("긴 볼트")["pegs"][0]["len"]) for _arc, _ah in ((ArcA, "h1"), (ArcB, "h6"))]   # 아치 끝 구멍 → 파랑 → 블록 끝 나사 구멍
_nut_len = next(h["len"] for h in partlib.get("4단 블록")["holes"] if h["id"] == "h5")
B4 = s3.place_rest("4단 블록", Rb, "h5", F3a, _lf, (0, 0, -1), hostPose=True, recv=True, via=(_bt3[0], "p1"), dir=(0, 0, -1), joinOrder=2, thick=_nut_len)   # 끝면 나사 구멍이 파랑 뒷면에 닿는다. thick = 끝 나사 구멍 깊이(초록 링이 그 구멍에 오게)
Bg = s3.place_rest("4단 블록", Rb, "h5", F3b, _rf, (0, 0, -1), hostPose=True, recv=True, via=(_bt3[1], "p1"), dir=(0, 0, -1), joinOrder=2, thick=_nut_len)
for _bk, _bb in ((B4, _bt3[0]), (Bg, _bt3[1])):   # 링 = 화살표 끝(볼트 끝) − 방향×두께/2 가 블록 끝 나사 구멍 중심에 오게 두께를 계산한다(2번 너트와 같은 방식)
    _g3 = _bb.peg("p1"); _t3 = np.array(_g3["pos"], float) + np.array(_g3["dir"], float) * _g3["len"] / 2
    _bk.extra["thick"] = round(2 * float(np.dot(_t3 - np.array(_bk.hole("h5")["pos"], float), np.array(_bk.extra["dir"], float))), 3)
# ── 4 ── 책 4번: 굴절 프레임의 긴 팔 끝 2칸(작은 상자의 분홍 구멍)을 블록 바깥 옆면의 뒤쪽 돌기 2개에 끼운다 — 뒤로 뻗고 끝이 아래로 꺾인다(안경다리).
s4 = A.step("[교재 4] 4단 블록 바깥 옆면의 뒤쪽 돌기 2개에 굴절 프레임의 끝 구멍 2개를 끼웁니다 — 안경 완성.")
s4.kw["slot"] = 1
def _leg(blk, other):   # 바깥(다른 블록 반대쪽) 옆면 돌기 가운데 뒤쪽(−z) 2개 — 프레임 끝 구멍 h1 이 앞쪽
    out = np.sign(blk.p[0] - other.p[0])
    pg = sorted((c["id"] for c in blk.conn["pegs"] if blk.peg(c["id"])["dir"][0] * out > 0.5), key=lambda i: blk.peg(i)["pos"][2])[:2]
    return {"h1": (blk, pg[1]), "h2": (blk, pg[0])}
Fa = s4.recv("굴절 프레임(파랑)", Rb, _leg(B4, Bg))
Fb = s4.recv("굴절 프레임(파랑)", Rb, _leg(Bg, B4))

USED = {1: "2단 블록 1, 둥근 프레임 2", 2: "3단 블록 1, ㄱ 프레임 2, 1열 3구 프레임(파랑) 2, 긴 볼트 2, 너트 2", 3: "4단 블록 2, 긴 볼트 2", 4: "굴절 프레임(파랑) 2"}
CAMS = {1: (0.32, 0.95), 2: (0.0, 0.45), 3: (0.5, 1.1), 4: (0.86, 0.86)}   # 3·4번: 책 구도(눈). 4번 = mkfit3d 11점 참고값(6.6px 미달), 3번은 책 사진이 약 40° 기운 롤이라 뷰어 카메라로 같은 그림이 안 나온다
_h1 = [q.extra.get('hover') for q in A.steps[0].parts]   # 1번은 이미 끝난 번호라 띄움을 바꾸지 않는다
import moves as mv; mv.auto_hover(A)
for q, h in zip(A.steps[0].parts, _h1): (q.extra.update(hover=h) if h is not None else q.extra.pop('hover', None))   # 결합 전 띄움 거리(규칙 G1c, 손값 아님)
floor_lift(A, 2)   # 2번: 너트 띄움이 바닥 아래로 가면 화면 전체를 올린다(계산)
floor_lift(A, 4)   # 4번
floor_lift(A, 3)   # 3번: 블록 아래가 바닥 아래로 가면 화면 전체를 올린다(계산)
finish(A, "sky01", USED, CAMS, fit=(1,), eye=(2, 3, 4))   # 1번 카메라 = mkfit3d(둥근 프레임 구멍 12점 PnP 1.66px). 2번은 사용자 지시로 θ0(X축 수평), 2~4번은 책에서 읽은 방향
if __name__ == "__main__":
    import numpy as _np
    for q in A.parts:
        print(q.name, [round(float(v), 1) for v in q.p], 'R', _np.round(_np.array(q.R, float), 1).tolist())
    print('경고', A.warn)
