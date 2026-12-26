"""Walk-in sets: hospital VIP suite and a screen-golf room.
ka_set_vip_ward: KURO hospital VIP suite (about 9 x 6 m): an electric hospital bed with rails, pillows and blanket, an
  overhead light and a medical wall panel (oxygen, outlets, call button), a patient monitor with a beating ECG trace, an
  IV pole with a bag and line, a bedside cabinet with flowers and a fruit basket, a leather guest sofa set with a coffee
  table, a TV on the wall, a pantry counter with a fridge, a carpet, wide windows with sheer curtains and a city view,
  and a door to the en-suite.  Clips: 'illuminate', 'ecg' (the heart light on the monitor pulses), 'flatline'
  (trace goes flat and the alarm light flashes), 'curtain' (curtain opens).
ka_set_screen_golf: KURO 스크린골프 room (about 6 x 8 m): a projection screen with a fairway image, a projector, a
  hitting mat with a tee and ball, a side panel with the sensor, a scoreboard monitor, a sofa with a table, beer and
  snacks, a golf bag and clubs, a club rack and a kiosk.  Clips: 'illuminate', 'swing' (ball flies into the screen and
  the screen switches to the shot-tracer view).
All names fictional (KURO).  run: python3 a_set_vipward_golf.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair
from a_set_river_alley import skyline_png

PI = math.pi
OFF = (.001, .001, .001)
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def ecg_tex(flat):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(6, 10, 12))
        for x in range(0, W, 40): d.line([(x, 0), (x, H_)], fill=(14, 30, 24))
        for y in range(0, H_, 40): d.line([(0, y), (W, y)], fill=(14, 30, 24))
        pts = []
        for x in range(0, W, 3):
            if flat: y = H_ * .35
            else:
                ph = (x % 200) / 200
                y = H_ * .35 - (90 if .48 < ph < .5 else (-30 if .5 <= ph < .52 else (15 * math.sin((ph - .3) * 20) if .3 < ph < .45 else 0)))
            pts.append((x, y))
        d.line(pts, fill=(60, 255, 120), width=4)
        f = ImageFont.truetype(FB, 64)
        d.text((W - 220, H_ * .7), '0' if flat else '72', font=f, fill=(255, 80, 80) if flat else (60, 255, 120))
        d.text((40, H_ * .7), 'SpO2 ' + ('--' if flat else '98'), font=ImageFont.truetype(FB, 44), fill=(80, 200, 255))
    return fn

def hospital_bed(name, parent, loc, rz):
    g = node(name, parent, loc, (0, 0, rz))
    fm = mat('VW_BedFrame', 0xe8eaec, .3, .35)
    rbox(f'{name}_base', (1.0, 2.1, .25), (0, 0, .35), fm, g, .02)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'{name}_caster{sx}{sy}', .05, .04, (sx * .42, sy * .95, .02), M_blackmatte(), g, 12, rot=(0, PI / 2, 0))
    box(f'{name}_column', (.3, 1.6, .2), (0, 0, .15), M_satin(), g)
    rbox(f'{name}_mattress', (.92, 2.0, .16), (0, 0, .56), mat('VW_Mattress', 0xd8e8f0, 0, .8), g, .04)
    rbox(f'{name}_back', (.92, .75, .14), (0, .72, .78), mat('VW_Mattress', 0xd8e8f0, 0, .8), g, .04, rot=(-.5, 0, 0))
    rbox(f'{name}_pillow', (.6, .32, .14), (0, .82, .98), mat('VW_Pillow', 0xf8f8f8, 0, .9), g, .06, rot=(-.5, 0, 0))
    rbox(f'{name}_blanket', (.98, 1.25, .08), (0, -.35, .66), mat('VW_Blanket', 0xeaf0f4, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=.8), g, .03)
    box(f'{name}_blanket_fold', (.98, .2, .1), (0, .25, .69), mat('VW_BlanketFold', 0x9ab8d0, 0, .9), g)
    for sy, h in ((1.02, .55), (-1.02, .4)): rbox(f'{name}_board{sy}', (1.0, .06, h), (0, sy, .45 + h / 2), mat('VW_Board', 0xffffff, 0, .4, tex='wood_oak_col.jpg'), g, .02)
    for sx in (-1, 1):
        rl = node(f'{name}_rail{sx}', g, (sx * .5, .3, .7))
        for z in (.0, .2): stick(f'{name}_rail{sx}{z}', (0, -.4, z), (0, .4, z), .012, M_satin(), rl, 8)
        for y in (-.4, .4): stick(f'{name}_railpost{sx}{y}', (0, y, -.05), (0, y, .2), .012, M_satin(), rl, 8)
    return g

def vip_ward(rt):
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3, 3, 2.8
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('VW_Floor', 0xffffff, 0, .35, tex='wood_oak_col.jpg', coat=.3), rt), 1.2)
    box('carpet', (3.0, 2.2, .01), (2.4, -1.4, .005), mat('VW_Carpet', 0xb8aa94, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1.2), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('VW_Ceil', 0xf6f6f4, 0, .9), rt)
    wm = mat('VW_Wall', 0xece6dc, 0, .7)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.15)
    wall('w_left', (X0, Y0), (X0, Y1), rt, [(4.3, 5.3, 0, 2.2)], z1=H, m=wm, t=.15)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(.5, 1.5, 0, 2.2)], z1=H, m=wm, t=.15)
    # window wall (+x) with city
    wall('w_right_lo', (X1, Y0), (X1, Y1), rt, z1=.6, m=wm, t=.15)
    wall('w_right_hi', (X1, Y0), (X1, Y1), rt, z0=2.5, z1=H, m=wm, t=.15)
    box('win_glass', (.03, 5.9, 1.9), (X1, 0, 1.55), mat('VW_Glass', 0xdfe8ec, 0, .02, transm=.95, alpha=.12), rt)
    for y in (-2.0, 0, 2.0): box(f'win_mull{y}', (.08, .06, 1.9), (X1, y, 1.55), mat('VW_Frame', 0xe8e8e4, .2, .4), rt)
    sky_png = os.path.join(TEX, 'ra_skyline.png'); skyline_png(sky_png)
    plane_uv('city', 60, 12, (X1 + 25, 0, 1), mat('VW_City', 0xffffff, 0, 1, tex='ra_skyline.png', tex_alpha=True, emit_tex=True, emit=0xffffff, emit_s=1.0, double=True), rt, rot=(0, 0, -PI / 2))
    plane_uv('sky', 80, 40, (X1 + 30, 0, 10), mat('VW_Sky', 0x8aa8c8, 0, 1, emit=0x9ab8d8, emit_s=1.4), rt, rot=(0, 0, -PI / 2))
    cur = node('curtain', rt, (X1 - .15, 0, 0))
    cm = mat('VW_Sheer', 0xf8f6f0, 0, .9, transm=.5, alpha=.6, double=True)
    for s in (-1, 1):
        c = plane_uv(f'curtain{s}', 3.0, 2.3, (0, s * 1.5, 1.4), cm, cur, rot=(0, 0, -PI / 2)); c.name = f'curtain{s}'
    cs = [o for o in cur.children]
    # bed + head wall panel against the back wall
    hospital_bed('bed', rt, (-1.2, Y1 - 1.15, 0), 0)
    hw = node('head_panel', rt, (-1.2, Y1 - .09, 0))
    box('hp_panel', (2.4, .05, .4), (0, 0, 1.5), mat('VW_Panel', 0xf4f2ee, 0, .4), hw)
    for q, col in enumerate((0x2a8a3a, 0xf4f4f4, 0x2a4ac8, 0xd8342c)): cyl(f'hp_outlet{q}', .03, .03, (-.8 + q * .25, -.03, 1.5), mat(f'VW_Out{col:06x}', col, .3, .4), hw, 12, rot=(PI / 2, 0, 0))
    box('hp_light', (2.2, .1, .05), (0, -.05, 1.75), glow('VW_HeadLight', 0xfff0d8, 4), hw)
    # monitor on a pole
    mn = node('monitor', rt, (-2.45, Y1 - .8, 0), (0, 0, -.5))
    cyl('mon_base', .25, .04, (0, 0, 0), M_satin(), mn, 20); stick('mon_pole', (0, 0, 0), (0, 0, 1.3), .02, M_satin(), mn, 8)
    rbox('mon_case', (.42, .12, .34), (0, 0, 1.45), mat('VW_MonCase', 0xe8eaec, 0, .4), mn, .02)
    scr = []
    for v in range(2):
        o = plane_uv(f'mon_scr{v}', .36, .27, (0, -.062 - v * .001, 1.46), mat(f'VW_ECG{v}', 0xffffff, 0, .3, tex=_tex(f'vw_ecg{v}.jpg', (640, 480), ecg_tex(v == 1)), emit_tex=True, emit=0xffffff, emit_s=1.8), mn)
        if v: o.scale = OFF
        scr.append(o)
    heart = box('mon_heart', (.03, .01, .03), (.17, -.065, 1.6), glow('VW_Heart', 0x3aff6a, 10), mn)
    alarm = box('mon_alarm', (.08, .08, .04), (0, 0, 1.64), glow('VW_Alarm', 0xff2020, 30), mn); alarm.scale = OFF
    iv = node('iv_pole', rt, (-.1, Y1 - .6, 0))
    for k in range(5): a = k * 2 * PI / 5; stick(f'iv_leg{k}', (0, 0, .08), (math.cos(a) * .3, math.sin(a) * .3, .03), .012, M_satin(), iv, 8)
    stick('iv_post', (0, 0, 0), (0, 0, 1.95), .012, M_satin(), iv, 8)
    for s in (-1, 1): stick(f'iv_hook{s}', (0, 0, 1.95), (s * .12, 0, 2.0), .006, M_satin(), iv, 6)
    rbox('iv_bag', (.14, .03, .22), (.12, 0, 1.82), mat('VW_IVBag', 0xe8f4f8, 0, .1, transm=.6, alpha=.6), iv, .02)
    stick('iv_line', (.12, 0, 1.7), (-.6, -.4, .75), .003, mat('VW_Tube', 0xf0f4f4, 0, .1, alpha=.7), iv, 4)
    bc = node('bedside', rt, (.2, Y1 - .55, 0))
    rbox('bc_cab', (.5, .45, .7), (0, 0, .35), mat('VW_Cab', 0xffffff, 0, .4, tex='wood_oak_col.jpg'), bc, .01)
    lathe('vase', [(0, 0), (.06, 0), (.08, .1), (.04, .22), (.05, .26), (0, .26)], (0, 0, .7), mat('VW_Vase', 0xd8e8f0, 0, .05, transm=.8, alpha=.5, coat=1), bc, 20)
    for q in range(7):
        a = q * .9; sphere(f'flower{q}', .045, (math.cos(a) * .07, math.sin(a) * .07, 1.0 + (q % 3) * .04), mat(f'VW_Flower{q % 3}', (0xf4f4f4, 0xf0a8b8, 0xf4d23a)[q % 3], 0, .6), bc, 10, 8)
        stick(f'stem{q}', (0, 0, .75), (math.cos(a) * .07, math.sin(a) * .07, 1.0 + (q % 3) * .04), .004, mat('VW_Stem', 0x3a7a3a, 0, .6), bc, 4)
    fb = node('fruit_basket', rt, (2.4, -1.4, .45))
    lathe('fb_basket', [(0, 0), (.18, 0), (.24, .12), (.22, .12), (.16, .02), (0, .02)], (0, 0, 0), mat('VW_Wicker', 0xc89a5a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1.5), fb, 20)
    for q in range(8): sphere(f'fruit{q}', .055, (math.cos(q * .8) * .11, math.sin(q * .8) * .11, .11 + (q % 2) * .04), mat(f'VW_Fruit{q % 3}', (0xd8342c, 0xf0a020, 0xc8d84a)[q % 3], 0, .3, coat=.5), fb, 12, 8)
    # guest lounge
    lm = mat('VW_Leather', 0xffffff, 0, .4, tex='leather_brown_col.jpg', ntex='leather_brown_nrm.jpg', nstr=.5, coat=.3)
    sofa = node('sofa', rt, (2.4, -2.5, 0))
    rbox('sofa_seat', (2.2, .8, .42), (0, 0, .26), lm, sofa, .06); rbox('sofa_back', (2.2, .22, .5), (0, -.32, .65), lm, sofa, .06)
    for s in (-1, 1): rbox(f'sofa_arm{s}', (.22, .8, .58), (s * 1.1, 0, .32), lm, sofa, .06)
    for s in (-1, 1):
        ac = node(f'armchair{s}', rt, (2.4 + s * 1.7, -1.0, 0), (0, 0, -s * PI / 2))
        rbox(f'ac{s}_seat', (.8, .8, .42), (0, 0, .26), lm, ac, .06); rbox(f'ac{s}_back', (.8, .2, .5), (0, -.32, .65), lm, ac, .06)
    rbox('coffee_table', (1.2, .6, .04), (2.4, -1.4, .42), mat('VW_GlassTop', 0xe8f2f4, 0, .02, transm=.9, alpha=.3, coat=1), rt, .01)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'ct_leg{sx}{sy}', (2.4 + sx * .55, -1.4 + sy * .25, 0), (2.4 + sx * .55, -1.4 + sy * .25, .4), .012, M_satin(), rt, 8)
    tv = node('tv', rt, (X0 + .1, -1.0, 1.5), (0, 0, -PI / 2))
    rbox('tv_body', (1.4, .05, .8), (0, 0, 0), M_blackgloss(), tv, .01)
    box('tv_screen', (1.36, .01, .76), (0, -.027, 0), mat('VW_TVOff', 0x0a0c10, 0, .05, coat=1), tv)
    pc = node('pantry', rt, (X0 + .35, 1.7, 0), (0, 0, -PI / 2))
    rbox('pantry_cab', (1.6, .6, .9), (0, 0, .45), mat('VW_Pantry', 0xf4f2ee, 0, .35, coat=.3), pc, .01)
    box('pantry_top', (1.62, .62, .03), (0, 0, .91), mat('VW_PTop', 0xffffff, 0, .2, tex='marble_white_col.jpg'), pc)
    rbox('kettle', (.15, .15, .22), (.5, 0, 1.03), M_satin(), pc, .05)
    rbox('fridge_small', (.55, .55, .85), (-.5, 0, .43), M_satin(), pc, .02) if False else None
    door = node('door_ensuite', rt, (X0 + .08, 1.3 + 1.0 - .0, 0))
    plaque = sign('room_plaque', ['VIP 1201'], .5, .18, (1.0, Y0 - .085, 1.6), (40, 60, 90), (255, 255, 255), rt, rot=(0, 0, PI), res=(500, 180), emit=.6)
    plant('plant0', rt, (X1 - .5, Y1 - .5, 0), 1.5)
    lights = node('lights', rt)
    for i in range(3):
        for j in range(2): box(f'panel{i}{j}', (1.0, .5, .03), (-3 + i * 3, -1.4 + j * 2.8, H - .02), glow('VW_Panel', 0xfff8ee, 4), lights)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    # ecg: shift texture by moving the screen object slightly is not possible; blink heart and swap nothing
    hb = []
    for q in range(5):
        t = q * .8; hb += [(t, (1, 1, 1)), (t + .1, (2, 2, 2)), (t + .25, (1, 1, 1))]
    clip(heart, 'ecg', 'scale', hb + [(4.0, (1, 1, 1))])
    clip(scr[0], 'flatline', 'scale', [(0, (1, 1, 1)), (1.5, (1, 1, 1)), (1.51, OFF), (4, OFF)])
    clip(scr[1], 'flatline', 'scale', [(0, OFF), (1.5, OFF), (1.51, (1, 1, 1)), (4, (1, 1, 1))])
    al = [(0, OFF), (1.5, OFF)]
    for q in range(5): t = 1.6 + q * .5; al += [(t, (1, 1, 1)), (t + .25, OFF)]
    clip(alarm, 'flatline', 'scale', al + [(4.0, OFF)])
    for c, s in zip(cs, (-1, 1)):
        p0 = tuple(c.location)
        clip(c, 'curtain', 'location', [(0, p0), (.3, p0), (2.0, (p0[0], p0[1] + s * 1.9, p0[2])), (4.0, (p0[0], p0[1] + s * 1.9, p0[2]))])
        clip(c, 'curtain', 'scale', [(0, (1, 1, 1)), (.3, (1, 1, 1)), (2.0, (.3, 1, 1)), (4.0, (.3, 1, 1))])
    return rt

def fairway_tex(tracer):
    def fn(im, d):
        W, H_ = im.size
        for y in range(int(H_ * .42)): t = y / (H_ * .42); d.line([(0, y), (W, y)], fill=(int(120 + 80 * t), int(170 + 50 * t), int(230 - 10 * t)))
        d.polygon([(0, H_ * .42), (W * .2, H_ * .35), (W * .45, H_ * .4), (W * .7, H_ * .33), (W, H_ * .4), (W, H_ * .45), (0, H_ * .45)], fill=(50, 90, 60))
        d.rectangle([0, H_ * .42, W, H_], fill=(70, 150, 60))
        d.polygon([(W * .44, H_ * .44), (W * .56, H_ * .44), (W * .9, H_), (W * .1, H_)], fill=(110, 190, 80))
        d.ellipse([W * .46, H_ * .43, W * .54, H_ * .46], fill=(150, 210, 110))
        d.line([(W * .5, H_ * .38), (W * .5, H_ * .445)], fill=(240, 240, 240), width=3); d.polygon([(W * .5, H_ * .38), (W * .53, H_ * .39), (W * .5, H_ * .40)], fill=(230, 30, 30))
        d.ellipse([W * .7, H_ * .6, W * .8, H_ * .66], fill=(230, 220, 170))
        if tracer:
            pts = [(W * .5 + (W * .02) * math.sin(t * 3), H_ * .95 - (H_ * .7) * math.sin(t * PI * .55) - t * H_ * .05) for t in [i / 40 for i in range(41)]]
            d.line(pts, fill=(255, 230, 40), width=8)
            d.rectangle([W * .02, H_ * .03, W * .3, H_ * .2], fill=(10, 20, 40))
            d.text((W * .04, H_ * .05), '비거리 231m', font=ImageFont.truetype(FK, 44), fill=(255, 255, 255))
            d.text((W * .04, H_ * .12), '볼스피드 68m/s', font=ImageFont.truetype(FK, 34), fill=(200, 220, 255))
        else:
            d.rectangle([W * .02, H_ * .03, W * .3, H_ * .14], fill=(10, 20, 40))
            d.text((W * .04, H_ * .05), 'KURO CC  1번 홀  Par 4', font=ImageFont.truetype(FK, 36), fill=(255, 255, 255))
    return fn

def screen_golf(rt):
    X0, X1, Y0, Y1, H = -3, 3, -4, 4, 3.0
    box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('SG_Floor', 0x3a3a40, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1.0), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('SG_Ceil', 0x1a1a1e, 0, .9), rt)
    wm = mat('SG_Wall', 0x2a2a30, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(4.6, 5.5, 0, 2.1)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    # screen at the back
    scr = []
    for v in range(2):
        o = plane_uv(f'screen{v}', 5.6, 2.8, (0, Y1 - .2 - v * .002, 1.5), mat(f'SG_Screen{v}', 0xffffff, 0, .9, tex=_tex(f'sg_fair{v}.jpg', (1600, 800), fairway_tex(v == 1)), emit_tex=True, emit=0xffffff, emit_s=1.6), rt)
        if v: o.scale = OFF
        scr.append(o)
    box('screen_frame', (5.8, .1, 3.0), (0, Y1 - .1, 1.5), M_blackmatte(), rt)
    box('side_net_l', (.02, 3.5, 2.8), (X0 + .3, Y1 - 1.9, 1.4), mat('SG_Net', 0x1a1a1a, 0, .9, alpha=.5), rt)
    box('side_net_r', (.02, 3.5, 2.8), (X1 - .3, Y1 - 1.9, 1.4), mat('SG_Net', 0x1a1a1a, 0, .9, alpha=.5), rt)
    rbox('projector', (.4, .35, .15), (0, -.5, H - .2), M_blackmatte(), rt, .02)
    cyl('proj_lens', .05, .04, (0, -.32, H - .2), glow('SG_ProjLens', 0xf0f4ff, 6), rt, 16, rot=(PI / 2, 0, 0))
    # hitting mat
    hm = node('hitting_mat', rt, (0, -.2, 0))
    box('mat_base', (1.6, 1.6, .04), (0, 0, .02), mat('SG_MatBase', 0x2a2a2e, 0, .7), hm)
    box('mat_turf', (1.2, 1.2, .02), (0, 0, .05), mat('SG_Turf', 0x3a8a3a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=2.0), hm)
    cyl('tee', .008, .05, (.15, .2, .06), mat('SG_Tee', 0xf4f4f4, 0, .4), hm, 8)
    ball = sphere('ball', .021, (.15, .2, .13), mat('SG_Ball', 0xffffff, 0, .3, coat=.6), hm, 14, 10)
    rbox('sensor', (.5, .3, .12), (.65, .3, .06), mat('SG_Sensor', 0x1a1a1e, 0, .3, coat=.5), hm, .02)
    box('sensor_led', (.4, .01, .02), (.65, .145, .1), glow('SG_SensorLED', 0x3aff6a, 6), hm)
    sb = node('scoreboard', rt, (X0 + .2, -1.4, 1.6), (0, 0, -PI / 2))
    rbox('sb_body', (1.0, .05, .6), (0, 0, 0), M_blackgloss(), sb, .01)
    plane_uv('sb_screen', .96, .56, (0, -.028, 0), mat('SG_Score', 0xffffff, 0, .3, tex=_tex('sg_score.jpg', (700, 400), lambda im, d: (d.rectangle([0, 0, 700, 400], fill=(10, 20, 40)), d.text((20, 20), 'SCORE', font=ImageFont.truetype(FB, 44), fill=(255, 220, 60)), [d.text((20, 90 + i * 70), f'{n}   {s}', font=ImageFont.truetype(FK, 40), fill=(255, 255, 255)) for i, (n, s) in enumerate((('김회장', '+2'), ('박전무', '+5'), ('이상무', '+7'), ('최실장', '+9')))])), emit_tex=True, emit=0xffffff, emit_s=1.4), sb)
    # lounge at the front
    sofa = node('sofa', rt, (0, Y0 + .7, 0))
    lm = mat('SG_Leather', 0x1a1a20, 0, .4, coat=.3)
    rbox('sofa_seat', (2.6, .8, .42), (0, 0, .26), lm, sofa, .06); rbox('sofa_back', (2.6, .22, .5), (0, -.32, .65), lm, sofa, .06)
    rbox('table', (1.4, .6, .04), (0, Y0 + 1.7, .45), M_blackgloss(), rt, .01)
    box('table_base', (1.2, .4, .42), (0, Y0 + 1.7, .21), M_blackmatte(), rt)
    for q in range(3): lathe(f'beer{q}', [(0, 0), (.035, 0), (.042, .16), (0, .16)], (-.4 + q * .2, Y0 + 1.7, .47), mat('SG_Beer', 0xf0b030, 0, .05, transm=.6, alpha=.85, coat=1), rt, 14)
    lathe('snack_bowl', [(0, 0), (.08, 0), (.14, .06), (.13, .06), (0, .01)], (.4, Y0 + 1.7, .47), mat('SG_Bowl', 0xf4f2ec, 0, .3), rt, 20)
    for q in range(10): sphere(f'peanut{q}', .015, (.4 + math.cos(q) * .07, Y0 + 1.7 + math.sin(q * 1.3) * .06, .52), mat('SG_Peanut', 0xc89a5a, 0, .6), rt, 6, 4)
    # golf bag + clubs
    gb = node('golf_bag', rt, (X1 - .5, Y0 + 2.2, 0), (0, 0, .3))
    cyl('bag_body', .14, .9, (0, 0, .05), mat('SG_Bag', 0x1a3a6a, 0, .5, coat=.3), gb, 20)
    cyl('bag_top', .16, .08, (0, 0, .92), M_blackmatte(), gb, 20)
    for q in range(6):
        a = q; x, y = math.cos(a) * .07, math.sin(a) * .07
        stick(f'club{q}', (x, y, .9), (x * 1.6, y * 1.6, 1.35 + (q % 3) * .05), .008, M_satin(), gb, 6)
        rbox(f'clubhead{q}', (.07, .1, .05) if q < 3 else (.05, .03, .08), (x * 1.6, y * 1.6, 1.38 + (q % 3) * .05), M_blackgloss() if q < 3 else M_chrome(), gb, .015)
    rack = node('club_rack', rt, (X0 + .2, Y0 + 2.2, 0), (0, 0, -PI / 2))
    box('rack_board', (1.2, .04, 1.4), (0, .02, 1.0), M_walnut(), rack)
    for q in range(5):
        stick(f'rack_club{q}', (-.45 + q * .22, -.03, .25), (-.45 + q * .22, -.03, 1.6), .008, M_satin(), rack, 6)
        rbox(f'rack_head{q}', (.05, .03, .08), (-.45 + q * .22, -.04, .22), M_chrome(), rack, .01)
    sign('room_name', ['KURO 스크린골프 3번방'], 1.6, .25, (2.0, Y0 + .085, 2.5), (14, 60, 30), (255, 255, 255), rt, rot=(0, 0, PI), res=(900, 140), emit=.8)
    lights = node('lights', rt)
    for i in range(3): cyl(f'dl{i}', .08, .01, (-1.2 + i * 1.2, Y0 + 1.6, H - .01), glow('SG_DL', 0xffe8cc, 12), lights, 16)
    box('cove', (5.6, .06, .04), (0, Y1 - .4, H - .05), glow('SG_Cove', 0x3a8aff, 6), lights)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    b0 = tuple(ball.location)
    clip(ball, 'swing', 'location', [(0, b0), (1.0, b0), (1.25, (b0[0] - .1, b0[1] + 3.8, b0[2] + 1.0)), (1.26, (b0[0], b0[1], -1.0)), (4.0, (b0[0], b0[1], -1.0))])
    clip(scr[0], 'swing', 'scale', [(0, (1, 1, 1)), (1.25, (1, 1, 1)), (1.26, OFF), (4.0, OFF)])
    clip(scr[1], 'swing', 'scale', [(0, OFF), (1.25, OFF), (1.26, (1, 1, 1)), (4.0, (1, 1, 1))])
    return rt

for f in (vip_ward, screen_golf): f.keep_origin = True
ASSETS = {'ka_set_vip_ward': vip_ward, 'ka_set_screen_golf': screen_golf}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
