"""Batch 55: playground & public-space machines. Swing set (swing), slide (slide: ball slides down), merry-go-round (spin),
spring rider (bounce), playground seesaw (teeter), escalator (run: steps loop), revolving door (spin), subway turnstile (pass: arms rotate),
photo booth (flash: curtain sways, flashes, strip drops), mailbox (post: letter drops in, flag flips), flag pole (wave), sandbox (dig: shovel scoops).
run: python3 a_playground.py [name ...]"""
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
def M_paint(c): return mat(f'Paint{c:06x}', c, .2, .35, coat=.5)
M_steel = lambda: mat('PGSteel', 0xc8ccd2, 1, .3)
M_chain = lambda: mat('Chain', 0x9a9ea4, 1, .4)

# ------------------------------------------------------------ swing set: A-frame, two seats swing out of phase
def swing_set(rt):
    fr = M_paint(TEAL)
    for s in (-1, 1):
        for d in (-1, 1): stick(f'a_leg{s}{d}', (s * 1.2, d * .7, 0), (s * 1.2, 0, 2.2), .04, fr, rt, 12)
    stick('top_beam', (-1.25, 0, 2.2), (1.25, 0, 2.2), .05, fr, rt, 16)
    for k, x in enumerate((-.5, .5)):
        sw = node(f'swing{k}', rt, (x, 0, 2.17))
        for s in (-1, 1): stick(f'chain{k}{s}', (s * .2, 0, 0), (s * .2, 0, -1.65), .008, M_chain(), sw, 6)
        box(f'seat{k}', (.45, .18, .03), (0, 0, -1.67), mat('SeatRubber', 0x1a1a1a, 0, .7), sw, bev=.01)
        ph = 1 if k else -1
        clip(sw, 'swing', 'rotation_euler', cyck(2.4, [(.6 * ph, 0, 0), (-.6 * ph, 0, 0)]))
    box('mulch', (3, 2, .02), (0, 0, .01), mat('Mulch', 0x8a5a3a, 0, .95), rt)
    rest(0)

# ------------------------------------------------------------ slide: ladder, platform, wavy slide; a ball rides it down ('slide')
def slide(rt):
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'post{sx}{sy}', (sx * .35, .5 + sy * .3, 0), (sx * .35, .5 + sy * .3, 2.2), .04, M_paint(0x3a8ad8), rt, 10)
    box('platform', (.75, .65, .06), (0, .5, 1.5), M_paint(0xf2c81a), rt, bev=.01)
    lathe('roof', [(0, 0), (.6, 0), (0, .45)], (0, .5, 2.2), M_paint(0xd8283a), rt, 4).rotation_euler = (0, 0, math.pi / 4)
    for k in range(6): stick(f'rung{k}', (-.25, .82, .25 * (k + 1)), (.25, .82, .25 * (k + 1)), .02, M_steel(), rt, 8)
    for s in (-1, 1): stick(f'ladder_rail{s}', (s * .25, .82, 0), (s * .25, .82, 1.6), .025, M_steel(), rt, 8)
    N = 24; pts = []
    for i in range(N + 1):
        t = i / N; y = .15 - t * 2.4; z = 1.5 * (1 - t) ** 1.3 + .1 * math.sin(t * math.pi * 3) * (1 - t) + .15 * (t ** 4)
        pts.append((y, max(.12, z)))
    bm = bmesh.new(); prof = [(-.32, .12), (-.3, .02), (-.2, 0), (.2, 0), (.3, .02), (.32, .12)]
    rows = [[bm.verts.new((x, y, z + dz)) for x, dz in prof] for y, z in pts]
    for i in range(N):
        for j in range(len(prof) - 1): bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    o = from_bm('slide_chute', bm, mat('SlideGreen', 0x3ac85a, 0, .2, coat=1, double=True), rt); shade(o, True, 50)
    b = node('ball', rt)
    sphere('play_ball', .1, (0, 0, 0), M_paint(MAG), b, 16, 10)
    D = 3.0
    keys = [(0, (0, .5, 1.63))] + [(.6 + 1.6 * i / N, (0, pts[i][0], pts[i][1] + .1)) for i in range(N + 1)] + [(2.6, (0, pts[-1][0] - .4, .1)), (D, (0, pts[-1][0] - .5, .1))]
    clip(b, 'slide', 'location', keys)
    clip(b, 'slide', 'rotation_euler', [(0, (0, 0, 0)), (D, (-20, 0, 0))], linear=True)
    b.location = keys[0][1]
    rest(1.4)

