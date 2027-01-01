"""python3 ../../kit/split_takes.py   (inside the episode folder)
One long take per speaker -> voice/<line id>.mp3. Needs voice/raw/<speaker>_all.mp3 and voice/raw/<speaker>_words.json
([[text, start, end], ...] as the ElevenLabs connector returns them, [tags] included). Speaker "narrator" = rows with no speaker.
Cuts land on the quietest 20 ms in the gap before each line, and every piece is transcribed back."""
import glob, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import align_local as A, numpy as np
rows = json.load(open("lines.json")); sq = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\[.*?\]", "", s).lower())
for wf in sorted(glob.glob("voice/raw/*_words.json")):
    who = os.path.basename(wf)[:-11]; W = json.load(open(wf)); p = f"voice/raw/{who}_all.mp3"; x = A.load(p); dur = len(x) / 16000; k = 0; cuts = []
    mine = [r for r in rows if (r[2] if len(r) > 2 else "narrator") == who]
    for r in mine:                                  # walk the words until this line's letters are used up
        need, got, first, prev = sq(r[1]), "", None, W[k - 1][2] if k else 0.0
        while len(got) < len(need):
            if first is None and sq(W[k][0]): first = W[k][1]
            got += sq(W[k][0]); k += 1
        assert got == need, (r[0], got, need); cuts.append((r[0], prev, first))
    def quiet(a, b):
        ts = np.arange(a, max(b, a + 0.02), 0.01); return min(ts, key=lambda u: float(np.square(x[max(0, int((u - .01) * 16000)):int((u + .01) * 16000)]).sum()))
    at = [0.0] + [quiet(a - 0.03, b) for _, a, b in cuts[1:]] + [dur]
    for (i, _, _), a, b in zip(cuts, at, at[1:]):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", p, "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-b:a", "192k", f"voice/{i}.mp3"], check=True); print(f"{i:10s} {a:6.2f} {b:6.2f}", " ".join(w for _, w in A.hear(A.load(f"voice/{i}.mp3"))))
