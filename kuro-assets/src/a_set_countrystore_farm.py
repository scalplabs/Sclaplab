"""Sets: a village corner store with a bus stop, and a strawberry vinyl greenhouse.
ka_set_country_store: KURO 상회 village corner store (16 x 12 m): a single-storey shop with a sliding glass front, an
  ice-cream freezer and drink crates outside, a wooden 평상 platform under a persimmon tree, a rural bus shelter with a
  timetable, a red postbox, a public tap, a stone wall and a country road with a centre line.
  Clips: 'illuminate' (shop and lamp light), 'leaves' (the tree sways), 'door' (the sliding door opens), 'fan' (the
  store's stand fan turns).
ka_set_strawberry_farm: KURO 딸기농장 vinyl greenhouse (18 x 7 m): an arched plastic-film tunnel on steel hoops, raised
  hydroponic beds of strawberry plants with flowers and red berries, drip lines, a centre path, picking baskets, a
  spray cart, a heater duct and side vents.  Clips: 'illuminate', 'vent' (side film rolls up), 'pick' (a berry is
  plucked into a basket), 'mist' (misting nozzles spray).
All names fictional (KURO).  run: python3 a_set_countrystore_farm.py [name ...]"""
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

def timetable_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 250, 244)); f = ImageFont.truetype(FK, 30)
    d.rectangle([0, 0, W, 60], fill=(40, 110, 60)); d.text((W / 2, 30), 'KURO 농어촌버스 12번', font=f, fill=(255, 255, 255), anchor='mm')
    for i, t in enumerate(('06:40', '08:10', '10:30', '13:20', '15:50', '18:30', '20:10')):
        d.text((40, 80 + i * 44), t, font=f, fill=(30, 30, 30)); d.text((200, 80 + i * 44), '읍내 · 보건소 · 장터', font=ImageFont.truetype(FK, 24), fill=(80, 80, 80))

