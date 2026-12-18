"""chiptune bed + 8-bit sfx for ep62, synced to px.py timings. writes sfx.wav"""
import os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
SR = 44100; N = int((px.TOTAL + 0.2) * SR); out = np.zeros(N, np.float32)
rng = np.random.default_rng(4)

def sq(f, d, duty=0.5, vol=0.2, slide=None):
    t = np.arange(int(d * SR)) / SR
    fr = np.full_like(t, f) if slide is None else np.linspace(f, slide, len(t))
    ph = np.cumsum(fr) / SR
    w = np.where((ph % 1.0) < duty, 1.0, -1.0) * vol
    env = np.minimum(1, (len(t) - np.arange(len(t))) / (0.01 * SR)); return w * env
def tri(f, d, vol=0.25):
    t = np.arange(int(d * SR)) / SR; ph = (t * f) % 1.0
    return (4 * np.abs(ph - 0.5) - 1) * vol * np.minimum(1, (len(t) - np.arange(len(t))) / (0.01 * SR))
def noise(d, vol=0.2, decay=8.0, lp=1):
    n = rng.uniform(-1, 1, int(d * SR))
    if lp > 1: n = np.convolve(n, np.ones(lp) / lp, "same")
    return n * vol * np.exp(-np.arange(len(n)) / SR * decay)
def put(t, s):
    i = int(t * SR); j = min(N, i + len(s))
    if 0 <= i < N: out[i:j] += s[: j - i]

S = px.SPANS; L = px.LINES
dick0 = S["05_dick"][0]
# --- music bed: original smooth 90s menu track, cut dead at the fan line, back after SHORT
_m = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(px.EP, "..", "ep62_music", "music.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
mus = np.frombuffer(_m, np.float32).copy()
mus = mus / (np.sqrt((mus ** 2).mean()) + 1e-6) * 0.045
tt = np.arange(N) / SR
mus = np.resize(mus, N) if len(mus) < N else mus[:N]
env = np.ones(N, np.float32)
cut0, back = dick0 - 0.12, S["05b_ads"][0]
env[(tt >= cut0) & (tt < back)] = 0.0
f = (tt >= back) & (tt < back + 0.6); env[f] = (tt[f] - back) / 0.6
env[tt >= S["06_review"][0] - 0.3] = 0.0
env[tt < 0.4] = tt[tt < 0.4] / 0.4
out += mus * env
# --- caption blips per word (quiet)
for w in (px.WORDS or []):
    put(w["start"], sq(1400, 0.018, 0.5, 0.012))
# --- 00 line paints on
s0 = S["00_hook"][0]
for k in range(4): put(s0 + 0.6 + k * 0.1, sq(600 + 300 * k, 0.05, 0.25, 0.07))
put(s0 + 1.1, sq(500, 0.22, 0.5, 0.08, 1500))
# --- 01 frame counter ticks
for k in range(int((S["02_green"][0] - S["01_paint"][0]) * 15)):
    put(S["01_paint"][0] + k / 15, sq(2400, 0.008, 0.5, 0.03))
# --- 02 scanner: blip per cell, low buzz on non-green
nx = S["03_body"][0]; full = nx - S["02_green"][0]
for c in range(24):
    tc = S["02_green"][0] + full * c / (1.25 * 24 * 1.0) / 1.0
    nongreen = c % 12 in (7, 8)
    put(tc, sq(180 if nongreen else 900 + 25 * c, 0.06 if nongreen else 0.03, 0.5, 0.07 if nongreen else 0.05))
# --- 03 runner whoosh across the line
put(S["03_body"][0] + 0.25, noise(0.9, 0.12, 3, 40))
put(S["03_body"][0] + 1.4, sq(300, 0.3, 0.5, 0.05, 120))      # slow-mo drop
# --- 04 crowd + whistle
c0 = S["04_fan"][0]; dur4 = dick0 - c0
cr = noise(dur4, 0.16, 0.0, 30) * np.linspace(0.3, 1, int(dur4 * SR)); put(c0, cr)
put(c0 + 0.8, sq(2800, 0.35, 0.5, 0.05) * (1 + 0.3 * np.sin(np.arange(int(0.35 * SR)) / SR * 2 * np.pi * 30)))
put(c0 + 1.3, sq(2800, 0.5, 0.5, 0.05))
# --- 05 freeze + zoom + telestrator
put(dick0, sq(900, 0.35, 0.5, 0.1, 110))                       # freeze-frame drop
put(dick0 + 0.05, noise(0.25, 0.15, 12))
put(px.T_DICK, noise(0.4, 0.07, 2, 3))                          # marker squeak
for k in range(3): put(px.T_DICK + 0.42 + k * 0.08, sq(1800, 0.04, 0.25, 0.05))
# --- 06 review: clock ticks, SHORT buzzer, end sting
r0 = S["06_review"][0]
for k in range(int((S["06b_ref"][0] - 0.3 - r0) * 8)): put(r0 + k / 8, sq(3000, 0.01, 0.5, 0.04))
rf = S["06b_ref"][0]
put(rf - 0.25, noise(0.04, 0.35, 60)); put(rf - 0.2, sq(2600, 0.5, 0.5, 0.018) * np.linspace(0, 1, int(0.5 * SR)))   # mic click + feedback
put(rf - 0.3, noise(S["06c_short"][0] - rf + 0.3, 0.06, 0.0, 50))                                                     # crowd murmur
put(px.T_SHORT, sq(110, 0.55, 0.5, 0.12) + sq(116, 0.55, 0.5, 0.08))
# --- ads: register ding per logo
a0 = S["05b_ads"][0]; af = S["05c_pile"][0] - a0
for uu in (0.28, 0.55):
    tq = a0 + af * uu; put(tq, sq(1568, 0.08, 0.5, 0.06)); put(tq + 0.07, sq(2093, 0.25, 0.5, 0.06)); put(tq, noise(0.12, 0.08, 30))
# --- pile: a thud per guard
p0 = S["05c_pile"][0]
for i in range(7):
    tl = p0 + 0.12 + i * 0.22 + 0.25
    put(tl, tri(70 - 4 * i, 0.18, 0.35) * np.exp(-np.arange(int(0.18 * SR)) / SR * 18)); put(tl, noise(0.15, 0.18, 25, 20))
# --- wife: muffled tv crowd, then click off and dead air
w0 = S["07_wife"][0]; off_t = S["07_wife"][1] + 0.25
tvd = off_t - w0
put(w0, noise(tvd, 0.05, 0.0, 60))
put(off_t, noise(0.03, 0.3, 80)); put(off_t, sq(60, 0.08, 0.5, 0.08))

out = np.clip(out, -0.95, 0.95)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{px.EP}/sfx.wav"], input=out.tobytes(), check=True)
print("sfx ok", px.TOTAL)
