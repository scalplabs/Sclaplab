"""Set A1: amusement park 'KURO LAND' (original design): entrance gate with lit letters and ticket booths, a two-deck
carousel with 20 galloping horses and two chariots, a 36 m Ferris wheel with 20 enclosed gondolas, a steel roller
coaster (~330 m: station, chain lift to 23 m, first drop, vertical loop, hill, turns) with a 4-car train,
snack stalls, a balloon cart, lamp posts with string lights, trees, benches.
Clips: 'illuminate' (bulbs, letters, string lights), 'spin' (carousel + horse bob, Ferris wheel with level gondolas),
'ride' (coaster train, one lap ~34 s, with a POV camera cam_ride on the front car), 'bob' (balloons),
'flythrough' (30 s: up to the gate -> through it -> around the carousel -> past the Ferris wheel -> up to the coaster).
Props also exported alone: ka_carousel ('spin'), ka_carousel_horse, ka_ferris_wheel_giant ('spin'),
ka_roller_coaster ('ride', cam_ride), ka_park_gate, ka_balloon_cart ('bob'), ka_snack_stall, ka_ticket_booth.
run: python3 a_set_themepark.py [name ...]"""
from lm_common import *
from a_nature2 import summer_tree

U = math.pi / 2
PAVE = lambda: mat('TpPave', 0xc9bba6, 0, .8)
PAVE2 = lambda: mat('TpPaveRed', 0xa8664e, 0, .8)
GRASSP = lambda: mat('TpGrass', 0x5d9a45, 0, .9)
WHITE = lambda: mat('TpWhite', 0xf4f1ea, 0, .45, coat=.3)
CREAM = lambda: mat('TpCream', 0xf1e3c4, 0, .5, coat=.2)
REDP = lambda: mat('TpRed', 0xc8283a, 0, .35, coat=.4)
BLUEP = lambda: mat('TpBlue', 0x2c5fb4, 0, .35, coat=.4)
YELP = lambda: mat('TpYellow', 0xf2c12e, 0, .35, coat=.4)
TEAL = lambda: mat('TpTeal', 0x2aa39a, 0, .35, coat=.4)
PINK = lambda: mat('TpPink', 0xef8fb2, 0, .4, coat=.3)
GOLDP = lambda: mat('TpGold', 0xdcae4a, 1, .25)
BRASS = lambda: mat('TpBrass', 0xd2a84e, 1, .2)
MIRROR = lambda: mat('TpMirror', 0xdfe6ee, 1, .06)
STEELP = lambda: mat('TpSteel', 0xb8bec6, .9, .3)
DARKP = lambda: mat('TpDark', 0x2a2c31, .6, .45)
TRACK = lambda: mat('TpTrackRed', 0xd23a2a, .5, .35)
SUPP = lambda: mat('TpSupport', 0xe9e6de, .4, .4)
WOODP = lambda: mat('TpWood', 0x8a5a32, 0, .6)
GLASSP = lambda: mat('TpGlass', 0xdfeef4, 0, .03, transm=1.0, ior=1.45)
BULB = lambda: M_glow('TpBulb', 0xffe2a8, 9)
BULBC = lambda: M_glow('TpBulbCool', 0xd6ecff, 8)
SIGNL = lambda: M_glow('TpSignLetters', 0xffd25a, 7)
PINKL = lambda: M_glow('TpPinkGlow', 0xff7fb8, 6)

def bulbs_ring(name, parent, R, z, n, r=.05, a0=0.0, a1=2 * math.pi, m=None):
    obs = []
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6
    for i in range(n):
        a = a0 + (a1 - a0) * (i / n if full else i / max(n - 1, 1))
        obs.append(sphere(f'{name}{i}', r, (R * math.cos(a), R * math.sin(a), z), m or BULB(), parent, 8, 6))
    return join(name, obs, parent)

# ------------------------------------------------------------------ carousel
BLANKETS = [0xc8283a, 0x2c5fb4, 0x2aa39a, 0xef8fb2, 0x7b4fb8, 0xf2a03a]
COATS = [0xf6f2ea, 0xf6f2ea, 0x2b2522, 0xd8c0a0, 0xf6f2ea, 0x8b5a3a]

def horse(rt, coat=0xf6f2ea, blanket=0xc8283a, gallop=1.0):
    """carousel horse, ~1.9 m nose to tail, faces +y, hooves near z 0 (pole through the saddle at origin x,y)"""
    C = mat(f'TpHorse{coat:06x}', coat, 0, .35, coat=.5)
    B = mat(f'TpBlanket{blanket:06x}', blanket, 0, .4, coat=.3)
    M = mat('TpMane', 0x6a5236 if coat != 0x2b2522 else 0xe8e2d4, 0, .6)
    G = GOLDP()
    z0 = .95
    sphere('hs_body', .32, (0, 0, z0), C, rt, 24, 16, (.82, 1.75, .95))
    sphere('hs_chest', .3, (0, .38, z0 + .05), C, rt, 20, 14, (.85, 1.0, 1.0))
    sphere('hs_rump', .31, (0, -.38, z0 + .02), C, rt, 20, 14, (.88, 1.0, .98))
    neck = node('hs_neck_n', rt, (0, .5, z0 + .18), (-.62, 0, 0))
    sphere('hs_neck', .17, (0, 0, .26), C, neck, 16, 12, (.9, 1.25, 1.9))
    head = node('hs_head_n', neck, (0, .08, .58), (.15, 0, 0))
    sphere('hs_head', .15, (0, .1, 0), C, head, 16, 12, (.8, 1.7, .9))
    sphere('hs_muzzle', .1, (0, .34, -.03), C, head, 14, 10, (.9, 1.0, .85))
    for s in (-1, 1):
        sphere(f'hs_eye{s}', .028, (s * .1, .15, .07), mat('TpEye', 0x141416, 0, .2, coat=1), head, 10, 8)
        sphere(f'hs_nostril{s}', .02, (s * .05, .43, -.02), mat('TpNose', 0x3a2a28, 0, .6), head, 8, 6)
        cyl(f'hs_ear{s}', .045, .14, (s * .07, -.05, .1), C, head, 10, r2=.005, rot=(-.3, s * .25, 0))
        torus(f'hs_bridle{s}', .1, .012, (0, .22, -.01), G, head, 24, 6, rot=(0, U, 0))
    stick('hs_rein', (-.13, .6, z0 + .55), (.13, .6, z0 + .55), .012, G, rt, 6)
    # mane: row of tufts along the neck top
    for k in range(8):
        t = k / 7
        sphere(f'hs_mane{k}', .07 - .02 * t, (0, -.08 + .12 * t, .1 + .55 * t), M, neck, 10, 8, (.55, 1.2, 1.0)).location.y += .1
    # saddle + blanket + pole collar
    box('hs_blanket', (.66, .62, .03), (0, -.02, z0 + .27), B, rt, bev=.02)
    for s in (-1, 1): box(f'hs_blanket_side{s}', (.03, .58, .34), (s * .29, -.02, z0 + .1), B, rt, bev=.015)
    sphere('hs_saddle', .2, (0, -.04, z0 + .3), mat('TpSaddle', 0x6b3a22, 0, .45, coat=.4), rt, 18, 10, (1.0, 1.3, .35))
    cyl('hs_saddle_horn', .04, .12, (0, .16, z0 + .3), G, rt, 12)
    for s in (-1, 1):
        stick(f'hs_stirrup_strap{s}', (s * .27, -.04, z0 + .25), (s * .3, -.04, z0 - .2), .01, G, rt, 6)
        torus(f'hs_stirrup{s}', .05, .012, (s * .3, -.04, z0 - .24), G, rt, 16, 6, rot=(0, U, 0))
        for k in range(3): sphere(f'hs_jewel{s}{k}', .03, (s * .31, -.2 + k * .16, z0 + .12), mat('TpJewel', (0xd02040, 0x30a0e0, 0x40c060)[k], 0, .1, coat=1), rt, 10, 8)
    # legs (two-segment tubes), front legs raised in a gallop
    def leg(nm, hip, knee, hoof):
        tube(nm, [Vector(hip), Vector(knee), Vector(hoof)], .065, C, rt, 10)
        sphere(nm + '_hoof', .07, hoof, mat('TpHoof', 0x3a302a, 0, .5), rt, 12, 8, (.9, 1.2, .8))
    for s in (-1, 1):
        leg(f'hs_fleg{s}', (s * .16, .42, z0 - .12), (s * .17, .7, z0 - .3 + .1 * gallop), (s * .17, .58, z0 - .62 + .15 * gallop))
        leg(f'hs_bleg{s}', (s * .17, -.42, z0 - .12), (s * .18, -.55, z0 - .55), (s * .17, -.72 - .12 * gallop, z0 - .85))
    tail = [Vector((0, -.6, z0 + .1)), Vector((0, -.82, z0 + .05)), Vector((0, -.95, z0 - .2)), Vector((0, -.92, z0 - .45))]
    tube('hs_tail', tail, .06, M, rt, 10)
    for k in range(5): tube(f'hs_tail_strand{k}', [p + Vector(((k - 2) * .02, -.01 * k, -.02 * k)) for p in tail[1:]], .025, M, rt, 6)

