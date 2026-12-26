"""Sets: an army base guard post and a blood donation centre.
ka_set_guard_post: KURO 부대 front gate (24 x 16 m outdoor): an access road with a speed bump and a stop line, a
  striped barrier arm, a guard booth with a sliding window, a searchlight and a phone, a stone unit sign, a flagpole
  with a waving flag, sandbag walls, a chain-link fence topped with wire coils, a spike strip, an inspection mirror,
  traffic cones and lamp posts.  Clips: 'illuminate', 'barrier' (arm lifts), 'flag' (flag waves), 'searchlight'
  (light sweeps).
ka_set_blood_center: KURO 헌혈의집 (9 x 6 m): four reclining donor chairs with arm boards, blood bags on mixer
  scales and drip stands, a reception kiosk, a screening booth, a nurse station, a snack and juice corner with a
  fridge, a waiting sofa, posters and a wall TV.  Clips: 'illuminate', 'bag' (the bags fill), 'shaker' (mixers
  rock), 'tv' (the TV screen changes).
All names fictional (KURO).  run: python3 a_set_guardpost_blood.py [name ...]"""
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

def stripe_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(240, 240, 236))
    for q in range(-2, 12): d.polygon([(q * 60, 0), (q * 60 + 30, 0), (q * 60 + 30 + H_, H_), (q * 60 + H_, H_)], fill=(210, 30, 30))

def flag_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(30, 80, 60)); d.ellipse([W * .35, H_ * .2, W * .65, H_ * .8], outline=(240, 200, 60), width=10)
    d.text((W / 2, H_ / 2), 'K', font=ImageFont.truetype(FK, 120), fill=(240, 200, 60), anchor='mm')

