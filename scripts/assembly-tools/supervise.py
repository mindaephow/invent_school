# 감독 모드 도구(2026-11-18) — Sonnet 작업자(cubo-worker)에게 줄 지시문을 만들고, 번호마다 감독 결과를 기록하고, 좋아지는지 추세를 본다. 규칙은 큐보/규칙/감독.md.
#   python supervise.py brief <이름> <번호> [--포트 N] [--아이디 계정] [--메모 "…" 필수] [--칩확인 필수]   (생략하면 pcenv 가 이 PC 의 포트·계정·저장소를 찾는다)   작업자 지시문(감독이 Agent 호출에 그대로 넣는다)
#   python supervise.py add <이름> <번호> --판정 맞음|다름|못함 [--분 24] [--호출 90] [--저장 3] [--막힘 9] [--고침 "…"] [--메모 "…"]
#   python supervise.py approve <이름> <번호> <책 시점 스크린샷> "<센 값 비교 30자 이상>" [--뒤 "<N+1번 책에서 확인한 것>"] [--재생못봄 "<사유 30자 이상>"] [--6방향없이 "<근거 15자 이상>"] [--격자없이 "<이유 15자 이상>"] [--기울임사유 "<30자 이상>"] [--관절없음 "<이유 15자 이상>"] [--겹침지시 "<사용자 확인 누가 언제>"] [--손값지시 "<사용자 확인 누가 언제>"]   재생 기록(replay_log.py) 없으면 막힘. 감독 판정 = 증거(record_check --감독)
#   python supervise.py show [<이름>]                                         번호별 기록과 추세(최근 5번호 vs 그 전)
# 기록은 저장소 큐보/규칙/감독기록.jsonl 에 쌓인다(git 으로 모든 PC 가 같이 본다). EQ로봇 이름(eqlib.EQ 접두어)은 EQ/규칙/감독기록.jsonl 에 따로 쌓인다.
import glob, json, os, re, sys, time, statistics as st
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "큐보", "규칙", "감독기록.jsonl")
def logpath(name=None):   # EQ 이름은 EQ 기록, 그 밖(이름 없음 포함)은 큐보 기록
    import eqlib
    import brands; _bk = brands.brand_of(name)   # 새 브랜드(에이스랩·주니어·프로보 …)는 자기 폴더 기록
    if _bk: return os.path.join(brands.rules_dir(_bk), "감독기록.jsonl")
    return os.path.join(HERE, "EQ", "규칙", "감독기록.jsonl") if name and name[:3] in eqlib.EQ else LOG

def opt(a, k, d=None):
    return a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else d

def load(name=None):
    lp = logpath(name)
    if not os.path.exists(lp): return []
    return [json.loads(l) for l in open(lp, encoding="utf-8") if l.strip()]

def brief_gate(name, n, a):   # 지시문을 만들기 전 감독 준비 확인(없으면 한 줄 사유, 통과면 None)
    miss = []
    ref = os.path.join(HERE, "refs", name, "%02d.jpg" % int(n))
    if not os.path.exists(ref): miss.append("책 그림 %s 없음" % os.path.relpath(ref, HERE).replace(os.sep, "/"))
    m = opt(a, "--메모", "")
    if not m.strip() or m.startswith("--"): miss.append("--메모 비었음(책에서 읽은 결합 짝·제자리 여부)")
    if "--칩확인" not in a: miss.append("--칩확인 없음(준비 ⑤ 하단 칩 점검 선언)")
    return "지시문을 만들 수 없습니다: " + " · ".join(miss) if miss else None

