"""wear & tear decal textures (RGBA, transparent where clean): grime streaks, water stain, scratches, floor scuffs, crack,
rust drip, edge grime, oil stain, peeling paint, fingerprint smudge"""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tex')
rng = np.random.default_rng(14)

def noise(h, w, cells, blur, seed):
    r = np.random.default_rng(seed)
    im = Image.fromarray((r.random((cells, max(2, cells * w // h))) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(blur)), float) / 255

def edge_fade(h, w, k=.12):
    yy, xx = np.mgrid[0:h, 0:w]; fx = np.minimum(xx, w - 1 - xx) / (w * k); fy = np.minimum(yy, h - 1 - yy) / (h * k)
    return np.clip(np.minimum(fx, fy), 0, 1)

def save(name, rgb, a):
    rgb = np.broadcast_to(np.asarray(rgb, float), a.shape + (3,)) if np.ndim(rgb) == 1 else rgb
    Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(a * 255, 0, 255)]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, name + '.png'))

# grime streaks: dark vertical runs from the top edge (under a window sill or roof line)
h, w = 512, 512
a = np.zeros((h, w))
for k in range(26):
    x = rng.uniform(.05, .95) * w; L = rng.uniform(.3, 1.0) * h; wd = rng.uniform(3, 14)
    xx = np.arange(w)[None, :]; yy = np.arange(h)[:, None]
    a += np.exp(-((xx - x - np.sin(yy / 40 + k) * 3) / wd) ** 2) * np.clip(1 - yy / L, 0, 1) ** 1.3 * rng.uniform(.25, .6)
a = np.clip(a * (.6 + .6 * noise(h, w, 24, 2, 1)), 0, .85) * edge_fade(h, w, .05)
save('decal_grime_streaks', [52, 44, 36], a)
# water stain: blotch with a darker tide-line ring
h = w = 512; yy, xx = np.mgrid[0:h, 0:w] / 511 - .5
r = np.sqrt(xx ** 2 + yy ** 2) + (noise(h, w, 8, 6, 2) - .5) * .18
a = np.clip((.42 - r) * 6, 0, 1) * .28 + np.exp(-((r - .4) / .012) ** 2) * .55
for s in range(3): a += np.exp(-((r - .25 + s * .06) / .008) ** 2) * .15
save('decal_water_stain', [98, 80, 52], np.clip(a, 0, .85) * edge_fade(h, w, .06))
# scratches: fine random lines on metal or wood
im = Image.new('L', (512, 512), 0); d = ImageDraw.Draw(im)
for k in range(140):
    x, y = rng.uniform(0, 512, 2); ang = rng.normal(.4, .5); L = rng.uniform(15, 140)
    d.line([(x, y), (x + math.cos(ang) * L, y + math.sin(ang) * L)], fill=int(rng.uniform(80, 220)), width=1)
a = np.asarray(im.filter(ImageFilter.GaussianBlur(.6)), float) / 255
save('decal_scratches', [205, 205, 200], a * .55 * edge_fade(512, 512, .08))
# floor scuffs: black heel marks and a worn traffic patch
im = Image.new('L', (512, 512), 0); d = ImageDraw.Draw(im)
for k in range(60):
    x, y = rng.normal(256, 90, 2); ang = rng.uniform(0, math.pi); L = rng.uniform(6, 40)
    d.line([(x, y), (x + math.cos(ang) * L, y + math.sin(ang) * L)], fill=int(rng.uniform(120, 255)), width=int(rng.integers(2, 5)))
a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.2)), float) / 255
yy, xx = np.mgrid[0:512, 0:512] / 511 - .5
a = np.clip(a * .8 + np.clip(.35 - np.sqrt(xx ** 2 + yy ** 2), 0, 1) * .5 * noise(512, 512, 20, 4, 3), 0, .9)
save('decal_floor_scuffs', [20, 20, 22], a * edge_fade(512, 512, .1))
# crack: branching dark line
im = Image.new('L', (512, 512), 0); d = ImageDraw.Draw(im)
def crack(x, y, ang, L, wd, depth):
    pts = [(x, y)]
    for i in range(int(L / 10)):
        ang += rng.normal(0, .2); x += math.cos(ang) * 10; y += math.sin(ang) * 10; pts.append((x, y))
        if depth < 3 and rng.random() < .1: crack(x, y, ang + rng.choice([-1, 1]) * rng.uniform(.5, 1.1), L * .45, max(1, wd - 1), depth + 1)
    d.line(pts, fill=255, width=wd)
