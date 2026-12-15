# Street interview reel

An organic street interview for his own feed, cut from one raw: a walk-up hook with both people in frame, a run of
no's that fill a row of boxes, the yes, and a pay-off held to the very end. Vertical 1080x1920. Not an ad: no brand,
no logo, no link and no end card unless he asks. No music in the file (he adds a sound in the app).

Two looks from the same engine. The first is the one above (panel, boxes, stamps, a tease). The second is the plain
cut: captions and nothing else, every piece one take in sync with its own picture. He asked for the plain one after
seeing the first, so on his own feed the plain cut is the default (see "The plain cut" below). He then asked for it
shorter: "The short cut" below is the plain cut at about half the length.

Since 10 Dec 2026 every reel for his own feed wears his fixed look (`.claude/skills/street-interview-edit`): the cut
is made here, then `to_counter.py` writes the clean frames and the caption data for `video/counter_reel/comp.html`.

Nothing from a shoot is in this repo. Raws, transcripts, specs with real lines and notes stay in the job folder and
in `video_out/`.

## How a reel is made

Sound first, picture second.

1. A reel is a list of pieces. A piece is a stretch of a source and the words said in it (`segs` in the spec). A piece
   with no words (a walk-up, a look, a laugh) is used from its first second to its last as given. It has nothing to
   level on, so it takes the gain of the nearest spoken piece of its source (`gmax` or `mute` on the piece overrule that).
2. `al.py` aligns each piece's words to the sound (wav2vec2 CTC), cuts in the quiet beside the first and last word,
   levels each piece, joins them over the street's own tone and brings the result to about -14 LUFS. Clips and
   effects are added after the voice chain, so the noise reducer never touches them.
3. `eng.py` makes the picture follow the sound. Every piece has its own window (`z`, `focus`, `steps` on a word).
4. Captions come from the aligned words for both speakers, one phrase at a time, the word being said in yellow.
5. The top panel carries the premise in his own words, a bracket line that can change on a word (`sub_steps`), and a
   row of boxes, one an ask. An X or a tick pops between the heads on a word, then flies into its box.
6. A hook is an order of the same pieces with its own title. The first frame is the cover: both people in it.
7. Graphics hang off words (`sg.py`): a chip, big type, lines on glass, and `pip`, a clip in a rounded card. The card
   can hide the clip in big pixels (a tease), clear on a mark, grow to the full frame, or follow a phone that plays
   the clip in the shot (`sync`: the raw second at which the clip starts).

## Job folder

```
<job>/dl/raw/                the raw, in a folder of its own
<job>/dl/clip/               any other source, each in its own folder
<job>/work/                  sound of each source (48 kHz and 16 kHz), a small review proxy
<job>/models/w2v/            wav2vec2 CTC as ONNX: model.onnx and vocab.json
<job>/models/yunet.onnx      face detector
<job>/models/sh.rnnn         rnnoise model for the denoise step (left out if missing)
<job>/fonts/                 Montserrat 500 to 800 and Instrument Serif regular and italic, as TTF (names in eng.F)
<job>/eng/                   the files in this folder, with your specs
<job>/out/                   wavs, stills (st/), finished-file sheets (chk/), renders
```

`REEL_HOME` points at the job folder if the code does not sit in `<job>/eng/`.

## Steps

```bash
python3 -I ingest.py <job>/dl/raw/raw.mp4 raw
```

Probes the raw (size, rotation, HDR, start times; location tags are never printed) and writes its sound.

```bash
python3 -I kf.py <job>/dl/raw/raw.mp4
```

Sheets of the raw's keyframes with their times. It decodes keyframes only, so a long 4K raw is read in a minute or two:
every walk-up is found here before any exact frame is pulled.

```bash
python3 -I tx.py <job>/work/raw_a16.wav <job>/tx/raw
```

The whole transcript with word times, written as it goes. Read it for every ask and its answer in the real order,
who says yes, anyone who asks not to be posted, where a take is being set up (the set-up stays out of the cut, the take
is used like any other), and any word that must not be heard.

```bash
python3 -I strip.py <job>/dl/raw/raw.mp4 120 128 0.25 10 200
```

Every frame step of a short stretch on one sheet, from the local file. Never read frames over the network.

```bash
python3 -I wt.py <job>/dl/raw/raw.mp4 120 128
```

Words of a stretch with times. `trace.py <file> t0 t1` prints the level in 10 ms steps, to place an edge by hand
(`fa`, `fb` on a piece).

```bash
python3 -I wtb.py <job>/work/raw_a16.wav <job>/tx2/pieces turbo,medium,small 120 128 150.5 170 240 255
```

