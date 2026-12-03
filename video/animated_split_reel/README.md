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

## Version 3 (3 Dec 2026): one world, one story

Ryan's notes on v2: "it needs to really tell a story", keep the 2D cartoon from the hook, "leave background ... just
make it better", and the mumbled read-through at about 20 seconds had to go.

- Every beat is now the 1930s rubber hose world from the hook (`comp/hose2.js`), with one cast: the bored viewer on
  his sofa, four ad characters (UGC, talking head, studio, AI) that keel over, a BETTER AD that ages on the spot, a
  title card, cartoon Ryan whose mic arm stretches to each passer-by, the viewer wide awake with a new face on his
  phone, a train to Manchester and a cash register rolling to $164K, a factory with a RUN THE ADS plunger, and the
  phone ringing before Ryan turns up at the door with a FREE CONCEPT. Beats change with an iris, like the period.
- Mumbled takes: read-throughs sit about 5 dB below performed takes (-19 to -21 dBFS against -14). Measure every
  piece and swap any quiet one for a performed take; cut long pauses inside a take.
- Cut points snap to the quietest 10 ms within 70 ms. Words cut off at the end of a piece are muted and dropped
  from the captions (`fragments.json`).
- `bgswap.py`: Robust Video Matting on the bottom panel. The `room` look keeps his room, grades him (balance, lifted
  mids, clean whites, less red in the skin, local contrast) and sets the room a stop darker, slightly defocused,
  window pulled back, vignetted. `sky` (his own LA sunset b-roll) and `studio` (white seamless in code) are there too.
- Captions sit on a dark strip at the bottom of the panel, never on his face.

## Version 4 (3 Dec 2026): eye contact, or a cartoon covers it

Ryan's note on v3: the "problem your product solves" line was not delivered properly; every take on screen must be
him looking into the lens, and anywhere he is not, b-roll or animation takes over.

- The street line is now the on-camera take ("we are asking questions about a problem that your product solves").
- Eye-line check: contact sheets of the eye region at 5 fps for the whole cut, then 10 fps strips on anything doubtful.
  A single closed frame is a blink and stays; two or more frames looking down or away is a look-away.
- `maketakeover.py` maps the raw-time look-aways onto the cut (padded, stretched to a piece edge when it nearly
  reaches one, close ranges merged) and writes `takeover.json`. Over those ranges the face panel cuts to a crisp
  close-up of the same cartoon scene, re-drawn at 1.45x to 1.7x (not an upscaled bitmap), with a small rubber punch
  in, a slow push and a pan where the action moves. `sound.py` adds a whip and a click on each cut in.
- `fragments.py` rebuilds `words_cut.json` and `fragments.json` after every re-cut.

## Version 5 (3 Dec 2026): clean edits, a proper ending

Ryan's note on v4: "the ending is shit it sounds like u cut me off", and the cuts were rough.

- Cause: the long transcript's word times are up to 0.3 s off (early at the start of a phrase, late inside one), and
  the old snap-to-quietest-point moved edges into words. Results: "Poten-", "UG-", clipped "weeks", "filming", "All",
  and the fragment muter silenced real syllables ("hour", "days", "streets").
- Now every edge is set on the waveform (`tools/env.py start:end` prints a 10 ms level map with the transcript's word
  marks) and proven by transcribing the first and last second of the piece on its own (`tools/clips.py a-b`).
  Cut in a gap where there is one; in run-on speech cut on a stop or fricative onset (s, f, k), never vowel to vowel.
- Where cutting a filler word left a vowel-to-vowel join, the filler stays ("So the fix actually isn't better ads",
  "we are actually asking"). The CTA is one continuous take, "All you do is run the ads, so book a call right now and
  we'll turn up with a free concept for you on the spot.", split into two beats inside the piece (`cut.py` splits).
  The old ending stopped on "concept" while he carried on talking, which is why it sounded cut off.
