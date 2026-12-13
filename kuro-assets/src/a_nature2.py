"""Batch 21: seasons & garden (branching trees with alpha leaf cards, falling petals, fallen leaves, bamboo, stone lantern).
run: python3 textures6.py (once) then python3 a_nature2.py [name ...]. Front faces -Y. Sizes in meters."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Matrix, noise

TEAL, MAG = 0x15aba4, 0xdb078f

def M_card(name, tex, emit=0.0, col=0xffffff):
    return mat(name, col, 0, .7, tex=tex, tex_alpha=True, double=True, emit=(col if emit else None), emit_s=emit)
def M_bark(): return mat('BarkHD', 0xc8b8a6, 0, .92, tex='wood_dark_col.jpg', ntex='wood_dark_nrm.jpg', nstr=1.5)

def perp(d):
    a = Vector((1, 0, 0)) if abs(d.x) < .9 else Vector((0, 1, 0))
    return d.cross(a).normalized()

def grow_tree(rnd, H=5.0, depth=4, r0=.18, spread=.7, up=.35, kids=(2, 3), trunk_frac=.38, bend=.15, droop=0.0):
    """returns (list of (pts, radius) branch tubes, list of (tip point, direction, depth))"""
    tubes, tips = [], []
    def branch(p, d, L, r, lvl):
        pts = [p]
        q = p.copy(); dd = d.copy()
        for i in range(1, 6):
            n = Vector((noise.noise(q * 1.3 + Vector((lvl, 0, 0))), noise.noise(q * 1.3 + Vector((0, lvl + 4, 0))), 0)) * bend
            dd = (dd + n + Vector((0, 0, -droop * (depth - lvl) / depth * .3))).normalized()
            q = q + dd * (L / 5)
            pts.append(q.copy())
        tubes.append((pts, r))
        if lvl == depth:
            for i in (2, 3, 5): tips.append((pts[i], dd, lvl))
            return
        nk = rnd.randint(3, 4) if lvl == 0 else rnd.randint(*kids)
        az0 = rnd.uniform(0, 2 * math.pi)
        for k in range(nk):
            f = rnd.uniform(.6, 1.0) if lvl else rnd.uniform(.85, 1.0)
            i = min(5, max(2, int(round(f * 5))))
            base = pts[i]
            ax = perp(dd)
            ax = Matrix.Rotation(az0 + k * 2 * math.pi / nk + rnd.uniform(-.4, .4), 3, dd) @ ax
            ang = rnd.uniform(spread * .7, spread * 1.1) if (k or lvl == 0) else rnd.uniform(.05, .3)
            nd = (Matrix.Rotation(ang, 3, ax) @ dd + Vector((0, 0, up))).normalized()
            branch(base, nd, L * rnd.uniform(.62, .78), r * .62, lvl + 1)
            if lvl >= depth - 1: tips.append((pts[i], nd, lvl))
    branch(Vector((0, 0, 0)), Vector((0, 0, 1)), H * trunk_frac, r0, 0)
    return tubes, tips

def bark_mesh(name, tubes, m, parent):
    obs = [tube(f'{name}{i}', pts, max(r, .006), m, parent, 10 if r > .05 else 6) for i, (pts, r) in enumerate(tubes)]
    for o in obs: uv_cyl(o, .5)
    return join(name, obs, parent)

def card_cloud(name, tips, m, parent, rnd, per=10, size=.5, spread=.45, lift=.1, flat=0.0, sz_jit=.35):
    """many alpha cards around branch tips, one mesh"""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    for (p, d, lvl) in tips:
        for k in range(per):
            c = p + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.6, 1))) * spread + Vector((0, 0, lift))
            s = size * rnd.uniform(1 - sz_jit, 1 + sz_jit)
            rot = Matrix.Rotation(rnd.uniform(0, 2 * math.pi), 3, 'Z') @ Matrix.Rotation(rnd.uniform(-1.2, 1.2) * (1 - flat) + (math.pi / 2 if flat else 0) * 0, 3, 'X')
            if flat: rot = Matrix.Rotation(rnd.uniform(0, 2 * math.pi), 3, 'Z') @ Matrix.Rotation(rnd.uniform(-.15, .15), 3, "X") @ Matrix.Rotation(math.pi / 2, 3, "X")
            corners = [rot @ Vector((x * s / 2, 0, z * s / 2)) + c for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            vs = [bm.verts.new(v) for v in corners]
            f = bm.faces.new(vs)
            for l, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uvl].uv = uv
    return from_bm(name, bm, m, parent)

def falling(name, m, parent, rnd, n, area, top, dur=6.0, size=.05, clipn='fall'):
    """small cards that drift down in a loop (each with its own phase)"""
    for i in range(n):
        x0, y0 = rnd.uniform(-area, area), rnd.uniform(-area, area)
        q = mesh_obj(f'{name}{i}', [(-size / 2, 0, -size / 2), (size / 2, 0, -size / 2), (size / 2, 0, size / 2), (-size / 2, 0, size / 2)], [(0, 1, 2, 3)], m, parent)
        uv_plane(q, 'y')
        ph = rnd.uniform(0, dur); z0 = top * rnd.uniform(.6, 1.0)
        keys, rk = [], []
        for j in range(7):
            t = j / 6 * dur
            tt = ((t + ph) % dur) / dur
            keys.append((t, (x0 + math.sin(tt * 9 + i) * .25 + tt * .6, y0 + math.cos(tt * 7 + i) * .2, z0 * (1 - tt) + .01)))
            rk.append((t, (tt * 9 + i, tt * 5, tt * 7)))
        # make the wrap invisible: scale 0 at the jump
        clip(q, clipn, 'location', keys)
        clip(q, clipn, 'rotation_euler', rk)
        tw = (dur - ph) % dur
        sk = sorted({(0, 1), (dur, 1)} | ({(max(0, tw - .05), 1), (tw, 0), (min(dur, tw + .05), 1)} if 0 < tw < dur else set()))
        clip(q, clipn, 'scale', [(t, (v, v, v)) for t, v in sk], linear=True)

def root_flare(name, r, m, parent):
    o = lathe(name, [(r * 1.9, 0), (r * 1.4, .08), (r * 1.1, .25), (r * 1.0, .45), (0, .45)], (0, 0, 0), m, parent, 16, angle=60)
    for v in o.data.vertices:
        a = math.atan2(v.co.y, v.co.x)
        v.co.x *= 1 + .18 * math.sin(a * 5) * max(0, 1 - v.co.z / .3); v.co.y *= 1 + .18 * math.sin(a * 5) * max(0, 1 - v.co.z / .3)
    uv_cyl(o, .5)
    return o

def seasonal_tree(rt, seed, H, tex, mname, per, size, spread, depth=4, r0=.18, up=.35, sp=.7, extra=None, droop=0.0):
    rnd = random.Random(seed)
    crown = bpy.data.objects.new('crown', None); link(crown, rt)
    tubes, tips = grow_tree(rnd, H, depth, r0, sp, up, droop=droop)
    B = M_bark()
    bark_mesh('branches', tubes, B, crown)
    root_flare('root_flare', r0, B, rt)
    if tex:
        card_cloud('foliage', [t for t in tips if t[2] >= depth - 1], M_card(mname, tex), crown, rnd, per, size, spread)
    clip(crown, 'sway', 'rotation_euler', [(0, (0, 0, 0)), (2, (.018, .01, 0)), (4, (0, 0, 0)), (6, (-.015, -.01, 0)), (8, (0, 0, 0))])
    return rnd, tips

def cherry_blossom(rt):
    rnd, tips = seasonal_tree(rt, 11, 5.0, 'blossom.png', 'BlossomCards', 8, .6, .45, depth=4, r0=.2, up=.12, sp=.9)
    falling('petal', M_card('PetalCard', 'petal.png'), rt, rnd, 40, 2.6, 4.2, 7.0, .045, 'petals')
    # petals settled on the ground under the tree
    g = [(Vector((rnd.uniform(-2.2, 2.2), rnd.uniform(-2.2, 2.2), .004)), Vector((0, 0, 1)), 0) for _ in range(60)]
    card_cloud('ground_petals', g, M_card('PetalCard', 'petal.png'), rt, rnd, 3, .05, .15, 0, flat=1.0)

def ginkgo_tree(rt):
    rnd, tips = seasonal_tree(rt, 21, 7.0, 'ginkgo.png', 'GinkgoCards', 7, .55, .4, depth=4, r0=.22, up=.7, sp=.55)
    g = [(Vector((rnd.uniform(-2.0, 2.0), rnd.uniform(-2.0, 2.0), .004)), Vector((0, 0, 1)), 0) for _ in range(45)]
    card_cloud('fallen_leaves', g, M_card('GinkgoCards', 'ginkgo.png'), rt, rnd, 2, .45, .2, 0, flat=1.0)
    falling('leaf', M_card('GinkgoFall', 'ginkgo.png'), rt, rnd, 14, 2.0, 5.5, 8.0, .18, 'leaves')

def maple_tree(rt):
    rnd, tips = seasonal_tree(rt, 31, 4.6, 'maple.png', 'MapleCards', 8, .55, .45, depth=4, r0=.16, up=.3, sp=.85)
    g = [(Vector((rnd.uniform(-1.8, 1.8), rnd.uniform(-1.8, 1.8), .004)), Vector((0, 0, 1)), 0) for _ in range(40)]
    card_cloud('fallen_leaves', g, M_card('MapleCards', 'maple.png'), rt, rnd, 2, .45, .2, 0, flat=1.0)
    falling('leaf', M_card('MapleFall', 'maple.png'), rt, rnd, 12, 1.8, 3.8, 8.0, .18, 'leaves')

def summer_tree(rt):
    seasonal_tree(rt, 41, 5.5, 'leaf_green.png', 'GreenCards', 9, .65, .5, depth=4, r0=.2, up=.35, sp=.8)

def winter_tree(rt):
    rnd = random.Random(51)
    crown = bpy.data.objects.new('crown', None); link(crown, rt)
    tubes, tips = grow_tree(rnd, 5.0, 5, .18, .75, .3, kids=(2, 3))
    B = M_bark(); bark_mesh('branches', tubes, B, crown); root_flare('root_flare', .18, B, rt)
    # snow resting on the upper side of thick branches
    S = mat('SnowSoft', 0xf7f9fc, 0, .7)
    obs = []
    for i, (pts, r) in enumerate(tubes):
        if r < .04: continue
        sp = [p + Vector((0, 0, r * .75)) for p in pts[1:-1]]
        if len(sp) >= 2: obs.append(tube(f'snow{i}', sp, r * .45, S, crown, 6))
    if obs: join('snow_caps', obs, crown)
    cyl('snow_ground', 1.6, .03, (0, 0, 0), S, rt, 48, bev=.02)
    clip(crown, 'sway', 'rotation_euler', [(0, (0, 0, 0)), (2, (.012, .008, 0)), (4, (0, 0, 0)), (6, (-.01, -.008, 0)), (8, (0, 0, 0))])

def bonsai(rt):
    rnd = random.Random(61)
    P = mat('BonsaiPot', 0x3b4a5a, 0, .35, coat=.4)
    box('pot', (.42, .28, .09), (0, 0, .045), P, rt, bev=.012)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'pot_foot{sx}{sy}', (.04, .04, .02), (sx * .16, sy * .1, -.005), P, rt, bev=.005)
    box('soil', (.38, .24, .01), (0, 0, .088), mat('Moss', 0x5c7a3a, 0, .9, ntex='grass_nrm.jpg', nstr=.6), rt)
    B = M_bark()
    pts = [Vector((-.05, 0, .09)), Vector((.02, 0, .16)), Vector((-.04, .01, .24)), Vector((.05, 0, .3)), Vector((.12, -.02, .34))]
    tr = tube('trunk', pts, .022, B, rt, 10)
    pads = [Vector((.14, -.02, .36)), Vector((-.1, .02, .3)), Vector((.03, .03, .42)), Vector((.12, .04, .27))]
    for i, c in enumerate(pads[1:], 1):
        tube(f'limb{i}', [pts[2 + (i % 2)], (pts[2 + (i % 2)] + c) / 2 + Vector((0, 0, .02)), c], .009, B, rt, 6)
    tips = [(c, Vector((0, 0, 1)), 0) for c in pads]
    card_cloud('foliage_pads', tips, M_card('BonsaiCards', 'leaf_green.png'), rt, rnd, 22, .09, .07, .01, flat=1.0, sz_jit=.25)
    card_cloud('foliage_tufts', tips, M_card('BonsaiCards', 'leaf_green.png'), rt, rnd, 10, .08, .05, .03)
    for k in range(5): sphere(f'pebble{k}', .012, (rnd.uniform(-.16, .16), rnd.uniform(-.1, .1), .093), mat('Pebble', 0xc9c3b8, 0, .7), rt, 10, 6, (1, 1, .5))

def bamboo_grove(rt):
    rnd = random.Random(71)
    G = mat('BambooGreen', 0x6f9a3a, 0, .45, coat=.3); N = mat('BambooNode', 0x9bb45a, 0, .5)
    grove = bpy.data.objects.new('grove', None); link(grove, rt)
    canes = []
    for k in range(14):
        x, y = rnd.uniform(-1, 1), rnd.uniform(-.6, .6); H = rnd.uniform(4.5, 6.5); r = rnd.uniform(.03, .05)
        lean = Vector((rnd.uniform(-.15, .15), rnd.uniform(-.15, .15), 1)).normalized()
        cv = bpy.data.objects.new(f'cane{k}', None); link(cv, grove); cv.location = (x, y, 0)
        cv.rotation_euler = (math.atan2(-lean.y, lean.z), math.atan2(lean.x, lean.z), 0)
        z = 0; seg = []
        while z < H:
            L = rnd.uniform(.3, .4)
            seg.append(cyl(f'cane{k}_s{len(seg)}', r, L - .01, (0, 0, z), G, cv, 14))
            torus(f'cane{k}_n{len(seg)}', r, r * .18, (0, 0, z + L - .005), N, cv, 14, 6)
            z += L
        tips = [(Vector((0, 0, H * f)), Vector((0, 0, 1)), 0) for f in (.65, .75, .85, .95, 1.0)]
        card_cloud(f'cane{k}_leaves', tips, M_card('BambooLeaves', 'leaf_green.png'), cv, rnd, 6, .55, .45, 0)
        ph = rnd.uniform(0, 2)
        clip(cv, 'sway', 'rotation_euler', [(0, tuple(cv.rotation_euler)), (2 + ph * .2, (cv.rotation_euler.x + .03, cv.rotation_euler.y + .02, 0)), (5, tuple(cv.rotation_euler))])
    cyl('ground_litter', 1.5, .01, (0, 0, 0), mat('BambooLitter', 0x8a7a4a, 0, .9, ntex='dirt_nrm.jpg', nstr=.6), rt, 48)

def fallen_leaves_tile(rt):
    rnd = random.Random(81)
    box('ground', (2, 2, .02), (0, 0, -.01), mat('Dirt', 0xffffff, 0, .9, tex='dirt_col.jpg', ntex='dirt_nrm.jpg', nstr=.8), rt)
    for nm, tex, n in (('maple', 'maple.png', 60), ('ginkgo', 'ginkgo.png', 50)):
        g = [(Vector((rnd.uniform(-.95, .95), rnd.uniform(-.95, .95), .004 + rnd.uniform(0, .02))), Vector((0, 0, 1)), 0) for _ in range(n)]
        card_cloud(f'{nm}_leaves', g, M_card(f'{nm.title()}Cards', tex), rt, rnd, 1, .4, .02, 0, flat=1.0)

def petal_rain(rt):
    """just the falling petals over a 4 x 4 m area (drop it in front of any shot)"""
    rnd = random.Random(91)
    falling('petal', M_card('PetalCard', 'petal.png'), rt, rnd, 120, 2.0, 3.5, 6.0, .045, 'petals')
    o = mesh_obj('ground_marker', [(-.01, -.01, 0), (.01, -.01, 0), (.01, .01, 0), (-.01, .01, 0)], [(0, 1, 2, 3)], M_card('PetalCard', 'petal.png'), rt)
petal_rain.keep_origin = True

def stone_lantern(rt):
    S = mat('GraniteLantern', 0xffffff, 0, .9, tex='stone_gray_col.jpg', ntex='stone_gray_nrm.jpg', nstr=1.2)
    lathe('base', [(0, 0), (.28, 0), (.28, .06), (.2, .1), (.12, .12), (0, .12)], (0, 0, 0), S, rt, 8, smooth=False)
    c = cyl('post', .08, .55, (0, 0, .12), S, rt, 8, smooth=False); uv_cyl(c, .4)
    lathe('platform', [(0, 0), (.15, 0), (.24, .05), (.24, .09), (0, .09)], (0, 0, .67), S, rt, 8, smooth=False)
    fb = box('firebox', (.3, .3, .24), (0, 0, .88), S, rt); uv_box(fb, .5)
    cut = [box('win_x', (.4, .14, .12), (0, 0, .88)), box('win_y', (.14, .4, .12), (0, 0, .88))]
    boolean(fb, cut, 'DIFFERENCE')
    sphere('flame_glow', .05, (0, 0, .87), mat('LanternFire', 0xffb055, 0, .4, emit=0xffb055, emit_s=12), rt, 16, 8)
    lathe('roof', [(0, 0), (.36, 0), (.38, .03), (.2, .14), (.06, .2), (0, .2)], (0, 0, 1.0), S, rt, 8, smooth=False)
    lathe('finial', [(0, 0), (.05, 0), (.06, .05), (.035, .1), (.045, .13), (0, .17)], (0, 0, 1.2), S, rt, 16)
    for k in range(6):
        crumple(f'moss{k}', .04, (math.cos(k) * .25, math.sin(k) * .25, .05), mat('MossClump', 0x56743a, 0, .9), rt, k, 2, .3)

def wood_bridge(rt):
    W = mat('BridgeWood', 0xffffff, 0, .7, tex='wood_pine_col.jpg', ntex='wood_pine_nrm.jpg', nstr=.6); R = mat('BridgeRed', 0xa8322a, 0, .5)
    L, Wd, A = 3.0, 1.0, .45
    n = 22
    for k in range(n):
        t = (k + .5) / n; x = (t - .5) * L; z = A * math.sin(math.pi * t) + .1
        b = box(f'plank{k}', (L / n * .92, Wd, .04), (x, 0, z), W, rt, bev=.004, rot=(0, -math.atan(A * math.pi / L * math.cos(math.pi * t)), 0)); uv_box(b, .5)
    for s in (-1, 1):
        pts = [Vector(((t - .5) * L, s * Wd / 2, A * math.sin(math.pi * t) + .05)) for t in [j / 20 for j in range(21)]]
        tube(f'beam{s}', pts, .05, W, rt, 8)
        rail = [p + Vector((0, 0, .75)) for p in pts]
        tube(f'rail{s}', rail, .035, R, rt, 10)
        for j in range(0, 21, 4):
            tube(f'post{s}{j}', [pts[j] - Vector((0, 0, .05)), rail[j] + Vector((0, 0, .04))], .04, R, rt, 8)
            sphere(f'post_cap{s}{j}', .05, tuple(rail[j] + Vector((0, 0, .05))), mat('BridgeBrass', 0xc9a24a, 1, .3), rt, 12, 8)
        tube(f'rail_mid{s}', [p + Vector((0, 0, .38)) for p in pts], .02, R, rt, 8)
    for x in (-L / 2, L / 2):
        for s in (-1, 1): box(f'footing{x}{s}', (.3, .2, .2), (x, s * Wd / 2, 0), mat('Granite', 0xffffff, 0, .9, tex='stone_gray_col.jpg'), rt)

def stepping_stones(rt):
    rnd = random.Random(101)
    S = mat('SteppingStone', 0xffffff, 0, .85, tex='stone_gray_col.jpg', ntex='stone_gray_nrm.jpg', nstr=1.0)
    box('lawn', (1.4, 3.2, .02), (0, 0, -.01), mat('Lawn', 0xffffff, 0, .9, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=.6), rt)
    for k in range(7):
        y = -1.35 + k * .45; x = math.sin(k * .9) * .18
        o = cyl(f'stone{k}', .2, .05, (x, y, -.01), S, rt, 20, bev=.015)
        for v in o.data.vertices:
            a = math.atan2(v.co.y, v.co.x); f = 1 + .15 * noise.noise(Vector((math.cos(a), math.sin(a), k)) * 1.5)
            v.co.x *= f; v.co.y *= f * .85
        uv_box(o, .6); o.rotation_euler = (0, 0, rnd.uniform(0, 3))
    for k in range(30):
        a = rnd.uniform(0, 6.28)
        crumple(f'tuft{k}', .035, (rnd.uniform(-.65, .65), rnd.uniform(-1.55, 1.55), .01), mat('GrassTuft', 0x5d8a3a, 0, .9), rt, k, 2, .5)

ASSETS = {'ka_cherry_blossom': cherry_blossom, 'ka_ginkgo_tree': ginkgo_tree, 'ka_maple_tree': maple_tree, 'ka_summer_tree': summer_tree,
          'ka_winter_tree': winter_tree, 'ka_bonsai': bonsai, 'ka_bamboo_grove': bamboo_grove, 'ka_tile_fallen_leaves': fallen_leaves_tile,
          'ka_petal_rain': petal_rain, 'ka_stone_lantern': stone_lantern, 'ka_wood_bridge': wood_bridge, 'ka_stepping_stones': stepping_stones}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
