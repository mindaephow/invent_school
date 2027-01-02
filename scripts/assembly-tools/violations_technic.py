# 프로보 테크닉 전용 사본 — violations.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# 규칙 위반을 번호별로 모아 화면이 종류마다 다른 색·기호로 칠하게 한다(사용자 지시 2026-11-08). 읽기만 한다.
#   python violations_technic.py <이름>      번호별 위반 목록을 보여 준다(build_technic.py 는 collect() 로 def.violations 를 만든다)
# 종류: floor ▼ 바닥 아래(asmlib.floor_check) · mark ⌖ 안내점이 부품 자기 연결점에 안 맞음(guidecheck: recv 누락·링이 자기 구멍 아님·화살표 끝/꼬리가 구멍·돌기 끝에서 뜸) · link ◎ 그 밖의 안내 문제(안내점·방향 없음 등)
#       store ▣ 다른 창고에 있는 부품이 이 번호 화면에 보임(hidecheck.stray_loc) · overlap ✕ 겹침(부피 교집합만) · bond ⧉ 결합 규칙(K1 규칙1·4·5~7·16) · gap ↔ 틈 · orient ↻ 방향(cubo_joint_check 가 메시지와 함께 부품 키 LAST 를 내준다).
# 항목: {"type", "keys": ["만든번호:부품순서"…], "msg"} — 키는 화면 부품 키와 같다(moveMade 키와 같은 모양).
import asmpath
import json
import sys, os, re, runpy
import numpy as np
from xformlib_technic import xform_at   # xform 이 목록이어도 그 번호에 맞는 항목을 고른다
HERE = os.path.dirname(os.path.abspath(__file__))
CENTER_TOL = 100   # mm — 번호 완성 모습의 x·z 중심 허용 오차("대략 중심", 사용자 2026-11-12; 숫자는 임의값 — 비행기 본체가 ±95 라 100 으로 두고 480~650mm 이탈만 잡는다. 사용자가 정하면 바꾼다)

def _load(name):
    os.chdir(HERE)
    g = runpy.run_path(name + ".py", run_name="probe")
    return next(v for v in g.values() if hasattr(v, "steps") and hasattr(v, "parts") and hasattr(v, "meta"))

def axle_bad(A, tol=1.5):
    """축에 끼운 부품(recv 가 _axle_links 를 기억한 것)의 위치 어긋남 [(번호, 부품순서, 설명)]. 번호마다 부품 자세는 guidecheck 와 같이 pose_at 으로 둔다."""
    import stepchecks_technic as stepchecks
    _orig = {id(q): (np.array(q.p, float), np.array(q.R, float)) for q in A.parts}
    out = []
    try:
        for k in range(1, len(A.steps) + 1):
            for q in A.parts: q.p, q.R = _orig[id(q)][0].copy(), _orig[id(q)][1].copy()
            for q in A.parts:
                if q.step.index <= k: q.p, q.R = (np.array(v, float) for v in _drawn_pose(A, q, k))   # 화면이 그리는 자세(그 번호 poseAt 포함 — 기어를 돌린 T축 등)
            for i, q in enumerate(A.steps[k - 1].parts):
                for host, gid, pid in getattr(q, "_axle_links", []):
                    g = host.peg(gid); d = np.array(g["dir"], float); d = d / np.linalg.norm(d)
                    hs = [x for x in q.conn["holes"] if x["id"] == pid] or list(q.conn["holes"])   # 구멍 id 를 모르면(목록 형식 연결) 축 중심선에 가장 가까운 구멍
                    best = None
                    for c in hs:
                        v = np.array(q.world("hole", c)["pos"], float) - np.array(g["pos"], float); al = float(np.dot(v, d)); of = float(np.linalg.norm(v - al * d))
                        if best is None or of < best[0]: best = (of, al)
                    off, along = best
                    if off > tol: out.append((k, i, "%s 가 %s 축 중심선에서 %.1fmm 벗어남(≤%.1f)" % (q.n, host.n, off, tol)))
                    elif abs(along) > g["len"] / 2 + 0.5: out.append((k, i, "%s 가 %s 축 길이 밖에 있음(축 중심에서 %.1fmm, 반 길이 %.1f)" % (q.n, host.n, along, g["len"] / 2)))
    finally:
        for q in A.parts: q.p, q.R = _orig[id(q)][0].copy(), _orig[id(q)][1].copy()
    return out

def nohole_bad(A, tol=1.5, minlen=10.0):
    """모터(DC·서보)에 T축·축(돌기 길이 ≥minlen)을 결합하는 번호에서, 막대가 모터 안으로 들어가는 자리에 막대와 나란한 모터 구멍이 있는지(옆 거리 ≤tol) 본다(사용자 지시 2026-11-10: 8번 T축이 모터 구멍 없는 곳에 끼워짐 — 모터에 T축·축을 결합할 때만).
    막대가 그 번호에 새로 놓인 번호만 본다. [(번호, 막대 부품순서, 설명)]"""
    import stepchecks_technic as stepchecks
    out = []
    for k in range(1, len(A.steps) + 1):
        allp = [q for j in range(1, k + 1) for q in A.steps[j - 1].parts if q.conn and not _hidden_at(q, k)]   # 숨긴 앞 번호 부품(hideMade·hideAt)은 화면에 없으니 구멍 검사에서도 뺀다
        if not any(q.n in ("T축", "축") for q in A.steps[k - 1].parts): continue   # 막대가 새로 놓이는 번호만 자세를 계산한다
        try: pose = {id(q): stepchecks.pose_at(A, q, k) for q in allp}
        except Exception: continue   # 옛 형식(구멍 id 가 다른) 조립도는 자세를 못 구하면 건너뛴다
        for i, s in enumerate(A.steps[k - 1].parts):
            if s.n not in ("T축", "축") or not s.conn or id(s) not in pose: continue   # 그 번호에 놓였지만 숨긴 막대(14번 창고 보관 복사본)는 자세가 없다 — 빠뜨리면 KeyError 로 점검 전체가 빠진다
            for g in s.conn.get("pegs", []):
                ln = float(g.get("len") or 0)
                if ln < minlen: continue
                p, R = pose[id(s)]; c = p + R @ np.array(g["pos"], float); d = R @ np.array(g["dir"], float); d = d / np.linalg.norm(d)
                ts = np.arange(-ln / 2 + 0.5, ln / 2 - 0.4, 1.0)
                for o in allp:
                    if o is s or o.n not in ("DC모터", "서보모터") or not o.conn.get("size"): continue
                    op, oR = pose[id(o)]; half = np.array(o.conn["size"], float) / 2 - 0.3
                    tin = [t for t in ts if np.all(np.abs(oR.T @ (c + d * t - op)) <= half)]
                    if len(tin) < 2: continue
                    best = None
                    for h in o.conn.get("holes", []):
                        hp = op + oR @ np.array(h["pos"], float); hd = oR @ np.array(h["dir"], float); hd = hd / (np.linalg.norm(hd) or 1.0)
                        if abs(abs(float(np.dot(hd, d))) - 1) > 0.02: continue
                        w = hp - c; al = float(np.dot(w, d))
                        if al < min(tin) - 1.0 or al > max(tin) + 1.0: continue   # 막대가 들어가는 구간의 구멍만(모터 뒷면 구멍이 우연히 같은 줄에 있어도 안 쳐 준다)
                        off = float(np.linalg.norm(w - al * d))
                        if best is None or off < best: best = off
                    if best is None or best > tol:
                        out.append((k, i, "%s 가 들어가는 %s 에 그 자리 구멍이 없음 — 막대 중심선에서 가장 가까운 모터 구멍이 %s(≤%.1f)" % (s.n, o.n, "없음" if best is None else "%.1fmm" % best, tol)))
    return out

def sky_bolt_bad(A, lat=2.0):
    """스카이 로보 전용(볼트 짝): 그 번호에 새로 놓인 볼트(짧은·긴)마다 끝 쪽에 짝이 있어야 한다 — 볼트 몸통 구간에 너트가 꿰어 있거나(축에서 옆 거리 ≤lat),
    볼트 끝이 블록 안으로 들어가고 그 블록에 볼트와 나란한 나사 구멍이 있어야 한다. 짝이 없으면 [(번호, 부품순서, 설명)] (스카이 규칙: 볼트는 너트나 블록 나사 구멍에 고정, 부품규격.md)."""
    import stepchecks_technic as stepchecks
    out = []
    for k in range(1, len(A.steps) + 1):
        news = [(i, q) for i, q in enumerate(A.steps[k - 1].parts) if "볼트" in q.n and q.conn and not _hidden_at(q, k)]
        if not news: continue
        allp = [q for j in range(1, k + 1) for q in A.steps[j - 1].parts if q.conn and not _hidden_at(q, k)]
        try: pose = {id(q): stepchecks.pose_at(A, q, k) for q in allp}
        except Exception: continue
        for i, b in news:
            if id(b) not in pose: continue
            g = b.conn["pegs"][0]; ln = float(g.get("len") or 0); p, R = pose[id(b)]
            c = p + R @ np.array(g["pos"], float); d = R @ np.array(g["dir"], float); d = d / np.linalg.norm(d)
            c = c - d * ln / 2; tip = c + d * ln   # 돌기 pos 는 몸통 가운데(부품 DB·guidecheck_sky 와 같다) — 시작점은 가운데에서 len/2 뒤(2026-12-22, 스카이 전용 함수, 안경 2번 오탐)
            ok = False
            for o in allp:
                if o is b or id(o) not in pose: continue
                op, oR = pose[id(o)]
                if o.n == "너트":
                    w = op - c; al = float(np.dot(w, d))
                    if 2.0 <= al <= ln + 2.0 and float(np.linalg.norm(w - al * d)) <= lat: ok = True; break
                elif "블록" in o.n and o.conn.get("size"):
                    half = np.array(o.conn["size"], float) / 2 + 0.3
                    if not np.all(np.abs(oR.T @ (tip - op)) <= half): continue   # 볼트 끝이 블록 안에 있어야
                    for h in o.conn.get("holes", []):
                        hp = op + oR @ np.array(h["pos"], float); hd = oR @ np.array(h["dir"], float); hd = hd / (np.linalg.norm(hd) or 1.0)
                        if abs(abs(float(np.dot(hd, d))) - 1) > 0.02: continue
                        w = hp - c; al = float(np.dot(w, d))
                        if float(np.linalg.norm(w - al * d)) <= lat: ok = True; break
                    if ok: break
            if not ok: out.append((k, i, "%s 의 끝에 짝이 없음 — 볼트 몸통에 너트가 꿰어 있거나 끝이 블록 나사 구멍에 들어가야 함(스카이는 볼트를 너트·블록 나사 구멍으로 고정)" % b.n))
    return out

def nut_sunk(A, k, tol=0.3):
    """너트 몸통이 판 두께 속에 묻힌 것 — 너트 구멍과 같은 축의 구멍 구간이 축 방향으로 tol 넘게 겹친다(너트는 판 면 위에 앉는다).
    서포트 수나사에 끼운 너트는 볼트가 없어 bolt_fit 이 안 보고, check_local 은 볼트·너트 겹침을 빼서 둘 다 놓쳤다(met09 3번, 2026-12-31). [(부품 키들, 설명)]"""
    import coupling_catalog_technic as cc
    vs = []
    for o in cc.view(A, k):
        if _hidden_at(o.src, k): continue
        p, R = (np.array(v, float) for v in _drawn_pose(A, o.src, k))
        key = "%d:%d" % (o.src.step.index, o.src.step.parts.index(o.src))
        vs.append((o, key, [(p + R @ np.array(h["pos"], float), R @ np.array(h["dir"], float), h.get("len") or 0) for h in o.conn["holes"]]))
    out = []
    for n, nk, nh in vs:
        if n.n not in ("너트", "링크너트", "플랜지너트"): continue
        for c, d, nl in nh:
            for q, qk, qh in vs:
                if q is n or not (n.new or q.new): continue
                deep = max((min(nl / 2, al + ln / 2) - max(-nl / 2, al - ln / 2) for hp, hd, ln in qh
                            for al in [float(np.dot(hp - c, d))]
                            if abs(float(np.dot(hd, d))) > 0.98 and float(np.linalg.norm(hp - c - al * d)) < 0.8), default=0)
                if deep > tol: out.append(([nk, qk], "너트가 %s 두께 속에 %.1fmm 묻힘 — 너트는 판 면 위에 앉는다(place_rest(…, recv=True))" % (q.n, deep)))
            # 넓은 면(모델 −y)이 판 쪽인가 — 좁은 면에만 판이 닿으면 뒤집힌 것(met12 3·9번, 2026-12-31)
            wide = _drawn_pose(A, n.src, k)[1]; wide = float(np.dot(np.array(wide, float) @ (0, -1.0, 0), d))
            touch = {}
            for q, qk, qh in vs:
                if q is n or q.n.endswith("볼트") or "너트" in q.n or "서포트" in q.n: continue
                for hp, hd, ln in qh:
                    al = float(np.dot(hp - c, d))
                    if abs(float(np.dot(hd, d))) > 0.98 and float(np.linalg.norm(hp - c - al * d)) < 0.8 and abs(abs(al) - (nl + ln) / 2) < 0.6:
                        touch[al * wide > 0] = (qk, q.n)
            if n.new and False in touch and True not in touch:
                out.append(([nk, touch[False][0]], "너트가 뒤집힘 — 좁은 면이 %s 에 닿는다. 넓은 면(모델 −y)이 판 쪽이어야 한다" % touch[False][1]))
    return out

_SHAFTY = ("DC모터", "서보모터", "T축", "축", "부시")

def _hidden_at(q, k):
    """k번 화면에서 숨겨진 부품인가 — 부품의 hideAt(숨길 번호 목록, 한 개면 그 번호부터) 또는 k번 스텝의 kw["hideMade"](앞 번호 조립 숨김, 키 "번호" 또는 "번호:부품순서" — design-verify.js·asmlib.compute_anchors 와 같은 뜻).
    occupied_holes·nohole_bad·_mate_pairs·shaft_gaps 등이 모두 이 함수 하나로 숨김을 본다(dog 2번: 숨긴 1번 DC모터를 nohole 이 읽던 오탐)."""
    ha = (q.extra or {}).get("hideAt")
    if bool(ha) and (k in [int(x) for x in ha] if isinstance(ha, (list, tuple, set)) else int(ha) <= k): return True
    try: hm = q.step.A.steps[k - 1].kw.get("hideMade") or {}
    except Exception: hm = {}
    return bool(hm) and (str(q.step.index) in hm or "%d:%d" % (q.step.index, q.step.parts.index(q)) in hm)