def horse_prop(rt):
    horse(rt)
    cyl('hp_pole', .035, 2.4, (0, 0, -.2), BRASS(), rt, 16)
    for z in (.1, 2.1): torus(f'hp_twist{z}', .045, .01, (0, 0, z), BRASS(), rt, 16, 6)

def chariot(rt, col=0x2c5fb4):
    m = mat(f'TpChariot{col:06x}', col, 0, .35, coat=.4)
    box('ch_floor', (1.5, 1.1, .1), (0, 0, .15), WOODP(), rt, bev=.02)
    box('ch_back', (1.5, .14, 1.0), (0, -.5, .65), m, rt, bev=.05)
    box('ch_seat', (1.4, .45, .1), (0, -.25, .55), REDP(), rt, bev=.03)
    for s in (-1, 1):
        mb = MB()
        pts = [(s * .74, -.55, .2), (s * .74, .55, .2), (s * .74, .5, .8), (s * .74, -.1, .95), (s * .74, -.55, 1.15)]
        box(f'ch_side{s}', (.08, 1.1, .55), (s * .72, 0, .48), m, rt, bev=.03)
        torus(f'ch_scroll{s}', .22, .04, (s * .77, .3, .55), GOLDP(), rt, 24, 8, rot=(0, U, 0), arc=4.5)
        sphere(f'ch_swan{s}', .12, (s * .72, .55, .85), WHITE(), rt, 14, 10, (.6, 1.0, 1.4))
    box('ch_front', (1.5, .1, .5), (0, .52, .4), m, rt, bev=.04)
    torus('ch_trim', .55, .025, (0, -.5, 1.15), GOLDP(), rt, 32, 6, rot=(U, 0, 0), arc=math.pi)