crack(200, 30, 1.45, 520, 4, 0)
a = np.asarray(im.filter(ImageFilter.GaussianBlur(.7)), float) / 255
save('decal_crack', [24, 22, 20], np.clip(a, 0, .95) * edge_fade(512, 512, .04))
# rust drip: orange-brown run from a bolt or a top edge
h, w = 512, 256; yy, xx = np.mgrid[0:h, 0:w]
a = np.zeros((h, w))
for k in range(9):
    x = w / 2 + rng.normal(0, 25); L = rng.uniform(.4, 1) * h
    a += np.exp(-((xx - x) / rng.uniform(4, 12)) ** 2) * np.clip(1 - yy / L, 0, 1) * rng.uniform(.3, .7)
a += np.exp(-(((xx - w / 2) / 40) ** 2 + (yy / 30) ** 2)) * .8
rgb = np.dstack([np.full((h, w), 140.), np.full((h, w), 62.), np.full((h, w), 24.)]) * (.75 + .5 * noise(h, w, 30, 1, 4))[..., None]
save('decal_rust_drip', rgb, np.clip(a, 0, .9) * edge_fade(h, w, .05))
# edge grime: dirt collecting along the bottom of a wall (the bottom row is the floor line)
h, w = 256, 1024; yy = np.mgrid[0:h, 0:w][0] / (h - 1)
a = np.clip(yy, 0, 1) ** 2.2 * (.4 + .7 * noise(h, w, 12, 3, 5))
k = w // 10; t = np.linspace(0, 1, k)[None, :]; a[:, :k] *= t; a[:, -k:] *= t[:, ::-1]
save('decal_edge_grime', [44, 38, 32], np.clip(a, 0, .8))
# oil stain: dark irregular patch on concrete
h = w = 512; yy, xx = np.mgrid[0:h, 0:w] / 511 - .5
r = np.sqrt((xx * 1.3) ** 2 + yy ** 2) + (noise(h, w, 10, 8, 6) - .5) * .25
a = np.clip((.4 - r) * 5, 0, 1) * (.55 + .35 * noise(h, w, 40, 2, 7))
for i in range(5):
    cx, cy = rng.uniform(-.35, .35, 2); a += np.exp(-(((xx - cx) / .04) ** 2 + ((yy - cy) / .04) ** 2)) * .5
save('decal_oil_stain', [16, 15, 18], np.clip(a, 0, .9) * edge_fade(h, w, .05))
# peeling paint: pale flakes with dark edges where the paint lifts
n = noise(512, 512, 18, 3, 8)
patch = (n > .62).astype(float)
edge = np.asarray(Image.fromarray((patch * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(1)), float) / 255
rgb = np.dstack([np.full((512, 512), 170.), np.full((512, 512), 165.), np.full((512, 512), 150.)])
rgb = rgb * (1 - np.clip(edge * 3, 0, .7))[..., None]
save('decal_peeling_paint', rgb, np.clip(patch * .85 + edge * .8, 0, .95) * edge_fade(512, 512, .08))
# smudge: greasy fingerprints and wipe marks for glass, screens, doors
im = Image.new('L', (512, 512), 0); d = ImageDraw.Draw(im)
for k in range(14):
    cx, cy = rng.uniform(60, 450, 2)
    for ring in range(8):
        rr = 4 + ring * 3.2; d.ellipse([cx - rr * .8, cy - rr, cx + rr * .8, cy + rr], outline=int(140 - ring * 12), width=1)
for k in range(3):
    y0 = rng.uniform(100, 400); d.arc([40, y0 - 80, 470, y0 + 80], 200, 340, fill=30, width=14)
a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.4)), float) / 255
save('decal_smudge', [235, 235, 235], np.clip(a * .7, 0, .6) * edge_fade(512, 512, .08))
print('ok')
