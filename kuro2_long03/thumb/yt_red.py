"""유튜브형 썸네일 (1280x720): 선명·고채도 배경 + 중앙 빨간 극굵은 글씨, 검정 두꺼운 테두리 + 그림자.
사용: python3 -I yt_red.py 배경.jpg out.png "1줄" "2줄" [cx cy zoom] [위치 0~1, 기본 .5]"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
bg, out, l1, l2 = sys.argv[1:5]
cx, cy, zm, pos = (list(map(float, sys.argv[5:9])) + [.5, .5, 1.0, .5][len(sys.argv[5:9]):])
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../build/pipeline/px/Pretendard-Black.otf')
W, H = 1280, 720
p = Image.open(bg).convert('RGB'); s = max(W / p.width, H / p.height) * zm; cw, ch = W / s, H / s
x0 = min(max(cx * p.width - cw / 2, 0), p.width - cw); y0 = min(max(cy * p.height - ch / 2, 0), p.height - ch)
a = np.asarray(p.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)), np.float32) / 255
lum = (a @ [.299, .587, .114])[..., None]; a = lum + (a - lum) * 1.35                    # 채도 ↑
a = np.clip((a - .48) * 1.22 + .5, 0, 1) ** .95                                         # 대비 ↑
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2)
a *= (1 - .35 * np.clip((r - .42) / .3, 0, 1))[..., None]                               # 가벼운 비네트
im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(2, 60, 2))
d = ImageDraw.Draw(im); lines = [l for l in (l1, l2) if l]
TR = -.03
def wid(t, f): return sum(d.textlength(c, font=f) for c in t) + TR * f.size * (len(t) - 1)
sz = 150
while sz > 60 and max(wid(l, ImageFont.truetype(F, sz)) for l in lines) > 1120: sz -= 3
f = ImageFont.truetype(F, sz); lh = int(sz * 1.08); asc = f.getbbox('가')[1]
y = int(H * pos - lh * len(lines) / 2)
SW = max(10, int(sz * .085))
def put(dr, fill, stroke, off=(0, 0), sw=SW):
    yy_ = y
    for l in lines:
        x = (W - wid(l, f)) / 2 + off[0]
        for c in l: dr.text((x, yy_ - asc + off[1]), c, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke); x += dr.textlength(c, font=f) + TR * sz
        yy_ += lh
sh = Image.new('L', (W, H), 0); put(ImageDraw.Draw(sh), 255, 255, (6, 12), SW + 4)
im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .75)))
dd = ImageDraw.Draw(im); put(dd, (12, 12, 14), (12, 12, 14)); put(dd, (236, 22, 30), (236, 22, 30), sw=0)
im.save(out); print('ok', out, sz)
