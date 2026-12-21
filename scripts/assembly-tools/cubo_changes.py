# 큐보에서 바뀐 것 자동 감지 (사용자 지시 2026-12-21: 큐보 규칙의 상태를 모니터링해 바뀐 부분만 가져와 확인하고 필요하면 적용).
#   브랜드마다 <브랜드 폴더>/큐보확인.json 에 "마지막으로 확인한 커밋"을 두고, 그 뒤로 큐보 규칙 문서·공용 도구에서 바뀐 것(커밋 안 한 것 포함)만 보여 준다.
#   python cubo_changes.py <조립도 이름>            바뀐 것 보기 (number_start·supervise brief 가 자동으로 보여 준다)
#   python cubo_changes.py <조립도 이름> --확인함     확인(필요하면 적용)한 뒤 기준을 지금으로 올린다. 적용한 것은 브랜드간_수정기록.md 에 남긴다.
#   python cubo_changes.py --시험                    자체 검사
import hashlib, json, os, subprocess, sys, datetime
import brands, eqlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
T = "scripts/assembly-tools/"


def state_path(name):
    """조립도 이름 → 그 브랜드의 확인 기준 파일(큐보 = None)."""
    k = brands.brand_of(name)
    d = brands.folder(k) if k else (os.path.join(HERE, "EQ") if name[:3] in eqlib.EQ else None)
    return os.path.join(d, "큐보확인.json") if d else None


def watched(p):
    """저장소 기준 경로가 큐보 규칙 문서·공용 도구·엔진인가(조립도 데이터·브랜드 전용 사본·기록은 제외)."""
    if p.startswith("public/"):
        return p.startswith("public/design") and p.endswith((".js", ".html")) and p != "public/design-assemblies.js"
    if not p.startswith(T): return False
    r = p[len(T):]
    if r.startswith("큐보/규칙/"): return r.endswith(".md")
    stem = r.rsplit(".", 1)[0]
    return "/" not in r and r.endswith((".py", ".js")) and not r.startswith(("refs_make", "skylib", "eqlib")) and not stem.endswith(("_sky", "_eq"))


def git(*a):
    r = subprocess.run(["git", "-c", "core.quotepath=false"] + list(a), cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode: raise RuntimeError(r.stderr.strip()[:200])
    return r.stdout


def sig(p):
    f = os.path.join(ROOT, p)
    return hashlib.sha1(open(f, "rb").read().replace(b"\r\n", b"\n")).hexdigest() if os.path.exists(f) else ""


def changed(base):
    out = git("diff", "--name-only", "--no-renames", base, "--", "public", T) + git("ls-files", "--others", "--exclude-standard", "--", "public", T)
    return sorted({p for p in out.splitlines() if watched(p)})


def base_of(st):
    """기준 커밋. 이 PC 에 없으면(안 올린 커밋을 기준으로 적은 경우) 확인한 날짜 전 마지막 커밋."""
    try: git("cat-file", "-e", st["commit"] + "^{commit}"); return st["commit"]
    except RuntimeError: return git("rev-list", "-1", "--before=" + st["date"], "HEAD").strip()


def report(name, path=None, limit=6):
    """지시문·번호 시작에 넣을 글. 바뀐 것이 없으면 ''."""
    path = path or state_path(name)
    if not path: return ""
    mark_cmd = "python cubo_changes.py %s --확인함" % name
    if not os.path.exists(path): return "⚠ 큐보 변경 확인 기준이 없습니다 — 지금을 기준으로 잡으려면: " + mark_cmd
    st = json.load(open(path, encoding="utf-8"))
    base = base_of(st)
    files = [p for p in changed(base) if st.get("seen", {}).get(p) != sig(p)]   # seen = 확인 때 커밋 안 돼 있던 파일의 내용
    if not files: return ""
    L = ["═══ 큐보에서 바뀐 것 %d개 — 확인하고 필요하면 이 브랜드에 적용하세요 (막지 않음, %s 확인 뒤) ═══" % (len(files), st["date"][:10])]
    for p in [p for p in files if p.endswith(".md")]:
        d = git("diff", "-U0", base, "--", p).splitlines()
        new = [l[1:].strip() for l in d if l.startswith("+") and not l.startswith("+++") and l[1:].strip()]
        if not d: new = [l.strip() for l in open(os.path.join(ROOT, p), encoding="utf-8").read().splitlines() if l.strip()]   # 새 파일
        L.append("  ▣ " + p[len(T):])
        L += ["      + " + l[:160] + (" …" if len(l) > 160 else "") for l in new[:limit]]
        if len(new) > limit: L.append("      … 바뀐 줄 %d개 더" % (len(new) - limit))
    code = [p[len(T):] if p.startswith(T) else p for p in files if not p.endswith(".md")]
    if code: L.append("  ▣ 공용 도구·엔진: " + ", ".join(code))
    L.append("  전체 보기(저장소 루트): git diff %s -- <파일>" % base[:8])
    L.append("  확인(필요하면 적용)했으면: %s · 적용한 것은 브랜드간_수정기록.md 에 한 줄" % mark_cmd)
    return "\n".join(L)


def mark(name, path=None):
    path = path or state_path(name)
    if not path: return "큐보 조립도는 확인 기준이 없습니다"
    head = git("rev-parse", "HEAD").strip()
    seen = {p: sig(p) for p in changed(head)}
    st = {"commit": head, "date": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "seen": seen}
    json.dump(st, open(path, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    return "OK  확인 기준을 올렸습니다: %s (커밋 %s, 커밋 전 파일 %d개)" % (os.path.relpath(path, HERE), head[:8], len(seen))


def selftest():
    import tempfile
    want = {"zz_t": None, "eqc_t": "EQ", "ace_t": "로보트론", "jun_t": "로보트론", "prc_t": "프로보", "pri_t": "프로보", "prt_t": "프로보테크닉", "met_t": "메타", "sky_t": "스카이로보"}
    got = {n: (os.path.basename(os.path.dirname(state_path(n))) if state_path(n) else None) for n in want}
    assert got == want, got
    yes = [T + "check_local.js", T + "큐보/규칙/감독.md", "public/design.html"]
    no = [T + "asmlib_sky.py", T + "build_eq.py", T + "큐보/규칙/감독기록.jsonl", T + "큐보/조립도/1권/x/x.py", "public/design-assemblies.js", T + "인수인계.md"]
    assert all(map(watched, yes)) and not any(map(watched, no))
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "s.json")
        mark("sky_t", f)
        assert report("sky_t", f) == "", "확인 직후에는 아무것도 안 보여야 한다"
    print("OK  브랜드 고르기·감시 파일 판정·확인 직후 빈 출력")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if a == ["--시험"]: selftest()
    elif not a or a[0].startswith("--"): sys.exit("쓰는 법: python cubo_changes.py <조립도 이름> [--확인함]")
    elif "--확인함" in a: print(mark(a[0]))
    else: print(report(a[0]) or "바뀐 것 없음")
