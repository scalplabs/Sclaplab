"""Walk-in set: Korean specialty cafe (about 12 x 8 m), built to walk through with a camera.
Coffee bar with an espresso machine, grinder, pour-over station, POS and pickup shelf, lit pastry display case, chalk-style menu
boards, back shelf with beans and cups, wooden tables with chairs and a long window bench, a big communal table, sofa corner,
plants, pendant lights and track spots, concrete floor, brick accent wall and a street outside the glass front.
Clips: 'illuminate' (lights warm up), 'open' (front door opens, steam from the machine, pendant sway).
Faces -y (street side).  All names fictional (KURO).  run: python3 a_set_cafe.py"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_props_hd5 import puffs
from a_set_aptunit import wall, window_wall, M_glasw, plant

PI = math.pi
H = 3.2
X0, X1, Y0, Y1 = -6.0, 6.0, -4.0, 4.0
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def M_conc(): return mat('CF_Concrete', 0xffffff, 0, .55, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.4, coat=.15)
def M_wall(): return mat('CF_Wall', 0xece6dc, 0, .85)
def M_brick(): return mat('CF_Brick', 0xb8664a, 0, .85, ntex='concrete_nrm.jpg', nstr=1.2)
def M_oak(): return mat('CF_Oak', 0xffffff, 0, .45, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.4)
def M_walnut(): return mat('CF_Walnut', 0xffffff, 0, .45, tex='wood_walnut_col.jpg', ntex='wood_walnut_nrm.jpg', nstr=.4)
def M_black(): return mat('CF_BlackSteel', 0x1a1a1c, .6, .4)
def M_frame(): return mat('CF_Frame', 0x1a1a1c, .6, .4)

def menu_tex(side):
    def f(im, d):
        W, Hh = im.size; d.rectangle([0, 0, W, Hh], fill=(28, 28, 30))
        title = ['COFFEE', 'NON-COFFEE'][side]
        d.text((W / 2, 70), title, font=ImageFont.truetype(FB, 64), fill=(240, 230, 210), anchor='mm')
        items = [[('아메리카노', '4.5'), ('카페라떼', '5.0'), ('바닐라라떼', '5.5'), ('플랫화이트', '5.5'), ('핸드드립', '6.5'), ('아인슈페너', '6.0')],
                 [('딸기라떼', '6.0'), ('말차라떼', '5.5'), ('밀크티', '5.5'), ('레몬에이드', '5.5'), ('자몽에이드', '5.5'), ('초코', '5.0')]][side]
        for i, (a, b) in enumerate(items):
            y = 170 + i * 80
            d.text((60, y), a, font=ImageFont.truetype(FK, 46), fill=(240, 236, 226), anchor='lm'); d.text((W - 60, y), b, font=ImageFont.truetype(FB, 42), fill=(240, 200, 120), anchor='rm')
        d.text((W / 2, Hh - 50), 'KURO COFFEE ROASTERS', font=ImageFont.truetype(FB, 30), fill=(200, 190, 170), anchor='mm')
    return f

def street_tex(im, d):
    W, Hh = im.size
    for y in range(Hh): d.line([(0, y), (W, y)], fill=(int(185 + 40 * y / Hh), int(205 + 25 * y / Hh), int(225 + 15 * y / Hh)))
    r = random.Random(3)
    for i in range(16):
        x = i * 130 + r.randint(-20, 20); h = r.randint(260, 420); c = r.choice([(200, 190, 175), (170, 160, 150), (215, 210, 200), (150, 120, 100)])
        d.rectangle([x, Hh - h, x + 125, Hh - 80], fill=c)
        for yy in range(Hh - h + 20, Hh - 120, 50):
            for xx in range(x + 12, x + 110, 34): d.rectangle([xx, yy, xx + 22, yy + 30], fill=(120, 140, 160))
        d.rectangle([x + 10, Hh - 140, x + 115, Hh - 100], fill=r.choice([(200, 60, 50), (40, 90, 160), (40, 130, 80), (230, 170, 40)]))
    d.rectangle([0, Hh - 80, W, Hh], fill=(150, 150, 150))
    for i in range(8): d.ellipse([i * 260 + 40, Hh - 300, i * 260 + 150, Hh - 150], fill=(80, 130, 70))

def cafe_chair(name, rt, loc, rz, m_seat):
    g = node(name, rt, loc, (0, 0, rz))
    rbox(f'{name}_seat', (.42, .42, .03), (0, 0, .45), m_seat, g, .01)
    rbox(f'{name}_back', (.4, .025, .25), (0, .2, .72), m_seat, g, .01, rot=(-.08, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'{name}_l{sx}{sy}', (sx * .18, sy * .18, 0), (sx * .17, sy * .17, .44), .011, M_black(), g, 6)
        stick(f'{name}_bp{sx}', (sx * .18, .19, .45), (sx * .18, .2, .84), .009, M_black(), g, 6)
    return g

def cup(name, rt, loc, kind=0):
    g = node(name, rt, loc)
    if kind == 0:   # latte cup + saucer
        cyl(f'{name}_saucer', .07, .008, (0, 0, 0), mat('CF_Cer', 0xf4f2ee, 0, .2, coat=.5), g, 24)
        lathe(f'{name}_cup', [(0, .008), (.035, .008), (.046, .07), (.044, .072), (0, .07)], (0, 0, 0), mat('CF_Cer', 0xf4f2ee, 0, .2, coat=.5), g, 24, close_top=False)
        cyl(f'{name}_latte', .043, .003, (0, 0, .062), mat('CF_Latte', 0xc89a6a, 0, .3, coat=.4), g, 24)
    else:           # iced takeaway cup
        lathe(f'{name}_ice', [(0, 0), (.036, 0), (.046, .14), (0, .14)], (0, 0, 0), mat('CF_IcedCup', 0xe8f0f4, 0, .05, transm=.8, alpha=.45), g, 24)
        lathe(f'{name}_drink', [(0, .005), (.034, .005), (.042, .11), (0, .11)], (0, 0, 0), mat('CF_IcedCoffee', 0x5a3420, 0, .1, transm=.3, alpha=.85), g, 20)
        cyl(f'{name}_lid', .047, .012, (0, 0, .14), mat('CF_Lid', 0xf4f4f4, 0, .2, alpha=.7), g, 24)
        stick(f'{name}_straw', (0, 0, .05), (.01, 0, .22), .004, mat('CF_Straw', 0x2a2a2a, 0, .4), g, 6)
    return g

def cafe(rt):
    box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), M_conc(), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('CF_Ceil', 0x6a6a6c, 0, .9), rt)
    for k in range(6): box(f'duct{k}', (X1 - X0, .25, .25), (0, -3 + k * 1.2, H - .2), mat('CF_Duct', 0x3a3a3c, .5, .5), rt) if k % 3 == 0 else None
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=M_wall())
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=M_brick())
    wall('w_right', (X1, Y0), (X1, Y1), rt, [(4.8, 5.8, 0, 2.2)], z1=H, m=M_wall())
    window_wall(rt, X0 + .06, 1.4, Y0, .02, H - .3, 5, 'front_win')
    window_wall(rt, 3.2, X1 - .06, Y0, .02, H - .3, 2, 'front_win2')
    box('front_head', (X1 - X0, .14, .3), (0, Y0, H - .15), M_frame(), rt)
    for o in [o for o in bpy.data.objects if o.name.startswith(('front_win_mull', 'front_win2_mull', 'front_win_head', 'front_win_sill', 'front_win2_head', 'front_win2_sill'))]:
        o.data.materials.clear(); o.data.materials.append(M_frame())
    door = node('door', rt, (1.4 + .05, Y0, 0))
    box('door_frame_l', (.06, .08, 2.6), (.03, 0, 1.3), M_frame(), door); box('door_frame_r', (.06, .08, 2.6), (1.72, 0, 1.3), M_frame(), door)
    box('door_frame_t', (1.75, .08, .06), (.875, 0, 2.6), M_frame(), door); box('door_frame_b', (1.75, .08, .1), (.875, 0, .05), M_frame(), door)
    box('door_glass', (1.65, .012, 2.45), (.875, 0, 1.3), M_glasw(), door)
    stick('door_handle', (1.5, -.06, .8), (1.5, -.06, 1.6), .018, M_walnut(), door, 10)
    plane_uv('street', 30, 9, (0, Y0 - 7, 3.5), mat('CF_Street', 0xffffff, 0, 1, tex=_tex('cf_street.jpg', (2000, 600), street_tex), emit_tex=True, emit=0xffffff, emit_s=1.0), rt)
    text_mesh('glass_logo', 'KURO COFFEE', .22, (-2.0, Y0 - .01, 2.3), mat('CF_GlassLogo', 0xf4f0e8, 0, .4), rt, .002)
    # coffee bar (along the back, x from -1 to 5)
    bx0, bx1, by = -1.0, 5.0, 2.2
    rbox('bar_body', (bx1 - bx0, .75, 1.0), ((bx0 + bx1) / 2, by, .5), M_oak(), rt, .01)
    for k in range(int((bx1 - bx0) / .08)): box(f'bar_slat{k}', (.04, .02, .95), (bx0 + .04 + k * .08, by - .385, .5), M_walnut(), rt)
    rbox('bar_top', (bx1 - bx0 + .05, .8, .05), ((bx0 + bx1) / 2, by, 1.03), mat('CF_BarTop', 0xffffff, 0, .25, tex='marble_white_col.jpg', coat=.4), rt, .006)
    rbox('back_counter', (bx1 - bx0, .6, .9), ((bx0 + bx1) / 2, Y1 - .35, .45), M_black(), rt, .01)
    rbox('back_top', (bx1 - bx0, .62, .04), ((bx0 + bx1) / 2, Y1 - .35, .92), mat('CF_BarTop', 0xffffff, 0, .25, tex='marble_white_col.jpg', coat=.4), rt, .006)
    # espresso machine
    em = node('espresso', rt, (1.4, by + .05, 1.055))
    rbox('em_body', (.85, .5, .42), (0, 0, .21), mat('CF_EmBody', 0xd8d4cc, .7, .25, coat=.5), em, .03)
    rbox('em_top', (.85, .5, .04), (0, 0, .44), M_chrome(), em, .01)
    for k in (-1, 1):
        rbox(f'em_group{k}', (.1, .1, .07), (k * .22, -.24, .23), M_chrome(), em, .02)
        stick(f'em_handle{k}', (k * .22, -.27, .2), (k * .22, -.42, .18), .012, M_walnut(), em, 8)
        cyl(f'em_basket{k}', .04, .03, (k * .22, -.3, .17), M_chrome(), em, 16)
        stick(f'em_wand{k}', (k * .38, -.2, .32), (k * .4, -.3, .05), .006, M_chrome(), em, 6)
        cup(f'em_cup{k}', em, (k * .22, -.3, .02))
    box('em_drip', (.7, .15, .02), (0, -.3, .01), M_chrome(), em)
    plane_uv('em_logo', .3, .06, (0, -.252, .36), mat('CF_EmLogo', 0xffffff, 0, .3, tex=_tex('cf_emlogo.jpg', (300, 60), lambda im, d: (d.rectangle([0, 0, 300, 60], fill=(216, 212, 204)), d.text((150, 30), 'KURO', font=ImageFont.truetype(FB, 40), fill=(40, 40, 40), anchor='mm')))), em)
    gr = node('grinder', rt, (.5, by + .1, 1.055))
    rbox('gr_body', (.2, .25, .4), (0, 0, .2), M_black(), gr, .02)
    lathe('gr_hopper', [(0, 0), (.05, 0), (.1, .22), (.1, .23), (0, .23)], (0, 0, .4), mat('CF_Hopper', 0xe8f0f0, 0, .05, transm=.8, alpha=.4), gr, 24)
    for k in range(20): sphere(f'bean{k}', .01, (random.Random(k).uniform(-.05, .05), random.Random(k + 50).uniform(-.05, .05), .44 + (k % 5) * .02), mat('CF_Bean', 0x3a2214, 0, .4), gr, 8, 6, (1, .7, .6))
    # pour-over station
    for k in range(3):
        x = 3.0 + k * .4
        stick(f'po_stand{k}', (x, by, 1.055), (x, by, 1.3), .008, M_black(), rt, 6)
        lathe(f'po_dripper{k}', [(.02, 0), (.065, .08), (.07, .09), (.025, .005)], (x, by, 1.3), mat('CF_Dripper', 0xf4f2ee, 0, .2, coat=.5), rt, 24, close_top=False)
        lathe(f'po_server{k}', [(0, 0), (.055, 0), (.06, .08), (.04, .13), (.042, .14), (0, .13)], (x, by, 1.055), mat('CF_Server', 0xe8f0f0, 0, .05, transm=.85, alpha=.4), rt, 24)
    kettle = node('kettle', rt, (3.6, by - .2, 1.055))
    lathe('kt_body', [(0, 0), (.07, 0), (.08, .1), (.05, .15), (0, .16)], (0, 0, 0), M_black(), kettle, 24)
    tube('kt_spout', [(.06, 0, .04), (.13, 0, .12), (.18, 0, .16)], .006, M_black(), kettle, 6)
    # POS + pickup
    rbox('pos', (.32, .26, .03), (-.4, by - .1, 1.075), M_black(), rt, .006, rot=(.3, 0, 0))
    plane_uv('pos_scr', .3, .2, (-.4, by - .2, 1.21), mat('CF_PosScr', 0xffffff, 0, .2, tex=_tex('cf_pos.jpg', (600, 400), lambda im, d: (d.rectangle([0, 0, 600, 400], fill=(248, 246, 242)), [d.rounded_rectangle([20 + (i % 4) * 145, 30 + (i // 4) * 120, 150 + (i % 4) * 145, 140 + (i // 4) * 120], 10, fill=(200, 170, 130)) for i in range(12)])), emit_tex=True, emit=0xffffff, emit_s=1.1), rt, rot=(-.6, 0, 0))
    rbox('pos_stand', (.08, .08, .15), (-.4, by - .05, 1.13), M_black(), rt, .01)
    rbox('pickup_sign', (.4, .03, .12), (-.85, by - .38, 1.12), M_walnut(), rt, .006)
    text_mesh('pickup_t', 'PICK UP', .045, (-.85, by - .398, 1.1), mat('CF_PickInk', 0xf4f0e8, 0, .4), rt, .001)
    cup('ice1', rt, (-.7, by - .25, 1.055), 1); cup('ice2', rt, (-.55, by - .3, 1.055), 1)
    # pastry display case
    pc = node('pastry', rt, (-.1 if False else 4.4, by - .05, 1.055))
    rbox('pc_base', (1.1, .6, .04), (0, 0, .02), M_black(), pc, .006)
    box('pc_glass_f', (1.1, .01, .45), (0, -.3, .25), M_glasw(), pc, rot=(-.2, 0, 0))
    for s in (-1, 1): box(f'pc_glass_s{s}', (.01, .6, .45), (s * .55, 0, .25), M_glasw(), pc)
    box('pc_top', (1.1, .6, .01), (0, 0, .48), M_glasw(), pc)
    box('pc_shelf', (1.06, .55, .008), (0, 0, .24), M_glasw(), pc)
    box('pc_light', (1.0, .03, .01), (0, .1, .47), mat('CF_CaseLight', 0xfff4dc, 0, .2, emit=0xffecc8, emit_s=6), pc)
    cols = [(0xe8c890, 'croissant'), (0x7a4a2a, 'brownie'), (0xf4e8d8, 'cheesecake'), (0xd84a6a, 'tart'), (0xc8a070, 'scone'), (0x9ac85a, 'matcha')]
    for k in range(10):
        c, nm = cols[k % 6]; x = -.42 + (k % 5) * .21; z = .06 if k < 5 else .28
        if nm == 'croissant': sculpt(f'pastry{k}', [E((x, 0, z + .02), 1, (.08, .035, .03)), E((x - .05, 0, z + .015), 1, (.03, .03, .02)), E((x + .05, 0, z + .015), 1, (.03, .03, .02))], pc, mat('CF_Croissant', c, 0, .4, coat=.4), res=.006)
        else: rbox(f'pastry{k}', (.12, .09, .06), (x, 0, z + .03), mat(f'CF_Cake{nm}', c, 0, .4), pc, .015)
    # menu boards above the back counter
    for side in (0, 1):
        plane_uv(f'menu{side}', 1.6, 1.0, (.9 + side * 2.0, Y1 - .078, 2.35), mat(f'CF_Menu{side}', 0xffffff, 0, .7, tex=_tex(f'cf_menu{side}.jpg', (800, 640), menu_tex(side))), rt)
        rbox(f'menu_frame{side}', (1.66, .03, 1.06), (.9 + side * 2.0, Y1 - .055, 2.35), M_walnut(), rt, .006)
    for r in range(2):
        rbox(f'back_shelf{r}', (2.6, .25, .03), (3.5 if False else -2.5 + 0 * r + 5.4, Y1 - .15, 1.35 + r * .32), M_walnut(), rt, .004) if False else None
    for r in range(2):
        rbox(f'bean_shelf{r}', (1.6, .25, .03), (-1.9 + 2.5, Y1 - .15, 1.38 + r * .35), M_walnut(), rt, .004) if False else None
    for k in range(6):
        x = -.5 + k * .2
        rbox(f'bean_bag{k}', (.12, .07, .2), (x + .3 + 2.8 * 0, Y1 - .45, 1.04), mat(f'CF_BeanBag{k % 3}', [0x2a2a2a, 0xc8b8a0, 0x5a3a2a][k % 3], 0, .6), rt, .01) if False else None
    # seating: window bench + 2-tops, communal table, sofa corner
    rbox('bench', (6.6, .5, .45), (-2.6, Y0 + .4, .225), M_walnut(), rt, .01)
    rbox('bench_cushion', (6.6, .45, .06), (-2.6, Y0 + .42, .48), mat('CF_Cushion', 0x5a6a5a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.6), rt, .02)
    r = random.Random(4)
    for k in range(4):
        x = -5.2 + k * 1.6
        tg = node(f't2_{k}', rt, (x, Y0 + 1.15, 0))
        cyl(f't2_top{k}', .35, .03, (0, 0, .72), M_oak(), tg, 32)
        stick(f't2_post{k}', (0, 0, .02), (0, 0, .72), .03, M_black(), tg, 10)
        cyl(f't2_base{k}', .25, .02, (0, 0, 0), M_black(), tg, 24)
        cafe_chair(f't2_chair{k}', rt, (x, Y0 + 1.8, 0), PI + r.uniform(-.2, .2), M_oak())
        cup(f't2_cup{k}', rt, (x + r.uniform(-.1, .1), Y0 + 1.05, .735), k % 2)
        if k % 2 == 0: rbox(f't2_laptop{k}', (.32, .22, .015), (x + .05, Y0 + 1.25, .743), mat('CF_Laptop', 0xb8bcc0, .8, .3), rt, .004)
    ct = node('communal', rt, (-3.0, 1.0, 0))
    rbox('ct_top', (2.8, 1.0, .05), (0, 0, .75), M_walnut(), ct, .01)
    for s in (-1, 1): box(f'ct_leg{s}', (.06, .8, .72), (s * 1.25, 0, .36), M_black(), ct)
    for k in range(6):
        cafe_chair(f'ct_chair{k}', rt, (-4.0 + (k % 3) * 1.0, 1.0 + (-.75 if k < 3 else .75), 0), 0 if k < 3 else PI, M_black())
    for k in range(3): cup(f'ct_cup{k}', rt, (-3.6 + k * .9, 1.0 + (-.2 if k % 2 else .2), .775), (k + 1) % 2)
    sofa = node('sofa', rt, (X0 + .55, 3.0, 0), (0, 0, -PI / 2))
    sm = mat('CF_Sofa', 0x8a5a3a, 0, .55, ntex='leather_brown_nrm.jpg', nstr=.6)
    rbox('sf_base', (2.0, .85, .4), (0, 0, .2), sm, sofa, .05, 3)
    rbox('sf_back', (2.0, .22, .45), (0, .32, .62), sm, sofa, .07, 3)
    for s in (-1, 1): rbox(f'sf_arm{s}', (.2, .85, .55), (s * .92, 0, .28), sm, sofa, .06, 3)
    rbox('sf_table', (.8, .5, .04), (X0 + 1.6, 3.0, .42), M_oak(), rt, .01)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'sft_leg{sx}{sy}', (X0 + 1.6 + sx * .35, 3.0 + sy * .2, 0), (X0 + 1.6 + sx * .35, 3.0 + sy * .2, .41), .012, M_black(), rt, 6)
    for k, (x, y, s) in enumerate(((X0 + .5, Y0 + .9, 1.4), (X1 - .5, Y0 + .6, 1.2), (X0 + .5, 1.8, 1.1), (-.9, Y1 - .6, .9))):
        plant(f'plant{k}', rt, (x, y, 0), s)
    # lights: pendants over the bar and communal table, track spots
    pend = node('pendants', rt)
    sw = []
    for k, (x, y) in enumerate(((0, by), (1.5, by), (3.0, by), (4.4, by), (-3.8, 1.0), (-3.0, 1.0), (-2.2, 1.0))):
        g = node(f'pend{k}', rt, (x, y, H))
        stick(f'pend_wire{k}', (0, 0, 0), (0, 0, -1.2), .002, M_black(), g, 4)
        lathe(f'pend_shade{k}', [(0, .12), (.03, .12), (.12, 0), (.125, -.01)], (0, 0, -1.32), M_black(), g, 24, close_bot=False)
        sphere(f'pend_bulb{k}', .04, (0, 0, -1.33), mat('CF_Bulb', 0xfff0d0, 0, .2, emit=0xffd090, emit_s=12), pend, 16, 10).location = (x, y, H - 1.33)
        sw.append(g)
    stick('track', (-5.5, -1.0, H - .05), (5.5, -1.0, H - .05), .02, M_black(), rt, 8)
    for k in range(8):
        x = -5 + k * 1.4
        stick(f'spot_stem{k}', (x, -1.0, H - .05), (x, -1.0, H - .15), .01, M_black(), rt, 6)
        lathe(f'spot{k}', [(0, 0), (.05, 0), (.06, .14), (0, .14)], (x, -1.0, H - .3), M_black(), rt, 16)
        cyl(f'spot_lens{k}', .05, .005, (x, -1.0, H - .303), mat('CF_SpotLens', 0xfff0d0, 0, .2, emit=0xffd8a0, emit_s=10), pend, 16)
    D = 4.0
    clip(pend, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D, (1, 1, 1))])
    clip(door, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.4, (0, 0, -1.2)), (2.6, (0, 0, -1.2)), (D, (0, 0, 0))])
    for k, g in enumerate(sw):
        clip(g, 'open', 'rotation_euler', [(t, (.02 * math.sin(t * 2 + k), .02 * math.cos(t * 1.7 + k), 0)) for t in (0, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4)])
    puffs(rt, (1.4 - .38, by - .25, 1.15), 5, D, .3, .03, 'steam_open')

cafe.keep_origin = True
ASSETS = {'ka_set_cafe': cafe}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