def guard_post(rt):
    rr = random.Random(175)
    uv_box(box('ground', (24, 16, .04), (0, 0, -.02), mat('GP_Dirt', 0xffffff, 0, .9, tex='dirt_col.jpg', ntex='dirt_nrm.jpg'), rt), 4.0)
    uv_box(box('road', (6, 16, .03), (0, 0, .005), mat('GP_Asph', 0xffffff, 0, .8, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg'), rt), 4.0)
    for q in range(6): box(f'cl{q}', (.12, 1.2, .004), (0, -7 + q * 2.6, .022), mat('GP_YLine', 0xf0c020, 0, .6), rt)
    box('stopline', (2.8, .35, .004), (-1.5, -2.2, .022), mat('GP_White', 0xf4f4f0, 0, .6), rt)
    uv_box(box('bump', (5.8, .5, .08), (0, -3.2, .04), mat('GP_Bump', 0xffffff, 0, .6, tex=_tex('gp_stripe.jpg', (512, 64), stripe_fn)), rt), 1.0)
    # booth
    bt = node('booth', rt, (4.2, 0, 0))
    wm = mat('GP_Booth', 0xd8d4c0, 0, .7, tex='stucco_white_col.jpg', ntex='stucco_white_nrm.jpg')
    box('bt_base', (2.6, 2.4, .2), (0, 0, .1), mat('GP_Conc', 0x9a9a94, 0, .8, tex='concrete_col.jpg'), bt)
    for nm, sz, lc in (('bt_wb', (2.4, .15, 2.4), (0, 1.1, 1.4)), ('bt_wr', (.15, 2.2, 2.4), (1.15, 0, 1.4)), ('bt_wfl', (.15, 2.2, .9), (-1.15, 0, .65)), ('bt_wfu', (.15, 2.2, .35), (-1.15, 0, 2.43)), ('bt_wf', (2.4, .15, .9), (0, -1.1, .65)), ('bt_wfu2', (2.4, .15, .35), (0, -1.1, 2.43))):
        uv_box(box(nm, sz, lc, wm, bt), 1.0)
    for sx in (-1, 1): box(f'bt_post_{sx}', (.15, .15, 1.15), (-1.15, sx * 1.02, 1.67), wm, bt)
    box('bt_roof', (3.0, 2.8, .2), (0, 0, 2.7), mat('GP_Roof', 0x3a5a3a, .2, .6), bt)
    gl = mat('GP_Glass', 0xd8e8f0, 0, .03, transm=.9, alpha=.25, double=True)
    win = node('bt_slide', bt, (-1.18, -.45, 1.67))
    box('bt_glass_s', (.03, 1.0, 1.1), (0, 0, 0), gl, win); box('bt_glass_f', (.03, 1.0, 1.1), (0, .95, 1.67 - 1.67), gl, win)
    box('bt_glass_front', (2.0, .03, 1.1), (0, -1.12, 1.67), gl, bt)
    box('bt_desk', (.6, 1.8, .8), (-.75, 0, .6), mat('GP_Desk', 0x6a7a6a, .3, .5), bt)
    rbox('bt_phone', (.2, .24, .1), (-.75, .3, 1.05), M_blackmatte(), bt, .02)
    rbox('bt_radio', (.3, .18, .14), (-.75, -.4, 1.07), mat('GP_Radio', 0x3a4a3a, .3, .5), bt, .02)
    sign('bt_sign', ['위 병 소'], 1.4, .3, (0, -1.19, 2.45), (30, 70, 40), (255, 255, 255), bt, res=(600, 130), emit=0)
    sl = node('searchlight', bt, (0, 0, 2.85))
    cyl('sl_base', .12, .15, (0, 0, 0), M_blackmatte(), sl, 16)
    head = node('sl_head', sl, (0, 0, .25), (0, 0, 0))
    cyl('sl_can', .18, .35, (0, 0, 0), mat('GP_SL', 0x2a3a2a, .4, .4), head, 20, rot=(PI / 2, 0, 0))
    cyl('sl_lens', .16, .01, (0, -.36, 0), glow('GP_SLLens', 0xfffae8, 40), head, 20, rot=(PI / 2, 0, 0))
    # barrier
    bp = node('barrier_post', rt, (2.8, -1.6, 0))
    rbox('bar_box', (.4, .4, 1.0), (0, 0, .5), mat('GP_BarBox', 0xe8c020, .2, .4), bp, .03)
    arm = node('barrier_arm', bp, (0, 0, .9))
    uv_box(box('arm_bar', (5.4, .1, .12), (-2.75, 0, 0), mat('GP_Arm', 0xffffff, 0, .5, tex=_tex('gp_arm.jpg', (512, 32), stripe_fn)), arm), 1.0)
    sign('arm_stop', ['정 지'], .6, .25, (-3.0, -.06, 0), (210, 30, 30), (255, 255, 255), arm, res=(300, 125), emit=.3)
    box('rest', (.15, .15, .85), (-2.8, -1.6, .425), mat('GP_BarBox', 0xe8c020, .2, .4), rt)
    # unit sign
    sgn = node('unit_sign', rt, (-5.5, -3.5, 0))
    uv_box(box('us_stone', (3.4, .7, 1.6), (0, 0, .8), mat('GP_Stone', 0xffffff, 0, .7, tex='stone_gray_col.jpg', ntex='stone_gray_nrm.jpg'), sgn), 1.5)
    sign('us_text', ['KURO 부대', '충성 · 단결 · 필승'], 3.0, 1.1, (0, -.36, .9), (60, 64, 62), (230, 200, 120), sgn, res=(1200, 440), emit=0)
    for q in range(8): sphere(f'us_shrub{q}', rr.uniform(.3, .45), (-1.6 + q * .45, .2, .2), mat('GP_Shrub', 0x2e5a22, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=2.5), sgn, 10, 8, scale=(1, 1, .8))
    # flag
    stick('flag_pole', (-8, 1, 0), (-8, 1, 7.5), .05, M_satin(), rt, 10)
    sphere('flag_ball', .08, (-8, 1, 7.55), mat('GP_Gold', 0xd8b048, .9, .3), rt, 12, 8)
    fm = mat('GP_Flag', 0xffffff, 0, .7, tex=_tex('gp_flag.jpg', (480, 320), flag_fn), double=True)
    prev = node('flag0', rt, (-7.95, 1, 7.3)); segs = [prev]; FW = 1.8 / 6
    for k in range(6):
        if k > 0:
            prev = node(f'flag{k}', segs[-1], (FW, 0, 0)); segs.append(prev)
        plane_uv(f'flag_seg{k}', FW, 1.2, (FW / 2, 0, -.6), fm, prev, uv=(k / 6, 0, (k + 1) / 6, 1))
    # sandbags
    sbm = mat('GP_Sand', 0x9a8a5a, 0, .9, tex='fabric_green_col.jpg', ntex='fabric_green_nrm.jpg')
    for row in range(4):
        for q in range(7):
            x = 6.3 + row % 2 * .25; y = -2.6 + q * .52 + (row % 2) * .26
            if q == 6 and row % 2: continue
            rbox(f'sb{row}_{q}', (.5, .3, .2), (x, y, .1 + row * .19), sbm, rt, .07, rot=(0, 0, PI / 2 + rr.uniform(-.1, .1)))
    # fence with coils
    fz = mat('GP_Chain', 0xa8acb0, .8, .4, alpha=.6)
    for side in (-1, 1):
        x0, x1 = (3.5, 12) if side > 0 else (-12, -3.5)
        for q in range(int((x1 - x0) / 2.5) + 1):
            stick(f'fp{side}{q}', (x0 + q * 2.5, 3.2, 0), (x0 + q * 2.5, 3.2, 2.4), .04, M_satin(), rt, 6)
        box(f'fence_mesh{side}', (x1 - x0, .01, 2.2), ((x0 + x1) / 2, 3.2, 1.2), fz, rt)
        for q in range(int(x1 - x0) * 2):
            torus(f'coil{side}_{q}', .25, .006, (x0 + q * .5, 3.2, 2.6), M_satin(), rt, 12, 3, rot=(0, PI / 2 + .3, 0))
    # spike strip, mirror, cones, lamps
    for q in range(10): box(f'spike{q}', (.12, .3, .08), (-1.4 + q * .3, -4.6, .04), mat('GP_Spike', 0x3a3a3a, .7, .4), rt)
    stick('mirror_pole', (1.5, -5.5, .2), (1.5, -4.6, .2), .02, M_satin(), rt, 6)
    cyl('mirror', .25, .02, (1.5, -4.4, .2), M_chrome(), rt, 20)
    for k, (x, y) in enumerate(((-2.6, -6), (2.6, -6), (-2.6, -8), (2.6, -8))):
        cyl(f'cone{k}', .17, .7, (x, y, 0), mat('GP_Cone', 0xf05a14, 0, .5), rt, 16, r2=.03)
        cyl(f'cone{k}_band', .11, .1, (x, y, .38), mat('GP_ConeW', 0xf4f4f0, 0, .4), rt, 16, r2=.09)
    lights = node('lights', rt)
    for k, (x, y) in enumerate(((-3.8, -1), (3.4, -5), (-3.8, 5))):
        stick(f'lp{k}', (x, y, 0), (x, y, 5.5), .06, mat('GP_Pole', 0x5a6a5a, .4, .5), rt, 8)
        box(f'lph{k}', (.5, .25, .12), (x + (.3 if x < 0 else -.3), y, 5.5), M_blackmatte(), rt)
        box(f'lpg{k}', (.42, .2, .02), (x + (.3 if x < 0 else -.3), y, 5.43), glow('GP_Lamp', 0xffe0b0, 25), lights)
    box('bt_inlight', (.6, .3, .02), (4.2, 0, 2.58), glow('GP_Tube', 0xf0f8ff, 12), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(arm, 'barrier', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.8, (0, 1.45, 0)), (3.0, (0, 1.45, 0)), (D_, (0, 1.4, 0))])
    for k, sg in enumerate(segs):
        clip(sg, 'flag', 'rotation_euler', [(t, (0, 0, (.08 if k == 0 else .32) * math.sin(t * 2 * PI / 2.0 - k * .9))) for t in [i / 10 for i in range(41)]])
    clip(head, 'searchlight', 'rotation_euler', [(0, (0, 0, -.8)), (2.0, (0, 0, .8)), (D_, (0, 0, -.79))])
    return rt

def poster_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 240, 240))
    d.ellipse([W * .3, H_ * .12, W * .7, H_ * .42], fill=(210, 30, 40)); d.polygon([(W * .32, H_ * .3), (W * .68, H_ * .3), (W * .5, H_ * .56)], fill=(210, 30, 40))
    d.text((W / 2, H_ * .66), '헌혈은 사랑입니다', font=ImageFont.truetype(FK, 46), fill=(180, 20, 30), anchor='mm')
    d.text((W / 2, H_ * .78), 'KURO 헌혈의집', font=ImageFont.truetype(FK, 34), fill=(60, 60, 60), anchor='mm')
    d.text((W / 2, H_ * .88), '전혈 · 혈장 · 혈소판', font=ImageFont.truetype(FK, 28), fill=(90, 90, 90), anchor='mm')

