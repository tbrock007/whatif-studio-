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


T_JUKE = B["juke"] + 0.25
T_FRONT = B["straight"] + 0.3
T_ARCH = T_FRONT + 0.75 + 0.1


def tone(t0, f, dur, gain, kind="saw"):
    m = int(dur * SR); tt = np.arange(m) / SR
    ph = f * tt
    s = (2 * (ph % 1) - 1) if kind == "saw" else (np.sign(np.sin(2 * np.pi * ph)) if kind == "sq" else np.sin(2 * np.pi * ph))
    at(t0, s * np.minimum(1, tt / 0.01) * np.minimum(1, (dur - tt) / 0.04), gain)


def shatter(t0, gain):
    noise(t0, 0.9, 2500, 12000, gain, 0.001, 0.25)
    at(t0, thump(110, 0.1), gain * 1.5)
    for k in range(26):
        f = rng.uniform(3000, 7500); m = int(0.12 * SR); tt = np.arange(m) / SR
        at(t0 + rng.uniform(0.05, 1.1), np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.03), gain * 0.25)


# city bed: traffic hiss everywhere; jet whine at the airport
bed = bandpass(rng.normal(0, 1, n), 200, 1800); bed /= np.abs(bed).max()
out += bed * (0.035 + 0.03 * (T > B["s05"]))
# engine: low saw, revs with the beats he floors it
rpm = np.full(n, 0.0)
on = (T > B["s03"]) & (T < B["rings"])
rpm[on] = 55 + 30 * np.clip((T[on] - B["s03"]) / 1.5, 0, 1)
rpm[(T > B["drill"]) & (T < B["s06"] + 1.2)] = 95
ph = np.cumsum(rpm) / SR
eng = (2 * (ph % 1) - 1) + 0.5 * np.sin(2 * np.pi * ph * 2)
out += lowpass(eng, 900) * 0.05 * on
# the pickup: brakes squeak, car door-ish thunk
noise(B["pulls"] - 0.1, 0.35, 2500, 5000, 0.05, 0.02, 0.2)
# the snap and the throw
at(B["snap"], thump(120, 0.06), 0.5); whistle(B["snap"] - 0.35, 0.08)
at(B["launch"] + 0.4, whoosh(0.9, 200, 2500), 0.45)
at(B["truck"] + 0.1, thump(75, 0.18), 0.8); noise(B["truck"] + 0.1, 0.3, 300, 2500, 0.2, 0.002, 0.1)
# OMAHA: little air horn blips
for t0 in (B["omaha"], B["omaha2"]):
    tone(t0, 440, 0.18, 0.06, "sq"); tone(t0 + 0.2, 440, 0.25, 0.06, "sq")
# red light: everybody honks
for k in range(4):
    tone(B["red"] + 0.1 + 0.25 * k, [392, 349, 415, 370][k], 0.3, 0.04, "sq")
# the juke: bus air horn + a long tire screech
tone(T_JUKE - 0.75, 155, 0.9, 0.09, "saw"); tone(T_JUKE - 0.75, 196, 0.9, 0.07, "saw")
m = int(1.3 * SR); tt = np.arange(m) / SR
scr = np.sin(2 * np.pi * (1900 + 300 * np.sin(2 * np.pi * 7 * tt)) * tt) * 0.5 + bandpass(rng.normal(0, 1, m), 1500, 4500)
at(T_JUKE - 0.55, scr / np.abs(scr).max() * np.minimum(1, tt / 0.05) * np.minimum(1, (1.3 - tt) / 0.2), 0.16)
# the phone spike
at(B["dash"] - 0.05, thump(95, 0.12), 0.9); shatter(B["dash"] - 0.05, 0.12)
# 2:00 - stadium horn
tone(B["drill"], 233, 0.8, 0.06, "saw"); tone(B["drill"], 294, 0.8, 0.05, "saw")
# the terminal glass, security, the back glass
shatter(T_FRONT, 0.3)
for k in range(3):
    tone(T_ARCH - 0.3 + 0.15 * k, 1800, 0.1, 0.05, "sq")              # metal detector
at(T_ARCH, thump(180, 0.1), 0.7); noise(T_ARCH, 0.4, 800, 5000, 0.15, 0.002, 0.15)
whistle(T_ARCH + 0.2, 0.1)
shatter(T_ARCH + 0.65, 0.18)
# runway: jet whine
m = int((B["rings"] + 3.0 - B["runway"]) * SR); tt = np.arange(m) / SR
jet = bandpass(rng.normal(0, 1, m), 1200, 6000) * 0.4 + np.sin(2 * np.pi * 3100 * tt) * 0.15
at(B["runway"], jet * np.minimum(1, tt / 1.0), 0.05)
# one second left: buzzer-beater tick, TOUCHDOWN: air horn + crowd
for k in range(3):
    tone(B["left"] - 0.6 + 0.3 * k, 1000, 0.06, 0.05, "sq")
tone(B["td"], 349, 1.0, 0.08, "saw"); tone(B["td"], 440, 1.0, 0.07, "saw"); tone(B["td"], 523, 1.0, 0.06, "saw")
cheer = bandpass(rng.normal(0, 1, int(2.5 * SR)), 300, 3500); cheer /= np.abs(cheer).max()
at(B["td"] + 0.05, cheer * np.exp(-np.arange(len(cheer)) / SR / 1.0), 0.15)
# the pilot: dramatic sting, honks
m = int(1.8 * SR); tt = np.arange(m) / SR
sting = sum(np.sin(2 * np.pi * f * tt) for f in (110, 130.8, 164.8, 220))
at(B["goose"] - 0.05, sting / 4 * np.exp(-tt / 0.8), 0.3); at(B["goose"] - 0.05, thump(55, 0.5), 0.8)
honk1(B["goose"] + 0.05, 0.85, 0.4, 0.32); honk1(B["goose"] + 0.45, 0.85, 0.35, 0.28)
# one star: app ding, then the goose honks it in
m = int(0.5 * SR); tt = np.arange(m) / SR
at(B["onestar"] + 0.3, (np.sin(2 * np.pi * 1320 * tt) + 0.5 * np.sin(2 * np.pi * 1980 * tt)) * np.exp(-tt / 0.15), 0.08)
honk1(B["onestar"] + 0.3, 0.75, 0.5, 0.4)
# seven rings, one star: jet takeoff roar + sad trombone
m = int(3.0 * SR); tt = np.arange(m) / SR
roar = lowpass(rng.normal(0, 1, m), 900); roar /= np.abs(roar).max()
at(B["rings"], roar * np.minimum(1, tt / 0.8) * np.minimum(1, (3.0 - tt) / 0.6), 0.22)
for k, (f, d) in enumerate([(233, 0.35), (220, 0.35), (208, 0.35), (196, 1.0)]):
    m = int(d * SR); tt = np.arange(m) / SR
    fv = f * (1 + 0.02 * np.sin(2 * np.pi * 6 * tt)) if k == 3 else f
    s = np.sin(2 * np.pi * np.cumsum(np.full(m, 1.0) * fv) / SR)
    at(B["rings"] + 1.4 + 0.38 * k, bandpass(np.sign(s) * 0.5 + s, 150, 2500) * np.minimum(1, tt / 0.03) * np.minimum(1, (d - tt) / 0.08), 0.07)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
