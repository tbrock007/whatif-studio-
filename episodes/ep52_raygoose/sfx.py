import numpy as np, soundfile as sf, json, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TM = json.load(open(os.path.join(HERE, "timing.json"))); DUR = TM[-1]["end"] + 0.6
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


n = len(out); T = np.arange(n) / SR


def honk1(t0, pitch=1.0, gain=0.3, dur=0.28):
    """one goose honk: nasal buzzy blip with a downward bend"""
    m = int(dur * SR); tt = np.arange(m) / SR
    f = (520 - 180 * tt / dur) * pitch
    ph = np.cumsum(f) / SR
    s = np.sign(np.sin(2 * np.pi * ph)) * 0.5 + np.sin(4 * np.pi * ph) * 0.4 + np.sin(6 * np.pi * ph) * 0.25
    s = bandpass(s, 400, 2600) * np.minimum(1, tt / 0.015) * np.minimum(1, (dur - tt) / 0.06)
    at(t0, s, gain)



def whistle(t0, gain=0.13):
    m = int(0.5 * SR); tt = np.arange(m) / SR
    at(t0, np.sin(2 * np.pi * (2900 + 120 * np.sin(2 * np.pi * 35 * tt)) * tt) * np.minimum(1, tt / 0.02) * np.minimum(1, (0.5 - tt) / 0.05), gain)


def noise(t0, dur, lo, hi, gain, a=0.01, d=None):
    m = int(dur * SR); x = bandpass(rng.normal(0, 1, m), lo, hi); x /= np.abs(x).max() + 1e-9
    e = np.minimum(1, np.arange(m) / SR / a) * (np.exp(-np.arange(m) / SR / d) if d else np.minimum(1, (dur - np.arange(m) / SR) / 0.15))
    at(t0, x * e, gain)


def glass(t0, gain=0.2):
    for k in range(6):
        m = int(0.12 * SR)
        at(t0 + rng.uniform(0, 0.25), bandpass(rng.normal(0, 1, m), 3000, 11000) * env(m, 0.001, 0.04), gain * rng.uniform(0.5, 1))
        f = rng.uniform(2500, 6000); tt = np.arange(m) / SR
        at(t0 + rng.uniform(0, 0.3), np.sin(2 * np.pi * f * tt) * env(m, 0.001, 0.05), gain * 0.3)


def stomp(t0, gain=0.9):
    at(t0, thump(42, 0.25), gain); at(t0 + 0.01, thump(70, 0.12), gain * 0.5)
    noise(t0, 0.25, 80, 600, gain * 0.15, 0.002, 0.08)


def carhorn(t0, f=420, dur=0.35, gain=0.04):
    m = int(dur * SR); tt = np.arange(m) / SR
    s = np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + np.sign(np.sin(2 * np.pi * f * 1.26 * tt)) * 0.5
    at(t0, bandpass(s, 300, 3000) * np.minimum(1, tt / 0.01) * np.minimum(1, (dur - tt) / 0.03), gain)



def bounce(t0, gain=0.25, f=180):
    at(t0, thump(f, 0.07), gain)
    m = int(0.09 * SR); tt = np.arange(m) / SR
    at(t0, np.sin(2 * np.pi * (f * 2.2) * tt) * np.exp(-tt / 0.03), gain * 0.35)


def pop_(t0, gain=0.22):
    at(t0, thump(140, 0.05), gain); noise(t0, 0.12, 800, 4000, gain * 0.25, 0.001, 0.03)




def tone(t0, f, dur, gain, kind="sin"):
    m = int(dur * SR); tt = np.arange(m) / SR
    ph = f * tt
    s = (2 * (ph % 1) - 1) if kind == "saw" else (np.sign(np.sin(2 * np.pi * ph)) if kind == "sq" else np.sin(2 * np.pi * ph))
    at(t0, s * np.minimum(1, tt / 0.01) * np.minimum(1, (dur - tt) / 0.04), gain)


