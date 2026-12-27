"""Sets: a baseball ballpark infield at night, and an airport premium lounge.
ka_set_ballpark: KURO 야구장 (60 x 60 m around the infield): a dirt infield with bases, a pitcher's mound and home
  plate, a grass outfield with foul lines, two dugouts with benches and rails, a backstop net, low stands with seat
  rows, a scoreboard with a line score, light towers, an outfield wall with ads and a batting circle.  Clips:
  'illuminate', 'pitch' (a ball is pitched and hit high), 'scoreboard' (the score changes), 'flags' (the outfield
  flags wave), 'flash' (camera flashes in the stands).
ka_set_airport_lounge: KURO항공 라운지 (16 x 10 m): a floor-to-ceiling window over the apron with a parked airliner,
  armchairs in pods, a long buffet counter with dishes, a bar with stools, a flight information screen, a
  reception desk with a logo wall, plants and pendant lights.  Clips: 'illuminate', 'plane' (the airliner taxis
  past), 'fids' (the flight board updates), 'steam' (steam rises from the buffet).
All names fictional.  run: python3 a_set_ballpark_lounge.py [name ...]"""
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

def field_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(52, 120, 52))
    for k in range(0, W, 64): d.rectangle([k, 0, k + 32, H_], fill=(60, 132, 58))
    # home plate at bottom centre (W/2, H_*0.92); diamond 27.4 m; image = 60 m
    s = W / 60
    hx, hy = W / 2, H_ - 8 * s
    def P(x, y): return (hx + x * s, hy - y * s)
    d.ellipse([P(-29, 29)[0], P(0, 58)[1], P(29, 29)[0], P(0, 0)[1] + 0], fill=(176, 120, 70))
    d.polygon([P(0, 4), P(15, 19.4), P(0, 34.8), P(-15, 19.4)], fill=(52, 120, 52))
    d.ellipse([P(-3, 21.5)[0], P(0, 21.5 + 3)[1], P(3, 21.5)[0], P(0, 21.5 - 3)[1]], fill=(176, 120, 70))
    d.ellipse([P(-4, 4)[0], P(0, 4)[1], P(4, 0)[0], P(0, -4)[1]], fill=(176, 120, 70))
    for a in (-1, 1): d.line([P(0, 0), P(a * 45, 45)], fill=(250, 250, 250), width=6)

def scoreboard_fn(runs):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(14, 30, 20))
        f = ImageFont.truetype(FK, 40); fb = ImageFont.truetype(FK, 64)
        d.text((20, 14), 'KURO BALLPARK', fill=(250, 220, 80), font=f)
        hdr = ['', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'R', 'H']
        for j, t in enumerate(hdr): d.text((200 + j * 58, 74), t, fill=(250, 250, 250), font=f)
        for i, (team, row) in enumerate((('KURO', runs[0]), ('NOVA', runs[1]))):
            y = 130 + i * 64
            d.text((20, y), team, fill=(250, 250, 250), font=f)
            for j, v in enumerate(row): d.text((258 + j * 58, y), str(v), fill=(250, 200, 60) if j >= 9 else (250, 250, 250), font=f)
        d.text((20, H_ - 70), 'B ● ●  S ● ●  O ●', fill=(120, 230, 120), font=f)
    return fn

