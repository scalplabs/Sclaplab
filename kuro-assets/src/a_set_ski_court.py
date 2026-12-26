"""Outdoor sets: a ski slope with a chair lift, and a neighbourhood basketball court.
ka_set_ski_slope: KURO 스키장 (about 60 x 120 m of slope): a long snow run between pine-covered ridges, a chairlift with
  towers, a cable and moving 4-seat chairs, a base lodge with a glowing window wall and a sign, safety nets and orange
  fences, trail markers, night-ski floodlights on poles, groomed snow and distant mountains.
  Clips: 'illuminate' (floodlights), 'lift' (chairs travel up the cable).
ka_set_basketball_court: KURO 농구장 in a park (about 30 x 20 m): an outdoor court with painted lines and a centre logo,
  two hoops with backboards and chain nets, a chain-link fence, benches with water bottles and a gym bag, light poles,
  trees, a drinking fountain and apartment blocks behind.  Clips: 'illuminate', 'shot' (a ball arcs into the hoop).
All names fictional (KURO).  run: python3 a_set_ski_court.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np
from PIL import Image, ImageDraw
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_platform_board import sign, glow
from a_set_beach_summit import pine, noise2, grid_mesh

PI = math.pi
OFF = (.001, .001, .001)

def M_snow(): return mat('SK_Snow', 0xf4f8fc, 0, .6, ntex='sand_nrm.jpg', nstr=.4)

def ski_slope(rt):
    xs = np.linspace(-40, 40, 81); ys = np.linspace(-20, 120, 141)
    N = noise2(len(xs), len(ys), 41, 4)
    X, Y = np.meshgrid(xs, ys)
    Z = Y * .32 + (np.abs(X) / 14) ** 2 * 4 + N * 2.0
    Z[np.abs(X) < 12] = (Y * .32)[np.abs(X) < 12] + N[np.abs(X) < 12] * .3
    Z[Y < 5] = np.maximum(Z[Y < 5], 0) * (Y[Y < 5] > 0) + 0
    Z = np.maximum(Z, 0)
    grid_mesh('slope', xs, ys, Z, M_snow(), rt)
    # pines on ridges
    r = random.Random(3)
    for k in range(90):
        x = r.choice((-1, 1)) * r.uniform(15, 38); y = r.uniform(5, 115)
        i = int((x + 40) / 80 * 80); j = int((y + 20) / 140 * 140)
        pine(f'pine{k}', rt, (x, y, float(Z[j, i])), r.uniform(5, 9), 0, mat('SK_Pine', 0x1e3a28, 0, .85))
    # lift towers + cable + chairs along x=-9
    lift_x = -9.0
    tower_y = [0, 25, 50, 75, 100]
    for k, y in enumerate(tower_y):
        z0 = y * .32
        stick(f'tower{k}', (lift_x, y, z0), (lift_x, y, z0 + 9), .25, mat('SK_Tower', 0x5a6a7a, .5, .4), rt, 8)
        box(f'tower_arm{k}', (3.0, .3, .3), (lift_x, y, z0 + 9), mat('SK_Tower', 0x5a6a7a, .5, .4), rt)
    for s in (-1, 1): stick(f'cable{s}', (lift_x + s * 1.3, 0, 8.9), (lift_x + s * 1.3, 100, 100 * .32 + 8.9), .03, M_blackmatte(), rt, 4)
    chairs = node('chairs', rt)
    for q in range(10):
        t = q / 10; y = t * 100; z = y * .32 + 8.9
        cg = node(f'chair{q}', chairs, (lift_x + 1.3, y, z))
        stick(f'ch{q}_hanger', (0, 0, 0), (0, 0, -2.2), .03, M_satin(), cg, 6)
        box(f'ch{q}_seat', (1.8, .5, .08), (0, 0, -2.3), mat('SK_ChairSeat', 0x2a4a8a, 0, .5), cg)
        box(f'ch{q}_back', (1.8, .06, .5), (0, .25, -2.05), mat('SK_ChairSeat', 0x2a4a8a, 0, .5), cg)
        stick(f'ch{q}_bar', (-.9, -.4, -1.8), (.9, -.4, -1.8), .02, M_satin(), cg, 6)
    # base lodge
    ld = node('lodge', rt, (12, -12, 0))
    box('ld_body', (16, 8, 6), (0, 0, 3), mat('SK_LodgeWood', 0xffffff, 0, .6, tex='wood_pine_col.jpg'), ld)
    for s in (-1, 1): box(f'ld_roof{s}', (17, 5, .3), (0, s * 2.2, 7.2), mat('SK_Roof', 0x3a2a2a, 0, .6), ld, rot=(-s * .55, 0, 0))
    for s in (-1, 1): box(f'ld_roofsnow{s}', (17.2, 5, .2), (0, s * 2.25, 7.4), M_snow(), ld, rot=(-s * .55, 0, 0))
    box('ld_glass', (12, .05, 3.5), (0, 4.02, 2.2), glow('SK_LodgeWin', 0xffc880, 2.5), ld)
    for k in range(7): box(f'ld_mull{k}', (.12, .08, 3.5), (-6 + k * 2, 4.05, 2.2), mat('SK_Mull', 0x3a2a1a, 0, .6), ld)
    sign('sk_lodge', ['KURO 스키리조트'], 6.0, 1.0, (0, 4.06, 4.8), (40, 30, 26), (255, 240, 200), ld, rot=(0, 0, PI), res=(1200, 200), emit=2)
    # nets, fences, markers
    for k in range(12):
        y = 10 + k * 8; z = y * .32
        for s in (-1, 1):
            stick(f'net_post{k}{s}', (s * 12, y, z), (s * 12, y, z + 2), .05, mat('SK_Orange', 0xf07a20, 0, .5), rt, 6)
        box(f'net{k}', (.02, 8, 1.6), (12, y + 4, z + 1.4), mat('SK_Net', 0xf07a20, 0, .6, alpha=.5), rt, rot=(-.31, 0, 0))
        if k % 3 == 0: sign(f'sk_marker{k}', ['초급' if k < 4 else ('중급' if k < 8 else '상급')], .8, .4, (-11.5, y, z + 2.2), (40, 140, 60) if k < 4 else ((40, 80, 200) if k < 8 else (20, 20, 20)), (255, 255, 255), rt, rot=(0, 0, PI), res=(400, 200), emit=.6)
    lights = node('lights', rt)
    for k in range(6):
        y = 8 + k * 18; z = y * .32
        for s in (-1, 1):
            stick(f'flood_pole{k}{s}', (s * 13, y, z), (s * 13, y, z + 12), .12, M_satin(), rt, 6)
            box(f'flood{k}{s}', (1.0, .3, .6), (s * 12.7, y, z + 12), glow('SK_Flood', 0xfff4e0, 30), lights)
    lights.scale = OFF
    for k in range(5):
        sphere(f'mountain{k}', 60, (-160 + k * 80, 260, -10), mat(f'SK_Mtn{k % 2}', (0x6a7a8a, 0x8a96a4)[k % 2], 0, .9), rt, 16, 10, scale=(1, .4, .7))
        sphere(f'mountain_cap{k}', 60, (-160 + k * 80, 259, -9), M_snow(), rt, 16, 10, scale=(.55, .25, .76))
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(chairs, 'lift', 'location', [(0, (0, 0, 0)), (D_, (0, 10, 3.2))], linear=True)
    return rt

def court_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(46, 96, 150))
    d.rectangle([60, 60, W - 60, H_ - 60], fill=(200, 96, 60))
    w = 8; c = (245, 245, 240)
    d.rectangle([60, 60, W - 60, H_ - 60], outline=c, width=w)
    d.line([(W / 2, 60), (W / 2, H_ - 60)], fill=c, width=w)
    d.ellipse([W / 2 - 110, H_ / 2 - 110, W / 2 + 110, H_ / 2 + 110], outline=c, width=w)
    for s in (0, 1):
        x0 = 60 if s == 0 else W - 60
        x1 = x0 + (380 if s == 0 else -380)
        d.rectangle([min(x0, x1 + (0 if s == 0 else 0)), H_ / 2 - 120, max(x0, x1 if s == 0 else x0) , H_ / 2 + 120], outline=c, width=w)
        cx = x0 + (380 if s == 0 else -380)
        d.ellipse([cx - 120, H_ / 2 - 120, cx + 120, H_ / 2 + 120], outline=c, width=w)
        bx = x0 + (70 if s == 0 else -70)
        d.arc([bx - 460, H_ / 2 - 460, bx + 460, H_ / 2 + 460], -70 if s == 0 else 110, 70 if s == 0 else 250, fill=c, width=w)
    d.ellipse([W / 2 - 70, H_ / 2 - 70, W / 2 + 70, H_ / 2 + 70], fill=(46, 96, 150))
    d.text((W / 2, H_ / 2), 'KURO', fill=(255, 255, 255), anchor='mm', font=__import__('PIL.ImageFont', fromlist=['x']).truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 44))

def hoop(name, parent, loc, rz, nets):
    g = node(name, parent, loc, (0, 0, rz))
    stick(f'{name}_pole', (0, 0, 0), (0, 0, 3.2), .1, mat('HP_Pole', 0x2a4a8a, .4, .4), g, 12)
    stick(f'{name}_arm', (0, 0, 3.15), (0, -1.0, 3.15), .07, mat('HP_Pole', 0x2a4a8a, .4, .4), g, 10)
    box(f'{name}_board', (1.8, .05, 1.05), (0, -1.1, 3.35), mat('HP_Board', 0xf4f4f4, 0, .3), g)
    box(f'{name}_square', (.6, .052, .45), (0, -1.1, 3.15), mat('HP_Square', 0xd82a2a, 0, .4), g)
    box(f'{name}_square_in', (.54, .054, .39), (0, -1.1, 3.15), mat('HP_Board', 0xf4f4f4, 0, .3), g)
    torus(f'{name}_rim', .23, .012, (0, -1.38, 3.05), mat('HP_Rim', 0xf07a20, .6, .4), g, 24, 8)
    net = node(f'{name}_net', g, (0, -1.38, 3.05))
    for q in range(12):
        a = q * PI / 6
        stick(f'{name}_chain{q}', (.23 * math.cos(a), .23 * math.sin(a), 0), (.15 * math.cos(a + .3), .15 * math.sin(a + .3), -.4), .004, M_chrome(), net, 4)
    nets.append(net)
    return g

def basketball_court(rt):
    box('ground', (40, 30, .04), (0, 0, -.03), mat('BC_Grass', 0xffffff, 0, .95, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=.6), rt)
    uv_box(rt.children[-1], .2)
    plane_uv('court', 30, 18, (0, 0, .002), mat('BC_Court', 0xffffff, 0, .5, tex=_tex('bc_court.jpg', (1500, 900), court_tex), coat=.3), rt, rot=(-PI / 2, 0, 0))
    nets = []
    hoop('hoop_w', rt, (-14.2, 0, 0), PI / 2, nets)
    hoop('hoop_e', rt, (14.2, 0, 0), -PI / 2, nets)
    # fence
    fm = mat('BC_Fence', 0x8a9098, .7, .4, alpha=.45)
    for sx, sy, w, h_ in ((0, 9.5, 31, .02), (0, -9.5, 31, .02), (15.5, 0, .02, 19), (-15.5, 0, .02, 19)):
        box(f'fence{sx}{sy}', (w if w > 1 else .02, h_ if h_ > 1 else .02, 3.5), (sx, sy, 1.75), fm, rt)
    for k in range(17):
        for sy in (-9.5, 9.5): stick(f'fpost{k}{sy}', (-15.5 + k * 1.94, sy, 0), (-15.5 + k * 1.94, sy, 3.5), .03, M_satin(), rt, 6)
    # benches + bag + bottles
    for k, x in enumerate((-6, 6)):
        b = node(f'bench{k}', rt, (x, -10.6, 0))
        box(f'bench{k}_seat', (3.0, .4, .06), (0, 0, .45), mat('BC_Bench', 0xffffff, 0, .6, tex='wood_pine_col.jpg'), b)
        for sx in (-1, 1): box(f'bench{k}_leg{sx}', (.06, .38, .44), (sx * 1.4, 0, .22), M_satin(), b)
        for q in range(2): cyl(f'bench{k}_bottle{q}', .035, .22, (-1 + q * .3, 0, .59), mat('BC_Bottle', 0x8ac8f0, 0, .05, transm=.8, alpha=.5), b, 12)
    rbox('gym_bag', (.6, .3, .3), (-5.2, -10.6, .63), mat('BC_Bag', 0x1a1a1a, 0, .6), rt, .1)
    sphere('spare_ball', .12, (-4.6, -10.4, .12), mat('BC_Ball', 0xd8601a, 0, .7, ntex='leather_black_nrm.jpg', nstr=.8), rt, 16, 12)
    # light poles + trees + fountain + apartments
    lights = node('lights', rt)
    for k, (x, y) in enumerate(((-12, -10.5), (12, -10.5), (-12, 10.5), (12, 10.5))):
        stick(f'lpole{k}', (x, y, 0), (x, y, 8), .1, M_satin(), rt, 8)
        box(f'lhead{k}', (1.0, .4, .2), (x, y + (.4 if y < 0 else -.4), 8), mat('BC_LHead', 0x3a3a3a, .5, .4), rt, rot=(.3 if y < 0 else -.3, 0, 0))
        box(f'lglow{k}', (.9, .35, .02), (x, y + (.4 if y < 0 else -.4), 7.88), glow('BC_Light', 0xfff4e0, 40), lights, rot=(.3 if y < 0 else -.3, 0, 0))
    lights.scale = OFF
    for k in range(12):
        r_ = random.Random(k); x = -18 + k * 3.3; y = r_.choice((-13, 13)) + r_.uniform(-1, 1)
        g = node(f'tree{k}', rt, (x, y, 0))
        stick(f'tree{k}_trunk', (0, 0, 0), (0, 0, 2.5), .15, mat('BC_Bark', 0x5a4030, 0, .9), g, 8)
        sphere(f'tree{k}_crown', 2.0, (0, 0, 3.8), mat('BC_Leaf', 0x3a7a3a, 0, .85), g, 14, 10, scale=(1, 1, .85))
    rbox('fountain', (.4, .4, .9), (16.5, -11.5, .45), M_satin(), rt, .05)
    for k in range(4):
        x = -21 + k * 14
        box(f'apt{k}', (12, 10, 40), (x, 30, 20), mat('BC_Apt', 0xe8e4dc, 0, .8), rt)
        for fl in range(12):
            box(f'apt{k}_balc{fl}', (11.6, .3, .1), (x, 24.85, 2 + fl * 3.2), mat('BC_AptBalc', 0x9aa8b0, .2, .4), rt)
        sign(f'bc_apt{k}', [f'KURO {101 + k}동'], 4, 1.2, (x, 24.9, 37), (232, 228, 220), (40, 60, 120), rt, res=(600, 180), emit=0)
    ball = node('ball', rt, (10.0, -.5, 1.9))
    sphere('ball_mesh', .12, (0, 0, 0), mat('BC_Ball', 0xd8601a, 0, .7, ntex='leather_black_nrm.jpg', nstr=.8), ball, 16, 12)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    arc = []
    for i in range(21):
        t = i / 20; x = 10.0 + (12.82 - 10.0) * t; y = -.5 + .5 * t; z = 1.9 + (3.15 - 1.9) * t + 2.2 * math.sin(t * PI)
        arc.append((t * 1.6, (x, y, z)))
    arc += [(1.9, (12.82, 0, 2.6)), (2.4, (12.82, .1, .12)), (2.8, (12.4, .3, .5)), (3.3, (12.0, .5, .12)), (D_, (11.7, .6, .12))]
    clip(ball, 'shot', 'location', arc)
    clip(nets[1], 'shot', 'scale', [(0, (1, 1, 1)), (1.6, (1, 1, 1)), (1.75, (.85, .85, 1.25)), (2.1, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

for f in (ski_slope, basketball_court): f.keep_origin = True
ASSETS = {'ka_set_ski_slope': ski_slope, 'ka_set_basketball_court': basketball_court}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
