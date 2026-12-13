"""Batch 42: water & landscape set pieces: ocean swell tile, waterfall, plaza fountain, rowboat, sailboat, pier, desert island,
iceberg (tip vs hidden mass), volcano, whirlpool, beach, cliff edge.  run: python3 a_water.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Matrix
from a_buildings import M_steel
from a_meta2 import M_glow, M_wood, M_dark_wood

TEAL, MAG = 0x15aba4, 0xdb078f
def node(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; o.rotation_euler = rot; return o
def cyck(dur, vals):
    n = len(vals); return [(dur * i / n, vals[i]) for i in range(n)] + [(dur, vals[0])]
def M_water(): return mat('Water', 0x1d7fa8, 0, .18, alpha=.85, coat=.3, ior=1.33)
def M_foam(): return mat('Foam', 0xf4fbff, 0, .7)
def M_sand(): return mat('Sand', 0xe2c991, 0, .95)
def M_rock(): return mat('Rock', 0x6d6a66, 0, .9)

def grid(name, nx, ny, sx, sy, h, m, parent, loc=(0, 0, 0), smooth=True):
    bm = bmesh.new()
    vs = [[bm.verts.new((-sx / 2 + sx * i / nx, -sy / 2 + sy * j / ny, h(-sx / 2 + sx * i / nx, -sy / 2 + sy * j / ny))) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    o = from_bm(name, bm, m, parent); o.location = loc
    if smooth: shade(o, True, 60)
    return o

def loft(name, secs, m, parent, cap0=True, cap1=False):
    bm = bmesh.new(); rows = [[bm.verts.new(p) for p in s] for s in secs]
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a) - 1): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    if cap0: bm.faces.new(rows[0][::-1])
    if cap1: bm.faces.new(rows[-1])
    o = from_bm(name, bm, m, parent); shade(o, True, 40); return o

def hull(name, L, W, D, m, parent, sheer=.25, transom=.7, n=16, k=11):
    secs = []
    for s in range(n + 1):
        t = s / n
        w = W / 2 * (transom + (1 - transom) * math.sin(min(t / .45, 1) * math.pi / 2)) if t < .45 else W / 2 * max(.01, math.sqrt(max(0, 1 - ((t - .45) / .55) ** 2)))
        top = D * sheer * t ** 3; d = D * (1 - .35 * t ** 3)
        sec = []
        for i in range(k):
            a = -math.pi / 2 + math.pi * i / (k - 1)
            sec.append((w * math.sin(a), -L / 2 + L * t, top - d * math.cos(a) ** .8))
        secs.append(sec)
    o = loft(name, secs, m, parent)
    md = o.modifiers.new('sol', 'SOLIDIFY'); md.thickness = .025; md.offset = -1
    return o

def hull_rim(name, L, W, D, m, parent, sheer=.25, transom=.7, n=16):
    pts = []
    for side in (1, -1):
        rng = range(n + 1) if side == 1 else range(n, -1, -1)
        for s in rng:
            t = s / n
            w = W / 2 * (transom + (1 - transom) * math.sin(min(t / .45, 1) * math.pi / 2)) if t < .45 else W / 2 * max(.01, math.sqrt(max(0, 1 - ((t - .45) / .55) ** 2)))
            pts.append((side * w, -L / 2 + L * t, D * sheer * t ** 3 + .01))
    return tube(name, pts, .022, m, parent, 6)

def bob(ob, name, dur, base_z, amp=.04, roll=.05, pitch=.03):
    clip(ob, name, 'location', cyck(dur, [(0, 0, base_z), (0, 0, base_z + amp), (0, 0, base_z), (0, 0, base_z - amp)]))
    clip(ob, name, 'rotation_euler', cyck(dur, [(0, roll, 0), (pitch, 0, 0), (0, -roll, 0), (-pitch, 0, 0)]))

# ------------------------------------------------------------ ocean swell tile: scrolls one wavelength per loop ('swell')
def ocean_tile(rt):
    lam = 2.0; k = 2 * math.pi / lam
    h = lambda x, y: .16 * (math.sin(k * x) ** 3 if math.sin(k * x) > 0 else .35 * math.sin(k * x)) + .03 * math.sin(k * 2 * y + x)
    sw = node('swell', rt)
    grid('sea', 120, 60, 16, 8, h, mat('Sea', 0x13698f, 0, .22, coat=.3, alpha=.95), sw, smooth=True)
    for i in range(-4, 4):
        x = (i + .25) * lam
        tube(f'crest_foam{i}', [(x, -4 + 8 * j / 20, .165 + .02 * math.sin(j)) for j in range(21)], .025, M_foam(), sw, 6)
    clip(sw, 'swell', 'location', [(0, (0, 0, 0)), (4, (lam, 0, 0))], linear=True)
    cyl('deep', 8, .6, (0, 0, -.7), mat('Deep', 0x0a3346, 0, .3), rt, 8, rot=(0, 0, 0)).scale = (1, .5, 1)
    rest(0)
ocean_tile.keep_origin = True

# ------------------------------------------------------------ waterfall: rock cliff, streaking water sheet, mist, pool ripples ('flow')
def waterfall(rt):
    rnd = random.Random(7); rock = M_rock(); moss = mat('Moss', 0x4c7a34, 0, .9)
    for side in (-1, 1):
        for k in range(14):
            z = rnd.uniform(.2, 3.2); x = side * rnd.uniform(.7, 1.6)
            sphere(f'cliff{side}_{k}', rnd.uniform(.45, .8), (x, rnd.uniform(.3, .9), z), rock, rt, 14, 8, (1, .8, 1.1))
    box('cliff_back', (2.2, .8, 3.6), (0, .9, 1.8), rock, rt, bev=.2, seg=2)
    for k in range(10): sphere(f'moss{k}', rnd.uniform(.15, .3), (rnd.uniform(-1.6, 1.6), .4, rnd.uniform(3.2, 3.6)), moss, rt, 10, 6, (1, 1, .5))
    box('lip', (1.2, .6, .15), (0, .3, 3.5), rock, rt, bev=.06)
    pool = mat('Pool', 0x1d7fa8, 0, .05, alpha=.85, coat=1)
    lathe('pool', [(0, .02), (1.9, .02), (2.0, .08), (2.0, .0), (0, 0)], (0, -1.0, 0), pool, rt, 48)
    for k in range(16): sphere(f'pool_rock{k}', rnd.uniform(.15, .3), (math.cos(k * .39) * 2.05, -1.0 + math.sin(k * .39) * 2.05, .05), rock, rt, 10, 6, (1, 1, .6))
    # sheet: arc from lip down to pool
    sheet_m = mat('FallWater', 0xdff4ff, 0, .1, alpha=.65, emit=0xbfe8ff, emit_s=.3)
    arc = lambda u: (0, -.05 - .55 * u ** .5, 3.5 - 3.5 * u)
    grid('fall_sheet', 4, 20, 1.0, 1.0, lambda x, y: 0, sheet_m, rt).data.vertices.foreach_set('co', [c for j in range(21) for i in range(5) for c in (-.5 + i * .25, arc(j / 20)[1], arc(j / 20)[2])])
    for k in range(18):
        s = node(f'streak{k}', rt); x = -.45 + .9 * k / 17
        box(f'streak_bar{k}', (.03, .02, .5), (0, 0, 0), M_foam(), s)
        ph = (k * .37) % 1.0
        keys = []
        for f in range(9):
            u = ((f / 8) + ph) % 1.0; p = arc(u)
            keys.append((f / 8 * 1.6, (x, p[1] - .03, p[2])))
        clip(s, 'flow', 'location', keys, linear=True)
        s.location = keys[0][1]
    for k in range(6):
        m = node(f'mist{k}', rt, (math.cos(k) * .5, -.6 + math.sin(k) * .3, .2))
        sphere(f'mist_puff{k}', .35, (0, 0, 0), mat('Mist', 0xffffff, 0, 1, alpha=.35), m, 14, 8)
        clip(m, 'flow', 'scale', cyck(1.6, [(1, 1, 1), (1.3, 1.3, 1.1)] if k % 2 else [(1.25, 1.25, 1.1), (1, 1, 1)]))
    for k in range(3):
        r = node(f'ripple{k}', rt, (0, -.6, .03))
        torus(f'ripple_ring{k}', .4, .012, (0, 0, 0), M_foam(), r, 48, 4)
        clip(r, 'flow', 'scale', [(0, (.4, .4, 1)), (k * .53, (.4 + k * .9, .4 + k * .9, 1)), (1.6, (3.0, 3.0, 1))] if k else [(0, (.4, .4, 1)), (1.6, (3.0, 3.0, 1))])
    rest(0)
waterfall.keep_origin = True

# ------------------------------------------------------------ plaza fountain: tiered basins, parabolic jets ('spray')
def fountain(rt):
    stone = mat('FountainStone', 0xd8d2c6, 0, .6); water = M_water()
    lathe('basin', [(0, 0), (2.0, 0), (2.0, .45), (1.85, .45), (1.85, .1), (0, .1)], (0, 0, 0), stone, rt, 64, smooth=False)
    lathe('basin_water', [(0, .3), (1.85, .3)], (0, 0, 0), water, rt, 64, close_bot=False)
    lathe('column', [(0, .1), (.35, .1), (.25, .4), (.18, 1.2), (.25, 1.3), (.9, 1.35), (.92, 1.5), (.18, 1.5), (.12, 2.2), (.4, 2.25), (.42, 2.35), (.1, 2.35), (.06, 2.6), (0, 2.6)], (0, 0, 0), stone, rt, 48)
    lathe('tier_water', [(0, 1.45), (.85, 1.45)], (0, 0, 0), water, rt, 48, close_bot=False)
    fm = mat('Jet', 0xe6f7ff, 0, .1, alpha=.7, emit=0xd0f0ff, emit_s=.4)
    top = node('top_jet', rt, (0, 0, 2.6))
    for k in range(8):
        a = k * math.pi / 4
        pts = [(math.cos(a) * t * .5, math.sin(a) * t * .5, .6 * t - .9 * t * t) for t in [i / 10 for i in range(11)]]
        tube(f'top_arc{k}', pts, .018, fm, top, 6)
    clip(top, 'spray', 'scale', cyck(1.2, [(1, 1, 1), (1.08, 1.08, 1.15)]))
    ring = node('ring_jets', rt, (0, 0, .45))
    for k in range(12):
        a = k * math.pi / 6; x0, y0 = math.cos(a) * 1.85, math.sin(a) * 1.85
        pts = [(x0 - math.cos(a) * t * .8, y0 - math.sin(a) * t * .8, 1.4 * t - 1.75 * t * t) for t in [i / 12 for i in range(13)]]
        tube(f'ring_arc{k}', pts, .02, fm, ring, 6)
        cyl(f'nozzle{k}', .03, .06, (x0, y0, -.03), M_steel(), rt, 8)
    clip(ring, 'spray', 'scale', cyck(1.2, [(1, 1, 1.1), (1, 1, .92)]))
    for k in range(3):
        r = node(f'ripple{k}', rt, (0, 0, .305))
        torus(f'ripple_ring{k}', .5 + k * .45, .01, (0, 0, 0), M_foam(), r, 48, 4)
        clip(r, 'spray', 'scale', cyck(1.2, [(1, 1, 1), (1.12, 1.12, 1)]))
    rest(0)

# ------------------------------------------------------------ wooden rowboat with seats & oars ('bob', 'row')
def rowboat(rt):
    b = node('boat', rt, (0, 0, .3))
    hull('hull', 3.0, 1.2, .5, mat('BoatPaint', 0x2f6f8f, 0, .5), b)
    hull_rim('gunwale', 3.0, 1.2, .5, M_dark_wood(), b)
    for y in (-.7, .1, .8): box(f'seat{y}', (1.05 - abs(y) * .25, .25, .04), (0, y, -.12), M_wood(), b)
    for x in (-.15, 0, .15): box(f'floor{x}', (.12, 2.2, .02), (x, 0, -.44), M_wood(), b)
    for sx in (-1, 1):
        o = node(f'oar{sx}', b, (sx * .55, .1, .03))
        cyl(f'oar_shaft{sx}', .025, 1.9, (0, 0, 0), M_wood(), o, 10, rot=(0, sx * math.pi / 2, 0))
        box(f'oar_blade{sx}', (.45, .02, .14), (sx * 1.7, 0, 0), M_wood(), o, bev=.01)
        o.rotation_euler = (0, sx * .35, 0)
        clip(o, 'row', 'rotation_euler', cyck(2, [(0, sx * .35, -sx * .5), (0, sx * .1, sx * .5)]))
    bob(b, 'bob', 3, .3)
    rest(0)
rowboat.keep_origin = True

# ------------------------------------------------------------ small sailboat: hull, mast, boom, billowed sail ('bob', 'sail')
def sailboat(rt):
    b = node('boat', rt, (0, 0, .4))
    hull('hull', 4.0, 1.5, .7, mat('HullWhite', 0xf2f2ee, 0, .35, coat=.6), b, sheer=.2, transom=.6)
    hull_rim('rail', 4.0, 1.5, .7, M_steel(), b, sheer=.2, transom=.6)
    box('deck', (1.2, 2.6, .04), (0, .2, -.05), M_wood(), b)
    box('cabin', (.9, 1.0, .35), (0, -.4, .12), mat('HullWhite', 0xf2f2ee, 0, .35), b, bev=.08, seg=3)
    box('stripe_teal', (1.52, 3.4, .06), (0, .05, -.18), mat('StripeTeal', TEAL, 0, .4), b).scale = (1, 1, 1)
    cyl('mast', .04, 4.2, (0, .6, 0), M_steel(), b, 12)
    sail_m = mat('Sail', 0xfbfaf4, 0, .8, double=True)
    def sail_h(x, y): return 0
    bm = bmesh.new(); rows = []
    for j in range(13):
        v = j / 12; w = 1.9 * (1 - v)
        rows.append([bm.verts.new((.18 * math.sin(math.pi * i / 6) * (1 - v), .6 - w * i / 6, .4 + 3.6 * v)) for i in range(7)])
    for a, c in zip(rows, rows[1:]):
        for i in range(6): bm.faces.new((a[i], a[i + 1], c[i + 1], c[i]))
    sl = node('sail_pivot', b, (0, 0, 0))
    from_bm('mainsail', bm, sail_m, sl)
    box('boom', (.06, 2.0, .06), (0, -.4, .4), M_steel(), sl)
    clip(sl, 'sail', 'rotation_euler', cyck(4, [(0, 0, .15), (0, 0, -.25)]))
    tube('jib_stay', [(0, .6, 4.2), (0, 2.0, .1)], .008, M_steel(), b, 4)
    bob(b, 'bob', 3.5, .4, amp=.05, roll=.08)
    rest(0)
sailboat.keep_origin = True

# ------------------------------------------------------------ wooden pier with posts, bollards, lamp ('lap' ripples, 'glow')
def pier(rt):
    wood = M_wood(); dark = M_dark_wood()
    for k in range(28): box(f'plank{k}', (2.0, .2, .05), (0, k * .22, 1.0), wood if k % 3 else mat('PlankAlt', 0x9a6b44, 0, .7), rt, bev=.008)
    for k in range(5):
        for sx in (-1, 1): cyl(f'post{k}{sx}', .1, 1.6, (sx * .9, k * 1.5, -.5), dark, rt, 12)
    for sx in (-1, 1):
        box(f'stringer{sx}', (.08, 6.2, .14), (sx * .9, 3.0, .9), dark, rt)
        for k in range(5): cyl(f'rail_post{k}{sx}', .04, .9, (sx * .95, k * 1.5, 1.02), dark, rt, 8)
        tube(f'rope{sx}', [(sx * .95, k * .15, 1.8 - .08 * math.sin(math.pi * (k % 10) / 10)) for k in range(41)], .015, mat('Rope', 0xcbb38a, 0, .9), rt, 6)
    cyl('bollard', .1, .25, (.6, 5.8, 1.02), mat('Iron', 0x2a2a2a, .6, .4), rt, 16)
    cyl('lamp_pole', .04, 2.2, (-.95, 6.0, 1.02), mat('Iron', 0x2a2a2a, .6, .4), rt, 10)
    lamp = node('lamp', rt, (-.95, 6.0, 3.25))
    sphere('lamp_globe', .15, (0, 0, 0), M_glow('PierLamp', 0xffd28a, 6), lamp, 16, 10)
    clip(lamp, 'glow', 'scale', cyck(2.5, [(1, 1, 1), (.95, .95, .95), (1, 1, 1), (.97, .97, .97)]))
    grid('water', 30, 30, 8, 9, lambda x, y: .03 * math.sin(x * 2) * math.cos(y * 1.6), M_water(), rt, loc=(0, 3, 0))
    for k in range(5):
        r = node(f'ripple{k}', rt, (.9, k * 1.5, .04))
        torus(f'ripple_ring{k}', .16, .008, (0, 0, 0), M_foam(), r, 32, 4)
        clip(r, 'lap', 'scale', cyck(2, [(1, 1, 1), (1.6, 1.6, 1)]))
    rest(0)
pier.keep_origin = True

# ------------------------------------------------------------ castaway island: sand mound, palm, shells, sea ring ('sway')
def desert_island(rt):
    lathe('sea', [(0, 0), (4.5, 0)], (0, 0, 0), M_water(), rt, 64, close_bot=False)
    lathe('island', [(0, .7), (.9, .68), (1.6, .45), (2.1, .12), (2.4, -.05)], (0, 0, 0), M_sand(), rt, 64)
    lathe('foam_ring', [(2.25, .02), (2.55, .02)], (0, 0, 0), M_foam(), rt, 64, close_bot=False, close_top=False)
    trunk_m = mat('PalmTrunk', 0x8b6b45, 0, .8); leaf = mat('PalmLeaf', 0x3f8f3a, 0, .6, double=True)
    pts = [(.3 + .25 * math.sin(t / 10 * 1.2), .1, .65 + 3.0 * t / 10) for t in range(11)]
    for k in range(10):
        a, c = Vector(pts[k]), Vector(pts[k + 1])
        cyl(f'trunk{k}', .13 - k * .006, (c - a).length + .02, tuple(a), trunk_m, rt, 12, r2=.12 - k * .006).rotation_euler = Vector((0, 0, 1)).rotation_difference(c - a).to_euler()
    crown = node('crown', rt, pts[-1])
    for k in range(8):
        f = node(f'frond{k}', crown, (0, 0, 0), (0, 0, k * math.pi / 4))
        bm = bmesh.new(); rows = []
        for j in range(9):
            t = j / 8; w = .28 * math.sin(math.pi * t) + .02
            z = .25 * t - 1.0 * t * t
            rows.append([bm.verts.new((t * 1.6, -w, z - .05)), bm.verts.new((t * 1.6, 0, z + .04)), bm.verts.new((t * 1.6, w, z - .05))])
        for a, c in zip(rows, rows[1:]):
            for i in range(2): bm.faces.new((a[i], a[i + 1], c[i + 1], c[i]))
        from_bm(f'leaf{k}', bm, leaf, f)
        clip(f, 'sway', 'rotation_euler', cyck(3, [(0, .05, k * math.pi / 4), (0, -.08, k * math.pi / 4 + .05)]))
    for k in range(3): sphere(f'coconut{k}', .1, (math.cos(k * 2.1) * .12, math.sin(k * 2.1) * .12, -.12), mat('Coconut', 0x5a3a1c, 0, .7), crown, 12, 8)
    for k in range(5): sphere(f'shell{k}', .05, (math.cos(k * 1.3 + 1) * 1.4, math.sin(k * 1.3 + 1) * 1.4, .52 - .08 * k), mat('Shell', 0xf3d6c6, 0, .5), rt, 10, 6, (1, 1, .5))
    for i, ch in enumerate('SOS'): text(f'sos{i}', ch, .45, (-.9 + i * .45, -.9, .5), mat('SOSStone', 0x7a746b, 0, .9), rt, depth=.04, rot=(0, 0, 0))
    rest(0)

# ------------------------------------------------------------ iceberg: small visible tip, huge hidden mass under clear water ('bob')
def iceberg(rt):
    rnd = random.Random(12)
    def hull_pts(n, sx, sy, z0, z1, seed):
        r = random.Random(seed); return [Vector((r.uniform(-sx, sx), r.uniform(-sy, sy), r.uniform(z0, z1))) for _ in range(n)]
    def chunk(name, pts, m, parent):
        bm = bmesh.new(); [bm.verts.new(p) for p in pts]
        bmesh.ops.convex_hull(bm, input=bm.verts)
        o = from_bm(name, bm, m, parent); shade(o, False); return o
    ice = mat('Ice', 0xe9f6ff, 0, .25, coat=.5); deep_ice = mat('IceDeep', 0x7fc2e6, 0, .3, alpha=.85)
    b = node('berg', rt)
    chunk('tip', hull_pts(26, .7, .5, 0, 1.4, 1) + [Vector((0, 0, 1.7))], ice, b)
    chunk('tip2', hull_pts(14, .35, .3, 0, 1.0, 2), ice, b).location = (.6, .2, 0)
    chunk('mass', hull_pts(40, 2.4, 1.8, -4.2, 0, 3) + [Vector((0, 0, -4.8))], deep_ice, b)
    clip(b, 'bob', 'location', cyck(5, [(0, 0, 0), (0, 0, .06), (0, 0, 0), (0, 0, -.06)]))
    clip(b, 'bob', 'rotation_euler', cyck(5, [(0, .015, 0), (.01, 0, 0), (0, -.015, 0), (-.01, 0, 0)]))
    box('waterline', (7, 5, 5.0), (0, 0, -2.5), mat('ClearSea', 0x2a8ec4, 0, .05, alpha=.28, ior=1.33), rt)
    grid('surface', 40, 30, 7, 5, lambda x, y: .03 * math.sin(x * 3 + y), mat('SeaTop', 0x2a8ec4, 0, .05, alpha=.55, coat=1), rt, loc=(0, 0, .002))
    rest(0)
iceberg.keep_origin = True

# ------------------------------------------------------------ volcano: crater, lava glow & streams, smoke ('erupt')
def volcano(rt):
    rock = mat('Basalt', 0x3a3431, 0, .9); lava = M_glow('Lava', 0xff5a1a, 6)
    lathe('cone', [(0, 2.3), (.55, 2.3), (.75, 2.6), (1.4, 2.0), (2.6, .9), (3.6, .2), (4.0, 0)], (0, 0, 0), rock, rt, 64)
    lathe('lava_pool', [(0, 2.35), (.6, 2.35)], (0, 0, 0), lava, rt, 32, close_bot=False)
    rnd = random.Random(9)
    for k in range(5):
        a = k * 1.25 + .3; pts = []
        for t in range(13):
            u = t / 12; r = .75 + u * 3.0
            z = 2.6 - 2.6 * u ** .9 if u > .05 else 2.6
            pts.append((math.cos(a + .2 * math.sin(u * 5)) * r, math.sin(a + .2 * math.sin(u * 5)) * r, max(.05, z * (1 - .25 * u)) + .03))
        tube(f'lava_stream{k}', pts, .07 - .02 * (k % 2), lava, rt, 6)
    for k in range(20):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(1.0, 3.6)
        sphere(f'boulder{k}', rnd.uniform(.1, .3), (math.cos(a) * r, math.sin(a) * r, max(.1, 2.6 * (1 - (r - .75) / 3.2))), rock, rt, 10, 6, (1.2, 1, .8))
    sm = mat('Smoke', 0x5c5856, 0, 1, alpha=.7)
    for k in range(7):
        p = node(f'smoke{k}', rt, (0, 0, 2.6))
        sphere(f'puff{k}', .5 + k * .05, (0, 0, 0), sm, p, 16, 10)
        ph = k / 7 * 3
        keys = []
        for f in range(7):
            u = ((f / 6) * 3 + ph) % 3 / 3
            keys.append((f / 6 * 3, (.4 * u * math.sin(k), .3 * u, 2.6 + 3.4 * u)))
        clip(p, 'erupt', 'location', keys, linear=True)
        p.location = keys[0][1]
        clip(p, 'erupt', 'scale', [(0, (.4, .4, .4)), (1.5, (1.6, 1.6, 1.4)), (3, (.4, .4, .4))])
    for k in range(6):
        e = node(f'ember{k}', rt, (0, 0, 2.5))
        sphere(f'ember_rock{k}', .07, (0, 0, 0), lava, e, 8, 6)
        a = k * 1.05; keys = [(t / 8 * 1.5, (math.cos(a) * 1.4 * t / 8, math.sin(a) * 1.4 * t / 8, 2.5 + 2.4 * (t / 8) - 2.6 * (t / 8) ** 2)) for t in range(9)]
        clip(e, 'erupt', 'location', keys + [(3.0, keys[-1][1])])
    rest(.8)
volcano.keep_origin = True

# ------------------------------------------------------------ whirlpool: spiral foam arms + funnel ('swirl')
def whirlpool(rt):
    lathe('funnel', [(4.0, 0), (2.5, -.05), (1.4, -.25), (.7, -.7), (.3, -1.5), (.1, -2.5)], (0, 0, 0), mat('Vortex', 0x0f4f6f, 0, .05, coat=1), rt, 64, close_bot=False, close_top=False)
    sw = node('spiral', rt)
    for arm in range(5):
        pts = []
        for t in range(41):
            u = t / 40; r = 4.0 * (1 - u) + .15; a = arm * 2 * math.pi / 5 + u * 9
            z = -.05 if r > 2.5 else (-.25 if r > 1.4 else -.7 * (1.4 - r) / .7 - .25 if r > .7 else -1.5 * (.7 - r) / .4 - .7)
            pts.append((math.cos(a) * r, math.sin(a) * r, max(z, -2.4) + .03))
        tube(f'foam_arm{arm}', pts, .05 - .006 * arm, M_foam(), sw, 6)
    clip(sw, 'swirl', 'rotation_euler', [(0, (0, 0, 0)), (4, (0, 0, -2 * math.pi))], linear=True)
    lathe('sea_ring', [(4.0, 0), (6.0, 0)], (0, 0, 0), M_water(), rt, 64, close_bot=False, close_top=False)
    rest(0)
whirlpool.keep_origin = True

# ------------------------------------------------------------ beach: sand, wet band, lapping waves, parasol, towel, sandcastle ('lap')
def beach(rt):
    grid('sand', 24, 16, 8, 6, lambda x, y: .04 * math.sin(x * .7) + .06 * (y + 3) / 6, M_sand(), rt, loc=(0, 0, 0))
    box('wet_sand', (8, .8, .02), (0, -2.4, .0), mat('WetSand', 0xb89c66, 0, .3), rt)
    sea = node('sea', rt)
    grid('sea_plane', 30, 10, 8, 3, lambda x, y: .02 * math.sin(x * 2), M_water(), sea, loc=(0, -4.2, -.02))
    wf = node('wave_front', rt, (0, -2.8, .02))
    tube('wave_foam', [(-4 + 8 * i / 30, .08 * math.sin(i * 1.3), 0) for i in range(31)], .04, M_foam(), wf, 6)
    box('wave_sheet', (8, .6, .01), (0, -.3, -.01), mat('Shallow', 0x7fd4e0, 0, .05, alpha=.6), wf)
    clip(wf, 'lap', 'location', cyck(4, [(0, -2.8, .02), (0, -2.15, .03)]))
    p = node('parasol', rt, (1.6, .6, .1))
    cyl('pole', .025, 2.1, (0, 0, 0), M_steel(), p, 10, rot=(.12, 0, 0))
    for k in range(8):
        lathe(f'canopy{k}', [(0, 2.2), (1.2, 1.75)], (0, .25, 0), mat('ParasolTeal' if k % 2 else 'ParasolWhite', TEAL if k % 2 else 0xffffff, 0, .6, double=True), p, 3, close_bot=False, smooth=False).rotation_euler = (0, 0, k * math.pi / 4)
    clip(p, 'lap', 'rotation_euler', cyck(4, [(0, 0, 0), (0, .03, 0)]))
    box('towel', (.9, 1.8, .015), (.4, .2, .14), mat('Towel', MAG, 0, .9), rt)
    for k in range(5): box(f'towel_stripe{k}', (.9, .08, .017), (.4, -.5 + k * .35, .14), mat('TowelStripe', 0xffffff, 0, .9), rt)
    sc = node('sandcastle', rt, (-1.8, -1.2, .05))
    box('castle_base', (.8, .8, .25), (0, 0, .12), M_sand(), sc, bev=.03)
    for dx in (-.35, .35):
        for dy in (-.35, .35):
            cyl(f'castle_tower{dx}{dy}', .13, .45, (dx, dy, 0), M_sand(), sc, 14)
            cyl(f'castle_roof{dx}{dy}', .15, .12, (dx, dy, .45), M_sand(), sc, 14, r2=.0)
    cyl('castle_keep', .2, .7, (0, 0, .25), M_sand(), sc, 16)
    box('flag', (.15, .005, .1), (.08, 0, 1.05), mat('FlagMag', MAG, 0, .6), sc)
    cyl('flagpole', .006, .25, (0, 0, .95), M_steel(), sc, 6)
    cyl('bucket', .12, .2, (-1.1, -.5, .08), mat('Bucket', 0xffc000, 0, .4), rt, 20, r2=.15)
    for k in range(10): box(f'footprint{k}', (.08, .2, .008), (-2.6 + k * .3, .8 - k * .15 + (k % 2) * .12, .06 + .06 * (.8 - k * .15 + 3) / 6), mat('Print', 0xc8ad76, 0, 1), rt).rotation_euler = (0, 0, -.45)
    rest(0)
beach.keep_origin = True

# ------------------------------------------------------------ cliff edge: grassy top, sheer drop, crumbling pebbles ('crumble')
def cliff_edge(rt):
    rnd = random.Random(21); rock = M_rock()
    box('cliff_block', (4, 3, 6), (0, 1.5, 3), rock, rt, bev=.25, seg=2)
    for k in range(30):
        z = rnd.uniform(.3, 5.6); x = rnd.uniform(-1.9, 1.9)
        sphere(f'face_rock{k}', rnd.uniform(.25, .55), (x, .05, z), rock, rt, 10, 6, (1.2, .5, .9))
    grid('grass_top', 12, 9, 4, 3, lambda x, y: .03 * math.sin(x * 4 + y * 3), mat('Grass', 0x5f9a3c, 0, .85), rt, loc=(0, 1.5, 6.02))
    for k in range(40):
        x, y = rnd.uniform(-1.9, 1.9), rnd.uniform(.05, .3)
        cyl(f'grass_blade{k}', .012, rnd.uniform(.1, .22), (x, y, 6.0), mat('Grass', 0x5f9a3c, 0, .85), rt, 4, r2=0)
    for k in range(5):
        pb = node(f'pebble{k}', rt, (-.8 + k * .4, -.05, 6.0))
        sphere(f'pebble_rock{k}', .06 + .02 * (k % 2), (0, 0, 0), rock, pb, 8, 6)
        d = k * .3
        clip(pb, 'crumble', 'location', [(0, (-.8 + k * .4, -.05, 6.0)), (d, (-.8 + k * .4, -.05, 6.0)), (d + .3, (-.8 + k * .4, -.35, 5.5)),
                                         (d + 1.2, (-.8 + k * .4, -.9, 0)), (3.0, (-.8 + k * .4, -.9, 0))])
    lathe('mist_base', [(0, .2), (3.5, .2)], (0, -.5, 0), mat('ValleyMist', 0xffffff, 0, 1, alpha=.4), rt, 48, close_bot=False)
    rest(0)
cliff_edge.keep_origin = True

ASSETS = {'ka_ocean_tile': ocean_tile, 'ka_waterfall': waterfall, 'ka_fountain': fountain, 'ka_rowboat': rowboat, 'ka_sailboat': sailboat,
          'ka_pier': pier, 'ka_desert_island': desert_island, 'ka_iceberg': iceberg, 'ka_volcano': volcano, 'ka_whirlpool': whirlpool,
          'ka_beach': beach, 'ka_cliff_edge': cliff_edge}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