# ------------------------------------------------------------ merry-go-round: disc with handle bars spins
def merry_go_round(rt):
    lathe('base_hub', [(0, 0), (.25, 0), (.15, .15), (0, .15)], (0, 0, 0), M_steel(), rt, 24)
    mg = node('roundabout', rt, (0, 0, .15))
    cyl('platform', 1.0, .06, (0, 0, 0), M_paint(0xf2c81a), mg, 48)
    for k in range(6):
        a = k * math.pi / 3
        box(f'wedge{k}', (.02, 1.0, .005), (math.cos(a + math.pi / 2) * .5, math.sin(a + math.pi / 2) * .5, .061), M_paint(0xd8283a), mg).rotation_euler = (0, 0, a)
        tube(f'bar{k}', [(math.cos(a) * .9, math.sin(a) * .9, .06), (math.cos(a) * .85, math.sin(a) * .85, .6), (math.cos(a) * .2, math.sin(a) * .2, .65)], .025, M_paint(0x3a8ad8), mg, 10)
    cyl('center_post', .08, .7, (0, 0, .06), M_paint(0x3a8ad8), mg, 16)
    clip(mg, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (4, (0, 0, 2 * math.pi))], linear=True)
    rest(0)

# ------------------------------------------------------------ spring rider: horse on a big spring bobs and rocks ('bounce')
def spring_rider(rt):
    cyl('ground_plate', .3, .03, (0, 0, 0), M_steel(), rt, 24)
    sp = node('spring', rt, (0, 0, .03))
    pts = [(math.cos(t * 0.5) * .12, math.sin(t * 0.5) * .12, t * .015) for t in range(0, 37)]
    tube('coil', pts, .022, mat('SpringRed', 0xd8283a, .5, .3), sp, 8)
    clip(sp, 'bounce', 'scale', cyck(1, [(1, 1, 1), (1, 1, .85), (1, 1, 1.08)]))
    rd = node('rider', rt, (0, 0, .58))
    sphere('horse_body', .25, (0, 0, .08), M_paint(0xf2c81a), rd, 20, 12, (.7, 1.5, .7))
    sphere('horse_head', .14, (0, -.38, .3), M_paint(0xf2c81a), rd, 16, 10, (.7, 1.2, .9))
    sphere('horse_snout', .08, (0, -.5, .26), M_paint(0xf8e0a0), rd, 12, 8, (.8, 1, .8))
    for s in (-1, 1):
        sphere(f'eye{s}', .022, (s * .07, -.44, .36), mat('EyeBlack', 0x111111, 0, .2, coat=1), rd, 8, 6)
        sphere(f'ear{s}', .04, (s * .05, -.33, .45), M_paint(0xf2c81a), rd, 8, 6, (.6, .6, 1.4))
        stick(f'handle{s}', (s * .02, -.32, .32), (s * .12, -.32, .34), .015, mat('HandleBlack', 0x1a1a1a, 0, .5), rd, 8)
        box(f'footrest{s}', (.12, .08, .02), (s * .2, -.05, -.05), mat('HandleBlack', 0x1a1a1a, 0, .5), rd)
    tube('mane', [(0, -.3, .45), (0, -.22, .36), (0, -.12, .3)], .04, M_paint(0xd8283a), rd, 8)
    tube('tail', [(0, .35, .15), (0, .45, .1), (0, .48, -.05)], .03, M_paint(0xd8283a), rd, 8)
    box('saddle', (.22, .2, .04), (0, 0, .25), M_paint(0x3a8ad8), rd, bev=.015)
    clip(rd, 'bounce', 'location', cyck(1, [(0, 0, .58), (0, -.03, .5), (0, .02, .62)]))
    clip(rd, 'bounce', 'rotation_euler', cyck(1, [(0, 0, 0), (.25, 0, 0), (-.15, 0, 0)]))
    rest(0)

