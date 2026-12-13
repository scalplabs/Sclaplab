"""Batch 54: gadgets & tech action set. Quad drone (fly: rotors spin, hovers & banks), VR headset (look), 3D printer (print: nozzle draws,
part grows), office printer (print: paper slides out), paper shredder (shred), robot vacuum (clean: roams, brushes spin), retro CRT TV (channel:
static then picture), walkie-talkie (talk: LED, antenna), arcade cabinet (play: joystick & screen), drawing tablet (draw: stylus traces a line),
gaming PC (rgb: fans spin, glow cycles), claw machine (grab: claw drops, grabs a plush, lifts).  run: python3 a_gadgets.py [name ...]"""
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
def spin(o, cname, D, axis=2, turns=1, sign=1):
    r = [0, 0, 0]; r[axis] = sign * turns * 2 * math.pi
    clip(o, cname, 'rotation_euler', [(0, (0, 0, 0)), (D, tuple(r))], linear=True)
def M_plastic(c, n='Plastic'): return mat(f'{n}{c:06x}', c, 0, .4, coat=.3)
M_dark = lambda: mat('GadgetDark', 0x1c1d22, .2, .35)

# ------------------------------------------------------------ quad drone
def drone(rt):
    d = node('drone', rt, (0, 0, 1.0))
    box('body', (.16, .22, .06), (0, 0, 0), M_plastic(0xf2f2f4), d, bev=.025)
    box('battery', (.1, .14, .03), (0, 0, .04), M_dark(), d, bev=.01)
    cam = node('gimbal', d, (0, -.12, -.04))
    sphere('cam_ball', .028, (0, 0, 0), M_dark(), cam, 16, 10)
    cyl('lens', .012, .01, (0, -.028, 0), mat('LensGlass', 0x1a2a4a, .5, .05, coat=1), cam, 12, rot=(math.pi / 2, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            tip = (sx * .2, sy * .2, .01)
            stick(f'arm{sx}{sy}', (0, 0, 0), tip, .012, M_plastic(0xf2f2f4), d, 8)
            cyl(f'motor{sx}{sy}', .02, .03, tip, M_dark(), d, 12)
            sphere(f'arm_led{sx}{sy}', .008, (sx * .2, sy * .2, -.005), M_glow('LEDGreen' if sy < 0 else 'LEDRed', 0x3aff6a if sy < 0 else 0xff3a3a, 6), d, 6, 4)
            pr = node(f'prop{sx}{sy}', d, (tip[0], tip[1], .045))
            for k in range(2):
                b = box(f'blade{sx}{sy}{k}', (.17, .022, .004), (0, 0, 0), mat('PropBlur', 0x2a2a2a, 0, .5, alpha=.75), pr)
                b.rotation_euler = (.12 * (1 if k else -1), 0, k * math.pi)
            spin(pr, 'fly', .25, 2, 4, sx * sy)
            box(f'leg{sx}{sy}', (.008, .008, .08), (sx * .06, sy * .08, -.06), M_dark(), d)
    clip(d, 'fly', 'location', cyck(4, [(0, 0, 1.0), (.3, .1, 1.08), (0, .2, 1.0), (-.3, .1, .95)]))
    clip(d, 'fly', 'rotation_euler', cyck(4, [(0, 0, 0), (.08, .12, .2), (0, 0, .4), (-.08, -.12, .2)]))
    clip(cam, 'fly', 'rotation_euler', cyck(4, [(-.3, 0, 0), (-.1, 0, .3), (-.4, 0, 0), (-.2, 0, -.3)]))
    rest(0)
drone.keep_origin = True

# ------------------------------------------------------------ VR headset on a stand, looks around with the strap; visor glows
def vr_headset(rt):
    lathe('stand_base', [(0, 0), (.12, 0), (.1, .02), (0, .02)], (0, 0, 0), M_dark(), rt, 24)
    stick('stand_post', (0, 0, .02), (0, 0, .3), .012, M_dark(), rt, 8)
    sphere('stand_head', .06, (0, 0, .36), mat('StandFoam', 0x2a2a30, 0, .9), rt, 16, 10, (1, 1.1, 1.2))
    hs = node('headset', rt, (0, 0, .37))
    box('visor', (.2, .1, .11), (0, -.07, 0), M_plastic(0xf4f4f6), hs, bev=.04)
    box('visor_front', (.18, .005, .08), (0, -.121, 0), mat('VisorBlack', 0x050507, .2, .05, coat=1), hs, bev=.01)
    gl = node('visor_glow', hs, (0, -.124, 0))
    box('visor_strip', (.16, .002, .008), (0, 0, -.03), M_glow('VisorTeal', TEAL, 6), gl)
    for s in (-1, 1): sphere(f'tracking_cam{s}', .008, (s * .08, -.123, .03), M_dark(), hs, 8, 6)
    torus('strap', .085, .012, (0, .0, 0), mat('Strap', 0x2a2a30, 0, .8), hs, 32, 6).scale = (1.15, 1.1, .7)
    stick('top_strap', (0, -.05, .05), (0, .08, .04), .01, mat('Strap', 0x2a2a30, 0, .8), hs, 6)
    for s in (-1, 1):
        c = node(f'controller{s}', rt, (s * .25, -.05, .02))
        torus(f'ring{s}', .05, .008, (0, 0, .12), M_plastic(0xf4f4f6), c, 24, 6, rot=(.6, 0, 0))
        cyl(f'grip{s}', .02, .12, (0, 0, 0), M_plastic(0xf4f4f6), c, 12)
        sphere(f'thumb{s}', .008, (0, -.02, .12), M_dark(), c, 8, 6)
    clip(hs, 'look', 'rotation_euler', cyck(4, [(0, 0, 0), (.15, 0, .5), (-.1, 0, 0), (.1, 0, -.5)]))
    clip(gl, 'look', 'scale', cyck(1, [(1, 1, 1), (1, 1, 2)]))
    rest(1)

# ------------------------------------------------------------ 3D printer: gantry, nozzle traces a spiral, the vase grows layer by layer
def printer_3d(rt):
    fr = M_dark()
    for sx in (-1, 1): stick(f'upright{sx}', (sx * .2, .1, 0), (sx * .2, .1, .5), .012, fr, rt, 8)
    stick('top_bar', (-.2, .1, .5), (.2, .1, .5), .012, fr, rt, 8)
    box('base', (.46, .42, .06), (0, 0, .03), fr, rt, bev=.01)
    box('screen', (.08, .01, .05), (.12, -.212, .04), M_glow('PrinterLCD', 0x3ad8ff, 3), rt)
    bed = node('bed', rt, (0, 0, .07))
    box('bed_plate', (.3, .3, .01), (0, 0, 0), mat('PEIBed', 0xb87a2a, .4, .4), bed)
    D = 6.0; H = .16
    part = node('part', bed, (0, 0, .005))
    lathe('vase', [(0, 0), (.04, 0), (.06, .04), (.065, .09), (.04, .14), (.045, H)], (0, 0, 0), mat('PLAMag', MAG, 0, .35, coat=.4), part, 32, close_top=False)
    clip(part, 'print', 'scale', [(0, (1, 1, .001)), (D * .95, (1, 1, 1)), (D, (1, 1, 1))], linear=True)
    part.scale = (1, 1, .001)
    xg = node('x_gantry', rt, (0, 0, .09))
    stick('x_rail', (-.2, .1, 0), (.2, .1, 0), .01, mat('Rail', 0xc0c4c8, 1, .3), xg, 8)
    clip(xg, 'print', 'location', [(0, (0, 0, .09)), (D * .95, (0, 0, .09 + H)), (D, (0, 0, .09 + H))], linear=True)
    hd = node('hotend', xg, (0, .02, 0))
    box('hotend_body', (.05, .06, .06), (0, 0, .015), M_plastic(0xf05a1a), hd, bev=.01)
    cyl('nozzle', .006, .02, (0, -.03, -.03), mat('Brass', 0xd8a84a, 1, .3), hd, 8)
    sphere('nozzle_glow', .004, (0, -.03, -.032), M_glow('HotTip', 0xff6a1a, 8), hd, 6, 4)
    N = 40
    keys = [(D * j / N, (math.cos(j * 1.9) * .05, .02 + math.sin(j * 1.9) * .05 + .03, 0)) for j in range(N + 1)]
    clip(hd, 'print', 'location', keys, linear=True)
    sp = node('spool', rt, (.25, .15, .55))
    cyl('spool_body', .08, .05, (-.025, 0, 0), M_plastic(MAG), sp, 24, rot=(0, math.pi / 2, 0))
    cyl('spool_hub', .03, .055, (-.0275, 0, 0), M_dark(), sp, 12, rot=(0, math.pi / 2, 0))
    spin(sp, 'print', D, 0, .5)
    rest(3)

# ------------------------------------------------------------ office printer: paper sheets feed out the front, status light blinks
def office_printer(rt):
    box('printer_body', (.45, .4, .22), (0, 0, .11), M_plastic(0xe8eaee), rt, bev=.02)
    box('scanner_lid', (.43, .36, .03), (0, .02, .235), M_plastic(0xd8dadf), rt, bev=.01)
    box('panel', (.15, .06, .02), (.12, -.17, .23), M_dark(), rt).rotation_euler = (.3, 0, 0)
    led = node('status_led', rt, (.06, -.19, .235))
    sphere('led_body', .007, (0, 0, 0), M_glow('PrintLED', 0x3aff6a, 6), led, 8, 6)
    clip(led, 'print', 'scale', cyck(.5, [(1, 1, 1), (.3, .3, .3)]))
    box('out_tray', (.3, .18, .006), (0, -.27, .07), M_plastic(0xd0d2d6), rt).rotation_euler = (-.1, 0, 0)
    box('paper_slot', (.3, .01, .01), (0, -.2, .1), mat('Slot', 0x050505, 0, 1), rt)
    D = 3.0
    for k in range(3):
        sh = node(f'sheet{k}', rt, (0, -.2, .1))
        box(f'sheet_body{k}', (.21, .297, .002), (0, -.1485, 0), mat('Paper', 0xfafafa, 0, .8), sh)
        for ln in range(6): box(f'sheet_text{k}{ln}', (.15 - (ln % 3) * .02, .006, .0005), (-.01, -.04 - ln * .025, .0012), mat('Ink', 0x222222, 0, .7), sh)
        t0 = k * 1.0
        clip(sh, 'print', 'location', [(0, (0, -.2, .1)), (t0, (0, -.2, .1)), (t0 + .9, (0, -.2 - .0, .1 - .003 * k)), (D, (0, -.2, .1 - .003 * k))])
        clip(sh, 'print', 'scale', [(0, (1, .001, 1)), (t0, (1, .001, 1)), (t0 + .9, (1, 1, 1)), (D, (1, 1, 1))])
        clip(sh, 'print', 'rotation_euler', [(0, (-.1, 0, 0)), (D, (-.1, 0, 0))])
        sh.scale = (1, .001, 1); sh.rotation_euler = (-.1, 0, 0)
    rest(2.5)

# ------------------------------------------------------------ paper shredder: sheet feeds down, strips pile in the bin
def shredder(rt):
    box('bin', (.32, .22, .4), (0, 0, .2), mat('BinClear', 0xdfe8f0, 0, .1, transm=.6, alpha=.5), rt, bev=.01)
    box('head', (.34, .24, .1), (0, 0, .45), M_dark(), rt, bev=.015)
    box('slot', (.24, .01, .01), (0, 0, .5), mat('Slot', 0x050505, 0, 1), rt)
    led = node('led', rt, (.13, -.1, .5))
    sphere('led_body', .006, (0, 0, 0), M_glow('ShredLED', 0x3aff6a, 6), led, 8, 6)
    D = 3.0
    sh = node('sheet', rt, (0, 0, .5))
    box('sheet_body', (.21, .002, .297), (0, 0, .1485), mat('Paper', 0xfafafa, 0, .8), sh)
    box('stamp', (.06, .003, .03), (.04, -.001, .25), mat('RedStamp', 0xd82a2a, 0, .6), sh)
    clip(sh, 'shred', 'location', [(0, (0, 0, .5)), (.3, (0, 0, .5)), (2.3, (0, 0, .2)), (D, (0, 0, .2))])
    clip(sh, 'shred', 'scale', [(0, (1, 1, 1)), (.3, (1, 1, 1)), (2.3, (1, 1, .001)), (D, (1, 1, .001))])
    random.seed(54)
    pile = node('pile', rt, (0, 0, .01))
    for k in range(30):
        x, y = random.uniform(-.13, .13), random.uniform(-.08, .08)
        box(f'strip{k}', (.006, .002, .12), (x, y, .06), mat('Paper', 0xfafafa, 0, .8), pile).rotation_euler = (random.uniform(-.8, .8), random.uniform(-1.2, 1.2), 0)
    clip(pile, 'shred', 'scale', [(0, (1, 1, .3)), (.5, (1, 1, .3)), (2.5, (1, 1, 1)), (D, (1, 1, 1))])
    for k in range(10):
        st = node(f'falling_strip{k}', rt)
        box(f'fstrip{k}', (.006, .002, .1), (0, 0, 0), mat('Paper', 0xfafafa, 0, .8), st)
        x = -.1 + k * .022; t0 = .4 + (k % 5) * .35
        clip(st, 'shred', 'location', [(0, (x, 0, .38)), (t0, (x, 0, .38)), (t0 + .5, (x, (k % 3 - 1) * .04, .12)), (t0 + .51, (x, 0, .38)), (D, (x, 0, .38))])
        st.location = (x, 0, .38)
    rest(1.3)

# ------------------------------------------------------------ robot vacuum: roams a figure-eight, side brushes spin, bumper LED
def robot_vacuum(rt):
    rv = node('vacuum', rt)
    lathe('rv_body', [(0, .012), (.17, .012), (.175, .03), (.17, .085), (0, .09)], (0, 0, 0), M_plastic(0x2a2a30), rv, 48)
    cyl('rv_top', .14, .004, (0, 0, .09), mat('RVTop', 0x1a1a1e, .3, .1, coat=1), rv, 48)
    cyl('lidar', .04, .025, (0, .04, .094), M_plastic(0xe8eaee), rv, 24)
    lr = node('led_ring', rv, (0, -.06, .095))
    torus('led_ring_body', .025, .004, (0, 0, 0), M_glow('RVLed', TEAL, 6), lr, 24, 4)
    clip(lr, 'clean', 'scale', cyck(1.5, [(1, 1, 1), (1.2, 1.2, 1)]))
    for s in (-1, 1):
        br = node(f'side_brush{s}', rv, (s * .12, -.12, .006))
        for k in range(3):
            a = k * 2 * math.pi / 3
            stick(f'bristle{s}{k}', (0, 0, 0), (math.cos(a) * .07, math.sin(a) * .07, -.003), .003, mat('Bristle', 0x3a3a3a, 0, .7), br, 4)
        spin(br, 'clean', .4, 2, 1, s)
        cyl(f'wheel{s}', .03, .02, (s * .15 - (.01 if s > 0 else -.01), 0, .03), mat('Tyre', 0x111111, 0, .8), rv, 16, rot=(0, math.pi / 2, 0))
    D = 8.0; N = 32
    pts = [(math.sin(2 * math.pi * j / N) * .45, math.sin(4 * math.pi * j / N) * .25, 0) for j in range(N + 1)]
    clip(rv, 'clean', 'location', [(D * j / N, pts[j]) for j in range(N + 1)], linear=True)
    rots = []
    for j in range(N + 1):
        a, b = pts[j % N], pts[(j + 1) % N]
        rots.append(math.atan2(b[1] - a[1], b[0] - a[0]) - math.pi / 2)
    for j in range(1, len(rots)):
        while rots[j] - rots[j - 1] > math.pi: rots[j] -= 2 * math.pi
        while rots[j] - rots[j - 1] < -math.pi: rots[j] += 2 * math.pi
    clip(rv, 'clean', 'rotation_euler', [(D * j / N, (0, 0, rots[j])) for j in range(N + 1)], linear=True)
    box('rug', (1.3, .8, .005), (0, 0, .0025), mat('RugGrey', 0x8a8e96, 0, .95), rt)
    random.seed(4)
    for k in range(12): sphere(f'crumb{k}', .006, (random.uniform(-.6, .6), random.uniform(-.35, .35), .007), mat('Crumb', 0xc8a060, 0, .8), rt, 6, 4)
    rest(0)
robot_vacuum.keep_origin = True

# ------------------------------------------------------------ retro CRT TV: rabbit ears, static flickers, then a KURO test card ('channel')
def retro_tv(rt):
    wd = mat('TVWood', 0x6a3a1e, 0, .4, coat=.5)
    box('tv_cabinet', (.6, .45, .48), (0, 0, .34), wd, rt, bev=.03)
    for s in (-1, 1): stick(f'tv_leg{s}', (s * .22, 0, .1), (s * .26, -.05, 0), .015, wd, rt, 8)
    for s in (-1, 1): stick(f'tv_leg_back{s}', (s * .22, .1, .1), (s * .26, .15, 0), .015, wd, rt, 8)
    box('screen_bezel', (.42, .02, .34), (-.05, -.225, .35), mat('Bezel', 0x2a2a2a, 0, .5), rt, bev=.04)
    box('screen_glass', (.36, .01, .28), (-.05, -.236, .35), mat('CRTGlass', 0x101418, 0, .05, coat=1), rt, bev=.04)
    st = node('static', rt, (-.05, -.242, .35))
    random.seed(77)
    for k in range(40):
        box(f'noise{k}', (.04, .002, .02), (random.uniform(-.16, .16), 0, random.uniform(-.12, .12)), M_glow(f'Noise{k % 3}', [0xffffff, 0xaaaaaa, 0x666666][k % 3], 3), st)
    clip(st, 'channel', 'location', [(j * .06, (-.05 + ((j * 7) % 5 - 2) * .004, -.242, .35 + ((j * 3) % 5 - 2) * .006)) for j in range(25)] + [(1.5, (-.05, -.242, .35)), (3, (-.05, -.242, .35))])
    clip(st, 'channel', 'scale', [(0, (1, 1, 1)), (1.45, (1, 1, 1)), (1.5, (.001,) * 3), (3, (.001,) * 3)])
    pic = node('picture', rt, (-.05, -.242, .35))
    bars = [0xffffff, 0xffff00, 0x00ffff, 0x00ff00, 0xff00ff, 0xff0000, 0x0000ff]
    for k, c in enumerate(bars): box(f'bar{k}', (.05, .002, .18), (-.15 + k * .05, 0, .04), M_glow(f'Bar{k}', c, 2), pic)
    text('kuro_card', 'KURO', .05, (0, -.003, -.09), M_glow('CardText', 0xffffff, 4), pic, .002)
    clip(pic, 'channel', 'scale', [(0, (.001,) * 3), (1.5, (.001,) * 3), (1.6, (1, .001 + 1, .05)), (1.7, (1, 1, 1)), (3, (1, 1, 1))])
    pic.scale = (.001,) * 3
    for k in range(2):
        kn = node(f'knob{k}', rt, (.2, -.226, .42 - k * .12))
        cyl(f'knob_body{k}', .03, .025, (0, 0, 0), mat('KnobCream', 0xe8d8b8, 0, .4), kn, 16, rot=(math.pi / 2, 0, 0))
        box(f'knob_mark{k}', (.005, .028, .02), (0, -.001, .012), M_dark(), kn)
    clip(bpy.data.objects['knob0'], 'channel', 'rotation_euler', [(0, (0, 0, 0)), (1.3, (0, 0, 0)), (1.5, (0, -1.2, 0)), (3, (0, -1.2, 0))])
    for s in (-1, 1):
        a = node(f'antenna{s}', rt, (0, .05, .58))
        stick(f'antenna_rod{s}', (0, 0, 0), (s * .2, 0, .35), .004, mat('Chrome', 0xdfe4ea, 1, .12), a, 6)
        clip(a, 'channel', 'rotation_euler', cyck(3, [(0, 0, 0), (0, s * .1, 0)]))
    sphere('antenna_base', .03, (0, .05, .58), M_dark(), rt, 12, 8, (1.4, 1, .6))
    rest(2)

# ------------------------------------------------------------ walkie-talkie: PTT pressed, LED goes red, sound waves pulse ('talk')
def walkie_talkie(rt):
    w = node('walkie', rt, (0, 0, 0))
    box('wt_body', (.065, .035, .16), (0, 0, .08), M_plastic(0xf0a020), w, bev=.012)
    box('wt_grille', (.05, .003, .05), (0, -.018, .11), M_dark(), w)
    for k in range(5): box(f'grille_slot{k}', (.045, .004, .003), (0, -.019, .09 + k * .01), mat('Slot', 0x050505, 0, 1), w)
    box('wt_screen', (.04, .003, .02), (0, -.018, .055), M_glow('WTLCD', 0x9aff6a, 2), w)
    stick('antenna', (.018, 0, .16), (.018, 0, .26), .006, M_dark(), w, 8)
    cyl('channel_knob', .009, .015, (-.015, 0, .16), M_dark(), w, 12)
    ptt = node('ptt', w, (-.034, 0, .1))
    box('ptt_button', (.008, .022, .04), (0, 0, 0), M_dark(), ptt, bev=.003)
    led = node('led', w, (.005, -.012, .165))
    sphere('led_body', .004, (0, 0, 0), M_glow('TxRed', 0xff2a2a, 8), led, 6, 4)
    D = 3.0
    clip(ptt, 'talk', 'location', [(0, (-.034, 0, .1)), (.3, (-.034, 0, .1)), (.35, (-.03, 0, .1)), (2.4, (-.03, 0, .1)), (2.45, (-.034, 0, .1)), (D, (-.034, 0, .1))])
    clip(led, 'talk', 'scale', [(0, (.001,) * 3), (.35, (.001,) * 3), (.36, (1, 1, 1)), (2.4, (1, 1, 1)), (2.41, (.001,) * 3), (D, (.001,) * 3)])
    led.scale = (.001,) * 3
    for k in range(3):
        wv = node(f'wave{k}', rt, (0, -.04, .12))
        torus(f'wave_arc{k}', .05, .003, (0, 0, 0), M_glow('Wave', TEAL, 4), wv, 24, 4, rot=(math.pi / 2, 0, 0), arc=math.pi / 2, a0=-math.pi / 4)
        ks = [(0, (.001,) * 3), (.4 + k * .2, (.001,) * 3)]
        for j in range(4):
            t = .4 + k * .2 + j * .5
            ks += [(t, (.3, .3, .3)), (t + .45, (2, 2, 2)), (t + .46, (.001,) * 3)]
        ks.append((D, (.001,) * 3)); ks = [kv for kv in ks if kv[0] <= D]; ks.sort(key=lambda kv: kv[0])
        clip(wv, 'talk', 'scale', ks); wv.scale = (.001,) * 3
        wv.rotation_euler = (0, math.pi / 2, 0)
    rest(.9)

# ------------------------------------------------------------ arcade cabinet: joystick waggles, buttons, screen sprite moves ('play')
def arcade_cabinet(rt):
    cab = M_plastic(0x2a1a4a, 'Cab')
    box('cab_lower', (.66, .6, .9), (0, 0, .45), cab, rt, bev=.01)
    box('cab_upper', (.66, .45, .9), (0, .07, 1.35), cab, rt, bev=.01)
    for s in (-1, 1): box(f'side_art{s}', (.005, .55, 1.5), (s * .333, .03, .95), M_glow('SideStripe', MAG if s > 0 else TEAL, 1.5), rt)
    box('control_deck', (.66, .3, .06), (0, -.32, .95), M_dark(), rt).rotation_euler = (.25, 0, 0)
    box('marquee', (.62, .1, .16), (0, -.12, 1.75), M_glow('Marquee', 0xffd23f, 3), rt)
    text('marquee_text', 'KURO', .08, (0, -.172, 1.72), mat('MarqueeInk', 0x2a1a4a, 0, .5), rt, .003)
    box('screen', (.5, .01, .4), (0, -.155, 1.35), mat('ScreenBlack', 0x05080a, 0, .2), rt).rotation_euler = (-.15, 0, 0)
    sc = node('screen_fx', rt, (0, -.165, 1.35), (-.15, 0, 0))
    sp = node('sprite', sc, (0, 0, -.1))
    for i, row in enumerate(['0110', '1111', '1011', '1111', '1001']):
        for j, c in enumerate(row):
            if c == '1': box(f'px{i}{j}', (.018, .003, .018), (-.027 + j * .018, 0, .036 - i * .018), M_glow('Sprite', 0x3aff6a, 4), sp)
    clip(sp, 'play', 'location', cyck(2, [(-.15, 0, -.1), (.0, 0, .0), (.15, 0, -.1), (0, 0, -.12)]))
    for k in range(6):
        stars = box(f'pellet{k}', (.01, .003, .01), (-.2 + k * .08, 0, -.1), M_glow('Pellet', 0xffd23f, 4), sc)
    js = node('joystick', rt, (-.15, -.32, .99))
    stick('js_shaft', (0, 0, 0), (0, 0, .08), .006, M_dark(), js, 8)
    sphere('js_ball', .02, (0, 0, .09), mat('BallRed', 0xd8283a, 0, .3, coat=1), js, 16, 10)
    clip(js, 'play', 'rotation_euler', cyck(1, [(0, .35, 0), (.3, 0, 0), (0, -.35, 0), (-.3, 0, 0)]))
    for k in range(4):
        b = node(f'button{k}', rt, (.03 + k * .07, -.32 + (k % 2) * .02, .985))
        cyl(f'button_body{k}', .02, .02, (0, 0, 0), M_glow(f'Btn{k}', [0xff3a3a, 0x3a8aff, 0xffd23f, 0x3aff6a][k], 1.5), b, 16)
        clip(b, 'play', 'location', cyck(.5 + k * .1, [(.03 + k * .07, -.32 + (k % 2) * .02, .985), (.03 + k * .07, -.32 + (k % 2) * .02, .975)]))
    box('coin_door', (.2, .01, .2), (0, -.305, .55), mat('CoinDoor', 0x888888, .8, .4), rt)
    for k in range(2): box(f'coin_slot{k}', (.02, .012, .05), (-.05 + k * .1, -.31, .58), M_glow('CoinSlot', 0xff6a1a, 3), rt)
    rest(.4)

# ------------------------------------------------------------ drawing tablet + stylus: pen draws a wave, stroke grows ('draw')
def drawing_tablet(rt):
    box('tablet', (.4, .28, .012), (0, 0, .006), M_dark(), rt, bev=.008)
    box('tablet_screen', (.36, .24, .002), (0, 0, .0125), mat('TabletScreen', 0xf6f6f8, 0, .2, emit=0xffffff, emit_s=.6), rt)
    N = 30
    pts = [(-.15 + .3 * i / N, .05 * math.sin(i / N * 4 * math.pi) - .02 * (i / N), .0145) for i in range(N + 1)]
    D = 3.0
    for i in range(N):
        seg = node(f'stroke{i}', rt, pts[i])
        stick(f'stroke_seg{i}', (0, 0, 0), tuple(Vector(pts[i + 1]) - Vector(pts[i])), .0025, mat('InkMag', MAG, 0, .5, emit=MAG, emit_s=.5), seg, 6)
        t = .3 + 2.2 * i / N
        clip(seg, 'draw', 'scale', [(0, (.001,) * 3), (t, (.001,) * 3), (t + .02, (1, 1, 1)), (D, (1, 1, 1))])
        seg.scale = (.001,) * 3
    pen = node('stylus', rt, pts[0])
    stick('pen_body', (0, 0, 0), (.04, .06, .14), .006, M_dark(), pen, 10)
    cyl('pen_tip', .002, .006, (0, 0, 0), mat('Tip', 0x888888, 0, .4), pen, 6)
    box('pen_button', (.006, .003, .02), (.012, .015, .045), mat('PenBtn', 0x3a3a3a, 0, .4), pen).rotation_euler = (-.4, .3, 0)
    keys = [(0, (pts[0][0], pts[0][1], .03)), (.3, pts[0])] + [(.3 + 2.2 * i / N, pts[i]) for i in range(1, N + 1)] + [(2.7, (pts[-1][0], pts[-1][1], .03)), (D, (pts[0][0], pts[0][1], .03))]
    clip(pen, 'draw', 'location', keys)
    for k in range(4): box(f'express_key{k}', (.03, .015, .004), (-.17, .09 - k * .04, .014), mat('ExKey', 0x3a3a3a, 0, .4), rt) if False else None
    rest(1.8)

# ------------------------------------------------------------ gaming PC: glass case, 3 front fans spin, RGB cycles teal/magenta ('rgb')
def gaming_pc(rt):
    for nm, sz, lc in (('case_top', (.22, .45, .015), (0, 0, .4725)), ('case_bottom', (.22, .45, .03), (0, 0, .015)), ('case_back', (.22, .015, .48), (0, .2175, .24)), ('case_right', (.015, .45, .48), (.1025, 0, .24))):
        box(nm, sz, lc, M_dark(), rt, bev=.004)
    for sz, lc in (((.015, .45, .48), (-.1025, 0, .24)), ):
        for k, (dz, h) in enumerate(((.0, .015), (.465, .015))): pass
    for nm, sz, lc in (('front_post_l', (.02, .015, .48), (-.1, -.2175, .24)), ('front_post_r', (.02, .015, .48), (.1, -.2175, .24))):
        box(nm, sz, lc, M_dark(), rt)
    box('glass_side', (.005, .43, .46), (-.108, 0, .24), mat('TemperedGlass', 0x88aacc, .1, .02, transm=1, alpha=.18, coat=1), rt)
    box('motherboard', (.005, .32, .34), (.09, .02, .28), mat('PCB', 0x1a2a1a, .2, .4), rt)
    box('gpu', (.14, .3, .05), (.01, -.02, .2), mat('GPUBlack', 0x1a1a1e, .5, .3), rt, bev=.008)
    gl = node('gpu_strip', rt, (-.06, -.02, .2))
    box('gpu_led', (.004, .28, .008), (0, 0, .02), M_glow('RGBMag', MAG, 6), gl)
    box('cpu_cooler', (.08, .1, .1), (.04, .08, .36), mat('CoolerFins', 0xb8bec4, 1, .3), rt)
    for k in range(4): box(f'ram{k}', (.06, .007, .12), (.05, -.05 + k * .015, .36), M_glow('RAMLED', TEAL, 3), rt)
    for k in range(3):
        f = node(f'fan{k}', rt, (0, -.215, .1 + k * .14))
        torus(f'fan_ring{k}', .055, .007, (0, 0, 0), M_glow(f'FanRing{k % 2}', TEAL if k % 2 else MAG, 5), f, 32, 6, rot=(math.pi / 2, 0, 0))
        for j in range(7):
            b = box(f'fan_blade{k}{j}', (.045, .002, .02), (0, 0, 0), mat('FanBlade', 0x2a2a30, 0, .5, alpha=.85), f)
            b.rotation_euler = (0, j * 2 * math.pi / 7, .35)
        cyl(f'fan_hub{k}', .015, .006, (0, -.003, 0), M_dark(), f, 16, rot=(math.pi / 2, 0, 0))
        spin(f, 'rgb', .3, 1, 1, 1)
    clip(gl, 'rgb', 'scale', cyck(2, [(1, 1, 1), (1, 1, 2.5), (1, 1, 1)]))
    box('monitor_hint', (.0, .0, .0), (0, 0, 0), M_dark(), rt) if False else None
    rest(0)

# ------------------------------------------------------------ claw machine: claw drops, closes on a plush, lifts and carries ('grab')
def claw_machine(rt):
    fr = M_plastic(0xd8283a, 'ClawRed')
    box('cm_base', (.8, .8, .8), (0, 0, .4), fr, rt, bev=.02)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'pillar{sx}{sy}', (.05, .05, .85), (sx * .375, sy * .375, 1.225), fr, rt)
    box('cm_top', (.8, .8, .15), (0, 0, 1.72), fr, rt, bev=.02)
    box('cm_sign', (.6, .02, .1), (0, -.405, 1.72), M_glow('ClawSign', 0xffd23f, 3), rt)
    for s in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if s[0]: box(f'glass{s}', (.005, .7, .8), (s[0] * .37, 0, 1.22), mat('CMGlass', 0xe8f4ff, 0, .02, transm=1, alpha=.15), rt)
        else: box(f'glass{s}', (.7, .005, .8), (0, s[1] * .37, 1.22), mat('CMGlass', 0xe8f4ff, 0, .02, transm=1, alpha=.15), rt)
    box('prize_chute', (.2, .2, .02), (.25, -.25, .82), mat('Chute', 0x111111, 0, .6), rt)
    random.seed(70); cols = [0xf2c81a, 0x3a8ad8, 0xe26aa0, 0x6ac85a, 0xffffff]
    for k in range(14):
        x, y = random.uniform(-.3, .15), random.uniform(-.3, .3)
        if x > .1 and y < -.1: continue
        sphere(f'plush{k}', .07, (x, y, .87), mat(f'Plush{k % 5}', cols[k % 5], 0, .9), rt, 14, 10, (1, 1, .9))
    D = 6.0
    gx = node('gantry', rt, (0, 0, 1.6))
    box('carriage', (.1, .1, .05), (0, 0, 0), M_dark(), gx)
    cl = node('claw', gx, (0, 0, -.05))
    stick('cable', (0, 0, 0), (0, 0, .05), .003, M_dark(), cl, 4)
    cyl('claw_hub', .03, .04, (0, 0, -.04), mat('ClawChrome', 0xdfe4ea, 1, .15), cl, 16)
    fingers = []
    for k in range(3):
        a = k * 2 * math.pi / 3
        f = node(f'finger{k}', cl, (math.cos(a) * .03, math.sin(a) * .03, -.04), (0, 0, a))
        tube(f'finger_wire{k}', [(0, 0, 0), (.05, 0, -.05), (.03, 0, -.12)], .005, mat('ClawChrome', 0xdfe4ea, 1, .15), f, 6)
        fingers.append(f)
    target = (-.1, .05)
    prize = node('prize', rt, (target[0], target[1], .89))
    sphere('prize_bear', .07, (0, 0, 0), mat('PrizeBrown', 0xb87a3a, 0, .9), prize, 14, 10)
    for s in (-1, 1): sphere(f'prize_ear{s}', .025, (s * .05, 0, .06), mat('PrizeBrown', 0xb87a3a, 0, .9), prize, 8, 6)
    clip(gx, 'grab', 'location', [(0, (.25, -.25, 1.6)), (1.0, (target[0], target[1], 1.6)), (3.6, (target[0], target[1], 1.6)), (5.0, (.25, -.25, 1.6)), (D, (.25, -.25, 1.6))])
    clip(cl, 'grab', 'location', [(0, (0, 0, -.05)), (1.2, (0, 0, -.05)), (2.2, (0, 0, -.55)), (2.7, (0, 0, -.55)), (3.6, (0, 0, -.05)), (D, (0, 0, -.05))])
    for k, f in enumerate(fingers):
        a = k * 2 * math.pi / 3
        clip(f, 'grab', 'rotation_euler', [(0, (0, -.2, a)), (2.2, (0, -.2, a)), (2.6, (0, .45, a)), (5.0, (0, .45, a)), (5.3, (0, -.2, a)), (D, (0, -.2, a))])
    clip(prize, 'grab', 'location', [(0, (target[0], target[1], .89)), (2.6, (target[0], target[1], .89)), (3.6, (target[0], target[1], 1.39)), (5.0, (.25, -.25, 1.39)), (5.5, (.25, -.25, .75)), (5.51, (target[0], target[1], .89)), (D, (target[0], target[1], .89))])
    gx.location = (.25, -.25, 1.6)
    box('joy_panel', (.4, .15, .05), (0, -.45, .82), M_dark(), rt).rotation_euler = (.3, 0, 0)
    sphere('cm_joy', .025, (-.08, -.46, .88), mat('BallRed', 0xd8283a, 0, .3, coat=1), rt, 12, 8)
    cyl('cm_button', .025, .02, (.08, -.46, .84), M_glow('Btn0', 0xff3a3a, 1.5), rt, 16)
    rest(4.2)
claw_machine.keep_origin = True

for _f in (vr_headset, printer_3d, office_printer, shredder, retro_tv, walkie_talkie, arcade_cabinet, drawing_tablet, gaming_pc): _f.keep_origin = True

ASSETS = {'ka_drone': drone, 'ka_vr_headset': vr_headset, 'ka_printer_3d': printer_3d, 'ka_office_printer': office_printer,
          'ka_shredder': shredder, 'ka_robot_vacuum': robot_vacuum, 'ka_retro_tv': retro_tv, 'ka_walkie_talkie': walkie_talkie,
          'ka_arcade_cabinet': arcade_cabinet, 'ka_drawing_tablet': drawing_tablet, 'ka_gaming_pc': gaming_pc, 'ka_claw_machine': claw_machine}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
