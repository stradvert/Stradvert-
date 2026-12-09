# Call clips

Short videos cut from a recording of him on calls: one cut, three hooks, in three shapes from one spec.
Square (1080x1080) for LinkedIn and X, vertical (1080x1920) for Reels, wide (1920x1080) if asked.
Light on editing by design: his face, his words as captions, a headline on the first frame, b-roll and a graphic
where a line needs one, the logo at the end. No music.

Nothing from a call is in this repo. Recordings, transcripts, specs with real lines, screenshots and client figures
stay in the job folder and in `video_out/`.

## How a video is made

Sound first, picture second.

1. A video is a list of pieces. A piece is a stretch of the recording and the words said in it (`segs` in the spec).
2. `al.py` aligns each piece's text to the sound (wav2vec2 CTC), cuts in the quiet beside the first and last word,
   levels each piece, joins them over the room's own tone, disguises the other speaker's voice (phone band, pitch
   moved) and brings the result to about -14 LUFS.
3. `eng.py` makes the picture follow the sound. His face is found through every piece and the window follows it.
   Each camera set-up in the recording has its own window and grade for each shape. Every second piece sits a
   little closer, so a cut between two pieces reads as a cut and not as a jump.
4. Captions come from the aligned words, one phrase at a time, the word being said in yellow.
5. The other speaker is never shown or named: their line appears on frosted glass under a role label.
6. A hook is an order of the same pieces with its own headline (a statement, then a bracket line in lowercase).
   The headline is on the first frame, because the first frame is the cover.
7. B-roll and graphics hang off words: "from the word that starts with X to the word that starts with Y".
8. The end card is the logo and stradvert.org. Nothing brand-like sits over the running video.

## Job folder

```
<job>/dl/call.mp4            the recording (or set CALLS_SRC)
<job>/work/a48.wav, a16.wav  its sound, mono, at 48 kHz and 16 kHz
<job>/models/w2v/            wav2vec2 CTC as ONNX: model.onnx and vocab.json
<job>/models/yunet.onnx      face detector
<job>/models/sh.rnnn         rnnoise model for the denoise step (left out if missing, or set CALLS_RNN)
<job>/fonts/                 Montserrat 500 to 800 and Instrument Serif regular and italic, as TTF (names in eng.F)
<job>/assets/logo.png        the logo (the crop box in draw_end fits the file used on the first job: set it for yours)
<job>/eng/                   the files in this folder, with your setups.py, clips.py and specs
<job>/out/                   wavs, logs, stills (st/), finished-file sheets (chk/), renders
```

`CALLS_DIR` points at the job folder if the code does not sit in `<job>/eng/`.

```bash
ffmpeg -i dl/call.mp4 -vn -ac 1 -ar 48000 -c:a pcm_s16le work/a48.wav
```

```bash
ffmpeg -i dl/call.mp4 -vn -ac 1 -ar 16000 -c:a pcm_s16le work/a16.wav
```

## Steps

1. Transcribe the whole recording (`../raw_review/`) and pick the videos. `wt.py t0 t1` prints the words of a
   stretch with times. `trace.py t0 t1` prints the level in 10 ms steps, full band and above 3.5 kHz: it shows who
   is speaking, where a word really ends and where a pause is long enough to cut in.
2. `setups.example.py` to `setups.py`: one entry for each camera set-up. `peek.py <seconds>` shows source frames with
   the face box over a ruler.
3. `clips.example.py` to `clips.py`: every b-roll source with the Drive file it came from. `strip.py` makes a sheet
   of frames of a local clip to pick the second a shot starts.
4. `spec.example.py` to one spec for each video.
5. Plan, look, render:

```bash
python3 -I run.py <spec> plan sq A
```

```bash
python3 -I run.py <spec> stills v B
```

```bash
python3 -I run.py <spec> frame sq C 1.8 12.0
```

```bash
./renderq.sh "<spec> sq A" "<spec> v A" "<spec> sq B"
```

   `plan` prints every piece with the level at its two cut points and its lowest word confidence: a low one means
   the text is not what is said. `stills` makes a sheet across the cut. One render at a time: `waitq.sh` starts
   the next queue when the running one has written its last line.
6. Check the finished files, then `finalize.example.py` moves them out under their delivery names.

## Checks on the finished files

