"""Batch 28: philosophy thought-experiment props for KURO explainers.
Sisyphus, trolley problem, ship of Theseus, Schrodinger's box, brain in a vat, panopticon, hemlock cup,
Zeno's tortoise, Occam's razor, ring of Gyges, Chinese room, owl of Minerva.  run: python3 a_philo.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, noise as nz
from a_meta2 import M_glow, M_paper, M_brass, M_wood, M_dark_wood
from a_buildings import T, M_conc

TEAL, MAG = 0x15aba4, 0xdb078f
def M_marble(): return mat('MarbleWhite', 0xffffff, 0, .25, tex='marble_white_col.jpg', rtex='marble_white_rgh.jpg', coat=.3)
def M_bronze(): return mat('Bronze', 0x8a5a2a, 1, .35)
def M_rock(): return mat('RockGray', 0x8d8780, 0, .85, ntex='concrete_nrm.jpg', nstr=.8)

def rock(name, r, loc, m, parent, seed=0, amt=.25, sub=4):
    return crumple(name, r, loc, m, parent, seed=seed, sub=sub, amt=amt)

# ------------------------------------------------------------ Sisyphus: boulder rolling up a slope (push / roll_back)
def sisyphus(rt):
    R = M_rock()
    L, H = 4.0, 1.6
    ang = math.atan2(H, L)
    # wedge-shaped hill
    hill = extrude_shape('hill', [(-L / 2, 0), (L / 2, 0), (L / 2, H), (L / 2 - .4, H)], 1.6, mat('HillDirt', 0xffffff, 0, .9, tex='dirt_col.jpg', ntex='dirt_nrm.jpg', nstr=.8), rt)
    hill.rotation_euler = (0, 0, 0); uv_box(hill, 1.2)
    for k in range(9):
        rnd = random.Random(k); u = rnd.uniform(-L / 2 + .2, L / 2 - .4)
        rock(f'pebble{k}', rnd.uniform(.04, .1), (u, rnd.uniform(-.7, .7), (u + L / 2) * H / L + .02), R, rt, seed=k, amt=.3, sub=2)
    # boulder rides on a pivot that follows the slope; it rolls as it climbs
    pv = bpy.data.objects.new('boulder', None); link(pv, rt)
    rb = .35
    rock('boulder_rock', rb, (0, 0, 0), mat('BoulderGray', 0x9a948c, 0, .8, ntex='stone_gray_nrm.jpg', nstr=1.0), pv, seed=3, amt=.18)
    def P(u):   # position along slope, u in -L/2..L/2-.5
        z = (u + L / 2) * H / L
        return (u - math.sin(ang) * rb, 0, z + math.cos(ang) * rb)
    keys_l, keys_r = [], []
    for i in range(9):
        t = i * .5; u = -L / 2 + .4 + (L - 1.2) * (i / 8) ** 1.1
        keys_l.append((t, P(u))); keys_r.append((t, (0, (u + L / 2) / rb, 0)))
    clip(pv, 'push', 'location', keys_l); clip(pv, 'push', 'rotation_euler', keys_r)
    back_l, back_r = [], []
    for i in range(7):
        t = i * .25; u = -L / 2 + .4 + (L - 1.2) * (1 - (i / 6) ** 1.6)
        back_l.append((t, P(u))); back_r.append((t, (0, (u + L / 2) / rb, 0)))
    clip(pv, 'roll_back', 'location', back_l); clip(pv, 'roll_back', 'rotation_euler', back_r)
    rest(2.0)

# ------------------------------------------------------------ trolley problem: fork in the tracks, lever, trolley ('switch', 'roll')
def trolley_problem(rt):
    S = mat('RailSteel', 0x8a8e94, 1, .35); Wd = M_dark_wood()
    box('ground', (6.5, 3.2, .06), (0, 0, -.03), mat('Gravel', 0xffffff, 0, .9, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg', nstr=.6), rt)
    def track(name, pts):
        g = 1.0
        for k in range(len(pts) - 1):
            a, b = Vector(pts[k]), Vector(pts[k + 1]); d = (b - a); n = Vector((-d.y, d.x, 0)).normalized()
            for s in (-1, 1): tube(f'{name}_rail{k}{s}', [a + n * g / 2 * s + Vector((0, 0, .1)), b + n * g / 2 * s + Vector((0, 0, .1))], .025, S, rt, 8)
            steps = max(1, int(d.length / .45))
            for i in range(steps):
                c = a.lerp(b, (i + .5) / steps)
                tie = box(f'{name}_tie{k}_{i}', (.16, 1.35, .07), (c.x, c.y, .035), Wd, rt)
                tie.rotation_euler = (0, 0, math.atan2(d.y, d.x))
    track('main', [(-3.1, 0, 0), (-.6, 0, 0)])
    track('left', [(-.6, 0, 0), (.6, .55, 0), (3.1, .95, 0)])
    track('right', [(-.6, 0, 0), (.6, -.55, 0), (3.1, -.95, 0)])
    # lever
    box('lever_base', (.3, .3, .2), (-.9, -1.3, .1), mat('LeverBase', 0x5a5e64, .7, .4), rt, bev=.02)
    lv = bpy.data.objects.new('lever', None); link(lv, rt); lv.location = (-.9, -1.3, .2); lv.rotation_euler = (0, .5, 0)
    cyl('lever_rod', .02, .9, (0, 0, 0), S, lv, 12)
    sphere('lever_knob', .06, (0, 0, .92), mat('LeverRed', 0xd0201a, 0, .35, coat=.6), lv, 20, 12)
    clip(lv, 'switch', 'rotation_euler', [(0, (0, .5, 0)), (.6, (0, -.5, 0))])
    # trolley
    tr = bpy.data.objects.new('trolley', None); link(tr, rt); tr.location = (-2.6, 0, .13)
    box('trolley_body', (1.3, .9, .6), (0, 0, .5), mat('TrolleyYellow', 0xe8b020, .3, .4, coat=.5), tr, bev=.04)
    box('trolley_roof', (1.4, 1.0, .06), (0, 0, .84), mat('TrolleyRoof', 0x2b2d30, .3, .4), tr, bev=.02)
    for x in (-.4, 0, .4): box(f'trolley_win{x}', (.3, .92, .22), (x, 0, .62), mat('TrolleyGlass', 0x34424e, .3, .06, coat=1), tr)
    for x in (-.4, .4):
        for y in (-.5, .5): cyl(f'wheel{x}{y}', .12, .06, (x, y, .12), S, tr, 24, rot=(math.pi / 2, 0, 0))
    sphere('headlight', .06, (.66, 0, .45), M_glow('Headlight', 0xfff2c0, 8), tr, 16, 10)
    clip(tr, 'roll', 'location', [(0, (-2.6, 0, .13)), (1.2, (-.8, 0, .13)), (2.0, (.6, -.55, .13)), (3.0, (2.4, -.85, .13))])
    clip(tr, 'roll', 'rotation_euler', [(0, (0, 0, 0)), (1.2, (0, 0, 0)), (1.6, (0, 0, -.42)), (2.2, (0, 0, -.2)), (3.0, (0, 0, -.15))])
    # five + one figures as simple pawns on the two branches
    pawn = mat('PawnGray', 0xd8d4cc, 0, .5)
    for k in range(5): lathe(f'pawn_r{k}', [(0, 0), (.1, 0), (.1, .04), (.05, .1), (.06, .3), (0, .35)], (2.3 + k * .1, -.85 - (k % 2) * .25, 0), pawn, rt, 24); sphere(f'pawn_r_head{k}', .07, (2.3 + k * .1, -.85 - (k % 2) * .25, .4), pawn, rt, 16, 10)
    lathe('pawn_l', [(0, 0), (.1, 0), (.1, .04), (.05, .1), (.06, .3), (0, .35)], (2.5, .9, 0), pawn, rt, 24); sphere('pawn_l_head', .07, (2.5, .9, .4), pawn, rt, 16, 10)
    rest(0)

# ------------------------------------------------------------ ship of Theseus: Greek ship whose planks swap ('replace')
def ship_of_theseus(rt):
    Wd = M_wood(); Nw = mat('NewPlank', 0xe8d4a8, 0, .5, tex='wood_pine_col.jpg', ntex='wood_pine_nrm.jpg', nstr=.4)
    Old = mat('OldPlank', 0x9a9088, 0, .75, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.7)
    L = 3.2
    rnd = random.Random(2)
    planks = []
    for row in range(6):
        z = .15 + row * .14
        for seg in range(6):
            x0 = -L / 2 + seg * L / 6; x1 = x0 + L / 6
            for s in (-1, 1):
                def hw(x, z=z): return (.15 + .45 * (1 - (2 * x / L) ** 2)) * (.55 + .45 * (z / .9))
                pts = []
                for i in range(5):
                    x = x0 + (x1 - x0) * i / 4
                    pts.append(Vector((x, s * hw(x), z + .06 * (2 * x / L) ** 4 * 2)))
                pv = bpy.data.objects.new(f'plank{row}_{seg}_{s}', None); link(pv, rt)
                ob = tube(f'plank_old{row}_{seg}_{s}', pts, .065, Old, pv, 4)
                ob.scale = (1, .25, 1)
                nb = tube(f'plank_new{row}_{seg}_{s}', pts, .065, Nw, pv, 4)
                nb.scale = (1, .25, 1)
                planks.append((ob, nb))
    # swap old -> new one by one over 6 s (old shrinks away as the new grows in)
    rnd.shuffle(planks)
    for i, (ob, nb) in enumerate(planks):
        t = .2 + i * 5.6 / len(planks)
        clip(ob, 'replace', 'scale', [(0, (1, .25, 1)), (t, (1, .25, 1)), (t + .1, (0, 0, 0)), (6, (0, 0, 0))])
        clip(nb, 'replace', 'scale', [(0, (0, 0, 0)), (t, (0, 0, 0)), (t + .12, (1, .25, 1)), (6, (1, .25, 1))])
    # keel, prow ram, stern curl, mast, sail
    tube('keel', [Vector((-L / 2 - .1, 0, .3)), Vector((-L / 2 + .3, 0, .08)), Vector((L / 2 - .3, 0, .08)), Vector((L / 2 + .25, 0, .2))], .05, M_dark_wood(), rt, 8)
    cyl('ram', .05, .4, (L / 2 + .1, 0, .12), M_bronze(), rt, 16, r2=.02, rot=(0, math.pi / 2, 0))
    tube('stern_curl', [Vector((-L / 2, 0, .9)) + Vector((-.15 * math.sin(a), 0, .25 * math.cos(a) * -1 + .25)) for a in [i * .4 for i in range(10)]], .04, M_dark_wood(), rt, 8)
    cyl('mast', .04, 2.2, (0, 0, .2), M_dark_wood(), rt, 12)
    cyl('yard', .025, 1.6, (-.8, 0, 2.1), M_dark_wood(), rt, 10, rot=(0, math.pi / 2, 0))
    sail = mesh_obj('sail', [(-.75, 0, .95), (.75, 0, .95), (.75, 0, 2.08), (-.75, 0, 2.08)], [(0, 1, 2, 3)], mat('Sail', 0xf2e6cc, 0, .8, double=True), rt)
    for k in range(5): box(f'sail_stripe{k}', (.08, .005, 1.1), (-.6 + k * .3, .003, 1.5), mat('SailStripe', 0xb03020, 0, .8), rt)
    sphere('eye_l', .05, (L / 2 - .05, .28, .55), mat('EyeWhite', 0xf2f2ef, 0, .4), rt, 16, 10); sphere('eye_r', .05, (L / 2 - .05, -.28, .55), mat('EyeWhite', 0xf2f2ef, 0, .4), rt, 16, 10)
    for k in range(5):
        x = -1.0 + k * .5
        for s in (-1, 1): cyl(f'oar{k}{s}', .015, 1.1, (x, s * .45, .55), M_wood(), rt, 8, rot=(s * 2.2, 0, 0))
    rest(3.0)

# ------------------------------------------------------------ Schrodinger's box ('open': lid lifts, light + '?' glow)
def schrodinger_box(rt):
    Cb = mat('Cardboard', 0xc49a6a, 0, .8)
    s = .45
    box('box_body', (s, s, s * .8), (0, 0, s * .4), Cb, rt, bev=.004)
    text('box_label', 'FRAGILE', .045, (0, -s / 2 - .002, s * .55), mat('Ink', 0x1b1d21, 0, .6), rt, .0005)
    box('tape', (s + .004, .06, .004), (0, 0, s * .8 + .001), mat('Tape', 0xd8c090, 0, .3, coat=.6), rt)
    for k, sx in enumerate((-1, 1)):
        hg = bpy.data.objects.new(f'flap{k}', None); link(hg, rt); hg.location = (sx * s / 2, 0, s * .8)
        box(f'flap_board{k}', (s / 2, s, .006), (-sx * s / 4, 0, .003), Cb, hg)
        clip(hg, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.2, (0, sx * 2.2, 0)), (2.0, (0, sx * 2.0, 0))])
    q = bpy.data.objects.new('question', None); link(q, rt); q.location = (0, 0, s * .6)
    text('q_mark', '?', .28, (0, 0, 0), M_glow('QuestionGlow', 0xffe08a, 5), q, .04)
    gl = sphere('inner_glow', .18, (0, 0, s * .8), mat('BoxGlow', 0xffe08a, 0, 1, emit=0xffe08a, emit_s=2, tex='glow_round.png', tex_alpha=True, double=True), rt, 20, 10, (1, 1, .4))
    clip(q, 'open', 'location', [(0, (0, 0, s * .6)), (.8, (0, 0, s * .6)), (1.6, (0, 0, s * 1.25)), (2.0, (0, 0, s * 1.2))])
    clip(q, 'open', 'scale', [(0, (0, 0, 0)), (.8, (0, 0, 0)), (1.4, (1.2, 1.2, 1.2)), (2.0, (1, 1, 1))])
    clip(gl, 'open', 'scale', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.2, (1.4, 1.4, 1.4)), (2.0, (1, 1, 1))])
    rest(2.0)

# ------------------------------------------------------------ brain in a vat ('bubble')
def brain_in_vat(rt):
    Gl = mat('VatGlass', 0xeaf6fa, 0, .02, transm=.95, ior=1.45)
    Lq = mat('VatLiquid', 0xbff2ea, 0, .05, transm=.95, ior=1.2, alpha=.5, emit=0x2ad0b0, emit_s=.15)
    St = mat('VatSteel', 0x9aa0a6, 1, .3)
    lathe('base', [(0, 0), (.26, 0), (.26, .12), (.22, .14), (0, .14)], (0, 0, 0), St, rt, 64)
    lathe('glass', [(.2, .14), (.2, .74), (.19, .75), (.19, .15)], (0, 0, 0), Gl, rt, 64, close_top=False, close_bot=False)
    cyl('liquid', .188, .52, (0, 0, .15), Lq, rt, 64)
    lathe('cap', [(0, .74), (.22, .74), (.22, .8), (.12, .84), (0, .84)], (0, 0, 0), St, rt, 64)
    for k in range(6): box(f'base_led{k}', (.02, .005, .02), (-.1 + k * .04, -.258, .07), M_glow(f'VatLed{k % 3}', (0x2ee67a, 0xffaa33, 0x3dd2ff)[k % 3], 6), rt)
    # brain (two lobes with noisy folds)
    br = bpy.data.objects.new('brain', None); link(br, rt); br.location = (0, 0, .42)
    P = mat('BrainPink', 0xe8a0a8, 0, .45, coat=.4)
    for sx in (-1, 1):
        h = sphere(f'lobe{sx}', .085, (sx * .044, 0, 0), P, br, 64, 32, (.5, 1.0, .72))
        me = h.data
        for v in me.vertices:
            n = nz.noise(v.co * 40 + Vector((sx * 3, 0, 0)))
            v.co += v.normal * (abs(n) * -.006)
    cyl('stem', .015, .08, (0, .02, -.1), P, br, 16)
    for k in range(5):
        a = k * 1.25
        tube(f'wire{k}', [Vector((math.cos(a) * .05, math.sin(a) * .05, .48)), Vector((math.cos(a) * .1, math.sin(a) * .1, .62)), Vector((math.cos(a) * .08, math.sin(a) * .08, .8))], .004, mat(f'Wire{k % 3}', (0xd0201a, 0x2e6be6, 0xf2c230)[k % 3], 0, .5), rt, 6)
        sphere(f'electrode{k}', .008, (math.cos(a) * .05, math.sin(a) * .05, .48), St, rt, 10, 6)
    clip(br, 'bubble', 'location', [(0, (0, 0, .42)), (1.5, (0, 0, .44)), (3, (0, 0, .42))])
    clip(br, 'bubble', 'rotation_euler', [(0, (0, 0, -.1)), (1.5, (0, 0, .1)), (3, (0, 0, -.1))])
    rnd = random.Random(1)
    for k in range(10):
        x, y = rnd.uniform(-.13, .13), rnd.uniform(-.13, .13); t0 = rnd.uniform(0, 1.5)
        b = sphere(f'bubble{k}', rnd.uniform(.006, .014), (x, y, .17), mat('Bubble', 0xffffff, 0, .02, transm=.9), rt, 10, 6)
        clip(b, 'bubble', 'location', [(0, (x, y, .17)), (t0, (x, y, .17)), (t0 + 1.4, (x + .01, y, .65)), (3, (x, y, .17))])

# ------------------------------------------------------------ panopticon (Bentham / Foucault): ring of cells, central tower, sweeping light
def panopticon(rt):
    W = mat('PrisonStone', 0xffffff, 0, .85, tex='stone_gray_col.jpg', ntex='stone_gray_nrm.jpg', nstr=.7)
    R, n, floors = 2.4, 20, 3
    box('ground', (6, 6, .06), (0, 0, -.03), M_conc(), rt)
    mb = MB()
    for f in range(floors):
        z0 = f * .7
        for k in range(n):
            a = 2 * math.pi * k / n
            if k in (0, 1) and f < floors: pass
            c, s = math.cos(a), math.sin(a)
            if -.2 < a < 1.3: continue     # cut-away wedge facing the camera
            # back wall of the cell + side walls + floor
            mb.box((.75, .1, .7), (c * (R + .4), s * (R + .4), z0 + .35), 0, rz=a + math.pi / 2)
            mb.box((.06, .8, .7), (math.cos(a + math.pi / n) * R + math.cos(a + math.pi / n) * 0, math.sin(a + math.pi / n) * R, z0 + .35), 0, rz=a + math.pi / n)
            mb.box((.8, .8, .06), (c * R, s * R, z0 + .03), 0, rz=a + math.pi / 2)
            for b in range(5):   # bars facing the tower
                o = (b - 2) * .12
                mb.cyl(.008, .64, (c * (R - .38) - s * o, s * (R - .38) + c * o, z0 + .06), 1, 6)
    mb.box((.1, .1, .1), (0, 0, -1), 0)
    mb.done('cells', [W, mat('Bars', 0x3a3d42, .8, .4)], rt, uv=1.0)
    # central tower
    lathe('tower', [(0, 0), (.5, 0), (.45, 2.2), (.55, 2.25), (.55, 2.4), (0, 2.4)], (0, 0, 0), W, rt, 48)
    for k in range(8):
        a = 2 * math.pi * k / 8
        box(f'tower_slit{k}', (.06, .04, .2), (math.cos(a) * .5, math.sin(a) * .5, 2.05), mat('SlitDark', 0x0b0c10, 0, .5), rt).rotation_euler = (0, 0, a + math.pi / 2)
    cone = bpy.data.objects.new('searchlight', None); link(cone, rt); cone.location = (0, 0, 2.1)
    bm_mat = mat('SearchBeam', 0xfff2c0, 0, 1, emit=0xfff2c0, emit_s=1.4, tex='beam_grad.png', tex_alpha=True, double=True)
    for j in range(4):
        a = j * math.pi / 4; c, s = math.cos(a), math.sin(a)
        q = mesh_obj(f'beam{j}', [(0, -.05 * c, -.05 * s), (0, .05 * c, .05 * s), (2.3, .5 * c, .5 * s - .6), (2.3, -.5 * c, -.5 * s - .6)], [(0, 1, 2, 3)], bm_mat, cone)
        uvl = q.data.uv_layers.new()
        for li, uvv in zip(range(4), ((0, 1), (1, 1), (1, 0), (0, 0))): uvl.data[li].uv = uvv
    clip(cone, 'sweep', 'rotation_euler', [(0, (0, 0, 0)), (8, (0, 0, 2 * math.pi))], linear=True)

# ------------------------------------------------------------ hemlock cup (Socrates)
def hemlock_cup(rt):
    C = mat('Terracotta', 0xb85a2a, 0, .6)
    B = mat('BlackFigure', 0x16120e, 0, .4, coat=.4)
    lathe('kylix', [(0, 0), (.04, 0), (.035, .01), (.012, .03), (.012, .06), (.1, .085), (.13, .1), (.125, .102), (.098, .088), (0, .07)], (0, 0, 0), C, rt, 64)
    torus('band', .114, .004, (0, 0, .094), B, rt, 64, 6)
    for s in (-1, 1): torus(f'handle{s}', .025, .006, (s * .14, 0, .088), C, rt, 24, 8, rot=(math.pi / 2, 0, 0), arc=math.pi, a0=0)
    lq = cyl('hemlock', .1, .006, (0, 0, .084), mat('Hemlock', 0x3a5a2a, 0, .08, coat=1, transm=.2), rt, 48)
    rnd = random.Random(4)
    for k in range(3):
        a = k * 2.1
        pts = [Vector((math.cos(a) * .02 + .012 * math.sin(i * 1.3 + k), math.sin(a) * .02, .1 + i * .03)) for i in range(7)]
        st = tube(f'steam{k}', pts, .006, mat('Fume', 0xc8e8b0, 0, 1, emit=0xc8e8b0, emit_s=.6, alpha=.45), rt, 6)
        clip(st, 'fume', 'scale', [(0, (1, 1, .7)), (1 + k * .3, (1.2, 1.2, 1.15)), (3, (1, 1, .7))])
    for k in range(3):
        lf = extrude_shape(f'leaf{k}', [(0, 0), (.03, .02), (.06, 0), (.03, -.015)], .002, mat('HemlockLeaf', 0x4a7a2a, 0, .6), rt)
        lf.location = (.16 + k * .03, -.08 + k * .05, .002); lf.rotation_euler = (math.pi / 2, 0, k)

# ------------------------------------------------------------ Zeno's tortoise (walk)
def tortoise(rt):
    Sh = mat('TortoiseShell', 0x6a5a2a, 0, .45, coat=.4); Sk = mat('TortoiseSkin', 0x8a8a5a, 0, .7)
    g = bpy.data.objects.new('tortoise', None); link(g, rt)
    sh = sphere('shell', .16, (0, 0, .08), Sh, g, 48, 24, (1.15, .9, .6))
    for k in range(7):   # scute plates
        a = k * 2 * math.pi / 6
        pos = (0, 0, .175) if k == 6 else (math.cos(a) * .1, math.sin(a) * .08, .14)
        sphere(f'scute{k}', .05, pos, mat('Scute', 0x8a7230, 0, .5, coat=.3), g, 6, 3, (1, 1, .25))
    torus('shell_rim', .165, .012, (0, 0, .08), Sh, g, 48, 8).scale = (1.15, .9, 1)
    hd = bpy.data.objects.new('head', None); link(hd, g); hd.location = (.18, 0, .1)
    cyl('neck', .03, .08, (-.04, 0, 0), Sk, hd, 16, rot=(0, math.pi / 2, 0))
    sphere('head_ball', .045, (.05, 0, .01), Sk, hd, 24, 14, (1.3, 1, .9))
    for s in (-1, 1): sphere(f'eye{s}', .008, (.08, s * .025, .025), mat('EyeBlack', 0x0b0b0b, 0, .1, coat=1), hd, 10, 6)
    legs = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            lg = bpy.data.objects.new(f'leg{sx}{sy}', None); link(lg, g); lg.location = (sx * .1, sy * .1, .06)
            cyl(f'leg_c{sx}{sy}', .03, .07, (0, 0, -.07), Sk, lg, 12, r2=.025)
            legs.append((lg, sx * sy))
    for lg, ph in legs:
        clip(lg, 'walk', 'rotation_euler', [(0, (0, .4 * ph, 0)), (.6, (0, -.4 * ph, 0)), (1.2, (0, .4 * ph, 0))])
    clip(hd, 'walk', 'rotation_euler', [(0, (0, 0, -.1)), (.6, (0, 0, .1)), (1.2, (0, 0, -.1))])
    clip(g, 'walk', 'location', [(0, (0, 0, 0)), (.3, (0, 0, .008)), (.6, (0, 0, 0)), (.9, (0, 0, .008)), (1.2, (0, 0, 0))])
    g.rotation_euler = (0, 0, -math.pi / 2)

# ------------------------------------------------------------ Occam's razor (folding straight razor 'open')
def occam_razor(rt):
    Bl = mat('RazorSteel', 0xd8dce0, 1, .12); Hd = mat('RazorHandle', 0x1b1612, 0, .3, coat=.8)
    hdl = extrude_shape('handle', [(0, -.008), (.13, -.012), (.14, 0), (.13, .012), (0, .008), (-.01, 0)], .012, Hd, rt, bev=.002)
    hdl.rotation_euler = (math.pi / 2, 0, 0); hdl.location = (0, 0, .006)
    cyl('pivot_pin', .005, .016, (0, 0, -.002), M_brass(), rt, 16)
    bl = bpy.data.objects.new('blade', None); link(bl, rt); bl.location = (0, 0, .006)
    b = extrude_shape('blade_steel', [(0, -.006), (.1, -.012), (.115, .0), (.11, .014), (.0, .01)], .003, Bl, bl, bev=.0006)
    b.rotation_euler = (math.pi / 2, 0, 0); b.location = (0, 0, .0)
    box('blade_edge', (.1, .0005, .002), (.055, -.0, .0), mat('Edge', 0xffffff, 1, .02), bl)
    text('engrave', 'OCCAM', .008, (.05, .0, .0018), mat('Engrave', 0x707478, 1, .4), bl, .0002, rot=(0, 0, 0))
    clip(bl, 'open', 'rotation_euler', [(0, (0, 0, math.pi * .98)), (.4, (0, 0, math.pi * .98)), (1.1, (0, 0, 0))])
    rest(1.1)

# ------------------------------------------------------------ ring of Gyges (turn = glow + fade)
def ring_of_gyges(rt):
    G = mat('RingGold', 0xe0b050, 1, .15)
    lathe('cushion', [(0, 0), (.07, 0), (.08, .02), (.07, .045), (0, .05)], (0, 0, 0), mat('Velvet', 0x5a1a3a, 0, .9, ntex='fabric_red_nrm.jpg', nstr=.6), rt, 48)
    r = bpy.data.objects.new('ring', None); link(r, rt); r.location = (0, 0, .07); r.rotation_euler = (math.pi / 2 - .3, 0, 0)
    torus('band', .02, .004, (0, 0, 0), G, r, 64, 16)
    sphere('bezel', .009, (0, 0, .023), G, r, 24, 12, (1, 1, .6))
    sphere('gem', .007, (0, 0, .028), mat('Emerald', 0x20c070, 0, .02, transm=.8, ior=2.0, coat=1), r, 16, 8)
    gl = sphere('aura', .06, (0, 0, .07), mat('RingAura', 0xfff0a0, 0, 1, emit=0xfff0a0, emit_s=2, tex='glow_round.png', tex_alpha=True, double=True), rt, 20, 10)
    clip(r, 'turn', 'rotation_euler', [(0, (math.pi / 2 - .3, 0, 0)), (3, (math.pi / 2 - .3, 0, 2 * math.pi))], linear=True)
    clip(gl, 'turn', 'scale', [(0, (.8, .8, .8)), (1.5, (1.3, 1.3, 1.3)), (3, (.8, .8, .8))])

# ------------------------------------------------------------ Chinese room (Searle): closed room, slot, notes passing in and out ('pass')
def chinese_room(rt):
    Wl = mat('RoomWall', 0xd8d4cc, 0, .85)
    s = 1.6
    mb = MB()
    mb.box((s, .08, 1.8), (0, s / 2, .9), 0); mb.box((.08, s, 1.8), (-s / 2, 0, .9), 0); mb.box((.08, s, 1.8), (s / 2, 0, .9), 0)
    mb.box((s, .08, .7), (0, -s / 2, .35), 0); mb.box((s, .08, .95), (0, -s / 2, 1.325), 0)
    mb.box(((s - .3) / 2, .08, .15), (-s / 4 - .075, -s / 2, .775), 0); mb.box(((s - .3) / 2, .08, .15), (s / 4 + .075, -s / 2, .775), 0)
    mb.box((s + .1, s + .1, .06), (0, 0, 1.83), 1)
    mb.done('room', [Wl, mat('RoomRoof', 0x8a8e94, .3, .5)], rt, uv=1.0)
    box('slot_frame', (.34, .1, .02), (0, -s / 2, .69), M_brass(), rt)
    box('sign', (.6, .01, .18), (0, -s / 2 - .045, 1.3), mat('SignPlate', 0xf2f0ea, 0, .5), rt)
    text('sign_txt', 'INPUT  /  OUTPUT', .06, (0, -s / 2 - .051, 1.28), mat('Ink', 0x1b1d21, 0, .6), rt, .0005)
    # rule books + desk inside (seen through the slot / from above)
    box('desk', (.8, .5, .04), (0, .1, .7), M_wood(), rt)
    for k in range(4): box(f'rulebook{k}', (.18, .25, .06), (-.25 + k * .17, .25, .75 + (k % 2) * .03), mat(f'Rulebook{k}', (0x8a2a2a, 0x2a3a6a, 0x2a6a3a, 0x6a5a2a)[k], 0, .6), rt, bev=.005)
    # notes passing: one card goes in, another comes out
    for k, (y0, y1, t0, c) in enumerate(((-1.2, -.3, 0, 0xfff2b0), (-.3, -1.2, 1.4, 0xbfe6ff))):
        n = box(f'note{k}', (.16, .12, .004), (0, y0, .78), mat(f'Note{k}', c, 0, .7), rt)
        text(f'note_glyph{k}', '?' if k == 0 else '!', .06, (0, 0, .003), mat('Ink', 0x1b1d21, 0, .6), n, .0005, rot=(0, 0, 0))
        clip(n, 'pass', 'location', [(0, (0, y0 if k == 0 else y0, .78)), (t0, (0, y0, .78)), (t0 + 1.0, (0, y1, .78)), (3, (0, y1, .78))])
        clip(n, 'pass', 'scale', [(0, (1, 1, 1) if k == 0 else (0, 0, 0)), (t0 + (1.2 if k == 0 else 0), (1, 1, 1) if k == 0 else (0, 0, 0)), (t0 + (1.25 if k == 0 else .05), (0, 0, 0) if k == 0 else (1, 1, 1)), (3, (0, 0, 0) if k == 0 else (1, 1, 1))])
    rest(2.8)

# ------------------------------------------------------------ owl of Minerva (head turn + blink)
def owl(rt):
    F = mat('OwlFeather', 0x8a6a4a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.8); Lt = mat('OwlBelly', 0xd8c4a0, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.6)
    g = bpy.data.objects.new('owl', None); link(g, rt)
    # perch: stack of books
    for k in range(3): box(f'perch_book{k}', (.28 - k * .02, .2, .05), (0, 0, .025 + k * .05), mat(f'PerchBook{k}', (0x6a2a2a, 0x2a3a5a, 0x3a5a3a)[k], 0, .6), rt, bev=.004)
    body = sphere('body', .1, (0, 0, .25), F, g, 40, 24, (1, .9, 1.25))
    sphere('belly', .08, (0, -.035, .23), Lt, g, 32, 18, (1, .7, 1.2))
    for s in (-1, 1):
        w = sphere(f'wing{s}', .07, (s * .085, .01, .26), F, g, 24, 14, (.4, .9, 1.3))
        for k in range(3): cyl(f'talon{s}{k}', .006, .03, (s * .035 + (k - 1) * .012, -.04, .15), mat('Talon', 0x2b2520, 0, .4), g, 8, r2=.002, rot=(-1.3, 0, 0))
    hd = bpy.data.objects.new('head', None); link(hd, g); hd.location = (0, 0, .37)
    sphere('head_ball', .085, (0, 0, .03), F, hd, 40, 24, (1.1, .95, .9))
    for s in (-1, 1):
        sphere(f'face_disc{s}', .04, (s * .035, -.06, .035), Lt, hd, 24, 14, (1, .4, 1))
        sphere(f'eye{s}', .022, (s * .035, -.075, .04), mat('OwlEye', 0xf0a020, 0, .1, coat=1), hd, 20, 12)
        sphere(f'pupil{s}', .012, (s * .035, -.094, .04), mat('Pupil', 0x050505, 0, .05, coat=1), hd, 16, 10)
        lid = sphere(f'lid{s}', .024, (s * .035, -.072, .04), F, hd, 20, 12, (1, 1, 1))
        clip(lid, 'look', 'scale', [(0, (0, 0, 0)), (1.8, (0, 0, 0)), (1.9, (1, 1, 1)), (2.0, (0, 0, 0)), (4, (0, 0, 0))])
        cyl(f'ear_tuft{s}', .015, .05, (s * .06, 0, .09), F, hd, 8, r2=.002, rot=(0, s * .4, 0))
    cyl('beak', .01, .03, (0, -.085, .015), mat('Beak', 0x3a3028, 0, .3), hd, 12, r2=.001, rot=(1.9, 0, 0))
    clip(hd, 'look', 'rotation_euler', [(0, (0, 0, 0)), (.8, (0, 0, 1.2)), (2.2, (0, 0, 1.2)), (3.0, (0, 0, -.6)), (4, (0, 0, 0))])
    g.location = (0, 0, .07)

ASSETS = {'ka_sisyphus': sisyphus, 'ka_trolley_problem': trolley_problem, 'ka_ship_of_theseus': ship_of_theseus,
          'ka_schrodinger_box': schrodinger_box, 'ka_brain_in_vat': brain_in_vat, 'ka_panopticon': panopticon,
          'ka_hemlock_cup': hemlock_cup, 'ka_tortoise': tortoise, 'ka_occam_razor': occam_razor,
          'ka_ring_of_gyges': ring_of_gyges, 'ka_chinese_room': chinese_room, 'ka_owl_minerva': owl}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