# ------------------------------------------------------------ playground seesaw ('teeter')
def seesaw(rt):
    lathe('pivot_base', [(0, 0), (.2, 0), (.08, .45), (0, .45)], (0, 0, 0), M_paint(0x3a8ad8), rt, 4).rotation_euler = (0, 0, math.pi / 4)
    sw = node('board', rt, (0, 0, .48))
    box('plank', (.3, 3.0, .06), (0, 0, 0), M_paint(0xd8283a), sw, bev=.02)
    for s in (-1, 1):
        tube(f'grip{s}', [(-.12, s * 1.2, .03), (-.12, s * 1.2, .25), (.12, s * 1.2, .25), (.12, s * 1.2, .03)], .02, M_paint(0xf2c81a), sw, 8)
        box(f'seat_pad{s}', (.28, .35, .03), (0, s * 1.35, .045), mat('SeatRubber', 0x1a1a1a, 0, .7), sw, bev=.01)
        cyl(f'tyre_bumper{s}', .12, .1, (-.05, s * 1.3, 0), mat('Tyre', 0x111111, 0, .8), rt, 16, rot=(0, math.pi / 2, 0))
    clip(sw, 'teeter', 'rotation_euler', cyck(3, [(.28, 0, 0), (-.28, 0, 0)]))
    rest(0)

# ------------------------------------------------------------ escalator: truss, glass balustrades, steps loop up ('run')
def escalator(rt):
    L, H = 3.0, 1.8; ang = math.atan2(H, L)
    bm_pts = [(-.6, 0), (L + .6, H), (L + .6, H - .5), (-.6, -.5)]
    for s in (-1, 1):
        o = extrude_shape(f'truss{s}', [(-.8, 0), (0, 0), (L, H), (L + .8, H), (L + .8, H - .45), (L, H - .45), (0, -.45), (-.8, -.45)], .06, mat('TrussSteel', 0xb8bec4, .8, .3), rt)
        o.rotation_euler = (0, 0, -math.pi / 2); o.location = (s * .55, 0, .45)
        g = extrude_shape(f'glass{s}', [(-.6, .1), (0, .1), (L, H + .1), (L + .6, H + .1), (L + .6, H + .9), (L, H + .9), (0, .9), (-.6, .9)], .015, mat('BalGlass', 0xe8f4ff, 0, .02, transm=1, alpha=.25), rt)
        g.rotation_euler = (0, 0, -math.pi / 2); g.location = (s * .5, 0, .45)
        tube(f'handrail{s}', [(s * .5, .6, 1.4), (s * .5, 0, 1.4), (s * .5, -L, 1.4 + H), (s * .5, -L - .6, 1.4 + H)], .035, mat('Handrail', 0x111111, 0, .5), rt, 10)
    box('landing_low', (1.1, .8, .05), (0, .6, .425), M_steel(), rt)
    box('landing_high', (1.1, .8, .05), (0, -L - .6, .425 + H), M_steel(), rt)
    NS = 14; D = 4.0; step_len = math.hypot(L, H) / NS
    for k in range(NS):
        st = node(f'step{k}', rt)
        box(f'tread{k}', (.95, .3, .03), (0, 0, 0), mat('Tread', 0x3a3a3e, .7, .4), st)
        box(f'riser{k}', (.95, .02, .14), (0, .15, -.07), mat('Tread', 0x3a3a3e, .7, .4), st)
        box(f'step_edge{k}', (.95, .03, .005), (0, -.135, .016), M_paint(0xf2c81a), st)
        keys = []
        for j in range(9):
            u = (j / 8 + k / NS) % 1.0
            keys.append((D * j / 8, (0, -u * L, .45 + u * H)))
        # wrap: insert a jump when u crosses 1
        fixed = [keys[0]]
        for j in range(1, len(keys)):
            if keys[j][1][1] > fixed[-1][1][1] + .1:
                tj = keys[j][0] - .0001
                fixed.append((tj, (0, -L, .45 + H)))
                fixed.append((tj + .00005, (0, 0, .45)))
            fixed.append(keys[j])
        clip(st, 'run', 'location', fixed, linear=True); st.location = keys[0][1]
    rest(0)
escalator.keep_origin = True

