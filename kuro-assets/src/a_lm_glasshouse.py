"""Landmark 9: 'KURO GLASSHOUSE', a Victorian-style palm house (original design; real scale: central glass dome r 13 m,
apex ~25 m with a lantern, two barrel-vaulted wings 26 m long, total length ~84 m).
Outside: formal parterre with box-hedge knots, lawns, gravel paths, a reflecting pool with jets, vintage lamps.
Inside: white-painted iron ribs and clear glass everywhere, a two-tier fountain in a lily pond under the dome, raised beds
of palms, banana plants, tree ferns, bromeliads and flowers, an iron spiral stair up to a ring gallery at 7 m,
hanging baskets, benches, butterflies; the west wing is a tropical fern walk, the east wing a desert house with cacti
and agaves on gravel, and potting tables along the walls.
Clips: 'illuminate' (lamps and string lights on the ribs), 'open' (entrance doors), 'spray' (fountains),
'flutter' (butterflies), 'flythrough' (26 s: across the reflecting pool -> doors open -> past the fountain ->
up to gallery level circling the dome -> down the desert wing).
Props also exported alone: ka_banana_plant, ka_tree_fern, ka_cactus_group, ka_iron_spiral_stair, ka_hanging_basket,
ka_bromeliad_bed.
run: python3 a_lm_glasshouse.py [name ...]"""
from lm_common import *
import bmesh
from a_diorama import palm_tree
from a_animals import butterfly
from a_light import street_lamp_vintage
from a_water import fountain, M_water
from a_outdoor import park_bench
from a_nature2 import summer_tree

U = math.pi / 2
IRON = lambda: mat('GhIron', 0xeeeee8, .25, .4)
GLS = lambda: mat('GhGlass', 0xe6f3ec, 0, .03, transm=1.0, ior=1.45)
STONE = lambda: mat('GhStone', 0xcfc6b4, 0, .75)
BRICK = lambda: mat('GhBrick', 0x8f4a36, 0, .85)
TILE = lambda: mat('GhFloorTile', 0xb9a48a, 0, .6)
TILE2 = lambda: mat('GhFloorTile2', 0x6e4a36, 0, .6)
GRAVEL = lambda: mat('GhGravel', 0xc8b896, 0, .95)
SOIL = lambda: mat('GhSoil', 0x3a2618, 0, 1)
LAWN = lambda: mat('GhLawn', 0x4f8a3a, 0, .9)
HEDGE = lambda: mat('GhHedge', 0x2f5e2a, 0, .85)
LEAF = lambda: mat('GhLeaf', 0x3d7a34, 0, .6, double=True)
LEAF2 = lambda: mat('GhLeafLight', 0x6aa543, 0, .6, double=True)
LEAFD = lambda: mat('GhLeafDark', 0x24502a, 0, .6, double=True)
BULB = lambda: M_glow('GhBulb', 0xffd9a0, 6)

R, ZD = 13.0, 9.0          # dome radius, drum top
WX0, WX1, WW, WH = 12.2, 38.0, 7.0, 6.0   # wings: x from WX0 to WX1, half width WW, wall height WH (vault radius WW)

# ------------------------------------------------------------------ helpers
def leaf_blade(mb, base, d, L, W, droop, side_up=Vector((0, 0, 1)), n=8):
    """one long strap/oval leaf as a strip of quads, base point, direction d (unit, horizontal-ish)"""
    sd = d.cross(side_up).normalized()
    pts = []
    for j in range(n + 1):
        t = j / n
        c = base + d * (L * t) + Vector((0, 0, L * (.35 * t - droop * t * t)))
        w = W * math.sin(math.pi * min(.98, t * .95 + .02)) * (1 - .3 * t)
        pts.append((c - sd * w, c + sd * w, c + Vector((0, 0, .02 * W))))
    for j in range(n):
        a0, b0, m0 = pts[j]; a1, b1, m1 = pts[j + 1]
        mb.quad([tuple(a0), tuple(a1), tuple(m1), tuple(m0)], 0)
        mb.quad([tuple(m0), tuple(m1), tuple(b1), tuple(b0)], 0)

def royal_palm(rt, H=10.0, seed=1, lean=.5):
    """tall feather palm: ringed grey trunk, green crownshaft, 16 arching fronds with drooping leaflets"""
    rnd = random.Random(seed)
    bark = mat('GhPalmTrunk', 0x857a68, 0, .9)
    lx, ly = rnd.uniform(-1, 1) * lean, rnd.uniform(-1, 1) * lean
    P = lambda t: Vector((lx * t * t, ly * t * t, H * t))
    tr = tube('rp_trunk', [tuple(P(k / 12)) for k in range(13)], .24, bark, rt, 14)
    for k in range(1, 14):
        z = k * H * .065
        t = z / H; c = P(t)
        torus(f'rp_ring{k}', .245 - .01 * t, .012, tuple(c), mat('GhPalmRing', 0x7a746a, 0, .9), rt, 14, 4)
    top = P(1.0)
    cyl('rp_crownshaft', .2, 1.6, tuple(top), mat('GhCrownshaft', 0x6f8a3a, 0, .5), rt, 14, r2=.15)
    hub = top + Vector((0, 0, 1.6))
    mb = MB()
    for k in range(16):
        a = k * 2 * math.pi / 16 + rnd.uniform(-.12, .12); L = rnd.uniform(3.0, 3.8); up = rnd.uniform(.5, 1.1) if k % 2 else rnd.uniform(.1, .4)
        d = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-d.y, d.x, 0))
        sp = [hub + d * (L * t) + Vector((0, 0, up * L * t - 1.15 * L * t * t)) for t in [j / 20 for j in range(21)]]
        for j in range(20):
            mb.quad([tuple(sp[j] + side * .025), tuple(sp[j + 1] + side * .02), tuple(sp[j + 1] - side * .02), tuple(sp[j] - side * .025)], 0)
        for j in range(2, 20):
            p = sp[j]; ll = .75 * math.sin(math.pi * (j / 20) * .95 + .1); tg = (sp[j + 1] - sp[j]).normalized()
            for sg in (-1, 1):
                tip = p + side * sg * ll * .8 + tg * ll * .35 - Vector((0, 0, ll * .55))
                w = tg * .035
                mb.quad([tuple(p - w), tuple(p + w), tuple(tip + w * .3), tuple(tip - w * .3)], 0)
    mb.done('rp_fronds', [mat('GhPalmLeaf', 0x3f7a2e, 0, .55, double=True)], rt, uv=0)
    rest(0)
