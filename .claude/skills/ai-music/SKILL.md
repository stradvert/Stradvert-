---
name: ai-music
description: AI generated music (text to music, 10 seconds to 10 minutes, instrumental or with lyrics) with ACE-Step 1.5, the repo Ryan sent on 11 Dec 2026 ("also these"). Saved for later, not set up. Use only when Ryan asks for AI music or AI generated background music by name on that job. Never by default and never in place of a licensed track he picked: his standing rule is real licensed music for his feed.
---

# AI music (saved for later, 11 Dec 2026)

Ryan sent https://github.com/ace-step/ACE-Step-1.5 with "also these" on 11 Dec 2026, with three other repos to save for later.
It was not used on the job in hand.

## When to use it

- Only when he asks for AI music, AI generated background music or this tool by name, on that job.
- Never by default. His standing rule (10 Dec 2026, repo `CLAUDE.md`): music on anything for his feed is a real licensed track he
  picked by ear, never one made in code or by AI. He asked for "actual music rather than generated music". Saving this tool does
  not change that rule. Asking for it on one job covers that job only.
- Never in place of a track he picked, and never on a client's ad unless he asks for it on that ad.
- Never to copy a real song: no covers of a real track, no real artist's track as the reference audio, no prompt naming an artist
  to imitate. The tool has a cover mode and a reference audio mode; with someone else's music they are how a copyright claim starts.
- The reply says plainly that the music is AI generated, with this tool, and where it plays.

## Licence

- Code: MIT (copyright 2026 ACEStep).
- Weights: MIT on the Hugging Face model cards (`ACE-Step/Ace-Step1.5` and `ACE-Step/acestep-v15-xl-turbo`, read 11 Dec 2026). The
  card says the generated music can be used for commercial purposes and that the training data is licensed, royalty free and
  synthetic music: their claim, not checked. The planner language models are built on Qwen3 and the text encoder is
  Qwen3-Embedding-0.6B. Read the card of any other model before using it.
- Their own disclaimer warns of copyright risk through likeness of style, and asks users to check originality and to disclose AI
  involvement. So client work is allowed by the licence, but still only on his word for that ad, with the AI line in the reply.

## What the repo has

Upstream: `ace-step/ACE-Step-1.5` (the README spells it `ACE-Step/ACE-Step-1.5`; same repo), commit `ca1e85f` (29 Aug 2026,
"fix(jetson): remove GPL video codecs ..."). Technical report arXiv 2602.00744, made by ACE Studio and StepFun. The MIT code may be
reused with its notice, but none of it is copied into this public repo. Clone it into the session scratch folder when needed:

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 https://github.com/ace-step/ACE-Step-1.5 "$SCRATCH/ACE-Step-1.5"
```

What it does: music from a caption of style tags and optional lyrics (50 or more languages, or instrumental), 10 seconds to 10
minutes, with BPM, key and time signature set by hand. Also repaint (regenerate one stretch), stem separation, accompaniment for
a vocal, reference audio for style, LoRA training on a few songs (GPU only). Two parts: a language model that plans the song
(0.6B, 1.7B or 4B) and a diffusion model that makes the sound (2B "turbo" in 8 steps, "sft" and "base" in 50, and 4B XL
versions). On a server, use the Python API (`docs/en/INFERENCE.md`: `GenerationParams` with `caption`, `lyrics`, `instrumental`,
`duration`, then `generate_music(...)`) or `cli.py` with a `.toml` config, not the Gradio page (`uv run acestep`, port 7860).

The README also advertises a free online service (acemusic.ai) and portable packages on files.acemusic.ai. Never upload his
material to the online service, and nothing is fetched from those hosts.

## Weights and hosts

- `huggingface_hub` downloads `ACE-Step/Ace-Step1.5` on first run: the VAE, the text encoder, the 2B turbo model and the 1.7B
  planner. Other models (`ACE-Step/acestep-5Hz-lm-0.6B`, `...-4B`, the sft, base and XL models) are separate repos there.
- huggingface.co is allowed in the environment. ModelScope (modelscope.cn) is not.
- Set `ACESTEP_DOWNLOAD_SOURCE=huggingface` (or `--download_source huggingface`). Left on auto, it tests a raw connection to
  www.google.com and, when that fails, goes to ModelScope first. Here the raw test may fail even though Hugging Face is reachable.
- Its text helpers can call outside language model services (OpenAI, Anthropic, z.ai, OpenRouter). Leave them off, and never
  give it a key.

## On this machine

- CPU only, 4 cores, about 16 GB of memory shared by everything. The project is built for a GPU: its docs call the CPU "slow,
  for testing only" and support inference only. Use the 2B turbo model with the planner off (`ACESTEP_INIT_LLM=false`, the
  DiT-only mode), and write the caption, BPM and key by hand. The 2B weights are about 4.7 GB in bf16, the XL about 9 GB: XL is
  out of reach here.
- Speed is not measured. The authors quote under 10 seconds a song on an RTX 3090. On this CPU expect many minutes for a short
  piece. Time a 10 second piece first (`profile_inference.py --device cpu --lm-backend pt`, after reading it) and give him an
  estimate after that, not before.
- Python 3.11 or 3.12 only; this machine's Python is 3.13, so the run needs its own Python (uv can fetch one).
- `uv sync` would pull a CUDA build of PyTorch from download.pytorch.org (gigabytes, useless here, and that host may not be
  allowed). Install a CPU PyTorch and the other packages by hand into a scratch environment, and propose a host only when he has
  asked for the music.
- Read the code it runs before running it: it is outside code, and it copies files into its checkpoint folder on start.

## Checks before anything goes out

- Claude cannot hear. Send short clips of each option in place under the picture, numbered, for him to choose by ear, as with
  the library tracks. Nothing goes in a final that he has not picked.
- Transcribe an instrumental with a speech model: it must hold no words. With lyrics, read them back and search them with the
  private word list.
- Measure it like any library track: loudness, true peak, the level under his voice, real mid range (a phone loses what is under
  150 Hz), and the beat against the cut if the cut sits on it.
- The reply says the music is AI generated, with this tool, and asks him to listen once before posting.
