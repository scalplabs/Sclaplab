"""Sets: a city crosswalk intersection and a wedding-hall buffet banquet room.
ka_set_crosswalk: a four-way intersection (32 x 32 m): asphalt with lane lines, four zebra crossings and stop lines,
  pedestrian signals with red and green figures and a countdown, car signals, raised corners with curbs, bollards,
  lamp posts, a corner shop facade (KURO 편의점) and street trees.  Clips: 'illuminate', 'walk' (pedestrian lights
  turn green and count down), 'traffic' (car lights cycle), 'blink' (the green man blinks before red).
ka_set_buffet_hall: KURO 웨딩홀 연회장 (16 x 12 m): round tables with white cloths, chairs with covers and centre
  flowers, a long buffet line with chafing dishes, a sushi counter, a dessert station, a drinks fridge, chandeliers,
  photo screens and a staff cart.  Clips: 'illuminate', 'lids' (chafing lids lift), 'screen' (the photo slides
  change), 'chandelier' (crystals twinkle).
All names fictional (KURO).  run: python3 a_set_crosswalk_buffet.py [name ...]"""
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

def ped_fn(kind):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(10, 10, 10))
        c = (255, 40, 30) if kind == 'red' else (40, 255, 120)
        cx = W / 2; d.ellipse([cx - 18, 16, cx + 18, 52], fill=c)
        if kind == 'red':
            d.rectangle([cx - 20, 56, cx + 20, 130], fill=c); d.rectangle([cx - 20, 130, cx - 6, 190], fill=c); d.rectangle([cx + 6, 130, cx + 20, 190], fill=c)
        else:
            d.polygon([(cx - 14, 56), (cx + 18, 60), (cx + 10, 128), (cx - 18, 124)], fill=c)
            d.polygon([(cx - 14, 124), (cx - 2, 128), (cx - 30, 190), (cx - 44, 184)], fill=c); d.polygon([(cx + 2, 126), (cx + 12, 124), (cx + 34, 186), (cx + 22, 190)], fill=c)
    return fn

def count_fn(v):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(10, 10, 10)); d.text((W / 2, H_ / 2), str(v), font=ImageFont.truetype(FK, 120), fill=(40, 255, 120), anchor='mm')
    return fn

def cvs_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(30, 90, 170))
    d.text((W / 2, H_ / 2), 'KURO 편의점 24', font=ImageFont.truetype(FK, 90), fill=(255, 255, 255), anchor='mm')

