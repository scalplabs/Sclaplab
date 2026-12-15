"""Set F2: chaebol hillside villa 'KURO MANSION' (original design), walk-in, made for drama scenes.
A two-storey modern villa in white render, travertine and black steel on a lawn above the city: a full-width glass front
(centre panels slide open) onto a teak deck and a 28 m infinity pool with underwater lights and six loungers; the upper
left wing cantilevers out over the deck. Inside: a double-height living room with a cascading crystal chandelier, a
cream leather sofa group on a big rug around a marble coffee table, a black grand piano by the glass, a long marble
media wall with a fireplace slot and a big TV; a floating walnut staircase with a glass rail rising to a mezzanine
that looks down over the living room (the classic "someone shouts from the balcony" shot); a dining room with a 5 m
marble table for 12, linear pendants and a lit glass wine wall; art on the walls; the front pivot door in walnut.
Outside: palms, clipped hedges, garden bollards, a driveway with a white sedan, a city skyline glow far below.
Clips: 'illuminate', 'open' (front glass slides open, pivot door turns), 'sway' (chandelier crystal strands, 8 s loop),
'flythrough' (40 s: high over the pool at dusk -> down over the water -> through the sliding glass -> under the
chandelier -> look at the dining room -> up the stairs -> mezzanine looking down over the living room).
Props also exported alone: ka_cascade_chandelier ('sway'), ka_floating_stair, ka_lounge_sofa_set, ka_banquet_dining,
ka_wine_wall, ka_media_fireplace, ka_infinity_pool, ka_pool_lounger.
run: python3 a_set_mansion.py [name ...]"""
from lm_common import *
from a_set_orbital import gen_boxes, aabb
from a_set_datacenter import quad

U = math.pi / 2
GO = 3.0
FZ = .6                      # ground floor level
XL, XR, Y0, Y1 = -18.0, 15.5, 0.0, 20.0
XW = XL + 4 * (XR - XL) / 12     # left wing / living boundary (a mullion line)
H1, H2 = 3.8, 7.6            # mezzanine level, roof level (above FZ)

RENDER = lambda: mat('MnRender', 0xf2efe9, 0, .8)
TRAV = lambda: mat('MnTravertine', 0xf3ece0, 0, .3, tex='marble_white_col.jpg', rtex='marble_white_rgh.jpg', coat=.25)
STEEL = lambda: mat('MnSteel', 0x16181b, .6, .35)
GLASS = lambda: mat('MnGlass', 0xe6f0f6, 0, .02, transm=1, alpha=.14, ior=1.45, double=True)
WALNUT = lambda: mat('MnWalnut', 0xffffff, 0, .45, tex='wood_walnut_col.jpg', ntex='wood_walnut_nrm.jpg', nstr=.4, coat=.2)
TEAK = lambda: mat('MnTeak', 0xffffff, 0, .6, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.5)
MARBLE = lambda: mat('MnMarble', 0xffffff, 0, .12, tex='marble_white_col.jpg', coat=.6)
DMARBLE = lambda: mat('MnBlackMarble', 0x15161a, 0, .12, coat=.7)
LEATHER = lambda: mat('MnLeather', 0xe8dcc8, 0, .5, ntex='leather_gray_nrm.jpg', nstr=.5)
BRASS = lambda: mat('MnBrass', 0xc9a45a, 1, .25)
CRYSTAL = lambda: mat('MnCrystal', 0xffffff, 0, .0, transm=1, ior=1.9, alpha=.6, emit=0xfff2d8, emit_s=.25)
WARM = lambda s=6: M_glow(f'MnWarm{s}', 0xffc98a, s)

def uvb(o, s=2.0): uv_box(o, s); return o

# ---------- chandelier ----------
def cascade_chandelier(rt, R=1.6, L=3.2, n=180, seed=4):
    """ring canopy with n crystal strands of varying length (cascading cone), 3 sway groups"""
    rnd = random.Random(seed)
    cyl('cc_canopy', R + .1, .12, (0, 0, -.12), BRASS(), rt, 64)
    torus('cc_ring', R, .035, (0, 0, -.16), BRASS(), rt, 96, 8)
    torus('cc_ring2', R * .55, .03, (0, 0, -.16), BRASS(), rt, 64, 8)
    lt = node('cc_glow', rt)
    cyl('cc_light', R - .05, .02, (0, 0, -.15), WARM(4), lt, 64)
    groups = [node(f'cc_g{g}', rt) for g in range(3)]
    beads = [[] for _ in range(3)]
    for k in range(n):
        rr = R * math.sqrt(rnd.uniform(.02, 1)); a = rnd.uniform(0, 2 * math.pi)
        x, y = rr * math.cos(a), rr * math.sin(a)
        ln = L * (1 - .7 * (rr / R) ** 1.5) * rnd.uniform(.85, 1.05)
        g = k % 3; nb = int(ln / .11)
        for b in range(nb):
            z = -.2 - b * .11
            sz = .022 if b < nb - 1 else .045
            beads[g].append((Vector((x, y, z)), Vector((sz, 0, 0)), Vector((0, sz, 0)), Vector((0, 0, sz * 1.5))))
    for g in range(3):
        gen_boxes(f'cc_strands{g}', beads[g], CRYSTAL(), groups[g])
        clip(groups[g], 'sway', 'rotation_euler', cyck(8, [(.006 * (g + 1), 0, 0), (0, .006, .01), (-.006, 0, 0), (0, -.006 * (g + 1), -.01)]))
    for g in range(3):
        sphere(f'cc_bulb{g}', .12, (0, 0, -.9 - g * .7), WARM(8), lt, 16, 8)
    glow_on(lt, .2)

