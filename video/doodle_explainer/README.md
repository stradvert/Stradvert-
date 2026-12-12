# Doodle explainer

A reel told over crumpled paper: a two-line headline per beat, line art that draws on as the words are said, pixel-font
labels, white tags, yellow stamps, real clips as taped photos, and a flat cartoon of Ryan popping up in the corner.
Built on 12 Dec 2026 for his origin story, from a reference reel he liked. His colours: yellow `#FCEF00`, near black, white.
No anime, no hearts, no kaomoji (his note, see CLAUDE.md).

Everything is drawn in a browser page and screenshotted frame by frame, so it is deterministic and fast
(1165 frames at 1080x1920 in about two minutes).

## Steps (in a scratch folder, never in the repo)

1. `python3 paper.py assets/paper.jpg` makes the paper.
2. `python3 char.py assets` writes the character SVGs (six expressions), then `node rast.js assets assets/char_*.svg`
   makes transparent PNGs.
3. Edit `clips.py` (source, start, frames, crop, size for each taped photo) and run it: JPG frames into `clips/<name>/`.
   Crop out any logo burned into a clip.
4. Copy `page.example.html` to `page.html` and rewrite `build()`: one block per beat, with frames taken from the word
   times of the cut's sound. Helpers: `headline`, `draw` (paths that draw on), `label`, `tag`, `stamp`, `bigPink`
   (the big yellow number), `photo` (a taped clip, or `bare` inside a drawn phone), `chibi` (the character, by expression),
   `shake`. Fix the font paths at the top for your folder.
5. `node render.js stills look 0,160,...` for stills of every beat. Look at them before the full render.
6. `node render.js video pic.mp4 0 <frames>`, then count the frames (`ffprobe -count_frames`) against the cut,
   and mux the approved sound with `-c copy`.

## Checks

Frame count equals the cut. A 1 fps sheet of the finished file. Loudness and peak of the sound. Every on-screen
string scanned for em and en dashes. Any number on screen is spoken.
