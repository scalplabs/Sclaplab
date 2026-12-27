"""Sets: an indoor bouldering gym, and a coastal hill wind farm.
ka_set_climbing_gym: KURO 클라이밍 (14 x 10 m, 5 m high): angled bouldering walls (vertical, slab, 30-degree overhang
  and a roof) covered in coloured holds and volumes, thick blue crash mats, a chalk station with buckets, a shoe rack
  and benches, a front desk with a grade board, a campus board and hangboards, pendant lamps over the mats, and a
  wall of route tags.  Clips: 'illuminate', 'holds' (problem holds light up one by one), 'chalk' (a chalk puff
  rises), 'lamps' (the pendant lamps swing slightly), 'board' (the grade board changes).
ka_set_wind_farm: KURO 해안 풍력단지 (200 x 160 m): a grassy coastal ridge with six tall three-blade wind turbines,
  a gravel service road with a pickup truck, a substation fence, a small observation deck with coin binoculars,
  the sea and cliffs below, wild grass and a few sheep.  Clips: 'illuminate', 'rotors' (the blades turn),
  'beacons' (red aviation lights blink), 'grass' (the grass waves), 'sheep' (the sheep graze and walk), 'clouds'.
All names fictional.  run: python3 a_set_climbing_windfarm.py [name ...]"""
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

