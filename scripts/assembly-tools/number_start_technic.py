# 프로보 테크닉 전용 사본 — number_start.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# 번호 시작 도우미 — 05 조립 과정에서 번호 하나를 시작할 때 매번 손으로 하던 준비를 대신한다.
#   python number_start_technic.py <이름> <번호>
# 하는 일: ① 읽기 표(<이름>_read.json)에 그 번호 칸을 만들고 '부품'을 03 에서 적은 "▣ 사용 부품" 으로 채운다(이미 있으면 건드리지 않는다)
#          ② <이름>_rules.json 의 strict·orient_check·placecheck 를 켠다 ③ 그 번호의 파일 상태와 창고·✓ 상태를 보여 주고 다음에 할 일을 순서대로 적는다.
# 하지 않는 일: 방향·격자·자세 같은 판단은 하지 않는다(그림을 읽는 사람이 한다). axes 파일은 만들지 않는다(0 값이 진짜로 오해되는 것을 막으려고).
import asmpath  # 조립도 파일 자리(프로보테크닉/조립도/<권>/<이름>/) 연결
import json, os, re, sys
from xformlib_technic import xform_at
sys.stdout.reconfigure(encoding="utf-8")
here = os.path.dirname(os.path.abspath(__file__))
name, k = sys.argv[1], int(sys.argv[2]); NN = "%02d" % k
# ── 한화면 순서와 상황 색인: 3_번호하나.md 의 <!-- 한화면 --> 블록과 4_막힐때.md 의 <!-- 상황색인 --> 블록을 그대로 보여 준다(원본은 그 두 문서 — 여기에 다시 적지 않는다)
#    번호마다 읽는 것은 이 두 블록이고, 단계별 할 일은 3_번호하나.md 본문이다. `python number_start_technic.py <이름> <번호> --색인` 은 두 블록만 보여 주고 끝낸다(막혔을 때 다시 볼 때).
def _flow():
    try:
        import eqlib, brands; _kd = (brands.NEW[brands.brand_of(name)][0] if brands.brand_of(name) else ("EQ" if name[:3] in eqlib.EQ else "프로보 테크닉"))   # EQ로봇 조립도(eqlib.EQ 접두어)는 EQ/규칙 문서를 보여 준다(큐보 이름은 그대로)
        rd = os.path.join(here, _kd, "규칙")
        for fn, mk, title in (("3_번호하나.md", "한화면", "번호 하나 — 늘 지킬 것·1~9단계 (단계별 할 일은 " + _kd + "/규칙/3_번호하나.md)"), ("4_막힐때.md", "상황색인", "상황 색인 (막히거나 책과 다르면 증상을 찾아 그 규칙만 연다 — " + _kd + "/규칙/4_막힐때.md)")):
            if mk == "상황색인" and "--색인" not in sys.argv: print("═══ 막히면: python number_start_technic.py %s %d --색인 (상황 색인) ═══" % (name, k)); continue
            t = open(os.path.join(rd, fn), encoding="utf-8").read()
            print("═══ %s ═══" % title); print(t[t.index("<!-- %s -->" % mk) + len("<!-- %s -->" % mk):t.index("<!-- /%s -->" % mk)].strip()); print()
    except Exception as e_: print("⚠ 한화면·상황 색인을 못 읽음(규칙 폴더의 3_번호하나.md·4_막힐때.md 를 직접 연다):", e_)
try:   # 큐보에서 바뀐 규칙·공용 도구를 맨 위에(cubo_changes.py — 큐보 조립도나 바뀐 것이 없으면 아무것도 안 나온다, 막지 않음)
    import cubo_changes as _cc; _cr = _cc.report(name)
    if _cr: print(_cr + chr(10))
except Exception as _e_: print("⚠ 큐보 변경 확인 실패:", _e_)
_flow()
if "--색인" in sys.argv: sys.exit(0)
try:   # 옛 구멍 번호(hN_M) 자동 변환(사용자 지시 2026-11-15): 부품 DB 번호로 바뀌기 전에 만든 조립도는 스크립트가 KeyError 로 멈춘다 — 차시를 시작하면 백업하고 같은 위치의 새 번호로 바꾼다. 막지 않는다.
    import convert_hole_ids_technic as _ch
    if _ch.needs(asmpath.resolve(name + ".py")):
        _k0, _dn, _er, _bk = _ch.auto(name); _left = _ch.needs(asmpath.resolve(name + ".py"))
        print("═══ 옛 구멍 번호 자동 변환 ═══"); print("  옛 번호 %d곳 중 %d곳을 같은 위치의 새 번호로 바꿨다(백업: %s)" % (_k0, _dn, os.path.relpath(_bk, here) if os.path.isabs(_bk) else _bk))
        if _er or _left: print("  ⚠ 아직 남은 옛 번호 %d곳 — 스크립트가 멈추는 곳: %s" % (_left, _er or "없음(실행 안 되는 줄에만 남음)")); print("    그 줄의 번호를 부품 DB 번호로 손으로 바꾼다(같은 구멍 찾기: python convert_hole_ids_technic.py %s 가 못 정한 줄을 보여 준다, 구멍 위치는 pegprobe·get_part_connectors)" % name)
        else: print("  ✅ 스크립트가 끝까지 돈다")
    _fm = _ch.format_lines(asmpath.resolve(name + ".py"))   # 형식 문자열("h%d_%d" % …)로 만든 옛 번호는 글자 검사로 안 잡힌다 — 줄 번호만 알린다
    if _fm: print("⚠ 옛 구멍 번호를 형식 문자열로 만드는 줄 %d곳(줄 번호: %s) — 새 번호는 h 숫자 하나다. 그 줄이 부품 DB 번호(get_part_connectors)와 맞는지 보고, 안 맞으면 실행할 때 KeyError 가 난다(첫 줄: %s)" % (len(_fm), ", ".join(str(l_) for l_, _ in _fm[:12]) + (" …" if len(_fm) > 12 else ""), _fm[0][1]))
