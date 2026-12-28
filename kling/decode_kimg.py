"""Turn Kling thumbnail ids into downloadable files.
On the Kling grid page, each finished card's <img> src looks like
  https://s15-kling.klingai.com/kimg/<SEG>:720x540.webp?...
Pass the <SEG> parts (newest-first order from the page is fine) with names:
  python3 kling/decode_kimg.py outdir c1=SEG c2=SEG ...
Video clips download as <name>.mp4, images as <name>.png.
JS to collect them on the grid page (built-in browser javascript_tool):
  [...document.querySelectorAll('main img')].filter(i=>i.width>150&&i.src.includes('/kimg/'))
     .map(i=>i.src.split('/kimg/')[1].split(':')[0])
"""
import base64, re, subprocess, sys, os

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for arg in sys.argv[2:]:
    name, seg = arg.split('=', 1)
    b = base64.urlsafe_b64decode(seg + '=' * (-len(seg) % 4))
    m = re.search(rb'([0-9a-f-]{36}-[A-Za-z0-9_-]+?)-output_ff\.jpg', b)
    if m:  # video
        url = f'https://v15-kling.klingai.com/bs2/upload-ylab-stunt-sgp/{m.group(1).decode()}-output.mp4'; ext = 'mp4'
    else:  # image
        n = re.search(rb'(kling[\x20-\x7e]+?\.png)', b).group(1).decode()
        url = f'https://s15-kling.klingai.com/bs2/upload-ylab-stunt-sgp/{n}'; ext = 'png'
    subprocess.run(['curl', '-s', '-o', f'{out}/{name}.{ext}', url], check=True)
    print(name, ext, os.path.getsize(f'{out}/{name}.{ext}'))
