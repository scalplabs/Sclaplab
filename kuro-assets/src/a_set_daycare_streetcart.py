"""Sets: a daycare classroom and a street snack cart.
ka_set_daycare: KURO 어린이집 해님반 (7 x 5.5 m): a soft play mat, low tables with tiny chairs, a toy corner with
  blocks, a ball pit and a rocking horse, cubby shelves with name tags, an alphabet and weather board, crayon
  drawings on a string, a nap-mat stack, a small slide and a window with paper suns.  Clips: 'illuminate', 'rock'
  (the rocking horse rocks), 'balls' (balls bounce in the pit), 'mobile' (a ceiling mobile turns).
ka_set_street_cart: KURO 분식 street cart (outdoor 10 x 7 m sidewalk): a cart with an awning, a big tteokbokki
  pan, an eomuk broth tray with skewers, a fritter rack, a hotteok griddle, a menu card, paper cups, a gas bottle,
  plastic stools, a street lamp, a bus-stop sign and a tree.  Clips: 'illuminate', 'steam' (broth and pan steam),
  'bubble' (sauce bubbles), 'awning' (the awning flaps).
All names fictional (KURO).  run: python3 a_set_daycare_streetcart.py [name ...]"""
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
BRIGHT = (0xf05a5a, 0xf0a030, 0xf0d840, 0x5ac85a, 0x4a9ae8, 0x9a6ad8)

def mat_fn(im, d):
    W, H_ = im.size; n = 8
    for i in range(n):
        for j in range(n):
            c = ((250, 200, 200), (200, 230, 250), (250, 240, 180), (200, 240, 200))[(i + j) % 4]
            d.rectangle([i * W / n, j * H_ / n, (i + 1) * W / n - 2, (j + 1) * H_ / n - 2], fill=c)

def board_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 248, 236))
    d.text((W / 2, 40), '해님반 · 오늘은 맑음', font=ImageFont.truetype(FK, 40), fill=(220, 100, 40), anchor='mm')
    d.ellipse([W * .08, H_ * .3, W * .28, H_ * .7], fill=(250, 200, 40))
    for i, ch in enumerate('ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'):
        x = W * .35 + (i % 7) * 70; y = H_ * .3 + (i // 7) * 90
        d.rounded_rectangle([x, y, x + 60, y + 70], 10, fill=(200 - i * 5, 220, 250 - i * 6)); d.text((x + 30, y + 35), ch, font=ImageFont.truetype(FK, 40), fill=(40, 40, 60), anchor='mm')
    d.text((W / 2, H_ - 34), '생일 축하해요 · 12월', font=ImageFont.truetype(FK, 30), fill=(200, 60, 120), anchor='mm')

def drawing_fn(k):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(252, 252, 248)); r = random.Random(k)
        d.ellipse([W * .6, 10, W * .9, H_ * .35], fill=(250, 200, 40))
        d.rectangle([W * .2, H_ * .5, W * .5, H_ * .85], fill=r.choice(((240, 120, 120), (120, 160, 240), (120, 200, 120))))
        d.polygon([(W * .15, H_ * .5), (W * .35, H_ * .3), (W * .55, H_ * .5)], fill=(200, 80, 60))
        for _ in range(3): x = r.randint(20, W - 40); d.line([(x, H_ * .9), (x + 10, H_ * .65)], fill=(60, 160, 60), width=4)
    return fn

