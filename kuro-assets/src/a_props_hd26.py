"""Props HD batch 26 (outdoor seasons & leisure): flying kite with spool (tail flutters), wooden sled (slides), sandcastle (flag waves),
beach parasol set (canopy flaps), picnic set (basket lid opens), scarecrow (sways), marshmallow roast fire (flames flicker),
push lawn mower (blades spin, clippings fly), garden sprinkler (rotates, water arcs), pinwheel planter (pinwheels spin),
rain boots & puddle (splash), windsock (fills & flutters).  run: python3 a_props_hd26.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E
from a_props_hd5 import puffs
from a_props_hd6 import simple_wheel

def cloth(name, W, H, nx, ny, fn, m, parent):
    """grid sheet; fn(u, v) -> (x, y, z)"""
    verts, faces = [], []
    for j in range(ny + 1):
        for i in range(nx + 1): verts.append(fn(i / nx, j / ny))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    o = mesh_obj(name, verts, faces, m, parent, smooth=True); return o

# ================================================================ 1. kite
def hd_kite(rt):
    kt = node('kite', rt, (0, 0, 2.2), (.3, 0, .1))
    cols = [0xd81a3a, 0xf2c21a, 0x1a6ad8, 0x2ac86a]
    quads = [((0, 0, .45), (.3, 0, .1), (0, 0, .1)), ((0, 0, .45), (-.3, 0, .1), (0, 0, .1)), ((0, 0, -.45), (.3, 0, .1), (0, 0, .1)), ((0, 0, -.45), (-.3, 0, .1), (0, 0, .1))]
    for k, tri in enumerate(quads):
        o = mesh_obj(f'sail{k}', list(tri), [(0, 1, 2)], mat(f'KT_Sail{k}', cols[k], 0, .5, double=True), kt); o.data.polygons[0].use_smooth = False
    stick('spar_v', (0, -.005, .45), (0, -.005, -.45), .004, M_walnut(), kt, 6)
    stick('spar_h', (-.3, -.005, .1), (.3, -.005, .1), .004, M_walnut(), kt, 6)
    tl = node('tail', kt, (0, 0, -.45))
    segs = []
    prev = tl
    for k in range(8):
        sg = node(f'tail_seg{k}', prev, (0, 0, -.1 if k else 0))
        stick(f'tail_str{k}', (0, 0, 0), (0, 0, -.1), .002, mat('KT_String', 0xf6f6f2, 0, .6), sg, 4)
        rbox(f'bow{k}', (.06, .003, .025), (0, 0, -.05), mat(f'KT_Bow{k % 2}', [0xd81a3a, 0x1a6ad8][k % 2], 0, .5), sg, .004, 1, (0, 0, 0))
        segs.append(sg); prev = sg
    tube('line', [Vector((0, 0, 2.2)), Vector((.5, -.6, 1.4)), Vector((.9, -1.2, .7)), Vector((1.1, -1.5, .2))], .002, mat('KT_String', 0xf6f6f2, 0, .6), rt, 4)
    sp = node('spool', rt, (1.1, -1.5, .15))
    cyl('spool_core', .04, .12, (-.06, 0, 0), mat('KT_Spool', 0xd8a838, 0, .5), sp, 24, rot=(0, math.pi / 2, 0))
    for s in (-1, 1): cyl(f'spool_rim{s}', .07, .01, (s * .065 - .005, 0, 0), M_walnut(), sp, 24, rot=(0, math.pi / 2, 0))
    D = 2.0
    clip(kt, 'fly', 'rotation_euler', [(i * .25, (.3 + .06 * math.sin(i * 1.3), .12 * math.sin(i * .9), .1 + .1 * math.sin(i * .7))) for i in range(9)])
    clip(kt, 'fly', 'location', [(i * .25, (.05 * math.sin(i * .9), 0, 2.2 + .06 * math.sin(i * 1.2))) for i in range(9)])
    for k, sg in enumerate(segs):
        clip(sg, 'fly', 'rotation_euler', [(i * .25, (.25 * math.sin(i * 1.6 - k * .7), .3 * math.sin(i * 1.3 - k * .6), 0)) for i in range(9)])

# ================================================================ 2. sled
def sled(rt):
    sl = node('sled', rt, (0, 0, 0))
    wm = M_walnut()
    for s in (-1, 1):
        pts = [Vector((s * .18, -.45, .03))] + [Vector((s * .18, .45 - .5 * (1 - math.cos(a)) * 0, .03)) for a in [0]] + [Vector((s * .18, .45 + .08 * math.sin(a), .03 + .1 * (1 - math.cos(a)))) for a in [i * math.pi / 8 for i in range(1, 9)]]
        tube(f'runner{s}', pts, .012, mat('SL_Red', 0xc81a1a, .5, .35), sl, 8)
        for k in range(3): stick(f'post{s}{k}', (s * .18, -.3 + k * .3, .03), (s * .18, -.3 + k * .3, .12), .01, mat('SL_Red', 0xc81a1a, .5, .35), sl, 6)
    for k in range(6): rbox(f'slat{k}', (.42, .12, .018), (0, -.38 + k * .145, .13), wm, sl, .005, 2)
    for s in (-1, 1): rbox(f'rail{s}', (.03, .9, .03), (s * .19, 0, .155), wm, sl, .006)
    tube('rope', [Vector((-.12, .5, .16)), Vector((0, .75, .05)), Vector((.15, .9, .02)), Vector((.25, 1.1, .02)), Vector((.12, .52, .16))], .007, mat('SL_Rope', 0xd8c088, 0, .8), sl, 6)
    sn = mat('SL_Snow', 0xf6faff, 0, .6, ntex='sand_nrm.jpg', nstr=.6)
    sculpt('snow_bank', [E((x, y, 0), 1, (r, r * .8, r * .45)) for x, y, r in ((-.75, -.3, .35), (-.6, .3, .25), (.7, .5, .4), (.75, -.6, .3), (.0, 1.0, .3))], rt, sn, .02, uv=.2)
    sp = node('spray', sl, (0, -.5, .05))
    rs = random.Random(2)
    for k in range(14): sphere(f'snow{k}', rs.uniform(.008, .02), (rs.uniform(-.2, .2), -rs.uniform(0, .25), rs.uniform(0, .15)), sn, sp, 8, 6)
    D = 2.0
    clip(sl, 'slide', 'location', [(0, (0, -.6, 0)), (D, (0, .6, 0))])
    clip(sp, 'slide', 'scale', [(0, (.01, .01, .01)), (.2, (1, 1, 1)), (1.6, (1.3, 1.3, 1.3)), (D, (.01, .01, .01))])
    rest(1.0)

# ================================================================ 3. sandcastle
def sandcastle(rt):
    sm = mat('SC_Sand', 0xe0c088, 0, .95, ntex='sand_nrm.jpg', nstr=2)
    sculpt('base', [E((0, 0, .0), 1, (.5, .45, .08))], rt, sm, .015, uv=.2)
    for k, (x, y, r, h) in enumerate(((-.2, -.15, .09, .3), (.2, -.15, .09, .3), (-.2, .2, .09, .3), (.2, .2, .09, .3), (0, .02, .13, .45))):
        lathe(f'tower{k}', [(0, 0), (r, 0), (r * .9, h), (0, h)], (x, y, .02), sm, rt, 24)
        for j in range(6):
            a = j * math.pi / 3
            rbox(f'crenel{k}{j}', (.035, .03, .035), (x + math.cos(a) * r * .85, y + math.sin(a) * r * .85, .02 + h + .017), sm, rt, .006, 2, (0, 0, a))
    for (a, b) in (((-.2, -.15), (.2, -.15)), ((-.2, .2), (.2, .2)), ((-.2, -.15), (-.2, .2)), ((.2, -.15), (.2, .2))):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; L = math.hypot(b[0] - a[0], b[1] - a[1])
        rbox(f'wall{mx:.2f}{my:.2f}', (L if a[1] == b[1] else .05, .05 if a[1] == b[1] else L, .16), (mx, my, .1), sm, rt, .01)
    gate = extrude_shape('gate', [(-.04, 0), (.04, 0), (.04, .06)] + [(math.cos(t) * .04, .06 + math.sin(t) * .04) for t in [i * math.pi / 8 for i in range(9)]] + [(-.04, .06)], .06, mat('SC_Dark', 0x8a6a3a, 0, 1), rt)
    gate.location = (0, -.17, .02)
    for k in range(3): sphere(f'shell{k}', .02, (-.35 + k * .1, -.35, .03), mat('SC_Shell', 0xf6dcd0, 0, .3), rt, 12, 8, (1, .7, .4))
    lathe('bucket', [(0, 0), (.07, 0), (.09, .14), (.085, .14), (.066, .004), (0, .004)], (.45, -.25, 0), mat('SC_Bucket', 0xf28a1a, 0, .3, coat=.5), rt, 32)
    torus('bucket_handle', .09, .004, (.45, -.25, .14), mat('SC_Bucket', 0xf28a1a, 0, .3), rt, 24, 6, (math.pi / 2, 0, .3), arc=math.pi, a0=0)
    sh = node('shovel', rt, (.35, .2, .03), (0, -1.3, .5))
    stick('shovel_handle', (0, 0, 0), (0, 0, .22), .01, mat('SC_Blue', 0x1a6ad8, 0, .3), sh, 8)
    rbox('shovel_blade', (.07, .01, .08), (0, 0, -.04), mat('SC_Blue', 0x1a6ad8, 0, .3), sh, .008)
    stick('flag_pole', (0, .02, .47), (0, .02, .65), .004, M_walnut(), rt, 6)
    fl = node('flag', rt, (0, .02, .63))
    cloth('flag_m', .1, .06, 8, 3, lambda u, v: (u * .1, .01 * math.sin(u * 6), -v * .06), mat('SC_Flag', 0xd81a3a, 0, .5, double=True), fl)
    D = 1.0
    clip(fl, 'wave', 'rotation_euler', [(i * .125, (0, 0, .25 * math.sin(i * math.pi / 4))) for i in range(9)])
    clip(fl, 'wave', 'scale', [(i * .125, (1, 1 + .6 * math.sin(i * math.pi / 2), 1)) for i in range(9)])

# ================================================================ 4. beach parasol set
def beach_parasol(rt):
    pz = node('parasol', rt, (0, 0, 0), (.15, 0, 0))
    stick('pole', (0, 0, -.2), (0, 0, 2.0), .02, M_satin(), pz, 10)
    can = node('canopy', pz, (0, 0, 1.9))
    N = 16
    for k in range(N):
        a0, a1 = k * 2 * math.pi / N, (k + 1) * 2 * math.pi / N
        R = 1.0; dz = -.3
        verts = [(0, 0, .12)] + [(math.cos(a0) * R * t, math.sin(a0) * R * t, .12 + dz * t * t) for t in (.5, 1)] + [(math.cos(a1) * R * t, math.sin(a1) * R * t, .12 + dz * t * t) for t in (.5, 1)]
        o = mesh_obj(f'panel{k}', verts, [(0, 1, 3), (1, 2, 4, 3)], mat(f'BP_Panel{k % 2}', [0xf6f6f6, 0x1a8ad8][k % 2], 0, .6, double=True), can, smooth=True)
        stick(f'rib{k}', (0, 0, .1), (math.cos(a0) * .98, math.sin(a0) * .98, .12 - .29), .004, M_satin(), can)
    sphere('finial', .03, (0, 0, .15), M_satin(), can, 12, 8)
    for s in (-1, 1):
        ch = node(f'chair{s}', rt, (s * .55, -.6, 0), (0, 0, s * .2))
        for side in (-1, 1):
            stick(f'ch_leg_a{s}{side}', (side * .25, -.5, 0), (side * .25, .25, .35), .012, M_satin(), ch, 6)
            stick(f'ch_leg_b{s}{side}', (side * .25, .3, 0), (side * .25, -.1, .25), .012, M_satin(), ch, 6)
        cloth(f'ch_fabric{s}', .5, 1.0, 4, 10, lambda u, v: ((u - .5) * .5, -.5 + v * .75, v * .35 - .06 * math.sin(v * math.pi) + .02), mat(f'BP_Chair{s}', [0xf28a1a, 0x2ac86a][s > 0], 0, .7, double=True), ch)
    rbox('cooler', (.4, .26, .28), (.25, .4, .14), mat('BP_Cooler', 0x1a6ad8, 0, .3, coat=.5), rt, .03)
    rbox('cooler_lid', (.42, .28, .05), (.25, .4, .3), mat('BP_Lid', 0xf6f6f6, 0, .3, coat=.5), rt, .02)
    rbox('towel', (.7, 1.3, .01), (-.4, .5, .005), mat('BP_Towel', 0xd81a5a, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=2), rt, .004, 2, (0, 0, .2))
    for k in range(4): rbox(f'towel_stripe{k}', (.7, .08, .0105), (-.4 - math.sin(.2) * (-.45 + k * .3), .5 + math.cos(.2) * (-.45 + k * .3), .006), mat('BP_TowelS', 0xffffff, 0, .9), rt, .002, 1, (0, 0, .2))
    D = 2.0
    clip(can, 'flap', 'rotation_euler', [(i * .25, (.03 * math.sin(i * 2.1), .03 * math.cos(i * 1.7), .02 * math.sin(i))) for i in range(9)])

# ================================================================ 5. picnic set
def picnic_set(rt):
    def check(im, d):
        W, H = im.size; c = 64
        for i in range(0, W, c):
            for j in range(0, H, c):
                if (i // c + j // c) % 2 == 0: d.rectangle([i, j, i + c, j + c], fill=(200, 40, 50))
        for i in range(0, W, c): d.rectangle([i + 28, 0, i + 36, H], fill=(240, 180, 190))
    from a_props_hd3 import _tex
    bl = mat('PC_Blanket', 0xffffff, 0, .9, tex=_tex('hd_gingham.jpg', (512, 512), check), ntex='fabric_gray_nrm.jpg')
    o = cloth('blanket', 1.6, 1.6, 16, 16, lambda u, v: ((u - .5) * 1.6, (v - .5) * 1.6, .005 + .015 * math.sin(u * 9) * math.sin(v * 7)), bl, rt)
    uv_box(o, .6)
    bk = node('basket', rt, (-.35, .3, 0))
    wk = mat('PC_Wicker', 0xc89a58, 0, .8, ntex='carpet_gray_nrm.jpg', nstr=3)
    rbox('basket_m', (.45, .3, .22), (0, 0, .11), wk, bk, .03)
    lid = node('lid', bk, (0, .15, .22))
    rbox('lid_m', (.46, .31, .03), (0, -.155, .015), wk, lid, .02)
    tube('handle', [Vector((-.15, 0, .22)), Vector((-.1, 0, .38)), Vector((.1, 0, .38)), Vector((.15, 0, .22))], .012, wk, bk, 8)
    for k in range(2): rbox(f'sandwich{k}', (.12, .12, .04), (.3 + k * .14, -.1, .02), mat('PC_Bread', 0xe8c890, 0, .7, ntex='sand_nrm.jpg'), rt, .01, 2, (0, 0, .4 * k))
    for k in range(2): rbox(f'lettuce{k}', (.125, .125, .008), (.3 + k * .14, -.1, .02), mat('PC_Lettuce', 0x5ac83a, 0, .6), rt, .004, 1, (0, 0, .4 * k + .1))
    lathe('thermos', [(0, 0), (.04, 0), (.042, .25), (.03, .28), (0, .28)], (.4, .35, 0), mat('PC_Thermos', 0xd81a1a, .6, .3), rt, 24)
    for k in range(3): sphere(f'apple{k}', .035, (-.05 + k * .07, -.35, .035), mat('PC_Apple', [0xc81a1a, 0x8ac83a, 0xc81a1a][k], 0, .3, coat=.5), rt, 16, 12)
    lathe('plate', [(0, 0), (.1, 0), (.12, .015), (0, .015)], (.05, .1, .005), mat('PC_Plate', 0xf6f6f6, 0, .3), rt, 32)
    for k in range(6): sphere(f'grape{k}', .012, (.05 + (k % 3 - 1) * .022, .1 + (k // 3) * .02, .03), mat('PC_Grape', 0x6a2a8a, 0, .25, coat=.6), rt, 10, 8)
    D = 2.0
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.0, (1.8, 0, 0)), (D, (1.8, 0, 0))])
    rest(1.5)

# ================================================================ 6. scarecrow
def scarecrow(rt):
    sc = node('scarecrow', rt, (0, 0, 0))
    wd = M_walnut()
    stick('post', (0, 0, 0), (0, 0, 1.7), .035, wd, sc, 10)
    stick('arm_bar', (-.7, 0, 1.3), (.7, 0, 1.3), .025, wd, sc, 10)
    shirt = mat('SC_Shirt', 0x3a6ad8, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=2.5)
    sculpt('shirt_m', [E((0, 0, 1.15), 1, (.2, .14, .25)), E((-.4, 0, 1.28), 1, (.3, .09, .09)), E((.4, 0, 1.28), 1, (.3, .09, .09))], sc, shirt, .012, uv=.15)
    rnd = random.Random(1)
    straw = mat('SC_Straw', 0xe8c858, 0, .9)
    for s in (-1, 1):
        for k in range(7): stick(f'arm_straw{s}{k}', (s * .7, 0, 1.28), (s * (.82 + rnd.uniform(0, .06)), rnd.uniform(-.05, .05), 1.28 + rnd.uniform(-.08, .08)), .006, straw, sc, 3)
    for k in range(10): stick(f'waist_straw{k}', (math.cos(k * .63) * .14, math.sin(k * .63) * .1, .92), (math.cos(k * .63) * .2, math.sin(k * .63) * .14, .78 + rnd.uniform(-.04, .04)), .006, straw, sc, 3)
    hd = node('head', sc, (0, 0, 1.6))
    sculpt('sack', [E((0, 0, 0), 1, (.14, .13, .15)), E((0, 0, -.14), 1, (.06, .06, .04))], hd, mat('SC_Sack', 0xd8c090, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=2), .008, uv=.1)
    for s in (-1, 1):
        cyl(f'eye{s}', .022, .01, (s * .05, -.125, .03), M_blackmatte(), hd, 16, rot=(math.pi / 2, 0, 0))
        for k in range(2): stick(f'stitch{s}{k}', (s * .07 + k * .02 * s - .02 * s, -.13, -.04), (s * .07 + k * .02 * s - .01 * s, -.135, -.065), .003, M_blackmatte(), hd, 3)
    tube('smile', [Vector((math.sin(t) * .07, -.135 + abs(math.sin(t)) * .02, -.05 - math.cos(t) * .015)) for t in [-1 + i * .25 for i in range(9)]], .003, M_blackmatte(), hd, 4)
    lathe('hat_crown', [(0, 0), (.13, 0), (.11, .12), (0, .13)], (0, 0, .1), mat('SC_Hat', 0xc89a48, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=2), hd, 32)
    cyl('hat_brim', .26, .012, (0, 0, .1), mat('SC_Hat', 0xc89a48, 0, .9), hd, 40)
    cyl('hat_band', .123, .03, (0, 0, .11), mat('SC_HatBand', 0xd81a1a, 0, .6), hd, 32)
    crow = node('crow', sc, (.6, 0, 1.35))
    sculpt('crow_m', [E((0, 0, .05), 1, (.06, .04, .045)), E((.05, 0, .1), 1, (.03, .03, .03)), E((-.07, 0, .05), 1, (.05, .015, .02), (0, .3, 0))], crow, mat('SC_Crow', 0x141418, 0, .4), .004, uv=.05)
    sculpt('crow_beak', [E((.085, 0, .1), 1, (.02, .006, .006))], crow, mat('SC_Beak', 0x3a3a3a, 0, .4), .002, uv=.03)
    D = 3.0
    clip(sc, 'sway', 'rotation_euler', [(i * .375, (.03 * math.sin(i * .8), .04 * math.sin(i * .6), 0)) for i in range(9)])
    clip(hd, 'sway', 'rotation_euler', [(i * .375, (0, .1 * math.sin(i * .8 + 1), .15 * math.sin(i * .5))) for i in range(9)])
    clip(crow, 'sway', 'rotation_euler', [(i * .375, (0, (.4 if i in (2, 3, 6) else 0), 0)) for i in range(9)])

# ================================================================ 7. marshmallow roast
def marshmallow_roast(rt):
    for k in range(10):
        a = k * .628
        sphere(f'ring_stone{k}', .08, (math.cos(a) * .35, math.sin(a) * .35, .04), mat('MR_Stone', 0x7a7a74, 0, .9, ntex='concrete_nrm.jpg', nstr=2), rt, 12, 8, (1.2, 1, .7))
    for k in range(5):
        a = k * 1.2566
        stick(f'log{k}', (math.cos(a) * .25, math.sin(a) * .25, .02), (math.cos(a) * .03, math.sin(a) * .03, .2), .03, mat('MR_Log', 0x5a3a1a, 0, .9, ntex='leather_brown_nrm.jpg', nstr=2), rt, 8)
    sphere('embers', .18, (0, 0, .02), M_glow('MR_Ember', 0xff5a0a, 3), rt, 16, 8, (1, 1, .25))
    flames = []
    rf = random.Random(5)
    tongues = [(0, 0, .13, .42, 0xff7a1a, 6)] + [(math.cos(k * 1.26) * .09, math.sin(k * 1.26) * .09, .07, .26 + rf.uniform(0, .1), 0xff9a1a, 7) for k in range(5)] + [(0, 0, .06, .3, 0xffd84a, 10)]
    for k, (x, y, r, h, c, s_) in enumerate(tongues):
        f = node(f'flame{k}', rt, (x, y, .05))
        lathe(f'flame_m{k}', [(0, 0), (r, .04), (r * .85, h * .35), (r * .35, h * .75), (0, h)], (0, 0, 0), mat(f'MR_Flame{k}', c, 0, .5, emit=c, emit_s=s_, alpha=.75), f, 16)
        flames.append(f)
    sticks = []
    for s in (-1, 1):
        st = node(f'stick{s}', rt, (s * .6, -.35, .25), (0, 0, s * .5))
        stick(f'stick_m{s}', (0, 0, 0), (-s * .55, .2, .15), .007, mat('MR_Twig', 0x8a6a3a, 0, .8), st, 6)
        cyl(f'mallow{s}', .02, .035, (-s * .56, .2, .14), mat('MR_Mallow', 0xf6f0e8, 0, .6), st, 16, rot=(0, math.pi / 2, 0))
        cyl(f'mallow_toast{s}', .0205, .015, (-s * .565, .2, .14), mat('MR_Toast', 0xc8883a, 0, .6), st, 16, rot=(0, math.pi / 2, 0))
        sticks.append(st)
    D = 1.0
    for k, f in enumerate(flames):
        clip(f, 'flicker', 'scale', [(i * .1, (1 + .12 * math.sin(i * 2.3 + k), 1 + .12 * math.cos(i * 1.9 + k), 1 + .25 * math.sin(i * 3.1 + k * 2))) for i in range(11)])
        clip(f, 'flicker', 'rotation_euler', [(i * .1, (.08 * math.sin(i * 2.7 + k), .08 * math.cos(i * 2.1 + k), 0)) for i in range(11)])
    puffs(rt, (0, 0, .6), 5, 2.0, .9, .05, 'smoke', 0, .1)

# ================================================================ 8. lawn mower
def lawn_mower(rt):
    gm = mat('LM_Green', 0x2a8a3a, .3, .35, coat=.5)
    rbox('deck', (.5, .55, .12), (0, 0, .14), gm, rt, .04, 3)
    lathe('engine', [(0, 0), (.12, 0), (.12, .14), (.08, .18), (0, .18)], (0, .02, .2), M_blackmatte(), rt, 24)
    cyl('fuel_cap', .03, .025, (.06, .02, .38), mat('LM_Red', 0xd81a1a, 0, .4), rt, 16)
    for (x, y) in ((-.26, -.22), (.26, -.22), (-.26, .22), (.26, .22)):
        w = node(f'wheel{x}{y}', rt, (x, y, .09))
        cyl(f'tire{x}{y}', .09, .05, (-.025, 0, 0), M_rubber(), w, 24, rot=(0, math.pi / 2, 0))
        cyl(f'hub{x}{y}', .04, .052, (-.026, 0, 0), mat('LM_Hub', 0xf2c21a, 0, .4), w, 16, rot=(0, math.pi / 2, 0))
    for s in (-1, 1): stick(f'handle{s}', (s * .2, .25, .2), (s * .22, .8, .95), .015, M_satin(), rt, 8)
    stick('handle_bar', (-.22, .8, .95), (.22, .8, .95), .016, M_rubber(), rt, 10)
    rbox('bag', (.35, .4, .3), (0, .45, .28), mat('LM_Bag', 0x3a3a3e, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=2), rt, .06, 3, (.3, 0, 0))
    bl = node('blade', rt, (0, 0, .07))
    rbox('blade_m', (.44, .05, .006), (0, 0, 0), M_satin(), bl, .002)
    cl = node('clippings', rt, (.3, -.05, .08))
    rnd = random.Random(3)
    for k in range(16): rbox(f'clip{k}', (.025, .003, .002), (rnd.uniform(0, .3), rnd.uniform(-.1, .1), rnd.uniform(0, .15)), mat('LM_Grass', 0x4ac83a, 0, .6), cl, .0008, 1, (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3)))
    sculpt('lawn', [E((0, -.3, -.01), 1, (.8, .7, .015))], rt, mat('LM_Lawn', 0x3a9a2a, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=3), .03, uv=.3)
    D = 1.0
    clip(bl, 'mow', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 12 * math.pi))], linear=True)
    clip(cl, 'mow', 'location', [(0, (.3, -.05, .08)), (D, (.45, -.05, .12))], linear=True)
    clip(cl, 'mow', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, .6))], linear=True)

# ================================================================ 9. garden sprinkler
def sprinkler(rt):
    lathe('base', [(0, 0), (.08, 0), (.07, .03), (.02, .05), (0, .05)], (0, 0, 0), mat('SP_Base', 0x2a8a3a, 0, .4), rt, 32)
    hd = node('head', rt, (0, 0, .05))
    stick('riser', (0, 0, 0), (0, 0, .12), .01, M_satin(), hd, 8)
    for s in (-1, 1):
        tube(f'arm{s}', [Vector((0, 0, .12)), Vector((s * .1, 0, .13)), Vector((s * .15, s * .03, .12))], .006, M_satin(), hd, 8)
        cyl(f'nozzle{s}', .008, .02, (s * .15, s * .03, .11), M_brass(), hd, 8)
        arc = node(f'water{s}', hd, (s * .15, s * .03, .12))
        pts = [Vector((s * .4 * t, .15 * t * s, .35 * t - .4 * t * t)) for t in [i / 10 for i in range(11)]]
        for k, p in enumerate(pts[1:]):
            sphere(f'drop{s}{k}', .012 + k * .002, p, mat('SP_Water', 0xa8e0ff, 0, .05, transm=.6, alpha=.6), arc, 8, 6)
    tube('hose', [Vector((.06, 0, .02)), Vector((.3, .1, .02)), Vector((.6, -.1, .02)), Vector((.9, .2, .02))], .015, mat('SP_Hose', 0x2ac86a, 0, .4, coat=.5), rt, 8)
    sculpt('lawn', [E((0, 0, -.01), 1, (.9, .9, .015))], rt, mat('SP_Lawn', 0x3a9a2a, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=3), .03, uv=.3)
    D = 2.0
    clip(hd, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * math.pi))], linear=True)

# ================================================================ 10. pinwheel planter
def pinwheel_planter(rt):
    rbox('planter', (.8, .25, .2), (0, 0, .1), mat('PW_Planter', 0xc8783a, 0, .8, ntex='concrete_nrm.jpg'), rt, .02)
    rbox('soil', (.76, .21, .02), (0, 0, .195), mat('PW_Soil', 0x3a2a1a, 0, 1), rt, .005)
    cols = [(0xd81a3a, 0xf2c21a), (0x1a6ad8, 0x2ac86a), (0xf28a1a, 0xc83ad8), (0xf2c21a, 0x1a6ad8)]
    wheels = []
    for k, (c1, c2) in enumerate(cols):
        x = -.3 + k * .2; h = .45 + (k % 2) * .15
        stick(f'stick{k}', (x, 0, .2), (x, 0, h), .005, M_walnut(), rt, 6)
        w = node(f'pinwheel{k}', rt, (x, -.012, h))
        for b in range(4):
            a = b * math.pi / 2
            verts = [(0, 0, 0), (math.cos(a) * .09, 0, math.sin(a) * .09), (math.cos(a + .7) * .1, -.025, math.sin(a + .7) * .1)]
            o = mesh_obj(f'blade{k}{b}', verts, [(0, 1, 2)], mat(f'PW_Blade{k}{b % 2}', [c1, c2][b % 2], 0, .4, double=True), w)
        sphere(f'pin{k}', .008, (0, -.02, 0), M_satin(), w, 8, 6)
        wheels.append(w)
    for k in range(5): sculpt(f'flower{k}', [E((-.35 + k * .17, .05, .22), 1, (.025, .025, .015))], rt, mat(f'PW_Flower{k % 3}', [0xf6f2a0, 0xf28ac8, 0xffffff][k % 3], 0, .5), .004, uv=.05)
    D = 1.0
    for k, w in enumerate(wheels):
        clip(w, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, (2 + k * .5) * math.pi, 0))], linear=True)

# ================================================================ 11. rain boots & puddle
def rain_boots(rt):
    bm_ = mat('RB_Yellow', 0xf6d21a, 0, .25, coat=.8)
    for s, (x, y, rz) in enumerate(((-.12, .05, .1), (.1, -.05, -.15))):
        b = node(f'boot{s}', rt, (x, y, 0), (0, 0, rz))
        lathe(f'shaft{s}', [(0, .06), (.055, .06), (.058, .32), (.062, .34), (.0, .34)], (0, .04, 0), bm_, b, 32, close_top=False)
        sculpt(f'foot{s}', [E((0, -.03, .04), 1, (.05, .11, .04)), E((0, .04, .06), 1, (.055, .06, .05))], b, bm_, .004, uv=.05)
        rbox(f'sole{s}', (.1, .22, .015), (0, -.02, .007), M_rubber(), b, .01, 2)
        torus(f'rim{s}', .06, .006, (0, .04, .34), M_rubber(), b, 32, 8)
    pd = node('puddle', rt, (.4, -.3, .002))
    pts = [(math.cos(a) * (.3 + .05 * math.sin(a * 4)), math.sin(a) * (.22 + .04 * math.cos(a * 3))) for a in [i * .26 for i in range(24)]]
    mesh_obj('puddle_m', [(x, y, 0) for x, y in pts], [tuple(range(24))], mat('RB_Water', 0x6a8aa8, .2, .02, coat=1), pd)
    rings = []
    for k in range(3):
        r = torus(f'ripple{k}', .05 + k * .05, .003, (0, 0, .002), mat('RB_Ripple', 0xffffff, 0, .05, alpha=.5), pd, 40, 4); rings.append(r)
    sp = node('splash', pd, (0, 0, 0))
    for k in range(10):
        a = k * .628
        sphere(f'splash{k}', .015, (math.cos(a) * .1, math.sin(a) * .1, .05 + (k % 3) * .03), mat('RB_Drop', 0xc8e8ff, 0, .05, transm=.7, alpha=.7), sp, 8, 6, (1, 1, 1.6))
    D = 1.5
    for k, r in enumerate(rings): clip(r, 'splash', 'scale', [(0, (.2, .2, 1)), (D, (1.2 + k * .4, 1.2 + k * .4, 1))], linear=True)
    clip(sp, 'splash', 'scale', [(0, (.3, .3, .3)), (.3, (1.4, 1.4, 1.6)), (.7, (2, 2, .1)), (.8, (.01, .01, .01)), (D, (.01, .01, .01))])
    rest(.3)

# ================================================================ 12. windsock
def windsock(rt):
    stick('mast', (0, 0, 0), (0, 0, 2.2), .03, mat('WS_Mast', 0xf6f6f6, .4, .4), rt, 12)
    for k in range(6): cyl(f'mast_band{k}', .031, .18, (0, 0, .2 + k * .36), mat('WS_MastR', 0xd81a1a, .3, .4), rt, 12)
    sw = node('sock', rt, (0, 0, 2.1))
    torus('hoop', .12, .008, (.05, 0, 0), M_satin(), sw, 32, 8, (0, math.pi / 2, 0))
    stick('swivel', (0, 0, 0), (.05, 0, 0), .01, M_satin(), sw, 8)
    segs = []
    prev = sw; off = .05
    for k in range(5):
        sg = node(f'seg{k}', prev, (off, 0, 0))
        r0 = .12 - k * .015; r1 = .12 - (k + 1) * .015
        lathe(f'sock_seg{k}', [(r0, 0), (r1, .2)], (0, 0, 0), mat(f'WS_Sock{k % 2}', [0xf28a1a, 0xf6f6f6][k % 2], 0, .7, double=True), sg, 24, close_top=False, close_bot=False).rotation_euler = (0, math.pi / 2, 0)
        segs.append(sg); prev = sg; off = .2
    D = 2.0
    clip(sw, 'blow', 'rotation_euler', [(i * .25, (0, 0, .25 * math.sin(i * .8))) for i in range(9)])
    for k, sg in enumerate(segs):
        clip(sg, 'blow', 'rotation_euler', [(i * .25, (0, .05 + .06 * k + .05 * math.sin(i * 1.7 - k), .1 * math.sin(i * 1.4 - k * .8))) for i in range(9)])

for _k in ('hd_kite', 'sled', 'sandcastle', 'beach_parasol', 'picnic_set', 'scarecrow', 'marshmallow_roast', 'lawn_mower', 'sprinkler', 'pinwheel_planter',
           'rain_boots', 'windsock'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('hd_kite', 'sled', 'sandcastle', 'beach_parasol', 'picnic_set', 'scarecrow', 'marshmallow_roast', 'lawn_mower',
                                            'sprinkler', 'pinwheel_planter', 'rain_boots', 'windsock')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