def chandelier_prop(rt):
    h = node('ccp', rt, (0, 0, 4.0)); cascade_chandelier(h); finish(1.0)

# ---------- furniture ----------
def lounge_sofa_set(rt):
    """L sofa + chaise, two lounge chairs, coffee table, rug, side tables, lamp; centred at origin, sofa back at -y"""
    box('ls_rug', (7.0, 5.6, .02), (0, .3, .01), mat('MnRug', 0xcfc4b0, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=.6), rt)
    box('ls_rug_border', (7.2, 5.8, .015), (0, .3, .005), mat('MnRugEdge', 0x4a4038, 0, .9), rt)
    F = LEATHER()
    def seat(name, W, D, loc, rz):
        g = node(name, rt, loc, (0, 0, rz))
        box(f'{name}_base', (W, D, .3), (0, 0, .28), F, g, bev=.06, seg=3)
        box(f'{name}_back', (W, .28, .55), (0, -D / 2 + .14, .66), F, g, bev=.1, seg=3)
        for i in range(max(1, int(W / .9))):
            m = max(1, int(W / .9)); w = W / m
            box(f'{name}_cush{i}', (w - .04, D - .34, .16), (-W / 2 + w * (i + .5), .1, .5), F, g, bev=.07, seg=3)
            box(f'{name}_bcush{i}', (w - .06, .2, .42), (-W / 2 + w * (i + .5), -D / 2 + .38, .74), F, g, bev=.08, seg=3)
        box(f'{name}_plinth', (W - .1, D - .1, .1), (0, 0, .05), mat('MnDark', 0x1a1a1a, 0, .5), g)
        return g
    seat('ls_main', 4.2, 1.1, (0, -1.6, 0), 0)
    seat('ls_side', 2.6, 1.1, (-2.65, .3, 0), -U)
    for s in (-1, 1):
        c = node(f'ls_chair{s}', rt, (1.1 * s + .9, 2.5, 0), (0, 0, math.pi + s * .25))
        box(f'ls_cseat{s}', (.95, .9, .22), (0, 0, .38), F, c, bev=.08, seg=3)
        box(f'ls_cback{s}', (.95, .2, .55), (0, -.4, .7), F, c, bev=.09, seg=3)
        for sx in (-1, 1):
            stick(f'ls_cleg{s}{sx}', (sx * .4, -.35, 0), (sx * .42, -.38, .3), .02, BRASS(), c, 6)
            stick(f'ls_cleg2{s}{sx}', (sx * .4, .35, 0), (sx * .42, .38, .3), .02, BRASS(), c, 6)
    t = box('ls_table', (2.2, 1.2, .12), (0, .3, .38), MARBLE(), rt, bev=.04); uvb(t, 1.5)
    box('ls_table_base', (1.4, .6, .32), (0, .3, .16), DMARBLE(), rt)
    for k, (x, y, c) in enumerate(((-.5, .2, 0x2a5a6a), (.6, .45, 0xc9a45a))):
        lathe(f'ls_vase{k}', [(0, 0), (.08, 0), (.12, .12), (.06, .3), (.05, .34), (0, .34)], (x, y, .44), mat(f'MnVase{k}', c, .2 * k, .3, coat=.5), rt, 24)
    box('ls_books', (.35, .25, .08), (.2, .05, .48), mat('MnBook', 0x8a2a2a, 0, .6), rt)
    for s in (-1, 1):
        cyl(f'ls_side{s}', .28, .5, (s * 2.4, -1.6, 0), BRASS(), rt, 24, r2=.2)
    cyl('ls_lamp_post', .02, 1.5, (2.4, -1.6, .5), BRASS(), rt, 8)
    lp = node('ls_lampglow', rt)
    cyl('ls_lampshade', .25, .3, (2.4, -1.6, 1.85), M_glow('MnShade', 0xfff1dc, 3), lp, 32, r2=.2)
    glow_on(lp, .3)

def sofa_prop(rt): lounge_sofa_set(rt); finish(1.0)

