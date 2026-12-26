"""Sets: a vinyl LP bar and a foot-massage shop.
ka_set_lp_bar: KURO LP 바 (8 x 5.5 m): a wall of 1,000+ LP sleeves, a DJ booth with two turntables, a mixer and big
  wooden speakers, a walnut bar with stools, a back-lit bottle wall, small tables with candles, request slips, Edison
  bulbs and a neon sign.  Clips: 'illuminate', 'record' (platter spins, tonearm drops), 'neon' (sign pulses), 'pour'
  (a bottle tips and a glass fills).
ka_set_foot_spa: KURO 발마사지 (7 x 5 m): four reclining massage chairs with foot rests and wooden foot baths,
  curtain partitions, towel stacks, a reflexology chart, a tea corner, a reception desk and warm lamps.  Clips:
  'illuminate', 'steam' (foot baths steam), 'recline' (chair backs recline), 'water' (bath water ripples).
All names fictional (KURO).  run: python3 a_set_lpbar_footspa.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def lp_fn(im, d):
    W, H_ = im.size; r = random.Random(178); d.rectangle([0, 0, W, H_], fill=(40, 30, 24))
    x = 0
    for row in range(6):
        y0 = row * H_ / 6; x = 0
        while x < W:
            w = r.choice((3, 4, 5, 6)); c = r.choice(((200, 60, 40), (30, 30, 30), (220, 200, 160), (40, 90, 150), (180, 150, 60), (240, 240, 230), (90, 40, 90), (40, 120, 80), (120, 120, 120)))
            d.rectangle([x, y0 + 4, x + w - 1, y0 + H_ / 6 - 4], fill=c); x += w

def bottle_fn(im, d):
    W, H_ = im.size; r = random.Random(1781); d.rectangle([0, 0, W, H_], fill=(20, 14, 10))
    for row in range(3):
        y1 = (row + 1) * H_ / 3 - 6; x = 10
        d.rectangle([0, y1, W, y1 + 6], fill=(120, 90, 50))
        while x < W - 20:
            w = r.randint(22, 34); h = r.randint(80, 130); c = r.choice(((150, 90, 30), (60, 110, 60), (200, 160, 80), (90, 50, 30), (220, 220, 200)))
            d.rectangle([x, y1 - h, x + w, y1], fill=c); d.rectangle([x + w / 3, y1 - h - 30, x + 2 * w / 3, y1 - h], fill=c)
            d.rectangle([x + 3, y1 - h * .6, x + w - 3, y1 - h * .35], fill=(240, 230, 200)); x += w + r.randint(4, 10)

def lp_bar(rt):
    X0, X1, Y0, Y1, H = -4, 4, -2.75, 2.75, 3.0
    rr = random.Random(178)
    uv_box(box('floor', (8, 5.5, .04), (0, 0, -.02), mat('LB_Floor', 0x6a4a30, 0, .5, tex='wood_dark_col.jpg', ntex='wood_dark_nrm.jpg', coat=.3), rt), 1.2)
    box('ceiling', (8, 5.5, .04), (0, 0, H + .02), mat('LB_Ceil', 0x1a1614, 0, .8), rt)
    wm = mat('LB_Wall', 0x6a3a2a, 0, .8, tex='brick_red_col.jpg', ntex='brick_red_nrm.jpg')
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(.5, 1.5, 0, 2.2)]), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.14)
    for o in rt.children:
        if o.name.startswith('w_') and o.type == 'MESH': uv_box(o, 1.5)
    # LP wall on the back wall
    box('lp_shelf', (5.6, .38, 2.4), (-.8, Y1 - .26, 1.45), M_walnut(), rt)
    plane_uv('lp_spines', 5.4, 2.2, (-.8, Y1 - .456, 1.45), mat('LB_LPs', 0xffffff, 0, .7, tex=_tex('lb_lps.jpg', (1620, 660), lp_fn)), rt)
    for q in range(5): box(f'lp_board{q}', (5.4, .36, .025), (-.8, Y1 - .27, .35 + q * .44), M_walnut(), rt)
    for k in range(4):
        x = -3 + k * 1.4
        g = node(f'face_lp{k}', rt, (x, Y1 - .48, 2.75), (.1, 0, rr.uniform(-.05, .05)))
        box(f'face_lp{k}_s', (.31, .01, .31), (0, 0, 0), mat(f'LB_Sleeve{k}', (0xd84a2a, 0x2a4a8a, 0xe8d8a0, 0x1a1a1a)[k], 0, .5), g)
        cyl(f'face_lp{k}_c', .08, .003, (0, -.006, 0), mat('LB_Label', 0xf4f0e0, 0, .5), g, 20, rot=(PI / 2, 0, 0))
    # DJ booth at the right
    dj = node('dj', rt, (2.2, 1.6, 0))
    box('dj_desk', (2.2, .7, .95), (0, 0, .475), M_walnut(), dj)
    box('dj_top', (2.25, .75, .03), (0, 0, .96), mat('LB_DJTop', 0x1a1a1a, .3, .4), dj)
    plats = []
    for k, x in enumerate((-.6, .6)):
        rbox(f'tt{k}', (.48, .38, .1), (x, 0, 1.02), mat('LB_TT', 0x2a2a2c, .6, .35), dj, .015)
        pl = node(f'platter{k}', dj, (x - .05, 0, 1.08))
        cyl(f'platter{k}_s', .15, .012, (0, 0, 0), M_satin(), pl, 32)
        cyl(f'platter{k}_rec', .148, .003, (0, 0, .012), mat('LB_Vinyl', 0x0e0e0e, 0, .25, coat=.8), pl, 32)
        cyl(f'platter{k}_lab', .05, .001, (0, 0, .0155), mat('LB_RecLab', (0xd84a2a, 0xf0c040)[k], 0, .5), pl, 20)
        box(f'platter{k}_mark', (.04, .008, .002), (.03, 0, .017), mat('LB_Mark', 0xffffff, 0, .4), pl)
        plats.append(pl)
        if k == 0:
            arm = node('tonearm', dj, (x + .17, .13, 1.12), (0, 0, .35))
            stick('arm_t', (0, 0, 0), (-.05, -.2, 0), .005, M_chrome(), arm, 6)
            box('arm_head', (.02, .04, .01), (-.055, -.21, -.004), M_blackmatte(), arm)
    rbox('mixer', (.3, .34, .08), (0, 0, 1.01), mat('LB_Mixer', 0x2a2a2e, .5, .4), dj, .01)
    for q in range(8): cyl(f'knob{q}', .012, .015, (-.09 + (q % 4) * .06, -.08 + (q // 4) * .1, 1.05), mat('LB_Knob', 0xd8d8d8, .5, .4), dj, 10)
    for sx in (-1, 1):
        sp = node(f'speaker{sx}', rt, (2.2 + sx * 1.4, 1.6, 0))
        box(f'spk{sx}_box', (.6, .5, 1.3), (0, 0, .65), mat('LB_Spk', 0x8a5a30, 0, .5, tex='wood_walnut_col.jpg'), sp)
        for q, (r_, z) in enumerate(((.2, .45), (.12, .95), (.05, 1.15))):
            cyl(f'spk{sx}_cone{q}', r_, .02, (0, -.25, z), mat('LB_Cone', 0x1a1a1a, 0, .7), sp, 24, rot=(PI / 2, 0, 0))
    # bar counter along left wall
    bar = node('bar', rt, (-2.6, -.6, 0))
    uv_box(box('bar_body', (.7, 3.0, 1.05), (0, 0, .525), mat('LB_Bar', 0x5a3a22, 0, .5, tex='wood_walnut_col.jpg'), bar), 1.0)
    box('bar_top', (.8, 3.1, .05), (0, 0, 1.08), mat('LB_BarTop', 0x2a1a10, 0, .25, coat=.8, tex='wood_dark_col.jpg'), bar)
    stick('bar_rail', (.45, -1.45, .2), (.45, 1.45, .2), .02, mat('LB_Brass', 0xc8a050, .9, .3), bar, 8)
    for q in range(4):
        y = -1.1 + q * .73
        cyl(f'stool{q}', .18, .05, (1.0, y, .72), mat('LB_Stool', 0x2a1a14, 0, .5, ntex='leather_brown_nrm.jpg'), bar, 18)
        stick(f'stool{q}_post', (1.0, y, 0), (1.0, y, .72), .025, mat('LB_Brass', 0xc8a050, .9, .3), bar, 8)
        torus(f'stool{q}_ring', .15, .01, (1.0, y, .3), mat('LB_Brass', 0xc8a050, .9, .3), bar, 20, 4)
    plane_uv('bottle_wall', 2.8, 1.4, (X0 + .075, -.6, 1.95), mat('LB_Bottles', 0xffffff, 0, .4, tex=_tex('lb_bottles.jpg', (1120, 560), bottle_fn), emit=0xffffff, emit_s=.6, emit_tex=True), rt, rot=(0, 0, -PI / 2))
    pour = node('pour_bottle', bar, (.1, .3, 1.105))
    cyl('pb_body', .04, .22, (0, 0, 0), mat('LB_Whisky', 0x8a5020, 0, .1, alpha=.7), pour, 16)
    cyl('pb_neck', .015, .08, (0, 0, .22), mat('LB_Whisky', 0x8a5020, 0, .1, alpha=.7), pour, 12)
    cyl('glass', .04, .09, (.18, .38, 1.105), mat('LB_Glass', 0xeef4f4, 0, .03, alpha=.25, transm=.8), bar, 18)
    liq = node('liquor', bar, (.18, .38, 1.11))
    cyl('liq_s', .036, .06, (0, 0, 0), mat('LB_Liq', 0xb06820, 0, .1, alpha=.8), liq, 16)
    cyl('ice', .02, .02, (.18, .38, 1.13), mat('LB_Ice', 0xeef8ff, 0, .05, alpha=.5), bar, 6)
    liq.scale = (1, 1, .05)
    # tables
    for k, (x, y) in enumerate(((-.6, -1.6), (.8, -1.6), (.1, .3))):
        cyl(f'tb{k}_top', .38, .03, (x, y, .72), M_walnut(), rt, 24)
        stick(f'tb{k}_post', (x, y, 0), (x, y, .72), .03, M_blackmatte(), rt, 8)
        cyl(f'tb{k}_foot', .22, .02, (x, y, 0), M_blackmatte(), rt, 20)
        cyl(f'tb{k}_candle', .03, .06, (x, y, .75), mat('LB_CandleG', 0xd89040, 0, .2, alpha=.6), rt, 12)
        sphere(f'tb{k}_flame', .01, (x, y, .8), glow('LB_Flame', 0xffb050, 30), rt, 6, 4, scale=(1, 1, 1.8))
        box(f'tb{k}_slip', (.08, .12, .002), (x + .15, y - .05, .736), mat('LB_Slip', 0xf4ecd8, 0, .8), rt, rot=(0, 0, .3))
        for a in range(2):
            ang = a * PI + .4; cx, cy = x + .65 * math.cos(ang), y + .65 * math.sin(ang)
            cyl(f'tb{k}_ch{a}', .2, .45, (cx, cy, 0), mat('LB_Seat', 0x3a2418, 0, .6, ntex='leather_brown_nrm.jpg'), rt, 18)
    sign('request_card', ['신청곡 받습니다'], .5, .15, (2.2, 1.24, .8), (240, 230, 200), (60, 30, 20), rt, res=(400, 120), emit=0)
    neon = node('neon', rt, (0, -1.0, 0))
    sign('neon_sign', ['KURO LP'], 1.6, .45, (1.6, Y0 + .08 + 1.0, 2.2), (14, 10, 10), (255, 80, 140), neon, rot=(0, 0, PI), res=(800, 225), emit=4.0)
    lights = node('lights', rt)
    for x in (-1.8, -.6, .8, 2.0):
        for y in (-1.6, .4):
            stick(f'cord{x}{y}', (x, y, H), (x, y, 2.2), .003, M_blackmatte(), lights, 3)
            sphere(f'edison{x}{y}', .06, (x, y, 2.15), glow('LB_Edison', 0xff9a40, 28), lights, 10, 8, scale=(1, 1, 1.3))
    box('dj_spot', (1.4, .3, .03), (2.2, 1.4, 2.7), glow('LB_Spot', 0xffd8a8, 12), lights)
    for x in (-3.2, -.8, 1.6): box(f'lp_wash{x}', (1.2, .06, .03), (x, Y1 - .5, 2.72), glow('LB_Wash', 0xffc080, 14), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, pl in enumerate(plats):
        clip(pl, 'record', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, -2 * PI * 2.2 * (1 - k * .3)))], linear=True)
    clip(arm, 'record', 'rotation_euler', [(0, (0, 0, .35)), (.6, (0, 0, .35)), (1.4, (0, 0, -.05)), (D_, (0, 0, -.08))])
    clip(neon, 'neon', 'scale', [(t, (1, 1, 1) if v else OFF) for t, v in ((0, 1), (1.2, 1), (1.25, 0), (1.35, 1), (1.4, 0), (1.5, 1), (D_, 1))])
    clip(pour, 'pour', 'location', [(0, (.1, .3, 1.105)), (.5, (.1, .3, 1.105)), (1.0, (.1, .32, 1.25)), (2.6, (.1, .32, 1.25)), (3.2, (.1, .3, 1.105)), (D_, (.1, .3, 1.105))])
    clip(pour, 'pour', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.4, (-1.9, 0, -.4)), (2.4, (-1.9, 0, -.4)), (2.8, (0, 0, 0)), (D_, (0, 0, 0))])
    clip(liq, 'pour', 'scale', [(0, (1, 1, .05)), (1.4, (1, 1, .05)), (2.4, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

def foot_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(246, 238, 220))
    d.text((W / 2, 36), '발 반사구 지도', font=ImageFont.truetype(FK, 38), fill=(90, 50, 20), anchor='mm')
    for k, cx in enumerate((W * .3, W * .7)):
        d.ellipse([cx - 80, 90, cx + 80, 520], outline=(140, 90, 50), width=5)
        r = random.Random(k)
        for z in range(14):
            x, y = cx + r.randint(-55, 55), 120 + z * 28; c = r.choice(((220, 120, 120), (120, 180, 220), (160, 200, 120), (230, 200, 100)))
            d.ellipse([x - 16, y - 12, x + 16, y + 12], fill=c)
    d.text((W / 2, H_ - 30), '심장 · 간 · 위 · 신장 · 머리', font=ImageFont.truetype(FK, 24), fill=(90, 50, 20), anchor='mm')

def foot_spa(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -2.5, 2.5, 2.7
    rr = random.Random(1782)
    uv_box(box('floor', (7, 5, .04), (0, 0, -.02), mat('FS_Floor', 0x8a6a48, 0, .5, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg'), rt), 1.2)
    box('ceiling', (7, 5, .04), (0, 0, H + .02), mat('FS_Ceil', 0xe8dcc8, 0, .9), rt)
    wm = mat('FS_Wall', 0xd8c4a0, 0, .8, tex='stucco_sand_col.jpg', ntex='stucco_sand_nrm.jpg', nstr=.4)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(5.6, 6.6, 0, 2.1)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.14)
    for q in range(12): box(f'slat{q}', (.06, .03, 2.6), (-3.3 + q * .3, Y1 - .085, 1.3), mat('FS_Slat', 0x8a5a30, 0, .5, tex='wood_walnut_col.jpg'), rt)
    up = mat('FS_Uphol', 0x5a2a1e, 0, .5, ntex='leather_brown_nrm.jpg', coat=.2)
    wood = mat('FS_Wood', 0x9a6a3a, 0, .5, tex='wood_oak_col.jpg')
    backs = []; waters = []; puffs = []
    for k in range(4):
        x = -2.6 + k * 1.45; y = 1.3
        g = node(f'chair{k}', rt, (x, y, 0))
        box(f'ch{k}_base', (.75, .9, .4), (0, 0, .2), wood, g)
        rbox(f'ch{k}_seat', (.72, .7, .16), (0, -.05, .5), up, g, .06)
        bk = node(f'ch{k}_backpivot', g, (0, .3, .55))
        rbox(f'ch{k}_back', (.72, .16, .85), (0, .08, .4), up, bk, .06)
        rbox(f'ch{k}_pillow', (.45, .14, .2), (0, .03, .8), mat('FS_Towel', 0xf4ece0, 0, .8, ntex='fabric_gray_nrm.jpg'), bk, .05)
        bk.rotation_euler = (-.25, 0, 0); backs.append(bk)
        for sx in (-1, 1): rbox(f'ch{k}_arm{sx}', (.12, .7, .2), (sx * .42, -.05, .65), wood, g, .03)
        rbox(f'ch{k}_rest', (.4, .5, .12), (0, -.85, .3), up, g, .05, rot=(.3, 0, 0))
        box(f'ch{k}_rest_leg', (.3, .1, .3), (0, -.85, .12), wood, g)
        lathe(f'ch{k}_tub', [(.15, 0), (.2, .02), (.24, .3), (.25, .32), (.22, .32)], (0, -1.45, 0), mat('FS_Tub', 0x9a6a3a, 0, .5, tex='wood_pine_col.jpg'), g, 24, close_top=False)
        for z in (.08, .24): torus(f'ch{k}_hoop{z}', .215 + z * .12, .008, (0, -1.45, z), mat('FS_Hoop', 0x3a3a3a, .7, .4), g, 24, 4)
        wtr = node(f'ch{k}_water', g, (0, -1.45, .26))
        cyl(f'ch{k}_water_s', .225, .008, (0, 0, 0), mat('FS_Water', 0x8a5a2a, 0, .05, coat=1.0, alpha=.85), wtr, 24)
        for q in range(4): sphere(f'ch{k}_herb{q}', .015, (rr.uniform(-.12, .12), rr.uniform(-.12, .12), .007), mat('FS_Herb', 0x5a6a2a, 0, .7), wtr, 6, 4, scale=(1.5, 1, .3))
        waters.append(wtr)
        rbox(f'ch{k}_towel', (.35, .25, .05), (.3, -1.45, .02), mat('FS_Towel', 0xf4ece0, 0, .8, ntex='fabric_gray_nrm.jpg'), g, .02)
        for q in range(2):
            p = sphere(f'ch{k}_steam{q}', .06, (x, y - 1.45, .4), mat('FS_Steam2', 0xffffff, 0, .9, alpha=.05), rt, 8, 6)
            p.scale = OFF; puffs.append((p, (x, y - 1.45, .4), k * .5 + q * 1.5))
        if k < 3:
            for q in range(5): box(f'curt{k}_{q}', (.02, .2, 1.9), (x + .725, y - .2 + q * .2 * 1.0, 1.15), mat('FS_Curt', 0xb88a5a, 0, .8, ntex='fabric_gray_nrm.jpg'), rt, rot=(0, 0, .3 if q % 2 else -.3))
            stick(f'curt_rail{k}', (x + .725, y - .45, 2.15), (x + .725, y + .7, 2.15), .01, M_satin(), rt, 4)
    # towels, chart, tea, reception
    box('towel_shelf', (.9, .4, 1.4), (2.9, -.4, .7), wood, rt)
    for lv in range(3):
        for q in range(3):
            rbox(f'towel{lv}{q}', (.25, .35, .1), (2.65 + q * .26, -.4, .3 + lv * .45 + (q % 2) * .02), mat('FS_Towel', 0xf4ece0, 0, .8, ntex='fabric_gray_nrm.jpg'), rt, .03)
    plane_uv('chart', 1.0, 1.25, (-2.8, Y0 + .075, 1.6), mat('FS_Chart', 0xffffff, 0, .7, tex=_tex('fs_chart.jpg', (560, 700), foot_fn)), rt, rot=(0, 0, PI))
    box('tea_table', (1.0, .5, .75), (-.9, -2.1, .375), wood, rt)
    cyl('tea_pot', .08, .12, (-1.1, -2.1, .75), mat('FS_Pot', 0x5a3a2a, 0, .3, coat=.5), rt, 16)
    for q in range(3): cyl(f'tea_cup{q}', .03, .05, (-.8 + q * .1, -2.05, .75), mat('FS_Cup', 0xf0e8d8, 0, .3), rt, 12)
    box('rec_desk', (1.2, .5, 1.0), (1.4, -2.0, .5), M_walnut(), rt)
    sign('rec_sign', ['KURO 발마사지', '전신 · 발 · 어깨'], 1.8, .45, (1.4, Y0 + .075, 2.2), (60, 36, 20), (240, 210, 140), rt, rot=(0, 0, PI), res=(900, 225), emit=.3)
    for q in range(4): sphere(f'stone{q}', .05, (1.1 + q * .12, -1.9, 1.02), mat('FS_Stone', 0x2a2a2a, 0, .3, coat=.6), rt, 10, 6, scale=(1.3, 1, .5))
    lights = node('lights', rt)
    for x in (-2.6, -1.15, .3, 1.75):
        lathe(f'lamp{x}', [(.02, 0), (.2, -.12), (.22, -.2)], (x, .6, 2.3), mat('FS_Shade', 0xe8c890, 0, .7, alpha=.9), lights, 20, close_top=False, close_bot=False)
        sphere(f'bulb{x}', .05, (x, .6, 2.16), glow('FS_Bulb', 0xffb860, 26), lights, 10, 6)
        stick(f'cord{x}', (x, .6, H), (x, .6, 2.3), .003, M_blackmatte(), lights, 3)
    for x in (-2.0, 0, 2.0):
        for y in (-1.3, .3): cyl(f'dl{x}{y}', .1, .02, (x, y, H - .02), glow('FS_Down', 0xffe8c8, 16), lights, 16)
    for x in (-1.5, 1.5): box(f'cove{x}', (2.6, .06, .03), (x, Y1 - .3, 2.6), glow('FS_Cove', 0xffc070, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for p, (x, y, z), t0 in puffs:
        t0 = t0 % 2.6
        ks = [(0, OFF)] + ([(t0 - .01, OFF)] if t0 > .01 else []) + [(t0, (1, 1, 1)), (t0 + 1.3, (2.2, 2.2, 2.2)), (t0 + 1.32, OFF2)]
        if t0 + 1.32 < D_: ks.append((D_, OFF2))
        clip(p, 'steam', 'scale', ks)
        clip(p, 'steam', 'location', [(0, (x, y, z)), (t0, (x, y, z)), (t0 + 1.3, (x, y, z + .6)), (D_, (x, y, z + .6))])
    for k, bk in enumerate(backs):
        clip(bk, 'recline', 'rotation_euler', [(0, (-.25, 0, 0)), (.4 + k * .2, (-.25, 0, 0)), (1.8 + k * .2, (-.85, 0, 0)), (D_, (-.85, 0, 0))])
    for k, w in enumerate(waters):
        clip(w, 'water', 'scale', [(t, (1, 1, 1 + .8 * abs(math.sin(t * 5 + k)))) for t in [i / 8 for i in range(33)]])
        clip(w, 'water', 'rotation_euler', [(t, (.02 * math.sin(t * 4 + k), .02 * math.cos(t * 3 + k), 0)) for t in [i / 8 for i in range(33)]])
    return rt

for f in (lp_bar, foot_spa): f.keep_origin = True
ASSETS = {'ka_set_lp_bar': lp_bar, 'ka_set_foot_spa': foot_spa}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
