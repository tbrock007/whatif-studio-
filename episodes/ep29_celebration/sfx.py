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


moon = (T >= B["moon"]) & (T < B["s07"])
crowd = lowpass(rng.normal(0, 1, n), 700); crowd /= np.abs(crowd).max()
out += crowd * 0.08 * (~moon)
for k, f in enumerate([392, 523, 659, 784, 659, 784]):
    tone(0.3 + 0.36 * k, f, 0.32, 0.035, "saw")
for k in ("td1", "s02", "s03", "s04", "s05", "s06"):                 # every touchdown: crowd pop
    pop = lowpass(rng.normal(0, 1, int(1.4 * SR)), 1500); pop /= np.abs(pop).max()
    at(B[k], pop * np.exp(-np.arange(len(pop)) / SR / 0.6), 0.2)
for k in ("flag1", "flag2", "flag3", "flag5"):
    whistle(B[k] + 0.35)
at(B["spike"], thump(120, 0.05), 0.8)
# flip
at(B["flip"], whoosh(0.8, 300, 3000), 0.3); at(B["flip"] + 0.85, thump(90, 0.08), 0.8)
# motorcycle: rev, engine, jump, land
noise(B["moto"], 0.6, 80, 600, 0.3, 0.01, 0.3)
eng = np.sign(np.sin(2 * np.pi * np.cumsum(np.full(int(4.0 * SR), 1.0) * (55 + 25 * np.sin(np.arange(int(4.0 * SR)) / SR * 3))) / SR))
at(B["moto"] + 0.6, lowpass(eng, 900) * 0.6, 0.12)
at(B["jump"] + 1.05, thump(70, 0.15), 0.9)
for f in (B["hfs1"], B["wtf"], B["fine"], B["exc"]):
    at(f, thump(60, 0.15), 0.5); airhorn(f + 0.05)
# truck: engine roar + crunches + splash
truck = lowpass(rng.normal(0, 1, int(6.5 * SR)), 300); truck /= np.abs(truck).max()
at(B["s04"] + 0.3, truck * np.minimum(1, np.arange(len(truck)) / SR / 0.5), 0.25)
for k in ("crush", "kicker"):
    at(B[k], thump(50, 0.25), 1.0); noise(B[k], 0.4, 200, 4000, 0.45, 0.002, 0.15)
noise(B["cooler"], 0.7, 150, 2500, 0.4, 0.003, 0.3)
# cannon
at(B["fires"], thump(40, 0.6), 1.0); noise(B["fires"], 0.8, 60, 2000, 0.6, 0.002, 0.4)
at(B["fires"] + 0.05, whoosh(0.55, 400, 4000), 0.35)
noise(B["fires"] + 0.6, 1.2, 1500, 9000, 0.45, 0.002, 0.5); at(B["fires"] + 0.6, thump(60, 0.3), 0.9)
# rocket
for j in range(5):
    noise(B["builds"] + 0.2 * j, 0.1, 2000, 7000, 0.1, 0.002, 0.05)
roar = lowpass(rng.normal(0, 1, int(1.4 * SR)), 500); roar /= np.abs(roar).max()
at(B["launch"], roar * np.minimum(1, np.arange(len(roar)) / SR / 0.2), 0.7)
at(B["moonspike"], thump(100, 0.06), 0.4)
# goose
honk1(B["honk"], 1.0, 0.45)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
