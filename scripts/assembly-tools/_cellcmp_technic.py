# 프로보 테크닉 전용 사본 — _cellcmp.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# 책 링(초록 원)과 모델 결합 구멍을 같은 칸-줄 번호판 위에 그린다 — 책 링이 번호 몇에 있고 모델은 번호 몇에 끼웠는지 눈으로 대조 (2026-10-18)
#   python _cellcmp_technic.py <이름> <번호> <모델 부품의 번호들 콤마> [--판 x,z]   → refs/<이름>/NN_6.jpg  (파랑 = 칸-줄 번호, 빨강 M = 모델이 돌기를 꽂은 구멍)
#   --판 x,z : 격자를 그린 판의 모델 중심 좌표(칸 = (x−x중심)/10+(칸수+1)/2, 줄 = (z−z중심)/10+(줄수+1)/2). 안 주면 예전 방식(3줄 판 기준 x/10+8·z/10+2) — 볼링머신 7번(5줄 판, 숨은 본체와 어긋나게 x+5 에 놓음)에서 추가(2026-10-25)
import asmpath  # 조립도 파일 자리(프로보테크닉/조립도/<권>/<이름>/) 연결
import sys, json, numpy as np, cv2
sys.stdout.reconfigure(encoding="utf-8")
from pnp_technic import fit
name, N = sys.argv[1], int(sys.argv[2]); steps = [int(v) for v in sys.argv[3].split(",")]
PLATE = tuple(float(v) for v in sys.argv[sys.argv.index("--판") + 1].split(",")) if "--판" in sys.argv else None
f = json.load(open("refs/%s/fits/%02d_P.json" % (name, N), encoding="utf-8"))
src = np.float32([[x, y] for c, r, x, y in f["pts"] if c <= 15]); dst = np.float32([[c, r] for c, r, x, y in f["pts"] if c <= 15])
H, _ = cv2.findHomography(dst, src, 0)
S = 2.0
Pc = lambda c, r: cv2.perspectiveTransform(np.float32([[[c, r]]]), H)[0][0] * S
im = cv2.imread("refs/%s/%02d.jpg" % (name, N)); out = cv2.resize(im, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
for c in range(1, 19):
    for r in range(1, 10):
        if c <= 15 and r > f.get("rows", 3): continue
        if c > 15 and r > 9: continue
        p = Pc(c, r); cv2.putText(out, "%d-%d" % (c, r), (int(p[0]) - 18, int(p[1]) + 5), 0, 0.5, (255, 0, 0), 1)
src_py = open(name + ".py", encoding="utf-8").read()
if "# ── 부품 체크" in src_py:
    cut = src_py.index("# ── 부품 체크"); g = {"__name__": "x", "__file__": name + ".py"}; exec(compile(src_py[:cut], name + ".py", "exec"), g); A = g["A"]
else:   # 표시가 없는 조립도(3륜바이크)는 probe 로 돌려 A 를 읽는다(C9: __main__ 으로 돌리면 파일이 덮어써진다)
    import runpy; g = {}; A = next(v for v in runpy.run_path(name + ".py", run_name="probe").values() if hasattr(v, "steps") and hasattr(v, "parts") and hasattr(v, "meta"))
done = set()
for Pt in A.parts:
    if Pt.step.index not in steps: continue
    if getattr(Pt, "_base", None) and int((Pt.extra or {}).get("move", {}).get("at", 99)) > N: Pt.p, Pt.R = Pt._base   # 나중에 옮겨질 부품(3륜바이크 1~10번)은 처음 놓인 자세로 — 그 번호 화면의 자리(이 번호에서 이미 옮겨졌으면 옮긴 자세 그대로)
    for h in Pt.conn.get("pegs", []):
        w = Pt.world("peg", h)
        if abs(w["dir"][1]) < 0.7: continue
        x, z = float(w["pos"][0]), float(w["pos"][2])
        if "_sh12" in g and N < 12 and Pt.step.index <= 3: x -= float(g["_sh12"][0]); z -= float(g["_sh12"][2])   # 12번에서 합쳐 옮긴 215 조립은 그 앞 번호 시점 자리로 되돌린다
        if PLATE: c, r = (x - PLATE[0]) / 10 + (f["cols"] + 1) / 2, (z - PLATE[1]) / 10 + (f["rows"] + 1) / 2
        else:
            c, r = x / 10 + 8, z / 10 + 2   # 칸 = x/10+8, 줄 = z/10 + (줄수+1)/2 (이 도구는 3줄 판 기준 — 2줄 판은 줄 번호 −0.5)
            if f.get("rows") == 2: r -= 0.5
        key = (round(c, 1), round(r, 1))
        if key in done or not (0.5 <= c <= 18.5): continue
        if c <= 15.5 and not (0.5 <= r <= (f.get("rows", 3) + 0.5 if PLATE else 3.5)): continue
        done.add(key); p = Pc(c, r); cv2.circle(out, (int(p[0]), int(p[1])), 16, (0, 0, 255), 2)
        cv2.putText(out, "M", (int(p[0]) - 8, int(p[1]) - 20), 0, 0.8, (0, 0, 255), 2)
cv2.imwrite("refs/%s/%02d_6.jpg" % (name, N), out); print("저장", len(done), "개")