def punch(t0, big=1.0):
    at(t0 - 0.12, whoosh(0.16, 600, 3500), 0.25 * big)


def shatter(t0, gain):
    noise(t0, 0.9, 2500, 12000, gain, 0.001, 0.25)
    at(t0, thump(110, 0.1), gain * 1.5)


def kaching(t0, gain=0.12):
    noise(t0, 0.08, 2000, 8000, gain * 0.6, 0.001, 0.03)
    for k, f in enumerate([2093, 2637, 3136, 4186]):
        tone(t0 + 0.08 + 0.05 * k, f, 0.5, gain * 0.35)


def golf_clap(t0, dur=1.6, gain=0.18):
    for k in range(int(dur * 28)):
        tt = t0 + rng.uniform(0, dur)
        noise(tt, 0.05, 900, 5000, gain * rng.uniform(0.4, 1.0) * (1 - (tt - t0) / dur * 0.6), 0.001, 0.012)


def sting(t0, gain=0.07):
    for k, f in enumerate([523, 659, 784]):
        tone(t0 + 0.03 * k, f, 0.55, gain, "saw")
    tone(t0, 1046, 0.6, gain * 0.6)


def slurp(t0, dur, gain=0.12):
    m = int(dur * SR); tt = np.arange(m) / SR
    f = 300 + 200 * np.sin(2 * np.pi * 7 * tt)
    s = bandpass(rng.normal(0, 1, m), 300, 2500) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * tt)) + 0.4 * np.sin(2 * np.pi * np.cumsum(f) / SR)
    at(t0, s / (np.abs(s).max() + 1e-9) * np.minimum(1, tt / 0.05) * np.minimum(1, (dur - tt) / 0.1), gain)


def airhorn(t0, d=0.7, g=0.09):
    for f in (440, 554, 659):
        tone(t0, f, d, g, "saw")


def sweep(t0, dur, f0, f1, gain, kind="sin"):
    m = int(dur * SR); tt = np.arange(m) / SR
    f = f0 + (f1 - f0) * tt / dur
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) if kind == "sin" else (2 * ((ph / (2 * np.pi)) % 1) - 1)
    at(t0, s * np.minimum(1, tt / 0.02) * np.minimum(1, (dur - tt) / 0.08), gain)


def sweep(t0, dur, f0, f1, gain, kind="sin"):
    m = int(dur * SR); tt = np.arange(m) / SR
    f = f0 + (f1 - f0) * tt / dur
    ph = 2 * np.pi * np.cumsum(f) / SR
    s_ = np.sin(ph) if kind == "sin" else (2 * ((ph / (2 * np.pi)) % 1) - 1)
    at(t0, s_ * np.minimum(1, tt / 0.02) * np.minimum(1, (dur - tt) / 0.08), gain)


def airhorn(t0, d=0.7, g=0.09):
    for f in (440, 554, 659):
        tone(t0, f, d, g, "saw")


def whistle(t0):
    tone(t0, 3100, 0.45, 0.07); tone(t0 + 0.05, 3180, 0.4, 0.04)


WJ = json.load(open(os.path.join(HERE, "words.json"))); LS = {ln["id"]: ln["start"] for ln in TM}


def Wt(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if word.lower() in w.lower()]
    return LS[lid] + hits[min(nth, len(hits) - 1)] if hits else LS[lid]


def grunt(t0, gain=0.12, f=140):
    m = int(0.28 * SR); tt = np.arange(m) / SR
    s_ = bandpass(np.sign(np.sin(2 * np.pi * (f + 30 * np.exp(-tt * 8)) * tt)) + 0.3 * rng.normal(0, 1, m), 120, 1400)
    at(t0, s_ * np.minimum(1, tt / 0.02) * np.minimum(1, (0.28 - tt) / 0.08), gain)


def crunch(t0, gain=0.6):
    at(t0, thump(60, 0.15), gain); noise(t0, 0.35, 150, 2500, gain * 0.35, 0.001, 0.1)


