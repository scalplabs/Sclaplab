"""Thumbnail: the album cover with 'Min (미는 남자) / 해 석' over the dark lawn/road area.
usage: python3 -I thumb.py cover.jpg fontdir outdir"""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
cov, fd, od = sys.argv[1:4]
C = Image.open(cov).convert('RGB')
def make(W, H, name, ty, s1, s2):
    bg = C.resize((W, int(C.height * W / C.width)) if W / H > C.width / C.height else (int(C.width * H / C.height), H))
    bg = bg.resize((max(W, bg.width), max(H, bg.height)))
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    im = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(40))).enhance(.45)
    if W / H < C.width / C.height: cw, ch = W, int(C.height * W / C.width)
    else: ch, cw = H, int(C.width * H / C.height)
    im.paste(C.resize((cw, ch), Image.LANCZOS), ((W - cw) // 2, (H - ch) // 2))
    # dark gradient behind the text
    g = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(g)
    ty = int(H / 2 - (s1 * 1.22 + s2 * 1.05) / 2 - s1 * .12)   # text block centred vertically
    cy, span = ty + (s1 * 1.22 + s2) / 2, s1 * 2.6
    for y in range(H):
        k = max(0, 1 - abs(y - cy) / span); k = k * k * (3 - 2 * k)
        gd.line([(0, y), (W, y)], fill=int(175 * k))
    im = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), im, g)
    d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(fd + '/Pretendard-Black.otf', s1); f2 = ImageFont.truetype(fd + '/Pretendard-Bold.otf', s2)
    t1 = 'Min (미는 남자)'; w1 = d.textlength(t1, font=f1); x1 = (W - w1) / 2
    t2 = '해  석'; w2 = d.textlength(t2, font=f2); p1 = (x1, ty); p2 = ((W - w2) / 2, ty + s1 * 1.22)
    sh = Image.new('L', (W, H), 0); sd = ImageDraw.Draw(sh)                     # soft shadow so the text reads on the pink house
    sd.text(p1, t1, font=f1, fill=255, stroke_width=6, stroke_fill=255); sd.text(p2, t2, font=f2, fill=255, stroke_width=6, stroke_fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * .85))
    im = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), im, sh); d = ImageDraw.Draw(im)
    d.text(p1, t1, font=f1, fill='white'); d.text(p2, t2, font=f2, fill='#ff5a5f')
    im.save(f'{od}/{name}', quality=95)
make(1080, 1920, 'kuro2_test_song_cover_feed_9x16.png', 1330, 118, 92)
make(1350, 1080, 'kuro2_test_song_thumb_5x4.png', 760, 104, 80)
