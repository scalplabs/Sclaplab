"""16:9 thumbnail, ep06 gold tone: gold base + sepia-gold portrait (black backdrop removed) + jamo mask on the left.
usage: python3 -I compose_16x9_gold.py mask.png photo.jpg out.png fg accent base shadow light blur [photoScale photoX]"""
import sys, numpy as np
from PIL import Image, ImageFilter
mk, ph, out, fg, ac, base, sh, li, bl = sys.argv[1:10]
sc = float(sys.argv[10]) if len(sys.argv) > 10 else 1.05; px = float(sys.argv[11]) if len(sys.argv) > 11 else .60
W, H = 1280, 720
hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
rng = np.random.default_rng(6)
# gold base with soft vignette and fine grain (stands in for the mosaic texture)
yy, xx = np.mgrid[0:H, 0:W]; v = 1 - .28 * (((xx - W * .7) / W) ** 2 + ((yy - H * .45) / H) ** 2) * 2.2
a = hx(base)[None, None] * v[..., None] + rng.normal(0, 6, (H, W, 1))
p = Image.open(ph).convert('L'); s = H * sc / p.height; p = p.resize((int(p.width * s), int(p.height * s)), Image.LANCZOS)
L = np.zeros((H, W), np.float32); ox, oy = int(W * px), int((H - p.height) * .35)
pa = np.asarray(p, np.float32); h2, w2 = min(H - max(oy, 0), pa.shape[0]), min(W - ox, pa.shape[1])
L[max(oy, 0):max(oy, 0) + h2, ox:ox + w2] = pa[:h2, :w2] / 255
sil = Image.fromarray(((L > .06) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)).point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.MinFilter(31)).filter(ImageFilter.ModeFilter(25))   # fill dark holes (eyes) inside the bust
alpha = np.asarray(sil.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255   # drop only the black studio backdrop
sep = hx(sh)[None, None] * (1 - L[..., None]) + hx(li)[None, None] * L[..., None]
a = a * (1 - alpha[..., None]) + sep * alpha[..., None]
img = Image.fromarray(a.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(float(bl)))
a = np.asarray(img, np.float32)
m = Image.open(mk).convert('RGB'); M = Image.new('RGB', (W, H), 'black'); M.paste(m, (28, (H - m.height) // 2))
mm = np.asarray(M, np.float32) / 255; tm = mm.max(2, keepdims=True); isac = (mm[..., 1:2] < .5) & (tm > .02)
o = a * (1 - tm) + np.where(isac, hx(ac), hx(fg)) * tm
Image.fromarray(o.clip(0, 255).astype(np.uint8)).save(out); print('ok', out)
