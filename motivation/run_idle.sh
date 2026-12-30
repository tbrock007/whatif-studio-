#!/bin/bash
# full build of "kicked for being idle"
cd "$(dirname "$0")"; set -e
python3 idle_mix.py; python3 mk8.py; rm -rf seg8; mkdir seg8
for k in 0 1 2 3; do bash r9.sh $k & done; wait
node pup8.cjs
for f in seg8/s*.mp4; do echo "file '$(basename $f)'"; done > seg8/list.txt
ffmpeg -y -v error -f concat -i seg8/list.txt -c copy idle_town.mp4
python3 v10.py