def crosswalk(rt):
    rr = random.Random(187)
    R = 7.0      # road half-width
    uv_box(box('asphalt', (32, 32, .04), (0, 0, -.02), mat('CW_Asph', 0xffffff, 0, .8, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg'), rt), 4.0)
    white = mat('CW_Paint', 0xf0f0ea, 0, .6); yellow = mat('CW_Yellow', 0xf0c020, 0, .6)
    # corners
    pave = mat('CW_Pave', 0xffffff, 0, .7, tex='paving_col.jpg', ntex='paving_nrm.jpg'); curb = mat('CW_Curb', 0xa8a8a0, 0, .7, tex='concrete_col.jpg')
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (R + 4.5), sy * (R + 4.5)
            uv_box(box(f'corner{sx}{sy}', (9, 9, .15), (cx, cy, .075), pave, rt), 1.2)
            box(f'curbx{sx}{sy}', (9, .2, .17), (cx, sy * (R + .1), .085), curb, rt); box(f'curby{sx}{sy}', (.2, 9, .17), (sx * (R + .1), cy, .085), curb, rt)
    # lane lines + crossings
    for ax in (0, 1):
        for sgn in (-1, 1):
            for q in range(4):
                c = sgn * (R + 4.5 + q * 2.8 - 3.5)
                if ax == 0: box(f'cl{ax}{sgn}{q}', (1.6, .12, .004), (c, 0, .002), yellow, rt); box(f'ln{ax}{sgn}{q}a', (1.6, .1, .004), (c, 3.5, .002), white, rt); box(f'ln{ax}{sgn}{q}b', (1.6, .1, .004), (c, -3.5, .002), white, rt)
                else: box(f'cl{ax}{sgn}{q}', (.12, 1.6, .004), (0, c, .002), yellow, rt); box(f'ln{ax}{sgn}{q}a', (.1, 1.6, .004), (3.5, c, .002), white, rt); box(f'ln{ax}{sgn}{q}b', (.1, 1.6, .004), (-3.5, c, .002), white, rt)
            for q in range(14):
                t = -R + .5 + q * 1.0
                if ax == 0: box(f'zebra{ax}{sgn}{q}', (2.6, .5, .005), (sgn * (R + 1.6), t, .003), white, rt)
                else: box(f'zebra{ax}{sgn}{q}', (.5, 2.6, .005), (t, sgn * (R + 1.6), .003), white, rt)
            if ax == 0: box(f'stop{ax}{sgn}', (.35, R, .005), (sgn * (R + 3.4), sgn * -R / 2, .003), white, rt)
            else: box(f'stop{ax}{sgn}', (R, .35, .005), (sgn * R / 2, sgn * (R + 3.4), .003), white, rt)
    # signals
    pole = mat('CW_Pole', 0x5a5e62, .5, .4)
    greens, reds, counts, car_lights = [], [], [], []
    for k, (sx, sy, rz) in enumerate(((1, 1, PI), (-1, -1, 0), (1, -1, PI / 2), (-1, 1, -PI / 2))):
        x, y = sx * (R + .6), sy * (R + .6)
        stick(f'ped_pole{k}', (x, y, .15), (x, y, 3.2), .06, pole, rt, 10)
        pg = node(f'ped_head{k}', rt, (x, y, 2.6), (0, 0, math.atan2(-sx, sy)))
        box(f'ph{k}_box', (.4, .25, .9), (0, 0, 0), M_blackmatte(), pg)
        rp = plane_uv(f'ph{k}_red', .32, .32, (0, -.13, .2), mat('CW_PedRed', 0xffffff, 0, .3, tex=_tex('cw_red.jpg', (128, 200), ped_fn('red')), emit=0xffffff, emit_s=3, emit_tex=True), pg)
        gp = plane_uv(f'ph{k}_green', .32, .32, (0, -.13, -.2), mat('CW_PedGreen', 0xffffff, 0, .3, tex=_tex('cw_green.jpg', (128, 200), ped_fn('green')), emit=0xffffff, emit_s=3, emit_tex=True), pg)
        reds.append(rp); greens.append(gp)
        cs = []
        for v in range(3):
            cs.append(plane_uv(f'ph{k}_cnt{v}', .3, .2, (.36, -.13, -.2), mat(f'CW_Cnt{v}', 0xffffff, 0, .3, tex=_tex(f'cw_cnt{v}.jpg', (150, 100), count_fn((9, 5, 1)[v])), emit=0xffffff, emit_s=3, emit_tex=True), pg))
        box(f'ph{k}_cbox', (.36, .2, .26), (.36, 0, -.2), M_blackmatte(), pg)
        counts.append(cs)
        # car signal arm
        stick(f'car_pole{k}', (x + sx * .4, y + sy * .4, .15), (x + sx * .4, y + sy * .4, 5.5), .1, pole, rt, 10)
        ex, ey = (-sx * 4.5, 0) if k < 2 else (0, -sy * 4.5)
        if k >= 2: ex, ey = 0, 0
        arm_end = (x + sx * .4 + (-sx * 4.5 if k < 2 else 0), y + sy * .4 + (-sy * 4.5 if k >= 2 else 0), 5.5)
        stick(f'car_arm{k}', (x + sx * .4, y + sy * .4, 5.5), arm_end, .06, pole, rt, 8)
        cg = node(f'car_sig{k}', rt, (arm_end[0], arm_end[1], 5.25), (0, 0, rz + (PI / 2 if k < 2 else 0) * 0))
        box(f'cs{k}_box', (1.2, .3, .38), (0, 0, 0), M_blackmatte(), cg)
        lamps = []
        for j, col in enumerate((0xff2a1a, 0xffb020, 0x2aff6a)):
            l = node(f'cs{k}_l{j}', cg, (-.38 + j * .38, -.16, 0)); cyl(f'cs{k}_l{j}_s', .13, .02, (0, 0, 0), glow(f'CW_Car{j}', col, 25), l, 16, rot=(PI / 2, 0, 0))
            lamps.append(l)
        car_lights.append(lamps)
    # bollards, lamps, trees, corner shop
    for sx in (-1, 1):
        for sy in (-1, 1):
            for q in range(5): cyl(f'bollard{sx}{sy}{q}', .08, .8, (sx * (R + .45), sy * (R + 2.0 + q * .9), .15), mat('CW_Bollard', 0x3a3a3a, .3, .5), rt, 12)
            stick(f'lamp{sx}{sy}', (sx * (R + 3.5), sy * (R + .8), .15), (sx * (R + 3.5), sy * (R + .8), 7), .08, pole, rt, 8)
            stick(f'lamp_arm{sx}{sy}', (sx * (R + 3.5), sy * (R + .8), 7), (sx * (R + 2.0), sy * (R - .2), 7.1), .05, pole, rt, 6)
            stick(f'tree{sx}{sy}', (sx * (R + 6.5), sy * (R + 1.2), .15), (sx * (R + 6.5), sy * (R + 1.2), 3.0), .14, mat('CW_Bark', 0x5a4636, 0, .9), rt, 8)
            for q in range(10):
                a = rr.uniform(0, 2 * PI); r_ = rr.uniform(.2, 1.1)
                sphere(f'tl{sx}{sy}{q}', rr.uniform(.4, .6), (sx * (R + 6.5) + r_ * math.cos(a), sy * (R + 1.2) + r_ * math.sin(a), 3.2 + rr.uniform(0, 1.0)), mat('CW_Leaf', 0x4a7a2a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=2.5), rt, 8, 6, scale=(1, 1, .75))
    shop = node('corner_shop', rt, (R + 6.5, R + 6.5, .15))
    uv_box(box('shop_body', (6, 6, 4.0), (0, 0, 2.0), mat('CW_Shop', 0xd8d4cc, 0, .7, tex='brick_white_col.jpg'), shop), 2.0)
    for k, (loc, rot) in enumerate((((0, -3.02, 2.0), (0, 0, 0)), ((-3.02, 0, 2.0), (0, 0, -PI / 2)))):
        plane_uv(f'shop_glass{k}', 5.4, 2.4, (loc[0], loc[1], 1.35), mat('CW_ShopGlass', 0xfff4dc, 0, .1, emit=0xfff0d0, emit_s=1.2), shop, rot=rot)
        plane_uv(f'shop_sign{k}', 5.4, .8, (loc[0] * 1.002, loc[1] * 1.002, 3.2), mat('CW_CVS', 0xffffff, 0, .3, tex=_tex('cw_cvs.jpg', (1080, 160), cvs_fn), emit=0xffffff, emit_s=1.2, emit_tex=True), shop, rot=rot)
    lights = node('lights', rt)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'lamp_head{sx}{sy}', (.6, .25, .08), (sx * (R + 2.0), sy * (R - .2), 7.05), glow('CW_Street', 0xffd8a0, 40), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k in range(4):
        clip(reds[k], 'walk', 'scale', [(0, (1, 1, 1)), (1.0, (1, 1, 1)), (1.05, OFF), (5.0, OFF), (5.05, (1, 1, 1)), (D_, (1, 1, 1))])
        greens[k].scale = OFF
        clip(greens[k], 'walk', 'scale', [(0, OFF), (1.0, OFF), (1.05, (1, 1, 1)), (5.0, (1, 1, 1)), (5.05, OFF), (D_, OFF2)])
        for v, c in enumerate(counts[k]):
            c.scale = OFF; t0 = 1.05 + v * 1.3
            clip(c, 'walk', 'scale', [(0, OFF), (t0 - .01, OFF), (t0, (1, 1, 1)), (t0 + 1.3, (1, 1, 1)), (t0 + 1.31, OFF), (D_, OFF2)])
        clip(greens[k], 'blink', 'scale', [(t, (1, 1, 1) if int(t * 4) % 2 == 0 else OFF) for t in [i / 4 for i in range(25)]])
        for j, l in enumerate(car_lights[k]):
            on = ((0, 2.5), (2.5, 3.2), (3.2, 6.0))[(j + (k % 2) * 2) % 3]
            ks = [(0, (1, 1, 1) if on[0] == 0 else OFF)]
            if on[0] > 0: ks += [(on[0] - .01, OFF), (on[0], (1, 1, 1))]
            if on[1] < D_: ks += [(on[1], (1, 1, 1)), (on[1] + .01, OFF), (D_, OFF2)]
            else: ks += [(D_, (1, 1, 1))]
            if on[0] > 0: l.scale = OFF
            clip(l, 'traffic', 'scale', ks)
    return rt

def photo_fn(k):
    def fn(im, d):
        W, H_ = im.size
        for y in range(H_): d.line([(0, y), (W, y)], fill=((250, 230, 236), (230, 240, 250))[k][:2] + (240 - y // 8,))
        d.ellipse([W * .3, H_ * .2, W * .45, H_ * .45], fill=(70, 60, 60)); d.rectangle([W * .27, H_ * .45, W * .48, H_ * .95], fill=(30, 30, 40))
        d.ellipse([W * .55, H_ * .22, W * .7, H_ * .47], fill=(80, 60, 50)); d.polygon([(W * .5, H_ * .95), (W * .62, H_ * .47), (W * .76, H_ * .95)], fill=(250, 250, 250))
        d.text((W / 2, H_ * .1), ('저희 결혼합니다', '와 주셔서 감사합니다')[k], font=ImageFont.truetype(FK, 46), fill=(160, 90, 110), anchor='mm')
    return fn

def buffet(rt):
    X0, X1, Y0, Y1, H = -8, 8, -6, 6, 4.5
    rr = random.Random(1872)
    uv_box(box('floor', (16, 12, .04), (0, 0, -.02), mat('BF_Carpet', 0x8a5a52, 0, .9, tex='carpet_gray_col.jpg', ntex='carpet_gray_nrm.jpg'), rt), 2.0)
    box('ceiling', (16, 12, .04), (0, 0, H + .02), mat('BF_Ceil', 0xf4efe4, .1, .6), rt)
    wm = mat('BF_Wall', 0xf2e8d8, .1, .5)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(1.0, 3.0, 0, 2.6)]), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.2)
    for q in range(8): box(f'panel{q}', (1.6, .03, 3.0), (-7 + q * 2.0, Y1 - .11, 1.8), mat('BF_Panel', 0xe8dcc4, .2, .4), rt)
    # tables
    cloth = mat('BF_Cloth', 0xf8f6f2, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=.8); cover = mat('BF_Cover', 0xf4f0ea, 0, .7, ntex='fabric_gray_nrm.jpg')
    for ti in range(9):
        x = -4.5 + (ti % 3) * 3.6; y = -3.4 + (ti // 3) * 2.9
        lathe(f't{ti}_cloth', [(0, .76), (.85, .76), (.88, .72), (.9, .1), (.92, .02)], (x, y, 0), cloth, rt, 32, close_bot=False)
        for q in range(8):
            a = q * PI / 4; cx, cy = x + 1.15 * math.cos(a), y + 1.15 * math.sin(a)
            g = node(f't{ti}_ch{q}', rt, (cx, cy, 0), (0, 0, a - PI / 2))
            rbox(f't{ti}_ch{q}_s', (.42, .42, .5), (0, 0, .25), cover, g, .03)
            rbox(f't{ti}_ch{q}_b', (.42, .08, .55), (0, .22, .75), cover, g, .03)
            box(f't{ti}_ch{q}_sash', (.12, .085, .3), (0, .22, .7), mat('BF_Sash', 0xc8a050, .3, .4), g)
            cyl(f't{ti}_plate{q}', .12, .01, (x + .7 * math.cos(a), y + .7 * math.sin(a), .77), mat('BF_Plate', 0xffffff, 0, .2, coat=.6), rt, 20)
            cyl(f't{ti}_glass{q}', .03, .14, (x + .62 * math.cos(a + .25), y + .62 * math.sin(a + .25), .77), mat('BF_Glass', 0xeef4f4, 0, .03, alpha=.3, transm=.8), rt, 12)
        cyl(f't{ti}_vase', .06, .22, (x, y, .77), mat('BF_Vase', 0xe8f0f4, 0, .05, alpha=.5), rt, 14)
        for q in range(7): sphere(f't{ti}_fl{q}', .06, (x + rr.uniform(-.1, .1), y + rr.uniform(-.1, .1), 1.0 + rr.uniform(0, .1)), mat(f'BF_Flower{q % 3}', (0xf0c8d0, 0xffffff, 0xe8a0b0)[q % 3], 0, .6), rt, 8, 6)
        sign(f't{ti}_num', [str(ti + 1)], .14, .1, (x + .35, y, .82), (255, 255, 255), (160, 120, 60), rt, res=(140, 100), emit=0)
    # buffet line along the back wall
    bl = node('buffet_line', rt, (0, Y1 - 1.0, 0))
    box('bl_counter', (10, .9, .9), (0, 0, .45), mat('BF_Counter', 0x3a2a22, 0, .4, tex='wood_dark_col.jpg', coat=.5), bl)
    box('bl_top', (10.1, 1.0, .05), (0, 0, .92), mat('BF_Top', 0xffffff, 0, .1, tex='marble_white_col.jpg', coat=1), bl)
    box('bl_sneeze', (9.6, .02, .4), (0, -.35, 1.35), mat('BF_GlassG', 0xeef4f4, 0, .03, alpha=.2, transm=.9), bl, rot=(-.3, 0, 0))
    lids = []
    foods = (0xc86a2a, 0xe8d8a0, 0x8a3a1a, 0x5a9a3a, 0xe8b040, 0xd84a3a, 0xf0e8d8, 0x6a4a2a)
    for q in range(8):
        x = -4.2 + q * 1.2
        box(f'chafe{q}_pan', (.9, .55, .1), (x, .05, 1.0), mat('BF_Steel', 0xd8dcdf, .9, .2), bl)
        for k in range(12): sphere(f'chafe{q}_f{k}', .05, (x + rr.uniform(-.35, .35), .05 + rr.uniform(-.2, .2), 1.06), mat(f'BF_Food{q}', foods[q], 0, .4, coat=.6), bl, 6, 4, scale=(1.4, 1, .6))
        lid = node(f'lid{q}', bl, (x, .32, 1.05))
        lathe(f'lid{q}_s', [(0, .18), (.1, .17), (.24, .12), (.3, .02), (.3, 0)], (0, -.27, 0), mat('BF_Steel', 0xd8dcdf, .9, .2), lid, 24, close_bot=False).scale = (1.5, .95, 1)
        lids.append(lid)
        sign(f'chafe{q}_tag', [('갈비찜', '잡채', '불고기', '나물', '튀김', '해물찜', '떡', '육전')[q]], .3, .08, (x, -.46, .96), (255, 255, 255), (60, 40, 30), bl, rot=(-.6, 0, 0), res=(300, 80), emit=0)
    # sushi + dessert
    box('sushi_counter', (2.4, .8, .95), (-6.4, 1.5, .475), mat('BF_Counter', 0x3a2a22, 0, .4, tex='wood_dark_col.jpg', coat=.5), rt)
    for q in range(24): rbox(f'sushi{q}', (.06, .03, .03), (-7.3 + (q % 12) * .15, 1.4 + (q // 12) * .2, .97), mat(f'BF_Sushi{q % 3}', (0xf07a50, 0xf0f0f0, 0xd83a2a)[q % 3], 0, .3, coat=.6), rt, .01)
    box('dessert_table', (2.4, .8, .95), (6.4, 1.5, .475), mat('BF_Counter', 0x3a2a22, 0, .4, tex='wood_dark_col.jpg', coat=.5), rt)
    for q in range(3):
        lathe(f'tier{q}', [(0, 0), (.2 - q * .05, 0), (.2 - q * .05, .02)], (6.0 + q * .4, 1.5, .95), mat('BF_Plate', 0xffffff, 0, .2, coat=.6), rt, 20)
        for k in range(6): sphere(f'cake{q}{k}', .03, (6.0 + q * .4 + rr.uniform(-.12, .12), 1.5 + rr.uniform(-.12, .12), .99), mat(f'BF_Cake{k % 3}', (0xf0c8d0, 0x8a5a3a, 0xf0e8c0)[k % 3], 0, .5), rt, 8, 6)
    box('fridge', (1.0, .6, 1.9), (X1 - .4, -1.0, .95), mat('BF_Fridge', 0x2a2a2e, .4, .3), rt)
    box('fridge_glass', (.9, .02, 1.6), (X1 - .71, -1.0, 1.05), mat('BF_GlassG', 0xeef4f4, 0, .03, alpha=.2, transm=.9), rt, rot=(0, 0, PI / 2))
    for lv in range(4):
        for q in range(5): cyl(f'drink{lv}{q}', .03, .2, (X1 - .5, -1.3 + q * .15, .35 + lv * .4), mat(f'BF_Drink{q % 3}', (0x3a8a3a, 0xd83a2a, 0xe8c030)[q % 3], 0, .2, coat=.6), rt, 10)
    cart = node('staff_cart', rt, (5.5, -4.5, 0))
    for z in (.25, .75): box(f'cart_shelf{z}', (.9, .5, .03), (0, 0, z), M_satin(), cart)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'cart_p{sx}{sy}', (sx * .43, sy * .23, .05), (sx * .43, sy * .23, .78), .012, M_satin(), cart, 4)
    for q in range(6): cyl(f'cart_plate{q}', .12, .01, (0, 0, .27 + q * .012), mat('BF_Plate', 0xffffff, 0, .2, coat=.6), cart, 20)
    # screens + chandeliers
    scr = []
    for sx in (-1, 1):
        box(f'scr_frame{sx}', (2.4, .08, 1.4), (sx * 4.5, Y1 - .15, 3.3), M_blackgloss(), rt)
        for k in range(2):
            scr.append((plane_uv(f'scr{sx}_{k}', 2.3, 1.3, (sx * 4.5, Y1 - .2, 3.3), mat(f'BF_Photo{k}', 0xffffff, 0, .3, tex=_tex(f'bf_photo{k}.jpg', (920, 520), photo_fn(k)), emit=0xffffff, emit_s=1.2, emit_tex=True), rt), k))
    crystals = []
    for k, (x, y) in enumerate(((-4.5, -2.0), (0, 0), (4.5, -2.0))):
        ch = node(f'chand{k}', rt, (x, y, H - .2))
        stick(f'chand{k}_rod', (0, 0, 0), (0, 0, -.5), .015, mat('BF_Gold', 0xd8b048, .9, .3), ch, 6)
        for ring in range(3):
            r_ = .7 - ring * .2
            torus(f'chand{k}_ring{ring}', r_, .015, (0, 0, -.6 - ring * .2), mat('BF_Gold', 0xd8b048, .9, .3), ch, 32, 4)
            for q in range(10 - ring * 2):
                a = q * 2 * PI / (10 - ring * 2)
                cr = node(f'chand{k}_cr{ring}_{q}', ch, (r_ * math.cos(a), r_ * math.sin(a), -.66 - ring * .2))
                sphere(f'chand{k}_cr{ring}_{q}_s', .03, (0, 0, 0), glow('BF_Crystal', 0xfff4e0, 18), cr, 6, 4, scale=(1, 1, 1.8))
                crystals.append(cr)
    lights = node('lights', rt)
    for x in (-6, -2, 2, 6):
        for y in (-4, -1, 2): cyl(f'dl{x}{y}', .12, .02, (x, y, H - .02), glow('BF_Down', 0xfff4e4, 18), lights, 16)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for q, lid in enumerate(lids):
        clip(lid, 'lids', 'rotation_euler', [(0, (0, 0, 0)), (.4 + q * .15, (0, 0, 0)), (1.0 + q * .15, (-1.6, 0, 0)), (D_, (-1.6, 0, 0))])
    for p, k in scr:
        if k: p.scale = OFF
        clip(p, 'screen', 'scale', [(0, (1, 1, 1) if k == 0 else OFF), (2.0, (1, 1, 1) if k == 0 else OFF), (2.05, OFF if k == 0 else (1, 1, 1)), (D_, OFF2 if k == 0 else (1, 1, 1))])
    for q, cr in enumerate(crystals):
        clip(cr, 'chandelier', 'scale', [(t, (1, 1, 1) if (int(t * 6) + q) % 4 else (.4, .4, .4)) for t in [i / 6 for i in range(25)]])
    return rt

for f in (crosswalk, buffet): f.keep_origin = True
ASSETS = {'ka_set_crosswalk': crosswalk, 'ka_set_buffet_hall': buffet}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
