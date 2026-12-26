"""Sets: a hotel rooftop infinity pool at night and a ski lodge lounge.
ka_set_infinity_pool: THE KURO 루프탑 인피니티풀 (24 x 14 m roof deck): a glowing pool whose far edge spills over the
  city skyline, underwater lights, a teak deck, loungers with towels, two curtained cabanas, a glass balustrade, a
  bar counter with stools and bottles, palm planters and string lights.  Clips: 'illuminate', 'ripple' (the pool
  surface ripples), 'curtains' (the cabana curtains billow), 'city' (city lights twinkle).
ka_set_ski_lodge: KURO 스키 로지 라운지 (12 x 9 m): a timber A-frame with a stone fireplace and a fire, a big window on
  the snowy slope, leather sofas and plaid blankets, a coffee table with mugs, ski and board racks, a boot dryer
  bench, antler-free timber chandeliers, a hot cocoa counter and snowfall outside.  Clips: 'illuminate', 'fire'
  (the fire flickers), 'snow' (snow falls outside), 'steam' (steam rises from the mugs).
All names fictional.  run: python3 a_set_pool_skilodge.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def skyline_fn(k):
    def fn(im, d):
        W, H_ = im.size; rr = random.Random(2000)
        for y in range(H_): t = y / H_; d.line([(0, y), (W, y)], fill=(int(10 + 30 * t), int(12 + 26 * t), int(36 + 40 * t)))
        base = int(H_ * .8); rk = random.Random(2000 + k)
        for _ in range(170):
            w = rr.randint(16, 70); h = rr.randint(40, 330); x = rr.randint(0, W)
            d.rectangle([x, base - h, x + w, base], fill=(16, 18, 30))
            for yy in range(base - h + 6, base - 4, 9):
                for xx in range(x + 4, x + w - 4, 8):
                    if rk.random() < .33: d.rectangle([xx, yy, xx + 3, yy + 4], fill=rk.choice([(255, 220, 150), (240, 240, 255), (255, 196, 120)]))
        for _ in range(5):
            x = rr.randint(0, W); d.rectangle([x, base - 420, x + 60, base], fill=(22, 24, 38)); d.rectangle([x + 26, base - 450, x + 34, base - 420], fill=(255, 60, 60))
        d.rectangle([0, base, W, H_], fill=(8, 10, 18))
    return fn

def infinity_pool(rt):
    rr = random.Random(200)
    deck = mat('IP_Teak', 0xffffff, 0, .55, tex='wood_pine_col.jpg', coat=.3)
    uv_box(box('deck', (24, 8.2, .3), (0, -2.9, -.15), deck, rt), 1.0)
    for sx in (-1, 1): uv_box(box(f'deck_side{sx}', (3.8, 5.8, .3), (sx * 10.1, 4.1, -.15), deck, rt), 1.0)
    # pool basin (edges) + water
    box('pool_floor', (16, 5, .05), (0, 4.0, -1.3), mat('IP_Tile', 0xffffff, 0, .2, tex=_tex('ip_tile.jpg', (512, 512), tile_tex((40, 110, 160), (30, 90, 140), 10))), rt)
    for x, w in ((-8.1, .2), (8.1, .2)): box(f'pool_side{x}', (w, 5, 1.3), (x, 4.0, -.65), mat('IP_Tile', 0xffffff, 0, .2), rt)
    box('pool_near', (16.4, .2, 1.3), (0, 1.4, -.65), mat('IP_Tile', 0xffffff, 0, .2), rt)
    box('weir', (16.4, .15, 1.25), (0, 6.6, -.68), mat('IP_Weir', 0x1a3a4a, .2, .2), rt)
    box('coping', (16.6, .3, .05), (0, 1.3, .02), mat('IP_Stone', 0xd8d0c0, 0, .5), rt)
    for k in range(6): box(f'uwl{k}', (.3, .04, .15), (-6.5 + k * 2.6, 1.52, -.6), glow('IP_UWL', 0x40d8ff, 30), rt)
    water = node('water', rt, (0, 4.0, -.03))
    box('water_s', (16, 5.2, .04), (0, 0, 0), mat('IP_Water', 0x2aa8d8, 0, .03, alpha=.55, transm=.7, ntex='water_nrm.jpg', nstr=.4, coat=1), water)
    box('water_glow', (16, 5, .02), (0, 0, -.6), glow('IP_WaterG', 0x20a0e0, 2.0), water)
    box('spill', (16.2, .02, .6), (0, 6.7, -.35), mat('IP_Spill', 0x2a98c8, 0, .05, alpha=.4), rt)
    box('deck_back_gap', (24, 7, .3), (0, 10.5, -1.5), mat('IP_Lower', 0x1a1e24, .2, .5), rt)
    city = node('city', rt)
    cities = [plane_uv(f'skyline{k}', 900, 180, (0, 400, 40), mat(f'IP_Sky{k}', 0xffffff, 0, .8, tex=_tex(f'ip_sky{k}.jpg', (2400, 640), skyline_fn(k)), emit=0xffffff, emit_s=1.0, emit_tex=True), city, rot=(0, 0, PI)) for k in range(2)]
    # glass balustrade sides
    for sx in (-1, 1):
        box(f'glass{sx}', (.03, 14, 1.1), (sx * 12, 0, .55), mat('IP_Glass', 0xd8eef8, 0, .02, alpha=.12, transm=.6), rt)
        stick(f'gtop{sx}', (sx * 12, -7, 1.1), (sx * 12, 7, 1.1), .025, M_satin(), rt, 6)
    box('glass_front', (24, .03, 1.1), (0, -7, .55), mat('IP_Glass', 0xd8eef8, 0, .02, alpha=.12, transm=.6), rt)
    # loungers
    for k in range(5):
        x = -6 + k * 3
        lg = node(f'lounger{k}', rt, (x, -.3, 0), (0, 0, PI / 2))
        rbox(f'lg{k}_frame', (1.9, .7, .25), (0, 0, .25), mat('IP_Lounger', 0xf4f0e8, 0, .5), lg, .05)
        rbox(f'lg{k}_back', (.7, .7, .1), (-.8, 0, .55), mat('IP_Lounger', 0xf4f0e8, 0, .5), lg, .04, rot=(0, -.8, 0))
        rbox(f'lg{k}_towel', (1.1, .5, .03), (.2, 0, .39), mat(f'IP_Towel{k % 2}', (0x2a5aa8, 0xf4f4f0)[k % 2], 0, .9), lg, .01)
        cyl(f'lg{k}_tbl', .2, .45, (0, -.7, 0), mat('IP_Side', 0x3a3a3a, .3, .4), lg, 16)
        cyl(f'lg{k}_glass', .04, .14, (0, -.7, .45), mat('IP_Cock', 0xf08a50, 0, .05, alpha=.6), lg, 12)
    # cabanas
    curt = []
    for q, x in enumerate((-9.5, 9.5)):
        cg = node(f'cabana{q}', rt, (x, -3.5, 0))
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'cb{q}_p{sx}{sy}', (sx * 1.3, sy * 1.3, 0), (sx * 1.3, sy * 1.3, 2.6), .05, mat('IP_Post', 0xe8e0d0, 0, .5), cg, 8)
        box(f'cb{q}_roof', (2.8, 2.8, .1), (0, 0, 2.65), mat('IP_Canopy', 0xf4f0e8, 0, .7), cg)
        rbox(f'cb{q}_bed', (2.2, 2.2, .45), (0, 0, .23), mat('IP_Cush', 0xf4f0e8, 0, .8), cg, .08)
        for k in range(3): rbox(f'cb{q}_pil{k}', (.5, .2, .4), (-.6 + k * .6, .95, .6), mat(f'IP_Pil{k}', (0x2a5aa8, 0xe8c080, 0xf4f4f0)[k], 0, .8), cg, .08)
        for sx in (-1, 1):
            cn = node(f'cb{q}_cur{sx}', cg, (sx * 1.3, -1.3, 2.6))
            box(f'cb{q}_cur{sx}_p', (.6, .02, 2.5), (-sx * .3, 0, -1.25), mat('IP_Curtain', 0xf8f6f0, 0, .8, alpha=.7, double=True), cn)
            curt.append((cn, sx))
    # bar
    bar = node('bar', rt, (0, -5.6, 0))
    rbox('bar_c', (5.0, .7, 1.1), (0, 0, .55), mat('IP_Bar', 0x2a2420, .2, .2, coat=1), bar, .03)
    box('bar_led', (5.0, .02, .05), (0, -.36, .9), glow('IP_BarLED', 0xffb060, 8), bar)
    box('bar_top', (5.1, .8, .05), (0, 0, 1.12), mat('IP_Stone', 0xd8d0c0, 0, .3, coat=.6), bar)
    for k in range(5):
        sg = node(f'stool{k}', bar, (-2 + k, -.8, 0))
        cyl(f'st{k}_seat', .2, .06, (0, 0, .75), mat('IP_Stool', 0xf4f0e8, 0, .5), sg, 16)
        stick(f'st{k}_leg', (0, 0, 0), (0, 0, .75), .025, M_chrome(), sg, 6)
        cyl(f'st{k}_foot', .18, .02, (0, 0, 0), M_chrome(), sg, 16)
    for k in range(10): cyl(f'bottle{k}', .04, .3, (-2.2 + k * .48, .2, 1.15), mat(f'IP_Bot{k % 4}', (0x3a8a4a, 0xc89a40, 0xf4f4f0, 0x6a2a2a)[k % 4], .1, .05, alpha=.8), bar, 12)
    for q, (x, y) in enumerate(((-11, 6), (11, 6), (-11, -6), (11, -6))):
        cyl(f'planter{q}', .5, .8, (x, y, 0), mat('IP_Planter', 0x3a3a3a, .2, .5), rt, 20)
        stick(f'palm{q}', (x, y, .8), (x + .2, y, 3.5), .08, mat('IP_Palm', 0x6a5a3a, 0, .8), rt, 8)
        for k in range(7):
            a = k * 2 * PI / 7
            box(f'palm{q}_l{k}', (1.4, .25, .02), (x + .2 + .65 * math.cos(a), y + .65 * math.sin(a), 3.3), mat('IP_Leaf', 0x2a6a3a, 0, .6), rt, rot=(0, .4, a))
    lights = node('lights', rt)
    for k in range(24):
        t = k / 23; x = -11 + t * 22
        sphere(f'bulb{k}', .06, (x, -2.0, 2.6 - .5 * math.sin(PI * t)), glow('IP_Bulb', 0xffd890, 25), lights, 8, 6)
    stick('sl_wire', (-11, -2.0, 2.6), (11, -2.0, 2.6), .005, M_blackmatte(), rt, 4)
    for sx in (-1, 1): stick(f'sl_post{sx}', (sx * 11, -2.0, 0), (sx * 11, -2.0, 2.7), .04, M_blackmatte(), rt, 6)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(water, 'ripple', 'location', [(i / 10, (.05 * math.sin(i / 10 * 3), 4.0 + .05 * math.cos(i / 10 * 2.4), -.03 + .008 * math.sin(i / 10 * 5))) for i in range(61)])
    for cn, sx in curt: clip(cn, 'curtains', 'rotation_euler', [(i / 10, (.15 + .12 * math.sin(i / 10 * 2.2 + sx), 0, 0)) for i in range(61)])
    cities[1].scale = OFF
    ka = []; kb = []
    for i in range(13):
        t = i / 2; on = i % 2 == 0
        ka += [(t, (1, 1, 1) if on else OFF)]; kb += [(t, OFF if on else (1, 1, 1))]
    clip(cities[0], 'city', 'scale', ka); clip(cities[1], 'city', 'scale', kb)
    return rt

def ski_lodge(rt):
    X0, X1, Y0, Y1 = -6, 6, -4.5, 4.5
    rr = random.Random(2002)
    wood = mat('SL_Wood', 0xffffff, 0, .6, tex='wood_pine_col.jpg', coat=.3)
    uv_box(box('floor', (12, 9, .04), (0, 0, -.02), mat('SL_Floor', 0xffffff, 0, .5, tex='wood_pine_col.jpg', coat=.5), rt), 1.2)
    box('rug', (4.2, 3.0, .015), (0, -.4, .008), mat('SL_Rug', 0xa8402a, 0, .9, tex=_tex('sl_rug.jpg', (512, 512), tile_tex((168, 64, 42), (220, 190, 150), 4))), rt)
    # A-frame roof (ridge along y)
    for sx in (-1, 1):
        r = box(f'slope{sx}', (8.6, 9.2, .2), (sx * 3.05, 0, 3.15), wood, rt, rot=(0, sx * .72, 0)); uv_box(r, 1.2)
    for k in range(5):
        y = -4 + k * 2
        box(f'tie{k}', (11, .2, .25), (0, y, 3.0), mat('SL_Beam', 0x6a4a2e, 0, .6), rt)
        for sx in (-1, 1): box(f'raf{k}{sx}', (8.4, .2, .25), (sx * 2.95, y, 3.05), mat('SL_Beam', 0x6a4a2e, 0, .6), rt, rot=(0, sx * .72, 0))
    # end walls (back = window, front = fireplace)
    box('back_frame_l', (.2, .2, 6), (-2, Y1, 3), mat('SL_Beam', 0x6a4a2e, 0, .6), rt)
    box('back_frame_r', (.2, .2, 6), (2, Y1, 3), mat('SL_Beam', 0x6a4a2e, 0, .6), rt)
    box('window', (11, .04, 6.5), (0, Y1 + .05, 2.6), mat('SL_Glass', 0xe8f4fa, 0, .02, alpha=.12, transm=.7), rt)
    box('slope_out', (60, 40, .1), (0, Y1 + 20, -4), mat('SL_Snow', 0xf4f8fc, 0, .6), rt, rot=(-.25, 0, 0))
    for k in range(20):
        x = rr.uniform(-25, 25); y = Y1 + rr.uniform(6, 30); z = -4 + (y - Y1) * .26 - 1.5
        cyl(f'pine{k}', 1.0, 4.5, (x, y, z), mat('SL_Pine', 0x1e4a2e, 0, .8), rt, 10, r2=.02)
    box('sky_out', (80, .1, 30), (0, Y1 + 40, 8), glow('SL_Sky', 0xc8d8ea, 1.2), rt)
    uv_box(box('front_wall', (12, .2, 6), (0, Y0, 3), mat('SL_Log', 0xffffff, 0, .7, tex='wood_pine_col.jpg'), rt), 1.0)
    stone = mat('SL_Stone', 0xffffff, 0, .9, tex=_tex('sl_stone.jpg', (512, 512), tile_tex((128, 120, 110), (90, 84, 78), 5)))
    uv_box(box('chimney', (2.4, .8, 6), (0, Y0 + .5, 3), stone, rt), 1.0)
    box('firebox', (1.2, .5, .9), (0, Y0 + .7, .75), mat('SL_Soot', 0x14100c, 0, .9), rt)
    box('hearth', (2.8, 1.2, .2), (0, Y0 + 1.0, .1), stone, rt)
    box('mantel', (2.8, .35, .12), (0, Y0 + .95, 1.6), mat('SL_Beam', 0x6a4a2e, 0, .6), rt)
    for k in range(5): cyl(f'log{k}', .07, .8, (-.4 + k * .2, Y0 + .8, .4), mat('SL_LogF', 0x5a3a22, 0, .8), rt, 8, rot=(0, PI / 2, .3 * (k - 2)))
    fire = node('fire', rt, (0, Y0 + .85, .5))
    for k in range(14):
        sphere(f'flame{k}', rr.uniform(.05, .1), (rr.uniform(-.3, .3), rr.uniform(-.08, .08), rr.uniform(0, .3)), glow('SL_Flame', (0xff4a00, 0xff8a10, 0xffb840)[k % 3], 6), fire, 8, 6, scale=(1, 1, 2.0))
    # side walls (under slopes) low knee walls
    for sx in (-1, 1): uv_box(box(f'knee{sx}', (.2, 9, 1.0), (sx * 6, 0, .5), wood, rt), 1.0)
    # sofas
    leather = mat('SL_Leather', 0x6a3a22, 0, .45, coat=.4)
    for q, (x, y, rz) in enumerate(((0, -.4 + 1.8, PI), (-2.4, -.4, -PI / 2), (2.4, -.4, PI / 2))):
        g = node(f'sofa{q}', rt, (x, y, 0), (0, 0, rz))
        rbox(f'sofa{q}_seat', (2.2, .9, .45), (0, 0, .25), leather, g, .08)
        rbox(f'sofa{q}_back', (2.2, .25, .5), (0, .35, .7), leather, g, .08)
        for e in (-1, 1): rbox(f'sofa{q}_arm{e}', (.2, .9, .6), (e * 1.1, 0, .3), leather, g, .06)
        rbox(f'sofa{q}_blank', (.8, .7, .04), (.4, 0, .5), mat('SL_Plaid', 0xffffff, 0, .9, tex=_tex('sl_plaid.jpg', (256, 256), tile_tex((180, 40, 40), (30, 50, 40), 4))), g, .02)
    rbox('ctable', (1.4, .8, .08), (0, -.4, .4), wood, rt, .02)
    for sx in (-1, 1): box(f'ct_leg{sx}', (.08, .7, .36), (sx * .6, -.4, .18), wood, rt)
    steam = node('steam', rt)
    for k in range(3):
        x = -.4 + k * .4
        cyl(f'mug{k}', .045, .1, (x, -.4, .44), mat(f'SL_Mug{k}', (0xd82a2a, 0xf4f0e8, 0x2a5a3a)[k], 0, .4), rt, 14)
        cyl(f'cocoa{k}', .04, .005, (x, -.4, .535), mat('SL_Cocoa', 0x5a3a22, 0, .2), rt, 14)
        for s in range(3): sphere(f'steam{k}{s}', .012 + s * .006, (x + .01 * s, -.4, .58 + s * .06), mat('SL_Steam2', 0xffffff, 0, .9, alpha=.03), steam, 8, 6)
    # ski racks + boot bench
    for k in range(6):
        x = X0 + .3; y = -3.2 + k * .35
        box(f'ski{k}a', (.03, .08, 1.7), (x, y, .9), mat(f'SL_Ski{k % 3}', (0xd82a2a, 0x2a5ad8, 0xf4f4f0)[k % 3], .2, .3), rt, rot=(0, -.12, 0))
        box(f'ski{k}b', (.03, .08, 1.7), (x + .05, y + .1, .9), mat(f'SL_Ski{k % 3}', (0xd82a2a, 0x2a5ad8, 0xf4f4f0)[k % 3], .2, .3), rt, rot=(0, -.12, 0))
    box('ski_rail', (.1, 2.4, .06), (X0 + .22, -2.3, 1.4), wood, rt)
    for k in range(2): rbox(f'board{k}', (.04, .28, 1.5), (X0 + .3, 1.2 + k * .4, .78), mat(f'SL_Board{k}', (0x2a2a2a, 0xf0a020)[k], .2, .3), rt, .1, rot=(0, -.12, 0))
    box('boot_bench', (.5, 2.0, .45), (X1 - .4, -2.5, .225), wood, rt)
    for k in range(4): rbox(f'boot{k}', (.3, .14, .32), (X1 - .4, -3.2 + k * .45, .61), mat('SL_Boot', (0x2a2a2a, 0xd8d8d8)[k % 2], .2, .4), rt, .05)
    rbox('cocoa_ctr', (2.0, .6, 1.0), (X1 - 1.4, 2.6, .5), wood, rt, .02)
    cyl('urn', .18, .5, (X1 - 1.8, 2.6, 1.0), M_chrome(), rt, 16)
    sign('cocoa_sign', ['HOT COCOA'], 1.0, .25, (X1 - 1.4, 2.29, .75), (106, 74, 46), (250, 236, 210), rt, res=(400, 100), emit=0)
    lights = node('lights', rt)
    for k in range(2):
        y = -1.5 + k * 3
        torus(f'chand{k}', .6, .05, (0, y, 3.4), mat('SL_Iron', 0x2a2a2a, .5, .5), rt, 24, 6)
        stick(f'chand{k}_c', (0, y, 3.45), (0, y, 4.8), .01, mat('SL_Iron', 0x2a2a2a, .5, .5), rt, 4)
        for j in range(6):
            a = j * PI / 3; sphere(f'chand{k}_b{j}', .05, (.6 * math.cos(a), y + .6 * math.sin(a), 3.5), glow('SL_Bulb', 0xffc070, 90), lights, 8, 6)
        cyl(f'chand{k}_down', .5, .02, (0, y, 3.35), glow('SL_Down', 0xffd8a0, 8), lights, 16)
    snow = node('snow', rt)
    flakes = []
    for k in range(90):
        p = node(f'flake{k}', snow, (rr.uniform(-8, 8), Y1 + rr.uniform(1, 8), rr.uniform(3.5, 7)))
        sphere(f'flake{k}_s', .02, (0, 0, 0), mat('SL_Flake', 0xffffff, 0, .6), p, 6, 4)
        flakes.append(p)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(fire, 'fire', 'scale', [(i / 10, (1 + .1 * math.sin(i * 1.7), 1, 1 + .3 * math.sin(i * 2.3) * math.cos(i * .9))) for i in range(61)])
    for k, p in enumerate(flakes):
        x0, y0, z0 = p.location
        clip(p, 'snow', 'location', [(i / 2, (x0 + .3 * math.sin(i / 2 + k), y0, z0 - i / 2 * .55)) for i in range(13)])
    clip(steam, 'steam', 'location', [(0, (0, 0, 0)), (D_, (0, 0, .25))], linear=True)
    return rt

for f in (infinity_pool, ski_lodge): f.keep_origin = True
ASSETS = {'ka_set_infinity_pool': infinity_pool, 'ka_set_ski_lodge': ski_lodge}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
