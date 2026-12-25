"""Walk-in sets: airliner cabin and hotel room.
ka_set_plane_cabin: wide-body cabin section (about 4 x 12 m): curved sidewalls with oval windows and shades, overhead bins,
  rows of 3-3 economy seats with seat-back screens, tray tables and belts, a business-class row of lie-flat pods in front with
  a curtain, a galley wall with a lit sign, aisle floor lights and reading lights; clouds and sky outside the windows.
  Clips: 'turbulence' (cabin shakes), 'bins' (overhead bins open), 'illuminate' (cabin mood light on), 'seatbelt' (sign blinks).
ka_set_hotel: hotel king room (about 7 x 5 m): a padded headboard wall, king bed with a runner and pillows, two nightstands
  with lamps, a desk with a chair and a lamp, a TV on a console, an armchair and side table, a minibar, a full-height window
  with sheer and blackout curtains and a city view, a luggage rack with a suitcase, a bathroom door and a key-card slot.
  Clips: 'illuminate', 'open' (curtains open), 'card' (key card slides in and lights come on).
All names fictional (KURO).  run: python3 a_set_plane_hotel.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_set_aptunit import wall, window_wall, plant
from a_set_river_alley import skyline_png

PI = math.pi
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def glow(name, col, s=8): return mat(name, col, 0, .2, emit=col, emit_s=s)
def sign_tex(text, bg, fg, size=(900, 200), fs=100, font=FK):
    return lambda im, d: (d.rectangle([0, 0, size[0], size[1]], fill=bg), d.text((size[0] / 2, size[1] / 2), text, font=ImageFont.truetype(font, fs), fill=fg, anchor='mm'))

# ================================================================ plane cabin
def cabin_shell(name, parent, L, R, m):
    """half-tube shell along y: cross-section is an arc from floor to ceiling; returns object"""
    bm = bmesh.new(); rows = []
    n = 24
    for j in range(2):
        y = -L / 2 + L * j; row = []
        for i in range(n + 1):
            a = -1.32 + 2.64 * i / n          # from lower-left to lower-right through the top
            x = R * math.sin(a); z = R * math.cos(a) * .72 + .9
            row.append(bm.verts.new((x, y, z)))
        rows.append(row)
    for i in range(n): bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
    o = from_bm(name, bm, m, parent); shade(o, True, 60); return o

def eco_seat(name, parent, loc, screens, belts):
    g = node(name, parent, loc)
    sm = mat('PC_Seat', 0x2a3a6a, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=.8)
    rbox(f'{name}_cush', (.44, .46, .12), (0, 0, .44), sm, g, .04, 3)
    rbox(f'{name}_back', (.44, .1, .72), (0, .24, .86), sm, g, .05, 3, rot=(-.12, 0, 0))
    rbox(f'{name}_head', (.44, .06, .18), (0, .2, 1.18), mat('PC_Head', 0xe8e4dc, 0, .7), g, .02, rot=(-.12, 0, 0))
    plane_uv(f'{name}_screen', .22, .13, (0, .306, .98), mat('PC_Screen', 0xffffff, 0, .2, tex=_tex('pc_scr.jpg', (440, 260), lambda im, d: (d.rectangle([0, 0, 440, 260], fill=(10, 30, 70)), d.line([(40, 200), (180, 120), (400, 60)], fill=(80, 200, 255), width=6), d.ellipse([390, 50, 410, 70], fill=(255, 255, 255)), d.text((40, 30), 'KURO AIR  ICN → CDG', font=ImageFont.truetype(FB, 22), fill=(255, 255, 255)))), emit_tex=True, emit=0xffffff, emit_s=1.3), g, rot=(.12, 0, PI))
    screens.append(g)
    rbox(f'{name}_tray', (.36, .02, .26), (0, .3, .7), mat('PC_Tray', 0xc8c4bc, 0, .5), g, .01, rot=(-.12, 0, 0))
    for s in (-1, 1): rbox(f'{name}_arm{s}', (.05, .4, .05), (s * .245, .05, .62), mat('PC_Arm', 0x8a8e92, .3, .4), g, .015)
    b = node(f'{name}_belt', g)
    for s in (-1, 1): rbox(f'{name}_belt{s}', (.12, .05, .01), (s * .07, -.05, .505), mat('PC_Belt', 0x2a2a2c, 0, .6), b, .004)
    box(f'{name}_buckle', (.05, .04, .015), (0, -.05, .51), M_chrome(), b)
    belts.append(b)
    return g

def plane_cabin(rt):
    L = 12.0; R = 2.1
    shell = cabin_shell('shell', rt, L, R, mat('PC_Wall', 0xece8e0, 0, .6))
    uv_box(box('floor', (2 * R * math.sin(1.32), L, .06), (0, 0, -.03), mat('PC_Carpet', 0x2a3a5a, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1.2), rt), 1)
    box('aisle', (.5, L, .01), (-.0, 0, .005), mat('PC_Aisle', 0x5a2a3a, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1.2), rt)
    floorlights = node('aisle_lights', rt)
    for k in range(24):
        for s in (-1, 1): box(f'aisle_led{k}{s}', (.02, .2, .01), (s * .27, -L / 2 + .25 + k * .5, .012), glow('PC_AisleLED', 0xffd8a0, 4), floorlights)
    # windows (oval) on both sides
    sky = mat('PC_Sky', 0xffffff, 0, 1, tex=_tex('pc_sky.jpg', (256, 512), lambda im, d: ([d.line([(0, y), (256, y)], fill=(int(120 + 120 * y / 512), int(170 + 70 * y / 512), 255)) for y in range(512)], [d.ellipse([x, y, x + 120, y + 50], fill=(255, 255, 255)) for x, y in ((10, 320), (90, 360), (150, 330), (40, 420), (120, 440))]) and None), emit_tex=True, emit=0xffffff, emit_s=1.5)
    for k in range(10):
        y = -L / 2 + 1.0 + k * 1.05
        for s in (-1, 1):
            x = s * (R * math.sin(1.1) - .03)
            sphere(f'win{k}{s}', .17, (x, y, 1.25), sky, rt, 16, 10, (.15, 1.0, 1.45))
            box(f'shade{k}{s}', (.02, .3, .18), (x - s * .02, y, 1.45 - (k % 3) * .12), mat('PC_Shade', 0xf2f0ea, 0, .5), rt, rot=(0, -s * .35, 0))
    # overhead bins
    bins = []
    for s in (-1, 1):
        for k in range(5):
            y = -L / 2 + 1.5 + k * 2.0
            b = node(f'bin{s}{k}', rt, (s * 1.05, y, 2.05))
            rbox(f'bin_body{s}{k}', (.7, 1.9, .45), (s * .05, 0, 0), mat('PC_Bin', 0xf2f0ea, 0, .45), rt, .04).location = (s * 1.1, y, 2.05)
            rbox(f'bin_door{s}{k}', (.05, 1.85, .4), (0, 0, -.1), mat('PC_BinDoor', 0xe8e4dc, 0, .4), b, .02)
            bins.append((b, s))
    # reading lights row
    lights = node('mood', rt)
    box('mood_strip_l', (.05, L, .02), (-1.42, 0, 2.45), glow('PC_Mood', 0x9ab8ff, 3), lights)
    box('mood_strip_r', (.05, L, .02), (1.42, 0, 2.45), glow('PC_Mood', 0x9ab8ff, 3), lights)
    # economy seats: rows at y from -1 .. +5 (front at -y)
    screens = []; belts = []
    for row in range(7):
        y = -1.0 + row * .82
        for i, x in enumerate((-1.45, -1.0, -.55, .55, 1.0, 1.45)):
            eco_seat(f'seat{row}_{i}', rt, (x, y, 0), screens, belts)
    # business pods at front
    for k, x in enumerate((-1.1, 1.1)):
        for j in range(2):
            g = node(f'pod{k}{j}', rt, (x, -3.0 - j * 1.6, 0))
            pm = mat('PC_Pod', 0x6a5a4a, 0, .5, tex='wood_walnut_col.jpg')
            rbox(f'pod_shell{k}{j}', (.8, 1.5, 1.1), (0, 0, .55), pm, g, .06)
            rbox(f'pod_seat{k}{j}', (.6, .7, .15), (0, .2, .5), mat('PC_PodSeat', 0x2a2a2c, 0, .4, coat=.3), g, .05, 3)
            rbox(f'pod_back{k}{j}', (.6, .1, .7), (0, .55, .9), mat('PC_PodSeat', 0x2a2a2c, 0, .4, coat=.3), g, .05, 3, rot=(-.2, 0, 0))
            rbox(f'pod_screen{k}{j}', (.5, .03, .3), (0, -.7, .95), M_blackgloss(), g, .01)
    curtain_g = node('curtain', rt)
    for k in range(12): box(f'curtain{k}', (.12, .02, 1.9), (-.66 + k * .12, -1.75 + (k % 2) * .03, 1.05), mat('PC_Curtain', 0x2a3a6a, 0, .8), curtain_g)
    # galley wall at the front
    box('galley_wall', (3.6, .1, 2.4), (0, -L / 2 + .05, 1.2), mat('PC_Galley', 0xd8d4cc, 0, .5), rt)
    plane_uv('galley_sign', 1.2, .3, (0, -L / 2 + .11, 2.0), mat('PC_GSign', 0xffffff, 0, .3, tex=_tex('pc_gsign.jpg', (600, 150), sign_tex('KURO AIR', (20, 40, 90), (230, 200, 120), (600, 150), 80, FB)), emit_tex=True, emit=0xffffff, emit_s=1.5), rt, rot=(0, 0, PI))
    belt_sign = node('belt_sign', rt)
    rbox('fasten_box', (.3, .05, .1), (0, -L / 2 + .13, 2.3), M_blackmatte(), rt, .01)
    plane_uv('fasten_lit', .26, .08, (0, -L / 2 + .16, 2.3), mat('PC_Fasten', 0xffffff, 0, .2, tex=_tex('pc_fasten.jpg', (260, 80), lambda im, d: (d.rectangle([0, 0, 260, 80], fill=(20, 20, 20)), d.text((130, 40), '좌석벨트', font=ImageFont.truetype(FK, 40), fill=(255, 200, 80), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=3), belt_sign, rot=(0, 0, PI))
    box('rear_wall', (3.6, .1, 2.4), (0, L / 2 - .05, 1.2), mat('PC_Galley', 0xd8d4cc, 0, .5), rt)
    D_ = 4.0
    clip(rt, 'turbulence', 'location', [(t, (.006 * math.sin(t * 23), .004 * math.sin(t * 17), .012 * math.sin(t * 31) * math.sin(t * 2))) for t in [i * .05 for i in range(81)]])
    for b, s in bins:
        clip(b, 'bins', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.5, (0, s * 1.3, 0)), (D_, (0, s * 1.3, 0))])
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(floorlights, 'illuminate', 'scale', [(0, OFF), (.6, OFF), (.65, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(belt_sign, 'seatbelt', 'scale', [(t, (1, 1, 1) if int(t * 2) % 2 == 0 else OFF) for t in [i * .25 for i in range(17)]])

# ================================================================ hotel
def hotel(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -2.5, 2.5, 2.8
    uv_box(box('carpet', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('HT_Carpet', 0x8a7a6a, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1.2), rt), 1)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('HT_Ceil', 0xf4f0e8, 0, .9), rt)
    wm = mat('HT_Wall', 0xe8e0d2, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.4)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(.3, 1.2, 0, 2.2), (2.2, 3.0, 0, 2.2)], z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    # window wall at +x: glass + view
    box('win_glass', (.02, Y1 - Y0 - .2, H - .1), (X1, 0, H / 2), mat('HT_Glass', 0xd8e8f0, 0, .03, transm=.9, alpha=.15), rt)
    for y in (-1.6, 0, 1.6): box(f'win_mull{y}', (.06, .06, H), (X1, y, H / 2), M_blackmatte(), rt)
    sky_png = os.path.join(TEX, 'ra_skyline.png'); skyline_png(sky_png)
    plane_uv('view_sky', 60, 30, (40, 0, 8), mat('HT_Sky', 0xffffff, 0, 1, tex=_tex('ht_sky.jpg', (512, 256), lambda im, d: [d.line([(0, y), (512, y)], fill=(int(40 + 160 * y / 256), int(60 + 120 * y / 256), int(120 + 80 * y / 256))) for y in range(256)] and None), emit_tex=True, emit=0xffffff, emit_s=.9), rt, rot=(0, 0, PI / 2))
    plane_uv('view_city', 60, 12, (38, 0, -1), mat('HT_City', 0xffffff, 0, 1, tex='ra_skyline.png', tex_alpha=True, emit_tex=True, emit=0xffffff, emit_s=1.3, double=True), rt, rot=(0, 0, PI / 2))
    curt = []
    for s in (-1, 1):
        c = node(f'curtain{s}', rt, (X1 - .2, s * 1.8, 0))
        for k in range(9): box(f'sheer{s}{k}', (.02, .13, H - .1), (.05 + (k % 2) * .03, -s * k * .1 * 0 + (k - 4) * .1, H / 2), mat('HT_Sheer', 0xf8f6f0, 0, .8, transm=.5, alpha=.5), c)
        for k in range(7): box(f'black{s}{k}', (.03, .14, H - .1), (-.05 + (k % 2) * .04, (k - 3) * .12, H / 2), mat('HT_Black', 0x4a3e34, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=1), c)
        curt.append((c, s))
    stick('curtain_track', (X1 - .2, Y0 + .1, H - .08), (X1 - .2, Y1 - .1, H - .08), .015, M_satin(), rt, 6)
    # headboard + bed on the left wall (x = X0), facing +x
    box('headboard_wall', (.1, 3.4, 2.0), (X0 + .1, 0, 1.0), mat('HT_Panel', 0xffffff, 0, .5, tex='wood_walnut_col.jpg'), rt)
    for k in range(6): rbox(f'headboard_pad{k}', (.1, .5, 1.1), (X0 + .2, -1.25 + k * .5, 1.05), mat('HT_Pad', 0xc8b8a0, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.8), rt, .04, 3)
    rbox('bed_base', (2.1, 2.0, .35), (X0 + 1.3, 0, .2), mat('HT_BedBase', 0x3a3028, 0, .6), rt, .02)
    rbox('mattress', (2.05, 1.95, .28), (X0 + 1.3, 0, .52), mat('HT_Sheet', 0xfafaf6, 0, .85), rt, .07, 3)
    sculpt('duvet', [E((X0 + 1.6, 0, .7), 1, (.75, .98, .07))], rt, mat('HT_Duvet', 0xfafaf6, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.5), res=.025)
    rbox('runner', (.5, 2.1, .03), (X0 + 1.95, 0, .74), mat('HT_Runner', 0x6a2a2a, 0, .7), rt, .01)
    for k in range(4): sculpt(f'pillow{k}', [E((X0 + .5 + (k // 2) * .18, -.45 + (k % 2) * .9, .78 + (k // 2) * .05), 1, (.12, .38, .14))], rt, mat('HT_Pillow', 0xfafaf8, 0, .9), res=.012)
    for s in (-1, 1):
        rbox(f'nightstand{s}', (.5, .45, .55), (X0 + .4, s * 1.4, .275), mat('HT_Wood', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), rt, .01)
        lathe(f'bedlamp{s}', [(0, 0), (.07, 0), (.03, .05), (.03, .35), (.14, .37), (.12, .55), (0, .55)], (X0 + .4, s * 1.4, .55), mat('HT_LampShade', 0xf4ecd8, 0, .4, emit=0xffd8a0, emit_s=1.2), rt, 20)
    rbox('phone', (.18, .14, .06), (X0 + .45, 1.3, .58), M_blackgloss(), rt, .02)
    # desk + TV on the right side
    rbox('tv_console', (1.8, .45, .6), (.6, Y1 - .3, .3), mat('HT_Wood', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), rt, .01)
    rbox('tv', (1.3, .05, .75), (.6, Y1 - .1, 1.45), M_blackgloss(), rt, .01)
    plane_uv('tv_scr', 1.26, .71, (.6, Y1 - .128, 1.45), mat('HT_TvScr', 0xffffff, 0, .2, tex=_tex('ht_tv.jpg', (1260, 710), lambda im, d: (d.rectangle([0, 0, 1260, 710], fill=(30, 26, 22)), d.text((630, 300), 'KURO HOTEL', font=ImageFont.truetype(FB, 110), fill=(220, 190, 130), anchor='mm'), d.text((630, 450), '환영합니다  Welcome', font=ImageFont.truetype(FK, 60), fill=(255, 255, 255), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=1.1), rt)
    rbox('minibar', (.5, .45, .55), (-.6, Y1 - .3, .275), mat('HT_Wood', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), rt, .01)
    for k in range(3): lathe(f'mb_bottle{k}', [(0, 0), (.03, 0), (.032, .16), (.012, .22), (0, .22)], (-.75 + k * .15, Y1 - .3, .55), mat(f'HT_Bottle{k}', [0x2a6a3a, 0x8a4a1a, 0xd8d0b8][k], 0, .05, transm=.5, alpha=.8), rt, 12)
    rbox('desk', (1.3, .6, .04), (2.2, Y0 + .5, .74), mat('HT_Wood', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), rt, .01)
    for sx in (-1, 1): box(f'desk_leg{sx}', (.04, .55, .72), (2.2 + sx * .6, Y0 + .5, .36), M_blackmatte(), rt)
    lathe('desk_lamp', [(0, 0), (.08, 0), (.02, .03), (.015, .4), (.12, .42), (.1, .55), (0, .55)], (2.7, Y0 + .4, .76), mat('HT_LampShade', 0xf4ecd8, 0, .4, emit=0xffd8a0, emit_s=1.2), rt, 20)
    dc = node('desk_chair', rt, (2.2, Y0 + 1.1, 0))
    rbox('dc_seat', (.5, .48, .08), (0, 0, .47), mat('HT_Chair', 0x6a5a4a, 0, .7), dc, .03)
    rbox('dc_back', (.48, .06, .5), (0, .22, .8), mat('HT_Chair', 0x6a5a4a, 0, .7), dc, .03, rot=(-.1, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'dc_l{sx}{sy}', (sx * .2, sy * .2, 0), (sx * .2, sy * .2, .45), .015, M_satin(), dc, 6)
    ac = node('armchair', rt, (2.5, 1.5, 0), (0, 0, PI * .75))
    am = mat('HT_Arm', 0xb8a890, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.6)
    rbox('ac_seat', (.8, .75, .42), (0, 0, .21), am, ac, .06, 3)
    rbox('ac_back', (.8, .2, .5), (0, .3, .62), am, ac, .06, 3)
    for s in (-1, 1): rbox(f'ac_arm{s}', (.15, .75, .25), (s * .35, 0, .5), am, ac, .05, 3)
    cyl('side_table', .25, .55, (1.7, 1.9, 0), mat('HT_Wood', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), rt, 24)
    rbox('luggage_rack', (.9, .5, .05), (-2.0, Y0 + .4, .5), mat('HT_Wood', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), rt, .01)
    for sx in (-1, 1): box(f'lr_leg{sx}', (.04, .5, .5), (-2.0 + sx * .4, Y0 + .4, .25), M_satin(), rt)
    rbox('suitcase', (.7, .3, .45), (-2.0, Y0 + .4, .75), mat('HT_Suitcase', 0x2a4a6a, .3, .3, coat=.6), rt, .04)
    for k in range(4): box(f'suit_rib{k}', (.005, .31, .44), (-2.25 + k * .17, Y0 + .4, .75), mat('HT_Rib', 0x1a3a5a, .3, .3), rt)
    rbox('bath_door', (.9, .05, 2.15), (.75, Y0 - .02, 1.08), mat('HT_Door', 0xffffff, 0, .5, tex='wood_walnut_col.jpg'), rt, .01)
    slot = node('card_slot', rt, (2.0, Y0 + .08, 1.2))
    rbox('slot_box', (.1, .04, .14), (0, 0, 0), M_blackgloss(), slot, .01)
    card = node('key_card', slot, (0, -.02, .12))
    rbox('card_m', (.055, .005, .085), (0, 0, 0), mat('HT_Card', 0xc8a050, .8, .3), card, .003)
    lights = node('lights', rt)
    for k, (x, y) in enumerate(((-1.5, 0), (1.5, 0), (0, -1.5))): cyl(f'downlight{k}', .08, .02, (x, y, H - .02), glow('HT_Down', 0xfff0d8, 25), lights, 16)
    box('cove', (.04, 3.2, .03), (X0 + .3, 0, 2.15), glow('HT_Cove', 0xffd8a0, 6), lights)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for c, s in curt:
        clip(c, 'open', 'location', [(0, (X1 - .2, s * .4, 0)), (.5, (X1 - .2, s * .4, 0)), (2.5, (X1 - .2, s * 1.8, 0)), (D_, (X1 - .2, s * 1.8, 0))])
    clip(card, 'card', 'location', [(0, (0, -.02, .12)), (.6, (0, -.02, .12)), (1.2, (0, -.02, .02)), (D_, (0, -.02, .02))])
    clip(lights, 'card', 'scale', [(0, OFF), (1.25, OFF), (1.3, (1, 1, 1)), (D_, (1, 1, 1))])

plane_cabin.keep_origin = True
hotel.keep_origin = True
ASSETS = {'ka_set_plane_cabin': plane_cabin, 'ka_set_hotel': hotel}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
