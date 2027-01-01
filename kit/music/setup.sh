#!/bin/bash
# one command that gets a fresh workspace ready for the music kit and the ear check. free, no account. safe to run twice
set -e
K="$(cd "$(dirname "$0")" && pwd)"; W="${1:-/tmp/song}"; mkdir -p "$W" /tmp/ear
python3 -c "import pedalboard,soundfile,numpy" 2>/dev/null || pip install --break-system-packages -q pedalboard soundfile numpy
python3 -c "import cv2,PIL,scipy" 2>/dev/null || pip install --break-system-packages -q opencv-python-headless pillow scipy   # test frames
python3 -c "import bpy" 2>/dev/null || pip install --break-system-packages -q bpy==5.3.0 || echo "no bpy here: render test frames through hoop.yml"
python3 -c "import sherpa_onnx" 2>/dev/null || pip install --break-system-packages -q sherpa-onnx==1.12.40
cp "$K/render.mjs" "$K/heys.npy" "$W/"
cd "$W"; [ -f package.json ] || echo '{"type":"module","private":true}' > package.json
[ -f node_modules/generaluser/GeneralUser.sf2 ] && [ -d node_modules/spessasynth_core ] || npm i --silent generaluser spessasynth_core
ls -la node_modules/generaluser/GeneralUser.sf2
cd /tmp/ear; B=https://github.com/k2-fsa/sherpa-onnx/releases/download
[ -d sherpa-onnx-whisper-base.en ] || { curl -sfL -o w.tbz $B/asr-models/sherpa-onnx-whisper-base.en.tar.bz2; tar xjf w.tbz; }
[ -d sherpa-onnx-ced-small-audio-tagging-2024-04-19 ] || { curl -sfL -o c.tbz $B/audio-tagging-models/sherpa-onnx-ced-small-audio-tagging-2024-04-19.tar.bz2; tar xjf c.tbz; }
echo "music kit ready in $W, ears ready in /tmp/ear"
