import os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, s72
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
def mp3(p, vol):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(r, np.float32).copy(); return x / (np.abs(x).max() + 1e-6) * vol
def thud(vol): return sine(70, 0.35, vol, 40) * np.exp(-np.arange(int(0.35 * SR)) / SR * 12)
s1, e1 = S["01_split"]; tb = s72.W("broke", s1, s1 + 1.5)
put(tb, noise(0.6, 0.5, 6, 1)); put(tb, sine(2400, 0.4, 0.05, 600))                                    # glass crack
s2, e2 = S["02_habit"]; tsu = s72.W("sunday", s2, e2 - 0.4)
for k in range(int((S["03_custody"][0] - tsu) * 18)): put(tsu + k / 18, noise(0.03, 0.2, 80, 2))       # calendar flips
s3, e3 = S["03_custody"]; tm = s72.W("mondays", s3, s3 + 2.5); tth = s72.W("thursday", tm, e3 - 0.3)
for k in range(4): put(tm + k * 0.07, thud(0.25))
for k in range(2): put(tth + k * 0.1, thud(0.3))
s4, e4 = S["04_whale"]
put(s4 + 0.2, mp3(os.path.join(px.EP, "..", "ep68_bellow", "sfx", "whalecall.mp3"), 0.5)); put(s4, noise(e4 - s4, 0.06, 0.0, 30))
s5, e5 = S["05_no"]; tn = s72.W("no", s5 + 1.0, e5 - 1.0); ttw = s72.W("twice", tn, e5 - 0.3)
put(tn, thud(0.7)); put(tn, sine(900, 0.25, 0.08, 200))
put(ttw, thud(0.9)); put(ttw, sine(1200, 0.35, 0.1, 150))
out = np.clip(out, -0.95, 0.95)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{px.EP}/sfx.wav"], input=out.tobytes(), check=True)
print("sfx ok")
