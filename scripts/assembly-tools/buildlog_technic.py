# 프로보 테크닉 전용 사본 — buildlog.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# 빌드 시간·동시 작업 수·PC 사양 — supervise.py add 가 감독기록 줄에 넣는다(두 PC 속도 비교, 사용자 2026-12-13). 못 재면 비워 둔다.
#   build_technic.py·build_eq.py 가 buildlog.start(이름) 을 부르면 끝날 때 .build_times_technic.jsonl(PC 마다, git 제외)에 한 줄 남는다.
#   python buildlog_technic.py   자체 검사(임시 폴더)
import atexit, json, os, platform, shutil, socket, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, ".build_times_technic.jsonl")
RUN = os.path.join(HERE, ".build_running")   # 돌고 있는 빌드마다 <pid> 파일 하나

def _alive(pid):
    if os.name != "nt":
        try: os.kill(pid, 0); return True
        except OSError: return False
    import ctypes   # Windows 의 os.kill 은 프로세스를 끝내 버려 쓰면 안 된다
    k = ctypes.windll.kernel32; h = k.OpenProcess(0x1000, False, pid)
    if not h: return False
    code = ctypes.c_ulong(); ok = k.GetExitCodeProcess(h, ctypes.byref(code)); k.CloseHandle(h)
    return bool(ok) and code.value == 259

def _append(row):
    open(LOG, "a", encoding="utf-8").write(json.dumps(row, ensure_ascii=False) + "\n")

def start(name):
    """이미 돌고 있던 빌드 수를 세고, 끝날 때 걸린 초를 남긴다. 기록 실패가 빌드를 막지 않는다."""
    try:
        t0 = time.time(); others = 0; os.makedirs(RUN, exist_ok=True)
        for f in os.listdir(RUN):
            if f.isdigit() and int(f) != os.getpid() and _alive(int(f)): others += 1
            else:
                try: os.remove(os.path.join(RUN, f))
                except OSError: pass
        mark = os.path.join(RUN, str(os.getpid())); open(mark, "w").close()
        def end():
            try: _append({"name": name, "end": time.time(), "sec": round(time.time() - t0, 1), "동시": others}); os.remove(mark)
            except Exception: pass
        atexit.register(end)
    except Exception: pass

def take(name, minutes=None):
    """지난 감독 기록 뒤(그리고 작업 분+30분 안, 분이 없으면 12시간 안)의 이 조립도 빌드를 합치고 '썼음' 표시를 남긴다."""
    empty = {"빌드초": None, "빌드회": None, "동시작업": None}
    try:
        rows = []
        for l in open(LOG, encoding="utf-8"):
            try: r = json.loads(l)
            except ValueError: continue
            if r.get("name") != name: continue
            if r.get("used"): rows = []
            else: rows.append(r)
        since = time.time() - ((minutes + 30) * 60 if minutes else 12 * 3600)
        rows = [r for r in rows if r["end"] >= since]
        if not rows: return empty
        _append({"name": name, "used": True})
        return {"빌드초": round(sum(r["sec"] for r in rows), 1), "빌드회": len(rows), "동시작업": max(r["동시"] for r in rows)}
    except Exception: return empty

def spec():
    """CPU · 코어(논리) · RAM · C 여유. 못 읽는 항목은 뺀다."""
    out = []
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as k:
            out.append(" ".join(winreg.QueryValueEx(k, "ProcessorNameString")[0].split()))
    except Exception:
        if platform.processor(): out.append(platform.processor())
    if os.cpu_count(): out.append("코어 %d" % os.cpu_count())
    try:
        import ctypes
        class M(ctypes.Structure): _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(x, ctypes.c_ulonglong) for x in "abcdefg"]
        m = M(); m.n = ctypes.sizeof(M)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)): out.append("RAM %.0fGB" % (m.a / 2**30))
    except Exception: pass
    try: out.append("C여유 %.0fGB" % (shutil.disk_usage(os.environ.get("SystemDrive", "C:") + os.sep).free / 2**30))
    except Exception: pass
    return " · ".join(out)

def stamp(name, minutes=None):
    return dict({"PC": socket.gethostname(), "사양": spec()}, **take(name, minutes))

if __name__ == "__main__":   # 자체 검사: 임시 폴더에서만 쓴다
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as d:
        LOG = os.path.join(d, "t.jsonl")
        code = "import sys; sys.path.insert(0, %r); import buildlog_technic as b; b.LOG = %r; b.RUN = %r; b.start('x')" % (HERE, LOG, os.path.join(d, "run"))
        os.makedirs(os.path.join(d, "run")); open(os.path.join(d, "run", str(os.getpid())), "w").close()   # 돌고 있는 빌드 하나
        for _ in range(2): subprocess.run([sys.executable, "-c", code], check=True)
        r = take("x", 5); assert r["빌드회"] == 2 and r["동시작업"] == 1 and r["빌드초"] >= 0, r
        assert take("x")["빌드초"] is None and take("없음")["빌드회"] is None
        assert _alive(os.getpid()) and spec()
    print("OK buildlog", spec())