def banquet_dining(rt, n=6):
    """5 m marble table for 2n, chairs, 3 linear pendants (hung from 3.3 m), centrepiece"""
    t = box('bd_top', (5.2, 1.3, .07), (0, 0, .75), MARBLE(), rt, bev=.02); uvb(t, 2)
    for s in (-1, 1): box(f'bd_leg{s}', (.12, 1.0, .71), (s * 1.9, 0, .355), DMARBLE(), rt)
    box('bd_beam', (3.8, .1, .08), (0, 0, .5), DMARBLE(), rt)
    C = mat('MnChairFab', 0x6b5d4f, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.6)
    for i in range(n):
        x = -2.2 + i * 4.4 / (n - 1) if n > 1 else 0
        for s in (-1, 1):
            c = node(f'bd_chair{i}{s}', rt, (x, s * 1.0, 0), (0, 0, 0 if s < 0 else math.pi))
            box(f'bd_cseat{i}{s}', (.5, .5, .1), (0, 0, .47), C, c, bev=.03)
            box(f'bd_cback{i}{s}', (.48, .08, .62), (0, -.24, .82), C, c, bev=.03)
            for sx in (-1, 1):
                for sy in (-1, 1): box(f'bd_cleg{i}{s}{sx}{sy}', (.03, .03, .44), (sx * .21, sy * .21, .22), STEEL(), c)
    for k in range(5):
        x = -1.6 + k * .8
        lathe(f'bd_glass{k}', [(0, 0), (.035, 0), (.005, .01), (.005, .12), (.04, .16), (.045, .24), (0, .2)], (x, .25, .79), GLASS(), rt, 16)
        cyl(f'bd_plate{k}', .14, .015, (x, .35, .79), mat('MnPlate', 0xf8f8f4, 0, .2, coat=.5), rt, 32)
        cyl(f'bd_plate2{k}', .14, .015, (x, -.35, .79), mat('MnPlate', 0xf8f8f4, 0, .2, coat=.5), rt, 32)
    for k in range(3):
        sphere(f'bd_fruit{k}', .07, (-.15 + k * .14, 0, .86), mat('MnFruit', (0xd02a2a, 0x7ab03a, 0xf0a020)[k], 0, .4), rt, 16, 8)
    lathe('bd_bowl', [(0, 0), (.1, 0), (.25, .08), (.27, .1)], (0, 0, .79), BRASS(), rt, 32)
    gl = node('bd_glow', rt)
    for k in range(3):
        x = -1.7 + k * 1.7
        for s in (-1, 1): stick(f'bd_wire{k}{s}', (x + s * .5, 0, 3.3), (x + s * .5, 0, 2.0), .004, STEEL(), rt, 4)
        box(f'bd_pend{k}', (1.3, .1, .06), (x, 0, 1.97), BRASS(), rt, bev=.02)
        box(f'bd_pendl{k}', (1.25, .07, .01), (x, 0, 1.935), WARM(7), gl)
    glow_on(gl, .4)

def dining_prop(rt): banquet_dining(rt); finish(1.0)

def wine_wall(rt, W=6.0, H=3.4):
    """glass-fronted cellar wall, bottles in steel racks, backlit; front faces -y"""
    box('ww_back', (W, .5, H), (0, .25, H / 2), mat('MnDarkWall', 0x22201d, 0, .6), rt)
    gl = node('ww_glow', rt)
    box('ww_backlight', (W - .3, .02, H - .3), (0, .02, H / 2), M_glow('MnWineLight', 0xffd29a, 1.6), gl)
    racks, bottles, necks = [], [], []
    rnd = random.Random(3)
    rows = int((H - .4) / .16)
    for r in range(rows):
        z = .3 + r * .16
        racks.append(aabb((W - .3, .3, .01), (0, -.1, z - .06)))
        for c in range(int((W - .4) / .11)):
            x = -W / 2 + .25 + c * .11
            if rnd.random() < .1: continue
            bottles.append((Vector((x, -.1, z)), Vector((.035, 0, 0)), Vector((0, .13, 0)), Vector((0, 0, .035))))
            necks.append((Vector((x, -.26, z)), Vector((.014, 0, 0)), Vector((0, .04, 0)), Vector((0, 0, .014))))
    for c in range(7): racks.append(aabb((.02, .3, H - .3), (-W / 2 + .15 + c * (W - .3) / 6, -.1, H / 2)))
    gen_boxes('ww_racks', racks, STEEL(), rt)
    gen_boxes('ww_bottles', bottles, mat('MnBottle', 0x1d2a18, .1, .15, coat=.8), rt)
    gen_boxes('ww_necks', necks, mat('MnFoil', 0x7a1a22, .6, .3), rt)
    box('ww_glass', (W, .03, H), (0, -.32, H / 2), GLASS(), rt)
    for c in range(4): box(f'ww_mull{c}', (.04, .05, H), (-W / 2 + c * W / 3, -.33, H / 2), STEEL(), rt)
    glow_on(gl, .3)

