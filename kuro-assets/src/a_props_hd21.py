"""Props HD batch 21 (holidays & celebrations): Christmas mantel (fire flickers, stockings sway), Santa's gift sack, advent wreath (candles light),
Halloween candy bucket, songpyeon on pine needles, tteokguk (New Year soup, steam), bokjori pair (sway), Valentine chocolate box (lid opens),
helium balloon bunch (bob), party popper (confetti bursts), pinata (swings), party blower set (blower unrolls).
run: python3 a_props_hd21.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass, M_blackgloss, M_blackmatte, M_glass, M_glow, M_walnut)
from a_props_hd2 import sculpt, E
from a_props_hd5 import puffs
from a_props_hd8 import plate, blob, M_por

def M_felt(name, c): return mat(f'H21_Felt_{name}', c, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=1.5)
def M_satinr(name, c): return mat(f'H21_Ribbon_{name}', c, 0, .25, coat=.8)

def gift(name, parent, loc, size, pc, rc, rz=0):
    g = node(name, parent, loc, (0, 0, rz))
    rbox(name + '_box', size, (0, 0, size[2] / 2), mat(f'H21_Paper{pc:06x}', pc, 0, .4, coat=.4), g, .004)
    rbox(name + '_r1', (size[0] + .002, .012, size[2] + .002), (0, 0, size[2] / 2), M_satinr(f'{rc:06x}', rc), g, .002)
    rbox(name + '_r2', (.012, size[1] + .002, size[2] + .002), (0, 0, size[2] / 2), M_satinr(f'{rc:06x}', rc), g, .002)
    for s in (-1, 1): sculpt(f'{name}_loop{s}', [E((s * .02, 0, size[2] + .012), 1, (.02, .007, .012), (0, s * .5, 0))], g, M_satinr(f'{rc:06x}', rc), .002, uv=.05)
    return g

# ================================================================ 1. christmas mantel
def xmas_mantel(rt):
    brick = mat('XM_Brick', 0xa8482a, 0, .85, ntex='concrete_nrm.jpg', nstr=1.5)
    rbox('surround_l', (.3, .3, 1.0), (-.6, 0, .5), brick, rt, .01)
    rbox('surround_r', (.3, .3, 1.0), (.6, 0, .5), brick, rt, .01)
    rbox('lintel', (1.5, .3, .25), (0, 0, .9), brick, rt, .01)
    rbox('mantel', (1.7, .4, .07), (0, -.03, 1.06), M_walnut(), rt, .01)
    rbox('hearth', (1.6, .5, .06), (0, -.1, .03), mat('XM_Stone', 0xffffff, 0, .7, tex='stone_gray_col.jpg', ntex='stone_gray_nrm.jpg'), rt, .01)
    rbox('firebox', (.9, .05, .75), (0, .12, .43), M_blackmatte(), rt, .01)
    for k in range(3): cyl(f'log{k}', .05, .5, (-.25, .0 + k * .03, .12 + (k == 2) * .08), mat('XM_Log', 0x5a3a20, 0, .85, ntex='wood_dark_nrm.jpg', nstr=2), rt, 16, rot=(0, math.pi / 2, (k - 1) * .3))
    flames = []
    for k in range(5):
        f = node(f'flame{k}', rt, (-.15 + k * .075, .02, .2))
        sculpt(f'flame_m{k}', [E((0, 0, .08), 1, (.04, .03, .1))], f, M_glow('XM_Flame', 0xffa83a, 10), .006, uv=.05)
        flames.append(f)
    # garland & stockings
    pts = [Vector((-.85 + i * .1, -.24, 1.05 - .08 * math.sin(i / 17 * math.pi * 3) ** 2)) for i in range(18)]
    tube('garland', pts, .03, mat('XM_Pine', 0x2a6a3a, 0, .8, ntex='grass_nrm.jpg', nstr=2), rt, 8)
    for i in range(0, 18, 2): sphere(f'bauble{i}', .022, tuple(pts[i] + Vector((0, -.03, -.02))), mat(f'XM_Bauble{i % 3}', [0xd81a2a, 0xf2c21a, 0x1a6ad8][i % 3], .6, .2, coat=1), rt, 12, 8)
    stockings = []
    for k, c in enumerate((0xd81a2a, 0x2a8a4a, 0xd81a2a)):
        st = node(f'stocking{k}', rt, (-.5 + k * .5, -.22, 1.02))
        sculpt(f'sock{k}', [E((0, 0, -.15), 1, (.06, .03, .13)), E((.05, 0, -.28), 1, (.08, .03, .045))], st, M_felt(f'Sock{k}', c), .004, uv=.1)
        sculpt(f'cuff{k}', [E((0, 0, -.03), 1, (.07, .035, .035))], st, M_felt('White', 0xf6f6f2), .004, uv=.1)
        stick(f'hook{k}', (0, .02, 0), (0, .02, .04), .004, M_gold(), st, 6)
        stockings.append(st)
    for k in range(3): gift(f'gift{k}', rt, (-.4 + k * .35, -.3, .06), (.15 + k * .03, .12, .1 + k * .02), [0xf2f2ee, 0x1a4aa8, 0xd81a2a][k], [0xd81a2a, 0xf2c21a, 0xf2f2ee][k], k * .3)
    for k in range(2): lathe(f'candle{k}', [(0, 0), (.025, 0), (.025, .15), (0, .15)], (-.7 + k * 1.4, -.05, 1.095), mat('XM_Candle', 0xf6f0e0, 0, .5, transm=.2), rt, 24)
    D = 2.0
    for k, f in enumerate(flames):
        clip(f, 'cozy', 'scale', [(i * .1, (1 + .1 * math.sin(i * 2.3 + k), 1, 1 + .25 * math.sin(i * 3.1 + k * 1.3))) for i in range(21)])
    for k, st in enumerate(stockings):
        clip(st, 'cozy', 'rotation_euler', [(i * .25, (.05 * math.sin(i * .9 + k), 0, .04 * math.sin(i * .7 + k))) for i in range(9)])

# ================================================================ 2. santa sack
def santa_sack(rt):
    sculpt('sack', [E((0, 0, .3), 1, (.32, .28, .3)), E((0, 0, .62), 1, (.12, .1, .1))], rt, mat('SS_Sack', 0xa81a1a, 0, .85, ntex='fabric_red_nrm.jpg', nstr=1.2), .01, uv=.2)
    tube('tie', [Vector((-.12, -.1, .62)), Vector((0, -.12, .6)), Vector((.12, -.1, .62))], .015, mat('SS_Rope', 0xd8b878, 0, .8), rt, 6)
    cols = [(0xf2f2ee, 0xd81a2a), (0x2a8a4a, 0xf2c21a), (0x1a4aa8, 0xf2f2ee), (0xf2c21a, 0xd81a2a)]
    for k, (pc, rc) in enumerate(cols):
        gift(f'top_gift{k}', rt, (-.08 + (k % 2) * .16, -.02 + (k // 2) * .06, .66 + (k // 2) * .05), (.12, .1, .1), pc, rc, k * .7)
    for k in range(3): gift(f'floor_gift{k}', rt, (.4 + k * .05, -.2 + k * .2, 0), (.18, .16, .12 + k * .03), cols[k][0], cols[k][1], k)
    sculpt('teddy', [E((-.3, -.3, .08), 1, (.07, .06, .08)), E((-.3, -.32, .2), 1, (.06, .06, .055)), E((-.34, -.32, .25), 1, (.02, .02, .02)), E((-.26, -.32, .25), 1, (.02, .02, .02))], rt, mat('SS_Teddy', 0xb8784a, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=2), .004, uv=.1)
    cyl('candy_cane', .012, .3, (-.15, .25, .55), mat('SS_Cane', 0xf6f6f2, 0, .3, coat=.6), rt, 16, rot=(.3, .2, 0))

# ================================================================ 3. advent wreath
def advent_wreath(rt):
    torus('wreath_base', .22, .06, (0, 0, .05), mat('AW_Pine', 0x2a5a2a, 0, .8, ntex='grass_nrm.jpg', nstr=2.5), rt, 48, 12)
    for k in range(24):
        a = 2 * math.pi * k / 24
        sphere(f'berry{k}', .012, (math.cos(a) * (.22 + .05 * (k % 2)), math.sin(a) * (.22 + .05 * (k % 2)), .1), mat('AW_Berry', 0xc81a1a, 0, .2, coat=1), rt, 8, 6)
    for k in range(8):
        a = 2 * math.pi * k / 8 + .2
        sculpt(f'pinecone{k}', [E((math.cos(a) * .22, math.sin(a) * .22, .1), 1, (.018, .018, .03))], rt, mat('AW_Cone', 0x5a3a20, 0, .8, ntex='bread_nrm.jpg', nstr=2), .003, uv=.03)
    flames = []
    for k in range(4):
        a = 2 * math.pi * k / 4 + math.pi / 4
        c = mat(f'AW_Candle{k}', [0x6a1a8a, 0x6a1a8a, 0xd86aa8, 0x6a1a8a][k], 0, .5, transm=.15)
        lathe(f'candle{k}', [(0, 0), (.025, 0), (.025, .18 - k * .02), (0, .18 - k * .02)], (math.cos(a) * .22, math.sin(a) * .22, .08), c, rt, 24)
        f = node(f'flame{k}', rt, (math.cos(a) * .22, math.sin(a) * .22, .27 - k * .02)); f.scale = (.001,) * 3
        sphere(f'flame_m{k}', .01, (0, 0, .012), M_glow('AW_Flame', 0xffb84a, 14), f, 10, 6, (1, 1, 2.2))
        flames.append(f)
    D = 3.0
    for k, f in enumerate(flames):
        t0 = .3 + k * .6
        clip(f, 'light', 'scale', [(0, (.001,) * 3), (t0, (.001,) * 3), (t0 + .1, (1, 1, 1))] + [(t0 + .2 + i * .1, (1, 1, 1 + .15 * math.sin(i * 2.7))) for i in range(int((D - t0 - .2) / .1))])
    rest(3.0)

# ================================================================ 4. halloween candy bucket
def candy_bucket(rt):
    orange = mat('HC_Orange', 0xf27a1a, 0, .35, coat=.6)
    lathe('bucket', [(0, 0), (.1, 0), (.14, .05), (.15, .14), (.13, .2), (.125, .2), (.14, .14), (.13, .05), (.095, .005), (0, .005)], (0, 0, 0), orange, rt, 48)
    for s in (-1, 1):
        verts = [(s * .06 - .025, -.149, .12), (s * .06 + .025, -.149, .12), (s * .06, -.149, .15)]
        mesh_obj(f'eye{s}', verts, [(0, 1, 2)], M_blackmatte(), rt)
    verts = [(-.07, -.149, .07), (.07, -.149, .07), (.05, -.149, .045), (.02, -.149, .06), (0, -.149, .04), (-.02, -.149, .06), (-.05, -.149, .045)]
    mesh_obj('mouth', verts, [tuple(range(7))], M_blackmatte(), rt)
    tube('handle', [Vector((-.13, 0, .18)), Vector((-.1, 0, .32)), Vector((0, 0, .36)), Vector((.1, 0, .32)), Vector((.13, 0, .18))], .006, M_blackmatte(), rt, 6)
    rnd = random.Random(7)
    for k in range(30):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0, .1); z = .17 + rnd.uniform(0, .05)
        kind = k % 3
        c = [0xd81a3a, 0xf2c21a, 0x2a8a4a, 0x8a3ac8, 0xf2f2ee][k % 5]
        if kind == 0: rbox(f'bar{k}', (.04, .015, .01), (math.cos(a) * r, math.sin(a) * r, z), mat(f'HC_Wrap{k % 5}', c, 0, .3, coat=.6), rt, .003, 2, (rnd.uniform(0, 1), 0, a))
        elif kind == 1:
            sphere(f'sweet{k}', .012, (math.cos(a) * r, math.sin(a) * r, z), mat(f'HC_Wrap{k % 5}', c, 0, .3, coat=.6), rt, 10, 6)
            for s in (-1, 1): cyl(f'twist{k}{s}', .008, .01, (math.cos(a) * r + s * .015, math.sin(a) * r, z), mat(f'HC_Wrap{k % 5}', c, 0, .3, coat=.6), rt, 8, r2=.002, rot=(0, s * math.pi / 2, 0))
        else:
            stick(f'lolly_stick{k}', (math.cos(a) * r, math.sin(a) * r, z), (math.cos(a) * r, math.sin(a) * r, z + .06), .002, mat('HC_Stick', 0xf6f6f2, 0, .5), rt, 4)
            cyl(f'lolly{k}', .015, .006, (math.cos(a) * r, math.sin(a) * r, z + .06), mat(f'HC_Wrap{k % 5}', c, 0, .2, coat=.8), rt, 16, rot=(math.pi / 2, 0, a))
    for k in range(6): sphere(f'spilled{k}', .012, (.2 + k * .03, -.1 + (k % 2) * .04, .012), mat(f'HC_Wrap{k % 5}', [0xd81a3a, 0xf2c21a, 0x2a8a4a, 0x8a3ac8, 0xf2f2ee][k % 5], 0, .3, coat=.6), rt, 10, 6)

# ================================================================ 5. songpyeon
def songpyeon(rt):
    rbox('tray', (.4, .3, .02), (0, 0, .01), M_walnut(), rt, .01)
    pine = mat('SP_Needle', 0x3a6a2a, 0, .6)
    rnd = random.Random(2)
    for k in range(60):
        x, y = rnd.uniform(-.17, .17), rnd.uniform(-.12, .12); a = rnd.uniform(0, 3.14)
        stick(f'needle{k}', (x, y, .022), (x + math.cos(a) * .05, y + math.sin(a) * .05, .023), .0012, pine, rt, 4)
    cols = [0xf6f2ea, 0x8ac86a, 0xf2a8c8, 0xf2d87a]
    for k in range(14):
        x = -.14 + (k % 5) * .07; y = -.08 + (k // 5) * .08
        s = node(f'song{k}', rt, (x, y, .025), (0, 0, rnd.uniform(0, 3)))
        sculpt(f'song_m{k}', [E((0, 0, .014), 1, (.028, .016, .015)), E((-.015, 0, .012), 1, (.012, .013, .012)), E((.015, 0, .012), 1, (.012, .013, .012))], s, mat(f'SP_Dough{k % 4}', cols[k % 4], 0, .3, coat=.5, transm=.1), .0022, uv=.03)
    lathe('honey', [(0, 0), (.03, 0), (.04, .03), (0, .03)], (.24, .1, 0), M_por(), rt, 24)
    rbox('moon_card', (.1, .002, .07), (-.24, .12, .06), mat('SP_Card', 0xf2e8c8, 0, .6), rt, .002, 2, (.3, 0, .2))

# ================================================================ 6. tteokguk
def tteokguk(rt):
    lathe('bowl', [(0, 0), (.05, 0), (.09, .05), (.1, .07), (.097, .07), (.087, .05), (.047, .004), (0, .004)], (0, 0, 0), mat('TG_Brass', 0xd8a84a, 1, .25), rt, 48)
    cyl('broth', .088, .003, (0, 0, .055), mat('TG_Broth', 0xf2ead8, 0, .1, coat=1, transm=.2), rt, 40)
    rnd = random.Random(3)
    for k in range(16):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .065)
        rbox(f'tteok{k}', (.03, .018, .004), (math.cos(a) * r, math.sin(a) * r, .058), mat('TG_Tteok', 0xf8f6f0, 0, .35, coat=.4, transm=.1), rt, .006, 2, (rnd.uniform(0, .3), 0, rnd.uniform(0, 3)))
    for k in range(8): rbox(f'egg_y{k}', (.025, .003, .001), (rnd.uniform(-.05, .05), rnd.uniform(-.05, .05), .061), mat('TG_EggY', 0xf2c21a, 0, .4), rt, .0005, 1, (0, 0, rnd.uniform(0, 3)))
    for k in range(8): rbox(f'egg_w{k}', (.025, .003, .001), (rnd.uniform(-.05, .05), rnd.uniform(-.05, .05), .061), mat('TG_EggW', 0xffffff, 0, .4), rt, .0005, 1, (0, 0, rnd.uniform(0, 3)))
    for k in range(12): rbox(f'laver{k}', (.012, .002, .0005), (rnd.uniform(-.02, .02), rnd.uniform(-.02, .02), .062), mat('TG_Laver', 0x1a2a1a, 0, .4), rt, .0002, 1, (0, 0, rnd.uniform(0, 3)))
    for k in range(6): rbox(f'beef{k}', (.012, .008, .004), (rnd.uniform(-.04, .04), rnd.uniform(-.04, .04), .06), mat('TG_Beef', 0x5a3a2a, 0, .5), rt, .002)
    stick('spoon', (.12, -.1, .002), (.22, .05, .002), .004, mat('TG_Brass', 0xd8a84a, 1, .25), rt, 8)
    sphere('spoon_bowl', .018, (.12, -.1, .003), mat('TG_Brass', 0xd8a84a, 1, .25), rt, 16, 8, (1, 1.3, .2))
    puffs(rt, (0, 0, .07), 6, 2.0, .3, .025, 'steam_', spread=.04)

# ================================================================ 7. bokjori pair
def bokjori(rt):
    rbox('beam', (.5, .06, .06), (0, 0, 1.2), M_walnut(), rt, .01)
    weave = mat('BJ_Bamboo', 0xd8b878, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=2.5)
    pairs = []
    for k, s in enumerate((-1, 1)):
        p = node(f'bok{k}', rt, (s * .12, 0, 1.17), (0, 0, s * .2))
        stick(f'cord{k}', (0, 0, 0), (0, 0, -.15), .003, M_satinr('Red', 0xc81a1a), p, 6)
        b = node(f'scoop{k}', p, (0, 0, -.15), (.5, 0, 0))
        sculpt(f'scoop_m{k}', [E((0, -.08, 0), 1, (.07, .1, .04)), E((0, -.08, .02), 1, (.06, .09, .035), neg=True)], b, weave, .004, uv=.1)
        stick(f'scoop_handle{k}', (0, 0, 0), (0, .15, 0), .008, weave, b, 6)
        for j in range(3): sphere(f'coin{k}{j}', .012, (0, -.06 + j * .02, .025), M_gold(), b, 10, 6, (1, 1, .2))
        rbox(f'tag{k}', (.05, .002, .07), (0, -.05, -.06), mat('BJ_Tag', 0xc81a1a, 0, .5), b, .002)
        pairs.append(p)
    D = 2.0
    for k, p in enumerate(pairs):
        base = p.rotation_euler.z
        clip(p, 'sway', 'rotation_euler', [(i * .25, (.08 * math.sin(i * .9 + k), 0, base + .05 * math.sin(i * .6 + k))) for i in range(9)])

# ================================================================ 8. valentine chocolate box
def valentine_box(rt):
    red = mat('VB_Box', 0xc81a3a, 0, .25, coat=.8)
    heart = [(0, -.1)] + [(math.copysign(1, math.cos(t)) * .0 + .1 * math.sin(t) ** 3 * 1.6 / 1.6, .08 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in [i * 2 * math.pi / 40 for i in range(1, 40)]]
    base = extrude_shape('base', heart, .05, red, rt); base.rotation_euler = (math.pi / 2, 0, 0); base.location = (0, 0, 0); bevel(base, .006, 3)
    tray = extrude_shape('tray', [(x * .9, y * .9) for x, y in heart], .002, mat('VB_Gold', 0xd8b84a, 1, .3), rt); tray.rotation_euler = (math.pi / 2, 0, 0); tray.location = (0, 0, .0)
    choc = [mat('VB_Dark', 0x3a1a0a, 0, .3, coat=.6), mat('VB_Milk', 0x8a4a24, 0, .3, coat=.6), mat('VB_White', 0xf2e8d8, 0, .3, coat=.6)]
    pos = [(-.06, .03), (0, .04), (.06, .03), (-.04, -.02), (.04, -.02), (0, -.06), (-.08, .07), (.08, .07)]
    for k, (x, y) in enumerate(pos):
        if k % 3 == 0: sculpt(f'truffle{k}', [E((x, y, .035), 1, (.016, .016, .014))], rt, choc[k % 3], .002, uv=.02)
        elif k % 3 == 1: rbox(f'square{k}', (.026, .026, .014), (x, y, .033), choc[k % 3], rt, .004)
        else: cyl(f'round{k}', .014, .014, (x, y, .026), choc[k % 3], rt, 20)
    lid = node('lid', rt, (0, .1, .05))
    lm = extrude_shape('lid_m', heart, .025, red, lid); lm.rotation_euler = (math.pi / 2, 0, 0); lm.location = (0, -.1, .0125); bevel(lm, .006, 3)
    rbox('lid_ribbon', (.2, .012, .027), (0, -.1, .0125), M_satinr('Gold', 0xd8b84a), lid, .002)
    sculpt('lid_bow', [E((-.02, -.1, .03), 1, (.02, .007, .012), (0, -.5, 0)), E((.02, -.1, .03), 1, (.02, .007, .012), (0, .5, 0))], lid, M_satinr('Gold', 0xd8b84a), .002, uv=.03)
    rbox('card', (.08, .002, .06), (.18, -.05, .03), mat('VB_Card', 0xf6e8ea, 0, .6), rt, .002, 2, (-.2, 0, -.3))
    text_mesh('card_txt', 'LOVE', .015, (.18, -.052, .03), mat('VB_Ink', 0xc81a3a, 0, .5), rt, .0002, (math.pi / 2 - .2, 0, -.3))
    D = 1.5
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.0, (-1.9, 0, 0)), (D, (-1.9, 0, 0))])
    rest(1.5)

# ================================================================ 9. balloon bunch
def balloon_bunch(rt):
    rbox('weight', (.06, .06, .05), (0, 0, .025), mat('BB_Weight', 0xf2c21a, .6, .3), rt, .015)
    cols = [0xd81a3a, 0x1a6ad8, 0xf2c21a, 0x2ac86a, 0xc83ad8, 0xf28a1a, 0xf2f2f2]
    balloons = []
    rnd = random.Random(4)
    for k, c in enumerate(cols):
        a = 2 * math.pi * k / 7; r = .12 + (k % 2) * .06; h = 1.3 + rnd.uniform(-.1, .15)
        b = node(f'balloon{k}', rt, (math.cos(a) * r, math.sin(a) * r, h))
        sphere(f'balloon_m{k}', .13, (0, 0, .15), mat(f'BB_Latex{k}', c, 0, .15, coat=1, transm=.1), b, 32, 16, (1, 1, 1.18))
        cyl(f'knot{k}', .012, .02, (0, 0, -.005), mat(f'BB_Latex{k}', c, 0, .15, coat=1), b, 12, r2=.006)
        tube(f'string{k}', [Vector((0, 0, -.01)), Vector((-math.cos(a) * r * .4, -math.sin(a) * r * .4, -h * .5)), Vector((-math.cos(a) * r, -math.sin(a) * r, -h + .06))], .0015, mat('BB_String', 0xf6f6f2, 0, .4), b, 4)
        sphere(f'shine{k}', .025, (-.05, -.08, .24), mat('BB_Shine', 0xffffff, 0, .1, emit=0xffffff, emit_s=1, alpha=.7), b, 10, 6, (1, .4, 1.4))
        balloons.append(b)
    sculpt('star_balloon', [E((0, 0, 1.75), 1, (.1, .03, .1))], rt, mat('BB_Foil', 0xd8b84a, 1, .15), .005, uv=.1)
    D = 3.0
    for k, b in enumerate(balloons):
        x, y, z = b.location
        clip(b, 'bob', 'location', [(i * .3, (x + .02 * math.sin(i * .7 + k), y + .02 * math.cos(i * .6 + k), z + .03 * math.sin(i * .9 + k))) for i in range(11)])
        clip(b, 'bob', 'rotation_euler', [(i * .3, (.06 * math.sin(i * .8 + k), .06 * math.cos(i * .7 + k), 0)) for i in range(11)])

# ================================================================ 10. party popper
def party_popper(rt):
    pp = node('popper', rt, (0, 0, .02), (math.pi / 2 - .5, 0, 0))
    cyl('cone', .035, .12, (0, 0, 0), mat('PP_Foil', 0xd8b84a, 1, .2, ntex='rough_metal.jpg', nstr=.5), pp, 24, r2=.012)
    for k in range(5): torus(f'stripe{k}', .033 - k * .004, .002, (0, 0, .02 + k * .02), mat(f'PP_Stripe{k % 2}', [0xd81a3a, 0x1a6ad8][k % 2], 0, .3), pp, 24, 4)
    stick('string', (0, 0, .12), (0, .02, .16), .0015, mat('PP_String', 0xf6f6f2, 0, .4), pp, 4)
    bits = []
    rnd = random.Random(6)
    cols = [0xd81a3a, 0x1a6ad8, 0xf2c21a, 0x2ac86a, 0xc83ad8, 0xffffff]
    for k in range(40):
        b = node(f'confetti{k}', pp, (0, 0, -.005)); b.scale = (.001,) * 3
        if k % 4 == 0:
            tube(f'streamer{k}', [Vector((0, 0, 0)), Vector((.02, 0, -.05)), Vector((-.02, 0, -.1)), Vector((.01, 0, -.15))], .002, mat(f'PP_C{k % 6}', cols[k % 6], 0, .3, double=True), b, 3).scale = (2, .3, 1)
        else:
            rbox(f'bit{k}', (.01, .006, .0006), (0, 0, 0), mat(f'PP_C{k % 6}', cols[k % 6], 0, .3, double=True), b, .0002, 1, (rnd.uniform(0, 3), rnd.uniform(0, 3), 0))
        d = Vector((rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), -1)).normalized()
        bits.append((b, d, rnd.uniform(.6, 1.2), rnd.uniform(-8, 8)))
    D = 2.0
    for b, d, sp, spin in bits:
        keys = [(0, (0, 0, -.005)), (.3, (0, 0, -.005))]
        for i in range(1, 12):
            t = i * .15
            p = d * sp * t * .8
            keys.append((.3 + t, (p.x + .05 * math.sin(t * 6), p.y, p.z + 0.5 * 9.8 * .04 * t * t)))
        clip(b, 'pop', 'location', keys[:13])
        clip(b, 'pop', 'scale', [(0, (.001,) * 3), (.3, (.001,) * 3), (.32, (1, 1, 1)), (D, (1, 1, 1))])
        clip(b, 'pop', 'rotation_euler', [(0, (0, 0, 0)), (D, (spin, spin * .5, 0))])
    clip(pp, 'pop', 'location', [(0, (0, 0, .02)), (.3, (0, 0, .02)), (.34, (0, .01, .025)), (.45, (0, 0, .02)), (D, (0, 0, .02))])
    rest(1.0)

# ================================================================ 11. pinata
def pinata(rt):
    stick('rope_beam', (-.6, 0, 2.2), (.6, 0, 2.2), .02, M_walnut(), rt, 8)
    pv = node('pivot', rt, (0, 0, 2.2))
    stick('rope', (0, 0, 0), (0, 0, -.5), .006, mat('PN_Rope', 0xd8b878, 0, .8), pv, 6)
    body = node('donkey', pv, (0, 0, -.75))
    cols = [0xf2c21a, 0xd81a3a, 0x1a6ad8, 0x2ac86a, 0xc83ad8, 0xf28a1a]
    sculpt('torso', [E((0, 0, 0), 1, (.13, .25, .14))], body, mat('PN_Paper', 0xf2c21a, 0, .85, ntex='carpet_gray_nrm.jpg', nstr=2), .008, uv=.1)
    for k in range(8): torus(f'fringe{k}', .135 - abs(k - 3.5) * .005, .012, (0, -.21 + k * .06, 0), mat(f'PN_Fringe{k % 6}', cols[k % 6], 0, .9, ntex='carpet_gray_nrm.jpg', nstr=2.5), body, 32, 6, (math.pi / 2, 0, 0))
    sculpt('neck_head', [E((0, -.3, .15), 1, (.06, .07, .14)), E((0, -.38, .26), 1, (.06, .11, .06))], body, mat('PN_Paper', 0xf2c21a, 0, .85), .006, uv=.1)
    for s in (-1, 1):
        sculpt(f'ear{s}', [E((s * .03, -.33, .35), 1, (.015, .02, .06))], body, mat('PN_Pink', 0xf28ab0, 0, .85), .004, uv=.05)
        sphere(f'eye{s}', .01, (s * .045, -.44, .28), M_blackgloss(), body, 8, 6)
    for k in range(4): stick(f'leg{k}', ((k % 2 - .5) * .14, (k // 2 - .5) * .3, -.1), ((k % 2 - .5) * .14, (k // 2 - .5) * .3, -.3), .03, mat('PN_Paper', 0xf2c21a, 0, .85), body, 8)
    for k in range(6): tube(f'tail{k}', [Vector((0, .25, .05)), Vector(((k - 2.5) * .02, .35, -.05)), Vector(((k - 2.5) * .03, .38, -.2))], .006, mat(f'PN_Fringe{k % 6}', cols[k % 6], 0, .9), body, 4)
    bat = node('bat', rt, (.5, -.4, 1.2), (0, -.8, 0))
    cyl('bat_m', .025, .8, (0, 0, -.1), mat('PN_Bat', 0xd8b878, 0, .6, ntex='wood_oak_nrm.jpg'), bat, 16, r2=.035)
    D = 2.0
    clip(pv, 'swing', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (.55, (0, .4, 0)), (.9, (0, -.3, 0)), (1.3, (0, .2, 0)), (1.7, (0, -.1, 0)), (D, (0, 0, 0))])
    clip(bat, 'swing', 'rotation_euler', [(0, (0, -.8, 0)), (.3, (0, -1.6, 0)), (.5, (0, .2, 0)), (.8, (0, .3, 0)), (D, (0, -.8, 0))])
    clip(bat, 'swing', 'location', [(0, (.5, -.4, 1.2)), (.5, (.25, -.4, 1.3)), (D, (.5, -.4, 1.2))])

# ================================================================ 12. party blower set
def party_blower(rt):
    rbox('table', (.6, .4, .02), (0, 0, .01), mat('PB_Cloth', 0xf2e8f2, 0, .7, ntex='fabric_gray_nrm.jpg'), rt, .005)
    for k, (x, c) in enumerate(((-.2, 0xd81a3a), (0, 0x1a6ad8), (.2, 0xf2c21a))):
        h = node(f'hat{k}', rt, (x, .1, .02), (0, 0, k))
        cyl(f'hat_cone{k}', .05, .14, (0, 0, 0), mat(f'PB_Hat{k}', c, 0, .3, coat=.6), h, 32, r2=.002)
        for j in range(6): sphere(f'dot{k}{j}', .006, (math.cos(j) * (.045 - j * .006), math.sin(j) * (.045 - j * .006), .01 + j * .02), mat('PB_Dot', 0xffffff, 0, .3), h, 8, 6, (1, 1, .4))
        sculpt(f'pompom{k}', [E((0, 0, .145), 1, (.015, .015, .015))], h, mat('PB_Pom', 0xffffff, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=2), .002, uv=.02)
        torus(f'elastic{k}', .045, .001, (0, 0, .002), mat('PB_Elastic', 0xf6f6f2, 0, .5), h, 24, 3)
    bl = node('blower', rt, (0, -.1, .035), (0, 0, 0))
    cyl('mouthpiece', .008, .04, (0, -.04, 0), mat('PB_Mouth', 0x2ac86a, 0, .3, coat=.6), bl, 12, rot=(-math.pi / 2, 0, 0))
    roll = node('roll', bl, (0, 0, 0))
    segs = []
    par = roll
    for k in range(8):
        s = node(f'bseg{k}', par, (0, 0, 0) if k == 0 else (0, .025, 0), (0, 0, 0))
        rbox(f'bseg_m{k}', (.03, .025, .002), (0, .0125, 0), mat('PB_Blower', 0xc83ad8 if k % 2 else 0xf2c21a, 0, .3, coat=.5, double=True), s, .001)
        segs.append(s); par = s
    D = 1.5
    for k, s in enumerate(segs):
        curl = 1.1
        clip(s, 'blow', 'rotation_euler', [(0, (curl, 0, 0)), (.3, (curl, 0, 0)), (.6, (0, 0, 0)), (1.0, (0, 0, 0)), (1.3, (curl, 0, 0)), (D, (curl, 0, 0))])
    rest(.8)

for _k in ('xmas_mantel', 'santa_sack', 'advent_wreath', 'candy_bucket', 'songpyeon', 'tteokguk', 'bokjori', 'valentine_box', 'balloon_bunch',
           'party_popper', 'pinata', 'party_blower'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('xmas_mantel', 'santa_sack', 'advent_wreath', 'candy_bucket', 'songpyeon', 'tteokguk', 'bokjori',
                                            'valentine_box', 'balloon_bunch', 'party_popper', 'pinata', 'party_blower')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
