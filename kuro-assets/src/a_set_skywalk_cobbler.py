"""Sets: a glass-floored suspension skywalk over a deep gorge, and a tiny street shoe-repair booth.
ka_set_skywalk: KURO 하늘길 출렁다리 (240 m span): a suspension footbridge with two tall steel pylons, main cables
  and hangers, a deck whose middle section has glass floor panels, side mesh railings, an entrance gate with a
  ticket kiosk, a gorge with steep rock walls, a river far below, pine trees on the rims and drifting clouds.
  Clips: 'illuminate', 'sway' (the deck sways), 'clouds', 'river' (the water flows), 'lights' (deck lights come on
  one by one), 'flags'.
ka_set_cobbler_booth: KURO 구두수선 (2 x 1.6 m booth on a pavement): a tiny metal booth with a front window, a
  shoe last on a stand, a polishing machine with spinning brushes, shelves of shoes and polish tins, a heel
  rack, a stool, a key-cutting machine, a price board, a small heater and a radio, with the pavement, a lamp post
  and a bus-stop sign outside.  Clips: 'illuminate', 'brush' (the polishing brushes spin), 'hammer' (a hammer
  taps on the last), 'radio' (the radio dial glows), 'heater' (the heater glows).
All names fictional.  run: python3 a_set_skywalk_cobbler.py [name ...]"""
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

