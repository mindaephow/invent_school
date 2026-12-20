# 스카이 로보 전용 사본 — holesearch.py 에서 갈라냈다(2026-12-20). 원본(큐보) 수정은 자동으로 들어오지 않는다.
# 분류 ① 결합 방식과 무관한 도구(이름·경로만 바꿈). 함께 쓰는 asmlib_sky·stepchecks_sky·violations_sky 의 결합 규칙은 따로다.
# 홀라인 맞추기 보조(모서리 자동 탐색) — 판 모서리 읽기가 몇 px 어긋나 holefit 가 미달할 때(눈으로 읽은 모서리 ±10px) 모서리 8개 좌표를 한 개씩 움직여 holefit(DoG) 평균 오차가 가장 작아지는 모서리를 찾는다
# (모서리는 내가 눈으로 읽은 값이라 고쳐 읽는 것이다. holefit 의 통과 기준·방식은 그대로다 — 마지막에 holefit 를 그 모서리로 한 번 더 돌려 통과하면 fits 가 써진다.)
#   (2026-12-06, avoider 25·29번) 한 걸음 크기는 칸 간격(피치)에 맞춘다 — 작은 격자는 작게 움직인다. 칸이 6개 미만이면 holefit 이 구멍 6개 이상을 붙여야 해서 검증이 안 되므로 바로 끝낸다.
#   시간 상한: 환경변수 HOLESEARCH_MAX_SEC(기본 120초). 넘으면 지금까지 최선 모서리와 "시간 초과"를 내고 통과로 쓰지 않는다(종료코드 2). holefit 이 퇴화·넘침으로 거른 격자는 점수에 큰 벌점(+50)을 준다. 종료코드: 통과 0 · 미달 1 · 시간 초과 2.
#   python holesearch_sky.py <이름> <번호> <라벨> <칸> <줄> c1r1x c1r1y cNr1x cNr1y cNrMx cNrMy c1rMx c1rMy [어두운판]
import asmpath  # 조립도 파일 자리(스카이로보/조립도/<권>/<이름>/) 연결
import subprocess, sys, re, os, time, math, itertools
sys.stdout.reconfigure(encoding="utf-8")
a = sys.argv[1:]
if len(a) < 13: print("".join(l[2:] if l.startswith("# ") else l[1:] for l in open(__file__, encoding="utf-8").read().splitlines(True)[:6] if l.startswith("#")), end=""); sys.exit(1)
name, step, label, cols, rows = a[0], a[1], a[2], a[3], a[4]
C = [float(v) for v in a[5:13]]; extra = a[13:]
here = os.path.dirname(os.path.abspath(__file__))
cells = int(cols) * int(rows)
if cells < 6:
    print("❌ 격자가 %d칸뿐이라 holefit 이 구멍 6개 이상을 붙일 수 없다 — 이 도구로는 검증할 수 없다(탐색하지 않는다). C3 사다리의 다음 단계로 간다." % cells); sys.exit(1)
# 칸 간격(피치) 추정: 모서리 순서 c1r1·cNr1·cNrM·c1rM — 칸 방향 길이/칸수, 줄 방향 길이/줄수 중 작은 값
_pv = [v for v in (math.hypot(C[2] - C[0], C[3] - C[1]) / int(cols) if int(cols) > 1 else None, math.hypot(C[6] - C[0], C[7] - C[1]) / int(rows) if int(rows) > 1 else None) if v is not None]
PITCH = min(_pv)
S0 = max(2, min(8, int(round(0.3 * PITCH))))   # 첫 걸음 = 피치의 30%(최대 8px) — 예전엔 항상 8px 에서 시작해 작은 격자에선 칸 하나를 넘겨 버렸다
STEPS = sorted({S0, max(1, S0 // 2), max(1, S0 // 4), 1}, reverse=True)
MAX_SEC = float(os.environ.get("HOLESEARCH_MAX_SEC", "120")); T0 = time.time()
class TimeUp(Exception): pass
def run(c):
    left = MAX_SEC - (time.time() - T0)
    if left <= 0: raise TimeUp()
    try:
        p = subprocess.run([sys.executable, os.path.join(here, "holefit_sky.py"), name, step, label, cols, rows] + [str(int(round(v))) for v in c] + extra, capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=left + 5)
    except subprocess.TimeoutExpired: raise TimeUp()
    out = p.stdout
    m = re.findall(r"\[(?:DoG|기본|어두운판)\][^\n]*?(\d+)개 배정\((\d+)%\) \| 오차 평균 ([\d.]+)px 최대 ([\d.]+)px \| ([^\n]*)", out)
    ok = "통과 —" in out
    if not m: return 99.0, 0, ok
    # holefit 는 방식(기본/어두운판 → DoG)을 차례로 시도한다 — 그중 가장 나은 줄로 점수를 매긴다(2026-11-22: 예전엔 [DoG] 줄만 읽어 어두운판·기본이 첫 방식에서 끝나면 오차가 99.0 으로 찍혔다)
    # 퇴화·넘침(tail 이 "퇴화" 로 시작)은 오차가 작아도 쓸 수 없는 격자라 +50 — 안 그러면 탐색이 퇴화 격자 쪽으로 끌려간다(avoider 25·29번)
    return min((float(mean) + (0 if int(pct) >= 40 else 50) + (50 if tail.startswith("퇴화") else 0), int(pct)) for n, pct, mean, mx, tail in m) + (ok,)
best = 99.0
try:
    best, pct, ok = run(C); print("시작", round(best, 2), pct, ok, "| 걸음", STEPS, "px · 상한 %.0f초" % MAX_SEC)
    for dlt in STEPS:
        improved = True
        while improved and not ok:
            improved = False
            for i in range(8):
                for d in (-dlt, dlt):
                    t = list(C); t[i] += d; e, p, o = run(t)
                    if e < best - 0.01: best, C, pct, ok, improved = e, t, p, o, True
                    if ok: break
                if ok: break
            print("  step", dlt, "→", round(best, 2), pct, [int(v) for v in C])
            if ok: break
        if ok: break
    print("최종 모서리:", " ".join(str(int(round(v))) for v in C), "| 오차", round(best, 2), "통과" if ok else "미달")
    if not ok:   # 한 개씩 움직여서는 안 풀릴 때: 모서리 둘씩 함께 움직여 본다(걸음은 마지막 두 단계 중 큰 쪽의 절반 이하, 최대 3px)
        sp = max(1, min(3, S0 // 2))
        for i, j in itertools.combinations(range(8), 2):
            for di, dj in ((sp, sp), (sp, -sp), (-sp, sp), (-sp, -sp)):
                t = list(C); t[i] += di; t[j] += dj; e, p, o = run(t)
                if e < best - 0.01: best, C, pct, ok = e, t, p, o
                if ok: break
            if ok: break
        print("쌍 탐색 후 모서리:", " ".join(str(int(round(v))) for v in C), "| 오차", round(best, 2), "통과" if ok else "미달")
except TimeUp:
    print("⏱ 시간 초과(%.0f초 상한, HOLESEARCH_MAX_SEC) — 통과로 쓰지 않는다. 지금까지 최선 모서리: %s | 점수 %.2f" % (MAX_SEC, " ".join(str(int(round(v))) for v in C), best))
    sys.exit(2)
sys.exit(0 if ok else 1)
