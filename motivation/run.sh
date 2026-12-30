#!/bin/bash
# full build: audio -> scene -> frames -> captions + nature clips -> finished mp4
cd "$(dirname "$0")"; set -e
python3 leave_mix.py          # cuts the voice, mixes sound, writes leave.json, leave_cues.js, frames.json
python3 mk6.py                # writes scene6.html from scene5.html
rm -rf seg7; mkdir seg7
for k in 0 1 2 3; do bash r8.sh $k & done; wait
node pup.cjs                  # where her pupil is on screen, for the eye transition
for f in seg7/s*.mp4; do echo "file '$(basename $f)'"; done > seg7/list.txt
ffmpeg -y -v error -f concat -i seg7/list.txt -c copy leave_town.mp4
python3 v9.py                 # writes nobody-ever-leaves.mp4
