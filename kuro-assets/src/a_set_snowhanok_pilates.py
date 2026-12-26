"""Sets: a snowy hanok-village alley at night, and a pilates studio.
ka_set_snow_hanok_alley: KURO 한옥마을 winter alley (32 x 5 m): hanok walls on both sides with stone bases, white
  plaster and timber frames, tiled roofs with curved eaves capped in snow, wooden gates, blue-red silk lanterns,
  a snowy stone path with snow banks, a bare persimmon tree and a gate light.  Clips: 'illuminate' (lanterns glow),
  'snowfall' (snow falls), 'gate' (one wooden gate swings open).
ka_set_pilates: KURO 필라테스 (9 x 6 m): four reformers with sliding carriages, springs, foot bars and straps, a
  cadillac tower, a wunda chair, mats, stability balls and rings, a mirror wall, a reception desk and plants.
  Clips: 'illuminate', 'reformer' (carriages glide in and out), 'straps' (loops swing).
All names fictional (KURO).  run: python3 a_set_snowhanok_pilates.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def stone_tex(im, d):
    W, H_ = im.size; r = random.Random(3); d.rectangle([0, 0, W, H_], fill=(90, 88, 84))
    y = 0
    while y < H_:
        h = r.randint(40, 80); x = r.randint(-40, 0)
        while x < W:
            w = r.randint(60, 140); c = r.randint(120, 170)
            d.rounded_rectangle([x + 3, y + 3, x + w - 3, y + h - 3], radius=12, fill=(c, c - 4, c - 10)); x += w
        y += h

def roof(name, parent, L, D, z, snow, tile):
    """one side of a giwa roof running along x, sloping down toward -y; snow capping on top."""
    g = node(name, parent, (0, 0, z))
    for k in range(10):
        t = k / 9; y = -D * t; zz = -.9 * t * t - .25 * t
        box(f'{name}_course{k}', (L + .2 * math.sin(t * PI) * 0 + .3 * t, D / 9 + .02, .08), (0, y, zz), tile, g, rot=(.35 + .6 * t, 0, 0))
        box(f'{name}_snow{k}', (L + .3 * t, D / 9 + .02, .06), (0, y, zz + .07), snow, g, rot=(.35 + .6 * t, 0, 0))
    for sx in (-1, 1): box(f'{name}_eave{sx}', (.5, .3, .15), (sx * (L / 2 + .2), -D, -1.15 + .25), tile, g, rot=(0, sx * -.3, 0))
    return g

def snow_hanok_alley(rt):
    L, W = 32, 5
    snow = mat('SH_Snow', 0xf2f6fa, 0, .7, ntex='concrete_nrm.jpg', nstr=.4)
    tile = mat('SH_Giwa', 0x2a2e34, .2, .5)
    plaster = mat('SH_Plaster', 0xe8e2d4, 0, .9); wood = mat('SH_Wood', 0x5a3a22, 0, .7)
    stone = mat('SH_Stone', 0xffffff, 0, .9, tex=_tex('sh_stone.jpg', (512, 512), stone_tex), ntex='concrete_nrm.jpg', nstr=.6)
    box('ground', (L + 20, 40, .1), (0, 0, -.05), mat('SH_Ground', 0x8a8478, 0, .9, ntex='concrete_nrm.jpg', nstr=.8), rt)
    box('path_snow', (L, W - 1.0, .03), (0, 0, .015), mat('SH_PathSnow', 0xdce4ec, 0, .8, ntex='concrete_nrm.jpg', nstr=.8), rt)
    for k in range(40):
        x = -L / 2 + .5 + k * .8; plane_uv(f'step{k}', .35, .6, (x, -.4 + .8 * (k % 2), .032), mat('SH_Foot', 0xb8c0c8, 0, .8), rt, rot=(-PI / 2, 0, 0))
    rr = random.Random(7); gate = None
    hanji_lit = []
    for side in (-1, 1):
        yw = side * W / 2
        for k in range(4):
            x0 = -L / 2 + 4 + k * 8
            h = node(f'house{side}_{k}', rt, (x0, yw, 0), (0, 0, 0 if side > 0 else PI))
            box(f'h{side}{k}_base', (7.6, .5, .9), (0, .25, .45), stone, h); uv_box(h.children[-1], 1.0)
            box(f'h{side}{k}_wall', (7.6, .35, 1.6), (0, .25, 1.7), plaster, h)
            for q in range(5): box(f'h{side}{k}_post{q}', (.14, .38, 1.6), (-3.7 + q * 1.85, .25, 1.7), wood, h)
            box(f'h{side}{k}_beam', (7.6, .4, .18), (0, .25, 2.55), wood, h)
            for q in (-1, 1):
                wx = q * 2.6
                box(f'h{side}{k}_win{q}', (.8, .05, .6), (wx, .06, 1.9), mat('SH_Hanji', 0xe8dcc0, 0, .9), h)
                for b in range(3): box(f'h{side}{k}_lat{q}{b}', (.03, .06, .6), (wx - .2 + b * .2, .05, 1.9), wood, h)
                box(f'h{side}{k}_latH{q}', (.8, .06, .03), (wx, .05, 1.9), wood, h)
                hw = box(f'h{side}{k}_winlit{q}', (.76, .02, .56), (wx, .03, 1.9), glow('SH_HanjiLit', 0xffc880, 3), h)
                hanji_lit.append(hw)
            box(f'h{side}{k}_snowbank', (7.4, .5, .25), (0, -.25, .12), snow, h)
            if k % 2 == 0:
                gt = node(f'h{side}{k}_gate', h, (0, 0, 0))
                box(f'h{side}{k}_gframe', (1.8, .5, .2), (0, .25, 2.7), wood, gt)
                for sx in (-1, 1): box(f'h{side}{k}_gpost{sx}', (.2, .5, 2.5), (sx * .9, .25, 1.25), wood, gt)
                leaves = []
                for sx in (-1, 1):
                    lv = node(f'h{side}{k}_leaf{sx}', gt, (sx * .8, .05, 0))
                    box(f'h{side}{k}_door{sx}', (.8, .06, 2.2), (-sx * .4, 0, 1.15), mat('SH_Door', 0x6a4428, 0, .6), lv)
                    for q in range(3): box(f'h{side}{k}_band{sx}{q}', (.8, .07, .05), (-sx * .4, 0, .5 + q * .8), M_blackmatte(), lv)
                    torus(f'h{side}{k}_ring{sx}', .05, .008, (-sx * .12, -.04, 1.15), mat('SH_Brass', 0xc8a040, 1, .3), lv, 12, 4, rot=(PI / 2, 0, 0))
                    leaves.append((lv, sx))
                if side > 0 and k == 2: gate = leaves
                rf = roof(f'h{side}{k}_groof', gt, 2.4, .9, 3.2, snow, tile); rf.location = (0, .35, 3.25)
            rf = roof(f'h{side}{k}_roof', h, 7.8, 1.6, 3.4, snow, tile); rf.location = (0, .8, 3.3)
            box(f'h{side}{k}_ridge', (8.0, .3, .3), (0, .9, 3.45), tile, h)
            box(f'h{side}{k}_ridgesnow', (8.0, .32, .1), (0, .9, 3.62), snow, h)
    # lanterns (cheongsachorong) on posts
    lanterns = node('lanterns', rt); posts = []
    for k in range(7):
        x = -L / 2 + 2.5 + k * 4.5; y = (-1) ** k * (W / 2 - .7)
        stick(f'lp_post{k}', (x, y, 0), (x, y, 2.2), .05, wood, rt, 8)
        stick(f'lp_arm{k}', (x, y, 2.15), (x, y * .8, 2.15), .025, wood, rt, 6)
        cyl(f'lan_top{k}', .16, .1, (x, y * .8, 1.925), mat('SH_LanRed', 0xb81e24, 0, .6), rt, 12)
        cyl(f'lan_body{k}', .15, .35, (x, y * .8, 1.575), mat('SH_LanBlue', 0x1e3a8a, 0, .6, emit=0x4060c0, emit_s=.4), rt, 12)
        cyl(f'lan_lit{k}', .153, .36, (x, y * .8, 1.57), mat('SH_LanLit', 0x3050c0, 0, .5, emit=0x5a7ae0, emit_s=6), lanterns, 12)
        cyl(f'lan_litr{k}', .163, .1, (x, y * .8, 1.925), mat('SH_LanLitR', 0xd02a2a, 0, .5, emit=0xff4a3a, emit_s=4), lanterns, 12)
        cyl(f'lan_bot{k}', .1, .05, (x, y * .8, 1.55), mat('SH_LanRed', 0xb81e24, 0, .6), rt, 12)
    lanterns.scale = OFF
    for hw in hanji_lit: hw.scale = OFF
    # persimmon tree
    tr = node('persimmon', rt, (8, W / 2 - 1.0, 0))
    stick('pt_trunk', (0, 0, 0), (.2, 0, 2.2), .12, mat('SH_Bark', 0x3a2a20, 0, .9), tr, 8)
    rr2 = random.Random(5)
    for k in range(9):
        a = k / 9 * 2 * PI; p = (.2 + 1.2 * math.cos(a), 1.2 * math.sin(a) * .6, 2.2 + rr2.uniform(.4, 1.3))
        stick(f'pt_br{k}', (.2, 0, 2.2), p, .04, mat('SH_Bark', 0x3a2a20, 0, .9), tr, 5)
        if k % 2 == 0: sphere(f'pt_fruit{k}', .06, p, mat('SH_Persim', 0xf07020, 0, .4, coat=.6), tr, 10, 6)
        box(f'pt_snow{k}', (.3, .06, .03), (p[0] * .7 + .06, p[1] * .7, p[2] * .9 + .1), snow, tr)
    # falling snow
    flakes = node('snowfall', rt); fl = []
    fm = mat('SH_Flake', 0xffffff, 0, .5, emit=0xffffff, emit_s=.3)
    for k in range(220):
        f = sphere(f'flake{k}', .018, (rr.uniform(-L / 2, L / 2), rr.uniform(-W / 2 - 1, W / 2 + 1), rr.uniform(0, 6)), fm, flakes, 5, 3)
        fl.append(f)
    flakes.scale = OFF
    D_ = 4.0
    clip(lanterns, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for q, hw in enumerate(hanji_lit): clip(hw, 'illuminate', 'scale', [(0, OFF), (.4 + q * .05, OFF), (.45 + q * .05, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(flakes, 'snowfall', 'scale', [(0, OFF), (.02, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, f in enumerate(fl[:160]):
        p = tuple(f.location); ph = rr.uniform(0, 6)
        ks = []
        for i in range(17):
            t = i / 4; z = (p[2] - t * 1.2) % 6
            ks.append((t, (p[0] + .2 * math.sin(t * 1.3 + ph), p[1] + .15 * math.cos(t * 1.1 + ph), z)))
        clip(f, 'snowfall', 'location', ks, linear=True)
    for lv, sx in gate: clip(lv, 'gate', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (2.2, (0, 0, sx * 1.4)), (D_, (0, 0, sx * 1.4))])
    return rt

def reformer(name, parent, loc, rz):
    g = node(name, parent, loc, (0, 0, rz))
    frame = mat('PL_Frame', 0xd8c0a0, 0, .4, tex='wood_oak_col.jpg'); alu = mat('PL_Alu', 0xd8dce0, .8, .3)
    for sx in (-1, 1): box(f'{name}_rail{sx}', (.08, 2.4, .2), (sx * .33, 0, .25), frame, g)
    for sy in (-1, 1): box(f'{name}_end{sy}', (.74, .08, .2), (0, sy * 1.2, .25), frame, g)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'{name}_leg{sx}{sy}', (.08, .08, .15), (sx * .33, sy * 1.15, .075), frame, g)
    car = node(f'{name}_carriage', g, (0, .2, 0))
    rbox(f'{name}_pad', (.6, .8, .1), (0, 0, .4), mat('PL_Pad', 0x3a4a5a, 0, .6), car, .03)
    for sx in (-1, 1): rbox(f'{name}_shoulder{sx}', (.1, .1, .18), (sx * .14, .42, .52), mat('PL_Pad', 0x3a4a5a, 0, .6), car, .03)
    rbox(f'{name}_head', (.3, .2, .06), (0, .48, .46), mat('PL_Pad', 0x3a4a5a, 0, .6), car, .02)
    for q in range(4): stick(f'{name}_spring{q}', (-.15 + q * .1, -1.1, .3), (-.15 + q * .1, -.4, .33), .012, mat(f'PL_Spring{q}', (0xd83a2a, 0x2a8ad8, 0xf0c040, 0x3aa05a)[q], .6, .3), g, 6)
    stick(f'{name}_footbar', (-.33, -1.05, .62), (.33, -1.05, .62), .02, alu, g, 8)
    for sx in (-1, 1): stick(f'{name}_fbpost{sx}', (sx * .33, -1.15, .35), (sx * .33, -1.05, .62), .015, alu, g, 6)
    straps = []
    for sx in (-1, 1):
        stick(f'{name}_rope_post{sx}', (sx * .33, 1.2, .35), (sx * .33, 1.2, .75), .015, alu, g, 6)
        st = node(f'{name}_strap{sx}', g, (sx * .33, 1.2, .75))
        stick(f'{name}_rope{sx}', (0, 0, 0), (0, -.6, -.3), .005, M_blackmatte(), st, 4)
        torus(f'{name}_loop{sx}', .06, .012, (0, -.6, -.36), mat('PL_Loop', 0x2a2a2a, 0, .6), st, 12, 4, rot=(0, PI / 2, 0))
        straps.append(st)
    return g, car, straps

def pilates(rt):
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3, 3, 3.0
    box('floor', (9, 6, .04), (0, 0, -.02), mat('PL_Floor', 0xffffff, 0, .5, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.3), rt); uv_box(rt.children[-1], 1.6)
    box('ceiling', (9, 6, .04), (0, 0, H + .02), mat('PL_Ceil', 0xfaf8f4, 0, .8), rt)
    wm = mat('PL_Wall', 0xf4efe6, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(1.0, 5.0, .7, 2.6)]), ('w_front', (X0, Y0), (X1, Y0), [(7.2, 8.4, 0, 2.3)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('window_glass', (.02, 4.0, 1.9), (X1, 0, 1.65), mat('PL_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.2, double=True), rt)
    box('mirror_wall', (8.0, .02, 2.0), (-.3, Y1 - .07, 1.3), mat('PL_Mirror', 0xffffff, 1, .02), rt)
    cars = []; straps = []
    for k in range(4):
        g, car, st = reformer(f'reformer{k}', rt, (-3.4 + k * 1.6, .3, 0), 0)
        cars.append(car); straps += st
    # cadillac tower
    cd = node('cadillac', rt, (X0 + .7, -1.8, 0), (0, 0, PI / 2))
    alu = mat('PL_Alu', 0xd8dce0, .8, .3)
    rbox('cd_table', (.75, 2.1, .12), (0, 0, .62), mat('PL_Pad', 0x3a4a5a, 0, .6), cd, .03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            stick(f'cd_post{sx}{sy}', (sx * .4, sy * 1.05, 0), (sx * .4, sy * 1.05, 2.1), .025, alu, cd, 8)
        stick(f'cd_top{sx}', (sx * .4, -1.05, 2.1), (sx * .4, 1.05, 2.1), .025, alu, cd, 8)
    for sy in (-1, 1): stick(f'cd_cross{sy}', (-.4, sy * 1.05, 2.1), (.4, sy * 1.05, 2.1), .025, alu, cd, 8)
    stick('cd_trapeze', (0, 0, 2.1), (0, 0, 1.6), .01, M_blackmatte(), cd, 4); stick('cd_bar', (-.25, 0, 1.6), (.25, 0, 1.6), .015, M_walnut(), cd, 6)
    # wunda chair, mats, balls, rings
    wc = node('wunda', rt, (2.8, -2.0, 0))
    rbox('wc_box', (.6, .6, .6), (0, 0, .3), mat('PL_Chair', 0xd8c0a0, 0, .4, tex='wood_oak_col.jpg'), wc, .03)
    rbox('wc_pad', (.6, .6, .06), (0, 0, .63), mat('PL_Pad', 0x3a4a5a, 0, .6), wc, .02)
    box('wc_pedal', (.5, .3, .03), (0, -.4, .2), mat('PL_Pad', 0x3a4a5a, 0, .6), wc, rot=(.4, 0, 0))
    for q in range(3): rbox(f'mat{q}', (.6, 1.8, .015), (.5 + q * .75, -2.3, .008), mat(f'PL_Mat{q}', (0xd8a0b0, 0xa0c0d8, 0xb0d0a0)[q], 0, .8), rt, .005)
    for q, (x, y, c) in enumerate(((X1 - .5, Y1 - .5, 0x8ab0d8), (X1 - 1.1, Y1 - .4, 0xd8a0b0))): sphere(f'ball{q}', .32, (x, y, .32), mat(f'PL_Ball{q}', c, 0, .3, coat=.6), rt, 20, 12)
    for q in range(3): torus(f'ring{q}', .17, .02, (X0 + .15, 1.0 + q * .4, 1.2), mat('PL_Ring', 0x2a2a2a, 0, .5), rt, 20, 6, rot=(0, PI / 2, 0))
    box('reception', (1.4, .55, 1.0), (3.4, Y0 + .5, .5), mat('PL_Recep', 0xffffff, 0, .3, coat=.6), rt)
    sign('pl_name', ['KURO 필라테스'], 2.2, .45, (-2.0, Y0 + .07, 2.4), (250, 246, 240), (120, 100, 80), rt, rot=(0, 0, PI), res=(900, 180), emit=0)
    plant('plant0', rt, (X1 - .4, Y0 + .4, 0), 1.2)
    lights = node('lights', rt)
    for x in (-3, 0, 3): box(f'cl{x}', (1.4, .3, .03), (x, 0, H - .03), glow('PL_Panel', 0xfff8f0, 9), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, c in enumerate(cars):
        ph = k * .6
        clip(c, 'reformer', 'location', [(t, (0, .2 + .45 * (.5 - .5 * math.cos(t * 2.2 + ph)), 0)) for t in [i / 8 for i in range(33)]])
    for k, s in enumerate(straps):
        clip(s, 'straps', 'rotation_euler', [(t, (.25 * math.sin(t * 2.5 + k), .1 * math.cos(t * 1.7 + k), 0)) for t in [i / 8 for i in range(33)]])
    return rt

for f in (snow_hanok_alley, pilates): f.keep_origin = True
ASSETS = {'ka_set_snow_hanok_alley': snow_hanok_alley, 'ka_set_pilates': pilates}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
