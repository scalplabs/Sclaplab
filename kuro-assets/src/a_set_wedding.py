"""Set G2: grand wedding hall 'KURO WEDDING' (original design), walk-in, made for drama scenes (the doors burst open
mid-ceremony). A lobby corridor with a photo wall, guest-book desk and flower stands leads through tall double doors
into a 28 x 40 m ballroom 9 m high: a glossy mirrored ceiling with eight crystal cascade chandeliers, side walls of
pleated drapes and sconces, a raised mirror runway down the middle lit from beneath and lined with white flower
pillars and crystal candle stands, 16 round guest tables (white cloths, covered chairs with bows, centrepieces,
glasses) with ~150 seated guests in formal wear, and at the far end a stage with a white flower arch, a starlight
curtain, an officiant's lectern, unity candles and a five-tier wedding cake.
Clips: 'illuminate', 'open' (hall doors swing open, 3 s), 'sway' (chandeliers, 8 s loop), 'petals' (pink and white petals
fall over the runway from 3 s), 'twinkle' (starlight curtain, 2 s loop), 'flythrough' (40 s: lobby -> doors open ->
down the runway -> under the flower arch -> turn back to look up the aisle to the doors).
Props also exported alone: ka_flower_pillar, ka_flower_arch, ka_guest_round_table, ka_wedding_cake, ka_starlight_curtain
('twinkle'), ka_wedding_runway, ka_officiant_lectern.
run: python3 a_set_wedding.py [name ...]"""
from lm_common import *
from a_set_orbital import gen_boxes, aabb
from a_set_mansion import cascade_chandelier, BRASS, GLASS, CRYSTAL
from a_set_concert import confetti

U = math.pi / 2
GO = 3.0
HX, HY0, HY1, HH = 14.0, 0.0, 40.0, 9.0
WHITE = lambda: mat('WdWhite', 0xf7f5f0, 0, .7)
CLOTH = lambda: mat('WdCloth', 0xfbfaf6, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.4)
CHAMP = lambda: mat('WdChampagne', 0xe9d8b4, .3, .4)
GOLDM = lambda: mat('WdGold', 0xd6b25a, 1, .2)
MIRROR = lambda: mat('WdMirror', 0xd8dde2, 1, .04)
DRAPE = lambda: mat('WdDrape', 0xf1e7d8, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.5, double=True)
FLOWERS = [0xffffff, 0xfbeef0, 0xf6d4dc, 0xffffff, 0xf3e6d0]

