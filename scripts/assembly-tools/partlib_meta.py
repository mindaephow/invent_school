# 메타 전용 사본 — partlib.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# 부품 연결점 라이브러리 — 조립 프로그램(asmlib_meta.py)과 로컬 검사(check_local_meta.js)가 같이 쓴다.
# 부품의 크기·돌기·구멍은 부품 DB 의 상세내역(ivs_part_catalog 의 data.detail)이 원본이다(사용자 지시 2026-11-04).
# build_all() 이 DB 상세내역을 읽어 conn_meta.json·dims_meta.json 을 만든다. 부품 값을 이 파일에 따로 적지 않는다(프레임 규칙·OTHER 삭제).
import asmpath  # 조립도 파일 자리(메타/조립도/<권>/<이름>/) 연결
import json, math, re, os, urllib.request
import numpy as np

_DIR = {"+x": [1, 0, 0], "-x": [-1, 0, 0], "+y": [0, 1, 0], "-y": [0, -1, 0], "+z": [0, 0, 1], "-z": [0, 0, -1]}

# 큐보가 아닌 브랜드(상세내역 대신 연결점 data.connectors 를 쓰는 곳): 브랜드 이름 → ivs_robot_categories id
EQ_BRANDS = {"메타": "4e7d356c-8952-44b9-ab00-f89a6a2f5203"}   # 메타 부품만 읽는다(연결점 data.connectors). 다른 브랜드 부품은 섞지 않는다

def _db(query):
    env = {}
    try:
        for ln in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".env.local"), encoding="utf-8"):
            if "=" in ln and not ln.lstrip().startswith("#"):
                k, v = ln.split("=", 1); env[k.strip()] = v.strip().strip('"').strip("'")
        url = (env.get("SUPABASE_URL") or env.get("NEXT_PUBLIC_SUPABASE_URL")).rstrip("/"); key = env["SUPABASE_SERVICE_ROLE_KEY"]
        q = url + "/rest/v1/ivs_part_catalog?" + query
        return json.loads(urllib.request.urlopen(urllib.request.Request(q, headers={"apikey": key, "Authorization": "Bearer " + key}), timeout=30).read().decode("utf-8"))
    except Exception as e:
        print("⚠ 부품 DB 를 읽지 못했다:", e); return []

def load_connectors(brand):
    """상세내역이 없는 브랜드: data.connectors(크기·돌기·구멍) → {부품이름: {pegs, holes, size}}."""
    out = {}
    for r in _db("select=name:light->>name,c:light->connectors&light->>category=eq." + EQ_BRANDS[brand]):
        c = r.get("c") or {}
        if not c.get("size"): continue
        out[r["name"]] = {"size": c["size"], "pegs": [{k: p[k] for k in ("id", "pos", "dir", "len", "r")} for p in c.get("pegs", [])],
                          "holes": [{**{k: h[k] for k in ("id", "pos", "dir", "r")}, "len": h["len"] if h.get("len") else sum(abs(a) * b for a, b in zip(h["dir"], c["size"])), "through": bool(h.get("through", True)), **({"notch": True} if h.get("notch") else {})} for h in c.get("holes", [])]}   # 홈 연결점(EQ 규칙 E5)도 남긴다. len 이 없는 관통 구멍(스프라켓)은 그 방향 부품 두께
    return out

def load_details():
    """DB 상세내역을 읽는다 → {부품이름: detail}. 같은 이름이 여러 행이면 상세내역이 있는 행을 쓴다. 읽지 못하면 {}."""
    rows = _db("select=name:light->>name,detail:data->detail,cat:light->>category&light->>category=eq." + EQ_BRANDS["메타"] + "&limit=1000")
    out = {}
    for r in rows:
        if r.get("detail") and r["name"] not in out: out[r["name"]] = r["detail"]
    return out