def brief(name, n, a):
    g = brief_gate(name, n, a)
    if g: print(g); sys.exit(1)
    import asmpath
    up = 0
    try: up = json.load(open(os.path.join(HERE, "refs", name, "_worked_upto.json"), encoding="utf-8")).get("upto", 0)
    except Exception: pass
    import pcenv   # PC 마다 다른 값은 그때그때 찾는다(여러 PC 동시 작업, 사용자 2026-12-06)
    port = opt(a, "--포트", None) or pcenv.dev_port() or "(서버 없음 — 감독이 먼저 켠다)"; uid = opt(a, "--아이디", None) or "(사용자 확인 전 — handoff.py 를 돌리지 않는다)"; memo = opt(a, "--메모", "")
    try: prog = os.path.relpath(os.path.join(os.path.dirname(asmpath.resolve(name + ".py")), "진행기록.md"), HERE)
    except Exception: prog = "%s/조립도/<권>권/%s/진행기록.md" % ("EQ" if name[:3] in ("eqk", "eqc") else "큐보", name)
    import eqlib; _eq = name[:3] in eqlib.EQ   # EQ로봇 조립도(eqlib.EQ 접두어)는 eq-worker·EQ/규칙 문서를 쓴다(큐보 이름은 그대로)
    lines = [
        ("감독 지시: **%s %s번** 하나를 EQ 규칙 `EQ/규칙/3_번호하나.md` 대로 1~9단계 끝까지 만들고 멈춘 뒤 보고한다(eq-worker 정의대로 — 읽는 규칙은 `scripts/assembly-tools/EQ/규칙/` 문서뿐, 큐보 규칙 문서는 읽지 않는다)." if _eq else "감독 지시: **%s %s번** 하나를 `3_번호하나.md` 대로 1~9단계 끝까지 만들고 멈춘 뒤 보고한다(cubo-worker 정의대로).") % (name, n),
        "- 저장소 %s, 명령은 scripts/assembly-tools 에서. 인수인계 아이디: %s" % (pcenv.repo_root(), uid),
        "- 이 조립도는 %s — `handoff.py --시작` 은 돌리지 않는다(이미 진행 중이면 ✓·📷·❄ 가 지워진다). `set_active.py %s` 는 감독이 돌렸다. finish_guard 는 감독이 관리한다." % ("이미 진행 중(작업 범위 %d번까지)" % up if up else "처음 시작이다 — 그래도 `--시작` 은 감독이 돌린다", name),
        "- 화면: 사용자가 로그인한 브라우저 패널 탭 **http://localhost:%s** 만 쓴다(다른 포트로 옮기지 않는다). 브라우저 도구마다 tabs_context 의 로그인된 탭 tabId 를 지정한다 — 안 하면 로그인 안 된 새 탭이 열릴 수 있다." % port,
        "- `%s.py %s %s` 가 앞 번호 증거 때문에만 막히면 `--연속`." % (brand_tool(name, "number_start"), name, n),
        "- 진행기록: %s · 인수인계: 인수인계.md" % prog,
    ]
    if memo: lines.append("- 감독 메모: " + memo)
    lines.append("- **규칙이 감독 메모보다 우선이다.** 메모가 그 브랜드 규칙 문장과 다르면 메모를 따르지 말고 규칙대로 만들고, 어긋난 점을 막힘 기록에 적는다.")
    lines.append("- **증거는 감독이 남긴다(감독 판정 = 증거):** 8단계의 관찰 기록(observe·quick_obs)·6방향 6장·track.py·via.json 과 9단계의 record_check 는 하지 않는다. 대신 `build --write` 뒤 책과 같은 시점 스크린샷 1장을 찍어 경로를 보고한다.")
    lines.append("- **3D 화면은 필요할 때만 연다:** design.html 은 책 대조·스크린샷 확인 때만 열고, 확인이 끝나면 바로 `/index.html` 로 돌린다(빌드·스크립트 작업 중에는 열어 두지 않는다).")
    if _eq: lines.append("- 이 조립도는 EQ로봇이다 — 작업자는 `eq-worker`(Agent subagent_type=\"eq-worker\")이고 `build.py`·`rulecheck.py` 대신 `build_eq.py --write`·`rulecheck_eq.py` 를 쓴다.")
    import brands; _bk = brands.brand_of(name)
    if _bk:   # 새 브랜드: 그 브랜드 작업자·규칙 폴더만 쓴다(큐보·EQ 문서 금지)
        _F, _D = brands.NEW[_bk][0], brands.NEW[_bk][1]
        lines[0] = "감독 지시: **%s %s번** 하나를 %s 규칙 `%s/규칙/3_번호하나.md` 대로 1~9단계 끝까지 만들고 멈춘 뒤 보고한다(%s 정의대로 — 읽는 규칙은 `scripts/assembly-tools/%s/규칙/` 문서뿐, 큐보·EQ 규칙 문서는 읽지 않는다)." % (name, n, _D, _F, brands.worker(_bk), _F)
        lines.append("- 이 조립도는 %s — 작업자는 `%s`(Agent subagent_type=\"%s\")이다. 빌드·점검 도구는 `2_조립도시작.md` \"처음 조립도에서 채울 것\" 에 따라 이 브랜드 것을 쓴다." % (_D, brands.worker(_bk), brands.worker(_bk)))
        lines.append("- 끝나면 %s 정의의 '최종 보고' 형식으로, 막힘 기록은 빠짐없이." % brands.worker(_bk))
    else:
        lines.append("- 끝나면 %s 정의의 '최종 보고' 형식으로, 막힘 기록은 빠짐없이." % ("eq-worker" if _eq else "cubo-worker"))
    try:   # 큐보에서 바뀐 것(cubo_changes.py)을 지시문에도 넣는다
        import cubo_changes; _cr = cubo_changes.report(name)
        if _cr: lines.append(_cr)
    except Exception as e_: lines.append("⚠ 큐보 변경 확인 실패: %s" % e_)
    print("\n".join(lines))
    print("※ 감독에게: 규칙을 어겼으면 사과로 끝내지 말고 원인 → 틈 → 문장·도구로 막기 → 보고까지 그 자리에서 한다(CLAUDE.md, 사용자 2026-12-28).", file=sys.stderr)

