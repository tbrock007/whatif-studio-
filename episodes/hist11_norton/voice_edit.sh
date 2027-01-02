#!/bin/bash
# tightens the pauses in n2 so it fits 12 beats. the raw take stays in audition/raw_n2.mp3. ends n1 cleanly
cd "$(dirname "$0")/audition"
ffmpeg -y -v error -i raw_n2.mp3 -filter_complex "[0]atrim=0.06:1.34,asetpts=N/SR/TB,afade=out:st=1.24:d=0.04[a];[0]atrim=1.72:3.34,asetpts=N/SR/TB,afade=in:d=0.03[b];[0]atrim=3.66:6.80,asetpts=N/SR/TB,afade=in:d=0.03[c];[a][b][c]concat=n=3:v=0:a=1,atempo=1.09" n2.mp3
