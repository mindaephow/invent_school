# 캐릭터 시트에서 자세를 잘라 배경을 투명하게 만든다 → public/*.png
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent
SHEETS = H.parents[3] / "public" / "youtube" / "chars"
CUTS = {
    "pooh": ("poohssam-A", (105, 75, 492, 675)),
    "pooh_wave": ("poohssam-A", (1258, 705, 1538, 1095)),
    "zoomy": ("zoomy", (75, 70, 510, 598)),
    "zoomy_smile": ("zoomy", (80, 725, 285, 985)),
    "zoomy_shock": ("zoomy", (322, 725, 525, 985)),
    "zoomy_yuck": ("zoomy", (565, 725, 772, 985)),
    "boardy": ("boardy", (118, 75, 525, 582)),
    "gear_big": ("the-cogs", (66, 128, 283, 410)),
    "gear_mid": ("the-cogs", (287, 138, 446, 410)),
    "gear_small": ("the-cogs", (450, 218, 582, 410)),
}
for name, (sheet, box) in CUTS.items():
    im = Image.open(SHEETS / f"{sheet}.jpg").convert("RGB").crop(box)
    bg = max(im.getcolors(im.width * im.height))[1]  # 가장 많은 색 = 시트 바탕
    w, h = im.size
    px = list(im.getdata())
    near = [max(abs(p[i] - bg[i]) for i in range(3)) <= 9 for p in px]
    a = [255] * (w * h)
    seen = bytearray(w * h)
    # 바탕색 덩어리 중 가장자리에 닿거나 큰 것(다리 사이·전선 고리)만 지운다. 작은 것은 눈·장갑의 흰 빛
    for start in range(w * h):
        if not near[start] or seen[start]:
            continue
        seen[start] = 1
        comp, edge = [start], False
        for k in comp:
            x, y = k % w, k // w
            edge = edge or x in (0, w - 1) or y in (0, h - 1)
            for n, ok in ((k - 1, x > 0), (k + 1, x < w - 1), (k - w, y > 0), (k + w, y < h - 1)):
                if ok and near[n] and not seen[n]:
                    seen[n] = 1
                    comp.append(n)
        if edge or len(comp) > 250:
            for k in comp:
                a[k] = 0
    # 시트의 가는 가로 안내선(밝은 색, 세로 6px 이하)도 지운다
    for x in range(w):
        y = 0
        while y < h:
            if not a[y * w + x]:
                y += 1
                continue
            e = y
            while e < h and a[e * w + x]:
                e += 1
            if e - y <= 6 and all(min(px[k * w + x]) > 170 for k in range(y, e)):
                for k in range(y, e):
                    a[k * w + x] = 0
            y = e
    out = im.convert("RGBA")
    out.putalpha(Image.frombytes("L", im.size, bytes(a)))
    out.save(H / "public" / f"{name}.png")
# 확인용 한 장
sheet = Image.new("RGBA", (2200, 1300), (90, 140, 200, 255))
x = y = 0
for name in CUTS:
    s = Image.open(H / "public" / f"{name}.png")
    if x + s.width > 2200: x, y = 0, y + 620
    sheet.alpha_composite(s, (x, y)); x += s.width + 20
sheet.convert("RGB").save(H / "out_sprites.jpg")