def rock_fn(im, d):
    W, H_ = im.size; rr = random.Random(2481); d.rectangle([0, 0, W, H_], fill=(118, 110, 98))
    for k in range(420):
        x = rr.randint(0, W); y = rr.randint(0, H_); r = rr.randint(10, 60)
        d.ellipse([x - r, y - r * 2 // 3, x + r, y + r * 2 // 3], fill=rr.choice([(102, 96, 86), (132, 124, 110), (90, 84, 76), (140, 134, 122), (112, 106, 96)]))
    for k in range(50): x = rr.randint(0, W); d.line([(x, 0), (x + rr.randint(-60, 60), H_)], fill=(84, 78, 70), width=rr.randint(1, 2))
    for k in range(80):
        x = rr.randint(0, W); y = rr.randint(0, H_); d.ellipse([x - 10, y - 5, x + 10, y + 5], fill=(70, 96, 52))

def skywalk(rt):
    rr = random.Random(2482)
    L = 240.0; HD = 0.0   # deck level at z=0, gorge rims at z=0
    rm = mat('SKW_Rock', 0xffffff, 0, .85, tex=_tex('skw_rock2.jpg', (512, 512), rock_fn))
    for sy in (-1, 1):
        for k in range(12):
            x = -170 + k * 30
            uv_box(box(f'rim{sy}{k}', (32, 120, 140), (x, sy * (L / 2 + 60 + rr.uniform(-6, 6)), -70 + rr.uniform(-3, 2)), rm, rt, rot=(0, 0, rr.uniform(-.06, .06))), 12.0)
    # gorge side walls (between rims, under the bridge)
    for sx in (-1, 1):
        for k in range(8):
            y = -L / 2 + k * 34
            uv_box(box(f'gw{sx}{k}', (60, 36, 140), (sx * (78 + rr.uniform(-6, 6)), y, -86 + rr.uniform(-5, 5)), rm, rt, rot=(0, 0, rr.uniform(-.2, .2))), 12.0)
    river = node('river', rt)
    plane_uv('river_w', 30, 400, (0, 0, -150), mat('SKW_River', 0x3a7a8a, .2, .06, coat=1), river, rot=(-PI / 2, 0, 0))
    for k in range(20): box(f'foam{k}', (rr.uniform(1, 4), rr.uniform(3, 8), .05), (rr.uniform(-12, 12), -180 + k * 18, -149.9), mat('SKW_Foam', 0xe8f4f4, 0, .5, alpha=.7), river)
    # pylons
    stl = mat('SKW_Steel', 0xd84a2a, .5, .35, coat=.4)
    for sy in (-1, 1):
        for sx in (-1, 1):
            stick(f'py{sy}{sx}', (sx * 2.5, sy * L / 2, -2), (sx * 1.8, sy * L / 2, 34), .5, stl, rt, 10)
        for z in (10, 22, 33): box(f'py_x{sy}{z}', (4.6, .6, .8), (0, sy * L / 2, z), stl, rt)
    # main cables: parabola from pylon tops to deck middle
    hangers = []
    for sx in (-1, 1):
        pts = []
        for i in range(41):
            y = -L / 2 + L * i / 40; u = y / (L / 2)
            pts.append((sx * 1.8, y, 34 - 32 * (1 - u * u)))
        for i in range(40): stick(f'cab{sx}{i}', pts[i], pts[i + 1], .14, M_satin(), rt, 6)
        for i in range(1, 40): hangers.append(stick(f'hg{sx}{i}', pts[i], (sx * 1.25, pts[i][1], 1.1), .03, M_satin(), rt, 4))
        # back stays to anchors
        for sy in (-1, 1): stick(f'stay{sx}{sy}', (sx * 1.8, sy * L / 2, 34), (sx * 4, sy * (L / 2 + 40), 0), .14, M_satin(), rt, 6)
    deck = node('deck', rt)
    gl = mat('SKW_Glass', 0x9ad4e0, .1, .03, alpha=.25, coat=1, transm=.6)
    for i in range(80):
        y = -L / 2 + 1.5 + i * 3.0
        mid = abs(y) < 30
        box(f'dk{i}', (2.4, 2.95, .1), (0, y, 0), gl if mid else mat('SKW_Grate', 0x6a6e74, .7, .45), deck)
        if mid:
            for sx in (-1, 1): box(f'dkf{i}{sx}', (.08, 2.95, .14), (sx * 1.2, y, 0), M_satin(), deck)
        box(f'dkb{i}', (2.6, .12, .2), (0, y + 1.47, -.1), M_satin(), deck)
    for sx in (-1, 1):
        box(f'rail_top{sx}', (.06, L, .06), (sx * 1.25, 0, 1.1), M_satin(), deck)
        box(f'rail_mesh{sx}', (.01, L, 1.0), (sx * 1.25, 0, .55), mat('SKW_Mesh', 0x9aa0a6, .7, .4, alpha=.3), deck)
    dls = []
    for i in range(24):
        y = -L / 2 + 5 + i * 10
        for sx in (-1, 1):
            dl = sphere(f'dl{i}{sx}', .06, (sx * 1.2, y, .15), glow('SKW_Led', 0xfff0c8, 40), deck, 6, 4)
            dls.append((dl, i))
    # entrance gate + kiosk on the near rim
    gt = node('gate', rt, (0, -L / 2 - 14, 0))
    for sx in (-1, 1): box(f'gt_p{sx}', (.8, .8, 5), (sx * 3, 0, 2.5), M_walnut(), gt)
    box('gt_beam', (7.4, 1.0, .8), (0, 0, 5.3), M_walnut(), gt)
    sign('gt_sign', ['KURO 하늘길 출렁다리'], 6, 1.0, (0, -.55, 5.3), (90, 60, 34), (250, 236, 200), gt, fs=150, emit=0, res=(1100, 180))
    ks = node('kiosk', rt, (8, -L / 2 - 20, 0))
    rbox('ks_b', (3, 2.4, 2.6), (0, 0, 1.3), mat('SKW_Kiosk', 0xe8e4d8, 0, .6), ks, .05)
    box('ks_win', (2.0, .02, 1.0), (0, -1.21, 1.5), mat('SKW_Win', 0x203040, .1, .05, coat=1), ks)
    sign('ks_sign', ['매표소 · 성인 9,000'], 2.6, .4, (0, -1.22, 2.35), (40, 80, 140), (250, 250, 250), ks, fs=70, emit=0, res=(700, 110))
    box('path', (5, 30, .1), (0, -L / 2 - 15, -.04), mat('SKW_Path', 0x8a8478, 0, .9), rt)
    flags = []
    for k in range(6):
        fp = node(f'flag{k}', rt, ((-1) ** k * 4, -L / 2 - 6 - (k // 2) * 4, 0))
        stick(f'fp{k}', (0, 0, 0), (0, 0, 4), .04, M_satin(), fp, 5)
        fg = node(f'fg{k}', fp, (0, 0, 3.5))
        box(f'fgc{k}', (.02, 1.2, .8), (0, .6, 0), mat(f'SKW_Flag{k % 3}', (0xd82a2a, 0x2a6ad8, 0xf0c020)[k % 3], 0, .7, double=True), fg)
        flags.append((fg, k))
    for k in range(60):
        sy = rr.choice((-1, 1)); x = rr.uniform(-160, 160); y = sy * rr.uniform(L / 2 + 8, L / 2 + 80)
        if abs(x) < 8 and abs(y) < L / 2 + 30: continue
        tr = node(f'pine{k}', rt, (x, y, 0))
        h = rr.uniform(8, 14)
        stick(f'pn{k}_t', (0, 0, 0), (0, 0, h), .3, mat('SKW_Bark', 0x5a4030, 0, .9), tr, 6)
        for j in range(4): cyl(f'pn{k}_c{j}', 2.6 - j * .55, 2.6, (0, 0, h * .45 + j * 1.8), mat('SKW_Pine', 0x2a4a2a, 0, .85), tr, 10, r2=.2)
    clouds = node('clouds', rt)
    for k in range(10):
        c = node(f'cloud{k}', clouds, (rr.uniform(-300, 300), rr.uniform(-300, 300), rr.uniform(45, 95)))
        for j in range(5): sphere(f'cl{k}{j}', rr.uniform(8, 16), (j * 10 - 20, rr.uniform(-5, 5), rr.uniform(-3, 3)), mat('SKW_Cloud', 0xffffff, 0, 1, alpha=.6), c, 10, 6, scale=(1.5, 1, .5))
    lights = node('lights', rt)
    sphere('sun', 6, (-200, -260, 260), glow('SKW_Sun', 0xfff0d8, 3), lights, 10, 6)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(deck, 'sway', 'rotation_euler', [(t / 10, (0, .004 * math.sin(t / 10 * 1.6), 0)) for t in range(61)])
    clip(clouds, 'clouds', 'location', [(0, (0, 0, 0)), (D_, (20, 4, 0))], linear=True)
    clip(river, 'river', 'location', [(0, (0, 0, 0)), (D_, (0, 18, 0))], linear=True)
    for dl, i in dls: clip(dl, 'lights', 'scale', [(0, OFF), (.5 + i * .15, OFF), (.55 + i * .15, (1, 1, 1)), (D_, (1, 1, 1))])
    for fg, k in flags: clip(fg, 'flags', 'rotation_euler', [(t / 10, (0, 0, .3 * math.sin(t / 10 * 3 + k))) for t in range(61)])
    return rt

def price_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 246, 230))
    f = ImageFont.truetype(FK, 34); f2 = ImageFont.truetype(FK, 26)
    d.text((16, 10), 'KURO 구두수선', fill=(160, 30, 30), font=f)
    rows = [('구두 광택', '5,000'), ('굽 교체', '12,000'), ('밑창 수선', '25,000'), ('지퍼 수선', '10,000'), ('열쇠 복사', '3,000')]
    for i, (a, b) in enumerate(rows):
        d.text((20, 64 + i * 40), a, fill=(30, 30, 30), font=f2); d.text((W - 150, 64 + i * 40), b, fill=(30, 30, 30), font=f2)

def shoe(name, parent, loc, col, rz=0, s=1.0):
    g = node(name, parent, loc, (0, 0, rz))
    m = mat(f'COB_Shoe{col:06x}', col, .1, .3, coat=.7)
    sphere(f'{name}_toe', .045 * s, (0, -.08 * s, .035 * s), m, g, 10, 6, scale=(1, 1.4, .7))
    rbox(f'{name}_body', (.09 * s, .16 * s, .07 * s), (0, .02 * s, .04 * s), m, g, .025 * s)
    box(f'{name}_sole', (.095 * s, .27 * s, .015 * s), (0, -.02 * s, .0075 * s), M_blackmatte(), g)
    box(f'{name}_heel', (.07 * s, .06 * s, .03 * s), (0, .08 * s, .015 * s), M_blackmatte(), g)
    return g

def cobbler_booth(rt):
    rr = random.Random(2483)
    uv_box(box('pavement', (12, 8, .12), (0, -1.5, -.06), mat('COB_Pave', 0xffffff, 0, .8, tex=_tex('cob_pave.jpg', (512, 512), tile_tex((168, 160, 150), (130, 124, 116), 10))), rt), 1.0)
    box('curb', (12, .2, .18), (0, -4.6, .03), mat('COB_Curb', 0xb0aca4, 0, .8), rt)
    box('road', (12, 8, .05), (0, -8.7, -.1), mat('COB_Road', 0x2a2a2e, 0, .85), rt)
    bm = mat('COB_Booth', 0x2a6a4a, .5, .4)
    bt = node('booth', rt)
    W_, D_b, H = 2.0, 1.6, 2.2
    box('bt_floor', (W_, D_b, .06), (0, 0, .03), mat('COB_BFloor', 0x6a5a4a, 0, .7), bt)
    box('bt_roof', (W_ + .2, D_b + .2, .08), (0, 0, H + .04), bm, bt)
    box('bt_back', (W_, .04, H), (0, D_b / 2, H / 2), bm, bt)
    for sx in (-1, 1): box(f'bt_side{sx}', (.04, D_b, H), (sx * W_ / 2, 0, H / 2), bm, bt)
    box('bt_front_lo', (W_, .04, .9), (0, -D_b / 2, .45), bm, bt)
    box('bt_front_hi', (W_, .04, .2), (0, -D_b / 2, H - .1), bm, bt)
    box('bt_glass', (W_ - .1, .01, 1.1), (0, -D_b / 2, 1.45), mat('COB_Glass', 0xd0e0e8, .1, .03, alpha=.08), bt)
    sign('bt_sign', ['구두수선 · 열쇠'], W_ + .2, .35, (0, -D_b / 2 - .12, H + .25), (250, 240, 210), (160, 30, 30), bt, fs=90, emit=.4, res=(700, 120))
    box('bt_counter', (W_ - .1, .3, .04), (0, -D_b / 2 + .15, .92), M_walnut(), bt)
    # last stand with shoe + hammer
    ls = node('last', bt, (-.2, -.1, 0))
    stick('ls_post', (0, 0, .06), (0, 0, .8), .03, M_satin(), ls, 6)
    box('ls_iron', (.08, .22, .05), (0, 0, .82), M_blackmatte(), ls)
    shoe('ls_shoe', ls, (0, 0, .845), 0x3a2210, PI)
    hammer = node('hammer', ls, (.12, .05, .95), (0, -.6, 0))
    stick('hm_h', (0, 0, 0), (.22, 0, 0), .012, M_walnut(), hammer, 5)
    box('hm_head', (.04, .03, .09), (.22, 0, .0), M_chrome(), hammer)
    # polishing machine
    pm = node('polisher', bt, (.6, .45, 0))
    box('pm_body', (.4, .35, .7), (0, 0, .35), mat('COB_Mach', 0x6a7a8a, .5, .4), pm)
    brushes = []
    for sx in (-1, 1):
        br = node(f'brush{sx}', pm, (sx * .3, 0, .85))
        cyl(f'br{sx}_c', .07, .14, (-sx * .07, 0, 0), mat('COB_Brush', (0x2a1a10, 0x8a6a4a)[sx > 0], 0, .95), br, 14, rot=(0, PI / 2, 0))
        stick(f'br{sx}_ax', (0, 0, 0), (-sx * .2, 0, 0), .01, M_chrome(), br, 4)
        brushes.append(br)
    box('pm_motor', (.25, .2, .2), (0, 0, .82), mat('COB_Mach', 0x6a7a8a, .5, .4), pm)
    # shelves with shoes and polish tins
    for r in range(3):
        box(f'shelf{r}', (W_ - .1, .25, .02), (0, D_b / 2 - .14, 1.1 + r * .32), M_walnut(), bt)
        for c in range(5):
            col = rr.choice((0x1a1a1a, 0x3a2210, 0x6a3a1a, 0x8a1a1a, 0x2a2a3a))
            if r < 2: shoe(f'sh{r}{c}', bt, (-.75 + c * .37, D_b / 2 - .14, 1.115 + r * .32), col, PI / 2 * (1 if c % 2 else -1) * 0 + PI, .9)
            else:
                for j in range(3): cyl(f'tin{c}{j}', .03, .02, (-.8 + c * .38 + j * .07, D_b / 2 - .14, 1.12 + r * .32), mat(f'COB_Tin{j}', (0xc8a020, 0x2a2a2a, 0x8a1a1a)[j], .6, .3), bt, 12)
    for k in range(6): box(f'heel{k}', (.05, .06, .04), (-.85 + k * .09, -D_b / 2 + .2, .96), M_blackmatte(), bt)
    st = node('stool', bt, (-.3, .35, 0))
    cyl('st_seat', .16, .04, (0, 0, .45), mat('COB_Seat', 0x8a2a2a, 0, .6), st, 16)
    for k in range(3): stick(f'st_l{k}', (0, 0, .45), (.15 * math.cos(k * 2.1), .15 * math.sin(k * 2.1), .06), .012, M_satin(), st, 4)
    kc = node('keycutter', bt, (-.7, -.5, .94))
    box('kc_b', (.25, .18, .15), (0, 0, .075), mat('COB_Key', 0x3a5a8a, .5, .4), kc)
    cyl('kc_w', .04, .02, (0, -.09, .12), M_chrome(), kc, 12, rot=(PI / 2, 0, 0))
    for k in range(12): box(f'keyhook{k}', (.01, .02, .05), (-.9 + k * .05, D_b / 2 - .03, 2.0), M_chrome(), bt)
    plane_uv('price', .7, .55, (-W_ / 2 + .03, .1, 1.6), mat('COB_Price', 0xffffff, 0, .7, tex=_tex('cob_price.jpg', (420, 330), price_fn)), bt, rot=(0, 0, PI / 2))
    ht = node('heater', bt, (.75, -.3, .06))
    box('ht_b', (.25, .12, .35), (0, 0, .175), M_satin(), ht)
    hgl = node('heater_glow', ht)
    for k in range(3): box(f'ht_bar{k}', (.2, .01, .02), (0, -.065, .1 + k * .08), glow('COB_Heat', 0xff6a20, 20), hgl)
    rd = node('radio', bt, (.4, -.6, .94))
    rbox('rd_b', (.25, .1, .14), (0, 0, .07), mat('COB_Radio', 0x8a6a4a, 0, .6), rd, .02)
    rgl = node('radio_glow', rd)
    box('rd_dial', (.1, .005, .03), (.05, -.051, .08), glow('COB_Dial', 0xffd890, 8), rgl)
    lp = node('lamppost', rt, (2.2, -3.8, 0))
    stick('lp_pole', (0, 0, 0), (0, 0, 5), .07, M_satin(), lp, 8)
    box('lp_head', (.6, .25, .12), (-.25, 0, 5.0), M_satin(), lp)
    bs = node('busstop', rt, (-2.6, -4.0, 0))
    stick('bs_pole', (0, 0, 0), (0, 0, 2.6), .04, M_satin(), bs, 6)
    sign('bs_sign', ['KURO 시장앞', '정류장'], .55, .7, (0, -.05, 2.4), (30, 90, 170), (250, 250, 250), bs, fs=60, emit=0, res=(200, 260))
    plane_uv('shopfront', 12, 4, (0, 1.2, 2), mat('COB_Shops', 0x5a544c, 0, .8), rt)
    for k in range(4):
        box(f'shopwin{k}', (2.2, .02, 1.6), (-4.8 + k * 3.2 + (1.6 if k > 1 else 0) * 0, 1.18, 1.3), mat('COB_ShopWin', 0x2a3440, .1, .05, coat=1, emit=0xffe8c8, emit_s=.4), rt)
        sign(f'shopsign{k}', [('KURO 떡집', 'KURO 약국', 'KURO 정육', 'KURO 반찬')[k]], 2.2, .4, (-4.8 + k * 3.2, 1.17, 2.5), (250, 246, 236), (30, 60, 130), rt, fs=70, emit=.2, res=(500, 100))
    lights = node('lights', rt)
    box('bt_tube', (1.2, .08, .03), (0, 0, H - .04), glow('COB_Tube', 0xfff4e0, 30), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for br in brushes: clip(br, 'brush', 'rotation_euler', [(0, (0, 0, 0)), (D_, (40 * PI, 0, 0))], linear=True)
    clip(hammer, 'hammer', 'rotation_euler', [(t / 10, (0, -.6 + .5 * abs(math.sin(t / 10 * 5)), 0)) for t in range(61)])
    clip(rgl, 'radio', 'scale', [(t / 10, (1, 1, 1) if t % 8 else (.6, .6, .6)) for t in range(61)], linear=True)
    clip(hgl, 'heater', 'scale', [(0, OFF), (.8, OFF), (1.6, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

for f in (skywalk, cobbler_booth): f.keep_origin = True
ASSETS = {'ka_set_skywalk': skywalk, 'ka_set_cobbler_booth': cobbler_booth}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
