# 프로보 테크닉 전용 사본 — test_strip_hand.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# strip_hand 가 놓쳤던 손값(2026-12-08 트레일러)을 지우는지 본다: python test_strip_hand_technic.py
import ast
import strip_hand_technic as S

SRC = '''A1 = s.place("축", R, (_X[0], _X[1], -70.5)); A1.extra["dir"] = [0, 0, -1]; A1.extra["hover"] = 25
A1.extra["marks"] = [[_XF, _YW, 50.0]]; A1.extra["noMarkCheck"] = True
s.move_made(G, R, pivot=(5.0, 45.0, 260.0), shift=(_XS - _W[0], 0, -60.0 - _W[2]), group="m")
b = s.attach("블록", R, L, hover=_hv)
keep = s.place("판", R, (0, 2.5, 0)); keep.extra["hover"] = 0.01
'''
out = S.apply(SRC, S.plan(SRC))
ast.parse(out)
for gone in ("-70.5", '= 25', "_XF", "noMarkCheck", "260.0", "shift=", "hover=_hv"):
    assert gone not in out, (gone, out)
for kept in ('(0, 2.5, 0)', 'extra["hover"] = 0.01', '[0, 0, -1]', 'group="m"'):
    assert kept in out, (kept, out)
print("OK")
