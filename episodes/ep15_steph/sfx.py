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



def bounce(t0, gain=0.25, f=180):
    at(t0, thump(f, 0.07), gain)
    m = int(0.09 * SR); tt = np.arange(m) / SR
    at(t0, np.sin(2 * np.pi * (f * 2.2) * tt) * np.exp(-tt / 0.03), gain * 0.35)


def pop_(t0, gain=0.22):
    at(t0, thump(140, 0.05), gain); noise(t0, 0.12, 800, 4000, gain * 0.25, 0.001, 0.03)


# arena crowd bed + a gasp at the first shot
crowd = bandpass(rng.normal(0, 1, n), 250, 2400); crowd /= np.abs(crowd).max()
out += crowd * 0.05 * (T < B["s06"])
for k in range(3):
    noise(B["bang"] + 0.3 + k * 0.15, 0.8, 300, 2200, 0.08)
# dribbles
for s in np.arange(1.0, B["h_shoot"] - 0.5, 1 / 2.2):
    bounce(s, 0.18)
for s in np.arange(B["s02"] + 0.2, B["bang"] - 0.6, 1 / 3.0):
    bounce(s, 0.18)
# the shots going up
for s in (B["h_shoot"], B["bang"], B["block"] + 0.35):
    pop_(s, 0.3); at(s + 0.02, whoosh(1.2, 300, 3000), 0.3)
at(B["bang"] - 0.02, thump(70, 0.25), 0.6)
L = list(np.linspace(B["s03"] + 0.35, B["ten"], 8)) + list(np.linspace(B["ten"] + 0.08, B["fifty"], 40))
for s in L:
    pop_(s, 0.16)
whirr = bandpass(rng.normal(0, 1, int((B["plane"] - B["fifty"]) * SR)), 200, 1800)
whirr *= (0.5 + 0.5 * np.sin(np.arange(len(whirr)) / SR * 2 * np.pi * 25)) * np.minimum(1, np.arange(len(whirr)) / SR / 0.3) * np.minimum(1, (len(whirr) / SR - np.arange(len(whirr)) / SR) / 0.4)
at(B["fifty"], whirr / np.abs(whirr).max(), 0.12)
# the plane
noise(B["plane"] - 1.0, 3.4, 60, 700, 0.35)
# LeBron goes up
m = int((B["stuck"] - B["block"]) * SR); tt = np.arange(m) / SR
at(B["block"] + 0.4, np.sin(2 * np.pi * np.cumsum(300 + 900 * tt / tt[-1]) / SR) * np.minimum(1, tt / 0.1) * np.minimum(1, (tt[-1] - tt) / 0.2), 0.08)
for k in range(6):
    at(B["ladder"] + 0.2 + k * 0.11, thump(rng.uniform(500, 900), 0.03), 0.12)
# the goose + the whistle
for k in range(3):
    honk1(B["s05"] + 0.6 + 0.5 * k, 1.0, 0.3, 0.18)
m = int(0.9 * SR); tt = np.arange(m) / SR
at(B["blows"] + 0.1, np.sin(2 * np.pi * (3000 + 150 * np.sin(2 * np.pi * 40 * tt)) * tt) * np.minimum(1, tt / 0.02) * np.minimum(1, (0.9 - tt) / 0.05), 0.2)
# 600 balls coming down: falling whistles then the hail of bounces
for k in range(10):
    m = int(3.4 * SR); tt = np.arange(m) / SR; f0 = rng.uniform(1400, 2200)
    at(B["tw"] + 0.2 + rng.uniform(0, 0.6), np.sin(2 * np.pi * np.cumsum(f0 - 900 * tt / 3.4) / SR) * np.minimum(1, tt / 0.3) * np.minimum(1, (3.4 - tt) / 0.2), 0.012)
for k in range(260):
    bounce(B["tw"] + 3.5 + rng.gamma(2.0, 0.9), rng.uniform(0.04, 0.14), rng.uniform(140, 260))
at(B["tw"] + 3.7, thump(55, 0.3), 0.8)                 # LeBron lands
for k in range(5):
    at(B["cars"] + k * 0.05, thump(220, 0.05), 0.3); noise(B["cars"] + k * 0.05, 0.15, 700, 5000, 0.12, 0.001, 0.04)
m = int(1.6 * SR); tt = np.arange(m) / SR
at(B["cars"] + 0.1, np.sign(np.sin(2 * np.pi * (700 + 300 * (np.sin(2 * np.pi * 3 * tt) > 0)) * tt)) * 0.5 * np.minimum(1, (1.6 - tt) / 0.2), 0.04)
for k in range(4):
    at(B["roofs"] + k * 0.06, thump(160, 0.06), 0.3)
at(B["goose"] + 0.12, thump(300, 0.05), 0.8); bounce(B["goose"] + 0.13, 0.4, 320)
honk1(B["goose"] + 0.25, 0.8, 0.5, 0.3)
roar = bandpass(rng.normal(0, 1, int(3 * SR)), 300, 3500); roar *= np.minimum(1, np.arange(len(roar)) / SR / 0.1) * np.exp(-np.arange(len(roar)) / SR / 1.4)
at(B["final"] + 0.1, roar / np.abs(roar).max(), 0.15)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
