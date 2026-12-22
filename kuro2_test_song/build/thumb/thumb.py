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
    for y in range(H):
        k = min(1, max(0, (y - (ty - s1 * 1.6)) / (s1 * 1.6)))
        gd.line([(0, y), (W, y)], fill=int(205 * k))
    im = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), im, g)
    d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(fd + '/Pretendard-Black.otf', s1); f2 = ImageFont.truetype(fd + '/Pretendard-Bold.otf', s2)
    t1 = 'Min (미는 남자)'; w1 = d.textlength(t1, font=f1); x1 = (W - w1) / 2
    d.text((x1, ty), t1, font=f1, fill='white', stroke_width=0)
    t2 = '해  석'; w2 = d.textlength(t2, font=f2)
    d.text((x1 + w1 - w2, ty + s1 * 1.22), t2, font=f2, fill='#ff5a5f')
    im.save(f'{od}/{name}', quality=95)
make(1080, 1920, 'kuro2_test_song_cover_feed_9x16.png', 1330, 118, 92)
make(1350, 1080, 'kuro2_test_song_thumb_5x4.png', 760, 104, 80)
