"""Sets: an exam hall on test day and a villa's ground-floor piloti car park.
ka_set_exam_hall: KURO고등학교 시험실 (9 x 7 m classroom on exam day): 28 single desks in rows with seat-number
  stickers, test booklets, answer sheets and pencil cases, a supervisor desk with a box of sheets, a wall clock, a
  blackboard with the period timetable and notices, curtained windows and a wall speaker.  Clips: 'illuminate',
  'clock' (the minute hand moves), 'pages' (a booklet page turns), 'curtain' (a curtain stirs).
ka_set_piloti_parking: KURO빌라 필로티 주차장 (12 x 8 m under a four-storey villa): columns, a low ceiling with pipes
  and a motion-sensor lamp, parked cars, a delivery scooter, recycling bins, a mailbox bank, the glass entrance door
  with a keypad, CCTV, wall-mounted gas meters and a floor drain.  Clips: 'illuminate', 'sensor' (the sensor lamp
  clicks on), 'door' (the entrance door swings open), 'flicker' (a tube light flickers).
All names fictional.  run: python3 a_set_examhall_piloti.py [name ...]"""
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

def board_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(30, 66, 52))
    f = ImageFont.truetype(FK, 44); fb = ImageFont.truetype(FK, 64)
    d.text((40, 40), '제3시험실', font=fb, fill=(250, 250, 240))
    for i, t in enumerate(('1교시  국어  08:40 ~ 10:00', '2교시  수학  10:30 ~ 12:10', '3교시  영어  13:10 ~ 14:20', '4교시  탐구  14:50 ~ 16:32')):
        d.text((60, 130 + i * 58), t, font=f, fill=(250, 250, 240))
    d.text((W - 60, 130), '휴대전화 제출', font=f, fill=(255, 230, 120), anchor='ra')
    d.text((W - 60, 188), '시계는 아날로그만', font=f, fill=(255, 230, 120), anchor='ra')
    d.text((W - 60, 246), '수험표 · 신분증 확인', font=f, fill=(255, 230, 120), anchor='ra')
    d.text((W / 2, H_ - 34), '여러분의 노력을 응원합니다', font=f, fill=(255, 200, 200), anchor='mm')

def sheet_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 248, 240))
    d.rectangle([0, 0, W, 40], fill=(220, 120, 140))
    for c in range(4):
        for r in range(20):
            x = 30 + c * 60; y = 60 + r * 22
            for k in range(5): d.ellipse([x + k * 9, y, x + k * 9 + 7, y + 12], outline=(220, 120, 140))
    for c in range(4):
        for r in range(20):
            if (c * 7 + r * 3) % 5 < 4 and r < 14: d.ellipse([30 + c * 60 + ((c + r) % 5) * 9, 60 + r * 22, 37 + c * 60 + ((c + r) % 5) * 9, 72 + r * 22], fill=(20, 20, 20))

def book_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(248, 246, 238))
    d.text((W / 2, 40), '국어 영역', font=ImageFont.truetype(FK, 34), fill=(20, 20, 20), anchor='mm')
    for y in range(90, H_ - 20, 18): d.line([(20, y), (W / 2 - 15, y)], fill=(120, 120, 120), width=2); d.line([(W / 2 + 15, y), (W - 20, y)], fill=(120, 120, 120), width=2)