def stomps(t0, t1, rate=3.2, gain=0.1):
    k = 0
    while t0 + k / rate < t1:
        at(t0 + k / rate, thump(75, 0.05), gain); k += 1


def splash_(t0, gain=0.3):
    noise(t0, 1.2, 300, 6000, gain, 0.005, 0.35); at(t0, thump(70, 0.2), gain * 1.2)


k = 0; tt = 0.15; beat = 60 / 100
while tt < DUR - 0.5:
    at(tt, thump(55, 0.1), 0.12 if k % 2 == 0 else 0.05)
    if k % 2 == 1:
        noise(tt, 0.08, 3000, 9000, 0.04, 0.001, 0.04)
    tt += beat; k += 1
noise(0.0, DUR, 300, 3000, 0.05, 0.5, None)                         # crowd bed


import random as _r
_rg = _r.Random(52)


def zap(t0, gain=0.08):                                             # digital glitch burst
    m = int(_rg.uniform(0.03, 0.12) * SR)
    x = np.sign(np.sin(2 * np.pi * _rg.uniform(200, 2400) * np.arange(m) / SR)) * env(m, 0.001, 0.02)
    x = np.round(x * 4) / 4
    at(t0, x, gain)


def kick(t0, gain=0.5):
    at(t0, thump(60, 0.18), gain)


tflag, tscary = Wt("01_flag", "flag"), Wt("01_flag", "scary")
at(tflag - 0.2, whoosh(0.35, 700, 4000), 0.2); whistle(tflag + 0.3)
honk1(tflag - 0.1, 1.05, 0.2)
sting(tscary, 0.08)
tdance, tgoose = Wt("02_dance", "dance"), Wt("02_dance", "goose")
b = tdance
while b < tgoose + 0.8:                                             # the dance beat
    kick(b, 0.45); at(b + 0.25, bandpass(np.random.normal(0, 1, int(0.05 * SR)), 5000, 11000) * env(int(0.05 * SR), 0.001, 0.02), 0.08)
    b += 0.5
noise(tdance, 2.0, 300, 3500, 0.25, 0.05, 1.0)
honk1(Wt("02_dance", "ran"), 1.3, 0.22); honk1(Wt("02_dance", "ran") + 0.3, 1.4, 0.2)
thard, treal, tcrack = Wt("03_hit", "hard"), Wt("03_hit", "reality"), Wt("03_hit", "cracks")
whistle(LS["03_hit"] + 0.2)
stomps(thard - 0.8, thard, 4.5, 0.12)
punch(thard, 1.6); at(thard, thump(50, 0.3), 0.9); crunch(thard, 0.6); honk1(thard + 0.05, 1.5, 0.3)
noise(thard + 0.1, 2.0, 300, 3500, 0.35, 0.05, 1.2)
t = treal
while t < LS["04_real"] - 0.12:                                    # reality cracking
    zap(t, 0.06 + 0.06 * (t - treal)); t += _rg.uniform(0.03, 0.09)
sweep(treal, LS["04_real"] - 0.12 - treal, 120, 1800, 0.06, "saw")
tend = LS["04_real"] - 0.12
at(tend, thump(38, 0.9), 1.0); noise(tend, 3.0, 40, 400, 0.12, 0.01, 2.5)
noise(tend, 23.0, 300, 2500, 0.05, 1.5, 3.0)                       # stadium bed for the real world
sting(Wt("04_real", "pores"), 0.06); sting(Wt("04_real", "soul"), 0.07)
at(Wt("06_flag2", "him") - 0.35, whoosh(0.3, 800, 4500), 0.22); at(Wt("06_flag2", "him"), thump(220, 0.05), 0.4)
whistle(Wt("06_flag2", "fifteen") - 0.1)
noise(Wt("06_flag2", "illegal"), 1.8, 300, 3500, 0.25, 0.05, 1.0)
honk1(Wt("07_end", "safe") + 0.4, 0.9, 0.3)
out = out / max(1.0, np.abs(out).max() / 0.9)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("sfx", len(out) / SR)
