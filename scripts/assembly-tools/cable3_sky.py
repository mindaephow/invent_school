# 스카이 로보 전용 사본 — cable3.py 에서 갈라냈다(2026-12-20). 원본(큐보) 수정은 자동으로 들어오지 않는다.
# 분류 ① 결합 방식과 무관한 도구(이름·경로만 바꿈). 함께 쓰는 asmlib_sky·stepchecks_sky·violations_sky 의 결합 규칙은 따로다.
# 3핀 케이블 경로 만들기 — 양 끝 점만 주면 부품을 뚫지 않는 3줄(검정·흰·흰) 경로를 계산한다.
# 쓰는 법: <조립도 폴더>/<이름>_cable_spec.json 을 적고  python cable3_sky.py <이름>  → <이름>_cables.json
#   spec: {"last": 47, "cables": {"touch": {"a": [x,y,z], "b": [x,y,z]}, "servo": {"a": .., "b": .., "tail": [x,y,z]}}}
#   a·b = 케이블 가운데 선의 시작·끝(띄우기 lift 전 좌표), tail = b 뒤로 곧게 잇는 마지막 점(부품에서 나온 짧은 선 끝).
#   결과 키 = 이름+번호(touch47)와 이름+(번호+1)(완성 화면: poseAt 자세). 값 = 선 3줄의 점 목록(앞이 검정, a→b).
#   세 줄은 양 끝에서 X 로 2.5mm 씩 나란하고, 중간은 선 방향에 직각으로 벌린다. 앞에 놓은 케이블은 9mm 띄워 지난다.
import sys, json, heapq, numpy as np
from multiprocessing import Pool

G = 2.5                                   # 탐색 격자(mm)
LO, HI = np.array([-70.0, 35, -130]), np.array([100.0, 180, 115])
DIM = ((HI - LO) / G).astype(int) + 1
INF = np.array([2.8, 2.8, 2.8])           # 세 줄 반폭만큼 부품을 부풀린다

def boxes(A, V, k, last):
    import partlib, asmlib_sky as asmlib
    out = []
    for q in A.parts:
        if V._hidden_at(q, last): continue
        pa = (q.extra or {}).get("poseAt", {}).get(str(k)) if k > last else None
        if pa: p, R = np.array(pa["p"], float), np.array(asmlib.euler_to_R(pa["r"]), float)
        else: p, R = V._drawn_pose(A, q, last)
        out.append((q.n, p, R, np.array(partlib.get(q.n)["size"], float) / 2))
    return out

def block(occ, lo, hi):
    i0 = np.maximum(np.ceil((lo - LO) / G).astype(int), 0); i1 = np.minimum(np.floor((hi - LO) / G).astype(int), DIM - 1)
    if (i1 >= i0).all(): occ[i0[0]:i1[0] + 1, i0[1]:i1[1] + 1, i0[2]:i1[2] + 1] = True

def cell(p): return tuple(np.round((p - LO) / G).astype(int))

def astar(occ, a, b):
    near = [(x, y, z, (x * x + y * y + z * z) ** .5) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z]
    g, par, h = {a: 0.0}, {a: None}, [(0.0, a)]
    while h:
        _, c = heapq.heappop(h)
        if c == b: break
        for x, y, z, w in near:
            n = (c[0] + x, c[1] + y, c[2] + z)
            if not (0 <= n[0] < DIM[0] and 0 <= n[1] < DIM[1] and 0 <= n[2] < DIM[2]) or occ[n]: continue
            v = g[c] + w
            if v < g.get(n, 1e18):
                g[n] = v; par[n] = c
                heapq.heappush(h, (v + 1.2 * ((n[0] - b[0]) ** 2 + (n[1] - b[1]) ** 2 + (n[2] - b[2]) ** 2) ** .5, n))
    if b not in par: raise SystemExit("❌ 길 없음 — 끝점이 부품 속에 갇혔는지 확인")
    p = [b]
    while par[p[-1]] is not None: p.append(par[p[-1]])
    return [LO + G * np.array(c) for c in p[::-1]]

def dense(P, step):
    out = [P[0]]
    for a, b in zip(P, P[1:]):
        n = max(1, int(np.ceil(np.linalg.norm(b - a) / step)))
        out += [a + (b - a) * t / n for t in range(1, n + 1)]
    return out

def simplify(occ, P):
    def clear(a, b): return not any(occ[cell(m)] for m in dense([a, b], 1.0))
    out, i = [P[0]], 0
    while i < len(P) - 1:
        j = len(P) - 1
        while j > i + 1 and not clear(P[i], P[j]): j -= 1
        out.append(P[j]); i = j
    return out

def wires(P):
    n, X = len(P), np.array([1.0, 0, 0])
    s, side = X.copy(), []
    for i in range(n):
        t = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; t = t / (np.linalg.norm(t) or 1)
        v = s - t * (s @ t)
        if np.linalg.norm(v) < 0.2: v = np.cross(t, [0, 1.0, 0])
        s = v / np.linalg.norm(v); side.append(s)
    L = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(P, P[1:])])])
    out = []
    for i in range(n):
        w = max(0.0, 1 - min(L[i], L[-1] - L[i]) / 14.0)   # 양 끝은 핀 줄(X)에 맞춘다
        v = side[i] * (1 - w) + X * w; out.append(v / (np.linalg.norm(v) or 1))
    return [[P[i] + out[i] * d for i in range(n)] for d in (2.5, 0.0, -2.5)]

