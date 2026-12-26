"""Props HD (trucks 2, HD rebuilds of the early toy-like fire truck, garbage truck and food truck) made with the batch-43
vehicle kit: lofted cab with windshield, mirrors, lamps, plates and wheels.
ka_hd_fire_truck: Korean fire engine (about 8.6 m): tall crew cab, side equipment lockers with roll shutters, a turntable
  ladder on the roof, a hose reel, reflective chevrons, a light bar and siren; clips 'drive' (wheels turn, lights flash),
  'ladder' (ladder rises and extends), 'shutters' (locker shutters roll up).
ka_hd_garbage_truck: rear-loader refuse truck (about 7.8 m): green compactor body with ribs, a rear hopper that lifts,
  a bin lifter with a wheelie bin, working lights; clips 'drive', 'lift' (hopper opens, bin tips).
ka_hd_food_truck: 1-ton street food truck (about 5 m): a kitchen box with a side serving hatch and awning, a griddle,
  skewers, a menu board and string lights; clips 'drive', 'open' (hatch and awning rise, lights on).
Every vehicle faces -y.  All names fictional (KURO).  run: python3 a_props_hd_trucks2.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_blackgloss, M_blackmatte
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd43 import (paint, M_glassc, M_trim, M_head, M_drl, M_tail, M_amber, interp, loft, arch_z0, wheel, plate, spin_wheels)

PI = math.pi
OFF = (.001, .001, .001)
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'

def cab(rt, P, y0, y1, W, Hc, ax0, R, ztop_front=1.25, z_base=.5):
    """cabover cab from y0 (front) to y1, half width W, roof height Hc"""
    L = y1 - y0
    loft('cab', list(np.linspace(y0, y1, 30)), lambda y: W - .06 * max(0, (y0 + .25 - y) / .25) ** 2,
         arch_z0(lambda y: z_base, [ax0], R + .05), lambda y: interp([(y0, ztop_front * .85), (y0 + .05, ztop_front), (y0 + .3, ztop_front + .15), (y0 + .9, Hc - .05), (y0 + 1.2, Hc), (y1, Hc)], y), P, rt, 48, 6.0, 5)
    gm = M_glassc()
    plane_uv('windshield', W * 1.75, .75, (0, y0 + .52, (ztop_front + Hc) / 2 + .1), gm, rt, rot=(-.6, 0, 0))
    for s in (-1, 1):
        plane_uv(f'side_win{s}', .6, .6, (s * (W + .002), y0 + 1.0, Hc - .55), gm, rt, rot=(0, 0, s * PI / 2))
        box(f'door_seam{s}', (.004, .006, Hc - z_base - .3), (s * (W + .001), y0 + 1.4, (Hc + z_base) / 2), M_trim(), rt)
        g = node(f'mirror{s}', rt, (s * W, y0 + .45, Hc - .4))
        stick(f'm_arm{s}', (0, 0, 0), (s * .22, -.05, 0), .014, M_trim(), g, 8)
        rbox(f'm_head{s}', (.05, .16, .36), (s * .27, -.05, 0), M_trim(), g, .015)
        box(f'headlamp{s}', (.28, .05, .15), (s * (W - .25), y0 - .01, ztop_front * .55), M_head(), rt)
        box(f'blinker{s}', (.1, .05, .1), (s * (W - .05), y0 - .01, ztop_front * .55), M_amber(), rt)
        stick(f'step{s}', (s * (W - .05), y0 + .7, z_base + .05), (s * (W - .05), y0 + 1.2, z_base + .05), .03, M_satin(), rt, 8)
    rbox('grille', (W * .9, .04, .35), (0, y0 - .02, ztop_front * .6), M_trim(), rt, .02)
    for k in range(5): box(f'grille_bar{k}', (W * .86, .01, .02), (0, y0 - .045, ztop_front * .6 - .14 + k * .07), M_satin(), rt)
    rbox('bumper_f', (W * 2.05, .16, .22), (0, y0 - .03, z_base + .15), mat('VH_BumperGrey', 0x5a5e62, .1, .5), rt, .03)

def fire_truck(rt):
    P = paint('VH_Paint_fire', 0xc8141a)
    W = 1.2; ax = [(-2.7, .5), (1.6, .5), (2.75, .5)]
    cab(rt, P, -4.3, -1.8, W, 2.95, ax[0], .48, 1.4, .65)
    text_mesh('badge', 'KURO 119', .1, (0, -4.33, 1.25), M_chrome(), rt, .003)
    plate('plate_f', rt, (0, -4.37, .62), '119소 0119')
    # body with lockers
    rbox('body', (2.4, 5.9, 2.0), (0, 1.15, 1.75), P, rt, .04)
    shutters = []
    for s in (-1, 1):
        for k in range(4):
            y = -1.2 + k * 1.3
            box(f'locker_frame{s}{k}', (.02, 1.15, 1.5), (s * 1.205, y, 1.75), mat('VH_LockerFrame', 0xb8bcc0, .8, .3), rt)
            sh = node(f'shutter{s}{k}', rt, (s * 1.215, y, 2.5))
            for q in range(14): box(f'sh{s}{k}_{q}', (.012, 1.1, .1), (0, 0, -.05 - q * .102), mat('VH_Shutter', 0xd8dce0, .8, .3), sh)
            shutters.append(sh)
            box(f'locker_inner{s}{k}', (.01, 1.1, 1.45), (s * 1.19, y, 1.75), mat('VH_LockerIn', 0x2a2c30, .3, .5), rt)
            for q in range(3): cyl(f'tool{s}{k}{q}', .05, .5, (s * 1.12, y - .3 + q * .3, 1.2), mat('VH_Tool', (0xf0c020, 0xd8342c, 0x3a3a3e)[q], .4, .4), rt, 12)
        box(f'chevron_band{s}', (.006, 5.9, .18), (s * 1.207, 1.15, .82), mat('VH_Chevron', 0xf0f0e0, .1, .3, emit=0x404030, emit_s=1), rt)
        box(f'white_band{s}', (.006, 2.4, .06), (s * (W + .003), -3.0, 1.0), mat('VH_WhiteBand', 0xf8f8f4, 0, .4), rt)
        text_mesh(f'door_t{s}', '119', .28, (s * (W + .006), -2.6, 1.6), mat('VH_FireInk', 0xf8f8f4, 0, .4), rt, .004, rot=(PI / 2, 0, s * PI / 2))
    # turntable ladder
    tt = node('turntable', rt, (0, 3.3, 2.75))
    cyl('tt_base', .55, .2, (0, 0, 0), M_satin(), tt, 32)
    boom = node('ladder_boom', tt, (0, 0, .25))
    lm = mat('VH_Ladder', 0xd8dce0, .85, .3)
    for sec in range(2):
        ex = node(f'ladder_sec{sec}', boom, (0, 0, 0))
        for s in (-1, 1): box(f'rail{sec}{s}', (.05, 5.8, .08), (s * (.38 - sec * .06), -2.9, .05 + sec * .1), lm, ex)
        for q in range(19): stick(f'rung{sec}_{q}', (-(.36 - sec * .06), -.3 - q * .3, .05 + sec * .1), ((.36 - sec * .06), -.3 - q * .3, .05 + sec * .1), .015, lm, ex, 6)
        if sec == 1: sec1 = ex
    cyl('hose_reel', .35, .3, (0, -1.2, 2.9), mat('VH_Hose', 0xd8c890, 0, .6), rt, 24, rot=(0, PI / 2, 0))
    lb = node('lightbar', rt, (0, -2.6, 2.95))
    rbox('lb_base', (1.8, .3, .06), (0, 0, .03), M_trim(), lb, .02)
    cr = rbox('lb_red', (.8, .26, .12), (-.45, 0, .12), mat('VH_LbRed', 0xff1a2a, 0, .1, emit=0xff1a2a, emit_s=8, alpha=.85), lb, .03)
    cb = rbox('lb_red2', (.8, .26, .12), (.45, 0, .12), mat('VH_LbRed', 0xff1a2a, 0, .1, emit=0xff1a2a, emit_s=8, alpha=.85), lb, .03)
    for s in (-1, 1): box(f'taillamp{s}', (.2, .04, .25), (s * 1.0, 4.11, 1.0), M_tail(), rt)
    plate('plate_r', rt, (0, 4.12, .8), '119소 0119', rear=True)
    box('frame', (1.2, 8.0, .2), (0, .2, .65), M_blackmatte(), rt)
    wh = []
    for s in (-1, 1):
        for k, (ay, az) in enumerate(ax):
            wh.append(wheel(f'wheel{s}_{k}', rt, (s * (1.0 if k == 0 else .95), ay, az), .5, .32 if k == 0 else .5, s, 8, mat('VH_RimSteel', 0xd8d8d4, .6, .4)))
    D = 3.0; spin_wheels(wh, D)
    for o, ph in ((cr, 0), (cb, .25)):
        k = []
        for i in range(6):
            t = i * .5 + ph; k += [(t, (1, 1, 1)), (t + .24, (1, 1, 1)), (t + .25, OFF), (t + .49, OFF)]
        clip(o, 'drive', 'scale', [(0, (1, 1, 1) if ph == 0 else OFF)] + [kk for kk in k if kk[0] <= D])
    clip(tt, 'ladder', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.5, (0, 0, .6)), (3.0, (0, 0, .6))])
    clip(boom, 'ladder', 'rotation_euler', [(0, (0, 0, 0)), (.8, (0, 0, 0)), (2.0, (-.45, 0, 0)), (3.0, (-.45, 0, 0))])
    clip(sec1, 'ladder', 'location', [(0, (0, 0, 0)), (1.8, (0, 0, 0)), (3.0, (0, -3.5, 0))])
    for sh in shutters: clip(sh, 'shutters', 'scale', [(0, (1, 1, 1)), (.4, (1, 1, 1)), (1.6, (1, 1, .08)), (3.0, (1, 1, .08))])
    return rt

def garbage_truck(rt):
    P = paint('VH_Paint_garbage', 0xf2f2ee)
    G = paint('VH_Paint_garbage_g', 0x2a8a4a)
    W = 1.15; ax = [(-2.4, .48), (1.4, .48), (2.5, .48)]
    cab(rt, P, -3.9, -1.7, W, 2.65, ax[0], .46, 1.3, .6)
    text_mesh('badge', 'KURO', .09, (0, -3.93, 1.18), M_chrome(), rt, .003)
    plate('plate_f', rt, (0, -3.97, .6), '88사 4021', yellow=True)
    bd = node('body', rt, (0, 0, 0))
    loft('compactor', list(np.linspace(-1.6, 2.6, 30)), lambda y: 1.18, lambda y: .95, lambda y: interp([(-1.6, 2.8), (2.6, 2.95)], y), G, bd, 40, 8, 5)
    for k in range(9): box(f'rib{k}', (2.42, .08, 1.9), (0, -1.3 + k * .45, 1.9), G, bd)
    for s in (-1, 1):
        text_mesh(f'side_t{s}', '깨끗한 KURO', .25, (s * 1.22, .5, 2.1), mat('VH_GarbInk', 0xffffff, 0, .4), bd, .004, rot=(PI / 2, 0, s * PI / 2))
        box(f'stripe{s}', (.006, 4.0, .1), (s * 1.215, .5, 1.1), mat('VH_GarbStripe', 0xf0c020, .2, .3), bd)
    hp = node('hopper', rt, (0, 2.6, 2.9))
    rbox('hopper_shell', (2.36, 1.5, 2.1), (0, .7, -1.0), G, hp, .05)
    rbox('hopper_mouth', (2.0, .05, .9), (0, 1.46, -1.4), mat('VH_Mouth', 0x1a1a1a, 0, .8), hp, .02)
    for s in (-1, 1):
        box(f'work_light{s}', (.15, .06, .1), (s * .9, 1.47, -.3), M_head(), hp)
        box(f'taillamp{s}', (.18, .04, .25), (s * 1.05, 1.47, -1.7), M_tail(), hp)
        stick(f'grab{s}', (s * 1.0, 1.5, -1.9), (s * 1.0, 1.5, -1.2), .02, M_satin(), hp, 8)
    lifter = node('bin_lifter', hp, (0, 1.55, -2.1))
    box('lifter_bar', (1.2, .1, .1), (0, 0, 0), M_satin(), lifter)
    bin_ = node('bin', lifter, (0, .3, -.2))
    rbox('bin_body', (.6, .7, 1.0), (0, 0, .2), mat('VH_Bin', 0x2a6a3a, 0, .5), bin_, .03)
    rbox('bin_lid', (.62, .72, .05), (0, 0, .72), mat('VH_Bin', 0x2a6a3a, 0, .5), bin_, .02)
    for s in (-1, 1): cyl(f'bin_wheel{s}', .1, .06, (s * .25, .3, -.28), M_blackmatte(), bin_, 16, rot=(0, PI / 2, 0))
    for s in (-1, 1): box(f'step_r{s}', (.5, .3, .05), (s * .8, 4.25, .6), M_satin(), rt)
    box('frame', (1.2, 7.4, .2), (0, .3, .6), M_blackmatte(), rt)
    amber = box('beacon', (.3, .2, .12), (0, -2.2, 2.72), mat('VH_Beacon', 0xff9a20, 0, .1, emit=0xff9a20, emit_s=8), rt)
    wh = []
    for s in (-1, 1):
        for k, (ay, az) in enumerate(ax): wh.append(wheel(f'wheel{s}_{k}', rt, (s * .95, ay, az), .48, .32 if k == 0 else .48, s, 8, mat('VH_RimSteel', 0xd8d8d4, .6, .4)))
    D = 3.0; spin_wheels(wh, D)
    k = []
    for i in range(6): t = i * .5; k += [(t, (1, 1, 1)), (t + .25, OFF)]
    clip(amber, 'drive', 'scale', k + [(D, (1, 1, 1))])
    clip(hp, 'lift', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.5, (-.9, 0, 0)), (2.5, (-.9, 0, 0)), (3.0, (0, 0, 0))])
    clip(bin_, 'lift', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.0, (1.9, 0, 0)), (2.3, (1.9, 0, 0)), (3.0, (0, 0, 0))])
    return rt

def food_truck(rt):
    P = paint('VH_Paint_food', 0xf0c020)
    W = .86; ax = [(-1.3, .3), (1.25, .3)]
    cab(rt, P, -2.45, -.95, W, 2.0, ax[0], .3, 1.1, .45)
    text_mesh('badge', 'KURO 1T', .07, (0, -2.47, 1.0), M_chrome(), rt, .003)
    plate('plate_f', rt, (0, -2.53, .55), '83노 2027', yellow=True)
    kb = node('kitchen', rt, (0, .5, 0))
    rbox('box', (1.9, 2.9, 1.9), (0, 0, 1.7), mat('VH_FoodBox', 0xf4f0e8, 0, .4), kb, .04)
    box('box_stripe', (1.92, 2.92, .2), (0, 0, 1.0), mat('VH_FoodStripe', 0xd8342c, 0, .4), kb)
    box('hatch_frame', (.02, 2.0, .9), (-.955, 0, 1.95), M_satin(), kb)
    box('counter', (.4, 2.0, .04), (-1.1, 0, 1.48), M_satin(), kb)
    box('inside', (.01, 1.95, .85), (-.94, 0, 1.95), mat('VH_FoodInside', 0x3a3a3e, .3, .4), kb)
    box('griddle', (.5, 1.0, .05), (-.7, -.4, 1.5), M_blackmatte(), kb)
    for q in range(10): stick(f'skewer{q}', (-.75, -.8 + q * .08, 1.54), (-.6, -.8 + q * .08, 1.54), .012, mat('VH_Skewer', 0xb8502a, 0, .4, coat=.6), kb, 6)
    for q in range(3): lathe(f'pot{q}', [(0, 0), (.15, 0), (.16, .2), (0, .2)], (-.7, .3 + q * .3, 1.48), M_satin(), kb, 16)
    hatch = node('hatch', kb, (-.96, 0, 2.42))
    box('hatch_door', (.04, 2.0, .9), (0, 0, -.45), mat('VH_FoodBox', 0xf4f0e8, 0, .4), hatch)
    aw = node('awning', kb, (-.96, 0, 2.5))
    plane_uv('awning_cloth', .9, 2.2, (-.45, 0, 0), mat('VH_Awning', 0xd8342c, 0, .7, double=True), aw, rot=(PI / 2, 0, PI / 2))
    menu = _tex('vh_food_menu.jpg', (600, 400), lambda im, d: (d.rectangle([0, 0, 600, 400], fill=(20, 20, 24)), d.text((300, 60), 'KURO 포차트럭', font=ImageFont.truetype(FK, 56), fill=(255, 210, 40), anchor='mm'), [d.text((60, 140 + i * 60), t, font=ImageFont.truetype(FK, 44), fill=(255, 255, 255)) for i, t in enumerate(('닭꼬치  3,000', '어묵  2,000', '떡볶이  4,000', '순대  4,000'))]))
    plane_uv('menu_board', .6, .4, (.952, 0, 1.95), mat('VH_FoodMenu', 0xffffff, 0, .4, tex=menu, emit_tex=True, emit=0xffffff, emit_s=.8), kb, rot=(0, 0, PI / 2))
    text_mesh('box_t', 'KURO 닭꼬치', .25, (-.96, 0, 2.6), mat('VH_FoodInk', 0xd8342c, 0, .4), kb, .004, rot=(PI / 2, 0, -PI / 2))
    lights = node('string_lights', kb, (-1.5, 0, 0))
    bulbs = []
    for q in range(10):
        b = sphere(f'bulb{q}', .03, (0, -1.0 + q * .22, 2.45 - .05 * math.sin(q / 9 * PI)), mat('VH_Bulb', 0xffd080, 0, .2, emit=0xffc060, emit_s=20), lights, 8, 6); bulbs.append(b)
    lights.scale = OFF
    for s in (-1, 1): box(f'taillamp{s}', (.18, .04, .12), (s * .75, 1.97, .7), M_tail(), rt)
    plate('plate_r', rt, (0, 1.98, .55), '83노 2027', rear=True, yellow=True)
    box('frame', (.9, 3.4, .12), (0, .1, .5), M_blackmatte(), rt)
    wh = []
    for s in (-1, 1):
        wh.append(wheel(f'wheel_f{s}', rt, (s * .76, ax[0][0], ax[0][1]), .3, .19, s, 6, mat('VH_RimSteel', 0xd8d8d4, .6, .4)))
        wh.append(wheel(f'wheel_r{s}', rt, (s * .72, ax[1][0], ax[1][1]), .3, .3, s, 6, mat('VH_RimSteel', 0xd8d8d4, .6, .4)))
    D = 3.0; spin_wheels(wh, D)
    clip(hatch, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.4, (0, 1.3, 0)), (3.0, (0, 1.3, 0))])
    aw.rotation_euler = (0, -.25, 0)
    clip(aw, 'open', 'scale', [(0, OFF), (.4, OFF), (1.4, (1, 1, 1)), (3.0, (1, 1, 1))])
    clip(lights, 'open', 'scale', [(0, OFF), (1.4, OFF), (1.45, (1, 1, 1)), (3.0, (1, 1, 1))])
    return rt

_NAMES = {'ka_hd_fire_truck': fire_truck, 'ka_hd_garbage_truck': garbage_truck, 'ka_hd_food_truck': food_truck}
ASSETS = {k: _grounded(v) for k, v in _NAMES.items()}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
