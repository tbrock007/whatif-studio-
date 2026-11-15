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


# city traffic + horns (hook, rush hour, goose)
city = bandpass(rng.normal(0, 1, n), 120, 1200); city /= np.abs(city).max()
mask = ((T < B["s03"]) | (T > B["s05"])).astype(float)
out += city * 0.03 * mask
for k in range(26):
    carhorn(rng.uniform(1.0, B["s03"] - 1), rng.choice([380, 420, 470, 520]), rng.uniform(0.2, 0.5), rng.uniform(0.02, 0.05))
for k in range(14):
    carhorn(rng.uniform(B["s05"], B["s06"]), rng.choice([380, 420, 470, 520]), rng.uniform(0.2, 0.5), rng.uniform(0.02, 0.05))
# Shaq's footsteps
WS = np.pi / 3.2
steps = [B["prius"] + k * WS for k in range(-7, 4)]
steps = [s for s in steps if B["s02"] < s < B["kick"] - 0.1 or B["kick"] + 1.2 < s < B["s03"]]
steps += [B["s03"] + 0.3 + k * WS for k in range(2)] + [B["slam"] + 0.6]
for s in steps:
    stomp(s, 0.8)
stomp(0.9, 0.4)
# the punt
at(B["kick"] + 0.6, thump(110, 0.08), 1.0); noise(B["kick"] + 0.6, 0.3, 1500, 7000, 0.25, 0.001, 0.08)
at(B["kick"] + 0.62, whoosh(1.0, 400, 3000), 0.3)
carhorn(B["kick"] + 0.8, 520, 1.0, 0.05)
# the Prius
at(B["prius"], thump(60, 0.2), 1.0)
for k in range(5):
    noise(B["prius"] + k * 0.04, 0.2, 400, 3500, 0.2, 0.001, 0.05)
glass(B["prius"] + 0.02, 0.25)
# the arena
noise(B["rip"] + 0.3, 0.6, 150, 1500, 0.25)
for k in range(8):
    at(B["rip"] + 0.3 + k * 0.07, thump(rng.uniform(150, 300), 0.03), 0.3)
at(B["fling"], whoosh(0.9, 200, 2000), 0.45)
crowdi = bandpass(rng.normal(0, 1, n), 250, 2400); crowdi /= np.abs(crowdi).max()
cm = ((T > B["inside"]) & (T < B["s05"])).astype(float)
out += crowdi * 0.06 * cm
for k in range(4):                                         # nervous murmur gasps
    noise(B["inside"] + 0.2 + k * 0.6, 0.5, 300, 2000, 0.05)
whistle(B["s04"] + 0.1, 0.14)
at(B["pick"] + 0.5, thump(90, 0.1), 0.6); noise(B["pick"] + 0.5, 0.3, 500, 3000, 0.15, 0.002, 0.1)
at(B["slam"] + 1.0, whoosh(0.5, 300, 2500), 0.4)
at(B["impact"], thump(38, 0.6), 1.0); at(B["impact"], thump(65, 0.3), 0.8)
noise(B["impact"], 1.2, 60, 900, 0.35, 0.002, 0.4)
glass(B["impact"] + 0.02, 0.35); glass(B["impact"] + 0.2, 0.2)
at(B["rim"] + 0.5, thump(300, 0.04), 0.3); at(B["rim"] + 0.7, thump(280, 0.04), 0.2)
roar = bandpass(rng.normal(0, 1, int(3 * SR)), 300, 3500); roar *= np.minimum(1, np.arange(len(roar)) / SR / 0.1) * np.exp(-np.arange(len(roar)) / SR / 1.4)
at(B["impact"] + 0.25, roar / np.abs(roar).max(), 0.3)
noise(B["shake"], B["s05"] - B["shake"] + 0.3, 30, 200, 0.5)
# the goose
noise(B["s05"], B["reveal"] - B["s05"], 25, 160, 0.45)
for k in range(40):
    s = (np.pi / 2 + k * np.pi) / 5.4
    if B["reveal"] - 1.5 < s < B["flagrant"] + 1.6:
        stomp(s, 0.5 + 0.4 * (s > B["reveal"]))
for k in range(3):
    honk1(B["flagrant"] - 0.3 + 0.3 * k, 0.55, 0.3, 0.32)
whistle(B["flagrant"], 0.17)
at(B["hit"], thump(160, 0.06), 1.0); noise(B["hit"], 0.2, 1000, 6000, 0.35, 0.001, 0.05)
at(B["hit"] + 0.02, whoosh(0.8, 300, 3000), 0.35)
for k in range(5):
    honk1(B["honk"] + 0.1 + 0.3 * k, 0.45, 0.45 - 0.05 * k, 0.4)
for k in range(30):
    glass(B["windows"] + rng.uniform(0, 1.6), 0.18)
for k in range(10):
    at(B["windows"] + 1.2 + rng.uniform(0, 2.5), bandpass(rng.normal(0, 1, int(0.08 * SR)), 3000, 9000) * env(int(0.08 * SR), 0.001, 0.03), 0.08)
carhorn(B["final"] - 1.2, 300, 1.6, 0.03)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
