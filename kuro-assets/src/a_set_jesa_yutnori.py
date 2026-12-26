"""Sets: a holiday ancestral-rite room and a holiday courtyard with folk games.
ka_set_jesa_room: KURO 종갓집 제사 방 (6 x 5 m, ondol floor): a folding screen of calligraphy panels, a tiered rite table
  laid in rows with fruit, rice cakes, jeon, fish, soup and wine cups, a pair of candles, an incense burner with
  smoke, a memorial tablet frame, a straw mat for bows, cushions and a sliding paper door.  Clips: 'illuminate',
  'candles' (the flames flicker), 'incense' (smoke curls up), 'pour' (a wine cup is filled).
ka_set_yutnori_yard: KURO 고택 마당 설날 (24 x 18 m): a hanok courtyard with a mat for yutnori and its board, four
  yut sticks, a neolttwigi seesaw plank, a tall swing frame, kites in the sky, a straw-roofed shed, jars on a
  terrace and a stone wall.  Clips: 'illuminate', 'yut' (the sticks are tossed and land), 'kite' (the kites flutter
  and drift), 'swing' (the swing seat sways).
All names fictional.  run: python3 a_set_jesa_yutnori.py [name ...]"""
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

def callig_fn(im, d):
    W, H_ = im.size; rr = random.Random(208); d.rectangle([0, 0, W, H_], fill=(236, 226, 200))
    pw = W / 8
    for p in range(8):
        x0 = p * pw; d.rectangle([x0 + 4, 4, x0 + pw - 4, H_ - 4], outline=(90, 60, 40), width=5)
        for k in range(5):
            y = 50 + k * (H_ - 100) / 5
            for s in range(rr.randint(3, 6)):
                xa = x0 + pw * .3 + rr.uniform(0, pw * .4); ya = y + rr.uniform(0, 40)
                d.line([(xa, ya), (xa + rr.uniform(-20, 20), ya + rr.uniform(5, 30))], fill=(20, 16, 14), width=rr.choice((4, 5, 7)))

def ondol_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(214, 170, 100))
    for i in range(0, W, 128): d.line([(i, 0), (i, H_)], fill=(170, 130, 70), width=3)
    for j in range(0, H_, 128): d.line([(0, j), (W, j)], fill=(170, 130, 70), width=3)

