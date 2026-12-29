"""overlap_step.first_step 확인: 3번에서 내려 겹친 뒤 4번에서 묶음째 옮기면 3번."""
import overlap_step

st = [{"parts": [{"p": [0, 0, 0]}]}, {"parts": [{"p": [0, 30, 0]}]}, {"moveMade": {"2:0": {"p": [0, 5, 0]}}},
      {"moveMade": {"1:0": {"p": [9, 0, 0]}, "2:0": {"p": [9, 5, 0]}}}]
assert overlap_step.first_step(st, 1, 0, 2, 0) == 3
assert overlap_step.first_step(st[:2], 1, 0, 2, 0) == 2   # 처음부터 그 거리면 둘 다 생긴 번호
print("OK")
