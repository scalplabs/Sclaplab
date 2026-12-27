"""Sets: a TV cooking show studio, and a multiplex cinema lobby with a concession stand.
ka_set_cooking_show: KURO 요리왕 스튜디오 (14 x 10 m): two contestant cooking stations with hobs, pans and ingredient
  bowls, a judges' table with three chairs and name cards, a big countdown clock, a pantry shelf wall, a gong, studio
  cameras on pedestals, a lighting grid and a logo backdrop.  Clips: 'illuminate', 'clock' (the countdown digits
  change), 'flame' (the hob flames flare), 'gong' (the gong swings), 'cam' (a studio camera pans).
ka_set_cinema_lobby: KURO시네마 로비 (16 x 12 m): a concession counter with popcorn machine, drink fountains and menu
  boards, a ticket kiosk row, a now-showing poster wall, a showtime board, velvet rope stanchions, benches, a photo
  zone and a carpet hallway to the screens.  Clips: 'illuminate', 'popcorn' (popcorn pops in the machine), 'board'
  (the showtime board changes), 'kiosk' (the kiosk screens change), 'marquee' (the marquee bulbs chase).
All names fictional.  run: python3 a_set_cookshow_cinemalobby.py [name ...]"""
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

def studio_cam(name, parent, loc, rz):
    g = node(name, parent, loc, (0, 0, rz))
    for k in range(3):
        a = k * 2 * PI / 3
        stick(f'{name}_leg{k}', (0, 0, .3), (.5 * math.cos(a), .5 * math.sin(a), .05), .03, M_satin(), g, 6)
        sphere(f'{name}_cast{k}', .05, (.5 * math.cos(a), .5 * math.sin(a), .05), M_blackmatte(), g, 8, 6)
    stick(f'{name}_ped', (0, 0, .3), (0, 0, 1.3), .07, M_satin(), g, 10)
    head = node(f'{name}_head', g, (0, 0, 1.4))
    rbox(f'{name}_body', (.3, .6, .35), (0, 0, 0), M_blackmatte(), head, .03)
    cyl(f'{name}_lens', .1, .3, (0, -.3, 0), M_blackgloss(), head, 16, rot=(PI / 2, 0, 0))
    box(f'{name}_vf', (.25, .04, .2), (0, .32, .05), mat('CS_VF', 0x0a0a10, 0, .2, emit=0x6a8ab8, emit_s=1.2), head)
    sphere(f'{name}_tally', .015, (0, -.1, .19), glow('CS_Tally', 0xff2020, 30), head, 6, 4)
    for sx in (-1, 1): stick(f'{name}_arm{sx}', (sx * .1, .3, 0), (sx * .35, .7, -.1), .015, M_satin(), head, 6)
    return g, head

def clock_fn(t):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(10, 10, 14))
        f = ImageFont.truetype(FK, int(H_ * .7))
        d.text((W / 2, H_ / 2), t, fill=(255, 60, 40), font=f, anchor='mm')
    return fn

