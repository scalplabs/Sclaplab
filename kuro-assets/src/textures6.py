"""Batch 21 textures: alpha leaf / blossom cards for seasonal trees.
run: python3 textures6.py   -> tex/blossom.png, ginkgo.png, maple.png, leaf_green.png, petal.png, pine_needle.png
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tex')
N = 512
rng = np.random.default_rng(7)

def hx(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
def jitter(c, a=18):
    return tuple(int(max(0, min(255, v + rng.integers(-a, a + 1)))) for v in c)

def save(img, name):
    img = img.filter(ImageFilter.SMOOTH)
    img.save(os.path.join(TEX, name))

def flower(d, cx, cy, r, petal, center):
    rot = rng.random() * math.pi
    for k in range(5):
        a = rot + k * 2 * math.pi / 5
        px, py = cx + math.cos(a) * r * .55, cy + math.sin(a) * r * .55
        pr = r * .52
        d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=jitter(petal, 10) + (255,))
        # notch at the petal tip
        tx, ty = cx + math.cos(a) * r * 1.02, cy + math.sin(a) * r * 1.02
        d.ellipse([tx - r * .1, ty - r * .1, tx + r * .1, ty + r * .1], fill=(255, 226, 234, 0))
    d.ellipse([cx - r * .22, cy - r * .22, cx + r * .22, cy + r * .22], fill=center + (255,))
    for k in range(7):
        a = rng.random() * 2 * math.pi
        sx, sy = cx + math.cos(a) * r * .3, cy + math.sin(a) * r * .3
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=hx('#c0405a') + (255,))

def blossom():
    """a twig with a cluster of cherry blossoms"""
    im = Image.new('RGBA', (N, N), (255, 226, 234, 0)); d = ImageDraw.Draw(im)
    d.line([(40, 470), (250, 280), (470, 120)], fill=hx('#4a3428') + (255,), width=9)
    d.line([(250, 280), (300, 420)], fill=hx('#4a3428') + (255,), width=6)
    for _ in range(26):
        t = rng.random()
        if rng.random() < .7: cx, cy = 40 + 430 * t + rng.normal(0, 45), 470 - 350 * t + rng.normal(0, 45)
        else: cx, cy = 250 + 50 * t + rng.normal(0, 30), 280 + 140 * t + rng.normal(0, 30)
        r = rng.uniform(26, 44)
        base = hx('#ffd6e2') if rng.random() < .6 else hx('#ffeef3')
        flower(d, cx, cy, r, base, hx('#f3a6bd'))
    for _ in range(8):
        cx, cy = rng.uniform(60, 460), rng.uniform(80, 460)
        d.ellipse([cx - 9, cy - 13, cx + 9, cy + 13], fill=hx('#f07a9b') + (255,))
    save(im, 'blossom.png')

def petal():
    im = Image.new('RGBA', (128, 128), (255, 211, 223, 0)); d = ImageDraw.Draw(im)
    d.ellipse([24, 10, 104, 120], fill=hx('#ffd3df') + (255,))
    d.ellipse([54, 2, 74, 22], fill=(255, 211, 223, 0))
    d.ellipse([50, 80, 78, 118], fill=hx('#f6a9bf') + (255,))
    im.filter(ImageFilter.GaussianBlur(1)).save(os.path.join(TEX, 'petal.png'))

def leaf_cluster(name, shape, cols, count=14, size=(70, 110)):
    im = Image.new('RGBA', (N, N), hx(cols[0]) + (0,)); d = ImageDraw.Draw(im)
    stem = hx('#5a4a2c')
    for _ in range(count):
        cx, cy = rng.uniform(90, 420), rng.uniform(90, 420)
        a = rng.uniform(0, 2 * math.pi); s = rng.uniform(*size)
        col = jitter(hx(cols[rng.integers(len(cols))]), 14)
        pts = [(cx + (x * math.cos(a) - y * math.sin(a)) * s, cy + (x * math.sin(a) + y * math.cos(a)) * s) for x, y in shape]
        d.polygon(pts, fill=col + (255,))
        # stem + midrib
        bx, by = cx - math.sin(a) * -s * .0, cy
        ex, ey = cx + (0 * math.cos(a) - (-.55) * math.sin(a)) * s, cy + (0 * math.sin(a) + (-.55) * math.cos(a)) * s
        d.line([(ex, ey), (cx + (0 - .9 * -math.sin(a)) * 0 + math.sin(a) * s * .9, cy - math.cos(a) * s * .9)], fill=stem + (255,), width=3)
        d.line([(ex, ey), (cx - math.sin(a) * s * .35, cy + math.cos(a) * s * .35)], fill=tuple(int(v * .8) for v in col) + (255,), width=2)
    save(im, name)

def fan_shape(n=24):
    """ginkgo: a fan, notched in the middle; local y points away from the stem"""
    pts = [(0, -.55)]
    for i in range(n + 1):
        a = math.radians(-60 + 120 * i / n)
        r = .55 if abs(i - n / 2) > 1 else .42
        pts.append((math.sin(a) * r * 1.1, -.55 + math.cos(a) * r * 1.6))
    return pts

def maple_shape():
    pts = []
    lobes = [(-90, .3), (-60, .55), (-35, .45), (0, .7), (35, .45), (60, .55), (90, .3)]
    for k in range(len(lobes) - 1):
        a0, r0 = lobes[k]; a1, r1 = lobes[k + 1]
        pts.append((math.sin(math.radians(a0)) * r0, math.cos(math.radians(a0)) * r0 - .1))
        am = (a0 + a1) / 2
        pts.append((math.sin(math.radians(am)) * .2, math.cos(math.radians(am)) * .2 - .1))
    pts.append((math.sin(math.radians(90)) * .3, -.1))
    pts.append((0, -.25))
    return pts

def ellipse_leaf(n=20):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        pts.append((math.sin(t) * .22, math.cos(t) * .5 * (1 + .15 * math.cos(t))))
    return pts

def pine_needles():
    im = Image.new('RGBA', (N, N), hx('#2f5a34') + (0,)); d = ImageDraw.Draw(im)
    for _ in range(9):
        x0, y0 = rng.uniform(60, 450), rng.uniform(60, 450); a = rng.uniform(0, 2 * math.pi)
        for k in range(60):
            t = k / 60
            bx, by = x0 + math.cos(a) * t * 120, y0 + math.sin(a) * t * 120
            for s in (-1, 1):
                b = a + s * 1.0
                d.line([(bx, by), (bx + math.cos(b) * 40, by + math.sin(b) * 40)], fill=jitter(hx('#2f5a34'), 12) + (255,), width=2)
    save(im, 'pine_needle.png')

if __name__ == '__main__':
    blossom(); petal()
    leaf_cluster('ginkgo.png', fan_shape(), ['#f2c230', '#f5d04a', '#e8b322', '#f8de6a'], 16, (80, 120))
    leaf_cluster('maple.png', maple_shape(), ['#d9381e', '#c82a1a', '#e8562a', '#b3221a', '#f08a2a'], 14, (90, 130))
    leaf_cluster('leaf_green.png', ellipse_leaf(), ['#4f8a3a', '#3d7232', '#5d9a42', '#467e36'], 22, (70, 100))
    pine_needles()
    print('ok')
