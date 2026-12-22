"""Props HD batch 24 (slapstick comedy gags): banana peel (squish slide), rubber chicken (squeeze stretch), whoopee cushion (deflates),
cream pie (flies & splats), anvil (falls, bounces, dust), squeaky toy hammer (bonk squash), boxing-glove-in-a-box (springs out),
joke snake can (snakes pop), horseshoe magnet (wobbles, sparks), bucket on a door (tips & splashes), mouse trap (snaps),
rake gag (handle swings up).  run: python3 a_props_hd24.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E
from a_props_hd5 import puffs

def coil(name, r, h, turns, wr, m, parent, loc=(0, 0, 0)):
    pts = [Vector((loc[0] + math.cos(t) * r, loc[1] + math.sin(t) * r, loc[2] + h * t / (turns * 2 * math.pi))) for t in [i * .3 for i in range(int(turns * 2 * math.pi / .3) + 1)]]
    return tube(name, pts, wr, m, parent, 8)

# ================================================================ 1. banana peel
def banana_peel(rt):
    pm = mat('BP_Peel', 0xf6cc10, 0, .4, coat=.3)
    im = mat('BP_Inner', 0xf6f0c8, 0, .7)
    pl = node('peel', rt, (0, 0, 0))
    sculpt('stem', [E((0, 0, .045), 1, (.012, .012, .02)), E((0, 0, .065), 1, (.008, .008, .012))], pl, mat('BP_Stem', 0x5a4a1a, 0, .7), .003, uv=.05)
    sculpt('cap', [E((0, 0, .035), 1, (.025, .025, .02))], pl, pm, .003, uv=.05)
    for k in range(4):
        a = k * math.pi / 2 + .3
        f = node(f'flap{k}', pl, (math.cos(a) * .015, math.sin(a) * .015, .03), (0, 0, a))
        pts = [(.02 * i, 0, -.03 * (1 - math.cos(min(1, i / 5) * math.pi / 2))) for i in range(9)]
        el = [E((x, 0, z), 1, (.022, .024 - i * .0018, .006)) for i, (x, y, z) in enumerate(pts)]
        sculpt(f'flap_o{k}', el, f, pm, .003, uv=.05)
        sculpt(f'flap_i{k}', [E((x, 0, z + .0045), 1, (.02, .02 - i * .0018, .003)) for i, (x, y, z) in enumerate(pts)], f, im, .003, uv=.05)
        sculpt(f'tip{k}', [E((.165, 0, -.03), 1, (.008, .008, .005))], f, mat('BP_Tip', 0x3a2a14, 0, .7), .002, uv=.05)
    D = 1.2
    clip(pl, 'slip', 'location', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.5, (.35, 0, 0)), (.8, (.5, 0, 0)), (D, (.5, 0, 0))])
    clip(pl, 'slip', 'scale', [(0, (1, 1, 1)), (.3, (1.15, 1.15, .6)), (.5, (1, 1, 1)), (D, (1, 1, 1))])
    clip(pl, 'slip', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.8, (0, 0, 1.8)), (D, (0, 0, 1.8))])

# ================================================================ 2. rubber chicken
def rubber_chicken(rt):
    rm = mat('RC_Rubber', 0xf6d83a, 0, .35, coat=.4)
    ch = node('chicken', rt, (0, 0, .04), (0, 0, 0))
    body = node('body', ch, (0, 0, 0))
    sculpt('torso', [E((0, 0, 0), 1, (.09, .045, .035)), E((-.07, 0, .005), 1, (.05, .04, .03))], body, rm, .004, uv=.05)
    neck = node('neck', ch, (.08, 0, .01))
    sculpt('neck_m', [E((.018 * i, 0, .0012 * i), 1, (.02, .017 - i * .0003, .017 - i * .0003)) for i in range(11)] + [E((.22, 0, .015), 1, (.03, .025, .025))], neck, rm, .004, uv=.05)
    sculpt('comb', [E((.215 + i * .012, 0, .04 - abs(i - 1) * .006), 1, (.009, .004, .014)) for i in range(3)], neck, mat('RC_Red', 0xd81a1a, 0, .35, coat=.4), .002, uv=.03)
    sculpt('wattle', [E((.245, 0, -.008), 1, (.008, .004, .012))], neck, mat('RC_Red', 0xd81a1a, 0, .35, coat=.4), .002, uv=.03)
    sculpt('beak', [E((.257, 0, .012), 1, (.018, .007, .006))], neck, mat('RC_Beak', 0xf28a1a, 0, .35, coat=.4), .002, uv=.03)
    for s in (-1, 1):
        sphere(f'eye{s}', .006, (.235, s * .021, .024), M_blackgloss(), neck, 12, 8)
        sphere(f'eye_x{s}', .0068, (.234, s * .019, .025), mat('RC_EyeW', 0xffffff, 0, .3), neck, 12, 8).scale = (1, .5, 1)
    for s in (-1, 1):
        sculpt(f'leg{s}', [E((-.1 - i * .015, s * .02, -.01 - i * .001), 1, (.011, .009, .009)) for i in range(8)], body, mat('RC_Leg', 0xf28a1a, 0, .35, coat=.4), .003, uv=.03)
        for t in range(3): sculpt(f'toe{s}{t}', [E((-.21, s * .02 + (t - 1) * .012, -.018), 1, (.015, .004, .004), (0, 0, (t - 1) * .5))], body, mat('RC_Leg', 0xf28a1a, 0, .35), .002, uv=.03)
        sculpt(f'wing{s}', [E((0, s * .045, .005), 1, (.05, .008, .025), (0, -.2, 0))], body, rm, .003, uv=.05)
    D = 1.2
    clip(neck, 'squeeze', 'scale', [(0, (1, 1, 1)), (.3, (1.35, .8, .8)), (.5, (1, 1, 1)), (.7, (1.25, .85, .85)), (.9, (1, 1, 1)), (D, (1, 1, 1))])
    clip(body, 'squeeze', 'scale', [(0, (1, 1, 1)), (.3, (.85, 1.15, .75)), (.5, (1, 1, 1)), (.7, (.9, 1.1, .8)), (.9, (1, 1, 1)), (D, (1, 1, 1))])
    clip(neck, 'squeeze', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, -.3, 0)), (.5, (0, .1, 0)), (.7, (0, -.25, 0)), (D, (0, 0, 0))])

# ================================================================ 3. whoopee cushion
def whoopee_cushion(rt):
    cm = mat('WC_Rubber', 0xd8285a, 0, .3, coat=.6)
    wc = node('cushion', rt, (0, 0, 0))
    bag = node('bag', wc, (0, 0, 0))
    sculpt('bag_m', [E((0, 0, .03), 1, (.13, .13, .03))], bag, cm, .004, uv=.08)
    sculpt('neck', [E((.14, 0, .012), 1, (.035, .02, .01)), E((.18, 0, .01), 1, (.015, .015, .008))], wc, cm, .003, uv=.05)
    text_mesh('logo', 'PFFT!', .035, (0, 0, .062), mat('WC_White', 0xffffff, 0, .4), bag, .0006, (0, 0, 0))
    air = node('air', wc, (.2, 0, .012))
    for k in range(6):
        sculpt(f'puff{k}', [E((.02 + k * .03, (k % 2 - .5) * .02, 0), 1, (.012 + k * .004,) * 3)], air, mat('WC_Air', 0xf0f4ff, 0, .9, alpha=.35), .003, uv=.05)
    D = 1.4
    clip(bag, 'deflate', 'scale', [(0, (1, 1, 1)), (.2, (1, 1, 1)), (.8, (1.1, 1.1, .25)), (D, (1.1, 1.1, .25))])
    clip(air, 'deflate', 'scale', [(0, (.01, .01, .01)), (.2, (.01, .01, .01)), (.4, (.6, .6, .6)), (.9, (1.3, 1.3, 1.3)), (1.2, (.01, .01, .01)), (D, (.01, .01, .01))])
    rest(.5)

# ================================================================ 4. cream pie
def cream_pie(rt):
    pie = node('pie', rt, (0, 0, 0))
    lathe('tin', [(0, 0), (.1, 0), (.12, .03), (.125, .032), (0, .032)], (0, 0, 0), M_satin(), pie, 48)
    lathe('crust', [(0, .005), (.11, .005), (.122, .034), (.115, .04), (0, .03)], (0, 0, 0), mat('CP_Crust', 0xd8a060, 0, .6, ntex='sand_nrm.jpg', nstr=.5), pie, 48)
    cm = mat('CP_Cream', 0xfffcf4, 0, .5, coat=.2)
    el = [E((0, 0, .045), 1, (.11, .11, .025))]
    for k in range(10):
        a = k * .628; el.append(E((math.cos(a) * .085, math.sin(a) * .085, .068), 1, (.018, .018, .022)))
    el.append(E((0, 0, .075), 1, (.03, .03, .03)))
    sculpt('cream', el, pie, cm, .004, uv=.05)
    sphere('cherry', .014, (0, 0, .108), mat('CP_Cherry', 0xc80a1a, 0, .15, coat=1), pie, 16, 10)
    tube('cherry_stem', [Vector((0, 0, .12)), Vector((.005, .004, .135)), Vector((.012, .006, .145))], .0015, mat('CP_Stem', 0x3a5a1a, 0, .6), pie, 4)
    sp = node('splat', rt, (0, 1.2, 1.2), (math.pi / 2, 0, 0))
    el = [E((0, 0, 0), 1, (.2, .18, .01))] + [E((math.cos(k * .9) * .2, math.sin(k * .9) * .18, 0), 1, (.05, .04, .008)) for k in range(7)]
    sculpt('splat_m', el, sp, cm, .006, uv=.05)
    rbox('wall', (1.2, .05, 1.6), (0, 1.25, .8), mat('CP_Wall', 0x9ac8e8, 0, .8, ntex='concrete_nrm.jpg', nstr=.3), rt, .01)
    D = 1.6
    clip(pie, 'throw', 'location', [(0, (0, 0, 0)), (.2, (0, .15, .5)), (.5, (0, .8, 1.15)), (.6, (0, 1.17, 1.2)), (D, (0, 1.17, 1.2))])
    clip(pie, 'throw', 'rotation_euler', [(0, (0, 0, 0)), (.2, (.4, 0, 0)), (.6, (-math.pi / 2, 0, 0)), (D, (-math.pi / 2, 0, 0))])
    clip(sp, 'throw', 'scale', [(0, (.01, .01, .01)), (.58, (.01, .01, .01)), (.7, (1.1, 1.1, 1)), (.8, (1, 1, 1)), (D, (1, 1, 1))])
    clip(pie, 'throw', 'scale', [(0, (1, 1, 1)), (.58, (1, 1, 1)), (.68, (1.15, 1.15, .4)), (D, (1.15, 1.15, .4))])
    rest(0)

# ================================================================ 5. anvil
def anvil(rt):
    im = mat('AV_Iron', 0x2a2c30, .8, .45, ntex='rough_metal.jpg', nstr=.6)
    av = node('anvil', rt, (0, 0, 0))
    secs = []
    prof = [(-.3, .0), (-.22, .04), (-.15, .06), (.15, .06), (.2, .06), (.26, .045), (.33, .02), (.38, .0)]
    top = extrude_shape('top', [(-.2, .28), (.2, .28), (.26, .26), (.42, .2), (.2, .2), (-.2, .2), (-.24, .24)], .16, im, av); bevel(top, .008, 2)
    waist = extrude_shape('waist', [(-.12, .1), (.12, .1), (.16, .2), (-.16, .2)], .1, im, av); bevel(waist, .006, 2)
    base = extrude_shape('base', [(-.22, 0), (.22, 0), (.19, .04), (.12, .1), (-.12, .1), (-.19, .04)], .18, im, av); bevel(base, .006, 2)
    rbox('hardy', (.025, .025, .004), (-.12, 0, .2805), M_blackmatte(), av, .002, 1)
    text_mesh('ton', '100 KG', .05, (0, -.0805, .14), mat('AV_White', 0xe8e8e8, 0, .5), av, .0008)
    sh = node('shadow', rt, (0, 0, .001))
    cyl('shadow_m', .3, .002, (0, 0, 0), mat('AV_Shadow', 0x000000, 0, 1, alpha=.45), sh, 32).scale = (1.4, .8, 1)
    dust = node('dust', rt, (0, 0, .02))
    for k in range(10):
        a = k * .628
        sphere(f'dust{k}', .06, (math.cos(a) * .35, math.sin(a) * .2, .02), mat('AV_Dust', 0xd8cbb0, 0, 1, alpha=.22), dust, 12, 8, (1, 1, .6))
    D = 1.6
    clip(av, 'drop', 'location', [(0, (0, 0, 2.5)), (.5, (0, 0, 0)), (.6, (0, 0, .08)), (.7, (0, 0, 0)), (D, (0, 0, 0))])
    clip(av, 'drop', 'scale', [(0, (1, 1, 1)), (.5, (1, 1, 1)), (.53, (1.08, 1.08, .85)), (.6, (1, 1, 1)), (D, (1, 1, 1))])
    clip(sh, 'drop', 'scale', [(0, (.3, .3, 1)), (.5, (1, 1, 1)), (D, (1, 1, 1))])
    clip(dust, 'drop', 'scale', [(0, (.01, .01, .01)), (.5, (.01, .01, .01)), (.6, (1, 1, 1)), (1.2, (1.6, 1.6, 1.3)), (1.5, (.01, .01, .01)), (D, (.01, .01, .01))])
    rest(1.0)

# ================================================================ 6. squeaky toy hammer
def toy_hammer(rt):
    hm = node('hammer', rt, (0, 0, .05), (0, 0, 0))
    head = node('head', hm, (0, 0, .35))
    cyl('head_m', .07, .2, (0, -.1, 0), mat('TH_Red', 0xe8202a, 0, .3, coat=.6), head, 40, rot=(-math.pi / 2, 0, 0))
    for s in (-1, 1):
        lathe(f'bellows{s}', [(.07, 0), (.074, .01), (.066, .02), (.074, .03), (.066, .04), (.0, .04)], (0, s * .1, 0), mat('TH_Yellow', 0xf6d21a, 0, .3, coat=.5), head, 40).rotation_euler = (-s * math.pi / 2, 0, 0)
    lathe('handle', [(0, 0), (.022, 0), (.02, .3), (0, .3)], (0, 0, 0), mat('TH_Yellow', 0xf6d21a, 0, .3, coat=.5), hm, 24)
    for k in range(3): torus(f'ring{k}', .022, .004, (0, 0, .04 + k * .03), mat('TH_Blue', 0x1a6ad8, 0, .3, coat=.5), hm, 24, 8)
    D = 1.0
    clip(hm, 'bonk', 'rotation_euler', [(0, (-1.3, 0, 0)), (.3, (-1.3, 0, 0)), (.45, (.4, 0, 0)), (.6, (.25, 0, 0)), (D, (-1.3, 0, 0))])
    clip(head, 'bonk', 'scale', [(0, (1, 1, 1)), (.45, (1, 1, 1)), (.5, (1.3, .7, 1.3)), (.6, (1, 1, 1)), (D, (1, 1, 1))])
    rest(.6)

# ================================================================ 7. boxing glove in a box
def glove_box(rt):
    bx = mat('GB_Box', 0x2a6ad8, 0, .4, coat=.4)
    for (sx, sy, x, y) in ((.3, .02, 0, -.14), (.3, .02, 0, .14), (.02, .3, -.14, 0), (.02, .3, .14, 0)):
        rbox(f'wall{x}{y}', (sx, sy, .3), (x, y, .15), bx, rt, .006)
    rbox('floor', (.3, .3, .02), (0, 0, .01), bx, rt, .006)
    for k in range(6): sphere(f'star{k}', .015, (-.15, -.12 + k * .05, .05 + (k % 3) * .09), mat('GB_Star', 0xf6d21a, 0, .3), rt, 10, 6)
    lid = node('lid', rt, (0, .15, .3))
    rbox('lid_m', (.3, .3, .02), (0, -.15, .01), bx, lid, .006)
    rbox('ribbon', (.05, .31, .022), (0, -.15, .011), mat('GB_Ribbon', 0xd81a3a, 0, .4), lid, .004)
    gl = node('glove', rt, (0, 0, .05))
    coil('spring', .03, .3, 8, .005, M_chrome(), gl)
    gh = node('glove_head', gl, (0, 0, .32))
    sculpt('glove_m', [E((0, 0, .07), 1, (.08, .075, .085)), E((.07, 0, .05), 1, (.035, .035, .045), (0, -.3, 0)), E((0, 0, -.01), 1, (.06, .06, .05))], gh, mat('GB_Glove', 0xd81a1a, 0, .25, coat=.7), .005, uv=.05)
    cyl('cuff', .055, .05, (0, 0, -.06), mat('GB_Cuff', 0xffffff, 0, .4), gh, 32)
    D = 1.6
    clip(lid, 'pop', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.45, (1.9, 0, 0)), (D, (1.9, 0, 0))])
    clip(gl, 'pop', 'scale', [(0, (1, 1, .15)), (.32, (1, 1, .15)), (.5, (1, 1, 1.25)), (.65, (1, 1, .9)), (.8, (1, 1, 1.05)), (1.0, (1, 1, 1)), (D, (1, 1, 1))])
    clip(gl, 'pop', 'rotation_euler', [(0, (0, 0, 0)), (.5, (.25, 0, 0)), (.7, (-.15, 0, 0)), (.9, (.08, 0, 0)), (1.1, (0, 0, 0)), (D, (0, 0, 0))])
    rest(1.2)

# ================================================================ 8. joke snake can
def snake_can(rt):
    lathe('can', [(0, 0), (.06, 0), (.062, .005), (.062, .145), (.06, .15), (.0, .15)], (0, 0, 0), mat('SC_Can', 0xf2c21a, .5, .3, coat=.4), rt, 40)
    cyl('label', .0625, .09, (0, 0, .03), mat('SC_Label', 0xc81a1a, 0, .4), rt, 40)
    text_mesh('lbl_txt', 'NUTS', .035, (0, -.064, .065), mat('SC_White', 0xffffff, 0, .4), rt, .0006)
    lid = node('lid', rt, (.06, 0, .15))
    cyl('lid_m', .062, .008, (-.06, 0, 0), M_satin(), lid, 40)
    cols = [0x2ac86a, 0x1a6ad8, 0xd81a5a]
    sn = []
    for k in range(3):
        s = node(f'snake{k}', rt, (math.cos(k * 2.1) * .02, math.sin(k * 2.1) * .02, .03))
        m = mat(f'SC_Snake{k}', cols[k], 0, .5, ntex='fabric_gray_nrm.jpg')
        coil(f'snake_coil{k}', .015, .5, 10, .013, m, s)
        sphere(f'snake_head{k}', .02, (0, 0, .52), m, s, 16, 10, (1, 1.3, .9))
        for e in (-1, 1): sphere(f'snake_eye{k}{e}', .006, (e * .012, -.018, .53), mat('SC_Eye', 0xffffff, 0, .3), s, 8, 6)
        sn.append(s)
    D = 1.4
    clip(lid, 'pop', 'rotation_euler', [(0, (0, 0, 0)), (.2, (0, 0, 0)), (.35, (0, -2.2, 0)), (D, (0, -2.2, 0))])
    for k, s in enumerate(sn):
        clip(s, 'pop', 'scale', [(0, (1, 1, .22)), (.2, (1, 1, .22)), (.4 + k * .03, (1, 1, 1.4 + .2 * k)), (.6, (1, 1, .9)), (.8, (1, 1, 1.1)), (1.0, (1, 1, 1)), (D, (1, 1, 1))])
        clip(s, 'pop', 'rotation_euler', [(0, (0, 0, 0)), (.2, (0, 0, 0)), (.5, ((k - 1) * .5, (k - 1) * .3 + .2, 0)), (.8, ((k - 1) * .35, (k - 1) * .2, 0)), (D, ((k - 1) * .4, (k - 1) * .25, 0))])
    rest(1.2)

# ================================================================ 9. horseshoe magnet
def magnet(rt):
    mg = node('magnet', rt, (0, 0, .25), (0, 0, 0))
    torus('arc', .09, .03, (0, 0, .05), mat('MG_Red', 0xd81a1a, 0, .3, coat=.6), mg, 48, 16, (math.pi / 2, 0, 0), arc=math.pi, a0=0)
    for s in (-1, 1):
        cyl(f'leg{s}', .03, .08, (s * .09, 0, -.03), mat('MG_Red', 0xd81a1a, 0, .3, coat=.6), mg, 24)
        cyl(f'tip{s}', .0305, .05, (s * .09, 0, -.08), mat('MG_Silver', 0xe0e0e4, 1, .2), mg, 24)
    text_mesh('N', 'N', .03, (-.09, -.031, -.06), mat('MG_Txt', 0x1a1a1a, 0, .4), mg, .0005)
    text_mesh('S', 'S', .03, (.09, -.031, -.06), mat('MG_Txt', 0x1a1a1a, 0, .4), mg, .0005)
    lines = node('field', mg, (0, 0, -.1))
    for k in range(5):
        a = (k - 2) * .35
        tube(f'zap{k}', [Vector((math.sin(a) * .02 * i + (.01 if i % 2 else -.01), 0, -.025 * i)) for i in range(5)], .003, M_glow('MG_Zap', 0x6ac8ff, 6), lines, 4)
    rnd = random.Random(6)
    nails = []
    for k in range(5):
        n = node(f'nail{k}', rt, (rnd.uniform(-.2, .2), rnd.uniform(-.1, .1), .005), (0, math.pi / 2, rnd.uniform(0, 3)))
        cyl(f'nail_m{k}', .003, .07, (0, 0, -.035), M_satin(), n, 8, r2=.0005)
        cyl(f'nail_h{k}', .007, .002, (0, 0, .035), M_satin(), n, 12)
        nails.append(n)
    D = 2.0
    clip(mg, 'pull', 'rotation_euler', [(i * .25, (0, .08 * math.sin(i * 1.6), 0)) for i in range(9)])
    clip(lines, 'pull', 'scale', [(i * .1, ((1, 1, 1) if i % 2 else (1.2, 1, .7))) for i in range(21)], linear=True)
    for k, n in enumerate(nails):
        x0, y0 = n.location.x, n.location.y
        clip(n, 'pull', 'location', [(0, (x0, y0, .005)), (.6 + k * .15, (x0, y0, .005)), (.9 + k * .15, (rnd.choice((-.09, .09)), 0, .12)), (D, (0, 0, .12))])
    rest(1.8)

# ================================================================ 10. bucket on a door
def bucket_door(rt):
    wm = mat('BD_Door', 0xf2ece0, 0, .5)
    rbox('frame_l', (.08, .12, 2.1), (-.5, 0, 1.05), wm, rt, .01)
    rbox('frame_r', (.08, .12, 2.1), (.5, 0, 1.05), wm, rt, .01)
    rbox('frame_t', (1.08, .12, .08), (0, 0, 2.14), wm, rt, .01)
    dr = node('door', rt, (-.46, 0, 0), (0, 0, .5))
    dm = rbox('door_m', (.9, .045, 2.06), (.45, 0, 1.03), mat('BD_Panel', 0xffffff, 0, .45, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.4), dr, .006); uv_box(dm, 1.0)
    for k, z in enumerate((.55, 1.5)): rbox(f'door_inset{k}', (.66, .05, .7), (.45, 0, z), mat('BD_Inset', 0x6a4028, 0, .5), dr, .02, 3)
    sphere('knob', .025, (.82, -.055, 1.0), M_brass(), dr, 16, 10)
    bk = node('bucket', rt, (.05, -.12, 2.1))
    lathe('bucket_m', [(0, 0), (.1, 0), (.12, .2), (.115, .2), (.095, .005), (0, .005)], (0, 0, 0), mat('BD_Bucket', 0x9aa0a8, .8, .35, rtex='brushed_rgh.jpg'), bk, 32)
    torus('handle', .12, .004, (0, 0, .2), M_satin(), bk, 32, 6, (math.pi / 2, 0, 0), arc=math.pi, a0=0)
    cyl('water_in', .112, .005, (0, 0, .17), mat('BD_Water', 0x6ab8f0, 0, .05, transm=.6, coat=1), bk, 32)
    wt = node('water', rt, (.05, -.12, 1.9))
    for k in range(14):
        rnd = random.Random(k)
        sphere(f'drop{k}', rnd.uniform(.03, .07), (rnd.uniform(-.15, .15), rnd.uniform(-.25, .05), -k * .12), mat('BD_Splash', 0x8ad0ff, 0, .05, transm=.7, alpha=.7, coat=1), wt, 12, 8, (1, 1, 1.6))
    D = 1.6
    clip(dr, 'prank', 'rotation_euler', [(0, (0, 0, .5)), (.3, (0, 0, .5)), (.5, (0, 0, 1.0)), (D, (0, 0, 1.0))])
    clip(bk, 'prank', 'rotation_euler', [(0, (0, 0, 0)), (.35, (0, 0, 0)), (.6, (-2.6, 0, 0)), (.8, (-3.0, 0, 0)), (D, (-3.0, 0, 0))])
    clip(bk, 'prank', 'location', [(0, (.05, -.12, 2.1)), (.35, (.05, -.12, 2.1)), (.8, (.05, -.35, 1.5)), (1.0, (.05, -.4, .1)), (D, (.05, -.4, .1))])
    clip(wt, 'prank', 'scale', [(0, (.01, .01, .01)), (.45, (.01, .01, .01)), (.6, (1, 1, .4)), (.9, (1.1, 1.1, 1.1)), (1.2, (1.3, 1.3, .2)), (1.4, (.01, .01, .01)), (D, (.01, .01, .01))])
    rest(0)

# ================================================================ 11. mouse trap
def mouse_trap(rt):
    rbox('base', (.1, .2, .012), (0, 0, .006), mat('MT_Wood', 0xd8b880, 0, .6, tex='wood_pine_col.jpg'), rt, .002)
    text_mesh('brand', 'KURO SNAP', .012, (0, .06, .0125), mat('MT_Ink', 0xc81a1a, 0, .5), rt, .0002, (0, 0, math.pi / 2))
    for s in (-1, 1): coil(f'spring{s}', .008, .025, 4, .0012, M_chrome(), rt, (s * .02, -.02, .02)).rotation_euler = (0, math.pi / 2, 0)
    bar = node('bar', rt, (0, -.02, .015))
    tube('bar_m', [Vector((-.04, 0, 0)), Vector((-.04, .07, 0)), Vector((.04, .07, 0)), Vector((.04, 0, 0))], .0015, M_chrome(), bar, 6)
    tube('catch', [Vector((0, -.07, .013)), Vector((0, .04, .013))], .001, M_chrome(), rt, 4)
    rbox('trigger', (.03, .02, .003), (0, .04, .014), M_brass(), rt, .001, 1)
    ch = sculpt('cheese', [E((0, .055, .026), 1, (.022, .016, .014))], rt, mat('MT_Cheese', 0xf6c83a, 0, .5), .002, uv=.03)
    for k in range(3): sphere(f'hole{k}', .004, (-.01 + k * .01, .04, .03 + (k % 2) * .005), mat('MT_Hole', 0xc89a1a, 0, .6), rt, 8, 6)
    D = 1.0
    clip(bar, 'snap', 'rotation_euler', [(0, (math.pi * .95, 0, 0)), (.4, (math.pi * .95, 0, 0)), (.45, (0, 0, 0)), (.5, (.15, 0, 0)), (.55, (0, 0, 0)), (D, (0, 0, 0))])
    rest(.3)

# ================================================================ 12. rake gag
def rake_gag(rt):
    rk = node('rake', rt, (0, 0, .015), (0, 0, 0))
    hd = node('rake_head', rk, (0, 0, 0))
    rbox('rake_bar', (.4, .03, .02), (0, 0, .03), mat('RK_Green', 0x2a8a3a, .4, .35), hd, .004)
    for k in range(13): rbox(f'tine{k}', (.006, .006, .06), (-.18 + k * .03, 0, -.0), mat('RK_Green', 0x2a8a3a, .4, .35), hd, .002, 1, (.0, 0, 0))
    hn = node('handle_pivot', rk, (0, 0, .03))
    stick('handle', (0, 0, 0), (0, -1.5, 0), .015, M_walnut(), hn, 12)
    cyl('grip', .017, .12, (0, -1.5, 0), M_rubber(), hn, 16, rot=(math.pi / 2, 0, 0))
    lv = node('leaves', rt, (0, 0, 0))
    rnd = random.Random(9)
    cols = [0xd86a1a, 0xc83a1a, 0xe8a81a, 0x8a5a1a]
    for k in range(16):
        x, y = rnd.uniform(-.5, .5), rnd.uniform(-.2, .5)
        sculpt(f'leaf{k}', [E((x, y, .004), 1, (.03, .02, .003), (0, 0, rnd.uniform(0, 3)))], lv, mat(f'RK_Leaf{k % 4}', cols[k % 4], 0, .7), .003, uv=.03)
    D = 1.4
    clip(hn, 'whack', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.5, (1.5, 0, 0)), (.6, (1.35, 0, 0)), (.75, (1.45, 0, 0)), (1.2, (0, 0, 0)), (D, (0, 0, 0))])
    clip(hd, 'whack', 'rotation_euler', [(0, (0, 0, 0)), (.3, (.0, 0, 0)), (.35, (-.4, 0, 0)), (.5, (0, 0, 0)), (D, (0, 0, 0))])
    rest(.55)

for _k in ('banana_peel', 'rubber_chicken', 'whoopee_cushion', 'cream_pie', 'anvil', 'toy_hammer', 'glove_box', 'snake_can', 'magnet', 'bucket_door',
           'mouse_trap', 'rake_gag'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('banana_peel', 'rubber_chicken', 'whoopee_cushion', 'cream_pie', 'anvil', 'toy_hammer', 'glove_box', 'snake_can',
                                            'magnet', 'bucket_door', 'mouse_trap', 'rake_gag')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
