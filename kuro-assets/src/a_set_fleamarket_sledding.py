"""Sets: an open-air flea market, and a snow sledding hill.
ka_set_flea_market: KURO 벼룩시장 (30 x 20 m): rows of folding tables under striped awnings and pop-up tents on a
  plaza, stalls of used books, vinyl records, clothes rails, old cameras and lamps, toys and pot plants, a food
  truck, bunting strung between lamp posts and a hand-painted entrance arch.  Clips: 'illuminate', 'bunting'
  (the flags flutter), 'awnings' (the awnings ripple), 'balloons' (a balloon seller's bunch bobs).
ka_set_sledding_hill: KURO 눈썰매장 (40 x 60 m): a long groomed snow slope with lanes split by foam dividers, a
  moving carpet lift up the side, tube sleds coming down, a flat run-out with hay-bale stops, a warming hut with
  a snack window, snow-covered pines, floodlights and a start gate at the top.  Clips: 'illuminate', 'sleds' (tube
  sleds slide down the lanes), 'lift' (the carpet lift runs), 'snow' (snow falls), 'flags'.
All names fictional.  run: python3 a_set_fleamarket_sledding.py [name ...]"""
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

def paving_fn(im, d):
    W, H_ = im.size; rr = random.Random(2361); d.rectangle([0, 0, W, H_], fill=(150, 140, 128))
    for y in range(0, H_, 32):
        off = 32 if (y // 32) % 2 else 0
        for x in range(-64, W, 64):
            v = rr.randint(140, 185); d.rectangle([x + off + 2, y + 2, x + off + 62, y + 30], fill=(v, v - 8, v - 18))

STRIPES = ((0xd82a2a, 0xf4f4f0), (0x2a6ae8, 0xf4f4f0), (0x2aa84a, 0xf4f4f0), (0xf0b020, 0xf4f4f0))

def stall(name, parent, loc, rz, kind, rr):
    g = node(name, parent, loc, (0, 0, rz))
    box(f'{name}_tt', (2.2, .9, .04), (0, 0, .75), mat('FLM_Table', 0xe8e4dc, 0, .5), g)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'{name}_tl{sx}{sy}', (sx * 1.0, sy * .4, 0), (sx * 1.0, sy * .4, .75), .015, M_satin(), g, 5)
    box(f'{name}_cloth', (2.24, .02, .5), (0, -.46, .52), mat(f'FLM_Cloth{kind % 4}', (0x8a2a2a, 0x2a4a6a, 0x5a6a3a, 0x6a4a2a)[kind % 4], 0, .9), g)
    aw = node(f'{name}_awn', g, (0, 0, 2.2))
    c0, c1 = STRIPES[kind % 4]
    for k in range(8):
        box(f'{name}_as{k}', (.29, 1.6, .02), (-1.02 + k * .29, -.2, 0), mat(f'FLM_Awn{(c0, c1)[k % 2]:06x}', (c0, c1)[k % 2], 0, .7), aw, rot=(.25, 0, 0))
    for sx in (-1, 1):
        stick(f'{name}_pf{sx}', (sx * 1.1, -.95, 0), (sx * 1.1, -.95, 2.05), .025, M_satin(), g, 5)
        stick(f'{name}_pb{sx}', (sx * 1.1, .55, 0), (sx * 1.1, .55, 2.45), .025, M_satin(), g, 5)
    t = kind % 5
    for j in range(7):
        x = -.9 + j * .3; z = .77
        if t == 0:   # books
            for b in range(3): box(f'{name}_bk{j}{b}', (.2, .14, .03), (x, -.1 + rr.uniform(-.05, .05), z + .015 + b * .03), mat(f'FLM_Book{(j + b) % 4}', (0x8a2a2a, 0x2a4a8a, 0xd8c8a0, 0x3a6a3a)[(j + b) % 4], 0, .7), g, rot=(0, 0, rr.uniform(-.2, .2)))
        elif t == 1: # records
            box(f'{name}_crate{j}', (.32, .3, .2), (x, 0, z + .1), M_walnut(), g) if j % 2 == 0 else None
            for b in range(6): box(f'{name}_lp{j}{b}', (.31, .005, .31), (x, -.12 + b * .045, z + .17), mat(f'FLM_LP{b % 3}', (0x1a1a1c, 0xd84a2a, 0x2a8ad8)[b % 3], 0, .4), g, rot=(.2, 0, 0)) if j % 2 == 0 else None
        elif t == 2: # cameras + lamps
            if j % 2: box(f'{name}_cam{j}', (.14, .08, .09), (x, 0, z + .045), M_blackmatte(), g); cyl(f'{name}_len{j}', .03, .05, (x, -.04, z + .045), M_chrome(), g, 10, rot=(PI / 2, 0, 0))
            else:
                stick(f'{name}_lmp{j}', (x, 0, z), (x, 0, z + .35), .01, mat('FLM_Brass', 0xc8a050, .8, .3), g, 5)
                lathe(f'{name}_lsh{j}', [(.12, 0), (.07, .14)], (x, 0, z + .3), mat(f'FLM_Shade{j % 3}', (0xf0e0c0, 0x8a3a2a, 0x3a5a7a)[j % 3], 0, .7, double=True), g, 12, close_top=False, close_bot=False)
        elif t == 3: # toys
            sphere(f'{name}_ball{j}', .07, (x, 0, z + .07), mat(f'FLM_Toy{j % 4}', (0xe8302a, 0xf0c020, 0x2a8ae8, 0x3ac85a)[j % 4], 0, .4, coat=.6), g, 10, 8)
            rbox(f'{name}_tb{j}', (.12, .12, .12), (x, .25, z + .06), mat(f'FLM_Toy{(j + 1) % 4}', (0xe8302a, 0xf0c020, 0x2a8ae8, 0x3ac85a)[(j + 1) % 4], 0, .4), g, .02)
        else:        # plants
            lathe(f'{name}_pot{j}', [(.05, 0), (.08, .14)], (x, 0, z), mat('FLM_Terracotta', 0xb85a32, 0, .7), g, 10)
            sphere(f'{name}_leaf{j}', .1, (x, 0, z + .22), mat(f'FLM_Plant{j % 2}', (0x3a8a2a, 0x5a9a32)[j % 2], 0, .7), g, 10, 6)
    return g, aw

