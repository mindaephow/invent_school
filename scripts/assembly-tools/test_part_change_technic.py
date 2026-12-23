# 프로보 테크닉 전용 사본 — test_part_change.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# part_change_technic.py 의 판정 검사(DB·파일 없이): python test_part_change_technic.py
import part_change_technic as pc


def step(x):
    return {"note": "", "parts": [{"n": "서보모터", "p": [0, 20, 0], "r": [0, 0, 0]}, {"n": "8볼트", "p": [x, 20, 0], "r": [0, 0, 0]}]}


old, new = [step(10), step(10)], [step(10), step(12)]
assert pc.changed({"a": "1", "b": "2", "c": "3"}, {"a": "1", "b": "9", "d": "4"}) == ["b", "c"]
d = pc.diff_steps(old, new)
assert list(d) == [2] and d[2][0] == ["8볼트"] and abs(d[2][1] - 2) < 0.01, d
assert pc.judge(old, new, set(), {}, 0, 0, {})["apply"]
r = pc.judge(old, new, {2}, {}, 0, 0, {})
assert r["apply"] and r["locked"] == [2]
assert not pc.gate(r, [])            # 차이가 전부 부품 탓 → ✓ 해제 후 저장
assert pc.gate(r, None) and pc.gate(r, [2])   # 옛 값이 없거나 저장 안 한 작업이 섞이면 풀지 않는다
assert pc.judge(old, new, {1}, {}, 0, 0, {})["locked"] == []   # 안 바뀌는 번호의 ✓ 는 안 푼다
assert not pc.gate(pc.judge(old, new, set(), {}, 0, 0, {}), None)
for bad in (dict(code=1, overlap=0, viol={}), dict(code=0, overlap=1, viol={}), dict(code=0, overlap=0, viol={2: ["overlap"]})):
    assert not pc.judge(old, new, set(), {}, **bad)["apply"], bad
assert not pc.judge(old, old, set(), {}, 0, 0, {})["apply"]   # 달라진 게 없으면 저장할 것도 없다
print("OK")
