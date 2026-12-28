"""Burned-in captions for Kling shorts.
Usage: python3 kling/caps.py episodes/<ep> [outdir=/tmp/cap] [quote_json]
Reads <ep>/timing.json and <ep>/words.json (word times relative to each line's start).
Writes <outdir>/NNN.png (1080x300, Poppins Bold 62, white w/ black stroke) + list.json [[png,start,end,text],...].
Chunks of <=3 words, breaking on punctuation. quote_json: {"line_id": word_index} wraps that line's tail in quotes.
"""
import json, re, os, sys
from PIL import Image, ImageDraw, ImageFont

E = sys.argv[1].rstrip('/') + '/'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/cap'
QUOTE = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit', 'fonts', 'Poppins-Bold.ttf')
os.makedirs(OUT, exist_ok=True)
T = {x['id']: x['start'] for x in json.load(open(E + 'timing.json'))}
W = json.load(open(E + 'words.json'))
F = ImageFont.truetype(KIT, 62)
chunks = []
for lid, ws in W.items():
    q = QUOTE.get(lid); cur = []
    for i, (s, e, w) in enumerate(ws):
        if q is not None and i == q and cur: chunks.append(cur); cur = []
        if q is not None and i == q: w = '\u201c' + w
        if q is not None and i == len(ws) - 1: w = w + '\u201d'
        cur.append((T[lid] + s, T[lid] + e, w))
        if len(cur) >= 3 or re.search(r'[.,?!]\W*$', w): chunks.append(cur); cur = []
    if cur: chunks.append(cur)
out = []
for k, c in enumerate(chunks):
    txt = ' '.join(w for _, _, w in c); a = c[0][0]
    b = chunks[k + 1][0][0] if k + 1 < len(chunks) else c[-1][1] + 0.6
    b = min(b, c[-1][1] + 0.6)
    im = Image.new('RGBA', (1080, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lines = [txt] if d.textlength(txt, font=F) < 960 else [' '.join(txt.split()[:2]), ' '.join(txt.split()[2:])]
    for j, l in enumerate(lines):
        d.text((540, 150 + (j - (len(lines) - 1) / 2) * 74), l, font=F, fill='white', anchor='mm', stroke_width=7, stroke_fill='black')
    p = f'{OUT}/{k:03d}.png'; im.save(p); out.append((p, round(a, 3), round(b, 3), txt))
json.dump(out, open(f'{OUT}/list.json', 'w'))
print(len(out), 'captions ->', OUT)
