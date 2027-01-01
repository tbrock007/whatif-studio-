"""Captions that read like subtitles: whole phrases, on the voice, gone when the scene changes.
    python3 ../../kit/captions.py          (inside the episode folder, after the voice is final and shots.json exists) -> caps.json + report
    import captions as CP                  (compose.py: CP.draw(img, t, caps) and CP.span(caps, line_id) for the speaker tag)
Text always comes from lines.json, never from a recognizer. Word times are forced-aligned on voice.wav (pocketsphinx, 10 ms,
pip install pocketsphinx). Rules: phrases up to MAXC letters, split at sentence ends and near camera cuts, on screen at least
MINT when the audio allows, gone HOLD after the last word, and never carried over a camera cut once the words are finished.
lines ending in _s (shouts) are captioned too, big and red. captions.json (optional): {"title": "00_hook"} = the first sentence of
that line is the title card, so it is not captioned twice."""
import json, os, re, subprocess, sys
MAXC, MINT, HOLD, LEAD = 34, 0.7, 0.3, 0.04
key = lambda w: re.sub(r"[^a-z']", "", w.lower())


def align():
    import numpy as np
    from pocketsphinx import Decoder
    d = Decoder(lm=None, samprate=16000, loglevel="FATAL")
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "voice.wav", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
    script = {r[0]: re.sub(r"\[.*?\]", "", r[1]).split() for r in json.load(open("lines.json"))}; out = {}
    for l in json.load(open("timing.json")):
        ws = script[l["id"]]; parts = [[key(p) for p in re.split(r"-", w) if key(p)] for w in ws]; flat = [p for q in parts for p in q]
        for w in set(flat):
            if d.lookup_word(w) is None:
                base = d.lookup_word(w[:-2]) if w.endswith("'s") else None
                if base is None and w not in PRON: sys.exit(f"{l['id']}: {w!r} is not in the dictionary, add its phones to PRON")
                if w in PRON: d.add_word(w, PRON[w], True); continue
                d.add_word(w, base + (" IH Z" if base.split()[-1] in ("S", "Z", "SH", "CH", "JH") else " S" if base.split()[-1] in ("P", "T", "K", "F", "TH") else " Z"), True)
        a = max(0.0, l["start"] - 0.1); seg = x[int(a * 16000):int((l["end"] + 0.1) * 16000)]; pad = np.zeros(3200, np.float32); seg = np.concatenate([pad, seg / max(0.01, np.abs(seg).max()) * 0.9, pad])
        r = None
        for dec in (d, wide()):                            # laughs and screams need a wider search
            for w in set(flat):
                if dec.lookup_word(w) is None: dec.add_word(w, d.lookup_word(w), True)
            try:
                dec.set_align_text(" ".join(flat)); dec.start_utt(); dec.process_raw((seg * 32767).astype(np.int16).tobytes(), full_utt=True); dec.end_utt()
                r = [(q.start_frame / 100 - 0.2 + a, q.end_frame / 100 - 0.19 + a) for q in (dec.seg() or []) if q.word[0] not in "<["]
            except RuntimeError: r = None
            if r and len(r) == len(flat): break
        if not r or len(r) != len(flat):                   # last resort: the recognizer's times, and say so
            print("  ALIGN FALLBACK", l["id"], "check this line by eye"); r = []
            for (s0, e0, w), q in zip(json.load(open("words.json"))[l["id"]], parts):
                n = max(1, len(q)); r += [(l["start"] + s0 + (e0 - s0) * i / n, l["start"] + s0 + (e0 - s0) * (i + 1) / n) for i in range(len(q))]
        k = 0; out[l["id"]] = []
        for w, q in zip(ws, parts):
            n = max(1, len(q)); out[l["id"]].append([w, round(r[k][0], 3), round(r[k + n - 1][1], 3)]); k += len(q)
    return out


PRON = {"trapdoor": "T R AE P D AO R", "fuckin'": "F AH K IH N"}
_W = []


def wide():
    from pocketsphinx import Decoder
    if not _W: _W.append(Decoder(lm=None, samprate=16000, loglevel="FATAL", beam=1e-120, wbeam=1e-100, pbeam=1e-120))
    return _W[0]


def phrases(words, cuts):
    """best way to break one sentence: fits, long enough to read, breaks on camera cuts, even lengths"""
    n = len(words); best = [0.0] + [1e9] * n; frm = [0] * (n + 1)
    for j in range(1, n + 1):
        for i in range(j):
            txt = " ".join(w[0] for w in words[i:j]); dur = (words[j][1] if j < n else words[-1][2] + HOLD) - words[i][1]
            if len(txt) > MAXC and j - i > 1: continue
            c = 1.0 + 12 * max(0, MINT - dur) + 0.03 * max(0, len(txt) - 24)
            c += sum(1.5 for q in cuts if words[i][1] + 0.3 < q < words[j - 1][2] - 0.3)        # phrase carried across a cut
            if j < n and words[j - 1][0][-1] not in ",;:." and key(words[j - 1][0]) in ("a", "the", "his", "your", "of", "to", "and", "on", "for", "in", "an", "whole", "fucking", "one", "no", "had", "got"): c += 0.8
            if j < n and words[j - 1][0][-1] in ",;:." and dur >= 0.55: c -= 0.95                 # a comma is a free place to breathe
            if j < n and key(words[j - 1][0]) in ("twenty", "thirty", "forty", "fifty", "zero", "she", "he", "it", "you're", "i", "they"): c += 0.8
            if best[i] + c < best[j]: best[j], frm[j] = best[i] + c, i
    res = []; j = n
    while j: res.insert(0, words[frm[j]:j]); j = frm[j]
    return res


