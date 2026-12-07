# strip_hand 가 놓쳤던 손값(2026-12-08 트레일러)을 지우는지 본다: python test_strip_hand.py
import ast
import strip_hand as S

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