def bloom_cluster(name, centre, R, n, parent, rnd, leaf=True):
    """n rose heads (squashed spheres in white/blush) in a dome of radius R, + a few leaves, merged as boxes/spheres"""
    heads = {c: [] for c in FLOWERS}
    for k in range(n):
        u, v = rnd.uniform(0, 2 * math.pi), rnd.uniform(0, 1)
        r = R * math.sqrt(v)
        p = Vector(centre) + Vector((r * math.cos(u), r * math.sin(u), math.sqrt(max(0, R * R - r * r)) * .6))
        s = rnd.uniform(.06, .09) * (R / .5) ** .3
        heads[rnd.choice(FLOWERS)].append((p, Vector((s, 0, 0)), Vector((0, s, 0)), Vector((0, 0, s * .75))))
    for c, it in heads.items():
        if it: gen_boxes(f'{name}_roses{c:06x}', it, mat(f'WdRose{c:06x}', c, 0, .55, coat=.2), parent)
    if leaf:
        lv = []
        for k in range(n // 3):
            u = rnd.uniform(0, 2 * math.pi); p = Vector(centre) + Vector((R * 1.02 * math.cos(u), R * 1.02 * math.sin(u), rnd.uniform(-.05, .1)))
            d = Vector((math.cos(u), math.sin(u), 0))
            lv.append((p, d * .08, Vector((-d.y, d.x, 0)) * .04, Vector((0, 0, .01))))
        gen_boxes(f'{name}_leaves', lv, mat('WdLeaf', 0x4a6b3a, 0, .5), parent)

def flower_pillar(rt, h=1.6, seed=1):
    rnd = random.Random(seed)
    lathe('fp_stand', [(0, 0), (.28, 0), (.28, .05), (.1, .12), (.07, h - .2), (.18, h - .05), (.2, h), (0, h)], (0, 0, 0), WHITE(), rt, 32)
    torus('fp_band', .075, .012, (0, 0, h * .55), GOLDM(), rt, 32, 6)
    bloom_cluster('fp', (0, 0, h), .38, 60, rt, rnd)
    for k in range(6):
        a = k * math.pi / 3; strand = []
        for b in range(10):
            strand.append((Vector((math.cos(a) * .3, math.sin(a) * .3, h - .05 - b * .06)), Vector((.012, 0, 0)), Vector((0, .012, 0)), Vector((0, 0, .018))))
        gen_boxes(f'fp_drops{k}', strand, CRYSTAL(), rt)

def pillar_prop(rt): flower_pillar(rt); rest(0)

def candle_stand(rt, h=1.3):
    stick('cs_stem', (0, 0, 0), (0, 0, h), .025, GLASS(), rt, 10)
    cyl('cs_foot', .18, .03, (0, 0, 0), GLASS(), rt, 32)
    cyl('cs_cup', .06, .14, (0, 0, h), GLASS(), rt, 24)
    g = node('cs_glow', rt)
    cyl('cs_candle', .035, .1, (0, 0, h + .02), mat('WdCandle', 0xfff8ea, 0, .4), rt, 12)
    sphere('cs_flame', .018, (0, 0, h + .15), M_glow('WdFlame', 0xffb860, 10), g, 8, 6, (1, 1, 1.8))
    glow_on(g, .4)

def flower_arch(rt, W=6.0, H=4.4, seed=3):
    """semicircular-topped white arch (two posts + half torus) smothered in blooms, with sheer drapes"""
    rnd = random.Random(seed); R = W / 2
    for s in (-1, 1): box(f'fa_post{s}', (.18, .18, H - R), (s * R, 0, (H - R) / 2), WHITE(), rt)
    torus('fa_top', R, .09, (0, 0, H - R), WHITE(), rt, 64, 8, rot=(U, 0, 0), arc=math.pi)
    for k in range(18):
        t = k / 17; a = math.pi * t
        bloom_cluster(f'fa_b{k}', (R * math.cos(a), 0, H - R + R * math.sin(a)), .32, 26, rt, rnd, leaf=(k % 2 == 0))
    for s in (-1, 1):
        for k in range(4):
            bloom_cluster(f'fa_p{s}{k}', (s * R, 0, .4 + k * .5), .28, 14, rt, rnd, leaf=False)
    from furn import curtain
    for s in (-1, 1):
        curtain(f'fa_sheer{s}', 1.4, H - .4, mat('WdSheer', 0xfbf6ef, 0, .9, alpha=.6, double=True), rt, (s * (R - .55) - .7, .15, .05), seed=s + 2)

def arch_prop(rt): flower_arch(rt); rest(0)

def guest_table(rt, R=.9, seats=10, seed=2, guests=None):
    rnd = random.Random(seed)
    lathe('gt_cloth', [(0, .0), (R + .2, 0), (R + .22, .02), (R + .12, .74), (R, .77), (0, .77)], (0, 0, 0), CLOTH(), rt, 64)
    cyl('gt_runner', R * .55, .01, (0, 0, .77), mat('WdRunner', 0xe9cfa6, .2, .5), rt, 48)
    stick('gt_cp_stem', (0, 0, .78), (0, 0, 1.3), .02, GLASS(), rt, 8)
    bloom_cluster('gt_cp', (0, 0, 1.32), .25, 22, rt, rnd)
    for k in range(3): cyl(f'gt_votive{k}', .03, .06, (math.cos(k * 2.1) * .3, math.sin(k * 2.1) * .3, .78), M_glow('WdVotive', 0xffc07a, 4), rt, 12)
    plates, glasses = [], []
    C = mat('WdChairCover', 0xfbfaf6, 0, .85)
    bows = []
    for k in range(seats):
        a = 2 * math.pi * k / seats
        d = Vector((math.cos(a), math.sin(a), 0)); p = d * (R - .22)
        plates.append((p + Vector((0, 0, .785)), Vector((.13, 0, 0)), Vector((0, .13, 0)), Vector((0, 0, .006))))
        glasses.append((p + d * -.12 + Vector((-d.y, d.x, 0)) * .14 + Vector((0, 0, .86)), Vector((.03, 0, 0)), Vector((0, .03, 0)), Vector((0, 0, .08))))
        c = node(f'gt_chair{k}', rt, tuple(d * (R + .45)), (0, 0, a - U))
        box(f'gt_seat{k}', (.46, .46, .5), (0, 0, .25), C, c, bev=.03)
        box(f'gt_back{k}', (.44, .08, .55), (0, .22, .75), C, c, bev=.03)
        bows.append((Vector(tuple(d * (R + .45 + .3))) + Vector((0, 0, .72)), Vector((-d.y, d.x, 0)) * .14, d * .02, Vector((0, 0, .06))))
        if guests is not None and rnd.random() < guests:
            seated_person(rt, f'gt_g{k}', d * (R + .45), a - U, rnd)
    gen_boxes('gt_plates', plates, mat('WdPlate', 0xffffff, 0, .2, coat=.6), rt)
    gen_boxes('gt_glasses', glasses, GLASS(), rt)
    gen_boxes('gt_bows', bows, mat('WdBow', 0xe9c6a0, .2, .5), rt)

SUITS = [0x1c1f26, 0x23262e, 0x3a3f4a, 0x2b2b2b]
DRESSES = [0xe8b4c0, 0x9bb7d4, 0xc9b3d9, 0xf0d9a8, 0xa8c9b8, 0x7a1f2a, 0x1c1f26]
SKINS = [0xe8c0a0, 0xd9a47a, 0xc68a62, 0xf0cdb0]
HAIRS = [0x1a1612, 0x2e2018, 0x5a3a22, 0x111111]
def seated_person(rt, name, loc, yaw, rnd):
    """box figure sitting on a .5 m seat at loc, facing local -y (towards the table) after yaw"""
    g = node(name, rt, tuple(loc), (0, 0, yaw))
    lady = rnd.random() < .5
    top = rnd.choice(DRESSES) if lady else rnd.choice(SUITS)
    T = mat(f'WdOutfit{top:06x}', top, 0, .7); S = mat(f'WdSkin{(sk := rnd.choice(SKINS)):06x}', sk, 0, .6)
    Hm = mat(f'WdHair{(hc := rnd.choice(HAIRS)):06x}', hc, 0, .8)
    box(f'{name}_hips', (.38, .4, .16), (0, -.05, .58), T, g)
    box(f'{name}_thigh', (.34, .4, .14), (0, -.3, .57), T if lady else mat('WdTrouser', 0x1a1c22, 0, .8), g)
    box(f'{name}_shin', (.3, .12, .5), (0, -.48, .27), S if lady else mat('WdTrouser', 0x1a1c22, 0, .8), g)
    box(f'{name}_torso', (.4, .24, .58), (0, .02, .95), T, g, bev=.04)
    if not lady: box(f'{name}_shirt', (.1, .02, .3), (0, -.1, 1.05), mat('WdShirt', 0xf4f4f4, 0, .6), g)
    for s in (-1, 1): box(f'{name}_arm{s}', (.1, .3, .1), (s * .23, -.15, .82), T, g)
    box(f'{name}_head', (.2, .22, .25), (0, .0, 1.38), S, g, bev=.05)
    box(f'{name}_hair', (.22, .24, .1 if not lady else .3), (0, .03, 1.5 if not lady else 1.42), Hm, g, bev=.04)

def table_prop(rt): guest_table(rt, guests=.9); rest(0)

def wedding_cake(rt):
    W = mat('WdIcing', 0xfffcf6, 0, .35, coat=.3)
    z = .0
    lathe('wc_stand', [(0, 0), (.3, 0), (.32, .03), (.12, .1), (.08, .7), (.36, .76), (.36, .8), (0, .8)], (0, 0, 0), GOLDM(), rt, 48)
    z = .8; rnd = random.Random(5)
    for k, (r, h) in enumerate(((.32, .28), (.26, .25), (.2, .22), (.15, .2), (.1, .18))):
        cyl(f'wc_tier{k}', r, h, (0, 0, z), W, rt, 48, bev=.01)
        torus(f'wc_pearl{k}', r, .012, (0, 0, z + .01), mat('WdPearl', 0xf6efe4, .3, .3, coat=.6), rt, 48, 6)
        for j in range(8):
            a = j * math.pi / 4 + k
            sphere(f'wc_rose{k}{j}', .025, (math.cos(a) * r, math.sin(a) * r, z + h * .6), mat('WdRosef6d4dc', 0xf6d4dc, 0, .55), rt, 10, 6, (1, 1, .7))
        z += h
    bloom_cluster('wc_top', (0, 0, z), .1, 10, rt, rnd, leaf=False)

def starlight_curtain(rt, W=16.0, H=7.0, n=900, seed=7):
    """black velvet backdrop with fairy-light dots in 4 twinkle groups; faces -y"""
    from furn import curtain
    curtain('sc_velvet', W, H, mat('WdVelvet', 0x101016, 0, .9, double=True), rt, (-W / 2, .1, 0), seed=1)
    rnd = random.Random(seed)
    for g in range(4):
        gg = node(f'sc_g{g}', rt)
        it = [(Vector((rnd.uniform(-W / 2, W / 2), 0, rnd.uniform(.2, H))), Vector((.02, 0, 0)), Vector((0, .01, 0)), Vector((0, 0, .02))) for _ in range(n // 4)]
        gen_boxes(f'sc_dots{g}', it, M_glow('WdFairy', 0xfff0d0, 12), gg)
        clip(gg, 'twinkle', 'scale', cyck(2, [(1, 1, 1), (1, 1, 1), (.001, .001, .001), (1, 1, 1)][g:] + [(1, 1, 1), (1, 1, 1), (.001, .001, .001), (1, 1, 1)][:g]))
        glow_on(gg, .3)

def curtain_prop(rt): starlight_curtain(rt, 8.0, 4.0, 400); finish(1.0)

def lectern(rt):
    lathe('ol_post', [(0, 0), (.3, 0), (.3, .06), (.12, .12), (.1, 1.0), (0, 1.0)], (0, 0, 0), WHITE(), rt, 32)
    box('ol_top', (.6, .45, .05), (0, 0, 1.08), WHITE(), rt, rot=(.25, 0, 0), bev=.01)
    box('ol_book', (.4, .3, .03), (0, 0, 1.12), mat('WdBook', 0x7a1f2a, 0, .6), rt, rot=(.25, 0, 0))
    stick('ol_mic', (.2, -.1, 1.05), (.15, -.28, 1.4), .008, mat('WdMic', 0x111111, .5, .4), rt, 6)

def lectern_prop(rt): lectern(rt); rest(0)

def runway(rt, L=26.0, W=3.0):
    lg = node('wr_glow', rt)
    box('wr_base', (W + .2, L, .25), (0, L / 2, .125), WHITE(), rt)
    box('wr_mirror', (W, L, .02), (0, L / 2, .26), MIRROR(), rt)
    for s in (-1, 1): box(f'wr_led{s}', (.04, L, .04), (s * (W / 2 + .1), L / 2, .2), M_glow('WdLed', 0xfff1dc, 8), lg)
    glow_on(lg, .3)

def runway_prop(rt): runway(rt, 10.0); finish(1.0)

def wedding(rt):
    rnd = random.Random(11)
    # floor + lobby
    fl = box('wd_floor', (2 * HX, HY1 - HY0 + 10, .1), (0, (HY0 + HY1) / 2 - 5, -.05), mat('WdCarpet', 0x6a5a4c, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.6), rt)
    uv_box(fl, 2.0)
    lob = box('wd_lobby_floor', (2 * HX, 10, .02), (0, -5, .01), mat('WdMarble', 0xffffff, 0, .15, tex='marble_white_col.jpg', coat=.5), rt); uv_box(lob, 2.5)
    WALL = mat('WdWall', 0xf3ece0, 0, .7)
    w = [aabb((.6, HY1 + 10.6, HH), (s * (HX + .3), (HY1 - 10) / 2, HH / 2)) for s in (-1, 1)]
    w += [aabb((2 * HX + 1.2, .6, HH), (0, HY1 + .3, HH / 2)), aabb((2 * HX + 1.2, .6, HH), (0, -10.3, HH / 2))]
    # wall at y 0 with a 4.4 x 5.2 door opening
    w += [aabb((HX - 2.2, .6, HH), (s * (2.2 + (HX - 2.2) / 2), 0, HH / 2)) for s in (-1, 1)] + [aabb((4.4, .6, HH - 5.2), (0, 0, 5.2 + (HH - 5.2) / 2))]
    gen_boxes('wd_walls', w, WALL, rt)
    box('wd_lobby_ceiling', (2 * HX, 10, .2), (0, -5, 4.6), WHITE(), rt)
    # mirrored ceiling, coffers
    box('wd_ceiling', (2 * HX, HY1, .2), (0, HY1 / 2, HH + .1), MIRROR(), rt)
    cof = [aabb((2 * HX, .5, .5), (0, y, HH - .25)) for y in range(0, 41, 5)] + [aabb((.5, HY1, .5), (x, HY1 / 2, HH - .25)) for x in (-14, -7, 0, 7, 14)]
    gen_boxes('wd_coffers', cof, WHITE(), rt)
    cg = node('wd_cove', rt)
    gen_boxes('wd_cove_led', [aabb((2 * HX - .6, .05, .05), (0, y + .3, HH - .52)) for y in range(0, 40, 5)], M_glow('WdCove', 0xffe3bf, 4), cg)
    glow_on(cg, .2)
    # drapes + sconces on the side walls
    from furn import curtain
    for s in (-1, 1):
        for k in range(8):
            y = 2.5 + k * 4.6
            curtain(f'wd_drape{s}{k}', 3.6, HH - 1.0, DRAPE(), rt, (s * (HX - .15), y + s * 1.8, .05), rot=-s * U, seed=k + 5 * s)
            sc = node(f'wd_sconce{s}{k}', rt, (s * (HX - .25), y + 2.3, 3.2), (0, 0, -s * U))
            box(f'wd_sconceb{s}{k}', (.3, .08, .5), (0, .04, 0), GOLDM(), sc)
            sphere(f'wd_sconcel{s}{k}', .1, (0, -.08, .25), M_glow('WdWarm', 0xffc98a, 6), sc, 12, 8, (1, 1, 1.4))
    # double doors
    for s in (-1, 1):
        hn = node(f'wd_door{s}', rt, (s * 2.2, .0, 0))
        box(f'wd_leaf{s}', (2.18, .12, 5.15), (-s * 1.09, 0, 2.58), mat('WdDoor', 0xf4efe6, 0, .4, coat=.3), hn, bev=.02)
        for j in range(3): box(f'wd_panel{s}{j}', (1.6, .03, 1.2), (-s * 1.09, -.07, 1.0 + j * 1.5), GOLDM(), hn)
        box(f'wd_handle{s}', (.04, .1, 1.0), (-s * .15, -.12, 2.4), GOLDM(), hn)
        clip(hn, 'open', 'rotation_euler', [(0, (0, 0, 0)), (GO, (0, 0, 0)), (GO + .6, (0, 0, -s * 1.7)), (GO + 1.0, (0, 0, -s * 1.6))])
        clip(hn, 'flythrough', 'rotation_euler', [(0, (0, 0, 0)), (7.0, (0, 0, 0)), (7.6, (0, 0, -s * 1.7)), (8.0, (0, 0, -s * 1.6)), (40, (0, 0, -s * 1.6))])
    # lobby: photo wall, guest book desk, flower stands
    pw = node('wd_photowall', rt, (-7, -9.9, 0), (0, 0, math.pi))
    box('wd_pw_board', (6, .1, 3.2), (0, 0, 2.0), WHITE(), pw)
    pg = node('wd_pw_glow', pw)
    for k in range(6):
        x = -2.2 + (k % 3) * 2.2; z = 1.2 + (k // 3) * 1.5
        box(f'wd_photo{k}', (1.8, .02, 1.2), (x, -.06, z), mat(f'WdPhoto{k}', (0xd9c4a8, 0xc8d4e0, 0xe0c8d0, 0xd0d8c0, 0xe8dcc8, 0xc0c8d8)[k], 0, .4, emit=0x333333, emit_s=.3), pg)
        box(f'wd_frame{k}', (1.9, .04, 1.3), (x, -.04, z), GOLDM(), pw)
    text('wd_names', 'KURO WEDDING', .35, (0, -.1, 3.45), GOLDM(), pw, .01)
    glow_on(pg, .3)
    box('wd_gb_desk', (2.2, .7, .9), (6, -7.5, .45), WHITE(), rt, bev=.02)
    box('wd_gb_book', (.5, .35, .04), (6, -7.5, .92), mat('WdBook', 0x7a1f2a, 0, .6), rt)
    for k, x in enumerate((-3.0, 3.0, 10.0, -12.0)):
        place(flower_pillar, rt, f'wd_lobby_fl{k}', (x, -1.2, 0), seed=40 + k)
    # runway, pillars, candles
    place(runway, rt, 'wd_runway', (0, 3.0, 0), L=26.0)
    for k in range(9):
        y = 4.0 + k * 3.0
        for s in (-1, 1):
            place(flower_pillar, rt, f'wd_pillar{s}{k}', (s * 2.1, y, 0), seed=k * 2 + (s > 0))
            if k % 2 == 1: place(candle_stand, rt, f'wd_candle{s}{k}', (s * 2.1, y + 1.5, 0))
    # stage
    box('wd_stage', (16, 9, .6), (0, 34.5, .3), WHITE(), rt, bev=.02)
    for k in range(3): box(f'wd_stage_step{k}', (4.4, .4, .2 * (k + 1)), (0, 29.8 + k * .4 - .8, .1 * (k + 1)), WHITE(), rt)
    sc = node('wd_starlight', rt, (0, HY1 - .7, .6)); starlight_curtain(sc, 16.0, HH - 1.2, 1100)
    fa = node('wd_arch', rt, (0, 33.5, .6)); flower_arch(fa, 6.4, 4.8)
    place(lectern, rt, 'wd_lectern', (0, 36.0, .6), rz=math.pi)
    for s in (-1, 1):
        place(candle_stand, rt, f'wd_unity{s}', (s * 1.2, 35.0, .6), h=1.1)
        place(flower_pillar, rt, f'wd_stage_fl{s}', (s * 6.5, 32.0, .6), seed=60 + s, h=1.3)
    place(wedding_cake, rt, 'wd_cake', (5.5, 36.5, .6))
    # tables + guests
    for s in (-1, 1):
        for i in range(2):
            for j in range(4):
                x = s * (5.8 + i * 4.4); y = 6.0 + j * 5.8
                place(guest_table, rt, f'wd_table{s}{i}{j}', (x, y, 0), seed=s * 10 + i * 4 + j, guests=.95)
    # chandeliers
    for s in (-1, 1):
        for k in range(4):
            c = node(f'wd_chand{s}{k}', rt, (s * 8.0, 6.0 + k * 8.0, HH - .5)); cascade_chandelier(c, 1.1, 2.2, 55, seed=k + 3 * s)
    for k in range(3):
        c = node(f'wd_chand_c{k}', rt, (0, 8.0 + k * 9.0, HH - .5)); cascade_chandelier(c, 1.3, 2.6, 70, seed=20 + k)
    # spot lights on trusses at the sides
    confetti(rt, cols=(0xffffff, 0xf6c8d4, 0xf9e0e6), area=(4.0, 26.0), y0=3.0, z0=7.5, n=300)
    E = 1.65
    flycam(rt, [(0, (3, -8.5, E + .2), (U, 0, .25)), (3.5, (0, -6.0, E), (U, 0, 0)), (7.5, (0, -2.2, E), (U, 0, 0)),
                (11.0, (0, 3.0, E + .3), (U + .05, 0, 0)), (17.0, (0, 14.0, E + .6), (U + .1, 0, .15)), (23.0, (0, 24.0, E + .5), (U, 0, -.1)),
                (28.0, (0, 31.0, E + .8), (U + .05, 0, 0)), (32.0, (0, 34.5, E + .9), (U + .1, 0, 0)),
                (36.0, (1.5, 36.5, E + 1.0), (U - .05, 0, math.pi * .8)), (40.0, (0, 36.8, E + 1.4), (U - .06, 0, math.pi))])
    finish(2.0)
wedding.keep_origin = True

ASSETS = {'ka_set_wedding': wedding, 'ka_flower_pillar': pillar_prop, 'ka_flower_arch': arch_prop, 'ka_guest_round_table': table_prop,
          'ka_wedding_cake': lambda rt: (wedding_cake(rt), rest(0)), 'ka_starlight_curtain': curtain_prop, 'ka_wedding_runway': runway_prop,
          'ka_officiant_lectern': lectern_prop}
if __name__ == '__main__': run(ASSETS)
