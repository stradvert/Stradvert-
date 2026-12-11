---
name: rotoscope-matting
description: Rotoscoping a person out of video with Robust Video Matting (an alpha matte per frame, no green screen), the repo Ryan sent on 11 Dec 2026 ("also these"). Already in use in the trailer templates (`rvm.py`). Use when an edit needs him cut out from the footage (type or graphics behind him, a background treatment, a cut-out over a plate), which the trailer style does by default, or when he asks for rotoscoping by name. People only, not objects.
---

# Rotoscope matting (saved 11 Dec 2026, already in use)

Ryan sent a link to the Robust Video Matting repo with "also these" on 11 Dec 2026, with three other repos to save for later.
His link was cut off at "PeterL1n/RobustVid", and the clone confirmed it: https://github.com/PeterL1n/RobustVideoMatting.

This repo already has it: the trailer templates cut the speaker out with it since 27 Nov 2026.

- `video/square_trailer_edit/rvm.py` (step 4 of that README) and `video/sales_call_montage/rvm.py`: our own short ONNX Runtime
  loop on the CPU. It reads `fr/%05d.jpg` and `scenes.json`, keeps the recurrent state through each scene (warmed up on the first
  frame three times so the first matte is steady), and writes one alpha PNG a frame into `al/`. The trailer copy skips scenes
  shown as full-frame cards.
- `prep_s.py` and `prep.py` turn the mattes into cut-outs (`fg/`) and plates.
- The `trailer-edit` skill says when the cut-out look is used.

So for a new job, copy that script from the template with the rest of the pipeline. Nothing needs to be cloned or installed.

## When to use it

- Any edit that puts something behind him: big type, a card, a background treatment (blur, darken, grade the plate apart from
  him). That is the trailer style, and the halfway styles when a graphic has to sit behind a head.
- When he asks for rotoscoping, a cut-out or a background swap by name.
- Not in the minimal style (its skill rules cut-outs out) or his fixed street interview look, unless he asks.
- A background swapped for somewhere he was not is labelled on screen, as the "Fake view" gag was (27 Nov 2026), and asked
  about first. Never use a cut-out to put a stranger somewhere they were not.

## What the repo has

Upstream: `PeterL1n/RobustVideoMatting`, commit `53d74c6` (13 Mar 2023, a merged pull request; nothing since). The paper is "Robust High-Resolution Video Matting with Temporal Guidance" (WACV 2022, made at ByteDance). A recurrent
network matting people in video with memory across frames: a frame in, the foreground colour and an alpha matte out, with no
background plate and no green screen. It is trained for people only.

Licence: GPL-3.0 for the code (re-released under it on 16 Sep 2021), and the weights come with the same release. Commercial
use is allowed, and the mattes and videos we make are ours. But GPL code copied into a file makes that file GPL: none of its
code is copied into this public repo, and `rvm.py` stays our own loop over the ONNX model. Clone it into the session scratch
folder only to read it:

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 https://github.com/PeterL1n/RobustVideoMatting "$SCRATCH/RobustVideoMatting"
```

Weights, all from the repo's GitHub release `v1.0.0` (GitHub release downloads work in the environment as it is):
`rvm_resnet50_fp32.onnx` (the one the templates use) and `rvm_mobilenetv3_fp32.onnx` (smaller and faster, which the authors
recommend for most uses), plus fp16, PyTorch, TorchScript and TensorFlow versions. The README also points to copies on Google
Drive and Baidu: not needed.

The ONNX route needs only `onnxruntime`, numpy and Pillow, which are installed. The repo's own `inference.py` and
`convert_video` need PyTorch 1.9 and PyAV: PyTorch is not installed on this machine, and nothing here needs it.

## Settings and speed

- `downsample_ratio`: pick it so the shrunk frame is between 256 and 512 pixels. Their table: 1920x1080 is 0.25 for a head and
  shoulders shot and 0.4 for a full body; 1280x720 is 0.375 and 0.6; 4K is 0.125 and 0.2. The templates use 0.4 on a 1080 square.
  Higher is not always better.
- Keep the recurrent state running through a shot and reset it at each cut. Warm it up on the first frame of a shot (the
  templates run that frame three times).
- Speed on this machine (CPU only, 4 cores, about 16 GB shared): about half a second a frame with ResNet50 on 1080 footage, as
  measured on the square trailer. A 30 second shot at 30 frames a second is about 7 to 8 minutes. MobileNetV3 is faster: measure
  it on the job before promising a time. The authors' 100 frames a second figures are for a GPU.
- Memory is shared: not next to a render, image generation or another model.

## Checks before anything goes out

- Look at the matte and the cut-out over a flat colour on stills at full size, at several points of each shot: hair, hands,
  fast moves, the edge of the frame, anything he holds (a phone or a mic can drop out of the matte), and a second person behind
  him (it mattes every person, so a passer-by comes forward with him).
- Watch the cut-out moving for edges that boil or flicker. A sheet of stills does not show it.
- Type behind him must stay behind him on every frame: where the matte fails, the type shows through his head.
- If a matte breaks on a shot, that shot goes out without the cut-out effect, and the reply says which.
