"""Finishing pass for a rendered Blender frame sequence, then H.264.

Soft bloom on bright parts only (never a milky frame), a gentle vignette, very light grain.
Usage: python3 finish.py frames_dir out.mp4 [--fps 30] [--bloom 0.22] [--grain 1.2]
Frames are read in name order (f_0001.png ...). Sound is added in the edit, never here.
"""
import glob
import os
import subprocess
import sys

import cv2
import numpy as np

args = sys.argv[1:]
src, out = args[0], args[1]


def opt(name, default):
    return type(default)(args[args.index(name) + 1]) if name in args else default


FPS = opt('--fps', 30)
BLOOM = opt('--bloom', 0.22)     # how much of the blurred highlights goes back in
THRESH = opt('--thresh', 0.72)   # only pixels brighter than this bloom
GRAIN = opt('--grain', 1.2)      # noise in 8-bit steps; keep it low (heavy grain was the first mistake)
VIG = opt('--vig', 0.16)

files = sorted(glob.glob(os.path.join(src, '*.png')))
if not files:
    sys.exit('no frames in ' + src)
h, w = cv2.imread(files[0]).shape[:2]
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / np.sqrt(2)
vig = (1.0 - VIG * np.clip(r, 0, 1) ** 2.2)[..., None]

ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
                       '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow',
                       '-crf', '14', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out],
                      stdin=subprocess.PIPE)
for n, f in enumerate(files):
    im = cv2.imread(f).astype(np.float32) / 255.0
    lum = im.max(axis=2, keepdims=True)
    hi = im * np.clip((lum - THRESH) / (1 - THRESH), 0, 1)
    glow = cv2.GaussianBlur(hi, (0, 0), w / 90) * 0.6 + cv2.GaussianBlur(hi, (0, 0), w / 30) * 0.4
    im = 1 - (1 - im) * (1 - BLOOM * glow)          # screen blend keeps whites from clipping hard
    im *= vig
    rng = np.random.default_rng(n)                  # seeded per frame, so a re-render matches
    g = rng.normal(0, GRAIN / 255.0, (h, w, 1)).astype(np.float32)
    im = np.clip(im + g, 0, 1)
    ff.stdin.write((im * 255 + 0.5).astype(np.uint8).tobytes())
ff.stdin.close()
ff.wait()
print(out, len(files), 'frames')
