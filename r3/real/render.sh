#!/usr/bin/env bash
# all scene frames, resumable: two workers share the machine
cd "$(dirname "$0")/.."; eval "$(python3 - <<'P'
import json
W=json.load(open('reel/edl.json'))['words'];T=lambda s,i:[w for w in W if w['s']==s][i]['a'];C=[0,T(1,0)-.4,T(2,0)-.5,T(3,0)-.1,18.];E=[int(c*30) for c in C]
print('R=('+' '.join(f'{max(0,E[i]-(11 if i else 0))}-{E[i+1]-1}' for i in range(4))+')')
P
)"
w(){ for s in 2 0 3 1; do python3 real/scenes.py -- $s work/real/$s 16 70 ${R[$s]} $1 2 >> work/real_$1.log 2>&1; done; }
echo "${R[@]}"; w 0 & w 1 & wait; echo rendered $(ls work/real/*/*.png | wc -l)
