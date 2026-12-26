"""Sets: a grand hotel lobby and a traditional wedding greeting room (pyebaek-sil).
ka_set_hotel_lobby: THE KURO 호텔 lobby (20 x 14 m, 7 m high): marble floor with an inlaid medallion, gold-trimmed
  columns, a tiered crystal chandelier, the reception counter with a backlit onyx wall and logo, a revolving door,
  a lounge with sofas, armchairs and a coffee table, a grand piano, a flower centrepiece table, a brass bell cart and
  concierge desk.  Clips: 'illuminate', 'revolve' (the revolving door turns), 'sparkle' (the chandelier crystals
  twinkle), 'cart' (the bell cart rolls across).
ka_set_pyebaek: KURO 웨딩홀 폐백실 (6 x 5 m): a ten-panel peony folding screen, a low lacquer table laid with dates,
  chestnuts, rice cakes, a wooden pair of wedding ducks, a dried-fish platter, a candle pair, embroidered floor
  cushions, silk lanterns and a wooden lattice wall.  Clips: 'illuminate', 'throw' (dates and chestnuts arc into the
  bride's skirt cloth), 'candles' (the candle flames flicker), 'lantern' (the lanterns sway).
All names fictional.  run: python3 a_set_hotellobby_pyebaek.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont, ImageDraw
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

def marble_fn(base, vein):
    def fn(im, d):
        W, H_ = im.size; rr = random.Random(sum(base)); d.rectangle([0, 0, W, H_], fill=base)
        for _ in range(26):
            x, y = rr.uniform(0, W), rr.uniform(0, H_); pts = [(x, y)]
            for _ in range(30): x += rr.uniform(-12, 24); y += rr.uniform(-10, 10); pts.append((x % W, y % H_))
            for a, b in zip(pts, pts[1:]):
                if abs(a[0] - b[0]) < 60 and abs(a[1] - b[1]) < 60: d.line([a, b], fill=vein, width=rr.choice((1, 1, 2)))
        for i in range(0, W, W // 2): d.line([(i, 0), (i, H_)], fill=tuple(max(0, c - 30) for c in base), width=2)
        for j in range(0, H_, H_ // 2): d.line([(0, j), (W, j)], fill=tuple(max(0, c - 30) for c in base), width=2)
    return fn

def medal_fn(im, d):
    W, H_ = im.size; cx, cy = W / 2, H_ / 2
    d.rectangle([0, 0, W, H_], fill=(236, 230, 220))
    for r, c in ((W * .48, (60, 50, 44)), (W * .44, (236, 228, 214)), (W * .38, (150, 110, 60)), (W * .34, (236, 228, 214))):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
    for k in range(16):
        a = k * PI / 8; a2 = a + PI / 16; a3 = a - PI / 16
        d.polygon([(cx, cy), (cx + W * .33 * math.cos(a2), cy + W * .33 * math.sin(a2)), (cx + W * .33 * math.cos(a), cy + W * .33 * math.sin(a)) if False else (cx + W * .3 * math.cos(a), cy + W * .3 * math.sin(a)), (cx + W * .33 * math.cos(a3), cy + W * .33 * math.sin(a3))], fill=((60, 50, 44), (150, 110, 60))[k % 2])
    d.ellipse([cx - W * .08, cy - W * .08, cx + W * .08, cy + W * .08], fill=(150, 110, 60))

def hotel_lobby(rt):
    X0, X1, Y0, Y1, H = -10, 10, -7, 7, 7.0
    rr = random.Random(193)
    fl = mat('HL_Floor', 0xffffff, 0, .08, tex=_tex('hl_floor.jpg', (512, 512), marble_fn((236, 230, 222), (180, 170, 160))), coat=1)
    uv_box(box('floor', (20, 14, .04), (0, 0, -.02), fl, rt), 2.0)
    cyl('medallion', 2.6, .005, (0, -1.0, .001), mat('HL_Medal', 0xffffff, 0, .08, tex=_tex('hl_medal.jpg', (800, 800), medal_fn), coat=1), rt, 64)
    box('ceiling', (20, 14, .04), (0, 0, H + .02), mat('HL_Ceil', 0xf4efe6, 0, .8), rt)
    for q in range(4): box(f'coffer{q}', (16 - q * 3, 10 - q * 2, .2), (0, 0, H - .1 - q * .0), mat('HL_Coffer', 0xece4d4, 0, .7), rt) if q == 0 else None
    box('ceil_rec', (12, 7, .05), (0, 0, H - .22), mat('HL_CeilRec', 0xf8f2e6, 0, .8), rt)
    for sx in (-1, 1): box(f'cove{sx}', (12, .1, .05), (0, sx * 3.5, H - .25), glow('HL_Cove', 0xffd8a0, 8), rt)
    wm = mat('HL_Wall', 0xffffff, 0, .3, tex=_tex('hl_wall.jpg', (512, 512), marble_fn((222, 210, 192), (170, 150, 120))))
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(5, 9, 0, 3)]), ('w_front', (X0, Y0), (X1, Y0), [(8.2, 11.8, 0, 3.4)])):
        ob = wall(nm, a, b, rt, op, z1=H, m=wm, t=.3)
    gold = mat('HL_Gold', 0xd8b060, 1.0, .25)
    for q, (x, y) in enumerate(((-6, -3.5), (6, -3.5), (-6, 3.5), (6, 3.5))):
        cyl(f'col{q}', .45, H, (x, y, 0), mat('HL_Col', 0xffffff, 0, .15, tex=_tex('hl_col.jpg', (512, 512), marble_fn((60, 56, 52), (150, 140, 120))), coat=1), rt, 32)
        for z in (.3, H - .3): cyl(f'col{q}_ring{z}', .5, .15, (x, y, z - .075), gold, rt, 32)
    # chandelier
    ch = node('chandelier', rt, (0, -1.0, H - 3.0))
    stick('ch_chain', (0, 0, 3.0), (0, 0, 1.2), .02, gold, ch, 6)
    sparkle = node('ch_crystals', ch)
    for tier, (r, z, n) in enumerate(((1.6, 0, 28), (1.15, .5, 22), (.7, 1.0, 16))):
        torus(f'ch_ring{tier}', r, .04, (0, 0, z), gold, ch, 48, 8)
        for k in range(n):
            a = k * 2 * PI / n
            stick(f'ch_str{tier}{k}', (r * math.cos(a), r * math.sin(a), z), (r * math.cos(a), r * math.sin(a), z - .45), .006, mat('HL_Crys', 0xffffff, 0, .02, alpha=.4, transm=.8), ch, 4)
            sphere(f'ch_drop{tier}{k}', .045, (r * math.cos(a), r * math.sin(a), z - .5), glow('HL_Spark', 0xfff4e0, 12) if k % 3 == 0 else mat('HL_Crys', 0xffffff, 0, .02, alpha=.4, transm=.8), sparkle if k % 3 == 0 else ch, 8, 6)
            if k % 2 == 0: cyl(f'ch_cand{tier}{k}', .02, .12, (r * math.cos(a), r * math.sin(a), z + .04), mat('HL_Cand', 0xf8f4ec, 0, .5), ch, 8)
        for k in range(0, n, 2):
            a = k * 2 * PI / n; sphere(f'ch_bulb{tier}{k}', .03, (r * math.cos(a), r * math.sin(a), z + .2), glow('HL_Bulb', 0xffe8c0, 40), ch, 8, 6)
    lathe('ch_body', [(.0, -.8), (.15, -.6), (.3, -.1), (.2, .4), (.1, 1.2)], (0, 0, 0), gold, ch, 24)
    # reception
    box('onyx', (8, .15, 4.0), (0, Y1 - .25, 2.0), mat('HL_Onyx2', 0xf4c070, 0, .2, emit=0xffc070, emit_s=.35, tex=_tex('hl_onyx.jpg', (512, 512), marble_fn((236, 180, 100), (180, 110, 40)))), rt)
    sign('logo', ['THE KURO'], 3.4, .6, (0, Y1 - .33, 3.0), (236, 180, 100), (60, 40, 20), rt, res=(1200, 200), emit=0)
    rbox('rcpt', (7, .9, 1.1), (0, Y1 - 1.8, .55), mat('HL_Rcpt', 0x2a1e18, .2, .25, coat=1), rt, .03)
    box('rcpt_top', (7.1, 1.0, .06), (0, Y1 - 1.8, 1.13), mat('HL_RcptTop', 0xffffff, 0, .1, tex=_tex('hl_floor.jpg', (512, 512), marble_fn((236, 230, 222), (180, 170, 160))), coat=1), rt)
    box('rcpt_band', (7.02, .92, .05), (0, Y1 - 1.8, .3), gold, rt)
    for q in range(3):
        x = -2.4 + q * 2.4
        box(f'rcpt_mon{q}', (.5, .03, .32), (x, Y1 - 1.6, 1.4), M_blackgloss(), rt)
        cyl(f'rcpt_lamp{q}', .1, .3, (x + .8, Y1 - 1.55, 1.16), gold, rt, 16)
        lathe(f'rcpt_shade{q}', [(.16, 0), (.1, .18)], (x + .8, Y1 - 1.55, 1.42), mat('HL_Shade', 0xf8ecd8, 0, .7, emit=0xffe0b0, emit_s=1.5), rt, 16, close_top=False)
        cyl(f'bell{q}', .05, .04, (x + .4, Y1 - 2.0, 1.16), gold, rt, 12)
    # revolving door
    rv = node('revolve', rt, (0, Y0, 0))
    cyl('rv_canopy', 1.9, .3, (0, Y0, 3.0), gold, rt, 32)
    torus('rv_track', 1.85, .03, (0, Y0, .01), gold, rt, 48, 6)
    for k in range(3):
        a = k * 2 * PI / 3
        box(f'rv_wing{k}', (1.75, .03, 2.9), (.9 * math.cos(a), .9 * math.sin(a), 1.5), mat('HL_Glass', 0xe8f4f8, 0, .02, alpha=.15, transm=.6), rv, rot=(0, 0, a))
        box(f'rv_wing{k}_bar', (1.75, .05, .06), (.9 * math.cos(a), .9 * math.sin(a), 1.0), gold, rv, rot=(0, 0, a))
    stick('rv_hub', (0, 0, 0), (0, 0, 3.0), .06, gold, rv, 8)
    for sx in (-1, 1): box(f'rv_drum{sx}', (.04, 1.4, 2.9), (sx * 1.88, Y0, 1.5), mat('HL_Glass', 0xe8f4f8, 0, .02, alpha=.15, transm=.6), rt)
    # lounge
    sofa = mat('HL_Sofa', 0x3a4a5a, 0, .7); arm = mat('HL_Arm', 0xd8c8a8, 0, .8)
    for sy in (-1, 1):
        g = node(f'sofa{sy}', rt, (-6.8, sy * 1.6 - 1, 0), (0, 0, 0 if sy > 0 else PI))
        rbox(f'sofa{sy}_seat', (2.4, .9, .45), (0, 0, .25), sofa, g, .08)
        rbox(f'sofa{sy}_back', (2.4, .25, .5), (0, .35, .7), sofa, g, .08)
        for e in (-1, 1): rbox(f'sofa{sy}_arm{e}', (.2, .9, .6), (e * 1.2, 0, .3), sofa, g, .06)
        for c in range(2): rbox(f'sofa{sy}_cush{c}', (.45, .15, .4), (-.6 + c * 1.2, .15, .65), mat('HL_Cush', 0xd8b878, 0, .8), g, .06, rot=(-.2, 0, 0))
    for e, x in enumerate((-8.4, -5.2)):
        g = node(f'armchair{e}', rt, (x, -1, 0), (0, 0, -PI / 2 if e == 0 else PI / 2))
        rbox(f'ac{e}_seat', (.85, .85, .45), (0, 0, .25), arm, g, .08); rbox(f'ac{e}_back', (.85, .2, .5), (0, .33, .7), arm, g, .08)
    rbox('ctable', (1.4, .8, .06), (-6.8, -1, .42), mat('HL_CTable', 0x1a1612, .2, .15, coat=1), rt, .02)
    for sx in (-1, 1): box(f'ctable_l{sx}', (.04, .7, .38), (-6.8 + sx * .6, -1, .2), gold, rt)
    cyl('ct_vase', .1, .3, (-6.8, -1, .45), mat('HL_Vase', 0xf8f8f4, 0, .2), rt, 16)
    for q in range(7): sphere(f'ct_fl{q}', .07, (-6.8 + rr.uniform(-.12, .12), -1 + rr.uniform(-.12, .12), .8 + rr.uniform(0, .12)), mat('HL_Rose', 0xe8e0e8, 0, .7), rt, 8, 6)
    # piano
    pn = node('piano', rt, (6.8, 1.6, 0), (0, 0, -.5))
    rbox('pn_body', (1.5, 2.0, .35), (0, 0, .82), M_blackgloss(), pn, .1)
    box('pn_lid', (1.45, 1.9, .03), (.3, 0, 1.35), M_blackgloss(), pn, rot=(0, -.55, 0))
    stick('pn_prop', (.6, .3, 1.0), (.6, .3, 1.5), .01, M_blackgloss(), pn, 4)
    box('pn_keys', (1.3, .25, .04), (0, -1.08, .76), mat('HL_Keys', 0xf8f8f4, 0, .3), pn)
    for q in range(18): box(f'pn_bk{q}', (.035, .15, .03), (-.6 + q * .07, -1.04, .795), M_blackgloss(), pn)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'pn_leg{sx}{sy}', .05, .64, (sx * .6, sy * .7, 0), M_blackgloss(), pn, 12)
    rbox('pn_bench', (.9, .35, .06), (0, -1.6, .5), M_blackgloss(), pn, .02)
    # centrepiece
    cyl('cp_table', 1.1, .8, (0, -1.0, 0), mat('HL_CPT', 0x2a1e18, .2, .2, coat=1), rt, 32)
    cyl('cp_top', 1.2, .05, (0, -1.0, .8), mat('HL_RcptTop', 0xffffff, 0, .1), rt, 32)
    lathe('cp_urn', [(.15, 0), (.3, .3), (.2, .6), (.3, .75)], (0, -1.0, .85), gold, rt, 24)
    for q in range(60):
        a = rr.uniform(0, 2 * PI); r = rr.uniform(0, .6)
        sphere(f'cp_fl{q}', rr.uniform(.05, .08), (r * math.cos(a), -1.0 + r * math.sin(a), 1.6 + rr.uniform(0, .6) - r * .5), mat(f'HL_Fl{q % 3}', (0xf4f0f0, 0xe8a0b0, 0xf8e8c8)[q % 3], 0, .7), rt, 8, 6)
    for q in range(12):
        a = q * PI / 6; sphere(f'cp_leaf{q}', .12, (.7 * math.cos(a), -1.0 + .7 * math.sin(a), 1.6), mat('HL_Leaf', 0x3a6a3a, 0, .7), rt, 6, 4, scale=(1.4, .6, .4))
    # bell cart + concierge
    cart = node('bellcart', rt, (4.5, -4.5, 0))
    rbox('cart_deck', (1.2, .65, .06), (0, 0, .25), mat('HL_Carpet', 0x8a1a2a, 0, .9), cart, .02)
    for sx in (-1, 1):
        stick(f'cart_up{sx}', (sx * .55, 0, .25), (sx * .55, 0, 1.6), .025, gold, cart, 8)
        for sy in (-1, 1): cyl(f'cart_wh{sx}{sy}', .08, .04, (sx * .5, sy * .3, .08), M_blackmatte(), cart, 12, rot=(PI / 2, 0, 0))
    torus('cart_arch', .55, .025, (0, 0, 1.6), gold, cart, 24, 6, arc=PI, rot=(PI / 2, 0, 0))
    stick('cart_rail', (-.55, 0, 1.4), (.55, 0, 1.4), .02, gold, cart, 6)
    for q, (sz, c) in enumerate((((.7, .45, .25), 0x2a2a2a), ((.6, .4, .22), 0xa86a3a), ((.45, .3, .5), 0x3a4a6a))):
        rbox(f'cart_bag{q}', sz, (-.15 + q * .1, 0, .28 + sum((.25, .22, .0)[:q]) + sz[2] / 2), mat(f'HL_Lug{q}', c, .1, .4), cart, .04)
    rbox('concierge', (1.6, .7, 1.1), (-4.5, Y1 - 1.5, .55), mat('HL_Rcpt', 0x2a1e18, .2, .25, coat=1), rt, .03)
    sign('conc_sign', ['CONCIERGE'], 1.0, .2, (-4.5, Y1 - 1.86, .9), (42, 30, 24), (216, 176, 96), rt, res=(500, 100), emit=0)
    lights = node('lights', rt)
    for x in (-7, -3.5, 3.5, 7):
        for y in (-5, 4.5): cyl(f'dl{x}{y}', .14, .03, (x, y, H - .25), glow('HL_DL', 0xffe8c8, 30), lights, 16)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(rv, 'revolve', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 2 * PI / 3 * 2))], linear=True)
    ks = []
    for i in range(31):
        t = i / 5; ks.append((t, (1, 1, 1) if i % 2 == 0 else (.4, .4, .4)))
    ks[-1] = (D_, ks[-1][1])
    clip(sparkle, 'sparkle', 'scale', [(t * D_ / 6, v) for t, v in ks])
    clip(cart, 'cart', 'location', [(0, (4.5, -4.5, 0)), (D_, (-2.0, 2.5, 0))])
    return rt

def screen_fn(im, d):
    W, H_ = im.size; rr = random.Random(1932)
    d.rectangle([0, 0, W, H_], fill=(236, 220, 186))
    pw = W / 10
    for p in range(10):
        x0 = p * pw; d.rectangle([x0 + 4, 4, x0 + pw - 4, H_ - 4], outline=(120, 40, 30), width=6)
        for _ in range(3):
            cx, cy = x0 + rr.uniform(.2, .8) * pw, rr.uniform(.25, .8) * H_
            for k in range(12):
                a = k * PI / 6; r = rr.uniform(26, 40)
                d.ellipse([cx + r * .5 * math.cos(a) - r * .55, cy + r * .5 * math.sin(a) - r * .55, cx + r * .5 * math.cos(a) + r * .55, cy + r * .5 * math.sin(a) + r * .55], fill=rr.choice([(214, 60, 90), (236, 120, 140), (200, 40, 70)]))
            d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(240, 200, 60))
            for k in range(4):
                a = rr.uniform(0, 2 * PI); d.ellipse([cx + 60 * math.cos(a) - 22, cy + 60 * math.sin(a) - 10, cx + 60 * math.cos(a) + 22, cy + 60 * math.sin(a) + 10], fill=(70, 120, 60))
        d.line([(x0 + pw / 2, H_ * .95), (x0 + pw * .45, H_ * .6)], fill=(90, 70, 50), width=5)

def lattice_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(246, 238, 220))
    for x in range(0, W, 40): d.rectangle([x, 0, x + 6, H_], fill=(120, 80, 50))
    for y in range(0, H_, 40): d.rectangle([0, y, W, y + 6], fill=(120, 80, 50))

def pyebaek(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.5, 2.5, 2.9
    rr = random.Random(1933)
    uv_box(box('floor', (6, 5, .04), (0, 0, -.02), mat('PB2_Floor', 0xffffff, 0, .4, tex='wood_pine_col.jpg', coat=.6), rt), 1.2)
    box('mat', (4.4, 3.0, .015), (0, -.2, .007), mat('PB2_Mat', 0xc8a05a, 0, .9, tex=_tex('pb2_mat.jpg', (512, 512), lattice_fn)), rt)
    box('ceiling', (6, 5, .04), (0, 0, H + .02), mat('PB2_Ceil', 0xf4ecdc, 0, .9), rt)
    lat = mat('PB2_Lattice', 0xffffff, 0, .7, tex=_tex('pb2_lat.jpg', (512, 512), lattice_fn), emit=0xfff0d0, emit_s=.4)
    wm = mat('PB2_Wall', 0xe8dcc4, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(4.3, 5.4, 0, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    for q in range(4): box(f'lat{q}', (.02, 1.0, 1.9), (X0 + .07, -1.6 + q * 1.05, 1.25), lat, rt)
    for q in range(4): box(f'lat{q}_f', (.04, 1.04, .05), (X0 + .08, -1.6 + q * 1.05, 2.22), mat('PB2_Wood', 0x6a3a22, 0, .5), rt)
    # folding screen
    scr = node('screen', rt, (0, Y1 - .35, 0))
    tex = _tex('pb2_screen.jpg', (2000, 400), screen_fn)
    for p in range(10):
        a = .25 if p % 2 == 0 else -.25
        x = -2.25 + p * .5
        plane_uv(f'scr{p}', .5, 1.75, (x, 0, 1.0), mat('PB2_Screen', 0xffffff, 0, .7, tex=tex), scr, uv=(p / 10, 0, (p + 1) / 10, 1), rot=(0, 0, a))
        box(f'scr{p}_frame', (.52, .04, .06), (x, .01, 1.9), mat('PB2_Wood', 0x6a3a22, 0, .5), scr, rot=(0, 0, a))
        box(f'scr{p}_foot', (.52, .04, .06), (x, .01, .1), mat('PB2_Wood', 0x6a3a22, 0, .5), scr, rot=(0, 0, a))
    # table
    tb = node('table', rt, (0, .6, 0))
    rbox('tb_top', (1.8, .8, .06), (0, 0, .4), mat('PB2_Lacq', 0x7a1a14, .1, .2, coat=1), tb, .02)
    box('tb_apron', (1.7, .7, .1), (0, 0, .33), mat('PB2_Lacq', 0x7a1a14, .1, .2, coat=1), tb)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'tb_leg{sx}{sy}', (.08, .08, .3), (sx * .8, sy * .32, .15), mat('PB2_Lacq', 0x7a1a14, .1, .2, coat=1), tb)
    plate = mat('PB2_Plate', 0xf4ecdc, 0, .2, coat=.5)
    date_m = mat('PB2_Date', 0x8a1a10, 0, .4, coat=.6); chest_m = mat('PB2_Chest', 0x6a3a1a, 0, .3, coat=.6)
    for q, (x, y, mm, nm) in enumerate(((-.55, -.1, date_m, 'date'), (-.15, .15, chest_m, 'chest'), (.3, -.12, mat('PB2_Tteok', 0xf4e0e8, 0, .6), 'tteok'))):
        cyl(f'pl{q}', .2, .04, (x, y, .43), plate, tb, 24)
        cyl(f'pl{q}_foot', .12, .08, (x, y, .43), plate, tb, 16)
        for k in range(14):
            a = rr.uniform(0, 2 * PI); r = rr.uniform(0, .13)
            sphere(f'{nm}{q}_{k}', .03 if nm != 'tteok' else .04, (x + r * math.cos(a), y + r * math.sin(a), .53 + rr.uniform(0, .04)), mm, tb, 8, 6, scale=(1, 1, 1.3 if nm == 'date' else .9))
    # wooden ducks
    for sx in (-1, 1):
        dg = node(f'duck{sx}', tb, (.65 + sx * .1, .15, .43), (0, 0, sx * .2))
        sphere(f'duck{sx}_b', .08, (0, 0, .07), mat(f'PB2_Duck{sx}', (0x3a6a5a, 0xb83a2a)[sx > 0], 0, .5, coat=.6), dg, 12, 8, scale=(1.4, .8, .8))
        sphere(f'duck{sx}_h', .04, (.1, 0, .14), mat('PB2_DuckH', 0x2a4a5a, 0, .5), dg, 10, 6)
        cyl(f'duck{sx}_bill', .015, .04, (.14, 0, .14), mat('PB2_Bill', 0xd8a030, 0, .5), dg, 8, rot=(0, PI / 2, 0))
    rbox('fish_plate', (.5, .18, .03), (.1, -.25, .44), plate, tb, .02)
    for k in range(3): rbox(f'fish{k}', (.42, .05, .03), (.1, -.3 + k * .05, .47), mat('PB2_Fish', 0xc89a5a, 0, .6), tb, .01)
    candles = []
    for sx in (-1, 1):
        cyl(f'cand{sx}_hold', .05, .12, (sx * .82, .25, .43), mat('PB2_Brass', 0xc89a40, .9, .3), tb, 16)
        cyl(f'cand{sx}', .025, .26, (sx * .82, .25, .55), mat(f'PB2_Cand{sx}', (0x2a5aa8, 0xd82a2a)[sx > 0], 0, .4), tb, 12)
        fl = node(f'flame{sx}', tb, (sx * .82, .25, .84)); sphere(f'flame{sx}_s', .015, (0, 0, 0), glow('PB2_Flame', 0xffb050, 40), fl, 8, 6, scale=(1, 1, 2)); candles.append(fl)
    # cushions
    for q, (x, y, c) in enumerate(((-.4, -.6, 0x2a5aa8), (.4, -.6, 0xd84a6a), (-1.6, -.2, 0xc8a040), (1.6, -.2, 0xc8a040))):
        rbox(f'cush{q}', (.6, .6, .1), (x, y, .05), mat(f'PB2_Cush{q}', c, 0, .8), rt, .04)
        cyl(f'cush{q}_emb', .15, .005, (x, y, .1), mat('PB2_Emb', 0xf0d070, .6, .4), rt, 16)
    # skirt cloth on bride cushion
    box('skirt', (.6, .5, .02), (.4, -.95, .14), mat('PB2_Skirt', 0xd84a6a, 0, .7), rt, rot=(.4, 0, 0))
    # lanterns
    lanterns = []
    for q, x in enumerate((-2.0, 2.0)):
        lg = node(f'lantern{q}', rt, (x, .3, H))
        stick(f'lan{q}_cord', (0, 0, 0), (0, 0, -.5), .006, mat('PB2_Cord', 0xd82a2a, 0, .6), lg, 4)
        lathe(f'lan{q}_body', [(.0, -.95), (.18, -.9), (.22, -.7), (.18, -.5), (.0, -.48)], (0, 0, 0), mat('PB2_Lantern', 0xd82a2a, 0, .7, emit=0xff6a3a, emit_s=2.0), lg, 20)
        for k in range(6): stick(f'lan{q}_tas{k}', (.05 * math.cos(k), .05 * math.sin(k), -.95), (.05 * math.cos(k), .05 * math.sin(k), -1.25), .006, mat('PB2_Tassel', 0xf0c030, 0, .6), lg, 4)
        lanterns.append(lg)
    # throw items
    throws = []
    for k in range(6):
        tg = node(f'throw{k}', rt, (0, .6, .55)); sphere(f'throw{k}_s', .03, (0, 0, 0), date_m if k % 2 == 0 else chest_m, tg, 8, 6)
        throws.append(tg)
    lights = node('lights', rt)
    for x in (-1.5, 1.5):
        for y in (-1.2, 1.0): cyl(f'dl{x}{y}', .1, .03, (x, y, H - .03), glow('PB2_DL', 0xffe8c8, 25), lights, 16)
    lights.scale = OFF
    D_ = 5.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, tg in enumerate(throws):
        t0 = .8 + k * .25; ex, ey = .4 + rr.uniform(-.15, .15), -.95 + rr.uniform(-.1, .1)
        kk = [(0, (0, .6, .55)), (t0, (0, .6, .55))]
        for i in range(1, 9):
            u = i / 8; kk.append((t0 + u * .7, (u * ex, .6 + u * (ey - .6), .55 + .9 * math.sin(PI * u) * (1 - u * .2) - .38 * u)))
        kk.append((D_, kk[-1][1]))
        clip(tg, 'throw', 'location', kk)
    for fl in candles:
        clip(fl, 'candles', 'scale', [(i / 10, (1, 1, 1 + .35 * math.sin(i * 2.3) * math.cos(i * 1.1))) for i in range(51)])
    for q, lg in enumerate(lanterns):
        clip(lg, 'lantern', 'rotation_euler', [(i / 10, (.08 * math.sin(i / 10 * 2.4 + q), .05 * math.cos(i / 10 * 1.9 + q), 0)) for i in range(51)])
    return rt

for f in (hotel_lobby, pyebaek): f.keep_origin = True
ASSETS = {'ka_set_hotel_lobby': hotel_lobby, 'ka_set_pyebaek': pyebaek}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
