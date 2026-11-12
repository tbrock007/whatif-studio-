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


def tone(freq, dur, d=0.25):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(4 * np.pi * freq * t)) * env(n, 0.003, d)


def clink():
    n = int(0.25 * SR); t = np.arange(n) / SR
    fs = rng.uniform(1800, 3200)
    return sum(np.sin(2 * np.pi * fs * k * t) / k for k in (1, 2.76, 5.4)) * env(n, 0.001, 0.05)



n = len(out); T = np.arange(n) / SR
crowd = bandpass(rng.normal(0, 1, n), 250, 2200); crowd /= np.abs(crowd).max()
e = np.full(n, 0.05)
def swell(t0, amp, rise=0.3, decay=2.5):
    return amp * np.clip((T - t0) / rise, 0, 1) * np.exp(-np.clip(T - t0 - rise, 0, None) / decay)
def ooh(t0, amp, w=0.5):
    return amp * np.exp(-((T - t0) / w) ** 2)
e += ooh(24.6, 0.25) + ooh(40.6, 0.2, 0.8) + ooh(44.5, 0.3, 1.0) + swell(57.2, 0.45, 0.3, 2.0) + swell(62.65, 0.6, 0.3, 3.0)
e *= np.where((T > 48.8) & (T < 57.0), 0.35, 1.0)   # the arena goes quiet for the stare-down
out += crowd * (0.75 + 0.25 * np.sin(T * 0.7)) * e

def dribbles(t0, t1, freq):
    k = 0
    while t0 + (k + 0.5) / freq < t1:
        at(t0 + (k + 0.5) / freq, thump(), 0.45); k += 1
dribbles(0.0, 11.2, 2.6); dribbles(20.2, 24.2, 3.2); dribbles(38.2, 40.0, 3.4); dribbles(61.1, 61.6, 1.8)
# try 1: collision + fall
at(24.3, thump(65, 0.18), 0.9); at(24.32, whoosh(0.25, 300, 2000), 0.3); at(24.85, thump(55, 0.22), 0.7)
for k, tt in enumerate([25.0, 25.35, 25.65, 25.9]): at(tt, thump(95, 0.06), 0.35 * 0.8 ** k)
# pump fake whoosh
at(32.15, whoosh(0.3, 600, 5000), 0.3)
# try 3: contact, flail whooshes, sneaker squeaks, floor slide
at(40.0, thump(80, 0.08), 0.5)
for tt in (40.6, 41.0, 41.4, 41.8, 42.1): at(tt, whoosh(0.22, 900, 6000), 0.18)
def squeak(f=2600, d=0.12):
    m = int(d * SR); t = np.arange(m) / SR
    return np.sin(2 * np.pi * (f + 900 * np.sin(t * 60)) * t) * env(m, 0.005, d / 2)
for tt in (40.2, 41.2, 42.0): at(tt, squeak(), 0.12)
m = int(2.8 * SR); slide = bandpass(rng.normal(0, 1, m), 300, 3500); slide /= np.abs(slide).max()
slide *= np.minimum(1, np.arange(m) / (0.05 * SR)) * np.linspace(1, 0, m) ** 1.5
at(42.3, slide, 0.3)
# stare-down ticks
for tt in (51.6, 53.0, 54.4): at(tt, tone(1500, 0.06, 0.03), 0.15)
# THE WHISTLE: pea whistle trill
m = int(0.55 * SR); t = np.arange(m) / SR
wh = np.sin(2 * np.pi * (3100 + 180 * np.sign(np.sin(2 * np.pi * 32 * t))) * t) * np.minimum(1, t / 0.01) * np.minimum(1, (0.55 - t) / 0.04)
at(57.1, wh, 0.35); at(57.75, wh[: int(0.25 * SR)], 0.3)
# stamps
for tt in (26.1, 57.95, 59.9): at(tt, thump(60, 0.2), 0.45)
# free throw: release, swish, bounce
at(61.95, whoosh(0.3, 700, 4000), 0.2); at(62.6, whoosh(0.45, 2500, 9000), 0.5)
for k, tt in enumerate([63.3, 63.75, 64.1]): at(tt, thump(95, 0.07), 0.35 * 0.75 ** k)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
