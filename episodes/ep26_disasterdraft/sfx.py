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


# bed: stadium crowd murmur (Lambeau) except out on the frozen lake (wind)
crowd = lowpass(rng.normal(0, 1, n), 700); crowd /= np.abs(crowd).max()
onlake = (T >= B["s04"]) & (T < B["s05"])
out += crowd * 0.07 * (~onlake)
wind_ = bandpass(rng.normal(0, 1, n), 200, 900); wind_ /= np.abs(wind_).max()
out += wind_ * 0.05 * onlake * (0.7 + 0.3 * np.sin(2 * np.pi * 0.3 * T))
for k, f in enumerate([392, 523, 659, 784, 659, 784]):
    tone(0.3 + 0.36 * k, f, 0.32, 0.035, "saw")
# s01: rulebook thud, ding
at(B["rule"], thump(140, 0.06), 0.35); tone(B["fifteen"], 1568, 0.3, 0.05); tone(B["team"], 2093, 0.5, 0.05)
# s02: footsteps, splooshes, the tsunami roar
for i in range(9):
    tl = B["jump0"] + i * 0.36
    at(tl, whoosh(0.4, 400, 3000), 0.12)
    noise(tl + 0.55, 0.35, 150, 1500, 0.22, 0.003, 0.12); at(tl + 0.55, thump(80, 0.1), 0.35)
noise(B["tsunami"], 1.8, 80, 1200, 0.5, 0.05, 0.6); at(B["tsunami"], thump(40, 0.4), 0.9)
crowd_roar = lowpass(rng.normal(0, 1, int(2.2 * SR)), 1500); crowd_roar /= np.abs(crowd_roar).max()
at(B["tsunami"] + 0.1, crowd_roar * np.sin(np.pi * np.arange(len(crowd_roar)) / len(crowd_roar)), 0.18)
# shouts: sting + air horn
def airhorn(t0, d=0.7, g=0.09):
    for f in (440, 554, 659):
        tone(t0, f, d, g, "saw")
for f in (B["fb1"], B["fb3"], B["fb4"]):
    at(f, thump(60, 0.15), 0.5); airhorn(f + 0.05)
# s03: calculator beeps, sad trombone on "no draft"
for k in range(5):
    tone(B["calc"] + 0.6 + 0.12 * k, 2400, 0.06, 0.04)
for k, f in enumerate([392, 370, 349, 330]):
    tone(B["near"] + 0.2 + 0.45 * k, f, 0.5 if k < 3 else 1.1, 0.06, "saw")
# s04: ice creak, cannon, whistle, crack + splash
at(B["fire"], thump(55, 0.3), 0.9); noise(B["fire"], 0.5, 200, 3000, 0.35, 0.002, 0.2)
m = int((B["hit"] - B["fire"]) * SR); tt = np.arange(m) / SR
at(B["fire"], np.sin(2 * np.pi * np.cumsum(1400 - 600 * tt) / SR) * np.minimum(1, tt / 0.05), 0.05)
shatter(B["hit"], 0.25); at(B["hit"], thump(45, 0.35), 1.0); noise(B["hit"] + 0.12, 1.0, 200, 3000, 0.4, 0.005, 0.3)
# s05: the plunger, KABOOM, debris, the commissioner's whistle
at(B["boom"] - 0.15, thump(300, 0.03), 0.3)
at(B["boom"], thump(35, 0.6), 1.0); noise(B["boom"], 1.6, 80, 6000, 0.6, 0.002, 0.7)
tone(B["commish"] + 0.1, 3000, 0.4, 0.06); tone(B["commish"] + 0.55, 3000, 0.25, 0.06)
# s06: scribble, footsteps, cannonball yell-whoosh, sploosh
noise(B["signs"] + 0.2, 1.2, 2000, 7000, 0.04, 0.05)
for k in range(int((B["jump"] - B["run"]) / 0.18)):
    at(B["run"] + 0.18 * k, thump(110, 0.03), 0.22)
at(B["jump"], whoosh(1.0, 300, 3000), 0.3)
noise(B["splash"], 1.0, 120, 2000, 0.6, 0.003, 0.35); at(B["splash"], thump(55, 0.25), 0.9)
airhorn(B["draft"], 1.0, 0.1)
# s07: draft chime, honk, crowd + football, the crowd losing it, confetti cannons
tone(B["select"], 1047, 0.4, 0.05); tone(B["select"] + 0.2, 1319, 0.6, 0.05)
honk1(B["goose"] + 0.1, 1.0, 0.4)
for k in range(4):
    at(B["tackle"] - 0.9 + 0.35 * k, whoosh(0.3, 300, 3000), 0.12); at(B["tackle"] - 0.6 + 0.35 * k, thump(70, 0.1), 0.5)
roar2 = lowpass(rng.normal(0, 1, int(3.5 * SR)), 2200); roar2 /= np.abs(roar2).max()
at(B["sb"] - 0.3, roar2 * np.minimum(1, np.arange(len(roar2)) / SR / 0.3), 0.22)
for k in range(3):
    at(B["sb"] + 0.12 * k, thump(90, 0.06), 0.5)
honk1(B["fb5"] + 0.7, 1.0, 0.25)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
