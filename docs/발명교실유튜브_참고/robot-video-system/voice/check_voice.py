# 끊기는 곳 재기: python check_voice.py <장면 음성 폴더> [장면…]   말끝 크기(작을수록 부드럽게 끝남)와 대사 안 0.25초 넘는 빈틈
import sys, json, glob, wave, pathlib, numpy as np
D = pathlib.Path(sys.argv[1]); cut = hole = n = 0
for f in sorted(D.glob("장면*.json")):
    if sys.argv[2:] and str(int(f.stem[2:])) not in sys.argv[2:]: continue
    w = wave.open(str(f.with_suffix(".wav"))); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768; h = sr // 100
    for r in json.loads(f.read_text(encoding="utf-8")):
        s = x[int(r["start"] * sr):int(r["end"] * sr)]; e = np.array([np.sqrt((s[k:k + h] ** 2).mean()) for k in range(0, len(s) - h, h)]); e /= e.max(); n += 1
        on = np.flatnonzero(e > .03); g = max(np.diff(on), default=0) / 100; cut += e[-2:].max() > .1; hole += g > .25
        if e[-2:].max() > .1 or g > .25: print(f.stem, r["who"], r["text"][:24], f"말끝 {e[-2:].max():.2f} 빈틈 {g:.2f}")
print(f"{n}줄 가운데 말끝 잘림 {cut} · 긴 빈틈 {hole}")
