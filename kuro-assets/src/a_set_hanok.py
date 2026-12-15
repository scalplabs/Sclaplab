"""Set H6: chaebol family's traditional head house 'KURO BONGA' (original design), walk-in, made for drama scenes, at dusk.
A walled hanok compound: a tall soseul gate with a black sedan waiting in the lane outside; a pale gravel courtyard with
granite paving stones, stone lanterns and pines; the sarangchae (head of the family's wing) on the left with a study
(writing desk, baduk board, book shelves, a calligraphy scroll); a square lotus pond with a round pine island, koi and a
pavilion over the water on the right; and the anchae (main house) on a granite platform at the back: a 7-bay hall with a
wide open daecheong maru in the middle, set for an ancestral rite (an 8-panel peony folding screen, the rite table with
fruit towers, rice, jeon and fish, brass candlesticks, an incense table) with the family in hanbok kneeling to bow; the
anbang on the left (glossy ondol floor, a mother-of-pearl wardrobe, the grandmother at a low tea table, a paper lamp) and
a second room on the right. Paper doors glow at dusk; stone-terraced flower beds, a jar terrace and bamboo behind.
Clips: 'illuminate', 'open' (gate leaves, the lift-up doors between maru and rooms, wardrobe doors), 'bow' (family bows,
6 s loop), 'flicker' (candles), 'smoke' (incense), 'sway' (lanterns, bamboo), 'swim' (koi, 20 s loop), 'flythrough'
(40 s: the lane -> gate opens -> courtyard -> pond and pavilion -> sarangchae -> up onto the maru behind the bowing
family -> the doors open -> into the anbang with the grandmother and the wardrobe).
Props also exported alone: ka_soseul_gate ('open'), ka_jesa_table ('flicker', 'smoke'), ka_peony_screen,
ka_najeon_wardrobe ('open'), ka_jeol_bow ('bow'), ka_pond_pavilion ('swim'), ka_giwa_wall, ka_sarang_desk,
ka_hanok_main_hall ('open'), ka_hanji_lamp.
run: python3 a_set_hanok.py [name ...]"""
from lm_common import *
from a_set_orbital import gen_boxes, aabb
from a_lm_palace import paljak, eave_details, roof_ridges, door_leaf, lattice_panel, cheongsa_lantern, GIWA, RIDGE, PLASTER, GRAN, GRAN2

U = math.pi / 2
GO = 2.0
WOOD = lambda: mat('HkWood', 0x6f4a2c, 0, .62, ntex='wood_pine_nrm.jpg', nstr=.4)
WOODD = lambda: mat('HkWoodDark', 0x3e2a1c, 0, .7, ntex='wood_dark_nrm.jpg', nstr=.4)
MARU = lambda: mat('HkMaru', 0x9a6c42, 0, .32, coat=.35, ntex='wood_oak_nrm.jpg', nstr=.3)
MARUL = lambda: mat('HkMaruLine', 0x5a3c24, 0, .5)
UNDER = lambda: mat('HkRafterWood', 0x8a6646, 0, .75, double=True)
PLAST = lambda: mat('HkPlaster', 0xece4d3, 0, .85, ntex='stucco_white_nrm.jpg', nstr=.5)
ONDOL = lambda: mat('HkOndol', 0xc68e3c, 0, .22, coat=.7)
CEIL = lambda: mat('HkCeilPaper', 0xf3ecdc, 0, .85)
LACQ = lambda: mat('HkLacquer', 0x15100d, 0, .14, coat=1.0)
LACQR = lambda: mat('HkLacquerRed', 0x5a1a12, 0, .2, coat=.9)
NACRE = lambda: mat('HkNacre', 0xe2ebf0, .55, .12, coat=1.0)
BRASSH = lambda: mat('HkBrass', 0xc9a14a, 1, .28)
HANJI = lambda: mat('HkHanji', 0xf2e9d4, 0, .85)
PAPERG = lambda: mat('HkPaperGlow', 0xf6e2b8, 0, .8, emit=0xffc988, emit_s=2.2)
LAMPG = lambda: mat('HkLampGlow', 0xfff0d0, 0, .8, emit=0xffcc88, emit_s=9)
FLAME = lambda: M_glow('HkFlame', 0xffb050, 28)
GRAVEL = lambda: mat('HkGravel', 0xd9d2c2, 0, .92, ntex='sand_nrm.jpg', nstr=.7)
PAVE = lambda: mat('HkPaving', 0xb9b2a4, 0, .8, ntex='stone_gray_nrm.jpg', nstr=.8)
STONEW = lambda: mat('HkStoneWall', 0xffffff, 0, .9, tex='stone_gray_col.jpg', ntex='stone_gray_nrm.jpg', nstr=1.0)
SKIN = lambda: mat('HkSkin', 0xe0b494, 0, .55)
HAIR = lambda: mat('HkHair', 0x16120f, 0, .6)
PORC = lambda: mat('HkPorcelain', 0xf4f1ea, 0, .15, coat=.8)
CELADON = lambda: mat('HkCeladon', 0x8fb4a0, 0, .12, coat=.9)

# ------------------------------------------------------------------ hall (anchae / sarangchae) builder
def panel(name, parent, L, FZ, CH, kind, glow=None, window=False):
    """wall infill between two columns in local x [0, L], plane at y=0, outside = -y"""
    obs = []
    if kind == 'doors':
        obs.append(box(f'{name}_sill', (L, .18, .12), (L / 2, 0, FZ + .06), WOOD(), parent))
        obs.append(box(f'{name}_tr', (L, .12, CH - FZ - 2.22), (L / 2, 0, FZ + 2.22 + (CH - FZ - 2.22) / 2), PLAST(), parent))
        obs.append(box(f'{name}_head', (L, .16, .08), (L / 2, 0, FZ + 2.26), WOOD(), parent))
        w = (L - .24) / 2
        for k, (hx, ww) in enumerate(((.12, w), (L - .12, -w))):
            lf = door_leaf(f'{name}_lf{k}', parent, ww, 2.1, hx, glow); lf.location.z = FZ + .12
    elif kind == 'plaster':
        obs.append(box(f'{name}_base', (L, .16, .22), (L / 2, 0, FZ + .11), WOOD(), parent))
        obs.append(box(f'{name}_pl', (L - .02, .12, CH - FZ - .22), (L / 2, 0, FZ + .22 + (CH - FZ - .22) / 2), PLAST(), parent))
        obs.append(box(f'{name}_mid', (L, .16, .1), (L / 2, 0, FZ + 1.05), WOOD(), parent))
        if L > 1.6: obs.append(box(f'{name}_post', (.1, .16, CH - FZ), (L / 2, 0, FZ + (CH - FZ) / 2), WOOD(), parent))
        if window:
            wn = node(f'{name}_win', parent, (L / 2 - .45, -.09, FZ + 1.2))
            wo = []; lattice_panel(f'{name}_wl', wn, .9, .8, wo, nx=4, ny=4, frame=.06); join(f'{name}_wframe', wo, wn)
            box(f'{name}_wpaper', (.8, .01, .5), (.45, .03, .5), HANJI(), wn)
            if glow is not None: box(f'{name}_wglow', (.78, .01, .48), (.45, .045, .5), PAPERG(), glow_on(node(f'{name}_wg', wn), glow))
    if obs: join(f'{name}_fixed', obs, parent)