# ------------------------------------------------------------ revolving door: drum, 4 glass wings rotate ('spin')
def revolving_door(rt):
    cyl('floor_disc', 1.1, .02, (0, 0, 0), M_steel(), rt, 48)
    cyl('ceiling_drum', 1.15, .25, (0, 0, 2.4), mat('DrumBronze', 0x8a6a3a, .9, .3), rt, 48)
    for side in (0, 1):
        for k in range(7):
            a = (side * math.pi) + (-.65 + k * 1.3 / 6) + math.pi / 2
            box(f'curved_glass{side}{k}', (.24, .02, 2.38), (math.cos(a) * 1.1, math.sin(a) * 1.1, 1.2), mat('DoorGlass', 0xdfefff, 0, .02, transm=1, alpha=.22), rt).rotation_euler = (0, 0, a + math.pi / 2)
    for s in (-1, 1): stick(f'frame_post{s}', (s * .65, 0, 0), (s * .65, 0, 2.4), .03, mat('DrumBronze', 0x8a6a3a, .9, .3), rt, 8) if False else None
    w = node('wings', rt)
    cyl('axle', .06, 2.4, (0, 0, 0), mat('DrumBronze', 0x8a6a3a, .9, .3), w, 16)
    for k in range(4):
        a = k * math.pi / 2
        g = node(f'wing{k}', w, (0, 0, 0), (0, 0, a))
        box(f'wing_glass{k}', (1.0, .025, 2.3), (.55, 0, 1.18), mat('DoorGlass', 0xdfefff, 0, .02, transm=1, alpha=.22), g)
        box(f'wing_frame{k}', (1.0, .04, .06), (.55, 0, .05), mat('DrumBronze', 0x8a6a3a, .9, .3), g)
        box(f'push_bar{k}', (.6, .05, .04), (.55, 0, 1.05), mat('DrumBronze', 0x8a6a3a, .9, .3), g)
    clip(w, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (6, (0, 0, 2 * math.pi))], linear=True)
    box('door_mat', (1.4, .6, .01), (0, -1.4, .005), mat('Mat', 0x2a2a2a, 0, .95), rt)
    rest(0)

# ------------------------------------------------------------ subway turnstile: card tap, LED goes green, tripod arms turn ('pass')
def turnstile(rt):
    for x in (-.45, .45):
        box(f'cabinet{x}', (.22, 1.0, .95), (x, 0, .475), M_steel(), rt, bev=.03)
        box(f'cab_top{x}', (.24, 1.02, .03), (x, 0, .965), mat('CabTop', 0x2a2a2e, .5, .3), rt)
    rd = node('reader', rt, (-.45, -.3, .985))
    box('reader_pad', (.15, .12, .01), (0, 0, 0), mat('ReaderBlue', 0x2a5ad8, .3, .3), rd)
    led = node('led', rt, (-.45, -.42, .99))
    sphere('led_red', .015, (0, 0, 0), M_glow('LEDRedT', 0xff2a2a, 6), led, 8, 6)
    ledg = node('led_go', rt, (-.45, -.42, .99))
    sphere('led_green', .016, (0, 0, 0), M_glow('LEDGreenT', 0x3aff6a, 6), ledg, 8, 6)
    D = 3.0
    clip(ledg, 'pass', 'scale', [(0, (.001,) * 3), (.6, (.001,) * 3), (.65, (1, 1, 1)), (2.2, (1, 1, 1)), (2.25, (.001,) * 3), (D, (.001,) * 3)])
    clip(led, 'pass', 'scale', [(0, (1, 1, 1)), (.6, (1, 1, 1)), (.65, (.001,) * 3), (2.2, (.001,) * 3), (2.25, (1, 1, 1)), (D, (1, 1, 1))])
    ledg.scale = (.001,) * 3
    card = node('card', rt, (-.45, -.3, 1.2))
    box('card_body', (.085, .054, .003), (0, 0, 0), mat('CardMag', MAG, 0, .3, coat=.6), card, bev=.003)
    clip(card, 'pass', 'location', [(0, (-.25, -.5, 1.25)), (.5, (-.45, -.3, 1.0)), (.7, (-.45, -.3, 1.0)), (1.1, (-.25, -.55, 1.3)), (D, (-.25, -.5, 1.25))])
    tri = node('tripod', rt, (-.33, 0, .8), (0, math.radians(35), 0))
    cyl('hub', .05, .06, (0, 0, 0), M_steel(), tri, 16, rot=(0, math.pi / 2, 0))
    for k in range(3):
        a = k * 2 * math.pi / 3
        stick(f'arm{k}', (.03, 0, 0), (.03, math.cos(a) * .45, math.sin(a) * .45), .02, M_steel(), tri, 10)
    clip(tri, 'pass', 'rotation_euler', [(0, (0, math.radians(35), 0)), (1.0, (0, math.radians(35), 0)), (1.8, (2 * math.pi / 3, math.radians(35), 0)), (D, (2 * math.pi / 3, math.radians(35), 0))])
    rest(1.4)

