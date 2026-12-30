cd "$(dirname "$0")"; mkdir -p seg8;k=$1
for j in $(seq $k 4 11); do PT=$((8700+k)) PG=scene8.html OUT=seg8/s$(printf %02d $j) A=$((j*38)) B=$(((j+1)*38)) node shoot6.cjs full 16 >> seg8/log$k 2>&1; done
