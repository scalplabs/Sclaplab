"""Sets: a phone booth on a rainy night street and a seaside cliff lookout.
ka_set_phone_booth: KURO동 공중전화 부스 (20 x 12 m street corner): a red glazed phone booth with a wall phone, a
  handset on a cord and a phone book, wet asphalt with puddles, a kerb and pavement, a street lamp, a lit corner
  shop front with a striped awning, a bus shelter, a dropped umbrella and falling rain.  Clips: 'illuminate', 'rain'
  (rain streaks fall), 'handset' (the hanging handset swings), 'flicker' (the street lamp flickers).
ka_set_cliff_lookout: KURO 해안 전망대 (30 x 20 m): a rocky headland with a timber viewing deck and railings, coin
  binoculars, a bench, a sign board, grass tufts, the sea below breaking on rocks, a distant lighthouse and gulls.
  Clips: 'illuminate', 'waves' (the surf heaves), 'wind' (the grass sways), 'gulls' (gulls glide by).
All names fictional.  run: python3 a_set_phonebooth_cliff.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_platform_board import sign, glow, tile_tex, FK
from a_set_fishboat_breakwater import gull

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def phone_booth(rt):
    rr = random.Random(202)
    wet = mat('PB3_Wet2', 0xffffff, 0, .38, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg', coat=.45)
    uv_box(box('road', (24, 8, .04), (0, -5, -.02), wet, rt), 4.0)
    uv_box(box('walk', (24, 6, .16), (0, 2, .06), mat('PB3_Walk', 0xffffff, .05, .2, tex=_tex('pb3_paver.jpg', (512, 512), tile_tex((120, 116, 110), (90, 86, 80), 6)), coat=1), rt), 1.5)
    box('kerb', (24, .25, .2), (0, -1.0, .08), mat('PB3_Kerb', 0x8a8a86, 0, .5, coat=.6), rt)
    for k in range(10):
        cyl(f'puddle{k}', rr.uniform(.3, .9), .004, (rr.uniform(-10, 10), rr.uniform(-7, -1.5), .002), mat('PB3_Puddle', 0x0a0e14, .3, .02, coat=1), rt, 24)
    for q in range(6): box(f'lane{q}', (1.6, .12, .004), (-9 + q * 3.6, -5, .002), mat('PB3_Lane', 0xd8d8d0, 0, .4, coat=1), rt)
    # booth
    bg = node('booth', rt, (0, .6, .14))
    red = mat('PB3_Red', 0xc81a14, .2, .35, coat=.6)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'bth_post{sx}{sy}', (.08, .08, 2.3), (sx * .5, sy * .5, 1.15), red, bg)
    box('bth_roof', (1.15, 1.15, .14), (0, 0, 2.36), red, bg)
    box('bth_base', (1.1, 1.1, .1), (0, 0, .05), red, bg)
    sign('bth_sign', ['공중전화'], .9, .2, (0, -.58, 2.2), (200, 26, 20), (255, 255, 255), bg, res=(360, 80), emit=1.2)
    glass = mat('PB3_Glass', 0xd8e8f0, 0, .03, alpha=.16, transm=.6)
    for sx in (-1, 1): box(f'bth_gl{sx}', (.02, .92, 1.9), (sx * .5, 0, 1.2), glass, bg)
    box('bth_gl_back', (.92, .02, 1.9), (0, .5, 1.2), glass, bg)
    door = node('bth_door', bg, (-.46, -.5, 0))
    box('bth_door_g', (.92, .03, 1.95), (.46, 0, 1.2), glass, door)
    box('bth_door_f', (.94, .05, .06), (.46, 0, 1.7), red, door)
    for k in range(3): box(f'bth_bar{k}', (.92, .03, .03), (0, .49, .6 + k * .6), red, bg)
    rbox('phone', (.26, .12, .4), (0, .42, 1.4), mat('PB3_Phone', 0x2a2c2e, .3, .4), bg, .02)
    box('phone_scr', (.16, .005, .06), (0, .355, 1.52), glow('PB3_PScr', 0x70d0a0, 3), bg)
    for k in range(12): box(f'phone_k{k}', (.03, .01, .025), (-.04 + (k % 3) * .04, .355, 1.32 + (k // 3) * .035), mat('PB3_Key', 0xb8bcc0, .5, .4), bg)
    hs = node('handset', bg, (.12, .35, 1.3))
    stick('cord', (0, 0, 0), (0, 0, -.55), .006, M_blackmatte(), hs, 4)
    rbox('handset_b', (.05, .05, .22), (0, 0, -.62), mat('PB3_Phone', 0x2a2c2e, .3, .4), hs, .02)
    box('book', (.25, .2, .04), (-.2, .38, 1.0), mat('PB3_Book', 0xe8c030, 0, .6), bg)
    box('bth_light', (.4, .1, .02), (0, 0, 2.27), glow('PB3_BthL', 0xf4f8ff, 12), bg)
    # shop front + shelter
    uv_box(box('building', (24, 1.0, 6), (0, 5.5, 3), mat('PB3_Bldg', 0xffffff, 0, .7, tex='stucco_white_col.jpg'), rt), 2.0)
    box('shop_glass', (6, .05, 2.4), (4, 4.97, 1.4), glow('PB3_Shop2', 0xfff4dc, .9), rt)
    sign('shop_sign', ['KURO 마트 24시'], 6, .6, (4, 4.95, 3.0), (30, 120, 60), (255, 255, 255), rt, res=(1500, 150), emit=1.5)
    for k in range(8):
        box(f'awn{k}', (.75, 1.3, .03), (1.35 + k * .75, 4.35, 2.75), mat(f'PB3_Awn{k % 2}', (0x2a8a4a, 0xf4f4f0)[k % 2], 0, .6), rt, rot=(-.35, 0, 0))
    sh = node('shelter', rt, (-7, 1.5, .14))
    for sx in (-1, 1): stick(f'sh_p{sx}', (sx * 1.6, .4, 0), (sx * 1.6, .4, 2.4), .04, M_satin(), sh, 6)
    box('sh_roof', (3.6, 1.4, .08), (0, 0, 2.45), mat('PB3_ShRoof', 0x4a5a6a, .3, .4), sh)
    box('sh_back', (3.2, .03, 1.8), (0, .45, 1.3), glass, sh)
    box('sh_bench', (2.4, .35, .05), (0, .2, .45), M_satin(), sh)
    box('sh_ad', (1.0, .04, 1.6), (1.4, .45, 1.3), glow('PB3_Ad', 0xa8d0f0, 2.5), sh)
    # umbrella dropped
    ug = node('umbrella', rt, (1.8, .4, .45), (0, 1.25, .4))
    lathe('umb_canopy', [(.0, .2), (.4, .1), (.55, 0)], (0, 0, 0), mat('PB3_Umb', 0x1a1a2a, 0, .3, coat=.6, double=True), ug, 16, close_top=False)
    stick('umb_shaft', (0, 0, .2), (0, 0, -.6), .01, M_satin(), ug, 6)
    # lamp
    stick('lamp_pole', (-3, -.6, .14), (-3, -.6, 6.0), .07, mat('PB3_Pole', 0x3a3e44, .5, .4), rt, 8)
    stick('lamp_arm', (-3, -.6, 6.0), (-3, -2.0, 6.2), .05, mat('PB3_Pole', 0x3a3e44, .5, .4), rt, 6)
    lamp = node('lamp', rt, (-3, -2.1, 6.12)); box('lamp_g', (.5, .25, .04), (0, 0, 0), glow('PB3_Lamp', 0xffc070, 60), lamp)
    rain = node('rain', rt)
    drops = []
    for k in range(220):
        d = node(f'drop{k}', rain, (rr.uniform(-10, 10), rr.uniform(-8, 4), rr.uniform(0, 7)))
        box(f'drop{k}_s', (.004, .004, .25), (0, 0, 0), mat('PB3_Drop', 0xc8d8e8, 0, .1, alpha=.35), d)
        drops.append(d)
    lights = node('lights', rt)
    box('amb', (1, 1, .02), (0, -3, 7.5), glow('PB3_Amb', 0x8098c0, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, d in enumerate(drops):
        x0, y0, z0 = d.location; v = 9.0; Hh = 7.2
        zf = lambda t: Hh - (((Hh - z0) + v * t) % Hh)
        ks = [(0, (x0, y0, zf(0)))]; n = 1
        while True:
            tw = (Hh * n - (Hh - z0)) / v
            if tw >= D_: break
            if tw > .003: ks += [(tw - .002, (x0, y0, .02)), (tw, (x0, y0, Hh))]
            n += 1
        ks.append((D_, (x0, y0, zf(D_))))
        clip(d, 'rain', 'location', ks, linear=True)
    clip(hs, 'handset', 'rotation_euler', [(i / 10, (.35 * math.sin(i / 10 * 2.6) * math.exp(-i / 40), 0, 0)) for i in range(41)])
    ks = [(0, (1, 1, 1))]; t = .4; on = True
    while t < D_ - .1:
        ks += [(t, (1, 1, 1) if on else OFF), (t + .01, OFF if on else (1, 1, 1))]; on = not on; t += rr.choice((.05, .1, .3, .8))
    ks.append((D_, (1, 1, 1) if on else OFF2))
    clip(lamp, 'flicker', 'scale', ks)
    return rt

def rock_fn(im, d):
    import numpy as np
    from PIL import Image
    W, H_ = im.size; rr = np.random.default_rng(2023)
    acc = np.zeros((H_, W))
    for sc, wgt in ((8, .5), (32, .3), (128, .2)):
        n = rr.random((sc, sc)); acc += wgt * np.asarray(Image.fromarray((n * 255).astype('uint8')).resize((W, H_), Image.BICUBIC)) / 255
    acc = (acc - acc.min()) / (acc.max() - acc.min())
    base = np.array([96, 88, 78]); hi = np.array([150, 140, 124])
    rgb = (base[None, None, :] + (hi - base)[None, None, :] * acc[:, :, None]).astype('uint8')
    im.paste(Image.fromarray(rgb))
    for _ in range(40):
        x, y = rr.integers(0, W), rr.integers(0, H_); pts = [(x, y)]
        for _ in range(8): x += rr.integers(-20, 21); y += rr.integers(5, 25); pts.append((x, y))
        d.line(pts, fill=(52, 48, 44), width=2)

def cliff_lookout(rt):
    rr = random.Random(2022)
    rock = mat('CL_Rock3', 0x80766c, 0, .9, tex=_tex('cl_rock2.jpg', (512, 512), rock_fn), ntex='concrete_nrm.jpg', nstr=1.2)
    sea_m = mat('CL_Sea', 0x1e4a5e, .1, .08, ntex='water_nrm.jpg', nstr=.6, coat=1)
    waves = node('waves', rt)
    uv_box(box('sea', (400, 400, .05), (0, -150, -12), sea_m, waves), 6.0)
    for k in range(30):
        box(f'surf{k}', (rr.uniform(.8, 2.5), .3, .05), (rr.uniform(-14, 14), rr.uniform(-9.5, -7.5), -11.95), mat('CL_Foam', 0xf0f4f4, 0, .7, alpha=.5), waves, rot=(0, 0, rr.uniform(-.3, .3)))
    # headland: stacked rotated rock boxes
    uv_box(box('top', (30, 16, 2), (0, 2, -1), rock, rt), 3.0)
    uv_box(box('grass', (30, 15, .05), (0, 2.5, .02), mat('CL_Grass', 0xffffff, 0, .9, tex='grass_col.jpg'), rt), 3.0)
    for k in range(16):
        x = -14 + k * 1.9
        h = rr.uniform(9, 12); d = rr.uniform(2, 3.5)
        uv_box(box(f'cliff{k}', (2.4, d, h), (x, -6.2 + rr.uniform(-.6, .4), -h / 2 + rr.uniform(-.3, .3)), rock, rt, rot=(rr.uniform(-.15, .15), rr.uniform(-.1, .1), rr.uniform(-.2, .2))), 2.0)
    for k in range(18):
        s = rr.uniform(.8, 2.0)
        sphere(f'boulder{k}', s, (rr.uniform(-14, 14), rr.uniform(-9, -7), -12 + rr.uniform(-.3, .5)), rock, rt, 8, 6, scale=(1.3, 1, .8))
    # deck
    deck = mat('CL_Deck', 0xffffff, 0, .7, tex='wood_pine_col.jpg')
    uv_box(box('deck', (8, 4, .15), (0, -4.0, .25), deck, rt), 1.0)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'deck_leg{sx}{sy}', (sx * 3.8, -4 + sy * 1.8, -1.5), (sx * 3.8, -4 + sy * 1.8, .2), .08, M_walnut(), rt, 8)
    rail = mat('CL_Rail', 0x5a3a22, 0, .6)
    for k in range(17): stick(f'rp{k}', (-4 + k * .5, -5.95, .3), (-4 + k * .5, -5.95, 1.35), .03, rail, rt, 6)
    for z in (.8, 1.35): stick(f'rail{z}', (-4, -5.95, z), (4, -5.95, z), .035, rail, rt, 6)
    for sx in (-1, 1):
        for z in (.8, 1.35): stick(f'srail{sx}{z}', (sx * 4, -5.95, z), (sx * 4, -2.05, z), .035, rail, rt, 6)
    bn = node('binoculars', rt, (1.8, -5.3, .32))
    stick('bn_post', (0, 0, 0), (0, 0, 1.1), .06, mat('CL_Bin', 0x2a6a9a, .4, .4), bn, 10)
    rbox('bn_head', (.4, .3, .25), (0, 0, 1.25), mat('CL_Bin', 0x2a6a9a, .4, .4), bn, .06)
    for sx in (-1, 1): cyl(f'bn_eye{sx}', .06, .18, (sx * .1, -.1, 1.28), M_blackmatte(), bn, 12, rot=(PI / 2, 0, 0))
    g = node('bench', rt, (-2, -3.0, .32), (0, 0, PI))
    for k in range(4): box(f'bn_s{k}', (1.6, .09, .04), (0, -.15 + k * .1, .45), M_walnut(), g)
    for k in range(2): box(f'bn_b{k}', (1.6, .04, .09), (0, .23, .6 + k * .14), M_walnut(), g)
    for sx in (-1, 1): box(f'bn_l{sx}', (.05, .45, .45), (sx * .7, 0, .225), M_blackmatte(), g)
    sign('board', ['KURO 해안 전망대', '해발 42m'], 1.4, .6, (-4.6, -2.0, 1.4), (90, 60, 40), (250, 236, 210), rt, res=(560, 240), emit=0, rot=(0, 0, .3))
    stick('board_p', (-4.6, -1.98, 0), (-4.6, -1.98, 1.1), .04, M_walnut(), rt, 6)
    wind = node('wind_grp', rt)
    tufts = []
    for k in range(60):
        x, y = rr.uniform(-14, 14), rr.uniform(-5, 9)
        if abs(x) < 4.2 and y < -1.8: continue
        tg = node(f'tuft{k}', wind, (x, y, .03))
        for j in range(5): box(f'tuft{k}_b{j}', (.02, .01, .4), (rr.uniform(-.06, .06), rr.uniform(-.06, .06), .2), mat('CL_Blade', 0x6a8a3a, 0, .8), tg, rot=(rr.uniform(-.3, .3), rr.uniform(-.3, .3), 0))
        tufts.append(tg)
    lh = node('lighthouse', rt, (-60, -90, -12))
    cyl('lh_body', 2.5, 16, (0, 0, 0), mat('CL_LH', 0xf4f4f0, 0, .5), lh, 24, r2=1.8)
    for k in range(3): cyl(f'lh_band{k}', 2.4 - k * .25, 1.2, (0, 0, 3 + k * 4.5), mat('CL_LHRed', 0xd82a1a, 0, .5), lh, 24)
    sphere('lh_light', 1.0, (0, 0, 17), glow('CL_LHG', 0xfff0c0, 30), lh, 12, 8)
    gl = node('gulls', rt)
    gulls = [gull(f'gull{k}', gl, (0, 0, 0)) for k in range(4)]
    lights = node('lights', rt)
    stick('lamp_p', (3.6, -2.2, .3), (3.6, -2.2, 3.2), .05, M_blackmatte(), rt, 6)
    sphere('lamp_g', .2, (3.6, -2.2, 3.35), glow('CL_Lamp', 0xffe0b0, 25), lights, 10, 8)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(waves, 'waves', 'location', [(i / 10, (0, .2 * math.sin(i / 10 * 1.2), .25 * math.sin(i / 10 * 1.7))) for i in range(61)])
    for k, tg in enumerate(tufts): clip(tg, 'wind', 'rotation_euler', [(i / 10, (.15 * math.sin(i / 10 * 3 + k * .4), .05 * math.cos(i / 10 * 2 + k), 0)) for i in range(61)])
    for k, g in enumerate(gulls):
        r = 10 + k * 3; z = 4 + k * 1.5; ph = k * 1.6; kk = []; rk = []
        for i in range(31):
            t = i / 5; a = ph + t * .35
            kk.append((t, (r * math.cos(a), -14 + r * .5 * math.sin(a), z + .5 * math.sin(t * 1.5)))); rk.append((t, (.25 * math.sin(t * 2), 0, a + PI / 2)))
        clip(g, 'gulls', 'location', kk); clip(g, 'gulls', 'rotation_euler', rk)
    return rt

for f in (phone_booth, cliff_lookout): f.keep_origin = True
ASSETS = {'ka_set_phone_booth': phone_booth, 'ka_set_cliff_lookout': cliff_lookout}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
