"""Sets: a dawn fish auction floor at a harbour market, and an outdoor hot spring bath on a snowy night.
ka_set_fish_auction: KURO수산 경매장 (24 x 16 m): a wet concrete floor under a high steel roof, rows of styrofoam
  boxes and blue plastic crates with fish, big tuna laid out on pallets, an auctioneer's stand with a bell, bidders'
  number caps on a rack, forklifts, hoses, hanging lamps and the harbour opening with boats.  Clips: 'illuminate',
  'bell' (the auction bell swings), 'forklift' (a forklift drives through), 'lamps' (the hanging lamps sway),
  'water' (water runs along the floor drain).
ka_set_hot_spring: KURO 온천 노천탕 (12 x 10 m): a rock-edged pool with steaming water, a bamboo spout pouring water,
  a wooden deck with buckets and stools, a bamboo fence, stone lanterns, pine trees with snow, a cypress roof
  shelter and falling snow.  Clips: 'illuminate', 'steam' (steam rises), 'snow' (snow falls), 'pour' (the spout
  stream ripples), 'lanterns' (the lantern flames flicker).
All names fictional.  run: python3 a_set_fishauction_hotspring.py [name ...]"""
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

def fish(name, parent, loc, rz, L, col, m_belly=None):
    g = node(name, parent, loc, (0, 0, rz))
    m = mat(f'FA_Fish_{col:06x}', col, .5, .25, coat=.8)
    sphere(f'{name}_b', L * .5, (0, 0, L * .1), m, g, 14, 10, scale=(.35, 1.0, .22))
    lathe(f'{name}_tail', [(.0, 0), (L * .12, 0), (.0, L * .15)], (0, L * .55, L * .1), m, g, 6).rotation_euler = (-PI / 2, 0, 0)
    sphere(f'{name}_eye', L * .035, (L * .1, -L * .38, L * .14), M_blackgloss(), g, 8, 6)
    return g

