"""Batch 45: construction & emergency vehicles + work sites. Front faces -Y like a_city2 (right side is -X).
excavator, tower crane, forklift, dump truck, cement mixer, ambulance, police car, fire truck, helicopter, road roller,
garbage truck, construction site kit.  run: python3 a_works.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_city2 import wheel, M_rubber, M_chrome, M_steel, M_dark, M_tint, M_glow
from a_clutter import ktext

TEAL, MAG = 0x15aba4, 0xdb078f
YEL = 0xf4b400
def node(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; o.rotation_euler = rot; return o
def cyck(dur, vals):
    n = len(vals); return [(dur * i / n, vals[i]) for i in range(n)] + [(dur, vals[0])]
def M_yel(): return mat('WorkYellow', YEL, .2, .35, coat=.5)
def stick(name, a, b, r, m, parent, n=12):
    a, b = Vector(a), Vector(b); d = b - a
    o = cyl(name, r, d.length, tuple(a), m, parent, n); o.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler(); return o
def beacon(name, loc, col, parent, phase=0, period=.6, r=.09):
    g = node(name, parent, loc)
    lathe(name + '_dome', [(0, 0), (r, 0), (r, r * .8), (r * .6, r * 1.4), (0, r * 1.5)], (0, 0, 0), M_glow(f'Beacon{col:x}', col, 8), g, 20)
    clip(g, 'lights', 'scale', [(0, (1, 1, 1)), (phase, (1, 1, 1)), (phase + .01, (.4, .4, .4)), (phase + period / 2, (.4, .4, .4)), (phase + period / 2 + .01, (1, 1, 1)), (period * 2, (1, 1, 1))])
    return g
def cab_box(name, W, L, H, loc, m, parent, glass=True):
    box(name, (W, L, H), loc, m, parent, bev=.08, seg=3)
    if glass:
        x, y, z = loc
        box(name + '_windshield', (W - .16, .03, H * .45), (x, y - L / 2 - .005, z + H * .18), M_tint(), parent, bev=.02)
        for s in (-1, 1): box(f'{name}_side{s}', (.02, L * .55, H * .42), (x + s * (W / 2 + .003), y - L * .1, z + H * .18), M_tint(), parent, bev=.02)
def track(name, L, R, W, loc, parent):
    """crawler track: rounded loop (stadium) + rollers + animated tread blocks ('drive')"""
    g = node(name, parent, loc)
    box(name + '_frame', (W * .8, L, R * 1.2), (0, 0, 0), M_dark(), g, bev=.05)
    for y in (-L / 2, L / 2): cyl(f'{name}_sprocket{y}', R, W * .9, (-W * .45, y, 0), M_steel(), g, 20, rot=(0, math.pi / 2, 0))
    treads = node(name + '_treads', g)
    n = 26; per = 2 * L + 2 * math.pi * R
    pts = []
    for i in range(n):
        s = per * i / n
        if s < L: p = (-L / 2 + s, R)
        elif s < L + math.pi * R: a = (s - L) / R; p = (L / 2 + R * math.sin(a), R * math.cos(a))
        elif s < 2 * L + math.pi * R: p = (L / 2 - (s - L - math.pi * R), -R)
        else: a = (s - 2 * L - math.pi * R) / R; p = (-L / 2 - R * math.sin(a), -R * math.cos(a))
        pts.append(p)
    for i, (yy, zz) in enumerate(pts):
        b = box(f'{name}_shoe{i}', (W, .12, .05), (0, yy, zz), mat('TrackShoe', 0x2b2b2b, .5, .6), treads)
        b.rotation_euler = (math.atan2(zz, yy) if abs(yy) > L / 2 - 1e-6 else 0, 0, 0)
    clip(treads, 'drive', 'location', cyck(1.0, [(0, 0, 0), (0, -.02, 0)]))
    return g

# ------------------------------------------------------------ excavator: tracks, slewing cab, boom/stick/bucket dig cycle ('dig', 'drive')
def excavator(rt):
    Y = M_yel(); K = M_dark()
    for s in (-1, 1): track(f'track{s}', 3.0, .38, .55, (s * 1.1, 0, .4), rt)
    box('undercarriage', (1.6, 2.4, .35), (0, 0, .55), K, rt)
    up = node('upper', rt, (0, 0, .8))
    cyl('slew_ring', .9, .12, (0, 0, -.06), K, up, 32)
    box('house', (2.4, 3.0, 1.0), (0, .55, .5), Y, up, bev=.1, seg=3)
    box('counterweight', (2.4, .7, .8), (0, 2.0, .45), mat('WorkGrey', 0x444a52, .3, .4), up, bev=.15, seg=3)
    cab_box('cab', 1.0, 1.2, 1.4, (-.65, -.45, 1.55), Y, up)
    for k in range(5): box(f'vent{k}', (.6, .05, .02), (.6, .9 + k * .12, 1.01), K, up)
    bm = node('boom', up, (.35, -.9, 1.0), (.9, 0, 0))
    box('boom_beam', (.4, .4, 3.0), (0, 0, 1.5), Y, bm, bev=.06)
    stick('boom_ram', (0, .25, .3), (0, .25, 1.9), .07, M_chrome(), bm)
    st = node('arm', bm, (0, 0, 3.0), (1.6, 0, 0))
    box('arm_beam', (.32, .3, 2.0), (0, 0, 1.0), Y, st, bev=.05)
    bk = node('bucket', st, (0, 0, 2.0), (.6, 0, 0))
    box('bucket_back', (.8, .06, .6), (0, .25, .25), K, bk, bev=.02)
    box('bucket_bottom', (.8, .5, .06), (0, 0, .55), K, bk, bev=.02)
    for s in (-1, 1): box(f'bucket_side{s}', (.05, .55, .6), (s * .4, .0, .27), K, bk)
    for k in range(5): box(f'tooth{k}', (.07, .15, .05), (-.32 + k * .16, -.32, .55), M_steel(), bk)
    T = [0, 1.2, 2.2, 3.2, 4.2, 5.0]
    clip(bm, 'dig', 'rotation_euler', list(zip(T, [(.9, 0, 0), (1.25, 0, 0), (1.15, 0, 0), (.6, 0, 0), (.7, 0, 0), (.9, 0, 0)])))
    clip(st, 'dig', 'rotation_euler', list(zip(T, [(1.6, 0, 0), (1.1, 0, 0), (2.1, 0, 0), (2.1, 0, 0), (1.3, 0, 0), (1.6, 0, 0)])))
    clip(bk, 'dig', 'rotation_euler', list(zip(T, [(.6, 0, 0), (-.2, 0, 0), (1.4, 0, 0), (1.4, 0, 0), (-.5, 0, 0), (.6, 0, 0)])))
    clip(up, 'dig', 'rotation_euler', list(zip(T, [(0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 1.4), (0, 0, 1.4), (0, 0, 0)])))
    lathe('dirt_pile', [(0, .5), (.8, .3), (1.4, 0)], (-1.2, -3.8, 0), mat('Dirt', 0x7a5a3a, 0, .95), rt, 24)
    rest(0)

# ------------------------------------------------------------ tower crane: mast, slewing jib, trolley, hook with load ('slew', 'hoist')
def tower_crane(rt):
    Y = M_yel(); K = M_dark()
    box('crane_base', (2.0, 2.0, .6), (0, 0, .3), mat('Concrete', 0xa8a8a4, 0, .9), rt)
    H = 14.0; w = .9
    for k in range(int(H / 1.0)):
        z = .6 + k * 1.0
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'mast_leg{k}{sx}{sy}', (sx * w / 2, sy * w / 2, z), (sx * w / 2, sy * w / 2, z + 1.0), .04, Y, rt, 6)
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            stick(f'mast_brace{k}{a}{b}', (a[0] * w / 2, a[1] * w / 2, z), (b[0] * w / 2, b[1] * w / 2, z + 1.0), .022, Y, rt, 4)
    top = node('slew', rt, (0, 0, .6 + H))
    cyl('slew_unit', .7, .4, (0, 0, 0), K, top, 20)
    cab_box('operator_cab', .9, 1.0, 1.1, (.9, -.6, .2), Y, top)
    L = 16.0
    for side in (-1, 1):
        stick(f'jib_chord{side}', (side * .35, -.3, .5), (side * .35, -L, .5), .05, Y, top, 6)
    stick('jib_top', (0, -.3, 1.4), (0, -L, 1.4), .05, Y, top, 6)
    for k in range(int(L / 1.2)):
        y = -.3 - k * 1.2
        for side in (-1, 1): stick(f'jib_web{k}{side}', (side * .35, y, .5), (0, y - .6, 1.4), .02, Y, top, 4)
    for side in (-1, 1): stick(f'cjib_chord{side}', (side * .35, .3, .5), (side * .35, 5.5, .5), .05, Y, top, 6)
    box('counter_weights', (1.2, 1.4, 1.2), (0, 4.8, 0), mat('Concrete', 0xa8a8a4, 0, .9), top)
    stick('tower_head', (0, 0, .2), (0, 0, 4.0), .1, Y, top, 6)
    stick('pendant_f', (0, 0, 4.0), (0, -L * .65, 1.4), .015, M_steel(), top, 4)
    stick('pendant_b', (0, 0, 4.0), (0, 5.2, .5), .015, M_steel(), top, 4)
    box('sign', (.02, 3.0, .7), (.4, 4.0, .95), mat('CraneSign', TEAL, 0, .5), top)
    tr = node('trolley', top, (0, -9.0, .45))
    box('trolley_box', (.8, .6, .25), (0, 0, 0), K, tr)
    rope = node('rope', tr)
    for sx in (-1, 1): cyl(f'rope_line{sx}', .012, 1.0, (sx * .1, 0, -1.0), M_steel(), rope, 6)
    hk = node('hook', tr, (0, 0, -6.0))
    box('hook_block', (.35, .2, .45), (0, 0, .1), mat('HookRed', 0xd02020, .2, .4), hk, bev=.04)
    torus('hook_curve', .12, .03, (0, 0, -.25), M_steel(), hk, 20, 8, rot=(math.pi / 2, 0, 0), arc=4.5, a0=-1.0)
    for sx in (-1, 1): stick(f'sling{sx}', (0, 0, -.35), (sx * .7, 0, -1.2), .01, M_steel(), hk, 4)
    box('load_beams', (1.6, .8, .5), (0, 0, -1.45), mat('SteelBeam', 0x8a5a3a, .4, .5), hk)
    clip(top, 'slew', 'rotation_euler', cyck(12, [(0, 0, 0), (0, 0, 1.2)]))
    clip(tr, 'slew', 'location', cyck(12, [(0, -9.0, .45), (0, -13.0, .45)]))
    clip(hk, 'hoist', 'location', cyck(6, [(0, 0, -6.0), (0, 0, -11.0)]))
    clip(rope, 'hoist', 'scale', cyck(6, [(1, 1, 6.0), (1, 1, 11.0)]))
    rope.scale = (1, 1, 6.0)
    rest(0)

# ------------------------------------------------------------ forklift with pallet of boxes ('lift', 'drive')
def forklift(rt):
    Y = M_yel(); K = M_dark()
    box('fl_body', (1.1, 1.8, .7), (0, .3, .7), Y, rt, bev=.1, seg=3)
    box('fl_counter', (1.1, .5, .6), (0, 1.15, .75), mat('WorkGrey', 0x444a52, .3, .4), rt, bev=.15, seg=3)
    box('seat', (.5, .45, .12), (0, .5, 1.15), K, rt, bev=.04)
    box('seat_back', (.5, .1, .45), (0, .75, 1.4), K, rt, bev=.04)
    for sx in (-1, 1):
        stick(f'cage_f{sx}', (sx * .5, -.35, 1.05), (sx * .5, -.2, 2.1), .03, K, rt, 8)
        stick(f'cage_b{sx}', (sx * .5, 1.0, 1.05), (sx * .5, .8, 2.1), .03, K, rt, 8)
    box('cage_top', (1.05, 1.1, .05), (0, .3, 2.12), K, rt)
    cyl('steer', .16, .03, (0, -.05, 1.35), K, rt, 20, rot=(-.6, 0, 0))
    for sx in (-1, 1):
        wheel(rt, f'fwheel{sx}', (sx * .5, -.3, .33), .33, .25, sx)
        wheel(rt, f'rwheel{sx}', (sx * .45, 1.0, .25), .25, .2, sx)
    for sx in (-1, 1): box(f'mast{sx}', (.08, .1, 2.2), (sx * .35, -.75, 1.1), K, rt)
    car = node('carriage', rt, (0, -.85, .1))
    box('carriage_plate', (.9, .06, .5), (0, 0, .3), K, car)
    for sx in (-1, 1): box(f'fork{sx}', (.12, 1.1, .05), (sx * .25, -.55, .03), M_steel(), car)
    pal = node('pallet', car, (0, -.6, .06))
    for k in range(3): box(f'pallet_slat{k}', (1.0, .1, .12), (0, -.45 + k * .45, -.0), mat('PalletWood', 0xb8885a, 0, .7), pal)
    box('pallet_top', (1.0, 1.0, .03), (0, 0, .07), mat('PalletWood', 0xb8885a, 0, .7), pal)
    for i in range(2):
        for j in range(2):
            for l in range(2): box(f'carton{i}{j}{l}', (.46, .46, .36), (-.24 + i * .48, -.24 + j * .48, .27 + l * .37), mat('Carton', 0xc59a64, 0, .8), pal, bev=.01)
    clip(car, 'lift', 'location', cyck(4, [(0, -.85, .1), (0, -.85, 1.4)]))
    rest(0)

# ------------------------------------------------------------ dump truck: bed tips up, gravel slides ('dump', 'drive')
def dump_truck(rt):
    O = mat('DumpOrange', 0xe8661c, .2, .35, coat=.5); K = M_dark()
    cab_box('cab', 2.3, 1.7, 1.6, (0, -2.6, 1.9), O, rt)
    box('hood', (2.3, .7, .9), (0, -3.6, 1.45), O, rt, bev=.1)
    box('grille', (1.6, .04, .6), (0, -3.96, 1.4), M_chrome(), rt, bev=.02)
    box('bumper', (2.4, .2, .25), (0, -4.0, .85), K, rt, bev=.05)
    for s in (-1, 1): box(f'headlight{s}', (.3, .04, .15), (s * .85, -3.97, 1.8), M_glow('Headlight', 0xfff4e0, 2), rt)
    box('chassis', (1.6, 7.0, .35), (0, 0, .95), K, rt)
    for y, n in ((-3.0, 1), (1.4, 1), (2.8, 1)):
        for s in (-1, 1): wheel(rt, f'wheel{y}{s}', (s * 1.05, y, .6), .6, .45, s)
    bed = node('bed', rt, (0, 3.4, 1.2))
    box('bed_floor', (2.4, 4.8, .12), (0, -2.4, .3), O, bed)
    for s in (-1, 1): box(f'bed_side{s}', (.1, 4.8, 1.3), (s * 1.15, -2.4, .95), O, bed, bev=.03)
    box('bed_front', (2.4, .1, 1.6), (0, -4.8, 1.1), O, bed)
    box('canopy', (2.4, .9, .08), (0, -5.2, 1.9), O, bed)
    rnd = random.Random(3)
    for k in range(40): sphere(f'gravel{k}', rnd.uniform(.12, .22), (rnd.uniform(-1, 1), rnd.uniform(-4.5, -.3), .5 + rnd.uniform(0, .7)), mat('Gravel', 0x8a8580, 0, .9), bed, 8, 6, (1.2, 1, .8))
    clip(bed, 'dump', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (2.5, (-.85, 0, 0)), (4.0, (-.85, 0, 0)), (5.0, (0, 0, 0))])
    rest(0)

# ------------------------------------------------------------ cement mixer truck: drum rotates ('mix')
def cement_mixer(rt):
    W2 = mat('MixerWhite', 0xf0f0ea, .2, .35, coat=.5); K = M_dark()
    cab_box('cab', 2.3, 1.7, 1.6, (0, -2.9, 1.8), mat('MixerTeal', TEAL, .2, .35, coat=.6), rt)
    box('bumper', (2.4, .2, .25), (0, -3.8, .8), K, rt, bev=.05)
    box('chassis', (1.6, 7.0, .35), (0, 0, .9), K, rt)
    for y in (-2.9, 1.3, 2.7):
        for s in (-1, 1): wheel(rt, f'wheel{y}{s}', (s * 1.05, y, .55), .55, .4, s)
    dr = node('drum', rt, (0, .9, 2.1), (.22, 0, 0))
    lathe('drum_shell', [(.3, -2.4), (1.0, -1.6), (1.15, -.3), (1.1, .6), (.5, 1.8), (.35, 1.9)], (0, 0, 0), W2, dr, 40, close_top=False, close_bot=True).rotation_euler = (-math.pi / 2, 0, 0)
    sp = node('drum_spin', dr)
    for k in range(2):
        prof = [(-2.4, .3), (-1.6, 1.0), (-.3, 1.15), (.6, 1.1), (1.8, .5)]
        def rad(z):
            for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
                if z0 <= z <= z1: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
            return .4
        pts = []
        for t in range(41):
            y = -1.6 + t / 40 * 3.2; r = rad(y) + .02; a = t / 40 * 4 * math.pi + k * math.pi
            pts.append((math.cos(a) * r, y, math.sin(a) * r))
        tube(f'drum_stripe{k}', pts, .07, mat('StripeTeal', TEAL, .1, .4), sp, 6)
    clip(sp, 'mix', 'rotation_euler', [(0, (0, 0, 0)), (3, (0, 2 * math.pi, 0))], linear=True)
    box('chute', (.4, 1.2, .1), (0, 3.6, 1.0), K, rt).rotation_euler = (.5, 0, 0)
    for s in (-1, 1): stick(f'drum_stand{s}', (s * .6, -1.6, 1.0), (s * .6, -1.4, 1.8), .07, K, rt, 8)
    rest(0)

# ------------------------------------------------------------ ambulance (Korean 119 style): flashing light bar ('lights')
def ambulance(rt):
    W2 = mat('AmbWhite', 0xf8f8f6, .2, .3, coat=.7); K = M_dark(); R = mat('AmbRed', 0xd81e2c, .1, .4)
    box('amb_box', (2.0, 3.4, 2.1), (0, 1.0, 1.55), W2, rt, bev=.12, seg=3)
    cab_box('cab', 2.0, 1.5, 1.3, (0, -1.4, 1.15), W2, rt)
    box('hood', (2.0, .8, .6), (0, -2.4, .9), W2, rt, bev=.12)
    for s in (-1, 1):
        box(f'stripe{s}', (.01, 5.2, .18), (s * 1.005, -.2, 1.05), R, rt)
        ktext(f'amb_text{s}', '119 구급', .3, (s * 1.012, .8, 1.6), R, rt, .003, rot=(math.pi / 2, 0, s * math.pi / 2))
        for k in range(1): box(f'cross_v{s}', (.012, .12, .4), (s * 1.012, 2.0, 2.1), R, rt), box(f'cross_h{s}', (.012, .4, .12), (s * 1.012, 2.0, 2.1), R, rt)
        wheel(rt, f'fwheel{s}', (s * .9, -1.9, .42), .42, .3, s)
        wheel(rt, f'rwheel{s}', (s * .9, 1.8, .42), .42, .3, s)
    box('bumper', (2.0, .15, .2), (0, -2.85, .5), K, rt, bev=.05)
    for s in (-1, 1): box(f'headlight{s}', (.35, .04, .15), (s * .65, -2.81, .95), M_glow('Headlight', 0xfff4e0, 2), rt)
    box('lightbar', (1.6, .3, .1), (0, -1.6, 1.85), K, rt, bev=.03)
    for k in range(4): beacon(f'light{k}', (-.6 + k * .4, -1.6, 1.9), 0xff2030 if k % 2 == 0 else 0x3060ff, rt, phase=(k % 2) * .3)
    box('rear_doors', (1.8, .03, 1.8), (0, 2.72, 1.55), W2, rt)
    rest(0)

# ------------------------------------------------------------ police car: blue/red light bar ('lights', 'drive')
def police_car(rt):
    W2 = mat('PoliceWhite', 0xf4f6f8, .3, .3, coat=1); B = mat('PoliceBlue', 0x1c3f8f, .3, .3, coat=1); K = M_dark()
    box('body_low', (1.8, 4.6, .7), (0, 0, .65), W2, rt, bev=.2, seg=4)
    box('cabin', (1.6, 2.4, .6), (0, .2, 1.25), W2, rt, bev=.2, seg=4)
    for s in (-1, 1):
        box(f'side_win{s}', (.02, 2.0, .42), (s * .805, .2, 1.27), M_tint(), rt, bev=.03)
        box(f'blue_band{s}', (.01, 4.4, .22), (s * .905, 0, .7), B, rt)
        ktext(f'police_txt{s}', 'POLICE 경찰', .18, (s * .912, .1, .68), mat('PoliceTxtW', 0xffffff, 0, .5), rt, .003, rot=(math.pi / 2, 0, s * math.pi / 2))
        wheel(rt, f'fwheel{s}', (s * .82, -1.4, .34), .34, .24, s)
        wheel(rt, f'rwheel{s}', (s * .82, 1.45, .34), .34, .24, s)
        box(f'headlight{s}', (.35, .04, .12), (s * .55, -2.3, .78), M_glow('Headlight', 0xfff4e0, 2), rt)
        box(f'taillight{s}', (.3, .04, .1), (s * .6, 2.3, .8), M_glow('Tail', 0xff2020, 2), rt)
    box('windshield', (1.45, .04, .5), (0, -1.0, 1.22), M_tint(), rt, rot=(-.6, 0, 0))
    box('rear_win', (1.4, .04, .45), (0, 1.45, 1.22), M_tint(), rt, rot=(.6, 0, 0))
    box('lightbar', (1.2, .25, .08), (0, .1, 1.58), K, rt, bev=.02)
    beacon('light_r', (-.35, .1, 1.62), 0xff2030, rt, 0, r=.08)
    beacon('light_b', (.35, .1, 1.62), 0x2050ff, rt, .3, r=.08)
    rest(0)

# ------------------------------------------------------------ fire truck: extending turntable ladder ('ladder', 'lights')
def fire_truck(rt):
    R = mat('FireRed', 0xc8102e, .2, .3, coat=.8); K = M_dark(); S = M_chrome()
    cab_box('cab', 2.4, 1.9, 1.8, (0, -3.3, 1.7), R, rt)
    box('body', (2.4, 5.2, 1.9), (0, .9, 1.55), R, rt, bev=.08)
    for k in range(4):
        for s in (-1, 1): box(f'locker{k}{s}', (.02, 1.1, 1.3), (s * 1.205, -1.0 + k * 1.25, 1.55), mat('Locker', 0xb8bcc2, .8, .3), rt)
    box('bumper', (2.5, .2, .3), (0, -4.3, .7), S, rt, bev=.05)
    for y in (-3.4, 1.2, 2.6):
        for s in (-1, 1): wheel(rt, f'wheel{y}{s}', (s * 1.05, y, .55), .55, .4, s)
    for s in (-1, 1):
        ktext(f'fire_txt{s}', '119 소방', .35, (s * 1.212, .9, 1.6), mat('FireTxt', 0xffffff, 0, .5), rt, .003, rot=(math.pi / 2, 0, s * math.pi / 2))
    for k in range(3): beacon(f'light{k}', (-.6 + k * .6, -3.3, 2.65), 0xff2030 if k != 1 else 0xffffff, rt, phase=(k % 2) * .3)
    tt = node('turntable', rt, (0, 2.6, 2.5))
    cyl('tt_base', .7, .3, (0, 0, 0), S, tt, 24)
    lad = node('ladder', tt, (0, 0, .35), (.0, 0, 0))
    def section(name, L, w, par, m):
        g = node(name, par)
        for sx in (-1, 1): box(f'{name}_rail{sx}', (.08, L, .12), (sx * w / 2, -L / 2, 0), m, g)
        for k in range(int(L / .35)): stick(f'{name}_rung{k}', (-w / 2, -.2 - k * .35, 0), (w / 2, -.2 - k * .35, 0), .02, m, g, 6)
        return g
    s1 = section('lad1', 5.0, .9, lad, S)
    s2 = section('lad2', 5.0, .7, lad, mat('LadderSilver', 0xd8dade, .8, .3))
    s2.location = (0, -.4, .12)
    clip(lad, 'ladder', 'rotation_euler', [(0, (0, 0, 0)), (1.5, (-.9, 0, 0)), (5, (-.9, 0, 0)), (6.5, (0, 0, 0))])
    clip(s2, 'ladder', 'location', [(0, (0, -.4, .12)), (1.5, (0, -.4, .12)), (3.0, (0, -4.0, .12)), (5, (0, -4.0, .12)), (6, (0, -.4, .12)), (6.5, (0, -.4, .12))])
    clip(tt, 'ladder', 'rotation_euler', [(0, (0, 0, 0)), (1.5, (0, 0, .6)), (5, (0, 0, .6)), (6.5, (0, 0, 0))])
    rest(0)

# ------------------------------------------------------------ helicopter: main & tail rotors ('rotor', 'hover')
def helicopter(rt):
    B = mat('HeliBlue', 0x1f4e9c, .3, .3, coat=1); W2 = mat('HeliWhite', 0xf2f2f2, .2, .3, coat=.8); K = M_dark()
    h = node('heli', rt, (0, 0, .0))
    sphere('fuselage', 1.0, (0, 0, 1.4), B, h, 40, 20, (1.0, 1.7, .95))
    sphere('canopy', .85, (0, -.85, 1.5), M_tint(), h, 32, 16, (.95, .9, .8))
    tail = [(0, 1.4, 1.55), (0, 3.0, 1.75), (0, 5.0, 1.95)]
    tube('tail_boom', tail, .2, B, h, 16)
    box('fin', (.06, .7, 1.0), (0, 5.0, 2.3), B, h, bev=.03).rotation_euler = (-.3, 0, 0)
    box('stabilizer', (1.1, .35, .05), (0, 4.6, 1.95), B, h)
    for s in (-1, 1):
        stick(f'skid_strut_f{s}', (s * .5, -.6, .6), (s * .9, -.6, .05), .04, K, h, 8)
        stick(f'skid_strut_b{s}', (s * .5, .6, .6), (s * .9, .6, .05), .04, K, h, 8)
        tube(f'skid{s}', [(s * .9, -1.6, .18), (s * .9, -1.4, .05), (s * .9, 1.2, .05)], .045, K, h, 10)
    cyl('mast', .1, .5, (0, -.1, 2.3), K, h, 12)
    mr = node('main_rotor', h, (0, -.1, 2.85))
    cyl('hub', .2, .15, (0, 0, -.07), K, mr, 16)
    for k in range(4): box(f'blade{k}', (5.2, .3, .04), (2.6 * math.cos(k * math.pi / 2), 2.6 * math.sin(k * math.pi / 2), 0), K, mr).rotation_euler = (0, 0, k * math.pi / 2)
    clip(mr, 'rotor', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, -2 * math.pi))], linear=True)
    tr = node('tail_rotor', h, (.25, 5.0, 2.4))
    for k in range(2): box(f'tblade{k}', (.04, .1, 1.1), (0, 0, 0), K, tr).rotation_euler = (k * math.pi / 2, 0, 0)
    clip(tr, 'rotor', 'rotation_euler', [(0, (0, 0, 0)), (.2, (2 * math.pi, 0, 0))], linear=True)
    text('heli_id', 'KURO-1', .25, (.985, 0, 1.4), mat('HeliTxt', 0xffffff, 0, .5), h, .003, rot=(math.pi / 2, 0, math.pi / 2))
    clip(h, 'hover', 'location', [(0, (0, 0, 0)), (2.0, (0, 0, 2.5)), (4.0, (0, 0, 2.3)), (6.0, (0, 0, 2.5))])
    clip(h, 'hover', 'rotation_euler', [(0, (0, 0, 0)), (2.0, (-.08, 0, 0)), (4.0, (-.04, .03, 0)), (6.0, (-.08, 0, 0))])
    rest(0)

# ------------------------------------------------------------ road roller: drum turns, rolls forward ('roll')
def road_roller(rt):
    Y = M_yel(); K = M_dark()
    g = node('roller', rt)
    fd = node('front_drum', g, (0, -1.2, .65))
    cyl('drum', .65, 1.7, (-.85, 0, 0), M_steel(), fd, 32, rot=(0, math.pi / 2, 0))
    for s in (-1, 1): cyl(f'drum_cap{s}', .5, .03, (s * .86, 0, 0), K, fd, 24, rot=(0, math.pi / 2, 0))
    box('drum_frame', (1.9, .7, .15), (0, -1.2, 1.35), Y, g, bev=.05)
    for s in (-1, 1): box(f'drum_yoke{s}', (.1, .3, .8), (s * .95, -1.2, .95), Y, g)
    box('body', (1.6, 2.0, 1.0), (0, .6, 1.1), Y, g, bev=.12, seg=3)
    for s in (-1, 1): wheel(g, f'rwheel{s}', (s * .85, .9, .65), .65, .5, s, clip_name='roll')
    box('seat', (.6, .5, .15), (0, .3, 1.7), K, g, bev=.05)
    box('canopy', (1.5, 1.4, .06), (0, .4, 2.75), K, g)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'canopy_post{sx}{sy}', (sx * .65, .4 + sy * .6, 1.6), (sx * .65, .4 + sy * .6, 2.75), .03, K, g, 6)
    beacon('beacon', (0, .9, 2.8), 0xffa000, g)
    clip(fd, 'roll', 'rotation_euler', [(0, (0, 0, 0)), (4, (-2 * math.pi * 1.0, 0, 0))], linear=True)
    clip(g, 'roll', 'location', [(0, (0, 2, 0)), (4, (0, -2.08, 0))], linear=True)
    grid_m = mat('FreshAsphalt', 0x232323, 0, .6)
    box('asphalt', (2.2, 6.0, .03), (0, 0, .015), grid_m, rt)
    rest(2)
road_roller.keep_origin = True

# ------------------------------------------------------------ garbage truck (Korean green): rear lifter tips a bin ('lift', 'lights')
def garbage_truck(rt):
    G = mat('GarbageGreen', 0x2e8b57, .2, .35, coat=.6); K = M_dark()
    cab_box('cab', 2.2, 1.6, 1.6, (0, -2.4, 1.6), mat('CabWhite', 0xf0f0ea, .2, .35, coat=.6), rt)
    box('bumper', (2.3, .2, .25), (0, -3.3, .7), K, rt, bev=.05)
    box('chassis', (1.5, 6.0, .3), (0, 0, .85), K, rt)
    box('compactor', (2.2, 3.6, 2.2), (0, .5, 2.0), G, rt, bev=.1, seg=3)
    for k in range(5): box(f'rib{k}', (2.24, .06, 2.0), (0, -.9 + k * .7, 2.0), mat('GreenDark', 0x1f6b40, .2, .4), rt)
    box('hopper', (2.2, 1.1, 1.8), (0, 2.8, 1.8), G, rt, bev=.1)
    for y in (-2.4, 1.0, 2.2):
        for s in (-1, 1): wheel(rt, f'wheel{y}{s}', (s * 1.0, y, .5), .5, .38, s)
    for s in (-1, 1): ktext(f'gt_txt{s}', '자원순환', .35, (s * 1.115, .5, 2.0), mat('GTxt', 0xffffff, 0, .5), rt, .003, rot=(math.pi / 2, 0, s * math.pi / 2))
    lf = node('lifter', rt, (0, 3.4, 1.0))
    for s in (-1, 1): box(f'lift_arm{s}', (.08, .6, .08), (s * .4, .3, 0), K, lf)
    bin_ = node('bin', lf, (0, .65, 0))
    box('bin_body', (.7, .7, 1.0), (0, .0, .45), mat('BinGreen', 0x3a9d5d, 0, .5), bin_, bev=.04)
    box('bin_lid', (.74, .74, .05), (0, 0, .97), mat('BinGreen', 0x3a9d5d, 0, .5), bin_)
    clip(lf, 'lift', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (2.2, (2.2, 0, 0)), (3.0, (2.2, 0, 0)), (4.0, (0, 0, 0)), (4.5, (0, 0, 0))])
    clip(lf, 'lift', 'location', [(0, (0, 3.4, .5)), (1.0, (0, 3.4, .5)), (2.2, (0, 3.2, 2.6)), (3.0, (0, 3.2, 2.6)), (4.0, (0, 3.4, .5)), (4.5, (0, 3.4, .5))])
    beacon('beacon_l', (-.7, -2.4, 2.45), 0xffa000, rt)
    beacon('beacon_r', (.7, -2.4, 2.45), 0xffa000, rt, .3)
    rest(0)

# ------------------------------------------------------------ construction site kit: barriers, cones, scaffold, sign, blinking lamps ('lights')
def construction_site(rt):
    W2 = mat('BarrierWhite', 0xf4f4f4, 0, .5); R = mat('BarrierRed', 0xd81e2c, 0, .5); O = mat('ConeOrange', 0xff6a13, 0, .5)
    for k in range(5):
        x = -4 + k * 2.0
        g = node(f'barrier{k}', rt, (x, -2.5, 0))
        box(f'barrier_body{k}', (1.9, .45, .8), (0, 0, .4), R if k % 2 else W2, g, bev=.08, seg=3)
        for j in range(3): box(f'barrier_stripe{k}{j}', (.3, .46, .8), (-.6 + j * .6, 0, .4), W2 if k % 2 else R, g, rot=(0, .5, 0))
        beacon(f'barrier_lamp{k}', (0, 0, .82), 0xffb000, g, phase=k * .12, period=.8, r=.06)
    for k in range(6): lathe(f'cone{k}', [(0, 0), (.22, 0), (.22, .04), (.14, .06), (.03, .72), (0, .72)], (-4.5 + k * 1.8, -3.5, 0), O, rt, 20)
    sc = node('scaffold', rt, (0, 1.5, 0))
    for i in range(4):
        for j in range(2):
            stick(f'sc_post{i}{j}', (-3 + i * 2, j * 1.2, 0), (-3 + i * 2, j * 1.2, 6.0), .03, M_steel(), sc, 6)
    for z in (2.0, 4.0, 6.0):
        for j in range(2): stick(f'sc_ledger{z}{j}', (-3, j * 1.2, z), (3, j * 1.2, z), .025, M_steel(), sc, 6)
        box(f'sc_deck{z}', (6.0, 1.1, .05), (0, .6, z - .03), mat('Plank', 0xb08050, 0, .7), sc)
        stick(f'sc_brace{z}', (-3, 0, z - 2), (3, 0, z), .02, M_steel(), sc, 4)
    box('mesh_screen', (6.2, .02, 6.0), (0, 1.5 + 1.35, 3.0), mat('SafetyNet', 0x2e7d32, 0, .8, alpha=.55), rt)
    box('sign_board', (2.4, .06, 1.4), (4.5, -1.0, 1.6), mat('SignYellow', YEL, 0, .5), rt, bev=.02)
    ktext('sign_txt', '공사중', .45, (4.5, -1.04, 1.68), mat('SignInk', 0x111111, 0, .5), rt)
    ktext('sign_txt2', '안전제일', .22, (4.5, -1.04, 1.18), mat('SignGreen', 0x1e7a3a, 0, .5), rt)
    for s in (-1, 1): stick(f'sign_leg{s}', (4.5 + s * 1.0, -.98, 0), (4.5 + s * 1.0, -.98, 1.0), .03, M_steel(), rt, 6)
    hat = node('hard_hat', rt, (2.8, -1.2, 0))
    lathe('helmet', [(0, .2), (.12, .19), (.15, .1), (.16, .02), (.2, .0), (.2, -.01), (0, -.01)], (0, 0, .01), mat('HatYellow', YEL, 0, .35, coat=.5), hat, 32)
    rest(0)

ASSETS = {'ka_excavator': excavator, 'ka_tower_crane': tower_crane, 'ka_forklift': forklift, 'ka_dump_truck': dump_truck, 'ka_cement_mixer': cement_mixer,
          'ka_ambulance': ambulance, 'ka_police_car': police_car, 'ka_fire_truck': fire_truck, 'ka_helicopter': helicopter, 'ka_road_roller': road_roller,
          'ka_garbage_truck': garbage_truck, 'ka_construction_site': construction_site}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