def cooking_show(rt):
    X0, X1, Y0, Y1, H = -7, 7, -5, 5, 5.5
    rr = random.Random(2231)
    uv_box(box('floor', (14, 10, .04), (0, 0, -.02), mat('CS_Floor', 0xffffff, 0, .3, tex=_tex('cs_floor.jpg', (512, 512), tile_tex((40, 40, 46), (24, 24, 28), 4)), coat=.6), rt), 1.0)
    box('cyc', (14, .3, 5.5), (0, Y1, 2.75), mat('CS_Cyc', 0x1a1a2a, 0, .8), rt)
    for sx in (-1, 1): box(f'side{sx}', (.3, 10, 5.5), (sx * 7, 0, 2.75), mat('CS_Cyc', 0x1a1a2a, 0, .8), rt)
    sign('logo', ['KURO 요리왕', 'COOKING CHAMPION'], 5.0, 1.4, (0, Y1 - .16, 3.6), (20, 20, 30), (250, 180, 40), rt, fs=90, emit=2.0, res=(1000, 280))
    # pantry wall
    for k in range(4):
        sh = node(f'pantry{k}', rt, (-5.5 + k * 1.4 if k < 2 else 2.7 + (k - 2) * 1.4, Y1 - .4, 0))
        box(f'pt{k}_back', (1.3, .05, 2.2), (0, .15, 1.1), M_walnut(), sh)
        for r in range(4):
            box(f'pt{k}_sh{r}', (1.3, .35, .03), (0, 0, .3 + r * .5), M_walnut(), sh)
            for j in range(4):
                c = rr.choice((0xd83a2a, 0xf0c020, 0x3a8a3a, 0xe8e8e0, 0x8a5a2a))
                if j % 2: lathe(f'pt{k}_{r}_{j}', [(.0, 0), (.07, 0), (.07, .18), (.03, .25)], (-.45 + j * .3, 0, .32 + r * .5), mat(f'CS_Jar{c:06x}', c, 0, .3, alpha=.9), sh, 10)
                else: sphere(f'pt{k}_{r}_{j}', .09, (-.45 + j * .3, 0, .42 + r * .5), mat(f'CS_Veg{c:06x}', c, 0, .5), sh, 10, 8)
    # stations
    flames = []
    for sx in (-1, 1):
        st = node(f'station{sx}', rt, (sx * 3.0, 0, 0))
        rbox(f'st{sx}_base', (2.6, 1.0, .9), (0, 0, .45), mat('CS_Steel', 0xc8ccd0, .8, .3), st, .02)
        box(f'st{sx}_top', (2.7, 1.1, .05), (0, 0, .92), mat('CS_Top', 0x2a2a2e, .2, .2, coat=.8), st)
        box(f'st{sx}_front', (2.6, .02, .5), (0, -.51, .5), mat(f'CS_Team{sx}', (0xd82a2a, 0x2a5ad8)[sx > 0], .2, .4, emit=(0xd82a2a, 0x2a5ad8)[sx > 0], emit_s=.6), st)
        sign(f'st{sx}_name', [('레드팀', '블루팀')[sx > 0]], 1.0, .3, (0, -.53, .55), (240, 240, 240), (20, 20, 20), st, fs=90, emit=.6, res=(400, 120))
        for k in range(2):
            x = -.7 + k * .6
            torus(f'st{sx}_hob{k}', .12, .012, (x, .1, .95), M_blackmatte(), st, 16, 4)
            fl = node(f'st{sx}_fl{k}', st, (x, .1, .95))
            for j in range(10): sphere(f'st{sx}_f{k}{j}', .02, (.11 * math.cos(j * .63), .11 * math.sin(j * .63), .01), glow('CS_Flame', 0x4a8aff, 20), fl, 6, 4, scale=(1, 1, 2))
            flames.append(fl)
            pan = lathe(f'st{sx}_pan{k}', [(.0, 0), (.14, 0), (.16, .06)], (x, .1, .97), mat('CS_Pan', 0x2a2a2a, .7, .3), st, 18, close_top=False)
            stick(f'st{sx}_panh{k}', (x + .16, .1, 1.02), (x + .4, .1, 1.04), .015, M_blackmatte(), st, 6)
        for k in range(4):
            c = rr.choice((0xd83a2a, 0xf0c020, 0x3a8a3a, 0xe8e0c8))
            lathe(f'st{sx}_bowl{k}', [(.0, 0), (.06, 0), (.09, .05)], (.3 + (k % 2) * .25, -.2 + (k // 2) * .3, .95), mat('CS_Bowl', 0xf4f4f0, 0, .3), st, 14, close_top=False)
            sphere(f'st{sx}_ing{k}', .045, (.3 + (k % 2) * .25, -.2 + (k // 2) * .3, .98), mat(f'CS_Ing{c:06x}', c, 0, .5), st, 8, 6)
        box(f'st{sx}_board', (.45, .3, .02), (1.0, -.1, .95), M_walnut(), st)
        box(f'st{sx}_knife', (.25, .03, .005), (1.0, -.1, .97), M_chrome(), st, rot=(0, 0, .3))
    # judges
    jt = node('judges', rt, (0, -3.6, 0))
    rbox('jt_top', (4.0, .8, .06), (0, 0, .75), mat('CS_Top', 0x2a2a2e, .2, .2, coat=.8), jt, .02)
    box('jt_front', (4.0, .05, .72), (0, -.38, .37), mat('CS_Gold', 0xc8a040, .8, .3), jt)
    for k, nm in enumerate(('심사위원 김', '심사위원 박', '심사위원 이')):
        ch = node(f'jch{k}', jt, (-1.3 + k * 1.3, .7, 0), (0, 0, PI))
        rbox(f'jch{k}_s', (.55, .5, .1), (0, 0, .5), mat('CS_Chair', 0x1a1a1e, 0, .5), ch, .04)
        rbox(f'jch{k}_b', (.55, .1, .8), (0, .24, .95), mat('CS_Chair', 0x1a1a1e, 0, .5), ch, .05)
        stick(f'jch{k}_p', (0, 0, .05), (0, 0, .45), .03, M_chrome(), ch, 8)
        sign(f'jcard{k}', [nm], .5, .15, (-1.3 + k * 1.3, .05, .86), (250, 250, 250), (20, 20, 20), jt, rot=(0, 0, PI), fs=70, emit=.2, res=(400, 120))
        lathe(f'jplate{k}', [(.0, 0), (.14, 0), (.15, .02)], (-1.3 + k * 1.3, .1, .78), mat('CS_Plate', 0xf8f8f4, 0, .3), jt, 18, close_top=False)
    # countdown clock
    ck = node('clock', rt, (0, Y1 - .25, 1.7))
    box('ck_frame', (2.4, .1, .9), (0, 0, 0), M_blackgloss(), ck)
    clocks = []
    for k, t in enumerate(('10:00', '05:00', '00:30')):
        p = plane_uv(f'ck{k}', 2.2, .8, (0, -.055 - k * .002, 0), mat(f'CS_Clock{k}', 0xffffff, 0, .3, tex=_tex(f'cs_clock{k}.jpg', (600, 220), clock_fn(t)), emit=0xffffff, emit_tex=True, emit_s=2.0), ck)
        if k: p.scale = OFF
        clocks.append(p)
    gg = node('gong_frame', rt, (5.8, -2.0, 0))
    for sx in (-1, 1): stick(f'gg_post{sx}', (sx * .8, 0, 0), (sx * .8, 0, 2.2), .05, M_walnut(), gg, 8)
    stick('gg_beam', (-.85, 0, 2.2), (.85, 0, 2.2), .05, M_walnut(), gg, 8)
    gong = node('gong', gg, (0, 0, 2.15))
    cyl('gong_disc', .6, .04, (0, 0, -.7), mat('CS_Brass', 0xd8a840, .9, .3), gong, 32, rot=(PI / 2, 0, 0))
    for sx in (-1, 1): stick(f'gong_rope{sx}', (sx * .2, 0, 0), (sx * .3, 0, -.15), .006, mat('CS_Rope', 0xc83a2a, 0, .7), gong, 3)
    c1, h1 = studio_cam('cam1', rt, (-2.5, -6.0, 0), .3)
    c2, h2 = studio_cam('cam2', rt, (3.5, -5.8, 0), -.5)
    for k in range(5): stick(f'grid{k}', (-6.5, -4 + k * 2, 5.0), (6.5, -4 + k * 2, 5.0), .04, M_satin(), rt, 6)
    lights = node('lights', rt)
    for k in range(10):
        x = -6 + (k % 5) * 3; y = -4 + (k // 5) * 4
        cyl(f'par{k}_b', .15, .3, (x, y, 4.65), M_blackmatte(), rt, 12)
        sphere(f'par{k}_l', .1, (x, y, 4.62), glow('CS_Par', 0xfff0d8, 50), lights, 8, 6)
    for k in range(8): box(f'led{k}', (1.6, .05, .05), (-6 + k * 1.7, Y1 - .2, .05), glow(f'CS_LED{k % 2}', (0xd82a2a, 0x2a5ad8)[k % 2], 12), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(clocks[0], 'clock', 'scale', [(0, (1, 1, 1)), (2.0, (1, 1, 1)), (2.05, OFF), (D_, OFF)])
    clip(clocks[1], 'clock', 'scale', [(0, OFF), (2.0, OFF), (2.05, (1, 1, 1)), (4.0, (1, 1, 1)), (4.05, OFF), (D_, OFF)])
    clip(clocks[2], 'clock', 'scale', [(0, OFF), (4.0, OFF), (4.05, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, fl in enumerate(flames): clip(fl, 'flame', 'scale', [(t / 10, (1, 1, 1 + (2.5 if (t + i * 7) % 25 < 3 else .3 * math.sin(t + i)))) for t in range(61)])
    clip(gong, 'gong', 'rotation_euler', [(t / 10, (.35 * math.sin(t / 10 * 4) * math.exp(-t / 25) if t > 10 else 0, 0, 0)) for t in range(61)])
    clip(h1, 'cam', 'rotation_euler', [(t / 10, (0, 0, .4 * math.sin(t / 10 * .6))) for t in range(61)])
    return rt

def poster2_fn(seed, title, sub):
    def fn(im, d):
        W, H_ = im.size; rr = random.Random(seed)
        c1 = tuple(rr.randint(10, 120) for _ in range(3)); c2 = tuple(rr.randint(120, 250) for _ in range(3))
        for y in range(H_):
            t = y / H_; d.line([(0, y), (W, y)], fill=tuple(int(a * (1 - t) + b * t) for a, b in zip(c2, c1)))
        for k in range(3):
            x0 = rr.uniform(0, W * .4); y0 = rr.uniform(H_ * .1, H_ * .4)
            d.ellipse([x0, y0, x0 + rr.uniform(W * .2, W * .5), y0 + rr.uniform(H_ * .1, H_ * .3)], outline=(250, 250, 250), width=3)
        f = ImageFont.truetype(FK, 54); f2 = ImageFont.truetype(FK, 26)
        d.text((W / 2, H_ * .8), title, fill=(255, 245, 220), font=f, anchor='mm')
        d.text((W / 2, H_ * .9), sub, fill=(230, 230, 230), font=f2, anchor='mm')
    return fn

def showtime_fn(rows):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(14, 10, 24))
        f = ImageFont.truetype(FK, 34)
        for i, (t, h, s) in enumerate(rows):
            y = 20 + i * 56
            d.text((20, y), t, fill=(250, 220, 120), font=f); d.text((420, y), h, fill=(240, 240, 240), font=f); d.text((700, y), s, fill=(120, 230, 120), font=f)
    return fn

def cinema_lobby(rt):
    X0, X1, Y0, Y1, H = -8, 8, -6, 6, 4.5
    rr = random.Random(2232)
    uv_box(box('floor', (16, 12, .04), (0, 0, -.02), mat('CL_Floor', 0xffffff, 0, .3, tex=_tex('cin_floor.jpg', (512, 512), tile_tex((30, 26, 40), (20, 18, 28), 4)), coat=.6), rt), 1.0)
    box('carpet', (3.2, 6, .01), (5.5, 3, .005), mat('CL_Carpet', 0x6a1a2a, 0, .9), rt)
    box('ceiling', (16, 12, .04), (0, 0, H + .02), mat('CL_Ceil', 0x14121a, 0, .9), rt)
    wm = mat('CL_Wall', 0x2a2236, 0, .7)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), [(12, 15, 0, 3.0)]), ('w_e', (X1, Y0), (X1, Y1), []), ('w_w', (X0, Y0), (X0, Y1), []), ('w_s', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    box('hall_end', (3, .1, 3), (5.5, Y1 + 4, 1.5), mat('CL_HallEnd', 0x1a1a1a, 0, .9, emit=0x3a2a4a, emit_s=.6), rt)
    for sx in (-1, 1): box(f'hall_wall{sx}', (.1, 4, 3), (5.5 + sx * 1.5, Y1 + 2, 1.5), wm, rt)
    box('hall_floor', (3, 4, .02), (5.5, Y1 + 2, .005), mat('CL_Carpet', 0x6a1a2a, 0, .9), rt)
    sign('hall_sign', ['1관 ~ 6관 →'], 2.0, .35, (5.5, Y1 - .09, 3.3), (20, 20, 30), (250, 220, 120), rt, fs=80, emit=2.0, res=(600, 110))
    # concession
    cc = node('concession', rt, (-3, 3.8, 0))
    rbox('cc_counter', (7, 1.0, 1.05), (0, 0, .52), mat('CL_Counter', 0xd82a3a, .2, .4, coat=.6), cc, .03)
    box('cc_top', (7.1, 1.1, .05), (0, 0, 1.07), mat('CL_Top', 0x1a1a1e, .2, .2, coat=.8), cc)
    box('cc_back', (7, .3, 3.2), (0, 1.9, 1.6), mat('CL_Back', 0x2a1a2a, 0, .7), cc)
    for k, (t, p) in enumerate((('팝콘', '6,000'), ('콤보', '11,000'), ('음료', '3,000'), ('나초', '5,000'))):
        sign(f'menu{k}', [t, p], 1.5, .8, (-2.6 + k * 1.75, 1.74, 2.7), (250, 240, 220), (200, 30, 40), cc, fs=90, emit=1.5, res=(450, 240))
    pc = node('popcorn', cc, (-2.6, .1, 1.1))
    box('pc_cab', (.8, .6, .9), (0, 0, .45), mat('CL_PCGlass', 0xf4e8c0, 0, .05, alpha=.3), pc)
    box('pc_top', (.85, .65, .12), (0, 0, .95), mat('CL_Counter', 0xd82a3a, .2, .4), pc)
    box('pc_base', (.85, .65, .08), (0, 0, .04), mat('CL_Counter', 0xd82a3a, .2, .4), pc)
    pops = node('pops', pc, (0, 0, 0))
    for k in range(120): sphere(f'pop{k}', .02, (rr.uniform(-.35, .35), rr.uniform(-.25, .25), rr.uniform(.08, .35)), mat('CL_Pop', 0xf8f0c8, 0, .7), pops, 5, 4)
    kettle = node('kettle', pc, (0, 0, .75)); lathe('pc_kettle', [(.0, 0), (.12, 0), (.14, .12)], (0, 0, 0), M_chrome(), kettle, 14, close_top=False)
    fly = node('flying', pc, (0, 0, .7))
    for k in range(20): sphere(f'fly{k}', .02, (rr.uniform(-.2, .2), rr.uniform(-.15, .15), rr.uniform(0, .15)), mat('CL_Pop', 0xf8f0c8, 0, .7), fly, 5, 4)
    for k in range(3):
        df = node(f'fountain{k}', cc, (.5 + k * .6, .3, 1.1))
        box(f'df{k}_b', (.5, .45, .7), (0, 0, .35), mat('CL_DF', 0x2a2a30, .3, .4), df)
        box(f'df{k}_logo', (.4, .01, .25), (0, -.23, .5), mat(f'CL_DFL{k}', (0xd82a2a, 0x2a8ad8, 0xf0a020)[k], 0, .4, emit=(0xd82a2a, 0x2a8ad8, 0xf0a020)[k], emit_s=1.5), df)
    for k in range(6): lathe(f'cup{k}', [(.0, 0), (.04, 0), (.055, .15)], (2.5 + (k % 3) * .14, .2 + (k // 3) * .14, 1.1), mat('CL_Cup', 0xd82a3a, 0, .5), cc, 12, close_top=False)
    # kiosks
    kios = []
    for k in range(4):
        kg = node(f'kiosk{k}', rt, (-7.2, -3.5 + k * 1.3, 0), (0, 0, PI / 2))
        rbox(f'ki{k}_b', (.6, .4, 1.6), (0, 0, .8), mat('CL_Kiosk', 0xe8e8e4, .2, .4), kg, .04)
        s1 = plane_uv(f'ki{k}_s', .45, .7, (0, -.21, 1.15), mat('CL_KS1', 0x1a2a4a, 0, .2, emit=0x4a8ae8, emit_s=1.6), kg, rot=(-.15, 0, 0))
        s2 = plane_uv(f'ki{k}_s2', .45, .7, (0, -.212, 1.15), mat('CL_KS2', 0x1a2a4a, 0, .2, emit=0xe84a8a, emit_s=1.6), kg, rot=(-.15, 0, 0)); s2.scale = OFF
        kios.append((s1, s2))
    sign('kiosk_sign', ['무인 발권기'], 1.6, .3, (-7.9, -1.5, 2.3), (20, 20, 30), (250, 250, 250), rt, rot=(0, 0, PI / 2), fs=80, emit=1.5, res=(600, 110))
    # posters
    titles = (('KURO 블루스', '12월 개봉'), ('도시의 밤 2', '절찬 상영중'), ('첫사랑 1994', '감동 실화'), ('은하 탐험대', 'IMAX'), ('쿠로 형사', '액션 대작'))
    for k, (t, sb) in enumerate(titles):
        plane_uv(f'poster{k}', 1.1, 1.6, (-6 + k * 2.2, Y0 + .09, 1.9), mat(f'CL_Poster{k}', 0xffffff, 0, .5, tex=_tex(f'cin_poster{k}.jpg', (440, 640), poster2_fn(2233 + k, t, sb)), emit=0xffffff, emit_tex=True, emit_s=.6), rt, rot=(0, 0, PI))
    stb = node('showtimes', rt, (X1 - .09, -2, 2.4), (0, 0, PI / 2))
    rows1 = [('KURO 블루스', '1관', '14:20'), ('도시의 밤 2', '2관', '14:40'), ('첫사랑 1994', '3관', '15:10'), ('은하 탐험대', 'IMAX', '15:30')]
    rows2 = [('KURO 블루스', '1관', '16:50'), ('도시의 밤 2', '2관', '17:10'), ('첫사랑 1994', '3관', '17:40'), ('쿠로 형사', '5관', '18:00')]
    sa = plane_uv('st_a', 3.0, 1.2, (0, 0, 0), mat('CL_ST1', 0xffffff, 0, .3, tex=_tex('cin_st1.jpg', (1000, 260), showtime_fn(rows1)), emit=0xffffff, emit_tex=True, emit_s=1.6), stb, rot=(0, 0, PI))
    sb_ = plane_uv('st_b', 3.0, 1.2, (0, .003, 0), mat('CL_ST2', 0xffffff, 0, .3, tex=_tex('cin_st2.jpg', (1000, 260), showtime_fn(rows2)), emit=0xffffff, emit_tex=True, emit_s=1.6), stb, rot=(0, 0, PI)); sb_.scale = OFF
    # rope stanchions
    for k in range(6):
        x = 2.0 + (k % 3) * 1.2; y = .5 + (k // 3) * 1.6
        cyl(f'stan{k}_b', .15, .04, (x, y, 0), mat('CL_Gold', 0xd8b050, .9, .3), rt, 16)
        stick(f'stan{k}_p', (x, y, 0), (x, y, .95), .025, mat('CL_Gold', 0xd8b050, .9, .3), rt, 8)
        sphere(f'stan{k}_t', .045, (x, y, .97), mat('CL_Gold', 0xd8b050, .9, .3), rt, 10, 8)
        if k % 3 < 2: stick(f'rope{k}', (x, y, .9), (x + 1.2, y, .9), .02, mat('CL_Velvet', 0x8a0a1a, 0, .7), rt, 6)
    for k in range(3):
        bn = node(f'bench{k}', rt, (-3 + k * 2.4, -4.6, 0))
        rbox(f'bn{k}_s', (1.8, .6, .45), (0, 0, .22), mat('CL_Bench', 0x4a2a5a, 0, .6), bn, .08)
    pz = node('photozone', rt, (6.5, -4.3, 0))
    box('pz_wall', (2.4, .1, 2.4), (0, .4, 1.2), mat('CL_PZ', 0xf0c020, 0, .5), pz)
    sign('pz_text', ['KURO CINEMA', '#인생네컷'], 2.0, .7, (0, .34, 1.7), (240, 192, 32), (30, 20, 40), pz, fs=80, emit=.6)
    marquee = node('marquee', rt)
    bulbs = []
    for k in range(28):
        bg = node(f'bulb{k}', marquee, (-6.5 + k * .48, 4.9, 3.9)); sphere(f'bulb{k}_s', .05, (0, 0, 0), glow('CL_Bulb', 0xffe8a0, 30), bg, 8, 6); bulbs.append(bg)
    lights = node('lights', rt)
    for k in range(6): box(f'dl{k}', (.4, .4, .03), (-5 + (k % 3) * 5, -2.5 + (k // 3) * 4, H - .03), glow('CL_DL2', 0xffe8d0, 24), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(fly, 'popcorn', 'location', [(t / 10, (0, 0, .7 - .4 * ((t % 8) / 8))) for t in range(61)])
    clip(fly, 'popcorn', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 8))], linear=True)
    clip(kettle, 'popcorn', 'rotation_euler', [(t / 10, (0, .2 * math.sin(t / 10 * 3), 0)) for t in range(61)])
    clip(sa, 'board', 'scale', [(0, (1, 1, 1)), (3.0, (1, 1, 1)), (3.05, OFF), (D_, OFF)])
    clip(sb_, 'board', 'scale', [(0, OFF), (3.0, OFF), (3.05, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, (s1, s2) in enumerate(kios):
        t0 = 1 + i * .8
        clip(s1, 'kiosk', 'scale', [(0, (1, 1, 1)), (t0, (1, 1, 1)), (t0 + .05, OFF), (D_, OFF)])
        clip(s2, 'kiosk', 'scale', [(0, OFF), (t0, OFF), (t0 + .05, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, bg in enumerate(bulbs): clip(bg, 'marquee', 'scale', [(t / 10, (1, 1, 1) if (t + i) % 4 else OFF) for t in range(61)])
    return rt

for f in (cooking_show, cinema_lobby): f.keep_origin = True
ASSETS = {'ka_set_cooking_show': cooking_show, 'ka_set_cinema_lobby': cinema_lobby}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
