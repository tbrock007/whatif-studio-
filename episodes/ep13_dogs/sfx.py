import numpy as np, soundfile as sf, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TM = json.load(open(os.path.join(HERE, "timing.json"))); DUR = TM[-1]["end"] + 0.35
rng = np.random.default_rng(3)
out = np.zeros(int(DUR * SR))


def at(t, sig, gain=1.0):
    i = int(t * SR)
    n = min(len(sig), len(out) - i)
    if n > 0:
        out[i:i + n] += sig[:n] * gain


def env(n, a=0.005, d=0.1):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def lowpass(x, cut):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[f > cut] *= np.exp(-(f[f > cut] - cut) / (cut * 0.3))
    return np.fft.irfft(X, len(x))


def bandpass(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def thump(freq=85, d=0.09):
    n = int(0.3 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t * (1 + 0.6 * np.exp(-t * 40))) * env(n, 0.002, d)
    s += lowpass(rng.normal(0, 1, n), 1500) * env(n, 0.001, 0.015) * 0.5
    return s


def whoosh(dur=0.35, lo=500, hi=4000):
    n = int(dur * SR)
    x = bandpass(rng.normal(0, 1, n), lo, hi)
    e = np.sin(np.pi * np.arange(n) / n) ** 2
    return x / np.abs(x).max() * e


B = json.load(open(os.path.join(HERE, "beats.json")))
n = len(out); T = np.arange(n) / SR


def honk1(t0, pitch=1.0, gain=0.3, dur=0.28):
    """one goose honk: nasal buzzy blip with a downward bend"""
    m = int(dur * SR); tt = np.arange(m) / SR
    f = (520 - 180 * tt / dur) * pitch
    ph = np.cumsum(f) / SR
    s = np.sign(np.sin(2 * np.pi * ph)) * 0.5 + np.sin(4 * np.pi * ph) * 0.4 + np.sin(6 * np.pi * ph) * 0.25
    s = bandpass(s, 400, 2600) * np.minimum(1, tt / 0.015) * np.minimum(1, (dur - tt) / 0.06)
    at(t0, s, gain)




crowd = bandpass(rng.normal(0, 1, n), 250, 2400); crowd /= np.abs(crowd).max()
out += crowd * 0.07


def bark(t0, pitch=1.0, gain=0.25):
    m = int(0.18 * SR); tt = np.arange(m) / SR
    f = (520 - 900 * tt) * pitch
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + bandpass(rng.normal(0, 1, m), 400, 3000) * 0.5
    at(t0, bandpass(s, 250, 3500) * env(m, 0.005, 0.07), gain)


def whistle(t0, gain=0.13):
    m = int(0.5 * SR); tt = np.arange(m) / SR
    at(t0, np.sin(2 * np.pi * (2900 + 120 * np.sin(2 * np.pi * 35 * tt)) * tt) * np.minimum(1, tt / 0.02) * np.minimum(1, (0.5 - tt) / 0.05), gain)


for k in range(30):                                       # happy barking all game
    bark(rng.uniform(0.5, B["s06"]), rng.uniform(0.9, 1.3), rng.uniform(0.05, 0.12))
for k in range(12):                                       # sniff sniff
    m = int(0.09 * SR)
    at(B["sniff"] + 0.25 * k, bandpass(rng.normal(0, 1, m), 2000, 7000) * env(m, 0.005, 0.03), 0.12)
at(B["snap"], thump(110, 0.04), 0.4)
at(B["folded"], thump(60, 0.2), 1.0); at(B["folded"] + 0.1, thump(90, 0.1), 0.6)
at(B["throw"], whoosh(0.6, 600, 4000), 0.3)
for k in range(8):
    bark(B["chase"] + 0.2 * k, 1.1, 0.15)
at(B["catch"], thump(140, 0.05), 0.7)
for k in range(6):                                        # slobber squelch
    m = int(0.15 * SR)
    at(B["slobber"] + 0.18 * k, lowpass(rng.normal(0, 1, m), 800) * env(m, 0.01, 0.05), 0.2)
m = int((B["refuse"] - B["lift"] - 0.6) * SR)             # the stream
at(B["lift"] + 0.6, bandpass(rng.normal(0, 1, m), 1500, 5000) * np.minimum(1, np.arange(m) / SR / 0.2) * 0.6, 0.12)
whistle(B["s05"])
for k in range(12):
    honk1(B["hump"] + 0.4 * k, rng.uniform(0.9, 1.25), 0.18)
whistle(B["flag"], 0.16)
roar = bandpass(rng.normal(0, 1, int(3 * SR)), 300, 3500); roar *= np.minimum(1, np.arange(len(roar)) / SR / 0.1) * np.exp(-np.arange(len(roar)) / SR / 1.4)
at(B["treat"] + 0.3, roar / np.abs(roar).max(), 0.3)
for k in range(140):                                      # 500 dogs arriving
    bark(B["flood"] + rng.uniform(0, 3.5), rng.uniform(0.8, 1.5), rng.uniform(0.04, 0.12))
for k in range(30):
    m = int(0.06 * SR)
    at(B["flood"] + rng.uniform(0, 3.0), lowpass(rng.normal(0, 1, m), 400) * env(m, 0.003, 0.03), 0.1)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
