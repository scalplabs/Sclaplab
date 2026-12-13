"""Batch 17: city 2 - vehicles and street furniture for Korean street scenes.  run: python3 a_city2.py [name ...]
Front of every asset faces -Y (three.js +Z). A vehicle's right side is -X."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
import a_outdoor

TEAL, MAG = 0x15aba4, 0xdb078f
def M_glow(name, col, s=6.0): return mat(name, col, 0, .4, emit=col, emit_s=s)
def M_rubber(): return mat('Rubber', 0x141416, 0, .8)
def M_chrome(): return mat('Chrome', 0xe8eaee, 1, .12)
def M_steel(): return mat('Steel', 0xb8bcc2, 1, .3)
def M_dark(): return mat('Trim', 0x202125, 0, .5)
def M_tint(): return mat('TintGlass', 0x1a2229, .1, .04, coat=1)
def M_glass(): return mat('Glass', 0xf4f8f8, 0, .03, transm=1.0, ior=1.5)

def wheel(parent, nm, loc, R, w, side, rim_m=None, n_spoke=10, clip_name='drive', turns=3, secs=2):
    g = bpy.data.objects.new(nm, None); link(g, parent); g.location = loc
    a, b = R * .62, w / 2
    tire = lathe(nm + '_tire', [(a, -b), (R * .92, -b), (R, -b * .7), (R, b * .7), (R * .92, b), (a, b)], m=M_rubber(), parent=g, n=48, close_top=False, close_bot=False)
    tire.rotation_euler = (0, math.pi / 2, 0)
    rim = lathe(nm + '_rim', [(0, 0), (a * 1.02, 0), (a * 1.02, b * .3), (a * .3, b * .55), (0, b * .6)], m=rim_m or M_chrome(), parent=g, n=n_spoke, smooth=False)
    rim.rotation_euler = (0, side * math.pi / 2, 0); rim.location = (side * b * .35, 0, 0)
    clip(g, clip_name, 'rotation_euler', [(0, (0, 0, 0)), (secs, (-2 * math.pi * turns, 0, 0))], linear=True)
    return g

def step_scale(ob, name, on_spans, total):
    """visibility by scale: 1 inside each (t0, t1) span, 0 outside; hard steps"""
    eps = .001; keys = []
    s0 = 1 if any(a <= 0 < b for a, b in on_spans) else 0
    keys.append((0, (s0,) * 3))
    for a, b in on_spans:
        if a > 0: keys += [(a - eps, (0,) * 3), (a, (1,) * 3)]
        if b < total: keys += [(b - eps, (1,) * 3), (b, (0,) * 3)]
    keys.append((total, (keys[-1][1][0],) * 3))
    keys.sort(key=lambda k: k[0])
    clip(ob, name, 'scale', keys, linear=True)

# ------------------------------------------------------------ city bus (Korean blue city bus)
def city_bus(rt):
    P = mat('BusBlue', 0x2b63c6, .3, .3, coat=.8); W2 = mat('BusWhite', 0xf1f3f5, .2, .35, coat=.6)
    G = M_tint(); K = M_dark()
    L, W, H = 10.6, 2.5, 3.05
    box('body_lower', (W, L, 1.0), (0, 0, .95), P, rt, bev=.12, seg=4)
    box('body_band', (W + .004, L - .1, .12), (0, 0, 1.5), W2, rt, bev=.03)
    box('body_upper', (W - .02, L - .05, 1.45), (0, 0, 2.27), W2, rt, bev=.18, seg=5)
    box('roof_pod', (W - .5, 3.2, .28), (0, 1.8, 3.1), W2, rt, bev=.1, seg=4)
    # window band both sides (dark glass) with pillars
    for s in (-1, 1):
        box(f'win_band{s}', (.02, L - 2.0, 1.05), (s * (W / 2 + .003), .4, 2.15), G, rt, bev=.01)
        for i in range(7):
            y = -3.9 + i * 1.45
            box(f'pillar{s}_{i}', (.03, .09, 1.06), (s * (W / 2 + .012), y, 2.15), K, rt)
    box('windshield', (W - .25, .04, 1.55), (0, -L / 2 - .005, 2.05), G, rt, bev=.06, rot=(-.06, 0, 0))
    box('rear_window', (W - .5, .04, .8), (0, L / 2 + .005, 2.3), G, rt, bev=.04)
    # destination LED sign
    box('dest_frame', (W - .5, .05, .32), (0, -L / 2 - .02, 2.86), K, rt, bev=.02)
    text('dest_text', 'KURO  101', .2, (0, -L / 2 - .05, 2.79), M_glow('LedAmber', 0xffb020, 5), rt, .003)
    text('route_no', '101', .55, (0, .3, 2.3), mat('RouteNo', 0xffffff, 0, .4), rt, .01, rot=(math.pi / 2, 0, math.pi / 2))
    rn = bpy.data.objects['route_no']; rn.location = (W / 2 + .012, 2.5, 1.0); rn.rotation_euler = (math.pi / 2, 0, math.pi / 2)
    # front: lights, bumper, mirrors
    for s in (-1, 1):
        box(f'headlight{s}', (.42, .04, .16), (s * .85, -L / 2 - .01, .78), M_glow('Headlight', 0xfff4e0, 2), rt, bev=.03)
        box(f'taillight{s}', (.14, .04, .55), (s * (W / 2 - .15), L / 2 + .01, 1.0), M_glow('Taillight', 0xff2020, 2), rt, bev=.03)
        arm = tube(f'mirror_arm{s}', [(s * (W / 2 - .05), -L / 2 + .25, 2.6), (s * (W / 2 + .35), -L / 2 - .1, 2.7), (s * (W / 2 + .4), -L / 2 - .45, 2.3)], .025, K, rt)
        box(f'mirror{s}', (.08, .2, .4), (s * (W / 2 + .4), -L / 2 - .45, 2.15), K, rt, bev=.03)
    box('bumper_f', (W + .02, .2, .32), (0, -L / 2 - .02, .48), K, rt, bev=.08, seg=3)
    box('bumper_r', (W + .02, .2, .32), (0, L / 2 + .02, .48), K, rt, bev=.08, seg=3)
    box('plate_f', (.52, .015, .13), (0, -L / 2 - .13, .5), mat('Plate', 0xf2f2f2, 0, .5), rt, bev=.005)
    # doors on the right (-X): front and middle, two leaves each, slide outward-sideways on 'open'
    for nm, y in (('front', -L / 2 + .95), ('mid', .6)):
        box(f'doorway_{nm}', (.02, 1.3, 2.3), (-W / 2 - .002, y, 1.4), K, rt)
        for k in (-1, 1):
            d = box(f'door_{nm}{k}', (.05, .62, 2.25), (-W / 2 - .03, y + k * .32, 1.42), G, rt, bev=.02)
            box(f'door_{nm}{k}_frame', (.06, .64, .1), (0, 0, -1.08), K, d)
            box(f'door_{nm}{k}_frame2', (.06, .64, .08), (0, 0, 1.09), K, d)
            clip(d, 'open', 'location', [(0, tuple(d.location)), (.8, (-W / 2 - .12, y + k * .95, 1.42))])
    # wheels (2 axles), wheel arches
    R = .52
    for nm, x, y in (('wheel_fl', 1, -L / 2 + 2.3), ('wheel_fr', -1, -L / 2 + 2.3), ('wheel_rl', 1, L / 2 - 2.6), ('wheel_rr', -1, L / 2 - 2.6)):
        wheel(rt, nm, (x * (W / 2 - .2), y, R), R, .32, x, M_steel())
        torus(f'arch_{nm}', R + .08, .06, (x * (W / 2 - .01), y, R), K, rt, 36, 8, rot=(0, math.pi / 2, 0), arc=math.pi, a0=0)
    rest(0)

# ------------------------------------------------------------ taxi (reuses the car body, orange paint, roof sign)
def taxi(rt):
    mat('CarPaint', 0xe8792b, .4, .3, coat=1.0)
    a_outdoor.car(rt)
    sign = box('roof_sign', (.55, .22, .18), (0, .22, 1.55), M_glow('TaxiSign', 0xfff1c9, 2.5), rt, bev=.05, seg=3)
    box('roof_sign_base', (.6, .26, .03), (0, .22, 1.46), M_dark(), rt, bev=.01)
    for s in (-1, 1):
        text(f'taxi_txt{s}', 'TAXI', .1, (0, .22 + s * .112, 1.51), mat('TaxiTxt', 0x1d1d22, 0, .5), rt, .002, rot=(math.pi / 2, 0, 0 if s < 0 else math.pi))
        box(f'stripe{s}', (.005, 2.6, .06), (s * .871, 0, .72), mat('Checker', 0x1d1d22, 0, .5), rt)

# ------------------------------------------------------------ delivery truck (1-ton Korean pickup with box)
def delivery_truck(rt):
    P = mat('TruckBlue', 0x2c5aa8, .3, .3, coat=.8); Bx = mat('CargoBox', 0xe9ecef, .2, .5); G = M_tint(); K = M_dark()
    W = 1.74
    cab = box('cab', (W, 1.55, 1.25), (0, -1.7, 1.25), P, rt, bev=.14, seg=5)
    box('cab_lower', (W, 1.6, .5), (0, -1.7, .65), P, rt, bev=.08, seg=3)
    box('windshield', (W - .2, .04, .65), (0, -2.47, 1.5), G, rt, bev=.04, rot=(-.2, 0, 0))
    for s in (-1, 1):
        box(f'side_win{s}', (.02, .8, .5), (s * (W / 2 + .002), -1.8, 1.55), G, rt, bev=.02)
        box(f'headlight{s}', (.3, .04, .14), (s * .6, -2.49, .95), M_glow('Headlight', 0xfff4e0, 2), rt, bev=.03)
        box(f'mirror{s}', (.06, .16, .22), (s * (W / 2 + .14), -2.2, 1.6), K, rt, bev=.02)
    box('grille', (.9, .03, .22), (0, -2.49, .72), K, rt, bev=.03)
    box('bumper', (W, .14, .22), (0, -2.5, .45), K, rt, bev=.06)
    box('chassis', (W - .2, 4.6, .2), (0, .2, .45), K, rt)
    cargo = box('cargo_box', (1.9, 2.9, 1.9), (0, 1.0, 1.6), Bx, rt, bev=.04, seg=2)
    for i in range(6): box(f'rib{i}', (1.94, .04, 1.9), (0, -.4 + i * .56, 1.6), mat('CargoRib', 0xc9cdd2, .6, .35), rt)
    # rear doors (swing open around their outer hinges)
    for s in (-1, 1):
        hinge = bpy.data.objects.new(f'rear_door{s}', None); link(hinge, rt); hinge.location = (s * .95, 2.47, 1.6)
        box(f'rear_door{s}_leaf', (.94, .04, 1.84), (-s * .47, 0, 0), Bx, hinge, bev=.02)
        box(f'rear_door{s}_bar', (.03, .05, 1.6), (-s * .3, .03, 0), M_steel(), hinge)
        clip(hinge, 'open', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, s * 1.9))])
    text('cargo_logo', 'KURO EXPRESS', .2, (0, 0, 0), mat('LogoTeal', TEAL, 0, .4), rt, .003)
    lg = bpy.data.objects['cargo_logo']; lg.location = (-.952, 1.0, 1.8); lg.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
    R = .36
    for nm, x, y in (('wheel_fl', 1, -1.6), ('wheel_fr', -1, -1.6), ('wheel_rl', 1, 1.5), ('wheel_rr', -1, 1.5)):
        wheel(rt, nm, (x * (W / 2 - .12), y, R), R, .22, x, M_steel())
    rest(0)

# ------------------------------------------------------------ delivery motorbike scooter with box
def motor_scooter(rt):
    P = mat('ScooterRed', 0xc8262c, .3, .3, coat=.8); K = M_dark(); S = M_steel()
    R = .26
    wheel(rt, 'wheel_f', (0, -.62, R), R, .11, 1, S, 6, turns=4)
    wheel(rt, 'wheel_r', (0, .58, R), R, .12, 1, S, 6, turns=4)
    # body: floorboard + rear cowl + front shield
    box('floorboard', (.34, .55, .08), (0, -.05, .32), K, rt, bev=.02)
    cowl = sphere('rear_cowl', .3, (0, .42, .6), P, rt, 32, 16, (1.05, 1.75, .9))
    box('seat', (.3, .62, .1), (0, .38, .86), mat('Seat', 0x1b1b1e, 0, .6), rt, bev=.045, seg=3)
    shield = box('leg_shield', (.42, .1, .7), (0, -.38, .62), P, rt, bev=.06, seg=4, rot=(.25, 0, 0))
    tube('fork', [(0, -.62, R), (0, -.52, .7), (0, -.47, .98)], .03, S, rt)
    box('headset', (.26, .16, .14), (0, -.47, 1.03), P, rt, bev=.05)
    sphere('headlight', .06, (0, -.56, 1.03), M_glow('Headlight', 0xfff4e0, 2), rt, 16, 8, (1, .5, 1))
    tube('handlebar', [(-.34, -.44, 1.08), (0, -.47, 1.09), (.34, -.44, 1.08)], .014, S, rt)
    for s in (-1, 1):
        cyl(f'grip{s}', .02, .1, (s * .3, -.44, 1.08), K, rt, 12, rot=(0, s * math.pi / 2, 0))
        box(f'mirror{s}', (.09, .02, .06), (s * .27, -.45, 1.32), K, rt, bev=.01)
        tube(f'mirror_stem{s}', [(s * .25, -.45, 1.1), (s * .27, -.45, 1.29)], .006, S, rt)
    torus('front_fender', .3, .035, (0, -.62, R), P, rt, 32, 8, rot=(0, math.pi / 2, 0), arc=math.pi * .8, a0=math.pi * .1)
    # delivery box on rack
    box('rack', (.36, .4, .03), (0, .78, .9), S, rt)
    db = box('delivery_box', (.46, .46, .42), (0, .8, 1.13), mat('BoxWhite', 0xf3f4f6, .1, .45), rt, bev=.04, seg=3)
    box('box_logo', (.3, .005, .1), (0, .57, 1.15), mat('LogoTeal', TEAL, 0, .4), rt, bev=.004)
    box('taillight', (.12, .03, .04), (0, .99, .72), M_glow('Taillight', 0xff2020, 2), rt, bev=.01)
    tube('kickstand', [(.1, .2, .3), (.17, .25, .02)], .01, S, rt)

# ------------------------------------------------------------ electric kickboard (shared e-scooter)
def kickboard(rt):
    P = mat('KickTeal', TEAL, .2, .35, coat=.6); K = M_dark(); S = M_steel()
    R = .1
    wheel(rt, 'wheel_f', (0, -.48, R), R, .05, 1, K, 6, turns=6)
    wheel(rt, 'wheel_r', (0, .46, R), R, .05, 1, K, 6, turns=6)
    box('deck', (.17, .82, .05), (0, 0, .13), P, rt, bev=.02, seg=3)
    box('deck_grip', (.15, .66, .005), (0, -.02, .157), mat('GripTape', 0x2a2b2e, 0, .95), rt)
    tube('stem', [(0, -.47, .16), (0, -.5, .6), (0, -.53, 1.08)], .022, P, rt)
    box('display', (.1, .07, .03), (0, -.53, 1.1), K, rt, bev=.01)
    box('display_glow', (.07, .045, .002), (0, -.53, 1.117), M_glow('KickScreen', 0x7fe7ff, 2), rt)
    tube('handlebar', [(-.24, -.53, 1.08), (.24, -.53, 1.08)], .014, S, rt)
    for s in (-1, 1): cyl(f'grip{s}', .02, .09, (s * .2, -.53, 1.08), K, rt, 12, rot=(0, s * math.pi / 2, 0))
    torus('rear_fender', .115, .015, (0, .46, R), P, rt, 24, 6, rot=(0, math.pi / 2, 0), arc=math.pi * .6, a0=math.pi * .2)
    box('qr_plate', (.06, .002, .06), (0, -.505, .75), mat('QR', 0xf2f2f2, 0, .5), rt)

# ------------------------------------------------------------ drink vending machine ('drop' = a can falls to the tray)
def vending_machine(rt):
    P = mat('VendRed', 0xb51f2a, .3, .35, coat=.5); K = M_dark(); G = M_glass()
    W, D, H = 1.0, .75, 1.85
    box('cabinet', (W, D, H), (0, 0, H / 2), P, rt, bev=.03)
    box('window_back', (.72, .02, 1.05), (-.08, -D / 2 + .1, 1.22), M_glow('VendBack', 0xffffff, 1.2), rt)
    box('window_glass', (.74, .02, 1.07), (-.08, -D / 2 - .002, 1.22), G, rt)
    box('window_frame', (.78, .03, 1.11), (-.08, -D / 2 + .005, 1.22), K, rt, bev=.01)
    cols = [0xd62f2f, 0x2a6ad6, 0x2fa84f, 0xf2b630, 0xe8e8ea, 0x8a3bd1, 0xff7a1f, 0x1fb8c4]
    rnd = random.Random(7)
    for r in range(4):
        z = .78 + r * .26
        box(f'shelf{r}', (.72, .16, .012), (-.08, -D / 2 + .16, z - .005), mat('Shelf', 0xdcdfe3, .5, .4), rt)
        for c in range(6):
            x = -.4 + c * .128; col = cols[(r * 3 + c) % len(cols)]
            m = mat(f'Can{col:06x}', col, .7, .3, coat=.5)
            cyl(f'can{r}_{c}', .03, .12, (x, -D / 2 + .16, z), m, rt, 20)
            cyl(f'can{r}_{c}_top', .029, .005, (x, -D / 2 + .16, z + .12), M_steel(), rt, 20)
            box(f'price{r}_{c}', (.05, .005, .02), (x, -D / 2 - .006, z - .035), M_glow('PriceLed', 0x5dff7a, 2), rt)
            box(f'btn{r}_{c}', (.03, .012, .012), (x, -D / 2 - .008, z - .06), mat('Btn', 0xf5f5f5, 0, .3), rt)
    # side panel: coin slot, bill acceptor, card reader, display
    x0 = .37
    box('panel', (.2, .02, 1.05), (x0, -D / 2 - .001, 1.22), mat('PanelGray', 0x3a3c40, .4, .4), rt, bev=.01)
    box('display', (.14, .01, .06), (x0, -D / 2 - .012, 1.6), M_glow('VendDisp', 0x5dff7a, 3), rt)
    box('coin_slot', (.012, .015, .05), (x0, -D / 2 - .015, 1.45), K, rt)
    box('bill_slot', (.1, .02, .03), (x0, -D / 2 - .015, 1.32), K, rt, bev=.005)
    box('card_reader', (.1, .03, .08), (x0, -D / 2 - .02, 1.18), mat('CardReader', 0x111214, .2, .3), rt, bev=.01)
    box('return_lever', (.03, .03, .05), (x0, -D / 2 - .02, 1.0), M_steel(), rt, bev=.005)
    # dispensing tray
    box('tray_opening', (.6, .02, .2), (-.08, -D / 2 + .001, .3), K, rt, bev=.01)
    box('tray_flap', (.58, .02, .18), (-.08, -D / 2 - .006, .3), mat('Flap', 0x2b2d31, .1, .3, alpha=.75), rt, bev=.01)
    box('logo_band', (W - .04, .01, .14), (0, -D / 2 - .002, 1.88 - .12), mat('VendWhite', 0xf3f3f3, 0, .4), rt)
    text('logo', 'KURO DRINKS', .08, (0, -D / 2 - .009, 1.735), mat('LogoTeal', TEAL, 0, .4), rt, .002)
    # the falling can
    fc = cyl('drop_can', .03, .12, (-.08 + .128, -D / 2 + .16, .78 + .26), mat('Cand62f2f', 0xd62f2f, .7, .3), rt, 20)
    clip(fc, 'drop', 'location', [(0, tuple(fc.location)), (.15, (fc.location.x, fc.location.y - .04, fc.location.z)), (.6, (fc.location.x, -D / 2 + .1, .28)),
                                   (.7, (fc.location.x, -D / 2 + .1, .3)), (.8, (fc.location.x, -D / 2 + .1, .28))])
    clip(fc, 'drop', 'rotation_euler', [(0, (0, 0, 0)), (.6, (1.57, 0, .3)), (.8, (1.57, 0, .3))])
    rest(0)

# ------------------------------------------------------------ ATM ('Screen' swappable, 'cash' = bills slide out)
def atm(rt):
    P = mat('AtmBody', 0xd8dcdf, .5, .35); K = M_dark(); A = mat('AtmTeal', TEAL, .2, .4)
    box('kiosk', (.75, .7, 1.5), (0, 0, .75), P, rt, bev=.03)
    box('hood', (.8, .2, .9), (0, -.4, 1.45), P, rt, bev=.04)
    box('hood_inner', (.68, .12, .78), (0, -.47, 1.43), K, rt)
    box('brand_band', (.76, .01, .12), (0, -.505, 1.82), A, rt)
    text('brand', 'KURO BANK', .07, (0, -.512, 1.795), mat('White', 0xffffff, 0, .4), rt, .002)
    scr = box('screen_bezel', (.4, .04, .3), (0, -.42, 1.33), mat('Bezel', 0x111214, .1, .3), rt, bev=.01, rot=(-.15, 0, 0))
    s = mesh_obj('screen', [(-.18, 0, -.13), (.18, 0, -.13), (.18, 0, .13), (-.18, 0, .13)], [(0, 1, 2, 3)], mat('Screen', 0xffffff, 0, .2, emit=0x9fe8ff, emit_s=1.2), rt)
    s.location = (0, -.442, 1.33); s.rotation_euler = (-.15, 0, 0); uv_plane(s, 'y')
    # keypad on a slanted shelf
    sh = box('keypad_shelf', (.5, .22, .04), (0, -.5, 1.05), P, rt, bev=.01, rot=(.35, 0, 0))
    for r in range(4):
        for c in range(3):
            box(f'key{r}{c}', (.035, .028, .012), (-.06 + c * .045, -.55 + r * .04 * math.cos(.35), 1.07 + r * .04 * math.sin(.35)), mat('Key', 0xb0b4b8, .7, .3), rt, bev=.003, rot=(.35, 0, 0))
    for i, col in enumerate((0xd62f2f, 0xf2b630, 0x2fa84f)):
        box(f'fkey{i}', (.045, .028, .012), (.11, -.55 + i * .04 * math.cos(.35), 1.07 + i * .014), mat(f'F{col:06x}', col, 0, .4), rt, bev=.003, rot=(.35, 0, 0))
    box('card_slot', (.1, .02, .025), (.2, -.52, 1.2), K, rt, bev=.004)
    sphere('card_led', .006, (.2, -.53, 1.225), M_glow('CardLed', 0x4bff7a, 4), rt, 8, 4)
    box('cash_slot', (.25, .03, .03), (0, -.48, .9), K, rt, bev=.006)
    cash = box('cash_bills', (.2, .1, .012), (0, -.44, .9), mat('Bill', 0x8fc79b, 0, .7), rt)
    clip(cash, 'cash', 'location', [(0, (0, -.44, .9)), (.3, (0, -.44, .9)), (1.2, (0, -.58, .9))])
    box('receipt_slot', (.07, .02, .008), (-.2, -.52, 1.2), K, rt)
    box('camera_dot', (.03, .01, .03), (0, -.46, 1.78), K, rt)
    rest(0)

# ------------------------------------------------------------ public phone booth (door 'open')
def phone_booth(rt):
    F = mat('BoothFrame', 0x3a7bd5, .5, .35); G = M_glass(); K = M_dark()
    W, D, H = 1.0, 1.0, 2.3
    box('base', (W + .06, D + .06, .08), (0, 0, .04), mat('BoothBase', 0x55595e, .2, .6), rt, bev=.01)
    box('roof', (W + .1, D + .1, .14), (0, 0, H + .07), F, rt, bev=.03)
    box('sign_band', (W + .02, D + .02, .18), (0, 0, H - .1), F, rt)
    for s in (-1, 1):
        text(f'sign_txt{s}', 'PHONE', .1, (0, s * (D / 2 + .013), H - .14), mat('White', 0xffffff, 0, .4), rt, .002, rot=(math.pi / 2, 0, 0 if s < 0 else math.pi))
    for x in (-1, 1):
        for y in (-1, 1):
            box(f'post{x}{y}', (.05, .05, H - .2), (x * (W / 2 - .025), y * (D / 2 - .025), (H - .2) / 2 + .08), F, rt)
    # side + back glass panels with mid rails
    for nm, size, loc in (('glass_l', (.012, D - .1, H - .32), (-W / 2 + .025, 0, (H - .2) / 2 + .08)),
                          ('glass_r', (.012, D - .1, H - .32), (W / 2 - .025, 0, (H - .2) / 2 + .08)),
                          ('glass_b', (W - .1, .012, H - .32), (0, D / 2 - .025, (H - .2) / 2 + .08))):
        box(nm, size, loc, G, rt)
    for z in (.9, 1.5):
        box(f'rail_l{z}', (.03, D - .1, .04), (-W / 2 + .025, 0, z), F, rt)
        box(f'rail_r{z}', (.03, D - .1, .04), (W / 2 - .025, 0, z), F, rt)
    # door hinged at -x front post
    hinge = bpy.data.objects.new('door', None); link(hinge, rt); hinge.location = (-W / 2 + .05, -D / 2 + .025, .1)
    box('door_frame_l', (.04, .04, H - .32), (.02, 0, (H - .32) / 2), F, hinge)
    box('door_frame_r', (.04, .04, H - .32), (W - .14, 0, (H - .32) / 2), F, hinge)
    box('door_frame_t', (W - .1, .04, .04), ((W - .1) / 2, 0, H - .34), F, hinge)
    box('door_frame_b', (W - .1, .04, .06), ((W - .1) / 2, 0, .03), F, hinge)
    box('door_rail', (W - .1, .04, .04), ((W - .1) / 2, 0, .9), F, hinge)
    box('door_glass', (W - .14, .01, H - .38), ((W - .1) / 2, 0, (H - .32) / 2), G, hinge)
    box('door_handle', (.02, .05, .25), (W - .18, -.04, 1.05), M_steel(), hinge, bev=.005)
    clip(hinge, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.9, (0, 0, -1.7))])
    # payphone on back wall
    ph = box('payphone', (.3, .12, .45), (0, D / 2 - .1, 1.35), mat('PhoneSilver', 0xb7bcc1, .7, .3), rt, bev=.02)
    box('phone_display', (.16, .01, .05), (0, D / 2 - .165, 1.5), M_glow('PhoneDisp', 0x8cf0ff, 2), rt)
    for r in range(4):
        for c in range(3): box(f'pkey{r}{c}', (.03, .01, .025), (-.05 + c * .04, D / 2 - .165, 1.43 - r * .035), M_steel(), rt, bev=.003)
    box('handset', (.06, .06, .24), (-.18, D / 2 - .15, 1.36), K, rt, bev=.025, seg=3)
    tube('cord', [(-.18, D / 2 - .15, 1.24), (-.2, D / 2 - .16, 1.1), (-.12, D / 2 - .14, 1.05), (-.1, D / 2 - .12, 1.2)], .006, K, rt)
    box('shelf', (.4, .22, .03), (0, D / 2 - .15, 1.05), F, rt, bev=.01)
    rest(0)

# ------------------------------------------------------------ Korean red postbox
def postbox(rt):
    R = mat('PostRed', 0xd3232d, .3, .35, coat=.5); K = M_dark()
    W, D, H = .55, .45, 1.25
    box('legs_base', (W - .06, D - .06, .1), (0, 0, .05), K, rt)
    body = box('body', (W, D, H - .3), (0, 0, .1 + (H - .3) / 2), R, rt, bev=.04, seg=3)
    top = cyl('dome', W / 2, D, (0, D / 2, H - .2), R, rt, 48, rot=(math.pi / 2, 0, 0))
    bm_cut = box('dome_cut', (W + .1, D + .2, .5), (0, 0, H - .45), None, rt)
    boolean(top, [bm_cut])
    box('slot_frame', (.3, .03, .07), (0, -D / 2 - .01, H - .38), mat('SlotSilver', 0xc4c8cc, .8, .3), rt, bev=.01)
    box('slot', (.24, .04, .025), (0, -D / 2 - .012, H - .38), K, rt)
    box('label', (.3, .005, .14), (0, -D / 2 - .002, .62), mat('White', 0xffffff, 0, .4), rt, bev=.004)
    text('label_txt', 'POST', .07, (0, -D / 2 - .006, .595), R, rt, .002)
    box('door_line', (W - .08, .004, .004), (0, -D / 2 - .001, .3), K, rt)
    box('lock', (.04, .02, .05), (0, -D / 2 - .01, .4), mat('SlotSilver', 0xc4c8cc, .8, .3), rt, bev=.005)
    # swallow logo stand-in: white disc with a wing mark
    cyl('logo_disc', .07, .006, (.0, -D / 2 - .003, .87), mat('White', 0xffffff, 0, .4), rt, 32, rot=(math.pi / 2, 0, 0))
    extrude_shape('logo_wing', [(-.045, 0), (.05, .02), (.01, .045), (.035, .005)], .004, R, rt).location = (0, -D / 2 - .008, .86)

# ------------------------------------------------------------ traffic light pole ('cycle': green 5s, amber 1s, red 6s)
def traffic_light(rt):
    S = mat('PoleGray', 0x6f757b, .6, .45); K = M_dark()
    cyl('base', .14, .1, (0, 0, 0), S, rt, 24)
    cyl('pole', .07, 5.4, (0, 0, .1), S, rt, 24)
    tube('arm', [(0, 0, 5.2), (0, -1.8, 5.3), (0, -3.6, 5.35)], .05, S, rt)
    head = box('head', (1.25, .28, .38), (0, -3.2, 5.0), K, rt, bev=.05, seg=3)
    box('backplate', (1.4, .03, .5), (0, -3.05, 5.0), mat('Backplate', 0x111214, 0, .6), rt, bev=.02)
    cols = (('red', 0xff2a2a, -.42), ('amber', 0xffb020, -.14), ('arrow', 0x3cff7a, .14), ('green', 0x3cff7a, .42))
    for nm, col, x in cols:
        cyl(f'{nm}_off', .12, .02, (x, -3.35, 5.0), mat(f'Off_{nm}', ((col >> 16) // 5 << 16) | (((col >> 8) & 255) // 5 << 8) | ((col & 255) // 5), 0, .2), rt, 32, rot=(math.pi / 2, 0, 0))
        torus(f'{nm}_visor', .14, .015, (x, -3.36, 5.0), K, rt, 32, 6, rot=(math.pi / 2, 0, 0), arc=math.pi, a0=0)
        lit = cyl(f'{nm}_on', .121, .022, (x, -3.352, 5.0), M_glow(f'On_{nm}', col, 8), rt, 32, rot=(math.pi / 2, 0, 0))
        spans = {'green': [(0, 5)], 'amber': [(5, 6)], 'red': [(6, 12)], 'arrow': [(9, 12)]}[nm]
        step_scale(lit, 'cycle', spans, 12)
    rest(1)

# ------------------------------------------------------------ pedestrian signal ('cycle': red figure 6s, green 5s, green blinks 1s)
def ped_signal(rt):
    S = mat('PoleGray', 0x6f757b, .6, .45); K = M_dark()
    cyl('base', .1, .08, (0, 0, 0), S, rt, 24)
    cyl('pole', .05, 2.9, (0, 0, .08), S, rt, 24)
    hd = box('head', (.36, .22, .7), (0, -.15, 2.55), K, rt, bev=.03)
    box('hood_top', (.38, .12, .02), (0, -.3, 2.9), K, rt)
    stand = [(-.03, 0), (.03, 0), (.03, .1), (.05, .1), (.05, .2), (.015, .22), (.03, .25), (0, .28), (-.03, .25), (-.015, .22), (-.05, .2), (-.05, .1), (-.03, .1)]
    walk = [(-.05, 0), (-.02, 0), (0, .08), (.03, 0), (.06, 0), (.02, .12), (.05, .18), (.02, .21), (.03, .25), (0, .28), (-.03, .24), (-.02, .2), (-.06, .14), (-.03, .12)]
    for nm, pts, z, col, spans in (('red', stand, 2.62, 0xff2a2a, [(0, 6)]), ('green', walk, 2.24, 0x3cff7a, [(6, 11), (11.25, 11.5), (11.75, 12)])):
        box(f'{nm}_lens', (.28, .01, .3), (0, -.262, z + .14), mat(f'Lens_{nm}', 0x0d0e10, 0, .2), rt)
        off = extrude_shape(f'{nm}_fig_off', pts, .004, mat(f'Off_{nm}', ((col >> 16) // 5 << 16) | (((col >> 8) & 255) // 5 << 8) | ((col & 255) // 5), 0, .3), rt); off.location = (0, -.269, z)
        on = extrude_shape(f'{nm}_fig_on', pts, .006, M_glow(f'On_{nm}', col, 8), rt); on.location = (0, -.272, z)
        step_scale(on, 'cycle', spans, 12)
    # countdown box + push button
    box('countdown', (.3, .18, .18), (0, -.12, 2.06), K, rt, bev=.02)
    text('count_txt', '12', .11, (0, -.215, 2.02), M_glow('Count', 0x3cff7a, 5), rt, .002)
    box('button_box', (.12, .1, .18), (0, -.07, 1.1), mat('BtnYellow', 0xf2c230, .1, .4), rt, bev=.02)
    cyl('button', .03, .02, (0, -.12, 1.1), mat('Btn', 0xf5f5f5, 0, .3), rt, 24, rot=(math.pi / 2, 0, 0))
    rest(7)

# ------------------------------------------------------------ utility pole with sagging wires (Korean alley)
def utility_pole(rt):
    C = mat('PoleConcrete', 0xb7b4ad, 0, .8, tex='concrete_col.jpg'); K = M_dark(); I = mat('Insulator', 0xe9eef2, 0, .2, coat=.8)
    cyl('pole', .17, 10.5, (0, 0, 0), C, rt, 32, r2=.12)
    for z, w in ((9.6, 2.0), (8.7, 1.6)):
        box(f'crossarm{z}', (w, .1, .1), (0, 0, z), mat('Galv', 0x9da3a8, .8, .4), rt)
        for x in (-w / 2 + .1, 0, w / 2 - .1):
            cyl(f'ins{z}_{x:.2f}', .035, .14, (x, 0, z + .05), I, rt, 12)
            for k in range(3): cyl(f'insd{z}_{x:.2f}_{k}', .05, .012, (x, 0, z + .07 + k * .035), I, rt, 16)
    tr = cyl('transformer', .28, .75, (0, -.4, 7.4), mat('TransGray', 0x8c9298, .5, .5), rt, 32)
    cyl('trans_lid', .3, .05, (0, -.4, 8.15), mat('TransGray', 0x8c9298, .5, .5), rt, 32)
    box('trans_bracket', (.12, .3, .6), (0, -.17, 7.7), K, rt)
    for i in range(3): cyl(f'step{i}', .015, .3, (.12, 0, 2.5 + i * .5), mat('Galv', 0x9da3a8, .8, .4), rt, 8, rot=(0, math.pi / 2, 0))
    box('pole_tag', (.18, .005, .25), (0, -.15, 2.2), mat('White', 0xffffff, 0, .4), rt)
    # wires sagging toward +-y (out of shot to neighbouring poles), 7 m each side
    for z, w in ((9.6, 2.0), (8.7, 1.6)):
        for x in (-w / 2 + .1, 0, w / 2 - .1):
            # hangs from the insulator at y=0 down to mid-span (lowest point) 7 m away on each side
            pts = [(x, y, z + .14 - .6 * math.sin(math.pi * abs(y) / 14)) for y in (-7 + 14 * i / 24 for i in range(25))]
            tube(f'wire{z}_{x:.2f}', pts, .008, K, rt, 6)
    # communication cable bundle lower down
    pts = [(.2, -7 + 14 * i / 24, 6.0 - .5 * math.sin(math.pi * abs(-7 + 14 * i / 24) / 14)) for i in range(25)]
    tube('cable_bundle', pts, .03, K, rt, 8)
    cyl('cable_coil', .15, .1, (.25, -.05, 5.2), K, rt, 24, rot=(math.pi / 2, 0, 0))
    torus('coil_loop', .2, .02, (.25, -.05, 5.0), K, rt, 32, 6, rot=(math.pi / 2, 0, 0))

# ------------------------------------------------------------ billboard on posts ('AdPanel' swappable)
def billboard(rt):
    S = mat('Galv', 0x9da3a8, .8, .4); K = M_dark()
    for x in (-2.2, 2.2):
        cyl(f'post{x}', .18, 5.0, (x, .2, 0), S, rt, 24)
    box('frame', (6.4, .25, 3.2), (0, .1, 6.4), K, rt, bev=.04)
    p = mesh_obj('ad_panel', [(-3.05, 0, -1.45), (3.05, 0, -1.45), (3.05, 0, 1.45), (-3.05, 0, 1.45)], [(0, 1, 2, 3)],
                 mat('AdPanel', 0xffffff, 0, .4, emit=0xffffff, emit_s=.6, tex='facade_day_col.jpg' if False else None), rt)
    p.location = (0, -.03, 6.4); uv_plane(p, 'y')
    text('ad_text', 'KURO', .9, (0, -.04, 6.1), M_glow('AdTeal', TEAL, 3), rt, .02)
    text('ad_sub', 'think again', .3, (0, -.04, 5.5), mat('AdInk', 0x1d1d22, 0, .5), rt, .01)
    box('catwalk', (6.4, .8, .06), (0, -.45, 4.75), mat('Grate', 0x5d6166, .7, .5), rt)
    for x in (-3.0, -1.5, 0, 1.5, 3.0):
        tube(f'lamp_arm{x}', [(x, -.1, 4.8), (x, -.7, 5.0), (x, -.9, 5.1)], .02, S, rt)
        box(f'lamp{x}', (.25, .15, .1), (x, -.9, 5.12), K, rt, bev=.02, rot=(.6, 0, 0))
        box(f'lamp_glow{x}', (.2, .02, .06), (x, -.95, 5.18), M_glow('LampWarm', 0xffe1a8, 6), rt, rot=(.6, 0, 0))
    for x in (-3.1, 3.1): tube(f'rail{x}', [(x, -.85, 4.78), (x, -.85, 5.3)], .015, S, rt)
    tube('railing', [(-3.1, -.85, 5.3), (3.1, -.85, 5.3)], .015, S, rt)

# ------------------------------------------------------------ pojangmacha (orange street-food tent)
def pojangmacha(rt):
    O = mat('TentOrange', 0xe86b25, 0, .7, double=True); C = mat('ClearVinyl', 0xf2f7f8, 0, .05, alpha=.35, double=True)
    K = M_dark(); S = M_steel()
    W, D, H = 3.2, 2.4, 2.2
    # frame
    for x in (-1, 1):
        for y in (-1, 1):
            cyl(f'post{x}{y}', .025, H, (x * W / 2, y * D / 2, 0), S, rt, 12)
    # roof: gable tarp
    rv = [(-W / 2 - .1, -D / 2 - .15, H), (W / 2 + .1, -D / 2 - .15, H), (W / 2 + .1, 0, H + .55), (-W / 2 - .1, 0, H + .55),
          (W / 2 + .1, D / 2 + .15, H), (-W / 2 - .1, D / 2 + .15, H)]
    roof = mesh_obj('roof', rv, [(0, 1, 2, 3), (3, 2, 4, 5)], O, rt); solidify(roof, .01)
    for x in (-1, 1):
        g = mesh_obj(f'gable{x}', [(x * W / 2, -D / 2, H), (x * W / 2, D / 2, H), (x * W / 2, 0, H + .55)], [(0, 1, 2)], O, rt)
    # walls: orange skirt band + clear vinyl upper, front has a rolled-up door flap
    for nm, a, b in (('back', (-W / 2, D / 2), (W / 2, D / 2)), ('left', (-W / 2, -D / 2), (-W / 2, D / 2)), ('right', (W / 2, -D / 2), (W / 2, D / 2))):
        (x0, y0), (x1, y1) = a, b
        mesh_obj(f'skirt_{nm}', [(x0, y0, 0), (x1, y1, 0), (x1, y1, .8), (x0, y0, .8)], [(0, 1, 2, 3)], O, rt)
        mesh_obj(f'vinyl_{nm}', [(x0, y0, .8), (x1, y1, .8), (x1, y1, H), (x0, y0, H)], [(0, 1, 2, 3)], C, rt)
    for x0, x1 in ((-W / 2, -W / 2 + .7), (W / 2 - .7, W / 2)):
        mesh_obj(f'front_vinyl{x0:.1f}', [(x0, -D / 2, 0), (x1, -D / 2, 0), (x1, -D / 2, H), (x0, -D / 2, H)], [(0, 1, 2, 3)], C, rt)
    cyl('door_roll', .1, W - 1.4, (-W / 2 + .7, -D / 2 - .05, H - .15), C, rt, 16, rot=(0, math.pi / 2, 0))
    box('sign_band', (W + .2, .03, .3), (0, -D / 2 - .17, H - .05), mat('TentWhite', 0xf4f1ea, 0, .7), rt)
    text('sign_txt', 'KURO POCHA', .17, (0, -D / 2 - .19, H - .12), mat('SignRed', 0xc8262c, 0, .5), rt, .003)
    # inside: counter with pots, table, stools, warm bulb
    box('counter', (W - .4, .5, .9), (0, D / 2 - .35, .45), mat('CounterSteel', 0xc5c9ce, .9, .35), rt, bev=.02)
    for i, x in enumerate((-.9, -.2, .6)):
        cyl(f'pot{i}', .17, .2, (x, D / 2 - .35, .9), S, rt, 32)
        cyl(f'pot{i}_soup', .16, .005, (x, D / 2 - .35, 1.06), mat(['Tteok', 'Eomuk', 'Soup'][i], [0xd8402a, 0xd9b77a, 0xc98a3a][i], 0, .3, coat=.6), rt, 32)
    for k in range(6):
        cyl(f'skewer{k}', .004, .35, (-.2 + (k - 2.5) * .04, D / 2 - .35, .95), mat('Skewer', 0xd9c49a, 0, .6), rt, 6, rot=(.25, 0, 0))
    box('table', (1.1, .7, .04), (0, -.25, .68), mat('TableTop', 0xe8e5dc, 0, .5), rt, bev=.01)
    for x in (-.5, .5):
        for y in (-.27, .27): cyl(f'tleg{x}{y}', .02, .66, (x, -.25 + y * .9, 0), S, rt, 8)
    for i, (x, y) in enumerate(((-.75, -.25), (.75, -.25), (0, -.85), (0, .35))):
        cyl(f'stool{i}', .16, .04, (x, y, .42), mat('StoolRed', 0xd3232d, 0, .4), rt, 24)
        for k in range(4):
            a = k * math.pi / 2 + .4
            tube(f'stool{i}_leg{k}', [(x + .12 * math.cos(a), y + .12 * math.sin(a), .42), (x + .17 * math.cos(a), y + .17 * math.sin(a), 0)], .012, mat('StoolRed', 0xd3232d, 0, .4), rt, 6)
    cyl('soju_bottle', .035, .2, (.15, -.2, .7), mat('SojuGreen', 0x2f8a4a, 0, .05, transm=.8, ior=1.5), rt, 16)
    for x in (-.2, .3): cyl(f'shot{x}', .02, .05, (x, -.35, .7), M_glass(), rt, 16)
    tube('bulb_wire', [(0, 0, H + .5), (0, 0, H - .1)], .005, K, rt)
    sphere('bulb', .06, (0, 0, H - .15), M_glow('BulbWarm', 0xffd48a, 10), rt, 16, 8)

# ------------------------------------------------------------ parking barrier gate ('open' raises the arm)
def parking_gate(rt):
    Y = mat('GateYellow', 0xf2c230, .2, .4); K = M_dark()
    box('cabinet', (.35, .35, 1.0), (0, 0, .5), Y, rt, bev=.03)
    box('cabinet_top', (.4, .4, .05), (0, 0, 1.03), K, rt, bev=.01)
    sphere('lamp', .06, (0, 0, 1.1), M_glow('GateLamp', 0xff8a1a, 4), rt, 16, 8)
    piv = bpy.data.objects.new('arm', None); link(piv, rt); piv.location = (.2, 0, .85)
    arm = box('arm_bar', (3.5, .06, .1), (1.75, 0, 0), mat('White', 0xffffff, 0, .4), piv, bev=.02)
    for i in range(6): box(f'stripe{i}', (.25, .065, .102), (.35 + i * .55, 0, 0), mat('StripeRed', 0xd3232d, 0, .4), piv)
    box('arm_tip', (.06, .08, .14), (3.5, 0, 0), K, piv, bev=.01)
    clip(piv, 'open', 'rotation_euler', [(0, (0, 0, 0)), (1.2, (0, -1.45, 0))])
    box('rest_post', (.08, .08, .82), (3.6, 0, .41), Y, rt)
    # ticket kiosk with screen
    box('kiosk', (.35, .3, 1.3), (-.6, -.4, .65), mat('KioskGray', 0x5d6166, .4, .4), rt, bev=.03)
    s = mesh_obj('screen', [(-.1, 0, -.07), (.1, 0, -.07), (.1, 0, .07), (-.1, 0, .07)], [(0, 1, 2, 3)], mat('Screen', 0xffffff, 0, .2, emit=0x9fe8ff, emit_s=1.2), rt)
    s.location = (-.6, -.555, 1.05); uv_plane(s, 'y')
    box('ticket_slot', (.1, .02, .02), (-.6, -.555, .85), K, rt)
    rest(0)

# ------------------------------------------------------------ CCTV pole ('pan')
def cctv(rt):
    S = mat('PoleGray', 0x6f757b, .6, .45); K = M_dark(); W2 = mat('CamWhite', 0xeceff1, .1, .35)
    cyl('pole', .06, 3.6, (0, 0, 0), S, rt, 24)
    box('sign', (.4, .02, .3), (0, -.07, 2.2), mat('SignYellow', 0xf2c230, 0, .4), rt, bev=.01)
    text('sign_txt', 'CCTV', .09, (0, -.085, 2.18), mat('AdInk', 0x1d1d22, 0, .5), rt, .002)
    box('bracket', (.06, .5, .06), (0, -.25, 3.5), S, rt)
    piv = bpy.data.objects.new('camera_head', None); link(piv, rt); piv.location = (0, -.48, 3.45)
    body = box('cam_body', (.14, .34, .14), (0, -.1, 0), W2, piv, bev=.03, seg=3)
    box('cam_hood', (.18, .4, .02), (0, -.12, .085), W2, piv, bev=.005)
    cyl('lens', .045, .02, (0, -.28, 0), K, piv, 24, rot=(math.pi / 2, 0, 0))
    sphere('lens_glass', .035, (0, -.29, 0), mat('LensGlass', 0x2b4f7a, .5, .05, coat=1), piv, 16, 8, (1, .3, 1))
    sphere('rec_led', .008, (.05, -.27, .04), M_glow('RecLed', 0xff2020, 6), piv, 8, 4)
    piv.rotation_euler = (-.25, 0, 0)
    clip(piv, 'pan', 'rotation_euler', [(0, (-.25, 0, -.7)), (3, (-.25, 0, .7)), (6, (-.25, 0, -.7))])
    rest(1.5)

ASSETS = {'ka_city_bus': city_bus, 'ka_taxi': taxi, 'ka_delivery_truck': delivery_truck, 'ka_motor_scooter': motor_scooter,
          'ka_kickboard': kickboard, 'ka_vending_machine': vending_machine, 'ka_atm': atm, 'ka_phone_booth': phone_booth,
          'ka_postbox': postbox, 'ka_traffic_light': traffic_light, 'ka_ped_signal': ped_signal, 'ka_utility_pole': utility_pole,
          'ka_billboard': billboard, 'ka_pojangmacha': pojangmacha, 'ka_parking_gate': parking_gate, 'ka_cctv': cctv}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
