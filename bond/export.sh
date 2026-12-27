#!/usr/bin/env bash
# Full render of the second reel (resumable). Needs Playwright with Chromium.
set -euo pipefail
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); mkdir -p work/full out
(cd reel && exec python3 -m http.server 8124 >/dev/null 2>&1) & SRV=$!; trap "kill $SRV" EXIT; sleep 1
frames(){ local p=(); for w in 0 1 2 3; do (cd reel && exec node frames.js ../work/full 10 30 0 $1 $w 4) & p+=($!); done; for x in "${p[@]}"; do wait $x; done; }
frames 2.4
(cd reel && node ui.js ../work/uiseq full 0 70)
frames 40
echo "scenes $(ls work/full/*.jpg | wc -l)"
python3 ../reel/desk.py -- work/uiseq work/desk anim 20 100 70 > work/desk.log 2>&1
echo "desk $(ls work/desk/*.png | wc -l)"
