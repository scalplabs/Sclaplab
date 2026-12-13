"""Batch 57: home chores & daily-routine action set. Upright vacuum (push), iron & ironing board (press: iron glides, steam puffs),
mop & bucket (mop), broom & dustpan (sweep: dust bunnies swept in), ceiling fan with lamp (spin), kitchen faucet & sink (run: stream & splash),
toothbrush in cup (brush: brush scrubs, foam), hair dryer (blow: air streaks), Korean digital door lock (unlock: keypad lights,
handle turns), video intercom (ring: screen lights, button glows), light switch (flip: rocker and glow), ultrasonic humidifier (mist).
run: python3 a_home2.py [name ...]"""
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
def M_plastic(c, n='HPlastic'): return mat(f'{n}{c:06x}', c, 0, .4, coat=.3)
M_dark = lambda: mat('HomeDark', 0x1e1f24, .2, .4)
M_chrome = lambda: mat('HomeChrome', 0xe4e8ee, 1, .1)
M_white = lambda: M_plastic(0xf4f5f7, 'HWhite')
def puffs(parent, loc, n, D, rise, r, name, cname, spread=.05, t0=0, t1=None):
    t1 = D if t1 is None else t1
    random.seed(len(name) * 7 + n)
    for k in range(n):
        p = node(f'{name}{k}', parent, loc)
        sphere(f'{name}_s{k}', r * random.uniform(.7, 1.2), (0, 0, 0), mat('Steam', 0xffffff, 0, .9, alpha=.35), p, 10, 6)
        s = t0 + (t1 - t0) * k / n; e = s + (t1 - t0) * .9
        dx, dy = random.uniform(-spread, spread), random.uniform(-spread, spread)
        ks = [(0, loc)] if s > 0 else []
        ks += [(s, loc), (min(e, D), (loc[0] + dx + rise[0], loc[1] + dy + rise[1], loc[2] + rise[2]))]
        if e < D: ks += [(e + .01, loc), (D, loc)]
        sc = [(0, (.001,) * 3)] if s > 0 else []
        sc += [(s, (.3,) * 3), (min(e, D), (2.2,) * 3)]
        if e < D: sc += [(e + .01, (.001,) * 3), (D, (.001,) * 3)]
        clip(p, cname, 'location', ks); clip(p, cname, 'scale', sc)

# ------------------------------------------------------------ upright vacuum
def upright_vacuum(rt):
    D = 3.0
    vc = node('vacuum', rt, (0, 0, 0))
    box('uv_head', (.32, .22, .07), (0, -.05, .045), M_plastic(0x6a3ad8, 'HVac'), vc, bev=.025)
    box('uv_bumper', (.33, .02, .03), (0, -.16, .03), M_dark(), vc, bev=.008)
    box('uv_light', (.1, .005, .015), (0, -.171, .055), M_glow('VacLED', 0xbfe8ff, 3), vc, bev=.004)
    for s in (-1, 1):
        w = node(f'uv_wheel{s}', vc, (s * .15, .07, .04))
        cyl(f'uv_wheel_s{s}', .04, .025, (-.0125, 0, 0), M_dark(), w, 20, rot=(0, math.pi / 2, 0))
        clip(w, 'push', 'rotation_euler', cyck(D, [(0, 0, 0), (-6, 0, 0)]))
    br = node('uv_brushroll', vc, (0, -.08, .025))
    cyl('uv_brush_s', .018, .26, (-.13, 0, 0), mat('Bristle', 0xd84f4f, 0, .8), br, 12, rot=(0, math.pi / 2, 0))
    clip(br, 'push', 'rotation_euler', [(0, (0, 0, 0)), (D, (-60, 0, 0))], linear=True)
    bd = node('uv_body', vc, (0, .05, .08), (-.35, 0, 0))
    box('uv_spine', (.12, .1, .62), (0, 0, .36), M_plastic(0x6a3ad8, 'HVac'), bd, bev=.04)
    cyl('uv_bin', .065, .26, (0, -.055, .12), mat('VacBin', 0xb8c4d0, 0, .05, alpha=.5, transm=.6, coat=1), bd, 32)
    random.seed(5)
    for k in range(10): sphere(f'uv_dust{k}', .012, (random.uniform(-.04, .04), -.055 + random.uniform(-.04, .04), .13 + random.uniform(0, .05)), mat('Dust', 0x8a8070, 0, 1), bd, 8, 6)
    cyl('uv_cyclone', .03, .05, (0, -.055, .38), M_chrome(), bd, 16)
    stick('uv_pole', (0, 0, .67), (0, 0, 1.0), .016, M_chrome(), bd, 12)
    tube('uv_handle', [(0, 0, 1.0), (0, .04, 1.08), (0, .02, 1.15), (0, -.03, 1.13)], .02, M_dark(), bd, 10)
    pts = [(.06, .04, .7)] + [(.07 + .02 * math.sin(k), .08 + .01 * k, .65 - .05 * k) for k in range(10)]
    tube('uv_cord', pts, .006, mat('Cord', 0xf0f0f0, 0, .5), bd, 6)
    clip(vc, 'push', 'location', cyck(D, [(0, 0, 0), (0, -.45, 0)]))
    clip(bd, 'push', 'rotation_euler', cyck(D, [(-.35, 0, 0), (-.5, 0, 0)]))
    rest(0)