def occupied_holes(A, k, lat=1.5, ov=0.5):
    """k번 화면에서 한 구멍에 서로 다른 부품의 돌기가 둘 이상 들어 있는 곳(사용자 지시 2026-11-09: 연결점을 이미 쓴 구멍에 또 결합하면 모니터링 — 리벳·블록 돌기로 막힌 프레임 구멍에 눈블록 같은 돌기를 또 꽂음).
    결합 자세(최종 자리) 기준이다. 돌기 둘이 한 구멍 축(옆 거리 ≤lat)·구멍 깊이 안에서 ov mm 넘게 겹치고, 둘 중 하나는 k번에 새로 놓였거나 옮긴 부품이면 걸린다.
    [(k번 부품 순서들, 설명)] — 부품 순서는 A.steps[k-1].parts 의 index."""
    import stepchecks_technic as stepchecks
    out = []
    cur = {id(p): i for i, p in enumerate(A.steps[k - 1].parts)}
    allp = [q for j in range(1, k + 1) for q in A.steps[j - 1].parts if q.conn and not _hidden_at(q, k)]   # 숨겨진 부품(작업대로 옮겨 만든 1번 부품 등)은 같은 자리의 작업대 부품과 겹쳐 잡히지 않게 뺀다
    pose = {id(q): stepchecks.pose_at(A, q, k) for q in allp}
    def wr(q, c):
        p, R = pose[id(q)]; return p + R @ np.array(c["pos"], float), R @ np.array(c["dir"], float)
    pegs = []   # (부품, 돌기id, 시작점, 방향, 길이)
    for q in allp:
        for c in q.conn.get("pegs", []):
            pos, d = wr(q, c); pegs.append((q, c["id"], pos, d / (np.linalg.norm(d) or 1.0), float(c.get("len") or 0)))
    seen = set()
    _PPOS = np.array([p_[2] for p_ in pegs], float).reshape(-1, 3); _PD = np.array([p_[3] for p_ in pegs], float).reshape(-1, 3)
    for h in allp:
        if not re.search(r"프레임(\([^)]*\))?$|판$", h.n): continue   # 스카이는 색이 이름 뒤에 붙는다("1열 3구 프레임(파랑)", "굴절 프레임(파랑)")   # 프레임·EQ 판 구멍만(블록 구멍은 양쪽에서 돌기가 들어가는 것이 정상)
        for hc in h.conn.get("holes", []):
            hp, hd = wr(h, hc); hd = hd / (np.linalg.norm(hd) or 1.0); hl = float(hc.get("len") or 0) or 5.0   # hl = 구멍 깊이 전체 — 구멍 pos 는 가운데라 겹침 범위는 ±hl/2 (±hl 로 읽으면 쌓인 15프레임 두 장을 한 구멍으로 봄, dropchecker 9번 2026-11-27)
            ins = []; bolts = []   # bolts: 볼트는 위에서 제외하지만, 한 구멍에 서로 다른 볼트 둘(위·아래에서)이 겹치면 불가능하다(prt02 3번)
            # 속도: 돌기 전부를 numpy 한 번에 걸러 후보만 아래 원래 식(그대로)으로 판정한다 — 걸러내는 문턱은 원래보다 1e-6 넉넉해 결과가 같다
            _w = _PPOS - hp; _t = _w @ hd
            _ok = (np.abs(np.abs(_PD @ hd) - 1) <= 0.02 + 1e-6) & (np.linalg.norm(_w - _t[:, None] * hd, axis=1) <= lat + 1e-6) if len(pegs) else np.zeros(0, bool)
            for _ci in np.nonzero(_ok)[0]:
                q, pid, pos, d, ln = pegs[_ci]
                if q is h: continue
                if abs(abs(float(np.dot(d, hd))) - 1) > 0.02: continue
                w = pos - hp; t0 = float(np.dot(w, hd)); lt = np.linalg.norm(w - t0 * hd)
                if lt > lat: continue
                _hf = float(np.dot(d, hd)) * ln / 2; a, b = sorted((t0 - _hf, t0 + _hf))   # 돌기 pos 는 길이의 가운데(K3) → 구간은 pos ± len/2
                if q.n not in _SHAFTY and not q.n.endswith("축") and not q.n.endswith("볼트") and q.n != "너트" and min(b, hl / 2) - max(a, -hl / 2) > ov: ins.append((q, pid))   # 축·모터·볼트·너트 돌기는 구멍 안 결합이 정상이라 뺀다(볼트가 프레임 여러 장을 지나 너트로 조임 — 5_부품사전 64·71·72·75행, asmlib.recv 와 같은 이름 판정)
                if q.n.endswith("볼트") and min(b, hl / 2) - max(a, -hl / 2) > ov: bolts.append((q, pid))
            if len({id(q) for q, _ in bolts}) >= 2: ins += bolts
            if len({id(q) for q, _ in ins}) >= 2:
                mine = sorted({cur[id(q)] for q, _ in ins if id(q) in cur})
                if not mine: continue
                key = (id(h), hc["id"])
                if key in seen: continue
                seen.add(key)
                out.append((mine, "%s %s 구멍에 %s 돌기가 이미 들어 있는데 또 결합함(막힌 구멍)" % (h.n, hc["id"], " + ".join("%s.%s" % (q.n, pid) for q, pid in ins))))
    return out

def blind_through(A, k, lat=1.5, ov=0.5, tol=0.5):
    """k번 화면(최종 자세)에서 축(T축·…축)의 몸통이 막힌(through=false) 구멍의 바닥을 뚫고 지나가는 곳(사용자 지시 2026-12-11: steercar 18번 T축이 서보혼의 막힌 육각 구멍 hex(깊이 4)를 지나 반대편까지 놓였는데 경고가 없었다 — 막힌홀 칩은 돌기끼리만 봤다).
    축 돌기 구간(pos ± len/2)이 구멍 축(옆 거리 ≤lat)의 구멍 구간(±hl/2)과 ov mm 넘게 겹치고, 구멍 바닥(구멍 방향 +hl/2)을 tol mm 넘게 지나가면 위반. through 가 없으면 관통으로 본다(partlib 기본).
    그 번호에 새로 놓였거나 옮긴 부품이 걸린 것만. [(k번 부품 순서들, 설명)] — occupied_holes 와 같은 모양이라 같은 칩(막힌홀)으로 올린다."""
    import stepchecks_technic as stepchecks
    out = []
    cur = {id(p): i for i, p in enumerate(A.steps[k - 1].parts)}
    allp = [q for j in range(1, k + 1) for q in A.steps[j - 1].parts if q.conn and not _hidden_at(q, k)]
    pose = {id(q): stepchecks.pose_at(A, q, k) for q in allp}
    def wr(q, c):
        p, R = pose[id(q)]; return p + R @ np.array(c["pos"], float), R @ np.array(c["dir"], float)
    seen = set()
    for q in allp:
        if not q.n.endswith("축"): continue   # 구멍을 지나가는 막대: T축·축(볼트·모터 돌기는 이름 규칙이 불확실해 뺀다)
        for c in q.conn.get("pegs", []):
            ln = float(c.get("len") or 0)
            if ln <= 0: continue
            pos, d = wr(q, c); d = d / (np.linalg.norm(d) or 1.0)
            for h in allp:
                if h is q: continue
                for hc in h.conn.get("holes", []):
                    if hc.get("through", True): continue
                    hl = float(hc.get("len") or 0)
                    if hl <= 0: continue   # 깊이(len)를 모르는 막힌 구멍은 판정하지 않는다 — 모르는 값을 5mm 로 넣고 pos 를 구멍 가운데로 보면 바닥을 잘못 잡는다(DC모터 cross 는 len None·pos 가 모터 면 위치, hammerbattle 3번 오탐 2026-12-11)
                    hp, hd = wr(h, hc); hd = hd / (np.linalg.norm(hd) or 1.0)
                    if abs(abs(float(np.dot(d, hd))) - 1) > 0.02: continue
                    w = pos - hp; t0 = float(np.dot(w, hd))
                    if float(np.linalg.norm(w - t0 * hd)) > lat: continue
                    _hf = float(np.dot(d, hd)) * ln / 2; a, b = sorted((t0 - _hf, t0 + _hf))   # 구멍 pos·돌기 pos 모두 깊이·길이의 가운데
                    if min(b, hl / 2) - max(a, -hl / 2) > ov and b > hl / 2 + tol:
                        key = (id(q), c["id"], id(h), hc["id"])
                        if key in seen: continue
                        seen.add(key)
                        if id(q) not in cur and id(h) not in cur: continue
                        mine = sorted(cur[id(x)] for x in (q, h) if id(x) in cur)
                        out.append((mine, "%s %s 가 %s %s 막힌 구멍(깊이 %.0f)의 바닥을 %.1fmm 뚫고 지나감 — 막힌 구멍은 깊이까지만 들어간다" % (q.n, c["id"], h.n, hc["id"], hl, b - hl / 2)))
    return out

def _drawn_pose(A, q, k):
    """뷰어가 k번에 실제로 그리는 자세 — guidecheck 와 같은 규칙: 그 번호만의 자세(poseAt)가 있으면 그것, 옆자리(side) 묶음이면 옆자리 자세, 아니면 최종 자세."""
    import stepchecks_technic as stepchecks
    from asmlib_technic import euler_to_R
    p, R = stepchecks.pose_at(A, q, k); ex = q.extra or {}
    pa = (ex.get("poseAt") or {}).get(str(k)); sd = ex.get("side")
    if pa and q.step.index <= k: return np.array(pa["p"], float), euler_to_R(pa["r"])
    if sd and q.step.index <= k < sd["until"]: return np.array(sd["p"], float), euler_to_R(sd["r"])
    return p, R

def screen_pose(A, q, k):
    """뷰어가 k번 화면에 그리는 세계 자세(결합된 자리) — _drawn_pose 에 조립도 전체 변환(xform, k ≥ at)과 그 번호 화면 전체 띄움(meta lift)을 건 값. 도구가 "화면이 이렇게 그린다"고 믿는 자세의 한 곳이다."""
    p, R = _drawn_pose(A, q, k); p = np.array(p, float); R = np.array(R, float)
    xf = xform_at(A.meta, k)
    if xf and not (q.extra or {}).get("noXform"): M = np.array(xf["m"], float); p = M @ p + np.array(xf["t"], float); R = M @ R
    lf = float(((A.meta.get("lift") or {}).get(str(k))) or 0)
    if lf: p = p + np.array([0.0, lf, 0.0])
    return p, R

_GEAR_TOOTH = 2.5   # design-collision.js GEAR_TOOTH 와 같은 값
_HOVER, _HOVER_RECV = 22.0, 20.0   # 뷰어 기본 띄움(hovercheck_technic.py 와 같은 값)

def _body_obb(q, dims):
    """몸통 상자(중심 오프셋, 반치수) — dims 에는 돌기 길이가 들어 있어 돌기가 나온 쪽을 돌기 밑동 면까지 줄인다(joincheck.overlaps 와 같은 생각). 줄인 두께가 1mm 미만이면(T축처럼 부품 전체가 돌기) 줄이지 않는다."""
    d = np.array(dims[q.n], float) / 2; lo, hi = -d.copy(), d.copy()
    for c in q.conn.get("pegs", []):
        dl = np.array(c["dir"], float); ax = int(np.argmax(np.abs(dl)))
        if abs(dl[ax]) < 0.9: continue
        base = c["pos"][ax] - dl[ax] * (c.get("len") or 5) / 2
        if dl[ax] > 0: hi[ax] = min(hi[ax], base)
        else: lo[ax] = max(lo[ax], base)
    if np.any(hi - lo < 1.0): off, half = np.zeros(3), d
    else: off, half = (lo + hi) / 2, (hi - lo) / 2
    if "기어" in q.n:   # 기어는 이빨 깊이(GEAR_TOOTH 2.5mm, public/design-collision.js 150행과 같은 값)만큼 평면(x·z) 반폭을 줄여 본다 — 이빨 끝까지 꽉 찬 상자면 맞물리는 두 기어가 서로 막는 것으로 오탐. 축(y) 방향은 그대로
        half = half.copy(); half[0] = max(half[0] - _GEAR_TOOTH, 1.0); half[2] = max(half[2] - _GEAR_TOOTH, 1.0)
    return off, half

# 굽은 프레임은 몸통 상자(dims)가 굽은 틈 빈 곳까지 감싼다 — 이동 길 검사는 팔(다리)마다 얇은 상자로 쪼개 본다(해머배틀 16번 713프레임이 ㄷ자 135도 프레임 굽은 틈으로 내려오는 것이 "통과 못 함"으로 오탐, 2026-12-11).
#   (프레임 이름: 로컬 상자 [(중심, 반치수, 로컬 회전 열 3개)…]) — 135도 프레임 구멍 h1~h3 가 45° 짧은 팔, h4~h9 가 곧은 긴 팔(홀 피치 10, 폭 10, 두께 5).
_s2 = 2 ** -0.5
_BENT_LEGS = {"2열브라켓": [   # ㄴ자: 밑판(y −12.5~−7.5) + 세로 벽(z −15~−10). 꽉 찬 상자면 벽에 옆에서 끼우는 프레임이 빈 곳을 지나며 오탐(빅핸드 26번, 2026-12-17)
    (np.array([0.0, -10.0, 0.0]), np.array([10.0, 2.5, 15.0]), np.eye(3)), (np.array([0.0, 0.0, -12.5]), np.array([10.0, 12.5, 2.5]), np.eye(3))],
    "1열브라켓": [   # ㄱ자: 날개 두 장(y −15~−10, z −15~−10) — 꽉 찬 상자면 날개에 끼우는 부시가 오탐(autocatapult 38번)
    (np.array([0.0, -12.5, 0.0]), np.array([5.0, 2.5, 15.0]), np.eye(3)), (np.array([0.0, 0.0, -12.5]), np.array([5.0, 15.0, 2.5]), np.eye(3))],
    "135도 프레임": [
    (np.array([11.64, 0.0, 11.64]), np.array([30.0, 2.5, 5.0]), np.eye(3)),                                                              # 곧은 팔: x −18.4~41.6, z 6.6~16.6
    (np.array([-25.7, 0.0, -0.7]), np.array([17.5, 2.5, 5.0]), np.array([[_s2, 0, -_s2], [0, 1, 0], [_s2, 0, _s2]], float))]}          # 45° 짧은 팔(길이 35, 길이 방향 = (1,0,1)/√2)

for _n, _b in {"11프레임": [((0, 0, 0), (29, 1, 2.5)), ((0, 0, 0), (27.5, 1, 4))], "DC모터": [((0, -1.5, 0), (18.5, 17, 10)), ((25, 7, 0), (3.5, 1.5, 10)), ((-25, 7, 0), (3.5, 1.5, 10))],   # 프로보 테크닉: 귀 달린 모터·L 브라켓은 판·날개·귀로 쪼갠다(check_local_technic.js META_BOXES 와 같은 값)
               "22브라켓": [((0, -9, 0), (9.5, 0.5, 4.5)), ((9, 0, 0), (0.5, 9.5, 4.5))], "39브라켓": [((0, -4, 0), (9.5, 0.5, 9.5)), ((9, 0, 0), (0.5, 4.5, 9.5))]}.items():
    _BENT_LEGS[_n] = [(np.array(c, float), np.array(h, float), np.eye(3)) for c, h in _b]

_s = 2 ** -0.5
# 26브라켓 ㄴ자(밑판 h1~h6 y -9.25 + 벽 h7·h8 x 29.25) — 꽉 찬 상자면 벽 안쪽 빈 곳을 지나는 케이스·보드가 오탐(met12 23번, 2027-01-01)
_BENT_LEGS["26브라켓"] = [(np.array((0.0, -9.25, 0.0)), np.array((29.75, 0.5, 4.5)), np.eye(3)), (np.array((29.25, 0.0, 0.0)), np.array((0.5, 9.75, 4.5)), np.eye(3))]
_BENT_LEGS["135브라켓"] = [(np.array((6.72, -6.57, 0.0)), np.array((9.5, 0.5, 4.5)), np.eye(3)),
    (np.array((-9.71, 0.57, 0.0)), np.array((8.7, 0.5, 4.5)), np.array([[-_s, -_s, 0], [_s, -_s, 0], [0, 0, 1]]))]
_BENT_LEGS["DC모터(R-120)"] = _BENT_LEGS["DC모터"]   # 테크닉 LIST 이름 — 같은 귀 달린 모터(57x37x20)
_BENT_LEGS["L2X2"] = [(np.array((0.0, -9.0, 0.0)), np.array((9.5, 0.5, 4.5)), np.eye(3)), (np.array((9.0, 0.0, 0.0)), np.array((0.5, 9.5, 4.5)), np.eye(3))]   # 테크닉: 눕힌 판 + 세운 판(check_local_technic.js 와 같은 값)
_BENT_LEGS["8볼트"] = [(np.array((0.0, -0.6, 0.0)), np.array((1.5, 4.0, 1.5)), np.eye(3)), (np.array((0.0, 4.0, 0.0)), np.array((2.5, 0.6, 2.5)), np.eye(3))]   # 프로보 테크닉 8볼트: 몸통 + 머리(기울여 끼운 볼트의 네모 모서리 오탐)

_BENT_LEGS["건전지 케이스"] = [(np.array((0.0, -5.5, 0.0)), np.array((37.5, 1.0, 32.5)), np.eye(3)), (np.array((0.0, 1.0, 0.0)), np.array((32.0, 5.5, 35.5)), np.eye(3))]   # 프로보 테크닉: 구멍 날개 + 몸통(폭 64) — 꽉 찬 상자면 날개 밑 지지대를 몸통이 지나는 것으로 오탐
_BENT_LEGS["L탭2X3"] = [(np.array((0.0, -14.0, 0.0)), np.array((9.5, 0.5, 4.5)), np.eye(3)), (np.array((9.0, 0.0, 0.0)), np.array((0.5, 14.5, 4.5)), np.eye(3))]   # 테크닉: 눕힌 판 + 세운 판
_BENT_LEGS["CPU보드"] = [(np.array((0.0, -4.0, 0.0)), np.array((38.0, 1.0, 29.0)), np.eye(3)), (np.array((0.0, 1.0, 0.0)), np.array((30.0, 4.0, 29.0)), np.eye(3))]   # 테크닉: 귀 판(구멍) + 몸통(폭 60) — 꽉 찬 상자면 귀 위 너트를 몸통 통과로 오탐
_BENT_LEGS["휠"] = [(np.array(c, float), np.array(h, float), np.eye(3)) for c, h in (((0, 4, 0), (18, 1, 18)), ((0, 0, 0), (3.9, 5, 3.9)), ((17, 0, 0), (1, 5, 6)), ((-17, 0, 0), (1, 5, 6)), ((0, 0, 17), (6, 5, 1)), ((0, 0, -17), (6, 5, 1)))]   # 테크닉 휠 단품: 앞판(2) + 허브 + 테 — 뒷면은 파여 너트가 들어간다(make-metasky-parts.mjs technicRim)

