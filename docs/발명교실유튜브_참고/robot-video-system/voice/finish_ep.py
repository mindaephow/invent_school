# 장면 영상을 통으로 붙이고 소리·한글 자막을 얹는다: python finish_ep.py <장면 영상 폴더> <시간표 json> <소리 wav> "<위 제목>" "<큰 제목>" <나올 폴더> [앞 주제가 mp4] [뒤 주제가 mp4]
#   → 그림만.mp4(글자·소리 없음, 모든 언어판이 같이 씀) · 한글자막.srt(유튜브 자막용) · 완성_한글.mp4 · 완성_한글.mp3(통 음성, 주제가 포함)
# 먼저 remotion/render_text.mjs 로 <나올 폴더>/글자 를 만든다. 대사는 화면 대본과 같은 말풍선으로, 소리 글자·설명·팻말·배경 글자(시간표·급식표)도 함께 얹는다(아래 자막으로 바꾸지 않는다, 선생님 지적 2026-12-26)
# 맨 뒤에 --still 을 붙이면 합치지 않고 글자마다 한 장씩 확인 그림(글자확인-N.jpg)만 만든다
import sys, json, re, pathlib, subprocess, shutil, bisect
import numpy as np
from PIL import Image, ImageDraw, ImageFont
STILL = next((a for a in sys.argv if a.startswith("--still")), ""); sys.argv = [a for a in sys.argv if not a.startswith("--still")]  # --still=3,7 이면 그 번호만
vid, tab, wav, small, big, out = sys.argv[1:7]; themes = [str(pathlib.Path(q).resolve()) for q in sys.argv[7:9]]; assert len(themes) in (0, 2); vid, out = pathlib.Path(vid), pathlib.Path(out).resolve(); FPS = 30
sec = lambda f: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)]))
head = sec(themes[0]) if themes else 0
T = json.loads(pathlib.Path(tab).read_text(encoding="utf-8")); end = T[-1]["끝"]
files = [vid / f"{n:02d}.mp4" for n in sorted({r["장면"] for r in T})]; assert all(f.exists() for f in files), "빠진 장면이 있어요"
COL = {"푸우쌤": "#ffc04a", "찌릿이": "#7be06a", "씽씽이": "#7cc4ff", "줄줄이": "#e6e6e6", "보드리": "#7ddba0", "데굴이": "#d0d0d0", "방과후 담당": "#ffdf5a"}
EV = []  # [시작, 끝, 종류, 말한 사람, 글]
for i, r in enumerate(T):
    if r["장면"] == 0: continue
    if (h := r.get("해설")): EV.append([h["시작"], h["끝"], "해설", "", h["글"]])   # 해설은 화면에 쓰지 않고 자막 파일에만 넣는다
    nxt = T[i + 1]["시작"] if i + 1 < len(T) else end
    if r["누가"] == "동작":
        if (m := re.search(r"글자가 뜬다\. 「(.+?)」", r["글"])): EV.append([r["시작"], nxt, "큰", "", m[1]])
        if (m := re.search(r"(\S+ 답장) 「(.+?)」", r["글"])): EV.append([r["시작"] + 0.7, r["끝"], "말", m[1], m[2]])
        if "3, 2, 1" in r["글"]:
            step = (r["끝"] - r["시작"]) / 3; EV += [[r["시작"] + k * step, r["시작"] + (k + 1) * step, "튐", "", str(3 - k)] for k in range(3)]
    elif (t := re.sub(r"<[^>]+>|\s*\([^)]*\)", "", r["글"]).strip()): EV.append([r["시작"], min(r["끝"] + 0.35, nxt), "말", r["누가"], t])
first = next(r for r in T if r["장면"] == 1)["시작"]; words = [r for r in T if r["장면"] == 0 and r["누가"] != "동작"]
EV += [[0.15, first, "위제목", "", small], [words[1]["시작"] - 0.1, first, "제목", "", big]]; 
def split(e):  # 긴 대사는 문장 사이에서 나눠 글자 수만큼 시간을 준다(한 번에 두 줄까지)
    a, b, kind, who, text = e; parts = [""]
    for q in re.findall(r"[^.!?…~]+[.!?…~]*\s*|[.…]+", text): parts[-1:] = [parts[-1] + q] if len(parts[-1] + q) <= 40 or not parts[-1].strip() else [parts[-1], q]
    if kind != "말" or len(parts) == 1: return [e]
    assert "".join(parts) == text; n = 0; res = []
    for q in parts: res.append([a + (b - a) * n / len(text), a + (b - a) * (n + len(q)) / len(text), kind, who, q.strip()]); n += len(q)
    return res
