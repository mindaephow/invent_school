# 승인(supervise.approve)이 브랜드 전용 도구를 부르는지 — python test_supervise_brand.py (아무 파일도 쓰지 않는다)
import contextlib, io, os, sys, types, subprocess
sys.argv = ["supervise.py", "show"]   # supervise 는 불러올 때 명령을 바로 실행한다 — 읽기만 하는 show 로 부른다
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.TextIOWrapper(io.BytesIO(), encoding="utf-8")): import supervise as s
def called(name, n):
    got = []; log = s.brand_tool(name, "replay_log"); old = sys.modules.get(log)
    sys.modules[log] = types.SimpleNamespace(check=lambda *_: (0, "시험"))
    run = subprocess.run
    def fake(cmd, **k): got.append(os.path.basename(cmd[1])); return types.SimpleNamespace(returncode=1, stdout="")
    subprocess.run = fake
    try: s.approve(name, n, "x.jpg", "✓", [])
    except SystemExit: pass      # 첫 도구에서 멈추게 했다(증거 파일을 쓰지 않는다)
    finally:
        subprocess.run = run
        if old: sys.modules[log] = old
        else: sys.modules.pop(log)
    return got
assert called("met02", 13) == ["record_check_meta.py"]
assert called("prt01", 1) == ["record_check_technic.py"]
for name, suf in (("met02", "_meta"), ("prt01", "_technic"), ("공용이름", "")):
    for base in ("record_check", "verify_step", "dbimgcheck", "replay_log"):
        t = s.brand_tool(name, base); assert t == base + suf and os.path.isfile(os.path.join(HERE, t + ".py")), t
print("통과")
