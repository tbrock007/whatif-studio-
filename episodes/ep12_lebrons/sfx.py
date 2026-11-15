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
quiet = ((T > B["know"]) & (T < B["s03"])) | ((T > B["turns"]) & (T < B["s05"])) | (T > B["jumbo"])
out += crowd * np.where(quiet, 0.006, 0.07)        # the arena goes dead silent for the freaky bits


def drone(t0, t1, f0=55.0, gain=0.06):
    """low uneasy hum"""
    i0, i1 = int(t0 * SR), int(min(t1, DUR) * SR)
    tt = np.arange(i1 - i0) / SR
    x = np.sin(2 * np.pi * f0 * tt) + 0.6 * np.sin(2 * np.pi * f0 * 1.01 * tt) + 0.3 * np.sin(2 * np.pi * f0 * 2.98 * tt)
    out[i0:i1] += x * np.minimum(1, tt / 0.8) * np.minimum(1, (tt[-1] - tt) / 0.5) * gain


drone(B["know"], B["s03"], 55, 0.05)
drone(B["turns"], B["s05"], 49, 0.07)
drone(B["jumbo"], DUR, 44, 0.07)
at(B["jump"] + 0.05, thump(120, 0.04), 0.5)
at(B["chase"], thump(200, 0.04), 1.0); at(B["chase"] + 0.02, whoosh(0.3, 800, 4000), 0.3)
for k in range(7):                                        # block after block after block
    at(B["block2"] + 0.55 * k, thump(160 + 12 * k, 0.04), 0.7)
roar = bandpass(rng.normal(0, 1, int(2.5 * SR)), 300, 3500); roar *= np.minimum(1, np.arange(len(roar)) / SR / 0.1) * np.exp(-np.arange(len(roar)) / SR / 1.0)
at(B["standup"], roar / np.abs(roar).max(), 0.35)
at(B["turns"] + 1.6, bandpass(rng.normal(0, 1, int(0.5 * SR)), 300, 2000) * env(int(0.5 * SR), 0.01, 0.15), 0.4)   # 20,000 heads turning at once
m = int(0.5 * SR); tt = np.arange(m) / SR                 # whistle
at(B["s05"], np.sin(2 * np.pi * (2900 + 120 * np.sin(2 * np.pi * 35 * tt)) * tt) * np.minimum(1, tt / 0.02) * np.minimum(1, (0.5 - tt) / 0.05), 0.14)
for k in range(4):
    honk1(B["tech"] + k * 0.35, 0.8, 0.25)
at(B["flop"] + 0.1, thump(70, 0.15), 0.9)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
