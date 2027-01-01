# bash setup_ears.sh : once per fresh run. Free speech reader used by check.sh and split.py
cd "$(dirname "$0")"; mkdir -p ears; cp split.py words.py ears/; cd ears
pip install --break-system-packages -q sherpa-onnx==1.12.40 soundfile numpy scipy opencv-python-headless pillow 2>&1 | tail -1
[ -d sherpa-onnx-whisper-base.en ] || { curl -sfL -o w.tbz https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-base.en.tar.bz2 && tar xjf w.tbz && rm w.tbz; }
ls -d sherpa-onnx-whisper-base.en
