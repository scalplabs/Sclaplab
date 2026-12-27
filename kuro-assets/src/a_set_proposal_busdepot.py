"""Sets: a rooftop marriage-proposal setup at night, and a city bus depot at night.
ka_set_proposal_rooftop: KURO 루프탑 프러포즈 (12 x 10 m roof terrace): a deck with a candle path of glass jars and rose
  petals leading to a heart arch of roses, a 'MARRY ME' light sign, string lights on posts, balloons, a small table
  for two with champagne and a ring box, a parapet with the night city beyond.  Clips: 'illuminate', 'candles'
  (the candle flames flicker), 'sign' (the MARRY ME letters light one by one), 'balloons' (the balloons bob),
  'ring' (the ring box lid opens).
ka_set_bus_depot: KURO 시내버스 차고지 (30 x 20 m): a row of parked city buses under a steel canopy, a bus wash gantry,
  a fuel/charging island, a dispatcher office with a lit window and a route board, cones and wheel stops, tall
  lights and a gate barrier.  Clips: 'illuminate', 'bus' (a bus pulls out of its bay), 'wash' (the wash brushes spin),
  'barrier' (the gate barrier lifts), 'board' (the dispatch board changes).
All names fictional.  run: python3 a_set_proposal_busdepot.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign as _sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def sign(name, lines, w, h, loc, bg, fg, *a, **k):
    c = lambda v: ((v >> 16) & 255, (v >> 8) & 255, v & 255) if isinstance(v, int) else v
    return _sign(name, lines, w, h, loc, c(bg), c(fg), *a, **k)

def skyline_fn(im, d):
    W, H_ = im.size; rr = random.Random(2151)
    for y in range(H_):
        t = y / H_; d.line([(0, y), (W, y)], fill=(int(10 + 40 * t), int(12 + 26 * t), int(36 + 50 * t)))
    x = 0
    while x < W:
        bw = rr.randint(40, 120); top = int(H_ * rr.uniform(.2, .7))
        d.rectangle([x, top, x + bw, H_], fill=(18, 20, 30))
        for fy in range(top + 8, H_, 14):
            for fx in range(x + 6, x + bw - 6, 12):
                if rr.random() < .35: d.rectangle([fx, fy, fx + 6, fy + 6], fill=rr.choice([(255, 220, 150), (240, 240, 230), (255, 190, 120)]))
        if rr.random() < .2: d.rectangle([x + bw // 2 - 2, top - 30, x + bw // 2 + 2, top], fill=(60, 60, 70)); d.ellipse([x + bw // 2 - 4, top - 34, x + bw // 2 + 4, top - 26], fill=(255, 40, 40))
        x += bw + rr.randint(2, 10)

def proposal_rooftop(rt):
    rr = random.Random(2152)
    uv_box(box('deck', (12, 10, .1), (0, 0, -.05), mat('PR_Deck2', 0xffffff, 0, .75, tex='wood_pine_col.jpg'), rt), 1.0)
    for nm, (w, d_, x, y) in (('par_n', (12.4, .3, 0, 5.15)), ('par_s', (12.4, .3, 0, -5.15)), ('par_e', (.3, 10, 6.05, 0)), ('par_w', (.3, 10, -6.05, 0))):
        box(nm, (w, d_, 1.1), (x, y, .55), mat('PR_Par', 0x3a3e44, .1, .6), rt)
        box(nm + '_glass', (w if d_ < 1 else .03, .03 if d_ < 1 else d_, .8), (x, y, 1.5), mat('PR_Glass', 0xb8c8d8, 0, .05, alpha=.15), rt)
    plane_uv('city', 160, 40, (0, 80, 8), mat('PR_City', 0xffffff, 0, .9, tex=_tex('pr_city.jpg', (2048, 512), skyline_fn), emit=0xffffff, emit_tex=True, emit_s=1.0), rt, rot=(0, 0, PI))
    # heart arch of roses
    ha = node('heart', rt, (0, 3.6, 0))
    for k in range(80):
        t = k / 80 * 2 * PI
        hx = 16 * math.sin(t) ** 3; hz = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        sphere(f'rose{k}', .09, (hx * .075, rr.uniform(-.04, .04), 1.35 + hz * .075), mat(f'PR_Rose{k % 3}', (0xc8102a, 0xe83a5a, 0x8a0a1a)[k % 3], 0, .6), ha, 8, 6)
    for k in range(60):
        t = k / 60 * 2 * PI
        hx = 16 * math.sin(t) ** 3; hz = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        sphere(f'leaf{k}', .07, (hx * .082, .05, 1.35 + hz * .082), mat('PR_Leaf', 0x2a5a2a, 0, .7), ha, 6, 4, scale=(1.4, .5, 1))
    stick('heart_stand', (0, .1, 0), (0, .1, .4), .03, M_satin(), ha, 8)
    box('heart_base', (1.2, .5, .1), (0, .1, .05), M_satin(), ha)
    # MARRY ME sign
    ms = node('msign', rt, (0, 4.7, 2.95))
    letters = []
    for k, ch in enumerate('MARRY ME'):
        if ch == ' ': continue
        lg = node(f'let{k}', ms, (-1.6 + k * .46, 0, 0))
        sign(f'let{k}_p', [ch], .42, .55, (0, 0, 0), (40, 20, 30), (255, 230, 180), lg, rot=(0, 0, 0), fs=200, emit=4.0, res=(200, 260))
        lg.scale = OFF; letters.append(lg)
    box('ms_frame', (3.8, .06, .7), (-.05, .05, 0), mat('PR_Frame', 0x1a1a1e, .4, .4), ms)
    # candle path
    flames = []
    for side in (-1, 1):
        for k in range(9):
            x = side * .85; y = -4.0 + k * .85
            j = node(f'jar{side}{k}', rt, (x, y, 0))
            lathe(f'jar{side}{k}_g', [(.0, 0), (.07, 0), (.075, .15), (.065, .16)], (0, 0, 0), mat('PR_Jar', 0xe8f0f4, 0, .05, alpha=.25, transm=.5), j, 14, close_top=False)
            cyl(f'jar{side}{k}_c', .045, .06, (0, 0, .01), mat('PR_Wax', 0xf4ece0, 0, .5), j, 12)
            fl = node(f'fl{side}{k}', j, (0, 0, .09)); sphere(f'fl{side}{k}_s', .012, (0, 0, 0), glow('PR_Flame', 0xffb050, 40), fl, 8, 6, scale=(1, 1, 2)); flames.append(fl)
    for k in range(140):
        x = rr.uniform(-.6, .6); y = rr.uniform(-4.2, 3.0)
        box(f'petal{k}', (.04, .03, .002), (x, y, .002), mat(f'PR_Petal{k % 2}', (0xc8102a, 0xf4f0f0)[k % 2], 0, .6), rt, rot=(0, 0, rr.uniform(0, 3)))
    # table for two
    tb = node('table', rt, (3.2, 1.2, 0))
    cyl('tb_top', .45, .04, (0, 0, .74), mat('PR_Cloth', 0xf4f0e8, 0, .8), tb, 24)
    lathe('tb_cloth', [(.45, .74), (.5, .4)], (0, 0, 0), mat('PR_Cloth', 0xf4f0e8, 0, .8, double=True), tb, 24, close_top=False, close_bot=False)
    stick('tb_leg', (0, 0, 0), (0, 0, .74), .04, M_satin(), tb, 8)
    lathe('champ', [(.0, 0), (.04, 0), (.045, .2), (.015, .27), (.015, .33)], (-.15, .1, .78), mat('PR_Bottle', 0x1a3a1a, .2, .1, coat=1), tb, 14)
    for k in range(2): lathe(f'flute{k}', [(.0, 0), (.03, 0), (.005, .01), (.005, .1), (.025, .12), (.03, .22)], (.1 + k * .12, -.1, .78), mat('PR_Flute', 0xe8f0f4, 0, .05, alpha=.3), tb, 12, close_top=False)
    rb = node('ringbox', tb, (.05, .15, .78))
    rbox('rb_base', (.07, .07, .04), (0, 0, .02), mat('PR_Velvet', 0x8a0a2a, 0, .8), rb, .01)
    lid = node('rb_lid', rb, (0, .035, .04))
    rbox('rb_lid_b', (.07, .07, .025), (0, -.035, .012), mat('PR_Velvet', 0x8a0a2a, 0, .8), lid, .01)
    torus('ring', .012, .002, (0, 0, .048), mat('PR_Gold', 0xe8c070, 1, .2), rb, 16, 4, rot=(PI / 2, 0, 0))
    sphere('ring_gem', .005, (0, 0, .062), mat('PR_Gem', 0xffffff, 0, .02, transm=.9), rb, 8, 6)
    for k in range(2):
        ch = node(f'chair{k}', rt, (3.2 + (k * 2 - 1) * .7, 1.2, 0), (0, 0, (k * 2 - 1) * PI / 2))
        box(f'c{k}_s', (.42, .42, .04), (0, 0, .46), mat('PR_Chair', 0xf4f0e8, 0, .5), ch)
        box(f'c{k}_b', (.42, .04, .5), (0, .2, .74), mat('PR_Chair', 0xf4f0e8, 0, .5), ch)
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'c{k}_l{sx}{sy}', (sx * .18, sy * .18, 0), (sx * .18, sy * .18, .44), .012, mat('PR_Gold', 0xe8c070, 1, .2), ch, 6)
    # string lights
    lights = node('lights', rt)
    posts = [(-5.6, -4.6), (5.6, -4.6), (5.6, 4.6), (-5.6, 4.6)]
    for k, (x, y) in enumerate(posts): stick(f'post{k}', (x, y, 0), (x, y, 3.2), .05, M_blackmatte(), rt, 8)
    for k in range(4):
        (x0, y0), (x1, y1) = posts[k], posts[(k + 1) % 4]
        for j in range(16):
            u = j / 15; sag = .5 * math.sin(PI * u)
            sphere(f'bulb{k}_{j}', .045, (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, 3.15 - sag), glow('PR_Bulb', 0xffd8a0, 18), lights, 8, 6)
    bal = node('balloons', rt, (-3.2, 2.8, 0))
    for k in range(9):
        a = k * 2.4; r = .25 + (k % 3) * .12
        bg = node(f'bal{k}', bal, (r * math.cos(a), r * math.sin(a), 0))
        sphere(f'bal{k}_s', .2, (0, 0, 2.0 + (k % 3) * .25), mat(f'PR_Bal{k % 3}', (0xf4f0f0, 0xe8a8b8, 0xe8c070)[k % 3], (0, 0, .8)[k % 3], .25, coat=1), bg, 14, 10, scale=(1, 1, 1.15))
        stick(f'bal{k}_str', (0, 0, 1.78 + (k % 3) * .25), (-r * math.cos(a) * .9, -r * math.sin(a) * .9, .1), .002, mat('PR_Str', 0xf4f4f4, 0, .5), bg, 3)
    cyl('bal_weight', .1, .1, (0, 0, 0), mat('PR_Gold', 0xe8c070, 1, .2), bal, 12)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, fl in enumerate(flames): clip(fl, 'candles', 'scale', [(t / 10, (1, 1, 1 + .35 * math.sin(t * 1.9 + i) * math.cos(t * 1.1 + i * .7))) for t in range(61)])
    for i, lg in enumerate(letters): clip(lg, 'sign', 'scale', [(0, OFF), (.15 + i * .08, OFF), (.2 + i * .08, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, bg in enumerate(bal.children):
        if not bg.name.startswith('bal') or bg.name == 'bal_weight': continue
        x, y, z = bg.location
        clip(bg, 'balloons', 'location', [(t / 10, (x, y, z + .06 * math.sin(t / 10 * 1.6 + i))) for t in range(61)])
    clip(lid, 'ring', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.9, (-1.9, 0, 0)), (D_, (-1.9, 0, 0))])
    return rt

def bus_model(name, parent, loc, rz, num):
    g = node(name, parent, loc, (0, 0, rz))
    body = mat('BD_Bus', 0x2a7a4a, .3, .3, coat=.8)
    rbox(f'{name}_body', (2.5, 11, 2.6), (0, 0, 1.7), body, g, .15)
    box(f'{name}_skirt', (2.52, 11.02, .5), (0, 0, .55), mat('BD_Skirt', 0x1a3a2a, .2, .5), g)
    for sx in (-1, 1): box(f'{name}_win{sx}', (.02, 9.0, 1.0), (sx * 1.26, .4, 2.2), mat('BD_Win', 0x1a2430, .3, .05, coat=1), g)
    box(f'{name}_wsh', (2.3, .02, 1.3), (0, -5.51, 2.1), mat('BD_Win', 0x1a2430, .3, .05, coat=1), g)
    sign(f'{name}_dest', [f'{num}  KURO역'], 1.8, .3, (0, -5.52, 2.85), (20, 20, 20), (255, 160, 40), g, fs=64, emit=2.5, res=(600, 100))
    for sx in (-1, 1):
        for sy in (-3.4, 3.2): cyl(f'{name}_wh{sx}{sy}', .5, .32, (sx * 1.1, sy, .5), M_blackmatte(), g, 20, rot=(0, PI / 2, 0))
        box(f'{name}_hl{sx}', (.35, .04, .2), (sx * .85, -5.51, .9), glow('BD_HL', 0xf4f8ff, 6), g)
    box(f'{name}_door', (.02, 1.1, 2.0), (1.26, -3.8, 1.4), mat('BD_Door', 0x1a2430, .3, .05), g)
    return g

def board_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(14, 16, 20))
    from PIL import ImageFont
    f = ImageFont.truetype(FK, 34)
    rows = [('노선', '차량', '출발'), ('7012', '74바 1021', '05:10'), ('7012', '74바 1034', '05:22'), ('KURO 1', '74바 1102', '05:30'), ('461', '74바 1078', '05:41')]
    for i, r in enumerate(rows):
        for j, t in enumerate(r): d.text((30 + j * 250, 24 + i * 60), t, fill=(255, 200, 60) if i == 0 else (120, 230, 120), font=f)

def bus_depot(rt):
    rr = random.Random(2153)
    uv_box(box('yard', (40, 26, .04), (0, 0, -.02), mat('BD_Conc', 0xffffff, 0, .65, tex='concrete_col.jpg'), rt), 4.0)
    can = node('canopy', rt, (0, 4, 0))
    box('can_roof', (24, 13, .3), (0, 0, 5.4), mat('BD_Roof', 0x5a6068, .5, .45), can)
    for k in range(5):
        for sy in (-1, 1): stick(f'can_col{k}{sy}', (-11 + k * 5.5, sy * 6.0, 0), (-11 + k * 5.5, sy * 6.0, 5.3), .18, mat('BD_Col', 0x2a5a8a, .5, .4), can, 10)
    buses = []
    for k in range(6):
        x = -10 + k * 4.0
        for j in range(5): box(f'bay{k}_{j}', (.12, 1.2, .005), (x + 2.0, 4 - 4 + j * 2.6 - 1, .003), mat('BD_Line', 0xf0c020, 0, .5), rt)
        box(f'stop{k}', (1.2, .25, .15), (x, -1.6, .075), mat('BD_Stop', 0xf0c020, 0, .5), rt)
        b = bus_model(f'bus{k}', rt, (x, 4.5, 0), 0, ('7012', '461', 'KURO 1', '7012', '6513', '461')[k])
        buses.append(b)
    # wash gantry
    wg = node('wash', rt, (15, 4.5, 0))
    for sx in (-1, 1): box(f'wg_side{sx}', (.4, 1.6, 4.2), (sx * 1.8, 0, 2.1), mat('BD_WG', 0x2a6ad8, .3, .4), wg)
    box('wg_top', (4.0, 1.6, .5), (0, 0, 4.4), mat('BD_WG', 0x2a6ad8, .3, .4), wg)
    brushes = []
    for sx in (-1, 1):
        br = node(f'brush{sx}', wg, (sx * 1.35, 0, .2))
        cyl(f'br{sx}_core', .08, 3.6, (0, 0, 0), M_satin(), br, 10)
        for j in range(10):
            a = j * 2 * PI / 10
            box(f'br{sx}_b{j}', (.34, .04, 3.4), (.2 * math.cos(a), .2 * math.sin(a), 1.8), mat('BD_Bristle', 0x2a8ae8, 0, .8), br, rot=(0, 0, a))
        brushes.append(br)
    sign('wg_sign', ['KURO 세차'], 2.4, .4, (0, -.81, 4.4), (42, 106, 216), (255, 255, 255), wg, fs=100, emit=1.5)
    # charging island
    for k in range(3):
        ch = node(f'charger{k}', rt, (-10 + k * 8, -4.5, 0))
        rbox(f'ch{k}_b', (.6, .4, 1.8), (0, 0, .9), mat('BD_Charger', 0xf4f4f0, .2, .4), ch, .05)
        box(f'ch{k}_scr', (.35, .02, .25), (0, -.21, 1.35), mat('BD_ChScr', 0x0a0a10, 0, .2, emit=0x40e080, emit_s=2), ch)
        stick(f'ch{k}_cable', (.2, -.2, 1.0), (.6, -1.2, .1), .025, M_blackmatte(), ch, 6)
    # dispatcher office
    of = node('office', rt, (-16, -6, 0))
    uv_box(box('of_body', (6, 4, 3.2), (0, 0, 1.6), mat('BD_Office', 0xffffff, 0, .7, tex='concrete_col.jpg'), of), 1.0)
    box('of_win', (3.2, .05, 1.2), (.6, -2.02, 1.7), mat('BD_OWin', 0x2a2a22, 0, .05, emit=0xfff0d0, emit_s=1.6), of)
    plane_uv('of_board', 1.6, 1.0, (-1.8, -2.04, 1.9), mat('BD_Board', 0xffffff, 0, .4, tex=_tex('bd_board.jpg', (800, 330), board_fn), emit=0xffffff, emit_tex=True, emit_s=1.5), of)
    sign('of_sign', ['KURO운수 배차실'], 3.0, .5, (0, -2.03, 2.85), (250, 250, 250), (30, 90, 60), of, fs=90, emit=1.0)
    # gate barrier
    gt = node('gate', rt, (-16, -11, 0))
    box('gt_box', (.4, .4, 1.1), (0, 0, .55), mat('BD_Gate', 0xf0c020, .2, .5), gt)
    arm = node('gt_arm', gt, (0, 0, 1.0))
    for k in range(8): box(f'arm{k}', (.6, .08, .1), (.3 + k * .6, 0, 0), mat(f'BD_Arm{k % 2}', (0xe82a2a, 0xf4f4f4)[k % 2], 0, .5), arm)
    for k in range(8): lathe(f'cone{k}', [(.0, 0), (.18, 0), (.18, .03), (.04, .7), (.0, .72)], (rr.uniform(-6, 10), rr.uniform(-9, -6), 0), mat('BD_Cone', 0xf05a10, 0, .5), rt, 14)
    lights = node('lights', rt)
    for k in range(5): box(f'cl{k}', (2.0, .4, .05), (-11 + k * 5.5, 4, 5.22), glow('BD_CL', 0xf0f4ff, 14), lights)
    for k, (x, y) in enumerate(((-18, -12), (18, -12), (18, 12), (-18, 12))):
        stick(f'pole{k}', (x, y, 0), (x, y, 12), .15, mat('BD_Col', 0x5a6068, .5, .4), rt, 10)
        box(f'pole{k}_l', (1.2, .6, .2), (x * .95, y * .95, 12), glow('BD_PL', 0xffd8a0, 30), lights)
    lights.scale = OFF
    D_ = 8.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    b = buses[2]; x, y, z = b.location
    clip(b, 'bus', 'location', [(0, (x, y, 0)), (1.0, (x, y, 0)), (5.0, (x, y - 11, 0)), (6.5, (x - 3, y - 15, 0)), (D_, (x - 3, y - 15, 0))])
    clip(b, 'bus', 'rotation_euler', [(0, (0, 0, 0)), (5.0, (0, 0, 0)), (6.5, (0, 0, -.6)), (D_, (0, 0, -.6))])
    for br in brushes: clip(br, 'wash', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 24))], linear=True)
    clip(arm, 'barrier', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (2.2, (0, -1.45, 0)), (5.0, (0, -1.45, 0)), (6.2, (0, 0, 0)), (D_, (0, 0, 0))])
    bo = [o for o in of.children if o.name.startswith('of_board')][0]
    clip(bo, 'board', 'scale', [(0, (1, 1, 1)), (2.0, (1, 1, 1)), (2.05, (1, 1, .001)), (2.2, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

for f in (proposal_rooftop, bus_depot): f.keep_origin = True
ASSETS = {'ka_set_proposal_rooftop': proposal_rooftop, 'ka_set_bus_depot': bus_depot}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
