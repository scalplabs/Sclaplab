"""Props HD batch 32 (kitchen gadgets & snack machines): dishwasher (door drops, steam), induction cooktop with pot (lid rattles),
kimchi fridge (lid lifts), range hood (fan spins, lamp on), citrus juicer (reamer spins), waffle maker (lid opens), popcorn cart (kernels pop),
cotton-candy machine (bowl spins, floss grows), soft-serve machine (swirl extrudes), dish rack (drips), spice carousel (rotates),
cutting board with vegetables (knife chops).  run: python3 a_props_hd32.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E
from a_props_hd5 import puffs

def M_steel(): return mat('KG_Steel', 0xd0d2d6, 1, .3, rtex='brushed_rgh.jpg')
def M_wht(): return mat('KG_White', 0xf4f4f0, 0, .3, coat=.5)

# ================================================================ 1. dishwasher
def dishwasher(rt):
    for (sx, sy, sz, x, y, z) in ((.03, .6, .82, -.285, 0, .41), (.03, .6, .82, .285, 0, .41), (.6, .6, .05, 0, 0, .795), (.6, .03, .82, 0, .285, .41), (.6, .6, .07, 0, 0, .035)):
        rbox(f'body{x}{y}{z}', (sx, sy, sz), (x, y, z), M_steel(), rt, .006)
    rbox('tub_back', (.54, .01, .72), (0, .265, .44), mat('KG_Tub', 0x9aa0a8, .8, .35), rt, .004)
    dr = node('door', rt, (0, -.3, .06))
    rbox('door_m', (.6, .04, .76), (0, -.02, .38), M_steel(), dr, .01)
    rbox('panel', (.6, .045, .08), (0, -.02, .72), M_blackgloss(), dr, .008)
    for k in range(4): cyl(f'btn{k}', .008, .005, (-.2 + k * .05, -.045, .72), M_glow('KG_Btn', 0x3a9aff, 3), dr, 12, rot=(math.pi / 2, 0, 0))
    rbox('handle', (.4, .03, .02), (0, -.06, .64), M_chrome(), dr, .008)
    for r, z in ((0, .2), (1, .5)):
        for k in range(7): stick(f'rack{r}{k}', (-.25, -.2 + k * .07, z), (.25, -.2 + k * .07, z), .003, M_satin(), rt, 4)
    for k in range(6):
        lathe(f'plate{k}', [(0, 0), (.1, .005), (.12, .015), (0, .012)], (-.2 + k * .08, 0, .32), mat('KG_Plate', 0xf6f6f2, 0, .2, coat=.6), rt, 32).rotation_euler = (0, math.pi / 2, 0)
    for k in range(4): lathe(f'cup{k}', [(0, 0), (.035, 0), (.04, .09), (0, .09)], (-.18 + k * .12, .05, .51), mat('KG_Cup', 0xd81a5a if k % 2 else 0x1a6ad8, 0, .3), rt, 20, close_top=False).rotation_euler = (math.pi, 0, 0)
    puffs(rt, (0, -.35, .85), 6, 2.0, .4, .02, 'steam', .5, .15)
    D = 2.0
    clip(dr, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.0, (math.pi / 2, 0, 0)), (D, (math.pi / 2, 0, 0))])
    rest(1.5)

# ================================================================ 2. induction cooktop with pot
def induction_pot(rt):
    rbox('counter', (.9, .6, .04), (0, 0, .02), mat('KG_Counter', 0xe8e4dc, 0, .3, ntex='concrete_nrm.jpg', nstr=.3), rt, .006)
    rbox('cooktop', (.6, .5, .01), (0, 0, .045), M_blackgloss(), rt, .006)
    for (x, y, r) in ((-.14, .08, .1), (.14, .08, .08), (-.14, -.13, .08), (.14, -.13, .1)):
        torus(f'zone{x}{y}', r, .002, (x, y, .0505), mat('KG_Zone', 0x8a8a8e, 0, .4), rt, 40, 4)
    torus('zone_glow', .1, .004, (-.14, .08, .051), M_glow('KG_ZoneOn', 0xff3a1a, 3), rt, 40, 4)
    for k in range(5): rbox(f'touch{k}', (.02, .02, .001), (-.1 + k * .05, -.23, .0505), M_glow('KG_Touch', 0xffffff, 1), rt, .002, 1)
    lathe('pot', [(0, 0), (.11, 0), (.115, .01), (.115, .14), (.12, .145), (.11, .145), (.11, .012), (0, .012)], (-.14, .08, .05), M_steel(), rt, 40)
    for s in (-1, 1): rbox(f'pot_handle{s}', (.04, .02, .015), (-.14 + s * .13, .08, .17), M_blackmatte(), rt, .006)
    lid = node('lid', rt, (-.14, .08, .195))
    lathe('lid_m', [(0, 0), (.118, 0), (.1, .02), (0, .03)], (0, 0, 0), mat('KG_LidGlass', 0xffffff, 0, .02, transm=.8, alpha=.6), lid, 40)
    sphere('knob', .015, (0, 0, .035), M_blackmatte(), lid, 12, 8)
    puffs(rt, (-.14, .08, .23), 6, 2.0, .4, .04, 'steam', 0, .1)
    D = 1.0
    clip(lid, 'boil', 'location', [(i * .1, (-.14 + (.003 if i % 2 else -.003), .08, .195 + (.006 if i % 3 == 0 else 0))) for i in range(11)], linear=True)
    clip(lid, 'boil', 'rotation_euler', [(i * .1, (.03 * math.sin(i * 2.3), .03 * math.cos(i * 1.7), 0)) for i in range(11)], linear=True)

# ================================================================ 3. kimchi fridge
def kimchi_fridge(rt):
    rbox('body', (.9, .65, .85), (0, 0, .425), mat('KG_KimchiFridge', 0xe8d8d0, .3, .3, coat=.6), rt, .02)
    for s in (-1, 1):
        lid = node(f'lid{s}', rt, (s * .22, .3, .85))
        rbox(f'lid_m{s}', (.43, .63, .04), (0, -.315, .02), mat('KG_Lid', 0xf2e8e0, .3, .25, coat=.7), lid, .015)
        rbox(f'lid_handle{s}', (.25, .03, .02), (0, -.62, .02), M_chrome(), lid, .008)
        if s < 0:
            l = lid
    text_mesh('brand', 'KURO KIMCHI', .03, (-.3, -.326, .75), mat('KG_Brand', 0x8a5a4a, .4, .4), rt, .0006)
    rbox('display', (.12, .005, .05), (.3, -.326, .75), mat('KG_Disp', 0x1a1a1e, 0, .2, emit=0x3a9aff, emit_s=1), rt, .004)
    for k in range(2):
        rbox(f'tub{k}', (.18, .26, .12), (-.32 + k * .2, -.02, .78), mat('KG_Tub2', 0xf6f6f2, 0, .1, transm=.5, alpha=.75), rt, .02)
        rbox(f'tub_kimchi{k}', (.17, .25, .08), (-.32 + k * .2, -.02, .76), mat('KG_Kimchi', 0xc83a1a, 0, .6, ntex='sand_nrm.jpg', nstr=1.5), rt, .015)
        rbox(f'tub_lid{k}', (.185, .265, .015), (-.32 + k * .2, -.02, .845), mat('KG_TubLid', 0xd81a3a, 0, .4), rt, .006)
    D = 2.0
    clip(l, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.2, (-1.5, 0, 0)), (D, (-1.5, 0, 0))])
    rest(1.5)

# ================================================================ 4. range hood
def range_hood(rt):
    rbox('wall', (1.2, .04, 1.4), (0, .32, .7), mat('KG_Tile', 0xf2f2ee, 0, .2, coat=.6), rt, .004)
    for i in range(10):
        rbox(f'grout_h{i}', (1.2, .041, .003), (0, .32, .05 + i * .14), mat('KG_Grout', 0xc8c8c2, 0, .7), rt, .001, 1)
    for i in range(9):
        rbox(f'grout_v{i}', (.003, .041, 1.4), (-.56 + i * .14, .32, .7), mat('KG_Grout', 0xc8c8c2, 0, .7), rt, .001, 1)
    hood = [(-.4, 0), (.4, 0), (.4, .06), (.12, .3), (-.12, .3), (-.4, .06)]
    h = extrude_shape('hood', hood, .5, M_steel(), rt); h.location = (0, .05, .9)
    rbox('chimney', (.24, .24, .5), (0, .18, 1.42), M_steel(), rt, .006)
    rbox('filter', (.7, .45, .005), (0, .05, .898), mat('KG_Filter', 0x8a8a8e, .9, .4, ntex='fabric_gray_nrm.jpg', nstr=2), rt, .002)
    for s in (-1, 1): cyl(f'lamp{s}', .03, .006, (s * .25, -.1, .895), M_glow('KG_Lamp', 0xfff0d0, 8), rt, 16)
    fn = node('fan', rt, (0, .05, .92))
    for k in range(5): rbox(f'blade{k}', (.12, .03, .004), (math.cos(k * 1.2566) * .06, math.sin(k * 1.2566) * .06, 0), mat('KG_Blade', 0x5a5a5e, .7, .4), fn, .002, 1, (.3, 0, k * 1.2566))
    for k in range(3): rbox(f'hood_btn{k}', (.03, .01, .015), (-.05 + k * .05, -.2, .93), M_blackgloss(), rt, .004)
    lt = node('light_cone', rt, (0, -.05, .89))
    lathe('light_m', [(0, 0), (.25, -.7), (0, -.7)], (0, 0, 0), mat('KG_LightCone', 0xfff2d0, 0, .5, emit=0xfff2d0, emit_s=.6, alpha=.05), lt, 24, close_top=False, close_bot=False)
    D = 1.0
    clip(fn, 'run', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 6 * math.pi))], linear=True)

# ================================================================ 5. citrus juicer
def citrus_juicer(rt):
    lathe('base', [(0, 0), (.1, 0), (.09, .1), (.08, .11), (0, .11)], (0, 0, 0), M_wht(), rt, 32)
    lathe('bowl', [(0, 0), (.06, 0), (.11, .05), (.115, .055), (.11, .057), (.055, .006), (0, .006)], (0, 0, .11), mat('KG_Bowl', 0xffffff, 0, .05, transm=.7, alpha=.6), rt, 40)
    cyl('juice', .09, .02, (0, 0, .12), mat('KG_Juice', 0xf2a01a, 0, .1, transm=.5, alpha=.85), rt, 32)
    rm = node('reamer', rt, (0, 0, .14))
    lathe('reamer_m', [(0, 0), (.045, 0), (.03, .04), (0, .07)], (0, 0, 0), M_wht(), rm, 16)
    for k in range(8): rbox(f'rib{k}', (.002, .04, .05), (math.cos(k * .785) * .022, math.sin(k * .785) * .022, .025), M_wht(), rm, .001, 1, (.5, 0, k * .785 + math.pi / 2))
    sp = rbox('spout', (.03, .06, .02), (0, -.12, .1), M_wht(), rt, .008, 2, (.3, 0, 0))
    for k in range(2):
        h = node(f'orange_half{k}', rt, (.22 + k * .1, .05, 0))
        lathe(f'orange_peel{k}', [(0, 0), (.04, .005), (.045, .03), (0, .03)], (0, 0, 0), mat('KG_Orange', 0xf28a1a, 0, .5, ntex='sand_nrm.jpg', nstr=1), h, 24)
        cyl(f'orange_flesh{k}', .042, .002, (0, 0, .03), mat('KG_Flesh', 0xf2b04a, 0, .4), h, 24)
        for j in range(8): rbox(f'seg{k}{j}', (.04, .0015, .0005), (math.cos(j * .785) * .02, math.sin(j * .785) * .02, .0315), mat('KG_Pith', 0xf6e6c8, 0, .5), h, .0003, 1, (0, 0, j * .785))
    lathe('glass', [(0, 0), (.035, 0), (.04, .12), (.038, .12), (.033, .004), (0, .004)], (.0, -.25, 0), M_glass(), rt, 24)
    cyl('glass_juice', .035, .08, (0, -.25, .004), mat('KG_Juice', 0xf2a01a, 0, .1, transm=.5, alpha=.85), rt, 24)
    D = .5
    clip(rm, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * math.pi))], linear=True)

# ================================================================ 6. waffle maker
def waffle_maker(rt):
    rbox('base', (.3, .3, .08), (0, 0, .04), M_blackgloss(), rt, .03)
    pl = mat('KG_Plate2', 0x2a2a2e, .6, .4)
    rbox('plate_bot', (.24, .24, .01), (0, 0, .085), pl, rt, .01)
    for i in range(5):
        for j in range(5): rbox(f'grid_b{i}{j}', (.035, .035, .01), (-.09 + i * .045, -.09 + j * .045, .093), pl, rt, .004, 1)
    wf = rbox('waffle', (.22, .22, .02), (0, 0, .1), mat('KG_Waffle', 0xd8902a, 0, .6, ntex='sand_nrm.jpg', nstr=1.2), rt, .01)
    for i in range(4): rbox(f'waffle_gx{i}', (.003, .22, .022), (-.0675 + i * .045, 0, .1), mat('KG_WaffleD', 0xb8701a, 0, .6), rt, .001, 1)
    for i in range(4): rbox(f'waffle_gy{i}', (.22, .003, .022), (0, -.0675 + i * .045, .1), mat('KG_WaffleD', 0xb8701a, 0, .6), rt, .001, 1)
    lid = node('lid', rt, (0, .15, .1))
    rbox('lid_m', (.3, .3, .07), (0, -.15, .035), M_blackgloss(), lid, .03)
    rbox('lid_handle', (.12, .04, .03), (0, -.31, .04), M_satin(), lid, .01)
    cyl('ready_led', .006, .004, (.1, -.15, .07), M_glow('KG_Ready', 0x3aff3a, 6), lid, 12)
    puffs(rt, (0, 0, .14), 5, 2.0, .25, .015, 'steam', .8, .08)
    D = 2.0
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.2, (-1.6, 0, 0)), (D, (-1.6, 0, 0))])
    rest(1.6)

# ================================================================ 7. popcorn cart
def popcorn_cart(rt):
    rd = mat('KG_CartRed', 0xc81a1a, .2, .35, coat=.6)
    rbox('cart', (.6, .4, .5), (0, 0, .45), rd, rt, .02)
    for s in (-1, 1):
        w = cyl(f'wheel{s}', .15, .04, (s * .3, -.0, .15), M_blackgloss(), rt, 24, rot=(0, math.pi / 2, 0))
        torus(f'wheel_rim{s}', .13, .01, (s * .32, 0, .15), M_gold(), rt, 32, 6, (0, math.pi / 2, 0))
    rbox('case', (.56, .38, .45), (0, 0, .93), mat('KG_CaseGlass', 0xffffff, 0, .02, transm=.9, alpha=.25), rt, .01)
    for (x, y) in ((-.28, -.19), (.28, -.19), (-.28, .19), (.28, .19)): stick(f'corner{x}{y}', (x, y, .7), (x, y, 1.16), .008, rd, rt, 6)
    rbox('roof', (.62, .44, .05), (0, 0, 1.18), rd, rt, .015)
    text_mesh('sign', 'POPCORN', .07, (0, -.225, 1.18), M_glow('KG_Sign', 0xf2c21a, 3), rt, .002)
    pile = mat('KG_Popcorn', 0xfff2c8, 0, .8)
    rnd = random.Random(4)
    sculpt('pile', [E((rnd.uniform(-.22, .22), rnd.uniform(-.15, .15), .72 + rnd.uniform(0, .05)), 1, (.03, .03, .025)) for k in range(30)], rt, pile, .008, uv=.05)
    lathe('kettle', [(0, 0), (.08, 0), (.09, .08), (0, .08)], (0, 0, 1.02), M_steel(), rt, 24)
    stick('kettle_rod', (0, 0, 1.1), (0, 0, 1.16), .006, M_satin(), rt, 6)
    kt = node('kettle_tilt', rt, (0, 0, 1.06))
    pops = []
    for k in range(10):
        p = node(f'pop{k}', rt, (0, 0, 1.0))
        sculpt(f'pop_m{k}', [E((0, 0, 0), 1, (.012, .012, .01)), E((.008, 0, .006), 1, (.008, .008, .007))], p, pile, .003, uv=.03)
        pops.append(p)
    D = 1.0
    for k, p in enumerate(pops):
        a = k * .63; t0 = (k % 5) * .2
        tx, ty = math.cos(a) * .18, math.sin(a) * .12
        clip(p, 'pop', 'location', [(0, (0, 0, 1.0)), (t0, (0, 0, 1.0)), (min(D, t0 + .25), (tx * .5, ty * .5, 1.12)), (min(D, t0 + .5), (tx, ty, .76)), (D, (tx, ty, .76))])
        clip(p, 'pop', 'rotation_euler', [(0, (0, 0, 0)), (D, (4 + k, 3, 0))], linear=True)

# ================================================================ 8. cotton-candy machine
def cotton_candy(rt):
    rbox('cart_top', (.6, .6, .04), (0, 0, .8), mat('KG_CartPink', 0xf28ac8, 0, .35, coat=.5), rt, .015)
    for (x, y) in ((-.27, -.27), (.27, -.27), (-.27, .27), (.27, .27)): stick(f'leg{x}{y}', (x, y, 0), (x, y, .8), .015, M_chrome(), rt, 8)
    lathe('pan', [(0, 0), (.25, 0), (.27, .15), (.26, .155), (.24, .01), (0, .01)], (0, 0, .82), M_steel(), rt, 48)
    lathe('dome', [(.27, 0), (.26, .1), (.2, .2), (.0, .22)], (0, 0, .97), mat('KG_Dome', 0xffffff, 0, .02, transm=.9, alpha=.2, double=True), rt, 48, close_top=False, close_bot=False)
    hd = node('head', rt, (0, 0, .85))
    lathe('head_m', [(0, 0), (.05, 0), (.05, .04), (0, .05)], (0, 0, 0), M_chrome(), hd, 24)
    fl = node('floss', rt, (0, 0, .9))
    torus('floss_m', .17, .07, (0, 0, 0), mat('KG_Floss', 0xf6a8d8, 0, .9, alpha=.7, ntex='carpet_gray_nrm.jpg', nstr=3), fl, 40, 16).scale = (1, 1, .6)
    cn = node('cone', rt, (.35, -.2, .84), (0, -.3, 0))
    lathe('cone_m', [(0, 0), (.012, .25), (0, .26)], (0, 0, 0), mat('KG_Paper', 0xf6f2e6, 0, .6), cn, 16)
    sculpt('candy', [E((0, 0, .32), 1, (.1, .1, .12)), E((.04, .03, .38), 1, (.07, .07, .08)), E((-.04, -.02, .26), 1, (.06, .06, .06))], cn, mat('KG_Candy', 0xa8d8f6, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=3), .01, uv=.05)
    D = 2.0
    clip(hd, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 20))], linear=True)
    clip(fl, 'spin', 'scale', [(0, (.3, .3, .5)), (D, (1, 1, 1))], linear=True)
    clip(fl, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 4))], linear=True)
    rest(1.6)

# ================================================================ 9. soft-serve machine
def soft_serve(rt):
    rbox('body', (.5, .55, .7), (0, 0, .35), M_steel(), rt, .02)
    rbox('head', (.5, .45, .25), (0, -.05, .82), M_steel(), rt, .02)
    for k in range(2): rbox(f'hopper_lid{k}', (.2, .2, .02), (-.12 + k * .24, .05, .96), M_steel(), rt, .008)
    for k, x in enumerate((-.12, 0, .12)):
        rbox(f'nozzle_block{k}', (.07, .1, .1), (x, -.3, .72), mat('KG_Block', 0xf2f2ee, 0, .3), rt, .015)
        rbox(f'lever{k}', (.02, .12, .02), (x, -.38, .8), mat('KG_Lever', 0xd81a1a if k == 1 else 0x3a3a3e, 0, .4), rt, .006, 2, (-.4, 0, 0))
    rbox('drip_tray', (.4, .12, .02), (0, -.33, .42), M_steel(), rt, .006)
    cn = node('cone', rt, (0, -.33, .48))
    lathe('cone_m', [(0, 0), (.035, .1), (0, .1)], (0, 0, 0), mat('KG_Cone', 0xd8a050, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=2), cn, 16).rotation_euler = (math.pi, 0, 0)
    sw = node('swirl', cn, (0, 0, .0))
    pts = [Vector((math.cos(t) * .03 * (1 - t / 20), math.sin(t) * .03 * (1 - t / 20), t * .004)) for t in [i * .25 for i in range(80)]]
    tube('swirl_m', pts, .014, mat('KG_IceCream', 0xfff6e8, 0, .5), sw, 10)
    sculpt('tip', [E((0, 0, .085), 1, (.008, .008, .02))], sw, mat('KG_IceCream', 0xfff6e8, 0, .5), .002, uv=.02)
    text_mesh('logo', 'KURO SOFT', .04, (0, -.276, .55), mat('KG_Logo', 0x1a6ad8, 0, .4), rt, .001)
    D = 2.0
    clip(sw, 'serve', 'scale', [(0, (1, 1, .01)), (1.4, (1, 1, 1)), (D, (1, 1, 1))], linear=True)
    clip(cn, 'serve', 'rotation_euler', [(0, (0, 0, 0)), (1.4, (0, 0, 8)), (D, (0, 0, 8))], linear=True)
    rest(1.6)

# ================================================================ 10. dish rack
def dish_rack(rt):
    rbox('drip_tray', (.5, .35, .02), (0, 0, .01), mat('KG_Tray', 0x8ac8b8, 0, .35), rt, .008)
    w = M_chrome()
    for k in range(12): stick(f'tine{k}', (-.22 + k * .04, -.05, .03), (-.22 + k * .04, -.05, .2), .003, w, rt, 4)
    for k in range(12): stick(f'tine_b{k}', (-.22 + k * .04, .1, .03), (-.22 + k * .04, .1, .2), .003, w, rt, 4)
    for z in (.03, .2):
        for y in (-.15, .15): stick(f'rail{z}{y}', (-.24, y, z), (.24, y, z), .004, w, rt, 6)
    for k in range(6):
        lathe(f'plate{k}', [(0, 0), (.1, .005), (.12, .015), (0, .012)], (-.18 + k * .07, .02, .13), mat('KG_Plate', 0xf6f6f2, 0, .2, coat=.6), rt, 32).rotation_euler = (0, math.pi / 2 - .15, 0)
    for k in range(3):
        lathe(f'glass{k}', [(0, 0), (.03, 0), (.035, .1), (.033, .1), (.028, .003), (0, .003)], (.3, -.1 + k * .08, .02), M_glass(), rt, 20, close_top=False).rotation_euler = (math.pi, 0, 0)
    lathe('utensil_cup', [(0, 0), (.04, 0), (.04, .12), (0, .12)], (-.3, .1, .02), mat('KG_Cup2', 0x8ac8b8, 0, .35), rt, 20, close_top=False)
    for k in range(4): stick(f'utensil{k}', (-.3 + (k - 1.5) * .012, .1, .05), (-.3 + (k - 1.5) * .03, .1 + (k % 2) * .02, .22), .004, M_satin(), rt, 6)
    drops = []
    for k in range(3):
        d = node(f'drip{k}', rt, (-.1 + k * .12, .02, .05))
        sphere(f'drop{k}', .005, (0, 0, 0), mat('KG_Drop', 0xc8eaff, 0, .02, transm=.8, alpha=.7), d, 8, 6, (1, 1, 1.4))
        drops.append(d)
    D = 1.0
    for k, d in enumerate(drops):
        x, y = d.location.x, d.location.y
        t0 = k * .3
        clip(d, 'drip', 'location', [(0, (x, y, .05)), (t0, (x, y, .05)), (t0 + .3, (x, y, .022)), (D, (x, y, .022))])
        clip(d, 'drip', 'scale', [(0, (1, 1, 1)), (t0 + .3, (1, 1, 1)), (t0 + .32, (.01, .01, .01)), (D, (.01, .01, .01))], linear=True)
    rest(.1)

# ================================================================ 11. spice carousel
def spice_carousel(rt):
    cr = node('carousel', rt, (0, 0, 0))
    lathe('base', [(0, 0), (.14, 0), (.14, .015), (0, .015)], (0, 0, 0), M_steel(), cr, 40)
    lathe('mid', [(0, 0), (.13, 0), (.13, .01), (0, .01)], (0, 0, .13), M_steel(), cr, 40)
    stick('post', (0, 0, 0), (0, 0, .3), .008, M_chrome(), cr, 8)
    torus('handle', .03, .006, (0, 0, .3), M_chrome(), cr, 20, 6, (math.pi / 2, 0, 0))
    spices = [0xc83a1a, 0x8a5a2a, 0x3a8a2a, 0xf2c21a, 0xd8a870, 0x5a3a24, 0xe86a1a, 0x2a5a1a]
    names = ['GOCHU', 'CUMIN', 'BASIL', 'CURRY', 'GINGR', 'PEPPR', 'PAPRK', 'THYME']
    for tier, z in enumerate((.015, .14)):
        for k in range(8):
            a = k * math.pi / 4 + tier * .4
            x, y = math.cos(a) * .1, math.sin(a) * .1
            lathe(f'jar{tier}{k}', [(0, 0), (.022, 0), (.022, .08), (0, .08)], (x, y, z), M_glass(), cr, 16)
            cyl(f'spice{tier}{k}', .02, .06, (x, y, z + .003), mat(f'KG_Spice{k}', spices[k], 0, .9, ntex='sand_nrm.jpg', nstr=2), cr, 16)
            cyl(f'cap{tier}{k}', .023, .02, (x, y, z + .08), mat('KG_Cap', 0xf6f6f2, 0, .4), cr, 16)
            rbox(f'label{tier}{k}', (.028, .002, .02), (x * 1.22, y * 1.22, z + .04), M_paper(), cr, .001, 1, (0, 0, a + math.pi / 2))
    D = 4.0
    clip(cr, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * math.pi))], linear=True)

# ================================================================ 12. cutting board & vegetables
def cutting_board(rt):
    bd = rbox('board', (.45, .3, .03), (0, 0, .015), mat('KG_Board', 0xd8a868, 0, .5, tex='wood_pine_col.jpg'), rt, .01); uv_box(bd, .5)
    cut = mat('KG_Carrot', 0xf28a1a, 0, .5)
    for k in range(6): cyl(f'slice{k}', .02, .006, (-.1 + k * .022, -.05, .03), cut, rt, 20)
    cr = node('carrot', rt, (.05, -.05, .05))
    cyl('carrot_body', .022, .14, (0, 0, 0), cut, cr, 20, r2=.008, rot=(0, math.pi / 2, 0))
    for k in range(4): stick(f'leaf{k}', (0, 0, 0), (-.04, (k - 1.5) * .01, .04 + k * .005), .003, mat('KG_Leaf', 0x3ac83a, 0, .6), cr, 4)
    sculpt('onion', [E((-.15, .08, .06), 1, (.04, .04, .035))], rt, mat('KG_Onion', 0xd8a86a, 0, .4, coat=.4), .004, uv=.05)
    sculpt('pepper', [E((.12, .09, .055), 1, (.03, .05, .025))], rt, mat('KG_Pepper', 0x3ac83a, 0, .3, coat=.6), .004, uv=.05)
    kn = node('knife', rt, (.15, -.05, .06))
    extrude_shape('blade', [(0, -.002), (.18, -.002), (.2, .03), (0, .04)], .002, M_satin(), kn).rotation_euler = (math.pi / 2, 0, 0)
    rbox('knife_handle', (.1, .022, .025), (-.05, 0, .02), M_blackmatte(), kn, .008)
    D = .8
    clip(kn, 'chop', 'location', [(i * .1, (.15 - .015 * (i // 2), -.05, .06 + (.05 if i % 2 == 0 else 0))) for i in range(9)], linear=True)
    clip(kn, 'chop', 'rotation_euler', [(i * .1, (0, (-.15 if i % 2 == 0 else 0), 0)) for i in range(9)], linear=True)

for _k in ('dishwasher', 'induction_pot', 'kimchi_fridge', 'range_hood', 'citrus_juicer', 'waffle_maker', 'popcorn_cart', 'cotton_candy', 'soft_serve', 'dish_rack',
           'spice_carousel', 'cutting_board'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('dishwasher', 'induction_pot', 'kimchi_fridge', 'range_hood', 'citrus_juicer', 'waffle_maker', 'popcorn_cart',
                                            'cotton_candy', 'soft_serve', 'dish_rack', 'spice_carousel', 'cutting_board')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
