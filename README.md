# What If Studio
Animated what-if shorts. Every episode lives in `episodes/<name>/`:
`lines.json` (script) → **voice** workflow (ElevenLabs, Sam delivery re-voiced as Atlas) → `scene.py` shots timed to `timing.json` → **render** workflow (Modal GPUs + compositing) → finished MP4 as a run artifact.

Secrets: `ELEVENLABS_API_KEY`, `MODAL_TOKEN_ID`, `MODAL_TOKEN_SECRET`.
Shared pieces in `kit/`: world (arena, toy characters, poses, helpers, render runner), sneaker, overlays (captions, cards, stamps).

## Render on your own PC (free, no Modal)

One-time setup (Windows; macOS/Linux are the same with your package manager):
1. Install **Python 3.11** from python.org (tick "Add python.exe to PATH"). bpy 5.3 only installs on 3.11.
2. Install **ffmpeg**: `winget install Gyan.FFmpeg` (then open a new terminal).
3. Install **Git** (`winget install Git.Git`) and clone: `git clone https://github.com/tbrock007/whatif-studio-`
4. In the repo folder: `py -3.11 -m pip install bpy==5.3.0 numpy soundfile pillow`
5. Keep your NVIDIA driver up to date. Blender uses the GPU automatically.

Each episode:
1. Record the voice on GitHub (Actions → voice → Run workflow), then `git pull`.
2. `py -3.11 pipeline/render_local.py episodes/<ep> --preview` → low-res frames in `episodes/<ep>/preview_frames` to eyeball.
3. `py -3.11 pipeline/render_local.py episodes/<ep>` → `episodes/<ep>/<ep>.mp4`.
   - `--twos` renders every other frame (half the time; fine for heavy sets).
   - `--jobs 3` runs 3 Blender processes at once if your GPU has VRAM to spare (8 GB+: try 3).
   - Stopped halfway? Run it again: finished frames are kept.
   - Frames done, just redoing captions/sound? `--finish-only`.
