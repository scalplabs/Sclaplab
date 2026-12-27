"""Tileable PBR texture sets made from noise (no photos): albedo, roughness and normal maps.
Every map tiles seamlessly because the noise is built in the frequency domain on a torus.
make(prefix, kind, size) writes tex/<prefix>_<kind>_{col,rgh,nrm}.jpg and returns the three file names.
Kinds: epoxy_floor, plaster, ceiling_tile, plywood, butcher_block, steel_brushed, powder_coat, rubber_tread,
rubber_smooth, leather, cardboard, chrome_worn, paint_metal, glass_dirt, fabric_twill, fabric_canvas, brick_paint."""
import os, numpy as np
from PIL import Image

TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tex')

def _field(n, freq, rng, aniso=(1.0, 1.0)):
    """band-limited periodic noise around a spatial frequency (cycles per tile), unit variance"""
    fy = np.fft.fftfreq(n)[:, None] * n * aniso[1]; fx = np.fft.fftfreq(n)[None, :] * n * aniso[0]
    f = np.sqrt(fx ** 2 + fy ** 2)
    amp = np.exp(-((f - freq) / (freq * .6 + 1e-6)) ** 2)
    ph = np.exp(2j * np.pi * rng.random((n, n)))
    a = np.real(np.fft.ifft2(amp * ph * (rng.standard_normal((n, n)) + 1)))
    return (a - a.mean()) / (a.std() + 1e-9)

def fbm(n, rng, base=4, octaves=6, gain=.55, aniso=(1.0, 1.0)):
    out = np.zeros((n, n)); a = 1.0; tot = 0
    for o in range(octaves):
        out += a * _field(n, base * 2 ** o, rng, aniso); tot += a; a *= gain
    out /= tot
    return (out - out.min()) / (out.max() - out.min() + 1e-9)

def blur(a, r):
    if r <= 0: return a
    n = a.shape[0]; fy = np.fft.fftfreq(n)[:, None]; fx = np.fft.fftfreq(n)[None, :]
    g = np.exp(-(fx ** 2 + fy ** 2) * (np.pi * r) ** 2 * 2)
    return np.real(np.fft.ifft2(np.fft.fft2(a) * g))

def normal_from(h, strength=4.0):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    nz = np.ones_like(h)
    l = np.sqrt(dx * dx + dy * dy + nz * nz)
    return np.stack([-dx / l, dy / l, nz / l], -1) * .5 + .5

def scratches(n, rng, count=200, length=(.02, .15), width=1, angle=None):
    img = Image.new('L', (n, n), 0)
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    for k in range(count):
        x, y = rng.random() * n, rng.random() * n
        a = rng.random() * np.pi if angle is None else angle + rng.normal(0, .15)
        L = (length[0] + rng.random() * (length[1] - length[0])) * n
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                d.line([(x + ox, y + oy), (x + ox + L * np.cos(a), y + oy + L * np.sin(a))], fill=int(120 + rng.random() * 135), width=width)
    return np.asarray(img, float) / 255.0

def spots(n, rng, count=60, r=(.005, .04), soft=True):
    yy, xx = np.mgrid[0:n, 0:n] / n
    out = np.zeros((n, n))
    for k in range(count):
        cx, cy = rng.random(), rng.random(); rr = r[0] + rng.random() * (r[1] - r[0])
        dx = np.minimum(abs(xx - cx), 1 - abs(xx - cx)); dy = np.minimum(abs(yy - cy), 1 - abs(yy - cy))
        dd = np.sqrt(dx * dx + dy * dy) / rr
        out = np.maximum(out, np.clip(1 - dd, 0, 1) ** (1.5 if soft else .2) * (.5 + .5 * rng.random()))
    return out

def _save(prefix, kind, col, rgh, nrm):
    names = []
    for suf, arr, mode in (('col', col, 'RGB'), ('rgh', rgh, 'L'), ('nrm', nrm, 'RGB')):
        a = np.clip(arr, 0, 1)
        if mode == 'L': a = np.stack([a] * 3, -1)
        fn = f'{prefix}_{kind}_{suf}.jpg'
        Image.fromarray((a * 255).astype(np.uint8)).save(os.path.join(TEX, fn), quality=92)
        names.append(fn)
    return names

def tint(base, var, field, amt=.15):
    b = np.array(base, float) / 255.0; v = np.array(var, float) / 255.0
    return b[None, None, :] * (1 - field[..., None]) + v[None, None, :] * field[..., None]

