"""Sets: a planetarium dome and a VR arcade.
ka_set_planetarium: KURO 천문관 돔 상영관 (14 m dome): a hemispherical dome with a star field and constellation lines,
  concentric rows of reclining seats, a central star projector on a pedestal, cove lighting at the dome base, aisle
  lights and an operator console.  Clips: 'illuminate' (house lights), 'stars' (the sky rotates), 'projector' (the
  projector head turns), 'meteor' (a meteor streaks across).
ka_set_vr_arcade: KURO VR 존 (14 x 10 m): VR booths with padded rings, headsets and hand controllers, two motion-seat
  simulators, a racing rig with a curved screen, neon wall lines, a big promo screen, a counter with sanitiser and
  a lockers wall.  Clips: 'illuminate', 'motion' (the motion seats pitch and roll), 'screen' (the promo screen
  changes), 'neon' (the neon lines pulse).
All names fictional.  run: python3 a_set_planetarium_vrarcade.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def sky_fn(im, d):
    W, H_ = im.size; rr = random.Random(207)
    for y in range(H_): t = y / H_; d.line([(0, y), (W, y)], fill=(int(4 + 10 * t), int(6 + 12 * t), int(20 + 30 * t)))
    for _ in range(4000):
        x, y = rr.uniform(0, W), rr.uniform(0, H_); s = rr.choice((1, 1, 1, 2, 2, 3)); c = rr.choice([(255, 255, 255), (220, 230, 255), (255, 240, 210)])
        d.ellipse([x, y, x + s, y + s], fill=c)
    for _ in range(9):
        pts = [(rr.uniform(0, W), rr.uniform(H_ * .1, H_ * .9))]
        for _ in range(rr.randint(4, 7)): pts.append((pts[-1][0] + rr.uniform(-90, 90), pts[-1][1] + rr.uniform(-70, 70)))
        d.line(pts, fill=(90, 130, 200), width=2)
        for p in pts: d.ellipse([p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4], fill=(255, 255, 255))
    for x in range(0, W, 3):
        y = H_ * .5 + 80 * math.sin(x / W * 2 * PI) ; d.ellipse([x, y - 40, x + 6, y + 40], fill=(30, 34, 60))

def planetarium(rt):
    R = 7.0
    rr = random.Random(2071)
    uv_box(box('floor', (16, 16, .04), (0, 0, -.02), mat('PL_Floor', 0x1a1c24, 0, .8), rt), 2.0)
    wall_ring = lathe('ring_wall', [(R + .2, 0), (R + .2, 1.6), (R, 1.6), (R, 0)], (0, 0, 0), mat('PL_Wall', 0x1a1e2a, 0, .7, double=True), rt, 64, close_top=False, close_bot=False)
    sky = node('sky', rt, (0, 0, 1.6))
    dome = lathe('dome', [(R, 0)] + [(R * math.cos(a), R * math.sin(a)) for a in [i * PI / 2 / 16 for i in range(1, 17)]], (0, 0, 0), mat('PL_Sky2', 0x0a0e1e, 0, .9, emit=0x0a1030, emit_s=.6, double=True), sky, 64, close_top=False, close_bot=False)
    starm = [glow('PL_StarW', 0xffffff, 18), glow('PL_StarB', 0xc8d8ff, 14), glow('PL_StarY', 0xfff0c8, 14)]
    pts = []
    for k in range(700):
        az = rr.uniform(0, 2 * PI); el = math.asin(rr.uniform(.05, 1.0)); rd = R - .05
        p = (rd * math.cos(el) * math.cos(az), rd * math.cos(el) * math.sin(az), rd * math.sin(el)); pts.append(p)
        sphere(f'star{k}', rr.choice((.012, .015, .02, .03)), p, starm[k % 3], sky, 4, 3)
    for c in range(8):
        i0 = rr.randrange(0, 700); chain = [pts[i0]]
        for _ in range(4):
            q = min(pts, key=lambda p: (p[0] - chain[-1][0] - rr.uniform(-.6, .6)) ** 2 + (p[1] - chain[-1][1] - rr.uniform(-.6, .6)) ** 2 + (p[2] - chain[-1][2]) ** 2 + (0 if p not in chain else 99))
            chain.append(q)
        for j in range(len(chain) - 1): stick(f'con{c}_{j}', chain[j], chain[j + 1], .006, glow('PL_Con', 0x4a7ad8, 3), sky, 3)
    sphere('milky', 1.0, (0, 0, 0), mat('PL_Milky', 0x2a3a6a, 0, .9, alpha=.0), sky, 4, 3, scale=(.001, .001, .001))
    torus('cove', R - .1, .08, (0, 0, 1.6), glow('PL_Cove', 0x3a6ad8, 6), rt, 64, 6)
    # seats in rings
    seat = mat('PL_Seat', 0x3a2a5a, 0, .7)
    n = 0
    for r_, (rad, cnt) in enumerate(((2.4, 10), (3.6, 16), (4.8, 22))):
        for k in range(cnt):
            a = k * 2 * PI / cnt + r_ * .1
            if abs(math.sin(a)) < .12 and math.cos(a) < 0: continue
            g = node(f'seat{n}', rt, (rad * math.cos(a), rad * math.sin(a), 0), (0, 0, a - PI / 2)); n += 1
            rbox(f'st{n}_base', (.55, .55, .4), (0, 0, .2), seat, g, .05)
            rbox(f'st{n}_back', (.55, .12, .75), (0, .32, .6), seat, g, .05, rot=(-.55, 0, 0))
            for sx in (-1, 1): rbox(f'st{n}_arm{sx}', (.08, .5, .2), (sx * .3, .05, .5), mat('PL_Arm', 0x1a1a1e, 0, .5), g, .02)
    # projector
    pj = node('projector', rt, (0, 0, 0))
    cyl('pj_ped', .4, 1.0, (0, 0, 0), mat('PL_Ped', 0x2a2a30, .4, .4), pj, 24)
    head = node('pj_head', pj, (0, 0, 1.4))
    sphere('pj_ball', .4, (0, 0, 0), mat('PL_Proj', 0x3a3e48, .7, .3), head, 24, 16)
    for k in range(16):
        a = k * PI / 8; b = .5 + (k % 3) * .4
        d_ = (math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b))
        cyl(f'pj_lens{k}', .05, .06, (d_[0] * .38, d_[1] * .38, d_[2] * .38), glow('PL_Lens', 0xd8e8ff, 6), head, 10, rot=(0, b, a))
    stick('pj_neck', (0, 0, 1.0), (0, 0, 1.1), .12, mat('PL_Ped', 0x2a2a30, .4, .4), pj, 16)
    # console
    cs = node('console', rt, (-5.5, 0, 0), (0, 0, -PI / 2))
    rbox('cs_desk', (1.4, .6, .85), (0, 0, .425), mat('PL_Desk', 0x2a2c34, .2, .4), cs, .03)
    box('cs_screen', (.5, .03, .3), (-.3, .15, 1.05), glow('PL_CScr', 0x3a6ad8, 2), cs, rot=(.3, 0, 0))
    for k in range(10): box(f'cs_btn{k}', (.04, .04, .01), (.1 + (k % 5) * .07, -.1 + (k // 5) * .07, .855), glow(f'PL_Btn{k % 3}', (0xff3a3a, 0x3aff6a, 0xffd03a)[k % 3], 3), cs)
    # aisle lights
    for k in range(12):
        a = PI + (k - 6) * .06
        box(f'aisle{k}', (.08, .08, .02), (math.cos(PI) * (1.8 + k * .3), (k % 2 - .5) * .7, .01), glow('PL_Aisle', 0x6a8aff, 4), rt)
    meteor = node('meteor', sky, (0, 0, 0))
    box('meteor_s', (2.0, .05, .05), (0, 0, 0), glow('PL_Meteor', 0xffffff, 40), meteor)
    meteor.scale = OFF
    lights = node('lights', rt)
    for k in range(8):
        a = k * PI / 4; cyl(f'house{k}', .1, .03, ((R - .6) * math.cos(a), (R - .6) * math.sin(a), 1.55), glow('PL_House2', 0xfff0d8, 70), lights, 12)
    lights.scale = OFF
    D_ = 8.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (1.5, (1, 1, 1)), (2.5, OFF), (D_, OFF2)])
    clip(sky, 'stars', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, .6))], linear=True)
    clip(head, 'projector', 'rotation_euler', [(0, (0, 0, 0)), (D_, (.2, 0, 1.2))])
    clip(meteor, 'meteor', 'scale', [(0, OFF), (3.0, OFF), (3.02, (1, 1, 1)), (3.6, (1, 1, 1)), (3.62, OFF), (D_, OFF2)])
    clip(meteor, 'meteor', 'location', [(0, (-3, 2, 5.5)), (3.0, (-3, 2, 5.5)), (3.6, (2, -1, 5.0)), (D_, (2, -1, 5.0))])
    return rt

def promo_fn(k):
    def fn(im, d):
        W, H_ = im.size
        for y in range(H_): t = y / H_; d.line([(0, y), (W, y)], fill=((int(120 * (1 - t)), 20, int(160 + 60 * t)), (20, int(120 + 80 * t), int(160 * (1 - t) + 40)))[k])
        d.text((W / 2, H_ * .4), ('KURO VR ZONE', 'ZOMBIE ESCAPE')[k], font=ImageFont.truetype(FK, 110), fill=(255, 255, 255), anchor='mm')
        d.text((W / 2, H_ * .65), ('신작 체험 OPEN', '4인 협동 미션')[k], font=ImageFont.truetype(FK, 60), fill=(255, 230, 120), anchor='mm')
    return fn

def vr_arcade(rt):
    X0, X1, Y0, Y1, H = -7, 7, -5, 5, 3.6
    rr = random.Random(2072)
    uv_box(box('floor', (14, 10, .04), (0, 0, -.02), mat('VR_Floor', 0xffffff, 0, .4, tex=_tex('vr_floor.jpg', (512, 512), tile_tex((30, 30, 40), (60, 50, 90), 4)), coat=.5), rt), 2.0)
    box('ceiling', (14, 10, .04), (0, 0, H + .02), mat('VR_Ceil', 0x14141a, 0, .9), rt)
    wm = mat('VR_Wall', 0x1a1a24, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(6, 8, 0, 2.4)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.2)
    neon = node('neon', rt)
    for q, (y, c) in enumerate(((Y1 - .12, 0xff3ad8), (Y1 - .12, 0x3ad8ff))):
        for k in range(3): box(f'neon{q}{k}', (13.6, .03, .04), (0, y, 1.0 + q * 1.4 + k * .1), glow(f'VR_Neon{q}', c, 12), neon)
    for sx in (-1, 1): box(f'neon_side{sx}', (.03, 9.6, .04), (sx * (X1 - .12), 0, 2.6), glow('VR_Neon0', 0xff3ad8, 12), neon)
    # promo screen
    box('scr_bez', (5.2, .1, 2.0), (0, Y1 - .15, 2.0), M_blackgloss(), rt)
    scr = [plane_uv(f'scr{k}', 5.0, 1.8, (0, Y1 - .21, 2.0), mat(f'VR_Scr{k}', 0xffffff, 0, .3, tex=_tex(f'vr_scr{k}.jpg', (1400, 500), promo_fn(k)), emit=0xffffff, emit_s=1.5, emit_tex=True), rt) for k in range(2)]
    # booths
    for k in range(4):
        x = -5 + k * 2.6; y = 1.8
        bg = node(f'booth{k}', rt, (x, y, 0))
        cyl(f'bt{k}_mat', 1.0, .02, (0, 0, 0), mat('VR_Mat', 0x2a2a40, 0, .8), bg, 32)
        torus(f'bt{k}_ring', 1.0, .05, (0, 0, 1.0), mat('VR_Ring', 0x3a3a4a, .4, .5), bg, 32, 8)
        for j in range(4):
            a = j * PI / 2 + PI / 4; stick(f'bt{k}_post{j}', (math.cos(a), math.sin(a), 0), (math.cos(a), math.sin(a), 1.0), .03, M_satin(), bg, 6)
        stick(f'bt{k}_boom', (0, .9, 2.6), (0, 0, 2.6), .02, M_satin(), bg, 6)
        stick(f'bt{k}_cable', (0, 0, 2.6), (0, 0, 1.75), .008, M_blackmatte(), bg, 4)
        rbox(f'bt{k}_hs', (.2, .12, .1), (0, -.05, 1.7), M_blackgloss(), bg, .03)
        box(f'bt{k}_lens', (.16, .005, .05), (0, -.115, 1.7), glow('VR_HSL', 0x3ad8ff, 4), bg)
        for sx in (-1, 1): rbox(f'bt{k}_ctrl{sx}', (.05, .05, .15), (sx * .3, -.2, 1.0), M_blackgloss(), bg, .02)
        box(f'bt{k}_led', (.5, .02, .08), (0, -1.0, .05), glow('VR_LED', 0x3aff8a, 5), bg)
    # motion seats
    seats = []
    for k in range(2):
        x = -4.5 + k * 2.4; y = -2.6
        cyl(f'ms{k}_base', .6, .35, (x, y, 0), mat('VR_MBase', 0x2a2a30, .4, .4), rt, 24)
        sg = node(f'mseat{k}', rt, (x, y, .5))
        rbox(f'ms{k}_seat', (.7, .7, .3), (0, 0, .15), mat('VR_MSeat', 0xd82a3a, 0, .5), sg, .08)
        rbox(f'ms{k}_back', (.7, .2, .9), (0, .4, .7), mat('VR_MSeat', 0xd82a3a, 0, .5), sg, .08, rot=(-.2, 0, 0))
        for sx in (-1, 1): stick(f'ms{k}_bar{sx}', (sx * .4, .2, .3), (sx * .4, -.4, .7), .02, M_chrome(), sg, 6)
        seats.append(sg)
    # racing rig
    rg = node('racing', rt, (3.6, -2.6, 0), (0, 0, 0))
    box('rg_frame', (1.6, .8, .25), (0, 0, .12), mat('VR_Rig', 0x2a2a30, .5, .4), rg)
    rbox('rg_seat', (.55, .7, .5), (0, .1, .45), mat('VR_RSeat', 0x1a1a1a, 0, .5), rg, .08)
    rbox('rg_back', (.55, .2, .7), (0, .45, .8), mat('VR_RSeat', 0x1a1a1a, 0, .5), rg, .08, rot=(-.35, 0, 0))
    torus('rg_wheel', .17, .02, (0, -.45, .85), M_blackmatte(), rg, 24, 6, rot=(1.2, 0, 0))
    stick('rg_col', (0, -.3, .5), (0, -.45, .82), .03, M_satin(), rg, 6)
    for k in range(3):
        a = (k - 1) * .6
        box(f'rg_scr{k}', (1.0, .04, .6), (math.sin(a) * 1.2, -1.2 * math.cos(a) + .2, 1.0), glow('VR_RScr2', 0x4a8ad8, 1.2), rg, rot=(0, 0, a))
    # counter + lockers
    rbox('counter', (2.4, .6, 1.05), (X1 - 1.6, -4.0, .525), mat('VR_Counter', 0x2a2a3a, .2, .3), rt, .03)
    box('counter_led', (2.4, .02, .05), (X1 - 1.6, -4.31, .9), glow('VR_Neon1', 0x3ad8ff, 12), rt)
    rbox('sanit', (.1, .1, .2), (X1 - 1.0, -4.0, 1.15), mat('VR_San', 0xf4f4f0, 0, .4), rt, .02)
    for k in range(12): box(f'locker{k}', (.45, .45, .45), (X0 + .3, -3.8 + (k % 6) * .5, .35 + (k // 6) * .5), mat('VR_Locker', 0x3a3a50, .3, .4), rt)
    lights = node('lights', rt)
    for x in (-4, 0, 4): cyl(f'dl{x}', .12, .03, (x, 0, H - .03), glow('VR_DL2', 0xe8e0ff, 50), lights, 16)
    lights.scale = OFF
    D_ = 5.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, sg in enumerate(seats): clip(sg, 'motion', 'rotation_euler', [(i / 10, (.15 * math.sin(i / 10 * 3 + k), .12 * math.sin(i / 10 * 2.2 + k), 0)) for i in range(51)])
    clip(scr[0], 'screen', 'scale', [(0, (1, 1, 1)), (2.5, (1, 1, 1)), (2.55, OFF), (D_, OFF2)])
    scr[1].scale = OFF
    clip(scr[1], 'screen', 'scale', [(0, OFF), (2.5, OFF), (2.55, (1, 1, 1)), (D_, (1, 1, 1))])
    pink = [o for o in neon.children if o.name.startswith('neon0') or o.name.startswith('neon_side')]
    pg = node('neon_pink', neon)
    for o in pink: o.parent = pg
    clip(pg, 'neon', 'scale', [(i * .4, (1, 1, 1) if i % 2 == 0 else OFF) for i in range(13)] + [(D_, (1, 1, 1))])
    return rt

for f in (planetarium, vr_arcade): f.keep_origin = True
ASSETS = {'ka_set_planetarium': planetarium, 'ka_set_vr_arcade': vr_arcade}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
