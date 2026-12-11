---
name: ai-sound-effects
description: AI generated sound effects from a video clip or a line of text, with MMAudio (Sony and UIUC, CVPR 2025), the repo Ryan sent on 11 Dec 2026 ("also these"). Saved for later, not set up. Use only when Ryan asks for AI sound effects or AI generated sound by name on that job. Never by default, never for music, never in place of a licensed track he picked. Its weights are non-commercial only (CC BY-NC 4.0), so never on client work.
---

# AI sound effects (saved for later, 11 Dec 2026)

Ryan sent https://github.com/hkchengrex/MMAudio with "also these" on 11 Dec 2026, with three other repos to save for later. It
was not used on the job in hand.

## When to use it

- Only when he asks for AI sound effects, AI generated sound or this tool by name, on that job.
- Never by default. Effects made in code (whooshes, hits, risers in the template mixers) and natural sound from the footage
  stay the normal route.
- Never for music, and never in place of a licensed track he picked. His standing rule (10 Dec 2026): music on anything for his
  feed is a real licensed track he chose by ear, never one made in code or by AI; he asked for "actual music rather than generated
  music". The model can drift into background music by itself: an output with a tune in it is thrown away.
- The reply says which sounds were AI generated, with this tool, and where they sit.

## Licence first

- Code: MIT (copyright 2024 Sony Research Inc.).
- Weights: CC BY-NC 4.0, non-commercial use only. The model card on Hugging Face says so in as many words (read 11 Dec 2026), and
  the README adds that the training sets carry their own licences and the authors "do not guarantee that the pre-trained models
  are suitable for commercial use".
- So: never on a client's ad or anything made for a client. His own feed sells his agency, so treat it as commercial too: before
  the first use on a job, tell him the licence in one line and use it only if he still says yes. Say it again in the delivery.

## What the repo has

Upstream: `hkchengrex/MMAudio`, commit `974010a` (23 Feb 2026, "mobile friendly"). Paper: "Taming Multimodal Joint Training for
High-Quality Video-to-Audio Synthesis" (CVPR 2025). The MIT code may be reused with its notice, but none of it is copied into
this public repo. Clone it into the session scratch folder when needed:

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 https://github.com/hkchengrex/MMAudio "$SCRATCH/MMAudio"
```

What it does: sound in sync with a video clip (`demo.py --video clip.mp4 --prompt "..."`), or sound from text alone (leave out
`--video`). It writes a `.flac` and an `.mp4` with the new sound laid on, into `./output` (run it from its own work folder). The
default length is 8 seconds, the length it was trained on: longer or shorter works but gets worse, so make long beds in pieces.
`--negative_prompt` steers away from a sound (use "music, speech"), `--seed` makes a take repeatable, `--num_steps` (25) and
`--cfg_strength` (4.5) as in the demo. How it reads the picture: CLIP at 8 frames a second on 384 x 384, and a sync model at 25
frames a second on the centre square of the frame, so on a vertical clip only the middle of the picture drives the timing.

Known limits, from the README: it sometimes makes speech-like mumbling, sometimes adds background music, and does not know
unusual sounds (it can do "gunfire" but not "RPG firing").

## Weights and hosts

Downloaded by the demo on first run, each with an MD5 check in `mmaudio/utils/download_utils.py`:

- The sound network from huggingface.co (`hkchengrex/MMAudio`): `mmaudio_large_44k_v2.pth` (3.9 GB, the recommended one),
  `mmaudio_small_44k.pth` (601 MB), and medium and 16 kHz versions.
- From the repo's GitHub release `v0.1`: `v1-44.pth` (the 44.1 kHz VAE, 1.2 GB), `synchformer_state_dict.pth` (907 MB), and for
  16 kHz `v1-16.pth` and `best_netG.pt`.
- From Hugging Face through their own libraries: the CLIP model `apple/DFN5B-CLIP-ViT-H-14-384` and the vocoder
  `nvidia/bigvgan_v2_44khz_128band_512x`.

huggingface.co and GitHub release downloads both work in the environment as it is. The training code can send mail through
Mailgun; inference never does, and no key is ever given to it.

## On this machine

- CPU only, 4 cores, about 16 GB of memory shared by everything. `demo.py` falls back to the CPU by itself. It runs in bfloat16
  by default: on the CPU try `--full_precision` if bfloat16 is slow or fails.
- Memory, from the file sizes in full precision (not measured): the large model with CLIP, the sync model, the VAE and the vocoder
  is around 10 GB. The small 44 kHz model saves about 3 GB. Run nothing else beside it.
- Speed is not measured. The authors quote about 6 GB of GPU memory in 16-bit; on this CPU expect minutes for one 8 second take.
  Time one take first and give him the estimate after that, not before.
- Install into a scratch virtual environment: PyTorch first, then the package. PyTorch from PyPI on Linux pulls large CUDA
  libraries; the CPU-only build sits on download.pytorch.org, which may not be allowed in the environment: check, and propose the
  exact host once, with the reason, only when he has asked for the sounds. The rest (`pip install -e .` from the clone) comes
  from PyPI. Read `demo.py` and the code it calls before running it: it is outside code.

## Checks before anything goes out

- Transcribe every generated sound with a speech model and search it, with the private word list, for words: the model makes
  speech-like noise, and a word that is heard is not allowed through.
- Measure it like any other sound: loudness, true peak, the level against his voice (the voice stays on top), and the band it sits
  in (a phone speaker loses what is under 150 Hz).
- Check the sync on the frames: the hit lands on the frame of the action, within a frame or two.
- Claude cannot hear. Say so, and send short clips of the sound in place for him to choose by ear before it goes in a final.
- The reply names each AI sound, the licence line, and asks him to listen once before posting.
