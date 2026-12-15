"""Textures for the atmosphere / motion pack (a_atmo.py): soft haze, light shaft, steam wisp, light leak (all RGBA png)."""
import os, math, random
import numpy as np
from PIL import Image, ImageFilter
TEX = os.path.join(os.path.dirname(__file__), '..', 'tex')

def fbm(W, H, seed, octaves=6, base=4):
    r = np.random.RandomState(seed); out = np.zeros((H, W), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        n = base * 2 ** o
        g = r.rand(n + 1, n + 1).astype(np.float32)
        im = Image.fromarray((g * 255).astype('uint8')).resize((W, H), Image.BICUBIC)
        out += np.asarray(im, np.float32) / 255 * amp; tot += amp; amp *= .55
    return out / tot

def save_rgba(name, rgb, a):
    a = np.clip(a, 0, 1)
    arr = np.clip(rgb, 0, 255).astype('uint8')
    im = np.dstack([arr, (a * 255).astype('uint8')])
    Image.fromarray(im, 'RGBA').save(os.path.join(TEX, name))

def haze_soft():
    W = H = 512
    y, x = np.mgrid[0:H, 0:W].astype(np.float32) / W
    edge = np.clip(np.sin(x * math.pi), 0, 1) ** 1.2 * np.clip(np.sin(y * math.pi), 0, 1) ** 1.5
    n = fbm(W, H, 3, 6, 3)
    a = np.clip((n - .3) * 1.8, 0, 1) * edge
    a = np.asarray(Image.fromarray((a * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    save_rgba('haze_soft.png', np.full((H, W, 3), 255, np.float32), a)

def shaft_soft():
    """vertical light shaft: bright at the top (v=1), fading to nothing at the bottom, soft sides, fine streaks"""
    W = H = 512
    y, x = np.mgrid[0:H, 0:W].astype(np.float32) / W
    v = 1 - y
    side = np.clip(np.sin(x * math.pi), 0, 1) ** 2.0
    r = random.Random(5); streak = np.ones(W, np.float32)
    for k in range(40):
        c = r.uniform(0, 1); w = r.uniform(.004, .03); s = r.uniform(-.35, .3)
        streak += s * np.exp(-((np.arange(W) / W - c) / w) ** 2)
    streak = np.clip(streak, .3, 1.6)[None, :]
    fall = np.clip(v, 0, 1) ** 1.6 * np.clip((v - .02) * 8, 0, 1) * np.clip((1 - v) * 12, 0, 1)
    a = side * fall * streak * .9
    save_rgba('shaft_soft.png', np.full((H, W, 3), 255, np.float32), a)

def wisp():
    """a curling steam / smoke wisp, thin at the bottom, wider and fainter at the top"""
    W, H = 256, 512
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - y / H; u = x / W - .5
    n = fbm(W, H, 8, 5, 3)
    centre = .12 * np.sin(v * 7.5 + 1.0) * v + .08 * (n - .5)
    width = .03 + .17 * v
    a = np.exp(-((u - centre) / width) ** 2) * np.clip(v * 6, 0, 1) * np.clip((1 - v) * 2.2, 0, 1) ** 1.3
    a *= np.clip(n * 1.6 - .2, 0, 1)
    a = np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
    save_rgba('wisp.png', np.full((H, W, 3), 255, np.float32), a)

def leak_warm():
    """film light leak: warm orange/red/yellow blobs from the left edge (for transitions)"""
    W, H = 1024, 576
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = x / W, y / H
    r = random.Random(7); R = np.zeros((H, W), np.float32); G = np.zeros_like(R); B = np.zeros_like(R); A = np.zeros_like(R)
    for k in range(9):
        cx, cy = r.uniform(-.1, .45), r.uniform(-.1, 1.1); s = r.uniform(.15, .45)
        col = r.choice(((1, .45, .1), (1, .2, .08), (1, .8, .3), (1, .6, .5)))
        g = np.exp(-(((u - cx) / (s * 1.4)) ** 2 + ((v - cy) / s) ** 2))
        R += col[0] * g; G += col[1] * g; B += col[2] * g; A += g
    A = np.clip(A, 0, 1) * np.clip(1.2 - u * 1.3, 0, 1)
    m = np.maximum(np.maximum(R, G), np.maximum(B, 1e-3))
    rgb = np.dstack([R / m, G / m, B / m]) * 255
    save_rgba('leak_warm.png', rgb, A)

if __name__ == '__main__':
    haze_soft(); shaft_soft(); wisp(); leak_warm(); print('ok')

# faint haze: the same soft shape at about a third of the opacity, for room haze and ground mist
# (glTF takes card opacity from the texture, so the faintness is baked in here)
_h = Image.open(os.path.join(TEX, 'haze_soft.png')).convert('RGBA')
_r, _g, _b, _a = _h.split()
_A = np.asarray(_a, dtype=np.float32)
_yy, _xx = np.mgrid[0:_A.shape[0], 0:_A.shape[1]]
_win = (np.sin(np.pi * (_xx + .5) / _A.shape[1]) * np.sin(np.pi * (_yy + .5) / _A.shape[0])) ** 1.6   # fades to 0 at every edge
_a = Image.fromarray(np.clip(_A * _win * .3, 0, 255).astype('uint8'), 'L')
Image.merge('RGBA', (_r, _g, _b, _a)).save(os.path.join(TEX, 'haze_faint.png'))
print('haze_faint.png')

# feather the light leak on every edge so a moving card never shows a hard border
_l = Image.open(os.path.join(TEX, 'leak_warm.png')).convert('RGBA')
_L = np.asarray(_l, dtype=np.float32).copy()
_yy, _xx = np.mgrid[0:_L.shape[0], 0:_L.shape[1]]
_L[..., 3] *= (np.sin(np.pi * (_xx + .5) / _L.shape[1]) ** .9) * (np.sin(np.pi * (_yy + .5) / _L.shape[0]) ** .6)
Image.fromarray(np.clip(_L, 0, 255).astype('uint8'), 'RGBA').save(os.path.join(TEX, 'leak_warm.png'))
print('leak_warm.png feathered')
