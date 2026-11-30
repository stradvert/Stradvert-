# Many clips: a trip that arrives as dozens of files

A long form can start from one long raw (see the folder above) or from a trip spread over several Drive folders: phone clips,
exports, finished ads, b-roll. These four scripts turn that into something that can be read and looked at before a plan is written.
No footage, transcripts, file ids or results are stored here.

Run from the project folder (it gets `dl/`, `wav/`, `proxy/`, `info/`, `tr/`, `sheets/`).

```bash
python3 ingest.py > ingest.log 2>&1
```

```bash
python3 transcribe.py > transcribe.log 2>&1
```

Start both in the background. `ingest.py` reads `manifest.py` (see `manifest.example.py`), fetches small files first so the index
fills in quickly, and keeps only originals under 400 MB: the rest stay as review copies and are fetched again for the build.
`transcribe.py` follows the `wav/` folder and stops when the ingest is done. On 4 cores the pair ran 109 minutes of footage
(14 GB, 80 clips) in about an hour.

```bash
python3 sheets.py <group> 10
```

A strip of frames for every clip of a group, in shooting order. Look at these before trusting a transcript: they show who is
in shot, where, and whether a clip is wide or vertical.

```bash
python3 show.py <key> [<key> ...]
```

A transcript in lines of about fifteen seconds with timecodes.

## What to look for

- **The Drive side first.** Check a folder's `visibility` before sharing anything: a folder he sent as a link is usually already
  open by link, and its files download as they are. Search for folders by the date window of the trip, not only by name:
  half of the first trip's folders did not carry the place in their title.
- **His own words on camera are the facts.** A piece to camera before leaving, the plan for the day said out loud, a brief to
  whoever is in the take, a note to the editor at the end of a clip. They say who came, what was scripted and who was acting.
  Search every transcript for them before writing a plan, and mark each clip in the index: genuine ask, lines fed, acted.
- **Never work out who someone is from a face.** Use what he says, and ask him to confirm.
- **File times give the numbers.** How many minutes a shoot took, how many people said no in that window, and whether a
  "minutes later" in an ad is what the clock says.
- **A file can be in the folder and not be for this video.** An intro recorded for another audience, with prices or income
  in it, is flagged and left out.
- **Check his proof file before a title.** It holds the figures that can be said, how to say them, and names that are never said.

The index goes to him as a file in `video_out/` (never in this repo), in shooting order, one line a clip: length, what is in it,
and how it can be used.
