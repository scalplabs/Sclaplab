"""Batch 5: buildings (exteriors).  run: python3 a_buildings.py [name ...]
Front of every building faces -Y in Blender (+Z in three.js). Ground level is z=0 (except ka_subway_entrance: street level z=0, stairs go below).
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Euler

TEAL, MAG = 0x15aba4, 0xdb078f
def T(name, col=0xffffff, rough=.85, n=.5, metal=0.0):
    return mat(name, col, metal, rough, tex=name.split('@')[0] + '_col.jpg', ntex=name.split('@')[0] + '_nrm.jpg', nstr=n)
def M_glass(): return mat('WinGlass', 0x34424e, .3, .06, coat=1)
def M_lit(): return mat('WinLit', 0xfff0d0, 0, .3, emit=0xffd49a, emit_s=2.5)
def M_clear(): return mat('ClearGlass', 0xf2f6f6, 0, .03, transm=1.0, ior=1.5)
def M_fw(): return mat('FrameWhite', 0xeeeeea, 0, .5)
def M_fd(): return mat('FrameDark', 0x2b2d30, .4, .45)
def M_conc(): return mat('Concrete', 0xffffff, 0, .9, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.6)
def M_sign(): return mat('Signboard', 0xf7f7f4, 0, .4, emit=0xffffff, emit_s=.6)
def M_oak(): return mat('Oak', 0xffffff, 0, .5, tex='wood_oak_col.jpg', rtex='wood_oak_rgh.jpg', ntex='wood_oak_nrm.jpg', nstr=.5)
def M_dark_wood(): return mat('DarkWood', 0xffffff, 0, .6, tex='wood_dark_col.jpg', ntex='wood_dark_nrm.jpg', nstr=.6)
def M_steel(): return mat('Steel', 0xb8bcc2, 1, .3)

def gable(mb, W, D, h, z0, mi, inset=0.0):
    """two triangular gable ends at x=+-W/2 (ridge along x)"""
    for s in (-1, 1):
        x = s * (W / 2 - inset)
        a = (x, -D / 2, z0); b = (x, D / 2, z0); c = (x, 0, z0 + h)
        mb.quad([a, b, c] if s > 0 else [b, a, c], mi)

def roof_gable(name, W, D, h, z0, o, t, m, parent, uv=1.0):
    """gable roof, ridge along x. W/D = wall footprint, h = ridge height above z0, o = overhang"""
    a = math.atan2(h, D / 2); L = (D / 2 + o) / math.cos(a)
    obs = []
    for s in (-1, 1):
        cy = s * (D / 2 + o) / 2 - s * 0; cz = z0 + h - (D / 2 + o) / 2 * math.tan(a)
        nrm = Vector((0, s * math.sin(a), math.cos(a)))
        c = Vector((0, cy, cz)) + nrm * t / 2
        ob = box(f'{name}{s}', (W + 2 * o, L, t), c, m, parent, rot=(-s * a, 0, 0))
        uv_box(ob, uv); obs.append(ob)
    return obs

# ------------------------------------------------------------ Korean apartment block (아파트)
def apartment(rt):
    W, D, F, fh = 28, 12, 15, 2.8
    H = F * fh
    mats = [T('stucco_white'), M_glass(), M_fw(), M_lit(), mat('AptAccent', 0x2f6f8f, 0, .6), M_conc()]
    mb = MB()
    mb.box((W, D, H + .6), (0, 0, (H + .6) / 2), 0)
    for f in range(F + 1):
        mb.box((W + .2, 1.4, .22), (0, -D / 2 - .65, f * fh), 0)
        if f < F: mb.box((W, .15, .64), (0, -D / 2 - 1.28, f * fh + .43), 0)
    for k in range(7):
        x = -W / 2 + k * W / 6
        mb.box((.35, 1.4, H), (x, -D / 2 - .65, H / 2), 0)
    window_grid(mb, '-y', W, D + 2.6, 0, F, fh, 6, 3.6, 1.3, 1, 2, 3, .3, seed=1, sill=False)
    window_grid(mb, '+y', W, D, 0, F, fh, 12, 1.2, 1.2, 1, 2, 3, .2, seed=2)
    window_grid(mb, '+x', W, D, 0, F, fh, 2, 1.0, 1.0, 1, 2, 3, .15, seed=3)
    mb.box((.1, 3.2, H * .9), (-W / 2 - .03, D / 2 - 2.0, H * .5), 4)
    # roof: parapet, stair/elevator penthouse, water tank
    for s in (-1, 1):
        mb.box((W, .25, 1.1), (0, s * (D / 2 - .12), H + 1.1), 0)
        mb.box((.25, D, 1.1), (s * (W / 2 - .12), 0, H + 1.1), 0)
    mb.box((6, 5, 3.5), (-W / 4, 1, H + 2.3), 0)
    mb.box((6, 5, .6), (-W / 4, 1, H + 4.3), 4)
    mb.cyl(1.4, 2.4, (W / 4, 1.5, H + .6), 5, 24)
    # entrance canopy
    mb.box((5, 2.5, .3), (0, -D / 2 - 2.5, 3.0), 4)
    for s in (-1, 1): mb.box((.25, .25, 3.0), (s * 2.3, -D / 2 - 3.5, 1.5), 2)
    mb.done('building', mats, rt, uv=2.0)
    num = text('number', '101', 4.5, (-W / 2 - .06, -1.5, H - 6), mats[4], rt, depth=.08, rot=(math.pi / 2, 0, -math.pi / 2))
    to_mesh(num)

# ------------------------------------------------------------ villa / 다세대 (pilotis parking + 4 floors)
def villa(rt):
    W, D, pil, F, fh = 13, 11, 2.6, 4, 2.8
    H = pil + F * fh
    mats = [T('brick_red', n=.8), M_glass(), M_fw(), M_lit(), M_conc(), mat('TankGreen', 0x3f7d5a, 0, .5), M_fd()]
    mb = MB()
    mb.box((W, D, .3), (0, 0, pil - .15), 4)
    for x in (-W / 2 + .3, 0, W / 2 - .3):
        for y in (-D / 2 + .3, D / 2 - .3):
            mb.box((.5, .5, pil - .3), (x, y, (pil - .3) / 2), 4)
    mb.box((W, D, F * fh), (0, 0, pil + F * fh / 2), 0)
    window_grid(mb, '-y', W, D, pil, F, fh, 4, 1.7, 1.3, 1, 2, 3, .35, seed=4)
    window_grid(mb, '-x', W, D, pil, F, fh, 3, 1.2, 1.1, 1, 2, 3, .25, seed=5)
    window_grid(mb, '+y', W, D, pil, F, fh, 4, 1.2, 1.1, 1, 2, 3, .25, seed=6)
    for f in range(F):
        for c in range(4):
            x = -W / 2 + (c + .5) * W / 4; z = pil + f * fh + .55
            mb.box((2.0, .5, .08), (x, -D / 2 - .25, z - .1), 4)
            mb.box((2.0, .03, .03), (x, -D / 2 - .5, z + .9), 6)
            for k in range(9): mb.box((.02, .02, .9), (x - .96 + k * .24, -D / 2 - .5, z + .45), 6)
    # stair core
    mb.box((3, 4, H + 1.5), (W / 2 + 1.5, 1, (H + 1.5) / 2), 0)
    for f in range(F): mb.box((.6, .05, 1.6), (W / 2 + 1.5, -1.03, pil + f * fh + 1.2), 1)
    for s in (-1, 1):
        mb.box((W, .2, 1.0), (0, s * (D / 2 - .1), H + .5), 0)
        mb.box((.2, D, 1.0), (s * (W / 2 - .1), 0, H + .5), 0)
    mb.box((2.2, 1.5, 1.5), (-W / 4, 1.5, H + .75), 5)
    mb.done('building', mats, rt, uv=1.0)

# ------------------------------------------------------------ convenience store (sliding doors open)
def convenience_store(rt):
    W, D, H = 8, 10, 3.8
    P = mat('PanelWhite', 0xf1f1ef, .1, .4)
    mats = [P, M_clear(), M_fd(), mat('Teal', TEAL, 0, .4), mat('Magenta', MAG, 0, .4), M_sign(), T('tile_white', rough=.3, n=.2),
            mat('CeilingLight', 0xffffff, 0, .3, emit=0xffffff, emit_s=4), mat('Shelf', 0xd9dade, .2, .4)]
    mb = MB()
    mb.box((W - .4, .2, H - .2), (0, D / 2 - .1, (H - .2) / 2), 0)
    for s in (-1, 1): mb.box((.2, D, H - .2), (s * (W / 2 - .1), 0, (H - .2) / 2), 0)
    mb.box((W + .04, D + .04, .22), (0, 0, H - .09), 0)
    mb.box((W, D, .1), (0, 0, .05), 6)
    mb.box((W + .3, .35, 1.0), (0, -D / 2 - .1, H + .2), 0)
    mb.box((W + .32, .02, .12), (0, -D / 2 - .28, H - .15), 3); mb.box((W + .32, .02, .12), (0, -D / 2 - .28, H - .03), 4)
    mb.box((W - 1.0, .02, .55), (0, -D / 2 - .29, H + .35), 5)
    # storefront glass (left/right of the door) + mullions
    for s in (-1, 1):
        mb.box((2.9, .03, H - .6), (s * 2.55, -D / 2, (H - .6) / 2 + .1), 1)
        for x in (1.1, 2.55, 4.0): mb.box((.08, .12, H - .4), (s * x, -D / 2, (H - .4) / 2), 2)
    mb.box((W, .12, .1), (0, -D / 2, .05), 2); mb.box((W, .12, .3), (0, -D / 2, H - .25), 2)
    mb.box((2.2, .12, .4), (0, -D / 2, 2.55), 2)
    # ceiling lights, shelves with goods, counter
    for x in (-2, 0, 2):
        mb.box((.3, D - 2, .04), (x, 0, H - .22), 7)
    rnd = random.Random(7)
    cols = [0xd8423b, 0xf2c14e, 0x3b82c4, 0x4caf50, 0xffffff, 0xe67e22, 0x8e44ad, 0x16a085]
    pm = [mat(f'Goods{i}', c, 0, .45) for i, c in enumerate(cols)]
    base = len(mats); mats += pm
    for x in (-2.6, 0, 2.6):
        mb.box((.5, 5.5, 1.7), (x, 1.0, .85), 8)
        for lv in range(4):
            z = .2 + lv * .4
            mb.box((1.0, 5.5, .03), (x, 1.0, z), 8)
            for side in (-1, 1):
                y = -1.6
                while y < 3.6:
                    w = rnd.uniform(.12, .3); h = rnd.uniform(.12, .3)
                    mb.box((.18, w * .9, h), (x + side * .38, y + w / 2, z + .015 + h / 2), base + rnd.randrange(len(cols)))
                    y += w
    mb.box((2.8, .7, 1.0), (-2.4, -3.4, .5), 0); mb.box((2.9, .8, .05), (-2.4, -3.4, 1.02), 2)
    mb.box((.4, .35, .3), (-3.2, -3.4, 1.2), 2)
    mb.done('store', mats, rt, uv=1.0)
    for nm, s in (('door_l', -1), ('door_r', 1)):
        g = bpy.data.objects.new(nm, None); link(g, rt); g.location = (s * .55, -D / 2 - .05, 0)
        d = MB(); d.box((1.1, .04, 2.4), (0, 0, 1.25), 1)
        for x in (-.53, .53): d.box((.05, .06, 2.45), (x, 0, 1.25), 2)
        for z in (.05, 2.45): d.box((1.1, .06, .08), (0, 0, z), 2)
        d.box((.03, .08, .5), (-s * .45, -.04, 1.1), 2)
        d.done(nm + '_panel', [M_clear(), M_steel(), M_fd()], g, uv=0)
        clip(g, 'open', 'location', [(0, (s * .55, -D / 2 - .05, 0)), (.3, (s * .55, -D / 2 - .05, 0)), (1.2, (s * 1.5, -D / 2 - .05, 0))])
    # outdoor plastic table, 2 chairs, parasol
    PL = mat('PlasticWhite', 0xf4f4f2, 0, .35)
    t = MB(); t.cyl(.45, .03, (0, 0, .72), 0, 32); t.cyl(.03, .72, (0, 0, 0), 0, 12)
    t.cyl(.28, .03, (0, 0, 0), 0, 24); t.cyl(.02, 2.3, (0, 0, 0), 1, 10)
    t.cyl(1.2, .35, (0, 0, 2.05), 2, 8, r2=.02)
    for a in range(2):
        ang = a * math.pi; cx, cy = math.cos(ang) * .75, math.sin(ang) * .75
        t.box((.42, .42, .04), (cx, cy, .45), 3)
        for dx in (-.18, .18):
            for dy in (-.18, .18): t.box((.035, .035, .45), (cx + dx, cy + dy, .225), 3)
        t.box((.05 if a == 0 else .05, .42, .4), (cx + (.2 if a == 0 else -.2), cy, .67), 3)
    ps = t.done('patio_set', [PL, M_steel(), mat('ParasolTeal', TEAL, 0, .6), mat('ChairRed', 0xc8312b, 0, .4)], rt, uv=0)
    ps.location = (-2.5, -D / 2 - 2.2, 0)

# ------------------------------------------------------------ cafe (door opens)
def cafe(rt):
    W, D, H = 6.5, 8, 4.5
    mats = [T('brick_white', n=.6), M_clear(), M_dark_wood(), mat('AwningA', 0x2f5d50, 0, .8), mat('AwningB', 0xf0ebe0, 0, .8), M_sign(),
            T('tile_checker', rough=.3, n=.2), mat('PendantLight', 0xffe8c0, 0, .3, emit=0xffcf8a, emit_s=6), M_oak()]
    mb = MB()
    mb.box((W - .5, .25, H - .25), (0, D / 2 - .125, (H - .25) / 2), 0)
    for s in (-1, 1): mb.box((.25, D, H - .25), (s * (W / 2 - .125), 0, (H - .25) / 2), 0)
    mb.box((W + .06, D + .06, .27), (0, 0, H - .115), 0); mb.box((W - .5, D - .5, .08), (0, 0, .04), 6)
    mb.box((W - .5, .25, .74), (0, -D / 2 + .125, H - .62), 0)
    mb.box((W - .5, .25, .6), (0, -D / 2 + .125, .3), 0)
    # window (left) wood frame
    mb.box((3.9, .03, 2.9), (-1.05, -D / 2 + .1, .6 + 1.45), 1)
    for x in (-3.05, -1.05, .95): mb.box((.1, .18, 2.9), (x, -D / 2 + .1, 2.05), 2)
    for z in (.62, 3.48, 2.6): mb.box((4.1, .18, .08), (-1.05, -D / 2 + .1, z), 2)
    mb.box((.1, .25, 3.5), (2.15, -D / 2 + .125, 1.75), 0)
    mb.box((1.0, .25, 3.5), (2.75, -D / 2 + .125, 1.75), 0)
    mb.box((1.2, .2, .1), (1.6, -D / 2 + .1, 3.0), 2)
    # awning stripes (sloped)
    n = 13
    for i in range(n):
        x = -W / 2 - .1 + (i + .5) * (W + .2) / n
        mb.box(((W + .2) / n, 1.3, .03), (x, -D / 2 - .55, 3.7), 3 + i % 2, rx=-.45)
        mb.box(((W + .2) / n, .02, .25), (x, -D / 2 - 1.15, 3.3), 3 + i % 2)
    # blade sign
    mb.box((.04, .04, .9), (W / 2 + .05, -D / 2 - .2, 3.9), 2); mb.box((.8, .04, .04), (W / 2 + .4, -D / 2 - .2, 3.9), 2)
    mb.box((.05, .7, .7), (W / 2 + .45, -D / 2 - .2, 3.45), 5)
    # interior: counter, pendants
    mb.box((3.5, .7, 1.05), (.5, 2.4, .52), 8); mb.box((3.6, .8, .05), (.5, 2.4, 1.07), 2)
    for x in (-1.0, .5, 2.0):
        mb.cyl(.008, 1.3, (x, 2.4, H - 1.55), 2, 6); mb.cyl(.18, .22, (x, 2.4, H - 1.75), 7, 24, r2=.05)
    mb.done('cafe', mats, rt, uv=1.0)
    g = bpy.data.objects.new('door', None); link(g, rt); g.location = (1.6 + .5, -D / 2 + .1, 0)
    d = MB(); d.box((1.0, .05, 2.9), (-.5, 0, 1.5), 0)
    d.box((.8, .055, 2.0), (-.5, 0, 1.75), 1); d.cyl(.015, .3, (-.9, -.05, 1.0), 2, 8)
    d.done('door_leaf', [M_dark_wood(), M_clear(), M_steel()], g, uv=1.0)
    clip(g, 'open', 'rotation_euler', [(0, (0, 0, 0)), (1, (0, 0, -1.4))])
    # bistro set + plant
    BL = mat('BistroBlack', 0x1d1e20, .6, .4)
    t = MB(); t.cyl(.32, .025, (0, 0, .72), 0, 32); t.cyl(.025, .72, (0, 0, 0), 0, 10); t.cyl(.22, .02, (0, 0, 0), 0, 24)
    for s in (-1, 1):
        cx = s * .62
        t.cyl(.2, .03, (cx, 0, .45), 1, 24)
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4
            t.box((.02, .02, .46), (cx + math.cos(a) * .14, math.sin(a) * .14, .22), 0)
        t.box((.02, .36, .32), (cx + s * .19, 0, .66), 0, ry=-s * .12)
    t.cyl(.22, .45, (1.3, -.5, 0), 2, 20, r2=.28); t.cyl(.26, .03, (1.3, -.5, .42), 3, 20)
    bs = t.done('bistro_set', [BL, M_oak(), mat('Terracotta', 0xb5653f, 0, .8), mat('Soil', 0x3a2a1e, 0, 1)], rt, uv=.5)
    bs.location = (-1.4, -D / 2 - 1.6, 0)
    for k in range(6):
        crumple(f'plant{k}', random.Random(k).uniform(.18, .26), (-1.4 + 1.3 + math.cos(k) * .12, -D / 2 - 2.1 + math.sin(k * 2) * .12, .62 + k * .07), mat('Leaves', 0x4f8a3a, 0, .75), rt, k, 2, .25)

# ------------------------------------------------------------ office tower (glass curtain wall)
def office_tower(rt):
    W, D, F, fh = 22, 22, 28, 3.8
    H = F * fh
    mats = [mat('TowerGlass', 0x3d5466, .5, .05, coat=1), M_lit(), mat('Spandrel', 0x22272c, .6, .35), M_steel(), M_clear(), mat('LobbyLight', 0xfff4e0, 0, .4, emit=0xfff0d8, emit_s=2), M_conc()]
    mb = MB()
    rnd = random.Random(8)
    mb.box((W - .6, D - .6, H), (0, 0, H / 2), 2)
    for f in range(2, F):
        z = f * fh
        for face in range(4):
            lit = rnd.random() < .3
            if face < 2:
                y = (-1 if face == 0 else 1) * D / 2
                mb.box((W, .05, fh - .5), (0, y, z + (fh - .5) / 2 + .5), 1 if lit else 0)
                mb.box((W + .1, .25, .5), (0, y, z + .25), 2)
            else:
                x = (-1 if face == 2 else 1) * W / 2
                mb.box((.05, D, fh - .5), (x, 0, z + (fh - .5) / 2 + .5), 1 if lit else 0)
                mb.box((.25, D + .1, .5), (x, 0, z + .25), 2)
    for k in range(12):
        u = -W / 2 + k * W / 11
        for s in (-1, 1):
            mb.box((.12, .3, H - 2 * fh), (u, s * D / 2, (H + 2 * fh) / 2), 3)
            mb.box((.3, .12, H - 2 * fh), (s * W / 2, u, (H + 2 * fh) / 2), 3)
    # lobby (double height, recessed) + canopy
    mb.box((W - 2, D - 2, 2 * fh), (0, 0, fh), 5)
    mb.box((W - 1.9, .04, 2 * fh - .2), (0, -D / 2 + 1, fh), 4)
    for k in range(9): mb.box((.4, .4, 2 * fh), (-W / 2 + .2 + k * (W - .4) / 8, -D / 2 + .2, fh), 6)
    mb.box((8, 3, .3), (0, -D / 2 - 1, 4.5), 3)
    # crown
    mb.box((W - 4, D - 4, 4), (0, 0, H + 2), 2); mb.box((W, D, .8), (0, 0, H + .4), 3)
    mb.cyl(.25, 14, (3, 2, H + 4), 3, 8, r2=.05)
    mb.done('tower', mats, rt, uv=3.0)

# ------------------------------------------------------------ modern two-storey house (door, garage door)
def house_modern(rt):
    mats = [T('stucco_white'), M_glass(), M_fd(), M_oak(), M_lit(), M_conc(), mat('GlassRail', 0xdde8ea, 0, .05, transm=.8)]
    mb = MB()
    mb.box((12, 8, 3.2), (0, 0, 1.6), 0)
    mb.box((12.6, 8.6, .25), (0, 0, 3.32), 5)
    mb.box((8, 8.5, 3.0), (-2, .5, 3.45 + 1.5), 3)
    mb.box((8.8, 9.3, .25), (-2, .5, 6.07), 5)
    # big sliding windows
    mb.box((4.5, .05, 2.4), (-3.2, -4.0, 1.3), 1); mb.box((4.6, .12, .08), (-3.2, -4.0, 2.54), 2)
    for x in (-5.45, -3.2, -.95): mb.box((.07, .12, 2.4), (x, -4.0, 1.3), 2)
    mb.box((5.5, .05, 2.2), (-2, -3.77, 4.6), 4); mb.box((5.6, .12, .08), (-2, -3.77, 5.75), 2)
    for x in (-4.75, -2, .75): mb.box((.07, .12, 2.2), (x, -3.77, 4.6), 2)
    mb.box((1.2, .05, 2.0), (-6.02, 2, 4.6), 1)
    # balcony (on ground roof) glass rail
    mb.box((3.9, .03, 1.0), (4.0, -4.2, 3.95), 6)
    mb.box((.03, 4.0, 1.0), (5.95, -2.2, 3.95), 6)
    # garage opening frame + side window
    mb.box((3.2, .1, .15), (3.9, -4.03, 2.65), 2)
    mb.box((1.4, .05, 1.0), (1.2, -4.0, 1.9), 1)
    mb.box((1.3, 2.5, .15), (1.2, -5.1, .07), 5); mb.box((3.4, 3, .1), (3.9, -5.4, .05), 5)
    mb.done('house', mats, rt, uv=1.2)
    g = bpy.data.objects.new('door', None); link(g, rt); g.location = (.6 + .5, -4.03, 0)
    d = MB(); d.box((1.0, .06, 2.4), (-.5, 0, 1.2), 0); d.box((.04, .05, .8), (-.85, -.05, 1.1), 1)
    d.done('door_leaf', [M_oak(), M_steel()], g, uv=1.0)
    clip(g, 'open', 'rotation_euler', [(0, (0, 0, 0)), (1, (0, 0, -1.4))])
    gg = bpy.data.objects.new('garage_door', None); link(gg, rt); gg.location = (3.9, -4.06, 0)
    d = MB()
    for k in range(6): d.box((3.0, .05, .41), (0, 0, .21 + k * .42), 0)
    d.done('garage_panels', [mat('GarageGray', 0x5d6066, .5, .4)], gg, uv=0)
    clip(gg, 'open', 'location', [(0, (3.9, -4.06, 0)), (2, (3.9, -4.06, 2.4))])

# ------------------------------------------------------------ cottage (gable roof, door opens)
def cottage(rt):
    W, D, Hw, h = 7, 6, 3.0, 2.4
    mats = [T('stucco_sand', n=.5), M_glass(), mat('Shutter', 0x3c6e57, 0, .6), M_dark_wood(), M_lit(), T('stone_gray', n=1.0)]
    mb = MB()
    mb.box((W, D, Hw), (0, 0, Hw / 2), 0)
    gable(mb, W, D, h, Hw, 0)
    for x in (-2.2, 2.2):
        mb.box((1.0, .05, 1.2), (x, -D / 2 - .01, 1.7), 1 if x < 0 else 4)
        for s in (-1, 1): mb.box((.5, .06, 1.25), (x + s * .78, -D / 2 - .03, 1.7), 2)
        mb.box((1.1, .12, .08), (x, -D / 2 - .05, 2.35), 3); mb.box((1.2, .2, .08), (x, -D / 2 - .1, 1.06), 3)
        mb.box((1.1, .3, .2), (x, -D / 2 - .2, .92), 3)
    for y in (-1.2, 1.2): mb.box((.05, 1.0, 1.1), (W / 2 + .01, y, 1.7), 1)
    mb.box((.9, .6, 1.4), (0, 0, Hw + h), 0)
    mb.box((1.3, .12, 2.4), (0, -D / 2 - .03, 1.2), 3)
    mb.box((1.0, 1.0, 5.6), (-W / 2 + .9, .8, 2.8), 5)
    mb.box((.6, .6, .5), (-W / 2 + .9, .8, 5.6), 5)
    mb.box((1.6, .8, .18), (0, -D / 2 - .45, .09), 5)
    mb.done('cottage', mats, rt, uv=1.0)
    rm = T('roof_terracotta', n=1.0)
    for o in roof_gable('roof', W, D, h, Hw, .5, .15, rm, rt, uv=1.5): pass
    g = bpy.data.objects.new('door', None); link(g, rt); g.location = (.5, -D / 2 - .04, 0)
    d = MB(); d.box((1.0, .07, 2.2), (-.5, 0, 1.1), 0)
    for z in (.5, 1.1, 1.7): d.box((1.0, .08, .08), (-.5, -.01, z), 0)
    d.cyl(.04, .05, (-.85, -.07, 1.1), 1, 12, axis='y')
    d.done('door_leaf', [M_dark_wood(), mat('Brass', 0xc9a34a, 1, .3)], g, uv=1.0)
    clip(g, 'open', 'rotation_euler', [(0, (0, 0, 0)), (1, (0, 0, -1.4))])

# ------------------------------------------------------------ hanok (traditional Korean house)
def hanok_roof(name, W, D, z0, h, o, m, parent, lift=.9, sag=1.6, n=48):
    """hip roof with concave slopes and upturned eave corners (처마). W,D = eave footprint incl. overhang"""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    ridge = (W - D) / 2 * .9
    grid = []
    for i in range(n + 1):
        row = []
        for j in range(n + 1):
            u = -1 + 2 * i / n; v = -1 + 2 * j / n
            x = u * W / 2; y = v * D / 2
            dx = max(0.0, abs(x) - ridge) / (D / 2); dy = abs(y) / (D / 2)
            t = min(1.0, max(dx, dy))
            z = z0 + h * (1 - t) ** sag + lift * (abs(u) ** 6) * (abs(v) ** 6) * 1.0 + .25 * (abs(u) ** 8 + abs(v) ** 8) * .5
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for i in range(n):
        for j in range(n):
            f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
            for l in f.loops:
                co = l.vert.co
                l[uvl].uv = ((co.x if abs(co.y) > abs(co.x) - ridge else co.y) / 2.0, (co.z * 2 + (abs(co.y) if abs(co.y) > abs(co.x) - ridge else abs(co.x))) / 2.0)
    ob = from_bm(name, bm, m, parent); shade(ob, True, 60)
    ob.modifiers.new('solid', 'SOLIDIFY').thickness = .18
    return ob

def hanok(rt):
    W, D = 11, 6
    mats = [T('stone_gray', n=1.0), M_dark_wood(), mat('Hanji', 0xffffff, 0, .9, tex='paper_old_col.jpg'), T('stucco_white', n=.3), M_oak()]
    mb = MB()
    mb.box((W + 1.6, D + 1.6, .7), (0, 0, .35), 0)
    for k in range(4): mb.box((2.4, .35, .18), (0, -D / 2 - .8 - .3 - k * .3 + .3, .7 - .17 * (k + 1)), 0)
    mb.box((W + .4, 1.4, .15), (0, -D / 2 + .3, .78), 4)
    xs = [-W / 2 + k * W / 4 for k in range(5)]; ys = [-D / 2, 0, D / 2]
    for x in xs:
        for y in ys:
            mb.cyl(.17, 3.0, (x, y, .7), 1, 16)
            mb.cyl(.24, .2, (x, y, .7), 0, 16)
    for z in (.95, 3.55):
        for y in ys: mb.box((W + .3, .25, .3), (0, y, z), 1)
        for x in xs: mb.box((.25, D + .3, .3), (x, 0, z), 1)
    # front sliding lattice doors (창호) in the middle bays; walls on the side bays
    for bi in range(4):
        x0 = xs[bi]; x1 = xs[bi + 1]; cx = (x0 + x1) / 2; bw = x1 - x0 - .34
        if bi in (1, 2):
            for half in (-1, 1):
                px = cx + half * bw / 4; pw = bw / 2 - .02
                mb.box((pw, .04, 2.3), (px, .02, 2.25), 2)
                for k in range(6): mb.box((.025, .07, 2.3), (px - pw / 2 + k * pw / 5, 0, 2.25), 1)
                for k in range(12): mb.box((pw, .07, .025), (px, 0, 1.1 + k * 2.3 / 11), 1)
        else:
            mb.box((bw, .12, 2.3), (cx, 0, 2.25), 3)
            mb.box((1.0, .04, .9), (cx, -.08, 2.4), 2)
            for k in range(5): mb.box((.025, .06, .9), (cx - .5 + k * .25, -.1, 2.4), 1)
            for k in range(5): mb.box((1.0, .06, .025), (cx, -.1, 1.95 + k * .225), 1)
            mb.box((.06, .08, 2.3), (cx - bw / 2, -.05, 2.25), 1); mb.box((.06, .08, 2.3), (cx + bw / 2, -.05, 2.25), 1)
    mb.box((W, .15, 2.6), (0, D / 2, 2.25), 3)
    for s in (-1, 1): mb.box((.15, D, 2.6), (s * W / 2, 0, 2.25), 3)
    mb.box((W + 1, D + 1, .2), (0, 0, 3.75), 1)
    mb.done('house', mats, rt, uv=1.0)
    G = mat('Giwa', 0xffffff, 0, .55, tex='giwa_col.jpg', ntex='giwa_nrm.jpg', nstr=1.0)
    hanok_roof('roof', W + 3.6, D + 3.6, 3.85, 2.6, 1.6, G, rt, lift=1.1)
    r = MB(); r.box((W * .62, .45, .5), (0, 0, 6.55), 0); r.box((W * .62, .5, .1), (0, 0, 6.82), 1)
    for s in (-1, 1): r.box((.5, .5, .9), (s * W * .31, 0, 6.75), 0, rx=0, ry=s * .2)
    r.done('ridge', [mat('GiwaRidge', 0x3a3d42, 0, .5), mat('RidgeWhite', 0xe8e4da, 0, .7)], rt, uv=0)

# ------------------------------------------------------------ greek temple
def greek_temple(rt):
    MW = mat('MarbleWhite', 0xffffff, 0, .4, tex='marble_white_col.jpg', rtex='marble_white_rgh.jpg')
    nx, ny, sp = 6, 8, 2.2
    W = (nx - 1) * sp; D = (ny - 1) * sp
    mb = MB()
    for k in range(3): mb.box((W + 2.4 - k * .8, D + 2.4 - k * .8, .35), (0, 0, .175 + k * .35), 0)
    z0 = 1.05; Hc = 5.6
    mb.box((W - 3.4, D - 4, Hc), (0, .8, z0 + Hc / 2), 0)
    mb.box((1.6, .05, 3.6), (0, -D / 2 + 1.2, z0 + 1.8), 1)
    mb.done('base', [MW, mat('DoorDark', 0x1d1a17, 0, .8)], rt, uv=2.0)
    col = []
    prof = [(.52, 0), (.52, .05)] + [(.48 - .08 * (t / 10) ** 1.5, Hc * t / 10) for t in range(11)]
    for i in range(nx):
        for j in range(ny):
            if 0 < i < nx - 1 and 0 < j < ny - 1: continue
            x = -W / 2 + i * sp; y = -D / 2 + j * sp
            c = lathe(f'c{i}_{j}', prof, (x, y, z0), MW, rt, n=20, smooth=False)
            col.append(c)
            col.append(lathe(f'e{i}_{j}', [(.4, Hc), (.62, Hc + .22), (.62, Hc + .25), (0, Hc + .25)], (x, y, z0), MW, rt, n=24))
            col.append(box(f'a{i}_{j}', (1.3, 1.3, .2), (x, y, z0 + Hc + .35), MW, rt))
    join('colonnade', col, rt)
    zt = z0 + Hc + .45
    e = MB()
    e.box((W + 1.4, D + 1.4, .7), (0, 0, zt + .35), 0)
    e.box((W + 1.5, D + 1.5, .7), (0, 0, zt + 1.05), 0)
    for i in range(int((W + 1.4) / .7)):
        x = -W / 2 - .7 + .35 + i * .7
        for s in (-1, 1): e.box((.2, .05, .6), (x, s * (D / 2 + .76), zt + 1.05), 0)
    e.box((W + 1.8, D + 1.8, .25), (0, 0, zt + 1.53), 0)
    ph = 2.2; zp = zt + 1.65
    for s in (-1, 1):
        y = s * (D / 2 + .7)
        a, b, c = (-W / 2 - .7, y, zp), (W / 2 + .7, y, zp), (0, y, zp + ph)
        e.quad([a, b, c] if s < 0 else [b, a, c], 0)
    e.done('entablature', [MW], rt, uv=2.0)
    RT = T('roof_terracotta', n=1.0)
    a = math.atan2(ph, W / 2 + .7)
    for s in (-1, 1):
        L = (W / 2 + 1.2) / math.cos(a)
        ob = box(f'roof{s}', (L, D + 2.2, .25), (s * (W / 2 + 1.2) / 2, 0, zp + ph - (W / 2 + 1.2) / 2 * math.tan(a) + .12), RT, rt, rot=(0, s * a, 0))
        uv_box(ob, 1.5)

# ------------------------------------------------------------ desert hermitage (4th-century monk's cell)
def hermitage(rt):
    S = T('stucco_sand', n=1.0); ST = T('stone_sand', n=1.2)
    mb = MB()
    mb.box((3.6, 3.6, 2.6), (0, 0, 1.3), 0)
    mb.box((1.0, .05, .6), (1.0, -1.81, 1.9), 1)
    mb.done('cell', [S, mat('DoorDark', 0x1d1a17, 0, .8)], rt, uv=1.0)
    dm = sphere('dome', 1.75, (0, 0, 2.6), S, rt, 32, 16, (1, 1, .75))
    bm = bmesh.new(); bm.from_mesh(dm.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context='VERTS'); bm.to_mesh(dm.data); bm.free(); uv_box(dm, 1.0)
    arch = [(-.45, 0), (.45, 0), (.45, 1.3)] + [(.45 * math.cos(t * math.pi / 8), 1.3 + .45 * math.sin(t * math.pi / 8)) for t in range(1, 8)] + [(-.45, 1.3)]
    d = extrude_shape('doorway', arch, .06, mat('DoorDark', 0x1d1a17, 0, .8), rt); d.location = (-.5, -1.81, 0)
    w = MB()
    rnd = random.Random(3)
    R = 5.0
    for k in range(40):
        a = k / 40 * 2 * math.pi
        if abs(a - 1.5 * math.pi) < .35: continue
        w.box((.85, .5, .9 + rnd.uniform(-.15, .15)), (math.cos(a) * R, math.sin(a) * R, .45), 0, rz=a + math.pi / 2)
    w.done('wall', [ST], rt, uv=1.0)
    for k in range(5):
        crumple(f'rock{k}', rnd.uniform(.2, .45), (rnd.uniform(-4, 4), rnd.uniform(1.5, 4), .1), ST, rt, k, 2, .3)
    j = lathe('water_jar', [(0, 0), (.15, .02), (.26, .2), (.28, .35), (.2, .55), (.1, .62), (.12, .68), (0, .68)], (1.6, -2.3, 0), mat('Clay', 0xb5784f, 0, .8), rt, n=32)

# ------------------------------------------------------------ chapel with belfry (bell rings)
def chapel(rt):
    W, D, Hw, h = 6, 12, 5, 3.2
    SG = T('stone_gray', n=1.2); SL = T('roof_slate', n=1.0)
    mb = MB()
    mb.box((W, D, Hw), (0, 0, Hw / 2), 0)
    a, b, c = (-W / 2, 0, Hw), (W / 2, 0, Hw), (0, 0, Hw + h)
    for y in (-D / 2, D / 2): mb.quad([(p[0], y, p[2]) for p in ((a, b, c) if y > 0 else (b, a, c))], 0)
    # tower
    tw = 3.2; th = 10
    mb.box((tw, tw, th), (0, -D / 2 - tw / 2 + .2, th / 2), 0)
    for s in (-1, 1):
        for t in (-1, 1): mb.box((.5, .5, 2.6), (s * 1.35, -D / 2 - tw / 2 + .2 + t * 1.35, th + 1.3), 0)
    mb.box((tw + .3, tw + .3, .4), (0, -D / 2 - tw / 2 + .2, th + 2.8), 0)
    mb.box((tw + .3, tw + .3, .3), (0, -D / 2 - tw / 2 + .2, th + .15), 0)
    mb.done('chapel', [SG], rt, uv=1.5)
    yc = -D / 2 - tw / 2 + .2
    sp = lathe('spire', [(tw / 2 + .1, th + 3.0), (0, th + 8.5)], (0, yc, 0), SL, rt, n=4, smooth=False)
    sp.rotation_euler = (0, 0, math.pi / 4); sp.scale = (1.41, 1.41, 1)
    sp.location = (0, yc, 0)
    cr = MB(); cr.box((.12, .12, 1.4), (0, yc, th + 9.1), 0); cr.box((.7, .12, .12), (0, yc, th + 9.4), 0)
    cr.done('cross', [mat('Iron', 0x26272a, .7, .4)], rt, uv=0)
    for o in roof_gable('roof', D, W, h, Hw, .4, .2, SL, rt, uv=1.5): o.rotation_euler = (o.rotation_euler.x, 0, 0)
    r = [o for o in rt.children if o.name.startswith('roof')]
    for o in r:
        p = o.location.copy(); o.location = (p.y, p.x, p.z)
        o.rotation_euler = (0, o.rotation_euler.x, 0)
        o.dimensions
    # fix roof orientation (ridge along y): rebuild properly
    for o in r: bpy.data.objects.remove(o)
    a = math.atan2(h, W / 2); o_ = .4
    for s in (-1, 1):
        L = (W / 2 + o_) / math.cos(a)
        ob = box(f'roof{s}', (L, D + .6, .2), (s * (W / 2 + o_) / 2, .3, Hw + h - (W / 2 + o_) / 2 * math.tan(a) + .1), SL, rt, rot=(0, s * a, 0)); uv_box(ob, 1.5)
    # lancet windows
    win = mat('ChapelGlass', 0x6a7f9a, .2, .1, emit=0xffe2a8, emit_s=.4)
    for s in (-1, 1):
        for y in (-3, 0, 3):
            sh = [(-.35, 0), (.35, 0), (.35, 1.6), (0, 2.2), (-.35, 1.6)]
            o = extrude_shape(f'win{s}{y}', sh, .06, win, rt); o.rotation_euler = (0, 0, math.pi / 2); o.location = (s * (W / 2 + .01), y, 1.6)
    arch = [(-.7, 0), (.7, 0), (.7, 2.2)] + [(.7 * math.cos(t * math.pi / 8), 2.2 + .7 * math.sin(t * math.pi / 8)) for t in range(1, 8)] + [(-.7, 2.2)]
    o = extrude_shape('door', arch, .08, M_dark_wood(), rt); o.location = (0, yc - tw / 2 - .02, 0)
    bell = bpy.data.objects.new('bell', None); link(bell, rt); bell.location = (0, yc, th + 2.4)
    lathe('bell_body', [(0, -.05), (.5, -1.0), (.48, -.95), (.4, -.7), (.3, -.2), (.25, -.05), (0, 0)], (0, 0, 0), mat('BellBronze', 0xb07a3a, 1, .35), bell, n=32)
    box('bell_yoke', (1.4, .15, .15), (0, 0, .05), M_dark_wood(), bell)
    clip(bell, 'ring', 'rotation_euler', [(0, (0, 0, 0)), (.5, (.5, 0, 0)), (1.0, (0, 0, 0)), (1.5, (-.5, 0, 0)), (2.0, (0, 0, 0))])

# ------------------------------------------------------------ factory with chimney (smoke puffs loop)
def factory(rt):
    W, D, H = 18, 28, 7
    BR = T('brick_red', n=.8)
    mb = MB()
    mb.box((W, D, H), (0, 0, H / 2), 0)
    window_grid(mb, '-x', W, D, 1.0, 1, 4.5, 8, 2.0, 3.4, 1, 2, 3, .2, seed=9)
    window_grid(mb, '+x', W, D, 1.0, 1, 4.5, 8, 2.0, 3.4, 1, 2, 3, .2, seed=10)
    mb.box((5, .1, 4.5), (0, -D / 2 - .02, 2.25), 4)
    mb.box((5.6, .3, .4), (0, -D / 2 - .1, 4.7), 2)
    teeth = 5; tl = D / teeth; th = 3
    for k in range(teeth):
        y0 = -D / 2 + k * tl
        a = (-W / 2, y0, H); b = (W / 2, y0, H); c = (W / 2, y0, H + th); d = (-W / 2, y0, H + th)
        mb.quad([a, b, c, d], 1)
        for s in (-1, 1):
            x = s * W / 2
            tri = [(x, y0, H), (x, y0, H + th), (x, y0 + tl, H)]
            mb.quad(tri if s > 0 else tri[::-1], 0)
    mb.done('hall', [BR, M_glass(), M_fd(), M_lit(), mat('SteelDoor', 0x51565c, .6, .4)], rt, uv=1.0)
    SL = T('roof_slate', n=.8)
    a = math.atan2(th, tl)
    for k in range(teeth):
        y0 = -D / 2 + k * tl
        L = math.hypot(tl, th)
        ob = box(f'roof{k}', (W + .4, L, .15), (0, y0 + tl / 2, H + th / 2 + .07), SL, rt, rot=(-a, 0, 0)); uv_box(ob, 1.5)
    ch = lathe('chimney', [(1.5, 0), (1.5, 1), (1.1, 1.2), (.9, 26), (1.05, 26.3), (1.05, 27), (.85, 27.2), (.85, 26.8)], (W / 2 + 3, D / 2 - 4, 0), BR, rt, n=24, angle=30, close_top=False)
    uv_cyl(ch, 1.0)
    sm = bpy.data.objects.new('smoke', None); link(sm, rt); sm.location = (W / 2 + 3, D / 2 - 4, 27.2)
    SM = mat('Smoke', 0xbfc0c2, 0, 1.0, alpha=.85)
    for i in range(6):
        p = crumple(f'puff{i}', 1.0, (0, 0, 0), SM, sm, i, 2, .2)
        ks_loc, ks_sc = [], []
        for f in range(33):
            t = f / 8; u = (t / 4 + i / 6) % 1.0
            ks_loc.append((t, (u * 2.5, u * 1.0, u * 9)))
            s = math.sin(math.pi * u) ** .7 * (.5 + 2.2 * u)
            ks_sc.append((t, (max(s, .001),) * 3))
        clip(p, 'puff', 'location', ks_loc, linear=True); clip(p, 'puff', 'scale', ks_sc, linear=True)

# ------------------------------------------------------------ school (clock hands turn)
def school(rt):
    W, D, F, fh = 42, 12, 4, 3.4
    H = F * fh
    mats = [T('stucco_sand', n=.4), M_glass(), M_fw(), M_lit(), mat('SchoolTrim', 0x6d7f8f, 0, .6), M_conc()]
    mb = MB()
    mb.box((W, D, H), (0, 0, H / 2), 0)
    window_grid(mb, '-y', W, D, 0, F, fh, 14, 2.2, 1.7, 1, 2, 3, .15, seed=11, skip={(0, 6), (0, 7)})
    window_grid(mb, '+y', W, D, 0, F, fh, 14, 2.2, 1.7, 1, 2, 3, .15, seed=12)
    for f in range(1, F): mb.box((W + .1, .1, .25), (0, -D / 2 - .03, f * fh), 4)
    mb.box((7, 1.2, H + 3), (0, -D / 2 - .6, (H + 3) / 2), 0)
    mb.box((7.4, 1.5, .4), (0, -D / 2 - .6, H + 3.2), 4)
    mb.box((3.2, .1, 2.6), (0, -D / 2 - 1.22, 1.3), 1)
    mb.box((5, 2.2, .25), (0, -D / 2 - 2.0, 3.0), 4)
    for k in range(3): mb.box((6 - k * .6, .35, .15), (0, -D / 2 - 2.6 - .35 * (2 - k), .075 + .15 * k), 5)
    for s in (-1, 1):
        mb.box((W, .25, .8), (0, s * (D / 2 - .12), H + .4), 0); mb.box((.25, D, .8), (s * (W / 2 - .12), 0, H + .4), 0)
    mb.done('school', mats, rt, uv=1.5)
    cz = H + 1.4; cy = -D / 2 - 1.22
    face = cyl('clock_face', 1.0, .08, (0, cy, cz), mat('ClockFace', 0xf6f4ee, 0, .4), rt, 48, rot=(math.pi / 2, 0, 0))
    torus('clock_rim', 1.0, .06, (0, cy, cz), mat('ClockRim', 0x26272a, .6, .4), rt, 48, 8, rot=(math.pi / 2, 0, 0))
    ticks = MB()
    for k in range(12):
        a = k * math.pi / 6
        ticks.box((.06, .02, .2 if k % 3 == 0 else .12), (math.sin(a) * .82, cy - .01, cz + math.cos(a) * .82), 0, ry=-a)
    ticks.done('clock_ticks', [mat('ClockRim', 0x26272a, .6, .4)], rt, uv=0)
    for nm, L, wdt, sec, ang in (('hand_hour', .5, .07, 43200, -math.radians(305)), ('hand_min', .78, .045, 3600, -math.radians(60))):
        g = bpy.data.objects.new(nm, None); link(g, rt); g.location = (0, cy - .04, cz); g.rotation_euler = (0, ang, 0)
        box(nm + '_mesh', (wdt, .02, L), (0, 0, L / 2 - .08), mat('ClockRim', 0x26272a, .6, .4), g)
        turns = 6 / sec * (12 if nm == 'hand_hour' else 60) * 3600 / 3600
        clip(g, 'timelapse', 'rotation_euler', [(0, (0, ang, 0)), (6, (0, ang - 2 * math.pi * (1 if nm == 'hand_min' else 1 / 12), 0))], linear=True)

# ------------------------------------------------------------ bus stop shelter (ad panel = 'Screen')
def bus_stop(rt):
    S = M_steel(); G = M_clear()
    mb = MB()
    for x in (-1.9, 1.9):
        for y in (.0, .7): mb.box((.08, .08, 2.6), (x, y, 1.3), 0)
    mb.box((4.4, 1.8, .12), (0, .1, 2.66), 0, rx=.05)
    mb.box((3.7, .03, 2.0), (0, .7, 1.25), 1)
    mb.box((.03, .9, 2.0), (-1.9, .3, 1.25), 1)
    mb.box((3.0, .4, .05), (0, .45, .5), 2); for_ = [mb.box((.06, .3, .5), (x, .45, .25), 0) for x in (-1.3, 1.3)]
    mb.box((.25, 1.4, 2.2), (1.95, .1, 1.35), 0)
    mb.box((.15, .1, 3.1), (-2.6, -.4, 1.55), 0)
    mb.cyl(.35, .05, (-2.6, -.48, 2.9), 3, 32, axis='y')
    mb.done('shelter', [S, G, M_oak(), mat('BusSign', 0x2b6cb0, 0, .4)], rt, uv=1.0)
    scr = mesh_obj('ad_screen', [(1.81, .8, .4), (1.81, -.6, .4), (1.81, -.6, 2.3), (1.81, .8, 2.3)], [(0, 1, 2, 3)], mat('Screen', 0x0b0c10, 0, .12, emit=0x000000, emit_s=0), rt)
    me = scr.data; uv = me.uv_layers.new()
    for i, l in enumerate(me.loops): uv.data[i].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][l.vertex_index]

# ------------------------------------------------------------ subway entrance (stairs go down below street level)
def subway_entrance(rt):
    SG = T('stone_gray', n=1.0); S = M_steel()
    mb = MB()
    n = 14; rise = .2; run = .3; w = 2.6
    for k in range(n):
        mb.box((w, run, rise), (0, -1.6 + k * run + run / 2, -(k + 1) * rise + rise / 2), 0)
    L = n * run
    for s in (-1, 1):
        mb.box((.3, L + 1.6, n * rise + 1.0), (s * (w / 2 + .15), -1.6 + L / 2 + .8, (1.0 - n * rise) / 2), 0)
        mb.cyl(.03, L + 1.4, (s * (w / 2 - .05), -1.6, .9), 1, 10, axis='y')
    mb.box((w + .6, .3, 1.0), (0, -1.6 + L + 1.75, .5 - .0), 0)
    for s in (-1, 1):
        for y in (-1.6, 1.0, 3.2): mb.box((.08, .08, 2.6), (s * (w / 2 + .15), y, 1.0 + 1.3), 1)
    mb.box((w + .8, 5.2, .06), (0, .8, 3.35), 2, rx=-.08)
    mb.box((w + .9, .1, .1), (0, -1.75, 3.15), 1)
    mb.box((.12, .12, 3.2), (-w / 2 - .9, -2.2, 1.6), 1)
    mb.box((.9, .2, .9), (-w / 2 - .9, -2.2, 3.0), 3)
    mb.box((.8, .21, .25), (-w / 2 - .9, -2.2, 2.4), 4)
    mb.box((w + 1.2, n * run + 2.4, .12), (0, -1.6 + L / 2 + .8 + .4, -n * rise - .06), 0)
    mb.done('entrance', [SG, S, mat('CanopyGlass', 0xdfe9ec, 0, .05, transm=.85), M_sign(), mat('LineGreen', 0x3cb44b, 0, .4)], rt, uv=1.0)
subway_entrance.keep_origin = True

# ------------------------------------------------------------ lighthouse (lamp spins)
def lighthouse(rt):
    Wt = mat('LHWhite', 0xf2f1ec, 0, .5); Rd = mat('LHRed', 0xb3262a, 0, .5)
    segs = 6; H = 18
    for k in range(segs):
        z0 = k * H / segs; z1 = (k + 1) * H / segs
        r0 = 2.6 - 1.0 * z0 / H; r1 = 2.6 - 1.0 * z1 / H
        lathe(f'band{k}', [(r0, z0), (r1, z1)], (0, 0, 0), Rd if k % 2 else Wt, rt, n=40, close_top=False, close_bot=k == 0)
    lathe('deck', [(0, H), (2.3, H), (2.3, H + .25), (0, H + .25)], (0, 0, 0), mat('LHDark', 0x2a2c2f, .5, .5), rt, n=40)
    rail = MB()
    for k in range(24):
        a = k / 24 * 2 * math.pi; rail.box((.04, .04, 1.0), (math.cos(a) * 2.2, math.sin(a) * 2.2, H + .75), 0)
    rail.done('rail_posts', [mat('LHDark', 0x2a2c2f, .5, .5)], rt, uv=0)
    torus('rail_top', 2.2, .04, (0, 0, H + 1.25), mat('LHDark', 0x2a2c2f, .5, .5), rt, 48, 8)
    lathe('lantern_glass', [(1.2, H + .25), (1.2, H + 2.4)], (0, 0, 0), M_clear(), rt, n=16, smooth=False, close_top=False, close_bot=False)
    lathe('lantern_cap', [(1.4, H + 2.4), (1.4, H + 2.6), (.3, H + 3.4), (.1, H + 3.8), (0, H + 3.9)], (0, 0, 0), Rd, rt, n=32)
    door = extrude_shape('door', [(-.5, 0), (.5, 0), (.5, 1.9), (0, 2.3), (-.5, 1.9)], .08, M_dark_wood(), rt); door.location = (0, -2.58, 0)
    lamp = bpy.data.objects.new('lamp', None); link(lamp, rt); lamp.location = (0, 0, H + 1.3)
    sphere('lens', .45, (0, 0, 0), mat('LampLens', 0xfff7e0, 0, .1, emit=0xfff0c0, emit_s=15), lamp, 24, 12)
    BM = mat('LightBeam', 0xfff3c8, 0, .5, emit=0xfff0c0, emit_s=3, alpha=.18)
    for s in (-1, 1):
        cyl(f'beam{s}', .4, 6, (0, 0, 0), BM, lamp, 24, r2=1.4, rot=(0, s * math.pi / 2, 0), cap=False)
    clip(lamp, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (6, (0, 0, 2 * math.pi))], linear=True)

# ------------------------------------------------------------ windmill (sails spin)
def windmill(rt):
    BR = T('stucco_white', n=.6); WD = M_dark_wood()
    tw = lathe('tower', [(3.0, 0), (2.9, .4), (2.0, 11), (0, 11)], (0, 0, 0), BR, rt, n=8, smooth=False)
    uv_cyl(tw, 1.5)
    cap = lathe('cap', [(2.3, 10.9), (2.3, 11.4), (1.6, 13.2), (.2, 13.8), (0, 13.8)], (0, 0, 0), mat('Thatch', 0x5a4a35, 0, .95, ntex='wood_dark_nrm.jpg', nstr=1.5), rt, n=24)
    door = extrude_shape('door', [(-.6, 0), (.6, 0), (.6, 1.9), (0, 2.4), (-.6, 1.9)], .1, WD, rt); door.location = (0, -2.95, 0)
    for z in (4, 7.5):
        wv = box(f'win{z}', (.6, .1, .8), (0, -2.9 + (z / 11) * .95, z), M_glass(), rt)
    hub = bpy.data.objects.new('sails', None); link(hub, rt); hub.location = (0, -2.6, 12.0); hub.rotation_euler = (.12, 0, 0)
    cyl('hub', .35, .8, (0, 0, -.4), WD, hub, 16, rot=(math.pi / 2, 0, 0))
    s = MB()
    for k in range(4):
        a = k * math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        def P(r, t): return (ca * r - sa * t, -.5, sa * r + ca * t)
        s.box((9.5, .18, .22), P(4.75, 0), 0, ry=-a)
        for j in range(10):
            r = 2.0 + j * .8; s.box((.06, .08, 1.8), P(r, .95), 0, ry=-a)
        s.box((7.6, .06, .06), P(5.8, 1.85), 0, ry=-a)
        s.box((7.6, .03, 1.7), P(5.8, .95), 1, ry=-a)
    s.done('sail_frames', [WD, mat('SailCloth', 0xe9e2d2, 0, .9, alpha=.9)], hub, uv=0)
    clip(hub, 'spin', 'rotation_euler', [(0, (.12, 0, 0)), (8, (.12, -2 * math.pi, 0))], linear=True)

ASSETS = {'ka_apartment_block': apartment, 'ka_villa': villa, 'ka_convenience_store': convenience_store, 'ka_cafe': cafe,
          'ka_office_tower': office_tower, 'ka_house_modern': house_modern, 'ka_cottage': cottage, 'ka_hanok': hanok,
          'ka_greek_temple': greek_temple, 'ka_hermitage': hermitage, 'ka_chapel': chapel, 'ka_factory': factory,
          'ka_school': school, 'ka_bus_stop': bus_stop, 'ka_subway_entrance': subway_entrance, 'ka_lighthouse': lighthouse,
          'ka_windmill': windmill}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
