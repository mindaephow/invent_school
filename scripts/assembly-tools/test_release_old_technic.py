# 프로보 테크닉 전용 사본 — test_release_old.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# release_old 작은 검사: 임시 폴더에 가짜 refs·index·evidence 를 만들어 원본이 남고 파생이 옮겨지는지(DB 제외)
import os, json, tempfile, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import release_old_technic as release_old
d = tempfile.mkdtemp(); R = os.path.join(d, "refs"); os.makedirs(os.path.join(R, "fits"))
ix = []
for k in (0, 1, 2, 3, 99):
    ix.append({"step": k, "idx": 0, "file": "%02d.jpg" % k, "note": ""})
    if k in (2, 3): ix += [{"step": k, "idx": i, "file": "%02d_%d.jpg" % (k, i), "note": ""} for i in (1, 2)]
    if k == 1: ix.append({"step": 1, "idx": 1, "file": "01_1.jpg", "note": ""})
for e in ix: open(os.path.join(R, e["file"]), "w").write("x")
for f in ("fits/01_P.json", "fits/02_P.json", "fits/03_P.json", "02_axes.json", "03_axes.json", "01_axes.json"): open(os.path.join(R, f), "w").write("{}")
json.dump(ix, open(os.path.join(R, "index.json"), "w"))
ev = os.path.join(d, "ev.json"); json.dump({"1": {}, "2": {}, "3": {}}, open(ev, "w"))
p = release_old.plan(R, ev, 1); assert (p["evidence"], len(p["fits"]), len(p["axes"]), len(p["imgs"])) == ([2, 3], 2, 2, 4), p
release_old.apply(R, ev, 1, "T")
ex = lambda f: os.path.exists(os.path.join(R, f))
assert all(ex(f) for f in ("00.jpg", "01.jpg", "02.jpg", "03.jpg", "99.jpg", "01_1.jpg", "fits/01_P.json", "01_axes.json"))
assert not any(ex(f) for f in ("02_1.jpg", "03_2.jpg", "fits/02_P.json", "03_axes.json"))
assert all(os.path.exists(os.path.join(R, "_old", "T", f)) for f in ("02_1.jpg", "03_2.jpg", "fits/02_P.json", "03_axes.json"))
assert sorted(json.load(open(ev))) == ["1"] and os.path.exists(os.path.join(R, "_release_backup", "T_evidence.json"))
assert [(e["step"], e["idx"]) for e in json.load(open(os.path.join(R, "index.json")))] == [(0,0),(1,0),(1,1),(2,0),(3,0),(99,0)]
print("OK")