_SHAPES = None
def _shapes():
    """화면 검사와 같은 부품 모양(public/design-collision.js coreBoxes) {이름: [(로컬 중심, 반치수, 로컬 회전)]} — brand_shapes.js 가 낸다."""
    global _SHAPES
    if _SHAPES is None:
        import subprocess
        r = subprocess.run(["node", "brand_shapes.js", "conn_brand_프로보_테크닉.json", "dims_technic.json"], capture_output=True, text=True, encoding="utf-8", cwd=HERE, check=True)
        _SHAPES = {}
        for n, bs in json.loads(r.stdout).items():
            out = []
            for b in bs:
                y, z = np.radians(b["ry"]), np.radians(b["rz"])
                R = np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]]) if b["rz"] else np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]])
                out.append((np.array(b["c"], float), np.array(b["h"], float), R))
            _SHAPES[n] = out
    return _SHAPES

def _body_segs(q, dims):
    """이동 길 검사용 몸통 상자 목록 [(로컬 중심, 반치수, 로컬 회전)] — 접은 경첩은 접힌 날개, 모양 규칙이 있는 부품은 화면과 같은 모양, 여기만의 굽은 부품(_BENT_LEGS), 나머지는 _body_obb 한 상자."""
    if (q.conn or {}).get("legs"): return q.conn["legs"]   # 접은 경첩(partlib.folded)
    if q.n in _shapes(): return _shapes()[q.n]
    if q.n in _BENT_LEGS: return _BENT_LEGS[q.n]
    off, half = _body_obb(q, dims); return [(off, half, np.eye(3))]

def _path_hit(sg_m, pm, Rm, u, hv, sg_o, po, Ro, margin, step):
    """sg_m 이 pm + u×hv → pm 으로 곧게 내려오며 sg_o 를 margin 넘게 파고드는 첫 거리(없으면 None)."""
    import cubo_joint_check_technic as cj
    def world(sg, p, R): return [(p + R @ c, np.maximum(h - margin, 0.02), R @ Rl) for c, h, Rl in sg]
    wm, wo = world(sg_m, pm, Rm), world(sg_o, po, Ro)
    ext = lambda h, R: np.abs(R) @ h
    oc = np.array([c for c, h, R in wo]); oe = np.array([ext(h, R) for c, h, R in wo])
    pairs = []
    for cm_, hm_, Rm_ in wm:   # 지나는 길 전체가 안 닿는 상자 쌍은 먼저 뺀다
        e = ext(hm_, Rm_); lo, hi = np.minimum(cm_, cm_ + u * hv) - e, np.maximum(cm_, cm_ + u * hv) + e
        for i in np.nonzero(np.all((oc + oe > lo) & (oc - oe < hi), axis=1))[0]: pairs.append((cm_, hm_, Rm_, e, i))
    if not pairs: return None
    for sd in np.arange(hv, 0.5, -step):
        for cm_, hm_, Rm_, e, i in pairs:
            co_, ho_, Ro_ = wo[i]
            if np.all(np.abs(cm_ + u * sd - co_) < e + oe[i]) and cj._pen(cm_ + u * sd, Rm_, hm_, co_, Ro_, ho_) > 0: return sd
    return None

def sweep_bad(A, k, step=0.5, margin=0.05, lat=1.5):
    """k번에 새로 놓이는 부품이 결합 전(제자리 + dir×hover) → 제자리로 곧게 내려오는 길에서 이미 있는 다른 부품의 몸통을 지나가는지(사용자 지시 2026-12-11 "물리법칙을 기반으로 통과 못하는 거 막아" — steercar 18번: 서보혼이 17프레임보다 먼저 끼워지고 T축 밑동(머리) 쪽으로 꿰어졌는데 hovercheck·겹침 검사는 제자리 자세·hover 수치만 봐 0건이었다).
    길 위의 장애물 = 앞 번호 부품(제자리) + 같은 번호에서 joinOrder 가 더 작은 부품(제자리) + joinOrder 가 더 큰 부품(아직 자기 띄운 자리). 같은 joinOrder 끼리는 같이 내려오므로 보지 않는다.
    지나가도 되는 것은 구멍·돌기로 끼는 것뿐: 같은 축에서 내 돌기가 상대 구멍으로 들어가면(돌기가 앞장서야 함 = 이동 방향 t·돌기 방향 d > 0, 막힌 구멍은 바닥 쪽으로) 통과, 내 구멍에 상대 돌기를 꿰는 것은 돌기 끝 쪽에서 와야 한다(t·d < 0) — 밑동(T축 머리 등) 쪽에서 꿰면 막힌다. 양 끝을 쓰는 '축'은 방향을 안 따진다.
    seated·noGuide·side·settleDir·poseAt(그 번호) 부품은 길이 없어 뺀다. [(화면 부품 키들, 설명)]"""
    import stepchecks_technic as stepchecks, cubo_joint_check_technic as cj
    dims = stepchecks._dims(); out = []
    cur = A.steps[k - 1].parts
    def mover(q):
        e = q.extra or {}
        if not e.get("dir") or e.get("seated") or (e.get("noGuide") and not e.get("carriedByHost")) or e.get("side") or e.get("settleDir") is not None or e.get("move") or str(k) in (e.get("poseAt") or {}): return None
        u = np.array(e["dir"], float); n = np.linalg.norm(u)
        if n < 1e-6: return None
        return u / n, float(e.get("hover") or (_HOVER_RECV if e.get("recv") else _HOVER)), int(e.get("joinOrder") or 1)
    mm_k = A.steps[k - 1].kw.get("moveMade") or {}
    def _mm_mover(o):
        e = mm_k.get("%d:%d" % (o.step.index, o.step.parts.index(o)))
        if not e or not e.get("dir") or not e.get("hover"): return None
        u = np.array(e["dir"], float); n = np.linalg.norm(u)
        if n < 1e-6: return None
        return u / n, float(e["hover"]), e.get("order") or e.get("joinOrder") or 1   # moveMade 묶음의 재생 순서는 항상 1 (design-assembly.js playOrders)
    mv = {id(q): mover(q) for q in cur if q.n in dims}
    allp = [q for j in range(1, k + 1) for q in A.steps[j - 1].parts if q.conn and q.n in dims and not _hidden_at(q, k) and not (q.extra or {}).get("copyOf")]
    fin = {id(q): tuple(np.array(v, float) for v in _drawn_pose(A, q, k)) for q in allp}
    body = {id(q): _body_obb(q, dims) for q in allp}
    def wconn(q, kind):
        p, R = fin[id(q)]
        return [(p + R @ np.array(c["pos"], float), R @ np.array(c["dir"], float), c) for c in q.conn.get(kind, [])]
    def key(q): return "%d:%d" % (q.step.index, q.step.parts.index(q))
    seen = set()
    for m in cur:
        s = mv.get(id(m))
        if not s or id(m) not in fin: continue
        u, hv, od = s; t = -u                       # 이동 방향(결합 전 → 제자리)
        pm, Rm = fin[id(m)]; off, half = body[id(m)]; cm0 = pm + Rm @ off
        # 이동 길 전체를 덮는 AABB(빠른 걸러내기)
        ext = np.abs(Rm) @ half; lo_m = np.minimum(cm0, cm0 + u * hv) - ext - 1; hi_m = np.maximum(cm0, cm0 + u * hv) + ext + 1
        for o in allp:
            if o is m: continue
            so = mv.get(id(o)) if o.step.index == k else _mm_mover(o)   # 앞 번호 부품도 이 번호 moveMade 로 떠 있으면(dir·hover) 자기 순서가 올 때까지 띄운 자리에 있는 장애물이다
            if so and so[2] == od: continue
            po, Ro = fin[id(o)]; oo, ho = body[id(o)]; co = po + Ro @ oo
            if so and so[2] > od: co = co + so[0] * so[1]   # 아직 띄운 자리에 떠 있다
            ext_o = np.abs(Ro) @ ho
            if np.any(co + ext_o < lo_m) or np.any(co - ext_o > hi_m): continue
            # 구멍·돌기로 끼는 짝이면 통과(방향 조건 포함)
            ok = wrong = None
            for (X, Y, mine_peg) in ((m, o, True), (o, m, False)):
                for pp, d, c in wconn(X, "pegs"):
                    d = d / (np.linalg.norm(d) or 1.0)
                    for hp, hd, hc in wconn(Y, "holes"):
                        hd = hd / (np.linalg.norm(hd) or 1.0)
                        if abs(abs(float(d @ hd)) - 1) > 0.02: continue
                        w = pp - hp
                        if float(np.linalg.norm(w - float(w @ hd) * hd)) > lat: continue
                        # 깊이: 이동 길 전체에서 돌기 구간이 구멍 깊이에 한 번도 닿지 않으면 끼는 짝이 아니다(30서포트 위쪽 수나사 ↔ 아래 메인보드 구멍, met06 12번)
                        sv = so[0] * so[1] if (so and so[2] > od) else np.zeros(3)   # 상대가 아직 떠 있는 자리
                        half_p, hl2, rel = float(c.get("len") or 0) / 2, float(hc.get("len") or 0) / 2, float(w @ hd)
                        r0, r1 = [rel + float(v @ hd) * (1 if mine_peg else -1) for v in (u * hv - sv, -sv)]   # 내려오기 시작 → 끝의 상대 위치
                        if hl2 and (min(r0, r1) - half_p >= hl2 or max(r0, r1) + half_p <= -hl2): continue
                        both = X.n == "축"   # 양 끝을 쓰는 통과 축
                        if mine_peg: good = (float(t @ d) > 0 or both) and (hc.get("through", True) or float(d @ hd) > 0)   # 내 돌기가 앞장서서 구멍으로
                        else: good = float(t @ d) < 0 or both                                                               # 내 구멍이 상대 돌기 끝 쪽에서 와서 꿰임
                        if good: ok = True
                        else: wrong = (X, Y, mine_peg)
            if ok: continue
            # 길 위 충돌: 몸통 상자를 margin 줄여 step 간격으로 훑는다(제자리 근처 1mm 는 맞댐이라 뺀다)
            sh_o = (so[0] * so[1]) if (so and so[2] > od) else 0.0; hit = None
            hit = _path_hit(_body_segs(m, dims), pm, Rm, u, hv, _body_segs(o, dims), po + sh_o, Ro, margin, step)
            if hit is None: continue
            kk = (id(m), id(o))
            if kk in seen: continue
            seen.add(kk)
            if wrong:
                X, Y, mine_peg = wrong
                msg = "%s 가 %s 와 밑동(머리) 쪽에서 끼워져 막힘 — 구멍은 돌기·축의 끝 쪽에서만 꿰어진다(끝 쪽에서 오게 순서·dir 을 바꾼다)" % (m.n, o.n) if not mine_peg else "%s 의 돌기가 %s 구멍으로 들어가는 방향이 거꾸로라 막힘 — 돌기 끝이 앞장서야 한다" % (m.n, o.n)
            else:
                msg = "%s 가 결합 전(%.0fmm 위)에서 제자리로 내려오는 길에 %s 의 몸통이 있어 지나갈 수 없음(joinOrder %d) — 부품이 다른 부품 몸통을 통과함, 끼우는 순서·방향을 바꾼다" % (m.n, hv, o.n, od)
            out.append(([key(m), key(o)], msg))
    # 옮기는 묶음(moveMade)이 결합 전에 낮게 떠 있는 새 부품을 뚫고 내려오는 것(사용자 2027-01-02, met21 17번 너트 — 위 검사는 새 부품만 움직이는 쪽으로 봤다)
    for _e in mm_k.values():
        if not _e.get("dir") or float(_e.get("hover") or 0) <= 1: continue
        _u = np.array(_e["dir"], float) / np.linalg.norm(_e["dir"])
        for q in cur:
            x = q.extra or {}
            if x.get("dir") and float(np.dot(x["dir"], _u)) > 0.9 and float(x.get("hover") or (_HOVER_RECV if x.get("recv") else _HOVER)) < float(_e["hover"]):
                rec = ([key(q)], "%s 이 옮겨 오는 묶음보다 낮게 떠 있어 묶음이 뚫고 지나감 — 띄움을 묶음 띄움보다 크게" % q.n)
                if rec not in out: out.append(rec)
    # 옮겨 오는 묶음에 이번 번호 볼트를 끼우면 볼트 축 방향으로 들어와야 한다(옆에서 밀려 들어오면 볼트·너트 사이에 없다, 사용자 2027-01-02)
    for _key, _e in mm_k.items():
        if not _e.get("dir") or float(_e.get("hover") or 0) <= 1: continue
        _u = np.array(_e["dir"], float) / np.linalg.norm(_e["dir"])
        _o = next((q for q in allp if key(q) == _key), None)
        if _o is None: continue
        for b in cur:
            if "볼트" not in b.n or not (b.extra or {}).get("dir") or b.step is _o.step: continue
            for bp, bd, _c in wconn(b, "pegs"):
                if any(abs(float(np.dot(hd, bd))) > 0.95 and np.linalg.norm(np.cross(hp - bp, bd)) < 1 and abs(float(np.dot(hp - bp, bd))) < 12 for hp, hd, _h in wconn(_o, "holes")) and abs(float(np.dot(_u, bd))) < 0.9:
                    rec = ([key(_o), key(b)], "%s 이 %s 축이 아니라 옆에서 들어옴 — move_made 의 dir 을 볼트 축으로(결합 부품은 볼트와 너트 사이)" % (_o.n, b.n))
                    if rec not in out: out.append(rec)
    return out

def float_no_target(A):
    """화면은 방향(dir)이 있는 새 부품을 안내점(marks)·hover 가 없어도 기본 띄움(22mm)만큼 띄워 그린다. 안내점이 없으면 어디에 끼우려고 뜬 것인지 알 수 없어, 가만히 있어야 할 부품이 혼자 떠 있게 된다(포뮬러원 3번 블록 2 가 22mm 떠 블록 1 과 높이가 달라 결합이 대각선으로 보인 사고, 2026-11-17)."""
    out = []
    for k, st in enumerate(A.steps, 1):
        keys, names = [], []
        for i, q in enumerate(st.parts):
            ex = q.extra or {}
            if not ex.get("dir") or ex.get("seated") or ex.get("noGuide") or ex.get("hover") or ex.get("recv") or (ex.get("move") or {}).get("at") == k or ex.get("moveGuide") or ex.get("loose"): continue
            if ex.get("marks"): continue   # settleMarks 는 5번(settling)에서만 쓰여 3번 띄움과 무관
            keys.append("%d:%d" % (k, i)); names.append(q.n)
        if keys: out.append((k, keys, "%s %d개: 방향(dir)만 있고 안내점(marks)·hover 가 없어 화면이 기본 띄움 22mm 를 건다 — 가만히 있을 부품이면 dir 을 빼거나 hover 를 주고, 끼울 부품이면 안내점을 준다" % ("·".join(sorted(set(names))), len(keys))))
    return out

