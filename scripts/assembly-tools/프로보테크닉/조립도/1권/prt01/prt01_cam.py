# prt01 1~9번 카메라·격자: 책 그림(refs/prt01/NN.jpg)에서 읽은 점 ↔ 모델 3D 점 → mkfit3d_technic.py 로 fits P·Q 와 NN_axes.json,
# NN_4.jpg(책 그림 위에 모델 구멍 칸-줄 번호를 투영한 대조 그림, 빨강 M = 모델이 결합한 구멍)를 만든다.
#   scripts/assembly-tools 에서: python 프로보테크닉/조립도/1권/prt01/prt01_cam.py [번호 …]
# 픽셀은 3배 확대(crop_ticks_technic.py)에서 읽은 (cx, cy) 이고 원점은 (ox, oy): 원본 = (ox + cx/3, oy + cy/3).
import sys, os, json, subprocess
import numpy as np, cv2
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.getcwd()
R = os.path.join(HERE, "refs", "prt01")
XS = [-55 + 10 * i for i in range(12)]

def px(o, *pts): return [[list(p), [round(o[0] + c[0] / 3, 1), round(o[1] + c[1] / 3, 1)]] for p, c in pts]
def ltab(x, up, flat):   # L탭 세운 구멍 3개(위→아래) + 눕힌 구멍 2개(앞, 뒤)
    return [((x, y, 35), c) for y, c in zip((60.2, 50.2, 40.2), up)] + [((x, 36, z), c) for z, c in zip((30, 20), flat)]
def grid(cols, rows, origin, col, row, holes):   # holes = 모델이 결합한 (칸, 줄)
    return dict(cols=cols, rows=rows, origin=origin, col=col, row=row, holes=holes)

EAR = grid(2, 4, [35, 34.25, 30], [-70, 0, 0], [0, 0, -10], [(1, 1), (2, 1), (1, 2), (2, 2)])
UP = grid(2, 3, [35, 60.2, 35], [-70, 0, 0], [0, -10, 0], [])
CPU = grid(11, 2, [35, 57.25, 25], [0, 0, -5], [-70, 0, 0], [(6, 1), (6, 2)])
def plate(y0, z, holes): return grid(12, 8, [-55, y0, z], [10, 0, 0], [0, -10, 0], holes)
P56 = [("c1r1", -55, 74), ("c1r8", -55, 4), ("c12r1", 55, 74), ("c12r8", 55, 4), ("c6r1", -5, 74)]

