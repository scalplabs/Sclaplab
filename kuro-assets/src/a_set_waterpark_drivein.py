"""Sets: an outdoor water park, and a drive-in cinema.
ka_set_waterpark: KURO 워터파크 (50 x 36 m): a wave pool with a beach entry, a lazy river ring, a slide tower with two
  twisting tube slides and a splash pool, a big tipping bucket over a play deck, sun loungers and parasols, a
  lifeguard chair and palm trees.  Clips: 'illuminate', 'waves' (the wave pool rolls), 'bucket' (the bucket tips
  and dumps), 'river' (rings drift round the lazy river), 'parasols' (the parasols flutter), 'sprays'.
ka_set_drive_in: KURO 자동차극장 (60 x 50 m): a giant screen on a steel frame, rows of parked cars on ramps facing it,
  a projection booth with a light beam, a snack bar with a neon sign, FM radio sign, lamp posts and string
  lights.  Clips: 'illuminate', 'film' (the screen image changes), 'beam' (the projector beam flickers), 'neon',
  'cars' (one car's headlights blink).
All names fictional.  run: python3 a_set_waterpark_drivein.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_platform_board import sign as _sign, glow, tile_tex, FK
from PIL import ImageFont

PI = math.pi
OFF = (.001, .001, .001)

def sign(name, lines, w, h, loc, bg, fg, *a, **k):
    c = lambda v: ((v >> 16) & 255, (v >> 8) & 255, v & 255) if isinstance(v, int) else v
    return _sign(name, lines, w, h, loc, c(bg), c(fg), *a, **k)

def wave_fn(im, d):
    W, H_ = im.size; rr = random.Random(2311); d.rectangle([0, 0, W, H_], fill=(40, 170, 200))
    for y in range(0, H_, 6):
        for k in range(10):
            x = rr.randint(0, W); w = rr.randint(10, 50)
            d.line([(x, y), (x + w, y)], fill=rr.choice([(90, 210, 230), (30, 150, 185), (200, 240, 245)]), width=2)

def waterpark(rt):
    rr = random.Random(2312)
    dk = mat('WTP_Deck', 0xffffff, 0, .7, tex=_tex('wtp_deck.jpg', (512, 512), tile_tex((226, 214, 190), (200, 188, 166), 8)))
    for nm, (x0, x1, y0, y1) in (('dk_l', (-35, -18, -25, 25)), ('dk_r', (6, 35, -25, 25)), ('dk_t', (-18, 6, 9, 25)), ('dk_b', (-18, 6, -25, -9))):
        uv_box(box(nm, (x1 - x0, y1 - y0, .1), ((x0 + x1) / 2, (y0 + y1) / 2, -.05), dk, rt), 2.0)
    wm = mat('WTP_Water', 0xffffff, .1, .03, tex=_tex('wtp_water.jpg', (512, 512), wave_fn), coat=1, alpha=.85)
    # wave pool: depression with water planes and a beach slope at -y
    pool = node('wavepool', rt, (-6, 0, 0))
    box('wp_floor', (24, 18, .05), (0, 0, -1.6), mat('WTP_Tile', 0x5ac8e0, 0, .4), pool)
    for sx in (-1, 1): box(f'wp_side{sx}', (.3, 18, 1.6), (sx * 12, 0, -.8), mat('WTP_Tile', 0x5ac8e0, 0, .4), pool)
    box('wp_back', (24, .3, 1.6), (0, 9, -.8), mat('WTP_Tile', 0x5ac8e0, 0, .4), pool)
    box('wp_beach', (24, 9.5, .1), (0, -6.5, -.8), mat('WTP_Tile', 0x8ad8ea, 0, .4), pool, rot=(-.17, 0, 0))
    box('wp_wavewall', (24, 1.6, 4), (0, 9.8, 2.0), mat('WTP_Wall', 0x2a6ab8, 0, .5), pool)
    sign('wp_sign', ['KURO 파도풀  WAVE'], 10, 1.2, (0, 8.98, 3.0), (42, 106, 184), (255, 255, 255), pool, fs=110, emit=.2, res=(1000, 120))
    waves = []
    for k in range(8):
        wv = node(f'wave{k}', pool, (0, 8 - k * 2.2, -.12))
        plane_uv(f'wv{k}', 23.8, 2.3, (0, 0, 0), wm, wv, rot=(-PI / 2, 0, 0))
        waves.append(wv)
    # lazy river ring around (14, 4)
    rv = node('river', rt, (16, 2, 0))
    for k in range(32):
        a = k * 2 * PI / 32
        box(f'rv_seg{k}', (2.1, 1.35, .04), (6.5 * math.cos(a), 6.5 * math.sin(a), .03), wm, rv, rot=(0, 0, a))
        box(f'rv_out{k}', (.3, 1.4, .4), (7.8 * math.cos(a), 7.8 * math.sin(a), .2), mat('WTP_Rock', 0xc8a878, 0, .8), rv, rot=(0, 0, a))
        box(f'rv_in{k}', (.3, 1.4, .5), (5.2 * math.cos(a), 5.2 * math.sin(a), -.1), mat('WTP_Rock', 0xc8a878, 0, .8), rv, rot=(0, 0, a))
    box('rv_island', (8, 8, .2), (0, 0, .05), mat('WTP_Grass', 0x5a9a3a, 0, .9), rv)
    rings = node('rings', rv)
    for k in range(8):
        a = k * 2 * PI / 8
        torus(f'ring{k}', .45, .18, (6.5 * math.cos(a), 6.5 * math.sin(a), -.05), mat(f'WTP_Ring{k % 4}', (0xf0d020, 0xe83a2a, 0x2a8ae8, 0x3ad86a)[k % 4], 0, .3, coat=.8), rings, 16, 8)
    # slide tower
    tw = node('tower', rt, (2, 18, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'tw_post{sx}{sy}', (sx * 2, sy * 2, 0), (sx * 2, sy * 2, 12), .2, mat('WTP_Steel', 0xe8e8e4, .5, .3), tw, 8)
    for z in (4, 8, 12): box(f'tw_deck{z}', (4.4, 4.4, .2), (0, 0, z), mat('WTP_Orange', 0xf07a20, 0, .5), tw)
    box('tw_roof', (5, 5, .2), (0, 0, 14.5), mat('WTP_Blue', 0x2a6ab8, 0, .5), tw, rot=(.1, 0, 0))
    for sx in (-1, 1): stick(f'tw_rp{sx}', (sx * 2, 0, 12), (sx * 2, 0, 14.5), .1, M_satin(), tw, 6)
    for k, (col, r0, turns) in enumerate(((0xf0d020, 3.5, 2.0), (0xe83a2a, 5.5, 1.4))):
        n = 60
        for i in range(n):
            u = i / n; u1 = (i + 1) / n
            a0 = turns * 2 * PI * u + k * PI; a1 = turns * 2 * PI * u1 + k * PI
            r = r0 + 2 * u
            p0 = (r * math.cos(a0), r * math.sin(a0), 12 - 11.2 * u); p1 = ((r0 + 2 * u1) * math.cos(a1), (r0 + 2 * u1) * math.sin(a1), 12 - 11.2 * u1)
            stick(f'sl{k}_{i}', p0, p1, .6, mat(f'WTP_Slide{k}', col, 0, .2, coat=1), tw, 10)
            if i % 6 == 0: stick(f'sl{k}_sup{i}', (p0[0], p0[1], 0), (p0[0], p0[1], p0[2] - .6), .08, mat('WTP_Steel', 0xe8e8e4, .5, .3), tw, 6)
    box('splash', (8, 6, .05), (0, -8, .03), wm, tw)
    # play deck with bucket
    pd = node('playdeck', rt, (-20, 16, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'pd_post{sx}{sy}', (sx * 3, sy * 3, 0), (sx * 3, sy * 3, 7), .18, mat('WTP_Green', 0x3ac86a, 0, .5), pd, 8)
    box('pd_deck', (6.4, 6.4, .2), (0, 0, 3), mat('WTP_Orange', 0xf07a20, 0, .5), pd)
    box('pd_beam', (6.4, .3, .3), (0, 0, 7), mat('WTP_Green', 0x3ac86a, 0, .5), pd)
    bucket = node('bucket', pd, (0, 0, 6.6))
    lathe('bk_m', [(.6, -1.2), (1.1, 0), (1.15, .05)], (0, 0, -1.2), mat('WTP_Yellow', 0xf0d020, 0, .4, coat=.6), bucket, 18, close_top=False)
    dump = node('dump', pd, (0, 0, 5))
    for k in range(20): sphere(f'dp{k}', rr.uniform(.2, .45), (rr.uniform(-.9, .9), rr.uniform(-.9, .9), -rr.uniform(0, 4.8)), mat('WTP_Spray', 0xd8f4ff, 0, .1, alpha=.45), dump, 8, 6)
    dump.scale = OFF
    sprays = []
    for k in range(6):
        sp = node(f'spray{k}', pd, (-2 + k * .8, -2.5, 3.1))
        for j in range(5): sphere(f'spr{k}{j}', .06 + j * .02, (0, -j * .15, -j * .4), mat('WTP_Spray', 0xd8f4ff, 0, .1, alpha=.45), sp, 6, 4)
        sprays.append(sp)
    parasols = []
    for k in range(10):
        x = -16 + (k % 5) * 3.2; y = -13 - (k // 5) * 4
        pg = node(f'parasol{k}', rt, (x, y, 0))
        stick(f'ps{k}_pole', (0, 0, 0), (0, 0, 2.4), .03, M_satin(), pg, 6)
        cn = node(f'ps{k}_c', pg, (0, 0, 2.4))
        lathe(f'ps{k}_canopy', [(1.3, -.3), (.0, .1)], (0, 0, 0), mat(f'WTP_Para{k % 3}', (0xf4f4f0, 0x2a8ae8, 0xf07a20)[k % 3], 0, .6, double=True), cn, 8, close_bot=False)
        parasols.append(cn)
        for sx in (-1, 1):
            lg = node(f'lounger{k}{sx}', rt, (x + sx * .9, y - 1.2, 0))
            box(f'lg{k}{sx}_bed', (.65, 1.6, .08), (0, 0, .35), mat('WTP_White', 0xf4f4f0, 0, .4), lg)
            box(f'lg{k}{sx}_back', (.65, .6, .08), (0, .9, .6), mat('WTP_White', 0xf4f4f0, 0, .4), lg, rot=(-.8, 0, 0))
            for sy in (-1, 1): box(f'lg{k}{sx}_leg{sy}', (.6, .05, .32), (0, sy * .7, .16), M_satin(), lg)
            box(f'lg{k}{sx}_towel', (.55, .9, .02), (0, -.2, .4), mat(f'WTP_Towel{k % 2}', (0xe83a6a, 0x2ac8c8)[k % 2], 0, .9), lg)
    lc = node('lifeguard', rt, (6.5, -6, 0))
    for sx in (-1, 1): stick(f'lc_leg{sx}', (sx * .5, -.3, 0), (sx * .35, 0, 2.2), .06, mat('WTP_White', 0xf4f4f0, 0, .4), lc, 6)
    box('lc_seat', (.8, .6, .1), (0, 0, 2.2), mat('WTP_Red', 0xe82a2a, 0, .5), lc)
    lathe('lc_umb', [(.9, 0), (0, .3)], (0, 0, 3.3), mat('WTP_Red', 0xe82a2a, 0, .5, double=True), lc, 10, close_bot=False)
    stick('lc_up', (0, 0, 2.2), (0, 0, 3.3), .03, M_satin(), lc, 6)
    for k in range(8):
        x = rr.choice((-1, 1)) * rr.uniform(22, 30); y = rr.uniform(-20, 20)
        pm = node(f'palm{k}', rt, (x, y, 0))
        for j in range(8): sphere(f'pm{k}_t{j}', .2 - j * .01, (j * .08, 0, j * .9), mat('WTP_Bark', 0x8a6a42, 0, .9), pm, 8, 6, scale=(1, 1, 3.6))
        for j in range(7):
            a = j * 2 * PI / 7
            box(f'pm{k}_f{j}', (2.6, .4, .03), (.64 + 1.2 * math.cos(a), 1.2 * math.sin(a), 7.0), mat('WTP_Frond', 0x3a8a2e, 0, .7), pm, rot=(0, .35, a))
    lights = node('lights', rt)
    sphere('sun_glow', 2.5, (30, 60, 40), glow('WTP_Sun', 0xfff4dc, 3), lights, 10, 6)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, wv in enumerate(waves): clip(wv, 'waves', 'location', [(t / 10, (0, wv.location.y, -.12 + .18 * math.sin(t / 10 * 2.0 + i * .9))) for t in range(61)])
    clip(bucket, 'bucket', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.0, (1.9, 0, 0)), (2.2, (1.9, 0, 0)), (3.0, (0, 0, 0)), (D_, (0, 0, 0))])
    clip(dump, 'bucket', 'scale', [(0, OFF), (.85, OFF), (.9, (1, 1, 1)), (2.2, (1, 1, 1)), (2.3, OFF), (D_, OFF)])
    clip(rings, 'river', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 1.2))], linear=True)
    for i, cn in enumerate(parasols): clip(cn, 'parasols', 'rotation_euler', [(t / 10, (.04 * math.sin(t / 10 * 3 + i), .03 * math.sin(t / 10 * 2.3 + i), 0)) for t in range(61)])
    for i, sp in enumerate(sprays): clip(sp, 'sprays', 'scale', [(t / 10, (1, 1, 1 + .25 * math.sin(t / 10 * 6 + i))) for t in range(61)])
    return rt

def film_fn(k):
    def fn(im, d):
        W, H_ = im.size; rr = random.Random(2313 + k)
        t0, t1 = [((30, 40, 90), (220, 120, 60)), ((10, 10, 20), (90, 30, 40)), ((70, 130, 180), (230, 220, 190))][k]
        for y in range(H_):
            u = y / H_; d.line([(0, y), (W, y)], fill=tuple(int(t0[c] + (t1[c] - t0[c]) * u) for c in range(3)))
        if k == 0:
            d.ellipse([W * .6, H_ * .45, W * .6 + 120, H_ * .45 + 120], fill=(255, 200, 120))
            d.polygon([(0, H_), (W * .3, H_ * .55), (W * .55, H_), ], fill=(20, 20, 40))
            d.polygon([(W * .4, H_), (W * .75, H_ * .6), (W, H_)], fill=(30, 26, 50))
        elif k == 1:
            for j in range(40):
                x = rr.randint(0, W); h = rr.randint(80, 260); d.rectangle([x, H_ - h, x + rr.randint(20, 60), H_], fill=(20, 20, 30))
                for z in range(H_ - h + 8, H_, 18): d.point((x + 8, z), fill=(250, 220, 120))
            d.ellipse([W * .2, 60, W * .2 + 70, 130], fill=(240, 240, 220))
        else:
            d.ellipse([W * .35, H_ * .25, W * .65, H_ * .95], fill=(240, 200, 170))
            d.ellipse([W * .33, H_ * .15, W * .67, H_ * .5], fill=(30, 20, 16))
            for sx in (-1, 1): d.ellipse([W * .5 + sx * 50 - 12, H_ * .52, W * .5 + sx * 50 + 12, H_ * .56], fill=(30, 20, 16))
    return fn

def drive_in(rt):
    rr = random.Random(2314)
    uv_box(box('lot', (90, 70, .1), (0, 0, -.05), mat('DVI_Asph', 0x2e3034, 0, .75), rt), 4.0)
    sc = node('screen', rt, (0, 24, 0))
    for k in range(5): stick(f'sc_leg{k}', (-16 + k * 8, 1.0, 0), (-16 + k * 8, 1.0, 20), .25, M_satin(), sc, 8)
    for k in range(5):
        for j in range(4): stick(f'sc_br{k}{j}', (-16 + k * 8, 1.0, j * 5), (-16 + (k + 1) * 8 if k < 4 else -16 + k * 8, 1.0, (j + 1) * 5), .1, M_satin(), sc, 6) if k < 4 else None
    box('sc_frame', (33, .4, 15), (0, .4, 11), M_blackmatte(), sc)
    films = []
    for k in range(3):
        fl = node(f'film{k}', sc, (0, 0, 0))
        plane_uv(f'film{k}_p', 32, 13.5, (0, -.03 - k * .002, 11), mat(f'DVI_Film{k}', 0xffffff, 0, .5, tex=_tex(f'dvi_film{k}.jpg', (960, 405), film_fn(k)), emit=0xffffff, emit_tex=True, emit_s=2.2), fl)
        if k: fl.scale = OFF
        films.append(fl)
    sign('sc_title', ['KURO 자동차극장 · FM 89.7'], 12, 1.2, (0, -.25, 3.2), (16, 16, 20), (250, 210, 80), sc, fs=78, emit=1.0, res=(1100, 110))
    cars = []
    cm = [0xd82a2a, 0x2a4a8a, 0xe8e8e4, 0x1a1a1c, 0x8a8a90, 0xe8c040, 0x3a6a3a]
    for r in range(4):
        for c in range(8):
            if rr.random() < .15: continue
            x = -19 + c * 5.4; y = 10 - r * 7
            g = node(f'car{r}{c}', rt, (x, y, 0), (-.06, 0, PI))
            col = cm[rr.randrange(len(cm))]
            rbox(f'cb{r}{c}', (1.85, 4.5, .75), (0, 0, .55), mat(f'DVI_Car{col:06x}', col, .5, .25, coat=1), g, .25)
            rbox(f'cc{r}{c}', (1.65, 2.3, .55), (0, .25, 1.15), mat('DVI_CarGlass', 0x0e1216, .3, .05, coat=1), g, .22)
            for sx in (-1, 1):
                for sy in (-1, 1): torus(f'cw{r}{c}{sx}{sy}', .3, .1, (sx * .88, sy * 1.45, .38), M_blackmatte(), g, 16, 6, rot=(0, PI / 2, 0))
            for sx in (-1, 1): box(f'ctl{r}{c}{sx}', (.35, .03, .1), (sx * .6, 2.26, .7), glow('DVI_Tail', 0xff2010, 2), g)
            hl = node(f'chl{r}{c}', g, (0, 0, 0))
            for sx in (-1, 1): box(f'chlb{r}{c}{sx}', (.35, .03, .1), (sx * .6, -2.26, .7), glow('DVI_HL', 0xf4f4ff, 8), hl)
            hl.scale = OFF
            cars.append(hl)
            box(f'ramp{r}{c}', (2.4, 2.0, .3), (x, y + 1.4, .05), mat('DVI_Ramp', 0x3a3c40, 0, .8), rt, rot=(.15, 0, 0))
    bt = node('booth', rt, (0, -24, 0))
    rbox('bt_b', (8, 6, 4), (0, 0, 2), mat('DVI_Booth', 0xe8e0d0, 0, .7), bt, .1)
    box('bt_roof', (8.6, 6.6, .25), (0, 0, 4.1), mat('DVI_Red', 0xc82a2a, 0, .5), bt)
    box('bt_port', (.6, .05, .4), (0, 3.01, 3.2), glow('DVI_Port', 0xf8f0ff, 20), bt)
    beam = node('beam', bt, (0, 3.05, 3.2))
    lathe('beam_cone', [(.15, 0), (5.0, 45)], (0, 0, 0), mat('DVI_Beam', 0xd8e0ff, 0, 1, alpha=.06, emit=0xd8e0ff, emit_s=.15), beam, 16, close_top=False, close_bot=False).rotation_euler = (-PI / 2 + .17, 0, 0)
    sn = node('snackbar', rt, (-22, -20, 0))
    rbox('sn_b', (10, 5, 3.4), (0, 0, 1.7), mat('DVI_Snack', 0xf4e8c8, 0, .7), sn, .1)
    box('sn_awn', (10, 1.6, .1), (0, 3.2, 2.9), mat('DVI_Awn', 0xd82a2a, 0, .6), sn, rot=(.3, 0, 0))
    box('sn_win', (6, .05, 1.2), (0, 2.52, 1.7), glow('DVI_SnackWin', 0xfff0c8, 3), sn)
    neon = node('neon', sn, (0, 2.6, 3.6))
    sign('sn_neon', ['팝콘 · 핫도그 · 콜라'], 6, .8, (0, 0, 0), (20, 10, 20), (255, 80, 200), neon, rot=(0, 0, PI), fs=90, emit=3, res=(800, 110))
    strings = node('strings', rt)
    for k in range(10):
        x = -24 + k * 5.4
        stick(f'lp{k}', (x, -14, 0), (x, -14, 5), .08, M_blackmatte(), rt, 6)
        if k < 9:
            for j in range(9):
                u = j / 8; sphere(f'bulb{k}{j}', .07, (x + 5.4 * u, -14, 5 - 1.0 * math.sin(u * PI)), glow('DVI_Bulb', 0xffd890, 8), strings, 6, 4)
    lights = node('lights', rt)
    for sx in (-1, 1): box(f'flood{sx}', (1.0, .5, .5), (sx * 30, -30, 8), glow('DVI_Flood', 0xfff0d8, 4), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, fl in enumerate(films): clip(fl, 'film', 'scale', [(0, OFF if k else (1, 1, 1)), (2.0, OFF if k else (1, 1, 1)), (2.02, (1, 1, 1) if k == 1 else OFF), (4.0, (1, 1, 1) if k == 1 else OFF), (4.02, (1, 1, 1) if k == 2 else OFF), (D_, (1, 1, 1) if k == 2 else OFF)], linear=True)
    clip(beam, 'beam', 'scale', [(t / 10, (1 + .04 * math.sin(t * 2.1), 1, 1 + .04 * math.sin(t * 1.7))) for t in range(61)])
    clip(neon, 'neon', 'scale', [(t / 10, OFF if t in (5, 6, 31) else (1, 1, 1)) for t in range(61)], linear=True)
    for i, hl in enumerate(cars[:1]): clip(hl, 'cars', 'scale', [k for t in range(6) for k in ((t, OFF), (t + .4, OFF), (t + .42, (1, 1, 1)), (t + .7, (1, 1, 1)), (t + .72, OFF), (t + .98, OFF))], linear=True)
    return rt

for f in (waterpark, drive_in): f.keep_origin = True
ASSETS = {'ka_set_waterpark': waterpark, 'ka_set_drive_in': drive_in}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
