"""Sets: a bamboo forest walk, and a fast-food burger restaurant.
ka_set_bamboo_walk: KURO 대숲길 (24 x 40 m): a gravel path winding between dense, tall bamboo stands, a low split-bamboo
  fence, stone lanterns, a small wooden pavilion with a bench, a stepping-stone stream and shafts of light.
  Clips: 'illuminate', 'sway' (the bamboo sways in waves), 'leaves' (leaves drift down), 'lanterns' (the lanterns
  glow on at dusk), 'stream' (the water flows).
ka_set_burger_joint: KURO버거 (14 x 10 m): an order counter with menu boards and self-order kiosks, a kitchen line
  with grills and fryers behind, a pickup screen with order numbers, booths and high tables, a drink machine, a
  tray return and a big window with the street.  Clips: 'illuminate', 'menus' (the menu boards swap), 'pickup'
  (the next order number lights), 'fryer' (the fryer baskets dip), 'grill' (the grill smokes), 'door' (the
  glass door opens).
All names fictional.  run: python3 a_set_bamboo_burger.py [name ...]"""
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

def gravel_fn(im, d):
    W, H_ = im.size; rr = random.Random(2321); d.rectangle([0, 0, W, H_], fill=(176, 166, 146))
    for k in range(4000):
        x = rr.randint(0, W); y = rr.randint(0, H_); r = rr.randint(1, 3); v = rr.randint(130, 210)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(v, int(v * .95), int(v * .85)))