royal_palm.keep_origin = True

def banana_plant(rt, H=3.2, seed=1):
    rnd = random.Random(seed)
    stem = mat('GhBananaStem', 0x6f8a3a, 0, .7)
    cyl('bn_stem', .16, H * .55, (0, 0, 0), stem, rt, 12, r2=.11)
    mb = MB()
    for k in range(9):
        a = k * 2.4 + rnd.uniform(-.2, .2); el = rnd.uniform(.35, .75)
        d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
        base = Vector((0, 0, H * .5 + rnd.uniform(0, .25)))
        L = rnd.uniform(1.6, 2.3)
        leaf_blade(mb, base, d, L, rnd.uniform(.28, .38), rnd.uniform(.6, 1.0), n=10)
    mb.done('bn_leaves', [LEAF2()], rt, uv=0)
    sphere('bn_bud', .12, (.2, 0, H * .42), mat('GhBananaBud', 0x6b2a3a, 0, .5), rt, 12, 8, (1, 1, 1.6))
    for k in range(5): sphere(f'bn_fruit{k}', .05, (.16 + .04 * math.cos(k), .04 * math.sin(k * 1.7), H * .5 + k * .05), mat('GhBanana', 0x9fb23a, 0, .5), rt, 8, 6, (1, 1, 2.2))
    rest(0)
banana_plant.keep_origin = True

def tree_fern(rt, H=3.0, seed=2):
    rnd = random.Random(seed)
    bark = mat('GhFernTrunk', 0x3b2c22, 0, .95)
    pts = [(rnd.uniform(-.05, .05) * t, rnd.uniform(-.05, .05) * t, H * t) for t in [k / 6 for k in range(7)]]
    tube('tf_trunk', pts, .14, bark, rt, 10)
    top = Vector(pts[-1])
    mb = MB()
    for k in range(14):
        a = k * 2 * math.pi / 14 + rnd.uniform(-.15, .15); L = rnd.uniform(1.6, 2.2); up = rnd.uniform(.4, .8)
        d = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-d.y, d.x, 0))
        sp = [top + d * (L * t) + Vector((0, 0, up * L * t - 1.25 * L * t * t)) for t in [j / 24 for j in range(25)]]
        for j in range(24):
            mb.quad([tuple(sp[j] + side * .015), tuple(sp[j + 1] + side * .01), tuple(sp[j + 1] - side * .01), tuple(sp[j] - side * .015)], 0)
        for j in range(1, 24):
            p = sp[j]; ll = .34 * math.sin(math.pi * j / 24); tg = (sp[j + 1] - p).normalized()
            for sg in (-1, 1):
                tip = p + side * sg * ll + tg * ll * .3 - Vector((0, 0, ll * .3)); w = tg * .03
                mb.quad([tuple(p - w), tuple(p + w), tuple(tip + w * .4), tuple(tip - w * .4)], 0)
    mb.done('tf_fronds', [LEAF()], rt, uv=0)
    for k in range(5):
        a = k * 1.3
        tube(f'tf_fiddle{k}', [tuple(top + Vector((math.cos(a) * .08 * t, math.sin(a) * .08 * t, .1 + .2 * t))) for t in (0, .5, 1)], .025, mat('GhFiddle', 0x7a6a2a, 0, .7), rt, 6)
    rest(0)
tree_fern.keep_origin = True

def cactus(name, parent, loc, H, r, arms, rnd, m):
    n = node(name, parent, loc)
    cyl(f'{name}_t', r, H - r, (0, 0, 0), m, n, 16, smooth=True)
    sphere(f'{name}_top', r, (0, 0, H - r), m, n, 16, 8)
    for k in range(arms):
        a = rnd.uniform(0, 2 * math.pi); z0 = rnd.uniform(H * .3, H * .6); ra = r * .7; L = rnd.uniform(.3, .55) * H
        d = Vector((math.cos(a), math.sin(a), 0))
        p0 = Vector((0, 0, z0)); p1 = p0 + d * (r + ra * 1.6); p2 = p1 + Vector((0, 0, L))
        tube(f'{name}_arm{k}', [tuple(p0), tuple(p0 + d * r * 1.2 + Vector((0, 0, ra * .3))), tuple(p1 + Vector((0, 0, ra))), tuple(p2)], ra, m, n, 12)
        sphere(f'{name}_armtop{k}', ra, tuple(p2), m, n, 12, 6)
    for k in range(3):
        a = rnd.uniform(0, 6.3)
        sphere(f'{name}_flower{k}', r * .22, (math.cos(a) * r * .5, math.sin(a) * r * .5, H - r * .2), mat('GhCactusFlower', 0xe8508a, 0, .5), n, 8, 6)
    return n

def agave(name, parent, loc, s, rnd):
    n = node(name, parent, loc); n.scale = (s,) * 3
    mb = MB()
    for k in range(18):
        a = k * 2.4; el = .5 + .5 * (k % 3) / 3
        d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
        leaf_blade(mb, Vector((0, 0, .05)), d, rnd.uniform(.7, 1.0), .09, .2, n=6)
    mb.done(f'{name}_l', [mat('GhAgave', 0x7a9c8a, 0, .5, double=True)], n, uv=0)
    return n

