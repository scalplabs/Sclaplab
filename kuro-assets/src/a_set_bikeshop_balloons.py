"""Sets: a neighbourhood bicycle shop with repair bench, and a hot-air balloon launch field at sunrise.
ka_set_bike_shop: KURO 자전거 (9 x 6 m): rows of road bikes, city bikes and kids' bikes on the floor and hung on wall
  hooks, a repair stand with a bike clamped in it and a spinning wheel, a pegboard of tools, a tyre rack, a counter
  with a till and helmets, an inner-tube tank, a compressor, a roller shutter front opening onto the street, and a
  neon sign.  Clips: 'illuminate', 'wheel' (the wheel on the stand spins), 'shutter' (the shutter rolls up), 'neon'
  (the sign blinks), 'pump' (the compressor hose pumps), 'tube' (bubbles rise in the test tank).
ka_set_balloon_field: KURO 열기구 축제 (150 x 150 m): a grass field with eight hot-air balloons, two inflating on the
  ground, three just lifting and three already high, each with a basket, burner frame and coloured gores; chase
  vans, a ticket tent, flags, and low hills with morning mist.  Clips: 'illuminate', 'rise' (balloons climb and
  drift), 'inflate' (the ground balloons swell up), 'burners' (burner flames flare), 'flags', 'mist'.
All names fictional.  run: python3 a_set_bikeshop_balloons.py [name ...]"""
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

def wheel(name, parent, loc, r, rot=(0, 0, 0), spokes=16):
    w = node(name, parent, loc, rot)
    torus(f'{name}_tyre', r, .018, (0, 0, 0), mat('BKS_Tyre', 0x141414, 0, .7), w, 32, 6, rot=(0, PI / 2, 0))
    torus(f'{name}_rim', r - .02, .008, (0, 0, 0), M_chrome(), w, 32, 4, rot=(0, PI / 2, 0))
    cyl(f'{name}_hub', .02, .08, (-.04, 0, 0), M_chrome(), w, 10, rot=(0, PI / 2, 0))
    for k in range(spokes):
        a = k * 2 * PI / spokes
        stick(f'{name}_sp{k}', (0, 0, 0), (0, (r - .025) * math.cos(a), (r - .025) * math.sin(a)), .0015, M_chrome(), w, 3)
    return w

def bike(name, parent, loc, rz, col, rr, r=.34, kind='road'):
    b = node(name, parent, loc, (0, 0, rz))
    fm = mat(f'BKS_Frame{col:06x}', col, .4, .3, coat=.8)
    wb = r * 2.9
    rear = (0, -wb / 2, r); front = (0, wb / 2, r)
    seat = (0, -wb / 2 + .25, r + .55 * r / .34); head = (0, wb / 2 - .12, r + .5 * r / .34); bb = (0, -wb / 2 + .42, r - .02)
    for a, c in ((rear, seat), (seat, head), (head, bb), (bb, seat), (bb, rear), (head, front)):
        stick(f'{name}_t{a[1]:.2f}{c[1]:.2f}', a, c, .016, fm, b, 6)
    stick(f'{name}_post', seat, (0, seat[1] - .03, seat[2] + .1), .012, M_chrome(), b, 5)
    rbox(f'{name}_saddle', (.08, .24, .04), (0, seat[1] - .02, seat[2] + .12), M_blackmatte(), b, .015)
    stick(f'{name}_stem', head, (0, head[1] + .02, head[2] + .1), .012, M_chrome(), b, 5)
    if kind == 'road':
        torus(f'{name}_bar', .1, .01, (0, head[1] + .1, head[2] + .05), M_blackmatte(), b, 16, 4, rot=(0, PI / 2, 0), arc=PI, a0=-PI / 2)
    else:
        stick(f'{name}_bar', (-.25, head[1] + .02, head[2] + .12), (.25, head[1] + .02, head[2] + .12), .011, M_chrome(), b, 5)
        if kind == 'city':
            rbox(f'{name}_basket', (.3, .25, .2), (0, front[1] + .1, head[2] - .05), mat('BKS_Basket', 0x8a6a3a, 0, .8), b, .02)
    cyl(f'{name}_crank', .09, .02, (.05, bb[1], bb[2]), M_chrome(), b, 18, rot=(0, PI / 2, 0))
    wr = wheel(f'{name}_wr', b, rear, r); wf = wheel(f'{name}_wf', b, front, r)
    return b, wf

