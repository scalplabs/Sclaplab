"""Sets: a 24-hour gukbap restaurant and a table-tennis club.
ka_set_gukbap: KURO 국밥 (8 x 6 m): an open kitchen front with three iron cauldrons on gas burners, a ladle, stacked
  earthen bowls, six tables with stools, steaming bowls of soup with side dishes, a menu board, a spoon drawer and
  tissue on every table, a water cooler, a wall TV and the shop sign over the glass front.  Clips: 'illuminate',
  'steam' (cauldron and bowl steam rises), 'ladle' (the ladle dips and pours), 'bubble' (broth surfaces pulse).
ka_set_pingpong: KURO 탁구클럽 (12 x 8 m): four blue tables with nets on a red sport floor, dividers, paddles and
  balls, a flip scoreboard, a ball robot, benches, a paddle rack, lockers and banners.  Clips: 'illuminate', 'rally'
  (a ball crosses the table and the paddles swing), 'score' (the flip score changes), 'robot' (the robot fires balls).
All names fictional (KURO).  run: python3 a_set_gukbap_pingpong.py [name ...]"""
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

def menu_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(246, 236, 210)); f = ImageFont.truetype(FK, 40)
    d.rectangle([0, 0, W, 80], fill=(120, 30, 20)); d.text((W / 2, 40), '차림표', font=ImageFont.truetype(FK, 50), fill=(255, 240, 200), anchor='mm')
    for i, (n, p) in enumerate((('순대국', '9,000'), ('돼지국밥', '9,000'), ('내장탕', '10,000'), ('수육 (소)', '20,000'), ('수육 (대)', '28,000'), ('소주 · 맥주', '5,000'))):
        y = 120 + i * 62; d.text((40, y), n, font=f, fill=(40, 30, 20)); d.text((W - 40, y), p, font=f, fill=(120, 30, 20), anchor='ra')
    d.text((W / 2, H_ - 36), '공기밥 무한 리필 · 24시간', font=ImageFont.truetype(FK, 30), fill=(90, 60, 30), anchor='mm')

