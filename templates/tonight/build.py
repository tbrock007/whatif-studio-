"""CLANK LEAGUE NEWS TONIGHT builder.

usage (from repo root):
  python3 templates/tonight/build.py init   path/to/tonight.json   # makes episodes/<ep>, commits, starts the voice
  python3 templates/tonight/build.py voice  <ep>                    # waits for voice, runs word timing, retimes
  python3 templates/tonight/build.py stills <ep>                    # contact sheet at /tmp/<ep>_sheet.png
  python3 templates/tonight/build.py shots  <ep>                    # one frame per shot (start + hit) at /tmp/<ep>_shots.png
  python3 templates/tonight/build.py render <ep>                    # sfx + render + 1.22x mux -> episodes/<ep>/<ep>.mp4
  python3 templates/tonight/build.py all    path/to/tonight.json    # everything above in order

tonight.json:
{
  "ep": "ep80_tonight_1223",
  "ticker": "  ///  HEADLINE  ///  HEADLINE  ///  ",
  "hot": ["words", "to", "highlight"],
  "stories": [                                  # 2 to 3 stories
    {"text": "caption text (plain)", "tts": "[shouting] VOICE TEXT with v3 tags",
     "desk": ["BOX TITLE", "box sub"], "hud": ["HEADER", "LINE 2"],
     "stage": "truck|podium|therapy|arena_boo|booth|field2041|card|radar",
     "args": {...stage args...}, "pop": {"word": "a word in text", "text": "BIG POP TEXT"}}
  ],
  "weather": {"text": "...", "tts": "...", "args": {"title": "CAT 5 BOO", "sub": "WINDS: 190 BPH", "name": "KEVIN", "glyph": "BOO"}}   # optional
}
stories should use "shots" (see shots.py docstring and SHOTS.md): each shot starts on a word of the
narration and acts out that word. "stage" + "args" below is the old single-stage format, still supported.
stage args: truck {"sign": [a, b]} | podium {"board": [rows], "hi": i} | therapy {"card": [title, quote]}
            arena_boo {"sign": s} | booth {"bubble": s} | field2041 {"jumbo": [a, b]} | card {"lines": [big, small...], "jumbo": [a, b]}
"""
import json, os, shutil, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
TPL = os.path.dirname(os.path.abspath(__file__))
REPO = "tbrock007/whatif-studio-"
COPY = ["px.py", "px16.py", "ps1.py", "r64.py", "r128.py", "world128.py", "retime.py", "tonight_scenes.py", "render_tonight.py", "sfx_tonight.py", "shots.py"]
INTRO = ("CLANK LEAGUE NEWS. This just in.", "[shouting] CLANK LEAGUE NEWS! [excited] This just in...")
SIGNOFF = ("That's the news. Back to you in 2041. The Ravens and Steelers are still tied.", "[calm] that's the news. [shouting] BACK TO YOU IN 2041! [screaming] THE RAVENS AND STEELERS ARE STILL TIED!")


def sh(cmd, check=True, cwd=ROOT):
    print("+", cmd, flush=True)
    return subprocess.run(cmd, shell=True, cwd=cwd, check=check, capture_output=False)


def out(cmd, cwd=ROOT):
    return subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True).stdout.strip()


def sync_push(msg, paths):
    sh(f"git add -A {paths}")
    sh(f'git commit -qm "{msg}"', check=False)
    for _ in range(5):
        sh("git stash -q", check=False); sh("git pull -q --rebase", check=False); sh("git stash pop -q", check=False)
        if subprocess.run("git push -q", shell=True, cwd=ROOT).returncode == 0: return
        time.sleep(3)
    raise SystemExit("push failed")


def pull():
    sh("git stash -q", check=False); sh("git pull -q --rebase", check=False); sh("git stash pop -q", check=False)


def run_wf(wf, ep):
    t0 = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 5))
    sh(f'gh api repos/{REPO}/actions/workflows/{wf}.yml/dispatches -f ref=main -f "inputs[episode]={ep}"')
    rid = None
    for _ in range(40):
        time.sleep(6)
        rid = out(f"gh run list --workflow {wf}.yml -L5 --json databaseId,createdAt -q '[.[]|select(.createdAt>=\"{t0}\")][0].databaseId'")
        if rid: break
    if not rid: raise SystemExit(f"{wf}: run never started")
    for _ in range(120):
        st = out(f"gh run view {rid} --json status,conclusion -q '.status+\" \"+.conclusion'")
        if st.startswith("completed"):
            print(wf, st, flush=True)
            if "success" not in st: raise SystemExit(f"{wf} failed: run {rid}")
            return
        time.sleep(10)
    raise SystemExit(f"{wf} timed out")