Many short windows read by several speech models, each model loaded once. One file a model (`pieces.turbo.txt`), one
line a window, every word with its time. Give it the stretch of every piece before the first render, and the mixed
wav (`out/<spec>_<hook>.wav`) to read a rebuilt line back without a render.

```bash
python3 -I sync.py <job>/dl/clip/clip.mp4 <job>/work/raw_a48.wav 290 330
```

Where a clip's sound plays inside a stretch of the raw (a phone playing it on camera), by two measures.

```bash
python3 -I run.py <spec> plan A
```

```bash
python3 -I run.py <spec> first A
```

```bash
python3 -I run.py <spec> stills A
```

```bash
python3 -I run.py <spec> render A <out name>
```

```bash
python3 -I check.py <job>/out/<out name>.mp4 2
```

```bash
python3 -I rb.py --words <private list> <job>/out/<out name>.mp4
```

```bash
python3 -I cutpairs.py <job>/out/<out name>.mp4 <job>/out/chk/cuts <cut seconds ...>
```

`check.py`: streams, picture against sound length, tags, loudness, peak by second, sheets of frames.
`cutpairs.py`: the frames either side of every cut of the finished file (the cut seconds are the "pic to" values the
plan prints).
`to_counter.py`: the cut's clean frames (framed and graded, nothing drawn on them) and a `data.json` of shots, caption
words and times and X times, for his fixed look in `video/counter_reel/comp.html`.
`rb.py`: what a speech model hears in the finished file, searched for terms that must not be heard. The list is a
private file in the job folder, one term a line.

## Rules this template carries

- Count only asks with an answer on camera, keep them in the real order, and the boxes match the asks shown. An ask
  shown out of order keeps its own box (`pos`).
- The first frame of every hook has him and the stranger in it. A shot of him asking one person is followed by that
  person's answer.
- An X or a tick sits between or above the heads. Type never sits on a head.
- Something hidden in pixels is shown later in the same video.
- A clip made by an image or video model is labelled as an AI video for as long as it is up. In the plain cut there is
  no chip: the take before it says what it is in his own words, so nothing plays unexplained.
- A person who says on camera that they should not be in a video stays out.
- A client's name is never heard, shown or written in an organic cut: run `rb.py` with the private list.

## Status

Built on 9 Dec 2026 and used for one delivered reel the same day (45 seconds, one hook). What that reel added:

- `title_wins` on a hook: the top panel in several windows, down while heads sit under it and back before the tick, so
  the tick has a box to fly to. A time is seconds, `(piece, seconds)` or `(piece, word, seconds after the word starts)`.
- `G.pixels` (big pixels over the frame, or a box of it, that can change size) and `G.loadbar` (a bar on glass that
  fills to a number said in the video): a tease and a wait.
- A `broll` item with no `fn` replaces the picture of its piece: another stretch of the raw, or a clip at `speed=0.5`.
- `freeze=True` on a piece holds its last frame through a gap or the end hold. A clip run past its end gives black frames.
- `{word}` in a piece's text is aligned and not captioned. `[18%.=eighteen percent]` shows one thing and aligns on another.
- `pshift` on a piece runs its picture ahead of its sound (a question asked with his back to the camera, so both people
  are in the first frame). Only where his mouth is not seen.

What it taught:

- Read every piece's stretch of the raw with several speech models, in short windows (`wt.py`, or a few lines of
  Python), before the first render. The whole-file transcript had two words nobody says, missed a second "no", an
  "and" and a "Right", and had one word wrong in a line of his. Three renders went on captions.
- Look at the stills sheet tile by tile for the top panel on a head. Heads near the top of a two-shot cannot be
  cleared by moving the panel: take it down for those shots.
- A line said off camera does not open a piece. Start on the words where both people are in frame.
- A line that ends after he has walked out of the frame can finish over the start of the next walk-up, on his back.
- A clip with its own captions burned in: a tease of it runs from before they start, and the reply asks for a clean file.
- If the mix under a second render has the same checksum, the sound checks of the first render stand.

## The plain cut

His notes on the first reel asked for captions only, an organic look, no waiting on screen and the steps of the
pay-off shown. The second version (75 seconds, the same day) is `spec.plain.example.py`:

- No `title`, `counter`, `stamps`, `gfx` or `bw_on_no` in the spec. The engine then draws captions and nothing else.
- Every piece is in sync with its own picture. No `pshift`, no line that finishes over another shot. A walk-up is one
  take from the question to the answer, so the stranger may walk into frame a moment after the first frame: sync wins
  over the two people in the first frame, and the reply says so.
