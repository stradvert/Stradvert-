# Street interview reel

An organic street interview for his own feed, cut from one raw: a walk-up hook with both people in frame, a run of
no's that fill a row of boxes, the yes, and a pay-off held to the very end. Vertical 1080x1920. Not an ad: no brand,
no logo, no link and no end card unless he asks. No music in the file (he adds a sound in the app).

Nothing from a shoot is in this repo. Raws, transcripts, specs with real lines and notes stay in the job folder and
in `video_out/`.

## How a reel is made

Sound first, picture second.

1. A reel is a list of pieces. A piece is a stretch of a source and the words said in it (`segs` in the spec). A piece
   with no words (a walk-up, a look, a laugh) is used from its first second to its last as given.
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
who says yes, anyone who asks not to be posted, coached takes, and any word that must not be heard.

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

`check.py`: streams, picture against sound length, tags, loudness, peak by second, sheets of frames.
`rb.py`: what a speech model hears in the finished file, searched for terms that must not be heard. The list is a
private file in the job folder, one term a line.

## Rules this template carries

- Count only asks with an answer on camera, keep them in the real order, and the boxes match the asks shown. An ask
  shown out of order keeps its own box (`pos`).
- The first frame of every hook has him and the stranger in it. A shot of him asking one person is followed by that
  person's answer.
- An X or a tick sits between or above the heads. Type never sits on a head.
- Something hidden in pixels is shown later in the same video.
- A clip made by an image or video model is labelled as an AI video for as long as it is up.
- A person who says on camera that they should not be in a video stays out.
- A client's name is never heard, shown or written in an organic cut: run `rb.py` with the private list.

## Status

Built on 9 Dec 2026. Run so far on two test clips only (a ten second vertical clip and one walk-up from an older raw):
plan, stills, sound, render and the finished-file check. The first delivered reel will add what it teaches here.