def init(cfg_path):
    cfg = json.load(open(cfg_path)); ep = cfg["ep"]; d = os.path.join(ROOT, "episodes", ep)
    os.makedirs(d, exist_ok=True)
    for f in COPY: shutil.copy(os.path.join(TPL, f), d)
    json.dump(cfg, open(os.path.join(d, "tonight.json"), "w"), indent=1)
    lines = [["00a_intro", INTRO[0]]]; tts = {"00a_intro": INTRO[1]}
    for i, st in enumerate(cfg["stories"]):
        k = f"0{i + 1}_s{i + 1}"; lines.append([k, st["text"]]); tts[k] = st.get("tts", st["text"])
    if cfg.get("weather"): lines.append(["04_weather", cfg["weather"]["text"]]); tts["04_weather"] = cfg["weather"].get("tts", cfg["weather"]["text"])
    lines.append(["05_signoff", SIGNOFF[0]]); tts["05_signoff"] = SIGNOFF[1]
    json.dump(lines, open(os.path.join(d, "lines.json"), "w"), indent=1)
    v = json.load(open(os.path.join(TPL, "voice_base.json"))); v["tts_text"] = tts
    json.dump(v, open(os.path.join(d, "voice.json"), "w"), indent=1)
    for f in ("gaps.json", "reverb.json"): json.dump({}, open(os.path.join(d, f), "w"))
    sync_push(f"{ep} script", f"episodes/{ep}")
    return ep


def voice(ep):
    run_wf("voice", ep); pull()
    run_wf("words", ep); pull()
    sh("python3 retime.py", cwd=os.path.join(ROOT, "episodes", ep))


def stills(ep):
    d = os.path.join(ROOT, "episodes", ep)
    tot = float(out("python3 -c \"import px;print(px.TOTAL)\"", cwd=d))
    ts = ",".join(f"{tot * f:.2f}" for f in (0.05, 0.16, 0.24, 0.36, 0.45, 0.58, 0.7, 0.9))
    sh(f"rm -rf /tmp/{ep}_q && python3 tonight_scenes.py /tmp/{ep}_q stills {ts}", cwd=d)
    from PIL import Image; import glob
    ims = [Image.open(f) for f in sorted(glob.glob(f"/tmp/{ep}_q/s_*.png"))]
    w, h = ims[0].size; s = Image.new("RGB", (w * 4, h * 2))
    for i, im in enumerate(ims): s.paste(im, ((i % 4) * w, (i // 4) * h))
    s.save(f"/tmp/{ep}_sheet.png"); print("sheet", f"/tmp/{ep}_sheet.png")


def shots(ep):
    d = os.path.join(ROOT, "episodes", ep)
    code = (
        "import sys, os; sys.path.insert(0, os.getcwd()); import tonight_scenes as TS\n"
        "from PIL import Image, ImageDraw\n"
        "L = []\n"
        "for i, st in enumerate(TS.CFG['stories']):\n"
        "    k = f'0{i+1}_s{i+1}'\n"
        "    if not st.get('shots'): continue\n"
        "    for j, (ts, hit) in enumerate(TS.shot_times(k, st)):\n"
        "        a = st['shots'][j]; L += [(f\"{k} {a.get('at') or 'start'}: {a['action']}\", ts + 0.4), (f\"{k} hit\", ts + hit + 0.25)]\n"
        "ims = [(n, Image.fromarray(TS.frame(t)).resize((270, 480))) for n, t in L]\n"
        "c = 6; r = (len(ims) + c - 1) // c; s = Image.new('RGB', (270 * c, 500 * r)); dd = ImageDraw.Draw(s)\n"
        "for i, (n, im) in enumerate(ims): x, y = (i % c) * 270, (i // c) * 500; s.paste(im, (x, y + 20)); dd.text((x + 3, y + 3), n, fill=(255, 255, 0))\n"
        f"s.save('/tmp/{ep}_shots.png'); print('shots', '/tmp/{ep}_shots.png', len(ims))\n")
    open(os.path.join(d, "_shotsheet.py"), "w").write(code)
    sh("python3 _shotsheet.py && rm -f _shotsheet.py", cwd=d)


def render(ep):
    d = os.path.join(ROOT, "episodes", ep)
    sh("python3 sfx_tonight.py", cwd=d); sh("python3 render_tonight.py", cwd=d)
    sh(f'ffmpeg -v error -y -i video_silent.mp4 -i voice_rt.wav -i sfx.wav -filter_complex "[0:v]setpts=PTS/1.22,fps=30[vv];[1:a]apad[v];[2:a]volume=0.8[s];[v][s]amix=inputs=2:duration=longest:normalize=0,atempo=1.22,alimiter=limit=0.95[a]" -map "[vv]" -map "[a]" -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest {ep}.mp4', check=False, cwd=d)
    n = out(f"ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 {ep}.mp4", cwd=d)
    print("frames", n, "->", os.path.join(d, f"{ep}.mp4"))
    if not n or int(n) < 300: raise SystemExit("render looks truncated")
    sync_push(f"{ep} render", f"episodes/{ep}")


if __name__ == "__main__":
    cmd, arg = sys.argv[1], sys.argv[2]
    if cmd == "init": init(arg)
    elif cmd == "voice": voice(arg)
    elif cmd == "stills": stills(arg)
    elif cmd == "shots": shots(arg)
    elif cmd == "render": render(arg)
    elif cmd == "all":
        ep = init(arg); voice(ep); stills(ep); shots(ep); render(ep)
