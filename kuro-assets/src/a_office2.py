"""Batch 56: office action set. Water cooler (glug: bubbles rise, cup fills), filing cabinet (open: top drawer slides out),
stapler (staple), Korean dojang seal (stamp: inks on pad, stamps a red seal), calculator (tap: keys press, display counts),
punch time clock (punch: card goes in, clock hands move), desk phone (ring: handset rattles, lamp blinks / pickup),
two-hole punch (punch: lever drops, paper dots fall), sticky-note wall (flutter: notes flap, one falls off),
tape dispenser (pull: roll turns, strip pulls out), mail cart (roll), binder shelf (pull: one binder slides out & tilts).
run: python3 a_office2.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector
from a_meta2 import M_glow

TEAL, MAG = 0x15aba4, 0xdb078f
def node(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; o.rotation_euler = rot; return o
def cyck(dur, vals):
    n = len(vals); return [(dur * i / n, vals[i]) for i in range(n)] + [(dur, vals[0])]
def stick(name, a, b, r, m, parent, n=12):
    a, b = Vector(a), Vector(b); d = b - a
    o = cyl(name, r, d.length, tuple(a), m, parent, n); o.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler(); return o
def M_plastic(c, n='OPlastic'): return mat(f'{n}{c:06x}', c, 0, .4, coat=.3)
M_dark = lambda: mat('OfficeDark', 0x1e1f24, .2, .4)
M_steel = lambda: mat('OfficeSteel', 0xc9ced6, .85, .28)
M_paper = lambda: mat('OfficePaper', 0xfbfbf7, 0, .8)
M_chrome = lambda: mat('OfficeChrome', 0xe4e8ee, 1, .12)

# ------------------------------------------------------------ water cooler
def water_cooler(rt):
    D = 3.0
    box('wc_cabinet', (.32, .32, .95), (0, 0, .475), M_plastic(0xf2f3f5), rt, bev=.03)
    box('wc_recess', (.2, .03, .26), (0, -.155, .62), M_plastic(0xd8dbe0, 'ORecess'), rt, bev=.02)
    box('wc_drip_tray', (.18, .08, .02), (0, -.17, .5), mat('DripGrate', 0x6a6e76, .6, .4), rt, bev=.005)
    for k in range(5): box(f'wc_grate{k}', (.16, .004, .006), (0, -.205 + k * .014, .512), M_dark(), rt)
    taps = []
    for k, c in enumerate((0x2a7ad8, 0xd82a3a)):
        x = -.05 + k * .1
        box(f'wc_tap_body{k}', (.045, .04, .05), (x, -.17, .77), M_plastic(0xffffff, 'OTapWhite'), rt, bev=.01)
        tp = node(f'wc_tap{k}', rt, (x, -.192, .785))
        box(f'wc_tap_btn{k}', (.035, .012, .022), (0, 0, 0), M_plastic(c, 'OTap'), tp, bev=.005)
        cyl(f'wc_nozzle{k}', .007, .02, (x, -.18, .725), M_chrome(), rt, 10)
        taps.append(tp)
    box('wc_logo', (.12, .003, .04), (0, -.162, .3), M_glow('WCLogo', TEAL, 1.2), rt, bev=.005)
    cyl('wc_neck', .09, .05, (0, 0, .95), M_plastic(0xdfe2e6, 'ONeck'), rt, 32)
    glass = mat('BottleBlue', 0x9fd4ff, 0, .05, transm=.9, alpha=.35, ior=1.45, coat=1)
    lathe('wc_bottle', [(.03, .98), (.06, 1.0), (.14, 1.06), (.15, 1.12), (.15, 1.4), (.14, 1.46), (.04, 1.5), (0, 1.5)], (0, 0, 0), glass, rt, 48)
    lathe('wc_water', [(.03, .985), (.055, 1.0), (.135, 1.06), (.143, 1.12), (.143, 1.34), (0, 1.34)], (0, 0, 0), mat('CoolerWater', 0x4aa8ef, 0, .05, alpha=.45, transm=.6), rt, 48)
    for k in range(3): torus(f'wc_rib{k}', .151, .004, (0, 0, 1.18 + k * .07), glass, rt, 48, 6)
    random.seed(56)
    for k in range(7):
        b = node(f'wc_bubble{k}', rt, (0, 0, 1.06))
        sphere(f'wc_bubble_s{k}', .012 + .01 * random.random(), (0, 0, 0), mat('Bubble', 0xffffff, 0, .05, alpha=.6), b, 12, 8)
        x, y = random.uniform(-.06, .06), random.uniform(-.06, .06); t0 = random.uniform(.6, 2.2)
        clip(b, 'glug', 'location', [(0, (x, y, 1.06)), (t0, (x, y, 1.06)), (t0 + .55, (x * .5, y * .5, 1.33)), (t0 + .56, (x, y, 1.06)), (D, (x, y, 1.06))])
        clip(b, 'glug', 'scale', [(0, (.001,) * 3), (t0, (.001,) * 3), (t0 + .02, (1, 1, 1)), (t0 + .55, (1.2,) * 3), (t0 + .56, (.001,) * 3), (D, (.001,) * 3)])
    clip(taps[0], 'glug', 'location', [(0, (-.05, -.192, .785)), (.4, (-.05, -.192, .785)), (.5, (-.05, -.18, .785)), (2.5, (-.05, -.18, .785)), (2.6, (-.05, -.192, .785)), (D, (-.05, -.192, .785))])
    cup = node('wc_cup', rt, (-.05, -.17, .52))
    lathe('wc_cup_body', [(.022, 0), (.032, .085), (.031, .085), (.02, .003), (0, .003)], (0, 0, 0), mat('PaperCup', 0xffffff, 0, .7, double=True), cup, 24, close_top=False)
    wl = node('wc_cup_water', cup, (0, 0, .004))
    cyl('wc_cup_fill', .02, .075, (0, 0, 0), mat('CupWater', 0x7ac0f5, 0, .05, alpha=.6), wl, 20, r2=.029)
    clip(wl, 'glug', 'scale', [(0, (1, 1, .01)), (.5, (1, 1, .01)), (2.5, (1, 1, 1)), (D, (1, 1, 1))])
    st = node('wc_stream', rt, (-.05, -.18, .725))
    cyl('wc_stream_s', .004, .14, (0, 0, -.14), mat('Stream', 0x9fd4ff, 0, .05, alpha=.7, transm=.5), st, 8)
    clip(st, 'glug', 'scale', [(0, (.001,) * 3), (.5, (.001,) * 3), (.55, (1, 1, 1)), (2.5, (1, 1, 1)), (2.55, (.001,) * 3), (D, (.001,) * 3)])
    rest(1.6)

# ------------------------------------------------------------ filing cabinet
def file_cabinet(rt):
    gm = mat('CabinetGrey', 0x8d949c, .55, .38)
    W, Dp, H = .46, .62, 1.32
    box('fc_top', (W, Dp, .02), (0, 0, H - .01), gm, rt, bev=.006)
    box('fc_base', (W, Dp, .04), (0, 0, .02), gm, rt)
    for s in (-1, 1): box(f'fc_side{s}', (.02, Dp, H), (s * (W / 2 - .01), 0, H / 2), gm, rt)
    box('fc_back', (W, .02, H), (0, Dp / 2 - .01, H / 2), gm, rt)
    dh = (H - .06) / 4
    for k in range(4):
        z = .04 + dh * k + dh / 2
        dr = node(f'drawer{k}', rt, (0, 0, z))
        box(f'fc_front{k}', (W - .02, .025, dh - .012), (0, -Dp / 2 + .0125, 0), gm, dr, bev=.006)
        box(f'fc_handle{k}', (.14, .025, .02), (0, -Dp / 2 - .01, dh * .22), M_chrome(), dr, bev=.006)
        box(f'fc_label{k}', (.08, .003, .04), (0, -Dp / 2 - .001, dh * .34 + .02), mat('LabelHolder', 0xe8e4d8, 0, .6), dr)
        box(f'fc_lock{k}', (.02, .02, .02), (W / 2 - .06, -Dp / 2 - .004, dh * .3), M_chrome(), dr, bev=.005)
        if k == 3:
            for s in (-1, 1): box(f'fc_dside{s}', (.012, Dp - .06, dh * .7), (s * (W / 2 - .04), -.01, -dh * .1), gm, dr)
            box(f'fc_dbottom', (W - .07, Dp - .06, .01), (0, -.01, -dh * .44), gm, dr)
            cols = [0xd9a441, 0x3f8fd8, 0xd84f4f, 0x5fb35f, 0xd9a441, 0xa064c8, 0x3f8fd8]
            for j, c in enumerate(cols):
                yy = -Dp / 2 + .08 + j * .065
                box(f'folder{j}', (W - .1, .006, dh * .62), (0, yy, -dh * .1), mat(f'Folder{c:06x}', c, 0, .6), dr)
                box(f'folder_tab{j}', (.07, .006, .03), (-.12 + (j % 3) * .12, yy, dh * .23), mat(f'Folder{c:06x}', c, 0, .6), dr)
                box(f'folder_paper{j}', (W - .12, .003, dh * .55), (0, yy + .006, -dh * .08), M_paper(), dr)
            clip(dr, 'open', 'location', [(0, (0, 0, z)), (.3, (0, 0, z)), (1.0, (0, -.42, z)), (2.6, (0, -.42, z)), (3.2, (0, 0, z)), (3.6, (0, 0, z))])
    rest(1.5)

# ------------------------------------------------------------ stapler
def stapler(rt):
    box('st_base', (.04, .17, .012), (0, 0, .006), M_dark(), rt, bev=.005)
    box('st_anvil', (.022, .03, .004), (0, -.06, .014), M_chrome(), rt)
    box('st_hinge', (.03, .02, .025), (0, .07, .02), M_dark(), rt, bev=.004)
    pa = node('st_paper', rt, (0, -.085, .013))
    for k in range(4): box(f'st_sheet{k}', (.21, .15, .0006), (-.06 + k * .002, -.04, k * .0008), M_paper(), pa).rotation_euler = (0, 0, .05 * k)
    arm = node('st_arm', rt, (0, .07, .032))
    box('st_magazine', (.026, .15, .016), (0, -.075, 0), M_chrome(), arm, bev=.004)
    box('st_cap', (.036, .16, .02), (0, -.078, .016), M_plastic(0xd8283a, 'OStaplerRed'), arm, bev=.009)
    box('st_grip', (.03, .05, .006), (0, -.12, .028), M_dark(), arm, bev=.003)
    stp = node('st_staple', rt, (0, -.06, .0145))
    box('st_staple_bar', (.012, .001, .001), (0, 0, 0), M_chrome(), stp)
    clip(arm, 'staple', 'rotation_euler', [(0, (.12, 0, 0)), (.4, (.12, 0, 0)), (.6, (-.02, 0, 0)), (.75, (-.02, 0, 0)), (1.1, (.12, 0, 0)), (1.6, (.12, 0, 0))])
    clip(stp, 'staple', 'scale', [(0, (.001,) * 3), (.6, (.001,) * 3), (.62, (1, 1, 1)), (1.6, (1, 1, 1))])
    clip(arm, 'open_wide', 'rotation_euler', [(0, (.12, 0, 0)), (.5, (1.2, 0, 0)), (1.5, (1.2, 0, 0)), (2, (.12, 0, 0))])
    rest(0)

# ------------------------------------------------------------ dojang (Korean seal) with ink pad
def dojang_stamp(rt):
    D = 3.0
    pad = node('ink_pad', rt, (.12, 0, 0))
    cyl('pad_tin', .045, .018, (0, 0, 0), mat('PadTin', 0xb02028, .6, .35), pad, 32, bev=.003)
    cyl('pad_ink', .038, .002, (0, 0, .018), mat('InkRed', 0xd0102a, 0, .45), pad, 32)
    lid = node('pad_lid', pad, (-.045, 0, .018))
    cyl('pad_lid_s', .046, .008, (.045, 0, 0), mat('PadTin', 0xb02028, .6, .35), lid, 32, bev=.002)
    lid.rotation_euler = (0, -2.4, 0)
    box('dj_paper', (.17, .12, .0008), (-.08, 0, .0004), mat('Hanji', 0xf6efdd, 0, .85), rt)
    for k in range(3): box(f'dj_line{k}', (.11, .004, .0003), (-.09, .03 - k * .015, .001), mat('Ink', 0x222222, 0, .6), rt)
    seal = node('seal_mark', rt, (-.04, -.03, .0011))
    torus('seal_ring', .013, .0018, (0, 0, 0), mat('SealRed', 0xc8102e, 0, .6), seal, 24, 6)
    box('seal_glyph_a', (.012, .003, .0004), (0, .003, 0), mat('SealRed', 0xc8102e, 0, .6), seal)
    box('seal_glyph_b', (.003, .016, .0004), (0, -.002, 0), mat('SealRed', 0xc8102e, 0, .6), seal)
    st = node('dojang', rt, (.12, 0, .09))
    wood = mat('DojangWood', 0x7a3a1a, 0, .3, coat=.8)
    lathe('dj_handle', [(.0155, 0), (.0155, .05), (.012, .058), (.012, .062), (.018, .07), (.0185, .078), (.012, .086), (0, .088)], (0, 0, .002), wood, st, 32)
    cyl('dj_face', .0155, .004, (0, 0, -.002), mat('SealRed', 0xc8102e, 0, .6), st, 32)
    sphere('dj_knob_mark', .003, (0, -.016, .075), M_glow('DJGold', 0xe8c060, 1), st, 8, 6)
    clip(st, 'stamp', 'location', [(0, (.12, 0, .09)), (.4, (.12, 0, .02)), (.55, (.12, 0, .02)), (.9, (.12, 0, .1)), (1.5, (-.04, -.03, .1)), (1.8, (-.04, -.03, .004)), (2.05, (-.04, -.03, .004)),
                                  (2.4, (-.04, -.03, .1)), (D, (.12, 0, .09))])
    clip(st, 'stamp', 'rotation_euler', [(0, (0, 0, 0)), (1.8, (0, 0, 0)), (1.95, (0, 0, .25)), (2.05, (0, 0, .25)), (2.4, (0, 0, 0)), (D, (0, 0, 0))])
    clip(seal, 'stamp', 'scale', [(0, (.001,) * 3), (1.8, (.001,) * 3), (1.82, (1, 1, 1)), (D - .1, (1, 1, 1)), (D, (.001,) * 3)])
    rest(1.75)

# ------------------------------------------------------------ calculator
def calculator(rt):
    D = 3.2
    body = node('calc', rt, (0, 0, 0), (.12, 0, 0))
    box('calc_body', (.09, .15, .014), (0, 0, .007), M_plastic(0x2c2f36, 'OCalc'), body, bev=.006)
    box('calc_solar', (.05, .012, .002), (.012, .062, .0145), mat('Solar', 0x2a1a10, .3, .2, coat=1), body)
    box('calc_lcd_frame', (.074, .028, .002), (0, .04, .0145), M_dark(), body, bev=.002)
    box('calc_lcd', (.068, .022, .002), (0, .04, .0155), mat('LCD', 0xa8b89a, 0, .4), body)
    disp = ['0', '7', '72', '72+', '5', '77']
    times = [0, .5, .9, 1.3, 1.7, 2.1]
    for k, s in enumerate(disp):
        tn = node(f'calc_disp{k}', body, (.03, .033, .0167))
        text(f'calc_digits{k}', s, .014, (0, 0, 0), mat('LCDInk', 0x1c2418, 0, .5), tn, .0005, 'RIGHT', (0, 0, 0))
        t0, t1 = times[k], (times[k + 1] if k + 1 < len(times) else D)
        on, off = (1, 1, 1), (.001,) * 3
        sc = [(0, on if t0 == 0 else off)]
        if t0 > 0: sc += [(t0 - .01, off), (t0, on)]
        if t1 < D: sc += [(t1 - .01, on), (t1, off), (D - .02, off), (D, on if k == 0 else off)]
        else: sc += [(D - .02, on), (D, off)]
        clip(tn, 'tap', 'scale', sc)
    labels = ['C', '%', '/', 'x', '7', '8', '9', '-', '4', '5', '6', '+', '1', '2', '3', '=', '0', '00', '.', '=']
    pressed = {'7': .45, '2': .85, '+': 1.25, '5': 1.65, '=': 2.05}
    for i, lab in enumerate(labels):
        r, c = divmod(i, 4)
        x, y = -.03 + c * .02, .012 - r * .02
        kc = 0xd86a2a if lab in '=+-x/' else (0xc0c4cc if lab in 'C%' else 0x4a4e58)
        k = node(f'key_{i}', body, (x, y, .0155))
        box(f'key_cap{i}', (.016, .015, .004), (0, 0, 0), M_plastic(kc, 'OKey'), k, bev=.0015)
        text(f'key_lab{i}', lab, .006, (0, -.002, .0021), M_glow('KeyText', 0xffffff, .6), k, .0003, 'CENTER', (0, 0, 0))
        if lab in pressed and not (lab == '=' and i == 15):
            t = pressed[lab]
            clip(k, 'tap', 'location', [(0, (x, y, .0155)), (t, (x, y, .0155)), (t + .06, (x, y, .0135)), (t + .15, (x, y, .0155)), (D, (x, y, .0155))])
    rest(2.6)

# ------------------------------------------------------------ punch time clock (wall/desk unit with card rack)
def time_clock(rt):
    D = 3.0
    box('tc_body', (.26, .16, .32), (0, 0, .16), M_plastic(0xe8e2d0, 'OTCBody'), rt, bev=.025)
    box('tc_top_band', (.27, .17, .03), (0, 0, .305), mat('TCBrown', 0x5a3a24, .1, .4), rt, bev=.01)
    torus('tc_face_rim', .082, .006, (0, -.088, .2), M_chrome(), rt, 48, 10, rot=(math.pi / 2, 0, 0))
    cyl('tc_face', .08, .01, (0, -.08, .2), mat('ClockFace', 0xfdfaf0, 0, .5), rt, 48, rot=(math.pi / 2, 0, 0))
    for k in range(12):
        a = k * math.pi / 6
        box(f'tc_tick{k}', (.004, .002, .012 if k % 3 else .018), (math.sin(a) * .066, -.0925, .2 + math.cos(a) * .066), M_dark(), rt).rotation_euler = (0, a, 0)
    hh = node('tc_hour', rt, (0, -.094, .2)); box('tc_hour_hand', (.006, .002, .045), (0, 0, .02), M_dark(), hh)
    mh = node('tc_min', rt, (0, -.096, .2)); box('tc_min_hand', (.004, .002, .065), (0, 0, .03), M_dark(), mh)
    sh = node('tc_sec', rt, (0, -.098, .2)); box('tc_sec_hand', (.0015, .0015, .07), (0, 0, .03), mat('SecRed', 0xd8283a, 0, .4), sh)
    clip(sh, 'punch', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 2 * math.pi * D / 60 * 6, 0))], linear=True)
    clip(mh, 'punch', 'rotation_euler', [(0, (0, .3, 0)), (D, (0, .38, 0))], linear=True)
    hh.rotation_euler = (0, 4.9, 0)
    box('tc_slot', (.1, .02, .008), (0, -.08, .065), M_dark(), rt)
    box('tc_lcd', (.1, .003, .025), (0, -.081, .1), M_glow('TCLCD', 0x8affc0, 1.5), rt)
    text('tc_time', '08:59', .016, (0, -.083, .094), M_glow('TCDigits', 0x0a2a14, .2), rt, .0005)
    card = node('time_card', rt, (0, -.08, .16))
    box('tc_card', (.085, .002, .16), (0, 0, 0), mat('TimeCard', 0xf4ead0, 0, .7), card)
    for k in range(6): box(f'tc_card_row{k}', (.075, .0005, .001), (0, -.0012, .05 - k * .02), mat('CardInk', 0x4a6ab0, 0, .6), card)
    box('tc_card_head', (.085, .0006, .02), (0, -.0013, .07), mat('CardHead', 0xd84f4f, 0, .6), card)
    clip(card, 'punch', 'location', [(0, (0, -.08, .17)), (.6, (0, -.08, .145)), (.8, (0, -.08, .1)), (1.4, (0, -.08, .1)), (1.6, (0, -.08, .14)), (D, (0, -.08, .17))])
    clip(card, 'punch', 'rotation_euler', [(0, (-.15, 0, 0)), (.6, (0, 0, 0)), (1.6, (0, 0, 0)), (D, (-.15, 0, 0))])
    lamp = node('tc_lamp', rt, (.09, -.081, .1))
    sphere('tc_lamp_s', .008, (0, 0, 0), M_glow('TCLamp', 0xff4040, 4), lamp, 10, 6)
    clip(lamp, 'punch', 'scale', [(0, (.001,) * 3), (.85, (.001,) * 3), (.9, (1, 1, 1)), (1.4, (1, 1, 1)), (1.45, (.001,) * 3), (D, (.001,) * 3)])
    rack = node('tc_rack', rt, (.24, .02, 0))
    box('tc_rack_back', (.12, .02, .3), (0, 0, .15), mat('TCBrown', 0x5a3a24, .1, .4), rack, bev=.005)
    for k in range(4):
        box(f'tc_pocket{k}', (.11, .02, .015), (0, -.018, .04 + k * .07), mat('TCBrown', 0x5a3a24, .1, .4), rack)
        box(f'tc_rack_card{k}', (.085, .002, .1), (0, -.012, .08 + k * .07), mat('TimeCard', 0xf4ead0, 0, .7), rack)
    rest(1.0)

# ------------------------------------------------------------ desk phone
def desk_phone(rt):
    D = 2.0
    pm = M_plastic(0x2a2c32, 'OPhone')
    box('ph_base', (.2, .2, .04), (0, 0, .02), pm, rt, bev=.015)
    box('ph_wedge', (.2, .12, .04), (0, -.03, .045), pm, rt, bev=.012).rotation_euler = (.25, 0, 0)
    box('ph_lcd', (.07, .003, .028), (.04, -.06, .07), mat('PhLCD', 0x9fc8e0, 0, .3), rt).rotation_euler = (-1.3, 0, 0)
    for i in range(12):
        r, c = divmod(i, 3)
        box(f'ph_key{i}', (.016, .012, .006), (-.06 + c * .022, -.07 + r * .018, .055 + r * .0045), M_plastic(0xd0d4da, 'OPhKey'), rt, bev=.002).rotation_euler = (.25, 0, 0)
    lamp = node('ph_ring_lamp', rt, (.08, -.09, .055))
    sphere('ph_ring_lamp_s', .006, (0, 0, 0), M_glow('PhRing', 0xff3a3a, 5), lamp, 10, 6)
    clip(lamp, 'ring', 'scale', cyck(.5, [(1, 1, 1), (.001,) * 3]))
    box('ph_cradle', (.2, .06, .02), (0, .06, .055), pm, rt, bev=.008)
    hs = node('handset', rt, (0, .06, .075))
    box('hs_grip', (.17, .045, .028), (0, 0, .008), pm, hs, bev=.013)
    for s in (-1, 1): box(f'hs_cup{s}', (.05, .055, .03), (s * .085, 0, .0), pm, hs, bev=.014)
    pts = [(.09, .09, .06)] + [(.1 + .012 * math.cos(k * 1.4), .12 + k * .008, .05 + .012 * math.sin(k * 1.4)) for k in range(14)] + [(.1, .23, .02)]
    tube('ph_cord', pts, .004, pm, rt, 6)
    clip(hs, 'ring', 'location', cyck(.5, [(0, .06, .075), (0, .06, .081), (0, .06, .075), (0, .06, .079)]))
    clip(hs, 'ring', 'rotation_euler', cyck(.5, [(0, .04, 0), (0, -.04, 0), (0, .02, 0), (0, -.02, 0)]))
    clip(hs, 'pickup', 'location', [(0, (0, .06, .075)), (.3, (0, .02, .2)), (.8, (-.05, -.05, .3)), (D, (-.05, -.05, .3))])
    clip(hs, 'pickup', 'rotation_euler', [(0, (0, 0, 0)), (.8, (1.1, -.3, .2)), (D, (1.1, -.3, .2))])
    rest(0)

# ------------------------------------------------------------ two-hole punch
def hole_punch(rt):
    D = 2.0
    sm = mat('PunchSteel', 0x3a3e46, .7, .3)
    box('hp_base', (.15, .07, .02), (0, 0, .01), sm, rt, bev=.008)
    box('hp_tray', (.13, .05, .006), (0, .0, .003), mat('PunchTray', 0x1a1a1a, 0, .5), rt)
    for s in (-1, 1):
        cyl(f'hp_column{s}', .012, .04, (s * .04, .01, .02), sm, rt, 16)
    box('hp_guide', (.005, .05, .012), (-.075, -.03, .026), M_plastic(0xd8a020, 'OGuide'), rt)
    pa = node('hp_paper', rt, (0, -.04, .022))
    for k in range(3): box(f'hp_sheet{k}', (.21, .1, .0006), (.0, -.03, k * .0008), M_paper(), pa)
    lv = node('hp_lever', rt, (0, .04, .065))
    box('hp_lever_arm', (.15, .1, .012), (0, -.045, 0), sm, lv, bev=.006)
    box('hp_lever_pad', (.12, .045, .006), (0, -.065, .008), mat('PunchPad', 0x1a1a1a, 0, .7), lv, bev=.003)
    for s in (-1, 1): cyl(f'hp_pin{s}', .003, .03, (s * .04, .01, .04), M_chrome(), rt, 8)
    random.seed(9)
    dots = []
    for k in range(6):
        d = node(f'hp_dot{k}', rt, ((-1) ** k * .04, -.03, .02))
        cyl(f'hp_dot_s{k}', .003, .0006, (0, 0, 0), M_paper(), d, 10)
        dx = random.uniform(-.03, .03); dy = random.uniform(-.06, -.02)
        x0 = (-1) ** k * .04
        clip(d, 'punch', 'location', [(0, (x0, -.03, .02)), (.6, (x0, -.03, .02)), (1.2, (x0 + dx, -.03 + dy, .0005)), (D, (x0 + dx, -.03 + dy, .0005))])
        clip(d, 'punch', 'scale', [(0, (.001,) * 3), (.58, (.001,) * 3), (.6, (1, 1, 1)), (D, (1, 1, 1))])
        clip(d, 'punch', 'rotation_euler', [(0, (0, 0, 0)), (1.2, (random.uniform(-3, 3), random.uniform(-3, 3), 0)), (D, (0, 0, 0))])
    clip(lv, 'punch', 'rotation_euler', [(0, (-.2, 0, 0)), (.4, (-.2, 0, 0)), (.6, (.12, 0, 0)), (.75, (.12, 0, 0)), (1.1, (-.2, 0, 0)), (D, (-.2, 0, 0))])
    rest(1.5)

# ------------------------------------------------------------ sticky-note wall (glass partition / board)
def sticky_note_wall(rt):
    D = 4.0
    box('sn_board', (1.6, .04, 1.0), (0, 0, 1.2), mat('CorkBoardLight', 0xf0f2f4, 0, .6), rt, bev=.01)
    box('sn_frame_t', (1.64, .05, .03), (0, 0, 1.71), M_steel(), rt)
    box('sn_frame_b', (1.64, .05, .03), (0, 0, .69), M_steel(), rt)
    for s in (-1, 1): stick(f'sn_leg{s}', (s * .75, 0, 0), (s * .75, 0, .7), .015, M_steel(), rt, 10)
    for s in (-1, 1): box(f'sn_foot{s}', (.06, .4, .02), (s * .75, 0, .01), M_steel(), rt, bev=.005)
    for j, h in enumerate(('TO DO', 'DOING', 'DONE')):
        text(f'sn_head{j}', h, .06, (-.5 + j * .5, -.022, 1.6), mat('Marker', 0x22252a, 0, .6), rt, .001)
        if j: box(f'sn_col_line{j}', (.006, .002, .82), (-.75 + j * .5, -.021, 1.19), mat('Marker', 0x22252a, 0, .6), rt)
    cols = [0xffe45a, 0xff8fb0, 0x8ae0ff, 0xa8f08a, 0xffb85a]
    random.seed(4)
    fall = None
    for j in range(3):
        for i in range(4):
            if j == 2 and i == 3: continue
            x = -.62 + j * .5 + (i % 2) * .2 + random.uniform(-.02, .02); z = 1.45 - (i // 2) * .25 - (i % 2) * .08 + random.uniform(-.03, .03)
            c = cols[(i + j * 2) % 5]
            n = node(f'note{j}{i}', rt, (x, -.022, z + .07))
            box(f'note_paper{j}{i}', (.14, .002, .14), (0, -.001, -.07), mat(f'Sticky{c:06x}', c, 0, .65), n)
            for l in range(3): box(f'note_line{j}{i}{l}', (.09 - l * .02, .0005, .006), (-.01, -.0025, -.04 - l * .025), mat('Marker', 0x22252a, 0, .6), n)
            ph = random.uniform(0, D)
            amp = random.uniform(.06, .16)
            ks = [(t * D / 8, (-amp * (.5 + .5 * math.sin(2 * math.pi * (t / 8 * 2) + ph)), random.uniform(-.02, .02), 0)) for t in range(8)]
            ks.append((D, ks[0][1]))
            if j == 1 and i == 2: fall = (n, x, z + .07)
            else: clip(n, 'flutter', 'rotation_euler', ks)
    n, x, z = fall
    clip(n, 'flutter', 'location', [(0, (x, -.022, z)), (1.0, (x, -.022, z)), (1.6, (x + .08, -.12, z - .35)), (2.2, (x - .05, -.2, z - .75)), (2.8, (x + .04, -.25, .005)), (D - .05, (x + .04, -.25, .005)), (D, (x, -.022, z))])
    clip(n, 'flutter', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (-.2, 0, 0)), (1.6, (-.8, .3, .4)), (2.2, (-.3, -.4, -.3)), (2.8, (-math.pi / 2, 0, .3)), (D - .05, (-math.pi / 2, 0, .3)), (D, (0, 0, 0))])
    pen = node('sn_marker', rt, (.72, -.04, .72))
    cyl('sn_marker_body', .008, .12, (0, 0, 0), M_plastic(0x2a6ad8, 'OMarker'), pen, 12, rot=(0, math.pi / 2, 0))
    rest(.8)

# ------------------------------------------------------------ tape dispenser
def tape_dispenser(rt):
    D = 2.0
    box('td_body', (.05, .15, .045), (0, 0, .0225), M_plastic(0x22252a, 'OTDBody'), rt, bev=.02)
    box('td_front', (.05, .03, .06), (0, -.065, .03), M_plastic(0x22252a, 'OTDBody'), rt, bev=.015)
    box('td_blade', (.03, .004, .006), (0, -.081, .062), M_steel(), rt)
    roll = node('td_roll', rt, (0, .02, .06))
    torus('td_tape', .028, .009, (0, 0, 0), mat('Tape', 0xf0e8c8, 0, .2, alpha=.8, transm=.4, coat=1), roll, 32, 12, rot=(0, math.pi / 2, 0))
    torus('td_core', .018, .0035, (0, 0, 0), mat('TapeCore', 0xd8c49a, 0, .7), roll, 32, 8, rot=(0, math.pi / 2, 0))
    cyl('td_axle', .005, .03, (-.015, 0, 0), M_chrome(), roll, 10, rot=(0, math.pi / 2, 0))
    for s in (-1, 1): box(f'td_cheek{s}', (.004, .02, .02), (s * .022, .02, .055), M_plastic(0x22252a, 'OTDBody'), rt)
    stp = node('td_strip', rt, (0, -.081, .064))
    box('td_strip_s', (.018, .1, .0008), (0, -.05, 0), mat('Tape', 0xf0e8c8, 0, .2, alpha=.8, transm=.4, coat=1), stp)
    box('td_strip_feed', (.018, .1, .0008), (0, .045, .0), mat('Tape', 0xf0e8c8, 0, .2, alpha=.8, transm=.4, coat=1), rt).rotation_euler = (-.12, 0, 0)
    clip(stp, 'pull', 'scale', [(0, (1, .05, 1)), (.2, (1, .05, 1)), (1.0, (1, 1.6, 1)), (1.15, (1, 1.6, 1)), (1.25, (1, .05, 1)), (D, (1, .05, 1))])
    clip(stp, 'pull', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (.15, 0, 0)), (1.15, (-.3, 0, 0)), (1.25, (0, 0, 0)), (D, (0, 0, 0))])
    clip(roll, 'pull', 'rotation_euler', [(0, (0, 0, 0)), (.2, (0, 0, 0)), (1.0, (2.4, 0, 0)), (D, (2.4, 0, 0))])
    rest(1.0)

# ------------------------------------------------------------ mail cart
def mail_cart(rt):
    D = 4.0
    cart = node('mail_cart', rt, (0, 0, 0))
    gm = mat('CartGrey', 0x5a6068, .5, .4)
    for k, z in enumerate((.25, .6, .95)):
        box(f'mc_shelf{k}', (.5, .8, .02), (0, 0, z), gm, cart, bev=.006)
        for s in (-1, 1): box(f'mc_lip{k}{s}', (.5, .015, .04), (0, s * .395, z + .02), gm, cart)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'mc_post{sx}{sy}', (sx * .24, sy * .38, .12), (sx * .24, sy * .38, 1.0), .012, M_chrome(), cart, 10)
    tube('mc_handle', [(-.2, .38, 1.0), (-.2, .44, 1.08), (.2, .44, 1.08), (.2, .38, 1.0)], .014, M_dark(), cart, 8)
    wheels = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f'mc_fork{sx}{sy}', (.03, .04, .06), (sx * .22, sy * .36, .1), M_dark(), cart)
            w = node(f'mc_wheel{sx}{sy}', cart, (sx * .22, sy * .36, .05))
            cyl(f'mc_tire{sx}{sy}', .05, .03, (-.015, 0, 0), mat('CartTire', 0x111111, 0, .7), w, 20, rot=(0, math.pi / 2, 0))
            cyl(f'mc_hub{sx}{sy}', .02, .032, (-.016, 0, 0), M_chrome(), w, 12, rot=(0, math.pi / 2, 0))
            wheels.append(w)
    random.seed(12)
    ecol = [0xf4ead0, 0xffffff, 0xd8b878, 0xe8f0ff]
    for k in range(22):
        sh = (.25, .6, .95)[k % 3]
        x = random.uniform(-.18, .18); y = random.uniform(-.3, .3)
        e = box(f'mc_env{k}', (.22, .11, .004), (x, y, sh + .015 + (k // 3) * .006), mat(f'Env{ecol[k % 4]:06x}', ecol[k % 4], 0, .7), cart)
        e.rotation_euler = (0, 0, random.uniform(-.4, .4))
    for k in range(3):
        box(f'mc_parcel{k}', (.18, .14, .12), (-.1 + k * .12, -.2 + k * .2, .32 + .06 * (k == 1)), mat('Kraft', 0xb98a52, 0, .8), cart, bev=.004).rotation_euler = (0, 0, .2 * k)
    box('mc_tag', (.12, .003, .05), (0, -.403, .62), M_glow('MCTag', TEAL, .8), cart)
    clip(cart, 'roll', 'location', [(0, (0, 1.2, 0)), (D, (0, -1.2, 0))], linear=True)
    for w in wheels: clip(w, 'roll', 'rotation_euler', [(0, (0, 0, 0)), (D, (2.4 / .05, 0, 0))], linear=True)
    rest(2)

# ------------------------------------------------------------ binder shelf
def binder_shelf(rt):
    D = 3.0
    wd = mat('ShelfLaminate', 0xd9c4a0, 0, .5)
    W, Dp, H = 1.0, .32, .82
    box('bs_top', (W, Dp, .025), (0, 0, H), wd, rt, bev=.004)
    box('bs_bottom', (W, Dp, .03), (0, 0, .015), wd, rt)
    box('bs_mid', (W - .04, Dp, .02), (0, 0, .42), wd, rt)
    for s in (-1, 1): box(f'bs_side{s}', (.025, Dp, H), (s * (W / 2 - .0125), 0, H / 2), wd, rt)
    box('bs_back', (W, .01, H), (0, Dp / 2 - .005, H / 2), wd, rt)
    cols = [0x2a5aa8, 0xd8283a, 0x2a2a2a, 0x3a9a5a, 0xe8b020, 0x2a5aa8, 0x7a4ab0, 0x2a2a2a, 0xd86a2a, 0x3a9a5a, 0x2a5aa8]
    tgt = None
    for sh, z0 in enumerate((.03, .43)):
        x = -W / 2 + .04
        for k in range(11 if sh == 0 else 9):
            w = .07 if k % 3 else .05
            c = cols[(k + sh * 3) % len(cols)]
            b = node(f'binder{sh}_{k}', rt, (x + w / 2, 0, z0))
            box(f'binder_body{sh}{k}', (w, .28, .31), (0, 0, .155), mat(f'Binder{c:06x}', c, 0, .45), b, bev=.006)
            box(f'binder_label{sh}{k}', (w * .6, .002, .1), (0, -.141, .2), mat('BinderLabel', 0xfafafa, 0, .6), b)
            cyl(f'binder_ring{sh}{k}', w * .22, .004, (0, -.141, .07), M_chrome(), b, 12, rot=(math.pi / 2, 0, 0))
            if sh == 1 and k == 4: tgt = (b, x + w / 2, z0)
            x += w + .004
    b, bx, bz = tgt
    clip(b, 'pull', 'location', [(0, (bx, 0, bz)), (.3, (bx, 0, bz)), (1.0, (bx, -.22, bz + .01)), (1.3, (bx, -.26, bz + .01)), (2.3, (bx, -.26, bz + .01)), (2.8, (bx, 0, bz)), (D, (bx, 0, bz))])
    clip(b, 'pull', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.3, (0, -.25, 0)), (2.3, (0, -.25, 0)), (2.6, (0, 0, 0)), (D, (0, 0, 0))])
    rest(1.4)

for _f in (water_cooler, file_cabinet, stapler, dojang_stamp, calculator, time_clock, desk_phone, hole_punch, sticky_note_wall, tape_dispenser, mail_cart, binder_shelf):
    _f.keep_origin = True

ASSETS = {'ka_water_cooler': water_cooler, 'ka_file_cabinet': file_cabinet, 'ka_stapler': stapler, 'ka_dojang_stamp': dojang_stamp,
          'ka_calculator': calculator, 'ka_time_clock': time_clock, 'ka_desk_phone': desk_phone, 'ka_hole_punch': hole_punch,
          'ka_sticky_note_wall': sticky_note_wall, 'ka_tape_dispenser': tape_dispenser, 'ka_mail_cart': mail_cart, 'ka_binder_shelf': binder_shelf}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
