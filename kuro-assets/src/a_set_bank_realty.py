"""Walk-in sets: bank branch and neighbourhood real-estate office.
ka_set_bank: bank branch hall (about 12 x 9 m): a long teller counter with five windows, glass partitions, number displays,
  monitors, card readers and pens on chains; a queue-ticket machine; waiting chairs; a consultation desk; an ATM corner with
  three ATMs; a VIP room door; brochure stand; a fictional bank logo wall; and a security camera.  Clips: 'call' (number
  displays change and blink), 'illuminate'.
ka_set_realty: small real-estate agency (about 6 x 5 m): a glass storefront covered in listing sheets, a desk with two
  monitors, a meeting table with chairs and a floor-plan sheet, a wall map of a fictional district, file cabinets, a water
  purifier, a calendar, a sofa and potted plants.  Clips: 'illuminate', 'open' (glass door opens).
All names fictional (KURO).  run: python3 a_set_bank_realty.py [name ...]"""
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
def M_white(): return mat('BR_White', 0xf2f2ee, 0, .4)
def M_glass(): return mat('BR_Glass', 0xe0ecf0, 0, .03, transm=.9, alpha=.22)

def office_chair(name, parent, loc, rz, col=0x2a2a2e):
    g = node(name, parent, loc, (0, 0, rz))
    cm = mat(f'BR_Chair{col:06x}', col, 0, .45)
    rbox(f'{name}_seat', (.48, .46, .08), (0, 0, .47), cm, g, .03)
    rbox(f'{name}_back', (.46, .06, .55), (0, .22, .82), cm, g, .03, rot=(-.1, 0, 0))
    cyl(f'{name}_post', .025, .38, (0, 0, .06), M_chrome(), g, 10)
    for k in range(5):
        a = k * 2 * PI / 5; stick(f'{name}_leg{k}', (0, 0, .07), (math.cos(a) * .28, math.sin(a) * .28, .04), .012, M_chrome(), g, 6)
    return g

def number_tex(n, col):
    return lambda im, d: (d.rectangle([0, 0, 240, 100], fill=(8, 8, 10)), d.text((120, 50), f'{n:04d}', font=ImageFont.truetype(FB, 70), fill=col, anchor='mm'))

