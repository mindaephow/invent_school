# 스카이 로보 전용 규칙 점검(큐보 rulecheck.py 는 격자·읽기 표·사용자 ✓ 를 보지만 스카이는 아직 그 단계가 없다). 사용: python rulecheck_sky.py <이름>
# 번호(단계)마다 check_local.js 의 겹침·정밀 문제가 있으면 ❌. 스카이 전용 검사가 늘면 여기에 더한다. finish_guard.py 가 "합계: ❌ N번" 줄을 읽는다.
import sys, subprocess, asmpath, json
sys.stdout.reconfigure(encoding="utf-8")
name = sys.argv[1]
p = subprocess.run(["node", "check_local_sky.js", asmpath.resolve(name + "_asm.json")], capture_output=True, text=True, encoding="utf-8")
bad = [l.strip() for l in p.stdout.splitlines() if l.startswith("겹침") or l.strip().startswith("겹침 ") or ("문제:" in l and not l.strip().endswith(": 0")) or ("몸통 겹침:" in l and not l.strip().endswith(": 0"))]
for l in bad: print("❌", l)
steps = len(json.load(open(asmpath.resolve(name + "_asm.json"), encoding="utf-8")).get("steps", []))
print("합계: ❌ %d번 / ⚠ 0번 / ✅ %d번" % (len(bad), max(steps - len(bad), 0)))
