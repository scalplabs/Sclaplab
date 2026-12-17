"""Composite a jamo_cover mask (white text, accent line red, on black) over a blurred, tinted photo.
usage: python3 -I photo_jamo.py photo mask.png out.png fg accent tint tintAlpha blur [focusY]"""
import sys, numpy as np
from PIL import Image, ImageFilter
ph, mk, out, fg, ac, tint, ta, bl = sys.argv[1:9]; fy = float(sys.argv[9]) if len(sys.argv) > 9 else .35
m = Image.open(mk).convert('RGB'); W, H = m.size
p = Image.open(ph).convert('RGB'); s = max(W / p.width, H / p.height)
p = p.resize((int(p.width * s + .5), int(p.height * s + .5)), Image.LANCZOS)
ox = (p.width - W) // 2; oy = int((p.height - H) * fy); p = p.crop((ox, oy, ox + W, oy + H))
p = p.filter(ImageFilter.GaussianBlur(float(bl)))
hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
a = np.asarray(p, np.float32); a = a * (1 - float(ta)) + hx(tint) * float(ta)
mm = np.asarray(m, np.float32) / 255; tm = mm.max(2, keepdims=True); isac = (mm[..., 1:2] < .5) & (tm > .02)
col = np.where(isac, hx(ac), hx(fg))
o = a * (1 - tm) + col * tm
Image.fromarray(o.clip(0, 255).astype(np.uint8)).save(out); print('ok', out)
