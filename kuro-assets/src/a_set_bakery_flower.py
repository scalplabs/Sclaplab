"""Walk-in sets: a neighbourhood bakery cafe and a flower shop.
ka_set_bakery_cafe: KURO 베이커리 (about 8 x 7 m): a curved glass display case with cakes and pastries, wall shelves of
  bread in baskets (loaves, baguettes, croissants, rolls), a counter with a register, card reader, tongs and trays, a
  menu board, a tiled deck oven with a glowing window and a peel, café tables with chairs, pendant lamps, and a glass
  shop front with the shop name.  Clips: 'illuminate', 'oven' (oven glow breathes), 'door' (front door swings open).
ka_set_flower_shop: KURO 꽃집 (about 6 x 5 m): tiered stands of buckets with roses, tulips, sunflowers, hydrangeas and
  baby's breath, a glass-door flower cooler, dried flowers hanging from a ceiling rack, a work table with wrapping paper,
  ribbon, scissors and a bouquet in progress, potted plants, a counter, string lights and a shop-front sign.
  Clips: 'illuminate', 'cooler' (cooler door opens), 'door'.
All names fictional (KURO).  run: python3 a_set_bakery_flower.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex

PI = math.pi
OFF = (.001, .001, .001)

def M_crust(k=0): return mat(f'BK_Crust{k}', (0xb8742e, 0xc88a3e, 0x9a5a22, 0xd8a050)[k % 4], 0, .7, coat=.2)

def loaf(name, parent, loc, kind, rz=0, k=0):
    g = node(name, parent, loc, (0, 0, rz))
    if kind == 'loaf':
        sphere(f'{name}_b', .1, (0, 0, .05), M_crust(k), g, 12, 8, scale=(1.6, 1.0, .75))
        for q in range(3): box(f'{name}_cut{q}', (.02, .14, .01), ((q - 1) * .06, 0, .12), mat('BK_Cut', 0xe8c890, 0, .8), g, rot=(0, .3, .4))
    elif kind == 'baguette':
        sphere(f'{name}_b', .045, (0, 0, .03), M_crust(k), g, 10, 6, scale=(7, 1, .8))
    elif kind == 'croissant':
        torus(f'{name}_b', .05, .028, (0, 0, .025), M_crust(3), g, 12, 8, arc=PI * 1.3, a0=-PI * .65 - PI / 2)
    else:
        sphere(f'{name}_b', .045, (0, 0, .035), M_crust(k), g, 10, 8, scale=(1, 1, .8))
    return g

def cake(name, parent, loc, col, top):
    g = node(name, parent, loc)
    cyl(f'{name}_body', .1, .09, (0, 0, .045), mat(f'BK_Cake{col:06x}', col, 0, .6), g, 20)
    cyl(f'{name}_plate', .12, .01, (0, 0, .0), mat('BK_Plate', 0xf8f8f4, 0, .2), g, 20)
    for q in range(8):
        a = q * PI / 4
        sphere(f'{name}_top{q}', .018, (.075 * math.cos(a), .075 * math.sin(a), .095), mat(f'BK_Top{top:06x}', top, 0, .4, coat=.4), g, 8, 6)
    return g

def bakery_cafe(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3.5, 3.5, 3.0
    box('floor', (8, 7, .04), (0, 0, -.02), mat('BK_Floor', 0xffffff, 0, .4, tex=_tex('bk_floor.jpg', (512, 512), tile_tex((196, 168, 132), (150, 130, 104), 6)), coat=.3), rt)
    box('ceiling', (8, 7, .04), (0, 0, H + .02), mat('BK_Ceil', 0xf0ebe2, 0, .8), rt)
    wm = mat('BK_Wall', 0xf2e8d8, 0, .7)
    brick = mat('BK_Brick', 0xffffff, 0, .85, tex='brick_red_col.jpg' if os.path.exists(os.path.join(TEX, 'brick_red_col.jpg')) else None)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.12)
    # glass front with door
    box('front_lo', (8, .12, .5), (0, Y0, .25), mat('BK_Front', 0x3a2a20, 0, .5), rt)
    box('front_hi', (8, .12, .4), (0, Y0, H - .2), mat('BK_Front', 0x3a2a20, 0, .5), rt)
    for x in (-4, -2, 0.6, 2.2, 4): box(f'front_mull{x}', (.08, .12, H), (x, Y0, H / 2), mat('BK_Front', 0x3a2a20, 0, .5), rt)
    gl = mat('BK_Glass', 0xdfe8ec, 0, .02, transm=.95, alpha=.1)
    for a, b in ((-4, -2), (-2, 0.6 - 1.0), (2.2, 4)): box(f'front_glass{a}', (b - a, .02, H - .9), ((a + b) / 2, Y0, .5 + (H - .9) / 2), gl, rt)
    box('front_glass_d', (1.6, .02, H - .9), (1.4, Y0, .5 + (H - .9) / 2), gl, rt)
    dr = node('door', rt, (-.4, Y0, 0))
    for nm_, sz, lc in (('l', (.08, .06, 2.3), (.04, 0, 1.15)), ('r', (.08, .06, 2.3), (.96, 0, 1.15)), ('t', (1.0, .06, .1), (.5, 0, 2.25)), ('b', (1.0, .06, .2), (.5, 0, .1))): box(f'door_frame_{nm_}', sz, lc, mat('BK_Front', 0x3a2a20, 0, .5), dr)
    box('door_glass', (.8, .07, 1.9), (.5, 0, 1.2), gl, dr)
    stick('door_handle', (.85, -.06, .9), (.85, -.06, 1.3), .015, mat('BK_Brass', 0xc8a050, 1, .3), dr, 8)
    sign('bk_shop_name', ['KURO 베이커리'], 3.2, .5, (-2.0, Y0 - .07, H - .2), (58, 42, 32), (240, 210, 150), rt, res=(1200, 190), emit=0)
    sign('bk_decal', ['FRESH BAKED DAILY'], 1.8, .25, (-3.0, Y0 - .02, 1.3), (255, 255, 255), (180, 120, 60), rt, res=(900, 125), emit=0)
    # display case (L-shaped counter front)
    cs = node('case', rt, (0, .4, 0))
    rbox('case_base', (3.4, .7, .9), (0, 0, .45), mat('BK_CaseBase', 0xffffff, 0, .6, tex='wood_oak_col.jpg'), cs, .02)
    box('case_shelf', (3.3, .6, .02), (0, 0, .92), mat('BK_Marble', 0xf2f0ec, 0, .2, coat=.6), cs)
    box('case_shelf2', (3.3, .45, .02), (0, .05, 1.18), gl, cs)
    box('case_glass_f', (3.4, .02, .55), (0, -.36, 1.15), gl, cs, rot=(.25, 0, 0))
    box('case_top', (3.4, .3, .02), (0, .2, 1.43), gl, cs)
    cols = [(0xf4e8e0, 0xd82a40), (0x5a3020, 0xf4e8e0), (0xf8f0c8, 0xf0c020), (0xf0c8d0, 0xf8f8f8), (0x9ac85a, 0xf4f0e0)]
    for k in range(10): cake(f'cake{k}', cs, (-1.45 + k * .32, -.1 + (k % 2) * .2, .93), *cols[k % 5])
    for k in range(12): loaf(f'pastry{k}', cs, (-1.5 + k * .27, .05, 1.19), ('croissant', 'roll')[k % 2], k * .4, k)
    lit = node('case_light', cs); box('case_led', (3.3, .03, .01), (0, -.2, 1.41), glow('BK_CaseLED', 0xfff0d8, 12), lit); lit.scale = OFF
    # counter + register
    ct = node('counter', rt, (2.6, 1.7, 0))
    rbox('ct_body', (1.6, .7, 1.0), (0, 0, .5), mat('BK_CaseBase', 0xffffff, 0, .6, tex='wood_oak_col.jpg'), ct, .02)
    box('ct_top', (1.7, .8, .04), (0, 0, 1.02), mat('BK_Marble', 0xf2f0ec, 0, .2, coat=.6), ct)
    rbox('pos', (.35, .3, .1), (-.3, .1, 1.1), M_blackgloss(), ct, .02)
    rbox('pos_screen', (.32, .03, .22), (-.3, .2, 1.27), M_blackgloss(), ct, .01, rot=(-.3, 0, 0))
    rbox('cardreader', (.08, .14, .03), (.0, -.1, 1.06), M_blackmatte(), ct, .01)
    for q in range(4): box(f'tray{q}', (.36, .28, .015), (.5, -.2, 1.05 + q * .02), mat('BK_Tray', 0xc8a050, .8, .3), ct)
    stick('tongs', (.3, .1, 1.06), (.52, .18, 1.06), .008, M_chrome(), ct, 6)
    # shelves of bread on back wall
    sh = node('shelves', rt, (-1.2, Y1 - .3, 0))
    for z in (.6, 1.1, 1.6, 2.1):
        box(f'shelf{z}', (4.4, .45, .04), (0, 0, z), mat('BK_Shelf', 0xffffff, 0, .6, tex='wood_oak_col.jpg'), sh)
        for k in range(7):
            x = -1.9 + k * .63
            rbox(f'basket{z}{k}', (.5, .35, .1), (x, 0, z + .07), mat('BK_Basket', 0xb8945a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1.5), sh, .03)
            kind = ('loaf', 'baguette', 'roll', 'croissant')[(k + int(z * 2)) % 4]
            n = 2 if kind in ('loaf', 'baguette') else 4
            for q in range(n): loaf(f'b{z}{k}{q}', sh, (x + (q - (n - 1) / 2) * (.2 if n == 2 else .1), 0, z + .12), kind, .3 * q, k + q)
    for x in (-2.2, 2.2): box(f'shelf_side{x}', (.05, .45, 2.2), (x, 0, 1.1), mat('BK_Shelf', 0xffffff, 0, .6, tex='wood_oak_col.jpg'), sh)
    # menu board
    sign('bk_menu', ['MENU', '아메리카노 3,500', '카페라떼 4,000', '소금빵 2,800', '크루아상 3,200'], 1.8, 1.0, (X1 - .07, 1.7, 2.1), (34, 38, 34), (240, 236, 220), rt, (0, 0, -PI / 2), res=(900, 500), emit=0)
    # deck oven in right-back corner
    ov = node('oven', rt, (X1 - .7, -.6, 0), (0, 0, -PI / 2))
    rbox('oven_body', (1.6, 1.1, 1.8), (0, 0, .9), mat('BK_Oven', 0xffffff, 0, .7, tex=_tex('bk_oventile.jpg', (512, 512), tile_tex((176, 72, 52), (120, 110, 100), 10))), ov, .04)
    oglow = []
    for q, z in enumerate((.7, 1.3)):
        box(f'oven_door{q}', (1.3, .04, .4), (0, -.56, z), M_satin(), ov)
        box(f'oven_win{q}', (.9, .045, .2), (0, -.565, z), glow('BK_OvenGlow', 0xff8a30, 6), ov)
    stick('peel', (.7, -.6, .1), (.75, -.9, 1.8), .02, mat('BK_Peel', 0xc8a070, 0, .6), ov, 8)
    og = node('oven_glow', ov); sphere('oven_light', .1, (0, -.7, 1.0), glow('BK_OvenHalo', 0xff8a30, 3), og, 8, 6, scale=(4, .5, 3)); oglow.append(og)
    # tables + chairs
    for k, (x, y) in enumerate(((-3.0, -2.3), (-1.6, -2.3), (-3.0, -1.1))):
        t = node(f'table{k}', rt, (x, y, 0))
        cyl(f't{k}_top', .35, .03, (0, 0, .74), mat('BK_Marble', 0xf2f0ec, 0, .2, coat=.6), t, 24)
        stick(f't{k}_leg', (0, 0, 0), (0, 0, .74), .03, M_blackmatte(), t, 10)
        cyl(f't{k}_foot', .22, .02, (0, 0, .01), M_blackmatte(), t, 20)
        lathe(f't{k}_cup', [(0, 0), (.035, 0), (.04, .08), (.036, .08), (.031, .005), (0, .005)], (.1, 0, .755), mat('BK_Cup', 0xf8f8f4, 0, .2), t, 16)
        loaf(f't{k}_bun', t, (-.1, .05, .755), 'croissant', k)
        for s in (-1, 1):
            c = node(f't{k}_chair{s}', t, (s * .55, 0, 0), (0, 0, PI / 2 * s))
            rbox(f't{k}c{s}_seat', (.42, .42, .04), (0, 0, .46), mat('BK_ChairWood', 0xffffff, 0, .6, tex='wood_oak_col.jpg'), c, .02)
            rbox(f't{k}c{s}_back', (.42, .03, .35), (0, -.2, .72), mat('BK_ChairWood', 0xffffff, 0, .6, tex='wood_oak_col.jpg'), c, .01)
            for qx in (-1, 1):
                for qy in (-1, 1): stick(f't{k}c{s}_leg{qx}{qy}', (qx * .18, qy * .18, 0), (qx * .18, qy * .18, .45), .015, M_blackmatte(), c, 6)
    lights = node('lights', rt)
    for k, (x, y) in enumerate(((-2.3, -1.7), (-.6, .4), (.6, .4), (2.6, 1.7), (-1.2, 2.2))):
        stick(f'pend_cord{k}', (x, y, H), (x, y, 2.2), .006, M_blackmatte(), rt, 6)
        lathe(f'pend_shade{k}', [(0, .25), (.06, .25), (.2, 0), (.19, -.01), (.05, .24), (0, .24)], (x, y, 1.95), mat('BK_Shade', 0x2a2e30, .4, .4, double=True), rt, 20)
        sphere(f'pend_bulb{k}', .05, (x, y, 1.97), glow('BK_Bulb', 0xffd8a0, 30), lights, 10, 8)
    lights.scale = OFF
    plant('plant', rt, (X0 + .5, Y1 - .5, 0))
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(lit, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(og, 'oven', 'scale', [(t, tuple([.7 + .3 * math.sin(t * 2.5)] * 3)) for t in [i * .25 for i in range(17)]])
    clip(dr, 'door', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.2, (0, 0, -1.4)), (2.6, (0, 0, -1.4)), (D_, (0, 0, 0))])
    return rt

FLW = {'rose_red': 0xc8102a, 'rose_pink': 0xf07a9a, 'rose_white': 0xf8f4ee, 'tulip_yel': 0xf8c820, 'tulip_ora': 0xf06a20,
       'hydr_blue': 0x6a8ad8, 'hydr_purp': 0xa07ad0, 'gyp': 0xfafaf8, 'sun': 0xf8c020, 'lily': 0xf8f0f0}

def flower(name, parent, loc, kind, col):
    g = node(name, parent, loc)
    stem = mat('FL_Stem', 0x3a7a32, 0, .7)
    m = mat(f'FL_{kind}', col, 0, .6)
    if kind.startswith('rose'):
        sphere(f'{name}_h', .028, (0, 0, 0), m, g, 8, 6, scale=(1, 1, .85))
        for q in range(4): sphere(f'{name}_p{q}', .022, (.018 * math.cos(q * 1.57), .018 * math.sin(q * 1.57), -.008), m, g, 6, 4, scale=(1, 1, .6))
    elif kind.startswith('tulip'):
        lathe(f'{name}_h', [(0, -.03), (.022, -.025), (.025, .01), (.016, .035), (.0, .03)], (0, 0, 0), m, g, 10)
    elif kind.startswith('hydr'):
        for q in range(7): sphere(f'{name}_c{q}', .03, (.03 * math.cos(q), .03 * math.sin(q), .01 * (q % 2)), m, g, 6, 4)
    elif kind == 'gyp':
        for q in range(6): sphere(f'{name}_c{q}', .009, (.035 * math.cos(q), .035 * math.sin(q), .02 * (q % 3)), m, g, 5, 3)
    elif kind == 'sun':
        cyl(f'{name}_p', .06, .01, (0, 0, 0), m, g, 16, rot=(.5, 0, 0))
        cyl(f'{name}_c', .03, .015, (0, -.003, .002), mat('FL_SunC', 0x4a2a14, 0, .8), g, 12, rot=(.5, 0, 0))
    else:
        for q in range(5): sphere(f'{name}_p{q}', .03, (.025 * math.cos(q * 1.257), .025 * math.sin(q * 1.257), 0), m, g, 6, 4, scale=(1.4, .6, .3))
    return g

def bucket(name, parent, loc, kind, n=9, seed=0):
    g = node(name, parent, loc)
    lathe(f'{name}_pail', [(0, 0), (.11, 0), (.14, .3), (.135, .3), (.105, .005), (0, .005)], (0, 0, 0), mat('FL_Pail', 0xa8b0b4, .8, .3), g, 18)
    r = random.Random(seed); stem = mat('FL_Stem', 0x3a7a32, 0, .7)
    for q in range(n):
        a = r.uniform(0, 2 * PI); rr = r.uniform(0, .09); h = r.uniform(.55, .75)
        x, y = rr * math.cos(a), rr * math.sin(a)
        stick(f'{name}_s{q}', (x * .6, y * .6, .05), (x * 1.6, y * 1.6, h), .004, stem, g, 4)
        flower(f'{name}_f{q}', g, (x * 1.6, y * 1.6, h), kind, FLW[kind])
        if q % 3 == 0: sphere(f'{name}_leaf{q}', .03, (x * 1.3, y * 1.3, h - .15), mat('FL_Leaf', 0x2e6a2a, 0, .7), g, 6, 4, scale=(1.6, .4, .2))
    return g

def flower_shop(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.5, 2.5, 2.8
    box('floor', (6, 5, .04), (0, 0, -.02), mat('FL_Floor', 0xffffff, 0, .5, tex='wood_pine_col.jpg', coat=.2), rt)
    box('ceiling', (6, 5, .04), (0, 0, H + .02), mat('FL_Ceil', 0xf4f2ec, 0, .8), rt)
    wm = mat('FL_Wall', 0xe8eee4, 0, .7)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.12)
    gl = mat('FL_Glass', 0xdfe8ec, 0, .02, transm=.95, alpha=.1)
    fr = mat('FL_Frame', 0x2e4a3a, 0, .5)
    box('front_lo', (6, .1, .45), (0, Y0, .225), fr, rt); box('front_hi', (6, .1, .5), (0, Y0, H - .25), fr, rt)
    for x in (-3, -1.4, .2, 1.2, 3): box(f'mull{x}', (.07, .1, H), (x, Y0, H / 2), fr, rt)
    for a, b in ((-3, -1.4), (-1.4, .2), (1.2, 3)): box(f'glass{a}', (b - a, .02, H - .95), ((a + b) / 2, Y0, .45 + (H - .95) / 2), gl, rt)
    dr = node('door', rt, (.2, Y0, 0))
    for nm_, sz, lc in (('l', (.07, .05, 2.25), (.035, 0, 1.125)), ('r', (.07, .05, 2.25), (.965, 0, 1.125)), ('t', (1.0, .05, .1), (.5, 0, 2.2)), ('b', (1.0, .05, .2), (.5, 0, .1))): box(f'door_frame_{nm_}', sz, lc, fr, dr)
    box('door_glass', (.82, .06, 1.9), (.5, 0, 1.15), gl, dr)
    sign('fl_shop_name', ['KURO 꽃집'], 2.4, .4, (-1.4, Y0 - .06, H - .25), (46, 74, 58), (250, 246, 236), rt, res=(1000, 170), emit=0)
    # tiered stands
    for side, (x0, rz) in enumerate(((X0 + .5, PI / 2), (X1 - .5, -PI / 2))):
        st = node(f'stand{side}', rt, (x0, .2, 0), (0, 0, rz))
        for tier in range(3):
            z = .05 + tier * .32; dy = -.35 + tier * .3
            box(f'st{side}_tier{tier}', (3.4, .3, .04), (0, -dy, z), mat('FL_Stand', 0xffffff, 0, .6, tex='wood_pine_col.jpg'), st)
            kinds = list(FLW)
            for k in range(6):
                kind = kinds[(k + tier * 3 + side * 5) % len(kinds)]
                bucket(f'bk{side}{tier}{k}', st, (-1.4 + k * .56, -dy, z + .02), kind, 8, side * 100 + tier * 10 + k)
        for x in (-1.65, 1.65): box(f'st{side}_side{x}', (.04, 1.0, .75), (x, 0, .38), mat('FL_Stand', 0xffffff, 0, .6, tex='wood_pine_col.jpg'), st)
    # cooler on back wall
    co = node('cooler', rt, (-1.2, Y1 - .4, 0))
    cm = mat('FL_Cooler', 0xe8ece8, .3, .4)
    box('co_back', (1.6, .05, 2.1), (0, .33, 1.05), cm, co)
    for sx in (-1, 1): box(f'co_side{sx}', (.05, .7, 2.1), (sx * .78, 0, 1.05), cm, co)
    box('co_top', (1.6, .7, .12), (0, 0, 2.04), cm, co); box('co_bot', (1.6, .7, .3), (0, 0, .15), cm, co)
    sign('fl_cooler_sign', ['FRESH FLOWERS'], 1.2, .1, (0, -.36, 2.04), (46, 74, 58), (255, 255, 255), co, res=(800, 70), emit=.6)
    box('co_inner', (1.5, .02, 1.9), (0, .3, 1.05), glow('FL_CoolerBack', 0xe8f4ff, 2), co)
    for z in (.5, 1.1, 1.6):
        box(f'co_shelf{z}', (1.5, .55, .02), (0, 0, z), gl, co)
        for k in range(3): bucket(f'co_b{z}{k}', co, (-.5 + k * .5, 0, z + .01), list(FLW)[(k + int(z * 3)) % len(FLW)], 5, int(z * 10) + k)
    cdr = node('cooler_door', co, (-.78, -.36, 0))
    box('co_door_glass', (1.54, .03, 1.95), (.77, 0, 1.08), mat('FL_CoolGlass', 0xe0eef4, .1, .02, transm=.9, alpha=.2), cdr)
    box('co_door_frame', (1.56, .04, .05), (.78, 0, 2.06), M_satin(), cdr)
    stick('co_handle', (1.45, -.04, .8), (1.45, -.04, 1.4), .012, M_satin(), cdr, 8)
    # work table with bouquet in progress
    wt = node('worktable', rt, (1.0, 1.2, 0))
    box('wt_top', (1.6, .8, .05), (0, 0, .88), mat('FL_Work', 0xffffff, 0, .6, tex='wood_oak_col.jpg'), wt)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'wt_leg{sx}{sy}', (.06, .06, .86), (sx * .74, sy * .34, .43), mat('FL_Work', 0xffffff, 0, .6, tex='wood_oak_col.jpg'), wt)
    box('wt_paper', (.7, .5, .003), (-.3, -.05, .905), mat('FL_Kraft', 0xc8a878, 0, .8), wt, rot=(0, 0, .3))
    box('wt_paper2', (.6, .45, .003), (-.25, .0, .908), mat('FL_Wrap', 0xf4d8e0, 0, .5, alpha=.8), wt, rot=(0, 0, -.2))
    bq = node('bouquet', wt, (-.3, -.05, .92), (0, PI / 2 - .2, 0))
    for q in range(14):
        a = q * 2.4; rr = .03 + (q % 4) * .015
        stick(f'bq_s{q}', (0, 0, 0), (rr * math.cos(a), rr * math.sin(a), .35), .004, mat('FL_Stem', 0x3a7a32, 0, .7), bq, 4)
        kind = ('rose_red', 'rose_pink', 'gyp')[q % 3]
        flower(f'bq_f{q}', bq, (rr * math.cos(a) * 1.3, rr * math.sin(a) * 1.3, .37), kind, FLW[kind])
    torus('ribbon_roll', .05, .02, (.4, .1, .93), mat('FL_Ribbon', 0xd82a50, 0, .4, coat=.4), wt, 16, 8)
    stick('scissor_a', (.2, -.2, .91), (.38, -.12, .91), .006, M_chrome(), wt, 6)
    stick('scissor_b', (.2, -.12, .91), (.38, -.2, .91), .006, M_chrome(), wt, 6)
    # counter
    ct = node('counter', rt, (1.8, -1.2, 0))
    rbox('ct_body', (1.2, .6, .95), (0, 0, .475), mat('FL_Counter', 0x2e4a3a, 0, .5), ct, .02)
    box('ct_top', (1.3, .7, .04), (0, 0, .97), mat('FL_Work', 0xffffff, 0, .6, tex='wood_oak_col.jpg'), ct)
    rbox('ct_pos', (.3, .25, .08), (.2, .1, 1.03), M_blackgloss(), ct, .02)
    lathe('ct_vase', [(0, 0), (.06, 0), (.08, .1), (.04, .22), (.045, .25), (0, .24)], (-.35, 0, .99), mat('FL_Vase', 0xd8e8f0, 0, .05, transm=.8, alpha=.4), ct, 16)
    for q in range(3): flower(f'ct_tulip{q}', ct, (-.35 + (q - 1) * .03, 0, 1.42 + q * .02), 'tulip_ora', FLW['tulip_ora'])
    for q in range(3): stick(f'ct_ts{q}', (-.35, 0, 1.1), (-.35 + (q - 1) * .03, 0, 1.4 + q * .02), .004, mat('FL_Stem', 0x3a7a32, 0, .7), ct, 4)
    # ceiling dried-flower rack + string lights
    rk = node('rack', rt, (.8, .2, H - .35))
    stick('rack_bar', (-1.2, 0, 0), (1.2, 0, 0), .02, mat('FL_Branch', 0x8a6a48, 0, .8), rk, 8)
    for q in range(10):
        x = -1.1 + q * .245
        stick(f'rack_tie{q}', (x, 0, 0), (x, 0, -.25), .003, mat('FL_Twine', 0xc8b088, 0, .9), rk, 4)
        for b_ in range(5):
            a_ = b_ * 1.257; stick(f'dried{q}_st{b_}', (x, 0, -.25), (x + .04 * math.cos(a_), .04 * math.sin(a_), -.55), .003, mat('FL_DriedStem', 0x8a7a50, 0, .9), rk, 4)
            sphere(f'dried{q}_h{b_}', .025, (x + .045 * math.cos(a_), .045 * math.sin(a_), -.57), mat(f'FL_Dried{q % 3}', (0xa86a4a, 0x9a5a6a, 0xc8b080)[q % 3], 0, .9), rk, 6, 4)
    lights = node('lights', rt)
    for q in range(24):
        t = q / 23; x = X0 + .2 + t * 5.6; y = Y0 + .4 + .3 * math.sin(t * PI * 3)
        sphere(f'bulb{q}', .025, (x, y, H - .15 - .12 * math.sin(t * PI * 2) ** 2), glow('FL_Bulb', 0xffd8a0, 30), lights, 8, 6)
    for k, (x, y) in enumerate(((-1.2, .2), (1.2, .2), (0, -1.4))):
        box(f'spot{k}', (.5, .5, .02), (x, y, H - .01), glow('FL_Panel', 0xfff6ea, 10), lights)
    lights.scale = OFF
    for k, (x, y) in enumerate(((X0 + .4, Y1 - .4), (X1 - .4, Y1 - .4), (2.6, -2.0))): plant(f'plant{k}', rt, (x, y, 0))
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(cdr, 'cooler', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.3, (0, 0, -1.6)), (2.8, (0, 0, -1.6)), (D_, (0, 0, 0))])
    clip(dr, 'door', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.2, (0, 0, -1.4)), (2.6, (0, 0, -1.4)), (D_, (0, 0, 0))])
    return rt

for f in (bakery_cafe, flower_shop): f.keep_origin = True
ASSETS = {'ka_set_bakery_cafe': bakery_cafe, 'ka_set_flower_shop': flower_shop}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
