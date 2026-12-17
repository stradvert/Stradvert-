#!/usr/bin/env bash
# One-time setup for the collage ad engine: python packages, the offline voice model, and the fonts.
# Safe to run again: anything already present is skipped.
set -e
MODELS="${AD_MODELS:-$HOME/.cache/ad-models}"
FONTS="${AD_FONTS:-$HOME/.cache/ad-fonts}"
mkdir -p "$MODELS" "$FONTS"

pip install -q kokoro-onnx faster-whisper "av<19" soundfile librosa scipy pillow numpy

for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s "$MODELS/$f" ] || curl -sSL -o "$MODELS/$f" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f"
done

for fam in "Special+Elite" "IM+Fell+English+SC" "IM+Fell+English:ital@1" "Playfair+Display:wght@900" "Courier+Prime:wght@700" \
           "Anton" "Abril+Fatface" "Bebas+Neue" "DM+Serif+Display"; do
  name="$(echo "$fam" | sed 's/[+:@=]/_/g').ttf"
  [ -s "$FONTS/$name" ] && continue
  url="$(curl -s "https://fonts.googleapis.com/css2?family=$fam" | grep -o 'https://fonts.gstatic.com[^)]*' | head -1)"
  [ -n "$url" ] && curl -s -o "$FONTS/$name" "$url"
done

command -v ffmpeg >/dev/null || echo "ffmpeg is missing: install it before rendering"
echo "models: $(ls "$MODELS" | wc -l) files in $MODELS"
echo "fonts:  $(ls "$FONTS" | wc -l) files in $FONTS (9 expected)"