def exam_hall(rt):
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3.5, 3.5, 3.0
    rr = random.Random(198)
    uv_box(box('floor', (9, 7, .04), (0, 0, -.02), mat('EX_Floor', 0xffffff, 0, .5, tex='wood_pine_col.jpg', coat=.4), rt), 1.2)
    box('ceiling', (9, 7, .04), (0, 0, H + .02), mat('EX_Ceil', 0xf4f4f0, 0, .9), rt)
    wm = mat('EX_Wall', 0xf0ece0, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), [(.6, 1.6, 0, 2.1), (5.6, 6.6, 0, 2.1)]), ('w_right', (X1, Y0), (X1, Y1), [(.6, 2.6, .9, 2.5), (3.0, 5.0, .9, 2.5), (5.2, 6.8, .9, 2.5)]), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    box('wain', (9, .02, .9), (0, Y0 + .08, .45), mat('EX_Wain', 0xc8a878, 0, .6), rt)
    box('outside', (.02, 10, 4), (X1 + 4, 0, 1.8), glow('EX_Sky', 0xe8f0f8, 2.0), rt)
    # blackboard on front (y = Y1?) -> students face +y
    box('bb_frame', (4.4, .06, 1.4), (0, Y1 - .1, 1.6), mat('EX_BBFrame', 0x8a6a3a, 0, .6), rt)
    plane_uv('bb', 4.3, 1.3, (0, Y1 - .135, 1.6), mat('EX_BB', 0xffffff, 0, .8, tex=_tex('ex_board2.jpg', (1400, 420), board_fn)), rt)
    # wall clock
    ck = node('clock', rt, (-2.9, Y1 - .09, 2.4))
    cyl('ck_body', .2, .05, (0, 0, 0), mat('EX_Clock', 0xf8f8f4, 0, .4), ck, 32, rot=(PI / 2, 0, 0))
    torus('ck_rim', .2, .015, (0, -.03, 0), M_blackmatte(), ck, 32, 6, rot=(PI / 2, 0, 0))
    for k in range(12): box(f'ck_t{k}', (.008, .005, .03), (.17 * math.sin(k * PI / 6), -.055, .17 * math.cos(k * PI / 6)), M_blackmatte(), ck, rot=(0, k * PI / 6, 0))
    hh = node('ck_hour', ck, (0, -.06, 0), (0, 2.6, 0)); box('ck_hh', (.012, .004, .1), (0, 0, .045), M_blackmatte(), hh)
    mh = node('ck_min', ck, (0, -.065, 0), (0, 1.2, 0)); box('ck_mh', (.008, .004, .15), (0, 0, .07), M_blackmatte(), mh)
    box('speaker', (.35, .15, .25), (2.9, Y1 - .1, 2.6), mat('EX_Spk', 0xe8e4dc, 0, .5), rt)
    # desks
    sheet_m = mat('EX_Sheet', 0xffffff, 0, .7, tex=_tex('ex_sheet.jpg', (300, 500), sheet_fn))
    book_m = mat('EX_Book', 0xffffff, 0, .7, tex=_tex('ex_book.jpg', (500, 360), book_fn))
    desk_m = mat('EX_Desk', 0xc89a60, 0, .5, coat=.3)
    page = None
    n = 0
    for r_ in range(4):
        for c in range(7):
            x = -3.3 + c * 1.1; y = -2.4 + r_ * 1.1; n += 1
            dg = node(f'desk{r_}{c}', rt, (x, y, 0))
            box(f'd{n}_top', (.65, .48, .03), (0, 0, .74), desk_m, dg)
            for sx in (-1, 1):
                stick(f'd{n}_l{sx}', (sx * .28, -.18, 0), (sx * .28, -.18, .73), .015, mat('EX_Steel', 0x5a6a7a, .5, .4), dg, 6)
                stick(f'd{n}_r{sx}', (sx * .28, .18, 0), (sx * .28, .18, .73), .015, mat('EX_Steel', 0x5a6a7a, .5, .4), dg, 6)
            box(f'd{n}_tray', (.6, .4, .1), (0, 0, .62), mat('EX_Steel', 0x5a6a7a, .5, .4), dg)
            sign(f'd{n}_no', [f'{n:02d}'], .1, .05, (.25, -.2, .757), (250, 250, 250), (20, 20, 20), dg, res=(100, 50), emit=0, rot=(-PI / 2, 0, 0))
            box(f'd{n}_sheet', (.2, .3, .002), (.17, .02, .757), sheet_m, dg, rot=(0, 0, rr.uniform(-.1, .1)))
            box(f'd{n}_book', (.3, .22, .008), (-.12, .02, .76), book_m, dg, rot=(0, 0, rr.uniform(-.08, .08)))
            if r_ == 1 and c == 3:
                page = node('page', dg, (-.12, .02, .766))
                box('page_p', (.15, .22, .002), (.075, 0, 0), book_m, page)
            cyl(f'd{n}_pen', .004, .14, (.0, -.14, .76), mat('EX_Pen', 0x1a1a1a, 0, .4), dg, 6, rot=(0, PI / 2, rr.uniform(-.3, .3)))
            if rr.random() < .6: rbox(f'd{n}_case', (.18, .06, .05), (-.2, -.17, .78), mat(f'EX_Case{n % 4}', (0x3a5a8a, 0xe8a0b0, 0x2a2a2a, 0x8ac0a0)[n % 4], 0, .6), dg, .02)
            cg = node(f'chair{r_}{c}', rt, (x, y - .45, 0))
            box(f'c{n}_seat', (.4, .38, .03), (0, 0, .44), desk_m, cg)
            box(f'c{n}_back', (.38, .02, .25), (0, -.2, .7), desk_m, cg)
            for sx in (-1, 1):
                for sy in (-1, 1): stick(f'c{n}_l{sx}{sy}', (sx * .17, sy * .16, 0), (sx * .17, sy * .16, .43), .012, mat('EX_Steel', 0x5a6a7a, .5, .4), cg, 6)
                stick(f'c{n}_b{sx}', (sx * .17, -.18, .44), (sx * .17, -.2, .82), .012, mat('EX_Steel', 0x5a6a7a, .5, .4), cg, 6)
    # supervisor desk
    rbox('sup_desk', (1.2, .6, .75), (2.6, Y1 - 1.0, .375), M_walnut(), rt, .02)
    box('sup_box', (.4, .3, .15), (2.4, Y1 - 1.0, .83), mat('EX_Box', 0xd8c090, 0, .7), rt)
    for k in range(5): box(f'sup_stack{k}', (.22, .3, .004), (2.9, Y1 - 1.0, .755 + k * .005), sheet_m, rt)
    cyl('sup_bottle', .035, .2, (2.1, Y1 - .85, .75), mat('EX_Bottle', 0x9ad0f0, 0, .05, alpha=.5), rt, 12)
    # curtains
    cur = node('curtain', rt, (X1 - .1, 1.5, 2.6))
    for k in range(6): box(f'cur{k}', (.03, .3, 1.8), (-(k % 2) * .03, -.75 + k * .3, -.9), mat('EX_Curtain', 0xe8e4c8, 0, .8), cur)
    stick('cur_rod', (X1 - .1, -3, 2.62), (X1 - .1, 3, 2.62), .012, M_satin(), rt, 6)
    lights = node('lights', rt)
    for x in (-2.2, 0, 2.2):
        for y in (-1.8, 1.2): box(f'cl{x}{y}', (1.3, .25, .03), (x, y, H - .03), glow('EX_Panel', 0xf6faff, 11), lights)
    lights.scale = OFF
    D_ = 5.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(mh, 'clock', 'rotation_euler', [(0, (0, 1.2, 0)), (D_, (0, 1.2 + PI / 3, 0))], linear=True)
    clip(hh, 'clock', 'rotation_euler', [(0, (0, 2.6, 0)), (D_, (0, 2.6 + PI / 36, 0))], linear=True)
    clip(page, 'pages', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (2.0, (0, -PI, 0)), (D_, (0, -PI, 0))])
    clip(cur, 'curtain', 'rotation_euler', [(i / 10, (0, .04 * math.sin(i / 10 * 2.2), 0)) for i in range(51)])
    return rt