def country_store(rt):
    rr = random.Random(111)
    uv_box(box('ground', (16, 12, .1), (0, 0, -.05), mat('CY_Dirt', 0xa08a68, 0, .95, ntex='concrete_nrm.jpg', nstr=2.0), rt), 2.0)
    uv_box(box('road', (16, 3.6, .04), (0, -4.0, .01), mat('CY_Asphalt', 0x4a4a48, 0, .85, ntex='concrete_nrm.jpg', nstr=1.6), rt), 2.0)
    for q in range(8): box(f'centre{q}', (1.2, .12, .005), (-7.2 + q * 2.0, -4.0, .033), mat('CY_Yellow', 0xf0c020, 0, .6), rt)
    # shop building
    shop = node('shop', rt, (-2.5, 2.5, 0))
    wm = mat('CY_Wall', 0xe8e0cc, 0, .85, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.6)
    wall('sh_front', (-3, 0), (3, 0), shop, [(.6, 4.6, 0, 2.3)], z1=2.9, m=wm, t=.2)
    for nm, a, b in (('sh_left', (-3, 3.5), (-3, 0)), ('sh_right', (3, 0), (3, 3.5)), ('sh_back', (3, 3.5), (-3, 3.5))): wall(nm, a, b, shop, [], z1=2.9, m=wm, t=.2)
    for o in list(shop.children):
        if o.type == 'MESH': uv_box(o, 2.0)
    box('sh_roof', (6.8, 4.4, .12), (0, 1.7, 3.0), mat('CY_Roof', 0x3a6a9a, .3, .5, ntex='concrete_nrm.jpg', nstr=.6), shop, rot=(-.05, 0, 0))
    box('sh_awning', (6.4, 1.2, .05), (0, -.6, 2.5), mat('CY_Awning', 0x2a8a4a, 0, .5), shop, rot=(.18, 0, 0))
    sign('cy_sign', ['KURO 상회', '담배 · 잡화 · 농약 · 아이스크림'], 5.0, .55, (0, -.12, 2.62), (250, 246, 236), (30, 70, 150), shop, res=(1500, 165), emit=0)
    box('sh_floor_in', (5.6, 3.2, .04), (0, 1.75, .02), mat('CY_InFloor', 0x8a8070, 0, .7), shop)
    box('sh_dark', (5.6, .1, 2.6), (0, 3.2, 1.3), mat('CY_InWall', 0xd8d0c0, 0, .8), shop)
    for q in range(4):
        box(f'shelf{q}', (2.4, .4, .03), (-1.4, 3.0, .4 + q * .5), M_walnut(), shop)
        for p in range(10): rbox(f'item{q}{p}', (.18, .12, .25), (-2.4 + p * .22, 3.0, .54 + q * .5), mat(f'CY_Item{(q + p) % 5}', (0xe84a2a, 0xf0c020, 0x2a7ad8, 0x40a050, 0xf08030)[(q + p) % 5], 0, .4, coat=.3), shop, .02)
    box('counter', (1.4, .6, .9), (1.6, 1.8, .45), mat('CY_Counter', 0x8a6a40, 0, .6, tex='wood_pine_col.jpg'), shop)
    fan = node('stand_fan', shop, (2.3, 1.2, 0))
    stick('sf_pole', (0, 0, 0), (0, 0, 1.1), .02, mat('CY_Plastic', 0xf0f0f0, 0, .4), fan, 8)
    cyl('sf_base', .18, .04, (0, 0, 0), mat('CY_Plastic', 0xf0f0f0, 0, .4), fan, 18)
    fh = node('sf_head', fan, (0, 0, 1.15), (0, 0, PI - .4))
    torus('sf_guard', .2, .006, (0, -.08, 0), M_satin(), fh, 28, 4, rot=(PI / 2, 0, 0))
    blades = node('sf_blades', fh, (0, -.06, 0))
    for q in range(3): rbox(f'sfb{q}', (.07, .008, .16), (math.sin(q * 2.094) * .09, 0, math.cos(q * 2.094) * .09), mat('CY_Blade', 0x8ac8e8, 0, .3, alpha=.85), blades, .01, rot=(0, -q * 2.094, 0))
    sd = node('slide_door', shop, (-.4, -.05, 0))
    box('sd_glass', (2.0, .03, 2.25), (0, 0, 1.125), mat('CY_DoorGlass', 0xc8d8e0, 0, .05, alpha=.35), sd)
    box('sd_frame', (2.04, .05, .06), (0, 0, 2.25), mat('CY_Alu', 0xc8ccd0, .8, .3), sd)
    box('sd_fixed', (2.0, .03, 2.25), (1.6, -.02, 1.125), mat('CY_DoorGlass', 0xc8d8e0, 0, .05, alpha=.35), shop)
    sign('cy_door_sticker', ['어서 오세요'], .6, .12, (-.4, -.07, 1.4), (255, 255, 255), (200, 40, 40), sd, res=(400, 80), emit=0)
    # outside: freezer, crates, platform under the tree
    box('freezer', (1.2, .7, .85), (-4.6, 1.8, .425), mat('CY_Freezer', 0xf4f4f0, .2, .35), rt)
    box('freezer_lid', (1.2, .7, .03), (-4.6, 1.8, .86), mat('CY_FzGlass', 0xd8ecf8, 0, .05, alpha=.5), rt)
    sign('freezer_label', ['KURO 아이스'], .9, .18, (-4.6, 1.44, .65), (30, 90, 200), (255, 255, 255), rt, res=(500, 100), emit=0)
    for q in range(6): rbox(f'crate{q}', (.45, .32, .28), (-.8 + (q % 2) * .48, 1.7 - (q // 2) * .0, .14 + (q // 2) * .29), mat(f'CY_Crate{q % 2}', (0xd82a2a, 0x2a7ad8)[q % 2], 0, .5), rt, .02)
    pl = node('pyeongsang', rt, (3.6, 1.6, 0))
    uv_box(box('ps_top', (2.2, 1.6, .08), (0, 0, .48), mat('CY_Platform', 0xffffff, 0, .7, tex='wood_pine_col.jpg'), pl), 1.0)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'ps_leg{sx}{sy}', (.1, .1, .44), (sx * 1.0, sy * .7, .22), M_walnut(), pl)
    rbox('ps_mat', (1.6, 1.1, .02), (0, 0, .53), mat('CY_Mat', 0x6a9a5a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1.0), pl, .01)
    for q in range(3): cyl(f'ps_cup{q}', .035, .07, (-.3 + q * .2, .1, .54), mat('CY_Cup', 0xf4f0e8, 0, .5), pl, 12)
    rbox('ps_makgeolli', (.08, .08, .25), (.4, -.1, .66), mat('CY_Makgeolli', 0xf0f0e8, 0, .3, coat=.4), pl, .03)
    tree = node('tree', rt, (5.4, 3.2, 0))
    lathe('trunk', [(0, 0), (.25, 0), (.18, 1.2), (.15, 2.4), (0, 2.5)], (0, 0, 0), mat('CY_Bark', 0x5a4632, 0, .9, ntex='concrete_nrm.jpg', nstr=2.5), tree, 14)
    crown = node('crown', tree, (0, 0, 2.3))
    for q in range(5): stick(f'branch{q}', (0, 0, 0), (math.cos(q * 1.26) * 1.4, math.sin(q * 1.26) * 1.4, .9 + (q % 2) * .4), .07, mat('CY_Bark', 0x5a4632, 0, .9), crown, 6)
    lms = [mat(f'CY_Leaf{c}', (0x3a6a22, 0x4a7a2a, 0x5a8a30)[c], 0, .8, ntex='fabric_gray_nrm.jpg', nstr=3.0) for c in range(3)]
    for q in range(46):
        a = rr.uniform(0, 2 * PI); r_ = rr.uniform(.2, 2.0)
        sz = rr.uniform(.32, .55)
        sphere(f'leaf{q}', sz, (math.cos(a) * r_, math.sin(a) * r_, 1.0 + rr.uniform(0, 1.3) - r_ * .15), lms[q % 3], crown, 8, 6, scale=(1, rr.uniform(.8, 1.1), .7))
    for q in range(14):
        a = rr.uniform(0, 2 * PI); r_ = rr.uniform(.5, 1.9)
        sphere(f'persimmon{q}', .07, (math.cos(a) * r_, math.sin(a) * r_, .9 + rr.uniform(0, 1.2)), mat('CY_Persimmon', 0xf07a20, 0, .35, coat=.5), crown, 10, 8)
    # bus shelter, postbox, tap, stone wall
    bs = node('bus_shelter', rt, (-5.0, -1.6, 0))
    for sx in (-1, 1): stick(f'bs_post{sx}', (sx * 1.4, .4, 0), (sx * 1.4, .4, 2.3), .05, mat('CY_Steel', 0x5a5e62, .6, .4), bs, 8)
    box('bs_back', (2.8, .05, 1.8), (0, .45, 1.3), mat('CY_BSBack', 0x2a8a4a, .2, .5), bs)
    box('bs_roof', (3.2, 1.2, .08), (0, 0, 2.35), mat('CY_BSRoof', 0x2a8a4a, .2, .5), bs, rot=(-.08, 0, 0))
    box('bs_bench', (2.4, .4, .05), (0, .15, .45), mat('CY_Platform', 0xffffff, 0, .7, tex='wood_pine_col.jpg'), bs)
    sign('bs_name', ['KURO 마을 정류장'], 1.6, .25, (0, -.56, 2.2), (40, 110, 60), (255, 255, 255), bs, res=(700, 110), emit=0)
    plane_uv('bs_time', .7, .9, (.8, .42, 1.4), mat('CY_Time', 0xffffff, 0, .5, tex=_tex('cy_time.jpg', (500, 420), timetable_fn)), bs)
    pb = node('postbox', rt, (-6.8, .6, 0))
    rbox('pb_body', (.45, .4, 1.0), (0, 0, .7), mat('CY_Postbox', 0xd82a2a, .2, .4, coat=.5), pb, .1)
    stick('pb_post', (0, 0, 0), (0, 0, .25), .05, M_blackmatte(), pb, 8)
    box('pb_slot', (.25, .02, .03), (0, -.21, .95), M_blackmatte(), pb)
    stick('tap_post', (1.6, -1.8, 0), (1.6, -1.8, .8), .04, mat('CY_Steel', 0x5a5e62, .6, .4), rt, 8)
    stick('tap_spout', (1.6, -1.8, .8), (1.6, -1.95, .75), .02, M_chrome(), rt, 6)
    cyl('tap_basin', .3, .15, (1.6, -1.95, 0), mat('CY_Basin', 0x9a968c, 0, .8, ntex='concrete_nrm.jpg', nstr=1.2), rt, 18)
    for q in range(13):
        x = 1.4 + q * .5 + rr.uniform(-.05, .05)
        rbox(f'stone{q}', (.5, .4, .35), (x, 5.6, .18 + (q % 2) * .02), mat(f'CY_Stone{q % 3}', (0x8a8478, 0x6a665e, 0x9a9488)[q % 3], 0, .9, ntex='concrete_nrm.jpg', nstr=2.0), rt, .08, rot=(0, 0, rr.uniform(-.1, .1)))
        rbox(f'stone_t{q}', (.45, .35, .3), (x + .25, 5.6, .5), mat(f'CY_Stone{(q + 1) % 3}', (0x8a8478, 0x6a665e, 0x9a9488)[(q + 1) % 3], 0, .9), rt, .08)
    lights = node('lights', rt)
    box('shop_glow', (5.4, .04, 2.2), (-2.5, 2.5 + 3.05, 1.2), glow('CY_ShopIn', 0xfff0d8, 3), lights)
    box('shop_tube', (1.2, .15, .03), (-2.5, 2.5 + 1.6, 2.85), glow('CY_Tube', 0xf8fcff, 14), lights)
    stick('lamp_pole', (-1.0, -1.9, 0), (-1.0, -1.9, 5.0), .07, mat('CY_Pole', 0x9a9890, 0, .8, ntex='concrete_nrm.jpg', nstr=1.0), rt, 10)
    stick('lamp_arm', (-1.0, -1.9, 5.0), (-1.0, -2.8, 5.2), .04, mat('CY_Steel', 0x5a5e62, .6, .4), rt, 6)
    box('lamp_glow', (.2, .4, .05), (-1.0, -2.9, 5.15), glow('CY_Lamp', 0xffd8a0, 30), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(crown, 'leaves', 'rotation_euler', [(t, (.03 * math.sin(t * 1.7), .025 * math.sin(t * 1.3 + 1), 0)) for t in [i / 8 for i in range(33)]])
    clip(sd, 'door', 'location', [(0, (-.4, -.05, 0)), (.5, (-.4, -.05, 0)), (1.6, (1.5, -.08, 0)), (2.8, (1.5, -.08, 0)), (D_, (-.4, -.05, 0))])
    clip(blades, 'fan', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 14 * PI * 2, 0))], linear=True)
    clip(fh, 'fan', 'rotation_euler', [(0, (0, 0, PI - .4)), (2.0, (0, 0, PI + .4)), (D_, (0, 0, PI - .4))])
    return rt