except Exception as _e_: print("⚠ 구멍 번호 변환 필요 여부를 못 봤다 — python convert_hole_ids_technic.py %s 로 직접 본다: %s" % (name, str(_e_)[:100]))
# 지금까지 작업한 번호(build 가 이 번호까지만 막는다 — 규칙 A1: 05 번호별 조립 문제만 뒤 번호를 세지 않는다. 03·04 정리는 만든 번호 전부 끝나 있어야 한다). 시작 때(release_start) 0 으로 되돌아간다.
try:
    import json as _wj; _wf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "refs", name, "_worked_upto.json"); os.makedirs(os.path.dirname(_wf), exist_ok=True)
    _wp = _wj.load(open(_wf, encoding="utf-8")).get("upto", 0) if os.path.exists(_wf) else 0
    if _wp == 0:   # 이 조립도 작업이 아직 시작 전(작업 범위 0) = 시작 환경: 📷·❄·✓ 를 백업하고 모두 푼다(규칙 00-1, 사용자 지시 2026-11-15 "시작하기 전에 자동으로"). 작업 도중(범위>0)에는 안 돈다
        import subprocess as _sp; _rr = _sp.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "release_start_technic.py"), name], capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        print("═══ 시작 환경 자동 실행(규칙 00-1: 📷·❄·✓ 백업 후 풀기) ═══"); [print("  " + _l) for _l in (_rr.stdout or _rr.stderr).splitlines()]
    if k > _wp: _wj.dump({"upto": k}, open(_wf, "w", encoding="utf-8"))
except Exception: pass
try:   # 조립도 파일 수정 게이트(ladder-gate.js)가 보는 도장: 이 번호 시작(앞 번호 기록 읽기)을 했다는 표시, 90분 유효(2026-11-11 사용자 지시 — 앞 번호 기록을 안 쓰고 눈대중으로 고친 사고)
    import json as _j, time as _t; _r = os.path.normpath(os.path.join(here, "..", "..")); _j.dump({"name": name, "step": k, "ts": int(_t.time() * 1000)}, open(os.path.join(_r, ".claude", "number_start_stamp.json"), "w", encoding="utf-8"))
