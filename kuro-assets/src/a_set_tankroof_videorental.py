"""Sets: an office-building rooftop with water tanks at night, and a 1990s video rental shop.
ka_set_tank_roof: KURO빌딩 옥상 (18 x 14 m): two big steel water tanks on stands with ladders, a stairwell hut with a
  steel door and an exit lamp, rows of AC condenser units with fans, an antenna mast with a red beacon, pipes,
  a parapet with a rail, puddles and a city glow beyond.  Clips: 'illuminate', 'fans' (the condenser fans spin),
  'door' (the stairwell door bangs open), 'beacon' (the red beacon blinks), 'wind' (a loose tarp flaps).
ka_set_video_rental: KURO 비디오 (8 x 6 m, 1990s): wall shelves of video tape boxes in genre sections, a new-release
  rack, a counter with a tape rewinder, a CRT TV playing a film, a membership card box, posters, a bead curtain to
  the back, a sliding glass door with lettering.  Clips: 'illuminate', 'tv' (the CRT flickers), 'rewind' (the
  rewinder spins), 'curtain' (the bead curtain swings).
All names fictional.  run: python3 a_set_tankroof_videorental.py [name ...]"""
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

def sign(name, lines, w, h, loc, bg, fg, *a, **k):
    c = lambda v: ((v >> 16) & 255, (v >> 8) & 255, v & 255) if isinstance(v, int) else v
    return _sign(name, lines, w, h, loc, c(bg), c(fg), *a, **k)

