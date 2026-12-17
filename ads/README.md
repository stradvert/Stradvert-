# Stradvert collage ads

Paper-collage documentary ads ("Vox style"), built entirely in code. No editor, no animator, no generated people.
The method, the rules and the Stradvert rails are in `.claude/skills/paper-collage-ads/SKILL.md`. Read that first.

## What is here

| Path | What it is |
|---|---|
| `stradvert-vox-01/` | Ad 1. The 290x story: a 1932 radio stunt, the Pepsi Challenge, New Coke, then Real Mad Honey's account |
| `stradvert-vox-02/` | Ad 2. The Black Friday story: two ads filmed in 2025 were Pulse of Potential's top two by spend in November 2026 |
| `*/out/*_share.mp4` | The file to watch and upload (1080x1920, 30 fps, about 13 MB) |
| `*/out/*_sheet.jpg` | One frame per scene, for a ten second visual check |
| `*/AD.md` | The five decisions, hook options, script, sources, proof used, open questions |
| `engine/` | The renderer: `collage.py` (paper, stamps, clippings), `props.py` (drawn objects), `render.py`, `vo.py`, `mix.py`, `check.py` |
| `music/` | Real recordings only, with rights notes in `music/CREDITS.md` |
| `setup.sh` | One-time install of the voice model, fonts and python packages |

## Make a new ad

```bash
bash ads/setup.sh
```

```bash
cp -r ads/stradvert-vox-02 ads/<new-ad> && rm -rf ads/<new-ad>/out ads/<new-ad>/vo
```

1. Lock the five decisions with Ryan (buyer, hero product, history, villain, offer). Write them in `AD.md`.
2. Edit `script.json`: one entry per spoken line (`show` is the caption text, `say` is how the voice should read it).
3. `python ads/engine/vo.py full ads/<new-ad>` and read the word-for-word result.
4. Edit `build.py`: each piece is cued to a spoken word. `python ads/<new-ad>/build.py stills full`, look at every still.
5. `python ads/<new-ad>/build.py`, then `build.py marks`, then `python ads/engine/mix.py ads/<new-ad> <name>`.
6. `python ads/engine/check.py ads/<new-ad> ads/<new-ad>/out/<name>.mp4`. All four lines must pass before it goes to Ryan.

## Swap in a real voice

Record the script on a phone in one take, no gaps between sentences, then:

```bash
python ads/engine/vo.py align ads/<ad> path/to/recording.wav
```

Re-run steps 4 to 6. Every piece re-times itself to the new take. Set `"voice_fx": {"radio": 0}` in `script.json`
for a clean voice, or leave it at 0.85 for the old wireless sound.

## New hook on the same body

Change only the `hook` line in `script.json` and the first scene in `build.py`, then run steps 3 to 6 again.
A second hook on the same body is a new ad to Meta. Ship two or three per body.