def fish_auction(rt):
    rr = random.Random(2221)
    uv_box(box('floor', (24, 16, .04), (0, 0, -.02), mat('FA_Floor', 0xffffff, 0, .25, tex='concrete_col.jpg', coat=.8), rt), 3.0)
    box('roof', (24, 16, .3), (0, 0, 8.2), mat('FA_Roof', 0x5a6068, .5, .45), rt)
    for k in range(6): box(f'truss{k}', (24, .25, .8), (0, -7 + k * 2.8, 7.6), mat('FA_Truss', 0x3a5a8a, .5, .4), rt)
    for sx in (-1, 1):
        for k in range(5): stick(f'col{sx}{k}', (sx * 11.5, -7 + k * 3.5, 0), (sx * 11.5, -7 + k * 3.5, 8.0), .2, mat('FA_Truss', 0x3a5a8a, .5, .4), rt, 10)
    box('backwall', (24, .3, 8), (0, -8, 4), mat('FA_Wall', 0xd8d8d0, 0, .7), rt)
    sign('fa_sign', ['KURO수산 위판장', '새벽 경매 05:00'], 6.0, 1.2, (0, -7.82, 5.5), (20, 70, 130), (250, 250, 250), rt, rot=(0, 0, PI), fs=80, emit=1.0)
    box('harbour', (60, 30, .04), (0, 25, -1.2), mat('FA_Sea', 0x2a4a5a, .3, .1, coat=1), rt)
    box('quay', (24, 1.0, 1.2), (0, 8.5, -.6), mat('FA_Quay', 0x8a8a86, 0, .7), rt)
    for k in range(3):
        bt = node(f'boat{k}', rt, (-7 + k * 7, 12 + k, -1.2), (0, 0, PI / 2 + rr.uniform(-.2, .2)))
        rbox(f'bt{k}_h', (2.6, 8, 1.4), (0, 0, .6), mat(f'FA_Boat{k}', (0xf4f4f0, 0x2a6ad8, 0xd83a2a)[k], .1, .4), bt, .4)
        rbox(f'bt{k}_cab', (1.8, 2.4, 1.6), (0, 1.5, 1.9), mat('FA_Cab', 0xf4f4f0, .1, .4), bt, .1)
        stick(f'bt{k}_mast', (0, 0, 1.2), (0, 0, 5.5), .06, M_satin(), bt, 6)
    # drain
    box('drain', (22, .3, .02), (0, 6.8, .005), mat('FA_Drain', 0x3a3e44, .7, .4), rt)
    water = node('water', rt, (0, 6.8, .012))
    plane_uv('drain_water', 22, .25, (0, 0, 0), mat('FA_Water', 0x8ab0c8, .3, .02, alpha=.5, coat=1), water, rot=(-PI / 2, 0, 0))
    # rows of boxes and crates with fish
    sty = mat('FA_Sty', 0xf8f8f4, 0, .8)
    crate = mat('FA_Crate', 0x2a6ad8, 0, .5)
    cols = (0x8a9aa8, 0xc8a080, 0xd84a3a, 0x5a6a7a)
    for r in range(4):
        for c in range(9):
            x = -8 + c * 2.0; y = -4 + r * 2.4
            m_ = sty if (r + c) % 2 else crate
            box(f'bx{r}{c}', (1.2, .8, .3), (x, y, .15), m_, rt)
            for j in range(4):
                fish(f'f{r}{c}_{j}', rt, (x - .4 + j * .27, y, .3), rr.uniform(-.2, .2), .55, cols[(r + c) % 4])
            if rr.random() < .3: box(f'ice{r}{c}', (1.1, .7, .02), (x, y, .31), mat('FA_Ice', 0xe8f4ff, 0, .1, alpha=.6), rt)
            sign(f'lot{r}{c}', [f'{r * 9 + c + 1:02d}'], .2, .14, (x + .5, y - .41, .2), (250, 250, 250), (20, 20, 20), rt, fs=90, emit=.2, res=(160, 110))
    for k in range(4):
        box(f'pallet{k}', (1.2, 2.4, .12), (-9.5, -4 + k * 2.6, .06), M_walnut(), rt)
        tg = fish(f'tuna{k}', rt, (-9.5, -4 + k * 2.6, .12), 0, 2.2, 0x2a3a4a)
    # auctioneer stand
    st = node('stand', rt, (6, -6.2, 0))
    box('st_plat', (2.0, 1.4, .8), (0, 0, .4), mat('FA_Stand', 0x3a5a8a, .3, .4), st)
    for k in range(4): box(f'st_step{k}', (1.0, .3, .2 * (k + 1)), (-1.5, -.55 + k * .3, .1 * (k + 1)), mat('FA_Stand', 0x3a5a8a, .3, .4), st)
    box('st_desk', (1.6, .4, .9), (0, -.5, 1.25), mat('FA_Stand', 0x3a5a8a, .3, .4), st)
    bell = node('bell', st, (.6, -.5, 2.3))
    stick('bell_arm', (0, 0, -.6), (0, 0, 0), .02, M_satin(), st, 6)
    lathe('bell_b', [(.0, 0), (.06, 0), (.1, -.12), (.12, -.2)], (0, 0, 0), mat('FA_Brass', 0xd8a840, .9, .3), bell, 16, close_bot=False)
    rack = node('caprack', rt, (9.5, -7.5, 0))
    box('cr_board', (2.0, .1, 1.2), (0, 0, 1.6), M_walnut(), rack)
    for k in range(10):
        lathe(f'cap{k}', [(.0, .1), (.1, .08), (.12, 0)], (-.8 + (k % 5) * .4, -.1, 1.3 + (k // 5) * .4), mat(f'FA_Cap{k % 3}', (0xf0c020, 0xf4f4f0, 0x2a6ad8)[k % 3], 0, .6), rack, 12)
        sign(f'capn{k}', [str(11 + k * 3)], .14, .08, (-.8 + (k % 5) * .4, -.22, 1.35 + (k // 5) * .4), (250, 250, 250), (20, 20, 20), rack, fs=70, emit=.2, res=(140, 80))
    for k in range(3):
        stick(f'hose{k}', (10.8, -2 + k * 3, .05), (6 + k, -1 + k * 2.5, .02), .03, mat('FA_Hose', 0xf0c020, 0, .5), rt, 6)
    fk = node('forklift', rt, (11, 1, 0), (0, 0, PI / 2))
    rbox('fk_body', (1.1, 1.8, 1.1), (0, .3, .7), mat('FA_FK', 0xf0a020, .3, .4), fk, .1)
    box('fk_mast', (.9, .1, 2.4), (0, -.75, 1.2), M_satin(), fk)
    for sx in (-1, 1): box(f'fk_fork{sx}', (.1, 1.0, .05), (sx * .3, -1.3, .1), M_satin(), fk)
    box('fk_roof', (1.0, 1.0, .06), (0, .4, 2.2), M_blackmatte(), fk)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'fk_post{sx}{sy}', (sx * .45, .4 + sy * .45, 1.2), (sx * .45, .4 + sy * .45, 2.2), .03, M_blackmatte(), fk, 6)
        for sy in (-.4, .8): cyl(f'fk_wh{sx}{sy}', .25, .2, (sx * .5, sy, .25), M_blackmatte(), fk, 16, rot=(0, PI / 2, 0))
    box('fk_crates', (.9, .9, .8), (0, -1.3, .55), crate, fk)
    lights = node('lights', rt)
    lamps = []
    for r in range(3):
        for c in range(5):
            lg = node(f'lamp{r}{c}', rt, (-8 + c * 4, -4 + r * 3.6, 7.6))
            stick(f'lp{r}{c}_c', (0, 0, 0), (0, 0, -3.0), .006, M_blackmatte(), lg, 3)
            lathe(f'lp{r}{c}_s', [(.0, .25), (.35, 0)], (0, 0, -3.2), mat('FA_Shade', 0x2a6a4a, .4, .4, double=True), lg, 16, close_top=False, close_bot=False)
            gl = node(f'lp{r}{c}_g', lg, (0, 0, -3.15)); sphere(f'lp{r}{c}_b', .1, (0, 0, 0), glow('FA_Lamp', 0xffe8c0, 30), gl, 8, 6)
            lamps.append((lg, gl))
    for lg, gl in lamps: gl.scale = OFF
    D_ = 6.0
    for i, (lg, gl) in enumerate(lamps):
        clip(gl, 'illuminate', 'scale', [(0, OFF), (.3 + i * .03, OFF), (.35 + i * .03, (1, 1, 1)), (D_, (1, 1, 1))])
        clip(lg, 'lamps', 'rotation_euler', [(t / 10, (.04 * math.sin(t / 10 * 1.4 + i), .03 * math.sin(t / 10 * 1.1 + i), 0)) for t in range(61)])
    clip(bell, 'bell', 'rotation_euler', [(t / 10, (.6 * math.sin(t / 10 * 9) * math.exp(-t / 25) if t > 5 else 0, 0, 0)) for t in range(61)])
    clip(fk, 'forklift', 'location', [(0, (11, 1, 0)), (.5, (11, 1, 0)), (5.5, (-6, 1, 0)), (D_, (-6, 1, 0))])
    clip(water, 'water', 'location', [(0, (0, 6.8, .012)), (D_, (2.0, 6.8, .012))], linear=True)
    return rt

def rock_fn(im, d):
    W, H_ = im.size; rr = random.Random(2222); d.rectangle([0, 0, W, H_], fill=(90, 86, 80))
    for k in range(1600):
        x = rr.randint(0, W); y = rr.randint(0, H_); r = rr.randint(2, 12)
        v = rr.randint(60, 130); d.ellipse([x - r, y - r, x + r, y + r], fill=(v, v - 4, v - 10))

def hot_spring(rt):
    rr = random.Random(2223)
    uv_box(box('deck', (12, 10, .1), (0, 0, -.05), mat('HS2_Deck', 0xffffff, 0, .5, tex='wood_pine_col.jpg', coat=.3), rt), 1.0)
    box('snow_ground', (40, 40, .04), (0, 0, -.1), mat('HS2_Snow', 0xf4f8fc, 0, .7), rt)
    rk = mat('HS2_Rock', 0xffffff, 0, .8, tex=_tex('hs2_rock.jpg', (512, 512), rock_fn))
    cx, cy = .5, 1.0
    for k in range(34):
        a = k * 2 * PI / 34; r = 3.0 + .25 * math.sin(a * 3)
        sphere(f'rock{k}', rr.uniform(.35, .55), (cx + r * math.cos(a) * 1.25, cy + r * math.sin(a), .1), rk, rt, 10, 8, scale=(1.2, 1, .6))
    for k in range(18):
        a = k * 2 * PI / 18; r = 3.25
        sphere(f'snowcap{k}', .3, (cx + r * math.cos(a) * 1.25, cy + r * math.sin(a), .35), mat('HS2_Snow', 0xf4f8fc, 0, .7), rt, 8, 6, scale=(1.2, 1, .3))
    lathe('pool_basin', [(.0, -.8), (3.0, -.8), (3.0, .1)], (cx, cy, 0), mat('HS2_Basin', 0x3a3a36, 0, .8), rt, 40, close_top=False).scale = (1.25, 1, 1)
    water = node('water', rt, (cx, cy, .02))
    cyl('pool_water', 2.95, .02, (0, 0, 0), mat('HS2_Water', 0x6a9aa8, .2, .03, alpha=.7, coat=1), water, 40).scale = (1.25, 1, 1)
    # spout
    sp = node('spout', rt, (cx - 3.4, cy + 1.8, 0))
    sphere('sp_rock', .7, (0, 0, .5), rk, sp, 12, 8, scale=(1, 1, 1.4))
    stick('sp_bamboo', (0, 0, 1.3), (.9, -.5, 1.1), .06, mat('HS2_Bamboo', 0x6a8a3a, 0, .5), sp, 10)
    stream = node('stream', sp, (.95, -.53, 1.08))
    stick('sp_water', (0, 0, 0), (.1, -.05, -1.05), .03, mat('HS2_Stream', 0xc8e0f0, .2, .05, alpha=.5), stream, 8)
    # fence and shelter
    for k in range(48): stick(f'fence{k}', (-6 + k * .25, 4.9, 0), (-6 + k * .25, 4.9, 2.2), .05, mat('HS2_Bamboo', 0x6a8a3a, 0, .5), rt, 6)
    for z in (.6, 1.6): stick(f'fence_r{z}', (-6, 4.85, z), (6, 4.85, z), .03, M_walnut(), rt, 6)
    sh = node('shelter', rt, (4.5, 2.8, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'sh_post{sx}{sy}', (sx * 1.2, sy * 1.0, 0), (sx * 1.2, sy * 1.0, 2.4), .08, M_walnut(), sh, 8)
    for sx in (-1, 1): box(f'sh_roof{sx}', (1.6, 2.6, .1), (sx * .75, 0, 2.75), mat('HS2_Cypress', 0x8a6a4a, 0, .6), sh, rot=(0, sx * .45, 0))
    for sx in (-1, 1): box(f'sh_snow{sx}', (1.6, 2.6, .08), (sx * .75, 0, 2.84), mat('HS2_Snow', 0xf4f8fc, 0, .7), sh, rot=(0, sx * .45, 0))
    for k in range(3):
        cyl(f'bucket{k}', .15, .2, (-4.5 + k * .4, -3.6, 0), mat('HS2_Hinoki', 0xd8b880, 0, .5), rt, 14)
        cyl(f'stool{k}', .17, .22, (-4.5 + k * .4, -3.0, 0), mat('HS2_Hinoki', 0xd8b880, 0, .5), rt, 14)
    flames = []
    for k, (x, y) in enumerate(((-4.5, 3.5), (5.5, -3.5))):
        ln = node(f'lantern{k}', rt, (x, y, 0))
        box(f'ln{k}_base', (.5, .5, .3), (0, 0, .15), rk, ln)
        stick(f'ln{k}_post', (0, 0, .3), (0, 0, 1.0), .1, rk, ln, 8)
        box(f'ln{k}_box', (.5, .5, .4), (0, 0, 1.2), rk, ln)
        lathe(f'ln{k}_roof', [(.5, 0), (.05, .3)], (0, 0, 1.4), rk, ln, 6)
        sphere(f'ln{k}_snow', .35, (0, 0, 1.55), mat('HS2_Snow', 0xf4f8fc, 0, .7), ln, 8, 6, scale=(1, 1, .3))
        fl = node(f'ln{k}_fl', ln, (0, 0, 1.2)); sphere(f'ln{k}_f', .08, (0, 0, 0), glow('HS2_Flame', 0xffb060, 30), fl, 8, 6); flames.append(fl)
    for k, (x, y, s) in enumerate(((-6, 7, 1.2), (3, 8, 1.0), (8, 5, 1.3), (-9, 2, .9))):
        tr = node(f'pine{k}', rt, (x, y, 0))
        stick(f'pn{k}_trunk', (0, 0, 0), (0, 0, 4 * s), .15 * s, mat('HS2_Bark', 0x4a3a2a, 0, .9), tr, 8)
        for j in range(4):
            lathe(f'pn{k}_t{j}', [(1.6 * s * (1 - j * .2), 0), (.1, 1.0 * s)], (0, 0, 1.5 * s + j * .7 * s), mat('HS2_Pine', 0x1a4a2a, 0, .8), tr, 10)
            lathe(f'pn{k}_s{j}', [(1.3 * s * (1 - j * .2), .1), (.1, .9 * s)], (0, 0, 1.55 * s + j * .7 * s), mat('HS2_Snow', 0xf4f8fc, 0, .7), tr, 10)
    steam = node('steam', rt, (cx, cy, .1))
    for k in range(40):
        a = rr.uniform(0, 2 * PI); r = rr.uniform(0, 2.6)
        sphere(f'steam{k}', rr.uniform(.2, .45), (r * math.cos(a) * 1.25, r * math.sin(a), rr.uniform(.1, 1.2)), mat('HS2_Steam', 0xf4f4f4, 0, .9, alpha=.03), steam, 8, 6)
    snow = node('snow', rt)
    for k in range(400): sphere(f'flake{k}', .012, (rr.uniform(-8, 8), rr.uniform(-6, 6), rr.uniform(0, 16)), mat('HS2_Flake', 0xffffff, 0, .5), snow, 4, 3)
    lights = node('lights', rt)
    sphere('moon', 1.0, (-14, 30, 18), glow('HS2_Moon', 0xe8f0ff, 6), lights, 16, 12)
    box('sh_lamp', (.3, .3, .05), (4.5, 2.8, 2.35), glow('HS2_ShLamp', 0xffd8a0, 16), lights)
    cyl('pool_glow', 2.6, .01, (cx, cy, -.5), glow('HS2_PoolG', 0x8ac8e8, 3), lights, 32).scale = (1.25, 1, 1)
    for k, (x, y) in enumerate(((-4.5, 3.5), (5.5, -3.5))): sphere(f'ln_glow{k}', .12, (x, y, 1.2), glow('HS2_LnG', 0xffb060, 40), lights, 8, 6)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(steam, 'steam', 'location', [(0, (cx, cy, .1)), (D_, (cx + .3, cy, .7))], linear=True)
    clip(steam, 'steam', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, .5))], linear=True)
    kk = []
    for c_ in range(6): kk += [(c_ * 1.0, (0, 0, 0)), (c_ * 1.0 + .999, (.15, 0, -8 / 6))]
    clip(snow, 'snow', 'location', [(t / 10, (.2 * math.sin(t / 10), 0, -8 * t / 60)) for t in range(61)], linear=True)
    clip(stream, 'pour', 'scale', [(t / 10, (1 + .3 * math.sin(t * 2.3), 1 + .3 * math.sin(t * 2.3), 1)) for t in range(61)])
    for i, fl in enumerate(flames): clip(fl, 'lanterns', 'scale', [(t / 10, (1, 1, 1 + .3 * math.sin(t * 1.7 + i))) for t in range(61)])
    return rt

for f in (fish_auction, hot_spring): f.keep_origin = True
ASSETS = {'ka_set_fish_auction': fish_auction, 'ka_set_hot_spring': hot_spring}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
