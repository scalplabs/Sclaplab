"""Sets: a pottery studio, and a terraced green tea plantation.
ka_set_pottery_studio: KURO 도예공방 (9 x 7 m): three potter's wheels with stools and clay on them, shelves of drying
  and glazed pots, a glaze table with buckets, a wedging bench, an electric kiln with a dial, a sink, big north
  windows and hanging bulbs.  Clips: 'illuminate', 'wheels' (the wheel heads spin and the pots rise),
  'kiln' (the kiln glows), 'bulbs' (the bulbs sway).
ka_set_tea_field: KURO 녹차밭 (40 x 30 m): curved rows of clipped tea bushes rising up a hillside in terraces, a
  path between them, a lookout deck, a stand of cedars, frost fans on poles and a misty valley.  Clips:
  'illuminate', 'fans' (the frost fans turn), 'mist' (the mist drifts), 'cedars' (the cedars sway).
All names fictional.  run: python3 a_set_pottery_teafield.py [name ...]"""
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

def concrete_fn(im, d):
    W, H_ = im.size; rr = random.Random(2331); d.rectangle([0, 0, W, H_], fill=(150, 146, 140))
    for k in range(3000):
        x = rr.randint(0, W); y = rr.randint(0, H_); r = rr.randint(1, 6); v = rr.randint(120, 175)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(v, v - 3, v - 8))
    for k in range(40):
        x = rr.randint(0, W); y = rr.randint(0, H_); r = rr.randint(6, 30)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(176, 160, 140))

POT_PROFILES = (
    [(.0, 0), (.06, 0), (.09, .06), (.08, .14), (.05, .18), (.055, .2)],
    [(.0, 0), (.05, 0), (.1, .04), (.11, .08), (.1, .1)],
    [(.0, 0), (.04, 0), (.07, .08), (.09, .18), (.06, .26), (.035, .3), (.045, .32)],
    [(.0, 0), (.06, 0), (.07, .02), (.09, .1), (.095, .12)],
)

