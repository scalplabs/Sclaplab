"""Ride-cabin sets with views: a mountain cable-car cabin, and a Ferris-wheel gondola at night.
ka_set_cablecar: KURO 케이블카 cabin (2.6 x 1.9 m inside) hanging from a steel hanger on a haul rope, wrap-around
  glazing, bench seats at both ends, grab rails, a route map, and a valley of forested mountains and a lake far below,
  with the next tower and a passing cabin.  Clips: 'travel' (the cabin and its hanger glide along the rope),
  'sway' (the cabin rocks gently).
ka_set_wheel_cabin: KURO 대관람차 gondola (round, 2 m across) near the top of a lit Ferris wheel: curved windows, two
  facing bench seats, a small table, an intercom, the wheel rim with LED bulbs and neighbouring gondolas, and the night
  city skyline across a river.  Clips: 'ride' (the view sinks as the gondola climbs past the top), 'lights'
  (the wheel LEDs chase).
All names fictional (KURO).  run: python3 a_set_cablecar_wheelcab.py [name ...]"""
import sys, os, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_platform_board import sign, glow
from a_set_beach_summit import noise2, grid_mesh, pine
from a_set_river_alley import skyline_png

PI = math.pi
OFF = (.001, .001, .001)

def M_glass(): return mat('CC_Glass', 0xffffff, 0, .01, transm=1, alpha=.12)

def cabin_shell(name, parent, W, D, H, col):
    g = node(name, parent)
    shell = mat(f'CC_Shell{col:06x}', col, .4, .25, coat=1)
    box(f'{name}_floor', (W, D, .08), (0, 0, .04), mat('CC_Floor', 0x2a2a2e, 0, .7, ntex='concrete_nrm.jpg', nstr=.5), g)
    box(f'{name}_roof', (W + .1, D + .1, .12), (0, 0, H), shell, g)
    box(f'{name}_skirt_f', (W, .05, .7), (0, -D / 2, .4), shell, g); box(f'{name}_skirt_b', (W, .05, .7), (0, D / 2, .4), shell, g)
    box(f'{name}_skirt_l', (.05, D, .7), (-W / 2, 0, .4), shell, g); box(f'{name}_skirt_r', (.05, D, .7), (W / 2, 0, .4), shell, g)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'{name}_post{sx}{sy}', (.08, .08, H - .75), (sx * (W / 2 - .04), sy * (D / 2 - .04), .75 + (H - .75) / 2), shell, g)
    box(f'{name}_glass_f', (W, .02, H - .82), (0, -D / 2, .75 + (H - .82) / 2), M_glass(), g)
    box(f'{name}_glass_b', (W, .02, H - .82), (0, D / 2, .75 + (H - .82) / 2), M_glass(), g)
    box(f'{name}_glass_l', (.02, D, H - .82), (-W / 2, 0, .75 + (H - .82) / 2), M_glass(), g)
    box(f'{name}_glass_r', (.02, D, H - .82), (W / 2, 0, .75 + (H - .82) / 2), M_glass(), g)
    return g

