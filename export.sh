#!/usr/bin/env bash
# Full export (hours on CPU, resumable). Run setup.sh first; needs Playwright with Chromium.
set -euo pipefail
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g)
(cd reel && exec python3 -m http.server 8123 >/dev/null 2>&1) & trap "kill $!" EXIT; sleep 1
(cd reel && for w in 0 1 2; do node frames.js ../work/full 10 30 0 40 $w 3 & done; wait)
(cd reel && node ui.js ../work/uiseq full 0 70)
python3 reel/desk.py -- work/uiseq work/desk anim 20 100 70
bash work/finish.sh
