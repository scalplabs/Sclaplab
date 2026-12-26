"""Walk-in sets: apartment corridor and an emergency stairwell, two classic confrontation spots.
ka_set_apt_corridor: Korean apartment floor (about 14 x 6 m): an elevator hall with two lift doors, a floor sign and call
  buttons, a corridor with four unit doors (number plates, digital door locks, peepholes, doormats, delivery boxes and
  shoes outside one door), a fire hose cabinet, motion-sensor ceiling lights, a window at the end and a door to the
  stairwell.  Clips: 'illuminate' (sensor lights pop on one after another), 'doorlock' (keypad lights and the door of
  1203 swings open), 'elevator' (lift doors open).
ka_set_stairwell: emergency stairwell (about 6 x 3 m in plan, two flights per floor over two floors): concrete flights
  with steel handrails, landings, an exit sign, a fire door with a push bar, a floor number painted on the wall, a
  flickering wall lamp, pipes and a mop bucket.  Clips: 'illuminate', 'flicker', 'door' (fire door opens).
All names fictional (KURO).  run: python3 a_set_apt_stairs.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex

PI = math.pi
OFF = (.001, .001, .001)
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'

def unit_door(name, parent, loc, rz, num, lights):
    g = node(name, parent, loc, (0, 0, rz))
    fm = mat('AC_DoorFrame', 0x5a4a3e, .3, .4)
    box(f'{name}_frame_l', (.08, .14, 2.15), (-.5, 0, 1.075), fm, g); box(f'{name}_frame_r', (.08, .14, 2.15), (.5, 0, 1.075), fm, g)
    box(f'{name}_frame_t', (1.08, .14, .08), (0, 0, 2.15), fm, g)
    hinge = node(f'{name}_hinge', g, (-.46, -.02, 0))
    box(f'{name}_leaf', (.92, .05, 2.1), (.46, 0, 1.05), mat('AC_DoorLeaf', 0x6a5a4e, .4, .35, coat=.3), hinge)
    for z in (.5, 1.6): box(f'{name}_panel{z}', (.7, .01, .55), (.46, -.03, z), mat('AC_DoorPanel', 0x5e4e42, .4, .35), hinge)
    dl = node(f'{name}_lock', hinge, (.8, -.04, 1.05))
    rbox(f'{name}_lock_body', (.08, .04, .3), (0, 0, 0), M_blackgloss(), dl, .01)
    kp = box(f'{name}_keypad', (.06, .005, .1), (0, -.022, .04), glow('AC_Keypad', 0x5ab8ff, 6), dl); kp.scale = OFF; lights.append(kp)
    stick(f'{name}_handle', (0, -.04, -.1), (-.12, -.04, -.1), .012, M_satin(), dl, 8)
    cyl(f'{name}_peep', .012, .03, (.46, -.035, 1.55), M_chrome(), hinge, 12, rot=(PI / 2, 0, 0))
    sign(f'{name}_plate', [num], .22, .1, (0, -.075, 2.32), (30, 34, 40), (240, 240, 240), g, res=(300, 140), emit=.2)
    box(f'{name}_mat', (.8, .5, .015), (0, -.4, .008), mat('AC_Doormat', 0x5a4a3a, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1.5), g)
    return g, hinge

def apt_corridor(rt):
    X0, X1, Y0, Y1, H = -7, 7, -1.2, 1.2, 2.5
    tm = mat('AC_Tile', 0xffffff, 0, .3, tex=_tex('ac_tile.jpg', (512, 512), tile_tex((206, 200, 190), (170, 166, 158), 4)), coat=.4)
    uv_box(box('floor', (X1 - X0 + 3, Y1 - Y0 + 3.6, .04), (-1.5, 1.2, -.02), tm, rt), 1.2)
    box('ceiling', (X1 - X0 + 3, Y1 - Y0 + 3.6, .04), (-1.5, 1.2, H + .02), mat('AC_Ceil', 0xf2f2f0, 0, .9), rt)
    wm = mat('AC_Wall', 0xe6e2da, 0, .75)
    wall('w_south', (X0, Y0), (X1, Y0), rt, z1=H, m=wm, t=.15)
    wall('w_north', (X0 + 3.5, Y1), (X1, Y1), rt, z1=H, m=wm, t=.15)
    wall('w_east', (X1, Y0), (X1, Y1), rt, [(.6, 1.8, .9, 2.0)], z1=H, m=wm, t=.15)
    box('win_glass', (.03, 1.2, 1.1), (X1, 0, 1.45), mat('AC_WinGlass', 0xd8e4ea, 0, .02, transm=.9, alpha=.15), rt)
    # elevator hall (west, widened north)
    wall('w_hall_n', (X0, Y1 + 3.6), (X0 + 3.5, Y1 + 3.6), rt, z1=H, m=wm, t=.15)
    wall('w_hall_w', (X0, Y0), (X0, Y1 + 3.6), rt, z1=H, m=wm, t=.15)
    wall('w_hall_e', (X0 + 3.5, Y1), (X0 + 3.5, Y1 + 3.6), rt, z1=H, m=wm, t=.15)
    lifts = []
    for k, x in enumerate((-6.2, -4.3)):
        g = node(f'lift{k}', rt, (x, Y1 + 3.5, 0))
        box(f'lift{k}_frame', (1.3, .1, 2.3), (0, 0, 1.15), M_satin(), g)
        box(f'lift{k}_inside', (1.0, .05, 2.1), (0, .04, 1.05), mat('AC_LiftIn', 0xa8acb0, .7, .3), g)
        dl = []
        for s in (-1, 1):
            d = node(f'lift{k}_door{s}', g, (s * .25, -.06, 0))
            box(f'lift{k}_leaf{s}', (.5, .03, 2.1), (0, 0, 1.05), mat('AC_LiftDoor', 0xc8ccd0, .9, .2), d); dl.append((d, s))
        lifts.append(dl)
        rbox(f'lift{k}_btn', (.1, .03, .2), (.8, -.06, 1.1), M_satin(), g, .01)
        sign(f'lift{k}_floor', ['12'], .2, .1, (0, -.11, 2.45), (10, 10, 12), (255, 60, 40), g, res=(200, 100), emit=2.0)
    sign('floor_sign', ['12F'], .6, .35, (X0 + .09, Y1 + 1.6, 1.7), (40, 60, 90), (255, 255, 255), rt, rot=(0, 0, PI / 2), res=(400, 240), emit=.3)
    # unit doors on the south wall
    lights = []
    hinges = {}
    for k, (x, num) in enumerate(((-2.0, '1201'), (.8, '1202'), (3.6, '1203'), (6.0, '1204'))):
        g, h = unit_door(f'unit{k}', rt, (x, Y0 + .08, 0), PI, num, lights)
        hinges[num] = h
    # parcels + shoes at 1202
    for q in range(3): rbox(f'parcel{q}', (.4 - q * .06, .3, .25 - q * .03), (.6 + q * .1, -.65, .13 + q * .24), mat(f'AC_Parcel{q}', (0xc89a5a, 0xb8884a, 0xd8aa6a)[q], 0, .8), rt, .01)
    for q in range(4): rbox(f'shoe{q}', (.1, .26, .08), (1.2 + q * .14, -.75, .04), mat(f'AC_Shoe{q}', (0x1a1a1a, 0xf4f4f0, 0x8a2a2a, 0x2a4a8a)[q], 0, .4), rt, .03)
    fh = node('fire_cabinet', rt, (5.0, Y1 - .1, 0))
    rbox('fh_box', (.7, .2, .9), (0, 0, 1.0), mat('AC_FireRed', 0xc8141a, .3, .35), fh, .01)
    sign('fh_label', ['소화전'], .4, .12, (0, -.105, 1.3), (200, 20, 26), (255, 255, 255), fh, res=(300, 90), emit=.3)
    sd = node('stair_door', rt, (-1.2, Y1 - .08, 0))
    box('sd_leaf', (.95, .06, 2.1), (0, 0, 1.05), mat('AC_FireDoor', 0x7a7e82, .7, .4), sd)
    stick('sd_bar', (-.35, -.05, 1.0), (.35, -.05, 1.0), .015, M_satin(), sd, 8)
    sign('exit_sign', ['비상구 EXIT'], .5, .16, (-1.2, Y1 - .085, 2.3), (20, 150, 70), (255, 255, 255), rt, res=(400, 130), emit=3.0)
    sens = []
    for k, x in enumerate((-5.3, -3.0, -.3, 2.4, 5.2)):
        cyl(f'sensor_light_base{k}', .14, .02, (x, 0 if x > -3.5 else 1.5, H - .01), mat('AC_LampBase', 0xf4f4f2, 0, .4), rt, 20)
        g = cyl(f'sensor_light{k}', .12, .02, (x, 0 if x > -3.5 else 1.5, H - .03), glow('AC_Lamp', 0xfff0d8, 30), rt, 20); g.scale = OFF; sens.append(g)
    D_ = 4.0
    for k, g in enumerate(sens):
        t0 = .3 + k * .35
        clip(g, 'illuminate', 'scale', [(0, OFF), (t0, OFF), (t0 + .02, (1, 1, 1)), (D_, (1, 1, 1))])
    k1203 = lights[2]
    clip(k1203, 'doorlock', 'scale', [(0, OFF), (.3, OFF), (.32, (1, 1, 1)), (1.4, (1, 1, 1)), (1.42, OFF), (D_, OFF)])
    clip(hinges['1203'], 'doorlock', 'rotation_euler', [(0, (0, 0, 0)), (1.5, (0, 0, 0)), (2.6, (0, 0, -1.4)), (D_, (0, 0, -1.4))])
    for dl in lifts:
        for d, s in dl:
            p0 = tuple(d.location)
            clip(d, 'elevator', 'location', [(0, p0), (.5, p0), (1.5, (p0[0] + s * .45, p0[1], 0)), (D_, (p0[0] + s * .45, p0[1], 0))])
    return rt

def stairwell(rt):
    W, D, FH = 2.6, 6.0, 2.8          # stair core inner width (x), depth (y), floor height
    cm = mat('SW_Concrete', 0xffffff, 0, .8, tex='concrete_col.jpg')
    wm = mat('SW_Wall', 0xd8d4cc, 0, .85)
    rail = mat('SW_Rail', 0x3a6a8a, .6, .4)
    for nm, sz, lc in (('w_w', (.2, D + .4, 2 * FH + .5), (-W / 2 - .1, 0, FH)), ('w_e', (.2, D + .4, 2 * FH + .5), (W / 2 + .1, 0, FH)),
                       ('w_n', (W + .4, .2, 2 * FH + .5), (0, D / 2 + .1, FH)), ('w_s', (W + .4, .2, 2 * FH + .5), (0, -D / 2 - .1, FH))):
        uv_box(box(nm, sz, lc, wm, rt), 1.5)
    box('w_s_door_cut', (1.0, .22, 2.1), (-.65, -D / 2 - .1, 1.05), mat('SW_DoorVoid', 0x101012, 0, .9), rt)
    flights = []
    nsteps = 9; rise = FH / 2 / nsteps; run = .28
    for fl in range(2):
        z0 = fl * FH
        uv_box(box(f'landing_s{fl}', (W, 1.4, .2), (0, -D / 2 + .7, z0 - .1), cm, rt), 1.0)
        uv_box(box(f'landing_n{fl}', (W, 1.3, .2), (0, D / 2 - .65, z0 + FH / 2 - .1), cm, rt), 1.0)
        for half, (x, y0, dz, dirn) in enumerate(((-.65, -D / 2 + 1.4, z0, 1), (.65, D / 2 - 1.3, z0 + FH / 2, -1))):
            for q in range(nsteps):
                uv_box(box(f'step{fl}{half}_{q}', (1.25, run, rise * (q + 1)), (x, y0 + dirn * (q + .5) * run, dz + rise * (q + 1) / 2), cm, rt), .8)
            # handrail
            yA, yB = y0, y0 + dirn * nsteps * run
            stick(f'rail{fl}{half}', (x - dirn * .0 + (.6 if half == 0 else -.6), yA, dz + .9), ((.6 if half == 0 else -.6) + x, yB, dz + FH / 2 + .9), .025, rail, rt, 10)
            for q in range(0, nsteps, 3):
                yy = y0 + dirn * (q + .5) * run
                stick(f'baluster{fl}{half}_{q}', ((.6 if half == 0 else -.6) + x, yy, dz + rise * (q + 1)), ((.6 if half == 0 else -.6) + x, yy, dz + rise * (q + 1) + .9), .015, rail, rt, 6)
    uv_box(box('landing_top', (W, 1.4, .2), (0, -D / 2 + .7, 2 * FH - .1), cm, rt), 1.0)
    # wall graphics
    for fl, txt in enumerate(('1F', '2F')):
        sign(f'floor_no{fl}', [txt], .6, .45, (W / 2 - .005, -D / 2 + .7, fl * FH + 1.5), (216, 212, 204), (40, 90, 160), rt, rot=(0, 0, -PI / 2), res=(300, 220), emit=0)
    exit_s = sign('exit_sign', ['비상구 EXIT'], .5, .16, (-.65, -D / 2 + .005, 2.3), (20, 150, 70), (255, 255, 255), rt, rot=(0, 0, PI), res=(400, 130), emit=3.0)
    fd = node('fire_door', rt, (-1.15, -D / 2 + .02, 0))
    box('fd_leaf', (1.0, .06, 2.1), (.5, 0, 1.05), mat('SW_FireDoor', 0x7a7e82, .7, .4), fd)
    stick('fd_bar', (.15, .05, 1.0), (.85, .05, 1.0), .02, M_satin(), fd, 8)
    for q in range(3): stick(f'pipe{q}', (W / 2 - .12, D / 2 - .15 - q * .12, 0), (W / 2 - .12, D / 2 - .15 - q * .12, 2 * FH), .04 - q * .008, mat(f'SW_Pipe{q}', (0xc8141a, 0x8a8e92, 0x8a8e92)[q], .5, .4), rt, 12)
    mb = node('mop_bucket', rt, (.9, -D / 2 + .5, 0))
    cyl('mb_bucket', .18, .32, (0, 0, 0), mat('SW_Bucket', 0x2a6ac8, 0, .5), mb, 20)
    stick('mop_stick', (0, 0, .2), (.1, .25, 1.3), .015, mat('SW_MopStick', 0xd8c890, 0, .6), mb, 8)
    lamps = []
    for k, (x, y, z) in enumerate(((-W / 2 + .05, -D / 2 + .7, 2.3), (W / 2 - .05, D / 2 - .65, FH / 2 + 2.2), (-W / 2 + .05, -D / 2 + .7, FH + 2.3))):
        box(f'wall_lamp_base{k}', (.06, .3, .14), (x, y, z), mat('SW_LampBase', 0xe8e8e4, 0, .4), rt)
        g = box(f'wall_lamp{k}', (.07, .26, .1), (x + (.01 if x < 0 else -.01), y, z), glow('SW_Lamp', 0xf4f0e4, 8), rt); lamps.append(g)
    D_ = 4.0
    for k, g in enumerate(lamps): clip(g, 'illuminate', 'scale', [(0, OFF), (.4 + k * .3, OFF), (.42 + k * .3, (1, 1, 1)), (D_, (1, 1, 1))])
    fk = []
    r_ = random.Random(6)
    t = 0
    while t < D_:
        on = r_.random() > .3; fk.append((t, (1, 1, 1) if on else OFF)); t += r_.uniform(.05, .4)
    clip(lamps[1], 'flicker', 'scale', fk + [(D_, (1, 1, 1))])
    clip(fd, 'door', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.3, (0, 0, -1.5)), (D_, (0, 0, -1.5))])
    return rt

for f in (apt_corridor, stairwell): f.keep_origin = True
ASSETS = {'ka_set_apt_corridor': apt_corridor, 'ka_set_stairwell': stairwell}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