def hall(name, parent, loc, rz, nb, bx, by, maru, t0, rooms_glow=True, s=.62, ox=1.5, oy=1.75, partitions=()):
    """hanok hall: nb bays (bx) long, 2 bays (by) deep, front faces local -y. maru = set of open bay indices.
    Returns (node, FZ, CH, {partition_x: [leaves]})"""
    hn = node(name, parent, loc, (0, 0, rz))
    W, D = nb * bx, 2 * by
    GZ, FZ = .75, 1.3; CH = FZ + 2.55
    box(f'{name}_gidan', (W + 2.0, D + 2.4, GZ), (0, -.2, GZ / 2), GRAN(), hn, bev=.04)
    for k, (dy, h) in enumerate(((1.575, GZ * 2 / 3), (1.925, GZ / 3))):
        box(f'{name}_step{k}', (2.4, .35, h), (0, -D / 2 - dy, h / 2), GRAN2(), hn, bev=.02)
    box(f'{name}_shoe_stone', (1.1, .45, .32), (0, -D / 2 - 1.15, GZ + .16), GRAN2(), hn, bev=.05)
    box(f'{name}_underfloor', (W + .1, D + .7, FZ - GZ - .05), (0, -.3, GZ + (FZ - GZ - .05) / 2), WOODD(), hn)
    # toenmaru (front veranda)
    box(f'{name}_toenmaru', (W + .2, .92, .06), (0, -D / 2 - .46, FZ - .03), MARU(), hn)
    tl = [aabb((.012, .9, .008), (x, -D / 2 - .46, FZ + .002)) for x in [-W / 2 + .3 * i for i in range(int(W / .3) + 1)]]
    gen_boxes(f'{name}_toen_lines', tl, MARUL(), hn)
    xs = [-W / 2 + i * bx for i in range(nb + 1)]
    pb = []
    for x in xs:
        pb.append(aabb((.16, .16, FZ - GZ - .06), (x, -D / 2 - .82, GZ + (FZ - GZ - .06) / 2)))
        cyl(f'{name}_tbase{x:.1f}', .14, .08, (x, -D / 2 - .82, GZ), GRAN2(), hn, 10)
    gen_boxes(f'{name}_toen_posts', pb, WOOD(), hn)
    # floors: maru planks / ondol rooms
    for i in range(nb):
        x0 = xs[i]
        if i in maru:
            box(f'{name}_maru{i}', (bx, D, .05), (x0 + bx / 2, 0, FZ - .025), MARU(), hn)
            ln = [aabb((.05, D, .01), (x0 + bx * k / 4, 0, FZ + .003)) for k in range(5)]
            ln += [aabb((bx / 4 - .05, .012, .006), (x0 + bx * (k + .5) / 4, -D / 2 + j * .22, FZ + .002)) for k in range(4) for j in range(1, int(D / .22))]
            gen_boxes(f'{name}_maru_lines{i}', ln, MARUL(), hn)
        else:
            box(f'{name}_ondol{i}', (bx, D, .05), (x0 + bx / 2, 0, FZ - .025), ONDOL(), hn)
            box(f'{name}_ceil{i}', (bx, D, .04), (x0 + bx / 2, 0, CH + .02), CEIL(), hn)
    # columns, plates, cross beams, ridge posts
    cols = [(x, y) for x in xs for y in (-D / 2, D / 2)] + [(x, 0.0) for x in (xs[0], xs[-1])]
    gen_boxes(f'{name}_cols', [aabb((.24, .24, CH - FZ + .3), (x, y, FZ + (CH - FZ + .3) / 2)) for x, y in cols], WOOD(), hn)
    gen_boxes(f'{name}_plates', [aabb((W + .36, .26, .3), (0, y, CH + .15)) for y in (-D / 2, D / 2)] +
              [aabb((.26, D, .3), (x, 0, CH + .15)) for x in (xs[0], xs[-1])], WOOD(), hn)
    for x in xs[1:-1]:
        cyl(f'{name}_beam{x:.1f}', .19, D + .3, (x, -D / 2 - .15, CH + .42), WOOD(), hn, 14, rot=(-U, 0, 0))
    # roof
    sn = node(f'{name}_rf', hn); sn.scale = (s, s, s)
    A, B = (W / 2 + ox) / s, (D / 2 + oy) / s
    He = (CH - .05) / s; H = He + 3.3 / s
    rf, zf, xr, zg = paljak(f'{name}_roof', sn, A, B, H, He, tg=.4, sag=1.4, lift=1.0)
    zw = lambda x, y: s * zf(x / s, y / s) - .3 * s
    ev = eave_details(f'{name}_eave', sn, A, B, zf)
    ev.data.materials[0] = WOOD()
    roof_ridges(f'{name}_rr', sn, A, B, H, zf, xr, zg, .4, figures=False)
    Aw, Bw = A * s, B * s
    # roof underside (visible under eaves and inside the maru)
    nxs, nys = 48, 24
    vs = [(-Aw + 2 * Aw * i / nxs, -Bw + 2 * Bw * j / nys) for i in range(nxs + 1) for j in range(nys + 1)]
    verts = [(x, y, zw(x, y) - .015) for x, y in vs]
    faces = [(i * (nys + 1) + j, i * (nys + 1) + j + 1, (i + 1) * (nys + 1) + j + 1, (i + 1) * (nys + 1) + j) for i in range(nxs) for j in range(nys)]
    mesh_obj(f'{name}_underside', verts, faces, UNDER(), hn)
    raf = []
    def rafter(p0, p1, n=6):
        pts = []
        for k in range(n + 1):
            t = k / n; x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t
            pts.append(Vector((x, y, zw(x, y) - .07)))
        raf.append(tube(f'{name}_raf{len(raf)}', pts, .055, WOOD(), hn, 6))
    x = -W / 2 - .3
    while x <= W / 2 + .3:
        for sy in (-1, 1): rafter((x, sy * D / 2), (x, sy * (Bw - .25)))
        x += .34
    y = -D / 2
    while y <= D / 2:
        for sx in (-1, 1): rafter((sx * W / 2, y), (sx * (Aw - .25), y))
        y += .34
    mx = [xs[i] + bx / 2 for i in maru]
    if mx:
        x = min(mx) - bx / 2 + .17
        while x < max(mx) + bx / 2:
            rafter((x, -D / 2), (x, 0), 4); rafter((x, D / 2), (x, 0), 4); x += .34
    join(f'{name}_rafters', raf, hn)
    for k, y in enumerate((-D / 4, 0, D / 4)):
        cyl(f'{name}_purlin{k}', .15 if y else .2, W + .5, (-W / 2 - .25, y, zw(0, y) - .3), WOOD(), hn, 12, rot=(0, U, 0))
    for x in xs[1:-1]:
        for y in (-D / 4, 0, D / 4):
            z1 = zw(0, y) - .38
            if z1 > CH + .62: box(f'{name}_dongjari{x:.1f}{y:.1f}', (.2, .2, z1 - CH - .6), (x, y, CH + .6 + (z1 - CH - .6) / 2), WOOD(), hn)
    # plaster infill between the plates and the roof underside along the walls
    def strip(tag, pts):
        vv, ff = [], []
        for k, (x, y) in enumerate(pts):
            top = max(CH + .32, zw(x, y) - .04)
            vv += [(x, y, CH + .3), (x, y, top)]
            if k: ff.append((2 * k - 2, 2 * k, 2 * k + 1, 2 * k - 1))
        mesh_obj(f'{name}_infill{tag}', vv, ff, PLAST(), hn)
    for sy in (-1, 1): strip(f'y{sy}', [(-W / 2 + W * i / 40, sy * D / 2) for i in range(41)])
    for sx in (-1, 1): strip(f'x{sx}', [(sx * W / 2, -D / 2 + D * i / 16) for i in range(17)])
    # walls: front doors (rooms) / open (maru); back: lattice doors behind the maru, plaster with windows behind rooms
    gk = 0
    for i in range(nb):
        x0 = xs[i]
        if i not in maru:
            n = node(f'{name}_fw{i}', hn, (x0 + .12, -D / 2, 0)); panel(f'{name}_fw{i}', n, bx - .24, FZ, CH, 'doors', t0 + .15 * gk if rooms_glow else None); gk += 1
            n = node(f'{name}_bw{i}', hn, (x0 + bx - .12, D / 2, 0), (0, 0, math.pi)); panel(f'{name}_bw{i}', n, bx - .24, FZ, CH, 'plaster', t0 + .15 * gk if rooms_glow else None, window=True); gk += 1
        else:
            n = node(f'{name}_bw{i}', hn, (x0 + bx - .12, D / 2, 0), (0, 0, math.pi)); panel(f'{name}_bw{i}', n, bx - .24, FZ, CH, 'doors', None)
    for j in range(2):
        n = node(f'{name}_sw0{j}', hn, (-W / 2, D / 2 - j * by - .12, 0), (0, 0, -U)); panel(f'{name}_sw0{j}', n, by - .24, FZ, CH, 'plaster', t0 + .1 if rooms_glow and 0 not in maru else None, window=(j == 0))
        n = node(f'{name}_sw1{j}', hn, (W / 2, -D / 2 + j * by + .12, 0), (0, 0, U)); panel(f'{name}_sw1{j}', n, by - .24, FZ, CH, 'plaster', t0 + .2 if rooms_glow and nb - 1 not in maru else None, window=(j == 1))
    # lift-up doors between the maru and the rooms (4 leaves over the hall depth), open towards the maru
    leaves = {}
    for px, side in partitions:
        if side < 0: pn = node(f'{name}_part{px:.1f}', hn, (px, -D / 2, 0), (0, 0, U))
        else: pn = node(f'{name}_part{px:.1f}', hn, (px, D / 2, 0), (0, 0, -U))
        box(f'{name}_part_head{px:.1f}', (D, .14, CH - FZ - 2.22), (D / 2, 0, FZ + 2.22 + (CH - FZ - 2.22) / 2), PLAST(), pn)
        w = (D / 2 - .24) / 2; lv = []
        for k, (hx, ww) in enumerate(((.12, w), (D / 2, -w), (D / 2, w), (D - .12, -w))):
            hx2 = hx if k in (0, 3) else (D / 2 - .01 if k == 1 else D / 2 + .01)
            lf = door_leaf(f'{name}_pl{px:.1f}{k}', pn, ww, 2.1, hx2, t0 + .3 if rooms_glow else None); lf.location.z = FZ + .12
            lv.append((lf, -1.5 if ww > 0 else 1.5))
        leaves[px] = lv
    return hn, FZ, CH, leaves

def open_leaves(lv, t0, t1, extra_clip=None, tt=None):
    for lf, a in lv:
        clip(lf, 'open', 'rotation_euler', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t1, (0, 0, a))])
        if extra_clip: clip(lf, extra_clip, 'rotation_euler', [(0, (0, 0, 0)), (tt[0], (0, 0, 0)), (tt[1], (0, 0, a)), (tt[2], (0, 0, a))])

