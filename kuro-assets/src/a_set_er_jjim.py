"""Walk-in sets: hospital emergency room and jjimjilbang.
ka_set_er: emergency room (about 12 x 9 m): four curtained bays with beds, monitors and IV poles, a resuscitation bay with an
  overhead surgical lamp and a crash cart with a defibrillator, a nurses' station with monitors and files, a stretcher, a wheelchair,
  hand-sanitiser posts, floor guide lines and a lit sign.  Clips: 'alarm' (red light pulses, monitor flickers), 'illuminate',
  'drip' (IV drops fall).
ka_set_jjimjil: Korean jjimjilbang hall (about 12 x 9 m): heated yellow-ochre floor with mats and wooden pillows, a domed clay
  kiln room with a small door and glow inside, a snack counter with sikhye cups and baked eggs, a big TV, towels rolled into
  sheep-head hats, low tables, lockers and fictional signs.  Clips: 'glow' (kiln glow flickers), 'illuminate'.
All names fictional (KURO).  run: python3 a_set_er_jjim.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_props_hd5 import puffs
from a_set_aptunit import wall, plant
from a_set_ward import bed, curtain_sheet, trace_tex, M_wall, M_floor, M_white, M_steel

PI = math.pi
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def glow(name, col, s=8): return mat(name, col, 0, .2, emit=col, emit_s=s)
def sign_tex(text, bg, fg, size=(900, 200), fs=100, font=FK):
    return lambda im, d: (d.rectangle([0, 0, size[0], size[1]], fill=bg), d.text((size[0] / 2, size[1] / 2), text, font=ImageFont.truetype(font, fs), fill=fg, anchor='mm'))

# ================================================================ ER
def crash_cart(name, parent, loc, rz=0):
    g = node(name, parent, loc, (0, 0, rz))
    rbox(f'{name}_body', (.75, .5, .95), (0, 0, .55), mat('ER_Cart', 0xd82a2a, .1, .35, coat=.4), g, .03)
    for k in range(5): box(f'{name}_drw{k}', (.7, .005, .15), (0, -.253, .2 + k * .17), mat('ER_Gap', 0x8a1a1a, 0, .5), g)
    for k in range(5): rbox(f'{name}_handle{k}', (.25, .02, .02), (0, -.265, .26 + k * .17), M_satin(), g, .006)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'{name}_wheel{sx}{sy}', .04, .03, (sx * .3, sy * .2, .04), M_blackmatte(), g, 12, rot=(0, PI / 2, 0))
    de = node(f'{name}_defib', g, (0, 0, 1.03))
    rbox(f'{name}_defib_body', (.38, .32, .2), (0, 0, .1), mat('ER_Defib', 0xf0d020, .1, .4), de, .03)
    plane_uv(f'{name}_defib_scr', .16, .1, (0, -.165, .13), mat('ER_Trace', 0xffffff, 0, .2, tex=_tex('er_trace.jpg', (600, 260), trace_tex), emit_tex=True, emit=0xffffff, emit_s=2), de)
    for s in (-1, 1): rbox(f'{name}_paddle{s}', (.1, .14, .05), (s * .12, .05, .23), M_blackmatte(), de, .02)
    return g

def stretcher(name, parent, loc, rz=0):
    g = node(name, parent, loc, (0, 0, rz))
    rbox(f'{name}_mat', (.62, 1.95, .1), (0, 0, .85), mat('ER_Mat', 0x2a5a8a, 0, .5, coat=.3), g, .04)
    rbox(f'{name}_frame', (.66, 2.0, .05), (0, 0, .77), M_steel(), g, .01)
    for sy in (-1, 1):
        stick(f'{name}_x1{sy}', (-.25, sy * .7, .1), (.25, sy * .7, .75), .015, M_steel(), g, 8)
        stick(f'{name}_x2{sy}', (.25, sy * .7, .1), (-.25, sy * .7, .75), .015, M_steel(), g, 8)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'{name}_wheel{sx}{sy}', .06, .04, (sx * .25, sy * .75, .06), M_blackmatte(), g, 14, rot=(0, PI / 2, 0))
        stick(f'{name}_rail{sx}', (sx * .34, -.6, .95), (sx * .34, .6, .95), .012, M_steel(), g, 8)
    return g

def wheelchair(name, parent, loc, rz=0):
    g = node(name, parent, loc, (0, 0, rz))
    rbox(f'{name}_seat', (.45, .45, .04), (0, 0, .5), mat('ER_WcSeat', 0x1a1a1c, 0, .6), g, .01)
    rbox(f'{name}_back', (.45, .03, .45), (0, .22, .78), mat('ER_WcSeat', 0x1a1a1c, 0, .6), g, .01)
    for s in (-1, 1):
        torus(f'{name}_wheel{s}', .3, .018, (s * .28, .1, .3), M_blackmatte(), g, 32, 8).rotation_euler = (0, PI / 2, 0)
        torus(f'{name}_push{s}', .27, .007, (s * .3, .1, .3), M_chrome(), g, 32, 6).rotation_euler = (0, PI / 2, 0)
        cyl(f'{name}_caster{s}', .05, .025, (s * .2, -.3, .05), M_blackmatte(), g, 12, rot=(0, PI / 2, 0))
        stick(f'{name}_frame{s}', (s * .23, -.3, .1), (s * .23, .22, 1.0), .012, M_chrome(), g, 8)
        stick(f'{name}_handle{s}', (s * .23, .22, 1.0), (s * .23, .32, 1.0), .015, M_blackmatte(), g, 8)
    return g

def er(rt):
    X0, X1, Y0, Y1, H = -6, 6, -4.5, 4.5, 3.0
    box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), M_floor(), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('ER_Ceil', 0xf4f6f6, 0, .9), rt)
    for nm, a, b in (('w_back', (X0, Y1), (X1, Y1)), ('w_front', (X0, Y0), (X1, Y0)), ('w_left', (X0, Y0), (X0, Y1)), ('w_right', (X1, Y0), (X1, Y1))):
        wall(nm, a, b, rt, [(5.2, 6.8, 0, 2.3)] if nm == 'w_front' else [], z1=H, m=M_wall(), t=.15)
    box('wall_guard', (X1 - X0 - .3, .03, .15), (0, Y1 - .09, .9), mat('ER_Guard', 0x6a9ab8, 0, .4), rt)
    for k, (col, y) in enumerate(((0xe83a3a, -1.2), (0x3a8ae8, -1.4), (0x3ab84a, -1.6))):
        box(f'guide_line{k}', (X1 - X0 - 1, .08, .002), (0, y, .001), mat(f'ER_Line{k}', col, 0, .4), rt)
    r = random.Random(7); drips = []
    for k in range(4):
        x = -4.5 + k * 2.4
        bed(f'bay{k}', rt, (x, Y1 - 1.5, 0), PI, r, monitor=True, drip=drips)
        stick(f'track{k}', (x - 1.1, Y1 - .1, H - .05), (x - 1.1, Y1 - 3.0, H - .05), .01, M_steel(), rt, 6)
        curtain_sheet(f'curtain{k}', rt, [(x - 1.1, Y1 - .15), (x - 1.1, Y1 - 3.0), (x - .4, Y1 - 3.0)], 2.2).location = (0, 0, H - .08)
        plane_uv(f'bayno{k}', .3, .2, (x, Y1 - .085, 2.2), mat(f'ER_BayNo{k}', 0xffffff, 0, .4, tex=_tex(f'er_bay{k}.jpg', (300, 200), sign_tex(f'{k + 1}', (230, 60, 60), (255, 255, 255), (300, 200), 140, FB))), rt)
    # resus bay at left front
    stretcher('resus_bed', rt, (-4.5, -2.5, 0), PI / 2)
    lamp = node('surg_lamp', rt, (-4.5, -2.5, H))
    stick('sl_arm', (0, 0, 0), (0, 0, -.6), .03, mat('ER_LampArm', 0xe8ecee, .3, .4), lamp, 10)
    lathe('sl_head', [(0, 0), (.42, -.08), (.45, -.14), (0, -.12)], (0, 0, -.62), mat('ER_LampHead', 0xe8ecee, .3, .4), lamp, 40)
    for k in range(7):
        a = k * 2 * PI / 7; rr = 0 if k == 0 else .25
        cyl(f'sl_led{k}', .06, .01, (math.cos(a) * rr, math.sin(a) * rr, -.76), glow('ER_SurgLED', 0xffffff, 30), lamp, 16)
    crash_cart('crash_cart', rt, (-3.0, -3.3, 0), 0)
    # nurses station at right front
    ns = node('station', rt, (3.2, -2.0, 0))
    rbox('ns_counter', (3.4, .5, 1.1), (0, .9, .55), mat('ER_Station', 0xe8ecee, 0, .4), ns, .02)
    rbox('ns_top', (3.5, .6, .04), (0, .9, 1.12), mat('ER_StationTop', 0xffffff, 0, .4, tex='wood_pine_col.jpg'), ns, .01)
    rbox('ns_desk', (3.2, .8, .04), (0, .3, .74), mat('ER_StationTop', 0xffffff, 0, .4, tex='wood_pine_col.jpg'), ns, .01)
    for k in range(3):
        rbox(f'ns_mon{k}', (.5, .04, .32), (-1.0 + k * 1.0, .45, .98), M_blackgloss(), ns, .01)
        plane_uv(f'ns_scr{k}', .46, .28, (-1.0 + k * 1.0, .429, .98), mat('ER_NsScr', 0xffffff, 0, .2, tex=_tex('er_ns.jpg', (460, 280), lambda im, d: (d.rectangle([0, 0, 460, 280], fill=(240, 246, 250)), d.rectangle([0, 0, 460, 36], fill=(30, 90, 150)), d.text((230, 18), 'KURO EMR', font=ImageFont.truetype(FB, 24), fill=(255, 255, 255), anchor='mm'), [d.rectangle([16, 50 + i * 36, 444, 76 + i * 36], outline=(160, 180, 200)) for i in range(6)] and None)), emit_tex=True, emit=0xffffff, emit_s=1.2), ns)
        rbox(f'ns_file{k}', (.25, .32, .04), (-1.4 + k * 1.1, .2, .78), mat(f'ER_File{k}', [0x3a8ae8, 0xe8d050, 0xe85a5a][k], 0, .5), ns, .005)
    plane_uv('ns_sign', 1.8, .4, (0, .64, 1.6), mat('ER_NsSign', 0xffffff, 0, .4, tex=_tex('er_nssign.jpg', (900, 200), sign_tex('간호사실 NURSE', (30, 90, 150), (255, 255, 255), (900, 200), 80))), ns)
    stretcher('stretcher', rt, (0, -2.6, 0), PI / 2 + .1)
    wheelchair('wheelchair', rt, (1.6, -3.6, 0), .6)
    for k, x in enumerate((-1.5, 1.2)):
        stick(f'san_post{k}', (x, -.8, 0), (x, -.8, 1.1), .02, M_steel(), rt, 8)
        rbox(f'san_box{k}', (.12, .08, .2), (x, -.8, 1.2), M_white(), rt, .01)
    plane_uv('er_sign', 2.4, .5, (0, Y0 + .085, 2.6), mat('ER_Sign', 0xffffff, 0, .4, tex=_tex('er_sign.jpg', (960, 200), sign_tex('응급실 EMERGENCY', (220, 40, 40), (255, 255, 255), (960, 200), 90)), emit_tex=True, emit=0xffffff, emit_s=1.6), rt, rot=(0, 0, PI))
    alarm = node('alarm', rt)
    sphere('alarm_light', .08, (X1 - .2, Y0 + .3, H - .15), glow('ER_Alarm', 0xff2a1a, 12), alarm, 16, 10)
    lights = node('lights', rt)
    for i in range(4):
        for j in range(2): box(f'panel{i}{j}', (1.2, .6, .04), (-4.5 + i * 3, -2.2 + j * 3.0, H - .03), glow('ER_Panel', 0xf4f8ff, 6), lights)
    D_ = 4.0
    clip(alarm, 'alarm', 'scale', [(t, (1, 1, 1) if int(t * 3) % 2 == 0 else OFF) for t in [i / 6 for i in range(25)]])
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, dr in enumerate(drips):
        t0 = k * .3
        clip(dr, 'drip', 'location', [(0, (0, 0, .045)), (t0, (0, 0, .045)), (t0 + .5, (0, 0, .005)), (t0 + .52, (0, 0, .045)), (D_, (0, 0, .045))])

# ================================================================ jjimjilbang
def sheep_towel(name, parent, loc, col, rz=0):
    g = node(name, parent, loc, (0, 0, rz))
    tm = mat(f'JJ_Towel{col:06x}', col, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1.0)
    sculpt(f'{name}_band', [E((0, 0, .04), 1, (.09, .08, .04))], g, tm, res=.008)
    for s in (-1, 1): sculpt(f'{name}_roll{s}', [E((s * .07, .0, .07), 1, (.035, .035, .03))], g, tm, res=.006)
    return g

def jjimjil(rt):
    X0, X1, Y0, Y1, H = -6, 6, -4.5, 4.5, 3.2
    box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('JJ_Floor', 0xd8a860, 0, .5, coat=.15, tex='wood_pine_col.jpg'), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('JJ_Ceil', 0xf0e4cc, 0, .9, tex='wood_pine_col.jpg'), rt)
    wm = mat('JJ_Wall', 0xe8d4a8, 0, .85, ntex='concrete_nrm.jpg', nstr=.8)
    for nm, a, b in (('w_back', (X0, Y1), (X1, Y1)), ('w_front', (X0, Y0), (X1, Y0)), ('w_left', (X0, Y0), (X0, Y1)), ('w_right', (X1, Y0), (X1, Y1))):
        wall(nm, a, b, rt, z1=H, m=wm, t=.15)
    for k in range(13): box(f'beam{k}', (.12, Y1 - Y0, .1), (X0 + k, 0, H - .05), mat('JJ_Beam', 0xffffff, 0, .5, tex='wood_walnut_col.jpg'), rt)
    # kiln dome (back left)
    kx, ky = -3.5, 2.5
    kiln = node('kiln', rt, (kx, ky, 0))
    lathe('kiln_dome', [(0, 2.4), (.6, 2.3), (1.3, 1.9), (1.7, 1.2), (1.85, .4), (1.9, 0), (1.75, 0), (1.7, .4), (1.55, 1.2), (1.2, 1.8), (.55, 2.15), (0, 2.25)], (0, 0, 0), mat('JJ_Clay', 0xa86a3a, 0, .9, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=1.4), kiln, 48)
    door_arch = node('kiln_door', kiln, (0, -1.86, 0))
    rbox('kiln_door_frame', (1.0, .7, 1.55), (0, .2, .775), mat('JJ_DoorWood', 0xffffff, 0, .6, tex='wood_dark_col.jpg'), door_arch, .02)
    box('kiln_door_hole', (.55, .02, .9), (0, -.152, .47), mat('JJ_KilnGlow', 0xff8a3a, 0, .8, emit=0xff6a20, emit_s=3), door_arch)
    plane_uv('kiln_sign', .85, .28, (0, -2.015, 1.27), mat('JJ_KilnSign', 0xffffff, 0, .5, tex=_tex('jj_kiln.jpg', (600, 200), sign_tex('황토 불가마 85℃', (90, 50, 30), (255, 230, 180), (600, 200), 64))), kiln, rot=(0, 0, 0))
    # mats + wooden pillows + people things
    r = random.Random(9)
    cols = [0xe8a8a8, 0xa8c8e8, 0xe8d8a8, 0xb8e0b0]
    for k in range(8):
        x = -.8 + (k % 4) * 1.4; y = -2.6 + (k // 4) * 2.4
        rbox(f'mat{k}', (.8, 1.8, .02), (x, y, .01), mat(f'JJ_Mat{k % 4}', cols[k % 4], 0, .8), rt, .008)
        pl = node(f'wpillow{k}', rt, (x, y + .72, .02))
        rbox(f'wp_block{k}', (.32, .12, .1), (0, 0, .05), mat('JJ_WoodPillow', 0xffffff, 0, .5, tex='wood_pine_col.jpg'), pl, .02)
        if k % 3 == 0: sheep_towel(f'sheep{k}', rt, (x + .25, y - .5, .02), cols[(k + 1) % 4], r.uniform(0, 3))
    for k in range(3):
        g = node(f'lowtable{k}', rt, (2.6 + k * .2, -3.4 + k * .1, 0))
        rbox(f'lt_top{k}', (.7, .5, .03), (k * .0, k * 1.2, .32), mat('JJ_LowTable', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), g, .01)
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'lt_leg{k}{sx}{sy}', (sx * .3, k * 1.2 + sy * .2, 0), (sx * .3, k * 1.2 + sy * .2, .31), .015, mat('JJ_LowTable', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), g, 6)
        lathe(f'sikhye{k}', [(0, 0), (.035, 0), (.04, .1), (0, .1)], (-.1, k * 1.2, .335), mat('JJ_Cup', 0xf4f0e8, 0, .3), g, 16, close_top=False)
        cyl(f'sikhye_l{k}', .036, .08, (-.1, k * 1.2, .337), mat('JJ_Sikhye', 0xe8d8a8, 0, .1, transm=.3), g, 16)
        for j in range(3): sphere(f'egg{k}{j}', .025, (.08 + j * .05, k * 1.2, .36), mat('JJ_Egg', 0x8a5a3a, 0, .4, coat=.3), g, 12, 8, (1, 1, 1.25))
    # snack counter on right wall
    sc = node('snack', rt, (X1 - .5, 1.8, 0))
    rbox('sc_counter', (.6, 2.4, 1.0), (0, 0, .5), mat('JJ_Counter', 0xffffff, 0, .5, tex='wood_walnut_col.jpg'), sc, .02)
    rbox('sc_top', (.7, 2.5, .04), (0, 0, 1.02), mat('JJ_Top', 0xf2eee6, 0, .3), sc, .01)
    lathe('egg_basket', [(0, 0), (.18, 0), (.22, .12), (0, .02)], (0, -.6, 1.04), mat('JJ_Basket', 0xb88a4a, 0, .7), sc, 24, close_top=False)
    for j in range(9):
        a = j * .7; rr = .04 + (j % 3) * .05
        sphere(f'sc_egg{j}', .025, (math.cos(a) * rr, -.6 + math.sin(a) * rr, 1.1), mat('JJ_Egg', 0x8a5a3a, 0, .4, coat=.3), sc, 12, 8, (1, 1, 1.25))
    rbox('sc_fridge', (.55, .6, 1.8), (.05, .8, .9), mat('JJ_Fridge', 0xd8dcdf, .3, .3), sc, .02)
    box('sc_fridge_glass', (.02, .45, 1.4), (-.23, .8, 1.0), mat('JJ_FGlass', 0xc8e8f0, 0, .05, transm=.6, alpha=.4, emit=0xe8f4ff, emit_s=.8), sc)
    plane_uv('menu', 1.6, .8, (X1 - .085, .6, 2.1), mat('JJ_Menu', 0xffffff, 0, .5, tex=_tex('jj_menu.jpg', (800, 400), lambda im, d: (d.rectangle([0, 0, 800, 400], fill=(60, 40, 24)), d.text((400, 50), 'KURO 스낵', font=ImageFont.truetype(FK, 54), fill=(255, 220, 150), anchor='mm'), d.text((60, 130), '식혜 ........ 3,000', font=ImageFont.truetype(FK, 44), fill=(255, 255, 255)), d.text((60, 200), '맥반석 계란 2,000', font=ImageFont.truetype(FK, 44), fill=(255, 255, 255)), d.text((60, 270), '라면 ........ 5,000', font=ImageFont.truetype(FK, 44), fill=(255, 255, 255)), d.text((60, 340), '미역국 ..... 6,000', font=ImageFont.truetype(FK, 44), fill=(255, 255, 255))))), rt, rot=(0, 0, -PI / 2))
    # TV on the front wall
    rbox('tv', (2.0, .08, 1.15), (0, Y0 + .12, 2.0), M_blackgloss(), rt, .01)
    plane_uv('tv_scr', 1.94, 1.08, (0, Y0 + .165, 2.0), mat('JJ_Tv', 0xffffff, 0, .2, tex=_tex('jj_tv.jpg', (960, 540), lambda im, d: (d.rectangle([0, 0, 960, 540], fill=(40, 70, 120)), d.text((480, 230), 'KURO 드라마', font=ImageFont.truetype(FK, 96), fill=(255, 255, 255), anchor='mm'), d.text((480, 360), '제 16화', font=ImageFont.truetype(FK, 60), fill=(255, 220, 120), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=1.3), rt, rot=(0, 0, PI))
    # lockers on the left wall
    for k in range(10):
        y = -3.6 + k * .45
        rbox(f'locker{k}', (.45, .43, 1.8), (X0 + .3, y, .9), mat('JJ_Locker', 0xe8e4dc, .2, .4), rt, .01)
        cyl(f'locker_lock{k}', .03, .02, (X0 + .53, y, 1.2), mat('JJ_Lock', 0xc89a30, .8, .3), rt, 12, rot=(0, PI / 2, 0))
    plane_uv('hall_sign', 2.6, .5, (2.5, Y1 - .085, 2.6), mat('JJ_HallSign', 0xffffff, 0, .4, tex=_tex('jj_sign.jpg', (960, 180), sign_tex('KURO 찜질방 · 수면실 →', (120, 60, 30), (255, 230, 180), (960, 180), 76)), emit_tex=True, emit=0xffffff, emit_s=1.0), rt)
    plant('plant', rt, (X1 - .5, Y1 - .5, 0), 1.1)
    glow_n = node('kiln_glow', kiln, (0, -1.86, 0))
    box('kiln_glow_m', (.5, .02, .85), (0, -.16, .47), mat('JJ_GlowVeil', 0xff7a30, 0, .5, emit=0xff6a20, emit_s=1.5, alpha=.25), glow_n)
    lights = node('lights', rt)
    for i in range(4):
        for j in range(2): cyl(f'lamp{i}{j}', .25, .04, (-4.5 + i * 3, -2.2 + j * 3.5, H - .04), glow('JJ_Lamp', 0xffe0b0, 6), lights, 24)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(glow_n, 'glow', 'scale', [(t, (1, 1, 1) if int(t * 5) % 3 else (1, 1, .97)) for t in [i * .2 for i in range(21)]])

er.keep_origin = True
jjimjil.keep_origin = True
ASSETS = {'ka_set_er': er, 'ka_set_jjimjil': jjimjil}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
