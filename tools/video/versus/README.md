# Client call animations: engine

Ryan's signature style: his real cut-out inside an animated story built from what was actually said on a call, ending on a reason to follow.

- `lib.js`: canvas engine. Footage and cut-outs, face-tracked camera, captions, bars, arcade lettering (`ptext`), edge-safe shake (`jolt`), mosaic transition, the mystery end card (`nextCard`).
- `actors.js`: original pixel cast (Ryan, Dad, Mum, two in-house editors) dressed over the pixelfx skeleton.
- `toon.js`: flat cartoon world (street, people, phone with an ad playing, stamps, hearts, the striped stall).
- `speech.py`: cuts the dialogue from an edit list. Client lines are always pitched down (anonymous) and lifted.
- `trk.py`, `matte.py`: face tracking and cut-outs. `drive.js`: frame renderer. `enc.sh`: export at 1080x1920, -14 LUFS.

Setup: copy pixelfx `src` next to these as `px/`. In `px/core/rig.js`, export `PART` and add a `part` Int8Array to each posed pixel (0 for ink), because `actors.js` colours clothes by body part.

Lessons from Ryan's notes:
- Music sits about 20 dB under the voice, and about 15 dB under it when nobody is talking. Louder was "way too loud".
- Use the real context of the call. Family are cast members helping in ads, never opponents. No "Ryan vs" framing.
- Check who is speaking by pitch, loudness and lips before changing a voice. Ryan is close to the phone, the client is quieter and higher.

Rules: no client names, footage or call transcripts in this repo. Family only ever appear as pixel characters.
