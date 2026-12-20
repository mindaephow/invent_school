# 스카이 로보 전용 사본 — holefit.py 에서 갈라냈다(2026-12-20). 원본(큐보) 수정은 자동으로 들어오지 않는다.
# 분류 ① 결합 방식과 무관한 도구(이름·경로만 바꿈). 함께 쓰는 asmlib_sky·stepchecks_sky·violations_sky 의 결합 규칙은 따로다.
# 홀라인 맞추기(조립도에서 가장 중요한 첫 단추, 사용자 지시 2026-10-12) — 책 그림의 판 구멍을 찾아 칸×줄 격자에 정확히 맞추고, 오차를 재서 통과 못 하면 fits 를 쓰지 않는다.
#   python holefit_sky.py <이름> <번호> <라벨> <칸> <줄> c1r1x c1r1y cNr1x cNr1y cNrMx cNrMy c1rMx c1rMy [어두운판]
#     뒤 8개 = 판의 **바깥 윤곽 모서리 4곳**(원본 그림 좌표, 눈으로 읽는다): 칸1줄1 쪽 모서리, 칸N줄1 쪽, 칸N줄M 쪽, 칸1줄M 쪽 순서.
#     (칸1줄1 = 세계 −X·−Z 쪽 끝, 칸은 +X, 줄은 +Z 로 늘어난다)
#     어두운판 을 끝에 쓰면 검은 프레임용: 구멍 안쪽 밝은 조각(뒤가 비쳐 보이는 부분)을 찾는다. 기본은 밝은 판 위의 어두운 구멍.
#   하는 일: 모서리로 호모그래피를 만들어 각 구멍 자리(칸 가운데)를 예측 → 그 근처의 실제 구멍 블롭에 붙임 → 붙은 점으로 호모그래피를 다시 맞춤(반복).
#   통과 기준(하나라도 어기면 fits 를 쓰지 않는다): 붙은 구멍 ≥ 격자 칸수의 40%, 평균 오차 ≤ 2.0px, 최대 오차 ≤ 4.5px.
#   퇴화 검사(avoider 25·29번): 오차가 작아도 맞춘 격자의 줄·칸 간격이 기대 간격의 60% 미만으로 무너졌거나, 다른 칸의 점이 기대 간격의 절반 안으로 모였거나, 판 윤곽(모서리) 밖으로 반 칸 이상 넘치면(한 칸 밀림) 통과가 아니다 — 이유를 출력하고 fits 를 쓰지 않는다(모서리를 판 바깥 윤곽으로 다시 읽는다).
#   출력: refs/<이름>/fits/NN_<라벨>.json(찾은 점 + est=찾지 못해 격자로 채운 점), refs/<이름>/hf/NN_<라벨>.png(찾은 구멍 ●·격자 ✚·번호 겹친 확인 그림 — **반드시 눈으로 본다**).
import asmpath  # 조립도 파일 자리(스카이로보/조립도/<권>/<이름>/) 연결
import sys, os, json
import numpy as np, cv2
sys.stdout.reconfigure(encoding="utf-8")
if len(sys.argv) < 14: print("".join(l[2:] if l.startswith("# ") else l[1:] for l in open(__file__, encoding="utf-8").read().splitlines(True)[:13] if l.startswith("#")), end=""); sys.exit(1)   # 인자 없이 부르면 머리말(사용법)을 보여 준다
name, step, label, cols, rows = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
C = np.array([float(v) for v in sys.argv[6:14]], np.float32).reshape(4, 2)
dark_plate = len(sys.argv) > 14 and sys.argv[14] == "어두운판"
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "refs", name) + os.sep
im = cv2.imread(D + "%02d.jpg" % step); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
# 판 바깥 윤곽(모서리) → 칸 가운데 자리 예측용 호모그래피: 판 좌표 (0..cols, 0..rows) ↔ 그림. 칸 (c, r) 의 가운데 = (c−0.5, r−0.5)
H0, _ = cv2.findHomography(np.array([[0, 0], [cols, 0], [cols, rows], [0, rows]], np.float32), C, 0)
def node(H, c, r): return cv2.perspectiveTransform(np.array([[[c - 0.5, r - 0.5]]], np.float32), H)[0][0]
def nodes(H): return {(c, r): node(H, c, r) for c in range(1, cols + 1) for r in range(1, rows + 1)}
pred0 = nodes(H0)
pitch = float(np.mean([np.hypot(*(pred0[(c + 1, r)] - pred0[(c, r)])) for c in range(1, cols) for r in range(1, rows + 1)]))
def _mean_d(f, rng_a, rng_b): return float(np.mean([np.hypot(*f(a, b)) for a in rng_a for b in rng_b])) if len(rng_a) and len(rng_b) else None
pitch_c = _mean_d(lambda c, r: pred0[(c + 1, r)] - pred0[(c, r)], range(1, cols), range(1, rows + 1))   # 칸 방향(+X) 기대 간격
pitch_r = _mean_d(lambda c, r: pred0[(c, r + 1)] - pred0[(c, r)], range(1, cols + 1), range(1, rows))   # 줄 방향(+Z) 기대 간격
DEG_RATIO = 0.6   # 맞춘 간격이 기대의 이 비율 미만이면 퇴화
def degenerate(H, pred, P, sel):
    """맞춘 격자가 퇴화·한 칸 밀림이면 이유 문자열 목록, 아니면 []."""
    why = []
    fc = _mean_d(lambda c, r: pred[(c + 1, r)] - pred[(c, r)], range(1, cols), range(1, rows + 1)); fr = _mean_d(lambda c, r: pred[(c, r + 1)] - pred[(c, r)], range(1, cols + 1), range(1, rows))
    if fc is not None and fc < DEG_RATIO * pitch_c: why.append("칸 간격 퇴화(%.1fpx < 기대 %.1fpx 의 %d%%)" % (fc, pitch_c, DEG_RATIO * 100))
    if fr is not None and fr < DEG_RATIO * pitch_r: why.append("줄 간격 퇴화(%.1fpx < 기대 %.1fpx 의 %d%%)" % (fr, pitch_r, DEG_RATIO * 100))
    exp_min = min(v for v in (pitch_c, pitch_r) if v is not None)
    pts_all = np.array(list(pred.values()) + [P[k] for k in sel.values()]); owner = list(pred.keys()) + list(sel.keys())
    dm = np.hypot(*(pts_all[:, None, :] - pts_all[None, :, :]).transpose(2, 0, 1)); np.fill_diagonal(dm, 1e9)
    for i in range(len(owner)):   # 같은 칸(예측점↔그 칸에 붙은 점)끼리는 가까워야 정상 — 다른 칸끼리만 본다
        for j in np.nonzero(dm[i] < 0.5 * exp_min)[0]:
            if owner[i] != owner[j]: why.append("서로 다른 칸 %s·%s 의 점이 %.1fpx 안으로 모임(기대 간격 %.1fpx)" % (owner[i], owner[j], dm[i][j], exp_min)); break
        if len(why) and why[-1].startswith("서로"): break
    over = max(-cv2.pointPolygonTest(C.astype(np.float32).reshape(-1, 1, 2), (float(q[0]), float(q[1])), True) for q in (cv2.perspectiveTransform(np.array([[[a, b]]], np.float32), H)[0][0] for a, b in ((0, 0), (cols, 0), (cols, rows), (0, rows))))
    if over >= 0.5 * pitch: why.append("판 윤곽 밖으로 %.1f칸 넘침(한 칸 밀린 격자 의심 — 모서리를 판 바깥 윤곽으로 다시 읽는다)" % (over / pitch))
    return why
