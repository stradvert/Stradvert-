# A long form from a trip in many clips

The long form engine (`../meme.py`) was built for one long raw. A trip can arrive as fifty phone clips, camera glasses clips, wide
b-roll and one export with vertical clips inside it. These files lay those clips on one timeline and give the engine a clean look
(no old-software skin), so the same cut list, captions, counters and sound pass work. First used 30 Nov 2026.

Nothing about a trip lives here: `project.py`, `spec.py`, the clip list and the cut stay in the session scratch folder.

## Order

1. Ingest and read the footage with `../../raw_review/many_clips/` (index, transcripts, who is in each take).
2. Plan, script and questions in text. He approves the direction before any build.
3. In the project folder: `project.py` (see `project.example.py`), then

```bash
python3 /path/to/trip/mk_timeline.py
```

```bash
python3 /path/to/trip/mk_engine.py
```

`mk_timeline.py` writes `slots.json`, the sound masters and one merged transcript. `mk_engine.py` writes `la.py` and `skin.py` from
`../meme.py` and `../retro.py` by named replacements, and stops if either source has moved.

4. `spec.py`: the cut list. A time is `T('clip name', seconds inside it)`.
5. `python3 la.py plan`, `audio`, `caps`, `track`, `sides`, `cues`, then `python3 ../snd_meme.py`, `la.py stills`, `la.py render`, `la.py mux`.

## What the cut list can say here

- `ctr='name'` on a sync piece: which counter card the ask belongs to. `project.COUNTERS` gives each card its title and size.
  `pos=` gives an ask its block when the cut shows asks out of the order they happened: the card still fills in the real order.
- `opts`: `fy` (window top by hand), `dy` (nudge a tracked window, to keep a sign out), `focus=(x, y)` with `zoom` (hold a small
  figure at the edge of a vertical frame), `pip=('name', seconds)` (a small square clip beside a reveal), `pan`.
- `lift=[(from, to, gain)]`: a quiet reply next to his loud line.
- Drawn scenes as shots: `('G', 'score:hook')`, `('G', 'score:all')`, `('G', 'card:<name>')`, `('G', 'photo:<name>')`, `('G', 'steps')`,
  `('G', 'formula')`, `('G', 'link')`. The same scene under several lines in a row runs as one scene.
- A card can carry a finished ad playing muted in a tall player beside a strip cut from his own screenshot, with a label over it.

## What the first one taught

- **Look at a still of every piece before the render.** Phone footage shot by a crew drifts: the camera drops to the pavement
  mid-take, or sits inches from his face. Those pieces come out or get a window by hand. A full frame sheet with row marks
  (`many_clips/cands.py`) makes picking a window quick.
- **Count only strangers.** A take where one of the crew plays the passer-by is acted, however natural it looks. His own words
  on camera ("we did so-and-so as well") and footage of the same person with the crew all day are the evidence. Ask him. Until
  he answers, cut on the safe side and tell him which number moved.
- **A result from another shoot says so on screen for as long as it is on screen.** A label over the proof, his line saying it,
  and none of this trip's footage under it. He asked for exactly that.
- **No raws for the other shoot?** The finished ad on his own site is the picture. It plays muted, labelled as one of the ads.
- **His first words in each ask go on the scoreboard**, with the counts. The offer may only be on a T-shirt.
- **Natural sound under car and plane shots is muted.** A radio or a cabin announcement can be in it.
- **A wide export with vertical clips inside it** is kind `p`. The clip is 608 columns of a 1080 frame, so it is a third as sharp
  as the rest: fine for a few seconds of action, and ask for the originals.
- **After a small change, keep what is rendered.** `reseg.py old_edl.json` renames the pieces that did not change and lists the
  rest. A piece under a counter changes when the counter's size does, even if its own entry did not: render the chapter.
- **`render` takes piece ids** (`VO-09.1`), `stills` takes line ids (`VO-09`). A line id given to `render` renders nothing and
  the join stops at the gap: check for missing pieces before the mux.
- `qc2.py <ids>` is a second listen with the large model when the quick read-back of a piece looks wrong.