- What the stranger gives on camera is shown as it happens, then the result. Where a wait would be, a general
  question and the answers, as one take.
- With the panel gone, each shot is zoomed so the captions (centred at 0.646 of the height) sit on bodies, never on
  a head. A camera that pans at the start of a take gets a pan of the window in its first half second (`steps` with
  `w` as seconds, written as a float, and `focus` as a pair).
- A long take holds with slow punch-ins on a word (`steps`), not with cuts.
- An inserted clip with its own captions burned in plays full frame with `nocap`. Find the clip's own shot changes
  first (mean difference between frames, scaled small) and start each piece a frame after one. A piece that started
  0.09 s early showed three frames of the shot before.
- A quiet one word reply is lifted on its own (`lift`) and read back.
- When the readback hears a word at the start of a piece that the caption lacks, caption it. When it mishears the first
  word, the cut starts inside a sentence: start on the silence before the sentence.
- End a take before the camera swings off the two people.
- After the render: `check.py`, the sheets, the frames either side of every cut into an inserted clip, and `rb.py`
  with two models. Never render over a file a readback is still reading.

## The short cut

His note on the plain cut: too long, make it shorter and snappy, cut the dead space, as short as it can be while it
still shows everything necessary. The third version (39 seconds against 75, sent 25 minutes after the note) is
`spec.short.example.py`:

- The same story in the same order. Every step he asked for stays and gets one short beat. Nothing new goes in.
- A question heard in full in the hook comes back only as its tail before the yes (`fa` on a dip between two words).
- A long answer is cut to its best sentence. Pieces of one take sit side by side with a clear change of zoom (wide,
  tight, wide), so a jump reads as a punch-in.
- Out: a lead-in to a line, the wait before an answer, an opinion question the story does not need, the seconds of
  an inserted clip before its line. A pause under about half a second inside a sentence stays: it is how people talk.
- No piece without words. A silent shot is dead space here, and in the 75 second cut a silent shot of the inserted
  clip had gone out with its noise at voice level, because every piece was levelled on its own. Found while building
  this cut, told to him, and fixed in `al.py` (see "How a reel is made"). Measure every piece in the mix, wordless ones too.
- Every new edge sits on a measured dip (`trace.py`). Then every piece is read back from the mixed wav with two models
  (`wtb.py` on `out/<spec>_<hook>.wav`) before the render. A read window that starts on the tail of the piece before
  adds a word that is not there.
- Measure each line in the mix. The clip's two lines sat 2 to 3 dB over the street voices and came down with `gain`.
- A piece of an inserted clip opens on a frame with the eyes open and on the camera, after the clip's own shot change.
- A take that ends as he walks out of the frame on its last word: the cut lands on his exit. Trace the last word
  before trimming it. Its last consonant ran 0.2 s past the vowel, so nothing could come off.
- The mixer prints the peak of its mono file. The finished file carries that sound on two channels, each 3 dB lower,
  at the same loudness. Compare a finished file with the last finished file, not with the mixer's line.
- After the render: `check.py`, the sheets, `cutpairs.py` on every cut, `rb.py` with two models.
- If only the picture changes after that, the sound stream's checksum says whether the sound checks still stand.

## A client ad in his look, rendered in chunks (`chunk_build.py`)

For a street ad with several hooks when the disk is short. It takes the engine's clean frames, gives them his look with
`counter_reel/comp.html` (pill, bracket line, X, stickers, plate captions) and renders 240 frames at a time, so the disk
never holds more than one chunk of frames.

```
python3 -I chunk_build.py <spec> <hook> <outdir> stills 0.5,3,12.4   # a sheet of stills with the look
python3 -I chunk_build.py <spec> <hook> <outdir> audio                # voice, effects and the mix only
python3 -I chunk_build.py <spec> <hook> <outdir> all                  # the finished file
```

