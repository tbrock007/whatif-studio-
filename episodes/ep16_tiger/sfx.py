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


# the storm: wind howl bed with gusts, rain hiss, thunder on each flash
FL = [2.5, 10.62, 19.3, 30.9, 41.4]
howl = bandpass(rng.normal(0, 1, n), 150, 900); howl /= np.abs(howl).max()
gust = 0.6 + 0.4 * np.sin(2 * np.pi * 0.23 * T) * np.sin(2 * np.pi * 0.11 * T + 1)
space = ((T >= B["planet"]) & (T < B["later"])) | ((T >= B["florida"]) & (T < B["s04"]))
out += howl * 0.13 * gust * (~space)
hiss = bandpass(rng.normal(0, 1, n), 2500, 9000); hiss /= np.abs(hiss).max()
out += hiss * 0.05 * (~space)
for f in FL:
    noise(f + 0.15, 2.2, 30, 400, 0.5, 0.01, 0.8); at(f + 0.15, thump(45, 0.6), 0.6)
# swing
at(B["impact"] - 0.2, whoosh(0.35, 400, 4000), 0.35)
m = int(0.06 * SR); tt = np.arange(m) / SR
at(B["impact"], np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt / 0.015), 0.5); at(B["impact"], thump(300, 0.03), 0.4)
at(B["grab"], whoosh(1.2, 300, 2500), 0.35)
# around the planet: a zooming whistle
m = int(2.2 * SR); tt = np.arange(m) / SR
at(B["planet"], np.sin(2 * np.pi * np.cumsum(900 + 500 * np.sin(2 * np.pi * tt / 2.2)) / SR) * np.minimum(1, tt / 0.1) * np.minimum(1, (2.2 - tt) / 0.2), 0.06)
# twenty seconds later: whistling ball incoming, then BONK
m = int(1.2 * SR); tt = np.arange(m) / SR
at(B["bonk"] - 1.2, np.sin(2 * np.pi * np.cumsum(2400 - 1400 * tt / 1.2) / SR) * np.minimum(1, tt / 0.3), 0.07)
at(B["bonk"], thump(420, 0.04), 0.9); at(B["bonk"], thump(180, 0.08), 0.5)
# umbrella pop + up and away
at(B["umb"] + 0.1, thump(250, 0.05), 0.4); noise(B["umb"] + 0.1, 0.25, 800, 4000, 0.15, 0.001, 0.08)
at(B["lift"], whoosh(1.4, 200, 2500), 0.4)
# flying cart, cow
noise(B["cart"] - 0.2, 1.4, 200, 2000, 0.2)
for k in range(3):
    at(B["cart"] + k * 0.35, thump(rng.uniform(200, 400), 0.05), 0.2)
m = int(1.0 * SR); tt = np.arange(m) / SR
at(B["cow"] + 0.1, np.sin(2 * np.pi * (180 - 60 * tt) * tt + 3 * np.sin(2 * np.pi * 5 * tt)) * np.minimum(1, tt / 0.05) * np.minimum(1, (1.0 - tt) / 0.2), 0.25)
# putt tap, the roll, the tornado roar
at(B["putt"], thump(600, 0.02), 0.35)
roar = bandpass(rng.normal(0, 1, int(((len(out) / SR) - B["s04"]) * SR)), 40, 500); roar /= np.abs(roar).max()
roar *= np.minimum(1, np.arange(len(roar)) / SR / 1.0)
at(B["s04"], roar, 0.18)
# the goose
for k in range(3):
    honk1(B["goose"] + 0.4 + 0.6 * k, 1.1, 0.35, 0.2)
honk1(B["penalty"] - 0.1, 0.9, 0.5, 0.35)
whistle(B["penalty"] + 0.05, 0.16)
# tap-in, the green ripping out
at(B["tapin"], thump(600, 0.02), 0.3)
m = int(0.25 * SR); tt = np.arange(m) / SR
at(B["tapin"] + 0.42, np.sin(2 * np.pi * 900 * tt) * np.exp(-tt / 0.05), 0.25)
noise(B["rip"], 1.2, 80, 1200, 0.4, 0.01, 0.5)
for k in range(6):
    at(B["rip"] + k * 0.08, thump(rng.uniform(90, 160), 0.06), 0.3)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