def cactus_group(rt, seed=5):
    rnd = random.Random(seed)
    cm = mat('GhCactus', 0x4d7a3e, 0, .55)
    cyl('cg_gravel', 2.2, .05, (0, 0, 0), GRAVEL(), rt, 32)
    cactus('cg_saguaro', rt, (0, .3, .05), 3.2, .22, 3, rnd, cm)
    cactus('cg_col', rt, (-1.1, -.4, .05), 1.6, .14, 1, rnd, cm)
    for k in range(5):
        a = k * 1.25 + .3; d = rnd.uniform(.9, 1.7)
        sphere(f'cg_barrel{k}', rnd.uniform(.2, .32), (math.cos(a) * d, math.sin(a) * d, .2), mat('GhBarrelCactus', 0x5a8a3a, 0, .6), rt, 16, 10, (1, 1, .9))
        sphere(f'cg_bflower{k}', .06, (math.cos(a) * d, math.sin(a) * d, .45), mat('GhCactusFlowerY', 0xf2c23a, 0, .5), rt, 8, 6)
    agave('cg_agave', rt, (1.2, -.6, .05), 1.0, rnd)
    for k in range(10):
        a = rnd.uniform(0, 6.3); d = rnd.uniform(.5, 2.0)
        sphere(f'cg_stone{k}', rnd.uniform(.08, .2), (math.cos(a) * d, math.sin(a) * d, .05), mat('GhPebble', 0xa89a84, 0, .9), rt, 8, 6, (1.3, 1, .6))
    rest(0)
cactus_group.keep_origin = True

def bromeliad(name, parent, loc, rnd, col):
    n = node(name, parent, loc)
    mb = MB()
    for k in range(10):
        a = k * 2.4; el = .7 + rnd.uniform(-.2, .2)
        leaf_blade(mb, Vector((0, 0, 0)), Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))), .45, .06, .5, n=5)
    mb.done(f'{name}_l', [LEAF2()], n, uv=0)
    cyl(f'{name}_spike', .04, .4, (0, 0, 0), mat(f'GhBrom{col:06x}', col, 0, .5), n, 8, r2=.01)
    return n

def bromeliad_bed(rt, seed=7):
    """raised flower bed: stone kerb, soil, bromeliads, low flowers and ferns (2.4 x 1.2 m)"""
    rnd = random.Random(seed)
    box('bb_kerb', (2.4, 1.2, .35), (0, 0, .175), STONE(), rt, bev=.03)
    box('bb_soil', (2.25, 1.05, .04), (0, 0, .35), SOIL(), rt)
    for k in range(5):
        bromeliad(f'bb_brom{k}', rt, (-.9 + k * .45, rnd.uniform(-.25, .25), .37), rnd, (0xe23a4a, 0xf2a23a, 0xc23aa8)[k % 3])
    for k in range(22):
        x, y = rnd.uniform(-1.05, 1.05), rnd.uniform(-.48, .48)
        sphere(f'bb_fl{k}', .05, (x, y, .42), mat('GhFlower%d' % (k % 4), (0xf2f0e6, 0xf26a8a, 0xf2d23a, 0x9a6ae2)[k % 4], 0, .5), rt, 8, 6)
        sphere(f'bb_fl_leaf{k}', .09, (x, y, .38), LEAF(), rt, 8, 6, (1, 1, .5))
    rest(0)
bromeliad_bed.keep_origin = True

def hanging_basket(rt, seed=3):
    """iron hanging basket with trailing plants; origin at the hook; 'sway'"""
    rnd = random.Random(seed)
    sw = node('hb_swing', rt)
    for k in range(3):
        a = k * 2 * math.pi / 3
        stick(f'hb_chain{k}', (0, 0, 0), (.3 * math.cos(a), .3 * math.sin(a), -1.0), .006, IRON(), sw, 4)
    lathe('hb_bowl', [(0, -1.25), (.22, -1.2), (.32, -1.08), (.34, -1.0), (0, -1.0)], (0, 0, 0), mat('GhMoss', 0x4a5a2a, 0, .95), sw, 24)
    torus('hb_rim', .33, .012, (0, 0, -1.0), IRON(), sw, 24, 6)
    for k in range(14):
        a = rnd.uniform(0, 6.3); r0 = rnd.uniform(.15, .3); L = rnd.uniform(.3, .8)
        pts = [(math.cos(a) * (r0 + .1 * t), math.sin(a) * (r0 + .1 * t), -1.0 + .05 - L * t * t) for t in [i / 5 for i in range(6)]]
        tube(f'hb_vine{k}', pts, .025, LEAF(), sw, 5)
        sphere(f'hb_bloom{k}', .05, pts[-1], mat('GhPetunia', 0xd23a8a, 0, .5), sw, 8, 6)
    for k in range(8):
        sphere(f'hb_top{k}', .12, (rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), -.95), LEAF2(), sw, 8, 6, (1, 1, .6))
    clip(sw, 'sway', 'rotation_euler', cyck(6, [(0, 0, 0), (.03, .02, 0), (0, 0, 0), (-.03, -.02, 0)]))
    rest(0)
hanging_basket.keep_origin = True

def iron_spiral_stair(rt, H=7.0, r=1.3, turns=1.15):
    """cast-iron spiral stair (centre post, treads, handrail), bottom at origin"""
    n = int(H / .2)
    cyl('ss_post', .09, H + 1.0, (0, 0, 0), IRON(), rt, 12)
    obs = []
    for i in range(n):
        a = 2 * math.pi * turns * i / n; z = H * (i + 1) / n
        t = box(f'ss_tread{i}', (r, .38, .04), (r / 2 * math.cos(a), r / 2 * math.sin(a), z - .02), IRON(), rt, rot=(0, 0, a))
        obs.append(t)
        obs.append(stick(f'ss_baluster{i}', ((r - .05) * math.cos(a), (r - .05) * math.sin(a), z), ((r - .05) * math.cos(a), (r - .05) * math.sin(a), z + .95), .012, IRON(), rt, 5))
    join('ss_steps', obs, rt)
    pts = [((r - .05) * math.cos(2 * math.pi * turns * i / 60), (r - .05) * math.sin(2 * math.pi * turns * i / 60), H * i / 60 + .95 + .2) for i in range(61)]
    tube('ss_rail', pts, .025, mat('GhRailWood', 0x5a3a24, 0, .5), rt, 6)
    sphere('ss_finial', .1, (0, 0, H + 1.0), IRON(), rt, 10, 8)
    rest(0)
iron_spiral_stair.keep_origin = True

