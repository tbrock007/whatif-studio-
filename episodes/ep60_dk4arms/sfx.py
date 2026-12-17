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
noise(0.0, DUR, 300, 3500, 0.05, 1.0, None)                              # stadium bed
for k in range(6):
    at(W("00_hook", "bolt") + k * 0.12, thump(600 + 80 * k, 0.03), 0.3)  # ratchet
zap_t = W("00_hook", "bolt")
noise(zap_t, 0.8, 2500, 9000, 0.06, 0.01, 0.4)                           # welding sparks
airhorn(W("00_hook", "octopus"), 0.6, 0.05)
for k in range(3):
    tone(W("01_scouts", "crying") + k * 0.3, 300 - 30 * k, 0.25, 0.03)    # sob
kick(W("02_drop", "ball") - 0.4, 0.3)
for k in range(5):
    bounce(W("02_drop", "hits") + k * 0.18, 0.22, 240 + 30 * k)
for k in range(4):
    bounce(W("02_drop", "drops") + 0.2 + k * 0.25 * (0.8 ** k), 0.25 * (0.7 ** k), 150)
noise(W("02_drop", "drops"), 1.6, 300, 3000, 0.22, 0.02, 1.0)             # groan
for k in range(2):
    bounce(W("03_two", "drops") + k * 0.15, 0.3, 160 + 40 * k)
at(W("03_two", "drops"), thump(380, 0.05), 0.5)
at(W("04_hotdog", "one") + 0.05, thump(200, 0.04), 0.4)
kaching(W("04_hotdog", "perfect"), 0.12)
noise(W("04_hotdog", "perfect"), 1.4, 300, 3500, 0.2, 0.05, 1.0)          # cheer
for k in range(6):
    noise(W("04_hotdog", "eats") + k * 0.16, 0.08, 200, 1500, 0.15, 0.005, 0.05)   # chomp
whistle(W("05_catches", "penalty") - 0.2)
gull(W("05_catches", "seagull"))
pop_(W("05_catches", "fine"), 0.22)
noise(W("06_fight", "boos"), 2.5, 150, 1800, 0.3, 0.1, 1.8)              # boos
for k, h in enumerate((W("06_fight", "knocks") + 0.05, W("06_fight", "knocks") + 0.5, W("06_fight", "mascot") - 0.05)):
    punch(h, 1.0)
at(W("06_fight", "mascot") + 0.45, thump(60, 0.25), 0.8)                  # timber
punch(W("06_fight", "folds") + 0.05, 1.2); at(W("06_fight", "folds") + 0.35, thump(70, 0.2), 0.7)
noise(W("06_fight", "half"), 1.2, 300, 3500, 0.2, 0.02, 0.8)              # crowd ooh
for k in range(int((W("07_kid", "help") - 0.35 - W("07_kid", "beats")) / 0.27) + 1):
    punch(W("07_kid", "beats") - 0.05 + k * 0.27, 0.7)
at(W("07_kid", "help") - 0.3, thump(55, 0.3), 0.9)                        # DK hits the turf
for k in range(6):
    punch(W("07_kid", "help") - 0.24 + k * 0.22, 0.8)
at(W("07_kid", "high"), thump(900, 0.02), 0.6); noise(W("07_kid", "high"), 0.15, 2000, 8000, 0.15, 0.001, 0.05)
airhorn(W("07_kid", "high") + 0.15, 0.8, 0.05)
out = out / max(1.0, np.abs(out).max() / 0.9)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("sfx", len(out) / SR)
