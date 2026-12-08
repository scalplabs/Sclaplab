"""16:9 썸네일, ep06 쇼츠 표지 느낌: 고대 그림을 화면 가득 깔고 하얗게 바래게(wash) 한 뒤 자모 글자를 얹는다.
사용: python3 -I compose_16x9_wash.py mask.png 그림.jpg out.png 글자색 강조색 [cx cy zoom wash]
 cx,cy: 그림에서 화면 중심으로 올 위치(0~1), zoom: 확대, wash: 바램 정도(0~1)"""
import sys, numpy as np
from PIL import Image, ImageFilter, ImageEnhance
Image.MAX_IMAGE_PIXELS = None
mk, ph, out, fg, ac = sys.argv[1:6]
cx, cy, zm, wa = (list(map(float, sys.argv[6:10])) + [.5, .4, 1.0, .42][len(sys.argv[6:10]):])
W, H = 1280, 720
hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
p = Image.open(ph).convert('RGB')
s = max(W / p.width, H / p.height) * zm; cw, ch = W / s, H / s
x0 = min(max(cx * p.width - cw / 2, 0), p.width - cw); y0 = min(max(cy * p.height - ch / 2, 0), p.height - ch)
p = p.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
p = ImageEnhance.Color(p).enhance(.85).filter(ImageFilter.GaussianBlur(1.2))
a = np.asarray(p, np.float32)
a = a * (1 - wa) + hx('#f3e6c4') * wa                       # 크림색으로 바래기
a += np.random.default_rng(3).normal(0, 4, (H, W, 1))
m = Image.open(mk).convert('RGB'); M = Image.new('RGB', (W, H), 'black'); M.paste(m, (28, (H - m.height) // 2))
mm = np.asarray(M, np.float32) / 255; tm = mm.max(2, keepdims=True); isac = (mm[..., 1:2] < .5) & (tm > .02)
o = a * (1 - tm) + np.where(isac, hx(ac), hx(fg)) * tm
Image.fromarray(o.clip(0, 255).astype(np.uint8)).save(out); print('ok', out)
