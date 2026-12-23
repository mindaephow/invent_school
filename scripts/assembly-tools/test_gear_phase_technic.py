# 프로보 테크닉 전용 사본 — test_gear_phase.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# mv.mesh_gear 검사 — ① 석궁봇 30번에서 손으로 찾은 ±15° 를 도구가 내는지 ② 무작위 40가지 자세·중심선 방향에서 도구를 쓰면 화면 겹침 검사(design-collision.js)가 통과하는지.  실행: python test_gear_phase_technic.py
import sys, os, json, random, subprocess, tempfile, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import moves_technic as mv
from asmlib_technic import euler_to_R
bad = 0
def ok(label, cond, info=""):
    global bad
    bad += not cond; print(("✅ " if cond else "❌ ") + label, info)
def quat(R):
    t = R[0, 0] + R[1, 1] + R[2, 2]
    if t > 0: s = np.sqrt(t + 1) * 2; w = s / 4; x = (R[2, 1] - R[1, 2]) / s; y = (R[0, 2] - R[2, 0]) / s; z = (R[1, 0] - R[0, 1]) / s
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]: s = np.sqrt(1 + R[0, 0] - R[1, 1] - R[2, 2]) * 2; w = (R[2, 1] - R[1, 2]) / s; x = s / 4; y = (R[0, 1] + R[1, 0]) / s; z = (R[0, 2] + R[2, 0]) / s
    elif R[1, 1] > R[2, 2]: s = np.sqrt(1 + R[1, 1] - R[0, 0] - R[2, 2]) * 2; w = (R[0, 2] - R[2, 0]) / s; x = (R[0, 1] + R[1, 0]) / s; y = s / 4; z = (R[1, 2] + R[2, 1]) / s
    else: s = np.sqrt(1 + R[2, 2] - R[0, 0] - R[1, 1]) * 2; w = (R[1, 0] - R[0, 1]) / s; x = (R[0, 2] + R[2, 0]) / s; y = (R[1, 2] + R[2, 1]) / s; z = s / 4
    return dict(x=float(x), y=float(y), z=float(z), w=float(w))
def Rz(d): c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
Rx90 = euler_to_R([90, 0, 0])
Rb = Rx90; pb = np.array([-41.5, 20.0, 23.5]); ps = np.array([-11.5, 20.0, 23.0])
R1, d = mv.mesh_gear(Rb, ps, Rb, pb); ok("석궁봇 30번(같은 자세, 중심선 x): 15° 돌림", abs(abs(d) - 15) < 0.05, d)
_, d2 = mv.mesh_gear(R1, ps, Rb, pb); ok("이미 엇갈린 것은 0°", abs(d2) < 0.05, d2)
random.seed(7); cases = []
for _ in range(40):
    beta, sig, phi = random.uniform(0, 360), random.uniform(0, 360), random.uniform(0, 360)
    b0 = np.zeros(3); s0 = 30 * np.array([np.cos(np.radians(phi)), np.sin(np.radians(phi)), 0])
    Rb_, Rs_ = Rz(beta) @ Rx90, Rz(sig) @ Rx90
    R2, _ = mv.mesh_gear(Rs_, s0, Rb_, b0)
    cases.append(dict(pb=b0.tolist(), ps=s0.tolist(), qb=quat(Rb_), qs=quat(Rs_), qs2=quat(R2)))
js = '''const fs=require('fs');const w={};new Function('window',fs.readFileSync(process.argv[2],'utf8'))(w);const C=w.IVS_COLLISION;
const big=C.coreBoxes('큰기어',[46,9,46]),small=C.coreBoxes('작은기어',[17.6,8,17.6]);const cs=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));
let before=0,after=0;const P=(a)=>({x:a[0],y:a[1],z:a[2]});
for(const c of cs){if(C.boxesOverlap(big,P(c.pb),c.qb,small,P(c.ps),c.qs,0.05))before++;if(C.boxesOverlap(big,P(c.pb),c.qb,small,P(c.ps),c.qs2,0.05))after++;}
console.log(before+' '+after);'''
with tempfile.TemporaryDirectory() as td:
    jp, cp = os.path.join(td, "t.js"), os.path.join(td, "c.json")
    open(jp, "w", encoding="utf-8").write(js); json.dump(cases, open(cp, "w"))
    out = subprocess.run(["node", jp, os.path.join(HERE, "..", "..", "public", "design-collision.js"), cp], capture_output=True, text=True, encoding="utf-8").stdout.split()
before, after = int(out[0]), int(out[1])
ok("무작위 40건: 도구를 안 쓰면 겹침이 여러 건 잡힌다(검사가 살아 있음)", before >= 10, "%d건" % before)
ok("무작위 40건: 도구를 쓰면 겹침 0건", after == 0, "%d건" % after)
print("실패 %d" % bad if bad else "모두 통과"); sys.exit(1 if bad else 0)
