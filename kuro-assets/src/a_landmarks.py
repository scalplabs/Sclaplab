"""Batch 29: establishing-shot landmarks & big movers.
Seoul-style tower on a hill, palace gate, river bridge at night, stone pagoda, ferris wheel, airliner, bullet train,
grave set (memento mori), lighthouse-free harbor ferry.  run: python3 a_landmarks.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_buildings import T, M_conc, M_steel, M_dark_wood, hanok_roof, M_lit

def M_glow(name, col, s=6.0): return mat(name, col, 0, .4, emit=col, emit_s=s)
def M_white(): return mat('PaintWhite', 0xf2f2ee, 0, .35, coat=.3)
def M_dancheong_red(): return mat('DancheongRed', 0x9a2a22, 0, .55)
def M_dancheong_green(): return mat('DancheongGreen', 0x2a8a7a, 0, .5)
def M_granite(): return mat('Granite', 0xffffff, 0, .8, tex='stone_gray_col.jpg', ntex='stone_gray_nrm.jpg', nstr=.9)

# ------------------------------------------------------------ tower on a hill (N Seoul Tower-like silhouette, generic)
def city_tower(rt):
    hill = crumple('hill', 4.0, (0, 0, -2.6), mat('HillGreen', 0xffffff, 0, .9, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=.8), rt, seed=5, sub=4, amt=.12)
    hill.scale = (1.6, 1.6, 1.0); uv_box(hill, 2.0)
    apply_scale(hill) if 'apply_scale' in globals() else None
    boolean(hill, [box('hill_cut', (20, 20, 10), (0, 0, -5), None, rt)])
    rnd = random.Random(3)
    for k in range(40):
        a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(1.6, 4.6); z = math.sqrt(max(0, 16 - (d / 1.6) ** 2)) - 2.75
        sphere(f'tree{k}', rnd.uniform(.35, .6), (math.cos(a) * d, math.sin(a) * d, z + .2), mat('TreeDark', 0x2f5a2a, 0, .9), rt, 10, 6, (1, 1, 1.2))
    z0 = 1.35
    lathe('base_bldg', [(0, 0), (1.2, 0), (1.2, .7), (.9, .75), (0, .75)], (0, 0, z0), M_white(), rt, 48)
    for k in range(24):
        a = k * 2 * math.pi / 24
        box(f'base_win{k}', (.26, .02, .35), (math.cos(a) * 1.205, math.sin(a) * 1.205, z0 + .35), mat('BaseWin', 0x34424e, .3, .06, coat=1), rt).rotation_euler = (0, 0, a + math.pi / 2)
    lathe('shaft', [(0, 0), (.5, 0), (.36, 3.0), (.3, 6.2), (0, 6.2)], (0, 0, z0 + .75), M_white(), rt, 48)
    zp = z0 + 6.9
    lathe('pod', [(0, 0), (.4, 0), (1.05, .45), (1.15, .9), (1.1, 1.35), (.85, 1.55), (.5, 1.7), (0, 1.72)], (0, 0, zp), M_white(), rt, 64)
    cyl('pod_glass', 1.135, .32, (0, 0, zp + .62), mat('PodGlass', 0x1b2630, .3, .05, coat=1), rt, 64)
    cyl('pod_glass2', 1.08, .2, (0, 0, zp + 1.12), mat('PodGlass', 0x1b2630, .3, .05, coat=1), rt, 64)
    torus('pod_ring', 1.14, .03, (0, 0, zp + .45), M_glow('TowerBlue', 0x4aa8ff, 5), rt, 64, 8)
    cyl('mast', .16, 2.6, (0, 0, zp + 1.72), M_steel(), rt, 16, r2=.06)
    for k in range(5): cyl(f'mast_band{k}', .17 - k * .02, .14, (0, 0, zp + 2.0 + k * .45), mat('MastRed', 0xd0201a, 0, .4) if k % 2 == 0 else M_white(), rt, 16)
    b = sphere('beacon', .12, (0, 0, zp + 4.4), M_glow('Beacon', 0xff3020, 10), rt, 16, 10)
    clip(b, 'blink', 'scale', [(0, (1, 1, 1)), (.5, (.3, .3, .3)), (1, (1, 1, 1))])
    # shaft light rings, animated slowly (scale pulse) for night shots
    for k in range(3):
        r = torus(f'shaft_light{k}', .45 - k * .04, .015, (0, 0, z0 + 1.6 + k * 1.6), M_glow('TowerBlue', 0x4aa8ff, 5), rt, 48, 6)
        clip(r, 'blink', 'scale', [(0, (1, 1, 1)), (.25 + k * .2, (1.06, 1.06, 1)), (1, (1, 1, 1))])

# ------------------------------------------------------------ palace gate (Gwanghwamun-like, generic)
def palace_gate(rt):
    W, D, H = 14.0, 5.5, 3.6
    stone = M_granite()
    base = box('stone_base', (W, D, H), (0, 0, H / 2), stone, rt)
    uv_box(base, 1.2)
    cuts = []
    for x, r in ((-4.0, 1.0), (0, 1.25), (4.0, 1.0)):
        c = cyl(f'arch_cut{x}', r, D + 1, (x, D / 2 + .5, H * .52), None, rt, 48, rot=(math.pi / 2, 0, 0))
        b2 = box(f'arch_cut_b{x}', (2 * r, D + 1, H * .52), (x, 0, H * .26 - .01), None, rt)
        cuts += [c, b2]
    boolean(base, cuts)
    for x, r in ((-4.0, 1.0), (0, 1.25), (4.0, 1.0)):
        for s in (-1, 1): box(f'door{x}{s}', (r, .12, H * .52 + r), (x + s * r / 2, 1.8, (H * .52 + r) / 2), M_dancheong_red(), rt)
    for k in range(int(W / .9)):   # parapet blocks
        box(f'crenel{k}', (.5, .5, .35), (-W / 2 + .45 + k * .9, -D / 2 + .25, H + .17), stone, rt)
        box(f'crenel_b{k}', (.5, .5, .35), (-W / 2 + .45 + k * .9, D / 2 - .25, H + .17), stone, rt)
    box('sign', (2.0, .1, .7), (0, -1.0, H + 3.6), mat('SignBoard', 0x1b2a3a, 0, .5), rt)
    text('sign_txt', 'K U R O', .35, (0, -1.06, H + 3.5), mat('GoldInk', 0xe0b050, 1, .3), rt, .01)
    # pavilion: two storeys of red columns with dancheong bands under hanok roofs
    G = mat('Giwa', 0xffffff, 0, .55, tex='giwa_col.jpg', ntex='giwa_nrm.jpg', nstr=1.0)
    mb = MB()
    PW, PD = 9.0, 3.6
    for x in [-PW / 2 + k * PW / 4 for k in range(5)]:
        for y in (-PD / 2, PD / 2):
            mb.cyl(.17, 2.2, (x, y, H), 0, 16)
            mb.cyl(.15, 1.6, (x, y, H + 3.3), 0, 16)
    for z in (H + 2.1, H + 4.8):
        for y in (-PD / 2, PD / 2): mb.box((PW + .4, .3, .35), (0, y, z), 1)
        for x in (-PW / 2, PW / 2): mb.box((.3, PD + .4, .35), (x, 0, z), 1)
    mb.box((PW, PD, .15), (0, 0, H + .07), 2)
    mb.done('pavilion', [M_dancheong_red(), M_dancheong_green(), M_dark_wood()], rt, uv=1.0)
    hanok_roof('roof_low', PW + 3.4, PD + 3.4, H + 2.3, .9, 1.4, G, rt, lift=.8)
    hanok_roof('roof_top', PW + 2.6, PD + 2.6, H + 5.0, 2.0, 1.4, G, rt, lift=1.0)
    rb = MB(); rb.box((PW * .55, .4, .45), (0, 0, H + 7.05), 0); rb.box((PW * .55, .45, .1), (0, 0, H + 7.3), 1)
    rb.done('ridge', [mat('GiwaRidge', 0x3a3d42, 0, .5), mat('RidgeWhite', 0xe8e4da, 0, .7)], rt, uv=0)
    for s in (-1, 1):   # haechi guardian statues
        g = bpy.data.objects.new(f'haechi{s}', None); link(g, rt); g.location = (s * 6.0, -D / 2 - 2.2, 0)
        box(f'haechi_plinth{s}', (1.0, 1.4, .8), (0, 0, .4), stone, g, bev=.04)
        sphere(f'haechi_body{s}', .45, (0, 0, 1.25), stone, g, 24, 14, (.8, 1.2, .9))
        sphere(f'haechi_head{s}', .3, (0, -.45, 1.75), stone, g, 20, 12)
        cyl(f'haechi_horn{s}', .05, .25, (0, -.45, 2.0), stone, g, 8, r2=.01)

# ------------------------------------------------------------ river bridge at night (lit arches, moving cars 'traffic')
def river_bridge(rt):
    L = 24.0
    box('water', (L + 8, 14, .05), (0, 0, -.03), mat('RiverWater', 0x0f1e2c, 0, .06, ntex='water_nrm.jpg', nstr=.4, coat=1), rt)
    deck = box('deck', (L, 3.0, .35), (0, 0, 3.0), M_conc(), rt); uv_box(deck, 2.0)
    box('road', (L, 2.5, .02), (0, 0, 3.18), mat('Asphalt', 0xffffff, 0, .9, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg', nstr=.5), rt)
    for s in (-1, 1): box(f'rail{s}', (L, .05, .4), (0, s * 1.48, 3.4), M_steel(), rt)
    for k in range(5):
        x = -L / 2 + 2.4 + k * (L - 4.8) / 4
        box(f'pier{k}', (.7, 2.2, 3.0), (x, 0, 1.5), M_conc(), rt)
    # glowing arches between piers (the iconic lit-arch look)
    for k in range(4):
        x0 = -L / 2 + 2.4 + k * (L - 4.8) / 4; x1 = x0 + (L - 4.8) / 4
        for s in (-1, 1):
            pts = [Vector((x0 + (x1 - x0) * i / 16, s * 1.2, 2.85 - 1.8 * (1 - (2 * i / 16 - 1) ** 2))) for i in range(17)]
            tube(f'arch{k}{s}', pts, .08, M_glow(('ArchCyan', 'ArchMag', 'ArchGold', 'ArchCyan')[k], (0x15aba4, 0xdb078f, 0xffc04a, 0x15aba4)[k], 4), rt, 8)
            for i in range(1, 16, 2):
                p = pts[i]; cyl(f'hanger{k}{s}{i}', .015, 2.85 - p.z, p, M_steel(), rt, 6)
    for k in range(9):
        x = -L / 2 + 1.5 + k * (L - 3) / 8
        for s in (-1, 1):
            cyl(f'lamp_pole{k}{s}', .03, 1.4, (x, s * 1.42, 3.18), M_steel(), rt, 8)
            sphere(f'lamp{k}{s}', .07, (x, s * 1.42 - s * .12, 4.55), M_glow('LampWarm', 0xffd49a, 10), rt, 12, 8)
    # reflection streaks on the water
    for k in range(4):
        x = -L / 2 + 2.4 + (k + .5) * (L - 4.8) / 4
        box(f'reflect{k}', (1.2, 4.0, .005), (x, -4.0, .0), mat(f'Reflect{k}', (0x15aba4, 0xdb078f, 0xffc04a, 0x15aba4)[k], 0, .5, emit=(0x15aba4, 0xdb078f, 0xffc04a, 0x15aba4)[k], emit_s=.8, alpha=.35), rt)
    # traffic: car headlight/taillight pairs moving across
    for k in range(6):
        lane = -.6 if k % 2 == 0 else .6; dirn = 1 if lane < 0 else -1
        car = bpy.data.objects.new(f'car{k}', None); link(car, rt)
        box(f'car_body{k}', (.9, .45, .3), (0, 0, .25), mat(f'CarPaint{k % 3}', (0xe8e8e8, 0x2b2d30, 0xb03020)[k % 3], .5, .3, coat=1), car, bev=.05)
        for sy in (-.15, .15):
            sphere(f'car_hl{k}{sy}', .035, (dirn * .45, sy, .25), M_glow('Headlight', 0xfff2c0, 12), car, 8, 6)
            sphere(f'car_tl{k}{sy}', .03, (-dirn * .45, sy, .25), M_glow('Taillight', 0xff2010, 8), car, 8, 6)
        x0 = -L / 2 + (k * 4.1) % L
        keys = []
        for i in range(3):
            t = i * 3.0; x = x0 + dirn * L * i / 2
            keys.append((t, (((x + L / 2) % L) - L / 2 if i < 2 else x0 + dirn * L - (L if dirn > 0 else -L), lane, 3.19)))
        clip(car, 'traffic', 'location', [(0, (x0, lane, 3.19)), (6, (x0 + dirn * L, lane, 3.19))], linear=True)

# ------------------------------------------------------------ three-storey stone pagoda (Seokgatap-like)
def stone_pagoda(rt):
    S = M_granite()
    box('plinth1', (3.0, 3.0, .5), (0, 0, .25), S, rt, bev=.03)
    box('plinth2', (2.6, 2.6, .9), (0, 0, .95), S, rt, bev=.03)
    box('plinth_cap', (2.8, 2.8, .2), (0, 0, 1.5), S, rt, bev=.03)
    z = 1.6
    for k, w in enumerate((1.6, 1.25, 1.0)):
        h = (.95, .55, .45)[k]
        box(f'body{k}', (w, w, h), (0, 0, z + h / 2), S, rt, bev=.02)
        for s in (-1, 1):
            for ax in (0, 1):
                p = [0, 0, z + h / 2]; p[ax] = s * w / 2; sz = [.12, .12, h]; sz[ax] = .02
                box(f'pilaster{k}{s}{ax}', tuple(sz), tuple(p), S, rt)
        z += h
        rw = w * 1.85
        for j in range(4):   # stepped roof underside
            box(f'roof_step{k}{j}', (w + .12 * (j + 1), w + .12 * (j + 1), .07), (0, 0, z + .035 + j * .07), S, rt)
        z += .28
        rf = lathe(f'roof{k}', [(0, 0), (rw / 2, 0), (rw / 2, .1), (w * .6, .32), (0, .34)], (0, 0, z), S, rt, 4, smooth=False)
        rf.rotation_euler = (0, 0, math.pi / 4)
        rf.scale = (1.414, 1.414, 1)
        z += .34
    cyl('finial_base', .18, .25, (0, 0, z), S, rt, 12)
    for k in range(5): torus(f'finial_ring{k}', .1 - k * .01, .025, (0, 0, z + .4 + k * .12), mat('Bronze', 0x7a5a2a, 1, .45), rt, 16, 6)
    cyl('finial_rod', .025, 1.0, (0, 0, z + .25), mat('Bronze', 0x7a5a2a, 1, .45), rt, 8)
    sphere('finial_top', .07, (0, 0, z + 1.28), mat('Bronze', 0x7a5a2a, 1, .45), rt, 12, 8)

# ------------------------------------------------------------ ferris wheel ('spin'; cabins counter-rotate and stay upright)
def ferris_wheel(rt):
    R, n = 5.0, 16
    hub_z = R + 1.0
    St = mat('WheelWhite', 0xf2f2ee, .4, .35)
    box('platform', (4.0, 3.0, .3), (0, 0, .15), M_conc(), rt)
    for s in (-1, 1):
        for sx in (-1, 1): tube(f'leg{s}{sx}', [Vector((sx * 2.6, s * .9, .3)), Vector((0, s * .45, hub_z))], .12, St, rt, 10)
    cyl('axle', .2, 1.1, (0, .55, hub_z), M_steel(), rt, 24, rot=(math.pi / 2, 0, 0))
    wh = bpy.data.objects.new('wheel', None); link(wh, rt); wh.location = (0, 0, hub_z)
    for s in (-1, 1):
        torus(f'rim{s}', R, .06, (0, s * .35, 0), St, wh, 96, 8, rot=(math.pi / 2, 0, 0))
        torus(f'rim_in{s}', R * .55, .04, (0, s * .35, 0), St, wh, 64, 8, rot=(math.pi / 2, 0, 0))
        for k in range(n):
            a = 2 * math.pi * k / n
            tube(f'spoke{s}{k}', [Vector((0, s * .3, 0)), Vector((math.cos(a) * R, s * .35, math.sin(a) * R))], .025, St, wh, 6)
    for k in range(n * 3):   # rim bulbs
        a = 2 * math.pi * k / (n * 3)
        sphere(f'bulb{k}', .06, (math.cos(a) * R, -.42, math.sin(a) * R), M_glow(('BulbCyan', 'BulbMag', 'BulbGold')[k % 3], (0x15aba4, 0xdb078f, 0xffc04a)[k % 3], 6), wh, 8, 6)
    cabs = []
    for k in range(n):
        a = 2 * math.pi * k / n
        cp = bpy.data.objects.new(f'cabin_pivot{k}', None); link(cp, wh); cp.location = (math.cos(a) * R, 0, math.sin(a) * R)
        cyl(f'cabin_hanger{k}', .02, .4, (0, 0, -.4), M_steel(), cp, 6)
        col = (0x15aba4, 0xdb078f, 0xffc04a, 0xf2f2ee)[k % 4]
        sphere(f'cabin{k}', .38, (0, 0, -.7), mat(f'Cabin{k % 4}', col, .2, .3, coat=.8), cp, 20, 12, (1, 1, 1.15))
        box(f'cabin_win{k}', (.62, .78, .2), (0, 0, -.62), mat('CabinGlass', 0x1b2630, .3, .05, coat=1), cp)
        cabs.append(cp)
    clip(wh, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (20, (0, 2 * math.pi, 0))], linear=True)
    for cp in cabs: clip(cp, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (20, (0, -2 * math.pi, 0))], linear=True)

# ------------------------------------------------------------ airliner ('fly': gentle bank, gear retract)
def airliner(rt):
    W = M_white(); B = mat('LiveryTeal', 0x15aba4, .3, .35, coat=.6)
    pl = bpy.data.objects.new('plane', None); link(pl, rt); pl.location = (0, 0, 1.6)
    L = 12.0
    prof = [(0, 0), (.35, .2), (.7, .8), (.85, 2.0), (.85, 8.5), (.7, 10.4), (.35, 11.6), (.1, 12.0), (0, 12.0)]
    fus = lathe('fuselage', prof, (0, 0, 0), W, pl, 48)
    fus.rotation_euler = (0, math.pi / 2, 0); fus.location = (-L / 2, 0, 0)
    for k in range(34):
        sphere(f'window{k}', .07, (-L / 2 + 2.3 + k * .22, -.84, .22), mat('PlaneWin', 0x1b2630, .3, .05, coat=1), pl, 8, 6, (1, .3, 1.2))
        sphere(f'window_r{k}', .07, (-L / 2 + 2.3 + k * .22, .84, .22), mat('PlaneWin', 0x1b2630, .3, .05, coat=1), pl, 8, 6, (1, .3, 1.2))
    box('cheatline', (L * .75, 1.72, .08), (-.4, 0, -.05), B, pl)
    sphere('cockpit', .5, (-L / 2 + .65, 0, .2), mat('CockpitGlass', 0x1b2630, .3, .05, coat=1), pl, 24, 12, (1, 1.2, .5))
    for s in (-1, 1):
        wg = extrude_shape(f'wing{s}', [(0, 0), (1.6, 0), (3.5, s * 0) , (3.9, 0)], .1, W, pl)
        wing = mesh_obj(f'wing_m{s}', [(-1.0, s * .7, -.35), (1.2, s * .7, -.35), (2.4, s * 6.2, .15), (1.7, s * 6.2, .15)], [(0, 1, 2, 3)], mat('WingWhite', 0xe8e8e4, .2, .4, double=True), pl)
        bpy.data.objects.remove(wg)
        wing.modifiers.new('sol', 'SOLIDIFY').thickness = .12
        eng = cyl(f'engine{s}', .42, 1.5, (-.2, s * 2.4, -.65), W, pl, 32, rot=(0, math.pi / 2, 0))
        torus(f'engine_lip{s}', .4, .04, (-.2, s * 2.4, -.65), mat('EngineMetal', 0xb8bcc2, 1, .25), pl, 32, 8, rot=(0, math.pi / 2, 0))
        fan = bpy.data.objects.new(f'fan{s}', None); link(fan, pl); fan.location = (-.15, s * 2.4, -.65)
        for b in range(10): box(f'fan_blade{s}{b}', (.02, .07, .34), (0, 0, 0), mat('FanDark', 0x2b2d30, .6, .4), fan).rotation_euler = (b * 2 * math.pi / 10, .3, 0)
        clip(fan, 'fly', 'rotation_euler', [(0, (0, 0, 0)), (4, (40, 0, 0))], linear=True)
        hs = mesh_obj(f'stab{s}', [(L / 2 - 1.6, s * .3, .3), (L / 2 - .6, s * .3, .35), (L / 2 - .1, s * 2.2, .55), (L / 2 - .7, s * 2.2, .55)], [(0, 1, 2, 3)], mat('WingWhite', 0xe8e8e4, .2, .4, double=True), pl)
        hs.modifiers.new('sol', 'SOLIDIFY').thickness = .08
        sphere(f'nav{s}', .06, (2.05, s * 6.2, .18), M_glow('NavRed' if s < 0 else 'NavGreen', 0xff2010 if s < 0 else 0x20ff40, 8), pl, 8, 6)
    fin = mesh_obj('fin', [(L / 2 - 2.0, 0, .7), (L / 2 - .2, 0, .8), (L / 2, 0, 3.0), (L / 2 - .9, 0, 3.0)], [(0, 1, 2, 3)], B, pl)
    fin.modifiers.new('sol', 'SOLIDIFY').thickness = .1
    text('fin_logo', 'K', .8, (L / 2 - .6, -.07, 1.8), mat('LogoWhite', 0xffffff, 0, .4), pl, .01)
    gear = bpy.data.objects.new('gear', None); link(gear, pl)
    for x, y in ((-L / 2 + 1.6, 0), (.6, -.9), (.6, .9)):
        cyl(f'gear_strut{x}{y}', .05, .7, (x, y, -1.45), M_steel(), gear, 8)
        cyl(f'gear_wheel{x}{y}', .22, .2, (x, y - .1, -1.45), mat('Tire', 0x141416, 0, .8), gear, 20, rot=(math.pi / 2, 0, 0))
    clip(gear, 'fly', 'scale', [(0, (1, 1, 1)), (1.5, (1, 1, 1)), (2.5, (1, 1, 0)), (4, (1, 1, 0))])
    clip(pl, 'fly', 'location', [(0, (0, 0, 1.6)), (4, (0, 0, 3.0))])
    clip(pl, 'fly', 'rotation_euler', [(0, (0, 0, 0)), (1.5, (0, -.15, 0)), (4, (-.12, -.18, 0))])
    rest(0)

# ------------------------------------------------------------ bullet train, 2 cars ('move')
def bullet_train(rt):
    W = M_white(); Bl = mat('TrainBlue', 0x1f4a8a, .3, .35, coat=.6)
    box('track_bed', (30, 2.4, .2), (0, 0, .1), M_conc(), rt)
    for s in (-1, 1): box(f'rail{s}', (30, .07, .1), (0, s * .72, .25), M_steel(), rt)
    for k in range(40): box(f'sleeper{k}', (.25, 2.0, .08), (-15 + k * .75, 0, .22), M_conc(), rt)
    tr = bpy.data.objects.new('train', None); link(tr, rt)
    for c in range(2):
        x0 = -c * 9.2
        body = box(f'car{c}', (8.8 if c else 6.0, 2.0, 2.3), (x0 - (0 if c == 0 else 1.4) - (1.4 if c else 0) * 0, 0, 1.6), W, tr, bev=.25)
        if c == 0: body.location.x = 0
        else: body.location.x = -7.6
        cx = body.location.x; ln = body.dimensions.x
        box(f'stripe{c}', (ln - .2, 2.02, .22), (cx, 0, 1.05), Bl, tr)
        for k in range(int(ln / .9)):
            for s in (-1, 1): box(f'win{c}{k}{s}', (.6, .02, .45), (cx - ln / 2 + .7 + k * .9, s * 1.0, 1.95), mat('TrainWin', 0x1b2630, .3, .05, coat=1), tr)
        for wx in (cx - ln / 2 + 1.0, cx + ln / 2 - 1.0):
            for s in (-1, 1): cyl(f'wheel{c}{wx}{s}', .35, .1, (wx, s * .72, .55), M_steel(), tr, 20, rot=(math.pi / 2, 0, 0))
    nose = sphere('nose', 1.0, (3.0, 0, 1.6), W, tr, 48, 24, (4.0, 1.0, 1.15))
    boolean(nose, [box('nose_cut', (8, 3, 3), (-1.0, 0, 1.6), None, tr)])
    sphere('nose_glass', .75, (4.4, 0, 2.15), mat('TrainWin', 0x1b2630, .3, .05, coat=1), tr, 32, 16, (1.8, .9, .45))
    box('nose_stripe', (3.5, 2.01, .2), (4.4, 0, 1.05), Bl, tr)
    for s in (-1, 1): sphere(f'headlamp{s}', .1, (6.6, s * .35, 1.2), M_glow('TrainHead', 0xfff2c0, 10), tr, 12, 8, (1, 1.5, .6))
    tr.location = (-14, 0, 0)
    clip(tr, 'move', 'location', [(0, (-14, 0, 0)), (4, (14, 0, 0))])
    rest(2.0)

# ------------------------------------------------------------ graveyard / memento mori set
def grave_set(rt):
    G = mat('GraveGrass', 0xffffff, 0, .9, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=.6)
    g = box('ground', (6, 4, .1), (0, 0, -.05), G, rt); uv_box(g, 1.5)
    S = M_granite()
    rnd = random.Random(6)
    for k in range(5):
        x = -2.4 + k * 1.2; y = rnd.uniform(-.3, .5); h = rnd.uniform(.6, .95)
        st = extrude_shape(f'stone{k}', [(-.28, 0), (.28, 0), (.28, h - .2), (.2, h - .06), (0, h), (-.2, h - .06), (-.28, h - .2)], .12, S, rt, bev=.01)
        st.location = (x, y, 0); st.rotation_euler = (rnd.uniform(-.06, .06), rnd.uniform(-.08, .08), rnd.uniform(-.1, .1))
        text(f'rip{k}', 'R.I.P.', .09, (x, y - .065, h * .62), mat('Engraved', 0x3a3d42, 0, .6), rt, .002)
        box(f'mound{k}', (.6, .9, .1), (x, y + .6, .03), mat('Soil', 0xffffff, 0, .95, tex='dirt_col.jpg', ntex='dirt_nrm.jpg', nstr=.8), rt, bev=.04)
    cr = MB(); cr.box((.12, .12, 1.4), (2.6, .6, .7), 0); cr.box((.7, .12, .12), (2.6, .6, 1.05), 0); cr.done('cross', [S], rt)
    for k in range(6):
        x = rnd.uniform(-2.6, 2.6)
        cyl(f'flower_stem{k}', .006, .25, (x, -.5, 0), mat('Stem', 0x3a6a2a, 0, .6), rt, 6)
        sphere(f'flower{k}', .04, (x, -.5, .26), mat(f'Flower{k % 3}', (0xf2f2ee, 0xe8c030, 0xd03040)[k % 3], 0, .5), rt, 10, 6)
    tree = bpy.data.objects.new('dead_tree', None); link(tree, rt); tree.location = (-2.8, 1.4, 0)
    tube('trunk', [Vector((0, 0, 0)), Vector((.1, 0, .9)), Vector((-.05, 0, 1.8)), Vector((.15, 0, 2.4))], .1, M_dark_wood(), tree, 8)
    for k in range(5):
        a = k * 1.3; z = 1.0 + k * .3
        tube(f'branch{k}', [Vector((0, 0, z)), Vector((math.cos(a) * .5, math.sin(a) * .5, z + .35)), Vector((math.cos(a) * .8, math.sin(a) * .8, z + .4))], .03, M_dark_wood(), tree, 6)
    crow = bpy.data.objects.new('crow', None); link(crow, tree); crow.location = (math.cos(1.3) * .7, math.sin(1.3) * .7, 1.75)
    Bk = mat('CrowBlack', 0x101012, 0, .4, coat=.4)
    sphere('crow_body', .08, (0, 0, .06), Bk, crow, 16, 10, (1.5, .8, .9))
    sphere('crow_head', .05, (.11, 0, .12), Bk, crow, 12, 8)
    cyl('crow_beak', .015, .05, (.15, 0, .12), mat('Beak', 0x3a3028, 0, .3), crow, 8, r2=.001, rot=(0, math.pi / 2, 0))
    clip(crow, 'caw', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, -.3, .2)), (.6, (0, 0, 0)), (1.8, (0, 0, 0))])

ASSETS = {'ka_city_tower': city_tower, 'ka_palace_gate': palace_gate, 'ka_river_bridge': river_bridge,
          'ka_stone_pagoda': stone_pagoda, 'ka_ferris_wheel': ferris_wheel, 'ka_airliner': airliner,
          'ka_bullet_train': bullet_train, 'ka_grave_set': grave_set}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
