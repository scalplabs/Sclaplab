"""Batch 52: weather & nature FX. Tornado (spin), aurora (wave), storm cloud (strike: rain + lightning flash), falling leaves (fall),
geyser (erupt), ocean wave (crash), whirlpool (swirl), blizzard (blow), sun rays (shine), soap bubbles (rise), dandelion (blow: seeds fly),
puddle ripples (drip).  All loop.  run: python3 a_weather.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_meta2 import M_glow

TEAL, MAG = 0x15aba4, 0xdb078f
def node(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; o.rotation_euler = rot; return o
def cyck(dur, vals):
    n = len(vals); return [(dur * i / n, vals[i]) for i in range(n)] + [(dur, vals[0])]
def stick(name, a, b, r, m, parent, n=12):
    a, b = Vector(a), Vector(b); d = b - a
    o = cyl(name, r, d.length, tuple(a), m, parent, n); o.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler(); return o
def loop_path(p, cname, D, fn, n=12, scale_fn=None):
    """fn(u)->loc, u in [0,1) phase; scale_fn(u)->s. linear loop."""
    kl = [(D * j / n, fn(j / n)) for j in range(n + 1)]
    clip(p, cname, 'location', kl, linear=True); p.location = kl[0][1]
    if scale_fn:
        ks = [(D * j / n, (scale_fn(j / n),) * 3) for j in range(n + 1)]
        clip(p, cname, 'scale', ks, linear=True); p.scale = ks[0][1]

# ------------------------------------------------------------ tornado: twisted funnel of rings spins, debris orbits
def tornado(rt):
    tw = node('funnel', rt)
    for k in range(14):
        z = k * .22; r = .12 + (z / 3) ** 1.6 * 1.1
        ring = node(f'ring{k}', tw, (math.sin(k * .5) * .06 * k / 14, 0, z))
        torus(f'ring_body{k}', r, .05 + r * .12, (0, 0, 0), mat(f'TornadoGrey{k % 3}', [0x7a7f88, 0x8f949c, 0x666a72][k % 3], 0, .9, alpha=.65), ring, 28, 8)
        clip(ring, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (1.2, (0, 0, (2 if k % 2 else -2) * math.pi * (1 + k * .05)))], linear=True)
        clip(ring, 'spin', 'location', cyck(1.2, [(math.sin(k * .5) * .06 * k / 14, 0, z), (0, math.cos(k * .5) * .06 * k / 14, z)]))
    clip(tw, 'spin', 'rotation_euler', cyck(4.8, [(0, .05, 0), (.05, 0, 0), (0, -.05, 0), (-.05, 0, 0)]))
    random.seed(5)
    for k in range(14):
        d = node(f'debris{k}', rt)
        box(f'debris_body{k}', (.06, .04, .02) if k % 2 else (.03, .03, .1), (0, 0, 0), mat('Debris', [0x6a4a2a, 0x3a5a2a, 0x888888][k % 3], 0, .8), d).rotation_euler = (k, k * 2, 0)
        z = .2 + (k % 7) * .35; r = .25 + (z / 3) ** 1.5 * 1.2 + .15; ph = k / 14
        loop_path(d, 'spin', 1.2 + (k % 3) * .2, lambda u, z=z, r=r, ph=ph: (math.cos((u + ph) * 2 * math.pi) * r, math.sin((u + ph) * 2 * math.pi) * r, z + .1 * math.sin(u * 2 * math.pi)), 12)
    lathe('dust_skirt', [(0, 0), (.9, 0), (.5, .15), (0, .1)], (0, 0, 0), mat('DustSkirt', 0x9a8a70, 0, .95, alpha=.5), rt, 32)
    rest(0)

# ------------------------------------------------------------ aurora: glowing curtain ribbons that ripple
def aurora(rt):
    for b in range(3):
        bm = bmesh.new(); N = 40; H = 1.6 - b * .3
        cols = [0x40ff9a, 0x3ad8ff, 0xb05aff]
        rows = []
        for i in range(N + 1):
            x = -3 + 6 * i / N; y = .4 * math.sin(i * .35 + b) + b * .5
            rows.append((bm.verts.new((x, y, 2.0 + b * .2)), bm.verts.new((x, y, 2.0 + b * .2 + H))))
        for i in range(N): bm.faces.new((rows[i][0], rows[i + 1][0], rows[i + 1][1], rows[i][1]))
        cur = node(f'curtain{b}', rt)
        o = from_bm(f'curtain_body{b}', bm, mat(f'Aurora{b}', cols[b], 0, .5, emit=cols[b], emit_s=4, alpha=.45, double=True), cur); shade(o, True, 60)
        clip(cur, 'wave', 'location', cyck(6, [(0, 0, 0), (.3, .2 * (b + 1), .05), (-.2, -.15, -.05), (0, .1, 0)]))
        clip(cur, 'wave', 'scale', cyck(6, [(1, 1, 1), (1.05, 1.6, 1.1), (.97, .7, .92)]))
    random.seed(9)
    for k in range(60):
        sphere(f'star{k}', .012, (random.uniform(-3.5, 3.5), random.uniform(1, 3), random.uniform(2.2, 4.5)), M_glow('StarW', 0xffffff, 6), rt, 4, 3)
    box('horizon_ridge', (7, .5, .3), (0, 2, .15), mat('Ridge', 0x0f141c, 0, .9), rt)
    for k in range(9):
        x = -3 + k * .75
        lathe(f'pine{k}', [(0, 0), (.04, 0), (.04, .1), (.18, .12), (.0, .7)], (x, 1.5, 0), mat('PineDark', 0x0d1a14, 0, .9), rt, 8)
    rest(0)

# ------------------------------------------------------------ storm cloud: rain streaks, lightning bolt flashes ('strike')
def storm_cloud(rt):
    cl = node('cloud', rt, (0, 0, 3))
    random.seed(11)
    for k in range(16):
        r = random.uniform(.35, .65)
        sphere(f'puff{k}', r, (random.uniform(-1.3, 1.3), random.uniform(-.4, .4), random.uniform(-.1, .35)), mat(f'StormGrey{k % 3}', [0x3a3f48, 0x4a505a, 0x2e323a][k % 3], 0, .95), cl, 16, 10, (1, 1, .7))
    clip(cl, 'strike', 'location', cyck(4, [(0, 0, 3), (.08, 0, 3.03)]))
    glow = node('cloud_flash', cl, (0, 0, .1))
    sphere('flash_core', .9, (0, 0, 0), M_glow('FlashWhite', 0xd8e8ff, 3), glow, 16, 10, (1.8, .6, .5))
    keysf = [(0, (.001,) * 3), (1.0, (.001,) * 3), (1.05, (1, 1, 1)), (1.12, (.3, .3, .3)), (1.18, (1, 1, 1)), (1.6, (.7, .7, .7)), (1.65, (.001,) * 3), (4, (.001,) * 3)]
    clip(glow, 'strike', 'scale', keysf); glow.scale = (.001,) * 3
    bolt = node('bolt', rt, (.2, 0, 2.8))
    pts = [(0, 0, 0), (-.15, 0, -.5), (.1, 0, -.9), (-.1, 0, -1.5), (.15, 0, -2.0), (0, 0, -2.8)]
    tube('bolt_main', pts, .035, M_glow('BoltBlue', 0xbfe0ff, 25), bolt, 6)
    tube('bolt_fork', [pts[2], (.35, 0, -1.3), (.45, 0, -1.8)], .02, M_glow('BoltBlue', 0xbfe0ff, 25), bolt, 6)
    clip(bolt, 'strike', 'scale', [(0, (1, 1, .001)), (1.0, (1, 1, .001)), (1.04, (1, 1, 1)), (1.12, (1, 1, .001)), (1.17, (1, 1, 1)), (1.6, (1, 1, 1)), (1.65, (1, 1, .001)), (4, (1, 1, .001))])
    bolt.scale = (1, 1, .001)
    random.seed(4)
    for k in range(40):
        d = node(f'drop{k}', rt)
        cyl(f'drop_body{k}', .01, .2, (0, 0, 0), mat('RainDrop', 0x5a8ab8, 0, .1, alpha=.8), d, 4)
        x, y, ph = random.uniform(-1.3, 1.3), random.uniform(-.4, .4), random.random()
        loop_path(d, 'strike', .8, lambda u, x=x, y=y, ph=ph: (x - .15 * ((u + ph) % 1), y, 2.7 - 2.7 * ((u + ph) % 1)), 8)
    rest(1.3)

# ------------------------------------------------------------ falling leaves: maple & ginkgo leaves flutter down, loop
def falling_leaves(rt):
    random.seed(21); cols = [0xe0581a, 0xf0a020, 0xc8301a, 0xf2c83a]
    def leaf_shape(kind):
        if kind == 0:  # maple-ish star
            pts = []
            for k in range(10):
                a = math.pi / 2 + k * 2 * math.pi / 10; r = .14 if k % 2 == 0 else .06
                pts.append((math.cos(a) * r, math.sin(a) * r))
            return pts
        return [(0, -.02)] + [(math.cos(a) * .12, .02 + math.sin(a) * .1) for a in [math.pi * (.15 + .7 * i / 8) for i in range(9)]]
    for k in range(24):
        p = node(f'leaf{k}', rt)
        o = extrude_shape(f'leaf_body{k}', leaf_shape(k % 2), .005, mat(f'Leaf{k % 4}', cols[k % 4], 0, .6, double=True), p)
        x0, y0, ph = random.uniform(-1.2, 1.2), random.uniform(-.6, .6), random.random(); D = 5 + (k % 3)
        loop_path(p, 'fall', D, lambda u, x0=x0, y0=y0, ph=ph: (x0 + .25 * math.sin(((u + ph) % 1) * 4 * math.pi), y0 + .1 * math.cos(((u + ph) % 1) * 3 * math.pi), 2.6 * (1 - (u + ph) % 1)), 16,
                  lambda u, ph=ph: min(1, ((u + ph) % 1) * 20, (1 - (u + ph) % 1) * 20) + .001)
        clip(p, 'fall', 'rotation_euler', [(0, (0, 0, 0)), (D, (6 * math.pi, 2 * math.pi, 4 * math.pi * (1 if k % 2 else -1)))], linear=True)
    rest(0)

# ------------------------------------------------------------ geyser: rocky mound erupts a water column with spray
def geyser(rt):
    lathe('mound', [(0, 0), (1.2, 0), (.8, .12), (.35, .2), (.2, .18), (0, .17)], (0, 0, 0), mat('GeyserRock', 0xb8a080, 0, .9), rt, 40)
    lathe('mineral_rim', [(.18, .17), (.3, .19), (.32, .2), (.2, .2)], (0, 0, 0), mat('Mineral', 0xe8d8a8, 0, .7), rt, 32)
    cyl('pool', .19, .01, (0, 0, .17), mat('PoolTeal', 0x2ab8c8, 0, .05, coat=1), rt, 32)
    col = node('column', rt, (0, 0, .18))
    lathe('water_column', [(0, 0), (.16, 0), (.12, .5), (.1, 1.4), (.2, 2.4), (0, 2.6)], (0, 0, 0), mat('GeyserWater', 0xdff4ff, 0, .1, alpha=.7, emit=0xffffff, emit_s=.3), col, 24)
    D = 4.0
    clip(col, 'erupt', 'scale', [(0, (1, 1, .001)), (.5, (1, 1, .001)), (.9, (1.1, 1.1, 1)), (2.6, (1, 1, 1.05)), (3.3, (.6, .6, .001)), (D, (1, 1, .001))])
    col.scale = (1, 1, .001)
    random.seed(8)
    for k in range(24):
        p = node(f'spray{k}', rt)
        sphere(f'spray_drop{k}', .06, (0, 0, 0), mat('SprayWhite', 0xffffff, 0, .4, alpha=.6, emit=0xffffff, emit_s=.4), p, 8, 6)
        a = random.uniform(0, 6.28); sp = random.uniform(.3, .9); ph = random.uniform(.9, 2.2)
        kl = [(0, (0, 0, .2))]; ks = [(0, (.001,) * 3), (ph, (.001,) * 3)]
        for j in range(7):
            t = j / 6; T = ph + t * 1.3
            kl.append((T, (math.cos(a) * sp * t, math.sin(a) * sp * t, 2.4 + 1.2 * t - 3.4 * t * t)))
            ks.append((T, ((1 - t * .5) * 1.4,) * 3))
        ks.append((min(D, ph + 1.31), (.001,) * 3)); ks.append((D, (.001,) * 3))
        kl = [(0, kl[1][1])] + kl[1:] + [(D, kl[1][1])]
        clip(p, 'erupt', 'location', kl); clip(p, 'erupt', 'scale', ks); p.scale = (.001,) * 3
    rest(1.8)

# ------------------------------------------------------------ ocean wave: curling crest rolls forward and crashes into foam
def ocean_wave(rt):
    bm = bmesh.new(); NX, NP = 30, 24
    prof = []
    for i in range(NP + 1):
        t = i / NP
        if t < .55: prof.append((-1.2 + t / .55 * 1.5, 1.4 * (t / .55) ** 1.8))
        else:
            a = (t - .55) / .45 * math.pi * 1.15
            prof.append((.3 + .5 * math.sin(a), 1.4 - .5 + .5 * math.cos(a)))
    rows = [[bm.verts.new((-2 + 4 * j / NX, x, z)) for (x, z) in prof] for j in range(NX + 1)]
    for j in range(NX):
        for i in range(NP): bm.faces.new((rows[j][i], rows[j + 1][i], rows[j + 1][i + 1], rows[j][i + 1]))
    wv = node('wave', rt, (0, 0, 0))
    o = from_bm('wave_body', bm, mat('WaveBlue', 0x1478b0, 0, .2, coat=.4, double=True), wv); shade(o, True, 60)
    for k in range(18):
        sphere(f'crest_foam{k}', .09, (-1.9 + k * .22, .78, .5 + .12 * math.sin(k)), mat('Foam', 0xffffff, 0, .6), wv, 10, 6)
    box('sea', (5, 3, .02), (0, -.5, 0), mat('SeaDeep', 0x0a3f66, 0, .25, coat=.3), rt)
    D = 3.0
    clip(wv, 'crash', 'location', [(0, (0, 1.2, 0)), (2.2, (0, -.6, 0)), (2.6, (0, -.9, -.4)), (D, (0, 1.2, 0))])
    clip(wv, 'crash', 'scale', [(0, (1, 1, .4)), (1.5, (1, 1, 1.1)), (2.2, (1, 1, 1)), (2.6, (1, 1, .001)), (2.61, (1, 1, .001)), (D, (1, 1, .4))])
    random.seed(12)
    for k in range(20):
        p = node(f'splash{k}', rt)
        sphere(f'splash_ball{k}', .1, (0, 0, 0), mat('Foam', 0xffffff, 0, .6), p, 8, 6)
        x = random.uniform(-1.8, 1.8); dy = random.uniform(-.8, -.2)
        clip(p, 'crash', 'location', [(0, (x, -.6, .05)), (2.3, (x, -.6, .05)), (2.6, (x, -.6 + dy * .5, .6)), (2.95, (x, -.6 + dy, .05)), (D, (x, -.6, .05))])
        clip(p, 'crash', 'scale', [(0, (.001,) * 3), (2.3, (.001,) * 3), (2.4, (1.4,) * 3), (2.95, (.6,) * 3), (D, (.001,) * 3)])
        p.scale = (.001,) * 3; p.location = (x, -.6, .05)
    rest(1.9)

# ------------------------------------------------------------ whirlpool: spiral water arms rotate, floating boat spirals in
def whirlpool(rt):
    lathe('vortex', [(0, -.6), (.15, -.5), (.5, -.15), (1.0, -.04), (1.8, 0)], (0, 0, 0), mat('VortexWater', 0x0e4a70, 0, .35, coat=.3), rt, 48, close_top=False)
    sp = node('spiral', rt)
    for a in range(4):
        pts = []
        for i in range(30):
            t = i / 29; r = .15 + 1.6 * t; ang = a * math.pi / 2 + t * 4
            z = -.5 * (1 - t) ** 2.5 + .012
            pts.append((math.cos(ang) * r, math.sin(ang) * r, z))
        tube(f'foam_arm{a}', pts, .025, mat('Foam', 0xffffff, 0, .6), sp, 6)
    clip(sp, 'swirl', 'rotation_euler', [(0, (0, 0, 0)), (3, (0, 0, -2 * math.pi))], linear=True)
    bt = node('paper_boat', rt)
    extrude_shape('boat_hull', [(-.12, 0), (.12, 0), (.08, -.04), (-.08, -.04)], .06, mat('Paper', 0xf8f4ea, 0, .7), bt).rotation_euler = (math.pi / 2, 0, 0)
    extrude_shape('boat_sail', [(-.05, 0), (.05, 0), (0, .1)], .004, mat('Paper', 0xf8f4ea, 0, .7), bt).rotation_euler = (math.pi / 2, 0, 0)
    loop_path(bt, 'swirl', 6, lambda u: (math.cos(-u * 8) * (1.4 - 1.2 * u), math.sin(-u * 8) * (1.4 - 1.2 * u), .04 - .45 * u ** 3), 24, lambda u: min(1, (1 - u) * 12) + .001)
    clip(bt, 'swirl', 'rotation_euler', [(0, (0, 0, 0)), (6, (0, 0, -8))], linear=True)
    rest(0)

# ------------------------------------------------------------ blizzard: wind-driven snow streaks race sideways
def blizzard(rt):
    random.seed(31)
    for k in range(60):
        p = node(f'flake{k}', rt)
        sphere(f'flake_body{k}', .035, (0, 0, 0), mat('SnowFlake', 0xffffff, 0, .5, emit=0xffffff, emit_s=.5), p, 6, 4, (4, 1, 1))
        y, z, ph = random.uniform(-1, 1), random.uniform(0, 2.5), random.random(); D = .9 + random.random() * .5
        loop_path(p, 'blow', D, lambda u, y=y, z=z, ph=ph: (-2.5 + 5 * ((u + ph) % 1), y, z - .6 * ((u + ph) % 1) + .05 * math.sin(u * 20)), 6)
    for k in range(8):
        p = node(f'gust{k}', rt)
        o = tube(f'gust_line{k}', [(i * .2, 0, .05 * math.sin(i)) for i in range(8)], .006, mat('Gust', 0xdfefff, 0, .5, alpha=.4, emit=0xffffff, emit_s=.3), p, 4)
        y, z, ph = random.uniform(-1, 1), random.uniform(.2, 2.3), random.random()
        loop_path(p, 'blow', 1.3, lambda u, y=y, z=z, ph=ph: (-3 + 5 * ((u + ph) % 1), y, z), 6)
    for k in range(7): sphere(f'snow_drift{k}', .5 + (k % 3) * .15, (-1.8 + k * .6, .3 * math.sin(k * 2), 0), mat('Drift', 0xeef3f8, 0, .7), rt, 20, 10, (1.4, 1, .28))
    rest(.3)

# ------------------------------------------------------------ sun rays: radiant god-ray fan rotates slowly, pulses
def sun_rays(rt):
    s = node('sun', rt, (0, 0, 2))
    sphere('sun_core', .35, (0, 0, 0), M_glow('SunCore', 0xffe27a, 8), s, 32, 16)
    sphere('sun_halo', .55, (0, 0, 0), mat('SunHalo', 0xffd04a, 0, .5, emit=0xffc040, emit_s=2, alpha=.3), s, 24, 12)
    rays = node('rays', s)
    for k in range(16):
        L = 1.3 if k % 2 == 0 else .9
        bm = bmesh.new()
        a = bm.verts.new((-.06, 0, .45)); b = bm.verts.new((.06, 0, .45)); c = bm.verts.new((.18, 0, .45 + L)); d = bm.verts.new((-.18, 0, .45 + L))
        bm.faces.new((a, b, c, d))
        r = from_bm(f'ray{k}', bm, mat('Ray', 0xffe9a0, 0, .5, emit=0xffd060, emit_s=3, alpha=.35, double=True), rays)
        r.rotation_euler = (0, k * 2 * math.pi / 16, 0)
    clip(rays, 'shine', 'rotation_euler', [(0, (0, 0, 0)), (12, (0, 2 * math.pi, 0))], linear=True)
    clip(s, 'shine', 'scale', cyck(3, [(1, 1, 1), (1.06, 1.06, 1.06)]))
    rest(0)

# ------------------------------------------------------------ soap bubbles: iridescent bubbles drift up and pop
def soap_bubbles(rt):
    random.seed(17)
    wand = node('wand', rt, (0, 0, .6))
    stick('wand_stick', (0, 0, -.6), (0, 0, 0), .01, mat('WandPink', MAG, 0, .4), wand, 8)
    torus('wand_loop', .06, .008, (0, 0, .07), mat('WandPink', MAG, 0, .4), wand, 20, 6, rot=(math.pi / 2, 0, 0))
    for k in range(16):
        p = node(f'bubble{k}', rt)
        r = random.uniform(.04, .12)
        sphere(f'bubble_body{k}', r, (0, 0, 0), mat('Iridescent', 0xd0f0ff, .1, .02, transm=1, alpha=.25, coat=1, ior=1.1), p, 20, 12)
        sphere(f'bubble_glint{k}', r * .18, (-r * .45, -r * .6, r * .45), M_glow('Glint', 0xffffff, 4), p, 6, 4)
        dx, ph, D = random.uniform(-1, 1), random.random(), 4 + random.random() * 2
        loop_path(p, 'rise', D, lambda u, dx=dx, ph=ph: (dx * ((u + ph) % 1) + .1 * math.sin(((u + ph) % 1) * 9), .15 * math.cos(((u + ph) % 1) * 7), .7 + 1.8 * ((u + ph) % 1)), 16,
                  lambda u, ph=ph: (min(1, ((u + ph) % 1) * 8) if (u + ph) % 1 < .93 else 1.4 * (1 - ((u + ph) % 1)) / .07 * 0) + .001)
    rest(0)

# ------------------------------------------------------------ dandelion: puff head, seeds detach and float away ('blow')
def dandelion(rt):
    stick('stem', (0, 0, 0), (0, 0, .5), .006, mat('Stem', 0x5a9a3a, 0, .6), rt, 8)
    for k in range(3):
        a = k * 2.1
        lv = extrude_shape(f'base_leaf{k}', [(0, 0), (.04, .1), (.02, .2), (.0, .24), (-.02, .18), (-.03, .1)], .002, mat('LeafGreen', 0x4a8a2a, 0, .6, double=True), rt)
        lv.rotation_euler = (1.2, 0, a)
    sphere('receptacle', .015, (0, 0, .5), mat('Receptacle', 0x8a7a4a, 0, .8), rt, 10, 6)
    random.seed(41)
    for k in range(60):
        th = math.acos(1 - 2 * (k + .5) / 60); ph_ = k * 2.39996
        dvec = Vector((math.sin(th) * math.cos(ph_), math.sin(th) * math.sin(ph_), math.cos(th)))
        sd = node(f'seed{k}', rt, tuple(Vector((0, 0, .5)) + dvec * .015))
        sd.rotation_euler = Vector((0, 0, 1)).rotation_difference(dvec).to_euler()
        stick(f'seed_stalk{k}', (0, 0, 0), (0, 0, .06), .0008, mat('Pappus', 0xf6f6f2, 0, .6), sd, 3)
        for j in range(6):
            a = j * math.pi / 3
            stick(f'seed_hair{k}{j}', (0, 0, .06), (math.cos(a) * .022, math.sin(a) * .022, .072), .0005, mat('Pappus', 0xf6f6f2, 0, .6), sd, 3)
        if k % 2 == 0:
            st = .4 + random.random() * 1.4; base = tuple(sd.location)
            far = (base[0] + 1.2 + random.random() * .8, base[1] + random.uniform(-.4, .4), base[2] + .4 + random.random() * .6)
            clip(sd, 'blow', 'location', [(0, base), (st, base), (st + .8, ((base[0] + far[0]) / 2, (base[1] + far[1]) / 2, far[2] - .2)), (st + 2, far), (5, far)])
            clip(sd, 'blow', 'rotation_euler', [(0, tuple(sd.rotation_euler)), (st, tuple(sd.rotation_euler)), (st + 1, (0, .6, 0)), (5, (0, .3, 0))])
    rest(0)

# ------------------------------------------------------------ puddle ripples: drops fall, concentric rings spread, loop
def puddle_ripples(rt):
    bm = bmesh.new(); vs = []
    for k in range(40):
        a = k * 2 * math.pi / 40; r = .9 + .12 * math.sin(a * 3) + .06 * math.cos(a * 5)
        vs.append(bm.verts.new((math.cos(a) * r * 1.2, math.sin(a) * r, .005)))
    bm.faces.new(vs); from_bm('puddle', bm, mat('PuddleWater', 0x2a3440, 0, .02, coat=1), rt)
    box('asphalt', (3, 2.4, .005), (0, 0, .0), mat('Asphalt', 0x3a3a3e, 0, .85), rt)
    random.seed(23)
    for k in range(6):
        x, y, t0 = random.uniform(-.7, .7), random.uniform(-.5, .5), k * .5
        d = node(f'drop{k}', rt)
        sphere(f'drop_body{k}', .015, (0, 0, 0), mat('DropClear', 0xcfe6ff, 0, .05, transm=1, alpha=.5), d, 8, 6, (1, 1, 1.6))
        clip(d, 'drip', 'location', [(0, (x, y, 1.2)), (t0, (x, y, 1.2)), (t0 + .4, (x, y, .01)), (t0 + .41, (x, y, 1.2)), (3, (x, y, 1.2))])
        for r in range(3):
            rg = node(f'ring{k}{r}', rt, (x, y, .012))
            torus(f'ring_body{k}{r}', .1, .004, (0, 0, 0), mat('RippleLight', 0xb8c8d8, 0, .1, coat=1), rg, 32, 4)
            ts = t0 + .4 + r * .12
            clip(rg, 'drip', 'scale', [(0, (.001,) * 3), (ts, (.001,) * 3), (ts + .05, (.3, .3, 1)), (ts + 1.2, (3, 3, .3)), (ts + 1.21, (.001,) * 3), (max(3, ts + 1.3), (.001,) * 3)])
            rg.scale = (.001,) * 3
    rest(1.2)
puddle_ripples.keep_origin = True

for _f in (tornado, aurora, storm_cloud, falling_leaves, geyser, ocean_wave, whirlpool, blizzard, sun_rays, soap_bubbles, dandelion): _f.keep_origin = True

ASSETS = {'ka_tornado': tornado, 'ka_aurora': aurora, 'ka_storm_cloud': storm_cloud, 'ka_falling_leaves': falling_leaves, 'ka_geyser': geyser,
          'ka_ocean_wave': ocean_wave, 'ka_whirlpool': whirlpool, 'ka_blizzard': blizzard, 'ka_sun_rays': sun_rays, 'ka_soap_bubbles': soap_bubbles,
          'ka_dandelion': dandelion, 'ka_puddle_ripples': puddle_ripples}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