# ------------------------------------------------------------ iron & board
def iron_board(rt):
    D = 3.0
    bm = mat('BoardCover', 0x5aa8c8, 0, .8)
    prof = [(-.6, 0), (.42, 0), (.5, .04), (.56, .1), (.58, .15), (.56, .2), (.5, .26), (.42, .3), (-.6, .3)]
    board = extrude_shape('ib_top', [(x, z) for x, z in prof], .03, bm, rt)
    board.rotation_euler = (math.pi / 2, 0, 0); board.location = (0, .15, .87)
    for k in range(7): box(f'ib_dot{k}', (.04, .002, .3), (-.5 + k * .15, 0, .886), mat('BoardPattern', 0x3a88a8, 0, .8), rt).rotation_euler = (math.pi / 2, 0, 0)
    for s in (-1, 1): stick(f'ib_leg{s}', (s * .32, -.1, 0), (-s * .25, .05, .855), .012, M_chrome(), rt, 10)
    for s in (-1, 1): stick(f'ib_leg_b{s}', (s * .32, .1, 0), (-s * .25, .25, .855), .012, M_chrome(), rt, 10)
    box('ib_rest', (.1, .16, .01), (-.6, 0, .88), M_chrome(), rt)
    sh = box('ib_shirt', (.36, .26, .006), (-.05, .02, .889), mat('Shirt', 0xf4f4f4, 0, .7), rt, bev=.003)
    box('ib_wrinkle', (.2, .03, .006), (.1, .06, .892), mat('Shirt', 0xf4f4f4, 0, .7), rt, bev=.003).rotation_euler = (0, 0, .4)
    ir = node('iron', rt, (-.2, .05, .89))
    sole = [(-.11, 0), (.07, 0), (.12, .0), (.06, .0)]
    lathe('ir_body', [(.055, 0), (.055, .03), (.04, .05), (0, .055)], (0, 0, 0), M_plastic(0x2a6ad8, 'HIron'), ir, 32)
    ir_body = bpy.data.objects['ir_body']; ir_body.scale = (1.9, 1, 1)
    cyl('ir_sole', .057, .006, (0, 0, 0), M_chrome(), ir, 32).scale = (1.9, 1, 1)
    tube('ir_handle', [(-.08, 0, .04), (-.07, 0, .1), (.06, 0, .1), (.07, 0, .05)], .013, M_plastic(0x2a6ad8, 'HIron'), ir, 10)
    sphere('ir_dial', .012, (.0, -.04, .04), M_glow('IronLED', 0xff8a3a, 3), ir, 10, 6)
    puffs(ir, (.1, 0, .02), 5, D, (.08, 0, .12), .02, 'ir_steam', 'press', .02)
    clip(ir, 'press', 'location', cyck(D, [(-.2, .05, .89), (.15, .05, .89), (.15, .12, .89), (-.2, .1, .89)]))
    rest(.8)

# ------------------------------------------------------------ mop & bucket
def mop_bucket(rt):
    D = 3.0
    lathe('mb_bucket', [(.15, 0), (.18, .32), (.175, .32), (.145, .015), (0, .015)], (0, 0, 0), M_plastic(0xe8c020, 'HBucket'), rt, 48, close_top=False)
    cyl('mb_water', .165, .005, (0, 0, .22), mat('MopWater', 0x7aa8c8, 0, .05, alpha=.6), rt, 40)
    box('mb_wringer', (.2, .12, .08), (0, .1, .33), M_plastic(0x2a2c32, 'HWringer'), rt, bev=.02)
    torus('mb_bail', .18, .005, (0, 0, .32), M_chrome(), rt, 32, 6, rot=(0, math.pi / 2, 0), arc=math.pi)
    puddle = node('mb_puddle', rt, (-.5, -.3, .001))
    cyl('mb_puddle_s', .2, .002, (0, 0, 0), mat('Wet', 0x8ab0c8, .2, .05, alpha=.4, coat=1), puddle, 32).scale = (1.5, 1, 1)
    clip(puddle, 'mop', 'scale', [(0, (1, 1, 1)), (D, (.4, .4, 1))])
    mp = node('mop', rt, (-.5, -.3, 0))
    hd = node('mop_head', mp, (0, 0, .02))
    random.seed(3)
    for k in range(22):
        a = k / 22 * 2 * math.pi
        tube(f'mop_strand{k}', [(0, 0, .1), (math.cos(a) * .06, math.sin(a) * .05, .05), (math.cos(a) * .12 + random.uniform(-.02, .02), math.sin(a) * .09, .005)], .008, mat('MopCotton', 0xe8e4d8, 0, 1), hd, 5)
    cyl('mop_clamp', .03, .05, (0, 0, .09), M_plastic(0x2a6ad8, 'HMopBlue'), hd, 16)
    stick('mop_pole', (0, 0, .14), (0, 0, 1.3), .013, M_chrome(), hd, 10)
    cyl('mop_grip', .016, .1, (0, 0, 1.2), M_plastic(0x2a6ad8, 'HMopBlue'), hd, 12)
    clip(mp, 'mop', 'location', cyck(D, [(-.7, -.3, 0), (-.3, -.25, 0), (-.7, -.4, 0), (-.3, -.35, 0)]))
    clip(hd, 'mop', 'rotation_euler', cyck(D, [(0, .25, 0), (0, -.25, 0), (0, .25, 0), (0, -.25, 0)]))
    rest(0)

