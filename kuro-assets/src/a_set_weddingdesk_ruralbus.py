"""Sets: a wedding hall's reception lobby and a countryside bus stop.
ka_set_wedding_lobby: KURO웨딩홀 3층 로비 (16 x 10 m): two gift-money desks for the groom's and bride's sides with
  guest books, envelope boxes and pens, a photo wall with the couple's framed portraits, an easel welcome board,
  rows of congratulation flower stands, a guest lounge with sofas, a chandelier and the hall doors with a time
  board.  Clips: 'illuminate', 'doors' (the hall doors open), 'board' (the time board changes), 'sparkle' (the
  chandelier twinkles).
ka_set_rural_bus: KURO리 버스정류장 (40 x 30 m): a timber-roofed shelter with a bench and a timetable board, a
  country lane, rice paddies, a persimmon tree with fruit, a stone wall, an old village sign, power poles with lines,
  a village bus that pulls up and hills behind.  Clips: 'illuminate', 'bus' (the bus arrives and stops), 'wind'
  (the tree and rice sway), 'crows' (crows fly over).
All names fictional; no real couple.  run: python3 a_set_weddingdesk_ruralbus.py [name ...]"""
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

def portrait_fn(k):
    def fn(im, d):
        W, H_ = im.size; rr = random.Random(2060 + k)
        for y in range(H_): t = y / H_; d.line([(0, y), (W, y)], fill=(int(236 - 30 * t), int(226 - 30 * t), int(214 - 20 * t)))
        for p, (cx, col) in enumerate(((W * .38, (30, 30, 34)), (W * .62, (248, 248, 246)))):
            d.ellipse([cx - 40, H_ * .22, cx + 40, H_ * .22 + 90], fill=(232, 200, 176))
            d.ellipse([cx - 46, H_ * .18, cx + 46, H_ * .18 + 60], fill=(30, 22, 18))
            d.polygon([(cx - 90, H_), (cx - 70, H_ * .45), (cx + 70, H_ * .45), (cx + 90, H_)], fill=col)
        if k == 1:
            for _ in range(30): x, y = rr.uniform(0, W), rr.uniform(0, H_ * .4); d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 250, 230))
    return fn

def tb_fn(k):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(30, 26, 22))
        d.text((W / 2, 50), '그랜드홀', font=ImageFont.truetype(FK, 50), fill=(230, 200, 140), anchor='mm')
        rows = (('12:00', '김○○ ♥ 이○○'), ('14:00', '박○○ ♥ 최○○')) if k == 0 else (('14:00', '박○○ ♥ 최○○'), ('16:00', '정○○ ♥ 한○○'))
        for i, (t, n) in enumerate(rows):
            d.text((60, 130 + i * 70), t, font=ImageFont.truetype(FK, 44), fill=(255, 255, 255)); d.text((260, 130 + i * 70), n.replace('♥', '·'), font=ImageFont.truetype(FK, 44), fill=(255, 255, 255))
    return fn

