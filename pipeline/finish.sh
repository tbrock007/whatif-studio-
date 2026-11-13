#!/usr/bin/env bash
# sfx + mix + composite + mux -> <ep>/<ep>.mp4
set -euo pipefail
EP="$1"; NAME=$(basename "$EP")
python "$EP/sfx.py"
ffmpeg -y -loglevel error -i "$EP/voice.wav" -i "$EP/sfx.wav" -filter_complex \
  "[0:a]aresample=48000[v];[1:a]volume=0.55[s];[v][s]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map "[a]" -ar 48000 "$EP/mix.wav"
if [ -f "$EP/edit.json" ]; then
  F=$(python -c "import sys,json; sys.path.insert(0,'kit'); from edl import EDL; t=json.load(open('$EP/timing.json')); print(EDL('$EP', t[-1]['end']+0.35).ffmpeg_filter())")
  ffmpeg -y -loglevel error -i "$EP/mix.wav" -filter_complex "$F" -map "[aout]" -ar 48000 "$EP/mix_edit.wav" && mv "$EP/mix_edit.wav" "$EP/mix.wav"
fi
python "$EP/compose.py"
ffmpeg -y -loglevel error -i "$EP/video_silent.mp4" -i "$EP/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k \
  -shortest -movflags +faststart "$EP/$NAME.mp4"
ls -la "$EP/$NAME.mp4"