# ------------------------------------------------------------ broom & dustpan
def broom_dustpan(rt):
    D = 2.4
    pan = node('dustpan', rt, (0, -.1, 0))
    box('dp_pan', (.28, .25, .006), (0, 0, .003), M_plastic(0x3aa86a, 'HPan'), pan)
    box('dp_back', (.28, .006, .09), (0, .125, .045), M_plastic(0x3aa86a, 'HPan'), pan)
    for s in (-1, 1): box(f'dp_side{s}', (.006, .25, .06), (s * .14, 0, .03), M_plastic(0x3aa86a, 'HPan'), pan)
    stick('dp_handle', (0, .125, .08), (0, .2, .5), .012, M_plastic(0x3aa86a, 'HPan'), pan, 10)
    random.seed(8)
    for k in range(6):
        x0, y0 = random.uniform(-.2, .2), random.uniform(-.75, -.55)
        d = node(f'dust_bunny{k}', rt, (x0, y0, .015))
        sphere(f'dust_bunny_s{k}', .02 + .01 * random.random(), (0, 0, 0), mat('DustBunny', 0x9a9488, 0, 1), d, 10, 6, (1.2, 1, .7))
        clip(d, 'sweep', 'location', [(0, (x0, y0, .015)), (.6 + k * .1, (x0, y0, .015)), (1.3 + k * .05, (x0 * .3, -.15, .012)), (1.6, (x0 * .3, -.08, .012)), (D - .05, (x0 * .3, -.08, .012)), (D, (x0, y0, .015))])
    br = node('broom', rt, (0, -.85, 0))
    hd = node('broom_head', br, (0, 0, 0))
    box('bm_block', (.3, .05, .04), (0, 0, .13), mat('BroomWood', 0xb07a40, 0, .6), hd, bev=.008)
    for k in range(30):
        x = -.14 + k * .0097
        stick(f'bm_bristle{k}', (x, 0, .13), (x * 1.15, -.01 + (k % 3) * .005, 0), .005, mat('Straw', 0xd8b860, 0, .8), hd, 4)
    stick('bm_pole', (0, 0, .15), (0, .3, 1.25), .013, mat('BroomWood', 0xb07a40, 0, .6), hd, 10)
    clip(br, 'sweep', 'location', [(0, (0, -.85, 0)), (.5, (0, -.85, 0)), (1.3, (0, -.4, 0)), (1.6, (0, -.32, 0)), (2.0, (0, -.85, 0)), (D, (0, -.85, 0))])
    clip(hd, 'sweep', 'rotation_euler', [(0, (0, 0, 0)), (.5, (.3, 0, 0)), (1.3, (-.25, 0, 0)), (1.6, (-.25, 0, 0)), (2.0, (.1, 0, 0)), (D, (0, 0, 0))])
    rest(1.0)

