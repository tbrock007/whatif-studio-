import numpy as np, soundfile as sf, json, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TM = json.load(open(os.path.join(HERE, "timing.json"))); DUR = TM[-1]["end"] + 0.35
LS = {l["id"]: l["start"] for l in TM}
rng = np.random.default_rng(85)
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


MK = json.load(open(os.path.join(HERE, "marks.json")))
T = lambda lid: LS[lid]
MK = json.load(open(os.path.join(HERE, "marks.json"))); T_ = lambda k: LS[k]
# music bed: smug replay-booth funk, original line. Holds its breath for the whisper, silent for the divorce news
beat = 60 / 120; tb = 0.05; k = 0; RIFF = [82.4, 0, 82.4, 98.0, 0, 110.0, 0, 73.4]
DEAD = [(T_("05_other") - 0.15, MK["incq"]), (MK["none"], T_("06_undo") - 0.1), (MK["dv"] + 0.5, MK["lets"] - 0.05), (T_("03_coach") - 0.4, T_("04_fire") - 0.1)]
while tb < DUR - 0.2:
    if not any(a <= tb < b for a, b in DEAD):
        f = RIFF[k % 8] * (1.5 if tb > MK["lets"] - 0.05 else 1.0)
        if f: tone(tb, f, beat * 0.38, 0.028, "saw"); tone(tb, f * 2, beat * 0.3, 0.02, "sin")
        if k % 2 == 0: at(tb, thump(58, 0.07), 0.085)
        if k % 4 == 2: noise(tb, 0.1, 1500, 7000, 0.022, 0.001, 0.035)
        noise(tb + beat * 0.25, 0.03, 6000, 14000, 0.007, 0.001, 0.012)
    tb += beat * 0.5; k += 1
SH = {n: (a, b) for n, a, b in json.load(open(os.path.join(HERE, "shots.json")))}
FIELD = ("s00_hook", "s00_never", "s01_drop", "s01_coach", "s01_ref", "s01_catch", "s02_win", "s03_drunk", "s05_opp", "s05_chal", "s05_toe", "s05_ref", "s06_go")
for n, (a, b) in SH.items():
    if n in FIELD: noise(a, b - a, 250, 1800, 0.022, 0.04)
    elif n in ("s02_truck", "s02_coach", "s02_ref", "s06_ticket"): noise(a, b - a, 80, 500, 0.022, 0.05)


def flagdrop(t0):
    at(t0 - 0.28, whoosh(0.28, 700, 4200), 0.14); at(t0, thump(120, 0.05), 0.5); noise(t0, 0.08, 400, 3000, 0.1, 0.001, 0.025)


def flip(t0, good):                                         # a fact of life changes
    for j, f in enumerate((660, 990) if good else (330, 233)): tone(t0 + 0.07 * j, f, 0.13, 0.035, "sq")
    at(t0, whoosh(0.16, 1500, 9000), 0.08)


def sucked_back(t0, d=0.35):                                # reversed whoosh
    at(t0 - d, whoosh(d, 400, 6000)[::-1] * np.linspace(0, 1, int(d * SR)), 0.3); pop_(t0, 0.2)


whistle(0.02, 0.06); sucked_back(MK["never"] + 0.04); crowd(MK["never"], 0.6, 0.06)
at(MK["inc"] - 0.35, whoosh(0.35, 500, 3000), 0.16); at(MK["inc"], thump(150, 0.05), 0.5); bounce(MK["inc"] + 0.62, 0.2); crowd(MK["inc"], 1.0, 0.07); flip(MK["inc"], False)
flagdrop(MK["c1"] + 0.3); whistle(T_("01_ref") - 0.1, 0.08); sucked_back(MK["catch"]); flip(MK["catch"], True); crowd(MK["catch"], 0.7, 0.13)
a, b = SH["s02_win"]; crowd(a, b - a, 0.13); flip(MK["tkt"], False); carhorn(SH["s02_truck"][0] + 0.25, 390, 0.22, 0.025)
flagdrop(MK["hit2"]); at(MK["hit2"], thump(200, 0.06), 0.4); a = T_("02_ref"); at(a - 0.05, thump(90, 0.06), 0.3); whistle(a - 0.08, 0.06); sucked_back(MK["no"]); flip(MK["no"], True)
a, b = SH["s03_drunk"]; crowd(a, b - a, 0.06); ding(MK["court"], 700, 0.03); flip(MK["court"], False); flagdrop(MK["hit3"])
for j in range(2): at(T_("03_ref") - 0.16 + 0.15 * j, thump(210, 0.04), 0.6); noise(T_("03_ref") - 0.16 + 0.15 * j, 0.05, 900, 5000, 0.1, 0.001, 0.015)
crowd(MK["kik"] + 0.1, 0.5, 0.03); at(MK["bad"] + 0.02, thump(210, 0.04), 0.5); sucked_back(MK["still"]); flip(MK["still"], False)
for j, f in enumerate((311, 294, 277, 233)): tone(T_("03_coach") - 0.3 + 0.38 * j, f, 0.36, 0.022, "saw")
flip(MK["fires"], False); flagdrop(MK["hit4"]); a = T_("04_ref"); noise(a - 0.1, 0.4, 2500, 9000, 0.09, 0.03, 0.15); whistle(a - 0.08, 0.05); sucked_back(MK["nf"]); flip(MK["nf"], True)
a = SH["s05_sock"][0]; noise(a + 0.1, 0.45, 1500, 6000, 0.03, 0.1); tone(SH["s05_opp"][0], 73.4, 2.0, 0.03, "sin"); tone(SH["s05_opp"][0], 77.8, 2.0, 0.02, "sin")
j0 = W("05_other", "sock"); m = int(0.16 * SR); q = np.arange(m) / SR; at(j0, np.sin(2 * np.pi * np.cumsum(200 + 2600 * q / 0.16 * 0.4) / SR) * np.minimum(1, (0.16 - q) / 0.03), 0.07)
stomp(MK["first"], 0.45); at(MK["out"], thump(60, 0.2), 0.6); ding(MK["out"], 420, 0.035); whistle(MK["incq"] - 0.06, 0.09); flip(MK["incq"], False)
a, b = MK["none"], T_("06_undo") - 0.12; m = int((b - a) * SR); q = np.arange(m) / SR   # tape rewinding
at(a, bandpass(np.sign(np.sin(2 * np.pi * np.cumsum(500 + 1100 * q / (b - a) + 180 * np.sin(2 * np.pi * 13 * q)) / SR)), 500, 5000) * np.minimum(1, q / 0.1) * np.minimum(1, (q[-1] - q) / 0.1 + 0.01), 0.022)
for mk in ("back", "fired", "dv"): flip(MK[mk], False); stomp(MK[mk], 0.5)
ding(MK["im"] + 0.1, 1318, 0.03); a = MK["lets"] - 0.1; stomp(a, 0.6); crowd(a, DUR - a, 0.17); flip(MK["lets"], True)
for j in range(4): at(a + 0.5 * (j + 1), thump(80, 0.07), 0.25)
duck = np.ones(len(out)); ts = np.arange(len(out)) / SR; EN = {l["id"]: l["end"] for l in TM}
for lid in ("05_other", "03_ref", "03_coach"): duck = np.minimum(duck, np.interp(ts, [LS[lid] - 0.05, LS[lid] + 0.1, EN[lid], EN[lid] + 0.15], [1, 0.6, 0.6, 1]))
out *= duck
out = out / max(1.0, np.abs(out).max() / 0.9)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR); print("sfx", len(out) / SR)