# ------------------------------------------------------------ photo booth: curtain sways, 4 flashes, photo strip slides out ('flash')
def photo_booth(rt):
    bo = M_paint(0xf2f2f2)
    box('booth_back', (1.1, .05, 2.1), (0, .6, 1.05), bo, rt)
    for s in (-1, 1): box(f'booth_side{s}', (.05, 1.25, 2.1), (s * .55, 0, 1.05), bo, rt)
    box('booth_roof', (1.15, 1.3, .08), (0, 0, 2.14), bo, rt, bev=.01)
    box('booth_sign', (.8, .02, .22), (0, -.66, 1.95), M_glow('BoothSign', MAG, 3), rt)
    text('booth_text', 'PHOTO', .12, (0, -.675, 1.9), M_glow('BoothText', 0xffffff, 4), rt, .003)
    cu = node('curtain', rt, (.0, -.62, 1.85))
    for k in range(8):
        f = node(f'fold{k}', cu, (-.45 + k * .07, 0, 0))
        box(f'fold_body{k}', (.07, .025, 1.3), (0, (k % 2) * .02, -.65), mat('CurtainRed', 0xc8283a, 0, .85), f)
        clip(f, 'flash', 'rotation_euler', cyck(2, [(.04 * ((k % 3) - 1), 0, 0), (-.04 * ((k % 3) - 1), 0, 0)]))
    box('bench', (.9, .35, .45), (0, .35, .225), mat('BenchBlack', 0x1a1a1a, 0, .6), rt)
    box('camera_panel', (.5, .03, .4), (0, .57, 1.4), mat('CamPanel', 0x2a2a2e, .5, .3), rt)
    fl = node('flash_unit', rt, (0, .54, 1.7))
    box('flash_lens', (.3, .01, .08), (0, 0, 0), M_glow('FlashW', 0xffffff, 1), fl)
    halo = node('flash_halo', rt, (0, .4, 1.5))
    sphere('halo_ball', .6, (0, 0, 0), mat('FlashHalo', 0xffffff, 0, .5, emit=0xffffff, emit_s=4, alpha=.35), halo, 16, 10)
    D = 5.0
    ks = [(0, (.001,) * 3)]
    for j in range(4):
        t = .5 + j * .8
        ks += [(t, (.001,) * 3), (t + .04, (1, 1, 1)), (t + .2, (.001,) * 3)]
    ks.append((D, (.001,) * 3)); clip(halo, 'flash', 'scale', ks); halo.scale = (.001,) * 3
    strip = node('photo_strip', rt, (.62, -.4, 1.0))
    box('slot', (.01, .1, .02), (-.04, 0, .05), mat('Slot', 0x050505, 0, 1), rt) if False else None
    box('strip_body', (.005, .06, .2), (0, 0, -.1), mat('Paper', 0xfafafa, 0, .6), strip)
    for j in range(4): box(f'strip_photo{j}', (.006, .05, .04), (0, 0, -.025 - j * .046), mat(f'Photo{j}', [0xe8a060, 0x60a0e8, 0xe860a0, 0x60e8a0][j], 0, .4), strip)
    clip(strip, 'flash', 'scale', [(0, (1, 1, .001)), (3.6, (1, 1, .001)), (4.6, (1, 1, 1)), (D, (1, 1, 1))])
    strip.scale = (1, 1, .001)
    box('strip_slot', (.02, .09, .02), (.57, -.4, 1.0), mat('Slot', 0x050505, 0, 1), rt)
    rest(4.8)

