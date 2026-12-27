"""Sets: a seaside sea-salt farm (salt pans), and a mountain-top telescope dome at night.
ka_set_salt_farm: KURO 천일염 염전 (80 x 60 m): a grid of shallow mirror-like evaporation pans with clay dikes, white
  salt heaps being raked, wooden salt storage sheds with slatted walls, a wooden water wheel feeding brine, a hand
  cart and wooden rakes, a narrow plank path, mudflats and the sea beyond, and reed beds.  Clips: 'illuminate',
  'wheel' (the water wheel turns), 'rake' (a rake pushes salt back and forth), 'heaps' (salt heaps grow), 'reeds'
  (reeds sway), 'shimmer' (the pan water shimmers).
ka_set_telescope_dome: KURO 천문대 (12 m dome room): a round observatory room under a ribbed white dome with a
  sliding slit, a big reflecting telescope on a fork mount on a concrete pier, a red-lit control desk with monitors
  showing a star field and a galaxy, star charts on the walls, a spiral stair to a gallery, a step ladder, and the
  night sky full of stars seen through the slit.  Clips: 'illuminate', 'slit' (the dome slit opens), 'dome' (the
  dome turns), 'scope' (the telescope tilts and slews), 'screens' (the monitors change), 'meteor' (a meteor crosses).
All names fictional.  run: python3 a_set_saltfarm_telescope.py [name ...]"""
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

