"""Sets: a TV broadcast control room and a tower observation deck.
ka_set_control_room: KURO 방송 부조정실 (8 x 6 m, two tiers): a wall of multiview monitors with PGM/PVW screens,
  a long switcher desk with a vision mixer, audio console and talkback mics, a raised producer row behind,
  tally lights, a countdown clock, an ON AIR sign and dim blue room light.  Clips: 'illuminate', 'onair' (the ON AIR
  sign lights), 'cut' (program screen cuts between shots), 'clock' (the countdown runs).
ka_set_observatory: KURO 타워 전망대 (14 m round deck): floor-to-ceiling curved glass looking over a night city
  panorama, coin telescopes, a railing, benches, a photo frame spot, a cafe kiosk and floor uplights.  Clips:
  'illuminate', 'city' (city lights twinkle), 'scope' (a telescope swivels), 'spin' (the panorama slowly rotates as
  on a revolving deck).
All names fictional (KURO).  run: python3 a_set_controlroom_observatory.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign, glow, tile_tex, exec_chair, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def mv_fn(k):
    def fn(im, d):
        W, H_ = im.size; r = random.Random(k); d.rectangle([0, 0, W, H_], fill=(8, 8, 10))
        for i in range(4):
            for j in range(3):
                x0, y0 = i * W / 4 + 4, j * H_ / 3 + 4; x1, y1 = x0 + W / 4 - 8, y0 + H_ / 3 - 22
                base = r.choice(((60, 80, 120), (110, 80, 60), (40, 100, 70), (120, 110, 100), (30, 30, 60)))
                d.rectangle([x0, y0, x1, y1], fill=base)
                d.ellipse([x0 + (x1 - x0) * .35, y0 + (y1 - y0) * .15, x0 + (x1 - x0) * .6, y0 + (y1 - y0) * .55], fill=(200, 170, 150))
                d.rectangle([x0 + (x1 - x0) * .25, y0 + (y1 - y0) * .55, x0 + (x1 - x0) * .7, y1], fill=tuple(max(0, c - 30) for c in base))
                d.text((x0 + 4, y1 + 2), f'CAM {i + j * 4 + 1 + k * 12}', font=ImageFont.truetype(FK, 14), fill=(230, 230, 230))
                if i == 1 and j == 0 and k == 0: d.rectangle([x0 - 3, y0 - 3, x1 + 3, y1 + 3], outline=(255, 30, 30), width=4)
    return fn

def pgm_fn(k):
    def fn(im, d):
        W, H_ = im.size
        if k == 0:
            d.rectangle([0, 0, W, H_], fill=(30, 50, 90)); d.ellipse([W * .4, H_ * .15, W * .6, H_ * .5], fill=(210, 180, 160)); d.rectangle([W * .32, H_ * .5, W * .68, H_], fill=(20, 24, 40))
            d.rectangle([0, H_ * .8, W, H_ * .92], fill=(200, 30, 40)); d.text((20, H_ * .86), 'KURO 뉴스 9  |  속보', font=ImageFont.truetype(FK, 30), fill=(255, 255, 255), anchor='lm')
        else:
            d.rectangle([0, 0, W, H_], fill=(90, 110, 140)); d.rectangle([0, H_ * .6, W, H_], fill=(70, 70, 70))
            for q in range(6): d.rectangle([q * W / 6 + 10, H_ * .25, q * W / 6 + W / 6 - 10, H_ * .6], fill=(140 + q * 10, 130, 120))
            d.text((20, 30), 'LIVE  현장 연결', font=ImageFont.truetype(FK, 30), fill=(255, 220, 60), anchor='lm')
        d.text((W - 20, 30), ('PGM', 'PGM')[k], font=ImageFont.truetype(FK, 30), fill=(255, 60, 60), anchor='rm')
    return fn

def clock_fn(v):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(6, 6, 6)); d.text((W / 2, H_ / 2), v, font=ImageFont.truetype(FK, 80), fill=(255, 60, 40), anchor='mm')
    return fn

def control_room(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 3.0
    rr = random.Random(188)
    uv_box(box('floor', (8, 6, .04), (0, 0, -.02), mat('CR_Floor', 0x2a2c32, 0, .9, tex='carpet_gray_col.jpg', ntex='carpet_gray_nrm.jpg'), rt), 1.2)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), mat('CR_Ceil', 0x14161a, 0, .9), rt)
    wm = mat('CR_Wall', 0x1e2026, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1.0)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(.3, 1.2, .4, 2.5)]), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('riser', (8, 2.2, .35), (0, -1.9, .175), mat('CR_Riser', 0x2a2c32, 0, .9, tex='carpet_gray_col.jpg'), rt)
    # monitor wall
    box('mw_frame', (7.4, .2, 2.0), (0, Y1 - .16, 1.8), M_blackmatte(), rt)
    for k in range(2): plane_uv(f'mv{k}', 2.6, 1.3, (-2.3 + k * 4.6, Y1 - .27, 1.9), mat(f'CR_MV{k}', 0xffffff, 0, .3, tex=_tex(f'cr_mv{k}.jpg', (1040, 520), mv_fn(k)), emit=0xffffff, emit_s=1.1, emit_tex=True), rt)
    pg = []
    for k in range(2):
        pg.append(plane_uv(f'pgm{k}', 1.6, .9, (.0, Y1 - .27, 2.15), mat(f'CR_PGM{k}', 0xffffff, 0, .3, tex=_tex(f'cr_pgm{k}.jpg', (800, 450), pgm_fn(k)), emit=0xffffff, emit_s=1.4, emit_tex=True), rt))
    plane_uv('pvw', 1.6, .9, (0, Y1 - .27, 1.2), mat('CR_PVW', 0xffffff, 0, .3, tex=_tex('cr_pgm1.jpg', (800, 450), pgm_fn(1)), emit=0xffffff, emit_s=.8, emit_tex=True), rt)
    for k, (x, z) in enumerate(((0, 2.65), (0, 1.68))): box(f'tally{k}', (1.6, .01, .04), (x, Y1 - .275, z), glow(f'CR_Tally{k}', (0xff2020, 0x20ff40)[k], 8), rt)
    clocks = []
    for v, t in enumerate(('00:10', '00:05', '00:00')):
        clocks.append(plane_uv(f'clock{v}', .7, .25, (2.9, Y1 - .27, 2.65), mat(f'CR_Clock{v}', 0xffffff, 0, .3, tex=_tex(f'cr_clock{v}.jpg', (280, 100), clock_fn(t)), emit=0xffffff, emit_s=2.0, emit_tex=True), rt))
    oa = node('onair', rt, (-2.9, Y1 - .27, 2.65))
    sign('onair_off', ['ON AIR'], .7, .22, (0, 0, 0), (50, 16, 16), (110, 80, 80), oa, res=(350, 110), emit=0)
    on = node('onair_on', oa, (0, -.003, 0)); sign('onair_lit', ['ON AIR'], .7, .22, (0, 0, 0), (220, 20, 20), (255, 255, 255), on, res=(350, 110), emit=4)
    # switcher desk
    dk = node('desk', rt, (0, .9, 0))
    box('dk_body', (6.6, .9, .75), (0, 0, .375), mat('CR_Desk', 0x3a3e46, .3, .5), dk)
    box('dk_top', (6.7, 1.0, .04), (0, 0, .77), mat('CR_DeskTop', 0x1a1c20, .2, .4), dk)
    rbox('switcher', (1.8, .5, .08), (-.8, 0, .83), mat('CR_Switcher', 0x2a2c30, .4, .4), dk, .01, rot=(-.12, 0, 0))
    btns = []
    for row in range(3):
        for q in range(12):
            b = box(f'sw_btn{row}_{q}', (.05, .05, .02), (-1.5 + q * .12, -.1 + row * .1, .88), glow(f'CR_Btn{row}', (0xffe0a0, 0xff3030, 0x30ff60)[row] if q in (2, 5, 7) else 0x30343a, 4 if q in (2, 5, 7) else .1), dk)
    stick('tbar', (.25, -.05, .87), (.25, -.05, 1.02), .015, M_satin(), dk, 6)
    rbox('audio_desk', (1.6, .55, .08), (1.6, 0, .83), mat('CR_Audio', 0x2a2c30, .4, .4), dk, .01, rot=(-.12, 0, 0))
    for q in range(12): box(f'au_fader{q}', (.03, .02, .02), (.9 + q * .12, -.1 + .08 * (q % 3), .88), mat('CR_Fader', 0xe8e8e8, .2, .4), dk)
    for k, x in enumerate((-2.6, -.8, 1.6)):
        rbox(f'dk_mon{k}', (.55, .04, .34), (x, .38, 1.05), M_blackgloss(), dk, .01)
        box(f'dk_mon{k}_s', (.52, .002, .31), (x, .358, 1.05), glow('CR_DMon', 0x6a8ab8, 1.0), dk)
        stick(f'talk{k}', (x + .35, -.1, .79), (x + .3, -.25, 1.0), .006, M_blackmatte(), dk, 4)
        sphere(f'talk{k}_m', .015, (x + .3, -.26, 1.01), M_blackmatte(), dk, 6, 4)
        exec_chair(f'op_chair{k}', rt, (x, .1, 0), PI, 0x1a1a1e, 1.1)
    # producer row on the riser
    box('pd_desk', (5.0, .7, .75), (0, -1.6, .35 + .375), mat('CR_Desk', 0x3a3e46, .3, .5), rt)
    box('pd_top', (5.1, .8, .04), (0, -1.6, .35 + .77), mat('CR_DeskTop', 0x1a1c20, .2, .4), rt)
    for k, x in enumerate((-1.5, 0, 1.5)):
        rbox(f'pd_mon{k}', (.5, .04, .3), (x, -1.35, .35 + 1.0), M_blackgloss(), rt, .01)
        exec_chair(f'pd_chair{k}', rt, (x, -2.25, .35), PI, 0x2a1a14, 1.25)
    for q in range(4): rbox(f'script{q}', (.21, .3, .01), (-2 + q * 1.2, -1.75, .35 + .795), mat('CR_Paper', 0xf4f4f0, 0, .7), rt, .002, rot=(0, 0, rr.uniform(-.2, .2)))
    lights = node('lights', rt)
    for x in (-2.5, 0, 2.5): box(f'cl{x}', (1.4, .3, .03), (x, -.4, H - .03), glow('CR_Blue', 0x6a8ae8, 4), lights)
    for x in (-2.0, 0, 2.0): cyl(f'dl{x}', .08, .02, (x, -1.6, H - .02), glow('CR_Down', 0xffe8c8, 16), lights, 12)
    lights.scale = OFF; on.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(on, 'onair', 'scale', [(0, OFF), (2.0, OFF), (2.05, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(pg[0], 'cut', 'scale', [(0, (1, 1, 1)), (1.5, (1, 1, 1)), (1.52, OFF), (3.0, OFF), (3.02, (1, 1, 1)), (D_, (1, 1, 1))])
    pg[1].scale = OFF
    clip(pg[1], 'cut', 'scale', [(0, OFF), (1.5, OFF), (1.52, (1, 1, 1)), (3.0, (1, 1, 1)), (3.02, OFF), (D_, OFF2)])
    for v, c in enumerate(clocks):
        t0 = v * 1.0
        if v: c.scale = OFF
        ks = [(0, (1, 1, 1) if v == 0 else OFF)] + ([(t0 - .01, OFF), (t0, (1, 1, 1))] if v else []) + ([(t0 + 1.0, (1, 1, 1)), (t0 + 1.01, OFF), (D_, OFF2)] if v < 2 else [(D_, (1, 1, 1))])
        clip(c, 'clock', 'scale', ks)
    return rt

def city_fn(night=True):
    def fn(im, d):
        W, H_ = im.size; r = random.Random(1881); HZ = int(H_ * .36)
        for y in range(H_):
            t = y / H_; c = (int(10 + 40 * t / .36), int(16 + 34 * t / .36), int(40 + 60 * t / .36)) if y < HZ else (10, 12, 18)
            d.line([(0, y), (W, y)], fill=tuple(min(255, v) for v in c))
        for band in range(5):
            y0 = HZ + int((H_ - HZ) * band / 5); y1 = HZ + int((H_ - HZ) * (band + 1) / 5); sc = 1 + band * .7
            x = 0
            while x < W:
                w = int(r.randint(6, 18) * sc); h = int(r.randint(4, 26) * sc); base = y0 + (y1 - y0) // 2
                d.rectangle([x, base - h, x + w, base], fill=(20, 22, 30))
                for wy in range(base - h + 2, base - 1, max(2, int(3 * sc))):
                    for wx in range(x + 1, x + w - 1, max(2, int(3 * sc))):
                        if r.random() < .4: d.point((wx, wy), fill=r.choice(((255, 220, 150), (240, 240, 255), (255, 200, 120))))
                x += w + r.randint(0, int(4 * sc))
        for _ in range(4000):
            px, py = r.randint(0, W), r.randint(HZ, H_); d.point((px, py), fill=r.choice(((255, 210, 140), (255, 255, 255), (255, 120, 80))))
        for k in range(10):
            yy = HZ + int((H_ - HZ) * (k + 1.5) / 11.5); d.line([(0, yy), (W, yy + r.randint(-20, 20))], fill=(255, 190, 110), width=1 + k // 4)
        d.rectangle([0, HZ + int((H_ - HZ) * .3), W, HZ + int((H_ - HZ) * .36)], fill=(16, 24, 44))
    return fn

def twinkle_fn(im, d):
    W, H_ = im.size; r = random.Random(77); d.rectangle([0, 0, W, H_], fill=(0, 0, 0))
    for _ in range(500): x, y = r.randint(0, W), r.randint(int(H_ * .3), H_); d.ellipse([x, y, x + 3, y + 3], fill=(255, 230, 180))

def observatory(rt):
    R, H = 7.0, 3.6
    rr = random.Random(1882)
    cyl('floor', R, .1, (0, 0, -.1), mat('OB_Floor', 0x2a2a2e, .2, .25, tex='marble_white_col.jpg', coat=.8), rt, 64)
    cyl('ceiling', R, .1, (0, 0, H), mat('OB_Ceil', 0x1a1a1e, .2, .6), rt, 64)
    cyl('core', 2.0, H, (0, 0, 0), mat('OB_Core', 0x3a3a40, .3, .4), rt, 32)
    sign('core_sign', ['KURO 타워 · 전망대 280m'], 2.4, .35, (0, -2.02, 2.6), (30, 30, 36), (240, 210, 140), rt, res=(1000, 145), emit=.8)
    sign('lift_sign', ['▲▼ 엘리베이터'], 1.2, .25, (0, -2.02, 2.2), (30, 30, 36), (255, 255, 255), rt, res=(600, 125), emit=.5)
    box('lift_door', (1.2, .02, 2.1), (0, -2.0, 1.05), M_satin(), rt)
    # glass ring with mullions
    gl = mat('OB_Glass', 0x9ab0c8, 0, .02, alpha=.12, transm=.95, double=True)
    N = 24
    for q in range(N):
        a0 = 2 * PI * q / N; a1 = 2 * PI * (q + 1) / N; am = (a0 + a1) / 2
        w = 2 * R * math.sin(PI / N)
        box(f'glass{q}', (w, .02, H), (R * math.cos(am) * .995, R * math.sin(am) * .995, H / 2), gl, rt, rot=(0, 0, am + PI / 2))
        stick(f'mull{q}', (R * math.cos(a0), R * math.sin(a0), 0), (R * math.cos(a0), R * math.sin(a0), H), .04, M_blackmatte(), rt, 6)
    torus('rail', R - .5, .025, (0, 0, 1.0), M_chrome(), rt, 64, 6)
    for q in range(16): stick(f'rail_post{q}', ((R - .5) * math.cos(q * PI / 8), (R - .5) * math.sin(q * PI / 8), 0), ((R - .5) * math.cos(q * PI / 8), (R - .5) * math.sin(q * PI / 8), 1.0), .02, M_chrome(), rt, 6)
    # panorama cylinder outside
    pano = node('panorama', rt)
    cm = mat('OB_City', 0xffffff, 0, .5, tex=_tex('ob_city3.jpg', (4096, 1024), city_fn()), emit=0xffffff, emit_s=1.0, emit_tex=True)
    M = 32; RR = 40.0
    for q in range(M):
        a0 = 2 * PI * q / M; a1 = 2 * PI * (q + 1) / M; am = (a0 + a1) / 2; w = 2 * RR * math.sin(PI / M) + .2
        plane_uv(f'pano{q}', w, 40, (RR * math.cos(am), RR * math.sin(am), -4.0), cm, pano, uv=(q / M, 0, (q + 1) / M, 1), rot=(0, 0, am - PI / 2))
    tw = node('twinkles', rt)
    plane_uv('tw_plane', 60, 20, (0, 39, -8), mat('OB_Twinkle', 0xffffff, 0, .5, tex=_tex('ob_twinkle.jpg', (1024, 512), twinkle_fn), alpha=.5, emit=0xffe8c0, emit_s=1.5), tw)
    # telescopes, benches, photo frame, kiosk
    scopes = []
    for k, a in enumerate((-PI / 2 + .5, -PI / 2 - .5, .3, PI - .3)):
        x, y = (R - 1.1) * math.cos(a), (R - 1.1) * math.sin(a)
        stick(f'sc{k}_post', (x, y, 0), (x, y, 1.05), .06, mat('OB_Scope', 0x2a6aa8, .4, .4), rt, 10)
        sh = node(f'scope{k}', rt, (x, y, 1.1), (0, 0, a + PI / 2))
        rbox(f'sc{k}_body', (.2, .45, .22), (0, -.05, 0), mat('OB_Scope', 0x2a6aa8, .4, .4), sh, .05)
        for sx in (-1, 1): cyl(f'sc{k}_eye{sx}', .045, .12, (sx * .05, .22, .02), M_blackmatte(), sh, 12, rot=(PI / 2, 0, 0))
        rbox(f'sc{k}_coin', (.08, .05, .12), (.12, .0, -.08), M_satin(), sh, .01)
        scopes.append((sh, a))
    for k, a in enumerate((PI / 2 - .7, PI / 2 + .7)):
        x, y = (R - 2.2) * math.cos(a), (R - 2.2) * math.sin(a)
        g = node(f'bench{k}', rt, (x, y, 0), (0, 0, a + PI / 2))
        box(f'bn{k}_seat', (1.6, .45, .06), (0, 0, .45), M_walnut(), g)
        for sx in (-1, 1): box(f'bn{k}_leg{sx}', (.06, .4, .42), (sx * .7, 0, .21), M_chrome(), g)
    pf = node('photo_frame', rt, (-3.2, -3.6, 0), (0, 0, 2.42))
    for sx in (-1, 1): stick(f'pf_post{sx}', (sx * .8, 0, 0), (sx * .8, 0, 2.1), .04, mat('OB_Gold', 0xd8b048, .9, .3), pf, 8)
    stick('pf_top', (-.8, 0, 2.1), (.8, 0, 2.1), .04, mat('OB_Gold', 0xd8b048, .9, .3), pf, 8)
    sign('pf_sign', ['KURO 타워 ♥ 포토존'], 1.4, .25, (0, -.01, 2.3), (30, 30, 36), (255, 200, 210), pf, res=(700, 125), emit=1.2)
    kg = node('kiosk', rt, (2.6, -3.0, 0), (0, 0, .8))
    box('ks_counter', (1.6, .6, 1.05), (0, 0, .525), M_walnut(), kg)
    sign('ks_sign', ['KURO 카페 · 핫초코'], 1.4, .3, (0, -.31, 1.3), (60, 36, 22), (240, 210, 150), kg, res=(700, 150), emit=.6)
    for q in range(3): cyl(f'ks_cup{q}', .04, .1, (-.4 + q * .3, 0, 1.05), mat('OB_Cup', 0xf4f0e8, 0, .5), kg, 12)
    lights = node('lights', rt)
    for q in range(24):
        a = q * 2 * PI / 24; box(f'uplight{q}', (.25, .08, .02), ((R - .3) * math.cos(a), (R - .3) * math.sin(a), .01), glow('OB_Up', 0x8ab0ff, 10), lights, rot=(0, 0, a + PI / 2))
    torus('core_ring', 2.05, .03, (0, 0, H - .1), glow('OB_Ring', 0xffd8a0, 10), lights, 48, 6)
    lights.scale = OFF
    D_ = 8.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(tw, 'city', 'scale', [(t, (1, 1, 1) if int(t * 3) % 3 else (1, 1, .002)) for t in [i / 3 for i in range(25)]])
    sh0, a0 = scopes[0]
    clip(sh0, 'scope', 'rotation_euler', [(0, (0, 0, a0 + PI / 2)), (2.0, (.15, 0, a0 + PI / 2 + .5)), (4.0, (.05, 0, a0 + PI / 2 - .4)), (D_, (0, 0, a0 + PI / 2))])
    clip(pano, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, .2))], linear=True)
    return rt

for f in (control_room, observatory): f.keep_origin = True
ASSETS = {'ka_set_control_room': control_room, 'ka_set_observatory': observatory}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