def carousel(rt, with_glow=True):
    """r 8.4 m, top finial ~9 m; node cr_spin rotates (canopy, column, deck, riders)"""
    lathe('cr_base', [(0, 0), (8.4, 0), (8.4, .32), (8.1, .36), (0, .36)], (0, 0, 0), CREAM(), rt, 96, close_bot=False)
    lathe('cr_base_band', [(8.42, .06), (8.46, .06), (8.46, .26), (8.42, .26)], (0, 0, 0), REDP(), rt, 96, close_top=False, close_bot=False)
    for k in range(3): box(f'cr_step{k}', (2.6, .45, .12), (0, -8.6 - k * .45 + .45, .12 * (3 - k) - .06), CREAM(), rt)
    sp = node('cr_spin', rt, (0, 0, 0))
    cyl('cr_deck', 7.9, .14, (0, 0, .38), WOODP(), sp, 96)
    for k in range(48):
        a = 2 * math.pi * k / 48
        box(f'cr_plank{k}', (.03, 7.8, .006), (0, 0, .523), mat('TpPlankLine', 0x5e3c20, 0, .7), sp, rot=(0, 0, a)) if k < 24 else None
    torus('cr_deck_edge', 7.9, .07, (0, 0, .45), GOLDP(), sp, 96, 8)
    # centre column: mirrors and painted panels
    cyl('cr_core', 1.7, 4.6, (0, 0, .52), CREAM(), sp, 48)
    for k in range(12):
        a = 2 * math.pi * k / 12; c, s_ = math.cos(a), math.sin(a)
        p = box(f'cr_core_panel{k}', (.86, .04, 2.6), (1.71 * c, 1.71 * s_, 2.2), MIRROR() if k % 2 else mat('TpPanelArt', 0x9cc4d8, 0, .5), sp, rot=(0, 0, a + U))
        box(f'cr_core_frame{k}', (.95, .05, .08), (1.73 * c, 1.73 * s_, 3.55), GOLDP(), sp, rot=(0, 0, a + U))
        box(f'cr_core_frameb{k}', (.95, .05, .08), (1.73 * c, 1.73 * s_, .87), GOLDP(), sp, rot=(0, 0, a + U))
        cyl(f'cr_core_pil{k}', .06, 3.2, (1.74 * math.cos(a + .26), 1.74 * math.sin(a + .26), .6), GOLDP(), sp, 10)
    # ceiling + canopy
    cyl('cr_ceiling', 8.1, .12, (0, 0, 5.1), mat('TpCeiling', 0xf3d9a8, 0, .6), sp, 96)
    for k in range(24):
        a = 2 * math.pi * k / 24
        stick(f'cr_rafter{k}', (1.7 * math.cos(a), 1.7 * math.sin(a), 5.08), (8.0 * math.cos(a), 8.0 * math.sin(a), 5.08), .05, GOLDP(), sp, 6)
    for k in range(16):
        a = 2 * math.pi * (k + .5) / 16; c, s_ = math.cos(a), math.sin(a)
        ln = lathe(f'cr_canopy{k}', [(8.3, 0), (8.35, .05), (4.5, 1.4), (1.0, 2.6), (0, 2.75)], (0, 0, 5.2), (REDP(), WHITE())[k % 2], sp, 64)
        break
    # striped canopy: 16 alternating wedges
    import bmesh
    for k in range(16):
        bm = bmesh.new()
        a0, a1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
        prof = [(8.36, 5.21), (4.5, 6.61), (1.0, 7.81), (.05, 7.96)]
        rows = []
        for (r, z) in prof:
            rows.append([bm.verts.new((r * math.cos(a0 + (a1 - a0) * j / 4), r * math.sin(a0 + (a1 - a0) * j / 4), z)) for j in range(5)])
        for i in range(len(rows) - 1):
            for j in range(4): bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
        o = from_bm(f'cr_stripe{k}', bm, (REDP(), WHITE())[k % 2], sp); shade(o, True, 40)
    bpy.data.objects.remove(ln, do_unlink=True)
    # scalloped valance with mirrors and bulbs
    for k in range(32):
        a = 2 * math.pi * (k + .5) / 32; c, s_ = math.cos(a), math.sin(a)
        box(f'cr_val{k}', (1.58, .06, .7), (8.32 * c, 8.32 * s_, 4.95), (CREAM(), GOLDP())[0], sp, rot=(0, 0, a + U))
        cyl(f'cr_scallop{k}', .46, .05, (8.35 * c, 8.35 * s_, 4.66), (BLUEP(), TEAL())[k % 2], sp, 24, rot=(U, 0, a + U))
        sphere(f'cr_val_mirror{k}', .16, (8.37 * c, 8.37 * s_, 5.0), MIRROR(), sp, 12, 8, (1, .25, 1)).rotation_euler = (0, 0, a + U)
    torus('cr_val_top', 8.34, .06, (0, 0, 5.3), GOLDP(), sp, 96, 8)
    bg = node('cr_bulbs', sp, (0, 0, 0))
    bulbs_ring('cr_bulbs_val', bg, 8.42, 5.18, 64)
    bulbs_ring('cr_bulbs_ceiling', bg, 6.0, 5.02, 40, .045)
    bulbs_ring('cr_bulbs_ceiling2', bg, 3.6, 5.02, 28, .045)
    for k in range(16):
        a = 2 * math.pi * (k + .5) / 16
        for j in range(5):
            r = 8.2 - j * 1.6; z = 5.25 + (8.36 - r) / 3.86 * 1.4 if r > 4.5 else 6.61 + (4.5 - r) / 3.5 * 1.2
            sphere(f'cr_bulb_rib{k}_{j}', .05, (r * math.cos(a), r * math.sin(a), z + .06), BULB(), bg, 8, 6)
    if with_glow: glow_on(bg, .5)
    # top: drum + cupola + flag
    cyl('cr_drum', .9, .7, (0, 0, 7.85), CREAM(), sp, 32)
    lathe('cr_cupola', [(1.0, 0), (.95, .2), (.5, .7), (.1, 1.0), (.04, 1.2)], (0, 0, 8.55), GOLDP(), sp, 32)
    cyl('cr_flagpole', .03, 1.4, (0, 0, 9.6), GOLDP(), sp, 8)
    fl = box('cr_flag', (.02, .7, .4), (0, .37, 10.75), mat('TpFlag', 0xc8283a, 0, .7, double=True), sp)
    # riders: 2 rings of horses on poles + 2 chariots
    k = 0
    for ring, n, R in ((0, 12, 6.7), (1, 8, 4.7)):
        for i in range(n):
            a = 2 * math.pi * (i + ring * .5) / n
            if ring == 1 and i in (0, 4):
                ch = node(f'cr_chariot{i}', sp, (R * math.cos(a), R * math.sin(a), .52), (0, 0, a))
                chariot(ch, (0x2c5fb4, 0xc8283a)[i // 4]); continue
            px, py = R * math.cos(a), R * math.sin(a)
            cyl(f'cr_pole{k}', .035, 4.6, (px, py, .52), BRASS(), sp, 12)
            for z in (.62, 5.0): cyl(f'cr_pole_cap{k}{z}', .07, .08, (px, py, z), BRASS(), sp, 12)
            hn = node(f'cr_horse{k}', sp, (px, py, .55), (0, 0, a))   # faces +y local = tangent (counter-clockwise travel)
            horse(hn, COATS[k % 6], BLANKETS[(k * 5) % 6], .6 + .4 * (k % 2))
            ph = (k * .37) % 1.0
            keys = []
            for j in range(41):
                t = 20.0 * j / 40
                keys.append((t, (px, py, .55 + .35 + .35 * math.sin(2 * math.pi * (t / 2.5 + ph)))))
            clip(hn, 'spin', 'location', keys)
            k += 1
    clip(sp, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (20.0, (0, 0, 2 * math.pi))], linear=True)
    # fence ring with gate
    for i in range(40):
        a = 2 * math.pi * i / 40
        if abs(math.atan2(math.sin(a + U), math.cos(a + U))) < .17: continue
        cyl(f'cr_fence_post{i}', .05, 1.0, (10.2 * math.cos(a), 10.2 * math.sin(a), 0), GOLDP(), rt, 10)
    torus('cr_fence_rail', 10.2, .04, (0, 0, 1.0), GOLDP(), rt, 120, 6, arc=2 * math.pi - .34, a0=-U + .17)
    torus('cr_fence_rail2', 10.2, .03, (0, 0, .55), GOLDP(), rt, 120, 6, arc=2 * math.pi - .34, a0=-U + .17)
carousel.keep_origin = True

def carousel_prop(rt):
    carousel(rt); finish(1.5)
carousel_prop.keep_origin = True

# ------------------------------------------------------------------ Ferris wheel
def ferris(rt, R=16.0, N=20):
    """axle along x at z H; wheel turns 1 rev / 60 s; gondolas stay level"""
    H = R + 3.2
    SB = 1.4   # half spacing of the two rims
    # base deck, stairs, operator booth
    box('fw_deck', (12, 9, .6), (0, 0, .3), CREAM(), rt, bev=.05)
    box('fw_deck_top', (11.8, 8.8, .04), (0, 0, .62), mat('TpDeckTop', 0x8b8f98, .2, .6), rt)
    for k in range(4): box(f'fw_step{k}', (3.0, .4, .15), (0, -4.7 - k * .4, .6 - .15 * (k + 1) + .075), CREAM(), rt)
    box('fw_booth', (1.8, 1.6, 2.3), (4.4, -2.8, 1.79), BLUEP(), rt, bev=.05)
    box('fw_booth_win', (1.82, 1.2, .9), (4.4, -2.75, 2.2), GLASSP(), rt)
    box('fw_booth_roof', (2.1, 1.9, .15), (4.4, -2.8, 3.0), WHITE(), rt, bev=.04)
    # A-frame legs (two per side), cross ties
    for sx in (-1, 1):
        x = sx * (SB + 1.2)
        for sy in (-1, 1):
            stick(f'fw_leg{sx}{sy}', (x * 1.6, sy * 7.5, .6), (x, 0, H), .32, SUPP(), rt, 16)
            stick(f'fw_leg_brace{sx}{sy}', (x * 1.5, sy * 5.6, 4.5), (x * 1.5, 0, 4.5), .14, SUPP(), rt, 10)
        for z in (4.5, 10.5):
            f = 1 - (z - .6) / (H - .6)
            stick(f'fw_tie{sx}{z}', (x * (1.6 - .6 * (1 - f)), -7.5 * f, z), (x * (1.6 - .6 * (1 - f)), 7.5 * f, z), .12, SUPP(), rt, 10)
        cyl(f'fw_bearing{sx}', .7, .6, (x, 0, H), DARKP(), rt, 24, rot=(0, U, 0))
    cyl('fw_axle', .3, 2 * (SB + 1.6), (-(SB + 1.6), 0, H), STEELP(), rt, 20, rot=(0, U, 0))
    wh = node('fw_wheel', rt, (0, 0, H))
    cyl('fw_hub', 1.1, 2 * SB + .4, (-(SB + .2), 0, 0), WHITE(), wh, 32, rot=(0, U, 0))
    for sx in (-1, 1):
        x = sx * SB
        torus(f'fw_rim{sx}', R, .16, (x, 0, 0), SUPP(), wh, 160, 10, rot=(0, U, 0))
        torus(f'fw_rim_inner{sx}', R * .78, .11, (x, 0, 0), SUPP(), wh, 140, 8, rot=(0, U, 0))
        sp = []
        for k in range(N * 2):
            a = 2 * math.pi * k / (N * 2)
            sp.append(stick(f'fw_spoke{sx}_{k}', (x * .55, .9 * math.cos(a), .9 * math.sin(a)), (x, R * math.cos(a), R * math.sin(a)), .045, STEELP(), wh, 6))
        bpy.context.view_layer.update(); join(f'fw_spokes{sx}', sp, wh)
        tr = []
        for k in range(N):
            a0, a1 = 2 * math.pi * k / N, 2 * math.pi * (k + 1) / N
            tr.append(stick(f'fw_truss{sx}_{k}', (x, R * .78 * math.cos(a0), R * .78 * math.sin(a0)), (x, R * math.cos(a1), R * math.sin(a1)), .05, SUPP(), wh, 6))
        bpy.context.view_layer.update(); join(f'fw_truss{sx}', tr, wh)
    cr = []
    for k in range(N):
        a = 2 * math.pi * k / N
        cr.append(stick(f'fw_cross{k}', (-SB, R * math.cos(a), R * math.sin(a)), (SB, R * math.cos(a), R * math.sin(a)), .07, STEELP(), wh, 8))
    bpy.context.view_layer.update(); join('fw_crossbars', cr, wh)
    bg = node('fw_bulbs', wh, (0, 0, 0))
    for sx in (-1, 1):
        bl = []
        for k in range(120):
            a = 2 * math.pi * k / 120
            bl.append(sphere(f'fw_b{sx}_{k}', .07, (sx * (SB + .18), (R + .05) * math.cos(a), (R + .05) * math.sin(a)), (BULB(), PINKL(), BULBC())[k % 3], bg, 6, 4))
        bl += [sphere(f'fw_bs{sx}_{k}', .05, (sx * (SB * .8 + .1), (.9 + (R - .9) * j / 6) * math.cos(2 * math.pi * k / 10), (.9 + (R - .9) * j / 6) * math.sin(2 * math.pi * k / 10)), BULBC(), bg, 6, 4)
               for k in range(10) for j in range(1, 7)]
        join(f'fw_bulbs{sx}', bl, bg)
    glow_on(bg, .8)
    cols = [0xc8283a, 0x2c5fb4, 0xf2c12e, 0x2aa39a, 0xef8fb2]
    for k in range(N):
        a = 2 * math.pi * k / N
        g = node(f'fw_gondola{k}', wh, (0, R * math.cos(a), R * math.sin(a)))
        m = mat(f'TpGond{cols[k % 5]:06x}', cols[k % 5], .2, .3, coat=.5)
        cyl(f'fwg_hang{k}', .05, .7, (0, 0, -.7), STEELP(), g, 8)
        cyl(f'fwg_roof{k}', .95, .25, (0, 0, -.9), m, g, 24, r2=.3)
        cyl(f'fwg_cabin_top{k}', .95, .15, (0, 0, -1.05), m, g, 24)
        cyl(f'fwg_glass{k}', .92, 1.15, (0, 0, -2.2), GLASSP(), g, 24)
        for j in range(8):
            b = 2 * math.pi * j / 8
            cyl(f'fwg_mull{k}_{j}', .035, 1.15, (.93 * math.cos(b), .93 * math.sin(b), -2.2), m, g, 6)
        cyl(f'fwg_floor{k}', .95, .3, (0, 0, -2.5), m, g, 24)
        cyl(f'fwg_seat{k}', .75, .4, (0, 0, -2.2), mat('TpGondSeat', 0xf1e3c4, 0, .7), g, 24)
        sphere(f'fwg_lamp{k}', .06, (0, 0, -1.1), BULB(), g, 8, 6)
        clip(g, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (60.0, (-2 * math.pi, 0, 0))], linear=True)
    clip(wh, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (60.0, (2 * math.pi, 0, 0))], linear=True)
    box('fw_sign_board', (6.2, .15, 1.1), (0, -4.42, 2.3), BLUEP(), rt, bev=.04)
    cyl('fw_sign_post_l', .06, 1.8, (-2.6, -4.42, .62), WHITE(), rt, 8); cyl('fw_sign_post_r', .06, 1.8, (2.6, -4.42, .62), WHITE(), rt, 8)
    text('fw_sign', 'KURO WHEEL', .7, (0, -4.52, 2.05), SIGNL(), rt, .05)