def ply_fn(im, d):
    W, H_ = im.size; rr = random.Random(2451); d.rectangle([0, 0, W, H_], fill=(232, 228, 218))
    for k in range(4000):
        x = rr.randint(0, W); y = rr.randint(0, H_); c = rr.choice([(220, 216, 206), (240, 238, 232), (210, 206, 196)])
        d.point((x, y), fill=c)
    for i in range(0, W, W // 8):
        for j in range(0, H_, H_ // 8): d.ellipse([i + 30, j + 30, i + 35, j + 35], fill=(150, 146, 140))

def grade_fn(v):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(24, 24, 28))
        f = ImageFont.truetype(FK, 40); f2 = ImageFont.truetype(FK, 30)
        d.text((24, 16), 'KURO 클라이밍 · 이번 주 문제' if v == 0 else 'KURO 클라이밍 · 새 세팅', fill=(255, 220, 90), font=f)
        cols = [(230, 60, 60), (250, 160, 40), (240, 220, 60), (70, 180, 90), (60, 120, 230), (150, 80, 200), (30, 30, 30), (240, 240, 240)]
        for i, c in enumerate(cols):
            y = 80 + i * 44
            d.rectangle([28, y, 70, y + 32], fill=c, outline=(200, 200, 200))
            d.text((90, y), f'V{i + v}  {["입문", "초급", "초중급", "중급", "중상급", "상급", "고급", "최상급"][i]}  ·  {3 + ((i * 7 + v * 3) % 9)}개', fill=(230, 230, 230), font=f2)
    return fn

HOLD_COLS = (0xe83a3a, 0xf0a028, 0xf0dc3a, 0x46b45a, 0x3a78e6, 0x9a50c8, 0x202020, 0xf0f0f0)

def holds_on(name, parent, w, h, rr, n, problem_col, glow_list):
    """parent is a wall node whose local -y faces the room; holds spread on its x/z plane."""
    for k in range(n):
        c = HOLD_COLS[k % len(HOLD_COLS)]
        x = rr.uniform(-w / 2 + .2, w / 2 - .2); z = rr.uniform(.3, h - .2)
        kind = k % 4
        m = mat(f'CLM_Hold{c:06x}', c, 0, .55)
        if kind == 0: sphere(f'{name}_h{k}', rr.uniform(.05, .09), (x, -.02, z), m, parent, 8, 5, scale=(1.2, .6, .9))
        elif kind == 1: box(f'{name}_h{k}', (rr.uniform(.12, .22), .06, .06), (x, -.03, z), m, parent, rot=(0, rr.uniform(-.6, .6), 0))
        elif kind == 2: cyl(f'{name}_h{k}', rr.uniform(.05, .08), .05, (x, 0, z), m, parent, 7, rot=(PI / 2, 0, 0))
        else: sphere(f'{name}_h{k}', rr.uniform(.1, .16), (x, -.03, z), m, parent, 6, 4, scale=(1.4, .5, .7))
    # one glowing problem line
    pn = node(f'{name}_prob', parent)
    pts = []
    for k in range(7):
        x = -w / 4 + k * (w / 2) / 6 + rr.uniform(-.2, .2); z = .5 + k * (h - 1) / 6
        hd = sphere(f'{name}_p{k}', .07, (x, -.04, z), mat(f'CLM_Prob{problem_col:06x}', problem_col, 0, .4, emit=problem_col, emit_s=3), pn, 8, 5, scale=(1.2, .6, .9))
        glow_list.append(hd)
    for j in range(3):
        a = rr.uniform(-w / 2 + .6, w / 2 - .6); z = rr.uniform(1, h - 1)
        rbox(f'{name}_vol{j}', (rr.uniform(.4, .8), .3, rr.uniform(.3, .6)), (a, -.15, z), mat('CLM_Vol', (0x2a2a2a, 0x3a6ad8, 0xd8d8d0)[j], 0, .6), parent, .04)

def climbing_gym(rt):
    X0, X1, Y0, Y1, H = -7, 7, -5, 5, 5.0
    rr = random.Random(2452)
    box('floor', (14, 10, .04), (0, 0, -.02), mat('CLM_Floor', 0x5a5a5e, 0, .7), rt)
    box('ceiling', (14, 10, .04), (0, 0, H + .02), mat('CLM_Ceil', 0x2a2a2e, .3, .7), rt)
    for k in range(6): box(f'duct{k}', (14, .4, .4), (0, -4 + k * 1.6, H - .4), mat('CLM_Duct', 0x8a8a90, .7, .4), rt)
    wm = mat('CLM_Wall', 0x6a6e78, 0, .8)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), []), ('w_w', (X0, Y0), (X0, Y1), []), ('w_e', (X1, Y0), (X1, Y1), []), ('w_s', (X0, Y0), (X1, Y0), [(-6.0, -4.0, 0, 2.4)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    ply = mat('CLM_Ply', 0xffffff, 0, .7, tex=_tex('clm_ply2.jpg', (512, 512), ply_fn))
    glows = []
    # north wall: vertical + 30 degree overhang + slab
    segs = [('vert', -5.5, 3.5, 0.0, 0xe83a3a), ('over', -1.5, 4.2, .45, 0x3a78e6), ('slab', 2.5, 3.6, -.22, 0x46b45a)]
    for nm, x, w, tilt, pc in segs:
        wn = node(f'wall_{nm}', rt, (x, Y1 - (.25 if tilt >= 0 else 1.4), 0), (tilt, 0, 0))
        plane_uv(f'wall_{nm}_p', w, H - .1, (0, 0, (H - .1) / 2), ply, wn)
        box(f'wall_{nm}_frame', (w, .2, H - .1), (0, .12, (H - .1) / 2), mat('CLM_Back', 0x1a1a1e, 0, .8), wn)
        holds_on(f'n{nm}', wn, w, H - .3, rr, 70, pc, glows)
    # west wall: a big roof cave
    wn = node('wall_west', rt, (X0 + .2, 0, 0), (0, 0, -PI / 2))
    plane_uv('wall_west_p', 9.6, H - .1, (0, 0, (H - .1) / 2), ply, wn)
    holds_on('nw', wn, 9.6, H - .3, rr, 80, 0xf0a028, glows)
    roof = node('roof', rt, (X0 + 1.8, 0, 3.6), (0, -.25, 0))
    box('roof_b', (3.2, 5.0, .15), (0, 0, 0), ply, roof)
    for k in range(30):
        c = HOLD_COLS[k % 8]
        sphere(f'roof_h{k}', rr.uniform(.05, .09), (rr.uniform(-1.4, 1.4), rr.uniform(-2.3, 2.3), -.1), mat(f'CLM_Hold{c:06x}', c, 0, .55), roof, 8, 5, scale=(1.2, .9, .6))
    # crash mats
    for nm, loc, sz in (('mat_n', (-1, Y1 - 2.0, .2), (12.6, 3.4, .4)), ('mat_w', (X0 + 2.2, -.8, .2), (3.6, 7.0, .4))):
        rbox(nm, sz, loc, mat('CLM_Mat', 0x1a3a8a, 0, .8), rt, .08)
    for k in range(5): box(f'mat_seam{k}', (.03, 3.4, .41), (-6.5 + k * 2.8, Y1 - 2.0, .2), mat('CLM_Seam', 0x0a1a4a, 0, .8), rt)
    # chalk station
    ch = node('chalk_st', rt, (2.5, -2.8, 0))
    box('ch_tbl', (1.2, .6, .9), (0, 0, .45), mat('CLM_Desk', 0xe8e4dc, 0, .5), ch)
    for k in range(3): lathe(f'ch_bkt{k}', [(.0, 0), (.12, 0), (.14, .2)], (-.4 + k * .4, 0, .9), mat('CLM_Bucket', (0x3a78e6, 0xe83a3a, 0x202020)[k], 0, .5), ch, 14, close_top=False)
    for k in range(3): cyl(f'ch_pow{k}', .12, .02, (-.4 + k * .4, 0, 1.05), mat('CLM_Chalk', 0xf8f8f6, 0, .95), ch, 14)
    puff = node('chalk_puff', ch, (0, 0, 1.2))
    for k in range(8): sphere(f'puff{k}', .15, (rr.uniform(-.2, .2), rr.uniform(-.2, .2), rr.uniform(0, .4)), mat('CLM_Puff', 0xffffff, 0, 1, alpha=.25), puff, 8, 5)
    puff.scale = OFF
    # shoe rack + benches
    rk = node('shoe_rack', rt, (X1 - .4, -3.0, 0), (0, 0, -PI / 2))
    box('rk_b', (2.0, .4, 1.4), (0, 0, .7), M_walnut(), rk)
    for r in range(4):
        box(f'rk_sh{r}', (1.96, .38, .02), (0, -.01, .2 + r * .35), mat('CLM_Shelf', 0xc8a878, 0, .6), rk)
        for c in range(6):
            sc = rr.choice((0xe83a3a, 0x202020, 0xf0a028, 0x3a78e6, 0x46b45a))
            rbox(f'rk_shoe{r}{c}', (.12, .25, .08), (-.8 + c * .32, -.02, .25 + r * .35), mat(f'CLM_Shoe{sc:06x}', sc, 0, .6), rk, .03)
    for k in range(2):
        bn = node(f'bench{k}', rt, (-1 + k * 4, -1.0, 0))
        box(f'bn{k}_s', (2.4, .45, .06), (0, 0, .45), M_walnut(), bn)
        for sx in (-1, 1): box(f'bn{k}_l{sx}', (.06, .4, .45), (sx * 1.1, 0, .225), M_satin(), bn)
    # front desk + grade board
    dk = node('desk', rt, (-4.0, -4.0, 0))
    rbox('dk_c', (2.6, .7, 1.05), (0, 0, .525), mat('CLM_Desk', 0xe8e4dc, 0, .5), dk, .03)
    box('dk_top', (2.7, .8, .04), (0, 0, 1.07), M_walnut(), dk)
    box('dk_pos', (.35, .25, .25), (.6, 0, 1.2), M_blackgloss(), dk)
    sign('dk_logo', ['KURO 클라이밍'], 1.6, .3, (0, -.36, .75), (240, 236, 226), (30, 60, 140), dk, fs=80, emit=0, res=(560, 110))
    gb = node('gradeboard', rt, (-1.0, Y0 + .1, 2.4), (0, 0, PI))
    box('gb_f', (2.4, .05, 1.6), (0, .03, 0), M_blackmatte(), gb)
    gbs = []
    for v in range(2):
        vn = node(f'gbv{v}', gb)
        plane_uv(f'gbp{v}', 2.3, 1.5, (0, -.01 - .002 * v, 0), mat(f'CLM_Grade{v}', 0xffffff, 0, .5, tex=_tex(f'clm_grade{v}.jpg', (640, 420), grade_fn(v)), emit=0xffffff, emit_tex=True, emit_s=.8), vn)
        if v: vn.scale = OFF
        gbs.append((vn, v))
    # campus board + hangboards on the east wall
    cb = node('campus', rt, (X1 - .2, 2.0, 1.8), (0, 0, PI / 2))
    box('cb_b', (1.2, .05, 2.4), (0, 0, 0), M_walnut(), cb, rot=(.2, 0, 0))
    for k in range(10): box(f'cb_r{k}', (1.1, .05, .03), (0, -.05 - .02 * k, -1.0 + k * .22), mat('CLM_Rung', 0xd8b888, 0, .5), cb, rot=(.2, 0, 0))
    for k in range(2): box(f'hang{k}', (.6, .1, .15), (k * 1.0 - .5 + 1.6, 0, 2.1), M_walnut(), node(f'hb{k}', rt, (X1 - .15, 0, 0), (0, 0, PI / 2)))
    sign('tags', ['V3  V4  V5  V6  V2  V7  V1  V8'], 3.0, .3, (-1.5, Y1 - .55, H - .4), (250, 250, 250), (30, 30, 30), rt, fs=60, emit=.1, res=(900, 90))
    lamps = []
    for k in range(5):
        lp = node(f'lamp{k}', rt, (-5 + k * 2.5, 2.0, H))
        stick(f'lp{k}_c', (0, 0, 0), (0, 0, -1.4), .006, M_blackmatte(), lp, 4)
        lathe(f'lp{k}_sh', [(.04, 0), (.3, -.25), (.32, -.3)], (0, 0, -1.4), mat('CLM_Shade', 0xd8a020, .5, .4, double=True), lp, 18, close_top=False, close_bot=False)
        sphere(f'lp{k}_b', .07, (0, 0, -1.6), glow('CLM_Bulb', 0xfff0d0, 25), lp, 8, 6)
        lamps.append(lp)
    lights = node('lights', rt)
    for k in range(4):
        for j in range(2): box(f'panel{k}{j}', (2.0, .5, .03), (-4.5 + k * 3, -2.5 + j * 4.0, H - .25), glow('CLM_Panel', 0xf4f6ff, 40), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, hd in enumerate(glows):
        clip(hd, 'holds', 'scale', [(0, OFF), (.4 + (i % 7) * .3 + (i // 7) * .08, OFF), (.45 + (i % 7) * .3 + (i // 7) * .08, (1.2, .6, .9)), (D_, (1.2, .6, .9))])
    clip(puff, 'chalk', 'scale', [(0, OFF), (1.0, OFF), (1.1, (.4, .4, .4)), (2.5, (1.6, 1.6, 1.8)), (3.2, OFF), (D_, OFF)])
    for i, lp in enumerate(lamps): clip(lp, 'lamps', 'rotation_euler', [(t / 10, (.04 * math.sin(t / 10 * 1.7 + i), .03 * math.cos(t / 10 * 1.3 + i), 0)) for t in range(61)])
    for vn, v in gbs: clip(vn, 'board', 'scale', [(0, OFF if v else (1, 1, 1)), (3.0, OFF if v else (1, 1, 1)), (3.02, (1, 1, 1) if v else OFF), (D_, (1, 1, 1) if v else OFF)], linear=True)
    return rt

def grass_fn(im, d):
    W, H_ = im.size; rr = random.Random(2453); d.rectangle([0, 0, W, H_], fill=(96, 128, 60))
    for k in range(5000):
        x = rr.randint(0, W); y = rr.randint(0, H_)
        d.line([(x, y), (x + rr.randint(-2, 2), y - rr.randint(3, 9))], fill=rr.choice([(84, 116, 52), (110, 142, 70), (130, 150, 80), (150, 150, 90)]), width=1)

def sea_fn(im, d):
    W, H_ = im.size; rr = random.Random(2454); d.rectangle([0, 0, W, H_], fill=(46, 92, 128))
    for k in range(1600):
        x = rr.randint(0, W); y = rr.randint(0, H_); d.line([(x, y), (x + rr.randint(6, 24), y)], fill=rr.choice([(60, 110, 146), (36, 80, 116), (120, 160, 190)]), width=1)

def turbine(name, parent, loc, rz, rr):
    t = node(name, parent, loc, (0, 0, rz))
    wm = mat('WND_White', 0xf2f2f0, .1, .35)
    lathe(f'{name}_tower', [(.0, 0), (2.2, 0), (2.0, 5), (1.2, 60), (1.0, 70), (0, 70)], (0, 0, 0), wm, t, 24)
    box(f'{name}_nac', (2.6, 7.0, 2.6), (0, -1.0, 71.5), wm, t, rot=(0, 0, 0))
    hub = node(f'{name}_hub', t, (0, -4.8, 71.5))
    sphere(f'{name}_spin', 1.4, (0, -.6, 0), wm, hub, 16, 10, scale=(1, 1.4, 1))
    for b in range(3):
        a = b * 2 * PI / 3
        bl = node(f'{name}_bl{b}', hub, (0, 0, 0), (0, a, 0))
        lathe(f'{name}_blade{b}', [(.0, 0), (1.3, .5), (1.1, 8), (.6, 30), (.15, 42), (0, 42)], (0, -.3, 0), wm, bl, 10)
    bc = sphere(f'{name}_beacon', .35, (0, 1.5, 73.0), glow('WND_Beacon', 0xff2020, 30), t, 8, 6)
    return t, hub, bc

def wind_farm(rt):
    rr = random.Random(2455)
    gm = mat('WND_Grass', 0xffffff, 0, .9, tex=_tex('wnd_grass.jpg', (512, 512), grass_fn))
    # ridge: a long hill made of scaled spheres
    uv_box(box('field', (500, 110, 52), (0, 45, -14), gm, rt), 12.0)
    for k in range(9):
        sphere(f'mound{k}', 40, (-200 + k * 50, 110 + rr.uniform(-10, 10), 0), gm, rt, 32, 12, scale=(1.4, 1.0, .35))
    plane_uv('sea', 2000, 1200, (0, -480, -30), mat('WND_Sea', 0xffffff, .1, .15, tex=_tex('wnd_sea.jpg', (512, 512), sea_fn), coat=.6), rt, rot=(-PI / 2, 0, 0))
    for k in range(10):
        uv_box(box(f'cliff{k}', (62, 10, 43), (-270 + k * 60, -12 + rr.uniform(-2, 1), -9.6), mat('WND_Cliff', 0x8a7a66, 0, .9), rt, rot=(0, 0, rr.uniform(-.08, .08))), 6.0)
    road = mat('WND_Gravel', 0xb0a890, 0, .95)
    for k in range(12):
        x0 = -110 + k * 20; box(f'road{k}', (21, 5, .06), (x0, 6 + 3 * math.sin(k * .5), 12.0), road, rt)
    rotors = []; beacons = []
    for k in range(6):
        x = -100 + k * 42; y = 40 + 12 * math.sin(k * 1.3)
        t, hub, bc = turbine(f'tb{k}', rt, (x, y, 12), rr.uniform(-.15, .15), rr)
        rotors.append((hub, k)); beacons.append((bc, k))
    # substation
    ss = node('substation', rt, (30, 16, 12))
    box('ss_pad', (16, 10, .3), (0, 0, .15), mat('WND_Concrete', 0xb8b4aa, 0, .8), ss)
    for k in range(3): box(f'ss_tr{k}', (2.4, 2.0, 2.6), (-4 + k * 4, 0, 1.6), mat('WND_Trans', 0x6a7a6a, .4, .5), ss)
    for sx in (-1, 1):
        for k in range(9): stick(f'ss_fp{sx}{k}', (-8 + k * 2, sx * 5, .3), (-8 + k * 2, sx * 5, 2.4), .04, M_satin(), ss, 4)
        box(f'ss_fn{sx}', (16, .02, 2.0), (0, sx * 5, 1.3), mat('WND_Mesh', 0x9a9a9a, .7, .4, alpha=.35), ss)
    sign('ss_sign', ['KURO 해안 풍력단지 · 변전소'], 4.0, .6, (0, -5.05, 2.0), (30, 80, 140), (250, 250, 250), ss, fs=60, emit=0, res=(800, 120))
    # pickup
    pk = node('pickup', rt, (10, 6, 12), (0, 0, PI / 2))
    rbox('pk_body', (2.0, 4.8, .8), (0, 0, .85), mat('WND_Truck', 0xf0f0ec, .3, .3, coat=.8), pk, .1)
    rbox('pk_cab', (1.9, 2.2, .8), (0, -.6, 1.6), mat('WND_Truck', 0xf0f0ec, .3, .3, coat=.8), pk, .1)
    box('pk_glass', (1.85, .02, .6), (0, -1.71, 1.6), mat('WND_Glass', 0x203040, .1, .05, coat=1), pk)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'pk_wh{sx}{sy}', .42, .3, (sx * .9 - sx * .15, sy * 1.5, .42), M_blackmatte(), pk, 16, rot=(0, PI / 2, 0))
    # observation deck with coin binoculars
    dk = node('deck', rt, (-30, -4, 11.7))
    box('dk_floor', (8, 5, .2), (0, 0, .3), M_walnut(), dk)
    for sx in (-1, 1): stick(f'dk_rail{sx}', (sx * 4, -2.5, 1.3), (sx * 4, 2.5, 1.3), .05, M_walnut(), dk, 6)
    stick('dk_railf', (-4, -2.5, 1.3), (4, -2.5, 1.3), .05, M_walnut(), dk, 6)
    for k in range(9): stick(f'dk_bal{k}', (-4 + k, -2.5, .4), (-4 + k, -2.5, 1.3), .03, M_walnut(), dk, 5)
    bn = node('binoc', dk, (1.5, -2.0, .4))
    stick('bn_post', (0, 0, 0), (0, 0, 1.1), .06, mat('WND_Binoc', 0x2a6ad0, .4, .4), bn, 8)
    rbox('bn_head', (.4, .5, .3), (0, 0, 1.3), mat('WND_Binoc', 0x2a6ad0, .4, .4), bn, .08)
    for sx in (-1, 1): cyl(f'bn_eye{sx}', .06, .15, (sx * .09, .25, 1.33), M_blackmatte(), bn, 10, rot=(-PI / 2, 0, 0))
    sign('dk_sign', ['KURO 해안 풍력단지  전망대'], 3, .5, (0, -2.55, 1.7), (90, 70, 46), (240, 236, 210), dk, fs=60, emit=0, res=(700, 120))
    grass = []
    for k in range(70):
        gn = node(f'grass{k}', rt, (rr.uniform(-60, 60), rr.uniform(-3, 30), 11.9))
        for j in range(4):
            box(f'gr{k}{j}', (.05, .02, .7), (rr.uniform(-.3, .3), rr.uniform(-.3, .3), .35), mat(f'WND_Blade{j % 2}', (0x8a9a50, 0xb0a868)[j % 2], 0, .8), gn, rot=(rr.uniform(-.3, .3), rr.uniform(-.3, .3), 0))
        grass.append(gn)
    sheep = []
    for k in range(7):
        sp = node(f'sheep{k}', rt, (rr.uniform(-50, -5), rr.uniform(10, 28), 12.0), (0, 0, rr.uniform(0, 2 * PI)))
        sphere(f'sp{k}_b', .55, (0, 0, .8), mat('WND_Wool', 0xf0ece0, 0, .95), sp, 12, 8, scale=(1, 1.5, .9))
        sphere(f'sp{k}_h', .22, (0, -.85, .95), mat('WND_Face', 0x2a2420, 0, .8), sp, 10, 6, scale=(.9, 1.2, 1))
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'sp{k}_l{sx}{sy}', (sx * .25, sy * .45, 0), (sx * .25, sy * .45, .45), .05, mat('WND_Face', 0x2a2420, 0, .8), sp, 5)
        sheep.append((sp, k))
    clouds = node('clouds', rt)
    for k in range(10):
        c = node(f'cloud{k}', clouds, (rr.uniform(-400, 400), rr.uniform(-100, 400), rr.uniform(140, 200)))
        for j in range(5): sphere(f'cl{k}{j}', rr.uniform(14, 24), (j * 16 - 32, rr.uniform(-8, 8), rr.uniform(-4, 6)), mat('WND_Cloud', 0xffffff, 0, 1, alpha=.85), c, 10, 6, scale=(1.4, 1, .6))
    lights = node('lights', rt)
    sphere('sun', 6, (-200, -300, 300), glow('WND_Sun', 0xfff0d8, 3), lights, 10, 6)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for hub, k in rotors: clip(hub, 'rotors', 'rotation_euler', [(0, (0, k * .7, 0)), (D_, (0, k * .7 + 2.4 * PI, 0))], linear=True)
    for bc, k in beacons: clip(bc, 'beacons', 'scale', [(t / 10, (1, 1, 1) if (t // 10) % 2 == 0 else OFF) for t in range(61)], linear=True)
    for i, gn in enumerate(grass): clip(gn, 'grass', 'rotation_euler', [(t / 10, (.15 * math.sin(t / 10 * 2.4 + gn.location.x * .1), .05 * math.cos(t / 10 * 1.9 + i), 0)) for t in range(61)])
    for sp, k in sheep:
        x, y, z = sp.location; a = sp.rotation_euler.z
        dx, dy = math.sin(a) * .5, -math.cos(a) * .5
        clip(sp, 'sheep', 'location', [(t / 10, (x + dx * t / 60 * (k % 3), y + dy * t / 60 * (k % 3), z + .03 * abs(math.sin(t / 10 * 5)) * (k % 3 > 0))) for t in range(61)])
    clip(clouds, 'clouds', 'location', [(0, (0, 0, 0)), (D_, (30, 0, 0))], linear=True)
    return rt

for f in (climbing_gym, wind_farm): f.keep_origin = True
ASSETS = {'ka_set_climbing_gym': climbing_gym, 'ka_set_wind_farm': wind_farm}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
