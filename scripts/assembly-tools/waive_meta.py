# 관리자 예외승인(사용자 지시 2027-01-02) — 메타 전용. 규칙은 메타/규칙/감독.md 한 곳.
#   python waive_meta.py add <조립도> <번호> <종류> "<관리자가 말한 사유>"   지금 항목 파일(def.violations)에 있는 그 위반만 등록한다 → 그다음 빌드 --write
#   python waive_meta.py note <조립도> <번호> "<책과 다른 점>" "<관리자가 말한 사유>"   위반 검사에 없는 차이(책과 수량이 다름 등)를 그 번호에 적는다
#   python waive_meta.py test
import sys, os, json, re, time
import asmpath

def path(name):
    return os.path.join(os.path.dirname(asmpath.resolve(name + "_asm.json")), name + "_waive.json")

def mark(items, out):
    """승인 목록과 번호·종류·설명·부품 수가 모두 같은 위반에 waived 를 붙인다(지우지 않는다). 하나라도 달라지면 다시 위반."""
    for w in items:
        if w.get("note"):   # 검사가 잡는 위반이 아니라 관리자가 적으라고 한 차이 — 승인된 표시로만 더한다
            out.setdefault(str(w["step"]), []).append({"type": "note", "msg": w["msg"], "keys": [], "waived": "%s · %s %s" % (w["reason"], w["by"], w["date"])})
            continue
        for v in out.get(str(w["step"]), []):
            if (v["type"], v["msg"], len(v["keys"])) == (w["type"], w["msg"], w["n"]):
                v["waived"] = "%s · %s %s" % (w["reason"], w["by"], w["date"])
    return out

def apply(name, out):
    p = path(name)
    return mark(json.load(open(p, encoding="utf-8")), out) if os.path.exists(p) else out

def add(name, step, type_, reason):
    s = open(asmpath.resolve(name + "_entry.js"), encoding="utf-8").read()
    m = re.search(r"      violations: (.*),\n", s)
    found = [v for v in (json.loads(m.group(1)).get(str(step), []) if m else []) if v["type"] == type_]
    if not found: sys.exit("%s %s번에 '%s' 위반이 없어요." % (name, step, type_))
    items = json.load(open(path(name), encoding="utf-8")) if os.path.exists(path(name)) else []
    items = [w for w in items if not (str(w["step"]) == str(step) and w["type"] == type_)]
    items += [{"step": int(step), "type": type_, "msg": v["msg"], "n": len(v["keys"]), "reason": reason, "by": "관리자", "date": time.strftime("%Y-%m-%d")} for v in found]
    json.dump(items, open(path(name), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("예외 등록 %d건: %s" % (len(found), path(name)))

def note(name, step, msg, reason):
    items = json.load(open(path(name), encoding="utf-8")) if os.path.exists(path(name)) else []
    items = [w for w in items if not (w.get("note") and str(w["step"]) == str(step))]
    items += [{"step": int(step), "note": True, "msg": msg, "reason": reason, "by": "관리자", "date": time.strftime("%Y-%m-%d")}]
    json.dump(items, open(path(name), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("예외 기록: %s" % path(name))

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["test"]:
        o = {"1": [{"type": "gap", "msg": "a", "keys": ["x"]}, {"type": "gap", "msg": "b", "keys": ["x"]}]}
        mark([{"step": 1, "type": "gap", "msg": "a", "n": 1, "reason": "r", "by": "관리자", "date": "d"}], o)
        assert "waived" in o["1"][0] and "waived" not in o["1"][1]; o2 = mark([{"step": 13, "note": True, "msg": "m", "reason": "r", "by": "관리자", "date": "d"}], {}); assert o2["13"][0]["waived"]; print("ok")
    elif len(sys.argv) == 6 and sys.argv[1] == "add": add(*sys.argv[2:])
    elif len(sys.argv) == 6 and sys.argv[1] == "note": note(*sys.argv[2:])
    else: sys.exit('python waive_meta.py add <조립도> <번호> <종류> "<사유>" | test')
