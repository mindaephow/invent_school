# 프로젝트 전체(큐보 조립도·로봇이론·부품·설계 화면 …)의 "마지막 작업"을 작업 이름별 블록으로 인수인계.md 에 쓴다(같은 작업 이름은 덮어쓰고, 다른 작업의 블록은 그대로 둔다. 이력은 git).
#   여러 PC·여러 세션이 서로 다른 작업을 동시에 하므로 한 블록만 두면 남의 기록이 지워진다(2026-12-06).
#   (끝낼 때) python handoff.py <작업 이름> --아이디 <작업한 계정> --어디까지 "15번 완료, 16번 시작" --다음 "USED 4건 고친 뒤 number_start hammerbattle 16"
#   (시작할 때) python handoff.py <작업 이름> --시작     → 계정 없이 된다. --아이디 <내 계정> 을 주고 그 작업 블록이 이미 있으면 "- 이어받음: 날짜 · PC · 아이디" 한 줄을 적는다(마지막 작업 줄은 그대로)
# <작업 이름> = 조립도 이름(balance) 또는 규칙 정리 같은 작업 이름. PC 이름·날짜·현재 커밋은 자동. 작업을 끝내거나 멈추기 전에 돌린다(큐보 부품결합규칙.md I4). 푸시는 사용자가 "업로드"라고 할 때만 한다.
import sys, os, socket, subprocess, datetime
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(HERE, "인수인계.md")
HEADER = [
    "# 인수인계 (프로젝트 전체 · 작업별 블록)", "",
    "큐보 조립도·로봇이론·부품·설계 화면 등 **모든 작업**의 마지막 상태를 작업 이름별 블록(`## 작업 이름`)으로 적는다 — 어느 PC·아이디가 언제 어디까지 했고 다음에 뭘 하는지. 여러 PC에서 동시에 작업하니 다른 작업의 블록은 건드리지 않는다. `handoff.py` 가 같은 작업 이름 블록만 덮어쓴다(이력은 git). 조립도별 진행 내용은 `큐보/조립도/<권>권/<이름>/진행기록.md`. 쓰는 법은 `큐보/규칙/큐보 부품결합규칙.md` I4.", ""]


def own(tool, name):
    """브랜드 전용 사본(release_start_meta.py …)이 있으면 그것, 없으면 공용(큐보) 도구."""
    import brands
    p = os.path.join(HERE, "%s_%s.py" % (tool[:-3], brands.brand_of(name)))
    return p if os.path.exists(p) else os.path.join(HERE, tool)


def arg(k):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None


def blocks():
    """[(작업 이름, [줄…]), …] — 파일 순서(위가 최근)."""
    out = []
    if os.path.exists(FILE):
        for l in open(FILE, encoding="utf-8").read().splitlines():
            if l.startswith("## "):
                out.append((l[3:].strip(), []))
            elif l.startswith("- ") and out:
                out[-1][1].append(l)
    return out


def save(bl):
    lines = list(HEADER)
    for name, ls in bl:
        lines += ["## " + name] + ls + [""]
    NL = chr(10)
    open(FILE, "w", encoding="utf-8", newline=NL).write(NL.join(lines).rstrip(NL) + NL)


def start():
    # 아이디 없이 시작해도 된다(사용자 지시 2026-12-14) — 이어받음 줄은 --아이디 가 있고 그 작업 블록이 이미 있을 때만 적는다. 아이디는 업로드·끝 기록 때 남긴다.
    name = sys.argv[1]
    uid = arg("--아이디")
    if not uid:
        print("계정(아이디) 없이 시작 — 이어받음 줄은 적지 않는다(아이디는 업로드·끝 기록 때 --아이디 로 남긴다)")
        return
    bl = blocks()
    k = next((i for i, (n, _) in enumerate(bl) if n == name), None)
    if k is None:
        print("'%s' 블록이 아직 없다(새 조립도) — 이어받음 줄은 적지 않는다(끝 기록 때 블록이 생긴다)" % name)
        return
    line = "- 이어받음: %s · PC %s · 아이디 %s" % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), socket.gethostname(), uid)
    ls = [l for l in bl[k][1] if not l.startswith("- 이어받음:")] + [line]
    bl[k] = (name, ls)
    save(bl)
    print("OK  %s" % line)


def main():
    if "--시작" in sys.argv and len(sys.argv) > 2 and not sys.argv[1].startswith("--"):
        start()
        # 시작하면 작업 중인 조립도로 켠다 — 안 켜면 끝까지 가 지킴이(finish_guard)·범위 훅이 이 조립도를 몰라 중간에 멈춰 보고하게 된다(꼬마기사 2026-11-14)
        subprocess.run([sys.executable, os.path.join(HERE, "set_active.py"), sys.argv[1]])
        if arg("--끝"): subprocess.run([sys.executable, os.path.join(HERE, "finish_guard.py"), "until", arg("--끝")])   # "N번까지" 지시면 --끝 N (finish_guard 가 N번까지 안 가면 멈추지 못하게 한다)
        # 규칙 00-1: 작업을 시작할 때 📷·❄·✓ 를 백업하고 모두 푼다(사용자 지시 2026-11-13)
        subprocess.run([sys.executable, own("release_start.py", sys.argv[1]), sys.argv[1]])
        # 그다음 1번 게이트(02·03·04 앞 과정)에 막히는지 바로 보여 준다 — 막히면 멈추지 않고 원인을 고쳐 푼다(00-1 ②)
        r = subprocess.run([sys.executable, own("number_start.py", sys.argv[1]), sys.argv[1], "1"], capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        print("1번 시작 게이트:", "통과" if "❌ 앞 과정" not in r.stdout else "❌ 막힘 — number_start.py %s 1 로 원인을 보고 고친다(규칙 00-1 ②)" % sys.argv[1])
        return
    if len(sys.argv) < 2 or sys.argv[1].startswith("--") or not (arg("--아이디") and arg("--어디까지") and arg("--다음")):
        sys.exit(__doc__)
    r = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, capture_output=True, text=True)
    commit = r.stdout.strip() or "?"
    name = sys.argv[1]
    new = (name, ["- %s · PC %s · 아이디 %s · 시작 커밋 %s" % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), socket.gethostname(), arg("--아이디"), commit),
                  "- 작업: %s" % name, "- 어디까지: %s" % arg("--어디까지"), "- 다음: %s" % arg("--다음")])
    save([new] + [b for b in blocks() if b[0] != name])   # 방금 쓴 작업이 맨 위(최근 순)
    print("OK  인수인계.md 의 '%s' 블록을 적었다 (PC %s · 아이디 %s)." % (sys.argv[1], socket.gethostname(), arg("--아이디")))
    print("★ 감독: 4번호를 끝내 넘기는 것이면 보고 전에 mcp__ccd_session__start_session 으로 새 세션 시작 카드를 띄운다(문구만 적고 끝내지 않는다, 감독.md)")


main()
