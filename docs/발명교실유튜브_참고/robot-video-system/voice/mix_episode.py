# 장면 음성 + 동작 시간 + 효과음 → 본편 소리: python mix_episode.py <음성대본.md> <장면 음성 폴더> [동작 배율=0.6]
# 전체 길이는 맞추지 않는다. 말 없는 동작은 짧게 두고 자연스럽게 이어지는 것이 기준(선생님 지시 2026-12-26). 앞뒤 주제가는 넣지 않는다.
# 해설: 동작 줄 바로 아래 "+ 해설: 글"(build_episode.py … 해설 로 먼저 만든다). 그 동작이 보이는 동안 말하고, 말이 길면 동작을 늘린다. 시간표에는 그 동작 줄의 "해설" 로 적는다(줄 번호가 밀리지 않게)
# 배경음악: 대본의 "♪ 이름" 줄부터 그 음악(♪ 없음 = 끔). 말할 때는 저절로 작아진다. 모두 여기서 직접 만든 소리라 저작권 걱정이 없다
# 동작 줄: ▶ 동작 {초 3, 소리 문@0+뿅@1, 크기 .8}  (@ = 동작 시작 뒤 몇 초). 초와 @ 에 배율을 곱한다. "고정 1" 이면 적은 초 그대로(글을 읽어야 하는 곳, 3·2·1).
import sys, re, json, wave, pathlib
import numpy as np
from make_voice import save, OUT
from build_episode import opts
from pitch import shift

SR = 44100
rng = np.random.default_rng(7)
T = lambda d: np.arange(int(SR * d)) / SR
def tone(d, f0, f1=None, k=4, harm=(1,)):
    t = T(d); ph = 2 * np.pi * np.cumsum(np.linspace(f0, f1 or f0, len(t))) / SR
    return sum(a * np.sin(ph * (i + 1)) for i, a in enumerate(harm)) * np.exp(-k * t / d) * np.minimum(1, t / .004)
def noise(d, lo, hi, k=4):
    X = np.fft.rfft(rng.normal(size=int(SR * d))); f = np.fft.rfftfreq(int(SR * d), 1 / SR); X[(f < lo) | (f > hi)] = 0
    w = np.fft.irfft(X, int(SR * d)); return w / np.abs(w).max() * np.exp(-k * T(d) / d) * np.minimum(1, T(d) / .003)
def seq(d, items):
    out = np.zeros(int(SR * d))
    for at, w in items:
        i = int(at * SR); w = w[:max(0, len(out) - i)]; out[i:i + len(w)] += w
    return out
bell = lambda f, d=.9: tone(d, f, k=5, harm=(1, .4, .2))
step = lambda v=1: v * (tone(.09, 170, 70) + .5 * noise(.09, 200, 1500, 7))
def steps(d, gap, n=1): return seq(d, [(at + rng.uniform(0, gap), step(rng.uniform(.5, 1))) for _ in range(n) for at in np.arange(0, d - .1, gap)])
swell = lambda d: np.sin(np.pi * T(d) / d)
def rd(p):
    w = wave.open(str(p)); r = w.getframerate(); assert w.getnchannels() == 1, p
    a = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768
    return a if r == SR else np.interp(np.arange(0, len(a), r / SR), np.arange(len(a)), a)
def chatter(d):   # 시끌시끌: 아이들 목소리 여러 개를 겹쳐 웅성거리게
    V = json.loads((OUT / "voices.json").read_text(encoding="utf-8")); out = np.zeros(int(SR * d))
    for n in ("찌릿이", "씽씽이", "줄줄이", "보드리", "콕콕이", "초롱이", "딱각이", "쭉이"):
        w = np.tile(rd(OUT / (V[n]["id"] + ".wav")), 12); out += np.roll(w, -int(rng.uniform(0, 3) * SR))[:len(out)]
    return out * swell(d) ** .3
def laugh(d, up):   # 4번 장면의 웃음을 높이만 바꿔 겹친다
    j = [x for x in json.loads((SRC / "장면04.json").read_text(encoding="utf-8")) if "하하하" in x["text"]][0]
    w = rd(SRC / "장면04.wav")[int(j["start"] * SR):int(j["end"] * SR)]
    return seq(d, [(i * .28, shift(w, SR, up * r)) for i, r in enumerate((1, 1.12, .92, 1.2, 1.05))])