EV = sorted(x for e in EV for x in split(e))
ts = lambda s: f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d},{int(s * 1000 % 1000):03d}"
(out / "한글자막.srt").write_text("".join(f"{n}\n{ts(a + head)} --> {ts(b + head)}\n{w + ': ' if w else ''}{t}\n\n" for n, (a, b, _, w, t) in enumerate(EV, 1)), encoding="utf-8")

font = lambda s: ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", max(1, round(s)))
L = json.loads((out / "글자/글자.json").read_text(encoding="utf-8")); IT, SH = L["items"], L["shots"]; sheets = {}
def pic(i, seen={}):  # 말풍선 하나(투명 그림)와 놓을 자리
    if i not in seen:
        k = i // 5; sheets.setdefault(k, Image.open(out / f"글자/sheet-{k:02d}.png").convert("RGBA")); im = sheets[k].crop((0, i % 5 * 1080, 1920, i % 5 * 1080 + 1080)); b = im.getchannel("A").getbbox(); seen[i] = (im.crop(b), b)
    return seen[i]
def ease_in(i, t):  # 0.17초 동안 살짝 커지며 나타나고 0.1초 동안 사라진다 → (크기, 진하기)
    e = IT[i]; u, v = t - e["a"], e["b"] - t; k = min(1, (u + 1 / FPS) / 0.17); w = 1 - (1 - k) ** 2
    return round((1.3 - .3 * w) if e["kind"] == "sfx" else 0.86 + .14 * w, 2), round(min(1, k * 1.5, (v + 1 / FPS) / 0.1), 1)