ferris.keep_origin = True

def ferris_prop(rt): ferris(rt); finish(1.5)
ferris_prop.keep_origin = True

# ------------------------------------------------------------------ roller coaster
def catmull(P, n=10):
    out = []; N = len(P)
    for i in range(N):
        p0, p1, p2, p3 = P[i - 1], P[i], P[(i + 1) % N], P[(i + 2) % N]
        for k in range(n):
            t = k / n
            out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out

def coaster_path():
    V = Vector
    ctrl = [V((0, -26, 1.2)), V((0, -18, 1.2)), V((0, -11, 1.4)), V((0, -6, 3.5)), V((0, 4, 13.5)), V((0, 11, 21.0)),
            V((0, 15, 23.0)), V((0, 18.5, 22.2)), V((0, 23, 15)), V((0, 27.5, 5)), V((0, 31.5, 2.0))]
    # vertical loop (R 7) with a 2.4 m sideways shift
    L = []
    R, cy, cz = 7.0, 39.0, 2.0 + 7.0
    for i in range(1, 24):
        th = -U + 2 * math.pi * i / 24
        L.append(V((-2.4 * i / 24, cy + R * math.cos(th) * (1 if True else 1), cz + R * math.sin(th))))
    # cos(-90)=0 at start, so start point is y=cy; push the loop start forward: map angle so loop enters going +y
    L = [V((p.x, cy + (p.y - cy), p.z)) for p in L]
    rest_ = [V((-2.4, 42.5, 2.2)), V((-2.4, 49, 2.6)), V((-5, 57, 4)), V((-12, 62, 5.5)), V((-20, 60, 7)), V((-24.5, 53, 9)),
             V((-25, 45, 12.5)), V((-25, 38, 13)), V((-25, 31, 9)), V((-23, 23, 5)), V((-17.5, 16, 4.5)), V((-12.5, 8, 6)),
             V((-10, -1, 7)), V((-10, -11, 4)), V((-11, -21, 2.6)), V((-8.5, -30, 2)), V((-4, -34.5, 1.5)), V((0, -33, 1.25))]
    ctrl += [V((0, 34.5, 2.0))]
    P = [Vector((-p.x, p.y, p.z)) for p in ctrl + L + rest_]   # mirrored: circuit runs to +x
    return catmull(P, 8)