# ------------------------------------------------------------ ceiling fan with lamp
def ceiling_fan(rt):
    H = 2.6
    cyl('cf_mount', .09, .015, (0, 0, H - .015), mat('Ceiling', 0xf4f2ee, 0, .9), rt, 32)
    cyl('cf_canopy', .07, .05, (0, 0, H - .05), mat('FanBronze', 0x6a4a2a, .7, .35), rt, 24, r2=.05)
    stick('cf_downrod', (0, 0, H - .05), (0, 0, H - .35), .012, mat('FanBronze', 0x6a4a2a, .7, .35), rt, 10)
    cyl('cf_motor', .11, .1, (0, 0, H - .45), mat('FanBronze', 0x6a4a2a, .7, .35), rt, 32, bev=.02)
    lathe('cf_lamp', [(.08, H - .58), (.1, H - .52), (.07, H - .46), (0, H - .46)], (0, 0, 0), M_glow('FanLamp', 0xfff0c8, 4), rt, 32)
    rot = node('cf_rotor', rt, (0, 0, H - .42))
    for k in range(5):
        a = k * 2 * math.pi / 5
        arm = node(f'cf_arm{k}', rot, (0, 0, 0), (0, 0, a))
        box(f'cf_bracket{k}', (.14, .03, .01), (.14, 0, 0), mat('FanBronze', 0x6a4a2a, .7, .35), arm)
        box(f'cf_blade{k}', (.55, .13, .01), (.48, 0, 0), mat('FanBlade', 0x8a5a30, 0, .5, coat=.4), arm, bev=.004).rotation_euler = (.12, 0, 0)
    clip(rot, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (1.2, (0, 0, -2 * math.pi))], linear=True)
    pc = node('cf_pullchain', rt, (.08, 0, H - .5))
    stick('cf_chain', (0, 0, 0), (0, 0, -.18), .002, M_chrome(), pc, 6)
    sphere('cf_chain_ball', .008, (0, 0, -.19), M_chrome(), pc, 8, 6)
    clip(pc, 'spin', 'rotation_euler', cyck(1.2, [(0, .15, 0), (0, -.15, 0)]))
    rest(.2)

# ------------------------------------------------------------ kitchen faucet & sink
def kitchen_faucet(rt):
    D = 3.0
    box('kf_counter', (1.0, .6, .04), (0, 0, .88), mat('Quartz', 0xe8e6e0, 0, .25, coat=.5), rt)
    box('kf_cabinet', (1.0, .58, .86), (0, .01, .43), mat('CabinetWhite', 0xf8f8f6, 0, .5), rt, bev=.01)
    box('kf_basin_rim', (.56, .4, .005), (0, -.02, .902), M_chrome(), rt)
    shell = lathe('kf_basin', [(.0, .7), (.15, .7), (.2, .72), (.21, .9), (.205, .9), (.195, .725), (.15, .707), (0, .707)], (0, -.02, 0), M_chrome(), rt, 4, False)
    shell.rotation_euler = (0, 0, math.pi / 4); shell.scale = (1.85, 1.3, 1)
    cyl('kf_drain', .03, .004, (0, -.02, .706), mat('Drain', 0x555a60, .9, .3), rt, 20)
    base = (0, .17, .9)
    cyl('kf_base', .03, .04, base, M_chrome(), rt, 24)
    tube('kf_spout', [(0, .17, .92), (0, .17, 1.15), (0, .14, 1.22), (0, .06, 1.22), (0, .0, 1.18), (0, -.02, 1.12)], .016, M_chrome(), rt, 16)
    lv = node('kf_lever', rt, (.04, .17, 1.0))
    stick('kf_lever_s', (0, 0, 0), (.06, 0, .03), .008, M_chrome(), lv, 10)
    clip(lv, 'run', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.5, (0, -.5, 0)), (2.5, (0, -.5, 0)), (2.7, (0, 0, 0)), (D, (0, 0, 0))])
    wm = mat('TapWater', 0xbfe4ff, 0, .02, alpha=.55, transm=.7, coat=1)
    st = node('kf_stream', rt, (0, -.02, 1.115))
    cyl('kf_stream_s', .008, .41, (0, 0, -.41), wm, st, 10, r2=.006)
    clip(st, 'run', 'scale', [(0, (1, 1, .001)), (.5, (1, 1, .001)), (.7, (1, 1, 1)), (2.5, (1, 1, 1)), (2.55, (1, 1, .001)), (D, (1, 1, .001))])
    random.seed(14)
    for k in range(8):
        sp = node(f'kf_splash{k}', rt, (0, -.02, .71))
        sphere(f'kf_splash_s{k}', .008, (0, 0, 0), wm, sp, 8, 6)
        a = k / 8 * 2 * math.pi; ph = (k % 4) * .1
        ks, sc = [], []
        for c in range(6):
            t = .7 + ph + c * .3
            if t + .25 > 2.55: break
            ks += [(t, (0, -.02, .71)), (t + .12, (math.cos(a) * .05, -.02 + math.sin(a) * .05, .76)), (t + .25, (math.cos(a) * .09, -.02 + math.sin(a) * .09, .71))]
        clip(sp, 'run', 'location', [(0, (0, -.02, .71))] + ks + [(D, (0, -.02, .71))])
        clip(sp, 'run', 'scale', [(0, (.001,) * 3), (.69, (.001,) * 3), (.7, (1, 1, 1)), (2.55, (1, 1, 1)), (2.6, (.001,) * 3), (D, (.001,) * 3)])
    box('kf_sponge', (.09, .06, .03), (.38, .15, .915), mat('Sponge', 0xf0d040, 0, .9), rt, bev=.006)
    box('kf_sponge_scrub', (.09, .06, .008), (.38, .15, .934), mat('Scrub', 0x2a8a4a, 0, .9), rt)
    rest(1.5)

