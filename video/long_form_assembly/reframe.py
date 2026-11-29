# reframe.py: where should a 16:9 window sit on a vertical frame? Face boxes from YuNet, then a simple rule.
# Vertical footage in a wide video is cropped to fill the screen. Never bars, never a blurred copy at the sides.
import cv2, numpy as np
import os, sys
sys.path.insert(0, os.getcwd())
import project
M = project.FACE_MODEL        # YuNet face detector (face_detection_yunet_2023mar.onnx, on Hugging Face under opencv)
WIN = 608
_det = None


def faces(bgr):
    """bgr at any size (vertical frame). returns [(x, y, w, h, score)] in 1080x1920 coordinates"""
    global _det
    h, w = bgr.shape[:2]
    if _det is None:
        _det = cv2.FaceDetectorYN.create(M, '', (360, 640), 0.6, 0.3, 50)
    im = cv2.resize(bgr, (360, 640), interpolation=cv2.INTER_AREA) if (w, h) != (360, 640) else bgr
    _, out = _det.detect(im)
    if out is None:
        return []
    s = 1080 / 360.0
    return [(float(o[0]) * s, float(o[1]) * s, float(o[2]) * s, float(o[3]) * s, float(o[14])) for o in out]


def window_top(fs, default=0.34):
    """top row of the 608 high window for one frame, or None when there is nobody to frame"""
    fs = [f for f in fs if f[3] > 34]
    if not fs:
        return None
    big = max(f[3] for f in fs)
    fs = [f for f in fs if f[3] >= 0.42 * big]
    top = min(f[1] for f in fs)
    bot = max(f[1] + f[3] for f in fs)
    if bot - top > 0.72 * WIN:                       # too far apart: stay with the biggest face
        f = max(fs, key=lambda f: f[3])
        top, bot = f[1], f[1] + f[3]
    c = (top + bot) / 2
    y = c - 0.40 * WIN                               # faces sit a little above the middle
    if (bot - top) > 0.80 * WIN:                     # a face bigger than the window: centre it, eyes to chin
        y = c - 0.47 * WIN
    elif (bot - top) > 0.45 * WIN:                   # big close face: keep headroom
        y = min(y, top - 0.10 * WIN)
    return float(np.clip(y, 0, 1920 - WIN))
