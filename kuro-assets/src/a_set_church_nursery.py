"""Walk-in sets: church sanctuary and hospital newborn nursery.
ka_set_church: church sanctuary (about 14 x 20 m): two blocks of wooden pews with hymnals, a carpeted centre aisle, a raised
  chancel with a pulpit, a communion table with candles and flowers, choir seats, an upright piano and an electronic organ, a
  large wooden cross on the back wall with a lit halo, coloured glass windows on both sides, pendant lights and a balcony
  rail at the rear.  Clips: 'illuminate', 'glow' (cross halo brightens), 'flicker' (candles).
ka_set_nursery: hospital newborn nursery with a viewing corridor: a long glass window, rows of clear bassinets on trolleys
  with name cards and swaddled babies, an infant warmer, a weighing scale, a sink, cabinets, a nurses' desk, a wall clock
  and a corridor bench with balloons.  Clips: 'breathe' (swaddled babies breathe), 'illuminate', 'roll' (a bassinet is
  wheeled to the window).
All names fictional (KURO).  run: python3 a_set_church_nursery.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_set_aptunit import wall, window_wall, plant

PI = math.pi
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def glow(name, col, s=8): return mat(name, col, 0, .2, emit=col, emit_s=s)
def sign_tex(text, bg, fg, size=(900, 200), fs=100, font=FK):
    return lambda im, d: (d.rectangle([0, 0, size[0], size[1]], fill=bg), d.text((size[0] / 2, size[1] / 2), text, font=ImageFont.truetype(font, fs), fill=fg, anchor='mm'))
def M_oak(): return mat('CN2_Oak', 0xffffff, 0, .45, tex='wood_walnut_col.jpg', coat=.3)
def M_lightoak(): return mat('CN2_LightOak', 0xffffff, 0, .45, tex='wood_pine_col.jpg', coat=.3)

def glass_tex(seed):
    def f(im, d):
        r = random.Random(seed); W, H = im.size
        cols = [(200, 40, 50), (40, 80, 190), (240, 200, 60), (60, 150, 80), (150, 60, 160), (240, 140, 40)]
        for y in range(0, H, 40):
            for x in range(0, W, 40):
                d.polygon([(x, y), (x + 40, y + r.randint(-6, 6)), (x + 40 + r.randint(-6, 6), y + 40), (x, y + 40)], fill=r.choice(cols), outline=(30, 30, 30))
        d.ellipse([W * .2, H * .15, W * .8, H * .45], fill=(250, 230, 160), outline=(30, 30, 30), width=6)
        d.line([(W / 2, H * .5), (W / 2, H * .9)], fill=(30, 30, 30), width=10); d.line([(W * .3, H * .62), (W * .7, H * .62)], fill=(30, 30, 30), width=10)
    return f

def church(rt):
    X0, X1, Y0, Y1, H = -7, 7, -10, 10, 8.0
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('CN2_Floor', 0xffffff, 0, .4, tex='wood_pine_col.jpg', coat=.3), rt), 1.5)
    box('aisle_carpet', (1.6, 15, .01), (0, -2.5, .005), mat('CN2_Carpet', 0x8a1a2a, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1.2), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('CN2_Ceil', 0xf0ece4, 0, .9), rt)
    for k in range(9): box(f'beam{k}', (X1 - X0, .25, .35), (0, Y0 + 1 + k * 2.25, H - .18), M_oak(), rt)
    wm = mat('CN2_Wall', 0xf2ede2, 0, .8)
    wins = [(2.0 + k * 3.2, 3.2 + k * 3.2, 2.0, 6.0) for k in range(5)]
    wall('w_left', (X0, Y0), (X0, Y1), rt, wins, z1=H, m=wm, t=.2)
    wall('w_right', (X1, Y0), (X1, Y1), rt, wins, z1=H, m=wm, t=.2)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.2)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(6.2, 7.8, 0, 3.0)], z1=H, m=wm, t=.2)
    for s in (-1, 1):
        for k, (a, b, z0, z1) in enumerate(wins):
            y = Y0 + (a + b) / 2
            plane_uv(f'sglass{s}{k}', 1.2, 4.0, (s * X1, y, 4.0), mat(f'CN2_SG{k}', 0xffffff, 0, .3, tex=_tex(f'cn2_sg{k}.jpg', (240, 800), glass_tex(k)), emit_tex=True, emit=0xffffff, emit_s=2.0, double=True), rt, rot=(0, 0, -s * PI / 2))
    # chancel
    box('chancel', (12, 4.5, .6), (0, Y1 - 2.4, .3), M_oak(), rt)
    for k in range(3): box(f'chancel_step{k}', (3.0, .35, .2 * (k + 1)), (0, Y1 - 4.85 - (2 - k) * .35, .1 * (k + 1)), M_oak(), rt)
    rbox('pulpit', (1.2, .8, 1.15), (0, Y1 - 3.6, 1.18), M_oak(), rt, .02)
    rbox('pulpit_top', (1.3, .85, .05), (0, Y1 - 3.6, 1.78), M_oak(), rt, .01, rot=(-.15, 0, 0))
    plane_uv('pulpit_cross', .3, .4, (0, Y1 - 4.015, 1.25), mat('CN2_PulpitX', 0xffffff, 0, .4, tex=_tex('cn2_px.jpg', (150, 200), lambda im, d: (d.rectangle([0, 0, 150, 200], fill=(90, 60, 40)), d.rectangle([65, 20, 85, 180], fill=(220, 190, 120)), d.rectangle([30, 60, 120, 80], fill=(220, 190, 120))))), rt)
    tube('pulpit_mic', [(.3, Y1 - 3.4, 1.8), (.3, Y1 - 3.6, 2.0), (.25, Y1 - 3.85, 2.05)], .006, M_blackmatte(), rt, 6)
    rbox('comm_table', (2.2, .8, .9), (0, Y1 - 1.8, 1.05), mat('CN2_Cloth', 0xf4f2ea, 0, .7), rt, .01)
    candles = []
    for s in (-1, 1):
        lathe(f'candlestick{s}', [(0, 0), (.08, 0), (.02, .05), (.02, .4), (.05, .42), (0, .42)], (s * .8, Y1 - 1.8, 1.5), mat('CN2_Brass', 0xc8a050, .9, .25), rt, 16)
        cyl(f'candle{s}', .025, .25, (s * .8, Y1 - 1.8, 1.92), mat('CN2_Candle', 0xf8f4ec, 0, .5), rt, 12)
        c = node(f'flame{s}', rt, (s * .8, Y1 - 1.8, 2.2)); sphere(f'flame_m{s}', .016, (0, 0, 0), glow('CN2_Flame', 0xffa040, 25), c, 8, 6, (1, 1, 2)); candles.append(c)
    lathe('flower_vase', [(0, 0), (.08, 0), (.12, .2), (.06, .3), (0, .3)], (0, Y1 - 1.8, 1.5), mat('CN2_Vase', 0xf4f4f0, 0, .2, coat=.6), rt, 20)
    for k in range(12):
        a = k * .52; rr = .12 + (k % 3) * .05
        sphere(f'flower{k}', .05, (math.cos(a) * rr, Y1 - 1.8 + math.sin(a) * rr * .5, 1.9 + (k % 4) * .04), mat(f'CN2_Flower{k % 3}', [0xf8f8f2, 0xe8a0b0, 0xf0d060][k % 3], 0, .6), rt, 10, 6)
    for row in range(2):
        for i in range(8):
            g = node(f'choir{row}_{i}', rt, (-5.5 + i * .55 + (0 if i < 4 else 8.8), Y1 - .7 - row * .8, .6))
            rbox(f'choir_seat{row}_{i}', (.48, .45, .05), (0, 0, .45), mat('CN2_ChoirSeat', 0x8a1a2a, 0, .7), g, .02)
            rbox(f'choir_back{row}_{i}', (.48, .05, .4), (0, .22, .7), M_oak(), g, .02)
            for sx in (-1, 1): box(f'choir_leg{row}_{i}{sx}', (.04, .4, .44), (sx * .2, 0, .22), M_oak(), g)
    piano = node('piano', rt, (-4.0, Y1 - 3.2, .6))
    rbox('piano_body', (1.5, .6, 1.25), (0, 0, .625), M_blackgloss(), piano, .02)
    box('piano_keys', (1.3, .25, .04), (0, -.4, .75), mat('CN2_Keys', 0xf4f4f0, 0, .3), piano)
    for k in range(25): box(f'piano_black{k}', (.025, .15, .03), (-.62 + k * .052, -.35, .78), M_blackgloss(), piano) if k % 7 not in (2, 6) else None
    rbox('piano_bench', (.8, .35, .05), (0, -.85, .48), M_blackgloss(), piano, .01)
    organ = node('organ', rt, (4.2, Y1 - 3.2, .6))
    rbox('organ_body', (1.4, .7, 1.0), (0, 0, .5), M_oak(), organ, .02)
    for k in range(2): box(f'organ_keys{k}', (1.1, .2, .03), (0, -.4 - k * .1, .85 + k * .1), mat('CN2_Keys', 0xf4f4f0, 0, .3), organ)
    for k in range(9): stick(f'organ_pipe{k}', (-.6 + k * .15, .2, 1.0), (-.6 + k * .15, .2, 1.4 + .25 * math.sin(PI * k / 8)), .035, mat('CN2_Brass', 0xc8a050, .9, .25), organ, 12)
    # cross + halo on the back wall
    box('cross_v', (.35, .2, 3.6), (0, Y1 - .3, 4.6), M_oak(), rt)
    box('cross_h', (2.0, .2, .35), (0, Y1 - .3, 5.5), M_oak(), rt)
    halo = node('halo', rt, (0, Y1 - .2, 5.2))
    torus('halo_ring', 1.6, .07, (0, 0, 0), glow('CN2_Halo', 0xffe8a0, 14), halo, 64, 8).rotation_euler = (PI / 2, 0, 0)
    cyl('halo_back', 1.55, .02, (0, .08, 0), mat('CN2_HaloBack', 0xfff4dc, 0, .5, emit=0xffe8b0, emit_s=1.6), halo, 48, rot=(PI / 2, 0, 0))
    # pews
    for row in range(11):
        y = Y0 + 2.6 + row * 1.0
        for s in (-1, 1):
            g = node(f'pew{row}{s}', rt, (s * 3.3, y, 0))
            rbox(f'pew_seat{row}{s}', (4.6, .45, .06), (0, 0, .45), M_lightoak(), g, .02)
            rbox(f'pew_back{row}{s}', (4.6, .06, .5), (0, -.24, .78), M_lightoak(), g, .02, rot=(.15, 0, 0))
            rbox(f'pew_rail{row}{s}', (4.6, .2, .03), (0, -.37, .58), M_lightoak(), g, .01)
            for sx in (-1, 1): rbox(f'pew_end{row}{s}{sx}', (.07, .7, .95), (sx * 2.33, -.05, .475), M_oak(), g, .02)
            if row % 2 == 0:
                for j in range(3): rbox(f'hymnal{row}{s}{j}', (.14, .04, .2), (-1.5 + j * 1.5, -.38, .68), mat('CN2_Hymn', 0x1a2a5a, 0, .5), g, .006)
    # rear balcony rail
    box('balcony', (14, 2.0, .3), (0, Y0 + 1.0, 3.2), M_oak(), rt)
    for k in range(29): stick(f'bal_post{k}', (-7 + k * .5, Y0 + 2.0, 3.35), (-7 + k * .5, Y0 + 2.0, 4.2), .02, M_oak(), rt, 6)
    box('bal_rail', (14, .1, .08), (0, Y0 + 2.0, 4.22), M_oak(), rt)
    lights = node('lights', rt)
    for i in range(2):
        for j in range(5):
            x = -3.3 + i * 6.6; y = Y0 + 3 + j * 3
            stick(f'pend_wire{i}{j}', (x, y, H), (x, y, 5.6), .006, M_blackmatte(), rt, 4)
            lathe(f'pend_shade{i}{j}', [(0, .3), (.05, .3), (.35, 0), (.36, -.02)], (x, y, 5.3), mat('CN2_Shade', 0xc8a050, .8, .3), rt, 24, close_bot=False)
            sphere(f'pend_bulb{i}{j}', .1, (x, y, 5.32), glow('CN2_Bulb', 0xffe0b0, 12), lights, 12, 8)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(halo, 'glow', 'scale', [(0, (.8, .8, .8)), (2.0, (1.05, 1.05, 1.05)), (D_, (.8, .8, .8))])
    for k, c in enumerate(candles):
        clip(c, 'flicker', 'scale', [(t, (1, 1, 1 + .2 * math.sin(t * 13 + k * 2))) for t in [i * .1 for i in range(41)]])

# ================================================================ nursery
def bassinet(name, parent, loc, baby_col, label, babies):
    g = node(name, parent, loc)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'{name}_caster{sx}{sy}', .03, .03, (sx * .22, sy * .3, .015), M_blackmatte(), g, 10, rot=(0, PI / 2, 0))
    rbox(f'{name}_cart', (.5, .7, .5), (0, 0, .35), mat('NU_Cart', 0xf2f2ee, 0, .4), g, .02)
    for k in range(2): box(f'{name}_drawer{k}', (.46, .005, .18), (0, -.352, .25 + k * .2), mat('NU_Gap', 0xc8ccd0, 0, .5), g)
    tub = mat('NU_Tub', 0xf0f8ff, 0, .03, transm=.92, alpha=.25)
    for sx in (-1, 1): box(f'{name}_wall_x{sx}', (.01, .7, .3), (sx * .24, 0, .76), tub, g)
    for sy in (-1, 1): box(f'{name}_wall_y{sy}', (.48, .01, .3), (0, sy * .35, .76), tub, g)
    box(f'{name}_mattress', (.46, .68, .04), (0, 0, .63), mat('NU_Sheet', 0xf8f8f6, 0, .8), g)
    b = node(f'{name}_baby', g, (0, .05, .66))
    sculpt(f'{name}_swaddle', [E((0, -.05, .05), 1, (.1, .2, .07))], b, mat(f'NU_Swaddle{baby_col:06x}', baby_col, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.8), res=.008)
    sphere(f'{name}_head', .055, (0, .17, .06), mat('NU_Skin', 0xf0c8a8, 0, .5), b, 16, 10)
    sculpt(f'{name}_cap', [E((0, .2, .09), 1, (.058, .045, .04))], b, mat(f'NU_Cap{baby_col:06x}', baby_col, 0, .85), res=.006)
    babies.append(b)
    plane_uv(f'{name}_card', .16, .1, (0, -.358, .82), mat(f'NU_Card{label}', 0xffffff, 0, .5, tex=_tex(f'nu_card_{label}.jpg', (240, 150), lambda im, d: (d.rectangle([0, 0, 240, 150], fill=(255, 255, 255)), d.rectangle([0, 0, 240, 30], fill=(140, 190, 240) if baby_col == 0xa8c8f0 else (240, 170, 190)), d.text((120, 15), 'KURO', font=ImageFont.truetype(FB, 20), fill=(255, 255, 255), anchor='mm'), d.text((120, 80), f'아기 {label}', font=ImageFont.truetype(FK, 34), fill=(40, 40, 40), anchor='mm'), d.text((120, 125), '3.2kg', font=ImageFont.truetype(FB, 24), fill=(80, 80, 80), anchor='mm')))), g)
    return g

def nursery(rt):
    X0, X1, Y0, Y1, H = -5, 5, -3.5, 3.5, 2.8
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('NU_Floor', 0xe8ecec, 0, .3, tex='tile_white_col.jpg', coat=.4), rt), 1.2)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('NU_Ceil', 0xf6f6f4, 0, .9), rt)
    wm = mat('NU_Wall', 0xf4eee4, 0, .8)
    pastel = mat('NU_Pastel', 0xd8e8f0, 0, .8)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=pastel, t=.15)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.15)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.15)
    wall('w_front', (X0, Y0), (X1, Y0), rt, z1=H, m=wm, t=.15)
    # glass partition between corridor (y < -1) and nursery (y > -1)
    py = -1.0
    box('part_low', (X1 - X0, .15, .9), (0, py, .45), wm, rt)
    box('part_top', (X1 - X0, .15, .5), (0, py, H - .25), wm, rt)
    box('part_glass', (X1 - X0 - .4, .02, H - 1.4), (0, py, .9 + (H - 1.4) / 2), mat('NU_Glass', 0xe8f4f8, 0, .02, transm=.92, alpha=.15), rt)
    for k in range(6): box(f'part_mull{k}', (.06, .16, H - 1.4), (-4 + k * 1.6, py, .9 + (H - 1.4) / 2), M_satin(), rt)
    wall('part_door_wall', (X1 - 1.4, py), (X1, py), rt, [(.2, 1.2, 0, 2.1)], z1=H, m=wm, t=.15)
    plane_uv('nursery_sign', 2.0, .35, (0, py - .085, H - .25), mat('NU_Sign', 0xffffff, 0, .4, tex=_tex('nu_sign.jpg', (800, 140), sign_tex('신생아실 NURSERY', (140, 190, 230), (255, 255, 255), (800, 140), 66)), emit_tex=True, emit=0xffffff, emit_s=1.0), rt)
    r = random.Random(12); babies = []
    cols = [0xa8c8f0, 0xf0b8c8]
    lab = 1; roller = None
    for row in range(2):
        for i in range(6):
            x = -3.6 + i * 1.2; y = -.2 + row * 1.2
            g = bassinet(f'bas{row}_{i}', rt, (x, y, 0), cols[(row + i) % 2], str(lab), babies)
            if row == 0 and i == 2: roller = g
            lab += 1
    # warmer, scale, sink, cabinets, desk
    wr = node('warmer', rt, (X1 - .7, 2.4, 0))
    rbox('warmer_base', (.7, .6, .85), (0, 0, .43), mat('NU_Cart', 0xf2f2ee, 0, .4), wr, .02)
    box('warmer_bed', (.6, .5, .05), (0, 0, .9), mat('NU_Sheet', 0xf8f8f6, 0, .8), wr)
    stick('warmer_arm', (.3, .2, .9), (.3, .2, 2.0), .03, M_satin(), wr, 8)
    rbox('warmer_head', (.6, .4, .1), (.05, .05, 1.95), M_satin(), wr, .02)
    box('warmer_glow', (.5, .3, .01), (.05, .05, 1.895), glow('NU_Heat', 0xff7a30, 4), wr)
    rbox('scale', (.45, .35, .1), (X0 + .5, 2.6, .9), mat('NU_Scale', 0xf2f2ee, 0, .4), rt, .02)
    rbox('scale_table', (.6, .5, .85), (X0 + .5, 2.6, .43), mat('NU_Cart', 0xf2f2ee, 0, .4), rt, .02)
    plane_uv('scale_disp', .12, .05, (X0 + .5, 2.42, .93), mat('NU_ScaleDisp', 0xffffff, 0, .2, tex=_tex('nu_scale.jpg', (240, 100), sign_tex('3.25', (10, 30, 20), (80, 255, 120), (240, 100), 60, FB)), emit_tex=True, emit=0xffffff, emit_s=2), rt)
    rbox('cabinet', (3.0, .5, .9), (0, Y1 - .3, .45), mat('NU_Cab', 0xf8f8f6, 0, .4), rt, .01)
    rbox('upper_cab', (3.0, .35, .7), (0, Y1 - .2, 1.9), mat('NU_Cab', 0xf8f8f6, 0, .4), rt, .01)
    box('sink', (.5, .35, .12), (1.0, Y1 - .3, .86), mat('NU_Sink', 0xc8ccd0, .9, .25), rt)
    for k in range(4): rbox(f'diaper{k}', (.3, .2, .15), (-1.0 + k * .32, Y1 - .3, .98), mat(f'NU_Diaper{k % 2}', [0xf4f4f0, 0xd8e8f8][k % 2], 0, .6), rt, .03)
    plane_uv('clock', .4, .4, (-2.5, Y1 - .085, 2.2), mat('NU_Clock', 0xffffff, 0, .4, tex=_tex('nu_clock.jpg', (256, 256), lambda im, d: (d.ellipse([4, 4, 252, 252], fill=(250, 250, 246), outline=(140, 190, 230), width=12), d.line([(128, 128), (128, 50)], fill=(20, 20, 20), width=8), d.line([(128, 128), (60, 150)], fill=(20, 20, 20), width=10)))), rt)
    # corridor bench + balloons
    rbox('bench', (2.0, .45, .45), (-2.0, Y0 + .5, .225), mat('NU_Bench', 0xffffff, 0, .5, tex='wood_pine_col.jpg'), rt, .02)
    for k, col in enumerate((0x8ac8ff, 0xff9ac0, 0xffe070)):
        bx = -3.2 + k * .25
        tube(f'balloon_str{k}', [(bx, Y0 + .5, .48), (bx + .05 * k, Y0 + .55, 1.5 + k * .15)], .002, mat('NU_String', 0xf4f4f0, 0, .6), rt, 4)
        sphere(f'balloon{k}', .18, (bx + .05 * k, Y0 + .55, 1.68 + k * .15), mat(f'NU_Balloon{k}', col, 0, .15, coat=.8), rt, 16, 12, (1, 1, 1.15))
    plant('plant', rt, (X0 + .5, Y0 + .5, 0), .9)
    lights = node('lights', rt)
    for i in range(3):
        for j in range(2): box(f'panel{i}{j}', (1.2, .6, .04), (-3.3 + i * 3.3, -2.3 + j * 3.6, H - .03), glow('NU_Panel', 0xfffaf0, 5), lights)
    D_ = 4.0
    for k, b in enumerate(babies):
        clip(b, 'breathe', 'scale', [(t, (1, 1, 1 + .04 * math.sin(t * 2 * PI / 1.2 + k))) for t in [i * .1 for i in range(41)]])
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    if roller is not None:
        ox, oy, oz = roller.location
        clip(roller, 'roll', 'location', [(0, (ox, oy, oz)), (.5, (ox, oy, oz)), (2.5, (ox, py + .45, oz)), (D_, (ox, py + .45, oz))])

church.keep_origin = True
nursery.keep_origin = True
ASSETS = {'ka_set_church': church, 'ka_set_nursery': nursery}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