def tool_pose(A):
    """번호별 '도구가 본 화면 자세' {번호: {부품 키: [x, y, z, rx, ry, rz]}} — 앞 번호와 달라진 부품만 적는다(화면은 1번부터 차례로 덮어 읽는다). 화면(design-assembly.js)이 실제로 그리는 자세와 대조해 5mm·15° 넘게 다르면 '도구-화면' 칩에 뜬다."""
    from asmlib_technic import R_to_euler
    last = {}; out = {}
    for k in range(1, len(A.steps) + 1):
        for j in range(1, k + 1):
            for i, q in enumerate(A.steps[j - 1].parts):
                p, R = screen_pose(A, q, k); v = [round(float(x), 1) for x in p] + [round(float(x), 1) for x in R_to_euler(R)]
                key = "%d:%d" % (j, i)
                if last.get(key) != v: last[key] = v; out.setdefault(str(k), {})[key] = v
    fin = len(A.steps) + 1   # 완성 화면에만 따로 준 자세(poseAt[len+1], minidump 적재함) — 화면이 그것을 그리므로 도구도 같은 값을 본다
    if xform_at(A.meta, fin) != xform_at(A.meta, len(A.steps)):   # 완성 화면만 기울이는 xform(prt01) — 도구도 같은 자세를 적는다
        import stepchecks_technic as stepchecks
        for j, st in enumerate(A.steps, 1):
            for i, q in enumerate(st.parts):
                p, R = (np.array(v, float) for v in stepchecks.pose_at(A, q, len(A.steps)))   # 완성은 번호가 아니라 pose_at(fin) 이 없다 — 끝 번호 자세에 완성 변환을 건다(IndexError 로 자세 대조가 통째로 꺼졌다, 디펜더·퍼피 2026-12-30)
                if not (q.extra or {}).get("noXform"): M = np.array((xform_at(A.meta, fin) or {}).get("m", np.eye(3)), float); p = M @ p + np.array((xform_at(A.meta, fin) or {}).get("t", (0, 0, 0)), float); R = M @ R
                p = p + np.array([0.0, float(((A.meta.get("lift") or {}).get(str(fin))) or 0), 0.0])
                out.setdefault(str(fin), {})["%d:%d" % (j, i)] = [round(float(x), 1) for x in p] + [round(float(x), 1) for x in R_to_euler(R)]
    for n, st in enumerate(A.steps, 1):
        for i, q in enumerate(st.parts):
            pa = ((q.extra or {}).get("poseAt") or {}).get(str(fin))
            if not pa: continue
            from asmlib_technic import euler_to_R
            p = np.array(pa["p"], float); R = np.array(euler_to_R(pa["r"]), float); xf = xform_at(A.meta, fin)
            if xf and not q.extra.get("noXform"): M = np.array(xf["m"], float); p = M @ p + np.array(xf["t"], float); R = M @ R
            p = p + np.array([0.0, float(((A.meta.get("lift") or {}).get(str(fin))) or 0), 0.0])
            out.setdefault(str(fin), {})["%d:%d" % (n, i)] = [round(float(x), 1) for x in p] + [round(float(x), 1) for x in R_to_euler(R)]
    return out

def tool_pre(A):
    """번호별 '도구가 계산한 결합 전(떠 있는) 자리' {번호: {부품 키: [x, y, z]}} — 그 번호의 moveMade 로 옮겨지는 부품만: 옮긴 뒤 자리 + dir × hover(화면 규칙과 같다: move.hover). 화면이 실제로 그리는 떠 있는 자리와 5mm 넘게 다르면 '도구-화면' 칩이 붉게 뜬다(battlebike 22번: 뷰어가 seated 축만 제자리에 둠, 2026-12-10)."""
    out = {}
    for k, st in enumerate(A.steps, 1):
        for key, e in (st.kw.get("moveMade") or {}).items():
            try: si, pi = map(int, key.split(":")); q = A.steps[si - 1].parts[pi]
            except Exception: continue
            if not e.get("dir") or not e.get("hover"): continue
            p, _R = screen_pose(A, q, k); u = np.array(e["dir"], float); u = u / (np.linalg.norm(u) or 1.0); off = u * float(e["hover"])
            xf = xform_at(A.meta, k)
            if xf and not (q.extra or {}).get("noXform"): off = np.array(xf["m"], float) @ off
            out.setdefault(str(k), {})[key] = [round(float(x), 1) for x in (np.array(p, float) + off)]
    return out

LAST_TOOLPRE = {}
LAST_TOOLPOSE = {}   # collect() 가 마지막으로 계산한 tool_pose — write_entry 가 같은 조립도의 def.toolPose 로 쓴다

_MP_CACHE = {}   # (id(A), k, lat, ov, drawn) → (pairs, byid) — 같은 조립도·같은 번호를 split_bad·shaft_gaps·move_hover_bad 가 되풀이 재던 것을 한 번만 잰다(A 는 collect 가 도는 동안 자세가 바뀌지 않는다)

def _mate_pairs(A, k, lat=1.5, ov=0.5, drawn=False):
    ck = (id(A), k, lat, ov, drawn)
    if ck not in _MP_CACHE:
        _MP_CACHE[ck] = _mate_pairs_calc(A, k, lat, ov, drawn)
    pr, by = _MP_CACHE[ck]
    return set(pr), dict(by)

def _mate_pairs_calc(A, k, lat=1.5, ov=0.5, drawn=False):
    """k번 화면(최종 자세)에서 돌기가 다른 부품의 구멍 안에 들어가 결합된 쌍들 {frozenset({id(돌기 부품), id(구멍 부품)})} 와 id → 부품. occupied_holes 와 같은 기준."""
    import stepchecks_technic as stepchecks
    allp = [q for j in range(1, k + 1) for q in A.steps[j - 1].parts if q.conn and not _hidden_at(q, k)]
    pose = {id(q): (_drawn_pose(A, q, k) if drawn else stepchecks.pose_at(A, q, k)) for q in allp}
    def wr(q, c):
        p, R = pose[id(q)]; return p + R @ np.array(c["pos"], float), R @ np.array(c["dir"], float)
    holes = []
    for h in allp:
        for hc in h.conn.get("holes", []):
            hp, hd = wr(h, hc); holes.append((h, hp, hd / (np.linalg.norm(hd) or 1.0), float(hc.get("len") or 0) or 5.0))
    pairs = set()
    _HP = np.array([h_[1] for h_ in holes], float).reshape(-1, 3); _HD = np.array([h_[2] for h_ in holes], float).reshape(-1, 3); _HL = np.array([h_[3] for h_ in holes], float)
    for q in allp:
        for c in q.conn.get("pegs", []):
            ln = float(c.get("len") or 0)
            if ln <= 0: continue
            pos, d = wr(q, c); d = d / (np.linalg.norm(d) or 1.0)
            # 속도: 구멍 전부를 numpy 한 번에 걸러 후보만 아래 원래 식(그대로)으로 판정한다 — 문턱을 원래보다 1e-6 넉넉히 잡아 결과가 같다
            _w = pos - _HP; _t = np.einsum("ij,ij->i", _w, _HD)
            _ok = (np.abs(np.abs(_HD @ d) - 1) <= 0.02 + 1e-6) & (np.abs(_t) <= ln + _HL + 1 + 1e-6) & (np.linalg.norm(_w - _t[:, None] * _HD, axis=1) <= lat + 1e-6)
            for h, hp, hd, hl in (holes[_i] for _i in np.nonzero(_ok)[0]):
                if h is q or abs(abs(float(np.dot(d, hd))) - 1) > 0.02: continue
                w = pos - hp; t0 = float(np.dot(w, hd))
                if abs(t0) > ln + hl + 1 or float(np.linalg.norm(w - t0 * hd)) > lat: continue
                _hf = float(np.dot(d, hd)) * ln / 2; a, b = sorted((t0 - _hf, t0 + _hf))   # 돌기 pos 는 길이의 가운데(K3) → 구간은 pos ± len/2
                if min(b, hl / 2) - max(a, -hl / 2) > ov: pairs.add(frozenset((id(q), id(h))))   # 구멍 pos 도 깊이의 가운데 → 구간 ±hl/2(occupied_holes 와 같음). ±hl 로 재면 끝이 맞닿기만 한 돌기를 꽂힘으로 셌다(mantis 17번 2단블록 ↔ 25프레임 분리 오탐)
    return pairs, {id(q): q for q in allp}

def shallow_bad(A, k, tol=2.0, lat=1.5, ov=0.5):
    """k번 화면(최종 자세)에서 돌기가 받는 구멍에 끝까지 안 들어간 곳(사용자 지시 2026-12-10, battlebike 20번: 판을 3mm 바깥에 멈춰 돌기가 3mm 덜 들어갔는데 겹침 0 이라 경고가 없었다).
    _mate_pairs_calc 와 같은 짝·구간 식: 돌기 구간(pos±len/2)과 구멍 구간(±hl/2)의 겹침이 ov 넘으면 결합 쌍이고, 모자람 = min(돌기 길이, 구멍 깊이) − 겹침 이 tol(mm) 넘으면 위반.
    축·볼트·너트·리벳·모터 돌기는 여러 부품을 지나거나 길이가 구멍보다 길어 뺀다(occupied_holes 와 같음). 허용치 tol=2.0 — 26개 조립도 실측 모자람: 정상 0.0, 가장 큰 것 kidknight 1.5·trike 1.0(작은 어긋남), 사고 battlebike 3.0 → 그 사이 2.0.
    반환 [(부품 키 "번호:순서" 들, 설명)]"""
    import stepchecks_technic as stepchecks
    where = {id(p): "%d:%d" % (j, i) for j in range(1, k + 1) for i, p in enumerate(A.steps[j - 1].parts)}   # 이어받은 앞 번호 부품도 자기 번호:순서 키로 표시한다
    allp = [q for j in range(1, k + 1) for q in A.steps[j - 1].parts if q.conn and not _hidden_at(q, k)]
    pose = {id(q): stepchecks.pose_at(A, q, k) for q in allp}
    def wr(q, c):
        p, R = pose[id(q)]; return p + R @ np.array(c["pos"], float), R @ np.array(c["dir"], float)
    holes = []
    for h in allp:
        for hc in h.conn.get("holes", []):
            hp, hd = wr(h, hc); holes.append((h, hc["id"], hp, hd / (np.linalg.norm(hd) or 1.0), float(hc.get("len") or 0) or 5.0))
    out = {}
    for q in allp:
        if q.n in _SHAFTY or re.search(r"축|볼트|너트|리벳", q.n): continue
        for c in q.conn.get("pegs", []):
            ln = float(c.get("len") or 0)
            if ln <= 0: continue
            pos, d = wr(q, c); d = d / (np.linalg.norm(d) or 1.0)
            for h, hid, hp, hd, hl in holes:
                if h is q or abs(abs(float(np.dot(d, hd))) - 1) > 0.02: continue
                w = pos - hp; t0 = float(np.dot(w, hd))
                if abs(t0) > ln + hl + 1 or float(np.linalg.norm(w - t0 * hd)) > lat: continue
                _hf = float(np.dot(d, hd)) * ln / 2; a, b = sorted((t0 - _hf, t0 + _hf)); o = min(b, hl / 2) - max(a, -hl / 2)
                short = min(ln, hl) - o
                if short > tol:   # 사이에 낀 다른 부품의 구멍(판 두께)을 지나간 만큼은 모자람이 아니다(10서포트 → 건전지 케이스 날개 → 20서포트, met11 20번)
                    for g, _gid, gp, gd, gl in holes:
                        if g is q or g is h or abs(abs(float(np.dot(d, gd))) - 1) > 0.02: continue
                        u = pos - gp; s0 = float(np.dot(u, gd))
                        if float(np.linalg.norm(u - s0 * gd)) > lat: continue
                        _gf = float(np.dot(d, gd)) * ln / 2; e, f_ = sorted((s0 - _gf, s0 + _gf)); short -= max(0.0, min(f_, gl / 2) - max(e, -gl / 2))
                if o > ov and short > tol:
                    out.setdefault((id(q), c["id"], id(h), hid), (q, c["id"], h, hid, short))
    res = []
    for q, pid, h, hid, short in out.values():
        res.append(([where[id(q)], where[id(h)]], "%s %s 돌기가 %s %s 구멍에 %.1fmm 덜 들어감(돌기 길이·구멍 깊이 중 짧은 쪽까지 들어가야 함)" % (q.n, pid, h.n, hid, short)))
    return res

def split_bad(A):
    """결합이 된 것인데 다른 곳으로 이동(합치기)할 때 분리되는 것(사용자 지시 2026-11-10: 10번에서 합쳐진 축이 11번 합치기에서 유닛과 따로 내려와 있었다). [(번호, 부품 키 목록, 설명)]
    ① 제자리(seated)로 그려지는 부품이 move 로 옮겨 붙는 번호인데 moveGuide·noGuide 가 없어 묶음과 같이 안 뜨는 것(화면 코드: seated 분기가 먼저 걸려 제자리에 남는다)
    ② 앞 번호(k−1)에서 돌기↔구멍으로 결합돼 있던 두 부품이, 이동(move)이 있는 k번에서 결합이 풀린 것(한쪽만 옮겨짐)."""
    out = []
    for q in A.parts:
        ex = q.extra or {}
        if ex.get("seated") and "move" in ex and not (ex.get("moveGuide") or ex.get("noGuide")):
            at = int(ex["move"]["at"]); si = q.step.index; pi = A.steps[si - 1].parts.index(q)
            out.append((at, ["%d:%d" % (si, pi)], "%s(%d번)는 제자리(seated)라 %d번 합치기 이동에서 묶음과 같이 안 뜨고 따로 남음 — moveGuide·noGuide 를 켠다" % (q.n, si, at)))
    moved_at = {}
    for q in A.parts:
        mv = (q.extra or {}).get("moves") or ([q.extra["move"]] if "move" in (q.extra or {}) else [])
        for m in mv: moved_at.setdefault(int(m["at"]), set()).add(id(q))
    for k in sorted(moved_at):
        if k < 2: continue
        try:
            prev, _ = _mate_pairs(A, k - 1, drawn=True); now, byid = _mate_pairs(A, k, drawn=True)   # 화면이 그리는 자세로 잰다(poseAt 로 세워 이어지는 부품을 pose_at 은 못 읽어 7번 분리 4건을 거짓으로 냈다 — 2026-11-17)
        except Exception: continue   # 옛 형식 조립도는 자세를 못 구하면 건너뛴다
        for pr in sorted(prev - now, key=lambda s: sorted(map(str, s))):
            ids = list(pr)
            if not all(i in byid for i in ids): continue
            if not any(i in moved_at[k] for i in ids): continue   # 둘 다 안 움직였으면 이 번호 때문이 아니다
            a, b = byid[ids[0]], byid[ids[1]]
            keys = ["%d:%d" % (x.step.index, A.steps[x.step.index - 1].parts.index(x)) for x in (a, b)]
            out.append((k, keys, "%s(%d번)와 %s(%d번)는 %d번에 결합돼 있었는데 %d번 이동으로 떨어짐 — 같이 옮겨야 한다" % (a.n, a.step.index, b.n, b.step.index, k - 1, k)))
    seen = {(o[0], tuple(o[1])) for o in out}
    for k in range(2, len(A.steps) + 1):   # ③ 이유와 상관없이: 앞 번호 화면에서 꽂혀 있던 쌍이 이번 번호 화면에서 떨어져 그려지면 분리(5번 리벳이 벽에서 빠져 떠 있던 사고, 2026-11-14)
        try:
            prev, _ = _mate_pairs(A, k - 1, drawn=True); now, byid = _mate_pairs(A, k, drawn=True)
        except Exception: continue
        for pr in sorted(prev - now, key=lambda s_: sorted(map(str, s_))):
            ids = list(pr)
            if not all(i in byid for i in ids): continue
            a, b = byid[ids[0]], byid[ids[1]]
            keys = ["%d:%d" % (x.step.index, A.steps[x.step.index - 1].parts.index(x)) for x in (a, b)]
            if (k, tuple(keys)) in seen: continue
            out.append((k, keys, "%s(%d번)와 %s(%d번)는 %d번 화면에서 꽂혀 있었는데 %d번 화면에서 떨어져 그려진다 — 분리됨" % (a.n, a.step.index, b.n, b.step.index, k - 1, k)))
    return out