def from_detail(d):
    """상세내역 → {size, pegs, holes}. 지름→r, 방향 문자열→벡터."""
    sz = d.get("크기_mm") or {}
    size = [sz.get("가로(x)"), sz.get("높이(y)"), sz.get("세로(z)")]
    pegs = [{"id": p["번호"], "pos": p["위치"], "dir": _DIR[p["방향"]], "len": p["길이"], "r": p["지름"] / 2} for p in (d.get("돌기") or {}).get("목록", [])]
    holes = [{"id": h["번호"], "pos": h["위치"], "dir": _DIR[h["방향"]], "len": h["길이"], "r": h["지름"] / 2, "through": bool(h.get("관통"))} for h in (d.get("구멍") or {}).get("목록", [])]
    return {"size": size, "pegs": pegs, "holes": holes}

_CACHE = {}
_BRAND = {}   # 지금 조립도의 브랜드 부품(이름이 같아도 이것이 앞선다)

_BRAND_ON = None   # 지금 쓰는 비큐보 브랜드(없으면 큐보)
def brand_file(b):
    """브랜드 부품 파일 이름 — 브랜드마다 따로(conn_brand_<브랜드>.json, 크기·돌기·구멍)."""
    return "conn_brand_%s.json" % b.replace(" ", "_")

def read_brands(d):
    """d 폴더의 브랜드별 파일을 {브랜드: {부품: ...}} 로 모은다(없는 브랜드는 빈 {})."""
    out = {}
    for b in EQ_BRANDS:
        try: out[b] = json.load(open(os.path.join(d, brand_file(b)), encoding="utf-8"))
        except (OSError, ValueError): out[b] = {}
    return out

def use_brand(brand):
    """조립도의 브랜드가 큐보가 아니면 그 브랜드 부품을 브랜드 파일에서 읽어 이름이 겹쳐도 먼저 쓴다."""
    global _BRAND_ON
    _BRAND.clear(); _BRAND_ON = brand if brand in EQ_BRANDS else None
    if brand in EQ_BRANDS:
        here = os.path.dirname(os.path.abspath(__file__))
        _BRAND.update(json.load(open(os.path.join(here, brand_file(brand)), encoding="utf-8")))

def get(name):
    """부품 하나의 {size, pegs, holes} — build_all() 이 만든 conn_meta.json·dims_meta.json 에서 읽는다(원본은 DB 상세내역)."""
    if name in _BRAND: return _BRAND[name]
    if _BRAND_ON: raise KeyError("%s: %s 브랜드 부품 파일(%s)에 없다 — 큐보 부품으로 대신하지 않는다. 부품 DB 에 등록하고 python partlib_meta.py --force" % (name, _BRAND_ON, brand_file(_BRAND_ON)))
    if not _CACHE:
        here = os.path.dirname(os.path.abspath(__file__))
        conn = json.load(open(os.path.join(here, "conn_meta.json"), encoding="utf-8")); dims = json.load(open(os.path.join(here, "dims_meta.json"), encoding="utf-8"))
        for n in conn: _CACHE[n] = {"pegs": conn[n]["pegs"], "holes": conn[n]["holes"], "size": dims[n]}
    return _CACHE[name]

def folded(conn, deg):
    """접은 경첩의 {size, pegs, holes, legs}: 로컬 z<0 구멍을 x축 둘레로 -deg 돌린다(design-fold.js 와 같은 식). 원본은 안 바꾼다."""
    if not deg: return conn
    a = math.radians(-deg); c, s = math.cos(a), math.sin(a)
    rot = lambda v: [v[0], round(v[1] * c - v[2] * s, 4) + 0.0, round(v[1] * s + v[2] * c, 4) + 0.0]
    R = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    legs = [(np.array((0.0, -0.75, 8.5)), np.array((15.0, 0.75, 5.5)), np.eye(3)), *[(np.array((0.0, 0.0, 0.0)), np.array((15.0, 3 * math.sin(math.radians(g)), 3 * math.cos(math.radians(g)))), np.eye(3)) for g in (22.5, 45, 67.5)],
            (np.array(rot((0, -0.75, -8.5)), float), np.array((15.0, 0.75, 5.5)), R)]   # 고정 날개 · 통 · 접는 날개(이동 길 검사)
    return {**conn, "legs": legs, "holes": [{**h, "pos": rot(h["pos"]), "dir": rot(h["dir"])} if h["pos"][2] < 0 else h for h in conn["holes"]]}

