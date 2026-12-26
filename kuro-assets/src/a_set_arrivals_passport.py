"""Sets: an airport arrivals hall and a passport control area.
ka_set_arrivals_hall: KURO국제공항 입국장 (22 x 14 m): frosted sliding doors from customs with an exit sign, an
  arrivals board, a chrome rail where the greeters wait (name boards, a flower bouquet, a balloon), a currency
  exchange booth, a SIM / wifi counter, a cafe kiosk, luggage trolleys and a big ad lightbox.  Clips: 'illuminate',
  'doors' (the customs doors slide open), 'board' (a flight changes to 도착), 'trolley' (a loaded trolley rolls out).
ka_set_passport_control: KURO국제공항 출입국 심사대 (16 x 12 m): a row of glass inspection booths with officers'
  desks, red/green lane lights and numbered lane signs, e-gates with flaps, belt-barrier queue lanes, a yellow wait
  line, ceiling signs for 내국인 / 외국인 and a CCTV dome.  Clips: 'illuminate', 'lane' (the lane light turns green),
  'gate' (the e-gate flaps open), 'stamp' (the officer's stamp presses down).
All names fictional.  run: python3 a_set_arrivals_passport.py [name ...]"""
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

def board_fn(k):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(10, 16, 30)); f = ImageFont.truetype(FK, 30)
        d.rectangle([0, 0, W, 60], fill=(250, 200, 40)); d.text((20, 30), '도착 ARRIVALS', font=ImageFont.truetype(FK, 38), fill=(10, 16, 30), anchor='lm')
        rows = [('KR 702', '도쿄', '14:20', '도착'), ('KR 118', '뉴욕', '14:35', ('지연', '도착')[k]), ('KR 531', '방콕', '14:50', '예정'), ('KR 903', '파리', '15:05', '예정'), ('KR 246', '시드니', '15:20', '예정'), ('KR 377', '홍콩', '15:40', '예정')]
        for i, r in enumerate(rows):
            y = 90 + i * 52
            for j, (t, x) in enumerate(zip(r, (20, 200, 380, 520))):
                c = (255, 255, 255) if j < 3 else {'도착': (90, 240, 120), '지연': (255, 90, 80), '예정': (180, 200, 230)}[t]
                d.text((x, y), t, font=f, fill=c)
    return fn

def ad_fn(im, d):
    W, H_ = im.size
    for y in range(H_): t = y / H_; d.line([(0, y), (W, y)], fill=(int(30 + 180 * t), int(90 + 90 * t), int(170 - 40 * t)))
    d.text((W / 2, H_ * .38), 'WELCOME TO KURO', font=ImageFont.truetype(FK, 90), fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, H_ * .62), '어서 오세요, 대한민국', font=ImageFont.truetype(FK, 60), fill=(255, 240, 200), anchor='mm')

def trolley(name, parent, loc, rz=0, bags=True):
    g = node(name, parent, loc, (0, 0, rz))
    box(f'{name}_bed', (.9, .55, .03), (0, 0, .25), M_satin(), g)
    box(f'{name}_back', (.03, .55, .8), (-.45, 0, .65), M_satin(), g)
    stick(f'{name}_handle', (-.55, -.3, 1.05), (-.55, .3, 1.05), .02, mat('TR_Handle', 0x2a5aa8, 0, .5), g, 8)
    for sy in (-1, 1): stick(f'{name}_arm{sy}', (-.45, sy * .27, .65), (-.55, sy * .3, 1.05), .015, M_satin(), g, 6)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'{name}_w{sx}{sy}', .07, .04, (sx * .35, sy * .22, .07), M_blackmatte(), g, 12, rot=(PI / 2, 0, 0))
    if bags:
        rbox(f'{name}_suit', (.7, .3, .5), (0, 0, .52), mat('TR_Suit', 0x2a3a4a, .2, .4), g, .05)
        rbox(f'{name}_bag', (.5, .3, .3), (.05, 0, .92), mat('TR_Bag', 0xa86a3a, 0, .6), g, .06)
    return g

