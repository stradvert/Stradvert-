#!/bin/bash
# Compact copy of a finished video for the Drive folder. The Drive connector in cloud sessions refuses uploads over 10 MB,
# so this makes an HEVC two pass copy sized to 9.3 MB with AAC 128k. The master stays the file sent in chat.
# usage: drive_copy.sh <master.mp4> <out.mp4>   then upload <out.mp4> with the Drive connector (file reference: sha256:<hex>:<absolute path>)
# Check the copy against the master before uploading: ffmpeg -i <out.mp4> -i <master.mp4> -lavfi "[0:v][1:v]ssim" -f null -
set -e
IN="$1"; OUT="$2"; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
VB=$(python3 -c "print(int(9.3*8*1024*1024/float('$D')/1000-128))")
T=$(mktemp -d); cd "$T"
ffmpeg -v error -y -i "$IN" -an -c:v libx265 -preset medium -b:v ${VB}k -x265-params "pass=1:log-level=error" -f null /dev/null
ffmpeg -v error -y -i "$IN" -c:v libx265 -preset medium -b:v ${VB}k -x265-params "pass=2:log-level=error" -tag:v hvc1 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart "$OUT"
cd /; rm -rf "$T"; echo "$(basename "$OUT") video ${VB}k $(stat -c %s "$OUT") bytes"
