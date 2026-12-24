#!/usr/bin/env python3
"""Float a screen recording in mid air next to someone looking at their device.

Studied frame by frame from Ryan's reference (see content/ads/style-references.md).

  float_screen.py BACKGROUND SCREEN OUT --corners "x,y x,y x,y x,y" [options]

Corners are top left, top right, bottom right, bottom left, as fractions of the frame.
BACKGROUND and SCREEN are videos. OUT is silent H.264. Add sound afterwards.
"""
import argparse, subprocess
import cv2, numpy as np

a = argparse.ArgumentParser()
a.add_argument("bg"); a.add_argument("screen"); a.add_argument("out")
a.add_argument("--corners", required=True)
a.add_argument("--start", type=float, default=0.0, help="seconds before the panel opens")
a.add_argument("--open", type=float, default=0.13, help="seconds the panel takes to open")
a.add_argument("--dim", type=float, default=0.72, help="background brightness")
a.add_argument("--opacity", type=float, default=0.95)
a.add_argument("--radius", type=float, default=0.045, help="corner radius, share of panel width")
a.add_argument("--feather", type=float, default=2.0, help="soft edge in pixels")
A = a.parse_args()

bg, sc = cv2.VideoCapture(A.bg), cv2.VideoCapture(A.screen)
fps = bg.get(cv2.CAP_PROP_FPS)
W, H = int(bg.get(3)), int(bg.get(4))
sw, sh = int(sc.get(3)), int(sc.get(4))
C = np.float32([[float(v) for v in p.split(",")] for p in A.corners.split()]) * [W, H]
mid = np.float32([(C[0] + C[3]) / 2, (C[1] + C[2]) / 2, (C[1] + C[2]) / 2, (C[0] + C[3]) / 2])

r = int(A.radius * sw)
mask = np.zeros((sh, sw), np.uint8)
cv2.rectangle(mask, (r, 0), (sw - r, sh), 255, -1); cv2.rectangle(mask, (0, r), (sw, sh - r), 255, -1)
for c in ((r, r), (sw - r, r), (r, sh - r), (sw - r, sh - r)): cv2.circle(mask, c, r, 255, -1)
src = np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]])

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
    "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p",
    "-movflags", "+faststart", A.out], stdin=subprocess.PIPE)
n, last, screen = 0, None, None
while True:
    ok, f = bg.read()
    if not ok: break
    f = f.astype(np.float32) * A.dim
    t = n / fps - A.start
    if t >= 0:
        ok, s = sc.read()
        screen = s if ok else screen
        k = 1 - (1 - min(1, 0.5 + 0.5 * t / max(A.open, 1e-6))) ** 2     # opens from about half height
        M = cv2.getPerspectiveTransform(src, np.float32(mid + (C - mid) * k))
        p = cv2.warpPerspective(screen, M, (W, H), flags=cv2.INTER_AREA).astype(np.float32)
        m = cv2.GaussianBlur(cv2.warpPerspective(mask, M, (W, H)), (0, 0), A.feather).astype(np.float32)[..., None] / 255
        shadow = cv2.GaussianBlur(m, (0, 0), W / 60)[..., None]
        f *= 1 - 0.45 * np.roll(shadow, int(H * .006), 0)
        room = cv2.resize(cv2.resize(f, (8, 8), interpolation=cv2.INTER_AREA), (W, H))
        p = p * 0.9 + room * 0.1                                            # screen picks up the room colour
        f = f * (1 - m * A.opacity) + p * m * A.opacity
    enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes()); n += 1
enc.stdin.close(); enc.wait(); print(A.out, n, "frames", W, H)
