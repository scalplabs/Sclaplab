"""joodo-style screen treatment for the t10 test: barrel curve, RGB fringe, pixel grid, grain.
usage: python3 post_t10.py frames_dir out_dir"""
import sys, os, glob
import numpy as np
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
H, W = int(os.environ.get("PH", 1080)), int(os.environ.get("PW", 1350))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
nx, ny = (xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)
r2 = nx * nx + ny * ny


def remap(k):  # barrel: sample further out toward edges; k differs per channel = chromatic fringe
    f = 1 - k * r2
    sx = np.clip(W / 2 + nx * f * (W / 2) * (1 + k * .55), 0, W - 1)
    sy = np.clip(H / 2 + ny * f * (H / 2) * (1 + k * .55), 0, H - 1)
    y0, x0 = np.clip(sy.astype(np.int32), 0, H - 2), np.clip(sx.astype(np.int32), 0, W - 2)
    fy, fx = sy - y0, sx - x0
    w = [(1 - fy) * (1 - fx), (1 - fy) * fx, fy * (1 - fx), fy * fx]
    return (y0 * W + x0).ravel(), [v.ravel().astype(np.float32) for v in w]


def bilin(ch, m):  # sub-pixel sampling, so slow camera moves do not crawl
    i, w = m
    c = ch.ravel()
    return (c[i] * w[0] + c[i + 1] * w[1] + c[i + W] * w[2] + c[i + W + 1] * w[3]).reshape(H, W)


MAPS = [remap(.040), remap(.036), remap(.032)]  # R, G, B
# pixel grid (measured ~2.25 x 3 px at 720 wide -> ~4.5 x 6 px at 1080 height)
grid = (1 - .055 * (0.5 + 0.5 * np.cos(2 * np.pi * xx / 4.5))) * (1 - .085 * (0.5 + 0.5 * np.cos(2 * np.pi * yy / 6)))
vign = 1 - .18 * np.clip(r2 - .35, 0, None)
rng = np.random.default_rng(7)

files = sorted(glob.glob(os.path.join(src, "f_*.jpg")))[int(os.environ.get("PART", 0))::int(os.environ.get("NPART", 1))]
if os.environ.get("SKIP") == "1":  # only frames without an output yet
    files = [f for f in files if not os.path.exists(os.path.join(dst, os.path.basename(f)))]
for i, f in enumerate(files):
    a = np.asarray(Image.open(f).convert("RGB")).astype(np.float32)
    o = np.empty_like(a)
    for c, m in enumerate(MAPS):
        o[..., c] = bilin(a[..., c], m)
    o *= (grid * vign)[..., None]
    o += rng.normal(0, 3.2, (H, W, 1)).astype(np.float32)
    Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(os.path.join(dst, os.path.basename(f)), quality=94)
    if i % 50 == 0:
        print("post", i, "/", len(files), flush=True)
print("done", len(files))