def mud_fn(im, d):
    W, H_ = im.size; rr = random.Random(2461); d.rectangle([0, 0, W, H_], fill=(120, 104, 86))
    for k in range(1400):
        x = rr.randint(0, W); y = rr.randint(0, H_); r = rr.randint(2, 14)
        d.ellipse([x - r, y - r // 2, x + r, y + r // 2], fill=rr.choice([(108, 94, 78), (134, 118, 98), (98, 86, 72), (140, 130, 116)]))

def plank_fn(im, d):
    W, H_ = im.size; rr = random.Random(2462)
    for i in range(8):
        c = rr.choice([(120, 96, 70), (108, 86, 62), (132, 106, 78)])
        d.rectangle([0, i * H_ // 8, W, (i + 1) * H_ // 8 - 3], fill=c)
        for k in range(30): x = rr.randint(0, W); d.line([(x, i * H_ // 8), (x + rr.randint(20, 80), i * H_ // 8 + rr.randint(0, H_ // 8))], fill=(90, 72, 52), width=1)

def salt_farm(rt):
    rr = random.Random(2463)
    md = mat('SLT_Mud', 0xffffff, 0, .9, tex=_tex('slt_mud.jpg', (512, 512), mud_fn))
    uv_box(box('ground', (300, 300, .1), (0, 0, -.05), md, rt), 6.0)
    plane_uv('sea', 1200, 600, (0, -420, -.3), mat('SLT_Sea', 0x4a7088, .2, .08, coat=.8), rt, rot=(-PI / 2, 0, 0))
    pans = []
    pw, pd = 9.0, 6.0
    for r in range(5):
        for c in range(6):
            x = -27 + c * (pw + 1.0); y = -14 + r * (pd + 1.0)
            tone = (0xb8c4cc, 0xc4ccd0, 0xd0d4d4, 0xdcdedc, 0xe8e8e4)[r]
            p = box(f'pan{r}{c}', (pw, pd, .02), (x, y, .03), mat(f'SLT_Pan{r}', tone, .3, .04, coat=1), rt)
            pans.append(p)
            box(f'pan{r}{c}_bed', (pw, pd, .01), (x, y, .01), mat(f'SLT_Bed{r}', (0x5a5a58, 0x6a6864, 0x7a7874, 0x9a9894, 0xc8c6c2)[r], 0, .4), rt)
    for r in range(6): box(f'dike_x{r}', (62, .9, .22), (0, -17.5 + r * 7.0, .11), mat('SLT_Dike', 0x8a7a62, 0, .9), rt)
    for c in range(7): box(f'dike_y{c}', (.9, 36, .24), (-32 + c * 10.0, 0, .12), mat('SLT_Dike', 0x8a7a62, 0, .9), rt)
    # plank path along the middle dike
    pl = mat('SLT_Plank', 0xffffff, 0, .8, tex=_tex('slt_plank.jpg', (512, 256), plank_fn))
    plane_uv('plank', .6, 36, (-2, 0, .23), pl, rt, rot=(-PI / 2, 0, 0))
    heaps = []
    sm = mat('SLT_Salt', 0xf8f8f4, 0, .7, coat=.2)
    for k in range(12):
        r = 4; c = k % 6; x = -27 + c * (pw + 1.0) + rr.uniform(-2.5, 2.5); y = -14 + r * (pd + 1.0) + rr.uniform(-1.5, 1.5)
        h = lathe(f'heap{k}', [(.0, .5), (.35, .4), (.7, .15), (.85, .0)], (x, y, .04), sm, rt, 16)
        heaps.append(h)
    # salt sheds
    for k in range(4):
        sh = node(f'shed{k}', rt, (-26 + k * 15, 24, 0))
        box(f'sh{k}_floor', (10, 6, .3), (0, 0, .15), M_walnut(), sh)
        for i in range(25): box(f'sh{k}_slat{i}', (.3, .08, 3.2), (-4.8 + i * .4, -3, 1.9), mat('SLT_Wood', 0x5a4632, 0, .85), sh)
        for i in range(25): box(f'sh{k}_slatb{i}', (.3, .08, 3.2), (-4.8 + i * .4, 3, 1.9), mat('SLT_Wood', 0x5a4632, 0, .85), sh)
        for sx in (-1, 1): box(f'sh{k}_end{sx}', (.08, 6, 3.2), (sx * 5, 0, 1.9), mat('SLT_Wood', 0x5a4632, 0, .85), sh)
        for sy in (-1, 1): box(f'sh{k}_roof{sy}', (10.6, 3.5, .1), (0, sy * 1.55, 4.0), mat('SLT_Roof', 0x3a4048, .4, .5), sh, rot=(sy * .45, 0, 0))
        box(f'sh{k}_door', (2.2, .1, 2.4), (0, -3.05, 1.5), mat('SLT_Door', 0x6a5236, 0, .8), sh)
        sign(f'sh{k}_sign', [f'KURO 천일염 {k + 1}창고'], 2.8, .45, (0, -3.1, 3.2), (240, 236, 220), (40, 60, 120), sh, fs=60, emit=0, res=(620, 100))
    # water wheel
    wh_ = node('wheel_base', rt, (34, -10, 0))
    for sy in (-1, 1): box(f'wb_post{sy}', (.25, .25, 2.2), (0, sy * .6, 1.1), M_walnut(), wh_)
    wheel = node('wheel', wh_, (0, 0, 1.8), (0, 0, 0))
    torus('wh_rim', 1.5, .06, (0, 0, 0), M_walnut(), wheel, 32, 6, rot=(PI / 2, 0, 0))
    for k in range(12):
        a = k * PI / 6
        box(f'wh_pad{k}', (.9, .5, .05), (1.4 * math.cos(a), 0, 1.4 * math.sin(a)), M_walnut(), wheel, rot=(0, -a, 0))
        stick(f'wh_sp{k}', (0, 0, 0), (1.5 * math.cos(a), 0, 1.5 * math.sin(a)), .03, M_walnut(), wheel, 4)
    box('wh_trough', (4, .5, .3), (-2.2, 0, .3), M_walnut(), wh_)
    # cart + rake worker spot
    ct = node('cart', rt, (-2, 3.5, .23), (0, 0, PI / 2))
    box('ct_bed', (1.0, 1.6, .4), (0, 0, .6), M_walnut(), ct)
    cyl('ct_wh', .35, .08, (0, .4, .35), M_blackmatte(), ct, 14, rot=(0, PI / 2, 0))
    for sx in (-1, 1): stick(f'ct_h{sx}', (sx * .4, -.8, .7), (sx * .4, -1.8, .9), .03, M_walnut(), ct, 5)
    lathe('ct_salt', [(.0, .3), (.45, .2), (.5, .0)], (0, 0, .8), sm, ct, 14)
    rake = node('rake', rt, (-12, 14.5, .05))
    stick('rk_h', (0, 0, 1.3), (0, -1.6, .05), .025, M_walnut(), rake, 5)
    box('rk_head', (1.2, .06, .12), (0, -1.6, .08), M_walnut(), rake)
    for k in range(3):
        rk = node(f'rakes{k}', rt, (-20 + k * .3, 21.2, 0))
        stick(f'rks{k}', (0, 0, 0), (0, .1, 2.0), .02, M_walnut(), rk, 4)
        box(f'rksh{k}', (.6, .05, .1), (0, .1, 2.0), M_walnut(), rk)
    reeds = []
    for k in range(40):
        rd = node(f'reed{k}', rt, (rr.uniform(-40, 40), rr.uniform(-22, -19), 0))
        for j in range(5):
            stick(f'rd{k}{j}', (0, 0, 0), (rr.uniform(-.3, .3), rr.uniform(-.3, .3), rr.uniform(1.2, 2.0)), .012, mat('SLT_Reed', 0xb8a060, 0, .8), rd, 3)
        reeds.append(rd)
    sign('farm_sign', ['KURO 천일염 염전'], 4, .8, (0, -19.5, 1.8), (250, 250, 246), (40, 60, 120), rt, fs=110, emit=0, res=(800, 160))
    stick('fs_post0', (-1.6, -19.45, 0), (-1.6, -19.45, 1.4), .06, M_walnut(), rt, 6)
    stick('fs_post1', (1.6, -19.45, 0), (1.6, -19.45, 1.4), .06, M_walnut(), rt, 6)
    lights = node('lights', rt)
    sphere('sun', 4, (-80, -200, 120), glow('SLT_Sun', 0xfff0d8, 3), lights, 10, 6)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(wheel, 'wheel', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 2 * PI, 0))], linear=True)
    clip(rake, 'rake', 'location', [(t / 10, (-12, 14.5 + .6 * math.sin(t / 10 * 2.0), .05)) for t in range(61)])
    for i, h in enumerate(heaps): clip(h, 'heaps', 'scale', [(0, (.4, .4, .3)), (D_, (1.0 + .1 * (i % 3), 1.0 + .1 * (i % 3), 1.0 + .2 * (i % 2)))])
    for i, rd in enumerate(reeds): clip(rd, 'reeds', 'rotation_euler', [(t / 10, (.12 * math.sin(t / 10 * 2.2 + rd.location.x * .2), .04 * math.cos(t / 10 * 1.7 + i), 0)) for t in range(61)])
    for i, p in enumerate(pans): clip(p, 'shimmer', 'location', [(t / 10, (p.location.x, p.location.y, .03 + .004 * math.sin(t / 10 * 3 + i))) for t in range(61)])
    return rt

def sky_fn(im, d):
    W, H_ = im.size; rr = random.Random(2464)
    for y in range(H_):
        c = int(6 + 18 * y / H_); d.line([(0, y), (W, y)], fill=(c // 2, c // 2, c + 8))
    for k in range(1200):
        x = rr.randint(0, W); y = rr.randint(0, H_); b = rr.randint(120, 255); r = rr.choice([0, 0, 0, 1, 1, 2])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(b, b, min(255, b + 20)))
    for k in range(900):
        x = int(W * .3 + rr.gauss(0, W * .08) + y * 0); y = rr.randint(0, H_)
        d.point((int(W * .25 + y * .5 + rr.gauss(0, 30)), y), fill=(90, 90, 110))

def scr_fn(v):
    def fn(im, d):
        W, H_ = im.size; rr = random.Random(2465 + v); d.rectangle([0, 0, W, H_], fill=(4, 4, 8))
        if v == 0:
            for k in range(400):
                x = rr.randint(0, W); y = rr.randint(0, H_); b = rr.randint(80, 255); d.point((x, y), fill=(b, b, b))
            d.ellipse([W / 2 - 30, H_ / 2 - 30, W / 2 + 30, H_ / 2 + 30], outline=(0, 255, 120), width=2)
        else:
            for k in range(2400):
                a = rr.uniform(0, 6 * PI); r = a * 12 + rr.gauss(0, 8)
                for s in (0, PI):
                    x = W / 2 + r * math.cos(a + s); y = H_ / 2 + r * .6 * math.sin(a + s)
                    b = max(40, 255 - int(r)); d.point((x, y), fill=(b, int(b * .85), int(b * .7)))
        f = ImageFont.truetype(FK, 22)
        d.text((10, 8), ('KURO 천문대  · 관측 대상 M' + str(31 + v * 20)), fill=(255, 80, 60), font=f)
        d.text((10, H_ - 32), f'노출 {30 + v * 90}s  · 적위 +41°', fill=(255, 80, 60), font=f)
    return fn

def shell(name, R, a0, a1, m, parent, nu=40, nv=12):
    """a piece of hemisphere between azimuths a0..a1 (no caps), open slit where it is missing"""
    verts, faces = [], []
    for j in range(nv + 1):
        el = j / nv * PI / 2 * .999
        for i in range(nu + 1):
            a = a0 + (a1 - a0) * i / nu
            verts.append((R * math.cos(el) * math.cos(a), R * math.cos(el) * math.sin(a), R * math.sin(el)))
    for j in range(nv):
        for i in range(nu):
            p = j * (nu + 1) + i
            faces.append((p, p + 1, p + nu + 2, p + nu + 1))
    ob = mesh_obj(name, verts, faces, m, parent, smooth=True)
    return ob

def telescope_dome(rt):
    R, H = 6.0, 3.2
    rr = random.Random(2466)
    cyl('floor', R, .06, (0, 0, -.06), mat('TSD_Floor', 0x5a5a60, 0, .6), rt, 48)
    lathe('drum', [(R, 0), (R, H)], (0, 0, 0), mat('TSD_Drum', 0x9a9aa0, .2, .6, double=True), rt, 48, close_top=False, close_bot=False)
    dome = node('dome', rt, (0, 0, H))
    dm = mat('TSD_Dome', 0xe8e8ea, .3, .45, double=True)
    SL = .22   # half-width of the slit in radians of azimuth
    shell('dome_shell', R, SL, 2 * PI - SL, dm, dome, 56)
    for k in range(1, 15):
        a0 = SL + k * (2 * PI - 2 * SL) / 15
        stick(f'rib{k}', (R * .99 * math.cos(a0), R * .99 * math.sin(a0), 0), (R * .7 * math.cos(a0), R * .7 * math.sin(a0), R * .7), .05, mat('TSD_Rib', 0x6a6a70, .6, .4), dome, 4)
    slit = node('slit', dome)
    shell('shutter', R * .985, -SL - .02, SL + .02, mat('TSD_Shutter', 0xcfd0d4, .3, .45, double=True), slit, 10)
    # night sky seen through the slit
    sky = mat('TSD_Sky', 0xffffff, 0, 1, tex=_tex('tsd_sky.jpg', (1024, 512), sky_fn), emit=0xffffff, emit_tex=True, emit_s=1.2, double=True)
    sphere('skydome', 60, (0, 0, 0), sky, rt, 32, 16)
    # telescope
    pier = node('pier', rt)
    cyl('pier_c', .7, 1.4, (0, 0, 0), mat('TSD_Concrete', 0xb0aca4, 0, .8), pier, 24)
    mount = node('mount', pier, (0, 0, 1.4))
    cyl('mt_base', .65, .25, (0, 0, 0), mat('TSD_Mount', 0x2a3a6a, .5, .35), mount, 24)
    for sx in (-1, 1): box(f'mt_fork{sx}', (.18, .5, 1.6), (sx * .8, 0, 1.0), mat('TSD_Mount', 0x2a3a6a, .5, .35), mount)
    box('mt_bridge', (1.8, .5, .2), (0, 0, .3), mat('TSD_Mount', 0x2a3a6a, .5, .35), mount)
    tube = node('tube', mount, (0, 0, 1.6), (.6, 0, 0))
    for sx in (-1, 1): cyl(f'tb_axle{sx}', .1, .15, (sx * .72, 0, 0), M_chrome(), tube, 12, rot=(0, PI / 2 * sx, 0))
    for k in range(8):
        a = k * PI / 4
        stick(f'tb_truss{k}', (.55 * math.cos(a), .55 * math.sin(a) * .0 + .55 * math.sin(a), -1.0), (.55 * math.cos(a + .4), .55 * math.sin(a + .4), 2.4), .03, M_blackmatte(), tube, 5)
    torus('tb_top', .58, .06, (0, 0, 2.4), M_blackmatte(), tube, 32, 6)
    cyl('tb_mirror', .6, .4, (0, 0, -1.2), mat('TSD_Cell', 0xf0f0f0, .2, .4), tube, 32)
    cyl('tb_glass', .55, .02, (0, 0, -.79), M_chrome(), tube, 32)
    cyl('tb_finder', .08, 1.0, (.68, 0, 1.0), M_satin(), tube, 12)
    cyl('tb_cam', .15, .3, (0, 0, -1.6), M_blackmatte(), tube, 16)
    # control desk with red light
    dk = node('desk', rt, (-3.2, -3.4, 0), (0, 0, PI - .75))
    box('dk_t', (2.2, .8, .05), (0, 0, .76), M_walnut(), dk)
    for sx in (-1, 1): box(f'dk_l{sx}', (.05, .7, .76), (sx * 1.05, 0, .38), M_satin(), dk)
    scrs = []
    for k in range(2):
        mn = node(f'mon{k}', dk, (-.5 + k * 1.0, .15, .78))
        box(f'mn{k}_s', (.7, .04, .45), (0, 0, .35), M_blackgloss(), mn)
        for v in range(2):
            vn = node(f'mn{k}v{v}', mn)
            plane_uv(f'mn{k}p{v}', .66, .4, (0, -.025 - .002 * v, .35), mat(f'TSD_Scr{k}{v}', 0xffffff, 0, .4, tex=_tex(f'tsd_scr{(k + v) % 2}.jpg', (400, 240), scr_fn((k + v) % 2)), emit=0xffffff, emit_tex=True, emit_s=1.0), vn)
            if v: vn.scale = OFF
            scrs.append((vn, v))
    box('dk_kbd', (.5, .18, .02), (0, -.15, .79), M_blackmatte(), dk)
    lathe('dk_mug', [(.0, 0), (.04, 0), (.045, .1)], (.8, -.1, .78), mat('TSD_Mug', 0xd83a3a, 0, .4), dk, 10, close_top=False)
    ch = node('chair', dk, (0, -.7, 0))
    box('ch_s', (.5, .5, .08), (0, 0, .5), M_blackmatte(), ch)
    box('ch_b', (.5, .06, .6), (0, .25, .85), M_blackmatte(), ch)
    stick('ch_p', (0, 0, 0), (0, 0, .5), .03, M_chrome(), ch, 6)
    for k in range(3):
        a = k * 2 * PI / 3 + .4
        plane_uv(f'chart{k}', 1.2, .9, (R * .97 * math.cos(a), R * .97 * math.sin(a), 1.6), mat(f'TSD_Chart{k}', 0x1a2a4a, 0, .7, emit=0x2a3a6a, emit_s=.3), rt, rot=(0, 0, a + PI / 2))
    # spiral stair to a gallery
    st = node('stair', rt, (3.6, 2.8, 0))
    stick('st_pole', (0, 0, 0), (0, 0, 2.4), .06, M_satin(), st, 8)
    for k in range(12):
        a = k * .5
        box(f'st_t{k}', (.8, .3, .04), (.4 * math.cos(a), .4 * math.sin(a), .2 + k * .2), mat('TSD_Step', 0x4a4a50, .5, .5), st, rot=(0, 0, a))
    gal = lathe('gallery', [(R - .9, 2.4), (R - .01, 2.4), (R - .01, 2.46), (R - .9, 2.46), (R - .9, 2.4)], (0, 0, 0), mat('TSD_Gal', 0x4a4a50, .5, .5), rt, 48, close_top=False, close_bot=False)
    torus('gal_rail', R - .9, .025, (0, 0, 3.0), M_satin(), rt, 48, 5)
    for k in range(24): stick(f'gal_bal{k}', ((R - .9) * math.cos(k * PI / 12), (R - .9) * math.sin(k * PI / 12), 2.46), ((R - .9) * math.cos(k * PI / 12), (R - .9) * math.sin(k * PI / 12), 3.0), .015, M_satin(), rt, 4)
    ld = node('ladder', rt, (1.4, -1.6, 0), (0, 0, .3))
    for sx in (-1, 1): stick(f'ld_r{sx}', (sx * .25, 0, 0), (sx * .2, .4, 1.8), .025, M_satin(), ld, 5)
    for k in range(5): box(f'ld_s{k}', (.45, .15, .03), (0, .1 + k * .07, .3 + k * .33), M_satin(), ld)
    sign('dome_sign', ['KURO 천문대  주망원경 1m'], 2.0, .35, (0, -R + .05, 2.2), (30, 30, 36), (255, 90, 70), rt, fs=60, emit=.6, res=(700, 120))
    meteor = node('meteor', rt, (-20, 30, 40))
    stick('mt_tail', (0, 0, 0), (6, -2, 2), .08, glow('TSD_Meteor', 0xf0f4ff, 15), meteor, 6)
    lights = node('lights', rt)
    for k in range(6):
        a = k * PI / 3
        sphere(f'red{k}', .06, (R * .95 * math.cos(a), R * .95 * math.sin(a), .4), glow('TSD_Red', 0xff2a1a, 30), lights, 8, 6)
    box('desk_lamp', (.4, .1, .05), (-3.4, -3.6, 1.6), glow('TSD_Red', 0xff2a1a, 30), lights)
    wl = node('worklights', rt)
    for k in range(4):
        a = k * PI / 2 + PI / 4
        sphere(f'work{k}', .15, (R * .9 * math.cos(a), R * .9 * math.sin(a), H - .2), glow('TSD_Work', 0xc8d4ff, 220), wl, 8, 6)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(slit, 'slit', 'rotation_euler', [(0, (0, 0, 0)), (.8, (0, 0, 0)), (2.6, (0, 0, -PI / 6)), (D_, (0, 0, -PI / 6))])
    clip(dome, 'dome', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, .5))])
    clip(tube, 'scope', 'rotation_euler', [(0, (.6, 0, 0)), (2.5, (.35, 0, 0)), (D_, (.35, 0, 0))])
    clip(mount, 'scope', 'rotation_euler', [(0, (0, 0, 0)), (2.5, (0, 0, .5)), (D_, (0, 0, .5))])
    for vn, v in scrs: clip(vn, 'screens', 'scale', [(0, OFF if v else (1, 1, 1)), (3.0, OFF if v else (1, 1, 1)), (3.02, (1, 1, 1) if v else OFF), (D_, (1, 1, 1) if v else OFF)], linear=True)
    clip(meteor, 'meteor', 'location', [(0, (-50, 30, 70)), (2.0, (-50, 30, 70)), (2.8, (10, 20, 30)), (2.85, (60, 0, -80)), (D_, (60, 0, -80))])
    return rt

for f in (salt_farm, telescope_dome): f.keep_origin = True
ASSETS = {'ka_set_salt_farm': salt_farm, 'ka_set_telescope_dome': telescope_dome}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
