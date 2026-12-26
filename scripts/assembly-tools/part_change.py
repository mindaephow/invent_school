# 부품이 바뀌면(DB 돌기·구멍·크기·머리) 그 부품을 쓰는 조립도를 모두 찾아 새 부품으로 다시 만들어 저장본과 비교한다(사용자 지시 2026-12-13).
#   python part_change.py               지난번 확인 뒤 바뀐 부품 + 아직 옛 좌표로 남은 조립도를 확인한다(미리보기, 저장 없음)
#   python part_change.py 서보모터      부품 이름을 직접 준다(여러 개 가능)
#   python part_change.py [이름] --적용   문제 0건인 조립도를 build.py <조립도> --write 로 저장한다
#     ✓ 잠긴 번호가 바뀌면(부품 수정 예외, 사용자 지시 2026-12-13): ✓·📷·❄·조립도 파일·design-assemblies.js 블록을 백업 → 바뀌는 번호의 ✓ 만 해제 → 저장. 저장이 실패하면 백업대로 되살린다. 화면·책을 확인한 뒤 --잠그기 <백업.json> 으로 다시 잠근다(사용자 지시 2026-12-23).
#     해제 기준: ✓ 번호 중 화면 위치가 실제로 바뀐 번호(diff_steps = stepfp.geo_diff)만. 번호 지문(stepfp.fp)만 바뀐 번호(앞 번호 poseAt 에 뒤 번호 자리가 든 경우)는 풀지 않는다.
#     해제는 "옛 부품 값으로 만들면 저장본과 똑같다"(차이가 전부 부품 수정 탓)가 확인될 때만 한다. 확인이 안 되면(저장 안 한 작업이 섞임·옛 값 없음) 풀지도 저장하지도 않는다.
#   --이전 <DB백업 행.json>   옛 부품 값을 직접 준다(part_change.json 에 옛 값이 없을 때)
#   --제외 <이름,이름>        확인만 하고 저장하지 않는다
#   python part_change.py --되돌리기 <백업.json>   해제한 ✓ 와 조립도를 백업 때로 되돌린다
# 자동: python partlib.py (인수 없이) 가 바뀐 부품을 보면 --적용 까지 돌린다(부품 등록 스크립트를 돌리면 autocheck.py 가 partlib.py 를 부른다). 빌드 안의 partlib 는 --빌드 라 돌지 않는다.
# 미리보기 빌드는 임시 복사본에서 돈다(저장소의 조립도·public 파일을 건드리지 않는다).
# 상태: part_change.json(부품 모양 지문·옛 값·옛 좌표 조립도) → public/_rule_status.json "partchange" → 설계 화면 하단 "부품 바뀜" 칩.
import asmpath  # 조립도 파일 자리(큐보/조립도/<권>/<이름>/) 연결
import glob, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.request
import rule_status, stepfp, userdone

TOOLS = asmpath.TOOLS
ROOT = os.path.normpath(os.path.join(TOOLS, "..", ".."))
STATE = os.path.join(TOOLS, "part_change.json")


def _json(path, default):
    try:
        with open(path, encoding="utf-8") as f: return json.load(f)
    except (OSError, ValueError):
        return default


def load_state():
    s = _json(STATE, {})
    return {"fp": s.get("fp", {}), "stale": s.get("stale", {}), "old": s.get("old", {}), "brands": s.get("brands", {})}


def save_state(s):
    with open(STATE, "w", encoding="utf-8") as f: json.dump(s, f, ensure_ascii=False, indent=0, sort_keys=True)


FILES = ("conn.json", "dims.json", "heads.json")   # 브랜드 부품은 partlib.read_brands 가 브랜드별 파일에서 읽는다


