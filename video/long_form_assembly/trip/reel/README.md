# Promo reel for a trip long form

A vertical reel (1080 x 1920, about -14 LUFS) that sends people to a long form cut from many clips. It wears that video's look:
its captions, big type for his recorded lines, an X or a tick on each answer, its counters. It teases and resolves nothing.
The card names the platform in words only and shows the channel, the thumbnail and the title. The site stays the only link.

Built the first time on 3 Dec 2026 as two cuts to test: one under thirty seconds and fast, one longer on another angle.

## Files

| File | What it does |
| --- | --- |
| `trip_reel.py` | The engine. `stills`, `check`, `audio`, `render`, `mux`, `full`. Reads `reel_spec.py` beside it and branches on `VARIANT`. |
| `reel_spec.example.py` | The shape of the two cuts. Copy to `reel_spec.py`. |
| `reel_spec.story.example.py` | A reel told as a story around the best line of the long form: the line as the ending, or as the hook. |
| `pcs.py` | For pieces of the long form's cut list: the clip, the clip seconds, each caption word's clip time. |
| `tw.py` | The words heard in a stretch of a clip, from two speech models, with clip times. |
| `runs.py`, `env.py` | The stretches of sound in a piece of a clip, and the level in small steps, to place cuts, lifts and bleeps. |
| `vf.py` | Full vertical frames of clips as one sheet, with a grid, to pick first frames and read box positions. |
| `ks.py`, `keys.py`, `kb.example.py` | A box keyed by hand at a few times and followed between them, for a print that has to be hidden. Writes `mos.json`. |
| `tee.py` | Finds a light print on a dark T-shirt in a frame. A first guess for the boxes, never the last word. |
| `scan.py` | Every shot of a cut as source frames, to read the street behind him. |
| `zoomc.py` | Parts of source frames at full size, to read a sign. |
| `lv.py` | Speech against music in windows of the mix. |
| `bleep_check.py` | What is inside each bleep, and what is heard just before it. |
| `mcrop.py` | Parts of source frames at full size with the big pixels applied, to see that nothing of a hidden print shows. |
| `reel_check.py` | The finished file: lengths, loudness, true peak, two transcripts with a word search, a sheet of frames, the cover frame. |
| `cuts.py` | The finished file again: the frames either side of every cut inside a line, one row a cut. |

Run everything from the long form's build folder (the engine reads its project, look, sounds and voiceover map from there):

```bash
VARIANT=A python3 /path/to/reel/trip_reel.py stills
```

## Order of work

1. Pick the pieces from the long form's cut list (`pcs.py`). A reel reuses moments the long form already carries.
2. First frames: both people in frame, a face and not a back (`vf.py`). The first frame is the cover.
3. Words and levels for each ask (`tw.py`, `runs.py`). A stranger's quiet reply gets a lift, then measure it against the music (`lv.py`).
4. If something is hidden, key the boxes (`ks.py`, `kb.py`) and look at every crop with the pixels applied (`trip_reel.py check`).
5. `scan.py` on each cut, then `zoomc.py` on anything that could be a web address or a number plate.
6. `stills`, then `audio`, then `render`. One render at a time on a four core machine.
7. `bleep_check.py`, `reel_check.py` with the hidden words as arguments, and the long form's `final_check.py` on each finished file.
8. `cuts.py` on each finished file. In every row the old phrase of big type is gone before the yellow bar.
9. A change to the sound only: `audio`, then `mux`. Compare the sound stream's checksum when only the picture changed.

Options the second build added to the engine: a sub shot takes `speed` (0.5 only from a 60 frames a second clip) and `bw`; a hold
takes `hs` (a smaller panel) and `cy` (lower); `LIMIT` and `ABR` in the spec set the limiter's ceiling and the bitrate of the sound.

## What the first build taught

- A reel is all hook. An offer that can read as a scam stays hidden through the whole reel, not only its first seconds: the word
  under a tone, the print in big pixels, stars in the captions and on the counter title. The held card says it is in the full video.
- Something hidden has to be shown and said in the video the card points to.
- A vertical raw runs full frame in a reel, so the top and bottom of the street show for the first time. Scan every shot's source
  frames for a web address on a sign before the render, and crop the window clear of it. Read positions off a full size crop, not
  a scaled sheet: a first crop left a sliver of a screen.
- A counter or a panel must not sit on a head, even the back of one, or across a sign.
- A piece levelled on its louder half leaves the question quiet once its loud word is under a tone. Measure the words, the tone
  and the reply apart.
- A speech model can write a bleep as a letter and stars. Check the sound, not the transcript: the tone has to start in the
  silence before the word and the voice track has to hold nothing but the tone inside it (`bleep_check.py`).
- An aligner's time for a one word reply can be a few tenths out. Read the level trace before placing an X on it.
- His question over several approaches is one take of sound over shots where his mouth is not in view. Every answer stays in sync
  with its own picture. Say so in the reply.
- Every walk-up once. When they run out, cut the line shorter. A take with one of the crew as the passer-by is never a walk-up.
- After a hard entry of the music, his line starts half a beat later and the low hit stays down under it.
- Two test cuts carry two angles, so the test says which message pulls, not only which length.
- Boxes on a very large print need bigger pixels, or each block is one letter and the word can be read.
- A new mix is a remux of the rendered picture. Only a change of picture needs a render.

## What the second build taught (4 Dec 2026)

He named the best line of the long form and asked for it as the hook or the ending, in a reel with a beginning, a middle and an
end. Two cuts of about 27 seconds came out of it: `reel_spec.story.example.py`.

- The best line goes in every cut, as the first or the last thing heard. A take trimmed one sentence short of it is a fault.
- A story is an ask, a run that gets worse, a turn and a pay-off. A run of fast moments with a card is a montage.
- Two jobs filmed on two days are never cut as one run. His own recorded words mark the change.
- A reel that ends on a line: the music stops before the take, the line plays dry, and the track's hard entry lands on the cut
  after it. Measure where the track's accents fall after the entry and put the held frame and the card on them.
- The entry after a dry line is where the encoded sound overshoots. Read the finished file's peak second by second. If it sits
  near full scale, set `LIMIT` lower and `ABR` higher in the spec, then `audio` and `mux`.
- Levels inside one take can be far apart. Measure sentence by sentence and give each its own lift.
- A shot keyed for a hidden print ends on its last key. If a line needs it longer, start it earlier.
- Keys with a tiny box mark frames where the print is out of view. `check` labels them NO BOX: look at those frames once at
  full size (`mcrop.py` with `-` as the key).
- A hold panel that would sit on a head is made smaller and lower (`hs`, `cy`). A frozen frame is not zoomed.
- A cut inside a line of big type sits where the type changes phrase. `cuts.py` shows a cut that comes a few frames early: the
  old phrase fades on the new shot. A sheet at two frames a second does not show it.
- A caption word two speech models split on is tested on several cuts of the audio with three models. The majority is captioned.
