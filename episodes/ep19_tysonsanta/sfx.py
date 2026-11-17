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


T_HIT = B["punch"] + 0.1
T_HOUSE = T_HIT + 1.05
PT = [B["p1"], B["p2"], B["p3"], B["bing"], B["bang"], B["boom"]]
T_UP = B["massive"] + 0.55


def tone(t0, f, dur, gain, kind="sin"):
    m = int(dur * SR); tt = np.arange(m) / SR
    ph = f * tt
    s = (2 * (ph % 1) - 1) if kind == "saw" else (np.sign(np.sin(2 * np.pi * ph)) if kind == "sq" else np.sin(2 * np.pi * ph))
    at(t0, s * np.minimum(1, tt / 0.01) * np.minimum(1, (dur - tt) / 0.04), gain)


def punch(t0, big=1.0):
    at(t0 - 0.12, whoosh(0.16, 600, 3500), 0.25 * big)
    at(t0, thump(70, 0.12), 0.9 * big)
    noise(t0, 0.08, 1500, 6000, 0.25 * big, 0.001, 0.03)


def shatter(t0, gain):
    noise(t0, 0.9, 2500, 12000, gain, 0.001, 0.25)
    at(t0, thump(110, 0.1), gain * 1.5)
    for k in range(24):
        f = rng.uniform(3000, 7500); m = int(0.12 * SR); tt = np.arange(m) / SR
        at(t0 + rng.uniform(0.05, 1.0), np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.03), gain * 0.25)


def bells(t0, dur, gain):
    """sleigh bells: a jingly shimmer of short high pings"""
    k = 0
    while k * 0.07 < dur:
        f = rng.uniform(4200, 7200); m = int(0.09 * SR); tt = np.arange(m) / SR
        at(t0 + k * 0.07 + rng.uniform(0, 0.03), (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.5 * tt)) * np.exp(-tt / 0.025), gain)
        k += 1


# mall bed: shopper murmur + a soft chime pad (indoors), wind on the roof
bed = bandpass(rng.normal(0, 1, n), 250, 1600); bed /= np.abs(bed).max()
inside = (T < B["s05"]).astype(float)
out += bed * (0.04 * inside + 0.025 * (1 - inside))
wind = lowpass(rng.normal(0, 1, n), 500); wind /= np.abs(wind).max()
out += wind * 0.05 * (1 - inside)
for k, f in enumerate([523, 659, 784, 659, 587, 523, 659, 784]):           # a gentle mall-music chime under the hook
    tone(0.4 + k * 0.9, f, 0.8, 0.018); tone(0.4 + k * 0.9, f / 2, 0.8, 0.012)
# photo: camera click + flash whine
noise(B["picture"] + 0.4, 0.05, 2000, 8000, 0.12, 0.001, 0.02)
# the cross
punch(T_HIT, 1.3)
at(T_HOUSE, thump(60, 0.25), 1.0); noise(T_HOUSE, 1.2, 200, 3000, 0.35, 0.002, 0.4)        # gingerbread crunch
for k in range(18):
    at(T_HOUSE + rng.uniform(0.2, 1.6), thump(rng.uniform(120, 220), 0.05), 0.25)
# kids scream: wobbly high bands
for k in range(4):
    m = int(1.6 * SR); tt = np.arange(m) / SR
    f = 900 + 250 * k + 120 * np.sin(2 * np.pi * (5 + k) * tt)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * bandpass(rng.normal(0, 1, m), 1500, 5000)
    at(B["kids"] - 0.2 + 0.15 * k, s * np.minimum(1, tt / 0.1) * np.minimum(1, (1.6 - tt) / 0.4), 0.035)
# the elves: video-game punches with a blip each
for k, tp in enumerate(PT):
    punch(tp, 1.0 if k < 5 else 1.4)
    tone(tp + 0.02, [660, 740, 830, 990, 1180, 1320][k], 0.09, 0.05, "sq")
tone(PT[5] + 0.25, 1320, 0.12, 0.05, "sq"); tone(PT[5] + 0.38, 1760, 0.3, 0.05, "sq")      # K.O. jingle
# whistle, reindeer, fence, sleigh bells, skylight
m = int(0.9 * SR); tt = np.arange(m) / SR
at(B["whistle"], np.sin(2 * np.pi * np.cumsum(2400 + 900 * np.minimum(1, tt / 0.3)) / SR) * np.minimum(1, tt / 0.02) * np.minimum(1, (0.9 - tt) / 0.1), 0.12)
for k in range(10):
    at(B["bust"] + 0.03 * k, thump(160 + 20 * k, 0.05), 0.35)
noise(B["bust"], 0.5, 400, 4000, 0.2, 0.002, 0.15)
for k in range(28):
    at(B["bust"] + 0.4 + k * 0.12, thump(140, 0.04), 0.2)                                    # hooves on tile
bells(B["bust"], B["s06"] + 1.0 - B["bust"], 0.03)
bells(B["flies"], 4.5, 0.035)
at(B["blast"], whoosh(1.2, 150, 2500), 0.5)
shatter(B["skylight"] - 0.15, 0.3)
# the roof: leap, the uppercut, the landing
at(B["leap"], whoosh(0.5, 300, 3000), 0.3)
punch(T_UP, 1.6)
at(B["cold"], thump(55, 0.3), 1.0)
for k in range(3):
    m = int(0.3 * SR); tt = np.arange(m) / SR
    at(B["cold"] + 0.3 + 0.35 * k, np.sin(2 * np.pi * (2600 + 400 * np.sin(2 * np.pi * 9 * tt)) * tt) * np.exp(-tt / 0.12), 0.03)   # tweety birds
# the count: a honk on each number, then the bell
for k in ("eight", "nine", "ten"):
    honk1(B[k] + 0.02, 1.0, 0.32)
for k in range(3):
    tone(B["done"] + 0.18 * k, 1200, 0.5, 0.06)
# Jingle Bells, honked (public domain melody): E E E, E E E, E G C D E
mel = [(1.0, 0.25), (1.0, 0.25), (1.0, 0.5), (1.0, 0.25), (1.0, 0.25), (1.0, 0.5), (1.0, 0.25), (1.19, 0.25), (0.75, 0.35), (0.84, 0.15), (1.0, 0.8)]
tm = B["flies"] + 0.05
for p, d in mel:
    honk1(tm, p, 0.3, min(0.28, d * 0.9)); tm += d
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
