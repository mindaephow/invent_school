# 프로보 테크닉 전용 사본 — test_prejoin.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# 새 부품이 끼워진 채 시작하는지 점검(violations.prejoin_bad)
from types import SimpleNamespace as N
from violations_technic import prejoin_bad
def step(i): return N(index=i, kw={}, parts=[])
s1, s2 = step(1), step(2); A = N(steps=[s1, s2])
base = N(n="판", step=s1, extra={}); s1.parts.append(base)
def add(**extra): q = N(n="발", step=s2, extra=extra, _on=base); s2.parts[:] = [q]; return prejoin_bad(A)
assert add()[0][0] == 2                      # 앞 번호 부품에 대는데 dir 없음 → 걸림
assert add(dir=(0, -1, 0)) == []             # 결합 전 모습
assert add(seated=True) == []                # 책이 이미 끼운 모습
base.step = s2; assert add() == []           # 같은 번호 작업대 첫 조립
print("ok")