# ------------------------------------------------------------------ props
def hanji_lamp(rt, t0=.3, h=.62):
    """square paper floor lamp on a wooden base (glows)"""
    box('hl_base', (.3, .3, .05), (0, 0, .025), WOODD(), rt)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'hl_post{sx}{sy}', (.025, .025, h), (sx * .12, sy * .12, .05 + h / 2), WOODD(), rt)
    for z in (.05, .05 + h): box(f'hl_ring{z:.2f}', (.27, .27, .025), (0, 0, z), WOODD(), rt)
    box('hl_paper', (.23, .23, h - .04), (0, 0, .07 + (h - .04) / 2), HANJI(), rt)
    g = glow_on(node('hl_g', rt, (0, 0, .07 + h / 2)), t0)
    box('hl_glow', (.22, .22, h - .06), (0, 0, 0), LAMPG(), g)
def lamp_prop(rt): hanji_lamp(rt, .3); finish(1.0)

def peony_screen(rt, panels=8, pw=.6, ph=1.8, seed=4):
    """folding screen of peonies on cream silk, zigzag, faces -y, centred on x"""
    rnd = random.Random(seed); W = panels * pw
    silk = mat('HkSilk', 0xeee2c4, 0, .7); band = mat('HkBrocade', 0x2c3f6a, 0, .6)
    pinks = [mat('HkPeonyPink', 0xe07a98, 0, .55), mat('HkPeonyRed', 0xb02a3a, 0, .55), mat('HkPeonyWhite', 0xf3ece6, 0, .55)]
    leaf = mat('HkPeonyLeaf', 0x4f7a3a, 0, .6); stem = mat('HkPeonyStem', 0x5a4030, 0, .7); rock = mat('HkScreenRock', 0x6f7a86, 0, .8)
    for i in range(panels):
        a = .22 if i % 2 else -.22
        pn = node(f'ps_panel{i}', rt, (-W / 2 + (i + .5) * pw, 0, 0), (0, 0, a))
        obs = [box(f'ps_ft{i}', (pw, .035, .05), (0, 0, ph - .025), LACQ(), pn), box(f'ps_fb{i}', (pw, .035, .08), (0, 0, .04), LACQ(), pn)]
        for sx in (-1, 1): obs.append(box(f'ps_fs{i}{sx}', (.035, .035, ph), (sx * (pw / 2 - .0175), 0, ph / 2), LACQ(), pn))
        for k in range(2): obs.append(box(f'ps_leg{i}{k}', (.05, .1, .04), ((k - .5) * pw * .6, 0, .02), LACQ(), pn))
        join(f'ps_frame{i}', obs, pn)
        box(f'ps_bandt{i}', (pw - .07, .012, .16), (0, -.004, ph - .13), band, pn)
        box(f'ps_bandb{i}', (pw - .07, .012, .2), (0, -.004, .18), band, pn)
        box(f'ps_silk{i}', (pw - .07, .01, ph - .48), (0, 0, .28 + (ph - .48) / 2), silk, pn)
        art = []
        art.append(sphere(f'ps_rock{i}', .16, (rnd.uniform(-.12, .12), -.012, .4), rock, pn, 8, 6, (1.2, .1, .6)))
        for b in range(3):
            bx_ = rnd.uniform(-.18, .18); bz = rnd.uniform(.75, 1.45)
            art.append(tube(f'ps_stem{i}{b}', [(bx_ * .3, -.012, .42), (bx_ * .7, -.012, (bz + .42) / 2), (bx_, -.012, bz)], .006, stem, pn, 4))
            pm = rnd.choice(pinks)
            for p in range(6):
                aa = p * math.pi / 3
                art.append(sphere(f'ps_pet{i}{b}{p}', .03, (bx_ + .035 * math.cos(aa), -.014, bz + .035 * math.sin(aa)), pm, pn, 8, 6, (1.3, .2, 1.0)))
            art.append(sphere(f'ps_ctr{i}{b}', .022, (bx_, -.018, bz), pm, pn, 8, 6, (1, .3, 1)))
            for l in range(3):
                lz = bz - .1 - l * .15
                art.append(sphere(f'ps_leaf{i}{b}{l}', .035, (bx_ * (lz / bz) + (.04 if l % 2 else -.04), -.013, lz), leaf, pn, 8, 6, (1.5, .15, .6)))
        join(f'ps_art{i}', art, pn)

def fruit_tower(name, parent, loc, r, col, layers=(7, 4, 1), stand=True):
    g = node(name, parent, loc)
    m = mat(f'HkFruit{col:06x}', col, 0, .45, coat=.3)
    z = 0
    if stand:
        lathe(f'{name}_stand', [(0, 0), (.06, 0), (.03, .02), (.025, .07), (.09, .09), (.09, .1), (0, .1)], (0, 0, 0), LACQR(), g, 24); z = .1
    obs = []
    for li, n in enumerate(layers):
        rr = r * (2.0 - li * .7) if n > 1 else 0
        for k in range(n):
            a = k * 2 * math.pi / max(1, n - (1 if n == 7 else 0))
            if n == 7 and k == 6: x = y = 0
            else: x, y = math.cos(a) * rr, math.sin(a) * rr
            obs.append(sphere(f'{name}_f{li}{k}', r, (x, y, z + r), m, g, 12, 8))
        z += r * 1.55
    join(f'{name}_fruit', obs, g)

