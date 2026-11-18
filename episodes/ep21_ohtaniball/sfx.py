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


# ballpark bed: crowd + organ, then each set's own bed
crowd = bandpass(rng.normal(0, 1, n), 300, 2200); crowd /= np.abs(crowd).max()
park = ((T < B["s03"]) | (T >= B["s07"])).astype(float)
out += crowd * 0.07 * park
for k, f in enumerate([392, 440, 494, 523, 587, 659]):                    # charge! organ riff (generic)
    tone(0.5 + 0.18 * k, f, 0.16 if k < 5 else 0.6, 0.04, "saw")
city = lowpass(rng.normal(0, 1, n), 400); city /= np.abs(city).max()
out += city * 0.05 * ((T >= B["s03"]) & (T < B["s05"]))
noise(B["pitch"] + 0.55, 0.3, 300, 2500, 0.08, 0.05)                      # the pitch
pop_(B["crack"] - 0.01, 0.6); noise(B["crack"], 0.12, 1500, 9000, 0.6, 0.001, 0.05); at(B["crack"], thump(180, 0.05), 0.9)   # CRACK
crowd_roar(B["crack"] + 0.1, 3.5, 0.25)
at(B["crack"] + 0.05, whoosh(0.8, 800, 6000), 0.35)
for k in range(2):
    noise(B["board"] + 0.1 + 0.05 * k, 1.0, 2500, 12000, 0.3, 0.002, 0.3)  # scoreboard glass
at(B["board"] + 0.1, thump(70, 0.2), 0.8)
# ball whistle wherever it's flying
for t0, d in ((B["taco"] - 0.6, 1.1), (B["pinball"] - 0.2, 1.0), (B["wedding"] - 0.3, 1.2), (B["s07"] + 0.5, 3.0)):
    m = int(d * SR); tt = np.arange(m) / SR
    at(t0, np.sin(2 * np.pi * np.cumsum(2400 - 900 * tt / d) / SR) * np.sin(np.pi * tt / d), 0.05)
noise(B["thru"], 0.7, 2500, 11000, 0.3, 0.002, 0.2); noise(B["thru"] + 0.42, 0.7, 2500, 11000, 0.3, 0.002, 0.2)
punch(B["knocks"] + 0.13, 0.9); at(B["knocks"] + 1.1, thump(90, 0.08), 0.4)   # burrito splat
tone(B["screams"], 520, 0.2, 0.03, "sq"); tone(B["screams"] + 0.2, 520, 0.2, 0.03, "sq")   # car horn
for k in range(4):
    tone(B["s04"] + 0.4 + k * 0.12, 1000, 0.08, 0.015)
tone(B["stop"] + 0.05, 1240, 0.9, 0.08); tone(B["stop"] + 0.05, 1870, 0.7, 0.05)   # CLANG
at(B["cop"] + 0.15, thump(110, 0.1), 0.7)
m = int(1.6 * SR); tt = np.arange(m) / SR
at(B["cop"] + 0.25, np.sin(2 * np.pi * np.cumsum(700 + 300 * np.sign(np.sin(2 * np.pi * 3 * tt))) / SR) * np.minimum(1, (1.6 - tt) / 0.3), 0.04)   # siren whoop
noise(B["head"] - 0.65, 0.4, 2500, 10000, 0.2, 0.002, 0.12)
for k in range(4):                                                       # BONK + echoes
    at(B["head"] + 0.85 * k, thump(320, 0.12), 0.9 * 0.5 ** k); tone(B["head"] + 0.85 * k, 640, 0.25, 0.08 * 0.5 ** k)
for k in range(4):                                                       # tweety birds
    m = int(0.3 * SR); tt = np.arange(m) / SR
    at(B["head"] + 0.7 + 0.35 * k, np.sin(2 * np.pi * (2600 + 400 * np.sin(2 * np.pi * 9 * tt)) * tt) * np.exp(-tt / 0.12), 0.03)
for k, f in enumerate([523, 523, 784, 659]):                             # wedding chime
    tone(B["s05"] + 0.3 + 0.35 * k, f, 0.5, 0.035)
at(B["cake"], thump(70, 0.25), 0.9); noise(B["cake"], 0.6, 200, 1800, 0.35, 0.002, 0.2)
crowd_roar(B["cake"] + 0.1, 2.0, 0.1)
tone(B["groom"] + 0.1, 330, 0.5, 0.05, "sq"); tone(B["groom"] + 0.6, 247, 0.9, 0.05, "sq")   # wah-wah
# space: silence + a low hum, a whoosh on the pass
hum = np.sin(2 * np.pi * 55 * T) * 0.03 * ((T >= B["s06"]) & (T < B["s07"]))
out += hum
at(B["leaves"], whoosh(1.2, 200, 2000), 0.3)
at(B["astronaut"] + 0.6, whoosh(0.8, 500, 5000), 0.4)
# back home
at(B["catches"], thump(200, 0.06), 0.6)
honk1(B["honk"] + 0.02, 1.0, 0.38)
whistle(B["foul"], 0.12)
honk1(B["fbitch"] - 0.05, 0.9, 0.3)
crowd_roar(B["catches"] + 0.1, 2.5, 0.18)
tone(B["ohtani"] + 0.3, 196, 1.2, 0.03, "sq")
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