def flea_market(rt):
    rr = random.Random(2362)
    uv_box(box('plaza', (50, 36, .1), (0, 0, -.05), mat('FLM_Paving', 0xffffff, 0, .8, tex=_tex('flm_paving.jpg', (512, 512), paving_fn)), rt), 3.0)
    awnings = []
    for r in range(3):
        for c in range(6):
            x = -12 + c * 4.8; y = -5 + r * 5.5
            _, aw = stall(f'stall{r}{c}', rt, (x, y, 0), 0 if r % 2 == 0 else PI, r * 6 + c, rr)
            awnings.append(aw)
    # clothes rails between stalls
    for k in range(4):
        cr = node(f'rail{k}', rt, (-9.6 + k * 6.4, -2.2, 0))
        for sx in (-1, 1): stick(f'cr{k}_p{sx}', (sx * .8, 0, 0), (sx * .8, 0, 1.6), .02, M_chrome(), cr, 6)
        stick(f'cr{k}_bar', (-.8, 0, 1.6), (.8, 0, 1.6), .015, M_chrome(), cr, 6)
        for j in range(7): rbox(f'cr{k}_g{j}', (.05, .45, .8), (-.65 + j * .22, 0, 1.15), mat(f'FLM_Garm{(k + j) % 5}', (0x3a4a7a, 0xc8a060, 0x8a2a3a, 0x2a2a2e, 0xe8e0d0)[(k + j) % 5], 0, .85), cr, .02)
    # bunting between lamp posts along the two aisles
    bunting = []
    for a, y in enumerate((-2.2, 3.3)):
        for k in range(7):
            x = -14.4 + k * 4.8
            stick(f'lp{a}{k}', (x, y + .0, 0), (x, y, 4.0), .07, M_blackmatte(), rt, 8)
            sphere(f'lpb{a}{k}', .15, (x, y, 4.1), glow('FLM_Lamp', 0xffe0b0, 6), rt, 8, 6)
            if k < 6:
                bg = node(f'bunt{a}{k}', rt, (x, y, 3.6))
                for j in range(9):
                    u = (j + .5) / 9; z = -.5 * math.sin(u * PI)
                    lathe(f'bf{a}{k}{j}', [(.12, 0), (.0, -.25)], (4.8 * u, 0, z), mat(f'FLM_Flag{j % 4}', (0xe8302a, 0xf0c020, 0x2a8ae8, 0x3ac85a)[j % 4], 0, .6, double=True), bg, 3)
                stick(f'bc{a}{k}', (0, 0, 0), (4.8, 0, 0), .005, M_blackmatte(), bg, 3)
                bunting.append(bg)
    ar = node('arch', rt, (0, -11, 0))
    for sx in (-1, 1): stick(f'ar_post{sx}', (sx * 3.5, 0, 0), (sx * 3.5, 0, 4.0), .15, M_walnut(), ar, 8)
    sign('ar_sign', ['KURO 벼룩시장 · 매주 토요일'], 7.4, .9, (0, -.1, 4.2), (240, 220, 160), (140, 40, 30), ar, fs=110, emit=.2, res=(1100, 130))
    ft = node('foodtruck', rt, (13, 9, 0), (0, 0, PI / 2))
    rbox('ft_body', (2.2, 5.0, 2.4), (0, 0, 1.6), mat('FLM_Truck', 0xf0c020, .2, .3, coat=.6), ft, .2)
    box('ft_win', (.02, 2.0, .9), (-1.11, .3, 1.8), M_blackgloss(), ft)
    box('ft_awn', (.8, 2.4, .05), (-1.5, .3, 2.5), mat('FLM_Awnd82a2a', 0xd82a2a, 0, .7), ft, rot=(0, -.3, 0))
    sign('ft_sign', ['호떡 · 커피'], 2.0, .5, (-1.12, .3, 2.95), (240, 192, 32), (120, 30, 20), ft, rot=(0, 0, -PI / 2), fs=80, emit=.2, res=(500, 120))
    for sx in (-1, 1):
        for sy in (-1, 1): torus(f'ft_w{sx}{sy}', .38, .14, (sx * 1.0, sy * 1.7, .45), M_blackmatte(), ft, 16, 6, rot=(0, PI / 2, 0))
    bl = node('balloons', rt, (6, -8.5, 0))
    stick('bl_man', (0, 0, 0), (0, 0, 1.4), .02, M_blackmatte(), bl, 4)
    bb = node('bl_bunch', bl, (0, 0, 1.4))
    for k in range(9):
        p = (rr.uniform(-.4, .4), rr.uniform(-.4, .4), rr.uniform(1.0, 1.8))
        stick(f'bl_s{k}', (0, 0, 0), p, .002, M_satin(), bb, 3)
        sphere(f'bl_b{k}', .2, p, mat(f'FLM_Toy{k % 4}', (0xe8302a, 0xf0c020, 0x2a8ae8, 0x3ac85a)[k % 4], 0, .3, coat=.8), bb, 12, 8, scale=(1, 1, 1.2))
    for k in range(10):
        x = rr.choice((-1, 1)) * rr.uniform(17, 22); y = rr.uniform(-14, 14)
        tr = node(f'tree{k}', rt, (x, y, 0))
        stick(f'tr{k}_t', (0, 0, 0), (0, 0, 2.6), .15, mat('FLM_Bark', 0x4a3424, 0, .9), tr, 8)
        for j in range(5): sphere(f'tr{k}_c{j}', rr.uniform(1.0, 1.5), (rr.uniform(-.8, .8), rr.uniform(-.8, .8), 3.2 + rr.uniform(0, 1.2)), mat('FLM_Tree', 0x4a7a32, 0, .8), tr, 10, 6)
    lights = node('lights', rt)
    sphere('sun', 3, (30, 50, 40), glow('FLM_Sun', 0xfff0d8, 3), lights, 10, 6)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, bg in enumerate(bunting): clip(bg, 'bunting', 'rotation_euler', [(t / 10, (.12 * math.sin(t / 10 * 3 + i), 0, 0)) for t in range(61)])
    for i, aw in enumerate(awnings): clip(aw, 'awnings', 'scale', [(t / 10, (1, 1, 1 + .5 * math.sin(t / 10 * 4 + i))) for t in range(61)])
    clip(bb, 'balloons', 'rotation_euler', [(t / 10, (.08 * math.sin(t / 10 * 1.3), .08 * math.sin(t / 10 * 1.7), .2 * math.sin(t / 10 * .7))) for t in range(61)])
    return rt

