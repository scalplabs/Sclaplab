"""Sets: a private-jet apron in front of a hangar, and a family burial hill.
ka_set_jet_tarmac: KURO 에비에이션 (40 x 30 m): a business jet with airstair down, a red carpet to the stairs, two
  black sedans, a big hangar with its doors open, apron markings, a fuel truck, chocks and cones, floodlights.
  Clips: 'illuminate', 'stairs' (the airstair folds down), 'beacon' (the red beacon flashes), 'engines' (the engine
  fans spin), 'doors' (the hangar doors slide open).
ka_set_grave_hill: KURO 선산 (30 x 24 m): a terraced hillside family burial ground with grass mounds, stone tables
  for offerings, headstones, stone lanterns, a pair of stone figures, a curved guard wall, pine trees and a valley
  view.  Clips: 'illuminate', 'pines' (the pines sway), 'incense' (incense smoke rises), 'birds' (crows circle),
  'grass' (the grass ripples).
All names fictional.  run: python3 a_set_jettarmac_gravehill.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_platform_board import sign as _sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)

def sign(name, lines, w, h, loc, bg, fg, *a, **k):
    c = lambda v: ((v >> 16) & 255, (v >> 8) & 255, v & 255) if isinstance(v, int) else v
    return _sign(name, lines, w, h, loc, c(bg), c(fg), *a, **k)

def apron_fn(im, d):
    W, H_ = im.size; rr = random.Random(2281); d.rectangle([0, 0, W, H_], fill=(118, 120, 122))
    for k in range(3000):
        x = rr.randint(0, W); y = rr.randint(0, H_); v = rr.randint(95, 140)
        d.point((x, y), fill=(v, v, v + 2))
    for k in range(0, W, 128): d.line([(k, 0), (k, H_)], fill=(90, 92, 94), width=2)
    for k in range(0, H_, 128): d.line([(0, k), (W, k)], fill=(90, 92, 94), width=2)

def sedan(name, parent, loc, rz):
    g = node(name, parent, loc, (0, 0, rz))
    rbox(f'{name}_b', (1.9, 4.9, .7), (0, 0, .55), mat('JTM_Black', 0x0c0c0e, .6, .15, coat=1), g, .2)
    rbox(f'{name}_c', (1.7, 2.6, .55), (0, .2, 1.15), mat('JTM_Glass', 0x101418, .3, .05, coat=1), g, .2)
    for sx in (-1, 1):
        for sy in (-1, 1): torus(f'{name}_w{sx}{sy}', .3, .1, (sx * .9, sy * 1.5, .38), M_blackmatte(), g, 18, 6, rot=(0, PI / 2, 0))
    for sx in (-1, 1): box(f'{name}_hl{sx}', (.35, .03, .08), (sx * .6, -2.46, .7), glow('JTM_HL', 0xf0f4ff, 4), g)
    return g

def jet_tarmac(rt):
    rr = random.Random(2282)
    uv_box(box('apron', (80, 60, .1), (0, 0, -.05), mat('JTM_Apron', 0xffffff, 0, .7, tex=_tex('jtm_apron.jpg', (512, 512), apron_fn)), rt), 6.0)
    ym = mat('JTM_Yellow', 0xe8c020, 0, .6)
    for k in range(24): box(f'cl{k}', (.25, 1.4, .005), (-2 + k * 0, -26 + k * 2.4, .005), ym, rt)
    box('stopbar', (6, .3, .005), (-2, -2.5, .006), ym, rt)
    # jet: nose toward -y, centred x -2
    jet = node('jet', rt, (-2, 6, 0))
    fus = [(.0, -8.2), (.4, -7.9), (.85, -7.1), (1.15, -5.8), (1.25, -4), (1.25, 4), (1.1, 6.0), (.7, 7.6), (.25, 8.6), (.0, 8.8)]
    f = lathe('jet_fus', fus, (0, 0, 0), mat('JTM_White', 0xf4f4f2, .1, .2, coat=1), jet, 28)
    f.rotation_euler = (PI / 2, 0, 0); f.location = (0, 0, 2.2)
    f.rotation_euler = (-PI / 2, 0, 0)
    box('jet_stripe', (.02, 13, .25), (1.24, -.5, 2.0), mat('JTM_Stripe', 0x1a2a5a, .3, .3), jet)
    box('jet_stripe2', (.02, 13, .25), (-1.24, -.5, 2.0), mat('JTM_Stripe', 0x1a2a5a, .3, .3), jet)
    for k in range(7):
        for sx in (-1, 1): sphere(f'jet_win{sx}{k}', .17, (sx * 1.2, -3.8 + k * 1.05, 2.45), mat('JTM_Win', 0x101820, .5, .05, coat=1), jet, 10, 8, scale=(.3, 1, 1.1))
    for sx in (-1, 1):
        box(f'jet_cock{sx}', (.02, .6, .3), (sx * .8, -6.9, 2.8), mat('JTM_Win', 0x101820, .5, .05, coat=1), jet, rot=(0, 0, sx * .3))
    for sx in (-1, 1):
        w = node(f'jet_wing{sx}', jet, (sx * 1.0, .5, 1.6), (0, sx * -.06, 0))
        rbox(f'jet_wing{sx}_m', (8.0, 2.6, .22), (sx * 4.0, .6, 0), mat('JTM_White', 0xf4f4f2, .1, .2, coat=1), w, .1)
        box(f'jet_wl{sx}', (.15, .8, 1.3), (sx * 8.0, 1.6, .6), mat('JTM_White', 0xf4f4f2, .1, .2, coat=1), w, rot=(.4, 0, 0))
        sphere(f'jet_nav{sx}', .08, (sx * 8.0, 1.2, 0), glow(f'JTM_Nav{sx}', 0x20ff40 if sx > 0 else 0xff2020, 20), w, 6, 4)
    eng = []
    for sx in (-1, 1):
        e = node(f'jet_eng{sx}', jet, (sx * 2.0, 5.4, 2.8))
        lathe(f'jet_nac{sx}', [(.62, -1.4), (.7, -1.0), (.66, 1.2), (.45, 1.6)], (0, 0, 0), mat('JTM_White', 0xf4f4f2, .1, .2, coat=1), e, 20, close_top=False, close_bot=False).rotation_euler = (-PI / 2, 0, 0)
        box(f'jet_pyl{sx}', (.9, 1.4, .2), (-sx * .7, 0, 0), mat('JTM_White', 0xf4f4f2, .1, .2), e)
        fan = node(f'jet_fan{sx}', e, (0, -1.25, 0))
        cyl(f'jet_hub{sx}', .16, .2, (0, 0, 0), M_chrome(), fan, 12, rot=(PI / 2, 0, 0))
        for b in range(14): box(f'jet_bl{sx}{b}', (.06, .02, .55), (0, 0, 0), M_satin(), fan, rot=(0, b * 2 * PI / 14, .3)).location = (.3 * math.sin(b * 2 * PI / 14), 0, .3 * math.cos(b * 2 * PI / 14))
        eng.append(fan)
    tail = node('jet_tail', jet, (0, 7.4, 3.2))
    box('jet_fin', (.22, 2.2, 3.0), (0, .6, 1.4), mat('JTM_White', 0xf4f4f2, .1, .2, coat=1), tail, rot=(-.5, 0, 0))
    box('jet_tplane', (6.0, 1.4, .15), (0, 1.6, 2.8), mat('JTM_White', 0xf4f4f2, .1, .2, coat=1), tail)
    sign('jet_logo', ['KURO'], 1.4, .5, (.13, .6, 1.6), (244, 244, 242), (26, 42, 90), tail, rot=(0, 0, PI / 2), fs=120, emit=.1, res=(400, 150))
    beacon = node('beacon', tail, (0, 0, 0))
    sphere('jet_beacon', .1, (0, 2.0, 3.0), glow('JTM_Beacon', 0xff1010, 40), beacon, 8, 6)
    for (x, y, h) in ((0, -6.5, 1.6), (-1.6, 1.8, 1.4), (1.6, 1.8, 1.4)):
        stick(f'jet_gear{x}{y}', (x, y, h), (x, y, .35), .07, M_satin(), jet, 8)
        torus(f'jet_tyre{x}{y}', .28, .1, (x, y, .32), M_blackmatte(), jet, 16, 6, rot=(0, PI / 2, 0))
    # airstair (hinged at door, left side, front)
    st = node('airstair', jet, (-1.2, -5.0, 2.0))
    stp = node('stair_panel', st, (0, 0, 0))
    box('st_door', (.04, .95, 1.6), (.05, 0, .6), mat('JTM_Door2', 0xe8e8e6, .1, .3), st)
    for k in range(7): box(f'st_step{k}', (.3, .9, .04), (-.25 - k * .3, 0, -.15 - k * .27), mat('JTM_Step', 0x5a5c60, .7, .4), stp)
    for sy in (-1, 1): stick(f'st_rail{sy}', (-.1, sy * .45, .8), (-2.2, sy * .45, -1.0), .02, M_chrome(), stp, 6)
    box('carpet', (1.4, 9.0, .01), (-5.2, -9.5, .008), mat('JTM_Carpet', 0x8a0a14, 0, .9), rt, rot=(0, 0, 0)) if False else None
    box('carpet', (9.0, 1.3, .012), (-8.0, 1.0, .008), mat('JTM_Carpet', 0x8a0a14, 0, .9), rt)
    for k in range(5):
        for sy in (-1, 1):
            p = (-11.5 + k * 1.8, 1.0 + sy * 1.0, 0)
            stick(f'stan{k}{sy}', p, (p[0], p[1], .95), .025, mat('JTM_Gold', 0xd8a840, .8, .3), rt, 8)
    for k, (x, y) in enumerate(((-14, -1.5), (-14, 3.5))): sedan(f'sedan{k}', rt, (x, y, 0), PI / 2)
    # hangar behind
    hg = node('hangar', rt, (0, 26, 0))
    hm = mat('JTM_Hangar', 0xc8ccd0, .5, .4)
    box('hg_back', (36, .3, 12), (0, 6, 6), hm, hg)
    for sx in (-1, 1): box(f'hg_side{sx}', (.3, 12, 12), (sx * 18, 0, 6), hm, hg)
    for k in range(9):
        box(f'hg_roof{k}', (36.4, 1.4, .3), (0, -5.4 + k * 1.4, 12.2 + 2.0 * math.sin(k / 8 * PI)), hm, hg, rot=(.3 * math.cos(k / 8 * PI), 0, 0))
    box('hg_header', (36.4, .5, 2.0), (0, -6, 11.0), hm, hg)
    sign('hg_sign', ['KURO AVIATION'], 12, 1.4, (0, -6.3, 11.0), (200, 204, 208), (26, 42, 90), hg, fs=160, emit=.3, res=(1200, 140))
    doors = []
    for k in range(4):
        dr = node(f'hg_door{k}', hg, (-13.5 + k * 9, -6, 0))
        box(f'hg_d{k}', (8.8, .25, 10), (0, 0, 5), mat('JTM_Door', 0xa8aeb4, .6, .4), dr)
        for z in range(1, 10, 2): box(f'hg_d{k}_rib{z}', (8.8, .3, .08), (0, -.02, z), M_satin(), dr)
        doors.append(dr)
    box('hg_floor', (35.6, 12, .02), (0, 0, .01), mat('JTM_HFloor', 0xd8dadc, .1, .2, coat=.8), hg)
    for k in range(4): box(f'hg_lamp{k}', (6, .6, .1), (-12 + k * 8, 0, 11.5), glow('JTM_HLamp', 0xf4f8ff, 6), hg)
    ft = node('fueltruck', rt, (9, 2, 0), (0, 0, .4))
    rbox('ft_cab', (2.2, 2.0, 2.2), (0, -3.2, 1.3), mat('JTM_Truck', 0xd8d8d2, .2, .4), ft, .15)
    cyl('ft_tank', 1.0, 5.0, (0, -2.2, 1.6), mat('JTM_Tank', 0xe8e8e4, .6, .3), ft, 18, rot=(-PI / 2, 0, 0))
    sign('ft_s', ['JET A-1'], 2.0, .5, (1.02, .3, 1.6), (232, 232, 228), (200, 30, 30), ft, rot=(0, 0, PI / 2), fs=90, emit=.1, res=(400, 100))
    for sx in (-1, 1):
        for sy in (-3, 0, 2): torus(f'ft_w{sx}{sy}', .45, .15, (sx * 1.1, sy, .55), M_blackmatte(), ft, 16, 6, rot=(0, PI / 2, 0))
    for k in range(6): lathe(f'cone{k}', [(.18, 0), (.03, .6)], (rr.uniform(-6, 6) + 4 * (k % 2), rr.uniform(-8, -3), 0), mat('JTM_Cone', 0xf06010, 0, .5), rt, 10)
    lights = node('lights', rt)
    for k, x in enumerate((-22, 22)):
        stick(f'mast{k}', (x, -10, 0), (x, -10, 16), .25, M_satin(), rt, 8)
        box(f'flood{k}', (2.4, .6, 1.0), (x, -10, 16.4), glow('JTM_Flood', 0xfff4e0, 12), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(stp, 'stairs', 'rotation_euler', [(0, (0, 2.3, 0)), (.3, (0, 2.3, 0)), (1.0, (0, 0, 0)), (D_, (0, 0, 0))])
    clip(beacon, 'beacon', 'scale', [k for t in range(6) for k in ((t, (1, 1, 1)), (t + .1, (1, 1, 1)), (t + .12, OFF), (t + .98, OFF))], linear=True)
    for fan in eng: clip(fan, 'engines', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 60, 0))], linear=True)
    for i, dr in enumerate(doors):
        x0 = dr.location.x; dx = -1 if i < 2 else 1
        clip(dr, 'doors', 'location', [(0, (x0, -6, 0)), (.3, (x0, -6, 0)), (1.0, (x0 + dx * (4.5 if i in (1, 2) else 2.0), -6.3 - .4 * (i in (1, 2)), 0)), (D_, (x0 + dx * (4.5 if i in (1, 2) else 2.0), -6.3 - .4 * (i in (1, 2)), 0))])
    return rt

def grass_fn(im, d):
    W, H_ = im.size; rr = random.Random(2283); d.rectangle([0, 0, W, H_], fill=(92, 130, 56))
    for k in range(6000):
        x = rr.randint(0, W); y = rr.randint(0, H_)
        d.line([(x, y), (x + rr.randint(-2, 2), y - rr.randint(3, 8))], fill=rr.choice([(80, 118, 46), (110, 150, 66), (126, 160, 76), (70, 100, 40)]), width=1)

def grave_hill(rt):
    rr = random.Random(2284)
    gm = mat('GRV_Grass', 0xffffff, 0, .9, tex=_tex('grv_grass.jpg', (512, 512), grass_fn))
    # terraces rising to +y
    for k in range(4):
        uv_box(box(f'terrace{k}', (30, 6.5, .6 + k * 1.2), (0, -9 + k * 6, (.6 + k * 1.2) / 2 - .3), gm, rt), 2.0)
        if k: box(f'tw{k}', (30, .5, 1.3), (0, -12.25 + k * 6, .3 + 1.2 * k - .6), mat('GRV_Stone', 0x8a8680, 0, .85), rt)
    box('steps_g', (2, 18, .05), (-11, -3, 0), mat('GRV_Path', 0xb8aa90, 0, .9), rt, rot=(-math.atan2(3.6, 18), 0, 0)) if False else None
    for k in range(18): box(f'stair{k}', (2.0, 1.0, .25), (-11, -6.0 + k * 1.0, .3 + 1.2 * max(0, min(3, int((-6.0 + k + 12.25) / 6))) + .05), mat('GRV_Stone', 0x8a8680, 0, .85), rt)
    smoke = []
    for t in range(1, 4):
        z0 = .3 + t * 1.2
        for j in range(3 if t < 3 else 2):
            x = -5 + j * 6 + (t % 2) * 2; y = -9 + t * 6 + .5
            gr = node(f'grave{t}{j}', rt, (x, y, z0))
            sphere(f'gr{t}{j}_mound', 1.6, (0, .8, 0), mat('GRV_Mound', 0x6a9a3e, 0, .9), gr, 20, 12, scale=(1, 1.1, .5))
            torus(f'gr{t}{j}_ring', 1.75, .14, (0, .8, .1), mat('GRV_Stone', 0x8a8680, 0, .85), gr, 24, 6, arc=1.4 * PI, a0=-.2 * PI) if False else None
            for s in range(10):
                a = -.1 * PI + s * 1.2 * PI / 9
                box(f'gr{t}{j}_hs{s}', (.4, .25, .4), (1.8 * math.cos(a), .8 + 1.9 * math.sin(a), .15), mat('GRV_Stone', 0x8a8680, 0, .85), gr, rot=(0, 0, a))
            box(f'gr{t}{j}_stone', (.55, .2, 1.1), (0, -.9, .55), mat('GRV_Granite', 0x6a6a6e, .2, .3, coat=.6), gr)
            sign(f'gr{t}{j}_ins', ['KURO公', '之墓'], .4, .7, (0, -1.01, .6), (106, 106, 110), (230, 230, 228), gr, fs=56, emit=0, res=(160, 280))
            box(f'gr{t}{j}_table', (1.2, .6, .08), (0, -1.6, .45), mat('GRV_Granite', 0x6a6a6e, .2, .3, coat=.6), gr)
            for sx in (-1, 1): box(f'gr{t}{j}_tl{sx}', (.15, .5, .42), (sx * .45, -1.6, .21), mat('GRV_Granite', 0x6a6a6e, .2, .3), gr)
            box(f'gr{t}{j}_mat', (1.4, 1.0, .02), (0, -2.6, .01), mat('GRV_Mat', 0xc8b088, 0, .9), gr)
            if t == 1 and j == 1:
                for s, c in enumerate((0xc82a2a, 0xf0d040, 0xe8e0d0)):
                    lathe(f'gr_plate{s}', [(0, 0), (.1, 0), (.13, .03)], (-.4 + s * .4, -1.6, .49), mat('GRV_Plate', 0xf0f0ec, 0, .3), gr, 12, close_top=False)
                    sphere(f'gr_fruit{s}', .07, (-.4 + s * .4, -1.6, .55), mat(f'GRV_Fruit{s}', c, 0, .4), gr, 10, 8)
                lathe('gr_cup', [(0, 0), (.03, 0), (.04, .06)], (.55, -1.6, .49), M_chrome(), gr, 10, close_top=False)
                stick('gr_incense', (-.6, -1.6, .49), (-.6, -1.6, .7), .004, mat('GRV_Inc', 0x5a2a1a, 0, .8), gr, 3)
                sm = node('incense_smoke', gr, (-.6, -1.6, .72))
                for s in range(8): sphere(f'gr_sm{s}', .03 + s * .012, (math.sin(s) * .03 * s, 0, s * .1), mat('GRV_Smoke', 0xd8d8d8, 0, .9, alpha=.25), sm, 6, 4)
                smoke.append(sm)
            for sx in (-1, 1):
                lg = node(f'gr{t}{j}_lantern{sx}', gr, (sx * 1.2, -1.9, 0))
                box(f'gr{t}{j}_lb{sx}', (.18, .18, .6), (0, 0, .3), mat('GRV_Stone', 0x8a8680, 0, .85), lg)
                box(f'gr{t}{j}_lh{sx}', (.3, .3, .24), (0, 0, .72), mat('GRV_Stone', 0x8a8680, 0, .85), lg)
                lathe(f'gr{t}{j}_lr{sx}', [(.27, 0), (.0, .18)], (0, 0, .84), mat('GRV_Stone', 0x8a8680, 0, .85), lg, 4).rotation_euler = (0, 0, PI / 4)
    for sx in (-1, 1):
        fg = node(f'figure{sx}', rt, (sx * 3.5, 3.3, 2.7))
        box(f'fig{sx}_b', (.55, .45, 1.4), (0, 0, .7), mat('GRV_Stone', 0x8a8680, 0, .85), fg)
        sphere(f'fig{sx}_h', .26, (0, 0, 1.6), mat('GRV_Stone', 0x8a8680, 0, .85), fg, 12, 8, scale=(1, .9, 1.2))
        box(f'fig{sx}_hat', (.5, .4, .12), (0, 0, 1.86), mat('GRV_Stone', 0x8a8680, 0, .85), fg)
    pines = []
    for k in range(16):
        x = rr.choice((-1, 1)) * rr.uniform(8, 14); y = rr.uniform(-6, 11)
        z = max(0, min(3, int((y + 12.25) / 6))) * 1.2 + .3
        pn = node(f'pine{k}', rt, (x, y, z))
        h = rr.uniform(5, 8)
        stick(f'pn{k}_t', (0, 0, 0), (rr.uniform(-.6, .6), 0, h), .18, mat('GRV_Bark', 0x3a2a20, 0, .9), pn, 8)
        cr = node(f'pn{k}_c', pn, (0, 0, h * .7))
        for j in range(6): sphere(f'pn{k}_n{j}', rr.uniform(.8, 1.3), (rr.uniform(-1.2, 1.2), rr.uniform(-1.2, 1.2), rr.uniform(0, 1.6)), mat('GRV_Pine', 0x2a4a26, 0, .85), cr, 8, 6, scale=(1, 1, .5))
        pines.append(cr)
    for k in range(7): rbox(f'ridge{k}', (rr.uniform(20, 30), 8, rr.uniform(5, 12)), (-60 + k * 20, -40, -3), mat('GRV_Ridge', 0x5a7050, 0, .9), rt, 3)
    plane_uv('valley', 200, 40, (0, -30, -4), mat('GRV_Valley', 0x7a9a5a, 0, .9), rt, rot=(-PI / 2, 0, 0))
    birds = node('birds', rt, (0, 0, 12))
    for k in range(4):
        b = node(f'bird{k}', birds, (6 * math.cos(k * 1.6), 6 * math.sin(k * 1.6), k * .6))
        for sx in (-1, 1): box(f'bd{k}_w{sx}', (.5, .12, .02), (sx * .25, 0, 0), M_blackmatte(), b, rot=(0, sx * .3, 0))
        sphere(f'bd{k}_b', .08, (0, 0, 0), M_blackmatte(), b, 6, 4, scale=(.8, 1.6, .8))
    lights = node('lights', rt)
    sphere('sun_disc', 3, (40, 60, 40), glow('GRV_Sun', 0xfff0d8, 3), lights, 10, 6)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, cr in enumerate(pines): clip(cr, 'pines', 'rotation_euler', [(t / 10, (.04 * math.sin(t / 10 * 1.1 + i), .03 * math.sin(t / 10 * 1.4 + i), 0)) for t in range(61)])
    for sm in smoke: clip(sm, 'incense', 'scale', [(t / 10, (1 + .3 * math.sin(t / 10 * 2), 1, 1 + .4 * (t / 60))) for t in range(61)])
    clip(birds, 'birds', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 2 * PI))], linear=True)
    terr = [o for o in rt.children if o.name.startswith('terrace')]
    for o in terr[:1]: clip(o, 'grass', 'scale', [(t / 10, (1, 1, 1 + .004 * math.sin(t / 10 * 3))) for t in range(61)])
    return rt

for f in (jet_tarmac, grave_hill): f.keep_origin = True
ASSETS = {'ka_set_jet_tarmac': jet_tarmac, 'ka_set_grave_hill': grave_hill}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
