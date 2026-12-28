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


# room tone: kitchen hum + murmur the whole way, jukebox-ish bass loop under it
noise(0.0, DUR, 60, 180, 0.03)
noise(0.0, DUR, 300, 1800, 0.018)
bpm = 104; beat = 60 / bpm; prog = [110, 110, 147, 131]
k = 0; tb = 0.15
while tb < DUR - 0.5:
    f = prog[(k // 4) % 4]
    tone(tb, f, beat * 0.45, 0.035, "sin"); tone(tb, f * 2, beat * 0.2, 0.012, "sq")
    if k % 2 == 1:
        noise(tb, 0.06, 5000, 11000, 0.012, 0.001, 0.02)
    k += 1; tb += beat
# hook: order bell
ding(0.25); ding(W("00_hook", "order") - 0.05, 3000, 0.06)
for kk_ in range(3):
    at(W("00_hook", "starts") + 0.1 + kk_ * 0.22, thump(160, 0.05), 0.2)
# qb: fork clinks, then three tap-out slaps on the counter
for kk_ in range(10):
    clink(LS["01_qb"] + 0.3 + kk_ * 0.24)
tt_ = W("01_qb", "taps")
for kk_ in range(3):
    at(tt_ + kk_ * 0.28, thump(120, 0.05), 0.5); noise(tt_ + kk_ * 0.28, 0.08, 800, 4000, 0.08, 0.001, 0.03)
at(tt_ + 0.95, thump(70, 0.12), 0.6)                  # face hits the counter
# oline: whoosh on the pull back, bucket clang, iron slam + ding
at(W("02_oline", "three") - 0.1, whoosh(0.5, 300, 2500), 0.2)
tb_ = W("02_oline", "batter")
for kk_ in range(3):
    m = int(0.4 * SR); tt = np.arange(m) / SR
    at(tb_ - 0.2 + kk_ * 0.15, np.sin(2 * np.pi * 620 * tt) * np.exp(-tt / 0.15), 0.06)
tp_ = W("02_oline", "playbook")
stomp(tp_ + 0.25, 0.6); noise(tp_ + 0.3, 1.2, 2000, 7000, 0.05, 0.01)   # sizzle
ding(tp_ + 0.6, 3200, 0.08)
at(LS["02_s"], thump(55, 0.3), 0.6)
# fight: punches, chairs, then dead quiet clinks on "nobody"
tf_ = LS["03_fight"]; tn_ = W("03_fight", "nobody")
x = tf_ + 0.3
while x < tn_ - 0.2:
    punch(x + 0.12, 0.8); at(x + 0.12, thump(95, 0.07), 0.45); x += 0.35
stomp(tf_ + 0.8, 0.4); stomp(tf_ + 2.1, 0.4)
for kk_ in range(6):
    clink(tn_ + 0.3 + kk_ * 0.45, 0.04)
# kicker: knocking, then door creak + slam
tk_ = W("04_kicker", "seven")
for kk_ in range(6):
    at(tk_ + kk_ * 0.2 + (0.25 if kk_ > 2 else 0), thump(180, 0.04), 0.4)
td_ = LS["04_s"]
m = int(0.25 * SR); tt = np.arange(m) / SR
at(td_, bandpass(np.sign(np.sin(2 * np.pi * (180 + 300 * tt) * tt)), 300, 3000) * 0.5 * np.minimum(1, (0.25 - tt) / 0.05), 0.08)
stomp(td_ + 1.05, 0.9)
# hash: bell, then the room goes quiet for "y'all want hash browns", then cheer-ish roar on "yes"
ding(W("05_hash", "waitress") - 0.1, 2800, 0.05)
noise(W("05_hash", "yes"), 1.2, 300, 3000, 0.1, 0.02, 0.6)
# NO NO NO: alarm buzzer, then the clock rewinds on "resets"
for kk_ in range(6):
    tone(LS["05_s"] + kk_ * 0.32, 880, 0.18, 0.05, "sq")
tr_ = W("06_end", "resets")
for kk_ in range(14):
    at(tr_ + kk_ * 0.05, thump(900 - kk_ * 40, 0.02), 0.12)
ding(tr_ + 0.75, 1800, 0.07)
for kk_, f in enumerate((294, 277, 262, 247)):
    tone(W("06_end", "pounds") + 0.5 + kk_ * 0.38, f, 0.36 if kk_ < 3 else 0.9, 0.05, "saw")
out = out / max(1.0, np.abs(out).max() / 0.9)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("sfx", len(out) / SR)