def build():
    W = align(); cuts = [a for _, a, _ in json.load(open("shots.json"))][1:]; cfg = json.load(open("captions.json")) if os.path.exists("captions.json") else {}; caps = []; title_end = 0.0
    for l in json.load(open("timing.json")):
        sent, cur = [], []
        for w in W[l["id"]]:
            cur.append(w)
            if re.search(r"[.?!]$", w[0]) and not w[0].endswith("...") and key(w[0]) not in ("am", "pm"): sent.append(cur); cur = []
            elif key(w[0]) in ("am", "pm") and w[0].endswith("."): sent.append(cur); cur = []
        if cur: sent.append(cur)
        if cfg.get("title") == l["id"]: sent.pop(0); title_end = sent[0][0][1] - LEAD if sent else l["end"]
        for s in sent:
            for p in phrases(s, cuts): caps.append(dict(line=l["id"], shout=l["id"].endswith("_s"), words=p))
    for i, c in enumerate(caps):
        a, b = c["words"][0][1], c["words"][-1][2]; c["t0"] = round(max(0, a - LEAD), 3); nxt = caps[i + 1]["words"][0][1] - LEAD if i + 1 < len(caps) else 1e9
        end = max(b + HOLD, c["t0"] + MINT); cut = [q for q in cuts if q >= b - 0.16]       # words are done: the next cut clears it
        if nxt - b < 0.3: end = nxt                                                    # straight into the next phrase, no blink
        c["t1"] = round(min(end, nxt, cut[0] if cut else 1e9), 3)
    json.dump(dict(title_end=round(title_end, 3), caps=caps), open("caps.json", "w"), indent=0); report(caps, cuts)


def report(caps, cuts):
    """what Brock would notice: too quick, too long, over the wrong scene, wrong words"""
    bad = 0
    for c in caps:
        d = c["t1"] - c["t0"]; txt = " ".join(w[0] for w in c["words"]); cps = len(txt) / d; f = []
        if d < 0.5: f.append("QUICK")
        if cps > 24: f.append("DENSE")
        if c["t1"] - c["words"][-1][2] > HOLD + 0.35: f.append("LINGERS")
        if any(c["words"][-1][2] + 0.1 < q < c["t1"] - 0.01 for q in cuts): f.append("WRONG SCENE")
        bad += bool(f); print(f"{c['line']:9s} {c['t0']:6.2f} {c['t1']:6.2f} {d:5.2f}s {cps:4.0f}/s  {txt}  {' '.join(f)}")
    got = {}
    for c in caps: got.setdefault(c["line"], []).extend(w[0] for w in c["words"])
    for r in json.load(open("lines.json")):
        s = re.sub(r"\[.*?\]", "", r[1]).split(); g = got.get(r[0], [])
        if g != s: print("  not captioned:", r[0], " ".join(s[:len(s) - len(g)]) if s[len(s) - len(g):] == g else f"MISMATCH {g}")
    print(len(caps), "captions,", bad, "flagged")


def load(base): return json.load(open(os.path.join(base, "caps.json")))


def span(caps, lid):
    q = [c for c in caps["caps"] if c["line"] == lid]; return (q[0]["t0"], q[-1]["t1"]) if q else None


def draw(img, t, caps, y=1400, size=80, width=940):
    from overlays import Image, ImageDraw, ImageFilter, F, W, H, ease_out_back, text_outlined
    c = next((q for q in caps["caps"] if q["t0"] <= t < q["t1"]), None)
    if not c: return
    if c["shout"]: size = 98
    sc = 0.85 + 0.15 * ease_out_back(min(1, (t - c["t0"] + 0.04) / 0.14)); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); txt = [w[0].upper() for w in c["words"]]; ln = lambda s, f: d.textlength(s, font=f)
    f = F(size); rows = [list(range(len(txt)))]
    if ln(" ".join(txt), f) > width and len(txt) > 1:            # two even rows, same size text
        k = min(range(1, len(txt)), key=lambda k: max(ln(" ".join(txt[:k]), f), ln(" ".join(txt[k:]), f))); rows = [list(range(k)), list(range(k, len(txt)))]
    wide = max(ln(" ".join(txt[i] for i in r), f) for r in rows); size = int(size * min(1, width / wide)); f = F(int(size * sc)); now = max([i for i, w in enumerate(c["words"]) if w[1] - LEAD <= t], default=0)
    for j, r in enumerate(rows):
        x = W / 2 - ln(" ".join(txt[i] for i in r), f) / 2; yy = y + (j - (len(rows) - 1) / 2) * size * 1.18
        for i in r:
            text_outlined(d, (x, yy), txt[i], f, (255, 214, 10) if i == now else (255, 70, 60) if c["shout"] else (255, 255, 255), stroke=int(9 * sc), anchor="lm"); x += ln(txt[i] + " ", f)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(L.filter(ImageFilter.GaussianBlur(10)).getchannel("A").point(lambda v: v * 0.5)); img.alpha_composite(sh, (6, 10)); img.alpha_composite(L)


if __name__ == "__main__": build()
