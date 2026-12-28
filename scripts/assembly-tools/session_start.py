"""세션 시작 한 방: 최신 받기 (새 세션·다른 PC 에서 맨 먼저 돌린다).
  cd scripts/assembly-tools && PYTHONIOENCODING=utf-8 python session_start.py
1) git fetch → 작업트리가 깨끗하고 뒤처졌으면 fast-forward 로 받는다(더럽거나 갈라졌으면 건드리지 않고 알린다).
2) 현재 커밋을 출력한다. (푸시는 하지 않는다 — 사용자가 "업로드"라 할 때만)
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


def git(*a):
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout + r.stderr).strip()


_, _rem = git("remote")
_rems = _rem.split()
REMOTE = "newrepo" if "newrepo" in _rems else ("origin" if "origin" in _rems else (_rems[0] if _rems else "origin"))   # 이 저장소의 원격 이름은 PC 마다 다를 수 있다
rc, out = git("fetch", REMOTE)
if rc:
    print("[git] fetch 실패 — 네트워크/원격 확인:", out)
else:
    _, br = git("rev-parse", "--abbrev-ref", "HEAD")
    _, dirty = git("status", "--porcelain")
    _, counts = git("rev-list", "--left-right", "--count", f"HEAD...{REMOTE}/{br}")
    ahead, behind = (int(x) for x in counts.split()) if counts.replace("\t", " ").split()[0].isdigit() else (0, 0)
    if behind == 0:
        print(f"[git] 최신입니다 ({br}, 로컬에만 있는 커밋 {ahead}개)")
    elif dirty or ahead:
        print(f"[git] 원격보다 {behind}커밋 뒤처졌지만 자동으로 안 받음 "
              f"({'작업트리에 변경 있음' if dirty else ''}{' · ' if dirty and ahead else ''}{f'로컬에만 있는 커밋 {ahead}개' if ahead else ''})"
              " → ★ 이 상태로 시작 금지: 커밋(푸시 안 함) 후 git merge 로 합쳐 뒤처짐 0 을 만들고 시작한다(CLAUDE.md 세션 시작 1번)")
    else:
        rc, out = git("merge", "--ff-only", f"{REMOTE}/{br}")
        print(f"[git] {behind}커밋 받음 (fast-forward)" if rc == 0 else f"[git] 받기 실패: {out}")

_, last = git("log", "-1", "--format=%h %s")
print("[git] 현재:", last)
try:
    import git_watch; git_watch.rules_changed()
except Exception as e:
    print("⚠ 바뀐 규칙 확인 실패 — git log -p 로 직접 본다:", e)

# 환경이 다른 PC 면 포니테일 스킬·사다리 훅을 받아 맞춘다(.claude/ 는 git 에 없다)
_r = subprocess.run([sys.executable, os.path.join(HERE, "setup_new_pc.py"), "--only-ponytail"], capture_output=True, text=True, encoding="utf-8", errors="replace")
print("[환경] 포니테일:", "OK" if _r.returncode == 0 and "MADE" not in _r.stdout else "\n" + _r.stdout.strip())

# CPU 가 저속에 묶였는지 한 번만 본다(2026-12-18 LG 15N540 0.9GHz 고정). 못 재면 조용히 넘어간다.
try:
    import ctypes   # PowerShell 은 느려진 PC 에서 80초 걸려 윈도우 API 로 바로 읽는다
    _buf = (ctypes.c_ulong * (6 * os.cpu_count()))()   # PROCESSOR_POWER_INFORMATION: 번호, 최대, 현재, 제한, 유휴 2개
    if ctypes.windll.powrprof.CallNtPowerInformation(11, None, 0, _buf, ctypes.sizeof(_buf)) == 0:
        _max, _now = _buf[1], max(_buf[2::6])
        print("[PC] CPU %d/%d MHz" % (_now, _max) if _now > _max / 2 else "🔴 [PC] CPU 저속 %d/%d MHz — 작업 전에 PC 종료 → 어댑터(·배터리) 빼고 전원 버튼 30초 → 다시 켜기" % (_now, _max))
except Exception:
    pass

# 다른 PC·아이디가 남긴 "마지막 작업"(handoff.py) — 어느 조립도가 어디까지 됐는지 한눈에
_rows = []
_hf = os.path.join(HERE, "인수인계.md")
_cur = None
for _l in (open(_hf, encoding="utf-8").read().splitlines() if os.path.exists(_hf) else []):
    if _l.startswith("## "):
        _cur = []
        _rows.append(_cur)
    elif _l.startswith("- ") and _cur is not None:
        _cur.append(_l)
_pick = lambda b, key: next((l.split(":", 1)[1].strip() for l in b if l.startswith(key)), "")
_rows = [(next((l for l in b if l.startswith("- 20")), ""), _pick(b, "- 작업"), _pick(b, "- 어디까지"), _pick(b, "- 다음"), _pick(b, "- 이어받음")) for b in _rows if b]
if _rows:
    print()
    print("[마지막 작업] 최근 순 (PC·아이디는 handoff.py 가 적은 것)")
    import socket
    import pcenv
    if "--아이디" in sys.argv: pcenv.set_id(sys.argv[sys.argv.index("--아이디") + 1])   # 이 PC 계정을 .claude/pc_id.txt 에(supervise·handoff 기본값)
    _me = pcenv.my_id() or "(아이디 미지정 — --아이디 <계정> 으로 돌리면 이어받는 쪽도 표시)"
    for _t, _n, _w, _nx, _rcv in sorted(_rows, reverse=True)[:5]:
        print("  %s  %s" % (_n, _t.lstrip("- ")))
        print("    어디까지: %s" % _w)
        print("    다음: %s" % _nx)
        if _rcv: print("    (직전 이어받음: %s)" % _rcv)
        print("    → 이어받음: 지금 PC %s · 아이디 %s" % (socket.gethostname(), _me))
print()
print("다음: **어떤 로봇 조립을 할지 먼저 정한다** — 사용자 요청에 조립도 이름이 있으면 이름 앞부분으로 정하고(아래 표), 없으면 사용자에게 먼저 묻는다(큐보를 기본으로 잡지 않는다). 정해진 브랜드의 입구 문서만 읽고 다른 브랜드 문서는 읽지 않는다.")
print("  · 큐보(그 밖의 이름)  → 큐보/규칙/1_입구.md  (규칙 원본 큐보/규칙/큐보 부품결합규칙.md, 첫 보고에 '이번 번호에서 지킬 규칙 3개')")
print("  · EQ(eqk…·eqc…)       → EQ/규칙/1_입구.md  (번호 작업은 EQ/규칙/감독.md)")
import brands
for _k, (_f, _d, _pre, _ds) in brands.NEW.items():
    print("  · %s(%s)  → %s/규칙/1_입구.md  (작업자 %s-worker; 아직 조립도 없음이면 2_조립도시작.md 부터)" % (_d, ", ".join(p + "…" for p in _pre), _f, _k))
print("  · 업로드·인수인계는 모든 브랜드 공통: scripts/assembly-tools/업로드_인수인계.md")
sys.exit(0)
