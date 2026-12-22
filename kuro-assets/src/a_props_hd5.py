"""Props HD batch 5 (everyday life & occasions): rose bouquet, graduation set (tassel sway), massage chair (recline),
portable gas burner (flame), delivery backpack (open), thermos + tumbler (pour lid), soda six-pack (open: tab pops, fizz),
breakfast plate, card payment terminal (tap: card taps, screen turns green), steam iron (steam), photo frames, pet corner (bed, bowls, toy).
run: python3 a_props_hd5.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Euler, Matrix
from a_props_hd1 import (node, stick, rbox, knurl, taper_box, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass,
                         M_blackgloss, M_blackmatte, M_rubber, M_glass, M_crystal, M_leather, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E, spin_keys
from a_props_hd3 import _tex, _uvfit, FONT, FONTR
from PIL import ImageFont

def M_steam(): return mat('H5_Steam', 0xffffff, 0, .9, alpha=.3, emit=0xffffff, emit_s=.3)

def puffs(parent, loc, n, D, rise, r, name, t0=0.0, spread=.02):
    out = []
    for k in range(n):
        p = node(f'{name}{k}', parent, loc); p.scale = (.01,) * 3
        sphere(f'{name}_ball{k}', r, (0, 0, 0), M_steam(), p, 12, 8)
        a = t0 + k * (D / n) * .8; rnd = random.Random(k)
        end = (loc[0] + rnd.uniform(-spread, spread), loc[1] + rnd.uniform(-spread, spread), loc[2] + rise)
        clip(p, name.rstrip('0123456789_'), 'location', [(0, loc), (a, loc), (a + D * .5, end), (D, end)])
        clip(p, name.rstrip('0123456789_'), 'scale', [(0, (.01,) * 3), (a, (.01,) * 3), (a + .1, (1,) * 3), (a + D * .45, (1.8,) * 3), (a + D * .5, (.01,) * 3), (D, (.01,) * 3)])
        out.append(p)
    return out

# ================================================================ 1. rose bouquet
def _rose(name, parent, loc, col, open_=1.0):
    r = node(name, parent, loc)
    pm = mat(f'RB_Petal{col}', col, 0, .45, coat=.15, double=True, ntex='fabric_red_nrm.jpg', nstr=.3)
    sphere(name + '_bud', .011, (0, 0, .012), pm, r, 16, 10, (1, 1, 1.3))
    for L in range(3):
        n = 5 + L
        for i in range(n):
            a = 2 * math.pi * i / n + L * .6
            p = sphere(f'{name}_p{L}{i}', 1, (0, 0, 0), pm, r, 16, 10, (.013 + L * .004, .004, .018 + L * .002))
            p.location = (math.cos(a) * (.007 + L * .005), math.sin(a) * (.007 + L * .005), .012)
            p.rotation_euler = Euler((0, 0, a + math.pi / 2)); p.rotation_euler.rotate_axis('X', -(.25 + L * .35) * open_)
    for i in range(5):
        a = 2 * math.pi * i / 5
        s = sphere(f'{name}_sepal{i}', 1, (math.cos(a) * .006, math.sin(a) * .006, -.002), mat('RB_Sepal', 0x3a6a2a, 0, .6), r, 8, 6, (.004, .002, .012))
        s.rotation_euler = Euler((0, 0, a + math.pi / 2)); s.rotation_euler.rotate_axis('X', -1.2)
    return r

def rose_bouquet(rt):
    stem = mat('RB_Stem', 0x3c6a2c, 0, .5)
    leaf = mat('RB_Leaf', 0x2e5a24, 0, .45, coat=.3, double=True)
    rnd = random.Random(9)
    heads = []
    for k in range(13):
        a = rnd.uniform(0, 2 * math.pi); r = (k / 12) ** .6 * .065
        top = Vector((math.cos(a) * r, math.sin(a) * r, .4 - r * .6 + rnd.uniform(-.01, .01)))
        tube(f'stem{k}', [Vector((math.cos(a) * .008, math.sin(a) * .008, 0)), Vector((math.cos(a) * .012, math.sin(a) * .012, .15)), top - Vector((0, 0, .02)), top], .0025, stem, rt, 6)
        h = _rose(f'rose{k}', rt, tuple(top), [0xb3122a, 0xc8163a, 0x9a0e22][k % 3], .8 + .3 * rnd.random())
        h.rotation_euler = Vector((0, 0, 1)).rotation_difference((top - Vector((0, 0, .15))).normalized()).to_euler()
        heads.append(h)
        if k % 3 == 0:
            lp = top - Vector((0, 0, .08)); d = Vector((math.cos(a), math.sin(a), .3)).normalized()
            l = sphere(f'leaf{k}', 1, tuple(lp + d * .02), leaf, rt, 12, 8, (.012, .004, .025)); l.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler()
    # baby's breath sprigs
    for k in range(40):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(.05, .09)
        sphere(f'gyps{k}', .0035, (math.cos(a) * r, math.sin(a) * r, .33 + rnd.uniform(-.03, .04)), mat('RB_Gyps', 0xffffff, 0, .7), rt, 8, 6)
    # kraft-paper wrap: cone of folded panels + satin ribbon bow
    paper = mat('RB_Kraft', 0xd9b88a, 0, .8, ntex='paper_old_col.jpg', nstr=.15, double=True)
    for k in range(7):
        a = 2 * math.pi * k / 7
        verts = [(math.cos(a - .5) * .02, math.sin(a - .5) * .02, .04), (math.cos(a + .5) * .02, math.sin(a + .5) * .02, .04),
                 (math.cos(a + .55) * .13, math.sin(a + .55) * .13, .33), (math.cos(a) * .15, math.sin(a) * .15, .36), (math.cos(a - .55) * .13, math.sin(a - .55) * .13, .33)]
        o = mesh_obj(f'wrap{k}', verts, [(0, 1, 2, 3, 4)], paper, rt, smooth=True); solidify(o, .0012)
    lathe('wrap_base', [(0, 0), (.025, 0), (.03, .05), (0, .05)], (0, 0, -.0), paper, rt, 24)
    rib = mat('RB_Ribbon', 0xf2e8d8, 0, .25, coat=.4, double=True)
    torus('ribbon_band', .028, .006, (0, 0, .1), rib, rt, 32, 8).scale = (1, 1, 1.6)
    for s in (-1, 1):
        tube(f'bow_loop{s}', bezier_pts([(0, -.03, .1), (s * .05, -.06, .13), (s * .06, -.04, .08), (0, -.03, .1)], 16), .006, rib, rt, 8).scale = (1, 1, 1)
        tube(f'bow_tail{s}', [Vector((0, -.032, .098)), Vector((s * .02, -.045, .05)), Vector((s * .03, -.05, .01))], .005, rib, rt, 6)
    rest(0)
rose_bouquet.keep_origin = False

# ================================================================ 2. graduation set
def graduation_set(rt):
    blk = mat('GR_Cloth', 0x111114, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=1.0)
    gold = mat('GR_Tassel', 0xe0b448, .6, .45)
    cap = node('cap', rt, (0, 0, 0), (0, 0, .3))
    lathe('skull', [(0, 0), (.085, 0), (.09, .05), (.085, .065), (0, .066)], (0, 0, .0), blk, cap, 48).scale = (1, 1.12, 1)
    rbox('board', (.25, .25, .006), (0, 0, .07), blk, cap, .002, rot=(0, 0, math.pi / 4))
    cyl('button', .01, .006, (0, 0, .073), blk, cap, 16)
    ts = node('tassel', cap, (0, 0, .076))
    tube('cord', [Vector((0, 0, 0)), Vector((.05, -.05, .002)), Vector((.12, -.12, .0)), Vector((.13, -.13, -.02))], .002, gold, ts, 6)
    for k in range(24):
        a = 2 * math.pi * k / 24
        stick(f'fringe{k}', (.13 + math.cos(a) * .003, -.13 + math.sin(a) * .003, -.03), (.13 + math.cos(a) * .006, -.13 + math.sin(a) * .006, -.1), .0012, gold, ts, 4)
    cyl('tassel_head', .007, .015, (.13, -.13, -.035), gold, ts, 16)
    text_mesh('year_charm', '2027', .012, (.13, -.138, -.045), M_gold(), ts, .001)
    # diploma scroll with ribbon + tube
    dp = node('diploma', rt, (.06, .2, .02), (0, math.pi / 2, .2))
    lathe('scroll', [(0, 0), (.019, 0), (.02, .005), (.02, .28), (.019, .285), (0, .285)], (0, 0, -.14), mat('GR_Paper', 0xf4eedc, 0, .8, ntex='paper_old_col.jpg', nstr=.2), dp, 32)
    torus('scroll_ribbon', .0205, .0035, (0, 0, 0), mat('GR_Red', 0xa8121e, 0, .35, coat=.3), dp, 32, 8)
    cyl('seal', .012, .003, (0, -.022, 0), mat('GR_Wax', 0xa8121e, 0, .3, coat=.5), dp, 20, rot=(math.pi / 2, 0, 0))
    lathe('diploma_tube', [(0, 0), (.03, 0), (.03, .33), (.032, .335), (.032, .36), (0, .36)], (0, 0, 0), mat('GR_Tube', 0x14234a, .3, .35, coat=.5), rt, 40).location = (-.2, .05, .03)
    bpy.data.objects['diploma_tube'].rotation_euler = (0, math.pi / 2, -.3)
    D = 2.4
    clip(ts, 'sway', 'rotation_euler', [(0, (0, 0, 0)), (.6, (.12, -.08, 0)), (1.2, (0, 0, 0)), (1.8, (-.1, .08, 0)), (D, (0, 0, 0))])

# ================================================================ 3. massage chair
def massage_chair(rt):
    shell = mat('MS_Shell', 0xe9e4dc, .1, .25, coat=.6)
    lea = mat('MS_Leather', 0x3a2a22, 0, .5, ntex='leather_black_nrm.jpg', nstr=.8)
    acc = mat('MS_Accent', 0xc9a24a, 1, .3)
    # base + seat
    rbox('base', (.72, 1.0, .18), (0, 0, .09), shell, rt, .06, 4)
    rbox('seat', (.5, .55, .12), (0, -.05, .32), lea, rt, .05, 4)
    for sx in (-1, 1):
        sculpt(f'arm{sx}', [E((sx * .3, -.05, .42), 1, (.1, .38, .18))], rt, shell, .01, uv=.3)
        rbox(f'arm_pad{sx}', (.12, .5, .06), (sx * .3, -.05, .6), lea, rt, .025, 3)
        for i in range(4): rbox(f'arm_light{sx}{i}', (.005, .06, .01), (sx * .405, -.2 + i * .1, .48), M_glow('MS_LED', 0x40c8ff, 1.5), rt, .002)
    rbox('remote', (.05, .14, .025), (.3, -.3, .64), M_blackgloss(), rt, .01)
    cyl('remote_screen', .018, .002, (.3, -.29, .653), M_glow('MS_RemoteScr', 0x40c8ff, 1.0), rt, 24)
    # backrest (reclines) with headrest pillow
    bk = node('backrest', rt, (0, .22, .36), (-.2, 0, 0))
    sculpt('back_shell', [E((0, .05, .45), 1, (.34, .12, .48)), E((0, .0, .95), 1, (.28, .14, .14))], bk, shell, .01, uv=.3)
    rbox('back_cushion', (.44, .1, .66), (0, -.04, .4), lea, bk, .05, 4)
    for i in range(5): box(f'back_seam{i}', (.4, .004, .006), (0, -.091, .12 + i * .12), mat('MS_Seam', 0x1a120e, 0, .8), bk)
    sculpt('pillow', [E((0, -.06, .86), 1, (.2, .08, .09))], bk, lea, .01, uv=.3)
    sculpt('shoulder_air', [E((sx * .22, -.04, .72), 1, (.08, .08, .12)) for sx in (-1, 1)], bk, shell, .01, uv=.3)
    # leg rest (swings up)
    lg = node('legrest', rt, (0, -.33, .3), (.2, 0, 0))
    rbox('leg_unit', (.44, .14, .5), (0, -.05, -.22), shell, lg, .05, 4)
    for sx in (-1, 1): rbox(f'calf_pad{sx}', (.16, .04, .4), (sx * .1, -.12, -.2), lea, lg, .02, 3)
    rbox('foot_tray', (.42, .18, .05), (0, .02, -.47), lea, lg, .02, 3)
    D = 3.0
    clip(bk, 'recline', 'rotation_euler', [(0, (-.2, 0, 0)), (.3, (-.2, 0, 0)), (1.8, (-.85, 0, 0)), (D, (-.85, 0, 0))])
    clip(lg, 'recline', 'rotation_euler', [(0, (.2, 0, 0)), (.3, (.2, 0, 0)), (1.8, (1.35, 0, 0)), (D, (1.35, 0, 0))])

# ================================================================ 4. portable gas burner
def gas_burner(rt):
    body = mat('PB_Body', 0x1a1b1e, .3, .35, coat=.4)
    st = M_steel() if False else mat('PB_Steel', 0xc9cdd3, 1, .25, rtex='brushed_rgh.jpg')
    rbox('case', (.34, .28, .08), (0, 0, .04), body, rt, .015, 3)
    rbox('top_plate', (.33, .27, .004), (0, 0, .082), st, rt, .003, 2)
    rbox('canister_door', (.1, .27, .004), (.11, 0, .085), body, rt, .002)
    knurl('knob', .025, .02, (-.11, -.14, .04), mat('PB_Knob', 0x1a1b1e, 0, .4), rt, 32, .0015, (math.pi / 2, 0, 0))
    rbox('knob_pointer', (.004, .01, .02), (-.11, -.161, .05), M_glow('PB_Red', 0xff3a20, .5), rt, .001)
    text_mesh('lbl', 'KURO GAS', .016, (.02, -.141, .04), mat('PB_Label', 0xd8d8d8, 0, .5), rt, .0006)
    # burner ring + pan supports
    lathe('burner_cap', [(0, .086), (.045, .086), (.048, .092), (.04, .098), (0, .1)], (-.04, 0, 0), mat('PB_Brass', 0xb08a3e, 1, .4, rtex='rough_metal.jpg'), rt, 48)
    for k in range(4):
        a = math.pi / 2 * k + math.pi / 4
        p0 = Vector((-.04 + math.cos(a) * .06, math.sin(a) * .06, .086)); p1 = Vector((-.04 + math.cos(a) * .1, math.sin(a) * .1, .086))
        rbox(f'support{k}', (.05, .006, .025), tuple((p0 + p1) / 2 + Vector((0, 0, .012))), st, rt, .002, rot=(0, 0, a))
    # blue flame ring (flickers)
    fl = node('flame', rt, (-.04, 0, .096))
    fm = mat('PB_Flame', 0x2a6aff, 0, .5, alpha=.65, emit=0x3a8aff, emit_s=8)
    for k in range(24):
        a = 2 * math.pi * k / 24
        f = sphere(f'flame{k}', .006, (math.cos(a) * .046, math.sin(a) * .046, .006), fm, fl, 10, 8, (1, 1, 2.6)); f.rotation_euler = (0, .6, a)
        f.rotation_euler = Euler((0, 0, a)); f.rotation_euler.rotate_axis('Y', .5)
    # small pot of stew on top
    pot = node('pot', rt, (-.04, 0, .11))
    lathe('pot_body', [(0, 0), (.1, 0), (.105, .005), (.105, .075), (.11, .08), (.1, .08), (.098, .01), (0, .008)], (0, 0, 0), mat('PB_PotGold', 0xc89a48, 1, .3, rtex='rough_metal.jpg'), pot, 48)
    for s in (-1, 1): torus(f'pot_handle{s}', .02, .004, (s * .115, 0, .065), mat('PB_PotGold', 0xc89a48, 1, .3), pot, 16, 6, (0, math.pi / 2, 0), arc=math.pi, a0=-math.pi / 2)
    cyl('stew', .097, .055, (0, 0, .008), mat('PB_Stew', 0xc0301a, 0, .25, coat=.6), pot, 48)
    rnd = random.Random(4)
    for k in range(14):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .08)
        rbox(f'tofu{k}', (.02, .02, .012), (math.cos(a) * r, math.sin(a) * r, .064), [mat('PB_Tofu', 0xf6f0e0, 0, .6), mat('PB_Kimchi', 0xd8402a, 0, .5, ntex='kimchi_nrm.jpg')][k % 2], pot, .004, 2).rotation_euler = (0, 0, a)
    for k in range(6): stick(f'scallion{k}', (rnd.uniform(-.06, .06), rnd.uniform(-.06, .06), .065), (rnd.uniform(-.06, .06), rnd.uniform(-.06, .06), .066), .003, mat('PB_Scallion', 0x5a9a3a, 0, .5), pot, 8)
    puffs(rt, (-.04, 0, .2), 6, 2.0, .2, .025, 'steam_')
    D = 1.0
    clip(fl, 'flame', 'scale', [(0, (1, 1, 1)), (.15, (1, 1, .85)), (.35, (1, 1, 1.1)), (.55, (1, 1, .9)), (.8, (1, 1, 1.05)), (D, (1, 1, 1))])

# ================================================================ 5. delivery backpack
def delivery_bag(rt):
    shell = mat('DL_Shell', 0x1aa0c8, 0, .45, ntex='fabric_gray_nrm.jpg', nstr=.6)
    inner = mat('DL_Foil', 0xc8ccd2, 1, .35, ntex='paper_old_col.jpg', nstr=.4)
    W, Dp, H = .42, .32, .42
    sh = MB()
    sh.box((W, Dp, .01), (0, 0, .005), 0)
    for sx in (-1, 1): sh.box((.01, Dp, H), (sx * (W / 2 - .005), 0, H / 2), 0)
    for sy in (-1, 1): sh.box((W, .01, H), (0, sy * (Dp / 2 - .005), H / 2), 0)
    sh.done('bag_walls', [shell], rt, uv=.3, bev=.004)
    for sx in (-1, 1): box(f'inner_wall{sx}', (.003, Dp - .02, H - .02), (sx * (W / 2 - .012), 0, H / 2), inner, rt)
    box('inner_floor', (W - .02, Dp - .02, .003), (0, 0, .012), inner, rt)
    text_mesh('logo_f', 'KURO EATS', .045, (0, -Dp / 2 - .002, H * .5), mat('DL_White', 0xffffff, 0, .4), rt, .002)
    for sx in (-1, 1): box(f'reflect{sx}', (.02, .003, H - .06), (sx * .16, -Dp / 2 - .002, H / 2), mat('DL_Reflect', 0xdfe3e8, .9, .2, emit=0xffffff, emit_s=.15), rt)
    for sx in (-1, 1):
        tube(f'strap{sx}', bezier_pts([(sx * .12, Dp / 2, H - .05), (sx * .14, Dp / 2 + .1, H - .1), (sx * .14, Dp / 2 + .1, .1), (sx * .12, Dp / 2, .06)], 18), .012, mat('DL_Strap', 0x1a1a1a, 0, .7), rt, 10).scale = (1, 1, 1)
    # food containers inside
    rnd = random.Random(6)
    for k, (x, y, z) in enumerate(((-.09, -.06, .015), (.09, -.06, .015), (-.09, .07, .015), (.09, .07, .015), (0, 0, .09))):
        c = node(f'container{k}', rt, (x, y, z))
        rbox(f'cont_box{k}', (.16, .12, .07), (0, 0, .035), mat('DL_Black', 0x111111, 0, .3, coat=.4), c, .01)
        rbox(f'cont_lid{k}', (.165, .125, .006), (0, 0, .073), mat('DL_Lid', 0xffffff, 0, .05, transm=.75), c, .004)
    lathe('drink_cup', [(0, 0), (.035, 0), (.045, .14), (0, .14)], (.12, .1, .16), mat('DL_Cup', 0xffffff, 0, .1, transm=.7), rt, 32)
    cyl('drink_lid', .047, .008, (.12, .1, .3), mat('DL_Lid', 0xffffff, 0, .05, transm=.75), rt, 32)
    stick('straw', (.12, .1, .28), (.13, .11, .36), .004, mat('DL_Straw', 0xd8282a, 0, .4), rt, 8)
    # lid (zips open)
    lid = node('lid', rt, (0, Dp / 2, H))
    rbox('lid_panel', (W, Dp, .03), (0, -Dp / 2, .015), shell, lid, .01, 3)
    box('lid_foil', (W - .02, Dp - .02, .003), (0, -Dp / 2, -.0), inner, lid)
    text_mesh('logo_top', 'KURO EATS', .05, (0, -Dp / 2, .031), mat('DL_White', 0xffffff, 0, .4), lid, .002, (0, 0, 0))
    stick('handle', (-.08, -Dp / 2, .04), (.08, -Dp / 2, .04), .01, mat('DL_Strap', 0x1a1a1a, 0, .7), lid, 12)
    D = 2.0
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.2, (-1.9, 0, 0)), (D, (-1.9, 0, 0))])
    rest(2.0)

# ================================================================ 6. thermos + tumbler
def thermos_set(rt):
    steel = mat('TH_Steel', 0x2a5a4a, .7, .35, coat=.4)
    th = node('thermos', rt, (0, 0, 0))
    lathe('th_body', [(0, 0), (.037, 0), (.038, .005), (.038, .22), (.03, .24), (.028, .25), (0, .25)], (0, 0, 0), steel, th, 48)
    lathe('th_band', [(.0385, .02), (.0385, .04)], (0, 0, 0), mat('TH_Band', 0x111111, 0, .8), th, 48, close_top=False, close_bot=False)
    cup = node('cup_lid', th, (0, 0, .25))
    lathe('cup_mesh', [(0, 0), (.033, 0), (.04, .06), (.035, .06), (.028, .004), (0, .004)], (0, 0, 0), mat('TH_Cup', 0x111111, .2, .4), cup, 48)
    # tumbler beside with straw lid
    tm = node('tumbler', rt, (.11, .02, 0))
    lathe('tm_body', [(0, 0), (.036, 0), (.044, .16), (.045, .17), (0, .17)], (0, 0, 0), mat('TH_Pink', 0xe8a6b8, .3, .35, coat=.5, ntex='concrete_nrm.jpg', nstr=.2), tm, 48)
    cyl('tm_lid', .046, .014, (0, 0, .168), mat('TH_LidClear', 0xffffff, 0, .05, transm=.7), tm, 48)
    stick('tm_straw', (0, 0, .14), (.008, .008, .26), .0045, mat('TH_Straw', 0xffffff, 0, .1, transm=.6), tm, 10)
    tube('tm_handle', bezier_pts([(.044, 0, .14), (.08, 0, .14), (.08, 0, .04), (.04, 0, .04)], 16), .007, mat('TH_Pink', 0xe8a6b8, .3, .35), tm, 10)
    text_mesh('tm_name', 'KURO', .016, (0, -.0445, .08), mat('TH_White', 0xffffff, 0, .4), tm, .0005)
    puffs(rt, (-.06, -.02, .1), 5, 2.0, .15, .02, 'steam_')
    # little steel cup with coffee in front
    cf = node('coffee_cup', rt, (-.06, -.02, 0))
    lathe('cf_cup', [(0, 0), (.033, 0), (.04, .06), (.035, .06), (.028, .004), (0, .004)], (0, 0, 0), mat('TH_Cup', 0x111111, .2, .4), cf, 48)
    cyl('cf_coffee', .036, .002, (0, 0, .05), mat('TH_Coffee', 0x3a1a0a, 0, .05, coat=1), cf, 48)
    D = 2.0
    clip(cup, 'pour', 'location', [(0, (0, 0, .25)), (.2, (0, 0, .25)), (1.0, (-.06, -.02, .3)), (D, (-.06, -.02, .3))])
    rest(0)

# ================================================================ 7. soda six-pack
def soda_pack(rt):
    alu = mat('SO_Alu', 0xc9cdd3, 1, .2)
    cols = [0xd8282a, 0xd8282a, 0x1a5ad8, 0x1a5ad8, 0x2aa84a, 0xf2b21a]
    cans = []
    for k in range(6):
        x = (k % 3 - 1) * .068; y = (k // 3 - .5) * .068
        c = node(f'can{k}', rt, (x, y, 0))
        lathe(f'can_body{k}', [(0, .0), (.024, 0), (.0325, .01), (.0332, .015), (.0332, .108), (.027, .12), (.026, .122), (.0255, .123), (0, .121)], (0, 0, 0), mat(f'SO_Paint{cols[k]}', cols[k], .6, .25, coat=.6), c, 48)
        lathe(f'can_top{k}', [(0, .119), (.0255, .121), (.0265, .124), (.0255, .124), (.024, .121), (0, .1195)], (0, 0, 0), alu, c, 48)
        text_mesh(f'can_txt{k}', 'KURO', .015, (0, -.0336, .065), mat('SO_White', 0xffffff, 0, .4), c, .0004)
        for b in range(5): sphere(f'drop{k}{b}', .0018, (math.cos(b * 1.3 + k) * .0335, math.sin(b * 1.3 + k) * .0335, .03 + b * .015), mat('SO_Drop', 0xffffff, 0, 0, transm=1, ior=1.33), c, 8, 6, (1, 1, 1.3))
        tb = node(f'tab{k}', c, (0, .006, .1215))
        rbox(f'tab_mesh{k}', (.012, .02, .0012), (0, -.006, 0), alu, tb, .0005, 1)
        cans.append((c, tb))
    # plastic ring carrier
    rings = mat('SO_Ring', 0xffffff, 0, .2, transm=.6)
    for k in range(6):
        x = (k % 3 - 1) * .068; y = (k // 3 - .5) * .068
        torus(f'carrier{k}', .0335, .0018, (x, y, .112), rings, rt, 32, 6).scale = (1, 1, 2.0)
    # the front-left can opens with fizz
    c, tb = cans[0]
    fz = node('fizz', c, (0, -.008, .125)); fz.scale = (.01,) * 3
    for b in range(10):
        sphere(f'fizz_b{b}', .002 + .001 * (b % 3), (random.Random(b).uniform(-.006, .006), random.Random(b + 9).uniform(-.006, .006), b * .004), mat('SO_Fizz', 0xffffff, 0, .1, transm=.6), fz, 8, 6)
    D = 1.6
    clip(tb, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.45, (-1.2, 0, 0)), (.7, (0, 0, 0)), (D, (0, 0, 0))])
    clip(fz, 'open', 'scale', [(0, (.01,) * 3), (.45, (.01,) * 3), (.6, (1,) * 3), (1.2, (1.2,) * 3), (D, (.01,) * 3)])

# ================================================================ 8. breakfast plate
def breakfast_plate(rt):
    por = mat('BF_Plate', 0xf8f6f0, 0, .1, coat=.6)
    lathe('plate', [(0, 0), (.08, 0), (.13, .012), (.14, .018), (.135, .019), (.08, .006), (0, .005)], (0, 0, 0), por, rt, 64)
    # fried eggs: wobbly white + yolk
    from mathutils import noise
    for k, (x, y) in enumerate(((-.04, -.02), (.035, -.035))):
        bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=40, radius=.045)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
        for v in bm.verts:
            r = v.co.length; a = math.atan2(v.co.y, v.co.x)
            s = 1 + .18 * noise.noise(Vector((math.cos(a) * 2 + k * 5, math.sin(a) * 2, 0)))
            v.co.x *= s; v.co.y *= s; v.co.z = .004 * (1 - (r / .05) ** 2)
        wh = from_bm(f'egg_white{k}', bm, mat('BF_White', 0xfbfaf6, 0, .25, coat=.5, transm=.1), rt); solidify(wh, .003); wh.location = (x, y, .007); shade(wh, True, 0)
        sphere(f'yolk{k}', .016, (x + .005, y + .003, .012), mat('BF_Yolk', 0xf6a10e, 0, .1, coat=1), rt, 32, 16, (1, 1, .55))
    # bacon strips (wavy)
    for k in range(3):
        verts, faces = [], []
        for i in range(25):
            t = i / 24; y = -.06 + .12 * t; z = .008 + .004 * math.sin(t * 9 + k)
            verts += [(.06 + k * .022 - .009, y, z), (.06 + k * .022 + .009, y, z)]
            if i: faces.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
        b = mesh_obj(f'bacon{k}', verts, faces, mat('BF_Bacon', 0xffffff, 0, .4, tex='porkbelly_col.jpg', ntex='porkbelly_nrm.jpg', coat=.4), rt, smooth=True); solidify(b, .002)
        uv_box(b, .05)
    # toast with butter
    for k in range(2):
        t = node(f'toast{k}', rt, (-.05 + k * .015, .065 - k * .01, .008 + k * .012), (0, 0, .2 + k * .3))
        rbox(f'toast_crumb{k}', (.07, .07, .012), (0, 0, .006), mat('BF_Crumb', 0xf2d8a0, 0, .9, ntex='bread_nrm.jpg', nstr=1.2), t, .006, 2)
        rbox(f'toast_crust{k}', (.074, .074, .011), (0, 0, .0055), mat('BF_Crust', 0xb8742a, 0, .7, ntex='bread_nrm.jpg'), t, .008, 2)
    rbox('butter', (.022, .018, .008), (-.05, .065, .034), mat('BF_Butter', 0xf8e29a, 0, .3, coat=.3), rt, .002)
    # cherry tomatoes + parsley + cutlery + coffee
    for k in range(3): sphere(f'tomato{k}', .012, (.0 + k * .02, .095 - k * .004, .017), mat('BF_Tomato', 0xd8202a, 0, .15, coat=.8), rt, 24, 12)
    for k in range(5): sphere(f'parsley{k}', .006, (.07 + random.Random(k).uniform(-.01, .01), .08 + random.Random(k + 3).uniform(-.01, .01), .012), mat('BF_Parsley', 0x3a8a2a, 0, .6, ntex='grass_nrm.jpg'), rt, 10, 6, (1, 1, .5))
    stick('fork', (-.17, -.08, .003), (-.17, .1, .003), .004, M_chrome(), rt, 8)
    for k in range(4): stick(f'tine{k}', (-.176 + k * .004, .1, .003), (-.176 + k * .004, .14, .004), .0012, M_chrome(), rt, 6)
    rbox('knife', (.016, .2, .002), (.17, .0, .003), M_chrome(), rt, .001, 1)
    cp = node('coffee', rt, (.2, .14, 0))
    lathe('saucer', [(0, 0), (.06, 0), (.065, .008), (0, .005)], (0, 0, 0), por, cp, 48)
    lathe('mug', [(0, .005), (.03, .005), (.04, .07), (.036, .07), (.028, .01), (0, .01)], (0, 0, 0), por, cp, 48)
    cyl('coffee_l', .036, .002, (0, 0, .06), mat('BF_Coffee', 0x3a1a0a, 0, .05, coat=1), cp, 48)
    torus('mug_handle', .014, .004, (.045, 0, .04), por, cp, 20, 8, (math.pi / 2, 0, 0))

# ================================================================ 9. card payment terminal
def card_terminal(rt):
    body = mat('CT_Body', 0x1d1e21, .1, .35, coat=.4)
    scr = node('screen_node', rt, (0, 0, 0))
    tb = node('terminal', rt, (0, .02, .045), (-.22, 0, 0))
    rbox('terminal_body', (.08, .17, .04), (0, 0, 0), body, tb, .014, 4)
    rbox('stand', (.1, .12, .02), (0, .02, .01), body, rt, .008)
    rbox('printer_slot', (.06, .006, .004), (0, .075, .02), M_blackgloss(), tb, .001)
    face = node('face', tb, (0, 0, .0205))
    rbox('screen_frame', (.066, .06, .004), (0, .035, 0), M_blackgloss(), face, .004)
    rbox('screen_idle', (.056, .05, .001), (0, .035, .0025), mat('CT_Idle', 0x10203a, .2, .1, emit=0x2a5ad8, emit_s=.8), face, .001, 1)
    ok = node('screen_ok', face, (0, .035, .0031)); ok.scale = (.01, .01, 1)
    rbox('screen_green', (.056, .05, .0004), (0, 0, 0), mat('CT_OK', 0x0a3a1a, .1, .1, emit=0x3aff6a, emit_s=1.5), ok, .0005, 1)
    text_mesh('ok_txt', 'OK', .014, (0, -.005, .0005), mat('CT_White', 0xffffff, 0, .3, emit=0xffffff, emit_s=1), ok, .0003, (0, 0, 0))
    for i in range(4):
        for j in range(3):
            k = i * 3 + j
            c = [0xd8282a, 0xf2c21a, 0x2aa84a][j] if i == 3 else 0x2a2b2e
            rbox(f'key{k}', (.016, .011, .004), (-.02 + j * .02, -.012 - i * .015, .001), mat(f'CT_Key{c}', c, 0, .35), face, .002, 2)
    rbox('card_slot', (.05, .006, .004), (0, -.08, .0205), M_blackgloss(), tb, .001)
    rbox('nfc_mark', (.016, .016, .0003), (0, .072, .0003), mat('CT_NFC', 0xffffff, 0, .4), face, .0001, 1)
    # card taps the top
    cd = node('card', rt, (.15, -.05, .12), (-.35, 0, .3))
    rbox('card_mesh', (.0856, .054, .0008), (0, 0, 0), mat('CT_Card', 0x14234a, .5, .25, coat=.6), cd, .003, 2)
    rbox('card_chip', (.012, .01, .0003), (-.025, .005, .0005), M_gold(), cd, .0005, 1)
    text_mesh('card_txt', 'KURO CARD', .007, (.01, -.015, .0006), mat('CT_CardTxt', 0xd8b25a, .8, .3), cd, .0002, (0, 0, 0))
    D = 2.0
    clip(cd, 'tap', 'location', [(0, (.15, -.05, .12)), (.5, (0, .07, .1)), (.9, (0, .07, .1)), (1.3, (.15, -.05, .14)), (D, (.15, -.05, .14))])
    clip(cd, 'tap', 'rotation_euler', [(0, (-.22, 0, .3)), (.5, (-.22, 0, 0)), (.9, (-.22, 0, 0)), (1.3, (-.22, 0, .3)), (D, (-.22, 0, .3))])
    clip(ok, 'tap', 'scale', [(0, (.01, .01, 1)), (.8, (.01, .01, 1)), (.9, (1, 1, 1)), (D, (1, 1, 1))])
    rest(1.0)

# ================================================================ 10. steam iron
def steam_iron(rt):
    shell = mat('SI_Shell', 0x7a3ad8, .1, .3, coat=.6)
    clear = mat('SI_Clear', 0xd8c8ff, 0, .05, transm=.7)
    plate_pts = [(0, -.13), (.05, -.1), (.055, .02), (.05, .1), (-.05, .1), (-.055, .02), (-.05, -.1)]
    bm = bmesh.new(); vs = [bm.verts.new((x, y, 0)) for x, y in plate_pts]; f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); nv = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=Vector((0, 0, .012)), verts=nv); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    sp = from_bm('soleplate', bm, mat('SI_Sole', 0xc9cdd3, 1, .15), rt); bevel(sp, .003, 2)
    for i in range(12): cyl(f'steam_hole{i}', .002, .001, (random.Random(i).uniform(-.035, .035), random.Random(i + 7).uniform(-.08, .07), -.0004), M_blackgloss(), rt, 8)
    sculpt('body', [E((0, -.01, .045), 1, (.052, .11, .03)), E((0, -.1, .035), 1, (.03, .03, .02)), E((0, .09, .06), 1, (.045, .025, .045))], rt, shell, .003, uv=.1)
    sculpt('water_tank', [E((0, -.03, .07), 1, (.04, .07, .025))], rt, clear, .003, uv=.1)
    tube('handle', bezier_pts([(0, -.07, .08), (0, -.06, .14), (0, .05, .14), (0, .085, .095)], 18), .014, shell, rt, 12).scale = (1, 1, 1)
    rbox('temp_dial', (.03, .02, .01), (0, .03, .09), M_blackgloss(), rt, .004)
    rbox('steam_btn', (.012, .02, .008), (0, -.055, .148), M_chrome(), rt, .003)
    tube('cord', bezier_pts([(0, .11, .04), (0, .2, .03), (.1, .3, .01), (.2, .35, .01)], 20), .004, mat('SI_Cord', 0xe8e8e8, 0, .5), rt, 8)
    puffs(rt, (0, -.04, .005), 8, 1.6, .06, .02, 'steam_', spread=.06)
    rest(.7)

# ================================================================ 11. photo frames
def _photo(im, d, scheme):
    W, H = im.size
    top, bot = scheme
    for y in range(H): d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * y / H) for i in range(3)))
def photo_frames(rt):
    from a_props_hd3 import _tex as tex
    pics = []
    def p1(im, d):
        _photo(im, d, ((250, 190, 140), (120, 90, 140))); W, H = im.size
        d.ellipse([W * .55, H * .3, W * .8, H * .55], fill=(255, 230, 180)); d.polygon([(0, H), (W * .3, H * .55), (W * .6, H), ], fill=(60, 50, 80)); d.polygon([(W * .4, H), (W * .75, H * .6), (W, H * .8), (W, H)], fill=(40, 36, 60))
    def p2(im, d):
        _photo(im, d, ((150, 210, 240), (240, 240, 230))); W, H = im.size
        for k, x in enumerate((.3, .5, .7)):
            d.ellipse([W * x - 45, H * .35, W * x + 45, H * .35 + 90], fill=(60, 50, 40)); d.rectangle([W * x - 55, H * .55, W * x + 55, H], fill=[(230, 80, 80), (80, 120, 220), (90, 180, 110)][k])
    def p3(im, d):
        _photo(im, d, ((40, 60, 90), (10, 14, 30))); W, H = im.size
        for k in range(14): d.rectangle([k * W / 14, H * (.4 + .3 * random.Random(k).random()), (k + 1) * W / 14 - 4, H], fill=(20, 24, 40))
        for k in range(60): x = random.Random(k).random() * W; y = H * (.45 + .5 * random.Random(k + 1).random()); d.rectangle([x, y, x + 4, y + 6], fill=(255, 210, 120))
    specs = [('hd_photo_sunset.jpg', p1, (.13, .18), M_walnut(), (-.12, 0, 0), .2),
             ('hd_photo_family.jpg', p2, (.18, .13), mat('PF_Gold', 0xc9a24a, 1, .25), (.06, .02, 0), -.15),
             ('hd_photo_city.jpg', p3, (.1, .14), mat('PF_White', 0xf6f6f2, 0, .3, coat=.3), (.2, -.06, 0), -.35)]
    for k, (fn, fnc, (w, h), fm, loc, rz) in enumerate(specs):
        t = tex(fn, (512, int(512 * h / w)), fnc)
        fr = node(f'frame{k}', rt, loc, (0, 0, rz))
        st = node(f'frame_tilt{k}', fr, (0, 0, 0), (-.18, 0, 0))
        b = .016
        m = MB(); m.box((w + 2 * b, .015, b), (0, 0, b / 2), 0); m.box((w + 2 * b, .015, b), (0, 0, h + b * 1.5), 0)
        for sx in (-1, 1): m.box((b, .015, h + 2 * b), (sx * (w / 2 + b / 2), 0, h / 2 + b), 0)
        m.done(f'frame_moulding{k}', [fm], st, uv=.2, bev=.002)
        box(f'mat_board{k}', (w, .003, h), (0, .002, h / 2 + b), M_paper(), st)
        ph = box(f'photo{k}', (w * .86, .001, h * .86), (0, -.0, h / 2 + b), mat(f'PF_Photo{k}', 0xffffff, 0, .4, tex=t), st); _uvfit(ph, 'y')
        box(f'glass{k}', (w, .001, h), (0, -.006, h / 2 + b), mat('PF_Glass', 0xffffff, 0, .02, transm=1), st)
        stick(f'easel{k}', (0, .01, h * .7), (0, .1, 0), .003, M_blackmatte(), st, 6)

# ================================================================ 12. pet corner
def pet_corner(rt):
    cush = mat('PC_Cushion', 0xd9c8a8, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=1.8)
    rim = mat('PC_Rim', 0x8a6a4a, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=1.4)
    lathe('bed_base', [(0, 0), (.3, 0), (.31, .02), (.3, .04), (0, .04)], (0, 0, 0), cush, rt, 64).scale = (1, .8, 1)
    torus('bed_rim', .27, .07, (0, 0, .07), rim, rt, 64, 20).scale = (1, .78, 1)
    sculpt('bed_pillow', [E((0, 0, .05), 1, (.22, .17, .035))], rt, cush, .008, uv=.2)
    # bone toy + ball
    bn = node('bone', rt, (.05, -.02, .09), (0, 0, .5))
    stick('bone_shaft', (-.04, 0, 0), (.04, 0, 0), .01, mat('PC_Bone', 0xf4eedc, 0, .6), bn, 12)
    for sx in (-1, 1):
        for sy in (-1, 1): sphere(f'bone_knob{sx}{sy}', .013, (sx * .045, sy * .009, 0), mat('PC_Bone', 0xf4eedc, 0, .6), bn, 16, 8)
    sphere('ball', .03, (.4, -.2, .03), mat('PC_Ball', 0x9ad83a, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=1.6), rt, 32, 16)
    # double bowl on a stand with kibble + water, paw-print mat
    rbox('mat', (.42, .26, .006), (.5, .15, .003), mat('PC_Mat', 0x2a8ab8, 0, .8, ntex='fabric_gray_nrm.jpg'), rt, .02)
    for k in range(4): text_mesh(f'paw{k}', 'o', .03, (.38 + k * .08, .06 + (k % 2) * .02, .0065), mat('PC_Paw', 0xf6f6f6, 0, .7), rt, .0005, (0, 0, 0))
    for k, x in enumerate((.42, .58)):
        lathe(f'bowl{k}', [(0, 0), (.06, 0), (.075, .05), (.07, .052), (.055, .008), (0, .008)], (x, .16, .006), mat('PC_Steel', 0xc9cdd3, 1, .2), rt, 48)
        if k == 0:
            rnd = random.Random(1)
            for j in range(40):
                a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .05)
                sphere(f'kibble{j}', .007, (x + math.cos(a) * r, .16 + math.sin(a) * r, .03 + rnd.uniform(0, .012)), mat('PC_Kibble', 0x8a4a1e, 0, .7, ntex='bread_nrm.jpg'), rt, 8, 6, (1.2, 1, .7))
        else:
            cyl('water', .062, .002, (x, .16, .035), mat('PC_Water', 0xd8ecf6, 0, .02, transm=1, ior=1.33), rt, 48)
    text_mesh('name_tag', 'KURO', .03, (0, -.215, .1), mat('PC_Name', 0xffffff, 0, .5), rt, .002, (math.pi / 2, 0, 0))

for _k in ('graduation_set', 'massage_chair', 'gas_burner', 'thermos_set', 'soda_pack', 'breakfast_plate', 'card_terminal', 'steam_iron', 'photo_frames', 'pet_corner'):
    globals()[_k] = _grounded(globals()[_k])
delivery_bag.keep_origin = True

ASSETS = {'ka_rose_bouquet': rose_bouquet, 'ka_graduation_set': graduation_set, 'ka_massage_chair': massage_chair, 'ka_gas_burner': gas_burner,
          'ka_delivery_bag': delivery_bag, 'ka_thermos_set': thermos_set, 'ka_soda_pack': soda_pack, 'ka_breakfast_plate': breakfast_plate,
          'ka_card_terminal': card_terminal, 'ka_steam_iron': steam_iron, 'ka_photo_frames': photo_frames, 'ka_pet_corner': pet_corner}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
