"""Props HD batch 8 (food & drink): steak dinner (sizzle steam), ramen bowl (slurp: chopsticks lift noodles), ice cream cone (melt drip),
club sandwich, salad bowl, fruit tart, cocktail set, watermelon slices, cheese board, hot dog, jjajangmyeon, pancake stack (pour: syrup drips).
run: python3 a_props_hd8.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Euler, Matrix, noise
from a_props_hd1 import (node, stick, rbox, knurl, taper_box, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass,
                         M_blackgloss, M_blackmatte, M_rubber, M_glass, M_crystal, M_leather, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E, spin_keys
from a_props_hd5 import puffs

def M_por(): return mat('H8_Porcelain', 0xf8f6f0, 0, .1, coat=.6)
def plate(name, R, parent, loc=(0, 0, 0), m=None):
    return lathe(name, [(0, 0), (R * .6, 0), (R * .95, R * .09), (R, R * .13), (R * .96, R * .135), (R * .6, R * .045), (0, R * .04)], loc, m or M_por(), parent, 64)

def blob(name, r, loc, m, parent, seed=0, amp=.25, sub=3, scale=(1, 1, 1)):
    o = crumple(name, r, loc, m, parent, seed, sub, amp); o.scale = scale; return o

def noodle_bundle(name, parent, n, length, center, spread, m, seed=1, r=.0016, z0=0.0, wave=.008):
    rnd = random.Random(seed)
    for k in range(n):
        a0 = rnd.uniform(0, 6.28); pts = []
        for i in range(24):
            t = i / 23; a = a0 + t * rnd.uniform(4, 8)
            rr = spread * (.3 + .7 * rnd.random() * (1 - t * .3))
            pts.append(Vector((center[0] + math.cos(a) * rr, center[1] + math.sin(a) * rr, center[2] + z0 + wave * math.sin(t * 13 + k))))
        tube(f'{name}{k}', pts, r, m, parent, 5)

# ================================================================ 1. steak dinner
def steak_dinner(rt):
    cast = mat('SD_Cast', 0x1a1a1c, .6, .5)
    plate_n = node('sizzle_plate', rt, (0, 0, 0))
    rbox('wood_board', (.36, .26, .02), (0, 0, .01), M_walnut(), plate_n, .006)
    lathe('iron_plate', [(0, 0), (.13, 0), (.14, .012), (.135, .015), (.12, .006), (0, .006)], (0, 0, .02), cast, plate_n, 48).scale = (1.25, 1, 1)
    meat = mat('SD_Crust', 0x4a2214, 0, .55, coat=.4, ntex='bread_nrm.jpg', nstr=1.4)
    pink = mat('SD_Pink', 0xc0484a, 0, .4, coat=.4, ntex='porkbelly_nrm.jpg', nstr=.5)
    st = node('steak', rt, (-.02, 0, .03))
    sculpt('steak_body', [E((0, 0, .018), 1, (.085, .06, .02)), E((.06, .02, .016), 1, (.04, .04, .018))], st, meat, .003, uv=.05)
    for k in range(5): box(f'grill_mark{k}', (.09, .005, .002), (-.005, -.036 + k * .018, .0375), mat('SD_Char', 0x120806, 0, .8), st, rot=(0, 0, .6))
    # sliced portion showing pink centre
    for k in range(3):
        sl = node(f'slice{k}', rt, (.08 + k * .022, -.04, .032), (0, .4 + k * .05, .3))
        rbox(f'slice_body{k}', (.018, .05, .03), (0, 0, 0), pink, sl, .004)
        rbox(f'slice_crust{k}', (.019, .052, .004), (0, 0, .014), meat, sl, .002)
    rbox('butter_pat', (.025, .025, .008), (-.02, .0, .062), mat('SD_Butter', 0xf6dc8a, 0, .25, coat=.5), rt, .004)
    for k in range(3): stick(f'rosemary{k}', (-.08 + k * .01, .04, .055), (-.0 + k * .01, .06, .06), .002, mat('SD_Herb', 0x3a6a2a, 0, .6), rt, 5)
    # sides: fries in a cup, grilled asparagus
    for k in range(8): rbox(f'asparagus{k}', (.11, .008, .008), (.02, .07 + k * .0, .03 + (k % 2) * .008), mat('SD_Asparagus', 0x5a8a3a, 0, .5, coat=.3), rt, .003).rotation_euler = (0, 0, .1 * k - .4)
    cup = node('fries_cup', rt, (.15, .07, .02))
    lathe('cup', [(0, 0), (.03, 0), (.04, .07), (0, .07)], (0, 0, 0), mat('SD_Cup', 0xd8282a, 0, .4), cup, 24, close_top=False)
    rnd = random.Random(2)
    for k in range(14): rbox(f'fry{k}', (.008, .008, .09), (rnd.uniform(-.018, .018), rnd.uniform(-.018, .018), .06), mat('SD_Fry', 0xe8b04a, 0, .5, ntex='bread_nrm.jpg'), cup, .002).rotation_euler = (rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), 0)
    stick('steak_knife', (-.16, -.12, .022), (.0, -.12, .022), .005, M_chrome(), rt, 8)
    rbox('knife_handle', (.08, .016, .012), (-.2, -.12, .024), M_walnut(), rt, .004)
    puffs(rt, (-.02, 0, .08), 6, 2.0, .15, .02, 'steam_', spread=.05)

# ================================================================ 2. ramen bowl
def ramen_bowl(rt):
    bowl_m = mat('RB_Bowl', 0x1a1412, 0, .2, coat=.8)
    lathe('bowl', [(0, 0), (.045, 0), (.05, .012), (.11, .07), (.125, .1), (.12, .1), (.105, .072), (.05, .02), (0, .018)], (0, 0, 0), bowl_m, rt, 64)
    torus('bowl_rim_pattern', .122, .003, (0, 0, .097), mat('RB_Red', 0xc8161e, 0, .3), rt, 64, 6)
    lathe('broth', [(0, .075), (.112, .075), (0, .0752)], (0, 0, 0), mat('RB_Broth', 0xc8862a, 0, .05, coat=1, transm=.3), rt, 64)
    noodle_bundle('noodle', rt, 30, .2, (0, 0, .074), .09, mat('RB_Noodle', 0xf2d48a, 0, .35), 3, .0018)
    # toppings: chashu, egg halves, nori, scallions, menma, naruto
    for k in range(2):
        sl = node(f'chashu{k}', rt, (-.05 + k * .03, .04, .08), (.3, 0, k * .4))
        cyl(f'chashu_meat{k}', .032, .008, (0, 0, 0), mat('RB_Chashu', 0xd8a07a, 0, .4, ntex='porkbelly_nrm.jpg', nstr=.6), sl, 32)
        torus(f'chashu_edge{k}', .031, .0045, (0, 0, .004), mat('RB_ChashuEdge', 0x7a3a1a, 0, .4), sl, 32, 6)
    for k in range(2):
        eg = node(f'egg{k}', rt, (.05, -.02 + k * .03, .082), (0, 0, .5 + k))
        sphere(f'egg_white{k}', .022, (0, 0, 0), mat('RB_EggWhite', 0xe8c890, 0, .3, coat=.4), eg, 24, 12, (1, 1.3, .45))
        sphere(f'egg_yolk{k}', .012, (0, 0, .006), mat('RB_Yolk', 0xf08a10, 0, .1, coat=1), eg, 16, 8, (1, 1.2, .5))
    for k in range(2): rbox(f'nori{k}', (.05, .003, .07), (-.06 + k * .02, -.07, .11), mat('RB_Nori', 0x10180e, 0, .6, tex='seaweed_col.jpg'), rt, .001).rotation_euler = (.3, 0, .2 * k)
    rnd = random.Random(5)
    for k in range(20): cyl(f'scallion{k}', .004, .003, (rnd.uniform(-.03, .03), rnd.uniform(-.06, -.01), .081), mat('RB_Scallion', 0x6aa83a, 0, .4), rt, 8)
    for k in range(4): rbox(f'menma{k}', (.008, .035, .005), (-.08 + k * .008, -.01, .08), mat('RB_Menma', 0xc8a05a, 0, .5), rt, .002).rotation_euler = (0, 0, .2)
    nr = node('naruto', rt, (.02, .06, .08)); cyl('naruto_disc', .018, .005, (0, 0, 0), mat('RB_Naruto', 0xf6f2ec, 0, .4), nr, 24)
    tube('naruto_swirl', [Vector((math.cos(a) * a * .0022, math.sin(a) * a * .0022, .0052)) for a in [i * .3 for i in range(25)]], .0012, mat('RB_Pink', 0xe8508a, 0, .4), nr, 4)
    # chopsticks lifting a bundle of noodles
    cs = node('chopsticks', rt, (.0, .0, .14), (0, -.7, .3))
    for dy in (-.004, .004): stick(f'chop{dy}', (0, dy, 0), (.24, dy * 3, .0), .003, mat('RB_ChopWood', 0x8a5a2a, 0, .5), cs, 8)
    lift = node('lift_noodles', cs, (.0, 0, -.0)); lift.scale = (1, 1, .05)
    for k in range(8):
        tube(f'lift_noodle{k}', [Vector((random.Random(k).uniform(-.01, .01), random.Random(k + 3).uniform(-.006, .006), -.08 * j / 6 + .0)) for j in range(7)], .0018, mat('RB_Noodle', 0xf2d48a, 0, .35), lift, 5)
    lathe('spoon', [(0, 0), (.025, .002), (.028, .02), (.006, .03), (.005, .13), (0, .13)], (0, 0, 0), mat('RB_Spoon', 0xf6f2ec, 0, .2, coat=.5), rt, 24).location = (.15, -.1, .02)
    bpy.data.objects['spoon'].rotation_euler = (math.radians(-80), 0, -.5)
    puffs(rt, (0, 0, .12), 6, 2.0, .15, .025, 'steam_', spread=.05)
    D = 2.0
    clip(cs, 'slurp', 'location', [(0, (0, 0, .1)), (.4, (0, 0, .1)), (1.4, (0, 0, .22)), (D, (0, 0, .22))])
    clip(lift, 'slurp', 'scale', [(0, (1, 1, .05)), (.4, (1, 1, .05)), (1.4, (1, 1, 1.4)), (D, (1, 1, 1.4))])

# ================================================================ 3. ice cream cone
def ice_cream_cone(rt):
    waffle = mat('IC_Waffle', 0xd8a05a, 0, .7, ntex='tile_checker_nrm.jpg', nstr=1.2)
    cn = lathe('cone', [(0, 0), (.004, .005), (.032, .13), (.036, .135), (.034, .14), (0, .14)], (0, 0, 0), waffle, rt, 24, smooth=False)
    uv_cyl(cn, .03)
    cols = [(0xf6c8d8, 'Straw'), (0x6a3a1a, 'Choc'), (0xf6eed8, 'Vanilla')]
    scoops = []
    for k, (c, n) in enumerate(cols):
        z = .155 + k * .045
        s = blob(f'scoop{k}', .036, (k % 2 * .004, 0, z), mat(f'IC_{n}', c, 0, .45, coat=.2, ntex='sponge_nrm.jpg', nstr=.4), rt, k, .12, 4, (1, 1, .85))
        torus(f'scoop_ridge{k}', .034, .007, (0, 0, z - .02), mat(f'IC_{n}', c, 0, .45), rt, 32, 8)
        scoops.append(s)
    for k in range(25):
        a = random.Random(k).uniform(0, 6.28); z = .25 + random.Random(k + 1).uniform(-.01, .02)
        rbox(f'sprinkle{k}', (.006, .0015, .0015), (math.cos(a) * .028, math.sin(a) * .028, z), mat(f'IC_Spr{k % 4}', [0xff3a5a, 0x3ab0ff, 0xffe03a, 0x6aff5a][k % 4], 0, .4), rt, .0005, 1).rotation_euler = (0, 0, a)
    sphere('cherry', .012, (.0, .0, .28), mat('IC_Cherry', 0xc0101a, 0, .1, coat=1), rt, 20, 10)
    stick('cherry_stem', (0, 0, .29), (.01, .005, .315), .0012, mat('IC_Stem', 0x3a5a1a, 0, .6), rt, 5)
    # melting drip
    dp = node('drip', rt, (.033, 0, .14)); dp.scale = (1, 1, .1)
    sculpt('drip_mesh', [E((0, 0, 0), 1, (.008, .008, .02)), E((.002, 0, -.03), 1, (.006, .006, .01))], dp, mat('IC_Straw', 0xf6c8d8, 0, .45), .0015, uv=.02)
    D = 3.0
    clip(dp, 'melt', 'scale', [(0, (1, 1, .1)), (.5, (1, 1, .1)), (2.5, (1, 1, 1.2)), (D, (1, 1, 1.2))])
    rest(2.0)

# ================================================================ 4. club sandwich
def club_sandwich(rt):
    plate(None or 'plate', .13, rt)
    bread = mat('CS_Bread', 0xf2d8a0, 0, .9, ntex='bread_nrm.jpg', nstr=1.2)
    crust = mat('CS_Crust', 0xc0803a, 0, .7, ntex='bread_nrm.jpg')
    layers = [('CS_Lettuce', 0x7ab83a, .005, 1.06), ('CS_Tomato', 0xd8282a, .006, .96), ('CS_Ham', 0xf0a8a0, .004, 1.0), ('CS_Cheese', 0xf6c83a, .003, 1.04), ('CS_Bacon', 0xb05a3a, .004, 1.0)]
    for k, ang in enumerate((.3, -1.2)):
        sw = node(f'half{k}', rt, (-.058 + k * .116, .0 + k * .012, .013), (0, 0, ang))
        z = 0
        for tier in range(2):
            rbox(f'bread{k}{tier}a', (.1, .1, .012), (0, 0, z + .006), bread, sw, .004).scale = (1, 1, 1)
            z += .012
            for (nm, c, t, sc) in layers[tier * 2: tier * 2 + 3]:
                if nm == 'CS_Lettuce':
                    l = blob(f'{nm}{k}{tier}', .055, (0, 0, z + t / 2), mat(nm, c, 0, .5, coat=.2, ntex='grass_nrm.jpg'), sw, k + tier, .3, 3, (1.0, 1.0, .06))
                elif nm == 'CS_Tomato':
                    for j in range(2): cyl(f'tomato{k}{tier}{j}', .022, t, (-.022 + j * .044, 0, z), mat(nm, c, 0, .2, coat=.6), sw, 24)
                else:
                    rbox(f'{nm}{k}{tier}', (.1 * sc, .1 * sc, t), (0, 0, z + t / 2), mat(nm, c, 0, .45), sw, .002)
                z += t
        rbox(f'bread{k}top', (.1, .1, .012), (0, 0, z + .006), bread, sw, .004)
        stick(f'pick{k}', (0, 0, .0), (0, 0, z + .04), .0015, M_walnut(), sw, 5)
        sphere(f'pick_frill{k}', .006, (0, 0, z + .042), mat('CS_Frill', 0x1a8ad8, 0, .6), sw, 10, 6, (1, 1, 1.5))
    for k in range(4): sphere(f'chip{k}', .02, (.08 + k * .01, -.06, .02), mat('CS_Chip', 0xe8b84a, 0, .4, ntex='fried_nrm.jpg'), rt, 16, 8, (1, 1, .15))
    cyl('pickle', .012, .05, (-.08, -.07, .02), mat('CS_Pickle', 0x5a7a2a, 0, .4, ntex='sponge_nrm.jpg'), rt, 16, rot=(0, math.pi / 2, .3))

# ================================================================ 5. salad bowl
def salad_bowl(rt):
    lathe('bowl', [(0, 0), (.05, 0), (.13, .06), (.15, .09), (.145, .09), (.125, .06), (.05, .006), (0, .006)], (0, 0, 0), M_walnut(), rt, 64)
    rnd = random.Random(4)
    greens = [mat('SA_Lettuce', 0x7ab83a, 0, .4, coat=.2, ntex='grass_nrm.jpg', double=True), mat('SA_Romaine', 0x3a7a2a, 0, .4, coat=.2, ntex='grass_nrm.jpg', double=True), mat('SA_Radicchio', 0x8a1a3a, 0, .4, coat=.2, double=True)]
    for k in range(28):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .1)
        l = blob(f'leaf{k}', .04, (math.cos(a) * r, math.sin(a) * r, .07 + rnd.uniform(0, .02)), greens[k % 3], rt, k, .4, 2, (1, .8, .15))
        l.rotation_euler = (rnd.uniform(-.6, .6), rnd.uniform(-.6, .6), a)
    for k in range(7): sphere(f'tomato{k}', .011, (rnd.uniform(-.08, .08), rnd.uniform(-.08, .08), .095), mat('SA_Tomato', 0xd8282a, 0, .1, coat=.8), rt, 16, 10)
    for k in range(6): cyl(f'cucumber{k}', .015, .004, (rnd.uniform(-.08, .08), rnd.uniform(-.08, .08), .093), mat('SA_Cuc', 0xd8e8b8, 0, .4), rt, 20, rot=(rnd.uniform(-.4, .4), 0, 0))
    for k in range(5): sphere(f'olive{k}', .008, (rnd.uniform(-.08, .08), rnd.uniform(-.08, .08), .096), mat('SA_Olive', 0x1a1a14, 0, .1, coat=.9), rt, 12, 8, (1, 1, 1.3))
    for k in range(10): rbox(f'feta{k}', (.01, .01, .01), (rnd.uniform(-.07, .07), rnd.uniform(-.07, .07), .097), mat('SA_Feta', 0xf8f6ee, 0, .7, ntex='concrete_nrm.jpg'), rt, .002).rotation_euler = (rnd.random(), rnd.random(), 0)
    for k in range(8): rbox(f'crouton{k}', (.013, .013, .012), (rnd.uniform(-.07, .07), rnd.uniform(-.07, .07), .099), mat('SA_Crouton', 0xd8a05a, 0, .7, ntex='bread_nrm.jpg'), rt, .003).rotation_euler = (rnd.random(), rnd.random(), rnd.random())

# ================================================================ 6. fruit tart
def fruit_tart(rt):
    stand = lathe('stand', [(0, 0), (.06, 0), (.04, .02), (.02, .07), (.15, .08), (.155, .085), (0, .085)], (0, 0, 0), M_por(), rt, 64)
    crust = mat('FT_Crust', 0xd8a05a, 0, .7, ntex='bread_nrm.jpg', nstr=1.0)
    lathe('tart_shell', [(0, .085), (.12, .085), (.125, .09), (.125, .115), (.115, .115), (.115, .095), (0, .095)], (0, 0, 0), crust, rt, 48, smooth=False)
    for k in range(48):
        a = 2 * math.pi * k / 48
        sphere(f'flute{k}', .006, (math.cos(a) * .124, math.sin(a) * .124, .103), crust, rt, 8, 6, (1, 1, 2.2))
    cyl('custard', .115, .015, (0, 0, .095), mat('FT_Custard', 0xf6e0a0, 0, .3, coat=.4), rt, 48)
    glaze = dict(coat=1)
    rnd = random.Random(7)
    for k in range(16):   # strawberry halves, outer ring
        a = 2 * math.pi * k / 16
        s = sphere(f'strawberry{k}', .016, (math.cos(a) * .095, math.sin(a) * .095, .115), mat('FT_Straw', 0xd2142a, 0, .1, **glaze, ntex='sponge_nrm.jpg', nstr=.5), rt, 16, 10, (.6, 1, 1.1))
        s.rotation_euler = (0, -.5, a)
    for k in range(10):   # kiwi slices
        a = 2 * math.pi * k / 10
        kv = node(f'kiwi{k}', rt, (math.cos(a) * .06, math.sin(a) * .06, .114), (0, -.4, a))
        cyl(f'kiwi_flesh{k}', .016, .004, (0, 0, 0), mat('FT_Kiwi', 0x8ac03a, 0, .1, **glaze), kv, 24)
        cyl(f'kiwi_core{k}', .005, .0042, (0, 0, 0), mat('FT_KiwiCore', 0xf2f2c8, 0, .1), kv, 12)
        for j in range(8): sphere(f'kiwi_seed{k}{j}', .0008, (math.cos(j * .785) * .008, math.sin(j * .785) * .008, .0042), M_blackgloss(), kv, 4, 4)
    for k in range(26):   # blueberries centre
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .035)
        sphere(f'blueberry{k}', .0065, (math.cos(a) * r, math.sin(a) * r, .115 + rnd.uniform(0, .004)), mat('FT_Blue', 0x2a2a5a, 0, .3, coat=.4), rt, 12, 8)
    for k in range(3): sphere(f'mint{k}', .008, (rnd.uniform(-.01, .01), rnd.uniform(-.01, .01), .125), mat('FT_Mint', 0x3a8a3a, 0, .4, double=True), rt, 8, 6, (1, .4, .15))

# ================================================================ 7. cocktail set
def cocktail_set(rt):
    # martini with olive
    mt = node('martini', rt, (-.1, 0, 0))
    lathe('martini_glass', [(0, 0), (.035, 0), (.036, .002), (.003, .006), (.003, .1), (.06, .155), (.058, .155), (.002, .102), (0, .102)], (0, 0, 0), M_glass(), mt, 64)
    lathe('martini_drink', [(0, .104), (.052, .148), (0, .148)], (0, 0, 0), mat('CK_Gin', 0xf6f6e8, 0, .01, transm=1, ior=1.36), mt, 48)
    stick('pick', (-.02, 0, .12), (.04, 0, .18), .0012, M_satin(), mt, 4)
    sphere('olive', .008, (0, 0, .133), mat('CK_Olive', 0x6a8a2a, 0, .1, coat=.9), mt, 16, 8, (1, 1, 1.25))
    # mojito highball with lime, mint, ice, straw
    mj = node('mojito', rt, (.05, .05, 0))
    lathe('highball', [(0, 0), (.032, 0), (.034, .15), (.032, .15), (.03, .006), (0, .006)], (0, 0, 0), M_glass(), mj, 48)
    lathe('mojito_drink', [(0, .006), (.03, .006), (.031, .12), (0, .12)], (0, 0, 0), mat('CK_Mojito', 0xe8f6d8, 0, .02, transm=1, ior=1.34), mj, 32)
    rnd = random.Random(2)
    for k in range(6): rbox(f'ice{k}', (.018, .018, .018), (rnd.uniform(-.01, .01), rnd.uniform(-.01, .01), .03 + k * .016), mat('CK_Ice', 0xffffff, 0, .05, transm=1, ior=1.31), mj, .004).rotation_euler = (rnd.random(), rnd.random(), rnd.random())
    for k in range(6): sphere(f'mint{k}', .01, (rnd.uniform(-.02, .02), rnd.uniform(-.02, .02), .04 + k * .015), mat('CK_Mint', 0x3a9a3a, 0, .4, double=True), mj, 8, 6, (1, .3, .7))
    lw = node('lime_wheel', mj, (.03, 0, .145), (0, math.pi / 2, 0))
    cyl('lime', .022, .005, (0, 0, 0), mat('CK_Lime', 0xb8e06a, 0, .2, coat=.5, transm=.3), lw, 24)
    torus('lime_rind', .022, .002, (0, 0, .0025), mat('CK_Rind', 0x4a9a2a, 0, .3), lw, 24, 6)
    stick('straw', (-.01, .005, .01), (-.02, .02, .2), .004, mat('CK_Straw', 0x111111, 0, .3), mj, 8)
    # coupe with orange cocktail + twist, shaker, jigger
    cp = node('coupe', rt, (.12, -.06, 0))
    lathe('coupe_glass', [(0, 0), (.035, 0), (.036, .002), (.004, .006), (.0035, .09), (.01, .095), (.05, .11), (.055, .125), (.053, .125), (.048, .112), (.01, .097), (0, .0965)], (0, 0, 0), M_glass(), cp, 64)
    lathe('coupe_drink', [(0, .097), (.009, .0975), (.046, .113), (0, .113)], (0, 0, 0), mat('CK_Negroni', 0xd8401a, 0, .02, transm=.8, ior=1.36), cp, 48)
    tube('orange_twist', [Vector((math.cos(a) * .008 + .045, math.sin(a) * .008, .115 + a * .004)) for a in [i * .4 for i in range(20)]], .003, mat('CK_Orange', 0xf28a1a, 0, .4), cp, 6)
    sk = node('shaker', rt, (-.02, -.12, 0))
    lathe('shaker_body', [(0, 0), (.04, 0), (.045, .14), (.04, .16), (.025, .19), (.018, .2), (.02, .22), (0, .225)], (0, 0, 0), M_chrome(), sk, 48)
    lathe('jigger', [(0, 0), (.022, 0), (.012, .04), (.022, .08), (0, .08)], (.1, .02, 0), M_satin(), rt, 32)
    rbox('bar_mat', (.45, .3, .006), (.02, -.02, .003), mat('CK_Mat', 0x1a1a1a, 0, .8, ntex='rubber' and 'tile_checker_nrm.jpg', nstr=.6), rt, .01)

# ================================================================ 8. watermelon slices
def watermelon(rt):
    rind = mat('WM_Rind', 0x2a6a2a, 0, .4, coat=.4, ntex='leather_black_nrm.jpg', nstr=.3)
    white = mat('WM_White', 0xe8f2c8, 0, .5)
    flesh = mat('WM_Flesh', 0xe8304a, 0, .3, coat=.3, ntex='sponge_nrm.jpg', nstr=.6)
    plate('platter', .2, rt)
    # half melon
    hm = node('half', rt, (-.08, .04, .02))
    lathe('half_rind', [(0, 0), (.08, .01), (.12, .05), (.13, .1), (.13, .102)], (0, 0, 0), rind, hm, 48, close_top=False).scale = (1, 1.2, 1)
    cyl('half_white', .124, .004, (0, 0, .103), white, hm, 48).scale = (1, 1.2, 1)
    cyl('half_flesh', .118, .006, (0, 0, .104), flesh, hm, 48).scale = (1, 1.2, 1)
    rnd = random.Random(3)
    for k in range(18):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(.03, .09)
        sphere(f'seed{k}', .004, (math.cos(a) * r, math.sin(a) * r * 1.2, .11), M_blackgloss(), hm, 8, 6, (1, .6, .3))
    # triangular slices
    for k in range(4):
        sl = node(f'slice{k}', rt, (.07 + k * .028, -.06 + k * .015, .02), (math.pi / 2, 0, .15 * k + .2))
        pts_f = [(-.06, 0), (.06, 0), (0, .1)]
        extrude_shape(f'slice_flesh{k}', [(x, z) for x, z in pts_f], .02, flesh, sl).location = (0, 0, .0)
        rbox(f'slice_rind{k}', (.124, .022, .012), (0, 0, -.004), rind, sl, .005)
        rbox(f'slice_white{k}', (.12, .0205, .006), (0, 0, .003), white, sl, .002)
        for j in range(4): sphere(f'slice_seed{k}{j}', .0035, (rnd.uniform(-.02, .02), -.0105, .03 + j * .015), M_blackgloss(), sl, 8, 6, (1, .3, 1.5))

# ================================================================ 9. cheese board
def cheese_board(rt):
    rbox('board', (.45, .28, .02), (0, 0, .01), M_walnut(), rt, .006)
    tube('board_handle', bezier_pts([(.225, -.03, .01), (.28, -.03, .01), (.28, .03, .01), (.225, .03, .01)], 10), .012, M_walnut(), rt, 8)
    # wedge of brie, block of cheddar, blue cheese, sliced salami, grapes, crackers, honey
    wedge = [(0, 0), (.09, -.03), (.09, .03)]
    w = extrude_shape('brie_wedge', [(0, 0), (.09, 0), (.09, .035)], .06, mat('CB_Brie', 0xf6eed8, 0, .5, ntex='concrete_nrm.jpg', nstr=.3), rt, bev=.003); w.location = (-.15, .05, .02)
    rbox('cheddar', (.08, .05, .045), (-.05, .07, .0425), mat('CB_Cheddar', 0xf2a01a, 0, .55, ntex='concrete_nrm.jpg', nstr=.4), rt, .004)
    for k in range(3): rbox(f'cheddar_slice{k}', (.012, .05, .04), (.0 + k * .014, .07, .04), mat('CB_Cheddar', 0xf2a01a, 0, .55), rt, .002).rotation_euler = (0, .2 * k, 0)
    blue = blob('blue_cheese', .035, (.1, .07, .04), mat('CB_Blue', 0xe8e6d8, 0, .6, ntex='sponge_nrm.jpg', nstr=1.2), rt, 2, .2, 3, (1, .9, .7))
    for k in range(10):
        a = 2 * math.pi * k / 10
        cyl(f'salami{k}', .022, .003, (-.12 + k * .022, -.07, .022 + (k % 2) * .002), mat('CB_Salami', 0x9a2a2a, 0, .4, ntex='porkbelly_nrm.jpg', nstr=.8), rt, 24, rot=(0, .3, 0))
    rnd = random.Random(1)
    for k in range(18):
        sphere(f'grape{k}', .011, (.12 + rnd.uniform(-.03, .03), -.05 + rnd.uniform(-.03, .03), .03 + rnd.uniform(0, .02)), mat('CB_Grape', 0x5a1a4a, 0, .2, coat=.5, transm=.2), rt, 14, 8, (1, 1, 1.15))
    tube('grape_stem', [Vector((.12, -.05, .06)), Vector((.13, -.04, .065)), Vector((.15, -.02, .055))], .0015, mat('CB_Stem', 0x5a4a2a, 0, .6), rt, 4)
    for k in range(8): cyl(f'cracker{k}', .022, .004, (-.18 + k * .008, -.1 + 0, .024 + k * .001), mat('CB_Cracker', 0xe8c07a, 0, .7, ntex='bread_nrm.jpg'), rt, 24, rot=(0, .9, 0))
    lathe('honey_pot', [(0, 0), (.025, 0), (.03, .03), (.025, .05), (0, .05)], (.18, .1, .02), M_glass(), rt, 32)
    lathe('honey', [(0, .002), (.024, .002), (.028, .03), (0, .03)], (.18, .1, .02), mat('CB_Honey', 0xf2a01a, 0, .05, transm=.7, ior=1.5), rt, 32)
    stick('honey_dipper', (.18, .1, .04), (.2, .14, .12), .003, M_walnut(), rt, 6)
    for k in range(5): torus(f'dipper_ring{k}', .007, .002, (.18 + .002 * k, .1 + .004 * k, .04 + k * .005), M_walnut(), rt, 12, 4)
    for k in range(10): sphere(f'nut{k}', .008, (-.02 + rnd.uniform(-.02, .02), -.02 + rnd.uniform(-.02, .02), .026), mat('CB_Almond', 0xb07a4a, 0, .6, ntex='wood_dark_nrm.jpg'), rt, 10, 6, (1.4, .8, .6))

# ================================================================ 10. hot dog
def hotdog(rt):
    bun = mat('HD_Bun', 0xd89a4a, 0, .45, coat=.3, ntex='bread_nrm.jpg', nstr=.8)
    inner = mat('HD_BunIn', 0xf6e0b0, 0, .9, ntex='bread_nrm.jpg', nstr=1.2)
    rbox('paper_tray', (.2, .09, .03), (0, 0, .015), mat('HD_Tray', 0xf2f2ee, 0, .8, ntex='paper_old_col.jpg'), rt, .008)
    for i in range(8): box(f'tray_check{i}', (.012, .09, .0005), (-.09 + i * .025, 0, .0305), mat('HD_Check', 0xd8282a, 0, .7), rt)
    for s in (-1, 1):
        sculpt(f'bun_half{s}', [E((0, s * .024, .045), 1, (.085, .016, .022)), E((0, s * .012, .032), 1, (.08, .01, .012))], rt, bun, .0025, uv=.05)
        box(f'bun_cut{s}', (.15, .002, .022), (0, s * .0085, .05), inner, rt)
    tube('sausage', [Vector((-.1 + .2 * t, 0, .052 + .004 * math.sin(t * 3.14))) for t in [i / 12 for i in range(13)]], .013, mat('HD_Sausage', 0xb0502a, 0, .3, coat=.6), rt, 16)
    pts = [Vector((-.085 + .17 * t, .004 * math.sin(t * 30), .066 + .002 * math.sin(t * 15))) for t in [i / 60 for i in range(61)]]
    tube('mustard', pts, .0028, mat('HD_Mustard', 0xf2c21a, 0, .3, coat=.4), rt, 6)
    pts2 = [Vector((-.08 + .16 * t, .006 * math.cos(t * 26), .065 + .002 * math.cos(t * 12))) for t in [i / 60 for i in range(61)]]
    tube('ketchup', pts2, .0028, mat('HD_Ketchup', 0xc8161e, 0, .2, coat=.6), rt, 6)
    rnd = random.Random(2)
    for k in range(20): rbox(f'onion{k}', (.005, .005, .004), (rnd.uniform(-.07, .07), rnd.uniform(-.008, .008), .067), mat('HD_Onion', 0xf6f2e6, 0, .3, transm=.3), rt, .001)

# ================================================================ 11. jjajangmyeon
def jjajangmyeon(rt):
    bowl = lathe('bowl', [(0, 0), (.06, 0), (.065, .01), (.14, .07), (.15, .08), (.145, .08), (.135, .07), (.06, .015), (0, .013)], (0, 0, 0), mat('JJ_Bowl', 0xf6f6f2, 0, .15, coat=.6), rt, 64)
    for k in range(3): torus(f'bowl_pattern{k}', .143 - k * .002, .0015, (0, 0, .074 - k * .003), mat('JJ_Pattern', 0xd8282a, 0, .3), rt, 64, 4)
    noodle_bundle('noodle', rt, 36, .2, (0, 0, .04), .1, mat('JJ_Noodle', 0xf2d8a0, 0, .35), 4, .0022, wave=.012)
    sauce = blob('sauce', .07, (0, 0, .06), mat('JJ_Sauce', 0x2a1408, 0, .15, coat=.9, ntex='sponge_nrm.jpg', nstr=.4), rt, 3, .15, 4, (1.1, 1.1, .35))
    rnd = random.Random(3)
    for k in range(10): rbox(f'pork{k}', (.012, .012, .01), (rnd.uniform(-.04, .04), rnd.uniform(-.04, .04), .08), mat('JJ_Pork', 0x4a2a14, 0, .3, coat=.6), rt, .003).rotation_euler = (rnd.random(), rnd.random(), 0)
    for k in range(8): rbox(f'onion{k}', (.014, .01, .006), (rnd.uniform(-.05, .05), rnd.uniform(-.05, .05), .08), mat('JJ_Onion', 0x5a3a1a, 0, .2, coat=.7, transm=.2), rt, .002).rotation_euler = (0, 0, rnd.random() * 3)
    for k in range(16): rbox(f'cucumber{k}', (.003, .03, .003), (rnd.uniform(-.015, .015), rnd.uniform(-.015, .015), .095 + k * .0008), mat('JJ_Cucumber', 0x6aa83a, 0, .4), rt, .001).rotation_euler = (0, 0, rnd.random() * 3)
    # danmuji (yellow pickled radish) dish + onion & chunjang
    dd = node('side_dish', rt, (.2, .05, 0))
    lathe('side_plate', [(0, 0), (.05, 0), (.06, .012), (0, .006)], (0, 0, 0), M_por(), dd, 40)
    for k in range(4): rbox(f'danmuji{k}', (.03, .02, .004), (-.012 + k * .008, 0, .012 + k * .002), mat('JJ_Danmuji', 0xf6d21a, 0, .2, coat=.5), dd, .002).rotation_euler = (0, .3, k * .3)
    for k in range(2): stick(f'chopstick{k}', (.18 + k * .01, -.12, .003), (.18 + k * .016, .12, .003), .003, M_satin(), rt, 8)

# ================================================================ 12. pancake stack
def pancake_stack(rt):
    plate('plate', .13, rt)
    pc = mat('PC_Pancake', 0xd8a05a, 0, .55, ntex='bread_nrm.jpg', nstr=1.0)
    for k in range(6):
        lathe(f'pancake{k}', [(0, 0), (.068, 0), (.072, .006), (.068, .013), (0, .013)], (random.Random(k).uniform(-.003, .003), 0, .013 + k * .0135), pc, rt, 40)
    rbox('butter', (.025, .025, .012), (0, 0, .1), mat('PC_Butter', 0xf6dc8a, 0, .2, coat=.6), rt, .004).rotation_euler = (0, 0, .4)
    for k in range(6): sphere(f'berry{k}', .009, (math.cos(k) * .03, math.sin(k) * .03, .102), mat('PC_Blueberry', 0x2a2a5a, 0, .3, coat=.4), rt, 12, 8)
    for k in range(3): sphere(f'strawberry{k}', .013, (.08 + k * .012, -.06, .025), mat('PC_Straw', 0xd2142a, 0, .1, coat=.9, ntex='sponge_nrm.jpg', nstr=.5), rt, 16, 10, (1, 1, 1.2))
    # syrup jug + pouring stream + drips
    jg = node('syrup_jug', rt, (.15, .08, .0))
    lathe('jug_glass', [(0, 0), (.03, 0), (.035, .06), (.028, .09), (.03, .1), (0, .1)], (0, 0, 0), M_glass(), jg, 32)
    lathe('jug_syrup', [(0, .003), (.029, .003), (.033, .05), (0, .05)], (0, 0, 0), mat('PC_Syrup', 0x8a3a0a, 0, .05, transm=.6, ior=1.5), jg, 32)
    torus('jug_handle', .02, .004, (.035, 0, .06), M_glass(), jg, 16, 6, (math.pi / 2, 0, 0))
    syrup = mat('PC_Syrup2', 0x8a3a0a, 0, .05, coat=1, transm=.3)
    drip = node('drips', rt, (0, 0, .1)); drip.scale = (1, 1, .05)
    lathe('syrup_pool', [(0, 0), (.06, -.002), (.065, -.004), (0, .002)], (0, 0, -.004), syrup, drip, 32)
    for k in range(7):
        a = 2 * math.pi * k / 7
        sculpt(f'drip{k}', [E((math.cos(a) * .067, math.sin(a) * .067, -.02), 1, (.006, .006, .02))], drip, syrup, .002, uv=.02)
    D = 3.0
    clip(jg, 'pour', 'location', [(0, (.15, .08, 0)), (.5, (.06, .02, .2)), (2.0, (.06, .02, .2)), (2.5, (.15, .08, 0)), (D, (.15, .08, 0))])
    clip(jg, 'pour', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, -1.9, .4)), (2.0, (0, -1.9, .4)), (2.5, (0, 0, 0)), (D, (0, 0, 0))])
    clip(drip, 'pour', 'scale', [(0, (1, 1, .05)), (.7, (1, 1, .05)), (2.2, (1, 1, 1)), (D, (1, 1, 1))])
    rest(0)

for _k in ('steak_dinner', 'ramen_bowl', 'club_sandwich', 'salad_bowl', 'fruit_tart', 'cocktail_set', 'watermelon', 'cheese_board', 'hotdog', 'jjajangmyeon'):
    globals()[_k] = _grounded(globals()[_k])
ice_cream_cone.keep_origin = True
pancake_stack.keep_origin = True

ASSETS = {'ka_steak_dinner': steak_dinner, 'ka_ramen_bowl': ramen_bowl, 'ka_ice_cream_cone': ice_cream_cone, 'ka_club_sandwich': club_sandwich,
          'ka_salad_bowl': salad_bowl, 'ka_fruit_tart': fruit_tart, 'ka_cocktail_set': cocktail_set, 'ka_watermelon': watermelon,
          'ka_cheese_board': cheese_board, 'ka_hotdog': hotdog, 'ka_jjajangmyeon': jjajangmyeon, 'ka_pancake_stack': pancake_stack}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
