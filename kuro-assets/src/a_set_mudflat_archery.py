"""Sets: a tidal mudflat at low tide, and a traditional Korean archery range.
ka_set_mudflat: KURO 갯벌 (60 x 40 m): wet grey mud with tidal channels and puddles reflecting the sky, a long wooden
  boardwalk on posts out over the flat, mud sleds, buckets and rakes, crab holes and shells, fishing stakes with
  nets, a small fishing boat stranded on its side, and a low green shore with a hut.  Clips: 'illuminate', 'tide'
  (the water creeps in along the channels), 'gulls' (gulls circle), 'nets' (the nets sway), 'crabs' (crabs scuttle).
ka_set_archery_range: KURO 활터 (20 x 150 m): a hanok archery pavilion with a raised floor and bow racks, a long
  lawn with distance stones, three tall painted targets at the far end with a sheltered marker's hut, a flag post
  and pines along the edges.  Clips: 'illuminate', 'arrow' (an arrow flies to the target), 'flag' (the flag
  waves), 'pines' (the pines sway).
All names fictional.  run: python3 a_set_mudflat_archery.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_platform_board import sign as _sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)

def sign(name, lines, w, h, loc, bg, fg, *a, **k):
    c = lambda v: ((v >> 16) & 255, (v >> 8) & 255, v & 255) if isinstance(v, int) else v
    return _sign(name, lines, w, h, loc, c(bg), c(fg), *a, **k)

def mud_fn(im, d):
    W, H_ = im.size; rr = random.Random(2381); d.rectangle([0, 0, W, H_], fill=(84, 78, 70))
    for k in range(5000):
        x = rr.randint(0, W); y = rr.randint(0, H_); r = rr.randint(1, 5); v = rr.randint(64, 104)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(v, v - 4, v - 10))
    for k in range(400):
        x = rr.randint(0, W); y = rr.randint(0, H_); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(30, 28, 24))
    for k in range(60):
        x = rr.randint(0, W); y = rr.randint(0, H_)
        d.line([(x, y), (x + rr.randint(-40, 40), y + rr.randint(10, 50))], fill=(110, 104, 96), width=2)

def mudflat(rt):
    rr = random.Random(2382)
    uv_box(box('mud', (90, 60, .1), (0, 0, -.05), mat('MDF_Mud', 0xffffff, 0, .35, tex=_tex('mdf_mud.jpg', (512, 512), mud_fn), coat=.25), rt), 4.0)
    wm = mat('MDF_Water', 0x4a6270, .1, .06, coat=.6, alpha=.75)
    tide = node('tide', rt)
    for c in range(3):
        y0 = -18 + c * 14
        for k in range(24):
            x = -42 + k * 3.6; y = y0 + 3 * math.sin(k * .5 + c)
            box(f'ch{c}_{k}', (3.8, 1.4 + .6 * math.sin(k + c), .02), (x, y, .01), wm, tide, rot=(0, 0, .4 * math.cos(k * .5 + c)))
    for k in range(30): sphere(f'puddle{k}', rr.uniform(.5, 1.6), (rr.uniform(-40, 40), rr.uniform(-25, 20), .005), wm, rt, 12, 4, scale=(1.4, 1, .01))
    # boardwalk out from the shore at +y
    bw = node('boardwalk', rt, (-6, 22, 0))
    for k in range(40):
        y = -k * 1.0
        box(f'bw_p{k}', (1.8, .9, .05), (0, y, 1.2), M_walnut(), bw)
        if k % 3 == 0:
            for sx in (-1, 1):
                stick(f'bw_post{k}{sx}', (sx * .85, y, -.3), (sx * .85, y, 2.1), .07, mat('MDF_Post', 0x5a4a36, 0, .9), bw, 6)
    for sx in (-1, 1): stick(f'bw_rail{sx}', (sx * .85, 0, 2.0), (sx * .85, -39, 2.0), .04, M_walnut(), bw, 6)
    sign('bw_sign', ['KURO 갯벌 체험장', '물때를 꼭 확인하세요'], 2.4, .7, (0, .05, 2.6), (240, 232, 210), (40, 70, 110), bw, fs=60, emit=0, res=(700, 200))
    stick('bw_sign_p', (0, 0, 1.2), (0, 0, 2.25), .05, M_walnut(), bw, 6)
    # shore and hut
    uv_box(box('shore', (90, 12, .8), (0, 28, .3), mat('MDF_Grass', 0x6a8a4a, 0, .9), rt), 3.0)
    hut = node('hut', rt, (8, 26, .7))
    box('hut_b', (5, 3.5, 2.6), (0, 0, 1.3), mat('MDF_Hut', 0xe8e0d0, 0, .8), hut)
    lathe('hut_r', [(3.8, 0), (.1, 1.4)], (0, 0, 2.6), mat('MDF_Roof', 0x3a6a9a, 0, .6), hut, 4).rotation_euler = (0, 0, PI / 4)
    sign('hut_sign', ['장화 · 호미 대여'], 2.6, .5, (0, -1.77, 2.0), (232, 224, 208), (150, 40, 30), hut, fs=70, emit=0, res=(600, 120))
    # props on the mud
    for k in range(4):
        sg = node(f'mudsled{k}', rt, (-12 + k * 4.5, 4 + rr.uniform(-2, 2), 0), (0, 0, rr.uniform(-.5, .5)))
        box(f'ms{k}_b', (.6, 1.8, .06), (0, 0, .05), M_walnut(), sg, rot=(.05, 0, 0))
        lathe(f'ms{k}_bucket', [(.0, 0), (.15, 0), (.18, .3)], (0, .4, .08), mat('MDF_Bucket', (0xe8302a, 0x2a6ae8)[k % 2], 0, .5), sg, 14, close_top=False)
        stick(f'ms{k}_rake', (.2, -.5, .1), (.25, .5, .1), .015, M_walnut(), sg, 5)
    for k in range(40): lathe(f'shell{k}', [(.0, 0), (.03, 0), (.0, .015)], (rr.uniform(-20, 20), rr.uniform(-12, 12), 0), mat('MDF_Shell', 0xe8e0d0, 0, .4), rt, 6)
    nets = []
    for k in range(8):
        x = 10 + k * 3; y = -8
        stick(f'stake{k}', (x, y, -.2), (x, y, 2.6), .06, mat('MDF_Post', 0x5a4a36, 0, .9), rt, 6)
        if k < 7:
            ng = node(f'net{k}', rt, (x, y, 2.4))
            box(f'netm{k}', (3.0, .01, 1.8), (1.5, 0, -.9), mat('MDF_Net', 0x3a5a4a, 0, .8, alpha=.35, double=True), ng)
            nets.append(ng)
    boat = node('boat', rt, (20, 8, 0), (0, .5, .6))
    lathe('boat_hull', [(.0, 0), (.9, .2), (1.2, .9)], (0, 0, 0), mat('MDF_Boat', 0x2a7ab8, 0, .5), boat, 14, close_top=False).scale = (1, 3.2, 1)
    box('boat_cab', (1.2, 1.4, 1.0), (0, .8, 1.3), mat('MDF_Cab', 0xf4f4f0, 0, .5), boat)
    box('boat_stripe', (2.45, 7.5, .1), (0, 0, .8), mat('MDF_BoatS', 0xf4f4f0, 0, .5), boat)
    crabs = []
    for k in range(10):
        cg = node(f'crab{k}', rt, (rr.uniform(-15, 15), rr.uniform(-10, 10), 0))
        sphere(f'cb{k}', .05, (0, 0, .03), mat('MDF_Crab', 0x6a3a2a, 0, .5), cg, 8, 6, scale=(1.4, 1, .5))
        for sx in (-1, 1): sphere(f'cbc{k}{sx}', .02, (sx * .06, -.04, .04), mat('MDF_Crab', 0x6a3a2a, 0, .5), cg, 6, 4)
        crabs.append(cg)
    gulls = node('gulls', rt, (0, 0, 9))
    for k in range(5):
        g = node(f'gull{k}', gulls, (8 * math.cos(k * 1.3), 8 * math.sin(k * 1.3), k * .5))
        for sx in (-1, 1): box(f'gl{k}_w{sx}', (.6, .15, .02), (sx * .3, 0, 0), mat('MDF_Gull', 0xf4f4f0, 0, .6), g, rot=(0, sx * .25, 0))
        sphere(f'gl{k}_b', .08, (0, 0, 0), mat('MDF_Gull', 0xf4f4f0, 0, .6), g, 6, 4, scale=(.8, 1.8, .8))
    plane_uv('sea', 300, 40, (0, -55, -.05), mat('MDF_Sea', 0x6a8a9a, .2, .05, coat=1), rt, rot=(-PI / 2, 0, 0))
    lights = node('lights', rt)
    sphere('sun', 3, (-40, -80, 18), glow('MDF_Sun', 0xffd8a0, 4), lights, 10, 6)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(tide, 'tide', 'scale', [(0, (1, 1, 1)), (D_, (1, 1.35, 1))])
    clip(gulls, 'gulls', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 2 * PI))], linear=True)
    for i, ng in enumerate(nets): clip(ng, 'nets', 'rotation_euler', [(t / 10, (.08 * math.sin(t / 10 * 2 + i), 0, 0)) for t in range(61)])
    for i, cg in enumerate(crabs):
        x0, y0, _ = cg.location
        clip(cg, 'crabs', 'location', [(t / 10, (x0 + .3 * math.sin(t / 10 * 3 + i), y0, 0)) for t in range(61)])
    return rt

def target_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(30, 30, 34))
    d.rectangle([W * .1, H_ * .08, W * .9, H_ * .92], fill=(240, 240, 236))
    d.rectangle([W * .25, H_ * .3, W * .75, H_ * .7], fill=(210, 40, 30))
    d.rectangle([W * .1, H_ * .08, W * .9, H_ * .18], fill=(30, 30, 34))
    d.rectangle([W * .1, H_ * .82, W * .9, H_ * .92], fill=(30, 30, 34))

def archery_range(rt):
    rr = random.Random(2383)
    uv_box(box('lawn', (40, 170, .1), (0, 60, -.05), mat('GKG_Lawn', 0x5a8a3a, 0, .85), rt), 4.0)
    pv = node('pavilion', rt, (0, 0, 0))
    box('pv_base', (10, 6, .7), (0, 0, .35), mat('GKG_Stone', 0x9a948a, 0, .85), pv)
    box('pv_floor', (9.6, 5.6, .12), (0, 0, .76), M_walnut(), pv)
    for sx in (-2, -1, 0, 1, 2):
        for sy in (-1, 1): stick(f'pv_col{sx}{sy}', (sx * 2.3, sy * 2.6, .8), (sx * 2.3, sy * 2.6, 3.6), .14, mat('GKG_Col', 0x8a3a26, 0, .6), pv, 10)
    for sy in (-1, 1): box(f'pv_beam{sy}', (10, .3, .4), (0, sy * 2.6, 3.7), mat('GKG_Dancheong', 0x2a7a6a, 0, .6), pv)
    rf = node('pv_roof', pv, (0, 0, 3.9))
    for k in range(8):
        w = 13 - k * 1.4; d_ = 9 - k * 1.0
        box(f'pv_r{k}', (w, d_, .18), (0, 0, .25 * k + .02 * k * k), mat('GKG_Tile', 0x2e2e34, 0, .7), rf)
    for sx in (-1, 1): box(f'pv_eave{sx}', (.4, 9.4, .25), (sx * 6.5, 0, .15), mat('GKG_Tile', 0x2e2e34, 0, .7), rf, rot=(0, sx * .3, 0))
    sign('pv_board', ['KURO정'], 2.0, .6, (0, 2.78, 3.3), (30, 60, 50), (240, 220, 160), pv, rot=(0, 0, PI), fs=120, emit=.1, res=(500, 150))
    for k in range(2):
        br = node(f'bowrack{k}', pv, (-3 + k * 6, -2.2, .82))
        box(f'br{k}_b', (2.0, .2, 1.4), (0, 0, .7), M_walnut(), br)
        for j in range(6):
            bw = node(f'br{k}_bow{j}', br, (-.8 + j * .32, .15, .7))
            torus(f'br{k}_bw{j}', .55, .015, (0, 0, 0), mat('GKG_Bow', 0x3a1a10, 0, .4, coat=.6), bw, 20, 4, rot=(PI / 2, 0, 0), arc=1.4 * PI / 2 * 1.2, a0=PI / 2 - .85 * PI / 2 * 1.2)
            stick(f'br{k}_str{j}', (0, 0, .5), (0, 0, -.5), .002, mat('GKG_String', 0xf0e8d8, 0, .7), bw, 3)
    # distance stones along the lawn (toward +y)
    for k in range(1, 7):
        y = 20 * k + 3
        box(f'dist{k}', (.5, .3, .6), (-8, y, .3), mat('GKG_Stone', 0x9a948a, 0, .85), rt)
        sign(f'dist{k}_t', [f'{20 * k}m'], .45, .2, (-8, y - .16, .45), (154, 148, 138), (40, 40, 40), rt, fs=60, emit=0, res=(200, 90))
    tg = []
    tm = mat('GKG_Target', 0xffffff, 0, .7, tex=_tex('gkg_target.jpg', (400, 500), target_fn))
    for k in range(3):
        t = node(f'target{k}', rt, (-5 + k * 5, 145, 0), (-.2, 0, 0))
        plane_uv(f'tg{k}_face', 2.0, 2.67, (0, 0, 1.6), tm, t)
        box(f'tg{k}_back', (2.1, .2, 2.8), (0, .12, 1.6), M_walnut(), t)
        for sx in (-1, 1): stick(f'tg{k}_leg{sx}', (sx * .9, .3, 0), (sx * .9, .1, 1.0), .05, M_walnut(), t, 6)
        tg.append(t)
    hut = node('marker_hut', rt, (12, 143, 0))
    box('mh_b', (3, 3, 2.5), (0, 0, 1.25), mat('GKG_Hut', 0xd8ccb0, 0, .85), hut)
    box('mh_wall', (3.2, .3, 2.0), (-.0, -1.9, 1.0), mat('GKG_Stone', 0x9a948a, 0, .85), hut)
    lathe('mh_roof', [(2.4, 0), (.1, 1.0)], (0, 0, 2.5), mat('GKG_Tile', 0x2e2e34, 0, .7), hut, 4).rotation_euler = (0, 0, PI / 4)
    fp = node('flagpost', rt, (7, 140, 0))
    stick('fp_pole', (0, 0, 0), (0, 0, 7), .06, M_walnut(), fp, 6)
    flag = node('flag', fp, (0, 0, 6.5))
    box('flag_c', (1.4, .02, .9), (.7, 0, 0), mat('GKG_Flag', 0xd8302a, 0, .7), flag)
    pines = []
    for k in range(64):
        sx = (-1) ** k; x = sx * rr.uniform(12, 19); y = -8 + k * 2.4 + rr.uniform(-1, 1)
        pn = node(f'pine{k}', rt, (x, y, 0))
        h = rr.uniform(7, 11)
        stick(f'pn{k}_t', (0, 0, 0), (rr.uniform(-.8, .8), 0, h), .2, mat('GKG_Bark', 0x6a3a26, 0, .9), pn, 8)
        cr = node(f'pn{k}_c', pn, (0, 0, h * .8))
        for j in range(5): sphere(f'pn{k}_n{j}', rr.uniform(1.0, 1.6), (rr.uniform(-1.5, 1.5), rr.uniform(-1.5, 1.5), rr.uniform(0, 1.8)), mat('GKG_Pine', 0x2a4a26, 0, .85), cr, 8, 6, scale=(1, 1, .5))
        pines.append(cr)
    arrow = node('arrow', rt, (0, 2, 1.7))
    stick('ar_shaft', (0, -.4, 0), (0, .4, 0), .006, mat('GKG_Shaft', 0xc8a868, 0, .6), arrow, 4)
    for k in range(3): box(f'ar_fl{k}', (.002, .1, .03), (0, -.35, 0), mat('GKG_Fletch', 0xf0f0ec, 0, .7), arrow, rot=(0, k * 2 * PI / 3, 0))
    lights = node('lights', rt)
    sphere('sun', 3, (60, 80, 40), glow('GKG_Sun', 0xfff0d8, 3), lights, 10, 6)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    ak = []; rk = []
    for t in range(31):
        u = t / 30; tt = .5 + u * 2.5
        y = 2 + u * 142.8; z = 1.7 + 22 * u * (1 - u) * 1.0 + (1.6 - 1.7) * u
        ak.append((tt, (0, y, z))); slope = 22 * (1 - 2 * u) / 142.8
        rk.append((tt, (math.atan(slope), 0, 0)))
    clip(arrow, 'arrow', 'location', [(0, (0, 2, 1.7))] + ak + [(D_, ak[-1][1])])
    clip(arrow, 'arrow', 'rotation_euler', [(0, rk[0][1])] + rk + [(D_, rk[-1][1])])
    clip(flag, 'flag', 'rotation_euler', [(t / 10, (0, 0, .35 * math.sin(t / 10 * 3))) for t in range(61)])
    for i, cr in enumerate(pines): clip(cr, 'pines', 'rotation_euler', [(t / 10, (.03 * math.sin(t / 10 * 1.1 + i), .02 * math.sin(t / 10 * 1.5 + i), 0)) for t in range(61)])
    return rt

for f in (mudflat, archery_range): f.keep_origin = True
ASSETS = {'ka_set_mudflat': mudflat, 'ka_set_archery_range': archery_range}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