def lily_pad(name, parent, loc, r, rnd):
    o = cyl(name, r, .01, loc, mat('GhLilyPad', 0x3f7a2e, 0, .5), parent, 16, rot=(0, 0, rnd.uniform(0, 6.3)))
    if rnd.random() < .35:
        sphere(name + '_flower', r * .3, (loc[0], loc[1], loc[2] + .04), mat('GhLilyFlower', 0xf6c6d8, 0, .5), parent, 8, 6, (1, 1, .6))
    return o

def bushes(prefix, parent, center, rx, ry, n, rnd, z=.37):
    for k in range(n):
        x = center[0] + rnd.uniform(-rx, rx); y = center[1] + rnd.uniform(-ry, ry); s = rnd.uniform(.3, .6)
        sphere(f'{prefix}{k}', s, (x, y, z + s * .4), (LEAF, LEAFD, LEAF2)[k % 3](), parent, 10, 8, (1, 1, .75))

# ------------------------------------------------------------------ glass structures
def dome_glass(rt):
    """drum + dome glass, ribs, rings and the lantern"""
    # drum: vertical glazing on a 1.2 m brick plinth
    GAP = .25; A0, A1 = -U + GAP, 3 * U - GAP     # door gap toward the porch (-y)
    arc_slab('gh_plinth', 0, 0, R - .2, R + .35, A0, A1, 0, 1.2, BRICK(), rt, 72)
    torus('gh_plinth_cap', R + .1, .12, (0, 0, 1.22), STONE(), rt, 72, 6, arc=A1 - A0, a0=A0)
    tapered_shell('gh_drum_glass', rt, R - .015, R + .015, R - .015, R + .015, 1.25, ZD, GLS(), A0, A1, 72)
    tapered_shell('gh_drum_glass_over_door', rt, R - .015, R + .015, R - .015, R + .015, 6.7, ZD, GLS(), -U - GAP, -U + GAP, 8)
    prof = [(R * math.cos(t * U), ZD + 14.0 * math.sin(t * U) ** .95) for t in [i / 24 for i in range(25)]]
    prof[-1] = (2.0, prof[-1][1])
    prof = [p for p in prof if p[0] >= 2.0]
    zl = prof[-1][1]
    d = lathe('gh_dome_glass', [(x, z) for x, z in prof], (0, 0, 0), GLS(), rt, 72, close_top=False, close_bot=False)
    d.modifiers.new('s', 'SOLIDIFY').thickness = .03
    obs = []
    for k in range(36):
        a = k * 2 * math.pi / 36; c, s = math.cos(a), math.sin(a)
        if abs(math.atan2(s, c) + U) < GAP + .02: obs.append(stick(f'gh_mull{k}', (R * c, R * s, 6.7), (R * c, R * s, ZD), .07, IRON(), rt, 6))
        else: obs.append(stick(f'gh_mull{k}', (R * c, R * s, 1.2), (R * c, R * s, ZD), .07, IRON(), rt, 6))
        pts = [((x + .05) * c, (x + .05) * s, z) for x, z in prof]
        obs.append(tube(f'gh_rib{k}', pts, .09 if k % 3 == 0 else .05, IRON(), rt, 6))
    for z in (2.6, 4.4, 6.2):
        obs.append(torus(f'gh_drum_ring{z}', R + .02, .04, (0, 0, z), IRON(), rt, 72, 6, arc=A1 - A0, a0=A0))
    obs.append(torus('gh_door_ring', R + .02, .06, (0, 0, 6.7), IRON(), rt, 72, 6))
    obs.append(torus('gh_eave_ring', R + .15, .2, (0, 0, ZD), IRON(), rt, 72, 8))
    for i in range(3, len(prof) - 1, 3):
        x, z = prof[i]
        obs.append(torus(f'gh_dome_ring{i}', x + .05, .045, (0, 0, z), IRON(), rt, 72, 6))
    # cresting along the eave ring: small iron fleurs
    for k in range(72):
        a = k * 2 * math.pi / 72
        obs.append(sphere(f'gh_crest{k}', .09, ((R + .15) * math.cos(a), (R + .15) * math.sin(a), ZD + .3), IRON(), rt, 6, 4, (1, 1, 2)))
    join('gh_dome_iron', obs, rt)
    # lantern (cupola)
    annulus('gh_lantern_ring', rt, 2.0, 2.3, zl - .1, zl + .15, IRON(), 36)
    lg = lathe('gh_lantern_glass', [(1.9, zl + .15), (1.9, zl + 2.3)], (0, 0, 0), GLS(), rt, 36, close_top=False, close_bot=False)
    for k in range(12):
        a = k * math.pi / 6
        stick(f'gh_lant_post{k}', (1.92 * math.cos(a), 1.92 * math.sin(a), zl + .15), (1.92 * math.cos(a), 1.92 * math.sin(a), zl + 2.3), .05, IRON(), rt, 6)
    lathe('gh_lantern_roof', [(2.3, zl + 2.3), (2.0, zl + 2.45), (.2, zl + 3.6), (0, zl + 3.7)], (0, 0, 0), IRON(), rt, 36)
    lathe('gh_finial', [(0, zl + 3.6), (.15, zl + 3.8), (.05, zl + 4.3), (.12, zl + 4.5), (0, zl + 5.1)], (0, 0, 0), mat('GhGilt', 0xd4ac4a, 1, .3), rt, 16)
    lt = glow_on(node('gh_lantern_light', rt, (0, 0, zl + 1.2)), 1.6)
    sphere('gh_lantern_lamp', .5, (0, 0, 0), BULB(), lt, 16, 10)
    return zl

