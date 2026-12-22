"""Props HD batch 35 (baby & kids room): crib mobile (spins), rocking horse (rocks), baby high chair with bowl, alphabet block tower (topples),
toy train on oval track (circles), jack-in-the-box (crank turns, pops), shape sorter (shape drops in), baby bath with rubber toys (toys bob),
star night-light projector (rotates, stars glow), dollhouse (front opens), ball pit (balls jiggle), stacking rings toy.
run: python3 a_props_hd35.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E

PAST = [0xf6a8b8, 0xa8d8f6, 0xf6e08a, 0xa8e8b8, 0xd8b8f6, 0xf6c8a0]
def M_p(k): return mat(f'KD_Pastel{k % 6}', PAST[k % 6], 0, .4, coat=.4)
def M_wood(): return mat('KD_Wood', 0xffffff, 0, .5, tex='wood_pine_col.jpg')
def M_felt(c): return mat(f'KD_Felt{c:x}', c, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=2)

# ================================================================ 1. crib mobile
def crib_mobile(rt):
    stick('clamp_post', (0, 0, 0), (0, 0, .6), .012, M_p(0), rt, 8)
    rbox('clamp', (.06, .08, .1), (0, 0, .05), M_p(0), rt, .01)
    tube('arm', [Vector((0, 0, .6)), Vector((0, -.05, .7)), Vector((0, -.2, .72))], .012, M_p(0), rt, 8)
    mb = node('mobile', rt, (0, -.22, .7))
    for k in range(4):
        a = k * math.pi / 2
        stick(f'bar{k}', (0, 0, 0), (math.cos(a) * .18, math.sin(a) * .18, 0), .004, M_wood(), mb, 6)
        stick(f'string{k}', (math.cos(a) * .18, math.sin(a) * .18, 0), (math.cos(a) * .18, math.sin(a) * .18, -.15), .001, mat('KD_String', 0xf6f6f2, 0, .6), mb, 3)
        pos = (math.cos(a) * .18, math.sin(a) * .18, -.18)
        if k == 0:
            pts = [(math.cos(i * math.pi / 5 + math.pi / 2) * (.04 if i % 2 == 0 else .018), math.sin(i * math.pi / 5 + math.pi / 2) * (.04 if i % 2 == 0 else .018)) for i in range(10)]
            s = extrude_shape(f'star{k}', pts, .015, M_felt(0xf6e08a), mb); s.location = pos
        elif k == 1:
            sphere(f'moon{k}', .04, pos, M_felt(0xf6f2c8), mb, 16, 10, (1, .4, 1))
        elif k == 2:
            sculpt(f'cloud{k}', [E((pos[0] + dx, pos[1], pos[2] + dz), 1, (.025, .015, .02)) for dx, dz in ((-.02, 0), (0, .01), (.02, 0))], mb, M_felt(0xf6f6fa), .003, uv=.03)
        else:
            sculpt(f'bird{k}', [E(pos, 1, (.03, .015, .02)), E((pos[0] + .02, pos[1], pos[2] + .015), 1, (.015, .015, .015))], mb, M_felt(0xa8d8f6), .003, uv=.03)
    sphere('hub', .02, (0, 0, 0), M_p(1), mb, 12, 8)
    D = 6.0
    clip(mb, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * math.pi))], linear=True)

# ================================================================ 2. rocking horse
def rocking_horse(rt):
    rh = node('horse', rt, (0, 0, 0))
    for s in (-1, 1):
        pts = [Vector((s * .15, .5 * math.sin(t), .3 * (1 - math.cos(t)) + .02)) for t in [-1 + i * .1 for i in range(21)]]
        tube(f'rocker{s}', pts, .02, M_walnut(), rh, 8)
    for (x, y) in ((-.15, -.2), (.15, -.2), (-.15, .2), (.15, .2)): stick(f'leg{x}{y}', (x, y, .08), (x * .5, y * .8, .4), .025, M_wood(), rh, 8)
    sculpt('body', [E((0, 0, .45), 1, (.12, .3, .1)), E((0, -.3, .65), 1, (.07, .1, .12), (-.6, 0, 0)), E((0, -.38, .76), 1, (.06, .14, .07), (-.3, 0, 0))], rh, M_wood(), .008, uv=.1)
    for k in range(8): stick(f'mane{k}', (0, -.25 - k * .02, .6 + k * .025), (0, -.2 - k * .02, .66 + k * .025), .012, mat('KD_Mane', 0x8a4a2a, 0, .9), rh, 4)
    for k in range(6): stick(f'tail{k}', (0, .3, .48), ((k - 2.5) * .01, .45, .3), .008, mat('KD_Mane', 0x8a4a2a, 0, .9), rh, 4)
    rbox('saddle', (.25, .2, .04), (0, 0, .55), mat('KD_Saddle', 0xd81a3a, 0, .5), rh, .015)
    for s in (-1, 1):
        sphere(f'eye{s}', .012, (s * .055, -.42, .8), M_blackgloss(), rh, 10, 6)
        stick(f'handle{s}', (s * .05, -.34, .72), (s * .1, -.34, .72), .008, M_walnut(), rh, 6)
        sculpt(f'ear{s}', [E((s * .03, -.32, .88), 1, (.012, .012, .03))], rh, M_wood(), .003, uv=.03)
    D = 2.0
    clip(rh, 'rock', 'rotation_euler', [(0, (-.18, 0, 0)), (1.0, (.18, 0, 0)), (D, (-.18, 0, 0))])

# ================================================================ 3. high chair
def high_chair(rt):
    wm = mat('KD_Chair', 0xf6f6f2, 0, .35, coat=.4)
    for (x, y) in ((-.22, -.22), (.22, -.22), (-.22, .22), (.22, .22)): stick(f'leg{x}{y}', (x, y, 0), (x * .6, y * .6, .55), .02, wm, rt, 8)
    rbox('seat', (.32, .3, .04), (0, 0, .57), wm, rt, .01)
    rbox('back', (.32, .04, .4), (0, .15, .78), wm, rt, .015)
    for s in (-1, 1): rbox(f'arm{s}', (.03, .28, .15), (s * .16, 0, .66), wm, rt, .008)
    rbox('tray', (.45, .28, .03), (0, -.22, .75), M_p(1), rt, .02)
    rbox('footrest', (.25, .08, .02), (0, -.17, .32), wm, rt, .006)
    lathe('bowl', [(0, 0), (.05, 0), (.07, .04), (0, .04)], (-.08, -.24, .765), M_p(0), rt, 24)
    cyl('porridge', .062, .01, (-.08, -.24, .795), mat('KD_Porridge', 0xf6e8c8, 0, .7), rt, 24)
    sp = node('spoon', rt, (.08, -.24, .78), (0, 0, .4))
    stick('spoon_handle', (0, 0, 0), (.1, 0, 0), .005, M_p(2), sp, 6)
    sphere('spoon_bowl', .015, (-.01, 0, 0), M_p(2), sp, 12, 8, (1.3, 1, .4))
    for k in range(5): sphere(f'cheerio{k}', .006, (.1 + (k % 3) * .02, -.28 + (k // 3) * .03, .767), mat('KD_Cereal', 0xd8a050, 0, .6), rt, 8, 6, (1, 1, .5))
    D = 1.6
    clip(sp, 'feed', 'location', [(0, (.08, -.24, .78)), (.6, (.04, -.3, .95)), (1.0, (.0, -.35, 1.0)), (D, (.08, -.24, .78))])

# ================================================================ 4. block tower
def block_tower(rt):
    letters = 'KUROABCDEF'
    blocks = []
    rnd = random.Random(2)
    for k in range(8):
        b = node(f'block{k}', rt, (rnd.uniform(-.005, .005), rnd.uniform(-.005, .005), .03 + k * .062), (0, 0, rnd.uniform(-.1, .1)))
        rbox(f'cube{k}', (.06, .06, .06), (0, 0, 0), M_p(k), b, .006)
        text_mesh(f'letter{k}', letters[k], .04, (0, -.0305, -.013), mat('KD_Ink', [0xd81a3a, 0x1a5ad8, 0x2a9a3a][k % 3], 0, .5), b, .001)
        blocks.append(b)
    D = 2.0
    for k, b in enumerate(blocks):
        x, y, z = b.location
        fall = k * .06
        clip(b, 'topple', 'location', [(0, (x, y, z)), (.5, (x, y, z)), (1.2 + k * .03, (x + fall * 1.0 + k * .02, y - k * .01, .03)), (D, (x + fall + k * .02, y - k * .01, .03))])
        clip(b, 'topple', 'rotation_euler', [(0, b.rotation_euler[:]), (.5, b.rotation_euler[:]), (1.2 + k * .03, (0, 1.57 * (k % 2), k * .4)), (D, (0, 1.57 * (k % 2), k * .4))])
    rest(0)

# ================================================================ 5. toy train
def toy_train(rt):
    rm = M_wood()
    def track_pt(t):
        if t < .25: u = t / .25; return (-.3 + .6 * u, -.25)
        if t < .5: u = (t - .25) / .25; a = -math.pi / 2 + math.pi * u; return (.3 + .25 * math.cos(a), .25 * math.sin(a))
        if t < .75: u = (t - .5) / .25; return (.3 - .6 * u, .25)
        u = (t - .75) / .25; a = math.pi / 2 + math.pi * u; return (-.3 + .25 * math.cos(a), .25 * math.sin(a))
    for side in (-1, 1):
        pts = []
        for i in range(81):
            t = i / 80; x, y = track_pt(t)
            nx, ny = track_pt((t + .001) % 1)
            dx, dy = nx - x, ny - y; L = math.hypot(dx, dy) or 1
            pts.append(Vector((x - dy / L * .025 * side, y + dx / L * .025 * side, .012)))
        tube(f'groove_edge{side}', pts, .008, rm, rt, 6)
    for i in range(40):
        x, y = track_pt(i / 40)
        rbox(f'tie{i}', (.07, .015, .006), (x, y, .003), mat('KD_Tie', 0xb8885a, 0, .6), rt, .002, 1, (0, 0, math.atan2(*reversed([a - b for a, b in zip(track_pt((i / 40 + .001) % 1), (x, y))])) + math.pi / 2))
    cars = []
    for k in range(3):
        c = node(f'car{k}', rt, (0, 0, .02))
        rbox(f'car_body{k}', (.05, .09, .04), (0, 0, .03), [mat('KD_Engine', 0xd81a3a, 0, .4, coat=.5), M_p(1), M_p(2)][k], c, .008)
        if k == 0:
            cyl('chimney', .012, .04, (0, -.03, .05), M_blackgloss(), c, 12)
            rbox('cab', (.05, .035, .04), (0, .025, .065), mat('KD_Engine', 0xd81a3a, 0, .4), c, .006)
        for s in (-1, 1):
            for j in (-1, 1): cyl(f'wheel{k}{s}{j}', .012, .006, (s * .027, j * .03, .012), M_blackgloss(), c, 12, rot=(0, math.pi / 2, 0))
        cars.append(c)
    D = 6.0
    for k, c in enumerate(cars):
        keys, rots = [], []
        for i in range(49):
            t = (i / 48 - k * .045) % 1
            x, y = track_pt(t); nx, ny = track_pt((t + .002) % 1)
            keys.append((i * D / 48, (x, y, .02)))
            rots.append((i * D / 48, (0, 0, math.atan2(ny - y, nx - x) - math.pi / 2)))
        for j in range(1, len(rots)):
            while rots[j][1][2] - rots[j - 1][1][2] > math.pi: rots[j] = (rots[j][0], (0, 0, rots[j][1][2] - 2 * math.pi))
            while rots[j][1][2] - rots[j - 1][1][2] < -math.pi: rots[j] = (rots[j][0], (0, 0, rots[j][1][2] + 2 * math.pi))
        clip(c, 'loop', 'location', keys, linear=True)
        clip(c, 'loop', 'rotation_euler', rots, linear=True)

# ================================================================ 6. jack-in-the-box
def jack_box(rt):
    bx = mat('KD_JackBox', 0x1a5ad8, 0, .35, coat=.5)
    rbox('box', (.2, .2, .2), (0, 0, .1), bx, rt, .01)
    for k, c in enumerate((0xf6e08a, 0xd81a3a, 0x2a9a3a, 0xf6a8b8)):
        a = k * math.pi / 2
        rbox(f'panel{k}', (.15, .005, .15), (math.cos(a + math.pi / 2) * .101, math.sin(a + math.pi / 2) * .101, .1), mat(f'KD_Panel{k}', c, 0, .4), rt, .004, 1, (0, 0, a))
    cr = node('crank', rt, (.101, 0, .12))
    stick('crank_shaft', (0, 0, 0), (.04, 0, 0), .005, M_satin(), cr, 6)
    stick('crank_arm', (.04, 0, 0), (.04, 0, -.05), .005, M_satin(), cr, 6)
    sphere('crank_knob', .012, (.05, 0, -.05), mat('KD_Knob', 0xd81a3a, 0, .4), cr, 10, 6)
    lid = node('lid', rt, (0, .1, .2))
    rbox('lid_m', (.21, .21, .015), (0, -.1, .0075), bx, lid, .006)
    jk = node('jack', rt, (0, 0, .2))
    pts = [Vector((math.cos(t) * .035, math.sin(t) * .035, t * .006)) for t in [i * .3 for i in range(70)]]
    tube('spring', pts, .003, M_chrome(), jk, 6)
    hd = node('head', jk, (0, 0, .13))
    sphere('face', .05, (0, 0, .03), mat('KD_Face', 0xf6e0c8, 0, .5), hd, 20, 12)
    sphere('nose', .012, (0, -.05, .03), mat('KD_Red', 0xd81a3a, 0, .4), hd, 10, 6)
    for s in (-1, 1): sphere(f'eye{s}', .008, (s * .018, -.045, .045), M_blackgloss(), hd, 8, 6)
    lathe('hat', [(0, 0), (.05, 0), (0, .09)], (0, 0, .07), mat('KD_Hat', 0x8a3ad8, 0, .4), hd, 16)
    sphere('pom', .012, (0, 0, .16), mat('KD_Pom', 0xf6e08a, 0, .6), hd, 10, 6)
    torus('ruff', .045, .015, (0, 0, -.015), mat('KD_Ruff', 0xf6f6f2, 0, .7), hd, 24, 8)
    D = 2.0
    clip(cr, 'pop', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (6.28 * 2, 0, 0)), (D, (6.28 * 2, 0, 0))])
    clip(lid, 'pop', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.08, (-2.2, 0, 0)), (D, (-2.2, 0, 0))])
    clip(jk, 'pop', 'scale', [(0, (1, 1, .05)), (1.0, (1, 1, .05)), (1.15, (1, 1, 1.3)), (1.3, (1, 1, .85)), (1.45, (1, 1, 1.08)), (1.6, (1, 1, 1)), (D, (1, 1, 1))])
    clip(jk, 'pop', 'rotation_euler', [(0, (0, 0, 0)), (1.15, (.3, 0, 0)), (1.3, (-.2, .1, 0)), (1.5, (.08, 0, 0)), (D, (0, 0, 0))])
    rest(1.7)

# ================================================================ 7. shape sorter
def shape_sorter(rt):
    rbox('box', (.22, .22, .16), (0, 0, .08), M_p(2), rt, .02)
    rbox('lid', (.23, .23, .02), (0, 0, .17), M_p(1), rt, .01)
    for (x, y, kind) in ((-.05, -.05, 'c'), (.05, -.05, 's'), (-.05, .05, 't'), (.05, .05, 'st')):
        if kind == 'c': cyl(f'hole_{kind}', .025, .022, (x, y, .17), M_blackmatte(), rt, 20)
        elif kind == 's': rbox(f'hole_{kind}', (.045, .045, .022), (x, y, .17), M_blackmatte(), rt, .002)
        elif kind == 't': h = extrude_shape(f'hole_{kind}', [(-.025, -.02), (.025, -.02), (0, .025)], .022, M_blackmatte(), rt); h.location = (x, y, .17); h.rotation_euler = (math.pi / 2, 0, 0)
        else:
            pts = [(math.cos(i * math.pi / 5 + math.pi / 2) * (.026 if i % 2 == 0 else .012), math.sin(i * math.pi / 5 + math.pi / 2) * (.026 if i % 2 == 0 else .012)) for i in range(10)]
            h = extrude_shape(f'hole_{kind}', pts, .022, M_blackmatte(), rt); h.location = (x, y, .17); h.rotation_euler = (math.pi / 2, 0, 0)
    sh = node('shape', rt, (.25, -.15, .02))
    cyl('shape_cyl', .023, .04, (0, 0, -.02), M_p(0), sh, 20)
    rbox('loose_sq', (.042, .042, .04), (.25, .05, .02), M_p(3), rt, .004)
    t = extrude_shape('loose_tri', [(-.023, -.018), (.023, -.018), (0, .023)], .04, M_p(4), rt); t.location = (.2, .15, .02); t.rotation_euler = (math.pi / 2, 0, .5)
    D = 2.0
    clip(sh, 'drop', 'location', [(0, (.25, -.15, .02)), (.6, (-.05, -.05, .3)), (1.0, (-.05, -.05, .22)), (1.3, (-.05, -.05, .1)), (D, (-.05, -.05, .1))])
    clip(sh, 'drop', 'scale', [(0, (1, 1, 1)), (1.2, (1, 1, 1)), (1.3, (.01, .01, .01)), (D, (.01, .01, .01))], linear=True)
    rest(.9)

# ================================================================ 8. baby bath
def baby_bath(rt):
    lathe('tub', [(0, 0), (.25, 0), (.32, .22), (.33, .23), (.31, .23), (.24, .02), (0, .02)], (0, 0, 0), M_p(1), rt, 48).scale = (1.4, 1, 1)
    cyl('water', .3, .005, (0, 0, .18), mat('KD_Water', 0xc8eaff, 0, .02, transm=.7, alpha=.6, coat=1), rt, 48).scale = (1.4, 1, 1)
    for k in range(10): sphere(f'foam{k}', .025, (math.cos(k) * .25, math.sin(k * 1.3) * .15, .185), mat('KD_Foam', 0xffffff, 0, .9), rt, 10, 6, (1, 1, .5))
    toys = []
    for k, (x, y, c) in enumerate(((-.15, .05, 0xf6d21a), (.12, -.06, 0xf6a8b8), (.2, .1, 0xa8d8f6))):
        t = node(f'toy{k}', rt, (x, y, .18))
        sculpt(f'toy_m{k}', [E((0, 0, .02), 1, (.04, .03, .025)), E((.03, 0, .05), 1, (.02, .02, .02))], t, mat(f'KD_BathToy{k}', c, 0, .3, coat=.6), .003, uv=.03)
        sphere(f'toy_eye{k}', .004, (.045, .01, .056), M_blackgloss(), t, 6, 4)
        toys.append(t)
    rbox('towel', (.3, .2, .02), (.55, .1, .01), M_felt(0xf6c8d8), rt, .008)
    D = 3.0
    for k, t in enumerate(toys):
        x, y, z = t.location
        clip(t, 'bob', 'location', [(i * .375, (x + .02 * math.sin(i * .7 + k), y + .02 * math.cos(i * .6 + k), .18 + .006 * math.sin(i * 2 + k))) for i in range(9)])
        clip(t, 'bob', 'rotation_euler', [(i * .375, (.1 * math.sin(i * 2 + k), .1 * math.cos(i * 1.7 + k), .3 * math.sin(i * .5 + k))) for i in range(9)])

# ================================================================ 9. star night-light
def night_light(rt):
    lathe('base', [(0, 0), (.08, 0), (.07, .04), (0, .04)], (0, 0, 0), M_p(4), rt, 32)
    nl = node('dome', rt, (0, 0, .04))
    sphere('dome_m', .08, (0, 0, .06), mat('KD_Dome', 0x6a8ad8, 0, .2, emit=0x4a6ad8, emit_s=.6, alpha=.85), nl, 32, 16)
    for k in range(14):
        th = k * 2.39; ph = .2 + (k % 4) * .3
        d = Vector((math.cos(th) * math.cos(ph), math.sin(th) * math.cos(ph), math.sin(ph)))
        pts = [(math.cos(i * math.pi / 5 + math.pi / 2) * (.014 if i % 2 == 0 else .006), math.sin(i * math.pi / 5 + math.pi / 2) * (.014 if i % 2 == 0 else .006)) for i in range(10)]
        s = extrude_shape(f'star{k}', pts, .003, M_glow('KD_Star', 0xfff2a8, 8), nl); s.location = tuple(d * .081 + Vector((0, 0, .06)))
        s.rotation_mode = 'QUATERNION'; s.rotation_quaternion = Vector((0, -1, 0)).rotation_difference(d)
    pr = node('projected', rt, (0, 0, 0))
    for k in range(18):
        a = k * 2.39; r = .15 + (k % 5) * .05
        sphere(f'proj{k}', .012, (math.cos(a) * r, math.sin(a) * r, .002), M_glow('KD_ProjStar', 0xfff2a8, 3), pr, 6, 4, (1, 1, .1))
    D = 8.0
    clip(nl, 'rotate', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * math.pi))], linear=True)
    clip(pr, 'rotate', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * math.pi))], linear=True)

# ================================================================ 10. dollhouse
def dollhouse(rt):
    wm = M_p(0)
    rbox('floor0', (.7, .4, .03), (0, 0, .015), M_wood(), rt, .006)
    rbox('floor1', (.7, .4, .02), (0, 0, .33), M_wood(), rt, .006)
    rbox('back', (.7, .02, .6), (0, .19, .3), mat('KD_Wallpaper', 0xf6e8d8, 0, .6), rt, .004)
    for s in (-1, 1): rbox(f'side{s}', (.02, .4, .6), (s * .34, 0, .3), wm, rt, .006)
    rbox('divider', (.02, .38, .3), (0, 0, .48), mat('KD_Wallpaper', 0xf6e8d8, 0, .6), rt, .004)
    for s in (-1, 1): rbox(f'roof{s}', (.42, .44, .02), (s * .18, 0, .73), mat('KD_Roof', 0xd84a5a, 0, .5), rt, .006, 2, (0, s * .7, 0))
    g = extrude_shape('gable', [(-.35, 0), (.35, 0), (0, .25)], .02, wm, rt); g.location = (0, .19, .6)
    rbox('bed', (.15, .2, .05), (-.2, .05, .36), M_p(1), rt, .01)
    rbox('table', (.1, .1, .08), (.15, 0, .07), M_wood(), rt, .006)
    rbox('sofa', (.2, .08, .08), (-.15, .1, .07), M_p(3), rt, .02)
    lathe('lamp', [(0, 0), (.02, 0), (.005, .08), (.03, .1), (.02, .14), (0, .14)], (.2, .1, .34), M_p(2), rt, 12)
    for k in range(2):
        f = node(f'figure{k}', rt, (-.05 + k * .12, -.05, .03 + .31 * k))
        sculpt(f'fig{k}', [E((0, 0, .04), 1, (.015, .012, .04)), E((0, 0, .095), 1, (.015, .015, .015))], f, M_p(4 + k), .002, uv=.03)
    fr = node('front', rt, (-.35, -.21, 0))
    rbox('front_m', (.7, .02, .6), (.35, 0, .3), wm, fr, .006)
    for (x, z) in ((.18, .45), (.52, .45), (.18, .15)): rbox(f'win{x}{z}', (.12, .022, .1), (x, 0, z), mat('KD_Win', 0xa8d8f6, 0, .1, coat=.8), fr, .004)
    rbox('door', (.1, .022, .2), (.52, 0, .1), M_wood(), fr, .004)
    D = 2.0
    clip(fr, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.2, (0, 0, -1.9)), (D, (0, 0, -1.9))])
    rest(1.5)

# ================================================================ 11. ball pit
def ball_pit(rt):
    torus('rim', .6, .1, (0, 0, .25), M_felt(0x8ac8f0), rt, 48, 16).scale = (1, 1, 2.5)
    cyl('floor', .6, .03, (0, 0, 0), M_felt(0x8ac8f0), rt, 48)
    rnd = random.Random(7)
    cols = [0xd81a3a, 0x1a5ad8, 0xf6d21a, 0x2ac86a, 0xf28a1a]
    grp = node('balls', rt, (0, 0, 0))
    for k in range(160):
        a = rnd.uniform(0, 2 * math.pi); r = math.sqrt(rnd.uniform(0, 1)) * .5
        z = .06 + (k // 60) * .07 + rnd.uniform(0, .04)
        sphere(f'b{k}', .04, (math.cos(a) * r, math.sin(a) * r, z), mat(f'KD_Ball{k % 5}', cols[k % 5], 0, .25, coat=.6), grp, 12, 8)
    D = 2.0
    clip(grp, 'jiggle', 'location', [(i * .25, (.005 * math.sin(i * 2), .005 * math.cos(i * 1.7), .008 * abs(math.sin(i * 1.3)))) for i in range(9)])

# ================================================================ 12. stacking rings
def stacking_rings(rt):
    lathe('base', [(0, 0), (.08, 0), (.07, .03), (0, .03)], (0, 0, 0), M_p(1), rt, 32)
    lathe('peg', [(0, 0), (.018, 0), (.016, .2), (.025, .23), (0, .26)], (0, 0, .03), M_p(2), rt, 24)
    rings = []
    for k in range(5):
        r = node(f'ring{k}', rt, (0, 0, .045 + k * .035))
        torus(f'ring_m{k}', .055 - k * .007, .017, (0, 0, 0), M_p(k), r, 32, 12).scale = (1, 1, .9)
        rings.append(r)
    D = 2.0
    top = rings[-1]
    clip(top, 'stack', 'location', [(0, (.25, -.1, .017)), (.6, (.1, -.04, .35)), (1.0, (0, 0, .3)), (1.4, (0, 0, .045 + 4 * .035)), (D, (0, 0, .045 + 4 * .035))])
    clip(top, 'stack', 'rotation_euler', [(0, (math.pi / 2, 0, 0)), (.6, (.6, 0, 0)), (1.0, (0, 0, 0)), (D, (0, 0, 0))])
    rest(.3)

for _k in ('crib_mobile', 'rocking_horse', 'high_chair', 'block_tower', 'toy_train', 'jack_box', 'shape_sorter', 'baby_bath', 'night_light', 'dollhouse',
           'ball_pit', 'stacking_rings'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('crib_mobile', 'rocking_horse', 'high_chair', 'block_tower', 'toy_train', 'jack_box', 'shape_sorter', 'baby_bath',
                                            'night_light', 'dollhouse', 'ball_pit', 'stacking_rings')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
