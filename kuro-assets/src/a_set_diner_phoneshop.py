"""Sets: a taxi drivers' diner and a mobile-phone shop.
ka_set_driver_diner: 24시 KURO 기사식당 (10 x 6 m) with a taxi bay outside: long stainless tables with pork bulgogi
  sets (rice, soup, side dishes), a self-service water station with a cup steriliser, a free coffee vending machine,
  a big rice warmer, a side-dish bar, a wall TV, a menu board and a coat rack.
  Clips: 'illuminate', 'coffee' (cup drops and fills in the vending machine), 'tv' (news channel changes),
  'steam' (soups steam).
ka_set_phone_shop: KURO 텔레콤 대리점 (8 x 6 m): white display tables with phones on security stands, a wall of cases,
  a consultation desk with a number display and ticket machine, a launch poster, a wall screen and balloons.
  Clips: 'illuminate', 'screen' (the wall screen cycles three adverts), 'ticket' (number display counts up),
  'pickup' (a phone lifts off its stand on its cable).
All names fictional (KURO).  run: python3 a_set_diner_phoneshop.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def tv_fn(k):
    def fn(im, d):
        W, H_ = im.size
        if k == 0:
            d.rectangle([0, 0, W, H_], fill=(30, 60, 120)); d.rectangle([0, H_ * .72, W, H_ * .86], fill=(200, 30, 30))
            d.text((20, H_ * .74), 'KURO 뉴스 · 도로 정체 구간 안내', font=ImageFont.truetype(FK, 34), fill=(255, 255, 255))
            d.rectangle([W * .1, H_ * .15, W * .55, H_ * .65], fill=(90, 110, 140)); d.ellipse([W * .25, H_ * .2, W * .4, H_ * .42], fill=(220, 190, 170))
        else:
            d.rectangle([0, 0, W, H_], fill=(46, 130, 60)); d.rectangle([0, 0, W, H_ * .4], fill=(70, 74, 84))
            d.rectangle([0, 0, W, 50], fill=(10, 20, 60)); d.text((20, 10), 'KURO 베어스 2 : 1 KURO 이글스  7회', font=ImageFont.truetype(FK, 28), fill=(255, 255, 255))
            d.ellipse([W * .42, H_ * .55, W * .58, H_ * .72], fill=(176, 136, 90))
    return fn

def bulbaek_set(name, parent, loc, rr):
    g = node(name, parent, loc)
    rbox(f'{name}_tray', (.42, .32, .02), (0, 0, .01), mat('DD_Tray', 0xc8ccd0, .85, .3), g, .01)
    cyl(f'{name}_rice', .05, .06, (-.12, -.08, .02), mat('DD_Bowl', 0xd8dcde, .9, .25), g, 16)
    sphere(f'{name}_rice_t', .048, (-.12, -.08, .08), mat('DD_Rice', 0xfafaf4, 0, .7), g, 12, 6, scale=(1, 1, .4))
    cyl(f'{name}_soup', .065, .06, (.12, -.08, .02), mat('DD_SoupBowl', 0x3a2a1a, 0, .4, coat=.5), g, 16)
    cyl(f'{name}_soup_l', .06, .005, (.12, -.08, .075), mat('DD_Doenjang', 0x8a5a2a, 0, .3, coat=.6), g, 16)
    rbox(f'{name}_meat_plate', (.16, .1, .015), (0, .07, .02), mat('DD_Plate', 0xf4f4f0, 0, .2, coat=.6), g, .01)
    for q in range(8): rbox(f'{name}_meat{q}', (.04, .02, .01), (rr.uniform(-.06, .06), .07 + rr.uniform(-.03, .03), .033 + q * .002), mat('DD_Bulgogi', 0x8a3a1a, 0, .4, coat=.5), g, .004, rot=(0, 0, rr.uniform(0, PI)))
    for q, c in enumerate((0xc8381a, 0x3a7a2a, 0xe8d8a0)):
        cyl(f'{name}_side{q}', .03, .02, (-.15 + q * .06, .1, .02), mat('DD_SideDish', 0xd8dcde, .9, .25), g, 12)
        sphere(f'{name}_side{q}_f', .025, (-.15 + q * .06, .1, .04), mat(f'DD_Side{q}', c, 0, .5), g, 8, 5, scale=(1, 1, .5))
    stick(f'{name}_spoon', (.17, .05, .025), (.17, .14, .025), .004, M_chrome(), g, 4)
    return g

def driver_diner(rt):
    X0, X1, Y0, Y1, H = -5, 5, -3, 3, 2.7
    rr = random.Random(51)
    uv_box(box('floor', (10, 6, .04), (0, 0, -.02), mat('DD_Floor', 0xffffff, 0, .4, tex=_tex('dd_floor.jpg', (512, 512), tile_tex((180, 150, 120), (140, 116, 92), 4)), coat=.3), rt), 1.2)
    box('ceiling', (10, 6, .04), (0, 0, H + .02), mat('DD_Ceil', 0xece8e0, 0, .9), rt)
    wm = mat('DD_Wall', 0xf0e6d4, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.6, 4.4, .9, 2.3), (5.0, 6.2, 0, 2.2), (6.8, 9.4, .9, 2.3)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('wainscot', (10, .03, 1.0), (0, Y1 - .075, .5), mat('DD_Wain', 0x8a6a40, 0, .5, tex='wood_pine_col.jpg'), rt)
    gl = mat('DD_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.2, double=True)
    box('front_glass_a', (3.8, .02, 1.4), (-2.5, Y0, 1.6), gl, rt); box('front_glass_b', (2.6, .02, 1.4), (3.1, Y0, 1.6), gl, rt)
    sign('dd_sign', ['24시 KURO 기사식당', '돼지불백 · 제육 · 김치찌개 · 주차 가능'], 6.0, .5, (0, Y0 - .07, 2.5), (220, 60, 30), (255, 255, 255), rt, res=(1800, 150), emit=.8)
    # outside: taxi bay
    uv_box(box('lot', (14, 6, .06), (0, Y0 - 3.2, -.03), mat('DD_Asphalt', 0x4a4a4a, 0, .85, ntex='concrete_nrm.jpg', nstr=1.5), rt), 2.0)
    for q in range(5): box(f'bay_line{q}', (.1, 4.5, .005), (-4.4 + q * 2.6, Y0 - 3.2, .003), mat('DD_Line', 0xf4f4f0, 0, .6), rt)
    # long tables with stainless tops and stools
    tops = mat('DD_Steel', 0xc8ccd0, .8, .3)
    stm = node('steam', rt); puffs = []
    for i, y in enumerate((-1.3, .5)):
        for j, x in enumerate((-2.8, .4)):
            box(f'tb{i}{j}_top', (2.6, .8, .04), (x, y, .74), tops, rt)
            for sx in (-1, 1):
                for sy in (-1, 1): stick(f'tb{i}{j}_leg{sx}{sy}', (x + sx * 1.2, y + sy * .32, 0), (x + sx * 1.2, y + sy * .32, .72), .02, M_satin(), rt, 6)
            for q in range(4):
                for sy in (-1, 1):
                    cyl(f'tb{i}{j}_stool{q}{sy}', .16, .03, (x - .9 + q * .6, y + sy * .62, .43), mat('DD_Stool', 0xc82a2a, 0, .4, coat=.4), rt, 18)
                    cyl(f'tb{i}{j}_stl{q}{sy}', .02, .43, (x - .9 + q * .6, y + sy * .62, 0), M_satin(), rt, 8)
            for q in range(3):
                sy = -1 if q % 2 else 1
                bulbaek_set(f'set{i}{j}{q}', rt, (x - .8 + q * .8, y + sy * .2, .76), rr)
                p0 = (x - .8 + q * .8 + .12, y + sy * .2 - .08, .85)
                for s in range(3):
                    p_ = node(f'stm{i}{j}{q}{s}', stm, p0); sphere(f'stm{i}{j}{q}{s}_s', .025, (0, 0, 0), mat('DD_Steam', 0xf4f8fa, 0, 1, alpha=.15), p_, 8, 6); puffs.append(p_)
            cyl(f'tb{i}{j}_napkin', .05, .12, (x + 1.0, y, .76), mat('DD_Napkin', 0xf4f4f0, 0, .7), rt, 14)
            rbox(f'tb{i}{j}_spoonbox', (.2, .1, .1), (x - 1.05, y, .81), mat('DD_SpoonBox', 0xc8ccd0, .8, .3), rt, .01)
    # self-service water station and cup steriliser
    box('ws_cab', (1.2, .5, .9), (X1 - .7, 1.8, .45), mat('DD_WSCab', 0xe8e4dc, 0, .5), rt)
    box('steriliser', (.6, .4, .6), (X1 - .9, 1.8, 1.2), mat('DD_Steril', 0xf4f4f0, .1, .3), rt)
    box('steril_glass', (.02, .34, .45), (X1 - 1.21, 1.8, 1.2), mat('DD_StGlass', 0x8a40c8, 0, .05, alpha=.5, emit=0x8a40ff, emit_s=1.5), rt)
    for q in range(8): cyl(f'steril_cup{q}', .035, .09, (X1 - 1.05 + (q % 2) * .1, 1.65 + (q // 2) * .1, 1.0 + (q % 3) * .0), tops, rt, 12)
    cyl('water_jug', .1, .3, (X1 - .35, 1.8, .9), mat('DD_Jug', 0xd8ecf8, 0, .05, transm=.6, alpha=.5), rt, 16)
    sign('ws_label', ['물 · 셀프'], .5, .14, (X1 - .07, 1.8, 1.65), (40, 90, 160), (255, 255, 255), rt, rot=(0, 0, -PI / 2), res=(350, 100), emit=0)
    # free coffee vending machine
    vm = node('coffee_vm', rt, (X1 - .55, .3, 0), (0, 0, -PI / 2))
    rbox('cvm_body', (.75, .6, 1.75), (0, 0, .875), mat('DD_CVM', 0xd8b048, .3, .4, coat=.5), vm, .03)
    box('cvm_panel', (.6, .02, .7), (0, -.31, 1.2), mat('DD_CVMPanel', 0x6a3a20, 0, .4, coat=.6), vm)
    sign('cvm_label', ['무료 커피 · 기사님 환영'], .58, .14, (0, -.322, 1.62), (110, 60, 30), (255, 230, 170), vm, res=(580, 140), emit=.4)
    for q in range(3): box(f'cvm_btn{q}', (.1, .02, .05), (-.18 + q * .18, -.322, 1.0), glow('DD_Btn', 0xffe080, 5), vm)
    box('cvm_bay', (.22, .1, .26), (0, -.29, .6), M_blackmatte(), vm)
    vcup = node('cvm_cup', vm, (0, -.29, .48))
    cyl('cvm_cup_c', .033, .09, (0, 0, 0), mat('DD_PCup', 0xf4f0e8, 0, .6), vcup, 14)
    vfill = node('cvm_fill', vcup, (0, 0, .005))
    cyl('cvm_fill_c', .03, .07, (0, 0, 0), mat('DD_Coffee', 0x6a3a1a, 0, .2, coat=.6), vfill, 14)
    vstream = node('cvm_stream', vm, (0, -.29, .7))
    cyl('cvm_stream_s', .004, .13, (0, 0, -.13), mat('DD_Coffee', 0x6a3a1a, 0, .2, coat=.6), vstream, 6)
    # rice warmer and side dish bar along the back
    cyl('rice_warmer', .28, .4, (-3.8, Y1 - .45, .9), mat('DD_Warmer', 0xc8ccd0, .8, .3), rt, 24)
    box('rw_table', (1.8, .6, .9), (-3.4, Y1 - .45, .45), mat('DD_WSCab', 0xe8e4dc, 0, .5), rt)
    for q, c in enumerate((0xc8381a, 0x3a7a2a, 0xe8d8a0, 0xc8381a)):
        box(f'bar_pan{q}', (.3, .25, .08), (-1.8 + q * .35, Y1 - .45, .94), tops, rt)
        rbox(f'bar_food{q}', (.26, .21, .03), (-1.8 + q * .35, Y1 - .45, .98), mat(f'DD_Side{q % 3}', c, 0, .5), rt, .01)
    box('bar_table', (1.5, .6, .9), (-1.27, Y1 - .45, .45), mat('DD_WSCab', 0xe8e4dc, 0, .5), rt)
    sign('bar_label', ['반찬은 셀프입니다'], .9, .16, (-1.27, Y1 - .085, 1.35), (250, 246, 236), (160, 40, 30), rt, res=(560, 100), emit=0)
    # menu board, TV, coat rack, calendar
    sign('dd_menu', ['차림표', '돼지불백 9,000', '제육볶음 9,000', '김치찌개 8,500', '공기밥 1,000'], 1.4, 1.2, (1.6, Y1 - .085, 1.85), (34, 30, 26), (250, 220, 150), rt, res=(700, 600), fs=60, emit=.3)
    tv = node('tv', rt, (X0 + .1, 0, 2.05), (0, 0, PI / 2))
    box('tv_bezel', (1.2, .06, .7), (0, 0, 0), M_blackgloss(), tv)
    scr = []
    for k in range(2):
        scr.append(plane_uv(f'tv_scr{k}', 1.12, .63, (0, -.035, 0), mat(f'DD_TV{k}', 0xffffff, 0, .3, tex=_tex(f'dd_tv{k}.jpg', (800, 450), tv_fn(k)), emit=0xffffff, emit_s=1.0, emit_tex=True), tv))
    stick('tv_mount', (X0 + .06, 0, 2.05), (X0 + .1, 0, 2.05), .05, M_blackmatte(), rt, 8)
    cr = node('coat_rack', rt, (X0 + .5, -2.3, 0))
    stick('cr_pole', (0, 0, 0), (0, 0, 1.8), .025, M_walnut(), cr, 8)
    for q in range(4): stick(f'cr_hook{q}', (0, 0, 1.7), (math.cos(q * PI / 2) * .2, math.sin(q * PI / 2) * .2, 1.78), .012, M_walnut(), cr, 6)
    rbox('cr_jacket', (.12, .45, .7), (.18, 0, 1.35), mat('DD_Jacket', 0x2a3a5a, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.6), cr, .04)
    sign('dd_cal', ['2027', '1월'], .4, .55, (X0 + .07, 1.6, 1.5), (250, 250, 246), (30, 30, 30), rt, rot=(0, 0, PI / 2), res=(400, 550), emit=0)
    lights = node('lights', rt)
    for x in (-3, 0, 3):
        for y in (-1.3, .9): box(f'cl{x}{y}', (1.2, .2, .03), (x, y, H - .03), glow('DD_Tube', 0xf8fcff, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(vcup, 'coffee', 'location', [(0, (0, -.29, .62)), (.4, (0, -.29, .62)), (.7, (0, -.29, .48)), (D_, (0, -.29, .48))])
    vstream.scale = OFF
    clip(vstream, 'coffee', 'scale', [(0, OFF), (.9, OFF), (1.0, (1, 1, 1)), (2.8, (1, 1, 1)), (2.9, OFF), (D_, OFF2)])
    clip(vfill, 'coffee', 'scale', [(0, OFF), (1.0, OFF), (1.05, (1, 1, .05)), (2.8, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, sc in enumerate(scr):
        clip(sc, 'tv', 'scale', [(0, (1, 1, 1) if k == 0 else OFF), (1.8, (1, 1, 1) if k == 0 else OFF), (1.85, OFF if k == 0 else (1, 1, 1)), (D_, OFF2 if k == 0 else (1, 1, 1))])
    scr[1].scale = OFF
    for p_ in puffs:
        t0 = rr.uniform(0, 2.2); p0 = tuple(p_.location)
        clip(p_, 'steam', 'scale', [(0, OFF), (t0, OFF), (t0 + .1, (1, 1, 1)), (t0 + 1.5, (2.4, 2.4, 3)), (t0 + 1.6, OFF), (D_, OFF2)])
        clip(p_, 'steam', 'location', [(0, p0), (t0, p0), (t0 + 1.6, (p0[0] + .04, p0[1], p0[2] + .45)), (D_, (p0[0] + .04, p0[1], p0[2] + .45))])
        p_.scale = OFF
    return rt

def ad_fn(k):
    def fn(im, d):
        W, H_ = im.size
        top, bot = (((20, 30, 70), (90, 40, 140)), ((10, 90, 110), (20, 40, 60)), ((140, 30, 50), (40, 10, 20)))[k]
        for y in range(H_): d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * y / H_) for a, b in zip(top, bot)))
        t = (('KURO 폰 X', '새로운 시작, 지금 출시'), ('KURO 5G 무제한', '가족 결합 할인'), ('KURO 워치 2', '사전 예약 진행 중'))[k]
        d.text((W * .06, H_ * .3), t[0], font=ImageFont.truetype(FK, 96), fill=(255, 255, 255))
        d.text((W * .06, H_ * .62), t[1], font=ImageFont.truetype(FK, 48), fill=(220, 230, 255))
        d.rounded_rectangle([W * .66, H_ * .12, W * .86, H_ * .9], 30, fill=(18, 18, 22)); d.rounded_rectangle([W * .675, H_ * .16, W * .845, H_ * .86], 24, fill=top)
    return fn

def phone_dummy(name, parent, loc, rz, col):
    g = node(name, parent, loc, (0, 0, rz))
    box(f'{name}_stand', (.06, .05, .06), (0, 0, .03), mat('PS_Stand', 0xe8e8e8, .3, .3), g)
    ph = node(f'{name}_ph', g, (0, 0, .06), (-.35, 0, 0))
    rbox(f'{name}_body', (.075, .008, .16), (0, 0, .08), mat(f'PS_Phone{col:06x}', col, .6, .25, coat=.8), ph, .01)
    box(f'{name}_scr', (.068, .001, .15), (0, -.0045, .08), glow('PS_PhScr', 0x6a8ad8, 2.0), ph)
    stick(f'{name}_cable', (0, .02, .02), (0, .03, -.05), .003, M_blackmatte(), g, 4)
    return g, ph

def phone_shop(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 3.0
    rr = random.Random(53)
    uv_box(box('floor', (8, 6, .04), (0, 0, -.02), mat('PS_Floor', 0xffffff, 0, .2, tex=_tex('ps_floor.jpg', (512, 512), tile_tex((236, 236, 236), (214, 214, 214), 2)), coat=.7), rt), 1.6)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), mat('PS_Ceil', 0xfafafa, 0, .9), rt)
    wm = mat('PS_Wall', 0xf6f6f6, 0, .6)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.3, 5.8, .1, 2.6), (6.2, 7.6, 0, 2.4)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('front_glass', (5.5, .02, 2.5), (-.95, Y0, 1.35), mat('PS_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.15, double=True), rt)
    sign('ps_sign', ['KURO 텔레콤 공식 대리점'], 5.0, .4, (0, Y0 - .07, 2.78), (30, 60, 200), (255, 255, 255), rt, res=(1800, 145), emit=.8)
    box('brand_band', (8, .03, .3), (0, Y1 - .075, 2.7), mat('PS_Band', 0x1e3cc8, 0, .4), rt)
    # wall screen with three adverts
    box('scr_bezel', (3.0, .05, 1.7), (-1.2, Y1 - .09, 1.65), M_blackgloss(), rt)
    ads = []
    for k in range(3):
        ads.append(plane_uv(f'ad{k}', 2.9, 1.6, (-1.2, Y1 - .12, 1.65), mat(f'PS_Ad{k}', 0xffffff, 0, .3, tex=_tex(f'ps_ad{k}.jpg', (1280, 720), ad_fn(k)), emit=0xffffff, emit_s=1.2, emit_tex=True), rt))
    # accessories wall on the left
    plane_uv('acc_board', 4.0, 1.8, (X0 + .07, -.4, 1.5), mat('PS_AccBoard', 0xf0f0f0, 0, .5), rt, rot=(0, 0, PI / 2))
    for i in range(9):
        for j in range(4):
            c = rr.choice((0x1a1a1a, 0xe84a6a, 0x4a8ad8, 0xf0c040, 0x8ae0c0, 0xf0f0f0))
            y = -2.1 + i * .42; z = 2.15 - j * .42
            stick(f'acc_peg{i}{j}', (X0 + .07, y, z + .1), (X0 + .2, y, z + .12), .004, M_satin(), rt, 4)
            rbox(f'acc{i}{j}', (.02, .14, .26), (X0 + .16, y, z - .05), mat(f'PS_Acc{c:06x}', c, 0, .35, coat=.6), rt, .006)
    # display tables
    phones = []
    for k, (x, y) in enumerate(((-1.4, -.6), (1.4, -.6))):
        uv_box(box(f'dt{k}', (2.0, .9, .85), (x, y, .425), mat('PS_Table', 0xffffff, 0, .3, tex='wood_oak_col.jpg', coat=.5), rt), 1.2)
        for q in range(6):
            sx = -.75 + (q % 3) * .75; sy = -.2 + (q // 3) * .4
            g, ph = phone_dummy(f'ph{k}{q}', rt, (x + sx, y + sy, .85), 0 if q < 3 else PI, rr.choice((0x1a1a1a, 0xd8d8dc, 0x3a5a8a, 0xc8a8d0)))
            phones.append((g, ph))
            sign(f'ph{k}{q}_tag', ['KURO 폰 X'], .12, .05, (x + sx, y + sy - (.06 if q < 3 else -.06), .86), (255, 255, 255), (30, 30, 30), rt, rot=(-PI / 2 + .3 if q < 3 else -PI / 2 + .3, 0, 0 if q < 3 else PI), res=(240, 100), emit=0)
    # consultation desk with number display and ticket machine
    box('desk', (3.2, .7, .75), (1.6, 2.0, .375), mat('PS_Desk', 0xffffff, 0, .3, coat=.6), rt)
    for k in range(2):
        x = .8 + k * 1.6
        rbox(f'desk_mon{k}', (.5, .03, .32), (x, 2.25, 1.0), M_blackgloss(), rt, .01)
        stick(f'desk_mon{k}_arm', (x, 2.27, .75), (x, 2.27, .84), .02, M_satin(), rt, 6)
        for sy in (-1, 1):
            cg = node(f'cchair{k}{sy}', rt, (x, 2.0 + sy * .75, 0), (0, 0, 0 if sy > 0 else PI))
            rbox(f'cc{k}{sy}_seat', (.45, .45, .06), (0, 0, .46), mat('PS_Chair', 0x2a3ab0 if sy < 0 else 0x2a2a2a, 0, .5), cg, .02)
            rbox(f'cc{k}{sy}_back', (.43, .05, .4), (0, .21, .74), mat('PS_Chair', 0x2a3ab0 if sy < 0 else 0x2a2a2a, 0, .5), cg, .02)
            cyl(f'cc{k}{sy}_post', .025, .44, (0, 0, 0), M_chrome(), cg, 10)
    box('num_disp', (.8, .05, .3), (1.6, Y1 - .09, 2.15), M_blackmatte(), rt)
    nums = []
    for n in range(3):
        nums.append(sign(f'num{n}', [f'{117 + n}번 고객님'], .74, .24, (1.6, Y1 - .12, 2.15), (10, 10, 10), (255, 80, 40), rt, res=(500, 160), emit=2.0))
    tk = node('ticket_machine', rt, (3.4, -2.3, 0))
    rbox('tk_body', (.35, .3, 1.2), (0, 0, .6), mat('PS_TK', 0x1e3cc8, .2, .4, coat=.4), tk, .03)
    box('tk_screen', (.25, .02, .18), (0, -.155, 1.0), glow('PS_TKScr', 0xd0e0ff, 2), tk)
    box('tk_slot', (.12, .02, .03), (0, -.155, .8), M_blackmatte(), tk)
    sign('tk_label', ['번호표'], .25, .08, (0, -.157, 1.15), (30, 60, 200), (255, 255, 255), tk, res=(250, 80), emit=0)
    # balloons and poster
    for q in range(6):
        x = -3.4 + (q % 3) * .25; z = 1.6 + (q // 3) * .25
        sphere(f'balloon{q}', .14, (x, Y0 + .35, z), mat(f'PS_Bal{q % 3}', (0x1e3cc8, 0xf0f0f0, 0xe84a6a)[q % 3], 0, .2, coat=.8), rt, 14, 10, scale=(1, 1, 1.2))
        stick(f'bal_str{q}', (x, Y0 + .35, z - .17), (-3.15, Y0 + .4, 0), .002, M_satin(), rt, 3)
    sign('ps_poster', ['KURO 폰 X', '지금 바꾸면 보상 판매'], .9, 1.3, (3.0, Y1 - .085, 1.5), (18, 24, 60), (255, 255, 255), rt, res=(500, 720), fs=40, emit=.4)
    plant('ps_plant', rt, (X1 - .4, 2.5, 0), 1.1)
    lights = node('lights', rt)
    for x in (-2.4, 0, 2.4):
        for y in (-1.4, 1.2): cyl(f'dl{x}{y}', .12, .02, (x, y, H - .02), glow('PS_Down', 0xffffff, 16), lights, 16)
    box('led_strip', (7.8, .04, .03), (0, Y1 - .1, 2.5), glow('PS_LED', 0xd8e4ff, 8), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, a_ in enumerate(ads):
        keys = [(0, (1, 1, 1) if k == 0 else OFF)]
        for q in range(3):
            on = q == k; t0 = q * 1.3
            keys += [(t0 + .02, (1, 1, 1) if on else OFF), (t0 + 1.28, (1, 1, 1) if on else OFF)]
        keys.append((D_, (1, 1, 1) if k == 0 else OFF2)); clip(a_, 'screen', 'scale', keys)
        if k: a_.scale = OFF
    for n, s_ in enumerate(nums):
        keys = [(0, (1, 1, 1) if n == 0 else OFF)]
        for q in range(3):
            on = q == n; t0 = q * 1.3
            keys += [(t0 + .02, (1, 1, 1) if on else OFF), (t0 + 1.28, (1, 1, 1) if on else OFF)]
        keys.append((D_, (1, 1, 1) if n == 0 else OFF2)); clip(s_, 'ticket', 'scale', keys)
        if n: s_.scale = OFF
    g, ph = phones[1]
    clip(ph, 'pickup', 'location', [(0, (0, 0, .06)), (.6, (0, 0, .06)), (1.4, (0, -.18, .32)), (3.0, (0, -.2, .34)), (D_, (0, -.2, .34))])
    clip(ph, 'pickup', 'rotation_euler', [(0, (-.35, 0, 0)), (.6, (-.35, 0, 0)), (1.4, (-1.0, 0, 0)), (D_, (-1.0, 0, 0))])
    return rt

for f in (driver_diner, phone_shop): f.keep_origin = True
ASSETS = {'ka_set_driver_diner': driver_diner, 'ka_set_phone_shop': phone_shop}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
