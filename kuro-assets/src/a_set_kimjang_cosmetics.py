"""Sets: a family kimjang yard and a department-store cosmetics floor.
ka_set_kimjang: a country-house yard on kimjang day (12 x 10 m): big red rubber basins of salted napa cabbage, a
  basin of red seasoning, mats with cabbage halves, radish, a pile of whole cabbages, kimchi tubs, a large iron
  pot on a gas burner, onggi jars on a stone stand, a wooden maru edge, a water tap and a washing tub, a clothes
  line and a persimmon tree.  Clips: 'illuminate', 'steam' (pot steams), 'rub' (a cabbage half is rubbed and
  flipped), 'leaves' (the tree sways).
ka_set_cosmetics_floor: KURO 백화점 1층 화장품관 (14 x 10 m): glossy white marble floor, four brand counters with
  lit back walls, testers and mirrors, a glass gondola, a promotion stage with a giant bottle, ring-light mirrors,
  stools, ceiling coves and a floor directory sign.  Clips: 'illuminate', 'spin' (the giant bottle turns), 'screen'
  (the ad screen changes), 'sparkle' (twinkle lights on the stage).
All brand names fictional (KURO ...).  run: python3 a_set_kimjang_cosmetics.py [name ...]"""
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

def cut_fn(red):
    def fn(im, d):
        W, H_ = im.size
        base = (232, 220, 150) if not red else (200, 60, 36)
        d.rectangle([0, 0, W, H_], fill=(0, 0, 0)); d.ellipse([0, 0, W - 1, H_ - 1], fill=base)
        for q in range(9):
            t = q / 9; x0 = W * (.04 + t * .38); y0 = H_ * (.06 + t * .4)
            c = (110 + int(100 * t), 160 + int(60 * t), 70 + int(70 * t)) if not red else (150 + int(40 * t), 30 + int(20 * t), 20)
            d.ellipse([x0, y0, W - x0 * .6, H_ - y0], outline=((250, 248, 230) if not red else (230, 90, 60)), width=5)
            d.arc([x0, y0, W - x0 * .6, H_ - y0], 120, 240, fill=c, width=14)
        d.ellipse([W * .62, H_ * .4, W * .78, H_ * .6], fill=(246, 236, 170) if not red else (210, 80, 50))
    return fn

def cabbage_half(name, parent, loc, rot, red=False):
    g = node(name, parent, loc, rot)
    o = lathe(f'{name}_out', [(0, -.055), (.05, -.05), (.085, -.032), (.1, -.004), (.1, 0)], (0, 0, 0), mat('KJ_CabOut2' if not red else 'KJ_CabOutR', 0x6a9a3a if not red else 0xa83a22, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=2.5, coat=.3 if red else 0), g, 20, close_top=False)
    o.scale = (1.05, 2.1, 1)
    cols = ((0x8ab84a, 0xf4f0d0, 0xe8e098, 0xf6f2dc, 0xeadc8a, 0xf2e8b0) if not red else (0xa8301c, 0xd8583a, 0xc0401e, 0xe06a44, 0xb83a1e, 0xe87a50))
    for i in range(6):
        k = 1 - i * .15
        c = cyl(f'{name}_cut{i}', .1 * k, .003, (0, .07 * (1 - k), -.003 + i * .0012), mat(f'KJ_Layer{int(red)}{i}', cols[i], 0, .45, coat=.3 if not red else .7), g, 24)
        c.scale = (1.05, 2.1, 1)
    return g