x0, y0 = int(max(0, C[:, 0].min() - 10)), int(max(0, C[:, 1].min() - 10)); x1, y1 = int(min(im.shape[1], C[:, 0].max() + 10)), int(min(im.shape[0], C[:, 1].max() + 10))
sub = g[y0:y1, x0:x1]
# 검출 방식 순서(2026-10-13 추가): 사용자가 준 방식(기본/어두운판)을 먼저 하고, 기준 미달이면 어두운 구멍(DoG) 방식을 이어서 시도한다.
#   DoG: 판이 검은색이라 구멍 뒤가 비쳐 보이지 않을 때(구멍이 검은 판 위의 더 어두운 원) — 주변보다 어두운 원을 후보로 잡고, 오차 큰 배정은 "못 찾음"으로 돌려 다시 맞춘다. 통과 기준은 방식과 상관없이 같다.
inside_full = np.zeros(g.shape, np.uint8); cv2.fillPoly(inside_full, [C.astype(np.int32).reshape(-1, 1, 2)], 1)
def candidates(mode):
    if mode == "DoG":
        g32 = g.astype(np.float32); inn = cv2.erode(inside_full, np.ones((9, 9), np.uint8))
        d = cv2.GaussianBlur(g32, (0, 0), 8.0) - cv2.GaussianBlur(g32, (0, 0), 3.0); d[inn == 0] = 0
        pk = (d == cv2.dilate(d, np.ones((11, 11), np.uint8))) & (d > np.percentile(d[inn > 0], 85))
        ys, xs = np.nonzero(pk); return np.array([[x, y] for x, y in zip(xs, ys)], float)
    inside = np.zeros(sub.shape, np.uint8); cv2.fillPoly(inside, [(C - np.array([x0, y0], np.float32)).astype(np.int32).reshape(-1, 1, 2)], 1); inside = cv2.erode(inside, np.ones((5, 5), np.uint8))
    if mode == "어두운판": m = ((sub > int(os.environ.get("HOLE_BRIGHT", "200"))) & (inside > 0)).astype(np.uint8) * 255
    else: m = ((sub < 140) & (inside > 0)).astype(np.uint8) * 255
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    return np.array([[cen[i][0] + x0, cen[i][1] + y0] for i in range(1, n) if 15 < st[i][4] < max(700, 0.9 * pitch ** 2) and 0.3 < st[i][2] / max(1, st[i][3]) < 3.8], float)
def fit_grid(P, robust, mode="DoG"):
    H = H0; sel = {}
    for it in range(12):
        pred = nodes(H); new = {}; used = set()
        tol = max(0.33, 0.5 - 0.04 * it)   # 처음엔 모서리 눈대중 오차를 받아주고(0.5칸), 맞출수록 엄격하게(0.33칸)
        for cr, pos in sorted(pred.items(), key=lambda kv: kv[0]):
            dist = np.hypot(*(P - pos).T); k = int(np.argmin(dist))
            if dist[k] < tol * pitch and k not in used: new[cr] = k; used.add(k)
        if len(new) < 6: break
        src = np.array([[c - 0.5, r - 0.5] for (c, r) in new], np.float32); dst = np.array([P[k] for k in new.values()], np.float32)
        Hn, _ = cv2.findHomography(src, dst, 0)
        if Hn is None: break
        H = Hn
        if new == sel: break
        sel = new
    if robust:   # 오차가 큰 배정은 "못 찾음"으로 돌리고 나머지로 다시 맞춘다
        for _ in range(6):
            pr = nodes(H); e = {cr: float(np.hypot(*(P[k] - pr[cr]))) for cr, k in sel.items()}
            if not e: break
            lim = max(2.5, 2.0 * float(np.median(list(e.values())))); bad = [cr for cr, v in e.items() if v > lim]
            if not bad or len(sel) - len(bad) < min((20 if mode == "DoG" else 10), max(5, int(0.5 * cols * rows))): break   # 남겨야 할 점 수는 칸 수의 절반을 넘지 않는다 — 칸이 10개뿐인 판(25프레임 2×5)은 이상한 구멍을 하나도 못 버려 풍차 14번이 7px 로 미달했다(2026-11-07)
            for cr in bad: del sel[cr]
            Hn, _ = cv2.findHomography(np.array([[c - 0.5, r - 0.5] for (c, r) in sel], np.float32), np.array([P[k] for k in sel.values()], np.float32), 0)
            if Hn is None: break
            H = Hn
    return H, sel
