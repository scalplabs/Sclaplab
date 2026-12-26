"""Props HD (vehicles 2, HD rebuilds of the early toy-like ambulance and supercar, plus a chaebol limousine): lofted bodies
with wheel arches, glass cabins, pillars, lamps, mirrors, seams and plates, made with the batch-43 vehicle kit.
ka_hd_luxury_sedan: long black flagship sedan (the chairman's car) with a tall chrome grille, chrome window line,
  rear-seat curtains and footrests; clip 'drive' (wheels turn).
ka_hd_sports_car: low two-door coupe with a wedge nose, side intakes, a rear wing and quad exhausts (original shape);
  clip 'drive'.
ka_hd_ambulance: high-roof van ambulance with reflective stripes, a light bar, rear doors that open on a stretcher,
  oxygen and a cabinet; clips 'drive' (wheels turn, lights flash), 'open' (rear doors open, stretcher slides out).
Every vehicle faces -y.  All names fictional (KURO).  run: python3 a_props_hd_cars2.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np
from a_props_hd1 import node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_blackgloss, M_blackmatte
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_props_hd43 import (paint, M_glassc, M_trim, M_head, M_drl, M_tail, M_amber, interp, loft, arch_z0, greenhouse, wheel,
                          plate, mirror, interior, spin_wheels)

PI = math.pi
OFF = (.001, .001, .001)

def luxury_sedan(rt):
    P = paint('VH_Paint_limo', 0x0a0b0e)
    L2 = 2.7; ax = [(-1.62, .36), (1.58, .36)]
    ys = list(np.linspace(-L2, L2, 80))
    wf = lambda y: .97 - .1 * (abs(y + .05) / L2) ** 4
    z1 = lambda y: interp([(-2.7, .66), (-2.66, .82), (-2.5, .9), (-2.0, .95), (-1.4, 1.0), (1.8, 1.04), (2.4, 1.05), (2.62, .98), (2.7, .8)], y)
    z0b = lambda y: interp([(-2.7, .44), (-2.55, .3), (-2.1, .27), (2.1, .27), (2.55, .31), (2.7, .46)], y)
    loft('body', ys, wf, arch_z0(z0b, ax, .42), z1, P, rt, 52, 4.6, 3.0)
    greenhouse('cabin', -1.3, -.5, 1.25, 1.95, 1.0, 1.52, .92, .74, M_glassc(), rt)
    interior(rt, -1.15, 1.05, 1.0, .85)
    loft('roof', list(np.linspace(-.52, 1.3, 22)), lambda y: .75, lambda y: 1.49, lambda y: interp([(-.52, 1.52), (-.4, 1.535), (1.2, 1.535), (1.3, 1.52)], y) + .003, P, rt, 40, 6, 3)
    for s in (-1, 1):
        tube(f'a_pillar{s}', [(s * .915, -1.28, 1.01), (s * .84, -.9, 1.28), (s * .755, -.52, 1.5)], .03, P, rt, 10)
        tube(f'c_pillar{s}', [(s * .755, 1.28, 1.5), (s * .84, 1.65, 1.26), (s * .915, 1.93, 1.02)], .07, P, rt, 10)
        tube(f'b_pillar{s}', [(s * .925, .25, 1.01), (s * .745, .25, 1.52)], .035, M_trim(), rt, 8)
        tube(f'chrome_dlo{s}', [(s * .925, -1.28, 1.0), (s * .93, 1.9, 1.02)], .012, M_chrome(), rt, 8)
        tube(f'chrome_top{s}', [(s * .76, -.5, 1.515), (s * .76, 1.28, 1.515)], .008, M_chrome(), rt, 6)
        tube(f'sill{s}', [(s * .95, -1.2, .36), (s * .95, 1.2, .36)], .018, M_chrome(), rt, 8)
        for k, y in enumerate((-1.2, .25, 1.75)): box(f'seam{s}_{k}', (.004, .006, .55), (s * (wf(y) - .002), y, .68), M_trim(), rt)
        for k, y in enumerate((-.1, 1.3)): rbox(f'handle{s}_{k}', (.02, .16, .03), (s * (wf(y) + .004), y, .9), M_chrome(), rt, .008)
        mirror(f'mirror{s}', rt, (s * .9, -1.12, 1.04), s, P)
        box(f'headlamp{s}', (.36, .05, .06), (s * .62, -2.62, .84), M_head(), rt, rot=(.35, 0, s * -.15))
        box(f'drl{s}', (.34, .02, .012), (s * .62, -2.64, .8), M_drl(), rt, rot=(.35, 0, s * -.15))
        box(f'taillamp{s}', (.4, .04, .05), (s * .55, 2.66, .92), M_tail(), rt)
        plane_uv(f'curtain{s}', .8, .3, (s * .76, 1.05, 1.26), mat('VH_Curtain', 0xd8ccb0, 0, .8, double=True), rt, rot=(0, 0, s * PI / 2))
    rbox('grille', (.58, .05, .38), (0, -2.66, .72), M_chrome(), rt, .02)
    for k in range(12): box(f'grille_vane{k}', (.012, .02, .34), (-.26 + k * .047, -2.69, .72), M_chrome(), rt)
    box('grille_back', (.54, .02, .34), (0, -2.65, .72), M_trim(), rt)
    rbox('bumper_chrome', (1.5, .04, .04), (0, -2.69, .5), M_chrome(), rt, .015)
    text_mesh('badge', 'KURO', .06, (0, -2.70, .95), M_chrome(), rt, .002)
    text_mesh('badge_r', 'KURO', .05, (0, 2.71, .82), M_chrome(), rt, .002, rot=(PI / 2, 0, PI))
    box('tail_chrome', (1.2, .02, .025), (0, 2.69, .78), M_chrome(), rt)
    plate('plate_f', rt, (0, -2.71, .48), '11가 0001')
    plate('plate_r', rt, (0, 2.712, .64), '11가 0001', rear=True)
    for s in (-1, 1): rbox(f'footrest{s}', (.4, .25, .06), (s * .4, .55, .98), M_trim(), rt, .02)
    wh = []
    for s in (-1, 1):
        for k, (ay, az) in enumerate(ax):
            lathe(f'liner{s}{k}', [(.41, -.12), (.43, .12)], (s * .84, ay, az), M_blackmatte(), rt, 24, close_top=False, close_bot=False).rotation_euler = (0, PI / 2, 0)
            wh.append(wheel(f'wheel{s}_{k}', rt, (s * .84, ay, az), .36, .25, s, 7, mat('VH_RimChrome', 0xd8dce0, 1, .12)))
    box('under', (1.7, 4.9, .02), (0, 0, .26), M_blackmatte(), rt)
    D = 3.0; spin_wheels(wh, D)
    return rt

def sports_car(rt):
    P = paint('VH_Paint_sports', 0xc81a1a)
    L2 = 2.3; ax = [(-1.38, .34), (1.32, .35)]
    ys = list(np.linspace(-L2, L2, 80))
    wf = lambda y: interp([(-2.3, .78), (-1.9, .95), (-1.4, 1.0), (.3, .96), (1.3, 1.03), (1.9, 1.0), (2.3, .88)], y)
    z1 = lambda y: interp([(-2.3, .38), (-2.25, .5), (-1.9, .66), (-1.3, .76), (-.8, .8), (1.3, .86), (1.9, .92), (2.25, .9), (2.3, .7)], y)
    z0b = lambda y: interp([(-2.3, .22), (-2.1, .14), (2.1, .14), (2.3, .26)], y)
    loft('body', ys, wf, arch_z0(z0b, ax, .4), z1, P, rt, 56, 3.8, 2.6)
    greenhouse('cabin', -.95, -.1, .55, 1.4, .79, 1.16, .84, .6, M_glassc(), rt)
    interior(rt, -.8, .45, .6, .74, rows=1)
    loft('roof', list(np.linspace(-.12, .6, 12)), lambda y: .6, lambda y: 1.13, lambda y: interp([(-.12, 1.16), (0, 1.172), (.5, 1.172), (.6, 1.16)], y) + .003, P, rt, 36, 6, 3)
    for s in (-1, 1):
        tube(f'a_pillar{s}', [(s * .84, -.93, .8), (s * .72, -.5, 1.0), (s * .6, -.1, 1.17)], .028, P, rt, 10)
        tube(f'c_pillar{s}', [(s * .6, .58, 1.17), (s * .76, 1.0, .98), (s * .86, 1.38, .82)], .08, P, rt, 10)
        rbox(f'side_intake{s}', (.05, .5, .18), (s * (wf(.9) - .02), .9, .55), M_trim(), rt, .03)
        mirror(f'mirror{s}', rt, (s * .86, -.8, .86), s, P)
        box(f'headlamp{s}', (.4, .05, .03), (s * .58, -2.1, .58), M_head(), rt, rot=(.9, 0, s * -.35))
        box(f'drl{s}', (.38, .015, .01), (s * .58, -2.12, .555), M_drl(), rt, rot=(.9, 0, s * -.35))
        box(f'taillamp{s}', (.55, .03, .03), (s * .45, 2.29, .78), M_tail(), rt)
        for q in range(2): cyl(f'exhaust{s}{q}', .045, .1, (s * (.3 + q * .12), 2.28, .32), M_chrome(), rt, 16, rot=(PI / 2, 0, 0))
    rbox('front_intake', (1.3, .05, .14), (0, -2.26, .3), M_trim(), rt, .03)
    rbox('splitter', (1.6, .2, .02), (0, -2.22, .16), M_blackgloss(), rt, .01)
    rbox('diffuser', (1.4, .2, .12), (0, 2.25, .22), M_trim(), rt, .02)
    for s in (-1, 1): stick(f'wing_post{s}', (s * .55, 2.0, .9), (s * .55, 2.1, 1.12), .02, M_trim(), rt, 8)
    rbox('wing', (1.7, .28, .03), (0, 2.12, 1.14), M_blackgloss(), rt, .01, rot=(-.12, 0, 0))
    text_mesh('badge', 'KURO', .05, (0, -2.0, .7), M_chrome(), rt, .002, rot=(.5, 0, 0))
    plate('plate_r', rt, (0, 2.295, .5), '77허 7777', rear=True)
    wh = []
    for s in (-1, 1):
        for k, (ay, az) in enumerate(ax):
            lathe(f'liner{s}{k}', [(.39, -.13), (.41, .13)], (s * .86, ay, az), M_blackmatte(), rt, 24, close_top=False, close_bot=False).rotation_euler = (0, PI / 2, 0)
            wh.append(wheel(f'wheel{s}_{k}', rt, (s * .86, ay, az), .34 if k == 0 else .35, .26 if k == 0 else .3, s, 10, mat('VH_RimBlack', 0x1a1a1c, .9, .25)))
    box('under', (1.6, 4.3, .02), (0, 0, .15), M_blackmatte(), rt)
    D = 3.0; spin_wheels(wh, D)
    return rt

def ambulance(rt):
    P = paint('VH_Paint_amb', 0xf6f6f4)
    L2 = 2.75; ax = [(-1.75, .37), (1.55, .37)]
    ys = list(np.linspace(-L2, L2, 70))
    wf = lambda y: interp([(-2.75, .9), (-2.4, .98), (2.75, 1.0)], y)
    z1 = lambda y: interp([(-2.75, .62), (-2.6, .9), (-2.3, 1.05), (-1.6, 1.5), (-1.3, 2.4), (-1.1, 2.62), (2.7, 2.62), (2.75, 2.5)], y)
    z0b = lambda y: interp([(-2.75, .45), (-2.6, .32), (2.6, .32), (2.75, .42)], y)
    loft('body', ys, wf, arch_z0(z0b, ax, .44), z1, P, rt, 48, 8.0, 6.0, cap=False)
    box('front_cap', (1.82, .03, .2), (0, -2.745, .535), P, rt)
    box('cabin_wall', (1.9, .04, 1.9), (0, -1.0, 1.55), mat('VH_AmbInner', 0xdfe4e6, 0, .6, double=True), rt)
    box('inner_ceiling', (1.85, 3.7, .02), (0, .9, 2.58), mat('VH_AmbInner', 0xdfe4e6, 0, .6, double=True), rt)
    loft('windshield', list(np.linspace(-2.2, -1.42, 10)), lambda y: .9, lambda y: interp([(-2.2, 1.12), (-1.42, 1.55)], y), lambda y: interp([(-2.2, 1.16), (-1.42, 2.3)], y), M_glassc(), rt, 24, 8, 2)
    for s in (-1, 1):
        box(f'side_win{s}', (.02, .6, .45), (s * (wf(-1.2) + .002), -1.2, 1.55), M_glassc(), rt)
        box(f'stripe_r{s}', (.006, 4.6, .12), (s * (wf(0) + .004), .3, .95), mat('VH_AmbRed', 0xd81a1a, .2, .3, coat=1), rt)
        box(f'stripe_y{s}', (.006, 4.6, .06), (s * (wf(0) + .005), .3, .82), mat('VH_AmbYellow', 0xf0d020, .2, .3, emit=0x403000, emit_s=1), rt)
        text_mesh(f'side_t{s}', '119 구급', .2, (s * (wf(0) + .008), .6, 1.45), mat('VH_AmbInk', 0xd81a1a, 0, .4), rt, .003, rot=(PI / 2, 0, s * PI / 2))
        mirror(f'mirror{s}', rt, (s * .95, -1.6, 1.5), s, P)
        box(f'headlamp{s}', (.3, .05, .12), (s * .6, -2.72, .82), M_head(), rt)
        box(f'taillamp{s}', (.12, .04, .5), (s * .88, 2.76, 1.2), M_tail(), rt)
    rbox('grille', (.9, .04, .25), (0, -2.74, .62), M_trim(), rt, .02)
    rbox('bumper', (1.9, .1, .16), (0, -2.76, .42), M_blackmatte(), rt, .03)
    rbox('bumper_r', (1.9, .1, .16), (0, 2.78, .44), M_blackmatte(), rt, .03)
    text_mesh('hood_t', 'AMBULANCE', .1, (0, -2.0, 1.11), mat('VH_AmbInk', 0xd81a1a, 0, .4), rt, .002, rot=(.45, 0, PI))
    plate('plate_f', rt, (0, -2.81, .46), '119가 1199')
    plate('plate_r', rt, (0, 2.835, .62), '119가 1199', rear=True)
    lb = node('lightbar', rt, (0, -1.0, 2.62))
    rbox('lb_base', (1.4, .3, .06), (0, 0, .03), M_trim(), lb, .02)
    cr = rbox('lb_red', (.62, .26, .1), (-.35, 0, .1), mat('VH_LbRed', 0xff1a2a, 0, .1, emit=0xff1a2a, emit_s=8, alpha=.85), lb, .03)
    cb = rbox('lb_blue', (.62, .26, .1), (.35, 0, .1), mat('VH_LbBlue', 0x1a5aff, 0, .1, emit=0x1a5aff, emit_s=8, alpha=.85), lb, .03)
    for s in (-1, 1):
        box(f'rear_beacon{s}', (.15, .1, .1), (s * .8, 2.7, 2.55), mat('VH_LbRed', 0xff1a2a, 0, .1, emit=0xff1a2a, emit_s=8), rt)
    # interior (rear box)
    box('floor_in', (1.8, 3.4, .04), (0, 1.1, .62), mat('VH_AmbFloor', 0x8a9aa0, 0, .6), rt)
    st = node('stretcher', rt, (-.2, 1.2, .64))
    rbox('st_mattress', (.55, 1.9, .1), (0, 0, .35), mat('VH_Mattress', 0xd8a020, 0, .7), st, .03)
    box('st_frame', (.58, 1.95, .04), (0, 0, .28), M_satin(), st)
    for sy in (-.8, .8): stick(f'st_leg{sy}', (0, sy, .28), (0, sy, .05), .02, M_satin(), st, 8)
    for q in range(2): cyl(f'oxygen{q}', .08, .7, (.75, .2 + q * .2, .64), mat('VH_O2', 0x2a8a3a, .4, .35), rt, 16)
    rbox('cabinet', (.35, 1.6, 1.4), (.72, 1.6, 1.4), mat('VH_Cab', 0xe8eaec, 0, .4), rt, .02)
    lt = box('rear_light', (1.5, 2.6, .02), (0, 1.1, 2.55), mat('VH_RearLight', 0xf4f8ff, 0, .2, emit=0xf4f8ff, emit_s=3), rt)
    doors = []
    for s in (-1, 1):
        dg = node(f'rear_door{s}', rt, (s * .95, 2.76, .4))
        box(f'rd_panel{s}', (.94, .05, 2.0), (-s * .47, 0, 1.0), P, dg)
        box(f'rd_glass{s}', (.6, .055, .45), (-s * .47, 0, 1.55), M_glassc(), dg)
        box(f'rd_stripe{s}', (.94, .056, .12), (-s * .47, 0, .55), mat('VH_AmbRed', 0xd81a1a, .2, .3, coat=1), dg)
        doors.append((dg, s))
    wh = []
    for s in (-1, 1):
        for k, (ay, az) in enumerate(ax):
            lathe(f'liner{s}{k}', [(.43, -.13), (.45, .13)], (s * .86, ay, az), M_blackmatte(), rt, 24, close_top=False, close_bot=False).rotation_euler = (0, PI / 2, 0)
            wh.append(wheel(f'wheel{s}_{k}', rt, (s * .86, ay, az), .37, .24, s, 6))
    box('under', (1.7, 5.2, .02), (0, 0, .33), M_blackmatte(), rt)
    D = 3.0; spin_wheels(wh, D)
    for o, ph in ((cr, 0), (cb, .25)):
        k = []
        for i in range(6):
            t = i * .5 + ph; k += [(t, (1, 1, 1)), (t + .24, (1, 1, 1)), (t + .25, OFF), (t + .49, OFF)]
        clip(o, 'drive', 'scale', [(0, (1, 1, 1) if ph == 0 else OFF)] + [kk for kk in k if kk[0] <= D])
    for dg, s in doors: clip(dg, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.4, (0, 0, -s * 1.6)), (3.0, (0, 0, -s * 1.6))])
    clip(st, 'open', 'location', [(0, (-.2, 1.2, .64)), (1.4, (-.2, 1.2, .64)), (2.6, (-.2, 2.6, .64)), (3.0, (-.2, 2.6, .64))])
    return rt

_NAMES = {'ka_hd_luxury_sedan': luxury_sedan, 'ka_hd_sports_car': sports_car, 'ka_hd_ambulance': ambulance}
ASSETS = {k: _grounded(v) for k, v in _NAMES.items()}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
