"""batch 10 textures: sky gradients, star field, fog noise, beam gradient (PNG with alpha)"""
import os, numpy as np
from PIL import Image, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tex')
def grad(stops, h=512, w=64):
    ys = np.linspace(0, 1, h)[:, None]
    out = np.zeros((h, w, 3))
    for c in range(3):
        out[:, :, c] = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops]) * np.ones((1, w))
    return out
def save(a, name, alpha=None):
    a = np.clip(a, 0, 255).astype(np.uint8)
    if alpha is not None:
        im = Image.fromarray(np.dstack([a, np.clip(alpha, 0, 255).astype(np.uint8)]), 'RGBA'); im.save(os.path.join(OUT, name + '.png'))
    else: Image.fromarray(a).save(os.path.join(OUT, name + '.jpg'), quality=92)
# v=0 bottom (horizon)  v=1 top (zenith)  -> image row 0 is top
save(grad([(0, (40, 96, 190)), (.55, (110, 170, 230)), (.9, (200, 225, 245)), (1, (235, 240, 245))]), 'sky_day')
save(grad([(0, (40, 30, 90)), (.45, (150, 70, 130)), (.75, (245, 120, 70)), (.92, (255, 200, 110)), (1, (255, 225, 160))]), 'sky_sunset')
rng = np.random.default_rng(3)
n = grad([(0, (4, 6, 18)), (.7, (10, 18, 45)), (1, (25, 35, 70))], 1024, 1024)
for _ in range(1400):
    y, x = rng.integers(0, 900), rng.integers(0, 1024); b = rng.uniform(120, 255); r = 1 if rng.random() < .9 else 2
    n[max(0, y - r + 1):y + r, max(0, x - r + 1):x + r] = b
save(n, 'sky_night')
# soft fog: blurred noise alpha
f = rng.random((64, 64)); im = Image.fromarray((f * 255).astype(np.uint8)).resize((512, 512), Image.BICUBIC).filter(ImageFilter.GaussianBlur(18))
a = np.asarray(im).astype(float); a = (a - a.min()) / (a.max() - a.min())
yy, xx = np.mgrid[0:512, 0:512] / 511.
edge = np.clip(np.minimum.reduce([xx, 1 - xx, yy, 1 - yy]) * 5, 0, 1)
save(np.full((512, 512, 3), 235.), 'fog_card', a * edge * 200)
# beam: bright at top (v=1) fading to 0 at bottom, soft sides
bx = np.exp(-((xx - .5) / .28) ** 2); by = (1 - yy) ** 1.0
save(np.full((512, 512, 3), 255.), 'beam_grad', bx * (1 - yy) ** 1.4 * 255 * 0 + bx * (yy[::-1] ** 0) * 0 + bx * np.flipud(yy) ** 1.6 * 255)
# soft round glow
d = np.sqrt((xx - .5) ** 2 + (yy - .5) ** 2) * 2
save(np.full((512, 512, 3), 255.), 'glow_round', np.clip(1 - d, 0, 1) ** 2.2 * 255)
print('ok')