def wine_prop(rt): wine_wall(rt); finish(1.0)

def media_fireplace(rt, W=9.0, H=3.4):
    """black marble media wall: long fireplace slot with flames, big TV, walnut shelves; front faces -y"""
    m = box('mf_slab', (W, .4, H), (0, .2, H / 2), DMARBLE(), rt); uvb(m, 3)
    box('mf_hearth', (W, .6, .35), (0, -.1, .175), DMARBLE(), rt)
    fg = node('mf_fire', rt)
    box('mf_slot', (3.6, .05, .45), (-1.8, -.01, .7), mat('MnSoot', 0x050505, 0, .9), rt)
    box('mf_fireglow', (3.4, .02, .08), (-1.8, -.04, .52), M_glow('MnFire', 0xff7a2a, 8), fg)
    rnd = random.Random(2)
    for k in range(14):
        x = -3.4 + k * .23 + rnd.uniform(-.05, .05)
        f = node(f'mf_flame{k}', fg, (x, -.06, .55))
        sphere(f'mf_flames{k}', .07, (0, 0, .1), M_glow('MnFlame', 0xffa040, 6), f, 10, 6, (1, .4, 2.2))
        clip(f, 'flicker', 'scale', cyck(.6 + rnd.uniform(0, .4), [(1, 1, 1), (.9, 1, 1.25), (1.05, 1, .85), (.95, 1, 1.1)]))
    tv = node('mf_tv', rt, (1.9, -.05, 1.25))
    box('mf_tvframe', (2.6, .06, 1.5), (0, 0, .75), mat('MnTv', 0x0b0b0c, .3, .3), tv)
    tg = node('mf_tvglow', tv)
    quad('mf_tvscr', 2.5, 1.4, mat('MnTvScr', 0x000000, 0, .2, emit=0xffffff, emit_s=1.0, tex='scifi_screen_b.jpg', emit_tex=True), tg, (0, -.035, .05))
    glow_on(tg, .5)
    for k in range(3):
        box(f'mf_shelf{k}', (1.2, .3, .05), (W / 2 - .8, -.15, 1.0 + k * .7), WALNUT(), rt)
        box(f'mf_shelfobj{k}', (.3, .2, .2), (W / 2 - .9 + .2 * k, -.15, 1.13 + k * .7), mat(f'MnObj{k}', (0xc9a45a, 0xf2efe9, 0x2a5a6a)[k], .5 * (k == 0), .3), rt)
    lg = node('mf_ledglow', rt)
    box('mf_led', (W - .2, .02, .02), (0, -.02, H - .05), WARM(5), lg); glow_on(lg, .4)

def fireplace_prop(rt): media_fireplace(rt); finish(1.0)

# ---------- staircase ----------
def floating_stair(rt, n=20, rise=.19, run=.52, w=1.4, rail_side=-1):
    """walnut treads cantilevered from a wall on +x, climbing +y; glass rail on -x; returns top (y, z)"""
    T = []
    for i in range(n):
        T.append(aabb((w, run + .04, .08), (0, i * run + run / 2, (i + 1) * rise - .04)))
    st = gen_boxes('fs_treads', T, WALNUT(), rt); uv_box(st, 1.0)
    lg = node('fs_glow', rt)
    L = [aabb((w - .1, .02, .01), (0, i * run + .05, (i + 1) * rise - .085)) for i in range(n)]
    gen_boxes('fs_leds', L, WARM(3), lg); glow_on(lg, .3)
    # glass rail: one sheared slab
    x = rail_side * (w / 2 - .03); y1 = n * run; z1 = n * rise
    verts = [(x - .01, 0, 0), (x - .01, y1, z1), (x - .01, y1, z1 + 1.0), (x - .01, 0, 1.0), (x + .01, 0, 0), (x + .01, y1, z1), (x + .01, y1, z1 + 1.0), (x + .01, 0, 1.0)]
    faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)]
    mesh_obj('fs_glassrail', verts, faces, GLASS(), rt)
    L = math.hypot(y1, z1)
    stick('fs_handrail', (x, 0, 1.02), (x, y1, z1 + 1.02), .025, BRASS(), rt, 8)
    return y1, z1

def stair_prop(rt):
    floating_stair(rt)
    box('fsp_wall', (.2, 11, 4.6), (.8, 5.2, 2.3), WALNUT(), rt); finish(1.0)