# ------------------------------------------------------------ mailbox: letter slides in, red flag flips up ('post')
def mailbox(rt):
    stick('post', (0, 0, 0), (0, 0, .95), .04, mat('PostWood', 0x6a4a2a, 0, .7), rt, 4)
    mb = node('box', rt, (0, 0, 1.0))
    box('mb_floor', (.22, .45, .02), (0, 0, 0), M_paint(0x3a5aa8), mb)
    bm = bmesh.new(); pts = [(math.cos(a) * .11, .11 + math.sin(a) * .11) for a in [math.pi * i / 16 for i in range(17)]] + [(-.11, 0), (.11, 0)]
    o = extrude_shape('mb_shell', [(x, z) for x, z in pts[:-2]] + [(-.11, 0), (-.11, .0)], .45, M_paint(0x3a5aa8), mb)
    o.location = (0, 0, 0)
    dr = node('mb_door', mb, (0, -.226, .0))
    o2 = extrude_shape('door_panel', pts[:-2], .01, M_paint(0x2a4a98), dr)
    stick('door_latch', (0, -.012, .2), (0, -.03, .2), .01, M_steel(), dr, 8)
    D = 3.0
    clip(dr, 'post', 'rotation_euler', [(0, (0, 0, 0)), (.3, (-1.4, 0, 0)), (1.6, (-1.4, 0, 0)), (2.0, (0, 0, 0)), (D, (0, 0, 0))])
    lt = node('letter', rt, (0, -.6, 1.1))
    box('envelope', (.16, .1, .004), (0, 0, 0), mat('Envelope', 0xf4ead8, 0, .7), lt).rotation_euler = (math.pi / 2, 0, 0)
    box('stamp', (.025, .003, .03), (.06, -.003, .03), M_paint(0xd8283a), lt)
    clip(lt, 'post', 'location', [(0, (0, -.6, 1.1)), (.5, (0, -.6, 1.1)), (1.0, (0, -.3, 1.08)), (1.4, (0, .05, 1.06)), (D, (0, .05, 1.06))])
    clip(lt, 'post', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.0, (-math.pi / 2, 0, 0)), (D, (-math.pi / 2, 0, 0))])
    clip(lt, 'post', 'scale', [(0, (1, 1, 1)), (1.4, (1, 1, 1)), (1.41, (.001,) * 3), (D, (.001,) * 3)])
    fg = node('flag', rt, (.12, .1, 1.05))
    stick('flag_arm', (0, 0, 0), (0, 0, .25), .008, M_paint(0xd82a2a), fg, 6)
    box('flag_plate', (.008, .1, .06), (0, -.05, .22), M_paint(0xd82a2a), fg)
    clip(fg, 'post', 'rotation_euler', [(0, (-1.57, 0, 0)), (2.0, (-1.57, 0, 0)), (2.4, (0, 0, 0)), (D, (0, 0, 0))])
    rest(1.1)

# ------------------------------------------------------------ flag pole: cloth waves (bone-less: segmented panels ripple) ('wave')
def flag_pole(rt):
    lathe('pole_base', [(0, 0), (.25, 0), (.25, .1), (.1, .15), (0, .15)], (0, 0, 0), mat('Concrete', 0xb8b4ac, 0, .9), rt, 24)
    stick('pole', (0, 0, .15), (0, 0, 4.5), .04, M_steel(), rt, 16)
    sphere('finial', .07, (0, 0, 4.55), mat('Gold', 0xd8a84a, 1, .2), rt, 12, 8)
    stick('halyard', (.05, 0, .8), (.05, 0, 4.45), .004, mat('Rope', 0xf2f2f2, 0, .8), rt, 4)
    N = 10; W = 1.5; Hh = 1.0
    prev = rt; x0 = .05
    cols = [TEAL, 0xffffff, MAG]
    for i in range(N):
        seg = node(f'flag_seg{i}', prev, (x0 if i == 0 else W / N, 0, 4.4 - Hh / 2 if i == 0 else 0))
        for b in range(3):
            box(f'cloth{i}{b}', (W / N + .002, .006, Hh / 3), (W / N / 2, 0, (b - 1) * Hh / 3), mat(f'Flag{b}', cols[b], 0, .8, double=True), seg)
        if i == 0: pass
        amp = .12 + i * .02
        clip(seg, 'wave', 'rotation_euler', cyck(1.2, [(0, 0, amp * math.sin(i * .9)), (0, .03, amp * math.sin(i * .9 + 2.1)), (0, -.03, amp * math.sin(i * .9 + 4.2))]))
        prev = seg
    rest(0)