def frames(pts):
    """per-point yaw, pitch (unwrapped) from tangents; yaw 0 = +y"""
    N = len(pts); out = []
    prev_yaw, prev_p = None, None
    for i in range(N):
        t = (pts[(i + 1) % N] - pts[i - 1]).normalized()
        h = math.hypot(t.x, t.y)
        yaw = math.atan2(-t.x, t.y) if h > .25 else prev_yaw
        if prev_yaw is not None:
            while yaw - prev_yaw > math.pi: yaw -= 2 * math.pi
            while yaw - prev_yaw < -math.pi: yaw += 2 * math.pi
            if abs(yaw - prev_yaw) > 2.0: yaw = prev_yaw     # reversed heading over the loop top
        d = Vector((-math.sin(yaw), math.cos(yaw), 0))
        p = math.atan2(t.z, t.dot(d))
        if prev_p is not None:
            while p - prev_p > math.pi: p -= 2 * math.pi
            while p - prev_p < -math.pi: p += 2 * math.pi
        out.append((yaw, p)); prev_yaw, prev_p = yaw, p
    return out

def basis(yaw, p):
    side = Vector((math.cos(yaw), math.sin(yaw), 0))
    fwd = Vector((-math.sin(yaw) * math.cos(p), math.cos(yaw) * math.cos(p), math.sin(p)))
    up = fwd.cross(side).normalized() * -1
    if up.z < 0 and abs(p) < .5: up = -up
    return side, fwd, side.cross(fwd).normalized()

def coaster_car(rt, k, lead=False):
    m = (REDP(), YELP())[k % 2]
    box('cc_chassis', (1.3, 2.1, .25), (0, 0, .35), DARKP(), rt, bev=.04)
    box('cc_body', (1.36, 2.0, .55), (0, -.05, .72), m, rt, bev=.12)
    if lead:
        sphere('cc_nose', .7, (0, .95, .65), m, rt, 24, 14, (.95, .75, .55))
        text('cc_num', 'KURO', .2, (0, 1.45, .7), WHITE(), rt, .02, rot=(U, 0, math.pi))
    for j, y in enumerate((.35, -.55)):
        box(f'cc_seat{j}', (1.1, .5, .12), (0, y, .82), mat('TpCoasterSeat', 0x1e2430, 0, .7), rt, bev=.04)
        box(f'cc_back{j}', (1.1, .12, .6), (0, y - .27, 1.1), mat('TpCoasterSeat', 0x1e2430, 0, .7), rt, bev=.05)
        stick(f'cc_lapbar{j}', (-.42, y + .3, 1.08), (.42, y + .3, 1.08), .035, STEELP(), rt, 10)
        for sx in (-1, 1): stick(f'cc_lapbar_arm{j}{sx}', (sx * .42, y + .3, 1.08), (sx * .5, y - .05, .9), .03, STEELP(), rt, 8)
    for sx in (-1, 1):
        for y in (.75, -.75):
            cyl(f'cc_wheel{sx}{y}', .14, .12, (sx * .62, y, .12), DARKP(), rt, 16, rot=(0, U, 0))
    box('cc_stripe', (1.38, 1.6, .06), (0, -.1, .86), WHITE(), rt)

def coaster(rt, glow=True, cam=True):
    pts = coaster_path()
    # resample at ~0.5 m
    L = [0.0]
    for i in range(1, len(pts) + 1): L.append(L[-1] + (pts[i % len(pts)] - pts[i - 1]).length)
    total = L[-1]; ds = .5; S = []
    j = 0
    for k in range(int(total / ds)):
        s = k * ds
        while L[j + 1] < s: j += 1
        f = (s - L[j]) / max(L[j + 1] - L[j], 1e-6)
        S.append(pts[j].lerp(pts[(j + 1) % len(pts)], f))
    FR = frames(S)
    N = len(S)
    BS = [basis(y, p) for y, p in FR]
    RL, RR, SP = [], [], []
    for i in range(N):
        side, fwd, up = BS[i]
        RL.append(S[i] + side * .55); RR.append(S[i] - side * .55); SP.append(S[i] - up * .42)
    tube('rc_rail_l', RL, .065, TRACK(), rt, 8, closed=True)
    tube('rc_rail_r', RR, .065, TRACK(), rt, 8, closed=True)
    tube('rc_spine', SP, .2, TRACK(), rt, 12, closed=True)
    ties = []
    for i in range(0, N, 2):
        ties.append(stick(f'rc_tie_l{i}', RL[i], SP[i], .035, TRACK(), rt, 6))
        ties.append(stick(f'rc_tie_r{i}', RR[i], SP[i], .035, TRACK(), rt, 6))
    bpy.context.view_layer.update(); join('rc_ties', ties, rt)
    # chain on the lift hill
    chain = [S[i] + BS[i][2] * -.05 for i in range(N) if -9 < S[i].y < 17 and abs(S[i].x) < .3 and S[i].z > 1.6]
    if len(chain) > 2: tube('rc_chain', chain, .05, DARKP(), rt, 6)
    # supports every ~5 m where the track is up; skip loop interior except its base
    sup = []
    for i in range(0, N, 10):
        p = S[i]
        if p.z < 1.8: continue
        if 31 < p.y < 47 and p.x < 3 and p.z > 3.0: continue
        side, fwd, up = BS[i]
        if up.z < .5: continue
        b = p - up * .62
        sup.append(stick(f'rc_col{i}', (b.x, b.y, 0), b, .2 if p.z > 10 else .15, SUPP(), rt, 10))
        sup.append(cyl(f'rc_foot{i}', .45, .25, (b.x, b.y, 0), mat('TpFooting', 0xb5b0a6, 0, .8), rt, 12))
        if p.z > 9:
            sup.append(stick(f'rc_colb{i}', (b.x + side.x * 2.8, b.y + side.y * 2.8, 0), b - Vector((0, 0, 1.5)), .12, SUPP(), rt, 8))
    bpy.context.view_layer.update(); join('rc_supports', sup, rt)
    # loop support legs at its base
    for sx in (-1, 1):
        stick(f'rc_loopfoot{sx}', (1.2 + sx * 2.5, 39, 0), (1.2, 39, 1.2), .2, SUPP(), rt, 10)
    # station building
    box('rc_platform', (5.0, 14, .9), (-3.4, -19, .45), CREAM(), rt, bev=.04)
    box('rc_platform_edge', (.2, 14, .06), (-.95, -19, .93), YELP(), rt)
    for y in (-25.5, -12.5):
        for x in (-1.3, -5.6): cyl(f'rc_st_col{x}{y}', .14, 4.0, (x, y, .9), WHITE(), rt, 12)
    box('rc_st_roof', (7.5, 15, .25), (-2.4, -19, 5.0), BLUEP(), rt, bev=.05)
    box('rc_st_fascia', (7.6, .3, .9), (-2.4, -11.4, 4.6), WHITE(), rt)
    text('rc_st_sign', 'KURO COASTER', .62, (-2.4, -11.56, 4.35), SIGNL(), rt, .05, rot=(U, 0, math.pi))
    for k in range(6):
        stick(f'rc_queue{k}', (-2.5, -25 + k * 2.2, 1.9), (-5.4, -25 + k * 2.2, 1.9), .04, STEELP(), rt, 8)
        cyl(f'rc_qpost{k}', .05, 1.0, (-2.5, -25 + k * 2.2, .9), STEELP(), rt, 8)
    for k in range(4): box(f'rc_pstep{k}', (.4, 3.0, .225 * (k + 1)), (-6.1 - .4 * (3 - k), -19, .1125 * (k + 1)), CREAM(), rt)
    if glow:
        bg = node('rc_bulbs', rt, (0, 0, 0))
        bl = [sphere(f'rc_bl{i}', .05, tuple(RL[i] + BS[i][0] * .1), BULBC(), bg, 6, 4) for i in range(0, N, 6)]
        bl += [sphere(f'rc_br{i}', .05, tuple(RR[i] - BS[i][0] * .1), BULBC(), bg, 6, 4) for i in range(0, N, 6)]
        join('rc_bulbs_m', bl, bg); glow_on(bg, 1.2)
    # ride timing: lift 3 m/s, gravity after the crest, brakes in the station
    crest = max(range(N), key=lambda i: S[i].z); zc = S[crest].z
    T = [0.0]
    for i in range(1, N + 1):
        p = S[i % N]
        if i <= crest: v = 3.0 if p.y > -9 else 2.5
        else: v = max(2.5, .93 * math.sqrt(max(9.0 + 2 * 9.81 * (zc - p.z), 0)))
        if i > crest and p.y < -10 and abs(p.x) < .5: v = min(v, 4.0)
        T.append(T[-1] + ds / v)
    lap = T[-1]
    cars = []
    for c in range(4):
        cn = node(f'rc_car{c}', rt, tuple(S[0]))
        coaster_car(cn, c, c == 0); cars.append(cn)
    if cam:
        cr = node('cam_ride', cars[0], (0, .3, 1.8), (U - .1, 0, 0))
        node('cam_lens', cr, (0, 0, 0), (-math.pi / 2, 0, 0))
    def at(s):
        s %= total; i = int(s / ds); f = s / ds - i
        a, b = S[i % N], S[(i + 1) % N]
        y0, p0 = FR[i % N]; y1, p1 = FR[(i + 1) % N]
        if (i + 1) % N == 0: y1, p1 = y1 + round((y0 - y1) / (2 * math.pi)) * 2 * math.pi, p1 + round((p0 - p1) / (2 * math.pi)) * 2 * math.pi
        return a.lerp(b, f), y0 + (y1 - y0) * f, p0 + (p1 - p0) * f
    def s_at(t):
        t %= lap; lo, hi = 0, N
        while lo < hi - 1:
            mid = (lo + hi) // 2
            if T[mid] <= t: lo = mid
            else: hi = mid
        return (lo + (t - T[lo]) / max(T[lo + 1] - T[lo], 1e-6)) * ds
    for c, cn in enumerate(cars):
        kl, kr = [], []; uy, up_ = None, None
        steps = int(lap / .1) + 1
        for j in range(steps + 1):
            t = min(j * .1, lap)
            s = s_at(t) + 2.0 * 2.5 - c * 2.5
            p, yw, pt = at(s)
            if uy is not None:
                yw += round((uy - yw) / (2 * math.pi)) * 2 * math.pi
                pt += round((up_ - pt) / (2 * math.pi)) * 2 * math.pi
            uy, up_ = yw, pt
            kl.append((t, tuple(p))); kr.append((t, (pt, 0, yw)))
        clip(cn, 'ride', 'location', kl)
        clip(cn, 'ride', 'rotation_euler', kr)
    return S