# ------------------------------------------------------------ toothbrush & cup
def toothbrush_cup(rt):
    D = 2.0
    lathe('tb_cup', [(.035, 0), (.04, .1), (.037, .1), (.032, .006), (0, .006)], (0, 0, 0), mat('CupCeramic', 0xa8d8e8, 0, .3, coat=.8), rt, 32, close_top=False)
    for k, c in enumerate((0xd84f8a, 0x2aa8d8)):
        b = node(f'tb_rest{k}', rt, (.01 * (k * 2 - 1), 0, .03), (.15 * (k * 2 - 1), .2 * (k * 2 - 1), 0))
        box(f'tb_rest_handle{k}', (.012, .008, .18), (0, 0, .09), M_plastic(c, 'HTB'), b, bev=.004)
        box(f'tb_rest_head{k}', (.012, .02, .025), (0, -.008, .18), M_plastic(c, 'HTB'), b, bev=.004)
        box(f'tb_rest_bristle{k}', (.01, .012, .022), (0, -.022, .18), mat('Bristles', 0xffffff, 0, .8), b)
    tp = node('toothpaste', rt, (.12, 0, .01))
    box('tp_tube', (.04, .14, .02), (0, 0, 0), mat('Toothpaste', 0xf4f4f4, 0, .4, coat=.6), tp, bev=.009)
    box('tp_stripe', (.041, .05, .021), (0, -.02, 0), M_plastic(0xd83a3a, 'HPasteRed'), tp, bev=.009)
    cyl('tp_cap', .012, .02, (0, -.07, 0), M_plastic(0x2a6ad8, 'HCap'), tp, 16, rot=(math.pi / 2, 0, 0))
    br = node('tb_active', rt, (-.15, 0, .25))
    box('tb_handle', (.014, .19, .01), (0, .095, 0), M_plastic(0x5acb7a, 'HTBGreen'), br, bev=.004)
    box('tb_head', (.014, .03, .01), (0, -.01, 0), M_plastic(0x5acb7a, 'HTBGreen'), br, bev=.004)
    box('tb_bristles', (.012, .028, .016), (0, -.01, -.012), mat('Bristles', 0xffffff, 0, .8), br)
    sphere('tb_paste', .01, (0, -.01, -.023), mat('PasteBlob', 0xffffff, 0, .3), br, 10, 6, (1, 1.6, .7))
    random.seed(21)
    for k in range(6):
        f = node(f'tb_foam{k}', br, (0, -.01, -.025))
        sphere(f'tb_foam_s{k}', .006, (0, 0, 0), mat('Foam', 0xffffff, 0, .6), f, 8, 6)
        dx, dy = random.uniform(-.03, .03), random.uniform(-.03, .03)
        t0 = .2 + k * .25
        clip(f, 'brush', 'location', [(0, (0, -.01, -.025)), (t0, (0, -.01, -.025)), (t0 + .4, (dx, -.01 + dy, -.04)), (t0 + .41, (0, -.01, -.025)), (D, (0, -.01, -.025))])
        clip(f, 'brush', 'scale', [(0, (.001,) * 3), (t0, (.5,) * 3), (t0 + .4, (1.3,) * 3), (t0 + .41, (.001,) * 3), (D, (.001,) * 3)])
    clip(br, 'brush', 'location', cyck(D, [(-.15, 0, .25), (-.15, -.015, .25)] * 6))
    clip(br, 'brush', 'rotation_euler', cyck(D, [(0, .4, 0), (0, .25, 0)] * 6))
    rest(.6)