def gukbap(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 2.8
    rr = random.Random(176)
    uv_box(box('floor', (8, 6, .04), (0, 0, -.02), mat('GB_Floor', 0xffffff, 0, .55, tex=_tex('gb_floor.jpg', (512, 512), tile_tex((150, 120, 96), (110, 86, 66), 5)), coat=.3), rt), 1.3)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), mat('GB_Ceil', 0xe8e0d0, 0, .9), rt)
    wm = mat('GB_Wall', 0xe6d8bc, 0, .8, tex='stucco_sand_col.jpg', ntex='stucco_sand_nrm.jpg', nstr=.4)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.3, 7.7, 0, 2.3)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.14)
    uv_box(box('wain', (8, .02, 1.0), (0, Y1 - .08, .5), mat('GB_Wain', 0x7a5a3a, 0, .6, tex='wood_dark_col.jpg'), rt), 1.0)
    gl = mat('GB_Glass', 0xeef4f4, 0, .03, transm=.95, alpha=.15, double=True)
    box('front_glass', (7.4, .02, 2.3), (0, Y0, 1.15), gl, rt)
    for x in (-3.7, -1.2, 1.2, 3.7): box(f'mull{x}', (.05, .06, 2.3), (x, Y0, 1.15), M_satin(), rt)
    sign('shop_sign', ['KURO 국밥', '24시 · 순대국 · 돼지국밥'], 7.4, .5, (0, Y0 - .09, 2.55), (120, 30, 20), (255, 236, 190), rt, res=(1850, 125), emit=.5)
    sign('glass_txt', ['수육 · 내장탕'], 1.4, .3, (-2.4, Y0 - .02, 1.4), (255, 255, 255), (120, 30, 20), rt, res=(560, 120), emit=0)
    # open kitchen front at the left
    kc = node('kitchen', rt, (-3.2, .2, 0))
    st = mat('GB_Steel', 0xc0c4c8, .85, .3)
    uv_box(box('k_counter', (1.4, 3.6, .75), (0, 0, .375), mat('GB_KBase', 0x9a9a94, .2, .5, tex='tile_white_col.jpg'), kc), 1.0)
    box('k_top', (1.45, 3.65, .04), (0, 0, .77), st, kc)
    pots = []; puffs = []
    for k, y in enumerate((-1.1, 0, 1.1)):
        cyl(f'burner{k}', .32, .15, (0, y, .79), M_blackmatte(), kc, 20)
        lathe(f'cauldron{k}', [(.05, 0), (.36, .06), (.44, .22), (.46, .42), (.5, .44), (.5, .47), (.44, .47)], (0, y, .94), mat('GB_Iron', 0x2a2624, .7, .45, ntex='concrete_nrm.jpg', nstr=.5), kc, 32, close_top=False)
        for a in range(4): stick(f'cauldron{k}_ear{a}', (.46 * math.cos(a * PI / 2 + .78), y + .46 * math.sin(a * PI / 2 + .78), 1.3), (.56 * math.cos(a * PI / 2 + .78), y + .56 * math.sin(a * PI / 2 + .78), 1.3), .025, mat('GB_Iron', 0x2a2624, .7, .45), kc, 6)
        br = node(f'broth{k}', kc, (0, y, 1.33))
        cyl(f'broth{k}_s', .43, .01, (0, 0, 0), mat('GB_Broth', 0xe8dcc4, 0, .2, coat=.8), br, 32)
        pots.append(br)
        for q in range(3):
            p = sphere(f'steam_k{k}_{q}', .08, (0, y, 1.45), mat('GB_Steam2', 0xffffff, 0, .9, alpha=.08), rt, 10, 6)
            p.scale = OFF; puffs.append((p, (-3.2, .2 + y, 1.45), k * .45 + q * 1.3))
    lathe('serve_bowl', [(.06, 0), (.1, .01), (.12, .07), (.12, .1), (.11, .1)], (.5, .4, .79), mat('GB_Ttuk', 0x2a1a14, 0, .4, coat=.6, ntex='concrete_nrm.jpg', nstr=.6), kc, 24, close_top=False)
    lad = node('ladle', kc, (.1, 0, 1.6))
    stick('ladle_h', (0, 0, 0), (.25, .25, .55), .012, st, lad, 6)
    sphere('ladle_cup', .07, (0, 0, -.02), st, lad, 12, 8, scale=(1, 1, .55))
    # stacked bowls
    bowl_m = mat('GB_Ttuk', 0x2a1a14, 0, .4, coat=.6, ntex='concrete_nrm.jpg', nstr=.6)
    for q in range(3):
        for z in range(4): lathe(f'stack{q}_{z}', [(.05, 0), (.08, .01), (.1, .06), (.1, .09), (.09, .09)], (-3.4, 1.85 + q * .22, .79 + z * .07), bowl_m, rt, 20, close_top=False)
    # tables
    tbm = mat('GB_Table', 0xb07a48, 0, .45, tex='wood_oak_col.jpg', coat=.4)
    bubbles = []
    for ti, (x, y) in enumerate(((-1.2, -1.6), (.9, -1.6), (2.9, -1.6), (-1.2, .5), (.9, .5), (2.9, .5))):
        box(f't{ti}_top', (1.3, .75, .04), (x, y, .72), tbm, rt)
        stick(f't{ti}_leg', (x, y, 0), (x, y, .7), .05, M_blackmatte(), rt, 8)
        box(f't{ti}_foot', (.5, .5, .03), (x, y, .015), M_blackmatte(), rt)
        for sx in (-1, 1):
            for sy in (-1, 1): cyl(f't{ti}_stool{sx}{sy}', .16, .45, (x + sx * .35, y + sy * .62, 0), mat('GB_Stool', 0xc83a2a, 0, .5), rt, 14)
        rbox(f't{ti}_drawer', (.4, .14, .06), (x, y + .3, .77), M_satin(), rt, .01)
        rbox(f't{ti}_tissue', (.16, .1, .1), (x + .5, y + .27, .79), mat('GB_Tissue', 0xf0e8d8, 0, .7), rt, .01)
        cyl(f't{ti}_water', .05, .22, (x - .5, y + .27, .74), mat('GB_WaterBottle', 0xb8d8e8, 0, .1, alpha=.5), rt, 12)
        if ti in (0, 1, 3, 4):
            for sy in (-1, 1):
                bx, by = x + rr.uniform(-.25, .25), y + sy * .17
                lathe(f't{ti}_bowl{sy}', [(.06, 0), (.1, .01), (.12, .07), (.12, .1), (.11, .1)], (bx, by, .74), bowl_m, rt, 24, close_top=False)
                b = node(f't{ti}_soup{sy}', rt, (bx, by, .83))
                cyl(f't{ti}_soup{sy}_s', .105, .008, (0, 0, 0), mat('GB_Soup', 0xd8c4a0, 0, .2, coat=.8), b, 24)
                for q in range(5): sphere(f't{ti}_soup{sy}_m{q}', .02, (rr.uniform(-.06, .06), rr.uniform(-.06, .06), .006), mat('GB_Meat', 0x8a5a3a, 0, .5), b, 6, 4, scale=(1.4, 1, .5))
                sphere(f't{ti}_soup{sy}_g', .008, (.03, .03, .01), mat('GB_Scallion', 0x4a9a3a, 0, .5), b, 4, 3)
                bubbles.append(b)
                p = sphere(f't{ti}_st{sy}', .035, (bx, by, .9), mat('GB_Steam2', 0xffffff, 0, .9, alpha=.08), rt, 8, 6)
                p.scale = OFF; puffs.append((p, (bx, by, .9), rr.uniform(0, 2.5)))
            for q, col in enumerate((0xc83a22, 0xd85a2a, 0x3a7a2a)):
                cyl(f't{ti}_side{q}', .06, .02, (x - .4 + q * .15, y - .05, .74), mat('GB_Dish', 0xf4f0ea, 0, .3), rt, 16)
                for c in range(5): sphere(f't{ti}_side{q}_{c}', .018, (x - .4 + q * .15 + rr.uniform(-.03, .03), y - .05 + rr.uniform(-.03, .03), .765), mat(f'GB_Side{q}', col, 0, .4, coat=.5), rt, 6, 4)
            box(f't{ti}_spoons', (.18, .03, .005), (x + .1, y - .25, .745), M_chrome(), rt)
    plane_uv('menu', 1.8, 1.0, (.9, Y1 - .09, 1.75), mat('GB_Menu', 0xffffff, 0, .6, tex=_tex('gb_menu.jpg', (720, 520), menu_fn)), rt)
    box('menu_frame', (1.9, .015, 1.1), (.9, Y1 - .075, 1.75), M_walnut(), rt)
    rbox('water_cooler', (.34, .34, 1.1), (X1 - .35, 2.5, .55), mat('GB_WC', 0xe8e8e4, 0, .3), rt, .03)
    box('tv_bez', (1.0, .06, .6), (X1 - .07, -.5, 2.05), M_blackgloss(), rt, rot=(0, 0, PI / 2))
    box('tv_scr', (.92, .005, .52), (X1 - .102, -.5, 2.05), glow('GB_TV', 0x5a8ac8, 1.5), rt, rot=(0, 0, PI / 2))
    lights = node('lights', rt)
    for x in (-1.2, .9, 2.9):
        for y in (-1.6, .5):
            stick(f'pd{x}{y}', (x, y, H), (x, y, 2.1), .004, M_blackmatte(), lights, 4)
            lathe(f'shade{x}{y}', [(.02, 0), (.18, -.15), (.2, -.17)], (x, y, 2.1), mat('GB_Shade', 0x2a2a2a, .5, .4), lights, 20, close_top=False, close_bot=False)
            sphere(f'bulb{x}{y}', .05, (x, y, 1.97), glow('GB_Bulb', 0xffd8a0, 30), lights, 10, 6)
    for x in (-2.0, 1.9):
        for y in (-1.2, 1.3): box(f'panel{x}{y}', (1.2, .3, .03), (x, y, H - .03), glow('GB_Panel', 0xfff4e0, 12), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for p, (x, y, z), t0 in puffs:
        t0 = t0 % (D_ - 1.4); big = 2.6 if z > 1.2 else 1.8
        ks = [(0, OFF)] + ([(t0 - .01, OFF)] if t0 > .01 else []) + [(t0, (1, 1, 1)), (t0 + 1.3, (big, big, big)), (t0 + 1.32, OFF2)]
        if t0 + 1.32 < D_: ks.append((D_, OFF2))
        clip(p, 'steam', 'scale', ks)
        clip(p, 'steam', 'location', [(0, (x, y, z)), (t0, (x, y, z)), (t0 + 1.3, (x + .05, y, z + (.7 if z > 1.2 else .35))), (D_, (x + .05, y, z + (.7 if z > 1.2 else .35)))])
    clip(lad, 'ladle', 'location', [(0, (.1, 0, 1.6)), (.6, (0, 0, 1.36)), (1.2, (.05, 0, 1.6)), (1.9, (.5, .4, 1.1)), (2.6, (.5, .4, 1.1)), (3.3, (.1, 0, 1.6)), (D_, (.1, 0, 1.6))])
    clip(lad, 'ladle', 'rotation_euler', [(0, (0, 0, 0)), (1.9, (0, 0, 0)), (2.3, (0, 1.2, 0)), (2.6, (0, 1.2, 0)), (3.0, (0, 0, 0)), (D_, (0, 0, 0))])
    for k, b in enumerate(pots + bubbles):
        clip(b, 'bubble', 'scale', [(t, (1 + .03 * math.sin(t * 9 + k), 1 + .03 * math.sin(t * 9 + k), 1 + 2 * abs(math.sin(t * 7 + k)))) for t in [i / 10 for i in range(41)]])
    return rt

def score_fn(a, b):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 250, 250))
        for k, (v, c) in enumerate(((a, (210, 30, 30)), (b, (30, 60, 200)))):
            x0 = k * W / 2 + 10; d.rectangle([x0, 10, x0 + W / 2 - 20, H_ - 10], fill=c); d.line([(x0, H_ / 2), (x0 + W / 2 - 20, H_ / 2)], fill=(20, 20, 20), width=3)
            d.text((x0 + (W / 2 - 20) / 2, H_ / 2), str(v), font=ImageFont.truetype(FK, 150), fill=(255, 255, 255), anchor='mm')
    return fn

