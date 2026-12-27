"""Sets: a neighbourhood Chinese restaurant, and an autumn mountain trail.
ka_set_china_rest: KURO반점 (12 x 9 m): a red-and-gold dining hall with round tables and lazy susans, a long table for
  a family meal, jajangmyeon and jjamppong bowls, tangsuyuk plates, a menu wall, red lanterns, a kitchen pass with a
  wok flame behind, a counter with a fortune cat, and a delivery scooter with a box at the door.  Clips:
  'illuminate', 'wok' (the wok flame flares), 'susan' (a lazy susan turns), 'cat' (the fortune cat waves),
  'lanterns' (the lanterns sway).
ka_set_maple_trail: KURO산 단풍 등산로 (30 x 20 m): a winding dirt trail with timber steps and rope rails, maple and
  ginkgo trees in red and yellow, a trail sign post, a rest bench, a rock cairn, a small stream with a wooden bridge
  and falling leaves.  Clips: 'illuminate', 'leaves' (leaves fall and drift), 'sway' (the trees sway), 'stream'
  (the stream flows).
All names fictional.  run: python3 a_set_chinarest_mapletrail.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign as _sign, glow, tile_tex, FK
from PIL import ImageFont

PI = math.pi
OFF = (.001, .001, .001)

def sign(name, lines, w, h, loc, bg, fg, *a, **k):
    c = lambda v: ((v >> 16) & 255, (v >> 8) & 255, v & 255) if isinstance(v, int) else v
    return _sign(name, lines, w, h, loc, c(bg), c(fg), *a, **k)

def menu_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(140, 20, 20))
    f = ImageFont.truetype(FK, 46); fb = ImageFont.truetype(FK, 70)
    d.text((W / 2, 50), 'KURO반점 메뉴', fill=(250, 210, 90), font=fb, anchor='mm')
    items = [('짜장면', '7,000'), ('짬뽕', '8,000'), ('간짜장', '8,000'), ('볶음밥', '8,000'), ('탕수육', '18,000'), ('깐풍기', '22,000'), ('군만두', '6,000'), ('고추잡채', '20,000')]
    for i, (a, b) in enumerate(items):
        x = 40 + (i % 2) * (W / 2); y = 120 + (i // 2) * 70
        d.text((x, y), a, fill=(250, 240, 220), font=f); d.text((x + W / 2 - 90, y), b, fill=(250, 210, 90), font=f, anchor='ra')

def noodle_bowl(name, parent, loc, kind):
    g = node(name, parent, loc)
    lathe(f'{name}_b', [(.0, 0), (.06, 0), (.11, .07)], (0, 0, 0), mat('CHR_Bowl', 0xf4f4f0, 0, .25, coat=.6), g, 18, close_top=False)
    col = {'jja': 0x2a1a10, 'jjam': 0xc8301a, 'tang': 0xd8902a}[kind]
    cyl(f'{name}_f', .1, .01, (0, 0, .055), mat(f'CHR_Food{kind}', col, 0, .35, coat=.6), g, 18)
    if kind == 'jja':
        for k in range(4): box(f'{name}_cuc{k}', (.06, .006, .004), (.02 * k - .03, .01 * k, .066), mat('CHR_Cuc', 0x4a8a2a, 0, .5), g, rot=(0, 0, k))
    return g

def china_rest(rt):
    X0, X1, Y0, Y1, H = -6, 6, -4.5, 4.5, 3.0
    rr = random.Random(2261)
    uv_box(box('floor', (12, 9, .04), (0, 0, -.02), mat('CHR_Floor', 0xffffff, 0, .35, tex=_tex('chr_floor.jpg', (512, 512), tile_tex((180, 60, 50), (120, 40, 34), 4)), coat=.4), rt), 1.0)
    box('ceiling', (12, 9, .04), (0, 0, H + .02), mat('CHR_Ceil', 0xe8dcc0, 0, .9), rt)
    wm = mat('CHR_Wall', 0xf0e0c0, 0, .8)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), [(7.5, 10.5, .9, 1.8)]), ('w_e', (X1, Y0), (X1, Y1), []), ('w_w', (X0, Y0), (X0, Y1), []), ('w_s', (X0, Y0), (X1, Y0), [(1.0, 2.6, 0, 2.2), (4.0, 10.0, .9, 2.4)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    box('front_glass', (6, .03, 1.5), (1.0, Y0, 1.65), mat('CHR_Glass', 0xd8e8e8, 0, .05, alpha=.18), rt)
    sign('glass_letter', ['KURO반점 · 배달 환영'], 3.0, .4, (1.0, Y0 - .03, 2.2), (200, 30, 30), (255, 230, 120), rt, fs=70, emit=.8, res=(900, 120))
    box('wainscot', (12, .05, 1.0), (0, Y1 - .1, .5), mat('CHR_Red', 0x9a1a1a, 0, .5, coat=.5), rt)
    for k in range(6): box(f'trim{k}', (.08, .06, 1.9), (-5.5 + k * 2.2, Y1 - .1, 1.95), mat('CHR_Gold', 0xd8a840, .8, .3), rt)
    plane_uv('menuwall', 3.6, 2.0, (-3.4, Y1 - .09, 1.9), mat('CHR_Menu', 0xffffff, 0, .5, tex=_tex('chr_menu.jpg', (900, 500), menu_fn), emit=0xffffff, emit_tex=True, emit_s=.5), rt)
    # kitchen pass
    box('pass', (3.0, .05, .9), (3.0, Y1 + .02, 1.35), mat('CHR_PassVoid', 0x2a1a10, 0, .6, emit=0xffa050, emit_s=.4), rt)
    box('pass_shelf', (3.0, .5, .05), (3.0, Y1 - .2, .9), M_satin(), rt)
    wok = node('wokflame', rt, (3.0, Y1 + .9, 1.0))
    for k in range(12): sphere(f'wf{k}', .05, (rr.uniform(-.25, .25), rr.uniform(-.2, .2), rr.uniform(0, .3)), glow(f'CHR_Flame{k % 3}', (0xff8a20, 0xffc040, 0xff5010)[k % 3], 6), wok, 6, 4)
    lathe('wok_pan', [(.0, 0), (.35, .12)], (3.0, Y1 + .9, .95), mat('CHR_Wok', 0x2a2a2a, .7, .3, double=True), rt, 18, close_top=False)
    box('kitchen_back', (3.5, .1, 2.6), (3.0, Y1 + 1.8, 1.3), M_satin(), rt)
    for k in range(3): noodle_bowl(f'pass_bowl{k}', rt, (2.2 + k * .8, Y1 - .2, .93), ('jja', 'jjam', 'tang')[k])
    # round tables
    susan = None
    for k, (x, y) in enumerate(((-3.6, -1.6), (0, -1.6), (-3.6, 1.6), (0, 1.2))):
        tb = node(f'rtable{k}', rt, (x, y, 0))
        cyl(f'rt{k}_top', .75, .04, (0, 0, .74), mat('CHR_Cloth', 0xf4f0e8, 0, .8), tb, 32)
        lathe(f'rt{k}_cloth', [(.75, .74), (.8, .45)], (0, 0, 0), mat('CHR_Cloth', 0xf4f0e8, 0, .8, double=True), tb, 32, close_top=False, close_bot=False)
        stick(f'rt{k}_leg', (0, 0, 0), (0, 0, .74), .06, M_blackmatte(), tb, 10)
        sg = node(f'rt{k}_susan', tb, (0, 0, .78))
        cyl(f'rt{k}_glass', .45, .02, (0, 0, 0), mat('CHR_Susan', 0xd8e8e8, 0, .05, alpha=.4), sg, 32)
        noodle_bowl(f'rt{k}_b0', sg, (.2, 0, .02), 'tang')
        for j in range(3): lathe(f'rt{k}_sauce{j}', [(.0, 0), (.025, 0), (.03, .03)], (-.15 + j * .08, .2, .02), mat('CHR_Sauce', 0x3a1a0a, 0, .3), sg, 10, close_top=False)
        if k == 0: susan = sg
        for j in range(5):
            a = j * 2 * PI / 5
            ch = node(f'rt{k}_ch{j}', tb, (1.0 * math.cos(a), 1.0 * math.sin(a), 0), (0, 0, a + PI / 2))
            rbox(f'rt{k}_cs{j}', (.42, .42, .05), (0, 0, .45), mat('CHR_Red', 0x9a1a1a, 0, .5, coat=.5), ch, .02)
            box(f'rt{k}_cb{j}', (.42, .05, .45), (0, -.2, .72), M_walnut(), ch)
            for sx in (-1, 1):
                for sy in (-1, 1): stick(f'rt{k}_cl{j}{sx}{sy}', (sx * .18, sy * .18, 0), (sx * .18, sy * .18, .44), .015, M_walnut(), ch, 6)
            noodle_bowl(f'rt{k}_nb{j}', tb, (.5 * math.cos(a), .5 * math.sin(a), .76), ('jja', 'jjam')[j % 2])
            stick(f'rt{k}_chop{j}', (.6 * math.cos(a) + .05, .6 * math.sin(a), .77), (.6 * math.cos(a) - .05, .6 * math.sin(a) + .2, .77), .004, M_chrome(), tb, 3)
    lt = node('longtable', rt, (3.4, -1.2, 0))
    rbox('lt_top', (1.0, 3.2, .05), (0, 0, .74), M_walnut(), lt, .01)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'lt_leg{sx}{sy}', (.05, .05, .72), (sx * .42, sy * 1.5, .36), M_walnut(), lt)
        for j in range(4):
            ch = node(f'lt_ch{sx}{j}', lt, (sx * .8, -1.2 + j * .8, 0), (0, 0, sx * PI / 2))
            rbox(f'lt_cs{sx}{j}', (.42, .42, .05), (0, 0, .45), mat('CHR_Red', 0x9a1a1a, 0, .5, coat=.5), ch, .02)
            box(f'lt_cb{sx}{j}', (.42, .05, .45), (0, -.2, .72), M_walnut(), ch)
            noodle_bowl(f'lt_nb{sx}{j}', lt, (sx * .25, -1.2 + j * .8, .76), ('jja', 'jjam')[(j + (sx > 0)) % 2])
    # counter + cat
    ct = node('counter', rt, (-4.8, -3.3, 0))
    box('ct_b', (1.6, .6, 1.05), (0, 0, .52), mat('CHR_Red', 0x9a1a1a, 0, .5, coat=.5), ct)
    box('ct_top', (1.7, .7, .05), (0, 0, 1.07), M_walnut(), ct)
    box('ct_pos', (.35, .3, .2), (.4, 0, 1.2), M_blackgloss(), ct)
    cat = node('cat', ct, (-.4, 0, 1.1))
    sphere('cat_body', .1, (0, 0, .1), mat('CHR_CatW', 0xf8f4ec, 0, .3, coat=.6), cat, 12, 10, scale=(1, .9, 1.1))
    sphere('cat_head', .08, (0, 0, .25), mat('CHR_CatW', 0xf8f4ec, 0, .3, coat=.6), cat, 12, 10)
    for sx in (-1, 1): lathe(f'cat_ear{sx}', [(.0, 0), (.025, 0), (.0, .04)], (sx * .05, 0, .31), mat('CHR_CatW', 0xf8f4ec, 0, .3), cat, 6)
    sphere('cat_coin', .05, (0, -.08, .1), mat('CHR_Gold', 0xd8a840, .8, .3), cat, 10, 8, scale=(1, .3, 1))
    paw = node('cat_paw', cat, (.08, 0, .22))
    sphere('cat_paw_s', .03, (0, 0, .06), mat('CHR_CatW', 0xf8f4ec, 0, .3), paw, 8, 6, scale=(1, 1, 1.6))
    # scooter
    sc = node('scooter', rt, (4.6, -5.6, 0), (0, 0, PI / 2))
    rbox('sc_body', (.5, 1.4, .5), (0, 0, .5), mat('CHR_Scooter', 0xd82a2a, .3, .3, coat=.6), sc, .15)
    for sy in (-1, 1): torus(f'sc_wh{sy}', .2, .06, (0, sy * .55, .25), M_blackmatte(), sc, 18, 6, rot=(0, PI / 2, 0))
    stick('sc_fork', (0, -.6, .35), (0, -.5, 1.0), .03, M_satin(), sc, 6)
    stick('sc_bar', (-.3, -.5, 1.0), (.3, -.5, 1.0), .02, M_blackmatte(), sc, 6)
    box('sc_box', (.5, .5, .5), (0, .45, 1.0), mat('CHR_Box', 0xd82a2a, .2, .4), sc)
    sign('sc_box_l', ['KURO반점'], .45, .2, (.26, .45, 1.05), (216, 42, 42), (255, 230, 120), sc, rot=(0, 0, PI / 2), fs=70, emit=.4, res=(300, 120))
    box('street', (20, 6, .04), (0, -7.6, -.03), mat('CHR_Asph', 0x2a2c30, 0, .7), rt)
    lanterns = []
    for k in range(6):
        lg = node(f'lantern{k}', rt, (-4.5 + k * 1.8, 0, H))
        stick(f'ln{k}_c', (0, 0, 0), (0, 0, -.4), .004, M_blackmatte(), lg, 3)
        sphere(f'ln{k}_b', .22, (0, 0, -.65), glow('CHR_Lantern', 0xff3a2a, 5), lg, 14, 10, scale=(1, 1, 1.2))
        for sz in (-.38, -.92): cyl(f'ln{k}_cap{sz}', .1, .05, (0, 0, sz - .025), mat('CHR_Gold', 0xd8a840, .8, .3), lg, 12)
        stick(f'ln{k}_tassel', (0, 0, -.95), (0, 0, -1.2), .02, mat('CHR_Tassel', 0xd8a840, 0, .7), lg, 4)
        lanterns.append(lg)
    lights = node('lights', rt)
    for k in range(4): box(f'dl{k}', (.5, .5, .03), (-4 + k * 2.7, 0, H - .03), glow('CHR_DL', 0xffe8c8, 10), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(wok, 'wok', 'scale', [(t / 10, (1, 1, 1 + (2.2 if t % 15 < 3 else .3 * math.sin(t)))) for t in range(61)])
    clip(susan, 'susan', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (3.0, (0, 0, 1.8)), (D_, (0, 0, 1.8))])
    clip(paw, 'cat', 'rotation_euler', [(t / 10, (0, .5 * math.sin(t / 10 * 5), 0)) for t in range(61)])
    for i, lg in enumerate(lanterns): clip(lg, 'lanterns', 'rotation_euler', [(t / 10, (.06 * math.sin(t / 10 * 1.3 + i), .04 * math.sin(t / 10 * 1.7 + i), 0)) for t in range(61)])
    return rt

def dirt_fn(im, d):
    W, H_ = im.size; rr = random.Random(2262); d.rectangle([0, 0, W, H_], fill=(120, 96, 70))
    for k in range(2500):
        x = rr.randint(0, W); y = rr.randint(0, H_); r = rr.randint(1, 4)
        v = rr.randint(80, 150); d.ellipse([x - r, y - r, x + r, y + r], fill=(v, int(v * .8), int(v * .58)))
    for k in range(300):
        x = rr.randint(0, W); y = rr.randint(0, H_)
        d.ellipse([x - 5, y - 3, x + 5, y + 3], fill=rr.choice([(200, 60, 30), (220, 160, 40), (150, 50, 30)]))

def maple_trail(rt):
    rr = random.Random(2263)
    uv_box(box('ground', (40, 30, .1), (0, 0, -.05), mat('MPT_Dirt', 0xffffff, 0, .9, tex=_tex('mpt_dirt.jpg', (512, 512), dirt_fn)), rt), 3.0)
    for k in range(9): rbox(f'hill{k}', (rr.uniform(6, 10), rr.uniform(5, 8), rr.uniform(2, 5)), (-18 + k * 4.5, 13 + rr.uniform(-1, 2), 0), mat('MPT_Hill', 0x5a4a2a, 0, .9), rt, 1.5)
    # trail with steps
    pts = [(-14, -9), (-9, -6), (-5, -3.5), (-1, -1), (3, 2), (7, 4), (12, 6)]
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        L = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0)
        box(f'path{i}', (L + .4, 1.6, .03), ((x0 + x1) / 2, (y0 + y1) / 2, .005 + i * .004), mat('MPT_Path', 0x8a6a48, 0, .9), rt, rot=(0, 0, a))
        n = int(L / .8)
        for j in range(n):
            u = (j + .5) / n; x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u
            box(f'step{i}_{j}', (.12, 1.4, .1), (x, y, .05), M_walnut(), rt, rot=(0, 0, a + PI / 2 - PI / 2))
        for sd in (-1, 1):
            ox = -math.sin(a) * .9 * sd; oy = math.cos(a) * .9 * sd
            for j in range(n + 1):
                u = j / n; stick(f'rp{i}_{sd}_{j}', (x0 + (x1 - x0) * u + ox, y0 + (y1 - y0) * u + oy, 0), (x0 + (x1 - x0) * u + ox, y0 + (y1 - y0) * u + oy, .8), .04, M_walnut(), rt, 6)
            stick(f'rope{i}_{sd}', (x0 + ox, y0 + oy, .75), (x1 + ox, y1 + oy, .75), .015, mat('MPT_Rope', 0xc8a868, 0, .8), rt, 4)
    trees = []
    for k in range(22):
        while True:
            x = rr.uniform(-17, 17); y = rr.uniform(-12, 11)
            if min(math.hypot(x - px, y - py) for px, py in pts) > 2.2: break
        tr = node(f'tree{k}', rt, (x, y, 0))
        h = rr.uniform(3.5, 6)
        stick(f'tr{k}_trunk', (0, 0, 0), (rr.uniform(-.3, .3), rr.uniform(-.3, .3), h * .6), .12 + h * .02, mat('MPT_Bark', 0x3a2a1e, 0, .9), tr, 8)
        cr = node(f'tr{k}_crown', tr, (0, 0, h * .6))
        cols = ((0xd83a1a, 0xe8601a, 0xb82a1a), (0xf0b020, 0xe8c040, 0xd89a10), (0xe87a2a, 0xd8501a, 0xf0a030))[k % 3]
        for j in range(26):
            a = rr.uniform(0, 2 * PI); r = rr.uniform(0, 1.6)
            sphere(f'tr{k}_l{j}', rr.uniform(.35, .6), (r * math.cos(a), r * math.sin(a), rr.uniform(-.4, 1.4)), mat(f'MPT_Leaf{cols[j % 3]:06x}', cols[j % 3], 0, .7), cr, 8, 6)
        trees.append(cr)
    sp = node('signpost', rt, (-4.2, -1.8, 0))
    stick('sp_post', (0, 0, 0), (0, 0, 2.0), .07, M_walnut(), sp, 8)
    for k, (t, rz) in enumerate((('정상 1.2km →', .6), ('← 주차장 0.8km', -2.5), ('KURO 약수터 0.3km', 2.0))):
        sign(f'sp_arm{k}', [t], .9, .2, (.45 * math.cos(rz), .45 * math.sin(rz), 1.8 - k * .28), (110, 80, 50), (250, 240, 220), sp, rot=(0, 0, rz), fs=60, emit=.15, res=(500, 110))
    bn = node('bench', rt, (1.8, -2.6, 0), (0, 0, math.atan2(3, 4)))
    for j in range(3): box(f'bn_s{j}', (1.6, .12, .05), (0, -.15 + j * .14, .45), M_walnut(), bn)
    for sx in (-1, 1): box(f'bn_leg{sx}', (.08, .45, .45), (sx * .7, 0, .22), M_walnut(), bn)
    for k in range(6): sphere(f'cairn{k}', .25 - k * .03, (8.5, 3.0, .15 + k * .3), mat('MPT_Stone', 0x8a8680, 0, .8), rt, 10, 8, scale=(1.2, 1, .7))
    water = node('stream', rt)
    plane_uv('stream_w', 3.0, 30, (5.0, 0, .02), mat('MPT_Water', 0x5a8a9a, .2, .03, alpha=.7, coat=1, tex=_tex('mpt_water.jpg', (128, 512), lambda im, d: [d.rectangle([0, 0, 128, 512], fill=(90, 138, 154))] + [d.line([(random.Random(i).randint(0, 128), y), (random.Random(i).randint(0, 128) + 20, y)], fill=(150, 190, 200), width=2) for i, y in enumerate(range(0, 512, 9))])), water, rot=(-PI / 2, 0, 0))
    for k in range(16): sphere(f'stone{k}', rr.uniform(.15, .35), (5.0 + rr.choice((-1, 1)) * rr.uniform(1.3, 1.8), rr.uniform(-12, 12), .05), mat('MPT_Stone', 0x8a8680, 0, .8), rt, 8, 6, scale=(1.2, 1, .6))
    br = node('bridge', rt, (5.0, 2.8, 0), (0, 0, math.atan2(2, 4) - PI / 2 + PI / 2))
    for k in range(10): box(f'br_p{k}', (3.6, .25, .06), (0, -1.1 + k * .25, .35), M_walnut(), br, rot=(0, 0, 0))
    for sx in (-1, 1): stick(f'br_rail{sx}', (-1.8, sx * 1.2, .9), (1.8, sx * 1.2, .9), .04, M_walnut(), br, 6)
    leaves = node('falling', rt)
    for k in range(200):
        c = (0xd83a1a, 0xf0b020, 0xe87a2a)[k % 3]
        box(f'fl{k}', (.06, .05, .002), (rr.uniform(-12, 12), rr.uniform(-9, 9), rr.uniform(.5, 7)), mat(f'MPT_Leaf{c:06x}', c, 0, .7), leaves, rot=(rr.uniform(0, 3), rr.uniform(0, 3), 0))
    lights = node('lights', rt)
    sphere('sun_glow', 2.0, (20, 30, 25), glow('MPT_Sun', 0xfff0d0, 3), lights, 12, 8)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(leaves, 'leaves', 'location', [(t / 10, (.6 * math.sin(t / 10 * .8), .3 * t / 10, -.8 * t / 10)) for t in range(61)])
    clip(leaves, 'leaves', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, .1))], linear=True)
    for i, cr in enumerate(trees): clip(cr, 'sway', 'rotation_euler', [(t / 10, (.03 * math.sin(t / 10 * 1.2 + i), .03 * math.sin(t / 10 * 1.6 + i), 0)) for t in range(61)])
    clip(water, 'stream', 'location', [(0, (0, 0, 0)), (D_, (0, -1.5, 0))], linear=True)
    return rt

for f in (china_rest, maple_trail): f.keep_origin = True
ASSETS = {'ka_set_china_rest': china_rest, 'ka_set_maple_trail': maple_trail}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
