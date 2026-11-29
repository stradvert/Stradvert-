# Long form: a draft of a vlog from one long raw

First used 28 and 29 Nov 2026 for a brand-facing YouTube vlog cut from a 2 h 10 min trip raw, all of it shot
vertical. Ryan's brief was to think first: "Don't go straight into anything", "think of the idea", "how to title it,
with hooks, the structure", "ask questions". He records the voiceover himself.

**A draft has to look like the video.** The first cut went out as a storyboard: footage in a bordered 4:5 panel
with a column of guide text. His answer: "visually, this looks really shit", "The borders with the portraits don't
really look good at all", "I can't picture the video". The second draft was the same cut made with `draft.py`: full
frame, captions, counter. Use `draft.py`. `build.py` still does the planning underneath, and its own panel layout is
only for looking at a cut yourself.

No footage, frames, transcripts, cut lists, `project.py` or `spec.py` live in this repo.

## Order of work

1. **Plan** (text, for his OK): the idea, titles, hooks, a chapter table with timecodes, what stays out, questions.
2. **Script** (text): three hooks on one body, a one line per domino logic chain, numbered voiceover lines, the
   sound from the footage quoted with timecodes, a table of every number counted from the footage.
3. **Draft** (`draft.py`): the script order, full frame, with captions and graphics. His lines that are not recorded
   yet show as narration subtitles with a small VOICEOVER chip.
4. **The sit-down.** When the footage is all vertical, ask for one early: him to camera, shot wide. It gives a long
   video its spine and replaces most of the voiceover. Send how to film it and the numbered lines.
5. His recording goes in, then the finishing pass.

## The look (draft.py)

- **Vertical footage fills the frame.** A 1080x608 window of the vertical picture, scaled to 1920x1080 with a light
  sharpen. `reframe.py` finds the faces (YuNet) and puts them a little above the middle. The window holds still
  unless a face would leave it, and then it follows slowly. A shot with nobody in it uses the hint in the cut list,
  `{'fy': rows}` to set the window by hand or `{'pan': (from, to)}` for a tilt down a tall subject. Footage shot wide
  is used as it is. Never bars, never a blurred copy at the sides.
- **Captions** on the real sound: Montserrat 800, three or four words at a time, the spoken word on a yellow block.
  The text is written by hand from two transcription passes and timed to the audio of the assembled cut with the CTC
  aligner.
- **Narration subtitles** for each voiceover line, phrase by phrase at reading pace, in a dark pill.
- **Chapter pill** top left for three seconds at each chapter.
- **Counter** top right through a run of asks (`ask='no' | 'yes' | 'name'` on a sound piece), with a cross or tick as
  each one lands, and a **wall of tiles** under one voiceover line: every ask as a small picture, the no's dimmed.
- **Title** after the hook and an **end card** with stradvert.org. Nothing branded over the running video.
- Picture with people talking in it runs silent under a voiceover line, with a bed of clean air from the raw.

## Files

- `draft.py`: `plan`, `audio`, `caps`, `track`, `tiles`, `stills [ids]`, `render [ids]`, `mux`.
- `meme.py`, `retro.py`, `snd_meme.py`, `ring.py`, `music_plan.example.py`: the meme layer (below). `vo_tools.py`, `vomap.example.py`: his voiceover into the cut. `laughs.py`, `commons.py`, `fetch_slice.py`.
- `reframe.py`: the face rule for the 16:9 window.
- `build.py`: finds each line in the transcript, aligns it, trims pauses (`draft.py` imports it).
- `qc.py`: transcribes every sound piece of the assembled mix so each cut can be read against the plan.
- `exports.py`: compares two exports of one timeline (sound offset, picture shift, corrupt audio packets).
- `lipcheck.py`: frame strip of a mouth crop with the loudness of one or two sound tracks, to settle sync.
- `project.example.py`, `spec.example.py`: the two files a project needs, kept in the session scratch folder.
- Fonts: convert the woff2 files in `../minimal_portrait_reel/fonts/` to ttf with fontTools into the project's
  `fonts/` folder. Face model: `face_detection_yunet_2023mar.onnx` (on Hugging Face under opencv).

## How a sound piece is cut

`sync(id, near, first, last, ...)` finds the line by its first and last words near a time. The CTC aligner gives the
edge of every word. The in and out sit just outside the first and last word, pauses longer than `gap` are cut down,
every edge moves to the quietest 30 ms nearby, and the sound fades over 8 ms in and 14 ms out. A line the transcript
gets wrong is placed by hand with `t=[(a, b), ...]`. `bleep='word'` puts a tone over one word.

