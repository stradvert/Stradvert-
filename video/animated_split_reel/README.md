# Animated split reel (cartoon panel over a talking head)

Built on 2 to 3 Dec 2026 from the "run the ads" Osmo raw (a 7 minute take of a Stradvert sales ad). Output is
1080x1920, 45 seconds: the best take of each line, a cartoon panel on the top 900 px, the speaker in a
head-and-shoulders frame on the bottom 1020 px, word-by-word captions on a dark strip just above his head, and an end
card with stradvert.org. A first 78 second cut also had a Roamless beat and a silent film origin story
(`comp/silent.js`, still in the folder).

Framing (Ryan, 3 Dec 2026: "framing is awful" on the first cut): the bottom panel is cut from the 4K source as a
2160x2040 window scaled to 1080x1020, centred on the head, so the whole face, chin and shoulders show. Never push the
tight 9:16 frame down under the panel: it cuts the mouth off. Keep the same framing on every beat.

Every beat is drawn in code. No stock footage, no generated imagery. The looks follow the style guides in
Lemo-Opuscar (`/opt/creative-tools/lemo-opuscar/styles/<slug>/STYLE.md`), the pixel effects come from the pixelfx
library, the type morph is Manim, and librosa times the tally marks and ducks the effects under the voice.

| Beat | World | File |
| --- | --- | --- |
| Hook (CPA, 11 times, bored by the fourth) | 1930s rubber hose cartoon: viewer on a sofa, tally board, shrugging robot | `comp/hose.js` |
| Every creative dies in three weeks | 16-bit pixel game: four party members KO'd with pixelfx poofs | `comp/pixel.js` |
| The fix | Manim: BETTER ADS struck, letters morph into ADS THAT DON'T GET OLD | `fixscene.py` |
| Real people, real streets | Flat street, the mic hops from person to person | `comp/crowd.js` |
| Every face is different | A crowd of 60 different faces, each jumps into its own ad tile | `comp/crowd.js` |
| Roamless, 16 months | Pixel save screen: month counter, phone inside a pixelfx divine shield | `comp/pixel.js` |
| Origin story | Full-screen 1920s silent film: cruise ship stage, lights out, laptop, the stumble | `comp/silent.js` |
| Manchester, $164k in 30 days | Pixel quest: walk to the sign, chest, coins, quest banner, then the real screenshot | `comp/pixel.js`, `comp/main.js` |
| Done for you | Assembly line: three stations, crew badges, the RUN THE ADS button, pixel confetti | `comp/line.js` |
| CTA | Pixel chest and loot beam, FREE CONCEPT scroll, then the end card | `comp/pixel.js`, `comp/main.js` |

## Steps

1. Raw into `src/raw.mp4`, transcribe it (`../square_trailer_edit/tr.py` or any word-level transcript) to `words.json`.
2. Edit `CUTS` in `cut.py` (beat, raw start, raw end on word edges) and run it: `parts/`, `base.mov`, `voice.wav`,
   `segs.json`, `words_cut.json`. The 9:16 window is centred on the head found by Robust Video Matting.
3. `python3 onsets.py` (librosa syllable onsets for the tally marks).
4. Copy the brand fonts into `comp/fonts/`, link pixelfx into `comp/pixelfx`, and
   `npm i @fontsource/shrikhand @fontsource/im-fell-english-sc @fontsource/playfair-display-sc` inside `comp/`.
5. Serve the folder (`python3 -m http.server 8765`) and render stills first:
   `node render.mjs 8765 layer_test 60,330,600` then `python3 compose.py still layer_test 60,330,600 stills`.
6. Full layer: `node render.mjs 8765 layer all 0 1170` and `node render.mjs 8765 layer all 1170` in parallel
   (about a minute for 78 seconds).
7. Manim morph: `manim -t --format=png-sequence -0 5 -r 1080,1920 --fps 30 fixscene.py Fix`, then copy its frames to
   `manim/<global frame>.png`.
8. `python3 compose.py full layer manim video_only.mp4`, `python3 sound.py`, then mux with ffmpeg (about -14 LUFS).
9. Check a frame sheet of the whole file and re-transcribe the mix before sending.

## Lessons

- When one ffmpeg call writes two filtered outputs, do not also `-map 0:v:0`: the raw 4K stream lands in the first
  output and the join picks it up.

- Word lookups match exactly first. A prefix match made "we" find "went" and started a scene 4 seconds early.
- Manim waits on a still scene write no frames in `png-sequence` mode: keep one mobject with an updater in the scene.
- `TransformMatchingShapes` fails with `fade_transform_mismatches=True` on Text in Manim 0.22. Leave it off.
- Pixel sprites at 1x on a 270 px buffer read as specks on a phone. Draw them at 2x.
- No beat-change flash on frame 0: it washes out the thumbnail.
