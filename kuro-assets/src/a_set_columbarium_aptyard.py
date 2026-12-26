"""Sets: a columbarium hall, and an apartment-complex courtyard at dusk.
ka_set_columbarium: KURO 추모관 columbarium (about 9 x 7 m): three walls of glass-fronted niches, each with a small
  framed photo silhouette, an urn and tiny flowers, a central memorial altar with candles, incense and white
  chrysanthemums, a bench, soft warm lighting and a polished stone floor.
  Clips: 'illuminate', 'niche' (one niche door swings open), 'candle' (candle flames flicker).
ka_set_apt_yard: KURO 아파트 courtyard (about 70 x 50 m): two 15-storey towers with balconies and lit windows,
  '101동' and '102동' numbers, a playground with a slide and swings on rubber matting, a pergola with benches, paths,
  trees, a parking strip with lines and two cars, street lamps.  Clips: 'illuminate' (lamps and windows on),
  'swing' (a swing moves).
All names fictional (KURO).  run: python3 a_set_columbarium_aptyard.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex

PI = math.pi
OFF = (.001, .001, .001)

def niche_wall(name, parent, loc, rz, cols, rows, opened=None):
    g = node(name, parent, loc, (0, 0, rz))
    W, Hh = cols * .42, rows * .42
    box(f'{name}_frame', (W + .1, .3, Hh + .1), (0, .15, .35 + Hh / 2), mat('CB_Stone', 0xd8d0c4, 0, .35, coat=.4), g)
    r = random.Random(len(name)); door = None
    for c in range(cols):
        for rr in range(rows):
            x = -W / 2 + .21 + c * .42; z = .56 + rr * .42
            box(f'{name}_in{c}_{rr}', (.38, .02, .38), (x, -.0, z), mat('CB_Inner', 0xf4efe4, 0, .6), g)
            box(f'{name}_ph{c}_{rr}', (.1, .01, .13), (x - .09, -.02, z - .02), mat('CB_Photo', (0x3a3430, 0x4a4440, 0x2e2a28)[r.randrange(3)], 0, .5), g)
            lathe(f'{name}_urn{c}_{rr}', [(0, 0), (.04, 0), (.055, .06), (.045, .12), (.03, .13), (.035, .15), (0, .15)], (x + .06, -.06, z - .19), mat(f'CB_Urn{r.randrange(3)}', (0xe8e0d0, 0x3a5a6a, 0xc8a870)[r.randrange(3)], .1, .2, coat=.8), g, 14)
            sphere(f'{name}_fl{c}_{rr}', .025, (x - .12, -.06, z - .14), mat(f'CB_Flower{r.randrange(3)}', (0xf4f0e4, 0xf0d040, 0xf4a0b0)[r.randrange(3)], 0, .7), g, 6, 4)
            if opened == (c, rr):
                door = node(f'{name}_door', g, (x - .19, -.16, z))
                box(f'{name}_glass', (.38, .01, .38), (.19, 0, 0), mat('CB_Glass', 0xffffff, 0, .02, transm=1, alpha=.2), door)
                box(f'{name}_knob', (.02, .02, .05), (.34, -.01, 0), mat('CB_Gold', 0xc8a050, 1, .25), door)
            else:
                box(f'{name}_g{c}_{rr}', (.38, .01, .38), (x, -.16, z), mat('CB_Glass', 0xffffff, 0, .02, transm=1, alpha=.2), g)
            box(f'{name}_plate{c}_{rr}', (.14, .005, .03), (x, -.168, z - .17), mat('CB_Gold', 0xc8a050, 1, .25), g)
    return g, door

def columbarium(rt):
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3.5, 3.5, 3.2
    box('floor', (9, 7, .04), (0, 0, -.02), mat('CB_Floor', 0x5a5450, 0, .12, coat=1, ntex='concrete_nrm.jpg', nstr=.3), rt)
    box('ceiling', (9, 7, .04), (0, 0, H + .02), mat('CB_Ceil', 0xf0ece4, 0, .8), rt)
    wm = mat('CB_Wall', 0xe8e0d4, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(3.8, 5.2, 0, 2.4)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    _, door = niche_wall('nw_back', rt, (0, Y1 - .3, 0), 0, 16, 5, opened=(9, 2))
    niche_wall('nw_left', rt, (X0 + .3, .3, 0), PI / 2, 12, 5)
    niche_wall('nw_right', rt, (X1 - .3, .3, 0), -PI / 2, 12, 5)
    # altar
    al = node('altar', rt, (0, 0, 0))
    box('al_table', (1.8, .8, .9), (0, 0, .45), mat('CB_AltarWood', 0x3a2418, 0, .4, coat=.6), al)
    box('al_cloth', (1.9, .82, .02), (0, 0, .91), mat('CB_Cloth', 0xf4f4ee, 0, .8), al)
    box('al_portrait', (.4, .04, .5), (0, .25, 1.18), mat('CB_Frame', 0x1a1a1a, 0, .4), al, rot=(-.15, 0, 0))
    box('al_ribbon', (.42, .045, .04), (0, .245, 1.42), M_blackmatte(), al, rot=(-.15, 0, 0))
    flames = node('flames', al)
    for sx in (-1, 1):
        cyl(f'candle{sx}', .03, .22, (sx * .6, 0, 1.02), mat('CB_Candle', 0xf8f4ea, 0, .5), al, 12)
        sphere(f'flame{sx}', .018, (sx * .6, 0, 1.15), glow('CB_Flame', 0xffb050, 40), flames, 8, 6, scale=(1, 1, 1.8))
    lathe('incense_bowl', [(0, 0), (.08, 0), (.1, .07), (.09, .075), (0, .03)], (0, -.2, .92), mat('CB_Brass', 0xb08a40, 1, .3), al, 16)
    for q in range(3): stick(f'incense{q}', (-.02 + q * .02, -.2, .97), (-.03 + q * .03, -.2, 1.2), .002, mat('CB_Incense', 0x8a2a1a, 0, .7), al, 3)
    for sx in (-1, 1):
        vz = node(f'vase{sx}', al, (sx * .35, .1, .92))
        lathe(f'vase{sx}_b', [(0, 0), (.06, 0), (.08, .1), (.05, .22), (.06, .25), (0, .25)], (0, 0, 0), mat('CB_Vase', 0xf4f4f0, 0, .2, coat=.8), vz, 16)
        r = random.Random(sx + 3)
        for q in range(9): sphere(f'vase{sx}_mum{q}', .045, (r.uniform(-.1, .1), r.uniform(-.08, .08), .3 + r.uniform(0, .15)), mat('CB_Mum', 0xf8f6ee, 0, .7), vz, 8, 6)
    bn = node('bench', rt, (0, -2.2, 0))
    box('bn_seat', (1.8, .45, .06), (0, 0, .45), M_walnut(), bn)
    for sx in (-1, 1): box(f'bn_leg{sx}', (.06, .4, .44), (sx * .8, 0, .22), M_satin(), bn)
    sign('cb_name', ['KURO 추모관  3층 별빛실'], 2.6, .3, (2.2, Y0 + .085, 2.8), (232, 224, 212), (60, 50, 40), rt, rot=(0, 0, PI), res=(1100, 127), emit=0)
    lights = node('lights', rt)
    for x in (-3, -1, 1, 3): cyl(f'dl{x}', .08, .02, (x, 0, H - .01), glow('CB_Down', 0xffe6c4, 70), lights, 16)
    for nm, x, y, w, rz in (('cove_b', 0, Y1 - .5, 7, 0), ('cove_l', X0 + .5, .3, 5, PI / 2), ('cove_r', X1 - .5, .3, 5, PI / 2)):
        box(nm, (w, .03, .03), (x, y, 2.95), glow('CB_Cove', 0xffd8a8, 14), lights, rot=(0, 0, rz))
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(door, 'niche', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (2.0, (0, 0, 1.8)), (D_, (0, 0, 1.8))])
    clip(flames, 'candle', 'scale', [(t, (1 + .1 * math.sin(t * 17), 1 + .1 * math.cos(t * 13), 1 + .2 * math.sin(t * 23))) for t in [i / 12 for i in range(49)]])
    return rt

def tower(name, parent, loc, floors, label, seed):
    g = node(name, parent, loc)
    W, D, fh = 24.0, 12.0, 2.8
    box(f'{name}_body', (W, D, floors * fh + 1), (0, 0, (floors * fh + 1) / 2), mat('AY_Wall', 0xe4dccc, 0, .8, ntex='concrete_nrm.jpg', nstr=.4), g)
    box(f'{name}_roof', (W + .4, D + .4, .6), (0, 0, floors * fh + 1.3), mat('AY_Roof', 0x6a4a3a, 0, .7), g)
    r = random.Random(seed); lit_m = glow('AY_WinLit', 0xffd8a0, 4); dark_m = mat('AY_WinDark', 0x2a3440, .3, .1, coat=1)
    lit_n = node(f'{name}_lit', g)
    for f in range(floors):
        z = 1.5 + f * fh
        box(f'{name}_slab{f}', (W + .6, 1.4, .12), (0, -D / 2 - .7, z - .2), mat('AY_Slab', 0xd8d0c0, 0, .7), g)
        box(f'{name}_rail{f}', (W + .6, .05, 1.0), (0, -D / 2 - 1.38, z + .35), mat('AY_Rail', 0xffffff, 0, .05, transm=1, alpha=.3), g)
        for u in range(6):
            x = -W / 2 + 2 + u * 4.0
            lit = r.random() < .45
            box(f'{name}_w{f}_{u}', (3.2, .05, 1.9), (x, -D / 2 - .02, z + .9), lit_m if lit else dark_m, lit_n if lit else g)
    lit_n.scale = OFF
    sign(f'ay_{name}_no', [label], 4.0, 1.8, (W / 2 + .03, 0, floors * fh - 1.0), (228, 220, 204), (40, 60, 100), g, rot=(0, 0, -PI / 2), res=(600, 270), emit=0)
    sign(f'ay_{name}_brand', ['KURO 아파트'], 8.0, 1.4, (0, -D / 2 - .03, floors * fh + .3) if False else (0, D / 2 + .03, floors * fh - .6), (228, 220, 204), (40, 60, 100), g, rot=(0, 0, PI), res=(1100, 192), emit=0)
    return g, lit_n

def apt_yard(rt):
    box('ground', (90, 70, .1), (0, 0, -.05), mat('AY_Ground', 0x6a7a4a, 0, .9, ntex='concrete_nrm.jpg', nstr=.5), rt)
    pav = mat('AY_Paver', 0xffffff, 0, .75, tex=_tex('ay_paver.jpg', (512, 512), tile_tex((176, 160, 140), (130, 118, 104), 8)))
    box('path_x', (60, 4, .1), (0, -2, .0), pav, rt); uv_box(rt.children[-1], 3.0)
    box('path_y', (4, 30, .1), (-6, 8, .0), pav, rt); uv_box(rt.children[-1], 3.0)
    t1, l1 = tower('tower101', rt, (-16, 22, 0), 15, '101동', 1)
    t2, l2 = tower('tower102', rt, (16, 22, 0), 15, '102동', 2)
    # parking strip at front
    box('parking', (50, 8, .1), (0, -12, .0), mat('AY_Asphalt', 0x3a3a3c, 0, .85, ntex='asphalt_nrm.jpg', nstr=.6), rt)
    for q in range(16): box(f'pline{q}', (.1, 5.0, .01), (-20 + q * 2.6, -12.5, .055), mat('AY_PLine', 0xf2f2ee, 0, .6), rt)
    import a_props_hd43 as H43
    for k, (x, fn) in enumerate(((-11.3, H43.hd_compact_car), (-3.5, H43.hd_suv))):
        c = node(f'parked{k}', rt, (x, -12.5, .05), (0, 0, 0)); fn(c)
    # playground on rubber mat
    pg = node('playground', rt, (8, 6, 0))
    box('pg_mat', (10, 8, .06), (0, 0, .03), mat('AY_Rubber', 0x2a7a5a, 0, .9, ntex='concrete_nrm.jpg', nstr=1), pg)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'tw_post{sx}{sy}', (-2 + sx * .7, sy * .7, 0), (-2 + sx * .7, sy * .7, 2.6), .06, mat('AY_Yellow', 0xf0c020, 0, .5), pg, 8)
    box('tw_deck', (1.6, 1.6, .1), (-2, 0, 1.4), mat('AY_Deck', 0xd84a2a, 0, .5), pg)
    lathe('tw_roof', [(0, .7), (1.1, 0), (1.05, -.02), (0, .68)], (-2, 0, 2.6), mat('AY_Blue', 0x2a6ad8, 0, .5, double=True), pg, 4)
    sl = node('slide', pg, (-2, -.8, 1.4))
    for q in range(10):
        t = q / 9
        box(f'sl_seg{q}', (.6, .45, .04), (0, -.22 - t * 2.2, -t * 1.3 + .02 * math.sin(t * PI)), mat('AY_Slide', 0x2a9ad8, 0, .3, coat=.6), sl, rot=(math.atan2(1.3, 2.2) * (1 if q < 9 else .3), 0, 0))
    sw = node('swingset', pg, (2.5, 0, 0))
    for sx in (-1, 1):
        stick(f'sw_a{sx}', (sx * 1.6, -.9, 0), (sx * 1.6, 0, 2.4), .05, mat('AY_Red', 0xd82a2a, .3, .5), sw, 8)
        stick(f'sw_b{sx}', (sx * 1.6, .9, 0), (sx * 1.6, 0, 2.4), .05, mat('AY_Red', 0xd82a2a, .3, .5), sw, 8)
    stick('sw_top', (-1.6, 0, 2.4), (1.6, 0, 2.4), .05, mat('AY_Red', 0xd82a2a, .3, .5), sw, 8)
    seats = []
    for k, x in enumerate((-.7, .7)):
        s_ = node(f'swing{k}', sw, (x, 0, 2.4))
        for sx in (-1, 1): stick(f'sw{k}_chain{sx}', (sx * .22, 0, 0), (sx * .22, 0, -1.9), .008, M_satin(), s_, 4)
        box(f'sw{k}_seat', (.5, .2, .04), (0, 0, -1.92), M_blackmatte(), s_)
        seats.append(s_)
    # pergola + benches
    pr = node('pergola', rt, (-14, 4, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'pr_post{sx}{sy}', (.2, .2, 2.6), (sx * 2.2, sy * 1.4, 1.3), M_walnut(), pr)
    for q in range(10): box(f'pr_beam{q}', (4.8, .1, .16), (0, -1.6 + q * .36, 2.7), M_walnut(), pr)
    for sy in (-1, 1):
        box(f'pr_bench{sy}', (3.6, .45, .06), (0, sy * .9, .45), M_walnut(), pr)
        for sx in (-1, 1): box(f'pr_bleg{sy}{sx}', (.06, .4, .44), (sx * 1.6, sy * .9, .22), M_satin(), pr)
    r = random.Random(11)
    for k in range(10):
        x, y = r.choice((-1, 1)) * r.uniform(4, 28), r.uniform(-6, 12)
        if abs(x - 8) < 6 and abs(y - 6) < 5: continue
        tg = node(f'tree{k}', rt, (x, y, 0))
        stick(f'tr{k}_trunk', (0, 0, 0), (0, 0, 2.4), .14, mat('AY_Bark', 0x4a3a2e, 0, .9), tg, 8)
        for q in range(6): sphere(f'tr{k}_leaf{q}', r.uniform(.9, 1.3), (r.uniform(-.8, .8), r.uniform(-.8, .8), 2.8 + r.uniform(0, 1.2)), mat(f'AY_Leaf{q % 3}', (0x3a6a2a, 0x4a7a32, 0x2e5a24)[q % 3], 0, .85), tg, 10, 8)
    lamps = node('lamps', rt)
    for k, x in enumerate((-20, -6, 6, 20)):
        stick(f'lp_post{k}', (x, -4.5, 0), (x, -4.5, 4.0), .06, mat('AY_LampPost', 0x2a2a2e, .5, .4), rt, 8)
        sphere(f'lp_globe{k}', .25, (x, -4.5, 4.2), glow('AY_Lamp', 0xffe0b0, 25), lamps, 12, 8)
    lamps.scale = OFF
    D_ = 4.0
    for n_ in (lamps, l1, l2): clip(n_, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(seats[0], 'swing', 'rotation_euler', [(t, (.45 * math.sin(t * 2.6), 0, 0)) for t in [i * .125 for i in range(33)]])
    return rt

for f in (columbarium, apt_yard): f.keep_origin = True
ASSETS = {'ka_set_columbarium': columbarium, 'ka_set_apt_yard': apt_yard}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
