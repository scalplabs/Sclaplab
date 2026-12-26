"""Props HD (vans): made with the batch-43 vehicle kit.
ka_hd_parcel_truck: 1-ton box truck for parcel delivery (about 5 m) with a 'KURO 택배' box body, a roll-up rear shutter,
  stacked parcels and a hand trolley inside; clips 'drive', 'open' (rear shutter rolls up).
ka_hd_minivan: 12-seat black minivan (about 5.1 m, the kidnap / bodyguard van) with tinted glass, a sliding side door,
  three rows of seats; clips 'drive', 'slide' (side door slides open).
ka_hd_camper_van: camper van (about 5.9 m) with a pop-up roof, side awning, ladder, bike rack, curtains and a fold-out
  table and chairs; clips 'drive', 'camp' (roof pops up, awning rolls out, table unfolds).
Every vehicle faces -y.  All names fictional (KURO).  run: python3 a_props_hd_vans.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np
from a_props_hd1 import node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_blackgloss, M_blackmatte
from a_props_hd36 import plane_uv
from a_props_hd43 import (paint, M_glassc, M_trim, M_head, M_drl, M_tail, M_amber, interp, loft, arch_z0, wheel, plate, spin_wheels, mirror)
from a_props_hd_trucks2 import cab

PI = math.pi
OFF = (.001, .001, .001)

def parcel_truck(rt):
    P = paint('VH_Paint_parcel', 0xf4f4f0)
    W = .86; ax = [(-1.3, .3), (1.35, .3)]
    cab(rt, P, -2.45, -.95, W, 2.0, ax[0], .3, 1.1, .45)
    text_mesh('badge', 'KURO 1T', .07, (0, -2.47, 1.0), M_chrome(), rt, .003)
    plate('plate_f', rt, (0, -2.53, .55), '82바 1213', yellow=True)
    bx = node('box_body', rt, (0, .6, 0))
    pm_ = mat('VH_ParcelBox', 0xf4f4f0, .2, .35)
    for s_ in (-1, 1): box(f'box_side{s_}', (.04, 3.1, 2.0), (s_ * .955, 0, 1.75), pm_, bx)
    box('box_top', (1.95, 3.1, .04), (0, 0, 2.73), pm_, bx)
    box('box_floor', (1.95, 3.1, .06), (0, 0, .78), mat('VH_ParcelFloor', 0x8a8e92, .6, .4), bx)
    box('box_front', (1.95, .04, 2.0), (0, -1.53, 1.75), pm_, bx)
    box('box_inner_light', (1.6, 2.8, .01), (0, 0, 2.7), mat('VH_ParcelLight', 0xf4f8ff, 0, .2, emit=0xf4f8ff, emit_s=2), bx)
    for s in (-1, 1):
        box(f'band{s}', (.006, 3.1, .3), (s * .978, 0, 1.15), mat('VH_ParcelBand', 0x2a5ab0, .2, .35), bx)
        text_mesh(f'side_t{s}', 'KURO 택배', .32, (s * .982, 0, 2.05), mat('VH_ParcelInk', 0x2a5ab0, 0, .4), bx, .004, rot=(PI / 2, 0, s * PI / 2))
        text_mesh(f'side_s{s}', '오늘 주문 내일 도착', .12, (s * .982, 0, 1.6), mat('VH_ParcelInk2', 0x5a5a5a, 0, .4), bx, .003, rot=(PI / 2, 0, s * PI / 2))
    box('rear_frame_top', (1.95, .05, .2), (0, 1.56, 2.65), mat('VH_ParcelFrame', 0xc8ccd0, .7, .35), bx)
    sh = node('shutter', bx, (0, 1.6, 2.55))
    for q in range(17): box(f'slat{q}', (1.76, .02, .1), (0, 0, -.05 - q * .102), mat('VH_Slat', 0xe8e8e4, .6, .35), sh)
    cols = [0xc89a5a, 0xb8884a, 0xd8aa6a]; r_ = random.Random(2)
    for i in range(18):
        x = -.55 + (i % 3) * .55; y = -1.0 + (i // 6) * .8; z = .8 + ((i // 3) % 2) * .45
        rbox(f'parcel{i}', (.45 + r_.uniform(-.08, .05), .5, .4), (x, y + r_.uniform(-.05, .05), z + .2), mat(f'VH_Box{i % 3}', cols[i % 3], 0, .8), bx, .01)
    tr = node('trolley', bx, (.6, 1.1, .75))
    for s in (-1, 1): stick(f'tr_rail{s}', (s * .2, 0, 0), (s * .2, .05, 1.1), .015, M_satin(), tr, 8)
    box('tr_plate', (.45, .3, .02), (0, -.15, .01), M_satin(), tr)
    for s in (-1, 1): box(f'taillamp{s}', (.18, .04, .15), (s * .8, 2.18, .7), M_tail(), rt)
    plate('plate_r', rt, (0, 2.19, .55), '82바 1213', rear=True, yellow=True)
    box('frame', (.9, 3.6, .12), (0, .3, .5), M_blackmatte(), rt)
    wh = []
    for s in (-1, 1):
        wh.append(wheel(f'wheel_f{s}', rt, (s * .76, ax[0][0], ax[0][1]), .3, .19, s, 6, mat('VH_RimSteel', 0xd8d8d4, .6, .4)))
        wh.append(wheel(f'wheel_r{s}', rt, (s * .72, ax[1][0], ax[1][1]), .3, .3, s, 6, mat('VH_RimSteel', 0xd8d8d4, .6, .4)))
    D = 3.0; spin_wheels(wh, D)
    clip(sh, 'open', 'scale', [(0, (1, 1, 1)), (.4, (1, 1, 1)), (1.6, (1, 1, .07)), (3.0, (1, 1, .07))])
    return rt

def van_body(rt, P, L2, H, W=.95, ax=None, nose=.6):
    ax = ax or [(-L2 + .85, .33), (L2 - .85, .33)]
    ys = list(np.linspace(-L2, L2, 70))
    wf = lambda y: W - .06 * (abs(y) / L2) ** 6
    z1 = lambda y: interp([(-L2, .65), (-L2 + .05, .85), (-L2 + .35, 1.0), (-L2 + nose + .1, 1.15), (-L2 + nose + .8, H - .05), (-L2 + nose + 1.1, H), (L2 - .05, H), (L2, H - .15)], y)
    z0b = lambda y: interp([(-L2, .45), (-L2 + .2, .3), (L2 - .2, .3), (L2, .42)], y)
    loft('body', ys, wf, arch_z0(z0b, ax, .4), z1, P, rt, 48, 8.0, 5.0)
    gm = M_glassc()
    plane_uv('windshield', W * 1.8, .75, (0, -L2 + nose + .45, (1.15 + H) / 2), gm, rt, rot=(-.75, 0, 0))
    return ax

def minivan(rt):
    P = paint('VH_Paint_minivan', 0x0e0f12)
    L2 = 2.55; H = 1.98
    ax = van_body(rt, P, L2, H)
    tint = mat('VH_Tint', 0x050608, .3, .03, coat=1)
    for s in (-1, 1):
        for k, (y, w) in enumerate(((-1.15, .4), (-.4, 1.1), (.9, 1.1), (1.95, .6))):
            box(f'win{s}{k}', (.01, w, .48), (s * .953, y, 1.62), tint if k else M_glassc(), rt)
        box(f'belt{s}', (.008, 4.2, .02), (s * .955, .1, 1.36), M_trim(), rt)
        mirror(f'mirror{s}', rt, (s * .93, -1.75, 1.35), s, P)
        box(f'headlamp{s}', (.3, .05, .12), (s * .6, -2.53, .9), M_head(), rt)
        box(f'taillamp{s}', (.1, .04, .5), (s * .88, 2.55, 1.25), M_tail(), rt)
        rbox(f'handle_f{s}', (.02, .14, .03), (s * .96, -1.1, 1.2), M_chrome(), rt, .008)
    rbox('grille', (1.0, .04, .2), (0, -2.55, .75), M_chrome(), rt, .02)
    rbox('bumper_f', (1.8, .1, .16), (0, -2.56, .45), M_trim(), rt, .03)
    rbox('bumper_r', (1.8, .1, .16), (0, 2.56, .45), M_trim(), rt, .03)
    box('rear_win', (1.4, .01, .5), (0, 2.555, 1.6), tint, rt)
    text_mesh('badge', 'KURO', .06, (0, -2.57, .9), M_chrome(), rt, .002)
    plate('plate_f', rt, (0, -2.6, .5), '33러 4949')
    plate('plate_r', rt, (0, 2.6, .7), '33러 4949', rear=True)
    # sliding door (right side)
    sd = node('slide_door', rt, (.96, -.2, 0))
    box('sd_skin', (.02, 1.1, 1.45), (0, 0, 1.05), P, sd)
    box('sd_glass', (.025, .95, .46), (0, 0, 1.6), tint, sd)
    rbox('sd_handle', (.02, .14, .03), (.015, .4, 1.2), M_chrome(), sd, .008)
    box('door_gap', (.01, 1.12, 1.47), (.952, -.2, 1.05), mat('VH_Gap', 0x101012, 0, .8), rt)
    sm = mat('VH_SeatFab', 0x2a2a2e, 0, .8)
    for k, y in enumerate((-1.2, -.2, .7, 1.6)):
        for x in ((-.45, .45) if k == 0 else (-.45, 0, .45)):
            rbox(f'seat{k}{x}', (.42, .45, .1), (x, y, .72), sm, rt, .03)
            rbox(f'seatback{k}{x}', (.42, .1, .55), (x, y + .22, 1.05), sm, rt, .03)
    wh = []
    for s in (-1, 1):
        for k, (ay, az) in enumerate(ax):
            lathe(f'liner{s}{k}', [(.39, -.12), (.41, .12)], (s * .82, ay, az), M_blackmatte(), rt, 24, close_top=False, close_bot=False).rotation_euler = (0, PI / 2, 0)
            wh.append(wheel(f'wheel{s}_{k}', rt, (s * .82, ay, az), .33, .23, s, 6, mat('VH_RimDark', 0x3a3c40, .9, .3)))
    box('under', (1.6, 4.8, .02), (0, 0, .3), M_blackmatte(), rt)
    D = 3.0; spin_wheels(wh, D)
    clip(sd, 'slide', 'location', [(0, (.96, -.2, 0)), (.4, (.96, -.2, 0)), (.8, (1.05, -.2, 0)), (1.8, (1.05, .85, 0)), (3.0, (1.05, .85, 0))])
    return rt

def camper_van(rt):
    P = paint('VH_Paint_camper', 0xf2f0e8)
    L2 = 2.95; H = 2.4
    ax = van_body(rt, P, L2, H, W=1.0, ax=[(-1.9, .35), (1.75, .35)], nose=.7)
    for s in (-1, 1):
        box(f'stripe{s}', (.008, 5.2, .25), (s * 1.004, .2, .85), mat('VH_CamperStripe', 0x2a8a8a, .2, .35, coat=.5), rt)
        for k, y in enumerate((-.4, 1.2)):
            box(f'win{s}{k}', (.01, .8, .5), (s * 1.003, y, 1.75), M_glassc(), rt)
            plane_uv(f'curtain{s}{k}', .35, .45, (s * .97, y - .2, 1.75), mat('VH_CamperCurtain', 0xd8a878, 0, .8, double=True), rt, rot=(0, 0, s * PI / 2))
        mirror(f'mirror{s}', rt, (s * .98, -2.0, 1.45), s, P)
        box(f'headlamp{s}', (.3, .05, .12), (s * .62, -2.93, .9), M_head(), rt)
        box(f'taillamp{s}', (.12, .04, .5), (s * .9, 2.95, 1.3), M_tail(), rt)
    box('door_side', (.012, .8, 1.8), (-1.004, .4, 1.25), mat('VH_CamperDoor', 0xe8e4da, .2, .35), rt)
    rbox('bumper_f', (1.9, .1, .16), (0, -2.96, .45), M_trim(), rt, .03)
    text_mesh('badge', 'KURO CAMPER', .07, (0, -2.97, .78), M_chrome(), rt, .002)
    plate('plate_f', rt, (0, -3.0, .55), '77하 1010')
    plate('plate_r', rt, (0, 2.99, .75), '77하 1010', rear=True)
    stick('ladder_l', (-.5, 2.98, .6), (-.5, 2.98, 2.35), .015, M_satin(), rt, 8); stick('ladder_r', (-.2, 2.98, .6), (-.2, 2.98, 2.35), .015, M_satin(), rt, 8)
    for q in range(6): stick(f'ladder_rung{q}', (-.5, 2.98, .8 + q * .28), (-.2, 2.98, .8 + q * .28), .012, M_satin(), rt, 6)
    br = node('bike_rack', rt, (.3, 3.05, 1.0))
    for s in (-1, 1): stick(f'br_arm{s}', (s * .35, -.05, 0), (s * .35, .25, 0), .02, M_blackmatte(), br, 8)
    for k in range(2):
        torus(f'bike_wheel{k}a', .3, .015, (-.35 + k * .7, .25, 0), M_blackmatte(), br, 24, 6, rot=(0, PI / 2, 0))
    pop = node('pop_roof', rt, (0, .2, H))
    rbox('pop_lid', (1.7, 2.6, .12), (0, 0, .06), mat('VH_PopLid', 0xe8e4da, .2, .35), pop, .04)
    canvas = box('pop_canvas', (1.6, 2.5, .5), (0, .2, H + .25), mat('VH_Canvas', 0x8a7a5a, 0, .8), rt); canvas.scale = (1, 1, .02)
    aw = node('awning', rt, (-1.0, .4, 2.2))
    plane_uv('awning_cloth', 2.4, 2.0, (-1.0, 0, -.15), mat('VH_Awning', 0x2a8a8a, 0, .7, double=True), aw, rot=(PI / 2 - .15, 0, PI / 2))
    for s in (-1, 1): stick(f'aw_pole{s}', (-2.0, s * 1.1, -.3), (-2.0, s * 1.1, -2.2), .015, M_satin(), aw, 8)
    aw.scale = (.02, 1, 1)
    tb = node('camp_table', rt, (-2.0, .4, 0))
    rbox('ct_top', (.8, .6, .03), (0, 0, .7), mat('VH_CampTable', 0xd8c8a8, 0, .5), tb, .01)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'ct_leg{sx}{sy}', (sx * .35, sy * .25, .69), (sx * .38, sy * .27, 0), .012, M_satin(), tb, 6)
    for k, y in enumerate((-.6, .6)):
        ch = node(f'camp_chair{k}', tb, (.0, y + (.2 if k else -.2), 0))
        plane_uv(f'cc{k}_seat', .45, .4, (0, 0, .45), mat('VH_ChairCloth', 0x2a5a8a, 0, .7, double=True), ch, rot=(PI / 2, 0, 0))
        for sx in (-1, 1): stick(f'cc{k}_leg{sx}', (sx * .2, -.2, 0), (sx * .2, .2, .45), .01, M_satin(), ch, 6)
    tb.scale = OFF
    wh = []
    for s in (-1, 1):
        for k, (ay, az) in enumerate(ax):
            lathe(f'liner{s}{k}', [(.41, -.12), (.43, .12)], (s * .86, ay, az), M_blackmatte(), rt, 24, close_top=False, close_bot=False).rotation_euler = (0, PI / 2, 0)
            wh.append(wheel(f'wheel{s}_{k}', rt, (s * .86, ay, az), .35, .24, s, 6))
    box('under', (1.7, 5.6, .02), (0, 0, .3), M_blackmatte(), rt)
    D = 3.0; spin_wheels(wh, D)
    clip(pop, 'camp', 'location', [(0, (0, .2, H)), (.4, (0, .2, H)), (1.2, (0, .2, H + .5)), (3.0, (0, .2, H + .5))])
    clip(canvas, 'camp', 'scale', [(0, (1, 1, .02)), (.4, (1, 1, .02)), (1.2, (1, 1, 1)), (3.0, (1, 1, 1))])
    clip(aw, 'camp', 'scale', [(0, (.02, 1, 1)), (1.0, (.02, 1, 1)), (2.0, (1, 1, 1)), (3.0, (1, 1, 1))])
    clip(tb, 'camp', 'scale', [(0, OFF), (2.0, OFF), (2.4, (1, 1, 1)), (3.0, (1, 1, 1))])
    return rt

_NAMES = {'ka_hd_parcel_truck': parcel_truck, 'ka_hd_minivan': minivan, 'ka_hd_camper_van': camper_van}
ASSETS = {k: _grounded(v) for k, v in _NAMES.items()}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
