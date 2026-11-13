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


def tone(freq, dur, d=0.25):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(4 * np.pi * freq * t)) * env(n, 0.003, d)


def clink():
    n = int(0.25 * SR); t = np.arange(n) / SR
    fs = rng.uniform(1800, 3200)
    return sum(np.sin(2 * np.pi * fs * k * t) / k for k in (1, 2.76, 5.4)) * env(n, 0.001, 0.05)



n = len(out); T = np.arange(n) / SR
# stadium crowd bed with big reactions
crowd = bandpass(rng.normal(0, 1, n), 250, 2400); crowd /= np.abs(crowd).max()
e = np.full(n, 0.07)
def swell(t0, amp, rise=0.3, decay=2.0):
    return amp * np.clip((T - t0) / rise, 0, 1) * np.exp(-np.clip(T - t0 - rise, 0, None) / decay)
def ooh(t0, amp, w=0.6):
    return amp * np.exp(-((T - t0) / w) ** 2)
e += swell(28.6, 0.45) + swell(31.3, 0.35) + ooh(40.3, 0.3) + swell(47.0, 0.25) + swell(58.6, 0.35, 0.3, 3.0) + ooh(74.5, 0.35) + swell(76.0, 0.4) + swell(79.7, 0.6, 0.3, 3.0)
e *= np.where((T > 82.0) & (T < 92.8), 0.45, 1.0)   # deflated Dallas crowd at the end
out += crowd * (0.75 + 0.25 * np.sin(T * 0.7)) * e


def blower(t0, t1, gain=0.22, suck=False):
    """2-stroke leaf blower: buzzy engine + rushing air"""
    m = int((t1 - t0) * SR); tt = np.arange(m) / SR
    f = 110 + 10 * np.sin(tt * 3)
    eng = np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + np.sin(2 * np.pi * 2 * f * tt) * 0.3
    eng = lowpass(eng, 2200)
    air = bandpass(rng.normal(0, 1, m), 600 if not suck else 200, 7000 if not suck else 2500); air /= np.abs(air).max()
    env_ = np.minimum(1, tt / 0.15) * np.minimum(1, (t1 - t0 - tt) / 0.2)
    at(t0, (eng * 0.6 + air * 0.8) * env_, gain)


blower(5.2, 6.3, 0.18); blower(17.6, 21.0, 0.2); blower(27.3, 30.5, 0.22); blower(39.3, 41.5, 0.22)
blower(58.45, 64.5, 0.25, suck=True); blower(75.2, 78.0, 0.24); blower(88.7, 90.6, 0.15)
# switch click
at(57.4, tone(3000, 0.03, 0.01), 0.3); at(58.4, tone(2000, 0.04, 0.02), 0.3)
# snaps, throw, handoff, kick
for tt in (23.0, 37.4, 71.1):
    at(tt, thump(120, 0.05), 0.4)
at(27.3, whoosh(0.4, 800, 5000), 0.3); at(38.0, thump(90, 0.06), 0.35); at(72.2, thump(70, 0.12), 0.8)
# ball veering into the stands + catch
at(28.5, whoosh(1.4, 500, 4000), 0.35); at(30.3, thump(140, 0.06), 0.4)
# vacuum pops: each lineman sucked into the bag
for k in range(7):
    at(59.1 + 0.45 * k, tone(500 + 120 * k, 0.12, 0.06), 0.25)
# field goal: up, good, comes back screaming
at(72.3, whoosh(1.0, 600, 4000), 0.3); at(76.0, whoosh(3.4, 400, 3000), 0.35)
# referee whistle for the safety
m = int(0.55 * SR); t_ = np.arange(m) / SR
wh = np.sin(2 * np.pi * (3100 + 180 * np.sign(np.sin(2 * np.pi * 32 * t_))) * t_) * np.minimum(1, t_ / 0.01) * np.minimum(1, (0.55 - t_) / 0.04)
at(79.6, wh, 0.3)
# sad trombone at the very end
for k, f in enumerate((392, 370, 349, 330)):
    at(90.8 + 0.42 * k, tone(f, 0.45 if k < 3 else 1.1, 0.3 if k < 3 else 0.8), 0.14)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
