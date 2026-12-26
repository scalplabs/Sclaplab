"""Sets: a restaurant's commercial kitchen and a hanbok rental shop.
ka_set_pro_kitchen: KURO 비스트로 주방 (10 x 7 m): stainless counters with under-shelves, a six-burner wok range with
  flames and a big extraction hood, a flat-top grill, a pass with heat lamps and a ticket rail, a walk-in cooler door,
  a dish pit with a spray tap and racks, hanging pans and ladles, a knife strip, gastro pans of mise en place, tiled
  walls and a non-slip floor.  Clips: 'illuminate', 'flame' (a wok flares up), 'tickets' (an order ticket slides in),
  'steam' (steam rises from a stockpot).
ka_set_hanbok_rental: KURO 한복 대여점 (8 x 6 m): racks of colourful chima-jeogori and men's hanbok, an accessory wall
  with norigae, hairpins and hats, two dressed display forms on a round stage, a full-length mirror, a fitting room
  with a curtain, a counter with a price board and photo samples, and a shoe shelf.  Clips: 'illuminate', 'curtain'
  (the fitting curtain slides open), 'sway' (the skirts on the rack sway), 'spin' (the display stage turns).
All names fictional.  run: python3 a_set_prokitchen_hanbok.py [name ...]"""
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

def steel():
    return mat('PK_Steel', 0xc8ccd0, .9, .28)

def counter(name, parent, loc, size, rz=0):
    g = node(name, parent, loc, (0, 0, rz)); w, d, h = size
    box(f'{name}_top', (w, d, .04), (0, 0, h - .02), steel(), g)
    box(f'{name}_shelf', (w - .05, d - .05, .02), (0, 0, .2), steel(), g)
    box(f'{name}_splash', (w, .02, .12), (0, d / 2 - .01, h + .06), steel(), g)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'{name}_l{sx}{sy}', (sx * (w / 2 - .04), sy * (d / 2 - .04), 0), (sx * (w / 2 - .04), sy * (d / 2 - .04), h - .04), .02, steel(), g, 8)
    return g

