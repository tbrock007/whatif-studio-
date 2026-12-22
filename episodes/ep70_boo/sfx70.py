import os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, s70
SR = 44100; N = int((px.TOTAL + 0.3) * SR); out = np.zeros(N, np.float32); rng = np.random.default_rng(7)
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
def boo(d, vol, n=12, base=110):                       # crowd boo: many detuned voices sliding down
    t = np.arange(int(d * SR)) / SR; x = np.zeros_like(t)
    for k in range(n):
        f = base * rng.uniform(0.8, 1.6) * (1 - 0.12 * t / d) * (1 + 0.02 * np.sin(2 * np.pi * rng.uniform(4, 7) * t))
        ph = np.cumsum(f) / SR; x += np.sign(np.sin(2 * np.pi * ph)) * 0.3 + np.sin(2 * np.pi * ph)
    x = np.convolve(x, np.ones(40) / 40, "same") + noise(d, 0.6, 0.0, 60)
    return env(x / n * vol, 0.15)
m = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(px.EP, "..", "ep62_music", "music.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
mus = np.frombuffer(m, np.float32).copy(); mus = mus / (np.sqrt((mus ** 2).mean()) + 1e-6) * 0.045
mus = np.resize(mus, N); e = np.ones(N, np.float32); e[tt < 0.3] = tt[tt < 0.3] / 0.3; out += mus * e
for w in (px.WORDS or []): put(w["start"], sine(1400, 0.02, 0.01))
for k, f in enumerate((523, 659, 784, 1046)): put(0.15 + k * 0.09, env(sine(f, 0.18, 0.06)))
s1, e1 = S["01_first"]; tb = s70.W("booed", s1, e1 - 1.0)
put(s1, noise(tb - s1, 0.06, 0.0, 30))                                                  # cheering crowd
v = 0.12
for seg in range(int((S["04_2041"][1] - tb) / 1.5) + 1):
    put(tb + seg * 1.5, boo(1.9, min(0.32, v + seg * 0.012), base=100 + 8 * (seg % 3)))
s3, e3 = S["03_noaa"]
for k in range(3): put(s3 + 0.1 + k * 0.35, env(sine(960, 0.22, 0.05)))                # weather alert beeps
put(s3, noise(e3 - s3 + 0.3, 0.06, 0.0, 300))                                           # wind
s4, e4 = S["04_2041"]
put(s4, noise(e4 - s4 + 0.3, 0.07, 0.0, 6))                                              # rain
for k in range(int((e4 - s4) * 5) + 1):
    if k % 9 == 0: put(s4 + k / 5, noise(1.2, 0.5, 3, 120) + 0.0)                       # thunder on flashes
s5, e5 = S["05_whale"]; tw = s70.W("booed", s5, e5 - 1.5)
put(tw, boo(1.6, 0.5, n=3, base=60))                                                     # whale boo
out = np.clip(out, -0.95, 0.95)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{px.EP}/sfx.wav"], input=out.tobytes(), check=True)
print("sfx ok")
