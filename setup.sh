#!/usr/bin/env bash
# Restores what git leaves out. Put the original clip at src/video.mp4 first.
set -euo pipefail
cd "$(dirname "$0")"
[ -f src/video.mp4 ] || { echo "Put the original clip at src/video.mp4 first"; exit 1; }
mkdir -p models work/full
pip install sherpa-onnx onnxruntime opencv-python-headless scipy soundfile bpy
(cd reel && npm ci && ln -sfn ../work/cut cut && ln -sfn ../work/full full)
cd models
B=https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models
[ -f rvm_mobilenetv3_fp32.onnx ] || curl -fL -O https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx
for m in sherpa-onnx-whisper-turbo sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-int8-2025-11-12; do
  [ -d $m ] || curl -fL $B/$m.tar.bz2 | tar xj
done
cd ..
ffmpeg -v error -y -i src/video.mp4 -ac 1 -ar 16000 work/a16.wav
python3 work/matte.py 0 680 & python3 work/matte.py 680 1365 & wait
python3 work/clean.py
