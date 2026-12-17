import numpy as np, soundfile as sf, json, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TM = json.load(open(os.path.join(HERE, "timing.json"))); DUR = TM[-1]["end"] + 0.6
LS = {l["id"]: l["start"] for l in TM}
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
noise(0.0, DUR, 300, 3000, 0.045, 0.5, None)                        # crowd bed
def zap(t0, gain=0.08):                                             # digital glitch burst
    m = int(rng.uniform(0.03, 0.12) * SR)
    x = np.sign(np.sin(2 * np.pi * rng.uniform(200, 2400) * np.arange(m) / SR)) * env(m, 0.001, 0.02)
    x = np.round(x * 4) / 4
    at(t0, x, gain)


def kick(t0, gain=0.5):
    at(t0, thump(60, 0.18), gain)



WJ = json.load(open(os.path.join(HERE, "words.json")))
def W(lid, w, nth=0):
    hits = [s for s, e, x in WJ.get(lid, []) if x.lower().strip(".,!?'\"") == w]
    return LS[lid] + hits[min(nth, len(hits) - 1)] if hits else LS[lid]


def gull(t0, gain=0.08):
    for k in range(3):
        m = int(0.18 * SR); tt = np.arange(m) / SR
        f = 1900 - 900 * tt / 0.18
        at(t0 + k * 0.2, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, tt / 0.01) * np.minimum(1, (0.18 - tt) / 0.05), gain)


cuts = [l["start"] - 0.12 for l in TM[1:]]
for c in cuts:
    at(c - 0.05, whoosh(0.28, 700, 4200), 0.16)
sting(0.15, 0.06)
noise(0.0, DUR, 200, 1500, 0.025, 1.0, None)                              # room tone
tone(W("00_hook", "posts"), 1568, 0.1, 0.05); tone(W("00_hook", "posts") + 0.1, 2093, 0.15, 0.05)   # post sent
for k in range(4):
    at(W("00_hook", "checks") + k * 0.45, thump(110, 0.05), 0.25)        # footsteps in
at(W("01_home", "shuffleboard") + 0.3, whoosh(0.9, 300, 1500), 0.12); at(W("01_home", "shuffleboard") + 0.9, thump(500, 0.03), 0.3)
for k in range(5):
    tone(W("01_home", "jell-o") + k * 0.08, 300 + 60 * k, 0.07, 0.04)    # wobble boing
for k in range(4):
    at(W("01_home", "dinner") + k * 0.25, thump(1800, 0.01), 0.15)       # clock ticks
punch(W("02_walker", "stiff"), 1.1)
noise(W("02_walker", "stiff") + 0.1, 1.2, 300, 3000, 0.15, 0.02, 0.8)
at(W("02_walker", "fumbles"), thump(140, 0.08), 0.5)
for k in range(4):
    tone(W("02_walker", "fumbles") + 0.1 + k * 0.1, 250 - 20 * k, 0.08, 0.05)
for k in range(5):
    at(W("03_luck", "crosswords") + k * 0.3, thump(2400, 0.008), 0.12)   # pen scratches
golf_clap(W("03_luck", "never"), 1.2, 0.08)
for k in range(10):
    at(W("04_ab", "sprints") + k * 0.16, thump(160, 0.03), 0.3)          # sprint steps
noise(W("04_ab", "rips"), 0.35, 1500, 7000, 0.25, 0.005, 0.25)           # RIIIP
at(W("04_ab", "quits"), thump(300, 0.04), 0.5)                            # card slapped down
noise(W("04_ab", "quits") + 0.1, 1.2, 300, 2500, 0.12, 0.05, 0.9)         # gasps
for k in range(3):
    tone(W("05_gronk", "here") + k * 0.5, 2600, 0.12, 0.05)                # desk bell
for k in range(4):
    at(W("05_gronk", "checks") + k * 0.55, thump(200, 0.05), 0.4)        # door bangs
whistle(W("06_escape", "nurses") - 0.1)
for k in range(3):
    punch(W("06_escape", "nurses") - 0.05 + k * 0.17, 1.0)
at(W("06_escape", "nobody"), thump(55, 0.3), 0.7)
for k in range(3):
    at(W("07_barry", "finds") + k * 0.6, thump(90, 0.06), 0.3)
noise(W("07_barry", "hidden"), 1.0, 80, 400, 0.2, 0.1, 0.8)               # shelf scrape
sting(W("07_barry", "barry"), 0.06)
at(W("07_barry", "still") + 0.2, whoosh(0.8, 400, 6000), 0.3)
airhorn(W("07_barry", "faster"), 0.9, 0.05)
out = out / max(1.0, np.abs(out).max() / 0.9)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("sfx", len(out) / SR)
