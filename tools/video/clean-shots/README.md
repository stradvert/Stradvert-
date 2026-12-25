# Clean shots

The standard for every short-form cut from 25 December 2026. Ryan rejected an edit for "weird panning" and "terrible framing". The cause was an automatic zoom whose crop stayed pinned to the first frame, so the picture slid sideways on every shot.

**Rules**
- No automatic zoom or drift, ever. A shot is locked still unless the camera is following someone walking.
- Frame by face, not by eye: find the face, put the eyes at about 36 percent of the height. In a two-shot both faces are fully in. Nobody is cut in half.
- In a fast montage every face is the same size in the same place.
- Never enlarge a source more than 3 times.
- Captions arrive word by word on the real spoken time, with a short blur-in. One yellow word.
- Save motion for a few designed moments (a wall of faces, a lid closing, tiles landing), each with a quiet sound.
- No plane selfies.

**Files**
- `shots.py`: `shot(file, in, frames, zoom, [(x, y) of each face], py=eye height)` returns steady, framed frames. Needs the YuNet face model at the path set in `faces()`.
- `captions.py`: `Cap(start, end, text, key word, times=[...])`, then `.draw(frame, t)`.
- `check_motion.py <folder of shots>`: lists every shot that slides more than 2 percent a second. Run it before sending anything.
