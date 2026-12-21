import os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, s69
SR = 44100; N = int((px.TOTAL + 0.3) * SR); out = np.zeros(N, np.float32); rng = np.random.default_rng(6)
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
def thud(vol=0.5): return sine(70, 0.35, vol, 40) * np.exp(-np.arange(int(0.35 * SR)) / SR * 12) + np.pad(noise(0.2, vol * 0.4, 25, 8), (0, int(0.35 * SR) - int(0.2 * SR)))
m = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(px.EP, "..", "ep62_music", "music.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
mus = np.frombuffer(m, np.float32).copy(); mus = mus / (np.sqrt((mus ** 2).mean()) + 1e-6) * 0.045
mus = np.resize(mus, N); e = np.ones(N, np.float32); e[tt < 0.3] = tt[tt < 0.3] / 0.3
a0, a1 = S["03_sea"]; e[(tt >= a0) & (tt < a1 + 0.2)] = 0.25; out += mus * e
for w in (px.WORDS or []): put(w["start"], sine(1400, 0.02, 0.01))
for k, f in enumerate((523, 659, 784, 1046)): put(0.15 + k * 0.09, env(sine(f, 0.18, 0.06)))          # news sting
put(S["01_won"][0], noise(S["02_moved"][0] - S["01_won"][0], 0.05, 0.0, 30))                         # gym crowd
tc = s69.W("championship", S["01_won"][0], S["01_won"][1] - 1.0); put(tc + 0.3, thud(0.6))
s0, e0 = S["02_moved"]; tcl = s69.W("closet", s0, s0 + 2.5); ttr = s69.W("trunk", tcl, e0 - 0.6)
put(tcl - 0.4, thud(0.4)); put(tcl - 0.4, noise(0.1, 0.3, 40, 3)); put(ttr - 0.3, thud(0.7))                          # door, trunk slam
for k, f in enumerate((392, 392, 523, 392, 523, 659)):                                                # bugle-ish
    put(a0 + 0.2 + k * 0.42, env(sine(f, 0.4, 0.05) + sine(f * 2, 0.4, 0.015), 0.04))
put(a0, noise(a1 - a0 + 0.5, 0.05, 0.0, 120))                                                         # waves
tcr = s69.W("cried", a0, a1 - 0.4); put(tcr + 0.4, noise(0.8, 0.45, 5, 4))                          # splash
put(S["04_2041"][0], noise(px.TOTAL - S["04_2041"][0], 0.07, 0.0, 30))                               # crowd
v0 = S["05_vows"][0]
for k in range(8): put(v0 + 0.2 + k * 0.35, env(sine(1318 if k % 2 else 1568, 0.6, 0.04)) * np.exp(-np.arange(int(0.6 * SR)) / SR * 5))
out = np.clip(out, -0.95, 0.95)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{px.EP}/sfx.wav"], input=out.tobytes(), check=True)
print("sfx ok")