def make(prefix, kind, n=1024, seed=1, color=None):
    rng = np.random.default_rng(seed)
    if kind == 'epoxy_floor':   # grey painted concrete, worn paths, tyre marks, oil spots, hairline cracks
        h = fbm(n, rng, 3, 7)
        wear = np.clip((fbm(n, rng, 2, 4) - .45) * 3, 0, 1)
        oil = blur(spots(n, rng, 8, (.01, .04)), 3) * .6; tyre = blur(scratches(n, rng, 10, (.15, .4), 5), 3) * .35
        crack = blur(scratches(n, rng, 4, (.03, .1), 1), .5) * .6
        agg = blur((rng.random((n, n)) > .985).astype(float), .7) * .6
        base = color or (128, 132, 136)
        col = tint(base, (96, 98, 100), h * .6) * (1 - .12 * wear[..., None]) + .10 * wear[..., None] * np.array([.72, .68, .6])
        col *= (1 - .5 * oil[..., None]) * (1 - .25 * tyre[..., None]) * (1 - .4 * crack[..., None]) * (1 - .12 * agg[..., None])
        rgh = .35 + .35 * wear + .2 * h - .25 * oil + .15 * tyre
        nrm = normal_from(blur(h, 1) * .6 - crack * 1.5, 2.0)
    elif kind == 'plaster':   # roller-painted wall: soft orange-peel, faint scuffs low down, slight tone drift
        h = fbm(n, rng, 24, 5, .5); drift = fbm(n, rng, 1, 3)
        scuff = scratches(n, rng, 60, (.01, .05), 2) * (np.mgrid[0:n, 0:n][0] / n > .8)[..., None][..., 0]
        base = color or (226, 222, 212)
        col = tint(base, (206, 200, 188), drift * .7) * (1 - .05 * h[..., None]) * (1 - .3 * scuff[..., None])
        rgh = .78 + .1 * h; nrm = normal_from(blur(h, .6), 1.2)
    elif kind == 'ceiling_tile':   # mineral fibre tile with pinholes
        h = fbm(n, rng, 30, 4, .6)
        pins = (rng.random((n, n)) > .992).astype(float); pins = blur(pins, 1.2); pins /= pins.max()
        base = color or (232, 230, 224)
        col = tint(base, (214, 210, 200), h * .5) * (1 - .35 * pins[..., None])
        rgh = .92 + 0 * h; nrm = normal_from(h * .4 - pins * 2, 2.0)
    elif kind == 'plywood':   # birch plywood: long grain along x, a few knots, edge stain
        y = np.mgrid[0:n, 0:n][0] / n
        warp = fbm(n, rng, 2, 5) * 3.0 + fbm(n, rng, 8, 3, aniso=(.15, 1.0)) * .6
        grain = (.5 + .5 * np.sin((y * 23 + warp) * 2 * np.pi)) ** 3 * .8 + fbm(n, rng, 30, 3, aniso=(.04, 1.0)) * .4
        fine = fbm(n, rng, 60, 3, .5, aniso=(.08, 1.0))
        kn = spots(n, rng, 4, (.01, .025))
        base = color or (206, 172, 124)
        col = tint(base, (170, 130, 84), grain * .45 + fine * .3) * (1 - .35 * kn[..., None])
        rgh = .62 + .12 * fine; nrm = normal_from(fine * .4 + grain * .2, 1.5)
    elif kind == 'butcher_block':   # glued beech strips with stains and knife marks
        x = np.mgrid[0:n, 0:n][1] / n
        strip = np.floor(x * 10) / 10
        tone = np.vectorize(lambda s: (hash(round(s, 2)) % 100) / 100.0)(strip)
        fine = fbm(n, rng, 70, 3, .5, aniso=(1.0, .06))
        seam = (np.abs((x * 10) % 1 - .5) > .49).astype(float)
        stain = blur(spots(n, rng, 7, (.02, .06)), 3) * .45; knife = scratches(n, rng, 200, (.005, .03), 1)
        base = color or (196, 150, 98)
        col = tint(base, (160, 110, 64), tone * .5 + fine * .35) * (1 - .45 * stain[..., None]) * (1 - .4 * seam[..., None]) * (1 - .15 * knife[..., None])
        rgh = .55 + .15 * fine + .2 * stain; nrm = normal_from(fine * .3 - seam * .5 - knife * .2, 2.0)
    elif kind == 'steel_brushed':
        br = fbm(n, rng, 200, 3, .5, aniso=(.01, 1.0)); sc = scratches(n, rng, 120, (.01, .08), 1); fp = blur(spots(n, rng, 25, (.01, .04)), 1)
        base = color or (180, 182, 186)
        col = tint(base, (150, 152, 156), br * .5) * (1 - .1 * fp[..., None])
        rgh = .32 + .18 * br + .25 * sc + .2 * fp; nrm = normal_from(br * .3 - sc * .3, 1.0)
    elif kind == 'powder_coat':   # satin powder-coated steel: fine orange peel, edge chips, dust
        h = fbm(n, rng, 60, 3, .5); chip = (spots(n, rng, 6, (.002, .006), False) > .3).astype(float) * .7; dust = fbm(n, rng, 3, 4)
        base = color or (40, 90, 170)
        col = tint(base, tuple(min(255, int(c * 1.15)) for c in base), h * .3) * (1 - chip[..., None]) + chip[..., None] * np.array([.6, .6, .62])
        col = col * (1 - .08 * dust[..., None]) + .06 * dust[..., None]
        rgh = .42 + .1 * h + .2 * dust - .2 * chip; nrm = normal_from(h * .3 - chip * .8, 1.0)
    elif kind == 'rubber_tread':   # tyre tread: a file tread of small diamonds across the width, along x around the tyre
        yy, xx = np.mgrid[0:n, 0:n] / n
        d = (np.abs(((xx * 48 + yy * 6) % 1) - .5) + np.abs(((yy * 12) % 1) - .5))
        tread = (d < .38).astype(float); tread = blur(tread, .8)
        wear = fbm(n, rng, 6, 4)
        base = color or (26, 26, 28)
        col = tint(base, (46, 44, 42), wear * .6 * (1 - tread))
        rgh = .82 - .1 * tread + .08 * wear; nrm = normal_from(tread * 1.0, 3.0)
    elif kind == 'rubber_smooth':
        h = fbm(n, rng, 40, 3, .5); d = fbm(n, rng, 4, 3)
        base = color or (24, 24, 26)
        col = tint(base, (52, 50, 48), d * .5); rgh = .7 + .15 * h + .1 * d; nrm = normal_from(h * .2, 1.0)
    elif kind == 'leather':
        cells = fbm(n, rng, 50, 2, .6); cr = np.abs(_field(n, 40, rng)); cr = (cr < .15).astype(float); cr = blur(cr, .6)
        base = color or (30, 26, 24)
        col = tint(base, tuple(min(255, int(c * 1.6)) for c in base), cells * .3) * (1 - .3 * cr[..., None])
        rgh = .5 + .2 * cells + .2 * cr; nrm = normal_from(cells * .5 - cr * .6, 2.0)
    elif kind == 'cardboard':
        y = np.mgrid[0:n, 0:n][0] / n
        flute = .5 + .5 * np.sin(y * 2 * np.pi * 60); fib = fbm(n, rng, 50, 4, .5, aniso=(.2, 1.0)); st = blur(spots(n, rng, 8, (.02, .08)), 2)
        base = color or (176, 136, 90)
        col = tint(base, (150, 112, 70), fib * .4) * (1 - .25 * st[..., None]); rgh = .88 + .05 * fib; nrm = normal_from(flute * .15 + fib * .2, 1.0)
    elif kind == 'chrome_worn':
        sc = scratches(n, rng, 260, (.005, .05), 1); sm = blur(spots(n, rng, 30, (.01, .05)), 1.5)
        col = np.ones((n, n, 3)) * .92 * (1 - .15 * sm[..., None]); rgh = .08 + .25 * sc + .3 * sm; nrm = normal_from(-sc * .3, 1.0)
    elif kind == 'paint_metal':   # painted sheet metal / door: brush marks, rust at edges, dirt bands
        h = fbm(n, rng, 20, 4); rust = np.clip((fbm(n, rng, 6, 5) - .7) * 4, 0, 1); sc = scratches(n, rng, 80, (.01, .06), 1)
        base = color or (60, 110, 80)
        col = tint(base, tuple(int(c * .8) for c in base), h * .5) * (1 - rust[..., None]) + rust[..., None] * np.array([.42, .24, .12])
        col *= (1 - .2 * sc[..., None]); rgh = .45 + .2 * h + .4 * rust; nrm = normal_from(h * .2 + rust * .6 - sc * .3, 1.5)
    elif kind == 'glass_dirt':   # alpha-free smudge map for glass roughness
        sm = blur(spots(n, rng, 80, (.01, .06)), 2); st = fbm(n, rng, 4, 5, .5, aniso=(1.0, .3))
        col = np.ones((n, n, 3)) * (.95 - .1 * sm[..., None]); rgh = .03 + .25 * sm + .08 * st; nrm = normal_from(sm * .05, 1.0)
    elif kind == 'fabric_twill':   # diagonal twill weave (work trousers / aprons)
        yy, xx = np.mgrid[0:n, 0:n]
        tw = .5 + .5 * np.sin((xx + yy) * 2 * np.pi / 6.0); warp = .5 + .5 * np.sin(xx * 2 * np.pi / 3.0)
        slub = fbm(n, rng, 30, 3, .5, aniso=(.1, 1.0)); fade = fbm(n, rng, 3, 4)
        base = color or (50, 60, 80)
        col = tint(base, tuple(min(255, int(c * 1.35)) for c in base), tw * .25 + slub * .25 + fade * .3)
        wr = blur(fbm(n, rng, 2, 4, .6, aniso=(1.0, .35)), 6)
        rgh = .78 + .1 * slub; nrm = normal_from(tw * .5 + warp * .2 + slub * .2 + wr * 2.5, 1.5)
    elif kind == 'fabric_canvas':   # plain-weave canvas / cotton shirt
        yy, xx = np.mgrid[0:n, 0:n]
        wv = (.5 + .5 * np.sin(xx * 2 * np.pi / 4.0)) * (.5 + .5 * np.sin(yy * 2 * np.pi / 4.0))
        slub = fbm(n, rng, 40, 3, .5); fade = fbm(n, rng, 3, 4)
        base = color or (180, 150, 100)
        col = tint(base, tuple(min(255, int(c * 1.2)) for c in base), wv * .2 + slub * .2 + fade * .25)
        wr = blur(fbm(n, rng, 2, 4, .6, aniso=(1.0, .35)), 6)
        rgh = .82 + .08 * slub; nrm = normal_from(wv * .6 + slub * .2 + wr * 2.5, 1.6)
    elif kind == 'brick_paint':   # painted brick wall
        yy, xx = np.mgrid[0:n, 0:n] / n
        row = np.floor(yy * 16); off = (row % 2) * .5
        bx = (xx * 8 + off) % 1; by = (yy * 16) % 1
        mortar = ((bx < .04) | (by < .08)).astype(float); mortar = blur(mortar, .7)
        h = fbm(n, rng, 20, 5)
        base = color or (230, 228, 222)
        col = tint(base, (200, 196, 188), h * .6) * (1 - .15 * mortar[..., None])
        rgh = .8 + .1 * h; nrm = normal_from(-mortar * 1.2 + h * .4, 2.5)
    elif kind == 'pegboard':   # brown hardboard with a 25 mm hole grid (one tile = 0.5 m, 20 x 20 holes)
        yy, xx = np.mgrid[0:n, 0:n] / n
        hx = ((xx * 20) % 1) - .5; hy = ((yy * 20) % 1) - .5
        hole = np.clip(1 - np.sqrt(hx * hx + hy * hy) / .16, 0, 1) ** .3
        fib = fbm(n, rng, 40, 4, .55); drift = fbm(n, rng, 2, 3)
        base = color or (150, 112, 74)
        col = tint(base, (120, 86, 54), fib * .35 + drift * .3) * (1 - .92 * hole[..., None])
        rgh = .7 + .1 * fib + .2 * hole; nrm = normal_from(fib * .2 - hole * 2.5, 2.0)
    elif kind == 'slatwall':   # white slatwall: horizontal grooves every 75 mm (one tile = 0.6 m, 8 grooves)
        yy = np.mgrid[0:n, 0:n][0] / n
        g = ((yy * 8) % 1); groove = ((g > .86) & (g < .98)).astype(float); groove = blur(groove, .6)
        h = fbm(n, rng, 30, 3, .5)
        base = color or (236, 234, 228)
        col = tint(base, (210, 208, 200), h * .3) * (1 - .55 * groove[..., None])
        rgh = .45 + .1 * h + .3 * groove; nrm = normal_from(-groove * 3 + h * .1, 3.0)
    else:
        raise ValueError(kind)
    return _save(prefix, kind, col, rgh, nrm)

def pbr_mat(name, prefix, kind, color=0xffffff, metal=0.0, rough=.5, nstr=1.0, seed=1, n=1024, base=None, **kw):
    """kit.mat with the three maps of a generated set (generated once, cached on disk by file name)"""
    from kit import mat
    fn = f'{prefix}_{kind}_col.jpg'
    if not os.path.exists(os.path.join(TEX, fn)): make(prefix, kind, n, seed, base)
    return mat(name, color, metal, rough, tex=fn, rtex=f'{prefix}_{kind}_rgh.jpg', ntex=f'{prefix}_{kind}_nrm.jpg', nstr=nstr, **kw)

if __name__ == '__main__':
    import sys
    for k in sys.argv[1:]: print(make('test', k, 512))
