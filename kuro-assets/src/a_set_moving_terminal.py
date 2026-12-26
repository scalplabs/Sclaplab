"""Walk-in sets: an apartment on moving day, and an express bus terminal waiting hall.
ka_set_moving_day: an emptied apartment living room (about 7 x 6 m) on moving day: stacked cardboard boxes with
  marker labels and packing tape, a rolled rug, a bubble-wrapped TV, a step ladder, a tape gun, jajangmyeon bowls on a
  box, pale marks where frames hung, a bare ceiling bulb, a balcony door with daylight and an apartment view.
  Clips: 'illuminate', 'flaps' (the open box's flaps fold), 'tape' (tape roll spins).
ka_set_bus_terminal: KURO 고속버스터미널 waiting hall (about 16 x 11 m): five rows of linked steel seats, a departure
  board, three ticket windows, two ticket kiosks, a snack stall, a big clock, numbered boarding gates with glass doors
  and a coach outside.  Clips: 'illuminate', 'board' (the departure board updates), 'gate' (gate 3 doors slide open).
All names fictional (KURO).  run: python3 a_set_moving_terminal.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex
from a_set_river_alley import skyline_png

PI = math.pi
OFF = (.001, .001, .001)
CARD = None

def cbox(name, size, loc, parent, label=None, rz=0):
    g = node(name, parent, loc, (0, 0, rz))
    w, d, h = size
    rbox(f'{name}_b', size, (0, 0, h / 2), CARD, g, .008)
    box(f'{name}_tape', (.05, d + .004, .002), (0, 0, h + .001), mat('MV_Tape', 0xc8a868, 0, .25, coat=.6, transm=.2), g)
    box(f'{name}_tape2', (.05, .002, .1), (0, -d / 2 - .001, h - .05), mat('MV_Tape', 0xc8a868, 0, .25, coat=.6, transm=.2), g)
    if label:
        sign(f'mv_lab_{name}', [label], min(w * .7, .4), .1, (0, -d / 2 - .003, h * .55), (178, 140, 92), (20, 20, 24), g, res=(400, 100), emit=0)
    return g

def moving_day(rt):
    global CARD
    CARD = mat('MV_Card', 0xb08a5a, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.3)
    X0, X1, Y0, Y1, H = -3.5, 3.5, -3, 3, 2.5
    box('floor', (7, 6, .04), (0, 0, -.02), mat('MV_Floor', 0xffffff, 0, .45, tex='wood_pine_col.jpg', coat=.4), rt)
    box('ceiling', (7, 6, .04), (0, 0, H + .02), mat('MV_Ceil', 0xf4f4f0, 0, .8), rt)
    wm = mat('MV_Wall', 0xf2efe8, 0, .85)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), [(1.0, 5.8, .05, 2.3)]), ('w_left', (X0, Y0), (X0, Y1), [(1.0, 2.0, 0, 2.1)]), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(5.4, 6.4, 0, 2.1)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    box('baseboard', (.02, 6, .08), (X1 - .085, 0, .04), mat('MV_Base', 0xe8e4dc, 0, .6), rt)
    # balcony glass door frame + outside
    for q, x in enumerate((-2.5, -1.3, -.1, 1.1, 2.3)): box(f'bal_mull{q}', (.06, .08, 2.25), (x, Y1, 1.175), mat('MV_Frame', 0xe8e8e4, .2, .4), rt)
    box('bal_top', (4.8, .08, .06), (-.1, Y1, 2.28), mat('MV_Frame', 0xe8e8e4, .2, .4), rt)
    for q in range(4): box(f'bal_glass{q}', (1.14, .01, 2.2), (-1.9 + q * 1.2, Y1, 1.16), mat('MV_Glass', 0xffffff, 0, .02, transm=1, alpha=.15), rt)
    box('balcony', (5, 1.6, .05), (-.1, Y1 + .9, -.03), mat('MV_BalFloor', 0xc8c4bc, 0, .8), rt)
    box('bal_rail', (5, .05, 1.0), (-.1, Y1 + 1.7, .5), mat('MV_Rail', 0xffffff, 0, .05, transm=1, alpha=.25), rt)
    skyline_png(os.path.join(TEX, 'ra_skyline.png'))
    plane_uv('view', 22, 9, (-.1, Y1 + 9, 3.0), mat('MV_View', 0xffffff, 0, 1, emit_tex='ra_skyline.png', emit_s=2.5, tex='ra_skyline.png', tex_alpha=True), rt)
    plane_uv('sky', 40, 16, (-.1, Y1 + 12, 6.0), mat('MV_Sky', 0xbcd8f0, 0, 1, emit=0xbcd8f0, emit_s=2.5), rt)
    # ghost marks of removed frames
    for q, (x, z, w, h) in enumerate(((-1.5, 1.5, .9, .6), (.4, 1.6, .5, .7), (1.4, 1.4, .6, .45))):
        box(f'mark{q}', (w, .002, h), (x, Y0 + .077, z), mat('MV_Mark', 0xfaf8f4, 0, .9), rt)
        sphere(f'nail{q}', .006, (x, Y0 + .08, z + h / 2 + .03), M_satin(), rt, 6, 4)
    # box stacks
    labels = ['주방', '책', '취급주의', '옷', '욕실', '안방', '그릇 깨짐주의', '서류']
    r = random.Random(4); k = 0
    for sx, sy in ((-2.6, -2.2), (-1.7, -2.3), (2.5, 1.8), (2.6, .9), (1.8, -2.2)):
        z = 0
        for lvl in range(r.randint(2, 4)):
            w, d, h = r.choice(((.6, .45, .45), (.5, .4, .4), (.7, .5, .5)))
            cbox(f'bx{k}', (w, d, h), (sx + r.uniform(-.03, .03), sy, z), rt, labels[k % len(labels)], r.uniform(-.15, .15)); z += h; k += 1
    # open box with flaps
    ob = node('openbox', rt, (-.4, -.9, 0), (0, 0, .3))
    W_, D_b, H_b = .6, .45, .45
    for nm, sz, lc in (('ob_l', (.01, D_b, H_b), (-W_ / 2, 0, H_b / 2)), ('ob_r', (.01, D_b, H_b), (W_ / 2, 0, H_b / 2)), ('ob_f', (W_, .01, H_b), (0, -D_b / 2, H_b / 2)), ('ob_k', (W_, .01, H_b), (0, D_b / 2, H_b / 2)), ('ob_bot', (W_, D_b, .01), (0, 0, .005))):
        box(nm, sz, lc, CARD, ob)
    flaps = []
    for nm, piv, sz, off, ax in (('fl_f', (0, -D_b / 2, H_b), (W_, .01, D_b / 2), (0, 0, D_b / 4), 0), ('fl_k', (0, D_b / 2, H_b), (W_, .01, D_b / 2), (0, 0, D_b / 4), 0),
                                 ('fl_l', (-W_ / 2, 0, H_b), (.01, D_b, D_b / 2), (0, 0, D_b / 4), 1), ('fl_r', (W_ / 2, 0, H_b), (.01, D_b, D_b / 2), (0, 0, D_b / 4), 1)):
        pv = node(f'{nm}_piv', ob, piv)
        box(nm, sz, off, CARD, pv)
        flaps.append((pv, ax, -1 if nm in ('fl_f', 'fl_l') else 1))
    for q in range(3): rbox(f'ob_item{q}', (.15, .2, .25), (-.15 + q * .15, 0, .14), mat(f'MV_Item{q}', (0xf4f0e8, 0x3a6aa0, 0xd84a3a)[q], 0, .6), ob, .02)
    # jajangmyeon on a flat box
    tb = cbox('table_box', (.8, .6, .5), (.6, .2, 0), rt, None)
    for q, x in enumerate((-.18, .18)):
        lathe(f'jj_bowl{q}', [(0, 0), (.06, 0), (.11, .06), (.105, .065), (0, .02)], (x, 0, .5), mat('MV_Bowl', 0xf4f2ec, 0, .3, coat=.5), tb, 20)
        cyl(f'jj_sauce{q}', .1, .02, (x, 0, .545), mat('MV_Jjajang', 0x5a3210, 0, .35, coat=.6), tb, 18)
        stick(f'jj_chop{q}', (x - .06, -.12, .57), (x + .06, .1, .58), .004, M_walnut(), tb, 4)
    box('jj_danmuji', (.12, .1, .01), (0, -.18, .505), mat('MV_Danmuji', 0xf0d830, 0, .5), tb)
    # rolled rug, wrapped TV, ladder, tape gun
    cyl('rug_roll', .14, 2.0, (-2.8, .6, .14), mat('MV_Rug', 0x6a5a8a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1), rt, 18, rot=(PI / 2, 0, 0))
    tv = node('tv_wrapped', rt, (X1 - .2, -.8, 0), (0, 0, -.1))
    rbox('tv_panel', (.08, 1.3, .78), (0, 0, .45), M_blackgloss(), tv, .01)
    rbox('tv_wrap', (.12, 1.36, .84), (0, 0, .45), mat('MV_Bubble', 0xffffff, 0, .15, transm=.7, alpha=.5, ntex='fabric_gray_nrm.jpg', nstr=2), tv, .04)
    ld = node('ladder', rt, (1.5, 1.6, 0), (0, 0, .4))
    alu = mat('MV_Alu', 0xd0d4d8, .9, .35)
    for sx in (-.22, .22):
        stick(f'ld_f{sx}', (sx, -.25, 0), (sx * .7, 0, 1.4), .015, alu, ld, 6)
        stick(f'ld_b{sx}', (sx, .35, 0), (sx * .7, 0, 1.4), .015, alu, ld, 6)
    for q in range(4): box(f'ld_step{q}', (.34 - q * .04, .1, .02), (0, -.21 + q * .055, .3 + q * .3), alu, ld)
    tg = node('tapegun', rt, (.8, -1.3, 0))
    box('tg_handle', (.04, .15, .12), (0, 0, .06), mat('MV_Red', 0xc82020, 0, .5), tg)
    roll = node('tg_roll', tg, (0, .04, .14))
    torus('tg_tape', .045, .02, (0, 0, 0), mat('MV_Tape', 0xc8a868, 0, .25, coat=.6, transm=.2), roll, 20, 8, rot=(0, PI / 2, 0))
    lights = node('lights', rt)
    stick('bulb_cord', (0, 0, H), (0, 0, H - .25), .006, M_blackmatte(), rt, 4)
    sphere('bulb', .05, (0, 0, H - .3), glow('MV_Bulb', 0xfff0d8, 120), lights, 10, 8)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for pv, ax, sg in flaps:
        rot_open = [0, 0, 0]; rot_open[ax] = sg * (2.3 if ax == 0 else -2.3)
        rot_shut = [0, 0, 0]; rot_shut[ax] = sg * (1.5 if ax == 0 else -1.5) * 0
        clip(pv, 'flaps', 'rotation_euler', [(0, tuple(rot_open)), (.3, tuple(rot_open)), (2.0, (0, 0, 0)), (D_, (0, 0, 0))])
        pv.rotation_euler = tuple(rot_open)
    clip(roll, 'tape', 'rotation_euler', [(0, (0, 0, 0)), (2.0, (-2 * PI * 4, 0, 0)), (4.0, (-2 * PI * 8, 0, 0))], linear=True)
    return rt

ROUTES = [('09:30', '부산', '3', '탑승중'), ('09:40', '대구', '5', '대기'), ('09:50', '광주', '2', '대기'), ('10:00', '강릉', '7', '대기'), ('10:10', '전주', '4', '대기'), ('10:20', '대전', '1', '대기')]

def board_tex(rows):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(8, 10, 16))
        from a_set_platform_board import FK
        f = ImageFont.truetype(FK, 40); fh = ImageFont.truetype(FK, 34)
        d.rectangle([0, 0, W, 64], fill=(20, 40, 90))
        for x, t in ((40, '출발'), (220, '행선지'), (520, '승차홈'), (720, '상태')): d.text((x, 32), t, font=fh, fill=(220, 230, 255), anchor='lm')
        for i, (tm, dst, gate, st) in enumerate(rows):
            y = 110 + i * 62
            d.text((40, y), tm, font=f, fill=(255, 210, 60), anchor='lm'); d.text((220, y), dst, font=f, fill=(240, 240, 240), anchor='lm')
            d.text((560, y), gate, font=f, fill=(240, 240, 240), anchor='mm')
            d.text((720, y), st, font=f, fill=(90, 255, 120) if st == '탑승중' else (200, 200, 200), anchor='lm')
    return fn

def bus_terminal(rt):
    X0, X1, Y0, Y1, H = -8, 8, -5.5, 5.5, 5.0
    tm = mat('BT_Floor', 0xffffff, 0, .25, tex=_tex('bt_tile.jpg', (512, 512), tile_tex((196, 192, 184), (150, 146, 140), 4)), coat=.5)
    box('floor', (16, 11, .04), (0, 0, -.02), tm, rt); uv_box(rt.children[-1], 2.0)
    box('ceiling', (16, 11, .04), (0, 0, H + .02), mat('BT_Ceil', 0xe4e4e0, 0, .8), rt)
    wm = mat('BT_Wall', 0xe8e2d4, 0, .8)
    gates = [(2.0 + q * 3.0, 3.6 + q * 3.0) for q in range(4)]
    wall('w_back', (X0, Y1), (X1, Y1), rt, [(g0, g1, 0, 2.6) for g0, g1 in gates], z1=H, m=wm, t=.2)
    wall('w_left', (X0, Y0), (X0, Y1), rt, [], z1=H, m=wm, t=.2)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [], z1=H, m=wm, t=.2)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(7.0, 9.0, 0, 2.8)], z1=H, m=wm, t=.2)
    # gates with sliding glass doors
    gate_doors = []
    for q, (g0, g1) in enumerate(gates):
        cx = X0 + (g0 + g1) / 2
        sign(f'bt_gate{q}', [f'{q + 1}번 승차홈'], 1.4, .3, (cx, Y1 - .11, 3.0), (20, 50, 110), (255, 255, 255), rt, res=(560, 120), emit=3)
        for sx in (-1, 1):
            dg = node(f'gdoor{q}{sx}', rt, (cx + sx * .4, Y1, 0))
            box(f'gd{q}{sx}_glass', (.78, .02, 2.55), (0, 0, 1.28), mat('BT_Glass', 0xffffff, 0, .02, transm=1, alpha=.2), dg)
            box(f'gd{q}{sx}_frame', (.04, .04, 2.55), (sx * .38, 0, 1.28), M_satin(), dg)
            if q == 2: gate_doors.append((dg, sx))
    box('platform_out', (16, 6, .04), (0, Y1 + 3, -.03), mat('BT_Plat', 0x8a8884, 0, .8), rt)
    bus = node('coach', rt, (X0 + 8.8, Y1 + 3.2, 0))
    box('cb_body', (11, 2.5, 3.0), (0, 0, 1.75), mat('BT_Bus', 0xf4f4f0, .3, .3, coat=1), bus)
    box('cb_stripe', (11.02, 2.52, .4), (0, 0, 1.3), mat('BT_BusStripe', 0x1a4ab0, .3, .3, coat=1), bus)
    box('cb_win', (10, 2.52, .9), (.3, 0, 2.5), mat('BT_BusGlass', 0x101418, .2, .05, coat=1), bus)
    for x in (-3.5, 3.5):
        for sy in (-1, 1): cyl(f'cb_tire{x}{sy}', .5, .3, (x, sy * 1.15, .5), mat('BT_Tire', 0x111111, 0, .8), bus, 18, rot=(PI / 2, 0, 0))
    # seat rows facing +y (toward gates)
    seat_m = mat('BT_Seat', 0x2a5aa8, .5, .35, coat=.5)
    for row in range(5):
        y = -2.8 + row * 1.25
        for blk, bx in enumerate((-4.5, 1.5)):
            g = node(f'seats{row}{blk}', rt, (bx, y, 0))
            stick(f'sr{row}{blk}_beam', (-1.6, 0, .4), (1.6, 0, .4), .03, M_satin(), g, 8)
            for sx in (-1.4, 1.4): box(f'sr{row}{blk}_leg{sx}', (.06, .5, .4), (sx, 0, .2), M_satin(), g)
            for q in range(6):
                x = -1.375 + q * .55
                rbox(f'sr{row}{blk}_s{q}', (.48, .45, .04), (x, 0, .45), seat_m, g, .015)
                rbox(f'sr{row}{blk}_b{q}', (.48, .04, .42), (x, -.24, .7), seat_m, g, .015, rot=(.15, 0, 0))
    # board + clock on back wall above gates
    brd = node('board', rt, (-5.0, Y1 - .13, 3.2))
    box('brd_frame', (3.4, .06, 1.6), (0, .02, 0), M_blackmatte(), brd)
    ba = node('brd_a', brd); bb = node('brd_b', brd)
    plane_uv('brd_scr_a', 3.2, 1.45, (0, -.015, 0), mat('BT_BoardA', 0xffffff, 0, .5, emit_tex=_tex('bt_board_a.jpg', (900, 480), board_tex(ROUTES)), emit_s=2.5, tex='bt_board_a.jpg'), ba)
    rows_b = [('09:40', '대구', '5', '탑승중')] + ROUTES[2:] + [('10:30', '포항', '6', '대기')]
    plane_uv('brd_scr_b', 3.2, 1.45, (0, -.016, 0), mat('BT_BoardB', 0xffffff, 0, .5, emit_tex=_tex('bt_board_b.jpg', (900, 480), board_tex(rows_b)), emit_s=2.5, tex='bt_board_b.jpg'), bb)
    bb.scale = OFF
    ck = node('clock', rt, (0, Y1 - .12, 4.2))
    cyl('ck_face', .45, .05, (0, 0, 0), mat('BT_Clock', 0xf8f8f4, 0, .4), ck, 32, rot=(PI / 2, 0, 0))
    torus('ck_rim', .45, .03, (0, -.02, 0), M_satin(), ck, 32, 8, rot=(PI / 2, 0, 0))
    stick('ck_hr', (0, -.035, 0), (.15, -.035, .18), .012, M_blackmatte(), ck, 4)
    stick('ck_min', (0, -.04, 0), (0, -.04, .36), .008, M_blackmatte(), ck, 4)
    sign('bt_name', ['KURO 고속버스터미널'], 5.0, .6, (4.0, Y1 - .11, 4.3), (20, 50, 110), (255, 255, 255), rt, res=(1400, 168), emit=2)
    # ticket windows on left wall facing +x
    tw = node('ticket', rt, (X0 + .5, 0, 0), (0, 0, PI / 2))
    box('tw_counter', (5.0, .7, 1.05), (0, .1, .525), mat('BT_Counter', 0xd8d2c4, 0, .5), tw)
    box('tw_top', (5.1, .8, .05), (0, .05, 1.07), mat('BT_Granite', 0x3a3a3e, 0, .25, coat=.5), tw)
    for q in range(3):
        x = -1.6 + q * 1.6
        box(f'tw_glass{q}', (1.3, .02, 1.1), (x, .15, 1.65), mat('BT_Glass', 0xffffff, 0, .02, transm=1, alpha=.2), tw)
        box(f'tw_slot{q}', (.4, .2, .06), (x, -.15, 1.12), M_satin(), tw)
        sign(f'bt_win{q}', [f'매표 {q + 1}'], .7, .2, (x, .14, 2.35), (20, 50, 110), (255, 255, 255), tw, res=(350, 100), emit=3)
    box('tw_back', (5.0, .05, 2.5), (0, .5, 1.25), mat('BT_Office', 0x9aa4b0, 0, .7), tw)
    for q, x in enumerate((-3.3, -2.5)):
        ks = node(f'kiosk{q}', rt, (X0 + .45, x, 0), (0, 0, PI / 2))
        rbox(f'ks{q}_body', (.6, .4, 1.6), (0, 0, .8), mat('BT_Kiosk', 0xf4f4f0, .2, .4), ks, .03)
        box(f'ks{q}_scr', (.45, .02, .6), (0, -.205, 1.15), glow('BT_KioskScr', 0x5a9aff, 4), ks)
        sign(f'bt_kiosk{q}', ['무인발권기'], .5, .1, (0, -.21, 1.52), (244, 244, 240), (20, 50, 110), ks, res=(400, 80), emit=0)
    # snack stall at right
    st = node('stall', rt, (X1 - 1.2, -2.5, 0), (0, 0, -PI / 2))
    box('st_counter', (2.4, .6, 1.0), (0, 0, .5), mat('BT_StallWood', 0xffffff, 0, .5, tex='wood_pine_col.jpg'), st)
    box('st_shelf', (2.4, .4, 1.6), (0, .6, 1.4), mat('BT_StallBack', 0x3a3a3e, 0, .6), st)
    for q in range(16): rbox(f'st_snack{q}', (.12, .08, .18), (-1.0 + (q % 8) * .28, .45, 1.0 + (q // 8) * .45), mat(f'BT_Snack{q % 4}', (0xd83a2a, 0xf0c020, 0x2a8a3a, 0x3a5ad8)[q % 4], 0, .5, coat=.3), st, .01)
    for q in range(5): cyl(f'st_hodu{q}', .02, .02, (-.6 + q * .1, -.1, 1.01), mat('BT_Hodu', 0x9a6a30, 0, .6), st, 10)
    sign('bt_stall', ['호두과자 · 김밥 · 음료'], 2.0, .3, (0, -.31, 1.85), (200, 60, 30), (255, 245, 220), st, res=(800, 120), emit=1.5)
    plant('bt_plant_a', rt, (X0 + .6, Y1 - .7, 0)); plant('bt_plant_b', rt, (X1 - .6, Y1 - .7, 0))
    lights = node('lights', rt)
    for x in (-6, -3, 0, 3, 6):
        for y in (-3.5, 0, 3.0): box(f'pan{x}{y}', (1.8, .35, .04), (x, y, H - .04), glow('BT_Panel', 0xf4f8ff, 16), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(ba, 'board', 'scale', [(0, (1, 1, 1)), (1.5, (1, 1, 1)), (1.55, OFF), (D_, OFF)])
    clip(bb, 'board', 'scale', [(0, OFF), (1.5, OFF), (1.55, (1, 1, 1)), (D_, (1, 1, 1))])
    for dg, sx in gate_doors:
        p = tuple(dg.location)
        clip(dg, 'gate', 'location', [(0, p), (.4, p), (1.6, (p[0] + sx * .75, p[1], p[2])), (D_, (p[0] + sx * .75, p[1], p[2]))])
        dg.location = p
    return rt

for f in (moving_day, bus_terminal): f.keep_origin = True
ASSETS = {'ka_set_moving_day': moving_day, 'ka_set_bus_terminal': bus_terminal}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
