# Long form assembly: a rough cut of a vlog from one long raw

First used 28 Nov 2026 for a brand-facing YouTube vlog cut from a 2 h 10 min trip raw. Ryan's brief was to think
first: "Don't go straight into anything", "think of the idea", "how to title it, with hooks, the structure", "ask
questions". He records the voiceover himself. Once the plan and the script had been through two rounds of his
answers he said to fetch the new export and "start from there", which Claude read as the go-ahead for a first
assembly with no effects.

The output is a review copy, not a finished video: every piece carries a guide column that says what it is.

No footage, frames, transcripts, cut lists, `project.py` or `spec.py` live in this repo.

## Order of work

1. **Plan** (text, for his OK): the idea, titles, hooks, a chapter table with timecodes, what stays out, questions.
2. **Script** (text): three hooks on one body, a one line per domino logic chain, numbered voiceover lines, the
   sound from the footage quoted with timecodes, a table of every number counted from the footage, what stays out.
3. **Assembly** (this folder): the script order built from the raw, sound pieces cut on word edges, picture under
   each voiceover line with the line as guide text, no effects, no music.
4. His voiceover, then the styled pass.

## Layout

1920x1080. Footage shot vertical sits in a 4:5 panel on the left (864x1080, cropped from 1080x1350 of the frame, the
crop position is set per shot). The right column carries the chapter, a tag, the text, the raw timecode and the piece
name, over a blurred copy of the same shot. Footage shot wide fills the frame with the same information in a lower
third. Yellow tag: voiceover goes here. Green tag: sound from the footage. Grey tag: natural sound.

## Files

- `build.py`: `plan` (find each line in the transcript, align it, trim pauses, write `edl.json`), `ov` (guide
  overlays), `stills` (one frame of every piece in contact sheets), `video`, `audio`, `mux`.
- `project.example.py`, `spec.example.py`: the two files a project needs, kept in the session scratch folder.
- `qc.py`: transcribes every sound piece of the assembled mix so each cut can be read against the plan.
- `exports.py`: compares two exports of one timeline (sound offset, picture shift, corrupt audio packets).
- `lipcheck.py`: frame strip of a mouth crop with the loudness of one or two sound tracks, to settle sync.
- Uses `../raw_review/align.py` (word edges), `../raw_review/transcribe.py` and the denoise model from the other
  templates.

## How a sound piece is cut

`sync(id, near, first, last, text)` finds the line by its first and last words near a time. The CTC aligner gives
the edge of every word. The in and out sit just outside the first and last word, pauses longer than `gap` are cut
down, every edge moves to the quietest 30 ms nearby, and the sound fades over 8 ms in and 14 ms out. A line the
transcript gets wrong is placed by hand with `t=[(a, b), ...]`. `bleep='word'` puts a tone over one word.

## Checks that mattered

- **Find out what was shot wide before asking for a widescreen export.** A widescreen export of vertical footage is
  the same picture with black bars and less resolution. Scan the vertical file's keyframes for black bands top and
  bottom: those stretches are the only wide footage. Take vertical clips from the vertical export and wide clips
  from the widescreen one.
- **Two exports of one timeline can carry different sound.** Here the picture was identical frame for frame, the
  sound was identical outside one long clip, and inside it the two tracks sat up to a second apart. `exports.py`
  shows where. The cut points on that clip's audio lined up with the picture in one export, which pointed the wrong
  way: `lipcheck.py` on three words that start with closed lips showed the other export was the one in sync. Settle
  sync on the lips, then build one master track from the right parts of each.
- **Corrupt audio packets shorten a decode.** A plain decode drops them and everything after slides early. Decode
  with `aresample=48000:async=1:min_hard_comp=0.01:first_pts=0` and the timeline stays put.
- **Transcript word times drift around pauses.** Use them to find a line, never to cut it. Cut on aligned edges and
  read `qc.py` afterwards: about one piece in six needed a different anchor, a wider gap or hand placement.
- **A line both models hear differently.** Test it several ways, caption the majority and say so in the reply.
- **Transcribe the finished file and search it** for everything that must not be heard: a brand that has to stay
  out, another speaker on a call, an old handle, swearing, anything coached. Whisper hears speech under the
  placeholders too, so picture that has people talking in it runs silent under a voiceover line.
- **A time said on camera may be body clock time.** "Five in the morning" was said at midnight local time. Check
  before a caption or a line of script repeats it.
- **Numbers come from the footage.** Count asks, answers and finished demos from the transcript, list the timecodes
  in the script, and recount on picture before a counter goes on screen. A raw cannot show how many videos were
  delivered, so that number is never said.
- **A result that is not in the proof file** goes in only with the post itself on screen, and the cut opens on a
  hook that needs no number until the screenshot arrives.
- **Look at a still of every piece.** It caught a sleeping passenger, a parcel label, a finger over the lens, dark
  frames and shots used twice.

## Delivery

A 720p copy for the chat (about 13 MB a minute) and the 1080p file in `video_out/`. Send the script and the cut
list as files too: the cut list is what lets a later session change the cut without redoing the analysis.
