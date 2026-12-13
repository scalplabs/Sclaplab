"""Batch 13: KURO episode dioramas (whole small sets) and the props they are built from.
run: python3 a_diorama.py [name ...]
Each diorama keeps the clips of the pieces inside it (fire 'flicker', lights 'twinkle', ...), so one mixer plays the whole set.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furn import *
from mathutils import noise as nz
import a_light, a_ground
from a_ground import rock, pine, heightfield, plane, tuft_mesh, M_bark, M_rock
from a_outdoor import M_pine

def place(fn, parent, name, loc=(0, 0, 0), rz=0.0, s=1.0):
    e = bpy.data.objects.new(name, None); link(e, parent)
    fn(e); e.location = loc; e.rotation_euler = (0, 0, rz); e.scale = (s, s, s)
    return e

def M_canvas(c=0xc9b48a): return mat('Canvas_%06x' % c, c, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.6, double=True)
def M_sand(): return mat('SandGround', 0xffffff, 0, .95, tex='sand_col.jpg', ntex='sand_nrm.jpg', nstr=.8)
def M_dirt(): return mat('DirtGround', 0xffffff, 0, .95, tex='dirt_col.jpg', ntex='dirt_nrm.jpg', nstr=1.0)
def M_mudbrick(): return mat('MudBrick', 0xffffff, 0, .9, tex='stucco_sand_col.jpg', ntex='stucco_sand_nrm.jpg', nstr=1.2)
def M_marble(): return mat('MarbleWhite', 0xffffff, 0, .4, tex='marble_white_col.jpg', rtex='marble_white_rgh.jpg')
def M_stone(): return mat('StoneSand', 0xffffff, 0, .8, tex='stone_sand_col.jpg', ntex='stone_sand_nrm.jpg', nstr=1.0)

# ------------------------------------------------------------ props
def tent(rt, W=2.0, L=2.4, H=1.5, col=0xc9b48a, open_=True):
    C = M_canvas(col)
    v = [(-W / 2, -L / 2, 0), (0, -L / 2, H), (W / 2, -L / 2, 0), (-W / 2, L / 2, 0), (0, L / 2, H), (W / 2, L / 2, 0)]
    sides = mesh_obj('tent_body', v, [(0, 3, 4, 1), (1, 4, 5, 2), (3, 5, 4)], C, rt)
    sub = sides.modifiers.new('s', 'SUBSURF'); sub.levels = 2; sub.subdivision_type = 'SIMPLE'; apply_all(sides)
    for vv in sides.data.vertices:   # sag between poles
        t = 1 - abs(vv.co.y) / (L / 2); u = 1 - abs(abs(vv.co.x) - W / 4) / (W / 4)
        if 0 < vv.co.z < H - .01: vv.co.x -= math.copysign(.06 * t * max(u, 0), vv.co.x)
    uv_box(sides, 1.0)
    for s in (-1, 1):   # front flaps, tied back on one side
        f = mesh_obj(f'flap{s}', [(0, -L / 2, H), (s * W / 2, -L / 2, 0), (s * (W / 2 - (.5 if (open_ and s > 0) else 0)), -L / 2 - .02, 0)] if not (open_ and s > 0) else
                     [(0, -L / 2, H), (s * W / 2, -L / 2, 0), (s * W * .45, -L / 2 - .35, .05)], [(0, 1, 2)], C, rt)
        uv_box(f, 1.0)
    box('ground_sheet', (W + .3, L + .4, .01), (0, 0, .005), mat('Groundsheet', 0x3a4a3a, 0, .8), rt)
    P = mat('TentPole', 0x6a6a6e, .8, .4)
    for y in (-L / 2, L / 2): cyl(f'pole{y}', .015, H + .1, (0, y, 0), P, rt, 8)
    cyl('ridge', .012, L, (0, -L / 2, H), P, rt, 8, rot=(-math.pi / 2, 0, 0))
    R = mat('GuyRope', 0xd8cfb8, 0, .8)
    for y, s in ((-L / 2, -1), (L / 2, 1)):
        tube(f'rope{y}', [Vector((0, y, H + .05)), Vector((0, y + s * 1.0, 0))], .005, R, rt, 6)
        cyl(f'stake{y}', .01, .15, (0, y + s * 1.0, -.05), P, rt, 6)
    for x in (-W / 2 - .05, W / 2 + .05):
        for y in (-L / 2 + .1, 0, L / 2 - .1): cyl(f'peg{x}{y}', .008, .1, (x, y, -.03), P, rt, 6)

def log_bench(rt, L=1.8):
    W = M_bark()
    lg = cyl('log', .2, L, (-L / 2, 0, .38), W, rt, 20, rot=(0, math.pi / 2, 0))
    for v in lg.data.vertices:
        if v.co.x < -.06: v.co.x = -.06                               # flat top (local x maps to world z after rotation)
    uv_cyl(lg, .5)
    box('seat_face', (L - .02, .3, .01), (0, 0, .38 + .06 + .002), mat('LogCut', 0xb88a5a, 0, .7, tex='wood_pine_col.jpg', ntex='wood_pine_nrm.jpg', nstr=.6), rt)
    for k, x in enumerate((-L / 2 + .25, L / 2 - .25)):
        cyl(f'stump{k}', .16, .25, (x, 0, 0), W, rt, 14)
        cyl(f'stump_top{k}', .155, .005, (x, 0, .25), mat('LogEnd', 0xb88a5a, 0, .8), rt, 14)

def olive_tree(rt, H=4.5, seed=31):
    rnd = random.Random(seed)
    B = mat('OliveBark', 0x6d6358, 0, .9, ntex='wood_dark_nrm.jpg', nstr=1.4)
    pts = [Vector((math.sin(t * 2.5) * .25 * t, math.cos(t * 1.7) * .15 * t, t * H * .5)) for t in [k / 10 for k in range(11)]]
    tr = tube('trunk', pts, .22, B, rt, 14)
    for v in tr.data.vertices:
        f = max(0, 1 - v.co.z / (H * .5)); v.co.x *= 1 + .2 * f; v.co.y *= 1 + .2 * f
        v.co += Vector((nz.noise(v.co * 3), nz.noise(v.co * 3 + Vector((3, 0, 0))), 0)) * .05
    shade(tr, True)
    leaf = mat('OliveLeaves', 0x7f8c63, 0, .8, double=True); leaf2 = mat('OliveLeavesDark', 0x5f6c48, 0, .85, double=True)
    top = pts[-1]
    for k in range(5):
        a = k * 1.3 + rnd.uniform(-.3, .3)
        end = top + Vector((math.cos(a) * H * .3, math.sin(a) * H * .3, H * rnd.uniform(.15, .3)))
        tube(f'branch{k}', bezier_pts([top, top + Vector((0, 0, .5)), end - Vector((0, 0, .3)), end]), .07, B, rt, 8)
        for j in range(6):
            c = end + Vector((rnd.uniform(-.6, .6), rnd.uniform(-.6, .6), rnd.uniform(-.2, .4)))
            s = sphere(f'canopy{k}_{j}', rnd.uniform(.45, .8), tuple(c), leaf if j % 2 else leaf2, rt, 14, 8, (1, 1, .7))
            for vv in s.data.vertices: vv.co *= 1 + .25 * nz.noise(vv.co * 4 + Vector((k, j, 0)))
            shade(s, False)

def palm_tree(rt, H=6.0, seed=32, lean=.6):
    rnd = random.Random(seed)
    B = mat('PalmBark', 0x7a654a, 0, .9, ntex='wood_dark_nrm.jpg', nstr=1.2)
    pts = [Vector((lean * (t ** 2), 0, t * H)) for t in [k / 16 for k in range(17)]]
    tr = tube('trunk', pts, .17, B, rt, 12)
    for v in tr.data.vertices:
        ring = (v.co.z / .25) % 1
        s = 1 + .08 * (1 - abs(ring - .5) * 2)
        v.co.x = (v.co.x - lean * (v.co.z / H) ** 2) * s + lean * (v.co.z / H) ** 2; v.co.y *= s
    top = pts[-1]
    F = mat('PalmFrond', 0x4f7a32, 0, .7, double=True)
    mb = MB()
    for k in range(12):
        a = k * 2 * math.pi / 12 + rnd.uniform(-.15, .15); L = rnd.uniform(2.0, 2.8); up = rnd.uniform(.2, .6)
        d = Vector((math.cos(a), math.sin(a), 0))
        spine = [top + d * (L * t) + Vector((0, 0, up * L * t - 1.2 * L * t * t)) for t in [j / 14 for j in range(15)]]
        side = Vector((-d.y, d.x, 0))
        for j in range(1, 14):
            p = spine[j]; w = .35 * math.sin(math.pi * j / 14)
            nxt = spine[j + 1] if j < 14 else p
            for sgn in (-1, 1):
                mb.quad([tuple(p), tuple(nxt), tuple(nxt + side * sgn * w * .8 - Vector((0, 0, w * .4)))], 0)
        for j in range(14):
            mb.quad([tuple(spine[j] + side * .02), tuple(spine[j + 1] + side * .02), tuple(spine[j + 1] - side * .02)], 0)
    mb.done('fronds', [F], rt, uv=0)
    for k in range(5):
        a = k * 1.25
        sphere(f'date{k}', .08, (top.x + math.cos(a) * .2, math.sin(a) * .2, top.z - .25), mat('Dates', 0x8a4a1c, 0, .5), rt, 10, 6)

def clay_jar(rt):
    lathe('jar', [(0, 0), (.1, 0), (.16, .08), (.18, .2), (.15, .33), (.07, .4), (.065, .45), (.08, .47), (.0, .47)], (0, 0, 0), mat('Clay', 0xa8653a, 0, .8, ntex='concrete_nrm.jpg', nstr=.5), rt, 40)

def reed_mat(rt, W=1.0, L=1.9):
    mb = MB()
    for k in range(int(W / .025)):
        mb.cyl(.011, L, (-W / 2 + k * .025 + .0125, -L / 2, .011), 0, n=6, axis='y')
    for y in (-L / 2 + .2, 0, L / 2 - .2): mb.box((W + .02, .02, .025), (0, y, .012), 1)
    mb.done('reed_mat', [mat('Reed', 0xc8ad74, 0, .8), mat('ReedTie', 0x7a5a32, 0, .8)], rt, uv=0)

def basket(rt):
    W = mat('Wicker', 0xb08a52, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=1.5)
    lathe('basket', [(0, 0), (.15, 0), (.2, .05), (.22, .22), (.2, .24), (.0, .24)], (0, 0, 0), W, rt, 32)
    for k in range(3): torus(f'band{k}', .205 + k * .006, .008, (0, 0, .06 + k * .08), W, rt, 32, 6)

# ------------------------------------------------------------ dioramas
def rousseau_camp(rt):
    """EP: Rousseau campfire — ring of log benches round a fire, two tents, pines, string lights"""
    R = 7.0
    hf = a_ground.smooth(a_ground.fbm(96, 5, 33, 4), 3) * .3
    import numpy as np
    yy, xx = np.mgrid[0:96, 0:96] / 95 - .5
    hf = hf * np.clip(np.hypot(xx, yy) * 3 - .3, 0, 1)
    heightfield('ground', hf, 2 * R + 4, 2 * R + 4, 1.0, a_ground.M_grass(), rt)
    for o in rt.children: uv_box(o, 2.0) if o.name.startswith('ground') else None
    cyl('dirt_patch', 3.2, .03, (0, 0, -.005), M_dirt(), rt, 48)
    place(a_light.campfire, rt, 'campfire')
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        place(log_bench, rt, f'bench{k}', (math.cos(a) * 2.2, math.sin(a) * 2.2, 0), a + math.pi / 2)
    place(lambda e: tent(e, col=0xc9a06a), rt, 'tent_a', (-4.2, 3.2, 0), -.5)
    place(lambda e: tent(e, col=0x6f8a7a, open_=False), rt, 'tent_b', (3.8, 4.0, 0), .6)
    rnd = random.Random(34)
    for k, (x, y, h) in enumerate(((-6, 6, 9), (-7.5, 1, 11), (6.5, 6.5, 10), (7.2, -.5, 8), (-1.5, 7.8, 12), (2, 8.5, 9.5), (-7, -5, 10), (6, -6, 9))):
        pine(rt, f'pine{k}', h, (x, y, 0), rnd, tiers=10, seg=12)
    sl = place(a_light.string_lights, rt, 'string_lights', (0, 5.6, 0), 0, .9)
    S = M_rock()
    for k in range(6): rock(f'rock{k}', rnd.uniform(.2, .5), (rnd.uniform(-7, 7), rnd.uniform(-7, -3), 0), S, rt, k + 40)
    cyl('kettle', .1, .16, (.6, -.55, .0), mat('Enamel', 0x3a5a7a, .2, .35), rt, 24)
    lathe('mug', [(0, 0), (.04, 0), (.042, .09), (0, .09)], (1.6, 1.0, .44), mat('Enamel', 0x3a5a7a, .2, .35), rt, 20)

def desert_monastery(rt):
    """EP: Evagrius in the desert — a mud-brick cell with a dome, low wall, palms, reed mat, jar, basket weaving"""
    import numpy as np
    S = 24.0
    n = 128
    yy, xx = np.mgrid[0:n, 0:n] / (n - 1) - .5
    hf = a_ground.smooth(a_ground.fbm(n, 5, 35, 3), 2) * np.clip(np.hypot(xx, yy) * 2.5 - .25, 0, 1)
    o = heightfield('sand', hf, S, S, 1.6, M_sand(), rt); uv_box(o, 3.0)
    MB_ = M_mudbrick()
    # cell: square room with dome and door
    w = MB()
    wall(w, 'x', -2.0, -2.2, 2.2, 2.6, .35, [(0, 1.0, 0, 2.0)], 0)
    wall(w, 'x', 2.0, -2.2, 2.2, 2.6, .35, [(0.9, .5, 1.6, .5)], 0)
    wall(w, 'y', -2.2, -1.85, 1.85, 2.6, .35, [], 0)
    wall(w, 'y', 2.2, -1.85, 1.85, 2.6, .35, [(0, .45, 1.4, .45)], 0)
    w.done('cell_walls', [MB_], rt, uv=1.5, bev=.02)
    d = sphere('dome', 2.0, (0, 0, 2.6), MB_, rt, 32, 16, (1, 1, .7))
    for v in d.data.vertices:
        if v.co.z < 0: v.co.z = 0
    uv_box(d, 1.5)
    box('roof_slab', (4.6, 4.4, .15), (0, 0, 2.62), MB_, rt, bev=.03)
    box('door_lintel', (1.3, .4, .12), (0, -2.0, 2.0), M_dark_wood(), rt)
    door_leaf(rt, 'cell_door', 'x', -2.0, 0, .95, 1.95, M_dark_wood(), side=-1, swing=1, ang=70)
    # low enclosure wall with gaps
    rnd = random.Random(36)
    lw = MB()
    for k in range(28):
        a = k / 28 * 2 * math.pi
        if 0.75 * math.pi < a < 1.25 * math.pi: continue
        x, y = math.cos(a) * 6.5, math.sin(a) * 6.0
        lw.box((1.4, .45, rnd.uniform(.7, 1.0)), (x, y, .4), 0, rz=a + math.pi / 2)
    lw.done('low_wall', [M_stone()], rt, uv=1.0, bev=.03)
    place(lambda e: palm_tree(e, 6.5, 37, .7), rt, 'palm_a', (4.5, 3.5, 0), .4)
    place(lambda e: palm_tree(e, 5.2, 38, -.5), rt, 'palm_b', (5.3, 1.8, 0), 1.9)
    place(reed_mat, rt, 'reed_mat', (-3.6, -2.0, .02), .2)
    place(clay_jar, rt, 'jar_a', (-2.6, -3.2, 0)); place(clay_jar, rt, 'jar_b', (-2.2, -3.4, 0), 0, .7)
    place(basket, rt, 'basket', (-3.2, -3.4, 0))
    cr = MB(); cr.box((.08, .08, 1.3), (0, 0, .65), 0); cr.box((.6, .08, .08), (0, 0, .95), 0)
    o = cr.done('cross', [M_dark_wood()], rt, uv=.5); o.location = (2.6, -3.2, 0)
    S2 = M_rock(0xb88e66)
    for k in range(8): rock(f'rock{k}', rnd.uniform(.3, 1.2), (rnd.uniform(-10, 10), rnd.uniform(4, 10), 0), S2, rt, k + 50)

def keyhole_door(rt):
    """EP: Sartre's keyhole — hero close-up door in a dim corridor, light spilling through a real cut keyhole"""
    W = MB()
    wall(W, 'x', 0, -2.0, 2.0, 2.8, .2, [(0, 1.0, 0, 2.2)], 0)
    W.done('wall', [mat('Wallpaper', 0x4d7a62, 0, .85, ntex='fabric_green_nrm.jpg', nstr=.4)], rt, uv=1.0)
    box('wainscot', (4.0, .05, 1.0), (0, -.12, .5), M_dark_wood(), rt, bev=.01)
    door_frame_mb = MB(); door_frame(door_frame_mb, 'x', 0, 0, 1.0, 2.2, 0); door_frame_mb.done('frame', [M_dark_wood()], rt, uv=1.0, bev=.004)
    door = box('door', (.96, .05, 2.17), (0, 0, 1.085), mat('DoorWood', 0xffffff, 0, .55, tex='wood_walnut_col.jpg', ntex='wood_walnut_nrm.jpg', nstr=.6), rt, bev=.004)
    holes = []
    c1 = cyl('kh_c', .009, .3, (.36, .2, 1.0), None, None, 24, rot=(math.pi / 2, 0, 0))
    c2 = box('kh_b', (.008, .3, .03), (.36, 0, .985), None, None)
    kit_boolean = boolean
    kit_boolean(door, [c1, c2])
    for k, (x, z, w_, h_) in enumerate(((0, 1.62, .7, .7), (0, .62, .7, .9))):
        box(f'panel{k}', (w_, .012, h_), (x, -.028, z), mat('DoorWood', 0xffffff, 0, .55, tex='wood_walnut_col.jpg'), rt, bev=.01)
    esc = MB(); esc.box((.05, .01, .14), (.36, -.03, .99), 0)
    o = esc.done('escutcheon', [mat('Brass', 0xc8a050, 1, .3)], rt, uv=0)
    kc1 = cyl('ekc', .0095, .1, (.36, .1, 1.0), None, None, 24, rot=(math.pi / 2, 0, 0)); kc2 = box('ekb', (.009, .1, .032), (.36, 0, .985), None, None)
    boolean(o, [kc1, kc2])
    lathe('knob', [(0, 0), (.02, 0), (.022, .02), (.035, .05), (.03, .07), (0, .075)], (-.36, -.025, 1.0), mat('Brass', 0xc8a050, 1, .3), rt, 24).rotation_euler = (math.pi / 2, 0, 0)
    # warm room beyond: glowing card so the keyhole shines, and a beam on the corridor floor
    box('room_glow', (.6, .02, .6), (.36, .25, 1.0), mat('RoomGlow', 0xffd49a, 0, 1, emit=0xffc070, emit_s=8), rt)
    m = a_light.M_card('KeyholeBeam', 'beam_grad.png', 0xffd8a0, 1.2)
    q = mesh_obj('keyhole_beam', [(.35, -.04, 1.0), (.37, -.04, 1.0), (.5, -1.6, .0), (.22, -1.6, .0)], [(0, 1, 2, 3)], m, rt)
    uvl = q.data.uv_layers.new()
    for li, uvv in zip(range(4), ((0, 1), (1, 1), (1, 0), (0, 0))): uvl.data[li].uv = uvv
    box('floor', (4.0, 3.0, .04), (0, -1.4, -.02), mat('FloorBoards', 0xffffff, 0, .6, tex='wood_dark_col.jpg', ntex='wood_dark_nrm.jpg', nstr=.6), rt)
    box('runner', (1.0, 2.6, .012), (0, -1.5, .006), mat('RunnerRed', 0x7a2a2a, 0, .95, ntex='carpet_gray_nrm.jpg'), rt)
    for x in (-1.5, 1.5):
        b = box(f'sconce_plate{x}', (.1, .03, .18), (x, -.12, 1.8), mat('Brass', 0xc8a050, 1, .3), rt, bev=.01)
        sphere(f'sconce_bulb{x}', .05, (x, -.22, 1.9), mat('SconceGlow', 0xffe2b0, 0, .3, emit=0xffc880, emit_s=6), rt, 16, 8, (1, 1, 1.4))

