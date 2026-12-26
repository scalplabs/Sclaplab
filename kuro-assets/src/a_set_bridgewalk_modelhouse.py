"""Sets: a river bridge walkway at night and an apartment sales gallery (model house).
ka_set_bridge_walk: KURO대교 pedestrian walkway (40 m): deck with tiled path and bike lane, steel railings, lamp posts,
  steel arch ribs overhead, the road beside it with lane lines and passing light streaks, the river far below and a
  night skyline panorama.  Clips: 'illuminate', 'traffic' (head/tail-light streaks pass), 'lamps' (the lamp posts
  turn on one by one), 'boat' (a cruise boat passes under).
ka_set_model_house: KURO 더 퍼스트 시티 분양 홍보관 (16 x 12 m): a glass-covered diorama of the apartment complex,
  a reception desk with the logo wall, consultation tables, unit plan boards, a big promo screen, rope stanchions,
  congratulation flower stands and a pamphlet rack.  Clips: 'illuminate', 'diorama' (the model's windows light up),
  'screen' (the promo screen changes), 'spin' (the diorama turntable rotates).
All names fictional.  run: python3 a_set_bridgewalk_modelhouse.py [name ...]"""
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

def skyline_fn(im, d):
    W, H_ = im.size; rr = random.Random(1911)
    for y in range(H_):
        t = y / H_; d.line([(0, y), (W, y)], fill=(int(8 + 22 * t), int(10 + 20 * t), int(30 + 30 * t)))
    base = int(H_ * .78)
    for _ in range(140):
        w = rr.randint(18, 70); h = rr.randint(30, 260); x = rr.randint(0, W)
        d.rectangle([x, base - h, x + w, base], fill=(14, 16, 26))
        for yy in range(base - h + 6, base - 4, 9):
            for xx in range(x + 4, x + w - 4, 8):
                if rr.random() < .35: d.rectangle([xx, yy, xx + 3, yy + 4], fill=rr.choice([(255, 220, 150), (240, 240, 255), (255, 200, 120)]))
    for _ in range(6):
        x = rr.randint(0, W); d.rectangle([x, base - 330, x + 50, base], fill=(20, 22, 34))
        d.rectangle([x + 22, base - 360, x + 28, base - 330], fill=(255, 60, 60))
    d.rectangle([0, base, W, H_], fill=(6, 8, 16))
    for _ in range(400):
        x = rr.randint(0, W); y = rr.randint(base, H_); d.line([(x, y), (x + rr.randint(4, 30), y)], fill=rr.choice([(120, 90, 50), (70, 70, 110), (110, 80, 40)]))