def move_hover_bad(A):
    """앞 번호(k−1)에서 결합돼 있던 부품들이 이동(move)하는 k번에 서로 다른 거리·방향으로 떠서 오면 결합이 풀려 보인다 — [(번호, 부품 키 목록, 설명)]
    (사용자 지적 2026-11-14 배틀로봇 15번: 오른쪽 옆판 3단블록만 noGuide 라 move 에 hover 가 없으면 자기 hover 40 으로 떠 판·프레임에서 떨어졌다).
    화면(design-assembly.js 이동 띄움)과 같은 규칙: 띄움 = move.hover, 없으면 noGuide 부품은 자기 hover, 그것도 없으면 22. 방향 = move.dir."""
    out = []; moved = {}
    for q in A.parts:
        ex = q.extra or {}
        for m in (ex.get("moves") or ([ex["move"]] if "move" in ex else [])):
            if m.get("dir"): moved.setdefault(int(m["at"]), {})[id(q)] = (q, m)
    def off(q, m):
        ex = q.extra or {}; u = np.array(m["dir"], float); u = u / (np.linalg.norm(u) or 1.0)
        hv = m.get("hover") or (ex.get("hover") if ex.get("noGuide") else None) or 22
        return u * float(hv), float(hv)
    for k in sorted(moved):
        if k < 2: continue
        try: prev, _ = _mate_pairs(A, k - 1)
        except Exception: continue
        for pr in sorted(prev, key=lambda s: sorted(map(str, s))):
            ids = list(pr)
            if not all(i in moved[k] for i in ids): continue
            (a, ma), (b, mb) = moved[k][ids[0]], moved[k][ids[1]]
            (oa, ha), (ob, hb) = off(a, ma), off(b, mb)
            if float(np.linalg.norm(oa - ob)) > 0.5:
                keys = ["%d:%d" % (x.step.index, A.steps[x.step.index - 1].parts.index(x)) for x in (a, b)]
                out.append((k, keys, "%s(%d번)와 %s(%d번)는 %d번에 결합돼 있었는데 %d번 이동에서 띄우는 거리가 %g·%g 로 달라 떨어져 보임 — move 에 hover 를 같게 적는다" % (a.n, a.step.index, b.n, b.step.index, k - 1, k, ha, hb)))
    return out

def group_broken(A):
    """기록된 그룹(extra["moveGroup"] 같은 이름)이 풀리면 올린다 — [(번호, 부품 키 목록, 설명)] (사용자 지시 2026-11-14: 그룹이 된 것은 기록하고, 분리되면 경고).
    ① 같은 그룹이 이동하는 번호에 띄우는 거리·방향이 부품마다 다르다(한쪽만 떨어져 보인다)
    ② 이동 전후 그룹 안 부품끼리의 상대 자세(위치·회전)가 바뀐다(모양이 흐트러졌다)
    ③ 그룹의 일부만 따로 이동하는 번호가 있다(나머지는 그대로)"""
    import stepchecks_technic as stepchecks
    out = []; groups = {}
    for q in A.parts:
        g = (q.extra or {}).get("moveGroup")
        if isinstance(g, str) and g: groups.setdefault(g, []).append(q)
    key = lambda x: "%d:%d" % (x.step.index, A.steps[x.step.index - 1].parts.index(x))
    for g, ms in groups.items():
        if len(ms) < 2: continue
        ev = {}   # 부품 → 이동 번호 집합
        for q in ms: ev[id(q)] = {int(m["at"]) for m in ((q.extra.get("moves")) or ([q.extra["move"]] if "move" in q.extra else []))}
        allk = set().union(*ev.values())
        for k in sorted(allk):
            part = [q for q in ms if k in ev[id(q)]]; rest = [q for q in ms if k not in ev[id(q)]]
            if rest:   # ③
                out.append((k, [key(x) for x in ms], "그룹 '%s'의 %s 만 %d번에 따로 움직임 — %s 는 그대로라 결합이 풀림" % (g, "·".join(sorted({x.n for x in part})), k, "·".join(sorted({x.n for x in rest})))))
                continue
            offs = {}
            for q in part:   # ① 화면 규칙과 같은 띄움(move.hover → noGuide 면 자기 hover → 22)
                m = [m for m in ((q.extra.get("moves")) or [q.extra["move"]]) if int(m["at"]) == k][0]
                if not m.get("dir"): continue
                u = np.array(m["dir"], float); u = u / (np.linalg.norm(u) or 1.0)
                hv = float(m.get("hover") or (q.extra.get("hover") if q.extra.get("noGuide") else None) or 22); offs[id(q)] = (u * hv, hv, q)
            vs = list(offs.values())
            if vs and any(float(np.linalg.norm(v[0] - vs[0][0])) > 0.5 for v in vs[1:]):
                out.append((k, [key(v[2]) for v in vs], "그룹 '%s'가 %d번에 부품마다 띄우는 거리가 %s 로 달라 떨어져 보임 — move 에 hover 를 같게 적는다" % (g, k, "·".join("%s %g" % (v[2].n, v[1]) for v in vs))))
            try:   # ②
                a, b = part[0], None
                pa0, Ra0 = stepchecks.pose_at(A, a, k - 1); pa1, Ra1 = stepchecks.pose_at(A, a, k)
                par0 = {}   # 이동 전(k-1번)에 아직 결합 안 된 부품 쌍은 이동에서 처음 만나는 것이라 자세가 달라져도 정상(그룹 = 이미 결합된 것)
                def f0(x):
                    while par0.setdefault(x, x) != x: par0[x] = par0[par0[x]]; x = par0[x]
                    return x
                try:
                    for pr in _mate_pairs(A, k - 1)[0]:
                        i, j = list(pr); par0[f0(i)] = f0(j)
                except Exception: par0 = None
                for b in part[1:]:
                    if par0 is not None and f0(id(a)) != f0(id(b)): continue
                    pb0, Rb0 = stepchecks.pose_at(A, b, k - 1); pb1, Rb1 = stepchecks.pose_at(A, b, k)
                    d0 = Ra0.T @ (pb0 - pa0); d1 = Ra1.T @ (pb1 - pa1); r0 = Ra0.T @ Rb0; r1 = Ra1.T @ Rb1
                    rel = r0.T @ r1   # 경첩 회전: 결합한 채 한 축(판 법선 등)만 돌아 각도가 바뀐 것은 분리가 아니다(사용자 지시 2026-11-16, 21번 빨간 판이 모서리 리벳을 축으로 돎) — 상대 회전이 좌표축 하나를 중심으로 한 순수 회전이면 위치·방향 변화를 흐트러짐으로 세지 않는다
                    hinge = float(np.abs(rel - np.eye(3)).max()) > 0.01 and any(abs(float(rel[i][i]) - 1.0) < 0.01 for i in range(3))
                    if not hinge and (float(np.linalg.norm(d0 - d1)) > 0.5 or float(np.abs(r0 - r1).max()) > 0.01):
                        out.append((k, [key(a), key(b)], "그룹 '%s'의 %s·%s 가 %d번 이동 뒤 서로의 자리·방향이 달라져 결합이 풀림" % (g, a.n, b.n, k)))
            except Exception: pass
        # ④ 그룹은 새 결합으로 커질 뿐 풀리지 않는다(사용자 지시 2026-11-14: 또 결합이 되면 그룹이 수정) — 이동 번호부터 끝 번호까지 매 번호,
        #    그룹 부품이 모두 한 결합 덩어리(돌기↔구멍으로 이어진 연결 성분) 안에 있어야 한다. 덩어리가 커지는 것은 정상, 그룹 부품이 덩어리에서 떨어지면 풀림.
        k0 = min(allk) if allk else 0; seen = False
        for k in range(k0, len(A.steps) + 1):
            if k < 2: continue
            vis = [q for q in ms if q.step.index <= k and not _hidden_at(q, k)]
            if len(vis) < 2: continue
            try: pairs, byid = _mate_pairs(A, k)
            except Exception: break
            par = {}
            def find(x):
                while par.setdefault(x, x) != x: par[x] = par[par[x]]; x = par[x]
                return x
            for pr in pairs:
                i, j = list(pr); par[find(i)] = find(j)
            roots = {}
            for q in vis: roots.setdefault(find(id(q)), []).append(q)
            if len(roots) > 1:
                parts_ = sorted(roots.values(), key=len)
                out.append((k, [key(x) for x in ms], "그룹 '%s'이 %d번에 풀림 — %s 가 나머지(%s)와 결합이 끊어짐" % (g, k, "·".join(sorted({x.n for x in parts_[0]})), "·".join(sorted({x.n for x in parts_[-1]})))))
                break   # 한 번 풀리면 뒤 번호는 같은 경고를 반복하지 않는다
    return out

def shaft_gaps(A, k, lo=0.3, hi=5.0, lat=1.5):
    """축(T축·축)에 꿴 부품끼리는 면이 맞닿는다(K0 '면과 면은 자석처럼 붙는다') — k번 화면(결합된 자리)에서 덜 끼운 틈을 찾는다. [(부품 키 목록, 설명)]
    ① 축에만 달린 부품(다른 돌기·구멍 결합이 없는 기어·부시·바퀴·판)이 축 위 양쪽 이웃 어느 것과도 맞닿지 않고 가까운 쪽이 lo 넘게 hi 미만으로 떠 있다(그 사이를 다른 부품이 채우면 정상 — 사이에 낀 판·다른 T축 머리).
       블록·리벳으로 따로 붙은 부품은 그 결합이 자리를 정하므로 이웃과 떨어져 있어도 보지 않는다
    ② T축 머리가 처음 만나는 기어·프레임 면에서 lo 넘게 떠 있다(머리 안쪽 면이 면에 닿거나, 홀 테두리에 들어가 밑동이 면과 같으면 정상)
    hi(5mm = 프레임 한 장 두께)는 '일부러 띄운 칸'과 '덜 끼움'을 가르는 임의값이다. 셋 중 하나가 k번에 새로 놓였거나 한쪽만 옮겨져 새로 만난 것만 본다. 몸통 겹침은 check_local_technic.js 가 따로 잰다."""
    import stepchecks_technic as stepchecks, obb_technic as obb
    from asmlib_technic import head_thickness
    dims = stepchecks._dims(); out = []
    hide = A.steps[k - 1].kw.get("hideMade") or {}
    allp = [q for j in range(1, k + 1) if str(j) not in hide for q in A.steps[j - 1].parts if q.conn and q.n in dims and not _hidden_at(q, k)]
    pose = {id(q): stepchecks.pose_at(A, q, k) for q in allp}
    def moved(q):   # k번에 앞 번호와 다른 자리로 옮겨졌나
        if q.step.index == k: return False
        p0, R0 = stepchecks.pose_at(A, q, k - 1); p1, R1 = pose[id(q)]
        return float(np.abs(np.array(p0, float) - p1).max()) > 0.05 or float(np.abs(np.array(R0, float) - R1).max()) > 1e-3
    def fresh(*qs): return any(q.step.index == k for q in qs) or (any(moved(q) for q in qs) and not all(moved(q) for q in qs))   # 새로 놓였거나, 한쪽만 옮겨져 새로 만난 짝(묶음째 같이 옮긴 것은 앞 번호에서 이미 봤다)
    key = lambda q: "%d:%d" % (q.step.index, A.steps[q.step.index - 1].parts.index(q))
    pairs, byid = _mate_pairs(A, k); done = set()
    def box(q): p, R = pose[id(q)]; return obb.corners(p, R, np.array(dims[q.n], float) / 2)
    for s in allp:
        if s.n not in ("T축", "축") or not s.conn.get("pegs"): continue
        g = s.conn["pegs"][0]; ln = float(g.get("len") or 0); p, R = pose[id(s)]
        c = p + R @ np.array(g["pos"], float); d = R @ np.array(g["dir"], float); d = d / (np.linalg.norm(d) or 1.0)
        u = np.cross(d, [1.0, 0, 0] if abs(d[0]) < 0.9 else [0, 1.0, 0]); u = u / np.linalg.norm(u); v = np.cross(d, u); c0 = float(c @ d)
        stack = []
        for o in allp:
            if o is s or o.n in ("T축", "축", "리벳") or "브라켓" in o.n: continue   # 브라켓은 L 자라 상자로 면을 못 잰다(rivet_gaps 와 같다)
            op, oR = pose[id(o)]; hit = False
            for h in o.conn.get("holes", []):
                hd = oR @ np.array(h["dir"], float)
                if abs(abs(float(hd @ d)) - 1) > 0.02: continue
                w = op + oR @ np.array(h["pos"], float) - c
                if float(np.linalg.norm(w - float(w @ d) * d)) <= lat: hit = True; break
            if not hit: continue
            a, b = obb.span(box(o), d); a -= c0; b -= c0
            if b < -ln / 2 - hi or a > ln / 2 + 0.5: continue   # 축이 닿지 않는 먼 부품
            stack.append((a, b, o))
        stack.sort(key=lambda x: x[0])
        def filled(o1, o2, lo_, hi_):   # 두 면 사이(lo_~hi_, 축 방향)를 다른 부품이 채우고 있나 — 축 방향 구간을 덮고, 옆으로는 두 부품 모두와 겹친다
            def rect(q): cs = box(q); return obb.span(cs, u), obb.span(cs, v)
            def ov(r1, r2): return all(min(x[1], y[1]) - max(x[0], y[0]) > 0.5 for x, y in zip(r1, r2))
            r1, r2 = rect(o1), rect(o2)
            for q in allp:
                if q is o1 or q is o2 or q is s: continue
                qa, qb = obb.span(box(q), d)
                if qa - c0 <= lo_ + lo and qb - c0 >= hi_ - lo and ov(rect(q), r1) and ov(rect(q), r2): return True
            return False
        for i_, (a1, b1, o1) in enumerate(stack):
            if any(id(o1) in pr and not any(byid[j].n in ("T축", "축") for j in pr if j != id(o1) and j in byid) for pr in pairs): continue   # 축 말고 다른 결합이 있는 부품
            nb = ([(a1 - stack[i_ - 1][1], stack[i_ - 1][2], stack[i_ - 1][1], a1)] if i_ else []) + ([(stack[i_ + 1][0] - b1, stack[i_ + 1][2], b1, stack[i_ + 1][0])] if i_ + 1 < len(stack) else [])
            if not nb or any(x[0] <= lo for x in nb): continue   # 이웃이 없거나 한쪽이라도 맞닿음(겹침은 check_local_technic.js 가 따로 잰다)
            gp, o2, lo_, hi_ = min(nb, key=lambda x: x[0])
            if gp >= hi or not fresh(o1, o2, s): continue
            if all((x.extra or {}).get("copyOf") for x in (o1, o2)): continue   # 복사본(둘째 벌)은 원본 번호에서 본다
            if filled(o1, o2, lo_, hi_): continue
            if (id(o1), id(o2)) in done or (id(o2), id(o1)) in done: continue
            done.add((id(o1), id(o2)))
            out.append(([key(o1), key(o2), key(s)], "%s 에 꿴 %s↔%s 틈 %.1fmm — 면이 맞닿게 결합에서 계산해 놓는다(recv against·place_rest)" % (s.n, o1.n, o2.n, gp)))
        ht = head_thickness(s.n)
        if ht and stack and not (s.extra or {}).get("copyOf"):
            a1, b1, o1 = next((x for x in stack if x[1] > -ln / 2 + ht), stack[0])   # 머리 쪽에서 처음 만나는 부품
            if ("기어" in o1.n or "프레임" in o1.n) and fresh(s, o1):
                off = a1 - (-ln / 2 + (0 if o1.n == "큰기어" else ht))   # 머리 안쪽 면 → 처음 만나는 면까지. 큰기어는 홀 테두리가 있어 머리가 테두리 안으로 들어가 바깥 면과 같아지므로(K0) 머리 바깥 끝 → 기어 면
                on_wall = any("브라켓" in q.n and any(abs(abs(float((pose[id(q)][1] @ np.array(h["dir"], float)) @ d)) - 1) < 0.02
                    and float(np.linalg.norm((w := pose[id(q)][0] + pose[id(q)][1] @ np.array(h["pos"], float) - c) - float(w @ d) * d)) <= lat
                    and -ln / 2 < float(w @ d) < a1 for h in q.conn.get("holes", [])) for q in allp)   # 머리와 면 사이에 브라켓 날개가 있으면 머리는 날개에 닿는다
                if lo < off < hi and not on_wall: out.append(([key(s), key(o1)], "%s 머리가 %s 면에서 %.1fmm 떠 있음 — 끝까지 끼운다(attach 가 머리 자리를 계산)" % (s.n, o1.n, off)))
    return out

