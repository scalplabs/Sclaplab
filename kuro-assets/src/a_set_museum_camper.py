"""Sets: a natural history museum hall, and the inside of a camper van at a lakeside.
ka_set_museum_hall: KURO 자연사박물관 (24 x 16 m): a tall hall with a big dinosaur skeleton on a plinth, a whale
  skeleton hanging from the ceiling, glass display cases of fossils and minerals, information panels, a mezzanine
  balcony with railings, skylights, benches and rope barriers.  Clips: 'illuminate', 'whale' (the whale skeleton
  sways on its cables), 'spot' (the plinth spotlights sweep), 'screens' (the info screens change).
ka_set_camper_interior: KURO 캠핑카 (2.3 x 6 m interior + outside): a camper van cabin with a dinette table and
  bench seats, a kitchenette with a sink and two-ring hob, a bed over the back, overhead lockers, fairy lights,
  window blinds, the driver's cab ahead, and outside a lake, an awning, camp chairs and a fire bowl.  Clips:
  'illuminate', 'kettle' (the kettle steams), 'fairy' (the fairy lights twinkle), 'fire' (the fire flickers),
  'blinds' (a blind rolls up).
All names fictional.  run: python3 a_set_museum_camper.py [name ...]"""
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

def info_fn(v):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(20, 28, 34))
        f = ImageFont.truetype(FK, 26); fb = ImageFont.truetype(FK, 40)
        t, body = (('백악기의 거인', ['몸길이 약 12m', '약 6,800만 년 전', '긴 꼬리로 균형을 잡던 공룡']),
                   ('바다의 포유류', ['몸길이 약 18m', '하루 4톤의 크릴 섭취', '가장 큰 동물']))[v]
        d.text((24, 24), t, fill=(240, 210, 120), font=fb)
        for i, b in enumerate(body): d.text((24, 100 + i * 44), '· ' + b, fill=(220, 226, 230), font=f)
        d.rectangle([W - 200, 30, W - 30, 200], outline=(240, 210, 120), width=3)
    return fn

BONE = None

def dino(parent, loc):
    bm = mat('NHM_Bone', 0xd8ccb0, 0, .6)
    g = node('dino', parent, loc)
    # spine as a chain of vertebra spheres along a curve: tail (+y) to neck (-y)
    pts = []
    for k in range(44):
        u = k / 43; y = 6 - 12 * u
        z = 3.2 + 1.0 * math.sin(u * PI) - (1.4 if u < .25 else 0) * (1 - u / .25) + (.8 * (u - .8) / .2 if u > .8 else 0)
        pts.append((0, y, z))
    for k, p in enumerate(pts):
        r = .08 + .14 * math.sin(min(1, k / 43 * 1.2) * PI) * (0 if k > 40 else 1) + .04
        sphere(f'vert{k}', r, p, bm, g, 8, 6, scale=(1, .8, 1.1))
        if 10 < k < 30: stick(f'spine{k}', p, (p[0], p[1] + .05, p[2] + .35), .025, bm, g, 4)
    for k in range(10):
        p = pts[14 + k]
        for sx in (-1, 1):
            a0 = (p[0], p[1], p[2]); a1 = (sx * .7, p[1] - .05, p[2] - .6); a2 = (sx * .35, p[1] - .1, p[2] - 1.3)
            stick(f'rib{k}{sx}a', a0, a1, .03, bm, g, 4); stick(f'rib{k}{sx}b', a1, a2, .025, bm, g, 4)
    hp = pts[12]
    sk = node('skull', g, (0, pts[-1][1] - .4, pts[-1][2] + .1))
    rbox('sk_cran', (.55, 1.3, .6), (0, -.3, 0), bm, sk, .15)
    rbox('sk_jaw', (.45, 1.1, .2), (0, -.4, -.4), bm, sk, .08)
    for k in range(8):
        for sx in (-1, 1): lathe(f'tooth{k}{sx}', [(.02, 0), (0, -.09)], (sx * .2, -.85 + k * .1, -.27), mat('NHM_Tooth', 0xf0e8d8, 0, .5), sk, 5)
    for sx in (-1, 1): sphere(f'eye{sx}', .09, (sx * .25, -.1, .12), mat('NHM_Socket', 0x1a1612, 0, .8), sk, 8, 6)
    for sx in (-1, 1):
        hip = (sx * .4, hp[1], hp[2] - .2)
        knee = (sx * .55, hp[1] - .6, 1.6); ankle = (sx * .5, hp[1] + .2, .5); toe = (sx * .5, hp[1] - .6, .05)
        sphere(f'pelvis{sx}', .3, hip, bm, g, 10, 8, scale=(.6, 1.4, 1))
        stick(f'femur{sx}', hip, knee, .12, bm, g, 8); stick(f'tibia{sx}', knee, ankle, .09, bm, g, 8); stick(f'foot{sx}', ankle, toe, .07, bm, g, 6)
        for t in range(3): stick(f'toe{sx}{t}', toe, (toe[0] + (t - 1) * .15, toe[1] - .35, 0), .03, bm, g, 4)
        sh = pts[30]
        el = (sx * .45, sh[1] - .3, sh[2] - .7); wr = (sx * .4, sh[1] - .6, sh[2] - .9)
        stick(f'arm{sx}', (sx * .2, sh[1], sh[2] - .3), el, .04, bm, g, 5); stick(f'fore{sx}', el, wr, .03, bm, g, 5)
    for k, (x, y) in enumerate(((.0, -1.2), (.0, 1.6))): stick(f'support{k}', (x, y, .6), (x, y, pts[int((y + 6) / 12 * 43)][2] - .15), .03, M_satin(), g, 5)
    return g