coaster.keep_origin = True

def coaster_prop(rt): coaster(rt); finish(2.0)
coaster_prop.keep_origin = True

# ------------------------------------------------------------------ gate, booths, stalls
def ticket_booth(rt, col=0xc8283a):
    m = mat(f'TpBooth{col:06x}', col, 0, .35, coat=.4)
    box('tb_base', (2.2, 1.8, 1.0), (0, 0, .5), m, rt, bev=.04)
    box('tb_counter', (2.3, .5, .08), (0, -.95, 1.04), WOODP(), rt, bev=.02)
    for x in (-1.0, 1.0): box(f'tb_post{x}', (.18, 1.8, 1.5), (x, 0, 1.8), WHITE(), rt, bev=.03)
    box('tb_glass', (1.8, .04, 1.3), (0, -.85, 1.75), GLASSP(), rt)
    box('tb_back', (2.2, .1, 1.5), (0, .85, 1.8), m, rt)
    box('tb_hole', (.5, .06, .25), (0, -.86, 1.2), DARKP(), rt)
    lathe('tb_roof', [(1.6, 0), (1.55, .1), (.1, 1.2), (0, 1.25)], (0, 0, 2.55), m, rt, 4).rotation_euler = (0, 0, math.pi / 4)
    cyl('tb_roof_ball', .12, .25, (0, 0, 3.8), GOLDP(), rt, 12)
    text('tb_sign', 'TICKETS', .3, (0, -.92, 2.3), SIGNL(), rt, .03)
    bg = node('tb_bulbs', rt, (0, 0, 0))
    bl = [sphere(f'tb_b{i}', .04, (-1.05 + 2.1 * i / 9, -.92, 2.58), BULB(), bg, 6, 4) for i in range(10)]
    join('tb_bulbs_m', bl, bg); glow_on(bg, .4)

def ticket_booth_prop(rt): ticket_booth(rt); finish(1.0)

def park_gate(rt):
    """entrance arch ~14 m wide x 11 m tall, facing -y"""
    for s in (-1, 1):
        x = s * 7.0
        cyl(f'pg_tower{s}', 1.6, 7.5, (x, 0, 0), CREAM(), rt, 32)
        for k in range(8):
            cyl(f'pg_tstripe{s}{k}', 1.62, .35, (x, 0, .6 + k * .85), (REDP(), CREAM())[k % 2], rt, 32)
        torus(f'pg_tring{s}', 1.75, .1, (x, 0, 7.5), GOLDP(), rt, 48, 8)
        lathe(f'pg_dome{s}', [(1.85, 0), (1.8, .4), (1.2, 1.6), (.4, 2.6), (.08, 3.1), (0, 3.15)], (x, 0, 7.5), BLUEP(), rt, 32)
        cyl(f'pg_fpole{s}', .04, 1.6, (x, 0, 10.6), GOLDP(), rt, 8)
        box(f'pg_flag{s}', (.02, 1.0, .55), (x, .52, 11.85), mat('TpFlagY', 0xf2c12e, 0, .7, double=True), rt)
        for k in range(3):
            arched_window(f'pg_win{s}{k}', rt, (x, -1.58, 2.2 + k * 2.0), .5, 1.0, mat('TpWinDark', 0x2a3a5a, .3, .2), GOLDP()) if False else \
                box(f'pg_win{s}{k}', (.55, .06, .9), (x, -1.58, 2.4 + k * 2.0), mat('TpWinWarm', 0xffd9a0, 0, .4, emit=0xffd9a0, emit_s=2.5), rt)
    # arch beam + crest
    box('pg_beam', (12.4, 1.6, 1.4), (0, 0, 7.0), CREAM(), rt, bev=.06)
    box('pg_beam_band', (12.5, 1.65, .3), (0, 0, 6.4), REDP(), rt, bev=.03)
    torus('pg_arch', 5.4, .35, (0, 0, 4.2), CREAM(), rt, 64, 10, rot=(U, 0, 0), arc=math.pi, a0=0)
    torus('pg_arch_trim', 5.4, .12, (0, -.38, 4.2), GOLDP(), rt, 64, 8, rot=(U, 0, 0), arc=math.pi, a0=0)
    mb = MB()
    import bmesh
    sign = box('pg_sign_board', (9.0, .3, 2.0), (0, -.4, 8.8), BLUEP(), rt, bev=.12)
    torus('pg_sign_frame', 1.0, .08, (0, -.58, 8.8), GOLDP(), rt, 32, 6, rot=(U, 0, 0)).scale = (4.6, 1.05, 1)
    gl = node('pg_letters', rt, (0, 0, 0))
    text('pg_title', 'KURO LAND', 1.25, (0, -.6, 8.3), SIGNL(), gl, .12)
    glow_on(gl, .2)
    star = node('pg_star', rt, (0, -.4, 10.4))
    sphere('pg_star_ball', .55, (0, 0, 0), GOLDP(), star, 24, 16)
    for k in range(8):
        a = 2 * math.pi * k / 8
        cyl(f'pg_star_ray{k}', .12, .7, (.5 * math.cos(a), 0, .5 * math.sin(a)), GOLDP(), star, 8, r2=.01, rot=(0, U - a, 0))
    bg = node('pg_bulbs', rt, (0, 0, 0))
    bl = []
    for k in range(40):
        a = math.pi * k / 39
        bl.append(sphere(f'pg_ab{k}', .07, (5.4 * math.cos(a), -.5, 4.2 + 5.4 * math.sin(a)), BULB(), bg, 6, 4))
    for k in range(30): bl.append(sphere(f'pg_sb{k}', .06, (-4.4 + 8.8 * k / 29, -.6, 9.85), BULB(), bg, 6, 4))
    for k in range(30): bl.append(sphere(f'pg_sb2{k}', .06, (-4.4 + 8.8 * k / 29, -.6, 7.75), BULB(), bg, 6, 4))
    join('pg_bulbs_m', bl, bg); glow_on(bg, .35)
    # turnstiles under the arch
    for k in range(4):
        x = -3.0 + k * 2.0
        box(f'pg_turn_body{k}', (.35, 1.0, 1.0), (x - .7, 0, .5), STEELP(), rt, bev=.04)
        for j in range(3):
            stick(f'pg_turn_arm{k}{j}', (x - .5, 0, .95), (x + .1, .35 * math.cos(2.1 * j), .95 + .35 * math.sin(2.1 * j)), .025, STEELP(), rt, 6)
    for s in (-1, 1): place(ticket_booth, rt, f'pg_booth{s}', (s * 11.0, -1.5, 0), 0)