SFX = {
    "째깍": lambda d: seq(d, [(i * .5, .8 * tone(.03, 1900 if i % 2 else 1500)) for i in range(int(d / .5))]),
    "두둥": lambda d: seq(1.4, [(0, tone(.5, 95, 60, harm=(1, .5))), (.28, 1.2 * tone(1.1, 80, 48, harm=(1, .5)))]),
    "되감기": lambda d: noise(1, 600, 5000, 0) * swell(1) * (.6 + .4 * np.sin(2 * np.pi * np.cumsum(np.linspace(8, 40, SR)) / SR)),
    "문": lambda d: .7 * noise(.6, 150, 1200, 1) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 28 * T(.6)))),
    "내려옴": lambda d: seq(1, [(0, .6 * tone(.8, 1100, 330, 1)), (.8, tone(.15, 300, 180))]), "쿵": lambda d: tone(.5, 130, 45, harm=(1, .5)),
    "뿅": lambda d: tone(.18, 420, 1250, 2.5),
    "슝": lambda d: noise(.7, 400, 6000, 0) * swell(.7) ** 2,
    "발소리": lambda d: steps(d, .34, 3), "우다다": lambda d: steps(d, .16, 5), "우르르": lambda d: steps(d, .2, 9) * .8 + .3 * seq(d, [(0, noise(d, 40, 200, 1))]),
    "종이": lambda d: seq(.7, [(0, .6 * noise(.25, 2000, 9000, 2)), (.3, .5 * noise(.3, 1500, 8000, 3))]),
    "벌떡": lambda d: tone(.5, 180, 700, 2) * (1 + .5 * np.sin(2 * np.pi * 22 * T(.5))) * .7,
    "번쩍": lambda d: seq(1.2, [(i * .06, .5 * bell(f)) for i, f in enumerate((1319, 1568, 2093, 2637))]),
    "착착": lambda d: seq(d, [(i * .3, .7 * noise(.08, 800, 4000) + .5 * tone(.08, 500, 800)) for i in range(int(d / .3))]),
    "착": lambda d: .8 * noise(.09, 800, 4000) + seq(.09, [(0, .6 * tone(.09, 500, 800))]),
    "톡톡": lambda d: seq(d, [(i * .36, .7 * tone(.09, 700 + 40 * i)) for i in range(int(d / .36))]),
    "씩": lambda d: .6 * tone(.9, 300, 760, 1), "빙글": lambda d: .5 * seq(d, [(0, np.sin(2 * np.pi * np.cumsum(620 + 260 * np.sin(2 * np.pi * 1.6 * T(d))) / SR) * swell(d) ** .4)]),
    "와르르": lambda d: seq(1.9, [(0, 1.3 * tone(.4, 110, 45))] + [(.15 + i * .1, rng.uniform(.4, 1) * (tone(.12, rng.uniform(120, 260), 80) + .8 * noise(.12, 200, 3000))) for i in range(14)]),
    "살금": lambda d: seq(d, [(i * .42, .6 * tone(.16, f, k=6, harm=(1, .5, .3))) for i, f in enumerate((262, 311, 262, 370, 311, 392)[:int(d / .42)])]),
    "휘잉": lambda d: noise(d, 250, 800, 0) * swell(d) * .5 * (.7 + .3 * np.sin(2 * np.pi * .8 * T(d))),
    "뚝": lambda d: seq(.6, [(0, .8 * tone(.45, 700, 70, .5, (1, .5, .3))), (.45, step())]), "툭": lambda d: step(),
    "문자치기": lambda d: seq(d, [(i * .14, .4 * tone(.03, 1200 + 150 * (i % 3))) for i in range(10)]),
    "띠링": lambda d: seq(1.2, [(0, .7 * bell(1319)), (.13, .8 * bell(1760))]), "얼음": lambda d: seq(1, [(0, .6 * bell(2093, 1)), (.05, .5 * bell(2217, .9))]),
    "달그락": lambda d: seq(d, [(at, rng.uniform(.3, .7) * (tone(.05, rng.uniform(900, 2200)) + .4 * noise(.05, 1500, 6000))) for at in np.arange(0, d - .1, .17)]),
    "전화": lambda d: seq(1.6, [(at, .5 * tone(.45, 480, k=.6) * (1 + .8 * np.sin(2 * np.pi * 22 * T(.45)))) for at in (0, .65)]),
    "딩동댕동": lambda d: seq(3.4, [(i * .62, .8 * bell(f, 1.5)) for i, f in enumerate((659, 523, 587, 392))]),
    "새소리": lambda d: seq(d, [(at + rng.uniform(0, .3), .35 * tone(.11, rng.uniform(2600, 3400), rng.uniform(3300, 4300), 1)) for at in np.arange(0, d - .4, .27)]),
    "삼이일": lambda d: seq(d, [(i * d / 3, .6 * tone(.3, 700 if i < 2 else 1050, k=2)) for i in range(3)]),
    "정답": lambda d: seq(1.5, [(i * .16, .7 * bell(f)) for i, f in enumerate((523, 659, 784, 1047))]),
    "시끌시끌": chatter, "킥킥": lambda d: laugh(d, 1.2), "웃음": lambda d: laugh(d, 1.0),
}
# 배경음악: (한 박 초, 화음들, 여덟 칸에 어느 음을 칠지, 음 길이, 높이 배수). 통통 튀는 실로폰 + 낮은 음 하나
N = {n: 261.63 * 2 ** (i / 12) for i, n in enumerate("C Db D Eb E F Gb G Ab A Bb B".split())}
CH = {"C": "C E G", "G": "D G B", "Am": "C E A", "F": "C F A", "Dm": "D F A", "Em": "E G B", "E7": "D E Ab", "A7": "Db E G"}
TUNE = {"신남": (.27, "C Am F G C Em F G", (0, 2, 1, 2, 0, 2, 1, None), .5, 2), "살금": (.33, "Am Dm E7 Am", (0, None, 1, None, 2, None, 1, None), .3, 1),
        "걱정": (.62, "Am F C G Am Em F E7", (0, 1, 2, 1, 0, 1, 2, 1), 2., 1), "급함": (.2, "Am Am F G", (0, 1, 2, 1, 0, 1, 2, 1), .3, 1),
        "평화": (.42, "F C Dm C F Em Dm G", (0, 1, 2, 3, 2, 1, 2, 1), 1.6, 2), "따뜻": (.4, "C F Am G C Em F G", (0, 1, 2, 3, 2, 1, 2, 1), 1.3, 1)}