def pottery_studio(rt):
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3.5, 3.5, 3.2
    rr = random.Random(2332)
    uv_box(box('floor', (9, 7, .04), (0, 0, -.02), mat('PTR_Floor', 0xffffff, 0, .8, tex=_tex('ptr_floor.jpg', (512, 512), concrete_fn)), rt), 2.0)
    box('ceiling', (9, 7, .04), (0, 0, H + .02), mat('PTR_Ceil', 0xe8e4dc, 0, .9), rt)
    wm = mat('PTR_Wall', 0xece6da, 0, .85)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), [(1.0, 4.0, .9, 2.8), (5.0, 8.0, .9, 2.8)]), ('w_e', (X1, Y0), (X1, Y1), []), ('w_w', (X0, Y0), (X0, Y1), [(2.5, 3.5, 0, 2.2)]), ('w_s', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    for k, x in enumerate((-2.0, 2.0)):
        box(f'win{k}', (3.0, .02, 1.9), (x, Y1, 1.85), mat('PTR_Glass', 0xd8e4e8, 0, .05, alpha=.15), rt)
        for j in range(1, 3): box(f'win{k}_m{j}', (.04, .06, 1.9), (x - 1.5 + j * 1.0, Y1, 1.85), M_blackmatte(), rt)
        box(f'win{k}_t', (3.0, .06, .04), (x, Y1, 1.85), M_blackmatte(), rt)
    plane_uv('garden', 30, 8, (0, Y1 + 6, 3), mat('PTR_Garden', 0x6a9a4a, 0, .9), rt)
    sign('studio_sign', ['KURO 도예공방', '물레 · 핸드빌딩 · 소성'], 2.2, .6, (X1 - .09, -1.5, 2.4), (236, 230, 218), (90, 60, 40), rt, rot=(0, 0, -PI / 2), fs=60, emit=0, res=(700, 190))
    clay = mat('PTR_Clay', 0x9a6a4a, 0, .35, coat=.4)
    wheels = []; pots = []
    for k in range(3):
        x = -2.8 + k * 2.4; wg = node(f'wheel{k}', rt, (x, -.6, 0))
        rbox(f'wh{k}_base', (.6, .7, .45), (0, 0, .22), mat('PTR_Wheel', 0x3a6a8a, .3, .4, coat=.4), wg, .08)
        lathe(f'wh{k}_tray', [(.0, 0), (.34, 0), (.36, .1)], (0, 0, .45), mat('PTR_Tray', 0xd8d4cc, 0, .5), wg, 20, close_top=False)
        head = node(f'wh{k}_head', wg, (0, 0, .5))
        cyl(f'wh{k}_disc', .18, .03, (0, 0, 0), M_satin(), head, 20)
        pg = node(f'wh{k}_pot', head, (0, 0, .03))
        lathe(f'wh{k}_clay', POT_PROFILES[k % 4], (0, 0, 0), clay, pg, 20)
        wheels.append(head); pots.append(pg)
        box(f'wh{k}_pedal', (.2, .25, .05), (.35, -.2, .03), M_blackmatte(), wg)
        st = node(f'stool{k}', rt, (x, -1.25, 0))
        cyl(f'st{k}_s', .18, .05, (0, 0, .48), M_walnut(), st, 14)
        for j in range(3):
            a = j * 2 * PI / 3; stick(f'st{k}_l{j}', (.16 * math.cos(a), .16 * math.sin(a), 0), (.1 * math.cos(a), .1 * math.sin(a), .48), .018, M_walnut(), st, 5)
        cyl(f'wh{k}_bucket', .12, .22, (-.45, .1, 0), mat('PTR_Bucket', 0xd8d4cc, 0, .5), wg, 14)
        stick(f'wh{k}_sponge', (-.45, .1, .2), (-.4, .1, .23), .03, mat('PTR_Sponge', 0xe8d040, 0, .9), wg, 5)
    # shelves along east wall
    glazes = (0x3a6a8a, 0xd8d0c0, 0x6a8a5a, 0x8a3a2a, 0x2a2a30, 0xc8a060, 0x9ab8c0)
    for s in range(2):
        sh = node(f'shelf{s}', rt, (X1 - .35, -1.6 + s * 2.4, 0), (0, 0, PI / 2))
        for z in (.4, .9, 1.4, 1.9): box(f'sh{s}_{z}', (2.0, .4, .03), (0, 0, z), M_walnut(), sh)
        for sx in (-1, 1): box(f'sh{s}_side{sx}', (.04, .4, 2.0), (sx * 1.0, 0, 1.0), M_walnut(), sh)
        for z in (.4, .9, 1.4, 1.9):
            for j in range(6):
                pr = POT_PROFILES[rr.randrange(4)]; sc = rr.uniform(.7, 1.1)
                c = glazes[rr.randrange(len(glazes))] if z > .5 else 0xb89a80
                p = lathe(f'sh{s}_p{z}_{j}', pr, (-.8 + j * .32, 0, z + .015), mat(f'PTR_Glaze{c:06x}', c, 0, .2 if z > .5 else .7, coat=.8 if z > .5 else 0), sh, 16)
                p.scale = (sc, sc, sc)
    gt = node('glaze_table', rt, (-3.0, 2.3, 0))
    box('gt_top', (2.4, .9, .05), (0, 0, .85), M_walnut(), gt)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'gt_leg{sx}{sy}', (.05, .05, .83), (sx * 1.1, sy * .4, .42), M_walnut(), gt)
    for k in range(5):
        cyl(f'glb{k}', .14, .3, (-.9 + k * .45, 0, 0), mat('PTR_Bucket', 0xd8d4cc, 0, .5), gt, 14)
        cyl(f'glz{k}', .13, .01, (-.9 + k * .45, 0, .29), mat(f'PTR_Glaze{glazes[k]:06x}', glazes[k], 0, .2, coat=.8), gt, 14)
    for k in range(4):
        pr = POT_PROFILES[k]; lathe(f'gt_bisque{k}', pr, (-.8 + k * .5, 0, .875), mat('PTR_Bisque', 0xe8dccc, 0, .7), gt, 16)
    wb = node('wedging', rt, (0, 2.6, 0))
    box('wb_top', (1.6, .8, .12), (0, 0, .82), mat('PTR_Plaster', 0xf0ece4, 0, .8), wb)
    box('wb_base', (1.5, .7, .76), (0, 0, .38), M_walnut(), wb)
    for k in range(3): rbox(f'clay_block{k}', (.3, .2, .18), (-.4 + k * .4, 0, .97), clay, wb, .04)
    kl = node('kiln', rt, (X0 + .8, -2.4, 0))
    lathe('kl_body', [(.5, 0), (.5, 1.1), (.0, 1.12)], (0, 0, .12), mat('PTR_Kiln', 0xa8acb0, .7, .35), kl, 12)
    cyl('kl_lid', .52, .08, (0, 0, 1.22), mat('PTR_Kiln', 0xa8acb0, .7, .35), kl, 12)
    for k in range(4): stick(f'kl_leg{k}', (.35 * math.cos(k * PI / 2), .35 * math.sin(k * PI / 2), 0), (.35 * math.cos(k * PI / 2), .35 * math.sin(k * PI / 2), .12), .03, M_blackmatte(), kl, 5)
    box('kl_ctrl', (.3, .1, .4), (.0, -.55, .8), M_blackmatte(), kl)
    kg = node('kiln_glow', kl)
    box('kl_led', (.08, .01, .04), (0, -.61, .92), glow('PTR_KilnLED', 0xff3020, 20), kg)
    torus('kl_band', .51, .02, (0, 0, .6), glow('PTR_KilnBand', 0xff6a20, 4), kg, 24, 4)
    kg.scale = OFF
    sk = node('sink', rt, (X0 + .45, .4, 0))
    box('sk_b', (.6, 1.2, .85), (0, 0, .42), mat('PTR_Sink', 0xd8d4cc, 0, .4), sk)
    stick('sk_tap', (-.2, 0, .85), (-.05, 0, 1.15), .02, M_chrome(), sk, 6)
    bulbs = []
    for k in range(4):
        bg = node(f'bulb{k}', rt, (-3 + k * 2, .2, H))
        stick(f'bl{k}_c', (0, 0, 0), (0, 0, -.9), .005, M_blackmatte(), bg, 3)
        lathe(f'bl{k}_shade', [(.0, 0), (.16, -.14)], (0, 0, -.9), mat('PTR_Shade', 0x2a2a2e, .3, .5, double=True), bg, 14, close_top=False)
        sphere(f'bl{k}_b', .05, (0, 0, -.96), glow('PTR_Bulb', 0xffd8a0, 18), bg, 8, 6)
        bulbs.append(bg)
    lights = node('lights', rt)
    for k in range(2): box(f'sky{k}', (2.8, 1.6, .02), (-2 + k * 4, Y1 + .3, 1.85), glow('PTR_Sky', 0xf4f8ff, 6), lights, rot=(PI / 2, 0, 0))
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, h in enumerate(wheels): clip(h, 'wheels', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 40 + i * 6))], linear=True)
    for i, p in enumerate(pots): clip(p, 'wheels', 'scale', [(0, (1.3, 1.3, .5)), (.3, (1.3, 1.3, .5)), (1.2, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(kg, 'kiln', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, bg in enumerate(bulbs): clip(bg, 'bulbs', 'rotation_euler', [(t / 10, (.03 * math.sin(t / 10 * 1.4 + i), .02 * math.sin(t / 10 * 1.9 + i), 0)) for t in range(61)])
    return rt

def tea_field(rt):
    rr = random.Random(2333)
    uv_box(box('ground', (80, 70, .1), (0, 0, -.05), mat('GTF_Soil', 0x6a5a3a, 0, .95), rt), 4.0)
    tm = [mat(f'GTF_Tea{k}', c, 0, .65) for k, c in enumerate((0x3a7a2a, 0x4a8a32, 0x2e6a22))]
    # terraces: each row is a curved hedge following an arc; rows climb toward +y
    for r in range(14):
        y0 = -10 + r * 1.8; z0 = max(0, r - 2) * .55
        if z0 > 0: box(f'terr{r}', (40, 1.8, z0), (0, y0, z0 / 2), mat('GTF_Soil', 0x6a5a3a, 0, .95), rt)
        n = 64
        for k in range(n):
            u = k / (n - 1); x = -18 + 36 * u; y = y0 + 1.2 * math.sin(u * PI * 1.6 + r * .3)
            if abs(x - 2) < 1.1: continue    # path gap
            sphere(f'tea{r}_{k}', .7, (x, y, z0 + .42), tm[(r + k // 5) % 3], rt, 10, 6, scale=(.75, .85, .7))
    for r in range(13):
        y0 = -10 + r * 1.8; z0 = max(0, r - 2) * .55
        box(f'step{r}', (2.0, 1.8, .1), (2, y0 + .9, z0 + .05), mat('GTF_Path', 0xb8a888, 0, .9), rt)
    dk = node('deck', rt, (12, 18, 0))
    zd = 11 * .55
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'dk_post{sx}{sy}', (sx * 2, sy * 1.5, 0), (sx * 2, sy * 1.5, zd + 1.0), .1, M_walnut(), dk, 8)
    box('dk_floor', (4.4, 3.4, .15), (0, 0, zd), M_walnut(), dk)
    for sx in (-1, 1): stick(f'dk_rail{sx}', (sx * 2, -1.5, zd + 1.0), (sx * 2, 1.5, zd + 1.0), .04, M_walnut(), dk, 6)
    stick('dk_rail_f', (-2, -1.5, zd + 1.0), (2, -1.5, zd + 1.0), .04, M_walnut(), dk, 6)
    sign('dk_sign', ['KURO 녹차밭 전망대'], 2.4, .35, (0, -1.56, zd + 1.25), (90, 70, 46), (240, 236, 210), dk, fs=70, emit=0, res=(700, 110))
    fans = []
    for k in range(5):
        x = -14 + k * 7; r = 3 + k * 2; y = -10 + r * 1.8; z0 = max(0, r - 2) * .55
        stick(f'fan_pole{k}', (x, y - .9, z0), (x, y - .9, z0 + 7), .07, M_satin(), rt, 6)
        fg = node(f'fan{k}', rt, (x, y - 1.1, z0 + 7), (-.3, 0, 0))
        cyl(f'fan_hub{k}', .12, .25, (0, 0, 0), M_satin(), fg, 10, rot=(PI / 2, 0, 0))
        bl = node(f'fan_bl{k}', fg)
        for j in range(3): box(f'fan_b{k}{j}', (.15, .02, 1.6), (0, -.05, 0), M_satin(), bl, rot=(0, j * 2 * PI / 3, 0)).location = (.8 * math.sin(j * 2 * PI / 3), -.05, .8 * math.cos(j * 2 * PI / 3))
        fans.append(bl)
    cedars = []
    for k in range(14):
        x = rr.choice((-1, 1)) * rr.uniform(20, 28); y = rr.uniform(-5, 22)
        z = max(0, int((y + 10) / 1.8) - 2) * .55 if abs(x) < 20 else 0
        cg = node(f'cedar{k}', rt, (x, y, z))
        h = rr.uniform(9, 14)
        stick(f'cd{k}_t', (0, 0, 0), (0, 0, h), .25, mat('GTF_Bark', 0x4a3424, 0, .9), cg, 8)
        cr = node(f'cd{k}_c', cg)
        lathe(f'cd{k}_crown', [(1.8, h * .25), (1.2, h * .6), (0, h * 1.05)], (0, 0, 0), mat('GTF_Cedar', 0x24442a, 0, .85), cr, 10)
        cedars.append(cr)
    for k in range(8): sphere(f'ridge{k}', 1, (-50 + k * 14, 45, 0), mat('GTF_Ridge', 0x4a6a4a, 0, .9), rt, 16, 8, scale=(10, 6, rr.uniform(10, 16)))
    plane_uv('valley', 200, 60, (0, -42, -2), mat('GTF_Valley', 0x6a8a5a, 0, .9), rt, rot=(-PI / 2, 0, 0))
    mist = node('mist', rt)
    for k in range(10): sphere(f'mist{k}', 1, (-30 + k * 7, -22 + rr.uniform(-3, 3), 1.5), mat('GTF_Mist', 0xf0f4f4, 0, 1, alpha=.12), mist, 12, 8, scale=(6, 3, 1.2))
    lights = node('lights', rt)
    sphere('sun', 3, (-40, 60, 30), glow('GTF_Sun', 0xfff0d0, 3), lights, 10, 6)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, bl in enumerate(fans): clip(bl, 'fans', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 8 * PI + i, 0))], linear=True)
    clip(mist, 'mist', 'location', [(0, (0, 0, 0)), (D_, (3, 1, .3))], linear=True)
    for i, cr in enumerate(cedars): clip(cr, 'cedars', 'rotation_euler', [(t / 10, (.02 * math.sin(t / 10 * 1.2 + i), .015 * math.sin(t / 10 * 1.6 + i), 0)) for t in range(61)])
    return rt

for f in (pottery_studio, tea_field): f.keep_origin = True
ASSETS = {'ka_set_pottery_studio': pottery_studio, 'ka_set_tea_field': tea_field}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
