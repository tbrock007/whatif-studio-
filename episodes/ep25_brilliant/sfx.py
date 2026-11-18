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


# bed: birdsong + a breezy little golf-telecast hook
air = lowpass(rng.normal(0, 1, n), 300); air /= np.abs(air).max(); out += air * 0.03
for k in range(40):
    t0 = rng.uniform(0.2, DUR - 1); m = int(0.12 * SR); tt = np.arange(m) / SR
    f = rng.uniform(2800, 4200); at(t0, np.sin(2 * np.pi * (f + 900 * np.sin(2 * np.pi * 18 * tt)) * tt) * np.sin(np.pi * tt / 0.12), 0.025)
for k, f in enumerate([523, 659, 784, 659, 698, 880]):
    tone(0.3 + 0.38 * k, f, 0.34, 0.03)
# s01: swing, snap
at(B["swing"] + 0.2, whoosh(0.5, 300, 2000), 0.12)
at(B["snap"] - 0.15, whoosh(0.18, 600, 4000), 0.25)
noise(B["snap"], 0.12, 1500, 9000, 0.4, 0.001, 0.03); at(B["snap"], thump(180, 0.04), 0.4)
at(B["snap"] + 0.1, whoosh(0.9, 800, 5000), 0.08)
# s02: the goose, THWACK, ball whistle
honk1(B["grabs"] + 0.05, 1.1, 0.3); honk1(B["grabs"] + 0.4, 1.25, 0.25)
honk1(B["uses"] + 0.1, 1.15, 0.2)
at(B["hit"] - 0.2, whoosh(0.22, 500, 4000), 0.3)
punch(B["hit"], 1.1); honk1(B["hit"] + 0.02, 1.45, 0.35)
m = int(1.4 * SR); tt = np.arange(m) / SR
at(B["hit"] + 0.1, np.sin(2 * np.pi * np.cumsum(2400 - 900 * tt) / SR) * np.exp(-tt / 0.6), 0.04)
# FUCKING BRILLIANT x4: sting + golf clap
for f, fb_ in [(B["fb1"], B["fb1b"]), (B["fb2"], B["fb2b"]), (B["fb3"], B["fb3b"]), (B["fb4"], B["fb4b"])]:
    at(f, thump(60, 0.15), 0.5); sting(fb_); golf_clap(fb_ + 0.1, 1.2, 0.16); at(fb_, thump(55, 0.2), 0.6)
# s03: splash, slurp, gulp
noise(B["splash"], 0.9, 200, 3000, 0.35, 0.005, 0.25); at(B["splash"], thump(70, 0.12), 0.5)
at(B["straw"], pop_(0) if False else thump(300, 0.03), 0.2)
slurp(B["drinks"], B["drained"] - B["drinks"], 0.14)
for k in range(3):
    at(B["drained"] + 0.05 + 0.18 * k, thump(110 - 10 * k, 0.08), 0.35)
# s04: pee into the tank, fuel ding, engine + rocket
noise(B["pisses"] + 0.3, B["gas"] - B["pisses"] - 0.3, 1500, 6000, 0.05, 0.1)
tone(B["gas"] + 0.6, 1568, 0.18, 0.06); tone(B["gas"] + 0.76, 2093, 0.4, 0.06)
sp = np.clip((T - B["go"]) * 1.67, 0, 1) * (T < B["launch"] + 0.1)
f = 50 + sp * 160
eng = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sign(np.sin(2 * np.pi * np.cumsum(f * 2) / SR))
out += lowpass(eng, 1200) * (0.06 * sp)
roar = lowpass(rng.normal(0, 1, n), 900); roar /= np.abs(roar).max()
out += roar * 0.12 * np.clip((T - B["go"]) * 3, 0, 1) * (T < B["land"])
at(B["go"], whoosh(0.8, 200, 3000), 0.35); at(B["go"], thump(50, 0.3), 0.6)
# s05: brakes squeak (useless), launch, falling whistle, crash
for k in range(4):
    tone(B["brakes"] + 0.15 + 0.25 * k, 1900 + 100 * k, 0.12, 0.03)
at(B["launch"], thump(90, 0.12), 0.5)
m = int((B["land"] - B["family"]) * SR); tt = np.arange(m) / SR
at(B["family"], np.sin(2 * np.pi * np.cumsum(1800 - 1300 * tt / (m / SR)) / SR) * np.minimum(1, tt / 0.1), 0.05)
at(B["land"], thump(45, 0.35), 1.0); noise(B["land"], 1.0, 200, 4000, 0.4, 0.002, 0.3); shatter(B["land"] + 0.05, 0.08)
# s06: ghost wooo, bags pop
for k in range(4):
    m = int(1.4 * SR); tt = np.arange(m) / SR
    f = (330 + 60 * k) * (1 + 0.08 * np.sin(2 * np.pi * 5 * tt)) * (1 + 0.2 * tt)
    at(B["s06"] + 0.35 * k, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 1.4), 0.035)
for k in range(4):
    pop_(B["hires"] + 0.18 * k, 0.2)
kaching(B["free"] + 0.1, 0.1)
# s07: putt tap, roll, cup rattle, honk, beating
at(B["putt"], thump(900, 0.02), 0.25)
noise(B["putt"] + 0.1, B["cup"] - B["putt"] - 0.1, 200, 900, 0.03, 0.05)
for k in range(3):
    at(B["cup"] + 0.05 * k, thump(1200 - 200 * k, 0.03), 0.2)
golf_clap(B["cup"] + 0.15, 0.6, 0.14)
honk1(B["wakes"] + 0.1, 0.9, 0.45); honk1(B["wakes"] + 0.45, 0.85, 0.45)
for j in range(8):
    punch(B["beats"] + 0.1 + j * 0.26, 0.6)
    if j % 2:
        honk1(B["beats"] + 0.2 + j * 0.26, 1.2 + 0.05 * j, 0.22)
honk1(B["fb5"] + 0.6, 1.0, 0.3)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
