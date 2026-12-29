import numpy as np, soundfile as sf, json, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TM = json.load(open(os.path.join(HERE, "timing.json"))); DUR = TM[-1]["end"] + 0.6
LS = {l["id"]: l["start"] for l in TM}
rng = np.random.default_rng(70)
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


n = len(out); T = np.arange(n) / SR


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

WJ = json.load(open(os.path.join(HERE, "words.json")))


def W(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if w.lower().strip(".,!?'\"") == word.lower()]
    return LS[lid] + hits[min(nth, len(hits) - 1)] if hits else LS[lid]


def ding(t0, f=2600, gain=0.08):
    m = int(1.2 * SR); tt = np.arange(m) / SR
    at(t0, (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt)) * np.exp(-tt / 0.35), gain)


def clink(t0, gain=0.05):
    m = int(0.08 * SR); tt = np.arange(m) / SR
    at(t0, np.sin(2 * np.pi * rng.uniform(3500, 5200) * tt) * np.exp(-tt / 0.02), gain)



def click(t0, gain=0.08):
    noise(t0, 0.05, 2000, 9000, gain, 0.001, 0.012); at(t0 + 0.02, thump(900, 0.01), gain * 0.5)


def crowd(t0, dur, gain):
    noise(t0, dur, 300, 2500, gain, 0.3)


T = lambda lid: LS[lid]
E = {l["id"]: l["end"] for l in TM}
MK = json.load(open(os.path.join(HERE, "marks.json")))
# party bed: four-on-the-floor kick, offbeat hats, bass (city part), then a quiet suburban night
bpm = 120; beat = 60 / bpm; prog = [110, 110, 147, 131]
k = 0; tb = 0.1
while tb < DUR - 0.4:
    f = prog[(k // 4) % 4]; city = tb < MK["land"] - 0.3 or tb > T("08_end")
    g = 1.0 if city else 0.35
    at(tb, thump(70, 0.12), 0.25 * g); tone(tb, f, beat * 0.4, 0.028 * g, "sin")
    noise(tb + beat / 2, 0.05, 6000, 11000, 0.012 * g, 0.001, 0.02)
    k += 1; tb += beat
# crowd roar in the city, crickets in Jersey
crowd(0, MK["land"] - 0.4, 0.045)
noise(T("02_count"), E["02_count"] - T("02_count") + 0.3, 300, 2500, 0.1, 0.1, 0.3)       # the countdown chant swells
for kk_ in range(int((T("08_end") - MK["land"]) / 0.5)):
    tone(MK["land"] + kk_ * 0.5, 4200, 0.05, 0.008, "sin"); tone(MK["land"] + kk_ * 0.5 + 0.08, 4200, 0.05, 0.008, "sin")
# wind on top of the tower
noise(T("01_punter"), E["01_punter"] - T("01_punter"), 100, 900, 0.05, 0.3, 0.3)
# the kick: thump, whistle of the ball, gasp
kt = MK["kick"]; at(kt, thump(110, 0.08), 0.8); noise(kt, 0.06, 1500, 6000, 0.12, 0.001, 0.03)
at(kt + 0.05, whoosh(1.2, 300, 2500), 0.25)
noise(kt + 0.15, 1.0, 300, 2500, 0.1, 0.05, 0.5)
# the cart: crunch + boing of hot dogs, the cab: car alarm
ct = MK["cart"]; stomp(ct, 0.8); noise(ct, 0.5, 800, 6000, 0.15, 0.002, 0.2)
for kk_ in range(5):
    tone(ct + 0.15 + kk_ * 0.12, 300 + 120 * kk_, 0.12, 0.03, "sin")
cb = MK["cab"]; stomp(cb, 0.6)
for kk_ in range(8):
    tone(cb + 0.1 + kk_ * 0.25, 900 if kk_ % 2 else 1300, 0.22, 0.03, "sq")
at(MK["cab"] + 0.2, whoosh(1.5, 400, 3000), 0.25)
# jersey landing
lt = MK["land"]; at(lt - 0.4, whoosh(0.4, 600, 4000), 0.3); stomp(lt, 0.9); at(lt, thump(55, 0.3), 0.6)
noise(T("03_s"), 1.6, 300, 3000, 0.12, 0.05, 0.6)
# trash can clang, then fireworks
tt = MK["trash"] + 0.15
m_ = int(0.6 * SR); tt_ = np.arange(m_) / SR
at(tt, (np.sin(2 * np.pi * 380 * tt_) + 0.5 * np.sin(2 * np.pi * 970 * tt_)) * np.exp(-tt_ / 0.15), 0.1)
for j in range(3):
    f0 = T("08_end") + 0.2 + j * 0.7
    at(f0 - 0.5, whoosh(0.5, 2000, 6000), 0.12); at(f0, thump(60, 0.25), 0.5); noise(f0, 0.8, 2000, 9000, 0.05, 0.01, 0.4)
noise(T("08_end"), DUR - T("08_end"), 300, 2500, 0.05, 0.3)                                 # the street cheering
out = out / max(1.0, np.abs(out).max() / 0.9)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("sfx", len(out) / SR)
