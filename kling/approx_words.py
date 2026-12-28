"""Fallback word timings when words.yml (forced alignment) fails.
Usage: python3 kling/approx_words.py episodes/<ep>
Spreads each line's words across its timing.json span by character length; strips [emotion] tags.
Writes <ep>/words.json with times relative to each line's start (the format caps.py expects).
"""
import json, re, sys

E = sys.argv[1].rstrip('/') + '/'
T = json.load(open(E + 'timing.json')); L = dict(json.load(open(E + 'lines.json')))
W = {}
for x in T:
    words = re.sub(r'\[[^\]]*\]', '', L[x['id']]).split()
    dur = x['end'] - x['start']; tot = sum(len(w) + 1 for w in words); t = 0; out = []
    for w in words:
        d = dur * (len(w) + 1) / tot; out.append([round(t, 3), round(t + d, 3), w]); t += d
    W[x['id']] = out
json.dump(W, open(E + 'words.json', 'w'))
print('wrote', E + 'words.json')
