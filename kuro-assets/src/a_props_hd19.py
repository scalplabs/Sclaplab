"""Props HD batch 19 (Korean food 2): odeng skewer pot (steam), budae jjigae (boiling), kimchi jjigae ttukbaegi (bubbling), haemul pajeon,
mandu bamboo steamer (lid lifts, steam), jokbal platter, bossam set, dakgalbi pan (spatula stirs), mul-naengmyeon (ice floats), dwaeji gukbap
(steam), charcoal galbi grill (embers glow, tongs flip), chimaek set (beer foam, chicken).  run: python3 a_props_hd19.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_blackgloss, M_blackmatte, M_glass, M_glow, M_walnut)
from a_props_hd2 import sculpt, E
from a_props_hd5 import puffs
from a_props_hd8 import plate, blob, noodle_bundle, M_por

def M_steel(): return mat('H19_Steel', 0xc8ccd2, 1, .25, rtex='brushed_rgh.jpg')
def M_onggi(): return mat('H19_Ttuk', 0x3a2a24, 0, .45, coat=.5, ntex='concrete_nrm.jpg', nstr=.8)
def M_kimchi(): return mat('H19_Kimchi', 0xffffff, 0, .4, tex='kimchi_col.jpg', ntex='kimchi_nrm.jpg', coat=.4)
def M_green(): return mat('H19_Scallion', 0x5ab83a, 0, .4, coat=.3)
def M_redsoup(): return mat('H19_RedSoup', 0xc8301a, 0, .05, coat=1)
def M_rice(): return mat('H19_Rice', 0xffffff, 0, .7, tex='rice_col.jpg', ntex='rice_nrm.jpg')
def M_pork(): return mat('H19_Pork', 0xf2d8c8, 0, .45, coat=.3, ntex='porkbelly_nrm.jpg', nstr=.6)

def bubbles(parent, center, R, z, n, D, name, m=None, size=.008, seed=1):
    rnd = random.Random(seed)
    for k in range(n):
        a = rnd.uniform(0, 2 * math.pi); r = R * math.sqrt(rnd.random())
        b = node(f'{name}{k}', parent, (center[0] + math.cos(a) * r, center[1] + math.sin(a) * r, z)); b.scale = (.001,) * 3
        sphere(f'{name}_m{k}', size * rnd.uniform(.7, 1.3), (0, 0, 0), m or mat('H19_Bubble', 0xffffff, 0, .05, transm=.6, coat=1), b, 10, 6, (1, 1, .6))
        t0 = rnd.uniform(0, D * .6)
        keys = [(0, (.001,) * 3)]
        for c in range(3):
            t = (t0 + c * D / 3) % D
            keys += [(t, (.001,) * 3), (min(D, t + .15), (1, 1, 1)), (min(D, t + .22), (.001,) * 3)]
        keys.append((D, (.001,) * 3))
        clip(b, 'boil', 'scale', sorted(dict(keys).items()))

def scallions(parent, center, R, z, n, seed=2):
    rnd = random.Random(seed)
    for k in range(n):
        a = rnd.uniform(0, 6.28); r = R * math.sqrt(rnd.random())
        cyl(f'scal{seed}_{k}', .004, .006, (center[0] + math.cos(a) * r, center[1] + math.sin(a) * r, z), M_green(), parent, 8, rot=(rnd.uniform(0, 1), rnd.uniform(0, 1), 0))

# ================================================================ 1. odeng pot
def odeng_pot(rt):
    rbox('stand_tray', (.6, .35, .1), (0, 0, .05), M_steel(), rt, .01)
    rbox('broth', (.56, .31, .005), (0, 0, .095), mat('OD_Broth', 0xc89a5a, 0, .05, coat=1, transm=.3), rt, .003)
    fc = mat('OD_FishCake', 0xe8b878, 0, .5, coat=.3, ntex='bread_nrm.jpg', nstr=.8)
    rnd = random.Random(3)
    for k in range(9):
        x = -.22 + k * .055; y = rnd.uniform(-.06, .06)
        sk = node(f'skewer{k}', rt, (x, y, .09), (rnd.uniform(-.15, .15), .35 + rnd.uniform(-.1, .1), 0))
        stick(f'stick{k}', (0, 0, -.05), (0, 0, .25), .0025, mat('OD_Bamboo', 0xd8c890, 0, .6), sk, 6)
        sculpt(f'folds{k}', [E((.018 * (1 if j % 2 else -1), 0, .02 + j * .026), 1, (.032, .005, .02), (0, (1 if j % 2 else -1) * .35, 0)) for j in range(5)], sk, fc, .002, uv=.03)
    for k in range(3):   # radish & egg in the broth
        cyl(f'radish{k}', .03, .015, (.18 + k * .03, -.1, .09), mat('OD_Radish', 0xe8d8a8, 0, .4, transm=.3), rt, 24)
    lathe('ladle_cup', [(0, 0), (.035, 0), (.04, .03), (0, .03)], (-.24, .1, .09), M_steel(), rt, 24, close_top=False)
    stick('ladle_handle', (-.24, .1, .12), (-.32, .2, .3), .004, M_steel(), rt, 8)
    for k in range(5): lathe(f'paper_cup{k}', [(0, 0), (.025, 0), (.03, .06), (0, .06)], (.3 + (k % 2) * .01, .14, .1 + k * .015), mat('OD_PaperCup', 0xf6f6f2, 0, .7), rt, 24, close_top=False)
    lathe('soy_bottle', [(0, 0), (.025, 0), (.025, .1), (.01, .13), (0, .13)], (.28, -.13, .1), mat('OD_Soy', 0x3a1a0a, 0, .05, transm=.4), rt, 16)
    puffs(rt, (-.1, 0, .12), 6, 3.0, .35, .03, 'steam_', spread=.15)

# ================================================================ 2. budae jjigae
def budae_jjigae(rt):
    lathe('burner', [(0, 0), (.16, 0), (.16, .08), (0, .08)], (0, 0, 0), M_blackgloss(), rt, 4).scale = (1.2, 1, 1)
    pot = node('pot', rt, (0, 0, .085))
    lathe('pot_m', [(0, 0), (.15, 0), (.16, .06), (.155, .06), (.145, .004), (0, .004)], (0, 0, 0), mat('BJ_Pot', 0xc8a84a, 1, .3, rtex='rough_metal.jpg'), pot, 48)
    for s in (-1, 1): rbox(f'handle{s}', (.04, .03, .008), (s * .175, 0, .055), mat('BJ_Pot', 0xc8a84a, 1, .3), pot, .004)
    cyl('soup', .148, .003, (0, 0, .045), M_redsoup(), pot, 48)
    rnd = random.Random(4)
    spam = mat('BJ_Spam', 0xe89a8a, 0, .45, coat=.3)
    for k in range(6): rbox(f'spam{k}', (.04, .03, .008), (math.cos(k * 1.05) * .09, math.sin(k * 1.05) * .09, .05), spam, pot, .002, 2, (.2, .1, k))
    for k in range(8): cyl(f'sausage{k}', .008, .012, (math.cos(k * .8 + .4) * .06, math.sin(k * .8 + .4) * .06, .05), mat('BJ_Sausage', 0xc85a3a, 0, .4, coat=.4), pot, 16, rot=(rnd.uniform(0, .5), rnd.uniform(0, .5), 0))
    noodle_bundle('ramyeon', pot, 26, .1, (0, 0, .048), .045, mat('BJ_Noodle', 0xf2d89a, 0, .35, coat=.4), 4, .0022, 0, .004)
    rbox('cheese', (.05, .05, .003), (0, 0, .058), mat('BJ_Cheese', 0xf2c21a, 0, .3, coat=.6), pot, .002, 2, (0, 0, .4))
    for k in range(5): blob(f'kimchi{k}', .018, (-.1 + k * .04, .08, .05), M_kimchi(), pot, k, .4, 2, (1.3, 1, .4))
    for k in range(4): cyl(f'tofu{k}', .015, .01, (.08, -.06 + k * .03, .05), mat('BJ_Tofu', 0xf6f0e0, 0, .5), pot, 4)
    scallions(pot, (0, 0), .12, .056, 20)
    bubbles(pot, (0, 0), .13, .05, 18, 2.0, 'bub', M_redsoup(), .01)
    puffs(rt, (0, 0, .17), 5, 2.0, .3, .03, 'steam_', spread=.1)

# ================================================================ 3. kimchi jjigae
def kimchi_jjigae(rt):
    rbox('trivet', (.22, .22, .015), (0, 0, .0075), M_walnut(), rt, .004)
    lathe('ttukbaegi', [(0, 0), (.06, 0), (.09, .04), (.1, .08), (.095, .085), (.088, .08), (.08, .04), (.05, .006), (0, .006)], (0, 0, .015), M_onggi(), rt, 48)
    cyl('soup', .087, .003, (0, 0, .085), M_redsoup(), rt, 40)
    for k in range(5): blob(f'kimchi{k}', .02, (math.cos(k * 1.2) * .04, math.sin(k * 1.2) * .04, .088), M_kimchi(), rt, k, .4, 2, (1.4, 1, .35))
    for k in range(4): rbox(f'pork{k}', (.025, .015, .008), (math.cos(k * 1.6 + .6) * .05, math.sin(k * 1.6 + .6) * .05, .089), M_pork(), rt, .003, 2, (0, 0, k))
    for k in range(3): rbox(f'tofu{k}', (.02, .02, .012), (-.02 + k * .02, -.03, .089), mat('KJ_Tofu', 0xf6f0e0, 0, .5), rt, .003)
    scallions(rt, (0, 0), .06, .091, 12, 5)
    bubbles(rt, (0, 0), .07, .087, 12, 1.5, 'bub', M_redsoup(), .008)
    lathe('rice_bowl', [(0, 0), (.035, 0), (.05, .055), (.048, .055), (.033, .003), (0, .003)], (.18, .05, 0), M_steel(), rt, 32)
    sculpt('rice', [E((.18, .05, .055), 1, (.045, .045, .02))], rt, M_rice(), .003, uv=.03)
    puffs(rt, (0, 0, .1), 5, 1.5, .25, .022, 'steam_', spread=.04)

# ================================================================ 4. haemul pajeon
def haemul_pajeon(rt):
    plate('plate', .17, rt)
    pj = mat('HP_Batter', 0xd8a85a, 0, .45, coat=.4, ntex='bread_nrm.jpg', nstr=1.4)
    sculpt('pancake', [E((0, 0, .025), 1, (.14, .14, .012))], rt, pj, .004, uv=.1)
    for k in range(12):
        a = k * .26 - 1.5
        tube(f'scallion{k}', [Vector((-.12, -.08 + k * .015, .035)), Vector((0, -.07 + k * .014 + .01 * math.sin(k), .038)), Vector((.12, -.08 + k * .015, .035))], .005, mat('HP_Green', 0x4a9a2a, 0, .35, coat=.5), rt, 6)
    for k in range(6): sculpt(f'squid{k}', [E((math.cos(k) * .07, math.sin(k) * .07, .038), 1, (.02, .008, .005))], rt, mat('HP_Squid', 0xf2e8e0, 0, .3, coat=.6), .002, uv=.02)
    for k in range(4): torus(f'shrimp{k}', .012, .006, (math.cos(k * 1.6 + .3) * .05, math.sin(k * 1.6 + .3) * .05, .039), mat('HP_Shrimp', 0xf28a6a, 0, .35, coat=.5), rt, 16, 8, (0, 0, k), arc=math.pi * 1.4)
    for k in range(4): sphere(f'chili{k}', .006, (math.cos(k * 2) * .09, math.sin(k * 2) * .09, .039), mat('HP_Chili', 0xd81a1a, 0, .3, coat=.5), rt, 8, 6, (1, 3, .6))
    lathe('dip_bowl', [(0, 0), (.025, 0), (.035, .025), (.033, .025), (.023, .003), (0, .003)], (.2, .1, 0), M_por(), rt, 32)
    cyl('soy_dip', .032, .002, (.2, .1, .02), mat('HP_Soy', 0x3a1a0a, 0, .05, coat=1), rt, 32)
    lathe('makgeolli_bowl', [(0, 0), (.04, 0), (.07, .05), (.068, .05), (.038, .004), (0, .004)], (-.22, .1, 0), mat('HP_Brass', 0xd8a84a, 1, .25), rt, 40)
    cyl('makgeolli', .066, .002, (-.22, .1, .042), mat('HP_Makgeolli', 0xf2ece0, 0, .3), rt, 40)
    for k in range(2): stick(f'chopstick{k}', (.1 + k * .01, -.2, .005), (.25 + k * .01, .0, .005), .0025, M_steel(), rt, 8)

# ================================================================ 5. mandu steamer
def mandu_steamer(rt):
    bamboo = mat('MS_Bamboo', 0xd8b878, 0, .6, ntex='wood_oak_nrm.jpg', nstr=.8)
    lathe('steamer', [(.14, 0), (.15, 0), (.15, .06), (.14, .06)], (0, 0, 0), bamboo, rt, 48, close_top=False, close_bot=False)
    for k in range(10): stick(f'slat{k}', (-.13 + k * .029, -.13, .005), (-.13 + k * .029, .13, .005), .006, bamboo, rt, 6)
    cyl('cloth', .14, .003, (0, 0, .011), mat('MS_Cloth', 0xf6f2e6, 0, .85, ntex='fabric_gray_nrm.jpg'), rt, 48)
    dough = mat('MS_Dough', 0xf8f2e6, 0, .45, transm=.15, coat=.3)
    for k in range(7):
        a = 2 * math.pi * k / 6 if k else 0; r = .085 if k else 0
        m = node(f'mandu{k}', rt, (math.cos(a) * r, math.sin(a) * r, .015), (0, 0, a))
        sculpt(f'mandu_body{k}', [E((0, 0, .015), 1, (.035, .022, .018)), E((0, 0, .028), 1, (.025, .008, .012))], m, dough, .0025, uv=.03)
        for j in range(5): sphere(f'pleat{k}{j}', .005, ((j - 2) * .01, 0, .04 - abs(j - 2) * .003), dough, m, 8, 6, (1, .6, 1))
    lid = node('lid', rt, (0, 0, .06))
    lathe('lid_m', [(0, 0), (.152, 0), (.152, .03), (.1, .05), (0, .055)], (0, 0, 0), bamboo, lid, 48)
    for k in range(12): stick(f'lid_weave{k}', (math.cos(k * .52) * .03, math.sin(k * .52) * .03, .052), (math.cos(k * .52) * .148, math.sin(k * .52) * .148, .03), .002, mat('MS_Weave', 0xa88848, 0, .6), lid, 4)
    lathe('soy_dish', [(0, 0), (.03, 0), (.04, .02), (0, .02)], (.22, .08, 0), M_por(), rt, 32)
    D = 2.0
    clip(lid, 'open', 'location', [(0, (0, 0, .06)), (.3, (0, 0, .06)), (.9, (.08, .1, .2)), (D, (.08, .1, .2))])
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.9, (-.5, .2, 0)), (D, (-.5, .2, 0))])
    puffs(rt, (0, 0, .07), 7, 2.0, .3, .035, 'steam_', t0=.5, spread=.08)
    rest(2.0)

# ================================================================ 6. jokbal platter
def jokbal_platter(rt):
    rbox('board', (.45, .3, .02), (0, 0, .01), mat('JB_Board', 0xffffff, 0, .5, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg'), rt, .01)
    skin = mat('JB_Skin', 0x5a2a14, 0, .25, coat=.8, ntex='leather_brown_nrm.jpg', nstr=.4)
    meat = mat('JB_Meat', 0xa86a4a, 0, .4, coat=.4, ntex='porkbelly_nrm.jpg', nstr=.6)
    for k in range(10):
        sl = node(f'slice{k}', rt, (-.15 + k * .028, .0, .02), (0, .5, 0))
        sculpt(f'slice_meat{k}', [E((0, 0, .025), 1, (.008, .045, .03))], sl, meat, .0025, uv=.03)
        sculpt(f'slice_skin{k}', [E((.002, 0, .052), 1, (.009, .046, .01))], sl, skin, .0025, uv=.03)
    sculpt('bone', [E((.18, .05, .05), 1, (.035, .06, .03)), E((.18, .11, .05), 1, (.025, .025, .025))], rt, skin, .004, uv=.05)
    for k in range(8): rbox(f'lettuce{k}', (.06, .08, .002), (-.1 + (k % 4) * .06, -.13 + (k // 4) * .02, .021 + k * .001), mat('JB_Lettuce', 0x6ab83a, 0, .4, coat=.3), rt, .02, 2, (0, 0, k * .4))
    for k in range(6): cyl(f'garlic{k}', .007, .006, (.15 + (k % 3) * .02, -.1 + (k // 3) * .02, .02), mat('JB_Garlic', 0xf2ecd8, 0, .4), rt, 12)
    lathe('saeujeot', [(0, 0), (.025, 0), (.03, .02), (0, .02)], (.2, -.08, .02), M_por(), rt, 24)
    for k in range(6): sphere(f'tiny_shrimp{k}', .004, (.2 + math.cos(k) * .01, -.08 + math.sin(k) * .01, .038), mat('JB_TinyShrimp', 0xf2c8b8, 0, .3, coat=.6), rt, 6, 4)

# ================================================================ 7. bossam set
def bossam_set(rt):
    plate('plate', .16, rt)
    for k in range(9):
        r = k // 3; c = k % 3
        sl = node(f'pork{k}', rt, (-.06 + c * .05, -.05 + r * .05, .02), (0, 0, .2))
        rbox(f'pork_meat{k}', (.045, .012, .03), (0, 0, .015), M_pork(), sl, .004)
        rbox(f'pork_fat{k}', (.045, .0125, .008), (0, 0, .033), mat('BS_Fat', 0xf8f2ea, 0, .4, coat=.3), sl, .003)
        rbox(f'pork_skin{k}', (.045, .0126, .003), (0, 0, .038), mat('BS_Skin', 0xc8946a, 0, .3, coat=.6), sl, .001)
    lathe('kimchi_dish', [(0, 0), (.05, 0), (.065, .03), (0, .03)], (.2, .0, 0), M_por(), rt, 32)
    for k in range(6): blob(f'radish_kimchi{k}', .015, (.2 + math.cos(k) * .025, math.sin(k) * .025, .035), M_kimchi(), rt, k + 10, .35, 2, (1.2, 1, .7))
    for k in range(5): rbox(f'cabbage_leaf{k}', (.07, .09, .002), (-.2, .02 + k * .004, .005 + k * .002), mat('BS_Napa', 0xe8f0c8, 0, .4, coat=.3), rt, .02, 2, (0, 0, k * .3))
    lathe('ssamjang', [(0, 0), (.025, 0), (.03, .02), (0, .02)], (.1, .15, 0), M_por(), rt, 24)
    cyl('ssamjang_paste', .027, .006, (.1, .15, .015), mat('BS_Ssamjang', 0x8a3a1a, 0, .4), rt, 24)

# ================================================================ 8. dakgalbi pan
def dakgalbi_pan(rt):
    lathe('pan', [(0, 0), (.25, 0), (.27, .04), (.265, .045), (.245, .006), (0, .006)], (0, 0, .03), mat('DG_Pan', 0x1a1a1c, .6, .4), rt, 64)
    rbox('burner', (.4, .4, .03), (0, 0, .015), M_satin(), rt, .01)
    sauce = mat('DG_Sauce', 0xc8401a, 0, .2, coat=.8)
    cyl('sauce_base', .24, .006, (0, 0, .036), sauce, rt, 48)
    rnd = random.Random(6)
    for k in range(18): blob(f'chicken{k}', .022, (rnd.uniform(-.18, .18), rnd.uniform(-.18, .18), .05), mat('DG_Chicken', 0xc8642a, 0, .3, coat=.7, ntex='bread_nrm.jpg', nstr=.5), rt, k, .3, 2, (1.2, 1, .7))
    for k in range(14): rbox(f'cabbage{k}', (.04, .03, .003), (rnd.uniform(-.18, .18), rnd.uniform(-.18, .18), .048), mat('DG_Cabbage', 0xe8e0a0, 0, .3, coat=.5), rt, .01, 2, (rnd.uniform(0, .5), 0, rnd.uniform(0, 3)))
    for k in range(10): cyl(f'tteok{k}', .008, .04, (rnd.uniform(-.17, .17), rnd.uniform(-.17, .17), .05), mat('DG_Tteok', 0xf6f0e6, 0, .4, coat=.4), rt, 12, rot=(math.pi / 2, 0, rnd.uniform(0, 3)))
    for k in range(10): rbox(f'sweet_potato{k}', (.02, .02, .008), (rnd.uniform(-.17, .17), rnd.uniform(-.17, .17), .05), mat('DG_SP', 0xf2c23a, 0, .4, coat=.4), rt, .003, 2, (0, 0, k))
    scallions(rt, (0, 0), .2, .06, 30, 8)
    sp = node('spatula', rt, (.05, -.05, .07))
    rbox('spatula_head', (.08, .06, .003), (0, 0, 0), M_steel(), sp, .004)
    stick('spatula_handle', (0, .03, .002), (0, .25, .12), .006, mat('DG_Handle', 0x1a1a1a, 0, .4), sp, 8)
    D = 2.0
    clip(sp, 'stir', 'location', [(i * .2, (.08 * math.cos(i * 1.2), .08 * math.sin(i * 1.2) - .02, .07)) for i in range(11)])
    clip(sp, 'stir', 'rotation_euler', [(i * .2, (0, 0, i * 1.2)) for i in range(11)])
    puffs(rt, (0, 0, .08), 6, 2.0, .3, .03, 'steam_', spread=.12)

# ================================================================ 9. mul naengmyeon
def naengmyeon(rt):
    lathe('bowl', [(0, 0), (.06, 0), (.11, .06), (.12, .08), (.117, .08), (.107, .06), (.057, .004), (0, .004)], (0, 0, 0), M_steel(), rt, 48)
    cyl('broth', .108, .003, (0, 0, .062), mat('NM_Broth', 0xc8a87a, 0, .03, transm=.6, coat=1), rt, 48)
    noodle_bundle('noodles', rt, 34, .1, (0, 0, .06), .05, mat('NM_Noodle', 0x5a4a3a, 0, .4, coat=.4), 7, .0018, 0, .005)
    sculpt('egg_white', [E((.03, -.02, .078), 1, (.022, .018, .015))], rt, mat('NM_EggW', 0xffffff, 0, .3, coat=.4), .0025, uv=.02)
    sphere('egg_yolk', .012, (.025, -.035, .08), mat('NM_Yolk', 0xf2b81a, 0, .4), rt, 12, 8, (1, .4, 1))
    for k in range(4): rbox(f'beef{k}', (.035, .025, .003), (-.03 + k * .01, .03, .075 + k * .002), mat('NM_Beef', 0x8a5a4a, 0, .5), rt, .003, 2, (0, 0, k * .5))
    for k in range(8): rbox(f'cucumber{k}', (.03, .003, .003), (-.01 + (k % 4) * .006, -.01 + (k // 4) * .006, .08), M_green(), rt, .001, 1, (0, 0, k * .7))
    for k in range(3): cyl(f'pear{k}', .015, .003, (-.04 + k * .01, -.03, .078 + k * .002), mat('NM_Pear', 0xf6f2d8, 0, .3), rt, 4, rot=(0, 0, k))
    ices = []
    for k in range(5):
        i = node(f'ice{k}', rt, (math.cos(k * 1.3) * .08, math.sin(k * 1.3) * .08, .063))
        rbox(f'ice_m{k}', (.025, .025, .015), (0, 0, 0), mat('NM_Ice', 0xffffff, 0, .05, transm=1, ior=1.31), i, .004, 2, (k * .3, k * .5, 0))
        ices.append(i)
    rbox('scissors_l', (.12, .01, .003), (.17, -.08, .002), M_chrome(), rt, .001, 1, (0, 0, .4))
    rbox('scissors_r', (.12, .01, .003), (.17, -.075, .004), M_chrome(), rt, .001, 1, (0, 0, .5))
    lathe('vinegar', [(0, 0), (.02, 0), (.02, .1), (.008, .13), (0, .13)], (-.18, .1, 0), mat('NM_Vinegar', 0xf2e8c8, 0, .05, transm=.6), rt, 16)
    lathe('mustard', [(0, 0), (.018, 0), (.018, .09), (.006, .12), (0, .12)], (-.15, .13, 0), mat('NM_Mustard', 0xf2c21a, 0, .3), rt, 16)
    D = 3.0
    for k, i in enumerate(ices):
        x, y, z = i.location
        clip(i, 'float', 'location', [(j * .3, (x + .005 * math.sin(j + k), y + .005 * math.cos(j * 1.2 + k), z + .002 * math.sin(j * 2 + k))) for j in range(11)])

# ================================================================ 10. dwaeji gukbap
def dwaeji_gukbap(rt):
    lathe('ttukbaegi', [(0, 0), (.07, 0), (.1, .05), (.11, .09), (.105, .095), (.098, .09), (.09, .05), (.065, .006), (0, .006)], (0, 0, 0), M_onggi(), rt, 48)
    cyl('soup', .097, .003, (0, 0, .085), mat('DK_Broth', 0xf2ead8, 0, .1, coat=1), rt, 40)
    for k in range(8): rbox(f'pork{k}', (.035, .02, .005), (math.cos(k * .8) * .05, math.sin(k * .8) * .05, .088 + (k % 2) * .002), M_pork(), rt, .003, 2, (.1, 0, k))
    scallions(rt, (0, 0), .07, .092, 30, 9)
    for k in range(6): sphere(f'pepper_flake{k}', .003, (math.cos(k * 1.1) * .02, math.sin(k * 1.1) * .02, .091), mat('DK_Pepper', 0xc81a1a, 0, .5), rt, 6, 4)
    sides = [(.2, .07, M_kimchi()), (.2, -.07, mat('DK_Radish', 0xd84a2a, 0, .35, coat=.3)), (-.2, .07, mat('DK_Onion', 0xf2ecd8, 0, .4, coat=.3)), (-.2, -.07, mat('DK_Gochu', 0x3a8a2a, 0, .35, coat=.5))]
    for k, (x, y, m) in enumerate(sides):
        lathe(f'side_dish{k}', [(0, 0), (.035, 0), (.05, .02), (0, .02)], (x, y, 0), M_por(), rt, 32)
        for j in range(4): blob(f'side{k}{j}', .012, (x + (j % 2 - .5) * .02, y + (j // 2 - .5) * .02, .025), m, rt, k * 4 + j, .35, 2, (1.3, 1, .6))
    lathe('saeujeot', [(0, 0), (.02, 0), (.025, .018), (0, .018)], (0, .16, 0), M_por(), rt, 24)
    lathe('rice_bowl', [(0, 0), (.035, 0), (.05, .055), (.048, .055), (.033, .003), (0, .003)], (0, -.17, 0), M_steel(), rt, 32)
    sculpt('rice', [E((0, -.17, .055), 1, (.045, .045, .02))], rt, M_rice(), .003, uv=.03)
    puffs(rt, (0, 0, .1), 6, 2.0, .3, .025, 'steam_', spread=.05)

# ================================================================ 11. charcoal galbi grill
def galbi_grill(rt):
    lathe('brazier', [(0, 0), (.14, 0), (.17, .12), (.175, .14), (.165, .14), (.155, .12), (0, .02)], (0, 0, 0), mat('GG_Brazier', 0x2a2a2a, .7, .5, rtex='rough_metal.jpg'), rt, 48)
    embers = []
    for k in range(14):
        e = node(f'coal{k}', rt, (random.Random(k).uniform(-.08, .08), random.Random(k + 1).uniform(-.08, .08), .1))
        crumple(f'coal_m{k}', .025, (0, 0, 0), mat('GG_Coal', 0x1a1a1a, 0, .9, emit=0xff4a1a, emit_s=2.5), e, k, 2, .4)
        embers.append(e)
    for k in range(11):
        x = -.145 + k * .029; h = math.sqrt(max(0, .163 ** 2 - x ** 2))
        stick(f'grate_x{k}', (x, -h, .145), (x, h, .145), .002, M_steel(), rt, 4)
    torus('grate_ring', .165, .004, (0, 0, .145), M_steel(), rt, 48, 4)
    meat = mat('GG_Galbi', 0x6a2a1a, 0, .35, coat=.7, ntex='porkbelly_nrm.jpg', nstr=.8)
    pieces = []
    for k in range(5):
        p = node(f'galbi{k}', rt, (-.1 + k * .05, (k % 2 - .5) * .06, .15))
        rbox(f'galbi_m{k}', (.04, .11, .008), (0, 0, .004), meat, p, .004)
        rbox(f'galbi_bone{k}', (.012, .02, .01), (0, -.055, .006), mat('GG_Bone', 0xe8dcc0, 0, .4), p, .003)
        for j in range(3): rbox(f'char{k}{j}', (.042, .004, .0005), (0, -.03 + j * .03, .0085), M_blackmatte(), p, .0002)
        pieces.append(p)
    tg = node('tongs', rt, (.05, .2, .2), (0, 0, 0))
    for s in (-1, 1): rbox(f'tong{s}', (.008, .22, .003), (s * .006, 0, 0), M_steel(), tg, .001, 1, (0, 0, s * .03))
    rbox('scissors', (.14, .012, .004), (-.22, .05, .1), M_steel(), rt, .002, 1, (0, 0, .3))
    D = 2.0
    for k, e in enumerate(embers):
        clip(e, 'grill', 'scale', [(i * .2, (1 + .06 * math.sin(i * 1.7 + k),) * 3) for i in range(11)])
    p = pieces[2]
    clip(p, 'grill', 'rotation_euler', [(0, (0, 0, 0)), (.8, (0, 0, 0)), (1.2, (0, math.pi, 0)), (D, (0, math.pi, 0))])
    clip(p, 'grill', 'location', [(0, p.location[:]), (.8, p.location[:]), (1.0, (p.location.x, p.location.y, .22)), (1.2, (p.location.x, p.location.y, .158)), (D, (p.location.x, p.location.y, .158))])
    clip(tg, 'grill', 'location', [(0, (.05, .2, .2)), (.7, (0, .05, .17)), (1.2, (0, .05, .2)), (D, (.05, .2, .22))])
    puffs(rt, (0, 0, .17), 6, 2.0, .35, .03, 'smoke_', spread=.1)

# ================================================================ 12. chimaek set
def chimaek_set(rt):
    rbox('box', (.3, .25, .06), (0, 0, .03), mat('CM_Box', 0xf2e8d8, 0, .8), rt, .006)
    rbox('box_paper', (.28, .23, .002), (0, 0, .061), mat('CM_Paper', 0xf6f0e0, 0, .7), rt, .002)
    fried = mat('CM_Fried', 0xc87a2a, 0, .6, coat=.2, ntex='bread_nrm.jpg', nstr=2)
    yang = mat('CM_Yangnyeom', 0xa82a1a, 0, .2, coat=.9, ntex='bread_nrm.jpg', nstr=.8)
    rnd = random.Random(9)
    for k in range(14):
        m = fried if k < 8 else yang
        x, y = rnd.uniform(-.11, .11), rnd.uniform(-.09, .09)
        if k % 3 == 0:
            d = node(f'drum{k}', rt, (x, y, .075), (0, math.pi / 2 - .3, rnd.uniform(0, 3)))
            sculpt(f'drum_m{k}', [E((0, 0, 0), 1, (.028, .028, .04)), E((0, 0, -.045), 1, (.012, .012, .02))], d, m, .003, uv=.03)
            cyl(f'drum_bone{k}', .006, .02, (0, 0, -.065), mat('CM_Bone', 0xf2ead8, 0, .5), d, 8)
        else:
            blob(f'piece{k}', .03, (x, y, .08), m, rt, k, .35, 3, (1.2, 1, .8))
    for k in range(10): sphere(f'sesame{k}', .002, (rnd.uniform(-.1, .1), rnd.uniform(-.08, .08), .1), mat('CM_Sesame', 0xf6f0d8, 0, .4), rt, 4, 3, (1, .6, .4))
    lathe('pickled_radish', [(0, 0), (.04, 0), (.045, .03), (0, .03)], (.25, .1, 0), mat('CM_Plastic', 0xffffff, 0, .1, transm=.7), rt, 4)
    for k in range(6): rbox(f'radish{k}', (.015, .015, .015), (.25 + (k % 3 - 1) * .017, .1 + (k // 3 - .5) * .017, .012), mat('CM_Radish', 0xf6f2c8, 0, .3, transm=.3), rt, .002)
    gl = node('beer', rt, (-.25, .1, 0))
    lathe('glass', [(0, 0), (.04, 0), (.048, .2), (.045, .2), (.037, .006), (0, .006)], (0, 0, 0), M_glass(), gl, 40)
    cyl('beer_m', .043, .15, (0, 0, .006), mat('CM_Beer', 0xe8a81a, 0, .05, transm=.7, ior=1.33), gl, 40, r2=.046)
    foam = node('foam', gl, (0, 0, .156))
    sculpt('foam_m', [E((0, 0, .01), 1, (.046, .046, .02))], foam, mat('CM_Foam', 0xfffcf2, 0, .8, ntex='sponge_nrm.jpg', nstr=1.5), .003, uv=.03)
    bubbles(gl, (0, 0), .03, .08, 10, 2.0, 'fizz', mat('CM_Fizz', 0xfff2c8, 0, .1, transm=.5), .003, 3)
    D = 2.0
    clip(foam, 'boil', 'scale', [(i * .2, (1, 1, 1 + .1 * math.sin(i * 1.3))) for i in range(11)])

for _k in ('odeng_pot', 'budae_jjigae', 'kimchi_jjigae', 'haemul_pajeon', 'mandu_steamer', 'jokbal_platter', 'bossam_set', 'dakgalbi_pan',
           'naengmyeon', 'dwaeji_gukbap', 'galbi_grill', 'chimaek_set'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('odeng_pot', 'budae_jjigae', 'kimchi_jjigae', 'haemul_pajeon', 'mandu_steamer', 'jokbal_platter',
                                            'bossam_set', 'dakgalbi_pan', 'naengmyeon', 'dwaeji_gukbap', 'galbi_grill', 'chimaek_set')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
