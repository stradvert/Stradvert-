#!/bin/bash
# still.sh <time> [<time> ...] : render both layers at each time and composite the frame into stills/t_<time>.jpg
cd "$(dirname "$0")"
for T in "$@"; do
  STILL_T=$T manim -s -t -r 1080,1920 --disable_caching -v ERROR -o back_$T scene.py Back 2>&1 | grep -iE 'error|Traceback|assert' | head -5
  STILL_T=$T manim -s -t -r 1080,1920 --disable_caching -v ERROR -o caps_$T scene.py Caps 2>&1 | grep -iE 'error|Traceback|assert' | head -5
  F=$(python3 -I -c "print(min(627, int(round($T*30))))")
  python3 comp.py still $F media/images/scene/back_$T.png media/images/scene/caps_$T.png stills/t_$T.jpg
done
