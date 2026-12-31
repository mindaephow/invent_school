"""작업 중 30분에 한 번 GitHub 새 커밋을 본다(UserPromptSubmit 훅, 사용자 지시 2026-12-27). setup_new_pc.py 가 연결한다.
새 커밋이 없으면 조용하다. 내 고친 것·안 올린 커밋이 없으면 fast-forward 로 받고, 있으면 받지 않고 겹치는 파일만 알린다.
"""
import difflib, html, os, re, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
STAMP = os.path.join(ROOT, ".claude", "git_watch_stamp")
SEEN = os.path.join(ROOT, ".claude", "rules_seen")   # 이 PC 가 바뀐 규칙을 마지막으로 보여 준 커밋
RULES = ("CLAUDE.md", ":(glob)scripts/assembly-tools/*/규칙/*.md", "scripts/assembly-tools/업로드_인수인계.md")
EVERY = 30 * 60


def git(*a):
    r = subprocess.run(["git", "-c", "core.quotepath=false", *a], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=20, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    return r.returncode, r.stdout.strip()


PAGE = os.path.join(ROOT, "바뀐규칙.html")   # 전·후 비교(git 에 안 올림, 사용자 2026-12-31 "비교해서 별도로 보여줘")


def compare(old, new, files):
    """바뀐 문장만 이전(빨강) | 지금(초록) 두 칸으로 PAGE 에 쓴다. 문단이 길어 줄이 아니라 문장 단위로 비교한다."""
    cut = lambda t: [x.strip() for x in re.split(r"(?<=\. )|\n", t) if x.strip()]
    body = []
    for f in files:
        a, b = (cut(git("show", f"{c}:{f}")[1]) for c in (old, new))
        rows = [f"<tr><td class=a>{html.escape(chr(10).join(a[i:j]))}</td><td class=b>{html.escape(chr(10).join(b[k:l]))}</td></tr>"
                for tag, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if tag != "equal"]
        if rows:
            body.append(f"<h2>{html.escape(f)}</h2><table><tr><th>이전</th><th>지금</th></tr>{''.join(rows)}</table>")
    open(PAGE, "w", encoding="utf-8").write(
        '<!DOCTYPE html><meta charset="utf-8"><title>바뀐 규칙</title><style>body{font:14px/1.6 sans-serif;margin:16px}'
        'table{width:100%;table-layout:fixed;border-collapse:collapse}td,th{border:1px solid #ccc;padding:8px;vertical-align:top;white-space:pre-wrap;word-break:keep-all;overflow-wrap:anywhere}'
        '.a{background:#fdecec}.b{background:#e9f7ec}</style>'
        f"<h1>바뀐 규칙 ({time.strftime('%Y-%m-%d %H:%M')}, {old[:8]} → {new[:8]})</h1>" + "".join(body))


def rules_changed():
    """지난번 뒤에 바뀐 규칙 문서와 더해진 문장을 보여 준다(새 세션 = session_start, 작업 중 = 이 훅). 사용자 지시 2026-12-28."""
    head = git("rev-parse", "HEAD")[1]
    old = open(SEEN).read().strip() if os.path.exists(SEEN) else ""
    if old == head:
        return
    os.makedirs(os.path.dirname(SEEN), exist_ok=True)
    open(SEEN, "w").write(head)
    if not old:
        return
    files = [f for f in git("diff", "--name-only", old, head, "--", *RULES)[1].split("\n") if f]
    if not files:
        return
    add = [l[1:].strip()[:300] for l in git("diff", "--unified=0", old, head, "--", *RULES)[1].split("\n") if l.startswith("+") and not l.startswith("+++") and l[1:].strip()]
    print("★ [바뀐 규칙] 지난 확인 뒤 규칙 %d개 파일이 바뀌었다. 지금 읽고 바로 적용한다(도는 작업자에게도 알린다). 사용자에게 무엇이 바뀌었는지 한 줄로 알린다." % len(files))
    print("  파일: " + ", ".join(files))
    compare(old, head, files)
    print(f"  전·후 비교 화면: {PAGE} — SendUserFile(display render)로 사용자에게 보여 준다.")
    for l in add[:25]:
        print("  + " + l)
    if len(add) > 25:
        print("  … 더해진 줄 %d개 — git diff %s %s -- <파일> 로 마저 본다" % (len(add) - 25, old[:8], head[:8]))


def main():
    rules_changed()   # 손으로 합친 것도 바로 잡는다
    if os.path.exists(STAMP) and time.time() - os.path.getmtime(STAMP) < EVERY:
        return
    os.makedirs(os.path.dirname(STAMP), exist_ok=True)
    open(STAMP, "w").close()
    remotes = git("remote")[1].split()
    remote = next((r for r in ("newrepo", "origin") if r in remotes), None)
    branch = git("rev-parse", "--abbrev-ref", "HEAD")[1]
    if not remote or git("fetch", "-q", remote)[0]:
        return
    up = f"{remote}/{branch}"
    rc, counts = git("rev-list", "--left-right", "--count", f"HEAD...{up}")
    if rc:
        return
    ahead, behind = (int(x) for x in counts.split())
    if not behind:
        return
    log = git("log", "--format=  %h %s", "-5", f"HEAD..{up}")[1]
    dirty = git("diff", "--name-only", "HEAD")[1].split("\n")
    theirs = git("diff", "--name-only", f"HEAD...{up}")[1].split("\n")
    if not ahead and not any(dirty) and not git("merge", "--ff-only", up)[0]:
        print(f"[git 점검] 다른 PC 의 새 커밋 {behind}개를 받았다. 사용자에게 한 줄로 알린다.\n{log}")
        rules_changed()
        return
    both = sorted(set(dirty) & set(theirs) - {""})
    print(f"[git 점검] 원격에 새 커밋 {behind}개가 있는데 자동으로 받지 않았다(이 PC 에 고친 파일이나 안 올린 커밋이 있음). "
          f"사용자에게 한 줄로 알리고 합칠 때를 정한다.\n{log}\n  겹치는 파일: {', '.join(both) or '없음'}")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        if sys.argv[1:2] == ["--비교"]:   # python git_watch.py --비교 <이전 커밋> [지금 커밋]
            old, new = sys.argv[2], (sys.argv[3:4] or ["HEAD"])[0]
            compare(old, git("rev-parse", new)[1], [f for f in git("diff", "--name-only", old, new, "--", *RULES)[1].split("\n") if f])
            print(PAGE)
        else:
            main()
    except Exception:   # 점검 때문에 사용자의 말이 막히면 안 된다
        pass