# ---------- pool ----------
def infinity_pool(rt, W=28.0, D=8.0, depth=1.3, lights=True):
    """pool centred at origin, water top at z 0, infinity edge on -y; coping, underwater lights"""
    TILE = mat('MnPoolTile', 0x7fc9d8, 0, .25, coat=.5)
    walls = [aabb((W, D, .3), (0, 0, -depth - .15)), aabb((.3, D, depth + .3), (-W / 2 - .15, 0, -depth / 2 - .15)),
             aabb((.3, D, depth + .3), (W / 2 + .15, 0, -depth / 2 - .15)), aabb((W + .6, .3, depth + .3), (0, D / 2 + .15, -depth / 2 - .15)),
             aabb((W + .6, .3, depth + .25), (0, -D / 2 - .15, -depth / 2 - .175))]
    gen_boxes('ip_basin', walls, TILE, rt)
    cop = [aabb((W + 1.4, .7, .08), (0, D / 2 + .35, .04)), aabb((.7, D, .08), (-W / 2 - .35, 0, .04)), aabb((.7, D, .08), (W / 2 + .35, 0, .04))]
    gen_boxes('ip_coping', cop, TRAV(), rt)
    box('ip_catch', (W + .6, 1.0, .4), (0, -D / 2 - .8, -.4), mat('MnDarkStone', 0x2a2c30, 0, .4), rt)
    wt = box('ip_water', (W, D + .3, .02), (0, -.15, -.02), mat('MnWater', 0x1f8db0, 0, .02, transm=1, alpha=.55, ior=1.33, ntex='water_nrm.jpg', nstr=.35), rt)
    uv_box(wt, 3.0)
    if lights:
        lg = node('ip_glow', rt)
        for s in (-1, 1):
            for k in range(7):
                x = -W / 2 + 2 + k * (W - 4) / 6
                cyl(f'ip_light{s}{k}', .14, .02, (x, s * (D / 2 - .01), -.7), M_glow('MnPoolLight', 0xbff4ff, 8), lg, 16, rot=(U, 0, 0))
        glow_on(lg, .5)

def pool_prop(rt): infinity_pool(rt); finish(1.0)

def pool_lounger(rt, umbrella=True):
    F = mat('MnCushion', 0xf4efe6, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.5)
    box('pl_frame', (.75, 2.0, .2), (0, 0, .2), TEAK(), rt, bev=.02)
    box('pl_pad', (.7, 1.35, .1), (0, -.3, .35), F, rt, bev=.04)
    box('pl_back', (.7, .75, .1), (0, .62, .55), F, rt, bev=.04, rot=(-.7, 0, 0))
    box('pl_towel', (.5, .6, .02), (0, -.5, .41), mat('MnTowel', 0x2a5a8a, 0, .9), rt)
    if umbrella:
        u = node('pl_umb', rt, (.75, .4, 0))
        cyl('pl_upole', .03, 2.4, (0, 0, 0), TEAK(), u, 8)
        lathe('pl_ucanopy', [(0, 2.5), (1.3, 2.15), (1.32, 2.12), (0, 2.42)], (0, 0, 0), mat('MnCanvas', 0xefe8da, 0, .9, double=True), u, 8, smooth=False)
        cyl('pl_ubase', .25, .08, (0, 0, 0), STEEL(), u, 16)

def lounger_prop(rt): pool_lounger(rt); rest(0)

