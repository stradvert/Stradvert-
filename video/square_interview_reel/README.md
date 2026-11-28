# Square interview reel: one answer, three hooks, brand facing

First used 28 Nov 2026 on a sit-down interview filmed in landscape. Ryan asked for "one good with 3 hook variations"
to post as trials, "square within portrait" for Instagram, LinkedIn and X, in a style that is "not quite my minimal
edit style but also not as drastic as the high production style". Then: "I want this to be brand facing stuff, not to
attract people who wanna do UGC".

Output is 1080x1920. The picture is a 1080 square at y 480 to 1560 cut from the 1920x1080 footage, and the hook sits
above it as a headline pill with a bracketed line under it. Everything that matters is inside the centre 4:5. Nothing
branded shows while the video plays: the logo and stradvert.org arrive on an end card over the dimmed picture (see
"No branding until the end" below).

No footage, frames, transcripts, edit lists or `data.json` live in this repo.

## Shape that worked (29 s, plus a 1.6 s end card)

- **One body, three hooks.** Each hook is a line lifted out of the body and moved to the front, so nothing is said
  twice. The versions share every other piece, which keeps the test fair: only the first seconds change.
- **Brand facing cut of creator advice.** Keep the lines about what brands look at and what the platform rewards, plus
  the client result. Drop the lines that coach creators (how to pitch, retainers) and anything that would read badly
  to a marketer. The result line works as the hook in one version and as the closer in the other two.
- **Pieces chosen from the audio first.** Pick and check every cut on the audio (strip, aligner, cut check) before
  touching the picture. If the audio came as a separate file, measure its offset against the video's own track and
  cut from the video's track.

## Style (halfway)

- Wide shots put the speaker on the right of the square and graphics in the left column. Close shots centre the face
  and only use a pill at the top. Alternating wide and close hides the jump cuts.
- Graphics, all driven by `data.json`: stat card (label, number that counts up, a chip, a phone card playing the
  client's ad), strike pill (a phrase that gets struck through), big word, metric panel with rows that land on the
  words, a wall of ad tiles that fills, a stage where one tile gets a red X, then 2x, 3x, 4x, then the winner glows.
- Word-by-word captions in the minimal style at the bottom of the square. Light synthesised beat, pops and hits on the
  graphics (`score.py`).

## Files

- `pool.py`: piece list (`PC`), `extract` pulls every needed frame once into `pool/` by source frame number, `variant`
  builds one version's voice and `segs_out.json`. Versions share the pool, so three versions cost one set of frames.
- `comp.html`, `render.js`: composition and renderer. Each version folder links `pool/`, `tiles/`, `assets/`, `fonts/`.
- `score.py <version>`: music and effects from the cue times. Mix with `../counter_reel/level.py` and `mix.sh`.

## data.json

| field | meaning |
| --- | --- |
| `shots` | `{t0, t1, f0, k0, n, z0, z1, fx, fy, sx, sy, pop, steps}`: `k0` is the first source frame in `pool/`; the point `fx, fy` of the 1920x1080 source sits at `sx, sy` of the square |
| `headline` | `{lines, sub}`: the pill above the square (`**word**` gets the yellow wipe) and the bracketed line |
| `caps`, `capEnd` | caption groups `[[word, time], ...]` |
| `stat` | `{tag: {s, text}, num: {s, e, to, prefix}, chip: {s, text}, card: {s, dir, n, fps}, e}` |
| `strike`, `big` | `{s, at, e, text}` and `{s, e, text}` |
| `dash` | `{s, e, title, bars, rows: [{label, s}]}` |
| `tiles`, `walls`, `stages` | tile clips `{dir, n}` (15 fps frames in `tiles/<dir>/`), walls `{s, e, tiles, times}`, stages `{s, e, tiles, xAt, counts: [[t, n]], winAt}` |
| `shade`, `flashes`, `whips`, `stickers` | left column shade windows, white flashes, zoom-blur cuts, emoji |
| `outro` | `{s}`: when the end card starts (the picture dims, the logo and the link pop in). Add its length to `total` |

## Rules that came up

- **Numbers.** A spoken result can be loose ("in one hour"). Put the checked wording on screen from the proof vault
  skill, tell Ryan what was changed and why, and do not add numbers he does not say.
- **Prices stay out.** An answer about what a client paid is not used, however good the hook is.
- **Tiles are his shoots and his clients' ads only**, each clip once. Say where each came from in the reply.
- **A count-up shows numbers on the way to the spoken one.** Keep it under a second.
- **No branding until the end.** The first cut had the logo on top, a yellow progress bar and the link under the
  picture. Ryan: "take off my logo and the yellow bar", it "still needs to look like my video", "dont have website or
  any brandy stuff til end". Now the logo and the link only appear on the end card. The yellow highlight inside the
  headline stayed.
