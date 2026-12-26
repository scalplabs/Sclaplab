"""Sets: an expressway toll plaza and an old-style dabang tea room.
ka_set_tollgate: KURO 요금소 toll plaza (32 x 22 m): five lanes with booths, a canopy with lane signals, barrier arms,
  islands with bollards, an overhead gantry sign, lane markings, high-mast lights and a tollway office.
  Clips: 'illuminate' (canopy and mast lights), 'barrier' (the arms lift and drop), 'signal' (lane signals turn from red
  X to green arrow), 'beacon' (island beacons blink).
ka_set_dabang: KURO 다방 (8 x 6 m), a retro tea room: red velvet booth sofas, low glass tables with sugar pots, wood
  panelled walls, a fish tank, an old TV, a pink payphone on the counter, siphon coffee pots, a pendulum clock and a
  menu board.  Clips: 'illuminate', 'fish' (fish swim), 'clock' (pendulum swings), 'steam' (the kettle steams).
All names fictional (KURO).  run: python3 a_set_tollgate_dabang.py [name ...]"""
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

def tollgate(rt):
    rr = random.Random(91)
    uv_box(box('road', (32, 22, .1), (0, 0, -.05), mat('TG_Asphalt', 0x3a3a3c, 0, .85, ntex='concrete_nrm.jpg', nstr=1.4), rt), 3.0)
    lw = 3.6; xs = [(-2 + i) * (lw + 1.2) for i in range(5)]
    wm = mat('TG_Line', 0xf4f4f0, 0, .6)
    for x in xs:
        for q in range(8): box(f'dash{x}{q}', (.15, 1.8, .006), (x - lw / 2 - .1, -10 + q * 2.8, .004), wm, rt)
    # islands with booths between lanes
    isl = mat('TG_Island', 0xd8d8d0, 0, .8, ntex='concrete_nrm.jpg', nstr=.8)
    barriers = []; signals_r = []; signals_g = []; beacons = []
    for k, x in enumerate(xs):
        ix = x + lw / 2 + .6
        if k < len(xs) - 1 or True:
            uv_box(box(f'island{k}', (1.1, 8.0, .25), (ix, 0, .125), isl, rt), 1.0)
            for sy in (-1, 1):
                for q in range(2): cyl(f'bollard{k}{sy}{q}', .12, .9, (ix, sy * (3.6 - q * .4), .25), mat('TG_Bollard', 0xf0c020, 0, .4), rt, 12)
                torus(f'bollard{k}{sy}_band', .121, .03, (ix, sy * 3.6, .85), mat('TG_Black', 0x1a1a1a, 0, .5), rt, 12, 4)
            bt = node(f'booth{k}', rt, (ix, -.4, .25))
            box(f'bt{k}_body', (1.0, 2.0, 1.1), (0, 0, .55), mat('TG_BoothB', 0x2a5a9a, .3, .4), bt)
            box(f'bt{k}_glass', (1.0, 2.0, 1.0), (0, 0, 1.6), mat('TG_BoothG', 0xb8d0e0, .1, .05, transm=.7, alpha=.35), bt)
            box(f'bt{k}_roof', (1.2, 2.2, .1), (0, 0, 2.15), mat('TG_BoothR', 0xe8e8e4, .3, .4), bt)
            box(f'bt{k}_counter', (.2, .6, .05), (-.6, -.2, 1.05), M_satin(), bt)
            box(f'bt{k}_glow', (.9, 1.9, .02), (0, 0, 2.08), glow('TG_BoothLight', 0xf8fcff, 6), bt)
            # barrier arm on the lane side of the booth
            bp = node(f'barrier{k}', rt, (ix - .6, 2.0, 0))
            box(f'bar{k}_post', (.3, .3, 1.0), (0, 0, .5 + .25), mat('TG_BarPost', 0xf0f0ec, .3, .4), bp)
            arm = node(f'bar{k}_arm', bp, (0, 0, 1.0 + .25))
            for q in range(6): box(f'bar{k}_seg{q}', (.5, .08, .08), (-.25 - q * .5, 0, 0), mat(f'TG_Arm{q % 2}', (0xd82a2a, 0xf4f4f0)[q % 2], 0, .4), arm)
            barriers.append(arm)
            bn = node(f'beacon{k}', rt, (ix, 3.9, .9 + .25))
            sphere(f'beacon{k}_s', .08, (0, 0, 0), glow('TG_Beacon', 0xffa010, 25), bn, 10, 8); beacons.append(bn)
    # canopy with lane signals
    cz = 6.0
    uv_box(box('canopy', (26, 9, .6), (0, 0, cz + .3), mat('TG_Canopy', 0xe8e8e4, .3, .45), rt), 4.0)
    box('canopy_fascia', (26.2, .3, 1.0), (0, -4.6, cz + .2), mat('TG_Fascia', 0x1e4ab0, .3, .4), rt)
    sign('tg_name', ['KURO 요금소'], 6.0, .8, (0, -4.77, cz + .2), (30, 74, 176), (255, 255, 255), rt, res=(1500, 200), emit=.8)
    for k, x in enumerate(xs):
        ix = x + lw / 2 + .6
        stick(f'canopy_col{k}', (ix, 3.0, .25), (ix, 3.0, cz), .22, mat('TG_Col', 0xd8d8d0, .3, .5), rt, 14)
    lights = node('lights', rt)
    for k, x in enumerate(xs):
        box(f'sig{k}_box', (1.0, .2, .6), (x, -4.8, cz - .7), M_blackmatte(), rt)
        r_ = node(f'sig{k}_red', rt, (x, -4.91, cz - .7))
        for s in (-1, 1): box(f'sig{k}_x{s}', (.5, .02, .07), (0, 0, 0), glow('TG_Red', 0xff2020, 25), r_, rot=(0, s * PI / 4, 0))
        g_ = node(f'sig{k}_green', rt, (x, -4.91, cz - .7))
        box(f'sig{k}_ar_s', (.08, .02, .35), (0, 0, .02), glow('TG_Green', 0x20ff60, 25), g_)
        for s in (-1, 1): box(f'sig{k}_ar{s}', (.25, .02, .07), (s * .07, 0, -.15), glow('TG_Green', 0x20ff60, 25), g_, rot=(0, -s * PI / 4, 0))
        (g_ if k % 2 == 0 else r_).scale = OFF
        signals_r.append(r_); signals_g.append(g_)
        sign(f'lane{k}', [('하이패스', '일반', '하이패스', '일반', '화물')[k]], 1.6, .4, (x, -4.77, cz + .55), ((30, 74, 176), (40, 120, 60), (30, 74, 176), (40, 120, 60), (120, 80, 30))[k], (255, 255, 255), rt, res=(600, 150), emit=.6)
        for q in range(2): box(f'canopy_light{k}{q}', (1.6, .4, .02), (x, -1.5 + q * 3, cz - .01), glow('TG_CanLight', 0xfff8e8, 12), lights)
    # overhead gantry ahead of the plaza
    for sx in (-1, 1): stick(f'gantry_leg{sx}', (sx * 13.5, -9.5, 0), (sx * 13.5, -9.5, 7.0), .2, M_satin(), rt, 10)
    box('gantry_beam', (27.4, .5, .6), (0, -9.5, 7.0), M_satin(), rt)
    sign('gantry_sign', ['KURO 고속도로 · 서울 방향', '요금소 300m · 하이패스 1 · 3 차로'], 9.0, 1.6, (0, -9.78, 6.0), (30, 110, 60), (255, 255, 255), rt, res=(1800, 320), emit=.4)
    # office and high-mast lights
    uv_box(box('office', (6, 4, 3.2), (13, 7.5, 1.6), mat('TG_Office', 0xd8d4c8, 0, .7, tex='concrete_col.jpg'), rt), 2.0)
    for q in range(3): box(f'office_win{q}', (1.2, .02, 1.0), (11.0 + q * 2.0, 5.49, 1.8), glow('TG_OffWin', 0xffe8c0, 3), lights)
    for k, (x, y) in enumerate(((-15, -8), (15, -8), (-15, 8), (15, 8))):
        stick(f'mast{k}', (x, y, 0), (x, y, 14), .2, M_satin(), rt, 10)
        torus(f'mast{k}_ring', .9, .08, (x, y, 14), M_satin(), rt, 20, 6)
        for q in range(4): box(f'mast{k}_lamp{q}', (.4, .4, .2), (x + math.cos(q * PI / 2) * .9, y + math.sin(q * PI / 2) * .9, 13.85), glow('TG_Mast', 0xffd8a0, 30), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, arm in enumerate(barriers):
        t0 = .4 + k * .3
        clip(arm, 'barrier', 'rotation_euler', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .7, (0, 1.4, 0)), (t0 + 2.0, (0, 1.4, 0)), (min(D_, t0 + 2.6), (0, 0, 0)), (D_, (0, 0, 0))])
    for k, (r_, g_) in enumerate(zip(signals_r, signals_g)):
        on_g = k % 2 == 0
        clip(r_, 'signal', 'scale', [(0, OFF if on_g else (1, 1, 1)), (1.5, OFF if on_g else (1, 1, 1)), (1.55, OFF), (D_, OFF2)])
        clip(g_, 'signal', 'scale', [(0, (1, 1, 1) if on_g else OFF), (1.5, (1, 1, 1) if on_g else OFF), (1.55, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, bn in enumerate(beacons):
        clip(bn, 'beacon', 'scale', [(i * .25, (1, 1, 1) if (i + k) % 2 == 0 else OFF) for i in range(17)])
    return rt

def panel_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(110, 70, 40))
    for x in range(0, W, 64): d.rectangle([x, 0, x + 4, H_], fill=(70, 44, 24)); d.line([(x + 30, 0), (x + 32, H_)], fill=(126, 84, 50), width=2)

def dabang(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 2.6
    rr = random.Random(93)
    uv_box(box('floor', (8, 6, .04), (0, 0, -.02), mat('DB_Floor', 0xffffff, 0, .35, tex=_tex('db_floor.jpg', (512, 512), tile_tex((160, 60, 50), (220, 200, 170), 4)), coat=.5), rt), 1.0)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), mat('DB_Ceil', 0xe8dcc0, 0, .8), rt)
    wm = mat('DB_Panel', 0xffffff, 0, .55, tex=_tex('db_panel.jpg', (512, 512), panel_fn), coat=.3)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.6, 1.6, 0, 2.1), (2.4, 6.4, .9, 2.0)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    for o in list(rt.children):
        if o.type == 'MESH' and o.name.startswith('w_'): uv_box(o, 1.6)
    box('front_glass', (4.0, .02, 1.1), (.4, Y0, 1.45), mat('DB_Glass', 0xc8a878, 0, .05, alpha=.5), rt)
    sign('db_window', ['KURO 다방', '커피 · 쌍화차 · 유자차'], 3.2, .5, (.4, Y0 + .02, 1.45), (255, 255, 255), (200, 40, 40), rt, rot=(0, 0, PI), res=(1200, 190), emit=0)
    vel = mat('DB_Velvet', 0x8a1a22, 0, .75, ntex='fabric_gray_nrm.jpg', nstr=1.0, coat=.2)
    # booth sofas with low glass tables
    for k, (x, y, rz) in enumerate(((-2.6, 1.6, 0), (-.4, 1.6, 0), (1.8, 1.6, 0), (-2.6, -1.0, PI / 2), (1.8, -.6, 0))):
        g = node(f'booth{k}', rt, (x, y, 0), (0, 0, rz))
        for sy in (-1, 1):
            rbox(f'b{k}_seat{sy}', (1.4, .6, .4), (0, sy * .75, .2), vel, g, .06)
            rbox(f'b{k}_back{sy}', (1.4, .18, .55), (0, sy * 1.0, .62), vel, g, .06)
            for q in range(4): sphere(f'b{k}_btn{sy}{q}', .015, (-.5 + q * .33, sy * .91, .7), mat('DB_Button', 0xd8b048, .9, .3), g, 6, 4)
        box(f'b{k}_tframe', (1.0, .6, .38), (0, 0, .19), M_walnut(), g)
        box(f'b{k}_tglass', (1.05, .65, .02), (0, 0, .39), mat('DB_TGlass', 0xd8ecf0, 0, .03, transm=.8, alpha=.4), g)
        cyl(f'b{k}_sugar', .05, .08, (.3, .1, .4), mat('DB_Sugar', 0xf0f0e8, 0, .2, coat=.6), g, 14)
        sphere(f'b{k}_sugar_lid', .05, (.3, .1, .48), M_chrome(), g, 12, 6, scale=(1, 1, .4))
        for q in range(2): cyl(f'b{k}_cup{q}', .04, .06, (-.2 + q * .25, -.1 + q * .15, .4), mat('DB_Cup', 0xf4f0e8, 0, .2, coat=.6), g, 14); cyl(f'b{k}_saucer{q}', .065, .01, (-.2 + q * .25, -.1 + q * .15, .4), mat('DB_Cup', 0xf4f0e8, 0, .2, coat=.6), g, 16)
    # counter with payphone and siphon coffee pots
    box('counter', (2.4, .6, 1.0), (2.6, -2.2, .5), mat('DB_Counter', 0x5a3a20, 0, .45, tex='wood_dark_col.jpg', coat=.4), rt)
    box('counter_top', (2.5, .7, .04), (2.6, -2.2, 1.02), mat('DB_Marble', 0xe8e0d0, 0, .2, coat=.8, tex='concrete_col.jpg'), rt)
    rbox('payphone', (.24, .28, .22), (1.7, -2.15, 1.15), mat('DB_Pink', 0xf07a9a, 0, .3, coat=.6), rt, .04)
    rbox('payphone_hand', (.06, .22, .05), (1.62, -2.15, 1.28), mat('DB_Pink', 0xf07a9a, 0, .3, coat=.6), rt, .02)
    for k in range(3):
        x = 2.4 + k * .35
        cyl(f'siphon{k}_base', .07, .03, (x, -2.2, 1.04), M_chrome(), rt, 14)
        sphere(f'siphon{k}_low', .07, (x, -2.2, 1.14), mat('DB_SiphonG', 0xeef4f4, 0, .03, transm=.8, alpha=.35), rt, 14, 10)
        sphere(f'siphon{k}_coffee', .055, (x, -2.2, 1.12), mat('DB_Coffee', 0x3a1e10, 0, .2, coat=.8), rt, 12, 8)
        cyl(f'siphon{k}_up', .045, .18, (x, -2.2, 1.21), mat('DB_SiphonG', 0xeef4f4, 0, .03, transm=.8, alpha=.35), rt, 14)
    cyl('kettle', .1, .2, (3.5, -2.2, 1.04), mat('DB_Kettle', 0xc8ccd0, .9, .25), rt, 18)
    stick('kettle_spout', (3.42, -2.2, 1.14), (3.3, -2.2, 1.24), .015, mat('DB_Kettle', 0xc8ccd0, .9, .25), rt, 6)
    stm = node('steam', rt, (3.3, -2.2, 1.26)); puffs = []
    for q in range(8):
        p_ = node(f'steam{q}', stm, (rr.uniform(-.02, .02), rr.uniform(-.02, .02), 0)); sphere(f'steam{q}_s', .03, (0, 0, 0), mat('DB_Steam', 0xf4f8fa, 0, 1, alpha=.15), p_, 8, 6); puffs.append(p_)
    # fish tank on the left wall
    box('tank_stand', (.5, 1.6, .7), (X0 + .35, -.4 + 1.0, .35), M_walnut(), rt)
    box('tank', (.45, 1.5, .6), (X0 + .35, .6, 1.0), mat('DB_Tank', 0xd8f0f0, 0, .02, transm=.8, alpha=.25, double=True), rt)
    box('tank_water', (.42, 1.46, .5), (X0 + .35, .6, .96), mat('DB_Water', 0x60a0b0, 0, .05, alpha=.35), rt)
    box('tank_gravel', (.42, 1.46, .06), (X0 + .35, .6, .73), mat('DB_Gravel', 0xc8b890, 0, .9), rt)
    box('tank_lid', (.47, 1.52, .04), (X0 + .35, .6, 1.32), M_blackmatte(), rt)
    fishes = []
    for q in range(5):
        f_ = node(f'fish{q}', rt, (X0 + .35, .6, .85 + q * .07))
        sphere(f'fish{q}_b', .04, (0, 0, 0), mat(f'DB_Fish{q % 3}', (0xf08020, 0xf0d030, 0xd83a2a)[q % 3], 0, .3, coat=.5), f_, 10, 6, scale=(.5, 1.4, .8))
        rbox(f'fish{q}_tail', (.01, .05, .05), (0, .07, 0), mat(f'DB_Fish{q % 3}', (0xf08020, 0xf0d030, 0xd83a2a)[q % 3], 0, .3), f_, .005)
        fishes.append(f_)
    for q in range(4): stick(f'weed{q}', (X0 + .35, .1 + q * .3, .76), (X0 + .35 + rr.uniform(-.05, .05), .1 + q * .3 + rr.uniform(-.05, .05), 1.05), .012, mat('DB_Weed', 0x3a8a3a, 0, .6), rt, 4)
    # old TV, pendulum clock, menu, calendar
    tv = node('old_tv', rt, (X1 - .4, 1.6, 1.4), (0, 0, PI / 2 + .3))
    rbox('tv_case', (.7, .5, .55), (0, 0, 0), mat('DB_TVCase', 0x6a4a2a, 0, .5, tex='wood_dark_col.jpg'), tv, .04)
    rbox('tv_screen', (.5, .02, .38), (-.05, -.25, .02), mat('DB_TVScreen', 0x4a6a5a, .2, .1, coat=1, emit=0x80a090, emit_s=.4), tv, .03)
    for q in range(2): cyl(f'tv_knob{q}', .02, .02, (.26, -.25, .1 - q * .12), M_chrome(), tv, 10, rot=(PI / 2, 0, 0))
    box('tv_shelf', (.5, .9, .04), (X1 - .3, 1.6, 1.1), M_walnut(), rt)
    ck = node('clock', rt, (-1.2, Y1 - .08, 1.7))
    box('clock_case', (.36, .14, 1.0), (0, 0, 0), mat('DB_ClockCase', 0x5a3a20, 0, .4, tex='wood_dark_col.jpg', coat=.5), ck)
    cyl('clock_face', .13, .01, (0, -.075, .3), mat('DB_ClockFace', 0xf4ecd8, 0, .4), ck, 24, rot=(PI / 2, 0, 0))
    box('clock_window', (.26, .01, .5), (0, -.072, -.18), mat('DB_ClockGlass', 0xd8c8a0, 0, .05, alpha=.4), ck)
    pend = node('pendulum', ck, (0, -.05, .05))
    stick('pend_rod', (0, 0, 0), (0, 0, -.38), .006, mat('DB_Brass', 0xd8b048, .9, .25), pend, 4)
    cyl('pend_bob', .06, .01, (0, 0, -.42), mat('DB_Brass', 0xd8b048, .9, .25), pend, 18, rot=(PI / 2, 0, 0))
    sign('db_menu', ['차림표', '커피 3,000 · 쌍화차 4,000', '유자차 3,500 · 생강차 3,500', '계란 노른자 추가 500'], 1.6, .9, (1.0, Y1 - .07, 1.75), (36, 24, 16), (250, 220, 150), rt, res=(800, 450), fs=44, emit=.2)
    sign('db_cal', ['1994', '7월'], .4, .55, (X0 + .07, -2.2, 1.6), (250, 250, 246), (180, 30, 30), rt, rot=(0, 0, PI / 2), res=(400, 550), emit=0)
    lights = node('lights', rt)
    for k, (x, y) in enumerate(((-2.6, 1.6), (-.4, 1.6), (1.8, 1.6), (-2.6, -1.0), (1.8, -.6))):
        stick(f'pend_cord{k}', (x, y, H), (x, y, 1.9), .004, M_blackmatte(), rt, 4)
        lathe(f'shade{k}', [(0, .25), (.06, .25), (.22, 0), (.2, -.01), (0, .22)], (x, y, 1.65), mat('DB_Shade', 0xe8c890, 0, .6, double=True), rt, 18)
        sphere(f'bulb{k}', .05, (x, y, 1.72), glow('DB_Bulb', 0xffc070, 40), lights, 10, 8)
        cyl(f'down{k}', .12, .02, (x + .9, y - .6, H - .02), glow('DB_Down', 0xffd8a0, 14), lights, 14)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for q, f_ in enumerate(fishes):
        ph = q * 1.3; z = f_.location.z
        keys = [(t, (X0 + .35 + .1 * math.sin(t * 2 + ph), .6 + .55 * math.sin(t * .8 + ph), z + .03 * math.sin(t * 3 + ph))) for t in [i / 8 for i in range(33)]]
        clip(f_, 'fish', 'location', keys)
        clip(f_, 'fish', 'rotation_euler', [(t, (0, 0, (0 if math.cos(t * .8 + ph) > 0 else PI))) for t in [i / 8 for i in range(33)]])
    clip(pend, 'clock', 'rotation_euler', [(t, (0, .25 * math.sin(t * PI), 0)) for t in [i / 8 for i in range(33)]])
    for p_ in puffs:
        t0 = rr.uniform(0, 2.2); p0 = tuple(p_.location)
        clip(p_, 'steam', 'scale', [(0, OFF), (t0, OFF), (t0 + .1, (1, 1, 1)), (t0 + 1.5, (2.4, 2.4, 3)), (t0 + 1.6, OFF), (D_, OFF2)])
        clip(p_, 'steam', 'location', [(0, p0), (t0, p0), (t0 + 1.6, (p0[0] - .05, p0[1], p0[2] + .4)), (D_, (p0[0] - .05, p0[1], p0[2] + .4))])
        p_.scale = OFF
    return rt

for f in (tollgate, dabang): f.keep_origin = True
ASSETS = {'ka_set_tollgate': tollgate, 'ka_set_dabang': dabang}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
