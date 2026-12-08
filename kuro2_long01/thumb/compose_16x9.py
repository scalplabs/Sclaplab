"""16:9 YouTube thumbnail in the ep06 jamo style: jamo mask on the left, blurred portrait on the right.
usage: python3 -I compose_16x9.py mask.png photo.jpg out.png fg accent tint tintAlpha blur [photoScale photoX]"""
import sys, numpy as np
from PIL import Image, ImageFilter
mk, ph, out, fg, ac, tint, ta, bl = sys.argv[1:9]
sc = float(sys.argv[9]) if len(sys.argv) > 9 else 1.0; px = float(sys.argv[10]) if len(sys.argv) > 10 else .62
W, H = 1280, 720
hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
p = Image.open(ph).convert('RGB'); s = H * sc / p.height; p = p.resize((int(p.width * s), int(p.height * s)), Image.LANCZOS)
edge = np.asarray(p, np.float32)[:, :8].mean((0, 1))           # fill colour taken from the photo's left edge
bg = Image.new('RGB', (W, H), tuple(int(v) for v in edge)); bg.paste(p, (int(W * px), int((H - p.height) * .35)))
bg = bg.filter(ImageFilter.GaussianBlur(float(bl)))
a = np.asarray(bg, np.float32); a = a * (1 - float(ta)) + hx(tint) * float(ta)
m = Image.open(mk).convert('RGB'); M = Image.new('RGB', (W, H), 'black'); M.paste(m, (28, (H - m.height) // 2))
mm = np.asarray(M, np.float32) / 255; tm = mm.max(2, keepdims=True); isac = (mm[..., 1:2] < .5) & (tm > .02)
o = a * (1 - tm) + np.where(isac, hx(ac), hx(fg)) * tm
Image.fromarray(o.clip(0, 255).astype(np.uint8)).save(out); print('ok', out)