def ballpark(rt):
    rr = random.Random(2201)
    ob = box('field', (60, 60, .04), (0, 22, -.02), mat('BP_Field', 0xffffff, 0, .85, tex=_tex('bp_field.jpg', (1536, 1536), field_fn)), rt)
    me = ob.data
    if not me.uv_layers: me.uv_layers.new(name='UVMap')
    for i, l in enumerate(me.loops):
        v = me.vertices[l.vertex_index].co
        me.uv_layers[0].data[i].uv = (v.x / 60 + .5, v.y / 60 + .5)
    box('ground_out', (140, 140, .04), (0, 22, -.05), mat('BP_Out', 0x2a3a2a, 0, .9), rt)
    # bases: home at (0,0); first at (19.4, 19.4)/sqrt2 rotated -> diamond with 2nd at (0, 38.8)? use 27.4 side
    bases = {'first': (19.4, 19.4), 'second': (0, 38.8), 'third': (-19.4, 19.4)}
    for nm, (x, y) in bases.items(): box(f'base_{nm}', (.38, .38, .08), (x, y, .04), mat('BP_Base', 0xfafafa, 0, .5), rt, rot=(0, 0, PI / 4))
    box('home', (.43, .43, .02), (0, 0, .01), mat('BP_Base', 0xfafafa, 0, .5), rt, rot=(0, 0, PI / 4))
    lathe('mound', [(.0, .25), (2.7, 0)], (0, 18.4, 0), mat('BP_Dirt', 0xb07846, 0, .9), rt, 32)
    box('rubber', (.6, .15, .02), (0, 18.4, .26), mat('BP_Base', 0xfafafa, 0, .5), rt)
    for sx in (-1, 1):
        for k, (w, h, x, y) in enumerate(((1.2, .06, 0, .9), (1.2, .06, 0, -.9), (.06, 1.8, .6, 0), (.06, 1.8, -.6, 0))): box(f'bbox{sx}{k}', (w, h, .005), (sx * 1.0 + x, y, .003), mat('BP_Line', 0xfafafa, 0, .5), rt)
    cyl('ondeck', .9, .005, (-6, -4, .003), mat('BP_Circle', 0xb07846, 0, .9), rt, 24)
    # backstop
    bs = node('backstop', rt, (0, -14, 0))
    box('bs_wall', (30, .3, 1.2), (0, 0, .6), mat('BP_Pad', 0x1a3a6a, 0, .6), bs)
    box('bs_net', (30, .02, 6), (0, .1, 4.2), mat('BP_Net', 0x2a2a2a, .3, .6, alpha=.25), bs)
    for k in range(7): stick(f'bs_pole{k}', (-15 + k * 5, .1, 0), (-15 + k * 5, .1, 7.2), .06, M_satin(), bs, 8)
    # dugouts
    for sx in (-1, 1):
        dg = node(f'dugout{sx}', rt, (sx * 17, 6, 0), (0, 0, -sx * 3 * PI / 4))
        box(f'dg{sx}_back', (10, .3, 2.4), (0, 1.5, 1.0), mat('BP_Dug', 0x2a3a5a, .2, .5), dg)
        box(f'dg{sx}_roof', (10, 1.8, .2), (0, .7, 2.3), mat('BP_Dug', 0x2a3a5a, .2, .5), dg)
        box(f'dg{sx}_floor', (10, 1.6, .05), (0, .7, -.3), mat('BP_Conc', 0x8a8a86, 0, .7), dg)
        rbox(f'dg{sx}_bench', (9, .45, .45), (0, 1.1, .2), mat('BP_Bench', 0xe8e8e4, 0, .5), dg, .03)
        stick(f'dg{sx}_rail', (-5, -.1, .9), (5, -.1, .9), .04, mat('BP_Rail', 0xd8a020, .3, .4), dg, 8)
        for k in range(5): stick(f'dg{sx}_rp{k}', (-4.8 + k * 2.4, -.1, 0), (-4.8 + k * 2.4, -.1, .9), .03, mat('BP_Rail', 0xd8a020, .3, .4), dg, 6)
        for k in range(6): cyl(f'dg{sx}_bat{k}', .025, .85, (-4.5 + k * .08, 1.3, .1), M_walnut(), dg, 8, rot=(.15, 0, 0))
    # stands
    for sx in (-1, 1):
        st = node(f'stand{sx}', rt, (sx * 27, 6, 0), (0, 0, -sx * 1.1))
        for r in range(10):
            box(f'st{sx}_tier{r}', (24, .9, .45), (0, 2 + r * .9, .225 + r * .45), mat('BP_Conc', 0x8a8a86, 0, .7), st)
            for c in range(30): box(f'st{sx}_s{r}_{c}', (.45, .4, .35), (-11.5 + c * .8, 1.9 + r * .9, .45 * (r + 1) + .17), mat(f'BP_Seat{(r // 3) % 3}', (0x1a5ad8, 0xe8e8e4, 0xd82a2a)[(r // 3) % 3], 0, .5), st)
    # outfield wall
    for k in range(25):
        a = -PI / 4 + k * (PI / 2) / 24
        x = 52 * math.sin(a); y = 52 * math.cos(a)
        box(f'ow{k}', (3.6, .4, 2.8), (x, y, 1.4), mat(f'BP_Ad{k % 4}', (0x1a3a6a, 0x2a6a3a, 0xd8a020, 0xc82a2a)[k % 4], 0, .5, emit=(0x1a3a6a, 0x2a6a3a, 0xd8a020, 0xc82a2a)[k % 4], emit_s=.5), rt, rot=(0, 0, -a))
    flags = []
    for k, a in enumerate((-.5, 0, .5)):
        fg = node(f'flag{k}', rt, (55 * math.sin(a), 55 * math.cos(a), 0))
        stick(f'fl{k}_pole', (0, 0, 0), (0, 0, 10), .08, M_satin(), fg, 8)
        fp = node(f'fl{k}_cloth', fg, (0, 0, 9.5)); box(f'fl{k}_c', (1.8, .02, 1.1), (.9, 0, 0), mat(f'BP_Flag{k}', (0x1a5ad8, 0xf4f4f0, 0xd82a2a)[k], 0, .6, double=True), fp); flags.append(fp)
    sbn = node('scoreboard', rt, (0, 60, 0))
    for sx in (-1, 1): stick(f'sb_leg{sx}', (sx * 6, 0, 0), (sx * 6, 0, 8), .3, M_satin(), sbn, 10)
    box('sb_frame', (16, .6, 7), (0, 0, 11), mat('BP_SB', 0x1a1a1e, .3, .4), sbn)
    sb1 = node('sb_s1', sbn, (0, -.32, 11)); plane_uv('sb1', 15, 6.2, (0, 0, 0), mat('BP_Score1', 0xffffff, 0, .3, tex=_tex('bp_score1.jpg', (1000, 420), scoreboard_fn(([0, 1, 0, 0, 2, 0, 0, '', '', 3, 6], [0, 0, 1, 0, 0, 0, 0, '', '', 1, 4]))), emit=0xffffff, emit_tex=True, emit_s=1.6), sb1)
    sb2 = node('sb_s2', sbn, (0, -.31, 11)); plane_uv('sb2', 15, 6.2, (0, 0, 0), mat('BP_Score2', 0xffffff, 0, .3, tex=_tex('bp_score2.jpg', (1000, 420), scoreboard_fn(([0, 1, 0, 0, 2, 0, 2, '', '', 5, 8], [0, 0, 1, 0, 0, 0, 0, '', '', 1, 4]))), emit=0xffffff, emit_tex=True, emit_s=1.6), sb2)
    sb2.scale = OFF
    lights = node('lights', rt)
    for k, (x, y) in enumerate(((-34, -6), (34, -6), (-44, 30), (44, 30))):
        stick(f'tower{k}', (x, y, 0), (x, y, 30), .5, M_satin(), rt, 10)
        th = math.atan2(-x, -(y - 20))
        box(f'tw{k}_rack', (5, .6, 3), (x, y, 31), M_blackmatte(), rt, rot=(0, 0, th))
        for j in range(12): sphere(f'tw{k}_l{j}', .3, (x + (j % 4 - 1.5) * 1.1 * math.cos(th) + .4 * math.sin(th), y + (j % 4 - 1.5) * 1.1 * math.sin(th) - .4 * math.cos(th), 30 + (j // 4) * .9), glow('BP_Tower', 0xf8fbff, 40), lights, 8, 6)
    lights.scale = OFF
    ball = node('ball', rt, (0, 18.0, 1.8)); sphere('ball_s', .037, (0, 0, 0), mat('BP_Ball', 0xfafafa, 0, .4), ball, 10, 8)
    flashes = node('flashes', rt)
    fls = []
    for k in range(14):
        sx = rr.choice((-1, 1)); f_ = node(f'flash{k}', flashes, (sx * rr.uniform(18, 28), rr.uniform(4, 18), rr.uniform(2, 5)))
        sphere(f'flash{k}_s', .08, (0, 0, 0), glow('BP_Flash', 0xffffff, 60), f_, 6, 4); f_.scale = OFF; fls.append(f_)
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    kk = [(0, (0, 18.0, 1.8)), (.8, (0, 18.0, 1.8)), (1.3, (0, .5, .9))]
    for i in range(1, 11):
        u = i / 10; kk.append((1.3 + u * 3.2, (8 * u, .5 + 70 * u, .9 + 30 * math.sin(PI * u * .8))))
    kk.append((D_, kk[-1][1]))
    clip(ball, 'pitch', 'location', kk)
    clip(sb1, 'scoreboard', 'scale', [(0, (1, 1, 1)), (3.0, (1, 1, 1)), (3.05, OFF), (D_, OFF)])
    clip(sb2, 'scoreboard', 'scale', [(0, OFF), (3.0, OFF), (3.05, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, fp in enumerate(flags): clip(fp, 'flags', 'rotation_euler', [(t / 10, (0, 0, .35 * math.sin(t / 10 * 2.4 + i))) for t in range(61)])
    for i, f_ in enumerate(fls):
        t0 = rr.uniform(.4, 5.4)
        clip(f_, 'flash', 'scale', [(0, OFF), (t0, OFF), (t0 + .03, (1, 1, 1)), (t0 + .09, OFF), (D_, OFF)])
    return rt

def fids_fn(rows):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(10, 20, 44))
        f = ImageFont.truetype(FK, 34)
        d.rectangle([0, 0, W, 54], fill=(20, 40, 90)); d.text((16, 8), '출발  DEPARTURES', fill=(250, 250, 250), font=f)
        for i, r in enumerate(rows):
            y = 70 + i * 52
            for j, t in enumerate(r): d.text((16 + j * 190, y), t, fill=(250, 210, 80) if j == 3 else (240, 240, 240), font=f)
    return fn

def airport_lounge(rt):
    X0, X1, Y0, Y1, H = -8, 8, -5, 5, 3.6
    rr = random.Random(2202)
    uv_box(box('floor', (16, 10, .04), (0, 0, -.02), mat('AL_Floor', 0xffffff, 0, .3, tex='marble_white_col.jpg', coat=.5), rt), 1.0)
    box('carpet', (8, 5, .01), (-2, -1.0, .005), mat('AL_Carpet', 0x2a3a4a, 0, .9), rt)
    box('ceiling', (16, 10, .04), (0, 0, H + .02), mat('AL_Ceil', 0x2a2a2e, 0, .8), rt)
    for k in range(20): box(f'slat{k}', (.06, 10, .2), (-7.6 + k * .8, 0, H - .12), M_walnut(), rt)
    wm = mat('AL_Wall', 0xd8d0c4, 0, .7)
    for nm, a, b in (('w_s', (X0, Y0), (X1, Y0)), ('w_e', (X1, Y0), (X1, Y1)), ('w_w', (X0, Y0), (X0, Y1))):
        wall(nm, a, b, rt, [], z1=H, m=wm, t=.15)
    for k in range(9): box(f'mull{k}', (.08, .12, H), (-8 + k * 2, Y1, H / 2), mat('AL_Mull', 0x2a2e34, .6, .4), rt)
    box('glass', (16, .03, H), (0, Y1, H / 2), mat('AL_Glass', 0xb8c8d8, 0, .03, alpha=.1, transm=.8), rt)
    box('apron', (200, 120, .04), (0, 65, -3.2), mat('AL_Apron', 0x5a5e64, 0, .7), rt)
    for k in range(6): box(f'apline{k}', (.3, 60, .01), (-20 + k * 8, 40, -3.17), mat('AL_ApLine', 0xf0c020, 0, .5), rt)
    plane = node('plane', rt, (-12, 40, -3.2), (0, 0, PI / 2))
    pm = mat('AL_Plane', 0xf4f4f4, .3, .3, coat=.6)
    lathe('pl_fus', [(.0, -18), (1.4, -16), (2.0, -12), (2.0, 12), (1.6, 15), (.4, 19), (0, 19.5)], (0, 0, 4.0), pm, plane, 24).rotation_euler = (PI / 2, 0, 0)
    for sx in (-1, 1):
        box(f'pl_wing{sx}', (14, 4, .3), (sx * 8, 1.0, 3.2), pm, plane, rot=(0, sx * .08, sx * -.35))
        cyl(f'pl_eng{sx}', .9, 3.0, (sx * 5.5, -1.5, 2.2), mat('AL_Eng', 0xd8d8d8, .6, .3), plane, 18, rot=(PI / 2, 0, 0))
        box(f'pl_htail{sx}', (5, 2, .2), (sx * 2.8, 16, 4.6), pm, plane)
    box('pl_vtail', (.3, 4, 5), (0, 16, 7.5), mat('AL_Tail', 0x1a3a8a, .2, .4), plane, rot=(.5, 0, 0))
    sign('pl_logo', ['KURO AIR'], 5, 1.0, (2.05, -2, 4.6), (244, 244, 244), (26, 58, 138), plane, rot=(0, 0, PI / 2), fs=110, emit=.2)
    for k in range(24): box(f'pl_win{k}', (.04, .25, .3), (2.0, -11 + k * .9, 4.8), mat('AL_PWin', 0x1a2430, 0, .1), plane)
    # pods
    for k in range(6):
        x = -6.2 + (k % 3) * 2.6; y = 1.5 + (k // 3) * -3.2
        pd = node(f'pod{k}', rt, (x, y, 0), (0, 0, PI if k < 3 else 0))
        rbox(f'pd{k}_seat', (.8, .8, .45), (0, 0, .22), mat('AL_Leather', 0x6a4a2a, 0, .5, coat=.3), pd, .1)
        rbox(f'pd{k}_back', (.9, .25, .9), (0, .45, .55), mat('AL_Leather', 0x6a4a2a, 0, .5, coat=.3), pd, .1)
        for sx in (-1, 1): rbox(f'pd{k}_arm{sx}', (.15, .8, .55), (sx * .47, 0, .3), mat('AL_Leather', 0x6a4a2a, 0, .5, coat=.3), pd, .06)
        cyl(f'pd{k}_tbl', .25, .04, (.75, -.1, .55), M_walnut(), pd, 20)
        stick(f'pd{k}_tbl_l', (.75, -.1, 0), (.75, -.1, .55), .02, M_satin(), pd, 6)
        box(f'pd{k}_screen', (1.3, .05, 1.1), (0, .62, .55), mat('AL_Screen', 0xd8d0c4, 0, .7), pd)
    # buffet
    bf = node('buffet', rt, (4.5, -4.2, 0))
    rbox('bf_counter', (5.5, .8, .9), (0, 0, .45), mat('AL_Stone', 0x2a2a2e, .2, .2, coat=.8), bf, .02)
    box('bf_guard', (5.4, .5, .02), (0, -.1, 1.35), mat('AL_Guard', 0xd8e8f0, 0, .05, alpha=.3), bf)
    for sx in (-1, 1): stick(f'bf_gp{sx}', (sx * 2.6, .1, .9), (sx * 2.6, -.1, 1.35), .015, M_chrome(), bf, 6)
    steam = node('steam', bf, (0, 0, 1.0))
    for k in range(6):
        rbox(f'bf_dish{k}', (.7, .4, .1), (-2.2 + k * .88, 0, .95), M_chrome(), bf, .03)
        box(f'bf_food{k}', (.62, .32, .03), (-2.2 + k * .88, 0, 1.0), mat(f'AL_Food{k % 3}', (0xd8a050, 0x8ab84a, 0xc84a2a)[k % 3], 0, .6), bf)
        if k % 2 == 0:
            for j in range(4): sphere(f'st{k}_{j}', .05 + j * .02, (-2.2 + k * .88, 0, j * .1), mat('AL_Steam', 0xf4f4f4, 0, .9, alpha=.03), steam, 8, 6)
    # bar
    bar = node('bar', rt, (-5.2, -4.2, 0))
    rbox('bar_counter', (3.4, .7, 1.05), (0, 0, .52), M_walnut(), bar, .02)
    box('bar_top', (3.5, .8, .05), (0, 0, 1.07), mat('AL_Stone', 0x2a2a2e, .2, .2, coat=.8), bar)
    for k in range(4):
        stick(f'stool{k}', (-1.2 + k * .8, -.75, 0), (-1.2 + k * .8, -.75, .75), .03, M_chrome(), bar, 8)
        cyl(f'stool{k}_s', .2, .06, (-1.2 + k * .8, -.75, .75), mat('AL_Leather', 0x6a4a2a, 0, .5), bar, 16)
    for k in range(10): lathe(f'bottle{k}', [(.0, 0), (.04, 0), (.04, .22), (.012, .3), (.012, .34)], (-1.5 + k * .33, .55, 1.45), mat(f'AL_Bottle{k % 3}', (0x6a3a1a, 0x2a5a2a, 0xd8d8d8)[k % 3], .1, .1, alpha=.8), bar, 10)
    box('bar_shelf', (3.4, .2, .03), (0, .55, 1.44), M_walnut(), bar)
    # FIDS
    fids = node('fids', rt, (X1 - .1, 1.8, 2.0), (0, 0, PI / 2))
    box('fids_b', (2.4, .06, 1.4), (0, .04, 0), M_blackgloss(), fids)
    rows1 = [('KR 701', '도쿄', '14:20', '탑승중', 'G12'), ('KR 215', '파리', '15:05', '정시', 'G18'), ('KR 033', '뉴욕', '15:40', '정시', 'G21'), ('KR 902', '싱가포르', '16:10', '지연', 'G07')]
    rows2 = [('KR 215', '파리', '15:05', '탑승중', 'G18'), ('KR 033', '뉴욕', '15:40', '정시', 'G21'), ('KR 902', '싱가포르', '16:10', '지연', 'G07'), ('KR 118', '시드니', '16:45', '정시', 'G03')]
    fa = plane_uv('fids_a', 2.3, 1.3, (0, 0, 0), mat('AL_Fids1', 0xffffff, 0, .3, tex=_tex('al_fids1.jpg', (1000, 560), fids_fn(rows1)), emit=0xffffff, emit_tex=True, emit_s=1.4), fids)
    fb = plane_uv('fids_b2', 2.3, 1.3, (0, -.005, 0), mat('AL_Fids2', 0xffffff, 0, .3, tex=_tex('al_fids2.jpg', (1000, 560), fids_fn(rows2)), emit=0xffffff, emit_tex=True, emit_s=1.4), fids)
    fb.scale = OFF
    # reception
    rc = node('reception', rt, (X0 + 1.4, 3.4, 0), (0, 0, -PI / 2))
    rbox('rc_desk', (2.2, .7, 1.05), (0, 0, .52), mat('AL_Stone', 0x2a2a2e, .2, .2, coat=.8), rc, .02)
    sign('rc_logo', ['KURO AIR', 'PRESTIGE LOUNGE'], 2.6, .9, (X0 + .09, 3.4, 2.2), (26, 58, 138), (230, 200, 120), rt, rot=(0, 0, PI / 2), fs=90, emit=1.2)
    for k in range(4):
        pl = node(f'plant{k}', rt, ((-7.4, 7.4, -1.2, 1.4)[k], (-4.4, 4.2, 4.3, 4.3)[k], 0))
        lathe(f'pl{k}_pot', [(.0, 0), (.25, 0), (.3, .55)], (0, 0, 0), mat('AL_Pot', 0xe8e4dc, 0, .4), pl, 18, close_top=False)
        for j in range(12): stick(f'pl{k}_lf{j}', (0, 0, .5), (.6 * math.cos(j * .52), .6 * math.sin(j * .52), 1.4 + (j % 3) * .2), .04, mat('AL_Leaf', 0x2a6a2a, 0, .7), pl, 4)
    lights = node('lights', rt)
    for k in range(6):
        x = -6.2 + (k % 3) * 2.6; y = 1.5 + (k // 3) * -3.2
        stick(f'pend{k}_c', (x, y, H), (x, y, 2.4), .005, M_blackmatte(), rt, 3)
        lathe(f'pend{k}', [(.0, .3), (.25, 0)], (x, y, 2.1), mat('AL_Shade', 0xc8a060, .8, .3, double=True), rt, 20, close_top=False, close_bot=False)
        sphere(f'pend{k}_b', .08, (x, y, 2.15), glow('AL_Bulb', 0xffd8a0, 30), lights, 8, 6)
    for k in range(3): box(f'cove{k}', (5.0, .1, .04), (-5 + k * 5, -4.8, H - .3), glow('AL_Cove', 0xffe0b8, 10), lights)
    lights.scale = OFF
    D_ = 8.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(plane, 'plane', 'location', [(0, (-12, 40, -3.2)), (D_, (40, 40, -3.2))], linear=True)
    clip(fb, 'fids', 'scale', [(0, OFF), (3.0, OFF), (3.05, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(fa, 'fids', 'scale', [(0, (1, 1, 1)), (3.0, (1, 1, 1)), (3.05, OFF), (D_, OFF)])
    clip(steam, 'steam', 'location', [(0, (0, 0, 1.0)), (D_, (0, 0, 1.6))], linear=True)
    return rt

for f in (ballpark, airport_lounge): f.keep_origin = True
ASSETS = {'ka_set_ballpark': ballpark, 'ka_set_airport_lounge': airport_lounge}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
