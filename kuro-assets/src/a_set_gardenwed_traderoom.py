"""Sets: an outdoor garden wedding, and a home day-trader room at night.
ka_set_garden_wedding: KURO 가든 웨딩 (24 x 18 m lawn): a white aisle runner with petal edges, rows of white chairs with
  bows, a flower arch with draped fabric, a string-light canopy on posts, a cake table, a guest-book table, a welcome
  board, hedges and a fountain.  Clips: 'illuminate', 'fabric' (the arch fabric sways), 'petals' (petals drift down),
  'fountain' (the water ripples), 'bubbles' (soap bubbles float).
ka_set_trader_room: KURO 전업 트레이더 방 (5 x 4 m): an L-desk with a six-monitor wall of candle charts and order books,
  a gaming chair, a keyboard and mouse, coffee cups and energy cans, a whiteboard of notes, blackout curtains, a
  bed corner and a city window.  Clips: 'illuminate', 'charts' (the chart screens scroll), 'ticker' (a price
  ticker strip runs), 'chair' (the chair swivels).
All names fictional.  run: python3 a_set_gardenwed_traderoom.py [name ...]"""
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

def grass_fn(im, d):
    W, H_ = im.size; rr = random.Random(217); d.rectangle([0, 0, W, H_], fill=(70, 120, 50))
    for k in range(6000):
        x = rr.randint(0, W); y = rr.randint(0, H_)
        d.line([(x, y), (x + rr.randint(-2, 2), y - rr.randint(3, 8))], fill=rr.choice([(60, 110, 40), (84, 136, 58), (96, 146, 64), (56, 98, 38)]), width=1)

