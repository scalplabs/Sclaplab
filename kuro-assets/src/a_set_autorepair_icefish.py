"""Sets: a neighbourhood auto repair shop, and a frozen-river ice fishing festival.
ka_set_auto_repair: KURO 카센터 (14 x 10 m): two service bays, one with a two-post lift raising a hatchback, a tyre
  rack and tyre changer, a tool chest and pegboard, an air compressor with a hose reel, oil drums, a jack, a parts
  counter, an open roller door to the street with a sign.  Clips: 'illuminate', 'lift' (the lift raises the car),
  'wheel' (a wheel spins on the balancer), 'door' (the roller door rolls up), 'spark' (grinder sparks fly).
ka_set_ice_fishing: KURO 얼음낚시 축제 (40 x 30 m): a snowy frozen river with rows of drilled fishing holes, small stools
  and short rods, tents, a festival arch, banners on poles, a fish-grill stall with smoke, a sled lane, mountains
  behind and falling snow.  Clips: 'illuminate', 'rods' (the rod tips twitch and one pulls up a fish), 'banners'
  (the banners wave), 'smoke' (grill smoke rises), 'snow' (snow falls), 'sled' (a sled slides down the lane).
All names fictional.  run: python3 a_set_autorepair_icefish.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign as _sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)

def sign(name, lines, w, h, loc, bg, fg, *a, **k):
    c = lambda v: ((v >> 16) & 255, (v >> 8) & 255, v & 255) if isinstance(v, int) else v
    return _sign(name, lines, w, h, loc, c(bg), c(fg), *a, **k)

def garage_floor_fn(im, d):
    W, H_ = im.size; rr = random.Random(224); d.rectangle([0, 0, W, H_], fill=(130, 132, 128))
    for k in range(10):
        x = rr.randint(0, W); y = rr.randint(0, H_); r = rr.randint(30, 90)
        d.ellipse([x - r, y - r // 2, x + r, y + r // 2], fill=(rr.randint(105, 120),) * 3)
    for x in range(0, W, 170): d.line([(x, 0), (x, H_)], fill=(100, 100, 98), width=3)

def tyre(name, parent, loc, rot=(0, 0, 0), r=.32, w=.2):
    g = node(name, parent, loc, rot)
    torus(f'{name}_t', r - .07, .09, (0, 0, 0), mat('AR2_Tyre', 0x141414, 0, .8), g, 24, 10, rot=(0, PI / 2, 0))
    cyl(f'{name}_rim', r - .12, w * .8, (-w * .4, 0, 0), mat('AR2_Rim', 0xb8bcc0, .9, .3), g, 18, rot=(0, PI / 2, 0))
    return g

def auto_repair(rt):
    X0, X1, Y0, Y1, H = -7, 7, -5, 5, 4.5
    rr = random.Random(2241)
    uv_box(box('floor', (14, 10, .04), (0, 0, -.02), mat('AR2_Floor', 0xffffff, 0, .5, tex=_tex('ar2_floor2.jpg', (512, 512), garage_floor_fn), coat=.3), rt), 1.0)
    box('street', (40, 20, .04), (0, -15, -.03), mat('AR2_Asph', 0x2a2c30, 0, .7), rt)
    box('ceiling', (14, 10, .04), (0, 0, H + .02), mat('AR2_Ceil', 0x8a9098, .4, .5), rt)
    wm = mat('AR2_Wall', 0xd8dcd8, 0, .7)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), []), ('w_e', (X1, Y0), (X1, Y1), []), ('w_w', (X0, Y0), (X0, Y1), []), ('w_s', (X0, Y0), (X1, Y0), [(.6, 6.6, 0, 3.8), (7.4, 13.4, 0, 3.8)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.2)
    box('stripe', (14, .05, .5), (0, Y1 - .12, .9), mat('AR2_Stripe', 0x2a5ad8, 0, .5), rt)
    sign('ar_sign', ['KURO 카센터', '엔진오일 · 타이어 · 판금'], 5.0, .8, (-3.4, Y0 - .12, 4.1), (20, 60, 150), (250, 250, 250), rt, fs=70, emit=1.2)
    door = node('door', rt, (3.4, Y0 - .02, 3.8))
    for k in range(36): box(f'rd{k}', (6.0, .04, .105), (0, 0, -.05 - k * .105), mat('AR2_Slat', 0xc8ccd0, .6, .4), door)
    box('rd_box', (6.4, .5, .5), (3.4, Y0 - .1, 4.0), mat('AR2_Steel', 0x5a5e64, .6, .4), rt)
    # bay 1: lift + car
    lift = node('lift', rt, (-3.4, .5, 0))
    for sx in (-1, 1): box(f'lf_post{sx}', (.35, .35, 3.6), (sx * 1.6, 0, 1.8), mat('AR2_Lift', 0xd82a2a, .3, .4), lift)
    box('lf_top', (3.6, .2, .2), (0, 0, 3.6), mat('AR2_Lift', 0xd82a2a, .3, .4), lift)
    car = node('car', lift, (0, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'lf_arm{sx}{sy}', (1.0, .1, .08), (sx * 1.1, sy * .9, .45), M_satin(), car, rot=(0, 0, sy * sx * .3))
    body = node('car_body', car, (0, 0, .5), (0, 0, PI / 2))
    cm = mat('AR2_Car', 0x2a7a9a, .5, .25, coat=1)
    rbox('cb_body', (1.7, 3.9, .7), (0, 0, .4), cm, body, .2)
    rbox('cb_cab', (1.5, 2.0, .55), (0, .4, .95), mat('AR2_CarG', 0x1a2430, .3, .05, coat=1), body, .18)
    box('cb_under', (1.6, 3.6, .05), (0, 0, .05), M_blackmatte(), body)
    for sx in (-1, 1):
        for sy in (-1, 1): tyre(f'cb_wh{sx}{sy}', body, (sx * .8, sy * 1.25, .3), r=.3)
    # bay 2: tyre changer + balancer
    tc = node('changer', rt, (2.0, 1.5, 0))
    rbox('tc_base', (.8, .8, .9), (0, 0, .45), mat('AR2_Machine', 0xd82a2a, .3, .4), tc, .04)
    cyl('tc_plate', .35, .05, (0, 0, .9), M_satin(), tc, 20)
    tyre('tc_tyre', tc, (0, 0, 1.05), rot=(0, PI / 2, 0))
    stick('tc_arm', (.3, .3, .9), (.3, .3, 1.8), .05, M_satin(), tc, 8)
    bal = node('balancer', rt, (4.0, 1.5, 0))
    rbox('bl_base', (.8, .6, .9), (0, 0, .45), mat('AR2_Machine2', 0x2a5ad8, .3, .4), bal, .04)
    stick('bl_shaft', (-.4, 0, .95), (-.7, 0, .95), .03, M_chrome(), bal, 8)
    wh = tyre('bl_wheel', bal, (-.75, 0, .95), r=.3)
    box('bl_screen', (.3, .04, .2), (0, -.31, 1.1), mat('AR2_Scr', 0x0a0a10, 0, .2, emit=0x40e080, emit_s=1.5), bal)
    # tyre rack
    for r in range(3):
        for c in range(6): tyre(f'rack_t{r}{c}', rt, (X1 - .5, -2.5 + c * .75, .45 + r * .75), rot=(0, 0, PI / 2), r=.33)
    for z in (.1, .85, 1.6): box(f'rack_b{z}', (.6, 5.0, .04), (X1 - .5, -.6, z), M_satin(), rt)
    # tools
    tch = node('toolchest', rt, (-1.0, Y1 - .5, 0))
    rbox('tch_b', (1.4, .6, 1.0), (0, 0, .5), mat('AR2_Chest', 0xd82a2a, .3, .3, coat=.6), tch, .03)
    for k in range(6): box(f'tch_d{k}', (1.3, .02, .12), (0, -.31, .15 + k * .14), mat('AR2_Drawer', 0xc81e1e, .3, .3), tch)
    box('pegboard', (2.4, .04, 1.2), (-1.0, Y1 - .12, 1.9), mat('AR2_Peg', 0xc8a878, 0, .7), rt)
    for k in range(12): box(f'tool{k}', (.04, .02, rr.uniform(.2, .4)), (-2.0 + k * .18, Y1 - .15, 1.9 + rr.uniform(-.3, .3)), M_chrome() if k % 2 else M_blackmatte(), rt)
    cp = node('compressor', rt, (-6.2, 3.8, 0))
    cyl('cp_tank', .35, 1.2, (-.6, 0, .4), mat('AR2_Machine', 0xd82a2a, .3, .4), cp, 18, rot=(0, PI / 2, 0))
    box('cp_motor', (.4, .35, .3), (0, 0, .85), M_blackmatte(), cp)
    torus('cp_reel', .25, .06, (.2, .3, 1.4), mat('AR2_Hose', 0xf0c020, 0, .5), cp, 18, 6, rot=(PI / 2, 0, 0))
    for k in range(4): cyl(f'drum{k}', .3, .9, (-6.3 + (k % 2) * .65, 2.2 + (k // 2) * .65, 0), mat(f'AR2_Drum{k % 2}', (0x2a5ad8, 0x2a8a3a)[k % 2], .4, .4), rt, 18)
    jack = node('jack', rt, (-.6, -1.8, 0))
    box('jk_body', (.35, 1.0, .18), (0, 0, .12), mat('AR2_Machine', 0xd82a2a, .3, .4), jack)
    stick('jk_handle', (0, .5, .15), (0, 1.3, .7), .02, M_satin(), jack, 6)
    ct = node('counter', rt, (-5.5, -3.2, 0))
    box('ct_b', (2.4, .7, 1.0), (0, 0, .5), mat('AR2_Counter', 0x5a5e64, .4, .4), ct)
    box('ct_top', (2.5, .8, .05), (0, 0, 1.02), M_walnut(), ct)
    box('ct_pc', (.45, .04, .3), (.4, .1, 1.25), M_blackgloss(), ct)
    for k in range(4): box(f'ct_box{k}', (.3, .25, .2), (-.7 + k * .3, -.1, 1.15), mat('AR2_Box', 0xc8a060, 0, .7), ct)
    spark = node('spark', rt, (2.0, -1.6, .9))
    sparks = []
    for k in range(30):
        s_ = node(f'sp{k}', spark, (0, 0, 0)); sphere(f'sp{k}_s', .008, (0, 0, 0), glow('AR2_Spark', 0xffb040, 60), s_, 4, 3); sparks.append(s_)
    lights = node('lights', rt)
    for r in range(2):
        for c in range(3): box(f'fl{r}{c}', (1.6, .2, .05), (-4 + c * 4, -2 + r * 4, H - .05), glow('AR2_FL', 0xf4f8ff, 12), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(car, 'lift', 'location', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (4.0, (0, 0, 1.4)), (D_, (0, 0, 1.4))])
    clip(wh, 'wheel', 'rotation_euler', [(0, (0, 0, 0)), (D_, (60, 0, 0))], linear=True)
    clip(door, 'door', 'scale', [(0, (1, 1, 1)), (.5, (1, 1, 1)), (3.0, (1, 1, .05)), (D_, (1, 1, .05))])
    for i, s_ in enumerate(sparks):
        a = rr.uniform(-.8, .8); v = rr.uniform(1.0, 2.5); t0 = (i % 10) * .1
        kk = []
        for c_ in range(6):
            base = c_ * 1.0 + t0
            kk += [(base, (0, 0, 0)), (base + .5, (v * .5 * math.sin(a), -v * .5 * math.cos(a), -.45))]
        kk = sorted(kk, key=lambda x: x[0])
        clip(s_, 'spark', 'location', kk, linear=True)
    return rt

def ice_fn(im, d):
    W, H_ = im.size; rr = random.Random(2242); d.rectangle([0, 0, W, H_], fill=(214, 228, 236))
    for k in range(600):
        x = rr.randint(0, W); y = rr.randint(0, H_)
        d.line([(x, y), (x + rr.randint(-40, 40), y + rr.randint(-40, 40))], fill=rr.choice([(196, 214, 226), (230, 240, 246), (180, 200, 214)]), width=1)

def ice_fishing(rt):
    rr = random.Random(2243)
    uv_box(box('ice', (60, 40, .3), (0, 0, -.15), mat('IF_Ice', 0xffffff, .1, .2, tex=_tex('if_ice.jpg', (512, 512), ice_fn), coat=.6), rt), 4.0)
    box('bank_n', (80, 10, 2), (0, 24, .5), mat('IF_Snow', 0xf4f8fc, 0, .7), rt)
    for k in range(6):
        lathe(f'mtn{k}', [(.0, 30), (18, 0)], (-50 + k * 20, 60 + (k % 2) * 10, 0), mat(f'IF_Mtn{k % 2}', (0x8a9aaa, 0x7a8a9a)[k % 2], 0, .8), rt, 12)
        lathe(f'mtn{k}_cap', [(.0, 30.2), (7, 18)], (-50 + k * 20, 60 + (k % 2) * 10, 0), mat('IF_Snow', 0xf4f8fc, 0, .7), rt, 12)
    rods = []; fishg = None
    for r in range(5):
        for c in range(8):
            x = -10 + c * 2.6 + (r % 2) * 1.3; y = -6 + r * 2.4
            cyl(f'hole{r}{c}', .14, .02, (x, y, .001), mat('IF_Hole', 0x1a2a3a, .3, .05, coat=1), rt, 16)
            torus(f'hole{r}{c}_r', .15, .02, (x, y, .005), mat('IF_Ice2', 0xe8f0f8, 0, .3), rt, 16, 4)
            if (r + c) % 3 == 0:
                cyl(f'stool{r}{c}', .14, .3, (x - .5, y - .3, 0), mat(f'IF_Stool{(r + c) % 2}', (0x2a6ad8, 0xd82a2a)[(r + c) % 2], 0, .5), rt, 12)
            rg = node(f'rod{r}{c}', rt, (x - .3, y - .15, .25), (0, -.9, math.atan2(.15, .3)))
            stick(f'rod{r}{c}_s', (0, 0, 0), (0, 0, .55), .008, mat('IF_Rod', 0xd82a2a, .3, .4), rg, 4)
            stick(f'rod{r}{c}_line', (0, 0, .55), (.3, 0, .1), .0015, mat('IF_Line', 0xf4f4f4, 0, .5), rg, 3)
            rods.append(rg)
            if r == 2 and c == 3:
                fishg = node('catch', rt, (x, y, -.3)); sphere('catch_f', .12, (0, 0, 0), mat('IF_Fish', 0xa8b0b8, .6, .25, coat=.8), fishg, 12, 8, scale=(.4, 1, .3))
    for k in range(6):
        tn = node(f'tent{k}', rt, (-14 + k * 5.5, 6.5 + (k % 2) * 1.5, 0))
        lathe(f'tn{k}_b', [(1.2, 0), (.0, 1.6)], (0, 0, 0), mat(f'IF_Tent{k % 3}', (0x2a8ad8, 0xf0a020, 0x3aa85a)[k % 3], 0, .6), tn, 6)
    arch = node('arch', rt, (0, -12, 0))
    for sx in (-1, 1): stick(f'ar_post{sx}', (sx * 5, 0, 0), (sx * 5, 0, 5), .25, mat('IF_Arch', 0x2a5ad8, .2, .5), arch, 10)
    box('ar_beam', (11, .5, 1.4), (0, 0, 5.4), mat('IF_Arch', 0x2a5ad8, .2, .5), arch)
    sign('ar_sign', ['제12회 KURO 얼음낚시 축제'], 10, 1.1, (0, -.27, 5.4), (30, 80, 200), (255, 255, 255), arch, fs=90, emit=1.0, res=(1400, 150))
    banners = []
    for k in range(10):
        x = -18 + k * 4
        stick(f'bn_pole{k}', (x, -9, 0), (x, -9, 4.5), .04, M_satin(), rt, 6)
        bg = node(f'banner{k}', rt, (x, -9, 4.3))
        box(f'bn{k}_c', (.02, .6, 1.6), (0, .32, -.85), mat(f'IF_Ban{k % 3}', (0xd82a2a, 0xf0c020, 0x2a8ad8)[k % 3], 0, .6, double=True), bg)
        banners.append(bg)
    gs = node('grill', rt, (12, -8, 0))
    box('gs_tent', (3.0, 2.4, .06), (0, 0, 2.6), mat('IF_Tent0', 0xd82a2a, 0, .6), gs)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'gs_p{sx}{sy}', (sx * 1.4, sy * 1.1, 0), (sx * 1.4, sy * 1.1, 2.6), .04, M_satin(), gs, 6)
    box('gs_grill', (2.0, .7, .9), (0, -.5, .45), mat('IF_Grill', 0x3a3e44, .5, .4), gs)
    box('gs_coal', (1.9, .6, .02), (0, -.5, .91), glow('IF_Coal', 0xff5010, 6), gs)
    for k in range(10):
        stick(f'gs_skewer{k}', (-.85 + k * .19, -.85, .95), (-.85 + k * .19, -.15, .95), .006, M_walnut(), gs, 3)
        sphere(f'gs_fish{k}', .07, (-.85 + k * .19, -.5, .97), mat('IF_GFish', 0x8a6a3a, .2, .5), gs, 8, 6, scale=(.4, 1.4, .3))
    sign('gs_sign', ['송어구이 5,000'], 1.8, .4, (0, -1.22, 2.35), (250, 240, 220), (200, 40, 30), gs, fs=80, emit=.8, res=(600, 130))
    smoke = node('smoke', gs, (0, -.5, 1.0))
    for k in range(10): sphere(f'smk{k}', .15 + k * .03, (rr.uniform(-.6, .6), rr.uniform(-.2, .2), k * .25), mat('IF_Smoke', 0xd8d8d8, 0, .9, alpha=.04), smoke, 8, 6)
    box('sled_lane', (2.5, 16, .05), (-17, 2, .03), mat('IF_SledLane', 0xf8fcff, 0, .3), rt)
    for sx in (-1, 1):
        for k in range(8): stick(f'lane_post{sx}{k}', (-17 + sx * 1.3, -6 + k * 2.2, 0), (-17 + sx * 1.3, -6 + k * 2.2, .8), .03, mat('IF_Post', 0xd82a2a, 0, .5), rt, 4)
    sled = node('sled', rt, (-17, 9, .05))
    rbox('sl_body', (.7, 1.2, .2), (0, 0, .15), mat('IF_Sled', 0xd82a2a, .2, .4, coat=.6), sled, .08)
    snow = node('snow', rt)
    for k in range(500): sphere(f'flake{k}', .015, (rr.uniform(-20, 20), rr.uniform(-14, 14), rr.uniform(0, 16)), mat('IF_Flake', 0xffffff, 0, .5), snow, 4, 3)
    lights = node('lights', rt)
    for k in range(8): sphere(f'lan{k}', .2, (-14 + k * 4, -9, 4.6), glow('IF_Lan', 0xffa040, 14), lights, 8, 6, scale=(1, 1, 1.3))
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, rg in enumerate(rods):
        rx, ry, rz = rg.rotation_euler
        clip(rg, 'rods', 'rotation_euler', [(t / 10, (rx, ry + .06 * math.sin(t * 1.7 + i) * (1 if (t + i) % 9 < 3 else .2), rz)) for t in range(61)])
    x, y, z = fishg.location
    clip(fishg, 'rods', 'location', [(0, (x, y, -.3)), (2.0, (x, y, -.3)), (3.0, (x - .2, y, .9)), (D_, (x - .25, y - .1, 1.0))])
    clip(fishg, 'rods', 'rotation_euler', [(t / 10, (.5 * math.sin(t * 2.5) if t > 25 else 0, 0, 0)) for t in range(61)])
    for i, bg in enumerate(banners): clip(bg, 'banners', 'rotation_euler', [(t / 10, (.12 * math.sin(t / 10 * 2.2 + i), 0, .25 * math.sin(t / 10 * 1.6 + i))) for t in range(61)])
    clip(smoke, 'smoke', 'location', [(0, (0, -.5, 1.0)), (D_, (.4, -.3, 1.8))], linear=True)
    clip(snow, 'snow', 'location', [(t / 10, (.3 * math.sin(t / 10), 0, -8 * t / 60)) for t in range(61)], linear=True)
    clip(sled, 'sled', 'location', [(0, (-17, 9, .05)), (.5, (-17, 9, .05)), (3.5, (-17, -6, .05)), (D_, (-17, -7, .05))])
    return rt

for f in (auto_repair, ice_fishing): f.keep_origin = True
ASSETS = {'ka_set_auto_repair': auto_repair, 'ka_set_ice_fishing': ice_fishing}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