def tv_fn(k):
    def fn(im, d):
        W, H_ = im.size
        if k == 0:
            d.rectangle([0, 0, W, H_], fill=(40, 120, 200)); d.text((W / 2, H_ / 2 - 30), '오늘의 헌혈 목표', font=ImageFont.truetype(FK, 50), fill=(255, 255, 255), anchor='mm')
            d.rectangle([W * .15, H_ * .62, W * .85, H_ * .72], fill=(20, 60, 120)); d.rectangle([W * .15, H_ * .62, W * .62, H_ * .72], fill=(250, 90, 90))
        else:
            d.rectangle([0, 0, W, H_], fill=(30, 140, 90)); d.text((W / 2, H_ / 2 - 30), '헌혈 후 10분 휴식', font=ImageFont.truetype(FK, 50), fill=(255, 255, 255), anchor='mm')
            d.text((W / 2, H_ / 2 + 50), '수분을 충분히 드세요', font=ImageFont.truetype(FK, 36), fill=(220, 255, 230), anchor='mm')
    return fn

def donor_chair(name, parent, loc, rz, arm_side=1):
    g = node(name, parent, loc, (0, 0, rz))
    up = mat('BL_Uphol', 0xd8cbb0, 0, .5, ntex='leather_gray_nrm.jpg', nstr=.6, coat=.2)
    fr = mat('BL_Frame', 0xe8e8e4, .3, .4)
    box(f'{name}_base', (.6, .9, .3), (0, 0, .15), fr, g)
    rbox(f'{name}_seat', (.62, .6, .14), (0, 0, .58), up, g, .05, rot=(-.12, 0, 0))
    rbox(f'{name}_back', (.62, .14, .85), (0, .55, .95), up, g, .05, rot=(-.75, 0, 0))
    rbox(f'{name}_head', (.4, .12, .2), (0, .9, 1.25), up, g, .05, rot=(-.75, 0, 0))
    rbox(f'{name}_leg', (.6, .14, .6), (0, -.48, .5), up, g, .05, rot=(-1.15, 0, 0))
    box(f'{name}_post', (.15, .15, .3), (0, .1, .4), fr, g)
    for sx in (-1, 1):
        L = .85 if sx == arm_side else .45
        rbox(f'{name}_arm{sx}', (.14, L, .07), (sx * .4, .05 - (L - .45) / 2, .78), up, g, .03, rot=(0, 0, sx * .12 if sx == arm_side else 0))
    return g

