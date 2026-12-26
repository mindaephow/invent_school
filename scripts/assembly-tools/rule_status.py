# 화면 하단 규칙 바가 읽는 상태 파일(public/_rule_status.json) — Claude 쪽 상시 감시(포니테일 사다리·상시검사)가 돌았음을 화면에 알린다(사용자 지시 2026-11-09).
#   rule_status.put("ponytail", {...}) 처럼 키 하나씩 덧쓴다. 실패해도 본 작업을 막지 않는다.
import json, os, time
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "public", "_rule_status.json")

def put(key, value):
    try:
        try: d = json.load(open(FILE, encoding="utf-8")) if os.path.exists(FILE) else {}
        except Exception: d = {}   # 빈·깨진 파일(동시에 쓰다 0바이트가 됨, 2026-12-06)이면 새로 시작 — 안 그러면 영영 복구되지 않아 칩이 계속 꺼져 있다
        d[key] = dict(value, ts=int(time.time() * 1000))
        json.dump(d, open(FILE, "w", encoding="utf-8"), ensure_ascii=False)
    except Exception:
        pass

def line_brand(line):
    """잠김 기록 한 줄의 파일이 어느 브랜드 것인지(eq·meta·sky·technic·robotron·probo). None = 큐보 또는 공용(공용 파일은 기록에 브랜드 정보가 없어 큐보에 둔다)."""
    import brands
    p = line.split(" errno=")[0].split("] ", 1)[-1]
    if "[끝내 실패]" in line: p = p.split("초 ", 1)[-1]   # 이 줄은 '12번·6.0초 <경로>' 꼴
    parts = p.replace("\\", "/").split("/")
    base = parts[-1]; stem = base.rsplit(".", 1)[0]
    pre = {k: v[2] for k, v in brands.NEW.items()}; pre["eq"] = ("eqk", "eqc")
    for k, v in brands.NEW.items():
        if v[0] in parts or stem.endswith("_" + k): return k
    if "EQ" in parts or stem.endswith("_eq"): return "eq"
    if base.startswith("conn_brand_"):
        b = stem[len("conn_brand_"):]
        return next((k for w, k in (("EQ", "eq"), ("스카이", "sky"), ("메타", "meta"), ("프로보_테크닉", "technic")) if b.startswith(w)), "other")
    names = [base] + [parts[i + 1] for i, x in enumerate(parts[:-1]) if x == "refs"]
    return next((k for k, p in pre.items() if any(n.startswith(p) for n in names)), None)


def lock_lines(brand=None):
    """.open_retry.log 에서 그 브랜드(None = 큐보·공용)의 줄만."""
    lg = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".open_retry.log")
    ls = open(lg, encoding="utf-8").read().splitlines() if os.path.exists(lg) else []
    return [l for l in ls if ("[시작]" in l or "[끝내 실패]" in l) and line_brand(l) == brand]


def sync_writelock():
    """빌드 쓰기 잠김 기록(.open_retry.log)을 칩이 읽는 상태로 옮긴다 — 기록이 비면 칩이 초록(사용자 지시 2026-11-15). 브랜드마다 자기 것만(사용자 2026-12-26): 큐보 = writelock, 그 밖 = writelock_<키>."""
    import brands
    for b in [None, "eq"] + list(brands.NEW):
        try: ls = lock_lines(b)
        except Exception: return
        st = [l for l in ls if "[시작]" in l]
        put("writelock" + ("_" + b if b else ""), {"n": len(st), "fail": sum(1 for l in ls if "[끝내 실패]" in l), "last": (st[-1][:160] if st else "")})
