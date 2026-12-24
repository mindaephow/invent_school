# 캐릭터 목소리 만들기: python make_voice.py 씽씽이 "안녕! 나는 씽씽이야." out.wav
# 목소리 = voices.json 의 기본 목소리(M1~M5, F1~F5) 섞는 비율 + 높낮이(pitch) + 빠르기(speed)
import sys, json, wave, pathlib
import numpy as np
from supertonic import TTS
from supertonic.core import Style

OUT = pathlib.Path(__file__).resolve().parents[4] / 'public' / 'youtube' / 'voices'  # voices.json 과 견본이 있는 곳

def make(tts, cfg, text, lang="ko"):
    styles = [(tts.get_voice_style(n), w) for n, w in cfg["mix"].items()]
    total = sum(w for _, w in styles)
    style = Style(sum(s.ttl * w for s, w in styles) / total, sum(s.dp * w for s, w in styles) / total)
    p = cfg["pitch"]
    wav, _ = tts.synthesize(text, style, speed=cfg["speed"] / p, lang=lang)
    wav = wav.squeeze()
    # 빠르게 읽어 음을 올린다(길이는 위의 speed 로 미리 맞춤)
    return np.interp(np.arange(0, len(wav), p), np.arange(len(wav)), wav)

def save(path, data, rate):
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(rate)
        f.writeframes((np.clip(data, -1, 1) * 32767).astype("<i2").tobytes())

if __name__ == "__main__":
    voices = json.loads((OUT / "voices.json").read_text(encoding="utf-8"))
    tts = TTS(auto_download=True)
    out = make(tts, voices[sys.argv[1]], sys.argv[2])
    assert len(out) > tts.sample_rate * 0.5 and np.abs(out).max() > 0.01
    save(sys.argv[3], out, tts.sample_rate)
    print(sys.argv[3], round(len(out) / tts.sample_rate, 2), "s")
