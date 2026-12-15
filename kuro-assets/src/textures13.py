"""weather & time-of-day textures: dawn, blue-hour, overcast and storm skies (row 0 = zenith, last row = horizon),
rain streak card (RGBA)"""
import os, numpy as np
from PIL import Image, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tex')
rng = np.random.default_rng(13)

def grad(stops, h=512, w=1024):
    ys = np.linspace(0, 1, h)[:, None]; out = np.zeros((h, w, 3))
    for c in range(3): out[:, :, c] = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops]) * np.ones((1, w))
    return out

def clouds(h, w, scale, seed, blur):
    r = np.random.default_rng(seed); acc = np.zeros((h, w))
    for o, amp in ((scale, 1.0), (scale * 2, .5), (scale * 4, .25)):
        n = r.random((max(2, h * o // w), o))
        im = Image.fromarray((n * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        acc += np.asarray(im, float) / 255 * amp
    acc = acc / 1.75
    im = Image.fromarray((np.clip(acc, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(im, float) / 255
    # tile seamlessly in azimuth: blend the right edge into the left
    k = w // 8; t = np.linspace(0, 1, k)[None, :]
    a[:, -k:] = a[:, -k:] * (1 - t) + a[:, :k] * t
    return a

def save(a, name): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, name + '.jpg'), quality=92)

H, W = 512, 1024
ys = np.linspace(0, 1, H)[:, None]
# dawn: cool lavender zenith, pale peach near the horizon
d = grad([(0, (70, 92, 150)), (.5, (150, 150, 190)), (.8, (235, 185, 170)), (.95, (255, 215, 175)), (1, (255, 228, 190))])
c = clouds(H, W, 6, 1, 6) * np.clip((ys - .35) * 2.2, 0, 1) * np.clip((1 - ys) * 6, 0, 1)
d = d * (1 - c[..., None] * .35) + np.array([255, 200, 190]) * c[..., None] * .35
save(d, 'sky_dawn')
# blue hour: deep indigo to luminous teal-blue, a little warmth on the horizon, first stars
b = grad([(0, (12, 20, 60)), (.55, (40, 70, 140)), (.88, (90, 130, 190)), (.97, (170, 160, 170)), (1, (210, 170, 150))])
for _ in range(260):
    y, x = rng.integers(0, 200), rng.integers(0, W); b[y, x] = rng.uniform(150, 230)
save(b, 'sky_bluehour')
# overcast: flat grey with soft cloud structure
o = grad([(0, (150, 156, 164)), (.7, (185, 190, 196)), (1, (210, 212, 214))])
c = clouds(H, W, 8, 2, 4)
o = o * (.85 + .3 * c[..., None])
save(o, 'sky_overcast')
# storm: dark slate clouds, lighter band on the horizon
s = grad([(0, (38, 42, 48)), (.6, (62, 68, 74)), (.92, (110, 116, 118)), (1, (140, 142, 138))])
c = clouds(H, W, 7, 3, 3)
s = s * (.6 + .7 * c[..., None])
save(s, 'sky_storm')
# rain streak: thin bright line with soft falloff, transparent around it
h, w = 256, 16
xx = np.linspace(-1, 1, w)[None, :]; yy = np.linspace(0, 1, h)[:, None]
a = np.exp(-(xx / .28) ** 2) * np.sin(np.pi * yy) ** .7 * 255
rgb = np.full((h, w, 3), 235.)
Image.fromarray(np.dstack([rgb, a]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'rain_streak.png'))
print('ok')
