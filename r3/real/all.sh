#!/usr/bin/env bash
# everything after the scenes are designed: frames, captions, finishing, desk, sound, encode. Resumable.
set -euo pipefail
cd "$(dirname "$0")/.."; export NODE_PATH=$(npm root -g)
bash real/render.sh; for r in 0:0:139 1:129:240 2:230:330 3:320:539; do IFS=: read s a b <<<"$r"; for f in $(seq -f %05g $a $b); do [ -s work/real/$s/$f.png ] || { echo "missing $s/$f"; exit 1; }; done; done
(cd reel && exec python3 -m http.server 8125 >/dev/null 2>&1) & SRV=$!; trap "kill $SRV" EXIT; sleep 1
node real/caps.js work/caps; python3 real/grade.py
rm -rf work/uiseq work/desk; (cd reel && node ui.js ../work/uiseq full 0 70)
python3 ../reel/desk.py -- work/uiseq work/desk anim 20 100 70 > work/desk.log 2>&1
echo desk $(ls work/desk/*.png | wc -l); rm -rf work/final; bash work/finish.sh; echo finished
