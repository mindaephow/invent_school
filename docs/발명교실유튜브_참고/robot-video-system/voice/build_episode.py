# 음성 대본 → 장면별 음성: python build_episode.py <음성대본.md> <저장할 폴더> [장면 번호…]
# 장면 번호 대신 "해설" 이라고 쓰면 "+ 해설: 글" 줄만 만든다(해설.wav, 해설.json)
# 줄 모양: - 이름: 대사 {빠르기 1.2, 높이 1.1, 크기 .8, 쉼 .5, 목소리 다른이름, 같이 A+B, 차례 A+B, 날카롭게 .9, 읽기 소리나는대로} ★
import sys, re, json, pathlib
import numpy as np
from supertonic import TTS
from make_voice import make, save, OUT
from pitch import shift, height

NARRATOR = {"mix": {"F3": .7, "F5": .3}, "pitch": 1., "speed": .86, "hz": 190}   # 해설: 부드럽고 포근한 엄마가 동화책을 읽어 주는 느낌(선생님 지시 2026-12-26). 푸우쌤은 장면 안 인물이라 해설을 맡지 않는다
PACE, GAP = 1.12, .22   # 전체 말 빠르기, 줄 사이 기본 쉼(초)

opts = lambda s: dict(x.strip().split(" ", 1) for x in s.split(",") if x.strip())

def parse(path):
    scenes, cur = [], None
    for l in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        if m := re.match(r"## (\d+)\. (.+)", l): cur = []; scenes.append((int(m[1]), m[2], cur))
        elif cur is not None and (m := re.match(r"- ([^:]+): (.+?)(?: \{([^}]*)\})?( ★)?$", l)):
            cur.append((m[1], m[2], opts(m[3] or "")))
        elif cur is not None: assert not l.startswith("- "), l
    return scenes

