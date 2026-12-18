#!/usr/bin/env bash
# One-time setup for the collage ad engine: python packages, the offline voice models, and the fonts.
# Safe to run again: anything already present is skipped.
set -e
MODELS="${AD_MODELS:-$HOME/.cache/ad-models}"
FONTS="${AD_FONTS:-$HOME/.cache/ad-fonts}"
mkdir -p "$MODELS" "$FONTS"

pip install -q kokoro-onnx faster-whisper "av<19" soundfile librosa scipy pillow numpy onnxruntime transformers
# The painted reels (ads/engine/painted.py, paint.py): a depth model for the camera, an image model for the paintings
pip install -q opencv-python-headless openvino-genai openvino-tokenizers huggingface_hub

for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s "$MODELS/$f" ] || curl -sSL -o "$MODELS/$f" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f"
done

# The narrator (Chatterbox Turbo, MIT licence). About 3.4 GB, downloaded once.
CB="$MODELS/chatterbox-turbo"; HF="https://huggingface.co/ResembleAI/chatterbox-turbo-ONNX/resolve/main"
mkdir -p "$CB/onnx"
for f in tokenizer.json tokenizer_config.json config.json generation_config.json preprocessor_config.json; do
  [ -s "$CB/$f" ] || curl -sSL -o "$CB/$f" "$HF/$f"
done
for m in speech_encoder embed_tokens conditional_decoder language_model; do
  for ext in onnx onnx_data; do
    [ -s "$CB/onnx/$m.$ext" ] || curl -sSL -o "$CB/onnx/$m.$ext" "$HF/onnx/$m.$ext"
  done
done

for fam in "Special+Elite" "IM+Fell+English+SC" "IM+Fell+English:ital@1" "Playfair+Display:wght@900" "Courier+Prime:wght@700" \
           "Anton" "Abril+Fatface" "Bebas+Neue" "DM+Serif+Display" "Montserrat:wght@800" "Inter:wght@400" "Inter:wght@700"; do
  name="$(echo "$fam" | sed 's/[+:@=]/_/g').ttf"
  [ -s "$FONTS/$name" ] && continue
  url="$(curl -s "https://fonts.googleapis.com/css2?family=$fam" | grep -o 'https://fonts.gstatic.com[^)]*' | head -1)"
  [ -n "$url" ] && curl -s -o "$FONTS/$name" "$url"
done

# Depth Anything V2 small (Apache 2.0, about 99 MB): gives each painting a slow 3D camera move
DA="$MODELS/depth-anything-v2-small"; mkdir -p "$DA"
[ -s "$DA/model.onnx" ] || curl -sSL -o "$DA/model.onnx" "https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx"

command -v ffmpeg >/dev/null || echo "ffmpeg is missing: install it before rendering"
echo "models: $(ls "$MODELS" | wc -l) entries in $MODELS, narrator: $(du -sh "$CB" | cut -f1) (about 3.4G expected)"
echo "fonts:  $(ls "$FONTS" | wc -l) files in $FONTS (12 expected)"
echo "painter: only needed for new paintings. Fetch it once (about 4.5 GB) with: python ads/engine/paint.py get"
