# "Ryan vs" series: animation engine

Ryan's signature style: his real cut-out inside an animated fight or story, ending on a mystery next opponent and a follow line.

- `lib.js`: canvas engine. Footage and cut-outs, face-tracked camera, captions, health bars, arcade lettering (`ptext`), edge-safe shake (`jolt`), mosaic transition, the "NEXT FIGHT" end card (`nextCard`).
- `actors.js`: original pixel fighters (Ryan, Dad, Mum) dressed over the pixelfx skeleton.
- `speech.py`: cuts the dialogue from an edit list. Client lines are always pitched down (anonymous) and lifted.
- `trk.py`, `matte.py`: face tracking and cut-outs. `drive.js`: frame renderer. `enc.sh`: export at 1080x1920, -14 LUFS.

Setup: copy pixelfx `src` next to these as `px/`. In `px/core/rig.js`, export `PART` and add a `part` Int8Array to each posed pixel (0 for ink), because `actors.js` colours clothes by body part.

Rules: no client names, footage or call transcripts in this repo. Family only ever appear as pixel characters.