def car(name, parent, loc, rz, col):
    g = node(name, parent, loc, (0, 0, rz))
    rbox(f'{name}_body', (4.3, 1.8, .75), (0, 0, .58), mat(f'PP_Car_{name}', col, .5, .25, coat=1), g, .18)
    rbox(f'{name}_cab', (2.3, 1.62, .55), (-.2, 0, 1.2), mat('PP_CarGlass', 0x18202a, .3, .05, coat=1), g, .15)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'{name}_w{sx}{sy}', .32, .22, (sx * 1.35, sy * .8, .32), M_blackmatte(), g, 16, rot=(PI / 2, 0, 0))
        box(f'{name}_hl{sx}', (.04, .3, .1), (2.16, sx * .6, .7), mat('PP_HL', 0xf8f8f4, .2, .1), g)
    box(f'{name}_plate', (.02, .5, .12), (2.17, 0, .45), mat('PP_Plate', 0xf4f4f0, 0, .4), g)
    return g

def piloti_parking(rt):
    X0, X1, Y0, Y1, H = -6, 6, -4, 4, 2.6
    rr = random.Random(1982)
    conc = mat('PP_Conc', 0xffffff, 0, .85, tex='concrete_col.jpg', ntex='concrete_nrm.jpg')
    uv_box(box('floor', (14, 10, .04), (0, -1, -.02), mat('PP_Floor', 0xffffff, 0, .8, tex='concrete_col.jpg', ntex='concrete_nrm.jpg'), rt), 2.0)
    for q in range(4): box(f'bay{q}', (.1, 5.0, .004), (-4.5 + q * 3.0, -1.2, .002), mat('PP_White', 0xf0f0ec, 0, .6), rt)
    uv_box(box('slab', (12.4, 8.4, .35), (0, 0, H + .175), conc, rt), 2.0)
    wm = mat('PP_Wall', 0xd8d0c4, 0, .7, tex='stucco_white_col.jpg')
    uv_box(box('w_back', (12, .2, H), (0, Y1, H / 2), wm, rt), 1.5)
    uv_box(box('w_left', (.2, 8, H), (X0, 0, H / 2), wm, rt), 1.5)
    for x in (-6, -3, 0, 3, 6):
        uv_box(box(f'col{x}', (.4, .4, H), (x, Y0 + .2, H / 2), conc, rt), 1.0)
        uv_box(box(f'colb{x}', (.4, .4, H), (x, 0, H / 2), conc, rt), 1.0)
    # villa above (massing)
    uv_box(box('villa', (12.4, 8.4, 9.0), (0, 0, H + .35 + 4.5), mat('PP_Brick', 0xffffff, 0, .8, tex='brick_col.jpg' if os.path.exists(os.path.join(os.path.dirname(__file__), '..', 'tex', 'brick_col.jpg')) else 'stucco_white_col.jpg'), rt), 2.0)
    for fl in range(4):
        for q in range(4):
            box(f'vwin{fl}{q}', (1.4, .04, 1.2), (-4.5 + q * 3, Y0 - .19, H + 1.4 + fl * 2.25), mat('PP_VWin', 0x2a3440, .2, .05, coat=1), rt)
            box(f'vbal{fl}{q}', (1.6, .3, .08), (-4.5 + q * 3, Y0 - .35, H + .75 + fl * 2.25), conc, rt)
    sign('villa_name', ['KURO빌라'], 2.0, .4, (4.5, Y0 - .22, H + .6), (240, 236, 228), (60, 50, 40), rt, res=(800, 160), emit=0)
    # pipes
    for q, (y, c) in enumerate(((1.5, 0x9a9a96), (2.2, 0xd8c040), (3.0, 0x9a9a96))):
        stick(f'pipe{q}', (X0, y, H - .15), (X1, y, H - .15), .06 if q != 1 else .03, mat(f'PP_Pipe{q}', c, .3, .5), rt, 8)
    # cars
    car('car0', rt, (-3.0, -1.2, 0), PI / 2, 0xf0f0ee)
    car('car1', rt, (0, -1.2, 0), PI / 2, 0x1a1a20)
    car('car2', rt, (3.0, -1.2, 0), PI / 2, 0x6a7a8a)
    # scooter
    sc = node('scooter', rt, (4.8, 2.4, 0), (0, 0, .3))
    for sx in (-1, 1): cyl(f'sc_w{sx}', .22, .1, (sx * .6, 0, .22), M_blackmatte(), sc, 16, rot=(PI / 2, 0, 0))
    rbox('sc_body', (1.0, .4, .35), (0, 0, .5), mat('PP_Scoot', 0xd8d8d4, .2, .4), sc, .08)
    stick('sc_stem', (.6, 0, .4), (.5, 0, 1.0), .03, M_satin(), sc, 6)
    stick('sc_bar', (.5, -.3, 1.0), (.5, .3, 1.0), .015, M_satin(), sc, 6)
    rbox('sc_box', (.45, .45, .4), (-.45, 0, .9), mat('PP_DelivBox', 0xe8402a, 0, .5), sc, .03)
    # recycling + mailbox + door
    for q, (c, t) in enumerate(((0x2a8a3a, '플라스틱'), (0x2a5ad8, '종이'), (0xe8c030, '캔·병'), (0x6a6a6a, '일반'))):
        x = X0 + .6 + q * .75
        rbox(f'bin{q}', (.6, .55, .9), (x, Y1 - .45, .45), mat(f'PP_Bin{q}', c, 0, .5), rt, .04)
        sign(f'bin{q}_t', [t], .45, .15, (x, Y1 - .73, .7), (250, 250, 250), (20, 20, 20), rt, res=(270, 90), emit=0)
    for q in range(10):
        box(f'mail{q}', (.3, .05, .2), (X0 + .13, -1.6 + (q % 5) * .32, 1.0 + (q // 5) * .24), mat('PP_Mail', 0xc8ccd0, .6, .4), rt, rot=(0, 0, PI / 2))
        sign(f'mail{q}_n', [f'{(q // 5 + 1) * 100 + q % 5 + 1}'], .1, .05, (X0 + .165, -1.6 + (q % 5) * .32, 1.06 + (q // 5) * .24), (240, 240, 240), (20, 20, 20), rt, res=(100, 50), emit=0, rot=(0, 0, PI / 2))
    box('door_frame', (1.2, .15, 2.3), (1.2, Y1 - .05, 1.15), M_satin(), rt)
    dr = node('door', rt, (.65, Y1 - .12, 0))
    box('door_glass', (1.05, .03, 2.15), (.525, 0, 1.08), mat('PP_Glass', 0xd8eef8, 0, .03, alpha=.2), dr)
    stick('door_handle', (.95, -.04, .9), (.95, -.04, 1.3), .015, M_chrome(), dr, 6)
    box('stair_glow', (1.0, .02, 2.0), (1.2, Y1 + .8, 1.0), glow('PP_Stair', 0xfff0d8, 1.2), rt)
    rbox('keypad', (.12, .04, .2), (2.0, Y1 - .13, 1.3), mat('PP_Key', 0x1a1a1a, .3, .3), rt, .01)
    box('keypad_scr', (.08, .005, .05), (2.0, Y1 - .155, 1.36), glow('PP_KeyScr', 0x3ab0ff, 4), rt)
    box('gas_meters', (.8, .15, .5), (-1.2, Y1 - .15, 1.6), mat('PP_Gas', 0xd8d4c8, .3, .5), rt)
    for q in range(4): cyl(f'gas{q}', .05, .05, (-1.5 + q * .2, Y1 - .25, 1.6), M_blackgloss(), rt, 12, rot=(PI / 2, 0, 0))
    sphere('cctv', .1, (X1 - .5, Y1 - .5, H - .1), M_blackgloss(), rt, 12, 8)
    box('drain', (.4, .4, .004), (0, 2.0, .003), mat('PP_Drain', 0x3a3a3a, .5, .5), rt)
    lights = node('lights', rt)
    tubes = []
    for q, x in enumerate((-3, 0, 3)):
        box(f'tube_h{q}', (1.3, .12, .06), (x, 1.0, H - .05), mat('PP_TubeH', 0xd8d8d4, .2, .5), rt)
        t = node(f'tube{q}', lights, (x, 1.0, H - .09)); box(f'tube{q}_g', (1.2, .06, .02), (0, 0, 0), glow('PP_Tube2', 0xf0f8ff, 30), t); tubes.append(t)
    sens = node('sensor', rt, (1.2, Y1 - .5, H - .05))
    cyl('sens_body', .15, .08, (0, 0, -.04), mat('PP_Sens', 0xf4f4f0, 0, .4), rt, 16) if False else cyl('sens_body', .15, .08, (1.2, Y1 - .5, H - .08), mat('PP_Sens', 0xf4f4f0, 0, .4), rt, 16)
    cyl('sens_g', .13, .01, (0, 0, -.04), glow('PP_SensG2', 0xffe8c0, 90), sens, 16)
    sens.scale = OFF
    lights.scale = OFF
    D_ = 5.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(sens, 'sensor', 'scale', [(0, OFF), (1.0, OFF), (1.03, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(dr, 'door', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (2.0, (0, 0, -1.3)), (3.5, (0, 0, -1.3)), (4.5, (0, 0, 0)), (D_, (0, 0, 0))])
    ks = [(0, (1, 1, 1))]; t = .5; on = True
    while t < D_ - .1:
        ks += [(t, (1, 1, 1) if on else OFF), (t + .01, OFF if on else (1, 1, 1))]; on = not on; t += rr.choice((.06, .12, .3, .7))
    ks.append((D_, (1, 1, 1) if on else OFF2))
    clip(tubes[2], 'flicker', 'scale', ks)
    return rt

for f in (exam_hall, piloti_parking): f.keep_origin = True
ASSETS = {'ka_set_exam_hall': exam_hall, 'ka_set_piloti_parking': piloti_parking}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