# ------------------------------------------------------------ hair dryer
def hair_dryer(rt):
    D = 1.5
    hd = node('hair_dryer', rt, (0, 0, .25), (0, 0, 0))
    pm = M_plastic(0xe85a8a, 'HDryer')
    lathe('hd_barrel', [(0, -.08), (.05, -.08), (.055, -.06), (.055, .08), (.04, .13), (.035, .15), (0, .15)], (0, 0, 0), pm, hd, 32).rotation_euler = (math.pi / 2, 0, 0)
    cyl('hd_nozzle', .033, .04, (0, -.15, 0), M_dark(), hd, 24, r2=.03, rot=(math.pi / 2, 0, 0))
    cyl('hd_grill', .045, .004, (0, .082, 0), M_dark(), hd, 24, rot=(-math.pi / 2, 0, 0))
    gr = node('hd_fan', hd, (0, .075, 0))
    for k in range(5): box(f'hd_fan_blade{k}', (.07, .004, .012), (0, 0, 0), M_chrome(), gr).rotation_euler = (0, k * math.pi / 5, 0)
    clip(gr, 'blow', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 30, 0))], linear=True)
    box('hd_handle', (.04, .05, .17), (0, .02, -.11), pm, hd, bev=.018).rotation_euler = (.25, 0, 0)
    box('hd_switch', (.012, .004, .03), (0, -.004, -.08), M_dark(), hd, bev=.003).rotation_euler = (.25, 0, 0)
    tube('hd_cord', [(0, .05, -.2), (.02, .1, -.24), (.05, .12, -.25), (.12, .14, -.25)], .005, M_dark(), hd, 6)
    am = M_glow('AirStreak', 0xbfe8ff, .8)
    for k in range(8):
        a = k / 8 * 2 * math.pi
        sk = node(f'hd_air{k}', hd, (math.cos(a) * .015, -.19, math.sin(a) * .015))
        box(f'hd_air_s{k}', (.003, .08, .003), (0, 0, 0), am, sk)
        t0 = (k % 4) * D / 4
        p0 = (math.cos(a) * .015, -.19, math.sin(a) * .015); p1 = (math.cos(a) * .05, -.45, math.sin(a) * .05)
        ks = [(0, p0)] if t0 > 0 else []
        ks += [(t0, p0), (t0 + .5, p1), (t0 + .51, p0)]
        if t0 + .51 < D: ks.append((D, p0))
        clip(sk, 'blow', 'location', [k for k in ks if k[0] <= D])
    clip(hd, 'blow', 'rotation_euler', cyck(D, [(0, 0, .15), (0, 0, -.15)]))
    rest(.3)
hair_dryer.keep_origin = True

# ------------------------------------------------------------ Korean digital door lock on a door
def digital_doorlock(rt):
    D = 3.0
    box('dl_door', (.9, .05, 2.05), (0, 0, 1.025), mat('SteelDoor', 0x3a3e46, .5, .35), rt, bev=.01)
    for k in range(2): box(f'dl_panel{k}', (.7, .005, .8), (0, -.027, .55 + k * .95), mat('SteelDoorPanel', 0x33363d, .5, .4), rt, bev=.01)
    box('dl_frame', (1.02, .08, .06), (0, .0, 2.08), mat('DoorFrame', 0x2a2c30, .3, .5), rt)
    for s in (-1, 1): box(f'dl_jamb{s}', (.06, .08, 2.1), (s * .48, 0, 1.05), mat('DoorFrame', 0x2a2c30, .3, .5), rt)
    x0, z0 = .3, 1.05
    box('dl_unit', (.09, .03, .36), (x0, -.04, z0 + .06), mat('LockBlack', 0x101114, .4, .2, coat=1), rt, bev=.02)
    cover = node('dl_cover', rt, (x0, -.056, z0 + .23))
    box('dl_cover_s', (.08, .006, .16), (0, 0, -.08), mat('LockGlass', 0x0a0a0c, .2, .05, coat=1), cover, bev=.01)
    clip(cover, 'unlock', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.5, (-1.4, 0, 0)), (2.5, (-1.4, 0, 0)), (2.8, (0, 0, 0)), (D, (0, 0, 0))])
    seq = [1, 4, 7, 2]
    for i in range(12):
        r, c = divmod(i, 3)
        lab = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#'][i]
        k = node(f'dl_key{i}', rt, (x0 - .025 + c * .025, -.057, z0 + .21 - r * .035))
        text(f'dl_key_t{i}', lab, .016, (0, -.001, -.006), M_glow('KeyBlue', 0x6ac8ff, 1.5), k, .0005)
        clip(k, 'unlock', 'scale', [(0, (.001,) * 3), (.45, (.001,) * 3), (.55, (1, 1, 1)), (2.5, (1, 1, 1)), (2.6, (.001,) * 3), (D, (.001,) * 3)])
        if i in seq:
            t = .8 + seq.index(i) * .25
            ring = node(f'dl_press{i}', rt, (x0 - .025 + c * .025, -.058, z0 + .21 - r * .035))
            torus(f'dl_press_s{i}', .011, .0015, (0, 0, 0), M_glow('KeyWhite', 0xffffff, 5), ring, 16, 4, rot=(math.pi / 2, 0, 0))
            clip(ring, 'unlock', 'scale', [(0, (.001,) * 3), (t, (.001,) * 3), (t + .02, (1, 1, 1)), (t + .18, (1.5, 1.5, 1.5)), (t + .2, (.001,) * 3), (D, (.001,) * 3)])
    led = node('dl_ok', rt, (x0, -.057, z0 - .03))
    box('dl_ok_s', (.05, .002, .006), (0, 0, 0), M_glow('LockOK', 0x3aff8a, 6), led)
    clip(led, 'unlock', 'scale', [(0, (.001,) * 3), (1.8, (.001,) * 3), (1.85, (1, 1, 1)), (2.6, (1, 1, 1)), (2.65, (.001,) * 3), (D, (.001,) * 3)])
    hd = node('dl_handle', rt, (x0, -.06, z0 - .07))
    box('dl_handle_bar', (.16, .03, .03), (-.07, -.015, 0), mat('LockChrome', 0xc8ccd2, 1, .2), hd, bev=.012)
    cyl('dl_handle_rose', .03, .02, (0, 0, 0), mat('LockChrome', 0xc8ccd2, 1, .2), hd, 24, rot=(math.pi / 2, 0, 0))
    clip(hd, 'unlock', 'rotation_euler', [(0, (0, 0, 0)), (2.0, (0, 0, 0)), (2.2, (0, -.6, 0)), (2.5, (0, -.6, 0)), (2.7, (0, 0, 0)), (D, (0, 0, 0))])
    rest(1.4)