- `words_pieces.py` transcribes each piece alone for caption and cue timing; nothing is muted any more.
- Alternate pieces punch in 12 % (eye line held), so the jump cuts between takes read as deliberate.
- His eyes drop on "on the spot", so the ending cuts to a close-up of the door and the FREE CONCEPT, then the end card.

## Hook-test variants (3 Dec 2026)

Three openings of the same ad for trial reels, so the hook is the only thing that changes:

- A: v5 as signed off, opens on the CPA line.
- B: drops the hook piece and opens on "Every creative dies in about three weeks." (about 41 s). The first 2.5 s is
  already a cartoon takeover (he looks away on that line), so the opening frame is all cartoon.
- C: opens on the proof ("We went to Manchester for one hour...") and then plays the CPA hook and the rest (48.6 s).

`make_variant.py <dir> <piece order> [piece:zoom,...]` re-orders whole pieces of the v5 timeline: it slices the v5
graded panel and voice by frame, shifts the words, takeovers and tally onsets, and links the shared code into `<dir>`.
No edge moves, so every join is a join that already passed the clip check. Where the new order would put two pieces
with the same punch-in next to each other, the named pieces are re-cropped from the 4K raw at the given zoom (eye
line held) and graded again with `bgswap.py`. C uses `12:1.12,13:1.0,14:1.12`. The opening beat never irises in
(`main.js`), and the beat whoosh and the hook cues only play for beats that exist and are not the opener (`sound.py`).
Then run steps 5, 6, 8 (without bgswap) and 9 inside `<dir>` on its own port.

## Steps

1. Raw into `src/raw.mp4`, transcribe it (`../square_trailer_edit/tr.py` or any word-level transcript) to `words.json`.
2. Edit `CUTS` in `cut.py` (beat, raw start, raw end, set with `tools/env.py` and checked with `tools/clips.py`) and run it: `parts/`, `base.mov`, `voice.wav`,
   `segs.json`, `words_cut.json`. The 9:16 window is centred on the head found by Robust Video Matting. Then
   `python3 words_pieces.py`, check the eye line, list the look-aways in `maketakeover.py` and run it.
3. `python3 onsets.py` (librosa syllable onsets for the tally marks).
4. Copy the brand fonts into `comp/fonts/`, link pixelfx into `comp/pixelfx`, and
   `npm i @fontsource/shrikhand @fontsource/im-fell-english-sc @fontsource/playfair-display-sc` inside `comp/`.
5. Serve the folder (`python3 -m http.server 8765`) and render stills first:
   `node render.mjs 8765 layer_test 60,330,600` then `python3 compose.py still layer_test 60,330,600 stills`.
6. Full layer: `node render.mjs 8765 layer all 0 1170` and `node render.mjs 8765 layer all 1170` in parallel
   (about a minute for 78 seconds).
7. Manim morph: `manim -t --format=png-sequence -0 5 -r 1080,1920 --fps 30 fixscene.py Fix`, then copy its frames to
   `manim/<global frame>.png`.
8. `LOOKS=room python3 bgswap.py full`, `WIDE=wide_room.mov python3 compose.py full layer - video_only.mp4`, `python3 sound.py`, then mux with ffmpeg (about -14 LUFS).
9. Check a frame sheet of the whole file and re-transcribe the mix before sending.

## Lessons

- When one ffmpeg call writes two filtered outputs, do not also `-map 0:v:0`: the raw 4K stream lands in the first
  output and the join picks it up.

- Word lookups match exactly first. A prefix match made "we" find "went" and started a scene 4 seconds early.
- Manim waits on a still scene write no frames in `png-sequence` mode: keep one mobject with an updater in the scene.
- `TransformMatchingShapes` fails with `fade_transform_mismatches=True` on Text in Manim 0.22. Leave it off.
- Pixel sprites at 1x on a 270 px buffer read as specks on a phone. Draw them at 2x.
- No beat-change flash on frame 0: it washes out the thumbnail.
