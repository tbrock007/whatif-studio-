import os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, tonight_scenes as T
SR = 44100; N = int((px.TOTAL + 0.3) * SR); out = np.zeros(N, np.float32); rng = np.random.default_rng(9)
S = px.SPANS; tt = np.arange(N) / SR
def put(t, s):
    i = int(t * SR); j = min(N, i + len(s))
    if 0 <= i < N: out[i:j] += s[: j - i]
def sine(f, d, vol, f1=None):
    t = np.arange(int(d * SR)) / SR; fr = np.full_like(t, f) if f1 is None else np.linspace(f, f1, len(t))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * vol
def noise(d, vol=0.2, decay=8.0, lp=1):
    n = rng.uniform(-1, 1, int(d * SR))
    if lp > 1: n = np.convolve(n, np.ones(lp) / lp, "same")
    return n * vol * np.exp(-np.arange(len(n)) / SR * decay)
def env(x, a=0.01):
    k = int(a * SR); x = x.copy(); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); return x
def thud(vol): return sine(70, 0.35, vol, 40) * np.exp(-np.arange(int(0.35 * SR)) / SR * 12)
def mp3(p, vol):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(r, np.float32).copy(); return x / (np.abs(x).max() + 1e-6) * vol
def boo(d, vol, n=12, base=110):
    t = np.arange(int(d * SR)) / SR; x = np.zeros_like(t)
    for k in range(n):
        f = base * rng.uniform(0.8, 1.6) * (1 - 0.12 * t / d) * (1 + 0.02 * np.sin(2 * np.pi * rng.uniform(4, 7) * t))
        ph = np.cumsum(f) / SR; x += np.sign(np.sin(2 * np.pi * ph)) * 0.3 + np.sin(2 * np.pi * ph)
    x = np.convolve(x, np.ones(40) / 40, "same") + noise(d, 0.6, 0.0, 60)
    return env(x / n * vol, 0.15)
ROOT = os.path.join(px.EP, "..")
m = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, "ep62_music", "music.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
mus = np.frombuffer(m, np.float32).copy(); mus = mus / (np.sqrt((mus ** 2).mean()) + 1e-6) * 0.045
mus = np.resize(mus, N); e = np.ones(N, np.float32); e[tt < 0.3] = tt[tt < 0.3] / 0.3; out += mus * e
for w in (px.WORDS or []): put(w["start"], sine(1400, 0.02, 0.01))
for k, f in enumerate((523, 659, 784, 1046)): put(0.15 + k * 0.09, env(sine(f, 0.18, 0.06)))
stories = [(f"0{i + 1}_s{i + 1}", st) for i, st in enumerate(T.CFG["stories"])]
if T.CFG.get("weather"): stories.append(("04_weather", dict(T.CFG["weather"], stage=T.CFG["weather"].get("stage", "radar"), desk_frac=0.25)))
for k, st in stories:
    s0, e0 = S[k]; t0 = s0 + max(1.2, (e0 - s0) * st.get("desk_frac", 0.4)); d = e0 - t0 + 0.25
    for q, f in enumerate((784, 988, 1175)): put(s0 + q * 0.06, env(sine(f, 0.16, 0.05)))            # sting
    put(t0 - 0.15, noise(0.3, 0.25, 6, 40) * np.linspace(0, 1, int(0.3 * SR)))                     # whoosh
    g = st["stage"]
    if g == "truck":
        put(t0, noise(d, 0.05, 0.0, 200)); put(t0 + 0.4, env(sine(220, 0.5, 0.06) + sine(277, 0.5, 0.05), 0.02))
    elif g == "podium":
        t_ = np.arange(int(1.0 * SR)) / SR
        put(t0 + 0.3, (np.sin(2 * np.pi * np.cumsum(900 + 500 * np.sin(2 * np.pi * 9 * t_) * np.exp(-t_ * 2) - 300 * t_) / SR) * 0.06 * np.exp(-t_ * 1.5)).astype(np.float32))
    elif g == "therapy":
        for q, f in enumerate((262, 330, 392, 330)): put(t0 + 0.2 + q * 0.5, env(sine(f, 0.9, 0.03) * np.exp(-np.arange(int(0.9 * SR)) / SR * 3)))
    elif g == "arena_boo":
        for q in range(int(d / 1.5) + 1): put(t0 + q * 1.5, boo(1.9, 0.2))
    elif g == "radar":
        for q in range(3): put(t0 + 0.05 + q * 0.3, env(sine(960, 0.2, 0.05)))
        put(t0, noise(d, 0.07, 0.0, 300))
    elif g == "booth":
        wc = os.path.join(ROOT, "ep68_bellow", "sfx", "whalecall.mp3")
        if os.path.exists(wc): put(t0 + 0.2, mp3(wc, 0.45))
    else:
        put(t0, noise(d, 0.07, 0.0, 30))
    if st.get("pop"):
        tw = T.W(st["pop"]["word"], s0 + 0.6, e0 - 0.5); put(tw, thud(0.6)); put(tw, sine(900, 0.25, 0.06, 200))
s5, e5 = S["05_signoff"]; tb = T.W("back", s5 + 0.5, s5 + 1.5)
for k, f in enumerate((523, 659, 784, 1046, 784)): put(s5 + 0.1 + k * 0.12, env(sine(f, 0.2, 0.05)))
put(tb, noise(e5 - tb + 0.5, 0.07, 0.0, 30))
out = np.clip(out, -0.95, 0.95)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{px.EP}/sfx.wav"], input=out.tobytes(), check=True)
print("sfx ok")
