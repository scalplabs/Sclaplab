"""Yeouido landmarks, modelled at their real sizes (approximate, from public knowledge; no map data):
63 Building, Parc1 (two towers, the hotel and The Hyundai Seoul), IFC Seoul (three office towers, Conrad, mall pavilions),
the National Assembly, KBS, LG Twin Towers, FKI Tower, Full Gospel Church, KRX. Each one is a function
f(parent, x, y, rz) that builds around its own centre, so the island set can place it and it also exports on its own."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_yd_kit import *
from a_yd_kit import _edges
from mathutils import Vector
from a_hero_arch import node
from lm_common import run

def _node(parent, name, x, y, rz):
    n = node(name, parent, (x, y, 0), (0, 0, rz)); return n

def taper_block(b, w0, w1, d0, d1, z0, z1, style, cx=0.0):
    """box whose width/depth change linearly with height; windows keep vertical columns (u from world x/y)"""
    m = fmat(style); tw, th = TILE[style]
    P = [(-w0 / 2, -d0 / 2), (w0 / 2, -d0 / 2), (w0 / 2, d0 / 2), (-w0 / 2, d0 / 2)]
    Q = [(-w1 / 2, -d1 / 2), (w1 / 2, -d1 / 2), (w1 / 2, d1 / 2), (-w1 / 2, d1 / 2)]
    for i in range(4):
        a0, c0, a1, c1 = P[i], P[(i + 1) % 4], Q[i], Q[(i + 1) % 4]
        k = 0 if i % 2 == 0 else 1     # front/back use x, ends use y
        b.face([(a0[0] + cx, a0[1], z0), (c0[0] + cx, c0[1], z0), (c1[0] + cx, c1[1], z1), (a1[0] + cx, a1[1], z1)],
               [(a0[k] / tw, z0 / th), (c0[k] / tw, z0 / th), (c1[k] / tw, z1 / th), (a1[k] / tw, z1 / th)], m)
        sh = lambda p: (p[0] + cx, p[1])
        b.skin(sh(a0), sh(c0), sh(a1), sh(c1), z0, z1, m, a0[k] if i < 2 else -a0[k])
    return Q

# ------------------------------------------------------------------ 63 Building
def loft(b, P0, P1, z0, z1, mats, tile, zref=0.0, skinas=None):
    """walls between two plans with the same number of points (P0 at z0, P1 at z1); mats is one material or a list per
    edge. u = position along each edge's own direction in metres, so window columns stay vertical as the plan shrinks"""
    n = len(P0); tw, th = tile
    for i in range(n):
        a0, c0, a1, c1 = P0[i], P0[(i + 1) % n], P1[i], P1[(i + 1) % n]
        ex, ey = c0[0] - a0[0], c0[1] - a0[1]; L = math.hypot(ex, ey)
        if L < 1e-3: continue
        ex, ey = ex / L, ey / L; U = lambda p: p[0] * ex + p[1] * ey
        m = mats[i] if isinstance(mats, list) else mats
        b.face([(a0[0], a0[1], z0), (c0[0], c0[1], z0), (c1[0], c1[1], z1), (a1[0], a1[1], z1)],
               [(U(a0) / tw, (z0 - zref) / th), (U(c0) / tw, (z0 - zref) / th), (U(c1) / tw, (z1 - zref) / th), (U(a1) / tw, (z1 - zref) / th)], m)
        b.skin(a0, c0, a1, c1, z0, z1, skinas.get(m, m) if skinas else m, U(a0), zref)