def table_tt(name, parent, loc, rz=0):
    g = node(name, parent, loc, (0, 0, rz))
    top = mat('PP_Top', 0x1a4a9a, 0, .35, coat=.3)
    box(f'{name}_top', (2.74, 1.525, .03), (0, 0, .745), top, g)
    for q, (sz, lc) in enumerate((((2.74, .02, .003), (0, .752, .762)), ((2.74, .02, .003), (0, -.752, .762)), ((.02, 1.525, .003), (1.36, 0, .762)), ((.02, 1.525, .003), (-1.36, 0, .762)), ((2.74, .003, .003), (0, 0, .762)))):
        box(f'{name}_line{q}', sz, lc, mat('PP_White', 0xf8f8f8, 0, .4), g)
    box(f'{name}_net', (.005, 1.7, .15), (0, 0, .84), mat('PP_Net', 0x1a1a1a, 0, .6, alpha=.55), g)
    box(f'{name}_netband', (.008, 1.7, .015), (0, 0, .915), mat('PP_White', 0xf8f8f8, 0, .4), g)
    for sy in (-1, 1): stick(f'{name}_netpost{sy}', (0, sy * .85, .76), (0, sy * .85, .92), .012, M_satin(), g, 6)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'{name}_leg{sx}{sy}', (sx * 1.1, sy * .62, 0), (sx * 1.1, sy * .62, .73), .025, M_blackmatte(), g, 6)
        sphere(f'{name}_wheel{sx}', .04, (sx * 1.1, 0, .04), M_blackmatte(), g, 8, 6)
    return g

