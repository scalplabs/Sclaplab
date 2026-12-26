"""Walk-in sets: an omakase sushi bar and an army barracks room.
ka_set_omakase: KURO 스시 omakase bar (about 7 x 5 m): an L-shaped hinoki counter with eight seats, the chef's side
  with a chilled glass neta case (tuna, salmon, white fish, prawns, roe), a cutting board with a yanagiba knife, a rice
  tub, a backlit sake shelf, a stone feature wall, a pendant spot over each seat, ceramic plates with nigiri, tea cups,
  chopsticks on rests, and a noren curtain at the entrance.  Clips: 'illuminate', 'serve' (a nigiri plate slides to the
  guest), 'noren' (curtain sways).
ka_set_barracks: KURO 부대 생활관 (about 10 x 6 m): two rows of beds with squared-off folded blankets and pillows,
  lockers with name tags, helmets and boots, a TV on the wall, a duty desk with a log book and a phone, a notice board,
  a green floor, windows and fluorescent lights.  Clips: 'illuminate' (lights switch on at reveille), 'lockers'
  (locker doors open).
All names fictional (KURO).  run: python3 a_set_omakase_barracks.py [name ...]"""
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
NETA = (0xc81a2a, 0xf07a3a, 0xf4ece0, 0xf8a088, 0xe85a20)

def nigiri(name, parent, loc, col, rz=0):
    g = node(name, parent, loc, (0, 0, rz))
    rbox(f'{name}_rice', (.06, .025, .022), (0, 0, .011), mat('OM_Rice', 0xf8f6f0, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=2), g, .01)
    rbox(f'{name}_fish', (.07, .03, .008), (0, 0, .025), mat(f'OM_Neta{col:06x}', col, 0, .3, coat=.6), g, .004)
    return g

