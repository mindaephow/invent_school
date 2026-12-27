"""새 PC(외부 PC) 준비 점검 — git 에 없는 것(.claude/launch.json, .env.local, conn.json/dims.json, 파이썬 라이브러리)을 확인·생성한다.
사용: cd scripts/assembly-tools && PYTHONIOENCODING=utf-8 python setup_new_pc.py
  --only-ponytail : 7번(포니테일 스킬·훅)만 점검·생성 (session_start.py 가 부른다)
  --설치          : 없는 파이썬 라이브러리를 pip 로 설치한다(외부 다운로드 — 사용자 허락을 받은 뒤에만)
"""
import json, os, shutil, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ok = True

def say(mark, msg):
    print(mark, msg)

def ponytail():
    """7. 포니테일 스킬(SKILL.md)·사다리 훅 — .claude/ 는 git 에 없으므로 PC 마다 받아서 만든다."""
    global ok
    skill = os.path.join(ROOT, ".claude", "skills", "ponytail", "SKILL.md")
    if os.path.exists(skill):
        say("OK  ", ".claude/skills/ponytail/SKILL.md")
    else:
        url = "https://raw.githubusercontent.com/DietrichGebert/ponytail/HEAD/skills/ponytail/SKILL.md"
        try:
            os.makedirs(os.path.dirname(skill), exist_ok=True)
            with urllib.request.urlopen(url, timeout=20) as r, open(skill, "wb") as f:
                f.write(r.read())
            say("MADE", ".claude/skills/ponytail/SKILL.md 받음(DietrichGebert/ponytail)")
        except Exception as e:
            ok = False; say("FAIL", f"포니테일 SKILL.md 받기 실패({e}) → 네트워크 확인 후 다시 실행")
    src = os.path.join(HERE, "ponytail", "ladder-gate.js")
    dst = os.path.join(ROOT, ".claude", "ponytail", "hooks", "ladder-gate.js")
    if not os.path.exists(src):
        ok = False; say("FAIL", "ponytail/ladder-gate.js 원본 없음 → git pull 로 최신을 받았는지 확인"); return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(dst) or open(src, "rb").read() != open(dst, "rb").read():
        shutil.copyfile(src, dst); say("MADE", ".claude/ponytail/hooks/ladder-gate.js 복사")
    else:
        say("OK  ", ".claude/ponytail/hooks/ladder-gate.js")
    try:   # 감독 모드 환경(Sonnet 작업자 에이전트·조립도 입구 스킬)을 PC 전체 자리로 — 세션을 열 때마다 바뀐 것만 복사(감독.md)
        import supervisor_env as _sv; _m, _b = _sv.install(quiet=True)
        if _b: ok = False; say("FAIL", "감독 모드 환경: " + "; ".join(_b))
        else: say("MADE" if _m else "OK  ", "감독 모드 환경(cubo-worker 에이전트·cubo-assembly 스킬)" + (" — 새로 복사: %d개" % len(_m) if _m else ""))
    except Exception as _e:
        ok = False; say("FAIL", "감독 모드 환경 복사 실패(%s)" % _e)
    sj = os.path.join(ROOT, ".claude", "settings.json")
    cfg = json.load(open(sj, encoding="utf-8")) if os.path.exists(sj) else {}
    pre = cfg.setdefault("hooks", {}).setdefault("PreToolUse", [])
    if any("ladder-gate.js" in h.get("command", "") for e in pre for h in e.get("hooks", [])):
        say("OK  ", ".claude/settings.json 에 사다리 훅 연결됨")
    else:
        pre.append({"matcher": ".*", "hooks": [{"type": "command", "command": 'node "$CLAUDE_PROJECT_DIR/.claude/ponytail/hooks/ladder-gate.js"'}]})
        json.dump(cfg, open(sj, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        say("MADE", ".claude/settings.json 에 사다리 훅 연결(Claude 를 다시 열어야 적용)")
    post = cfg["hooks"].setdefault("PostToolUse", [])   # 상시검사: 조립도 파일을 고치면 build·rulecheck 를 자동으로 돌린다(autocheck.py, 사용자 지시 2026-11-08)
    if any("autocheck.py" in h.get("command", "") for e in post for h in e.get("hooks", [])):
        say("OK  ", ".claude/settings.json 에 상시검사 훅 연결됨")
    else:
        post.append({"matcher": "Edit|Write|NotebookEdit|Bash", "hooks": [{"type": "command", "command": 'python "$CLAUDE_PROJECT_DIR/scripts/assembly-tools/autocheck.py"'}]})
        json.dump(cfg, open(sj, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        say("MADE", ".claude/settings.json 에 상시검사 훅 연결(Claude 를 다시 열어야 적용)")
    ss = cfg["hooks"].setdefault("SessionStart", [])   # 세션이 열리면 사용자가 시키지 않아도 최신 받기·훅 연결 점검이 먼저 돈다(사용자 지시 2026-11-09)
    if any("session_start.py" in h.get("command", "") for e in ss for h in e.get("hooks", [])):
        say("OK  ", ".claude/settings.json 에 세션 시작 자동 세팅 훅 연결됨")
    else:
        ss.append({"matcher": "startup|resume", "hooks": [{"type": "command", "command": 'python "$CLAUDE_PROJECT_DIR/scripts/assembly-tools/session_start.py"', "timeout": 60, "statusMessage": "환경 세팅(최신 받기)..."}, {"type": "command", "command": 'python "$CLAUDE_PROJECT_DIR/scripts/assembly-tools/setup_new_pc.py" --only-ponytail', "timeout": 30}]})
        json.dump(cfg, open(sj, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        say("MADE", ".claude/settings.json 에 세션 시작 자동 세팅 훅 연결(Claude 를 다시 열어야 적용)")
    for ev, key, ent, label in (   # 범위 관문(작업 중인 조립도만)·끝까지 가 지킴이(B7: ❌ 가 남으면 턴을 못 끝낸다, 목표는 python finish_guard.py on <이름>)
            ("PreToolUse", "scope_guard.py", {"matcher": "Bash", "hooks": [{"type": "command", "command": 'python "$CLAUDE_PROJECT_DIR/scripts/assembly-tools/scope_guard.py"'}]}, "작업 범위 관문 훅"),
            ("PreToolUse", "login_guard.py", {"matcher": "Agent", "hooks": [{"type": "command", "command": 'python "$CLAUDE_PROJECT_DIR/scripts/assembly-tools/login_guard.py"'}]}, "로그인 질문 관문 훅(작업자 호출 전)"),
            ("PostToolUse", "login_guard.py", {"matcher": "AskUserQuestion|mcp__Claude_Browser__javascript_tool", "hooks": [{"type": "command", "command": 'python "$CLAUDE_PROJECT_DIR/scripts/assembly-tools/login_guard.py"'}]}, "로그인 질문 기록 훅"),
            ("UserPromptSubmit", "login_guard.py", {"hooks": [{"type": "command", "command": 'python "$CLAUDE_PROJECT_DIR/scripts/assembly-tools/login_guard.py"'}]}, "채팅 로그인 확인 기록 훅"),
            ("UserPromptSubmit", "git_watch.py", {"hooks": [{"type": "command", "command": 'python "$CLAUDE_PROJECT_DIR/scripts/assembly-tools/git_watch.py"', "timeout": 60}]}, "GitHub 30분 점검 훅"),
            ("Stop", "finish_guard.py",{"hooks": [{"type": "command", "command": 'python "$CLAUDE_PROJECT_DIR/scripts/assembly-tools/finish_guard.py"'}]}, "끝까지 가 지킴이 Stop 훅")):
        lst = cfg["hooks"].setdefault(ev, [])
        old = [e for e in lst if any(key in h.get("command", "") for h in e.get("hooks", []))]
        if old:
            if ent.get("matcher") and old[0].get("matcher") != ent["matcher"]:   # 이미 연결된 PC 도 matcher 를 맞춘다(로그인 기록 훅이 브라우저 확인을 못 받아 새 대화마다 로그인을 다시 묻던 원인, 2026-12-17)
                old[0]["matcher"] = ent["matcher"]; json.dump(cfg, open(sj, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
                say("MADE", ".claude/settings.json %s matcher 갱신(Claude 를 다시 열어야 적용)" % label)
            else:
                say("OK  ", ".claude/settings.json 에 %s 연결됨" % label)
        else:
            lst.append(ent)
            json.dump(cfg, open(sj, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
            say("MADE", ".claude/settings.json 에 %s 연결(Claude 를 다시 열어야 적용)" % label)
    # 훅 명령은 절대 경로로 둔다(2026-11-10): 세션을 임시 폴더에서 열고 나중에 이 폴더로 옮기면 $CLAUDE_PROJECT_DIR 가 옛 폴더를 가리켜 훅이 파일을 못 찾고 실패한다(끝까지 가 지킴이 Stop 훅이 못 막아 턴이 중간에 끝난 원인).
    # .claude/ 는 git 에 없는 PC 별 파일이라 절대 경로여도 된다. 저장소를 옮기면 이 점검을 다시 돌린다.
    base, root_ = HERE.replace("\\", "/"), ROOT.replace("\\", "/"); fixed = 0
    for lst in cfg["hooks"].values():
        for e in lst:
            for h in e.get("hooks", []):
                c = h.get("command", "")
                if "$CLAUDE_PROJECT_DIR" in c:
                    h["command"] = c.replace("$CLAUDE_PROJECT_DIR/scripts/assembly-tools", base).replace("$CLAUDE_PROJECT_DIR", root_); fixed += 1
    if fixed:
        json.dump(cfg, open(sj, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        say("MADE", ".claude/settings.json 훅 명령 %d개를 절대 경로로 바꿨다" % fixed)
    else:
        say("OK  ", ".claude/settings.json 훅 명령이 모두 절대 경로")
    # 전역 훅(사용자 지시 2026-11-10): 폴더 상관없이 발명교실 조립도 작업을 시작하면 종료 지킴이·사다리·범위·자동 점검이 적용되게 사용자 전체 설정에 중계(global_hook.py)를 연결한다.
    # 경로는 이 PC 의 저장소 위치로 쓴다(다른 PC 에서 복사해 온 옛 경로면 고친다). 다른 설정은 그대로 둔다. 새로 연결했거나 고쳤으면 Claude 를 다시 열어야 적용된다.
    gp = os.path.join(os.path.expanduser("~"), ".claude", "settings.json")
    try:
        g = json.load(open(gp, encoding="utf-8")) if os.path.exists(gp) else {}
        gcmd = 'python "%s/global_hook.py" ' % HERE.replace("\\", "/").split("/.claude/worktrees/")[0].removesuffix("/scripts/assembly-tools").__add__("/scripts/assembly-tools"); gch = 0   # 워크트리에서 열어도 원래 저장소 훅을 가리킨다(전역 설정은 PC 에 하나, 2026-12-27)
        for ev, kind, matcher, extra in (("PreToolUse", "pre", ".*", {}), ("PostToolUse", "post", "Edit|Write|NotebookEdit|Bash|AskUserQuestion|mcp__Claude_Browser__javascript_tool", {}), ("Stop", "stop", None, {"timeout": 300})):
            lst = g.setdefault("hooks", {}).setdefault(ev, [])
            hs = [h for e in lst for h in e.get("hooks", []) if "global_hook.py" in h.get("command", "")]
            if hs:
                for h in hs:
                    if h["command"] != gcmd + kind: h["command"] = gcmd + kind; gch += 1
                for e in lst:   # matcher 도 맞춘다(임시 폴더에서 연 세션의 로그인 답이 기록되게, 2026-12-17)
                    if matcher and any("global_hook.py" in h.get("command", "") for h in e.get("hooks", [])) and e.get("matcher") != matcher: e["matcher"] = matcher; gch += 1
            else:
                ent = {"hooks": [dict({"type": "command", "command": gcmd + kind}, **extra)]}
                if matcher: ent["matcher"] = matcher
                lst.append(ent); gch += 1
        if gch:
            os.makedirs(os.path.dirname(gp), exist_ok=True); json.dump(g, open(gp, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
            say("MADE", "~/.claude/settings.json 에 전역 훅 %d개 연결·갱신(Claude 를 다시 열어야 적용)" % gch)
        else:
            say("OK  ", "~/.claude/settings.json 전역 훅 연결됨(어느 폴더에서 열어도 조립도 작업이면 적용)")
    except (OSError, ValueError) as e:
        ok = False; say("FAIL", "~/.claude/settings.json 전역 훅 연결 실패: %s" % e)
    try:
        import rule_status; rule_status.put("autocheckHook", {"installed": True})   # 화면 하단 규칙 바가 '감시 중'으로 표시한다
    except Exception: pass
    if not shutil.which("node"):
        ok = False; say("FAIL", "node 없음 → 사다리 훅이 못 돈다(Node 설치)")

if "--only-ponytail" in sys.argv:
    ponytail(); sys.exit(0 if ok else 1)

# 1. 파이썬 라이브러리
_PIP = {"numpy": "numpy", "cv2": "opencv-python", "scipy": "scipy"}   # scipy: bookcam.py(몸통 윤곽 겹침으로 카메라 풀기)가 쓴다
_missing = []
for mod in _PIP:
    try:
        __import__(mod); say("OK  ", f"python 라이브러리 {mod}")
    except ImportError:
        _missing.append(mod); ok = False; say("FAIL", f"{mod} 없음 → 사용자 허락을 받고 python setup_new_pc.py --설치  (= pip install {_PIP[mod]}, PyPI 에서 받음)")
if _missing and "--설치" in sys.argv:   # 외부 다운로드라 사용자 허락 뒤에만 돌린다
    r = subprocess.run([sys.executable, "-m", "pip", "install", *[_PIP[m] for m in _missing]])
    ok = r.returncode == 0; say("OK  " if ok else "FAIL", "pip install " + " ".join(_PIP[m] for m in _missing))

# 2. node_modules
if os.path.isdir(os.path.join(ROOT, "node_modules")):
    say("OK  ", "node_modules")
else:
    ok = False; say("FAIL", f"node_modules 없음 → {ROOT} 에서 npm install")

# 3. .claude/launch.json (git 에 없음 → 만든다)
lj = os.path.join(ROOT, ".claude", "launch.json")
if os.path.exists(lj):
    say("OK  ", ".claude/launch.json")
else:
    os.makedirs(os.path.dirname(lj), exist_ok=True)
    with open(lj, "w", encoding="utf-8") as f:
        json.dump({"version": "0.0.1", "configurations": [{
            "name": "invent-school-dev", "runtimeExecutable": "npm",
            "runtimeArgs": ["run", "dev", "--", "-p", "3178"], "port": 3178}]}, f, indent=2)
    say("MADE", ".claude/launch.json 생성(invent-school-dev, 포트 3178)")

# 4. .env.local (사용자가 줘야 함)
env = os.path.join(ROOT, ".env.local")
txt = open(env, encoding="utf-8").read() if os.path.exists(env) else ""
for key in ("SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY"):
    if key in txt:
        say("OK  ", f".env.local {key}")
    else:
        ok = False; say("FAIL", f".env.local 에 {key} 없음 → 사용자에게 요청(Vercel 환경변수에 있음). 사용자 ✓·❄·📷 를 DB 에서 읽는 데 필요")

# 5. conn.json / dims.json (partlib.py 가 만든다)
if not all(os.path.exists(os.path.join(HERE, n)) for n in ("conn.json", "dims.json")):
    say("INFO", "conn.json/dims.json 없음 → python partlib.py 실행 시도")
    r = subprocess.run([sys.executable, os.path.join(HERE, "partlib.py"), "--빌드"], cwd=HERE)
    if r.returncode != 0:
        ok = False; say("FAIL", "partlib.py 실패 — 위 출력 확인")
else:
    say("OK  ", "conn.json, dims.json")

# 6. 규칙 문서
rules = os.path.join(HERE, "큐보", "규칙", "큐보 부품결합규칙.md")
say("OK  " if os.path.exists(rules) else "FAIL", "큐보/규칙/큐보 부품결합규칙.md (git pull 로 최신을 받았는지 확인)")

# 7. 포니테일 스킬·사다리 훅
ponytail()

# 8. 속도 점검(사용자 2026-12-17 "새 PC 에서 작업하면 환경을 먼저 최적화") — 알려 주기만 한다: 프로그램을 끄거나 설정을 바꾸지 않고 FAIL 도 아니다.
def speed():
    import buildlog; say("OK  ", "PC 사양: " + buildlog.spec())
    free = shutil.disk_usage(os.environ.get("SystemDrive", "C:") + os.sep).free / 2**30
    if free < 15: say("WARN", "C 여유 %.1fGB → 15GB 이상 비우기" % free)
    ps = ("[Console]::OutputEncoding=[Text.Encoding]::UTF8; $n=[Environment]::ProcessorCount; "
          "$c=Get-CimInstance Win32_PerfFormattedData_Counters_ProcessorInformation -Filter \"Name='_Total'\"; "
          "$o=Get-CimInstance Win32_OperatingSystem; "
          "$t=Get-CimInstance Win32_PerfFormattedData_PerfProc_Process | Where-Object { $_.Name -ne '_Total' -and $_.Name -ne 'Idle' } | "
          "Group-Object { $_.Name -replace '#\\d+$','' } | ForEach-Object { @{n=$_.Name; p=[int](($_.Group|Measure-Object PercentProcessorTime -Sum).Sum/$n)} } | "
          "Where-Object { $_.p -ge 10 }; "
          "@{perf=[int]$c.PercentProcessorPerformance; load=[int]$c.PercentProcessorUtility; ram=[math]::Round($o.FreePhysicalMemory/1MB,1); top=@($t)} | ConvertTo-Json -Depth 3 -Compress")
    try:
        d = json.loads(subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, timeout=300).stdout.decode("utf-8-sig"))
    except Exception as e:
        say("WARN", "속도 측정 실패(%s) — PC 가 매우 바쁠 수 있다" % type(e).__name__); return
    low = d["perf"] < 80 and d["load"] >= 50
    say("WARN" if low else "OK  ", "CPU 클럭 %d%% · 사용률 %d%%" % (d["perf"], d["load"]) + (" → 바쁜데 느리게 돈다: 통풍구·충전기·제조사 저소음 모드·윈도우 전원 모드 확인" if low else ""))
    if d["ram"] < 2: say("WARN", "남은 메모리 %.1fGB → 안 쓰는 프로그램 닫기" % d["ram"])
    if d["top"]: say("WARN", "CPU 를 많이 쓰는 프로그램(측정 순간): " + ", ".join("%s %d%%" % (t["n"], t["p"]) for t in sorted(d["top"], key=lambda t: -t["p"])) + " → 안 쓰면 닫기")
speed()

print()
print("모두 준비됨 — 다음은 CLAUDE.md '세션을 시작할 때' 와 큐보/규칙/큐보 부품결합규칙.md 를 읽고 시작" if ok else
      "위 FAIL 을 해결한 뒤 다시 실행")