def arrivals_hall(rt):
    X0, X1, Y0, Y1, H = -11, 11, -7, 7, 6.0
    rr = random.Random(194)
    uv_box(box('floor', (22, 14, .04), (0, 0, -.02), mat('AH_Floor', 0xffffff, 0, .12, tex=_tex('ah_floor.jpg', (512, 512), tile_tex((214, 214, 210), (190, 190, 186), 2)), coat=1), rt), 2.4)
    box('ceiling', (22, 14, .04), (0, 0, H + .02), mat('AH_Ceil', 0xf0f2f4, 0, .7), rt)
    for q in range(12): box(f'slat{q}', (22, .08, .25), (0, -6.5 + q * 1.2, H - .15), mat('AH_Slat', 0xd8c8a8, 0, .6), rt)
    wm = mat('AH_Wall', 0xe8eaec, 0, .5)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), [(9, 13, 0, 3)]), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(4, 18, 0, 4.5)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.2)
    box('front_glass', (14, .04, 4.5), (0, Y0, 2.25), mat('AH_Glass', 0xd8eef8, 0, .02, alpha=.12, transm=.6), rt)
    box('outside', (30, .02, 8), (0, Y0 - 6, 3), glow('AH_Out', 0xd8e8f4, 1.5), rt)
    # customs doors
    box('door_frame', (4.2, .3, .3), (0, Y1 - .1, 3.05), M_satin(), rt)
    doors = []
    for sx in (-1, 1):
        dg = node(f'cdoor{sx}', rt, (sx * 1.0, Y1 - .12, 0))
        box(f'cd{sx}_p', (2.0, .05, 3.0), (0, 0, 1.5), mat('AH_Frost', 0xe8f0f4, 0, .2, alpha=.7), dg)
        sign(f'cd{sx}_logo', ['KURO'], .8, .25, (0, -.03, 1.6), (232, 240, 244), (80, 110, 140), dg, res=(320, 100), emit=0)
        doors.append((dg, sx))
    box('beyond', (4, .02, 3), (0, Y1 + 1.5, 1.5), glow('AH_Beyond', 0xf4f6f8, 3), rt)
    sign('exit_sign', ['출구 EXIT', '입국장'], 3.0, .6, (0, Y1 - .26, 3.6), (250, 200, 40), (20, 20, 20), rt, res=(1000, 200), emit=1)
    # board
    box('ab_frame', (4.2, .12, 2.4), (-6, Y1 - .16, 3.4), M_blackgloss(), rt)
    boards = [plane_uv(f'ab{k}', 4.0, 2.2, (-6, Y1 - .23, 3.4), mat(f'AH_Board{k}', 0xffffff, 0, .3, tex=_tex(f'ah_board{k}.jpg', (720, 400), board_fn(k)), emit=0xffffff, emit_s=1.4, emit_tex=True), rt) for k in range(2)]
    # ad lightbox
    box('ad_frame', (5.0, .12, 2.4), (6.2, Y1 - .16, 3.4), M_satin(), rt)
    plane_uv('ad', 4.8, 2.2, (6.2, Y1 - .23, 3.4), mat('AH_Ad', 0xffffff, 0, .3, tex=_tex('ah_ad.jpg', (1200, 550), ad_fn), emit=0xffffff, emit_s=1.5, emit_tex=True), rt)
    # greeter rail
    for q in range(9):
        x = -4 + q * 1.0
        stick(f'rp{q}', (x, 2.4, 0), (x, 2.4, 1.0), .03, M_chrome(), rt, 8)
    stick('rail', (-4, 2.4, 1.0), (4, 2.4, 1.0), .03, M_chrome(), rt, 8)
    for sx in (-1, 1): stick(f'rail_s{sx}', (sx * 4, 2.4, 1.0), (sx * 4, 4.6, 1.0), .03, M_chrome(), rt, 8)
    for q, (x, t) in enumerate(((-3, '김지훈 님'), (-1.2, 'WELCOME MR. PARK'), (1.6, 'KURO 투어'), (3.2, '엄마 환영해요'))):
        sign(f'namecard{q}', [t], .7, .3, (x, 2.2, 1.4), (255, 255, 255), (30, 30, 30), rt, res=(420, 180), emit=0, rot=(0, 0, PI))
        box(f'namecard{q}_back', (.72, .006, .32), (x, 2.193, 1.4), mat('AH_Card', 0xf8f8f6, 0, .7), rt)
    for q in range(5): sphere(f'bouq{q}', .07, (.2 + rr.uniform(-.08, .08), 2.1, 1.25 + rr.uniform(0, .1)), mat(f'AH_Fl{q % 2}', (0xf04a6a, 0xf8f0f0)[q % 2], 0, .7), rt, 8, 6)
    lathe('bouq_wrap', [(.02, 1.05), (.12, 1.28)], (.2, 2.1, 0), mat('AH_Wrap', 0xf0e8d8, 0, .6), rt, 12, close_top=False)
    stick('balloon_str', (2.4, 2.1, 1.0), (2.4, 2.1, 2.3), .004, mat('AH_Str', 0xf8f8f8, 0, .5), rt, 4)
    sphere('balloon', .25, (2.4, 2.1, 2.5), mat('AH_Balloon', 0xe83a5a, 0, .2, coat=1), rt, 16, 12, scale=(1, 1, 1.15))
    # booths
    ex = node('exchange', rt, (X0 + 1.4, 2.0, 0), (0, 0, PI / 2))
    rbox('ex_body', (2.4, 1.0, 1.1), (0, 0, .55), mat('AH_Ex', 0x2a5a8a, .2, .4), ex, .03)
    box('ex_glass', (2.4, .02, 1.0), (0, -.1, 1.6), mat('AH_Glass', 0xd8eef8, 0, .02, alpha=.12, transm=.6), ex)
    sign('ex_sign', ['환전 EXCHANGE'], 2.4, .4, (0, -.12, 2.3), (42, 90, 138), (255, 255, 255), ex, res=(960, 160), emit=1.5)
    sign('ex_rates', ['USD 1,382', 'JPY 9.21', 'EUR 1,498'], .9, .6, (.6, -.51, .8), (14, 20, 30), (120, 255, 150), ex, res=(360, 240), emit=1.5)
    sim = node('sim', rt, (X0 + 1.4, -2.2, 0), (0, 0, PI / 2))
    rbox('sim_body', (2.0, .8, 1.05), (0, 0, .525), mat('AH_Sim', 0xe86a2a, .1, .4), sim, .03)
    sign('sim_sign', ['SIM · WiFi 대여'], 2.0, .35, (0, -.41, .8), (232, 106, 42), (255, 255, 255), sim, res=(800, 140), emit=.5)
    cafe = node('cafe', rt, (X1 - 1.6, -2.0, 0), (0, 0, -PI / 2))
    rbox('cafe_body', (3.0, .9, 1.1), (0, 0, .55), mat('AH_Cafe', 0x3a2a22, .1, .3, coat=.6), cafe, .03)
    sign('cafe_sign', ['KURO COFFEE'], 2.4, .4, (0, -.46, .8), (58, 42, 34), (240, 220, 180), cafe, res=(960, 160), emit=.5)
    box('cafe_menu', (2.8, .05, .8), (0, .4, 2.4), glow('AH_Menu', 0xf8f0e0, 1.5), cafe)
    for q in range(3): cyl(f'cafe_cup{q}', .04, .12, (-.6 + q * .3, 0, 1.1), mat('AH_Cup', 0xf8f8f4, 0, .4), cafe, 12)
    # trolleys
    for q in range(5): trolley(f'trolley_park{q}', rt, (X1 - 1.2, 2.0 + q * .25, 0), PI, bags=False)
    moving = trolley('trolley_go', rt, (0, Y1 - 1.0, 0), PI / 2)
    lights = node('lights', rt)
    for x in (-8, -4, 0, 4, 8):
        for y in (-4, 0, 4): cyl(f'dl{x}{y}', .18, .03, (x, y, H - .3), glow('AH_DL', 0xf6f8ff, 26), lights, 16)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for dg, sx in doors:
        clip(dg, 'doors', 'location', [(0, (sx * 1.0, Y1 - .12, 0)), (1.0, (sx * 1.0, Y1 - .12, 0)), (1.8, (sx * 2.9, Y1 - .12, 0)), (D_, (sx * 2.9, Y1 - .12, 0))])
    clip(boards[0], 'board', 'scale', [(0, (1, 1, 1)), (2.0, (1, 1, 1)), (2.05, OFF), (D_, OFF2)])
    boards[1].scale = OFF
    clip(boards[1], 'board', 'scale', [(0, OFF), (2.0, OFF), (2.05, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(moving, 'trolley', 'location', [(0, (0, Y1 - 1.0, 0)), (1.5, (0, Y1 - 1.0, 0)), (D_, (0, 1.0, 0))])
    return rt

def passport_control(rt):
    X0, X1, Y0, Y1, H = -8, 8, -6, 6, 4.5
    rr = random.Random(1942)
    uv_box(box('floor', (16, 12, .04), (0, 0, -.02), mat('PC_Floor', 0xffffff, 0, .2, tex=_tex('pc_floor.jpg', (512, 512), tile_tex((196, 200, 204), (170, 174, 178), 2)), coat=.6), rt), 2.0)
    box('ceiling', (16, 12, .04), (0, 0, H + .02), mat('PC_Ceil', 0xeef0f2, 0, .8), rt)
    wm = mat('PC_Wall', 0xdfe4ea, 0, .5)
    for nm, a, b in (('w_back', (X0, Y1), (X1, Y1)), ('w_left', (X0, Y0), (X0, Y1)), ('w_right', (X1, Y0), (X1, Y1)), ('w_front', (X0, Y0), (X1, Y0))):
        wall(nm, a, b, rt, [], z1=H, m=wm, t=.2)
    box('wall_ad', (14, .05, 1.4), (0, Y1 - .13, 3.3), mat('PC_Band', 0x1a3a6a, .2, .4), rt)
    sign('welcome', ['대한민국에 오신 것을 환영합니다  WELCOME TO KOREA'], 12, .6, (0, Y1 - .16, 3.3), (26, 58, 106), (255, 255, 255), rt, res=(2400, 120), emit=1)
    lanes = []
    booth_m = mat('PC_Booth', 0xe8ecf0, .3, .3); glass = mat('PC_Glass', 0xd8eef8, 0, .02, alpha=.15, transm=.6)
    stamp = None
    for q in range(5):
        x = -5 + q * 2.5
        bg = node(f'booth{q}', rt, (x, 1.8, 0))
        rbox(f'b{q}_desk', (1.6, 1.4, 1.15), (0, 0, .575), booth_m, bg, .04)
        box(f'b{q}_glass_f', (1.6, .02, 1.0), (0, -.71, 1.65), glass, bg)
        box(f'b{q}_glass_s', (.02, 1.4, 1.0), (-.8, 0, 1.65), glass, bg)
        box(f'b{q}_roof', (1.7, 1.5, .06), (0, 0, 2.2), booth_m, bg)
        box(f'b{q}_slot', (.5, .05, .1), (0, -.73, 1.2), M_blackmatte(), bg)
        box(f'b{q}_mon', (.4, .03, .3), (.2, .3, 1.4), M_blackgloss(), bg, rot=(0, 0, PI))
        box(f'b{q}_cam', (.1, .08, .08), (-.4, -.65, 1.45), M_blackmatte(), bg)
        box(f'b{q}_scan', (.2, .15, .03), (.4, -.6, 1.17), mat('PC_Scan', 0x3a8ad8, 0, .2, emit=0x3a8ad8, emit_s=1.0), bg)
        sign(f'b{q}_no', [str(q + 1)], .4, .4, (0, -.75, 2.5), (26, 58, 106), (255, 255, 255), bg, res=(160, 160), emit=1.5)
        stick(f'b{q}_no_p', (0, -.75, 2.23), (0, -.75, 2.3), .01, M_satin(), bg, 4)
        lr = node(f'b{q}_red', bg, (-.6, -.76, 2.35)); sphere(f'b{q}_red_s', .07, (0, 0, 0), glow('PC_Red', 0xff2a1a, 25), lr, 10, 8)
        lgn = node(f'b{q}_green', bg, (-.6, -.77, 2.35)); sphere(f'b{q}_green_s', .072, (0, 0, 0), glow('PC_Green', 0x2aff6a, 25), lgn, 10, 8)
        lanes.append((lr, lgn))
        rbox(f'b{q}_chair', (.5, .5, .08), (0, .35, .55), M_blackmatte(), bg, .03)
        if q == 2:
            stamp = node('stamp', bg, (-.2, -.2, 1.35))
            cyl('stamp_h', .03, .12, (0, 0, 0), mat('PC_Stamp', 0x2a2a2a, 0, .4), stamp, 12)
            sphere('stamp_k', .04, (0, 0, .14), mat('PC_Stamp', 0x2a2a2a, 0, .4), stamp, 10, 8)
            box('b2_passport', (.12, .17, .01), (-.2, -.2, 1.16), mat('PC_Pass', 0x4a1a2a, 0, .5), bg)
            rbox('b2_pad', (.1, .07, .02), (.0, -.3, 1.16), mat('PC_Pad', 0x1a2a6a, 0, .6), bg, .005)
    # e-gates
    gates = []
    for q in range(3):
        x = 4.0 + q * 1.1
        for sx in (-1, 1): rbox(f'eg{q}_cab{sx}', (.2, 1.4, 1.0), (x + sx * .45, 1.8, .5), mat('PC_EG', 0xd8dce0, .4, .3), rt, .03)
        box(f'eg{q}_scan', (.18, .2, .03), (x - .45, 1.3, 1.0), mat('PC_Scan', 0x3a8ad8, 0, .2, emit=0x3a8ad8, emit_s=1.0), rt)
        for sx in (-1, 1):
            fg = node(f'eg{q}_flap{sx}', rt, (x + sx * .35, 1.8, .7))
            box(f'eg{q}_fl{sx}', (.3, .02, .5), (-sx * .15, 0, 0), mat('PC_Flap', 0xd8eef8, 0, .05, alpha=.4), fg)
            gates.append((fg, sx))
    sign('eg_sign', ['자동출입국심사 SMART ENTRY'], 3.2, .4, (5.1, 1.0, 3.6), (40, 130, 70), (255, 255, 255), rt, res=(1280, 160), emit=1.5)
    for q, (x, t) in enumerate(((-3.75, '내국인 KOREAN'), (.0, '외국인 FOREIGNER'))):
        sign(f'ov{q}', [t], 3.0, .5, (x - 1.25 + 1.25 * q * 0, -1.0, 3.6), (26, 58, 106), (255, 255, 255), rt, res=(1200, 200), emit=1.5)
    # queue belts
    for r_ in range(4):
        y = -1.8 - r_ * .9
        for q in range(8):
            x = -6 + q * 1.4
            stick(f'qp{r_}{q}', (x, y, 0), (x, y, .95), .025, M_satin(), rt, 8)
            cyl(f'qb{r_}{q}', .15, .02, (x, y, 0), M_satin(), rt, 16)
            if q < 7: box(f'qbelt{r_}{q}', (1.36, .01, .05), (x + .7, y, .9), mat('PC_Belt', 0x1a3a7a, 0, .6), rt)
    box('wait_line', (12, .1, .004), (-.5, .7, .002), mat('PC_Yellow', 0xf0c020, 0, .6), rt)
    sign('wait_txt', ['대기선  PLEASE WAIT'], 2.2, .3, (-3, .45, .003), (240, 192, 32), (20, 20, 20), rt, res=(880, 120), emit=0, rot=(-PI / 2, 0, 0))
    sphere('cctv', .12, (-6.5, 4.5, H - .1), M_blackgloss(), rt, 12, 8)
    lights = node('lights', rt)
    for x in (-6, -2, 2, 6):
        for y in (-4, 0, 4): box(f'cl{x}{y}', (1.2, .3, .03), (x, y, H - .03), glow('PC_Panel', 0xf4f8ff, 14), lights)
    lights.scale = OFF
    D_ = 5.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for lr, lgn in lanes:
        lgn.scale = OFF
        clip(lr, 'lane', 'scale', [(0, (1, 1, 1)), (2.0, (1, 1, 1)), (2.05, OFF), (D_, OFF2)])
        clip(lgn, 'lane', 'scale', [(0, OFF), (2.0, OFF), (2.05, (1, 1, 1)), (D_, (1, 1, 1))])
    for fg, sx in gates:
        clip(fg, 'gate', 'rotation_euler', [(0, (0, 0, 0)), (1.5, (0, 0, 0)), (2.1, (0, 0, -sx * 1.45)), (3.8, (0, 0, -sx * 1.45)), (4.4, (0, 0, 0)), (D_, (0, 0, 0))])
    clip(stamp, 'stamp', 'location', [(0, (-.2, -.2, 1.35)), (1.0, (-.2, -.2, 1.35)), (1.2, (-.2, -.2, 1.18)), (1.4, (-.2, -.2, 1.35)), (2.0, (0, -.3, 1.35)), (2.2, (0, -.3, 1.19)), (2.4, (-.2, -.2, 1.35)), (D_, (-.2, -.2, 1.35))])
    return rt

for f in (arrivals_hall, passport_control): f.keep_origin = True
ASSETS = {'ka_set_arrivals_hall': arrivals_hall, 'ka_set_passport_control': passport_control}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
