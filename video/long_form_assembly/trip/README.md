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
  `pop=(x, y)`: where that ask's tick or X pops before it flies to the counter, when the middle of the frame is a head.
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

## The cinematic pass and the first minute

The vlog cut came back (1 Dec 2026) as "isn't cinematic and clean enough", "the narrator text shouldn't be so small at bottom,
should have more focus", "needs more footage of random stuff in between, almost like a vlog", "music is weird in place, need other
options", "it's just rejections and voiceover", and: "most people clicked off under a minute so this minute is so important that it
holds viewers, it's more important than anything". `cinematic.py` is applied by `mk_engine.py` after `vlog_cut.py`.

What the cut list can say now:

- `opts={'ty': (y, size)}`: where one shot's big type sits. The default is the middle of the frame. `(y, size, 'big', x, width)`
  puts it to one side. `opts={'open': 0.15}` lifts a dark shot before the grade.
- Every live picture gets one film grade. Place titles are quiet (a serif line, a hairline, wide capitals). Bars ease in on the
  first shot of a run and out on the piece after it. A waiting chip sits at the top.
- In `ty`, `'!4|hidden phrase'` holds its beats while a place title is up, so the line's type starts after the title clears.

Order for a first minute:

1. `first_minute.py last_video.mp4`: time the last video's opening. When is a person first on screen, when does a stranger first
   answer, how many teases come before a payoff. The platform's own retention graph is not reachable from a server: ask for a
   screenshot.
2. Write the cold open (the pattern is at the bottom of `spec_helpers.example.py`): a stranger answers inside five seconds, real
   exchanges with their own sound before the title, the twist inside thirty seconds, one promise, no context block.
3. `aud.sh A`, `aud.sh B`, `aud.sh C`, then `mux_aud.py <score> out.mp4` for each: the same cut on three scores, each montage on
   its own track's beat, a label on screen saying what is playing. He picks by ear.
4. Build the rest on the score that measured best, and say it is a default.

Sound (`mk_snd.py`, `mp_common.py`, `music_plan_theme.example.py`):

- `DUCK = 12`: in every spoken piece the music sits 12 dB under the voice, measured in the band a phone plays, one level for each
  exchange so nothing pumps between words. `snr.py <tag>` prints every piece's margin after the mix.
- `GAIN['vo']`: the level under a line with no voice yet. It was 0.66 and the music swelled under every subtitle. It is 0.46.
- `RAMP`: seconds the music takes to move between levels.
- One theme for the hook and for every montage cut on the beat (`off_for` starts it so a beat lands on the first cut), beds under
  the asks, natural sound only for a few moments.
- The limiter works on an oversampled copy and leaves room for the AAC encode: a bright track went over 0 dB between samples.
- `readback.py`: every spoken piece of the final mix, transcribed and read against its caption, weakest first. `qc2.py` for a
  second listen. `st2.py out.jpg id:frac[:key=value]`: trial stills of chosen pieces at chosen moments, with trial options.

What that draft taught:

- **Know which cut the rendered pieces belong to.** Switching one build between three scores, a version picked up another's
  montage shots and ran a second long. `aud.sh` records the cut in `seg_edl.json` and `reseg.py` compares against that, never
  against the last plan on disk. Compare the picture's length with the mix's before muxing.
- **Captions and tracks on disk belong to the last plan.** Stills made after switching the cut showed captions one piece late.
- **Look at every still for:** heads cut off by a crop that suited another moment of the same shot, type over a T-shirt print or
  a sign, a chip on top of the type, a counter still up after its last ask, the camera pointing at the floor.
- **Fewer no's in a row.** Asks already seen in the cold open come back short, a crew moment sits between two runs of no's, and
  every ask is still shown so the count stays true.
- **A line three passes split on is trimmed to the sentence they agree on.**
- **Grain costs bitrate.** The 1080p draft went from 741 MB to 1.15 GB. The 720p review copy is two-pass at a set size.

## Keeping people watching (draft 6 of the second long form)

- `retention.py`: `hide` (big pixels over something the video shows later, moving between keys) and a caption fix (a caption no longer
  shows for one frame of the next picture). `mk_engine.py` applies both.