def pro_kitchen(rt):
    X0, X1, Y0, Y1, H = -5, 5, -3.5, 3.5, 3.0
    rr = random.Random(195)
    uv_box(box('floor', (10, 7, .04), (0, 0, -.02), mat('PK_Floor', 0xffffff, 0, .6, tex=_tex('pk_floor.jpg', (512, 512), tile_tex((150, 56, 44), (110, 40, 30), 8))), rt), 1.2)
    box('ceiling', (10, 7, .04), (0, 0, H + .02), mat('PK_Ceil', 0xe8eaec, 0, .7), rt)
    wm = mat('PK_Wall', 0xffffff, 0, .2, tex=_tex('pk_wall.jpg', (512, 512), tile_tex((242, 244, 244), (200, 204, 206), 6)), coat=.6)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), [(1.0, 2.2, 0, 2.2)]), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(3.5, 6.5, 1.0, 2.2)])):
        ob = wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    # range line along back wall
    rg = node('range', rt, (-1.5, Y1 - .55, 0))
    box('rg_body', (3.2, .9, .85), (0, 0, .425), steel(), rg)
    box('rg_front', (3.2, .02, .5), (0, -.46, .5), mat('PK_Dark', 0x2a2c2e, .6, .4), rg)
    for q in range(6): cyl(f'rg_knob{q}', .03, .04, (-1.3 + q * .52, -.48, .65), M_blackmatte(), rg, 12, rot=(PI / 2, 0, 0))
    woks = []
    for q in range(3):
        x = -1.05 + q * 1.05
        torus(f'rg_ring{q}', .2, .03, (x, 0, .87), mat('PK_Iron', 0x2a2a2a, .6, .5), rg, 24, 6)
        wg = node(f'wok{q}', rg, (x, -.05, .95), (.15 if q == 1 else 0, 0, 0))
        lathe(f'wok{q}_b', [(.0, 0), (.15, .02), (.26, .1), (.3, .15)], (0, 0, 0), mat('PK_Wok', 0x1a1a1a, .7, .35), wg, 24, close_top=False)
        stick(f'wok{q}_h', (.0, -.3, .14), (.0, -.6, .2), .02, M_walnut(), wg, 6)
        fl = node(f'flame{q}', rg, (x, 0, .9))
        for k in range(8):
            a = k * PI / 4; sphere(f'fl{q}_{k}', .04, (.12 * math.cos(a), .12 * math.sin(a), 0), glow('PK_Flame', 0x4a8aff, 12), fl, 6, 4, scale=(1, 1, 1.8))
        woks.append((wg, fl))
    flare = node('flare', rg, (0, -.05, 1.05))
    for k in range(26):
        zz = rr.uniform(0, .32); sphere(f'flare{k}', rr.uniform(.02, .045) * (1 - zz), (rr.uniform(-.16, .16) * (1 - zz * 2), rr.uniform(-.1, .1), zz), glow('PK_Flare3', (0xff3a00, 0xff7a10, 0xffb030)[k % 3], 3), flare, 8, 6, scale=(1, 1, 2.2))
    flare.scale = OFF
    # stockpot
    cyl('stock_ring', .2, .85, (1.6, Y1 - .55, 0), steel(), rt, 24)
    lathe('stockpot', [(.0, 0), (.3, 0), (.3, .45), (.32, .46)], (1.6, Y1 - .55, .85), steel(), rt, 32, close_top=False)
    cyl('stock_liquid', .29, .02, (1.6, Y1 - .55, 1.22), mat('PK_Stock', 0x8a5a2a, 0, .1, coat=1), rt, 32)
    steam = node('steam', rt, (1.6, Y1 - .55, 1.3))
    for k in range(6): sphere(f'steam{k}', .12 + k * .03, (rr.uniform(-.1, .1), rr.uniform(-.1, .1), k * .18), mat('PK_Steam', 0xffffff, 0, .9, alpha=.05), steam, 10, 8)
    # hood
    box('hood', (5.2, 1.3, .6), (0, Y1 - .7, 2.45), steel(), rt)
    box('hood_filter', (5.0, 1.1, .02), (0, Y1 - .7, 2.14), mat('PK_Filter', 0x8a8e92, .8, .5), rt)
    for q in range(4): box(f'hood_lamp{q}', (.4, .15, .02), (-1.8 + q * 1.2, Y1 - .7, 2.13), glow('PK_HoodLamp', 0xfff4e0, 10), rt)
    # flat top
    box('flattop', (1.1, .9, .85), (3.4, Y1 - .55, .425), steel(), rt)
    box('flattop_plate', (1.0, .7, .03), (3.4, Y1 - .55, .87), mat('PK_Plate', 0x3a3a3a, .7, .4), rt)
    for k in range(4): rbox(f'patty{k}', (.12, .12, .02), (3.1 + k * .2, Y1 - .55, .9), mat('PK_Meat', 0x6a3a22, 0, .5), rt, .02)
    # hanging rail
    stick('hang_rail', (-3, Y1 - .25, 2.0), (3, Y1 - .25, 2.0), .015, steel(), rt, 6)
    for q in range(9):
        x = -2.8 + q * .7
        if q % 2 == 0:
            stick(f'hang{q}_h', (x, Y1 - .25, 2.0), (x, Y1 - .28, 1.55), .008, steel(), rt, 4)
            lathe(f'hang{q}_ladle', [(.0, 0), (.06, .02), (.07, .06)], (x, Y1 - .28, 1.48), steel(), rt, 12, close_top=False)
        else:
            cyl(f'hang{q}_pan', .14, .04, (x, Y1 - .2, 1.6), mat('PK_Pan', 0x3a3a3a, .6, .4), rt, 20, rot=(PI / 2, 0, 0))
    box('knife_strip', (.6, .02, .05), (-4.0, Y1 - .09, 1.5), M_blackmatte(), rt)
    for k in range(5): box(f'knife{k}', (.03, .01, .28), (-4.22 + k * .11, Y1 - .1, 1.4), M_chrome(), rt)
    # prep island + pass
    counter('island', rt, (0, -.2, 0), (4.0, .9, .9))
    for q in range(6):
        x = -1.5 + q * .6
        box(f'gn{q}', (.5, .32, .1), (x, -.2, .93), steel(), rt)
        box(f'gn{q}_food', (.46, .28, .01), (x, -.2, .97), mat(f'PK_Food{q % 5}', (0xd84a2a, 0x4a8a3a, 0xf0d040, 0xf4f0e8, 0x8a5a3a)[q % 5], 0, .6), rt)
    rbox('board', (.6, .4, .03), (1.6, -.4, .92), mat('PK_Board', 0xf0f0ec, 0, .5), rt, .01)
    counter('pass', rt, (0, Y0 + .6, 0), (4.0, .6, 1.0))
    box('pass_shelf', (4.0, .5, .04), (0, Y0 + .6, 1.55), steel(), rt)
    for q in range(4): box(f'heatlamp{q}', (.5, .1, .03), (-1.5 + q * 1.0, Y0 + .6, 1.52), glow('PK_Heat', 0xff7a3a, 14), rt)
    stick('ticket_rail', (-2, Y0 + .4, 1.7), (2, Y0 + .4, 1.7), .015, steel(), rt, 6)
    for q in range(5): plane_uv(f'ticket{q}', .1, .18, (-1.6 + q * .45, Y0 + .38, 1.6), mat('PK_Ticket', 0xf8f8f4, 0, .7), rt, top=True)
    tick = node('new_ticket', rt, (2.4, Y0 + .38, 1.7)); plane_uv('new_ticket_p', .1, .18, (0, 0, 0), mat('PK_Ticket', 0xf8f8f4, 0, .7), tick, top=True)
    for q in range(3):
        cyl(f'plate{q}', .14, .02, (-1 + q * .9, Y0 + .6, 1.02), mat('PK_PlateW', 0xf8f8f4, 0, .2), rt, 24)
        sphere(f'dish{q}', .07, (-1 + q * .9, Y0 + .6, 1.07), mat(f'PK_Dish{q}', (0xd8803a, 0x6a3a22, 0x4a8a3a)[q], 0, .5), rt, 10, 6, scale=(1.3, 1.3, .5))
    # walk-in + dish pit
    box('walkin_door', (.1, 1.2, 2.2), (X0 + .1, 1.6, 1.1), steel(), rt)
    stick('walkin_handle', (X0 + .18, 1.2, 1.0), (X0 + .18, 1.2, 1.4), .02, M_chrome(), rt, 8)
    sign('walkin_sign', ['WALK-IN 냉장'], .7, .18, (X0 + .16, 1.6, 2.0), (30, 60, 110), (255, 255, 255), rt, res=(350, 90), emit=0, rot=(0, 0, -PI / 2))
    counter('dish', rt, (X1 - .5, -.8, 0), (.9, 2.0, .9), PI / 2)
    box('sink', (.7, .8, .3), (X1 - .5, -.4, .75), mat('PK_SinkIn', 0x9aa0a4, .9, .3), rt)
    stick('spray_p', (X1 - .3, -.4, .9), (X1 - .3, -.4, 1.9), .02, M_chrome(), rt, 8)
    stick('spray_arm', (X1 - .3, -.4, 1.9), (X1 - .6, -.4, 1.6), .012, M_chrome(), rt, 6)
    for k in range(3):
        box(f'rack{k}', (.5, .5, .1), (X1 - .5, -1.4, .95 + k * .12), mat('PK_Rack', 0x2a4a8a, 0, .5), rt)
        for p in range(5): cyl(f'rack{k}_pl{p}', .1, .005, (X1 - .5, -1.6 + p * .1, 1.0 + k * .12), mat('PK_PlateW', 0xf8f8f4, 0, .2), rt, 16, rot=(PI / 2, 0, 0))
    lights = node('lights', rt)
    for x in (-3, 0, 3):
        for y in (-2, .5): box(f'cl{x}{y}', (1.3, .25, .03), (x, y, H - .03), glow('PK_Panel', 0xf6faff, 13), lights)
    lights.scale = OFF
    D_ = 5.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(flare, 'flame', 'scale', [(0, OFF), (1.0, OFF), (1.15, (1.2, 1.2, 1.4)), (1.6, (1, 1, 1)), (2.2, (1.1, 1.1, 1.2)), (2.8, OFF), (D_, OFF2)])
    wg1 = woks[1][0]
    clip(wg1, 'flame', 'rotation_euler', [(0, (.15, 0, 0)), (1.0, (.15, 0, 0)), (1.2, (.45, 0, 0)), (1.5, (.05, 0, 0)), (1.9, (.4, 0, 0)), (2.3, (.1, 0, 0)), (D_, (.15, 0, 0))])
    tick.scale = OFF
    clip(tick, 'tickets', 'scale', [(0, OFF), (.8, OFF), (.82, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(tick, 'tickets', 'location', [(0, (2.4, Y0 + .38, 1.7)), (.8, (2.4, Y0 + .38, 1.7)), (1.6, (.65, Y0 + .38, 1.7)), (D_, (.65, Y0 + .38, 1.7))])
    clip(steam, 'steam', 'location', [(0, (1.6, Y1 - .55, 1.3)), (D_, (1.6, Y1 - .55, 1.6))], linear=True)
    clip(steam, 'steam', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 2.0))], linear=True)
    return rt