gate_glow = None

def gate_prop(rt): park_gate(rt); finish(1.5)

def snack_stall(rt, col=0xc8283a, label='POPCORN'):
    m = mat(f'TpStall{col:06x}', col, 0, .35, coat=.4)
    box('ss_counter', (3.0, 1.4, 1.05), (0, 0, .525), CREAM(), rt, bev=.04)
    box('ss_counter_top', (3.1, 1.5, .06), (0, 0, 1.08), WOODP(), rt, bev=.02)
    box('ss_back', (3.0, .15, 2.4), (0, .7, 1.2), m, rt)
    for x in (-1.45, 1.45): cyl(f'ss_post{x}', .06, 2.6, (x, -.65, 1.05), WHITE(), rt, 10)
    # striped awning
    for k in range(10):
        box(f'ss_awn{k}', (.32, 1.8, .04), (-1.45 + .32 * k + .16, -.2, 2.85), (m, WHITE())[k % 2], rt, rot=(-.32, 0, 0))
        cyl(f'ss_awn_scallop{k}', .16, .03, (-1.45 + .32 * k + .16, -1.06, 2.6), (m, WHITE())[k % 2], rt, 16, rot=(U, 0, 0))
    text('ss_label', label, .38, (0, -.73, .55), mat('TpLabel', 0xc8283a, 0, .4), rt, .02)
    if label == 'POPCORN':
        box('ss_machine', (.8, .6, .9), (-.7, .1, 1.56), GLASSP(), rt)
        box('ss_machine_top', (.84, .64, .12), (-.7, .1, 2.07), m, rt)
        for k in range(60):
            sphere(f'ss_pop{k}', .035, (-.7 + random.uniform(-.35, .35), .1 + random.uniform(-.25, .25), 1.15 + random.uniform(0, .25)), mat('TpPop', 0xfff4d8, 0, .8), rt, 6, 4)
        for k in range(4):
            cyl(f'ss_bag{k}', .09, .32, (.3 + k * .22, -.45, 1.11), mat('TpPopBag', 0xc8283a, 0, .6), rt, 12, r2=.11)
    else:
        for k in range(5):
            sphere(f'ss_candy{k}', .22, (-.9 + k * .45, .3, 1.55), mat(f'TpCotton{k}', (0xf7b7d2, 0xb7d8f7, 0xf7e3b7)[k % 3], 0, .9), rt, 14, 10, (1, 1, 1.15))
            cyl(f'ss_stick{k}', .012, .45, (-.9 + k * .45, .3, 1.11), WHITE(), rt, 6)
    bg = node('ss_bulbs', rt, (0, 0, 0))
    bl = [sphere(f'ss_b{i}', .045, (-1.45 + 2.9 * i / 11, -1.08, 2.48), BULB(), bg, 6, 4) for i in range(12)]
    join('ss_bulbs_m', bl, bg); glow_on(bg, .6)

def snack_stall_prop(rt): snack_stall(rt); finish(1.0)

def balloon_cart(rt):
    box('bc_cart', (1.2, .7, .8), (0, 0, .7), BLUEP(), rt, bev=.05)
    for s in (-1, 1): cyl(f'bc_wheel{s}', .3, .08, (s * .64, 0, .3), DARKP(), rt, 20, rot=(0, U, 0))
    stick('bc_handle', (-.6, -.3, 1.0), (-1.1, -.3, 1.2), .03, STEELP(), rt)
    cols = [0xd8283a, 0x2c6fd4, 0xf2c12e, 0x2aa39a, 0xef8fb2, 0x8a4fd8, 0xff8a2a]
    random.seed(7)
    for k in range(14):
        a = random.uniform(0, 2 * math.pi); r = random.uniform(.2, .75)
        tip = Vector((r * math.cos(a), r * math.sin(a), 2.5 + random.uniform(0, 1.2)))
        bn = node(f'bc_bal{k}', rt, tuple(tip))
        m = mat(f'TpBalloon{cols[k % 7]:06x}', cols[k % 7], 0, .18, coat=.8)
        sphere(f'bc_ball{k}', .25, (0, 0, .25), m, bn, 18, 12, (1, 1, 1.18))
        cyl(f'bc_knot{k}', .03, .06, (0, 0, -.03), m, bn, 8, r2=.01)
        stick(f'bc_str{k}', (0, 0, -.03), tuple(Vector((0, 0, 1.12)) - tip), .004, WHITE(), bn, 4)
        ph = random.uniform(0, 2 * math.pi); amp = .06
        clip(bn, 'bob', 'location', [(t, (tip.x + amp * math.sin(ph + t * 2.1), tip.y + amp * math.cos(ph + t * 1.7), tip.z + .05 * math.sin(ph + t * 2.5)))
                                    for t in [i * .25 for i in range(25)]])

def lamp_post(rt, h=4.2):
    cyl('lp_base', .2, .4, (0, 0, 0), DARKP(), rt, 16)
    cyl('lp_pole', .08, h, (0, 0, .4), DARKP(), rt, 12)
    for s in (-1, 1):
        stick(f'lp_arm{s}', (0, 0, h), (s * .5, 0, h + .2), .04, DARKP(), rt, 8)
        sphere(f'lp_globe{s}', .2, (s * .55, 0, h + .05), BULB(), rt, 14, 10)
    sphere('lp_top', .1, (0, 0, h + .45), GOLDP(), rt, 10, 8)