# 배경 글자: 배경과 함께 확대·흔들리고, 앞에 선 친구에게는 가려진다(글자 자리가 원래 바탕 색일 때만 그린다)
BG = pathlib.Path(__file__).resolve().parents[4] / "public/youtube/bg"; WORDS = json.loads((BG / "text.json").read_text(encoding="utf-8")); AT = [q["at"] for q in SH]; H = 640
def plate(url, z, seen={}):
    if (url, z) not in seen:
        q = z * 1.04; res = []
        for white in (False, True):
            ws = [w for w in WORDS.get(url, []) if (w[3] == "rgb(255, 255, 255)") == white]
            if ws:
                im = Image.new("L", (round(1920 * q), round(1080 * q))); d = ImageDraw.Draw(im)
                for x, y, size, _, text in ws: d.text((x * q, y * q), text, font=ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", size * q), fill=255, anchor="mm")
                res.append((white, im, q, Image.open(BG / url.split("/bg/")[1]).convert("L").getpixel(ws[0][:2])))  # 글자가 놓인 바탕의 밝기
        seen[url, z] = res
    return seen[url, z]
def cover(q, t):
    url, z, X, Y = q["bg"]; z0, z1 = q["zoom"]; g = z0 + (z1 - z0) * min(1, max(0, (t - q["z0"]) / (q["z1"] - q["z0"]))); u = t - q["at"]
    k = 14 * (1 - u / q["shake"]) if q["shake"] and u < q["shake"] else 0; sx, sy = k * np.sin(u * 70), k * np.cos(u * 53)
    for white, im, r, base in plate(url, z):
        c = r / z / g; ox = r * ((960 - 960) / z + X) - c * (960 + sx); oy = r * ((216 - 540) / z + Y) - c * (216 + sy)
        yield (white, base), np.asarray(im.transform((1920, H), Image.AFFINE, (c, 0, ox + c / 2 - .5, 0, c, oy + c / 2 - .5), Image.BICUBIC), dtype=np.float32) / 255
def words(yuv, t):  # yuv420p 한 장(1620x1920)에 배경 글자를 바로 그린다
    i = max(0, bisect.bisect_right(AT, t + 1e-6) - 1); k = min(1, (t - AT[i]) / .27) if i else 1; lay = {}
    for j, w in ((i, k), (i - 1, 1 - k)):
        if w > 0:
            for kind, a in cover(SH[j], t): lay[kind] = lay.get(kind, 0) + a * w
    for (white, base), a in lay.items():
        Y = yuv[:H].astype(np.float32); m = np.clip(1.6 - abs(Y - (base if TOP == 255 else 16 + base * .859)) / 25, 0, 1) if white else np.clip((Y - 150) / (TOP * .94 - 150), 0, 1); a = a * m; yuv[:H] = np.clip(Y + (((TOP if white else INKY) - Y) * a), 0, 255)
        if white: c = yuv[1080:].reshape(2, 540, 960); h = a[::2, ::2]; c[:, :H // 2] = np.clip(c[:, :H // 2] + (128. - c[:, :H // 2]) * h, 0, 255)
    return yuv
pop = lambda u: 0.2 + 0.92 * u / 0.22 if u < 0.22 else max(1, 1.12 - (u - 0.22))
def look(e, t):  # 움직이는 글자의 이 순간 모습(같은 값이면 같은 그림을 다시 쓴다)
    u = t - e[0]; return round(min(1, u / 0.75), 2) if e[2] == "위제목" else round(pop(u), 2) if e[2] == "제목" else round(max(1, 1.6 - 2.4 * u), 2) if e[2] == "튐" else 1
def draw(key):
    im = Image.new("RGBA", (1920, 1080)); d = ImageDraw.Draw(im)
    for what, i, k in key:
        if what == "글자":
            p, b = pic(i); size, alpha = k
            if size != 1: n = [max(1, round(v * size)) for v in p.size]; b = [round((b[0] + b[2] - n[0]) / 2), round((b[1] + b[3] - n[1]) / 2)]; p = p.resize(n, Image.LANCZOS)
            if alpha < 1: p = p.copy(); p.putalpha(p.getchannel("A").point(lambda v: round(v * alpha)))
            im.alpha_composite(p, (max(0, b[0]), max(0, b[1])), (max(0, -b[0]), max(0, -b[1]))); continue
        _, _, kind, _, text = EV[i]
        size, y, col, w = {"위제목": (105, -120 + 270 * k, "#ffffff", 14), "제목": (300 * k, 365, "#ffc928", 26 * k), "튐": (230 * k, 470, "#ffc928", 16)}[kind]
        d.text((960, y), text, font=font(size), fill=col, anchor="mm", stroke_width=round(w), stroke_fill="#22335c")
    return im
keyat = lambda t: tuple(("큰글자", i, look(e, t)) for i, e in enumerate(EV) if e[2] in ("위제목", "제목", "튐") and e[0] <= t < e[1]) + tuple(("글자", i, ease_in(i, t)) for i, e in enumerate(IT) if e["a"] <= t < e["b"])
fmt = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=pix_fmt", "-of", "csv=p=0", str(files[0])], text=True).strip().strip(","); TOP, INKY = (255, 43) if "j" in fmt else (235, 53)
if STILL:  # 글자마다 한가운데 순간을 뽑아 한눈에 본다
    times = [(e["a"] + e["b"]) / 2 for e in IT]; cells = []
    for i, t in enumerate(times):
        if "=" in STILL and str(i) not in STILL[8:].split(","): continue
        no = max(r["장면"] for r in T if r["시작"] <= t); z = 0 if no == 0 else next(r for r in T if r["장면"] == no)["시작"]
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", f"{max(0, t - round(z * FPS) / FPS):.3f}", "-i", str(vid / f"{no:02d}.mp4"), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", fmt, "-"])
        yuv = words(np.frombuffer(raw, np.uint8).reshape(1620, 1920).copy(), t); y, c = yuv[:1080].astype(np.float32), yuv[1080:].reshape(2, 540, 960).repeat(2, 1).repeat(2, 2).astype(np.float32) - 128
        if TOP == 235: y = (y - 16) * 1.164; c = c * 1.138
        im = Image.fromarray(np.clip(np.stack([y + 1.402 * c[1], y - .344 * c[0] - .714 * c[1], y + 1.772 * c[0]], -1), 0, 255).astype(np.uint8)).convert("RGBA"); im.alpha_composite(draw(keyat(t))); im = im.convert("RGB").resize((480, 270)); ImageDraw.Draw(im).text((4, 250), f"{i} {t:.1f}", fill="red", font=font(14)); cells.append(im)
    for k in range(0, len(cells), 30):
        big = Image.new("RGB", (480 * 5, 270 * 6)); [big.paste(c, (n % 5 * 480, n // 5 * 270)) for n, c in enumerate(cells[k:k + 30])]; big.save(out / f"글자확인-{k // 30}.jpg", quality=88)
    print("확인 그림", len(cells), "장"); sys.exit()
tmp = out / "글자/장"; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(); seen, runs = {}, []
for f in range(round(end * FPS)):
    key = keyat(f / FPS)
    if key not in seen: seen[key] = f"{len(seen):04d}.png"; draw(key).save(tmp / seen[key], compress_level=1)
    if runs and runs[-1][0] == seen[key]: runs[-1][1] += 1
    else: runs.append([seen[key], 1])
(tmp / "목록.txt").write_text("".join(f"file '{n}'\nduration {c / FPS:.6f}\n" for n, c in runs) + f"file '{runs[-1][0]}'\n", encoding="utf-8")
(out / "목록.txt").write_text("".join(f"file '{f.resolve().as_posix()}'\n" for f in files), encoding="utf-8")
run = lambda *a: subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True, cwd=out)
run("-f", "concat", "-safe", "0", "-i", "목록.txt", "-c", "copy", "그림만.mp4"); (out / "목록.txt").unlink()
A = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"
body = f"[1:v]fps={FPS},format=rgba[t];[0:v][t]overlay=eof_action=pass,fps={FPS},format=yuv420p,setsar=1[bv];[2:a]volume=4.5dB,alimiter=limit=0.89:level=false,{A}[ba]"
files = ["-f", "rawvideo", "-pix_fmt", fmt, "-s", "1920x1080", "-r", str(FPS), "-i", "pipe:0", "-f", "concat", "-i", "글자/장/목록.txt", "-i", str(pathlib.Path(wav).resolve())]
if themes:   # 주제가와 만나는 곳은 짧게 어두워졌다 밝아지며 넘어간다
    f, z = .4, sec(out / "그림만.mp4")
    def ease(n, name, d, a, b): return f";[{n}]{'fps=' + str(FPS) + ',format=yuv420p,setsar=1,' if ':' in n else ''}" + ",".join(([f"fade=in:st=0:d={f}"] if a else []) + ([f"fade=out:st={d - f:.3f}:d={f}"] if b else [])) + f"[{name}]"
    def soft(n, name, d, a, b, v): return f";[{n}]volume={v}dB,{A}," + ",".join(([f"afade=in:st=0:d={f}"] if a else []) + ([f"afade=out:st={d - f:.3f}:d={f}"] if b else [])) + f"[{name}]"
    body += ease("3:v", "hv", head, 0, 1) + ease("bv", "mv", z, 1, 1) + ease("4:v", "ev", sec(themes[1]), 1, 1) + soft("3:a", "ha", head, 0, 1, -2.5) + soft("ba", "ma", z, 0, 1, 0) + soft("4:a", "ea", sec(themes[1]), 1, 1, -2.5) + ";[hv][ha][mv][ma][ev][ea]concat=n=3:v=1:a=1[v][a]"
    files += ["-i", themes[0], "-i", themes[1]]
else: body += ";[bv]null[v];[ba]anull[a]"
put = subprocess.Popen(["ffmpeg", "-y", "-v", "error", *files, "-filter_complex", body, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "fast", "-crf", "24", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "완성_한글.mp4"], cwd=out, stdin=subprocess.PIPE)
get = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "그림만.mp4", "-f", "rawvideo", "-pix_fmt", fmt, "-"], cwd=out, stdout=subprocess.PIPE); n = 0
while len(raw := get.stdout.read(1920 * 1620)) == 1920 * 1620: put.stdin.write(words(np.frombuffer(raw, np.uint8).reshape(1620, 1920).copy(), n / FPS).tobytes()); n += 1
put.stdin.close(); assert put.wait() == 0 and get.wait() == 0, "합치기 실패"; shutil.rmtree(tmp)
run("-i", "완성_한글.mp4", "-vn", "-b:a", "128k", "완성_한글.mp3")
a, b, c = sec(out / "그림만.mp4"), sec(wav), sec(out / "완성_한글.mp4") - sum(map(sec, themes))
print(f"그림 {a:.2f}초 · 소리 {b:.2f}초 · 완성 {sec(out / '완성_한글.mp4'):.2f}초(주제가 빼면 {c:.2f}) · {(out / '완성_한글.mp4').stat().st_size / 1e6:.0f}MB · 글자 그림 {len(seen)}장"); assert max(a, b, c) - min(a, b, c) < 0.3, "길이가 달라요"