def cablecar(rt):
    # valley terrain far below the cabin (cabin floor at z=0, valley ~ -220)
    xs = np.linspace(-1200, 1200, 81); ys = np.linspace(-1200, 1200, 81)
    N = noise2(81, 81, 9, 5); X, Y = np.meshgrid(xs, ys)
    dist = np.abs(X * .3 + Y * .1) / 1200
    Z = -230 + 420 * N * np.clip(dist * 2.2, .15, 1.6) + 120 * np.clip(dist * 3 - .5, 0, 1)
    grid_mesh('valley', xs, ys, Z, mat('CC_Forest', 0x2e4a26, 0, .95), rt)
    box('lake', (900, 180, .5), (-120, 100, -215), mat('CC_Lake', 0x3a5a70, .2, .05, coat=1), rt, rot=(0, 0, .3))
    r = random.Random(4)
    for q in range(40):
        x, y = r.uniform(-120, 120), r.uniform(-60, 120)
        pine(f'ptree{q}', rt, (x, y, -228 + 30 * N[40 + int(y / 30), 40 + int(x / 30)] * 0), r.uniform(10, 18))
    # haul rope along +y, slight downhill
    stick('rope_a', (0, -400, 3.4 + 40), (0, 400, 3.4 - 40), .03, M_blackmatte(), rt, 6)
    stick('rope_b', (6, -400, 3.4 + 40), (6, 400, 3.4 - 40), .03, M_blackmatte(), rt, 6)
    tw = node('tower', rt, (3, 70, 0))
    for sx in (-1, 1): stick(f'tw_leg{sx}', (sx * 6, 0, -230), (sx * 1.2, 0, 3.6 - 7), .6, mat('CC_Tower', 0x8a8c90, .7, .4), tw, 8)
    box('tw_head', (8.5, 1.2, 1.0), (0, 0, 3.6 - 7 + .3), mat('CC_Tower', 0x8a8c90, .7, .4), tw)
    ride = node('ride', rt)
    hang = node('hanger', ride, (0, 0, 3.4))
    box('hg_grip', (.4, .6, .3), (0, 0, 0), M_satin(), hang)
    stick('hg_arm', (0, 0, 0), (0, 0, -1.25), .06, M_satin(), hang, 8)
    box('hg_bar', (.12, 1.4, .1), (0, 0, -1.25), M_satin(), hang)
    W, D, H = 2.6, 1.9, 2.15
    cab = node('cabin', ride, (0, 0, 0))
    cabin_shell('cc', cab, W, D, H, 0xd82a2a)
    for sx in (-1, 1):
        rbox(f'bench{sx}', (.45, D - .2, .1), (sx * (W / 2 - .3), 0, .48), mat('CC_Seat', 0x2a3a5a, 0, .6), cab, .03)
        rbox(f'bench_back{sx}', (.08, D - .2, .45), (sx * (W / 2 - .09), 0, .78), mat('CC_Seat', 0x2a3a5a, 0, .6), cab, .03)
        box(f'bench_base{sx}', (.45, D - .2, .45), (sx * (W / 2 - .3), 0, .23), mat('CC_Base', 0x3a3a3e, .4, .5), cab)
    stick('grab_rail', (-.8, 0, H - .25), (.8, 0, H - .25), .02, M_chrome(), cab, 8)
    for sx in (-1, 1): stick(f'grab_drop{sx}', (sx * .8, 0, H - .25), (sx * .8, 0, H - .06), .015, M_chrome(), cab, 6)
    sign('cc_map', ['KURO 케이블카', '하부역 ─── 정상역 2.4km'], .7, .25, (0, -D / 2 + .04, .62), (240, 240, 236), (180, 30, 30), cab, rot=(0, 0, PI), res=(560, 200), emit=0)
    sign('cc_no', ['07'], .3, .2, (W / 2 + .03, 0, H - .25), (216, 42, 42), (255, 255, 255), cab, rot=(0, 0, -PI / 2), res=(150, 100), emit=0)
    # passing cabin on the other rope
    pc = node('passing', rt, (6, 30, -2.6))
    cabin_shell('pc', pc, W, D, H, 0xf0c020)
    stick('pc_arm', (0, 0, H), (0, 0, 3.4 + 2.6 - .3), .06, M_satin(), pc, 8)
    lights = node('lights', cab)
    box('cc_ceil_light', (1.2, .1, .02), (0, 0, H - .07), glow('CC_Light', 0xfff4e4, 6), lights)
    D_ = 4.0
    clip(ride, 'travel', 'location', [(0, (0, 0, 0)), (4.0, (0, 12, -1.2))], linear=True)
    clip(cab, 'sway', 'rotation_euler', [(t, (.035 * math.sin(t * 1.6), .02 * math.sin(t * 1.1 + 1), 0)) for t in [i * .25 for i in range(17)]])
    clip(hang, 'sway', 'rotation_euler', [(t, (.035 * math.sin(t * 1.6), .02 * math.sin(t * 1.1 + 1), 0)) for t in [i * .25 for i in range(17)]])
    p = tuple(pc.location)
    clip(pc, 'travel', 'location', [(0, p), (4.0, (p[0], p[1] - 14, p[2] + 1.4))], linear=True)
    pc.location = p
    return rt

