"""작업 중 30분에 한 번 GitHub 새 커밋을 본다(UserPromptSubmit 훅, 사용자 지시 2026-12-27). setup_new_pc.py 가 연결한다.
새 커밋이 없으면 조용하다. 내 고친 것·안 올린 커밋이 없으면 fast-forward 로 받고, 있으면 받지 않고 겹치는 파일만 알린다.
"""
import os, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
STAMP = os.path.join(ROOT, ".claude", "git_watch_stamp")
EVERY = 30 * 60


def git(*a):
    r = subprocess.run(["git", "-c", "core.quotepath=false", *a], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=20, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    return r.returncode, r.stdout.strip()


def main():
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
        return
    both = sorted(set(dirty) & set(theirs) - {""})
    print(f"[git 점검] 원격에 새 커밋 {behind}개가 있는데 자동으로 받지 않았다(이 PC 에 고친 파일이나 안 올린 커밋이 있음). "
          f"사용자에게 한 줄로 알리고 합칠 때를 정한다.\n{log}\n  겹치는 파일: {', '.join(both) or '없음'}")


try:
    sys.stdout.reconfigure(encoding="utf-8")
    main()
except Exception:   # 점검 때문에 사용자의 말이 막히면 안 된다
    pass
