# Manim data layers behind the speaker

A short example built on 2 Dec 2026 from the Koh Samui "view" video: three data beats (the more polished the more
fake, 62% of Americans, 82% think against 45% do), each drawn with [Manim](https://www.manim.community) behind the
speaker, with word-by-word captions in front. 21 seconds, 1080x1920, voice plus light effects, no music.

It keeps the frame of the square trailer edit (`video/square_trailer_edit` on the video branch): the picture is a
1080x1080 square at y 480 to 1560, and everything that matters sits inside the centre 4:5 (y 285 to 1635).

No footage, frames, mattes, transcripts, models or renders live here. The repo is public.

## How it is put together

| Layer | Made by | Notes |
| --- | --- | --- |
| Picture square | `comp.py` | Square crop per shot, graded, dimmed on the left so the chart reads |
| Charts and header type | `scene.py`, class `Back` | Transparent Manim layer, goes behind the speaker |
| Speaker cut-out | `tools/matte.py` | Robust Video Matting alpha, plus a soft shadow thrown onto the charts |
| Captions | `scene.py`, class `Caps` | Transparent Manim layer, goes in front |
| Sound | `snd.py` | His voice, cuts faded, plus quiet synthesised ticks, whooshes and thumps on the moves |

One clock drives every move, and every move takes its time from the word-level transcript, so a number lands on the
frame it is spoken.

## Steps

1. Raw into `src/raw.mp4`. Cut each shot to `parts/<key>.mov` (30 fps) and list the shots in `tools/shots.py`: key,
   first frame, end frame, scene, square crop x0 in the source, grade look. Join them to `cut.mov`, then
   `ffmpeg -i cut.mov -q:v 2 fr/%05d.jpg` and `ffmpeg -i cut.mov -vn -ac 1 -ar 16000 a16.wav`.
2. `python3 tools/tr.py a16.wav words_cut.json medium.en` and read the transcript against what is said.
3. `python3 tools/matte.py` (needs `models/rvm_resnet50_fp32.onnx`, about a third of a second per frame on 4 cores).
4. `python3 fonts.py <folder with the brand woff2 fonts>` then `fc-cache -f`.
5. Write the scenes in `scene.py`. `./still.sh 2.9 9.5 20.8` renders single frames into `stills/`. Look at them
   before any full render: type beside the head, never on the face.
6. Full layers, one PNG per frame:
   `manim -t --format=png-sequence -0 5 -r 1080,1920 --fps 30 --disable_caching --media_dir full_back scene.py Back`
   and the same with `full_caps` and `Caps`.
7. `python3 comp.py full <back png folder> <caps png folder> video_only.mp4`
8. `python3 snd.py`, then mux `video_only.mp4` with `mix.wav` (H.264, AAC, about -14 LUFS).
9. Check the finished file: a frame sheet across the whole video, full size frames at each big move, loudness, and
   the text rules below.

## Rules kept from the repo notes

- Only words and numbers that are spoken appear on screen. No tick numbers on axes, no gap figure nobody says.
- No em dashes or en dashes in any on-screen text.
- No logo, link or progress bar over the running video in this example.
- No generated imagery and no stock footage.

## What went wrong on the first build (so it does not happen twice)

- `--format=png` writes only the last frame. Use `png-sequence`. `comp.py` refuses a layer that does not have one
  numbered PNG for every frame.
- Manim repaints only the mobjects from the first one with an updater onward. The driver mobject is added first in
  both scenes, or nothing moves in a full render while single stills look fine.
- Whatever is on screen when `play()` starts is drawn on every frame. The holders start empty.
- `DecimalNumber` needs LaTeX. The counters are pre-built `Text` objects, one per value.
- A frame sheet caught all three. Never send a render that has only been checked on stills.

## Needs

Python: `manim librosa faster-whisper onnxruntime opencv-python-headless pillow fonttools brotli numpy scipy`.
System: `libpango1.0-dev` (Manim text), ffmpeg. Grade looks come from `grade.py` in the square trailer edit if it is
on the path, with a plain fallback in `comp.py`.
