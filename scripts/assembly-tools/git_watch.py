"""작업 중 30분에 한 번 GitHub 새 커밋을 본다(UserPromptSubmit 훅, 사용자 지시 2026-12-27). setup_new_pc.py 가 연결한다.
새 커밋이 없으면 조용하다. 내 고친 것·안 올린 커밋이 없으면 fast-forward 로 받고, 있으면 받지 않고 겹치는 파일만 알린다.
"""
import os, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
STAMP = os.path.join(ROOT, ".claude", "git_watch_stamp")
SEEN = os.path.join(ROOT, ".claude", "rules_seen")   # 이 PC 가 바뀐 규칙을 마지막으로 보여 준 커밋
RULES = ("CLAUDE.md", ":(glob)scripts/assembly-tools/*/규칙/*.md", "scripts/assembly-tools/업로드_인수인계.md")
EVERY = 30 * 60


def git(*a):
    r = subprocess.run(["git", "-c", "core.quotepath=false", *a], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=20, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    return r.returncode, r.stdout.strip()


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
        main()
    except Exception:   # 점검 때문에 사용자의 말이 막히면 안 된다
        pass