def wedding_lobby(rt):
    X0, X1, Y0, Y1, H = -8, 8, -5, 5, 4.0
    rr = random.Random(206)
    uv_box(box('floor', (16, 10, .04), (0, 0, -.02), mat('WL_Floor', 0xffffff, 0, .1, tex=_tex('wl_floor.jpg', (512, 512), tile_tex((236, 230, 220), (214, 206, 194), 2)), coat=1), rt), 2.0)
    box('runner', (2.0, 10, .01), (0, 0, .005), mat('WL_Runner', 0x8a2a3a, 0, .9), rt)
    box('ceiling', (16, 10, .04), (0, 0, H + .02), mat('WL_Ceil', 0xf8f4ec, 0, .8), rt)
    wm = mat('WL_Wall', 0xf2ece0, 0, .5)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), [(6.2, 9.8, 0, 3.2)]), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(6.5, 9.5, 0, 3.0)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.2)
    for k in range(8): box(f'pilaster{k}', (.3, .1, H), (-7 + k * 2 if abs(-7 + k * 2) > 2 else 99, Y1 - .15, H / 2), mat('WL_Pil', 0xe8dcc8, 0, .4), rt) if abs(-7 + k * 2) > 2 else None
    doors = []
    for sx in (-1, 1):
        dg = node(f'hall_door{sx}', rt, (sx * 1.8, Y1 - .1, 0))
        box(f'hd{sx}_p', (1.75, .08, 3.15), (-sx * .875, 0, 1.575), mat('WL_Door', 0xf4ecd8, .2, .3, coat=.5), dg)
        for k in range(3): box(f'hd{sx}_trim{k}', (1.4, .1, .04), (-sx * .875, -.01, .6 + k * 1.0), mat('WL_Gold', 0xd8b060, 1, .25), dg)
        doors.append((dg, sx))
    box('hall_glow', (3.6, .02, 3.2), (0, Y1 + 1.2, 1.6), glow('WL_HallG', 0xffe8c8, 2), rt)
    box('tb_frame', (1.3, .1, .8), (3.0, Y1 - .15, 2.4), mat('WL_Gold', 0xd8b060, 1, .25), rt)
    tbs = [plane_uv(f'tb{k}', 1.2, .7, (3.0, Y1 - .21, 2.4), mat(f'WL_TB{k}', 0xffffff, 0, .3, tex=_tex(f'wl_tb{k}.jpg', (600, 340), tb_fn(k)), emit=0xffffff, emit_s=1.3, emit_tex=True), rt) for k in range(2)]
    # gift desks
    for q, (x, side) in enumerate(((-4.5, '신랑측'), (4.5, '신부측'))):
        dk = node(f'desk{q}', rt, (x, 1.0, 0))
        rbox(f'dk{q}_body', (2.2, .7, .75), (0, 0, .375), mat('WL_Desk', 0xf8f4ec, 0, .3), dk, .02)
        box(f'dk{q}_skirt', (2.25, .02, .72), (0, -.37, .36), mat('WL_Skirt', 0xf4e8e8, 0, .8), dk)
        sign(f'dk{q}_sign', [side, '축의금 접수'], .9, .35, (0, -.39, .55), (244, 232, 232), (90, 40, 50), dk, res=(360, 140), emit=0)
        rbox(f'dk{q}_book', (.45, .32, .03), (-.5, 0, .77), mat('WL_Book', 0xf8f4ec, 0, .5), dk, .005)
        cyl(f'dk{q}_pen', .006, .14, (-.25, -.05, .78), M_blackmatte(), dk, 6, rot=(0, PI / 2, .4))
        rbox(f'dk{q}_box', (.4, .35, .45), (.55, .05, .97), mat('WL_Box', 0xd8c8a8, 0, .4, coat=.4), dk, .02)
        box(f'dk{q}_slot', (.2, .02, .01), (.55, .05, 1.2), M_blackmatte(), dk)
        for k in range(8): box(f'dk{q}_env{k}', (.16, .09, .003), (.0 + rr.uniform(-.15, .15), rr.uniform(-.15, .15), .77 + k * .003), mat('WL_Env', 0xf8f8f4, 0, .5), dk, rot=(0, 0, rr.uniform(-.3, .3)))
        for k in range(2):
            cg = node(f'dk{q}_chair{k}', dk, (-.5 + k, .7, 0), (0, 0, PI))
            rbox(f'dk{q}_c{k}_s', (.45, .45, .06), (0, 0, .46), mat('WL_Chair', 0xd8c8a8, 0, .5), cg, .03)
            rbox(f'dk{q}_c{k}_b', (.45, .06, .5), (0, -.22, .75), mat('WL_Chair', 0xd8c8a8, 0, .5), cg, .03)
    # photo wall + easel
    for k in range(3):
        x = -5.5 + k * 1.4 if k < 2 else 5.0
        box(f'pf{k}', (1.0, .06, 1.3), (x, Y1 - .13, 1.8), mat('WL_Gold', 0xd8b060, 1, .25), rt)
        plane_uv(f'portrait{k}', .9, 1.2, (x, Y1 - .17, 1.8), mat(f'WL_Por{k % 2}', 0xffffff, 0, .4, tex=_tex(f'wl_por{k % 2}.jpg', (360, 480), portrait_fn(k % 2))), rt)
    eg = node('easel', rt, (1.6, -1.5, 0), (0, 0, -.3))
    for sx in (-1, 1): stick(f'easel_l{sx}', (sx * .35, 0, 0), (sx * .1, .05, 1.8), .015, M_walnut(), eg, 6)
    stick('easel_b', (0, .4, 0), (0, .05, 1.7), .015, M_walnut(), eg, 6)
    box('welcome', (.8, .03, 1.0), (0, -.02, 1.2), mat('WL_Welcome', 0xf8f4ec, 0, .5), eg, rot=(-.1, 0, 0))
    sign('welcome_t', ['WELCOME', '저희 결혼합니다'], .7, .5, (0, -.05, 1.25), (248, 244, 236), (120, 80, 60), eg, res=(420, 300), emit=0, rot=(-.1, 0, 0))
    # flower stands
    for q in range(8):
        sx = -1 if q < 4 else 1; x = sx * (7.2); y = -3.6 + (q % 4) * 1.4
        g = node(f'wreath{q}', rt, (x, y, 0), (0, 0, -sx * PI / 2))
        for lx in (-1, 1): stick(f'wr{q}_leg{lx}', (lx * .3, .2, 0), (0, 0, 1.5), .012, M_walnut(), g, 6)
        torus(f'wr{q}_ring', .38, .1, (0, 0, 1.65), mat(f'WL_Fl{q % 3}', (0xf8f0f4, 0xf4d0d8, 0xf8e8c0)[q % 3], 0, .7), g, 24, 8, rot=(PI / 2, 0, 0))
        sign(f'wr{q}_rib', ['축 결혼', f'KURO {q + 1}팀'], .18, .9, (0, -.08, .9), (250, 250, 250), (30, 30, 30), g, res=(72, 360), emit=0, fs=24)
    # lounge
    for q, x in enumerate((-2.6, 2.6)):
        g = node(f'sofa{q}', rt, (x, -3.8, 0))
        rbox(f'sf{q}_seat', (2.0, .8, .42), (0, 0, .22), mat('WL_Sofa', 0xc8b8a0, 0, .7), g, .08)
        rbox(f'sf{q}_back', (2.0, .22, .45), (0, -.32, .65), mat('WL_Sofa', 0xc8b8a0, 0, .7), g, .08)
    ch = node('chandelier', rt, (0, 0, H - 1.0))
    spark = node('ch_spark', ch)
    torus('ch_ring', .8, .03, (0, 0, 0), mat('WL_Gold', 0xd8b060, 1, .25), ch, 32, 6)
    stick('ch_chain', (0, 0, 0), (0, 0, 1.0), .01, mat('WL_Gold', 0xd8b060, 1, .25), ch, 4)
    for k in range(20):
        a = k * PI / 10
        stick(f'ch_s{k}', (.8 * math.cos(a), .8 * math.sin(a), 0), (.8 * math.cos(a), .8 * math.sin(a), -.35), .004, mat('WL_Crys', 0xffffff, 0, .02, alpha=.4), ch, 3)
        sphere(f'ch_d{k}', .035, (.8 * math.cos(a), .8 * math.sin(a), -.38), glow('WL_Spark', 0xfff4e0, 14) if k % 3 == 0 else mat('WL_Crys', 0xffffff, 0, .02, alpha=.4), spark if k % 3 == 0 else ch, 8, 6)
    lights = node('lights', rt)
    for x in (-5, -2.5, 2.5, 5):
        for y in (-2.5, 2.5): cyl(f'dl{x}{y}', .12, .03, (x, y, H - .03), glow('WL_DL', 0xffecd4, 28), lights, 16)
    lights.scale = OFF
    D_ = 5.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for dg, sx in doors: clip(dg, 'doors', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (2.4, (0, 0, -sx * 1.3)), (D_, (0, 0, -sx * 1.3))])
    clip(tbs[0], 'board', 'scale', [(0, (1, 1, 1)), (2.5, (1, 1, 1)), (2.55, OFF), (D_, OFF2)])
    tbs[1].scale = OFF
    clip(tbs[1], 'board', 'scale', [(0, OFF), (2.5, OFF), (2.55, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(spark, 'sparkle', 'scale', [(i / 4, (1, 1, 1) if i % 2 == 0 else (.5, .5, .5)) for i in range(21)])
    return rt

def bus_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 246, 236)); f = ImageFont.truetype(FK, 34)
    d.text((W / 2, 40), '군내버스 시간표', font=ImageFont.truetype(FK, 44), fill=(30, 30, 30), anchor='mm')
    for i, t in enumerate(('06:40', '09:20', '12:10', '15:30', '18:50')): d.text((W / 2, 100 + i * 48), f'{t}  읍내 방면', font=f, fill=(40, 40, 120), anchor='mm')

def rice_fn(im, d):
    W, H_ = im.size; rr = random.Random(2063); d.rectangle([0, 0, W, H_], fill=(150, 130, 50))
    for _ in range(900):
        x = rr.uniform(0, W); d.line([(x, H_), (x + rr.uniform(-6, 6), rr.uniform(0, H_ * .5))], fill=rr.choice([(210, 170, 60), (180, 150, 50), (120, 120, 40), (230, 196, 90)]), width=2)

def field_fn(im, d):
    W, H_ = im.size; rr = random.Random(2064); d.rectangle([0, 0, W, H_], fill=(150, 124, 44))
    for _ in range(26000):
        x, y = rr.uniform(0, W), rr.uniform(0, H_); c = rr.choice([(214, 176, 64), (190, 154, 52), (232, 200, 96), (140, 120, 44), (170, 150, 60)])
        d.line([(x, y), (x + rr.uniform(-3, 3), y + rr.uniform(-5, 5))], fill=c, width=2)
    for y in range(0, H_, 32): d.line([(0, y), (W, y)], fill=(110, 92, 36), width=3)

def rural_bus(rt):
    rr = random.Random(2062)
    uv_box(box('ground', (60, 50, .04), (0, 0, -.03), mat('RB_Earth', 0xffffff, 0, .9, tex='grass_col.jpg'), rt), 4.0)
    uv_box(box('lane', (60, 5, .03), (0, -2, 0), mat('RB_Lane', 0xffffff, 0, .8, tex='asphalt_col.jpg'), rt), 4.0)
    for q in range(14): box(f'cl{q}', (1.6, .12, .004), (-28 + q * 4.3, -2, .017), mat('RB_Yellow', 0xf0c020, 0, .6), rt)
    rice = node('rice', rt)
    for py in (-10, 9):
        box(f'paddy_bed{py}', (50, 12, .05), (0, py, .0), mat('RB_Mud', 0x5a4a2e, 0, .9), rt)
        uv_box(box(f'field{py}', (50, 11.6, .5), (0, py, .25), mat('RB_Field', 0xffffff, 0, .9, tex=_tex('rb_field.jpg', (1024, 1024), field_fn)), rice), 2.0)
    for k in range(12): box(f'bund{k}', (.4, 12, .2), (-22 + k * 4, 9, .1), mat('RB_Bund', 0x7a6a4a, 0, .9), rt)
    # shelter
    sh = node('shelter', rt, (3, 1.6, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'sh_p{sx}{sy}', (sx * 1.6, sy * .7, 0), (sx * 1.6, sy * .7, 2.4), .07, mat('RB_Wood', 0x6a4a2e, 0, .7), sh, 8)
    box('sh_roof', (3.8, 2.0, .1), (0, 0, 2.55), mat('RB_Roof', 0x3a5a7a, .2, .5), sh, rot=(.15, 0, 0))
    uv_box(box('sh_back', (3.2, .08, 1.6), (0, .7, 1.2), mat('RB_Plank', 0xffffff, 0, .7, tex='wood_pine_col.jpg'), sh), 1.0)
    box('sh_bench', (2.8, .4, .06), (0, .4, .45), mat('RB_Plank', 0xffffff, 0, .7, tex='wood_pine_col.jpg'), sh)
    for sx in (-1, 1): box(f'sh_bl{sx}', (.06, .35, .45), (sx * 1.2, .4, .225), mat('RB_Wood', 0x6a4a2e, 0, .7), sh)
    plane_uv('timetable', .7, .55, (-1.0, .65, 1.55), mat('RB_TT', 0xffffff, 0, .6, tex=_tex('rb_tt.jpg', (400, 340), bus_fn)), sh)
    sign('stop_name', ['KURO리 정류장'], 1.6, .3, (0, -.75, 2.3), (40, 90, 170), (255, 255, 255), sh, res=(640, 120), emit=0)
    # persimmon tree
    tg = node('persimmon', rt, (-4, 3.5, 0))
    cyl('ps_trunk', .22, 2.2, (0, 0, 0), mat('RB_Bark', 0x4a3a2a, 0, .9), tg, 10, r2=.14)
    crown = node('ps_crown', tg, (0, 0, 2.0))
    for k in range(6):
        a = k * PI / 3; stick(f'ps_br{k}', (0, 0, 0), (1.4 * math.cos(a), 1.4 * math.sin(a), 1.2), .05, mat('RB_Bark', 0x4a3a2a, 0, .9), crown, 6)
    for k in range(110): sphere(f'ps_leaf{k}', rr.uniform(.1, .18), (rr.uniform(-1.6, 1.6), rr.uniform(-1.6, 1.6), rr.uniform(.6, 2.0)), mat('RB_Leaf', 0xb86a2a, 0, .8), crown, 6, 4)
    for k in range(30): sphere(f'ps_fruit{k}', .06, (rr.uniform(-1.5, 1.5), rr.uniform(-1.5, 1.5), rr.uniform(.6, 2.0)), mat('RB_Persimmon', 0xf06a14, 0, .3, coat=.5), crown, 8, 6)
    for k in range(14):
        uv_box(box(f'stone{k}', (.6, .5, .45), (-9 + k * .62, 4.6, .22 + (k % 2) * .05), mat('RB_Stone', 0xffffff, 0, .9, tex='concrete_col.jpg'), rt, rot=(0, 0, rr.uniform(-.1, .1))), .6)
    stick('vsign_p', (8, 1.0, 0), (8, 1.0, 2.0), .05, mat('RB_Wood', 0x6a4a2e, 0, .7), rt, 6)
    sign('vsign', ['KURO리', '살기 좋은 마을'], 1.2, .5, (8, .97, 1.8), (240, 230, 200), (80, 50, 30), rt, res=(480, 200), emit=0)
    for k in range(5):
        x = -24 + k * 12
        stick(f'pole{k}', (x, .8, 0), (x, .8, 8), .1, mat('RB_Pole', 0x8a8a86, 0, .8), rt, 8)
        box(f'pole{k}_x', (.1, 1.4, .1), (x, .8, 7.6), mat('RB_Pole', 0x8a8a86, 0, .8), rt)
        if k < 4:
            for sy in (-.6, .6): stick(f'wire{k}{sy}', (x, .8 + sy, 7.6), (x + 12, .8 + sy, 7.6), .008, M_blackmatte(), rt, 3)
    for k in range(6):
        a = k * PI / 5; box(f'hill{k}', (30, 10, 14), (-40 + k * 18, 35 + rr.uniform(0, 8), -2 + rr.uniform(0, 4)), mat('RB_Hill', 0x5a7a4a, 0, .9), rt, rot=(0, .5 + rr.uniform(-.1, .1), rr.uniform(-.3, .3)))
    # bus
    bus = node('bus', rt, (-40, -3.0, 0))
    rbox('bus_body', (9.0, 2.4, 2.6), (0, 0, 1.6), mat('RB_Bus', 0x3aa86a, .2, .35, coat=.6), bus, .15)
    box('bus_band', (9.02, 2.42, .3), (0, 0, 1.2), mat('RB_BusW', 0xf4f4f0, .2, .35), bus)
    for k in range(6): box(f'bus_win{k}', (1.2, 2.44, .8), (-3.2 + k * 1.35, 0, 2.2), mat('RB_BusWin', 0x1a2430, .3, .05, coat=1), bus)
    box('bus_ws', (.05, 2.2, 1.0), (4.52, 0, 2.1), mat('RB_BusWin', 0x1a2430, .3, .05, coat=1), bus)
    sign('bus_route', ['3  읍내'], 1.4, .3, (4.53, 0, 2.75), (20, 20, 20), (255, 180, 40), bus, res=(560, 120), emit=1.5, rot=(0, 0, PI / 2))
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'bus_w{sx}{sy}', .5, .3, (sx * 3.0, sy * 1.1, .5), M_blackmatte(), bus, 18, rot=(PI / 2, 0, 0))
    gl = node('crows', rt)
    crows = []
    for k in range(5):
        c = node(f'crow{k}', gl, (0, 0, 0))
        sphere(f'crow{k}_b', .12, (0, 0, 0), M_blackmatte(), c, 8, 6, scale=(1.8, .8, .8))
        for sy in (-1, 1): box(f'crow{k}_w{sy}', (.25, .5, .015), (0, sy * .28, .03), M_blackmatte(), c, rot=(sy * .3, 0, 0))
        crows.append(c)
    lights = node('lights', rt)
    box('sh_lamp', (.3, .3, .03), (3, 1.6, 2.45), glow('RB_Lamp', 0xffe0b0, 25), lights)
    lights.scale = OFF
    D_ = 8.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(bus, 'bus', 'location', [(0, (-40, -3.0, 0)), (5.0, (2.0, -3.0, 0)), (D_, (2.0, -3.0, 0))])
    clip(crown, 'wind', 'rotation_euler', [(i / 10, (.03 * math.sin(i / 10 * 1.6), .02 * math.cos(i / 10 * 1.3), 0)) for i in range(81)])
    clip(rice, 'wind', 'location', [(i / 10, (.04 * math.sin(i / 10 * 2), .03 * math.cos(i / 10 * 1.7), 0)) for i in range(81)])
    for k, c in enumerate(crows):
        kk = []; rk = []
        for i in range(41):
            t = i / 5; x = -30 + t * 7 + k * 2.5
            kk.append((t, (x, 12 + k * 1.5 + math.sin(t + k), 10 + k * .6 + .5 * math.sin(t * 2 + k)))); rk.append((t, (.3 * math.sin(t * 4 + k), 0, 0)))
        clip(c, 'crows', 'location', kk); clip(c, 'crows', 'rotation_euler', rk)
    return rt

for f in (wedding_lobby, rural_bus): f.keep_origin = True
ASSETS = {'ka_set_wedding_lobby': wedding_lobby, 'ka_set_rural_bus': rural_bus}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