## Checks that mattered

- **Find out what was shot wide before asking for a widescreen export.** A widescreen export of vertical footage is
  the same picture with black bars and less resolution. Scan the vertical file's keyframes for black bands top and
  bottom: those stretches are the only wide footage.
- **Two exports of one timeline can carry different sound.** `exports.py` shows where. Settle sync on the lips with
  `lipcheck.py` (a word that starts with closed lips), then build one master track from the right parts of each.
- **Corrupt audio packets shorten a decode.** Decode with `aresample=48000:async=1:min_hard_comp=0.01:first_pts=0`.
- **Transcript word times drift around pauses.** Use them to find a line, never to cut it. Read `qc.py` afterwards.
- **Look at a still of every piece, in the final look.** It caught a face detector following a television, a face
  bigger than the window, a shot of a sleeping passenger, a parcel label, a finger over the lens and shots used twice.
- **Leave out footage that cannot be made to look good.** A dark side-on call in a hotel room came out of the draft
  and its story moved to the sit-down.
- **A line both models hear differently** is tested several ways. If it stays unclear, it comes out.
- **Transcribe the finished file and search it** for everything that must not be heard, including under the
  narration.
- **A time said on camera may be body clock time.** Check before a caption or a script line repeats it.
- **Numbers come from the footage,** with their timecodes listed in the script. A result that is not in the proof
  file goes in only with the post itself on screen.

## The meme layer (meme.py, retro.py, snd_meme.py)

Added 29 Nov 2026 for the third draft of the same vlog. Ryan called the full-frame draft "very good" and asked for more:
better b-roll (his good sections first, outside clips where his were dark, "match the quality"), a take shown as one take
instead of cut up, the clip a guest quotes, the client's old look ("people will cliick this becayse they know it", "a meme
style edit with funny music"), "subtle transtions", a black and white freeze with crickets on a question he does not answer,
a counter that is not "hidden in the corner", more funny moments ("try look for parts with laughing", "retention is key"),
and "typography going over the broll" for his lines. Then a new hook: his voiceover over a run of no's, each marked with an X.

**Keep the last draft untouched** in its own folder and build the next one beside it. He asked for that.

What the layer draws, all from the cut list:

- **Counter window** top left in a 2000s window with the brand's old icon: the search box holds the question, big numbers,
  one block per ask. Each result pops as a stamp in the middle and flies into its block. `ask=` on a sound piece, `hit='word'`
  for the word the answer lands on. The hook has its own short counter (`{'hit': seconds, 'hk': 'no'}` on a shot, `hask=` on
  a sound piece): the picture drops to black and white when the X lands.
- **Download pop-ups** top right: a real answer as a file name finishing in a Downloads window (`toast=('name.exe', 'word')`).
- **Big type for his lines**: `ty='phrase / phrase with *accent words* / !phrase the scene draws itself'`. Sans capitals with
  the accent words in a serif italic, word by word at reading pace, a soft dark band behind that gets stronger on a bright
  picture. A small YOUR LINE tag with the line number sits bottom left so he can find it when he records.
- **Punch-ins**: jump cuts inside one answer alternate 1.00 and 1.07, `punch={'word': 1.12}` snaps in on a punchline,
  `boom='word'` adds the low hit. Narrated pictures push in slowly and get a gentle curve and vignette.
- **Transitions**: a five frame zoom blur either side of a chapter, a short tear around the drawn scenes. Cuts inside a run
  of answers stay hard cuts.
- **Scenes** (`('G', 'old_search')` and so on): a free-licence screenshot of the old program, doubled with hard pixels, with a
  camera that moves over it. Its promo, sales line and third party link are painted out, and text goes in with its own small
  pixel type. `old_slot` is a slot that waits for a file from him, and says so.
- **Outside clip in a player window** (source `C`), **freeze** (`freeze(id, 'V', t, dur, face=(x, y))`: black and white, a
  push towards the face, grain, and the sound pass adds crickets).
- **Sound** (`snd_meme.py`, `music_plan.py`): four cues synthesised in code (a fast chip tune, a tiptoe cue, a happy bounce,
  a slower one), levels by kind of piece, each cue cut dead where the plan says (before a yes, at the freeze), plus effects
  from `meme.py cues`: stamps, chimes, a dial-up handshake, typing, a sad trombone, booms.