except Exception: pass
CONT = "--연속" in sys.argv   # 반자동 연속 진행(사용자 지시 2026-10-14): 앞 과정 미완이어도 막지 않고 표시만 하고 계속한다. 표시는 <이름>_flags.json 에 쌓여 마지막 검토 목록이 된다.
def load(p, default):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default
def save(p, d): json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ── 이번 번호에서 조심할 것(사용자 지시 2026-10-14 "정보를 모르는 게 아니라 사용을 안 한다") — mistake_types_technic.json(요청차이 분석)의 반복 실수 유형과, 이 번호의 부품·위치에 맞는 경고를 맨 앞에 보여 준다.
def _warn():
    try:
        types = load(os.path.join(here, "mistake_types_technic.json"), [])
        a_ = load(os.path.join(here, name + "_asm.json"), {"steps": []})["steps"]
        cur = a_[k - 1] if 1 <= k <= len(a_) else {}
        names = [p_.get("n", "") for p_ in (cur.get("parts") or [])]
        print("═══ 이번 번호에서 조심할 것 — 요청차이에서 반복된 실수 유형(건수는 대략) ═══")
        for t_ in types: print("  · %s (%s건) → %s" % (t_["제목"], t_["건수"], t_["경고"]))
        sit = []
        if any("프레임" in n_ for n_ in names): sit.append("판(프레임)이 이번 번호에 들어온다 → 격자는 holefit 로 측정한다(눈대중 금지). 막히면 infer_grid.")
        ps = load(os.path.join(here, "user_diffs_technic", "pose_stats.json"), {})   # collect_diffs_technic.py 가 사용자의 ❄ 수정 저장에서 자동으로 만든 통계 — 고치고 다시 돌릴 때마다 갱신된다
        for n_ in sorted(set(names)):
            s_ = (ps.get("자세") or {}).get(n_)
            if s_: sit.append("%s: 지금까지 %d건 중 %d건(%d%%)을 사용자가 자세를 고쳤다(돌린 각도 %s) → 방향 근거를 책 그림에서 먼저 읽고 놓은 뒤 좌표로 대조한다. (통계 %s)" % (n_, s_["비교"], s_["고침"], 100 * s_["고침"] // max(1, s_["비교"]), ", ".join("%d°×%d" % (a_, c_) for a_, c_ in s_["각도"][:3]), ps.get("만든때", "?")))
        _vf = load(os.path.join(here, name + "_verify.json"), {}); _unv = [i_ for i_ in range(1, k) if i_ <= len(a_) and (a_[i_ - 1].get("parts")) and str(i_) not in _vf]
        if _unv: sit.append("❌ 앞 번호 %s 는 verify_step_technic.py 점검 기록이 없다(왼쪽 점검 칩이 회색) → python verify_step_technic.py %s <번호> 로 채우고, 끝낸 번호는 화면 칩을 읽어 보고한다(규칙 0번 다-3)" % (", ".join(map(str, _unv)), name))
        if k > 1: sit.append("앞 번호(%d번)까지 만든 모델과 바로 뒤 번호의 책 그림에서 먼저 읽는다 — 책 한 장만 보고 정하지 않는다." % (k - 1))
        sit.append("사용자가 저장한 ❄·📷 기록이 있으면 그 값이 기준이다(덮어쓰지 않는다).")
        print("  이번 번호(%d번)에 해당하는 것:" % k)
        for s_ in sit: print("   ▸ " + s_)
        if CONT: print("  (--연속 모드: 앞 번호의 증거·점검 미완은 막지 않고 표시만 한다(표시는 %s_flags.json 에 쌓인다). 02·03·04 미완은 --연속 이어도 막는다)" % name)
    except Exception as ex_:
        print("  (실수 유형 경고를 읽지 못했다: %s — 번호 시작은 계속한다)" % ex_)

# ── 세션 시작 체크(사용자 지시 2026-10-13 "다시 시작하면 개발서버와 로그인을 체크해서 먼저 요청") — 번호 작업·계산에 들어가기 전에 이 블록을 읽고, ❌ 는 사용자에게 먼저 요청한다.
def _session_check():
    import urllib.request
    up = None
    import pcenv; up = pcenv.dev_port()   # PC 마다 포트가 다르다 — launch.json 들과 기본 후보를 열어 보고 발명교실 화면인 쪽을 쓴다(pcenv.py)
    root = os.path.abspath(os.path.join(here, "..", ".."))
    env = os.path.join(root, ".env.local"); envtxt = open(env, encoding="utf-8").read() if os.path.exists(env) else ""
    keys = all(k_ in envtxt for k_ in ("SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY"))
    db = None
    if keys:
        try:
            import userdone_technic as userdone; _m = re.search(r'''Asm\(["']([^"']+)["']''', open(os.path.join(here, name + ".py"), encoding="utf-8").read()) if os.path.exists(os.path.join(here, name + ".py")) else None
            _m = _m or re.search(r'id: "([^"]+)"', open(asmpath.ap(name, "_entry.js"), encoding="utf-8").read())
            db = sorted(userdone.user_done(_m.group(1)) or ())
        except (SystemExit, Exception) : db = None
    print("═══ 세션 시작 체크 (번호 작업 전에 읽는다) ═══")
    # 화면 하단 규칙 바(칩)가 보여 주는 상시 감시를 먼저 점검한다(사용자 지시 2026-11-09): 훅 연결·설치 표시·이 세션에서 실제로 도는지
    try:
        import json as _j, time as _t, subprocess as _sp
        _rs = _j.load(open(os.path.join(root, "public", "_rule_status.json"), encoding="utf-8"))
        _cfg = open(os.path.join(root, ".claude", "settings.json"), encoding="utf-8").read() if os.path.exists(os.path.join(root, ".claude", "settings.json")) else ""
        _miss = [n_ for n_ in ("ladder-gate.js", "autocheck_technic.py", "scope_guard.py", "finish_guard.py") if n_ not in _cfg]
        if _miss or "autocheckHook" not in _rs:
            pass   # 설정을 자동으로 바꾸지 않는다(감독 지시 2026-12-23) — 알리기만
            print("  ⚠ 감시 칩: 훅 연결/설치 표시가 빠졌다(빠진 것: %s) — 감독에게 보고" % (", ".join(_miss) or "설치 표시"))
        _age = (_t.time() * 1000 - _rs.get("autocheckAlive_technic", {}).get("ts", 0)) / 60000
        print("  %s 감시 칩: 상시검사 훅 %s" % ("✅" if _age < 30 else "⚠", ("동작 확인(%d분 전)" % _age) if _age < 30 else "이 세션에서 도는 흔적 없음 — 이 세션을 invent_school 폴더에서 시작하지 않았거나 첫 호출이다(한 번 더 돌려 보고, 그래도 없으면 invent_school 폴더에서 새 세션을 연다)"))
    except Exception as _e: print("  ⚠ 감시 칩 점검 실패:", _e)
    try:   # 빌드 쓰기 오류 기록(asmpath 가 파일 잠김으로 쓰기가 막힐 때 .open_retry.log 에 남긴다, 사용자 지시 2026-11-15) — 기록이 있으면 미루지 말고 지금 원인을 보고 고친다
        import rule_status as _rs; _rs.sync_writelock()
        _mine = _rs.lock_lines("technic")   # 자기 브랜드 기록만(사용자 2026-12-26)
        _ls = [l for l in _mine if "[시작]" in l]
        if _ls:
            _fail = sum(1 for l in _mine if "[끝내 실패]" in l)
            print("  ⚠ 빌드 쓰기 잠김 기록 %d건(끝내 실패 %d건) — 마지막: %s" % (len(_ls), _fail, _ls[-1][:200]))
            print("     → 미루지 말고 지금 .open_retry.log 의 잡은 프로세스·스냅샷 차이를 읽고 원인을 고친 뒤, 고쳤으면 로그를 비운다(: > .open_retry.log)")
        else: print("  ✅ 빌드 쓰기 잠김 기록 없음")
    except Exception as _e: print("  ⚠ 쓰기 잠김 기록 점검 실패:", _e)

    print("  %s 개발 서버: %s" % ("✅" if up else "❌", ("localhost:%d 응답" % up) if up else "응답 없음 → 서버를 켠다(preview_start invent-school-dev, 어느 포트든 상관없음)"))
    print("  %s .env.local(SUPABASE 키): %s" % ("✅" if keys else "❌", "있음" if keys else "없음 → 사용자에게 달라고 한다(CLAUDE.md)"))
    print("  %s DB 읽기(사용자 ✓): %s" % ("✅" if db is not None else "❌", ("읽음 — ✓ 번호 %s" % db) if db is not None else "못 읽음 → ✓ 확인은 통과시키지 않는다(키를 한 줄로 요청하고, 키 없이 되는 작업은 계속한다 — 큐보 부품결합규칙.md B6)"))
    print("  ⚠ 로그인: 스크립트가 확인할 수 없다 — 안 돼 있으면 한 줄로 알리고, 로그인이 필요 없는 작업은 계속한다(J5)")
    print("  ⚠ 읽을 것: 맨 위 한화면 순서·상황 색인 → 큐보(EQ 는 EQ)/조립도/<권>권/<이름>/진행기록.md → user_diffs_technic/요청차이.md (지킬 규칙 3개를 첫 보고 한 줄에. 규칙 파일 전체는 조립도를 시작할 때 한 번)")
    return up
_SERVER = _session_check()
_warn()

# ── 알고 있는 정보 리마인드(사용자 지시 2026-10-13 "새 번호에 들어가면 이미지 작업부터 하지 말고, 이미 알고 있는 정보를 먼저 파악하자" — 드롭체커 28번) ──
# 이미지 작업(격자·모서리·홀라인) 전에 앞 번호까지 만든 것·쓴 부품·남은 부품·사용자가 바로잡은 것을 먼저 보여 준다. 읽기만 하고 아무것도 쓰지 않는다. 못 읽어도 번호 시작은 막지 않는다.
def _remind():
    try:   # 다른 조립도에서 같은 부품이 새로 들어간 번호의 이미지 작업(격자·카메라·그림·풀이)을 먼저 본다(D15)
        import similar_steps_technic as _ss
        print("═══ 이전 조립도에서 같은 부품이 들어간 번호 — 격자·카메라·그림을 먼저 참고한다 (%s %d번, D15) ═══" % (name, k)); _ss.show(name, k, limit=3); print("  (최근 3개만 — 전체: python similar_steps_technic.py %s %d)" % (name, k))
    except Exception as _e_: print("(참고 번호 검색 실패: %s)" % str(_e_)[:80])
    try:
        print("═══ 이미 알고 있는 정보 — 이미지 작업 전에 읽는다 (%s %d번) ═══" % (name, k))
        a_ = load(os.path.join(here, name + "_asm.json"), {"steps": []})["steps"]; import asmpath as _ap1; lst = _ap1.list_counts(name)
        # ① 쓴 부품 / 남은 부품 (LIST 대비, 앞 번호까지)
        used = {}
        for st_ in a_[:k - 1]:
            for pt_ in st_.get("parts", []): used[pt_.get("n")] = used.get(pt_.get("n"), 0) + 1
        left = {n_: c_ - used.get(n_, 0) for n_, c_ in lst.items() if n_ != "리모컨" and c_ - used.get(n_, 0) > 0}   # 리모컨은 조립도에 넣지 않는다(사용자 지시 2026-10-14)
        print("  ① 앞 번호(%d번)까지 쓴 부품 %d개 / 남은 부품(LIST 대비): %s" % (k - 1, sum(used.values()), ", ".join("%s %d" % (n_, c_) for n_, c_ in left.items()) or "없음"))
        # ② 앞 번호 읽기 표 — 놓은 방법·열린 사항(정정·확인 대기)
        rd = load(os.path.join(here, name + "_read.json"), {})
        for j_ in (k - 1, k - 2):
            e_ = rd.get(str(j_)) or {}
            if e_: print("  ② %d번 읽기 표 — 부품방향: %s" % (j_, str(e_.get("부품방향", ""))[:260].replace(chr(10), " "))); print("       열린 사항·정정: %s" % (" / ".join(x_ for x_ in str(e_.get("판단과정", "")).split("★") [1:])[:260] or "없음"))
        # ③ 앞 번호 코드가 정한 짝·창고 (history·slot)
        prev = a_[k - 2] if 1 < k <= len(a_) else {}
        print("  ③ 앞 번호 창고 %s · 이번 번호 창고 %s | 앞 번호 history: %s" % (prev.get("slot"), (a_[k - 1].get("slot") if k <= len(a_) else "?"), str(prev.get("history", ""))[:120] or "-"))
        # ④ 사용자가 바로잡은 최근 항목(같은 실수 반복 금지)
        dif = os.path.join(here, "user_diffs_technic", "요청차이.md")
        if os.path.exists(dif):
            heads = [l_.strip() for l_ in open(dif, encoding="utf-8").read().splitlines() if l_.startswith("## ")][-4:]
            print("  ④ 사용자가 최근 바로잡은 것(user_diffs_technic/요청차이.md 끝 4개):"); [print("       " + h_[:110]) for h_ in heads]
        print("  ⑤ 놓을 자리는 모델로 먼저 좁힌다: python pegprobe_technic.py %s 빈구멍 <칸> <줄> · 위돌기 · 빈돌기 <부품> — 그다음에 책 그림으로 후보 중 어느 것인지 가린다(이미지 격자는 카메라·화면 비교용)." % name)
        _pf = os.path.join(here, "refs", name, "fits", "%02d_P.json" % (k - 1))
        if os.path.exists(_pf): print("  ⑥ 앞 번호 %d 에 판 격자가 있다 — 이번 번호에서 판이 가려졌으면 C3 사다리 ③(plate_match)부터 쓴다" % (k - 1))
        if k > 1: print("  ⑦ 격자·카메라는 앞 번호 모델로 먼저 푼다: C3 ⓪(anchor_pnp)")
    except Exception as ex_:
        print("  (리마인드를 읽지 못했다: %s — 번호 시작은 계속한다)" % ex_)
_remind()
asm = load(os.path.join(here, name + "_asm.json"), {"steps": []})["steps"]
if not 1 <= k <= len(asm): sys.exit("❌ %s 에 %d번이 없다(번호 %d개). 먼저 01 번호 등록을 한다." % (name, k, len(asm)))
st = asm[k - 1]; note = st.get("note", "")
m = re.search(r"▣ 사용 부품:\s*(.*)", note); used = m.group(1).strip() if m else ""
def strip_paren(t):   # "리벳 2 (그림 옆 (2)), 축 1 (추정)" → "리벳 2, 축 1"
    keep = sorted((n for n in asmpath.list_counts(name) if "(" in n), key=len, reverse=True)   # 이름에 괄호가 있는 부품은 지우지 않는다(build_technic.py 와 같게)
    for i, n in enumerate(keep): t = t.replace(n, "@@%d@@" % i)
    prev = None
    while prev != t: prev, t = t, re.sub(r"\s*\([^()]*\)", "", t)
    for i, n in enumerate(keep): t = t.replace("@@%d@@" % i, n)
    return t
parts = "" if (not used or used.startswith("없음")) else ", ".join(x.strip() for x in strip_paren(used).split(",") if x.strip())

# ⓪ 앞 과정 점검(사용자 지시 2026-10-12 "앞순서에 안한게 있으면 하고 넘어가야 하게끔") — 02·03·04 와 앞 번호 확인이 끝나지 않았으면 여기서 멈춘다.
#    읽기 표·규칙 파일도 만들지 않고, 격자·구멍 점 같은 번호 작업은 시작할 수 없다. 끝낸 뒤 다시 돌린다.
_gate = []
try: _act0 = open(os.path.join(here, ".active_assembly"), encoding="utf-8").read().strip()
except Exception: _act0 = ""
if _act0 != name: _gate.append(("00-1 시작 절차", "이 조립도(%s)로 시작 절차를 안 했다(작업 중 조립도: %s) — 📷·❄·✓ 가 안 풀렸고 끝까지 가 지킴이도 이 조립도를 모른다" % (name, _act0 or "없음"), "묻지 말고 python handoff.py %s --아이디 <계정> --시작 부터 돌린다(규칙 00-1 — 확인만 하는 작업이어도 같다)" % name))
def _cut(l, n=15): return "%s%s" % (l[:n], " … 총 %d개" % len(l) if len(l) > n else "")   # 게이트 메시지가 앞 n개만 보이면 전체 개수를 모르니 개수를 붙인다
_R0 = os.path.join(here, "refs", name)
_miss_img = [i for i in range(0, len(asm) + 1) if i and not os.path.exists(os.path.join(_R0, "%02d.jpg" % i))]
if not os.path.exists(os.path.join(_R0, "00.jpg")): _miss_img.insert(0, 0)
if _miss_img: _gate.append(("02 이미지 자르기", "책 그림이 없는 번호: %s" % _cut(_miss_img, 12), "refs_make_technic.py 로 만든다(02)"))
if not os.path.exists(os.path.join(_R0, "00_1.jpg")): _gate.append(("02 완성품 방향선 그림", "완성 사진과 한 세트인 방향선 그림(refs/%s/00_1.jpg)이 없다" % name, "규칙 파일 P2 3-2 로 만들어 올린다(앞 +Z · 뒤 −Z · 위 +Y · 왼쪽 +X · 오른쪽 −X, 추정으로 표시하고 멈추지 않는다 — 확인은 마지막 보고) — 규칙 파일 A10"))
_miss_used = [i for i, s in enumerate(asm, 1) if "▣ 사용 부품:" not in (s.get("note") or "")]
if _miss_used: _gate.append(("03 부품 체크", "▣ 사용 부품이 없는 번호: %s" % _cut(_miss_used), "번호별 사용 부품을 적고 LIST 와 대조한다(03 B)"))
# 03 부품 정리 합계 점검(큐보 부품결합규칙.md A2, 2026-11-02): 번호별 ▣ 사용 부품 합계가 교재 LIST 와 부품별로 같아야 번호를 시작한다. 이미 만든 조립도가 갑자기 막히지 않게 <이름>_rules.json 에 "parts_sum": true 를 켠 조립도만 막는다.
if load(os.path.join(here, name + "_rules.json"), {}).get("parts_sum") and not _miss_used:
    import collections as _co
    import asmpath as _ap0; _lst0 = _ap0.list_counts(name); _tot0 = _co.Counter()   # LIST + 관리자 확정 수량(qtyOverride)
    for _s0 in asm:
        _m0 = re.search(r"▣ 사용 부품:\s*(.*)", _s0.get("note") or "")
        for _p0 in strip_paren(_m0.group(1)).split(","):
            _mm0 = re.match(r"\s*(.+?)\s+(\d+)\s*$", _p0)
            if _mm0: _tot0[_mm0.group(1).strip()] += int(_mm0.group(2))
    _bad0 = {n_: (_tot0.get(n_, 0), c_) for n_, c_ in _lst0.items() if n_ != "리모컨" and _tot0.get(n_, 0) != c_}
    _bad0.update({n_: (c_, _lst0.get(n_, 0)) for n_, c_ in _tot0.items() if n_ not in _lst0})
    if _bad0: print("⚠ 03 부품 정리(합계) 1차 — 교재 LIST 와 다름 (부품: 사용합/LIST): %s — 진행기록.md 메모 확인, 번호 작업 때 수정·보완(숫자를 맞추려고 고치지 않는다, A2)" % ", ".join("%s %d/%d" % (n_, u_, c_) for n_, (u_, c_) in list(_bad0.items())[:10]))
_miss_slot = [i for i, s in enumerate(asm, 1) if s.get("slot") is None]
_miss_hist = [i for i in range(2, len(asm) + 1) if asm[i - 1].get("slot") is not None and asm[i - 2].get("slot") is not None and asm[i - 1]["slot"] != asm[i - 2]["slot"] and not asm[i - 1].get("history")]
if _miss_slot: _gate.append(("04 창고 정리", "창고(slot)가 없는 번호: %s" % _cut(_miss_slot), "번호마다 slot·history 를 적는다(04) — 스크립트를 고쳤으면 python %s.py 로 asm 을 다시 만든다" % name))
if _miss_hist: _gate.append(("04 창고 정리", "창고가 바뀌는데 history 가 없는 번호: %s" % _cut(_miss_hist), "history 글을 적는다(04)"))
# 04 창고 정리 판정(hidecheck_technic.py 의 네 판정 — 2026-12-09 battlebike: slot·history 만 보고 hideMade 가 비어 있어도 번호 작업이 시작됐다 / 2026-12-11 재작업이 뒤 번호 hideMade 를 지웠는데 안 만든 번호라 통과).
# ① 이미 만든 번호(이 번호를 시작하기 전 _worked_upto 이하)는 세 판정(stray_prev·stray_loc·stray_copy)으로, ② 안 만든 번호는 끝 번호까지 plan_missing 으로 본다(안 만든 번호는 moveMade 가 아직 없어 세 판정이 오탐이라 plan_missing 이 대신한다).
# 멈췄다 다시 시작해도 매번 끝 번호까지 확인해 빠진 것부터 마무리한다. 오탐을 hideMade 로 숨기지 않는다.
try:
    import hidecheck_technic as _hc
    _hu = _wp if isinstance(globals().get("_wp"), int) else 0
    _hb = sorted({k_ for k_, *_r in _hc.stray_prev(asm) + _hc.stray_loc(asm) + _hc.stray_copy(asm) if k_ <= _hu})
    if _hb: _gate.append(("04 창고 정리(hidecheck)", "이미 만든 번호(%d번까지) 중 앞 창고 부품이 hideMade 로 숨겨지지 않았거나 다른 창고 부품이 보이는 번호: %s" % (_hu, _cut(_hb)), "그 번호의 hideMade 를 책 그림에 나오는 부품만 남게 채운다 — python hidecheck_technic.py %s 가 0 이 될 때까지" % name))
    _hm = _hc.plan_missing(asm, _hu)
    if _hm: _gate.append(("04 창고 정리(끝 번호까지)", "안 만든 번호(%d~%d번) 중 앞 창고 번호가 hideMade·showMade 어디에도 없는 번호 %d개: %s" % (_hu + 1, len(asm), len(_hm), _cut(["%d번(앞 %d개)" % (k_, len(v_)) for k_, v_ in _hm], 10)), "책 그림을 보고 그 번호 hideMade(안 보이는 앞 창고 번호) 또는 showMade(합쳐서 보이는 번호)를 채운다 — python hidecheck_technic.py %s 가 0 이 될 때까지(재작업으로 지웠으면 다시 시작 전에 끝 번호까지 채운다)" % name))
except Exception as _e_: print("⚠ hidecheck 판정을 못 읽음:", str(_e_)[:80])
# 앞 번호까지의 그림이 DB 에 다 올라갔는지(큐보 부품결합규칙.md B5·I1, dbimgcheck_technic.py): "이미지 작업이 DB 에 올라가 화면에 보이는 것"이 규칙을 순서대로 지킨 증거다. <이름>_rules.json 에 "img_db": true 를 켠 조립도만 막는다. DB 를 못 읽으면 막지 않고 알린다.
if k > 1 and load(os.path.join(here, name + "_rules.json"), {}).get("img_db"):
    import subprocess
    _r0 = subprocess.run([sys.executable, os.path.join(here, "dbimgcheck_technic.py"), name] + [str(i) for i in range(0, k)], capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    _l0 = [l for l in _r0.stdout.splitlines() if l.startswith("❌ 안 올림")]
    if _l0 and "없음" not in _l0[0]: _gate.append(("앞 번호 그림 DB 업로드", _l0[0].replace("❌ 안 올림(로컬에만 있음): ", "DB 에 없는 그림: "), "python dbimgcheck_technic.py %s 로 확인하고 refs_upload 로 올린 뒤 화면에서 🖼 로 확인한다(큐보 부품결합규칙.md I1)" % name))
    elif _r0.returncode not in (0, 1) or not _r0.stdout.startswith("조립도"): print("⚠ DB 그림 비교를 못 했다: %s" % (_r0.stdout + _r0.stderr).strip()[:120])
# 앞 번호가 번호 하나 순서(큐보 부품결합규칙.md 0절 1~9단계)의 9단계까지 끝났는지: 읽기 표 '단계' 가 9 미만이면 아직 작업 중이라 다음 번호를 시작하지 않는다.
if k > 1:
    try: _pst = int((load(os.path.join(here, name + "_read.json"), {}).get(str(k - 1)) or {}).get("단계") or 9)
    except Exception: _pst = 9
    if _pst < 9: _gate.append(("앞 번호 %d 작업 순서" % (k - 1), "번호 하나 순서 %d/9단계에서 멈춰 있다" % _pst, "읽기 표 '단계' 를 올려 가며 9단계(끝)까지 한다 — 큐보 부품결합규칙.md 0절"))
# 앞 번호의 필수 산출물(격자·양쪽 홀라인·홀라인 그림·링 대조·카메라·읽기 표·그림DB)이 다 있는지 — 정의는 rulecheck_technic.py 한 곳(D14). 옛 img_set_from(그림 idx 0~5 고정 목록)은 없앴다.
if k > 1 and load(os.path.join(here, name + "_rules.json"), {}).get("holeline_img"):
    try:
        import rulecheck_technic as _rcn
        _pm = _rcn.missing_artifacts(name, k - 1)
        if _pm: _gate.append(("앞 번호 %d 필수 산출물" % (k - 1), "; ".join("%s: %s" % (t_, w_[:100]) for t_, w_ in _pm), "빠진 산출물을 규칙 순서(D14: crop_ticks → holefit → axes_fit → refs_rect → DB 업로드)대로 만든다 — python rulecheck_technic.py %s %d" % (name, k - 1)))
    except Exception as _e_: print("앞 번호 산출물 점검 실패:", str(_e_)[:80])
if k > 1:   # 앞 번호: 사용자 ✓ 또는 지금 내용과 같은 지문의 비교 증거(record_check)가 있어야 다음 번호를 시작한다
    _prev = asm[k - 2]
    # madeNoPart(새 부품 없이 합치기·전선 연결을 만든 번호)는 05_조립 규칙대로 뼈대의 noPart 를 유지한 채 madeNoPart 만 켠다 — noPart 가 같이 있어도 작성된 번호다(2026-12-06: avoider 29번이 28번 때문에 막히던 오판). madeNoPart 없는 순수 뼈대 noPart 는 그대로 '작성 전'.
    _moved_prev = any((q.get("move") or {}).get("at") == k - 1 for s_ in asm[:max(k - 2, 0)] for q in s_.get("parts", [])) or any(str(k - 1) in (q.get("poseAt") or {}) and (q.get("poseAt") or {}).get(str(k - 1)) != (q.get("poseAt") or {}).get(str(k - 2)) for s_ in asm[:max(k - 2, 0)] for q in s_.get("parts", []))   # poseAt 자세 변경 번호도 · 앞 번호 부품에 move.at 을 적어 합치는 번호(formula1 21번) — record_check 와 같은 기준
    if (_prev.get("noPart") and not _prev.get("madeNoPart") and not _moved_prev) or not (_prev.get("parts") or _prev.get("moveMade") or _prev.get("madeNoPart") or _moved_prev): _gate.append(("앞 번호 %d" % (k - 1), "아직 작성 전(부품 없음)", "앞 번호부터 끝낸다 — 번호는 순서대로"))
    else:   # 부품이 있는 번호, 또는 앞 번호 부품을 옮기기만 하는(합치는) 번호
        _ok = False
        try:
            import stepfp_technic as stepfp; _ev = load(os.path.join(here, name + "_evidence.json"), {}).get(str(k - 1))
            _ok = bool(_ev and stepfp.same(_ev, _prev, asm))
        except Exception: pass
        if not _ok:
            try:
                import userdone_technic as userdone; _mid0 = re.search(r'''Asm\(["']([^"']+)["']''', open(os.path.join(here, name + ".py"), encoding="utf-8").read())
                _ok = k - 1 in (userdone.user_done(_mid0.group(1)) or ())
            except (SystemExit, Exception): pass
        if not _ok: _gate.append(("앞 번호 %d" % (k - 1), "사용자 ✓ 도, 지금 내용과 같은 비교 증거(record_check)도 없음", "화면에서 책과 나란히 비교하고 record_check_technic.py 로 증거를 남긴다(05 5-5)"))
if not _SERVER: _gate.append(("세션 시작 체크", "발명교실 개발 서버가 응답하지 않음(launch.json 포트·3178·3177·3179·3000 확인)", "서버를 켜고(preview_start invent-school-dev) 사용자에게 로그인을 요청한다"))
try:   # 규칙 점검(rulecheck_technic.py) — 앞 번호에 규칙 미달(❌)이 있으면 그것부터 해결해야 다음 번호를 시작한다(사용자 지시 2026-10-12: 도망가지 않고 스스로 문제를 찾아 해결)
    import rulecheck_technic as rulecheck; _fb = rulecheck.first_bad(name)
    if _fb and _fb[0] < k:
        for _t, _why in _fb[1]:
            _gate.append(("규칙 점검 %d번" % _fb[0], "%s — %s" % (_t, _why), "python rulecheck_technic.py %s %d 로 해결 방법을 보고 먼저 끝낸다(%s)" % (name, _fb[0], rulecheck.FIX.get(_t.split()[0], "05_조립.md"))))
except Exception as _e:
    _gate.append(("규칙 점검", "rulecheck 를 실행하지 못함: %s" % str(_e)[:80], "python rulecheck_technic.py %s 를 돌려 오류를 본다" % name))
_hard = [g_ for g_ in _gate if g_[0][:2] in ("02", "03", "04")]   # 02 이미지·03 부품정리·04 창고정리는 교재작업 전에 끝내 두는 과정(큐보 부품결합규칙.md 가-1, 사용자 2026-11-07) — --연속 이어도 막는다
if _gate and CONT and not _hard:   # 반자동 연속 진행: 막지 않는다. 미완 항목을 표시해 두고 이 번호를 계속한다(마지막 검토 때 사용자가 위험한 곳부터 본다).
    print("═══ %s %d번 — ⚠ 앞 과정이 안 끝났다(--연속 모드라 막지 않고 표시만 한다) ═══" % (name, k))
    for i, (p, why, how) in enumerate(_gate, 1): print("  %d. [%s] %s\n       → %s" % (i, p, why, how))
    _fp = os.path.join(here, name + "_flags.json"); _fl = load(_fp, {})
    _fl[str(k)] = [{"과정": p, "이유": why, "해결": how} for p, why, how in _gate]; save(_fp, _fl)
    print("  → 표시를 %s_flags.json 에 남겼다. 이 번호를 계속하고, 마지막 검토 목록에 올라간다." % name)
elif _gate:
    print("═══ %s %d번 — ❌ 앞 과정이 끝나지 않았다: 이것부터 하고 넘어간다 ═══" % (name, k))
    for i, (p, why, how) in enumerate(_gate, 1): print("  %d. [%s] %s\n       → %s" % (i, p, why, how))
    sys.exit("(읽기 표·규칙 파일은 만들지 않았다. 위를 끝낸 뒤 다시 돌린다. " + ("02·03·04 항목은 --연속 이어도 막는다 — 그 과정부터 끝낸다)" if _hard else "막지 않고 표시만 하려면 --연속 을 붙인다)"))

# ① 읽기 표 칸
rp =os.path.join(here, name + "_read.json"); rd = load(rp, {})
if str(k) not in rd:
    rd[str(k)] = {"면": "", "링": "", "부품": parts, "대조": "", "방향": "", "부품방향": "", "판단과정": ""}; save(rp, rd); made = "새로 만듦(부품은 03 의 사용 부품으로 채움)"
else: made = "이미 있음(건드리지 않음)"
ent = rd[str(k)]

# ② 규칙 켜기
rlp = os.path.join(here, name + "_rules.json"); rl = load(rlp, {}); ch = False
for f in ("strict", "orient_check", "placecheck"):
    if rl.get(f) is not True: rl[f] = True; ch = True
if ch: save(rlp, rl)
script = os.path.join(here, name + ".py"); has_sc = os.path.exists(script) and "stepchecks.apply" in open(script, encoding="utf-8").read()

# ③ 상태
R = os.path.join(here, "refs", name); fits = os.path.join(R, "fits")
ax = load(os.path.join(R, NN + "_axes.json"), None)
state = [
    ("책 그림 크롭", os.path.exists(os.path.join(R, NN + ".jpg")), "refs/%s/%s.jpg" % (name, NN)),
    ("가위·회전값(_lv.json)", os.path.exists(os.path.join(R, NN + "_lv.json")), "refs/%s/%s_lv.json (crop·angle)" % (name, NN)),
    ("구멍 점(fits)", os.path.isdir(fits) and any(f.startswith(NN + "_") and f.endswith(".json") for f in os.listdir(fits)), "holefit_technic.py → fits/%s_<라벨>.json" % NN),
    ("방향(_axes.json, fit 포함)", bool(ax and ax.get("fit")), "python axes_fit_technic.py %s %d <라벨> <칸수> <줄수> <칸방향> <줄방향>" % (name, k)),
    ("격자 그림(NN_2)", os.path.exists(os.path.join(R, NN + "_2.jpg")), "python refs_rect_technic.py %s %d" % (name, k)),
]
# 그림은 만들자마자 DB 에 올린다(I1) — 이 번호의 그림이 DB 에 다 있는지(없으면 ☐, 올린 뒤 화면을 새로 불러와 🖼 장수를 확인). 점검 도구가 실패하면 ☐ 로 두고 이유를 보여 준다.
import subprocess as _sp
_db = _sp.run([sys.executable, os.path.join(here, "dbimgcheck_technic.py"), name, str(k)], capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
_db_ok = _db.stdout.startswith("조립도") and not any(l.startswith("❌ 안 올림") and "없음" not in l for l in _db.stdout.splitlines())
state.append(("그림 DB 업로드(🖼)", _db_ok, "만든 그림은 바로 올린다: refs_upload(viewer_snippets.md 3) → python dbimgcheck_technic.py %s %d → navigate 로 새로 불러와 🖼 장수 확인(I1·J2)" % (name, k) + ("" if _db.stdout.startswith("조립도") else " — ⚠ 점검 실패: " + (_db.stdout + _db.stderr).strip()[:100])))
print("═══ %s %d번 시작 ═══   (막히면 맨 위 상황 색인에서 증상을 찾는다 — 다시 보기: python number_start_technic.py %s %d --색인)" % (name, k, name, k))
print("교재:", note.split("\n")[0][:80]); print("사용 부품(03):", used or "(적혀 있지 않음 — 03 을 먼저 한다)")
print("읽기 표 %d번 칸: %s" % (k, made)); print("스크립트에 stepchecks.apply:", "있음" if has_sc else "❌ 없음 — 넣지 않으면 --write 가 거부된다")
slot = st.get("slot"); pslot = asm[k - 2].get("slot") if k > 1 else None
print("창고: " + ("아직 정하지 않음 — 04 로 먼저 정한다" if slot is None else "이번 %s / 앞 번호 %s" % (slot, pslot) + ("  → 창고가 바뀌므로 history 글이 필요하다(04)" if k > 1 and slot != pslot else "")))
mid = re.search(r'''Asm\(["']([^"']+)["']''', open(script, encoding="utf-8").read()) if os.path.exists(script) else None
if not mid:   # 스카이·EQ 처럼 start() 로 시작하는 조립도는 항목 파일(_entry.js)의 id
    try: mid = re.search(r'id: "([^"]+)"', open(asmpath.ap(name, "_entry.js"), encoding="utf-8").read())
    except Exception: mid = None
try:
    import userdone_technic as userdone; done = userdone.user_done(mid.group(1)) if mid else None
except SystemExit as e: done = None; print("(사용자 ✓ 목록을 읽지 못함 — 이 번호가 ✓ 인지 화면에서 먼저 본다)")
if done and k in done: print("✅ 이 번호는 사용자가 ✓ 완료로 표시했다 — 내용을 바꾸지 않는다")
# 사용자가 이 번호에 남긴 기록(❄ 모습 기록·📷 카메라)을 먼저 읽는다 — 사용자가 이미 고친 부품은 코드 값보다 사용자 값이 기준이다(사용자 기록 분석 2026-10-12: 자세를 고친 부품은 부시·메인보드·판 묶음에 몰려 있었다).
def _rest(path):
    import urllib.request, userdone_technic as userdone
    env = userdone._env(); url = (env.get("SUPABASE_URL") or env.get("NEXT_PUBLIC_SUPABASE_URL")).rstrip("/"); key = env["SUPABASE_SERVICE_ROLE_KEY"]
    return json.loads(urllib.request.urlopen(urllib.request.Request(url + "/rest/v1/" + path, headers={"apikey": key, "Authorization": "Bearer " + key}), timeout=20).read().decode("utf-8"))
def _R(r):
    import numpy as np
    a, b, c = np.radians(r); Rx = np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]); Ry = np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]]); Rz = np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]])
    return Rz @ Ry @ Rx