def strawberry_farm(rt):
    L, Wd, Hh = 18.0, 7.0, 3.2
    rr = random.Random(113)
    uv_box(box('soil', (L + 4, Wd + 4, .1), (0, 0, -.05), mat('SF_Soil', 0x6a5440, 0, .95, ntex='concrete_nrm.jpg', nstr=2.2), rt), 2.0)
    uv_box(box('path', (L, 1.0, .02), (0, 0, .01), mat('SF_Path', 0x2a2a2a, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=1.5), rt), 1.0)
    hoop = mat('SF_Hoop', 0xc8ccd0, .8, .35)
    for i in range(10):
        x = -L / 2 + i * L / 9
        pts = [(math.cos(PI * t) * Wd / 2, Hh * .55 * math.sin(PI * t) + Hh * .45 * min(1, math.sin(PI * t) * 1.6)) for t in [k / 16 for k in range(17)]]
        for k in range(16): stick(f'hoop{i}_{k}', (x, pts[k][0], pts[k][1]), (x, pts[k + 1][0], pts[k + 1][1]), .02, hoop, rt, 5)
    for k, (y, z) in enumerate(((0, Hh), (Wd / 2 - .05, 1.0), (-Wd / 2 + .05, 1.0))): stick(f'purlin{k}', (-L / 2, y, z), (L / 2, y, z), .02, hoop, rt, 5)
    # film as a half-cylinder-ish lathe would face along z; use a curved strip of boxes
    film = mat('SF_Film', 0xf0f4f4, 0, .15, alpha=.22, double=True)
    nseg = 14
    for k in range(nseg):
        a0, a1 = PI * k / nseg, PI * (k + 1) / nseg
        y0, z0 = math.cos(a0) * Wd / 2, Hh * .55 * math.sin(a0) + Hh * .45 * min(1, math.sin(a0) * 1.6)
        y1, z1 = math.cos(a1) * Wd / 2, Hh * .55 * math.sin(a1) + Hh * .45 * min(1, math.sin(a1) * 1.6)
        ln = math.hypot(y1 - y0, z1 - z0); ang = math.atan2(z1 - z0, y1 - y0)
        if k == 0:
            continue  # the right side vent opening (film rolled up there)
        box(f'film{k}', (L, ln, .004), (0, (y0 + y1) / 2, (z0 + z1) / 2), film, rt, rot=(ang, 0, 0))
    vent = node('vent_roll', rt, (0, Wd / 2 - .02, 1.0))
    a1 = PI / nseg; y1 = math.cos(a1) * Wd / 2; z1 = Hh * .55 * math.sin(a1) + Hh * .45 * min(1, math.sin(a1) * 1.6)
    vf = node('vent_film', vent)
    box('vent_film_p', (L, .004, 1.0), (0, 0, -.5), film, vf)
    cyl('vent_roller', .03, L, (-L / 2, 0, 0), hoop, vent, 10, rot=(0, PI / 2, 0))
    for sx in (-1, 1):
        plane_uv(f'end_film{sx}', Wd, Hh, (sx * L / 2, 0, Hh / 2), film, rt, rot=(0, 0, PI / 2 if sx < 0 else -PI / 2))
    # raised beds with strawberry plants
    bed_m = mat('SF_Bed', 0x2a2a2c, .2, .6); leaf_m = mat('SF_Leaf', 0x2e6a22, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=2.0)
    berry = mat('SF_Berry', 0xd8201a, 0, .3, coat=.7); flower = mat('SF_Flower', 0xfafaf4, 0, .5)
    for k, y in enumerate((-2.4, -1.2, 1.2, 2.4)):
        box(f'bed{k}', (L - 1.0, .35, .25), (0, y, 1.0), bed_m, rt)
        for sx in range(6): stick(f'bed{k}_leg{sx}', (-L / 2 + 1 + sx * 3.1, y, 0), (-L / 2 + 1 + sx * 3.1, y, .88), .025, hoop, rt, 5)
        stick(f'drip{k}', (-L / 2 + .5, y, 1.14), (L / 2 - .5, y, 1.14), .006, M_blackmatte(), rt, 4)
        for q in range(34):
            x = -L / 2 + .8 + q * .48
            for lf in range(7):
                a = lf * .898 + rr.uniform(-.3, .3); r_ = rr.uniform(.05, .11)
                stick(f'stem{k}_{q}_{lf}', (x, y, 1.13), (x + math.cos(a) * r_, y + math.sin(a) * r_, 1.2 + rr.uniform(0, .05)), .003, leaf_m, rt, 3)
                sphere(f'leaf{k}_{q}_{lf}', .075, (x + math.cos(a) * r_, y + math.sin(a) * r_, 1.21 + rr.uniform(0, .05)), leaf_m, rt, 6, 4, scale=(1.15, .9, .3))
            for s in range(3):
                side = 1 if (q + s) % 2 else -1
                if rr.random() < .7:
                    bx_ = x + rr.uniform(-.1, .1); bz = 1.05 - s * .05
                    stick(f'peduncle{k}_{q}_{s}', (x, y + side * .12, 1.14), (bx_, y + side * .2, bz + .03), .002, leaf_m, rt, 3)
                    sphere(f'berry{k}_{q}_{s}', .025, (bx_, y + side * .2, bz), berry, rt, 8, 6, scale=(1, 1, 1.25))
            if q % 3 == 0: sphere(f'flower{k}_{q}', .02, (x, y, 1.3), flower, rt, 6, 4, scale=(1, 1, .4))
    # baskets, spray cart, heater duct
    for q in range(3):
        rbox(f'basket{q}', (.5, .35, .15), (-6 + q * 5, -.1, .1), mat('SF_Basket', 0xe8e8e4, 0, .5), rt, .03)
        for s in range(8): sphere(f'basket{q}_b{s}', .03, (-6 + q * 5 + rr.uniform(-.18, .18), -.1 + rr.uniform(-.1, .1), .2), berry, rt, 8, 6, scale=(1, 1, 1.25))
    cart = node('spray_cart', rt, (5.0, .2, 0))
    cyl('sc_tank', .3, .7, (0, 0, .2), mat('SF_Tank', 0xf0c020, 0, .4), cart, 18)
    for sx in (-1, 1): cyl(f'sc_wheel{sx}', .15, .06, (sx * .35, 0, .15), M_blackmatte(), cart, 14, rot=(0, PI / 2, 0))
    torus('sc_hose', .25, .02, (0, 0, .95), mat('SF_Hose', 0x2a6ad8, 0, .4), cart, 20, 6)
    cyl('heat_duct', .25, L - 2, (-(L - 2) / 2, -Wd / 2 + .7, .3), mat('SF_Duct', 0xe8e8e4, 0, .3, alpha=.8), rt, 18, rot=(0, PI / 2, 0))
    sign('sf_sign', ['KURO 딸기농장 · 체험 예약'], 2.0, .4, (-L / 2 - .02, 0, 2.3), (250, 246, 236), (200, 30, 40), rt, rot=(0, 0, PI / 2), res=(900, 180), emit=0)
    # mist nozzles and pick
    mists = []
    for q in range(6):
        x = -7.5 + q * 3
        stick(f'mist_line{q}', (x, 0, Hh - .1), (x, 0, Hh - .2), .006, M_blackmatte(), rt, 4)
        m_ = node(f'mist{q}', rt, (x, 0, Hh - .22))
        sphere(f'mist{q}_s', .25, (0, 0, -.25), mat('SF_Mist', 0xf4f8fa, 0, 1, alpha=.12), m_, 10, 6, scale=(1, 1, 1.4)); mists.append(m_)
        m_.scale = OFF
    pick = node('pick_berry', rt, (-1.0, -1.2 + .2, 1.05))
    sphere('pick_berry_s', .028, (0, 0, 0), berry, pick, 8, 6, scale=(1, 1, 1.25))
    lights = node('lights', rt)
    for q in range(6): cyl(f'lamp{q}', .1, .12, (-7.5 + q * 3, 1.2, Hh - .35), glow('SF_Lamp', 0xffd8a0, 18), lights, 12)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(vf, 'vent', 'scale', [(0, (1, 1, 1)), (.4, (1, 1, 1)), (3.0, (1, 1, .05)), (D_, (1, 1, .05))])
    for m_ in mists:
        clip(m_, 'mist', 'scale', [(0, OFF), (.4, OFF), (.6, (1, 1, 1)), (2.6, (1.4, 1.4, 1.6)), (3.0, OFF), (D_, OFF2)])
    clip(pick, 'pick', 'location', [(0, (-1.0, -1.0, 1.05)), (.8, (-1.0, -1.0, 1.05)), (1.4, (-1.0, -.6, 1.2)), (2.2, (-1.0, -.15, .4)), (2.5, (-1.0, -.1, .2)), (D_, (-1.0, -.1, .2))])
    return rt

for f in (country_store, strawberry_farm): f.keep_origin = True
ASSETS = {'ka_set_country_store': country_store, 'ka_set_strawberry_farm': strawberry_farm}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