def jesa_table(rt, t0=GO):
    """ancestral rite table (faces -y) with five rows of food, brass candlesticks and an incense table in front"""
    obs = [box('jt_top', (2.4, .8, .05), (0, 0, .5), LACQR(), rt, bev=.01)]
    for sx in (-1, 1):
        for sy in (-1, 1): obs.append(box(f'jt_leg{sx}{sy}', (.07, .07, .48), (sx * 1.12, sy * .34, .24), LACQR(), rt))
        obs.append(box(f'jt_apron{sx}', (.04, .7, .08), (sx * 1.12, 0, .44), LACQR(), rt))
    for sy in (-1, 1): obs.append(box(f'jt_apron_y{sy}', (2.2, .04, .08), (0, sy * .34, .44), LACQR(), rt))
    join('jt_table', obs, rt)
    Z = .525; rnd = random.Random(6)
    brass = BRASSH(); white = PORC()
    # row 1 (back): rice and soup bowls with lids, spoons dish
    for k in range(4):
        x = -.6 + k * .4
        lathe(f'jt_rice{k}', [(0, 0), (.04, 0), (.06, .02), (.065, .08), (0, .08)], (x - .07, .3, Z), brass, rt, 24)
        lathe(f'jt_ricelid{k}', [(0, .08), (.066, .08), (.04, .12), (.012, .13), (0, .135)], (x - .07, .3, Z), brass, rt, 24)
        lathe(f'jt_soup{k}', [(0, 0), (.04, 0), (.065, .05), (0, .05)], (x + .08, .3, Z), brass, rt, 24)
    box('jt_spoondish', (.16, .1, .02), (.9, .3, Z + .01), brass, rt)
    tube('jt_spoon', [(.85, .3, Z + .03), (.98, .3, Z + .035)], .006, brass, rt, 4)
    # row 2: jeon plates, fish, meat skewers
    jeon = mat('HkJeon', 0xd9a845, 0, .5); fish = mat('HkFish', 0x9a8b70, .2, .35); meat = mat('HkMeat', 0x6a3a22, 0, .5)
    for k, x in enumerate((-.85, -.45, .45, .85)):
        cyl(f'jt_plate{k}', .1, .02, (x, .15, Z), white, rt, 24)
        for j in range(5): cyl(f'jt_jeon{k}{j}', .07 - j * .006, .012, (x + rnd.uniform(-.01, .01), .15, Z + .02 + j * .013), jeon, rt, 16)
    box('jt_fishplate', (.34, .14, .02), (0, .15, Z + .01), white, rt)
    sphere('jt_fish', .05, (0, .15, Z + .05), fish, rt, 16, 8, (3.0, 1.0, .7))
    for k in range(3): box(f'jt_skewer{k}', (.18, .025, .02), (0, .15 + (k - 1) * .03, Z + .1), meat, rt)
    # row 3: soups
    for k in range(5): lathe(f'jt_tang{k}', [(0, 0), (.03, 0), (.05, .02), (.055, .06), (0, .06)], (-.8 + k * .4, 0, Z), brass, rt, 20)
    # row 4: namul, kimchi, sikhye
    for k, col in enumerate((0x5c7a2e, 0x8a6a3a, 0xe9e2cc, 0x5c7a2e, 0xd8c8a0)):
        x = -.8 + k * .4
        cyl(f'jt_nplate{k}', .07, .02, (x, -.15, Z), white, rt, 20)
        sphere(f'jt_namul{k}', .05, (x, -.15, Z + .03), mat(f'HkNamul{col:06x}', col, 0, .7), rt, 10, 6, (1, 1, .5))
    # row 5 (front): fruit towers and sweets
    for k, (col, r) in enumerate(((0x9a1e1e, .02), (0xd4c070, .035), (0xb22222, .04), (0xd8701a, .035), (0x8a4a20, .018), (0xc98a3a, .03))):
        fruit_tower(f'jt_ft{k}', rt, (-.95 + k * .38, -.3, Z), r, col)
    tteok = mat('HkTteok', 0xf1ebe0, 0, .5); tteok2 = mat('HkTteokP', 0xd99aa8, 0, .5)
    for j in range(6): box(f'jt_tteok{j}', (.14, .14, .025), (1.05, -.18, Z + .0125 + j * .026), tteok if j % 2 else tteok2, rt)
    # candlesticks (flicker) and the paper tablet
    for sx in (-1, 1):
        c = node(f'jt_candle{sx}', rt, (sx * 1.05, .3, Z))
        lathe(f'jt_cstand{sx}', [(0, 0), (.07, 0), (.07, .02), (.02, .04), (.015, .28), (.04, .3), (0, .3)], (0, 0, 0), brass, c, 20)
        cyl(f'jt_cwax{sx}', .02, .16, (0, 0, .3), mat('HkCandle', 0xf5f0e6, 0, .4), c, 12)
        fl = glow_on(node(f'jt_flame{sx}', c, (0, 0, .49)), t0)
        sphere(f'jt_flame_s{sx}', .016, (0, 0, 0), FLAME(), fl, 10, 6, (1, 1, 2.2))
        clip(fl, 'flicker', 'scale', cyck(1.0, [(1, 1, 1), (.85, .85, 1.15), (1.05, 1.05, .9), (.9, .9, 1.1)]))
    tb = node('jt_jibang', rt, (0, .36, Z))
    box('jt_jib_stand', (.18, .06, .03), (0, 0, .015), LACQ(), tb)
    box('jt_jib_paper', (.1, .01, .3), (0, 0, .18), HANJI(), tb)
    for k in range(5): box(f'jt_jib_ink{k}', (.015, .004, .035), (0, -.007, .3 - k * .045), LACQ(), tb)
    # incense table in front (y -.85)
    it = node('jt_hyangan', rt, (0, -.85, 0))
    obs = [box('jt_it_top', (.7, .42, .04), (0, 0, .45), LACQR(), it)]
    for sx in (-1, 1):
        for sy in (-1, 1): obs.append(box(f'jt_it_leg{sx}{sy}', (.05, .05, .43), (sx * .31, sy * .17, .215), LACQR(), it))
    join('jt_it', obs, it)
    lathe('jt_burner', [(0, 0), (.05, 0), (.07, .04), (.07, .08), (.06, .09), (0, .09)], (-.15, 0, .47), brass, it, 24)
    for k in range(3): stick(f'jt_insence{k}', (-.15 + (k - 1) * .015, 0, .54), (-.15 + (k - 1) * .02, 0, .72), .002, mat('HkIncense', 0x6a3a2a, 0, .7), it, 4)
    sm = mat('HkSmoke', 0xd8d8d8, 0, .9, alpha=.18, double=True)
    for k in range(6):
        p = node(f'jt_smoke{k}', it, (-.15, 0, .72))
        sphere(f'jt_puff{k}', .03, (0, 0, 0), sm, p, 8, 6, (1, 1, 1.6))
        ph = k / 6 * 3.0
        keys = []
        for j in range(7):
            t = j * .5; u = ((t + ph) % 3.0) / 3.0
            keys.append((t, (math.sin(u * 7 + k) * .04, math.cos(u * 5) * .02, .72 + u * .75)))
        clip(p, 'smoke', 'location', keys)
        clip(p, 'smoke', 'scale', [(j * .5, ((s_ := .3 + ((j * .5 + ph) % 3.0) / 3.0 * 2.2),) * 3) for j in range(7)])
    lathe('jt_wine_jug', [(0, 0), (.04, 0), (.06, .06), (.05, .12), (.02, .16), (.025, .19), (0, .19)], (.15, .05, .47), white, it, 24)
    cyl('jt_cup_saucer', .05, .012, (.15, -.1, .47), brass, it, 20)
    lathe('jt_cup', [(0, 0), (.02, 0), (.035, .035), (0, .035)], (.15, -.1, .482), brass, it, 20)
    lathe('jt_mosa', [(0, 0), (.06, 0), (.07, .06), (0, .06)], (.28, 0, .47), white, it, 20)
def jesa_prop(rt): jesa_table(rt, .3); finish(1.0)

def najeon_wardrobe(rt, t0=1.0, W=1.3, D=.52, H=1.72):
    """black lacquer chiljang with mother-of-pearl flower inlay, three tiers; 'open' swings the top doors"""
    rnd = random.Random(9); L = LACQ(); N = NACRE(); B = BRASSH()
    box('nw_plinth', (W + .04, D + .04, .1), (0, 0, .05), L, rt, bev=.01)
    TH = (H - .18) / 3; ZT = .14 + 2 * TH
    box('nw_body', (W, D, ZT - .1), (0, 0, .1 + (ZT - .1) / 2), L, rt, bev=.008)
    box('nw_top_back', (W, .03, H - ZT), (0, D / 2 - .015, ZT + (H - ZT) / 2), L, rt)
    for sx in (-1, 1): box(f'nw_top_side{sx}', (.03, D, H - ZT), (sx * (W / 2 - .015), 0, ZT + (H - ZT) / 2), L, rt)
    box('nw_top_lid', (W, D, .03), (0, 0, H - .015), L, rt)
    box('nw_inside', (W - .07, .01, H - ZT - .04), (0, D / 2 - .035, ZT + (H - ZT) / 2), mat('HkWardrobeIn', 0x6a2a20, 0, .6), rt)
    box('nw_crown', (W + .06, D + .06, .04), (0, 0, H + .02), L, rt, bev=.01)
    for t in range(3):
        z0 = .14 + t * TH
        box(f'nw_rail{t}', (W, .02, .04), (0, -D / 2 - .005, z0 - .02), B, rt)
        for s in (-1, 1):
            dw = W / 2 - .05
            hinge = node(f'nw_door{t}{s}', rt, (s * (W / 2 - .025), -D / 2 - .012, z0 + .02))
            dn = node(f'nw_dinner{t}{s}', hinge, (-s * dw / 2, 0, 0))
            box(f'nw_dpanel{t}{s}', (dw, .022, TH - .06), (0, 0, (TH - .06) / 2), L, dn, bev=.004)
            inl = []
            for bz in (.03, TH - .09):
                inl.append(box(f'nw_bh{t}{s}{bz:.2f}', (dw - .06, .004, .008), (0, -.013, bz), N, dn))
            for bx_ in (-1, 1): inl.append(box(f'nw_bv{t}{s}{bx_}', (.008, .004, TH - .12), (bx_ * (dw / 2 - .03), -.013, (TH - .06) / 2), N, dn))
            for f in range(rnd.randint(2, 3)):
                fx = rnd.uniform(-dw / 2 + .1, dw / 2 - .1); fz = rnd.uniform(.1, TH - .16); r = rnd.uniform(.025, .04)
                for p in range(6):
                    a = p * math.pi / 3 + f
                    inl.append(sphere(f'nw_pet{t}{s}{f}{p}', r * .55, (fx + math.cos(a) * r, -.013, fz + math.sin(a) * r), N, dn, 8, 4, (1.4, .12, .8)))
                vine = [(fx, -.013, fz)]
                for v in range(4): vine.append((fx + rnd.uniform(-.08, .08), -.013, max(.06, fz - .05 * (v + 1))))
                inl.append(tube(f'nw_vine{t}{s}{f}', vine, .0035, N, dn, 4))
                for l in range(3):
                    lx, ly, lz = vine[l + 1]
                    inl.append(sphere(f'nw_vleaf{t}{s}{f}{l}', .016, (lx, -.013, lz), N, dn, 8, 4, (1.6, .1, .6)))
            join(f'nw_inlay{t}{s}', inl, dn)
            for hz in (.08, TH - .14): box(f'nw_hinge{t}{s}{hz:.2f}', (.05, .006, .03), (s * (dw / 2 - .02), -.014, hz), B, dn)
            cyl(f'nw_lock{t}{s}', .03, .006, (-s * (dw / 2 - .035), -.012, (TH - .06) / 2), B, dn, 20, rot=(U, 0, 0))
            torus(f'nw_pull{t}{s}', .018, .003, (-s * (dw / 2 - .035), -.02, (TH - .06) / 2 - .04), B, dn, 16, 4, rot=(U, 0, 0))
            if t == 2:
                clip(hinge, 'open', 'rotation_euler', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + 1.2, (0, 0, s * 1.6))])
    for k, col in enumerate((0xb03040, 0x2f6a5a, 0xe4b04a, 0x3a4f8a)):
        box(f'nw_quilt{k}', (W - .14, D - .14, .07), (0, .02, .14 + 2 * TH + .04 + k * .072), mat(f'HkQuilt{col:06x}', col, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.4), rt, bev=.02)
    for sx in (-1, 1): box(f'nw_foot{sx}', (.08, D, .04), (sx * (W / 2 - .06), 0, .02), L, rt)
def wardrobe_prop(rt): najeon_wardrobe(rt, .6); rest(2.0)

