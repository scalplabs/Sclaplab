"""Procedural textures made with numpy (no downloads, no AI). Writes PNG/JPG into kuro-assets/tex.
run: python3 textures.py
"""
import os, numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tex')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

def fbm(n, octaves=6, seed=0, base=4):
    """tileable fractal value noise in [0,1], n x n"""
    r = np.random.default_rng(seed)
    out = np.zeros((n, n)); amp = 1; tot = 0
    for o in range(octaves):
        f = base * 2 ** o
        g = r.random((f, f))
        # bicubic-ish tileable upsample via fft-free approach: repeat + smooth
        img = Image.fromarray((g * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC) if False else None
        x = np.linspace(0, f, n, endpoint=False)
        i0 = np.floor(x).astype(int); t = x - i0; i1 = (i0 + 1) % f
        t = t * t * (3 - 2 * t)
        a = g[i0][:, i0]; b = g[i0][:, i1]; c = g[i1][:, i0]; d = g[i1][:, i1]
        ty = t[:, None]; tx = t[None, :]
        out += amp * ((a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty)
        tot += amp; amp *= .5
    return out / tot

def save(name, arr, q=90):
    arr = np.clip(arr, 0, 1)
    im = Image.fromarray((arr * 255).astype(np.uint8))
    p = os.path.join(OUT, name)
    if name.endswith('.jpg'): im.convert('RGB').save(p, quality=q)
    else: im.save(p)

def normal_from_height(h, strength=4.0):
    gy, gx = np.gradient(h)
    nx = -gx * strength * h.shape[0] / 256; ny = gy * strength * h.shape[0] / 256; nz = np.ones_like(h)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / l * .5 + .5, ny / l * .5 + .5, nz / l * .5 + .5], -1)

def colorize(t, stops):
    """t in [0,1], stops = [(pos, '#rrggbb'), ...]"""
    pos = np.array([s[0] for s in stops]); cols = np.array([[int(s[1][i:i + 2], 16) / 255 for i in (1, 3, 5)] for s in stops])
    out = np.zeros(t.shape + (3,))
    for c in range(3): out[..., c] = np.interp(t, pos, cols[:, c])
    return out

N = 1024
yy, xx = np.mgrid[0:N, 0:N] / N