def route(job):
    name, spec, k = job
    sys.argv = ["violations_sky.py", name]
    import violations_sky as V
    A = V._load(name); last = spec["last"]; bx = boxes(A, V, k, last); done, res, log = [], {}, []
    for cab, c in spec["cables"].items():
        occ = np.zeros(DIM, bool)
        for _, p, R, h in bx: e = np.abs(R) @ h + INF; block(occ, p - e, p + e)
        for q in done:
            for m in dense(q, 3.0): block(occ, m - 9, m + 9)
        a, b = np.array(c["a"], float), np.array(c["b"], float)
        ix = np.indices(DIM).reshape(3, -1).T * G + LO
        for pt in (a, b):   # 끝점 14mm 둘레는 연다(부품에 꽂히는 자리 — ㄱ자 브라켓 상자 안쪽에 단자가 있는 경우)
            occ &= ~(np.linalg.norm(ix - pt, axis=1) <= 14).reshape(DIM)
        P = simplify(occ, astar(occ, cell(a), cell(b))); P[0], P[-1] = a, b; P = dense(P, 4.0); done.append(P)
        W = wires(P)
        if "tail" in c: W = [w + [np.array(c["tail"], float) + [d, 0, 0]] for w, d in zip(W, (2.5, 0.0, -2.5))]
        bad = {}
        for w in W:
            for m in dense(w, 1.0):
                if min(np.linalg.norm(m - a), np.linalg.norm(m - b)) < 9: continue
                for n_, p, R, h in bx:
                    if (np.abs(R.T @ (m - p)) < h - 0.3).all(): bad[n_] = bad.get(n_, 0) + 1
        log.append("%s %s: 뚫는 곳 %s" % (k, cab, bad or "없음"))
        res["%s%d" % (cab, k)] = [[[round(float(v), 2) for v in x] for x in w] for w in W]
    return res, log

def port_mark(mb_p, mb_R, port, color=0xff2d75):
    """메인보드 단자 글자(1~4 = OUTPUT, A~D = INPUT)에 두르는 색 테두리 줄. 조립도 bands 에 더한다. mb_p·mb_R = 메인보드 부품의 최종 p·R."""
    x = -18.5 + 3 * "1234".index(port) if port in "1234" else 15.5 + 3 * "ABCD".index(port)
    pts = [np.array(mb_p, float) + np.array(mb_R, float) @ np.array([x + dx, 41.6 - 21.25, -16 + dz]) for dx, dz in ((-1.6, -2.0), (1.6, -2.0), (1.6, 2.0), (-1.6, 2.0), (-1.6, -2.0))]
    return [{"pts": [[round(float(v), 2) for v in a], [round(float(v), 2) for v in b]], "closed": False, "r": 0.45, "color": color} for a, b in zip(pts, pts[1:])]

LED_Z = {4: -3.0, 2: 2.8, 1: 8.6}   # 스카이로보 메인보드 LED 줄(부품 좌표 z) — make-metasky-parts.mjs 의 y=[3, -2.8, -8.6]
LED_X = {"R": -11.0, "G": 11.0}      # 빨강 = 왼쪽, 연두 = 오른쪽
LED_TOP = 8.05                       # LED 윗면 높이(부품 좌표 y)
LED_ON = {"R": 0xe0182d, "G": 0x7ed321}

def mode_mark(mb_p, mb_R, leds):
    """스카이로보 메인보드의 켜지는 LED 를 선명한 색 고리로 덧그리는 줄. leds = 책에 나온 대로 ["R2"] 처럼 색(R 빨강·G 연두)+숫자(4·2·1).
    부품은 꺼진 색 그대로 두고 그 조립도 finalBands 에만 더한다(큐보 mode_mark 와 같은 방식). mb_p·mb_R = 메인보드 부품의 최종 p·R."""
    out = []
    for led in leds:
        side, x, z = led[0], LED_X[led[0]], LED_Z[int(led[1:])]
        # 고리 반지름 1.0 + 굵기 1.1 → LED(반지름 2.1)를 덮고 윗면 위로 0.4 만 나온다
        pts = [np.array(mb_p, float) + np.array(mb_R, float) @ np.array([x + np.cos(a), LED_TOP - 0.7, z + np.sin(a)]) for a in np.arange(8) * np.pi / 4]
        out.append({"pts": [[round(float(v), 2) for v in q] for q in pts], "closed": True, "r": 1.1, "color": LED_ON[side]})
    return out

if __name__ == "__main__":
    import asmpath
    name = sys.argv[1]
    spec = json.load(open(asmpath.resolve(name + "_cable_spec.json"), encoding="utf-8"))
    with Pool(2) as pool: results = pool.map(route, [(name, spec, spec["last"]), (name, spec, spec["last"] + 1)])
    out = {}
    for r, log in results: out.update(r); print("\n".join(log))
    json.dump(out, open(asmpath.resolve(name + "_cables.json"), "w", encoding="utf-8"))
    print("저장:", name + "_cables.json")
