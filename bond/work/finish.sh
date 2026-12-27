#!/usr/bin/env bash
# run from bond/: desk composite, sound, encode
set -euo pipefail
mkdir -p out work/final; for f in work/full/*.jpg; do ln -sf ../full/$(basename $f) work/final/; done
rm -f work/final/000[0-6]?.jpg; python3 ../work/comp.py work/desk work/final 70 >/dev/null
python3 work/sound.py
ffmpeg -v error -y -framerate 30 -i work/final/%05d.jpg -i work/mix.wav -frames:v 1200 -t 40 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 18 -maxrate 16M -bufsize 32M -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart out/reel_bond_1080x1920.mp4
