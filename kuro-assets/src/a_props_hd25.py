"""Props HD batch 25 (Korean bathhouse / jjimjilbang): sheep-head towel (ears wiggle), sauna eggs & sikhye (steam), bath stool & basin
(water ripple), scrub mitt (scrubs), hot tub with tiles (steam, rubber duck bobs), hanjeungmak kiln dome (ember glow pulses),
locker wristband key (spins on finger loop), folded uniform set, key shoe-locker wall (door opens), floor mats with wooden pillows,
snack cooler (sikhye & banana milk, door opens), egg-cracking gag (egg cracks on impact).  run: python3 a_props_hd25.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E
from a_props_hd5 import puffs

def towel_m(name, col): return mat(name, col, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=2.2)
EGG = None
def egg_m(): return mat('JJ_EggShell', 0x8a5a34, 0, .35, coat=.5, ntex='sand_nrm.jpg', nstr=.3)

# ================================================================ 1. sheep-head towel
def sheep_towel(rt):
    tm = towel_m('JJ_TowelPink', 0xf6c8d2)
    hd = node('head', rt, (0, 0, 0))
    sculpt('wrap', [E((0, 0, .1), 1, (.1, .095, .085)), E((0, .01, .17), 1, (.07, .07, .05))], hd, tm, .005, uv=.08)
    for k in range(2): torus(f'fold{k}', .098 - k * .006, .006, (0, 0, .07 + k * .05), tm, hd, 48, 8).scale = (1, .95, 1)
    ears = []
    for s in (-1, 1):
        e = node(f'ear{s}', hd, (s * .085, 0, .16), (0, s * .5, 0))
        lathe(f'ear_roll{s}', [(0, 0), (.035, .0), (.04, .02), (.035, .04), (0, .042)], (0, 0, 0), tm, e, 32).rotation_euler = (math.pi / 2, 0, 0)
        torus(f'ear_spiral{s}', .022, .008, (0, -.043, 0), tm, e, 32, 8, (math.pi / 2, 0, 0))
        torus(f'ear_spiral2{s}', .011, .006, (0, -.046, 0), tm, e, 24, 8, (math.pi / 2, 0, 0))
        ears.append(e)
    lathe('stand', [(0, 0), (.08, 0), (.07, .02), (.03, .03), (.028, .02)], (0, 0, -.03), M_walnut(), rt, 32)
    D = 2.0
    for s, e in zip((-1, 1), ears):
        clip(e, 'wiggle', 'rotation_euler', [(i * .25, (0, s * (.5 + .12 * math.sin(i * 1.7)), 0)) for i in range(9)])

# ================================================================ 2. sauna eggs & sikhye
def sauna_eggs(rt):
    lathe('tray', [(0, 0), (.14, 0), (.16, .03), (.155, .032), (.135, .004), (0, .004)], (0, 0, 0), mat('JJ_Tray', 0x8a5a34, 0, .5, coat=.4), rt, 48)
    rnd = random.Random(3)
    pos = [(0, 0), (.06, .03), (-.06, .03), (.03, -.06), (-.04, -.05), (.07, -.03), (0, .07)]
    for k, (x, y) in enumerate(pos):
        sphere(f'egg{k}', .025, (x, y, .03 + (k == 0) * .02), egg_m(), rt, 24, 16, (1, 1, 1.28)).rotation_euler = (rnd.uniform(.9, 1.6), 0, rnd.uniform(0, 3))
    # one peeled
    sphere('peeled', .024, (.2, .05, .03), mat('JJ_EggWhite', 0xf2ece0, 0, .3, coat=.3), rt, 24, 16, (1, 1, 1.25)).rotation_euler = (1.5, 0, .4)
    for k in range(6): rbox(f'shell{k}', (.012, .01, .002), (.2 + rnd.uniform(-.04, .04), .1 + rnd.uniform(-.03, .03), .002), egg_m(), rt, .0008, 1, (rnd.uniform(-.4, .4), 0, rnd.uniform(0, 3)))
    lathe('salt', [(0, 0), (.018, 0), (.02, .015), (0, .015)], (.17, -.08, 0), mat('JJ_Salt', 0xf6f6f6, 0, .9, ntex='sand_nrm.jpg', nstr=2), rt, 16)
    # sikhye cup
    cup = node('sikhye', rt, (-.22, .02, 0))
    lathe('cup', [(0, 0), (.04, 0), (.048, .12), (.046, .12), (.038, .003), (0, .003)], (0, 0, 0), mat('JJ_Cup', 0xffffff, 0, .02, transm=1, double=True), cup, 32)
    lathe('drink', [(0, .003), (.038, .003), (.044, .1), (0, .1)], (0, 0, 0), mat('JJ_Sikhye', 0xf0e2b8, 0, .1, transm=.5, alpha=.85), cup, 32)
    for k in range(10): sphere(f'rice{k}', .003, (rnd.uniform(-.025, .025), rnd.uniform(-.025, .025), .1), mat('JJ_Rice', 0xfffcf2, 0, .5), cup, 6, 4, (1.6, 1, .7))
    for k in range(4): rbox(f'ice{k}', (.02, .02, .02), (rnd.uniform(-.015, .015), rnd.uniform(-.015, .015), .09 - k * .015), mat('JJ_Ice', 0xffffff, 0, .05, transm=.95, ior=1.31), cup, .004, 2, (rnd.uniform(0, 1), rnd.uniform(0, 1), 0))
    stick('straw', (.01, .0, .02), (.03, .01, .17), .003, mat('JJ_Straw', 0xd81a3a, 0, .4), cup, 8)
    puffs(rt, (0, 0, .1), 6, 2.0, .25, .018, 'steam', 0, .06)

# ================================================================ 3. bath stool & basin
def bath_stool(rt):
    pm = mat('JJ_Pink', 0xf28aa8, 0, .35, coat=.3)
    st = node('stool', rt, (0, 0, 0))
    lathe('seat', [(0, .2), (.15, .2), (.16, .19), (.16, .175), (0, .175)], (0, 0, 0), pm, st, 40)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        rbox(f'leg{k}', (.05, .1, .18), (math.cos(a) * .1, math.sin(a) * .1, .09), pm, st, .01, 2, (0, 0, a))
    cyl('hole', .02, .004, (0, 0, .2), mat('JJ_PinkD', 0xd86a88, 0, .4), st, 24)
    bs = node('basin', rt, (.35, .05, 0))
    lathe('basin_m', [(0, 0), (.12, 0), (.15, .1), (.155, .102), (.15, .107), (.145, .1), (.117, .006), (0, .006)], (0, 0, 0), mat('JJ_Yellow', 0xf6d21a, 0, .35, coat=.3), bs, 48)
    wt = node('water', bs, (0, 0, .075))
    cyl('water_m', .136, .003, (0, 0, 0), mat('JJ_Water', 0x8ad0f0, 0, .02, transm=.8, coat=1), wt, 48)
    rings = []
    for k in range(3):
        r = torus(f'ripple{k}', .03 + k * .03, .002, (0, 0, .0035), mat('JJ_Ripple', 0xffffff, 0, .05, alpha=.4), wt, 40, 4); rings.append(r)
    sculpt('soap', [E((-.25, -.12, .02), 1, (.045, .03, .02))], rt, mat('JJ_Soap', 0xf6f2c8, 0, .3, coat=.6), .003, uv=.05)
    lathe('dish', [(0, 0), (.05, 0), (.06, .012), (0, .012)], (-.25, -.12, -.004), mat('JJ_Dish', 0x6ac8f0, 0, .3), rt, 32).scale = (1.2, .9, 1)
    lathe('shampoo', [(0, 0), (.035, 0), (.035, .17), (.02, .19), (.012, .2), (0, .2)], (-.25, .15, 0), mat('JJ_Bottle', 0x2a9a6a, 0, .3, coat=.6), rt, 24)
    rbox('pump', (.012, .04, .012), (-.25, .17, .215), M_blackgloss(), rt, .003)
    D = 2.0
    for k, r in enumerate(rings):
        clip(r, 'ripple', 'scale', [(0, (.3 + k * .3,) * 2 + (1,)), (D, (1 + k * .3,) * 2 + (1,))], linear=True)

# ================================================================ 4. scrub mitt
def scrub_mitt(rt):
    gm = mat('JJ_Italy', 0x2a9a5a, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=3)
    mt = node('mitt', rt, (0, 0, .03))
    sculpt('mitt_m', [E((0, 0, 0), 1, (.065, .1, .028)), E((.06, -.02, 0), 1, (.025, .045, .022), (0, 0, .6))], mt, gm, .004, uv=.05)
    rbox('cuff', (.13, .03, .05), (0, -.1, 0), mat('JJ_ItalyD', 0x1a7a3a, 0, .8), mt, .02)
    for k in range(9): rbox(f'stitch{k}', (.006, .001, .002), (-.05 + k * .012, .1, .02), mat('JJ_Thread', 0xf6f6f6, 0, .6), mt, .0005, 1)
    rbox('board', (.5, .35, .02), (0, .03, -.03), mat('JJ_Tile', 0xe8f0f2, 0, .2, coat=.6), rt, .004)
    for k in range(4): rbox(f'grout{k}', (.002, .35, .0205), (-.18 + k * .12, .03, -.03), mat('JJ_Grout', 0xb8c0c2, 0, .7), rt, .0005, 1)
    rnd = random.Random(4)
    for k in range(14): sculpt(f'flake{k}', [E((rnd.uniform(-.2, .2), rnd.uniform(-.1, .15), -.019), 1, (.006, .002, .0015), (0, 0, rnd.uniform(0, 3)))], rt, mat('JJ_Flake', 0x8a7a6a, 0, .9), .0012, uv=.02)
    D = 1.2
    clip(mt, 'scrub', 'location', [(i * .1, (.08 * math.sin(i * 1.6), .02 * math.sin(i * 3.2), .03)) for i in range(13)])
    clip(mt, 'scrub', 'rotation_euler', [(i * .1, (0, 0, .15 * math.sin(i * 1.6))) for i in range(13)])

# ================================================================ 5. hot tub
def hot_tub(rt):
    tile = mat('JJ_Tiles', 0x5ab8c8, 0, .15, coat=.8)
    W, L, H = 2.4, 1.6, .55
    for (sx, sy, x, y) in ((W, .15, 0, -L / 2), (W, .15, 0, L / 2), (.15, L, -W / 2, 0), (.15, L, W / 2, 0)):
        rbox(f'wall{x:.1f}{y:.1f}', (sx, sy, H), (x, y, H / 2), tile, rt, .01)
        rbox(f'edge{x:.1f}{y:.1f}', (sx + .05, sy + .05, .05), (x, y, H + .025), mat('JJ_Edge', 0xd8d0c0, 0, .4, ntex='concrete_nrm.jpg', nstr=.5), rt, .015)
    for k in range(int(W / .1)):
        rbox(f'gl_x{k}', (.002, .002, H - .02), (-W / 2 + k * .1, -L / 2 - .076, H / 2), mat('JJ_Grout2', 0xe8e8e8, 0, .6), rt, .0005, 1)
    for j in range(5): rbox(f'gl_z{j}', (W, .002, .002), (0, -L / 2 - .076, .1 + j * .1), mat('JJ_Grout2', 0xe8e8e8, 0, .6), rt, .0005, 1)
    rbox('floor_in', (W - .1, L - .1, .03), (0, 0, .015), tile, rt, .005)
    rbox('step', (.6, .3, .25), (W / 2 - .4, L / 2 - .25, .125), tile, rt, .01)
    wm = node('water', rt, (0, 0, .45))
    rbox('water_m', (W - .14, L - .14, .02), (0, 0, 0), mat('JJ_HotWater', 0x7ac8d8, 0, .02, transm=.85, alpha=.85, coat=1), wm, .005)
    text_mesh('temp_sign', '42°C', .09, (-W / 2 + .4, -L / 2 - .077, H - .1), mat('JJ_Red', 0xd81a1a, 0, .4), rt, .002)
    rbox('sign_board', (.4, .01, .14), (-W / 2 + .4, -L / 2 - .074, H - .085), mat('JJ_SignW', 0xffffff, 0, .4), rt, .004)
    stick('faucet_post', (W / 2 - .1, 0, H), (W / 2 - .1, 0, H + .25), .025, M_chrome(), rt, 16)
    tube('faucet', [Vector((W / 2 - .1, 0, H + .25)), Vector((W / 2 - .2, 0, H + .28)), Vector((W / 2 - .3, 0, H + .2))], .022, M_chrome(), rt, 12)
    fl = node('pour', rt, (W / 2 - .3, 0, H + .18))
    cyl('pour_m', .018, .3, (0, 0, -.3), mat('JJ_Pour', 0xc8f0ff, 0, .02, transm=.8, alpha=.6), fl, 16)
    dk = node('duck', rt, (-.3, .2, .46))
    sculpt('duck_m', [E((0, 0, .03), 1, (.05, .04, .03)), E((.035, 0, .07), 1, (.028, .028, .028)), E((-.045, 0, .045), 1, (.015, .02, .015))], dk, mat('JJ_Duck', 0xf6d21a, 0, .3, coat=.6), .003, uv=.05)
    sculpt('duck_beak', [E((.065, 0, .067), 1, (.014, .01, .006))], dk, mat('JJ_Beak', 0xf28a1a, 0, .3), .002, uv=.03)
    for s in (-1, 1): sphere(f'duck_eye{s}', .005, (.055, s * .015, .08), M_blackgloss(), dk, 8, 6)
    puffs(rt, (0, 0, .5), 10, 3.0, .8, .15, 'steam', 0, 1.0)
    D = 3.0
    clip(dk, 'bob', 'location', [(i * .375, (-.3 + .1 * math.sin(i * .8), .2 + .05 * math.cos(i * .8), .46 + .012 * math.sin(i * 2.2))) for i in range(9)])
    clip(dk, 'bob', 'rotation_euler', [(i * .375, (.08 * math.sin(i * 2.2), 0, .4 * math.sin(i * .5))) for i in range(9)])

# ================================================================ 6. hanjeungmak kiln dome
def kiln_dome(rt):
    clay = mat('JJ_Clay', 0xb8865a, 0, .9, ntex='concrete_nrm.jpg', nstr=2)
    prof = [(1.3 * math.cos(t), 1.8 * math.sin(t)) for t in [i * math.pi / 2 / 18 for i in range(19)]]
    lathe('dome', prof, (0, 0, 0), clay, rt, 48, close_top=True, close_bot=False)
    rnd = random.Random(8)
    for k in range(60):
        a = rnd.uniform(0, 2 * math.pi); t = rnd.uniform(.05, 1.3)
        z = 1.8 * math.sin(t); r = 1.3 * math.cos(t)
        st = sphere(f'stone{k}', .06, (math.cos(a) * r, math.sin(a) * r, z), mat('JJ_Stone', 0x9a7a5a, 0, .9, ntex='concrete_nrm.jpg'), rt, 10, 6, (1, 1, .6)); st.rotation_euler = (0, -(math.pi / 2 - t), a); st.rotation_mode = 'ZYX'
    # arched door: dark opening + wooden frame
    door_pts = [(-.35, 0), (.35, 0)] + [(math.cos(a) * .35, .75 + math.sin(a) * .35) for a in [i * math.pi / 12 for i in range(13)]]
    op = extrude_shape('opening', door_pts, .1, mat('JJ_Inside', 0x1a0a04, 0, 1), rt); op.location = (0, -1.27, 0)
    gl = node('glow', rt, (0, -1.15, .5))
    sphere('ember_glow', .35, (0, 0, 0), M_glow('JJ_Ember', 0xff6a1a, 4), gl, 24, 12, (1, .4, 1.2))
    fr = []
    for k in range(13):
        a = k * math.pi / 12
        fr.append(Vector((math.cos(a) * .4, -1.33, .75 + math.sin(a) * .4)))
    tube('door_arch', fr, .04, M_walnut(), rt, 8)
    for s in (-1, 1): stick(f'door_post{s}', (s * .4, -1.33, 0), (s * .4, -1.33, .75), .04, M_walnut(), rt, 8)
    rbox('mat_in', (.9, .7, .02), (0, -1.65, .01), mat('JJ_Straw', 0xd8b878, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=2), rt, .005)
    rbox('temp_board', (.35, .03, .25), (.75, -1.2, 1.1), M_walnut(), rt, .01, 2, (0, 0, -.5))
    text_mesh('temp_txt', '75°C', .08, (.762, -1.222, 1.08), mat('JJ_Ink', 0xf6f2e0, 0, .5), rt, .001, (math.pi / 2, 0, -.5))
    D = 2.0
    clip(gl, 'ember', 'scale', [(i * .25, ((1 + .12 * math.sin(i * 2.3),) * 3)) for i in range(9)])

# ================================================================ 7. locker wristband key
def locker_key(rt):
    sp = node('spinner', rt, (0, -.04, .3))
    kb = node('band', sp, (0, .0235, -.026), (math.pi / 2, 0, 0))
    tube('coil', [Vector((math.cos(t) * .035, math.sin(t) * .035, t * .0025)) for t in [i * .25 for i in range(76)]], .006, mat('JJ_Coil', 0xf28a1a, 0, .3, coat=.6), kb, 8)
    tg = node('tag', kb, (.035, 0, .02))
    rbox('tag_m', (.035, .006, .045), (.02, 0, -.025), mat('JJ_Tag', 0xf6d21a, 0, .3, coat=.6), tg, .006)
    text_mesh('tag_no', '127', .016, (.02, -.0035, -.03), mat('JJ_Black', 0x1a1a1a, 0, .4), tg, .0004)
    rbox('key_m', (.012, .003, .05), (.02, 0, -.07), M_brass(), tg, .002)
    for k in range(4): rbox(f'tooth{k}', (.006, .003, .004), (.028, 0, -.06 - k * .01), M_brass(), tg, .001, 1)
    stick('peg', (0, .02, .3), (0, -.08, .3), .009, M_walnut(), rt, 12)
    rbox('board', (.3, .03, .5), (0, .035, .25), M_walnut(), rt, .008)
    for k in range(2): stick(f'peg2_{k}', (-.1 + k * .2, .02, .3), (-.1 + k * .2, -.08, .3), .009, M_walnut(), rt, 12)
    D = 1.0
    clip(sp, 'spin', 'rotation_euler', [(i * .125, (0, .45 * math.cos(i * math.pi / 4) * (1 - i * .08), 0)) for i in range(9)])

# ================================================================ 8. folded uniform set
def uniform_set(rt):
    om = towel_m('JJ_Orange', 0xf28a3a)
    for k in range(3):
        z = k * .06
        rbox(f'shirt{k}', (.3, .24, .05), (0, 0, z + .025), mat('JJ_Uniform', 0xf2a05a, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=2), rt, .018, 4)
        rbox(f'fold_line{k}', (.3, .004, .004), (0, .06, z + .05), mat('JJ_UniformD', 0xd8702a, 0, .8), rt, .002, 1)
        rbox(f'collar{k}', (.1, .02, .004), (0, -.1, z + .05), mat('JJ_UniformD', 0xd8702a, 0, .8), rt, .003, 1)
    for k in range(2):
        sculpt(f'towel{k}', [E((.38, 0, .02 + k * .04), 1, (.11, .08, .018))], rt, towel_m(f'JJ_Towel{k}', [0xf6f6f6, 0x8ac8f0][k]), .004, uv=.08)
        torus(f'towel_roll{k}', .025, .014, (.38, .0, .02 + k * .04), towel_m(f'JJ_Towel{k}', [0xf6f6f6, 0x8ac8f0][k]), rt, 24, 8, (0, math.pi / 2, 0)).scale = (1, 3.2, 1)
    text_mesh('logo', 'KURO SPA', .03, (0, -.05, .1705), mat('JJ_Logo', 0xffffff, 0, .5), rt, .0006, (0, 0, 0))
    rbox('basket', (.75, .38, .015), (.17, 0, -.008), mat('JJ_Basket', 0x6ac8f0, 0, .4), rt, .006)
    for s in (-1, 1): rbox(f'basket_side{s}', (.75, .015, .08), (.17, s * .19, .03), mat('JJ_Basket', 0x6ac8f0, 0, .4), rt, .006)

# ================================================================ 9. shoe locker wall
def shoe_lockers(rt):
    wm = mat('JJ_LockWood', 0xffffff, 0, .45, tex='wood_pine_col.jpg')
    cols, rows = 6, 4
    body = rbox('carcass', (cols * .3 + .04, .38, rows * .3 + .04), (0, .19, rows * .15 + .02), mat('JJ_Carcass', 0x6a4a2a, 0, .5), rt, .006)
    doors = []
    for c in range(cols):
        for r in range(rows):
            x = -cols * .15 + .15 + c * .3; z = .17 + r * .3
            hg = node(f'door{c}{r}', rt, (x - .14, -.005, z))
            d = rbox(f'door_m{c}{r}', (.28, .02, .28), (.14, 0, 0), wm, hg, .005); uv_box(d, 1.0)
            n = c + r * cols + 101
            rbox(f'plate{c}{r}', (.08, .002, .04), (.14, -.011, .07), mat('JJ_Plate', 0xf6f2e6, 0, .4), hg, .002, 1)
            text_mesh(f'no{c}{r}', str(n), .022, (.14, -.0125, .06), mat('JJ_No', 0x1a1a1a, 0, .4), hg, .0004)
            rbox(f'lock{c}{r}', (.03, .006, .05), (.24, -.013, -.02), M_satin(), hg, .003)
            cyl(f'keyhole{c}{r}', .004, .002, (.24, -.017, -.025), M_blackmatte(), hg, 8, rot=(math.pi / 2, 0, 0))
            if (c + r) % 3 != 0:
                rbox(f'wkey{c}{r}', (.008, .003, .03), (.24, -.019, -.035), M_brass(), hg, .001, 1)
            doors.append(hg)
    # one open with sneakers inside
    od = doors[2 * rows + 1]
    sculpt('sneaker_in', [E((-.15, .17, .41), 1, (.05, .11, .04))], rt, mat('JJ_Shoe', 0xf6f6f6, 0, .5), .004, uv=.05)
    D = 2.0
    clip(od, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.0, (0, 0, -1.9)), (D, (0, 0, -1.9))])
    rest(1.5)

# ================================================================ 10. floor mats & wooden pillows
def floor_mats(rt):
    mm = mat('JJ_Mat', 0xc8905a, 0, .7, ntex='carpet_gray_nrm.jpg', nstr=1.5)
    for k in range(3):
        rbox(f'mat{k}', (.7, 1.8, .02), (-.8 + k * .8, 0, .01), mm, rt, .008)
        for j in range(10): rbox(f'mat_line{k}{j}', (.69, .004, .0205), (-.8 + k * .8, -.85 + j * .19, .01), mat('JJ_MatLine', 0x8a5a2a, 0, .8), rt, .001, 1)
    wp = mat('JJ_Pillow', 0xd8b080, 0, .5, tex='wood_pine_col.jpg')
    for k in range(3):
        pl = rbox(f'pillow{k}', (.25, .1, .09), (-.8 + k * .8, .78, .065), wp, rt, .01, 3); uv_box(pl, .5)
        for s in (-1, 1): cyl(f'pillow_end{k}{s}', .03, .003, (-.8 + k * .8 + s * .126, .78, .065), mat('JJ_Ring', 0x6a3a1a, 0, .5), rt, 24, rot=(0, math.pi / 2, 0))
    tw = mat('JJ_TowelBlue', 0x8ac8f0, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=2.2)
    sculpt('blanket', [E((0, .1, .035), 1, (.33, .55, .02)), E((.1, -.35, .045), 1, (.25, .12, .03))], rt, tw, .006, uv=.1)
    lathe('egg_bowl', [(0, 0), (.05, 0), (.07, .04), (0, .04)], (.85, -.6, .02), mat('JJ_Bowl', 0xf6f6f6, 0, .3), rt, 24)
    for k in range(3): sphere(f'egg{k}', .022, (.85 + (k - 1) * .025, -.6, .07), egg_m(), rt, 16, 12, (1, 1, 1.25))
    rbox('tv_remote', (.05, .16, .02), (-.45, -.5, .03), M_blackgloss(), rt, .008, 2, (0, 0, .3))

# ================================================================ 11. snack cooler
def snack_cooler(rt):
    body = mat('JJ_Fridge', 0xf2f2f2, .2, .3)
    for (sx, sy, sz, x, y, z) in ((.03, .55, 1.4, -.285, 0, .7), (.03, .55, 1.4, .285, 0, .7), (.6, .55, .08, 0, 0, .04), (.6, .55, .03, 0, 0, 1.385), (.6, .03, 1.4, 0, .26, .7)):
        rbox(f'cab{x}{y}{z}', (sx, sy, sz), (x, y, z), body, rt, .008)
    rbox('inner_back', (.54, .01, 1.25), (0, .24, .72), mat('JJ_FridgeIn', 0xe8f4fa, 0, .4, emit=0xe8f4ff, emit_s=.6), rt, .004)
    rbox('light_strip', (.5, .02, .015), (0, -.2, 1.36), M_glow('JJ_Light', 0xf0f8ff, 6), rt, .004)
    rbox('header', (.6, .56, .16), (0, 0, 1.48), mat('JJ_Header', 0x1a6ad8, 0, .3, coat=.4), rt, .015)
    text_mesh('header_txt', 'KURO DRINKS', .07, (0, -.282, 1.46), mat('JJ_White', 0xffffff, 0, .4), rt, .001)
    for r in range(4):
        z = .25 + r * .3
        rbox(f'shelf{r}', (.53, .45, .01), (0, -.02, z), mat('JJ_Shelf', 0xffffff, 0, .1, transm=.6, alpha=.6), rt, .002)
        for c in range(5):
            x = -.2 + c * .1
            if r % 2 == 0:
                lathe(f'can{r}{c}', [(0, 0), (.03, 0), (.032, .005), (.032, .11), (.028, .12), (0, .12)], (x, -.12, z + .005), mat('JJ_Sikhye2', 0xc8a068, .7, .3, coat=.4), rt, 16)
                cyl(f'can_lbl{r}{c}', .0325, .06, (x, -.12, z + .03), mat('JJ_Label', 0x8a2a1a, 0, .4), rt, 16)
            else:
                lathe(f'bm{r}{c}', [(0, 0), (.025, 0), (.035, .03), (.035, .06), (.025, .09), (.012, .1), (.012, .11), (0, .11)], (x, -.12, z + .005), mat('JJ_Banana', 0xf6e08a, 0, .25, coat=.5), rt, 16)
                cyl(f'bm_cap{r}{c}', .013, .012, (x, -.12, z + .115), mat('JJ_Foil', 0x2a6ad8, .8, .3), rt, 12)
    dr = node('door', rt, (-.3, -.28, .7))
    fm = mat('JJ_DoorFrame', 0xd8d8d8, .6, .3)
    for (sx, sz, x, z) in ((.6, .05, .3, .665), (.6, .05, .3, -.665), (.04, 1.38, .02, 0), (.04, 1.38, .58, 0)): rbox(f'door_frame{x}{z}', (sx, .03, sz), (x, 0, z), fm, dr, .008)
    rbox('door_glass', (.52, .032, 1.28), (.3, 0, 0), mat('JJ_Glass', 0xffffff, 0, .02, transm=1, alpha=.2, double=True), dr, .004)
    rbox('handle', (.02, .04, .3), (.56, -.03, 0), M_chrome(), dr, .008)
    D = 2.0
    clip(dr, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.0, (0, 0, -1.3)), (D, (0, 0, -1.3))])
    rest(1.5)

# ================================================================ 12. egg-cracking gag
def egg_crack(rt):
    head = node('forehead', rt, (0, 0, 0))
    sculpt('forehead_m', [E((0, 0, .1), 1, (.1, .1, .1))], head, mat('JJ_Head', 0xf0c8a8, 0, .45), .005, uv=.08)
    sculpt('towel_band', [E((0, 0, .15), 1, (.104, .104, .03))], head, towel_m('JJ_TowelPink2', 0xf6c8d2), .005, uv=.08)
    sk = mat('JJ_Head', 0xf0c8a8, 0, .45)
    for s in (-1, 1):
        sculpt(f'ear{s}', [E((s * .1, .0, .09), 1, (.012, .025, .032))], head, sk, .003, uv=.05)
        torus(f'eye{s}', .014, .0025, (s * .035, -.093, .1), mat('JJ_Lash', 0x2a1a14, 0, .6), head, 16, 4, (math.pi / 2 - .2, 0, 0), arc=math.pi, a0=math.pi)
        rbox(f'brow{s}', (.03, .006, .006), (s * .036, -.092, .128), mat('JJ_Lash', 0x2a1a14, 0, .6), head, .002, 1, (0, s * .25, 0))
    sculpt('nose', [E((0, -.1, .08), 1, (.012, .012, .016))], head, sk, .003, uv=.05)
    torus('mouth', .016, .003, (0, -.092, .05), mat('JJ_Mouth', 0xb84a4a, 0, .5), head, 16, 4, (math.pi / 2, 0, 0), arc=math.pi, a0=0)
    eg = node('egg', rt, (0, -.25, .35))
    halves = []
    for s in (-1, 1):
        h = node(f'half{s}', eg, (0, 0, 0))
        e = sphere(f'shell{s}', .025, (0, 0, 0), egg_m(), h, 24, 16, (1, 1, 1.28))
        halves.append(h)
    crack = []
    for k in range(7):
        a = k * .9
        crack.append(Vector((math.cos(a) * .0255, math.sin(a) * .0255, (k % 2 - .5) * .008)))
    tube('crack', crack, .0012, mat('JJ_Crack', 0x2a1a0a, 0, .8), eg, 4)
    stars = node('stars', rt, (0, 0, .26))
    for k in range(5):
        a = k * 1.2566
        s = extrude_shape(f'star{k}', [(math.cos(i * math.pi / 5 + math.pi / 2) * (.025 if i % 2 == 0 else .011), math.sin(i * math.pi / 5 + math.pi / 2) * (.025 if i % 2 == 0 else .011)) for i in range(10)], .006, M_glow('JJ_Star', 0xffe21a, 3), stars)
        s.location = (math.cos(a) * .12, math.sin(a) * .12, 0)
    D = 1.6
    clip(eg, 'crack', 'location', [(0, (0, -.25, .35)), (.3, (0, -.08, .25)), (.35, (0, -.07, .19)), (.5, (0, -.25, .28)), (D, (0, -.25, .28))])
    clip(eg, 'crack', 'rotation_euler', [(0, (0, 0, 0)), (.3, (-.5, 0, 0)), (.35, (-.6, 0, 0)), (.5, (0, 0, 0)), (D, (0, 0, 0))])
    clip(stars, 'crack', 'scale', [(0, (.01, .01, .01)), (.35, (.01, .01, .01)), (.45, (1, 1, 1)), (D, (1, 1, 1))])
    clip(stars, 'crack', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 4))], linear=True)
    rest(.8)

for _k in ('sheep_towel', 'sauna_eggs', 'bath_stool', 'scrub_mitt', 'hot_tub', 'kiln_dome', 'locker_key', 'uniform_set', 'shoe_lockers', 'floor_mats',
           'snack_cooler', 'egg_crack'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('sheep_towel', 'sauna_eggs', 'bath_stool', 'scrub_mitt', 'hot_tub', 'kiln_dome', 'locker_key', 'uniform_set',
                                            'shoe_lockers', 'floor_mats', 'snack_cooler', 'egg_crack')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