def b63(parent, x=0, y=0, rz=0):
    """63 Building (63 floors incl. 3 below ground, roof 249.6 m, mast 274 m). Researched shape: a slab whose wide
    gold faces keep the same width all the way up while the depth narrows in a curve toward the roof (the river face
    curves in more than the street face), so from the end it reads as a slim sail. Each narrow end face is split by a
    full-height recessed dark slot with a gold pier in it; dark plant bands cross the gold skin at about a third and two
    thirds of the height and a deep band wraps the top under the roof; a slim red-and-white mast stands on the roof
    plant. A long, low convention/aquarium annex runs out from the south-west end (local -x)."""
    n = _node(parent, 'yd_63', x, y, rz); rnd = random.Random(63)
    b = B(); H = 249.6; W = 60.0; c = 1.6; sw, sd = 9.0, 2.6
    GOLD = M('Gold63Glass', 0xe0ad52, 1.0, .07, coat=.85, ntex='yd_cw_gold_nrm.jpg', nstr=.7); DARK = fmat('cw_dark')
    # (one even, mirror-like gold: the real skin reads as a single reflective sheet, not as varied panes)
    TG, TD = TILE['cw_gold'], TILE['cw_dark']; SK = {GOLD: fmat('cw_gold')}   # mullions as on the other gold towers
    BAND = M('Gold63Band', 0x1c2430, .85, .12, coat=.6)      # dark blue-grey spandrel glass of the plant bands
    SLOT = M('Gold63Slot', 0x12161c, .9, .08, coat=.8)
    def depth(z):
        f = max(0.0, min(1.0, z / H)); g = f ** 2.3
        return 22.0 - 9.5 * g, 22.0 - 5.5 * g             # river (front, -y) side, street (back, +y) side
    def plan(z):
        yf, yb = -depth(z)[0], depth(z)[1]; yc = (yf + yb) / 2; h = W / 2
        # the outer shell (gold) with chamfered corners; the slots are cut into the ends
        return [(-h + c, yf), (h - c, yf), (h, yf + c), (h, yc - sw / 2), (h - sd, yc - sw / 2), (h - sd, yc + sw / 2),
                (h, yc + sw / 2), (h, yb - c), (h - c, yb), (-h + c, yb), (-h, yb - c), (-h, yc + sw / 2), (-h + sd, yc + sw / 2),
                (-h + sd, yc - sw / 2), (-h, yc - sw / 2), (-h, yf + c)]
    SLOTE = {3, 4, 5, 11, 12, 13}                              # edges inside the end slots
    bands = [(0, 7.5, 'lobby'), (80.5, 85.0, 'band'), (164.0, 168.5, 'band'), (232.0, H, 'top')]
    zs = sorted(set([0.0, H] + [z for a_, b_, _ in bands for z in (a_, b_)] + [7.5 + (H - 7.5) * k / 26 for k in range(27)]))
    zs = [z for i, z in enumerate(zs) if i == 0 or z - zs[i - 1] > 1.0]
    kind = lambda zm: next((k for a_, b_, k in bands if a_ <= zm <= b_), 'gold')
    LOBBYG = fmat('shop2')
    for z0, z1 in zip(zs, zs[1:]):
        k = kind((z0 + z1) / 2); P0, P1 = plan(z0), plan(z1)
        if k == 'gold':
            loft(b, P0, P1, z0, z1, [SLOT if i in SLOTE else GOLD for i in range(16)], TG, skinas=SK)
        elif k == 'lobby':
            loft(b, P0, P1, z0, z1, [SLOT if i in SLOTE else LOBBYG for i in range(16)], TILE['shop2'])
        else:
            loft(b, P0, P1, z0, z1, [SLOT if i in SLOTE else BAND for i in range(16)], (6, 6))
    # the gold piers that stand inside each slot (two dark slits either side of a gold fin, as seen on the end faces)
    for sx in (-1, 1):
        for z0, z1 in zip(zs, zs[1:]):
            if kind((z0 + z1) / 2) == 'lobby': continue
            yc0 = (-depth(z0)[0] + depth(z0)[1]) / 2; yc1 = (-depth(z1)[0] + depth(z1)[1]) / 2
            xo, xi = sx * (W / 2 - .25), sx * (W / 2 - sd)
            Pq = lambda yc: [(xi, yc - 1.0), (xo, yc - 1.0), (xo, yc + 1.0), (xi, yc + 1.0)] if sx > 0 else [(xo, yc - 1.0), (xi, yc - 1.0), (xi, yc + 1.0), (xo, yc + 1.0)]
            loft(b, Pq(yc0), Pq(yc1), z0, z1, GOLD, TG, skinas=SK)
    # thin horizontal fins at the band edges, catching the light
    FIN = M('Gold63Fin', 0xe0b25e, 1, .25)
    for a_, b_, k in bands[1:]:
        for zz in (a_, b_):
            if zz >= H - .5: continue
            P = plan(zz); Q = [(px * 1.012, py * 1.03) for px, py in P]
            for i in range(16):
                if i in SLOTE: continue
                p, q = P[i], P[(i + 1) % 16]; pq, qq = Q[i], Q[(i + 1) % 16]
                b.face([(p[0], p[1], zz), (q[0], q[1], zz), (qq[0], qq[1], zz), (pq[0], pq[1], zz)], [(0, 0), (1, 0), (1, 1), (0, 1)], FIN)
                b.face([(pq[0], pq[1], zz), (qq[0], qq[1], zz), (qq[0], qq[1], zz + .35), (pq[0], pq[1], zz + .35)], [(0, 0), (1, 0), (1, .1), (0, .1)], FIN)
                b.face([(pq[0], pq[1], zz + .35), (qq[0], qq[1], zz + .35), (q[0], q[1], zz + .35), (p[0], p[1], zz + .35)], [(0, 0), (1, 0), (1, 1), (0, 1)], FIN)
    # roof: parapet, stepped plant floors, the mast
    PT = plan(H); outer = [p for i, p in enumerate(PT)]
    b.face([(px, py, H) for px, py in PT], [(px / 6, py / 6) for px, py in PT], fmat('roof'))
    b.prism(PT, H, H + 1.2, (M('GoldParapet', 0xc99a48, 1, .2), (6, 6)))
    yf, yb = -depth(H)[0], depth(H)[1]; yc = (yf + yb) / 2
    b.prism(rect(-4, yc, W - 16, (yb - yf) - 9), H, H + 5.5, (BAND, (6, 6)), cap=fmat('roof'))
    b.prism(rect(-8, yc, 22, 10), H + 5.5, H + 9.5, (CONC(), (8, 8)), cap=fmat('roof'))
    for k2 in range(6):    # window-washing gantry rails along the roof edges
        b.box((-W / 2 + 6 + k2 * 9.6, yf + 1.2, H + 1.6), (.3, .3, .8), STEEL())
    LAT = M('MastFrame', 0xd8d8d4, .6, .4)
    mx = 10.0
    for sx in (-1, 1):
        for sy in (-1, 1): b.box((mx + sx * 1.6, yc + sy * 1.6, H + 5.5 + 4), (.35, .35, 8), LAT)
    for zz in (H + 7, H + 10.5, H + 13.2):
        for sy in (-1, 1): b.box((mx, yc + sy * 1.6, zz), (3.5, .2, .2), LAT); b.box((mx + sy * 1.6, yc, zz), (.2, 3.5, .2), LAT)
    WH = M('MastWhite', 0xeeeeea, 0, .4); RD = M('MastRed', 0xd02a1e, 0, .45)
    z = H + 13.5; seg = (274.0 - z) / 7
    for k2 in range(7):
        r0 = .62 - .05 * k2; b.cyl((mx, yc, z), r0, seg, RD if k2 % 2 == 0 else WH, 12, r2=r0 - .05); z += seg
    for sx in (-1, 1):
        for sy in (-1, 1): b.box((sx * (W / 2 - 1.2), (yf + 1.2) if sy < 0 else (yb - 1.2), H + 1.6), (.4, .4, .4), RED())
    b.box((mx, yc, 274.3), (.5, .5, .5), RED()); b.box((mx, yc, H + 14), (.4, .4, .4), RED())
    # entrance canopies on both long faces
    for sy in (-1, 1):
        yy = -22.0 if sy < 0 else 22.0
        b.box((0, yy + sy * 4, 6.2), (24, 8, .5), DARKM())
        for sx in (-1, 1): b.cyl((sx * 10.5, yy + sy * 7.4, 0), .25, 6.0, STEEL(), 8)
    b.done('yd_63_body', n)
    # annex: the long low 63 Square base (aquarium, convention and wedding halls) out from the SW end, with its own
    # bronze curtain wall over a stone base, a glass link to the tower and a roof terrace
    a = B(); ax0, ax1, ad = -30.0, -150.0, 36.0
    pod = chamfer((ax0 + ax1) / 2, 2, ax0 - ax1, ad, 5)
    a.prism(pod, 0, 6.5, (fmat('stone_beige'), TILE['stone_beige']), zref=0)
    a.prism(pod, 6.5, 21, (fmat('cw_bronze'), TILE['cw_bronze']), zref=6.5, cap=fmat('roof'))
    a.box(((ax0 + ax1) / 2, 2, 21.6), (ax0 - ax1 - 3, ad - 3, 1.2), M('GoldParapet', 0xc99a48, 1, .2), top=False)
    rooftop_small(a, inset(pod, 8), 21, rnd)
    a.box((-22, 2, 11), (18, 16, 22), CLEAR())                       # glass link block where the annex meets the tower
    for k2 in range(9):                                              # entrance bays along the street side
        a.box((ax1 + 8 + k2 * 13, ad / 2 + 2 + 2.2, 3.6), (8, 4.4, .35), DARKM())
    a.done('yd_63_annex', n)
    text('yd_63_sign', '63', 7, (0, -depth(238.0)[0] - .35, 237.5), SIGNW(), n, .3)
    return n