HANBOK = [(0x1f2d5c, 0xf2ece0), (0x6a1a2a, 0xf5d6d8), (0x2f5f52, 0xf2eddc), (0x3a2a5a, 0xe8e0f0), (0x8a2a22, 0xf4e6c8)]
MEN = [0x5a5f68, 0x2b3a5a, 0x3e3a34, 0xd8d0bc]
def jeol_figure(rt, name, loc, yaw, rnd, lady=None, bow=None, extra=None):
    """hanbok figure kneeling on the floor, facing local -y; bow=(clip, keys) bends the upper body forward"""
    g = node(name, rt, tuple(loc), (0, 0, yaw))
    lady = rnd.random() < .5 if lady is None else lady
    if lady:
        sk, top = rnd.choice(HANBOK)
        Ms = mat(f'HkChima{sk:06x}', sk, 0, .55, coat=.15); Mt = mat(f'HkJeogori{top:06x}', top, 0, .55)
        lathe(f'{name}_chima', [(0, 0), (.42, 0), (.43, .05), (.34, .2), (.2, .42), (.15, .5), (0, .5)], (0, 0, 0), Ms, g, 28)
    else:
        top = rnd.choice(MEN); Mt = mat(f'HkDurumagi{top:06x}', top, 0, .6)
        Ms = mat('HkBaji', 0xe9e2d2, 0, .7)
        box(f'{name}_shins', (.34, .46, .13), (0, .05, .065), Ms, g, bev=.04)
        box(f'{name}_thighs', (.36, .36, .16), (0, -.05, .2), Ms, g, bev=.05)
        lathe(f'{name}_coat', [(0, .02), (.3, .02), (.28, .25), (.22, .45), (0, .45)], (0, .05, 0), Mt, g, 24)
    ub = node(f'{name}_ub', g, (0, 0, .42))
    box(f'{name}_torso', (.34, .21, .3), (0, 0, .16), Mt, ub, bev=.05)
    if lady:
        box(f'{name}_goreum', (.05, .02, .22), (.05, -.11, .12), mat('HkGoreum', 0x9a1a2a, 0, .5), ub)
        box(f'{name}_collar', (.12, .012, .06), (0, -.105, .27), mat('HkCollar', 0xffffff, 0, .5), ub)
    for sx in (-1, 1):
        a = box(f'{name}_arm{sx}', (.1, .1, .3), (sx * .2, -.08, .1), Mt, ub, bev=.03); a.rotation_euler = (.55, 0, -sx * .12)
        sphere(f'{name}_hand{sx}', .04, (sx * .16, -.2, -.02), SKIN(), ub, 10, 6)
    cyl(f'{name}_neck', .045, .08, (0, 0, .31), SKIN(), ub, 10)
    box(f'{name}_head', (.19, .2, .23), (0, 0, .48), SKIN(), ub, bev=.05)
    box(f'{name}_hair', (.21, .22, .1), (0, .015, .58), HAIR(), ub, bev=.04)
    if lady:
        sphere(f'{name}_bun', .065, (0, .12, .44), HAIR(), ub, 12, 8)
        stick(f'{name}_binyeo', (-.1, .14, .44), (.1, .14, .44), .006, BRASSH(), ub, 6)
    else:
        box(f'{name}_hair_back', (.2, .05, .14), (0, .11, .5), HAIR(), ub)
    if bow:
        for clipname, keys in bow: clip(ub, clipname, 'rotation_euler', keys)
    return g

def bow_keys(t0, T=None):
    k = [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + 1.0, (1.15, 0, 0)), (t0 + 2.0, (1.15, 0, 0)), (t0 + 3.0, (0, 0, 0))]
    if T: k.append((T, (0, 0, 0)))
    return k

def jeol_prop(rt):
    rnd = random.Random(3)
    jeol_figure(rt, 'jb_lady', (-.45, 0, 0), 0, rnd, True, [('bow', bow_keys(.5, 4.5))])
    jeol_figure(rt, 'jb_man', (.45, 0, 0), 0, rnd, False, [('bow', bow_keys(.5, 4.5))])
    box('jb_mat', (1.8, 1.2, .015), (0, -.2, .0075), mat('HkDotjari', 0xc9b27a, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.8), rt)
    rest(0)

def sarang_desk(rt):
    """seoan writing desk with brush, ink stone, paper and books, a cushion behind (desk faces -y: sitter at +y)"""
    W = WOODD()
    box('sd_top', (1.0, .42, .04), (0, 0, .32), W, rt, bev=.01)
    for sx in (-1, 1):
        box(f'sd_side{sx}', (.04, .38, .3), (sx * .45, 0, .15), W, rt)
        box(f'sd_scroll{sx}', (.08, .42, .04), (sx * .52, 0, .35), W, rt, bev=.015)
    box('sd_paper', (.38, .26, .004), (.05, -.02, .342), HANJI(), rt)
    for k in range(4): box(f'sd_stroke{k}', (.02, .2, .002), (.18 - k * .07, -.02, .345), LACQ(), rt)
    box('sd_inkstone', (.12, .18, .03), (-.3, .0, .355), mat('HkInkstone', 0x22252a, 0, .3, coat=.5), rt, bev=.01)
    box('sd_ink', (.08, .08, .002), (-.3, -.04, .371), mat('HkInk', 0x050505, 0, .05, coat=1), rt)
    cyl('sd_brushpot', .04, .14, (-.38, .14, .34), CELADON(), rt, 20)
    for k in range(4):
        a = k * 1.6
        stick(f'sd_brush{k}', (-.38 + math.cos(a) * .015, .14 + math.sin(a) * .015, .4), (-.38 + math.cos(a) * .05, .14 + math.sin(a) * .05, .6), .006, mat('HkBamboo', 0xb8a060, 0, .5), rt, 6)
    tube('sd_brush_rest', [(-.2, .15, .345), (-.1, .15, .345)], .008, LACQ(), rt, 6)
    stick('sd_brush_lay', (-.22, .1, .36), (-.02, .1, .36), .007, mat('HkBamboo', 0xb8a060, 0, .5), rt, 6)
    for k in range(4):
        box(f'sd_book{k}', (.2, .28, .025), (.36, .06, .355 + k * .026), mat('HkBook', 0xd8b84a if k % 2 else 0xc89a3a, 0, .7), rt)
    box('sd_cushion', (.62, .62, .08), (0, .55, .04), mat('HkCushionSilk', 0x2a4a6a, 0, .5, coat=.2), rt, bev=.03)
def desk_prop(rt): sarang_desk(rt); rest(0)

def bookshelf_tak(name, parent, loc, rz, rnd):
    g = node(name, parent, loc, (0, 0, rz)); W = WOODD()
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'{name}_p{sx}{sy}', (.03, .03, 1.5), (sx * .21, sy * .2, .75), W, g)
    for k in range(5): box(f'{name}_sh{k}', (.45, .43, .02), (0, 0, .05 + k * .35), W, g)
    for k in range(4):
        z = .06 + k * .35
        if k % 2:
            lathe(f'{name}_vase{k}', [(0, 0), (.05, 0), (.08, .1), (.04, .2), (.05, .24), (0, .24)], (0, 0, z), CELADON() if k == 1 else PORC(), g, 20)
        else:
            for b in range(5): box(f'{name}_bk{k}{b}', (.18, .25, .022), (0, 0, z + .011 + b * .023), mat('HkBook', 0xd8b84a if b % 2 else 0xc89a3a, 0, .7), g)

def scroll(name, parent, loc, rz, rnd, H=1.3):
    g = node(name, parent, loc, (0, 0, rz))
    box(f'{name}_mount', (.5, .01, H), (0, 0, 0), mat('HkScrollMount', 0x8a7a58, 0, .7), g)
    box(f'{name}_paper', (.38, .012, H - .3), (0, -.002, .03), HANJI(), g)
    for k in range(5): box(f'{name}_ch{k}', (.09, .004, .1), (0, -.009, H / 2 - .3 - k * .17), LACQ(), g)
    cyl(f'{name}_rod', .015, .56, (-.28, 0, -H / 2 - .02), WOODD(), g, 8, rot=(0, U, 0))