def add(name, n, a):
    j = opt(a, "--판정")
    if j not in ("맞음", "다름", "못함"): sys.exit("--판정 은 맞음|다름|못함 중 하나")
    num = lambda k: (float(opt(a, k)) if opt(a, k) not in (None, "") else None)
    r = {"t": time.strftime("%Y-%m-%d %H:%M"), "조립도": name, "번호": int(n), "판정": j, "분": num("--분"), "호출": num("--호출"),
         "저장": num("--저장"), "막힘": num("--막힘"), "고침": opt(a, "--고침", ""), "메모": opt(a, "--메모", "")}
    buildlog = __import__({"met": "buildlog_meta", "prt": "buildlog_technic"}.get(name[:3], "buildlog"))   # 그 브랜드 빌드가 남긴 기록을 읽는다
    r.update(buildlog.stamp(name, r["분"]))   # PC·사양·빌드초·빌드회·동시작업(못 재면 null)
    os.makedirs(os.path.dirname(logpath(name)), exist_ok=True)
    open(logpath(name), "a", encoding="utf-8").write(json.dumps(r, ensure_ascii=False) + "\n")
    print("기록:", json.dumps(r, ensure_ascii=False))

def long_cables(name, n, steps=None):
    """그 번호의 검정·흰색 선 가운데 60mm 가 넘는 것의 길이(mm) 목록."""
    if steps is None:
        import asmpath
        try: steps = json.load(open(asmpath.resolve(name + "_asm.json"), encoding="utf-8"))["steps"]
        except (OSError, KeyError, ValueError): return []
    out = []
    for b in steps[int(n) - 1].get("bands") or []:
        p = b.get("pts") or []
        d = sum(sum((u - v) ** 2 for u, v in zip(x, y)) ** 0.5 for x, y in zip(p, p[1:]))
        if b.get("color") in (0x111111, 0xffffff) and d > 60: out.append(round(d))
    return out

def brand_tool(name, base):
    """승인이 부르는 점검 도구 이름 — 메타·프로보 테크닉은 전용 사본. 공용을 부르면 큐보 부품 이름표로 지문을 내 '건전지 케이스'가 든 번호의 증거가 어긋났다(퍼피 12번, 2026-12-30)."""
    return base + {"met": "_meta", "prt": "_technic"}.get(name[:3], "")

