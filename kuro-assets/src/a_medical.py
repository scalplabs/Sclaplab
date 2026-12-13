"""Batch 53: medical / hospital props. Hospital bed (raise), IV drip stand (drip), patient monitor (beep: ECG trace scrolls, flatline clip),
wheelchair (roll), gurney (roll), defibrillator (charge: paddles lift, shock flash), stethoscope (swing), syringe (inject),
pill bottle (spill), x-ray lightbox (flicker on), surgical lamp (swivel), medicine cabinet (open).  run: python3 a_medical.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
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
def M_steel(): return mat('MedSteel', 0xd0d5da, 1, .25)
def M_white(): return mat('MedWhite', 0xf4f6f8, 0, .35, coat=.5)
def M_blue(): return mat('MedBlue', 0x4a90c8, 0, .5)
def caster(name, loc, parent, r=.04):
    c = node(name, parent, loc)
    stick(f'{name}_fork', (0, 0, r * 2.2), (0, 0, r), .008, M_steel(), c, 6)
    cyl(f'{name}_wheel', r, .025, (-.0125, 0, r), mat('CasterGrey', 0x333338, 0, .6), c, 14, rot=(0, math.pi / 2, 0))
    return c

# ------------------------------------------------------------ hospital bed: back section raises, side rails, mattress
def hospital_bed(rt):
    for sx in (-1, 1):
        for sy in (-1, 1): caster(f'caster{sx}{sy}', (sx * .45, sy * .95, 0), rt)
    box('frame', (.95, 2.0, .06), (0, 0, .4), M_steel(), rt)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'leg{sx}{sy}', (sx * .42, sy * .9, .09), (sx * .42, sy * .9, .4), .02, M_steel(), rt, 8)
    box('headboard', (.95, .05, .5), (0, .99, .7), mat('BoardBlue', 0x5a8ab8, 0, .4, coat=.4), rt, bev=.03)
    box('footboard', (.95, .05, .35), (0, -.99, .6), mat('BoardBlue', 0x5a8ab8, 0, .4, coat=.4), rt, bev=.03)
    box('mattress_low', (.88, 1.2, .14), (0, -.38, .5), M_white(), rt, bev=.04)
    bk = node('back_section', rt, (0, .22, .5))
    box('mattress_back', (.88, .74, .14), (0, .37, 0), M_white(), bk, bev=.04)
    box('pillow', (.6, .32, .12), (0, .55, .12), mat('Pillow', 0xfafcff, 0, .7), bk, bev=.05)
    box('blanket', (.92, 1.1, .03), (0, -.42, .585), mat('BlanketBlue', 0x9ac0e0, 0, .9), rt, bev=.012)
    clip(bk, 'raise', 'rotation_euler', [(0, (0, 0, 0)), (2, (.9, 0, 0)), (4, (.9, 0, 0)), (5, (0, 0, 0))])
    for sx in (-1, 1):
        rl = node(f'side_rail{sx}', rt, (sx * .47, .3, .5))
        for k in range(2): stick(f'rail_bar{sx}{k}', (0, -.35, .1 + k * .14), (0, .35, .1 + k * .14), .012, M_steel(), rl, 8)
        for k in range(3): stick(f'rail_post{sx}{k}', (0, -.3 + k * .3, 0), (0, -.3 + k * .3, .24), .01, M_steel(), rl, 6)
    box('chart_clip', (.25, .01, .32), (0, -1.03, .6), mat('Clipboard', 0x8a5a2a, 0, .6), rt)
    box('chart_paper', (.22, .005, .27), (0, -1.037, .58), mat('Paper', 0xfafafa, 0, .8), rt)
    rest(2)

# ------------------------------------------------------------ IV drip stand: bag, drip chamber drops fall, tubing
def iv_drip(rt):
    for k in range(5):
        a = k * 2 * math.pi / 5
        stick(f'base_leg{k}', (0, 0, .08), (math.cos(a) * .3, math.sin(a) * .3, .06), .012, M_steel(), rt, 8)
        caster(f'caster{k}', (math.cos(a) * .3, math.sin(a) * .3, 0), rt, .03)
    stick('pole', (0, 0, .08), (0, 0, 1.9), .012, M_steel(), rt, 10)
    for s in (-1, 1): tube(f'hook{s}', [(0, 0, 1.9), (s * .1, 0, 1.92), (s * .13, 0, 1.88)], .006, M_steel(), rt, 6)
    bag = node('bag', rt, (.13, 0, 1.6))
    bm_pts = [(-.08, 0), (.08, 0), (.09, .22), (0, .26), (-.09, .22)]
    o = extrude_shape('bag_body', [(x, z) for x, z in bm_pts], .04, mat('IVBag', 0xe8f6ff, 0, .1, transm=.8, alpha=.55, coat=1), bag)
    o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, .02, 0)
    box('bag_label', (.1, .003, .07), (0, -.022, .12), mat('Label', 0xffffff, 0, .5), bag)
    lq = node('liquid', bag, (0, 0, .01))
    box('fluid', (.15, .03, .16), (0, 0, .08), mat('Saline', 0xbfe6ff, 0, .05, alpha=.55, transm=.5), lq)
    clip(lq, 'drip', 'scale', [(0, (1, 1, 1)), (8, (1, 1, .6))], linear=True)
    cyl('drip_chamber', .012, .06, (.13, 0, 1.49), mat('ChamberClear', 0xeef8ff, 0, .05, transm=1, alpha=.4), rt, 12)
    dr = node('drop', rt, (.13, 0, 1.54))
    sphere('drop_body', .005, (0, 0, 0), mat('Saline', 0xbfe6ff, 0, .05, alpha=.55, transm=.5), dr, 8, 6, (1, 1, 1.4))
    clip(dr, 'drip', 'location', [(k * .8 + t, (.13, 0, z)) for k in range(10) for (t, z) in ((0, 1.54), (.5, 1.54), (.7, 1.495))] + [(8, (.13, 0, 1.54))])
    tube('iv_line', [(.13, 0, 1.49), (.15, 0, 1.2), (.25, -.1, .9), (.4, -.2, .8), (.55, -.25, .85)], .004, mat('Tubing', 0xf0f6fa, 0, .2, alpha=.7), rt, 6)
    cyl('roller_clamp', .012, .03, (.15, 0, 1.25), mat('ClampBlue', 0x3a7ad8, 0, .4), rt, 8)
    rest(.6)

# ------------------------------------------------------------ patient monitor: ECG trace scrolls, heartbeat blinks ('beep'), 'flatline'
def patient_monitor(rt):
    for k in range(5):
        a = k * 2 * math.pi / 5
        stick(f'base_leg{k}', (0, 0, .08), (math.cos(a) * .28, math.sin(a) * .28, .04), .015, M_steel(), rt, 8)
        caster(f'caster{k}', (math.cos(a) * .28, math.sin(a) * .28, 0), rt, .03)
    stick('stand', (0, 0, .08), (0, 0, 1.1), .02, M_steel(), rt, 10)
    mon = node('monitor', rt, (0, 0, 1.3))
    box('mon_body', (.5, .12, .38), (0, 0, 0), mat('MonGrey', 0xd8dce2, 0, .4), mon, bev=.03)
    box('screen', (.42, .01, .28), (0, -.061, .02), mat('ScreenBlack', 0x05080a, 0, .2), mon)
    box('handle', (.3, .04, .03), (0, 0, .21), mat('MonGrey', 0xd8dce2, 0, .4), mon, bev=.01)
    # ECG trace: a long polyline that scrolls left inside a clip window (we scale-hide edges by short length)
    tr = node('trace', mon, (0, -.067, .07))
    def ecg(x):
        p = (x % .14) / .14
        if .4 < p < .45: return .07
        if .45 <= p < .5: return -.04
        if .5 <= p < .55: return 0.0
        if .62 < p < .72: return .02 * math.sin((p - .62) / .1 * math.pi)
        return 0
    pts = [(-.19 + i * .004, 0, ecg(i * .004)) for i in range(96)]
    tube('ecg_line', pts, .0025, M_glow('ECGGreen', 0x3aff6a, 6), tr, 4)
    clip(tr, 'beep', 'location', [(0, (0, -.067, .07)), (.84, (-.14, -.067, .07))], linear=True)
    flat = node('flat_trace', mon, (0, -.067, .07))
    stick('flat_line', (-.19, 0, 0), (.19, 0, 0), .0025, M_glow('ECGGreen', 0x3aff6a, 6), flat, 4)
    flat.scale = (.001, .001, .001)
    clip(flat, 'flatline', 'scale', [(0, (1, 1, 1)), (3, (1, 1, 1))])
    clip(tr, 'flatline', 'scale', [(0, (.001, .001, .001)), (3, (.001, .001, .001))])
    text('hr_value', '72', .06, (.13, -.067, -.07), M_glow('HRGreen', 0x3aff6a, 5), mon, .002)
    text('spo2_value', '98', .05, (-.13, -.067, -.07), M_glow('SpO2Cyan', 0x3ad8ff, 5), mon, .002)
    hb = node('heart_led', mon, (.2, -.067, .12))
    sphere('heart_dot', .012, (0, 0, 0), M_glow('BeatRed', 0xff3a3a, 8), hb, 8, 6)
    clip(hb, 'beep', 'scale', cyck(.84, [(1, 1, 1), (1.8, 1.8, 1.8), (1, 1, 1), (1, 1, 1)]))
    rest(.3)

# ------------------------------------------------------------ wheelchair: wheels turn as it rolls forward ('roll')
def wheelchair(rt):
    wc = node('chair', rt)
    for s in (-1, 1):
        w = node(f'big_wheel{s}', wc, (s * .3, 0, .3))
        torus(f'tyre{s}', .29, .018, (0, 0, 0), mat('Tyre', 0x1a1a1a, 0, .8), w, 40, 8, rot=(0, math.pi / 2, 0))
        torus(f'push_rim{s}', .26, .008, (s * .03, 0, 0), M_steel(), w, 40, 6, rot=(0, math.pi / 2, 0))
        for k in range(12):
            a = k * math.pi / 6
            stick(f'spoke{s}{k}', (0, 0, 0), (0, math.cos(a) * .28, math.sin(a) * .28), .002, M_steel(), w, 4)
        cyl(f'hub{s}', .03, .05, (-.025, 0, 0), M_steel(), w, 12, rot=(0, math.pi / 2, 0))
        clip(w, 'roll', 'rotation_euler', [(0, (0, 0, 0)), (3, (-2 * math.pi * 1.6 / (2 * math.pi * .3) * 2 * math.pi / (2 * math.pi), 0, 0))], linear=True)
        fc = caster(f'front_caster{s}', (s * .22, -.38, 0), wc, .06)
        for z in (.3, .55): stick(f'side_frame{s}{z}', (s * .25, -.35, z), (s * .25, .1, z), .012, M_steel(), wc, 8)
        stick(f'back_post{s}', (s * .25, .1, .3), (s * .25, .15, .95), .012, M_steel(), wc, 8)
        tube(f'push_handle{s}', [(s * .25, .15, .95), (s * .25, .22, .97)], .015, mat('Grip', 0x1a1a1a, 0, .6), wc, 8)
        stick(f'front_post{s}', (s * .25, -.35, .55), (s * .2, -.42, .15), .012, M_steel(), wc, 8)
        box(f'footrest{s}', (.14, .1, .012), (s * .13, -.48, .12), mat('FootPlate', 0x2a2a2a, .5, .5), wc)
        box(f'armrest{s}', (.06, .3, .04), (s * .25, -.1, .72), mat('Grip', 0x1a1a1a, 0, .6), wc, bev=.015)
        stick(f'arm_post{s}', (s * .25, -.2, .55), (s * .25, -.2, .7), .01, M_steel(), wc, 6)
    box('seat', (.48, .44, .03), (0, -.12, .55), mat('SeatBlue', 0x2a4a7a, 0, .8), wc, bev=.01)
    box('backrest', (.48, .03, .4), (0, .13, .78), mat('SeatBlue', 0x2a4a7a, 0, .8), wc, bev=.01).rotation_euler = (-.1, 0, 0)
    D = 3.0; dist = 1.6; ang = dist / .3
    for s in (-1, 1):
        w = bpy.data.objects[f'big_wheel{s}'] if f'big_wheel{s}' in bpy.data.objects else None
    for o in wc.children:
        if o.name.startswith('big_wheel'):
            clip(o, 'roll', 'rotation_euler', [(0, (0, 0, 0)), (D, (-ang, 0, 0))], linear=True)
    clip(wc, 'roll', 'location', [(0, (0, .8, 0)), (D, (0, .8 - dist, 0))], linear=True)
    wc.location = (0, .8, 0)
    rest(0)

# ------------------------------------------------------------ gurney / stretcher: rolls in with a slight sway ('roll')
def gurney(rt):
    g = node('gurney', rt)
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = caster(f'caster{sx}{sy}', (sx * .25, sy * .8, 0), g, .05)
            clip(c, 'roll', 'rotation_euler', cyck(1, [(0, 0, 0), (0, 0, .1)]))
    box('base_frame', (.55, 1.7, .04), (0, 0, .14), M_steel(), g)
    for s in (-1, 1):
        stick(f'scissor_a{s}', (s * .25, -.6, .14), (s * .25, .6, .72), .015, M_steel(), g, 8)
        stick(f'scissor_b{s}', (s * .25, .6, .14), (s * .25, -.6, .72), .015, M_steel(), g, 8)
    box('top_frame', (.6, 1.9, .04), (0, 0, .74), M_steel(), g)
    box('pad', (.56, 1.86, .07), (0, 0, .795), mat('PadNavy', 0x1e2a44, 0, .7), g, bev=.025)
    box('sheet', (.58, 1.4, .01), (0, -.2, .835), mat('SheetWhite', 0xfafafa, 0, .8), g, bev=.004)
    box('pillow', (.4, .28, .08), (0, .7, .87), mat('Pillow', 0xfafcff, 0, .7), g, bev=.035)
    for s in (-1, 1): stick(f'strap{s}', (-.3, s * .3, .84), (.3, s * .3, .84), .015, mat('StrapOrange', 0xf07a1a, 0, .6), g, 6)
    for s in (-1, 1): tube(f'push_bar{s}', [(-.28, s * .95, .74), (-.28, s * 1.02, .95), (.28, s * 1.02, .95), (.28, s * .95, .74)], .014, M_steel(), g, 8)
    D = 3.0
    clip(g, 'roll', 'location', [(0, (0, 1.5, 0)), (D, (0, -1.5, 0))], linear=True)
    clip(g, 'roll', 'rotation_euler', cyck(1.5, [(0, 0, .02), (0, 0, -.02)]))
    g.location = (0, 0, 0)
    rest(1.5)

# ------------------------------------------------------------ defibrillator cart: paddles lift, charge ring, shock flash ('charge')
def defibrillator(rt):
    box('cart', (.55, .45, .8), (0, 0, .45), mat('CartRed', 0xc82a2a, 0, .4, coat=.6), rt, bev=.02)
    for sx in (-1, 1):
        for sy in (-1, 1): caster(f'caster{sx}{sy}', (sx * .22, sy * .18, 0), rt, .04)
    for k in range(3): box(f'drawer{k}', (.5, .01, .2), (0, -.226, .25 + k * .22), mat('DrawerRed', 0xa82020, 0, .4), rt, bev=.01)
    for k in range(3): box(f'drawer_handle{k}', (.2, .02, .02), (0, -.24, .3 + k * .22), M_steel(), rt)
    df = node('defib', rt, (0, 0, .85))
    box('defib_body', (.42, .32, .18), (0, 0, .09), mat('DefibYellow', 0xf2c81a, 0, .4, coat=.4), df, bev=.03)
    box('defib_screen', (.16, .01, .1), (-.08, -.161, .1), mat('ScreenBlack', 0x05080a, 0, .2), df)
    text('joules', '200J', .03, (-.08, -.168, .085), M_glow('JGreen', 0x3aff6a, 5), df, .002)
    btn = node('shock_btn', df, (.12, -.16, .1))
    cyl('shock_button', .025, .015, (0, 0, 0), M_glow('ShockRed', 0xff2a2a, 3), btn, 16, rot=(math.pi / 2, 0, 0))
    D = 4.0
    clip(btn, 'charge', 'scale', [(0, (1, 1, 1)), (1.0, (1, 1, 1))] + [(1.0 + j * .15, (1.3, 1.3, 1.3) if j % 2 else (1, 1, 1)) for j in range(12)] + [(D, (1, 1, 1))])
    for s in (-1, 1):
        p = node(f'paddle{s}', df, (s * .13, .05, .2))
        cyl(f'paddle_plate{s}', .05, .02, (0, 0, 0), M_steel(), p, 20)
        cyl(f'paddle_grip{s}', .025, .1, (0, 0, .02), mat('PaddleGrey', 0x333336, 0, .5), p, 12)
        clip(p, 'charge', 'location', [(0, (s * .13, .05, .2)), (.6, (s * .13, .05, .2)), (1.0, (s * .3, -.35, .45)), (2.9, (s * .3, -.35, .45)), (3.0, (s * .25, -.4, .3)), (3.6, (s * .13, .05, .2)), (D, (s * .13, .05, .2))])
        tube(f'paddle_cable{s}', [(s * .13, .05, .9), (s * .2, -.15, .8), (s * .25, -.25, .95)], .006, mat('Cable', 0x111111, 0, .5), rt, 6)
    zap = node('zap', rt, (0, -.4, 1.2))
    for k in range(6):
        a = k * math.pi / 3
        tube(f'spark{k}', [(0, 0, 0), (math.cos(a) * .08, .02, math.sin(a) * .08), (math.cos(a + .4) * .16, 0, math.sin(a + .4) * .16)], .006, M_glow('Zap', 0xbfe8ff, 20), zap, 4)
    sphere('zap_core', .05, (0, 0, 0), M_glow('Zap', 0xbfe8ff, 20), zap, 12, 8)
    clip(zap, 'charge', 'scale', [(0, (.001,) * 3), (2.95, (.001,) * 3), (3.0, (1.5,) * 3), (3.1, (.4,) * 3), (3.15, (1.2,) * 3), (3.3, (.001,) * 3), (D, (.001,) * 3)])
    zap.scale = (.001,) * 3
    rest(1.5)

# ------------------------------------------------------------ stethoscope: hung on a hook, chest piece swings ('swing')
def stethoscope(rt):
    box('wall_plate', (.25, .02, .3), (0, .05, .9), M_white(), rt, bev=.005)
    stick('hook', (0, .04, 1.0), (0, -.05, 1.02), .008, M_steel(), rt, 6)
    st = node('stetho', rt, (0, -.05, 1.0))
    tube_m = mat('StethTube', 0x1a2a4a, 0, .4, coat=.6)
    for s in (-1, 1):
        stick(f'ear_tube{s}', (s * .02, 0, 0), (s * .07, 0, .1), .005, M_steel(), st, 6)
        sphere(f'ear_tip{s}', .012, (s * .075, 0, .11), mat('EarTip', 0x111111, 0, .5), st, 8, 6)
        tube(f'y_tube{s}', [(s * .02, 0, 0), (s * .04, -.01, -.12), (0, -.015, -.25)], .007, tube_m, st, 8)
    ch = node('chest_piece', st, (0, -.015, -.25))
    tube('main_tube', [(0, 0, 0), (.02, -.01, -.15), (-.01, -.02, -.32), (0, -.02, -.4)], .007, tube_m, ch, 8)
    cyl('diaphragm', .032, .015, (0, -.03, -.41), M_steel(), ch, 24, rot=(math.pi / 2, 0, 0))
    cyl('bell', .02, .012, (0, -.01, -.41), M_steel(), ch, 16, rot=(-math.pi / 2, 0, 0))
    clip(ch, 'swing', 'rotation_euler', cyck(2, [(.25, 0, .1), (-.2, 0, -.1)]))
    clip(st, 'swing', 'rotation_euler', cyck(2, [(0, .05, 0), (0, -.05, 0)]))
    rest(0)

# ------------------------------------------------------------ syringe: plunger pushes, droplet squirts from needle ('inject')
def syringe(rt):
    s = node('syringe', rt, (0, 0, .05), (0, math.pi / 2, 0))
    cyl('barrel', .015, .12, (0, 0, 0), mat('BarrelClear', 0xf0f8ff, 0, .05, transm=1, alpha=.35, coat=1), s, 20)
    for k in range(10): box(f'grad{k}', (.0005, .006, .0015), (.0152, 0, .01 + k * .01), mat('GradInk', 0x1a1a1a, 0, .6), s)
    box('finger_flange', (.06, .015, .004), (0, 0, .12), M_white(), s)
    fl = node('fluid', s, (0, 0, .003))
    cyl('fluid_col', .013, .1, (0, 0, 0), mat('Vaccine', 0x9ad8ff, 0, .05, alpha=.6, transm=.5), fl, 16)
    pl = node('plunger', s, (0, 0, .1))
    cyl('plunger_rod', .005, .1, (0, 0, 0), M_white(), pl, 8)
    cyl('plunger_cap', .02, .005, (0, 0, .1), M_white(), pl, 16)
    cyl('stopper', .0145, .008, (0, 0, -.003), mat('Stopper', 0x1a1a1a, 0, .6), pl, 16)
    D = 2.5
    clip(pl, 'inject', 'location', [(0, (0, 0, .1)), (.4, (0, 0, .1)), (1.8, (0, 0, .01)), (D, (0, 0, .01))])
    clip(fl, 'inject', 'scale', [(0, (1, 1, 1)), (.4, (1, 1, 1)), (1.8, (1, 1, .08)), (D, (1, 1, .08))])
    cyl('hub', .006, .015, (0, 0, -.015), mat('HubGreen', 0x3aa04a, 0, .4), s, 12)
    cyl('needle', .0007, .05, (0, 0, -.065), M_steel(), s, 6)
    dp = node('squirt', s, (0, 0, -.068))
    sphere('squirt_drop', .003, (0, 0, 0), mat('Vaccine', 0x9ad8ff, 0, .05, alpha=.6, transm=.5), dp, 8, 6)
    clip(dp, 'inject', 'location', [(0, (0, 0, -.068)), (.45, (0, 0, -.068)), (.7, (0, .01, -.12)), (.71, (0, 0, -.068)), (D, (0, 0, -.068))])
    sphere('cotton_ball', .02, (.1, .06, .02), mat('Cotton', 0xfafafa, 0, .95), rt, 10, 8, (1, 1, .8))
    box('tray', (.3, .15, .01), (.0, .03, .005), mat('KidneyTray', 0xd8dde2, .8, .3), rt, bev=.004)
    rest(.9)

# ------------------------------------------------------------ pill bottle: tips over, pills spill and roll ('spill')
def pill_bottle(rt):
    b = node('bottle', rt)
    lathe('bottle_body', [(0, 0), (.035, 0), (.036, .1), (.03, .105), (.03, .115), (0, .115)], (0, 0, 0), mat('AmberPlastic', 0xd88a1a, 0, .15, transm=.5, alpha=.8, coat=1), b, 24)
    cyl('rx_label', .0368, .05, (0, 0, .025), mat('RxLabel', 0xfafafa, 0, .6), b, 24)
    cp = node('cap', rt, (0, 0, .115))
    cyl('cap_body', .038, .025, (0, 0, 0), M_white(), cp, 24)
    for k in range(16): box(f'cap_ridge{k}', (.004, .004, .022), (math.cos(k * .39) * .038, math.sin(k * .39) * .038, .012), M_white(), cp)
    D = 3.0
    clip(b, 'spill', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.0, (0, math.pi / 2, 0)), (D, (0, math.pi / 2, 0))])
    clip(b, 'spill', 'location', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.0, (0, 0, .036)), (D, (0, 0, .036))])
    clip(cp, 'spill', 'location', [(0, (0, 0, .115)), (.3, (0, 0, .115)), (.5, (0, 0, .2)), (1.0, (.2, -.05, .02)), (1.4, (.25, -.1, .02)), (D, (.25, -.1, .02))])
    clip(cp, 'spill', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.0, (1.57, 0, 0)), (1.4, (1.57, 0, 2)), (D, (1.57, 0, 2))])
    random.seed(53)
    for k in range(14):
        p = node(f'pill{k}', rt, (0, 0, .03 + k * .005))
        if k % 2:
            cyl(f'pill_a{k}', .006, .012, (0, 0, -.012), mat('CapsuleRed', 0xd83a3a, 0, .2, coat=1), p, 12)
            cyl(f'pill_b{k}', .006, .012, (0, 0, 0), M_white(), p, 12)
            sphere(f'pill_end_a{k}', .006, (0, 0, -.012), mat('CapsuleRed', 0xd83a3a, 0, .2, coat=1), p, 10, 6)
            sphere(f'pill_end_b{k}', .006, (0, 0, .012), M_white(), p, 10, 6)
        else:
            sphere(f'tablet{k}', .01, (0, 0, 0), M_white(), p, 14, 8, (1, 1, .45))
        dx, dy = .1 + random.random() * .25, random.uniform(-.12, .12)
        t0 = 1.0 + random.random() * .4
        clip(p, 'spill', 'location', [(0, (0, 0, .03 + k * .005)), (t0 - .1, (0, 0, .03 + k * .005)), (t0, (.1, 0, .04)), (t0 + .5, (dx, dy, .006)), (D, (dx, dy, .006))])
        clip(p, 'spill', 'rotation_euler', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .5, (1.57 if k % 2 else 0, 0, random.random() * 6)), (D, (1.57 if k % 2 else 0, 0, random.random() * 6))])
        p.scale = (1, 1, 1)
    rest(2)

# ------------------------------------------------------------ x-ray lightbox: panel flickers on, chest x-ray film ('on')
def xray_lightbox(rt):
    box('frame', (.9, .08, .6), (0, 0, 1.3), mat('LBFrame', 0xd0d4d8, .5, .4), rt, bev=.01)
    lp = node('light_panel', rt)
    o = box('panel', (.84, .01, .54), (0, -.041, 1.3), mat('LBPanel', 0xfafcff, 0, .3, emit=0xeef4ff, emit_s=.01), lp)
    glow = node('glow', rt, (0, -.043, 1.3))
    box('panel_glow', (.84, .005, .54), (0, 0, 0), M_glow('LBGlow', 0xeef6ff, 4), glow)
    clip(glow, 'on', 'scale', [(0, (.001,) * 3), (.3, (1, 1, 1)), (.35, (.001,) * 3), (.5, (1, 1, 1)), (.55, (.001,) * 3), (.8, (1, 1, 1)), (3, (1, 1, 1))])
    glow.scale = (1, 1, 1)
    film = node('film', rt, (0, -.05, 1.3))
    box('film_sheet', (.36, .003, .45), (0, 0, 0), mat('FilmDark', 0x1a2028, 0, .3, alpha=.85), film)
    bone = mat('Bone', 0xd8e4ec, 0, .5, emit=0xcfe0ff, emit_s=.6)
    for k in range(6):
        z = .1 - k * .045
        for s in (-1, 1): tube(f'rib{k}{s}', [(0, -.002, z), (s * .09, -.002, z - .01), (s * .14, -.002, z - .05)], .006, bone, film, 4)
    stick('spine', (0, -.002, .17), (0, -.002, -.17), .01, bone, film, 6)
    for s in (-1, 1): tube(f'clavicle{s}', [(0, -.002, .15), (s * .1, -.002, .16), (s * .16, -.002, .14)], .007, bone, film, 4)
    for k in range(2): box(f'clip{k}', (.04, .02, .03), (-.1 + k * .2, -.05, 1.53), M_steel(), rt)
    box('wall_mount', (.1, .05, .1), (0, .05, 1.3), M_steel(), rt)
    rest(1)
xray_lightbox.keep_origin = True

# ------------------------------------------------------------ surgical lamp: twin-head lamp on an arm, swivels and glows ('swivel')
def surgical_lamp(rt):
    cyl('ceiling_mount', .12, .06, (0, 0, 2.6), M_white(), rt, 24)
    stick('drop_tube', (0, 0, 2.6), (0, 0, 2.3), .03, M_white(), rt, 12)
    arm = node('arm', rt, (0, 0, 2.3))
    stick('arm_bar', (0, 0, 0), (.7, 0, -.15), .035, M_white(), arm, 12)
    hd = node('head', arm, (.7, 0, -.2))
    lathe('lamp_dome', [(0, .12), (.15, .11), (.32, .04), (.34, 0), (0, 0)], (0, 0, 0), M_white(), hd, 40)
    torus('lamp_rim', .34, .02, (0, 0, 0), mat('RimGrey', 0xb8bec4, .5, .4), hd, 40, 8)
    for i in range(3):
        for k in range(6 * i if i else 1):
            a = k * 2 * math.pi / max(1, 6 * i)
            cyl(f'led{i}{k}', .035, .005, (math.cos(a) * .1 * i, math.sin(a) * .1 * i, -.004), M_glow('SurgLED', 0xfffcf0, 10), hd, 12)
    cyl('sterile_handle', .025, .1, (0, 0, -.1), mat('HandleBlue', 0x3a8ad8, 0, .4), hd, 12)
    clip(arm, 'swivel', 'rotation_euler', cyck(6, [(0, 0, 0), (0, 0, .8), (0, 0, -.5)]))
    clip(hd, 'swivel', 'rotation_euler', cyck(6, [(0, .2, 0), (.3, -.1, 0), (-.2, .3, 0)]))
    box('or_table', (.6, 1.9, .08), (.6, 0, .9), mat('ORTable', 0x2a3a4a, 0, .5), rt, bev=.02)
    lathe('or_base', [(0, 0), (.3, 0), (.25, .05), (.08, .1), (.08, .86), (0, .86)], (.6, 0, 0), mat('ORBase', 0xd0d4d8, .5, .4), rt, 24)
    box('drape', (.64, 1.2, .015), (.6, -.2, .95), mat('DrapeGreen', 0x3a8a6a, 0, .9), rt, bev=.006)
    rest(0)
surgical_lamp.keep_origin = True

# ------------------------------------------------------------ medicine cabinet: mirror door swings open, shelves of meds ('open')
def medicine_cabinet(rt):
    box('cabinet_back', (.5, .02, .65), (0, .07, 1.4), M_white(), rt)
    for s in (-1, 1): box(f'cab_side{s}', (.02, .14, .65), (s * .24, 0, 1.4), M_white(), rt)
    for z in (1.08, 1.72): box(f'cab_tb{z}', (.5, .14, .02), (0, 0, z), M_white(), rt)
    for k, z in enumerate((1.28, 1.48)): box(f'shelf{k}', (.46, .12, .008), (0, 0, z), mat('ShelfGlass', 0xe8f4ff, 0, .05, transm=1, alpha=.4), rt)
    cols = [0xd83a3a, 0x3a8ad8, 0xf2c81a, 0x3aa04a, 0xfafafa, 0xd88a1a]
    for i, z in enumerate((1.09, 1.284, 1.484)):
        for k in range(5):
            x = -.18 + k * .09
            if (i + k) % 2: lathe(f'med_bottle{i}{k}', [(0, 0), (.025, 0), (.025, .1), (.012, .12), (.012, .14), (0, .14)], (x, 0, z + .01), mat(f'Med{(i + k) % 6}', cols[(i + k) % 6], 0, .3, coat=.5), rt, 16)
            else: box(f'med_box{i}{k}', (.07, .04, .12), (x, 0, z + .07), mat(f'MedBox{(i + k) % 6}', cols[(i + k) % 6], 0, .5), rt, bev=.004)
    dr = node('door', rt, (-.25, -.075, 1.4))
    box('door_frame', (.5, .02, .65), (.25, 0, 0), M_white(), dr, bev=.005)
    box('mirror', (.46, .004, .6), (.25, -.011, 0), mat('Mirror', 0xffffff, 1, .02), dr)
    clip(dr, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.4, (0, 0, -1.9)), (3, (0, 0, -1.9))])
    box('sink_counter', (.8, .5, .05), (0, -.15, .85), mat('Counter', 0xe8e2d8, 0, .3), rt, bev=.01)
    lathe('basin', [(0, 0), (.15, .0), (.2, .1), (.21, .1), (0, .02)], (0, -.15, .75), M_white(), rt, 32, close_top=False)
    tube('faucet', [(0, .05, .875), (0, .05, .97), (0, -.05, .97), (0, -.07, .94)], .012, M_steel(), rt, 10)
    box('vanity', (.78, .48, .8), (0, -.15, .4), mat('Vanity', 0xb8a080, 0, .5), rt, bev=.01)
    rest(2)

ASSETS = {'ka_hospital_bed': hospital_bed, 'ka_iv_drip': iv_drip, 'ka_patient_monitor': patient_monitor, 'ka_wheelchair': wheelchair,
          'ka_gurney': gurney, 'ka_defibrillator': defibrillator, 'ka_stethoscope': stethoscope, 'ka_syringe': syringe,
          'ka_pill_bottle': pill_bottle, 'ka_xray_lightbox': xray_lightbox, 'ka_surgical_lamp': surgical_lamp, 'ka_medicine_cabinet': medicine_cabinet}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
