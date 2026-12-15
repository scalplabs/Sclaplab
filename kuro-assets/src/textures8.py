"""Concert textures: tex/led_kuro_a.jpg and tex/led_kuro_b.jpg (stage LED wall graphics, 3:1), tex/led_pillar.jpg (1:3).
run: python3 textures8.py"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tex')
FONT = None
for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf'):
    if os.path.exists(f): FONT = f

def font(sz): return ImageFont.truetype(FONT, sz) if FONT else ImageFont.load_default()

def led_grid(im, pitch=6):
    a = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    m = ((xx % pitch) < pitch - 1) & ((yy % pitch) < pitch - 1)
    a *= (0.55 + 0.45 * m[..., None])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def wall_a():
    W, H = 3072, 1024
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    r = 40 + 200 * np.clip(1 - y * 1.2, 0, 1) * (0.5 + 0.5 * np.sin(x * 9))
    g = 10 + 30 * y
    b = 120 + 120 * y
    im = Image.fromarray(np.stack([r + 0 * x, g + 0 * x, b + 0 * x], -1).clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for k in range(14):   # perspective floor lines
        xx = W / 2 + (k - 6.5) * 520
        d.line([(W / 2, H * .55), (xx, H)], fill=(255, 120, 220), width=5)
    for k in range(8):
        yy = H * .55 + (H * .45) * (k / 8) ** 1.6
        d.line([(0, yy), (W, yy)], fill=(255, 120, 220), width=4)
    d.ellipse([W / 2 - 330, H * .12, W / 2 + 330, H * .12 + 660], fill=(255, 190, 80))
    for k in range(7): d.rectangle([W / 2 - 340, H * .4 + k * 38, W / 2 + 340, H * .4 + k * 38 + 12 + k * 3], fill=(70, 20, 120))
    glow = im.filter(ImageFilter.GaussianBlur(18))
    im = Image.blend(im, glow, .35); d = ImageDraw.Draw(im)
    f = font(300); t = 'KURO'
    bb = d.textbbox((0, 0), t, font=f); tw = bb[2] - bb[0]
    for o, c in ((14, (255, 60, 200)), (7, (120, 230, 255)), (0, (255, 255, 255))):
        d.text((W / 2 - tw / 2 + o, H * .2 + o), t, font=f, fill=c)
    f2 = font(70); t2 = 'LIVE  WORLD  TOUR'
    bb = d.textbbox((0, 0), t2, font=f2); d.text((W / 2 - (bb[2] - bb[0]) / 2, H * .62), t2, font=f2, fill=(255, 240, 255))
    return led_grid(im)

def wall_b():
    W, H = 3072, 1024
    im = Image.new('RGB', (W, H), (6, 8, 24)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(5)
    for k in range(260):
        x, y = rng.uniform(0, W), rng.uniform(0, H); r = rng.uniform(2, 9)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(200, 230, 255))
    for k in range(40):
        a = k / 40 * 2 * math.pi
        d.line([(W / 2, H / 2), (W / 2 + math.cos(a) * 1800, H / 2 + math.sin(a) * 1800)], fill=(0, 160, 255) if k % 2 else (40, 255, 200), width=10)
    d.ellipse([W / 2 - 300, H / 2 - 300, W / 2 + 300, H / 2 + 300], fill=(6, 8, 24), outline=(40, 255, 220), width=24)
    im = Image.blend(im, im.filter(ImageFilter.GaussianBlur(14)), .45); d = ImageDraw.Draw(im)
    f = font(230); t = 'KURO'
    bb = d.textbbox((0, 0), t, font=f); d.text((W / 2 - (bb[2] - bb[0]) / 2, H / 2 - 150), t, font=f, fill=(255, 255, 255))
    return led_grid(im)

def pillar():
    W, H = 512, 1536
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    r = 255 * (0.5 + 0.5 * np.sin(y * 20)) + 0 * x
    g = 40 + 0 * x + 0 * y
    b = 255 * (0.5 + 0.5 * np.cos(y * 20)) + 0 * x
    im = Image.fromarray(np.stack([r, g, b], -1).clip(0, 255).astype(np.uint8))
    return led_grid(im, 8)

if __name__ == '__main__':
    wall_a().save(os.path.join(TEX, 'led_kuro_a.jpg'), quality=88)
    wall_b().save(os.path.join(TEX, 'led_kuro_b.jpg'), quality=88)
    pillar().save(os.path.join(TEX, 'led_pillar.jpg'), quality=88)
    print('ok')