# ------------------------------------------------------------ apartment video intercom (wall unit)
def video_intercom(rt):
    D = 2.0
    box('vi_wall', (.6, .03, .5), (0, .015, .25), mat('WallPaper', 0xece6da, 0, .9), rt)
    box('vi_unit', (.3, .025, .2), (0, -.0125, .25), M_white(), rt, bev=.012)
    box('vi_screen_bezel', (.17, .004, .12), (-.045, -.026, .26), M_dark(), rt, bev=.006)
    scr = node('vi_screen_on', rt, (-.045, -.029, .26))
    box('vi_screen_glow', (.155, .002, .105), (0, 0, 0), M_glow('IntercomScreen', 0x7ab8e8, 1.6), scr)
    box('vi_visitor_head', (.03, .001, .035), (0, -.0015, .01), M_glow('Visitor', 0x2a3a5a, .6), scr, bev=.01)
    box('vi_visitor_body', (.06, .001, .03), (0, -.0015, -.035), M_glow('Visitor', 0x2a3a5a, .6), scr, bev=.01)
    clip(scr, 'ring', 'scale', [(0, (.001,) * 3), (.1, (.001,) * 3), (.15, (1, 1, 1)), (1.9, (1, 1, 1)), (D, (.001,) * 3)])
    for k, (lab, c) in enumerate((('TALK', 0x3aa86a), ('OPEN', 0x2a6ad8), ('END', 0xd83a3a))):
        b = node(f'vi_btn{k}', rt, (.095, -.026, .31 - k * .045))
        box(f'vi_btn_s{k}', (.07, .006, .03), (0, 0, 0), M_plastic(c, 'HVIBtn'), b, bev=.006)
        text(f'vi_btn_t{k}', lab, .012, (0, -.004, -.005), mat('BtnText', 0xffffff, 0, .5), b, .0005)
    gl = node('vi_btn_glow', rt, (.095, -.03, .31))
    box('vi_btn_glow_s', (.074, .002, .034), (0, 0, 0), M_glow('TalkGlow', 0x6aff9a, 4), gl, bev=.006)
    clip(gl, 'ring', 'scale', cyck(D, [(1, 1, 1), (.001,) * 3, (1, 1, 1), (.001,) * 3]))
    for k in range(6): box(f'vi_mic{k}', (.003, .004, .003), (-.1 + k * .01, -.026, .18), M_dark(), rt)
    for k in range(3):
        w = node(f'vi_wave{k}', rt, (.0, -.04, .34))
        torus(f'vi_wave_s{k}', .04, .002, (0, 0, 0), M_glow('RingWave', 0xffe45a, 3), w, 24, 4, rot=(math.pi / 2, 0, 0), arc=math.pi * .5, a0=math.pi * .25)
        t0 = k * D / 3
        off = (.001,) * 3
        if t0 == 0: wk = [(0, (.4,) * 3), (.6, (1.6,) * 3), (.61, off), (D, off)]
        else: wk = [(0, off), (t0, (.4,) * 3), (t0 + .6, (1.6,) * 3), (t0 + .61, off), (D, off)]
        clip(w, 'ring', 'scale', wk)
    rest(.5)