def roof_fn(im, d):
    W, H_ = im.size; rr = random.Random(218); d.rectangle([0, 0, W, H_], fill=(70, 110, 90))
    for k in range(300):
        x = rr.randint(0, W); y = rr.randint(0, H_); r = rr.randint(4, 30)
        d.ellipse([x - r, y - r // 2, x + r, y + r // 2], fill=rr.choice([(60, 98, 80), (80, 120, 100), (58, 90, 74)]))
    for x in range(0, W, 128): d.line([(x, 0), (x, H_)], fill=(50, 80, 66), width=3)

def tank_roof(rt):
    rr = random.Random(2181)
    uv_box(box('roof', (18, 14, .1), (0, 0, -.05), mat('TK_Roof', 0xffffff, 0, .45, tex=_tex('tk_roof.jpg', (512, 512), roof_fn), coat=.3), rt), 3.0)
    for k in range(5): cyl(f'puddle{k}', rr.uniform(.4, 1.0), .005, (rr.uniform(-6, 6), rr.uniform(-5, 4), .002), mat('TK_Puddle', 0x1a2030, .4, .02, coat=1), rt, 20)
    for nm, (w, d_, x, y) in (('par_n', (18.4, .3, 0, 7.15)), ('par_s', (18.4, .3, 0, -7.15)), ('par_e', (.3, 14, 9.15, 0)), ('par_w', (.3, 14, -9.15, 0))):
        box(nm, (w, d_, 1.0), (x, y, .5), mat('TK_Par', 0x8a8a86, 0, .7), rt)
    for k in range(37): stick(f'rail{k}', (-9 + k * .5, -7.15, 1.0), (-9 + k * .5, -7.15, 1.4), .015, M_satin(), rt, 4)
    stick('rail_top', (-9, -7.15, 1.4), (9, -7.15, 1.4), .025, M_satin(), rt, 6)
    plane_uv('cityglow', 120, 24, (0, -60, 0), mat('TK_Glow', 0x1a1a30, 0, .9, emit=0x3a3050, emit_s=1.2), rt, rot=(0, 0, PI))
    tm = mat('TK_Tank', 0x9aa4ac, .7, .35)
    for k, x in enumerate((-4.5, .5)):
        tg = node(f'tank{k}', rt, (x, 3.5, 0))
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'tk{k}_leg{sx}{sy}', (sx * 1.4, sy * 1.4, 0), (sx * 1.4, sy * 1.4, 1.2), .08, mat('TK_Stand', 0x3a3e44, .6, .4), tg, 8)
        box(f'tk{k}_deck', (3.2, 3.2, .1), (0, 0, 1.25), mat('TK_Stand', 0x3a3e44, .6, .4), tg)
        cyl(f'tk{k}_body', 1.5, 2.8, (0, 0, 1.3), tm, tg, 32)
        for j in range(5): torus(f'tk{k}_band{j}', 1.51, .025, (0, 0, 1.5 + j * .6), tm, tg, 32, 4)
        lathe(f'tk{k}_lid', [(1.5, 0), (.3, .35), (0, .4)], (0, 0, 4.1), tm, tg, 32)
        sign(f'tk{k}_lbl', ['음용수 저수조'], 1.0, .25, (0, -1.52, 3.2), (40, 80, 150), (250, 250, 250), tg, fs=70, emit=.3, res=(400, 100))
        for j in range(14): stick(f'tk{k}_rung{j}', (1.25, -1.55, 1.4 + j * .2), (1.65, -1.55, 1.4 + j * .2), .015, M_satin(), tg, 4)
        for sx in (1.25, 1.65): stick(f'tk{k}_rail{sx}', (sx, -1.55, 1.3), (sx, -1.55, 4.3), .02, M_satin(), tg, 4)
    stick('pipe1', (-4.5, 2.0, .3), (6, 2.0, .3), .08, mat('TK_Pipe', 0x6a8aa8, .5, .4), rt, 10)
    stick('pipe2', (6, 2.0, .3), (6, -3, .3), .08, mat('TK_Pipe', 0x6a8aa8, .5, .4), rt, 10)
    # stair hut
    hut = node('hut', rt, (-6.5, -3.5, 0))
    uv_box(box('hut_body', (3.0, 3.0, 2.8), (0, 0, 1.4), mat('TK_Hut', 0xffffff, 0, .7, tex='concrete_col.jpg'), hut), 1.0)
    box('hut_roof', (3.3, 3.3, .15), (0, 0, 2.88), mat('TK_Par', 0x8a8a86, 0, .7), hut)
    door = node('door', hut, (1.51, -.45, 0))
    box('door_leaf', (.05, .9, 2.0), (0, .45, 1.0), mat('TK_Door', 0x5a6a5a, .5, .4), door)
    box('door_bar', (.04, .6, .05), (.04, .5, 1.0), M_chrome(), door)
    box('door_void', (.02, .9, 2.0), (1.49, 0, 1.0), mat('TK_Void', 0x0a0a0c, 0, .9, emit=0x3a4a3a, emit_s=.4), hut)
    sign('exit', ['비상구'], .45, .18, (1.53, 0, 2.3), (30, 160, 70), (255, 255, 255), hut, rot=(0, 0, PI / 2), fs=90, emit=3.0, res=(300, 120))
    # AC units
    fans = []
    for k in range(6):
        ac = node(f'ac{k}', rt, (2.5 + (k % 3) * 1.6, -4.0 + (k // 3) * 1.5, 0))
        rbox(f'ac{k}_b', (1.2, .8, .9), (0, 0, .5), mat('TK_AC', 0xd8d8d4, .2, .4), ac, .04)
        cyl(f'ac{k}_grille', .32, .02, (0, -.41, .55), mat('TK_Grille', 0x3a3e44, .5, .4), ac, 24, rot=(PI / 2, 0, 0))
        fn_ = node(f'fan{k}', ac, (0, -.4, .55))
        for j in range(3): box(f'ac{k}_bl{j}', (.55, .005, .1), (0, 0, 0), mat('TK_Blade', 0x2a2e34, .4, .4), fn_, rot=(0, j * PI / 3 * 2, 0))
        box(f'ac{k}_stand', (1.2, .8, .08), (0, 0, .04), mat('TK_Stand', 0x3a3e44, .6, .4), ac)
        fans.append(fn_)
    stick('mast', (7.5, 5.5, 0), (7.5, 5.5, 8.0), .08, M_satin(), rt, 8)
    for j in range(5): stick(f'mast_x{j}', (7.0, 5.5, 2 + j * 1.2), (8.0, 5.5, 2 + j * 1.2), .02, M_satin(), rt, 4)
    beacon = node('beacon', rt, (7.5, 5.5, 8.1)); sphere('beacon_l', .12, (0, 0, 0), glow('TK_Beacon', 0xff1010, 40), beacon, 10, 8)
    tarp = node('tarp', rt, (-1.5, -2.0, .3))
    box('tarp_p', (1.6, 1.2, .01), (.8, 0, 0), mat('TK_Tarp', 0x2a5ad8, 0, .7, double=True), tarp)
    lights = node('lights', rt)
    box('hut_lamp', (.3, .15, .1), (-4.95, -3.5, 2.5), glow('TK_HLamp', 0xffd8a0, 20), lights)
    for k in range(3): box(f'flood{k}', (.4, .2, .2), (-8.8, -4 + k * 4, 1.6), glow('TK_Flood', 0xf0f4ff, 16), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, f_ in enumerate(fans): clip(f_, 'fans', 'rotation_euler', [(0, (0, i * .5, 0)), (D_, (0, i * .5 + 30, 0))], linear=True)
    clip(door, 'door', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.3, (0, 0, -1.9)), (1.6, (0, 0, -1.6)), (D_, (0, 0, -1.6))])
    clip(beacon, 'beacon', 'scale', [(t / 4, (1, 1, 1) if t % 3 == 0 else OFF) for t in range(25)])
    clip(tarp, 'wind', 'rotation_euler', [(t / 10, (.3 * math.sin(t / 10 * 3.1), .15 * math.sin(t / 10 * 2.3), 0)) for t in range(61)])
    return rt

def tapes_fn(seed, palette):
    def fn(im, d):
        W, H_ = im.size; rr = random.Random(seed); d.rectangle([0, 0, W, H_], fill=(30, 26, 22))
        x = 2
        while x < W - 30:
            w = rr.randint(26, 34); c = rr.choice(palette)
            d.rectangle([x, 6, x + w - 2, H_ - 6], fill=c)
            d.rectangle([x + 4, 20, x + w - 6, 40], fill=(240, 240, 230))
            d.rectangle([x + 4, H_ - 40, x + w - 6, H_ - 30], fill=tuple(max(0, v - 60) for v in c))
            x += w
    return fn

def poster_fn(seed, title):
    def fn(im, d):
        W, H_ = im.size; rr = random.Random(seed)
        c1 = tuple(rr.randint(20, 200) for _ in range(3))
        for y in range(H_): d.line([(0, y), (W, y)], fill=tuple(int(v * (1 - y / H_ * .6)) for v in c1))
        d.ellipse([W * .2, H_ * .2, W * .8, H_ * .6], fill=tuple(min(255, v + 60) for v in c1))
        from PIL import ImageFont
        f = ImageFont.truetype(FK, 44)
        d.text((W / 2, H_ * .78), title, fill=(250, 240, 200), font=f, anchor='mm')
    return fn

def video_rental(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 2.7
    rr = random.Random(2182)
    uv_box(box('floor', (8, 6, .04), (0, 0, -.02), mat('VR2_Floor', 0xffffff, 0, .4, tex=_tex('vr2_floor.jpg', (512, 512), tile_tex((190, 180, 160), (150, 140, 120), 6)), coat=.3), rt), 1.0)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), mat('VR2_Ceil', 0xe8e4d8, 0, .9), rt)
    wm = mat('VR2_Wall', 0xe8d8b0, 0, .8)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), [(5.6, 6.6, 0, 2.1)]), ('w_e', (X1, Y0), (X1, Y1), []), ('w_w', (X0, Y0), (X0, Y1), []), ('w_s', (X0, Y0), (X1, Y0), [(2.4, 5.6, 0, 2.3)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('door_glass', (3.2, .03, 2.3), (0, Y0, 1.15), mat('VR2_Glass', 0xd8e8e8, 0, .05, alpha=.2), rt)
    sign('door_letter', ['KURO 비디오', '신작 · 구작 · 만화'], 1.8, .5, (0, Y0 - .03, 1.6), (230, 40, 40), (255, 250, 220), rt, fs=56, emit=.6)
    genres = [('액션', [(170, 30, 30), (40, 40, 40), (200, 120, 20)]), ('멜로', [(220, 120, 160), (240, 200, 210), (150, 60, 90)]), ('코미디', [(240, 200, 40), (60, 160, 220), (240, 120, 40)]), ('공포', [(20, 20, 20), (90, 10, 10), (40, 40, 60)]), ('만화', [(60, 180, 90), (240, 220, 60), (60, 120, 230)])]
    k = 0
    for wnm, (x0, y0, rz, n) in (('west', (X0 + .25, -2.0, PI / 2, 2)), ('north', (-3.0, Y1 - .25, PI, 3))):
        for j in range(n):
            g, pal = genres[k % 5]; k += 1
            if wnm == 'west': p = (x0, y0 + j * 2.2, 0)
            else: p = (x0 + j * 1.8, y0, 0)
            sh = node(f'shelf{wnm}{j}', rt, p, (0, 0, rz))
            box(f'sh{wnm}{j}_back', (1.7, .04, 2.2), (0, .2, 1.1), M_walnut(), sh)
            for r in range(6):
                box(f'sh{wnm}{j}_b{r}', (1.7, .36, .02), (0, 0, .2 + r * .34), M_walnut(), sh)
                plane_uv(f'sh{wnm}{j}_t{r}', 1.66, .3, (0, -.12, .36 + r * .34), mat(f'VR2_Tapes{k}{r % 2}', 0xffffff, 0, .6, tex=_tex(f'vr2_tapes{k}{r % 2}.jpg', (512, 96), tapes_fn(2183 + k * 7 + r % 2, pal))), sh)
            sign(f'sh{wnm}{j}_g', [g], .8, .22, (0, .16, 2.4), (30, 30, 30), (250, 230, 80), sh, fs=90, emit=1.0, res=(400, 110))
    nr = node('newrack', rt, (.5, .5, 0))
    for sx in (-1, 1):
        box(f'nr_side{sx}', (.04, .5, 1.4), (sx * .8, 0, .7), M_walnut(), nr)
        for r in range(3):
            box(f'nr_tier{sx}{r}', (1.6, .25, .02), (0, sx * .12, .3 + r * .4), M_walnut(), nr, rot=(sx * .3, 0, 0))
            for c in range(6): box(f'nr_case{sx}{r}{c}', (.2, .03, .3), (-.65 + c * .26, sx * .2, .45 + r * .4), mat(f'VR2_Case{(r + c) % 4}', ((200, 30, 40), (30, 80, 170), (240, 180, 30), (30, 140, 80))[(r + c) % 4] if False else (0xc81e28, 0x1e50aa, 0xf0b41e, 0x1e8c50)[(r + c) % 4], 0, .4, coat=.4), nr, rot=(-sx * .25, 0, 0))
    sign('nr_sign', ['이번 주 신작'], 1.2, .3, (.5, .5, 1.75), (230, 40, 40), (255, 255, 255), rt, fs=90, emit=1.5, res=(500, 120))
    # counter
    ct = node('counter', rt, (2.6, -1.2, 0))
    box('ct_body', (1.6, .7, 1.0), (0, 0, .5), mat('VR2_Counter', 0x8a5a3a, 0, .5), ct)
    box('ct_top', (1.7, .75, .05), (0, 0, 1.02), mat('VR2_Top', 0xe8e0d0, 0, .3), ct)
    rw = node('rewinder', ct, (-.4, 0, 1.05))
    box('rw_b', (.25, .15, .1), (0, 0, .05), mat('VR2_RW', 0x2a5ad8, .2, .4, coat=.6), rw)
    reel = node('rw_reel', rw, (0, 0, .11)); cyl('rw_r', .04, .01, (0, 0, 0), M_chrome(), reel, 12)
    box('rw_r_mark', (.06, .01, .012), (0, 0, .005), M_blackmatte(), reel)
    box('cardbox', (.25, .18, .12), (.3, .1, 1.1), mat('VR2_Card', 0xd8b878, 0, .6), ct)
    for k in range(8): box(f'card{k}', (.004, .14, .08), (.2 + k * .025, .1, 1.18), mat('VR2_CardW', 0xf4f0e0, 0, .6), ct)
    tvg = node('tv', ct, (.25, .1, 1.05), (0, 0, PI + .4))
    rbox('tv_b', (.5, .45, .42), (0, 0, .21), mat('VR2_TV', 0x2a2a2a, .1, .5), tvg, .04)
    tvs = node('tv_scr', tvg, (0, -.226, .23))
    box('tv_s', (.38, .005, .28), (0, 0, 0), mat('VR2_TVS', 0x1a2a3a, 0, .2, emit=0x6aa8e8, emit_s=2.2), tvs)
    for k, t in enumerate(('KURO 블루스', '도시의 밤', '첫사랑 1994', '쿠로 형사')):
        plane_uv(f'poster{k}', .7, 1.0, (X1 - .07, -2.2 + k * 1.4 if k < 2 else 0, 1.6) if False else (X1 - .07, -1.8 + k * 1.1, 1.6), mat(f'VR2_Poster{k}', 0xffffff, 0, .7, tex=_tex(f'vr2_poster{k}.jpg', (350, 500), poster_fn(2190 + k, t))), rt, rot=(0, 0, -PI / 2))
    cur = node('beads', rt, (2.1, Y1 - .05, 2.1))
    for k in range(18):
        stick(f'bead{k}', ((k - 8.5) * .055, 0, 0), ((k - 8.5) * .055, 0, -2.05), .006, mat(f'VR2_Bead{k % 3}', (0xd82a2a, 0xf0c020, 0x2a8ad8)[k % 3], .3, .3), cur, 4)
    lights = node('lights', rt)
    for k in range(3): box(f'fl{k}', (1.6, .2, .04), (-2 + k * 2, 0, H - .04), glow('VR2_FL', 0xf8fff0, 9), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(tvs, 'tv', 'scale', [(t / 10, (1, 1, 1) if rr.random() > .12 else (1, 1, .001)) for t in range(61)])
    clip(reel, 'rewind', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 60))], linear=True)
    clip(cur, 'curtain', 'rotation_euler', [(t / 10, (.15 * math.sin(t / 10 * 2.0) * math.exp(-t / 30), 0, 0)) for t in range(61)])
    return rt

for f in (tank_roof, video_rental): f.keep_origin = True
ASSETS = {'ka_set_tank_roof': tank_roof, 'ka_set_video_rental': video_rental}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
