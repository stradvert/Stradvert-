#!/bin/bash
# aud.sh <A|B|C> : run in the project folder. Re-plan the cut for one score (SCORE picks the beat in the cut list, so the montage
# shots follow it), mix it with music_plan_<score>.py, render only the pieces that changed, and keep that version's cut, picture and
# buses under its own name. Then mux_aud.py <score> out.mp4 writes the labelled audition file.
set -e
T=$(dirname "$0")
export SCORE=$1
cp edl.json edl_prev.json
python3 la.py plan 2>&1 | grep TOTAL
python3 la.py audio 2>&1 | tail -1
python3 la.py caps 2>&1 | tail -1
python3 la.py track 2>&1 | tail -1
python3 la.py sides 2>/dev/null | tail -1
python3 la.py cues | tail -1
MUSIC_PLAN=music_plan_$1 MIX_TAG=$1 python3 snd.py 2>&1 | grep final
TODO=$(python3 "$T/reseg.py" seg_edl.json | sed 's/.*to render://')        # seg_edl.json: the cut the pieces in seg/ were rendered for
echo "to render:$TODO"
if [ -n "$(echo $TODO)" ]; then python3 la.py render $TODO | tail -1; else python3 - <<'P'
import json, subprocess, os
B = os.getcwd(); P = json.load(open(B + '/edl.json'))
open(B + '/concat.txt', 'w').write(''.join(f"file 'seg/{p['i']:04d}.mp4'\n" for p in P))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', B + '/concat.txt', '-c', 'copy', B + '/video.mp4'], check=True)
print('video done (no new pieces)')
P
fi
cp edl.json seg_edl.json
cp edl.json edl_$1.json
cp speech.wav speech_$1.wav; cp music.wav music_$1.wav
cp video.mp4 video_$1.mp4
cp mix_raw.wav mix_raw_$1.wav 2>/dev/null || true
ffprobe -v error -show_entries format=duration -of csv=p=0 video_$1.mp4
