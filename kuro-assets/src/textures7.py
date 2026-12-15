"""Stadium textures: tex/crowd_col.png (one stand row of seated fans, tiles every 12 seats) and tex/crowd_empty_col.png.
run: python3 textures7.py"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tex')
W, H = 1536, 192
rng = np.random.default_rng(11)
SKIN = [(241, 204, 170), (224, 172, 128), (198, 140, 98), (150, 98, 64), (110, 72, 48), (250, 214, 186)]
SHIRT = [(20, 20, 24), (200, 36, 42), (236, 236, 236), (28, 52, 110), (240, 190, 40), (20, 20, 24), (200, 36, 42), (90, 90, 96), (46, 120, 70)]
HAIR = [(30, 24, 20), (60, 40, 26), (120, 84, 48), (200, 170, 110), (16, 16, 16), (90, 90, 90)]

def row(fill_p, name):
    im = Image.new('RGB', (W, H), (28, 34, 60)); d = ImageDraw.Draw(im)
    n = 12; sw = W / n
    # riser (bottom 45 %) and tread (top 55 %)
    d.rectangle([0, int(H * .55), W, H], fill=(48, 52, 62))
    d.rectangle([0, int(H * .55), W, int(H * .58)], fill=(150, 154, 160))
    for k in range(n):
        x0 = k * sw
        # empty seat (shell + back)
        d.rounded_rectangle([x0 + 8, H * .18, x0 + sw - 8, H * .56], 14, fill=(30, 60, 140))
        d.rounded_rectangle([x0 + 14, H * .22, x0 + sw - 14, H * .5], 10, fill=(38, 74, 168))
        if rng.random() > fill_p: continue
        cx = x0 + sw / 2 + rng.uniform(-8, 8); top = H * rng.uniform(.06, .16)
        shirt = SHIRT[rng.integers(len(SHIRT))]; skin = SKIN[rng.integers(len(SKIN))]
        tw = sw * rng.uniform(.56, .72)
        if rng.random() < .22:   # arms up
            for s in (-1, 1):
                d.line([(cx + s * tw * .4, H * .42), (cx + s * tw * .62, top - 6)], fill=shirt, width=9)
                d.ellipse([cx + s * tw * .62 - 6, top - 14, cx + s * tw * .62 + 6, top - 2], fill=skin)
        d.rounded_rectangle([cx - tw / 2, top + H * .2, cx + tw / 2, H * .86], 16, fill=shirt)
        if rng.random() < .3:   # scarf
            d.rectangle([cx - tw / 2 + 4, top + H * .2, cx + tw / 2 - 4, top + H * .26], fill=(200, 36, 42) if rng.random() < .5 else (236, 236, 236))
        hr = sw * .17
        d.ellipse([cx - hr, top, cx + hr, top + hr * 2.3], fill=skin)
        d.chord([cx - hr - 1, top - 2, cx + hr + 1, top + hr * 1.6], 180, 360, fill=HAIR[rng.integers(len(HAIR))])
        # legs on the riser
        d.rectangle([cx - tw * .35, H * .86, cx + tw * .35, H], fill=(36, 40, 58))
    im = im.filter(ImageFilter.SMOOTH)
    im.save(os.path.join(TEX, name), quality=90)

row(.9, 'crowd_col.jpg')
row(.0, 'crowd_empty_col.jpg')
print('ok')
