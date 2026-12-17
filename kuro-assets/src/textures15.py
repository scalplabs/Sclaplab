"""Yeouido facade textures. Each style is one tile that is a whole number of bays wide and floors high, painted in metres,
so a building's UVs (metres / tile size) line the windows up with its floors and carry round its corners.
Per style: yd_<s>_col.jpg (colour with grime), _nrm.jpg (normal from a height map: mullions, recesses, ledges),
_rgh.jpg (roughness: glass near 0, frames and paint rough), _emi.jpg (night: lit windows only, black elsewhere).
run: python3 textures15.py [style ...]"""
import os, sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tex')

def noise(h, w, cy, cx, blur, seed):
    r = np.random.default_rng(seed)
    im = Image.fromarray((r.random((max(2, cy), max(2, cx))) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(im, float) / 255

class Tile:
    """canvas for one facade tile: W x H metres, bay x fh grid, px image"""
    def __init__(s, bays, bay, floors, fh, pw, ph, seed):
        s.bays, s.bay, s.floors, s.fh = bays, bay, floors, fh
        s.W, s.H = bays * bay, floors * fh; s.pw, s.ph = pw, ph
        s.rng = np.random.default_rng(seed); s.seed = seed
        col = (np.arange(pw) + .5) / pw * s.W; row = (np.arange(ph) + .5) / ph * s.H
        s.X = np.broadcast_to(col[None, :], (ph, pw)); s.Y = np.broadcast_to(s.H - row[:, None], (ph, pw))
        s.bi = np.minimum((s.X // bay).astype(int), bays - 1); s.fi = np.minimum((s.Y // fh).astype(int), floors - 1)
        s.bx = s.X - s.bi * bay; s.fy = s.Y - s.fi * fh          # metres inside the bay / floor
        s.col = np.zeros((ph, pw, 3)); s.hgt = np.zeros((ph, pw)); s.rgh = np.full((ph, pw), .5); s.emi = np.zeros((ph, pw, 3))
        s.ppm = pw / s.W
    def cell(s, lo=0.0, hi=1.0):
        """one random value per (floor, bay) cell, spread over the pixels"""
        t = s.rng.uniform(lo, hi, (s.floors, s.bays)); return t[s.fi, s.bi]
    def floorv(s, lo=0.0, hi=1.0):
        t = s.rng.uniform(lo, hi, s.floors); return t[s.fi]
    def band(s, y0, y1): return (s.fy >= y0) & (s.fy < y1)
    def vband(s, x0, x1): return (s.bx >= x0) & (s.bx < x1)
    def paint(s, m, rgb, h=None, r=None):
        rgb = np.asarray(rgb, float)
        s.col[m] = rgb if rgb.ndim == 1 else rgb[m]
        if h is not None: s.hgt[m] = h if np.ndim(h) == 0 else h[m]
        if r is not None: s.rgh[m] = r if np.ndim(r) == 0 else r[m]
    def grime(s, amt=.22, streaks=40, base=.9):
        """large blotches, vertical rain streaks under ledges, darker towards the ground"""
        ph, pw = s.ph, s.pw
        g = .92 + .16 * noise(ph, pw, 6, 4, 8, s.seed + 1) + .06 * noise(ph, pw, 40, 30, 1, s.seed + 2)
        st = np.zeros((ph, pw)); xx = np.arange(pw)[None, :]; yy = np.arange(ph)[:, None]
        r = np.random.default_rng(s.seed + 3)
        for k in range(streaks):
            x = r.uniform(0, pw); y0 = r.uniform(0, ph); L = r.uniform(.05, .35) * ph; wd = r.uniform(1.0, 4) * s.ppm / 30
            st += np.exp(-((xx - x) / max(wd, .8)) ** 2) * np.clip(1 - (yy - y0) / L, 0, 1) * (yy > y0) * r.uniform(.3, 1)
        st = np.clip(st, 0, 1)
        s.col *= (g * (1 - amt * st))[..., None] * base / .9
    def save(s, name, nstr=6.0):
        c = np.clip(s.col, 0, 255).astype(np.uint8)
        Image.fromarray(c).save(os.path.join(OUT, f'yd_{name}_col.jpg'), quality=90)
        h = np.clip(s.hgt, 0, 1); k = np.exp(-np.arange(-3, 4) ** 2 / (2 * .8 ** 2)); k /= k.sum()     # float blur
        h = np.apply_along_axis(lambda r: np.convolve(np.pad(r, 3, mode='wrap'), k, 'valid'), 1, h)
        h = np.apply_along_axis(lambda r: np.convolve(np.pad(r, 3, mode='wrap'), k, 'valid'), 0, h)
        gy, gx = np.gradient(h); nx, ny = -gx * nstr * s.ppm / 10, gy * nstr * s.ppm / 10; nz = np.ones_like(nx)
        L = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
        n = np.dstack([(nx / L + 1) * 127.5, (ny / L + 1) * 127.5, (nz / L + 1) * 127.5])
        Image.fromarray(n.astype(np.uint8)).save(os.path.join(OUT, f'yd_{name}_nrm.jpg'), quality=92)
        Image.fromarray((np.clip(s.rgh, 0, 1) * 255).astype(np.uint8)).convert('RGB').save(os.path.join(OUT, f'yd_{name}_rgh.jpg'), quality=90)
        Image.fromarray(np.clip(s.emi, 0, 255).astype(np.uint8)).save(os.path.join(OUT, f'yd_{name}_emi.jpg'), quality=88)
        print('TEX', name, c.shape)

def warm(k):   # interior light colours: 0 cool office .. 1 warm home
    return np.array([255, 236 - 40 * k, 205 - 95 * k])

def glass_interior(t, m, tint, depth_rgb, lit_p, blinds_p, warmth, ceil=True, curtains=None):
    """vision glass: tinted reflection-friendly dark glass, a faint ceiling band and furniture inside, blinds or curtains,
    plus the night emission for lit cells"""
    var = t.cell(-7, 7)[..., None]
    g = np.asarray(tint, float) + var + (t.fy / t.fh)[..., None] * 6
    t.paint(m, g, h=.15, r=.04)
    # what is behind the glass: ceiling band, furniture silhouettes low down
    if ceil:
        top = m & (t.fy > t.fh - .42)
        t.col[top] = t.col[top] * .75 + np.asarray(depth_rgb) * .25
    low = m & (t.fy < 1.2 + .5 * t.cell(0, 1)) & (t.cell() < .5)
    t.col[low] *= .78
    # blinds: lowered to a random height, slats as fine lines
    bl = t.cell() < blinds_p; drop = t.cell(.15, .85)
    rel = (t.fy - (t.fh - drop * t.fh))
    bm = m & bl & (rel > 0)
    slat = (np.sin(t.fy * 2 * math.pi / .09) > .3)
    t.col[bm] = t.col[bm] * .5 + np.asarray([176, 178, 176]) * .5 * (.94 + .06 * slat[bm])[..., None]   # seen through the tinted glass
    if curtains is not None:
        cc = np.array(curtains, float); idx = (t.cell(0, len(cc) - .001)).astype(int)
        side = t.cell(.25, .6)
        cm = m & (t.cell() < .75) & ((t.bx % (t.bay / 2) < side * t.bay / 2))
        t.col[cm] = cc[idx][cm] * (.93 + .07 * np.sin(t.X[cm] * 2 * math.pi / .22))[..., None]
    # night: lit floors and lit cells
    lit = (t.floorv() < lit_p * 1.15) & (t.cell() < lit_p) & m
    I = t.cell(.55, 1.0)[..., None] * warm(warmth)
    e = np.where(lit[..., None], I, 0)
    e[bm & lit] *= .45
    if curtains is not None: e[cm & lit] = (cc[idx][cm & lit] * .6 + 110) * 1.0
    if ceil: e[lit & (t.fy > t.fh - .42)] *= 1.25
    t.emi = np.maximum(t.emi, e)

# ------------------------------------------------------------------ styles
def curtain_wall(name, tint, mull, spand, seed, bay=1.5, fh=4.0, bays=16, floors=12, warmth=.15, lit=.72, blinds=.22, fins=False):
    t = Tile(bays, bay, floors, fh, 1024, 2048, seed)
    t.paint(np.ones(t.X.shape, bool), mull, h=.6, r=.32)
    vision = t.band(.95, fh - .08) & t.vband(.05, bay - .05)
    sp = t.band(.08, .87) & t.vband(.05, bay - .05)
    t.paint(sp, np.asarray(spand) + t.cell(-6, 6)[..., None], h=.25, r=.18)
    glass_interior(t, vision, tint, [200, 205, 210], lit, blinds, warmth)
    tx, ty = t.cell(-.05, .05), t.cell(-.05, .05)
    for mm, zc in ((vision, (fh + .87) / 2), (sp, .48)):
        t.hgt[mm] += (tx * (t.bx - bay / 2) + ty * (t.fy - zc))[mm]
    t.rgh[vision] += t.cell(0, .035)[vision]          # some panes dustier than others
    # thin cap lines (pressure plates) a touch proud
    t.hgt[t.vband(0, .025) | t.vband(bay - .025, bay)] = .9
    if fins:
        fm = t.vband(bay / 2 - .04, bay / 2 + .04); t.paint(fm, np.asarray(mull) * .9, h=1.0, r=.3)
    t.grime(.12, 30); t.save(name)

def stone_office(name, stone, frame, tint, seed, bay=1.8, fh=3.8, bays=12, floors=12, warmth=.2):
    t = Tile(bays, bay, floors, fh, 1024, 2048, seed)
    s = np.asarray(stone, float); nz = noise(t.ph, t.pw, 300, 150, 0, seed + 9)[..., None] * 22 - 11
    t.paint(np.ones(t.X.shape, bool), s + nz, h=.8, r=.6)
    # panel joints
    j = (np.abs(((t.Y + .0) % (fh / 2)) - 0) < .015) | (np.abs(t.bx - .0) < .015)
    t.col[j] *= .8; t.hgt[j] = .7
    win = t.band(.9, fh - .55) & t.vband(.3, bay - .3)
    rev = t.band(.82, fh - .47) & t.vband(.22, bay - .22)
    t.paint(rev & ~win, frame, h=.35, r=.35)
    glass_interior(t, win, tint, [190, 190, 185], .62, .5, warmth)
    mul = win & (np.abs(t.bx - bay / 2) < .03); t.paint(mul, frame, h=.4, r=.35)
    sill = t.band(.78, .84) & t.vband(.2, bay - .2); t.paint(sill, s * 1.08, h=1.0, r=.55)
    t.grime(.28, 70); t.save(name)

def apt_front(name, paint, accent, seed, bay=2.6, fh=2.8, bays=14, floors=10, glassrail=.5):
    """Korean apartment balcony side: slab edge band, railing (glass or painted parapet), sliding windows with curtains,
    outdoor AC louvres in some bays"""
    t = Tile(bays, bay, floors, fh, 1456, 1120, seed)
    P = np.asarray(paint, float)
    t.paint(np.ones(t.X.shape, bool), P, h=.7, r=.7)
    slab = t.band(0, .24); t.paint(slab, P * 1.03, h=1.0, r=.6)
    head = t.band(2.5, fh); t.paint(head, P * .97, h=.8, r=.7)
    win = t.band(.3, 2.46) & t.vband(.08, bay - .08)
    curt = [[236, 228, 210], [244, 242, 236], [214, 200, 176], [200, 204, 206], [225, 212, 196], [180, 196, 214], [228, 200, 196]]
    glass_interior(t, win, [52, 62, 66], [200, 196, 188], .5, .0, .9, ceil=False, curtains=curt)
    # aluminium frames: outer frame + sliding meeting stiles
    fr = win & (t.vband(.08, .13) | t.vband(bay - .13, bay - .08) | (np.abs(t.bx - bay / 2) < .03) | t.band(.3, .35) | t.band(2.41, 2.46))
    t.paint(fr, [218, 220, 218], h=.55, r=.35)
    # railings: per cell either glass panel or painted parapet
    rail = t.band(.24, 1.12)
    gl = t.cell() < glassrail
    pm = rail & ~gl
    t.paint(pm, P * .985 + t.cell(-3, 3)[..., None], h=.95, r=.7)
    t.col[pm & (np.abs(t.fy - .68) < .012)] *= .85
    gm = rail & gl
    t.col[gm] = t.col[gm] * .55 + np.array([120, 150, 160]) * .45; t.rgh[gm] = .08; t.hgt[gm] = .9
    t.paint(rail & gl & (t.band(1.08, 1.12) | (t.bx % (bay / 3) < .03)), [200, 204, 206], h=1.0, r=.3)
    # AC outdoor louvre boxes in some bays
    ac = (t.cell() < .18) & t.band(.3, 1.08) & t.vband(.2, .95)
    t.paint(ac, np.asarray(accent, float) * (.9 + .1 * (np.sin(t.fy * 2 * math.pi / .06) > 0))[..., None], h=.85, r=.6)
    t.emi[ac] = 0
    t.grime(.14, 50); t.save(name, 5.0)

def apt_side(name, paint, seed, W=14.0, floors=10, fh=2.8):
    """end wall: painted concrete, panel joints, a column of small stair windows, rain streaks"""
    t = Tile(4, W / 4, floors, fh, 1024, 768, seed)
    P = np.asarray(paint, float)
    t.paint(np.ones(t.X.shape, bool), P + (noise(t.ph, t.pw, 60, 80, 1, seed) * 8 - 4)[..., None], h=.6, r=.75)
    j = np.abs(t.fy) < .02; t.col[j] *= .9
    w = t.band(1.0, 2.0) & (np.abs(t.X - t.W * .5) < .45)
    glass_interior(t, w, [48, 56, 60], [190, 190, 180], .55, 0, .8, ceil=False)
    t.paint(w & ((np.abs(t.X - t.W * .5) < .03) | t.band(1.0, 1.05) | t.band(1.95, 2.0)), [210, 210, 206], h=.5, r=.4)
    t.grime(.3, 50); t.save(name, 4.0)

def apt_corridor(name, paint, door, seed, bay=2.6, fh=2.7, bays=14, floors=10):
    """old corridor-type apartment (north side): open corridor behind a parapet, doors and small windows deep inside"""
    t = Tile(bays, bay, floors, fh, 1456, 1080, seed)
    P = np.asarray(paint, float)
    t.paint(np.ones(t.X.shape, bool), P * .38, h=.1, r=.8)           # the shadowed corridor back wall
    dr = t.band(.12, 2.15) & t.vband(.3, 1.2)
    t.paint(dr, np.asarray(door, float) * .55 + t.cell(-8, 8)[..., None], h=.15, r=.5)
    sw = t.band(1.3, 2.1) & t.vband(1.5, 2.3)
    glass_interior(t, sw, [40, 46, 50], [150, 150, 140], .5, 0, .9, ceil=False)
    t.emi *= .6
    par = t.band(0, 1.05); t.paint(par, P + t.cell(-3, 3)[..., None], h=1.0, r=.75)
    t.col[par & (np.abs(t.fy - 1.0) < .03)] *= .82
    rl = t.band(1.05, 1.3) & ((t.bx % .12) < .02); t.paint(rl, [90, 92, 94], h=1.0, r=.4)
    t.paint(t.band(1.28, 1.32), [90, 92, 94], h=1.0, r=.4)
    beam = t.band(2.35, fh); t.paint(beam, P * .9, h=.8, r=.75)
    t.grime(.3, 80); t.save(name, 5.0)

def shopfront(name, seed):
    """two commercial floors: shop glass, sign boards with words, a second floor of offices or clinics"""
    t = Tile(8, 4.0, 2, 4.2, 1536, 512, seed)
    t.paint(np.ones(t.X.shape, bool), [92, 92, 94], h=.6, r=.4)
    g0 = (t.fi == 0) & t.band(.1, 3.3) & t.vband(.15, 3.85)
    glass_interior(t, g0, [70, 78, 80], [230, 225, 210], .95, 0, .4)
    t.emi[g0] = t.emi[g0] * .9 + 20
    g1 = (t.fi == 1) & t.band(.9, 3.6) & t.vband(.25, 3.75)
    glass_interior(t, g1, [60, 68, 72], [200, 200, 195], .7, .5, .3)
    t.paint(g0 & ((t.bx % 2.0) < .06), [60, 62, 64], h=.7, r=.3)
    im = Image.fromarray(np.clip(t.col, 0, 255).astype(np.uint8)); em = Image.fromarray(np.clip(t.emi, 0, 255).astype(np.uint8))
    d, de = ImageDraw.Draw(im), ImageDraw.Draw(em)
    words = ['CAFE', 'BANK', 'PHARMACY', 'KURO MART', 'DENTAL', 'BURGER', 'BAKERY', 'NOODLE', 'OPTICAL', 'CLINIC', 'BOOKS', 'SUSHI', 'GYM', 'TOAST', 'FLOWER', 'HAIR']
    cols = [(196, 38, 46), (24, 92, 168), (20, 128, 86), (232, 168, 28), (40, 40, 44), (120, 40, 140), (236, 236, 232), (210, 90, 30)]
    r = np.random.default_rng(seed)
    sx, sy = t.pw / t.W, t.ph / t.H
    try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(.55 * sy))
    except Exception: F = ImageFont.load_default()
    for b in range(8):
        c = cols[r.integers(len(cols))]; wd = words[r.integers(len(words))]
        x0, x1 = (b * 4 + .2) * sx, (b * 4 + 3.8) * sx; y0, y1 = (t.H - 4.15) * sy, (t.H - 3.4) * sy
        d.rectangle([x0, y0, x1, y1], fill=c); de.rectangle([x0, y0, x1, y1], fill=tuple(int(v * .5) for v in c))
        tc = (20, 20, 20) if sum(c) > 600 else (255, 255, 255)
        tw = d.textlength(wd, font=F); tx = (x0 + x1) / 2 - tw / 2
        d.text((tx, y0 + .08 * sy), wd, font=F, fill=tc); de.text((tx, y0 + .08 * sy), wd, font=F, fill=(255, 250, 235))
        if r.random() < .6:   # second-floor window lettering
            d.text(((b * 4 + .4) * sx, (t.H - 7.9) * sy), words[r.integers(len(words))], font=F, fill=(250, 250, 250))
    t.col = np.asarray(im, float); t.emi = np.asarray(em, float)
    slab = (t.fi == 1) & t.band(0, .7); t.paint(slab, [70, 70, 72], h=1.0, r=.5)
    t.grime(.15, 30); t.save(name, 4.0)

def roof(name, seed):
    t = Tile(4, 5, 4, 5, 1024, 1024, seed)
    n = noise(1024, 1024, 80, 80, 1, seed)[..., None]
    t.paint(np.ones(t.X.shape, bool), np.array([118, 116, 112]) * (.85 + .3 * n), h=.5, r=.85)
    j = (t.bx < .04) | (t.fy < .04); t.col[j] *= .7
    t.col *= (.9 + .2 * noise(1024, 1024, 5, 5, 20, seed + 4))[..., None]
    t.save(name, 3.0)

STYLES = {
    'cw_blue':   lambda: curtain_wall('cw_blue', [42, 70, 92], [150, 156, 162], [40, 52, 62], 151),
    'cw_green':  lambda: curtain_wall('cw_green', [46, 80, 78], [120, 128, 128], [36, 54, 52], 152, bay=1.6),
    'cw_silver': lambda: curtain_wall('cw_silver', [96, 108, 118], [196, 200, 204], [120, 126, 132], 153, bay=1.4, blinds=.16),
    'cw_dark':   lambda: curtain_wall('cw_dark', [28, 32, 38], [52, 56, 60], [22, 24, 28], 154, bay=1.5, fins=True),
    'cw_gold':   lambda: curtain_wall('cw_gold', [120, 92, 48], [168, 140, 84], [96, 74, 40], 155, bay=1.25, fh=3.9, warmth=.3),
    'cw_bronze': lambda: curtain_wall('cw_bronze', [70, 56, 44], [96, 80, 64], [52, 42, 34], 156, bay=1.5, fins=True),
    'stone_beige': lambda: stone_office('stone_beige', [196, 184, 162], [70, 72, 74], [50, 60, 66], 161),
    'stone_grey':  lambda: stone_office('stone_grey', [150, 152, 150], [48, 50, 52], [40, 50, 58], 162, bay=1.6, fh=3.6),
    'stone_red':   lambda: stone_office('stone_red', [150, 96, 80], [56, 50, 48], [44, 52, 56], 163, bay=2.0, fh=3.5, warmth=.4),
    'apt_white': lambda: apt_front('apt_white', [232, 230, 222], [208, 206, 200], 171),
    'apt_cream': lambda: apt_front('apt_cream', [226, 214, 190], [200, 192, 176], 172, glassrail=.25),
    'apt_grey':  lambda: apt_front('apt_grey', [196, 198, 196], [176, 178, 176], 173, glassrail=.7),
    'apt_side_w': lambda: apt_side('apt_side_w', [226, 224, 216], 174),
    'apt_side_c': lambda: apt_side('apt_side_c', [214, 202, 178], 175),
    'apt_corr':  lambda: apt_corridor('apt_corr', [206, 198, 180], [120, 110, 96], 176),
    'apt_corr2': lambda: apt_corridor('apt_corr2', [200, 200, 196], [70, 90, 110], 177),
    'shop':      lambda: shopfront('shop', 181),
    'shop2':     lambda: shopfront('shop2', 182),
    'roof':      lambda: roof('roof', 191),
}
if __name__ == '__main__':
    for k in (sys.argv[1:] or STYLES): STYLES[k]()