def kimjang(rt):
    rr = random.Random(182)
    uv_box(box('ground', (12, 10, .04), (0, 0, -.02), mat('KJ_Dirt', 0xffffff, 0, .9, tex='dirt_col.jpg', ntex='dirt_nrm.jpg'), rt), 3.0)
    uv_box(box('cement', (6, 4.5, .06), (-.5, .2, .01), mat('KJ_Cement', 0x9a968e, 0, .85, tex='concrete_col.jpg', ntex='concrete_nrm.jpg'), rt), 2.0)
    # house edge with maru at the back
    hs = node('house', rt, (0, 4.2, 0))
    uv_box(box('maru', (8.0, 1.2, .5), (0, 0, .25), mat('KJ_Maru', 0x8a6a42, 0, .6, tex='wood_oak_col.jpg'), hs), 1.0)
    for q in range(5): stick(f'pillar{q}', (-3.8 + q * 1.9, .55, .5), (-3.8 + q * 1.9, .55, 2.8), .09, mat('KJ_Pillar', 0x7a5a38, 0, .6, tex='wood_dark_col.jpg'), hs, 8)
    uv_box(box('wall', (8.0, .15, 2.3), (0, .75, 1.65), mat('KJ_Wall', 0xe8dcc0, 0, .8, tex='stucco_white_col.jpg', ntex='stucco_white_nrm.jpg'), hs), 1.5)
    for q in range(3): box(f'door{q}', (1.2, .04, 1.6), (-2.5 + q * 2.5, .66, 1.4), mat('KJ_Hanji', 0xf4ecd8, 0, .8), hs)
    box('roof', (9.0, 2.4, .2), (0, .3, 3.0), mat('KJ_Roof', 0x4a4a4e, .2, .6, tex='giwa_col.jpg', ntex='giwa_nrm.jpg'), hs, rot=(-.25, 0, 0))
    # basins
    red_rubber = mat('KJ_Rubber', 0xc8281e, 0, .45, coat=.3)
    pans = []
    for k, (x, y, kind) in enumerate(((-2.0, .8, 'salt'), (-.2, 1.0, 'season'), (1.6, .6, 'salt'))):
        lathe(f'basin{k}', [(.3, 0), (.55, .03), (.7, .3), (.72, .32), (.68, .32)], (x, y, .04), red_rubber, rt, 32, close_top=False)
        if kind == 'season':
            cyl(f'seasoning{k}', .64, .18, (x, y, .08), mat('KJ_Season', 0xb82a1a, 0, .5, coat=.6, ntex='fabric_gray_nrm.jpg', nstr=3.0), rt, 32)
            for q in range(20): sphere(f'radish_str{k}{q}', .02, (x + rr.uniform(-.4, .4), y + rr.uniform(-.4, .4), .27), mat('KJ_RadStr', 0xd84a2a, 0, .5), rt, 4, 3, scale=(3, .5, .5))
        else:
            for q in range(9):
                a = q * .7; r_ = .1 + .14 * (q % 3)
                cabbage_half(f'b{k}_c{q}', rt, (x + r_ * math.cos(a), y + r_ * math.sin(a), .25 + (q % 2) * .04), (rr.uniform(-.2, .2), rr.uniform(-.2, .2), a))
    # mats with work
    box('mat', (2.6, 1.4, .01), (-.4, -.8, .045), mat('KJ_Mat', 0x2a5ab0, 0, .6), rt)
    for q in range(8): cabbage_half(f'mat_c{q}', rt, (-1.4 + (q % 4) * .55, -1.15 + (q // 4) * .7, .1), (0, 0, PI / 2 + rr.uniform(-.2, .2)), red=q < 3)
    rub = cabbage_half('rub_cabbage', rt, (.65, -.6, .1), (0, 0, PI / 2), red=True)
    for q in range(4): sphere(f'radish{q}', .07, (-2.6 + q * .2, -1.9, .07), mat('KJ_Radish', 0xf0f0e8, 0, .4), rt, 12, 8, scale=(1, 1, 2.2)) if False else None
    for q in range(6):
        g = node(f'radish{q}', rt, (-2.8 + q * .22, -1.8, .07), (0, PI / 2, rr.uniform(-.3, .3)))
        sphere(f'radish{q}_b', .07, (0, 0, 0), mat('KJ_Radish', 0xf0f0e8, 0, .4), g, 12, 8, scale=(1, 1, 2.4))
        sphere(f'radish{q}_t', .06, (0, 0, .17), mat('KJ_RadTop', 0x6aa04a, 0, .6), g, 8, 6, scale=(1, 1, 1.2))
    for q in range(24):
        a = rr.uniform(0, 2 * PI); r_ = rr.uniform(0, .7)
        sphere(f'pile{q}', .14, (3.4 + r_ * math.cos(a), -1.0 + r_ * math.sin(a), .12 + (.7 - r_) * .35), mat('KJ_Whole', 0x8ab84a, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=2.0), rt, 12, 8, scale=(1, 1, 1.5))
    for q in range(4):
        cyl(f'tub{q}', .22, .35, (-3.6 + q * .5, .2, .04), mat('KJ_Tub', 0x3a8a3a if q % 2 else 0xe8e8e4, 0, .4), rt, 20)
        cyl(f'tub{q}_lid', .23, .03, (-3.6 + q * .5, .2, .39), mat('KJ_TubLid', 0xe8c020, 0, .4), rt, 20)
    # gas burner pot
    cyl('burner', .3, .25, (3.2, 1.8, 0), M_blackmatte(), rt, 16)
    lathe('pot', [(.05, 0), (.4, .05), (.46, .3), (.5, .34)], (3.2, 1.8, .25), mat('KJ_Pot', 0xb8bcc0, .8, .3), rt, 28, close_top=False)
    cyl('pot_water', .44, .01, (3.2, 1.8, .55), mat('KJ_Broth', 0xd8c49a, 0, .1, coat=.8), rt, 28)
    puffs = []
    for q in range(4):
        p = sphere(f'steam{q}', .1, (3.2, 1.8, .7), mat('KJ_Steam', 0xffffff, 0, .9, alpha=.06), rt, 10, 6); p.scale = OFF; puffs.append((p, q))
    # jars, tap, clothes line, tree
    box('jar_stand', (2.4, 1.0, .3), (-4.6, 2.6, .15), mat('KJ_Stone', 0xffffff, 0, .7, tex='stone_gray_col.jpg'), rt)
    for q in range(5):
        x = -5.5 + q * .45; s_ = (.32, .26, .38, .22, .3)[q]
        lathe(f'onggi{q}', [(s_ * .5, 0), (s_ * .95, s_ * .5), (s_, s_ * 1.0), (s_ * .7, s_ * 1.6), (s_ * .55, s_ * 1.7)], (x, 2.6, .3), mat('KJ_Onggi', 0x5a3a22, 0, .3, coat=.6), rt, 24, close_top=False)
        cyl(f'onggi{q}_lid', s_ * .62, .04, (x, 2.6, .3 + s_ * 1.7), mat('KJ_Onggi', 0x5a3a22, 0, .3, coat=.6), rt, 24)
    stick('tap_pipe', (4.6, -2.6, 0), (4.6, -2.6, .8), .03, mat('KJ_Pipe', 0x3a6a3a, .3, .5), rt, 6)
    stick('tap_spout', (4.6, -2.6, .8), (4.45, -2.6, .78), .02, M_chrome(), rt, 6)
    lathe('wash_tub', [(.3, 0), (.45, .03), (.55, .25)], (4.4, -2.6, 0), mat('KJ_Blue', 0x2a6ab8, 0, .4), rt, 24, close_top=False)
    cyl('wash_water', .52, .01, (4.4, -2.6, .2), mat('KJ_Water', 0x9ab8c8, .1, .05, coat=1, alpha=.7), rt, 24)
    for sy in (-1, 1): stick(f'line_pole{sy}', (-5.3, sy * 2.5 - .5, 0), (-5.3, sy * 2.5 - .5, 2.0), .03, M_satin(), rt, 6)
    stick('line', (-5.3, -3.0, 1.95), (-5.3, 2.0, 1.95), .004, mat('KJ_Line', 0xe8e8e4, 0, .5), rt, 3)
    for q in range(4): box(f'cloth{q}', (.01, .45, .6), (-5.3, -2.5 + q * 1.0, 1.62), mat(f'KJ_Cloth{q % 3}', (0xf0c8d0, 0xe8e8e4, 0x8aa8d8)[q % 3], 0, .8, ntex='fabric_gray_nrm.jpg'), rt, rot=(0, 0, rr.uniform(-.1, .1)))
    stick('trunk', (5.0, 3.2, 0), (4.8, 3.0, 2.0), .14, mat('KJ_Bark', 0x5a4030, 0, .9, ntex='concrete_nrm.jpg'), rt, 10)
    crown = node('crown', rt, (4.8, 3.0, 2.0))
    for q in range(26):
        a = rr.uniform(0, 2 * PI); r_ = rr.uniform(.2, 1.4)
        sphere(f'leaf{q}', rr.uniform(.3, .5), (math.cos(a) * r_, math.sin(a) * r_, rr.uniform(0, 1.0)), mat(f'KJ_Leaf{q % 2}', (0xc88a2a, 0xa86a1a)[q % 2], 0, .8, ntex='fabric_gray_nrm.jpg', nstr=2.5), crown, 8, 6, scale=(1, 1, .7))
    for q in range(10): sphere(f'persimmon{q}', .05, (rr.uniform(-1.2, 1.2), rr.uniform(-1.2, 1.2), rr.uniform(-.3, .5)), mat('KJ_Persimmon', 0xf06a14, 0, .3, coat=.5), crown, 10, 8)
    lights = node('lights', rt)
    for x in (-2.5, 2.5): sphere(f'bulb{x}', .07, (x, 4.6, 2.5), glow('KJ_Bulb', 0xffd8a0, 30), lights, 10, 6)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for p, q in puffs:
        t0 = q * .9
        ks = [(0, OFF)] + ([(t0 - .01, OFF)] if t0 > 0 else []) + [(t0, (1, 1, 1)), (t0 + 1.5, (3, 3, 3)), (t0 + 1.52, OFF2)]
        if t0 + 1.52 < D_: ks.append((D_, OFF2))
        clip(p, 'steam', 'scale', ks)
        clip(p, 'steam', 'location', [(0, (3.2, 1.8, .7)), (t0, (3.2, 1.8, .7)), (t0 + 1.5, (3.3, 1.8, 1.6)), (D_, (3.3, 1.8, 1.6))])
    clip(rub, 'rub', 'location', [(t, (.65 + .06 * math.sin(t * 9), -.6, .1 + (.12 * math.sin((t - 2) / 1.0 * PI) if 2 < t < 3 else 0))) for t in [i / 10 for i in range(41)]])
    clip(rub, 'rub', 'rotation_euler', [(0, (0, 0, PI / 2)), (2.0, (0, 0, PI / 2)), (3.0, (0, PI, PI / 2)), (D_, (0, PI, PI / 2))])
    clip(crown, 'leaves', 'rotation_euler', [(t, (.03 * math.sin(t * 1.5), .02 * math.sin(t * 1.2 + 1), 0)) for t in [i / 8 for i in range(33)]])
    return rt

def brand_fn(k):
    def fn(im, d):
        W, H_ = im.size; bgs = ((250, 244, 240), (20, 20, 24), (240, 220, 228), (220, 236, 230)); fg = ((180, 140, 90), (240, 210, 140), (180, 60, 100), (40, 110, 90))
        d.rectangle([0, 0, W, H_], fill=bgs[k])
        d.text((W / 2, H_ * .35), ('KURO BEAUTÉ', 'KURO NOIR', 'KURO ROSE', 'KURO VERT')[k], font=ImageFont.truetype(FK, 80), fill=fg[k], anchor='mm')
        d.text((W / 2, H_ * .62), ('스킨케어', '메이크업', '향수', '자연주의')[k], font=ImageFont.truetype(FK, 40), fill=fg[k], anchor='mm')
        d.ellipse([W * .4, H_ * .72, W * .6, H_ * .95], outline=fg[k], width=5)
    return fn

def ad_fn(k):
    def fn(im, d):
        W, H_ = im.size
        if k == 0:
            for y in range(H_): d.line([(0, y), (W, y)], fill=(250 - y // 6, 220 - y // 8, 230))
            d.text((W / 2, H_ * .4), '겨울 한정 세트', font=ImageFont.truetype(FK, 64), fill=(140, 40, 80), anchor='mm'); d.text((W / 2, H_ * .65), '20% 할인 · 1층 행사장', font=ImageFont.truetype(FK, 40), fill=(90, 40, 60), anchor='mm')
        else:
            d.rectangle([0, 0, W, H_], fill=(20, 24, 40)); d.text((W / 2, H_ * .4), 'KURO NOIR 신제품', font=ImageFont.truetype(FK, 60), fill=(240, 210, 140), anchor='mm')
            d.ellipse([W * .42, H_ * .55, W * .58, H_ * .9], fill=(240, 210, 140))
    return fn

def cosmetics(rt):
    X0, X1, Y0, Y1, H = -7, 7, -5, 5, 4.2
    rr = random.Random(1822)
    uv_box(box('floor', (14, 10, .04), (0, 0, -.02), mat('CO_Floor', 0xffffff, 0, .08, tex='marble_white_col.jpg', coat=1.0), rt), 3.0)
    box('ceiling', (14, 10, .04), (0, 0, H + .02), mat('CO_Ceil', 0xf4f2ee, 0, .8), rt)
    wm = mat('CO_Wall', 0xf0ece6, 0, .5)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(5, 9, 0, 3.0)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.2)
    # brand counters: 2 on the back wall, 2 on the side walls
    spots = (((-3.5, Y1 - .5), 0), ((3.5, Y1 - .5), 0), ((X0 + .5, 0), PI / 2), ((X1 - .5, 0), -PI / 2))
    for k, ((x, y), rz) in enumerate(spots):
        g = node(f'counter{k}', rt, (x, y, 0), (0, 0, rz))
        tone = (0xf4ece2, 0x1a1a1e, 0xf0d8e0, 0xd8ece4)[k]
        box(f'c{k}_wall', (3.4, .12, 3.0), (0, .35, 1.5), mat(f'CO_BWall{k}', tone, .1, .4), g)
        plane_uv(f'c{k}_logo', 2.6, 1.0, (0, .28, 2.3), mat(f'CO_Logo{k}', 0xffffff, 0, .4, tex=_tex(f'co_brand{k}.jpg', (1040, 400), brand_fn(k)), emit=0xffffff, emit_s=.5, emit_tex=True), g)
        for lv in range(3):
            box(f'c{k}_shelf{lv}', (3.0, .25, .02), (0, .2, .9 + lv * .4), mat('CO_Glass', 0xeef6f8, 0, .02, alpha=.3, transm=.7), g)
            box(f'c{k}_led{lv}', (3.0, .02, .01), (0, .3, .88 + lv * .4), glow('CO_LED', 0xfff8f0, 8), g)
            for q in range(10):
                h = rr.choice((.12, .16, .2)); col = rr.choice(((0xf4e8e0, 0xd8b890), (0x1a1a1a, 0xd8b048), (0xe86a8a, 0xf0c8d0), (0x6aa88a, 0xe8f0e8))[k:k + 1] * 2)[0]
                cyl(f'c{k}_p{lv}{q}', .03, h, (-1.35 + q * .3, .18, .91 + lv * .4), mat(f'CO_Prod{k}{q % 2}', col if q % 2 else tone ^ 0x101010, .3 if k == 1 else 0, .2, coat=.8), g, 14)
        box(f'c{k}_desk', (2.4, .55, .95), (0, -.5, .475), mat(f'CO_Desk{k}', tone, .1, .3, coat=.6), g)
        box(f'c{k}_desk_top', (2.45, .6, .03), (0, -.5, .965), mat('CO_Top', 0xffffff, 0, .1, tex='marble_white_col.jpg', coat=1), g)
        for q in range(8): cyl(f'c{k}_tester{q}', .02, .08, (-.9 + q * .26, -.55, .98), mat(f'CO_Tester{q % 4}', (0xd84a6a, 0xa83a3a, 0xe8a080, 0xc85a8a)[q % 4], 0, .3, coat=.6), g, 10)
        rbox(f'c{k}_mirror', (.35, .05, .45), (.8, -.6, 1.2), M_chrome(), g, .02, rot=(.15, 0, 0))
        for sx in (-1, 1): cyl(f'c{k}_stool{sx}', .18, .65, (sx * .7, -1.25, 0), mat('CO_Stool', 0xe8d8c8, 0, .5), g, 16)
    # glass gondola + ring lights
    box('gondola', (2.4, .8, .9), (0, -1.2, .45), mat('CO_Gond', 0xf4f4f2, 0, .3, coat=.6), rt)
    box('gondola_glass', (2.3, .7, .35), (0, -1.2, 1.08), mat('CO_Glass', 0xeef6f8, 0, .02, alpha=.3, transm=.7), rt)
    for q in range(12): cyl(f'gp{q}', .035, .12, (-1.0 + (q % 6) * .4, -1.4 + (q // 6) * .4, .9), mat(f'CO_Prod{q % 4}0', (0xf4e8e0, 0x1a1a1a, 0xe86a8a, 0x6aa88a)[q % 4], 0, .2, coat=.8), rt, 14)
    for k, x in enumerate((-4.5, 4.5)):
        stick(f'rl_pole{k}', (x * 1.25, 2.2, 0), (x * 1.25, 2.2, 1.5), .02, M_satin(), rt, 6)
        torus(f'ring_light{k}', .25, .025, (x * 1.25, 2.2, 1.5), glow('CO_Ring', 0xfff8f0, 10), rt, 32, 8, rot=(PI / 2, 0, 0))
    # promotion stage with giant bottle
    box('stage', (3.0, 2.0, .2), (0, 1.6, .1), mat('CO_Stage', 0xe8c8d0, 0, .4, coat=.6), rt)
    bottle = node('giant_bottle', rt, (0, 1.6, .2))
    lathe('gb_body', [(0, 0), (.4, 0), (.45, .05), (.45, 1.1), (.3, 1.35), (.15, 1.4)], (0, 0, 0), mat('CO_GBottle', 0xf0a0b8, 0, .03, alpha=.55, transm=.7, coat=1), bottle, 32)
    lathe('gb_juice', [(0, 0), (.38, 0), (.4, .05), (.4, .9), (0, .9)], (0, 0, .03), mat('CO_GJuice', 0xe86a90, 0, .1, alpha=.7), bottle, 32)
    cyl('gb_cap', .18, .4, (0, 0, 1.4), mat('CO_Gold', 0xd8b048, .9, .2), bottle, 24)
    sign('gb_label', ['KURO ROSE'], .5, .14, (0, -.46, .6), (255, 255, 255), (180, 60, 100), bottle, res=(400, 110), emit=.2)
    twinkles = []
    for q in range(16):
        a = q * 2 * PI / 16
        tw = node(f'twinkle{q}', rt, (1.3 * math.cos(a), 1.6 + .9 * math.sin(a), .22)); sphere(f'twinkle{q}_s', .025, (0, 0, 0), glow('CO_Twinkle', 0xfff0d8, 20), tw, 6, 4)
        twinkles.append(tw)
    box('ad_frame', (2.2, .08, 1.3), (0, Y1 - .15, 3.4) if False else (0, Y1 - .12, 3.4), M_blackgloss(), rt)
    ads = [plane_uv(f'ad{k}', 2.1, 1.2, (0, Y1 - .17, 3.4), mat(f'CO_Ad{k}', 0xffffff, 0, .3, tex=_tex(f'co_ad{k}.jpg', (840, 480), ad_fn(k)), emit=0xffffff, emit_s=1.3, emit_tex=True), rt) for k in range(2)]
    sign('directory', ['1F 화장품 · 향수', '2F 여성패션  3F 남성패션', 'B1 식품관'], .9, 1.4, (5.5, -3.8, 1.0), (40, 40, 44), (240, 220, 170), rt, rot=(0, 0, .5), res=(450, 700), emit=.6)
    lights = node('lights', rt)
    for x in (-4.5, -1.5, 1.5, 4.5):
        for y in (-3, 0, 2.5): cyl(f'dl{x}{y}', .14, .02, (x, y, H - .02), glow('CO_Down', 0xfffaf2, 18), lights, 16)
    for q in range(2): box(f'cove{q}', (12, .06, .03), (0, -3.5 + q * 7, H - .3), glow('CO_Cove', 0xfff0e0, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(bottle, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 2 * PI))], linear=True)
    clip(ads[0], 'screen', 'scale', [(0, (1, 1, 1)), (2.0, (1, 1, 1)), (2.05, OFF), (D_, OFF2)])
    ads[1].scale = OFF
    clip(ads[1], 'screen', 'scale', [(0, OFF), (2.0, OFF), (2.05, (1, 1, 1)), (D_, (1, 1, 1))])
    for q, tw in enumerate(twinkles):
        clip(tw, 'sparkle', 'scale', [(t, (1, 1, 1) if (int(t * 5) + q) % 3 else (.2, .2, .2)) for t in [i / 5 for i in range(21)]])
    return rt

for f in (kimjang, cosmetics): f.keep_origin = True
ASSETS = {'ka_set_kimjang': kimjang, 'ka_set_cosmetics_floor': cosmetics}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
