"""Props HD batch 22 (sports & fitness 2): soccer ball (bounce & spin), badminton set (shuttle arcs), ski set, snowboard on stand,
archery target (arrow flies in), kayak with paddle (paddle strokes), climbing wall panel, rowing machine (seat slides), spin bike (pedals),
kettlebell rack, jump rope (rope swings), coach kit (stopwatch hand ticks).  run: python3 a_props_hd22.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_glow, M_walnut)
from a_props_hd2 import sculpt, E

# ================================================================ 1. soccer ball
def soccer_ball(rt):
    b = node('ball', rt, (0, 0, .11))
    sp = node('spin', b, (0, 0, 0))
    # truncated icosahedron look: white sphere + black pentagon caps at the 12 ico vertices
    _g = (1 + 5 ** .5) / 2
    dirs = [Vector(p).normalized() for a in (-1, 1) for b in (-_g, _g) for p in ((0, a, b), (a, b, 0), (b, 0, a))]
    sphere('leather_w', .11, (0, 0, 0), mat('SB_White', 0xf6f6f2, 0, .35, coat=.5, ntex='leather_black_nrm.jpg', nstr=.3), sp, 64, 32)
    bk = mat('SB_Black', 0x1a1a1e, 0, .35, coat=.5, ntex='leather_black_nrm.jpg', nstr=.3)
    TA = math.tan(.355)
    for k, d in enumerate(dirs):
        nb = min((o for o in dirs if o is not d), key=lambda o: -o.dot(d))
        u = (nb - d * nb.dot(d)).normalized(); w = d.cross(u)
        NR, NE = 5, 6
        V, F = [tuple(d * .1104)], []
        for ring in range(1, NR + 1):
            f = ring / NR
            for e in range(5):
                c0 = (math.cos(e * 1.2566), math.sin(e * 1.2566)); c1 = (math.cos((e + 1) * 1.2566), math.sin((e + 1) * 1.2566))
                for t in range(NE):
                    q = t / NE; x = (c0[0] + (c1[0] - c0[0]) * q) * TA * f; y = (c0[1] + (c1[1] - c0[1]) * q) * TA * f
                    V.append(tuple((d + u * x + w * y).normalized() * .1104))
        M = 5 * NE
        for j in range(M): F.append((0, 1 + j, 1 + (j + 1) % M))
        for ring in range(1, NR):
            a0 = 1 + (ring - 1) * M; a1 = 1 + ring * M
            for j in range(M): F.append((a0 + j, a1 + j, a1 + (j + 1) % M, a0 + (j + 1) % M))
        mesh_obj(f'pent{k}', V, F, bk, sp, smooth=True)
    D = 1.6
    keys = []
    for i in range(17):
        t = i * .1; ph = (t % .8) / .8
        keys.append((t, (0, -.4 * t, .11 + .35 * 4 * ph * (1 - ph) * (1 if t < .8 else .5))))
    clip(b, 'bounce', 'location', keys)
    clip(sp, 'bounce', 'rotation_euler', [(0, (0, 0, 0)), (D, (-.4 * D / .11, 0, 0))], linear=True)
    clip(b, 'bounce', 'scale', [(0, (1.05, 1.05, .9)), (.08, (1, 1, 1)), (.75, (1, 1, 1)), (.8, (1.05, 1.05, .9)), (.88, (1, 1, 1)), (D, (1, 1, 1))], linear=True)
    rest(.4)

# ================================================================ 2. badminton set
def badminton_set(rt):
    def racket(name, loc, rot):
        r = node(name, rt, loc, rot)
        fr = torus(name + '_frame', .1, .005, (0, 0, .5), mat('BD_Frame', 0x1a6ad8, .4, .3, coat=.6), r, 48, 6, (math.pi / 2, 0, 0))
        fr.scale = (.8, 1.15, 1)
        for k in range(11): stick(f'{name}_sx{k}', (-.08 + k * .016, 0, .5 - .1 * math.sqrt(max(0, 1 - ((-.08 + k * .016) / .08) ** 2)) * 1.1), (-.08 + k * .016, 0, .5 + .1 * math.sqrt(max(0, 1 - ((-.08 + k * .016) / .08) ** 2)) * 1.1), .0006, mat('BD_String', 0xf6f6f2, 0, .4), r, 3)
        for k in range(13): stick(f'{name}_sz{k}', (-.08 * math.sqrt(max(0, 1 - ((-.11 + k * .0183) / .115) ** 2)), 0, .5 - .11 + k * .0183), (.08 * math.sqrt(max(0, 1 - ((-.11 + k * .0183) / .115) ** 2)), 0, .5 - .11 + k * .0183), .0006, mat('BD_String', 0xf6f6f2, 0, .4), r, 3)
        stick(name + '_shaft', (0, 0, .385), (0, 0, .14), .004, M_satin(), r, 8)
        cyl(name + '_grip', .013, .14, (0, 0, 0), mat('BD_Grip', 0xf2f2f2, 0, .7, ntex='fabric_gray_nrm.jpg'), r, 16)
        return r
    racket('racket_a', (-.2, 0, .0), (math.pi / 2, 0, .3))
    racket('racket_b', (.15, .15, .0), (math.pi / 2, 0, -.5))
    sh = node('shuttle', rt, (0, -.2, .03))
    sphere('cork', .013, (0, 0, 0), mat('BD_Cork', 0xf6f2ea, 0, .5), sh, 16, 8)
    lathe('skirt', [(.012, .01), (.035, .07), (.033, .07), (.011, .012)], (0, 0, 0), mat('BD_Feather', 0xffffff, 0, .7, alpha=.95, double=True), sh, 16, close_top=False, close_bot=False)
    for k in range(3): cyl(f'shuttle_tube{k}', .02 + k * .004, .02, (-.15 + k * .04, .2, .0), mat('BD_Tube', 0x2a8a4a, 0, .4), rt, 16, rot=(0, math.pi / 2, 0))
    D = 2.0
    pts = [(0, (0, -.2, .03), (math.pi, 0, 0))]
    for i in range(1, 11):
        t = i / 10
        pts.append((D * t, (0, -.2 + 1.2 * t, .03 + 1.0 * 4 * t * (1 - t)), (math.pi - math.pi * min(1, t * 1.5) * .9 + (.3 if t > .5 else 0), 0, 0)))
    clip(sh, 'rally', 'location', [(t, p) for t, p, r in pts])
    clip(sh, 'rally', 'rotation_euler', [(t, r) for t, p, r in pts])
    rest(1.0)

# ================================================================ 3. ski set
def ski_set(rt):
    rack = mat('SK_Rack', 0x3a3a3e, .6, .35)
    rbox('rack_base', (.8, .3, .04), (0, 0, .02), rack, rt, .01)
    rbox('rack_bar', (.8, .04, .04), (0, .1, 1.2), rack, rt, .01)
    for s in (-1, 1): stick(f'rack_post{s}', (s * .38, .1, 0), (s * .38, .1, 1.2), .02, rack, rt, 8)
    cols = [(0xd81a3a, 0xf6f6f2), (0x1a4aa8, 0xf2c21a)]
    for k, (c1, c2) in enumerate(cols):
        for j in range(2):
            x = -.25 + k * .3 + j * .08
            sk = node(f'ski{k}{j}', rt, (x, .05, .04), (-.06, 0, 0))
            rbox(f'ski_m{k}{j}', (.07, .015, 1.6), (0, 0, .8), mat(f'SK_Top{k}', c1, 0, .2, coat=.8), sk, .005)
            rbox(f'ski_stripe{k}{j}', (.02, .016, 1.2), (0, -.0005, .7), mat(f'SK_Stripe{k}', c2, 0, .3, coat=.6), sk, .003)
            torus(f'ski_tip{k}{j}', .06, .007, (0, -.06, 1.6), mat(f'SK_Top{k}', c1, 0, .2, coat=.8), sk, 16, 4, (0, math.pi / 2, 0), arc=math.pi / 2, a0=0)
            rbox(f'binding{k}{j}', (.08, .06, .12), (0, -.04, .6), M_blackgloss(), sk, .015)
    for k in range(2):
        for j in range(2):
            stick(f'pole{k}{j}', (.3 + k * .06 + j * .02, -.05, 0), (.32 + k * .06 + j * .02, .08, 1.25), .008, M_satin(), rt, 8)
            cyl(f'basket{k}{j}', .04, .005, (.3 + k * .06 + j * .02, -.04, .1), M_blackmatte(), rt, 12)
            cyl(f'pole_grip{k}{j}', .016, .14, (.32 + k * .06 + j * .02, .07, 1.12), M_rubber(), rt, 16)
    sculpt('goggles', [E((-.1, -.2, .07), 1, (.08, .03, .04))], rt, mat('SK_Lens', 0xf28a1a, .8, .1, coat=1), .003, uv=.05)
    torus('goggle_strap', .085, .008, (-.1, -.17, .07), mat('SK_Strap', 0x1a1a1a, 0, .5), rt, 32, 4, (0, 0, 0), arc=math.pi, a0=0)
    sculpt('beanie', [E((.15, -.2, .07), 1, (.08, .08, .07)), E((.15, -.2, .15), 1, (.025, .025, .025))], rt, mat('SK_Beanie', 0xd81a3a, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=2), .004, uv=.1)

# ================================================================ 4. snowboard
def snowboard(rt):
    st = node('stand', rt, (0, 0, 0))
    rbox('stand_base', (.4, .3, .03), (0, 0, .015), M_blackmatte(), st, .01)
    stick('stand_post', (0, .05, 0), (0, .08, .9), .02, M_satin(), st, 8)
    sb = node('board', rt, (0, -.02, .05), (-.08, 0, 0))
    outline = []
    for i in range(41):
        t = i / 40; z = 1.5 * t
        w = .14 - .015 * math.sin(math.pi * t) + (.02 if t < .06 or t > .94 else 0)
        outline.append((w, z))
    pts = outline + [(-x, z) for x, z in reversed(outline)]
    b = extrude_shape('board_m', pts, .012, mat('SN_Top', 0x1a1a1a, 0, .2, coat=.9), sb); bevel(b, .004, 2)
    for k, c in enumerate((0xf2c21a, 0xd81a3a, 0x1a6ad8)):
        rbox(f'graphic{k}', (.2, .001, .15), (0, -.0065, .3 + k * .35), mat(f'SN_G{k}', c, 0, .3, coat=.6), sb, .03, 2, (0, k * .4, 0))
    text_mesh('logo', 'KURO', .07, (0, -.0075, 1.25), mat('SN_White', 0xffffff, 0, .3), sb, .0005, (math.pi / 2, -math.pi / 2, 0))
    for k, z in enumerate((.5, 1.0)):
        rbox(f'binding_base{k}', (.22, .02, .1), (0, .02, z), M_blackgloss(), sb, .02, 3, (0, .2 * (1 if k else -1), 0))
        for s in (-1, 1): rbox(f'strap{k}{s}', (.2, .025, .03), (0, .04, z + s * .03), mat('SN_Strap', 0xd81a3a, 0, .4), sb, .01, 2, (0, .2 * (1 if k else -1), 0))

# ================================================================ 5. archery target
def archery_target(rt):
    st = node('easel', rt, (0, 0, 0))
    for s in (-1, 1): stick(f'leg{s}', (s * .45, -.2, 0), (s * .3, .05, 1.4), .025, M_walnut(), st, 8)
    stick('back_leg', (0, .55, 0), (0, .05, 1.3), .025, M_walnut(), st, 8)
    tg = node('target', rt, (0, -.02, .95), (math.pi / 2 - .15, 0, 0))
    rings = [(.6, 0xf6f6f2), (.48, 0x1a1a1e), (.36, 0x1a6ad8), (.24, 0xd81a3a), (.12, 0xf2c21a)]
    for k, (r, c) in enumerate(rings): cyl(f'ring{k}', r, .12 + k * .002, (0, 0, -.06), mat(f'AT_Ring{k}', c, 0, .8, ntex='carpet_gray_nrm.jpg', nstr=1.5), tg, 64)
    torus('straw_edge', .6, .03, (0, 0, 0), mat('AT_Straw', 0xd8b878, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=2.5), tg, 64, 12)
    for k in range(2):
        a = node(f'stuck_arrow{k}', tg, (-.15 + k * .3, .1 - k * .2, .06), (.2 * (k * 2 - 1), .2, 0))
        stick(f'sa_shaft{k}', (0, 0, 0), (0, 0, .5), .004, M_walnut(), a, 6)
        for f in range(3): rbox(f'sa_fletch{k}{f}', (.002, .025, .05), (math.cos(f * 2.1) * .006, math.sin(f * 2.1) * .006, .46), mat('AT_Fletch', 0xd81a3a, 0, .5), a, .001, 1, (0, 0, f * 2.1))
    ar = node('flying_arrow', rt, (0, -4.0, 1.0), (-math.pi / 2, 0, 0))
    stick('fa_shaft', (0, 0, 0), (0, 0, -.7), .004, mat('AT_Carbon', 0x1a1a1e, .3, .3), ar, 6)
    cyl('fa_tip', .005, .03, (0, 0, 0), M_satin(), ar, 8, r2=.0005)
    for f in range(3): rbox(f'fa_fletch{f}', (.002, .03, .06), (math.cos(f * 2.1) * .007, math.sin(f * 2.1) * .007, -.64), mat('AT_Fletch2', 0x2ac86a, 0, .5), ar, .001, 1, (0, 0, f * 2.1))
    bow = node('bow', rt, (.6, -.3, .7), (0, .2, .3))
    pts = [Vector((0, .03 * (1 - (z / .7) ** 2), z)) for z in [-.7 + i * .1 for i in range(15)]]
    tube('bow_limb', pts, .012, mat('AT_Bow', 0x3a2414, 0, .4, coat=.5), bow, 8)
    stick('bow_string', (0, 0, -.68), (0, 0, .68), .0012, mat('AT_String', 0xf6f6f2, 0, .4), bow, 4)
    D = 1.0
    clip(ar, 'shoot', 'location', [(0, (0, -4.0, 1.0)), (.4, (0, -.12, .99)), (D, (0, -.12, .99))])
    clip(tg, 'shoot', 'rotation_euler', [(0, (math.pi / 2 - .15, 0, 0)), (.4, (math.pi / 2 - .15, 0, 0)), (.45, (math.pi / 2 - .1, 0, 0)), (.55, (math.pi / 2 - .17, 0, 0)), (.7, (math.pi / 2 - .15, 0, 0)), (D, (math.pi / 2 - .15, 0, 0))])
    rest(1.0)

# ================================================================ 6. kayak
def kayak(rt):
    hull = mat('KY_Hull', 0xf2c21a, 0, .2, coat=.8)
    verts, faces = [], []
    NU, NV = 30, 16
    for i in range(NU + 1):
        u = i / NU; y = -1.5 + 3.0 * u
        w = .32 * math.sin(math.pi * u) ** .7
        for j in range(NV + 1):
            a = math.pi * j / NV
            verts.append((math.cos(a) * w, y, -math.sin(a) * w * .8 + .25))
    for i in range(NU):
        for j in range(NV):
            a = i * (NV + 1) + j; faces.append((a, a + NV + 1, a + NV + 2, a + 1))
    h = mesh_obj('hull', verts, faces, hull, rt, smooth=True); solidify(h, .006); uv_box(h, .5)
    deck = []
    for i in range(NU + 1):
        u = i / NU; y = -1.5 + 3.0 * u; w = .32 * math.sin(math.pi * u) ** .7
        deck += [(-w, y, .25), (0, y, .25 + .06 * math.sin(math.pi * u)), (w, y, .25)]
    dfaces = [(i * 3, i * 3 + 3, i * 3 + 4, i * 3 + 1) for i in range(NU)] + [(i * 3 + 1, i * 3 + 4, i * 3 + 5, i * 3 + 2) for i in range(NU)]
    dk = mesh_obj('deck', deck, dfaces, hull, rt, smooth=True); solidify(dk, .006)
    torus('cockpit_rim', .2, .02, (0, .1, .29), M_blackmatte(), rt, 40, 8).scale = (1, 1.6, 1)
    cyl('cockpit', .19, .01, (0, .1, .285), M_blackmatte(), rt, 40).scale = (1, 1.6, 1)
    rbox('seat', (.3, .35, .03), (0, .15, .15), M_blackmatte(), rt, .02)
    for s in (-1, 1): tube(f'bungee{s}', [Vector((-.15, s * .9, .3)), Vector((.15, s * .9 + .2, .3)), Vector((-.15, s * .9 + .4, .29))], .005, M_blackmatte(), rt, 4)
    pd = node('paddle', rt, (0, .1, .55), (0, 0, 0))
    stick('paddle_shaft', (-1.1, 0, 0), (1.1, 0, 0), .016, M_satin(), pd, 10)
    for s in (-1, 1):
        bl = sphere(f'blade{s}', 1, (s * 1.2, 0, 0), mat('KY_Blade', 0xd81a3a, 0, .3, coat=.6), pd, 24, 12, (.2, .09, .012)); bl.rotation_euler = (s * .3, 0, 0)
    D = 1.6
    clip(pd, 'paddle', 'rotation_euler', [(i * .2, (.6 * math.sin(i * math.pi / 4), 0, .3 * math.cos(i * math.pi / 4))) for i in range(9)])

# ================================================================ 7. climbing wall
def climbing_wall(rt):
    rbox('panel', (2.4, .1, 3.0), (0, .05, 1.5), mat('CW_Ply', 0xd8c8a8, 0, .7, tex='wood_pine_col.jpg', ntex='concrete_nrm.jpg', nstr=.6), rt, .02, 3, (.15, 0, 0))
    for s in (-1, 1): rbox(f'frame{s}', (.08, .3, 3.1), (s * 1.24, .2, 1.55), M_satin(), rt, .01)
    rnd = random.Random(5)
    cols = [0xd81a3a, 0x1a6ad8, 0xf2c21a, 0x2ac86a, 0xc83ad8, 0xf28a1a, 0x1a1a1a]
    for k in range(40):
        x = rnd.uniform(-1.05, 1.05); z = rnd.uniform(.2, 2.8)
        y = -.0 - (z - 1.5) * .15
        sculpt(f'hold{k}', [E((x, y - .02, z), 1, (rnd.uniform(.04, .09), .04, rnd.uniform(.03, .07)))], rt, mat(f'CW_Hold{k % 7}', cols[k % 7], 0, .6, ntex='sand_nrm.jpg', nstr=1.5), .006, uv=.05)
    rbox('mat', (2.6, 1.6, .25), (0, -.8, .125), mat('CW_Mat', 0x1a4aa8, 0, .7, ntex='fabric_gray_nrm.jpg'), rt, .05)
    stick('rope', (.6, -.1, 3.0), (.6, -.4, .25), .01, mat('CW_Rope', 0xf28a1a, 0, .7), rt, 6)
    lathe('chalk_bag', [(0, 0), (.06, 0), (.07, .12), (0, .12)], (-.9, -.6, .25), mat('CW_ChalkBag', 0x2a8a4a, 0, .8), rt, 24, close_top=False)
    cyl('chalk', .065, .005, (-.9, -.6, .34), mat('CW_Chalk', 0xf6f6f6, 0, .95), rt, 24)

# ================================================================ 8. rowing machine
def rowing_machine(rt):
    al = mat('RM_Alu', 0xc8ccd2, 1, .3, rtex='brushed_rgh.jpg')
    rbox('rail', (.08, 1.9, .05), (0, .2, .35), al, rt, .01, 3, (.08, 0, 0))
    rbox('front_leg', (.5, .08, .05), (0, -.75, .025), M_blackmatte(), rt, .02)
    rbox('rear_leg', (.4, .08, .05), (0, 1.15, .025), M_blackmatte(), rt, .02)
    stick('rear_post', (0, 1.15, .05), (0, 1.1, .44), .025, M_blackmatte(), rt, 8)
    stick('front_post', (0, -.75, .05), (0, -.7, .3), .03, M_blackmatte(), rt, 8)
    fw = node('flywheel', rt, (0, -.75, .45))
    cyl('fan_case', .26, .14, (-.07, 0, 0), M_blackmatte(), fw, 40, rot=(0, math.pi / 2, 0))
    fan = node('fan', fw, (0, 0, 0))
    for k in range(8): rbox(f'blade{k}', (.12, .01, .22), (0, 0, .11), mat('RM_Fan', 0x5a5a5e, .6, .3), fan, .004, 1, (k * .785, 0, 0)).location = (0, math.sin(k * .785) * .11, math.cos(k * .785) * .11)
    stick('monitor_arm', (0, -.65, .55), (0, -.45, 1.05), .015, M_blackmatte(), rt, 8)
    rbox('monitor', (.2, .03, .15), (0, -.43, 1.1), M_blackgloss(), rt, .015, 3, (.4, 0, 0))
    rbox('monitor_lcd', (.16, .002, .1), (0, -.447, 1.1), mat('RM_LCD', 0x1a3a1a, 0, .2, emit=0x3ac86a, emit_s=1), rt, .005, 2, (.4, 0, 0))
    for s in (-1, 1):
        rbox(f'footplate{s}', (.13, .3, .03), (s * .1, -.45, .3), M_blackmatte(), rt, .02, 3, (-.7, 0, 0))
        rbox(f'footstrap{s}', (.12, .03, .03), (s * .1, -.47, .33), mat('RM_Strap', 0x3a3a3e, 0, .5), rt, .01, 2, (-.7, 0, 0))
    seat = node('seat', rt, (0, 0, .43))
    rbox('seat_m', (.3, .3, .06), (0, 0, .03), mat('RM_Seat', 0x1a1a1a, 0, .5, ntex='leather_black_nrm.jpg'), seat, .03)
    hd = node('handle', rt, (0, -.6, .55))
    stick('handle_bar', (-.25, 0, 0), (.25, 0, 0), .016, M_rubber(), hd, 10)
    chain = node('chain', rt, (0, -.62, .5)); chain.scale = (1, .1, 1)
    stick('chain_m', (0, 0, 0), (0, 1, 0), .004, M_satin(), chain, 4)
    D = 2.0
    clip(seat, 'row', 'location', [(0, (0, -.1, .43)), (.6, (0, .55, .45)), (1.4, (0, -.1, .43)), (D, (0, -.1, .43))])
    clip(hd, 'row', 'location', [(0, (0, -.6, .55)), (.6, (0, .4, .7)), (1.4, (0, -.6, .55)), (D, (0, -.6, .55))])
    clip(chain, 'row', 'scale', [(0, (1, .02, 1)), (.6, (1, 1.0, 1)), (1.4, (1, .02, 1)), (D, (1, .02, 1))])
    clip(fan, 'row', 'rotation_euler', [(0, (0, 0, 0)), (D, (6 * math.pi, 0, 0))], linear=True)

# ================================================================ 9. spin bike
def spin_bike(rt):
    red = mat('SPB_Red', 0xc81a1a, .3, .3, coat=.6)
    rbox('front_foot', (.5, .08, .05), (0, -.45, .025), M_blackmatte(), rt, .02)
    rbox('rear_foot', (.5, .08, .05), (0, .45, .025), M_blackmatte(), rt, .02)
    stick('frame_low', (0, -.45, .05), (0, .45, .05), .035, red, rt, 10)
    stick('frame_up', (0, -.35, .05), (0, -.15, .85), .035, red, rt, 10)
    stick('frame_seat', (0, .35, .05), (0, .15, .75), .035, red, rt, 10)
    stick('frame_mid', (0, -.25, .45), (0, .25, .4), .03, red, rt, 10)
    fw = node('flywheel', rt, (0, -.35, .35))
    cyl('flywheel_m', .23, .05, (-.025, 0, 0), M_satin(), fw, 48, rot=(0, math.pi / 2, 0))
    for k in range(6): stick(f'fw_spoke{k}', (0, 0, 0), (0, math.cos(k * 1.05) * .2, math.sin(k * 1.05) * .2), .01, M_blackmatte(), fw, 6)
    rbox('fly_guard', (.07, .5, .4), (.06, -.35, .38), mat('SPB_Guard', 0x1a1a1a, 0, .3, coat=.5), rt, .1)
    cr = node('crank', rt, (0, 0, .35))
    cyl('chainring', .1, .01, (.04, 0, 0), M_satin(), cr, 40, rot=(0, math.pi / 2, 0))
    pedals = []
    for s in (-1, 1):
        stick(f'crank_arm{s}', (s * .05, 0, 0), (s * .07, 0, s * .17), .012, M_satin(), cr, 8)
        p = node(f'pedal{s}', cr, (s * .1, 0, s * .17))
        rbox(f'pedal_m{s}', (.08, .1, .02), (s * .03, 0, 0), M_blackmatte(), p, .006)
        pedals.append(p)
    stick('seat_post', (0, .15, .75), (0, .17, .95), .02, M_satin(), rt, 8)
    sculpt('saddle', [E((0, .15, .98), 1, (.08, .14, .03)), E((0, .03, .98), 1, (.035, .08, .025))], rt, mat('SPB_Saddle', 0x1a1a1a, 0, .5, ntex='leather_black_nrm.jpg'), .004, uv=.05)
    stick('bar_post', (0, -.15, .85), (0, -.2, 1.05), .02, M_satin(), rt, 8)
    tube('handlebar', [Vector((-.25, -.3, 1.05)), Vector((-.2, -.2, 1.08)), Vector((0, -.2, 1.05)), Vector((.2, -.2, 1.08)), Vector((.25, -.3, 1.05))], .016, M_rubber(), rt, 8)
    cyl('resistance_knob', .03, .04, (0, -.18, .87), red, rt, 16)
    rbox('phone_holder', (.1, .02, .16), (0, -.28, 1.12), M_blackmatte(), rt, .01, 2, (.3, 0, 0))
    D = 1.0
    clip(cr, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D, (2 * math.pi, 0, 0))], linear=True)
    for p in pedals: clip(p, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D, (-2 * math.pi, 0, 0))], linear=True)
    clip(fw, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D, (6 * math.pi, 0, 0))], linear=True)

# ================================================================ 10. kettlebell rack
def kettlebells(rt):
    rack = mat('KB_Rack', 0x1a1a1e, .5, .4)
    for z in (.15, .55):
        rbox(f'shelf{z}', (1.2, .35, .03), (0, 0, z), rack, rt, .01, 3, (.15, 0, 0))
    for s in (-1, 1): rbox(f'side{s}', (.04, .4, .75), (s * .6, 0, .375), rack, rt, .01)
    weights = [(4, 0xf2c21a), (8, 0x1a6ad8), (12, 0x2ac86a), (16, 0xf28a1a), (20, 0xd81a3a), (24, 0x8a3ac8)]
    for k, (w, c) in enumerate(weights):
        r = .07 + w * .0025; z = .17 if k < 3 else .57
        x = -.38 + (k % 3) * .38
        sphere(f'bell{k}', r, (x, 0, z + r), mat('KB_Iron', 0x2a2a2e, .5, .4, ntex='rough_metal.jpg'), rt, 32, 16, (1, 1, .9))
        torus(f'bell_handle{k}', r * .72, r * .16, (x, 0, z + r * 1.55), mat('KB_Iron', 0x2a2a2e, .5, .4), rt, 32, 8, (math.pi / 2, 0, 0), arc=math.pi, a0=0)
        cyl(f'bell_band{k}', r * 1.01, .02, (x, 0, z + r * .9), mat(f'KB_Color{k}', c, 0, .3, coat=.5), rt, 32)
        text_mesh(f'bell_kg{k}', f'{w}', .03, (x, -r * 1.0, z + r * .8), mat('KB_White', 0xffffff, 0, .4), rt, .0005, (math.pi / 2, 0, 0))
    rbox('floor_mat', (1.6, 1.0, .015), (0, -.5, .0075), mat('KB_Rubber', 0x2a2a2e, 0, .85, ntex='concrete_nrm.jpg', nstr=1.5), rt, .005)

# ================================================================ 11. jump rope
def jump_rope(rt):
    rp = node('rope_rig', rt, (0, 0, .9))
    for s in (-1, 1):
        h = node(f'handle{s}', rp, (s * .35, 0, 0), (0, s * .3, 0))
        cyl(f'handle_m{s}', .015, .15, (0, 0, -.15), mat('JR_Handle', 0x1a6ad8, 0, .3, coat=.6), h, 16)
        cyl(f'bearing{s}', .017, .015, (0, 0, 0), M_satin(), h, 16)
    swing = node('swing', rp, (0, 0, 0))
    pts = [Vector((math.cos(t) * .35, 0, -math.sin(t) * .85 * (1 if True else 1) )) for t in [i * math.pi / 20 for i in range(21)]]
    tube('rope', pts, .004, mat('JR_Rope', 0xf28a1a, 0, .4, coat=.4), swing, 6)
    D = .6
    clip(swing, 'jump', 'rotation_euler', [(0, (0, 0, 0)), (D, (2 * math.pi, 0, 0))], linear=True)
    clip(rp, 'jump', 'location', [(0, (0, 0, .9)), (D * .4, (0, 0, 1.05)), (D * .8, (0, 0, .9)), (D, (0, 0, .9))])

# ================================================================ 12. coach kit
def coach_kit(rt):
    rbox('bench', (.7, .35, .04), (0, 0, .45), M_walnut(), rt, .01)
    for k in range(4): stick(f'bench_leg{k}', ((k % 2 - .5) * .6, (k // 2 - .5) * .25, 0), ((k % 2 - .5) * .6, (k // 2 - .5) * .25, .43), .02, M_satin(), rt, 6)
    sw = node('stopwatch', rt, (-.15, 0, .48))
    cyl('sw_case', .045, .02, (0, 0, 0), M_satin(), sw, 40)
    cyl('sw_face', .04, .002, (0, 0, .02), mat('CK_Face', 0xf6f6f2, 0, .3), sw, 40)
    for k in range(12): rbox(f'sw_tick{k}', (.002, .008, .0006), (math.sin(k * .524) * .034, math.cos(k * .524) * .034, .0222), M_blackmatte(), sw, .0002, 1, (0, 0, -k * .524))
    cyl('sw_crown', .008, .012, (0, .05, .01), M_satin(), sw, 16, rot=(-math.pi / 2, 0, 0))
    torus('sw_loop', .01, .002, (0, .065, .01), M_satin(), sw, 12, 4, (math.pi / 2, 0, 0))
    hand = node('sw_hand', sw, (0, 0, .0228))
    rbox('sw_hand_m', (.0015, .034, .0008), (0, .015, 0), mat('CK_Red', 0xd81a1a, 0, .4), hand, .0003)
    wh = node('whistle', rt, (.08, .02, .48), (0, 0, .5))
    rbox('wh_body', (.05, .025, .025), (0, 0, .0125), mat('CK_Whistle', 0xf2c21a, .2, .3, coat=.6), wh, .01)
    cyl('wh_ball', .014, .025, (.018, 0, .0125), mat('CK_Whistle', 0xf2c21a, .2, .3), wh, 16, rot=(math.pi / 2, 0, 0))
    tube('lanyard', [Vector((.08, .02, .5)), Vector((.15, .1, .46)), Vector((.25, .05, .462)), Vector((.2, -.08, .462)), Vector((.08, .02, .5))], .003, mat('CK_Lanyard', 0x1a4aa8, 0, .6), rt, 4)
    lathe('cone', [(0, 0), (.05, 0), (.012, .08), (0, .08)], (.25, -.08, .47), mat('CK_Cone', 0xf28a1a, 0, .4), rt, 24)
    lathe('water', [(0, 0), (.035, 0), (.035, .2), (.015, .23), (0, .23)], (-.28, .05, .47), mat('CK_Bottle', 0xd8f0ff, 0, .05, transm=.8), rt, 24)
    D = 4.0
    clip(hand, 'tick', 'rotation_euler', [(i, (0, 0, -i * math.pi / 30)) for i in range(5)])

for _k in ('soccer_ball', 'badminton_set', 'ski_set', 'snowboard', 'archery_target', 'kayak', 'climbing_wall', 'rowing_machine', 'spin_bike',
           'kettlebells', 'jump_rope', 'coach_kit'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('soccer_ball', 'badminton_set', 'ski_set', 'snowboard', 'archery_target', 'kayak', 'climbing_wall',
                                            'rowing_machine', 'spin_bike', 'kettlebells', 'jump_rope', 'coach_kit')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