keyhole_door.keep_origin = False

def greek_school(rt):
    """EP: the Greek scholē — stone terrace, colonnade, semicircle of benches, speaker's plinth, olive tree"""
    MR = M_marble(); ST = M_stone()
    box('terrace', (16, 12, .5), (0, 0, .25), ST, rt, bev=.04)
    for k in range(3): box(f'step{k}', (16, .4, .5 - k * .17), (0, -6 - .2 - k * .4, (.5 - k * .17) / 2), ST, rt, bev=.02)
    # colonnade along the back
    for k in range(9):
        x = -7 + k * 1.75
        lathe(f'column{k}', [(0, 0), (.32, 0), (.32, .12), (.26, .2), (.25, .4), (.21, 3.8), (.26, 3.9), (.32, 4.0), (0, 4.0)], (x, 5.0, .5), MR, rt, 20)
        for f in range(12):
            a = f * math.pi / 6
            box(f'flute{k}_{f}', (.02, .02, 3.3), (x + math.cos(a) * .235, 5.0 + math.sin(a) * .235, .5 + 2.25), mat('Flute', 0xd8d4cc, 0, .5), rt)
        box(f'abacus{k}', (.72, .72, .14), (x, 5.0, 4.57), MR, rt, bev=.02)
    box('architrave', (16, .9, .6), (0, 5.0, 4.94), MR, rt, bev=.03)
    box('cornice', (16.4, 1.2, .2), (0, 5.0, 5.34), MR, rt, bev=.03)
    # semicircle of stone benches facing the plinth
    for r, z in ((3.4, .5), (4.4, .85)):
        for k in range(9):
            a = math.pi * (k + .5) / 9 + math.pi
            x, y = math.cos(a) * r, math.sin(a) * r * .8 + .5
            if z > .5: box(f'tier{r}_{k}', (1.25, .95, .35), (x, y, z - .175), ST, rt, rot=(0, 0, a + math.pi / 2))
            box(f'bench{r}_{k}', (1.1, .45, .42), (x, y, z + .21), MR, rt, bev=.03, rot=(0, 0, a + math.pi / 2))
    box('plinth', (.9, .9, .5), (0, 1.8, .75), MR, rt, bev=.03)
    box('lectern', (.5, .4, .1), (0, 1.8, 1.05), MR, rt, bev=.02)
    place(lambda e: olive_tree(e, 4.8, 39), rt, 'olive', (5.8, -1.0, .5))
    place(lambda e: olive_tree(e, 4.0, 40), rt, 'olive2', (-6.0, 2.0, .5))
    place(clay_jar, rt, 'amphora_a', (-1.6, 3.4, .5), 0, 1.4)
    place(basket, rt, 'scroll_basket', (1.4, 3.3, .5))
    for k in range(5):
        cyl(f'scroll{k}', .04, .32, (1.3 + (k % 3) * .09, 3.3 + (k // 3) * .09, .62), mat('Papyrus', 0xe2d2a6, 0, .8), rt, 12, rot=(0, .2 * (k - 2), 0))

def rooftop_night(rt):
    """city rooftop at night: parapet, water tank, string lights, plastic chairs, neon glow"""
    C = mat('RoofConcrete', 0xffffff, 0, .9, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.6)
    box('roof', (10, 8, .3), (0, 0, .15), C, rt)
    pw = MB()
    for s in (-1, 1): pw.box((10, .25, 1.1), (0, s * 3.875, .85), 0); pw.box((.25, 7.5, 1.1), (s * 4.875, 0, .85), 0)
    pw.done('parapet', [C], rt, uv=1.5, bev=.01)
    box('stair_hut', (2.4, 2.2, 2.5), (-3.4, 2.4, 1.55), C, rt, bev=.02)
    door_leaf(rt, 'hut_door', 'x', 1.29, -3.4, .9, 2.0, mat('MetalDoor', 0x5a6a6e, .5, .5), side=1, swing=-1, ang=80)
    for k in range(4): cyl(f'tank_leg{k}', .05, 1.6, (2.9 + (k % 2) * 1.2, 2.0 + (k // 2) * 1.2, .3), M_steel(), rt, 8)
    cyl('water_tank', .9, 1.7, (3.5, 2.6, 1.9), mat('TankBlue', 0x4a7a9a, .2, .4), rt, 32)
    place(a_light.string_lights, rt, 'string_lights', (0, -.5, .3), 0, .9)
    for k in range(3):
        x = -1.2 + k * 1.2
        ch = MB(); chair(ch, x, -1.8, math.pi + (k - 1) * .3, 0, 0, h=.42, w=.46)
        ch.done(f'plastic_chair{k}', [mat('PlasticWhite', 0xf0f0ee, 0, .4)], rt, uv=0)
    lathe('table', [(0, 0), (.25, 0), (.06, .05), (.05, .68), (.4, .7), (.4, .73), (0, .73)], (0, -2.6, .3), mat('PlasticWhite', 0xf0f0ee, 0, .4), rt, 32)
    for k in range(4): cyl(f'can{k}', .033, .12, (-.15 + k * .1, -2.6 + (k % 2) * .1, 1.03), mat('CanGreen', 0x2a8a4a, .8, .3), rt, 16)
    place(a_light.neon_sign, rt, 'neon', (0, 3.75, 1.4))
    hv = MB(); hv.box((1.2, .9, .8), (0, 0, .4), 0); hv.cyl(.3, .05, (0, 0, .8), 1, n=24)
    o = hv.done('ac_unit', [mat('ACGray', 0xc8cacc, .3, .5), mat('ACFan', 0x2a2b2e, .5, .5)], rt, uv=0); o.location = (3.5, -2.5, .3)

ASSETS = {'ka_tent': tent, 'ka_log_bench': log_bench, 'ka_olive_tree': olive_tree, 'ka_palm_tree': palm_tree, 'ka_clay_jar': clay_jar,
          'ka_reed_mat': reed_mat, 'ka_basket': basket, 'ka_keyhole_door': keyhole_door,
          'ka_diorama_rousseau_camp': rousseau_camp, 'ka_diorama_desert_monastery': desert_monastery,
          'ka_diorama_greek_school': greek_school, 'ka_diorama_rooftop_night': rooftop_night}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