def _prestate(A, k):
    """k번 시작 직전('결합 전') 자세 — 이번 번호 새 부품(dir·hover)과 이번 번호 moveMade 부품은 제자리 + dir×hover 에 떠 있고 나머지는 제자리.
    반환 (새 부품 목록, {id: (중심, R, 반치수(돌기 포함), 떠 있는 만큼 벡터, joinOrder)}, 부품 키 함수). 같은 번호 새 부품 사이의 순서는 보지 않는다."""
    import stepchecks_technic as stepchecks
    dims = stepchecks._dims(); cur = A.steps[k - 1].parts
    mm = A.steps[k - 1].kw.get("moveMade") or {}
    def key(q): return "%d:%d" % (q.step.index, q.step.parts.index(q))
    def fl(q):
        e = q.extra or {}; m = mm.get(key(q))
        if m and m.get("dir") and m.get("hover"): u = np.array(m["dir"], float); return u / (np.linalg.norm(u) or 1.0) * float(m["hover"]), float(m.get("order") or m.get("joinOrder") or 1)
        if q.step.index == k and e.get("dir") and not (e.get("seated") or e.get("noGuide") or e.get("side") or e.get("move") or e.get("settleDir") is not None or str(k) in (e.get("poseAt") or {})):
            u = np.array(e["dir"], float); return u / (np.linalg.norm(u) or 1.0) * float(e.get("hover") or (_HOVER_RECV if e.get("recv") else _HOVER)), float(e.get("joinOrder") or 1)
        return np.zeros(3), float(e.get("joinOrder") or 1)
    st = {}
    for j in range(1, k + 1):
        for q in A.steps[j - 1].parts:
            if not q.conn or q.n not in dims or _hidden_at(q, k) or (q.extra or {}).get("copyOf"): continue
            p, R = (np.array(v, float) for v in _drawn_pose(A, q, k)); off, od = fl(q)
            st[id(q)] = (p + off, R, np.array(dims[q.n], float) / 2, off, od, q)
    return cur, st, key, mm

def prejoin_touch(A, k, gap=3.0):
    """결합 전 붙음(사용자 지시 2026-12-11 steercar 18·19번 — 리벳이 이미 구멍에 꽂혀 있고 볼트가 서보혼에 붙어 있었다): k번 새 부품이 결합 전(제자리 + dir×hover)에서
    자기와 같이 떠 있지 않은 다른 부품 몸통(돌기 포함)과 gap(3mm) 안으로 닿거나 겹쳐 있으면 위반 — 끼우기 전에는 돌기 길이만큼 눈에 띄게 떠 있어야 한다.
    한계: 몸통은 상자(OBB)로 잰다. [(화면 부품 키들, 설명)]"""
    import cubo_joint_check_technic as cj
    cur, st, key, mm = _prestate(A, k); out = []; seen = set()
    for m in cur:
        if id(m) not in st: continue
        pm, Rm, hm, om, odm, _ = st[id(m)]
        if not np.any(om): continue   # 안 떠 있는(제자리) 부품은 대상이 아니다
        for oid, (po, Ro, ho, oo, odo, o) in st.items():
            if o is m or np.linalg.norm(oo - om) < 0.5: continue   # 같이 떠 있는(같은 묶음) 것은 맞붙어 있는 게 정상
            if o.step.index == k and abs(odo - odm) < 1e-9 and np.any(oo): continue
            if cj._pen(pm, Rm, hm + gap / 2, po, Ro, ho + gap / 2) <= 0: continue
            if cj._pen(pm - om, Rm, hm, po - oo, Ro, ho) <= 0: continue   # 끼운 뒤(제자리)에도 실제로는 안 겹치고 3mm 안에 스칠 뿐이면 결합 전 붙음이 아니다(축 위 부시가 옆 프레임을 스침, steercar 32번)
            kk = (id(m), id(o))
            if kk in seen: continue
            seen.add(kk)
            out.append(([key(m), key(o)], "%s 가 결합 전(제자리 + 방향×띄움)에서 %s 와 %.0fmm 안으로 붙어 있음 — 끼우기 전에는 돌기 길이만큼 눈에 띄게 떠 있어야 한다(hover 를 키우거나 순서를 바꾼다)" % (m.n, o.n, gap)))
    return out

_SCREW = re.compile(r"볼트|너트|나사"); _PINLIKE = re.compile(r"리벳|핀$|^핀|듀얼핀")

def join_order_bad(A, k, gap=3.0):
    """끼우는 순서(사용자 지시 2026-12-11 steercar 18·19번): 같은 번호에서 볼트·너트(나사류)는 리벳·핀·프레임·팔보다 나중에(joinOrder 가 가장 크게) 끼워져야 하고,
    리벳·핀이 이번 번호 moveMade 묶음(재생 순서 1)에 꿰이는 것이면 묶음보다 먼저(joinOrder < 순서 1) 끼워져야 한다. joinOrder 가 없으면 1. [(화면 부품 키들, 설명)]"""
    cur, st, key, mm = _prestate(A, k); out = []
    import cubo_joint_check_technic as cj
    mov = [(q, st[id(q)]) for q in cur if id(q) in st and np.any(st[id(q)][3])]
    allo = {id(q): st[id(q)][4] for q in cur if id(q) in st}
    mmo = [(st[id(q)][5], st[id(q)][4]) for j in range(1, k + 1) for q in A.steps[j - 1].parts if id(q) in st and key(q) in mm]
    for q, (pq, Rq, hq, oq, odq, _) in mov:
        if _SCREW.search(q.n):
            late = [(o, od) for o, od in [(c, allo[id(c)]) for c in cur if id(c) in allo and c is not q and not _SCREW.search(c.n)] + mmo if od > odq]
            if late: out.append(([key(q)] + [key(o) for o, _ in late[:3]], "%s(나사류) 가 joinOrder %g 로 %s(%g)보다 먼저 끼워짐 — 볼트·너트는 같은 번호에서 가장 나중(joinOrder 가 가장 큼)에 끼운다" % (q.n, odq, late[0][0].n, late[0][1])))
        elif _PINLIKE.search(q.n) and mmo:
            for o, od in mmo:
                if od <= odq and cj._pen(pq - oq, Rq, hq + gap / 2, st[id(o)][0] - st[id(o)][3], st[id(o)][1], st[id(o)][2] + gap / 2) > 0:
                    out.append(([key(q), key(o)], "%s 가 joinOrder %g 인데 그것이 꿰는 묶음(%s 외, 재생 순서 %g)보다 나중에 끼워짐 — 리벳·핀이 먼저(joinOrder < %g) 끼워진 뒤 묶음이 내려온다" % (q.n, odq, o.n, od, od))); break
    return out

def prejoin_bad(A):
    """새 부품은 결합 전(띄운) 모습에서 시작한다(사용자 2026-12-06, 기린 11번 다리·15번 발). 앞 번호 부품에 place_next·place_rest 로 대는데 dir 이 없으면 끼워진 채 나온다.
    반환 [(번호, [부품 키], 설명)]. 한계: 같은 번호에 놓은 부품에 대는 것(작업대 첫 조립)과 attach·recv 는 보지 않는다."""
    out = []
    for k, st in enumerate(A.steps, 1):
        for i, q in enumerate(st.parts):
            e, on = q.extra, getattr(q, "_on", None)
            if on is None or on.step.index >= k or on.step.kw.get("slot", 1) != st.kw.get("slot", 1): continue
            if e.get("dir") is not None or any(e.get(x) for x in ("seated", "noGuide", "side", "explode", "preJoin")) or k in (e.get("poseAt") or {}) or str(k) in (e.get("poseAt") or {}): continue
            out.append((k, ["%d:%d" % (k, i)], "%s 가 %d번에 %s 에 끼워진 채 시작함 — 결합 전 모습(dir)으로 놓는다" % (q.n, k, on.n)))
    return out

def stacked_loose(A):
    """EQ 에는 얹기만 한 결합이 없다(사용자 2026-12-06, eqcfox 2번 귀 — EQ 규칙 E5). loose 부품이 대는 부품과 가장 가까운 구멍끼리
    축이 나란하고(판이 서로 평행) 가까이 붙어 있으면 '위에 얹어 둠'이다. 홈 결합은 두 판이 직각이라 걸리지 않는다. 반환 [(번호, [키], 설명)]."""
    out = []
    if getattr(A, "brand", "프로보 테크닉") == "프로보 테크닉": return out
    pins = [np.asarray((q._base[0] if getattr(q, "_base", None) is not None else q.p), float) for st in A.steps for q in st.parts if re.search(r"볼트|나사|축|핀|리벳", q.n)]   # 이 구멍을 볼트·축이 지나가면 나사 결합이다(얹기 아님)
    def pinned(h):
        for p in pins:
            w = p - h["pos"]; t = float(np.dot(w, h["dir"]))
            if abs(t) < 20 and float(np.linalg.norm(w - t * h["dir"])) < 3: return True
        return False
    def wh(pt, c):   # 처음 놓인(만든 번호) 자세로 — 뒤 번호에서 머리째 옮겨져도 dir 과 같은 자세로 비교한다(작업자 보고 2026-12-06 eqcfox 3번)
        b_ = getattr(pt, "_base", None); p_, R_ = (b_[0], b_[1]) if b_ is not None else (pt.p, pt.R)
        return {"pos": np.asarray(p_, float) + np.asarray(R_, float) @ np.array(c["pos"], float), "dir": np.asarray(R_, float) @ np.array(c["dir"], float)}
    for k, st in enumerate(A.steps, 1):
        for i, q in enumerate(st.parts):
            H = getattr(q, "_on", None)
            if not q.extra.get("loose") or H is None or not hasattr(H, "conn"): continue
            best = None
            for c in q.conn.get("holes", []):
                a = wh(q, c)
                for c2 in H.conn.get("holes", []):
                    b = wh(H, c2); d = float(np.linalg.norm(a["pos"] - b["pos"]))
                    if best is None or d < best[0]: best = (d, a, b)
            if best is None or best[0] > 8: continue
            d, a, b = best
            if abs(float(np.dot(a["dir"], b["dir"]))) > 0.9 and not pinned(a) and not pinned(b):
                out.append((k, ["%d:%d" % (k, i)], "%s 가 %s 위에 얹혀만 있음(판이 평행, 구멍 사이 %.1f) — EQ 는 나사·돌기·홈 결합만(홈 결합은 두 판이 직각, E5)" % (q.n, H.n, d)))
            elif abs(float(np.dot(a["dir"], b["dir"]))) < 0.3 and q.extra.get("dir") is not None and d < 1:   # 홈 결합: 두 판이 만나는 선을 따라 밀어 넣어야 한다 — 판 면 쪽에서 오면 상대 판을 뚫는다(사용자 2026-12-06 "물리법칙위반")
                v = np.array(q.extra["dir"], float); v = v / (np.linalg.norm(v) or 1)
                if max(abs(float(np.dot(v, a["dir"]))), abs(float(np.dot(v, b["dir"])))) > 0.3:
                    out.append((k, ["%d:%d" % (k, i)], "%s 홈 결합인데 판 면 쪽(dir %s)에서 들어와 %s 를 뚫음 — 두 판이 만나는 선 방향(홈이 열린 쪽)에서 밀어 넣는다(E5)" % (q.n, list(q.extra["dir"]), H.n)))
    return out

def peg_touch(A, near=0.25):
    """EQ 돌기끼리 맞댐(사용자 2026-12-06 eqcfencing 1번): loose 이거나 결합 짝(_on)이 없는 두 부품의 돌기가 같은 축에서 마주 보고(방향 반대)
    닿았거나 겹쳤는데(틈 ≤ 돌기 길이×near — 길이는 부품 DB) 한쪽이라도 받는 구멍(같은 축·같은 구간)에 못 들어가 있으면 위반(2026-12-06 eqcfencing 은 위 돌기만 소켓에 들어가고 아래 돌기는 맞은편 몸통에 박힘).
    반환 [(번호, [키], 설명)]. 큐보는 보지 않는다."""
    out = []
    if getattr(A, "brand", "프로보 테크닉") == "프로보 테크닉": return out
    def pose(pt):
        return np.asarray(pt.p, float), np.asarray(pt.R, float)   # 두 부품을 같은 시각(최종 자세)으로 잰다
    def feats(pt, kind):
        p_, R_ = pose(pt); return [(c, p_ + R_ @ np.array(c["pos"], float), R_ @ np.array(c["dir"], float)) for c in pt.conn.get(kind, [])]
    def seated(pg, allp, me):   # 이 돌기가 어느 부품의 구멍(같은 축, 구간이 절반 넘게 겹침)에 들어가 있나
        c, pos, d = pg; L = c.get("len", 0)
        for o in allp:
            if o is me: continue
            for hc, hp, hd in feats(o, "holes"):
                if abs(float(np.dot(hd, d))) < 0.95: continue
                w = hp - pos
                if float(np.linalg.norm(w - float(np.dot(w, d)) * d)) > max(hc.get("r", 2), c.get("r", 2)): continue
                a = float(np.dot(w, d)); hl = hc.get("len", 0)
                if min(L / 2, a + hl / 2) - max(-L / 2, a - hl / 2) >= L / 2: return True
        return False
    seen = set(); allp = []
    for k, st in enumerate(A.steps, 1):
        allp += st.parts
        for i, q in enumerate(st.parts):
            if re.search(r"볼트|나사|축|핀|리벳", q.n) or not (q.extra.get("loose") or getattr(q, "_on", None) is None): continue   # 볼트·축의 돌기는 몸통 구멍을 지나는 것이라 뺀다
            for j, o in enumerate(allp):
                if re.search(r"볼트|나사|축|핀|리벳", o.n): continue
                if o is q or not (o.extra.get("loose") or getattr(o, "_on", None) is None) or (id(q), id(o)) in seen or (id(o), id(q)) in seen: continue
                for ca, pa, da in feats(q, "pegs"):
                    for cb, pb, db in feats(o, "pegs"):
                        if float(np.dot(da, db)) > -0.95: continue
                        w = pb - pa; t = float(np.dot(w, da))
                        if float(np.linalg.norm(w - t * da)) > min(ca.get("r", 2), cb.get("r", 2)): continue
                        la, lb = ca.get("len", 0), cb.get("len", 0)
                        gap = abs(t) - (la + lb) / 2   # 두 돌기 구간 사이 틈(음수 = 겹침)
                        if gap > min(la, lb) * near: continue
                        if seated((ca, pa, da), allp, q) and seated((cb, pb, db), allp, o): continue
                        seen.add((id(q), id(o)))
                        ko = next(((kk, ii) for kk, s_ in enumerate(A.steps, 1) for ii, x in enumerate(s_.parts) if x is o), None)
                        keys = ["%d:%d" % (k, i)] + (["%d:%d" % ko[::1]] if ko else [])
                        out.append((k, keys, "%s ↔ %s 돌기끼리 마주 닿음(틈 %.1f) — 받는 구멍 없이 맞대 결합 불가" % (q.n, o.n, gap)))
                        break
                    else: continue
                    break
    return out

