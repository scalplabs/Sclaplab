"""Sets: an izakaya pub and a band rehearsal room.
ka_set_izakaya: KURO 이자카야 (8 x 5.5 m): a wooden counter with stools facing an open grill, skewers on the
  grill, sake bottles and glasses, a back shelf, noren curtains, red paper lanterns, booth tables with partitions,
  a menu-strip wall, warm pendants and a sliding wooden front.  Clips: 'illuminate', 'grill' (skewers sizzle and
  smoke), 'lanterns' (lanterns sway), 'noren' (the noren curtain sways).
ka_set_band_room: KURO 합주실 B (6 x 5 m): acoustic-foam walls and carpet, a drum kit, two guitar amps and a
  bass amp, guitars on stands, a keyboard, mic stands with a mixer and PA speakers, cables, setlists and a red
  RECORDING light.  Clips: 'illuminate', 'drums' (sticks hit and cymbals shake), 'rec' (recording light blinks),
  'meter' (mixer meters bounce).
All names fictional (KURO).  run: python3 a_set_izakaya_bandroom.py [name ...]"""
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

def strips_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(60, 40, 26))
    items = ('닭꼬치 3,000', '파꼬치 3,000', '연어사시미 18,000', '가라아게 12,000', '오뎅탕 15,000', '야키소바 11,000', '하이볼 7,000', '사케 도쿠리 12,000', '모둠꼬치 16,000', '에다마메 4,000')
    sw = W / len(items)
    for i, t in enumerate(items):
        x = i * sw + 6; d.rectangle([x, 10, x + sw - 12, H_ - 10], fill=(246, 238, 214))
        for j, ch in enumerate(t.replace(' ', '')):
            d.text((x + (sw - 12) / 2, 30 + j * 32), ch, font=ImageFont.truetype(FK, 26), fill=(30, 20, 14) if not ch.isdigit() and ch != ',' else (160, 30, 20), anchor='mm')

