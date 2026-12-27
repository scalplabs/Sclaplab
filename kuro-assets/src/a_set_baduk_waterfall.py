"""Sets: an old neighbourhood baduk (go) club, and a mountain waterfall with a plunge pool.
ka_set_baduk_club: KURO기원 (10 x 7 m): rows of low tables with thick wooden go boards and bowls of black and white
  stones, games in progress, floor cushions and folding chairs, a big demonstration board on the wall, a vending
  machine and a tea urn, a TV showing a match, framed calligraphy, ashtrays turned into stone dishes, venetian
  blinds and a ceiling fan.  Clips: 'illuminate', 'stones' (stones are placed on the boards), 'fan' (the ceiling
  fan turns), 'tv' (the TV picture changes), 'blinds'.
ka_set_waterfall: KURO 계곡 폭포 (30 x 30 m): a rock cliff with a tall waterfall falling into a green plunge pool,
  mist and spray, mossy boulders, a wooden viewing deck with a railing, a rope bridge over the stream below, ferns
  and overhanging trees.  Clips: 'illuminate', 'falls' (the water pours), 'mist' (the spray rises), 'ripples'
  (rings spread on the pool), 'trees' (the branches sway).
All names fictional.  run: python3 a_set_baduk_waterfall.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign as _sign, glow, tile_tex, FK
from PIL import ImageFont

PI = math.pi
OFF = (.001, .001, .001)

def sign(name, lines, w, h, loc, bg, fg, *a, **k):
    c = lambda v: ((v >> 16) & 255, (v >> 8) & 255, v & 255) if isinstance(v, int) else v
    return _sign(name, lines, w, h, loc, c(bg), c(fg), *a, **k)

def board_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(214, 172, 100))
    rr = random.Random(2431)
    for k in range(40): y = rr.randint(0, H_); d.line([(0, y), (W, y + rr.randint(-6, 6))], fill=(200, 158, 90), width=2)
    m = W * .04; s = (W - 2 * m) / 18
    for i in range(19):
        d.line([(m + i * s, m), (m + i * s, W - m)], fill=(40, 30, 20), width=2)
        d.line([(m, m + i * s), (W - m, m + i * s)], fill=(40, 30, 20), width=2)
    for i in (3, 9, 15):
        for j in (3, 9, 15): d.ellipse([m + i * s - 4, m + j * s - 4, m + i * s + 4, m + j * s + 4], fill=(40, 30, 20))

def tv_fn(v):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(20, 24, 30))
        board_fn(im.crop((0, 0, H_, H_)), d) if False else None
        d.rectangle([20, 20, H_ - 20, H_ - 20], fill=(214, 172, 100))
        s = (H_ - 60) / 18
        for i in range(19):
            d.line([(30 + i * s, 30), (30 + i * s, H_ - 30)], fill=(40, 30, 20), width=1)
            d.line([(30, 30 + i * s), (H_ - 30, 30 + i * s)], fill=(40, 30, 20), width=1)
        rr = random.Random(2432 + v)
        for k in range(40 + v * 6):
            x = 30 + rr.randint(0, 18) * s; y = 30 + rr.randint(0, 18) * s
            d.ellipse([x - s / 2.2, y - s / 2.2, x + s / 2.2, y + s / 2.2], fill=(20, 20, 20) if k % 2 else (240, 240, 236))
        f = ImageFont.truetype(FK, 28)
        d.text((H_ + 10, 40), 'KURO배 결승', fill=(255, 220, 90), font=f)
        d.text((H_ + 10, 90), '흑  김OO 9단', fill=(230, 230, 230), font=f); d.text((H_ + 10, 130), '백  이OO 9단', fill=(230, 230, 230), font=f)
        d.text((H_ + 10, 190), f'{142 + v * 3}수', fill=(120, 220, 255), font=f)
    return fn

def goban(name, parent, loc, rr, nstones, tex):
    g = node(name, parent, loc, (0, 0, rr.uniform(-.1, .1)))
    box(f'{name}_b', (.45, .48, .14), (0, 0, .07), mat('BDK_Kaya', 0xd6ac64, 0, .45, coat=.5), g)
    plane_uv(f'{name}_top', .44, .47, (0, 0, .141), tex, g, rot=(-PI / 2, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): sphere(f'{name}_ft{sx}{sy}', .03, (sx * .17, sy * .18, -.0), M_walnut(), g, 6, 4)
    s = .42 / 18
    stones = []
    for k in range(nstones):
        i, j = rr.randint(0, 18), rr.randint(0, 18)
        st = sphere(f'{name}_s{k}', .011, (-.21 + i * s, -.21 + j * s * 1.05, .145), mat('BDK_Black', 0x101010, 0, .2, coat=.8) if k % 2 else mat('BDK_White', 0xf0f0ea, 0, .2, coat=.8), g, 10, 4, scale=(1, 1, .45))
        stones.append(st)
    for sx in (-1, 1):
        lathe(f'{name}_bowl{sx}', [(.0, 0), (.06, .01), (.065, .06)], (sx * .33, .1, 0), M_walnut(), g, 14, close_top=False)
        cyl(f'{name}_bs{sx}', .055, .02, (sx * .33, .1, .04), mat('BDK_Black', 0x101010, 0, .2, coat=.8) if sx < 0 else mat('BDK_White', 0xf0f0ea, 0, .2, coat=.8), g, 14)
    return g, stones

def baduk_club(rt):
    X0, X1, Y0, Y1, H = -5, 5, -3.5, 3.5, 2.7
    rr = random.Random(2433)
    uv_box(box('floor', (10, 7, .04), (0, 0, -.02), mat('BDK_Floor', 0xffffff, 0, .5, tex=_tex('bdk_floor.jpg', (512, 512), tile_tex((176, 150, 110), (150, 126, 90), 6)), coat=.3), rt), 1.0)
    box('ceiling', (10, 7, .04), (0, 0, H + .02), mat('BDK_Ceil', 0xe8e0cc, 0, .9), rt)
    wm = mat('BDK_Wall', 0xe8dcc0, 0, .85)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), []), ('w_e', (X1, Y0), (X1, Y1), [(1.5, 5.5, .9, 2.2)]), ('w_w', (X0, Y0), (X0, Y1), [(.5, 1.5, 0, 2.2)]), ('w_s', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    blinds = node('blinds', rt, (X1 - .08, 0, 2.2))
    for k in range(22): box(f'bl{k}', (.01, 4.0, .05), (0, 0, -k * .06), mat('BDK_Blind', 0xe8e4d8, .1, .5), blinds, rot=(0, .6, 0))
    plane_uv('outside', 8, 4, (X1 + 3, 0, 1.6), mat('BDK_Out', 0xb8c8d8, 0, .8, emit=0xd8e4f0, emit_s=1.5), rt, rot=(0, 0, -PI / 2))
    tex = mat('BDK_Grid', 0xffffff, 0, .45, tex=_tex('bdk_board.jpg', (512, 512), board_fn), coat=.4)
    allst = []
    for r in range(3):
        for c in range(3):
            x = -3.2 + c * 2.6; y = -2.0 + r * 1.7
            tb = node(f'table{r}{c}', rt, (x, y, 0))
            box(f'tb{r}{c}_t', (1.0, .7, .05), (0, 0, .7), mat('BDK_Table', 0x8a5a32, 0, .5, coat=.3), tb)
            for sx in (-1, 1):
                for sy in (-1, 1): stick(f'tb{r}{c}_l{sx}{sy}', (sx * .45, sy * .3, 0), (sx * .45, sy * .3, .7), .02, M_satin(), tb, 5)
            g, st = goban(f'gb{r}{c}', tb, (0, 0, .725), rr, rr.randint(20, 70), tex)
            allst += st[-6:]
            for sy in (-1, 1):
                ch = node(f'ch{r}{c}{sy}', tb, (0, sy * .65, 0), (0, 0, 0 if sy < 0 else PI))
                box(f'ch{r}{c}{sy}_s', (.42, .4, .04), (0, 0, .45), mat('BDK_Seat', 0x2a4a3a, 0, .6), ch)
                box(f'ch{r}{c}{sy}_b', (.42, .03, .4), (0, -.2, .7), mat('BDK_Seat', 0x2a4a3a, 0, .6), ch, rot=(.1, 0, 0))
                for sx in (-1, 1): stick(f'ch{r}{c}{sy}_l{sx}', (sx * .18, -.18, 0), (sx * .18, .18, .45), .012, M_satin(), ch, 4)
            if (r + c) % 3 == 0:
                lathe(f'cup{r}{c}', [(.0, 0), (.03, 0), (.035, .07)], (.4, .25, .725), mat('BDK_Cup', 0xf0ece4, 0, .3), tb, 10, close_top=False)
                lathe(f'dish{r}{c}', [(.0, 0), (.05, .0), (.06, .02)], (-.42, .25, .725), mat('BDK_Dish', 0x6a7a7a, .3, .3), tb, 12, close_top=False)
    # demonstration board on the north wall
    box('demo_frame', (2.0, .05, 2.0), (-2.6, Y1 - .1, 1.6), M_walnut(), rt)
    plane_uv('demo_grid', 1.9, 1.9, (-2.6, Y1 - .13, 1.6), tex, rt)
    for k in range(30):
        i, j = rr.randint(0, 18), rr.randint(0, 18)
        cyl(f'demo_s{k}', .045, .02, (-3.5 + i * .1, Y1 - .15, .7 + j * .1), mat('BDK_Black', 0x101010, 0, .2, coat=.8) if k % 2 else mat('BDK_White', 0xf0f0ea, 0, .2, coat=.8), rt, 12, rot=(PI / 2, 0, 0))
    sign('calli', ['手談'], .8, 1.4, (1.2, Y1 - .1, 1.7), (240, 230, 206), (30, 20, 16), rt, fs=220, emit=0, res=(300, 520))
    sign('club_sign', ['KURO기원  · 1판 3,000'], 2.6, .4, (3.4, Y1 - .1, 2.3), (120, 40, 30), (250, 230, 180), rt, fs=70, emit=.2, res=(800, 120))
    tv = node('tv', rt, (X0 + .2, -1.8, 2.0), (0, 0, PI / 2))
    box('tv_b', (1.3, .08, .75), (0, 0, 0), M_blackgloss(), tv)
    tvs = []
    for v in range(2):
        vn = node(f'tvv{v}', tv)
        plane_uv(f'tvp{v}', 1.22, .68, (0, -.045 - .003 * v, 0), mat(f'BDK_TV{v}', 0xffffff, 0, .4, tex=_tex(f'bdk_tv{v}.jpg', (640, 360), tv_fn(v)), emit=0xffffff, emit_tex=True, emit_s=1.2), vn)
        if v: vn.scale = OFF
        tvs.append((vn, v))
    vm = node('vending', rt, (X0 + .4, 2.6, 0), (0, 0, PI / 2))
    rbox('vm_b', (.8, .6, 1.7), (0, 0, .85), mat('BDK_Vend', 0xd82a2a, .2, .4), vm, .04)
    box('vm_win', (.6, .02, .8), (0, -.31, 1.15), glow('BDK_VendW', 0xfff0d8, 2), vm)
    urn = node('urn', rt, (3.8, 3.0, 0))
    box('urn_t', (.9, .5, .8), (0, 0, .4), M_walnut(), urn)
    lathe('urn_b', [(.0, 0), (.15, 0), (.15, .35), (.05, .4)], (0, 0, .8), M_chrome(), urn, 16)
    fan = node('fan', rt, (0, 0, H - .25))
    stick('fan_rod', (0, 0, 0), (0, 0, .25), .015, M_satin(), fan, 5)
    cyl('fan_hub', .1, .1, (0, 0, -.05), M_walnut(), fan, 12)
    for k in range(4): box(f'fan_b{k}', (.65, .12, .01), (.35 * math.cos(k * PI / 2), .35 * math.sin(k * PI / 2), -.05), M_walnut(), fan, rot=(0, 0, k * PI / 2))
    lights = node('lights', rt)
    for k in range(4): box(f'tube{k}', (1.4, .15, .03), (-3 + k * 2, 0, H - .03), glow('BDK_Tube', 0xfff4e4, 12), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, st in enumerate(allst): clip(st, 'stones', 'scale', [(0, OFF), (.5 + i * .09, OFF), (.55 + i * .09, (1, 1, .45)), (D_, (1, 1, .45))])
    clip(fan, 'fan', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 10 * PI))], linear=True)
    for vn, v in tvs: clip(vn, 'tv', 'scale', [(0, OFF if v else (1, 1, 1)), (3.0, OFF if v else (1, 1, 1)), (3.02, (1, 1, 1) if v else OFF), (D_, (1, 1, 1) if v else OFF)], linear=True)
    clip(blinds, 'blinds', 'scale', [(0, (1, 1, 1)), (1.0, (1, 1, 1)), (2.5, (1, 1, .4)), (D_, (1, 1, .4))])
    return rt

def rock_fn(im, d):
    W, H_ = im.size; rr = random.Random(2434); d.rectangle([0, 0, W, H_], fill=(96, 94, 86))
    for k in range(300):
        x = rr.randint(0, W); y = rr.randint(0, H_); r = rr.randint(8, 50)
        d.ellipse([x - r, y - r // 2, x + r, y + r // 2], fill=rr.choice([(80, 78, 70), (110, 108, 98), (70, 90, 54), (60, 80, 46)]))
    for k in range(60): x = rr.randint(0, W); d.line([(x, 0), (x + rr.randint(-30, 30), H_)], fill=(60, 58, 52), width=rr.randint(1, 3))

def fall_fn(im, d):
    W, H_ = im.size; rr = random.Random(2435); d.rectangle([0, 0, W, H_], fill=(200, 220, 228))
    for k in range(900):
        x = rr.randint(0, W); y = rr.randint(0, H_); d.line([(x, y), (x + rr.randint(-1, 1), y + rr.randint(20, 80))], fill=rr.choice([(240, 248, 250), (160, 190, 200), (255, 255, 255)]), width=rr.randint(1, 4))

def waterfall(rt):
    rr = random.Random(2436)
    rm = mat('WFP_Rock', 0xffffff, 0, .85, tex=_tex('wfp_rock.jpg', (512, 512), rock_fn))
    uv_box(box('valley', (60, 60, .1), (0, 0, -.05), mat('WFP_Ground', 0x4a5a36, 0, .9), rt), 4.0)
    # cliff wall at +y with a notch where the water falls
    for k in range(14):
        x = -14 + k * 2.2
        if abs(x) < 1.5: h = 14
        else: h = 15 + rr.uniform(-1, 4)
        uv_box(box(f'cliff{k}', (2.8, rr.uniform(5, 7), h), (x, 12 + rr.uniform(-.5, 1.2), h / 2 - .5), rm, rt, rot=(rr.uniform(-.06, .06), rr.uniform(-.05, .05), rr.uniform(-.25, .25))), 3.0)
        for j in range(3): box(f'cl_ledge{k}{j}', (2.6, .6, .25), (x, 9.2, rr.uniform(2, h - 2)), mat('WFP_Ledge', 0x5a6a3a, 0, .9), rt, rot=(0, rr.uniform(-.1, .1), 0))
    lip = rbox('lip', (3, 2.5, .8), (0, 9.8, 13.8), rm, rt, .3)
    # plunge pool
    pool = node('pool', rt)
    lathe('pool_bowl', [(.0, -2.5), (5.0, -2.0), (7.0, -.1), (7.2, 0)], (0, 3, 0), mat('WFP_Bed', 0x6a7a5a, 0, .8), pool, 32)
    cyl('pool_water', 7.0, .02, (0, 3, -.15), mat('WFP_Pool', 0x4a9a8a, .1, .08, coat=.6, alpha=.7), pool, 40)
    # stream out of the pool to -y
    box('stream', (2.6, 20, .02), (1.0, -12, -.12), mat('WFP_Water', 0x2a6a5a, .2, .03, coat=1, alpha=.85), rt)
    falls = node('falls', rt, (0, 9.4, 0))
    fm = mat('WFP_Fall', 0xffffff, 0, .2, tex=_tex('wfp_fall.jpg', (256, 1024), fall_fn), alpha=.85, emit=0xe8f4f8, emit_s=.25)
    for k in range(3):
        plane_uv(f'fall{k}', 2.2 - k * .3, 14, (k * .1 - .1, -.1 - k * .15, 7), fm, falls)
    mist = node('mist', rt, (0, 7.5, .3))
    for k in range(14): sphere(f'mist{k}', 1, (rr.uniform(-2.5, 2.5), rr.uniform(-2, 1), rr.uniform(0, 2.5)), mat('WFP_Mist', 0xf4f8fa, 0, 1, alpha=.045), mist, 10, 6, scale=(1.3, 1.0, .8))
    ripples = []
    for k in range(4):
        rp = node(f'ripple{k}', rt, (0, 7.0, -.12))
        torus(f'rp{k}', 1.0, .03, (0, 0, 0), mat('WFP_Foam', 0xf0f4f4, 0, .5, alpha=.6), rp, 32, 4)
        ripples.append((rp, k))
    for k in range(24):
        a = rr.uniform(0, 2 * PI); r = rr.uniform(6.5, 9)
        sphere(f'boulder{k}', rr.uniform(.6, 1.5), (r * math.cos(a), 3 + r * math.sin(a) * .8, .1), mat('WFP_Moss', (0x5a6a3a, 0x6a6a5a)[k % 2], 0, .85), rt, 12, 8, scale=(1.3, 1, .7))
    dk = node('deck', rt, (-7, -2, 0), (0, 0, .5))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'dk_post{sx}{sy}', (sx * 1.8, sy * 1.2, 0), (sx * 1.8, sy * 1.2, 1.6), .08, M_walnut(), dk, 6)
    box('dk_floor', (3.8, 2.6, .12), (0, 0, .6), M_walnut(), dk)
    for sy in (-1, 1): stick(f'dk_rail{sy}', (-1.8, sy * 1.2, 1.6), (1.8, sy * 1.2, 1.6), .04, M_walnut(), dk, 6)
    stick('dk_railf', (1.8, -1.2, 1.6), (1.8, 1.2, 1.6), .04, M_walnut(), dk, 6)
    sign('dk_sign', ['KURO 계곡 폭포 · 높이 14m'], 1.8, .35, (0, -1.25, 1.9), (90, 70, 46), (240, 236, 210), dk, fs=60, emit=0, res=(600, 110))
    br = node('ropebridge', rt, (1.0, -9, 0))
    for k in range(14): box(f'br_plank{k}', (3.4, .25, .05), (0, -1.6 + k * .25, 1.2 - .25 * math.sin(k / 13 * PI)), M_walnut(), br, rot=(0, 0, PI / 2 * 0))
    for sx in (-1, 1):
        for k in range(2):
            stick(f'br_post{sx}{k}', (sx * 1.7, -1.8 + k * 3.6, 0), (sx * 1.7, -1.8 + k * 3.6, 2.2), .07, M_walnut(), br, 6)
        pts = [(sx * 1.7, -1.8 + 3.6 * u, 2.1 - .35 * math.sin(u * PI)) for u in [i / 8 for i in range(9)]]
        for i in range(8): stick(f'br_rope{sx}{i}', pts[i], pts[i + 1], .02, mat('WFP_Rope', 0xc8a868, 0, .8), br, 4)
    br.rotation_euler = (0, 0, PI / 2)
    trees = []
    for k in range(14):
        sx = rr.choice((-1, 1)); x = sx * rr.uniform(9, 16); y = rr.uniform(-12, 9)
        tr = node(f'tree{k}', rt, (x, y, 0))
        h = rr.uniform(5, 9)
        stick(f'tr{k}_t', (0, 0, 0), (-sx * rr.uniform(.5, 1.5), 0, h), .2, mat('WFP_Bark', 0x4a3a2a, 0, .9), tr, 8)
        cr = node(f'tr{k}_c', tr, (-sx * 1.0, 0, h))
        for j in range(6): sphere(f'tr{k}_l{j}', rr.uniform(1.0, 1.6), (rr.uniform(-1.4, 1.4), rr.uniform(-1.4, 1.4), rr.uniform(-.4, 1.2)), mat(f'WFP_Leaf{j % 2}', (0x3a6a2a, 0x4a7a32)[j % 2], 0, .8), cr, 10, 6)
        trees.append(cr)
    for k in range(30):
        a = rr.uniform(0, 2 * PI); r = rr.uniform(7.5, 11)
        fn_ = node(f'fern{k}', rt, (r * math.cos(a), 3 + r * math.sin(a) * .8, 0))
        for j in range(5): box(f'fe{k}{j}', (.08, .7, .01), (.3 * math.cos(j * 1.25), .3 * math.sin(j * 1.25), .25), mat('WFP_Fern', 0x3a7a2a, 0, .7), fn_, rot=(.8, 0, j * 1.25 + PI / 2))
    lights = node('lights', rt)
    sphere('sun', 3, (-30, -40, 40), glow('WFP_Sun', 0xfff0d8, 3), lights, 10, 6)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(falls, 'falls', 'location', [(t / 10, (0, 9.4, -.6 * ((t % 5) / 5))) for t in range(61)], linear=True)
    clip(mist, 'mist', 'scale', [(t / 10, (1 + .15 * math.sin(t / 10 * 2), 1 + .1 * math.cos(t / 10 * 1.6), 1 + .25 * math.sin(t / 10 * 1.3))) for t in range(61)])
    for rp, k in ripples: clip(rp, 'ripples', 'scale', [(t / 10, ((1 + 4 * (((t / 10) + k * .5) % 2) / 2),) * 2 + (1,)) for t in range(61)], linear=True)
    for i, cr in enumerate(trees): clip(cr, 'trees', 'rotation_euler', [(t / 10, (.03 * math.sin(t / 10 * 1.2 + i), .02 * math.sin(t / 10 * 1.6 + i), 0)) for t in range(61)])
    return rt

for f in (baduk_club, waterfall): f.keep_origin = True
ASSETS = {'ka_set_baduk_club': baduk_club, 'ka_set_waterfall': waterfall}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