# ------------------------------------------------------------ sandbox: shovel scoops sand into a bucket, castle ('dig')
def sandbox(rt):
    wd = mat('BoxWood', 0xc89a5a, 0, .6)
    for s in (-1, 1):
        box(f'side_x{s}', (1.6, .1, .25), (0, s * .75, .125), wd, rt)
        box(f'side_y{s}', (.1, 1.6, .25), (s * .75, 0, .125), wd, rt)
    sand = mat('Sand', 0xe8d0a0, 0, .95)
    box('sand_fill', (1.4, 1.4, .18), (0, 0, .09), sand, rt)
    for i, (x, y, r, h) in enumerate(((-.3, .25, .18, .22), (-.3, .25, .1, .38))):
        lathe(f'castle{i}', [(0, 0), (r, 0), (r * .92, h), (0, h)], (x, y, .18), sand, rt, 16)
    for k in range(6):
        a = k * math.pi / 3
        box(f'crenel{k}', (.04, .04, .05), (-.3 + math.cos(a) * .09, .25 + math.sin(a) * .09, .58), sand, rt)
    lathe('bucket', [(0, 0), (.09, 0), (.12, .16), (.11, .16), (.085, .01), (0, .01)], (.35, .25, .18), M_paint(0xd8283a), rt, 24, close_top=False)
    tube('bucket_handle', [(.23, .25, .34), (.35, .25, .46), (.47, .25, .34)], .006, M_paint(0xf2c81a), rt, 6)
    sh = node('shovel', rt, (.1, -.2, .35))
    stick('shovel_handle', (0, 0, 0), (0, 0, .35), .012, M_paint(0x3a8ad8), sh, 8)
    box('shovel_blade', (.1, .02, .12), (0, -.02, -.05), M_paint(0x3a8ad8), sh, bev=.01).rotation_euler = (.3, 0, 0)
    scoop = node('scoop', sh, (0, -.04, -.04))
    sphere('scoop_sand', .045, (0, 0, 0), sand, scoop, 10, 6, (1, .6, .6))
    D = 3.0
    clip(sh, 'dig', 'location', [(0, (.1, -.2, .35)), (.6, (.1, -.15, .2)), (1.2, (.25, .1, .5)), (1.7, (.35, .2, .45)), (2.4, (.1, -.2, .35)), (D, (.1, -.2, .35))])
    clip(sh, 'dig', 'rotation_euler', [(0, (.5, 0, 0)), (.6, (.9, 0, 0)), (1.2, (.3, 0, 0)), (1.7, (-1.2, 0, 0)), (2.4, (.5, 0, 0)), (D, (.5, 0, 0))])
    clip(scoop, 'dig', 'scale', [(0, (.001,) * 3), (.6, (.001,) * 3), (.7, (1, 1, 1)), (1.7, (1, 1, 1)), (1.8, (.001,) * 3), (D, (.001,) * 3)])
    scoop.scale = (.001,) * 3
    for k in range(4): sphere(f'toy_ball{k}', .04, (.5 - k * .08, -.5, .21), M_paint([TEAL, MAG, 0xf2c81a, 0x3ac85a][k]), rt, 10, 6) if k < 2 else None
    rest(1.2)

for _f in (swing_set, slide, merry_go_round, spring_rider, seesaw, revolving_door, turnstile, photo_booth, mailbox, flag_pole, sandbox): _f.keep_origin = True

ASSETS = {'ka_swing_set': swing_set, 'ka_slide': slide, 'ka_merry_go_round': merry_go_round, 'ka_spring_rider': spring_rider,
          'ka_seesaw': seesaw, 'ka_escalator': escalator, 'ka_revolving_door': revolving_door, 'ka_turnstile': turnstile,
          'ka_photo_booth': photo_booth, 'ka_mailbox': mailbox, 'ka_flag_pole': flag_pole, 'ka_sandbox': sandbox}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