# ------------------------------------------------------------------ Parc1 + The Hyundai Seoul
def red_frame_tower(b, cx, cy, w, d, H, style, rnd, crown=15):
    """Parc1 tower: concrete core + red steel mega columns at the corners that rise past the roof, red belt trusses and
    red mega braces (X) on every face between the belts"""
    REDF = M('Parc1Red', 0xd3402a, 0, .45, coat=.3)
    poly = rect(cx, cy, w, d)
    lobby(b, poly, 0, 12, rnd)
    b.prism(poly, 12, H, (fmat(style), TILE[style]), zref=0, uoff=rnd.uniform(0, 30))
    b.face([(x, y, H) for x, y in poly], [(x / 6, y / 6) for x, y in poly], fmat('roof'))
    rooftop(b, inset(poly, 4), H, rnd, tall=True)
    C = [(cx + sx * (w / 2 + 1.2), cy + sy * (d / 2 + 1.2)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for (px, py) in C:
        b.box((px, py, (H + crown) / 2), (4.2, 4.2, H + crown), REDF, sc=6)
    belts = [12, H * .3, H * .62, H * .95]
    for zb in belts[1:]:     # outrigger belts
        for sy in (-1, 1): b.box((cx, cy + sy * (d / 2 + .7), zb), (w + 4.8, 1.4, 6.0), REDF, sc=6)
        for sx in (-1, 1): b.box((cx + sx * (w / 2 + .7), cy, zb), (1.4, d + 4.8, 6.0), REDF, sc=6)
    for i in range(4):       # mega braces: an X on each face in every band between belts
        a, c = C[i], C[(i + 1) % 4]; ex, ey = c[0] - a[0], c[1] - a[1]; L = math.hypot(ex, ey)
        nrm = (ey / L, -ex / L, 0)
        off = lambda p: (p[0] - nrm[0] * 1.0, p[1] - nrm[1] * 1.0)
        A, Cc = off(a), off(c)
        for z0, z1 in zip(belts[:-1], belts[1:]):
            b.beam((A[0], A[1], z0 + 3), (Cc[0], Cc[1], z1 - 3), nrm, 2.2, 1.3, REDF)
            b.beam((Cc[0], Cc[1], z0 + 3), (A[0], A[1], z1 - 3), nrm, 2.2, 1.3, REDF)
    b.box((cx, cy, H + crown - 1.5), (w + 4.8, d + 4.8, 3.0), REDF, sc=6, top=True)

def bparc1(parent, x=0, y=0, rz=0):
    """Parc1: Tower 1 roof 318 m / 333 m with the frame (69 floors), Tower 2 247 m (51 floors), Fairmont hotel at the
    south-east end, The Hyundai Seoul in the middle"""
    n = _node(parent, 'yd_parc1', x, y, rz); rnd = random.Random(1)
    b = B()
    red_frame_tower(b, -60, 40, 56, 40, 318, 'cw_silver', rnd, 15)
    red_frame_tower(b, 30, 60, 50, 36, 236, 'cw_silver', rnd, 11)
    office(n, 'yd_parc1_hotel', chamfer(85, -10, 44, 30, 5), 48, 'cw_dark', rnd, crown='frame')
    b.done('yd_parc1_towers', n)
    hyundai(n, -10, -95, 0)
    return n

def hyundai(parent, x, y, rz):
    """The Hyundai Seoul: six-storey glass mall wrapped in white horizontal bands, a full-height void under three large
    pitched skylights (pitched roof sections after traditional Korean roofs), planted roof terraces"""
    n = _node(parent, 'yd_thehyundai', x, y, rz); rnd = random.Random(5)
    b = B(); WH = M('HyundaiBand', 0xf1efe9, 0, .45); GL = M('HyundaiGlass', 0x3d4c55, .2, .08, emit=0xffe6c2, emit_s=.5)
    SKY = M('HyundaiSkylight', 0xbcd0d6, .3, .05, alpha=.45, double=True, emit=0xfff0d8, emit_s=.4); FR = M('SkylightFrame', 0xe8e8e6, .7, .3)
    poly = chamfer(0, 0, 170, 100, 20, round_n=5)
    FH = 5.6; NF = 6; TOP = 7 + (NF - 1) * FH
    b.prism(poly, 0, 7, (fmat('shop'), TILE['shop']))
    b.prism(inset(poly, .6), 7, TOP, (GL, (8, 8)))
    for k in range(NF - 1):   # wavy white bands, each floor shifted a little in/out
        z = 7 + k * FH
        ring = inset(poly, -.8 - .6 * math.sin(k * .9))
        b.prism(ring, z + FH - 1.9, z + FH, (WH, (6, 6)))
        b.face([(xx, yy, z + FH) for xx, yy in ring], [(xx / 9, yy / 9) for xx, yy in ring], WH)
    b.face([(xx, yy, TOP) for xx, yy in poly], [(xx / 6, yy / 6) for xx, yy in poly], fmat('roof'))
    for gx in (-48, 0, 48):   # three pitched skylights over the void
        L2, W2, R = 21, 13, 9.0
        z0 = TOP + .6
        for sy in (-1, 1):
            b.face([(gx - L2, sy * W2, z0), (gx + L2, sy * W2, z0), (gx + L2, 0, z0 + R), (gx - L2, 0, z0 + R)][::(1 if sy < 0 else -1)],
                   [(0, 0), (1, 0), (1, 1), (0, 1)][::(1 if sy < 0 else -1)], SKY)
        for sx in (-1, 1):
            b.face([(gx + sx * L2, -W2, z0), (gx + sx * L2, W2, z0), (gx + sx * L2, 0, z0 + R)][::(1 if sx > 0 else -1)], [(0, 0), (1, 0), (.5, 1)][::(1 if sx > 0 else -1)], SKY)
        b.box((gx, 0, z0 - .3), (2 * L2 + 1, 2 * W2 + 1, .6), FR)
        b.beam((gx - L2, 0, z0 + R), (gx + L2, 0, z0 + R), (0, 0, 1), .5, .4, FR)
        for k in range(8):
            xx = gx - L2 + k * 2 * L2 / 7
            for sy in (-1, 1): b.beam((xx, sy * W2, z0), (xx, 0, z0 + R), (0, -sy * .7, .7), .25, .25, FR)
    for gx in (-74, 74):   # planted terraces at both ends
        b.box((gx, 0, TOP + .3), (18, 60, .6), M('RoofLawn', 0xffffff, 0, .9, tex='grass_col.jpg'), sc=3)
    b.done('yd_thehyundai_body', n)
    for i in range(12): tree_real(n, ((-1) ** i * 74 + rnd.uniform(-5, 5), -24 + (i // 2) * 9, TOP + .6), i * 1.3, 'zelkova', .6)
    t = text('yd_thehyundai_sign', 'THE HYUNDAI', 4, (0, -51.5, TOP - 10), M('HyundaiSign', 0x2f2f2f, 0, .4, emit=0xffffff, emit_s=1.5), n, .2)
    return n

# ------------------------------------------------------------------ IFC Seoul
def fold(poly, out=1.2, minL=30):
    """prismatic plan: every long edge gets a vertical crease at its middle pushed out by `out` m, so each face is two
    glass planes that catch the sky at different angles (IFC Seoul)"""
    res = []
    for i in range(len(poly)):
        a, c = Vector(poly[i]), Vector(poly[(i + 1) % len(poly)]); res.append(tuple(a))
        e = c - a
        if e.length > minL:
            nrm = Vector((e.y, -e.x)).normalized(); res.append(tuple((a + c) / 2 + nrm * out))
    return res

def slant_tower(b, poly, H, slope, style, rnd, dirx=1.0, lobby_h=10):
    """glass tower whose roof is cut on a slant (IFC style); slope = metres of drop across the plan.
    The faces are folded on a vertical crease (fold()), and a white crease fin runs up each fold and corner"""
    flat = poly; poly = fold(poly)
    xs = [p[0] for p in poly]; x0, x1 = min(xs), max(xs)
    ztop = lambda x, y: H - slope * ((x - x0) / (x1 - x0) if dirx > 0 else (x1 - x) / (x1 - x0))
    lobby(b, flat, 0, lobby_h, rnd)
    prism_top(b, poly, lobby_h, ztop, (fmat(style), TILE[style]), cap=M('SlantGlass', 0x6f8796, .6, .1))
    # a frame along the slanted edge
    FR = M('IFCFrame', 0xd5d9dc, .8, .3)
    b.prism(poly, H - slope - 2, H - slope - 1.4, (FR, (6, 6)))
    cx = sum(p[0] for p in poly) / len(poly); cy = sum(p[1] for p in poly) / len(poly)
    for (px, py) in poly:        # crease and corner fins up the full height
        nrm = Vector((px - cx, py - cy, 0)).normalized()
        b.beam((px, py, lobby_h), (px, py, ztop(px, py) - .3), nrm, .5, .35, FR)
    # mechanical floors read as darker louvre bands at about one third and two thirds of the height
    for zf in (H * .36, H * .7):
        b.prism(inset(poly, -.15), zf, zf + 3.6, (M('IFCLouvre', 0x3c4248, .7, .45, ntex='yd_cw_dark_nrm.jpg', nstr=.6), (24, 48)))

def bifc(parent, x=0, y=0, rz=0):
    """IFC Seoul: Three IFC (roof 279 m, 284 m, 55 floors) in the middle, One IFC (184.5 m, 32 floors), Two IFC
    (29 floors), Conrad (196 m, 38 floors); rectangular plates with shallow chamfered corners, prismatic glass; the mall is
    underground: two glass entry pavilions at the ends of the park, joined by an angular 'dragon' skylight that dips below
    the plaza and rises again over the central atrium"""
    n = _node(parent, 'yd_ifc', x, y, rz); rnd = random.Random(2)
    b = B()
    slant_tower(b, chamfer(-70, 30, 58, 44, 4), 284, 10, 'cw_blue', rnd)           # Three IFC
    slant_tower(b, chamfer(5, 75, 50, 38, 3.5), 184.5, 9, 'cw_blue', rnd, -1)     # One IFC
    slant_tower(b, chamfer(75, 40, 48, 36, 3.5), 172, 9, 'cw_blue', rnd)          # Two IFC
    slant_tower(b, chamfer(70, -55, 44, 30, 3.5), 196, 8, 'cw_silver', rnd, -1)   # Conrad
    PV = M('Paving', 0xa9a7a2, 0, .7, tex='paving_col.jpg', ntex='paving_nrm.jpg', nstr=.6)
    GR = M('Grass', 0xffffff, 0, .9, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=.8)
    b.quad_uvm([(-95, -50, .05), (95, -50, .05), (95, 25, .05), (-95, 25, .05)], PV, 4)
    b.quad_uvm([(-60, -40, .09), (60, -40, .09), (60, -24, .09), (-60, -24, .09)], GR, 6)
    b.quad_uvm([(-60, -6, .09), (60, -6, .09), (60, 10, .09), (-60, 10, .09)], GR, 6)
    PG = M('PavilionGlass', 0xa5c0c8, .1, .03, alpha=.35, double=True, emit=0xffe7c8, emit_s=.5); PF = M('PavilionFrame', 0xe3e5e6, .8, .3)
    # dragon skylight along the park: ridge height by x, below 0 it dips under the plaza
    xs = [-82 + 8 * i for i in range(21)]
    hof = lambda xx: 11 * math.cos(xx / 82 * math.pi) ** 2 * (1 if abs(xx) < 30 else 0) + (13 * ((abs(xx) - 52) / 30) if abs(xx) > 52 else 0) - (2.5 if 30 <= abs(xx) <= 52 else 0)
    yc, hw = -15, 8
    for x0, x1 in zip(xs[:-1], xs[1:]):
        h0, h1 = hof(x0), hof(x1)
        if h0 <= .3 and h1 <= .3:
            b.quad_uvm([(x0, yc - hw, .15), (x1, yc - hw, .15), (x1, yc + hw, .15), (x0, yc + hw, .15)], PG, 4); continue
        h0, h1 = max(h0, .3), max(h1, .3)
        w0, w1 = hw * (.6 + .4 * min(1, h0 / 8)), hw * (.6 + .4 * min(1, h1 / 8))
        b.face([(x0, yc - w0, .1), (x1, yc - w1, .1), (x1, yc, h1), (x0, yc, h0)], [(0, 0), (1, 0), (1, 1), (0, 1)], PG)
        b.face([(x1, yc + w1, .1), (x0, yc + w0, .1), (x0, yc, h0), (x1, yc, h1)], [(0, 0), (1, 0), (1, 1), (0, 1)], PG)
        b.beam((x0, yc, h0), (x1, yc, h1), (0, 0, 1), .4, .35, PF)
        for sy, w in ((-1, w0), (1, w0)): b.beam((x0, yc + sy * w, .1), (x0, yc, h0), (0, sy * .7, .7), .3, .3, PF)
    for sx in (-1, 1):    # entry pavilions: faceted glass prisms leaning out over the stairs
        px = sx * 86
        pav = [(px - 8, yc - 11), (px + 8, yc - 11), (px + 8, yc + 11), (px - 8, yc + 11)]
        zt = lambda xx, yy, px=px, sx=sx: 9 + 7 * (sx * (xx - px) + 8) / 16
        prism_top(b, pav, .1, zt, (PG, (4, 4)), cap=PG)
        for (vx, vy) in pav: b.box((vx, vy, zt(vx, vy) / 2), (.45, .45, zt(vx, vy)), PF)
        for zz in (4, 8): b.prism(pav, zz, zz + .3, (PF, (4, 4)))
    b.done('yd_ifc_towers', n)
    text('yd_ifc_sign', 'IFC', 6, (-70, 7.4, 250), SIGNW(), n, .3)
    return n

# ------------------------------------------------------------------ National Assembly
def bassembly(parent, x=0, y=0, rz=0):
    """National Assembly Proceeding Hall: 122 x 81 m granite hall on a 5.44 m stepped base, 24 octagonal columns 32.5 m
    tall (8 across the front), wide flat eaves, copper dome 64 m across at the base, top about 69 m above ground;
    50 m wide grand stair, front lawn and fountain"""
    n = _node(parent, 'yd_assembly', x, y, rz); rnd = random.Random(3)
    ST = M('Granite', 0xd8d3c8, 0, .55, ntex='concrete_nrm.jpg', nstr=.4); STD = M('GraniteDark', 0x9d978c, 0, .6)
    WIN = M('AssemblyWindow', 0x1f2629, .5, .08, coat=.8, emit=0xffe4b8, emit_s=.22)
    b = B()
    LX, LY = 122.0, 81.0; ZB = 5.44; ZC = ZB + 32.5
    for k, (gx, gy, h) in enumerate(((150, 110, 1.8), (142, 102, 3.6), (134, 94, ZB))):     # stepped granite base
        b.box((0, 0, h - .9), (gx, gy, 1.8), ST, sc=3)
    # 50 m grand stair up the front
    for k in range(18):
        b.box((0, -47 - 18 * .9 + k * .9 + .45, (k + 1) * ZB / 18 / 2), (50, .9 + (18 - k) * 0, (k + 1) * ZB / 18), ST, sc=2)
    for sx in (-1, 1): b.box((sx * 26.5, -55, ZB / 2 + .4), (3, 17, ZB + .8), ST, sc=2)
    # hall behind the colonnade, with tall window bays between the columns
    core = rect(0, 0, LX - 14, LY - 14)
    b.prism(core, ZB, ZC, (ST, (8, 8)))
    def bays(a, c, nb, nrm):
        for i in range(nb):
            t = (i + .5) / nb; px, py = a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t
            for zz, hh in ((ZB + 2, 13.5), (ZB + 18, 12.5)):
                b.box((px + nrm[0] * .12, py + nrm[1] * .12, zz + hh / 2), (4.2 if nrm[1] else .3, .3 if nrm[1] else 4.2, hh), WIN, top=False)
    hx, hy = (LX - 14) / 2, (LY - 14) / 2
    bays((-hx, -hy), (hx, -hy), 7, (0, -1)); bays((-hx, hy), (hx, hy), 7, (0, 1))
    bays((-hx, -hy), (-hx, hy), 5, (-1, 0)); bays((hx, -hy), (hx, hy), 5, (1, 0))
    # 24 octagonal columns: 8 on the front and back (corners included), 4 between on each side
    cx_ = [-LX / 2 + 3 + i * (LX - 6) / 7 for i in range(8)]
    cy_ = [-LY / 2 + 3 + i * (LY - 6) / 5 for i in range(1, 5)]
    cols = [(xx, -LY / 2 + 3) for xx in cx_] + [(xx, LY / 2 - 3) for xx in cx_] + [(-LX / 2 + 3, yy) for yy in cy_] + [(LX / 2 - 3, yy) for yy in cy_]
    for (px, py) in cols:
        b.box((px, py, ZB + .6), (4.4, 4.4, 1.2), ST)                     # plinth
        b.cyl((px, py, ZB + 1.2), 1.75, 30.0, ST, 8, top=False, r2=1.6)   # octagonal shaft
        b.box((px, py, ZC - .65), (4.0, 4.0, 1.3), ST)                    # capital block
    # wide flat eaves and attic
    b.box((0, 0, ZC + 1.6), (LX + 8, LY + 8, 3.2), ST, sc=4, mtop=fmat('roof'))
    b.box((0, 0, ZC + .1), (LX + 7.6, LY + 7.6, .2), STD, sc=4)
    b.box((0, 0, ZC + 4.2), (LX - 4, LY - 4, 2.0), STD, sc=4, mtop=fmat('roof'))
    b.cyl((0, 0, ZC + 5.2), 33.5, 2.6, ST, 64)                            # low drum the dome sits on
    b.done('yd_assembly_hall', n)
    zd = ZC + 7.8; Hd = 69.2 - zd
    prof = [(32.0, 0), (31.4, Hd * .18), (29.6, Hd * .36), (26.4, Hd * .54), (21.6, Hd * .7), (15.2, Hd * .84), (8.0, Hd * .94), (0, Hd)]
    lathe('yd_assembly_dome', prof, (0, 0, zd), M('DomeCopper', 0x5f8f7a, .55, .45), n, 64, angle=40, close_bot=False)
    rib = B(); RB = M('DomeSeam', 0x4c7564, .55, .5)
    for i in range(16):   # standing seams of the copper sheets
        a = i / 16 * 2 * math.pi
        for (r0, z0), (r1, z1) in zip(prof[:-2], prof[1:-1]):
            rib.beam((r0 * math.cos(a), r0 * math.sin(a), zd + z0), (r1 * math.cos(a), r1 * math.sin(a), zd + z1),
                     (math.cos(a), math.sin(a), .3), .35, .18, RB)
    rib.done('yd_assembly_dome_seams', n)
    g = B(); GR = M('Grass', 0xffffff, 0, .9, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=.8); PV = M('Paving', 0xa9a7a2, 0, .7, tex='paving_col.jpg', ntex='paving_nrm.jpg', nstr=.6)
    g.quad_uvm([(-200, -260, .03), (200, -260, .03), (200, 160, .03), (-200, 160, .03)], GR, 6)
    g.quad_uvm([(-12, -260, .06), (12, -260, .06), (12, -63, .06), (-12, -63, .06)], PV, 3)
    g.quad_uvm([(-30, -66, .07), (30, -66, .07), (30, -60, .07), (-30, -60, .07)], PV, 3)
    g.cyl((0, -170, 0), 22, .8, ST, 40, top=False); g.cyl((0, -170, .05), 21, .6, M('FountainWater', 0x5a7a86, 0, .05, coat=1), 40)
    g.cyl((0, -170, .6), 2.5, 2.0, ST, 16)
    g.done('yd_assembly_grounds', n)
    for i in range(36):
        a = i / 36 * 2 * math.pi
        tree_real(n, (math.cos(a) * 175 + rnd.uniform(-5, 5), math.sin(a) * 175 * .9 - 40, 0), rnd.uniform(0, 6), 'park', rnd.uniform(.9, 1.2))
    return n

# ------------------------------------------------------------------ KBS
def bkbs(parent, x=0, y=0, rz=0):
    """KBS Yeouido: long main block on a dark glass podium with deep vertical concrete fins, the red-white mast and
    uplink dishes on the roof, a satellite dish farm on the annex, an entrance canopy, a plaza and OB trucks"""
    n = _node(parent, 'yd_kbs', x, y, rz); rnd = random.Random(4)
    _, zm = office(n, 'yd_kbs_main', rect(0, 0, 90, 34), 12, 'stone_beige', rnd, podium=('cw_dark', 2), podium_base='lobby')
    _, za = office(n, 'yd_kbs_annex', rect(80, 60, 56, 30), 16, 'cw_silver', rnd)
    b = B()
    b.box((-30, 0, zm + 9), (14, 14, 18), CONC(), sc=4)              # antenna base on the main roof
    for k in range(4): b.cyl((-30, 0, zm + 18 + k * 14), 2.4 - k * .5, 14, M('MastRedWhite' + str(k % 2), [0xd8d8d6, 0xd3402a][k % 2], .3, .5), 8)
    for k in range(6): b.box((-30, 0, zm + 18 + k * 9), (.4, .4, .4), RED())
    for k, (zz, a) in enumerate(((zm + 30, 0), (zm + 36, 2.1), (zm + 42, 4.2))):      # microwave relay drums on the mast
        b.cyl((-30 + 2.6 * math.cos(a), 2.6 * math.sin(a), zz), .9, .6, PAINTW(), 14)
    for a in range(4):                                                               # guy lines
        aa = a * math.pi / 2 + .785
        b.beam((-30, 0, zm + 60), (-30 + 7 * math.cos(aa), 7 * math.sin(aa), zm + 18), (math.cos(aa + 1.57), math.sin(aa + 1.57), 0), .05, .05, STEEL())
    FIN = M('KBSFin', 0xd9d4c8, 0, .6, tex='concrete_col.jpg')
    z0 = 15.0
    for a, c, eh, nrm, L in _edges(rect(0, 0, 90, 34)):               # deep concrete fins over the beige stone
        rz_ = math.atan2(eh.y, eh.x); nb = int(L / 4.5)
        for k in range(1, nb):
            p = a + eh * (L * k / nb) + nrm * .6
            b.box((p.x, p.y, (z0 + zm) / 2 + .6), (.5, 1.2, zm - z0 + 1.2), FIN, rz=rz_)
        m = (a + c) / 2 + nrm * .7; b.box((m.x, m.y, zm + .6), (L + 1.4, 1.4, 1.2), FIN, rz=rz_)
    # main entrance canopy on the south face of the podium, plaza, flagpoles
    b.box((0, -27, 7.0), (30, 8, .6), M('CanopySteel', 0xb8bcc0, .85, .28), sc=2)
    b.box((0, -27, 6.65), (29, 7.6, .05), LOBBYC())
    for sx in (-1, 1): b.cyl((sx * 13.5, -30.2, 0), .35, 6.7, STEEL(), 12)
    b.box((0, -42, .03), (120, 26, .06), M('PlazaPaving', 0x9d978d, 0, .6, tex='concrete_col.jpg'), sc=6)
    for k in range(5):
        fx = -20 + k * 10; b.cyl((fx, -52, 0), .1, 15, STEEL(), 8)
    b.box((30, -42, 1.0), (6, 2.0, 2.0), M('SignStone', 0x2d2f31, 0, .35))
    b.done('yd_kbs_mast', n)
    for i, (dx, dy) in enumerate(((20, -5), (30, 6))):
        d = lathe(f'yd_kbs_dish{i}', [(0, 0), (3, .6), (5.5, 2.2), (5.6, 2.3)], (dx, dy, zm + 5), PAINTW(), n, 32, close_top=False)
        d.rotation_euler = (math.radians(-35), 0, math.radians(30 + i * 40))
    for i in range(6):                                                    # satellite dish farm on the annex roof
        r = rnd.choice([1.6, 2.2, 2.8]); dx, dy = 62 + (i % 3) * 13, 52 + (i // 3) * 13
        d = lathe(f'yd_kbs_farm{i}', [(0, 0), (r * .55, r * .12), (r, r * .4), (r * 1.02, r * .42)], (dx, dy, za + r * .9 + .4), PAINTW(), n, 24, close_top=False)
        d.rotation_euler = (math.radians(-48), 0, math.radians(200 + rnd.uniform(-10, 10)))
    b2 = B()
    for i in range(6):
        dx, dy = 62 + (i % 3) * 13, 52 + (i // 3) * 13
        b2.box((dx, dy, za + .6), (1.4, 1.4, 1.2), CONC()); b2.cyl((dx, dy, za + 1.2), .25, 1.4, STEEL(), 8)
    for k, (vx, vy, vr) in enumerate(((-38, -40, 0), (-28, -40, 0), (44, -24, 1.57))):
        obvan(b2, vx, vy, vr, rnd)
    b2.done('yd_kbs_yard', n)
    text('yd_kbs_sign', 'KBS', 7, (35, -17.6, zm - 8), M('KBSSign', 0x16408f, 0, .4, emit=0x3f7fff, emit_s=2), n, .3)
    return n

# ------------------------------------------------------------------ LG Twin Towers
def blgtwin(parent, x=0, y=0, rz=0):
    """LG Twin Towers (SOM, 1987): two 143 m, 34-floor towers on long chamfered plates in amber-bronze reflective glass,
    the facade divided on the structural grid (vertical fins on every bay, a darker spandrel band on every floor), a
    four-storey glass atrium between them with a Korean door-lattice pattern in its glass, the second-floor Twin Bridge
    (2024 renovation), a plaza with fountains in front and a low patterned boundary wall"""
    n = _node(parent, 'yd_lgtwin', x, y, rz); rnd = random.Random(6)
    BR = M('LGSpandrel', 0x3b2e24, .85, .3, coat=.6); CAP = M('LGCrown', 0x5a4a3a, .8, .35)
    for i, sx in enumerate((-45, 45)):
        poly = chamfer(sx, 0, 58, 28, 9)
        _, ztop = office(n, f'yd_lgtwin_{"ew"[i]}', poly, 34, 'cw_bronze', rnd, crown='frame')
        b = B()
        for f in range(1, 35):            # proud spandrel band on every floor, the strong horizontal rhythm of the towers
            z = 8.0 + f * 4.0 - .2
            b.prism(inset(poly, -.25), z - .55, z + .25, (BR, (6, 6)))
        b.prism(inset(poly, -.6), ztop - 1.0, ztop + 6.5, (CAP, (6, 6)))      # deep crown band hiding the roof plant
        for (px, py) in poly:                                                   # vertical fins on the chamfer corners
            nrm = Vector((px - sx, py, 0)).normalized(); b.beam((px, py, 8.0), (px, py, ztop + 6.5), nrm, .7, .6, CAP)
        b.done(f'yd_lgtwin_detail_{"ew"[i]}', n)
    b = B(); AG = M('AtriumGlass', 0x9fb4bd, .2, .04, alpha=.4, double=True, emit=0xffe6c4, emit_s=.6); AF = M('AtriumFrame', 0x3a3530, .7, .35)
    LAT = M('AtriumLattice', 0x6b5540, .3, .5)
    at = rect(0, 0, 34, 24)
    b.prism(at, 0, 19, (AG, (4, 4)), cap=AG)
    for i in range(9):
        xx = -17 + i * 34 / 8
        for sy in (-1, 1): b.box((xx, sy * 12, 9.5), (.35, .35, 19), AF)
    for zz in (4.7, 9.5, 14.2, 19): b.prism(inset(at, -.1), zz - .2, zz, (AF, (4, 4)))
    for sy in (-1, 1):                  # lattice (changsal) pattern inside the glass: a fine square grid with diagonal crosses
        for i in range(33):
            xx = -16.5 + i * 33 / 32
            b.box((xx, sy * 11.7, 9.5), (.05, .05, 18.6), LAT, top=False)
        for k in range(37):
            b.box((0, sy * 11.7, .2 + k * .52), (33.4, .05, .05), LAT, top=False)
    b.box((0, 0, 1.2), (20, 12, .4), M('AtriumFloor', 0xd9d3c8, 0, .4))
    # Twin Bridge on the second floor, glazed, from tower to tower through the atrium
    b.box((0, -4, 7.2), (34, 5, .5), M('BridgeSlab', 0xe0dcd4, 0, .4)); b.box((0, -4, 8.7), (34, 5.2, 2.6), CLEAR(), top=False)
    b.box((0, -4, 10.1), (34, 5.4, .3), AF)
    # plaza: paving, two fountains, rock garden, and the low boundary wall with the flower-wall (kkotdam) pattern
    PV = M('Paving', 0xa9a7a2, 0, .7, tex='paving_col.jpg', ntex='paving_nrm.jpg', nstr=.6)
    b.quad_uvm([(-80, -55, .05), (80, -55, .05), (80, -14, .05), (-80, -14, .05)], PV, 4)
    for fx in (-30, 30):
        b.cyl((fx, -34, 0), 7, .6, M('FountainRim', 0xcfc9bd, 0, .5), 32); b.cyl((fx, -34, .05), 6.4, .58, M('FountainWater', 0x5a7a86, 0, .05, coat=1), 32)
        for k in range(5): b.cyl((fx + math.cos(k * 1.26) * 3, -34 + math.sin(k * 1.26) * 3, .6), .12, 1.6 + k % 2, M('Jet', 0xe8f2f6, 0, .1, alpha=.5), 6, r2=.02)
    WALL = M('KkotdamBrick', 0x8a5a44, 0, .8); TILEW = M('KkotdamTile', 0xd8cbb4, 0, .6)
    for k in range(32):
        xx = -78 + k * 5
        b.box((xx + 2.5, -56, .9), (5, .5, 1.8), WALL, sc=1)
        b.box((xx + 2.5, -56.26, 1.0), (1.2, .04, 1.2), TILEW, rz=math.pi / 4 if False else 0)
    for k in range(10):
        b.box((-60 + rnd.uniform(-8, 8), -46 + rnd.uniform(-3, 3), .5), (rnd.uniform(1.5, 3), rnd.uniform(1, 2), rnd.uniform(.6, 1.2)), M('Rock', 0x7d7a72, 0, .9), rz=rnd.uniform(0, 3))
    b.done('yd_lgtwin_atrium', n)
    for sx in (-45, 45):
        text(f'yd_lgtwin_sign{sx}', 'LG', 6, (sx, -14.9, 128), M('LGRed', 0xa50034, 0, .4, emit=0xff2060, emit_s=2), n, .3)
    return n

# ------------------------------------------------------------------ FKI Tower
def bfki(parent, x=0, y=0, rz=0):
    """FKI Tower (245 m, 50 floors): every floor of the facade is folded, the vision glass canted 15 degrees down and the
    photovoltaic spandrel above it canted 30 degrees up to the sun, so the walls ripple in horizontal bands; dark
    corner posts, a rooftop atrium under angled PV panels, a glass podium"""
    n = _node(parent, 'yd_fki', x, y, rz); rnd = random.Random(8)
    b = B()
    W, Dp, FH, NF = 54.0, 40.0, 4.9, 50
    VIS = fmat('cw_dark'); PVM = M('FKIPV', 0x1b2232, .5, .2, coat=.7); POST = M('FKIPost', 0x2b2e32, .7, .35); MUL = M('FKIMullion', 0x8d9399, .8, .3)
    poly = rect(0, 0, W, Dp)
    pod = chamfer(0, 0, W + 24, Dp + 16, 10, round_n=4)
    b.prism(pod, 0, 11, (fmat('shop2'), TILE['shop2']), cap=fmat('roof'))
    rooftop_small(b, pod, 11, rnd)
    lobby(b, poly, 11, 6, rnd)
    hv = FH * math.tan(math.radians(30)) / (math.tan(math.radians(15)) + math.tan(math.radians(30)))
    run = hv * math.tan(math.radians(15))
    tw, th = TILE['cw_dark']
    for i in range(4):
        a, c = poly[i], poly[(i + 1) % 4]; ex, ey = c[0] - a[0], c[1] - a[1]; L = math.hypot(ex, ey)
        nx, ny = ey / L, -ex / L
        A, Cc = (a[0] + ex / L * .8, a[1] + ey / L * .8), (c[0] - ex / L * .8, c[1] - ey / L * .8)
        out = lambda p, d: (p[0] + nx * d, p[1] + ny * d)
        for f in range(4, NF + 1):
            z0 = f * FH - 2.6 if False else 17 + (f - 4) * FH
            if z0 + FH > 246: break
            zm, z1 = z0 + hv, z0 + FH
            a0, c0 = A, Cc; a1, c1 = out(A, run), out(Cc, run)
            b.face([(*a0, z0), (*c0, z0), (*c1, zm), (*a1, zm)], [(0, z0 / th), (L / tw, z0 / th), (L / tw, zm / th), (0, zm / th)], VIS)
            b.face([(*a1, zm), (*c1, zm), (*c0, z1), (*a0, z1)], [(0, 0), (L / 6, 0), (L / 6, 1), (0, 1)], PVM)
            b.face([(*a0, z0), (*a1, zm), (*a0, z1)], [(0, 0), (1, 0), (0, 1)], POST)
            b.face([(*c0, z1), (*c1, zm), (*c0, z0)], [(0, 0), (1, 0), (0, 1)], POST)
            for k in range(1, int(L // 3)):    # mullions on the vision glass
                p = (A[0] + ex / L * k * 3, A[1] + ey / L * k * 3)
                b.beam((*out(p, run * .02), z0 + .05), (*out(p, run * .98), zm - .05), (nx, ny, -run / hv), .12, .12, MUL)
    ztop = 17 + (int((246 - 17) // FH)) * FH
    for (px, py) in poly: b.box((px * .985, py * .985, (11 + ztop) / 2), (1.8, 1.8, ztop - 11), POST, sc=4)
    b.box((0, 0, ztop + .4), (W, Dp, .8), fmat('roof'))
    # rooftop atrium with rows of angled PV
    b.prism(inset(poly, 4), ztop + .8, ztop + 7, (M('FKIAtrium', 0x9fb4bd, .2, .05, alpha=.45, double=True, emit=0xffe6c4, emit_s=.6), (4, 4)))
    for k in range(8):
        yy = -Dp / 2 + 6 + k * (Dp - 12) / 7
        b.face([(-W / 2 + 4, yy - 1.6, ztop + 7), (W / 2 - 4, yy - 1.6, ztop + 7), (W / 2 - 4, yy + 1.6, ztop + 8.8), (-W / 2 + 4, yy + 1.6, ztop + 8.8)],
               [(0, 0), (8, 0), (8, 1), (0, 1)], PVM)
    b.cyl((0, 0, ztop + 9), .5, 6, STEEL(), 8); b.box((0, 0, ztop + 15.3), (.5, .5, .5), RED())
    b.done('yd_fki_body', n)
    text('yd_fki_sign', 'FKI', 5, (0, -Dp / 2 - run - .4, ztop - 20), SIGNW(), n, .3)
    return n

# ------------------------------------------------------------------ Full Gospel Church
def bgospel(parent, x=0, y=0, rz=0):
    n = _node(parent, 'yd_gospel', x, y, rz); rnd = random.Random(9)
    WH = M('ChurchWhite', 0xece9e1, 0, .55)
    b = B()
    b.cyl((0, 0, 0), 46, 22, WH, 48, top=False)
    SL = M('ChurchSlit', 0x26323a, .4, .08, coat=.8, emit=0xffe2b0, emit_s=.4)
    for i in range(24):     # buttress ribs round the sanctuary, a tall slit window between each pair
        a = i / 24 * 2 * math.pi; b.box((46.5 * math.cos(a), 46.5 * math.sin(a), 11), (1.6, 1.6, 22), WH, rz=a)
        a2 = a + math.pi / 24
        b.box((46.05 * math.cos(a2), 46.05 * math.sin(a2), 12.5), (.12, 2.2, 15), SL, rz=a2)
        b.box((46.3 * math.cos(a2), 46.3 * math.sin(a2), 4.6), (.5, 3.4, .3), WH, rz=a2)          # sill
    b.prism([(46.9 * math.cos(k * math.pi / 24), 46.9 * math.sin(k * math.pi / 24)) for k in range(48)], 20.5, 22.4, (WH, (6, 6)))   # cornice ring
    b.prism([(46.6 * math.cos(k * math.pi / 24), 46.6 * math.sin(k * math.pi / 24)) for k in range(48)], 0, 1.2, (M('ChurchBase', 0x9e9a92, 0, .6), (4, 4)))
    # entrance portico facing the plaza (-y): eight columns under a flat canopy, glass doors behind, steps
    for k in range(8):
        xx = -17.5 + k * 5
        b.cyl((xx, -52, 0), .8, 13, WH, 16, top=False)
    b.box((0, -51, 13.8), (42, 10, 1.6), WH, sc=3)
    b.box((0, -45.6, 6.5), (36, .3, 12), M('ChurchDoors', 0x3a4048, .5, .1, coat=.8, emit=0xffe2b0, emit_s=.5))
    for k in range(4): b.box((0, -57.5 + k * .9, .2 + k * .2), (40, 1.0, .4 + k * .4), M('ChurchStep', 0xcfc9be, 0, .55), sc=2)
    # plaza in front
    b.quad_uvm([(-60, -110, .04), (60, -110, .04), (60, -58, .04), (-60, -58, .04)], M('Paving', 0xa9a7a2, 0, .7, tex='paving_col.jpg', ntex='paving_nrm.jpg', nstr=.6), 4)
    b.done('yd_gospel_drum', n)
    lathe('yd_gospel_roof', [(47, 0), (44, 4), (36, 9), (24, 12.5), (10, 14), (0, 14.3)], (0, 0, 22), M('ChurchRoof', 0x8d9497, .4, .45), n, 64, close_bot=False)
    r = B(); SEAM = M('ChurchRoofSeam', 0x737a7e, .5, .45)
    prof = [(47, 0), (44, 4), (36, 9), (24, 12.5), (10, 14)]
    for i in range(48):          # standing seams of the metal roof
        a = i / 48 * 2 * math.pi
        for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]):
            r.beam((r0 * math.cos(a), r0 * math.sin(a), 22 + z0), (r1 * math.cos(a), r1 * math.sin(a), 22 + z1), (math.cos(a), math.sin(a), .5), .18, .12, SEAM)
    r.cyl((0, 0, 22 + 14), 3.5, 2.2, WH, 24)            # lantern on the crown with a cross
    r.box((0, 0, 22 + 16.2 + 3), (.5, .5, 6), WH); r.box((0, 0, 22 + 16.2 + 4.2), (2.8, .5, .5), WH)
    r.done('yd_gospel_roof_seams', n)
    c = B()
    c.box((60, -30, 25), (8, 8, 50), WH, sc=4, mtop=fmat('roof'))
    c.box((60, -34.1, 44), (1.2, .3, 10), M('CrossRed', 0xe02020, 0, .4, emit=0xff2020, emit_s=4))
    c.box((60, -34.1, 46), (5, .3, 1.2), M('CrossRed', 0xe02020, 0, .4, emit=0xff2020, emit_s=4))
    c.done('yd_gospel_tower', n)
    office(n, 'yd_gospel_hall', rect(-75, 40, 60, 30), 9, 'stone_beige', rnd)
    return n

# ------------------------------------------------------------------ KRX (Korea Exchange)
def ell(b, c, r, m, n=12, rings=8, tilt=0.0):
    """ellipsoid with radii r=(rx, ry, rz), pitched by tilt (radians, nose down when > 0) about the y axis"""
    cx, cy, cz = c; rx, ry, rz_ = r; ct, st = math.cos(tilt), math.sin(tilt); rows = []
    for i in range(rings + 1):
        th = math.pi * i / rings; row = []
        for j in range(n):
            ph = 2 * math.pi * j / n
            x, y, z = rx * math.sin(th) * math.cos(ph), ry * math.sin(th) * math.sin(ph), rz_ * math.cos(th)
            row.append((cx + x * ct + z * st, cy + y, cz - x * st + z * ct))
        rows.append(row)
    for i in range(rings):
        for j in range(n):
            q = [rows[i][j], rows[i + 1][j], rows[i + 1][(j + 1) % n], rows[i][(j + 1) % n]]
            b.face(q, [(j / n, i / rings), (j / n, (i + 1) / rings), ((j + 1) / n, (i + 1) / rings), ((j + 1) / n, i / rings)], m)

def bull_bear(b, cx, cy, z0, rz=0.0, bs=None):
    """stylised bronze bull and bear squaring off on one granite plinth (the pair KRX moved out to its forecourt in 2022)"""
    BR = M('Bronze', 0x3f2a18, .92, .34); GR = M('PlinthGranite', 0x3a3a3c, 0, .28)
    b.box((cx, cy, z0 + .45), (9.0, 3.6, .9), GR, rz=rz, sc=2)
    b = bs or b                                 # the bronze goes in its own (smooth shaded) mesh when given
    cr, sr = math.cos(rz), math.sin(rz); side = (sr, -cr, 0)
    W = lambda x, y, z: (cx + x * cr - y * sr, cy + x * sr + y * cr, z0 + .9 + z)
    E = lambda c, r, t=0.0: ell(b, W(*c), r, BR, 18, 12, tilt=t)
    ox = -2.3                                   # bull, facing +x, head low in a charge
    E((ox, 0, 1.25), (1.45, .7, .7))
    E((ox + .8, 0, 1.45), (.85, .76, .82), -.15)                 # shoulder hump
    E((ox - .95, 0, 1.25), (.6, .66, .66))                       # haunches
    E((ox + 1.5, 0, 1.12), (.55, .5, .55), .4)                   # neck
    E((ox + 2.0, 0, .9), (.55, .38, .42), .7)                    # lowered head
    E((ox + 2.33, 0, .55), (.22, .26, .2))                       # muzzle
    for sy in (-1, 1):
        h0 = Vector(W(ox + 2.05, sy * .3, 1.2)); h1 = Vector(W(ox + 2.2, sy * .8, 1.45)); h2 = Vector(W(ox + 2.65, sy * .78, 1.75))
        b.beam(h0, h1, (0, 0, 1), .16, .16, BR); b.beam(h1, h2, (0, 0, 1), .11, .11, BR)
    for lx, ly, lean, w in ((ox + .95, .38, .45, .42), (ox + .95, -.38, .05, .42), (ox - 1.0, .36, -.35, .46), (ox - 1.0, -.36, -.05, .46)):
        b.beam(Vector(W(lx, ly, .9)), Vector(W(lx + lean, ly, 0)), side, w, w, BR)
        E((lx + lean, ly, .1), (.24, .22, .12))                   # hoof
    b.beam(Vector(W(ox - 1.4, 0, 1.6)), Vector(W(ox - 2.0, 0, 2.05)), side, .1, .1, BR)       # tail flicked up
    E((ox - 2.05, 0, 2.1), (.12, .1, .16))
    ox = 2.4                                    # bear, facing -x, hunched and heavy
    E((ox, 0, 1.05), (1.3, .82, .82), -.12)
    E((ox + .7, 0, 1.0), (.75, .8, .78))
    E((ox - 1.1, 0, .85), (.5, .44, .42), -.25)                  # head, low
    E((ox - 1.55, 0, .76), (.24, .2, .18))                       # snout
    for sy in (-1, 1): E((ox - .98, sy * .33, 1.22), (.11, .07, .13))   # ears
    for lx, ly in ((ox - .7, .45), (ox - .7, -.45), (ox + .85, .48), (ox + .85, -.48)):
        b.cyl(W(lx, ly, 0), .34, .62, BR, 12, r2=.3)

def obvan(b, x, y, rz, rnd):
    """broadcast OB truck: cab, white box body with a blue stripe, a folded uplink dish and a mast on the roof"""
    WH = M('VanWhite', 0xeceeef, .2, .35, coat=.8); BL = M('VanBlue', 0x16408f, .1, .35, coat=.8)
    cr, sr = math.cos(rz), math.sin(rz); W = lambda u, v, z: (x + u * cr - v * sr, y + u * sr + v * cr, z)
    b.box(W(-1.4, 0, 1.95), (7.6, 2.5, 3.2), WH, rz=rz)
    b.box(W(-1.4, 0, 1.4), (7.62, 2.52, .35), BL, rz=rz)
    b.box(W(3.4, 0, 1.45), (2.0, 2.4, 2.2), WH, rz=rz)
    GL = M('CarGlass', 0x151a1f, 0, .05, coat=1)
    b.box(W(4.35, 0, 2.0), (.12, 2.2, .9), GL, rz=rz)                                     # windscreen
    for v in (-1.22, 1.22): b.box(W(3.55, v, 2.05), (1.2, .06, .75), GL, rz=rz)          # cab side windows
    b.box(W(4.42, 0, .75), (.16, 2.45, .45), DARKM(), rz=rz)                              # bumper
    b.box(W(4.42, 0, 1.25), (.06, 1.6, .4), M('Grille', 0x2a2d31, .6, .4), rz=rz)
    for v in (-.95, .95):
        b.box(W(4.44, v, 1.25), (.05, .35, .2), M('HeadL', 0xffffff, 0, .3, emit=0xfff4e0, emit_s=6), rz=rz)
        b.box(W(4.1, v * 1.35, 2.35), (.1, .25, .35), DARKM(), rz=rz)                     # mirrors
    b.box(W(-5.22, 0, 1.6), (.04, 2.2, 2.4), M('VanDoor', 0xdfe2e4, .2, .4), rz=rz)       # rear doors
    for v in (-1.26, 1.26): b.box(W(-1.4, v, 2.6), (5.5, .04, .5), M('VanLogo', 0x2a5fb0, 0, .4, emit=0x3f7fff, emit_s=.6), rz=rz)
    for u in (3.6, -.4, -3.4):
        for v in (-1.1, 1.1): b.box(W(u, v, .5), (1.0, .35, 1.0), M('Tyre', 0x18181a, 0, .8), rz=rz)
    d = Vector(W(-2.4, 0, 3.75)); b.cyl(tuple(d), 1.3, .25, PAINTW(), 16, r2=1.0)
    b.cyl(W(.8, 0, 3.55), .12, 2.8 + rnd.uniform(0, 3), STEEL(), 8)

def bkrx(parent, x=0, y=0, rz=0):
    """Korea Exchange: the renovated envelope in large amber limestone-look porcelain panels over a glass base,
    vertical panel fins, floor bands and a crown, and the forecourt with the bull and bear and flags"""
    n = _node(parent, 'yd_krx', x, y, rz); rnd = random.Random(10)
    _, zt = office(n, 'yd_krx_main', rect(0, 0, 64, 36), 22, 'stone_amber', rnd, podium=('cw_dark', 1), podium_base='lobby')
    text('yd_krx_sign', 'KRX', 4, (0, -24.2, 12), SIGNW(), n, .2)
    b = B(); STN = M('KRXPanel', 0xc9a36a, 0, .45, tex='concrete_col.jpg'); z0 = 10.5
    for a, c, eh, nrm, L in _edges(rect(0, 0, 64, 36)):
        rz_ = math.atan2(eh.y, eh.x); nb = int(L / 3.2)
        for k in range(1, nb):
            p = a + eh * (L * k / nb) + nrm * .45
            b.box((p.x, p.y, (z0 + zt) / 2), (.35, .9, zt - z0), STN, rz=rz_)
        for zb in [z0 + 16 * i for i in range(1, int((zt - z0) / 16) + 1)] + [zt - 2]:
            m = (a + c) / 2 + nrm * .5; b.box((m.x, m.y, zb), (L + 1.2, 1.0, .7), STN, rz=rz_)
        m = (a + c) / 2 + nrm * .35; b.box((m.x, m.y, zt + 1.8), (L + .8, .7, 3.6), STN, rz=rz_)   # crown parapet
    b.box((0, -36, .03), (92, 22, .06), M('PlazaPaving', 0x9d978d, 0, .6, tex='concrete_col.jpg'), sc=6)
    bs = B(); bull_bear(b, 0, -38, 0, bs=bs)
    o = bs.done('yd_krx_bull_bear', n)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002); bm.to_mesh(o.data); bm.free()
    for pg in o.data.polygons: pg.use_smooth = True
    for k in range(3):                                                         # flags
        fx = -34 + k * 4; b.cyl((fx, -44, 0), .1, 14, STEEL(), 8)
        col = [0xffffff, 0x16408f, 0xd3402a][k]; b.box((fx + 1.2, -44, 12.8), (2.2, .03, 1.5), M(f'Flag{col:06x}', col, 0, .7, double=True))
    for sx in (-1, 1):                                                         # planters along the forecourt
        for k in range(4):
            px = sx * (18 + k * 6); b.box((px, -44, .45), (3.6, 1.4, .9), M('PlanterGranite', 0x5d5c59, 0, .4), sc=2)
            b.box((px, -44, 1.05), (3.2, 1.0, .5), M('Hedge', 0x3f5a2e, 0, .9, tex='grass_col.jpg'), sc=2)
    b.done('yd_krx_detail', n)
    return n

LANDMARKS = {'ka_yd_63': b63, 'ka_yd_parc1': bparc1, 'ka_yd_ifc': bifc, 'ka_yd_assembly': bassembly, 'ka_yd_kbs': bkbs,
             'ka_yd_lgtwin': blgtwin, 'ka_yd_fki': bfki, 'ka_yd_gospel': bgospel, 'ka_yd_krx': bkrx}

def _solo(f):
    def g(rt):
        reset_protos(); f(rt, 0, 0, 0); rest(0)
    return g
ASSETS = {k: _solo(f) for k, f in LANDMARKS.items()}
if __name__ == '__main__': run(ASSETS)