def evaluate(mode):
    P = candidates(mode)
    if len(P) < 6: print("  [%s] 구멍 후보가 너무 적다(%d)" % (mode, len(P))); return None
    H, sel = fit_grid(P, mode in ("DoG", "어두운판"), mode); pred = nodes(H)
    err = [float(np.hypot(*(P[k] - pred[cr]))) for cr, k in sel.items()]
    mean_e, max_e = (float(np.mean(err)), float(np.max(err))) if err else (99.0, 99.0)
    ok = len(sel) >= 0.4 * cols * rows and mean_e <= 2.0 and max_e <= 4.5
    why = degenerate(H, pred, P, sel) if sel else []
    if why: ok = False
    print("  [%s] 구멍 후보 %d개 → 격자 %d×%d 중 %d개 배정(%.0f%%) | 오차 평균 %.2fpx 최대 %.2fpx | %s" % (mode, len(P), cols, rows, len(sel), 100 * len(sel) / (cols * rows), mean_e, max_e, ("퇴화: " + "; ".join(why)) if why else ("통과" if ok else "기준 미달")))
    return dict(mode=mode, P=P, H=H, sel=sel, pred=pred, mean_e=mean_e, max_e=max_e, ok=ok, why=why)
_first = "어두운판" if dark_plate else "기본"
_tried = []
for _mode in (_first, "DoG"):
    _r = evaluate(_mode)
    if _r: _tried.append(_r)
    if _r and _r["ok"]: break
