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
5. `python3 la.py plan`, `audio`, `caps`, `track`, `sides`, `cues`, then the mix, `la.py stills`, `la.py render`, `la.py mux`.
   The mix is `python3 ../snd_meme.py`, or for the vlog cut `python3 /path/to/trip/mk_snd.py` once and then `python3 snd.py`.
6. `python3 /path/to/trip/final_check.py <the file being sent>`.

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

## The vlog cut

The first draft in the plain look came back as flat: "could be edited into a more creative vlog style edit, minimal but well cut,
with trailer hook, fast cuts and dramatic music". The script did not change. How it was cut did. `vlog_cut.py` adds what that
needed, and `mk_engine.py` applies it. `spec_helpers.example.py` is the top of such a cut list.

What the cut list can say:

- `grid(beat, 2)` ... `grid(None)`: every cut that is not speech lands on the half beat from here. A speech piece keeps its
  length and the next picture takes up the slack. Get `beat` and a bar line from `beatgrid.py`, and start the music region on
  that bar line (`'file:<name>@<seconds>'` from the first piece of the grid).
- `st(bars=True)` ... `st(bars=None)`: letterbox bars for a trailer open. They land with the first piece and open on a title.
  Captions and type move clear of them. `st(mg=1.0)` sets the music level for a stretch, `opts={'mg': 0.28}` for one piece.
- `vo(..., snd=(a, b))`: the line's sound is his own voice from the raw, laid over other pictures, with word by word captions.
  A to-camera piece he filmed before the trip sat in a b-roll export: it carried the whole set-up and took three lines off his
  recording list.
- `vo(..., style='sub')`: a line he has not recorded shows as a plain subtitle. Big type is for the trailer and a few key lines.
- `ty='4|first phrase / 4|second'`: each phrase of big type holds for that many beats, so it changes on a cut.
- `opts`: `flash` and `kick` (a cut that lands), `speed` (fast forward, or slow motion on 60 fps clips), `cine` (the film look on
  b-roll with no line), `over=(id, small, big)` (a place title across every shot that carries the same id), `tag` (a name, lower
  left), `focus2` (the close-up follows something coming down), `cue=[(kind, seconds)]`.
- `mont(prefix, [(src, time, beats, opts), ...])`: a run of silent shots, one a beat.
- `ch(..., hard=True)`: a chapter that starts on a hard cut, for a montage that starts on a hit.

Tools: `sheet.py` (full frames from the timeline, tagged with clip and second), `words.py` (the words in a stretch of a clip, with
times), `beatgrid.py`, `final_check.py`.

What that draft taught:

- **Send the first two minutes as soon as they are rendered**, while the rest renders. He judges the style early.
- **Read every clip for him talking to camera before writing lines for him to record.**
- **Fit the beat to the stretch of the track in use.** The tempo over the whole file was out by 1.5 percent in the loud section.
  After the mix, fit the music bus again and compare it with the cut times: the cuts sat 14 ms off on average.
- **Type goes in the lower third when the shots are people.** Centred type covered every face in the trailer.
- **Frame what carries the offer.** The offer was on his T-shirt, so the shot under "I offered" is the T-shirt, not his face.
- **Natural sound under a picture is speech too.** A swear sat under a b-roll shot. Mute b-roll that has talking in it, and let
  `final_check.py` read the whole finished file.
- **Capture times settle the order of a day.** File numbers and the order inside an export pointed the wrong way once.
- **A crew take stays where it happened**, with a name on it, no tick, and a line that says it does not count. The counts on
  screen, the scoreboard and his lines change together, and the changed lines go to him in a table.
- **A trailer may show moments that play again later.** Nothing else repeats.
- **A stranger's quick line over trailer music** wants the music about 10 dB under the speech. Measure it.
