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


def squeal(t0, pitch=1.0, gain=0.1, dur=0.35):
    """toddler shriek: high wobbly tone"""
    m = int(dur * SR); tt = np.arange(m) / SR
    f = (900 + 350 * np.sin(2 * np.pi * 7 * tt) + 300 * tt / dur) * pitch
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + np.sin(4 * np.pi * np.cumsum(f) / SR) * 0.25
    at(t0, s * np.minimum(1, tt / 0.03) * np.minimum(1, (dur - tt) / 0.08), gain)


for k in range(70):                                       # a hundred toddlers, constantly
    squeal(rng.uniform(0.3, B["s06"]), rng.uniform(0.8, 1.4), rng.uniform(0.015, 0.04), rng.uniform(0.2, 0.5))
for k in range(25):                                       # they start climbing: shrieks
    squeal(B["climb"] + rng.uniform(0, 4.5), rng.uniform(0.9, 1.5), 0.06)
for k in range(8):                                        # heavy footsteps with passengers
    at(B["walk"] + 0.45 * k, thump(60, 0.12), 0.5)
at(B["dunk"], thump(150, 0.04), 0.9); at(B["dunk"] + 0.05, whoosh(0.3, 1500, 6000), 0.2)
roar = bandpass(rng.normal(0, 1, int(3 * SR)), 300, 3500); roar *= np.minimum(1, np.arange(len(roar)) / SR / 0.2) * np.exp(-np.arange(len(roar)) / SR / 1.4)
at(B["dunk"] + 0.1, roar / np.abs(roar).max(), 0.25)
for k in range(24):                                       # dribble
    at(B["s04"] + 0.4 + k * 0.17, thump(120, 0.03), 0.25)
m = int(0.25 * SR); tt = np.arange(m) / SR                # sneaker squeak on the crossover
at(B["cross"], np.sin(2 * np.pi * (2200 + 900 * tt / 0.25) * tt) * np.minimum(1, (0.25 - tt) / 0.05), 0.12)
at(B["fall"] + 0.45, thump(55, 0.25), 1.0); at(B["fall"] + 0.5, thump(80, 0.1), 0.6)   # timber
at(B["fall"] + 0.6, roar / np.abs(roar).max(), 0.3)
for r in ("poster",):
    m = int(0.35 * SR); tt = np.arange(m) / SR
    at(B[r] - 0.1, np.sin(2 * np.pi * (300 + 2500 * tt / 0.35) * tt) * np.minimum(1, (0.35 - tt) / 0.05) * 0.5, 0.15)
m = int(0.5 * SR); tt = np.arange(m) / SR                 # whistle
at(B["s05"], np.sin(2 * np.pi * (2900 + 120 * np.sin(2 * np.pi * 35 * tt)) * tt) * np.minimum(1, tt / 0.02) * np.minimum(1, (0.5 - tt) / 0.05), 0.14)
for k in range(4):
    honk1(B["tech"] + k * 0.35, 0.8, 0.25)
for k in range(5):
    honk1(B["tall"] + 0.3 + k * 0.4, 1.0, 0.2)
for k in range(6):                                        # snoring toddlers
    m = int(1.2 * SR); tt = np.arange(m) / SR
    at(B["nap"] + k * 0.75, lowpass(rng.normal(0, 1, m), 400) * np.sin(np.pi * tt / 1.2) ** 2, 0.08)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