| Tool | What it shows |
| --- | --- |
| `check.py file` | Streams, picture against sound length, tags, loudness, true peak, and a sheet of one frame a second. |
| `rb.py file ...` | The words a speech model hears in the finished sound. Search them for what must not be heard. |
| `headscan.py spec ...` | Every b-roll shot that plays while a headline is up, by hook. |
| `hl.py out.jpg file@t,t` | The band under the headline panel from finished files, to see heads against it. |
| `grab.py`, `tri.py` | Frames from several files on one sheet, and check sheets side by side. |

## A result from a screenshot

`G.proof` puts a crop of a real screenshot on a card, with a highlighter on each mark. `G.result` does the same and
then adds two of its cells on glass under the card: each term arrives with its cell, the total counts up and lands
on a word, and a small line follows. The terms are whole cents, so the total is exact, and the digits sit in cells
of one width so the count does not shake.

- The card shows cells and the exact sum of two of them. Never one cell times another: a dashboard rounds its
  ratios, so spend times the return shown does not give the value in the next cell.
- When what he says is rounder than the screenshot, his words stay as he said them and the card carries the
  screenshot's figures. The reply tells him where the two differ.
- A card that ends the video holds under the end card as it arrives (`over=0.5` on the item). Without it the card
  faded out a fifth of a second early and plain footage flashed between the two.
- Crop the screenshot to the columns the line is about, with its own date range as a second part of the card.

## What the first job taught

- In a vertical cut of a wide call frame the top edge of the source is the limit. To get a head clear of the
  headline, crop closer and pin the window to the top, then move the other speaker's line under his chin. Set it
  for each video (`frame`, `bub` in the spec), because he sits differently in each stretch.
- The glass panel hides the hair behind it. A head that looks a few pixels clear is usually behind the panel:
  measure again after a shift and look at a full-size frame.
- B-roll under a headline needs its own framing, by shape and by hook. A vertical source moves by `focus` in the
  square and by a zoom pinned to the top in the vertical. Scope the override to the hook (`hooks=[...]`), or
  files that are already finished change too.
- Both shapes of a hook carry the same sound. Prove it with a checksum of the audio stream, then read back once
  for each hook.
- A piece with a doubled word or a long pause is split into two pieces at the pause. A cut point set by hand
  (`fa`, `fb`) keeps the last consonant of a word: read the level above 3.5 kHz for where an "s" ends.
- A mumble that speech models cannot agree on is left alone when cutting it would leave a jump on his face.
- The loudness of the mono mix and of the stereo file agree. The peak does not: the file reads about 3 dB lower.
- `waitq.sh` waits for a count of lines in the queue log. Count the lines that are already there first.
- A spec edited while its render may have started is rendered again.
- A headline and a card can differ by shape: a short headline for the vertical, a narrower card in the square.

## What the first revision taught

- A note on one video rebuilds that video only, as the next version. `finalize.example.py` moves the files of
  every spec: for a revision, move only the files that changed, under the new version number, and leave the last
  version where it is.
- Before putting a result back in, find where it is said (`wt.py`), then read the level around it (`trace.py`).
  A figure worked out aloud comes as short sentences far apart. Each becomes its own piece, with a gap set by
  hand after the ones that end a thought (`gap` in the hook).
- A forced start (`fa`) set because the level at the aligner's edge looked low was wrong. The aligner had skipped
  an "uh". Read back the piece on its own before overriding the aligner.
- Name only a speech model that is already on disk (`WMODEL`). One that is not cached starts a download of several
  GB, and on a nearly full disk it fails halfway. Look at the cache and the free disk first.
- A change in the engine after a render means every file of that video is rendered again, and the checks run on
  the files of the last render.
- A piece that is in no hook takes its b-roll and graphics out with it. Nothing else in the spec needs to change.

## Not in this repo

Models: wav2vec2-base-960h as ONNX (`Xenova/wav2vec2-base-960h` on Hugging Face, Apache 2.0), the YuNet face
detector (`face_detection_yunet_2023mar.onnx`, under opencv on Hugging Face), an rnnoise model for `arnndn`.
Fonts: Montserrat and Instrument Serif (both under the Open Font License). Speech models for `wt.py` and `rb.py`
come from Hugging Face through faster-whisper (`WMODEL` picks one).
