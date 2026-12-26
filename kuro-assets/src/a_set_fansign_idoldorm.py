"""Sets: an idol fan-signing event and an idol group's dorm living room.
ka_set_fan_sign: KURO 엔터 팬사인회 (16 x 10 m event hall): a long draped signing table with five member nameplates,
  markers and albums, a backdrop wall with the group logo and album art, hanging banners, a rope queue for fans,
  a gift table piled with presents and flowers, staff stanchions and phone-light flashes.  Clips: 'illuminate',
  'sign' (a marker signs an album), 'banners' (the banners sway), 'flash' (fans' phone flashes).
ka_set_idol_dorm: KURO 숙소 거실 (8 x 6 m): sectional sofas with plush toys, a TV with a game console and pads, a low
  table with a ramyeon pot and bowls, a trophy and award shelf, a shoe pile by the entry, a laundry rack with stage
  clothes, a practice schedule whiteboard and a ring light.  Clips: 'illuminate', 'tv' (the TV game screen
  changes), 'steam' (steam rises from the pot), 'laundry' (the clothes on the rack sway).
All names fictional.  run: python3 a_set_fansign_idoldorm.py [name ...]"""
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
MEMBERS = ('하루', '유진', '도윤', '세아', '리온')

def backdrop_fn(im, d):
    W, H_ = im.size
    for y in range(H_): t = y / H_; d.line([(0, y), (W, y)], fill=(int(250 - 60 * t), int(170 - 40 * t), int(210 - 10 * t)))
    rr = random.Random(2031)
    for _ in range(40):
        x, y, r = rr.uniform(0, W), rr.uniform(0, H_), rr.uniform(10, 60); d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255), width=3)
    d.text((W / 2, H_ * .3), 'KURO STARZ', font=ImageFont.truetype(FK, 160), fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, H_ * .52), '2nd Mini Album  [ 별빛 노트 ]', font=ImageFont.truetype(FK, 70), fill=(255, 250, 240), anchor='mm')
    d.text((W / 2, H_ * .72), 'FAN SIGN EVENT', font=ImageFont.truetype(FK, 80), fill=(90, 40, 110), anchor='mm')