def string_lights(name, parent, a, b, sag=.7, n=14):
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, i / 20) - Vector((0, 0, sag * 4 * (i / 20) * (1 - i / 20))) for i in range(21)]
    tube(name + '_wire', pts, .01, DARKP(), parent, 4)
    bl = []
    cols = (BULB(), PINKL(), BULBC(), mat('TpGreenGlow', 0x8fff9a, 0, .4, emit=0x8fff9a, emit_s=6))
    for i in range(1, n):
        f = i / n; p = a.lerp(b, f) - Vector((0, 0, sag * 4 * f * (1 - f) + .08))
        bl.append(sphere(f'{name}_b{i}', .055, tuple(p), cols[i % 4], parent, 8, 6, (1, 1, 1.3)))
    return join(name + '_bulbs', bl, parent)

def bench(rt):
    for s in (-1, 1): box(f'bn_leg{s}', (.08, .5, .45), (s * .8, 0, .225), DARKP(), rt)
    for k in range(3): box(f'bn_slat{k}', (1.8, .12, .05), (0, -.15 + k * .15, .47), WOODP(), rt, bev=.01)
    for k in range(2): box(f'bn_back{k}', (1.8, .05, .12), (0, .26, .65 + k * .16), WOODP(), rt, bev=.01, rot=(-.15, 0, 0))

# ------------------------------------------------------------------ the whole park
CAR_X, CAR_Y = 0.0, -18.0
FW_X, FW_Y = -36.0, 14.0
RC_X, RC_Y = 28.0, 0.0

def themepark(rt):
    random.seed(3)
    # ground: grass disc, paved plaza, red brick paths
    cyl('tp_lawn', 95, .02, (0, 0, -.005), GRASSP(), rt, 96)
    cyl('tp_plaza', 22, .02, (CAR_X, CAR_Y, .01), PAVE(), rt, 96)
    lathe('tp_plaza_ring', [(14.0, .04), (15.0, .04)], (CAR_X, CAR_Y, 0), PAVE2(), rt, 96, close_top=False, close_bot=False)
    box('tp_main_path', (8, 40, .02), (0, -52, .015), PAVE(), rt)
    for k in range(20): box(f'tp_path_band{k}', (8, .25, .006), (0, -70 + k * 2.0, .03), PAVE2(), rt)
    box('tp_fw_path', (18, 6, .02), (-21, .6, .015), PAVE(), rt, rot=(0, 0, -.73))
    box('tp_rc_path', (9, 6, .02), (18.5, -19, .015), PAVE(), rt)
    cyl('tp_fw_plaza', 14, .02, (FW_X, FW_Y, .02), PAVE(), rt, 64)
    # rides
    place(carousel, rt, 'tp_carousel', (CAR_X, CAR_Y, .03))
    place(ferris, rt, 'tp_ferris', (FW_X, FW_Y, .03), rz=-.35)
    cn = node('tp_coaster', rt, (RC_X, RC_Y, 0)); coaster(cn, cam=True)
    place(park_gate, rt, 'tp_gate', (0, -62, .03))
    # stalls, carts, benches, bins, trees, lamps with string lights
    place(snack_stall, rt, 'tp_stall_pop', (-14, -36, .03), rz=-.5)
    place(snack_stall, rt, 'tp_stall_candy', (14, -36, .03), rz=.5, col=0x2c5fb4, label='COTTON CANDY')
    place(balloon_cart, rt, 'tp_balloons', (-6.5, -42, .03), rz=.3)
    lamps = []
    for k in range(6):
        for s in (-1, 1):
            p = (s * 5.0, -70 + k * 7.0, .03)
            place(lamp_post, rt, f'tp_lamp{k}{s}', p); lamps.append(p)
    lg = node('tp_lights', rt, (0, 0, 0))
    for k in range(6):
        string_lights(f'tp_str{k}', lg, (-5.0, -70 + k * 7.0, 4.6), (5.0, -70 + k * 7.0, 4.6), .8)
        if k < 5:
            for s in (-1, 1): string_lights(f'tp_strl{k}{s}', lg, (s * 5.0, -70 + k * 7.0, 4.6), (s * 5.0, -63 + k * 7.0, 4.6), .5, 8)
    for k, a in enumerate([i * 2 * math.pi / 10 for i in range(10)]):
        x, y = CAR_X + 19 * math.cos(a), CAR_Y + 19 * math.sin(a)
        if abs(math.sin(a) + 1) < .5: continue
        place(lamp_post, rt, f'tp_plamp{k}', (x, y, .03), sc=.9)
    glow_on(lg, .9)
    for k, (x, y, r) in enumerate([(-9, -30, .6), (9, -30, -.6), (-17, -10, .9), (14, -5, -1.2), (-22, -26, .4), (16, -34, -.3),
                                     (-8, -55, U), (8, -55, -U), (-8, -47, U), (8, -47, -U)]):
        place(bench, rt, f'tp_bench{k}', (x, y, .03), rz=r)
    for k in range(4):
        place(lambda r: (cyl('bin', .3, .8, (0, 0, 0), TEAL(), r, 16), cyl('bin_lid', .33, .08, (0, 0, .8), DARKP(), r, 16)),
              rt, f'tp_bin{k}', ((-6.2, 6.2, -16, 16)[k], (-50, -50, -24, -24)[k], .03))
    trees = [(-24, -48), (24, -48), (-30, -34), (-12, -76), (12, -76), (-44, -16), (-52, 0), (-20, 30), (-8, 40), (6, 46),
             (-60, 26), (-46, 40), (20, -60), (-22, -62), (-64, -10), (-30, 50), (14, 30)]
    for k, (x, y) in enumerate(trees):
        place(summer_tree, rt, f'tp_tree{k}', (x, y, 0), rz=random.uniform(0, 6), sc=random.uniform(.85, 1.2))
    # hedges along the main path
    for s in (-1, 1):
        for k in range(8):
            sphere(f'tp_hedge{s}{k}', .7, (s * 6.0, -78 + k * 2.2, .45), mat('TpHedge', 0x3f7a33, 0, .9), rt, 12, 8, (1.4, 1.1, .75))
    # fly-through (30 s)
    flycam(rt, [(0, (0, -110, 9), (U - .02, 0, 0)), (5.0, (0, -78, 3.0), (U + .06, 0, 0)), (8.0, (0, -60, 2.4), (U + .1, 0, 0)),
                (11.0, (0, -42, 2.6), (U + .02, 0, 0)), (14.0, (9.5, -30, 3.0), (U - .04, 0, .55)),
                (17.0, (11.0, -12, 3.6), (U - .02, 0, 2.2)), (20.0, (-6.0, -2.0, 4.5), (U + .12, 0, 1.6)),
                (24.0, (-22.0, -6.0, 9.0), (U + .3, 0, .85)), (27.0, (-2.0, -20.0, 14.0), (U + .02, 0, -.95)),
                (30.0, (12.0, -24.0, 16.0), (U + .08, 0, -.45))])
    finish(3.0)
themepark.keep_origin = True

ASSETS = {'ka_set_themepark': themepark, 'ka_carousel': carousel_prop, 'ka_carousel_horse': horse_prop,
          'ka_ferris_wheel_giant': ferris_prop, 'ka_roller_coaster': coaster_prop, 'ka_park_gate': gate_prop,
          'ka_balloon_cart': balloon_cart, 'ka_snack_stall': snack_stall_prop, 'ka_ticket_booth': ticket_booth_prop}
if __name__ == '__main__': run(ASSETS)