def wheel_cabin(rt):
    skyline_png(os.path.join(TEX, 'ra_skyline.png'))
    view = node('view', rt)
    plane_uv('skyline', 900, 260, (0, 700, 40), mat('WC_Sky', 0xffffff, 0, 1, emit_tex='ra_skyline.png', emit_s=3, tex='ra_skyline.png', tex_alpha=True), view)
    plane_uv('skyline_b', 900, 260, (-700, 0, 40), mat('WC_Sky', 0xffffff, 0, 1, emit_tex='ra_skyline.png', emit_s=3, tex='ra_skyline.png', tex_alpha=True), view, rot=(0, 0, PI / 2))
    box('river', (2000, 300, .5), (0, 420, -60), mat('WC_River', 0x0a1420, .2, .05, coat=1), view)
    box('land', (2000, 1400, .5), (0, -300, -61), mat('WC_Land', 0x0a0c10, 0, .9), view)
    r = random.Random(2)
    for q in range(120):
        sphere(f'citylight{q}', r.uniform(.6, 1.4), (r.uniform(-500, 500), r.uniform(-600, 250), -59), glow(f'WC_City{q % 3}', (0xffd8a0, 0xa0d0ff, 0xffffff)[q % 3], 20), view, 6, 4)
    # wheel structure around the gondola (wheel axis along x, centre below)
    R = 40.0
    wh = node('wheel', rt, (0, 0, -R + 1.0))
    rim_m = mat('WC_Rim', 0x4a4e56, .8, .35)
    torus('rim_a', R, .25, (-2.6, 0, 0), rim_m, wh, 96, 8, rot=(0, PI / 2, 0))
    torus('rim_b', R, .25, (2.6, 0, 0), rim_m, wh, 96, 8, rot=(0, PI / 2, 0))
    leds = [node(f'leds{k}', wh) for k in range(2)]
    for q in range(160):
        a = q * 2 * PI / 160
        for sx in (-2.6, 2.6):
            sphere(f'led{q}{sx}', .18, (sx, R * math.cos(a), R * math.sin(a)), glow(f'WC_LED{q % 2}', (0xff40c0, 0x40d0ff)[q % 2], 30), leds[q % 2], 6, 4)
    for q in range(16):
        a = q * 2 * PI / 16
        stick(f'spoke{q}', (0, 0, 0), (0, R * math.cos(a), R * math.sin(a)), .12, rim_m, wh, 6)
    for q in (-2, -1, 1, 2):
        a = PI / 2 + q * 2 * PI / 24
        nb = node(f'nb{q}', wh, (0, R * math.cos(a), R * math.sin(a) - 1.2), (-a + PI / 2, 0, 0))
        cyl(f'nb{q}_body', 1.1, 2.1, (0, 0, 0), mat('WC_NbShell', 0x2a6ad8, .4, .3, coat=1), nb, 20)
        cyl(f'nb{q}_win', 1.12, .9, (0, 0, .2), glow('WC_NbWin', 0xffe0b0, 4), nb, 20)
    # gondola interior (axis level, floor at z=0)
    gd = node('gondola', rt)
    cyl('gd_floor', 1.0, .08, (0, 0, .04), mat('WC_Floor', 0x2a2a30, 0, .7), gd, 32)
    lathe('gd_lower', [(1.0, 0), (1.04, 0), (1.04, .7), (1.0, .7), (1.0, 0)], (0, 0, .07), mat('WC_Shell', 0x2a6ad8, .4, .3, coat=1, double=True), gd, 32, close_top=False, close_bot=False)
    lathe('gd_glass', [(1.0, 0), (1.01, 0), (1.01, 1.21), (1.0, 1.21), (1.0, 0)], (0, 0, .77), M_glass(), gd, 32, close_top=False, close_bot=False)
    lathe('gd_dome', [(0, .25), (.6, .22), (1.0, .05), (1.03, 0), (0, 0)], (0, 0, 1.98), mat('WC_Shell', 0x2a6ad8, .4, .3, coat=1), gd, 32)
    for q in range(6):
        a = q * PI / 3
        stick(f'gd_mull{q}', (1.0 * math.cos(a), 1.0 * math.sin(a), .77), (1.0 * math.cos(a), 1.0 * math.sin(a), 1.98), .03, M_satin(), gd, 6)
    for sy in (-1, 1):
        rbox(f'gd_seat{sy}', (1.3, .45, .1), (0, sy * .55, .46), mat('WC_Seat', 0x8a1a2a, 0, .6), gd, .04)
        rbox(f'gd_seatback{sy}', (1.3, .08, .4), (0, sy * .8, .72), mat('WC_Seat', 0x8a1a2a, 0, .6), gd, .04, rot=(sy * -.25, 0, 0))
    cyl('gd_table', .2, .03, (0, 0, .66), M_walnut(), gd, 20); stick('gd_tleg', (0, 0, .08), (0, 0, .65), .02, M_satin(), gd, 6)
    box('gd_intercom', (.1, .03, .14), (.95, 0, 1.0), M_blackmatte(), gd, rot=(0, 0, PI / 2))
    sign('wc_no', ['KURO 대관람차  23'], .6, .1, (0, -.99, .7), (42, 106, 216), (255, 255, 255), gd, rot=(0, 0, 0), res=(500, 84), emit=0)
    box('gd_light', (.3, .3, .02), (0, 0, 2.15), glow('WC_Light', 0xffe8c8, 3), gd)
    D_ = 4.0
    clip(wh, 'ride', 'rotation_euler', [(0, (0, 0, 0)), (4.0, (.08, 0, 0))], linear=True)
    clip(view, 'ride', 'location', [(0, (0, 0, -6)), (2.0, (0, 0, -6.4)), (4.0, (0, 0, -6))])
    clip(leds[0], 'lights', 'scale', [(t, (1, 1, 1) if int(t * 4) % 2 == 0 else OFF) for t in [i / 8 for i in range(33)]])
    clip(leds[1], 'lights', 'scale', [(t, OFF if int(t * 4) % 2 == 0 else (1, 1, 1)) for t in [i / 8 for i in range(33)]])
    view.location = (0, 0, -6)
    return rt

for f in (cablecar, wheel_cabin): f.keep_origin = True
ASSETS = {'ka_set_cablecar': cablecar, 'ka_set_wheel_cabin': wheel_cabin}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
