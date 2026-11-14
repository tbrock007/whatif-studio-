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
out += crowd * 0.08
HUR = [B[k] for k in ("hc1", "hc2", "hc3", "hc4", "h1", "h2", "h3", "h4", "h5", "h6", "h7", "h8", "h9", "h10")]
AIR = dict(h2=2.0, h5=1.5, h3=1.2, h4=1.1)
for k in ("hc1", "hc2", "hc3", "hc4", "h1", "h2", "h3", "h4", "h5", "h6", "h7", "h8", "h9", "h10"):
    T_ = AIR.get(k, 0.8)
    at(B[k] - T_ / 2, thump(110, 0.04), 0.5)                                   # takeoff
    at(B[k] - T_ / 2, whoosh(T_, 500, 3500), 0.35)                             # air
    at(B[k] + T_ / 2, thump(80, 0.08), 0.7)                                    # landing
    pop_ = bandpass(rng.normal(0, 1, int(1.6 * SR)), 300, 2600) * env(int(1.6 * SR), 0.05, 0.7)
    at(B[k] + 0.1, pop_ / np.abs(pop_).max(), 0.18)                            # crowd pop
# replays: a quick tape-rewind zip
for r in ("replay1", "replay3", "replay5"):
    m = int(0.35 * SR); tt = np.arange(m) / SR
    at(B[r] - 0.1, np.sin(2 * np.pi * (300 + 2500 * tt / 0.35) * tt) * np.minimum(1, (0.35 - tt) / 0.05) * 0.5, 0.15)
# the minivan: engine hum while it rolls in, horn after the hurdle
m = int(2.6 * SR); tt = np.arange(m) / SR
eng = (np.sign(np.sin(2 * np.pi * 55 * tt)) * 0.3 + np.sin(2 * np.pi * 110 * tt) * 0.3) * np.minimum(1, tt / 0.3) * np.minimum(1, (2.6 - tt) / 0.5)
at(B["s04"] + 0.1, lowpass(eng, 600), 0.25)
m = int(0.6 * SR); tt = np.arange(m) / SR
at(B["h3"] + 0.9, bandpass(np.sign(np.sin(2 * np.pi * 400 * tt)) + np.sign(np.sin(2 * np.pi * 500 * tt)), 300, 3000) * np.minimum(1, (0.6 - tt) / 0.05), 0.08)
# whistle + the goose ref
m = int(0.5 * SR); tt = np.arange(m) / SR
at(B["flag"] - 0.3, np.sin(2 * np.pi * (2900 + 120 * np.sin(2 * np.pi * 35 * tt)) * tt) * np.minimum(1, tt / 0.02) * np.minimum(1, (0.5 - tt) / 0.05), 0.12)
for k in range(4):
    honk1(B["call"] + 0.2 + k * 0.35, 0.8, 0.25)
honk1(B["h4"], 1.2, 0.4, 0.35)
# touchdown roar
roar = bandpass(rng.normal(0, 1, int(3 * SR)), 200, 3000); roar *= np.minimum(1, np.arange(len(roar)) / SR / 0.2) * np.exp(-np.arange(len(roar)) / SR / 1.4)
at(B["td"], roar / np.abs(roar).max(), 0.3)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
