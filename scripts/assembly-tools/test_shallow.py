# shallow_bad 자체 검사: 끝까지 든 돌기는 아래 구멍과 살짝 겹쳐도 통과, 덜 든 돌기는 잡는다.
import types, numpy as np, violations, stepchecks
def part(n, pegs=(), holes=(), y=0.0):
    return types.SimpleNamespace(n=n, p=np.array((0.0, y, 0.0)), R=np.eye(3), conn={"pegs": list(pegs), "holes": list(holes)}, extra={})
def c(i, y, ln): return {"id": i, "pos": (0.0, y, 0.0), "dir": (0.0, 1.0, 0.0), "len": ln}
def run(parts):
    A = types.SimpleNamespace(steps=[types.SimpleNamespace(parts=parts)])
    stepchecks.pose_at = lambda A, q, k: (q.p, q.R); violations._hidden_at = lambda q, k: False
    return violations.shallow_bad(A, 1)
board = part("보드", pegs=[c("p", 2.5, 5.0)])          # 돌기 구간 0~5
top = part("위판", holes=[c("h", 2.5, 5.0)])            # 0~5 = 끝까지
low = part("아래", holes=[c("s", -2.5, 8.0)])           # -6.5~1.5 = 1.5 겹침
assert run([board, top, low]) == []
assert len(run([board, low])) == 1
print("ok")