def collect(name):
    import asmlib_technic as asmlib, guidecheck_technic as guidecheck
    A = _load(name); out = {}
    try: LAST_TOOLPRE.clear(); LAST_TOOLPRE[name] = tool_pre(A)
    except Exception as e_: print("violations: 결합 전 자세 계산을 못 함 —", str(e_)[:100], file=sys.stderr)
    try: LAST_TOOLPOSE.clear(); LAST_TOOLPOSE[name] = tool_pose(A)
    except Exception as e_: print("violations: 도구-화면 대조용 자세를 못 만듦 —", str(e_)[:100], file=sys.stderr)
    def add(k, type_, keys, msg, soft=False):   # soft: 단계 적용 중인 검사(자석 결합 — 손 배치·축 틈). 화면 칩에는 뜨고, ✓ 잠금·--write 는 <이름>_rules.json 의 "magnet": true 인 조립도만 막는다(build_technic.py)
        out.setdefault(str(k), []).append(dict({"type": type_, "keys": sorted(set(keys)), "msg": msg[:120]}, **({"soft": True} if soft else {})))
    fl = {}
    for k, nm, y, where, key in asmlib.floor_check(A, keys=True): fl.setdefault((k, where), []).append((nm, y, key))
    for (k, where), v in fl.items():
        add(k, "floor", [x[2] for x in v], "%s %d개 가장 낮은 y %.1f (%s)" % ("·".join(sorted({x[0].rsplit(" ", 1)[0] for x in v})), len(v), min(x[1] for x in v), where))
    try:   # 창고: 다른 창고에 있는 부품이 이 번호 화면에 보이면 그 부품을 붉게 칠한다(2026-11-08 풍차 18번 날개 4개 사고)
        import hidecheck_technic as hidecheck, json as _j
        for k, m, pis in hidecheck.stray_loc(_j.load(open(asmpath.resolve(name + "_asm.json"), encoding="utf-8"))["steps"]):
            add(k, "store", ["%d:%d" % (m, pi) for pi in pis], "%d번의 부품 %d개가 다른 창고에 있는데 보임(hideMade 에 없음)" % (m, len(pis)))
        _st0 = _j.load(open(asmpath.resolve(name + "_asm.json"), encoding="utf-8"))["steps"]   # 안 만든 번호(_worked_upto 뒤)는 끝 번호까지 hideMade·showMade 가 채워져야 한다(2026-12-11) — 부품이 없으니 키는 만든 앞 번호 부품만
        for k, js in hidecheck.plan_missing(_st0, hidecheck.worked_upto(name, len(_st0))):
            add(k, "store", ["%d:%d" % (j, pi) for j in js if j <= len(_st0) for pi in range(len(_st0[j - 1].get("parts") or []))], "안 만든 번호: 앞 창고 %d개 번호가 hideMade·showMade 에 없음(%s…)" % (len(js), ",".join(str(x) for x in js[:5])))
        for k, pis, msg in hidecheck.twin_built(_j.load(open(asmpath.resolve(name + "_asm.json"), encoding="utf-8"))["steps"]):   # "2개 만들기" 둘째 벌을 복사하지 않고 나란히 새로 만든 번호(A3, 2026-11-15 꼬마기사 9~12번 — 사용자가 직접 잡은 것을 상시 감시로)
            add(k, "store", ["%d:%d" % (k, pi) for pi in pis], msg)
    except Exception as e_:
        print("violations: 창고 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    for k_, keys_, msg_ in float_no_target(A): add(k_, "link", keys_, msg_)
    bad, _n, _sk = guidecheck.run(name)
    for k, msg in bad:
        nm = re.match(r"(\S+?)(?:\(옮김\))?\s", msg + " ")
        keys = []
        if nm:
            mm = (A.steps[k - 1].kw.get("moveMade") or {})
            for key in mm:
                si, pi = (int(x) for x in key.split(":"))
                if A.steps[si - 1].parts[pi].n == nm.group(1) and mm[key].get("marks"): keys.append(key)
            if not keys:
                keys = ["%d:%d" % (k, i) for i, p in enumerate(A.steps[k - 1].parts) if p.n == nm.group(1)]
        _mark = re.search(r"자기 구멍|자기 자리가 아니다|구멍 축 위에 없|돌기 끝에서 .{0,12}떨어|recv 표시가 없|돌기 끝에 찍힌", msg)   # 안내점·링·화살표 끝이 부품 자기 연결점(구멍·돌기)에 안 맞는 것은 따로 칠한다(2026-11-08)
        add(k, "mark" if _mark else "link", keys, msg)
    try:   # 겹침·틈·방향: cubo_joint_check 가 메시지와 함께 화면 부품 키를 내준다(LAST) — 틈·피치는 ↔, 방향은 ↻, 물리적 겹침은 ✕, 결합 규칙 위반(규칙1·4·5~7·16)은 ⧉
        import cubo_joint_check_technic as cj
        for k in (range(1, len(A.steps) + 1) if getattr(A, 'brand', '프로보 테크닉') == '프로보 테크닉' else ()):   # 큐보 결합규칙(피치 10 등)은 큐보 조립도에만
            for msg in cj.check(A, k):
                t = "hexuse" if msg.startswith("규칙17") else "orient" if msg.startswith("규칙10") else "gap" if re.search(r"틈|피치", msg) else "overlap" if "겹침" in msg else "bond"   # 겹침 = 부품이 물리적으로 교집합일 때만(사용자 지시 2026-11-14) — 규칙1·4·5~7·16 은 결합 규칙 위반(bond)
                add(k, t, cj.LAST.get(msg, []), msg)
    except Exception as e_:
        print("violations: 겹침·틈·방향 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 몸통 겹침(node check_local_technic.js 의 '겹침 k.i 이름 <> k.i 이름'): 부품이 서로 뚫고 들어간 것 — 터미널 숫자로만 끝나던 것을 화면 ✕ 로 보이게(사용자 지적 2026-11-08 로봇팽이 15번 큰기어가 판을 뚫음)
        import subprocess, json as _j
        _ap = str(asmpath.resolve(name + "_asm.json")); _st = _j.load(open(_ap, encoding="utf-8"))["steps"]
        _o = subprocess.run(["node", "check_local_technic.js", _ap], capture_output=True, text=True, encoding="utf-8", cwd=HERE).stdout
        def _at(k_, i_):   # 그 부품이 마지막으로 놓이거나 옮겨지는 번호
            key_ = "%d:%d" % (k_, i_); return max([k_] + [n_ + 1 for n_, s_ in enumerate(_st) if key_ in (s_.get("moveMade") or {})])
        for m_ in re.finditer(r"겹침\s+(\d+)\.(\d+)\s+([^\n]+?)\s+<>\s+(\d+)\.(\d+)\s+([^\r\n]+)", _o):
            ka, ia, na, kb, ib, nb = int(m_.group(1)), int(m_.group(2)), m_.group(3), int(m_.group(4)), int(m_.group(5)), m_.group(6)
            gear = ("기어" in na) or ("기어" in nb)
            gear2 = ("기어" in na) and ("기어" in nb)   # 기어끼리 = 톱니 칩(사용자 지시 2026-12-15)
            _kk = max(_at(ka, ia), _at(kb, ib))
            # 그 번호 화면에서 창고에 보관 중(hideAt)인 부품은 안 보이는 부품이라 겹침으로 세지 않는다(배틀로봇 5번: 보관 중인 315프레임이 다른 창고의 135도 프레임과 겹친다고 나왔다, 2026-11-13)
            if _hidden_at(A.steps[ka - 1].parts[ia], _kk) or _hidden_at(A.steps[kb - 1].parts[ib], _kk): continue
            _d = re.search(r"겹침상세\s+%d\.%d\s+%d\.%d\s+깊이=(\S+)\s+위치=(\S+)\s+A중심=(\S+)\s+B중심=(\S+)" % (ka, ia, kb, ib), _o)   # check_local_technic.js 가 같이 내는 상세(2026-11-17: 어느 부품·어디서·얼마나 겹쳤는지 없던 설명을 채운다)
            _det = (" — %d번에서 만든 %d번째 %s(중심 %s) ↔ %d번에서 만든 %d번째 %s(중심 %s), 가장 깊은 곳 (%s)에서 %smm 들어감 — 그만큼 떼면 닿기만 한다" % (ka, ia + 1, na, _d.group(3), kb, ib + 1, nb, _d.group(4), _d.group(2), _d.group(1))) if _d else (" — %d번에서 만든 %d번째 %s ↔ %d번에서 만든 %d번째 %s" % (ka, ia + 1, na, kb, ib + 1, nb))
            if gear2:
                add(_kk, "gear", ["%d:%d" % (ka, ia), "%d:%d" % (kb, ib)], "%s ↔ %s 톱니가 엇갈리지 않고 겹침(이끝이 마주 서거나 중심이 너무 가까움)%s — 작은기어(와 꿴 T축)를 자기 축으로 반 피치 돌려 엇갈리게(mv.mesh_gear)" % (na, nb, _det)); continue
            add(_kk, "overlap", ["%d:%d" % (ka, ia), "%d:%d" % (kb, ib)], "%s ↔ %s 몸통이 겹침(뚫고 들어감)%s%s" % (na, nb, _det, " — 기어는 상자 근사라 모서리 오탐일 수 있음, 중심 거리로 확인" if gear else ""))
        # 띄우는 길(check_local_technic.js): 끼우러 오는 길에 이미 놓인 부품을 뚫고 지나감 — 같은 겹침 칩에 ✕ 로(EQ 규칙 E6, 기린 18번 판↔T 줄기, 사용자 2026-12-05)
        for m_ in re.finditer(r"^\s+(\d+)단계 (.+?)\((\d+)\.(\d+)\): 띄우는 방향 (\S+)\(거리 ([\d.]+)\) 쪽에 이미 놓인 (.+?)\((\d+)\.(\d+)\)가", _o, re.M):
            st_, na, ka, ia, dr, hv, nb, kb, ib = int(m_.group(1)), m_.group(2), int(m_.group(3)), int(m_.group(4)), m_.group(5), m_.group(6), m_.group(7), int(m_.group(8)), int(m_.group(9))
            add(st_, "overlap", ["%d:%d" % (ka, ia), "%d:%d" % (kb, ib)], "%s 가 끼우러 오는 길(방향 %s, 띄움 %s)에서 %s 를 뚫고 지나감 — 오는 쪽(dir)을 바꾸거나 띄움을 그 틈보다 작게(EQ E6)" % (na, dr, hv, nb))
    except Exception as e_:
        print("violations: 몸통 겹침을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 중심: 번호를 끝낸 모습(그 번호 화면에 보이는 부품 전체)의 x·z 범위 중심이 원점(화면 가운데)에서 CENTER_TOL 넘게 벗어나면 ⊕ (사용자 지시 2026-11-09, A4)
        import json as _j, asmlib_technic as _al
        _st = _j.load(open(str(asmpath.resolve(name + "_asm.json")), encoding="utf-8"))["steps"]
        _pub = os.path.join(HERE, "..", "..", "public")
        _auto = ("fitCenter()" in open(os.path.join(_pub, "design.html"), encoding="utf-8").read()
                 and "b.fitCenter()" in open(os.path.join(_pub, "design-assembly.js"), encoding="utf-8").read())   # 뷰어가 번호를 열 때마다 보이는 부품 상자 가운데로 카메라를 자동으로 맞춘다(상시) — 연결돼 있으면 원점에서 벗어나도 화면 가운데다(사용자 지시 2026-11-09)
        for k in range(1, len(_st) + 1):   # 카메라 자동 맞춤(fitCenter)이 있어도 저장된 📷 카메라가 덮어쓰므로 부품 자리 자체를 항상 본다(사용자 지시 2026-11-12, 비행기 꼬리 23~28번)
            hide = {int(x) for x in (_st[k - 1].get("hideMade") or {}) if str(x).isdigit()}
            lo = np.array([1e9, 1e9]); hi = np.array([-1e9, -1e9]); mine = []
            for j in range(1, k + 1):
                if j in hide: continue
                _xs = _st[j - 1].get("slot", 1) != _st[k - 1].get("slot", 1)   # 다른 창고에서 만든 부품은 k 번호 창고로 moveMade 로 불러온 것만 센다(빅핸드 23번)
                for i, pt in enumerate(A.steps[j - 1].parts):
                    _ha = (pt.extra or {}).get("hideAt")
                    if _ha and (k in [int(x) for x in _ha] if isinstance(_ha, (list, tuple, set)) else int(_ha) <= k): continue   # hideAt 은 숨길 번호 목록(한 개면 그 번호부터)
                    _key = "%d:%d" % (j, i)
                    if _xs and not any(_st[_q - 1].get("slot", 1) == _st[k - 1].get("slot", 1) and (_st[_q - 1].get("moveMade") or {}).get(_key) for _q in range(1, k + 1)): continue
                    if _key in {str(x) for x in (_st[k - 1].get("hideMade") or {})}: continue   # 부품 키("만든번호:순서")로 숨긴 부품은 화면에 안 보인다 — 센 번호만 거르던 것을 화면과 같게(드롭체커 21번)
                    sz = (pt.conn or {}).get("size")
                    if not sz: continue
                    pose = pt._base if getattr(pt, "_base", None) else (pt.p, pt.R)   # 나중에 옮겨진 부품은 처음 놓인 자세부터(move·moves 가 번호별로 덮는다)
                    mv = [m for m in ((pt.extra or {}).get("moves") or ([pt.extra["move"]] if "move" in (pt.extra or {}) else [])) if int(m["at"]) <= k]
                    if mv: m = max(mv, key=lambda q: int(q["at"])); pose = (m["p"], _al.euler_to_R(m["r"]))
                    for _jj in range(k, 0, -1):   # move_made 로 옮긴 부품은 가장 나중(k 이하) 이동 자세로 잰다 — 화면이 그 자리에 그린다(moveMade 는 번호 데이터에만 있어 위 moves 가 못 읽었다)
                        if _xs and _st[_jj - 1].get("slot", 1) != _st[k - 1].get("slot", 1): continue
                        _mmv = (_st[_jj - 1].get("moveMade") or {}).get(_key)
                        if _mmv and _mmv.get("p") is not None and _mmv.get("r") is not None: pose = (_mmv["p"], _al.euler_to_R(_mmv["r"])); break
                    sd = (pt.extra or {}).get("side")
                    if sd and k < int(sd.get("until") or 0): pose = (sd["p"], _al.euler_to_R(sd["r"]))   # 옆자리에서 따로 조립하는 번호(합쳐지는 번호 전)는 화면이 그리는 옆자리 자세로 잰다
                    _xf = xform_at(A.meta, k); _Rp = np.array(pose[1], float); c = np.array(pose[0], float)
                    if _xf: _Mx = np.array(_xf["m"], float); c = _Mx @ c + np.array(_xf["t"], float); _Rp = _Mx @ _Rp   # xform(세우기, 16번부터)은 화면이 그리는 서 있는 세계 좌표로 잰다 — 변환 전 좌표로 재면 20번 같은 창고 2 번호가 x +150 벗어난 것으로 오탐된다
                    h = np.abs(_Rp) @ (np.array(sz, float) / 2)
                    lo = np.minimum(lo, [c[0] - h[0], c[2] - h[2]]); hi = np.maximum(hi, [c[0] + h[0], c[2] + h[2]])
                    if j == k: mine.append("%d:%d" % (j, i))
            if hi[0] < lo[0]: continue
            cx, cz = (lo + hi) / 2
            if max(abs(cx), abs(cz)) > CENTER_TOL: add(k, "center", mine, "완성 모습 x·z 중심이 원점에서 x %+.0f·z %+.0f mm 벗어남(허용 ±%d) — 화면 가운데에 오게 놓는다" % (cx, cz, CENTER_TOL))
    except Exception as e_:
        print("violations: 중심 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 카메라: 그 번호의 맞춘 격자(fits/NN_*.json)가 있는데 카메라가 짐작(guess)이면 ◉ — 맞춘 값을 안 쓴 것(사용자 지시 2026-11-09: 반복 확인은 상시 감시로)
        import glob as _g
        A.apply_axes_cams(A.id.split('-', 2)[-1])   # 빌드(export_steps)와 같은 자동 적용을 먼저 해서, 정말 못 쓴 번호만 걸린다
        for k in range(1, len(A.steps) + 1):
            _cs = getattr(A.steps[k - 1], "camSrc", None)
            if _cs == "eye":   # 오차가 커서 자동 적용(apply_axes_cams)이 안 되는 번호라도, 코드 카메라가 축 파일(NN_axes.json)의 theta·phi 와 같으면 맞춘 값을 쓴 것이다
                try:
                    _ax = json.load(open(os.path.join(HERE, "refs", name, "%02d_axes.json" % k), encoding="utf-8")).get("fit") or {}; _cm = A.steps[k - 1].cam or ()
                    if _ax.get("roll") is not None and abs(float(_ax["roll"])) > 8: continue   # 롤이 커서(뷰어 카메라로 같은 그림이 안 나오는) 번호는 책과 비슷한 방위로 고른 눈 카메라를 인정한다(E11)
                    if _ax.get("theta") is not None and len(_cm) >= 2 and abs(float(_cm[0]) - float(_ax["theta"])) < 0.015 and abs(float(_cm[1]) - float(_ax["phi"])) < 0.015: continue
                    if _ax.get("theta") is not None and len(_cm) >= 2 and abs(float(_cm[0]) - float(_ax["theta"])) < 0.015 and abs(float(_cm[1]) - (3.14159265 - float(_ax["phi"]))) < 0.015 and float(_cm[1]) <= 1.5708: continue   # 구멍이 한 평면이면 맞춘 해가 거울 둘(phi, π−phi)이다 — 바닥 아래(phi>π/2) 해는 쓰지 않으니 위쪽 거울 해도 맞춘 값으로 인정한다(kidknight 9번, 사용자 "바닥에서 보여주는 경우는 없다")
                except Exception: pass
            if _cs != "fit" and _g.glob(os.path.join(HERE, "refs", name, "fits", "%02d_*.json" % k)):
                add(k, "cam", [], "책 그림으로 맞춘 격자(fits)가 있는데 카메라가 짐작값이다 — axes_fit 결과 theta·phi 를 쓴다")
    except Exception as e_:
        print("violations: 카메라 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 손값 경고(사용자 지시 2026-11-08): 조립도 .py 에 손으로 적은 hover=숫자·marks=[[…]]·offset=[…] 는 부품 자리에서 계산된 값이 아니다 → 그 번호·부품을 ✋ 로 경고한다(막지는 않는다)
        _src = open(str(asmpath.resolve(name + ".py")), encoding="utf-8").read()
        for ln in _src.splitlines():
            m_ = re.match(r"\s*(v\d+_\d+)\s*=\s*s(\d+)\.\w+\(\s*'([^']+)'", ln)
            if not m_: continue
            code = ln.split("   #")[0]
            hv = []; mk = re.search(r"\b(marks|settleMarks|faceMarks|offset)=\[\[?-?[0-9]", code)   # 연결점(부품 리스트)이 아닌 숫자는 전부 경고
            if not (hv or mk): continue
            k = int(m_.group(2)); keys = ["%d:%d" % (k, i) for i, p in enumerate(A.steps[k - 1].parts) if p.n == m_.group(3)]
            what = ", ".join(["%s=%s" % h for h in hv] + (["%s 숫자 직접 입력" % mk.group(1)] if mk else []))
            if any(x["type"] == "hand" and x["msg"].startswith(m_.group(3)) for x in out.get(str(k), [])): continue   # 같은 번호에 같은 부품 이름이 여러 줄이면 한 번만
            add(k, "hand", keys, "%s 연결점이 아닌 숫자를 씀(%s) — 부품 리스트의 구멍·돌기 연결점에서 계산해야 한다" % (m_.group(3), what))
    except Exception as e_:
        print("violations: 손값 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 자석 결합(사용자 지시 2026-11-16): 좌표를 직접 줘서 놓은 부품(place·Part 직접 생성·recv p= — 식으로 적어도 같다, 앵커 제외)은 ✋, 축에 꿴 부품끼리 덜 끼운 틈·T축 머리 뜸은 ↔
        _how = {"place": "place(좌표)", "Part": "Part(...) 직접 생성", "recv p=": "recv 에 p="}
        for k, i, q, how in asmlib.hand_placed(A):
            if (q.extra or {}).get("copyOf"): continue
            if (q.extra or {}).get("finalOnly") and (q.extra or {}).get("loose"): continue   # 완성 화면에서 로봇 옆에 따로 놓는 물건(리모컨)은 결합이 없다(2026-12-19)
            add(k, "hand", ["%d:%d" % (k, i)], "%s 자리를 좌표로 직접 줌(%s) — 결합(attach·recv·place_next·place_rest)에서 계산해 놓는다" % (q.n, _how[how]), soft=True)
        for k in range(1, len(A.steps) + 1):
            try: sg = shaft_gaps(A, k)
            except Exception: continue   # 옛 형식 조립도는 자세를 못 구하면 건너뛴다
            for keys, msg in sg: add(k, "gap", keys, msg, soft=True)
    except Exception as e_:
        print("violations: 자석 결합 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 상시 감시로 옮긴 번호별 점검(사용자 지시 2026-11-09): 리벳 틈·볼트 머리/너트 돌출·부시 방향 — stepchecks 가 계산한 값을 그대로 화면 종류로 올린다(새 계산 없음). 볼트·너트 결합·메인보드는 조립도별 켜는 검사라 뺀다
        import stepchecks_technic as sc
        for k in range(1, len(A.steps) + 1):
            st = A.steps[k - 1]
            ks = lambda nm: ["%d:%d" % (k, i) for i, p in enumerate(st.parts) if p.n == nm]
            if any(p.n == "리벳" for p in st.parts):
                for rn, a_, b_, g_ in sc.rivet_gaps(A, k): add(k, "gap", ks(rn) + ks(a_) + ks(b_), "리벳 %s↔%s 틈 %.1fmm (+떠 있음 −겹침)" % (a_, b_, g_))
            if any(p.n in ("8볼트", "12볼트", "너트", "서보고정볼트") for p in st.parts):
                for bn, fr, pr in sc.fastener_protrusion(A, k): add(k, "protrude", ks(bn), "%s 머리가 %s 면에 안 맞음 %+.1fmm (+뜸 −파묻힘)" % (bn, fr, pr))
            if any(p.n == "부시" for p in st.parts):
                bw = sc.bush_wrong(A, k)
                if bw: add(k, "orient", ["%d:%d" % (k, i) for i in bw], "부시 넓은 쪽이 판에 닿음 — 좁은 쪽(모델 +y)이 판 쪽이어야 한다")
    except Exception as e_:
        print("violations: stepchecks 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 축 위치: 축(·T축)에 끼운 부품은 최종 자리에서 내 구멍 중심이 축 중심선 위(≤1.5mm)이고 축 길이 안에 있어야 한다(사용자 지시 2026-11-09: 축과 위치가 안 맞으면 모니터링)
        for k, q_idx, msg in axle_bad(A):
            add(k, "axle", ["%d:%d" % (k, q_idx)], msg)
    except Exception as e_:
        print("violations: 축 위치 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 구멍 없는 곳(사용자 지시 2026-11-10): 긴 막대(T축·축)가 지나는 부품에 그 자리 구멍이 없으면 올린다
        for k, q_idx, msg in nohole_bad(A):
            add(k, "nohole", ["%d:%d" % (k, q_idx)], msg)
    except Exception as e_:
        print("violations: 구멍 없는 곳 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 가짜 안내점(G1a): 받는 부품(recv)인데 dir 만 있고 marks 가 비며 noGuide 도 아니면 부품 중심에서 허공 화살표가 나간다 — fakeguide_check_technic.py 와 같은 조건(사용자 지시 2026-11-09: 상시 감시로)
        import json as _j2
        for k_, s_ in enumerate(_j2.load(open(asmpath.resolve(name + "_asm.json"), encoding="utf-8"))["steps"], 1):
            for i_, p_ in enumerate(s_.get("parts", [])):
                if p_.get("recv") and p_.get("dir") and not p_.get("marks") and not p_.get("noGuide"):
                    add(k_, "fake", ["%d:%d" % (k_, i_)], "%s 가짜 안내점 — 안내점(marks)이 비어 부품 중심에서 허공 화살표가 나감(`extra.pop('dir')` 또는 settleMarks)" % p_["n"])
    except Exception as e_:
        print("violations: 가짜 안내점 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 막힌 구멍(사용자 지시 2026-11-09): 이미 돌기·리벳이 들어 있는 프레임 구멍에 또 결합하는 번호를 ⛔ 로 올린다
        for k in range(1, len(A.steps) + 1):
            for mine, msg in occupied_holes(A, k) + blind_through(A, k): add(k, "occupied", ["%d:%d" % (k, i) for i in mine], msg)   # 막힌홀 칩: 돌기 겹침 + 축이 막힌 구멍 바닥을 뚫음(2026-12-11)
    except Exception as e_:
        print("violations: 막힌 구멍 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 통과 못 함(사용자 지시 2026-12-11 "물리법칙을 기반으로 통과 못하는 거 막아"): 결합 전 → 제자리로 내려오는 길에서 다른 부품 몸통을 지나가거나 축·돌기 밑동 쪽에서 꿰는 번호를 ⤫ 로 올린다
        for k in range(1, len(A.steps) + 1):
            for keys, msg in sweep_bad(A, k): add(k, "sweep", keys, msg)
    except Exception as e_:
        print("violations: 이동 길 통과 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 움직일 수 없는 곳의 관절 표시(사용자 2027-01-02)
        import joint_gate_technic as jg, _jq_meta
        aid = re.search(r'id: "([a-z]+-[^"]+)"', open(asmpath.resolve(name + "_entry.js"), encoding="utf-8").read()).group(1)
        js = _jq_meta.get("ivs_assembly_joints", "assembly_id=eq.%s&select=step,group_id,part_a,pivot_x,pivot_y,pivot_z,axis_x,axis_y,axis_z" % aid)
        if js:
            gs = {g["group_id"]: (g["parent_group_id"], [m["name"] for m in g["members"]]) for g in _jq_meta.get("ivs_assembly_joint_groups", "assembly_id=eq.%s&select=group_id,parent_group_id,members" % aid)}
            cnt, who, P, last = {}, {}, {}, len(A.steps)
            for st in A.steps:
                for q in st.parts:
                    cnt[q.n] = cnt.get(q.n, 0) + 1; nm = "%s %d번" % (q.n, cnt[q.n]); who[nm] = q
                    if not q.conn: continue
                    p, R = (np.array(v, float) for v in _drawn_pose(A, q, last))
                    P[nm] = ([(p + R @ np.array(c["pos"], float), R @ np.array(c["dir"], float)) for c in q.conn.get("holes", [])],
                             [(p + R @ np.array(c["pos"], float), R @ np.array(c["dir"], float), c.get("len") or 5) for c in q.conn.get("pegs", [])])
            J = []
            for j in js:
                q = who.get(j["part_a"])
                if q is None: continue
                p, R = (np.array(v, float) for v in _drawn_pose(A, q, last))
                J.append((j["group_id"], j["part_a"], p + R @ np.array([j["pivot_x"], j["pivot_y"], j["pivot_z"]], float), R @ np.array([j["axis_x"], j["axis_y"], j["axis_z"]], float)))
            for g, names, msg in jg.locked(P, J, gs):
                k = min(int(j["step"]) for j in js if j["group_id"] == g)
                add(k, "bond", ["%d:%d" % (who[x].step.index, who[x].step.parts.index(who[x])) for x in names], msg)
    except Exception as e_:
        print("violations: 움직이지 않는 관절 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 같은 부품 붙음(사용자 지시 2026-12-27, 전 브랜드): 결합 전에 같은 부품 2개가 맞닿으면 ⧉ 로 올린다
        import samepart
        for k in range(1, len(A.steps) + 1):
            for keys, msg in samepart.bad(_prestate(A, k), k): add(k, "samepart", keys, msg, soft=True)
    except Exception as e_:
        print("violations: 같은 부품 붙음 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 결합 전(사용자 지시 2026-12-06): 새 부품이 끼워진 채 시작하면 ⇣ 로 올린다
        for k, keys, msg in prejoin_bad(A): add(k, "prejoin", keys, msg, soft=True)
    except Exception as e_:
        print("violations: 결합 전 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 결합 전 붙음·끼우는 순서(사용자 지시 2026-12-11 steercar 18·19번): 큐보에서 새 부품이 결합 전에 이미 닿아 있거나 볼트·리벳 순서가 거꾸로면 올린다
        # 우선 steercar 만 — 다른 조립도 오탐 비교 후 넓힌다(사용자 2026-12-11)
        if getattr(A, "brand", "프로보 테크닉") == "프로보 테크닉" and name == "steercar":
            for k in range(1, len(A.steps) + 1):
                for keys, msg in prejoin_touch(A, k): add(k, "touchpre", keys, msg)
                for keys, msg in join_order_bad(A, k): add(k, "joinorder", keys, msg)
    except Exception as e_:
        print("violations: 결합 전 붙음·순서 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 얹기(사용자 지시 2026-12-06 "저런걸 막게 칩을 추가하자"): EQ 에서 loose 로 위에 얹어만 둔 부품을 올린다
        for k, keys, msg in stacked_loose(A): add(k, "stacked", keys, msg)
    except Exception as e_:
        print("violations: 얹기 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 돌기끼리 맞댐(사용자 지시 2026-12-06): EQ 에서 받는 구멍 없이 돌기와 돌기가 마주 닿은 부품을 올린다
        for k, keys, msg in peg_touch(A): add(k, "pegtouch", keys, msg)
    except Exception as e_:
        print("violations: 돌기 맞댐 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 덜 들어감(사용자 지시 2026-12-10): 큐보 조립도에서 돌기가 받는 구멍에 끝까지 안 들어간 결합을 올린다(겹침 0 이라 못 잡던 battlebike 20번)
        if getattr(A, "brand", "프로보 테크닉") in ("프로보 테크닉", "스카이 로보"):   # 스카이: 블록 돌기 3.5·볼트 8/12 가 프레임 구멍(4.1)·블록 나사 구멍(4.2)에 끝까지 들어갔는지(스카이로보/부품규격.md)
            for k in range(1, len(A.steps) + 1):
                for keys, msg in shallow_bad(A, k): add(k, "shallow", keys, msg)
    except Exception as e_:
        print("violations: 덜 들어감 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 볼트 짝(스카이 전용): 볼트 끝에 너트 또는 블록 나사 구멍이 있는가
        if getattr(A, "brand", "프로보 테크닉") == "스카이 로보":
            for k, i, msg in sky_bolt_bad(A): add(k, "sbolt", ["%d:%d" % (k, i)], msg)
    except Exception as e_:
        print("violations: 볼트 짝 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 너트 묻힘: 너트 몸통이 판 두께 속에 있으면 ⊖ 로 올린다(met09 3번, 2026-12-31)
        for k in range(1, len(A.steps) + 1):
            for keys, msg in nut_sunk(A, k): add(k, "nutsunk", keys, msg)
    except Exception as e_:
        print("violations: 너트 묻힘 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    try:   # 분리(사용자 지시 2026-11-10): 결합된 부품이 합치기 이동에서 따로 남거나 떨어지면 ⛓ 로 올린다
        for k, keys, msg in split_bad(A) + move_hover_bad(A) + group_broken(A): add(k, "split", keys, msg)
    except Exception as e_:
        print("violations: 분리 점검을 못 붙임 —", str(e_)[:100], file=sys.stderr)
    return out

def write_entry(name, vd=None):
    """모은 위반을 항목 파일(<이름>_entry.js)의 def.violations 로 쓴다(번호 지문에 안 들어간다). 바뀐 것이 없으면 쓰지 않는다. -> (위반 번호 수, 종류들, 바뀜 여부)"""
    import json
    vd = collect(name) if vd is None else vd; ef = os.path.join(os.path.dirname(asmpath.resolve(name + "_entry.js")), name + "_entry.js") if False else asmpath.resolve(name + "_entry.js")
    old = open(ef, encoding="utf-8").read()
    new = re.sub(r"      violations: .*\n", "", old)
    if name in LAST_TOOLPOSE: new = re.sub(r"      toolPose: .*\n", "", new).replace("      steps: [", "      toolPose: %s,\n      steps: [" % json.dumps(LAST_TOOLPOSE[name], separators=(",", ":")), 1)   # 도구가 본 화면 자세(화면이 대조한다) — 번호 지문에는 안 들어간다
    new = re.sub(r"      toolPre: .*\n", "", new)
    if LAST_TOOLPRE.get(name): new = new.replace("      steps: [", "      toolPre: %s,\n      steps: [" % json.dumps(LAST_TOOLPRE[name], separators=(",", ":")), 1)   # 결합 전 떠 있는 자리(moveMade 번호) — 화면이 대조한다
    if vd: new = new.replace("      steps: [", "      violations: %s,\n      steps: [" % json.dumps(vd, ensure_ascii=False), 1)
    if new != old: open(ef, "w", encoding="utf-8").write(new)
    return len(vd), sorted({v["type"] for l_ in vd.values() for v in l_}), new != old

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--write" in sys.argv:   # 화면 데이터에 위반만 반영한다(빌드가 경고로 막혀도 화면에서 위반을 보기 위해): 항목 파일에 쓰고 emit_technic.py 로 화면 파일을 갱신
        import subprocess, json as _j
        n_, ts_, ch_ = write_entry(sys.argv[1]); ef_ = asmpath.resolve(sys.argv[1] + "_entry.js")
        m_ = re.search(r'id: "((?:prt|cubo|eq[a-z]+)-\d+-[A-Za-z0-9_]+)"', open(ef_, encoding="utf-8").read())
        r_ = subprocess.run([sys.executable, "emit_technic.py", ef_ if False else sys.argv[1] + "_entry.js", m_.group(1) if m_ else "prt-1-" + sys.argv[1]], capture_output=True, text=True, encoding="utf-8")
        print("위반 표시 반영: %d번 (%s)" % (n_, ", ".join(ts_) or "없음"), "· 항목 파일 바뀜" if ch_ else "· 변화 없음"); print((r_.stdout or r_.stderr).strip()[-200:]); sys.exit(0)
    r = collect(sys.argv[1])
    for k in sorted(r, key=int):
        for v in r[k]: print("%s번 %s %s 부품 %d개 — %s" % (k, v["type"], "(단계 적용)" if v.get("soft") else "", len(v["keys"]), v["msg"]))
    print("위반 번호 %d개" % len(r))