def omakase(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -2.5, 2.5, 2.7
    box('floor', (7, 5, .04), (0, 0, -.02), mat('OM_Floor', 0x2a2a2c, 0, .5, ntex='concrete_nrm.jpg' if os.path.exists(os.path.join(TEX, 'concrete_nrm.jpg')) else None, nstr=.5), rt)
    box('ceiling', (7, 5, .04), (0, 0, H + .02), mat('OM_Ceil', 0x2a2420, 0, .8), rt)
    for k in range(14): box(f'ceil_slat{k}', (.05, 5, .06), (-3.25 + k * .5, 0, H - .04), mat('OM_Slat', 0xffffff, 0, .6, tex='wood_pine_col.jpg'), rt)
    wm = mat('OM_Wall', 0xd8ccb8, 0, .9)
    stone = mat('OM_Stone', 0x6a6660, 0, .85, ntex='sand_nrm.jpg', nstr=1.5)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=stone, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [(.3, 1.3, 0, 2.1)], z1=H, m=wm, t=.12)
    wall('w_front', (X0, Y0), (X1, Y0), rt, z1=H, m=wm, t=.12)
    hinoki = mat('OM_Hinoki', 0xffffff, 0, .45, tex='wood_pine_col.jpg', coat=.3)
    # counter: long run along y=0.2, short return toward +x
    ct = node('counter', rt)
    box('ct_top', (5.0, .7, .08), (-.6, .2, 1.0), hinoki, ct)
    box('ct_front', (5.0, .06, .96), (-.6, -.12, .48), mat('OM_Front', 0x3a2a20, 0, .6), ct)
    box('ct_return', (.7, 1.6, .08), (2.25, 1.15, 1.0), hinoki, ct)
    box('ct_rfront', (.06, 1.6, .96), (1.92, 1.15, .48), mat('OM_Front', 0x3a2a20, 0, .6), ct)
    box('ct_chef', (5.6, .6, .9), (-.3, 1.6, .45), mat('OM_ChefCt', 0xe8e8e4, .5, .3), ct)
    box('ct_chef_top', (5.6, .6, .04), (-.3, 1.6, .92), mat('OM_Steel', 0xc8ccd0, .9, .25), ct)
    # neta case
    nc = node('neta_case', rt, (-.6, .45, 1.04))
    box('nc_base', (2.6, .3, .04), (0, 0, .02), mat('OM_Steel', 0xc8ccd0, .9, .25), nc)
    box('nc_glass_f', (2.6, .01, .18), (0, -.15, .13), mat('OM_Glass', 0xe0f0f4, 0, .02, transm=.95, alpha=.12), nc, rot=(.35, 0, 0))
    box('nc_glass_t', (2.6, .22, .01), (0, .02, .23), mat('OM_Glass', 0xe0f0f4, 0, .02, transm=.95, alpha=.12), nc)
    box('nc_ice', (2.5, .26, .02), (0, 0, .05), mat('OM_Ice', 0xe8f4f8, 0, .3), nc)
    for k in range(9):
        col = NETA[k % 5]
        rbox(f'nc_fish{k}', (.22, .12, .06), (-1.1 + k * .27, 0, .09), mat(f'OM_Neta{col:06x}', col, 0, .3, coat=.6), nc, .02)
        if k % 2: box(f'nc_leaf{k}', (.12, .14, .002), (-1.1 + k * .27 + .13, 0, .061), mat('OM_Leaf', 0x2e7a2a, 0, .5), nc)
    nl = node('neta_light', nc); box('nc_led', (2.5, .02, .01), (0, .1, .22), glow('OM_NetaLED', 0xf4fbff, 10), nl); nl.scale = OFF
    # chef station
    cb = node('chef_station', rt, (.4, 1.55, .94))
    rbox('board', (.6, .35, .04), (0, 0, .02), mat('OM_Board', 0xffffff, 0, .5, tex='wood_oak_col.jpg'), cb, .01)
    box('knife_blade', (.3, .03, .004), (.05, -.05, .045), M_chrome(), cb, rot=(0, 0, .1))
    rbox('knife_handle', (.13, .022, .022), (-.17, -.07, .05), mat('OM_KnifeH', 0x3a2418, 0, .5), cb, .008, rot=(0, 0, .1))
    lathe('hangiri', [(0, 0), (.22, 0), (.24, .1), (.23, .1), (.21, .01), (0, .01)], (-.6, .05, 0), hinoki, cb, 28)
    sphere('hangiri_rice', .2, (-.6, .05, .06), mat('OM_Rice', 0xf8f6f0, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=2), cb, 20, 8, scale=(1, 1, .2))
    torus('hangiri_band', .232, .008, (-.6, .05, .06), mat('OM_Copper', 0xc87a4a, 1, .3), cb, 28, 6)
    # sake shelf on back wall
    ss = node('sake_shelf', rt, (-.6, Y1 - .15, 0))
    for z in (1.3, 1.75, 2.2):
        box(f'ss_shelf{z}', (3.0, .22, .03), (0, 0, z), hinoki, ss)
        for k in range(9):
            h = .28 + (k % 3) * .04
            lathe(f'sake{z}{k}', [(0, 0), (.04, 0), (.042, h * .6), (.016, h * .85), (.014, h), (0, h)], (-1.3 + k * .32, 0, z + .015), mat(f'OM_Bottle{k % 4}', (0x2a5a3a, 0x6a3a1a, 0xe8eef0, 0x1a2a4a)[k % 4], 0, .1, transm=.5, alpha=.85), ss, 14)
    sl = node('sake_light', ss); box('ss_back', (3.0, .02, 1.3), (0, .1, 1.75), glow('OM_ShelfGlow', 0xffb070, .8), sl); sl.scale = OFF
    sign('om_logo', ['KURO 스시'], 1.2, .3, (2.2, Y1 - .065, 2.1), (40, 34, 30), (230, 210, 170), rt, rot=(0, 0, 0), res=(800, 200), emit=.6)
    # seats, plates, pendants
    lights = node('lights', rt)
    seats = [(-2.8 + k * .7, -.45) for k in range(7)] + [(1.55, 1.2)]
    serve_plate = None
    for k, (x, y) in enumerate(seats):
        st = node(f'stool{k}', rt, (x, y, 0), (0, 0, PI / 2 if k == 7 else 0))
        cyl(f'stool{k}_seat', .19, .06, (0, 0, .72), mat('OM_StoolSeat', 0x2a2420, 0, .6), st, 20)
        for q in range(4):
            a = q * PI / 2 + PI / 4
            stick(f'stool{k}_leg{q}', (.14 * math.cos(a), .14 * math.sin(a), .69), (.18 * math.cos(a), .18 * math.sin(a), 0), .015, hinoki, st, 6)
        torus(f'stool{k}_ring', .16, .008, (0, 0, .3), hinoki, st, 16, 6)
        px, py = (x, .05) if k < 7 else (2.05, y)
        pl = node(f'plate{k}', rt, (px, py, 1.04))
        rbox(f'plate{k}_dish', (.24, .14, .015), (0, 0, .008), mat('OM_Plate', 0x2a2a2e, 0, .3, coat=.6), pl, .01)
        if k % 2 == 0: nigiri(f'plate{k}_n', pl, (0, 0, .016), NETA[k % 5], .1)
        if k == 3: serve_plate = pl
        box(f'hashioki{k}', (.03, .015, .012), (px + .18, py - .05, 1.046), mat('OM_Rest', 0xd8d0c0, 0, .4), rt)
        for q in (-1, 1): stick(f'hashi{k}{q}', (px + .18 + q * .006, py - .2, 1.055), (px + .18 + q * .006, py + .03, 1.058), .003, hinoki, rt, 4)
        lathe(f'teacup{k}', [(0, 0), (.03, 0), (.035, .07), (.032, .07), (.028, .004), (0, .004)], (px - .2, py - .05, 1.04), mat('OM_Cup', 0xb8a890, 0, .6), rt, 14)
        stick(f'pend_cord{k}', (px, py, H), (px, py, 1.9), .004, M_blackmatte(), rt, 4)
        lathe(f'pend{k}', [(0, .12), (.03, .12), (.06, 0), (.055, -.005), (.025, .115), (0, .115)], (px, py, 1.78), mat('OM_Pend', 0x1a1a1a, .6, .4, double=True), rt, 14)
        sphere(f'pend_bulb{k}', .025, (px, py, 1.79), glow('OM_Bulb', 0xffd8a8, 40), lights, 8, 6)
    for sy in (-2.3, 2.3): box(f'cove{sy}', (6.8, .05, .03), (0, sy, H - .1), glow('OM_Cove', 0xffc890, 6), lights)
    for sx in (-3.3, 3.3): box(f'cove_x{sx}', (.05, 4.6, .03), (sx, 0, H - .1), glow('OM_Cove', 0xffc890, 6), lights)
    for k in range(5): sphere(f'down{k}', .04, (-2.8 + k * 1.4, -1.4, H - .05), glow('OM_Down', 0xffe0b8, 60), lights, 8, 6)
    lights.scale = OFF
    # noren at right-wall entrance
    nr = node('noren', rt, (X1 - .08, .8, 2.05))
    stick('noren_rod', (0, -.55, .05), (0, .55, .05), .015, hinoki, nr, 8)
    norens = []
    for q in range(3):
        nq = node(f'noren_p{q}', nr, (0, -.37 + q * .37, 0))
        plane_uv(f'noren_cloth{q}', .35, .75, (0, 0, -.375), mat('OM_Noren', 0x1a2a4a, 0, .9, double=True), nq, rot=(0, 0, PI / 2))
        norens.append(nq)
    sign('om_noren_txt', ['스시'], .5, .22, (-.02, 0, -.3), (26, 42, 74), (240, 240, 236), nr, rot=(0, 0, -PI / 2), res=(500, 220), emit=0)
    D_ = 4.0
    for o in (lights, nl, sl): clip(o, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    p0 = tuple(serve_plate.location)
    serve_plate.location = (p0[0], 1.35, p0[2] - .1 + .1)
    clip(serve_plate, 'serve', 'location', [(0, (p0[0], 1.35, 1.0)), (.6, (p0[0], 1.35, 1.0)), (1.4, (p0[0], .45, 1.12)), (2.2, p0), (D_, p0)])
    serve_plate.location = p0
    for q, nq in enumerate(norens): clip(nq, 'noren', 'rotation_euler', [(t, (0, .15 * math.sin(t * 2.2 + q), 0)) for t in [i * .25 for i in range(17)]])
    return rt

def bed(name, parent, loc, rz):
    g = node(name, parent, loc, (0, 0, rz))
    fm = mat('BR_BedFrame', 0x4a5a4a, .4, .5)
    box(f'{name}_frame', (.9, 2.0, .06), (0, 0, .42), fm, g)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'{name}_leg{sx}{sy}', (.05, .05, .42), (sx * .42, sy * .97, .21), fm, g)
    box(f'{name}_head', (.9, .04, .35), (0, .99, .62), fm, g)
    rbox(f'{name}_mat', (.86, 1.94, .12), (0, 0, .51), mat('BR_Mattress', 0x6a7a5a, 0, .9, ntex='fabric_green_nrm.jpg', nstr=.8), g, .03)
    rbox(f'{name}_sheet', (.88, 1.9, .02), (0, 0, .575), mat('BR_Sheet', 0xe8e8e0, 0, .9), g, .005)
    blk = mat('BR_Blanket', 0xffffff, 0, .9, tex='fabric_green_col.jpg', ntex='fabric_green_nrm.jpg', nstr=1.0)
    for q in range(3): box(f'{name}_mopo{q}', (.6, .4, .07), (0, .65, .62 + q * .07), blk, g)
    rbox(f'{name}_pillow', (.5, .3, .1), (0, .65, .87), mat('BR_Pillow', 0xe0e4d8, 0, .9), g, .04)
    return g