def blood_center(rt):
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3, 3, 2.7
    rr = random.Random(1752)
    uv_box(box('floor', (9, 6, .04), (0, 0, -.02), mat('BL_Floor', 0xffffff, 0, .4, tex=_tex('bl_floor.jpg', (512, 512), tile_tex((206, 214, 216), (180, 188, 190), 4)), coat=.4), rt), 1.4)
    box('ceiling', (9, 6, .04), (0, 0, H + .02), mat('BL_Ceil', 0xf4f4f2, 0, .9), rt)
    wm = mat('BL_Wall', 0xf6f0ee, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), [(1.0, 3.5, .9, 2.2)]), ('w_right', (X1, Y0), (X1, Y1), [(1.8, 2.8, 0, 2.2)]), ('w_front', (X0, Y0), (X1, Y0), [(.4, 3.4, .9, 2.3)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('wain', (9, .02, .9), (0, Y1 - .07, .45), mat('BL_Wain', 0xe85a6a, 0, .5), rt)
    box('win_l', (.02, 2.5, 1.3), (X0, -.75, 1.55), mat('BL_Win', 0xdcecf8, 0, .03, transm=.9, alpha=.2), rt)
    box('win_f', (3.0, .02, 1.4), (-2.6, Y0, 1.6), mat('BL_Win', 0xdcecf8, 0, .03, transm=.9, alpha=.2), rt)
    # donor chairs with stands, mixers and bags
    bags = []; mixers = []
    red = mat('BL_Blood', 0x8a0a14, 0, .25, coat=.8)
    bagm = mat('BL_Bag', 0xf4f0f0, 0, .1, alpha=.35, transm=.5)
    tube = mat('BL_Tube', 0xa01020, 0, .3)
    for k in range(4):
        x = -3.4 + k * 1.55; y = 1.6
        donor_chair(f'chair{k}', rt, (x, y, 0), 0, -1)
        mx = node(f'mixer{k}', rt, (x - .75, y - .55, 0))
        rbox(f'mx{k}_body', (.28, .32, .2), (0, 0, .1), mat('BL_Mixer', 0xe8ecee, 0, .4), mx, .02)
        rck = node(f'mx{k}_rock', mx, (0, 0, .22))
        box(f'mx{k}_tray', (.26, .3, .02), (0, 0, 0), M_satin(), rck)
        bg = node(f'bag{k}', rck, (0, 0, .02))
        rbox(f'bag{k}_skin', (.16, .2, .035), (0, 0, .02), bagm, bg, .012)
        fill = node(f'bag{k}_fill', bg, (0, -.1, .02))
        box(f'bag{k}_blood', (.14, .18, .028), (0, .09, 0), red, fill)
        fill.scale = (1, .25, 1); bags.append(fill); mixers.append(rck)
        stick(f'tube{k}', (x - .75, y - .55, .3), (x - .42, y - .5, .82), .004, tube, rt, 4)
        st = (x + .5, y - .1)
        stick(f'stand{k}', (st[0], st[1], .05), (st[0], st[1], 1.8), .012, M_chrome(), rt, 6)
        for a in range(5): stick(f'stand{k}_leg{a}', (st[0], st[1], .06), (st[0] + .25 * math.cos(a * 1.257), st[1] + .25 * math.sin(a * 1.257), .02), .01, M_chrome(), rt, 4)
        stick(f'stand{k}_hook', (st[0] - .12, st[1], 1.8), (st[0] + .12, st[1], 1.8), .006, M_chrome(), rt, 4)
        rbox(f'saline{k}', (.1, .03, .18), (st[0] - .1, st[1], 1.66), mat('BL_Saline', 0xeef4f8, 0, .1, alpha=.45), rt, .01)
        rbox(f'pillow{k}', (.3, .5, .08), (x - .42, y - .25, .84), mat('BL_Pillow', 0xffffff, 0, .7), rt, .03)
        cyl(f'ball{k}', .035, .07, (x - .42, y - .4, .88), mat('BL_Ball', 0xe04060, 0, .5), rt, 12)
    for k in range(3): box(f'curtain{k}', (.02, 1.1, 1.8), (-2.62 + k * 1.55, 1.9, 1.0), mat('BL_Curt', 0xf0d8d8, 0, .8, ntex='fabric_gray_nrm.jpg'), rt)
    # reception and screening
    box('rec_desk', (2.0, .6, 1.05), (2.8, -1.8, .525), mat('BL_Rec', 0xf4f4f2, 0, .4), rt)
    box('rec_top', (2.05, .65, .04), (2.8, -1.8, 1.07), mat('BL_Red', 0xd82a3a, 0, .4, coat=.5), rt)
    sign('rec_sign', ['접수'], .5, .2, (2.8, -2.11, .8), (216, 42, 58), (255, 255, 255), rt, res=(250, 100), emit=0)
    rbox('rec_mon', (.45, .03, .3), (2.4, -1.65, 1.3), M_blackgloss(), rt, .01)
    rbox('kiosk', (.45, .35, 1.4), (1.3, -2.4, .7), mat('BL_Kiosk', 0xe8e8e8, .3, .4), rt, .03)
    box('kiosk_scr', (.36, .02, .5), (1.3, -2.58, 1.1), glow('BL_Kscr', 0xb8d8f8, 2.5), rt)
    box('booth_wall', (1.6, .06, 1.8), (-1.6, -1.3, .9), mat('BL_Booth', 0xe0e8ec, 0, .5), rt)
    box('booth_desk', (1.0, .5, .75), (-1.6, -1.8, .375), mat('BL_Rec', 0xf4f4f2, 0, .4), rt)
    rbox('bp_cuff', (.25, .3, .14), (-1.4, -1.8, .82), mat('BL_BP', 0x3a6ab0, 0, .4), rt, .03)
    for sx in (-1, 1): cyl(f'booth_stool{sx}', .2, .45, (-1.6 + sx * .45, -2.25 + (sx + 1) * .5, 0), mat('BL_Stool', 0x3a3a3e, .3, .5), rt, 16)
    # snack corner
    rbox('fridge', (.7, .6, 1.7), (-4.0, -2.5, .85), mat('BL_Fridge', 0xe8eaec, .4, .3), rt, .03)
    box('fridge_glass', (.6, .02, 1.4), (-4.0, -2.81, .95), mat('BL_FGlass', 0xdcecf4, 0, .05, alpha=.3), rt)
    for lv in range(4):
        for q in range(4): box(f'juice{lv}{q}', (.08, .05, .13), (-4.24 + q * .16, -2.6, .38 + lv * .33), mat(f'BL_Juice{q % 3}', (0xf0a020, 0x4ab04a, 0xe04050)[q % 3], 0, .5), rt)
    box('snack_table', (1.0, .5, .75), (-2.9, -2.5, .375), M_walnut(), rt)
    cyl('cookie_basket', .22, .12, (-2.9, -2.5, .75), mat('BL_Basket', 0xb08a50, 0, .8), rt, 20)
    for q in range(10): box(f'cookie{q}', (.06, .04, .02), (-2.9 + rr.uniform(-.15, .15), -2.5 + rr.uniform(-.15, .15), .87 + rr.uniform(0, .03)), mat('BL_Cookie', 0xd8a050, 0, .7), rt, rot=(0, 0, rr.uniform(0, 3)))
    # sofa
    so = node('sofa', rt, (4.0, .3, 0), (0, 0, -PI / 2))
    rbox('so_seat', (1.8, .6, .42), (0, 0, .21), mat('BL_Sofa', 0xd84a5a, 0, .6, ntex='fabric_gray_nrm.jpg'), so, .06)
    rbox('so_back', (1.8, .2, .5), (0, .3, .6), mat('BL_Sofa', 0xd84a5a, 0, .6, ntex='fabric_gray_nrm.jpg'), so, .06)
    # posters and TV
    plane_uv('poster1', .9, 1.2, (.4, Y1 - .07, 1.6), mat('BL_Poster', 0xffffff, 0, .5, tex=_tex('bl_poster.jpg', (450, 600), poster_fn)), rt)
    sign('center_sign', ['KURO 헌혈의집'], 2.4, .35, (-2.0, Y1 - .07, 2.35), (216, 42, 58), (255, 255, 255), rt, res=(960, 140), emit=.3)
    box('tv_bez', (1.3, .06, .76), (X1 - .07, .3, 1.9), M_blackgloss(), rt, rot=(0, 0, PI / 2))
    tvs = [plane_uv(f'tv{k}', 1.22, .68, (X1 - .105, .3, 1.9), mat(f'BL_TV{k}', 0xffffff, 0, .3, tex=_tex(f'bl_tv{k}.jpg', (640, 360), tv_fn(k)), emit=0xffffff, emit_s=1.3, emit_tex=True), rt, rot=(0, 0, -PI / 2)) for k in range(2)]
    lights = node('lights', rt)
    for x in (-3, 0, 3):
        for y in (-1.5, 1.5): box(f'cl{x}{y}', (.6, .6, .02), (x, y, H - .02), glow('BL_Panel', 0xfbfbff, 9), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, f in enumerate(bags):
        clip(f, 'bag', 'scale', [(0, (1, .25, 1)), (D_, (1, .95 - k * .08, 1))], linear=True)
    for k, m in enumerate(mixers):
        clip(m, 'shaker', 'rotation_euler', [(t, (.12 * math.sin(t * 2 * PI / 1.0 + k), 0, 0)) for t in [i / 10 for i in range(41)]])
    clip(tvs[0], 'tv', 'scale', [(0, (1, 1, 1)), (2.0, (1, 1, 1)), (2.05, OFF), (D_, OFF2)])
    tvs[1].scale = OFF
    clip(tvs[1], 'tv', 'scale', [(0, OFF), (2.0, OFF), (2.05, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

for f in (guard_post, blood_center): f.keep_origin = True
ASSETS = {'ka_set_guard_post': guard_post, 'ka_set_blood_center': blood_center}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
