#!/bin/bash
# tightens the pauses. raw takes stay in audition/raw_*.mp3
cd "$(dirname "$0")/audition"
ffmpeg -y -v error -i raw_n1.mp3 -filter_complex "[0]atrim=0:4.56,asetpts=N/SR/TB,afade=out:st=4.50:d=0.05[a];[0]atrim=5.14:7.76,asetpts=N/SR/TB,afade=in:d=0.03[b];[a][b]concat=n=2:v=0:a=1,atempo=1.06,apad=pad_dur=0.15" n1.mp3
ffmpeg -y -v error -i raw_n2.mp3 -filter_complex "[0]atrim=0.03:1.20,asetpts=N/SR/TB,afade=out:st=1.12:d=0.05[a];[0]atrim=1.62:5.2,asetpts=N/SR/TB,afade=in:d=0.03[b];[a][b]concat=n=2:v=0:a=1,apad=pad_dur=0.15" n2.mp3