def snow_fn(im, d):
    W, H_ = im.size; rr = random.Random(2363); d.rectangle([0, 0, W, H_], fill=(236, 240, 246))
    for y in range(0, H_, 5): d.line([(0, y), (W, y)], fill=(226, 232, 240), width=1)
    for k in range(2500):
        x = rr.randint(0, W); y = rr.randint(0, H_); d.point((x, y), fill=rr.choice([(250, 252, 255), (214, 222, 232)]))

def sledding_hill(rt):
    rr = random.Random(2364)
    sn = mat('SLD_Snow', 0xffffff, 0, .55, tex=_tex('sld_snow.jpg', (512, 512), snow_fn))
    L = 46; ang = math.atan2(12, L)
    uv_box(box('runout', (50, 24, .2), (0, -20, -.1), sn, rt), 3.0)
    sl = node('slope', rt, (0, -8, 0), (ang, 0, 0))
    uv_box(box('slope_m', (24, L + 1, .4), (0, L / 2, -.2), sn, sl), 3.0)
    for k in range(6): box(f'divider{k}', (.25, L, .35), (-7.5 + k * 3, L / 2, .17), mat('SLD_Foam', (0xe8302a, 0x2a6ae8)[k % 2], 0, .5), sl)
    box('slope_side_l', (14, L + 1, .4), (-19, L / 2, -.2), sn, sl)
    box('slope_side_r', (14, L + 1, .4), (19, L / 2, -.2), sn, sl)
    top = node('top', rt, (0, -8 + L * math.cos(ang), L * math.sin(ang)))
    uv_box(box('top_pad', (40, 10, .4), (0, 5, -.2), sn, top), 3.0)
    gate = node('gate', top, (0, 1.0, 0))
    for k in range(7): stick(f'gate_p{k}', (-9 + k * 3, 0, 0), (-9 + k * 3, 0, 1.2), .05, M_satin(), gate, 6)
    stick('gate_bar', (-9, 0, 1.2), (9, 0, 1.2), .04, M_satin(), gate, 6)
    sign('gate_sign', ['KURO 눈썰매장  출발'], 8, .8, (0, .05, 2.2), (30, 80, 160), (255, 255, 255), gate, fs=110, emit=.3, res=(1100, 110))
    for sx in (-1, 1): stick(f'gate_sp{sx}', (sx * 4, 0, 0), (sx * 4, 0, 2.6), .08, M_satin(), gate, 6)
    # carpet lift up the right side
    lift = node('lift', sl, (11.5, 0, .02))
    box('lift_belt', (1.0, L, .08), (0, L / 2, .04), M_blackmatte(), lift)
    box('lift_cover', (1.4, L, .05), (0, L / 2, 1.3), mat('SLD_Cover', 0xd8e8f4, 0, .1, alpha=.35), lift)
    for k in range(0, int(L), 3):
        for sx in (-1, 1): stick(f'lift_arch{k}{sx}', (sx * .7, k, 0), (sx * .7, k, 1.3), .03, M_satin(), lift, 5)
    ribs = node('lift_ribs', lift)
    for k in range(int(L / .8)): box(f'rib{k}', (.95, .06, .02), (0, k * .8, .09), M_satin(), ribs)
    sleds = []
    for k in range(5):
        sg = node(f'sled{k}', sl, (-6 + k * 3, L - 2, .25))
        torus(f'sd{k}_t', .45, .2, (0, 0, 0), mat(f'SLD_Tube{k % 3}', (0xe8302a, 0x2a6ae8, 0xf0c020)[k % 3], 0, .35, coat=.5), sg, 18, 10)
        cyl(f'sd{k}_seat', .3, .06, (0, 0, -.12), mat('SLD_Seat', 0x2a2a30, 0, .6), sg, 14)
        sphere(f'sd{k}_rider', .2, (0, 0, .2), mat(f'SLD_Coat{k % 4}', (0x2a8a4a, 0xd84a8a, 0x3a3a8a, 0xf07a20)[k % 4], 0, .7), sg, 10, 8, scale=(1, 1, 1.3))
        sphere(f'sd{k}_head', .12, (0, 0, .5), mat('SLD_Hat', (0xf0f0f0, 0xe8302a)[k % 2], 0, .7), sg, 10, 8)
        sleds.append((sg, k))
    for k in range(12):
        hb = rbox(f'hay{k}', (1.2, .6, .5), (-8.5 + k * 1.5, -24, .25), mat('SLD_Hay', 0xd8b860, 0, .9), rt, .05)
    hut = node('hut', rt, (-15, -18, 0))
    box('hut_b', (5, 4, 3), (0, 0, 1.5), mat('SLD_Hut', 0x8a5a32, 0, .8), hut)
    lathe('hut_roof', [(3.8, 0), (.1, 1.8)], (0, 0, 3.0), mat('SLD_Snow2', 0xf4f6fa, 0, .6), hut, 4).rotation_euler = (0, 0, PI / 4)
    box('hut_win', (2.0, .05, 1.0), (.5, -2.01, 1.6), glow('SLD_HutWin', 0xffd8a0, 4), hut)
    sign('hut_sign', ['어묵 · 핫초코 · 컵라면'], 2.4, .4, (.5, -2.03, 2.5), (90, 50, 30), (255, 230, 160), hut, fs=60, emit=.3, res=(700, 110))
    pines = []
    for k in range(26):
        x = rr.choice((-1, 1)) * rr.uniform(15, 26); y = rr.uniform(-30, 40)
        z = max(0, (y + 8)) * math.tan(ang) if -8 < y < -8 + L * math.cos(ang) and abs(x) < 26 else (L * math.sin(ang) if y > -8 + L * math.cos(ang) else 0)
        pn = node(f'pine{k}', rt, (x, y, z))
        h = rr.uniform(4, 7)
        stick(f'pn{k}_t', (0, 0, 0), (0, 0, h * .3), .15, mat('SLD_Bark', 0x4a3424, 0, .9), pn, 6)
        cr = node(f'pn{k}_c', pn)
        for j in range(3):
            lathe(f'pn{k}_l{j}', [(1.4 - j * .35, h * (.25 + j * .22)), (0, h * (.55 + j * .2))], (0, 0, 0), mat('SLD_Pine', 0x24442a, 0, .85), cr, 10)
            lathe(f'pn{k}_s{j}', [(1.3 - j * .35, h * (.27 + j * .22) + .05), (0, h * (.5 + j * .2))], (0, 0, 0), mat('SLD_Snow2', 0xf4f6fa, 0, .6), cr, 10)
        pines.append(cr)
    flags = []
    for k in range(6):
        fg = node(f'flag{k}', top, (-10 + k * 4, 3, 0))
        stick(f'fp{k}', (0, 0, 0), (0, 0, 4), .04, M_satin(), fg, 6)
        fl = node(f'fl{k}', fg, (0, 0, 3.7))
        box(f'flc{k}', (.9, .01, .5), (.45, 0, 0), mat(f'SLD_Flag{k % 3}', (0xe8302a, 0x2a6ae8, 0xf0c020)[k % 3], 0, .7), fl)
        flags.append(fl)
    snow = node('snowfall', rt)
    for k in range(250): sphere(f'flake{k}', .03, (rr.uniform(-20, 20), rr.uniform(-28, 30), rr.uniform(1, 18)), mat('SLD_Flake', 0xffffff, 0, .5), snow, 4, 3)
    lights = node('lights', rt)
    for sx in (-1, 1):
        for k in range(3):
            y = -8 + k * 18; z = (y + 8) * math.tan(ang) if y > -8 else 0
            stick(f'mast{sx}{k}', (sx * 13, y, z), (sx * 13, y, z + 12), .2, M_satin(), rt, 8)
            box(f'mlamp{sx}{k}', (2, .5, .8), (sx * 13, y, z + 12.3), glow('SLD_Mast', 0xf4f8ff, 14), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for sg, k in sleds:
        s0 = L - 2 - k * 7
        keys = []; rots = []
        for t in range(61):
            tt = t / 10; s = s0 - 1.2 * tt * tt - 2 * tt
            if s < 0: s = 0
            keys.append((tt, (-6 + k * 3, s, .25))); rots.append((tt, (0, 0, tt * (1.5 + k * .3))))
        clip(sg, 'sleds', 'location', keys); clip(sg, 'sleds', 'rotation_euler', rots)
        sg.location = keys[0][1]
    clip(ribs, 'lift', 'location', [(0, (0, 0, 0)), (D_, (0, 4.8, 0))], linear=True)
    clip(snow, 'snow', 'location', [(0, (0, 0, 0)), (D_, (1, 0, -6))], linear=True)
    for i, fl in enumerate(flags): clip(fl, 'flags', 'rotation_euler', [(t / 10, (0, 0, .35 * math.sin(t / 10 * 3 + i))) for t in range(61)])
    return rt

for f in (flea_market, sledding_hill): f.keep_origin = True
ASSETS = {'ka_set_flea_market': flea_market, 'ka_set_sledding_hill': sledding_hill}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