# ---------- the set ----------
def mansion(rt):
    random.seed(8); rnd = random.Random(8)
    # site
    lw = box('mn_lawn', (110, 90, .1), (0, 0, -.05), mat('MnLawn', 0xffffff, 0, .9, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=.6), rt)
    uv_box(lw, 4.0)
    # plinth / deck
    pl = box('mn_plinth', (XR - XL + 6, Y1 - Y0 + 4, FZ), (XL + (XR - XL) / 2, Y0 + (Y1 - Y0) / 2 + 1, FZ / 2), TRAV(), rt); uvb(pl, 3)
    dk = box('mn_deck', (XR - XL + 6, 7.0, FZ), (XL + (XR - XL) / 2, -3.5, FZ / 2), TEAK(), rt); uvb(dk, 2)
    pn = node('mn_pool', rt, (-1.25, -11.6, FZ)); infinity_pool(pn)
    ring = [aabb((5.05, 9.6, FZ), (XL - 3 + 2.525, -11.6, FZ / 2)), aabb((5.05, 9.6, FZ), (XR + 3 - 2.525, -11.6, FZ / 2)),
            aabb((XR - XL + 6, .9, FZ), (XL + (XR - XL) / 2, -6.85, FZ / 2))]
    gen_boxes('mn_pool_surround', ring, TRAV(), rt)
    # loungers on the deck
    for k in range(6):
        place(pool_lounger, rt, f'mn_lounger{k}', (-13.0 + k * 4.6, -4.3, FZ), rz=math.pi, umbrella=(k % 2 == 0))
    # ---- shell ----
    floor = box('mn_floor', (XR - XL, Y1 - Y0, .04), ((XL + XR) / 2, (Y0 + Y1) / 2, FZ + .02), TRAV(), rt); uvb(floor, 2.5)
    W = [aabb((.4, Y1 - Y0, H2 + .4), (XL - .2, (Y0 + Y1) / 2, FZ + (H2 + .4) / 2)),
         aabb((.4, Y1 - Y0, H2 + .4), (XR + .2, (Y0 + Y1) / 2, FZ + (H2 + .4) / 2)),
         aabb((XR - XL + .8, .4, H2 + .4), ((XL + XR) / 2, Y1 + .2, FZ + (H2 + .4) / 2))]
    gen_boxes('mn_walls', W, RENDER(), rt)
    # upper slabs: left wing (cantilevered 3 m), mezzanine strip at back
    up = [aabb((XW - XL, Y1 - Y0 + 3, .35), ((XL + XW) / 2, (Y0 - 3 + Y1) / 2, FZ + H1 - .175)),
          aabb((XR - XW, Y1 - 14.0, .35), ((XR + XW) / 2, 17.0, FZ + H1 - .175))]
    gen_boxes('mn_upper', up, RENDER(), rt)
    box('mn_upper_floor', (XR - XW, 6.0, .02), ((XR + XW) / 2, 17.0, FZ + H1 + .01), WALNUT(), rt)
    box('mn_upper_floor2', (XW - XL, Y1 - Y0 + 3, .02), ((XL + XW) / 2, (Y0 - 3 + Y1) / 2, FZ + H1 + .01), WALNUT(), rt)
    # roof with overhang
    rf = [aabb((XR - XL + 3, Y1 - Y0 + 6, .4), ((XL + XR) / 2, (Y0 + Y1) / 2 - 1.5, FZ + H2 + .2))]
    gen_boxes('mn_roof', rf, RENDER(), rt)
    box('mn_roof_fascia', (XR - XL + 3.1, .1, .5), ((XL + XR) / 2, Y0 - 4.55, FZ + H2 + .2), STEEL(), rt)
    box('mn_ceiling', (XR - XL, Y1 - Y0 + 3, .02), ((XL + XR) / 2, (Y0 + Y1) / 2 - 1.5, FZ + H2 - .01), mat('MnCeiling', 0xfaf8f4, 0, .8), rt)
    # cove lights in ceiling
    cg = node('mn_cove', rt)
    for x in (-5.5, 9.5):
        box(f'mn_cove{x}', (.05, 13.5, .02), (x, 7.0, FZ + H2 - .03), WARM(5), cg)
    for x in range(-16, -6, 3):
        for y in (2, 6, 10, 14, 18):
            cyl(f'mn_dl{x}{y}', .07, .02, (x + .5, y, FZ + H1 - .37), WARM(9), cg, 16)
    glow_on(cg, .2)
    # ---- front glass (y = 0) ----
    fr, gl = [], []
    xs = [XL + i * (XR - XL) / 12 for i in range(13)]
    for i, x in enumerate(xs):
        if i == 6: fr.append(aabb((.08, .14, H2 - H1), (x, Y0, FZ + H1 + (H2 - H1) / 2))); continue
        fr.append(aabb((.08, .14, H2), (x, Y0, FZ + H2 / 2)))
    fr += [aabb((XR - XL, .14, .1), ((XL + XR) / 2, Y0, FZ + .05)), aabb((XR - XL, .14, .12), ((XL + XR) / 2, Y0, FZ + H1))]
    gen_boxes('mn_front_frame', fr, STEEL(), rt)
    for i in range(12):
        x = (xs[i] + xs[i + 1]) / 2; w = xs[i + 1] - xs[i] - .08
        if i not in (5, 6): gl.append(aabb((w, .03, H1 - .12), (x, Y0, FZ + (H1 - .12) / 2 + .06)))
        gl.append(aabb((w, .03, H2 - H1 - .1), (x, Y0 - 3.0 if x < XW else Y0, FZ + H1 + (H2 - H1) / 2)))
    gen_boxes('mn_front_glass', gl, GLASS(), rt)
    # cantilevered upper front of the left wing (glass at y -3) + side frames
    cf = [aabb((.12, .14, H2 - H1), (x, -3.0, FZ + H1 + (H2 - H1) / 2)) for x in xs if x <= XW + .01]
    cf += [aabb((XW - XL, .14, .12), ((XL + XW) / 2, -3.0, FZ + H2 - .06)), aabb((XW - XL, .14, .12), ((XL + XW) / 2, -3.0, FZ + H1 + .06))]
    gen_boxes('mn_cant_frame', cf, STEEL(), rt)
    box('mn_cant_side', (.3, 3.0, H2 - H1), (XW, -1.5, FZ + H1 + (H2 - H1) / 2), RENDER(), rt)
    box('mn_cant_side2', (.4, 3.0, H2 - H1 + .4), (XL - .2, -1.5, FZ + H1 + (H2 - H1 + .4) / 2), RENDER(), rt)
    # sliding centre panels (open)
    xa, xb = xs[5], xs[7]; w = (xb - xa) / 2 - .06
    for s, x in ((-1, xa + w / 2 + .04), (1, xb - w / 2 - .04)):
        p = node(f'mn_slider{s}', rt, (x, Y0 - .1, FZ))
        box(f'mn_slider_glass{s}', (w, .03, H1 - .12), (0, 0, (H1 - .12) / 2 + .06), GLASS(), p)
        box(f'mn_slider_fr{s}', (w + .04, .06, .06), (0, 0, H1 - .07), STEEL(), p)
        box(f'mn_slider_fr2{s}', (.05, .06, H1 - .12), (-s * w / 2, 0, (H1 - .12) / 2 + .06), STEEL(), p)
        box(f'mn_slider_handle{s}', (.03, .05, 1.2), (-s * (w / 2 - .12), -.05, 1.1), BRASS(), p)
        k = [(0, (x, Y0 - .1, FZ)), (GO, (x, Y0 - .1, FZ)), (GO + 2.5, (x + s * (w - .1), Y0 - .1, FZ))]
        clip(p, 'open', 'location', k)
        clip(p, 'flythrough', 'location', [(0, (x, Y0 - .1, FZ)), (11.0, (x, Y0 - .1, FZ)), (13.0, (x + s * (w - .1), Y0 - .1, FZ)), (40, (x + s * (w - .1), Y0 - .1, FZ))])
    # curtains at the side panels
    from furn import curtain
    for k, x in enumerate((XL + 1.2, XR - 2.6)):
        curtain(f'mn_curtain{k}', 1.6, H1 - .2, mat('MnSheer', 0xf6f1e8, 0, .9, alpha=.75, double=True), rt, (x, Y0 + .25, FZ + .1), seed=k)
    # ---- living room ----
    lr = node('mn_living', rt, (2.0, 7.2, FZ + .04)); lounge_sofa_set(lr)
    ch = node('mn_chandelier', rt, (2.0, 7.4, FZ + H2 - .02)); cascade_chandelier(ch, 1.7, 3.4, 220)
    from a_music import grand_piano
    place(grand_piano, rt, 'mn_piano', (-3.8, 3.0, FZ + .04), rz=.5, sc=1.25)
    mf = node('mn_media', rt, (2.0, 13.8, FZ + .04)); media_fireplace(mf, 11.0, H1 - .4)
    # mezzanine glass balustrade + fascia
    box('mn_mezz_fascia', (XR - XW, .1, .4), ((XR + XW) / 2, 13.97, FZ + H1 - .2), RENDER(), rt)
    box('mn_mezz_glass', (XR - XW - 3.6, .03, 1.05), ((XR + XW) / 2 - 1.8, 14.05, FZ + H1 + .53), GLASS(), rt)
    stick('mn_mezz_rail', (XW, 14.05, FZ + H1 + 1.08), (XR - 3.6, 14.05, FZ + H1 + 1.08), .025, BRASS(), rt, 8)
    for k, x in enumerate((-2.0, 5.0)):
        d = node(f'mn_bed_door{k}', rt, (x, Y1 - .02, FZ + H1))
        box(f'mn_bdoor{k}', (1.2, .06, 2.6), (0, 0, 1.3), WALNUT(), d)
        box(f'mn_bdoorh{k}', (.03, .06, .5), (.45, -.06, 1.1), BRASS(), d)
    from a_museum import framed_painting
    for k, (x, y, z, rz, W_, H_) in enumerate(((8.0, Y1 - .06, FZ + H1 + 1.9, 0, 3.0, 2.0), (XL + .08, 7.0, FZ + 2.0, U, 2.4, 1.6), (XR - .08, 17.0, FZ + H1 + 1.8, -U, 2.0, 1.4))):
        place(framed_painting, rt, f'mn_art{k}', (x, y, z), rz=rz, W=W_, H=H_)
    # sculpture plinth
    box('mn_plinth_art', (.6, .6, 1.0), (-5.0, 11.5, FZ + .54), MARBLE(), rt)
    torus('mn_sculpt', .35, .08, (-5.0, 11.5, FZ + 1.45), BRASS(), rt, 48, 12, rot=(U, 0, .6))
    # ---- staircase on the right ----
    sn = node('mn_stair', rt, (13.6, 3.2, FZ + .04)); top = floating_stair(sn, 20, (H1) / 20, .52, 1.6, -1)
    sw = box('mn_stairwall', (.3, 11.5, H2), (14.6, 8.5, FZ + H2 / 2), WALNUT(), rt); uv_box(sw, 1.5)
    box('mn_landing', (2.4, 3.0, .3), (13.6, 15.4, FZ + H1 - .15), RENDER(), rt)
    # ---- dining room (left wing) ----
    dn = node('mn_dining', rt, (-12.0, 8.0, FZ + .04)); banquet_dining(dn, 6)
    ww = node('mn_wine', rt, (-12.0, Y1 - .5, FZ + .04)); wine_wall(ww, 8.0, H1 - .5)
    # rugs and plants
    from a_museum import potted_palm
    for k, (x, y) in enumerate(((-6.8, 1.2), (11.5, 1.2), (-17.0, 1.2), (12.0, 13.0))):
        place(potted_palm, rt, f'mn_plant{k}', (x, y, FZ + .04), sc=.9)
    # back pivot door (to the driveway)
    dv = node('mn_pivot', rt, (9.0, Y1 - .05, FZ))
    box('mn_pivot_leaf', (1.8, .12, 3.4), (.0, 0, 1.7), WALNUT(), dv)
    box('mn_pivot_pull', (.05, .1, 2.0), (.7, -.1, 1.7), BRASS(), dv)
    clip(dv, 'open', 'rotation_euler', [(0, (0, 0, 0)), (GO, (0, 0, 0)), (GO + 2, (0, 0, 1.3))])
    # ---- garden ----
    from a_diorama import palm_tree
    for k, (x, y) in enumerate(((-26, -6), (-24, 6), (23, -8), (25, 14), (-27, 18))):
        place(palm_tree, rt, f'mn_palm{k}', (x, y, 0), rz=rnd.uniform(0, 6.28), H=rnd.uniform(7, 9.5), seed=30 + k)
    hed = []
    for x in range(-44, 45, 2):
        hed.append(aabb((2.0, 1.2, 1.4), (x, -32, .7)))
    for y in range(-30, 30, 2):
        for s in (-1, 1): hed.append(aabb((1.2, 2.0, 1.4), (s * 44, y, .7)))
    gen_boxes('mn_hedges', hed, mat('MnHedge', 0x3f6a2e, 0, .9, ntex='grass_nrm.jpg', nstr=1.2), rt)
    bg = node('mn_bollards', rt)
    for k in range(10):
        x = -20 + k * 4.4
        cyl(f'mn_boll{k}', .1, .7, (x, -18.5, 0), STEEL(), rt, 12)
        cyl(f'mn_bollg{k}', .085, .12, (x, -18.5, .55), WARM(6), bg, 12)
    glow_on(bg, .2)
    drv = box('mn_drive', (6, 40, .04), (22, 18, .02), mat('MnDrive', 0x8a8580, 0, .8, tex='concrete_col.jpg'), rt); uvb(drv, 3)
    from a_outdoor import car
    place(car, rt, 'mn_car', (22, 22, 0), rz=.1, sc=1.25)
    # distant city glow below the hill (a ring of lit blocks far away)
    cityg = node('mn_city', rt)
    blocks = []
    for k in range(260):
        a = rnd.uniform(-2.3, -.8); r = rnd.uniform(180, 320)
        x, y = r * math.cos(a), r * math.sin(a)
        h = rnd.uniform(6, 40)
        blocks.append(aabb((rnd.uniform(4, 10), rnd.uniform(4, 10), h), (x, y, -40 + h / 2)))
    gen_boxes('mn_city_blocks', blocks, mat('MnCity', 0x101522, 0, .6, emit=0xffc27a, emit_s=.6), cityg)
    box('mn_hill_edge', (200, 20, 40), (0, -45, -20.2), mat('MnHill', 0x24331c, 0, .9), rt)
    glow_on(cityg, .0)
    E = FZ + 1.65
    flycam(rt, [(0, (-6, -46, 18), (U - .35, 0, -.12)), (5.0, (-2, -28, 6.5), (U - .18, 0, -.05)), (9.0, (-1.25, -12, 2.6), (U - .04, 0, 0)),
                (12.5, (-1.25, -1.5, E), (U, 0, 0)), (16.0, (1.0, 4.0, E + .3), (U + .25, 0, .2)), (19.0, (-2.0, 7.0, E), (U, 0, U * .85)),
                (23.0, (6.0, 2.5, E), (U, 0, -U * .6)), (26.0, (13.4, 2.6, E + .2), (U, 0, 0)), (31.0, (13.4, 12.5, FZ + H1 + 1.4), (U, 0, 0)),
                (34.0, (10.0, 15.2, FZ + H1 + 1.65), (U - .2, 0, U * .9)), (40.0, (4.0, 15.4, FZ + H1 + 1.7), (U - .35, 0, math.pi * .95))])
    finish(2.0)
mansion.keep_origin = True

ASSETS = {'ka_set_mansion': mansion, 'ka_cascade_chandelier': chandelier_prop, 'ka_floating_stair': stair_prop, 'ka_lounge_sofa_set': sofa_prop,
          'ka_banquet_dining': dining_prop, 'ka_wine_wall': wine_prop, 'ka_media_fireplace': fireplace_prop, 'ka_infinity_pool': pool_prop,
          'ka_pool_lounger': lounger_prop}
if __name__ == '__main__': run(ASSETS)