def bamboo_walk(rt):
    rr = random.Random(2322)
    uv_box(box('ground', (60, 70, .1), (0, 0, -.05), mat('BMB_Soil', 0x4a3e2a, 0, .95), rt), 3.0)
    for k in range(40): sphere(f'litter{k}', rr.uniform(1.5, 3), (rr.choice((-1, 1)) * rr.uniform(3, 14), rr.uniform(-28, 28), -.05), mat('BMB_Litter', 0x7a6a3a, 0, .95), rt, 10, 6, scale=(1, 1, .04))
    for k in range(10): sphere(f'hill{k}', 1, (-40 + k * 9, 34, 0), mat('BMB_Hill', 0x3a5a2a, 0, .9), rt, 16, 10, scale=(rr.uniform(7, 10), 5, rr.uniform(8, 14)))
    for sy in (-1, 1):
        for k in range(9): sphere(f'ridge{sy}{k}', 1, (-40 + k * 10, sy * 39, 0), mat('BMB_Hill', 0x3a5a2a, 0, .9), rt, 16, 10, scale=(7, 4, rr.uniform(8, 11)))
    for sx in (-1, 1):
        for k in range(8): sphere(f'side_hill{sx}{k}', 1, (sx * 24, -31 + k * 9, 0), mat('BMB_Hill', 0x3a5a2a, 0, .9), rt, 16, 10, scale=(5, rr.uniform(6, 8), rr.uniform(9, 13)))
    pts = [(0, -20), (-2, -12), (1.5, -5), (-1, 2), (2, 9), (0, 16), (1, 22)]
    gm = mat('BMB_Gravel', 0xffffff, 0, .9, tex=_tex('bmb_gravel.jpg', (512, 512), gravel_fn))
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]; L = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0)
        uv_box(box(f'path{i}', (L + 1.4, 2.2, .04), ((x0 + x1) / 2, (y0 + y1) / 2, .01 + i * .002), gm, rt, rot=(0, 0, a)), 1.0)
        for sd in (-1, 1):
            ox = -math.sin(a) * 1.35 * sd; oy = math.cos(a) * 1.35 * sd
            n = int(L / .25)
            for j in range(n):
                u = j / n; x = x0 + (x1 - x0) * u + ox; y = y0 + (y1 - y0) * u + oy
                stick(f'fence{i}{sd}{j}', (x, y, 0), (x, y, .55), .025, mat('BMB_Fence', 0xb8a060, 0, .7), rt, 5)
            stick(f'frail{i}{sd}', (x0 + ox, y0 + oy, .5), (x1 + ox, y1 + oy, .5), .03, mat('BMB_Fence', 0xb8a060, 0, .7), rt, 5)
    def near(x, y): return min(math.hypot(x - px, y - py) for px, py in pts) < 2.3 or any(
        abs((x - pts[i][0]) * (pts[i + 1][1] - pts[i][1]) - (y - pts[i][1]) * (pts[i + 1][0] - pts[i][0])) / math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) < 2.3
        and min(pts[i][1], pts[i + 1][1]) - 1 < y < max(pts[i][1], pts[i + 1][1]) + 1 for i in range(len(pts) - 1))
    stands = []
    culm = [mat(f'BMB_Culm{k}', c, 0, .35, coat=.4) for k, c in enumerate((0x5a8a3a, 0x6a9a42, 0x4a7a30, 0x7a9a4a))]
    lv = [mat(f'BMB_Leaf{k}', c, 0, .6, double=True) for k, c in enumerate((0x4a8a2a, 0x5a9a32, 0x3a7a22))]
    for k in range(22):
        cx = (-1) ** k * rr.uniform(3.2, 10); cy = -22 + k * 2.1 + rr.uniform(-.8, .8)
        st = node(f'stand{k}', rt, (cx, cy, 0))
        stands.append(st)
        for j in range(12):
            x = rr.uniform(-2.2, 2.2); y = rr.uniform(-1.6, 1.6)
            if near(cx + x, cy + y): continue
            h = rr.uniform(9, 14); r = rr.uniform(.05, .09); lean = (rr.uniform(-.4, .4), rr.uniform(-.4, .4))
            c = culm[rr.randrange(4)]
            stick(f'cu{k}{j}', (x, y, 0), (x + lean[0], y + lean[1], h), r, c, st, 7)
            for s in range(1, 5):
                u = s / 5; torus(f'nd{k}{j}{s}', r + .005, .008, (x + lean[0] * u, y + lean[1] * u, h * u), c, st, 10, 3)
            for b in range(3):
                u = .62 + b * .14; px, py, pz = x + lean[0] * u, y + lean[1] * u, h * u
                a = rr.uniform(0, 2 * PI)
                for f in range(6):
                    box(f'lf{k}{j}{b}{f}', (.07, .75, .004), (px + .45 * math.cos(a + f * 1.05), py + .45 * math.sin(a + f * 1.05), pz - .08 * f), lv[(b + f) % 3], st, rot=(.6, 0, a + f * 1.05 + PI / 2))
    lanterns = []
    for k, (x, y) in enumerate(((-2.3, -14), (3.2, -6), (-3.0, 1.5), (3.6, 9.5), (-2.2, 16))):
        lg = node(f'lantern{k}', rt, (x, y, 0))
        box(f'ln{k}_b', (.22, .22, .7), (0, 0, .35), mat('BMB_Stone', 0x8a8680, 0, .85), lg)
        box(f'ln{k}_h', (.36, .36, .3), (0, 0, .85), mat('BMB_Stone', 0x8a8680, 0, .85), lg)
        lathe(f'ln{k}_r', [(.32, 0), (0, .22)], (0, 0, 1.0), mat('BMB_Stone', 0x8a8680, 0, .85), lg, 4).rotation_euler = (0, 0, PI / 4)
        lt = node(f'ln{k}_light', lg, (0, 0, .85))
        box(f'ln{k}_glow', (.2, .38, .16), (0, 0, 0), glow('BMB_Lantern', 0xffc070, 8), lt)
        lt.scale = OFF
        lanterns.append(lt)
    pv = node('pavilion', rt, (6.5, 4, 0), (0, 0, -.3))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'pv_post{sx}{sy}', (sx * 1.4, sy * 1.4, 0), (sx * 1.4, sy * 1.4, 2.6), .1, M_walnut(), pv, 8)
    box('pv_floor', (3.2, 3.2, .2), (0, 0, .3), M_walnut(), pv)
    lathe('pv_roof', [(2.6, 0), (.1, 1.2)], (0, 0, 2.6), mat('BMB_Roof', 0x3a3632, 0, .7), pv, 4).rotation_euler = (0, 0, PI / 4)
    box('pv_bench', (2.4, .4, .06), (0, 1.1, .75), M_walnut(), pv)
    stream = node('stream', rt)
    plane_uv('st_w', 2.0, 50, (-8.5, 0, .02), mat('BMB_Water', 0x4a7a7a, .2, .03, alpha=.75, coat=1, tex=_tex('bmb_water.jpg', (128, 512), lambda im, d: [d.rectangle([0, 0, 128, 512], fill=(74, 122, 122))] + [d.line([(random.Random(i).randint(0, 128), y), (random.Random(i).randint(0, 128) + 18, y)], fill=(140, 180, 180), width=2) for i, y in enumerate(range(0, 512, 9))])), stream, rot=(-PI / 2, 0, 0))
    for k in range(6): sphere(f'ss{k}', .35, (-8.5 + (k % 2) * .3, -1 + k * .2 + (k > 2) * 1.5 - 1.5, .05), mat('BMB_Stone', 0x8a8680, 0, .85), rt, 10, 6, scale=(1.2, 1, .4)) if False else None
    for k in range(5): sphere(f'ss{k}', .38, (-8.5 + (-1) ** k * .25, -4 + k * .75, .06), mat('BMB_Stone', 0x8a8680, 0, .85), rt, 10, 6, scale=(1.2, 1, .35))
    falling = node('falling', rt)
    for k in range(120): box(f'fl{k}', (.03, .2, .002), (rr.uniform(-9, 9), rr.uniform(-20, 20), rr.uniform(1, 9)), lv[k % 3], falling, rot=(rr.uniform(0, 3), rr.uniform(0, 3), 0))
    lights = node('lights', rt)
    for k in range(4): lathe(f'shaft{k}', [(.3, 0), (1.4, 14)], (rr.uniform(-4, 4), -15 + k * 9, 0), mat('BMB_Shaft', 0xfff4d8, 0, 1, alpha=.015, emit=0xfff4d8, emit_s=.06), lights, 12, close_top=False, close_bot=False).rotation_euler = (.25, 0, 0)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, st in enumerate(stands): clip(st, 'sway', 'rotation_euler', [(t / 10, (.02 * math.sin(t / 10 * 1.4 - st.location.y * .25), .015 * math.sin(t / 10 * 1.1 + i), 0)) for t in range(61)])
    clip(falling, 'leaves', 'location', [(t / 10, (.4 * math.sin(t / 10), .2 * t / 10, -1.2 * t / 10)) for t in range(61)])
    for i, lt in enumerate(lanterns): clip(lt, 'lanterns', 'scale', [(0, OFF), (.2 + i * .15, OFF), (.25 + i * .15, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(stream, 'stream', 'location', [(0, (0, 0, 0)), (D_, (0, 1.5, 0))], linear=True)
    return rt

def menu_fn(k):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=((24, 24, 28), (200, 30, 30), (24, 24, 28))[k])
        f = ImageFont.truetype(FK, 40); fb = ImageFont.truetype(FK, 58)
        title = ('버거', '세트 메뉴', '사이드 · 음료')[k]
        d.text((W / 2, 46), title, fill=(250, 210, 60), font=fb, anchor='mm')
        items = (('KURO 클래식', '5,900'), ('더블 치즈', '7,400'), ('불고기 버거', '6,200'), ('새우 버거', '6,400')), \
                (('클래식 세트', '8,400'), ('더블 세트', '9,900'), ('불고기 세트', '8,700'), ('2인 세트', '16,900')), \
                (('감자튀김', '2,300'), ('치즈스틱', '2,800'), ('콜라', '2,000'), ('아이스크림', '1,500'))
        for i, (a, b) in enumerate(items[k]):
            y = 110 + i * 64
            d.ellipse([30, y, 80, y + 50], fill=(230, 160, 60))
            d.text((100, y + 4), a, fill=(250, 250, 250), font=f); d.text((W - 30, y + 4), b, fill=(250, 210, 60), font=f, anchor='ra')
    return fn

def pickup_fn(k):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(14, 16, 20))
        f = ImageFont.truetype(FK, 34); fb = ImageFont.truetype(FK, 64)
        d.text((W * .25, 36), '준비 중', fill=(200, 200, 200), font=f, anchor='mm'); d.text((W * .75, 36), '완료', fill=(120, 240, 120), font=f, anchor='mm')
        d.line([(W / 2, 10), (W / 2, H_ - 10)], fill=(80, 80, 80), width=3)
        prep = [118, 119, 121, 122] if k == 0 else [119, 121, 122, 123]
        done = [115, 116, 117] if k == 0 else [116, 117, 118]
        for i, n in enumerate(prep): d.text((W * .25, 100 + i * 70), str(n), fill=(230, 230, 230), font=fb, anchor='mm')
        for i, n in enumerate(done): d.text((W * .75, 100 + i * 70), str(n), fill=(255, 220, 80) if (k == 1 and i == 2) else (120, 240, 120), font=fb, anchor='mm')
    return fn

def burger_joint(rt):
    X0, X1, Y0, Y1, H = -7, 7, -5, 5, 3.4
    rr = random.Random(2323)
    uv_box(box('floor', (14, 10, .04), (0, 0, -.02), mat('FFD_Floor', 0xffffff, 0, .3, tex=_tex('ffd_floor.jpg', (512, 512), tile_tex((214, 210, 204), (60, 60, 64), 8)), coat=.5), rt), 1.0)
    box('ceiling', (14, 10, .04), (0, 0, H + .02), mat('FFD_Ceil', 0x2a2a2e, 0, .8), rt)
    wm = mat('FFD_Wall', 0xe8e4dc, 0, .7)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), []), ('w_e', (X1, Y0), (X1, Y1), []), ('w_w', (X0, Y0), (X0, Y1), []), ('w_s', (X0, Y0), (X1, Y0), [(1.0, 12.4, .3, 3.0)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    box('window', (11.4, .02, 2.7), (.7, Y0, 1.65), mat('FFD_Glass', 0xd8e4e8, 0, .05, alpha=.18), rt)
    dr = node('door', rt, (-5.4, Y0, 0))
    box('door_g', (1.0, .03, 2.4), (.5, 0, 1.2), mat('FFD_Glass', 0xd8e4e8, 0, .05, alpha=.25), dr)
    stick('door_h', (.9, -.06, .9), (.9, -.06, 1.4), .015, M_chrome(), dr, 6)
    sign('win_logo', ['KURO버거'], 3.2, .6, (3.5, Y0 - .02, 2.6), (200, 30, 30), (255, 220, 80), rt, fs=110, emit=.8, res=(800, 150))
    box('street', (30, 8, .04), (0, -9.5, -.03), mat('FFD_Asph', 0x2a2c30, 0, .7), rt)
    box('red_wall', (14, .05, 1.2), (0, Y1 - .1, 2.8), mat('FFD_Red', 0xc82020, 0, .45, coat=.5), rt)
    # counter
    ct = node('counter', rt, (0, 1.6, 0))
    box('ct_b', (8, .8, 1.05), (0, 0, .52), mat('FFD_Red', 0xc82020, 0, .45, coat=.5), ct)
    box('ct_top', (8.1, .9, .05), (0, 0, 1.07), mat('FFD_Steel', 0xc8ccd0, .8, .25), ct)
    for k in range(3):
        box(f'pos{k}', (.35, .25, .3), (-2.5 + k * 2.5, .1, 1.25), M_blackgloss(), ct, rot=(-.4, 0, 0))
        box(f'pos{k}_s', (.3, .01, .2), (-2.5 + k * 2.5, -.03, 1.27), glow('FFD_POS', 0x80c0ff, 3), ct, rot=(-.4, 0, 0))
    for k in range(5): box(f'tray{k}', (.45, .35, .02), (3.2, 0, 1.1 + k * .022), mat('FFD_Tray', 0xd82a2a, 0, .4), ct)
    # menu boards over counter (three, swap)
    boards = []
    for k in range(3):
        bd = node(f'menu{k}', rt, (-3 + k * 3, Y1 - .14, 2.75))
        set_ = []
        for v in range(2):
            vn = node(f'mbn{k}_{v}', bd)
            plane_uv(f'mb{k}_{v}', 2.7, 1.5, (0, -.005 * v, 0), mat(f'FFD_Menu{(k + v) % 3}', 0xffffff, 0, .4, tex=_tex(f'ffd_menu{(k + v) % 3}.jpg', (720, 400), menu_fn((k + v) % 3)), emit=0xffffff, emit_tex=True, emit_s=1.0), vn)
            set_.append(vn)
        set_[1].scale = OFF
        boards.append(set_)
    pk = node('pickup', rt, (5.5, Y1 - .14, 2.75))
    pks = []
    for v in range(2):
        vn = node(f'pk{v}', pk)
        plane_uv(f'pk_s{v}', 1.4, 1.0, (0, -.005 * v, 0), mat(f'FFD_Pick{v}', 0xffffff, 0, .4, tex=_tex(f'ffd_pick{v}.jpg', (500, 360), pickup_fn(v)), emit=0xffffff, emit_tex=True, emit_s=1.0), vn)
        pks.append(vn)
    pks[1].scale = OFF
    # kitchen line behind counter
    kt = node('kitchen', rt, (0, 3.6, 0))
    box('kt_hood', (8, 1.2, .5), (0, 0, 2.3), mat('FFD_Steel', 0xc8ccd0, .8, .25), kt)
    for k in range(4):
        x = -3 + k * 2
        box(f'kt_unit{k}', (1.8, 1.0, .9), (x, 0, .45), mat('FFD_Steel', 0xc8ccd0, .8, .25), kt)
        if k < 2:
            box(f'grill{k}', (1.7, .9, .03), (x, 0, .92), mat('FFD_Grill', 0x1a1a1c, .6, .4), kt)
            for j in range(6): cyl(f'patty{k}{j}', .06, .025, (x - .6 + (j % 3) * .55, -.2 + (j // 3) * .4, .935), mat('FFD_Patty', 0x4a2a1a, 0, .6), kt, 12)
        else:
            box(f'fryer{k}', (1.6, .8, .05), (x, 0, .9), mat('FFD_Oil', 0xc8902a, .2, .1, coat=1), kt)
    baskets = []
    for k in range(2):
        bk = node(f'basket{k}', kt, (1 + k * 2, 0, 1.15))
        box(f'bk{k}', (.4, .3, .2), (0, 0, 0), mat('FFD_Mesh', 0x8a8a8a, .8, .4, alpha=.6), bk)
        stick(f'bk{k}_h', (0, -.15, .05), (0, -.5, .15), .015, M_blackmatte(), bk, 6)
        baskets.append(bk)
    smoke = node('grill_smoke', kt, (-2, 0, 1.1))
    for k in range(10): sphere(f'gs{k}', .1 + k * .03, (rr.uniform(-.8, .8), rr.uniform(-.3, .3), k * .12), mat('FFD_Smoke', 0xe0e0e0, 0, .9, alpha=.18), smoke, 6, 4)
    # drink machine
    dm = node('drinks', rt, (-6.0, 2.6, 0))
    box('dm_b', (.9, .6, 1.5), (0, 0, .75), mat('FFD_Drink', 0x1a1a1c, .4, .3), dm)
    box('dm_face', (.85, .02, .5), (0, -.31, 1.2), glow('FFD_DrinkF', 0xd82a2a, 2), dm)
    for k in range(4): cyl(f'dm_n{k}', .03, .1, (-.3 + k * .2, -.25, .7), M_chrome(), dm, 8)
    # kiosks
    for k in range(2):
        ks = node(f'kiosk{k}', rt, (-5.5 + k * 1.2, -1.5, 0))
        box(f'ks{k}_b', (.7, .3, 1.7), (0, 0, .85), mat('FFD_Kiosk', 0xf4f4f0, .2, .3), ks)
        box(f'ks{k}_s', (.6, .01, 1.0), (0, -.16, 1.2), glow('FFD_KioskS', 0xe8f0ff, 3), ks)
    # booths and high tables
    for k in range(3):
        bg = node(f'booth{k}', rt, (X1 - 1.0, -3.6 + k * 2.4, 0))
        box(f'bt{k}_t', (.8, 1.1, .04), (-.2, 0, .74), mat('FFD_Table', 0xe8e0d0, 0, .4), bg)
        stick(f'bt{k}_leg', (-.2, 0, 0), (-.2, 0, .74), .04, M_satin(), bg, 6)
        for sy in (-1, 1):
            rbox(f'bt{k}_s{sy}', (.9, .5, .45), (-.2, sy * .85, .22), mat('FFD_Red', 0xc82020, 0, .45, coat=.5), bg, .06)
            rbox(f'bt{k}_bk{sy}', (.9, .15, .7), (-.2, sy * 1.1, .8), mat('FFD_Red', 0xc82020, 0, .45, coat=.5), bg, .05)
        lathe(f'bt{k}_lamp', [(.0, 0), (.22, -.18)], (-.2, 0, H - .6), mat('FFD_Lamp', 0xe8b030, .3, .3, double=True), bg, 14, close_top=False)
        sphere(f'bt{k}_bulb', .05, (-.2, 0, H - .66), glow('FFD_Bulb', 0xffe0b0, 12), bg, 8, 6)
        stick(f'bt{k}_cord', (-.2, 0, H - .6), (-.2, 0, H), .006, M_blackmatte(), bg, 3)
        if k == 1:
            for j, (x, y) in enumerate(((-.3, -.25), (-.1, .25))):
                lathe(f'bt_wrap{j}', [(.0, 0), (.06, 0), (.065, .07), (0, .08)], (x, y, .76), mat('FFD_Wrap', 0xf0e0b0, 0, .7), bg, 12)
            box('bt_fries', (.08, .05, .1), (-.4, .05, .81), mat('FFD_FryBox', 0xd82a2a, 0, .5), bg)
    for k in range(4):
        x = -3.5 + k * 1.6; ht = node(f'hightable{k}', rt, (x, -3.6, 0))
        box(f'ht{k}_t', (1.2, .6, .04), (0, 0, 1.05), mat('FFD_Table', 0xe8e0d0, 0, .4), ht)
        stick(f'ht{k}_l', (0, 0, 0), (0, 0, 1.05), .04, M_satin(), ht, 6)
        for sx in (-1, 1):
            stick(f'ht{k}_st{sx}', (sx * .35, .5, 0), (sx * .35, .5, .75), .025, M_satin(), ht, 6)
            cyl(f'ht{k}_ss{sx}', .18, .05, (sx * .35, .5, .75), mat('FFD_Red', 0xc82020, 0, .45, coat=.5), ht, 14)
    box('tray_return', (1.2, .5, 1.0), (-6.4, -.2, .5), mat('FFD_Steel', 0xc8ccd0, .8, .25), rt)
    lights = node('lights', rt)
    for k in range(5): box(f'dl{k}', (.5, .5, .03), (-5 + k * 2.5, 0, H - .03), glow('FFD_DL', 0xfff4e4, 14), lights)
    box('kt_light', (7, .3, .03), (0, 3.6, 2.04), glow('FFD_KL', 0xf4f8ff, 10), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, (a, b) in enumerate(boards):
        t0 = 2.0 + k * .3
        clip(a, 'menus', 'scale', [(0, (1, 1, 1)), (t0, (1, 1, 1)), (t0 + .02, OFF), (D_, OFF)], linear=True)
        clip(b, 'menus', 'scale', [(0, OFF), (t0, OFF), (t0 + .02, (1, 1, 1)), (D_, (1, 1, 1))], linear=True)
    clip(pks[0], 'pickup', 'scale', [(0, (1, 1, 1)), (1.5, (1, 1, 1)), (1.52, OFF), (D_, OFF)], linear=True)
    clip(pks[1], 'pickup', 'scale', [(0, OFF), (1.5, OFF), (1.52, (1, 1, 1)), (D_, (1, 1, 1))], linear=True)
    for i, bk in enumerate(baskets): clip(bk, 'fryer', 'location', [(0, (1 + i * 2, 0, 1.15)), (.5 + i * .4, (1 + i * 2, 0, 1.15)), (1.0 + i * .4, (1 + i * 2, 0, .95)), (3.5 + i * .4, (1 + i * 2, 0, .95)), (4.0 + i * .4, (1 + i * 2, 0, 1.15)), (D_, (1 + i * 2, 0, 1.15))])
    clip(smoke, 'grill', 'scale', [(t / 10, (1 + .2 * math.sin(t / 10 * 2), 1, 1 + .3 * math.sin(t / 10 * 1.3))) for t in range(61)])
    clip(dr, 'door', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.2, (0, 0, -1.4)), (2.6, (0, 0, -1.4)), (3.3, (0, 0, 0)), (D_, (0, 0, 0))])
    return rt

for f in (bamboo_walk, burger_joint): f.keep_origin = True
ASSETS = {'ka_set_bamboo_walk': bamboo_walk, 'ka_set_burger_joint': burger_joint}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