def jesa_room(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.5, 2.5, 2.7
    rr = random.Random(2081)
    uv_box(box('floor', (6, 5, .04), (0, 0, -.02), mat('JS_Ondol', 0xffffff, 0, .25, tex=_tex('js_ondol.jpg', (512, 512), ondol_fn), coat=.8), rt), 1.0)
    box('ceiling', (6, 5, .04), (0, 0, H + .02), mat('JS_Ceil', 0xe8dcc4, 0, .9), rt)
    for k in range(6): box(f'rafter{k}', (6, .12, .12), (0, -2.2 + k * .9, H - .06), mat('JS_Wood', 0x6a4426, 0, .6), rt)
    wm = mat('JS_Wall', 0xf0e6d0, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(1.0, 4.0, .3, 2.2)]), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    paper = mat('JS_Paper', 0xffffff, 0, .7, tex=_tex('js_paper.jpg', (512, 512), lambda im, d: [d.rectangle([0, 0, 512, 512], fill=(246, 238, 220))] + [d.rectangle([x, 0, x + 8, 512], fill=(110, 72, 40)) for x in range(0, 512, 64)] + [d.rectangle([0, y, 512, y + 8], fill=(110, 72, 40)) for y in range(0, 512, 64)]), emit=0xfff4dc, emit_s=.6)
    for k in range(2): box(f'door{k}', (.04, 1.45, 1.9), (X1 - .06, -.75 + k * 1.5, 1.25), paper, rt)
    # screen
    scr = node('screen', rt, (0, Y1 - .35, 0))
    tex = _tex('js_callig.jpg', (1600, 400), callig_fn)
    for p in range(8):
        a = .22 if p % 2 == 0 else -.22
        plane_uv(f'scr{p}', .5, 1.6, (-1.75 + p * .5, 0, .95), mat('JS_Screen', 0xffffff, 0, .7, tex=tex), scr, uv=(p / 8, 0, (p + 1) / 8, 1), rot=(0, 0, a))
        box(f'scr{p}_top', (.52, .04, .05), (-1.75 + p * .5, .01, 1.77), mat('JS_Wood', 0x6a4426, 0, .6), scr, rot=(0, 0, a))
    # rite table (two tiers)
    tb = node('table', rt, (0, 1.2, 0))
    lac = mat('JS_Lac', 0x3a1a10, .1, .2, coat=1)
    rbox('tb_top', (2.0, .9, .06), (0, 0, .62), lac, tb, .02)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'tb_leg{sx}{sy}', (.06, .06, .6), (sx * .92, sy * .4, .3), lac, tb)
    rbox('tb_back', (2.0, .35, .06), (0, .3, .8), lac, tb, .02)
    for sx in (-1, 1): box(f'tb_back_l{sx}', (.05, .05, .18), (sx * .9, .3, .7), lac, tb)
    wood = mat('JS_Bowl', 0x8a4a2a, .1, .3, coat=.8)
    def dish(name, x, y, z, items, col, r=.12, h=.12, stack=4):
        cyl(f'{name}_foot', r * .6, h, (x, y, z), wood, tb, 16)
        cyl(f'{name}_plate', r, .02, (x, y, z + h), wood, tb, 20)
        if items == 'pile':
            for k in range(stack):
                for j in range(max(1, 4 - k)):
                    a = j * 2 * PI / max(1, 4 - k) + k
                    sphere(f'{name}_f{k}{j}', r * .32, (x + r * .45 * math.cos(a) * (1 - k * .3), y + r * .45 * math.sin(a) * (1 - k * .3), z + h + .05 + k * .065), mat(f'JS_F_{name}', col, 0, .4, coat=.4), tb, 10, 8)
        elif items == 'stack':
            for k in range(stack): rbox(f'{name}_s{k}', (r * 1.5, r * 1.0, .03), (x, y, z + h + .03 + k * .032), mat(f'JS_F_{name}', col, 0, .6), tb, .005, rot=(0, 0, k * .2))
        elif items == 'fish':
            sphere(f'{name}_fish', r * .5, (x, y, z + h + .04), mat(f'JS_F_{name}', col, .3, .3, coat=.6), tb, 12, 8, scale=(2.6, .9, .6))
        elif items == 'bowl':
            lathe(f'{name}_b', [(.0, 0), (.06, 0), (.08, .07)], (x, y, z + h), mat('JS_Brass', 0xc89a40, .9, .3), tb, 16, close_top=False)
            cyl(f'{name}_soup', .075, .01, (x, y, z + h + .055), mat(f'JS_F_{name}', col, 0, .2, coat=1), tb, 16)
    # back tier: wine cup, rice, soup, tablet
    dish('rice', -.35, .3, .83, 'bowl', 0xf4f0e8)
    dish('soup', .35, .3, .83, 'bowl', 0xa86a3a)
    cup = node('cup', tb, (0, .3, .86))
    lathe('cup_b', [(.0, 0), (.03, 0), (.045, .05)], (0, 0, 0), mat('JS_Brass', 0xc89a40, .9, .3), cup, 12, close_top=False)
    wine = node('wine', cup, (0, 0, .02)); cyl('wine_l', .04, .025, (0, 0, 0), mat('JS_Wine', 0xe8d8a0, 0, .05, alpha=.7), wine, 12)
    wine.scale = (1, 1, .001)
    # front rows
    fr = (('apple', 'pile', 0xc82a2a), ('pear', 'pile', 0xe8d080), ('persim', 'pile', 0xf06a14), ('chestnut', 'pile', 0x7a4a22), ('jujube', 'pile', 0x8a1a10))
    for k, (n, it, c) in enumerate(fr): dish(n, -.8 + k * .4, -.3, .65, it, c, r=.12)
    mid = (('tteok', 'stack', 0xf4e8f0), ('jeon', 'stack', 0xe8b850), ('fish', 'fish', 0x9aa0a8), ('namul', 'stack', 0x4a8a3a), ('yakgwa', 'stack', 0x8a5a2a))
    for k, (n, it, c) in enumerate(mid): dish(n, -.8 + k * .4, .02, .65, it, c, r=.13, h=.08, stack=5)
    candles = []
    for sx in (-1, 1):
        cyl(f'cand{sx}_h', .04, .08, (sx * .85, .3, .83), mat('JS_Brass', 0xc89a40, .9, .3), tb, 14)
        cyl(f'cand{sx}', .022, .25, (sx * .85, .3, .91), mat('JS_Candle', 0xf4f0e8, 0, .5), tb, 12)
        fl = node(f'flame{sx}', tb, (sx * .85, .3, 1.19)); sphere(f'flame{sx}_s', .014, (0, 0, 0), glow('JS_Flame', 0xffb050, 40), fl, 8, 6, scale=(1, 1, 2)); candles.append(fl)
    box('tablet', (.25, .04, .45), (0, .42, 1.06), mat('JS_Tablet', 0xf4ecd8, 0, .5), tb)
    box('tablet_fr', (.3, .05, .5), (0, .44, 1.06), lac, tb)
    # incense table
    it = node('incense_tbl', rt, (0, .35, 0))
    rbox('it_top', (.5, .4, .04), (0, 0, .36), lac, it, .01)
    for sx in (-1, 1): box(f'it_l{sx}', (.04, .36, .34), (sx * .22, 0, .17), lac, it)
    lathe('burner', [(.0, 0), (.07, 0), (.09, .08), (.07, .1)], (0, 0, .38), mat('JS_Brass', 0xc89a40, .9, .3), it, 16, close_top=False)
    for k in range(3): stick(f'stick{k}', ((k - 1) * .015, 0, .45), ((k - 1) * .02, 0, .62), .002, mat('JS_Inc', 0x6a3a2a, 0, .7), it, 3)
    smoke = node('smoke', it, (0, 0, .64))
    for k in range(6): sphere(f'smoke{k}', .02 + k * .008, (.02 * math.sin(k), .01 * math.cos(k), k * .07), mat('JS_Smoke', 0xe8e8e8, 0, .9, alpha=.04), smoke, 8, 6)
    box('straw_mat', (1.4, 1.0, .02), (0, -.6, .01), mat('JS_Straw', 0xc8a868, 0, .9, tex=_tex('js_straw.jpg', (256, 256), tile_tex((200, 168, 104), (170, 140, 86), 16))), rt)
    for q, (x, y) in enumerate(((-1.6, -1.2), (1.6, -1.2), (-1.6, .2), (1.6, .2))):
        rbox(f'cush{q}', (.55, .55, .08), (x, y, .04), mat(f'JS_Cush{q % 2}', (0x2a4a7a, 0x8a2a3a)[q % 2], 0, .8), rt, .03)
    lights = node('lights', rt)
    box('lamp', (.6, .6, .04), (0, 0, H - .14), glow('JS_Lamp', 0xffe8c8, 16), lights)
    lights.scale = OFF
    D_ = 5.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for fl in candles: clip(fl, 'candles', 'scale', [(i / 10, (1, 1, 1 + .35 * math.sin(i * 2.1) * math.cos(i * 1.3))) for i in range(51)])
    clip(smoke, 'incense', 'location', [(0, (0, 0, .64)), (D_, (.03, .02, .85))], linear=True)
    clip(smoke, 'incense', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 2.4))], linear=True)
    clip(wine, 'pour', 'scale', [(0, (1, 1, .001)), (1.0, (1, 1, .001)), (2.2, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

def yut_board_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(236, 220, 180))
    pts = []
    for k in range(6): pts += [(80 + k * (W - 160) / 5, 80), (80 + k * (W - 160) / 5, H_ - 80), (80, 80 + k * (H_ - 160) / 5), (W - 80, 80 + k * (H_ - 160) / 5)]
    for k in range(7): t = k / 6; pts += [(80 + t * (W - 160), 80 + t * (H_ - 160)), (W - 80 - t * (W - 160), 80 + t * (H_ - 160))]
    d.rectangle([80, 80, W - 80, H_ - 80], outline=(90, 40, 20), width=6)
    d.line([(80, 80), (W - 80, H_ - 80)], fill=(90, 40, 20), width=4); d.line([(W - 80, 80), (80, H_ - 80)], fill=(90, 40, 20), width=4)
    for (x, y) in pts: d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=(200, 40, 30), outline=(90, 40, 20), width=3)

def yutnori_yard(rt):
    rr = random.Random(2082)
    uv_box(box('yard', (30, 24, .04), (0, 0, -.03), mat('YN_Earth', 0xffffff, 0, .9, tex=_tex('yn_earth2.jpg', (512, 512), tile_tex((120, 98, 72), (106, 86, 64), 1))), rt), 4.0)
    # hanok wings (massing with roof)
    for q, (x, y, w, d_, rz) in enumerate(((0, 8, 16, 5, 0), (-10, 0, 5, 12, 0), (10, 0, 5, 12, 0))):
        uv_box(box(f'hall{q}_base', (w, d_, .5), (x, y, .25), mat('YN_Stone', 0xffffff, 0, .8, tex='concrete_col.jpg'), rt), 1.0)
        box(f'hall{q}_body', (w - .6, d_ - .8, 2.6), (x, y, 1.8), mat('YN_Wall2', 0xb8ab90, 0, .85), rt)
        box(f'hall{q}_lintel', (w - .5, d_ - .7, .3), (x, y, 3.0), mat('YN_Beam', 0x5a3a22, 0, .6), rt)
        box(f'hall{q}_maru', (w - .4, d_ - .6, .12), (x, y, .56), mat('YN_Maru', 0x8a6a42, 0, .5, coat=.4), rt)
        lng = max(w, d_)
        for sx in (-1, 1):
            if w >= d_: box(f'hall{q}_roof{sx}', (w + 1.2, d_ / 2 + 1.0, .25), (x, y + sx * (d_ / 4 + .2), 3.6), mat('YN_Tile', 0x3a3e44, .2, .6), rt, rot=(-sx * .5, 0, 0))
            else: box(f'hall{q}_roof{sx}', (w / 2 + 1.0, d_ + 1.2, .25), (x + sx * (w / 4 + .2), y, 3.6), mat('YN_Tile', 0x3a3e44, .2, .6), rt, rot=(0, sx * .5, 0))
        for k in range(int(lng // 1.6)):
            if w >= d_: box(f'hall{q}_door{k}', (1.2, .05, 1.8), (x - w / 2 + 1.2 + k * 1.6, y - d_ / 2 + .38, 1.5), mat('YN_Paper2', 0xd8ccb0, 0, .7), rt)
            else: box(f'hall{q}_door{k}', (.05, 1.2, 1.8), (x - (w / 2 - .38) * (1 if x > 0 else -1), y - d_ / 2 + 1.2 + k * 1.6, 1.5), mat('YN_Paper2', 0xd8ccb0, 0, .7), rt)
        for k in range(int(lng // 1.6) + 1):
            if w >= d_: cyl(f'hall{q}_col{k}', .11, 2.5, (x - w / 2 + .4 + k * 1.6, y - d_ / 2 + .35, .56), mat('YN_Beam', 0x5a3a22, 0, .6), rt, 12)
            else: cyl(f'hall{q}_col{k}', .11, 2.5, (x - (w / 2 - .35) * (1 if x > 0 else -1), y - d_ / 2 + .4 + k * 1.6, .56), mat('YN_Beam', 0x5a3a22, 0, .6), rt, 12)
    for k in range(12): uv_box(box(f'swall{k}', (2.0, .6, 1.4), (-11 + k * 2.0, -10, .7), mat('YN_SWall', 0xffffff, 0, .9, tex='concrete_col.jpg'), rt, rot=(0, 0, rr.uniform(-.02, .02))), 1.0)
    # yut mat + board
    box('mat', (3.0, 2.2, .02), (0, -1.0, .01), mat('YN_Mat', 0xc8a868, 0, .9, tex=_tex('js_straw.jpg', (256, 256), tile_tex((200, 168, 104), (170, 140, 86), 16))), rt)
    plane_uv('board', 1.0, 1.0, (.8, -1.0, .025), mat('YN_Board', 0xffffff, 0, .7, tex=_tex('yn_board.jpg', (600, 600), yut_board_fn)), rt, rot=(-PI / 2, 0, 0))
    for k in range(4): cyl(f'mal{k}', .035, .04, (.5 + k * .12, -.6, .03), mat(f'YN_Mal{k % 2}', (0x2a2a2a, 0xf4f4f0)[k % 2], 0, .4), rt, 12)
    yuts = []
    for k in range(4):
        yg = node(f'yut{k}', rt, (-.6 + k * .14, -1.0, .04), (0, PI / 2, .1 * k))
        cyl(f'yut{k}_b', .03, .2, (0, 0, -.1), mat('YN_Yut', 0xd8b880, 0, .6), yg, 10)
        box(f'yut{k}_flat', (.045, .001, .2), (0, -.03, 0), mat('YN_YutF', 0xe8d0a0, 0, .6), yg)
        yuts.append(yg)
    # seesaw
    ss = node('seesaw', rt, (-5, -4, 0))
    rbox('ss_mound', (.6, .6, .35), (0, 0, .17), mat('YN_Straw', 0xc8a868, 0, .9), ss, .2)
    plank = node('ss_plank', ss, (0, 0, .38))
    box('ss_p', (4.0, .35, .06), (0, 0, 0), M_walnut(), plank)
    # swing
    sw = node('swing_frame', rt, (5, -4, 0))
    for sx in (-1, 1): stick(f'sw_post{sx}', (sx * 1.2, 0, 0), (sx * .8, 0, 6.0), .1, mat('YN_Log', 0x6a4426, 0, .7), sw, 10)
    stick('sw_beam', (-1.0, 0, 5.9), (1.0, 0, 5.9), .09, mat('YN_Log', 0x6a4426, 0, .7), sw, 10)
    seat = node('swing', sw, (0, 0, 5.85))
    for sx in (-1, 1): stick(f'sw_rope{sx}', (sx * .3, 0, 0), (sx * .3, 0, -5.2), .015, mat('YN_Rope', 0xd8c890, 0, .8), seat, 4)
    box('sw_seat', (.7, .25, .05), (0, 0, -5.2), M_walnut(), seat)
    for k in range(6): box(f'sw_ribbon{k}', (.04, .01, .5), (-.6 + k * .24, 0, 5.6), mat(f'YN_Rib{k % 3}', (0xd82a2a, 0x2a5ad8, 0xf0c020)[k % 3], 0, .6), sw)
    # kites
    kites = []
    for k in range(2):
        kg = node(f'kite{k}', rt, (-3 + k * 7, 6 + k * 3, 14 + k * 3))
        plane_uv(f'kite{k}_p', 1.0, 1.3, (0, 0, 0), mat(f'YN_Kite{k}', (0xf4f0e8, 0xf0d040)[k], 0, .6, double=True), kg)
        cyl(f'kite{k}_hole', .18, .005, (0, -.001, .05), mat('YN_Hole', 0x2a2a2a, 0, .6), kg, 16, rot=(PI / 2, 0, 0)) if k == 0 else None
        for j in range(2): stick(f'kite{k}_tail{j}', ((j - .5) * .4, 0, -.65), ((j - .5) * .6, .1, -2.2), .01, mat('YN_Rib0', 0xd82a2a, 0, .6), kg, 3)
        kites.append(kg)
    stick('kite_string', (-3, 6, 14), (-2, -6, 1.4), .003, mat('YN_Str', 0xf8f8f8, 0, .5), rt, 3)
    # shed + jars
    uv_box(box('shed', (3.0, 2.0, 2.0), (12, -7, 1.0), mat('YN_Shed', 0xffffff, 0, .9, tex='wood_pine_col.jpg'), rt), 1.0)
    lathe('shed_roof', [(2.3, 0), (.1, 1.0)], (12, -7, 2.0), mat('YN_Thatch', 0xb89a5a, 0, .95), rt, 16)
    box('terrace', (4, 1.6, .4), (-7.5, -7.5, .2), mat('YN_Stone', 0xffffff, 0, .8, tex='concrete_col.jpg'), rt)
    for k in range(7): lathe(f'jar{k}', [(.0, 0), (.18, .02), (.3, .3), (.26, .6), (.16, .68), (.0, .7)], (-9 + k * .55, -7.5 + (k % 2) * .4, .4), mat('YN_Onggi', 0x5a3420, .1, .3, coat=.6), rt, 18)
    lights = node('lights', rt)
    for k in range(6): sphere(f'lantern{k}', .2, (-6 + k * 2.4, 5.2, 3.0), glow('YN_Lantern', 0xff6a3a, 18), lights, 10, 8, scale=(1, 1, 1.3))
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, yg in enumerate(yuts):
        x0, y0, z0 = yg.location; ex = x0 + rr.uniform(-.5, .5); ey = y0 + rr.uniform(-.4, .4)
        flip = PI / 2 if k % 2 == 0 else -PI / 2
        kk = [(0, (x0, y0, z0)), (1.0, (x0, y0, z0))]; rk = [(0, (0, PI / 2, .1 * k)), (1.0, (0, PI / 2, .1 * k))]
        for i in range(1, 9):
            u = i / 8; kk.append((1.0 + u * .9, (x0 + (ex - x0) * u, y0 + (ey - y0) * u, z0 + 1.8 * math.sin(PI * u))))
            rk.append((1.0 + u * .9, (u * 6 * PI + (flip if u == 1 else 0), PI / 2, .1 * k + u * 2)))
        kk.append((D_, kk[-1][1])); rk.append((D_, rk[-1][1]))
        clip(yg, 'yut', 'location', kk); clip(yg, 'yut', 'rotation_euler', rk)
    for k, kg in enumerate(kites):
        x0, y0, z0 = kg.location
        clip(kg, 'kite', 'location', [(i / 10, (x0 + .8 * math.sin(i / 10 * .8 + k), y0, z0 + .5 * math.sin(i / 10 * 1.3 + k))) for i in range(61)])
        clip(kg, 'kite', 'rotation_euler', [(i / 10, (.15 * math.sin(i / 10 * 3 + k), 0, .25 * math.sin(i / 10 * 2 + k))) for i in range(61)])
    clip(seat, 'swing', 'rotation_euler', [(i / 10, (.45 * math.sin(i / 10 * 1.4), 0, 0)) for i in range(61)])
    clip(plank, 'swing', 'rotation_euler', [(i / 10, (0, .18 * math.sin(i / 10 * 2.2), 0)) for i in range(61)])
    return rt

for f in (jesa_room, yutnori_yard): f.keep_origin = True
ASSETS = {'ka_set_jesa_room': jesa_room, 'ka_set_yutnori_yard': yutnori_yard}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