try:
    import numpy as np, math
    if not mid: raise ValueError("조립도 id 를 스크립트에서 못 찾음")
    prow = _rest("ivs_assembly_poses?select=poses&assembly_id=eq.%s&step=eq.%d" % (mid.group(1), k)); crow = _rest("ivs_assembly_cams?select=cam&assembly_id=eq.%s&step=eq.%d" % (mid.group(1), k))
    dfn = load(os.path.join(here, name + "_def.json"), {}); xf = xform_at(dfn, k); M = np.array(xf["m"], float) if xf else np.eye(3)
    cnt, code = {}, {}
    for si, st2 in enumerate(asm, 1):
        for q in st2.get("parts", []):
            cnt[q["n"]] = cnt.get(q["n"], 0) + 1
            if si == k: code["%s %d번" % (q["n"], cnt[q["n"]])] = q
    diff = []
    for lab, o in (prow[0]["poses"] if prow else {}).items():
        q = code.get(lab)
        if q and o.get("r") and not q.get("noFreeze") and not (q.get("side") and k < q["side"].get("until", 0)):
            rel = (M @ _R(q.get("r") or [0, 0, 0])).T @ _R(o["r"]); ang = math.degrees(math.acos(max(-1, min(1, (np.trace(rel) - 1) / 2))))
            if ang > 3: diff.append("%s(%d°)" % (lab, round(ang)))
    # 위치(p)도 비교한다(드롭체커 29번: 코드 hover 를 고쳐도 사용자 ❄ 기록의 위치가 화면을 덮어서 안 바뀌어 보였다 — 사용자 지정이 무조건 우선)
    posd = []
    for lab, o in (prow[0]["poses"] if prow else {}).items():
        q = code.get(lab)
        if q and o.get("p") and not q.get("noFreeze") and not (q.get("side") and k < q["side"].get("until", 0)):
            fin = np.array(q["p"], float); dr = np.array(q.get("dir") or [0, 0, 0], float); hv = (q.get("hover") or 0)
            cand = [fin] + ([fin + dr * hv] if hv and dr.any() else [])
            if min(float(np.linalg.norm((M @ c) - np.array(o["p"], float))) for c in cand) > 1.5: posd.append("%s" % lab)
    if posd: print("사용자 ❄ 기록 위치가 코드(제자리·띄운 자리)와 다른 부품(사용자 값이 기준이라 화면은 기록 위치로 보인다): " + ", ".join(posd[:12]) + (" …" if len(posd) > 12 else "") + " — 고치라는 지시면 pose_edit_technic.py 로 기록을 고친다(백업 자동)")
    print("사용자 ❄ 모습 기록:", "없음" if not prow else "%d개 부품" % len(prow[0]["poses"]) + (" — 코드와 자세가 다른 부품(사용자 값이 기준): " + ", ".join(diff) if diff else " (코드와 자세가 모두 같음)"))
    cam = crow[0]["cam"] if crow else None; print("사용자 📷 카메라:", "없음" if not cam else "theta %s phi %s (이 값이 코드 cam 보다 기준)" % (cam.get("theta"), cam.get("phi")))