Beside the spec sits `gfx_<spec>.py` with `fill(D, plan, hook)`: the pill and bracket line for each hook, stickers on
words, cards (a photo, the app's own art, a waiting card for a file that has not arrived) and their cues. `ASSETS` lists
the images it uses from `<job>/assets`. Effects come from `counter_reel/snd_cues.py` about 8 dB under the voice, then the
whole mix goes to -14 LUFS with a limiter at -1.5 dBTP. No music.

What the first job with it taught (a direct response ad, four hooks on one body, 15 Dec 2026):

- A hook that opens on his back with the other person half out of frame starts on the next words where both are in
  frame. A sticker that lands on the pill in one hook moves for that hook only.
- Read every piece back with two models after the render. Two edges were heard only then: the hiss of the end of a word
  before a line ("-cause I need to"), and half a word at the start of a reaction that one model heard as "It's" and the
  other as "yeah". Each cut moved to the measured dip before the first clean word (`fa`), and the caption follows the
  words both models agree on.
- A quiet word that one model hears and one does not (a "No." 17 dB under his voice) is checked on the level trace. If it
  is there, the caption carries it.
- Picture and sound within a frame, loudness and true peak are read on the finished file (`check.py`, ebur128). The
  sample peak in `check.py` folds two equal channels to one and reads 3 dB high.
- Client copies get the moving watermark (`street_ad_reel/watermark.py`) only after the last render is checked.

## An app ad in the client's own look (`brand_comp.py`, `phone_mock.py`)

His notes on the first cut of that ad (15 Dec 2026): about 45 seconds and "way faster paced"; "don't keep asking the same
question to multiple people", show the rejections; no plate behind the captions, "still bold" with "a thick outlining";
copy the brand's look "so it looks like" the brand "made the video"; "you need to show part where I take a photo of her and
screen recording putting in prompt and showing interface etc this is very important"; and one hook with no text over the
opening, just him running up to her, her no, more no's, his line to camera, then back to him convincing her.

```
python3 -I brand_comp.py <job>/eng/comp_brand.html '#FFD20A' '#111111' anton-latin-400-normal.woff2
```

`gfx_<spec>.py` then sets `COMP` (that file), `FONTS` (the font file's path) and, for a clip in a small card, `PIP_SRC`
and `D['pip']`. `phone_mock.py` makes the b-roll as plain 1080x1920 mp4s the spec lists under `clips` (zoom `(1.0, 1.0)`,
a flat grade): `phone()` for a screen recording in a phone on the brand colour with a pop in and a push to the line that
matters, `card()` for the brand's art or the finished video in a bordered card with a label, `full()` for a camera view
cropped to fill the frame. A clip with sound (the finished video) is a source of its own, so its sound plays with it.

What that build taught:

- One question, then only answers. The hook can carry the question; every no after it starts on the answer.
- Split a line at its own pause and punch in on the second half (another zoom), so the jump reads as a cut.
- A 2.6 GB screen recording on Drive can be read in byte ranges into a sparse file (`truncate` to its size, then
  ranged requests for the index at the end and for the stretches needed); ffprobe and ffmpeg read that file.
  The index lists every packet's offset, so a keyframe sheet costs a few MB.
- The phone's own shutter is a two frame black blink in the recording. It is the photo moment: no added flash.
- Look at every frame of a screen recording before it goes in: a notification from another app sat on two
  keyframes of a timelapse, and the storyboard of an earlier version was left out because it was not clear whose face
  it showed.
- Push the phone in until the text is readable at phone size (about 1.6 times): at 1.0 the app text was too small.

His notes on the second cut (15 Dec 2026): a line he had fed her ("how do I do this, what do I need to get") had gone in as
hers, "cut that part out and make her say it instead"; "the reaction needs to be a little bit better"; "when the video is
playing, I think there should be a split screen", her reacting "in real time" on the top half and the video on the bottom;
a caption read "I don't know you" where the man says "I don't know English"; and the hooks he wants: talk to camera, her
reaction, her objection with no text, and "something funny and very stop the scroll". Then: one more, "a longer version"
with "extra moments".

The split screen is `D['split'] = [dict(s, e, t0)]` in `gfx_<spec>.py` (see `chunk_build.py`). Frame the reaction piece so
she sits in rows 0 to 960 (`focus` y = (top + 960 / 2 / z) / 1920 on a 1080x1920 source), set `PIP_SRC` to the finished
video, `SPLIT_VF` for its crop, `SPLIT_LABEL` and `LABEL_FONT` (a .ttf) for the label, and `D['capTop']` puts the captions
on the seam for those stretches (`[[s, e, 800]]`, the page reads it). The video's own sound goes under her voice.

What that taught:

- Whose words a line is: look at the mouths at eight frames a second before captioning a line as hers. Her own question
  came a few seconds after his, in her words ("How it's called?"), and that is the one that goes in.
- The phone's sound could not be found in the street sound by correlation (no peak stood out), so the video under her is
  lined up by eye: her words on what she sees ("there's the balloons" on the balloons), her biggest reaction on a
  strong shot, and a smeared stretch of the video left out by mapping each split piece to its own part of the video.
- A funny exchange from the wait (a local drink called "disgusting", his "don't say that too loud") is the scroll stopper.
  Search the transcript of the waiting for it: the jokes are in the small talk, not the pitch.