if not _tried: sys.exit("❌ 구멍 후보가 너무 적다 — 모서리·밝기 기준(어두운판)을 확인한다")
_best = next((t for t in _tried if t["ok"]), max(_tried, key=lambda t: (not t["why"], len(t["sel"]))))
P, H, sel, pred, mean_e, max_e, used_mode = _best["P"], _best["H"], _best["sel"], _best["pred"], _best["mean_e"], _best["max_e"], _best["mode"]
print("→ 사용한 방식: %s | 구멍 간격 약 %.1fpx" % (used_mode, pitch))
_cn = [cv2.perspectiveTransform(np.array([[[a, b]]], np.float32), H)[0][0] for a, b in ((0, 0), (cols, 0), (cols, rows), (0, rows))]   # 찾은 구멍들로 다시 맞춘 격자의 모서리 — 눈대중 모서리가 어긋나 기준 미달이면 이 값으로 다시 돌린다(2026-10-23 트레일러)
print("  다시 맞춘 모서리(다음 실행에 쓴다): " + " ".join("%.1f %.1f" % (c[0], c[1]) for c in _cn))
os.makedirs(D + "hf", exist_ok=True)
ov = im.copy()
for (c, r), pos in pred.items():
    found = (c, r) in sel
    cv2.drawMarker(ov, (int(pos[0]), int(pos[1])), (0, 0, 255) if found else (255, 0, 0), cv2.MARKER_CROSS, 8, 1)
    if found: cv2.circle(ov, (int(P[sel[(c, r)]][0]), int(P[sel[(c, r)]][1])), 3, (0, 200, 0), -1)
    cv2.putText(ov, "%d.%d" % (c, r), (int(pos[0]) + 3, int(pos[1]) - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.28, (0, 120, 255), 1)
cv2.polylines(ov, [C.astype(np.int32).reshape(-1, 1, 2)], True, (0, 255, 255), 1)
crop = ov[max(0, y0 - 10):y1 + 10, max(0, x0 - 10):x1 + 10]
cv2.imwrite(D + "hf/%02d_%s.png" % (step, label), cv2.resize(crop, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC))
ok = _best["ok"]   # evaluate 가 통과 기준(구멍 비율·오차)과 퇴화 검사를 함께 본 결과
if not ok:
    if _best["why"]: print("❌ 퇴화 격자 — 오차는 작아도 격자 모양이 틀렸다: " + "; ".join(_best["why"]))
    if cols * rows < 6: print("  (격자가 %d칸뿐이라 구멍 6개 이상 붙여야 하는 이 도구로는 검증할 수 없다 — C3 사다리의 다음 단계로 간다)" % (cols * rows))
    sys.exit("❌ 통과 못 함(기준: 구멍 ≥40%%, 평균 ≤2.0px, 최대 ≤4.5px) — fits 를 쓰지 않는다. 확인 그림 %s 를 보고 모서리를 고쳐 다시 한다." % (D + "hf/%02d_%s.png" % (step, label)))
pts = [[c, r, round(float(P[sel[(c, r)]][0]), 2), round(float(P[sel[(c, r)]][1]), 2)] if (c, r) in sel else [c, r, round(float(pred[(c, r)][0]), 2), round(float(pred[(c, r)][1]), 2)] for c in range(1, cols + 1) for r in range(1, rows + 1)]
est = [[c, r] for c in range(1, cols + 1) for r in range(1, rows + 1) if (c, r) not in sel]
out = {"cols": cols, "rows": rows, "pts": pts, "name": "%s %d번 %s: 구멍 %d개를 찾아 %d×%d 격자에 호모그래피로 맞춤(오차 평균 %.2fpx·최대 %.2fpx) — holefit_sky.py" % (name, step, label, len(sel), cols, rows, mean_e, max_e), "est": est, "err_px": round(mean_e, 2), "max_err_px": round(max_e, 2)}
out.update({"tool": "holefit", "err_px": round(mean_e, 2), "max_err_px": round(max_e, 2), "found": len(sel), "found_ratio": round(len(sel) / (cols * rows), 2), "mode": used_mode})   # 규칙 점검(rulecheck_sky.py)이 읽는 출처 기록 — 이 도구가 기준을 통과해 만든 격자라는 표시
os.makedirs(D + "fits", exist_ok=True)
_fp = D + "fits/%02d_%s.json" % (step, label)
if os.path.exists(_fp): import shutil; shutil.copy2(_fp, _fp + ".bak")   # 통과해 덮기 전에 옛 fits 를 .bak 으로 남긴다(옛 손 격자 복원용)
json.dump(out, open(D + "fits/%02d_%s.json" % (step, label), "w", encoding="utf-8"), ensure_ascii=False)
print("✅ 통과 — fits/%02d_%s.json 저장(찾지 못해 격자로 채운 점 %d개). 확인 그림 hf/%02d_%s.png 를 눈으로 본다." % (step, label, len(est), step, label))
