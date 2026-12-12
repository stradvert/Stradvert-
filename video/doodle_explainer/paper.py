# crumpled light grey paper, 1080x1920, made in numpy (facets from random folds, lit from the top left)
import numpy as np, cv2, sys
W, H = 1080, 1920
rng = np.random.default_rng(7)
s = 2  # work at half size, then upscale
w, h = W // s, H // s
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
hf = np.zeros((h, w), np.float32)
for i in range(1100):
    cx, cy = rng.uniform(-0.1, 1.1) * w, rng.uniform(-0.1, 1.1) * h
    a = rng.uniform(0, np.pi)
    nx, ny = np.cos(a), np.sin(a)
    d = (xx - cx) * nx + (yy - cy) * ny
    r = rng.uniform(0.04, 0.28) * w
    wt = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))
    hf += rng.uniform(0.4, 1.0) * np.abs(d) * wt * rng.choice([-1, 1])
gx = cv2.Sobel(hf, cv2.CV_32F, 1, 0, ksize=3)
gy = cv2.Sobel(hf, cv2.CV_32F, 0, 1, ksize=3)
L = np.array([-0.6, -0.8])
sh = (gx * L[0] + gy * L[1])
sh = sh / (np.percentile(np.abs(sh), 99) + 1e-6)
sh = np.clip(sh, -1, 1)
sh = sh - cv2.GaussianBlur(sh, (0, 0), 40) * 0.7
sh = cv2.GaussianBlur(sh, (0, 0), 0.6)
base = 214 + 22 * sh
noise = rng.normal(0, 2.2, (h, w)).astype(np.float32)
img = base + cv2.GaussianBlur(noise, (0, 0), 0.6)
img = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)
img += rng.normal(0, 1.4, (H, W)).astype(np.float32)
img = np.clip(img, 0, 255)
rgb = np.stack([img - 1, img, img + 2], -1)  # a touch cool, like the reference
cv2.imwrite(sys.argv[1], np.clip(rgb, 0, 255).astype(np.uint8)[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 93])