def pegboard_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(196, 170, 128))
    for i in range(0, W, 16):
        for j in range(0, H_, 16): d.ellipse([i + 6, j + 6, i + 10, j + 10], fill=(110, 90, 60))

def bike_shop(rt):
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3, 3, 3.0
    rr = random.Random(2471)
    uv_box(box('floor', (9, 6, .04), (0, 0, -.02), mat('BKS_Floor', 0xffffff, 0, .5, tex=_tex('bks_floor.jpg', (512, 512), tile_tex((120, 122, 126), (90, 92, 96), 8)), coat=.3), rt), 1.0)
    box('ceiling', (9, 6, .04), (0, 0, H + .02), mat('BKS_Ceil', 0xe8e8e4, 0, .9), rt)
    wm = mat('BKS_Wall', 0xe6e2d8, 0, .85)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), []), ('w_e', (X1, Y0), (X1, Y1), []), ('w_w', (X0, Y0), (X0, Y1), []), ('w_s', (X0, Y0), (X1, Y0), [(-3.8, 3.8, 0, 2.6)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    plane_uv('street', 14, 6, (0, Y0 - 5, 1.5), mat('BKS_Street', 0x9aa6b0, 0, .8, emit=0xc8d4e0, emit_s=.8), rt)
    shutter = node('shutter', rt, (0, Y0 - .1, 2.6))
    for k in range(26): box(f'sht{k}', (7.6, .04, .1), (0, 0, -k * .1), mat('BKS_Shutter', 0xa8acb0, .6, .4), shutter)
    box('sht_box', (7.8, .3, .3), (0, Y0 - .15, 2.75), mat('BKS_Shutter', 0xa8acb0, .6, .4), rt)
    wheels_spin = []
    cols = (0xd82a2a, 0x2a5ad8, 0x202020, 0xf0f0f0, 0x2aa85a, 0xf0a028, 0x6a2ad8, 0xe8e0c8)
    for k in range(7):
        bk, wf = bike(f'flbike{k}', rt, (-3.6 + k * 1.05, .3 + (k % 2) * .4, 0), PI / 2 * 0 + .05 * (k % 3), cols[k], rr, r=.34 if k < 5 else .25, kind=('road', 'city', 'road', 'mtb', 'city', 'kids', 'kids')[k])
        bk.rotation_euler = (0, 0, 0)
    # wall-hung bikes on the north wall
    for k in range(5):
        bk, wf = bike(f'wbike{k}', rt, (-3.6 + k * 1.3, Y1 - .25, .9), 0, cols[(k + 3) % 8], rr, kind='road')
        bk.rotation_euler = (PI / 2 - .05, 0, 0)
        bk.location = (-3.6 + k * 1.3, Y1 - .35, 1.3)
        stick(f'hook{k}', (-3.6 + k * 1.3, Y1 - .08, 1.9), (-3.6 + k * 1.3, Y1 - .4, 1.85), .01, M_chrome(), rt, 4)
    # repair stand with clamped bike
    rs = node('stand', rt, (2.8, -1.6, 0))
    for k in range(3): stick(f'rs_leg{k}', (0, 0, .02), (.45 * math.cos(k * 2.1), .45 * math.sin(k * 2.1), 0), .02, mat('BKS_Stand', 0x2a7ad8, .4, .4), rs, 5)
    stick('rs_post', (0, 0, 0), (0, 0, 1.25), .025, mat('BKS_Stand', 0x2a7ad8, .4, .4), rs, 6)
    box('rs_clamp', (.1, .15, .12), (0, 0, 1.3), M_blackmatte(), rs)
    bk, wf = bike('stbike', rs, (0, 0, .78), 0, 0xf0f0f0, rr, kind='road')
    wheels_spin.append(wf)
    # pegboard tool wall on east
    plane_uv('pegboard', 2.4, 1.2, (X1 - .09, -.8, 1.6), mat('BKS_Peg', 0xffffff, 0, .7, tex=_tex('bks_peg.jpg', (512, 256), pegboard_fn)), rt, rot=(0, 0, -PI / 2))
    for k in range(14):
        y = -1.9 + (k % 7) * .35; z = 1.25 + (k // 7) * .5
        if k % 3 == 0: torus(f'tool{k}', .05, .01, (X1 - .12, y, z), M_chrome(), rt, 12, 4, rot=(0, PI / 2, 0))
        else: box(f'tool{k}', (.02, .04, .25), (X1 - .12, y, z), (M_chrome() if k % 2 else mat('BKS_Grip', 0xd82a2a, 0, .5)), rt)
    # tyre rack
    for k in range(6): torus(f'tyrerack{k}', .32, .025, (X1 - .4, 1.6, .4 + k * .08), mat('BKS_Tyre', 0x141414, 0, .7), rt, 24, 6)
    # counter
    ct = node('counter', rt, (-3.0, -1.9, 0), (0, 0, PI / 2))
    rbox('ct_b', (1.8, .6, 1.0), (0, 0, .5), mat('BKS_Counter', 0x2a2a30, .2, .5), ct, .02)
    box('ct_top', (1.9, .7, .04), (0, 0, 1.02), M_walnut(), ct)
    rbox('ct_till', (.35, .3, .2), (-.5, 0, 1.15), M_blackgloss(), ct, .02)
    for k in range(3): sphere(f'helmet{k}', .1, (.1 + k * .3, .05, 1.16), mat(f'BKS_Helm{k}', (0xd82a2a, 0xf0f0f0, 0x2a5ad8)[k], .2, .3, coat=.8), ct, 14, 8, scale=(1, 1.3, .8))
    # test tank + compressor
    tk = node('tank', rt, (1.0, -2.4, 0))
    box('tk_stand', (.7, .4, .7), (0, 0, .35), M_satin(), tk)
    box('tk_water', (.6, .35, .3), (0, 0, .86), mat('BKS_Water', 0x6aa8c8, 0, .05, alpha=.5, coat=1), tk)
    bub = node('bubbles', tk, (0, 0, .72))
    for k in range(8): sphere(f'bub{k}', .015, (rr.uniform(-.2, .2), rr.uniform(-.1, .1), k * .03), mat('BKS_Bub', 0xffffff, 0, .1, alpha=.6), bub, 8, 5)
    cp = node('compressor', rt, (3.8, 2.2, 0))
    cyl('cp_tank', .22, .6, (0, 0, .3), mat('BKS_Comp', 0xd82a2a, .3, .4), cp, 18, rot=(0, PI / 2, 0))
    hose = node('hose', cp, (0, 0, .55))
    for k in range(8): torus(f'hs{k}', .12, .008, (0, 0, k * .02), mat('BKS_Hose', 0xf0c020, 0, .5), hose, 16, 4)
    sign('neon', ['KURO 자전거  수리·판매'], 3.6, .5, (0, Y1 - .1, 2.55), (20, 20, 24), (120, 230, 255), rt, fs=90, emit=1.2, res=(1000, 140))
    neon = node('neon_glow', rt)
    box('neon_tube', (3.4, .02, .02), (0, Y1 - .12, 2.3), glow('BKS_Neon', 0x78e6ff, 30), neon)
    lights = node('lights', rt)
    for k in range(3):
        for j in range(2): box(f'tube{k}{j}', (1.5, .12, .03), (-3 + k * 3, -1.2 + j * 2.4, H - .03), glow('BKS_Tube', 0xfff6e8, 25), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for w in wheels_spin: clip(w, 'wheel', 'rotation_euler', [(0, (0, 0, 0)), (D_, (-12 * PI, 0, 0))], linear=True)
    clip(shutter, 'shutter', 'scale', [(0, (1, 1, 1)), (.6, (1, 1, 1)), (2.5, (1, 1, .05)), (D_, (1, 1, .05))])
    clip(neon, 'neon', 'scale', [(t / 10, (1, 1, 1) if (t % 9) not in (3, 4) else OFF) for t in range(61)], linear=True)
    clip(hose, 'pump', 'scale', [(t / 10, (1, 1, 1 + .4 * abs(math.sin(t / 10 * 3)))) for t in range(61)])
    clip(bub, 'tube', 'location', [(t / 10, (0, 0, .72 + .12 * ((t % 10) / 10))) for t in range(61)], linear=True)
    return rt

def gore_fn(cols):
    def fn(im, d):
        W, H_ = im.size; n = len(cols)
        for i in range(24):
            d.rectangle([i * W // 24, 0, (i + 1) * W // 24, H_], fill=cols[i % n])
        for j in range(4): d.rectangle([0, int(H_ * (.15 + j * .2)), W, int(H_ * (.15 + j * .2)) + 6], fill=(250, 250, 250))
    return fn

BALLOON_COLS = (
    [(220, 40, 40), (250, 200, 40)], [(40, 90, 200), (250, 250, 250)], [(40, 170, 90), (250, 220, 60), (230, 90, 30)],
    [(150, 60, 190), (250, 140, 190)], [(250, 120, 30), (30, 30, 40)], [(30, 160, 200), (250, 250, 250), (220, 40, 40)],
    [(250, 220, 60), (230, 90, 30)], [(220, 40, 40), (250, 250, 250), (40, 90, 200)])

def balloon(name, parent, loc, i, R=7.5):
    b = node(name, parent, loc)
    env = node(f'{name}_env', b, (0, 0, 0))
    m = mat(f'HAB_Env{i}', 0xffffff, 0, .55, tex=_tex(f'hab_env{i}.jpg', (512, 256), gore_fn(BALLOON_COLS[i])))
    prof = [(1.6, 0), (3.0, 2.0), (5.5, 5.5), (R, 9.5), (R * .97, 12.5), (R * .8, 15.5), (R * .45, 17.8), (0, 18.6)]
    ob = lathe(f'{name}_shell', prof, (0, 0, 5.0), m, env, 24, close_bot=False)
    uv_cyl(ob, 1.0)
    for k in range(12):
        a = k * PI / 6
        stick(f'{name}_rope{k}', (1.6 * math.cos(a), 1.6 * math.sin(a), 5.0), (.55 * math.cos(a), .55 * math.sin(a), 1.4), .015, M_blackmatte(), env, 3)
    rbox(f'{name}_basket', (1.2, 1.2, 1.1), (0, 0, .55), mat('HAB_Basket', 0x8a6a3a, 0, .85), b, .06)
    box(f'{name}_frame', (1.2, 1.2, .06), (0, 0, 1.4), M_satin(), b)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'{name}_fp{sx}{sy}', (sx * .55, sy * .55, 1.1), (sx * .3, sy * .3, 2.0), .02, M_satin(), b, 4)
    cyl(f'{name}_burner', .25, .3, (0, 0, 2.0), M_chrome(), b, 14)
    fl = node(f'{name}_flame', b, (0, 0, 2.3))
    lathe(f'{name}_fl', [(.2, 0), (.28, .4), (.15, 1.0), (0, 1.4)], (0, 0, 0), glow('HAB_Flame', 0xffa030, 30), fl, 12)
    return b, env, fl

def balloon_field(rt):
    rr = random.Random(2472)
    gm = mat('HAB_Grass', 0x6a8a40, 0, .9)
    uv_box(box('field', (400, 400, .1), (0, 0, -.05), gm, rt), 6.0)
    for k in range(9):
        sphere(f'hill{k}', rr.uniform(60, 90), (-300 + k * 75, 260 + rr.uniform(-20, 20), -40), mat('HAB_Hill', (0x4a6a3a, 0x5a7a44)[k % 2], 0, .9), rt, 24, 12, scale=(1.5, 1, .55))
    mist = node('mist', rt)
    for k in range(16): sphere(f'mist{k}', rr.uniform(18, 30), (rr.uniform(-250, 250), rr.uniform(160, 240), 4), mat('HAB_Mist', 0xf4f0ec, 0, 1, alpha=.05), mist, 10, 6, scale=(2.5, 1.2, .25))
    rise = []; infl = []; flames = []
    spots = [(-30, 10, 0, 'inflate'), (25, 20, 0, 'inflate'), (-8, 40, 0, 'lift'), (40, 55, 0, 'lift'), (-45, 60, 0, 'lift'),
             (-20, 120, 45, 'high'), (30, 150, 70, 'high'), (70, 110, 35, 'high')]
    for i, (x, y, z, st) in enumerate(spots):
        b, env, fl = balloon(f'bal{i}', rt, (x, y, z), i)
        flames.append((fl, i))
        if st == 'inflate':
            inf = node(f'bal{i}_inf', b)
            env.parent = inf
            env.rotation_euler = (0, PI / 2, 0); env.location = (-4, 0, 4.1); env.scale = (.55, 1, 1)
            infl.append((inf, i))
            fan = node(f'fan{i}', rt, (x - 8, y, 0))
            cyl(f'fan{i}_r', 1.0, .5, (0, 0, 1.0), M_blackmatte(), fan, 18, rot=(0, PI / 2, 0))
            box(f'fan{i}_b', (.6, 1.2, .3), (0, 0, .15), mat('HAB_Fan', 0xd82a2a, .3, .4), fan)
        else:
            rise.append((b, i, st))
    # ticket tent + flags + vans
    tn = node('tent', rt, (-60, -20, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'tn_p{sx}{sy}', (sx * 3, sy * 2, 0), (sx * 3, sy * 2, 2.4), .05, M_satin(), tn, 5)
    for sy in (-1, 1): box(f'tn_roof{sy}', (6.4, 2.3, .05), (0, sy * 1.05, 2.8), mat('HAB_Tent', 0xf0f0ea, 0, .7, double=True), tn, rot=(sy * .4, 0, 0))
    box('tn_table', (4, .8, .8), (0, -1.6, .4), mat('HAB_Table', 0x2a4a8a, 0, .6), tn)
    sign('tn_sign', ['KURO 열기구 축제 · 탑승권'], 4.5, .6, (0, -2.2, 2.2), (250, 250, 246), (220, 60, 40), tn, fs=70, emit=0, res=(900, 120))
    flags = []
    for k in range(10):
        fp = node(f'flag{k}', rt, (-80 + k * 18, -30, 0))
        stick(f'fp{k}', (0, 0, 0), (0, 0, 5), .04, M_satin(), fp, 5)
        fg = node(f'fg{k}', fp, (0, 0, 4.4))
        box(f'fgc{k}', (.02, 1.4, .9), (0, .7, 0), mat(f'HAB_Flag{k % 4}', (0xd82a2a, 0xf0c020, 0x2a6ad8, 0x2aa85a)[k % 4], 0, .7, double=True), fg)
        flags.append((fg, k))
    for k in range(3):
        vn = node(f'van{k}', rt, (60 + k * 6, -10, 0), (0, 0, .2))
        rbox(f'van{k}_b', (2.0, 5.0, 2.0), (0, 0, 1.3), mat('HAB_Van', (0xf0f0ec, 0x2a4a8a, 0xd82a2a)[k], .3, .3, coat=.8), vn, .15)
        box(f'van{k}_w', (1.9, .02, .7), (0, -2.51, 1.8), mat('HAB_Glass', 0x203040, .1, .05, coat=1), vn)
        for sx in (-1, 1):
            for sy in (-1, 1): cyl(f'van{k}_wh{sx}{sy}', .38, .25, (sx * .9, sy * 1.6, .38), M_blackmatte(), vn, 14, rot=(0, PI / 2, 0))
        box(f'van{k}_trl', (2.0, 3.0, 1.2), (0, 4.2, .9), mat('HAB_Trailer', 0x6a6a6a, .3, .5), vn)
    lights = node('lights', rt)
    sphere('sun', 10, (-260, 400, 45), glow('HAB_Sun', 0xffc080, 6), lights, 12, 8)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for b, i, st in rise:
        x, y, z = b.location; climb = 5 if st == 'lift' else 3
        clip(b, 'rise', 'location', [(t / 10, (x + .6 * t / 10, y + .3 * t / 10, z + climb * t / 10 * (1 if st == 'lift' else .5))) for t in range(61)])
    for env, i in infl: clip(env, 'inflate', 'scale', [(0, (1, .7, .35)), (D_, (1, 1, 1))])
    for fl, i in flames: clip(fl, 'burners', 'scale', [(t / 10, (1, 1, 1) if ((t + i * 3) % 12) < 4 else OFF) for t in range(61)], linear=True)
    for fg, k in flags: clip(fg, 'flags', 'rotation_euler', [(t / 10, (0, 0, .3 * math.sin(t / 10 * 3 + k))) for t in range(61)])
    clip(mist, 'mist', 'location', [(0, (0, 0, 0)), (D_, (12, 0, 1))], linear=True)
    return rt

for f in (bike_shop, balloon_field): f.keep_origin = True
# the bike shop was rebuilt at hero quality in a_set_bike_shop_hq.py (same asset name); this first version is kept as code only
ASSETS = {'ka_set_balloon_field': balloon_field}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
