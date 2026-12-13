"""Batch 41: space & cosmos set pieces for the big-picture beats (how small we are, time, origins):
Earth with drifting clouds, orrery, black hole, spiral galaxy, floating astronaut, satellite, backyard telescope, meteor shower,
moon surface with flag, star dome, space station.  run: python3 a_space.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Matrix
from a_buildings import M_steel
from a_meta2 import M_glow, M_brass

TEAL, MAG = 0x15aba4, 0xdb078f
def node(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; o.rotation_euler = rot; return o
def cyck(dur, vals):
    n = len(vals); return [(dur * i / n, vals[i]) for i in range(n)] + [(dur, vals[0])]
def spin(ob, name, dur, axis=2, sign=1, base=(0, 0, 0)):
    a = list(base); b = list(base); b[axis] += sign * 2 * math.pi
    clip(ob, name, 'rotation_euler', [(0, tuple(a)), (dur, tuple(b))], linear=True)

def blobs_on_sphere(name, R, n, m, parent, seed, rmin, rmax, lift=.004, flat=.18):
    """flattened spheres hugging a sphere surface (continents, cloud puffs, craters)"""
    rnd = random.Random(seed); out = []
    for k in range(n):
        u = rnd.uniform(-1, 1); a = rnd.uniform(0, 2 * math.pi); s = math.sqrt(1 - u * u)
        d = Vector((s * math.cos(a), s * math.sin(a), u)); r = rnd.uniform(rmin, rmax)
        o = sphere(f'{name}{k}', r, tuple(d * (R + lift)), m, parent, 16, 8, (1, 1, flat))
        o.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler(); out.append(o)
    return out

# ------------------------------------------------------------ Earth: ocean, continent blobs, ice caps, cloud shell ('spin')
def earth(rt):
    R = 1.0
    g = node('earth', rt, (0, 0, R + .05), (0, .41, 0))
    body = node('globe', g)
    sphere('ocean', R, (0, 0, 0), mat('Ocean', 0x1f5f9e, 0, .25, coat=.3), body, 64, 32)
    land = mat('Land', 0x4f8a3c, 0, .8); desert = mat('Desert', 0xc9a66b, 0, .85)
    rnd = random.Random(3)
    for c in range(7):  # continents as clusters
        u = rnd.uniform(-.7, .7); a = rnd.uniform(0, 2 * math.pi); s = math.sqrt(1 - u * u)
        cen = Vector((s * math.cos(a), s * math.sin(a), u))
        for k in range(14):
            d = (cen + Vector((rnd.gauss(0, .2), rnd.gauss(0, .2), rnd.gauss(0, .14)))).normalized()
            o = sphere(f'land{c}_{k}', rnd.uniform(.1, .22), tuple(d * (R + .002)), desert if (k % 5 == 0 and abs(d.z) < .45) else land, body, 14, 7, (1, 1, .06))
            o.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler()
    for sz in (1, -1): sphere(f'icecap{sz}', .32, (0, 0, sz * (R - .03)), mat('Ice', 0xf2f6fa, 0, .5), body, 24, 12, (1, 1, .25))
    spin(body, 'spin', 12)
    clouds = node('clouds', g)
    cm = mat('Cloud', 0xffffff, 0, .9, alpha=.85)
    blobs_on_sphere('cloud', R, 46, cm, clouds, 11, .06, .16, lift=.035, flat=.12)
    spin(clouds, 'spin', 18)
    sphere('atmosphere', R * 1.06, (0, 0, 0), mat('Atmos', 0x7fc4ff, 0, 1, emit=0x7fc4ff, emit_s=.4, alpha=.12), g, 48, 24)

# ------------------------------------------------------------ orrery: brass solar system ('orbit')
def orrery(rt):
    brass = M_brass(); wood = mat('OrreryWood', 0x4a2c1a, 0, .45)
    lathe('base', [(0, 0), (.42, 0), (.45, .04), (.38, .08), (.12, .1), (.06, .5), (0, .5)], (0, 0, 0), wood, rt, 48)
    cyl('shaft', .012, .3, (0, 0, .5), brass, rt, 16)
    sphere('sun', .09, (0, 0, .86), M_glow('OrrerySun', 0xffb300, 3), rt, 32, 16)
    P = [(.16, .012, 0x9a8f86, 1.0), (.22, .018, 0xe2b26b, 1.6), (.3, .02, 0x2f74c0, 2.2), (.37, .016, 0xc1502e, 3.0),
         (.48, .045, 0xd9a978, 4.5), (.6, .038, 0xe3cf91, 6.0), (.7, .028, 0x8fd3e0, 8.0), (.78, .027, 0x3b62c9, 10.0)]
    for i, (r, pr, col, per) in enumerate(P):
        arm = node(f'arm{i}', rt, (0, 0, .8 - i * .012), (0, 0, i * .9))
        box(f'rod{i}', (r, .006, .006), (r / 2, 0, 0), brass, arm)
        cyl(f'post{i}', .004, .06, (r, 0, 0), brass, arm, 8)
        sphere(f'planet{i}', pr, (r, 0, .06 + pr), mat(f'Planet{i}', col, 0, .5), arm, 24, 12)
        if i == 5: torus('saturn_ring', pr * 1.9, pr * .25, (r, 0, .06 + pr), mat('Ring', 0xd8c49a, 0, .5), arm, 32, 4, rot=(.4, 0, 0)).scale = (1, 1, .15)
        if i == 2:
            mn = node('moon_arm', arm, (r, 0, .06 + pr))
            sphere('moon', .007, (.04, 0, 0), mat('MoonGrey', 0xcfcfcf, 0, .8), mn, 12, 6)
            spin(mn, 'orbit', 1.0)
        spin(arm, 'orbit', per * 2, base=(0, 0, i * .9))
        torus(f'track{i}', r, .002, (0, 0, .8 - i * .012), brass, rt, 64, 4)

# ------------------------------------------------------------ black hole: shadow, glowing accretion disk, photon ring ('swirl')
def black_hole(rt):
    g = node('bh', rt, (0, 0, 2.2), (.25, 0, 0))
    sphere('event_horizon', .55, (0, 0, 0), mat('Void', 0x000000, 0, 1), g, 48, 24)
    torus('photon_ring', .62, .02, (0, 0, 0), M_glow('PhotonRing', 0xfff1d0, 8), g, 96, 8, rot=(math.pi / 2 - .25, 0, 0))
    disk = node('disk', g)
    for k, (R, w, col, s) in enumerate(((.9, .12, 0xfff3c4, 6), (1.15, .14, 0xffb347, 4), (1.45, .16, 0xff6a2a, 2.5), (1.8, .18, 0x9c2a1a, 1.2))):
        lathe(f'disk_band{k}', [(R - w, -.004), (R + w, -.004), (R + w, .004), (R - w, .004)], (0, 0, 0), M_glow(f'Disk{k}', col, s), disk, 96, smooth=False)
    rnd = random.Random(5)
    for k in range(60):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(.85, 1.9)
        box(f'streak{k}', (.18 * r, .012, .006), (math.cos(a) * r, math.sin(a) * r, .006), M_glow('Streak', 0xffe0a0, 5), disk).rotation_euler = (0, 0, a + math.pi / 2)
    spin(disk, 'swirl', 6)
    # lensed far side of the disk arcing over the top
    torus('lensed_arc', .78, .05, (0, 0, 0), M_glow('Lensed', 0xffc070, 3), g, 64, 8, rot=(0, 0, 0), arc=math.pi, a0=0).rotation_euler = (math.pi / 2, 0, 0)

# ------------------------------------------------------------ spiral galaxy: ~700 star specks on 2 arms + bulge ('spin')
def galaxy(rt):
    g = node('galaxy', rt, (0, 0, 1.2), (.5, 0, 0))
    sphere('bulge', .28, (0, 0, 0), M_glow('Bulge', 0xfff0c8, 4), g, 32, 16, (1, 1, .45))
    sphere('halo', .5, (0, 0, 0), mat('Halo', 0xffe0a8, 0, 1, emit=0xffe0a8, emit_s=.6, alpha=.15), g, 32, 16, (1, 1, .3))
    rnd = random.Random(8)
    bm = bmesh.new()
    cols = [M_glow('StarBlue', 0x9fc8ff, 6), M_glow('StarWhite', 0xffffff, 6), M_glow('StarPink', 0xff9ad0, 5)]
    groups = [bmesh.new() for _ in cols]
    for arm in range(2):
        for k in range(520):
            t = rnd.uniform(0, 1); r = .25 + t * 1.6
            a = arm * math.pi + t * 4.2 + rnd.gauss(0, .18 + .1 * t)
            p = Vector((math.cos(a) * r, math.sin(a) * r, rnd.gauss(0, .03)))
            s = rnd.uniform(.006, .016)
            ci = 2 if rnd.random() < .12 else (0 if rnd.random() < .5 else 1)
            bmesh.ops.create_icosphere(groups[ci], subdivisions=1, radius=s, matrix=Matrix.Translation(p))
    for k in range(120):
        r = abs(rnd.gauss(0, .35)); a = rnd.uniform(0, 6.28)
        bmesh.ops.create_icosphere(groups[1], subdivisions=1, radius=.01, matrix=Matrix.Translation((math.cos(a) * r, math.sin(a) * r, rnd.gauss(0, .06))))
    for i, (b, m) in enumerate(zip(groups, cols)): from_bm(f'stars{i}', b, m, g)
    dust = node('dust', g)
    for arm in range(2):
        pts = [(math.cos(arm * math.pi + t / 30 * 4.0 + .25) * (.3 + t / 30 * 1.5), math.sin(arm * math.pi + t / 30 * 4.0 + .25) * (.3 + t / 30 * 1.5), 0) for t in range(31)]
        tube(f'dust_lane{arm}', pts, .014, mat('Dust', 0x5a3a2a, 0, 1, alpha=.25), dust, 6)
    spin(g, 'spin', 30, base=(.5, 0, 0))
    rest(0)
galaxy.keep_origin = True

# ------------------------------------------------------------ floating astronaut (pivoted parts, 'float' / 'wave')
def astronaut(rt):
    suit = mat('Suit', 0xf1f1ee, 0, .6); trim = mat('SuitTrim', 0xb9bcc2, .2, .5); visor = mat('Visor', 0x1a2230, .9, .05, coat=1)
    b = node('body', rt, (0, 0, 1.0))
    box('torso', (.42, .3, .5), (0, 0, 0), suit, b, bev=.1, seg=4)
    box('pack', (.4, .2, .5), (0, .24, .02), trim, b, bev=.05, seg=3)
    box('chest_panel', (.18, .02, .12), (0, -.16, .06), mat('Panel', 0x2b3036, .3, .4), b, bev=.01)
    for k, c in enumerate((0xd02020, 0x15aba4, 0xffc000)): sphere(f'btn{k}', .014, (-.05 + k * .05, -.172, .06), M_glow(f'Btn{k}', c, 2), b, 10, 6)
    h = node('head', b, (0, 0, .25))
    sphere('helmet', .2, (0, 0, .17), suit, h, 32, 16)
    sphere('visor', .16, (0, -.07, .17), visor, h, 32, 16, (1.05, .7, .85))
    torus('neck_ring', .14, .025, (0, 0, .0), trim, h, 32, 8)
    text('flag_patch', 'KURO', .045, (.2 * 0 - .0, -.16, -.12), mat('PatchInk', TEAL, 0, .5), b)
    parts = {}
    for sx, nm in ((-1, 'L'), (1, 'R')):
        sh = node(f'arm_{nm}', b, (sx * .26, 0, .17))
        cyl(f'upper_{nm}', .07, .26, (0, 0, -.26), suit, sh, 20)
        el = node(f'elbow_{nm}', sh, (0, 0, -.26))
        cyl(f'fore_{nm}', .065, .22, (0, 0, -.22), suit, el, 20)
        torus(f'cuff_{nm}', .065, .015, (0, 0, -.2), trim, el, 20, 6)
        sphere(f'glove_{nm}', .07, (0, 0, -.27), mat('Glove', 0xdadada, 0, .6), el, 16, 10)
        hip = node(f'leg_{nm}', b, (sx * .11, 0, -.25))
        cyl(f'thigh_{nm}', .09, .3, (0, 0, -.3), suit, hip, 20)
        kn = node(f'knee_{nm}', hip, (0, 0, -.3))
        cyl(f'shin_{nm}', .085, .28, (0, 0, -.28), suit, kn, 20)
        box(f'boot_{nm}', (.16, .24, .1), (0, -.04, -.32), trim, kn, bev=.04)
        parts[nm] = (sh, el, hip, kn)
    tube('tether', [(0, .34, .1), (.2, .6, -.1), (.1, .9, .3), (.4, 1.3, .2)], .012, mat('Tether', 0xffffff, 0, .6), b, 6)
    clip(b, 'float', 'location', cyck(6, [(0, 0, 1.0), (.05, 0, 1.12), (0, 0, 1.06), (-.05, 0, .96)]))
    clip(b, 'float', 'rotation_euler', cyck(6, [(0, 0, 0), (.1, .08, .15), (0, -.06, .3), (-.08, .05, .15)]))
    for nm, sg in (('L', -1), ('R', 1)):
        sh, el, hip, kn = parts[nm]
        clip(sh, 'float', 'rotation_euler', cyck(6, [(0, sg * .5, 0), (.2, sg * .7, 0), (0, sg * .55, 0)]))
        clip(el, 'float', 'rotation_euler', cyck(6, [(.5, 0, 0), (.7, 0, 0), (.4, 0, 0)]))
        clip(hip, 'float', 'rotation_euler', cyck(6, [(sg * .15, sg * .1, 0), (-.25, sg * .15, 0), (.1, sg * .08, 0)]))
        clip(kn, 'float', 'rotation_euler', cyck(6, [(-.4, 0, 0), (-.7, 0, 0), (-.3, 0, 0)]))
    sh, el, _, _ = parts['R']
    clip(sh, 'wave', 'rotation_euler', [(0, (0, .5, 0)), (.4, (0, 2.6, 0)), (2.0, (0, 2.6, 0))])
    clip(el, 'wave', 'rotation_euler', cyck(.6, [(0, .4, 0), (0, -.4, 0)]))
    sh, el, _, _ = parts['L']
    clip(sh, 'wave', 'rotation_euler', [(0, (0, -.5, 0)), (2.0, (0, -.5, 0))])
    rest(0)

# ------------------------------------------------------------ communications satellite ('orbit': panels track, dish nods)
def satellite(rt):
    g = node('sat', rt, (0, 0, 1.2))
    box('bus', (.5, .5, .6), (0, 0, 0), mat('Foil', 0xd4a640, 1, .3), g, bev=.02)
    for z in (-.2, 0, .2): box(f'foil_seam{z}', (.51, .51, .01), (0, 0, z), mat('FoilDark', 0x9a7428, 1, .35), g)
    pm = mat('SolarCell', 0x1b2c5a, .5, .2, coat=.8); frame = M_steel()
    for sx in (-1, 1):
        w = node(f'wing{sx}', g, (sx * .25, 0, 0))
        cyl(f'yoke{sx}', .015, .3, (0, 0, 0), frame, w, 8, rot=(0, sx * math.pi / 2, 0))
        for k in range(3):
            x = sx * (.45 + k * .5)
            box(f'panel{sx}_{k}', (.46, .02, .6), (x, 0, 0), pm, w)
            for l in range(4): box(f'cellline{sx}{k}{l}', (.46, .022, .006), (x, 0, -.22 + l * .15), frame, w)
        clip(w, 'orbit', 'rotation_euler', cyck(8, [(0, 0, 0), (.6, 0, 0), (0, 0, 0), (-.6, 0, 0)]))
    d = node('dish', g, (0, -.25, .15))
    lathe('dish_bowl', [(0, -.02), (.2, .0), (.32, .09)], (0, 0, 0), mat('Dish', 0xeeeeee, .2, .4), d, 40, close_top=False).rotation_euler = (math.pi / 2, 0, 0)
    cyl('feed', .008, .25, (0, 0, 0), frame, d, 8, rot=(math.pi / 2, 0, 0))
    box('antenna', (.02, .02, .4), (.18, .1, .45), frame, g)
    clip(d, 'orbit', 'rotation_euler', cyck(8, [(0, 0, 0), (.2, 0, .2), (0, 0, 0), (-.2, 0, -.2)]))
    clip(g, 'orbit', 'rotation_euler', [(0, (0, 0, 0)), (8, (0, 0, .6))])

# ------------------------------------------------------------ backyard telescope on a tripod ('pan')
def telescope(rt):
    wood = mat('TripodWood', 0x8a5a36, 0, .5); tube_m = mat('ScopeTube', 0xf3f2ee, .2, .35); dark = mat('ScopeDark', 0x1f2125, .4, .4)
    for k in range(3):
        a = k * 2.094
        tube(f'leg{k}', [(0, 0, 1.1), (math.cos(a) * .45, math.sin(a) * .45, 0)], .022, wood, rt, 8)
    cyl('tray', .2, .01, (0, 0, .5), dark, rt, 24)
    head = node('mount', rt, (0, 0, 1.12))
    cyl('mount_head', .06, .1, (0, 0, 0), dark, head, 20)
    alt = node('alt', head, (0, 0, .12), (0, 0, 0))
    R90 = (-math.pi / 2, 0, 0)   # cyl grows along +y
    cyl('scope_tube', .07, 1.0, (0, -.6, 0), tube_m, alt, 32, rot=R90)
    cyl('dew_shield', .082, .22, (0, -.8, 0), dark, alt, 32, rot=R90)
    cyl('lens', .072, .005, (0, -.62, 0), mat('ScopeLens', 0x5f86b5, .2, .05, coat=1), alt, 32, rot=R90)
    cyl('tube_ring', .078, .05, (0, -.1, 0), dark, alt, 32, rot=R90)
    cyl('focuser', .025, .14, (0, .4, 0), dark, alt, 16, rot=R90)
    cyl('eyepiece', .02, .09, (0, .5, 0), dark, alt, 16, rot=(-math.pi / 2 - .9, 0, 0))
    cyl('finder', .02, .25, (0, -.35, .1), dark, alt, 16, rot=R90)
    alt.rotation_euler = (-.55, 0, 0)
    clip(alt, 'pan', 'rotation_euler', cyck(5, [(-.55, 0, 0), (-.75, 0, 0), (-.6, 0, 0)]))
    clip(head, 'pan', 'rotation_euler', cyck(5, [(0, 0, 0), (0, 0, .5), (0, 0, -.3)]))
    rest(0)

# ------------------------------------------------------------ meteor shower: glowing heads + tapering trails ('fall')
def meteor_shower(rt):
    rnd = random.Random(4)
    for k in range(9):
        g = node(f'meteor{k}', rt)
        sphere(f'head{k}', .05, (0, 0, 0), M_glow('MeteorHead', 0xfff6e0, 10), g, 12, 8)
        lathe(f'trail{k}', [(.045, 0), (.0, 1.4 + k * .1)], (0, 0, 0), mat('Trail', 0xffc070, 0, 1, emit=0xffc070, emit_s=3, alpha=.5), g, 12).rotation_euler = (0, math.pi / 2 - .49, 0)
        x0, z0 = rnd.uniform(-2, 3), rnd.uniform(3, 4.5); y = rnd.uniform(-.5, .5)
        dly = rnd.uniform(0, 1.6); dx, dz = -3.0, -1.6
        keys = [(0, (x0, y, z0)), (dly, (x0, y, z0)), (dly + 1.2, (x0 + dx, y, z0 + dz)), (3.0, (x0 + dx, y, z0 + dz))]
        g.location = (x0 + dx * .5, y, z0 + dz * .5)
        clip(g, 'fall', 'location', keys)
        clip(g, 'fall', 'scale', [(0, (0, 0, 0)), (dly, (0, 0, 0)), (dly + .05, (1, 1, 1)), (dly + 1.15, (1, 1, 1)), (dly + 1.2, (0, 0, 0)), (3.0, (0, 0, 0))])
    rest(1.4)
meteor_shower.keep_origin = True

# ------------------------------------------------------------ moon surface tile with craters, boot prints, flag ('wave')
def moon_surface(rt):
    reg = mat('Regolith', 0x9c9a96, 0, .95)
    bm = bmesh.new(); n = 48; S = 6.0; rnd = random.Random(2)
    craters = [(rnd.uniform(-2.5, 2.5), rnd.uniform(-2.5, 2.5), rnd.uniform(.25, .9)) for _ in range(9)]
    def hgt(x, y):
        h = .03 * math.sin(x * 1.3) * math.cos(y * 1.1)
        for (cx, cy, cr) in craters:
            d = math.hypot(x - cx, y - cy) / cr
            if d < 1: h -= cr * .22 * (1 - d * d)
            elif d < 1.35: h += cr * .08 * math.sin((d - 1) / .35 * math.pi)
        return h
    vs = [[bm.verts.new((-S / 2 + S * i / n, -S / 2 + S * j / n, hgt(-S / 2 + S * i / n, -S / 2 + S * j / n))) for i in range(n + 1)] for j in range(n + 1)]
    for j in range(n):
        for i in range(n): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    ob = from_bm('regolith', bm, reg, rt); shade(ob, True, 60)
    md = ob.modifiers.new('sol', 'SOLIDIFY'); md.thickness = .3
    for k in range(14):
        x, y = .4 + k * .17, -1.4 + (k % 2) * .16 + k * .05
        box(f'print{k}', (.1, .26, .01), (x, y, hgt(x, y) + .002), mat('PrintDark', 0x6b6965, 0, 1), rt).rotation_euler = (0, 0, .3)
    for k in range(8):
        x, y = rnd.uniform(-2.5, 2.5), rnd.uniform(-2.5, 2.5)
        sphere(f'rock{k}', rnd.uniform(.05, .15), (x, y, hgt(x, y)), mat('MoonRock', 0x7d7b77, 0, .9), rt, 10, 6, (1.3, 1, .7))
    fx, fy = .2, -.4; fz = hgt(fx, fy)
    cyl('flag_pole', .015, 1.6, (fx, fy, fz - .1), M_steel(), rt, 10)
    box('flag_bar', (.6, .012, .012), (fx + .3, fy, fz + 1.45), M_steel(), rt)
    fl = node('flag', rt, (fx, fy, fz + 1.44))
    prev = fl
    for k in range(6):
        seg = node(f'flag_seg{k}', prev, (0 if k == 0 else .1, 0, 0)); prev = seg
        box(f'flag_cloth{k}', (.1, .006, .36), (.05, 0, -.18), mat('FlagTeal' if k % 2 else 'FlagMag', TEAL if k % 2 else MAG, 0, .7), seg)
        clip(seg, 'wave', 'rotation_euler', cyck(1.6, [(0, 0, .12 * (k > 0)), (0, 0, -.12 * (k > 0))]))
    box('lander_foot', (.4, .4, .05), (-1.8, 1.4, hgt(-1.8, 1.4) + .02), mat('Foil', 0xd4a640, 1, .3), rt)
    rest(0)

# ------------------------------------------------------------ star dome: inside-out sky hemisphere with twinkling stars ('twinkle')
def star_dome(rt):
    R = 8.0
    lathe('dome', [(R * math.cos(i / 16 * math.pi / 2), R * math.sin(i / 16 * math.pi / 2)) for i in range(17)], (0, 0, 0),
          mat('NightSky', 0x050814, 0, 1, emit=0x0a1030, emit_s=.4, double=True), rt, 64, close_top=False, close_bot=False)
    cyl('horizon_floor', R, .04, (0, 0, -.04), mat('Horizon', 0x0b0d12, 0, 1), rt, 64)
    rnd = random.Random(6); groups = {}
    for k in range(260):
        u = rnd.uniform(.05, 1); a = rnd.uniform(0, 6.28); s = math.sqrt(1 - u * u)
        p = Vector((s * math.cos(a), s * math.sin(a), u)) * (R - .05)
        gi = k % 4
        if gi not in groups: groups[gi] = node(f'twinkle{gi}', rt)
        sphere(f'star{k}', rnd.uniform(.015, .05), tuple(p), M_glow('DomeStar', 0xffffff, 8), groups[gi], 6, 4)
    for gi, g in groups.items():
        ph = gi * .3
        clip(g, 'twinkle', 'scale', [(0, (1, 1, 1)), (.3 + ph, (.96, .96, .96)), (.6 + ph, (1, 1, 1)), (2.4, (1, 1, 1))])
    # milky-way band
    tube('milky_way', [(math.cos(t / 20 * math.pi) * (R - .1), .3 * R * math.sin(t / 20 * math.pi), math.sin(t / 20 * math.pi) * (R - .1) * .9) for t in range(21)],
         .6, mat('MilkyWay', 0x8ea0d0, 0, 1, emit=0x8ea0d0, emit_s=.5, alpha=.2), rt, 10)
    for k in range(5): cyl(f'tree{k}', .25, 1.2 + k * .2, (math.cos(k * 1.1 + 3) * 6, math.sin(k * 1.1 + 3) * 6, 0), mat('Silhouette', 0x020306, 0, 1), rt, 8, r2=.0)
    rest(0)
star_dome.keep_origin = True

# ------------------------------------------------------------ space station: modules, truss, solar arrays ('rotate')
def space_station(rt):
    g = node('iss', rt, (0, 0, 2.0))
    white = mat('ModuleWhite', 0xe8e8e4, .1, .5); dark = mat('Truss', 0x6a6e74, .7, .4); pm = mat('SolarCell', 0x1b2c5a, .5, .2, coat=.8)
    for k, (y, r, L) in enumerate(((-1.4, .25, 1.0), (-.4, .3, 1.0), (.6, .28, 1.2), (1.6, .22, .8))):
        cyl(f'module{k}', r, L, (0, y - L / 2, 0), white, g, 32, rot=(-math.pi / 2, 0, 0))
        for b in range(3): torus(f'module_rib{k}{b}', r + .005, .012, (0, y - L * (b + .5) / 3, 0), dark, g, 32, 6, rot=(math.pi / 2, 0, 0))
    cyl('node_x', .22, 1.0, (-.5, 0, 0), white, g, 24, rot=(0, math.pi / 2, 0))
    box('truss', (6.0, .3, .3), (0, .2, .55), dark, g)
    for k in range(13): box(f'truss_x{k}', (.02, .32, .32), (-3 + k * .5, .2, .55), mat('TrussLight', 0xa0a4aa, .7, .4), g)
    for sx in (-1, 1):
        for j in (0, 1):
            w = node(f'array{sx}{j}', g, (sx * (2.2 + j * .9), .2, .55))
            for zz in (1, -1):
                box(f'blanket{sx}{j}{zz}', (.7, .02, 1.8), (0, 0, zz * 1.05), pm, w)
                for l in range(6): box(f'cell{sx}{j}{zz}{l}', (.7, .022, .01), (0, 0, zz * (.25 + l * .3)), mat('TrussLight', 0xa0a4aa, .7, .4), w)
            clip(w, 'rotate', 'rotation_euler', [(0, (0, 0, 0)), (12, (2 * math.pi, 0, 0))], linear=True)
    for k in range(2): box(f'radiator{k}', (.9, .02, .5), (-.6 + k * 1.2, .2, -.1), mat('Radiator', 0xf6f6f6, 0, .5), g)
    clip(g, 'rotate', 'rotation_euler', [(0, (0, 0, 0)), (12, (0, 0, .4))])

ASSETS = {'ka_space_earth': earth, 'ka_orrery': orrery, 'ka_black_hole': black_hole, 'ka_galaxy': galaxy, 'ka_astronaut': astronaut,
          'ka_satellite': satellite, 'ka_telescope': telescope, 'ka_meteor_shower': meteor_shower, 'ka_moon_surface': moon_surface,
          'ka_star_dome': star_dome, 'ka_space_station': space_station}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