def hanbok_form(name, parent, loc, rz, top, skirt, band):
    g = node(name, parent, loc, (0, 0, rz))
    lathe(f'{name}_skirt', [(.08, 1.25), (.2, 1.15), (.34, .7), (.42, .05)], (0, 0, 0), mat(f'HB_Sk_{name}', skirt, 0, .55, coat=.3), g, 28, close_bot=True)
    lathe(f'{name}_jeogori', [(.0, 1.52), (.12, 1.5), (.17, 1.42), (.2, 1.22)], (0, 0, 0), mat(f'HB_Top_{name}', top, 0, .5, coat=.3), g, 24)
    for sx in (-1, 1): stick(f'{name}_sleeve{sx}', (sx * .17, 0, 1.45), (sx * .3, 0, 1.12), .07, mat(f'HB_Top_{name}', top, 0, .5), g, 10)
    box(f'{name}_gorum', (.04, .02, .32), (.03, -.16, 1.3), mat(f'HB_Band_{name}', band, 0, .5), g, rot=(0, .15, 0))
    box(f'{name}_collar', (.08, .02, .14), (-.05, -.16, 1.45), mat('HB_Collar', 0xf8f8f4, 0, .5), g, rot=(0, -.6, 0))
    sphere(f'{name}_neck', .05, (0, 0, 1.56), mat('HB_Form', 0xe8dcc8, 0, .6), g, 10, 8)
    stick(f'{name}_pole', (0, 0, 0), (0, 0, .1), .03, M_satin(), g, 8)
    return g