def soseul_gate(rt, t0=GO, flythrough=None):
    """tall wooden gate under its own tiled roof, faces -y; 'open' swings both leaves inward (+y)"""
    s = .45
    for sx in (-1, 1):
        box(f'sg_post{sx}', (.34, .34, 4.4), (sx * 1.95, 0, 2.2), WOOD(), rt)
        box(f'sg_base{sx}', (.5, .5, .3), (sx * 1.95, 0, .15), GRAN(), rt)
        box(f'sg_wing{sx}', (.9, .5, 4.4), (sx * 2.55, 0, 2.2), PLAST(), rt)
    box('sg_lintel', (4.6, .36, .34), (0, 0, 4.2), WOOD(), rt)
    box('sg_lintel2', (4.2, .28, .2), (0, 0, 3.75), WOOD(), rt)
    box('sg_sill', (3.6, .4, .18), (0, 0, .09), GRAN2(), rt)
    for sx in (-1, 1):
        h = node(f'sg_leaf{sx}', rt, (sx * 1.78, .05, .2))
        obs = []
        for k in range(6): obs.append(box(f'sg_plank{sx}{k}', (.29, .08, 3.4), (-sx * (.145 + k * .29), 0, 1.7), mat('HkGateWood', 0x5a3a22, 0, .7, ntex='wood_dark_nrm.jpg', nstr=.6), h))
        for z in (.5, 1.7, 2.9): obs.append(box(f'sg_bar{sx}{z}', (1.72, .06, .14), (-sx * .87, -.06, z), WOODD(), h))
        join(f'sg_planks{sx}', obs, h)
        st = []
        for z in (.5, 1.7, 2.9):
            for k in range(6): st.append(sphere(f'sg_stud{sx}{z}{k}', .025, (-sx * (.15 + k * .28), -.1, z), mat('HkIron', 0x2a2a2a, .8, .4), h, 8, 6))
        join(f'sg_studs{sx}', st, h)
        torus(f'sg_ring{sx}', .08, .012, (-sx * 1.45, -.11, 1.5), BRASSH(), h, 20, 6, rot=(U, 0, 0))
        cyl(f'sg_ringplate{sx}', .06, .01, (-sx * 1.45, -.1, 1.6), BRASSH(), h, 16, rot=(U, 0, 0))
        k = [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + 2.2, (0, 0, sx * -1.4))]
        clip(h, 'open', 'rotation_euler', k)
        if flythrough: clip(h, 'flythrough', 'rotation_euler', [(0, (0, 0, 0)), (flythrough[0], (0, 0, 0)), (flythrough[1], (0, 0, sx * -1.4)), (flythrough[2], (0, 0, sx * -1.4))])
    sn = node('sg_rf', rt); sn.scale = (s, s, s)
    A, B = 3.4 / s, 1.45 / s; He = 4.45 / s; H = He + 1.25 / s
    rf, zf, xr, zg = paljak('sg_roof', sn, A, B, H, He, tg=.35, sag=1.4, lift=.9, n=40)
    ev = eave_details('sg_eave', sn, A, B, zf, step=.5); ev.data.materials[0] = WOOD()
    roof_ridges('sg_rr', sn, A, B, H, zf, xr, zg, .35, figures=False)
    zw = lambda x, y: s * zf(x / s, y / s) - .3 * s
    vs = [(-3.4 + 6.8 * i / 24, -1.45 + 2.9 * j / 8) for i in range(25) for j in range(9)]
    mesh_obj('sg_underside', [(x, y, zw(x, y) - .015) for x, y in vs], [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(24) for j in range(8)], UNDER(), rt)
    box('sg_fill', (4.6, .2, zw(0, 0) - 4.37), (0, 0, 4.37 + (zw(0, 0) - 4.37) / 2), PLAST(), rt)
def gate_prop(rt): soseul_gate(rt, .5); rest(2.0)

def giwa_wall(name, parent, p0, p1, H=2.5, medallions=True):
    """stone-and-plaster compound wall with a small tiled cap"""
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); rz = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    w = node(name, parent, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0), (0, 0, rz))
    st = box(f'{name}_stone', (L, .62, 1.0), (0, 0, .5), STONEW(), w); uv_box(st, 1.2)
    pl = box(f'{name}_plaster', (L, .5, H - 1.0), (0, 0, 1.0 + (H - 1.0) / 2), PLAST(), w); uv_box(pl, 2.0)
    for sy in (-1, 1):
        tile = box(f'{name}_cap{sy}', (L + .1, .62, .1), (0, sy * .26, H + .14), GIWA(), w, rot=(sy * .42, 0, 0)); uv_box(tile, 1.0)
    cyl(f'{name}_ridge', .13, L + .14, (-L / 2 - .07, 0, H + .3), RIDGE(), w, 10, rot=(0, U, 0))
    box(f'{name}_ridge_w', (L + .1, .2, .1), (0, 0, H + .22), PLASTER(), w)
    if medallions:
        md = []
        n = max(1, int(L / 3.0))
        for k in range(n):
            x = -L / 2 + (k + .5) * L / n
            for sy in (-1, 1):
                md.append(aabb((.5, .03, .5), (x, sy * .26, 1.75)))
        gen_boxes(f'{name}_medal', md, mat('HkTileMedal', 0x5a5650, 0, .7), w)
        sym = []
        for k in range(n):
            x = -L / 2 + (k + .5) * L / n
            for sy in (-1, 1):
                for a, b in ((.36, .05), (.05, .36)): sym.append(aabb((a, .035, b), (x, sy * .27, 1.75)))
        gen_boxes(f'{name}_medal_sym', sym, PLAST(), w)
    return w
def wall_prop(rt): giwa_wall('gw', rt, (-3, 0), (3, 0)); rest(0)

def koi(name, parent, R, z, ph, dur=20.0, col=0xe8622a):
    """koi swimming a circle of radius R"""
    c = node(name, parent, (0, 0, z))
    clip(c, 'swim', 'rotation_euler', [(0, (0, 0, ph)), (dur / 2, (0, 0, ph + math.pi)), (dur, (0, 0, ph + 2 * math.pi))], linear=True)
    f = node(f'{name}_f', c, (R, 0, 0))
    sphere(f'{name}_body', .07, (0, 0, 0), mat(f'HkKoi{col:06x}', col, 0, .4, coat=.6), f, 12, 8, (1, 3.2, .8))
    sphere(f'{name}_tail', .05, (0, -.26, 0), mat(f'HkKoi{col:06x}', col, 0, .4, coat=.6), f, 8, 6, (1.2, .8, .2))
    sphere(f'{name}_patch', .045, (0, .05, .03), mat('HkKoiWhite', 0xf4f0e8, 0, .4), f, 10, 6, (1.1, 1.8, .5))
    f.rotation_euler = (0, 0, math.pi)

