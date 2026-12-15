"""Textures for the orbital station set: planet_col.jpg (fictional ocean planet, clouds baked in), planet_night.jpg
(city lights for the dark side), solar_cells.jpg, scifi_screen_a/b.jpg (console graphics), hull_panel.jpg."""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
TEX = os.path.join(os.path.dirname(__file__), '..', 'tex')
rng = np.random.default_rng(11)

def fbm(w, h, octaves=7, base=4, seed=0, wrap=True):
    r = np.random.default_rng(seed); out = np.zeros((h, w)); amp = 1.0; tot = 0
    for o in range(octaves):
        gw, gh = base * 2 ** o, max(2, base * 2 ** o // 2)
        g = r.random((gh + 1, gw + 1))
        if wrap: g[:, -1] = g[:, 0]
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += amp * np.asarray(im, float) / 255; tot += amp; amp *= .5
    return out / tot

def font(sz):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def planet():
    W, H = 2048, 1024
    n = fbm(W, H, 8, 3, 1)
    lat = np.abs(np.linspace(-1, 1, H))[:, None] * np.ones((1, W))
    land = n > .53
    col = np.zeros((H, W, 3))
    ocean_deep, ocean_sh = np.array([12, 38, 84]), np.array([30, 96, 140])
    t = np.clip((n - .38) / .15, 0, 1)[..., None]
    col[:] = ocean_deep * (1 - t) + ocean_sh * t
    m = fbm(W, H, 6, 6, 2)
    green, desert, rock = np.array([58, 98, 46]), np.array([186, 156, 104]), np.array([118, 104, 92])
    dry = np.clip((m - .45) / .2, 0, 1)[..., None]; high = np.clip((n - .62) / .1, 0, 1)[..., None]
    lc = green * (1 - dry) + desert * dry; lc = lc * (1 - high) + rock * high
    col = np.where(land[..., None], lc, col)
    ice = np.clip((lat - .82) / .06, 0, 1)[..., None]
    col = col * (1 - ice) + np.array([236, 242, 248]) * ice
    c = fbm(W, H, 8, 5, 3); c2 = fbm(W, H, 5, 12, 4)
    cl = np.clip((c * .7 + c2 * .3 - .5) / .18, 0, 1)[..., None] * .92
    col = col * (1 - cl) + np.array([246, 248, 252]) * cl
    Image.fromarray(col.clip(0, 255).astype(np.uint8)).save(os.path.join(TEX, 'planet_col.jpg'), quality=90)
    city = (land & (fbm(W, H, 7, 20, 5) > .56) & (lat < .7)).astype(float)
    city *= (1 - cl[..., 0]) * rng.random((H, W)) ** 3
    li = Image.fromarray((city * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    a = np.asarray(li, float)[..., None] / 255 * 3
    Image.fromarray((np.array([255, 190, 110]) * a).clip(0, 255).astype(np.uint8)).save(os.path.join(TEX, 'planet_night.jpg'), quality=90)

def solar():
    W = H = 512; im = Image.new('RGB', (W, H), (18, 26, 58)); d = ImageDraw.Draw(im)
    for i in range(8):
        for j in range(8):
            x, y = i * 64, j * 64
            d.rectangle((x + 2, y + 2, x + 61, y + 61), fill=(26 + (i * 7 + j * 3) % 9, 40 + (i + j) % 7, 96 + (i * 5 + j) % 13))
            for k in (16, 32, 48): d.line((x + k, y + 2, x + k, y + 61), fill=(60, 72, 120), width=1)
    im.save(os.path.join(TEX, 'solar_cells.jpg'), quality=90)

def screen(name, kind):
    W, H = 1024, 576; im = Image.new('RGB', (W, H), (4, 14, 22)); d = ImageDraw.Draw(im); C = (80, 220, 255); A = (255, 170, 60)
    for x in range(0, W, 32): d.line((x, 0, x, H), fill=(8, 28, 40))
    for y in range(0, H, 32): d.line((0, y, W, y), fill=(8, 28, 40))
    d.rectangle((6, 6, W - 7, H - 7), outline=C, width=3)
    d.text((24, 18), 'KURO ORBITAL', font=font(38), fill=C)
    if kind == 'a':
        cx, cy = 300, 330
        for r in (60, 120, 180): d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=C, width=2)
        d.line((cx - 200, cy, cx + 200, cy), fill=C); d.line((cx, cy - 200, cx, cy + 200), fill=C)
        d.pieslice((cx - 180, cy - 180, cx + 180, cy + 180), -60, -20, fill=(20, 90, 110))
        for k in range(9):
            a = k * 1.3; r = 40 + k * 15; d.ellipse((cx + r * math.cos(a) - 5, cy + r * math.sin(a) - 5, cx + r * math.cos(a) + 5, cy + r * math.sin(a) + 5), fill=A)
        for k, s in enumerate(('ORBIT 412 KM', 'VEL 7.66 KM/S', 'O2 98.4 %', 'HULL OK', 'DOCK A READY')):
            d.text((560, 120 + k * 64), s, font=font(34), fill=C if k != 4 else A)
    else:
        pts = [(40 + i * 18, 400 - 120 * math.sin(i * .35) * math.exp(-i * .01) - i * 2) for i in range(52)]
        d.line(pts, fill=C, width=4)
        for k in range(12): d.rectangle((40 + k * 76, 520 - (k * 37 % 160) - 40, 90 + k * 76, 520), fill=(30, 120, 150) if k % 3 else A)
        d.text((620, 110), 'LIFE SUPPORT', font=font(32), fill=C)
        for k, s in enumerate(('CO2 SCRUB  OK', 'H2O LOOP  OK', 'HYDRO BAY 24C', 'CRYO 6/6')):
            d.text((620, 170 + k * 48), s, font=font(28), fill=C)
    im.save(os.path.join(TEX, name), quality=92)

def hull():
    W = H = 1024; im = Image.new('RGB', (W, H), (226, 228, 230)); d = ImageDraw.Draw(im); r = random.Random(4)
    for i in range(4):
        for j in range(4):
            x, y = i * 256, j * 256; g = 222 + r.randint(-8, 6)
            d.rectangle((x + 3, y + 3, x + 252, y + 252), fill=(g, g + 2, g + 4))
            for (px, py) in ((x + 12, y + 12), (x + 244, y + 12), (x + 12, y + 244), (x + 244, y + 244)): d.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(160, 164, 170))
            if r.random() < .35: d.rectangle((x + 60, y + 90, x + 196, y + 166), outline=(170, 174, 180), width=3)
    d.line((0, 0, W, 0), fill=(150, 154, 160), width=6); d.line((0, 0, 0, H), fill=(150, 154, 160), width=6)
    im.save(os.path.join(TEX, 'hull_panel.jpg'), quality=90)

if __name__ == '__main__':
    planet(); solar(); screen('scifi_screen_a.jpg', 'a'); screen('scifi_screen_b.jpg', 'b'); hull(); print('ok')
