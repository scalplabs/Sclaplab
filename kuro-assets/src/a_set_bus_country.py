"""Walk-in sets: city bus interior and a humble countryside house yard.
ka_set_bus_interior: KURO city bus, inside (about 11 x 2.5 m): driver's seat, wheel and dashboard, a fare card reader
  by the front door, blue fabric seats in rows with a raised rear section, yellow grab poles and hanging straps, stop
  buttons, an LED route sign and next-stop screen, wide windows with a city street outside, a rear door, floor treads
  and advertising frames.  Clips: 'illuminate', 'ride' (straps sway and the street scrolls past), 'stop' (stop-button
  lights and the next-stop screen changes), 'doors' (rear door folds open).
ka_set_country_house: countryside grandmother's house (about 16 x 12 m): a single-storey house with a corrugated roof, a
  wooden maru porch, sliding doors with frosted glass, a row of onggi crock jars on a stone platform (jangdokdae), a
  yard water tap with a red basin, a clothesline with laundry, a persimmon tree with fruit, dried red peppers on a mat,
  a low block wall with a blue iron gate, a wooden bench, a kettle, an old fridge on the porch, a dog house, a TV
  antenna and hills behind.  Clips: 'illuminate' (porch bulb), 'wind' (laundry and tree sway), 'gate' (gate opens).
All names fictional (KURO).  run: python3 a_set_bus_country.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow
from a_hero2 import sculpt, E, B, C

PI = math.pi
OFF = (.001, .001, .001)
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'

def street_tex(im, d):
    W, H_ = im.size; r = random.Random(31)
    d.rectangle([0, 0, W, H_], fill=(170, 196, 220))
    x = 0
    while x < W:
        w = r.randint(120, 300); h = r.randint(int(H_ * .3), int(H_ * .95)); c = r.choice([(200, 190, 176), (150, 160, 170), (220, 214, 200), (120, 130, 150)])
        d.rectangle([x, H_ - h, x + w, H_], fill=c)
        for yy in range(H_ - h + 20, H_ - 60, 36):
            for xx in range(x + 12, x + w - 20, 34): d.rectangle([xx, yy, xx + 20, yy + 20], fill=(90, 110, 130))
        if r.random() < .5:
            d.rectangle([x + 10, H_ - 90, x + w - 10, H_ - 60], fill=r.choice([(200, 40, 40), (40, 90, 200), (240, 180, 30)]))
        x += w + r.randint(0, 40)
    for q in range(12): xx = r.randint(0, W); d.rectangle([xx, H_ * .55, xx + 8, H_], fill=(90, 80, 70)); d.ellipse([xx - 50, H_ * .4, xx + 58, H_ * .62], fill=(70, 120, 60))

def bus_seat(name, parent, loc, rz=0):
    g = node(name, parent, loc, (0, 0, rz))
    fab = mat('BU_SeatFab', 0x2a4a9a, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=1.0)
    shell = mat('BU_SeatShell', 0x3a3e44, 0, .4)
    rbox(f'{name}_cush', (.44, .44, .1), (0, 0, .45), fab, g, .03)
    rbox(f'{name}_back', (.44, .08, .6), (0, .22, .78), fab, g, .03, rot=(-.12, 0, 0))
    rbox(f'{name}_shell', (.46, .04, .65), (0, .27, .76), shell, g, .015, rot=(-.12, 0, 0))
    stick(f'{name}_grab', (-.2, .3, 1.1), (.2, .3, 1.1), .012, mat('BU_Yellow', 0xf0c020, 0, .35), g, 8)
    return g

def bus_interior(rt):
    L, W_, H = 11.0, 2.5, 2.4
    fl = mat('BU_Floor', 0x5a5e62, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=1.5)
    box('floor', (L, W_, .05), (0, 0, -.025), fl, rt)
    box('floor_rear', (3.2, W_, .25), (L / 2 - 1.6, 0, .1), fl, rt)
    box('ceiling', (L, W_, .05), (0, 0, H + .025), mat('BU_Ceil', 0xe8eaec, 0, .6), rt)
    yel = mat('BU_Yellow', 0xf0c020, 0, .35)
    body = mat('BU_Body', 0xeceeee, 0, .5)
    glass = mat('BU_Glass', 0xd8e4ea, 0, .02, transm=.95, alpha=.12)
    for s in (-1, 1):
        y = s * W_ / 2
        box(f'side_lo{s}', (L, .06, .85), (0, y, .425), body, rt)
        box(f'side_hi{s}', (L, .06, .35), (0, y, H - .175), body, rt)
        box(f'win{s}', (L, .02, 1.2), (0, y, 1.45), glass, rt)
        for k in range(8): box(f'pillar{s}{k}', (.08, .07, 1.2), (-L / 2 + .3 + k * 1.45, y, 1.45), body, rt)
    box('front_wall', (.06, W_, H), (-L / 2, 0, H / 2), body, rt)
    box('rear_wall', (.06, W_, H), (L / 2, 0, H / 2), body, rt)
    # outside streets (scroll)
    street = node('street', rt)
    tx = _tex('bu_street.jpg', (3000, 600), street_tex)
    for s in (-1, 1):
        for k in range(2):
            plane_uv(f'street{s}{k}', 30, 6, (-15 + k * 30, s * 6, 2.2), mat('BU_Street', 0xffffff, 0, 1, tex=tx, emit_tex=True, emit=0xffffff, emit_s=1.2), street, rot=(0, 0, 0 if s > 0 else PI))
    box('road', (90, 14, .02), (0, 0, -.5), mat('BU_Road', 0x3a3a3c, 0, .6), rt)
    # driver area
    dv = node('driver', rt, (-L / 2 + .9, -.6, 0))
    rbox('dv_seat', (.5, .5, .12), (0, 0, .5), mat('BU_DriverSeat', 0x1a1a1e, 0, .5), dv, .04)
    rbox('dv_back', (.5, .1, .7), (.25, 0, .9), mat('BU_DriverSeat', 0x1a1a1e, 0, .5), dv, .04, rot=(0, -.15, 0))
    rbox('dash', (.6, 1.2, .5), (-.65, .3, .9), M_blackmatte(), dv, .03)
    torus('wheel', .22, .02, (-.4, 0, 1.05), M_blackmatte(), dv, 32, 8, rot=(0, -1.1, 0))
    box('partition', (.04, .6, 1.2), (.4, .4, .9), mat('BU_Partition', 0xe8f0f2, 0, .05, transm=.8, alpha=.3), dv)
    cr = node('card_reader', rt, (-L / 2 + 1.5, .1, 0))
    stick('cr_post', (0, 0, 0), (0, 0, 1.1), .03, M_satin(), cr, 10)
    rbox('cr_body', (.14, .2, .25), (0, 0, 1.2), mat('BU_Reader', 0x2a5ab0, 0, .4), cr, .02)
    box('cr_screen', (.01, .12, .06), (-.075, 0, 1.25), glow('BU_ReaderScr', 0x6aff8a, 3), cr)
    # seats: left row singles, right row doubles, rear bench raised
    for k in range(5):
        bus_seat(f'seatR{k}a', rt, (-3.4 + k * .85 + (2.2 if k > 2 else 0), W_ / 2 - .3, 0 if k < 3 else .25), -PI / 2)
        bus_seat(f'seatR{k}b', rt, (-3.4 + k * .85 + (2.2 if k > 2 else 0), W_ / 2 - .76, 0 if k < 3 else .25), -PI / 2)
    for k in range(4): bus_seat(f'seatL{k}', rt, (-.2 + k * .85, -W_ / 2 + .3, 0), -PI / 2)
    for k in range(5): bus_seat(f'rear{k}', rt, (L / 2 - .4, -.95 + k * .47, .25), -PI / 2)
    # poles + straps
    straps = node('straps', rt)
    for s in (-1, 1): stick(f'ceil_rail{s}', (-L / 2 + 1.2, s * .5, H - .15), (L / 2 - 1.5, s * .5, H - .15), .016, yel, rt, 10)
    for k in range(5):
        x = -3.2 + k * 1.6
        stick(f'pole{k}', (x, .55 if k % 2 else -.5, 0), (x, .55 if k % 2 else -.5, H - .15), .018, yel, rt, 10)
    sw = []
    for s in (-1, 1):
        for k in range(14):
            st = node(f'strap{s}{k}', straps, (-L / 2 + 1.5 + k * .55, s * .5, H - .15))
            stick(f'strap_band{s}{k}', (0, 0, 0), (0, 0, -.3), .012, mat('BU_Strap', 0x2a2a2e, 0, .7), st, 6)
            torus(f'strap_ring{s}{k}', .055, .01, (0, 0, -.36), mat('BU_StrapRing', 0xf0f0f0, 0, .4), st, 20, 6, rot=(PI / 2, 0, 0))
            sw.append(st)
    btns = []
    for k in range(6):
        b = node(f'stopbtn{k}', rt, (-3.0 + k * 1.4, (W_ / 2 - .08) * (1 if k % 2 else -1), 1.3))
        cyl(f'sb{k}_base', .035, .02, (0, 0, 0), mat('BU_BtnBase', 0xf0f0f0, 0, .4), b, 16, rot=(PI / 2, 0, 0))
        g = cyl(f'sb{k}_lit', .028, .021, (0, 0, 0), glow('BU_BtnLit', 0xff3a2a, 12), b, 16, rot=(PI / 2, 0, 0)); g.scale = OFF; btns.append(g)
    # route sign + next stop screen
    ns = []
    for v, txt in enumerate((['다음 정류장', 'KURO 시청앞'], ['이번 정류장', 'KURO 시청앞 · 하차문 열림'])):
        o = sign(f'next_stop{v}', txt, 1.1, .3, (-L / 2 + 1.2 + v * .001, 0, H - .25), (10, 14, 20), (255, 200, 40), rt, rot=(0, 0, -PI / 2), res=(900, 240), emit=2.0)
        if v: o.scale = OFF
        ns.append(o)
    sign('route', ['간선 KURO 472'], 1.6, .2, (-L / 2 + .04, 0, H - .15), (10, 14, 20), (255, 140, 40), rt, rot=(0, 0, -PI / 2), res=(900, 110), emit=2.0)
    for k in range(4): plane_uv(f'ad{k}', .7, .3, (-2.5 + k * 1.6, -W_ / 2 + .04, 2.1), mat(f'BU_Ad{k}', [0xd8342c, 0x2a7ad0, 0x2aa858, 0xf0a020][k], 0, .5), rt, rot=(0, 0, PI))
    # rear door (folding)
    rd = node('rear_door', rt, (1.5, -W_ / 2, 0))
    lv = [node(f'rd_leaf{s}', rd, (s * .45, 0, 0)) for s in (-1, 1)]
    for s, l in zip((-1, 1), lv): box(f'rd_glass{s}', (.45, .04, 1.9), (-s * .225, 0, 1.0), glass, l); box(f'rd_frame{s}', (.45, .05, .08), (-s * .225, 0, .1), M_satin(), l)
    lights = node('lights', rt)
    for s in (-1, 1): box(f'ceil_light{s}', (L - 1, .12, .03), (0, s * .75, H - .02), glow('BU_CeilLight', 0xf4f8ff, 5), lights)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(street, 'ride', 'location', [(0, (0, 0, 0)), (4.0, (24, 0, 0))])
    for k, st in enumerate(sw):
        clip(st, 'ride', 'rotation_euler', [(0, (0, 0, 0)), (1, (0, .18, 0)), (2, (0, -.06, 0)), (3, (0, .14, 0)), (4, (0, 0, 0))])
    for g in btns: clip(g, 'stop', 'scale', [(0, OFF), (.6, OFF), (.61, (1, 1, 1)), (4.0, (1, 1, 1))])
    clip(ns[0], 'stop', 'scale', [(0, (1, 1, 1)), (1.5, (1, 1, 1)), (1.51, OFF), (4, OFF)])
    clip(ns[1], 'stop', 'scale', [(0, OFF), (1.5, OFF), (1.51, (1, 1, 1)), (4, (1, 1, 1))])
    for s, l in zip((-1, 1), lv): clip(l, 'doors', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.4, (0, 0, s * 1.5)), (4.0, (0, 0, s * 1.5))])
    return rt

def onggi(name, parent, loc, s=1.0):
    m = mat('CH_Onggi', 0x5a3420, 0, .25, coat=.8)
    g = lathe(name, [(0, 0), (.14 * s, 0), (.24 * s, .25 * s), (.25 * s, .38 * s), (.2 * s, .52 * s), (.15 * s, .56 * s), (0, .56 * s)], loc, m, parent, 24)
    lathe(name + '_lid', [(0, 0), (.17 * s, 0), (.16 * s, .04 * s), (.04 * s, .07 * s), (0, .08 * s)], (loc[0], loc[1], loc[2] + .56 * s), m, parent, 24)
    return g

def country_house(rt):
    uv_box(box('yard', (16, 12, .06), (0, 0, -.03), mat('CH_Dirt', 0xb8a080, 0, .95, ntex='concrete_nrm.jpg' if os.path.exists(os.path.join(TEX, 'concrete_nrm.jpg')) else None, nstr=.8), rt), 3.0)
    # house at the back
    hs = node('house', rt, (0, 3.2, 0))
    wm = mat('CH_Wall', 0xe8e0d0, 0, .85)
    box('foundation', (9.0, 3.2, .45), (0, .4, .225), mat('CH_Stone', 0x8a867e, 0, .8), hs)
    box('wall_back', (9.0, .2, 2.4), (0, 1.9, 1.65), wm, hs)
    for s in (-1, 1): box(f'wall_side{s}', (.2, 3.0, 2.4), (s * 4.4, .4, 1.65), wm, hs)
    box('wall_front_hi', (9.0, .15, .55), (0, -.4, 2.6), wm, hs)
    # sliding doors
    for k in range(6):
        d = node(f'sdoor{k}', hs, (-3.75 + k * 1.5, -.4, .45))
        box(f'sdoor{k}_frame', (1.45, .06, 2.0), (0, 0, 1.0), mat('CH_DoorWood', 0x8a6a40, 0, .6), d)
        box(f'sdoor{k}_glass', (1.25, .065, 1.2), (0, 0, 1.15), mat('CH_Frosted', 0xe8ecec, 0, .3, transm=.5, alpha=.7), d)
    # maru porch
    maru = node('maru', rt, (0, 1.85, 0))
    box('maru_deck', (9.0, 1.3, .1), (0, 0, .5), mat('CH_Maru', 0xffffff, 0, .55, tex='wood_pine_col.jpg'), maru)
    for k in range(6): box(f'maru_post{k}', (.12, .12, .5), (-4.4 + k * 1.76, -.6, .25), mat('CH_DoorWood', 0x8a6a40, 0, .6), maru)
    box('step_stone', (1.0, .5, .25), (0, -.9, .125), mat('CH_Stone', 0x8a867e, 0, .8), maru)
    for k in range(3): rbox(f'slipper{k}', (.1, .25, .04), (-.25 + k * .22, -.9, .27), mat(f'CH_Slipper{k}', (0x2a5ab0, 0xd84a6a, 0x3a3a3a)[k], 0, .5), maru, .02)
    rbox('old_fridge', (.6, .6, 1.5), (3.6, .3, 1.3), mat('CH_Fridge', 0xd8dcc8, 0, .4), maru, .04)
    rbox('kettle', (.18, .18, .2), (-2.5, 0, .65), M_satin(), maru, .06)
    for k in range(4): lathe(f'cup{k}', [(0, 0), (.03, 0), (.035, .07), (0, .07)], (-2.2 + k * .1, .1, .55), mat('CH_Cup', 0xf4f2ea, 0, .3), maru, 12)
    # corrugated roof
    rf = node('roof', rt, (0, 3.4, 2.95), (.16, 0, 0))
    rm = mat('CH_Roof', 0x3a6a8a, .4, .45)
    box('roof_sheet', (9.8, 4.6, .02), (0, 0, 0), rm, rf)
    for k in range(49): cyl(f'roof_rib{k}', .035, 4.6, (-4.8 + k * .2, 2.3, .01), rm, rf, 8, rot=(PI / 2, 0, 0))
    box('roof_fascia', (9.8, .04, .15), (0, -2.3, -.05), mat('CH_Fascia', 0x2a4a6a, .3, .5), rf)
    stick('antenna_pole', (3.5, 4.4, 3.0), (3.5, 4.4, 5.0), .02, M_satin(), rt, 8)
    for k in range(5): stick(f'antenna_bar{k}', (3.5 - .4 + k * .05, 4.4, 4.6 + k * .08), (3.5 + .4 - k * .05, 4.4, 4.6 + k * .08), .008, M_satin(), rt, 6)
    # jangdokdae
    jd = node('jangdokdae', rt, (-5.6, 1.0, 0))
    box('jd_platform', (2.6, 1.8, .35), (0, 0, .175), mat('CH_Stone', 0x8a867e, 0, .8), jd)
    for k in range(9):
        s = (1.0, .8, .6)[k % 3]
        onggi(f'onggi{k}', jd, (-.9 + (k % 3) * .9, -.55 + (k // 3) * .55, .35), s)
    # water tap + basin
    wt = node('water_tap', rt, (4.6, -1.2, 0))
    box('wt_slab', (1.2, 1.0, .12), (0, 0, .06), mat('CH_Cement', 0xa8a49c, 0, .8), wt)
    stick('wt_pipe', (0, .4, 0), (0, .4, .8), .02, M_satin(), wt, 8); stick('wt_spout', (0, .4, .8), (0, .2, .75), .015, M_satin(), wt, 8)
    lathe('red_basin', [(0, .12), (.25, .12), (.35, .3), (.33, .3), (.24, .14), (0, .14)], (0, -.05, 0), mat('CH_RedBasin', 0xd8342c, 0, .3, coat=.4), wt, 28)
    cyl('basin_water', .3, .005, (0, -.05, .27), mat('CH_Water', 0xb8dce8, 0, .02, transm=.9, alpha=.4), wt, 24)
    # clothesline
    cl = node('clothesline', rt, (-1.0, -2.5, 0))
    for s in (-1, 1): stick(f'cl_post{s}', (s * 2.5, 0, 0), (s * 2.5, 0, 1.9), .03, mat('CH_Pole', 0x6a5a4a, 0, .7), cl, 8)
    stick('cl_line', (-2.5, 0, 1.85), (2.5, 0, 1.85), .004, mat('CH_Line', 0xe8e8e8, 0, .5), cl, 4)
    laundry = []
    for k, (c, w, h) in enumerate(((0xf4f4f0, .5, .7), (0x3a5a9a, .4, .6), (0xd8a8b0, .8, .5), (0xf0d040, .35, .55), (0x6a8a6a, .9, .4))):
        lg = node(f'laundry{k}', cl, (-2.0 + k * 1.0, 0, 1.85))
        plane_uv(f'laundry{k}_cloth', w, h, (0, 0, -h / 2), mat(f'CH_Laundry{k}', c, 0, .9, double=True), lg)
        laundry.append(lg)
    # persimmon tree
    tr = node('persimmon', rt, (5.8, 2.6, 0))
    sculpt('trunk', [C((0, 0, .9), .12, 1.8), C((.3, 0, 2.0), .07, 1.0, (0, .6, 0)), C((-.3, .1, 2.1), .07, 1.0, (0, -.7, .3))], tr, mat('CH_Bark', 0x5a4030, 0, .9), res=.012)
    can = node('canopy', tr, (0, 0, 2.6))
    for q in range(10): sphere(f'leaves{q}', .55, (math.cos(q) * .6, math.sin(q * 1.3) * .5, (q % 3) * .3), mat('CH_Leaves', 0x6a8a3a, 0, .8), can, 12, 8)
    for q in range(24): sphere(f'gam{q}', .06, (math.cos(q * .7) * .95, math.sin(q * 1.1) * .85, -.2 + (q % 4) * .25), mat('CH_Persimmon', 0xf07a1a, 0, .3, coat=.5), can, 10, 8)
    # peppers on a mat
    pm = node('pepper_mat', rt, (-2.2, -.2, 0))
    box('mat', (2.0, 1.2, .01), (0, 0, .005), mat('CH_Mat', 0xc8b088, 0, .9), pm)
    mb = MB(); r_ = random.Random(9)
    for q in range(160): mb.box((.1, .025, .025), (r_.uniform(-.9, .9), r_.uniform(-.55, .55), .025), 0, rz=r_.uniform(0, PI))
    mb.done('peppers', [mat('CH_Pepper', 0xb81a10, 0, .3, coat=.5)], pm)
    # wall + gate at the front
    bw = mat('CH_Block', 0xb8b4aa, 0, .8)
    for s in (-1, 1): box(f'front_wall{s}', (6.5, .2, 1.4), (s * 4.75, -5.8, .7), bw, rt)
    for s in (-1, 1): box(f'side_wall{s}', (.2, 11.6, 1.4), (s * 7.95, 0, .7), bw, rt)
    gate = node('gate', rt, (-1.5, -5.8, 0))
    gm = mat('CH_Gate', 0x2a5ab0, .6, .4)
    box('gate_leaf', (3.0, .06, 1.6), (1.5, 0, .85), gm, gate)
    for k in range(10): stick(f'gate_bar{k}', (.15 + k * .3, -.04, .1), (.15 + k * .3, -.04, 1.6), .012, gm, gate, 6)
    sign('house_plate', ['KURO리 23'], .4, .14, (-2.0, -5.92, 1.15), (40, 60, 120), (255, 255, 255), rt, res=(400, 140), emit=0)
    bench = node('bench', rt, (1.8, -.5, 0))
    box('bench_top', (1.6, .4, .05), (0, 0, .45), mat('CH_BenchWood', 0xffffff, 0, .6, tex='wood_pine_col.jpg'), bench)
    for s in (-1, 1): box(f'bench_leg{s}', (.06, .36, .43), (s * .7, 0, .215), mat('CH_BenchWood', 0xffffff, 0, .6, tex='wood_pine_col.jpg'), bench)
    dh = node('dog_house', rt, (-5.6, -3.6, 0), (0, 0, .4))
    box('dh_body', (.9, .8, .7), (0, 0, .35), mat('CH_DogHouse', 0x8a5a3a, 0, .7), dh)
    for s in (-1, 1): box(f'dh_roof{s}', (1.0, .5, .04), (0, s * .2, .82), mat('CH_DogRoof', 0x2a3a5a, 0, .5), dh, rot=(s * .6, 0, 0))
    box('dh_hole', (.35, .02, .4), (0, -.41, .25), mat('CH_Hole', 0x1a1410, 0, .9), dh)
    # hills behind
    for k in range(4): sphere(f'hill{k}', 14 + k * 3, (-24 + k * 16, 40 + k * 4, -8), mat('CH_Hill', 0x4a6a3a, 0, .9), rt, 20, 12, scale=(1.5, 1, .6))
    bulb = sphere('porch_bulb', .05, (0, 2.1, 2.7), glow('CH_Bulb', 0xffc070, 30), rt, 12, 8); bulb.scale = OFF
    D_ = 4.0
    clip(bulb, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, lg in enumerate(laundry):
        clip(lg, 'wind', 'rotation_euler', [(0, (0, 0, 0)), (1, (.25 + k * .03, 0, 0)), (2, (.05, 0, 0)), (3, (.3, 0, 0)), (4, (0, 0, 0))])
    clip(can, 'wind', 'rotation_euler', [(0, (0, 0, 0)), (1, (.03, .02, 0)), (2, (0, 0, 0)), (3, (-.03, -.02, 0)), (4, (0, 0, 0))])
    clip(gate, 'gate', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.8, (0, 0, 1.5)), (4.0, (0, 0, 1.5))])
    return rt

for f in (bus_interior, country_house): f.keep_origin = True
ASSETS = {'ka_set_bus_interior': bus_interior, 'ka_set_country_house': country_house}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
