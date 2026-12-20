"""중앙 빨간 글씨 썸네일 (1280x720). 사용: python3 -I center_red.py 배경.jpg out.png "1줄" "2줄" [작은줄]
배경을 어둡게 눌러 빨간 글씨가 튀게 하고, 글씨는 Pretendard Black + 흰 테두리 + 그림자."""
import sys, os
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
bg, out, l1, l2 = sys.argv[1:5]; small = sys.argv[5] if len(sys.argv) > 5 else ''
HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(HERE, '../build/pipeline/px/Pretendard-Black.otf')
W, H = 1280, 720; RED = (232, 18, 26)
im = Image.open(bg).convert('RGB').resize((W, H), Image.LANCZOS)
im = ImageEnhance.Color(im).enhance(.55); im = ImageEnhance.Brightness(im).enhance(.42).filter(ImageFilter.GaussianBlur(2.2))
d = ImageDraw.Draw(im)
def fit(txt, maxw, maxh):
    s = 260
    while s > 40:
        f = ImageFont.truetype(F, s); b = d.textbbox((0, 0), txt, font=f, stroke_width=0)
        if b[2] - b[0] <= maxw and b[3] - b[1] <= maxh: return f
        s -= 4
    return ImageFont.truetype(F, s)
from PIL import ImageFont
lines = [l for l in (l1, l2) if l]
fs = [fit(l, 1160, 250) for l in lines]; sz = min(f.size for f in fs); fs = [ImageFont.truetype(F, sz) for _ in lines]
sm = ImageFont.truetype(F, 54) if small else None
gap = int(sz * .12); hs = [d.textbbox((0, 0), l, font=f)[3] - d.textbbox((0, 0), l, font=f)[1] for l, f in zip(lines, fs)]
smh = 70 if small else 0; tot = sum(hs) + gap * (len(lines) - 1) + smh; y = (H - tot) // 2
if small:
    w = d.textlength(small, font=sm); d.text(((W - w) / 2, y - 6), small, font=sm, fill=(255, 255, 255)); y += smh
sh = Image.new('L', (W, H), 0); sd = ImageDraw.Draw(sh); yy = y
for l, f, h in zip(lines, fs, hs):
    b = d.textbbox((0, 0), l, font=f); x = (W - (b[2] - b[0])) / 2 - b[0]
    sd.text((x + 8, yy - b[1] + 10), l, font=f, fill=255, stroke_width=14, stroke_fill=255); yy += h + gap
im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .85)))
d = ImageDraw.Draw(im)
for l, f, h in zip(lines, fs, hs):
    b = d.textbbox((0, 0), l, font=f); x = (W - (b[2] - b[0])) / 2 - b[0]
    d.text((x, y - b[1]), l, font=f, fill=RED, stroke_width=10, stroke_fill=(255, 255, 255)); y += h + gap
im.save(out); print('ok', out, sz)
