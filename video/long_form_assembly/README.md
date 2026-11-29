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

## Delivery

A 720p copy for the chat (about 19 MB a minute in this look) and the 1080p file in `video_out/`. Send the cut list
as a file too: it lets a later session change the cut without redoing the analysis.
