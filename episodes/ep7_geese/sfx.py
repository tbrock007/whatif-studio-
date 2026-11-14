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
lvl = np.where((T > B["snap"] + 2.0) & (T < B["honk"]), 0.015, 0.09)       # stadium goes dead quiet for the stare
out += crowd * lvl
for k in range(40):                                  # ambient geese muttering
    honk1(rng.uniform(0.5, B["snap"] + 1.5), rng.uniform(0.8, 1.2), 0.05)
for k in range(140):                                 # THE HONK: 300 geese at once
    honk1(B["honk"] + rng.uniform(0, 2.4), rng.uniform(0.7, 1.35), rng.uniform(0.06, 0.14))
for k in range(5):                                   # O-line hitting the turf
    at(B["faint"] + 0.15 * k + 0.25, thump(70, 0.12), 0.7)
at(B["throw"], whoosh(0.5, 600, 4000), 0.3)
honk1(B["catch"] - 0.2, 1.1, 0.35); at(B["catch"], thump(140, 0.05), 0.8)
for k in range(12):
    honk1(B["catch"] + 1.0 + k * 0.32, 1.25, 0.12)
for k in range(30):
    honk1(rng.uniform(B["s04"], B["bite"]), rng.uniform(0.9, 1.3), 0.09)
honk1(B["bite"] - 0.05, 0.9, 0.5, 0.35); at(B["bite"], thump(220, 0.03), 0.9)
m = int(0.5 * SR); tt = np.arange(m) / SR                                  # ref whistle
at(B["flag"] - 0.3, np.sin(2 * np.pi * (2900 + 120 * np.sin(2 * np.pi * 35 * tt)) * tt) * np.minimum(1, tt / 0.02) * np.minimum(1, (0.5 - tt) / 0.05), 0.12)
for k in range(3):
    honk1(B["ref_reveal"] + 3.0 + k * 0.35, 0.8, 0.25)
for k in range(60):                                  # flock takes off: wingbeats + honks
    at(B["fly"] + rng.uniform(0, 3.5), lowpass(rng.normal(0, 1, int(0.08 * SR)), 500) * env(int(0.08 * SR), 0.005, 0.06), 0.12)
    if k % 3 == 0:
        honk1(B["fly"] + rng.uniform(0, 4), rng.uniform(0.8, 1.2), 0.07)
for k in range(8):
    honk1(B["still_bit"] + k * 0.38, 1.0, 0.18)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