# ------------------------------------------------------------ light switch
def light_switch(rt):
    D = 2.0
    box('ls_wall', (.4, .03, .4), (0, .015, .2), mat('WallPaper', 0xece6da, 0, .9), rt)
    box('ls_plate', (.09, .012, .13), (0, -.006, .2), M_white(), rt, bev=.008)
    for k in range(2):
        rk = node(f'ls_rocker{k}', rt, (-.018 + k * .036, -.014, .2))
        box(f'ls_rocker_s{k}', (.03, .012, .085), (0, 0, 0), M_white(), rk, bev=.006)
        sphere(f'ls_led{k}', .002, (0, -.007, -.03), M_glow('SwitchLED', 0xffa040, 4), rk, 6, 4)
        a = .12
        clip(rk, 'flip', 'rotation_euler', [(0, (a, 0, 0)), (.4 + k * .4, (a, 0, 0)), (.5 + k * .4, (-a, 0, 0)), (D, (-a, 0, 0))] if k == 0 else [(0, (a, 0, 0)), (.8, (a, 0, 0)), (.9, (-a, 0, 0)), (D, (-a, 0, 0))])
    gl = node('ls_glow', rt, (0, -.0125, .2))
    box('ls_glow_s', (.094, .002, .134), (0, 0, 0), M_glow('RoomLight', 0xfff0c8, 1.5), gl, bev=.008)
    clip(gl, 'flip', 'scale', [(0, (.001,) * 3), (.5, (.001,) * 3), (.55, (1, 1, 1)), (D, (1, 1, 1))])
    hand = node('ls_finger', rt, (-.018, -.09, .23))
    cyl('ls_finger_s', .009, .06, (0, 0, 0), mat('Skin', 0xf0c8a8, 0, .5), hand, 12, rot=(-math.pi / 2, 0, 0))
    sphere('ls_finger_tip', .009, (0, -.0, 0), mat('Skin', 0xf0c8a8, 0, .5), hand, 12, 8)
    clip(hand, 'flip', 'location', [(0, (-.018, -.09, .23)), (.4, (-.018, -.025, .23)), (.5, (-.018, -.025, .21)), (.65, (.018, -.06, .23)), (.8, (.018, -.025, .23)), (.9, (.018, -.025, .21)), (1.3, (.05, -.12, .2)), (D, (-.018, -.09, .23))])
    rest(1.2)

# ------------------------------------------------------------ ultrasonic humidifier
def humidifier(rt):
    D = 3.0
    lathe('hm_base', [(.1, 0), (.11, .02), (.105, .1), (0, .1)], (0, 0, 0), M_white(), rt, 48)
    lathe('hm_tank', [(.1, .1), (.105, .25), (.08, .32), (0, .32)], (0, 0, 0), mat('TankClear', 0xbfe0f4, 0, .05, alpha=.45, transm=.7, coat=1), rt, 48)
    cyl('hm_water', .095, .12, (0, 0, .1), mat('HumWater', 0x6ab8e8, 0, .05, alpha=.55, transm=.5), rt, 40, r2=.1)
    cyl('hm_spout', .03, .06, (0, 0, .32), M_white(), rt, 24, r2=.022)
    ring = node('hm_ring', rt, (0, -.104, .05))
    torus('hm_ring_s', .025, .004, (0, 0, 0), M_glow('HumRing', TEAL, 4), ring, 32, 6, rot=(math.pi / 2, 0, 0))
    clip(ring, 'mist', 'scale', cyck(D, [(1, 1, 1), (.85, .85, .85)]))
    random.seed(31)
    for k in range(9):
        p = node(f'hm_mist{k}', rt, (0, 0, .38))
        sphere(f'hm_mist_s{k}', .022, (0, 0, 0), mat('Mist', 0xffffff, 0, .9, alpha=.18), p, 10, 6)
        t0 = k * D / 9; dx, dy = random.uniform(-.06, .06), random.uniform(-.06, .06)
        ks = [(0, (0, 0, .38))] if t0 > 0 else []
        ks += [(t0, (0, 0, .38)), (t0 + 1.6, (dx, dy, .85))]
        sc = [(0, (.001,) * 3)] if t0 > 0 else []
        sc += [(t0, (.4,) * 3), (t0 + 1.6, (1.6,) * 3)]
        if t0 + 1.6 < D: ks += [(t0 + 1.61, (0, 0, .38)), (D, (0, 0, .38))]; sc += [(t0 + 1.61, (.001,) * 3), (D, (.001,) * 3)]
        else: ks[-1] = (D, (dx * (D - t0) / 1.6, dy * (D - t0) / 1.6, .38 + .47 * (D - t0) / 1.6)); sc[-1] = (D, (.4 + 1.2 * (D - t0) / 1.6,) * 3)
        clip(p, 'mist', 'location', ks); clip(p, 'mist', 'scale', sc)
    rest(1.5)

for _f in (upright_vacuum, iron_board, mop_bucket, broom_dustpan, ceiling_fan, kitchen_faucet, toothbrush_cup, digital_doorlock, video_intercom, light_switch, humidifier):
    _f.keep_origin = True

ASSETS = {'ka_upright_vacuum': upright_vacuum, 'ka_iron_board': iron_board, 'ka_mop_bucket': mop_bucket, 'ka_broom_dustpan': broom_dustpan,
          'ka_ceiling_fan': ceiling_fan, 'ka_kitchen_faucet': kitchen_faucet, 'ka_toothbrush_cup': toothbrush_cup, 'ka_hair_dryer': hair_dryer,
          'ka_digital_doorlock': digital_doorlock, 'ka_video_intercom': video_intercom, 'ka_light_switch': light_switch, 'ka_humidifier': humidifier}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
