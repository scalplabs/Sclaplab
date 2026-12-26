"""Sets: an automatic car-wash tunnel, and an abandoned hospital corridor.
ka_set_carwash: KURO 자동세차 tunnel (about 18 x 6 m): a wet concrete floor with a conveyor track and guide rails, two
  spinning side brushes and a roof brush, spray arches with nozzles, a dryer arch, a coloured LED entry sign, a
  traffic light, and a compact car on the track.  Clips: 'illuminate', 'brushes' (brushes spin), 'spray' (water
  curtains run), 'car' (the car creeps forward).
ka_set_abandoned_ward: an abandoned hospital corridor (about 22 x 3.2 m): stained peeling walls, a debris-strewn floor
  with papers and broken tiles, an overturned wheelchair, a rusty gurney, doors left ajar, a fallen ceiling panel with
  hanging wires, a green exit sign and failing fluorescent tubes.  Clips: 'flicker' (tubes stutter), 'door' (a door
  creaks open).
All names fictional (KURO).  run: python3 a_set_carwash_abandoned.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFilter
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign, glow, tile_tex

PI = math.pi
OFF = (.001, .001, .001)

def brush(name, parent, loc, h, r, col, axis='z'):
    g = node(name, parent, loc)
    rot = (0, 0, 0) if axis == 'z' else (0, PI / 2, 0)
    cyl(f'{name}_core', .06, h, (0, 0, 0), M_satin(), g, 10, rot=rot)
    m = mat(f'CW_Brush{col:06x}', col, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=2)
    n = 30
    for q in range(n):
        a = q * 2 * PI / n
        if axis == 'z': box(f'{name}_fin{q}', (r, .008, h * .95), (r / 2 * math.cos(a), r / 2 * math.sin(a), 0), m, g, rot=(0, 0, a))
        else: box(f'{name}_fin{q}', (h * .95, .008, r), (0, r / 2 * math.cos(a), r / 2 * math.sin(a)), m, g, rot=(a, 0, 0))
    return g

def carwash(rt):
    X0, X1, Y0, Y1, H = -3, 3, -9, 9, 4.2
    box('floor', (6, 18, .04), (0, 0, -.02), mat('CW_Floor', 0x5a5a5c, .1, .12, coat=1, ntex='concrete_nrm.jpg', nstr=.6), rt)
    box('ceiling', (6, 18, .04), (0, 0, H + .02), mat('CW_Ceil', 0x3a3e44, .3, .5), rt)
    wm = mat('CW_Wall', 0xd8dcde, .1, .4, coat=.5)
    wall('w_left', (X0, Y0), (X0, Y1), rt, [], z1=H, m=wm, t=.15)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [], z1=H, m=wm, t=.15)
    for x in (X0 + .08, X1 - .08): box(f'stripe{x}', (.02, 18, .3), (x, 0, 1.2), mat('CW_Stripe', 0x1a6ad8, 0, .4), rt)
    for sx in (-1, 1): box(f'guide{sx}', (.08, 16, .12), (sx * .95, 0, .06), M_satin(), rt)
    box('track', (.4, 16, .05), (-.75, 0, .025), mat('CW_Track', 0x2a2a2c, .7, .4), rt)
    for q in range(30): box(f'roller{q}', (.36, .08, .05), (-.75, -7.5 + q * .52, .06), M_satin(), rt)
    brushes = []
    for k, (x, y) in enumerate(((-1.7, -1.0), (1.7, -1.0))):
        g = brush(f'sidebrush{k}', rt, (x, y, 1.3), 2.4, .55, (0x2a8ad8, 0xd83a8a)[k]); brushes.append((g, 'z', 1 if k else -1))
    gt = brush('topbrush', rt, (0, 1.8, 2.3), 3.2, .5, 0x30c070, 'x'); brushes.append((gt, 'x', 1))
    stick('tb_arm_l', (-1.8, 1.8, 2.3), (-2.8, 1.8, 2.3), .06, M_satin(), rt, 8); stick('tb_arm_r', (1.8, 1.8, 2.3), (2.8, 1.8, 2.3), .06, M_satin(), rt, 8)
    for x in (-2.8, 2.8): stick(f'tb_post{x}', (x, 1.8, 0), (x, 1.8, H), .08, M_satin(), rt, 8)
    # spray arches
    sprays = node('sprays', rt)
    for k, y in enumerate((-5.0, -3.8)):
        for p in ((-2.6, y, 0, -2.6, y, 3.4), (2.6, y, 0, 2.6, y, 3.4), (-2.6, y, 3.4, 2.6, y, 3.4)):
            stick(f'arch{k}_{p[0]}{p[2]}', p[:3], p[3:], .05, mat('CW_Pipe', 0xd8dcdf, .8, .3), rt, 8)
        for q in range(9):
            sphere(f'nozzle{k}_{q}', .03, (-2.0 + q * .5, y, 3.35), M_blackmatte(), rt, 6, 4)
        for q in range(9):
            for j in range(3):
                x_ = -2.0 + q * .5 + (j - 1) * .09
                stick(f'stream{k}_{q}_{j}', (x_, y, 3.3), (x_ + (j - 1) * .25, y + .05 * (j - 1), .05), .006, mat('CW_Stream', 0xe0f0ff, 0, .05, transm=.6, alpha=.55, emit=0x3a6a9a, emit_s=.6), sprays, 4)
    sprays.scale = OFF
    dry = node('dryer', rt, (0, 5.0, 0))
    for sx in (-1, 1): rbox(f'dr_side{sx}', (.5, .8, 3.4), (sx * 2.5, 0, 1.7), mat('CW_Dryer', 0xf0c020, .2, .4), dry, .08)
    rbox('dr_top', (5.5, .8, .5), (0, 0, 3.4), mat('CW_Dryer', 0xf0c020, .2, .4), dry, .08)
    sign('cw_sign', ['KURO 자동세차', '세차 중'], 3.0, .7, (0, Y0 + .4, 3.6), (10, 10, 20), (80, 200, 255), rt, rot=(0, 0, PI), res=(900, 210), emit=6)
    tl = node('tlight', rt, (2.3, Y1 - .5, 2.5))
    box('tl_body', (.3, .2, .6), (0, 0, 0), M_blackmatte(), tl)
    sphere('tl_g', .08, (0, -.11, -.15), glow('CW_Green', 0x30ff60, 20), tl, 10, 6)
    sphere('tl_r', .08, (0, -.11, .15), mat('CW_RedOff', 0x401010, 0, .4), tl, 10, 6)
    car = node('car', rt, (-.2, -6.5, .05))
    import a_props_hd43 as H43
    H43.hd_compact_car(car)
    lights = node('lights', rt)
    for y in (-7, -3.5, 0, 3.5, 7): box(f'tube{y}', (.2, 1.6, .04), (0, y, H - .04), glow('CW_Tube', 0xeaf4ff, 14), lights)
    for x in (X0 + .1, X1 - .1): box(f'led{x}', (.03, 17, .04), (x, 0, H - .2), glow('CW_LED', 0x40a0ff, 8), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for g, ax, sg in brushes:
        if ax == 'z': clip(g, 'brushes', 'rotation_euler', [(0, (0, 0, 0)), (4.0, (0, 0, sg * 2 * PI * 6))], linear=True)
        else: clip(g, 'brushes', 'rotation_euler', [(0, (0, 0, 0)), (4.0, (sg * 2 * PI * 5, 0, 0))], linear=True)
    clip(sprays, 'spray', 'scale', [(t, (1, 1, 1 if int(t * 6) % 2 == 0 else .985)) for t in [i / 12 for i in range(49)]])
    p = tuple(car.location)
    clip(car, 'car', 'location', [(0, p), (4.0, (p[0], p[1] + 3.0, p[2]))], linear=True)
    car.location = p
    return rt

def grime_tex(base):
    def fn(im, d):
        from PIL import Image, ImageDraw
        W, H_ = im.size; r = random.Random(sum(base))
        lay = Image.new('RGB', (W, H_), base); dl = ImageDraw.Draw(lay)
        for q in range(260):
            x, y = r.uniform(0, W), r.uniform(0, H_); s_ = r.uniform(6, 50); k = r.uniform(.78, .95)
            dl.ellipse([x - s_, y - s_ * .7, x + s_, y + s_ * .7], fill=tuple(int(c * k) for c in base))
        for q in range(30):   # damp band near the floor
            x = r.uniform(0, W); dl.rectangle([x, H_ * .78, x + r.uniform(40, 160), H_], fill=tuple(int(c * r.uniform(.6, .75)) for c in base))
        lay = lay.filter(ImageFilter.GaussianBlur(14)); dl = ImageDraw.Draw(lay)
        for q in range(45):   # drips
            x = r.uniform(0, W); y0 = r.uniform(0, H_ * .4)
            dl.line([(x, y0), (x + r.uniform(-3, 3), y0 + r.uniform(80, 300))], fill=tuple(int(c * .62) for c in base), width=int(r.uniform(2, 5)))
        for q in range(10):   # peeled paint showing old plaster
            x, y = r.uniform(0, W), r.uniform(H_ * .1, H_ * .8); s_ = r.uniform(25, 70)
            pts = [(x + s_ * math.cos(a) * r.uniform(.6, 1.2), y + s_ * .7 * math.sin(a) * r.uniform(.6, 1.2)) for a in [i * PI / 5 for i in range(10)]]
            dl.polygon(pts, fill=(196, 186, 160)); dl.line(pts + [pts[0]], fill=(110, 104, 90), width=2)
        lay = lay.filter(ImageFilter.GaussianBlur(1.2))
        im.paste(lay)
    return fn

def abandoned_ward(rt):
    X0, X1, Y0, Y1, H = -11, 11, -1.6, 1.6, 2.9
    box('floor', (22, 3.2, .04), (0, 0, -.02), mat('AW_Floor', 0xffffff, 0, .5, tex=_tex('aw_tile.jpg', (512, 512), tile_tex((150, 150, 136), (90, 88, 80), 8)), coat=.2, ntex='concrete_nrm.jpg', nstr=1.2), rt)
    uv_box(rt.children[-1], 1.5)
    box('ceiling', (22, 3.2, .04), (0, 0, H + .02), mat('AW_Ceil', 0x8a8a80, 0, .9, ntex='concrete_nrm.jpg', nstr=1), rt)
    wm = mat('AW_Wall', 0xffffff, 0, .85, tex=_tex('aw_wall2.jpg', (1024, 512), grime_tex((178, 186, 170))), ntex='concrete_nrm.jpg', nstr=1.0)
    doors_y = [(-8, 1), (-3, -1), (2, 1), (6, -1)]
    wall('w_left', (X0, Y1), (X1, Y1), rt, [(x - X0 - .5, x - X0 + .5, 0, 2.1) for x, s in doors_y if s > 0], z1=H, m=wm, t=.15)
    wall('w_right', (X0, Y0), (X1, Y0), rt, [(x - X0 - .5, x - X0 + .5, 0, 2.1) for x, s in doors_y if s < 0], z1=H, m=wm, t=.15)
    wall('w_end', (X1, Y0), (X1, Y1), rt, [], z1=H, m=wm, t=.15)
    wall('w_start', (X0, Y0), (X0, Y1), rt, [(.8, 2.4, 0, 2.2)], z1=H, m=wm, t=.15)
    for o in list(rt.children):
        if o.type == 'MESH' and o.name.startswith('w_'): uv_box(o, 1.2)
    for x in (X0, X1): pass
    box('handrail_l', (22, .06, .06), (0, Y1 - .12, .9), mat('AW_Rust', 0x6a4a30, .5, .7), rt)
    box('handrail_r', (22, .06, .06), (0, Y0 + .12, .9), mat('AW_Rust', 0x6a4a30, .5, .7), rt)
    creak = None
    for k, (x, s) in enumerate(doors_y):
        dn = node(f'door{k}', rt, (x - .5, s * 1.6, 0))
        ang = (.4, 1.1, .0, .7)[k]
        box(f'door{k}_slab', (1.0, .05, 2.08), (.5, 0, 1.04), mat('AW_Door', 0x8a9a8a, .1, .7, ntex='concrete_nrm.jpg', nstr=.8), dn)
        box(f'door{k}_win', (.3, .06, .4), (.5, 0, 1.5), mat('AW_DWin', 0x2a2e2a, .2, .2), dn)
        sign(f'aw_room{k}', [f'{30 + k * 2}{k + 1}호'], .3, .12, (.5, -s * .03, 1.85), (200, 200, 190), (40, 40, 40), dn, rot=(0, 0, 0 if s > 0 else PI), res=(240, 96), emit=0)
        dn.rotation_euler = (0, 0, -s * ang)
        if k == 2: creak = dn
    # debris
    r = random.Random(5)
    for q in range(40):
        box(f'paper{q}', (r.uniform(.15, .3), r.uniform(.2, .3), .002), (r.uniform(-10, 10), r.uniform(-1.3, 1.3), .003), mat(f'AW_Paper{q % 3}', (0xd8d4c4, 0xc8c0a8, 0xe0dcd0)[q % 3], 0, .8), rt, rot=(0, 0, r.uniform(0, PI)))
    for q in range(25):
        box(f'tilechip{q}', (r.uniform(.05, .15), r.uniform(.05, .15), .01), (r.uniform(-10, 10), r.uniform(-1.4, 1.4), .006), mat('AW_Chip', 0xa8a898, 0, .6), rt, rot=(0, 0, r.uniform(0, PI)))
    wc = node('wheelchair', rt, (-5.5, .6, .35), (1.4, 0, .6))
    torus('wc_wheel_l', .3, .015, (-.28, 0, 0), M_satin(), wc, 24, 6, rot=(0, PI / 2, 0))
    torus('wc_wheel_r', .3, .015, (.28, 0, 0), M_satin(), wc, 24, 6, rot=(0, PI / 2, 0))
    box('wc_seat', (.5, .45, .04), (0, 0, .1), mat('AW_Vinyl', 0x2a2a2a, 0, .6), wc)
    box('wc_back', (.5, .04, .5), (0, .22, .35), mat('AW_Vinyl', 0x2a2a2a, 0, .6), wc)
    gn = node('gurney', rt, (3.6, -.7, 0), (0, 0, .25))
    box('gn_top', (.65, 1.9, .06), (0, 0, .82), mat('AW_Rust', 0x6a4a30, .5, .7), gn, rot=(.06, 0, 0))
    rbox('gn_mat', (.6, 1.6, .1), (0, .1, .9), mat('AW_Mat', 0x8a8a6a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1.5), gn, .03, rot=(.06, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'gn_leg{sx}{sy}', (sx * .28, sy * .85, .08), (sx * .28, sy * .85, .8), .02, mat('AW_Rust', 0x6a4a30, .5, .7), gn, 6)
    box('panel_fallen', (.6, 1.2, .02), (-1.0, .2, .3), mat('AW_Panel', 0xb8b4a4, 0, .8), rt, rot=(.9, 0, .3))
    for q in range(4): stick(f'wire{q}', (-1.0 + q * .1, .1, H), (-1.1 + q * .12, .3 + q * .05, 1.6 + q * .2), .006, mat('AW_Wire', (0x1a1a1a, 0xa82a1a, 0x2a4aa8, 0xd8c020)[q], 0, .5), rt, 4)
    box('hole', (.6, 1.2, .03), (-1.0, .1, H + .005), M_blackmatte(), rt)
    sign('aw_exit', ['비상구  EXIT'], .7, .2, (X1 - .09, 0, 2.4), (10, 120, 50), (240, 255, 240), rt, rot=(0, 0, -PI / 2), res=(420, 120), emit=5)
    sign('aw_ward', ['KURO 병원  3병동'], 1.6, .25, (-7.0, Y1 - .085, 2.4), (190, 194, 180), (60, 60, 60), rt, res=(800, 125), emit=0)
    tubes = []
    for k, x in enumerate((-9, -5, -1, 3, 7)):
        tn = node(f'tube{k}', rt)
        box(f'tube{k}_g', (1.2, .12, .03), (x, 0, H - .04), glow('AW_Tube', 0xd8f0e0, 10 if k != 3 else 0), tn)
        box(f'tube{k}_fix', (1.3, .2, .04), (x, 0, H - .02), mat('AW_Fixture', 0x9a9a8e, .3, .6), rt)
        tubes.append(tn)
    D_ = 4.0
    for k, tn in enumerate(tubes):
        rr = random.Random(k * 7)
        clip(tn, 'flicker', 'scale', [(t, (1, 1, 1) if rr.random() > (.15, .55, .3, .9, .4)[k] else OFF) for t in [i / 12 for i in range(49)]])
    a0 = tuple(creak.rotation_euler)
    clip(creak, 'door', 'rotation_euler', [(0, a0), (.6, a0), (3.0, (0, 0, a0[2] - 1.0)), (D_, (0, 0, a0[2] - 1.0))])
    return rt

for f in (carwash, abandoned_ward): f.keep_origin = True
ASSETS = {'ka_set_carwash': carwash, 'ka_set_abandoned_ward': abandoned_ward}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
