cd "$(dirname "$0")"; mkdir -p seg7;k=$1
for j in $(seq $k 4 11); do A=$((j*39)); B=$(((j+1)*39)); [ $B -gt 461 ] && B=461; PT=$((8500+k)) PG=scene6.html OUT=seg7/s$(printf %02d $j) A=$A B=$B node shoot6.cjs full 16 >> seg7/log$k 2>&1; done
