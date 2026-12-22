"""Thumbnail: album cover filling the whole tall frame, centred title block '노 래 해 석' / 'Min (미는 남자)'.
usage: python3 -I thumb.py cover.jpg fontdir outdir"""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
cov, fd, od = sys.argv[1:4]
C = Image.open(cov).convert('RGB')
from PIL import ImageEnhance
def fill(W, H):
    k = max(W / C.width, H / C.height); bw, bh = int(C.width * k + .5), int(C.height * k + .5)
    return C.resize((bw, bh), Image.LANCZOS).crop(((bw - W) // 2, (bh - H) // 2, (bw - W) // 2 + W, (bh - H) // 2 + H))
def make(W, H, name, s1, s2, bleed=True):
    im = fill(W, H)
    if not bleed:   # whole cover, blurred cover behind it
        im = ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(40))).enhance(.45)
        k = min(W / C.width, H / C.height); cw, ch = int(C.width * k), int(C.height * k)
        im.paste(C.resize((cw, ch), Image.LANCZOS), ((W - cw) // 2, (H - ch) // 2))
    f1 = ImageFont.truetype(fd + '/Pretendard-Black.otf', s1); f2 = ImageFont.truetype(fd + '/Pretendard-Black.otf', s2)
    d = ImageDraw.Draw(im)
    t1, t2 = '노 래 해 석', 'Min (미는 남자)'
    w1, w2 = d.textlength(t1, font=f1), d.textlength(t2, font=f2)
    gap = s1 * 1.3; blk = gap + s2 * 1.05
    ty = H / 2 - blk / 2 - s1 * .1
    p1, p2 = ((W - w1) / 2, ty), ((W - w2) / 2, ty + gap)
    # soft dark band + shadow behind the block
    g = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(g); cy, span = ty + blk / 2, blk * 1.1
    for y in range(H):
        a = max(0, 1 - abs(y - cy) / span); gd.line([(0, y), (W, y)], fill=int(150 * a * a * (3 - 2 * a)))
    im = Image.composite(Image.new('RGB', (W, H)), im, g)
    sh = Image.new('L', (W, H), 0); sd = ImageDraw.Draw(sh)
    sd.text(p1, t1, font=f1, fill=255, stroke_width=6, stroke_fill=255); sd.text(p2, t2, font=f2, fill=255, stroke_width=6, stroke_fill=255)
    im = Image.composite(Image.new('RGB', (W, H)), im, sh.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * .85)))
    d = ImageDraw.Draw(im); d.text(p1, t1, font=f1, fill='#ff5a5f'); d.text(p2, t2, font=f2, fill='white')
    im.save(f'{od}/{name}', quality=95)
make(1080, 1920, 'kuro2_test_song_cover_feed_9x16.png', 170, 104)
make(1350, 1080, 'kuro2_test_song_thumb_5x4.png', 140, 86, bleed=False)