def edge(w, sr):   # 앞뒤 빈 곳만 덜어 낸다. 작아지며 사라지는 말끝을 남기고 부드럽게 끝낸다(자르면 말이 뚝 끊긴다, 선생님 지적 2026-12-26)
    on = np.flatnonzero(np.convolve(np.abs(w), np.ones(int(sr * .01)) / int(sr * .01), "same") > .0015)
    w = np.pad(w, (int(sr * .02), int(sr * .12)))[on[0]:on[-1] + int(sr * .14)].copy(); a, b = int(sr * .008), int(sr * .09)
    w[:a] *= np.linspace(0, 1, a); w[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return w

def tighten(w, sr, most=.2):   # 한 대사 안의 빈틈을 most 초까지만 남긴다(빈틈 한가운데를 덜어 내고 20ms 겹쳐 잇는다)
    h = int(sr * .01); e = np.array([np.sqrt((w[k:k + h] ** 2).mean()) for k in range(0, len(w) - h, h)]); quiet = e < e.max() * .03
    out, k, x = w, len(quiet) - 1, int(sr * .02)
    while k >= 0:
        j = k
        while j >= 0 and quiet[j]: j -= 1
        if j >= 0 and k < len(quiet) - 1 and (k - j) * h > most * sr:
            mid, cut = (j + 1 + k) * h // 2, int((k - j) * h - most * sr) // 2; l, r = out[:mid - cut].copy(), out[mid + cut:].copy(); f = np.linspace(0, 1, x)
            out = np.concatenate([l[:-x], l[-x:] * (1 - f) + r[:x] * f, r[x:]])
        k = min(j, k) - 1
    return out

def level(w, gain):   # 줄마다 크기를 고르게 맞춘 뒤 크기 값을 곱한다
    on = np.abs(w) > .01
    return np.tanh(w * .11 / np.sqrt((w[np.flatnonzero(on)[0]:np.flatnonzero(on)[-1] + 1] ** 2).mean()) * gain)

def speak(tts, voices, who, text, o):
    if "[" in text:   # 한 줄 안에서 감정이 바뀔 때: 조각 뒤 [ ] 가 그 조각을 읽는 방법
        out = []
        for t, q in re.findall(r"([^\[]+)\[([^\]]*)\]", text):
            q = opts(q); out += [speak(tts, voices, who, t.strip(), {**o, **q}), np.zeros(int(tts.sample_rate * float(q.get("쉼", .12))))]
        return np.concatenate(out[:-1])
    v, sr = voices[who.replace(" ", "")], tts.sample_rate
    if "읽기" in o: text = o["읽기"] * 2   # 외치는 말은 길게 끈다
    say, sharp = o.get("읽기", text), float(o.get("날카롭게", 0))
    need = max(.28, sum(c.isalnum() for c in re.sub(r"<\w+>", "", text)) / 8.5)   # 이보다 짧으면 알아듣기 어렵다(1초 8.5자)
    takes = []
    for _ in range(4):   # 음색이 흔들리지 않게 늘 같은 설정으로 읽히고, 높이·길이는 shift 로만 바꾼다
        w = make(tts, {**v, "speed": max(.72 * v["pitch"], .75 if "읽기" in o else v["speed"] * PACE)}, say); on = np.flatnonzero(np.abs(w) > .01)
        if len(on) < sr * (.25 if "읽기" in o else .1): continue
        w = tighten(edge(w, sr), sr); f = height(w, sr); r = v["hz"] / f if "hz" in v and f else 1.
        takes.append(((-(f or 0) if "읽기" in o else abs(np.log2(r)) + 2 * max(0, .7 * need - len(w) / sr)), w, r))
        if "읽기" not in o and takes[-1][0] < .25: break
    assert takes, (who, text, "너무 짧게만 읽혀요")
    _, w, r = min(takes, key=lambda z: z[0])
    w = shift(np.pad(w, (0, int(sr * .05))), sr, min(1.7, max(.6, r * float(o.get("높이", 1)))), max(1 / float(o.get("빠르기", 1)), need / (len(w) / sr)))
    X = np.fft.rfft(w); fq = np.fft.rfftfreq(len(w), 1 / sr)
    if "hz" in v: X *= 1 + .6 * np.exp(-(np.log2(np.maximum(fq, 1) / 260) / .8) ** 2)   # 높인 만큼 빠진 몸통(낮은 울림)을 채워 목소리가 뜨지 않게
    w = np.fft.irfft(X * (1 + sharp * np.clip((fq - 1500) / 2500, 0, 1)), len(w))
    return level(edge(w, sr), float(o.get("크기", 1)))

def line(tts, voices, who, text, o):
    if "차례" in o: names = o["차례"].split("+"); parts = list(zip(names, text.split(" "), strict=True)); step = .2
    elif "같이" in o: names = o["같이"].split("+"); parts = [(n, text) for n in names]; step = .05
    else: return speak(tts, voices, o.get("목소리", who), text, o)
    ws = [speak(tts, voices, n, t, o) for n, t in parts]; at = [int(i * step * tts.sample_rate) for i in range(len(ws))]
    out = np.zeros(max(a + len(w) for a, w in zip(at, ws)))
    for a, w in zip(at, ws): out[a:a + len(w)] += w
    return np.tanh(out * .8)

if __name__ == "__main__":
    _t = np.r_[np.sin(np.arange(4800) * .1), np.zeros(24000), np.sin(np.arange(4800) * .1)]; assert abs(len(tighten(_t, 48000)) / 48000 - .4) < .05   # 0.5초 빈틈 → 0.2초
    dst = pathlib.Path(sys.argv[2]); dst.mkdir(parents=True, exist_ok=True)
    voices = json.loads((OUT / "voices.json").read_text(encoding="utf-8")); tts = TTS(auto_download=True); sr = tts.sample_rate
    if not sys.argv[3:] or "해설" in sys.argv[3:]:
        parts, rows, t = [], [], 0.
        for l in pathlib.Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
            if m := re.match(r"\+ 해설: (.+?)(?: \{([^}]*)\})?$", l):
                w = speak(tts, {"해설": NARRATOR}, "해설", m[1], {"크기": ".95", **opts(m[2] or "")}); rows.append({"text": m[1], "start": t, "end": t + len(w) / sr}); parts.append(w); t += len(w) / sr
        if rows: save(dst / "해설.wav", np.concatenate(parts), sr); (dst / "해설.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8"); print("해설", len(rows), "줄", round(t, 1), "초", flush=True)
    for no, title, lines in parse(sys.argv[1]):
        if sys.argv[3:] and str(no) not in sys.argv[3:]: continue
        parts, times, t = [], [], 0.
        for who, text, o in lines:
            w = line(tts, voices, who, text, o); assert .1 < len(w) / sr < 25, (who, text, len(w) / sr)
            times.append({"who": who, "text": re.sub(r" ?\[[^\]]*\]", "", text), "start": round(t, 2), "end": round(t + len(w) / sr, 2)})
            parts += [w, np.zeros(int(sr * float(o.get("쉼", GAP))))]; t += (len(parts[-2]) + len(parts[-1])) / sr
        save(dst / f"장면{no:02d}.wav", np.concatenate(parts), sr)
        (dst / f"장면{no:02d}.json").write_text(json.dumps(times, ensure_ascii=False, indent=1), encoding="utf-8")
        print(no, title, round(t, 1), "초", len(lines), "줄", flush=True)