def pond_pavilion(rt, t0=GO):
    """square lotus pond (11 m) with a round pine island and a pavilion on the far edge over the water; koi swim"""
    P = 5.5; WZ = -.32
    box('pp_bottom', (2 * P, 2 * P, .1), (0, 0, -.95), mat('HkPondBed', 0x26302a, 0, .9), rt)
    box('pp_water', (2 * P, 2 * P, .02), (0, 0, WZ), mat('HkPondWater', 0x2c4a48, 0, .03, transm=.75, ior=1.33, ntex='water_nrm.jpg', nstr=.25), rt)
    ed = []
    for sx, sy, L, horiz in ((0, -1, P, True), (0, 1, P, True), (-1, 0, P, False), (1, 0, P, False)):
        k = 0; t = -P - .35
        while t < P + .35:
            l = .9 + (k % 3) * .15
            if horiz: ed.append(aabb((l - .03, .7, .42), (t + l / 2, sy * (P + .35), -.12)))
            else: ed.append(aabb((.7, l - .03, .42), (sx * (P + .35), t + l / 2, -.12)))
            t += l; k += 1
        if horiz: ed.append(aabb((2 * P, .25, .7), (0, sy * (P + .12), -.55)))
        else: ed.append(aabb((.25, 2 * P, .7), (sx * (P + .12), 0, -.55)))
    gen_boxes('pp_edge', ed, GRAN(), rt)
    lathe('pp_island_wall', [(0, -.95), (2.3, -.95), (2.25, .05), (0, .05)], (-.4, -.6, 0), STONEW(), rt, 40, smooth=False)
    lathe('pp_island', [(0, .05), (2.15, .05), (1.6, .3), (.6, .45), (0, .48)], (-.4, -.6, 0), mat('HkMoss', 0x4a6a32, 0, .9, ntex='grass_nrm.jpg', nstr=.6), rt, 40)
    from a_ground import pine
    pine(rt, 'pp_pine', 5.5, (-.4, -.6, .4), random.Random(12), tiers=9, seg=14)
    rocks('pp_rock', rt, 7, .15, .3, 1.5, 2.0, .3, seed=4, m=GRAN2(), cx=-.4, cy=-.6)
    pad = mat('HkLotusPad', 0x3f6a2e, 0, .5, coat=.2); lot = mat('HkLotus', 0xf0a8c0, 0, .5)
    rnd = random.Random(21)
    for k in range(26):
        a = rnd.uniform(0, 2 * math.pi); R = rnd.uniform(2.8, 5.0)
        x, y = -.4 + math.cos(a) * R, -.6 + math.sin(a) * R
        if abs(x) > P - .3 or abs(y) > P - .3: continue
        cyl(f'pp_pad{k}', rnd.uniform(.18, .32), .01, (x, y, WZ + .01), pad, rt, 16)
        if k % 4 == 0:
            for p in range(6):
                aa = p * math.pi / 3
                sphere(f'pp_lp{k}{p}', .05, (x + math.cos(aa) * .05, y + math.sin(aa) * .05, WZ + .08), lot, rt, 8, 6, (.8, .8, 1.5))
    for k, (R, ph, col) in enumerate(((3.5, 0, 0xe8622a), (3.9, 2.0, 0xf2f0e8), (4.5, 4.1, 0xe8622a), (3.7, 3.0, 0xd8402a))):
        koi(f'pp_koi{k}', rt, R, WZ - .12, ph, 20.0 + k * 3, col)
    # pavilion (jeongja): 3.2 m square on tall stone posts, front posts in the water
    pv = node('pp_pav', rt, (0, P + .5, 0))
    FZ = .9; S = 3.2; CH = FZ + 2.4
    for sx in (-1, 1):
        for sy in (-1, 1):
            z0 = -.9 if sy < 0 else 0
            box(f'pp_pier{sx}{sy}', (.32, .32, FZ - z0), (sx * S / 2, sy * S / 2, z0 + (FZ - z0) / 2), GRAN(), pv)
            cyl(f'pp_col{sx}{sy}', .13, CH - FZ, (sx * S / 2, sy * S / 2, FZ), WOOD(), pv, 16)
    box('pp_floor', (S + .3, S + .3, .12), (0, 0, FZ - .06), MARU(), pv)
    ln = [aabb((.012, S + .28, .006), (-S / 2 + .3 * i, 0, FZ + .002)) for i in range(int(S / .3) + 1)]
    gen_boxes('pp_floor_lines', ln, MARUL(), pv)
    rl = []
    for sx, sy, horiz in ((0, -1, True), (0, 1, True), (-1, 0, False), (1, 0, False)):
        for k in range(12):
            t = -S / 2 + .1 + (S - .2) * k / 11
            if sy > 0 and horiz and abs(t) < .55: continue
            p = (t, sy * (S / 2 + .1)) if horiz else (sx * (S / 2 + .1), t)
            rl.append(aabb((.04, .04, .45), (p[0], p[1], FZ + .225)))
        if horiz:
            for seg in ((-S / 2 - .1, -.55), (.55, S / 2 + .1)) if sy > 0 else ((-S / 2 - .1, S / 2 + .1),):
                rl.append(aabb((seg[1] - seg[0], .07, .06), ((seg[0] + seg[1]) / 2, sy * (S / 2 + .1), FZ + .47)))
        else: rl.append(aabb((.07, S + .2, .06), (sx * (S / 2 + .1), 0, FZ + .47)))
    gen_boxes('pp_rail', rl, LACQR(), pv)
    gen_boxes('pp_plates', [aabb((S + .3, .22, .26), (0, y, CH + .13)) for y in (-S / 2, S / 2)] + [aabb((.22, S, .26), (x, 0, CH + .13)) for x in (-S / 2, S / 2)], WOOD(), pv)
    for k in range(3): box(f'pp_step{k}', (1.0, .35, (k + 1) * .3), (0, S / 2 + .35 + (2 - k) * .35, (k + 1) * .15), GRAN2(), pv)
    s = .42
    sn = node('pp_rf', pv); sn.scale = (s, s, s)
    A = B = (S / 2 + 1.2) / s; He = (CH - .05) / s; H = He + 1.9 / s
    rf, zf, xr, zg = paljak('pp_roof', sn, A, B, H, He, tg=.25, sag=1.45, lift=1.2, n=40)
    ev = eave_details('pp_eave', sn, A, B, zf, step=.5); ev.data.materials[0] = WOOD()
    roof_ridges('pp_rr', sn, A, B, H, zf, xr, zg, .25, figures=False)
    zw = lambda x, y: s * zf(x / s, y / s) - .3 * s
    Aw = A * s
    vs = [(-Aw + 2 * Aw * i / 20, -Aw + 2 * Aw * j / 20) for i in range(21) for j in range(21)]
    mesh_obj('pp_underside', [(x, y, zw(x, y) - .015) for x, y in vs], [(i * 21 + j, i * 21 + j + 1, (i + 1) * 21 + j + 1, (i + 1) * 21 + j) for i in range(20) for j in range(20)], UNDER(), pv)
    box('pp_cushion', (.6, .6, .06), (.3, .2, FZ + .03), mat('HkCushionSilk', 0x2a4a6a, 0, .5, coat=.2), pv, bev=.02)
    cyl('pp_teatable', .25, .02, (-.3, 0, FZ + .28), WOODD(), pv, 24)
    cyl('pp_teatable_leg', .05, .26, (-.3, 0, FZ), WOODD(), pv, 12)
    lathe('pp_teapot', [(0, 0), (.05, 0), (.07, .05), (.05, .09), (0, .1)], (-.35, 0, FZ + .3), CELADON(), pv, 20)
    ln = node('pp_lantern_hook', pv, (0, -S / 2 + .3, CH + .1)); cheongsa_lantern(ln, 0)
def pond_prop(rt): pond_pavilion(rt, .5); finish(1.0)

def recolor(o, col):
    m = mat(f'HkCarPaint{col:06x}', col, .5, .25, coat=1.0)
    for c in o.children_recursive:
        if c.type == 'MESH' and c.data.materials and c.data.materials[0] and c.data.materials[0].name.startswith('CarPaint'):
            c.data.materials[0] = m

def furnish_anchae(hn, FZ, rnd, bow_flythrough):
    """props inside the anchae (hall local coords)"""
    F = lambda x, y, z=0: (x, y, FZ + z)
    sc = node('an_screen', hn, F(0, 2.3)); peony_screen(sc)
    jt = node('an_jesa', hn, F(0, 1.55)); jesa_table(jt, GO)
    box('an_dotjari', (5.2, 3.4, .015), F(0, -.4, .0075), mat('HkDotjari', 0xc9b27a, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.8), hn)
    spots = [(-.6, -.15, False), (.6, -.15, False), (-1.7, -.15, True), (1.7, -.15, False), (-1.15, -1.0, True), (0, -1.0, True), (1.15, -1.0, True)]
    for k, (x, y, lady) in enumerate(spots):
        dt = k * .12
        jeol_figure(hn, f'an_fam{k}', F(x, y), math.pi, rnd, lady,
                    [('bow', [(t, r) for t, r in bow_keys(1.0 + dt, 6.0)]), ('flythrough', bow_keys(26.0 + dt, 40.0))])
    # anbang (left, x -9.1..-3.9)
    wd = node('an_wardrobe', hn, F(-7.0, 2.35)); najeon_wardrobe(wd, 1.0)
    box('an_boryo', (1.1, .9, .06), F(-5.6, .9, .03), mat('HkBoryo', 0x7a2a3a, 0, .5, coat=.2, ntex='fabric_red_nrm.jpg', nstr=.4), hn, bev=.02)
    jeol_figure(hn, 'an_grandma', F(-5.6, 1.0, .06), 0, random.Random(40), True)
    sb = node('an_soban', hn, F(-5.6, .2))
    lathe('an_soban_top', [(0, .3), (.32, .3), (.33, .33), (0, .33)], (0, 0, 0), LACQR(), sb, 32)
    for k in range(4):
        a = k * U + .78
        box(f'an_soban_leg{k}', (.04, .04, .3), (math.cos(a) * .22, math.sin(a) * .22, .15), LACQR(), sb)
    lathe('an_teapot', [(0, 0), (.06, 0), (.08, .05), (.06, .1), (.02, .12), (0, .125)], (.1, .05, .33), CELADON(), sb, 24)
    tube('an_teaspout', [(.17, .05, .38), (.22, .05, .42)], .01, CELADON(), sb, 6)
    for k in range(2): lathe(f'an_teacup{k}', [(0, 0), (.025, 0), (.035, .04), (0, .04)], (-.08 + k * .08, -.1, .33), CELADON(), sb, 16)
    place(hanji_lamp, hn, 'an_lamp1', F(-8.6, -2.1), 0, 1.0, t0=GO)
    place(hanji_lamp, hn, 'an_lamp2', F(-4.5, 2.2), 0, 1.0, t0=GO + .2)
    bj = node('an_bandaji', hn, F(-8.5, .9), (0, 0, U))
    box('an_bj_body', (.9, .45, .55), (0, 0, .275), mat('HkBandaji', 0x8a5a32, 0, .45, coat=.4, ntex='wood_oak_nrm.jpg', nstr=.4), bj, bev=.01)
    for x in (-.3, 0, .3): box(f'an_bj_fit{x}', (.12, .01, .5), (x, -.23, .28), BRASSH(), bj)
    small = node('an_screen_small', hn, F(-8.6, -.8), (0, 0, U)); peony_screen(small, 4, .45, 1.2, 9)
    # second room (right): hanbok on a rack, cushions, lamp
    hr = node('an_hanbok_rack', hn, F(6.5, 2.3))
    for sx in (-1, 1): box(f'an_hr_post{sx}', (.05, .05, 1.6), (sx * .7, 0, .8), WOODD(), hr)
    cyl('an_hr_bar', .025, 1.6, (-.8, 0, 1.55), WOODD(), hr, 10, rot=(0, U, 0))
    lathe('an_hr_chima', [(0, -1.25), (.4, -1.25), (.25, -.15), (.15, 0), (0, 0)], (-.2, 0, 1.5), mat('HkChima6a1a2a', 0x6a1a2a, 0, .55, coat=.15), hr, 24)
    box('an_hr_jeogori', (.8, .05, .35), (.35, 0, 1.33), mat('HkJeogorif5d6d8', 0xf5d6d8, 0, .55), hr)
    for k in range(2): box(f'an_cush{k}', (.6, .6, .08), F(5.5 + k * .9, .2, .04), mat('HkCushionSilk2', 0x2f5f52, 0, .5, coat=.2), hn, bev=.03)
    place(hanji_lamp, hn, 'an_lamp3', F(8.4, -2.0), 0, 1.0, t0=GO + .1)
    # lanterns under the front eaves
    for k, x in enumerate((-6.5, 6.5, -1.3, 1.3)):
        ln = node(f'an_lantern{k}', hn, (x, -2.7 - 1.25, FZ + 2.3)); cheongsa_lantern(ln, k * .7)