def hanbok_rental(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 2.9
    rr = random.Random(1952)
    uv_box(box('floor', (8, 6, .04), (0, 0, -.02), mat('HB_Floor', 0xffffff, 0, .4, tex='wood_pine_col.jpg', coat=.5), rt), 1.2)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), mat('HB_Ceil', 0xf4ecdc, 0, .9), rt)
    wm = mat('HB_Wall', 0xf0e4cc, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.6, 3.0, .6, 2.4), (5.5, 7.0, 0, 2.3)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    box('front_glass', (2.4, .03, 1.8), (-2.2, Y0, 1.5), mat('HB_Glass', 0xd8eef8, 0, .02, alpha=.12, transm=.6), rt)
    box('beam', (8, .2, .2), (0, Y1 - .3, H - .1), mat('HB_Beam', 0x6a3a22, 0, .5), rt)
    sign('shop_sign', ['KURO 한복 대여'], 3.0, .5, (0, Y1 - .085, 2.35), (106, 58, 34), (250, 230, 190), rt, res=(1200, 200), emit=.6)
    # racks
    pal = [0xe85a7a, 0xf0a0b8, 0x5a8ad8, 0x8ad0c0, 0xf0d060, 0xc85ac0, 0x3a6a5a, 0xf4f0e8, 0xd8403a, 0x6a5ac8, 0xa8e0a0, 0xf8c8a0]
    sway = node('rack_sway', rt)
    for r_, (x0_, y_, rz_) in enumerate(((-3.6, -.2, PI / 2), (-1.2, Y1 - .6, 0))):
        rk = node(f'rack{r_}', rt, (x0_ if r_ == 0 else x0_, y_, 0), (0, 0, rz_))
        for sx in (-1, 1): stick(f'rk{r_}_p{sx}', (sx * 1.3, 0, 0), (sx * 1.3, 0, 1.7), .02, mat('HB_Rack', 0x8a6a3a, .3, .5), rk, 8)
        stick(f'rk{r_}_bar', (-1.3, 0, 1.7), (1.3, 0, 1.7), .015, mat('HB_Rack', 0x8a6a3a, .3, .5), rk, 6)
        sg = node(f'rk{r_}_sw', rk)
        for k in range(16):
            x = -1.15 + k * .155; c = pal[(k + r_ * 5) % len(pal)]
            stick(f'rk{r_}_hg{k}', (x, 0, 1.7), (x, 0, 1.62), .005, M_satin(), sg, 4)
            box(f'rk{r_}_hgb{k}', (.02, .36, .02), (x, 0, 1.6), M_walnut(), sg)
            lathe(f'rk{r_}_sk{k}', [(.03, 1.58), (.1, 1.5), (.18, .4)], (x, 0, 0), mat(f'HB_Rk{(k + r_ * 5) % len(pal)}', c, 0, .55, coat=.2), sg, 12, close_bot=True)
        sg.parent = rk
        clip(sg, 'sway', 'rotation_euler', [(i / 10, (.03 * math.sin(i / 10 * 2.2 + r_), 0, 0)) for i in range(51)])
    # accessory wall
    box('acc_board', (.04, 2.0, 1.2), (X1 - .1, -1.4, 1.5), mat('HB_AccBoard', 0x6a3a22, 0, .6), rt)
    for k in range(18):
        y = -2.2 + (k % 6) * .32; z = 1.1 + (k // 6) * .38
        if k < 6:
            stick(f'nor{k}_c', (X1 - .13, y, z + .15), (X1 - .13, y, z - .05), .004, mat(f'HB_Cord{k % 3}', (0xd8403a, 0x5a8ad8, 0xf0d060)[k % 3], 0, .6), rt, 4)
            sphere(f'nor{k}_j', .03, (X1 - .13, y, z - .06), mat('HB_Jade', 0x6ac0a0, 0, .2, coat=1), rt, 8, 6)
            for t in range(5): stick(f'nor{k}_t{t}', (X1 - .13, y + (t - 2) * .006, z - .09), (X1 - .13, y + (t - 2) * .012, z - .25), .002, mat(f'HB_Cord{k % 3}', (0xd8403a, 0x5a8ad8, 0xf0d060)[k % 3], 0, .6), rt, 3)
        elif k < 12:
            stick(f'pin{k}', (X1 - .13, y - .08, z), (X1 - .13, y + .08, z), .006, mat('HB_Gold', 0xd8b060, 1, .25), rt, 6)
            sphere(f'pin{k}_h', .025, (X1 - .13, y + .09, z), mat('HB_Pearl', 0xf8f4ec, 0, .2, coat=1), rt, 8, 6)
        else:
            cyl(f'gat{k}', .15, .015, (X1 - .2, y, z - .1), M_blackmatte(), rt, 20, rot=(0, PI / 2, 0))
            cyl(f'gat{k}_c', .06, .1, (X1 - .2, y, z - .1), M_blackmatte(), rt, 16, rot=(0, PI / 2, 0))
    # display stage
    stage = node('stage', rt, (.8, .2, 0))
    cyl('stage_disc', .9, .15, (0, 0, 0), mat('HB_Stage', 0xf4ecd8, 0, .4, coat=.6), stage, 40)
    hanbok_form('form_w', stage, (-.35, 0, .15), 0, 0xf8d8e0, 0xd83a5a, 0xc82a3a)
    g = hanbok_form('form_m', stage, (.35, 0, .15), 0, 0xa8c8e8, 0x2a4a7a, 0x2a3a6a)
    # mirror + fitting room
    box('mirror_f', (.08, .9, 1.9), (X0 + .08, 2.0, 1.05), mat('HB_Frame', 0x8a6a3a, .4, .4), rt)
    box('mirror', (.02, .8, 1.8), (X0 + .13, 2.0, 1.05), mat('HB_Mirror', 0xffffff, 1, .02), rt)
    box('fit_wall', (1.4, .08, 2.4), (2.9, 1.3, 1.2), wm, rt)
    stick('fit_rod', (2.2, .1, 2.3), (3.9, .1, 2.3), .015, M_satin(), rt, 6)
    cur = node('curtain', rt, (2.2, .1, 2.28))
    for k in range(8): box(f'cur{k}', (.22, .03, 2.15), (.11 + k * .2, (k % 2) * .03, -1.07), mat('HB_Curtain', 0x8a2a3a, 0, .8), cur)
    sign('fit_sign', ['피팅룸'], .5, .15, (3.0, .05, 2.5), (138, 42, 58), (255, 255, 255), rt, res=(250, 75), emit=0)
    # counter
    cn = node('counter', rt, (1.6, -1.9, 0))
    rbox('cn_body', (1.8, .6, 1.0), (0, 0, .5), M_walnut(), cn, .03)
    sign('price', ['대여 요금', '기본 2시간', '프리미엄 4시간', '야간 대여'], .4, .32, (.6, -.1, 1.17), (250, 244, 230), (106, 58, 34), cn, res=(400, 320), emit=.3, rot=(-.25, 0, 0), fs=34)
    for k in range(3): box(f'cn_photo{k}', (.18, .24, .01), (-.6 + k * .25, 0, 1.01), mat(f'HB_Photo{k}', (0xe8a0b8, 0x8ad0c0, 0xf0d060)[k], 0, .4), cn, rot=(0, 0, .2 * (k - 1)))
    box('shoes_shelf', (1.4, .35, .9), (-3.2, -2.6, .45), M_walnut(), rt)
    for k in range(6): rbox(f'shoe{k}', (.22, .08, .06), (-3.7 + (k % 3) * .4, -2.55, .3 + (k // 3) * .4), mat(f'HB_Shoe{k % 3}', (0xe85a7a, 0xf4f0e8, 0x2a2a2a)[k % 3], 0, .5), rt, .03)
    lights = node('lights', rt)
    for x in (-2, 0, 2):
        for y in (-1.5, 1.2): cyl(f'dl{x}{y}', .1, .03, (x, y, H - .03), glow('HB_DL', 0xffe8c8, 22), lights, 16)
    lights.scale = OFF
    D_ = 5.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(cur, 'curtain', 'scale', [(0, (1, 1, 1)), (1.0, (1, 1, 1)), (2.0, (.25, 1, 1)), (D_, (.25, 1, 1))])
    clip(stage, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 2 * PI))], linear=True)
    return rt

for f in (pro_kitchen, hanbok_rental): f.keep_origin = True
ASSETS = {'ka_set_pro_kitchen': pro_kitchen, 'ka_set_hanbok_rental': hanbok_rental}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