def daycare(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -2.75, 2.75, 2.6
    rr = random.Random(185)
    uv_box(box('floor', (7, 5.5, .04), (0, 0, -.02), mat('DC_Floor', 0xd8b890, 0, .5, tex='wood_oak_col.jpg', coat=.3), rt), 1.0)
    box('ceiling', (7, 5.5, .04), (0, 0, H + .02), mat('DC_Ceil', 0xf8f6f0, 0, .9), rt)
    wm = mat('DC_Wall', 0xfff4dc, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), [(1.0, 4.5, .9, 2.0)]), ('w_right', (X1, Y0), (X1, Y1), [(.4, 1.3, 0, 2.0)]), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('wain', (7, .02, .9), (0, Y1 - .07, .45), mat('DC_Wain', 0x9ad8c8, 0, .6), rt)
    box('win', (.02, 3.5, 1.1), (X0, -.0, 1.45), mat('DC_Win', 0xdcecf8, 0, .03, transm=.9, alpha=.2), rt)
    for q in range(4): cyl(f'paper_sun{q}', .14, .005, (X0 + .08, -1.3 + q * .85, 1.75), mat(f'DC_Paper{q}', BRIGHT[q], 0, .7), rt, 12, rot=(0, PI / 2, 0))
    uv_box(box('play_mat', (3.0, 2.4, .04), (1.2, -.7, .02), mat('DC_Mat', 0xffffff, 0, .7, tex=_tex('dc_mat.jpg', (512, 512), mat_fn)), rt), 3.0)
    # low tables + tiny chairs
    for k, (x, y) in enumerate(((-2.2, -1.6), (-2.2, .4))):
        rbox(f'tbl{k}', (1.2, .6, .04), (x, y, .48), mat(f'DC_Tbl{k}', (0xf0d840, 0x5ac85a)[k], 0, .4), rt, .02)
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'tbl{k}_l{sx}{sy}', (x + sx * .5, y + sy * .22, 0), (x + sx * .5, y + sy * .22, .46), .02, M_satin(), rt, 6)
        for q in range(4):
            cx, cy = x + (-.35 if q < 2 else .35), y + (-.5 if q % 2 == 0 else .5)
            g = node(f'chair{k}{q}', rt, (cx, cy, 0), (0, 0, 0 if q % 2 else PI))
            rbox(f'ch{k}{q}_s', (.28, .28, .03), (0, 0, .28), mat(f'DC_Chair{(k + q) % 6}', BRIGHT[(k + q) % 6], 0, .4), g, .02)
            rbox(f'ch{k}{q}_b', (.28, .03, .22), (0, .13, .42), mat(f'DC_Chair{(k + q) % 6}', BRIGHT[(k + q) % 6], 0, .4), g, .02)
            for sx in (-1, 1):
                for sy in (-1, 1): stick(f'ch{k}{q}_l{sx}{sy}', (sx * .11, sy * .11, 0), (sx * .11, sy * .11, .27), .01, M_satin(), g, 4)
        for q in range(5): box(f'crayon{k}{q}', (.012, .08, .012), (x - .2 + q * .05, y, .51), mat(f'DC_Crayon{q}', BRIGHT[q], 0, .5), rt, rot=(0, 0, rr.uniform(-.4, .4)))
        box(f'paper{k}', (.3, .22, .002), (x + .25, y, .502), mat('DC_PaperW', 0xffffff, 0, .7), rt, rot=(0, 0, .2))
    # toy corner: blocks, ball pit, rocking horse, slide
    for q in range(18):
        rbox(f'block{q}', (.1, .1, .1), (1.6 + rr.uniform(-.5, .5), -1.4 + rr.uniform(-.3, .3), .09 + (q // 6) * .1), mat(f'DC_Block{q % 6}', BRIGHT[q % 6], 0, .4), rt, .01, rot=(0, 0, rr.uniform(0, 1)))
    lathe('ball_pit', [(.0, 0), (.8, 0), (.85, .02), (.85, .35), (.75, .35)], (2.4, .6, 0), mat('DC_Pit', 0x4a9ae8, 0, .6), rt, 32, close_top=False)
    balls = []
    for q in range(40):
        a = rr.uniform(0, 2 * PI); r_ = rr.uniform(0, .65)
        b = node(f'ball{q}', rt, (2.4 + r_ * math.cos(a), .6 + r_ * math.sin(a), .1 + rr.uniform(0, .2)))
        sphere(f'ball{q}_s', .06, (0, 0, 0), mat(f'DC_Ball{q % 6}', BRIGHT[q % 6], 0, .3, coat=.6), b, 10, 6)
        if q < 8: balls.append(b)
    rh = node('rocking_horse', rt, (.3, .9, 0), (0, 0, -.4))
    for sy in (-1, 1): torus(f'rh_rocker{sy}', .5, .025, (0, sy * .15, .5), mat('DC_Wood', 0xc89a5a, 0, .5, tex='wood_pine_col.jpg'), rh, 24, 6, rot=(PI / 2, 0, 0), arc=1.4, a0=PI * 1.5 - .7)
    rbox('rh_body', (.6, .22, .25), (0, 0, .45), mat('DC_Horse', 0xf0a030, 0, .4), rh, .08)
    rbox('rh_neck', (.14, .16, .35), (.27, 0, .65), mat('DC_Horse', 0xf0a030, 0, .4), rh, .05, rot=(0, -.4, 0))
    rbox('rh_head', (.25, .14, .14), (.38, 0, .82), mat('DC_Horse', 0xf0a030, 0, .4), rh, .05)
    for sy in (-1, 1): stick(f'rh_handle{sy}', (.32, sy * .12, .78), (.32, sy * .02, .78), .012, mat('DC_Red', 0xf05a5a, 0, .4), rh, 6)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'rh_leg{sx}{sy}', (sx * .22, sy * .08, .35), (sx * .28, sy * .14, .1), .025, mat('DC_Horse', 0xf0a030, 0, .4), rh, 6)
    sl = node('slide', rt, (2.95, -1.0, 0), (0, 0, -PI / 2))
    for q in range(4): box(f'sl_step{q}', (.4, .15, .04), (0, .45 - q * .12, .15 + q * .17), mat('DC_SlideStep', 0x5ac85a, 0, .4), sl)
    box('sl_top', (.45, .35, .05), (0, .1, .78), mat('DC_SlideStep', 0x5ac85a, 0, .4), sl)
    box('sl_chute', (.45, 1.3, .04), (0, -.55, .45), mat('DC_Chute', 0xf0d840, 0, .3, coat=.6), sl, rot=(-.55, 0, 0))
    for sx in (-1, 1): box(f'sl_side{sx}', (.03, 1.3, .1), (sx * .22, -.55, .5), mat('DC_Chute', 0xf0d840, 0, .3, coat=.6), sl, rot=(-.55, 0, 0))
    # cubbies on the back wall
    names = ('하준', '서윤', '도윤', '지아', '시우', '하은', '주원', '서아')
    for q in range(8):
        x = -3.0 + (q % 4) * .55; z = .3 + (q // 4) * .55
        box(f'cubby{q}', (.5, .35, .5), (x, Y1 - .25, z), mat('DC_Cubby', 0xf4ecdc, 0, .5, tex='wood_pine_col.jpg'), rt)
        box(f'cubby{q}_in', (.42, .02, .42), (x, Y1 - .42, z), mat(f'DC_Bag{q % 6}', BRIGHT[q % 6], 0, .7), rt)
        sign(f'cubby{q}_tag', [names[q]], .3, .08, (x, Y1 - .435, z + .3), (255, 255, 255), (60, 60, 80), rt, res=(240, 64), emit=0)
    plane_uv('board', 2.4, 1.0, (1.0, Y1 - .075, 1.75), mat('DC_Board', 0xffffff, 0, .6, tex=_tex('dc_board.jpg', (960, 400), board_fn)), rt)
    stick('draw_line', (-3.4, -2.6, 2.1), (3.4, -2.6, 2.1), .003, mat('DC_Line', 0xd8c8a0, 0, .6), rt, 3)
    for q in range(7):
        plane_uv(f'drawing{q}', .35, .28, (-3.0 + q * .95, -2.6, 1.92), mat(f'DC_Draw{q % 3}', 0xffffff, 0, .7, tex=_tex(f'dc_draw{q % 3}.jpg', (280, 224), drawing_fn(q % 3))), rt, rot=(0, 0, PI + rr.uniform(-.1, .1)))
    for q in range(6): rbox(f'napmat{q}', (.6, 1.2, .05), (3.0, 2.0, .025 + q * .052), mat(f'DC_Nap{q % 3}', (0xf0c8d8, 0xc8e0f8, 0xd8f0c8)[q % 3], 0, .8, ntex='fabric_gray_nrm.jpg'), rt, .02)
    mob = node('mobile', rt, (-.6, -.6, H - .05))
    stick('mob_rod', (0, 0, 0), (0, 0, -.3), .003, M_satin(), mob, 3)
    stick('mob_bar', (-.35, 0, -.3), (.35, 0, -.3), .005, M_satin(), mob, 3)
    for q in range(4):
        a = q * PI / 2; x, y = .3 * math.cos(a), .3 * math.sin(a)
        stick(f'mob_str{q}', (x * (1 if q % 2 == 0 else 0) if q % 2 == 0 else 0, 0 if q % 2 == 0 else y, -.3), (x, y, -.55), .002, M_satin(), mob, 3)
        sphere(f'mob_star{q}', .06, (x, y, -.6), mat(f'DC_Ball{q}', BRIGHT[q], 0, .3, coat=.6), mob, 8, 6, scale=(1, .3, 1))
    lights = node('lights', rt)
    for x in (-2, 0, 2):
        for y in (-1.3, 1.2): box(f'cl{x}{y}', (.8, .8, .03), (x, y, H - .03), glow('DC_Panel', 0xfffbf0, 9), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(rh, 'rock', 'rotation_euler', [(t, (0, .18 * math.sin(t * 2 * PI / 1.33), -.4)) for t in [i / 12 for i in range(49)]])
    for q, b in enumerate(balls):
        x, y, z = b.location
        clip(b, 'balls', 'location', [(t, (x, y, z + .25 * abs(math.sin(t * 2 * PI / 1.0 + q)))) for t in [i / 12 for i in range(49)]])
    clip(mob, 'mobile', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, PI))], linear=True)
    return rt

def cartmenu_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 240, 210)); f = ImageFont.truetype(FK, 34)
    d.text((W / 2, 36), 'KURO 분식', font=ImageFont.truetype(FK, 46), fill=(200, 30, 20), anchor='mm')
    for i, (n, p) in enumerate((('떡볶이 1인분', '4,000'), ('어묵 1개', '1,000'), ('튀김 3개', '3,000'), ('순대', '4,000'), ('호떡', '1,500'))):
        y = 90 + i * 52; d.text((30, y), n, font=f, fill=(40, 30, 20)); d.text((W - 30, y), p, font=f, fill=(200, 30, 20), anchor='ra')