- `drops.py`: where a track steps up, and how much of it a phone can play. A hook that ends on a line needs the track's hard entry on
  the cut after it: find the entry to a hundredth of a second, set the music offset so it lands on the title, and measure it on the
  music stem (`music.wav`), not on the mix, where the voice hides it.
- `audition_open.example.py`: the same opening on several tracks, each cut on its own beat, each with its entry on the title.
- `pull.py`: after `reseg.py`, fill missing pieces from the option folders beside the build, so a hook he picks is not rendered twice.
- Hook options, music options and b-roll options go to him as separate short clips with a letter or number burned in the corner.
  Each option is built in its own folder beside the main build with links to the engine, so the main cut is never touched.
- `listen.example.py`: listen-only clips of music candidates (a still card with a number and a name over 33 seconds around the
  track's big entry). He asked for "just audio" to choose from after the picture versions piled up.
- A trailer that has to build: `st(duck=0)` on its pieces lets the music sit close to the voices, `st(mg=...)` then raises it shot
  by shot, a region ending in 'cut' stops it dead before the big line, and the track's hard entry goes on the title. Measure the
  music stem piece by piece (it has to climb), under the line (silent) and on the title (the loudest moment).
- Options are built in fresh folders and never shuffled in place, each piece is checked against its length in the cut list, and
  the finished file is looked at as a one-frame-a-second sheet before it is sent.

## Reading the platform's numbers into a cut (draft 8 of the second long form)

- `retention_read.py curve.txt cutlist.json [views]`: a retention curve read against the cut it belongs to. For every stretch between
  two points of the curve: the share of the people still watching who left, how fast, and what was on screen (said on camera,
  narration, a title card). Then the stretches that cost the most, where the curve first holds, and what the cut was made of
  before that point. Give it the view count: late in a small video one point of the curve is one or two people.
- What the first curve said: people left through narration over pictures and stayed from the first second someone was talking on
  camera. A held answer followed by a title card was the worst stretch of all. The interviews lost nobody.
- So, in an open: count the seconds from the end of the title to the next ask and keep it near half a minute. No narration block in
  that stretch. A line that only bridges goes. The promise sits straight after the first pay-off, never before anything has
  happened. The job is explained inside the first ask, over the first stranger.
- Print what the first ninety seconds are made of, before and after (on camera, his own voice over pictures, narration to record,
  pictures and titles), and put the two side by side in the notes.
- `check_join.py`: the joined picture against the cut list, piece by piece (frame count, and the middle frame of each piece).
  A first-frame check fails on good pieces: a seek lands a frame late and first frames carry flashes.
- A change to the open is a small render: the cut list is edited by a script that asserts every replacement, `reseg.py` keeps the
  pieces that did not change, and only the new ones are rendered (eleven of 210 that time).
- The numbers themselves, and anything written about them, stay out of this repo.

## Graphics that move in place of an asset (draft 9 of the second long form)

Asked for screenshots of messages, a list of ads and a screen recording of an ad account, he said "Just animate them... doesn't need actual
screenshots" and "I can't do that do a nice animation for me". `moves.py` (applied by `mk_engine.py` after `glass.py`, same look):

- **Messages.** `opts={'chat': CHAT}` on every shot of the line, with
  `CHAT = dict(base='<line id>', x, y, w, out, items=[(seconds into the line, 'me' | 'them', text[, seconds of typing dots])])`.
  Each message lands as he says it. The words are only the ones he says, the label is "Me" and a role, and a small chip reads "recreated".
  Take the times from the word times of his own line, and put the block where both shots of the line leave room (stills of each).
- **A row of ads.** `CARDS[name]['tiles']` draws one small card for each ad under an account strip: all arrive on the line that counts
  them, some go dark, the rest light up and lift. The count is the picture, so no number is added to the screen.
- **Steps.** The `('G', 'steps')` scene is a plain table of ads (bars, never figures, nobody's real screen) that sorts by spend, lights its
  top three and opens them with the sound off while a ring runs three seconds. `project.STEP_AT` holds where each step is said.
- **`('G', 'plain')`** is a shot with nothing drawn: the line's own big type on the dark ground. Use it for one sentence that has to land.
- **A player beside the picture.** `opts={'play': dict(base='<line id>', src='<name in project.ADS>', t0, at, out, x, y, h, label)}` on every
  shot of the line: a finished ad of his own plays muted in a tall player with a small label, from `at` to `out` seconds into the line.
  Watch the whole ad first and use only a stretch whose burned-in captions carry no claim, number, link or other company's logo.
- **A phone with a feed.** `opts={'feed': dict(base, src, t0, x, y, h, marks=(phone in, ad arrives, flick))}`: plain cards scroll, one
  finished ad of his arrives and plays muted, a ring runs three seconds and ends as a thumb flicks the ad away. No app, no icons.
  For a line that likens an ad in a feed to a walk-up. The marks are parts of the line's length.
- A shot's big type can sit beside these: `'ty': (y, size, 'big', centre x, widest line)`.
- Sound comes with them (`la.py cues`): a pop for each message, a tick as a step lights, air when things move.

What it taught:

- Restyling a drawn scene does not change its entry in the cut list, so `reseg.py` keeps the old piece. Name those pieces in the render.
- Timings are set to reading pace until his voiceover exists. Note which numbers to move onto his words (`tiles` lead, die, live, `STEP_AT`).
- A longer line can run a shot past the end of a short clip. Check the clip's length before a line grows, or split the line over more shots.
- Wrap text so no line is left with one short word (`_wrap` evens the lines out).
- Look at a sheet of frames from the joined picture for each animation, four a second, before the encode.
- A finished ad shown inside the video counts as b-roll: never one already used elsewhere in the cut, muted, no claim beside it.
- Send a change of a few seconds as a short clip of that stretch (cut on piece edges, with the mix), not as a whole new draft.

## His recording into the cut: a first draft of the take map

`vo_match.py [words.json]` reads the lines he was given from the cut list and finds every take of each in the recording's words
(`vo_align.json` from `../vo_tools.py words`, or a transcript). It keeps the last complete take, prints what he said against what was
written for any line that differs, and writes `vomap_draft.py`. Read it against the recording, fix it by hand, save it as `vomap.py`,
then `../vo_tools.py cut`, `qc` and `align` as before. A line he reworded gets its type in his own words.

## The final with his voice

When the recording lands, the cut list keeps its shape and every line takes the length he gives it.

1. `../vo_tools.py words` aligns every word of the recording. Build `vomap.py` by hand from that: for each line, the seconds of the take
   to use (`parts`, more than one when a take is joined from two passes) and the type in his own words (`ty`). He rewords lines, says
   a sentence twice in one breath and adds new ones, so map by meaning. `force_start` (`{part number: seconds}`) starts a part past an
   "um" the edge finder would keep.
2. `../vo_tools.py cut`, `qc`, `align`. The end of a line now keeps a stop or a hiss that closes the last word after a short closure
   (the t of "stopped", the ch of "catch"): without it a second model read the cut lines back with their last sound missing.
   Read every line back with two models, and compare words per second across the lines: a slow one hides a repeat.
3. Plan again. `srcmap.py [clip ...]` prints which seconds of each clip the cut now uses and flags a piece that runs past the end of
   its clip: longer lines push shots into footage another shot already shows.
4. `prefinal.py` renders, with the clean switch on and in its own folder, every piece that does not wait for his voice. Run it while
   the recording is still on its way. Afterwards `reseg.py` keeps those pieces and only the voice pieces render (`FINAL=1 la.py render <ids>`).
   Never mix draft and clean pieces in one folder.
5. Mix, then `lvl_check.py`: for every spoken stretch the voice and the music in the band a phone plays, and the gap between them.
   His mic voice should sit level with his on-camera voice, and the music well under both.
6. Encode the sound once and copy that stream into the master and the upload copy. `check_join.py` on the joined picture,
   `fsheet.py file.mp4 out_prefix` for sheets of the finished picture at one frame a second, an SSIM pass of the upload copy against
   the master, `final_check.py` on the file that goes out.

## After he has seen the final

His notes on a final are small in footage and large in checks. What the second export of the second long form used:

- `force_end` in the take map (`{part number: seconds}`, beside `force_start`): when a name is cut out of the middle of a sentence the
  next word runs straight on. Read the level in 10 ms steps, full band and above 3.5 kHz, and end the part in the dip.
- A number in the big type goes in one phrase with the words after it, or it flashes as the last word of its phrase.
- A cut between two shots inside one line sits where the type changes phrase (the word's time plus 0.04 s), given as frame counts
  in the shots' `w`.
- `{'move': True}` on a shot follows his face even when it drifts only a little, and `'dy'` then frames lower by that many pixels
  (a handheld shot that moves in on him). `{'noctr': True}` hides the counter on a shot inside a run of asks that is not about them.
- A plug for another video of his: `('G', 'plain')` with `'play': dict(..., src=<name in project.ADS>, ar=16 / 9.0, label=...)` and a
  `'ty'` that puts the line's type under the player.
- `reseg.py <the cut list the clean pieces belong to>` keeps every clean piece that did not change. Keep a copy of that cut list
  beside the pieces each time they are rendered.
- If only a few pieces changed and the frame count is the same, the second encode pass can run again on the first pass's statistics.
  Compare the copy with the master (SSIM over every frame) as usual.
- A line that ends on other words of his (the fifth change to the second long form: a tail he trailed off on came out, and a
  sentence from later in the recording closed the line). Give the take map two parts. If he stumbles into the sentence, `force_start`
  on the second part puts the cut in the pause after the last false start; a forced edge is taken as given, the edge finder is not
  asked. Time the pictures again from the new word times, each cut on the frame where the type changes phrase.
- `mix_diff.py old_mix.wav new_mix.wav old_cut_list.json new_cut_list.json` after any change of length, before the encode: every
  piece that did not change, compared sample for sample at its old and new place. Its header lists what may differ (the changed line,
  a music region that runs across the change, narration over footage because its room tone is read by timeline position). Anything
  else is a fault.
- The mixer needs about 4 GB of memory. Nothing else runs beside it.
- `type_times.py [seconds] [line id ...]` after `plan`: every phrase of big type whose last word is on screen for less than the limit
  (0.15 s by default), and for a named line the gap after each word. The type swaps a phrase a tenth of a second before the next
  phrase's first word, so a break between two words he says in one breath leaves the first of them on screen for a few frames.
  Break after a long gap, then look at the rendered piece frame by frame (a crop of the type, tiled, every frame numbered).

## Clean b-roll, people who stopped, and length (the third export of the second long form)

His notes on the second export: show the people who stopped and spoke (one was in a clip the cut had never used), a line of his
has to follow a yes, and "some of the brolls arent too clean make sure its always good footage well framed not stopping ans starting
always smooth sweeps or nothing". While it was building: "Do you think 12 mins is too long! I'm having problem with retention so make
video length appropriate".

**A clip the first timeline left out.** `add_clip.py <name> <key> <kind> [...]` puts it on the end of the timeline: a slot, its sound
appended to the three sound masters in place, its words into `tr.json`. Nothing already there moves, so every track, caption and
rendered piece stays valid.

**Steady b-roll.** `la.py stab` (after `track`) measures every b-roll shot on the picture as it will be shown and moves the crop window
with the shake (`stab.py` has the engine edits and the details):

- `lock` holds a handheld shot still, `even` makes a move one even move, `smooth` takes the shake out of a move. The default picks.
- It keeps a result only when the picture is steadier with it. The report prints `no gain` and `too rough` for the rest.
- `stab_check.py <id> [...]` renders a shot's picture with and without the offsets, measures what shake is left and writes a side by
  side clip. On the first run the locked shots lost 60 to 95 per cent of their shake.
- `stab_changed.json` lists the shots whose offsets changed. `reseg.py` cannot see those (their cut list entry is the same): name them
  in the render.

**A calmer stretch for the shots it cannot save.** `steady.py scan <clip> [...]` measures how the camera moves through whole clips
(slow on long ones: a few minutes each), `steady.py best <clip> <seconds> [speed] [a b]` lists the calmest starts (a still stretch,
or one even sweep), `steady.py win <clip> <a> <b> [x0.5]` judges one stretch, and `repick.py <out> <id>[:clip][:a-b] [...]` draws
the shot as it is above its candidates. Look at every candidate: the measure knows nothing about framing or what is in the shot.

What that pass taught:

- A measure taken on rendered pieces reads big type as a still picture. Measure before the overlays.
- Footage filmed while walking has no calm stretch. The calm footage is where he stands with the people who stopped: use that under
  narration, and it shows what the line is about.
- Slow motion is half speed from a 60 frames a second clip, or nothing. Other speeds repeat frames unevenly, and a 30 frames a second
  clip stutters at any slower speed.
- Under a graphic that sits on one side (a phone, a player), pick shots whose people are on the other side.
- A place title and the line's big type can land on the same shot: give that shot a `'ty'` that keeps them apart.
- After swapping a shot, look at where its type sits: off a face, off a T-shirt print.

**Length.** Read the last video's curve first (`retention_read.py`). His said people left during narration over pictures and stayed
while someone talked on camera, so the cuts were narration, repeats and crew asides, never a stranger, and never something he had
asked for by name. List what came out with its seconds so he can put any of it back.

**Neighbours.** A piece kept by `reseg.py` can still be wrong if the piece before it changed (the counter docks from where the last
piece left it). Render again every kept piece whose predecessor is a different piece than before.

## A walk-up montage, and the promo reel (2 to 3 Dec 2026)

His one note on the final was that the line about an ad walking up to strangers should play over "a compilation of me walking up to
a bunch of strangers", "a lot of clips in a fast pace montage".

**Finding walk-ups.** `wu.py contact out.jpg clip[:a-b] ...` lays out one small frame every two seconds of each clip, labelled with
the clip and the second. `wu.py strip out.jpg clip:t ...` gives a row of frames around a time. `crops.py out.jpg clip:t:fy:n ...`
shows the 16:9 window of a vertical clip at the first and last frame of a shot: what the viewer sees.

What that pass taught:

- Cut the montage on the beat of the track under it, and take the graphic beside the picture off so the montage has the whole frame.
- Order: he arrives, the people he reached, then the ones who walk past.
- Check who is in every shot, not only that two people are in frame. A take with one of the crew as the passer-by is never a walk-up
  to a stranger. Two went out, he was told at once, and the next version swapped them with only the changed pieces rendered.

**The promo reel.** `reel/` holds the engine for a vertical reel in the long form's look, with its own README: two cuts to test, an
offer held back with a tone, big pixels and stars, a scan of every shot for a web address on a sign, and the checks on the finished
file.

## A hand-set window, checked to the last frame (3 Dec 2026)

His note on a final was that one line, "a key part of video", was "framed terribly". The take played in three places from one vertical
clip, each with its window top set by hand (`fy`) and looked at on the first frames only. By the line he was cut off at the mouth or had
no head, and the counter sat on the stranger's face.

`window.py` (run in the project folder):

- `window.py faces f0 f1 [step]` prints the face boxes on the source frames, and `window.py ruler out.jpg f1,f2,...` shows source
  frames with a ruler of rows. Set the top from those, not by eye.
- `window.py try out.jpg k1,k2,... piece:top[:flags] ...` draws frames of a piece with another top and every overlay (captions,
  counter, slider, bars, type), one row a candidate. `FULL=1` writes each frame at full size too.

What it taught:

- Look at the last frames and the key line of every hand-set window. People move through a take.
- Bars, a punch-in and a steadied shot's own zoom each shrink what shows. Work out the rows that are really visible.
- The heads sit below the panels in both top corners. If the product cannot fit as well, it is seen in the shot before.
- A picture-only fix runs `plan` and `track`, nothing else: compare `caps.json`, `events.json`, `sides.json` and `stab.json` with the
  last version's copies, and copy the last version's sound stream into the new master.
- Do not run `sides` again after a reframe: with the heads lower it picks the left corner by default.
