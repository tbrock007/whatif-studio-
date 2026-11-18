import numpy as np, soundfile as sf, json, os, math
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




def beep(t0, gain=0.05):
    tone(t0, 2300, 0.09, gain); tone(t0 + 0.13, 2300, 0.09, gain)


def crowd_roar(t0, dur, gain):
    noise(t0, dur, 300, 2500, gain, 0.3)
    for k in range(int(dur * 6)):
        m = int(0.25 * SR); tt = np.arange(m) / SR; f = rng.uniform(300, 700)
        at(t0 + rng.uniform(0, dur), np.sin(2 * np.pi * f * tt * (1 + 0.3 * tt)) * np.sin(np.pi * tt / 0.25) * 0.5, gain * 0.25)


def kaching(t0, gain=0.12):
    noise(t0, 0.08, 2000, 8000, gain * 0.6, 0.001, 0.03)
    for k, f in enumerate([2093, 2637, 3136, 4186]):
        tone(t0 + 0.08 + 0.05 * k, f, 0.5, gain * 0.35)


# street bed + a lazy elevator-music hook (semi-genius explainer vibe)
city = lowpass(rng.normal(0, 1, n), 400); city /= np.abs(city).max()
out += city * 0.05
for k, f in enumerate([392, 494, 587, 494, 392, 330]):
    tone(0.3 + 0.32 * k, f, 0.3, 0.03)
for k in range(10):                                                        # drumming fingers on the wheel
    at(0.6 + 0.24 * k, thump(260, 0.03), 0.12)
# engine: rises with the speed profile
A_GO, V90, DEC, V35 = 20.0, 40.0, 33.0, 15.6
T_GO = B["floor"] + 0.1; T_STOP1 = B["red"] + 1.15; MONT = [B["r1"], B["r2"], B["r3"]]; T_CRUISE = B["s04"] + 1.1; T_PULL = B["flashing"]


def spd(t):
    if t < T_GO:
        return 0.0
    if t < T_STOP1 - V90 / DEC:
        return min(V90, A_GO * (t - T_GO))
    if t < T_STOP1:
        return V90 - DEC * (t - (T_STOP1 - V90 / DEC))
    for tm in MONT:
        if tm - 0.35 <= t < tm:
            return DEC * (tm - t)
    if t < T_CRUISE:
        return 0.0
    v = min(V35, 8.0 * (t - T_CRUISE))
    if t >= T_PULL:
        v = max(0.0, V35 * (1 - (t - T_PULL) / 1.6))
    return v


sp = np.array([spd(x) for x in T[::480]]); sp = np.interp(T, T[::480], sp)
f = 45 + sp * 4.5
eng = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sign(np.sin(2 * np.pi * np.cumsum(f * 2) / SR))
out += lowpass(eng, 900) * (0.03 + 0.05 * sp / V90) * (T < B["window"])
at(T_GO, whoosh(0.8, 300, 3000), 0.3)
for tb in [T_STOP1 - V90 / DEC] + [tm - 0.35 for tm in MONT]:           # tire screeches
    m = int(0.6 * SR); tt = np.arange(m) / SR
    at(tb, bandpass(rng.normal(0, 1, m), 1800, 4200) * np.sin(np.pi * tt / 0.6) + np.sin(2 * np.pi * 2600 * tt) * 0.3 * np.sin(np.pi * tt / 0.6), 0.12)
for k in ("r1", "r2", "r3"):
    tone(B[k], 220, 0.25, 0.06, "sq")                                       # wrong-buzzer on each red
for k in ("g1", "g2"):
    tone(B[k], 880, 0.12, 0.04); tone(B[k] + 0.12, 1320, 0.25, 0.04)          # ding on each green
# siren
m = int((B["window"] - B["cop"]) * SR); tt = np.arange(m) / SR
at(B["cop"], np.sin(2 * np.pi * np.cumsum(700 + 300 * np.sign(np.sin(2 * np.pi * 2.5 * tt))) / SR) * np.minimum(1, tt / 0.2) * np.minimum(1, (m / SR - tt) / 0.3), 0.04)
honk1(B["goose"] + 0.1, 1.0, 0.3)
noise(B["ticket"], 0.35, 2000, 7000, 0.08, 0.01)                           # ripping the ticket off the pad
for k, fr in enumerate([392, 370, 349, 330]):                               # sad trombone
    tone(B["fast"] + 0.5 + 0.4 * k, fr, 0.4 if k < 3 else 1.1, 0.045, "saw")
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
