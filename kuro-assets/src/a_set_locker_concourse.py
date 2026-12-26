"""Sets: a team locker room and a metro concourse with fare gates.
ka_set_locker_room: KURO FC home locker room (9 x 6 m): open wooden cubbies with hanging numbered shirts, steel lockers,
  centre benches, a crest wall, a tactics whiteboard, towel bins, drink crates and a tiled shower bay behind an opening.
  Clips: 'illuminate', 'locker' (a locker door opens), 'shower' (water runs and steams), 'tactic' (magnets slide on
  the whiteboard).
ka_set_concourse: KURO역 metro concourse (20 x 12 m): a row of fare gates with flaps, ticket and top-up machines, a
  station map, exit signs, tiled columns, tactile paving, a kiosk, a down escalator and an arrivals screen.
  Clips: 'illuminate', 'gates' (flaps open and shut), 'escalator' (steps run), 'board' (arrival times change).
All names fictional (KURO).  run: python3 a_set_locker_concourse.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def crest_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(20, 30, 80))
    d.polygon([(W / 2, 60), (W / 2 + 170, 120), (W / 2 + 150, 330), (W / 2, 430), (W / 2 - 150, 330), (W / 2 - 170, 120)], fill=(240, 200, 60))
    d.polygon([(W / 2, 90), (W / 2 + 140, 140), (W / 2 + 122, 315), (W / 2, 400), (W / 2 - 122, 315), (W / 2 - 140, 140)], fill=(20, 30, 80))
    d.text((W / 2, 250), 'KURO', font=ImageFont.truetype(FK, 90), fill=(240, 200, 60), anchor='mm')
    d.text((W / 2, 480), 'KURO FC · 승리는 함께', font=ImageFont.truetype(FK, 44), fill=(255, 255, 255), anchor='mm')

def pitch_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 250, 248))
    d.rectangle([40, 40, W - 40, H_ - 40], outline=(40, 120, 60), width=5); d.line([(W / 2, 40), (W / 2, H_ - 40)], fill=(40, 120, 60), width=4)
    d.ellipse([W / 2 - 60, H_ / 2 - 60, W / 2 + 60, H_ / 2 + 60], outline=(40, 120, 60), width=4)
    for sx in (40, W - 40): d.rectangle([sx - (0 if sx == 40 else 120), H_ / 2 - 120, sx + (120 if sx == 40 else 0), H_ / 2 + 120], outline=(40, 120, 60), width=4)
    d.line([(W * .3, H_ * .3), (W * .55, H_ * .45)], fill=(220, 40, 40), width=5); d.line([(W * .55, H_ * .45), (W * .5, H_ * .4)], fill=(220, 40, 40), width=5)

def locker_room(rt):
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3, 3, 2.8
    rr = random.Random(101)
    uv_box(box('floor', (9, 6, .04), (0, 0, -.02), mat('LR_Floor', 0x2a3a6a, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=.5), rt), 1.0)
    box('ceiling', (9, 6, .04), (0, 0, H + .02), mat('LR_Ceil', 0xe8e8e4, 0, .9), rt)
    wm = mat('LR_Wall', 0xe4e6ea, 0, .6)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(2.8, 4.4, 0, 2.3)]), ('w_front', (X0, Y0), (X1, Y0), [(.6, 1.6, 0, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    # crest wall on the back
    plane_uv('crest', 2.4, 2.0, (0, Y1 - .065, 1.6), mat('LR_Crest', 0xffffff, 0, .4, tex=_tex('lr_crest.jpg', (600, 520), crest_fn), emit=0xffffff, emit_s=.25, emit_tex=True), rt)
    # cubbies with numbered shirts along the back and left walls
    wood = mat('LR_Wood', 0xffffff, 0, .5, tex='wood_oak_col.jpg', coat=.3)
    for side, (loc, rz, n) in enumerate((((-3.0, Y1 - .3, 0), 0, 3), ((2.9, Y1 - .3, 0), 0, 3), ((X0 + .3, -.4, 0), PI / 2, 6))):
        g = node(f'cubbies{side}', rt, loc, (0, 0, rz))
        w = n * .7
        box(f'cb{side}_back', (w, .04, 2.2), (0, .28, 1.1), wood, g)
        box(f'cb{side}_top', (w, .6, .04), (0, 0, 2.2), wood, g)
        box(f'cb{side}_seat', (w, .6, .06), (0, -.05, .45), wood, g)
        for q in range(n + 1): box(f'cb{side}_div{q}', (.04, .6, 1.75), (-w / 2 + q * .7, 0, 1.33), wood, g)
        for q in range(n):
            x = -w / 2 + .35 + q * .7; num = side * 10 + q + 7
            stick(f'cb{side}_hang{q}', (x - .2, .2, 1.95), (x + .2, .2, 1.95), .008, M_satin(), g, 4)
            rbox(f'cb{side}_shirt{q}', (.5, .05, .62), (x, .16, 1.6), mat('LR_Shirt', 0x1e3a9a, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=.5), g, .03)
            sign(f'cb{side}_num{q}', [str(num)], .2, .2, (x, .13, 1.62), (30, 58, 154), (255, 255, 255), g, res=(120, 120), emit=0)
            sign(f'cb{side}_name{q}', [f'KURO {num}'], .5, .1, (x, -.31, 2.1), (30, 30, 34), (240, 200, 60), g, res=(400, 80), emit=0)
            rbox(f'cb{side}_boots{q}', (.12, .28, .1), (x - .08, -.15, .53), mat('LR_Boot', 0x1a1a1a, 0, .4), g, .03)
            rbox(f'cb{side}_bootb{q}', (.12, .28, .1), (x + .08, -.15, .53), mat('LR_Boot', 0x1a1a1a, 0, .4), g, .03)
    # steel lockers on the front wall
    lk = mat('LR_Locker', 0x6a7a8a, .6, .4)
    door_n = None
    for q in range(8):
        x = -2.0 + q * .5 if q < 4 else 1.4 + (q - 4) * .5
        if q != 5: box(f'locker{q}', (.48, .5, 1.9), (x, Y0 + .3, .95), lk, rt)
        if q == 5:
            door_n = node('locker_door', rt, (x - .23, Y0 + .56, 0))
            box('ld_panel', (.46, .02, 1.85), (.23, 0, .95), mat('LR_LDoor', 0x7a8a9a, .6, .35), door_n)
            for s in range(5): box(f'ld_vent{s}', (.25, .022, .02), (.23, 0, 1.6 + s * .05), M_blackmatte(), door_n)
            stick('ld_handle', (.4, .02, .9), (.4, .02, 1.1), .01, M_chrome(), door_n, 4)
        else:
            box(f'locker{q}_door', (.46, .02, 1.85), (x, Y0 + .56, .95), mat('LR_LDoor', 0x7a8a9a, .6, .35), rt)
            for s in range(5): box(f'locker{q}_vent{s}', (.25, .022, .02), (x, Y0 + .56, 1.6 + s * .05), M_blackmatte(), rt)
        sign(f'locker{q}_no', [str(q + 1)], .1, .08, (x, Y0 + .575, 1.35), (240, 240, 240), (20, 20, 20), rt, rot=(0, 0, PI), res=(80, 64), emit=0)
    li = mat('LR_Inside', 0x3a4048, .4, .5, double=True)
    for nm, sz, lc in (('li_back', (.48, .02, 1.9), (1.9, Y0 + .06, .95)), ('li_l', (.02, .5, 1.9), (1.67, Y0 + .3, .95)), ('li_r', (.02, .5, 1.9), (2.13, Y0 + .3, .95)), ('li_top', (.48, .5, .02), (1.9, Y0 + .3, 1.89)), ('li_bot', (.48, .5, .02), (1.9, Y0 + .3, .01)), ('li_shelf', (.46, .48, .02), (1.9, Y0 + .3, 1.5))):
        box(nm, sz, lc, li, rt)
    rbox('locker_shirt', (.36, .05, .6), (1.9, Y0 + .3, 1.1), mat('LR_Shirt', 0x1e3a9a, 0, .7), rt, .03)
    rbox('locker_bag', (.3, .25, .3), (1.9, Y0 + .3, .25), mat('LR_Bag', 0x1a1a1a, 0, .5), rt, .06)
    # centre benches, towel bins, drinks
    for k, y in enumerate((-.6, .7)):
        box(f'bench{k}', (3.6, .4, .05), (-.4, y, .45), wood, rt)
        for sx in (-1, 1): box(f'bench{k}_leg{sx}', (.06, .36, .43), (-.4 + sx * 1.6, y, .215), M_satin(), rt)
    for q in range(3): rbox(f'towel{q}', (.5, .3, .06), (-1.4 + q * .9, -.6, .5), mat('LR_Towel', 0xf4f4f0, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.8), rt, .02)
    cyl('towel_bin', .3, .7, (3.6, -2.2, 0), mat('LR_Bin', 0x1e3a9a, 0, .5), rt, 20)
    for q in range(5): sphere(f'used_towel{q}', .14, (3.6 + rr.uniform(-.12, .12), -2.2 + rr.uniform(-.12, .12), .72 + q * .03), mat('LR_Towel', 0xf4f4f0, 0, .9), rt, 10, 8, scale=(1.3, 1, .6))
    box('crate', (.5, .35, .3), (2.8, .7, .62), mat('LR_Crate', 0x2a8a4a, 0, .5), rt)
    for q in range(8): cyl(f'drink{q}', .03, .2, (2.62 + (q % 4) * .12, .62 + (q // 4) * .15, .77), mat(f'LR_Drink{q % 2}', (0x3ab0e0, 0xf08020)[q % 2], 0, .2, coat=.6, alpha=.85), rt, 10)
    # tactics whiteboard on a stand
    wb = node('whiteboard', rt, (-3.5, -1.6, 0), (0, 0, -PI / 2 - .5))
    for sx in (-1, 1): stick(f'wb_leg{sx}', (sx * .55, 0, 0), (sx * .55, 0, 1.9), .02, M_satin(), wb, 6)
    box('wb_board', (1.2, .03, .8), (0, 0, 1.4), mat('LR_WBFrame', 0xc8ccd0, .7, .3), wb)
    plane_uv('wb_face', 1.15, .76, (0, -.017, 1.4), mat('LR_Pitch', 0xffffff, 0, .3, tex=_tex('lr_pitch.jpg', (600, 400), pitch_fn)), wb)
    mags = []
    for q in range(5):
        m_ = node(f'magnet{q}', wb, (-.4 + q * .2, -.02, 1.3 + (q % 2) * .2))
        cyl(f'magnet{q}_d', .025, .01, (0, 0, 0), mat(f'LR_Mag{q % 2}', (0x1e3a9a, 0xd82a2a)[q % 2], 0, .4), m_, 12, rot=(PI / 2, 0, 0)); mags.append(m_)
    # shower bay through the opening on the right
    tm = mat('LR_Tile', 0xffffff, 0, .25, tex=_tex('lr_tile.jpg', (512, 512), tile_tex((226, 232, 236), (190, 196, 200), 8)), coat=.5)
    uv_box(box('sh_floor', (2.4, 3.0, .04), (X1 + 1.2, 2.6 - 1.5 + .0, -.02), tm, rt), 1.0)
    for nm, sz, lc in (('sh_back', (.1, 3.0, H), (X1 + 2.4, 1.1, H / 2)), ('sh_side', (2.4, .1, H), (X1 + 1.2, 2.6, H / 2)), ('sh_side2', (2.4, .1, H), (X1 + 1.2, -.4, H / 2))):
        uv_box(box(nm, sz, lc, tm, rt), 1.0)
    box('sh_ceil', (2.4, 3.0, .04), (X1 + 1.2, 1.1, H + .02), mat('LR_Ceil', 0xe8e8e4, 0, .9), rt)
    water = []
    for k, y in enumerate((.2, 1.1, 2.0)):
        stick(f'sh_pipe{k}', (X1 + 2.35, y, 2.0), (X1 + 2.15, y, 2.1), .015, M_chrome(), rt, 6)
        cyl(f'sh_head{k}', .07, .03, (X1 + 2.12, y, 2.06), M_chrome(), rt, 14)
        w_ = node(f'sh_water{k}', rt, (X1 + 2.12, y, 2.05))
        for s in range(6): stick(f'sh_w{k}{s}', (math.cos(s) * .03, math.sin(s) * .03, 0), (math.cos(s) * .12, math.sin(s) * .12, -2.0), .004, mat('LR_Water', 0xd8ecf8, 0, .05, alpha=.4), w_, 3)
        w_.scale = OFF; water.append(w_)
    stm = node('steam', rt, (X1 + 1.6, 1.1, 1.6)); puffs = []
    for q in range(10):
        p_ = node(f'steam{q}', stm, (rr.uniform(-.6, .6), rr.uniform(-1.2, 1.2), rr.uniform(-.4, .4))); sphere(f'steam{q}_s', .2, (0, 0, 0), mat('LR_Steam', 0xf4f8fa, 0, 1, alpha=.08), p_, 10, 6); puffs.append(p_)
    lights = node('lights', rt)
    for x in (-2.5, 0, 2.5):
        for y in (-1.3, 1.3): box(f'cl{x}{y}', (1.2, .6, .03), (x, y, H - .03), glow('LR_Panel', 0xf8fcff, 9), lights)
    box('sh_light', (1.0, .5, .03), (X1 + 1.2, 1.1, H - .03), glow('LR_Panel', 0xf8fcff, 9), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(door_n, 'locker', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.4, (0, 0, 1.9)), (D_, (0, 0, 1.9))])
    for w_ in water: clip(w_, 'shower', 'scale', [(0, OFF), (.3, OFF), (.4, (1, 1, 1)), (D_, (1, 1, 1))])
    for p_ in puffs:
        t0 = rr.uniform(.5, 2.0)
        clip(p_, 'shower', 'scale', [(0, OFF), (t0, OFF), (t0 + 1.5, (2, 2, 2)), (D_, (2.4, 2.4, 2.4))])
        p_.scale = OFF
    for q, m_ in enumerate(mags):
        p0 = tuple(m_.location)
        clip(m_, 'tactic', 'location', [(0, p0), (.5 + q * .2, p0), (1.5 + q * .2, (p0[0] + .2 * (1 if q % 2 else -1) + .1, p0[1], p0[2] + .1 * (1 if q < 2 else -1))), (D_, (p0[0] + .2 * (1 if q % 2 else -1) + .1, p0[1], p0[2] + .1 * (1 if q < 2 else -1)))])
    return rt

def map_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 250, 248)); r = random.Random(4)
    cols = ((60, 170, 70), (40, 110, 200), (240, 140, 40), (150, 80, 170))
    for k, c in enumerate(cols):
        pts = [(40 + i * (W - 80) / 8, H_ * (.2 + .2 * k) + r.randint(-40, 40)) for i in range(9)]
        d.line(pts, fill=c, width=10)
        for p in pts: d.ellipse([p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9], fill=(255, 255, 255), outline=c, width=4)
    d.text((40, 20), 'KURO 도시철도 노선도', font=ImageFont.truetype(FK, 40), fill=(30, 30, 30))
    p = (40 + 4 * (W - 80) / 8, H_ * .2); d.ellipse([p[0] - 20, p[1] - 20, p[0] + 20, p[1] + 20], outline=(220, 30, 30), width=6)

def arr_fn(k):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(14, 18, 28)); f = ImageFont.truetype(FK, 40)
        d.text((24, 16), '열차 도착 안내', font=f, fill=(255, 210, 60))
        rows = ((('KURO공원 행', '2분 후'), ('강변 행', '5분 후')), (('KURO공원 행', '전역 출발'), ('강변 행', '3분 후')), (('KURO공원 행', '곧 도착'), ('강변 행', '1분 후')))[k]
        for i, (a, b) in enumerate(rows):
            d.text((24, 90 + i * 70), a, font=f, fill=(255, 255, 255)); d.text((W - 24, 90 + i * 70), b, font=f, fill=(120, 255, 140), anchor='ra')
    return fn

def concourse(rt):
    X0, X1, Y0, Y1, H = -10, 10, -6, 6, 3.4
    rr = random.Random(103)
    uv_box(box('floor', (20, 12, .04), (0, 0, -.02), mat('CO_Floor', 0xffffff, 0, .3, tex=_tex('co_floor.jpg', (512, 512), tile_tex((196, 192, 184), (170, 166, 158), 2)), coat=.6), rt), 1.6)
    box('ceiling', (20, 12, .04), (0, 0, H + .02), mat('CO_Ceil', 0xe8e8e4, .2, .6), rt)
    wm = mat('CO_Wall', 0xffffff, 0, .4, tex=_tex('co_wall.jpg', (512, 512), tile_tex((236, 236, 232), (210, 210, 206), 6)), coat=.4)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    for o in list(rt.children):
        if o.type == 'MESH' and o.name.startswith('w_'): uv_box(o, 1.2)
    box('line_band', (20, .03, .25), (0, Y1 - .09, 2.6), mat('CO_Band', 0x3aaa48, 0, .4), rt)
    # tactile paving path
    for q in range(24): box(f'tactile{q}', (.3, .3, .006), (-9.0 + q * .75, -2.2, .003), mat('CO_Tactile', 0xf0c020, 0, .6, ntex='concrete_nrm.jpg', nstr=2.0), rt)
    # columns
    cm = mat('CO_Col', 0xffffff, 0, .3, tex='co_wall.jpg', coat=.4)
    for i, x in enumerate((-6, -2, 2, 6)):
        for j, y in enumerate((-3.5, 3.5)):
            uv_box(box(f'col{i}{j}', (.7, .7, H), (x, y, H / 2), cm, rt), 1.2)
            if j == 0: sign(f'col{i}{j}_exit', [f'출구 {i + 1}'], .6, .3, (x, y - .36, 2.4), (250, 200, 30), (20, 20, 20), rt, res=(300, 150), emit=.5)
    # fare gates row across the hall
    gates = []
    gm = mat('CO_Gate', 0xd8dcde, .7, .3); fl = mat('CO_Flap', 0xd84a4a, 0, .2, alpha=.7)
    for k in range(7):
        x = -3.6 + k * 1.2
        box(f'gate{k}_cab', (.25, 1.4, 1.0), (x, 0, .5), gm, rt)
        box(f'gate{k}_top', (.27, 1.42, .03), (x, 0, 1.01), M_blackgloss(), rt)
        box(f'gate{k}_reader', (.2, .2, .02), (x, -.4, 1.03), glow('CO_Reader', 0x40a0ff, 3), rt)
        box(f'gate{k}_arrow', (.02, .14, .1), (x + .13, -.6, .85), glow('CO_Arrow', 0x40ff70, 6), rt)
        if k < 6:
            for sx in (-1, 1):
                fp = node(f'flap{k}{sx}', rt, (x + .125 if sx < 0 else x + 1.2 - .125, .0, .75))
                box(f'flap{k}{sx}_p', (.3, .02, .35), ((.15 if sx < 0 else -.15), 0, 0), fl, fp)
                gates.append((fp, sx))
    for sx in (-1, 1): box(f'gate_fence{sx}', (5.6, .05, 1.0), (sx * 6.7, 0, .5), mat('CO_Fence', 0xd8dcde, .7, .3), rt)
    sign('gate_sign', ['타는 곳 · Platform', 'KURO역 → KURO공원 · 강변 방면'], 6.0, .6, (0, -.05, 3.0), (20, 30, 60), (255, 255, 255), rt, res=(1800, 180), emit=.8)
    # ticket machines and map on the front wall
    for k in range(3):
        tm_ = node(f'ticket{k}', rt, (-7.5 + k * 1.1, Y0 + .4, 0), (0, 0, PI))
        box(f'tk{k}_body', (.9, .5, 1.7), (0, 0, .85), mat('CO_TM', 0x3aaa48, .3, .4), tm_)
        box(f'tk{k}_scr', (.5, .02, .4), (0, -.26, 1.25), glow('CO_TMScr', 0xd0e8ff, 2.5), tm_)
        box(f'tk{k}_slot', (.3, .02, .08), (0, -.26, .8), M_blackmatte(), tm_)
        sign(f'tk{k}_label', ['교통카드 충전 · 승차권'], .8, .12, (0, -.262, 1.6), (255, 255, 255), (30, 110, 40), tm_, res=(600, 90), emit=0)
    plane_uv('station_map', 3.2, 1.8, (-3.0, Y0 + .08, 1.7), mat('CO_Map', 0xffffff, 0, .4, tex=_tex('co_map.jpg', (1024, 576), map_fn), emit=0xffffff, emit_s=.3, emit_tex=True), rt, rot=(0, 0, PI))
    # kiosk shop
    box('kiosk', (2.4, 1.4, 2.4), (6.5, Y0 + .8, 1.2), mat('CO_Kiosk', 0xf4f0e8, 0, .5), rt)
    box('kiosk_window', (2.0, .02, 1.0), (6.5, Y0 + 1.51, 1.3), mat('CO_KGlass', 0xeef4f8, 0, .03, transm=.9, alpha=.25), rt)
    sign('kiosk_sign', ['KURO 매점'], 1.6, .3, (6.5, Y0 + 1.52, 2.25), (30, 110, 40), (255, 255, 255), rt, rot=(0, 0, PI), res=(600, 112), emit=.5)
    box('kiosk_counter', (2.0, .3, .9), (6.5, Y0 + 1.65, .45), mat('CO_KCounter', 0x3aaa48, .2, .4), rt)
    for q in range(8): rbox(f'kiosk_item{q}', (.15, .1, .2), (5.7 + q * .22, Y0 + 1.65, 1.0), mat(f'CO_Item{q % 4}', (0xe84a2a, 0xf0c020, 0x2a7ad8, 0x40a050)[q % 4], 0, .4, coat=.4), rt, .02)
    # down escalator beyond the gates
    esc = node('escalator', rt, (-6.0, 3.0, 0))
    for sx in (-1, 1):
        box(f'esc_side{sx}', (.1, 4.0, 1.0), (sx * .6, 0, .5), mat('CO_EscSide', 0x8a9096, .6, .4), esc)
        box(f'esc_rail{sx}', (.08, 4.0, .06), (sx * .62, 0, 1.03), M_blackmatte(), esc)
    box('esc_pit', (1.1, 4.0, .02), (0, 0, -.01), mat('CO_Pit', 0x1a1a1a, 0, .8), esc)
    steps = node('esc_steps', esc)
    for q in range(10): box(f'step{q}', (1.0, .35, .04), (0, -1.8 + q * .4, .03), mat('CO_Step', 0x5a5e62, .7, .4, ntex='concrete_nrm.jpg', nstr=1.0), steps)
    sign('esc_sign', ['↓ 타는 곳'], 1.0, .25, (-6.0, 1.0, 2.6), (20, 30, 60), (255, 255, 255), rt, res=(400, 100), emit=.6)
    # arrivals screen hanging from ceiling
    box('arr_bez', (2.2, .1, .7), (2.5, 1.0, 2.7), M_blackgloss(), rt)
    stick('arr_rod', (2.5, 1.0, 3.05), (2.5, 1.0, H), .02, M_satin(), rt, 6)
    boards = []
    for k in range(3): boards.append(plane_uv(f'arr{k}', 2.1, .62, (2.5, 1.0 - .056 - k * .0005, 2.7), mat(f'CO_Arr{k}', 0xffffff, 0, .3, tex=_tex(f'co_arr{k}.jpg', (840, 250), arr_fn(k)), emit=0xffffff, emit_s=1.2, emit_tex=True), rt))
    lights = node('lights', rt)
    for x in range(-8, 9, 4):
        for y in (-3, 0, 3): box(f'cl{x}{y}', (2.0, .2, .03), (x, y, H - .03), glow('CO_Tube', 0xf8fcff, 12), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, (fp, sx) in enumerate(gates):
        t0 = .4 + (k // 2) * .35
        a = PI / 2 * (-1 if sx < 0 else 1)
        clip(fp, 'gates', 'rotation_euler', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .25, (0, 0, a)), (t0 + 1.2, (0, 0, a)), (t0 + 1.45, (0, 0, 0)), (D_, (0, 0, 0))])
    clip(steps, 'escalator', 'location', [(0, (0, 0, 0)), (D_, (0, -.4, 0))], linear=True)
    for k, b_ in enumerate(boards):
        keys = [(0, (1, 1, 1) if k == 0 else OFF)]
        for q in range(3):
            on = q == k; t0 = q * 1.3
            keys += [(t0 + .02, (1, 1, 1) if on else OFF), (t0 + 1.28, (1, 1, 1) if on else OFF)]
        keys.append((D_, (1, 1, 1) if k == 0 else OFF2)); clip(b_, 'board', 'scale', keys)
        if k: b_.scale = OFF
    return rt

for f in (locker_room, concourse): f.keep_origin = True
ASSETS = {'ka_set_locker_room': locker_room, 'ka_set_concourse': concourse}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