def music(name, d):
    beat, chords, pat, long, up = TUNE[name]; out = np.zeros(int(SR * d) + SR * 4); g = np.random.default_rng(3); chords = chords.split()
    def hit(at, f, dur, v, harm): w = v * tone(dur, f, k=4, harm=harm); i = int(at * SR); w = w[:len(out) - i]; out[i:i + len(w)] += w
    for bar in range(int(d / beat / 8) + 1):
        for z, c in enumerate((chords[bar % len(chords)],)):
            fs = [N[x] for x in CH[c].split()]; fs += [fs[0] * 2]; t0 = bar * 8 * beat; root = N[c.rstrip("m7")] / 2
            for h in (0, 4): hit(t0 + h * beat, root, max(.6, beat * 3), .5, (1, .35, .1))
            for i, q in enumerate(pat):
                if q is not None: hit(t0 + i * beat + g.uniform(0, .008), fs[q] * up, long, g.uniform(.24, .34), (1, .12, .25, .05))
    out = out[:int(SR * d)]; n = min(len(out) // 2, int(SR * .7)); out[:n] *= np.linspace(0, 1, n); out[-n:] *= np.linspace(1, 0, n) ** 2
    return out * .035 / np.sqrt((out ** 2).mean())
LOUD = {"시끌시끌": .05, "킥킥": .04, "웃음": .1, "휘잉": .03, "새소리": .05, "째깍": .018}   # 이어지는 소리의 크기(rms). 짧은 소리는 가장 큰 곳을 .35 로 맞춘다

def effect(name, d):
    w = SFX[name](d); w = w * (LOUD[name] / np.sqrt((w ** 2).mean()) if name in LOUD else .35 / np.abs(w).max())
    n = min(len(w), int(SR * .03)); w = w.copy(); w[-n:] *= np.linspace(1, 0, n); return np.tanh(w)

if __name__ == "__main__":
    md, SRC = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); fit = float(sys.argv[3]) if len(sys.argv) > 3 else .6
    items, no = [], None   # (장면, 종류, 글, 옵션 또는 소리)
    tell = json.loads((SRC / "해설.json").read_text(encoding="utf-8")) if (SRC / "해설.json").exists() else []; TW = rd(SRC / "해설.wav") if tell else None; h = 0
    for l in md.read_text(encoding="utf-8").splitlines():
        if m := re.match(r"## (\d+)\.", l): no = int(m[1]); J = json.loads((SRC / f"장면{no:02d}.json").read_text(encoding="utf-8")); W = rd(SRC / f"장면{no:02d}.wav"); k = 0
        elif no is not None and l.startswith("▶"):
            m = re.match(r"▶ (.+?) \{([^}]*)\}$", l); assert m, l; items.append((no, "동작", m[1], opts(m[2])))
        elif no is not None and l.startswith("♪ "): items.append((no, "음악", l[2:].strip(), None))
        elif tell and (m := re.match(r"\+ 해설: (.+?)(?: \{([^}]*)\})?$", l)):
            x = tell[h]; h += 1; assert x["text"] == m[1] and items[-1][1] == "동작", (l, "해설을 다시 만드세요"); items[-1][3]["_해설"] = (m[1], TW[int(x["start"] * SR):int(x["end"] * SR)], float(opts(m[2] or "").get("뒤", .3)))
        elif no is not None and l.startswith("- "):
            x = J[k]; assert re.sub(r" ?\[[^\]]*\]", "", l).startswith(f"- {x['who']}: {x['text']}"), (l, x)   # 대본과 음성이 어긋나면 멈춘다
            end = J[k + 1]["start"] if k + 1 < len(J) else len(W) / SR; items.append((no, x["who"], x["text"], (W[int(x["start"] * SR):int(end * SR)], x["end"] - x["start"]))); k += 1
    head = sum(float(o["초"]) if w == "동작" else len(o[0]) / SR for n, w, _, o in items if n == 0 and w != "음악")
    talk = sum(len(o[0]) / SR for n, w, _, o in items if n and w not in ("동작", "음악"))
    scale = lambda n, o: 1. if not n or "고정" in o else max(fit, .7 / float(o["초"]))   # 짧은 동작도 0.7초는 보인다
    def span(n, o): d = float(o["초"]) * scale(n, o); a = o.get("_해설"); return max(d, a[2] + len(a[1]) / SR + .3) if a else d   # 해설이 다 끝나고 다음 말로
    act = sum(span(n, o) for n, w, _, o in items if n and w == "동작"); total = head + talk + act
    (voice, fx, bgm, story), tl, t, song = np.zeros((4, int(total * SR) + SR)), [], 0., None
    def play(to):   # 앞에서 켠 음악을 여기까지 깐다
        if song and song[0] != "없음": put(bgm, song[1], music(song[0], to - song[1]))
    def put(buf, at, w): i = int(at * SR); w = w[:len(buf) - i]; buf[i:i + len(w)] += w
    for no, who, text, o in items:
        if who == "음악": play(t); song = (text, t); continue
        if who == "동작":
            d = span(no, o); z = 1. if "고정" in o else d / float(o["초"]); a = o.pop("_해설", None)
            for s in filter(None, o.get("소리", "").split("+")):
                name, _, at = s.partition("@"); at = float(at or 0) * z; put(fx, t + at, float(o.get("크기", 1)) * effect(name, max(.8, d - at)))
            tl.append({"장면": no, "누가": "동작", "글": text, "시작": round(t, 2), "끝": round(t + d, 2)})
            if a: put(story, t + a[2], a[1]); tl[-1]["해설"] = {"글": a[0], "시작": round(t + a[2], 2), "끝": round(t + a[2] + len(a[1]) / SR, 2)}
            t += d
        else:
            w = o[0]; on = np.abs(w) > .01; g = np.sqrt((w[on] ** 2).mean()) / .125; w = w * g ** -.35   # 줄마다 따로 만든 말의 크기 차이를 줄인다(외침은 조금 크게 남는다)
            put(voice, t, w); tl.append({"장면": no, "누가": who, "글": text, "시작": round(t, 2), "끝": round(t + o[1], 2)}); t += len(o[0]) / SR
    play(t); assert abs(t - total) < .05, t
    speech = np.convolve(np.abs(voice + story)[::441], np.ones(35) / 35, "same") > .004; speech = np.convolve(speech.astype(float), np.hanning(45) / np.hanning(45).sum(), "same"); duck = np.interp(np.arange(len(voice)), np.arange(len(speech)) * 441, speech); bgm *= 1 - .55 * duck   # 말할 때 음악을 낮춘다
    fx *= 1 - .45 * np.interp(np.arange(len(voice)), np.arange(len(speech)) * 441, np.convolve(np.abs(story)[::441], np.ones(45) / 45, "same") > .004)
    n = int(total * SR); air = np.convolve(np.random.default_rng(1).normal(0, 1, n + 400), np.hanning(400) / np.hanning(400).sum(), "valid")[:n]; fx[:n] += .0022 * air / air.std()   # 아주 작은 교실 공기 소리: 말 사이가 완전한 무음이면 소리가 켜졌다 꺼지는 것처럼 들린다
    mix = np.tanh(voice + story + fx + bgm)[:n]
    for name, w in (("전체", mix), ("말만", voice[:n]), ("효과음만", fx[:n]), ("해설만", story[:n]), ("음악만", bgm[:n])): save(SRC / f"{name}.wav", w, SR)   # 언어판은 말만 바꾼다
    (SRC / "시간표.json").write_text(json.dumps(tl, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"전체 {len(mix) / SR:.1f}초 | 말과 쉼 {talk:.1f} | 동작 {act:.1f} (×{fit:.2f}) | 제목 {head:.1f}")
