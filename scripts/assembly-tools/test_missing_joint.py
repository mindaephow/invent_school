# supervise.missing_joint 확인 — python test_missing_joint.py [<메타 이름> …]  이름을 주면 그 조립도에서 관절이 빠진 번호를 보여 준다
import os, sys, json
names, sys.argv = sys.argv[1:], ["supervise.py"]
src = open("supervise.py", encoding="utf-8").read(); g = {"__file__": os.path.abspath("supervise.py")}
i = src.index("ROTARY = "); exec("import json, os, sys\n" + src[i:src.index("def approve(", i)], g); mj = g["missing_joint"]
A = [{"parts": [{"n": "DC모터"}]}, {"parts": [{"n": "작은바퀴"}]}, {"parts": [{"n": "8볼트"}], "moveMade": {"2:0": {}}}, {"parts": [{"n": "너트"}]}]
assert mj("met99", 3, A, []) == ["작은바퀴"]      # 옮겨 끼운 바퀴도 잡는다
assert mj("met99", 3, A, [3]) == [] and mj("met99", 4, A, []) == [] and mj("met99", 1, A, []) == []
assert mj("met99", 1, A[1:], []) == [] and mj("zzz99", 3, A, []) == []
print("통과")
import asmpath
for a in names:
    n = len(json.load(open(asmpath.resolve(a + "_asm.json"), encoding="utf-8"))["steps"])
    print(a, {k: m for k in range(1, n + 1) for m in [mj(a, k)] if m})
