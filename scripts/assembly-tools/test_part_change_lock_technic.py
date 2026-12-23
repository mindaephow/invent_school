# 프로보 테크닉 전용 사본 — test_part_change_lock.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# part_change.judge 의 ✓ 해제 기준 검사 — 뒤 번호 poseAt 만 바뀐 step 은 locked 에 안 들어가고, p 가 바뀐 step 은 들어간다.
#   python test_part_change_lock_technic.py
import os, sys, copy
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import part_change_technic as pc

def step(p, later): return {"parts": [{"n": "부품", "p": p, "r": [0, 0, 0], "poseAt": {"2": {"p": later, "r": [0, 0, 0]}}}]}
old = [step([0, 0, 0], [5, 5, 5]), step([1, 1, 1], [9, 9, 9])]
new = copy.deepcopy(old)
new[0]["parts"][0]["poseAt"]["2"]["p"] = [6, 6, 6]   # 1번: 뒤 번호(2번) 자리만 바뀜 → 1번 화면은 그대로
new[1]["parts"][0]["p"] = [3, 3, 3]                  # 2번: 자기 위치가 바뀜
r = pc.judge(old, new, [1, 2], {}, 0, 0, {})
ok = r["locked"] == [2]
print("locked =", r["locked"], "✅" if ok else "❌ (기대 [2])")
same = pc.judge(old, new, [], {}, 0, 2, {2: ["겹침"]}, (2, {2: ["겹침"]}, 1, "x"), "x")["problems"]   # 옛 값 빌드에도 있던 겹침·위반 → 막지 않음
more = pc.judge(old, new, [], {}, 0, 3, {2: ["겹침"]}, (2, {}))["problems"]               # 새로 늘면 막음
ok2 = not same and any("겹침 3" in p for p in more) and any(p.startswith("2번") for p in more)
print("겹침 비교", "✅" if ok2 else "❌", same, more)
sys.exit(0 if ok and ok2 else 1)