def street_cart(rt):
    rr = random.Random(1852)
    uv_box(box('sidewalk', (10, 5, .12), (0, .5, .06), mat('SC_Pave', 0xffffff, 0, .7, tex='paving_col.jpg', ntex='paving_nrm.jpg'), rt), 1.2)
    uv_box(box('road', (10, 3, .04), (0, -3.5, .02), mat('SC_Asph', 0xffffff, 0, .8, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg'), rt), 3.0)
    box('curb', (10, .2, .16), (0, -2.0, .08), mat('SC_Curb', 0xa8a8a0, 0, .7, tex='concrete_col.jpg'), rt)
    for q in range(5): box(f'lane{q}', (1.2, .12, .004), (-4 + q * 2.0, -3.5, .042), mat('SC_White', 0xf4f4f0, 0, .6), rt)
    G = .12
    cart = node('cart', rt, (0, .4, G))
    body = mat('SC_Cart', 0xc8ccd0, .7, .35)
    box('ct_body', (2.6, 1.1, .85), (0, 0, .425), body, cart)
    box('ct_top', (2.7, 1.2, .04), (0, 0, .87), M_satin(), cart)
    for sx in (-1, 1): sphere(f'ct_wheel{sx}', .2, (sx * .9, .58, .2), M_blackmatte(), cart, 14, 8, scale=(1, .4, 1))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'ct_pole{sx}{sy}', (sx * 1.3, sy * .55, .87), (sx * 1.3, sy * .55, 2.15), .02, M_satin(), cart, 6)
    aw = node('awning', cart, (0, -.6, 2.15))
    stripe = mat('SC_Awning', 0xffffff, 0, .7, tex=_tex('sc_awning.jpg', (512, 64), lambda im, d: [d.rectangle([q * 64, 0, q * 64 + 31, 64], fill=(220, 40, 40)) for q in range(8)] and None), double=True)
    uv_box(box('aw_sheet', (2.9, 1.5, .02), (0, .6, .12), stripe, aw, rot=(.15, 0, 0)), 1.0)
    for q in range(10): box(f'aw_flap{q}', (.29, .01, .18), (-1.3 + q * .29, -.15, .0), stripe, aw)
    sign('cart_sign', ['KURO 분식', '떡볶이 · 어묵 · 튀김'], 2.4, .45, (0, -.6, 1.95), (250, 236, 200), (200, 30, 20), cart, res=(1200, 225), emit=.4)
    # tteokbokki pan
    pan = mat('SC_Pan', 0x3a3a3a, .7, .35)
    box('tb_pan', (1.0, .7, .08), (-.65, 0, .91), pan, cart)
    sauce = node('sauce', cart, (-.65, 0, .955))
    box('sauce_s', (.94, .64, .01), (0, 0, 0), mat('SC_Sauce', 0xc8281a, 0, .25, coat=.8), sauce)
    for q in range(40):
        sphere(f'tteok{q}', .02, (-.65 + rr.uniform(-.42, .42), rr.uniform(-.28, .28), .965), mat('SC_Tteok', 0xe8603a, 0, .3, coat=.8), cart, 8, 4, scale=(2.6, 1, .9))
    for q in range(10): box(f'fishcake{q}', (.08, .05, .008), (-.65 + rr.uniform(-.4, .4), rr.uniform(-.25, .25), .97), mat('SC_Eomuk', 0xd88a4a, 0, .5), cart, rot=(0, 0, rr.uniform(0, 3)))
    for q in range(8): sphere(f'egg{q}', .03, (-.65 + rr.uniform(-.35, .35), rr.uniform(-.2, .2), .975), mat('SC_EggS', 0xd85a2a, 0, .3, coat=.8), cart, 10, 6, scale=(1, 1, 1.2))
    # eomuk broth tray
    box('em_tray', (.6, .5, .12), (.25, .1, .93), mat('SC_Steel', 0xd0d4d8, .85, .3), cart)
    box('em_broth', (.56, .46, .01), (.25, .1, .98), mat('SC_Broth', 0xc8a060, 0, .15, coat=.8, alpha=.85), cart)
    for q in range(10):
        x, y = .05 + (q % 5) * .1, -.05 + (q // 5) * .25
        stick(f'em_skewer{q}', (x, y, .96), (x - .05, y - .12, 1.25), .003, mat('SC_Bamboo', 0xd8c090, 0, .6), cart, 3)
        for k in range(3): box(f'em{q}_{k}', (.05, .012, .07), (x - .012 - k * .012, y - .03 - k * .03, 1.0 + k * .06), mat('SC_Eomuk', 0xd88a4a, 0, .5), cart, rot=(.4, 0, 0))
    # fritter rack + hotteok griddle
    box('fr_rack', (.5, .4, .02), (.85, .15, 1.0), M_satin(), cart)
    for q in range(12): rbox(f'fritter{q}', (.09, .05, .04), (.7 + (q % 4) * .1, .02 + (q // 4) * .12, 1.03), mat('SC_Fritter', 0xd8a050, 0, .7, ntex='concrete_nrm.jpg', nstr=1.0), cart, .02, rot=(0, 0, rr.uniform(-.3, .3)))
    box('griddle', (.4, .4, .03), (1.1, -.25, .9), pan, cart)
    for q in range(4): cyl(f'hotteok{q}', .06, .015, (1.0 + (q % 2) * .18, -.33 + (q // 2) * .16, .915), mat('SC_Hotteok', 0xc8803a, 0, .5), cart, 16)
    plane_uv('menu_card', .5, .6, (1.35, -.55, 1.3), mat('SC_Menu', 0xffffff, 0, .6, tex=_tex('sc_menu.jpg', (400, 360), cartmenu_fn)), cart, rot=(0, 0, .3))
    for q in range(6): cyl(f'cup{q}', .03, .08, (-1.2 + q * .07, -.45, .89), mat('SC_Cup', 0xf4f0e8, 0, .6), cart, 12)
    cyl('gas_bottle', .15, .55, (1.5, .5, G), mat('SC_Gas', 0xc8c8c4, .5, .4), rt, 16)
    for q in range(5):
        x, y = -2.8 + q * .55 + rr.uniform(-.1, .1), -.9 + rr.uniform(-.2, .2)
        cyl(f'pstool{q}', .14, .38, (x, y, G), mat(f'SC_Stool{q % 3}', (0xd83a2a, 0x2a6ad8, 0x3ab05a)[q % 3], 0, .4), rt, 14, r2=.11)
    stick('lamp_pole', (3.8, -1.7, G), (3.8, -1.7, 5.0), .06, mat('SC_Pole', 0x4a4e52, .5, .4), rt, 8)
    stick('lamp_arm', (3.8, -1.7, 5.0), (3.0, -1.7, 5.2), .04, mat('SC_Pole', 0x4a4e52, .5, .4), rt, 6)
    stick('bus_pole', (-3.8, -1.7, G), (-3.8, -1.7, 2.6), .04, M_satin(), rt, 6)
    sign('bus_sign', ['KURO시장 앞', '102 · 750'], .6, .5, (-3.8, -1.75, 2.35), (30, 90, 170), (255, 255, 255), rt, res=(300, 250), emit=.2)
    stick('tree_trunk', (-2.5, 2.4, G), (-2.5, 2.4, 2.6), .12, mat('SC_Bark', 0x5a4636, 0, .9, ntex='concrete_nrm.jpg'), rt, 10)
    for q in range(18):
        a = rr.uniform(0, 2 * PI); r_ = rr.uniform(.1, 1.0)
        sphere(f'tree_leaf{q}', rr.uniform(.3, .45), (-2.5 + r_ * math.cos(a), 2.4 + r_ * math.sin(a), 2.8 + rr.uniform(0, .8)), mat('SC_Leaf', 0x4a7a2a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=2.5), rt, 8, 6, scale=(1, 1, .7))
    box('shop_wall', (10, .2, 3.5), (0, 3.0, 1.75), mat('SC_Shop', 0xd8d0c4, 0, .7, tex='brick_white_col.jpg'), rt)
    lights = node('lights', rt)
    box('lamp_head', (.5, .25, .08), (3.0, -1.7, 5.15), glow('SC_Street', 0xffd8a0, 30), lights)
    for q in range(3): sphere(f'cart_bulb{q}', .05, (-.9 + q * .9, .4 - .2, G + 2.08), glow('SC_Bulb', 0xffc070, 40), lights, 10, 6)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    puffs = []
    for q in range(6):
        x = (-.65, .25)[q % 2] + rr.uniform(-.2, .2)
        p = sphere(f'steam{q}', .07, (x, .4, G + 1.05), mat('SC_Steam', 0xffffff, 0, .9, alpha=.06), rt, 8, 6); p.scale = OFF; puffs.append((p, x, q))
    for p, x, q in puffs:
        t0 = q * .55
        ks = [(0, OFF)] + ([(t0 - .01, OFF)] if t0 > 0 else []) + [(t0, (1, 1, 1)), (t0 + 1.3, (2.6, 2.6, 2.6)), (t0 + 1.32, OFF2)]
        if t0 + 1.32 < D_: ks.append((D_, OFF2))
        clip(p, 'steam', 'scale', ks)
        clip(p, 'steam', 'location', [(0, (x, .4, G + 1.05)), (t0, (x, .4, G + 1.05)), (t0 + 1.3, (x + .05, .45, G + 1.8)), (D_, (x + .05, .45, G + 1.8))])
    clip(sauce, 'bubble', 'scale', [(t, (1, 1, 1 + 2.5 * abs(math.sin(t * 6)))) for t in [i / 10 for i in range(41)]])
    clip(aw, 'awning', 'rotation_euler', [(t, (.04 * math.sin(t * 2.4), 0, 0)) for t in [i / 8 for i in range(33)]])
    return rt

for f in (daycare, street_cart): f.keep_origin = True
ASSETS = {'ka_set_daycare': daycare, 'ka_set_street_cart': street_cart}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
