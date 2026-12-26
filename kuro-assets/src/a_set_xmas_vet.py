"""Walk-in sets: a snowy Christmas plaza with an ice rink, and an animal hospital.
ka_set_xmas_plaza: KURO 광장 at Christmas (about 40 x 30 m): a 12 m Christmas tree wrapped in lights with ornaments and a
  star, an outdoor ice rink with boards and a rink-side bench, a row of wooden market stalls with glowing roofs and
  fictional shop signs, light arches over the walkway, snow-covered ground with drifts, lamp posts with wreaths, a
  carousel-style gift booth, snowmen and falling snow.  Clips: 'illuminate', 'twinkle' (tree lights twinkle), 'snow'.
ka_set_vet_clinic: KURO 동물병원 (about 8 x 6 m): a reception desk with a pet scale, a waiting area with benches and a
  pet-food shelf, an exam room behind a glass partition with a steel exam table, an examination lamp, a monitor showing
  an X-ray of a dog, vaccine fridge, kennels with doors, posters and a ceiling panel light.
  Clips: 'illuminate', 'kennel' (a kennel door opens).
All names fictional (KURO).  run: python3 a_set_xmas_vet.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np
from PIL import Image, ImageDraw
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow
from a_set_beach_summit import noise2, grid_mesh
from a_set_river_alley import skyline_png

PI = math.pi
OFF = (.001, .001, .001)
SNOW = None

def M_snow(): return mat('XM_Snow', 0xf4f8fc, 0, .7, ntex='sand_nrm.jpg', nstr=.6)

def xmas_plaza(rt):
    xs = np.linspace(-20, 20, 81); ys = np.linspace(-15, 15, 61)
    N = noise2(len(xs), len(ys), 31, 4); Z = (N - .4) * .25
    X, Y = np.meshgrid(xs, ys); Z[(np.abs(X) < 14) & (np.abs(Y) < 9)] *= .1
    grid_mesh('snow_ground', xs, ys, Z + .02, M_snow(), rt)
    # tree
    tr = node('tree', rt, (0, 4, 0))
    cyl('tree_trunk', .4, 1.5, (0, 0, .75), mat('XM_Trunk', 0x4a3020, 0, .9), tr, 12)
    green = mat('XM_Fir', 0x1a4a2a, 0, .85)
    for k in range(7):
        z0 = 1.2 + k * 1.5; r = 4.2 - k * .55
        lathe(f'tree_tier{k}', [(0, 0), (r, 0), (r * .92, .15), (0, 2.4)], (0, 0, z0), green, tr, 24)
        lathe(f'tree_snow{k}', [(r * .5, .9), (r * .8, .45), (r * .82, .42), (r * .52, .88)], (0, 0, z0), M_snow(), tr, 24)
    lit_a = node('tree_lights_a', tr); lit_b = node('tree_lights_b', tr)
    r_ = random.Random(1)
    for q in range(260):
        t = q / 260; z = 1.4 + t * 10.2; rad = max(.3, 4.0 * (1 - t) - .1) * .95; a = q * 2.399
        c = (0xffd070, 0xff4040, 0x40a0ff, 0xffffff)[q % 4]
        sphere(f'tl{q}', .07, (rad * math.cos(a), rad * math.sin(a), z), glow(f'XM_TL{c:06x}', c, 25), lit_a if q % 2 else lit_b, 6, 4)
    for q in range(40):
        t = r_.uniform(.05, .8); z = 1.6 + t * 9.5; rad = (4.0 * (1 - t)) * .9; a = r_.uniform(0, 2 * PI)
        c = (0xd82a2a, 0xf0c020, 0x2a6ad8, 0xe8e8f0)[q % 4]
        sphere(f'orn{q}', .16, (rad * math.cos(a), rad * math.sin(a), z), mat(f'XM_Orn{c:06x}', c, .8, .15, coat=1), tr, 12, 8)
    star = node('star', tr, (0, 0, 12.0))
    for q in range(5):
        a = q * 2 * PI / 5; box(f'star_ray{q}', (.25, .1, .9), (.35 * math.sin(a), 0, .35 * math.cos(a)), glow('XM_Star', 0xffe060, 30), star, rot=(0, a, 0))
    # rink
    rk = node('rink', rt, (-9, -3, 0))
    box('ice', (12, 8, .04), (0, 0, .04), mat('XM_Ice', 0xd8ecf8, .1, .05, coat=1, transm=.2), rk)
    for sx in (-1, 1): box(f'board_x{sx}', (.08, 8.1, 1.0), (sx * 6.04, 0, .5), mat('XM_Board', 0xf4f4f0, 0, .4), rk)
    for sy in (-1, 1): box(f'board_y{sy}', (12.1, .08, 1.0), (0, sy * 4.04, .5), mat('XM_Board', 0xf4f4f0, 0, .4), rk)
    box('board_rail_b', (12.1, .1, .06), (0, -4.04, 1.02), mat('XM_Rail', 0xd82a2a, 0, .4), rk)
    sign('xm_rink', ['KURO ICE RINK'], 3.0, .35, (0, -4.1, .6), (216, 42, 42), (255, 255, 255), rk, res=(1000, 116), emit=.5)
    box('bench', (3, .4, .45), (0, -5.0, .23), mat('XM_Bench', 0xffffff, 0, .6, tex='wood_pine_col.jpg'), rk)
    # market stalls
    names = ['따뜻한 뱅쇼', '군고구마', '수제 쿠키', '털모자', '오너먼트', '핫초코']
    for k in range(6):
        st = node(f'stall{k}', rt, (4 + (k % 3) * 4, -5 + (k // 3) * 6.5, 0), (0, 0, 0 if k < 3 else PI))
        box(f'st{k}_body', (3.0, 2.0, 2.2), (0, 0, 1.1), mat('XM_StallWood', 0xffffff, 0, .7, tex='wood_pine_col.jpg'), st)
        box(f'st{k}_open', (2.6, .05, 1.0), (0, -1.0, 1.4), glow('XM_StallIn', 0xffb060, 2.0), st)
        box(f'st{k}_counter', (2.8, .5, .08), (0, -1.2, 1.0), mat('XM_StallWood', 0xffffff, 0, .7, tex='wood_pine_col.jpg'), st)
        for s in (-1, 1): box(f'st{k}_roof{s}', (3.4, 1.4, .1), (0, s * .6, 2.55), mat('XM_Roof', 0x8a2a2a, 0, .6), st, rot=(-s * .45, 0, 0))
        for s in (-1, 1): box(f'st{k}_roofsnow{s}', (3.45, 1.4, .08), (0, s * .62, 2.63), M_snow(), st, rot=(-s * .45, 0, 0))
        sign(f'xm_stall{k}', [names[k]], 1.8, .35, (0, -1.04, 2.05), (40, 60, 40), (255, 240, 200), st, res=(800, 156), emit=1.2)
        for q in range(4): sphere(f'st{k}_bulb{q}', .06, (-1.2 + q * .8, -1.15, 2.25), glow('XM_StallBulb', 0xffd090, 25), st, 6, 4)
    # light arches + lamp posts
    lights = node('lights', rt)
    for k in range(5):
        x = -2 + k * 0; y = -12 + k * 2.4
        for q in range(24):
            a = PI * q / 23; sphere(f'arch{k}_{q}', .06, (3.5 * math.cos(a), y, 4.2 * math.sin(a) + .3), glow('XM_Arch', 0xfff0c0, 25), lights, 6, 4)
        torus(f'arch_frame{k}', 3.5, .03, (0, y, .3), M_blackmatte(), rt, 32, 6, rot=(PI / 2, 0, 0), arc=PI)
    for k, (x, y) in enumerate(((-5, -8), (5, -8), (-5, 8), (5, 8), (-14, 4), (14, -2))):
        stick(f'post{k}', (x, y, 0), (x, y, 4.0), .07, mat('XM_Post', 0x1a2a1a, .5, .4), rt, 10)
        sphere(f'post_lamp{k}', .25, (x, y, 4.1), glow('XM_Lamp', 0xffe0b0, 20), lights, 10, 8)
        torus(f'wreath{k}', .3, .08, (x, y - .1, 3.2), mat('XM_Wreath', 0x1a5a2a, 0, .8), rt, 16, 8, rot=(PI / 2, 0, 0))
        sphere(f'bow{k}', .07, (x, y - .2, 2.95), mat('XM_Bow', 0xd82a2a, 0, .4), rt, 8, 6)
    lights.scale = OFF
    # snowmen
    for k, (x, y) in enumerate(((-2.5, -1.5), (13, 6))):
        sm = node(f'snowman{k}', rt, (x, y, 0))
        for q, (r, z) in enumerate(((.55, .5), (.4, 1.25), (.28, 1.8))): sphere(f'sm{k}_b{q}', r, (0, 0, z), M_snow(), sm, 16, 12)
        lathe(f'sm{k}_nose', [(0, 0), (.04, 0), (0, .2)], (0, -.27, 1.8), mat('XM_Carrot', 0xf07a20, 0, .5), sm, 8).rotation_euler = (PI / 2, 0, 0)
        for s in (-1, 1): sphere(f'sm{k}_eye{s}', .03, (s * .09, -.25, 1.9), M_blackgloss(), sm, 6, 4)
        torus(f'sm{k}_scarf', .3, .06, (0, 0, 1.52), mat('XM_Scarf', 0xd82a2a, 0, .9), sm, 16, 8)
    # gift booth
    gb = node('gift_booth', rt, (11, 3, 0))
    cyl('gb_base', 2.0, .4, (0, 0, .2), mat('XM_GBBase', 0xd82a2a, 0, .5), gb, 24)
    for q in range(8): stick(f'gb_pole{q}', (1.8 * math.cos(q * PI / 4), 1.8 * math.sin(q * PI / 4), .4), (1.8 * math.cos(q * PI / 4), 1.8 * math.sin(q * PI / 4), 3.0), .05, mat('XM_Gold', 0xd8b040, 1, .3), gb, 8)
    lathe('gb_roof', [(0, 4.2), (2.3, 3.0), (2.3, 2.9), (0, 3.0)], (0, 0, 0), mat('XM_GBRoof', 0xf4f0e8, 0, .5), gb, 24)
    for q in range(10):
        r__ = random.Random(q); c = (0xd82a2a, 0x2a8a4a, 0xf0c020, 0x2a6ad8)[q % 4]
        rbox(f'gift{q}', (.4, .4, .3), (r__.uniform(-1.2, 1.2), r__.uniform(-1.2, 1.2), .55 + (q % 2) * .3), mat(f'XM_Gift{c:06x}', c, 0, .5), gb, .02)
    # skyline + snowfall
    skyline_png(os.path.join(TEX, 'ra_skyline.png'))
    plane_uv('city', 120, 30, (0, 60, 10), mat('XM_City', 0xffffff, 0, .9, tex='ra_skyline.png', emit_tex=True, emit_s=1.0, tex_alpha=True, double=True), rt)
    snow = node('snowfall', rt)
    rs = random.Random(5)
    for q in range(400): sphere(f'flake{q}', .03, (rs.uniform(-18, 18), rs.uniform(-13, 13), rs.uniform(0, 12)), mat('XM_Flake', 0xffffff, 0, .5, emit=0xffffff, emit_s=.5), snow, 4, 3)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(lit_a, 'twinkle', 'scale', [(t, (1, 1, 1) if int(t * 3) % 2 == 0 else OFF) for t in [i * .1666 for i in range(25)]])
    clip(lit_b, 'twinkle', 'scale', [(t, OFF if int(t * 3) % 2 == 0 else (1, 1, 1)) for t in [i * .1666 for i in range(25)]])
    clip(snow, 'snow', 'location', [(0, (0, 0, 0)), (D_, (.6, 0, -3.0))], linear=True)
    return rt

def xray_dog(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(10, 12, 14))
    d.ellipse([200, 160, 560, 330], outline=(200, 210, 214), width=10)
    for k in range(9): d.arc([230 + k * 34, 150, 300 + k * 34, 340], 200, 340, fill=(180, 190, 196), width=6)
    d.line([(560, 240), (680, 180)], fill=(200, 210, 214), width=14)
    d.ellipse([660, 120, 800, 230], outline=(210, 220, 224), width=10)
    for x0 in (240, 300, 500, 540): d.line([(x0, 320), (x0 - 10, 450)], fill=(200, 210, 214), width=12)
    d.line([(200, 230), (90, 180)], fill=(200, 210, 214), width=8)

def vet_clinic(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 2.7
    box('floor', (8, 6, .04), (0, 0, -.02), mat('VT_Floor', 0xd8e4e0, 0, .3, coat=.5), rt)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), mat('VT_Ceil', 0xf4f6f6, 0, .8), rt)
    wm = mat('VT_Wall', 0xe8f2ee, 0, .7)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(.4, 1.6, 0, 2.2)], z1=H, m=wm, t=.12)
    box('stripe', (8, .02, .15), (0, Y1 - .065, 1.1), mat('VT_Stripe', 0x2aa88a, 0, .4), rt)
    # reception
    rc = node('reception', rt, (-2.2, -1.0, 0))
    rbox('rc_body', (2.0, .7, 1.05), (0, 0, .525), mat('VT_Desk', 0xffffff, 0, .4, tex='wood_oak_col.jpg'), rc, .02)
    box('rc_top', (2.1, .8, .04), (0, 0, 1.07), mat('VT_Top', 0xf4f4f0, 0, .3), rc)
    rbox('rc_monitor', (.5, .05, .32), (-.4, .2, 1.3), M_blackgloss(), rc, .01)
    box('scale_plate', (.6, .45, .04), (1.4, -.2, .02), M_satin(), rc)
    rbox('scale_disp', (.2, .05, .1), (1.4, .1, .9), M_blackgloss(), rc, .01)
    sign('vt_scale_disp', ['8.4 kg'], .18, .07, (1.4, .072, .9), (10, 20, 10), (80, 255, 120), rc, res=(300, 120), emit=3)
    stick('scale_pole', (1.4, .1, .02), (1.4, .1, .85), .02, M_satin(), rc, 8)
    # waiting benches + food shelf
    for k in range(2):
        b = node(f'bench{k}', rt, (-3.4, .8 + k * 1.5, 0), (0, 0, PI / 2))
        rbox(f'bench{k}_seat', (1.3, .45, .06), (0, 0, .45), mat('VT_Bench', 0x2aa88a, 0, .5), b, .02)
        rbox(f'bench{k}_back', (1.3, .06, .4), (0, .22, .72), mat('VT_Bench', 0x2aa88a, 0, .5), b, .02)
        for sx in (-1, 1): box(f'bench{k}_leg{sx}', (.04, .4, .44), (sx * .6, 0, .22), M_satin(), b)
    fs = node('food_shelf', rt, (-1.8, Y1 - .25, 0))
    for z in (.3, .8, 1.3, 1.8):
        box(f'fs_shelf{z}', (1.6, .35, .03), (0, 0, z), mat('VT_Shelf', 0xf4f4f0, 0, .4), fs)
        for q in range(5):
            c = (0xd84a2a, 0x2a6ad8, 0xf0c020, 0x2aa858, 0x8a4ad8)[(q + int(z * 2)) % 5]
            rbox(f'fs_bag{z}{q}', (.22, .14, .35), (-.6 + q * .3, 0, z + .19), mat(f'VT_Bag{c:06x}', c, 0, .5), fs, .02)
    # glass partition + exam room on right half
    box('partition', (.04, 3.0, 2.3), (.6, 1.4, 1.15), mat('VT_Glass', 0xdfece8, 0, .05, transm=.85, alpha=.2), rt)
    box('partition_frame', (.06, 3.0, .06), (.6, 1.4, 2.3), M_satin(), rt)
    et = node('exam_table', rt, (2.3, 1.2, 0))
    box('et_top', (1.2, .6, .04), (0, 0, .9), mat('VT_Steel', 0xd8dcdf, .9, .2), et)
    stick('et_col', (0, 0, 0), (0, 0, .88), .06, M_satin(), et, 12)
    cyl('et_base', .3, .05, (0, 0, .025), M_satin(), et, 20)
    lp = node('exam_lamp', rt, (2.3, 1.2, H))
    stick('el_drop', (0, 0, 0), (0, 0, -.5), .02, M_satin(), lp, 8)
    lathe('el_head', [(0, .05), (.06, .05), (.22, -.06), (.21, -.07), (0, -.02)], (0, 0, -.55), mat('VT_LampHead', 0xf4f4f0, .2, .3), lp, 20)
    lights = node('lights', rt)
    cyl('el_glow', .2, .01, (2.3, 1.2, H - .62), glow('VT_ExamGlow', 0xffffff, 30), lights, 20)
    mn = node('xray_monitor', rt, (X1 - .07, 1.5, 1.6), (0, 0, -PI / 2))
    rbox('xm_body', (.9, .05, .55), (0, 0, 0), M_blackgloss(), mn, .01)
    plane_uv('xm_screen', .86, .5, (0, -.027, 0), mat('VT_Xray', 0xffffff, 0, .3, tex=_tex('vt_xray.jpg', (860, 500), xray_dog), emit_tex=True, emit_s=2), mn)
    rbox('vacc_fridge', (.6, .6, 1.5), (X1 - .4, 2.5, .75), mat('VT_Fridge', 0xf4f4f4, .2, .3), rt, .02, rot=(0, 0, PI / 2))
    box('vacc_glass', (.02, .5, 1.2), (X1 - .71, 2.5, .8), glow('VT_FridgeIn', 0xe8f4ff, 1.5), rt)
    # kennels along front-right
    kennels = []
    for k in range(4):
        kx = 1.4 + (k % 2) * .9; kz = (k // 2) * .75
        kn = node(f'kennel{k}', rt, (kx, Y0 + .4, kz))
        box(f'kn{k}_box', (.85, .7, .7), (0, .05, .37), mat('VT_Kennel', 0xe8eaec, .4, .4), kn)
        box(f'kn{k}_inner', (.75, .02, .6), (0, -.29, .37), mat('VT_KennelIn', 0x3a4a4a, 0, .6), kn)
        dg = node(f'kn{k}_door', kn, (-.38, -.31, 0))
        for q in range(7): stick(f'kn{k}_bar{q}', (.05 + q * .1, 0, .05), (.05 + q * .1, 0, .68), .006, M_chrome(), dg, 4)
        for z in (.05, .68): stick(f'kn{k}_hbar{z}', (0, 0, z), (.75, 0, z), .008, M_chrome(), dg, 4)
        kennels.append(dg)
    sign('vt_name', ['KURO 동물병원'], 2.4, .4, (-2.0, Y1 - .065, 2.25), (42, 168, 138), (255, 255, 255), rt, res=(1000, 166), emit=.6)
    sign('vt_poster', ['예방접종', '꼭 챙기세요!'], .7, .9, (X0 + .07, -1.6, 1.5), (250, 250, 240), (42, 140, 120), rt, rot=(0, 0, PI / 2), res=(420, 540), emit=0)
    for x in (-2.5, -.5, 2.3):
        for y in (-1.2, 1.2): box(f'panel{x}{y}', (1.2, .6, .02), (x, y, H - .01), glow('VT_Panel', 0xf4fbff, 12), lights)
    lights.scale = OFF
    plant('plant', rt, (X0 + .5, Y0 + .5, 0))
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(kennels[0], 'kennel', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.4, (0, 0, -1.6)), (D_, (0, 0, -1.6))])
    return rt

for f in (xmas_plaza, vet_clinic): f.keep_origin = True
ASSETS = {'ka_set_xmas_plaza': xmas_plaza, 'ka_set_vet_clinic': vet_clinic}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
