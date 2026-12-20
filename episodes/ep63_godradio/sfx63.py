import os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, s63
SR = 44100; N = int((px.TOTAL + 0.3) * SR); out = np.zeros(N, np.float32); rng = np.random.default_rng(4)
S = px.SPANS; tt = np.arange(N) / SR
def put(t, s):
    i = int(t * SR); j = min(N, i + len(s))
    if 0 <= i < N: out[i:j] += s[: j - i]
def sq(f, d, duty=0.5, vol=0.2, slide=None):
    t = np.arange(int(d * SR)) / SR; fr = np.full_like(t, f) if slide is None else np.linspace(f, slide, len(t))
    w = np.where((np.cumsum(fr) / SR % 1.0) < duty, 1.0, -1.0) * vol
    return w * np.minimum(1, (len(t) - np.arange(len(t))) / (0.01 * SR))
def sine(f, d, vol):
    t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * t) * vol
def noise(d, vol=0.2, decay=8.0, lp=1):
    n = rng.uniform(-1, 1, int(d * SR))
    if lp > 1: n = np.convolve(n, np.ones(lp) / lp, "same")
    return n * vol * np.exp(-np.arange(len(n)) / SR * decay)
# music: the same smooth menu track, dies at "It was God"
m = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(px.EP, "..", "ep62_music", "music.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
mus = np.frombuffer(m, np.float32).copy(); mus = mus / (np.sqrt((mus ** 2).mean()) + 1e-6) * 0.045
mus = np.resize(mus, N); env = np.ones(N, np.float32); env[tt < 0.4] = tt[tt < 0.4] / 0.4
env[tt >= S["04_god"][0] - 0.1] = 0; out += mus * env
for w in (px.WORDS or []): put(w["start"], sq(1400, 0.018, 0.5, 0.01))
# helmet dot ping, radio chirps, cutoff click
tg = s63.W("green", S["01_dot"][0], S["01_dot"][1] - 1.5); put(tg, sine(1760, 0.25, 0.06) * np.exp(-np.arange(int(0.25 * SR)) / SR * 10))
for k in range(int((S["02_cutoff"][1] - S["02_cutoff"][0]) * 2)): put(S["02_cutoff"][0] + k * 0.5, sq(2200, 0.03, 0.5, 0.02))
tf = s63.W("fifteen", S["02_cutoff"][0], S["02_cutoff"][1] - 1); put(tf, noise(0.05, 0.4, 60)); put(tf + 0.05, noise(0.6, 0.05, 6, 2))
# frequency drift: static + whistle
f0, f1 = S["03_freq"]; d = f1 - f0
put(f0, noise(d, 0.06, 0.0, 2) * np.linspace(0.2, 1.0, int(d * SR))); put(f0 + d * 0.3, sine(900, d * 0.7, 0.03) * np.sin(np.linspace(0, 30, int(d * 0.7 * SR))))
# God: choir pad (stacked sines) under 04 + 05
g0, g1 = S["04_god"][0], S["05_plays"][1] + 0.8; dg = g1 - g0
pad = sum(sine(f, dg, 0.025) for f in (130.8, 196, 261.6, 329.6, 392, 523.2)); fade = np.minimum(1, np.arange(len(pad)) / (0.8 * SR)) * np.minimum(1, (len(pad) - np.arange(len(pad))) / (0.8 * SR))
put(g0, pad * fade * (1 + 0.2 * np.sin(np.arange(len(pad)) / SR * 5)))
# plays: fart, psst, running steps
p0 = S["05_plays"][0]; t2 = s63.W("tell", p0, p0 + 2.5); t3 = s63.W("run", p0, p0 + 5)
put(p0 + 0.3, sq(70, 0.7, 0.3, 0.18, 52) * (1 + 0.5 * np.sin(np.arange(int(0.7 * SR)) / SR * 2 * np.pi * 24)))
put(t2 + 0.4, noise(0.35, 0.05, 6, 3))
for k in range(int((S["06_ocean"][0] - t3) * 6)): put(t3 + k / 6, noise(0.05, 0.12, 40, 12))
put(S["06_ocean"][0] - 0.3, noise(0.8, 0.25, 3, 30))                                       # splash
# underwater bed + bubbles from ocean on
u0 = S["06_ocean"][0]; du = S["09_land"][1] - u0
bed = noise(du, 0.09, 0.0, 120); put(u0, bed)
for k in range(int(du * 3)):
    tb = u0 + rng.uniform(0, du); put(tb, sine(rng.uniform(500, 1100), 0.06, 0.03) * np.linspace(1, 0, int(0.06 * SR)))
# god light hum under hike, fish swooshes
put(S["07_hike"][0], sine(110, S["07_hike"][1] - S["07_hike"][0] + 0.5, 0.04))
for i in range(11): put(S["08_fish"][0] + 0.08 * i + 0.3, noise(0.4, 0.06, 6, 25))
# anthem horn under the hand-holding play
th = s63.W("hold", p0, p0 + 5.0); dh = t3 - th
for i, (f, dl) in enumerate(((392, 0.6), (330, 0.6), (262, 0.9), (330, 0.6), (392, 0.6), (523, 1.2))):
    st_ = th + sum(x[1] for x in ((392, 0.6), (330, 0.6), (262, 0.9), (330, 0.6), (392, 0.6), (523, 1.2))[:i]) * (dh / 4.5)
    if st_ < t3: put(st_, (sine(f, dl, 0.03) + sine(f * 2, dl, 0.012)) * np.minimum(1, np.linspace(0, 8, int(dl * SR))) * np.linspace(1, 0.6, int(dl * SR)))
# fish onto land: crowd roar + wet flops
l0, l1 = S["09_land"]; tg = s63.W("first", l0, l1 - 1.5)
put(tg, noise(px.TOTAL - tg, 0.12, 0.0, 30) * np.minimum(1, np.linspace(0, 4, int((px.TOTAL - tg) * SR))))
for k in range(int((px.TOTAL - tg) * 7)): put(tg + k / 7 + rng.uniform(0, 0.05), noise(0.06, 0.25, 50, 6))
out = np.clip(out, -0.95, 0.95)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{px.EP}/sfx.wav"], input=out.tobytes(), check=True)
print("sfx ok")
