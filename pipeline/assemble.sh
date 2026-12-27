#!/usr/bin/env bash
# frames folder -> <name>.p00.mp4, .p01.mp4 ... each under GitHub's 100 MB file cap, published one by one
set -euo pipefail
D="$1"; NAME="$2"; N=240; mkdir -p parts; ls "$D" | sort > /tmp/all; wc -l < /tmp/all; split -l $N -d -a 2 /tmp/all /tmp/part_
for p in /tmp/part_*; do
  k=${p##*_}; sed "s#.*#file '$PWD/$D/&'\nduration 0.0416667#" "$p" > /tmp/c.txt; q=11
  while :; do
    ffmpeg -y -v error -f concat -safe 0 -i /tmp/c.txt -vf fps=24 -frames:v "$(wc -l < "$p")" -c:v libx264 -crf $q -preset medium -pix_fmt yuv420p "parts/$NAME.p$k.mp4"
    [ "$(stat -c%s "parts/$NAME.p$k.mp4")" -lt 90000000 ] && break; q=$((q+2))
  done
  echo "$k crf $q $(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "parts/$NAME.p$k.mp4") frames"; bash pipeline/publish.sh "parts/$NAME.p$k.mp4"
done