def overlaps(name, n):
    """그 번호에 남은 겹침·틈 줄들(violations 도구). 겹침이 ⚠ 로만 남아 승인이 통과한 사고(met18 18번 브라켓↔프레임 0.9mm, 2027-01-02)."""
    import subprocess
    tool = os.path.join(HERE, brand_tool(name, "violations") + ".py")
    r = subprocess.run([sys.executable, tool, name], cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    if r.returncode != 0 or "못 붙임" in (r.stderr or "") and "몸통 겹침" in (r.stderr or ""): sys.exit("❌ 승인 막힘: 겹침 검사가 돌지 못했다 — %s" % (r.stderr or "")[-300:])
    return [l for l in (r.stdout or "").splitlines() if l.startswith(("%d번 overlap " % int(n), "%d번 gap " % int(n)))]

def approve(name, n, shot, note, a):
    """감독 판정 = 증거: 감독이 책과 같은 시점 화면(shot)을 직접 보고 맞다고 판정했을 때 record_check --감독 으로 증거를 남긴다.
    --뒤 "…" 를 주면 다음 번호 책(N+1)에서 이 조립을 확인한 것을 <이름>_via.json 에 적는다(뒤 번호 확인 칩)."""
    import subprocess, asmpath
    replay_log = __import__(brand_tool(name, "replay_log"))
    try: roll = float(json.load(open(os.path.join(HERE, "refs", name, "%02d_axes.json" % int(n)), encoding="utf-8"))["fit"]["roll"])
    except (OSError, KeyError, ValueError): roll = 0.0
    tilt = opt(a, "--기울임사유")   # 책 그림이 모델보다 기울어 있으면 카메라로 넘기지 않는다(큐보바이크 38번을 -37도인 채 승인한 사고 2026-12-22)
    if abs(roll) > 8:
        if not tilt or tilt.startswith("--") or len(tilt.strip()) < 30:
            sys.exit("❌ 승인 막힘: 책 그림이 모델보다 %.1f° 기울었다 — 카메라를 돌리지 말고 모델 자세를 고친다(3_번호하나.md 카메라 '부품 방향이 다르면'·move_made+tiltjoin.py). 자세를 돌릴 수 없는 것을 직접 확인했으면 --기울임사유 \"<30자 이상>\"" % roll)
        note = note + " [기울기 %.1f° 남김: %s]" % (roll, tilt.strip())
    long = long_cables(name, n); ok = opt(a, "--중간선지시", "")   # 긴 케이블 중간 선은 지시가 있을 때만(5_부품사전, apc 25번 사고 2026-12-28)
    if long and len(ok.strip()) < 10:
        sys.exit("❌ 승인 막힘: %s번에 긴 케이블 선 %d개(가장 긴 것 %dmm) — 양 끝 잭과 짧은 선만 둔다. 사용자 지시로 그린 것이면 --중간선지시 \"<누가 언제>\"" % (n, len(long), max(long)))
    jg = {"met": "joint_gate_meta", "prt": "joint_gate_technic"}.get(name[:3])   # 브랜드 전용 관절 점검(부품명이 달라 따로 둔다)
    rot = __import__(jg).missing(name, n).get(int(n), []) if jg else []
    bad = __import__(jg).bad_a(name, n).get(int(n), []) if jg else []
    if bad: sys.exit("❌ 승인 막힘: %s번 관절의 색칠 부품(part_a)이 도는 부품이다(%s) — part_a 는 고정 볼트·축, 도는 부품은 묶음 members 에만(5_부품사전 G11)" % (n, ", ".join(bad)))
    over = overlaps(name, n); okv = opt(a, "--겹침지시", "")   # 두 판은 면이 닿아야 한다 — 겹침은 사용자가 두라고 한 것만 통과
    if over:
        if okv.startswith("--") or len(okv.strip()) < 10:
            sys.exit("❌ 승인 막힘: %s번에 겹침·틈 %d건 — %s … 볼트가 지나는 두 판은 면끼리 닿게 recv/attach 로 맞물린다(각도 계산 move_made 로 붙였으면 앞뒤 깊이를 확인). 사용자가 두라고 한 것이면 --겹침지시 \"<누가 언제>\"" % (n, len(over), over[0][:200]))
        note = note + " [겹침·틈 둠: %s]" % okv.strip()
    hc = {"met": "handcheck_meta.py", "prt": "handcheck_technic.py"}.get(name[:3]); hv = opt(a, "--손값지시", "")   # 손값이 남은 채 승인이 통과한 사고(met18, 2027-01-02)
    if hc:
        import subprocess
        h = subprocess.run([sys.executable, os.path.join(HERE, hc), name], cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        tot = re.search(r"합계 손 좌표 (\d+)곳 · 식 좌표·Part 직접 생성 (\d+)곳 · 띄움·두께 손값 (\d+)곳", h.stdout or "")
        if not tot: sys.exit("❌ 승인 막힘: 손값 검사가 돌지 못했다 — %s" % (h.stderr or "")[-300:])
        if any(int(x) for x in tot.groups()):
            if hv.startswith("--") or len(hv.strip()) < 10:
                sys.exit("❌ 승인 막힘: 손값이 남아 있다 — %s\n%s\n자리는 결합(attach/recv)으로만 정한다. 사용자가 두라고 한 것이면 --손값지시 \"<누가 언제>\"" % (tot.group(0), h.stdout[-900:]))
            note = note + " [손값 둠: %s]" % hv.strip()
    nj = opt(a, "--관절없음", "")   # 관절을 뒤로 미루고 승인한 사고(퍼피 7번, 2026-12-30)
    if rot and (nj.startswith("--") or len(nj.strip()) < 15):
        sys.exit("❌ 승인 막힘: %s번에 도는 부품(%s)이 있는데 이 번호의 관절이 등록되지 않았다 — 지금 등록한다(5_부품사전 G11). 이 번호에서 아직 돌지 않으면 --관절없음 \"<이유 15자 이상>\"" % (n, ", ".join(rot)))
    if rot: note = note + " [관절 없음: %s]" % nj.strip()
    why = opt(a, "--재생못봄")   # 재생 기록(replay_log.py save)이 없으면 막는다. 못 봤으면 사유 30자 이상으로 통과하고 승인 기록에 "재생 못 봄: 사유"를 남긴다
    code, msg = replay_log.check(name, n)
    if code != 0:
        if not why or why.startswith("--") or len(why.strip()) < 30:
            sys.exit("❌ %s — replay_snippet.js 를 javascript_tool 로 돌려 JSON 을 `python replay_log.py save %s %s <json 파일>` 로 저장한다. 못 봤으면 --재생못봄 \"<사유 30자 이상>\"" % (msg, name, n))
        note = note + " [재생 못 봄: %s]" % why.strip()
    else: print("✓", msg)
    six = os.path.join(HERE, "refs", name, "six", "%02da.jpg" % int(n))   # 6방향을 건너뛰고 승인한 사고(met07 11~14번, 2026-12-31)
    rp = os.path.join(HERE, "refs", name, "replay", "%02d.json" % int(n))
    if not os.path.exists(six) or os.path.getsize(six) < 40000 or (os.path.exists(rp) and os.path.getmtime(six) < os.path.getmtime(rp)):
        skip = opt(a, "--6방향없이", "")   # 감독이 맞다고 판단하면 그림 없이 넘어갈 수 있다(사용자 2026-12-31) — 사유는 승인 기록에 남긴다
        if skip.startswith("--") or len(skip.strip()) < 15:
            sys.exit("❌ 6방향 그림 없음·검음·재생 기록보다 오래됨(%s) — six_snippet.js 로 찍고 6칸을 눈으로 본다. 감독 판단으로 넘어가려면 --6방향없이 \"<맞다고 본 근거 15자 이상>\"" % os.path.relpath(six, HERE))
        note = note + " [6방향 없이 감독 판단: %s]" % skip.strip()
    if not glob.glob(os.path.join(HERE, "refs", name, "fits", "%02d*.json" % int(n))):   # 격자·책각도 카메라를 건너뛰고 승인한 사고(met08 10·11번, 2026-12-31)
        skip = opt(a, "--격자없이", "")
        if skip.startswith("--") or len(skip.strip()) < 15: sys.exit("❌ 격자(refs/%s/fits/%02d*.json) 없음 — 3_번호하나.md 3·4단계를 마친 뒤 승인한다. 격자를 둘 수 없는 번호면 --격자없이 \"<이유 15자 이상>\"" % (name, int(n)))
        note = note + " [격자 없이 승인: %s]" % skip.strip()
    wrong = [m for m in re.findall(r"\[교재 (\d+)\]", json.load(open(asmpath.ap(name, "_asm.json"), encoding="utf-8"))["steps"][int(n) - 1].get("note", "")) if int(m) != int(n)]
    if wrong: sys.exit("❌ %s번 설명이 [교재 %s] — 번호 칸은 조립 번호로 적는다(쪽 번호 아님)" % (n, wrong[0]))
    r = subprocess.run([sys.executable, os.path.join(HERE, brand_tool(name, "record_check") + ".py"), "--감독", name, str(n), shot, note], cwd=HERE, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    if r.returncode != 0: sys.exit("❌ 감독 증거를 못 남겼다 — 위 출력의 원인을 고친다")
    rp = asmpath.resolve(name + "_read.json"); rd = json.load(open(rp, encoding="utf-8"))   # 승인 = 9단계 끝. 안 올리면 설명에 "작업 중 8/9단계"가 남는다(racingcar 7~10번, 2026-12-28)
    if str((rd.get(str(n)) or {}).get("단계") or 9) != "9":
        rd[str(n)]["단계"] = 9; json.dump(rd, open(rp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("읽기 표 단계 → 9 (다음 build --write 때 '작업 중' 표시가 없어진다)")
    d = subprocess.run([sys.executable, os.path.join(HERE, brand_tool(name, "dbimgcheck") + ".py"), name, str(n)], cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    miss = [l for l in (d.stdout or "").splitlines() if l.startswith("❌ 안 올림") and "없음" not in l]
    print(("⚠ 판정하며 새로 생긴 그림을 DB 에 올린다(viewer_snippets 3): " + miss[0]) if miss else "그림 DB: 올릴 것 없음")
    nxt = opt(a, "--뒤")
    if nxt:
        vp = asmpath.resolve(name + "_via.json"); via = json.load(open(vp, encoding="utf-8")) if os.path.exists(vp) else {}
        img = "%02d.jpg" % (int(n) + 1)
        rows = [x for x in via.get(str(n), []) if x.get("image") != img]
        rows.append({"step": int(n) + 1, "image": img, "book_only": True, "what": "감독: " + nxt})
        via[str(n)] = rows; json.dump(via, open(vp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        subprocess.run([sys.executable, os.path.join(HERE, brand_tool(name, "verify_step") + ".py"), name, str(n)], cwd=HERE, capture_output=True, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        print("뒤 번호 확인 기록:", vp, "→", rows[-1]["what"])

def pc_compare(rows):   # PC 별 번호당 중앙값. 같은 번호를 여러 번 기록했으면(재확인) 그 PC 안에서 더해 번호 하나로 센다
    pcs, specs = {}, {}
    for r in rows:
        if not r.get("PC"): continue
        specs[r["PC"]] = r.get("사양") or specs.get(r["PC"], "")
        cell = pcs.setdefault(r["PC"], {}).setdefault((r["조립도"], r["번호"]), {})
        for k in ("분", "빌드초"):
            if r.get(k) is not None: cell[k] = cell.get(k, 0) + r[k]
        for k, f in (("CPU", max), ("남은GB", min)):   # 가장 바빴던 값·가장 적게 남은 값
            if r.get(k) is not None: cell[k] = f(cell.get(k, r[k]), r[k])
    def med(cells, k):
        v = [c[k] for c in cells if k in c]; return ("%.1f(%d번호)" % (st.median(v), len(v))) if v else "-"
    out = ["  %s: 분 %s · 빌드초 %s · 빌드 CPU%% %s · 남은GB %s · %s" % (pc, med(c.values(), "분"), med(c.values(), "빌드초"), med(c.values(), "CPU"), med(c.values(), "남은GB"), specs[pc]) for pc, c in sorted(pcs.items())]
    return ["\nPC별 번호당 중앙값:"] + out if out else []

def show(name):
    rows = [r for r in load(name) if not name or r["조립도"] == name]
    if not rows: print("기록 없음 — python supervise.py add … 로 번호마다 남긴다"); return
    print("%-10s %4s %4s %5s %5s %4s %4s  %s" % ("조립도", "번호", "판정", "분", "호출", "저장", "막힘", "고침"))
    for r in rows:
        f = lambda v: "-" if v is None else ("%g" % v)
        print("%-10s %4d %4s %5s %5s %4s %4s  %s" % (r["조립도"], r["번호"], r["판정"], f(r["분"]), f(r["호출"]), f(r["저장"]), f(r["막힘"]), r["고침"][:60]))
    def avg(rs, k):
        v = [r[k] for r in rs if r.get(k) is not None]; return ("%.1f" % st.mean(v)) if v else "-"
    last, prev = rows[-5:], rows[:-5]
    print("\n추세(최근 %d번호 / 그 전 %d번호): 분 %s / %s · 막힘 %s / %s · 저장 %s / %s · '다름' %d / %d" % (
        len(last), len(prev), avg(last, "분"), avg(prev, "분"), avg(last, "막힘"), avg(prev, "막힘"), avg(last, "저장"), avg(prev, "저장"),
        sum(r["판정"] == "다름" for r in last), sum(r["판정"] == "다름" for r in prev)))
    for line in pc_compare(rows): print(line)
    if len(last) >= 5 and all((r.get("막힘") or 0) <= 1 for r in last) and not any(r["판정"] != "맞음" for r in last):
        print("→ 최근 5번호가 막힘 ≤1·모두 맞음: 감독 간격을 늘릴지 사용자에게 제안할 때다(감독.md '사이클 줄이기').")

a = sys.argv[1:]
if not a: sys.exit(__doc__ if __doc__ else open(__file__, encoding="utf-8").read().split("\nimport")[0])
cmd = a[0]
if cmd == "brief" and len(a) >= 3: brief(a[1], a[2], a)
elif cmd == "add" and len(a) >= 3: add(a[1], a[2], a)
elif cmd == "approve" and len(a) >= 5: approve(a[1], a[2], a[3], a[4], a)
elif cmd == "show": show(a[1] if len(a) > 1 and not a[1].startswith("--") else None)
else: sys.exit(open(__file__, encoding="utf-8").read().split("\nimport")[0])
