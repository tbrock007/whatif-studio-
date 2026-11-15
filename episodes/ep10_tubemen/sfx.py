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


def flap(t0, gain=0.05, dur=0.25):
    """vinyl tube flapping: low noisy whump"""
    m = int(dur * SR)
    at(t0, lowpass(rng.normal(0, 1, m), 300 + rng.uniform(0, 300)) * env(m, 0.01, dur * 0.4), gain)


def blower(t0, t1, gain):
    """the fans: a steady roar between t0 and t1"""
    i0, i1 = int(t0 * SR), int(min(t1, DUR) * SR)
    x = lowpass(rng.normal(0, 1, i1 - i0), 700)
    x /= np.abs(x).max()
    ramp = np.minimum(1, np.arange(i1 - i0) / SR / 0.3)
    out[i0:i1] += x * ramp * gain


blower(0.0, B["crank"], 0.04)
blower(B["crank"], B["feral"], 0.07)
blower(B["feral"], B["unplug"] + 0.2, 0.11)
for k in range(160):                                      # constant flapping, faster when feral
    tt = rng.uniform(0.5, B["unplug"])
    flap(tt, 0.06 if tt > B["feral"] else 0.035)
for k in range(24):                                       # dribble
    at(B["s02"] + 0.2 + k * 0.2, thump(120, 0.03), 0.22)
at(B["blocked"], thump(180, 0.04), 0.9); at(B["blocked"] + 0.02, whoosh(0.3, 800, 4000), 0.3)
m = int(2.5 * SR); tt = np.arange(m) / SR                 # inflating: rising whoosh
at(B["crank"] + 0.2, bandpass(rng.normal(0, 1, m), 300, 3000) * (tt / 2.5) * np.minimum(1, (2.5 - tt) / 0.3), 0.18)
for k in range(5):                                        # python squeeze: rubbery creaks
    m = int(0.3 * SR); tt = np.arange(m) / SR
    at(B["wrap"] + 0.3 + k * 0.4, np.sin(2 * np.pi * (180 + 60 * np.sin(40 * tt)) * tt) * env(m, 0.02, 0.15), 0.18)
at(B["fly"] + 1.1, thump(60, 0.2), 0.9); at(B["fly"] + 1.15, bandpass(rng.normal(0, 1, int(0.4 * SR)), 1000, 6000) * env(int(0.4 * SR), 0.002, 0.08), 0.3)
m = int(0.5 * SR); tt = np.arange(m) / SR                 # whistle
at(B["s05"], np.sin(2 * np.pi * (2900 + 120 * np.sin(2 * np.pi * 35 * tt)) * tt) * np.minimum(1, tt / 0.02) * np.minimum(1, (0.5 - tt) / 0.05), 0.14)
for k in range(10):
    honk1(B["ride"] + 0.2 + k * 0.45, rng.uniform(0.9, 1.2), 0.18)
for k in range(4):
    honk1(B["flagrant"] + k * 0.35, 0.8, 0.25)
at(B["unplug"] + 0.1, thump(200, 0.02), 0.6)              # plug pop
m = int(2.0 * SR); tt = np.arange(m) / SR                 # fifty tubes deflating: falling farty whine
at(B["unplug"] + 0.2, (np.sign(np.sin(2 * np.pi * np.cumsum(220 - 80 * tt) / SR)) * 0.4 + bandpass(rng.normal(0, 1, m), 200, 1500) * 0.6) * np.minimum(1, (2.0 - tt) / 0.5), 0.12)
at(B["release"], whoosh(0.4, 600, 4000), 0.2)
at(B["swish"], bandpass(rng.normal(0, 1, int(0.25 * SR)), 2000, 8000) * env(int(0.25 * SR), 0.005, 0.06), 0.35)
roar = bandpass(rng.normal(0, 1, int(3 * SR)), 300, 3500); roar *= np.minimum(1, np.arange(len(roar)) / SR / 0.2) * np.exp(-np.arange(len(roar)) / SR / 1.4)
at(B["swish"] + 0.1, roar / np.abs(roar).max(), 0.3)
for k in range(8):
    honk1(B["still"] + 0.2 + k * 0.4, 1.1, 0.2)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