def fan_sign(rt):
    X0, X1, Y0, Y1, H = -8, 8, -5, 5, 4.2
    rr = random.Random(203)
    uv_box(box('floor', (16, 10, .04), (0, 0, -.02), mat('FS_Floor', 0xffffff, 0, .3, tex=_tex('fs_floor.jpg', (512, 512), tile_tex((180, 176, 184), (160, 156, 164), 2)), coat=.6), rt), 2.0)
    box('ceiling', (16, 10, .04), (0, 0, H + .02), mat('FS_Ceil', 0x2a2a30, 0, .8), rt)
    wm = mat('FS_Wall', 0xe8e4ec, 0, .7)
    for nm, a, b in (('w_back', (X0, Y1), (X1, Y1)), ('w_left', (X0, Y0), (X0, Y1)), ('w_right', (X1, Y0), (X1, Y1)), ('w_front', (X0, Y0), (X1, Y0))):
        wall(nm, a, b, rt, [], z1=H, m=wm, t=.2)
    plane_uv('backdrop', 10, 3.4, (0, Y1 - .11, 2.1), mat('FS_Back', 0xffffff, 0, .6, tex=_tex('fs_back.jpg', (2000, 680), backdrop_fn), emit=0xffffff, emit_s=.4, emit_tex=True), rt)
    # table
    box('table', (8, .9, .75), (0, 2.6, .375), mat('FS_Table', 0xf8f8fa, 0, .5), rt)
    box('drape', (8.05, .02, .74), (0, 2.14, .37), mat('FS_Drape', 0xd8a8e0, 0, .8), rt)
    sign('drape_logo', ['KURO STARZ'], 3.0, .3, (0, 2.12, .45), (216, 168, 224), (255, 255, 255), rt, res=(1200, 120), emit=0)
    pens = []
    for k, nm in enumerate(MEMBERS):
        x = -3.2 + k * 1.6
        sign(f'plate{k}', [nm], .5, .16, (x, 2.2, .86), (40, 30, 50), (255, 255, 255), rt, res=(250, 80), emit=0, rot=(-.4, 0, 0))
        g = node(f'chair{k}', rt, (x, 3.35, 0), (0, 0, 0))
        rbox(f'ch{k}_s', (.45, .45, .06), (0, 0, .46), mat('FS_Chair', 0xf4f4f6, 0, .5), g, .03)
        rbox(f'ch{k}_b', (.45, .06, .5), (0, .22, .75), mat('FS_Chair', 0xf4f4f6, 0, .5), g, .03)
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'ch{k}_l{sx}{sy}', (sx * .19, sy * .19, 0), (sx * .19, sy * .19, .44), .012, M_chrome(), g, 6)
        for a in range(3): rbox(f'album{k}{a}', (.22, .22, .02), (x - .3 + a * .02, 2.6, .76 + a * .02), mat(f'FS_Alb{a}', (0xf8c8e0, 0xc8d8f8, 0xf8f0d0)[a], 0, .4, coat=.4), rt, .005)
        rbox(f'open_album{k}', (.4, .26, .015), (x + .1, 2.45, .76), mat('FS_AlbOpen', 0xfaf6f0, 0, .5), rt, .004)
        pg = node(f'pen{k}', rt, (x + .1, 2.45, .78))
        cyl(f'pen{k}_b', .008, .14, (0, 0, 0), mat(f'FS_Pen{k % 3}', (0xd8402a, 0x2a2a2a, 0x2a5ad8)[k % 3], 0, .4), pg, 8, rot=(.6, 0, 0))
        pens.append(pg)
        cyl(f'cup{k}', .04, .12, (x + .45, 2.75, .75), mat('FS_Cup', 0xf4f4f0, 0, .4), rt, 12)
    # banners
    banners = []
    for k in range(4):
        x = -6 + k * 4
        bg = node(f'banner{k}', rt, (x, 0, H - .1))
        stick(f'bn{k}_rod', (-.6, 0, 0), (.6, 0, 0), .015, M_satin(), bg, 6)
        plane_uv(f'bn{k}_p', 1.2, 2.2, (0, 0, -1.1), mat(f'FS_Banner{k}', (0xf8b8d8, 0xb8d0f8, 0xf8e0a0, 0xc8f0d8)[k], 0, .7, double=True), bg)
        sign(f'bn{k}_t', [MEMBERS[k], 'LOVE'], .9, .6, (0, -.01, -1.0), (255, 255, 255), (80, 40, 100), bg, res=(360, 240), emit=0)
        banners.append(bg)
    # queue
    for q in range(10):
        x = -6 + q * 1.3
        stick(f'qp{q}', (x, -.6, 0), (x, -.6, .95), .025, M_chrome(), rt, 8)
        cyl(f'qb{q}', .15, .02, (x, -.6, 0), M_chrome(), rt, 16)
        if q < 9: stick(f'qr{q}', (x, -.6, .9), (x + 1.3, -.6, .9), .02, mat('FS_Rope', 0x8a2a5a, 0, .6), rt, 6)
    # gift table
    rbox('gift_tbl', (2.4, .8, .75), (X1 - 1.6, -3.5, .375), mat('FS_Gift', 0xf4f0f4, 0, .5), rt, .02)
    for k in range(10):
        c = (0xf86a8a, 0x6aa8f8, 0xf8d040, 0xa86af8, 0x6ad8a8)[k % 5]
        rbox(f'gift{k}', (rr.uniform(.2, .4), rr.uniform(.2, .35), rr.uniform(.15, .3)), (X1 - 2.5 + (k % 5) * .4, -3.6 + (k // 5) * .3, .85 + (k // 5) * .05), mat(f'FS_GiftB{k % 5}', c, 0, .4, coat=.4), rt, .02)
    for k in range(6): sphere(f'bouq{k}', .08, (X1 - .8 + rr.uniform(-.1, .1), -3.3, 1.0 + rr.uniform(0, .15)), mat(f'FS_Fl{k % 2}', (0xf04a6a, 0xf8f0f0)[k % 2], 0, .7), rt, 8, 6)
    sign('gift_sign', ['선물 보관함'], 1.0, .25, (X1 - 1.6, -3.92, 1.0), (244, 240, 244), (90, 40, 110), rt, res=(400, 100), emit=0)
    fl = node('flashes', rt)
    flashes = []
    for k in range(10):
        f = node(f'flash{k}', fl, (rr.uniform(-6, 5), rr.uniform(-4.2, -1.2), rr.uniform(1.4, 1.8))); sphere(f'flash{k}_s', .03, (0, 0, 0), glow('FS_Flash', 0xffffff, 150), f, 6, 4); f.scale = OFF; flashes.append(f)
    lights = node('lights', rt)
    for x in (-5, -2.5, 0, 2.5, 5): cyl(f'spot{x}', .15, .04, (x, 1.5, H - .05), glow('FS_Spot', 0xfff2e8, 40), lights, 16)
    for x in (-5, 0, 5): cyl(f'house{x}', .2, .03, (x, -2.5, H - .04), glow('FS_House', 0xf0f0ff, 20), lights, 16)
    lights.scale = OFF
    D_ = 5.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    p0 = pens[2]; x0, y0, z0 = p0.location
    clip(p0, 'sign', 'location', [(i / 10, (x0 + .08 * math.sin(i / 10 * 9), y0 + .04 * math.sin(i / 10 * 13), z0)) for i in range(31)] + [(D_, (x0, y0, z0))])
    for k, bg in enumerate(banners): clip(bg, 'banners', 'rotation_euler', [(i / 10, (.06 * math.sin(i / 10 * 1.8 + k), 0, .04 * math.sin(i / 10 * 1.3 + k))) for i in range(51)])
    for f in flashes:
        ks = [(0, OFF)]
        for t in sorted(rr.uniform(.3, 4.6) for _ in range(3)): ks += [(t, OFF), (t + .02, (1, 1, 1)), (t + .07, OFF)]
        ks.append((D_, OFF2)); clip(f, 'flash', 'scale', ks)
    return rt

def game_fn(k):
    def fn(im, d):
        W, H_ = im.size
        if k == 0:
            for y in range(H_): t = y / H_; d.line([(0, y), (W, y)], fill=(int(60 + 80 * t), int(140 + 60 * t), 255))
            d.rectangle([0, H_ * .75, W, H_], fill=(70, 170, 70))
            for x in (W * .3, W * .65): d.rectangle([x - 30, H_ * .6, x + 30, H_ * .75], fill=(230, 80, 80))
            d.text((W / 2, 60), 'P1  3  :  2  P2', font=ImageFont.truetype(FK, 60), fill=(255, 255, 255), anchor='mm')
        else:
            d.rectangle([0, 0, W, H_], fill=(20, 20, 40))
            d.text((W / 2, H_ / 2), 'P1 WIN!', font=ImageFont.truetype(FK, 140), fill=(255, 220, 60), anchor='mm')
    return fn

def board_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 250, 248)); f = ImageFont.truetype(FK, 34)
    d.text((20, 20), '이번 주 스케줄', font=ImageFont.truetype(FK, 44), fill=(30, 30, 30))
    for i, (dday, t) in enumerate((('월', '안무 연습 10시'), ('화', '음악방송 사녹'), ('수', '팬사인회'), ('목', '라디오'), ('금', '보컬 레슨'), ('토', 'OFF !!'))):
        d.text((30, 90 + i * 50), f'{dday}  {t}', font=f, fill=(200, 40, 60) if dday == '토' else (40, 40, 120))

def idol_dorm(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 2.6
    rr = random.Random(2032)
    uv_box(box('floor', (8, 6, .04), (0, 0, -.02), mat('ID_Floor', 0xffffff, 0, .4, tex='wood_pine_col.jpg', coat=.5), rt), 1.2)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), mat('ID_Ceil', 0xf4f4f2, 0, .9), rt)
    wm = mat('ID_Wall', 0xf2efe8, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), [(.5, 1.5, 0, 2.1)]), ('w_right', (X1, Y0), (X1, Y1), [(1.5, 4.5, .8, 2.2)]), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('night', (.02, 4, 2), (X1 + 2, 0, 1.4), glow('ID_Night', 0x2a3a6a, 1.5), rt)
    rug = box('rug', (3.0, 2.2, .015), (0, -.2, .008), mat('ID_Rug', 0xd8c8e8, 0, .9), rt)
    # sectional
    sofa = mat('ID_Sofa', 0x8a9aaa, 0, .8)
    for q, (x, y, w, rz) in enumerate(((0, -1.9, 3.0, 0), (-2.1, -.6, 2.0, -PI / 2))):
        g = node(f'sofa{q}', rt, (x, y, 0), (0, 0, rz))
        rbox(f'sofa{q}_seat', (w, .9, .42), (0, 0, .22), sofa, g, .08)
        rbox(f'sofa{q}_back', (w, .25, .45), (0, -.35, .65), sofa, g, .08)
    for k in range(5):
        c = (0xf8d0a0, 0xf8a0c0, 0xa0d0f8, 0xf8f0a0, 0xc0a080)[k]
        pg = node(f'plush{k}', rt, (-1.2 + k * .6, -1.8, .5))
        sphere(f'pl{k}_b', .14, (0, 0, .1), mat(f'ID_Plush{k}', c, 0, .9), pg, 12, 8)
        sphere(f'pl{k}_h', .11, (0, 0, .3), mat(f'ID_Plush{k}', c, 0, .9), pg, 12, 8)
        for sx in (-1, 1): sphere(f'pl{k}_e{sx}', .04, (sx * .07, 0, .4), mat(f'ID_Plush{k}', c, 0, .9), pg, 8, 6)
        for sx in (-1, 1): sphere(f'pl{k}_eye{sx}', .012, (sx * .04, -.1, .32), M_blackgloss(), pg, 6, 4)
    # TV + console
    box('tv_stand', (2.2, .45, .45), (0, Y1 - .3, .225), mat('ID_Stand', 0xf4f2ee, 0, .5), rt)
    box('tv', (1.8, .06, 1.02), (0, Y1 - .2, 1.15), M_blackgloss(), rt)
    tvs = [plane_uv(f'tv_scr{k}', 1.72, .96, (0, Y1 - .235, 1.15), mat(f'ID_TV{k}', 0xffffff, 0, .3, tex=_tex(f'id_tv{k}.jpg', (960, 540), game_fn(k)), emit=0xffffff, emit_s=1.4, emit_tex=True), rt) for k in range(2)]
    rbox('console', (.3, .2, .06), (.6, Y1 - .3, .48), mat('ID_Console', 0xf4f4f6, 0, .4), rt, .02)
    for k in range(2): rbox(f'pad{k}', (.15, .08, .03), (-.3 + k * .5, -.2, .44), mat(f'ID_Pad{k}', (0x2a2a2a, 0xf4f4f6)[k], 0, .4), rt, .02, rot=(0, 0, .3 * k))
    # low table w/ ramyeon
    rbox('ltable', (1.2, .7, .05), (0, -.2, .38), M_walnut(), rt, .02)
    for sx in (-1, 1): box(f'lt_leg{sx}', (.05, .6, .35), (sx * .55, -.2, .175), M_walnut(), rt)
    lathe('pot', [(.0, 0), (.16, 0), (.17, .12), (.18, .13)], (0, -.2, .405), mat('ID_Pot', 0xd8a030, .7, .3), rt, 20, close_top=False)
    for sx in (-1, 1): box(f'pot_h{sx}', (.06, .03, .02), (sx * .2, -.2, .52), mat('ID_Pot', 0xd8a030, .7, .3), rt)
    cyl('noodles', .155, .02, (0, -.2, .5), mat('ID_Noodle', 0xd8803a, 0, .4), rt, 20)
    for k in range(3):
        a = k * 2 * PI / 3 + .5
        lathe(f'bowl{k}', [(.0, 0), (.06, 0), (.09, .06)], (.4 * math.cos(a), -.2 + .25 * math.sin(a), .405), mat('ID_Bowl', 0xf4f4f0, 0, .3), rt, 16, close_top=False)
        for j in range(2): stick(f'chop{k}{j}', (.4 * math.cos(a) + .1, -.2 + .25 * math.sin(a) + j * .02, .42), (.4 * math.cos(a) - .12, -.2 + .25 * math.sin(a) + j * .02, .42), .004, mat('ID_Chop', 0xc8a060, 0, .5), rt, 4)
    steam = node('steam', rt, (0, -.2, .55))
    for k in range(4): sphere(f'steam{k}', .03 + k * .012, (rr.uniform(-.05, .05), rr.uniform(-.05, .05), k * .08), mat('ID_Steam', 0xffffff, 0, .9, alpha=.04), steam, 8, 6)
    # trophy shelf
    box('shelf', (1.6, .35, 1.8), (X0 + .25, 1.6, .9), mat('ID_Shelf', 0xf4f2ee, 0, .5), rt, rot=(0, 0, PI / 2))
    for lv in range(3):
        for k in range(3):
            y = 1.1 + k * .45; z = .55 + lv * .55
            if (lv + k) % 2 == 0:
                cyl(f'tro{lv}{k}', .04, .2, (X0 + .25, y, z), mat('ID_Gold', 0xd8b060, 1, .25), rt, 12)
                lathe(f'tro{lv}{k}_cup', [(.02, 0), (.08, .12)], (X0 + .25, y, z + .2), mat('ID_Gold', 0xd8b060, 1, .25), rt, 16, close_top=False)
            else:
                box(f'award{lv}{k}', (.05, .2, .28), (X0 + .25, y, z + .14), mat('ID_Glass', 0xd8eef8, 0, .03, alpha=.4), rt)
    # entry shoes + laundry rack + whiteboard + ring light
    for k in range(10):
        rbox(f'shoe{k}', (.28, .1, .1), (X0 + .5 + rr.uniform(0, .8), -2.6 + rr.uniform(-.2, .3), .05), mat(f'ID_Shoe{k % 4}', (0xf4f4f4, 0x2a2a2a, 0xd84a4a, 0x4a6ad8)[k % 4], 0, .5), rt, .04, rot=(0, 0, rr.uniform(0, PI)))
    lr = node('rack', rt, (2.8, -2.2, 0))
    for sx in (-1, 1): stick(f'rk_l{sx}', (sx * .6, 0, 0), (sx * .6, 0, 1.4), .015, M_satin(), lr, 6)
    stick('rk_bar', (-.6, 0, 1.4), (.6, 0, 1.4), .012, M_satin(), lr, 6)
    clothes = node('clothes', lr, (0, 0, 1.4))
    for k in range(5):
        c = (0xf8f8f8, 0x1a1a1a, 0xd8c0f0, 0xf0d040, 0x2a4a8a)[k]
        box(f'cloth{k}', (.18, .02, .7), (-.45 + k * .22, 0, -.38), mat(f'ID_Cloth{k}', c, 0, .7, coat=.2 if k == 3 else 0), clothes)
    plane_uv('wboard', 1.2, .8, (1.5, Y1 - .07, 1.5), mat('ID_WB', 0xffffff, 0, .4, tex=_tex('id_wb.jpg', (600, 400), board_fn)), rt)
    stick('ring_pole', (-2.8, 2.2, 0), (-2.8, 2.2, 1.6), .015, M_blackmatte(), rt, 6)
    torus('ring', .22, .025, (-2.8, 2.2, 1.75), glow('ID_Ring', 0xfff4f0, 6), rt, 32, 6, rot=(PI / 2, 0, -.6))
    lights = node('lights', rt)
    for x in (-1.5, 1.5): cyl(f'dl{x}', .12, .03, (x, 0, H - .03), glow('ID_DL2', 0xffecd8, 45), lights, 16)
    lights.scale = OFF
    D_ = 5.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(tvs[0], 'tv', 'scale', [(0, (1, 1, 1)), (2.5, (1, 1, 1)), (2.55, OFF), (D_, OFF2)])
    tvs[1].scale = OFF
    clip(tvs[1], 'tv', 'scale', [(0, OFF), (2.5, OFF), (2.55, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(steam, 'steam', 'location', [(0, (0, -.2, .55)), (D_, (0, -.2, .75))], linear=True)
    clip(clothes, 'laundry', 'rotation_euler', [(i / 10, (.05 * math.sin(i / 10 * 2.0), 0, 0)) for i in range(51)])
    return rt

for f in (fan_sign, idol_dorm): f.keep_origin = True
ASSETS = {'ka_set_fan_sign': fan_sign, 'ka_set_idol_dorm': idol_dorm}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
