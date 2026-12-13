"""Batch 7: interior room sets (cutaways: floor + back/side walls, open front -Y, no ceiling unless noted).
run: python3 a_rooms.py [name ...]
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furn import *

TEAL, MAG = 0x15aba4, 0xdb078f

def floor(name, W, D, m, rt, uv=1.0, t=.06):
    f = box(name, (W, D, t), (0, 0, -t / 2), m, rt); uv_box(f, uv); return f

# ------------------------------------------------------------ one-room flat at night (원룸)
def room_oneroom(rt):
    W, D, H, t = 4.2, 5.0, 2.5, .12
    wp = M_paint('WallBeige', 0xe8e0d2); night = mat('NightWindow', 0x0d1830, 0, .1, emit=0x1b2a55, emit_s=.6, coat=1)
    floor('floor', W, D, M_oak(), rt, 1.2)
    mb = MB()
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [(.6, 1.8, .8, 1.4)], 0)
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, [], 0)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [(-1.4, .85, 0, 2.05)], 0)
    baseboard(mb, W, D, 1)
    door_frame(mb, 'y', W / 2, -1.4, .85, 2.05, 1)
    mb.done('walls', [wp, M_fw()], rt, uv=1.0)
    w = MB(); window(w, 'x', D / 2, .6, 1.8, .8, 1.4, 0, 1); w.done('window', [night, M_fw()], rt, uv=0)
    # city lights seen through the window
    rnd = random.Random(3); lt = MB()
    for k in range(40):
        lt.box((.03, .005, .04), (.6 + rnd.uniform(-.8, .8), D / 2 + .03, rnd.uniform(.85, 1.6)), 0)
    lt.done('city_lights', [mat('CityLights', 0xffd9a0, 0, .5, emit=0xffc070, emit_s=3)], rt, uv=0)
    rod = cyl('curtain_rod', .012, 2.6, (-.7, D / 2 - .14, 2.3), M_steel(), rt, 12, rot=(0, math.pi / 2, 0))
    cur = M_fab('CurtainGrey', 0xb9b4aa)
    curtain('curtain_l', .55, 2.25, cur, rt, (-.85, D / 2 - .16, .02))
    curtain('curtain_r', .55, 2.25, cur, rt, (1.35, D / 2 - .16, .02))
    door_leaf(rt, 'door', 'y', W / 2, -1.4, .85, 2.05, M_paint('DoorWhite', 0xf1efe9, .45), side=-1, swing=-1)
    # kitchenette on the left wall
    k = MB(); x0 = -W / 2 + t / 2
    k.box((.6, 1.8, .85), (x0 + .3, -.3, .425), 0)
    k.box((.62, 1.82, .04), (x0 + .31, -.3, .87), 1)
    k.box((.4, .45, .12), (x0 + .32, -.65, .82), 2)          # sink
    for yy in (.15, .38): k.cyl(.09, .01, (x0 + .32, yy, .89), 3, n=24)
    k.box((.35, 1.8, .7), (x0 + .175, -.3, 1.85), 0)       # upper cabinets
    for yy in (-.75, -.3, .15): k.box((.01, .43, .66), (x0 + .355, yy, 1.85), 4)
    for yy in (-1.0, -.4, .2): k.box((.01, .55, .78), (x0 + .605, yy, .43), 4)
    k.box((.55, .55, .85), (x0 + .3, -1.55, .425), 5)        # small fridge
    k.box((.01, .03, .3), (x0 + .58, -1.33, .6), 3)
    tap = k.cyl(.012, .22, (x0 + .12, -.65, .89), 3, n=10)
    k.done('kitchenette', [M_paint('CabinetWhite', 0xf3f1ec, .5), mat('Counter', 0xffffff, 0, .35, tex='marble_white_col.jpg'),
                           mat('SinkSteel', 0x9aa0a6, 1, .3), M_steel(), M_paint('CabinetLine', 0xd9d5cc), M_paint('FridgeWhite', 0xeeeeea, .3)], rt, uv=0)
    lamp = cyl('ceiling_cord', .004, .6, (0, .2, H - .6), M_fd(), rt, 8)
    sh = lathe('pendant', [(0, .0), (.17, .0), (.14, .08), (.04, .2), (0, .22)], (0, .2, H - .82), mat('PendantShade', 0x2b2b2b, .2, .5, double=True), rt, 32, close_bot=False)
    sphere('bulb', .04, (0, .2, H - .8), mat('Bulb', 0xfff4dd, 0, .2, emit=0xffd9a0, emit_s=8), rt, 16, 8)

# ------------------------------------------------------------ meeting room (회의실)
def room_meeting(rt):
    W, D, H, t = 7.0, 5.2, 2.8, .12
    floor('floor', W, D, T('carpet_gray'), rt, 1.5)
    mb = MB()
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [], 0)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [], 0)
    baseboard(mb, W, D, 1, sides=('b', 'r'))
    mb.done('walls', [M_paint('WallWhite', 0xf0efec), M_paint('Skirting', 0x555a60)], rt, uv=1.0)
    g = MB()                                            # glass partition on the left
    for yy in [-D / 2 + k * D / 4 for k in range(5)]: g.box((.06, .06, H), (-W / 2, yy, H / 2), 1)
    g.box((.06, D, .08), (-W / 2, 0, H - .04), 1); g.box((.06, D, .08), (-W / 2, 0, .04), 1)
    g.box((.02, D, H - .16), (-W / 2, 0, H / 2), 0)
    g.box((.025, D, .25), (-W / 2, 0, 1.25), 2)          # frosted band
    g.done('glass_wall', [M_clear(), M_fd(), mat('Frosted', 0xffffff, 0, .4, alpha=.7)], rt, uv=0)
    box('tv_body', (1.9, .06, 1.1), (0, D / 2 - .1, 1.55), mat('TVBlack', 0x111214, .3, .35), rt, bev=.005)
    screen_plane('screen', 1.84, 1.04, (0, D / 2 - .135, 1.55), rt)
    box('whiteboard', (.03, 2.4, 1.2), (W / 2 - .08, .4, 1.5), mat('Whiteboard', 0xfbfbfb, 0, .15, coat=1), rt, bev=.005)
    box('wb_tray', (.08, 2.0, .03), (W / 2 - .12, .4, .88), M_steel(), rt)
    t_ = MB()
    table(t_, 0, 0, 3.6, 1.3, .74, 0, 1, leg=.07)
    t_.done('table', [mat('TableWhite', 0xf2f2f0, 0, .3), mat('TableLeg', 0x2d2f33, .6, .4)], rt, uv=1.0)
    c = MB()
    for i, x in enumerate((-1.2, -.4, .4, 1.2)):
        chair(c, x, -.95, math.pi, 0, 1); chair(c, x, .95, 0, 0, 1)
    chair(c, -2.15, 0, math.pi / 2, 0, 1)
    c.done('chairs', [mat('ChairFabric', 0x2a3a4a, 0, .85, tex='fabric_gray_col.jpg'), mat('ChairLeg', 0x1c1c1e, .6, .35)], rt, uv=.5)
    for x in (-1.2, 0, 1.2): box(f'laptop_dummy{x}', (.32, .22, .015), (x, -.3, .755), mat('Alu', 0xc9ccd1, 1, .3), rt, bev=.003)

# ------------------------------------------------------------ classroom (교실)
def room_classroom(rt):
    W, D, H, t = 8.0, 7.0, 3.0, .14
    floor('floor', W, D, M_oak(), rt, 1.2)
    wp = M_paint('WallCream', 0xeee8d8)
    mb = MB()
    wins = [(-2.2, 1.6, .9, 1.6), (0, 1.6, .9, 1.6), (2.2, 1.6, .9, 1.6)]
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [], 0)
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, wins, 0)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [(-2.3, .9, 0, 2.1)], 0)
    mb.box((W, .02, .9), (0, D / 2 - t / 2 - .01, .45), 1)    # wainscot
    mb.box((.02, D, .9), (W / 2 - t / 2 - .01, 0, .45), 1)
    door_frame(mb, 'y', W / 2, -2.3, .9, 2.1, 2)
    mb.done('walls', [wp, M_paint('Wainscot', 0x9db7a7), M_oak()], rt, uv=1.0)
    w = MB()
    for (uc, ww, zb, hh) in wins: window(w, 'y', -W / 2, uc, ww, zb, hh, 0, 1)
    w.done('windows', [M_glass(), M_fw()], rt, uv=0)
    door_leaf(rt, 'door', 'y', W / 2, -2.3, .9, 2.1, M_oak(), side=-1, swing=-1)
    fr = box('board_frame', (4.2, .05, 1.35), (0, D / 2 - .1, 1.6), M_oak(), rt, bev=.005)
    b = mesh_obj('chalkboard', [(-2, 0, -.6), (2, 0, -.6), (2, 0, .6), (-2, 0, .6)], [(0, 1, 2, 3)], mat('Chalkboard', 0x24413a, 0, .85), rt)
    uv_plane(b, 'y'); b.location = (0, D / 2 - .13, 1.6)
    box('chalk_tray', (4.0, .1, .03), (0, D / 2 - .16, .92), M_oak(), rt)
    for i, x in enumerate((-.6, -.5, .3)): cyl(f'chalk{i}', .006, .08, (x, D / 2 - .16, .945), mat('Chalk', 0xf8f8f8, 0, .9), rt, 8, rot=(0, math.pi / 2, 0))
    cyl('clock_body', .17, .05, (0, D / 2 - .07, 2.6), mat('ClockWhite', 0xf5f5f2, 0, .4), rt, 32, rot=(math.pi / 2, 0, 0))
    torus('clock_rim', .17, .015, (0, D / 2 - .12, 2.6), mat('ClockRim', 0x222222, .5, .4), rt, 32, 8, rot=(math.pi / 2, 0, 0))
    box('clock_h', (.012, .005, .09), (0, D / 2 - .125, 2.63), M_fd(), rt, rot=(0, .9, 0))
    box('clock_m', (.008, .005, .13), (0, D / 2 - .13, 2.64), M_fd(), rt, rot=(0, -.4, 0))
    td = MB(); table(td, 1.8, 2.2, 1.3, .65, .76, 0, 0, top=.05, leg=.06)
    td.box((1.22, .02, .5), (1.8, 2.2 - .3, .46), 0)
    td.done('teacher_desk', [M_oak()], rt, uv=1.0)
    ds = MB(); dl = MB()
    for r in range(3):
        for cc in range(4):
            x = -2.7 + cc * 1.8; y = .7 - r * 1.25
            ds.box((.65, .45, .025), (x, y, .72), 0)
            ds.box((.62, .4, .015), (x, y, .6), 0)
            for sx in (-1, 1):
                for sy in (-1, 1): dl.box((.025, .025, .72), (x + sx * .29, y + sy * .19, .36), 0)
            chair(dl, x, y - .5, math.pi, 1, 0, h=.42, w=.38, back=.3)
    ds.done('student_desks', [mat('DeskTop', 0xd9c09a, 0, .5, tex='wood_pine_col.jpg')], rt, uv=.8)
    dl.done('desk_frames', [mat('DeskFrame', 0x3c5a72, .5, .4), mat('SeatWood', 0xc7a77d, 0, .55, tex='wood_pine_col.jpg')], rt, uv=.6)

# ------------------------------------------------------------ staircase (계단, switchback with landing)
def staircase(rt):
    Wf, rise, run, n = 1.2, .17, .28, 9
    H = rise * n * 2
    L = run * n
    st = MB(); conc = 0
    for i in range(n):          # flight 1 going +y on the right half
        st.box((Wf, run, rise * (i + 1)), (Wf / 2 + .05, -L / 2 + run * (i + .5), rise * (i + 1) / 2), conc)
        st.box((Wf, .03, .012), (Wf / 2 + .05, -L / 2 + run * i + .015, rise * (i + 1) + .006), 1)
    st.box((Wf + .05, 1.3, rise * n), (Wf / 2 + .025, L / 2 + .65, rise * n / 2), conc)    # landing (solid under flight 1)
    st.box((Wf + .05, 1.3, .3), (-Wf / 2 - .025, L / 2 + .65, rise * n - .15), conc)
    for i in range(n):          # flight 2 going -y on the left half
        z = rise * n + rise * (i + 1)
        st.box((Wf, run, rise + .28), (-Wf / 2 - .05, L / 2 - run * (i + .5), z - (rise + .28) / 2), conc)
        st.box((Wf, .03, .012), (-Wf / 2 - .05, L / 2 - run * i - .015, z + .006), 1)
    st.box((2 * Wf + .1, 1.5, .25), (0, -L / 2 - .75, H - .125), conc)       # upper floor slab
    st.box((.1, L, H - .1), (0, 0, (H - .1) / 2), conc)                          # central wall
    st.done('stairs', [M_conc(), mat('StepNosing', 0x3a3d40, .3, .5)], rt, uv=1.0)
    wl = MB()
    wl.box((2 * Wf + .4, .15, H + 2.6), (0, L / 2 + 1.38, (H + 2.6) / 2), 0)
    wl.box((.15, L + 3.0, H + 2.6), (Wf + .18, -.0, (H + 2.6) / 2), 0)
    wl.box((2 * Wf + .4, 1.6, .2), (0, -L / 2 - .8, -.1), 0)
    wl.box((.02, L + 2.8, .9), (Wf + .1, 0, .45), 1)
    window(wl, 'x', L / 2 + 1.3, 0, 1.2, rise * n + 1.0, 1.3, 2, 3)
    wl.done('walls', [M_paint('StairWall', 0xe9e6df), M_paint('StairDado', 0x7f8c8d), M_glass(), M_fw()], rt, uv=1.0)
    rail = M_steel()
    for side, sgn in ((1, 1), (-1, -1)):
        x = .12 * side
        if side == 1:
            a = Vector((x, -L / 2, .9)); b = Vector((x, L / 2, rise * n + .9))
        else:
            a = Vector((x, L / 2, rise * n + .9)); b = Vector((x, -L / 2, H + .9))
        tube(f'handrail{side}', [a, b], .022, rail, rt, 12)
        for k in range(6):
            p = a.lerp(b, (k + .5) / 6)
            cyl(f'baluster{side}{k}', .012, .9, (p.x, p.y, p.z - .9), rail, rt, 8)
    tube('handrail_turn', [Vector((.12, L / 2, rise * n + .9)), Vector((.12, L / 2 + .25, rise * n + .9)), Vector((-.12, L / 2 + .25, rise * n + .9)), Vector((-.12, L / 2, rise * n + .9))], .022, rail, rt, 12)

# ------------------------------------------------------------ Victorian hallway with keyhole door (사르트르의 열쇠구멍)
def hallway_victorian(rt):
    W, D, H, t = 2.4, 9.0, 3.2, .16
    floor('floor', W, D, M_dark_wood(), rt, 1.0)
    paper = mat('WallpaperGreen', 0x4d7a62, 0, .8, tex='fabric_green_col.jpg', ntex='fabric_green_nrm.jpg', nstr=.4)
    wain = mat('Wainscot', 0x4a2c1a, 0, .45, tex='wood_walnut_col.jpg', coat=.4)
    doors = [-2.5, 1.0]
    mb = MB()
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, [(y, .9, 0, 2.3) for y in doors], 0)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [(y, .9, 0, 2.3) for y in doors], 0)
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [(0, .95, 0, 2.35)], 0)
    for x in (-W / 2 + t / 2 + .015, W / 2 - t / 2 - .015):
        for y0, y1 in ((-D / 2, -2.98), (-2.02, .52), (1.48, D / 2)):
            mb.box((.03, y1 - y0, 1.0), (x, (y0 + y1) / 2, .5), 1)
            mb.box((.05, y1 - y0, .05), (x, (y0 + y1) / 2, 1.02), 1)
        mb.box((.06, D, .12), (x, 0, H - .06), 1)
    for u0, u1 in ((-W / 2, -.55), (.55, W / 2)):
        mb.box((u1 - u0, .03, 1.0), ((u0 + u1) / 2, D / 2 - t / 2 - .015, .5), 1)
    for y in doors:
        door_frame(mb, 'y', -W / 2, y, .9, 2.3, 1, t=.24)
        door_frame(mb, 'y', W / 2, y, .9, 2.3, 1, t=.24)
    door_frame(mb, 'x', D / 2, 0, .95, 2.35, 1, t=.24, fr=.1)
    mb.done('walls', [paper, wain], rt, uv=1.0)
    brass = mat('Brass', 0xc8a050, 1, .3)
    dm = mat('DoorWood', 0x5a3420, 0, .45, tex='wood_walnut_col.jpg', coat=.3)
    for i, y in enumerate(doors):
        door_leaf(rt, f'door_l{i}', 'y', -W / 2, y, .9, 2.3, dm, side=-1, knob=brass, clip_name=f'open_l{i}')
        door_leaf(rt, f'door_r{i}', 'y', W / 2, y, .9, 2.3, dm, side=1, knob=brass, swing=-1, clip_name=f'open_r{i}')
    end = door_leaf(rt, 'door_end', 'x', D / 2, 0, .95, 2.35, dm, side=-1, knob=brass, swing=-1, clip_name='open_end')
    # big keyhole escutcheon on the hallway side of the end door
    for s, nm in ((-1, 'keyhole'), (1, 'keyhole_back')):
        e = extrude_shape(nm + '_plate', [(-.04, -.09), (.04, -.09), (.05, 0), (.04, .09), (-.04, .09), (-.05, 0)], .008, brass, end, bev=.002)
        e.location = (.95 - .1, s * .03, 1.0)
        hole = MB(); hole.cyl(.012, .01, (0, 0, 0), 0, n=16, axis='y'); hole.box((.012, .01, .028), (0, -.005, -.02), 0)
        h = hole.done(nm, [mat('KeyholeDark', 0x050505, 0, .9)], end, uv=0); h.location = (.95 - .1, s * .036, 1.01)
    runner = box('runner', (1.0, D - .4, .01), (0, 0, .005), mat('RunnerRed', 0x7a1f24, 0, .9, tex='carpet_gray_col.jpg'), rt)
    uv_box(runner, .8)
    box('runner_border_l', (.05, D - .4, .012), (-.48, 0, .006), mat('RunnerGold', 0xb38b3c, 0, .8), rt)
    box('runner_border_r', (.05, D - .4, .012), (.48, 0, .006), mat('RunnerGold', 0xb38b3c, 0, .8), rt)
    for i, y in enumerate((-3.8, -.75, 2.8)):
        for s in (-1, 1):
            x = s * (W / 2 - t / 2 - .06)
            box(f'sconce_plate{i}{s}', (.03, .1, .16), (x, y, 2.05), brass, rt)
            lathe(f'sconce_shade{i}{s}', [(0, 0), (.05, 0), (.08, .14), (0, .14)], (x - s * .1, y, 2.08), mat('SconceGlass', 0xfff1cf, 0, .3, emit=0xffcc88, emit_s=3), rt, 24, close_top=False)

# ------------------------------------------------------------ cafe interior
def cafe_interior(rt):
    W, D, H, t = 7.0, 6.0, 3.0, .14
    floor('floor', W, D, T('tile_checker'), rt, 1.2)
    mb = MB()
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [], 0)
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, [(-.8, 2.6, .5, 2.0)], 1)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [], 1)
    mb.done('walls', [T('brick_red'), M_paint('CafeWall', 0xe7dccb)], rt, uv=1.0)
    w = MB(); window(w, 'y', -W / 2, -.8, 2.6, .5, 2.0, 0, 1); w.done('window', [M_glass(), M_fd()], rt, uv=0)
    c = MB()
    c.box((3.4, .7, 1.05), (.9, 1.6, .525), 0)
    c.box((3.5, .78, .05), (.9, 1.6, 1.075), 1)
    c.box((3.4, .02, .9), (.9, 1.24, .5), 2)
    c.box((3.0, .4, .04), (1.0, D / 2 - .3, 1.5), 1); c.box((3.0, .4, .04), (1.0, D / 2 - .3, 1.9), 1)
    c.done('counter', [M_dark_wood(), M_oak(), mat('CounterFront', 0x1f5f5a, 0, .6)], rt, uv=1.0)
    em = MB()
    em.box((.6, .45, .42), (1.9, 1.7, 1.31), 0); em.box((.56, .1, .06), (1.9, 1.45, 1.25), 1)
    for x in (1.75, 2.05): em.cyl(.02, .06, (x, 1.47, 1.17), 1, n=12)
    em.box((.1, .1, .02), (1.9, 1.48, 1.1), 1)
    em.done('espresso_machine', [mat('EspressoRed', 0xa8201a, .6, .3), M_steel()], rt, uv=0)
    box('register', (.35, .3, .18), (-.1, 1.5, 1.19), mat('RegisterBlack', 0x222326, .3, .4), rt, bev=.01)
    mf = box('menu_frame', (2.2, .05, 1.0), (1.0, D / 2 - .1, 2.4), M_dark_wood(), rt)
    mn = mesh_obj('menu', [(-1.05, 0, -.45), (1.05, 0, -.45), (1.05, 0, .45), (-1.05, 0, .45)], [(0, 1, 2, 3)], mat('Menu', 0x1e1e1e, 0, .85), rt)
    uv_plane(mn, 'y'); mn.location = (1.0, D / 2 - .13, 2.4)
    rnd = random.Random(4)
    cups = MB()
    for k in range(10): cups.cyl(.04, .09, (.0 + k * .28, D / 2 - .3, 1.52), 0, n=16, r2=.045)
    cups.done('cups_shelf', [mat('CupWhite', 0xf4f2ee, 0, .15, coat=1)], rt, uv=0)
    tb = MB(); ch = MB()
    for (x, y) in ((-2.2, .3), (-2.2, -1.6), (-.4, -.6), (1.4, -1.5)):
        table(tb, x, y, 0, 0, .74, 0, 1, round_r=.36)
        chair(ch, x - .55, y, math.pi / 2, 0, 1, w=.4, back=.35); chair(ch, x + .55, y, -math.pi / 2, 0, 1, w=.4, back=.35)
    tb.done('tables', [mat('MarbleTop', 0xffffff, 0, .2, tex='marble_white_col.jpg', coat=.5), mat('BistroIron', 0x1d1d1d, .7, .4)], rt, uv=.8)
    ch.done('chairs', [M_oak(), mat('BistroIron', 0x1d1d1d, .7, .4)], rt, uv=.6)
    for i, x in enumerate((0, .9, 1.8)):
        cyl(f'pend_cord{i}', .004, 1.0, (x, 1.6, H - 1.0), M_fd(), rt, 8)
        lathe(f'pend_shade{i}', [(0, 0), (.16, 0), (.12, .1), (.03, .22), (0, .24)], (x, 1.6, H - 1.24), mat('Copper', 0xb87333, 1, .3, double=True), rt, 32, close_bot=False)
        sphere(f'pend_bulb{i}', .035, (x, 1.6, H - 1.22), mat('Bulb', 0xfff4dd, 0, .2, emit=0xffd9a0, emit_s=8), rt, 16, 8)

# ------------------------------------------------------------ subway car interior (지하철 객실) - has ceiling, open at the -y end
def subway_car(rt):
    W, L, H = 2.9, 12.0, 2.3
    st = mat('Stainless', 0xc5c9ce, .9, .32); seat = mat('SeatTeal', TEAL, 0, .7, tex='fabric_gray_col.jpg')
    floor('floor', W, L, mat('SubwayFloor', 0x6d7176, 0, .8, tex='concrete_col.jpg'), rt, 1.0)
    mb = MB()
    doors = [-3.6, 0.0, 3.6]
    for x in (-W / 2, W / 2):
        wall(mb, 'y', x, -L / 2, L / 2, H, .08, [(y, 1.3, 0, 1.95) for y in doors] + [(y, 1.9, .95, .8) for y in (-5.1, -1.8, 1.8, 5.1)], 0)
    mb.box((W, .08, H), (0, L / 2, H / 2), 0)
    mb.done('shell', [st], rt, uv=1.0)
    box('roof', (W, L, .08), (0, 0, H + .04), st, rt)
    gl = MB()
    for x in (-W / 2, W / 2):
        for y in (-5.1, -1.8, 1.8, 5.1): gl.box((.02, 1.9, .8), (x, y, 1.35), 0)
    gl.done('windows', [mat('TunnelGlass', 0x101418, .2, .05, coat=1)], rt, uv=0)
    lt = MB()
    for x in (-.55, .55): lt.box((.18, L - .4, .03), (x, 0, H - .02), 0)
    lt.done('ceiling_lights', [mat('CeilingLight', 0xffffff, 0, .3, emit=0xf4f7ff, emit_s=3)], rt, uv=0)
    s = MB()
    for x in (-W / 2 + .3, W / 2 - .3):
        for (y0, y1) in ((-L / 2 + .3, -4.3), (-2.9, -.7), (.7, 2.9), (4.3, L / 2 - .3)):
            s.box((.48, y1 - y0, .1), (x, (y0 + y1) / 2, .45), 0)
            s.box((.08, y1 - y0, .45), (x + math.copysign(.24, x), (y0 + y1) / 2, .72), 0)
            s.box((.4, y1 - y0, .4), (x, (y0 + y1) / 2, .2), 1)
            s.box((.5, y1 - y0, .02), (x, (y0 + y1) / 2, 1.95), 1)    # luggage rack
    s.done('seats', [seat, st], rt, uv=.6)
    p = MB()
    for y in doors:
        for x in (-.6, .6): p.cyl(.02, H, (x, y, 0), 0, n=12)
    for x in (-.85, .85): p.cyl(.016, L - .4, (x, -L / 2 + .2, 2.0), 0, n=10, axis='y')
    p.done('poles', [st], rt, uv=0)
    hm = mat('StrapWhite', 0xf1f1f1, 0, .4); bl = mat('StrapBlack', 0x1a1a1a, 0, .6)
    i = 0
    for x in (-.85, .85):
        for k in range(12):
            y = -L / 2 + .8 + k * .9
            if any(abs(y - d) < .75 for d in doors): continue
            pv = bpy.data.objects.new(f'strap{i}', None); link(pv, rt); pv.location = (x, y, 2.0)
            box(f'strap_band{i}', (.03, .012, .2), (0, 0, -.1), bl, pv)
            torus(f'strap_ring{i}', .06, .011, (0, 0, -.26), hm, pv, 24, 8, rot=(0, 0, 0))
            ph = (k % 3) * .25
            clip(pv, 'sway', 'rotation_euler', [(0, (.0, 0, 0)), (.6 + ph * .1, (.18, 0, 0)), (1.2, (0, 0, 0)), (1.8, (-.1, 0, 0)), (2.4, (0, 0, 0))])
            i += 1
    for j, y in enumerate(doors):
        for x, s_ in ((-W / 2, 1), (W / 2, -1)):
            for half in (-1, 1):
                d = box(f'door{j}{"lr"[x > 0]}{"ab"[half > 0]}', (.04, .63, 1.93), (x + s_ * .01, y + half * .33, .97), st, rt)
                gls = box(d.name + '_glass', (.045, .4, .7), (0, 0, .35), mat('TunnelGlass', 0x101418, .2, .05, coat=1), d)
                clip(d, 'doors_open', 'location', [(0, tuple(d.location)), (1.2, (d.location.x, y + half * .95, d.location.z))])
    ad = MB()
    for x in (-W / 2 + .05, W / 2 - .05):
        for y in (-5.1, -1.8, 1.8, 5.1): ad.box((.01, 1.0, .3), (x, y, 2.12), 0)
    a = ad.done('ad_panels', [mat('AdPanel', 0xffffff, 0, .5)], rt, uv=0)

# ------------------------------------------------------------ living room shell (거실)
def room_living(rt):
    W, D, H, t = 6.0, 5.0, 2.6, .14
    floor('floor', W, D, M_oak(), rt, 1.2)
    mb = MB()
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [(-.6, 3.0, .15, 2.2)], 0)
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, [], 0)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [(-1.2, .9, 0, 2.1)], 0)
    baseboard(mb, W, D, 1)
    door_frame(mb, 'y', W / 2, -1.2, .9, 2.1, 1)
    mb.box((1.8, .25, .03), (1.9, D / 2 - .2, 1.6), 2)   # wall shelf
    mb.done('walls', [M_paint('WallWarm', 0xf1ece4), M_fw(), M_oak()], rt, uv=1.0)
    w = MB(); window(w, 'x', D / 2, -.6, 3.0, .15, 2.2, 0, 1); w.done('balcony_window', [M_glass(), M_fw()], rt, uv=0)
    cyl('curtain_rod', .012, 4.0, (-2.6, D / 2 - .14, 2.45), M_steel(), rt, 12, rot=(0, math.pi / 2, 0))
    cur = M_fab('CurtainLinen', 0xe8e1d4)
    sheer = mat('Sheer', 0xffffff, 0, .9, alpha=.45, double=True)
    curtain('curtain_l', .7, 2.4, cur, rt, (-2.55, D / 2 - .17, .02))
    curtain('curtain_r', .7, 2.4, cur, rt, (.65, D / 2 - .17, .02))
    curtain('sheer', 2.9, 2.38, sheer, rt, (-2.05, D / 2 - .12, .03), depth=.03)
    door_leaf(rt, 'door', 'y', W / 2, -1.2, .9, 2.1, M_paint('DoorWhite', 0xf1efe9, .45), side=-1, swing=-1)
    for i, x in enumerate((1.3, 1.6, 2.2)):
        box(f'shelf_book{i}', (.05 + i * .02, .18, .22 + i * .03), (x, D / 2 - .2, 1.73 + i * .015), mat(f'Book{i}', (0x2f5d8a, 0xb5543c, 0x3e7c5a)[i], 0, .6), rt)
    lathe('shelf_vase', [(0, 0), (.06, 0), (.08, .08), (.04, .2), (.05, .24), (0, .24)], (2.6, D / 2 - .2, 1.615), mat('VaseTeal', TEAL, 0, .2, coat=1), rt, 32)

# ------------------------------------------------------------ cyclorama (무한 배경 스튜디오)
def cyclorama(rt):
    W, D, H, R = 12.0, 9.0, 5.0, 2.5
    prof = [(-D / 2, 0)]
    for k in range(13):
        a = k / 12 * math.pi / 2
        prof.append((D / 2 - R + R * math.sin(a), R - R * math.cos(a)))
    prof.append((D / 2, H))
    bm = bmesh.new()
    nx = 24
    vs = [[bm.verts.new((-W / 2 + i / nx * W, y, z)) for (y, z) in prof] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(len(prof) - 1): bm.faces.new([vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]])
    c = from_bm('cyc', bm, mat('Cyc', 0xf4f4f2, 0, .9), rt)
    ob = c
    # flip normals to face the camera (up / toward -y)
    me = ob.data; bm2 = bmesh.new(); bm2.from_mesh(me)
    for f in bm2.faces:
        if f.normal.z < -.01 or f.normal.y > .01: f.normal_flip()
    bm2.to_mesh(me); bm2.free()
    me.update(); shade(ob, True, 60); solidify(ob, .03, -1)
    uv_box(ob, 2.0)

# ------------------------------------------------------------ stage with curtains (무대)
def stage(rt):
    W, D, h = 9.0, 4.5, .9
    wood = M_dark_wood(); red = mat('Velvet', 0x8a1020, 0, .75, tex='fabric_red_col.jpg', ntex='fabric_red_nrm.jpg', nstr=.6, double=True)
    p = MB()
    p.box((W, D, h), (0, 0, h / 2), 0)
    for k in range(4): p.box((1.6, .3, h * (k + 1) / 4), (0, -D / 2 - .15 - .3 * (3 - k), h * (k + 1) / 8), 0)
    p.box((W + .02, .03, .1), (0, -D / 2 - .01, h - .05), 1)
    p.done('platform', [mat('StageBlack', 0x1b1b1d, 0, .7), mat('StageEdge', 0xc8a050, 1, .35)], rt, uv=1.0)
    sf = box('stage_floor', (W - .02, D - .02, .01), (0, 0, h + .005), wood, rt); uv_box(sf, 1.0)
    pr = MB()
    for x in (-W / 2 - .3, W / 2 + .3): pr.box((.6, .6, 6.0), (x, -D / 2 + .3, 3.0), 0)
    pr.box((W + 1.2, .6, 1.0), (0, -D / 2 + .3, 6.5), 0)
    pr.box((W, .1, 5.6), (0, D / 2, h + 2.8), 1)
    pr.done('proscenium', [mat('Proscenium', 0x2a1e1a, 0, .6), mat('Backdrop', 0x1c2430, 0, .9)], rt, uv=1.0)
    valance = curtain('valance', W + .4, 1.0, red, rt, (-W / 2 - .2, -D / 2 + .7, 5.0), folds=30, depth=.06)
    Hc = 6.0 - h - .1
    for s in (-1, 1):
        piv = bpy.data.objects.new(f'curtain_{"lr"[s > 0]}', None); link(piv, rt)
        piv.location = (s * W / 2, -D / 2 + .8, h + .05)
        cv = curtain(f'curtain_mesh_{"lr"[s > 0]}', W / 2 + .1, Hc, red, piv, (0, 0, 0), folds=16, depth=.08)
        if s > 0: cv.location = (-(W / 2 + .1), 0, 0)
        else: cv.location = (0, 0, 0)
        # pivot at outer edge: scale x squeezes the curtain toward the side
        clip(piv, 'open', 'scale', [(0, (1, 1, 1)), (2.0, (.18, 1, 1))])
    tr = MB()
    tr.box((W, .25, .25), (0, -D / 2 - 1.0, 6.2), 0)
    tr.done('truss', [mat('Truss', 0x2a2a2a, .8, .4)], rt, uv=0)
    for i, x in enumerate((-3, -1, 1, 3)):
        sp = bpy.data.objects.new(f'spot{i}', None); link(sp, rt); sp.location = (x, -D / 2 - 1.0, 6.0); sp.rotation_euler = (-.7, 0, 0)
        cyl(f'spot_can{i}', .14, .4, (0, 0, -.4), mat('SpotBody', 0x1a1a1a, .5, .4), sp, 24)
        cyl(f'spot_lens{i}', .12, .01, (0, 0, -.41), mat('SpotLens', 0xffffff, 0, .1, emit=0xfff1d0, emit_s=6), sp, 24)
        clip(sp, 'sweep', 'rotation_euler', [(0, (-.7, 0, 0)), (1.5, (-.7, (-1) ** i * .3, 0)), (3, (-.7, 0, 0))])

ASSETS = {'ka_room_oneroom': room_oneroom, 'ka_room_meeting': room_meeting, 'ka_room_classroom': room_classroom,
          'ka_staircase': staircase, 'ka_hallway_victorian': hallway_victorian, 'ka_cafe_interior': cafe_interior,
          'ka_subway_car': subway_car, 'ka_room_living': room_living, 'ka_cyclorama': cyclorama, 'ka_stage': stage}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
