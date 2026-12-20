import os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, s66
SR = 44100; N = int((px.TOTAL + 0.3) * SR); out = np.zeros(N, np.float32); rng = np.random.default_rng(4)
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
def env(x, a=0.005):
    k = int(a * SR); x = x.copy(); x[:k] *= np.linspace(0, 1, k); return x
m = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(px.EP, "..", "ep62_music", "music.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
mus = np.frombuffer(m, np.float32).copy(); mus = mus / (np.sqrt((mus ** 2).mean()) + 1e-6) * 0.045
mus = np.resize(mus, N); e = np.ones(N, np.float32); e[tt < 0.3] = tt[tt < 0.3] / 0.3
d0 = S["04_door"][0] + 0.9
e[(tt >= d0) & (tt < S["06_family"][0])] = 0.0
f = (tt >= S["06_family"][0]) & (tt < S["06_family"][0] + 0.8); e[f] = (tt[f] - S["06_family"][0]) / 0.8
out += mus * e
for w in (px.WORDS or []): put(w["start"], sine(1400, 0.02, 0.01))
r0, r1 = S["01_reg"][0], S["02_illegal"][0]
for k in range(108): put(r0 + (r1 - r0) * 0.87 * (k / 108), sine(900 + k * 6, 0.012, 0.025))
tl = s66.W("illegal.", S["02_illegal"][0]) or S["02_illegal"][0] + 1.0
put(tl, env(noise(0.25, 0.4, 14, 4))); put(tl, sine(110, 0.3, 0.15, 70))
for k in range(int((S["04_door"][0] - S["03_1997"][0]) * 3)): put(S["03_1997"][0] + k / 3, env(noise(0.05, 0.08, 40, 3)))
put(S["04_door"][0], env(noise(0.3, 0.3, 12, 6))); put(S["04_door"][0], sine(160, 0.3, 0.15, 60))
put(d0, sine(240, 0.9, 0.03, 180) * (1 + 0.6 * np.sin(np.arange(int(0.9 * SR)) / SR * 2 * np.pi * 11)))     # creak
put(S["05_dad"][0] - 0.3, sine(60, S["06_family"][0] - S["05_dad"][0] + 0.3, 0.05))                      # fridge hum
out = np.clip(out, -0.95, 0.95)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{px.EP}/sfx.wav"], input=out.tobytes(), check=True)
print("sfx ok")
