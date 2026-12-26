"""Sets: a university main lawn in spring and a ginkgo-lined road in autumn.
ka_set_campus_quad: KURO대학교 본관 앞 잔디광장 (40 x 30 m): a colonnaded library facade with wide steps and its
  name plate, a central lawn crossed by brick paths, cherry trees in bloom, benches, lamp posts, a poster kiosk, a
  bicycle rack with bikes and a flag pole.  Clips: 'illuminate', 'petals' (blossom petals drift down), 'sway' (the
  trees sway), 'flag' (the flag waves).
ka_set_ginkgo_road: KURO 은행나무길 (60 m two-lane road in autumn): rows of golden ginkgo trees on both pavements,
  drifts of fallen leaves, benches, street lamps, a bus stop sign, lane markings and passing cars.  Clips:
  'illuminate', 'leaves' (leaves fall and flutter), 'sway' (the trees sway), 'traffic' (cars pass).
All names fictional.  run: python3 a_set_campus_ginkgo.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_platform_board import sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def tree(name, parent, loc, rr, bloom, h=5.0, cone=False):
    g = node(name, parent, loc)
    trunk = mat('TR_Bark', 0x4a3a2e, 0, .9, tex='bark_col.jpg' if os.path.exists(os.path.join(os.path.dirname(__file__), '..', 'tex', 'bark_col.jpg')) else None)
    cyl(f'{name}_trunk', .14, h * .55, (0, 0, 0), trunk, g, 10, r2=.09)
    for k in range(4):
        a = k * PI / 2 + rr.uniform(-.4, .4)
        stick(f'{name}_br{k}', (0, 0, h * .45), (.9 * math.cos(a), .9 * math.sin(a), h * .7), .05, trunk, g, 6)
    crown = node(f'{name}_crown', g, (0, 0, h * .5))
    n = 130
    for k in range(n):
        if cone:
            t = rr.uniform(0, 1) ** .8; r = (1 - t) * rr.uniform(.3, 1.7); a = rr.uniform(0, 2 * PI); z = t * h * .75
        else:
            a = rr.uniform(0, 2 * PI); r = 1.9 * rr.uniform(0, 1) ** .5; z = rr.uniform(.3, 1.9) - r * r * .15
        sphere(f'{name}_f{k}', rr.uniform(.2, .34), (r * math.cos(a), r * math.sin(a), z), bloom[k % len(bloom)], crown, 6, 4, scale=(1, 1, .8))
    return g, crown

def campus_quad(rt):
    rr = random.Random(199)
    uv_box(box('ground', (60, 50, .04), (0, 0, -.03), mat('CQ_Grass', 0xffffff, 0, .9, tex='grass_col.jpg', ntex='grass_nrm.jpg'), rt), 4.0)
    brick = mat('CQ_Brick', 0xffffff, 0, .8, tex=_tex('cq_paver.jpg', (512, 512), tile_tex((170, 92, 70), (130, 70, 54), 8)))
    uv_box(box('path_main', (4, 32, .03), (0, -2, 0), brick, rt), 1.5)
    uv_box(box('path_cross', (36, 3, .03), (0, -4, .006), brick, rt), 1.5)
    uv_box(box('plaza', (30, 5, .03), (0, 11.5, .012), brick, rt), 1.5)
    # library facade
    lib = node('library', rt, (0, 17, 0))
    stone = mat('CQ_Stone', 0xffffff, 0, .7, tex='stucco_white_col.jpg')
    for k in range(6): uv_box(box(f'step{k}', (18 - k * .3, 3.0 - k * .45, .18), (0, -1.8 + k * .225, .09 + k * .18), stone, lib), 1.5)
    uv_box(box('podium', (20, 6, 1.1), (0, 2.0, .55), stone, lib), 2.0)
    uv_box(box('body', (28, 10, 9), (0, 6.0, 5.5), mat('CQ_Facade', 0xffffff, 0, .7, tex=_tex('cq_facade.jpg', (512, 512), tile_tex((220, 196, 160), (196, 170, 136), 4))), lib), 3.0)
    for k in range(8):
        x = -7 + k * 2
        cyl(f'col{k}', .45, 7.0, (x, .6, 1.1), stone, lib, 20)
        box(f'col{k}_cap', (1.1, 1.1, .3), (x, .6, 8.2), stone, lib)
        box(f'col{k}_base', (1.1, 1.1, .3), (x, .6, 1.25), stone, lib)
    box('entab', (17, 1.6, 1.2), (0, .6, 8.9), stone, lib)
    sign('lib_name', ['KURO대학교 중앙도서관'], 9, .8, (0, -.21, 8.9), (230, 220, 200), (70, 50, 30), lib, res=(1800, 160), emit=0)
    for k in range(3): box(f'door{k}', (1.6, .1, 3.0), (-3 + k * 3, 1.0, 2.6), mat('CQ_Door', 0x3a2a1a, .2, .4, coat=.5), lib)
    for k in range(10):
        if abs(-12.5 + k * 2.75) < 8: continue
        for fl in range(2): box(f'lwin{k}{fl}', (1.2, .05, 1.8), (-12.5 + k * 2.75, 1.0, 3.5 + fl * 3), mat('CQ_Win', 0x2a3a4a, .2, .05, coat=1), lib)
    # trees
    pink = [mat('CQ_Bloom0', 0xf8d0dc, 0, .7), mat('CQ_Bloom1', 0xf4b8c8, 0, .7), mat('CQ_Bloom2', 0xfce8ee, 0, .7)]
    crowns = []
    for q, (x, y) in enumerate(((-6, 2), (6, 2), (-6, -10), (6, -10), (-14, -4), (14, -4), (-12, 8), (12, 8))):
        g, c = tree(f'cherry{q}', rt, (x, y, 0), rr, pink, h=5.2); crowns.append(c)
    for q, (x, y) in enumerate(((-3, 4), (3, 4), (-3, -12), (3, -12))):
        g = node(f'bench{q}', rt, (x, y, 0), (0, 0, PI / 2 if x < 0 else -PI / 2))
        for k in range(4): box(f'bn{q}_s{k}', (1.6, .09, .04), (0, -.15 + k * .1, .45), M_walnut(), g)
        for k in range(2): box(f'bn{q}_b{k}', (1.6, .04, .09), (0, .23, .6 + k * .14), M_walnut(), g)
        for sx in (-1, 1): box(f'bn{q}_leg{sx}', (.05, .45, .45), (sx * .7, 0, .225), M_blackmatte(), g)
    lights = node('lights', rt)
    for q, (x, y) in enumerate(((-2.6, -10), (2.6, -10), (-2.6, 0), (2.6, 0), (-2.6, 8), (2.6, 8))):
        stick(f'lp{q}', (x, y, 0), (x, y, 3.6), .05, M_blackmatte(), rt, 8)
        sphere(f'lp{q}_g', .22, (x, y, 3.8), glow('CQ_Lamp', 0xfff0d0, 14), lights, 12, 8)
    # kiosk + bikes + flag
    kk = node('kiosk', rt, (-4.5, -5.5, 0))
    cyl('kiosk_c', .6, 2.2, (0, 0, 0), mat('CQ_Kiosk', 0x2a4a3a, .3, .5), kk, 16)
    lathe('kiosk_roof', [(.8, 0), (.05, .5)], (0, 0, 2.2), mat('CQ_Kiosk', 0x2a4a3a, .3, .5), kk, 16)
    for k in range(6):
        a = k * PI / 3; c = (0xe85a6a, 0x5a8ad8, 0xf0d040, 0x8ad0a0, 0xf4f4f0, 0xc87ad8)[k]
        box(f'poster{k}', (.35, .01, .5), (.61 * math.cos(a), .61 * math.sin(a), 1.4 + (k % 2) * .2), mat(f'CQ_Poster{k}', c, 0, .6), kk, rot=(0, 0, a + PI / 2))
    for k in range(6):
        bx = 5 + k * .7
        bg = node(f'bike{k}', rt, (bx, -6.0, 0), (0, 0, PI / 2))
        for sx in (-1, 1): torus(f'bk{k}_w{sx}', .33, .02, (sx * .5, 0, .35), M_blackmatte(), bg, 24, 6, rot=(PI / 2, 0, 0))
        stick(f'bk{k}_f1', (-.5, 0, .35), (0, 0, .7), .015, mat(f'CQ_Bike{k % 3}', (0xd82a2a, 0x2a5ad8, 0xf0f0ec)[k % 3], .4, .4), bg, 6)
        stick(f'bk{k}_f2', (0, 0, .7), (.5, 0, .35), .015, mat(f'CQ_Bike{k % 3}', (0xd82a2a, 0x2a5ad8, 0xf0f0ec)[k % 3], .4, .4), bg, 6)
        stick(f'bk{k}_f3', (-.15, 0, .35), (.45, 0, .85), .015, mat(f'CQ_Bike{k % 3}', (0xd82a2a, 0x2a5ad8, 0xf0f0ec)[k % 3], .4, .4), bg, 6)
        stick(f'bk{k}_bar', (.45, -.22, .88), (.45, .22, .88), .012, M_satin(), bg, 6)
        box(f'bk{k}_seat', (.2, .08, .04), (-.05, 0, .82), M_blackmatte(), bg)
    stick('rack', (4.6, -6.0, .3), (9.0, -6.0, .3), .02, M_satin(), rt, 6)
    stick('flagpole', (9, 12, 0), (9, 12, 9), .06, M_satin(), rt, 8)
    flag = node('flag', rt, (9, 12, 8.6))
    plane_uv('flag_p', 1.6, 1.0, (.8, 0, -.5), mat('CQ_Flag', 0x2a4a8a, 0, .6, double=True), flag)
    pet = node('petals', rt)
    petals = []
    for k in range(70):
        p = node(f'petal{k}', pet, (rr.uniform(-15, 15), rr.uniform(-12, 10), rr.uniform(3.2, 6.5)))
        box(f'petal{k}_p', (.05, .04, .003), (0, 0, 0), mat('CQ_Petal', 0xfad8e0, 0, .6, double=True), p)
        petals.append(p)
    for k in range(200): box(f'fallen{k}', (.05, .04, .002), (rr.uniform(-8, 8), rr.uniform(-12, 4), .035), mat('CQ_Petal', 0xfad8e0, 0, .6), rt, rot=(0, 0, rr.uniform(0, PI)))
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, p in enumerate(petals):
        x0, y0, z0 = p.location; ks = []; rk = []
        for i in range(13):
            t = i / 2; z = z0 - t * .5
            ks.append((t, (x0 + .6 * math.sin(t * 1.3 + k), y0 + .4 * t, z))); rk.append((t, (t * 2 + k, t * 3, k)))
        clip(p, 'petals', 'location', ks); clip(p, 'petals', 'rotation_euler', rk)
    for k, c in enumerate(crowns): clip(c, 'sway', 'rotation_euler', [(i / 10, (.02 * math.sin(i / 10 * 1.5 + k), .015 * math.cos(i / 10 * 1.2 + k), 0)) for i in range(61)])
    clip(flag, 'flag', 'rotation_euler', [(i / 10, (0, 0, .3 * math.sin(i / 10 * 4))) for i in range(61)])
    return rt

def ginkgo_road(rt):
    rr = random.Random(1992)
    L = 60.0
    uv_box(box('road', (L, 8, .04), (0, 0, -.02), mat('GR_Road', 0xffffff, 0, .75, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg'), rt), 4.0)
    for q in range(20): box(f'cl{q}', (1.6, .12, .004), (-28.5 + q * 3, 0, .002), mat('GR_Yellow', 0xf0c020, 0, .6), rt)
    for sy in (-1, 1):
        box(f'edge{sy}', (L, .12, .004), (0, sy * 3.8, .002), mat('GR_White', 0xf0f0ec, 0, .6), rt)
        box(f'curb{sy}', (L, .2, .18), (0, sy * 4.1, .07), mat('GR_Curb', 0x9a9a96, 0, .7), rt)
        uv_box(box(f'walk{sy}', (L, 3.4, .16), (0, sy * 5.9, .06), mat('GR_Walk', 0xffffff, 0, .8, tex=_tex('gr_paver.jpg', (512, 512), tile_tex((190, 176, 160), (160, 146, 130), 6))), rt), 1.5)
    uv_box(box('verge', (L + 20, 30, .04), (0, 0, -.05), mat('GR_Grass', 0xffffff, 0, .9, tex='grass_col.jpg'), rt), 4.0)
    gold = [mat('GR_GoldA', 0xf0d010, 0, .7), mat('GR_GoldB', 0xe0b800, 0, .7), mat('GR_GoldC', 0xf8e448, 0, .7)]
    crowns = []
    for sy in (-1, 1):
        for q in range(9):
            g, c = tree(f'ginkgo{sy}{q}', rt, (-26 + q * 6.5 + (sy > 0) * 2, sy * 5.2, .14), rr, gold, h=7.0, cone=True); crowns.append(c)
        for k in range(160):
            box(f'drift{sy}{k}', (.06, .06, .002), (rr.uniform(-30, 30), sy * rr.uniform(4.3, 7.4), .145), gold[k % 3], rt, rot=(0, 0, rr.uniform(0, PI)))
    for k in range(120): box(f'roadleaf{k}', (.06, .06, .002), (rr.uniform(-30, 30), rr.choice((-1, 1)) * rr.uniform(2.8, 3.9), .003), gold[k % 3], rt, rot=(0, 0, rr.uniform(0, PI)))
    for q, x in enumerate((-17, 3, 22)):
        g = node(f'bench{q}', rt, (x, -6.9, .14))
        for k in range(4): box(f'bn{q}_s{k}', (1.6, .09, .04), (0, -.15 + k * .1, .45), M_walnut(), g)
        for k in range(2): box(f'bn{q}_b{k}', (1.6, .04, .09), (0, .23, .6 + k * .14), M_walnut(), g)
        for sx in (-1, 1): box(f'bn{q}_leg{sx}', (.05, .45, .45), (sx * .7, 0, .225), M_blackmatte(), g)
    lights = node('lights', rt)
    for sy in (-1, 1):
        for q in range(5):
            x = -24 + q * 12 + (sy > 0) * 6
            stick(f'sl{sy}{q}', (x, sy * 4.5, .14), (x, sy * 4.5, 6.5), .07, mat('GR_Pole', 0x3a3e44, .5, .4), rt, 8)
            stick(f'sl{sy}{q}_arm', (x, sy * 4.5, 6.5), (x, sy * 3.2, 6.8), .05, mat('GR_Pole', 0x3a3e44, .5, .4), rt, 6)
            box(f'sl{sy}{q}_g', (.5, .25, .05), (x, sy * 3.1, 6.75), glow('GR_Lamp', 0xffd8a0, 40), lights)
    stick('bus_pole', (8, -4.4, .14), (8, -4.4, 2.8), .04, M_satin(), rt, 6)
    sign('bus_sign', ['버스 정류장', '은행나무길'], .7, .5, (8, -4.45, 2.6), (40, 90, 170), (255, 255, 255), rt, res=(280, 200), emit=.3)
    traffic = []
    for k in range(4):
        lane = (-1.9, 1.9, -1.9, 1.9)[k]; dirn = 1 if lane < 0 else -1
        tg = node(f'car{k}', rt, ((-34 - k * 14) * dirn, lane, 0), (0, 0, 0 if dirn > 0 else PI))
        rbox(f'car{k}_body', (4.3, 1.8, .75), (0, 0, .58), mat(f'GR_Car{k}', (0xf4f4f2, 0x2a3a5a, 0x8a1a1a, 0x1a1a1a)[k], .5, .25, coat=1), tg, .18)
        rbox(f'car{k}_cab', (2.3, 1.62, .55), (-.2, 0, 1.2), mat('GR_CarGlass', 0x18202a, .3, .05, coat=1), tg, .15)
        for sx in (-1, 1):
            for sy in (-1, 1): cyl(f'car{k}_w{sx}{sy}', .32, .22, (sx * 1.35, sy * .8, .32), M_blackmatte(), tg, 16, rot=(PI / 2, 0, 0))
        traffic.append((tg, dirn))
    fall = node('falling', rt)
    leaves = []
    for k in range(80):
        p = node(f'leaf{k}', fall, (rr.uniform(-28, 28), rr.choice((-1, 1)) * rr.uniform(2, 7), rr.uniform(3.8, 7.5)))
        box(f'leaf{k}_p', (.07, .07, .003), (0, 0, 0), gold[k % 3], p)
        leaves.append(p)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, p in enumerate(leaves):
        x0, y0, z0 = p.location; ks = []; rk = []
        for i in range(13):
            t = i / 2; z = z0 - t * .6
            ks.append((t, (x0 + .8 * math.sin(t * 1.7 + k), y0 + .3 * math.cos(t + k), z))); rk.append((t, (t * 3 + k, t * 2, t + k)))
        clip(p, 'leaves', 'location', ks); clip(p, 'leaves', 'rotation_euler', rk)
    for k, c in enumerate(crowns): clip(c, 'sway', 'rotation_euler', [(i / 10, (.02 * math.sin(i / 10 * 1.5 + k), .015 * math.cos(i / 10 * 1.2 + k), 0)) for i in range(61)])
    for tg, dirn in traffic:
        x0 = tg.location.x
        clip(tg, 'traffic', 'location', [(0, (x0, tg.location.y, 0)), (D_, (x0 + dirn * 80, tg.location.y, 0))], linear=True)
    return rt

for f in (campus_quad, ginkgo_road): f.keep_origin = True
ASSETS = {'ka_set_campus_quad': campus_quad, 'ka_set_ginkgo_road': ginkgo_road}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
