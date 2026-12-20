# 스카이 로보 전용 최소 빌드 — build_eq.py 의 큰 검문(격자·읽기 표·사용자 ✓)은 아직 없다. 하는 일: 부품 연결점 갱신 → 조립 스크립트 → check_local.js(겹침·정밀) → 0건이면 --write 로 emit.
#   python build_sky.py <이름> [--write]   (쓰는 것은 --write 뿐)
import asmpath, os, subprocess, sys
name = sys.argv[1]; write = "--write" in sys.argv
os.chdir(os.path.dirname(os.path.abspath(__file__)))
env = dict(os.environ, PYTHONIOENCODING="utf-8")
def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env=env); out = (p.stdout or "") + (p.stderr or "")
    print(out.rstrip()); return p.returncode, out
run([sys.executable, "partlib.py", "--빌드"])
rc, _ = run([sys.executable, asmpath.ap(name, ".py")]); rc and sys.exit("스크립트 실행 실패")
rc, out = run(["node", "check_local_sky.js", asmpath.resolve(name + "_asm.json")])
bad = [l for l in out.splitlines() if l.startswith("겹침") or l.strip().startswith("겹침 ") or ("문제:" in l and not l.strip().endswith(": 0")) or ("몸통 겹침:" in l and not l.strip().endswith(": 0"))]
if rc or bad: sys.exit("❌ 문제 있음: " + " | ".join(bad[:3]))
# 화면 "부품정리·창고정리" 표시(큐보 A2a·A3a): 모든 번호에 ▣ 사용 부품이 있고 합계 = 스크립트 LIST 이면 부품정리, 모든 번호에 slot·창고가 바뀌는 번호마다 history 가 있으면 창고정리가 "1차 완료".
import collections, json, re
_ef = asmpath.resolve(name + "_entry.js"); _es = re.sub(r"      prepDone: .*\n", "", open(_ef, encoding="utf-8").read())
_st = json.load(open(asmpath.resolve(name + "_asm.json"), encoding="utf-8"))["steps"]
_lst = collections.Counter({m.group(1).strip(): int(m.group(2)) for m in re.finditer(r"([^,]+?) (\d+)(?:,|$)", re.search(r"# LIST: (.*?)  \(", open(asmpath.ap(name, ".py"), encoding="utf-8").read()).group(1))})
_tot = collections.Counter(); _all = True
for s in _st:
    m = re.search(r"▣ 사용 부품:\s*(.*)", s.get("note") or "")
    if not m: _all = False; continue
    for it in m.group(1).split(","):
        mm = re.match(r"\s*(.+?)\s+(\d+)\s*$", it)
        if mm: _tot[mm.group(1)] += int(mm.group(2))
_pok = _all and _tot == _lst
_sok = all(s.get("slot") is not None for s in _st) and all(i == 0 or s.get("slot") == _st[i - 1].get("slot") or s.get("history") for i, s in enumerate(_st))
if not _pok: print("   부품정리: 미완 — ▣ 사용 부품이 없는 번호가 있거나 합계가 LIST 와 다름", dict(_tot - _lst), dict(_lst - _tot))
if not _sok: print("   창고정리: 미완 — slot 이 없는 번호나 history 가 없는 번호가 있음")
open(_ef, "w", encoding="utf-8").write(_es.replace("      steps: [", "      prepDone: %s,\n      steps: [" % json.dumps({"parts": _pok, "slots": _sok}), 1))
print("부품정리 %s · 창고정리 %s (화면 표시)" % ("완료" if _pok else "미완", "완료" if _sok else "미완"))
# 규칙 위반 화면 표시: 번호별 위반을 모아 항목 파일에 def.violations 로 넣는다 — 하단 칩이 이 값으로 색·개수를 낸다(build_eq.py 와 같은 방식). 저장은 막지 않는다.
try:
    import violations_sky as _vi
    _vd = _vi.collect(name); _n_, _ts_, _ = _vi.write_entry(name, _vd)
    print("규칙 위반 표시: %d번 (%s)" % (_n_, ", ".join(_ts_) or "없음"))
    for _k in sorted(_vd, key=int):
        for _v in _vd[_k]:
            if _v["type"] not in ("hand",): print("   %s번 %s 부품 %d개 — %s" % (_k, _v["type"], len(_v["keys"]), _v["msg"]))
except Exception as _e_:
    print("규칙 위반 표시를 만들지 못함:", str(_e_)[:120])
if write:
    rc, _ = run([sys.executable, "emit.py", asmpath.resolve(name + "_entry.js"), "sky-1-" + name]); sys.exit(rc)
print("검사만 끝(저장은 --write)")
