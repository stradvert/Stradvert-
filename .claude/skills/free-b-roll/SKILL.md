---
name: free-b-roll
description: Free stock b-roll from Pixabay, Pexels and Unsplash (search, download with credits, cut full frame over a video keeping its sound), from the free-b-roll repo Ryan saved on 11 Dec 2026. Use only when Ryan asks for outside or stock b-roll on a job, or says his own footage is not good enough for a shot. Never by default: rule 4 still says b-roll is his own footage.
---

# Free b-roll (saved for later, 11 Dec 2026)

Ryan sent https://github.com/matt-j-penny/free-b-roll and said "put this in saved as skills when i need good brolls",
then "dont use for this project just save for another time". So it is saved here and was not used on the job in hand
(the Harroman client ads).

## When to use it

- Only when he asks for outside b-roll, stock footage or "better brolls from the internet" on that job. His own footage
  comes first every time (rule 4 in the repo `CLAUDE.md`). Each use is an exception to rule 4 at his request: say in the
  reply which shots are not his.
- Never on a client's ad unless he asks for it on that ad, and never inside his fixed street interview look.
- Never as if it were his shoot: no stock person passed off as a stranger he stopped, no stock place passed off as
  where he filmed. Establishing shots, objects, textures and cities are the safe use (like the Wikimedia shots on the LA video).

## What the repo has

Upstream: `matt-j-penny/free-b-roll`, commit `ad0a142` (2 Dec 2026). No licence file, so its code is not copied into this
public repo. Clone it into the session scratch folder when needed:

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 https://github.com/matt-j-penny/free-b-roll "$SCRATCH/free-b-roll"
```

- `scripts/stock.py search "<what the shot shows>" --type video --n 6`: searches Pixabay and Pexels (video and photos) and
  Unsplash (photos). `get <source:id> --out-dir broll/` downloads one pick and writes its author, page and licence to
  `broll/SOURCES.md`.
- `scripts/assemble.py cutaways.json --out new.mp4`: full-frame cutaways over a video, centre-cropped, original sound kept.
  Our own engines place b-roll better (`broll=` in the street interview engine, `trip/add_outside.py` on long form), so
  use `stock.py` to find and fetch, and our engines to place.

Read both scripts again before running them: it is outside code, run with `python3 -I` from outside its folder.

## Before the first search

1. Keys: `PIXABAY_API_KEY`, `PEXELS_API_KEY`, `UNSPLASH_ACCESS_KEY` (each free). A source without a key is skipped.
   Ask for them with the secure credential form only, with the steps in the message first (where to make the key, what to
   copy). A key typed or screenshotted in the chat is never used: tell him to delete it.
2. Network: the environment does not allow these hosts yet (pixabay.com, api.pexels.com, api.unsplash.com and the hosts
   their files download from). Propose the exact hosts once, when he asks for stock b-roll, with the reason.
3. The script sends a generic client name. Keep it that way: nothing personal in a request.

## Picking and placing

- Search with what the shot shows ("drone shot of a city at night"), not the words spoken over it. Look at the previews
  before downloading, and fetch only the picks (the libraries rate limit, and Pixabay asks for results not to be stored).
- Match the look: crop to the frame, grade it to sit next to his phone footage (pull a strong cast, add a little grain),
  check a still beside his own shot before it goes in.
- Look at every frame for a logo, a web address, a number plate, a recognisable real person used as a punchline, or a
  real company's screen. Any of those comes out.
- Each clip used once, muted unless he asks for its sound.
- Credits: copy the lines from `SOURCES.md` into the delivery (description or notes) even where the licence does not
  require them.