def izakaya(rt):
    X0, X1, Y0, Y1, H = -4, 4, -2.75, 2.75, 2.7
    rr = random.Random(184)
    uv_box(box('floor', (8, 5.5, .04), (0, 0, -.02), mat('IZ_Floor', 0x4a3a2e, 0, .6, tex='stone_gray_col.jpg', ntex='stone_gray_nrm.jpg'), rt), 1.0)
    box('ceiling', (8, 5.5, .04), (0, 0, H + .02), mat('IZ_Ceil', 0x2a1e16, 0, .8, tex='wood_dark_col.jpg'), rt)
    for q in range(9): box(f'ceil_slat{q}', (.08, 5.5, .06), (-3.6 + q * .9, 0, H - .04), mat('IZ_Slat', 0x5a3a22, 0, .6, tex='wood_dark_col.jpg'), rt)
    wm = mat('IZ_Wall', 0xb89870, 0, .85, tex='stucco_sand_col.jpg', ntex='stucco_sand_nrm.jpg', nstr=.6)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.5, 7.5, 0, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.14)
    # sliding wooden front with lattice and noren
    for q in range(4):
        dg = node(f'front{q}', rt, (-2.6 + q * 1.75, Y0, 0))
        box(f'fr{q}_frame', (1.75, .05, 2.2), (0, 0, 1.1), mat('IZ_Frame', 0x6a4a2a, 0, .6, tex='wood_dark_col.jpg'), dg) if q in (0, 3) else None
        if q in (1, 2):
            for c in range(4): box(f'fr{q}_v{c}', (.04, .05, 2.2), (-.8 + c * .53, 0, 1.1), mat('IZ_Frame', 0x6a4a2a, 0, .6), dg)
            for c in range(5): box(f'fr{q}_h{c}', (1.6, .05, .04), (0, 0, .3 + c * .45), mat('IZ_Frame', 0x6a4a2a, 0, .6), dg)
            box(f'fr{q}_paper', (1.6, .01, 2.1), (0, .02, 1.1), mat('IZ_Shoji', 0xf4ecd4, 0, .8, alpha=.85), dg)
    noren = node('noren', rt, (0, Y0 - .1, 2.2))
    for q in range(4):
        box(f'noren{q}', (.42, .01, .7), (-.66 + q * .44, 0, -.35), mat('IZ_Noren', 0x1a2a4a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1.5), noren)
    sign('noren_txt', ['KURO'], .9, .25, (0, -.012, -.3), (26, 42, 74), (245, 240, 230), noren, res=(400, 110), emit=0)
    sign('shop_sign', ['KURO 이자카야 · 炭火串焼'], 3.0, .4, (0, Y0 - .09, 2.5), (40, 26, 18), (240, 210, 150), rt, res=(1200, 160), emit=.5)
    # counter facing the grill along the back wall
    box('counter', (5.0, .5, 1.05), (-.8, .9, .525), mat('IZ_Counter', 0x7a5232, 0, .5, tex='wood_oak_col.jpg'), rt)
    box('counter_top', (5.1, .6, .06), (-.8, .9, 1.08), mat('IZ_Hinoki', 0xd8b88a, 0, .35, tex='wood_pine_col.jpg', coat=.4), rt)
    for q in range(6):
        x = -2.4 + q * .8
        cyl(f'stool{q}', .18, .05, (x, .2, .7), mat('IZ_Stool', 0x5a3a22, 0, .6, tex='wood_dark_col.jpg'), rt, 16)
        stick(f'stool{q}_l', (x, .2, 0), (x, .2, .7), .03, M_blackmatte(), rt, 6)
        if q % 2 == 0:
            cyl(f'glass{q}', .035, .1, (x + .1, .85, 1.11), mat('IZ_Glass', 0xeef4f4, 0, .03, alpha=.3, transm=.8), rt, 14)
            cyl(f'beer{q}', .032, .07, (x + .1, .85, 1.115), mat('IZ_Highball', 0xf0c860, 0, .1, alpha=.7), rt, 14)
            box(f'plate{q}', (.25, .1, .01), (x - .1, .82, 1.115), mat('IZ_Plate', 0xe8e0d0, 0, .3, coat=.5), rt)
            for s in range(2): stick(f'skewer_p{q}{s}', (x - .2, .8 + s * .03, 1.13), (x, .82 + s * .03, 1.13), .004, mat('IZ_Bamboo', 0xd8c090, 0, .6), rt, 3)
    # grill behind the counter
    gr = node('grill', rt, (-.8, 1.6, 0))
    box('gr_body', (2.0, .5, .85), (0, 0, .425), mat('IZ_Steel', 0xa8acb0, .8, .35), gr)
    box('gr_coals', (1.8, .3, .04), (0, 0, .86), mat('IZ_Coal', 0xff5010, 0, .5, emit=0xff4a10, emit_s=3.0), gr)
    for q in range(10): stick(f'gr_bar{q}', (-.9, -.15 + q * .033, .92), (.9, -.15 + q * .033, .92), .004, M_satin(), gr, 3)
    skewers = []
    for q in range(10):
        sk = node(f'skewer{q}', gr, (-.8 + q * .18, 0, .94))
        stick(f'sk{q}_stick', (0, -.22, 0), (0, .2, 0), .003, mat('IZ_Bamboo', 0xd8c090, 0, .6), sk, 3)
        for p in range(4): sphere(f'sk{q}_m{p}', .022, (0, -.1 + p * .05, .012), mat(f'IZ_Meat{p % 2}', (0x9a5a2a, 0xe8e0b0)[p % 2 if q % 3 == 0 else 0], 0, .4, coat=.6), sk, 8, 6, scale=(1, 1, .8))
        skewers.append(sk)
    smoke = []
    for q in range(4):
        p = sphere(f'smoke{q}', .08, (-.6 + q * .4, 1.6, 1.0), mat('IZ_Smoke', 0xd8d4cc, 0, .9, alpha=.06), rt, 10, 6); p.scale = OFF; smoke.append((p, q))
    box('hood', (2.2, .7, .4), (-.8, 1.75, 2.3), mat('IZ_Steel', 0xa8acb0, .8, .35), rt)
    # back shelf
    box('shelf_back', (3.0, .3, 1.2), (2.4, Y1 - .2, 1.7), M_walnut(), rt)
    for lv in range(3):
        box(f'bshelf{lv}', (3.0, .3, .02), (2.4, Y1 - .2, 1.2 + lv * .38), M_walnut(), rt)
        for q in range(7):
            h = rr.choice((.25, .3, .2)); x = 1.1 + q * .4
            cyl(f'sake{lv}{q}', .045, h, (x, Y1 - .22, 1.21 + lv * .38), mat(f'IZ_Sake{q % 4}', (0x2a4a2a, 0xe8e8e0, 0x6a3a1a, 0x1a2a4a)[q % 4], 0, .15, coat=.8), rt, 14)
            cyl(f'sake{lv}{q}_n', .015, .06, (x, Y1 - .22, 1.21 + lv * .38 + h), mat(f'IZ_Sake{q % 4}', (0x2a4a2a, 0xe8e8e0, 0x6a3a1a, 0x1a2a4a)[q % 4], 0, .15), rt, 10)
    plane_uv('menu_strips', 3.4, .9, (-2.2, Y1 - .075, 1.9), mat('IZ_Menu', 0xffffff, 0, .7, tex=_tex('iz_menu.jpg', (1200, 340), strips_fn)), rt)
    # booths on the left side
    for k in range(2):
        y = -1.7 + k * 1.3
        box(f'booth{k}_t', (1.2, .7, .04), (-3.0, y, .72), mat('IZ_Hinoki', 0xd8b88a, 0, .35, tex='wood_pine_col.jpg', coat=.4), rt)
        stick(f'booth{k}_tl', (-3.0, y, 0), (-3.0, y, .7), .04, M_blackmatte(), rt, 6)
        box(f'booth{k}_part', (1.4, .04, 1.6), (-3.0, y + .65, .8), mat('IZ_Part', 0x6a4a2a, 0, .6, tex='wood_dark_col.jpg'), rt)
        for sx in (-1, 1): box(f'booth{k}_bench{sx}', (.4, .65, .45), (-3.0 + sx * .6, y, .225), mat('IZ_Bench', 0x8a2a1e, 0, .6, ntex='leather_brown_nrm.jpg'), rt)
        cyl(f'booth{k}_tok', .04, .14, (-2.9, y, .74), mat('IZ_Tok', 0xe8e0d0, 0, .3, coat=.6), rt, 14)
    lans = []
    for k, x in enumerate((-3.2, -1.6, 0, 1.6, 3.2)):
        lg = node(f'lantern{k}', rt, (x, -.6, H - .05))
        stick(f'lan{k}_cord', (0, 0, 0), (0, 0, -.35), .004, M_blackmatte(), lg, 3)
        sphere(f'lan{k}_body', .18, (0, 0, -.6), mat('IZ_Lantern', 0xd82a1e, 0, .7, emit=0xff5030, emit_s=2.5), lg, 16, 10, scale=(1, 1, 1.3))
        for z in (-.36, -.84): cyl(f'lan{k}_cap{z}', .1, .03, (0, 0, z - .015), M_blackmatte(), lg, 12)
        lans.append(lg)
    lights = node('lights', rt)
    for x in (-2.5, -.8, .9): sphere(f'pend{x}', .06, (x, .9, 1.9), glow('IZ_Pend', 0xffc078, 30), lights, 10, 6)
    for x in (-3.0, -1.0, 1.0, 3.0):
        for y in (-1.6, .4): cyl(f'idl{x}{y}', .1, .02, (x, y, H - .07), glow('IZ_Down', 0xffd8a8, 26), lights, 16)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for q, sk in enumerate(skewers):
        clip(sk, 'grill', 'rotation_euler', [(0, (0, 0, 0)), (1.0 + q * .1, (0, 0, 0)), (1.3 + q * .1, (0, PI, 0)), (D_, (0, PI, 0))])
    for p, q in smoke:
        t0 = q * .8
        ks = [(0, OFF)] + ([(t0 - .01, OFF)] if t0 > 0 else []) + [(t0, (1, 1, 1)), (t0 + 1.4, (3, 3, 3)), (t0 + 1.42, OFF2)]
        if t0 + 1.42 < D_: ks.append((D_, OFF2))
        clip(p, 'grill', 'scale', ks)
        x = -.6 + q * .4
        clip(p, 'grill', 'location', [(0, (x, 1.6, 1.0)), (t0, (x, 1.6, 1.0)), (t0 + 1.4, (x + .1, 1.7, 2.0)), (D_, (x + .1, 1.7, 2.0))])
    for k, lg in enumerate(lans):
        clip(lg, 'lanterns', 'rotation_euler', [(t, (.05 * math.sin(t * 1.6 + k), .04 * math.sin(t * 1.3 + k * .7), 0)) for t in [i / 8 for i in range(33)]])
    clip(noren, 'noren', 'rotation_euler', [(t, (-.12 * abs(math.sin(t * 1.2)), 0, 0)) for t in [i / 8 for i in range(33)]])
    return rt

