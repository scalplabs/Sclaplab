"""Walk-in sets: a forest campsite at night and an independent bookstore.
ka_set_campsite: KURO 캠핑장 site (about 30 x 30 m of forest floor): a dome tent with its fly open, a canvas bell tent
  with warm light inside, a campfire with logs and flames, folding camp chairs and a low table with mugs, a lantern on
  a pole, a cooler box, a camping stove with a pot, string lights between trees, a wooden deck, pines and rocks around,
  a parked SUV-sized silhouette and a starry sky dome.  Clips: 'illuminate', 'fire' (flames flicker), 'tent' (bell
  tent door flap opens).
ka_set_bookstore: KURO 책방 (about 8 x 6 m): floor-to-ceiling wooden shelves full of books, a rolling library ladder,
  display tables with stacked new releases and handwritten recommendation cards, a reading nook with an armchair and
  a floor lamp, a counter with a register and a cat, pendant lamps, a shop window with the name, and a staff picks
  board.  Clips: 'illuminate', 'ladder' (ladder rolls along the shelf).
All names fictional (KURO).  run: python3 a_set_camp_books.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow
from a_set_beach_summit import pine, noise2, grid_mesh

PI = math.pi
OFF = (.001, .001, .001)

def camp_chair(name, parent, loc, rz, col):
    g = node(name, parent, loc, (0, 0, rz)); fm = mat('CP_ChairFrame', 0x2a2a2c, .5, .4)
    for sx in (-1, 1):
        stick(f'{name}_a{sx}', (sx * .25, -.25, 0), (sx * .25, .2, .45), .012, fm, g, 6)
        stick(f'{name}_b{sx}', (sx * .25, .25, 0), (sx * .25, -.2, .45), .012, fm, g, 6)
        stick(f'{name}_arm{sx}', (sx * .27, -.25, .6), (sx * .27, .15, .6), .012, fm, g, 6)
    box(f'{name}_seat', (.5, .45, .02), (0, 0, .42), mat(f'CP_Fabric{col:06x}', col, 0, .9), g, rot=(.15, 0, 0))
    box(f'{name}_back', (.5, .03, .5), (0, .25, .72), mat(f'CP_Fabric{col:06x}', col, 0, .9), g, rot=(-.2, 0, 0))
    return g

def campsite(rt):
    xs = np.linspace(-15, 15, 61); ys = np.linspace(-15, 15, 61)
    N = noise2(len(xs), len(ys), 21, 4); Z = (N - .5) * .8
    X, Y = np.meshgrid(xs, ys); Z[np.hypot(X, Y) < 6] *= .15
    grid_mesh('ground', xs, ys, Z, mat('CP_Ground', 0xffffff, 0, .95, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=.8), rt)
    box('gravel_pad', (6, 5, .04), (0, 0, .0), mat('CP_Gravel', 0x8a8478, 0, .9, ntex='sand_nrm.jpg', nstr=1.5), rt)
    # dome tent
    dt = node('dome_tent', rt, (-1.8, 1.2, 0), (0, 0, .4))
    sphere('dt_body', 1.2, (0, 0, 0), mat('CP_Dome', 0x2a7a5a, 0, .7, double=True), dt, 24, 12, scale=(1.1, 1.0, .9))
    for q in range(2): torus(f'dt_pole{q}', 1.2, .012, (0, 0, 0), M_blackmatte(), dt, 32, 6, rot=(PI / 2, 0, q * PI / 2 + PI / 4), arc=PI)
    box('dt_door', (.8, .02, .9), (0, -1.0, .45), mat('CP_DoorDark', 0x14241c, 0, .9), dt)
    box('dt_floor', (2.4, 2.2, .03), (0, 0, .015), mat('CP_TentFloor', 0x1a2a24, 0, .9), dt)
    # bell tent with glow
    bt = node('bell_tent', rt, (4.0, 3.2, 0), (0, 0, -.6))
    lathe('bt_canvas', [(0, 3.0), (.15, 2.95), (2.2, 1.4), (2.3, 1.3), (2.3, 0), (2.28, 0), (2.28, 1.28), (2.18, 1.38), (.14, 2.92), (0, 2.97)], (0, 0, 0), mat('CP_Canvas', 0xe8dcc0, 0, .8, transm=.25, double=True), bt, 32)
    stick('bt_pole', (0, 0, 0), (0, 0, 3.1), .03, mat('CP_Wood', 0xb8905a, 0, .6), bt, 8)
    inner = node('bt_light', bt); sphere('bt_glow', .2, (0, 0, 1.6), glow('CP_TentGlow', 0xffb060, 80), inner, 10, 8); inner.scale = OFF
    rbox('bt_bed', (1.4, 1.9, .3), (.8, .4, .15), mat('CP_Bedding', 0xf4f0e8, 0, .9), bt, .08)
    flap = node('bt_flap', bt, (-.5, -2.29, 0))
    plane_uv('bt_flap_p', 1.0, 1.7, (.5, 0, .85), mat('CP_Canvas2', 0xe8dcc0, 0, .8, double=True), flap)
    # fire pit
    fp = node('firepit', rt, (0, -1.0, 0))
    for q in range(10): sphere(f'fp_stone{q}', .14, (.55 * math.cos(q * PI / 5), .55 * math.sin(q * PI / 5), .06), mat('CP_Stone', 0x6a6660, 0, .8), fp, 8, 6, scale=(1.2, 1, .7))
    for q in range(5): cyl(f'log{q}', .06, .7, (0, 0, .12), mat('CP_Log', 0x5a3a24, 0, .9), fp, 10, rot=(PI / 2 - .5, 0, q * 1.26))
    for q in range(6): sphere(f'ember{q}', .08, (.15 * math.cos(q), .15 * math.sin(q), .06), glow('CP_Ember', 0xff4a10, 8), fp, 8, 6)
    fire = node('fire', fp)
    for q in range(5): lathe(f'flame{q}', [(0, 0), (.12 - q * .015, .05), (.08 - q * .01, .25), (.0, .55 - q * .05)], (.06 * math.cos(q * 1.3), .06 * math.sin(q * 1.3), .12), glow('CP_Flame', (0xff8a20, 0xffb040, 0xff6010, 0xffc860, 0xff7a18)[q], 30), fire, 10)
    # chairs + table
    for k, (a, col) in enumerate(((-2.0, 0x3a5a8a), (-1.0, 0xd8a040), (2.4, 0x8a3a3a), (3.5, 0x3a6a4a))):
        camp_chair(f'chair{k}', rt, (1.5 * math.cos(a), -1.0 + 1.5 * math.sin(a), 0), a - PI / 2, col)
    tb = node('camp_table', rt, (1.7, -2.2, 0))
    box('ct_top', (.9, .5, .03), (0, 0, .4), mat('CP_Wood', 0xb8905a, 0, .6), tb)
    for sx in (-1, 1): box(f'ct_leg{sx}', (.03, .45, .38), (sx * .4, 0, .19), M_blackmatte(), tb)
    for q in range(3): lathe(f'mug{q}', [(0, 0), (.04, 0), (.04, .1), (.037, .1), (.037, .005), (0, .005)], (-.25 + q * .22, 0, .415), mat(f'CP_Mug{q}', (0xf4f4f0, 0x2a6ad0, 0xd83a2a)[q], .3, .3), tb, 14)
    stv = node('stove', tb, (.3, .1, .415))
    cyl('stove_base', .1, .06, (0, 0, .03), M_satin(), stv, 14)
    lathe('stove_pot', [(0, 0), (.1, 0), (.1, .1), (.0, .1)], (0, 0, .07), mat('CP_Pot', 0x8a8a8a, .9, .3), stv, 16)
    rbox('cooler', (.6, .4, .4), (-1.2, -2.6, .2), mat('CP_Cooler', 0x2a8ad0, 0, .4, coat=.3), rt, .04)
    box('cooler_lid', (.6, .4, .06), (-1.2, -2.6, .43), mat('CP_CoolerLid', 0xf4f4f0, 0, .4), rt)
    # lantern pole + string lights between trees
    lights = node('lights', rt)
    stick('lantern_pole', (-3.0, -1.6, 0), (-3.0, -1.6, 2.0), .02, M_blackmatte(), rt, 6)
    stick('lantern_arm', (-3.0, -1.6, 1.95), (-2.7, -1.6, 1.95), .01, M_blackmatte(), rt, 6)
    lathe('lantern_cage', [(0, 0), (.07, 0), (.08, .2), (.03, .25), (0, .25)], (-2.7, -1.6, 1.62), mat('CP_LanternGlass', 0xf4e8d0, 0, .1, transm=.7, alpha=.5), rt, 12)
    sphere('lantern_bulb', .05, (-2.7, -1.6, 1.72), glow('CP_Lantern', 0xffc070, 40), lights, 8, 6)
    trees = [(-6, 4), (-4.5, -5), (5.5, -4.5), (6.5, 4.5), (-1, 7), (3, 7.5), (-7.5, 0), (7.5, -.5), (0, -7.5)]
    for k, (x, y) in enumerate(trees): pine(f'tree{k}', rt, (x, y, 0), 7 + (k % 3) * 1.5, (k % 3 - 1) * .05)
    for a, b in ((0, 1), (1, 8), (8, 2), (2, 3)):
        (x0, y0), (x1, y1) = trees[a], trees[b]
        for q in range(12):
            t = (q + .5) / 12; x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t; z = 2.8 - .5 * math.sin(t * PI)
            sphere(f'sl{a}{b}_{q}', .025, (x, y, z), glow('CP_String', 0xffd090, 30), lights, 6, 4)
        stick(f'sl_wire{a}{b}', (x0, y0, 2.8), (x1, y1, 2.8), .003, M_blackmatte(), rt, 4)
    lights.scale = OFF
    for k in range(14):
        r_ = random.Random(k); a = r_.uniform(0, 2 * PI); d = r_.uniform(9, 14)
        pine(f'far_tree{k}', rt, (d * math.cos(a), d * math.sin(a), 0), r_.uniform(8, 12), 0)
    for k in range(6): sphere(f'rock{k}', .4 + (k % 3) * .2, (-4 + k * 1.6, 5.5 - (k % 2) * 1.0, 0), mat('CP_Rock', 0x6a6660, 0, .8), rt, 10, 8, scale=(1.3, 1, .7))
    deck = node('deck', rt, (-1.8, 1.2, 0))
    rbox('car', (1.9, 4.4, 1.6), (5.5, -3.0, .85), mat('CP_Car', 0x2a2e34, .5, .3, coat=.8), rt, .25)
    # sky dome with stars
    r = random.Random(9)
    for q in range(180):
        a = r.uniform(0, 2 * PI); e = r.uniform(.25, 1.4)
        sphere(f'star{q}', r.uniform(.05, .12), (55 * math.cos(e) * math.cos(a), 55 * math.cos(e) * math.sin(a), 55 * math.sin(e) - 5), glow('CP_Star', 0xeef4ff, 30), rt, 4, 3)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(inner, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(fire, 'fire', 'scale', [(t, (1 + .1 * math.sin(t * 13), 1 + .1 * math.cos(t * 11), .85 + .25 * abs(math.sin(t * 7)))) for t in [i * .1 for i in range(41)]])
    clip(flap, 'tent', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.5, (0, 0, -1.4)), (D_, (0, 0, -1.4))])
    return rt

BOOK_COLS = (0x8a2a2a, 0x2a4a7a, 0x3a6a3a, 0xd8b060, 0x5a3a6a, 0xe8e0d0, 0x2a2a2e, 0xc85a2a, 0x6a8a9a, 0xf0d0a0)

def shelf_books(name, parent, x0, x1, y, z, depth, seed, face='-y'):
    r = random.Random(seed); x = x0; k = 0
    while x < x1 - .03:
        w = r.uniform(.02, .045); h = r.uniform(.18, .28)
        c = BOOK_COLS[r.randrange(len(BOOK_COLS))]
        box(f'{name}_{k}', (w, depth, h), (x + w / 2, y, z + h / 2), mat(f'BKS_Book{c:06x}', c, 0, .7), parent)
        x += w + .002; k += 1
        if r.random() < .05: x += .1

def bookstore(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 3.2
    box('floor', (8, 6, .04), (0, 0, -.02), mat('BKS_Floor', 0xffffff, 0, .5, tex='wood_oak_col.jpg', coat=.2), rt)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), mat('BKS_Ceil', 0xe8e0d0, 0, .8), rt)
    wm = mat('BKS_Wall', 0xe8dcc4, 0, .8)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.12)
    fr = mat('BKS_Frame', 0x1a3a2e, 0, .5)
    box('front_lo', (8, .1, .5), (0, Y0, .25), fr, rt); box('front_hi', (8, .1, .5), (0, Y0, H - .25), fr, rt)
    for x in (-4, -1.4, 1.4, 2.6, 4): box(f'front_mull{x}', (.07, .1, H), (x, Y0, H / 2), fr, rt)
    for a, b in ((-4, -1.4), (-1.4, 1.4), (2.6, 4)): box(f'front_glass{a}', (b - a, .02, H - 1.0), ((a + b) / 2, Y0, .5 + (H - 1.0) / 2), mat('BKS_Glass', 0xdfe8ec, 0, .02, transm=.95, alpha=.1), rt)
    sign('bks_name', ['KURO 책방'], 2.4, .4, (-1.2, Y0 - .06, H - .25), (26, 58, 46), (240, 220, 160), rt, res=(1000, 166), emit=0)
    wood = mat('BKS_Wood', 0xffffff, 0, .55, tex='wood_oak_col.jpg')
    # wall shelves: back wall + left wall, floor to ceiling
    bk = node('back_shelf', rt, (0, Y1 - .2, 0))
    box('bs_back', (7.8, .02, H), (0, .15, H / 2), wood, bk)
    for k in range(9): box(f'bs_side{k}', (.04, .32, H), (-3.9 + k * .975, 0, H / 2), wood, bk)
    for z in [.05 + i * .38 for i in range(9)]:
        box(f'bs_shelf{z:.2f}', (7.8, .32, .025), (0, 0, z), wood, bk)
        for k in range(8): shelf_books(f'bb{z:.2f}_{k}', bk, -3.88 + k * .975, -3.88 + (k + 1) * .975 - .04, 0, z + .013, .22, int(z * 100) + k)
    stick('ladder_rail', (-3.9, -.25, 2.9), (3.9, -.25, 2.9), .015, mat('BKS_Brass', 0xc8a050, 1, .3), bk, 8)
    ld = node('ladder', bk, (-2.5, -.25, 0))
    for sx in (-1, 1): stick(f'ld_rail{sx}', (sx * .22, -.6, 0), (sx * .22, 0, 2.9), .02, wood, ld, 6)
    for q in range(9):
        t = (q + 1) / 10; stick(f'ld_rung{q}', (-.22, -.6 * (1 - t), 2.9 * t), (.22, -.6 * (1 - t), 2.9 * t), .015, wood, ld, 6)
    lf = node('left_shelf', rt, (X0 + .2, -.2, 0), (0, 0, PI / 2))
    box('ls_back', (4.4, .02, H), (0, .15, H / 2), wood, lf)
    for k in range(5): box(f'ls_side{k}', (.04, .32, H), (-2.2 + k * 1.1, 0, H / 2), wood, lf)
    for z in [.05 + i * .38 for i in range(9)]:
        box(f'ls_shelf{z:.2f}', (4.4, .32, .025), (0, 0, z), wood, lf)
        for k in range(4): shelf_books(f'lb{z:.2f}_{k}', lf, -2.18 + k * 1.1, -2.18 + (k + 1) * 1.1 - .04, 0, z + .013, .22, 500 + int(z * 100) + k)
    # display tables
    for t_, (x, y) in enumerate(((-1.0, -.6), (1.0, -.6), (0, 1.2))):
        tg = node(f'table{t_}', rt, (x, y, 0))
        box(f't{t_}_top', (1.4, .8, .05), (0, 0, .78), wood, tg)
        for sx in (-1, 1):
            for sy in (-1, 1): box(f't{t_}_leg{sx}{sy}', (.05, .05, .76), (sx * .65, sy * .35, .38), wood, tg)
        r_ = random.Random(t_)
        for s in range(6):
            sx, sy = -.5 + (s % 3) * .5, -.2 + (s // 3) * .4
            n = r_.randint(3, 7); c = BOOK_COLS[r_.randrange(10)]
            for q in range(n): box(f't{t_}_stack{s}_{q}', (.15, .22, .025), (sx, sy, .82 + q * .027), mat(f'BKS_Book{c:06x}', c, 0, .7), tg, rot=(0, 0, r_.uniform(-.05, .05)))
            if s % 2 == 0: sign(f'bks_card{t_}{s}', ['추천!'], .1, .07, (sx, sy - .12, .86 + n * .027), (250, 246, 230), (180, 40, 40), tg, rot=(-.6, 0, 0), res=(200, 140), emit=0)
    # reading nook
    nk = node('nook', rt, (2.9, 1.5, 0), (0, 0, -2.4))
    lm_ = mat('BKS_Velvet', 0x6a3a2a, 0, .7, ntex='fabric_red_nrm.jpg', nstr=.6)
    rbox('ac_seat', (.8, .8, .45), (0, 0, .3), lm_, nk, .08); rbox('ac_back', (.8, .2, .6), (0, .35, .75), lm_, nk, .08)
    for sx in (-1, 1): rbox(f'ac_arm{sx}', (.15, .8, .55), (sx * .42, 0, .4), lm_, nk, .06)
    stick('fl_pole', (.7, .3, 0), (.7, .3, 1.5), .015, mat('BKS_Brass', 0xc8a050, 1, .3), nk, 8)
    lathe('fl_shade', [(0, .3), (.12, .3), (.2, 0), (.19, -.01), (.11, .29), (0, .29)], (.7, .3, 1.35), mat('BKS_Shade', 0xf0e4c8, 0, .7, transm=.4, double=True), nk, 20)
    lights = node('lights', rt)
    sphere('fl_bulb', .05, (0, 0, 0), glow('BKS_Bulb', 0xffd8a0, 40), lights, 8, 6).location = (2.9 + .7 * math.cos(-2.4) - .3 * math.sin(-2.4), 1.5 + .7 * math.sin(-2.4) + .3 * math.cos(-2.4), 1.45)
    box('rug', (1.6, 1.2, .01), (2.8, 1.4, .005), mat('BKS_Rug', 0x8a4a3a, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=1), rt)
    # counter with cat
    ct = node('counter', rt, (2.8, -1.8, 0))
    box('ct_body', (1.5, .6, .95), (0, 0, .475), wood, ct)
    box('ct_top', (1.6, .7, .04), (0, 0, .97), mat('BKS_Top', 0x2a1e16, 0, .4, coat=.3), ct)
    rbox('ct_pos', (.3, .25, .08), (-.4, 0, 1.03), M_blackgloss(), ct, .02)
    cat = node('cat', ct, (.4, 0, .99))
    sphere('cat_body', .14, (0, 0, .09), mat('BKS_Cat', 0xd88a3a, 0, .8), cat, 14, 10, scale=(1.5, 1, .8))
    sphere('cat_head', .08, (.2, 0, .14), mat('BKS_Cat', 0xd88a3a, 0, .8), cat, 12, 10)
    for s in (-1, 1): lathe(f'cat_ear{s}', [(0, 0), (.025, 0), (0, .05)], (.22, s * .04, .2), mat('BKS_Cat', 0xd88a3a, 0, .8), cat, 6)
    torus('cat_tail', .12, .02, (-.15, .05, .03), mat('BKS_Cat', 0xd88a3a, 0, .8), cat, 12, 6, arc=PI)
    sign('bks_picks', ['이달의 추천', '밤의 서점', '고양이와 나', '봄날의 산책'], .9, 1.1, (X1 - .07, -.3, 1.6), (40, 34, 28), (240, 230, 200), rt, rot=(0, 0, -PI / 2), res=(450, 550), emit=0)
    for k, (x, y) in enumerate(((-1.0, -.6), (1.0, -.6), (0, 1.2), (-2.5, 1.0))):
        stick(f'pend_cord{k}', (x, y, H), (x, y, 2.2), .004, M_blackmatte(), rt, 4)
        lathe(f'pend{k}', [(0, .22), (.04, .22), (.18, 0), (.17, -.01), (.035, .21), (0, .21)], (x, y, 2.0), mat('BKS_Pend', 0x1a3a2e, .3, .4, double=True), rt, 18)
        sphere(f'pend_bulb{k}', .045, (x, y, 2.02), glow('BKS_Bulb', 0xffd8a0, 40), lights, 8, 6)
    lights.scale = OFF
    plant('plant', rt, (X1 - .5, Y0 + .5, 0))
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(ld, 'ladder', 'location', [(0, (-2.5, -.25, 0)), (.3, (-2.5, -.25, 0)), (2.3, (1.5, -.25, 0)), (D_, (1.5, -.25, 0))])
    return rt

for f in (campsite, bookstore): f.keep_origin = True
ASSETS = {'ka_set_campsite': campsite, 'ka_set_bookstore': bookstore}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