def build_all(details=None):
    """DB 상세내역(크기·돌기·구멍)이 있는 모든 부품 → (conn, dims). 상세내역이 없는 부품은 만들지 않는다."""
    details = load_details() if details is None else details
    conn, dims = {}, {}
    for n, d in details.items():
        sz = d.get("크기_mm") or {}
        if not all(isinstance(sz.get(k), (int, float)) for k in ("가로(x)", "높이(y)", "세로(z)")): continue
        c = from_detail(d)
        conn[n] = {"pegs": c["pegs"], "holes": c["holes"]}; dims[n] = c["size"]
    return conn, dims

def build_heads(details=None):
    """대가리(머리) 두께·지름이 상세내역에 있는 부품 → {부품이름: {"두께": mm, "지름": mm}} (heads_meta.json). asmlib 가 머리가 밖으로 남는 두께로 쓴다."""
    details = load_details() if details is None else details
    out = {}
    for n, d in details.items():
        hb = d.get("대가리_몸통") or {}
        if isinstance(hb.get("대가리 두께_mm"), (int, float)): out[n] = {"두께": hb["대가리 두께_mm"], "지름": hb.get("대가리 지름_mm")}
    return out

_VERS = "parts_versions_meta.json"; _OUTS = ("heads_meta.json", "conn_meta.json", "dims_meta.json") + tuple("conn_brand_%s.json" % b.replace(" ", "_") for b in EQ_BRANDS)

def row_versions():
    """생성 대상 행(상세내역 부품 + EQ 브랜드 연결점 행)의 버전 {id: ctid#xmin} (설계 화면 fetchRowVersions 와 같은 방식). 읽지 못하면 None."""
    out = {}
    for q in ["select=id,ctid,xmin&light->>category=eq." + c + "&limit=1000" for c in EQ_BRANDS.values()]:
        rows = _db(q)
        if not rows: return None
        out.update({r["id"]: str(r.get("ctid")) + "#" + str(r.get("xmin") or "") for r in rows})
    return out

if __name__ == "__main__":
    import sys
    here = os.path.dirname(os.path.abspath(__file__)); vp = os.path.join(here, _VERS)
    import part_change_meta as part_change
    auto = "--빌드" not in sys.argv   # 직접 돌렸으면 부품 변경을 조립도에 적용까지 한다(빌드 안에서는 안 한다)
    ver = row_versions()
    if ver and "--force" not in sys.argv and all(os.path.exists(os.path.join(here, f)) for f in _OUTS):
        try: saved = json.load(open(vp, encoding="utf-8"))
        except Exception: saved = None
        if saved == ver:
            print("부품 DB 변화 없음 — 받아 둔 파일 사용")
            if auto: part_change.auto()
            sys.exit(0)
    before = part_change.values(here)
    json.dump(build_heads(), open("heads_meta.json", "w", encoding="utf-8"), ensure_ascii=False)
    parts_ = load_connectors("메타")   # 메타는 상세내역이 아니라 연결점이 원본
    conn = {n: {"pegs": c["pegs"], "holes": c["holes"]} for n, c in parts_.items()}; dims = {n: c["size"] for n, c in parts_.items()}
    if not conn: raise SystemExit("상세내역을 읽지 못해 conn_meta.json 을 만들지 않았다")
    brands = {b: load_connectors(b) for b in EQ_BRANDS}
    if not all(brands.values()): raise SystemExit("브랜드 부품 연결점을 읽지 못해 conn_meta.json 을 만들지 않았다")
    for b_, parts in brands.items(): json.dump(parts, open(brand_file(b_), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(conn, open("conn_meta.json", "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(dims, open("dims_meta.json", "w", encoding="utf-8"), ensure_ascii=False)
    if ver: json.dump(ver, open(vp, "w", encoding="utf-8"))
    print(len(conn), "parts")
    try:
        part_change.note(before)   # 부품 모양이 바뀌었으면 알리고 화면 칩을 켠다
        if auto: part_change.auto()
    except Exception as e: print("⚠ 부품 바뀜 확인을 못 함:", str(e)[:100])