def setlist_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 250, 246)); f = ImageFont.truetype(FK, 30)
    d.text((W / 2, 34), 'SETLIST · KURO 밴드', font=ImageFont.truetype(FK, 34), fill=(20, 20, 20), anchor='mm')
    for i, t in enumerate(('1. 새벽 세 시', '2. 옥상에서', '3. 너의 이름', '4. 마지막 버스', '5. (앵콜) 처음처럼')): d.text((40, 90 + i * 54), t, font=f, fill=(40, 40, 40))

def band_room(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.5, 2.5, 2.6
    rr = random.Random(1842)
    uv_box(box('floor', (6, 5, .04), (0, 0, -.02), mat('BR_Carpet', 0x3a3a46, 0, .95, tex='carpet_gray_col.jpg', ntex='carpet_gray_nrm.jpg'), rt), 1.2)
    box('ceiling', (6, 5, .04), (0, 0, H + .02), mat('BR_Ceil', 0x1a1a1e, 0, .9), rt)
    wm = mat('BR_Wall', 0x2a2a34, 0, .9)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(.3, 1.2, 0, 2.1)]), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    foam = mat('BR_Foam', 0x5a2a6a, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=3.0); foam2 = mat('BR_Foam2', 0x2a2a3a, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=3.0)
    for q in range(12):
        for z in range(4): box(f'fb{q}{z}', (.45, .05, .45), (-2.75 + q * .5, Y1 - .085, .5 + z * .5), foam if (q + z) % 2 else foam2, rt, rot=(0, .785 * ((q + z) % 2), 0))
    for q in range(9):
        for z in range(4): box(f'fl{q}{z}', (.05, .45, .45), (X0 + .085, -2.0 + q * .5, .5 + z * .5), foam2 if (q + z) % 2 else foam, rt)
    # drum kit at back centre
    dk = node('drums', rt, (0, 1.4, 0))
    shell = mat('BR_Shell', 0xa81e2a, .3, .25, coat=.9); head = mat('BR_Head', 0xf0ece0, 0, .5); chrome = M_chrome()
    cyl('kick', .28, .45, (0, -.1, .3), shell, dk, 28, rot=(PI / 2, 0, 0))
    cyl('kick_head', .28, .01, (0, -.56, .3), head, dk, 28, rot=(PI / 2, 0, 0))
    sign('kick_logo', ['KURO'], .3, .1, (0, -.575, .3), (240, 236, 224), (168, 30, 42), dk, res=(240, 80), emit=0)
    snare = node('snare', dk, (-.4, -.35, .6)); cyl('snare_s', .18, .14, (0, 0, 0), M_chrome(), snare, 24); cyl('snare_h', .18, .005, (0, 0, .14), head, snare, 24)
    for k, (x, y, z, r_) in enumerate(((-.2, -.15, .85, .14), (.2, -.15, .85, .16), (.5, -.2, .5, .2))):
        cyl(f'tom{k}', r_, .16 + .1 * (k == 2), (x, y, z), shell, dk, 24, rot=(-.3, 0, 0))
        cyl(f'tom{k}_h', r_, .005, (x, y - .05, z + .17 + .1 * (k == 2)), head, dk, 24, rot=(-.3, 0, 0))
    cymbals = []
    for k, (x, y, z) in enumerate(((-.7, -.3, 1.25), (.75, -.15, 1.35), (-.55, -.5, .95))):
        stick(f'cym{k}_stand', (x, y, 0), (x, y, z), .012, chrome, dk, 6)
        cg = node(f'cymbal{k}', dk, (x, y, z)); cyl(f'cym{k}_d', .22 if k < 2 else .17, .006, (0, 0, 0), mat('BR_Brass', 0xc89a3a, .9, .3), cg, 32, r2=.03)
        if k == 2: cyl('hihat2', .17, .006, (0, 0, -.03), mat('BR_Brass', 0xc89a3a, .9, .3), cg, 32, r2=.03)
        cymbals.append(cg)
    cyl('throne', .17, .06, (0, .45, .5), M_blackmatte(), dk, 16)
    stick('throne_l', (0, .45, 0), (0, .45, .5), .02, chrome, dk, 6)
    sticks = []
    for sx in (-1, 1):
        sg = node(f'drumstick{sx}', dk, (sx * .2, .1, .85), (-.4, 0, sx * .3))
        stick(f'ds{sx}_s', (0, 0, 0), (0, -.38, 0), .007, mat('BR_Stick', 0xe8d8b0, 0, .5), sg, 6)
        sticks.append(sg)
    # amps and guitars
    for k, (x, y, rz, col) in enumerate(((-2.2, 1.6, .4, 0x1a1a1a), (2.2, 1.6, -.4, 0x3a2a1a), (2.4, -.3, -PI / 2 + .3, 0x1a1a1e))):
        ag = node(f'amp{k}', rt, (x, y, 0), (0, 0, rz))
        rbox(f'amp{k}_box', (.65, .32, .6 if k < 2 else .9), (0, 0, .3 if k < 2 else .45), mat(f'BR_Amp{k}', col, 0, .7, ntex='leather_black_nrm.jpg'), ag, .02)
        box(f'amp{k}_grill', (.55, .01, .4 if k < 2 else .65), (0, -.165, .27 if k < 2 else .42), mat('BR_Grill', 0x6a6a6a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=2), ag)
        box(f'amp{k}_panel', (.55, .01, .08), (0, -.165, .54 if k < 2 else .82), mat('BR_Panel', 0xd8c890, .6, .3), ag)
        sign(f'amp{k}_logo', ['KURO AMP'], .2, .05, (0, -.172, .48 if k < 2 else .74), (20, 20, 20), (240, 240, 230), ag, res=(200, 50), emit=0)
    for k, (x, y, col) in enumerate(((-1.6, -.2, 0xd8a020), (-1.0, -.5, 0x2a3a8a), (1.7, -1.2, 0xe8e4dc))):
        gg = node(f'guitar{k}', rt, (x, y, 0), (0, 0, rr.uniform(-.3, .3)))
        for a in range(3): stick(f'gst{k}{a}', (0, 0, .35), (.15 * math.cos(a * 2.1), .15 * math.sin(a * 2.1), 0), .008, M_blackmatte(), gg, 4)
        stick(f'gst{k}_n', (0, 0, .35), (0, .05, 1.0), .008, M_blackmatte(), gg, 4)
        body = node(f'g{k}_body', gg, (0, -.06, .45), (-.12, 0, 0))
        sphere(f'g{k}_lower', .18, (0, 0, 0), mat(f'BR_GBody{k}', col, 0, .2, coat=1.0), body, 20, 8, scale=(1, .25, 1.05))
        sphere(f'g{k}_upper', .14, (0, 0, .2), mat(f'BR_GBody{k}', col, 0, .2, coat=1.0), body, 20, 8, scale=(1, .25, .9))
        box(f'g{k}_neck', (.05, .025, .55), (0, 0, .55), mat('BR_Neck', 0x6a3a1a, 0, .5, tex='wood_walnut_col.jpg'), body)
        box(f'g{k}_headstock', (.08, .025, .15), (0, 0, .88), M_blackgloss(), body)
        box(f'g{k}_pick', (.14, .005, .1), (.05, -.045, .1), M_blackgloss(), body)
    # keyboard, mics, mixer, PA
    box('kb_stand_x1', (.9, .03, .03), (-.9, .4, .45), M_blackmatte(), rt, rot=(0, .6, 0)); box('kb_stand_x2', (.9, .03, .03), (-.9, .4, .45), M_blackmatte(), rt, rot=(0, -.6, 0))
    rbox('keyboard', (1.1, .32, .1), (-.9, .4, .82), M_blackgloss(), rt, .02, rot=(0, 0, .2))
    box('keys', (1.0, .14, .005), (-.9, .33, .875), mat('BR_Keys', 0xf4f4f0, 0, .3), rt, rot=(0, 0, .2))
    for k, (x, y) in enumerate(((-.3, -.9), (.8, -.7), (-1.4, .9))):
        cyl(f'mic{k}_base', .14, .02, (x, y, 0), M_blackmatte(), rt, 16)
        stick(f'mic{k}_pole', (x, y, .02), (x, y, 1.45), .01, M_blackmatte(), rt, 6)
        sphere(f'mic{k}_head', .03, (x, y - .05, 1.5), M_satin(), rt, 10, 8, scale=(1, 1, 1.4))
    box('mixer_table', (.8, .5, .7), (2.3, -1.8, .35), M_blackmatte(), rt)
    rbox('mixer', (.6, .4, .06), (2.3, -1.8, .73), mat('BR_Mixer', 0x2a2a2e, .4, .4), rt, .01, rot=(-.15, 0, 0))
    meters = []
    for q in range(8):
        m = node(f'meter{q}', rt, (2.03 + q * .075, -1.65, .78)); box(f'meter{q}_b', (.015, .01, .08), (0, 0, .04), glow('BR_Meter', 0x3ae83a, 6), m)
        m.scale = (1, 1, .2); meters.append(m)
    for sx in (-1, 1):
        rbox(f'pa{sx}', (.4, .35, .65), (sx * 1.3, -2.1, 1.7), M_blackmatte(), rt, .03, rot=(-.2, 0, PI))
        stick(f'pa{sx}_pole', (sx * 1.3, -2.1, 0), (sx * 1.3, -2.1, 1.4), .02, M_satin(), rt, 6)
    for q in range(6): stick(f'cable{q}', (rr.uniform(-2, 2), rr.uniform(-2, 1.5), .01), (rr.uniform(-2, 2), rr.uniform(-2, 1.5), .01), .008, M_blackmatte(), rt, 4)
    plane_uv('setlist', .3, .42, (-.2, -1.0, .006), mat('BR_Setlist', 0xffffff, 0, .7, tex=_tex('br_setlist.jpg', (420, 390), setlist_fn)), rt, rot=(-PI / 2, 0, .3))
    sign('room_sign', ['KURO 합주실 B'], 1.2, .25, (X1 - .07, 1.4, 2.2), (30, 30, 40), (240, 200, 90), rt, rot=(0, 0, -PI / 2), res=(600, 125), emit=.3)
    rec = node('rec_light', rt, (X1 - .07, -1.6, 2.3))
    sign('rec_on', ['● RECORDING'], .7, .16, (0, 0, 0), (220, 20, 20), (255, 255, 255), rec, rot=(0, 0, -PI / 2), res=(420, 96), emit=4)
    lights = node('lights', rt)
    for x in (-1.8, 0, 1.8):
        for y in (-1.2, .6): cyl(f'dl{x}{y}', .15, .02, (x, y, H - .02), glow('BR_Down2', 0xfff0d8, 30), lights, 16)
    box('led_back', (5.6, .03, .03), (0, Y1 - .15, H - .1), glow('BR_LED', 0x9a4aff, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, sg in enumerate(sticks):
        base = sg.rotation_euler[:]
        clip(sg, 'drums', 'rotation_euler', [(i * .125, (base[0] + (.5 if (i + k) % 2 else 0), base[1], base[2])) for i in range(33)])
    for k, cg in enumerate(cymbals):
        clip(cg, 'drums', 'rotation_euler', [(t, (.08 * math.sin(t * 14 + k) * math.exp(-(t % 1.0) * 2), .06 * math.cos(t * 12 + k) * math.exp(-(t % 1.0) * 2), 0)) for t in [i / 20 for i in range(81)]])
    clip(rec, 'rec', 'scale', [(t, (1, 1, 1) if int(t * 2) % 2 == 0 else OFF) for t in [i / 2 for i in range(9)]])
    for q, m in enumerate(meters):
        clip(m, 'meter', 'scale', [(t, (1, 1, .15 + .85 * abs(math.sin(t * (6 + q) + q)))) for t in [i / 10 for i in range(41)]])
    return rt

for f in (izakaya, band_room): f.keep_origin = True
ASSETS = {'ka_set_izakaya': izakaya, 'ka_set_band_room': band_room}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