def barracks(rt):
    X0, X1, Y0, Y1, H = -5, 5, -3, 3, 2.7
    box('floor', (10, 6, .04), (0, 0, -.02), mat('BR_Floor', 0x3e6a4a, 0, .3, coat=.6), rt)
    box('ceiling', (10, 6, .04), (0, 0, H + .02), mat('BR_Ceil', 0xf0f0ea, 0, .8), rt)
    wm = mat('BR_Wall', 0xe8e4d4, 0, .7)
    wall('w_back', (X0, Y1), (X1, Y1), rt, [(1.0, 2.6, .9, 2.2), (4.2, 5.8, .9, 2.2), (7.4, 9.0, .9, 2.2)], z1=H, m=wm, t=.15)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(8.6, 9.6, 0, 2.1)], z1=H, m=wm, t=.15)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.15)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.15)
    box('wainscot', (10, .02, 1.0), (0, Y0 + .085, .5), mat('BR_Wain', 0x5a7a5a, 0, .5), rt)
    for k, x in enumerate((-3.2, 0, 3.2)):
        box(f'win_glass{k}', (1.6, .02, 1.3), (x, Y1, 1.55), mat('BR_Glass', 0xdfe8ec, 0, .02, transm=.95, alpha=.12), rt)
        box(f'win_mull{k}', (.05, .06, 1.3), (x, Y1, 1.55), mat('BR_Frame', 0xc8ccc8, .3, .4), rt)
        box(f'win_out{k}', (2.4, .02, 2.0), (x, Y1 + 1.5, 1.6), glow('BR_Sky', 0xd8e8f4, 2.0), rt)
    # beds: row along back wall heads to wall, row along front wall
    for k in range(5):
        bed(f'bed_b{k}', rt, (-4.0 + k * 1.1, Y1 - 1.15, 0), 0)
    for k in range(5):
        bed(f'bed_f{k}', rt, (-4.0 + k * 1.1, Y0 + 1.15, 0), PI)
    # lockers at right wall
    lk = node('lockers', rt, (X1 - .35, 0, 0), (0, 0, -PI / 2))
    lm = mat('BR_Locker', 0x6a7a5a, .4, .45)
    doors = []
    names = ['일병 김쿠로', '상병 박도윤', '이병 최하람', '병장 정무진', '일병 서지안']
    for k in range(5):
        x = -2.2 + k * 1.1
        box(f'lk{k}_body', (1.0, .55, 1.9), (x, -.05, .95), lm, lk)
        box(f'lk{k}_shelf', (1.0, .5, .02), (x, -.02, 1.95), lm, lk)
        rbox(f'lk{k}_helmet', (.3, .3, .18), (x - .25, -.05, 2.07), mat('BR_Helmet', 0x3a4a2e, 0, .7), lk, .1)
        rbox(f'lk{k}_bag', (.45, .3, .25), (x + .2, -.05, 2.09), mat('BR_Duffel', 0x4a5a3a, 0, .9), lk, .08)
        dg = node(f'lk{k}_door', lk, (x - .48, -.33, 0))
        box(f'lk{k}_door_slab', (.96, .03, 1.75), (.48, 0, 1.0), mat('BR_LockerDoor', 0x7a8a6a, .4, .45), dg)
        stick(f'lk{k}_handle', (.85, -.03, .9), (.85, -.03, 1.15), .01, M_satin(), dg, 6)
        sign(f'br_tag{k}', [names[k]], .32, .08, (.48, -.017, 1.6), (240, 240, 232), (20, 20, 20), dg, res=(400, 100), emit=0)
        doors.append(dg)
        for q in range(3): rbox(f'lk{k}_shirt{q}', (.04, .4, .7), (x - .3 + q * .12, -.05, 1.3), mat(f'BR_Uniform{q % 2}', (0x4a5a3a, 0x3a4a30)[q % 2], 0, .9), lk, .02)
        for s in (-1, 1): rbox(f'lk{k}_boot{s}', (.11, .28, .2), (x + s * .1, -.5, .1), M_blackgloss(), lk, .04)
    # TV + duty desk + notice board
    tv = node('tv', rt, (X0 + .1, 0, 1.9), (0, 0, PI / 2))
    rbox('tv_body', (1.2, .06, .7), (0, 0, 0), M_blackgloss(), tv, .01)
    box('tv_screen', (1.12, .005, .62), (0, -.032, 0), mat('BR_TVScreen', 0x12161a, 0, .1, coat=1), tv)
    dk = node('desk', rt, (3.6, Y0 + .7, 0))
    box('desk_top', (1.2, .6, .04), (0, 0, .75), mat('BR_Desk', 0xffffff, 0, .6, tex='wood_oak_col.jpg'), dk)
    box('desk_body', (.4, .58, .73), (.38, 0, .37), mat('BR_Desk2', 0x6a7a5a, .3, .5), dk)
    stick('desk_leg', (-.55, .25, 0), (-.55, .25, .73), .02, M_satin(), dk, 6)
    stick('desk_leg2', (-.55, -.25, 0), (-.55, -.25, .73), .02, M_satin(), dk, 6)
    box('logbook', (.3, .22, .02), (-.2, 0, .78), mat('BR_Log', 0x1a2a4a, 0, .6), dk, rot=(0, 0, .2))
    rbox('phone', (.2, .18, .07), (.25, .1, .8), mat('BR_Phone', 0xe8e4d4, 0, .4), dk, .02)
    sign('br_room', ['KURO 부대 3생활관'], 1.6, .3, (0, Y0 + .09, 2.35), (40, 70, 50), (255, 255, 255), rt, rot=(0, 0, PI), res=(900, 170), emit=0)
    sign('br_board', ['일과표', '06:30 기상 점호', '07:00 아침 식사', '08:30 일과 시작', '22:00 취침'], 1.1, .8, (1.2, Y0 + .085, 1.6), (238, 232, 210), (30, 30, 30), rt, rot=(0, 0, PI), res=(600, 440), emit=0)
    lights = node('lights', rt)
    for x in (-3.6, -1.2, 1.2, 3.6):
        for y in (-1.3, 1.3):
            box(f'fl_fix{x}{y}', (1.25, .2, .05), (x, y, H - .03), mat('BR_Fixture', 0xe8e8e4, .2, .4), rt)
            box(f'fl_tube{x}{y}', (1.2, .12, .02), (x, y, H - .06), glow('BR_Tube', 0xf4fbff, 18), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (.62, OFF), (.7, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, dg in enumerate(doors): clip(dg, 'lockers', 'rotation_euler', [(0, (0, 0, 0)), (.2 + k * .15, (0, 0, 0)), (1.2 + k * .15, (0, 0, -1.7)), (D_, (0, 0, -1.7))])
    return rt

for f in (omakase, barracks): f.keep_origin = True
ASSETS = {'ka_set_omakase': omakase, 'ka_set_barracks': barracks}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
