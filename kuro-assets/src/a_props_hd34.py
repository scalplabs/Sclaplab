"""Props HD batch 34 (carnival & circus): high striker (puck shoots up, bell rings), dunk tank (seat drops, splash), whack-a-mole (moles pop),
ring toss (ring flies onto bottle), balloon dart wall (balloon pops), duck pond game (ducks circle), prize shelf with plush (dangling sway),
bumper car (bumps & rebounds), circus podium with juggling clubs (clubs juggle), unicycle (wheel spins), cannon with confetti (fires),
big top tent mini (flag waves).  run: python3 a_props_hd34.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E

def M_red(): return mat('CV_Red', 0xd81a2a, 0, .3, coat=.6)
def M_yel(): return mat('CV_Yellow', 0xf6c81a, 0, .3, coat=.6)
def M_blu(): return mat('CV_Blue', 0x1a5ad8, 0, .3, coat=.6)
def stripes_box(name, size, loc, parent, cols, n=8, axis=0):
    sx, sy, sz = size
    for k in range(n):
        if axis == 0: rbox(f'{name}{k}', (sx / n, sy, sz), (loc[0] - sx / 2 + (k + .5) * sx / n, loc[1], loc[2]), cols[k % len(cols)], parent, .002, 1)
        else: rbox(f'{name}{k}', (sx, sy, sz / n), (loc[0], loc[1], loc[2] - sz / 2 + (k + .5) * sz / n), cols[k % len(cols)], parent, .002, 1)

# ================================================================ 1. high striker
def high_striker(rt):
    rbox('base', (.6, .5, .15), (0, 0, .075), M_red(), rt, .02)
    cyl('pad', .12, .05, (0, -.12, .15), M_blackgloss(), rt, 24)
    stripes_box('tower', (.18, .1, 2.4), (0, .12, 1.35), rt, [M_red(), mat('CV_White', 0xf6f6f2, 0, .3)], 12, 1)
    for k in range(6): text_mesh(f'scale{k}', ['WEAK', 'OK', 'GOOD', 'GREAT', 'HERO', 'KURO!'][k], .04, (0, .068, .4 + k * .38), M_yel(), rt, .001)
    stick('rail', (0, .06, .2), (0, .06, 2.5), .006, M_chrome(), rt, 6)
    bl = node('bell', rt, (0, .1, 2.6))
    lathe('bell_m', [(0, 0), (.1, .0), (.08, .06), (.04, .12), (0, .13)], (0, 0, 0), M_gold(), bl, 24).rotation_euler = (math.pi, 0, 0)
    pk = node('puck', rt, (0, .04, .25))
    cyl('puck_m', .04, .05, (0, 0, 0), M_blu(), pk, 16, rot=(math.pi / 2, 0, 0))
    hm = node('mallet', rt, (.35, -.25, .0), (0, 0, 0))
    stick('mallet_handle', (0, 0, 0), (0, 0, .9), .02, M_walnut(), hm, 8)
    cyl('mallet_head', .08, .3, (-.15, 0, .9), M_walnut(), hm, 20, rot=(0, math.pi / 2, 0))
    D = 2.0
    clip(pk, 'strike', 'location', [(0, (0, .04, .25)), (.3, (0, .04, .25)), (.8, (0, .04, 2.45)), (1.4, (0, .04, .25)), (D, (0, .04, .25))])
    clip(bl, 'strike', 'rotation_euler', [(i * .05, ((.25 * math.sin(i * 2) * math.exp(-(i - 16) * .2)) if i >= 16 else 0, 0, 0)) for i in range(41)], linear=True)
    clip(hm, 'strike', 'rotation_euler', [(0, (0, -1.2, 0)), (.3, (0, .3, 0)), (.5, (0, .2, 0)), (D, (0, -1.2, 0))])
    rest(.8)

# ================================================================ 2. dunk tank
def dunk_tank(rt):
    tk = mat('CV_TankGlass', 0xffffff, 0, .02, transm=.9, alpha=.3, double=True)
    rbox('tank_glass', (1.2, .9, 1.0), (0, 0, .5), tk, rt, .02)
    rbox('tank_floor', (1.2, .9, .04), (0, 0, .02), M_blu(), rt, .01)
    for (x, y) in ((-.6, -.45), (.6, -.45), (-.6, .45), (.6, .45)): stick(f'frame{x}{y}', (x, y, 0), (x, y, 1.6), .025, M_red(), rt, 8)
    for z in (1.0, 1.6):
        stick(f'top_f{z}', (-.6, -.45, z), (.6, -.45, z), .02, M_red(), rt, 8)
        stick(f'top_b{z}', (-.6, .45, z), (.6, .45, z), .02, M_red(), rt, 8)
    wt = node('water', rt, (0, 0, .75))
    rbox('water_m', (1.15, .85, .02), (0, 0, 0), mat('CV_Water', 0x5ab8e8, 0, .02, transm=.7, alpha=.7, coat=1), wt, .005)
    st = node('seat', rt, (-.55, 0, 1.05))
    rbox('seat_m', (.6, .4, .05), (.3, 0, 0), M_yel(), st, .01)
    rbox('target_arm', (.6, .04, .04), (.9, -.47, 1.3), M_red(), rt, .01)
    tg = node('target', rt, (1.25, -.47, 1.3))
    for k, (r, c) in enumerate(((.15, M_red()), (.1, mat('CV_White', 0xf6f6f2, 0, .3)), (.05, M_red()))): cyl(f'tg{k}', r, .02 + k * .002, (0, 0, 0), c, tg, 32, rot=(math.pi / 2, 0, 0))
    sp = node('splash', rt, (0, 0, .78))
    for k in range(14):
        a = k * .45
        sphere(f'spl{k}', .04, (math.cos(a) * .25, math.sin(a) * .2, .05 + (k % 3) * .08), mat('CV_Splash', 0xc8eaff, 0, .02, transm=.7, alpha=.7), sp, 10, 6, (1, 1, 1.5))
    D = 2.0
    clip(tg, 'dunk', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.4, (-.5, 0, 0)), (.6, (0, 0, 0)), (D, (0, 0, 0))])
    clip(st, 'dunk', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (.6, (0, 1.4, 0)), (D, (0, 1.4, 0))])
    clip(sp, 'dunk', 'scale', [(0, (.01, .01, .01)), (.6, (.01, .01, .01)), (.8, (1.4, 1.4, 1.6)), (1.2, (2, 2, .3)), (1.3, (.01, .01, .01)), (D, (.01, .01, .01))])
    clip(wt, 'dunk', 'location', [(i * .1, (0, 0, .75 + (.02 * math.sin(i * 2) * math.exp(-(i - 6) * .2) if i >= 6 else 0))) for i in range(21)])
    rest(.8)

# ================================================================ 3. whack-a-mole
def whack_a_mole(rt):
    rbox('cabinet', (.8, .6, .7), (0, 0, .35), M_yel(), rt, .03)
    rbox('top', (.85, .65, .04), (0, 0, .72), M_red(), rt, .015)
    rbox('marquee', (.8, .08, .3), (0, .3, .9), M_blu(), rt, .02)
    text_mesh('marquee_txt', 'WHACK!', .09, (0, .258, .88), M_glow('CV_Neon', 0xffe21a, 4), rt, .002)
    moles = []
    for k in range(6):
        x, y = -.25 + (k % 3) * .25, -.12 + (k // 3) * .22
        cyl(f'hole{k}', .07, .01, (x, y, .74), M_blackmatte(), rt, 24)
        m = node(f'mole{k}', rt, (x, y, .66))
        sculpt(f'mole_body{k}', [E((0, 0, 0), 1, (.055, .055, .07)), E((0, -.04, .02), 1, (.02, .015, .012))], m, mat('CV_Mole', 0x8a5a3a, 0, .6), .006, uv=.05)
        sphere(f'mole_nose{k}', .012, (0, -.06, .02), mat('CV_Nose', 0xf28aa8, 0, .4), m, 10, 6)
        for s in (-1, 1): sphere(f'mole_eye{k}{s}', .008, (s * .02, -.048, .045), M_blackgloss(), m, 8, 6)
        moles.append(m)
    hm = node('hammer', rt, (.5, -.3, .85))
    stick('h_handle', (0, 0, 0), (0, 0, .35), .015, M_red(), hm, 8)
    cyl('h_head', .05, .16, (-.08, 0, .35), mat('CV_Foam', 0xf6c81a, 0, .8), hm, 20, rot=(0, math.pi / 2, 0))
    D = 2.0
    for k, m in enumerate(moles):
        t0 = (k * .37) % 1.6
        x, y = m.location.x, m.location.y
        clip(m, 'pop', 'location', [(0, (x, y, .66)), (t0, (x, y, .66)), (t0 + .1, (x, y, .78)), (t0 + .35, (x, y, .78)), (min(D, t0 + .45), (x, y, .66)), (D, (x, y, .66))])
    clip(hm, 'pop', 'rotation_euler', [(i * .25, (0, (-.9 if i % 2 else .2), 0)) for i in range(9)])
    rest(.45)

# ================================================================ 4. ring toss
def ring_toss(rt):
    rbox('table', (1.0, .7, .05), (0, 0, .75), M_red(), rt, .01)
    for k in range(4): stick(f'tleg{k}', ((k % 2 - .5) * .9, (k // 2 - .5) * .6, 0), ((k % 2 - .5) * .9, (k // 2 - .5) * .6, .73), .02, M_walnut(), rt, 6)
    cols = [0x2ac86a, 0x8ac8f0, 0x5a8a3a, 0xc8a05a]
    for i in range(5):
        for j in range(3):
            lathe(f'bottle{i}{j}', [(0, 0), (.035, 0), (.035, .14), (.014, .2), (.012, .25), (0, .25)], (-.36 + i * .18, -.2 + j * .2, .775), mat(f'CV_Bottle{(i + j) % 4}', cols[(i + j) % 4], 0, .05, transm=.7), rt, 16)
    rg = node('ring', rt, (0, -1.0, 1.0))
    torus('ring_m', .05, .006, (0, 0, 0), mat('CV_Ring', 0xd81a5a, 0, .3), rg, 32, 6)
    D = 1.6
    clip(rg, 'toss', 'location', [(0, (0, -1.0, 1.0)), (.5, (.0, -.5, 1.35)), (1.0, (0, -.2, 1.06)), (1.1, (0, -.2, .96)), (D, (0, -.2, .96))])
    clip(rg, 'toss', 'rotation_euler', [(0, (.6, 0, 0)), (.5, (.3, 0, 6)), (1.0, (0, 0, 12)), (1.1, (.1, 0, 12.3)), (1.3, (0, 0, 12.3)), (D, (0, 0, 12.3))])
    rest(1.3)

# ================================================================ 5. balloon dart wall
def balloon_wall(rt):
    rbox('board', (1.4, .08, 1.0), (0, 0, .9), mat('CV_Cork', 0xc89a5a, 0, .9, ntex='sand_nrm.jpg', nstr=2), rt, .02)
    rbox('frame', (1.5, .1, .06), (0, 0, 1.43), M_red(), rt, .01)
    for s in (-1, 1): stick(f'post{s}', (s * .72, 0, 0), (s * .72, 0, 1.45), .03, M_red(), rt, 8)
    cols = [0xd81a2a, 0x1a5ad8, 0xf6c81a, 0x2ac86a, 0xc83ad8, 0xf28a1a]
    pop = None
    for i in range(6):
        for j in range(4):
            b = node(f'balloon{i}{j}', rt, (-.55 + i * .22, -.08, .55 + j * .22))
            sphere(f'bal_m{i}{j}', .07, (0, 0, 0), mat(f'CV_Bal{(i + j) % 6}', cols[(i + j) % 6], 0, .15, coat=1), b, 20, 12, (1, .9, 1.15))
            cyl(f'knot{i}{j}', .01, .015, (0, 0, -.09), mat(f'CV_Bal{(i + j) % 6}', cols[(i + j) % 6], 0, .15), b, 8)
            if (i, j) == (2, 2): pop = b
    dt = node('dart', rt, (-.1, -1.2, 1.1), (-math.pi / 2, 0, 0))
    stick('dart_body', (0, 0, 0), (0, 0, -.12), .004, M_chrome(), dt, 6)
    cyl('dart_tip', .004, .02, (0, 0, 0), M_satin(), dt, 6, r2=.0005)
    for k in range(3): rbox(f'dart_fl{k}', (.002, .02, .03), (math.cos(k * 2.1) * .005, math.sin(k * 2.1) * .005, -.11), M_yel(), dt, .001, 1, (0, 0, k * 2.1))
    pc = node('pop_fx', rt, (-.11, -.12, .99))
    for k in range(10):
        a = k * .628
        rbox(f'shard{k}', (.03, .002, .02), (math.cos(a) * .08, -.02, math.sin(a) * .08), mat('CV_Bal0', cols[0], 0, .15), pc, .001, 1, (0, a, 0))
    D = 1.6
    clip(dt, 'throw', 'location', [(0, (-.1, -1.2, 1.1)), (.5, (-.11, -.15, .99)), (D, (-.11, -.15, .99))])
    clip(pop, 'throw', 'scale', [(0, (1, 1, 1)), (.5, (1, 1, 1)), (.52, (.01, .01, .01)), (D, (.01, .01, .01))], linear=True)
    clip(pc, 'throw', 'scale', [(0, (.01, .01, .01)), (.5, (.01, .01, .01)), (.6, (1.5, 1.5, 1.5)), (.8, (.01, .01, .01)), (D, (.01, .01, .01))])
    rest(.3)

# ================================================================ 6. duck pond game
def duck_pond(rt):
    lathe('pool', [(0, 0), (.6, 0), (.62, .3), (.66, .32), (.58, .32), (.56, .02), (0, .02)], (0, 0, 0), M_blu(), rt, 48)
    cyl('water', .57, .01, (0, 0, .24), mat('CV_PondWater', 0x5ab8e8, 0, .02, transm=.6, coat=1), rt, 48)
    lathe('island', [(0, 0), (.15, 0), (.13, .32), (0, .34)], (0, 0, 0), M_yel(), rt, 24)
    rot = node('ring', rt, (0, 0, .25))
    for k in range(8):
        a = k * math.pi / 4
        d = node(f'duck{k}', rot, (math.cos(a) * .38, math.sin(a) * .38, 0), (0, 0, a + math.pi / 2))
        sculpt(f'duck_m{k}', [E((0, 0, .03), 1, (.05, .035, .03)), E((.035, 0, .07), 1, (.025, .025, .025)), E((-.045, 0, .045), 1, (.015, .02, .015))], d, mat('CV_Duck', 0xf6d21a, 0, .3, coat=.6), .005, uv=.05)
        sculpt(f'duck_beak{k}', [E((.065, 0, .067), 1, (.014, .01, .006))], d, mat('CV_Beak', 0xf28a1a, 0, .3), .002, uv=.03)
        cyl(f'duck_num{k}', .012, .002, (-.02, 0, .061), mat('CV_Tag', 0xffffff, 0, .4), d, 12)
    D = 6.0
    clip(rot, 'circle', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * math.pi))], linear=True)

# ================================================================ 7. prize shelf
def prize_shelf(rt):
    for k in range(3): rbox(f'shelf{k}', (1.4, .35, .04), (0, 0, .5 + k * .5), mat('CV_Shelf', 0xf6f6f2, 0, .4), rt, .01)
    for s in (-1, 1): rbox(f'side{s}', (.04, .35, 1.6), (s * .7, 0, .8), M_red(), rt, .01)
    rbox('back', (1.4, .02, 1.6), (0, .17, .8), M_yel(), rt, .01)
    cols = [0xf28aa8, 0x8ac8f0, 0xf6d21a, 0xa8e08a, 0xc8a8f0]
    toys = []
    for row in range(3):
        for k in range(5):
            c = cols[(k + row) % 5]
            x = -.56 + k * .28; z = .52 + row * .5
            t = node(f'plush{row}{k}', rt, (x, 0, z))
            pm = mat(f'CV_Plush{(k + row) % 5}', c, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=2.5)
            sculpt(f'plush_m{row}{k}', [E((0, 0, .08), 1, (.08, .07, .08)), E((0, 0, .2), 1, (.07, .065, .065))] + [E((s * .055, 0, .26), 1, (.025, .02, .03)) for s in (-1, 1)] + [E((s * .07, -.02, .1), 1, (.025, .025, .04)) for s in (-1, 1)], t, pm, .011, uv=.05)
            for s in (-1, 1): sphere(f'plush_eye{row}{k}{s}', .01, (s * .025, -.06, .21), M_blackgloss(), t, 8, 6)
            sphere(f'plush_nose{row}{k}', .01, (0, -.068, .19), mat('CV_PNose', 0x3a2a2a, 0, .5), t, 8, 6)
            toys.append(t)
    big = node('giant_bear', rt, (0, -.3, 0))
    sculpt('giant_m', [E((0, 0, .3), 1, (.28, .22, .3)), E((0, 0, .7), 1, (.22, .2, .2))] + [E((s * .17, 0, .87), 1, (.07, .05, .07)) for s in (-1, 1)], big, mat('CV_Giant', 0xd8a878, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=2.5), .012, uv=.1)
    for s in (-1, 1): sphere(f'giant_eye{s}', .025, (s * .07, -.19, .74), M_blackgloss(), big, 12, 8)
    rbox('ribbon', (.2, .04, .06), (0, -.2, .55), M_red(), big, .02)
    D = 3.0
    for k, t in enumerate(toys):
        clip(t, 'sway', 'rotation_euler', [(i * .375, (0, .04 * math.sin(i * .8 + k), .03 * math.cos(i + k))) for i in range(9)])

# ================================================================ 8. bumper car
def bumper_car(rt):
    bc = node('car', rt, (0, 0, 0))
    rbox('chassis', (.9, 1.4, .25), (0, 0, .2), M_red(), bc, .1, 4)
    torus('bumper', .55, .08, (0, 0, .12), M_blackgloss(), bc, 48, 12).scale = (.9, 1.35, 1)
    rbox('seat', (.6, .35, .4), (0, .3, .45), mat('CV_Seat', 0x1a1a1e, 0, .5, ntex='leather_black_nrm.jpg'), bc, .05)
    rbox('dash', (.7, .3, .2), (0, -.4, .4), M_red(), bc, .06)
    stick('steer_col', (0, -.35, .45), (0, -.2, .65), .02, M_satin(), bc, 8)
    torus('wheel', .13, .015, (0, -.18, .66), M_blackgloss(), bc, 32, 8, (1.2, 0, 0))
    stick('pole', (0, .6, .3), (0, .6, 2.2), .02, M_chrome(), bc, 8)
    sculpt('spark', [E((0, .6, 2.25), 1, (.04, .04, .04))], bc, M_glow('CV_Spark', 0x8ad0ff, 15), .005, uv=.05)
    text_mesh('num', '7', .2, (0, -.71, .22), M_yel(), bc, .003)
    for s in (-1, 1): sphere(f'headlight{s}', .04, (s * .25, -.69, .28), M_glow('CV_Lamp', 0xfff2c8, 5), bc, 12, 8, (1, .5, 1))
    D = 2.0
    clip(bc, 'bump', 'location', [(0, (0, .3, 0)), (.6, (0, -.3, 0)), (.7, (0, -.1, 0)), (1.2, (.15, .25, 0)), (D, (0, .3, 0))])
    clip(bc, 'bump', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, .2)), (.75, (.05, 0, .35)), (1.2, (0, 0, -.2)), (D, (0, 0, 0))])

# ================================================================ 9. juggling podium
def juggle_podium(rt):
    lathe('podium', [(0, 0), (.4, 0), (.35, .4), (.4, .45), (0, .45)], (0, 0, 0), M_red(), rt, 40)
    for k in range(12):
        a = k * math.pi / 6
        cyl(f'stud{k}', .025, .02, (math.cos(a) * .37, math.sin(a) * .37, .22), M_gold(), rt, 12, rot=(0, math.pi / 2, a))
    stars = [(math.cos(i * math.pi / 5 + math.pi / 2) * (.12 if i % 2 == 0 else .05), math.sin(i * math.pi / 5 + math.pi / 2) * (.12 if i % 2 == 0 else .05)) for i in range(10)]
    st = extrude_shape('star', stars, .01, M_yel(), rt); st.location = (0, 0, .455); st.rotation_euler = (math.pi / 2, 0, 0)
    clubs = []
    for k, c in enumerate((M_red(), M_blu(), M_yel())):
        cl = node(f'club{k}', rt, (0, 0, .5))
        lathe(f'club_m{k}', [(0, 0), (.012, 0), (.012, .1), (.035, .25), (.03, .35), (0, .37)], (0, 0, -.18), c, cl, 16)
        torus(f'club_band{k}', .02, .004, (0, 0, -.04), mat('CV_White', 0xf6f6f2, 0, .3), cl, 16, 4)
        clubs.append(cl)
    D = 1.5
    for k, cl in enumerate(clubs):
        keys = []
        for i in range(13):
            t = (i / 12 + k / 3) % 1
            x = .25 * math.cos(2 * math.pi * t)
            z = .9 + .6 * math.sin(math.pi * t) if t < .5 else .9 + .6 * math.sin(math.pi * t) * .2
            keys.append((i * D / 12, (x, 0, 1.0 + .5 * math.sin(2 * math.pi * t) ** 2 + (.4 if t < .5 else 0) * math.sin(2 * math.pi * t))))
        clip(cl, 'juggle', 'location', keys)
        clip(cl, 'juggle', 'rotation_euler', [(0, (0, 2 * k, 0)), (D, (0, 2 * k + 4 * math.pi, 0))], linear=True)

# ================================================================ 10. unicycle
def unicycle(rt):
    uc = node('unicycle', rt, (0, 0, 0))
    wh = node('wheel', uc, (0, 0, .25))
    torus('tire', .23, .025, (0, 0, 0), M_rubber(), wh, 48, 12, (0, math.pi / 2, 0))
    torus('rim', .205, .008, (0, 0, 0), M_chrome(), wh, 48, 8, (0, math.pi / 2, 0))
    for k in range(18): stick(f'spoke{k}', (0, 0, 0), (0, math.cos(k * .349) * .2, math.sin(k * .349) * .2), .0015, M_chrome(), wh, 3)
    cr = node('cranks', wh, (0, 0, 0))
    for s in (-1, 1):
        stick(f'crank{s}', (s * .04, 0, 0), (s * .05, 0, s * .12), .008, M_satin(), cr, 6)
        rbox(f'pedal{s}', (.08, .1, .02), (s * .08, 0, s * .12), M_blackmatte(), cr, .006)
    for s in (-1, 1): stick(f'fork{s}', (s * .035, 0, .25), (s * .02, 0, .7), .012, M_red(), uc, 8)
    stick('seatpost', (0, 0, .7), (0, 0, .95), .012, M_chrome(), uc, 8)
    sculpt('saddle', [E((0, .0, .98), 1, (.06, .13, .03))], uc, mat('CV_Saddle', 0x1a1a1e, 0, .5, ntex='leather_black_nrm.jpg'), .004, uv=.05)
    D = 2.0
    clip(wh, 'roll', 'rotation_euler', [(0, (0, 0, 0)), (D, (-2 * math.pi, 0, 0))], linear=True)
    clip(uc, 'roll', 'location', [(0, (0, .7, 0)), (D, (0, -.7, 0))])
    clip(uc, 'roll', 'rotation_euler', [(i * .25, (.05 * math.sin(i * 1.7), .06 * math.sin(i * 1.3), 0)) for i in range(9)])
    rest(1.0)

# ================================================================ 11. confetti cannon
def confetti_cannon(rt):
    cg = node('carriage', rt, (0, 0, 0))
    rbox('base', (.5, .9, .1), (0, 0, .25), M_red(), cg, .02)
    for s in (-1, 1):
        w = node(f'wheel{s}', cg, (s * .3, .1, .25))
        torus(f'wrim{s}', .22, .02, (0, 0, 0), M_yel(), w, 32, 8, (0, math.pi / 2, 0))
        for k in range(8): stick(f'wspoke{s}{k}', (0, 0, 0), (0, math.cos(k * .785) * .21, math.sin(k * .785) * .21), .012, M_yel(), w, 6)
    br = node('barrel', cg, (0, 0, .45), (-.6, 0, 0))
    lathe('barrel_m', [(0, 0), (.13, 0), (.12, .3), (.1, .8), (.12, .85), (.12, .9), (.08, .9), (.08, .05), (0, .05)], (0, 0, -.2), M_blu(), br, 32)
    for k in range(3): torus(f'band{k}', .125 - k * .008, .012, (0, 0, .05 + k * .3), M_gold(), br, 32, 6)
    cf = node('confetti', br, (0, 0, .75))
    rnd = random.Random(3)
    cols = [0xd81a2a, 0x1a5ad8, 0xf6c81a, 0x2ac86a, 0xc83ad8, 0xf28aa8]
    for k in range(40):
        rbox(f'conf{k}', (.03, .003, .02), (rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), rnd.uniform(0, .8)), mat(f'CV_Conf{k % 6}', cols[k % 6], 0, .4, double=True), cf, .001, 1, (rnd.uniform(0, 3), rnd.uniform(0, 3), 0))
    puff = node('smoke', br, (0, 0, .72))
    sphere('smoke_m', .15, (0, 0, .1), mat('CV_Smoke', 0xf2f2f2, 0, 1, alpha=.4), puff, 16, 10)
    D = 2.0
    clip(cf, 'fire', 'scale', [(0, (.01, .01, .01)), (.3, (.01, .01, .01)), (.6, (.8, .8, .8)), (1.6, (2, 2, 2.2)), (D, (2.2, 2.2, 2.4))])
    clip(cf, 'fire', 'location', [(0, (0, 0, .75)), (.3, (0, 0, .75)), (D, (0, 0, 1.4))])
    clip(puff, 'fire', 'scale', [(0, (.01, .01, .01)), (.3, (.01, .01, .01)), (.45, (1.2, 1.2, 1.2)), (1.0, (2, 2, 2)), (1.2, (.01, .01, .01)), (D, (.01, .01, .01))])
    clip(br, 'fire', 'rotation_euler', [(0, (-.6, 0, 0)), (.3, (-.6, 0, 0)), (.4, (-.48, 0, 0)), (.7, (-.6, 0, 0)), (D, (-.6, 0, 0))])
    rest(1.0)

# ================================================================ 12. mini big-top tent
def big_top(rt):
    N = 16
    R, H, P = 1.2, .9, 1.9
    for k in range(N):
        a0, a1 = k * 2 * math.pi / N, (k + 1) * 2 * math.pi / N
        c = M_red() if k % 2 else mat('CV_White', 0xf6f6f2, 0, .3)
        mesh_obj(f'wall{k}', [(math.cos(a0) * R, math.sin(a0) * R, 0), (math.cos(a1) * R, math.sin(a1) * R, 0), (math.cos(a1) * R, math.sin(a1) * R, H), (math.cos(a0) * R, math.sin(a0) * R, H)], [(0, 1, 2, 3)], c, rt)
        mesh_obj(f'roof{k}', [(math.cos(a0) * R * 1.05, math.sin(a0) * R * 1.05, H), (math.cos(a1) * R * 1.05, math.sin(a1) * R * 1.05, H), (0, 0, P)], [(0, 1, 2)], c, rt)
        tube(f'scallop{k}', [Vector((math.cos(a0) * R * 1.06, math.sin(a0) * R * 1.06, H)), Vector((math.cos((a0 + a1) / 2) * R * 1.08, math.sin((a0 + a1) / 2) * R * 1.08, H - .1)), Vector((math.cos(a1) * R * 1.06, math.sin(a1) * R * 1.06, H))], .02, M_yel(), rt, 6)
    door = extrude_shape('door', [(-.3, 0), (.3, 0), (.3, .5), (0, .7), (-.3, .5)], .02, mat('CV_Dark', 0x1a0e0a, 0, 1), rt); door.location = (0, -R - .005, 0)
    stick('mast', (0, 0, P), (0, 0, P + .3), .015, M_gold(), rt, 8)
    fl = node('flag', rt, (0, 0, P + .28))
    mesh_obj('flag_m', [(0, 0, 0), (.25, 0, -.06), (0, 0, -.12)], [(0, 1, 2)], mat('CV_Flag', 0xf6c81a, 0, .5, double=True), fl)
    text_mesh('sign', 'KURO CIRCUS', .09, (0, -R - .03, .8), M_yel(), rt, .002)
    D = 1.0
    clip(fl, 'wave', 'rotation_euler', [(i * .125, (0, 0, .25 * math.sin(i * math.pi / 4))) for i in range(9)])
    clip(fl, 'wave', 'scale', [(i * .125, (1, 1 + .5 * math.sin(i * math.pi / 2), 1)) for i in range(9)])

for _k in ('high_striker', 'dunk_tank', 'whack_a_mole', 'ring_toss', 'balloon_wall', 'duck_pond', 'prize_shelf', 'bumper_car', 'juggle_podium', 'unicycle',
           'confetti_cannon', 'big_top'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('high_striker', 'dunk_tank', 'whack_a_mole', 'ring_toss', 'balloon_wall', 'duck_pond', 'prize_shelf', 'bumper_car',
                                            'juggle_podium', 'unicycle', 'confetti_cannon', 'big_top')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