def wood(name, stops, ring=28, seed=1, warp=.012, stretch=16):
    """long grain along u (x). rings vary along v."""
    n1 = fbm(N, 6, seed, 4); n2 = fbm(N, 5, seed + 9, 8)
    # stretch noise along x by sampling rows with low x-frequency
    v = yy + warp * (n1 - .5) * 2
    g = (np.sin((v * ring + .7 * n2) * np.pi * 2) * .5 + .5) ** 3
    streak = fbm(N, 6, seed + 3, 64)
    streak = np.asarray(Image.fromarray((streak[:, :N // stretch] * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC)) / 255 if stretch > 1 else streak
    t = np.clip(.16 * g + .62 * streak + .22 * n1, 0, 1)
    col = colorize(t, stops)
    save(name + '_col.jpg', col)
    h = .2 * g + .8 * streak
    save(name + '_nrm.jpg', normal_from_height(h, 1.2))
    rough = .55 + .3 * (t - .5)
    save(name + '_rgh.jpg', np.stack([rough] * 3, -1))

def marble(name, base='#ecebe7', vein='#8f8f95', seed=2, vs=5):
    n = fbm(N, 8, seed, 2); n3 = fbm(N, 8, seed + 7, 4)
    s1 = np.sin((xx * 1.0 + yy * .6) * np.pi * 2 * 2 + (n - .5) * vs * 3)
    s2 = np.sin((xx * .4 - yy * 1.0) * np.pi * 2 * 3 + (n3 - .5) * vs * 4)
    v = .75 * (1 - np.abs(s1)) ** 10 + .45 * (1 - np.abs(s2)) ** 16
    n2 = fbm(N, 6, seed + 5, 6)
    cloud = (n2 - .5) * .35 + (n3 - .5) * .25
    col = colorize(np.clip(v + cloud * .5 + .1, 0, 1), [(0, base), (.35, base), (1, vein)])
    save(name + '_col.jpg', col)
    save(name + '_rgh.jpg', np.stack([.16 + .12 * v] * 3, -1))

def noise_rough(name, lo=.3, hi=.7, seed=3, base=8):
    n = fbm(N, 7, seed, base)
    save(name + '.jpg', np.stack([lo + (hi - lo) * n] * 3, -1))

def brushed(name, seed=4):
    r = np.random.default_rng(seed).random((N, 1))
    lines = np.repeat(r, N, 1)
    from PIL import ImageFilter
    im = Image.fromarray((lines * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6))
    l = np.asarray(im) / 255
    n = fbm(N, 5, seed, 4)
    save(name + '_rgh.jpg', np.stack([.25 + .2 * l + .1 * n] * 3, -1))

def fabric(name, col='#5a5f6a', seed=5, weave=180):
    wx = np.sin(xx * weave * np.pi * 2) * .5 + .5; wy = np.sin(yy * weave * np.pi * 2) * .5 + .5
    checker = ((np.floor(xx * weave) + np.floor(yy * weave)) % 2)
    h = np.where(checker > 0, wx, wy)
    n = fbm(N, 6, seed, 8)
    c = np.array([int(col[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    out = c[None, None, :] * (.78 + .22 * h[..., None]) * (.9 + .2 * n[..., None])
    save(name + '_col.jpg', out)
    save(name + '_nrm.jpg', normal_from_height(h * .5 + n * .5, 1.5))

def leather(name, col='#5b3424', seed=6):
    n = fbm(N, 7, seed, 24)
    cells = fbm(N, 3, seed + 1, 64)
    h = np.abs(cells - .5) * 2
    h = 1 - np.clip(h * 3, 0, 1)
    c = np.array([int(col[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    out = c[None, None, :] * (.85 + .3 * n[..., None]) * (1 - .15 * h[..., None])
    save(name + '_col.jpg', out)
    save(name + '_nrm.jpg', normal_from_height(h * .6 + n * .4, 2.5))
    save(name + '_rgh.jpg', np.stack([.45 + .2 * n] * 3, -1))

def paper(name, col='#efe6cf', seed=7):
    n = fbm(N, 7, seed, 8); f = fbm(N, 5, seed + 2, 64)
    c = np.array([int(col[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    edge = np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy))
    age = np.clip(1 - edge * 8, 0, 1) ** 2 * .25
    out = c[None, None, :] * (.93 + .1 * n[..., None] + .04 * f[..., None]) - age[..., None] * np.array([.05, .12, .25])
    save(name + '_col.jpg', out)

def concrete(name, seed=8):
    n = fbm(N, 8, seed, 4); f = fbm(N, 6, seed + 1, 32)
    pits = (np.random.default_rng(seed).random((N, N)) > .997).astype(float)
    v = .55 + .2 * (n - .5) + .1 * (f - .5) - .3 * pits
    save(name + '_col.jpg', np.stack([v * 1.0, v * .99, v * .96], -1))
    save(name + '_nrm.jpg', normal_from_height(n * .3 + f * .5 - pits, 1.5))

def rust_paint(name, col='#2e4a3a', seed=9):
    n = fbm(N, 7, seed, 6); f = fbm(N, 6, seed + 1, 24)
    c = np.array([int(col[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    wear = np.clip((n - .7) * 5, 0, 1) * .8
    rust = np.array([.35, .18, .09])
    out = c[None, None] * (.9 + .15 * f[..., None]) * (1 - wear[..., None]) + rust[None, None] * wear[..., None] * (.8 + .4 * f[..., None])
    save(name + '_col.jpg', out)
    save(name + '_rgh.jpg', np.stack([.45 + .4 * wear] * 3, -1))

if __name__ == '__main__':
    wood('wood_walnut', [(0, '#3b2416'), (.45, '#5a3a24'), (.8, '#7a5233'), (1, '#8e6440')], ring=34, seed=1)
    wood('wood_oak', [(0, '#7a5a38'), (.5, '#a47c52'), (1, '#c89c6a')], ring=40, seed=11)
    wood('wood_pine', [(0, '#a0703e'), (.5, '#c9975c'), (1, '#e0b47a')], ring=26, seed=21)
    wood('wood_dark', [(0, '#1e120b'), (.6, '#2f1d12'), (1, '#46301f')], ring=26, seed=31)
    marble('marble_white')
    marble('marble_green', '#2d4a40', '#d8e0d8', seed=12, vs=7)
    noise_rough('rough_soft', .35, .65, 3)
    noise_rough('rough_metal', .18, .42, 13, 16)
    brushed('brushed')
    fabric('fabric_red', '#7a1f24')
    fabric('fabric_gray', '#4b4f58', seed=15)
    fabric('fabric_green', '#1f4a36', seed=16)
    leather('leather_brown')
    leather('leather_black', '#1c1a1a', seed=17)
    paper('paper_old')
    concrete('concrete')
    rust_paint('paint_green')
    rust_paint('paint_black', '#1d1e20', seed=19)
    print('ok', sorted(os.listdir(OUT)))

def globe(name='globe'):
    W, H = 2048, 1024
    n = fbm(W, 7, 41, 4)[:H, :]
    n2 = fbm(W, 6, 42, 16)[:H, :]
    lat = np.linspace(90, -90, H)[:, None] * np.ones((1, W)); lon = np.linspace(-180, 180, W)[None, :] * np.ones((H, 1))
    land = (n + .15 * n2) <= .56
    from PIL import ImageFilter
    lm = np.asarray(Image.fromarray((land * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))) / 255
    coast = np.clip(1 - np.abs(lm - .5) * 6, 0, 1)
    sea = colorize(n2, [(0, '#3f6f74'), (1, '#6a9a96')])
    gr = colorize(n2, [(0, '#d9c48f'), (.5, '#e6d6a8'), (1, '#c8a86c')])
    out = sea * (1 - lm[..., None]) + gr * lm[..., None]
    out = out * (1 - .55 * coast[..., None])
    grid = ((np.abs((lat % 15)) < .18) | (np.abs((lon % 15)) < .18)).astype(float)
    out = out * (1 - .35 * grid[..., None])
    ice = np.clip((np.abs(lat) - 72) / 6, 0, 1)
    out = out * (1 - ice[..., None]) + ice[..., None] * np.array([.93, .92, .88])
    age = fbm(W, 5, 43, 8)[:H, :]
    out *= (.88 + .14 * age)[..., None]
    out *= np.array([1.0, .97, .88])
    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, name + '_col.jpg'), quality=90)

if __name__ == '__main__':
    leather('leather_gray', '#a8a8a8', seed=23)
    globe()

def page_text(name='page_text'):
    """paper with grey 'text' lines (no real words) for book pages; u across page, v down the page"""
    W, H = 1024, 1365
    r = np.random.default_rng(31)
    base = np.asarray(Image.open(os.path.join(OUT, 'paper_old_col.jpg')).resize((W, H))).astype(float) / 255
    out = base.copy()
    y = 150; mx = 110
    while y < H - 130:
        if r.random() < .07: y += 34; continue
        x = mx; end = W - mx - (r.integers(80, 420) if r.random() < .12 else 0)
        while x < end:
            w = int(r.integers(18, 90))
            if x + w > end: break
            out[y:y + 14, x:x + w] *= .42
            x += w + 12
        y += 30
    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, name + '_col.jpg'), quality=88)

if __name__ == '__main__':
    page_text()