def paddle(name, parent, loc, rot, col):
    g = node(name, parent, loc, rot)
    cyl(f'{name}_blade', .078, .008, (0, 0, 0), mat(f'PP_Rubber{col:06x}', col, 0, .5), g, 24, rot=(PI / 2, 0, 0))
    box(f'{name}_handle', (.03, .025, .1), (0, -.004, -.12), mat('PP_Handle', 0xc89a6a, 0, .6, tex='wood_pine_col.jpg'), g)
    return g

def pingpong(rt):
    X0, X1, Y0, Y1, H = -6, 6, -4, 4, 3.6
    rr = random.Random(1761)
    uv_box(box('floor', (12, 8, .04), (0, 0, -.02), mat('PP_Floor', 0xb02a2a, 0, .5, ntex='fabric_gray_nrm.jpg', nstr=.4), rt), 2.0)
    box('ceiling', (12, 8, .04), (0, 0, H + .02), mat('PP_Ceil', 0x2a2e34, .2, .7), rt)
    wm = mat('PP_Wall', 0x2a4a7a, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(.5, 1.5, 0, 2.2)]), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.14)
    tables = []
    for k, (x, y) in enumerate(((-3, 1.8), (3, 1.8), (-3, -1.8), (3, -1.8))):
        tables.append(table_tt(f'table{k}', rt, (x, y, 0)))
    for k in range(6):
        x = -5.4 + k * 2.16
        box(f'div{k}', (2.0, .02, .7), (x, 0, .35), mat('PP_Div', 0x1a3a6a, 0, .6, ntex='fabric_gray_nrm.jpg'), rt)
        sign(f'div{k}_txt', ['KURO 탁구클럽'], 1.4, .2, (x, -.02, .45), (26, 58, 106), (255, 255, 255), rt, res=(700, 100), emit=0)
    # rally on table 0: ball + 2 paddles
    ball = node('ball', rt, (-4.2, 1.8, 1.0))
    sphere('ball_s', .02, (0, 0, 0), mat('PP_Ball', 0xfaf8f0, 0, .4), ball, 12, 8)
    pa = paddle('paddle_a', rt, (-4.55, 1.75, 1.0), (0, 0, -PI / 2), 0xc81a1a)
    pb = paddle('paddle_b', rt, (-1.45, 1.85, 1.0), (0, 0, PI / 2), 0x1a1a1a)
    for k in range(3): paddle(f'paddle_rest{k}', rt, (2.2 + k * .25, 1.2, .77), (PI / 2, 0, rr.uniform(-.4, .4)), (0xc81a1a, 0x1a1a1a)[k % 2])
    for q in range(8): sphere(f'floor_ball{q}', .02, (rr.uniform(-5, 5), rr.uniform(-3.5, 3.5), .02), mat('PP_BallO', 0xf08020, 0, .4), rt, 8, 6)
    # scoreboard on table 1 end
    sb = node('scoreboard', rt, (4.15, 1.2, .76))
    box('sb_stand', (.5, .2, .03), (0, 0, .015), M_blackmatte(), sb)
    scores = []
    for k, (a, b) in enumerate(((7, 9), (8, 9))):
        scores.append(plane_uv(f'sb_face{k}', .48, .26, (0, -.06, .18), mat(f'PP_Score{k}', 0xffffff, 0, .5, tex=_tex(f'pp_score{k}.jpg', (480, 260), score_fn(a, b))), sb, rot=(-.2, 0, 0)))
    # ball robot behind table 3
    rb = node('robot', rt, (4.2, -1.8, .76))
    lathe('rb_hopper', [(.05, 0), (.15, .2), (.17, .3)], (0, 0, .08), mat('PP_Hopper', 0xe8eef4, 0, .1, alpha=.5), rb, 24, close_top=False)
    for q in range(20): sphere(f'rb_ball{q}', .02, (rr.uniform(-.09, .09), rr.uniform(-.09, .09), .15 + rr.uniform(0, .15)), mat('PP_BallO', 0xf08020, 0, .4), rb, 8, 6)
    cyl('rb_head', .06, .2, (0, 0, -.02), mat('PP_Robot', 0x2a2a2e, .3, .5), rb, 16)
    cyl('rb_nozzle', .03, .15, (-.05, 0, .02), M_blackmatte(), rb, 12, rot=(0, -PI / 2, 0))
    shots = []
    for q in range(3):
        b = node(f'shot{q}', rt, (4.1, -1.8, .78)); sphere(f'shot{q}_s', .02, (0, 0, 0), mat('PP_BallO', 0xf08020, 0, .4), b, 10, 6)
        b.scale = OFF; shots.append(b)
    # benches, rack, lockers, banners
    for k in range(2):
        box(f'bench{k}', (2.0, .4, .05), (-3 + k * 6, Y1 - .4, .45), M_walnut(), rt)
        for sx in (-1, 1): box(f'bench{k}_leg{sx}', (.05, .35, .45), (-3 + k * 6 + sx * .9, Y1 - .4, .225), M_blackmatte(), rt)
    box('rack', (1.2, .1, .9), (X0 + .08, -2.2, 1.5), M_walnut(), rt, rot=(0, 0, PI / 2))
    for q in range(6): paddle(f'rack_p{q}', rt, (X0 + .15, -2.6 + q * .17, 1.55), (0, 0, PI / 2), (0xc81a1a, 0x1a1a1a)[q % 2])
    for q in range(5):
        box(f'locker{q}', (.45, .5, 1.8), (X0 + .3, 1.2 + q * .47, .9), mat('PP_Locker', 0x8a9aa8, .5, .4), rt)
        box(f'locker{q}_v', (.005, .3, .05), (X0 + .55, 1.2 + q * .47, 1.6), M_blackmatte(), rt)
    sign('banner1', ['KURO 탁구클럽', '회원 모집 · 초보 레슨'], 4.0, .8, (0, Y1 - .08, 2.8), (240, 240, 240), (26, 58, 106), rt, res=(1600, 320), emit=0)
    sign('banner2', ['구립 탁구 대회 준비반'], 3.0, .5, (0, Y0 + .08, 2.8), (240, 200, 40), (30, 30, 30), rt, rot=(0, 0, PI), res=(1200, 200), emit=0)
    lights = node('lights', rt)
    for x in (-3, 3):
        for y in (-2.4, -1.2, 1.2, 2.4): box(f'hl{x}{y}', (1.6, .2, .04), (x, y, H - .3), glow('PP_Lamp', 0xf8fcff, 22), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    # rally: 4 crossings in 4 s, bounce on the far half each time
    kx = []
    xa, xb = -4.45, -1.55
    for c in range(4):
        x0_, x1_ = (xa, xb) if c % 2 == 0 else (xb, xa)
        for i in range(11):
            u = i / 10; x = x0_ + (x1_ - x0_) * u
            if u < .7: z = 1.0 + .15 * math.sin(u / .7 * PI) - .235 * (u / .7)
            else: v = (u - .7) / .3; z = .765 + .235 * math.sin(v * PI / 2)
            kx.append((c + u, (x, 1.8 + .05 * math.sin(c * 2 + u), z)))
    clean = []
    for t, v in kx:
        if not clean or t > clean[-1][0] + 1e-4: clean.append((t, v))
    clip(ball, 'rally', 'location', clean, linear=True)
    for p, xs, sgn_ in ((pa, -4.55, -1), (pb, -1.45, 1)):
        ks = []
        for c in range(5):
            hit = (c % 2 == 0) if sgn_ < 0 else (c % 2 == 1)
            ks.append((c, (0, sgn_ * (.0 if not hit else .5), PI / 2 * (-1 if sgn_ < 0 else 1))))
        clip(p, 'rally', 'rotation_euler', [(t, (v[0], v[1], v[2])) for t, v in ks])
    clip(scores[0], 'score', 'scale', [(0, (1, 1, 1)), (1.5, (1, 1, 1)), (1.55, OFF), (D_, OFF2)])
    scores[1].scale = OFF
    clip(scores[1], 'score', 'scale', [(0, OFF), (1.5, OFF), (1.55, (1, 1, 1)), (D_, (1, 1, 1))])
    for q, b in enumerate(shots):
        t0 = .3 + q * 1.2; ks_s = [(0, OFF), (t0 - .01, OFF), (t0, (1, 1, 1)), (t0 + 1.0, (1, 1, 1)), (t0 + 1.02, OFF2)]
        if t0 + 1.02 < D_: ks_s.append((D_, OFF2))
        clip(b, 'robot', 'scale', ks_s)
        clip(b, 'robot', 'location', [(0, (4.1, -1.8, .78)), (t0, (4.1, -1.8, .78)), (t0 + .5, (3.2, -1.8 + (q - 1) * .3, .766)), (t0 + 1.0, (1.4, -1.8 + (q - 1) * .5, .95)), (D_, (1.4, -1.8 + (q - 1) * .5, .95))])
    return rt

for f in (gukbap, pingpong): f.keep_origin = True
ASSETS = {'ka_set_gukbap': gukbap, 'ka_set_pingpong': pingpong}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