STEPS = {
 1: dict(pts=px((505, 0), *ltab(35, [(873, 530), (875, 652), (875, 775)], [(945, 797), (1035, 748)]), *ltab(-35, [(180, 182), (180, 305), (180, 428)], [(240, 448), (335, 398)])),
         P=EAR, Q=UP),
 2: dict(pts=px((505, 0), *ltab(35, [(873, 580), (873, 700), (873, 822)], [(945, 857), (1032, 800)])[:3], *ltab(35, [], [(945, 857), (1032, 800)])[1:], *ltab(-35, [(182, 238), (182, 360), (182, 482)], [(245, 505), (338, 452)])),
         P=dict(EAR, holes=[(1, 4), (2, 4)]), Q=UP),
 3: dict(pts=px((505, 0), *ltab(35, [(848, 525), (848, 625), (848, 725)], [])[:3], *ltab(-35, [(300, 250), (300, 345), (300, 440)], [])[:3],
                ((35, 37, 20), (972, 705)), ((-35, 37, 20), (428, 425)))
             + [[[35, 3.25, 50], [751.7, 379.7]], [[35, 3.25, -20], [934.2, 288]], [[45, 3.25, -20], [960, 302]], [[40, 3.25, 15], [856.7, 341.3]]],
         P=grid(15, 3, [35, 3.25, 50], [0, 0, -5], [5, 0, 0], [(5, 1), (11, 1)]), Q=dict(EAR, holes=[(1, 1), (2, 1), (1, 4), (2, 4)])),
 4: dict(pts=px((505, 0), *[((35, 57.25, z), c) for z, c in ((25, (820, 765)), (20, (858, 740)), (15, (900, 718)), (10, (945, 700)), (5, (985, 678)), (-10, (1120, 607)), (-15, (1165, 585)), (-20, (1207, 563)), (-25, (1248, 545)))],
                ((-35, 37, 20), (258, 640)), ((35, 35.25, 10), (945, 920))),
         P=CPU, Q=UP),
 5: dict(pts=px((505, 0), ((-55, 74, 1), (378, 105)), ((-55, 4, 1), (378, 828)), ((55, 74, 1), (1087, 533)), ((55, 4, 1), (1085, 1248)), ((-5, 74, 1), (699, 298)), ((5, 4, 1), (765, 1055)),
                ((-35, 64, 1), (508, 290)), ((-35, 44, 11), (420, 515)), ((35, 44, 11), (865, 790)), ((-5, 14, 11), (610, 950)), ((5, 14, 11), (672, 975)), ((35, 14, 1), (956, 1070)), ((-55, 44, 1), (378, 418)), ((55, 34, 1), (1085, 945))),
         P=plate(74, 1, [(3, 4), (10, 4), (6, 7), (7, 7)]), Q=grid(2, 1, [-5, 14, 11], [10, 0, 0], [0, -10, 0], [(1, 1), (2, 1)])),
 6: dict(pts=px((505, 0), ((-55, 74, 1), (390, 118)), ((-55, 4, 1), (390, 828)), ((55, 74, 1), (1077, 538)), ((55, 4, 1), (1075, 1245)), ((-5, 74, 1), (702, 305)), ((5, 24, 1), (765, 848)),
                ((-35, 64, 1), (515, 295)), ((-35, 44, 11), (425, 512)), ((35, 44, 11), (865, 785)), ((-55, 44, 1), (390, 425))),
         P=plate(74, 1, [(6, 7), (7, 7)]), Q=grid(2, 1, [-5, 14, 13], [10, 0, 0], [0, -10, 0], [(1, 1), (2, 1)])),
 7: dict(pts=px((505, 0), ((35, 60.2, 38), (750, 790)), ((35, 50.2, 38), (750, 870)), ((-35, 50.2, 38), (432, 718)), ((-5, 120.2, 39), (550, 245)), ((5, 120.2, 39), (598, 272)),
                ((35, 59.25, 0), (1008, 750)), ((35, 3.25, 30), (808, 1210)), ((35, 3.25, 0), (1010, 1170))),
         P=plate(120.2, 37, [(3, 7), (3, 8), (10, 7), (10, 8), (6, 1), (7, 1)]), Q=UP),
 8: dict(pts=px((0, 0), ((-35, 90.2, 47), (650, 470)), ((35, 90.2, 47), (1083, 687)), ((-59, 124.2, 37), (575, 120)), ((59, 124.2, 37), (1295, 462)), ((35, 60.2, 38), (1140, 880)), ((35, 50.2, 38), (1140, 945))),
         P=plate(120.2, 37, [(3, 4), (10, 4)]), Q=grid(2, 1, [-35, 90.2, 57], [70, 0, 0], [0, -10, 0], [(1, 1), (2, 1)])),
 9: dict(pts=px((0, 0), *[((35, 57.25, 25 - 5 * i), c) for i, c in enumerate([(370, 733), (405, 750), (438, 767), (472, 785), (508, 800), (542, 820), (575, 835), (608, 852), (642, 868), (675, 885), (710, 902)])],
                ((35, 36, 30), (340, 883)), ((35, 36, 20), (403, 912)), ((35, 35.25, 10), (472, 965)), ((35, 35.25, 0), (540, 998)), ((-35, 57.25, -25), (1185, 665))),
         P=CPU, Q=dict(EAR, holes=[(1, 1), (1, 2), (1, 3), (1, 4)])),
}

sys.path.insert(0, HERE)
from pnp_technic import fit
def SIZE(n):
    h, w = cv2.imread(os.path.join(R, "%02d.jpg" % n)).shape[:2]; return w, h

def run(n):
    s = STEPS[n]; fr = os.path.join(R, "fits"); os.makedirs(fr, exist_ok=True)
    for lab in ("Q", "P"):   # P 를 마지막에: NN_axes.json 은 P 기준
        g = s[lab]; spec = os.path.join(os.environ.get("TEMP", "."), "prt01_%02d_%s.json" % (n, lab))
        fv = min((2, 3, 4, 6, 8, 10, 12, 15, 20, 30), key=lambda f: fit([p for p, q in s["pts"]], [q for p, q in s["pts"]], *SIZE(n), f)[0])
        json.dump({"fov": fv, "pts": s["pts"], "grid": {k: g[k] for k in ("origin", "col", "row")}, "note": "책 그림 점 읽기(prt01_cam.py)", "axes_target": [0, 50, 10]}, open(spec, "w", encoding="utf-8"), ensure_ascii=False)
        r = subprocess.run([sys.executable, "mkfit3d_technic.py", "prt01", str(n), lab, str(g["cols"]), str(g["rows"]), spec], capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        print(n, lab, (r.stdout + r.stderr).strip().replace("\n", " | ")[:600])
        if r.returncode: return
    S = 2
    out = cv2.resize(cv2.imread(os.path.join(R, "%02d.jpg" % n)), None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
    for lab, col in (("P", (255, 0, 0)), ("Q", (0, 140, 255))):
        f = json.load(open(os.path.join(fr, "%02d_%s.json" % (n, lab)), encoding="utf-8"))
        for c, r_, x, y in f["pts"]:
            p = (int(x * S), int(y * S)); m = (c, r_) in s[lab]["holes"]
            cv2.circle(out, p, 6 if m else 2, (0, 0, 255) if m else col, 2 if m else -1)
            cv2.putText(out, ("M " if m else "") + "%s%d-%d" % (lab, c, r_), (p[0] + 5, p[1] - 3), 0, 0.45 if m else 0.3, (0, 0, 255) if m else col, 1)
    cv2.imwrite(os.path.join(R, "%02d_4.jpg" % n), out, [cv2.IMWRITE_JPEG_QUALITY, 90])

for n in ([int(a) for a in sys.argv[1:]] or sorted(STEPS)): run(n)