def bank(rt):
    X0, X1, Y0, Y1, H = -6, 6, -4.5, 4.5, 3.2
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('BR_Floor', 0xe8e4dc, 0, .2, tex='tile_white_col.jpg', coat=.7), rt), 1.2)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('BR_Ceil', 0xf4f4f0, 0, .9), rt)
    wm = mat('BR_Wall', 0xeef0ee, 0, .7)
    wall('w_back', (X0, Y1), (X1, Y1), rt, [(9.6, 10.6, 0, 2.2)], z1=H, m=wm, t=.15)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.15)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.15)
    box('w_front_low', (X1 - X0, .12, .3), (0, Y0, .15), wm, rt)
    window_wall(rt, X0 + .06, X1 - .06, Y0, .32, H - .1, 6, 'win')
    plane_uv('outside', 16, 5, (0, Y0 - 4, 2), mat('BR_Out', 0xffffff, 0, 1, tex='concrete_col.jpg', emit_tex=True, emit=0xffffff, emit_s=.8), rt, rot=(0, 0, PI))
    # logo wall above the counter
    box('logo_band', (10, .04, .8), (0, Y1 - .09, 2.65), mat('BR_Brand', 0x1a5aa8, 0, .4), rt)
    plane_uv('logo', 4.0, .6, (-2.0, Y1 - .115, 2.65), mat('BR_Logo', 0xffffff, 0, .4, tex=_tex('br_logo.jpg', (1000, 150), sign_tex('KURO 은행', (26, 90, 168), (255, 255, 255), (1000, 150), 100)), emit_tex=True, emit=0xffffff, emit_s=1.2), rt)
    # teller counter along the back
    cy = Y1 - 1.8
    rbox('counter_front', (9.0, .5, 1.05), (-.5, cy, .525), mat('BR_Counter', 0xffffff, 0, .45, tex='wood_pine_col.jpg'), rt, .01)
    rbox('counter_top', (9.1, .7, .05), (-.5, cy + .05, 1.075), mat('BR_Top', 0xe8e6e0, 0, .2, coat=.7), rt, .01)
    rbox('staff_desk', (9.0, .7, .05), (-.5, cy + .8, .74), M_white(), rt, .01)
    disps = []
    for k in range(5):
        x = -4.2 + k * 1.85
        if k < 4: box(f'partition{k}', (.02, .7, .9), (x + .925, cy + .05, 1.55), M_glass(), rt)
        box(f'teller_glass{k}', (1.6, .02, .55), (x, cy - .05, 1.65), M_glass(), rt)
        rbox(f'num_box{k}', (.32, .08, .14), (x, cy - .02, 2.1), M_blackmatte(), rt, .01)
        dn = []
        for j, n in enumerate((101 + k * 7, 102 + k * 7)):
            d_ = node(f'num{k}_{j}', rt)
            plane_uv(f'num_scr{k}_{j}', .28, .11, (x, cy - .065 - j * .001, 2.1), mat(f'BR_Num{k}_{j}', 0xffffff, 0, .2, tex=_tex(f'br_num{k}_{j}.jpg', (240, 100), number_tex(n, (255, 60, 40))), emit_tex=True, emit=0xffffff, emit_s=2.5), d_)
            dn.append(d_)
        disps.append(dn)
        rbox(f'teller_mon{k}', (.5, .05, .32), (x - .3, cy + .6, 1.0), M_blackgloss(), rt, .01, rot=(0, 0, .2))
        rbox(f'card_reader{k}', (.1, .16, .05), (x + .4, cy - .2, 1.12), M_blackmatte(), rt, .01)
        stick(f'pen_chain{k}', (x - .5, cy - .2, 1.1), (x - .45, cy - .3, 1.11), .004, M_chrome(), rt, 4)
        rbox(f'pen{k}', (.012, .13, .012), (x - .45, cy - .36, 1.11), M_blackmatte(), rt, .004)
        plane_uv(f'window_no{k}', .3, .12, (x + .55, cy - .27, 1.45), mat(f'BR_WinNo{k}', 0xffffff, 0, .3, tex=_tex(f'br_win{k}.jpg', (300, 120), sign_tex(f'{k + 1}번 창구', (26, 90, 168), (255, 255, 255), (300, 120), 50))), rt)
        office_chair(f'teller_chair{k}', rt, (x, cy + 1.3, 0), 0)
        office_chair(f'cust_chair{k}', rt, (x, cy - .7, 0), PI, 0x1a5aa8)
    # ticket machine + waiting chairs
    tm = node('ticket_machine', rt, (X1 - 1.0, -1.0, 0))
    rbox('tm_body', (.45, .4, 1.3), (0, 0, .65), M_white(), tm, .03)
    plane_uv('tm_screen', .34, .26, (0, -.205, 1.05), mat('BR_TmScr', 0xffffff, 0, .2, tex=_tex('br_tm.jpg', (340, 260), lambda im, d: (d.rectangle([0, 0, 340, 260], fill=(26, 90, 168)), d.text((170, 50), '번호표', font=ImageFont.truetype(FK, 44), fill=(255, 255, 255), anchor='mm'), d.rectangle([30, 100, 310, 160], fill=(255, 255, 255)), d.text((170, 130), '예금 · 출금', font=ImageFont.truetype(FK, 34), fill=(26, 90, 168), anchor='mm'), d.rectangle([30, 180, 310, 240], fill=(255, 255, 255)), d.text((170, 210), '대출 · 상담', font=ImageFont.truetype(FK, 34), fill=(26, 90, 168), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=1.3), tm)
    for row in range(3):
        for i in range(6):
            x = -3.6 + i * .6 + (i // 3) * .6; y = -1.2 - row * .9
            g = node(f'wchair{row}_{i}', rt, (x, y, 0))
            rbox(f'wc_seat{row}_{i}', (.5, .48, .06), (0, 0, .45), mat('BR_WChair', 0x6a8ab8, 0, .5), g, .02)
            rbox(f'wc_back{row}_{i}', (.48, .05, .4), (0, .22, .7), mat('BR_WChair', 0x6a8ab8, 0, .5), g, .02, rot=(-.12, 0, 0))
            box(f'wc_beam{row}_{i}', (.5, .06, .05), (0, 0, .4), M_satin(), g)
        for sx in (-1, 1): stick(f'wc_leg{row}{sx}', (-3.6 + (sx + 1) * 1.8, -1.2 - row * .9, 0), (-3.6 + (sx + 1) * 1.8, -1.2 - row * .9, .4), .025, M_satin(), rt, 6)
    # consultation desk (left)
    rbox('consult_desk', (1.4, .7, .05), (X0 + 1.2, -2.5, .74), M_white(), rt, .01)
    box('consult_panel', (1.4, .04, .7), (X0 + 1.2, -2.83, .37), M_white(), rt)
    office_chair('consult_staff', rt, (X0 + 1.2, -2.0, 0), 0)
    for k in range(2): office_chair(f'consult_cust{k}', rt, (X0 + .9 + k * .6, -3.2, 0), PI, 0x1a5aa8)
    rbox('consult_mon', (.45, .04, .3), (X0 + 1.0, -2.3, 1.0), M_blackgloss(), rt, .01)
    # ATM corner (left back)
    for k in range(3):
        a = node(f'atm{k}', rt, (X0 + .35, 1.2 + k * .9, 0), (0, 0, -PI / 2))
        rbox(f'atm_body{k}', (.7, .6, 1.5), (0, 0, .75), mat('BR_ATM', 0x8a929a, .4, .4), a, .02)
        rbox(f'atm_hood{k}', (.7, .2, .3), (0, -.35, 1.4), mat('BR_ATM', 0x8a929a, .4, .4), a, .02)
        plane_uv(f'atm_scr{k}', .32, .24, (0, -.31, 1.15), mat('BR_AtmScr', 0xffffff, 0, .2, tex=_tex('br_atm.jpg', (320, 240), lambda im, d: (d.rectangle([0, 0, 320, 240], fill=(26, 90, 168)), d.text((160, 70), 'KURO ATM', font=ImageFont.truetype(FB, 40), fill=(255, 255, 255), anchor='mm'), d.text((160, 160), '카드를 넣어 주세요', font=ImageFont.truetype(FK, 26), fill=(255, 255, 255), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=1.4), a)
        rbox(f'atm_pad{k}', (.25, .15, .03), (0, -.36, .98), M_blackmatte(), a, .01, rot=(.5, 0, 0))
        box(f'atm_slot{k}', (.12, .02, .01), (.2, -.31, 1.0), glow('BR_Slot', 0x40e080, 3), a)
    plane_uv('atm_sign', 1.6, .3, (X0 + .085, 2.1, 2.3), mat('BR_AtmSign', 0xffffff, 0, .4, tex=_tex('br_atmsign.jpg', (800, 150), sign_tex('365 자동화기기', (26, 90, 168), (255, 255, 255), (800, 150), 70)), emit_tex=True, emit=0xffffff, emit_s=1.0), rt, rot=(0, 0, PI / 2))
    rbox('vip_door', (1.0, .06, 2.2), (X1 - 1.9, Y1 - .05, 1.1), mat('BR_VipDoor', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), rt, .01)
    plane_uv('vip_sign', .5, .14, (X1 - 1.9, Y1 - .09, 2.4), mat('BR_VipSign', 0xffffff, 0, .4, tex=_tex('br_vip.jpg', (500, 140), sign_tex('VIP ROOM', (40, 34, 26), (220, 190, 120), (500, 140), 64, FB))), rt)
    br_ = node('brochure', rt, (X1 - .4, -3.6, 0))
    rbox('brochure_stand', (.5, .3, 1.3), (0, 0, .65), M_white(), br_, .02)
    for k in range(4): plane_uv(f'brochure{k}', .18, .26, (-.255, -.08 + (k % 2) * .16, .8 + (k // 2) * .35), mat(f'BR_Broch{k}', [0x1a5aa8, 0xe8a020, 0x3ab87a, 0xd84a5a][k], 0, .4), br_, rot=(0, 0, -PI / 2))
    sphere('cctv', .07, (X0 + .2, Y0 + .2, H - .1), mat('BR_Cctv', 0x1a1a1e, .2, .1, coat=1), rt, 16, 8, (1, 1, .7))
    plant('plant', rt, (X1 - .5, Y0 + .6, 0), 1.0)
    lights = node('lights', rt)
    for i in range(4):
        for j in range(3): box(f'panel{i}{j}', (1.2, .6, .04), (-4.5 + i * 3, -3 + j * 3, H - .03), glow('BR_Panel', 0xf8faff, 6), lights)
    D_ = 4.0
    for k, (a, b) in enumerate(disps):
        t0 = .5 + k * .6
        clip(a, 'call', 'scale', [(0, (1, 1, 1)), (t0, (1, 1, 1)), (t0 + .01, OFF), (D_, OFF)])
        clip(b, 'call', 'scale', [(0, OFF), (t0, OFF), (t0 + .01, (1, 1, 1)), (t0 + .2, OFF), (t0 + .3, (1, 1, 1)), (t0 + .4, OFF), (t0 + .5, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])

# ================================================================ real estate
def listing_tex(seed):
    def f(im, d):
        r = random.Random(seed); W, H = im.size
        d.rectangle([0, 0, W, H], fill=(255, 255, 250))
        d.rectangle([0, 0, W, 50], fill=[(220, 50, 40), (30, 90, 180), (40, 140, 80)][seed % 3])
        d.text((W / 2, 25), ['매매', '전세', '월세'][seed % 3], font=ImageFont.truetype(FK, 34), fill=(255, 255, 255), anchor='mm')
        d.text((W / 2, 110), f'KURO {r.randint(1, 9)}단지', font=ImageFont.truetype(FK, 30), fill=(30, 30, 30), anchor='mm')
        d.text((W / 2, 170), f'{r.randint(18, 40)}평  {r.randint(1, 25)}층', font=ImageFont.truetype(FK, 28), fill=(60, 60, 60), anchor='mm')
        d.text((W / 2, 240), f'{r.randint(2, 15)}억 {r.randint(0, 9)}천', font=ImageFont.truetype(FK, 40), fill=(200, 30, 30), anchor='mm')
    return f

def map_tex(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(236, 240, 228)); r = random.Random(8)
    for k in range(9):
        x = r.randint(0, W); d.line([(x, 0), (x + r.randint(-200, 200), H)], fill=(255, 255, 255), width=r.choice((8, 14, 24)))
        y = r.randint(0, H); d.line([(0, y), (W, y + r.randint(-150, 150))], fill=(255, 255, 255), width=r.choice((8, 14, 24)))
    for k in range(40):
        x, y = r.randint(20, W - 80), r.randint(20, H - 60)
        d.rectangle([x, y, x + r.randint(30, 70), y + r.randint(20, 50)], fill=(200, 196, 186), outline=(150, 146, 136))
    d.ellipse([W * .6, H * .2, W * .9, H * .45], fill=(170, 210, 160))
    d.line([(0, H * .8), (W, H * .7)], fill=(150, 190, 230), width=40)
    for k in range(10):
        x, y = r.randint(40, W - 40), r.randint(40, H - 40); d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(230, 50, 40))
    d.text((30, 30), 'KURO동 지도', font=ImageFont.truetype(FK, 44), fill=(40, 40, 40))

def realty(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.5, 2.5, 2.7
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('RE_Floor', 0xffffff, 0, .4, tex='wood_pine_col.jpg', coat=.3), rt), 1.2)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('RE_Ceil', 0xf4f4f0, 0, .9), rt)
    wm = mat('RE_Wall', 0xf2ece0, 0, .8)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.12)
    box('front_low', (X1 - X0, .1, .3), (0, Y0, .15), mat('RE_Frame', 0x3a3a3e, .5, .4), rt)
    for x in (X0, -1.0, 1.0, X1): box(f'front_mull{x}', (.06, .1, H), (x, Y0, H / 2), mat('RE_Frame', 0x3a3a3e, .5, .4), rt)
    box('front_head', (X1 - X0, .1, .3), (0, Y0, H - .15), mat('RE_Frame', 0x3a3a3e, .5, .4), rt)
    for k, (a, b) in enumerate(((X0, -1.0), (1.0, X1))):
        box(f'front_glass{k}', (b - a - .06, .02, H - .6), ((a + b) / 2, Y0, H / 2), M_glass(), rt)
        for i in range(3):
            for j in range(3):
                plane_uv(f'listing{k}_{i}_{j}', .4, .3, (a + .45 + i * .55, Y0 + .02, 1.0 + j * .4), mat(f'RE_List{k}{i}{j}', 0xffffff, 0, .5, tex=_tex(f're_list{k}{i}{j}.jpg', (300, 280), listing_tex(k * 9 + i * 3 + j))), rt)
    door = node('door', rt, (-1.0, Y0, 0))
    box('door_glass', (1.9, .03, 2.3), (.97, 0, 1.15), M_glass(), door)
    stick('door_handle', (1.75, -.04, .8), (1.75, -.04, 1.4), .015, M_satin(), door, 8)
    plane_uv('front_sign', 5.6, .5, (0, Y0 - .075, H + .25), mat('RE_Sign', 0xffffff, 0, .4, tex=_tex('re_sign.jpg', (1120, 100), sign_tex('KURO 공인중개사사무소', (30, 80, 160), (255, 255, 255), (1120, 100), 70)), emit_tex=True, emit=0xffffff, emit_s=1.2), rt)
    box('front_sign_box', (5.8, .12, .55), (0, Y0 - .01, H + .25), mat('RE_SignBox', 0x1a1a1e, 0, .5), rt)
    # desk at back
    rbox('desk', (1.6, .7, .04), (-1.2, Y1 - .7, .74), mat('RE_Desk', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), rt, .01)
    for sx in (-1, 1): box(f'desk_side{sx}', (.04, .65, .72), (-1.2 + sx * .78, Y1 - .7, .36), mat('RE_Desk', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), rt)
    for k in range(2):
        rbox(f'mon{k}', (.5, .04, .32), (-1.5 + k * .55, Y1 - .45, 1.02), M_blackgloss(), rt, .01, rot=(0, 0, (k - .5) * .3))
        plane_uv(f'mon_scr{k}', .46, .28, (-1.5 + k * .55, Y1 - .426, 1.02), mat(f'RE_Mon{k}', 0xffffff, 0, .2, tex=_tex(f're_mon{k}.jpg', (460, 280), lambda im, d, k=k: (d.rectangle([0, 0, 460, 280], fill=(240, 244, 250)), d.rectangle([0, 0, 460, 30], fill=(30, 80, 160)), [d.rectangle([20 + (i % 3) * 145, 50 + (i // 3) * 110, 140 + (i % 3) * 145, 140 + (i // 3) * 110], fill=(200, 210, 230)) for i in range(6)] and None)), emit_tex=True, emit=0xffffff, emit_s=1.2), rt, rot=(0, 0, PI + (k - .5) * .3))
    office_chair('agent_chair', rt, (-1.2, Y1 - .05, 0), 0)
    rbox('desk_phone', (.22, .18, .07), (-.6, Y1 - .7, .795), M_blackgloss(), rt, .02)
    rbox('desk_stamp', (.06, .06, .08), (-.75, Y1 - .85, .8), mat('RE_Stamp', 0xb82a2a, 0, .4), rt, .01)
    # meeting table
    rbox('meet_table', (1.4, .8, .04), (1.3, .2, .74), M_white(), rt, .01)
    stick('meet_leg', (1.3, .2, 0), (1.3, .2, .73), .04, M_satin(), rt, 10)
    for k, (dx, dy, rz) in enumerate(((-.4, -.6, PI), (.4, -.6, PI), (-.4, 1.0, 0), (.4, 1.0, 0))):
        office_chair(f'meet_chair{k}', rt, (1.3 + dx, .2 + dy, 0), rz, 0x6a6a6e)
    plane_uv('floorplan', .5, .35, (1.3, .2, .765), mat('RE_Plan', 0xffffff, 0, .5, tex=_tex('re_plan.jpg', (500, 350), lambda im, d: (d.rectangle([0, 0, 500, 350], fill=(255, 255, 255)), d.rectangle([20, 20, 480, 330], outline=(30, 30, 30), width=6), d.line([(250, 20), (250, 200)], fill=(30, 30, 30), width=4), d.line([(20, 200), (480, 200)], fill=(30, 30, 30), width=4), d.line([(360, 200), (360, 330)], fill=(30, 30, 30), width=4), d.text((130, 110), '거실', font=ImageFont.truetype(FK, 30), fill=(60, 60, 60), anchor='mm'), d.text((370, 110), '방1', font=ImageFont.truetype(FK, 30), fill=(60, 60, 60), anchor='mm'), d.text((190, 265), '주방', font=ImageFont.truetype(FK, 30), fill=(60, 60, 60), anchor='mm'), d.text((420, 265), '욕실', font=ImageFont.truetype(FK, 26), fill=(60, 60, 60), anchor='mm')))), rt, rot=(-PI / 2, 0, PI))
    for k in range(2): lathe(f'paper_cup{k}', [(0, 0), (.028, 0), (.035, .09), (0, .09)], (1.0 + k * .6, .0, .76), mat('RE_Cup', 0xf4f4f0, 0, .5), rt, 14, close_top=False)
    # wall map + cabinets + purifier + calendar + sofa
    rbox('map_frame', (2.2, .04, 1.3), (1.0, Y1 - .08, 1.7), M_blackmatte(), rt, .01)
    plane_uv('map', 2.1, 1.2, (1.0, Y1 - .104, 1.7), mat('RE_Map', 0xffffff, 0, .5, tex=_tex('re_map.jpg', (1050, 600), map_tex)), rt)
    for k in range(3): rbox(f'cabinet{k}', (.45, .6, 1.3), (X0 + .3, 1.6 - k * .48, .65), mat('RE_Cab', 0xb8bcc0, .5, .4), rt, .01)
    rbox('purifier', (.32, .4, 1.1), (X1 - .3, Y1 - .4, .55), M_white(), rt, .03)
    cyl('purifier_tap', .02, .05, (X1 - .3, Y1 - .62, .85), M_satin(), rt, 8, rot=(PI / 2, 0, 0))
    plane_uv('calendar', .4, .55, (X0 + .065, -.6, 1.7), mat('RE_Cal', 0xffffff, 0, .6, tex=_tex('re_cal.jpg', (400, 550), lambda im, d: (d.rectangle([0, 0, 400, 550], fill=(255, 255, 255)), d.text((200, 60), '12', font=ImageFont.truetype(FB, 80), fill=(200, 30, 30), anchor='mm'), [d.text((40 + (i % 7) * 52, 160 + (i // 7) * 70), str(i + 1), font=ImageFont.truetype(FB, 26), fill=(40, 40, 40)) for i in range(31)] and None))), rt, rot=(0, 0, PI / 2))
    sm = mat('RE_Sofa', 0x6a5a4a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.6)
    rbox('sofa_seat', (1.6, .7, .4), (-1.4, -1.6, .2), sm, rt, .06, 3)
    rbox('sofa_back', (1.6, .2, .4), (-1.4, -1.9, .6), sm, rt, .06, 3)
    plant('plant', rt, (X1 - .4, Y0 + .5, 0), .9)
    plant('plant2', rt, (X0 + .4, Y0 + .5, 0), .8)
    lights = node('lights', rt)
    for i in range(2):
        for j in range(2): box(f'panel{i}{j}', (1.0, .5, .04), (-1.4 + i * 2.8, -1.2 + j * 2.4, H - .03), glow('RE_Panel', 0xf8faff, 6), lights)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(door, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.5, (0, 0, -1.2)), (D_, (0, 0, -1.2))])

bank.keep_origin = True
realty.keep_origin = True
ASSETS = {'ka_set_bank': bank, 'ka_set_realty': realty}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
