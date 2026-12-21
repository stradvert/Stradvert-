# Pictogram explainer engine

The monochrome pictogram style (dark dot grid, pawn figures, pills, counters, typed boxes), built for the cruise clip brand-owner video, 21 Dec 2026. Style rules are in `content/youtube/study/motion-graphics-blueprint.md`, section 8.

## Files

- `main.js`: the 2D canvas engine and the cruise video's scenes. Primitives: `fig`, `pill`, `num`, `label`, `box`, `typed`, `check`, `bubble`, `stack`, `stat`, `brackets`, `mic`, `feedCard`, `hookPill`. Timing lives in `VO` (narration start times) and `SC` (scene ranges). `src(t)` maps output time to footage time.
- `index.html`: 1080x1920 canvas, loads Inter from `fonts/` (download Inter 4.0 from the rsms/inter GitHub release, weights 500 to 900).
- `drive.js`: Playwright driver. `node drive.js test 100,340` renders single frames, `node drive.js full 0 332` renders a range to `frames/NNNN.jpg` and skips frames that exist. Run four ranges in parallel.
- `say.py` and `lines.json`: narration with kokoro-onnx (`pip install kokoro-onnx`, model files from the kokoro-onnx GitHub release). `python3 say.py bm_george 1.0 george lines.json`.
- `audio.py`: builds the mix (footage audio ducked under narration, drone pad, ticks on counters, blips on pills, dings on ticks, thumps on scene changes).

## Run

1. Extract footage frames to `v/0001.jpg` onward at 1080x1920 and a 48 kHz mono wav of its audio.
2. Serve the folder: `python3 -m http.server 8771 --bind 127.0.0.1`.
3. Render frames, build the mix, then mux: `ffmpeg -framerate 30 -i frames/%04d.jpg -i mix.wav -c:v libx264 -crf 17 -maxrate 20M -bufsize 40M -pix_fmt yuv420p -c:a aac -b:a 256k -af loudnorm=I=-14:TP=-1 out.mp4`.
4. Review a contact sheet of every 9th frame and transcribe the final audio before sending.

Footage, frames and mp4s stay out of git.