def wing(rt, s):
    """barrel-vaulted wing on side s (+1 east / -1 west), from x=s*WX0 to s*WX1"""
    L = WX1 - WX0; cx = s * (WX0 + WX1) / 2
    w = node(f'gw{s}', rt, (cx, 0, 0))
    for sy in (-1, 1):
        box(f'gw_plinth{s}{sy}', (L, .5, 1.2), (0, sy * (WW + .05), .6), BRICK(), w)
        box(f'gw_glass{s}{sy}', (L, .03, WH - 1.25), (0, sy * WW, 1.25 + (WH - 1.25) / 2), GLS(), w)
        box(f'gw_cap{s}{sy}', (L, .6, .12), (0, sy * (WW + .05), 1.26), STONE(), w)
    # end wall
    box(f'gw_endplinth{s}', (.5, 2 * WW + .5, 1.2), (s * L / 2, 0, .6), BRICK(), w)
    box(f'gw_endglass{s}', (.03, 2 * WW, WH - 1.25), (s * L / 2, 0, 1.25 + (WH - 1.25) / 2), GLS(), w)
    # vault glass (half cylinder) as a lathe-free strip mesh
    bm = bmesh.new(); N = 24; xs = [-L / 2, L / 2]
    V = [[bm.verts.new((x, WW * math.cos(math.pi * i / N), WH + WW * math.sin(math.pi * i / N))) for i in range(N + 1)] for x in xs]
    for i in range(N): bm.faces.new((V[0][i], V[1][i], V[1][i + 1], V[0][i + 1]))
    v = from_bm(f'gw_vault{s}', bm, GLS(), w); shade(v, True, 40); v.modifiers.new('s', 'SOLIDIFY').thickness = .03
    # end fan: half-disc glass
    bm = bmesh.new(); c = bm.verts.new((s * L / 2, 0, WH)); ring = [bm.verts.new((s * L / 2, WW * math.cos(math.pi * i / N), WH + WW * math.sin(math.pi * i / N))) for i in range(N + 1)]
    for i in range(N): bm.faces.new((c, ring[i], ring[i + 1]))
    from_bm(f'gw_fan{s}', bm, GLS(), w)
    obs = []
    nb = 13
    for i in range(nb + 1):
        x = -L / 2 + L * i / nb
        arc = [(x, WW * math.cos(math.pi * j / 20) * 1.005, WH + WW * math.sin(math.pi * j / 20) * 1.005) for j in range(21)]
        obs.append(tube(f'gw_rib{s}{i}', arc, .08 if i % 2 == 0 else .05, IRON(), w, 6))
        for sy in (-1, 1): obs.append(stick(f'gw_post{s}{i}{sy}', (x, sy * WW, 1.2), (x, sy * WW, WH), .07, IRON(), w, 6))
    for j in range(1, 20, 2):
        p = [(-L / 2, WW * math.cos(math.pi * j / 20) * 1.005, WH + WW * math.sin(math.pi * j / 20) * 1.005), (L / 2, WW * math.cos(math.pi * j / 20) * 1.005, WH + WW * math.sin(math.pi * j / 20) * 1.005)]
        obs.append(tube(f'gw_purlin{s}{j}', p, .035, IRON(), w, 6))
    for sy in (-1, 1):
        for z in (2.8, 4.4): obs.append(stick(f'gw_rail{s}{sy}{z}', (-L / 2, sy * WW, z), (L / 2, sy * WW, z), .035, IRON(), w, 6))
        obs.append(stick(f'gw_eave{s}{sy}', (-L / 2, sy * (WW + .08), WH), (L / 2, sy * (WW + .08), WH), .12, IRON(), w, 6))
    for j in range(1, 8):   # fan spokes
        a = math.pi * j / 8
        obs.append(stick(f'gw_spoke{s}{j}', (s * L / 2, 0, WH), (s * L / 2, WW * math.cos(a), WH + WW * math.sin(a)), .04, IRON(), w, 6))
    obs.append(stick(f'gw_ridge{s}', (-L / 2, 0, WH + WW + .05), (L / 2, 0, WH + WW + .05), .1, IRON(), w, 6))
    for i in range(0, 27):
        obs.append(sphere(f'gw_crest{s}{i}', .08, (-L / 2 + L * i / 26, 0, WH + WW + .25), IRON(), w, 6, 4, (1, 1, 2)))
    join(f'gw_iron{s}', obs, w)
    return w

