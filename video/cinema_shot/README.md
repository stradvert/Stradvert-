# Cinema shot (Blender inserts)

Short 3D graphic shots, rendered in Blender, that drop into an edit: a bar chart that rises, a count, a
title card. Built on the working method in a cinema skill pack Ryan shared on 11 Dec 2026, adapted to
this server and to his rules. The skill is `.claude/skills/cinema-shot/SKILL.md`.

## Set up (once a session)

```
pip install --no-cache-dir bpy==5.3.1
```

Blender as a Python module, about 430 MB to download and 1.3 GB on disk. It needs the Python version the
wheel was built for (3.13 here). No display and no GPU: Cycles on the CPU.

## Bar chart rise

```
python3 bar_rise.py spec.bar.example.json out --still 150 --samples 16   # the hero frame
python3 bar_rise.py spec.bar.example.json out --frames 1-150 --samples 8 # the clip, as PNG frames
python3 finish.py out/frames shot.mp4                                      # bloom, vignette, grain, H.264
```

- Heights come from the numbers, baseline zero (the top of the plinth). Long lens (85 mm), close to
  square-on, so perspective does not change a ratio.
- The number above a bar rides its top and shows the bar's real height frame by frame. It never shows
  more than the final value during the overshoot, and money is rounded down, never up.
- One accent (his yellow, `#FCEF00`) on the one bar the shot is about. The rest are dark.
- Labels for a group of bars sit on the plinth's face, so tiny bars stay honest slivers.
- Standard view transform, so the yellow stays his yellow (AgX shifts it).
- Spec keys: `size`, `seconds`, `currency`, `title`, `subtitle`, `bars` (`name`, `value`, `accent`,
  `order`), `groups`, `hmax`, `gap`, `x0`, `plinth`, `pool_x`, `lens`, `fstop`, `cam_from`, `cam_to`,
  `target`, `title_pos`, light powers (`key_w`, `rim_w`, `fill_w`, `pool_w`), `haze`.

## Card cull (twelve ads in, seven die, five live)

```
python3 card_cull.py spec.json out --still 70,160 --samples 8   # stills to check the beats
python3 card_cull.py spec.json out --frames 1-162 --samples 8   # the clip
python3 finish.py out/frames cards.mp4 --fps 30
```

- A grid of ad cards on stepped tiers (`rows` x `cols`). Each pops in on its own beat, the dead ones fall
  back flat and go dark, the survivors push forward with a yellow rim and a yellow play glyph.
- Put the beats on his words: `in_at` on the first word of the count, `die_at` on "died", `live_at` on
  "survived" (seconds from the start of the shot), with `in_step`, `die_step`, `live_step` as the stagger.
- `survivors` is a list of card indexes. The count on screen is the count he says, nothing more: no
  labels, no numbers on the cards.
- Other keys: `size`, `seconds`, `lens`, `target`, `cam_from`, `cam_to`.
- First used on 11 Dec 2026 for an X post at 1080x1080: about 16 s a frame at 8 samples, 162 frames in
  about 45 minutes.

## Render times on this server (4 CPUs, 11 Dec 2026)

| Setting | Time a frame at 1920x1080 |
| --- | --- |
| Real haze (volume), 64 samples | about 300 s |
| No haze, 48 samples | about 146 s |
| No haze, 16 samples | about 50 s |
| No haze, 8 samples, 4 bounces, denoised | about 20 to 30 s |

A 5 second shot (150 frames) at the last setting is about an hour. 4K is out of reach here: say so.
Haze is faked with a soft spot of light on the backdrop behind the subject.

## Bugs already met

- `transform_apply()` applies location as well by default. The bars then scaled from the world origin
  and floated. Pass `location=False, rotation=False, scale=True`.
- `read_factory_settings` wipes loaded fonts. Load fonts after it.
- A count-up keyed to the target height lagged the eased bar and sat inside it, yellow on yellow.
  It now follows the bar's evaluated height.