Tools: `laughs.py` (laughter probability for a long recording, using an open-licence ONNX model as data), `commons.py` and
`fetch_slice.py` (free-licence clips, paced). New settings in `project.py`: `EXTRA_SRC`, `EXTRA_AUDIO`, `RETRO_ASSETS`
(`icon.png`, `window.png`), `QUERY`, `STATUS`, `COUNTER_TITLE`, `BRAND`, `CLIP_FILE`, `SLOT_FILE`.

What it taught:

- **A laugh is a pointer, not a pick.** The scan found six new beats in two hours of raw. Several of the loudest laughs sat
  inside coached takes and stayed out. Read the transcript around each one.
- **Forced alignment fits your text into the window you give it.** With the window a second early, the words were squeezed
  into the wrong sound and the piece cut off its own punchline. Transcribe a wider window with word times first, then align,
  then read the piece back from the assembled mix.
- **Three passes can split on a phrase.** Run three models and more than one window, caption the majority, tell him.
- **Synthesised music measured as RMS can be all bass.** Check the share of energy under 120 Hz (it was 60 percent) and bring
  it under a third, or it vanishes on a phone and booms on speakers.
- **Free media is rate limited, not blocked.** The server answers 429 with a Retry-After: wait that long and ask again, one
  request at a time. Ask the API for the file's address instead of guessing it. A ranged request for the first 40 MB of a
  1080p version was enough for two shots.
- **An outside clip has to sit next to phone footage.** Pull its grade towards neutral, add a little sharpening and grain,
  make it 30 frames a second with motion interpolation, and use it once or twice. It needs its credit line.
- **Nothing that could pass as his trip.** A stock airliner in another airline's colours stayed out.
- The render of ten minutes took about half an hour on four cores with the sound pass running beside it.

## Draft 4: a score like a phone, the reveal, and his voice (ring.py, vo_tools.py)

His notes on the meme draft: the intro music "is cheesy it should be dramatic to build up then funny in the right moments and
maybe polyphonic ringtone can be the music"; after the teaser answer "it needs to pause and say coming up"; the story must not
read as if he flew to every city ("this is just where I go" to one); windows "always in same corners" looked basic. Then he sent
the winning video, a screenshot of its post, and a ten minute voiceover recording.

- **`ring.py`**: every cue in two-operator FM voices (lead, bell, pluck, bass) with thin drums, and the music bus through a
  phone-band filter (240 Hz to 7 kHz). `build` rises under the hook and ends on the first beat of `hold`, a suspense cue.
  The tune (`theme`) arrives with the title. Check a build by measuring its level every two seconds: it should climb.
- **The reveal.** The hook shows the winner pixelated in a tall player window (`('B', t, None, {'mystery': True})`). No line
  before the end names it. At the end a list of the candidates runs a highlight down and lands on it (`old_pick`), the posted
  video plays with its own sound, and strips cut from his own screenshot of the post sit beside it (`{'post': True}`): the real
  pixels, never a redrawn interface. The numbers he says are the ones readable on that screenshot.
- **COMING UP.** `freeze(id, 'V', None, 1.5, look='coming')` holds the last frame of the piece before it under a card.
- **Windows that move.** `meme.py sides` looks for faces under each piece of a counter and gives it the clear top corner. The
  counter opens in the middle and docks. Pop-ups cascade from the other side.
- **His voice (`vo_tools.py`, `vomap.py`).** `cut` cleans the recording (rnnoise, a little compression), finds each line by its
  first and last words, trims pauses longer than half a second, levels it like the speech in the cut and writes one file per
  line. `qc` reads every line back. `align` gives the time of each word of the big type. `meme.py plan` then makes every line's
  pictures as long as he takes to say it, the mix lays the lines in, and the type shows his words as he says them.

What it taught:

- **A voiceover recording is a raw.** Ten minutes held four and a half of lines: retakes, a false start inside a line, asides
  he waved off himself. Take the last complete take, not the last attempt.
- **Word times from the transcript drift by seconds around retakes and pauses.** Five lines came out with a stray word or the
  tail of the take before. Align the words of the whole stretch, set those cuts by hand, read the line back.
- **Some of what he says cannot go in, and that is his call to reverse:** a view count he "thinks" it reached (no screenshot),
  a claim about a client's product that could not be checked, an aside that some reactions are not organic, a remark about
  walking up to a pretty girl. Leave them out, list them in the reply.
- **Do not let a plain convolve near thirty million samples.** A moving average by running sum takes a second.

## Delivery

A 720p copy for the chat (about 19 MB a minute in this look) and the 1080p file in `video_out/`. Send the cut list
as a file too: it lets a later session change the cut without redoing the analysis.
