"""Walk-in set: Korean neighbourhood police box / 지구대 (about 11 x 8 m), built to walk through with a camera.
Glass entrance with blue sign band, public counter with partition and complaint forms, waiting bench and water dispenser,
four officer desks with monitors and files, patrol-schedule whiteboard and area map, holding cell with bars and bench,
interview room with table and one-way window, gear lockers and a rack of reflective vests, ceiling panel lights.
Clips: 'illuminate' (panel lights flicker on), 'open' (entrance door slides, cell door slides shut), 'flicker' (one tired tube).
Faces -y (street side).  All names fictional (KURO).  run: python3 a_set_police.py"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_set_aptunit import wall, window_wall, M_glasw, M_frame, plant

PI = math.pi
H = 2.8
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
X0, X1, Y0, Y1 = -5.5, 5.5, -4.0, 4.0
OFF = (.001, .001, .001)

def M_wall(): return mat('PS_Wall', 0xe8e8e2, 0, .8)
def M_floor(): return mat('PS_Floor', 0xffffff, 0, .35, tex='tile_white_col.jpg', ntex='tile_white_nrm.jpg', nstr=.4, coat=.2)
def M_blue(): return mat('PS_Blue', 0x1a3a7a, 0, .4)
def M_desk(): return mat('PS_Desk', 0xd8d4cc, 0, .4)
def M_grey(): return mat('PS_Grey', 0x8a8e92, .6, .4)
def M_panel(): return mat('PS_Panel', 0xf6f8ff, 0, .2, emit=0xf0f4ff, emit_s=7)

def sign_tex(txt, bg, fg, size=(900, 160), fs=96, font=FK):
    def f(im, d):
        W, Hh = im.size; d.rectangle([0, 0, W, Hh], fill=bg)
        d.text((W / 2, Hh / 2), txt, font=ImageFont.truetype(font, fs), fill=fg, anchor='mm')
    return f

def map_tex(im, d):
    W, Hh = im.size; d.rectangle([0, 0, W, Hh], fill=(236, 240, 228)); r = random.Random(3)
    for i in range(40):
        x = r.randint(0, W); d.line([(x, 0), (x + r.randint(-200, 200), Hh)], fill=(250, 250, 250), width=r.randint(4, 12))
    for i in range(30):
        y = r.randint(0, Hh); d.line([(0, y), (W, y + r.randint(-150, 150))], fill=(250, 250, 250), width=r.randint(4, 12))
    d.polygon([(0, Hh * .7), (W * .4, Hh * .6), (W, Hh * .75), (W, Hh * .85), (0, Hh * .82)], fill=(150, 190, 220))
    for i in range(12):
        x, y = r.randint(40, W - 40), r.randint(40, int(Hh * .6)); d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(220, 40, 40))
    d.rectangle([0, 0, W, 60], fill=(26, 58, 122)); d.text((W / 2, 30), 'KURO PATROL AREA', font=ImageFont.truetype(FB, 36), fill=(255, 255, 255), anchor='mm')

def board_tex(im, d):
    W, Hh = im.size; d.rectangle([0, 0, W, Hh], fill=(250, 250, 250)); d.rectangle([0, 0, W, 6], fill=(150, 150, 150))
    d.text((W / 2, 40), '근무 일정표', font=ImageFont.truetype(FK, 44), fill=(26, 58, 122), anchor='mm')
    for r_ in range(6):
        y = 90 + r_ * 60; d.line([(30, y), (W - 30, y)], fill=(180, 180, 180), width=2)
        for c in range(5):
            if (r_ + c) % 3: d.text((80 + c * 150, y + 30), ['주간', '야간', '순찰', '비번', '교육'][(r_ * 2 + c) % 5], font=ImageFont.truetype(FK, 28), fill=[(30, 30, 30), (200, 40, 40), (30, 90, 200)][(r_ + c) % 3], anchor='mm')

def desk_unit(name, rt, loc, rz=0.0, rnd=None):
    g = node(name, rt, loc, (0, 0, rz))
    rbox(f'{name}_top', (1.4, .7, .03), (0, 0, .74), M_desk(), g, .006)
    rbox(f'{name}_ped', (.42, .62, .7), (.45, 0, .35), M_grey(), g, .006)
    for k in range(3): box(f'{name}_drw{k}', (.38, .005, .2), (.45, -.311, .14 + k * .23), mat('PS_Gap', 0x5a5e62, 0, .5), g)
    for sx in (-1,): stick(f'{name}_leg', (-.66, -.3, 0), (-.66, -.3, .73), .02, M_grey(), g, 8); stick(f'{name}_leg2', (-.66, .3, 0), (-.66, .3, .73), .02, M_grey(), g, 8)
    rbox(f'{name}_mon', (.55, .03, .33), (-.1, .2, 1.1), M_blackgloss(), g, .008)
    plane_uv(f'{name}_scr', .52, .3, (-.1, .183, 1.1), mat('PS_Screen', 0xffffff, 0, .2, tex=_tex('ps_screen.jpg', (640, 360), lambda im, d: (d.rectangle([0, 0, 640, 360], fill=(230, 236, 246)), d.rectangle([0, 0, 640, 40], fill=(26, 58, 122)), d.text((20, 20), 'KURO POLICE  CASE SYSTEM', font=ImageFont.truetype(FB, 20), fill=(255, 255, 255), anchor='lm'), [d.rectangle([20, 60 + i * 34, 620, 86 + i * 34], fill=(255, 255, 255), outline=(200, 205, 215)) for i in range(8)])), emit_tex=True, emit=0xffffff, emit_s=1.2), g)
    stick(f'{name}_neck', (-.1, .24, .76), (-.1, .24, .95), .015, M_satin(), g, 8)
    rbox(f'{name}_kb', (.42, .14, .02), (-.1, -.12, .765), M_blackmatte(), g, .005)
    rbox(f'{name}_phone', (.18, .2, .07), (.4, .15, .79), M_blackmatte(), g, .02)
    rnd = rnd or random.Random(name)
    for k in range(rnd.randint(2, 4)):
        col = rnd.choice([0x2a5ac8, 0xc82a2a, 0xe8c030, 0x3a8a4a])
        rbox(f'{name}_file{k}', (.24, .32, .03), (.2 + rnd.uniform(-.1, .1), -.1, .77 + k * .03), mat(f'PS_File{col:06x}', col, 0, .6), g, .004, rot=(0, 0, rnd.uniform(-.2, .2)))
    ch = node(f'{name}_chair', g, (-.1, -.62, 0))
    rbox(f'{name}_seat', (.5, .48, .08), (0, 0, .47), mat('PS_ChairFab', 0x1a1a1e, 0, .8), ch, .03)
    rbox(f'{name}_back', (.48, .06, .6), (0, -.26, .86), mat('PS_ChairFab', 0x1a1a1e, 0, .8), ch, .03, rot=(.12, 0, 0))
    stick(f'{name}_gas', (0, 0, .1), (0, 0, .44), .02, M_chrome(), ch, 8)
    for i in range(5):
        a = i * 2 * PI / 5; stick(f'{name}_cl{i}', (0, 0, .1), (math.cos(a) * .28, math.sin(a) * .28, .04), .013, M_blackmatte(), ch, 6)
    return g

def police(rt):
    box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), M_floor(), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('PS_Ceil', 0xf2f2f0, 0, .9, tex='concrete_col.jpg'), rt)
    for i in range(12): box(f'ceil_grid_x{i}', (X1 - X0, .02, .01), (0, Y0 + i * .7, H - .005), M_grey(), rt)
    # walls: back, sides, front glazing with door
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=M_wall())
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=M_wall())
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=M_wall())
    box('wainscot_b', (X1 - X0, .02, 1.0), (0, Y1 - .07, .5), M_blue(), rt)
    window_wall(rt, X0 + .06, 1.4, Y0, .02, 2.4, 6, 'front_win')
    window_wall(rt, 3.3, X1 - .06, Y0, .02, 2.4, 2, 'front_win2')
    box('front_head', (X1 - X0, .14, H - 2.4), (0, Y0, (H + 2.4) / 2), M_wall(), rt)
    door = node('entrance', rt, (2.35, Y0 - .03, 0))
    for k, (sz, lc) in enumerate((((.05, .06, 2.38), (-.92, 0, 1.19)), ((.05, .06, 2.38), (.92, 0, 1.19)), ((1.9, .06, .08), (0, 0, 2.36)), ((1.9, .06, .14), (0, 0, .07)))):
        box(f'door_frame{k}', sz, lc, M_frame(), door)
    box('door_glass', (1.8, .012, 2.16), (0, 0, 1.22), M_glasw(), door)
    stick('door_bar', (-.7, -.05, 1.0), (.7, -.05, 1.0), .015, M_satin(), door, 8)
    for k, t in enumerate(('지구대', 'KURO POLICE')):
        plane_uv(f'door_sticker{k}', .8 if k == 0 else 1.0, .18, (0, -.01, 1.55 - k * .25), mat(f'PS_DoorSticker{k}', 0xffffff, 0, .4, tex=_tex(f'ps_door{k}.jpg', (500, 110), sign_tex(t, (26, 58, 122), (255, 255, 255), (500, 110), 64 if k == 0 else 54, FK if k == 0 else FB))), door)
    # outside sign band
    rbox('sign_band', (X1 - X0 + .2, .2, .5), (0, Y0 - .15, H + .25), M_blue(), rt, .01)
    plane_uv('sign_text', 6.0, .4, (0, Y0 - .252, H + .25), mat('PS_Sign', 0xffffff, 0, .3, tex=_tex('ps_sign.jpg', (1500, 100), sign_tex('KURO 경찰  지구대', (26, 58, 122), (255, 255, 255), (1500, 100), 72)), emit_tex=True, emit=0xffffff, emit_s=1.5), rt)
    # public counter
    rbox('counter', (4.2, .7, 1.05), (-1.2, -1.3, .525), M_desk(), rt, .01)
    rbox('counter_top', (4.3, .8, .04), (-1.2, -1.3, 1.07), mat('PS_CounterTop', 0x5a5e62, .2, .3, coat=.3), rt, .006)
    box('counter_front', (4.2, .02, .9), (-1.2, -1.66, .5), M_blue(), rt)
    for k in range(3): box(f'partition{k}', (1.2, .012, .55), (-2.6 + k * 1.4, -1.35, 1.36), M_glasw(), rt)
    for k in range(3): box(f'partition_slot{k}', (.35, .015, .08), (-2.6 + k * 1.4, -1.35, 1.13), mat('PS_Slot', 0x1a1a1a, 0, .5), rt)
    for k in range(3):
        rbox(f'form_tray{k}', (.3, .22, .04), (-2.6 + k * 1.4, -1.85, 1.11), mat('PS_Tray', 0x2a2a2e, 0, .5), rt, .006)
        for j in range(3): box(f'form{k}_{j}', (.21, .29, .002), (-2.6 + k * 1.4, -1.85, 1.13 + j * .003), mat('PS_Paper', 0xf8f8f4, 0, .7), rt, rot=(0, 0, .05 * j))
        stick(f'pen{k}', (-2.45 + k * 1.4, -1.9, 1.095), (-2.35 + k * 1.4, -1.8, 1.095), .004, M_blackmatte(), rt, 6)
    plane_uv('counter_sign', 1.2, .2, (-1.2, -1.672, .85), mat('PS_CounterSign', 0xffffff, 0, .3, tex=_tex('ps_counter.jpg', (600, 100), sign_tex('민원 접수', (26, 58, 122), (255, 255, 255), (600, 100), 64))), rt)
    # waiting area
    for k in range(2):
        b = node(f'bench{k}', rt, (-3.9 + k * 1.6, -3.3, 0))
        for i in range(3):
            rbox(f'b_seat{k}_{i}', (.48, .45, .06), (-.5 + i * .5, 0, .45), mat('PS_SeatBlue', 0x2a5ac8, 0, .4), b, .03)
            rbox(f'b_back{k}_{i}', (.46, .05, .4), (-.5 + i * .5, .22, .72), mat('PS_SeatBlue', 0x2a5ac8, 0, .4), b, .02, rot=(-.15, 0, 0))
        box(f'b_beam{k}', (1.5, .06, .06), (0, 0, .4), M_grey(), b)
        for s in (-1, 1): stick(f'b_leg{k}{s}', (s * .6, 0, 0), (s * .6, 0, .4), .025, M_grey(), b, 8)
    wd = node('water', rt, (-5.15, -2.0, 0))
    rbox('wd_body', (.32, .34, 1.0), (0, 0, .5), mat('PS_WdBody', 0xf2f2ee, 0, .4), wd, .02)
    lathe('wd_bottle', [(0, 0), (.13, 0), (.14, .3), (.08, .38), (.04, .4), (0, .4)], (0, 0, 1.0), mat('PS_WdBottle', 0x8ac8f0, 0, .05, transm=.8, alpha=.5), wd, 24)
    for k in range(5): lathe(f'cup{k}', [(0, 0), (.025, 0), (.032, .08), (0, .08)], (.12, .08, .3 + k * .02), mat('PS_PaperCup', 0xf8f8f4, 0, .5), wd, 16)
    plant('plant_lobby', rt, (-5.1, -3.6, 0), 1.0)
    # officer desks
    rnd = random.Random(11)
    for i, (x, y) in enumerate(((-3.4, .6), (-1.6, .6), (.4, .6), (-3.4, 2.4))):
        desk_unit(f'desk{i}', rt, (x, y, 0), PI, rnd)
    # boards: map + schedule on the back wall
    plane_uv('area_map', 2.0, 1.3, (-2.6, Y1 - .075, 1.7), mat('PS_Map', 0xffffff, 0, .5, tex=_tex('ps_map.jpg', (1000, 650), map_tex)), rt, rot=(0, 0, PI))
    rbox('wb_frame', (1.7, .03, 1.1), (-.4, Y1 - .07, 1.65), M_satin(), rt, .01)
    plane_uv('whiteboard', 1.64, 1.04, (-.4, Y1 - .088, 1.65), mat('PS_Board', 0xffffff, 0, .3, tex=_tex('ps_board.jpg', (820, 520), board_tex)), rt, rot=(0, 0, PI))
    cyl('clock', .17, .03, (-4.5, Y1 - .08, 2.3), mat('PS_Clock', 0xffffff, 0, .4), rt, 32, rot=(PI / 2, 0, 0))
    for k, a in enumerate((.4, 2.1)):
        box(f'clock_hand{k}', (.012, .005, .12 - k * .03), (-4.5 + math.sin(a) * .05, Y1 - .1, 2.3 + math.cos(a) * .05), M_blackmatte(), rt, rot=(0, a, 0))
    # lockers + vest rack (back-left corner)
    for k in range(4):
        rbox(f'locker{k}', (.45, .5, 1.9), (-5.2, 1.0 + k * .47, .95), M_grey(), rt, .006, rot=(0, 0, 0))
        stick(f'locker_h{k}', (-4.97, .85 + k * .47, 1.0), (-4.97, .85 + k * .47, 1.15), .008, M_satin(), rt, 6)
        for j in range(3): box(f'locker_vent{k}{j}', (.005, .25, .015), (-4.974, 1.0 + k * .47, 1.7 + j * .04), mat('PS_Gap', 0x5a5e62, 0, .5), rt)
    stick('vest_rail', (-4.6, 3.0, 1.7), (-4.6, 3.8, 1.7), .015, M_satin(), rt, 8)
    for k in range(3):
        y = 3.1 + k * .3
        sculpt(f'vest{k}', [E((-4.6, y, 1.35), 1, (.05, .2, .32))], rt, mat('PS_Vest', 0xd8f020, 0, .5), res=.012)
        box(f'vest_stripe{k}', (.105, .41, .04), (-4.6, y, 1.25), mat('PS_Reflect', 0xe8e8e8, .6, .2), rt)
    # holding cell (right back)
    cx0, cx1, cy0, cy1 = 2.2, 5.44, 1.6, 3.94
    wall('cell_wall', (cx0, cy0), (cx0, cy1), rt, z1=H, m=M_wall())
    bars = mat('PS_Bars', 0x5a5e62, .8, .35)
    box('cell_top_rail', (cx1 - cx0, .08, .08), ((cx0 + cx1) / 2, cy0, 2.3), bars, rt)
    box('cell_bot_rail', (cx1 - cx0, .08, .06), ((cx0 + cx1) / 2, cy0, .03), bars, rt)
    for i in range(int((cx1 - cx0 - 1.0) / .13)):
        x = cx0 + 1.0 + i * .13
        stick(f'cell_bar{i}', (x, cy0, 0), (x, cy0, 2.3), .014, bars, rt, 8)
    box('wall_above_cell', (cx1 - cx0, .12, H - 2.34), ((cx0 + cx1) / 2, cy0, (H + 2.34) / 2), M_wall(), rt)
    cd = node('cell_door', rt, (cx0 + .05, cy0 - .08, 0))
    for i in range(7): stick(f'cd_bar{i}', (.06 + i * .13, 0, .05), (.06 + i * .13, 0, 2.25), .014, bars, cd, 8)
    for z in (.1, 1.1, 2.2): box(f'cd_rail{z}', (.9, .05, .05), (.45, 0, z), bars, cd)
    rbox('cd_lock', (.1, .08, .16), (.85, 0, 1.1), bars, cd, .01)
    rbox('cell_bench', (2.4, .45, .06), ((cx0 + cx1) / 2 + .2, cy1 - .3, .45), mat('PS_Bench', 0x9a9a96, 0, .6), rt, .01)
    box('cell_bench_base', (2.4, .4, .42), ((cx0 + cx1) / 2 + .2, cy1 - .3, .21), mat('PS_Conc', 0xb8b6b0, 0, .8, tex='concrete_col.jpg'), rt)
    box('cell_cam_mount', (.1, .1, .06), (cx1 - .15, cy1 - .15, H - .05), M_satin(), rt)
    sphere('cell_cam', .06, (cx1 - .15, cy1 - .15, H - .11), mat('PS_Dome', 0x1a1c20, .3, .05, coat=1), rt, 16, 10, (1, 1, .8))
    # interview room (right front, glass partition)
    ix0, iy0, iy1 = 3.0, -1.6, 1.4
    wall('int_wall_l', (ix0, iy0), (ix0, iy1), rt, [(.3, 1.3, 0, 2.1), (1.8, 2.8, 1.0, 2.0)], z1=H, m=M_wall())
    wall('int_wall_f', (ix0, iy0), (X1, iy0), rt, z1=H, m=M_wall())
    wall('int_wall_b', (ix0, iy1), (cx0 + 0, iy1), rt, z1=H, m=M_wall()) if False else wall('int_wall_b', (ix0, iy1), (X1, iy1), rt, z1=H, m=M_wall())
    box('oneway', (.01, 1.0, 1.0), (ix0, iy0 + 2.3, 1.5), mat('PS_OneWay', 0x2a3038, .8, .05), rt)
    rbox('int_table', (1.2, .8, .04), (4.3, -.1, .74), M_desk(), rt, .006)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'int_leg{sx}{sy}', (4.3 + sx * .55, -.1 + sy * .35, 0), (4.3 + sx * .55, -.1 + sy * .35, .73), .02, M_grey(), rt, 8)
    for k, (x, rz) in enumerate(((3.6, -PI / 2), (5.0, PI / 2))):
        c = node(f'int_chair{k}', rt, (x, -.1, 0), (0, 0, rz))
        rbox(f'ic_seat{k}', (.44, .44, .05), (0, 0, .46), mat('PS_ChairGrey', 0x4a4a4e, 0, .6), c, .015)
        rbox(f'ic_back{k}', (.44, .04, .42), (0, .21, .7), mat('PS_ChairGrey', 0x4a4a4e, 0, .6), c, .015)
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'ic_leg{k}{sx}{sy}', (sx * .19, sy * .19, 0), (sx * .19, sy * .19, .45), .012, M_satin(), c, 6)
    lathe('int_lamp', [(0, .2), (.03, .2), (.22, 0), (.23, -.01)], (4.3, -.1, 1.7), M_satin(), rt, 32, close_bot=False)
    stick('int_lamp_wire', (4.3, -.1, H), (4.3, -.1, 1.9), .003, M_blackmatte(), rt, 4)
    rbox('int_folder', (.24, .32, .02), (4.1, -.15, .77), mat('PS_File', 0xc82a2a, 0, .6), rt, .004)
    rbox('int_recorder', (.14, .08, .03), (4.5, 0, .775), M_blackmatte(), rt, .008)
    # ceiling panels
    panels = node('panels', rt); tired = None
    for i, (x, y) in enumerate(((-3.6, -2.6), (-1.0, -2.6), (1.6, -2.6), (-3.6, 1.4), (-1.0, 1.4), (1.6, 1.4), (4.2, 2.7), (4.2, -.1), (-3.6, 3.3), (-1.0, 3.3))):
        rbox(f'panel_frame{i}', (1.22, .62, .03), (x, y, H - .02), M_satin(), rt, .004)
        p = box(f'panel{i}', (1.18, .58, .01), (x, y, H - .04), M_panel(), panels if i != 4 else rt)
        if i == 4: tired = p
    int_light = node('int_light', rt); sphere('int_bulb', .06, (4.3, -.1, 1.72), mat('PS_Bulb', 0xfff2d8, 0, .2, emit=0xffd8a0, emit_s=12), int_light, 16, 10)
    # clips
    D = 4.0
    clip(panels, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (.55, OFF), (.62, (1, 1, 1)), (D, (1, 1, 1))])
    clip(int_light, 'illuminate', 'scale', [(0, OFF), (1.2, OFF), (1.25, (1, 1, 1)), (D, (1, 1, 1))])
    k = [(0, (1, 1, 1))]; t = 0.0; r = random.Random(5)
    while t < 3.6:
        t += r.uniform(.2, .9); k.append((t, OFF)); t += r.uniform(.04, .15); k.append((t, (1, 1, 1)))
    k.append((D, (1, 1, 1))); clip(tired, 'flicker', 'scale', k)
    clip(door, 'open', 'location', [(0, (2.35, Y0 - .03, 0)), (.4, (2.35, Y0 - .03, 0)), (1.5, (3.95, Y0 - .1, 0)), (D, (3.95, Y0 - .1, 0))])
    clip(cd, 'open', 'location', [(0, (cx0 + .05 + .9, cy0 - .08, 0)), (1.6, (cx0 + .05 + .9, cy0 - .08, 0)), (2.6, (cx0 + .05, cy0 - .08, 0)), (D, (cx0 + .05, cy0 - .08, 0))])

ASSETS = {'ka_set_police': police}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