# ------------------------------------------------------------------ the glasshouse
def glasshouse(rt):
    rnd = random.Random(9)
    # ---------------- outside: parterre, reflecting pool, paths
    box('gh_ground', (150, 130, .1), (0, -15, -.05), LAWN(), rt)
    box('gh_terrace', (2 * WX1 + 8, 2 * WW + 10, .02), (0, 0, -.002), GRAVEL(), rt)
    box('gh_avenue', (10, 56, .02), (0, -45, -.002), GRAVEL(), rt)
    pool = node('gh_pool', rt, (0, -44, 0))
    box('gh_pool_kerb', (8.0, 34, .45), (0, 0, .225), STONE(), pool, bev=.03)
    box('gh_pool_water', (7.2, 33.2, .05), (0, 0, .36), M_water(), pool)
    for k in range(7):
        jt = node(f'gh_jet{k}', pool, (0, -15 + k * 5, .38))
        fm = mat('GhJet', 0xe6f7ff, 0, .1, alpha=.7, emit=0xd0f0ff, emit_s=.3)
        for j in range(6):
            a = j * math.pi / 3
            tube(f'gh_jet_arc{k}{j}', [(math.cos(a) * t * .5, math.sin(a) * t * .5, 1.6 * t - 1.7 * t * t) for t in [i / 8 for i in range(9)]], .02, fm, jt, 5)
        stick(f'gh_jet_col{k}', (0, 0, 0), (0, 0, 1.0), .03, fm, jt, 6)
        clip(jt, 'spray', 'scale', cyck(1.4, [(1, 1, 1), (1.06, 1.06, 1.18)]))
    # parterre knots both sides of the avenue
    for sx in (-1, 1):
        for k in range(3):
            c = (sx * 17, -32 - k * 12)
            box(f'gh_parterre_gravel{sx}{k}', (16, 10, .08), (c[0], c[1], .04), GRAVEL(), rt)
            hn = node(f'gh_knot{sx}{k}', rt, (c[0], c[1], 0))
            obs = []
            for hx, hy, L, rot in ((0, 4.6, 15, 0), (0, -4.6, 15, 0), (7.4, 0, 9.4, U), (-7.4, 0, 9.4, U)):
                obs.append(box(f'gh_hedge{sx}{k}{hx}{hy}', (L, .5, .55), (hx, hy, .3), HEDGE(), hn, bev=.12, rot=(0, 0, rot)))
            for j in range(16):
                a = j * 2 * math.pi / 16
                obs.append(box(f'gh_hedge_c{sx}{k}{j}', (1.0, .45, .5), (2.6 * math.cos(a), 2.6 * math.sin(a), .27), HEDGE(), hn, bev=.1, rot=(0, 0, a + U)))
            obs.append(sphere(f'gh_topiary{sx}{k}', .8, (0, 0, .9), HEDGE(), hn, 14, 10))
            join(f'gh_hedges{sx}{k}', obs, hn)
            for j in range(4):
                fx, fy = (-4.8, 2.5), (4.8, 2.5)
                for q, (qx, qy) in enumerate(((-4.8, 2.4), (4.8, 2.4), (-4.8, -2.4), (4.8, -2.4))):
                    if j: break
                    cyl(f'gh_flowerbed{sx}{k}{q}', 1.5, .12, (qx, qy, .08), mat('GhRoseBed', (0xd23a5a, 0xf2c23a, 0xf2f0e6, 0x9a6ae2)[(q + k) % 4], 0, .7), hn, 20)
        for k in range(4):
            place(street_lamp_vintage, rt, f'gh_lamp_av{sx}{k}', (sx * 5.4, -24 - k * 11, 0), 0, 1.0)
            lg = glow_on(node(f'gh_lamp_av_g{sx}{k}', rt, (sx * 5.4, -24 - k * 11, 3.3)), 1.2 + .1 * k)
            sphere(f'gh_lamp_av_b{sx}{k}', .13, (0, 0, 0), BULB(), lg, 10, 8)
        for k in range(3):
            place(summer_tree, rt, f'gh_tree{sx}{k}', (sx * 34, -26 - k * 14, 0), rnd.uniform(0, 6), 1.0)
    for sx in (-1, 1):
        place(park_bench, rt, f'gh_bench_out{sx}', (sx * 6.2, -18, 0), -sx * U, 1.0)
    # ---------------- floor inside (raised 2 cm), entrance porch
    cyl('gh_floor_dome', R - .2, .06, (0, 0, -.04), TILE(), rt, 72)
    for k in range(24):
        a = k * 2 * math.pi / 24
        box(f'gh_floor_inlay{k}', (R - 6, .12, .005), (math.cos(a) * (R / 2 + 2.5), math.sin(a) * (R / 2 + 2.5), .022), TILE2(), rt, rot=(0, 0, a))
    for s in (-1, 1): box(f'gh_floor_wing{s}', (WX1 - WX0 + 1, 2 * WW - .2, .06), (s * (WX0 + WX1) / 2, 0, -.04), TILE(), rt)
    zl = dome_glass(rt)
    for s in (-1, 1): wing(rt, s)
    # porch at -y: glazed vestibule 6 wide, 4 deep with pediment and double doors
    po = node('gh_porch', rt, (0, -R - 1.6, 0))
    box('gh_porch_floor', (6.4, 4.4, .06), (0, 0, -.01), TILE(), po)
    box('gh_porch_step', (7.4, 1.0, .16), (0, -2.6, .08), STONE(), po)
    for sx in (-1, 1):
        box(f'gh_porch_plinth{sx}', (.4, 4.4, 1.0), (sx * 3.1, 0, .5), BRICK(), po)
        box(f'gh_porch_glass{sx}', (.03, 4.2, 3.6), (sx * 3.1, 0, 2.8), GLS(), po)
        stick(f'gh_porch_post{sx}', (sx * 3.1, -2.15, 0), (sx * 3.1, -2.15, 4.8), .1, IRON(), po, 8)
        stick(f'gh_porch_postb{sx}', (sx * 3.1, 2.1, 0), (sx * 3.1, 2.1, 4.8), .1, IRON(), po, 8)
        box(f'gh_front_glass{sx}', (1.4, .03, 4.4), (sx * 2.3, -2.15, 2.4), GLS(), po)
    box('gh_door_head', (3.2, .12, .15), (0, -2.15, 3.1), IRON(), po)
    box('gh_transom', (3.2, .03, 1.6), (0, -2.15, 3.95), GLS(), po)
    # pediment (glass triangle) + roof
    bmx = bmesh.new(); vv = [bmx.verts.new(p) for p in ((-3.2, -2.2, 4.8), (3.2, -2.2, 4.8), (0, -2.2, 6.6))]; bmx.faces.new(vv)
    from_bm('gh_pediment', bmx, GLS(), po)
    tube('gh_pediment_frame', [(-3.3, -2.25, 4.8), (0, -2.25, 6.65), (3.3, -2.25, 4.8), (-3.3, -2.25, 4.8)], .08, IRON(), po, 6)
    for sx in (-1, 1):
        box(f'gh_porch_roof{sx}', (3.5, 4.6, .04), (sx * 1.6, .05, 5.7), GLS(), po, rot=(0, -sx * .51, 0))
    text('gh_sign', 'KURO GLASSHOUSE', .34, (0, -2.3, 5.25), mat('GhGilt', 0xd4ac4a, 1, .3), po, .02)
    DOORS = []
    for sx in (-1, 1):
        dl = node(f'gh_door{sx}', po, (sx * 1.6, -2.15, .02))
        inner = node(f'gh_door_in{sx}', dl, (-sx * .8, 0, 0))
        box(f'gh_door_glass{sx}', (1.5, .03, 3.0), (0, 0, 1.52), GLS(), inner)
        for zz in (.06, 3.0, 1.2): box(f'gh_door_rail{sx}{zz}', (1.6, .06, .1), (0, 0, zz), IRON(), inner)
        for xx in (-.78, .78): box(f'gh_door_stile{sx}{xx}', (.08, .06, 3.05), (xx, 0, 1.52), IRON(), inner)
        box(f'gh_door_handle{sx}', (.04, .1, .5), (-sx * .6, -.06, 1.3), mat('GhGilt', 0xd4ac4a, 1, .3), inner)
        clip(dl, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.5, (0, 0, sx * 1.6))])
        DOORS.append((dl, 'rotation_euler', (0, 0, 0), (0, 0, sx * 1.6)))
    # ---------------- inside the dome: lily pond, fountain, beds, palms, gallery, stair
    pond = node('gh_pond', rt)
    annulus('gh_pond_kerb', pond, 4.6, 5.0, 0, .5, STONE(), 64)
    cyl('gh_pond_bottom', 4.6, .05, (0, 0, .0), mat('GhPondBed', 0x2a3a34, 0, .9), pond, 64)
    cyl('gh_pond_water', 4.6, .04, (0, 0, .34), M_water(), pond, 64)
    for k in range(26):
        a = rnd.uniform(0, 6.3); d = rnd.uniform(3.2, 4.4)
        lily_pad(f'gh_lily{k}', pond, (d * math.cos(a), d * math.sin(a), .38), rnd.uniform(.18, .35), rnd)
    place(fountain, rt, 'gh_fountain', (0, 0, 0), 0, 1.3)
    # beds: four quarter-ring beds between the cross paths
    for q in range(4):
        a0 = q * U + .2; a1 = (q + 1) * U - .2
        arc_slab(f'gh_bed_kerb{q}', 0, 0, 6.2, 11.6, a0, a1, 0, .45, STONE(), rt, 24)
        arc_slab(f'gh_bed_soil{q}', 0, 0, 6.4, 11.4, a0 + .01, a1 - .01, 0, .48, SOIL(), rt, 24)
        am = (a0 + a1) / 2
        place(royal_palm, rt, f'gh_palm{q}', (9.0 * math.cos(am), 9.0 * math.sin(am), .45), rnd.uniform(0, 6), 1.0, H=rnd.uniform(9.5, 12.5), seed=40 + q, lean=.9)
        for j, aa in enumerate((am - .42, am + .42)):
            place(royal_palm, rt, f'gh_palm_s{q}{j}', (8.0 * math.cos(aa), 8.0 * math.sin(aa), .45), rnd.uniform(0, 6), 1.0, H=rnd.uniform(4.5, 6.0), seed=60 + q * 2 + j, lean=.6)
        for j, aa in enumerate((a0 + .2, a1 - .2)):
            place(banana_plant, rt, f'gh_banana{q}{j}', (7.4 * math.cos(aa), 7.4 * math.sin(aa), .45), rnd.uniform(0, 6), 1.0, seed=q * 3 + j)
            place(tree_fern, rt, f'gh_fern{q}{j}', (10.6 * math.cos(aa + .12 * (1 - 2 * j)), 10.6 * math.sin(aa + .12 * (1 - 2 * j)), .45), rnd.uniform(0, 6), 1.0, seed=10 + q * 3 + j)
        for j in range(5):
            aa = a0 + (a1 - a0) * (j + .5) / 5
            bromeliad(f'gh_brom{q}{j}', rt, (6.8 * math.cos(aa), 6.8 * math.sin(aa), .48), rnd, (0xe23a4a, 0xf2a23a, 0xc23aa8)[j % 3])
        for j in range(14):
            aa = rnd.uniform(a0 + .05, a1 - .05); d = rnd.uniform(6.8, 11.0); s = rnd.uniform(.25, .5)
            sphere(f'gh_shrub{q}{j}', s, (d * math.cos(aa), d * math.sin(aa), .48 + s * .3), (LEAF, LEAFD, LEAF2)[j % 3](), rt, 10, 8, (1, 1, .75))
        for j in range(18):
            aa = rnd.uniform(a0 + .05, a1 - .05); d = rnd.uniform(6.6, 7.2)
            sphere(f'gh_bloom{q}{j}', .06, (d * math.cos(aa), d * math.sin(aa), .56), mat('GhFlower%d' % (j % 4), (0xf2f0e6, 0xf26a8a, 0xf2d23a, 0x9a6ae2)[j % 4], 0, .5), rt, 8, 6)
    # ring gallery at 7 m with railing, on iron brackets; spiral stair at the back
    GZ = 7.0
    annulus('gh_gallery', rt, 10.8, 12.9, GZ - .12, GZ, mat('GhGalleryDeck', 0x6a4a34, 0, .6), 72)
    torus('gh_gallery_edge', 10.8, .08, (0, 0, GZ - .06), IRON(), rt, 72, 6)
    obs = []
    for k in range(72):
        a = k * 2 * math.pi / 72; c, s_ = math.cos(a), math.sin(a)
        if abs(a - U) < .13: continue
        obs.append(stick(f'gh_gal_bal{k}', (10.85 * c, 10.85 * s_, GZ), (10.85 * c, 10.85 * s_, GZ + 1.0), .015, IRON(), rt, 4))
        if k % 6 == 0:
            obs.append(stick(f'gh_gal_brk{k}', (12.95 * c, 12.95 * s_, GZ - 1.4), (11.2 * c, 11.2 * s_, GZ - .12), .05, IRON(), rt, 5))
    join('gh_gallery_iron', obs, rt)
    torus('gh_gal_rail', 10.85, .035, (0, 0, GZ + 1.0), mat('GhRailWood', 0x5a3a24, 0, .5), rt, 72, 6, arc=2 * math.pi - .26, a0=U + .13)
    place(iron_spiral_stair, rt, 'gh_stair', (0, 11.4, 0), -U, 1.0, H=GZ)
    # paths (cross) and benches inside
    for a in (0, U):
        box(f'gh_path_in{a}', (2 * R - 1, 2.4, .02), (0, 0, .03), TILE2(), rt, rot=(0, 0, a))
    for k, a in enumerate((U * .5, U * 1.5, U * 2.5, U * 3.5)):
        place(park_bench, rt, f'gh_bench_in{k}', (5.6 * math.cos(a), 5.6 * math.sin(a), .02), a + U, 1.0)
    # hanging baskets from the gallery and string lights on the ribs
    for k in range(8):
        a = k * 2 * math.pi / 8 + .2
        place(hanging_basket, rt, f'gh_basket{k}', (11.0 * math.cos(a), 11.0 * math.sin(a), GZ - .15), 0, 1.0, seed=k)
    sl = glow_on(node('gh_string_lights', rt), 1.0)
    obs = []
    for k in range(0, 36, 3):
        a = k * 2 * math.pi / 36
        for i in range(2, 22, 2):
            t = i / 24; x = R * math.cos(t * U) - .15; z = ZD + 14.0 * math.sin(t * U) ** .95 - .15
            if x < 2.2: continue
            obs.append(sphere(f'gh_sl{k}{i}', .07, (x * math.cos(a), x * math.sin(a), z), BULB(), sl, 6, 4))
    for k in range(24):
        a = k * 2 * math.pi / 24
        obs.append(sphere(f'gh_sl_drum{k}', .07, ((R - .15) * math.cos(a), (R - .15) * math.sin(a), ZD - .2), BULB(), sl, 6, 4))
    join('gh_string_bulbs', obs, sl)
    # butterflies
    for k in range(9):
        a = rnd.uniform(0, 6.3); d = rnd.uniform(5.5, 10); z = rnd.uniform(1.2, 3.5)
        bn = node(f'gh_bfly{k}', rt, (d * math.cos(a), d * math.sin(a), z), (0, 0, rnd.uniform(0, 6.3)))
        bn.scale = (1.8,) * 3
        butterfly(bn)
    # ---------------- wings: west = tropical fern walk, east = desert house
    for s in (-1, 1):
        cx = s * (WX0 + WX1) / 2; L = WX1 - WX0
        box(f'gh_wing_path{s}', (L, 2.4, .02), (cx, 0, .03), TILE2(), rt)
        for sy in (-1, 1):
            arc = node(f'gh_wbed{s}{sy}', rt, (cx, sy * 4.3, 0))
            box(f'gh_wbed_kerb{s}{sy}', (L - 2, 3.6, .4), (0, 0, .2), STONE(), arc, bev=.03)
            box(f'gh_wbed_soil{s}{sy}', (L - 2.3, 3.3, .04), (0, 0, .41), GRAVEL() if s > 0 else SOIL(), arc)
            # potting tables against the side walls
            for k in range(4):
                tb = node(f'gh_pot_table{s}{sy}{k}', rt, (cx - L / 2 + 3 + k * 6.4, sy * 6.55, 0))
                box(f'gh_pt_top{s}{sy}{k}', (3.2, .7, .06), (0, 0, .85), mat('GhPottingWood', 0x7a5a3a, 0, .7), tb)
                for lx in (-1.5, 1.5):
                    for ly in (-.3, .3): box(f'gh_pt_leg{s}{sy}{k}{lx}{ly}', (.06, .06, .85), (lx, ly, .425), IRON(), tb)
                for p in range(6):
                    px = -1.3 + p * .52
                    lathe(f'gh_pt_pot{s}{sy}{k}{p}', [(0, 0), (.09, 0), (.13, .2), (.12, .21), (0, .2)], (px, 0, .88), mat('GhTerracotta', 0xb5653a, 0, .8), tb, 12)
                    if s > 0: sphere(f'gh_pt_succ{s}{sy}{k}{p}', .1, (px, 0, 1.13), mat('GhSucculent', 0x7aa07a, 0, .6), tb, 8, 6, (1, 1, .7))
                    else: sphere(f'gh_pt_orchid{s}{sy}{k}{p}', .07, (px, 0, 1.35), mat('GhOrchid', (0xf2e6f2, 0xd25aa8)[p % 2], 0, .5), tb, 8, 6)
                    if s < 0: stick(f'gh_pt_stem{s}{sy}{k}{p}', (px, 0, 1.08), (px, 0, 1.33), .008, LEAF(), tb, 4)
            if s > 0:
                for k in range(4):
                    place(cactus_group, rt, f'gh_cactus{sy}{k}', (cx - L / 2 + 4 + k * 6, sy * 4.3, .42), rnd.uniform(0, 6), .8, seed=20 + k + (sy > 0) * 5)
            else:
                for k in range(6):
                    place(tree_fern if k % 2 else banana_plant, rt, f'gh_wplant{sy}{k}', (cx - L / 2 + 3 + k * 4, sy * 4.3, .42), rnd.uniform(0, 6), 1.0, seed=30 + k)
                bushes(f'gh_wbush{sy}', rt, (cx, sy * 4.3), L / 2 - 2, 1.4, 26, rnd, .42)
        # wing lamps
        for k in range(3):
            lx = cx - L / 2 + 5 + k * 8
            ly = 2.0 * (1 if k % 2 else -1)
            place(street_lamp_vintage, rt, f'gh_wlamp{s}{k}', (lx, ly, .02), 0, .85)
            lg = glow_on(node(f'gh_wlamp_g{s}{k}', rt, (lx, ly, 2.85)), 1.4)
            sphere(f'gh_wlamp_b{s}{k}', .11, (0, 0, 0), BULB(), lg, 10, 8)
    # ---------------- fly-through (26 s)
    E = 1.7
    flycam(rt, [(0, (0, -68, 4.5), (U + .02, 0, 0)), (5, (0, -38, 2.6), (U + .05, 0, 0)), (8.5, (0, -22, E), (U + .06, 0, 0)),
                (10.5, (0, -16.5, E), (U + .1, 0, 0)), (12.5, (0, -9.0, E + .4), (U + .2, 0, 0)), (15, (-6.5, -4.5, 4.5), (U + .15, 0, -1.0)),
                (18, (-9.0, 4.5, 8.6), (U - .1, 0, -2.6)), (20.5, (-8.0, 2.0, 5.5), (U - .05, 0, -4.2)), (22.5, (-16, 0, 2.2), (U, 0, -4.71)),
                (26, (-34, 0, 1.8), (U + .02, 0, -4.71))],
           DOORS, (9.0, 10.4))
    finish(3.0)
glasshouse.keep_origin = True

def hanging_basket_prop(rt): hanging_basket(rt)
hanging_basket_prop.keep_origin = True
ASSETS = {'ka_lm_glasshouse': glasshouse, 'ka_royal_palm': royal_palm, 'ka_banana_plant': banana_plant, 'ka_tree_fern': tree_fern, 'ka_cactus_group': cactus_group,
          'ka_iron_spiral_stair': iron_spiral_stair, 'ka_hanging_basket': hanging_basket_prop, 'ka_bromeliad_bed': bromeliad_bed}
if __name__ == '__main__': run(ASSETS)
