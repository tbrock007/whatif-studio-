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


# crowd bed all the way, swelling in the stretch
crowd = bandpass(rng.normal(0, 1, n), 250, 2400); crowd /= np.abs(crowd).max()
swell = 0.04 + 0.05 * ((T > B["ride"]) & (T < B["s05"])) + 0.07 * (T > B["wins"])
out += crowd * swell
# call to the post: a little bugle
for k, (f, d) in enumerate([(392, 0.18), (523, 0.18), (659, 0.18), (784, 0.35), (659, 0.18), (784, 0.5)]):
    m = int(d * SR); tt = np.arange(m) / SR
    sig = np.sign(np.sin(2 * np.pi * f * tt)) * 0.3 + np.sin(2 * np.pi * f * tt)
    at(0.25 + sum(x[1] for x in [(392, 0.18), (523, 0.18), (659, 0.18), (784, 0.35), (659, 0.18), (784, 0.5)][:k]), bandpass(sig, 300, 4000) * np.minimum(1, tt / 0.02) * np.minimum(1, (d - tt) / 0.04), 0.07)
# the bell + the gate clang
m = int(1.0 * SR); tt = np.arange(m) / SR
at(B["open"] - 0.05, (np.sin(2 * np.pi * 1500 * tt) + 0.5 * np.sin(2 * np.pi * 2300 * tt)) * np.exp(-tt / 0.35) * (1 + np.sign(np.sin(2 * np.pi * 18 * tt))) * 0.5, 0.12)
at(B["open"], thump(140, 0.08), 0.6); noise(B["open"], 0.3, 600, 4000, 0.2, 0.001, 0.08)
# hooves: thunder while the field is on screen
def hooves(t0, t1, gain, rate=9.0 / (2 * np.pi) * 4):
    s = t0
    while s < t1:
        at(s, thump(rng.uniform(70, 110), 0.05), gain * rng.uniform(0.6, 1.0))
        s += 1.0 / rate * rng.uniform(0.6, 1.1)
hooves(B["burst"], B["shaqs"], 0.35)
hooves(B["passing"], B["s04"], 0.3)
hooves(B["laugh"] - 1.0, B["last"] + 1.0, 0.4)
# the pony: a sad little whinny, the step, lying down
def whinny(t0, gain=0.15, f0=700):
    m = int(0.8 * SR); tt = np.arange(m) / SR
    f = f0 + 250 * np.sin(2 * np.pi * 9 * tt) * np.exp(-tt / 0.5) - 200 * tt
    at(t0, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, tt / 0.03) * np.minimum(1, (0.8 - tt) / 0.15), gain)
at(B["step"] + 0.3, thump(160, 0.05), 0.3)
whinny(B["lie"] - 0.2, 0.12, 520)
at(B["lie"] + 0.3, thump(80, 0.15), 0.5)
whinny(B["fat"] + 2.4, 0.11, 380)                # the pony, flattened
# Shaq running with it: big footsteps
s = B["run"]
while s < B["s04"]:
    at(s, thump(65, 0.1), 0.45); s += 0.23
# the stretch: pony legs a blur, then it gives out
s = B["ride"]
while s < B["gives"]:
    at(s, thump(150, 0.03), 0.18); s += 0.09
whinny(B["gives"] - 0.1, 0.16, 820)
at(B["gives"] + 0.35, thump(70, 0.25), 0.8); noise(B["gives"] + 0.35, 0.7, 200, 2500, 0.25, 0.005, 0.25)
# the goose: wingbeats, honks, the photo, the roar
s = B["nowhere"] + 0.5
while s < B["wins"] + 1.5:
    noise(s, 0.12, 150, 1200, 0.1 * min(1.0, (s - B["nowhere"]) / 2.5), 0.005, 0.05); s += 0.42
for k in range(3):
    honk1(B["goose"] + 0.3 + 0.55 * k, 0.75, 0.35, 0.3)
honk1(B["wins"] + 0.05, 0.7, 0.5, 0.45)
at(B["wins"], thump(1200, 0.01), 0.4); noise(B["wins"], 0.08, 2000, 9000, 0.25, 0.001, 0.02)
roar = bandpass(rng.normal(0, 1, int(3 * SR)), 300, 3500); roar *= np.minimum(1, np.arange(len(roar)) / SR / 0.1) * np.exp(-np.arange(len(roar)) / SR / 1.6)
at(B["wins"] + 0.1, roar / np.abs(roar).max(), 0.22)
# STAR GOOSE: riser out of the sun, choir hit on his name, low whoosh over Shaq, fireworks
n = int((B["goose"] - B["nowhere"]) * SR); tt = np.arange(n) / SR
f = 200 + 900 * (tt / tt[-1]) ** 2
riser = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + bandpass(rng.normal(0, 1, n), 800, 6000) * 0.6
at(B["nowhere"], riser * (tt / tt[-1]) ** 1.5 * np.minimum(1, (tt[-1] - tt) / 0.05), 0.16)
m = int(3.2 * SR); tt = np.arange(m) / SR
chord = sum(np.sin(2 * np.pi * fr * tt) + 0.4 * np.sin(4 * np.pi * fr * tt) for fr in (130.8, 196.0, 261.6, 329.6, 392.0))
at(B["goose"], chord / 6 * np.minimum(1, tt / 0.02) * np.exp(-tt / 1.4), 0.3)
at(B["goose"], thump(55, 0.6), 0.9)
T_PASS = B["over"] + 0.85
at(T_PASS - 0.35, whoosh(0.8, 120, 1500), 0.7)
at(T_PASS, thump(60, 0.3), 0.6)
for dt in (0.15, 0.5, 0.85, 1.25, 1.7, 2.2):
    tb = B["wins"] + dt
    at(tb, thump(90, 0.12), 0.5); noise(tb, 0.05, 1500, 8000, 0.25, 0.001, 0.03)
    noise(tb + 0.15, 0.9, 3000, 10000, 0.07, 0.01, 0.5)                    # crackle tail
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
