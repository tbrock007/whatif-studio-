"""Cut an AI-clip short: clips + narration + music + captions (+ optional overlay cards) -> 1080x1920 mp4.
Usage:
  python3 kling/build.py episodes/<ep> <clipdir> <music.mp3> <out.mp4> <segments>  [overlays.json]
<segments> is either
  - a comma list of timing.json line ids where clip c1, c2, ... start (old Kling form: one clip per segment), or
  - a path to segments.json: [{"clip":"c1","line":"00_cold","in":0,"out":null,"reverse":false}, ...]
    Each segment runs from its line's start-0.12s to the next segment's start (last one: end of narration +1s).
    The clip span [in,out] is stretched or squeezed to fill the slot (out defaults to in+slot, capped at clip length).
    reverse plays the span backwards (rewind gag).
- Captions come from /tmp/cap/list.json (run kling/caps.py first).
- overlays.json (optional): [["card.png", y, start, end], ...]
Mix: voice loudnorm -15, clip native sound at 0.3 ducked under voice, music at 0.3 ducked, limiter.
Then run the video-ear-check skill: -14..-15 LUFS, peak <= -1 dBFS
(fix: ffmpeg -i in -c:v copy -af "volume=-0.8dB,alimiter=limit=0.89:level=disabled" out).
"""
import json, os, subprocess, sys

EP = sys.argv[1].rstrip('/') + '/'; CL = sys.argv[2]; MUSIC = sys.argv[3]; OUT = sys.argv[4]; SEG = sys.argv[5]
OVS = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else []
T = {x['id']: (x['start'], x['end']) for x in json.load(open(EP + 'timing.json'))}
END = list(T.values())[-1][1] + 1.0
if os.path.exists(SEG):
    segs = json.load(open(SEG))
else:
    segs = [{'clip': f'c{k+1}', 'line': l} for k, l in enumerate(SEG.split(','))]
cuts = [0.0] + [T[s['line']][0] - 0.12 for s in segs[1:]] + [END]

def probe(p):
    o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type', '-of', 'json', p],
                                  capture_output=True, text=True).stdout)
    return float(o['format']['duration']), any(s['codec_type'] == 'audio' for s in o['streams'])

inp, fc = [], []
for k, s in enumerate(segs):
    path = f"{CL}/{s['clip']}.mp4"; dur, has_a = probe(path); inp += ['-i', path]
    L = cuts[k + 1] - cuts[k]; a = s.get('in', 0.0); b = s.get('out') or min(dur, a + L); span = b - a; f = L / span
    rv = ',reverse' if s.get('reverse') else ''; arv = ',areverse' if s.get('reverse') else ''
    fc.append(f'[{k}:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS{rv},setpts=PTS*{f:.4f},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1[v{k}]')
    if has_a:
        tempo = min(max(1 / f, 0.5), 2.0)
        fc.append(f'[{k}:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS{arv},atempo={tempo:.4f},aresample=48000,apad,atrim=0:{L:.3f}[a{k}]')
    else:
        fc.append(f'anullsrc=r=48000:cl=stereo,atrim=0:{L:.3f}[a{k}]')
N = len(segs)
fc.append(''.join(f'[v{k}]' for k in range(N)) + f'concat=n={N}:v=1:a=0[vc]')
fc.append(''.join(f'[a{k}]' for k in range(N)) + f'concat=n={N}:v=0:a=1[fx]')
n = N; last = 'vc'
for j, (p, y, a, b) in enumerate(OVS):
    inp += ['-i', p]; fc.append(f"[{last}][{n}:v]overlay=0:{y}:enable='between(t,{a},{b})'[o{j}]"); last = f'o{j}'; n += 1
for j, (p, a, b, txt) in enumerate(json.load(open('/tmp/cap/list.json'))):
    inp += ['-i', p]; fc.append(f"[{last}][{n}:v]overlay=0:1230:enable='between(t,{a},{b})'[c{j}]"); last = f'c{j}'; n += 1
inp += ['-i', EP + 'voice.wav', '-i', MUSIC]; vo, mu = n, n + 1
fc.append(f'[{vo}:a]loudnorm=I=-15:TP=-1.5,aresample=48000,asplit=3[vo1][vo2][vo3]')
fc.append('[fx]aformat=channel_layouts=stereo,volume=0.3[fxr];[fxr][vo2]sidechaincompress=threshold=0.03:ratio=8:release=300[fxd]')
fc.append(f'[{mu}:a]aresample=48000,volume=0.3,atrim=0:{END:.2f},afade=t=out:st={END-1.2:.2f}:d=1.2[mur];[mur][vo3]sidechaincompress=threshold=0.03:ratio=6:release=400[mud]')
fc.append('[vo1][fxd][mud]amix=inputs=3:normalize=0,alimiter=limit=0.89[aout]')
cmd = ['ffmpeg', '-y', '-loglevel', 'error'] + inp + ['-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-map', '[aout]',
       '-t', f'{END:.2f}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', OUT]
subprocess.run(cmd, check=True); print('ok', OUT, round(END, 2), 's')