def garden_wedding(rt):
    rr = random.Random(2171)
    ob = box('lawn', (40, 30, .04), (0, 0, -.02), mat('GW_Grass', 0xffffff, 0, .9, tex=_tex('gw_grass.jpg', (512, 512), grass_fn)), rt); uv_box(ob, 2.0)
    box('runner', (1.4, 11, .01), (0, -1.5, .005), mat('GW_Runner', 0xf8f6f0, 0, .7), rt)
    for k in range(120):
        sx = rr.choice((-1, 1))
        box(f'edge_petal{k}', (.05, .04, .002), (sx * rr.uniform(.6, .8), rr.uniform(-7, 4), .012), mat(f'GW_Pet{k % 2}', (0xe8a0b0, 0xf8f0f0)[k % 2], 0, .6), rt, rot=(0, 0, rr.uniform(0, 3)))
    # chairs
    for r in range(8):
        for side in (-1, 1):
            for c in range(5):
                x = side * (1.1 + c * .6); y = 2.0 - r * 1.1
                ch = node(f'ch{r}{side}{c}', rt, (x, y, 0), (0, 0, PI))
                box(f'c{r}{side}{c}_s', (.44, .42, .04), (0, 0, .45), mat('GW_Chair', 0xf8f8f4, 0, .4), ch)
                for k in range(5): stick(f'c{r}{side}{c}_sp{k}', (-.18 + k * .09, .2, .47), (-.18 + k * .09, .2, .9), .012, mat('GW_Chair', 0xf8f8f4, 0, .4), ch, 4)
                box(f'c{r}{side}{c}_top', (.44, .04, .05), (0, .2, .9), mat('GW_Chair', 0xf8f8f4, 0, .4), ch)
                for sx in (-1, 1):
                    for sy in (-1, 1): stick(f'c{r}{side}{c}_l{sx}{sy}', (sx * .19, sy * .19, 0), (sx * .19, sy * .19, .44), .014, mat('GW_Chair', 0xf8f8f4, 0, .4), ch, 6)
                if c == 0:
                    sphere(f'c{r}{side}{c}_bow', .07, (-side * .22, .2, .75), mat('GW_Bow', 0xe8b8c0, 0, .7), ch, 8, 6, scale=(1, .4, .7))
    # arch
    ar = node('arch', rt, (0, 4.8, 0))
    for sx in (-1, 1): stick(f'ar_post{sx}', (sx * 1.3, 0, 0), (sx * 1.3, 0, 2.4), .05, mat('GW_Gold', 0xd8b870, .8, .3), ar, 8)
    torus('ar_top', 1.3, .05, (0, 0, 2.4), mat('GW_Gold', 0xd8b870, .8, .3), ar, 32, 6, rot=(PI / 2, 0, 0), arc=PI)
    for k in range(110):
        a = rr.uniform(0, PI) if k < 70 else None
        if a is not None: p = (1.3 * math.cos(a), rr.uniform(-.1, .1), 2.4 + 1.3 * math.sin(a))
        else: p = (rr.choice((-1, 1)) * 1.3 + rr.uniform(-.1, .1), rr.uniform(-.1, .1), rr.uniform(.2, 2.4))
        sphere(f'ar_fl{k}', rr.uniform(.08, .13), p, mat(f'GW_Fl{k % 4}', (0xf8f4f0, 0xf0c0c8, 0xe890a0, 0x6a8a4a)[k % 4], 0, .6), ar, 8, 6)
    fab = []
    for sx in (-1, 1):
        fg = node(f'fabric{sx}', ar, (sx * .8, 0, 3.4))
        for k in range(5): box(f'fab{sx}_{k}', (.05, .004, 2.9), (sx * (.45 + k * .04), .03 * math.sin(k * 1.3), -1.5), mat('GW_Fabric2', 0xfaf8f4, 0, .6, alpha=.4, double=True), fg, rot=(0, -sx * .06, 0))
        fab.append(fg)
    # string lights canopy
    lights = node('lights', rt)
    posts = []
    for sy in (-7.5, 0, 5.5):
        for sx in (-4.5, 4.5): stick(f'post{sx}{sy}', (sx, sy, 0), (sx, sy, 3.6), .06, M_walnut(), rt, 8); posts.append((sx, sy))
    for k in range(9):
        y = -7.5 + k * 1.6
        for j in range(18):
            u = j / 17; x = -4.5 + 9 * u; z = 3.55 - .5 * math.sin(PI * u)
            sphere(f'bulb{k}_{j}', .04, (x, y, z), glow('GW_Bulb2', 0xffe0a8, 6), lights, 6, 4)
    lights.scale = OFF
    # tables
    ct = node('cake', rt, (-6, 3, 0))
    cyl('ct_top', .5, .04, (0, 0, .74), mat('GW_Cloth', 0xfaf8f4, 0, .8), ct, 24)
    lathe('ct_cloth', [(.5, .74), (.55, .02)], (0, 0, 0), mat('GW_Cloth', 0xfaf8f4, 0, .8, double=True), ct, 24, close_top=False, close_bot=False)
    for k, (r_, h_) in enumerate(((.25, .18), (.19, .16), (.13, .14))):
        z = .78 + sum(x[1] for x in ((.25, .18), (.19, .16), (.13, .14))[:k])
        cyl(f'cake{k}', r_, h_, (0, 0, z), mat('GW_Cake', 0xfcfaf4, 0, .5), ct, 28)
        for j in range(10): sphere(f'cake{k}_r{j}', .02, (r_ * math.cos(j * .63), r_ * math.sin(j * .63), z + h_), mat('GW_Fl1', 0xf0c0c8, 0, .6), ct, 6, 4)
    gb = node('guestbook', rt, (6, 3, 0))
    rbox('gb_table', (1.4, .6, .05), (0, 0, .74), mat('GW_Cloth', 0xfaf8f4, 0, .8), gb, .01)
    box('gb_skirt', (1.4, .6, .72), (0, 0, .37), mat('GW_Cloth', 0xfaf8f4, 0, .8), gb)
    box('gb_book', (.4, .3, .03), (0, 0, .78), mat('GW_Book', 0xd8c8a8, 0, .6), gb)
    for k in range(3): lathe(f'gb_vase{k}', [(.0, 0), (.04, 0), (.05, .15)], (-.5 + k * .5, .15, .76), mat('PR_Jar', 0xe8f0f4, 0, .05, alpha=.3), gb, 12, close_top=False)
    wb = node('welcome', rt, (2.0, -8.2, 0), (0, 0, .3))
    for k in range(3): stick(f'wb_leg{k}', (0, .3 if k == 2 else 0, 1.0), ((k - .5) * .5 if k < 2 else 0, .4 if k == 2 else -.1, 0), .02, M_walnut(), wb, 6)
    sign('wb_board', ['Welcome to our wedding', 'MINJUN & SEOYEON'], .9, 1.2, (0, -.03, 1.3), (250, 248, 240), (150, 110, 60), wb, rot=(-.15, 0, 0), fs=46, emit=.2, res=(450, 600))
    for side in (-1, 1):
        for k in range(10): rbox(f'hedge{side}{k}', (1.6, .9, 1.1), (side * 9, -9 + k * 1.7, .55), mat('GW_Hedge', 0x2a5a2a, 0, .8), rt, .3)
    ft = node('fountain', rt, (0, 9.5, 0))
    lathe('ft_basin', [(.0, 0), (1.6, 0), (1.7, .5), (1.5, .55), (1.45, .2)], (0, 0, 0), mat('GW_Stone', 0xd8d4c8, 0, .6), ft, 32)
    water = node('water', ft, (0, 0, .4)); cyl('ft_water', 1.45, .02, (0, 0, 0), mat('GW_Water', 0x6a9ab8, .2, .05, alpha=.7, coat=1), water, 32)
    stick('ft_col', (0, 0, 0), (0, 0, 1.4), .15, mat('GW_Stone', 0xd8d4c8, 0, .6), ft, 12)
    lathe('ft_bowl', [(.0, 1.3), (.6, 1.35), (.65, 1.45)], (0, 0, 0), mat('GW_Stone', 0xd8d4c8, 0, .6), ft, 24, close_top=False)
    pet = node('petals', rt)
    for k in range(160): box(f'pt{k}', (.04, .035, .002), (rr.uniform(-2, 2), rr.uniform(-5, 5), rr.uniform(2, 6)), mat(f'GW_Pet{k % 2}', (0xe8a0b0, 0xf8f0f0)[k % 2], 0, .6), pet, rot=(rr.uniform(0, 3), rr.uniform(0, 3), 0))
    bub = node('bubbles', rt)
    for k in range(40): sphere(f'bb{k}', rr.uniform(.04, .09), (rr.uniform(-3, 3), rr.uniform(-6, 3), rr.uniform(1, 3)), mat('GW_Bubble', 0xe8f0ff, .3, .02, alpha=.2), bub, 10, 8)
    pet.scale = OFF; bub.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, fg in enumerate(fab): clip(fg, 'fabric', 'rotation_euler', [(t / 10, (.08 * math.sin(t / 10 * 1.4 + i), .04 * math.sin(t / 10 * 1.9 + i), 0)) for t in range(61)])
    clip(pet, 'petals', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(pet, 'petals', 'location', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (D_, (.6, .4, -2.0))], linear=True)
    clip(pet, 'petals', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, .15))], linear=True)
    clip(water, 'fountain', 'scale', [(t / 10, (1 + .01 * math.sin(t * .9), 1 + .01 * math.sin(t * .9), 1)) for t in range(61)])
    clip(bub, 'bubbles', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(bub, 'bubbles', 'location', [(t / 10, (.3 * math.sin(t / 10 * .7), .2 * t / 10, .15 * t / 10)) for t in range(61)])
    return rt

def chart_fn(seed, kind):
    def fn(im, d):
        W, H_ = im.size; rr = random.Random(seed); d.rectangle([0, 0, W, H_], fill=(10, 12, 18))
        for y in range(0, H_, 40): d.line([(0, y), (W, y)], fill=(24, 28, 38), width=1)
        for x in range(0, W, 60): d.line([(x, 0), (x, H_)], fill=(24, 28, 38), width=1)
        if kind == 'candle':
            p = H_ / 2
            for k in range(W // 12):
                o = p; p += rr.uniform(-18, 18); p = max(40, min(H_ - 80, p))
                hi = min(o, p) - rr.uniform(3, 14); lo = max(o, p) + rr.uniform(3, 14)
                col = (230, 60, 60) if p < o else (60, 120, 240)
                x = 10 + k * 12
                d.line([(x + 4, hi), (x + 4, lo)], fill=col, width=1)
                d.rectangle([x, min(o, p), x + 8, max(o, p) + 1], fill=col)
            for k in range(W // 12): d.rectangle([10 + k * 12, H_ - rr.uniform(10, 60), 18 + k * 12, H_], fill=(70, 80, 100))
        else:
            f = ImageFont.truetype(FK, 22)
            for k in range(16):
                y = 10 + k * (H_ - 20) / 16; up = k < 8
                w = rr.uniform(.2, .9) * W * .5
                d.rectangle([W - w if up else 0, y, W if up else w, y + 18], fill=(60, 30, 40) if up else (30, 40, 70))
                d.text((W / 2 - 50, y - 2), f'{52300 - k * 50 + (0 if up else -50):,}', fill=(240, 90, 90) if up else (100, 150, 250), font=f)
    return fn

def ticker_fn(im, d):
    W, H_ = im.size; rr = random.Random(2172); d.rectangle([0, 0, W, H_], fill=(8, 8, 12))
    f = ImageFont.truetype(FK, 40); x = 10
    for nm in ('KURO전자', 'KURO바이오', 'KURO건설', 'KURO에너지', 'KURO모빌리티', 'KURO금융', 'KURO게임', 'KURO화학'):
        ch = rr.uniform(-6, 9); col = (240, 80, 80) if ch > 0 else (90, 140, 250)
        d.text((x, 10), f'{nm} {rr.randint(9, 99) * 1000:,} {ch:+.1f}%', fill=col, font=f); x += 470

def trader_room(rt):
    X0, X1, Y0, Y1, H = -2.5, 2.5, -2, 2, 2.4
    rr = random.Random(2173)
    uv_box(box('floor', (5, 4, .04), (0, 0, -.02), mat('TR_Floor', 0xffffff, 0, .5, tex='wood_oak_col.jpg'), rt), 1.0)
    box('ceiling', (5, 4, .04), (0, 0, H + .02), mat('TR_Ceil', 0xe8e6e0, 0, .9), rt)
    wm = mat('TR_Wall', 0x3a3e48, 0, .8)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), []), ('w_e', (X1, Y0), (X1, Y1), [(.6, 2.6, .9, 2.1)]), ('w_w', (X0, Y0), (X0, Y1), []), ('w_s', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('city', (.03, 2.0, 1.2), (X1 + .3, -.4, 1.5), mat('TR_City', 0x1a2240, 0, .5, emit=0x2a3a6a, emit_s=1.0), rt)
    for k in range(8): box(f'curt{k}', (.06, .3, 2.2), (X1 - .15, -1.25 + k * .3, 1.15), mat('TR_Curt', 0x1a1a22, 0, .9), rt) if k in (0, 1, 6, 7) else None
    dk = node('desk', rt, (0, 1.45, 0))
    rbox('dk_top', (3.2, .9, .05), (0, 0, .74), M_blackmatte(), dk, .01)
    rbox('dk_wing', (.8, 1.4, .05), (-1.2, -1.1, .74), M_blackmatte(), dk, .01)
    for sx in (-1, 1): box(f'dk_leg{sx}', (.05, .8, .72), (sx * 1.55, 0, .36), M_satin(), dk)
    stick('mon_bar', (-1.4, .3, 1.55), (1.4, .3, 1.55), .02, M_satin(), dk, 6)
    stick('mon_pole', (0, .35, .76), (0, .35, 1.9), .03, M_satin(), dk, 8)
    charts = []
    for r in range(2):
        for c in range(3):
            mg = node(f'mon{r}{c}', dk, ((c - 1) * .92, .25, 1.1 + r * .52), (0, 0, (c - 1) * -.25))
            box(f'mon{r}{c}_b', (.9, .03, .5), (0, 0, 0), M_blackgloss(), mg)
            kind = 'book' if (r, c) == (0, 2) else 'candle'
            s = plane_uv(f'mon{r}{c}_s', .86, .46, (0, -.017, 0), mat(f'TR_Chart{r}{c}', 0xffffff, 0, .3, tex=_tex(f'tr_chart{r}{c}.jpg', (640, 340), chart_fn(2174 + r * 3 + c, kind)), emit=0xffffff, emit_tex=True, emit_s=1.4), mg)
            charts.append(s)
    tk = node('ticker', dk, (0, .38, 1.98))
    box('tk_bg', (2.8, .02, .1), (0, .01, 0), M_blackgloss(), dk)
    tkp = plane_uv('tk_strip', 2.8, .08, (0, 0, 0), mat('TR_Ticker', 0xffffff, 0, .3, tex=_tex('tr_ticker.jpg', (3800, 64), ticker_fn), emit=0xffffff, emit_tex=True, emit_s=1.6), tk)
    box('kb', (.45, .15, .02), (0, -.25, .77), mat('TR_KB', 0x1a1a1e, .2, .4), dk)
    for k in range(18): box(f'kbk{k}', (.02, .02, .006), (-.2 + (k % 9) * .05, -.29 + (k // 9) * .05, .783), glow(f'TR_KBL{k % 3}', (0xff3aa8, 0x3ac8ff, 0x8aff3a)[k % 3], 2), dk)
    box('mouse_pad', (.35, .3, .005), (.42, -.22, .766), M_blackmatte(), dk)
    sphere('mouse', .03, (.45, -.2, .78), M_blackgloss(), dk, 10, 8, scale=(1, 1.6, .6))
    for k in range(3): lathe(f'cup{k}', [(.0, 0), (.04, 0), (.045, .1)], (-1.3 + k * .18, -.3 - k * .1, .76), mat('TR_Cup', 0xf4f4f0, 0, .4), dk, 12, close_top=False)
    for k in range(4): cyl(f'can{k}', .033, .12, (1.2 + (k % 2) * .08, -.25 + (k // 2) * .08, .76), mat(f'TR_Can{k % 2}', (0x1a1a1a, 0x2a8ad8)[k % 2], .7, .3), dk, 12)
    ch = node('chair', rt, (0, .55, 0))
    for j in range(5): stick(f'ch_f{j}', (0, 0, .08), (.32 * math.cos(j * 1.257), .32 * math.sin(j * 1.257), .04), .02, M_blackmatte(), ch, 4)
    stick('ch_post', (0, 0, .08), (0, 0, .46), .03, M_chrome(), ch, 8)
    seat = node('ch_seat', ch, (0, 0, .48))
    rbox('ch_s', (.55, .52, .1), (0, 0, 0), mat('TR_Chair', 0x1a1a1e, 0, .5), seat, .04)
    rbox('ch_b', (.52, .1, .85), (0, -.25, .5), mat('TR_Chair', 0x1a1a1e, 0, .5), seat, .06, rot=(-.15, 0, 0))
    for k in range(2): box(f'ch_stripe{k}', (.06, .102, .8), ((k - .5) * .26, -.25, .5), mat('TR_ChRed', 0xc8102a, 0, .5), seat, rot=(-.15, 0, 0))
    wb = node('whiteboard', rt, (X0 + .08, 0, 1.4))
    box('wb_b', (.03, 1.6, 1.0), (0, 0, 0), mat('TR_WB', 0xf4f4f0, 0, .2), wb)
    sign('wb_notes', ['손절 -2%  익절 +4%', '09:00 시가 갭 체크', 'KURO전자 52,300 지지'], .03 if False else 1.4, .8, (.02, 0, 0), (244, 244, 240), (30, 40, 150), wb, rot=(0, 0, PI / 2), fs=50, emit=.15, res=(700, 400))
    rbox('bed', (1.2, 2.0, .45), (X0 + .7, -1.0, .22), mat('TR_Bed', 0x6a7080, 0, .8), rt, .05)
    rbox('pillow', (.5, .35, .12), (X0 + .7, -1.8, .5), mat('TR_Pillow', 0xe8e8e4, 0, .9), rt, .05)
    lights = node('lights', rt)
    box('led_strip', (3.0, .02, .02), (0, 1.95, 2.3), glow('TR_LED', 0x8a3aff, 12), lights)
    sphere('desk_lamp', .05, (1.4, 1.2, 1.2), glow('TR_DLamp', 0xfff0d8, 20), lights, 8, 6)
    box('ceil_lamp', (.5, .5, .03), (-.6, -.4, H - .03), glow('TR_CLamp', 0xffe8c8, 7), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, s in enumerate(charts):
        x, y, z = s.location
        clip(s, 'charts', 'scale', [(0, (1, 1, 1)), (1 + i * .4, (1, 1, 1)), (1.03 + i * .4, (1, 1, .001)), (1.12 + i * .4, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(tkp, 'ticker', 'location', [(0, (0, 0, 0)), (D_, (-1.4, 0, 0))], linear=True)
    clip(seat, 'chair', 'rotation_euler', [(t / 10, (0, 0, .35 * math.sin(t / 10 * .9))) for t in range(61)])
    return rt

for f in (garden_wedding, trader_room): f.keep_origin = True
ASSETS = {'ka_set_garden_wedding': garden_wedding, 'ka_set_trader_room': trader_room}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
