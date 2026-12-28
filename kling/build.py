"""Cut a Kling short: clips + narration + music + captions (+ optional overlay cards) -> 1080x1920 mp4.
Usage:
  python3 kling/build.py episodes/<ep> <clipdir> <music.mp3> <out.mp4> line1,line2,...  [overlays.json]
- clipdir holds c1.mp4..cN.mp4 (Kling 6s drafts, any size; scaled to 1080x1920).
- The line list gives the timing.json line id where each clip STARTS (first one starts at 0).
  Clip k runs from its line start-0.12s to the next clip's start; clips shorter than the slot are slowed to fit.
- Captions come from /tmp/cap/list.json (run kling/caps.py first).
- overlays.json (optional): [["card.png", y, start, end], ...] for title/vote cards.
Mix: voice loudnorm -15, Kling native sfx at 0.3 sidechain-ducked, music at 0.3 ducked, limiter.
Then: check with the video-ear-check skill; aim -14..-15 LUFS, peak <= -1 dBFS
(fix: ffmpeg -i in -c:v copy -af "volume=-0.8dB,alimiter=limit=0.89:level=disabled" out).
"""
import json, subprocess, sys

EP = sys.argv[1].rstrip('/') + '/'; CL = sys.argv[2]; MUSIC = sys.argv[3]; OUT = sys.argv[4]
seg = sys.argv[5].split(','); OVS = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else []
T = {x['id']: (x['start'], x['end']) for x in json.load(open(EP + 'timing.json'))}
last_id = list(T)[-1]; END = T[last_id][1] + 1.0
cuts = [0.0] + [T[i][0] - 0.12 for i in seg[1:]] + [END]
N = len(seg); caps = json.load(open('/tmp/cap/list.json'))
inp, fc = [], []
for k in range(N):
    inp += ['-i', f'{CL}/c{k+1}.mp4']; L = cuts[k + 1] - cuts[k]; sp = max(1.0, L / 6.0)
    fc.append(f'[{k}:v]trim=0:{min(L,6.0):.3f},setpts=(PTS-STARTPTS)*{sp:.4f},scale=1080:1908:flags=lanczos,pad=1080:1920:0:6,fps=30,setsar=1[v{k}]')
    fc.append(f'[{k}:a]atrim=0:{min(L,6.0):.3f},asetpts=PTS-STARTPTS,atempo={1/sp:.4f},apad,atrim=0:{L:.3f}[a{k}]')
fc.append(''.join(f'[v{k}]' for k in range(N)) + f'concat=n={N}:v=1:a=0[vc]')
fc.append(''.join(f'[a{k}]' for k in range(N)) + f'concat=n={N}:v=0:a=1[fx]')
n = N; last = 'vc'
for j, (p, y, a, b) in enumerate(OVS):
    inp += ['-i', p]; fc.append(f"[{last}][{n}:v]overlay=0:{y}:enable='between(t,{a},{b})'[o{j}]"); last = f'o{j}'; n += 1
for j, (p, a, b, txt) in enumerate(caps):
    inp += ['-i', p]; fc.append(f"[{last}][{n}:v]overlay=0:1230:enable='between(t,{a},{b})'[c{j}]"); last = f'c{j}'; n += 1
inp += ['-i', EP + 'voice.wav', '-i', MUSIC]; vo, mu = n, n + 1
fc.append(f'[{vo}:a]loudnorm=I=-15:TP=-1.5,aresample=48000,asplit=3[vo1][vo2][vo3]')
fc.append('[fx]aresample=48000,volume=0.3[fxr];[fxr][vo2]sidechaincompress=threshold=0.03:ratio=8:release=300[fxd]')
fc.append(f'[{mu}:a]aresample=48000,volume=0.3,atrim=0:{END:.2f},afade=t=out:st={END-1.2:.2f}:d=1.2[mur];[mur][vo3]sidechaincompress=threshold=0.03:ratio=6:release=400[mud]')
fc.append('[vo1][fxd][mud]amix=inputs=3:normalize=0,alimiter=limit=0.89[aout]')
cmd = ['ffmpeg', '-y', '-loglevel', 'error'] + inp + ['-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-map', '[aout]',
       '-t', f'{END:.2f}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', OUT]
subprocess.run(cmd, check=True); print('ok', OUT, round(END, 2), 's')
