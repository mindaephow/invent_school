# EQ 번호 하나의 "조립 후 모습"을 책 사진 위에 겹쳐 본다 — EQ 책은 조립이 끝난 사진이라 조립 후 자리를 먼저 책과 맞춘다(사용자 2026-12-06,
#   "이큐에선 조립한 모습을 먼저 만들고 조립전으로 분리한 다음 저장"). 계산 카메라(fits/NN_*.json 의 xyz3d·xyz3d_img, mkfit3d 가 만든 것)로
#   그 번호 부품의 구멍(원)·돌기(네모) 점을 사진에 찍는다. 점이 사진의 구멍·돌기 위에 오면 자리가 맞다 — 흰 바탕에 찍히거나 한 칸 밀리면 짝이 틀렸다.
#   python eq_overlay.py <이름> <번호> [--fit 파일이름]  → refs/<이름>/obs/NN_ov.jpg (원본 크기, 부품 번호·연결점 id 글자)
# 카메라가 없으면(fits 에 xyz3d 없음) 멈춘다 — EQ 규칙 4단계대로 mkfit3d 로 먼저 계산한다. 띄움(dir·hover)은 그리지 않는다(조립 후 자리).
import asmpath  # 조립도 파일 자리 연결
import sys, os, json, glob, math
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.stdout.reconfigure(encoding="utf-8")
import pnp, violations

HERE = os.path.dirname(os.path.abspath(__file__))
COL = [(220, 0, 0), (0, 90, 220), (0, 150, 0), (200, 0, 200), (0, 160, 160), (230, 120, 0), (90, 90, 90)]

def camera(name, N, fitname=None):
    fs = [os.path.join(HERE, "refs", name, "fits", fitname)] if fitname else sorted(glob.glob(os.path.join(HERE, "refs", name, "fits", "%02d_*.json" % N)))
    for f in fs:
        d = json.load(open(f, encoding="utf-8"))
        if d.get("xyz3d") and d.get("xyz3d_img"):
            fov = float((d.get("evidence") or {}).get("fov") or 15)
            return f, d, fov
    raise SystemExit("eq_overlay: %d번 계산 카메라가 없다(fits/%02d_*.json 에 xyz3d·xyz3d_img) — mkfit3d 로 먼저 푼다(EQ 규칙 4단계)" % (N, N))

def main():
    name, N = sys.argv[1], int(sys.argv[2])
    fitname = sys.argv[sys.argv.index("--fit") + 1] if "--fit" in sys.argv else None
    f, d, fov = camera(name, N, fitname)
    src = os.path.join(HERE, "refs", name, "%02d.jpg" % N)
    im = Image.open(src).convert("RGB"); W, H = im.size
    err, rv, tv = pnp.fit(d["xyz3d"], d["xyz3d_img"], W, H, fov)[:3]
    fpx = (H / 2) / math.tan(math.radians(fov) / 2); K = np.array([[fpx, 0, W / 2], [0, fpx, H / 2], [0, 0, 1]])
    P = lambda x: cv2.projectPoints(np.array([x], float), rv, tv, K, None)[0][0][0]
    A = violations._load(name); st = A.steps[N - 1]; dr = ImageDraw.Draw(im)
    for qi, q in enumerate(st.parts):
        b = getattr(q, "_base", None); p, R = (b if b is not None else (q.p, q.R)); p, R = np.asarray(p, float), np.asarray(R, float)
        c_ = COL[qi % len(COL)]
        for kind, sq in (("holes", False), ("pegs", True)):
            for c in q.conn.get(kind, []):
                x = P(p + R @ np.array(c["pos"], float)); r = 5
                (dr.rectangle if sq else dr.ellipse)([x[0] - r, x[1] - r, x[0] + r, x[1] + r], outline=c_, width=2)
                dr.text((x[0] + 6, x[1] - 6), "%d%s" % (qi, c["id"]), fill=c_)
        print("%d %s 중심 %s" % (qi, q.n, np.round(P(p)).astype(int).tolist()))
    os.makedirs(os.path.join(HERE, "refs", name, "obs"), exist_ok=True)
    out = os.path.join(HERE, "refs", name, "obs", "%02d_ov.jpg" % N); im.save(out, quality=92)
    print("카메라 %s (평균 %.2fpx) → %s" % (os.path.basename(f), err, out))

if __name__ == "__main__":
    main()
