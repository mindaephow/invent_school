# 스카이 로보 전용 사본 — replay_log.py 에서 갈라냈다(2026-12-20). 원본(큐보) 수정은 자동으로 들어오지 않는다.
# 분류 ① 결합 방식과 무관한 도구(이름·경로만 바꿈). 함께 쓰는 asmlib_sky·stepchecks_sky·violations_sky 의 결합 규칙은 따로다.
# "이 번호만 재생"을 본 기록 — 승인(supervise.py approve)이 이 기록이 없으면 막는다.
#   python replay_log_sky.py save  <이름> <번호> <json 파일>   replay_snippet_sky.js 가 돌려준 JSON 을 refs/<이름>/replay/NN.json 에 시각·그 번호 조립 해시와 함께 저장
#   python replay_log_sky.py check <이름> <번호>               기록이 있고 그 번호 조립(<이름>_asm.json)이 기록 뒤로 안 바뀌었으면 0, 아니면 1(사유 출력)
# 해시로 비교하므로 다른 PC 에서 git 으로 받아도(파일 수정시각이 바뀌어도) 같다. 해시가 없는 옛 기록은 수정시각으로 비교한다.
import json, os, sys, time, hashlib
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

def paths(name, n):
    import asmpath
    return os.path.join(HERE, "refs", name, "replay", "%02d.json" % int(n)), asmpath.resolve(name + "_asm.json")

def step_hash(asm, n):
    steps = json.load(open(asm, encoding="utf-8"))["steps"]
    return hashlib.sha1(json.dumps(steps[int(n) - 1], sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:16]

def save(name, n, src):
    d = json.load(open(src, encoding="utf-8"))
    if d.get("error"): sys.exit("❌ 재생 결과에 오류가 있어 저장하지 않는다: " + str(d["error"]))
    if int(d.get("step", -1)) != int(n): sys.exit("❌ 결과의 번호(%s)가 %s 가 아니다" % (d.get("step"), n))
    rp, asm = paths(name, n)
    d["savedAt"] = time.strftime("%Y-%m-%d %H:%M:%S"); d["stepHash"] = step_hash(asm, n)
    os.makedirs(os.path.dirname(rp), exist_ok=True)
    json.dump(d, open(rp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("저장:", os.path.relpath(rp, HERE), "| 움직인 부품 %s · 떠서 시작 %s · 끝까지 박힘 %s · %sms" % (d.get("moverCount"), d.get("startFloating"), d.get("finalSeated"), d.get("durationMs")))
    if not d.get("moverCount"): print("⚠ 움직인 부품이 0 — 재생이 안 됐거나 이 번호는 결합이 없다. 승인 전에 화면으로 확인한다")
    if not d.get("startFloating") or not d.get("finalSeated"): print("⚠ startFloating·finalSeated 중 false 가 있다 — 책과 다르면 승인하지 않는다")

def check(name, n):
    """(코드, 사유) — 0 이면 통과"""
    rp, asm = paths(name, n)
    if not os.path.exists(rp): return 1, "재생 기록 없음(%s)" % os.path.relpath(rp, HERE)
    d = json.load(open(rp, encoding="utf-8"))
    if d.get("stepHash"):
        if d["stepHash"] != step_hash(asm, n): return 1, "재생 기록 뒤로 %s번 조립이 바뀌었다 — 다시 재생해 저장한다" % n
    elif os.path.getmtime(rp) < os.path.getmtime(asm): return 1, "재생 기록이 조립 파일보다 오래됐다 — 다시 재생해 저장한다"
    return 0, "재생 기록 %s 확인" % d.get("savedAt", "")

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 4 and a[0] == "save": save(a[1], a[2], a[3])
    elif len(a) == 3 and a[0] == "check":
        c, why = check(a[1], a[2]); print(("✓ " if c == 0 else "❌ ") + why); sys.exit(c)
    else: sys.exit(open(__file__, encoding="utf-8").read().split("\nimport")[0])
