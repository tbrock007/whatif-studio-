#!/bin/bash
# build.sh <name> <scene.html> <mk.py> <frames> : full render and composite
cd "$(dirname "$0")"; python3 -c "import json;json.dump([i/30 for i in range(900)],open(\"frames.json\",\"w\"))"; N=$1; SC=$2; F=$4; python3 ${N}_def.py; python3 ${N}_mix.py; python3 $3; rm -rf sg_$N; mkdir sg_$N; P=$(((F+11)/12))
one(){ k=$1; for j in $(seq $k 4 11); do A=$((j*P)); B=$(((j+1)*P)); [ $B -gt $F ] && B=$F; PT=$((8800+k)) PG=$SC OUT=sg_$N/s$(printf %02d $j) A=$A B=$B node shoot6.cjs full 16 >> sg_$N/log$k 2>&1; done; }
for k in 0 1 2 3; do one $k & done; wait
NAME=$N PG=$SC F=$F node px.cjs; grep -h "ERR" sg_$N/log*
for f in sg_$N/s*.mp4; do echo "file '$(basename $f)'"; done > sg_$N/list.txt; ffmpeg -y -v error -f concat -i sg_$N/list.txt -c copy ${N}_town.mp4
python3 comp.py $N
