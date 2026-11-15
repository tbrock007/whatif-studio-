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
lvl = np.where((T > B["dark"]) & (T < B["s06"]), 0.012, 0.075)    # the stadium goes quiet in the dark
out += crowd * lvl


def whistle(t0, gain=0.13):
    m = int(0.5 * SR); tt = np.arange(m) / SR
    at(t0, np.sin(2 * np.pi * (2900 + 120 * np.sin(2 * np.pi * 35 * tt)) * tt) * np.minimum(1, tt / 0.02) * np.minimum(1, (0.5 - tt) / 0.05), gain)


def bleep(t0, dur=0.7):
    m = int(dur * SR); tt = np.arange(m) / SR
    at(t0, np.sin(2 * np.pi * 1000 * tt) * np.minimum(1, tt / 0.01) * np.minimum(1, (dur - tt) / 0.01), 0.12)


for k in ("flag1", "flag2", "stop"):
    whistle(B[k] - 0.2)
at(B["snap"], thump(110, 0.04), 0.4)
at(B["sack"], thump(65, 0.15), 1.0); at(B["sack"] + 0.08, thump(80, 0.1), 0.6)
bleep(B["badword"] + 0.1)
for k in range(14):                                       # scrub scrub
    m = int(0.12 * SR)
    at(B["soap"] + 0.15 * k, bandpass(rng.normal(0, 1, m), 2000, 7000) * env(m, 0.01, 0.05), 0.1)
for k in range(10):                                       # forks on plates
    at(B["picnic"] + 0.3 + rng.uniform(0, 3.5), np.sin(2 * np.pi * 3200 * np.arange(int(0.08 * SR)) / SR) * env(int(0.08 * SR), 0.001, 0.02), 0.08)
at(B["dark"], thump(50, 0.3), 1.0)                        # breaker trips
for k in range(7):                                        # footsteps in the dark
    at(B["steps"] + 0.6 * k, thump(70, 0.06), 0.5)
for k in range(3):
    honk1(B["job"] + 1.4 + k * 0.35, 0.8, 0.3)
at(B["purse"], thump(160, 0.05), 1.0); at(B["purse"] + 0.02, whoosh(0.25, 800, 4000), 0.3)
honk1(B["honk"], 0.75, 0.6, 0.6)
for k in range(7):
    at(B["flags"] + 0.05 * k, whoosh(0.3, 1500, 5000), 0.12)
whistle(B["flags"] + 0.1, 0.18)
for k in range(5):
    at(B["cookie"] + 0.1 + 0.12 * k, bandpass(rng.normal(0, 1, int(0.1 * SR)), 1500, 6000) * env(int(0.1 * SR), 0.002, 0.03), 0.12)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
