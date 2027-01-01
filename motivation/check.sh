# bash check.sh video.mp4 : words (whole, then the quiet half), loudness, length
cd "$(dirname "$0")/ears" || { echo "run bash setup_ears.sh first"; exit 1; }; ffmpeg -y -v error -i ../$1 -ac 1 -ar 16000 _f.wav; ffmpeg -y -v error -ss ${2:-13.5} -i _f.wav -t 6 _q.wav
echo "== $1"; python3 words.py _f.wav 2>/dev/null | tail -8; echo "-- quiet half"; python3 words.py _q.wav 2>/dev/null | tail -4
ffmpeg -hide_banner -i ../$1 -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|Peak:"; ffprobe -v error -show_entries format=duration,size -of csv=p=0 ../$1
