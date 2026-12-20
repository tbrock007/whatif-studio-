import os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, s64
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
l0 = S["05_laid"][0]; e[tt >= l0 + 1.3] = 0.0; out += mus * e
for w in (px.WORDS or []): put(w["start"], sine(1400, 0.02, 0.01))
# hook: swing whoosh + crack
d0 = S["01_layers"][0] - S["00_hook"][0]; ti = S["00_hook"][0] + d0 * 0.55 * 0.6
put(ti - 0.18, noise(0.2, 0.12, 8, 18)); put(ti, env(noise(0.08, 0.6, 60, 1))); put(ti, sine(2400, 0.05, 0.15))
put(ti + 0.05, env(noise(0.9, 0.08, 3, 6)))
# layers: split pop + blips on each label
s1 = S["01_layers"][0]; put(s1, env(noise(0.15, 0.3, 30, 4))); put(s1, sine(160, 0.2, 0.2, 60))
for wd in ("core", "wound", "dimpled"):
    tw_ = s64.W(wd, s1)
    if tw_: put(tw_, sine(1046, 0.08, 0.06)); put(tw_ + 0.06, sine(1568, 0.1, 0.05))
# core opens: deeper crack + reveal
s2 = S["02_core"][0]; put(s2, env(noise(0.3, 0.25, 12, 6))); put(s2 + 0.2, sine(220, 0.6, 0.05, 440))
# mad: angry swings, whiff-crack each cycle (speed 1.6/s, impact at q=0.6)
s3, e3 = S["03_mad"][0], S["04_flies"][0]
k = 0
while True:
    tq = (np.floor(s3 * 1.6) + k + 0.6) / 1.6
    if tq > e3: break
    if tq > s3: put(tq - 0.1, noise(0.12, 0.08, 10, 14)); put(tq, env(noise(0.05, 0.4, 70)))
    k += 1
# flies: whoosh + xray hum
s4, e4 = S["04_flies"][0], S["05_laid"][0]
put(s4, noise(e4 - s4, 0.1, 0.3, 30)); put(s4, sine(90, e4 - s4, 0.04))
# laid: roll, plunk into cup, silence, rhythmic squeak with the flag
put(l0, noise(1.2, 0.04, 0.5, 40)); put(l0 + 1.2, env(sine(320, 0.12, 0.25, 180))); put(l0 + 1.25, env(noise(0.1, 0.25, 40, 3)))
t_ = l0 + 1.5
while t_ < px.TOTAL - 0.2:
    put(t_, env(sine(1900, 0.11, 0.035, 2300))); t_ += 1 / 2.2 / 2 * 2 / 2 if False else 1 / 2.2
out = np.clip(out, -0.95, 0.95)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{px.EP}/sfx.wav"], input=out.tobytes(), check=True)
print("sfx ok")
