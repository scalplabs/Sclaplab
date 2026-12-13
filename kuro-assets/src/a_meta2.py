"""Batch 23: metaphor props 2 (growth, effort, goals, discovery) with motion for explainer shots.
run: python3 a_meta2.py [name ...]. Front faces -Y. Sizes in meters."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Matrix, noise

TEAL, MAG = 0x15aba4, 0xdb078f
def M_glow(name, col, s=6.0): return mat(name, col, 0, .4, emit=col, emit_s=s)
def M_paper(): return mat('PaperWhite', 0xf7f5ef, 0, .8, double=True)
def M_brass(): return mat('Brass', 0xc9a24a, 1, .28)
def M_wood(): return mat('Oak', 0xffffff, 0, .5, tex='wood_oak_col.jpg', rtex='wood_oak_rgh.jpg', ntex='wood_oak_nrm.jpg', nstr=.5)
def M_dark_wood(): return mat('DarkWood', 0xffffff, 0, .55, tex='wood_dark_col.jpg', rtex='wood_dark_rgh.jpg', ntex='wood_dark_nrm.jpg', nstr=.6)

def gear_shape(r_out, r_in, teeth, depth=.0):
    pts = []
    for k in range(teeth):
        a0 = k * 2 * math.pi / teeth
        for f, r in ((0, r_in), (.15, r_out), (.45, r_out), (.6, r_in)):
            a = a0 + f * 2 * math.pi / teeth
            pts.append((math.cos(a) * r, math.sin(a) * r))
    return pts

# ------------------------------------------------------------ paper plane (flies a loop)
def paper_plane(rt):
    P = M_paper()
    fl = bpy.data.objects.new('plane', None); link(fl, rt); fl.location = (0, 0, .4)
    vs = [(0, -.15, 0), (-.11, .12, .01), (-.012, .12, -.004), (0, .12, -.04), (.012, .12, -.004), (.11, .12, .01)]
    fs = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)]
    o = mesh_obj('paper', vs, fs, P, fl); solidify(o, .0008, 0); shade(o, False)
    tube('crease', [Vector((0, -.15, 0)), Vector((0, .12, -.04))], .0008, mat('Crease', 0xd8d4c8, 0, .8), fl, 4)
    keys, rk = [], []
    for j in range(9):
        t = j / 8; a = t * 2 * math.pi
        keys.append((t * 4, (math.sin(a) * .8, -math.cos(a) * .8 + .8, .4 + .15 * math.sin(a * 2))))
        rk.append((t * 4, (.15 * math.cos(a * 2), -.5 * math.cos(a), -a + math.pi / 2 * 0)))
    clip(fl, 'fly', 'location', keys)
    clip(fl, 'fly', 'rotation_euler', rk)
paper_plane.keep_origin = True

def paper_boat(rt):
    P = mat('PaperBoat', 0xf4efe2, 0, .8, double=True)
    vs = [(-.12, 0, .05), (.12, 0, .05), (-.08, 0, 0), (.08, 0, 0), (-.08, -.03, .05), (.08, -.03, .05), (-.08, .03, .05), (.08, .03, .05), (0, 0, .13)]
    fs = [(2, 3, 5, 4), (3, 2, 6, 7), (4, 5, 1, 0), (7, 6, 0, 1), (0, 4, 2), (1, 5, 3), (0, 6, 2), (1, 7, 3), (4, 5, 8), (7, 6, 8)]
    bt = bpy.data.objects.new('boat', None); link(bt, rt)
    o = mesh_obj('paper', vs, fs, P, bt); solidify(o, .0008, 0); shade(o, False)
    box('water', (.6, .4, .01), (0, 0, -.005), mat('WaterBlue', 0x4f9fc8, 0, .05, coat=1, ntex='water_nrm.jpg', nstr=.4), rt)
    clip(bt, 'bob', 'location', [(0, (0, 0, 0)), (1, (0, 0, .006)), (2, (0, 0, 0))])
    clip(bt, 'bob', 'rotation_euler', [(0, (.06, 0, 0)), (1, (-.06, .04, 0)), (2, (.06, 0, 0))])

# ------------------------------------------------------------ rocket (launch)
def rocket(rt):
    W = mat('RocketWhite', 0xf5f5f3, 0, .3, coat=.6); R = mat('RocketRed', 0xd93a2e, 0, .35, coat=.6); G = mat('Porthole', 0x6fd3e9, .2, .05, coat=1)
    rk = bpy.data.objects.new('rocket', None); link(rk, rt)
    lathe('body', [(0, 0), (.09, 0), (.12, .08), (.13, .3), (.11, .5), (.07, .62), (0, .7)], (0, 0, .12), W, rk, 48)
    lathe('nose', [(0, 0), (.072, 0), (.05, .06), (.02, .1), (0, .11)], (0, 0, .73), R, rk, 48)
    lathe('nozzle', [(.05, 0), (.08, -.06), (.075, -.07), (.045, -.01)], (0, 0, .12), mat('Nozzle', 0x55595f, .9, .3), rk, 32, close_top=False, close_bot=False)
    for k in range(3):
        a = k * 2 * math.pi / 3
        f = extrude_shape(f'fin{k}', [(0, 0), (.13, -.05), (.13, .05), (0, .2)], .014, R, rk)
        f.rotation_euler = (0, 0, a); f.location = (math.cos(a) * .1, math.sin(a) * .1, .14)
        f.rotation_euler = (0, 0, a - math.pi / 2)
    cyl('window_ring', .05, .02, (0, -.12, .5), mat('Chrome', 0xe8eaec, 1, .08), rk, 32, rot=(math.pi / 2, 0, 0))
    cyl('window', .04, .022, (0, -.121, .5), G, rk, 32, rot=(math.pi / 2, 0, 0))
    text('logo', 'KURO', .035, (0, -.128, .32), mat('LogoTeal', TEAL, 0, .4), rk, .001)
    # flame + smoke
    fl = bpy.data.objects.new('flame', None); link(fl, rk); fl.location = (0, 0, .06)
    lathe('flame_outer', [(0, 0), (.07, -.02), (.06, -.15), (.03, -.3), (0, -.38)], (0, 0, 0), mat('FlameOuter', 0xff6a1a, 0, .5, emit=0xff6a1a, emit_s=8, alpha=.85), fl, 24)
    lathe('flame_inner', [(0, 0), (.04, -.02), (.035, -.1), (0, -.22)], (0, 0, .005), M_glow('FlameCore', 0xfff0b0, 15), fl, 24)
    clip(fl, 'launch', 'scale', [(0, (0, 0, 0)), (.3, (1, 1, 1)), (.4, (1.1, 1.1, 1.3)), (.5, (1, 1, .9)), (.6, (1.1, 1.1, 1.3)), (.7, (1, 1, 1)), (3, (1, 1, 1.2))])
    clip(rk, 'launch', 'location', [(0, (0, 0, 0)), (.3, (0, 0, -.005)), (.8, (0, 0, .05)), (3, (0, 0, 3.0))])
    rnd = random.Random(3)
    sm = mat('SmokePuff', 0xeceae6, 0, .95)
    for k in range(10):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(.1, .4)
        p = crumple(f'smoke{k}', rnd.uniform(.08, .16), (math.cos(a) * r, math.sin(a) * r, .06), sm, rt, k, 2, .25)
        clip(p, 'launch', 'scale', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.0, (1, 1, .8)), (3, (1.5, 1.5, 1.1))])
    box('pad', (.6, .6, .04), (0, 0, .02), mat('LaunchPad', 0x55595f, .5, .5), rt, bev=.01)
    rest(0)

# ------------------------------------------------------------ hot air balloon
def hot_air_balloon(rt):
    rnd = random.Random(7)
    bl = bpy.data.objects.new('balloon', None); link(bl, rt)
    cols = [0xd93a2e, 0xf2c230, TEAL, 0xf5f5f3, MAG, 0x3d6fa8]
    n = 12
    for k in range(n):
        a0, a1 = k * 2 * math.pi / n, (k + 1) * 2 * math.pi / n
        prof = []
        bm = bmesh.new(); rows = 16
        grid = []
        for i in range(rows + 1):
            t = i / rows
            z = 1.1 + 1.7 * t
            r = (math.sin(min(1, t * 1.05) * math.pi * .92 + .25) * .9) if t < .97 else .1
            r = max(.18, r) * (1 - .55 * (1 - t) ** 3)
            row = []
            for j in range(4):
                a = a0 + (a1 - a0) * j / 3
                row.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)))
            grid.append(row)
        for i in range(rows):
            for j in range(3): bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
        o = from_bm(f'gore{k}', bm, mat(f'Gore{k % 6}', cols[k % 6], 0, .5, coat=.2, double=True), bl); shade(o)
    box('basket', (.4, .4, .3), (0, 0, .15), mat('Wicker', 0xb08a52, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=1.2), bl, bev=.02)
    torus('basket_rim', .28, .025, (0, 0, .3), mat('Leather', 0x6b3f1d, 0, .6), bl, 4, 8, rot=(0, 0, math.pi / 4))
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        tube(f'rope{k}', [Vector((math.cos(a) * .27, math.sin(a) * .27, .3)), Vector((math.cos(a) * .35, math.sin(a) * .35, 1.2))], .006, mat('Rope', 0xc9b48a, 0, .8), bl, 6)
    cyl('burner', .06, .1, (0, 0, .75), mat('BurnerSteel', 0x9aa0a6, 1, .3), bl, 20)
    fl = lathe('burner_flame', [(0, 0), (.05, .02), (.03, .15), (0, .25)], (0, 0, .85), M_glow('BurnerFlame', 0xffa040, 12), bl, 20)
    clip(fl, 'float', 'scale', [(0, (1, 1, 1)), (.5, (1.2, 1.2, 1.4)), (1, (1, 1, .8)), (1.5, (1.1, 1.1, 1.2)), (2, (1, 1, 1)), (4, (1, 1, 1)), (8, (1, 1, 1))])
    clip(bl, 'float', 'location', [(0, (0, 0, 0)), (4, (.15, 0, .35)), (8, (0, 0, 0))])
    clip(bl, 'float', 'rotation_euler', [(0, (0, 0, 0)), (4, (.03, -.02, .3)), (8, (0, 0, 0))])

# ------------------------------------------------------------ target + arrow (hit)
def target_arrow(rt):
    st = bpy.data.objects.new('target', None); link(st, rt); st.location = (0, .05, .95)
    cols = [0xf5f5f3, 0x1d1f22, 0x3d8fd6, 0xd93a2e, 0xf2c230]
    for k, c in enumerate(cols):
        r = .45 - k * .09
        cyl(f'ring{k}', r, .06 + k * .001, (0, 0, 0), mat(f'TargetRing{k}', c, 0, .6), st, 64, rot=(math.pi / 2, 0, 0)).location.y = -.0005 * k
    torus('target_rim', .45, .015, (0, .03, 0), mat('Straw', 0xc9a86a, 0, .9), st, 64, 8, rot=(math.pi / 2, 0, 0))
    W = M_dark_wood()
    for s in (-1, 1): tube(f'leg{s}', [Vector((s * .3, .25, 0)), Vector((s * .15, .1, 1.3))], .025, W, rt, 8)
    tube('leg_back', [Vector((0, .7, 0)), Vector((0, .12, 1.2))], .025, W, rt, 8)
    ar = bpy.data.objects.new('arrow', None); link(ar, rt)
    cyl('shaft', .006, .7, (0, 0, 0), W, ar, 10, rot=(-math.pi / 2, 0, 0))
    lathe('head', [(0, 0), (.015, 0), (0, .05)], (0, 0, 0), mat('ArrowSteel', 0xb8bcc2, 1, .25), ar, 16).rotation_euler = (math.pi / 2, 0, 0)
    for k in range(3):
        f = extrude_shape(f'fletch{k}', [(0, 0), (.03, .02), (.03, .1), (0, .12)], .001, mat('Fletch', MAG, 0, .6), ar)
        f.rotation_euler = (math.pi / 2, k * 2 * math.pi / 3, 0); f.location = (0, -.7 + .12, 0)
        f.rotation_euler = (-math.pi / 2, 0, k * 2 * math.pi / 3)
    hit = (0.03, .0, .97)
    clip(ar, 'hit', 'location', [(0, (hit[0] - .1, -3.0, hit[2] + .15)), (.35, (hit[0], -.04, hit[2])), (2, (hit[0], -.04, hit[2]))], linear=False)
    clip(ar, 'hit', 'rotation_euler', [(0, (.05, 0, 0)), (.35, (0, 0, 0)), (.42, (.03, .02, 0)), (.5, (-.02, -.01, 0)), (.6, (0, 0, 0)), (2, (0, 0, 0))])
    rest(2)

# ------------------------------------------------------------ interlocking gears
def gears(rt):
    specs = [((0, 0), .3, 24, 0x9aa0a6, 1), ((.47, .0), .2, 16, 0xc9a24a, -1), ((-.1, .44), .18, 14, TEAL, -1), ((.64, .3), .12, 10, 0xd93a2e, 1)]
    for k, ((x, z), r, n, col, d) in enumerate(specs):
        pv = bpy.data.objects.new(f'gear{k}', None); link(pv, rt); pv.location = (x, 0, z + .5)
        g = extrude_shape(f'gear{k}_body', gear_shape(r, r * .86, n), .05, mat(f'Gear{k}', col, .9 if k < 2 else .1, .3), pv)
        hole = cyl(f'hole{k}', r * .2, .2, (0, .1, 0), None, None, 24, rot=(math.pi / 2, 0, 0))
        cut = [hole] + [cyl(f'win{k}_{j}', r * .17, .2, (math.cos(j * math.pi / 2 + .4) * r * .52, .1, math.sin(j * math.pi / 2 + .4) * r * .52), None, None, 24, rot=(math.pi / 2, 0, 0)) for j in range(4)]
        boolean(g, cut, 'DIFFERENCE'); bevel(g, .003, 2)
        cyl(f'axle{k}', r * .19, .09, (0, .045, 0), mat('Axle', 0x55595f, 1, .3), pv, 24, rot=(math.pi / 2, 0, 0))
        clip(pv, 'turn', 'rotation_euler', [(0, (0, 0, 0)), (8, (0, d * 2 * math.pi * 24 / n / 3, 0))], linear=True)
    box('backplate', (1.3, .02, 1.2), (.25, .08, .7), mat('Backplate', 0x2b2d31, .2, .6), rt)
    box('stand', (.5, .3, .05), (.25, .05, .025), mat('Backplate', 0x2b2d31, .2, .6), rt)

# ------------------------------------------------------------ domino row (topple)
def domino_row(rt):
    cols = [0xf5f5f3]
    n = 16
    for k in range(n):
        pv = bpy.data.objects.new(f'domino{k}', None); link(pv, rt); pv.location = (0, -.6 + k * .08, 0)
        m = mat('DominoWhite', 0xf5f5f3, 0, .25, coat=.6) if k < n - 1 else mat('DominoTeal', TEAL, 0, .3, coat=.6)
        box(f'tile{k}', (.1, .02, .2), (0, .01, .1), m, pv, bev=.006)
        for j in range(3): cyl(f'pip{k}_{j}', .008, .002, (-.025 + j * .025, -.0005, .06 + (j % 2) * .07), mat('Pip', 0x1d1f22, 0, .5), pv, 12, rot=(math.pi / 2, 0, 0))
        t0 = .25 + k * .12
        ang = -1.3 if k < n - 1 else -1.57
        clip(pv, 'topple', 'rotation_euler', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .18, (ang, 0, 0)), (t0 + .24, (ang * .95, 0, 0)), (4, (ang * .95, 0, 0))])
    box('table_strip', (.4, 1.6, .02), (0, .0, -.01), M_wood(), rt)
    rest(0)

# ------------------------------------------------------------ seed -> sprout -> plant (grow)
def sprout_growth(rt):
    P = mat('PotTerracotta', 0xc06a3a, 0, .7, ntex='stucco_sand_nrm.jpg', nstr=.4)
    lathe('pot', [(0, 0), (.06, 0), (.08, .11), (.09, .115), (.09, .13), (.075, .13), (.065, .02), (0, .02)], (0, 0, 0), P, rt, 48)
    cyl('soil', .074, .01, (0, 0, .11), mat('Soil', 0x4a3424, 0, .95, ntex='dirt_nrm.jpg', nstr=1), rt, 40)
    G = mat('SproutGreen', 0x6fb03a, 0, .5, double=True)
    stem = bpy.data.objects.new('stem', None); link(stem, rt); stem.location = (0, 0, .118)
    tube('stem_tube', bezier_pts([Vector((0, 0, 0)), Vector((.01, 0, .05)), Vector((-.01, 0, .1)), Vector((0, 0, .15))], 12), .004, G, stem, 8)
    for k, (z, rz, s) in enumerate(((.15, 0, 1), (.15, math.pi, 1), (.09, math.pi / 2, .7), (.06, -math.pi / 2, .55))):
        lf = bpy.data.objects.new(f'leaf{k}', None); link(lf, stem); lf.location = (0, 0, z); lf.rotation_euler = (0, 0, rz)
        o = extrude_shape(f'leaf{k}_blade', [(0, 0), (.02, .012), (.045, .015), (.065, .006), (.07, 0), (.065, -.004), (.045, -.01), (.02, -.008)], .001, G, lf)
        o.rotation_euler = (math.pi / 2 - .4, 0, 0); o.scale = (s, s, s); shade(o)
        t0 = .8 + k * .4
        clip(lf, 'grow', 'scale', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .8, (1, 1, 1)), (4, (1, 1, 1))])
    clip(stem, 'grow', 'scale', [(0, (.3, .3, 0)), (.3, (.5, .5, .1)), (2.5, (1, 1, 1)), (4, (1, 1, 1))])
    sphere('seed_shell', .008, (.02, .01, .118), mat('SeedShell', 0x8a6a3a, 0, .6), rt, 12, 8, (1, .7, .5))
    rest(4)

# ------------------------------------------------------------ treasure chest (opens, glow inside)
def treasure_chest(rt):
    Wd = M_dark_wood(); B = M_brass()
    box('base', (.6, .38, .3), (0, 0, .15), Wd, rt, bev=.01)
    for x in (-.28, .28): box(f'band{x}', (.03, .4, .32), (x, 0, .15), B, rt)
    box('lock_plate', (.08, .02, .1), (0, -.2, .27), B, rt, bev=.004)
    box('keyhole', (.012, .005, .03), (0, -.211, .26), mat('Keyhole', 0x111111, 0, .5), rt)
    hg = bpy.data.objects.new('lid', None); link(hg, rt); hg.location = (0, .19, .3)
    lid = cyl('lid_shell', .19, .6, (-.3, -.19, 0), Wd, hg, 32, rot=(0, math.pi / 2, 0))
    boolean(lid, [box('lid_cut', (.8, .5, .3), (0, 0, .15))], 'DIFFERENCE')
    lid.scale = (.55, 1, 1); uv_box(lid, .5)
    for x in (-.28, .28):
        b = torus(f'lid_band{x}', .195, .012, (x, -.19, 0), B, hg, 32, 8, rot=(0, math.pi / 2, 0), arc=math.pi, a0=math.pi / 2)
        b.scale = (.55, 1, 1)
    # coins and a glow inside
    rnd = random.Random(2)
    for k in range(40):
        cyl(f'coin{k}', .02, .004, (rnd.uniform(-.25, .25), rnd.uniform(-.15, .15), .27 + rnd.uniform(0, .04)), M_brass(), rt, 16, rot=(rnd.uniform(-.4, .4), rnd.uniform(-.4, .4), 0))
    for k, c in enumerate((0xd93a2e, 0x3d8fd6, 0x2ee6a6)):
        sphere(f'gem{k}', .025, (-.1 + k * .1, rnd.uniform(-.05, .05), .31), mat(f'Gem{k}', c, 0, .02, transm=.8, ior=2.0, coat=1), rt, 8, 6)
    gl = sphere('inner_glow', .12, (0, 0, .3), mat('ChestGlow', 0xffd86a, 0, 1, emit=0xffd86a, emit_s=2, tex='glow_round.png', tex_alpha=True, double=True), rt, 24, 12, (2.0, 1.2, .5))
    clip(hg, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.0, (-1.9, 0, 0)), (1.2, (-1.8, 0, 0))])
    clip(gl, 'open', 'scale', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.2, (1, 1, 1))])
    rest(0)

# ------------------------------------------------------------ magnifying glass + telescope
def magnifying_glass(rt):
    g = bpy.data.objects.new('magnifier', None); link(g, rt); g.location = (0, 0, .02); g.rotation_euler = (0, 0, .4)
    torus('rim', .075, .008, (0, 0, 0), M_brass(), g, 64, 12)
    cyl('lens', .072, .006, (0, 0, -.003), mat('LensGlass', 0xf2f8fb, 0, .01, transm=1, ior=1.5), g, 64)
    tube('neck', [Vector((.083, 0, 0)), Vector((.11, 0, 0))], .008, M_brass(), g, 12)
    lathe('handle', [(0, 0), (.013, 0), (.016, .03), (.014, .1), (.011, .12), (0, .12)], (.11, 0, 0), M_dark_wood(), g, 24).rotation_euler = (0, math.pi / 2, 0)
    clip(g, 'scan', 'location', [(0, (0, 0, .02)), (1.5, (.08, .04, .03)), (3, (-.05, .06, .02)), (4.5, (0, 0, .02))])

def telescope(rt):
    B = M_brass(); Wd = M_dark_wood()
    for k in range(3):
        a = k * 2 * math.pi / 3 + math.pi / 2
        tube(f'leg{k}', [Vector((0, 0, 1.0)), Vector((math.cos(a) * .45, math.sin(a) * .45, 0))], .018, Wd, rt, 8)
        sphere(f'foot{k}', .02, (math.cos(a) * .45, math.sin(a) * .45, .01), B, rt, 10, 6)
    cyl('mount', .04, .06, (0, 0, 1.0), B, rt, 24)
    ax = bpy.data.objects.new('tube_pivot', None); link(ax, rt); ax.location = (0, 0, 1.08); ax.rotation_euler = (.45, 0, 0)
    for k, (r, L, y) in enumerate(((.06, .55, -.1), (.048, .3, -.5), (.038, .2, -.72))):
        c = cyl(f'tube{k}', r, L, (0, y + L / 2, 0), B if k else mat('TubeBlue', 0x1f3a5a, .3, .3, coat=.6), ax, 40, rot=(math.pi / 2, 0, 0))
        torus(f'ring{k}', r, .006, (0, y + L / 2, 0), B, ax, 40, 8, rot=(math.pi / 2, 0, 0))
    cyl('objective', .058, .01, (0, .18, 0), mat('Objective', 0x203040, .3, .02, coat=1), ax, 40, rot=(math.pi / 2, 0, 0))
    clip(ax, 'look', 'rotation_euler', [(0, (.45, 0, 0)), (3, (.6, 0, .5)), (6, (.45, 0, 0))])

# ------------------------------------------------------------ puzzle cube (top layer twists)
def puzzle_cube(rt):
    cols = {'+z': 0xf5f5f3, '-z': 0xf2c230, '+x': 0xd93a2e, '-x': 0xf07a2a, '+y': 0x2ee66a, '-y': 0x3d6fd6}
    s = .057; g = .002
    body = mat('CubeBody', 0x111214, 0, .4)
    top = bpy.data.objects.new('top_layer', None); link(top, rt); top.location = (0, 0, s * 1.5 + .0)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for k in (-1, 0, 1):
                par = top if k == 1 else rt
                c = (i * s, j * s, (k + 1.5) * s - (top.location.z if k == 1 else 0))
                box(f'cubie{i}{j}{k}', (s - g, s - g, s - g), c, body, par, bev=.006)
                for ax, sgn, key in ((0, i, 'x'), (1, j, 'y'), (2, k, 'z')):
                    if sgn == 0: continue
                    off = [0, 0, 0]; off[ax] = sgn * (s / 2 - g / 2 + .0005)
                    sz = [s * .84] * 3; sz[ax] = .002
                    box(f'sticker{i}{j}{k}{key}', tuple(sz), (c[0] + off[0], c[1] + off[1], c[2] + off[2]), mat(f'Sticker{key}{"+" if sgn > 0 else "-"}', cols[('+' if sgn > 0 else '-') + key], 0, .3, coat=.4), par, bev=.004)
    clip(top, 'twist', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.8, (0, 0, math.pi / 2)), (1.1, (0, 0, math.pi / 2)), (1.6, (0, 0, math.pi)), (2, (0, 0, math.pi))])

# ------------------------------------------------------------ summit with a waving flag
def summit_flag(rt):
    rnd = random.Random(4)
    S = mat('MountainRock', 0x6f6a64, 0, .9, ntex='concrete_nrm.jpg', nstr=2.0)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=1.4, radius2=0.02, depth=1.6)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
    for v in bm.verts:
        n = noise.noise(v.co * 1.6) * .18 + noise.noise(v.co * 4) * .06
        r = Vector((v.co.x, v.co.y, 0)).length
        if r > .01: v.co.x *= 1 + n; v.co.y *= 1 + n
        v.co.z += .8 + noise.noise(v.co * 2 + Vector((5, 0, 0))) * .05 * min(1, r)
    mt = from_bm('mountain', bm, S, rt); shade(mt, True, 50); uv_box(mt, 1.0)
    snow = mat('SnowCap', 0xf7f9fc, 0, .6)
    cap = lathe('snow_cap', [(0, 1.62), (.25, 1.45), (.42, 1.3), (.3, 1.28), (0, 1.4)], (0, 0, 0), snow, rt, 48)
    for v in cap.data.vertices: v.co += Vector((noise.noise(v.co * 5), noise.noise(v.co * 5 + Vector((2, 0, 0))), 0)) * .04
    cyl('flag_pole', .01, .6, (0, 0, 1.55), mat('PoleSteel', 0xd0d4d8, 1, .3), rt, 12)
    sphere('pole_top', .016, (0, 0, 2.16), mat('Brass', 0xc9a24a, 1, .28), rt, 12, 8)
    fl = bpy.data.objects.new('flag', None); link(fl, rt); fl.location = (.01, 0, 2.0)
    F = mat('FlagTeal', TEAL, 0, .7, double=True)
    vs, fs = [], []
    nx, nz = 12, 6
    for j in range(nz + 1):
        for i in range(nx + 1): vs.append((i / nx * .45, 0, j / nz * .28 - .14))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i; fs.append((a, a + 1, a + nx + 2, a + nx + 1))
    f = mesh_obj('flag_cloth', vs, fs, F, fl, smooth=True)
    # wave is driven by two shape keys mixed by rotation of a helper is not glTF-safe, so animate a sway + bend via
    # three sub-panels would be crude; instead give the cloth a baked wave and flap the whole flag.
    for v in f.data.vertices: v.co.y = .035 * math.sin(v.co.x * 15) * (v.co.x / .45)
    text('flag_txt', 'K', .14, (.22, -.006, -.055), mat('FlagInk', 0xffffff, 0, .5), fl, .001)
    clip(fl, 'wave', 'rotation_euler', [(0, (0, 0, -.15)), (.5, (.03, 0, .15)), (1, (0, 0, -.15))])
    clip(fl, 'wave', 'scale', [(0, (1, 1, 1)), (.5, (.94, 1, 1)), (1, (1, 1, 1))])

ASSETS = {'ka_paper_plane': paper_plane, 'ka_paper_boat': paper_boat, 'ka_rocket': rocket, 'ka_hot_air_balloon': hot_air_balloon,
          'ka_target_arrow': target_arrow, 'ka_gears': gears, 'ka_domino_row': domino_row, 'ka_sprout_growth': sprout_growth,
          'ka_treasure_chest': treasure_chest, 'ka_magnifying_glass': magnifying_glass, 'ka_telescope': telescope,
          'ka_puzzle_cube': puzzle_cube, 'ka_summit_flag': summit_flag}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