def values(d):
    """d 폴더의 partlib 산출물 → {부품 이름: [연결점, 크기, 머리, 브랜드 연결점]}."""
    import partlib
    conn, dims, heads = (_json(os.path.join(d, f), {}) for f in FILES); brand = partlib.read_brands(d)
    for b, parts in brand.items():   # 큐보 파일에는 큐보 부품만 있다 — EQ 부품의 변화도 계속 지켜보려고 지문 계산에서만 이름이 안 겹치는 브랜드 부품을 더한다(스카이는 큐보와 이름이 겹쳐 제외)
        for n, c in ({} if b == "스카이 로보" else parts).items():
            if n not in conn: conn[n] = {"pegs": c["pegs"], "holes": c["holes"]}; dims[n] = c["size"]
    return {n: [conn[n], dims.get(n), heads.get(n), {b: p[n] for b, p in brand.items() if n in p and b != '스카이 로보'}] for n in conn}


def _hash(v):
    return hashlib.sha1(json.dumps(v, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:12]


def fingerprints(d):
    """{부품 이름: 조립에 쓰는 값(크기·돌기·구멍·머리·브랜드 연결점)의 지문}."""
    return {n: _hash(v) for n, v in values(d).items()}


def put_values(d, vals):
    """d(복사본) 폴더의 부품 파일에서 vals 의 부품만 그 값으로 바꾼다 → 원래 파일 내용."""
    import partlib
    BF = [partlib.brand_file(b) for b in partlib.EQ_BRANDS]
    keep = {f: open(os.path.join(d, f), encoding="utf-8").read() for f in FILES + tuple(BF) if os.path.exists(os.path.join(d, f))}
    conn, dims, heads = (json.loads(keep.get(f, "{}")) for f in FILES); brand = {b: json.loads(keep.get(partlib.brand_file(b), "{}")) for b in partlib.EQ_BRANDS}
    for n, (c, sz, head, br) in vals.items():
        conn[n], dims[n] = c, sz
        heads.pop(n, None)
        if head is not None: heads[n] = head
        for b, p in br.items(): brand.setdefault(b, {})[n] = p
    for f, data in list(zip(FILES, (conn, dims, heads))) + [(partlib.brand_file(b), brand[b]) for b in partlib.EQ_BRANDS]:
        with open(os.path.join(d, f), "w", encoding="utf-8") as h: json.dump(data, h, ensure_ascii=False)
    return keep


def old_from_row(path):
    """부품 DB 행 백업(json) → {부품 이름: 옛 값}."""
    import partlib
    row = _json(path, None)
    row = row[0] if isinstance(row, list) else row
    data = (row or {}).get("data") or row or {}
    d = data.get("detail")
    if not (data.get("name") and d): sys.exit("❌ 부품 행 백업이 아니다(data.name·data.detail 없음): " + path)
    c = partlib.from_detail(d)
    return {data["name"]: [{"pegs": c["pegs"], "holes": c["holes"]}, c["size"], partlib.build_heads({data["name"]: d}).get(data["name"]), {}]}


def changed(old, new):
    """지문을 적어 둔 부품 가운데 값이 달라졌거나 없어진 것. 처음 보는 부품은 아직 쓰는 조립도가 옛 좌표일 수 없다."""
    return sorted(n for n in old if old[n] != new.get(n))


def users(parts, pre=None):
    """{조립도: [그 조립도가 쓰는 바뀐 부품]} — 저장본(<이름>_asm.json)의 부품 이름으로 찾는다."""
    import brands
    out = {}
    for name in asmpath.names():
        if not (name.startswith(pre) if pre else not name.startswith(brands.all_prefixes())): continue   # 브랜드마다 자기 조립도만(사용자 2026-12-26). pre 없음 = 큐보(+EQ)
        steps = _json(asmpath.ap(name, "_asm.json"), {}).get("steps", [])
        hit = sorted({p.get("n") for s in steps for p in s.get("parts", [])} & set(parts))
        if hit: out[name] = hit
    return out


def diff_steps(old, new):
    """번호별로 달라진 것 {번호: (부품 이름들, 최대 mm, 최대 °)} — 저장 증거 재서명과 같은 비교(stepfp.geo_diff, 절대 좌표). 카메라는 뺀다."""
    out = {}
    for k in range(1, max(len(old), len(new)) + 1):
        if k > len(old) or k > len(new): out[k] = (["번호 " + ("새로 생김" if k > len(old) else "없어짐")], 0.0, 0.0); continue
        a, b = (stepfp.geo(s[k - 1], [0.0, 0.0, 0.0], k, s) for s in (old, new))
        a.pop("카메라", None); b.pop("카메라", None)
        same, mm, deg, bad = stepfp.geo_diff(a, b)
        if same: continue
        names = []
        for line in bad:
            m = re.match(r"(?:들어옴 |moveMade )?\d+:\d+(?: (.+?))??(?: side| move@\d+| poseAt@\d+| explode| move| poseAt)?(?:\.\w+)?: ", line)
            n = (m and m.group(1)) or "옮긴 묶음"
            if n not in names: names.append(n)
        out[k] = (names, mm, deg)
    return out


def judge(old, new, done, evidence, code, overlap, viol, base=(0, {}), why=""):
    """한 조립도의 판정. done = 사용자 ✓ 번호, viol = {번호: [위반 글]}. base = 옛 부품 값 빌드의 (겹침 수, 위반) — 거기에도 있던 것은 이번 수정 탓이 아니라 막지 않는다."""
    b_ov, b_viol, *b_run = base   # b_run = [옛 값 빌드 종료 코드, 실패 이유](있으면)
    code = 0 if b_run and code == b_run[0] and why == b_run[1] else code   # 옛 값 빌드도 같은 이유로 실패했으면 이번 수정 탓이 아니다
    viol = {k: [t for t in v if t not in b_viol.get(k, [])] for k, v in viol.items()}
    steps = diff_steps(old, new)
    locked = sorted(k for k in done if k in steps and k <= len(old))  # 화면 위치가 바뀐 번호만(지문만 바뀐 번호는 풀지 않는다)
    stale_ev = sorted(int(k) for k, ev in evidence.items() if int(k) in steps and int(k) <= min(len(old), len(new))
                      and stepfp.same(ev, old[int(k) - 1], old) and not stepfp.same(ev, new[int(k) - 1], new))
    problems = ([] if code == 0 else ["빌드 실패"]) + (["몸통 겹침 %d(옛 값 %d)" % (overlap, b_ov)] if overlap > b_ov else []) + ["%d번 %s" % (k, "·".join(viol[k])) for k in sorted(viol) if k in steps and viol[k]]
    return {"steps": steps, "locked": locked, "reapprove": sorted(set(stale_ev) | set(locked)), "problems": problems, "apply": bool(steps) and not problems}


def gate(r, mixed):
    """저장해도 되는가 → 안 되는 이유("" = 된다). mixed = 옛 부품 값으로 만들어도 저장본과 다른 번호(list), 옛 값이 없으면 None."""
    if not r["apply"]: return "바뀐 것 없음" if not r["steps"] else "문제 있음"
    if mixed: return "저장 안 한 작업이 섞임(옛 부품으로 만들어도 저장본과 다름: %s번)" % _ks(mixed)
    if r["locked"] and mixed is None: return "옛 부품 값이 없어 부품 수정 탓인지 확인 못 함 — ✓ 를 풀지 않는다(--이전 <DB백업 행.json>)"
    return ""


def publish(stale):
    import brands
    cubo = sorted(n for n in stale if not n.startswith(("eqk", "eqc") + brands.all_prefixes()))   # 큐보 칩은 큐보 조립도만(브랜드는 전용 칩)
    rule_status.put("partchange", {"n": len(cubo), "names": cubo, "parts": {n: stale[n].get("parts", []) for n in cubo} if isinstance(stale, dict) else {}})


# 브랜드 전용 '부품 바뀜' 칩(사용자 2026-12-21 "전용칩으로"): 큐보와 이름이 겹치는 브랜드 부품은 큐보 지문에 안 들어가므로 브랜드마다 지문·옛 좌표 목록을 따로 둔다
BRAND_PRE = {"EQ로봇 키즈": ("eqk", "eqc"), "EQ로봇교실": ("eqk", "eqc"), "스카이 로보": ("sky",)}


def publish_brands(brands):
    try: cur = json.load(open(rule_status.FILE, encoding="utf-8")).get("partchange_brands", {})   # 다른 브랜드(메타·테크닉) 칸은 그대로 둔다
    except Exception: cur = {}
    rule_status.put("partchange_brands", {**{k: v for k, v in cur.items() if isinstance(v, dict)}, **{b: {"n": len(e["stale"]), "names": sorted(e["stale"]), "parts": e["stale"]} for b, e in brands.items()}})


def brand_note():
    import partlib
    s = load_state()
    for b, parts in partlib.read_brands(TOOLS).items():
        if not parts: continue
        cur = {n: _hash(p) for n, p in parts.items()}
        e = s["brands"].get(b) or {"fp": cur, "stale": {}}   # 처음 보는 브랜드는 지금 값이 기준
        ch = changed(e["fp"], cur)
        if ch:
            print("⚠ %s 부품 모양이 바뀜: %s" % (b, ", ".join(ch)))
            for name, hit in users(ch, BRAND_PRE[b]).items():
                e["stale"][name] = sorted(set(e["stale"].get(name, [])) | set(hit))
        e["fp"] = cur; s["brands"][b] = e
    save_state(s); publish_brands(s["brands"])


def note(before=None):
    """partlib.py 가 부품 파일을 새로 받은 뒤 부른다 — 바뀐 부품이 있으면 알리고 화면 칩을 켠다(지문은 적지 않는다). before = 받기 전 values()."""
    brand_note()
    s = load_state()
    ch = changed(s["fp"], fingerprints(TOOLS))
    used = {p for v in s["stale"].values() for p in v.get("parts", [])}
    keep = {n: before[n] for n in ch if before and n in before and n not in used and _hash(before[n]) == s["fp"][n]}   # 저장본이 쓰던 값만 적는다
    if keep: s["old"].update(keep); save_state(s)
    publish(set(s["stale"]) | set(users(ch)))
    if ch: print("⚠ 부품 모양이 바뀜: %s — 옛 좌표 조립도 확인: python part_change.py (저장 없음)" % ", ".join(ch))


def auto():
    """partlib.py 를 직접 돌렸을 때: 아직 처리 안 한 부품 변경이 있으면 적용까지 한다(사용자 지시 2026-12-13)."""
    if os.environ.get("PART_CHANGE_RUNNING") or not changed(load_state()["fp"], fingerprints(TOOLS)): return
    print("부품 바뀜 → 자동 적용(part_change.py --적용)")
    subprocess.run([sys.executable, os.path.join(TOOLS, "part_change.py"), "--적용"], cwd=TOOLS, env=dict(os.environ, PYTHONIOENCODING="utf-8"))


def saved(name):
    """build.py --write 가 저장에 성공하면 부른다."""
    s = load_state()
    if s["stale"].pop(name, None) is not None: save_state(s); publish(s["stale"])
    if any([e["stale"].pop(name, None) is not None for e in s["brands"].values()]): save_state(s); publish_brands(s["brands"])


def _py(cwd, *args):
    p = subprocess.run([sys.executable] + list(args), cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8", PART_CHANGE_RUNNING="1"))
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def make_copy(tmp):
    """저장소의 도구·public/*.js 만 임시 폴더로(그림·모델 제외). .env.local 은 하드링크라 키를 새 파일로 만들지 않는다."""
    d = os.path.join(tmp, "scripts", "assembly-tools")
    shutil.copytree(TOOLS, d, ignore=shutil.ignore_patterns("node_modules", "__pycache__", "*.jpg", "*.jpeg", "*.png", "*.pdf", "*.stl"))
    os.makedirs(os.path.join(tmp, "public"))
    for f in glob.glob(os.path.join(ROOT, "public", "*.js")): shutil.copy(f, os.path.join(tmp, "public"))
    os.link(os.path.join(ROOT, ".env.local"), os.path.join(tmp, ".env.local"))
    return d


def rebuild(copy, name, old):
    """복사본에서 조립 스크립트만 먼저 돌리고, 저장본과 다를 때만 build.py(검사, 저장 없음 — 몇 분 걸린다)를 돌린다 → (새 steps, 종료 코드, 겹침 수, 위반, 실패 이유)."""
    src = os.path.join(os.path.dirname(asmpath.ap(name, ".py")).replace(TOOLS, copy), name + ".py")
    rc2, out2 = _py(copy, src)
    if rc2: return None, rc2, 0, {}, "조립 스크립트 오류: " + (out2.strip().splitlines() or [""])[-1][:200]
    new = _json(os.path.join(os.path.dirname(src), name + "_asm.json"), {}).get("steps", [])
    if not diff_steps(old, new): return new, 0, 0, {}, ""
    code, out = _py(copy, "build.py", name)
    return (new, code) + _checks(out)


def _checks(out):
    """build.py 출력 → (겹침 수, 위반 {번호: [글]}, 실패 이유)."""
    overlap = max([int(x) for x in re.findall(r"몸통 겹침:\s*(\d+)", out)] or [0])
    viol = {}
    for k, t in re.findall(r"^\s+(\d+)번 (\w+) 부품 \d+개 —", out, re.M): viol.setdefault(int(k), []).append(t)
    return overlap, viol, "".join(re.findall(r"· 결과: (❌.*)", out)[-1:])


def base_checks(copy, name, old_vals):
    """옛 부품 값으로 build.py 를 한 번 더 → (겹침 수, 위반). 새 빌드에 겹침·위반이 있을 때만 부른다. 옛 값이 없으면 (0, {}) = 전부 새 탓으로 본다."""
    if not old_vals: return 0, {}, 0, ""
    keep = put_values(copy, old_vals)
    try:
        rc, out = _py(copy, "build.py", name); ov, vi, why = _checks(out)
        return ov, vi, rc, why
    finally:
        for f, text in keep.items():
            with open(os.path.join(copy, f), "w", encoding="utf-8") as h: h.write(text)


def aid_of(name):
    try: text = open(asmpath.ap(name, "_entry.js"), encoding="utf-8").read()
    except OSError: return None
    m = re.search(r'id: "((?:cubo|eq[a-z]+)-\d+-[A-Za-z0-9_]+)"', text)
    return m.group(1) if m else "cubo-1-" + name


def saved_steps(name):
    """화면에 저장된 상태(design-assemblies.js 블록)와 같은 _asm.json → (steps, 문제). 저장 없이 스크립트만 돌려 디스크 파일이 앞서가 있으면 HEAD 의 것을 쓴다."""
    disk = _json(asmpath.ap(name, "_asm.json"), {}).get("steps", [])
    aid = aid_of(name); block = design_block(aid) if aid else None
    if not block: return disk, ""
    p = subprocess.run(["node", "-e", "process.stdout.write(JSON.stringify(eval('('+require('fs').readFileSync(0,'utf8')+')').steps))"], input=block, capture_output=True, text=True, encoding="utf-8")
    shown = json.loads(p.stdout or "[]")
    if not diff_steps(disk, shown): return disk, ""
    g = subprocess.run(["git", "show", "HEAD:" + os.path.relpath(asmpath.ap(name, "_asm.json"), ROOT).replace(os.sep, "/")], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    head = json.loads(g.stdout).get("steps", []) if g.returncode == 0 else []
    if head and not diff_steps(head, shown): return head, ""
    return disk, "저장본(design-assemblies.js)과 같은 _asm.json 이 없어 비교 기준이 없다"


def done_steps(name):
    aid = aid_of(name)
    return userdone.user_done(aid) if aid else set()   # 못 읽으면 SystemExit — 잠금을 모른 채 저장하지 않는다


def mixed_steps(copy, name, saved_steps, old_vals):
    """복사본의 부품 값을 옛 것으로 바꿔 조립 스크립트를 돌려 저장본과 비교 → 다른 번호 목록(빈 목록 = 차이는 전부 부품 탓). 옛 값이 없으면 None."""
    if not old_vals: return None
    keep = put_values(copy, old_vals)
    try:
        src = os.path.join(os.path.dirname(asmpath.ap(name, ".py")).replace(TOOLS, copy), name + ".py")
        rc, out = _py(copy, src)
        if rc: return ["스크립트 오류"]
        return sorted(diff_steps(saved_steps, _json(os.path.join(os.path.dirname(src), name + "_asm.json"), {}).get("steps", [])))
    finally:
        for f, text in keep.items():
            with open(os.path.join(copy, f), "w", encoding="utf-8") as h: h.write(text)


def rest(method, path, body=None):
    env = userdone._env(); url = (env.get("SUPABASE_URL") or env.get("NEXT_PUBLIC_SUPABASE_URL")).rstrip("/"); key = env["SUPABASE_SERVICE_ROLE_KEY"]
    req = urllib.request.Request(url + "/rest/v1/" + path, method=method, data=None if body is None else json.dumps(body).encode("utf-8"),
                                 headers={"apikey": key, "Authorization": "Bearer " + key, "Content-Type": "application/json", "Prefer": "resolution=merge-duplicates,return=representation"})
    return json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8") or "[]")


DESIGN = os.path.join(ROOT, "public", "design-assemblies.js")


def design_block(aid):
    """design-assemblies.js 에서 그 조립도 블록(emit.py 가 바꾸는 범위와 같은 식)."""
    with open(DESIGN, encoding="utf-8") as f: src = f.read()
    m = re.search("  [{]\n      id: [\"']" + re.escape(aid) + "[\"'],.*?\n  [}](?=,?\n(?:  [{]|[]];))", src, re.S)
    return m.group(0) if m else None


def backup(name):
    """✓ 를 풀기 전 백업 → 파일 경로. refs/<이름>/_release_backup/ (release_start 와 같은 자리)."""
    aid = aid_of(name)
    rows = {t: rest("GET", "%s?assembly_id=eq.%s&select=*" % (t, aid)) for t in ("ivs_assembly_status", "ivs_assembly_cams", "ivs_assembly_poses")}
    files = {}
    for suf in ("_asm.json", "_entry.js", "_approved.json", "_checks.json", "_gate.json", "_verify.json"):
        p = asmpath.ap(name, suf)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f: files[suf] = f.read()
    block = design_block(aid)
    if not block: raise SystemExit("❌ %s: design-assemblies.js 에서 블록을 못 찾아 백업할 수 없다 — ✓ 를 풀지 않는다" % name)
    d = os.path.join(TOOLS, "refs", name, "_release_backup"); os.makedirs(d, exist_ok=True)
    path = os.path.join(d, time.strftime("%Y%m%d_%H%M%S") + "_part_change.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"되돌리기": "python part_change.py --되돌리기 " + os.path.relpath(path, TOOLS).replace(os.sep, "/"), "name": name, "assembly_id": aid, "rows": rows, "files": files, "design_block": block}, f, ensure_ascii=False)
    return path


def restore(path):
    """백업대로 ✓ 행·조립도 파일·design-assemblies.js 블록을 되돌린다(📷·❄ 는 건드리지 않았으므로 백업에만 있다)."""
    b = _json(path, None)
    if not b: sys.exit("❌ 백업을 못 읽었다: " + path)
    done = b["rows"]["ivs_assembly_status"]
    if done: rest("POST", "ivs_assembly_status?on_conflict=assembly_id,step", done)
    for suf, text in b["files"].items():
        with open(asmpath.ap(b["name"], suf), "w", encoding="utf-8") as f: f.write(text)
    now = design_block(b["assembly_id"])
    if now and now != b["design_block"]:
        with open(DESIGN, encoding="utf-8") as f: src = f.read()
        with open(DESIGN, "w", encoding="utf-8") as f: f.write(src.replace(now, b["design_block"], 1))
    print("되돌림: %s ✓ %d개·조립도 파일·블록" % (b["name"], len(done)))


def save_one(name, locked):
    """build.py --write. locked(바뀌는 ✓ 번호)가 있으면 백업 → 그 ✓ 만 해제 → 저장, 실패하면 되살린다. 이 해제는 부품 수정 적용(main)에서만 부른다."""
    bk = None; ok = False
    try:
        if locked:
            bk = backup(name)
            gone = rest("DELETE", "ivs_assembly_status?assembly_id=eq.%s&status=eq.done&step=in.(%s)" % (aid_of(name), _ks(locked)))
            userdone._cache.clear()
            print("🔓 %s ✓ %d개 해제(%s번) — 백업 %s" % (name, len(gone), _ks(sorted(r["step"] for r in gone)), bk))
        rc, out = _py(TOOLS, "build.py", name, "--write")
        ok = rc == 0 and "❌ 저장 실패" not in out
        print("%s %s 저장%s" % ("✅" if ok else "❌", name, "" if ok else " 실패\n" + out[-800:]))
    finally:
        if bk and not ok: restore(bk)
    return ok


def _ks(ks):
    return ",".join(map(str, ks)) if ks else "-"


def main(argv):
    if argv[:1] == ["--되돌리기"]: return restore(argv[1])
    if argv[:1] == ["--잠그기"]:   # 확인한 뒤 푼 ✓ 를 다시 잠근다(사용자 지시 2026-12-23), 조립도 파일은 그대로
        done = _json(argv[1], {})["rows"]["ivs_assembly_status"]; rest("POST", "ivs_assembly_status?on_conflict=assembly_id,step", done); return print("🔒 ✓ %d개 다시 잠금" % len(done))
    given = {}; skip = set()
    while "--이전" in argv:
        i = argv.index("--이전"); given.update(old_from_row(argv[i + 1])); argv = argv[:i] + argv[i + 2:]
    while "--제외" in argv:   # 확인만 하고 저장하지 않을 조립도
        i = argv.index("--제외"); skip.update(argv[i + 1].split(",")); argv = argv[:i] + argv[i + 2:]
    apply = "--적용" in argv
    named = [a for a in argv if a != "--적용"]
    with tempfile.TemporaryDirectory(prefix="part_change_", ignore_cleanup_errors=True) as tmp:
        copy = make_copy(tmp)
        code, out = _py(copy, "partlib.py", "--force", "--빌드")
        if code or "⚠ 부품 DB" in out: sys.exit("❌ 부품 DB 를 읽지 못해 확인하지 않았다\n" + out[-600:])
        cur = fingerprints(copy)
        s = load_state()
        s["old"].update(given)
        unknown = [n for n in named if n not in cur]
        if unknown: sys.exit("❌ 부품 DB 상세내역에 없는 이름: " + ", ".join(unknown))
        parts = named or changed(s["fp"], cur)
        targets = users(parts)
        if not named:
            for n, v in s["stale"].items(): targets.setdefault(n, v.get("parts", []))
            if not s["fp"]: print("처음 실행 — 지금 부품 모양을 기준으로 적는다. 이미 바뀐 부품은 이름을 직접 준다.")
        print("바뀐 부품: %s / 확인할 조립도 %d개: %s" % (", ".join(parts) or "없음", len(targets), ", ".join(sorted(targets)) or "-"))
        rows = []
        for name in sorted(targets):
            old, base_why = saved_steps(name)
            new, rc, overlap, viol, why = rebuild(copy, name, old)
            done = done_steps(name)
            if new is None:
                r = {"steps": {}, "locked": [], "reapprove": [], "problems": [why], "apply": False, "failed": True}
            else:
                base = base_checks(copy, name, {p: s["old"][p] for p in targets[name] if p in s["old"]}) if overlap or viol or rc else (0, {})
                r = judge(old, new, done, _json(asmpath.ap(name, "_evidence.json"), {}), rc, overlap, viol, base, why)
                if r["problems"] and rc and why and r["problems"][0] == "빌드 실패": r["problems"][0] = why
            r["done"] = done
            if base_why: r["problems"].append(base_why); r["apply"] = False
            r["why"] = gate(r, mixed_steps(copy, name, old, {p: s["old"][p] for p in targets[name] if p in s["old"]})) if r["apply"] else ""
            rows.append((name, targets[name], r))
            print("  … %s 확인" % name, flush=True)

    print("\n%-14s %-8s %-52s %s" % ("조립도", "번호", "이동한 부품(최대)", "판정"))
    for name, used, r in rows:
        if r.get("failed"): verdict = "❌ 확인 실패 — " + r["problems"][0]
        elif not r["steps"]: verdict = "✅ 그대로(저장본 = 새 부품)"
        elif r["problems"]: verdict = "❌ 문제: " + " / ".join(r["problems"])[:200]
        elif r["why"]: verdict = "❌ 저장 안 함: " + r["why"]
        else: verdict = "○ 문제 0건 — 저장 가능(--적용)" + (" · 🔓 ✓ %s번 해제 예정" % _ks(r["locked"]) if r["locked"] else "")
        print("%-14s %-8s %-52s %s" % (name, "", "부품: " + ", ".join(used), verdict))
        for k, (names, mm, deg) in sorted(r["steps"].items()):
            print("%-14s %-8s %-52s %s" % ("", "%d번" % k, "%s (%.2fmm %.1f°)" % (", ".join(names), mm, deg),
                                          " · ".join(x for x in ("✓ 잠김" if k in r["locked"] else "", "재승인 필요" if k in r["reapprove"] else "") if x)))

    for name, used, r in rows:
        if r["steps"] or r.get("failed") or (name in s["stale"] and r["problems"]):
            s["stale"][name] = {"parts": used, "steps": sorted(r["steps"]), "locked": r["locked"]}
        else: s["stale"].pop(name, None)
    for n in cur:
        if n not in s["fp"] or n in parts: s["fp"][n] = cur[n]
    for n in [n for n in s["fp"] if n not in cur]: del s["fp"][n]
    used_parts = {p for v in s["stale"].values() for p in v["parts"]} | set(changed(s["fp"], cur))   # 아직 처리 안 한 부품의 옛 값도 둔다
    s["old"] = {n: v for n, v in s["old"].items() if n in used_parts}
    save_state(s); publish(s["stale"])

    if apply:   # 다른 PC 커밋을 안 받은 옛 파일로는 저장하지 않는다(덮어쓰기 방지)
        behind = subprocess.run(["git", "rev-list", "--count", "HEAD..origin/main"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        if behind not in ("", "0"): print("\n❌ origin/main 보다 %s커밋 뒤 — 저장·✓ 해제를 하지 않는다. 합친 뒤 다시 돌린다." % behind); apply = False; rows = []
    if apply:
        for name, used, r in rows:
            if not r["apply"] or r["why"]: continue
            if name in skip: print("– %s: --제외 라 저장하지 않는다" % name); continue
            userdone._cache.clear()   # 저장 직전에 ✓ 를 DB 에서 다시 읽는다
            if done_steps(name) != r["done"]: print("⚠ %s: 확인하는 동안 ✓ 가 바뀌어 저장하지 않는다" % name); continue
            save_one(name, r["locked"])
    else:
        print("\n미리보기 — 조립도는 저장하지 않았다. 옛 좌표 조립도 %d개(설계 화면 하단 '부품 바뀜' 칩)." % len(load_state()["stale"]))


if __name__ == "__main__":
    main(sys.argv[1:])
