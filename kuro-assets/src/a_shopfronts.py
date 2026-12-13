"""Batch 39: Korean street shopfronts. Each is a 2-storey, 4.2 m wide facade module that lines up side by side
(origin at the front-left of the pavement, building runs +x, faces -y). Lit signs and glowing interiors are made for night shots.
Every shop has one small motion clip (sign blink, pole spin, steam ...).  run: python3 a_shopfronts.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector
from a_buildings import M_steel, M_conc
from a_meta2 import M_brass, M_glow

KO = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
def ktext(name, s, size, loc, m, parent, depth=.01, rot=(math.pi / 2, 0, 0)):
    o = text(name, s, size, loc, m, parent, depth, rot=rot)
    try: o.data.font = bpy.data.fonts.load(KO, check_existing=True)
    except Exception: pass
    return o
def node(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; o.rotation_euler = rot; return o
def cyck(dur, vals):
    n = len(vals); return [(dur * i / n, vals[i]) for i in range(n)] + [(dur, vals[0])]
TEAL, MAG = 0x15aba4, 0xdb078f
W, H1, H2 = 4.2, 3.3, 3.0

def facade(rt, name, sign, sign_bg, sign_fg, inner=0xfff0d0, wall=0xc9c2b6, awning=None, upper_sign=None, door_side=1, glass=True, seed=1):
    """common building: returns dict of useful nodes"""
    rnd = random.Random(seed)
    wm = mat(f'Wall_{name}', wall, 0, .85)
    tile = mat(f'Tile_{name}', 0x8d8a85, 0, .6)
    frame = mat('ShopFrame', 0x2d3035, .6, .35)
    out = {}
    # pavement
    box('pavement', (W, 1.6, .12), (W / 2, -.8, .06), mat('Pavement', 0xa8a39a, 0, .9), rt)
    for k in range(7): box(f'pave_joint{k}', (.01, 1.6, .002), (k * .6 + .3, -.8, .121), mat('PaveJoint', 0x7d786f, 0, .9), rt)
    box('curb', (W, .18, .18), (W / 2, -1.6, .09), M_conc(), rt)
    # building mass
    box('wall_back', (W, .3, H1 + H2 + .4), (W / 2, 2.2, (H1 + H2 + .4) / 2), wm, rt)
    for sx in (0, W): box(f'side_wall{sx}', (.12, 2.2, H1 + H2 + .4), (sx + (.06 if sx == 0 else -.06), 1.1, (H1 + H2 + .4) / 2), wm, rt)
    box('pier_L', (.25, .4, H1), (.125, .1, H1 / 2 + .12), tile, rt)
    box('pier_R', (.25, .4, H1), (W - .125, .1, H1 / 2 + .12), tile, rt)
    box('slab', (W, .5, .25), (W / 2, .15, H1 + .12), wm, rt, bev=.01)
    box('upper_wall', (W, .25, H2), (W / 2, .28, H1 + .25 + H2 / 2), wm, rt)
    band = mat(f'Band_{name}', max(0, wall - 0x181818), 0, .8)
    for z in (H1 + .45, H1 + H2 + .1): box(f'band{z:.1f}', (W, .27, .06), (W / 2, .27, z), band, rt)
    box('roof_slab', (W, 2.1, .12), (W / 2, 1.2, H1 + H2 + .34), mat('RoofGrey', 0x8e8a83, 0, .9), rt)
    box('parapet', (W + .04, .35, .25), (W / 2, .28, H1 + H2 + .37), wm, rt, bev=.01)
    # interior
    box('floor_in', (W - .5, 2.0, .05), (W / 2, 1.0, .145), mat('ShopFloor', 0xd8d2c6, 0, .4), rt)
    box('back_in', (W - .5, .05, H1 - .2), (W / 2, 2.0, H1 / 2 + .1), mat(f'Inner_{name}', inner, 0, .8, emit=inner, emit_s=.6), rt)
    box('ceil_light', (W - .9, .25, .03), (W / 2, 1.0, H1 - .15), M_glow('ShopCeilLight', 0xfffbf0, 4), rt)
    # glazing: mullions + glass + door
    gx0, gx1 = .25, W - .25; gw = gx1 - gx0
    if glass:
        gm = mat('ShopGlass', 0x9fc0cc, .1, .03, alpha=.12)
        box('glass', (gw, .02, H1 - .9), (W / 2, -.05, (H1 - .9) / 2 + .25), gm, rt)
        for x in (gx0, gx0 + gw / 3, gx0 + 2 * gw / 3, gx1):
            box(f'mullion{x:.2f}', (.05, .08, H1 - .9), (x, -.05, (H1 - .9) / 2 + .25), frame, rt)
        for z in (.25, H1 - .65): box(f'transom{z:.2f}', (gw, .08, .05), (W / 2, -.05, z), frame, rt)
        box('kickplate', (gw, .06, .13), (W / 2, -.05, .19), frame, rt)
        dx = gx0 + gw / 3 * (2.5 if door_side > 0 else .5)
        for sx in (-1, 1): box(f'door_handle{sx}', (.02, .04, .5), (dx + sx * .06, -.1, 1.15), M_steel(), rt)
        box('door_decal', (.3, .002, .06), (dx, -.062, 1.7), mat('Decal', 0xffffff, 0, .5), rt)
    # sign box over the shop
    sg = node('signboard', rt, (W / 2, -.18, H1 - .25))
    box('sign_box', (W - .1, .22, .62), (0, 0, 0), mat(f'SignBG_{name}', sign_bg, 0, .5, emit=sign_bg, emit_s=.35), sg, bev=.02)
    box('sign_edge', (W - .06, .2, .04), (0, 0, -.33), frame, sg)
    lt = node('sign_letters', sg, (0, -.115, 0))
    ktext('sign_txt', sign, .42, (0, 0, -.17), mat(f'SignFG_{name}', sign_fg, 0, .4, emit=sign_fg, emit_s=2.0), lt, .02)
    out['sign'] = lt
    if awning is not None:
        aw = mat(f'Awning_{name}', awning, 0, .8)
        box('awning_top', (W - .4, .9, .02), (W / 2, -.5, H1 - .72), aw, rt).rotation_euler = (.32, 0, 0)
        for k in range(9):
            box(f'awning_flap{k}', (.42, .01, .14), (.45 + k * .41, -.93, H1 - .93), aw if k % 2 else mat('AwningWhite', 0xf5f2ea, 0, .8), rt)
    # upper floor windows
    for i, x in enumerate((W * .27, W * .73)):
        zc = H1 + .25 + H2 * .55; fw = mat('WinFrameW', 0xe8e6e0, 0, .5)
        for sx in (-1, 1): box(f'win_jamb{i}{sx}', (.06, .12, 1.3), (x + sx * .67, .1, zc), fw, rt)
        for sz in (-1, 1): box(f'win_head{i}{sz}', (1.4, .12, .06), (x, .1, zc + sz * .62), fw, rt)
        box(f'win_sill{i}', (1.5, .2, .05), (x, .05, zc - .67), fw, rt)
        box(f'win_bars{i}', (1.3, .02, .02), (x, .03, zc - .25), M_steel(), rt)
        box(f'win_glass{i}', (1.3, .02, 1.2), (x, .12, zc), mat('UpperGlass', 0x2e3b47, .2, .08, emit=0xffe2b0 if rnd.random() < .5 else 0x101418, emit_s=.4), rt)
        box(f'win_mid{i}', (.04, .06, 1.2), (x, .1, zc), mat('WinFrameW', 0xe8e6e0, 0, .5), rt)
    if upper_sign:
        box('upper_sign', (W * .8, .12, .55), (W / 2, .1, H1 + .25 + H2 - .42), mat(f'UpSign_{name}', 0xffffff, 0, .5, emit=0xffffff, emit_s=.4), rt, bev=.01)
        ktext('upper_sign_txt', upper_sign, .34, (W / 2, .03, H1 + .25 + H2 - .55), mat('UpSignTxt', 0x1d4f91, 0, .5), rt)
    # AC outdoor unit + pipe + gas meter on the pier
    ac = node('ac_unit', rt, (W - .55, -.15, H1 + .7))
    box('ac_body', (.8, .3, .55), (0, 0, 0), mat('ACWhite', 0xe9e7e1, 0, .5), ac, bev=.02)
    torus('ac_grille', .2, .012, (-.12, -.16, 0), mat('ACGrille', 0x6b6e72, .4, .5), ac, 24, 6, rot=(math.pi / 2, 0, 0))
    fan = node('ac_fan', ac, (-.12, -.15, 0))
    for b in range(3): box(f'ac_blade{b}', (.17, .01, .05), (0, 0, 0), mat('ACGrille', 0x6b6e72, .4, .5), fan).rotation_euler = (0, b * 2.094, 0)
    clip(fan, 'run', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, -2 * math.pi, 0))], linear=True)
    tube('ac_pipe', [(W - .3, -.12, H1 + .7), (W - .3, -.05, H1 + .2), (W - .3, .05, .3)], .02, mat('PipeWrap', 0xe0ddd5, 0, .6), rt, 8)
    cyl('downpipe', .05, H1 + H2 + .3, (.06, .02, 0), mat('Downpipe', 0x9aa0a4, .5, .4), rt, 12)
    out['wm'] = wm
    return out

def sign_blink(ob, period=1.4):
    clip(ob, 'blink', 'scale', [(0, (1, 1, 1)), (period * .7, (1, 1, 1)), (period * .72, (1, 1, .001)), (period * .8, (1, 1, .001)), (period * .82, (1, 1, 1)), (period, (1, 1, 1))])

# ------------------------------------------------------------
def shop_chicken(rt):
    o = facade(rt, 'chicken', '바삭치킨', 0xf2b705, 0xb3170d, inner=0xffe3b0, awning=0xc8211a, upper_sign='2층 호프', seed=2)
    sign_blink(o['sign'])
    # mascot cut-out chicken + menu stand
    ch = node('mascot', rt, (.75, -1.0, .12))
    sphere('m_body', .28, (0, 0, .55), mat('ChickYellow', 0xf6c445, 0, .6), ch, 24, 14, (1, .8, 1.1))
    sphere('m_head', .18, (0, -.02, .95), mat('ChickYellow', 0xf6c445, 0, .6), ch, 20, 12)
    cyl('m_beak', .05, .1, (0, -.17, .95), mat('Beak', 0xf08a1c, 0, .5), ch, 12, r2=.0, rot=(math.pi / 2, 0, 0))
    for sx in (-1, 1): sphere(f'm_eye{sx}', .025, (sx * .07, -.16, 1.0), mat('Eye', 0x111111, 0, .3), ch, 10, 6)
    sphere('m_comb', .06, (0, 0, 1.13), mat('Comb', 0xd4221a, 0, .5), ch, 12, 8, (1, .5, 1))
    for sx in (-1, 1): cyl(f'm_leg{sx}', .02, .3, (sx * .09, 0, .0), mat('Beak', 0xf08a1c, 0, .5), ch, 8)
    clip(ch, 'blink', 'rotation_euler', cyck(1.4, [(0, .12, 0), (0, -.12, 0)]))
    mb = node('menu_board', rt, (3.2, -1.05, .12))
    for sx in (-1, 1): box(f'mb_leg{sx}', (.03, .03, .9), (sx * .25, 0, .45), mat('MBFrame', 0x222222, 0, .5), mb).rotation_euler = (sx * 0 + .12, 0, 0)
    box('mb_panel', (.56, .02, .7), (0, -.06, .75), mat('MBBlack', 0x1c1f1d, 0, .9), mb).rotation_euler = (.12, 0, 0)
    for j, t in enumerate(('후라이드', '양념', '반반')):
        ktext(f'mb_t{j}', t, .09, (0, -.08, .96 - j * .17), mat('Chalk', 0xffffff, 0, .9), mb)

def shop_pharmacy(rt):
    o = facade(rt, 'pharmacy', '온누리약국', 0x1f8a4c, 0xffffff, inner=0xf2fbff, wall=0xd9d4ca, seed=3)
    cr = node('cross_sign', rt, (W - .2, -.75, H1 + .55))
    box('cross_arm', (.05, .12, .9), (0, 0, -.3), M_steel(), rt).location = (W - .2, -.35, H1 + .25)
    gm = M_glow('PharmGreen', 0x2fd36a, 4)
    for r in ((0, 0, 0), (0, math.pi / 2, 0)):
        box(f'cross_bar{r[1]:.1f}', (.5, .14, .16), (0, 0, 0), gm, cr).rotation_euler = r
    box('cross_back', (.52, .1, .52), (0, .05, 0), mat('CrossBox', 0xf4f4f0, 0, .4), cr)
    clip(cr, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (3, (0, 0, 2 * math.pi))], linear=True)
    # shelves inside
    for k in range(3):
        box(f'shelf{k}', (W - 1.2, .35, .03), (W / 2, 1.75, .6 + k * .55), mat('ShelfW', 0xffffff, 0, .4), rt)
        rnd = random.Random(k)
        for j in range(14):
            box(f'med{k}_{j}', (.12, .1, .16 + rnd.random() * .08), (1.0 + j * .17, 1.7, .69 + k * .55), mat(f'Med{j % 4}', (0xe74c3c, 0x3498db, 0xf1c40f, 0xecf0f1)[j % 4], 0, .5), rt)

def shop_bunsik(rt):
    o = facade(rt, 'bunsik', '엄마손 분식', 0xff7a1a, 0xffffff, inner=0xfff1d6, awning=0xff7a1a, seed=4)
    # street-side cooking counter with tteokbokki pan + steam
    box('counter', (1.6, .7, .9), (1.2, -.55, .57), mat('CounterSteel', 0xc5c8cc, .8, .3), rt, bev=.01)
    lathe('pan', [(0, .0), (.42, .0), (.5, .1), (.52, .1)], (1.2, -.55, 1.02), M_steel(), rt, 40, close_top=False)
    cyl('sauce', .46, .04, (1.2, -.55, 1.06), mat('Tteokbokki', 0xd0281b, 0, .25, coat=.6), rt, 40)
    rnd = random.Random(9)
    for k in range(22):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .36)
        cyl(f'tteok{k}', .025, .12, (1.2 + math.cos(a) * r, -.55 + math.sin(a) * r, 1.1), mat('Tteok', 0xf0d8c8, 0, .3, coat=.6), rt, 10, rot=(math.pi / 2, 0, rnd.uniform(0, 3.14)))
    for k in range(5):
        cyl(f'odeng_stick{k}', .006, .35, (1.8 + k * .07, -.4, 1.05), mat('Skewer', 0xd9b98a, 0, .7), rt, 6)
        box(f'odeng{k}', (.06, .02, .18), (1.8 + k * .07, -.4, 1.26), mat('Odeng', 0xd8a66a, 0, .6), rt)
    st = node('steam', rt, (1.2, -.55, 1.15))
    for k in range(5):
        s = sphere(f'steam{k}', .12 + k * .03, (math.sin(k) * .1, 0, k * .2), mat('Steam', 0xffffff, 0, 1, alpha=.25), st, 14, 8)
        clip(s, 'steam', 'location', [(0, (math.sin(k) * .1, 0, k * .2)), (2, (math.sin(k) * .1 + .1, 0, k * .2 + .45))], linear=True)
        clip(s, 'steam', 'scale', [(0, (1, 1, 1)), (2, (1.6, 1.6, 1.6))])

def shop_pcbang(rt):
    o = facade(rt, 'pc', 'PC방', 0x14141c, 0x39e5ff, inner=0x223355, wall=0x6f7378, glass=True, upper_sign='24시 게임존', seed=5)
    sign_blink(o['sign'], .9)
    neon = M_glow('NeonPink', MAG, 6)
    tube('neon_frame', [(.4, -.3, H1 - .62), (W - .4, -.3, H1 - .62)], .015, neon, rt, 6)
    for k in range(4):
        box(f'monitor{k}', (.5, .05, .32), (.7 + k * .95, 1.6, 1.15), mat('MonitorGlow', 0x2a6cff, 0, .3, emit=0x2a6cff, emit_s=1.5), rt)
        box(f'desk{k}', (.85, .6, .04), (.7 + k * .95, 1.5, .85), mat('DeskBlack', 0x1a1a1a, 0, .5), rt)
    box('window_film', (W - .5, .005, .4), (W / 2, -.065, 1.9), mat('Film', 0x0e0e14, 0, .4, alpha=.85), rt)

def shop_bakery(rt):
    o = facade(rt, 'bakery', 'BAKERY 빵굽는집', 0x5b3a22, 0xffe2a8, inner=0xffe6bf, awning=0x2d5a3c, wall=0xe8dcc6, seed=6)
    for k in range(2):
        box(f'case{k}', (1.4, .6, .9), (1.0 + k * 2.1, 1.2, .6), mat('CaseWood', 0x8a5a36, 0, .5), rt)
        rnd = random.Random(k)
        for j in range(9):
            sphere(f'bread{k}_{j}', .1, (.5 + k * 2.1 + (j % 5) * .25, 1.1 + (j // 5) * .2, 1.1), mat('Crust', 0xc07a32, 0, .5, coat=.3), rt, 14, 8, (1.4, 1, .7))
    for k in range(2):
        b = node(f'potted{k}', rt, (.5 + k * 3.2, -.35, .12))
        cyl(f'pot{k}', .16, .35, (0, 0, 0), mat('PotTerra', 0xb4583a, 0, .7), b, 20, r2=.2)
        sphere(f'shrub{k}', .3, (0, 0, .58), mat('Shrub', 0x4b7d3a, 0, .8), b, 18, 10)
        clip(b, 'breeze', 'rotation_euler', cyck(2.5, [(0, .03, 0), (0, -.03, 0)]))

def shop_hair(rt):
    o = facade(rt, 'hair', '헤어살롱', 0xffffff, 0x1a1a1a, inner=0xf6f0ff, wall=0xdedad3, seed=7)
    pole = node('barber_pole', rt, (.2, -.35, 1.2))
    cyl('pole_cap_t', .1, .08, (0, 0, .5), M_steel(), pole, 20)
    cyl('pole_cap_b', .1, .08, (0, 0, -.58), M_steel(), pole, 20)
    cyl('pole_glass', .085, 1.0, (0, 0, -.5), mat('PoleGlass', 0xffffff, 0, .05, transm=.6, alpha=.6), pole, 24)
    sp = node('stripes', pole)
    for k, c in enumerate((0xd02020, 0x1d4f91, 0xffffff)):
        pts = [(math.cos(t * .3 + k * 2.09) * .07, math.sin(t * .3 + k * 2.09) * .07, -.48 + t * .02) for t in range(48)]
        tube(f'stripe{k}', pts, .018, mat(f'Stripe{k}', c, 0, .4, emit=c, emit_s=.5), sp, 6)
    clip(sp, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (2, (0, 0, -2 * math.pi))], linear=True)
    for k in range(3):
        box(f'mirror{k}', (.7, .02, .9), (.8 + k * 1.3, 1.95, 1.4), mat('Mirror', 0xdddddd, 1, .03), rt)
        cyl(f'chair_seat{k}', .25, .45, (.8 + k * 1.3, 1.5, .15), mat('SalonChair', 0x232326, 0, .4), rt, 20)

def shop_realestate(rt):
    o = facade(rt, 'realty', '행복공인중개사', 0x1d4f91, 0xffffff, inner=0xf4f2ec, seed=8)
    rnd = random.Random(8)
    for i in range(4):
        for j in range(3):
            g = node(f'listing{i}{j}', rt, (.55 + i * .52 + (1.9 if i > 1 else 0), -.075, 1.0 + j * .45))
            box(f'listing_card{i}{j}', (.42, .004, .36), (0, 0, 0), mat('ListingPaper', 0xffffff, 0, .7), g)
            box(f'listing_hdr{i}{j}', (.42, .002, .08), (0, -.003, .14), mat('ListingRed' if rnd.random() < .5 else 'ListingBlue', 0xc0392b if rnd.random() < .5 else 0x2c63a8, 0, .6), g)
            ktext(f'listing_t{i}{j}', ('전세', '월세', '매매')[rnd.randint(0, 2)], .07, (0, -.005, .015), mat('ListingInk', 0x111111, 0, .6), g, .002)
            for l in range(3): box(f'listing_l{i}{j}{l}', (.3, .002, .015), (0, -.004, -.06 - l * .04), mat('ListingInk', 0x111111, 0, .6), g)
    flap = node('flap_card', rt, (2.1, -.08, 2.0))
    box('flap_paper', (.5, .004, .38), (0, 0, -.19), mat('ListingPaper', 0xffffff, 0, .7), flap)
    ktext('flap_t', '급매', .14, (0, -.004, -.24), mat('Urgent', 0xd0101a, 0, .5), flap, .002)
    clip(flap, 'flutter', 'rotation_euler', cyck(1.2, [(.0, 0, 0), (-.25, 0, 0), (-.05, 0, 0), (-.18, 0, 0)]))

def shop_laundry(rt):
    o = facade(rt, 'laundry', '깨끗한 세탁소', 0x7fc8e8, 0x0f3a5c, inner=0xeef7ff, wall=0xd2ccbf, seed=9)
    rail = node('garment_rail', rt, (W / 2, 1.4, 2.2))
    box('rail_bar', (W - 1.0, .04, .04), (0, 0, 0), M_steel(), rail)
    for k in range(9):
        h = node(f'garment{k}', rail, (-W / 2 + .7 + k * .35, 0, 0))
        torus(f'hanger_hook{k}', .04, .006, (0, 0, -.02), M_steel(), h, 12, 4, rot=(math.pi / 2, 0, 0), arc=math.pi * 1.4)
        box(f'cover{k}', (.42, .08, 1.0), (0, 0, -.6), mat('DryBag', 0xeef4f8, 0, .2, alpha=.7), h)
        box(f'shirt{k}', (.36, .04, .7), (0, 0, -.5), mat(f'Shirt{k % 3}', (0x2f4f6f, 0x8b2e2e, 0xe0dccf)[k % 3], 0, .7), h)
    clip(rail, 'rotate', 'location', [(0, (W / 2, 1.4, 2.2)), (3, (W / 2 - .35, 1.4, 2.2))], linear=True)
    box('steam_iron_sign', (.8, .04, .5), (W - .7, -.12, 2.0), mat('IronSign', 0xffffff, 0, .5), rt)
    ktext('iron_t', '수선', .2, (W - .7, -.145, 1.9), mat('IronInk', 0x0f3a5c, 0, .5), rt)

def shop_hof(rt):
    o = facade(rt, 'hof', '오늘도 호프', 0x2a1a10, 0xffc845, inner=0xffb860, wall=0x7a5a40, seed=10)
    sign_blink(o['sign'], 1.8)
    neon = M_glow('BeerNeon', 0xffb000, 6)
    g = node('beer_neon', rt, (W - .9, -.07, 1.7))
    pts = [(-.22, 0, -.35), (.18, 0, -.35), (.18, 0, .3), (-.22, 0, .3), (-.22, 0, -.35)]
    tube('mug_outline', pts, .018, neon, g, 6)
    tube('mug_handle', [(.18, 0, .15), (.33, 0, .12), (.33, 0, -.15), (.18, 0, -.18)], .018, neon, g, 6)
    foam = M_glow('FoamNeon', 0xffffff, 5)
    tube('foam', [(-.25, 0, .3 + .06 * math.sin(i)) for i in range(1)] + [(-.25 + i * .045, 0, .32 + .05 * math.sin(i * 1.3)) for i in range(11)], .02, foam, g, 6)
    clip(g, 'blink', 'scale', [(0, (1, 1, 1)), (1.1, (1, 1, 1)), (1.12, (0, 0, 0)), (1.25, (0, 0, 0)), (1.27, (1, 1, 1)), (1.8, (1, 1, 1))])
    for k in range(2):
        t = node(f'patio{k}', rt, (.9 + k * 1.6, -.9, .12))
        cyl(f'table{k}', .32, .02, (0, 0, .7), mat('PlasticRed', 0xd12a22, 0, .45), t, 24)
        cyl(f'table_leg{k}', .03, .7, (0, 0, 0), mat('PlasticRed', 0xd12a22, 0, .45), t, 10)
        for s in range(2): cyl(f'stool{k}{s}', .15, .42, ((s * 2 - 1) * .45, 0, 0), mat('PlasticBlue', 0x2457b8, 0, .45), t, 16, r2=.12)
        for b in range(3): cyl(f'bottle{k}{b}', .03, .24, (-.1 + b * .1, .05, .72), mat('SojuGreen', 0x2f8f4a, 0, .1, transm=.5), t, 12)

def shop_academy(rt):
    o = facade(rt, 'academy', '편의점 24', 0x2a5bd7, 0xffffff, inner=0xf7fbff, wall=0xe4e0d8, upper_sign='최고수학학원', seed=11)
    vs = node('vertical_sign', rt, (W - .12, -.35, H1 + .6))
    box('vsign_arm', (.05, .4, .05), (0, .2, 1.5), M_steel(), vs)
    box('vsign', (.42, .14, 2.1), (0, 0, 1.0), mat('VSign', 0xffffff, 0, .4, emit=0xffffff, emit_s=.5), vs, bev=.02)
    for j, ch in enumerate('영어수학'):
        ktext(f'vsign_t{j}', ch, .3, (0, -.075, 1.65 - j * .45), mat('VSignInk', 0xd0101a, 0, .4), vs)
    clip(vs, 'sway', 'rotation_euler', cyck(3, [(0, 0, .03), (0, 0, -.03)]))

def shop_vacant(rt):
    o = facade(rt, 'vacant', '임대 문의', 0xffffff, 0xd0101a, inner=0x1b1b1b, wall=0xb9b3a8, glass=True, seed=12)
    # pulled-down shutter over the glass, posters, flyers
    sh = node('shutter', rt, (W / 2, -.12, 0))
    m = mat('ShutterSlat', 0xa9adb2, .75, .38)
    for k in range(22):
        box(f'slat{k}', (W - .5, .025, .11), (0, 0, .2 + k * .115), m, sh, bev=.005)
    rnd = random.Random(12)
    for k in range(9):
        c = (0xffe96b, 0xffffff, 0xff9fbe, 0x9fd6ff)[k % 4]
        p = box(f'poster{k}', (.3, .004, .42), (.7 + rnd.uniform(0, 2.8), -.145, .7 + rnd.uniform(0, 1.6)), mat(f'Poster{k % 4}', c, 0, .8), rt)
        p.rotation_euler = (0, rnd.uniform(-.15, .15), 0)
    ktext('tel', '010-0000-0000', .14, (W / 2, -.15, 2.15), mat('TelInk', 0x111111, 0, .6), rt)
    flyer = node('flyer', rt, (1.4, -.16, 1.2))
    box('flyer_paper', (.22, .003, .3), (0, 0, -.15), mat('Poster1', 0xffffff, 0, .8), flyer)
    clip(flyer, 'flutter', 'rotation_euler', cyck(.8, [(-.3, 0, 0), (-.05, 0, .1), (-.2, 0, -.05)]))
    o['sign'].scale = (1, 1, 1)

def alley(rt):
    """narrow back alley: two facades facing each other, utility pole, sagging wires, light"""
    for side, (y, rz) in enumerate(((0, math.pi), (5.2, 0))):
        g = node(f'side{side}', rt, (W * 2 if side == 0 else 0, y, 0), (0, 0, rz))
        for k in range(2):
            sub = node(f'bldg{side}{k}', g, (k * W, 0, 0))
            facade(sub, f'al{side}{k}', ('세탁', '슈퍼', '철물점', '방앗간')[side * 2 + k], (0x1d4f91, 0xd0101a, 0x2d5a3c, 0xf2b705)[side * 2 + k], 0xffffff,
                   inner=0xffe8c4, wall=(0xbfb7a8, 0xc9c0ae, 0xb5ad9e, 0xd0c8ba)[side * 2 + k], seed=20 + side * 2 + k)
    box('alley_floor', (W * 2, 2.0, .1), (W, 2.6, .05), mat('Asphalt', 0x4a4a4c, 0, .85), rt)
    box('drain', (W * 2, .25, .02), (W, 2.6, .105), mat('Drain', 0x2c2c2e, .4, .5), rt)
    pole = node('pole', rt, (W * 1.3, 1.75, 0))
    cyl('pole_shaft', .14, 9, (0, 0, 0), mat('PoleConc', 0x9a958c, 0, .8), pole, 20, r2=.1)
    for z in (7.6, 8.1):
        box(f'crossarm{z}', (1.6, .1, .1), (0, 0, z), mat('Crossarm', 0x6a6a6a, .5, .5), pole)
    cyl('transformer', .3, .8, (.3, -.2, 6.4), mat('Transformer', 0x8b9096, .5, .5), pole, 20)
    lamp = node('street_lamp', pole, (0, 0, 5.6))
    box('lamp_arm', (1.2, .06, .06), (.6, 0, 0), M_steel(), lamp)
    box('lamp_head', (.4, .2, .08), (1.2, 0, -.04), M_steel(), lamp)
    box('lamp_bulb', (.34, .14, .01), (1.2, 0, -.085), M_glow('LampGlow', 0xffd9a0, 8), lamp)
    wire = mat('Wire', 0x111111, 0, .6)
    for k, (x1, z1) in enumerate(((-.7, 8.1), (.7, 8.1), (-.7, 7.6), (.7, 7.6))):
        for dirn in (-1, 1):
            x2 = x1 + dirn * 4.5
            pts = [(x1 + (x2 - x1) * t / 12, .3 * t / 12, z1 - .7 * math.sin(math.pi * t / 12)) for t in range(13)]
            tube(f'wire{k}{dirn}', pts, .012, wire, pole, 4)
    clip(lamp, 'flicker', 'scale', [(0, (1, 1, 1)), (1.5, (1, 1, 1)), (1.52, (1, 1, .2)), (1.6, (1, 1, 1)), (1.62, (1, 1, .2)), (1.7, (1, 1, 1)), (3, (1, 1, 1))])

ASSETS = {'ka_shop_chicken': shop_chicken, 'ka_shop_pharmacy': shop_pharmacy, 'ka_shop_bunsik': shop_bunsik, 'ka_shop_pcbang': shop_pcbang,
          'ka_shop_bakery': shop_bakery, 'ka_shop_hair': shop_hair, 'ka_shop_realestate': shop_realestate, 'ka_shop_laundry': shop_laundry,
          'ka_shop_hof': shop_hof, 'ka_shop_academy': shop_academy, 'ka_shop_vacant': shop_vacant, 'ka_alley_set': alley}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