except Exception as e: print("(사용자 ❄·📷 기록을 읽지 못함: %s — 화면에서 먼저 확인한다)" % str(e)[:60])
star =[p for p in ("DC모터", "메인보드", "작은기어", "큰기어") if p in parts]
if star: print("⚠ 방향 기준 부품 있음: %s → 읽기 표에 방향 카드(measure_part·get_part_connectors + 책 증거)를 먼저 쓴다" % ", ".join(star))
print("─ 파일 상태 ─")
for t, ok, hint in state: print("  %s %s%s" % ("☑" if ok else "☐", t, "" if ok else "   ← " + hint))
filled = [f for f in ("면", "링", "부품", "방향", "부품방향", "대조") if str(ent.get(f, "")).strip()]
print("  %s 읽기 표 채움: %s (빈 칸: %s)" % ("☑" if len(filled) == 6 else "☐", ", ".join(filled) or "없음", ", ".join(f for f in ("면", "링", "부품", "방향", "부품방향", "대조") if f not in filled) or "없음"))
print("─ 다음에 할 일 (05 순서) ─")
todo = [t for t, ok, h in state if not ok]
order = ["책 그림 크롭", "가위·회전값(_lv.json)", "구멍 점(fits)", "방향(_axes.json, fit 포함)", "격자 그림(NN_2)", "그림 DB 업로드(🖼)"]
for i, t in enumerate([o for o in order if o in todo], 1): print("  %d. %s" % (i, t))
print("  → 그다음은 맨 위 한화면 순서 4~9번(결합 쌍 → 구멍·돌기 id → 읽기 표 → 놓기 C6 → build → 6방향 비교 → build --write → 증거)")
try:
    import observe_technic as _ob
    _need = _ob._need(name, k)
    print("─ 관찰 증거(끝내기 전 필수 — observe_technic.py, record_check 가 막는다) ─")
    print("  필요: " + " · ".join("%s %d곳" % (a, b) for a, b in _need.items()) + "  (모두 판정 '같다')")
    print("  ① 같은 조립이 둘이면 책 확대(원본 PDF 300dpi)에서 두 벌의 같은 부분을 나란히 보고 같은 방향/대칭을 먼저 정한다  ② 합치는 번호는 놓기 전에 뒤 번호·완성 모습으로 층 순서·블록 쪽을 적는다")
    print("  ③ 놓은 뒤 결합 지점마다 책 크롭·화면 크롭을 찍어  python observe_technic.py add %s %d 결합 \"<지점>\" <책.png> <화면.png> 같다 \"<한 줄>\"  (6방향·그룹비교·뒤번호 도 같은 방법)" % (name, k))
    _have = _ob._load(name).get(str(k), [])
    print("  지금 기록: %d건" % len(_have) + ("" if not _ob.check(name, k) else "  → 모자란 것: " + "; ".join(_ob.check(name, k))))
except Exception as ex_: print("  (관찰 증거 안내를 못 읽었다: %s — 번호 시작은 계속한다)" % str(ex_)[:60])
