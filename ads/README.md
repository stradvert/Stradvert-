# Stradvert collage ads

Paper-collage documentary ads ("Vox style"), built entirely in code. No editor, no animator, no generated people.
The method, the rules and the Stradvert rails are in `.claude/skills/paper-collage-ads/SKILL.md`. Read that first.

## What is here

Two angles, three hooks each: six ads. Every angle tells the history of street interviews, then lands on one
client's ad account.

| Path | What it is |
|---|---|
| `stradvert-vox-01/` | Angle 1. Street interviews in advertising: a 1932 radio stunt, the Pepsi Challenge, New Coke, then Meta putting roughly 290 times more budget behind our street ad in Real Mad Honey's account |
| `stradvert-vox-02/` | Angle 2. Street interviews in the press: a 1921 newspaper column, Jackie Kennedy's first job, then two ads filmed in 2025 still on top in Pulse of Potential's account on Black Friday 2026 |
| `*/a`, `*/b`, `*/c` | One folder per hook. Same body, different opening |
| `*/*/out/*_share.mp4` | The file to watch and upload (1080x1920, 30 fps) |
| `*/*/out/*_sheet.jpg` | One frame per scene, for a ten second visual check |
| `*/AD.md` | The five decisions, the three hooks, the script, sources, proof used, open questions |
| `*/script.json` | The master script: the body once, the hooks under `"hooks"` |
| `*/takes/` | The narrator's checked reads, one file per line, shared by the three hooks |
| `stradvert.py` | What every Stradvert ad shares: the product page and the offer page |
| `engine/` | The renderer: `collage.py`, `props.py`, `render.py`, the narrator `voice.py` and `vo.py`, `variants.py`, `mix.py`, `check.py` |
| `voice/storyteller.wav` | The clip the narrator takes its tone from. Synthetic, nobody's real voice |
| `music/` | Real recordings only, with rights notes in `music/CREDITS.md` |
| `setup.sh` | One-time install of the voice models, fonts and python packages |

## Make a new angle

```bash
bash ads/setup.sh
```

```bash
cp -r ads/stradvert-vox-02 ads/<new-angle> && rm -rf ads/<new-angle>/{a,b,c,takes}
```

1. Lock the five decisions with Ryan (buyer, hero product, history, villain, offer). Write them in `AD.md`.
   The history is always street interviews through history.
2. Edit `script.json`. Each line is one or two full spoken sentences (`show` is the caption, `say` is how the
   voice should read it when numbers or symbols need spelling out). Three hooks under `"hooks"`.
3. `python ads/engine/variants.py ads/<new-angle>` writes `a/`, `b/`, `c/`.
4. `python ads/engine/vo.py full ads/<new-angle>/a` (then `b`, `c`). Every line must come back word for word.
5. Edit `build.py`: each piece is cued to a spoken word. `python ads/<new-angle>/build.py a stills full`, look at
   every still.
6. `python ads/<new-angle>/build.py a`, then `build.py a marks`, then
   `python ads/engine/mix.py ads/<new-angle>/a <name>`.
7. `python ads/engine/check.py ads/<new-angle>/a ads/<new-angle>/a/out/<name>.mp4`. Format, loudness and words
   must all pass before it goes to Ryan.

## New hook on an existing angle

Add an entry under `"hooks"` in `script.json` and a `hook_<id>` function in `build.py`, then run steps 3 to 7
for that id. Only the new opening line is recorded: the body reads are reused from `takes/`.
A second hook on the same body is a new ad to Meta.

## Swap in a real voice

Record the script on a phone in one take, then:

```bash
python ads/engine/vo.py align ads/<angle>/<hook> path/to/recording.wav
```

Re-run steps 5 to 7. Every piece re-times itself to the new take. Set `"voice_fx": {"radio": 0}` in `script.json`
for a clean voice, or leave it at 0.7 for the old wireless sound.

To keep the narrator but change its tone, point `"ref"` in `script.json` at a different 10 to 15 second clip.
Only use a real person's voice there with that person's say-so.