def furnish_sarang(hn, FZ, rnd):
    F = lambda x, y, z=0: (x, y, FZ + z)
    dk = node('sr_desk', hn, F(-2.6, .5), (0, 0, math.pi)); sarang_desk(dk)
    from a_games import baduk
    place(baduk, hn, 'sr_baduk', F(-4.6, -.6), 0, 1.0)
    for k in range(2): box(f'sr_cush{k}', (.6, .6, .08), F(-4.6, -1.3 + k * 1.4, .04), mat('HkCushionSilk', 0x2a4a6a, 0, .5, coat=.2), hn, bev=.03)
    bookshelf_tak('sr_tak', hn, F(-.6, 2.0), 0, rnd)
    scroll('sr_scroll', hn, F(-3.2, 2.32, 1.35), 0, rnd)
    place(hanji_lamp, hn, 'sr_lamp', F(-5.4, 1.9), 0, 1.0, t0=GO + .3)
    ln = node('sr_lantern', hn, (-3.6, -2.4 - 1.25, FZ + 2.3)); cheongsa_lantern(ln, 1.1)

def hanok(rt):
    random.seed(5); rnd = random.Random(5)
    # ground: gravel court with a hole for the pond, lane outside, hills behind
    PX0, PX1, PY0, PY1 = 5.9, 17.1, 7.9, 19.1
    for k, (x0, x1, y0, y1) in enumerate(((-20, PX0, 0, 46), (PX1, 20, 0, 46), (PX0, PX1, 0, PY0), (PX0, PX1, PY1, 46))):
        g = box(f'hk_gravel{k}', (x1 - x0, y1 - y0, .1), ((x0 + x1) / 2, (y0 + y1) / 2, -.05), GRAVEL(), rt); uv_box(g, 2.0)
    out = box('hk_outside', (160, 120, .1), (0, 40, -.12), mat('HkField', 0x4a5a34, 0, .95, ntex='grass_nrm.jpg', nstr=.6), rt); uv_box(out, 6)
    lane = box('hk_lane', (90, 8, .04), (0, -6, -.05), mat('HkLane', 0x3a3a3c, 0, .8, ntex='asphalt_nrm.jpg', nstr=.6), rt); uv_box(lane, 4)
    for k, (x, y, sx, sy, sz) in enumerate(((-70, 120, 60, 35, 26), (0, 140, 70, 40, 38), (75, 115, 55, 32, 24), (-130, 90, 50, 30, 18), (130, 95, 45, 30, 20))):
        sphere(f'hk_hill{k}', 1.0, (x, y, -4), mat('HkHill', 0x2e3f2a, 0, .95, ntex='terrain_hills_nrm.jpg', nstr=.8), rt, 24, 12, (sx, sy, sz))
    # paving stones
    pv = []
    y = .8
    while y < 31.0:
        pv.append(aabb((1.3, .62, .08), (0, y, .04))); y += .82
    x = -1.0
    while x > -7.4:
        pv.append(aabb((.62, 1.0, .08), (x, 16.0, .04))); x -= .82
    gen_boxes('hk_paving', pv, PAVE(), rt)
    # walls and gate
    for k, (p0, p1) in enumerate((((-20, 0), (-2.9, 0)), ((2.9, 0), (20, 0)), ((-20, 0), (-20, 46)), ((20, 0), (20, 46)), ((-20, 46), (20, 46)))):
        giwa_wall(f'hk_wall{k}', rt, p0, p1)
    gt = node('hk_gate', rt, (0, 0, 0)); soseul_gate(gt, GO, (2.0, 4.6, 40.0))
    # buildings
    an, FZa, CHa, lva = hall('hk_anchae', rt, (0, 36.0, 0), 0, 7, 2.6, 2.7, {2, 3, 4}, GO, partitions=((-3.9, -1), (3.9, 1)))
    for px, lv in lva.items():
        open_leaves(lv, 1.5, 3.0, 'flythrough' if px < 0 else None, (31.0, 33.0, 40.0))
    furnish_anchae(an, FZa, rnd, True)
    sr, FZs, CHs, lvs = hall('hk_sarang', rt, (-12.0, 16.0, 0), U, 5, 2.4, 2.4, {3, 4}, GO + .4, partitions=((1.2, -1),))
    for px, lv in lvs.items(): open_leaves(lv, 1.5, 3.0)
    furnish_sarang(sr, FZs, rnd)
    pd = node('hk_pond', rt, (11.5, 13.5, 0)); pond_pavilion(pd, GO)
    # back garden: stone flower terraces, jars, bamboo
    for k in range(3):
        y0 = 40.4 + k * 1.2
        st = box(f'hk_terrace{k}', (17.0, 1.2, .45 * (k + 1)), (-1.5, y0 + .6, .225 * (k + 1)), STONEW(), rt); uv_box(st, 1.0)
        for j in range(11):
            x = -9.4 + j * 1.6 + rnd.uniform(-.3, .3)
            sphere(f'hk_azalea{k}{j}', .38, (x, y0 + .6, .45 * (k + 1) + .2), mat('HkAzalea', 0xd8508a if (j + k) % 3 else 0xf0f0ea, 0, .7, ntex='fabric_green_nrm.jpg', nstr=.6), rt, 12, 8, (1.3, 1.0, .75))
    from a_hanguk import onggi_terrace
    for k, x in enumerate((11.0, 15.0)): place(onggi_terrace, rt, f'hk_onggi{k}', (x, 42.5, 0), 0, 1.3)
    from a_nature2 import bamboo_grove, stone_lantern, maple_tree
    for k, x in enumerate((-17.5, -14.8, -12.1, 17.5)): place(bamboo_grove, rt, f'hk_bamboo{k}', (x, 44.6, 0), k * .7, 1.1)
    from a_ground import pine
    for k, (x, y, h) in enumerate(((-17.0, 4.0, 8.0), (17.2, 24.5, 7.0), (-6.0, 27.5, 6.0), (17.5, 4.0, 6.5))):
        pine(rt, f'hk_pine{k}', h, (x, y, 0), random.Random(30 + k), tiers=11, seg=14)
    place(maple_tree, rt, 'hk_maple', (-5.5, 6.5, 0), .4, 1.0)
    for k, (x, y) in enumerate(((-1.6, 9.0), (1.6, 9.0), (-1.6, 22.0), (1.6, 22.0), (-1.6, 30.0), (1.6, 30.0))):
        place(stone_lantern, rt, f'hk_slantern{k}', (x, y, 0), 0, 1.4)
    # the black sedan waiting outside the gate
    from a_outdoor import car
    cn = node('hk_car', rt, (5.5, -6.0, 0), (0, 0, -U)); cn.scale = (1.22, 1.3, 1.15); car(cn); recolor(cn, 0x0c0d10)
    # fly-through
    E = 1.65; EM = FZa + 1.55
    flycam(rt, [(0, (0, -11.0, E), (U, 0, 0)), (2.0, (0, -8.5, E), (U, 0, 0)), (6.0, (0, -1.5, E), (U, 0, 0)),
                (9.0, (0, 6.0, E), (U, 0, -.2)), (12.0, (1.8, 10.5, E), (U - .04, 0, -U * .65)), (15.0, (3.0, 15.5, E), (U - .02, 0, -U * .8)),
                (18.0, (-1.0, 19.0, E), (U, 0, 1.75)), (21.0, (0, 25.5, E), (U, 0, .1)), (24.0, (0, 30.6, E + .4), (U, 0, 0)),
                (27.0, (0, 32.6, EM + .1), (U - .1, 0, 0)), (30.0, (0, 33.4, EM + .1), (U - .14, 0, 0)), (33.0, (-2.2, 33.8, EM), (U - .05, 0, U * .75)),
                (36.5, (-4.3, 34.2, EM - .1), (U - .05, 0, .7)), (40.0, (-4.9, 34.5, EM - .2), (U - .07, 0, .55))])
    finish(3.0)
hanok.keep_origin = True

def main_hall_prop(rt):
    hn, FZ, CH, lv = hall('mh', rt, (0, 0, 0), 0, 7, 2.6, 2.7, {2, 3, 4}, .5, partitions=((-3.9, -1), (3.9, 1)))
    for px, l in lv.items(): open_leaves(l, 1.0, 2.5)
    finish(3.0)
main_hall_prop.keep_origin = True

ASSETS = {'ka_set_hanok': hanok, 'ka_soseul_gate': gate_prop, 'ka_jesa_table': jesa_prop, 'ka_peony_screen': lambda rt: (peony_screen(rt), rest(0)),
          'ka_najeon_wardrobe': wardrobe_prop, 'ka_jeol_bow': jeol_prop, 'ka_pond_pavilion': pond_prop, 'ka_giwa_wall': wall_prop,
          'ka_sarang_desk': desk_prop, 'ka_hanok_main_hall': main_hall_prop, 'ka_hanji_lamp': lamp_prop}
if __name__ == '__main__': run(ASSETS)
