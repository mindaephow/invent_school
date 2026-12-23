# 캐릭터 시트 원본 픽셀을 부품(몸통·팔·다리·눈·입)으로 오려 움직일 수 있게 만든다
# → public/rig/<이름>_*.png 와 src/chars/<이름>_rig.json. 좌표 = 시트 픽셀, 원점 = 발바닥 가운데
import json
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter
H = Path(__file__).resolve().parent
SHEETS = H.parents[3] / "public" / "youtube" / "chars"

def near(im, color, tol):
    d = ImageChops.difference(im, Image.new("RGB", im.size, color))
    r, g, b = d.split()
    return ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v <= tol else 0)

def outside(m):
    """m(지워도 되는 색) 중 가장자리에서 이어진 부분"""
    p = Image.new("L", (m.width + 2, m.height + 2), 255)
    p.paste(m, (1, 1))
    ImageDraw.floodfill(p, (0, 0), 128)
    return p.crop((1, 1, m.width + 1, m.height + 1)).point(lambda v: 255 if v == 128 else 0)

def cut(sheet, box, shadow=None, holes=()):
    im = sheet.crop(box)
    bg = sheet.getpixel((5, 5))
    gone = near(im, bg, 10)
    if shadow:
        gone = ImageChops.lighter(gone, near(im, shadow, 14))
    a = ImageChops.invert(outside(gone))
    for x, y in holes:  # 전선 고리 안처럼 둘러싸인 바탕
        p = (x - box[0], y - box[1])
        if a.getpixel(p) and max(abs(i - j) for i, j in zip(im.getpixel(p), bg)) <= 12:
            ImageDraw.floodfill(a, p, 0, thresh=0) if False else None
            m = near(im, bg, 12).copy()
            ImageDraw.floodfill(m, p, 128)
            a.paste(0, mask=m.point(lambda v: 255 if v == 128 else 0))
    out = im.convert("RGBA")
    out.putalpha(a.filter(ImageFilter.GaussianBlur(0.7)))
    return out

def features(sheet, box):
    """얼굴 상자에서 눈·눈썹·입만: 어둡거나 붉은 선 + 그 선에 둘러싸인 안쪽"""
    im = sheet.crop(box)
    r, g, b = im.split()
    dark = im.convert("L").point(lambda v: 255 if v < 125 else 0)
    red = ImageChops.subtract(r, g).point(lambda v: 255 if v > 45 else 0)
    line = ImageChops.lighter(dark, red).filter(ImageFilter.MaxFilter(3))
    a = ImageChops.invert(outside(ImageChops.invert(line)))
    out = im.convert("RGBA")
    out.putalpha(a.filter(ImageFilter.GaussianBlur(0.7)))
    return out

z = Image.open(SHEETS / "zoomy.jpg").convert("RGB")
OX, OY = 786, 590          # 두 번째 정면(팔 내림·빈 얼굴)의 발바닥 가운데
DX = 483                   # 첫 번째 정면(얼굴 있음)과의 가로 차이
parts = {}
out = H / "public" / "rig"
out.mkdir(parents=True, exist_ok=True)

def save(name, img, x, y):
    img.save(out / f"zoomy_{name}.png")
    parts[name] = {"x": x - OX, "y": y - OY, "w": img.width, "h": img.height}

save("body", cut(z, (645, 76, 1012, 444), holes=((760, 120), (790, 105), (822, 120), (800, 135), (775, 135))), 645, 76)
save("armL", cut(z, (575, 325, 656, 508)), 575, 325)
save("armR", cut(z, (917, 325, 998, 508)), 917, 325)
save("legL", cut(z, (658, 444, 784, 596), shadow=(205, 208, 205)), 658, 444)
save("legR", cut(z, (792, 444, 920, 596), shadow=(205, 208, 205)), 792, 444)
save("eyes", features(z, (195, 205, 415, 325)), 195 + DX, 205)
save("mouth_closed", features(z, (240, 325, 370, 395)), 240 + DX, 325)
# 표정 칸은 작게 그려져 있어 정면 크기로 키운다. (원래 상자, 입 가운데의 정면 좌표)
K = 277 / 195
for name, box in {"mouth_o": (395, 892, 455, 948), "mouth_wide": (866, 892, 950, 950)}.items():
    m = features(z, box)
    m = m.resize((round(m.width * K), round(m.height * K)), Image.LANCZOS)
    save(name, m, 303 + DX - m.width // 2, 360 - m.height // 2)

(H / "src" / "chars" / "zoomy_rig.json").write_text(json.dumps(parts), encoding="utf-8")
# 확인용: 다시 붙인 모습
W = Image.new("RGBA", (460, 560), (90, 140, 200, 255))
for n in ("legL", "legR", "armL", "armR", "body", "eyes", "mouth_closed"):
    p = parts[n]
    W.alpha_composite(Image.open(out / f"zoomy_{n}.png"), (p["x"] + 230, p["y"] + 540))
W.convert("RGB").save(H / "out" / "rig_check.jpg", quality=93)
