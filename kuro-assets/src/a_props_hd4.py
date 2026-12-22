"""Props HD batch 4 (tools & sports & drama): toolbox set (open), cordless drill (drill: chuck spins, trigger), knife block,
golf bag + clubs, baseball set (bat, glove, ball), tennis set (racket, balls, can), fishing rod (reel: handle spins, bobber),
camping lantern (flicker), surfboard + fins, fire axe in glass cabinet (open), katana on stand (draw), snow globe (shake).
run: python3 a_props_hd4.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Euler, Matrix
from a_props_hd1 import (node, stick, rbox, knurl, taper_box, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass,
                         M_blackgloss, M_blackmatte, M_rubber, M_glass, M_crystal, M_leather, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E, spin_keys

def M_steel(): return mat('H4_Steel', 0xc9cdd3, 1, .22, rtex='brushed_rgh.jpg')
def M_red(): return mat('H4_Red', 0xc8161e, .2, .3, coat=.6)

def plate(name, pts, depth, m, parent, loc=(0, 0, 0), rot=(0, 0, 0), bev=0.0):
    o = extrude_shape(name, pts, depth, m, parent, bev=bev); o.location = loc; o.rotation_euler = rot; return o

# ---------------------------------------------------------------- hand tools (reused)
def hammer(name, parent, loc, rot):
    h = node(name, parent, loc, rot)
    lathe(name + '_grip', [(0, 0), (.014, 0), (.016, .02), (.015, .1), (.013, .13), (.012, .2), (0, .2)], (0, 0, 0), mat('H4_GripRed', 0xc8161e, 0, .7, ntex='leather_black_nrm.jpg', nstr=.6), h, 24).scale = (1, .75, 1)
    stick(name + '_shaft', (0, 0, .19), (0, 0, .3), .011, M_steel(), h, 16)
    hd = node(name + '_head', h, (0, 0, .3))
    cyl(name + '_face', .016, .05, (.0, 0, 0), M_steel(), hd, 24, rot=(0, math.pi / 2, 0), bev=.002)
    cl = [(0, -.012), (.04, -.008), (.075, -.02), (.08, -.012), (.04, .01), (0, .012)]
    plate(name + '_claw', cl, .02, M_steel(), hd, (0, 0, 0), (0, 0, math.pi), .002)
    return h

def wrench(name, parent, loc, rot, L=.2):
    w = node(name, parent, loc, rot)
    rbox(name + '_bar', (L * .7, .018, .006), (0, 0, 0), M_steel(), w, .002)
    jaw = [(0, -.016), (.02, -.02), (.03, -.01), (.018, -.006), (.018, .006), (.03, .01), (.02, .02), (0, .016)]
    o = extrude_shape(name + '_jaw', jaw, .006, M_steel(), w, bev=.001); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (L * .35, 0, 0)
    torus(name + '_ring', .014, .004, (-L * .38, 0, 0), M_steel(), w, 32, 8)
    return w

def screwdriver(name, parent, loc, rot, col=0xf2c21a):
    s = node(name, parent, loc, rot)
    lathe(name + '_handle', [(0, 0), (.011, 0), (.014, .02), (.014, .07), (.012, .09), (.006, .095), (0, .095)], (0, 0, 0), mat(f'H4_Handle{col}', col, 0, .3, transm=.5, ior=1.45), s, 6, smooth=False)
    stick(name + '_shaft', (0, 0, .095), (0, 0, .2), .003, M_steel(), s, 10)
    box(name + '_tip', (.006, .001, .01), (0, 0, .2), M_steel(), s)
    return s

# ================================================================ 1. toolbox set
def toolbox_set(rt):
    red = M_red(); blk = M_blackmatte()
    W, Dp, H = .46, .22, .2
    shell = MB()
    shell.box((W, Dp, .006), (0, 0, .003), 0)
    for sx in (-1, 1): shell.box((.006, Dp, H), (sx * (W / 2 - .003), 0, H / 2), 0)
    for sy in (-1, 1): shell.box((W, .006, H), (0, sy * (Dp / 2 - .003), H / 2), 0)
    shell.done('box', [red], rt, uv=.3, bev=.002)
    for sx in (-1, 1):
        rbox(f'latch{sx}', (.04, .01, .03), (sx * .15, -Dp / 2 - .004, H - .01), M_chrome(), rt, .003)
        rbox(f'side_handle{sx}', (.01, .06, .02), (sx * (W / 2 + .005), 0, H * .8), blk, rt, .004)
    # cantilever trays that lift with the lid
    lid = node('lid', rt, (0, Dp / 2, H))
    lm = MB(); lm.box((W, Dp, .006), (0, -Dp / 2, .04), 0)
    for sx in (-1, 1): lm.box((.006, Dp, .04), (sx * (W / 2 - .003), -Dp / 2, .02), 0)
    for sy in (-1, 1): lm.box((W, .006, .04), (0, -Dp / 2 + sy * (Dp / 2 - .003), .02), 0)
    lm.done('lid_shell', [red], lid, uv=.3, bev=.002)
    stick('handle', (-.12, -Dp / 2, .06), (.12, -Dp / 2, .06), .012, blk, lid, 16)
    for sx in (-1, 1): stick(f'handle_post{sx}', (sx * .12, -Dp / 2, .043), (sx * .12, -Dp / 2, .06), .008, blk, lid, 10)
    tray = node('tray', rt, (0, 0, H - .045))
    tm = MB(); tm.box((W - .02, Dp - .02, .004), (0, 0, 0), 0)
    for sx in (-1, 1): tm.box((.004, Dp - .02, .04), (sx * (W / 2 - .012), 0, .02), 0)
    for sy in (-1, 1): tm.box((W - .02, .004, .04), (0, sy * (Dp / 2 - .012), .02), 0)
    for x in (-.08, .08): tm.box((.004, Dp - .02, .03), (x, 0, .015), 0)
    tm.done('tray_mesh', [mat('H4_TrayGrey', 0x3a3d42, .2, .5)], tray, uv=.3)
    rnd = random.Random(3)
    for k in range(14):
        x = rnd.choice((-.16, 0, .16)) + rnd.uniform(-.05, .05); y = rnd.uniform(-.07, .07)
        sphere(f'bolt{k}', .006, (x, y, .006), M_satin(), tray, 12, 8, (1, 1, .6)) if k % 2 else cyl(f'nut{k}', .007, .005, (x, y, .003), M_satin(), tray, 6)
    hammer('hammer', rt, (-.08, -.03, .03), (0, math.pi / 2, .1))
    wrench('wrench_a', rt, (.1, .03, .03), (0, 0, .2))
    wrench('wrench_b', rt, (.1, .05, .04), (0, 0, -.15), .16)
    screwdriver('screwdriver_y', rt, (-.02, .05, .03), (0, math.pi / 2, .05))
    screwdriver('screwdriver_r', rt, (-.04, .07, .045), (0, math.pi / 2, -.08), 0xd8282a)
    # tape measure
    tp = node('tape', rt, (.17, -.06, .035))
    rbox('tape_body', (.07, .03, .07), (0, 0, 0), mat('H4_Yellow', 0xf2c21a, 0, .4), tp, .012, 3)
    rbox('tape_blade', (.05, .02, .002), (.055, 0, -.03), mat('H4_TapeBlade', 0xf6e06a, .3, .3), tp, .0005, 1)
    D = 2.0
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.2, (-1.9, 0, 0)), (D, (-1.9, 0, 0))])
    clip(tray, 'open', 'location', [(0, (0, 0, H - .045)), (.8, (0, 0, H - .045)), (1.6, (0, -.12, H + .03)), (D, (0, -.12, H + .03))])

# ================================================================ 2. cordless drill
def cordless_drill(rt):
    body_m = mat('CD_Body', 0x1f7a3a, .1, .35, coat=.4)   # green power-tool body
    blk = mat('CD_Black', 0x18191b, 0, .7, ntex='leather_black_nrm.jpg', nstr=.4)
    sculpt('housing', [E((0, -.02, .2), 1, (.04, .1, .045)), E((0, .06, .19), 1, (.042, .045, .05)), E((0, .045, .12), 1, (.03, .03, .08)), E((0, .04, .06), 1, (.035, .045, .03))], rt, body_m, .003, uv=.1)
    sculpt('grip_rubber', [E((0, .052, .12), 1, (.032, .028, .06))], rt, blk, .003, uv=.1)
    rbox('battery', (.08, .12, .055), (0, .035, .03), blk, rt, .012, 3)
    rbox('battery_latch', (.03, .02, .01), (0, -.02, .052), mat('CD_Red', 0xc8161e, 0, .4), rt, .003)
    for i in range(4): rbox(f'led{i}', (.006, .003, .003), (-.012 + i * .008, -.026, .03), M_glow(f'CD_LED{i}', 0x40ff70, 1.5 if i < 3 else 0), rt, .001)
    for i in range(8): box(f'vent{i}', (.002, .02, .006), (.042, .07, .17 + i * .008), mat('CD_Vent', 0x050505, 0, .9), rt)
    tr = node('trigger', rt, (0, -.006, .14))
    rbox('trigger_mesh', (.016, .02, .035), (0, 0, 0), blk, tr, .006)
    cyl('fwd_rev', .006, .05, (-.025, .0, .165), M_satin(), rt, 12, rot=(0, math.pi / 2, 0))
    ch = node('chuck', rt, (0, -.12, .2), (math.pi / 2, 0, 0))
    lathe('chuck_mesh', [(.02, 0), (.022, .01), (.02, .045), (.012, .055), (.006, .058)], (0, 0, 0), blk, ch, 32, close_top=False)
    for i in range(16):
        a = 2 * math.pi * i / 16
        box(f'chuck_rib{i}', (.003, .003, .03), (math.cos(a) * .022, math.sin(a) * .022, .022), blk, ch, rot=(0, 0, a))
    lathe('clutch_ring', [(.03, -.015), (.031, -.012), (.031, 0), (.03, .002)], (0, 0, 0), mat('CD_Ring', 0x2a2b2e, 0, .5), ch, 32, close_top=False, close_bot=False)
    # twist drill bit: helix of tiny boxes along a shaft
    bit = node('bit', ch, (0, 0, .058))
    stick('bit_shank', (0, 0, 0), (0, 0, .03), .003, M_satin(), bit, 12)
    for i in range(60):
        t = i / 59; a = t * 6 * math.pi
        for s in (0, math.pi):
            box(f'flute{i}{s}', (.0045, .0012, .0025), (math.cos(a + s) * .0015, math.sin(a + s) * .0015, .03 + t * .07), mat('H4_BitBlack', 0x2a2a2e, .9, .35), bit, rot=(0, 0, a + s))
    lathe('bit_tip', [(.0032, .1), (0, .108)], (0, 0, 0), M_satin(), bit, 12, close_bot=False)
    D = 1.2
    clip(ch, 'drill', 'rotation_euler', spin_keys(D, 2, (math.pi / 2, 0, 0), 6, 1), linear=True)
    clip(tr, 'drill', 'location', [(0, (0, -.006, .14)), (.1, (0, .002, .14)), (1.1, (0, .002, .14)), (D, (0, -.006, .14))])

# ================================================================ 3. knife block
def knife_block(rt):
    wd = mat('KB_Walnut', 0xffffff, 0, .45, tex='wood_walnut_col.jpg', ntex='wood_walnut_nrm.jpg', coat=.4)
    blk = node('block', rt, (0, 0, 0), (-.35, 0, 0))
    bk = rbox('block_body', (.14, .11, .24), (0, 0, .12), wd, blk, .01, 3)
    uv_box(bk, .25)
    slots = [(-.045, .02, .23, 'chef'), (-.015, .02, .2, 'bread'), (.015, .02, .17, 'santoku'), (.045, .02, .12, 'paring'),
             (-.03, -.025, .21, 'carving'), (.03, -.025, .1, 'steak')]
    knives = []
    for k, (x, y, L, kind) in enumerate(slots):
        kn = node(f'knife_{kind}', blk, (x, y, .24))
        hd = rbox(f'{kind}_handle', (.018, .026, .11), (0, 0, .07), mat('KB_Handle', 0x1a1412, 0, .35, coat=.5), kn, .008, 3)
        for r in (.03, .07, .1): cyl(f'{kind}_rivet{r}', .003, .02, (-.0101, 0, r), M_steel(), kn, 12, rot=(0, math.pi / 2, 0))
        cyl(f'{kind}_bolster', .012, .012, (0, 0, .008), M_steel(), kn, 20).scale = (.7, 1.2, 1)
        # blade (mostly hidden in slot, emerges when drawn)
        bl = [(-.012, 0), (.012 if kind != 'bread' else .01, 0), (.01, -L * .7), (0, -L), (-.012, -L * .85)]
        b = extrude_shape(f'{kind}_blade', bl, .0016, M_steel(), kn)
        knives.append(kn)
    rbox('steel_rod', (.012, .012, .2), (.07, .07, .1), M_steel(), rt, .005)
    D = 1.6
    k0 = knives[0]
    clip(k0, 'draw', 'location', [(0, (-.045, .02, .24)), (.3, (-.045, .02, .24)), (1.2, (-.045, .02, .48)), (D, (-.045, .02, .48))])

# ================================================================ 4. golf bag + clubs
def golf_bag(rt):
    nav = mat('GB_Nylon', 0x14234a, 0, .55, ntex='fabric_gray_nrm.jpg', nstr=1.0)
    wht = mat('GB_White', 0xf2f2f0, 0, .45, ntex='leather_black_nrm.jpg', nstr=.3)
    bag = node('bag', rt, (0, 0, 0), (-.25, 0, 0))
    lathe('bag_body', [(0, 0), (.12, 0), (.125, .02), (.12, .5), (.13, .76), (.135, .8), (.13, .82), (0, .82)], (0, 0, 0), nav, bag, 48)
    lathe('bag_base', [(0, -.005), (.13, -.005), (.132, .06), (.12, .07), (0, .07)], (0, 0, 0), wht, bag, 48)
    lathe('top_cuff', [(.128, .77), (.14, .77), (.142, .85), (.128, .85)], (0, 0, 0), wht, bag, 48, close_top=False, close_bot=False)
    rbox('pocket', (.12, .05, .32), (0, -.13, .38), wht, bag, .02, 3)
    rbox('pocket2', (.09, .04, .16), (0, -.155, .38), nav, bag, .015, 3)
    text_mesh('bag_logo', 'KURO', .045, (0, -.176, .44), mat('GB_Gold', 0xd8b25a, .8, .3), bag, .002)
    tube('strap', bezier_pts([(.1, .0, .72), (.25, .1, .6), (.24, .12, .35), (.1, .05, .2)], 20), .02, nav, bag, 10).scale = (1, 1, 1)
    # stand legs
    for sx in (-1, 1): stick(f'stand_leg{sx}', (sx * .06, .12, .6), (sx * .14, .45, .0), .007, mat('GB_Leg', 0x2a2a2a, .8, .3), bag, 10)
    # clubs: irons + drivers with head covers
    rnd = random.Random(5)
    for k in range(8):
        a = 2 * math.pi * k / 8; r = .07
        x, y = math.cos(a) * r, math.sin(a) * r
        top = Vector((x * 1.1, y * 1.1, .85 + rnd.uniform(.08, .2)))
        stick(f'shaft{k}', (x, y, .3), tuple(top), .0045, M_chrome(), bag, 10)
        g = stick(f'grip{k}', tuple(top - Vector((0, 0, .02))), tuple(top - Vector((0, 0, -.12))), .012, mat('GB_Grip', 0x111111, 0, .8, ntex='leather_black_nrm.jpg', nstr=1.0), bag, 12)
        ht = top + Vector((0, 0, .1))
        if k < 3:
            sculpt(f'headcover{k}', [E(tuple(ht + Vector((0, 0, .06))), 1, (.045, .055, .06)), E(tuple(ht), 1, (.03, .03, .06))], bag, mat(f'GB_Cover{k}', [0xc8161e, 0xf2f2f0, 0x14234a][k], 0, .9, ntex='carpet_gray_nrm.jpg', nstr=1.2), .004, uv=.1)
            sphere(f'pompom{k}', .018, tuple(ht + Vector((0, 0, .125))), mat('GB_Pom', 0xf6f6f6, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=1.5), bag, 16, 10)
    # ball + tee + glove on ground
    sp = sphere('golf_ball', .0214, (.3, -.2, .0214 + .04), mat('GB_Ball', 0xffffff, 0, .25, coat=.6, ntex='rough_soft.jpg', nstr=1.4), rt, 48, 24)
    lathe('tee', [(0, 0), (.002, .0), (.003, .03), (.009, .038), (.01, .041), (0, .04)], (.3, -.2, 0), mat('GB_Tee', 0xff8a1a, 0, .4), rt, 16)
    # driver resting against the bag
    dv = node('driver', rt, (.2, .1, 0), (0, -.25, .3))
    stick('driver_shaft', (0, 0, .03), (0, 0, 1.05), .005, mat('GB_Graphite', 0x222225, .5, .3), dv, 10)
    stick('driver_grip', (0, 0, .8), (0, 0, 1.08), .012, mat('GB_Grip', 0x111111, 0, .8), dv, 12)
    sculpt('driver_clubhead', [E((0, -.05, .025), 1, (.035, .06, .025)), E((0, -.02, .02), 1, (.03, .03, .02))], dv, M_blackgloss(), .003, uv=.1)
    rbox('driver_face', (.003, .07, .04), (.034, -.05, .022), mat('GB_Face', 0x6a6e76, 1, .3), dv, .002)

# ================================================================ 5. baseball set
def baseball_set(rt):
    lea = mat('BB_Leather', 0xb06a30, 0, .5, tex='leather_brown_col.jpg', ntex='leather_brown_nrm.jpg', nstr=.9)
    lace = mat('BB_Lace', 0x6a3a1a, 0, .6)
    # bat (ash wood lathe) lying diagonally
    bt = node('bat', rt, (-.25, -.05, .03), (0, math.pi / 2, .35))
    lathe('bat_mesh', [(0, 0), (.03, 0), (.032, .006), (.013, .02), (.012, .25), (.016, .42), (.03, .62), (.034, .78), (.033, .84), (0, .845)], (0, 0, 0), mat('BB_Ash', 0xffffff, 0, .35, tex='wood_pine_col.jpg', ntex='wood_pine_nrm.jpg', coat=.6), bt, 48)
    stick('bat_tape', (0, 0, .025), (0, 0, .2), .0135, mat('BB_Tape', 0x101010, 0, .8, ntex='fabric_gray_nrm.jpg'), bt, 24)
    text_mesh('bat_logo', 'KURO', .035, (.0, -.0318, .62), M_blackgloss(), bt, .0005, (math.pi / 2, 0, math.pi / 2 * 0))
    # glove: sculpted palm, thumb, fingers, webbing, lacing
    gl = node('glove', rt, (.1, .05, 0), (0, 0, .4))
    el = [E((0, 0, .035), 1, (.085, .095, .035)), E((-.08, .03, .04), 1, (.032, .06, .026)), E((0, -.075, .035), 1, (.07, .03, .03))]
    for i in range(4):
        x = -.035 + i * .026
        el.append(E((x, .1 + (i == 1) * .008, .032), 1, (.014, .07 - abs(i - 1.5) * .008, .02)))
    el.append(E((-.055, .105, .03), 1, (.03, .045, .012)))
    sculpt('glove_body', el, gl, lea, .0032, uv=.12, smooth_it=10)
    for i in range(3):
        x = -.035 + i * .026 + .013
        for j in range(4): torus(f'lace{i}{j}', .005, .0016, (x, .09 + j * .022, .045), lace, gl, 12, 6, (0, math.pi / 2, 0))
    for j in range(5): torus(f'web_lace{j}', .006, .0016, (-.055, .085 + j * .01, .042), lace, gl, 12, 6, (math.pi / 2, 0, .3))
    rbox('wrist_strap', (.08, .03, .02), (.0, -.08, .03), lea, gl, .008, 2)
    cyl('strap_button', .007, .004, (.03, -.08, .041), M_brass(), gl, 16)
    text_mesh('glove_logo', 'K', .025, (.0, -.06, .085), mat('BB_Patch', 0xf2f2f0, 0, .5), gl, .001, (0, 0, 0))
    # ball with red stitching (two figure-8 seams)
    bl = node('baseball', rt, (.12, .05, .085))
    sphere('ball_mesh', .0365, (0, 0, 0), mat('BB_Hide', 0xf4f0e6, 0, .55, ntex='leather_black_nrm.jpg', nstr=.25), bl, 48, 24)
    seam = []
    for i in range(160):
        t = 2 * math.pi * i / 160
        x = math.cos(t) + .4 * math.cos(3 * t) * 0
        p = Vector((math.cos(t) * (1 - .35 * math.cos(2 * t) ** 2), math.sin(t) * (1 - .35 * math.cos(2 * t) ** 2), .55 * math.cos(2 * t))).normalized() * .037
        seam.append(p)
    tube('seam', seam, .0012, mat('BB_RedThread', 0xc8161e, 0, .6), bl, 6, closed=True)
    for i in range(0, 160, 4):
        p = seam[i]; q = seam[(i + 1) % 160]; d = (q - p).normalized(); n = p.normalized(); side = d.cross(n) * .003
        stick(f'stitch{i}', tuple(p + side - d * .001), tuple(p - side + d * .001), .0006, mat('BB_RedThread', 0xc8161e, 0, .6), bl, 4)
    rest(0)

# ================================================================ 6. tennis set
def tennis_set(rt):
    frame_m = mat('TN_Frame', 0x111111, .3, .25, coat=.6)
    accent = mat('TN_Accent', 0xd8f028, 0, .4, coat=.4)
    rk = node('racket', rt, (0, 0, .013), (0, 0, .3))
    hoop = []
    for i in range(64):
        a = 2 * math.pi * i / 64
        hoop.append(Vector((math.cos(a) * .125, math.sin(a) * .155 + .45, 0)))
    tube('frame_hoop', hoop, .011, frame_m, rk, 12, closed=True).scale = (1, 1, 1)
    for sx in (-1, 1):
        tube(f'throat{sx}', bezier_pts([(sx * .05, .303, 0), (sx * .045, .25, 0), (sx * .02, .2, 0), (sx * .012, .17, 0)], 14), .01, frame_m, rk, 12)
    rbox('bridge', (.1, .012, .02), (0, .305, 0), frame_m, rk, .005)
    hdl = lathe('racket_handle', [(0, .0), (.016, 0), (.017, .01), (.016, .17), (.012, .18), (0, .18)], (0, 0, 0), mat('TN_Grip', 0xf2f2f0, 0, .7, ntex='leather_black_nrm.jpg', nstr=.8), rk, 8, smooth=False)
    hdl.rotation_euler = (-math.pi / 2, 0, 0); hdl.location = (0, .0, 0)
    lathe('butt', [(0, -.004), (.018, -.004), (.018, .004), (0, .004)], (0, 0, 0), frame_m, rk, 8, smooth=False).rotation_euler = (-math.pi / 2, 0, 0)
    # strings
    sm = mat('TN_String', 0xf2f2e8, 0, .5)
    for i in range(-8, 9):
        x = i * .0135; h = .155 * math.sqrt(max(0, 1 - (x / .124) ** 2))
        stick(f'str_v{i}', (x, .45 - h, 0), (x, .45 + h, 0), .0008, sm, rk, 4)
    for j in range(-10, 11):
        y = j * .0135; w = .124 * math.sqrt(max(0, 1 - (y / .154) ** 2))
        stick(f'str_h{j}', (-w, .45 + y, .0006), (w, .45 + y, .0006), .0008, sm, rk, 4)
    for sx in (-1, 1): stick(f'accent{sx}', (sx * .125, .42, .006), (sx * .11, .52, .006), .004, accent, rk, 8)
    cyl('dampener', .008, .004, (0, .3, .003), mat('TN_Damp', 0xf05a1a, 0, .6), rk, 16)
    # ball can + balls
    lathe('can', [(0, 0), (.038, 0), (.038, .235), (0, .235)], (.23, .12, 0), M_glass(), rt, 48, close_top=False)
    cyl('can_lid', .04, .012, (.23, .12, .235), mat('TN_Lid', 0xf6f6f6, 0, .3, transm=.4), rt, 48)
    rbox('can_label', (.06, .002, .08), (.23, .081, .06), mat('TN_Label', 0x1a5a3a, 0, .4), rt, .001)
    felt = mat('TN_Felt', 0xd8f028, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=1.6)
    seam_m = mat('TN_Seam', 0xf6f6f0, 0, .7)
    for k, p in enumerate(((.23, .12, .035), (.23, .12, .103), (.23, .12, .171), (.16, -.08, .034), (.08, -.14, .034))):
        b = node(f'ball{k}', rt, p, (k * .7, k * .3, k))
        sphere(f'ball_mesh{k}', .0335, (0, 0, 0), felt, b, 32, 16)
        seam = []
        for i in range(120):
            t = 2 * math.pi * i / 120
            seam.append(Vector((math.cos(t) + .55 * math.cos(3 * t) * 0, math.sin(t), .7 * math.cos(2 * t))).normalized() * .0338)
        tube(f'ball_seam{k}', seam, .0014, seam_m, b, 6, closed=True)

# ================================================================ 7. fishing rod + reel
def fishing_rod(rt):
    blank = mat('FR_Blank', 0x1a3a5a, .3, .25, coat=.8)
    rod = node('rod', rt, (0, 0, .05), (math.radians(-48), 0, 0))
    stick('rod_blank', (0, 0, .0), (0, 0, 2.1), .007, blank, rod, 12)
    lathe('rod_taper', [(.0075, .5), (.002, 2.1), (0, 2.12)], (0, 0, 0), blank, rod, 12)
    lathe('cork_grip', [(0, 0), (.014, 0), (.016, .05), (.015, .25), (.013, .3), (.012, .32), (0, .32)], (0, 0, -.1), mat('FR_Cork', 0xc9a070, 0, .85, ntex='sponge_nrm.jpg', nstr=.6), rod, 32)
    lathe('butt_cap', [(0, -.11), (.016, -.11), (.016, -.1), (0, -.1)], (0, 0, 0), M_blackgloss(), rod, 24)
    rbox('reel_seat', (.022, .04, .07), (0, -.0, .25), M_satin(), rod, .008)
    for k, z in enumerate((.45, .7, 1.0, 1.3, 1.6, 1.85, 2.05)):
        r = .016 - k * .0018
        torus(f'guide{k}', r, .0012, (0, -r - .01, z), M_chrome(), rod, 24, 6, (math.pi / 2, 0, 0))
        stick(f'guide_foot{k}', (0, -.006, z - .01), (0, -.01, z), .0012, M_chrome(), rod, 6)
    # spinning reel under the rod
    reel = node('reel', rod, (0, -.06, .25))
    stick('reel_stem', (0, .05, 0), (0, 0, 0), .006, M_satin(), reel, 10)
    rb = rbox('reel_body', (.04, .05, .06), (0, -.02, -.01), mat('FR_Reel', 0x2a2b2e, .8, .3), reel, .015, 3)
    spool = node('spool', reel, (0, -.02, .04))
    cyl('spool_mesh', .025, .03, (0, 0, 0), M_satin(), spool, 40)
    cyl('line_wrap', .021, .024, (0, 0, .003), mat('FR_Line', 0x2aff8a, 0, .4), spool, 40)
    torus('bail', .03, .0015, (0, 0, .03), M_chrome(), spool, 32, 6, arc=math.pi * 1.2)
    hn = node('crank', reel, (.026, -.02, -.01))
    stick('crank_arm', (0, 0, 0), (.0, .0, -.05), .003, M_satin(), hn, 8).rotation_euler = (0, 0, 0)
    cyl('crank_knob', .007, .018, (.0, -.0, -.06), mat('FR_Knob', 0xc9a070, 0, .6), hn, 16, rot=(0, math.pi / 2, 0))
    # line from tip to bobber
    tip = Vector((0, 0, 2.12))
    tipw = rod.matrix_world @ tip
    bpy.context.view_layer.update()
    tipw = rod.matrix_world @ tip
    bob = node('bobber', rt, (0, -2.3, .02))
    sphere('bobber_top', .018, (0, 0, .012), mat('FR_BobRed', 0xe01a1a, 0, .3, coat=.5), bob, 20, 10)
    sphere('bobber_bot', .018, (0, 0, -.006), mat('FR_BobWhite', 0xf6f6f6, 0, .3, coat=.5), bob, 20, 10)
    stick('bobber_stick', (0, 0, .02), (0, 0, .05), .002, mat('FR_BobRed', 0xe01a1a, 0, .3), bob, 6)
    pts = bezier_pts([tuple(tipw), tuple(tipw + Vector((0, -.3, -.4))), (0, -2.25, .3), (0, -2.3, .07)], 30)
    tube('line', pts, .0006, mat('FR_Line', 0x2aff8a, 0, .4), rt, 4)
    D = 2.0
    clip(hn, 'reel', 'rotation_euler', spin_keys(D, 0, (0, 0, 0), 3, 1), linear=True)
    clip(bob, 'reel', 'location', [(0, (0, -2.3, .02)), (.5, (0, -2.3, .005)), (1.0, (0, -2.3, .025)), (1.5, (0, -2.3, .005)), (D, (0, -2.3, .02))])
fishing_rod.keep_origin = True

# ================================================================ 8. camping lantern
def camping_lantern(rt):
    grn = mat('CL_Enamel', 0x2a5a3a, .4, .35, coat=.4)
    lathe('base', [(0, 0), (.065, 0), (.07, .01), (.062, .05), (.055, .06), (0, .06)], (0, 0, 0), grn, rt, 48)
    lathe('glass_globe', [(.05, .06), (.058, .08), (.06, .13), (.056, .17), (.048, .18)], (0, 0, 0), mat('CL_Glass', 0xfff8ee, 0, .03, transm=.85, ior=1.5), rt, 48, close_top=False, close_bot=False)
    for k in range(4):
        a = math.pi / 2 * k + math.pi / 4
        stick(f'guard{k}', (math.cos(a) * .06, math.sin(a) * .06, .06), (math.cos(a) * .065, math.sin(a) * .065, .18), .003, grn, rt, 8)
    lathe('hood', [(.0, .2), (.065, .18), (.07, .17), (.05, .19), (.025, .215), (0, .222)], (0, 0, 0), grn, rt, 48)
    for k in range(8): cyl(f'hood_vent{k}', .004, .005, (math.cos(k * math.pi / 4) * .035, math.sin(k * math.pi / 4) * .035, .2), M_blackmatte(), rt, 8)
    tube('bail_handle', [Vector((-.06, 0, .19)), Vector((-.06, 0, .25)), Vector((-.03, 0, .29)), Vector((.03, 0, .29)), Vector((.06, 0, .25)), Vector((.06, 0, .19))], .0025, M_satin(), rt, 8)
    # mantle / bulb + glow that flickers (scale)
    sphere('mantle', .016, (0, 0, .115), mat('CL_Mantle', 0xfff2c8, 0, .6, emit=0xffc070, emit_s=6), rt, 20, 12, (1, 1, 1.3))
    gl = node('flame_glow', rt, (0, 0, .115))
    sphere('glow_halo', .04, (0, 0, 0), mat('CL_Halo', 0xffb050, 0, .9, alpha=.25, emit=0xffa040, emit_s=2), gl, 20, 12, (1, 1, 1.2))
    knurl('fuel_knob', .012, .01, (.07, 0, .03), M_brass(), rt, 24, .0008, (0, math.pi / 2, 0))
    D = 1.0
    clip(gl, 'flicker', 'scale', [(0, (1, 1, 1)), (.13, (.93, .93, .95)), (.27, (1.04, 1.04, 1.03)), (.4, (.96, .96, .97)), (.6, (1.02, 1.02, 1.05)), (.8, (.95, .95, .96)), (D, (1, 1, 1))])

# ================================================================ 9. surfboard
def surfboard(rt):
    L = 1.85
    top = mat('SB_Top', 0xf6f2e8, 0, .25, coat=.8)
    pts = []
    for i in range(41):
        t = i / 40; y = -L / 2 + L * t
        w = .26 * math.sin(math.pi * min(1, t * 1.02)) ** .55 * (1 - .25 * t)
        pts.append((w, y))
    outline = [(w, y) for w, y in pts] + [(-w, y) for w, y in reversed(pts)]
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in outline[:-1]]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); nv = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=Vector((0, 0, .06)), verts=nv)
    for v in bm.verts:   # rocker: nose and tail lift
        t = (v.co.y + L / 2) / L
        v.co.z += .12 * (t - .5) ** 2 * 4 * (1.5 if t > .5 else .6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    b = from_bm('board', bm, top, rt); bevel(b, .025, 4, 70); shade(b, True, 40)
    # stripes + stringer + deck pad
    text_mesh('deck_logo', 'KURO', .09, (0, .2, .0625), mat('SB_Logo', 0x2a8ab8, 0, .3, coat=.8), rt, .0006, (0, 0, math.pi / 2))
    box('stringer', (.004, L * .96, .002), (0, 0, .062), mat('SB_Stringer', 0x8a6034, 0, .5), rt)
    rbox('tail_pad', (.3, .32, .01), (0, -.7, .095), mat('SB_Pad', 0x111111, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=1.5), rt, .01)
    for i in range(10): box(f'pad_groove{i}', (.29, .004, .004), (0, -.84 + i * .03, .101), mat('SB_PadG', 0x2a2a2a, 0, .9), rt)
    # thruster fins underneath
    fin = [(0, 0), (.11, 0), (.09, .03), (.05, .1), (.02, .13), (.0, .1)]
    for k, (x, rz, s) in enumerate(((0, 0, 1.0), (-.13, -.08, .85), (.13, .08, .85))):
        o = extrude_shape(f'fin{k}', [(px * s, -pz * s) for px, pz in fin], .007, mat('SB_Fin', 0x2a8ab8, 0, .2, transm=.5, coat=.6), rt, bev=.002)
        o.rotation_euler = (0, 0, math.pi / 2 + rz); o.location = (x, -.74, .035)
    # leash plug + leash coil
    cyl('leash_plug', .012, .004, (0, -.86, .068), M_blackgloss(), rt, 16)
    rest(0)
surfboard.keep_origin = False

# ================================================================ 10. fire axe in glass cabinet
def fire_axe_case(rt):
    red = M_red()
    W, Dp, H = .42, .12, 1.0
    cab = MB()
    cab.box((W, Dp, .02), (0, 0, .01), 0); cab.box((W, Dp, .02), (0, 0, H - .01), 0)
    for sx in (-1, 1): cab.box((.02, Dp, H), (sx * (W / 2 - .01), 0, H / 2), 0)
    cab.box((W, .01, H), (0, Dp / 2 - .005, H / 2), 1)
    cab.done('cabinet', [red, mat('FA_Back', 0xe8e4dc, 0, .7)], rt, uv=.5)
    text_mesh('cab_label', 'IN CASE OF FIRE', .03, (0, Dp / 2 - .011, H - .07), mat('FA_LabelRed', 0xc8161e, 0, .5), rt, .001)
    text_mesh('cab_label2', 'BREAK GLASS', .042, (0, -Dp / 2 - .008, .045), mat('FA_White', 0xf6f6f6, 0, .5), rt, .001)
    # axe on hooks
    ax = node('axe', rt, (0, .02, .1))
    lathe('axe_handle', [(0, 0), (.016, 0), (.018, .05), (.016, .6), (.014, .78), (0, .78)], (0, 0, 0), mat('FA_Hickory', 0xffffff, 0, .4, tex='wood_pine_col.jpg', coat=.5), ax, 24).scale = (1, .7, 1)
    hd = [(-.02, 0), (.03, .0), (.17, -.07), (.18, .07), (.03, .02), (-.02, .025), (-.11, .03), (-.13, .0), (-.11, -.025)]
    h = extrude_shape('axe_head', hd, .028, red, ax, bev=.003); h.location = (0, 0, .72)
    blade = [(.15, -.06), (.18, -.07), (.19, .075), (.16, .066)]
    bl = extrude_shape('axe_edge', blade, .03, M_steel(), ax); bl.location = (0, 0, .72)
    for z in (.28, .78): rbox(f'hook{z}', (.03, .03, .012), (0, .04, z), M_satin(), rt, .003)
    # hinged glass door with handle
    dr = node('door', rt, (-W / 2 + .01, -Dp / 2, H / 2))
    rbox('door_frame', (W - .02, .015, H - .02), (W / 2 - .01, 0, 0), red, dr, .004)
    rbox('door_glass', (W - .06, .006, H - .06), (W / 2 - .01, -.002, 0), mat('FA_Glass', 0xffffff, 0, .02, transm=1, ior=1.5), dr, .001)
    rbox('door_handle', (.02, .03, .1), (W - .05, -.02, 0), M_satin(), dr, .006)
    D = 2.0
    clip(dr, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.3, (0, 0, -1.7)), (D, (0, 0, -1.7))])

# ================================================================ 11. katana on stand
def katana_stand(rt):
    lac = mat('KS_Lacquer', 0x140806, 0, .12, coat=1)
    gold = M_gold()
    # two-tier stand
    rbox('stand_base', (.7, .16, .03), (0, 0, .015), lac, rt, .006)
    for sx in (-1, 1):
        pts = [(-.04, 0), (.04, 0), (.035, .16), (.05, .2), (.03, .24), (.0, .23), (-.03, .24), (-.05, .2), (-.035, .16)]
        o = extrude_shape(f'stand_arm{sx}', pts, .03, lac, rt, bev=.004); o.location = (sx * .26, 0, .03)
        torus(f'arm_inlay{sx}', .02, .002, (sx * .26, -.016, .2), gold, rt, 24, 6, (math.pi / 2, 0, 0))
    # saya (scabbard) resting on top cradles
    sy = node('saya', rt, (0, -.0, .245), (0, math.pi / 2, 0))
    pts = []
    for i in range(30):
        t = i / 29; pts.append(Vector((-.04 * math.sin(math.pi * t) * .6, 0, -.36 + .76 * t)))
    tube('saya_body', pts, .015, lac, sy, 16).scale = (1, .65, 1)
    torus('koiguchi', .0155, .003, (0, 0, .4), gold, sy, 24, 6)
    lathe('kojiri', [(.014, -.37), (.012, -.38), (0, -.385)], (0, 0, 0), gold, sy, 24)
    # tsuka (handle) + tsuba + blade; draw anim pulls the sword out
    sw = node('sword', sy, (0, 0, .4))
    lathe('tsuba', [(0, -.004), (.04, -.004), (.04, .004), (0, .004)], (0, 0, 0), gold, sw, 8, smooth=False).scale = (1, .9, 1)
    for k in range(4): cyl(f'tsuba_cut{k}', .006, .01, (math.cos(k * math.pi / 2 + .785) * .025, math.sin(k * math.pi / 2 + .785) * .025, -.005), mat('KS_Void', 0x050505, 0, .9), sw, 12)
    cyl('habaki', .014, .02, (0, 0, -.024), gold, sw, 16).scale = (.55, 1, 1)
    lathe('tsuka', [(0, .004), (.015, .004), (.016, .1), (.015, .24), (.012, .25), (0, .252)], (0, 0, 0), mat('KS_Ray', 0xf2ece0, 0, .6, ntex='concrete_nrm.jpg', nstr=.6), sw, 24).scale = (.7, 1, 1)
    for i in range(12):
        z = .015 + i * .019
        for s in (-1, 1):
            b = box(f'ito{i}{s}', (.034, .006, .002), (0, 0, z), mat('KS_Ito', 0x14234a, 0, .7, ntex='fabric_gray_nrm.jpg'), sw, rot=(0, s * .6, 0)); b.scale = (.7, 1, 1)
    lathe('kashira', [(.012, .25), (.013, .262), (0, .265)], (0, 0, 0), gold, sw, 24)
    blade = [(.0, 0), (.032, 0), (.03, -.5), (.02, -.68), (0, -.72), (-.004, -.66), (-.002, -.3)]
    bl = extrude_shape('blade', blade, .006, mat('KS_Blade', 0xe6e9ee, 1, .08), sw, bev=.0008)
    bl.location = (-.016, 0, -.034)
    hamon = [(.024, -.02), (.032, -.02), (.03, -.5), (.02, -.68), (.017, -.6), (.022, -.4), (.026, -.25), (.023, -.1)]
    hm = extrude_shape('hamon', hamon, .0064, mat('KS_Hamon', 0xffffff, 1, .03), sw); hm.location = (-.016, 0, -.034)
    D = 2.0
    clip(sw, 'draw', 'location', [(0, (0, 0, .4)), (.4, (0, 0, .4)), (1.4, (0, 0, 1.05)), (D, (0, 0, 1.05))])
    rest(0)

# ================================================================ 12. snow globe
def snow_globe(rt):
    lathe('base', [(0, 0), (.075, 0), (.08, .012), (.07, .05), (.062, .06), (.055, .062), (0, .062)], (0, 0, 0), M_walnut(), rt, 64)
    torus('base_band', .071, .003, (0, 0, .03), M_gold(), rt, 64, 6)
    text_mesh('plaque', 'KURO', .015, (0, -.074, .02), M_gold(), rt, .001, (math.radians(80), 0, 0))
    sphere('globe', .07, (0, 0, .125), mat('SG_Glass', 0xffffff, 0, .0, transm=1, ior=1.45), rt, 64, 32)
    sphere('water', .066, (0, 0, .125), mat('SG_Water', 0xeef6ff, 0, .0, transm=1, ior=1.33), rt, 48, 24)
    # tiny scene: snowy hill, house, pine trees
    from mathutils import noise
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=.058)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True)
    for v in bm.verts:
        r = v.co.length; v.co.z = .012 * max(0, 1 - (r / .058) ** 2) + noise.noise(v.co * 60) * .002
    hill = from_bm('snow_hill', bm, mat('SG_Snow', 0xffffff, 0, .7, ntex='sand_nrm.jpg', nstr=.6), rt); hill.location = (0, 0, .066); shade(hill, True, 0)
    hs = node('house', rt, (.012, .008, .076))
    box('house_body', (.026, .02, .016), (0, 0, .008), mat('SG_House', 0xc8161e, 0, .5), hs)
    for s in (-1, 1): box(f'roof{s}', (.03, .013, .002), (0, s * .0055, .02), mat('SG_SnowRoof', 0xffffff, 0, .7), hs, rot=(s * .65, 0, 0))
    box('window', (.006, .001, .006), (-.005, -.0101, .009), M_glow('SG_Window', 0xffd070, 3), hs)
    for k, (x, y, s) in enumerate(((-.028, -.01, 1.0), (-.02, .025, .8), (.035, -.02, .7))):
        for j in range(3):
            lathe(f'pine{k}{j}', [(.0, 0), (.009 * s * (1 - j * .25), 0), (0, .016 * s)], (x, y, .074 + j * .009 * s), mat('SG_Pine', 0x1d4a2a, 0, .7), rt, 12)
    # snow particles orbit/settle (anim 'shake')
    flakes = node('flakes', rt, (0, 0, .125))
    rnd = random.Random(1)
    fl = mat('SG_Flake', 0xffffff, 0, .5, emit=0xffffff, emit_s=.4)
    for k in range(90):
        r = .058 * rnd.random() ** .4; a = rnd.uniform(0, 6.28); z = rnd.uniform(-.04, .05)
        if math.hypot(r, z) > .062: continue
        sphere(f'flake{k}', .0013, (math.cos(a) * r, math.sin(a) * r, z), fl, flakes, 6, 4)
    D = 3.0
    clip(flakes, 'shake', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2.5))])
    clip(flakes, 'shake', 'location', [(0, (0, 0, .125)), (.3, (0, 0, .135)), (D, (0, 0, .115))])
    rest(1.0)

for _k in ('toolbox_set', 'cordless_drill', 'knife_block', 'golf_bag', 'baseball_set', 'tennis_set', 'camping_lantern', 'fire_axe_case', 'katana_stand', 'snow_globe'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {'ka_toolbox_set': toolbox_set, 'ka_cordless_drill': cordless_drill, 'ka_knife_block': knife_block, 'ka_golf_bag': golf_bag,
          'ka_baseball_set': baseball_set, 'ka_tennis_set': tennis_set, 'ka_fishing_rod': fishing_rod, 'ka_camping_lantern': camping_lantern,
          'ka_surfboard': surfboard, 'ka_fire_axe_case': fire_axe_case, 'ka_katana_stand': katana_stand, 'ka_snow_globe': snow_globe}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