def bridge_walk(rt):
    L = 40.0
    rr = random.Random(191)
    deck = mat('BW_Deck', 0xffffff, 0, .7, tex=_tex('bw_deck.jpg', (512, 512), tile_tex((120, 104, 96), (90, 80, 74), 6)))
    uv_box(box('walk', (L, 2.4, .2), (0, 0, -.1), deck, rt), 1.0)
    uv_box(box('bike', (L, 1.6, .2), (0, 2.0, -.1), mat('BW_Bike', 0x2a6a4a, 0, .7, tex='asphalt_col.jpg'), rt), 3.0)
    for q in range(16): box(f'bike_dash{q}', (1.2, .08, .004), (-18.5 + q * 2.5, 2.0, .002), mat('BW_White', 0xf0f0ec, 0, .6), rt)
    uv_box(box('road', (L, 10, .2), (0, 8.6, -.06), mat('BW_Road', 0xffffff, 0, .75, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg'), rt), 4.0)
    for lane in (6.1, 8.6, 11.1):
        for q in range(14): box(f'lane{lane}{q}', (1.6, .1, .004), (-18 + q * 3, lane, .042), mat('BW_White', 0xf0f0ec, 0, .6), rt)
    box('curb', (L, .3, .35), (0, 3.0, .07), mat('BW_Curb', 0x8a8a86, 0, .7), rt)
    box('under', (L, 15, 1.2), (0, 6, -.8), mat('BW_Under', 0x4a4e52, .2, .6), rt)
    steel = mat('BW_Steel', 0x9aa4ac, .7, .35)
    # railing on outer side
    stick('rail_top', (-L / 2, -1.25, 1.2), (L / 2, -1.25, 1.2), .04, steel, rt, 8)
    stick('rail_mid', (-L / 2, -1.25, .6), (L / 2, -1.25, .6), .02, steel, rt, 6)
    for q in range(81): stick(f'baluster{q}', (-L / 2 + q * .5, -1.25, 0), (-L / 2 + q * .5, -1.25, 1.2), .012, steel, rt, 6)
    box('rail_kick', (L, .08, .15), (0, -1.25, .075), steel, rt)
    # arch ribs
    for q in range(5):
        x = -16 + q * 8
        for sy in (-1.6, 14.0):
            stick(f'col{q}{sy}', (x, sy, 0), (x, sy, 6.5), .18, mat('BW_Arch', 0x6a8aa8, .6, .35), rt, 10)
        stick(f'beam{q}', (x, -1.6, 6.5), (x, 14.0, 6.5), .16, mat('BW_Arch', 0x6a8aa8, .6, .35), rt, 10)
    stick('chord', (-L / 2, -1.6, 6.5), (L / 2, -1.6, 6.5), .2, mat('BW_Arch', 0x6a8aa8, .6, .35), rt, 10)
    for q in range(20): stick(f'hanger{q}', (-19 + q * 2, -1.6, 1.2), (-19 + q * 2, -1.6, 6.4), .025, steel, rt, 6)
    # lamp posts
    lamps = []
    for q in range(9):
        x = -16 + q * 4
        stick(f'lp{q}', (x, -1.05, 0), (x, -1.05, 4.2), .06, mat('BW_Pole', 0x3a3e44, .5, .4), rt, 8)
        stick(f'lp{q}_arm', (x, -1.05, 4.2), (x, -.3, 4.4), .04, mat('BW_Pole', 0x3a3e44, .5, .4), rt, 6)
        box(f'lp{q}_head', (.5, .25, .12), (x, -.25, 4.4), mat('BW_Head', 0x2a2e34, .5, .4), rt)
        l = node(f'lamp{q}', rt, (x, -.25, 4.33)); box(f'lamp{q}_g', (.42, .2, .02), (0, 0, 0), glow('BW_Lamp', 0xffd8a0, 40), l); lamps.append(l)
        box(f'led{q}', (3.6, .03, .03), (x + 2, -1.21, 1.18), glow('BW_LED', 0x9ad8ff, 6), rt)
    # river + skyline + boat
    box('river', (300, 200, .02), (0, -80, -18), mat('BW_River', 0x0a1424, .2, .05, coat=1), rt)
    sky = plane_uv('skyline', 260, 70, (0, -120, 12), mat('BW_Sky', 0xffffff, 0, .8, tex=_tex('bw_skyline.jpg', (2048, 560), skyline_fn), emit=0xffffff, emit_s=1.0, emit_tex=True), rt, rot=(0, 0, PI))
    for q in range(60):
        x = rr.uniform(-120, 120); box(f'refl{q}', (rr.uniform(.3, .8), rr.uniform(2, 5), .01), (x, rr.uniform(-110, -50), -17.98), glow(rr.choice(('BW_ReflA', 'BW_ReflB')), rr.choice((0xc08850, 0x7080c0)), .6), rt)
    boat = node('boat', rt, (-60, -30, -18))
    rbox('boat_hull', (14, 4, 1.6), (0, 0, .8), mat('BW_Hull', 0xf4f4f0, .2, .4), boat, .4)
    rbox('boat_deck', (9, 3.4, 1.6), (0, 0, 2.4), mat('BW_Cabin', 0x2a3a5a, .2, .1), boat, .2)
    for q in range(8): box(f'boat_win{q}', (.8, .02, .6), (-3.8 + q * 1.1, -1.71, 2.5), glow('BW_BoatWin', 0xffe0a0, 6), boat)
    for q in range(12): sphere(f'boat_bulb{q}', .08, (-5.5 + q, -1.8, 3.35), glow('BW_Bulb', 0xfff0c0, 20), boat, 6, 4)
    # traffic streaks
    traffic = []
    for k in range(6):
        lane = (6.1 + 1.25, 8.6 + 1.25, 6.1 - 1.25 + 2.5, 11.1 - 1.25, 11.1 + 1.25, 8.6 - 1.25)[k]
        tg = node(f'car{k}', rt, (-30 - k * 7, lane, 0))
        rbox(f'car{k}_body', (4.2, 1.8, .9), (0, 0, .6), mat(f'BW_Car{k % 3}', (0x1a1a1e, 0xd8d8dc, 0x6a1a1a)[k % 3], .5, .25, coat=1), tg, .2)
        rbox(f'car{k}_cab', (2.2, 1.6, .5), (-.2, 0, 1.25), mat('BW_CarGlass', 0x10161e, .3, .05, coat=1), tg, .15)
        for sy in (-.6, .6):
            box(f'car{k}_hl{sy}', (.05, .3, .12), (2.11, sy, .7), glow('BW_HL', 0xf8f8ff, 30), tg)
            box(f'car{k}_tl{sy}', (.05, .3, .12), (-2.11, sy, .75), glow('BW_TL', 0xff2010, 15), tg)
        box(f'car{k}_streak', (9, .5, .05), (-6.6, 0, .7), glow('BW_Streak', 0xff5030, 3, ), tg)
        traffic.append((tg, k))
    lights = node('lights', rt)
    for q in range(5): box(f'amb{q}', (.4, .4, .02), (-16 + q * 8, 8.6, 6.3), glow('BW_Amb', 0xa8b8d8, 30), lights)
    lights.scale = OFF
    D_ = 8.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for l, q in zip(lamps, range(9)):
        t0 = .5 + q * .35; l.scale = OFF
        clip(l, 'lamps', 'scale', [(0, OFF), (t0, OFF), (t0 + .05, (1, 1, 1)), (D_, (1, 1, 1))])
    for tg, k in traffic:
        x0 = tg.location.x
        clip(tg, 'traffic', 'location', [(0, (x0, tg.location.y, 0)), (D_, (x0 + 90, tg.location.y, 0))], linear=True)
    clip(boat, 'boat', 'location', [(0, (-60, -30, -18)), (D_, (40, -30, -18))], linear=True)
    return rt

def promo_fn(k):
    def fn(im, d):
        W, H_ = im.size
        cols = ((24, 40, 70), (60, 40, 30))[k]
        for y in range(H_): t = y / H_; d.line([(0, y), (W, y)], fill=tuple(int(c * (1 - .5 * t)) for c in cols))
        if k == 0:
            d.text((W / 2, H_ * .35), 'KURO 더 퍼스트 시티', font=ImageFont.truetype(FK, 90), fill=(255, 230, 170), anchor='mm')
            d.text((W / 2, H_ * .55), '한강을 품은 프리미엄 2,480세대', font=ImageFont.truetype(FK, 50), fill=(255, 255, 255), anchor='mm')
            d.text((W / 2, H_ * .75), '특별공급 접수 중', font=ImageFont.truetype(FK, 44), fill=(255, 200, 120), anchor='mm')
        else:
            d.text((W / 2, H_ * .3), '단지 내 커뮤니티', font=ImageFont.truetype(FK, 80), fill=(255, 255, 255), anchor='mm')
            for j, t_ in enumerate(('실내 수영장', '골프 연습장', '키즈 카페', '스카이 라운지')):
                d.text((W * (.15 + j * .233), H_ * .62), t_, font=ImageFont.truetype(FK, 40), fill=(255, 220, 160), anchor='mm')
    return fn

def plan_fn(t):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(248, 246, 240)); f = ImageFont.truetype(FK, 30)
        d.rectangle([0, 0, W, 70], fill=(40, 50, 70)); d.text((W / 2, 35), t, font=ImageFont.truetype(FK, 40), fill=(255, 255, 255), anchor='mm')
        rr = random.Random(t)
        x0, y0, x1, y1 = 60, 110, W - 60, H_ - 60
        d.rectangle([x0, y0, x1, y1], outline=(30, 30, 30), width=6)
        xs = sorted(rr.sample(range(x0 + 80, x1 - 80, 20), 2)); ys = rr.randint(y0 + 120, y1 - 120)
        for x in xs: d.line([(x, y0), (x, y1)], fill=(30, 30, 30), width=4)
        d.line([(x0, ys), (xs[0], ys)], fill=(30, 30, 30), width=4); d.line([(xs[1], ys), (x1, ys)], fill=(30, 30, 30), width=4)
        for (lx, ly, n) in (((x0 + xs[0]) / 2, (y0 + ys) / 2, '침실1'), ((x0 + xs[0]) / 2, (ys + y1) / 2, '침실2'), ((xs[0] + xs[1]) / 2, (y0 + y1) / 2, '거실'), ((xs[1] + x1) / 2, (y0 + ys) / 2, '주방'), ((xs[1] + x1) / 2, (ys + y1) / 2, '욕실')):
            d.text((lx, ly), n, font=f, fill=(90, 90, 90), anchor='mm')
    return fn

def model_house(rt):
    X0, X1, Y0, Y1, H = -8, 8, -6, 6, 5.0
    rr = random.Random(1912)
    uv_box(box('floor', (16, 12, .04), (0, 0, -.02), mat('MH_Floor', 0xffffff, 0, .12, tex=_tex('mh_floor.jpg', (512, 512), tile_tex((236, 232, 226), (214, 210, 204), 2)), coat=1), rt), 2.0)
    box('ceiling', (16, 12, .04), (0, 0, H + .02), mat('MH_Ceil', 0xf4f2ee, 0, .9), rt)
    wm = mat('MH_Wall', 0xece6dc, 0, .6)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(6, 10, 0, 3.0)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.2)
    # logo wall + reception
    box('logo_wall', (6, .1, 3.2), (0, Y1 - .15, 2.4), mat('MH_LogoWall', 0x2a3448, .3, .3), rt)
    sign('logo', ['KURO 더 퍼스트 시티'], 5.0, .7, (0, Y1 - .205, 3.0), (42, 52, 72), (230, 200, 140), rt, res=(1600, 220), emit=1.5)
    sign('logo_sub', ['분양 홍보관'], 2.0, .35, (0, Y1 - .205, 2.35), (42, 52, 72), (240, 240, 240), rt, res=(640, 110), emit=.8)
    rbox('desk', (4.0, .8, 1.05), (0, Y1 - 1.6, .525), mat('MH_Desk', 0xf4f0e8, .1, .2, coat=1), rt, .05)
    box('desk_band', (4.02, .82, .06), (0, Y1 - 1.6, .8), M_chrome(), rt)
    for sx in (-1, 1):
        box(f'desk_mon{sx}', (.5, .03, .32), (sx * 1.0, Y1 - 1.5, 1.3), M_blackgloss(), rt)
        stick(f'desk_mon{sx}_s', (sx * 1.0, Y1 - 1.48, 1.05), (sx * 1.0, Y1 - 1.48, 1.15), .02, M_satin(), rt, 6)
    # diorama
    dg = node('diorama', rt, (0, -.6, 0))
    cyl('dio_base', 2.4, .9, (0, 0, 0), mat('MH_DioBase', 0x1a1e24, .3, .3, coat=1), dg, 48)
    turn = node('dio_turn', dg, (0, 0, .9))
    cyl('dio_ground', 2.25, .04, (0, 0, 0), mat('MH_DioGrass', 0x6a9a5a, 0, .8), turn, 48)
    for q in range(5): box(f'dio_road{q}', (4.2, .16, .01), (0, -1.6 + q * .8, .045), mat('MH_DioRoad', 0x8a8a8a, 0, .7), turn)
    box('dio_river', (4.4, .6, .01), (0, -2.0, .045), mat('MH_DioRiver', 0x5a8ac0, .2, .1, coat=1), turn)
    towers = node('dio_win', turn)
    tm = mat('MH_DioTower', 0xdcdad6, 0, .5)
    for q in range(14):
        a = rr.uniform(0, 2 * PI); r = rr.uniform(.4, 1.7)
        x, y = r * math.cos(a), r * math.sin(a)
        if y < -1.5: continue
        h = rr.uniform(.6, 1.3)
        box(f'dio_t{q}', (.26, .16, h), (x, y, .04 + h / 2), tm, turn, rot=(0, 0, a))
        for f_ in range(int(h / .07)): box(f'dio_t{q}_win{f_}', (.272, .166, .014), (x, y, .1 + f_ * .07), glow('MH_DioWin', 0xffd890, 6), towers, rot=(0, 0, a))
        box(f'dio_t{q}_top', (.27, .17, .03), (x, y, .055 + h), mat('MH_DioRoof', 0x8a9098, .2, .5), turn, rot=(0, 0, a))
    for q in range(26): sphere(f'dio_tree{q}', .05, (rr.uniform(-1.9, 1.9), rr.uniform(-1.4, 1.9), .09), mat('MH_DioTree', 0x3a7a3a, 0, .8), turn, 6, 4)
    box('dio_cover', (5.0, 5.0, 1.6), (0, 0, 1.75), mat('MH_Glass', 0xe8f4f8, 0, .02, alpha=.12, transm=.5), dg)
    for sx in (-1, 1):
        for sy in (-1, 1):
            stick(f'stanch{sx}{sy}', (sx * 3.2, -.6 + sy * 3.2, 0), (sx * 3.2, -.6 + sy * 3.2, .95), .03, M_chrome(), rt, 8)
    for q, (a_, b_) in enumerate((((-3.2, -3.8), (3.2, -3.8)), ((-3.2, 2.6), (3.2, 2.6)))):
        stick(f'rope{q}', (a_[0], a_[1], .88), (b_[0], b_[1], .88), .025, mat('MH_Rope', 0x8a1a2a, 0, .6), rt, 6)
    # plan boards on left wall
    for k, t_ in enumerate(('59㎡ A타입', '84㎡ A타입', '84㎡ B타입', '114㎡ 펜트')):
        plane_uv(f'plan{k}', 1.6, 1.2, (X0 + .11, -3.6 + k * 2.2, 2.0), mat(f'MH_Plan{k}', 0xffffff, 0, .4, tex=_tex(f'mh_plan{k}.jpg', (640, 480), plan_fn(t_))), rt, rot=(0, 0, -PI / 2))
        box(f'plan{k}_spot', (.2, .2, .05), (X0 + .5, -3.6 + k * 2.2, H - .05), glow('MH_Spot', 0xfff0d8, 20), rt)
    # promo screen right wall
    box('scr_bez', (.1, 4.2, 2.4), (X1 - .15, 0, 2.6), M_blackgloss(), rt)
    scr = [plane_uv(f'scr{k}', 4.0, 2.25, (X1 - .205, 0, 2.6), mat(f'MH_Scr{k}', 0xffffff, 0, .3, tex=_tex(f'mh_scr{k}.jpg', (1280, 720), promo_fn(k)), emit=0xffffff, emit_s=1.6, emit_tex=True), rt, rot=(0, 0, PI / 2)) for k in range(2)]
    # consultation tables
    for q, (x, y) in enumerate(((-4.6, -3.6), (-4.6, 2.6), (4.6, -3.6), (5.0, 3.6))):
        cyl(f'ct{q}_top', .55, .04, (x, y, .74), mat('MH_Table', 0xf8f6f0, 0, .2, coat=1), rt, 32)
        stick(f'ct{q}_leg', (x, y, 0), (x, y, .74), .04, M_chrome(), rt, 8)
        cyl(f'ct{q}_foot', .25, .02, (x, y, 0), M_chrome(), rt, 24)
        for j in range(3):
            a = j * 2 * PI / 3 + q
            cx, cy = x + .85 * math.cos(a), y + .85 * math.sin(a)
            g = node(f'ct{q}_ch{j}', rt, (cx, cy, 0), (0, 0, math.atan2(-(x - cx), (y - cy)) + PI))
            rbox(f'ct{q}_ch{j}_s', (.45, .45, .07), (0, 0, .46), mat('MH_Chair', 0x3a4458, 0, .6), g, .03)
            rbox(f'ct{q}_ch{j}_b', (.45, .06, .45), (0, .22, .72), mat('MH_Chair', 0x3a4458, 0, .6), g, .03)
            stick(f'ct{q}_ch{j}_l', (0, 0, 0), (0, 0, .43), .025, M_chrome(), g, 6)
        box(f'ct{q}_pamph', (.21, .3, .01), (x + .1, y, .765), mat('MH_Pamph', 0x2a3448, 0, .5), rt, rot=(0, 0, .3))
    # flower stands
    for q, x in enumerate((-3.4, -4.4, -5.4)):
        g = node(f'wreath{q}', rt, (x, Y0 + .6, 0))
        for sx in (-1, 1): stick(f'wr{q}_leg{sx}', (sx * .35, .2, 0), (0, 0, 1.6), .015, M_walnut(), g, 6)
        stick(f'wr{q}_legb', (0, .5, 0), (0, 0, 1.6), .015, M_walnut(), g, 6)
        torus(f'wr{q}_ring', .42, .1, (0, 0, 1.75), mat(f'MH_Flower{q}', (0xf0e8f0, 0xf8d040, 0xe85a7a)[q], 0, .7), g, 24, 8, rot=(PI / 2, 0, 0))
        sign(f'wr{q}_rib', ['축 분양', f'KURO 건설 {q + 1}'], .2, 1.0, (0, -.08, 1.0), (250, 250, 250), (30, 30, 30), g, res=(80, 400), emit=0, fs=26)
    rbox('rack', (.6, .35, 1.3), (X0 + .5, Y0 + .6, .65), M_walnut(), rt, .02)
    for q in range(4): box(f'rack_p{q}', (.2, .02, .28), (X0 + .35 + (q % 2) * .3, Y0 + .42, .5 + (q // 2) * .5), mat('MH_Pamph', 0x2a3448, 0, .5), rt)
    lights = node('lights', rt)
    for x in (-5, 0, 5):
        for y in (-3.5, 0, 3.5): cyl(f'dl{x}{y}', .14, .03, (x, y, H - .04), glow('MH_DL', 0xfff2dc, 28), lights, 16)
    cyl('dio_spot', 1.4, .03, (0, -.6, H - .04), glow('MH_DioSpot', 0xfff6e8, 10), lights, 32)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    towers.scale = OFF
    clip(towers, 'diorama', 'scale', [(0, OFF), (1.5, OFF), (1.55, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(scr[0], 'screen', 'scale', [(0, (1, 1, 1)), (3.0, (1, 1, 1)), (3.05, OFF), (D_, OFF2)])
    scr[1].scale = OFF
    clip(scr[1], 'screen', 'scale', [(0, OFF), (3.0, OFF), (3.05, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(turn, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, PI / 3))], linear=True)
    return rt

for f in (bridge_walk, model_house): f.keep_origin = True
ASSETS = {'ka_set_bridge_walk': bridge_walk, 'ka_set_model_house': model_house}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