def museum_hall(rt):
    X0, X1, Y0, Y1, H = -12, 12, -8, 8, 11
    rr = random.Random(2411)
    uv_box(box('floor', (24, 16, .04), (0, 0, -.02), mat('NHM_Floor', 0xffffff, 0, .25, tex=_tex('nhm_floor.jpg', (512, 512), tile_tex((214, 206, 192), (170, 162, 150), 4)), coat=.6), rt), 1.0)
    box('ceiling', (24, 16, .04), (0, 0, H + .02), mat('NHM_Ceil', 0xe8e4dc, 0, .8), rt)
    wm = mat('NHM_Wall', 0xe0d8c8, 0, .8)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), []), ('w_e', (X1, Y0), (X1, Y1), []), ('w_w', (X0, Y0), (X0, Y1), []), ('w_s', (X0, Y0), (X1, Y0), [(10, 14, 0, 4)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.3)
    for k in range(3):
        box(f'skylight{k}', (4, 3, .05), (-7 + k * 7, 0, H - .02), glow('NHM_Sky', 0xf4f8ff, 6), rt)
        for sx in (-1, 1): box(f'skyframe{k}{sx}', (.1, 3, .1), (-7 + k * 7 + sx * 2, 0, H - .06), M_blackmatte(), rt)
    # mezzanine along the north wall
    box('mezz', (24, 3.4, .3), (0, Y1 - 1.7, 5.2), mat('NHM_Mezz', 0xd8d0c0, 0, .7), rt)
    for k in range(13): stick(f'mz_post{k}', (-12 + k * 2, Y1 - 3.4, 5.35), (-12 + k * 2, Y1 - 3.4, 6.4), .03, M_chrome(), rt, 6)
    stick('mz_rail', (-12, Y1 - 3.4, 6.4), (12, Y1 - 3.4, 6.4), .04, M_chrome(), rt, 6)
    box('mz_glass', (24, .02, 1.0), (0, Y1 - 3.4, 5.9), mat('NHM_Glass', 0xd8e4e8, 0, .03, alpha=.15), rt)
    for k in range(6): stick(f'mz_col{k}', (-10 + k * 4, Y1 - 3.3, 0), (-10 + k * 4, Y1 - 3.3, 5.1), .2, mat('NHM_Col', 0xe8e4dc, 0, .6), rt, 12)
    # plinth + dinosaur
    box('plinth', (5, 14, .6), (-3, -.5, .3), mat('NHM_Plinth', 0x3a3632, 0, .5), rt)
    sign('plinth_lbl', ['KURO 공룡 · 백악기 골격'], 3.2, .35, (-3, -7.52, .35), (58, 54, 50), (240, 210, 120), rt, fs=60, emit=.2, res=(800, 90))
    dino(rt, (-3, -.5, .6))
    # whale skeleton hanging
    wh = node('whale', rt, (6, 0, 8.5))
    bm = mat('NHM_Bone', 0xd8ccb0, 0, .6)
    for k in range(40):
        u = k / 39; y = 7 - 14 * u
        sphere(f'wv{k}', .1 + .14 * math.sin(u * PI), (0, y, .3 * math.sin(u * PI * 1.3)), bm, wh, 8, 6)
        if 8 < k < 26:
            for sx in (-1, 1):
                pts = [(0, y, .3 * math.sin(u * PI * 1.3))] + [(sx * 1.0 * math.sin(a), y, -1.0 * (1 - math.cos(a))) for a in (.6, 1.2, 1.8)]
                for j in range(3): stick(f'wr{k}{sx}{j}', pts[j], pts[j + 1], .03, bm, wh, 4)
    rbox('wh_skull', (1.6, 3.0, .6), (0, -8.2, .1), bm, wh, .25)
    rbox('wh_jaw', (1.8, 3.2, .2), (0, -8.3, -.5), bm, wh, .08)
    for sx in (-1, 1): box(f'wh_fin{sx}', (1.6, .5, .1), (sx * 1.4, -4.5, -.8), bm, wh, rot=(0, sx * .5, sx * .4))
    box('wh_fluke', (3.2, .8, .1), (0, 7.4, 0), bm, wh)
    for k, y in enumerate((-6, 0, 5)): stick(f'wh_cable{k}', (0, y, .2), (0, y, H - 8.5), .008, M_satin(), wh, 3)
    # display cases along walls
    for k in range(4):
        cs = node(f'case{k}', rt, (X0 + .8, -6 + k * 3.2, 0), (0, 0, PI / 2))
        box(f'cs{k}_base', (2.2, .8, .9), (0, 0, .45), mat('NHM_Case', 0x2a2a2e, .2, .4), cs)
        box(f'cs{k}_glass', (2.2, .8, 1.0), (0, 0, 1.4), mat('NHM_Glass', 0xd8e4e8, 0, .03, alpha=.15), cs)
        box(f'cs{k}_light', (2.1, .7, .02), (0, 0, 1.9), glow('NHM_CaseL', 0xfff4e0, 6), cs)
        for j in range(4):
            x = -.75 + j * .5
            if k % 2:
                for c in range(5): sphere(f'mn{k}{j}{c}', .04 + c * .01, (x + rr.uniform(-.1, .1), rr.uniform(-.1, .1), .95 + c * .03), mat(f'NHM_Min{(j + c) % 4}', (0x8a5ac8, 0x5ac8a8, 0xd8b040, 0xe8e8f0)[(j + c) % 4], .3, .1, coat=1), cs, 6, 4, scale=(1, 1, 1.6))
            else:
                torus(f'amm{k}{j}', .12, .04, (x, 0, 1.05), mat('NHM_Fossil', 0x8a7a62, 0, .7), cs, 16, 6, rot=(PI / 2, 0, 0))
                sphere(f'ammc{k}{j}', .07, (x, 0, 1.05), mat('NHM_Fossil', 0x8a7a62, 0, .7), cs, 8, 6, scale=(1, .4, 1))
    screens = []
    for k in range(2):
        sc = node(f'info{k}', rt, (X1 - .16, -3 + k * 6, 2.0), (0, 0, -PI / 2))
        for v in range(2):
            vn = node(f'iv{k}{v}', sc)
            plane_uv(f'ip{k}{v}', 2.4, 1.35, (0, -.004 * v, 0), mat(f'NHM_Info{v}', 0xffffff, 0, .4, tex=_tex(f'nhm_info{v}.jpg', (640, 360), info_fn(v)), emit=0xffffff, emit_tex=True, emit_s=1.2), vn)
            if v != k % 2: vn.scale = OFF
            screens.append((vn, v != k % 2))
    for k in range(3):
        bn = node(f'bench{k}', rt, (4 + k * 3, -6, 0))
        box(f'bn{k}', (2.0, .5, .08), (0, 0, .45), M_walnut(), bn)
        for sx in (-1, 1): box(f'bn{k}_l{sx}', (.08, .45, .42), (sx * .9, 0, .21), M_satin(), bn)
    for k in range(8):
        a = k * 2 * PI / 8
        x = -3 + 3.4 * math.cos(a); y = -.5 + 8.0 * math.sin(a)
        stick(f'stan{k}', (x, y, 0), (x, y, .95), .03, M_chrome(), rt, 6)
    sign('hall_sign', ['KURO 자연사박물관  공룡의 시대'], 8, .9, (0, Y1 - .16, 8.5), (40, 36, 32), (240, 210, 120), rt, fs=70, emit=.3, res=(1200, 130))
    spots = []
    for k, (x, y) in enumerate(((-6, -8), (0, -8), (-3, 7))):
        sp = node(f'spot{k}', rt, (x, y + (.4 if y < 0 else -3.8), 5))
        cyl(f'sp{k}_can', .15, .4, (0, 0, -.2), M_blackmatte(), sp, 12)
        lathe(f'sp{k}_beam', [(.12, 0), (1.4, -6)], (0, 0, -.2), mat('NHM_Beam', 0xfff4d8, 0, 1, alpha=.04, emit=0xfff4d8, emit_s=.15), sp, 14, close_top=False, close_bot=False).rotation_euler = (.5 if y < 0 else -.4, 0, 0)
        spots.append(sp)
    lights = node('lights', rt)
    for k in range(4): box(f'track{k}', (5, .15, .1), (-9 + k * 6, -4, H - .3), glow('NHM_Track', 0xfff4e0, 8), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(wh, 'whale', 'rotation_euler', [(t / 10, (.015 * math.sin(t / 10 * .9), .02 * math.sin(t / 10 * .7), .03 * math.sin(t / 10 * .5))) for t in range(61)])
    for i, sp in enumerate(spots): clip(sp, 'spot', 'rotation_euler', [(t / 10, (0, 0, .3 * math.sin(t / 10 * .8 + i))) for t in range(61)])
    for vn, hidden in screens: clip(vn, 'screens', 'scale', [(0, OFF if hidden else (1, 1, 1)), (3.0, OFF if hidden else (1, 1, 1)), (3.02, (1, 1, 1) if hidden else OFF), (D_, (1, 1, 1) if hidden else OFF)], linear=True)
    return rt

def lake_fn(im, d):
    W, H_ = im.size; rr = random.Random(2412)
    for y in range(H_):
        u = y / H_; d.line([(0, y), (W, y)], fill=(int(60 + 60 * u), int(90 + 50 * u), int(120 + 40 * u)))
    for k in range(600):
        x = rr.randint(0, W); y = rr.randint(0, H_); d.line([(x, y), (x + rr.randint(8, 30), y)], fill=(170, 190, 200), width=1)

def camper_interior(rt):
    rr = random.Random(2413)
    W2, L2, H = 1.15, 3.0, 2.0
    uv_box(box('ground', (50, 40, .1), (0, 0, -.05), mat('RVC_Grass', 0x4a7a32, 0, .9), rt), 3.0)
    plane_uv('lake', 120, 40, (0, -30, .01), mat('RVC_Lake', 0xffffff, .2, .05, tex=_tex('rvc_lake.jpg', (512, 256), lake_fn), coat=1), rt, rot=(-PI / 2, 0, 0))
    for k in range(9): sphere(f'hill{k}', 1, (-60 + k * 15, -52, 0), mat('RVC_Hill', 0x3a5a3a, 0, .9), rt, 14, 8, scale=(12, 6, rr.uniform(8, 14)))
    van = node('van', rt, (0, 0, .5), (0, 0, PI / 2))
    shell = mat('RVC_Shell', 0xf4f2ec, .1, .4, coat=.6)
    inner = mat('RVC_Inner', 0xe8dcc4, 0, .7)
    box('v_floor', (2.3, 6.0, .1), (0, 0, 0), mat('RVC_Floor', 0x8a6a48, 0, .5, coat=.4), van)
    box('v_roof', (2.4, 6.1, .08), (0, 0, H + .04), shell, van)
    box('v_ceil', (2.3, 6.0, .02), (0, 0, H - .01), inner, van)
    for sx in (-1, 1):
        wall(f'v_side{sx}', (sx * W2, -L2), (sx * W2, L2), van, [(1.2, 2.4, .9, 1.5), (3.6, 4.6, .9, 1.5)] if sx < 0 else [(.6, 1.4, .3, 1.9), (2.4, 3.6, .9, 1.5)], z1=H, m=inner, t=.06)
    wall('v_back', (-W2, L2), (W2, L2), van, [(.7, 1.6, 1.1, 1.6)], z1=H, m=inner, t=.06)
    box('v_outer_skin_l', (.02, 6.0, 2.0), (-W2 - .04, 0, 1.0), shell, van) if False else None
    box('v_stripe', (2.42, 6.02, .12), (0, 0, .5), mat('RVC_Stripe', 0x2a6a8a, .2, .4), van) if False else None
    # door on +x side (opening .6..1.4 from -L2)
    for k in range(2):
        g = box(f'v_win_glass{k}', (.02, 1.0 if k == 0 else 1.2, .6), (-W2, -L2 + 1.8 + k * 2.3, 1.2), mat('RVC_Glass', 0xc8d8e0, 0, .05, alpha=.2), van)
    blinds = []
    for k in range(2):
        bl = node(f'blind{k}', van, (-W2 + .05, -L2 + 1.8 + k * 2.3, 1.5))
        box(f'bl{k}', (.01, 1.0 if k == 0 else 1.2, .6), (0, 0, -.3), mat('RVC_Blind', 0xd8ccb0, 0, .9), bl)
        blinds.append(bl)
    # dinette at front-left
    dn = node('dinette', van, (-.45, -1.2, 0))
    box('dn_table', (.7, .9, .04), (0, 0, .72), M_walnut(), dn)
    stick('dn_leg', (0, 0, 0), (0, 0, .72), .03, M_satin(), dn, 6)
    for sy in (-1, 1):
        rbox(f'dn_seat{sy}', (.8, .5, .42), (0, sy * .75, .21), mat('RVC_Cushion', 0x3a5a6a, 0, .8), dn, .05)
        rbox(f'dn_back{sy}', (.8, .12, .5), (0, sy * 1.0, .68), mat('RVC_Cushion', 0x3a5a6a, 0, .8), dn, .05)
    for k in range(2): lathe(f'mug{k}', [(.0, 0), (.04, 0), (.04, .09)], (-.1 + k * .2, -.1 + k * .15, .74), mat(f'RVC_Mug{k}', (0xe8302a, 0xf0f0ec)[k], 0, .3, coat=.6), dn, 12, close_top=False)
    box('dn_map', (.4, .3, .002), (.1, .15, .741), mat('RVC_Map', 0xe8dcb0, 0, .7), dn, rot=(0, 0, .3))
    # kitchenette on the right
    kt = node('kitchen', van, (.72, -.4, 0))
    box('kt_b', (.7, 1.4, .88), (0, 0, .44), mat('RVC_Cab', 0xc8b89a, 0, .5), kt)
    box('kt_top', (.72, 1.42, .04), (0, 0, .9), mat('RVC_Top', 0xe8e4dc, 0, .3), kt)
    lathe('kt_sink', [(.0, -.12), (.17, -.12), (.18, 0)], (0, .35, .92), M_chrome(), kt, 16, close_top=False)
    stick('kt_tap', (.15, .35, .92), (.08, .35, 1.12), .012, M_chrome(), kt, 6)
    for k in range(2): torus(f'kt_hob{k}', .08, .012, (0, -.15 - k * .3, .925), M_blackmatte(), kt, 16, 4)
    kettle = node('kettle', kt, (0, -.15, .93))
    lathe('kt_kettle', [(.0, 0), (.09, 0), (.1, .1), (.06, .17), (.0, .18)], (0, 0, 0), mat('RVC_Kettle', 0x2a8a7a, .3, .3, coat=.6), kettle, 16)
    stick('kt_spout', (.08, 0, .08), (.16, 0, .16), .012, mat('RVC_Kettle', 0x2a8a7a, .3, .3), kettle, 5)
    steam = node('steam', kettle, (.17, 0, .18))
    for k in range(6): sphere(f'stm{k}', .02 + k * .012, (k * .01, 0, k * .05), mat('RVC_Steam', 0xf0f0f0, 0, .9, alpha=.2), steam, 6, 4)
    for k in range(3): box(f'locker{k}', (.4, .9, .4), (sx * 0 + (-.9 if k < 2 else .9), -1.6 + k * 1.2 if k < 2 else 0, 1.75), mat('RVC_Cab', 0xc8b89a, 0, .5), van)
    # bed at the back
    box('bed_base', (2.2, 1.9, .5), (0, 1.95, .25), mat('RVC_Cab', 0xc8b89a, 0, .5), van)
    rbox('mattress', (2.1, 1.85, .18), (0, 1.95, .6), mat('RVC_Sheet', 0xf0ece4, 0, .8), van, .05)
    rbox('duvet', (2.0, 1.2, .1), (0, 2.2, .73), mat('RVC_Duvet', 0xd8a050, 0, .9), van, .05)
    for sx in (-1, 1): rbox(f'pillow{sx}', (.5, .35, .12), (sx * .5, 2.7, .78), mat('RVC_Sheet', 0xf0ece4, 0, .8), van, .05)
    fairy = node('fairy', van)
    for k in range(28):
        u = k / 27; sphere(f'fl{k}', .018, (-W2 + .08 + (2 * W2 - .16) * (k % 2), -2.6 + 5.2 * u, H - .1 - .08 * math.sin(u * PI * 6)), glow('RVC_Fairy', 0xffd890, 12), fairy, 6, 4)
    # cab ahead
    box('cab_floor', (2.3, 1.6, .1), (0, -3.8, 0), M_blackmatte(), van)
    for sx in (-1, 1):
        rbox(f'cab_seat{sx}', (.55, .55, .5), (sx * .5, -3.8, .3), mat('RVC_Seat', 0x2a2a2e, 0, .7), van, .06)
        rbox(f'cab_back{sx}', (.55, .15, .7), (sx * .5, -3.5, .85), mat('RVC_Seat', 0x2a2a2e, 0, .7), van, .06)
    box('dash', (2.2, .5, .5), (0, -4.4, .9), M_blackmatte(), van)
    torus('wheel', .18, .025, (-.5, -4.15, 1.1), M_blackmatte(), van, 20, 6, rot=(1.2, 0, 0))
    box('windscreen', (2.2, .02, .8), (0, -4.65, 1.5), mat('RVC_Glass', 0xc8d8e0, 0, .05, alpha=.2), van, rot=(.35, 0, 0))
    box('cab_roof', (2.3, 1.6, .08), (0, -3.8, H + .04), shell, van)
    for sx in (-1, 1): box(f'cab_side{sx}', (.06, 1.6, 1.0), (sx * W2, -3.8, .5), shell, van)
    for sx in (-1, 1):
        for sy in (-4.0, 2.0): torus(f'tyre{sx}{sy}', .35, .14, (sx * 1.1, sy, -.2), M_blackmatte(), van, 16, 6, rot=(0, PI / 2, 0))
    # outside: awning on +x side, chairs, fire bowl
    aw = box('awning', (2.0, 3.0, .03), (W2 + 1.0, -.4, 2.1), mat('RVC_Awning', 0x2a6a8a, 0, .7), van, rot=(0, -.15, 0))
    for sy in (-1, 1): stick(f'aw_pole{sy}', (W2 + 2.0, -.4 + sy * 1.5, -.5), (W2 + 2.0, -.4 + sy * 1.5, 2.0), .02, M_satin(), van, 5)
    for k in range(2):
        ch = node(f'campchair{k}', rt, (-2.8 + k * 1.2, 2.6 + k * .2, 0), (0, 0, PI + .3 * (k * 2 - 1)))
        box(f'cc{k}_seat', (.5, .45, .02), (0, 0, .42), mat('RVC_Chair', (0x3a6a3a, 0xd8602a)[k], 0, .8), ch, rot=(.15, 0, 0))
        box(f'cc{k}_back', (.5, .02, .5), (0, .22, .7), mat('RVC_Chair', (0x3a6a3a, 0xd8602a)[k], 0, .8), ch, rot=(-.2, 0, 0))
        for sx in (-1, 1): stick(f'cc{k}_l{sx}', (sx * .25, -.2, 0), (sx * .25, .2, .45), .012, M_satin(), ch, 4); stick(f'cc{k}_m{sx}', (sx * .25, .2, 0), (sx * .25, -.2, .45), .012, M_satin(), ch, 4)
    fb = node('firebowl', rt, (-2.2, 4.3, 0))
    lathe('fb_bowl', [(.0, .25), (.35, .3), (.45, .45)], (0, 0, 0), M_blackmatte(), fb, 16, close_top=False)
    for k in range(3): stick(f'fb_leg{k}', (.3 * math.cos(k * 2.1), .3 * math.sin(k * 2.1), 0), (.2 * math.cos(k * 2.1), .2 * math.sin(k * 2.1), .3), .02, M_blackmatte(), fb, 4)
    fire = node('fire', fb, (0, 0, .4))
    for k in range(9): lathe(f'flame{k}', [(.06, 0), (.0, .3 + .1 * (k % 3))], (rr.uniform(-.12, .12), rr.uniform(-.12, .12), 0), glow(f'RVC_Fire{k % 3}', (0xff7a20, 0xffb030, 0xff4010)[k % 3], 8), fire, 6)
    for k in range(14):
        x = rr.choice((-1, 1)) * rr.uniform(6, 20); y = rr.uniform(4, 18)
        tr = node(f'pine{k}', rt, (x, y, 0))
        h = rr.uniform(6, 10)
        stick(f'pn{k}_t', (0, 0, 0), (0, 0, h * .3), .18, mat('RVC_Bark', 0x4a3424, 0, .9), tr, 6)
        lathe(f'pn{k}_c', [(1.6, h * .25), (0, h)], (0, 0, 0), mat('RVC_Pine', 0x24442a, 0, .85), tr, 10)
    lights = node('lights', rt)
    box('ceil_lamp', (.6, .3, .02), (0, -.4, 2.45), glow('RVC_Lamp', 0xffe4c0, 10), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(steam, 'kettle', 'scale', [(t / 10, (1 + .3 * math.sin(t / 10 * 3), 1, 1 + .3 * math.sin(t / 10 * 2.3))) for t in range(61)])
    clip(fairy, 'fairy', 'scale', [(t / 10, (1, 1, 1) if t % 7 else (1, 1, .999)) for t in range(61)], linear=True)
    clip(fire, 'fire', 'scale', [(t / 10, (1 + .1 * math.sin(t * 1.7), 1 + .1 * math.cos(t * 1.3), 1 + .3 * math.sin(t * 2.3))) for t in range(61)])
    clip(blinds[0], 'blinds', 'scale', [(0, (1, 1, 1)), (.5, (1, 1, 1)), (2.0, (1, 1, .1)), (D_, (1, 1, .1))])
    return rt

for f in (museum_hall, camper_interior): f.keep_origin = True
ASSETS = {'ka_set_museum_hall': museum_hall, 'ka_set_camper_interior': camper_interior}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
