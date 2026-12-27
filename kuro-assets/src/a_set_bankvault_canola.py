"""Sets: a bank's underground vault, and a canola flower field by the sea.
ka_set_bank_vault: KURO은행 지하 금고 (10 x 8 m): a round vault door with spokes, bolts and a hinge, a steel gate, walls
  of safe deposit boxes, a centre table with cash bundles and gold bars, a security camera, a red laser grid and
  warning lights.  Clips: 'illuminate', 'door' (the vault wheel turns and the door swings open), 'lasers' (the
  laser grid switches on and sweeps), 'alarm' (the red alarm lamps spin), 'boxes' (a deposit box slides out).
ka_set_canola_field: KURO 유채꽃밭 (40 x 30 m): rolling yellow canola fields with a footpath, a stone wall, a wooden
  photo frame, a windmill, a few low stone houses, a coastline with sea and a lighthouse in the distance.
  Clips: 'illuminate', 'wind' (the canola sways in waves), 'windmill' (the sails turn), 'petals' (petals drift),
  'sea' (the sea ripples).
All names fictional.  run: python3 a_set_bankvault_canola.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign as _sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)

def sign(name, lines, w, h, loc, bg, fg, *a, **k):
    c = lambda v: ((v >> 16) & 255, (v >> 8) & 255, v & 255) if isinstance(v, int) else v
    return _sign(name, lines, w, h, loc, c(bg), c(fg), *a, **k)

def boxes_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(90, 92, 96))
    from PIL import ImageFont
    f = ImageFont.truetype(FK, 18); n = 0
    for r in range(8):
        for c in range(10):
            x0 = c * W / 10; y0 = r * H_ / 8
            d.rectangle([x0 + 3, y0 + 3, x0 + W / 10 - 3, y0 + H_ / 8 - 3], fill=(176, 178, 182), outline=(110, 112, 116), width=2)
            d.ellipse([x0 + W / 20 - 6, y0 + H_ / 16 - 6, x0 + W / 20 + 6, y0 + H_ / 16 + 6], fill=(60, 60, 64))
            n += 1; d.text((x0 + 8, y0 + 6), f'{100 + n}', fill=(40, 40, 44), font=f)

def bank_vault(rt):
    X0, X1, Y0, Y1, H = -5, 5, -4, 4, 3.0
    rr = random.Random(2271)
    uv_box(box('floor', (10, 8, .04), (0, 0, -.02), mat('BVT_Floor', 0xffffff, .2, .3, tex=_tex('bvt_floor.jpg', (512, 512), tile_tex((70, 72, 76), (50, 52, 56), 4)), coat=.6), rt), 1.0)
    box('ceiling', (10, 8, .04), (0, 0, H + .02), mat('BVT_Ceil', 0x5a5e64, .5, .5), rt)
    wm = mat('BVT_Wall', 0x6a6e74, .6, .4)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), []), ('w_e', (X1, Y0), (X1, Y1), []), ('w_w', (X0, Y0), (X0, Y1), []), ('w_s', (X0, Y0), (X1, Y0), [(4.8, 7.6, .05, 2.75)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.6)
    tex = _tex('bvt_boxes.jpg', (1000, 640), boxes_fn)
    for nm, (x, y, rz, w) in (('bw_n', (0, Y1 - .32, 0, 9.0)), ('bw_e', (X1 - .32, .5, -PI / 2, 6.0)), ('bw_w', (X0 + .32, .5, PI / 2, 6.0))):
        plane_uv(nm, w, 2.6, (x, y, 1.4), mat('BVT_Boxes', 0xffffff, .8, .3, tex=tex), rt, rot=(0, 0, rz))
    dbox = node('dbox', rt, (1.5, Y1 - .3, 1.55))
    box('dbox_b', (.88, .5, .3), (0, 0, 0), mat('BVT_DBox', 0xb0b2b6, .8, .3), dbox)
    box('dbox_f', (.88, .02, .3), (0, -.26, 0), mat('BVT_DBoxF', 0xc8cacc, .8, .25), dbox)
    # vault door (round) at south opening
    vd = node('vaultdoor', rt, (1.2, Y0 - .05, 1.4))
    cyl('vd_frame', 1.35, .5, (0, .2, 0), mat('BVT_Steel', 0x8a9098, .9, .3), rt, 40, rot=(PI / 2, 0, 0)) if False else None
    torus('vd_ring', 1.32, .1, (0, Y0 + .05, 1.4), mat('BVT_Steel', 0x8a9098, .9, .3), rt, 40, 8, rot=(PI / 2, 0, 0))
    hinge = node('vd_hinge', rt, (1.2 - 1.3, Y0 - .35, 1.4))
    door = node('vd_door', hinge, (1.3, 0, 0))
    cyl('vd_disc', 1.25, .7, (0, .35, 0), mat('BVT_Door', 0xa8aeb4, .9, .25), door, 40, rot=(PI / 2, 0, 0))
    for k in range(12):
        a = k * 2 * PI / 12
        cyl(f'vd_bolt{k}', .06, .35, (1.15 * math.cos(a), .35, 1.15 * math.sin(a)), M_chrome(), door, 10, rot=(0, -a + PI / 2, 0) if False else (0, 0, 0))
    for k in range(3): torus(f'vd_groove{k}', .4 + k * .3, .015, (0, .36, 0), mat('BVT_Groove', 0x6a7076, .9, .3), door, 40, 4, rot=(PI / 2, 0, 0))
    wheel = node('vd_wheel', door, (0, .4, 0))
    torus('vd_wheel_r', .4, .03, (0, 0, 0), M_chrome(), wheel, 28, 6, rot=(PI / 2, 0, 0))
    for k in range(5):
        a = k * 2 * PI / 5
        stick(f'vd_spoke{k}', (0, 0, 0), (.4 * math.cos(a), 0, .4 * math.sin(a)), .025, M_chrome(), wheel, 6)
        sphere(f'vd_knob{k}', .045, (.47 * math.cos(a), 0, .47 * math.sin(a)), M_chrome(), wheel, 10, 8)
    cyl('vd_hub', .1, .1, (0, 0, 0), M_chrome(), wheel, 16, rot=(PI / 2, 0, 0))
    sign('vd_plate', ['KURO BANK', 'TIME LOCK'], .7, .25, (0, .72, -.75), (40, 44, 48), (230, 200, 120), door, rot=(0, 0, PI), fs=50, emit=.3, res=(400, 140))
    gate = node('gate', rt, (1.2, Y0 + .45, 0))
    for k in range(12): stick(f'gt_bar{k}', (-1.1 + k * .2, 0, 0), (-1.1 + k * .2, 0, 2.5), .02, M_satin(), gate, 6)
    for z in (.1, 1.25, 2.45): stick(f'gt_rail{z}', (-1.15, 0, z), (1.15, 0, z), .03, M_satin(), gate, 6)
    # table with money
    tb = node('table', rt, (-1.0, .8, 0))
    box('tb_top', (2.0, 1.0, .06), (0, 0, .85), mat('BVT_Steel', 0x8a9098, .9, .3), tb)
    for sx in (-1, 1): box(f'tb_leg{sx}', (.06, .9, .82), (sx * .95, 0, .41), M_satin(), tb)
    for k in range(18):
        x = -.8 + (k % 6) * .3; y = -.3 + (k // 6) * .25
        for j in range(rr.randint(1, 4)): box(f'cash{k}_{j}', (.16, .07, .02), (x, y, .89 + j * .021), mat('BVT_Cash', 0xa8c8a0, 0, .7), tb)
        box(f'band{k}', (.03, .072, .088), (x, y, .92), mat('BVT_Band', 0xf4f0e8, 0, .6), tb) if k % 3 == 0 else None
    for k in range(8):
        box(f'gold{k}', (.2, .08, .05), (.55 + (k % 2) * .22, -.3 + (k // 2) * .12, .9 + (k // 4) * .05), mat('BVT_Gold', 0xe8b840, 1, .2), tb)
    rbox('case', (.6, .4, .18), (-.4, .5, .97), mat('BVT_Case', 0x1a1a1e, .4, .3), tb, .03)
    cam = node('cctv', rt, (X0 + .7, Y0 + .7, H - .3), (0, 0, -.8))
    box('cctv_b', (.12, .3, .12), (0, 0, 0), mat('BVT_CCTV', 0xe8e8e4, .2, .4), cam, rot=(.4, 0, 0))
    sphere('cctv_led', .015, (0, -.16, -.05), glow('BVT_CCLed', 0xff2020, 20), cam, 6, 4)
    lasers = node('lasers', rt, (0, .2, 0))
    for k in range(7):
        stick(f'laser{k}', (X0 + .6, -2.5 + k * .3, .4 + (k % 3) * .55), (X1 - .6, -1.0 + k * .4, .3 + ((k + 1) % 3) * .6), .006, glow('BVT_Laser', 0xff1010, 14), lasers, 3)
    lasers.scale = OFF
    alarms = []
    for k, (x, y) in enumerate(((X0 + .4, Y1 - .4), (X1 - .4, Y1 - .4))):
        ag = node(f'alarm{k}', rt, (x, y, H - .2))
        cyl(f'al{k}_dome', .12, .15, (0, 0, -.15), mat('BVT_AlarmD', 0xd82a2a, 0, .1, alpha=.6), ag, 14)
        box(f'al{k}_beam', (.2, .03, .06), (.08, 0, -.07), glow('BVT_Alarm', 0xff2010, 10), ag)
        alarms.append(ag)
    lights = node('lights', rt)
    for k in range(3): box(f'cl{k}', (1.4, .3, .04), (-3 + k * 3, 0, H - .04), glow('BVT_CL', 0xf0f4ff, 16), lights)
    lights.scale = OFF
    D_ = 8.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(wheel, 'door', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (2.5, (0, 3 * PI, 0)), (D_, (0, 3 * PI, 0))])
    clip(hinge, 'door', 'rotation_euler', [(0, (0, 0, 0)), (2.6, (0, 0, 0)), (5.5, (0, 0, -1.7)), (D_, (0, 0, -1.7))])
    clip(lasers, 'lasers', 'scale', [(0, OFF), (1.0, OFF), (1.05, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(lasers, 'lasers', 'rotation_euler', [(t / 10, (0, 0, .05 * math.sin(t / 10 * 1.5))) for t in range(81)])
    for ag in alarms: clip(ag, 'alarm', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 40))], linear=True)
    clip(dbox, 'boxes', 'location', [(0, (1.5, Y1 - .3, 1.55)), (1.0, (1.5, Y1 - .3, 1.55)), (2.5, (1.5, Y1 - .8, 1.55)), (D_, (1.5, Y1 - .8, 1.55))])
    return rt

def canola_fn(im, d):
    W, H_ = im.size; rr = random.Random(2272); d.rectangle([0, 0, W, H_], fill=(200, 180, 30))
    for k in range(5000):
        x = rr.randint(0, W); y = rr.randint(0, H_); r = rr.randint(1, 4)
        d.ellipse([x - r, y - r, x + r, y + r], fill=rr.choice([(250, 220, 40), (240, 200, 20), (90, 130, 40), (255, 236, 80)]))

def sea_fn(im, d):
    W, H_ = im.size; rr = random.Random(2273); d.rectangle([0, 0, W, H_], fill=(40, 110, 150))
    for k in range(700):
        x = rr.randint(0, W); y = rr.randint(0, H_); w = rr.randint(10, 40)
        d.line([(x, y), (x + w, y)], fill=rr.choice([(70, 140, 180), (30, 90, 130), (190, 220, 230)]), width=2)

def canola_field(rt):
    rr = random.Random(2274)
    uv_box(box('ground', (60, 44, .1), (0, 0, -.05), mat('CNF_Grass', 0x5a8a3a, 0, .9), rt), 4.0)
    fields = []
    cm = mat('CNF_Canola', 0xffffff, 0, .8, tex=_tex('cnf_canola.jpg', (512, 512), canola_fn))
    for k in range(6):
        x = -15 + (k % 3) * 11; y = -8 + (k // 3) * 10
        fg = node(f'field{k}', rt, (x, y, 0))
        for r in range(8):
            row = node(f'f{k}_row{r}', fg, (0, -3.5 + r * 1.0, 0))
            rbox(f'f{k}_r{r}', (9.0, .85, .8), (0, 0, .4), mat('CNF_Stem', 0x3a6a1a, 0, .8), row, .3)
            for j in range(56): sphere(f'f{k}_r{r}_b{j}', rr.uniform(.12, .16), (-4.35 + j * .158, rr.uniform(-.34, .34), .78 + rr.uniform(-.02, .1)), mat(f'CNF_Fl{j % 3}', (0xf0d400, 0xe8c800, 0xf8e030)[j % 3], 0, .55), row, 6, 4, scale=(1, 1, .6))
            fields.append(row)
    for k in range(2): box(f'path{k}', (40, 1.2, .02), (0, -2.9 + k * 10 if k == 0 else 6.9, .01), mat('CNF_Path', 0xb8a070, 0, .9), rt) if False else None
    box('path_main', (1.4, 40, .02), (-4.5, 0, .01), mat('CNF_Path', 0xb8a070, 0, .9), rt)
    box('path_cross', (40, 1.4, .02), (0, -2.5, .01), mat('CNF_Path', 0xb8a070, 0, .9), rt)
    sm = mat('CNF_Basalt', 0x3a3a3c, 0, .9)
    for k in range(40): sphere(f'swall{k}', rr.uniform(.25, .4), (-20 + k * 1.0, -13.5, .3 + rr.uniform(0, .3)), sm, rt, 8, 6, scale=(1.3, 1, 1))
    pf = node('frame', rt, (-4.5, -6, 0))
    for sx in (-1, 1): stick(f'pf_post{sx}', (sx * 1.1, 0, 0), (sx * 1.1, 0, 2.4), .07, M_walnut(), pf, 8)
    for z in (.6, 2.4): stick(f'pf_bar{z}', (-1.15, 0, z), (1.15, 0, z), .06, M_walnut(), pf, 8)
    sign('pf_sign', ['KURO 유채꽃 축제'], 1.8, .3, (0, -.08, 2.65), (250, 240, 210), (60, 100, 40), pf, fs=80, emit=.2, res=(600, 100))
    wm_ = node('windmill', rt, (12, 8, 0))
    lathe('wm_tower', [(1.4, 0), (.9, 6.5), (0, 6.6)], (0, 0, 0), mat('CNF_WM', 0xf4f0e8, 0, .6), wm_, 16)
    lathe('wm_cap', [(1.0, 0), (.0, 1.2)], (0, 0, 6.4), mat('CNF_WMRoof', 0xb83a2a, 0, .5), wm_, 16)
    sails = node('wm_sails', wm_, (0, -1.0, 6.2))
    for k in range(4):
        a = k * PI / 2
        box(f'wm_sail{k}', (.6, .05, 3.2), (1.8 * math.cos(a) * 0 + 0, 0, 0), mat('CNF_Sail', 0xe8e0d0, 0, .7), sails, rot=(0, a, 0))
        stick(f'wm_arm{k}', (0, 0, 0), (3.4 * math.sin(a), 0, 3.4 * math.cos(a)), .05, M_walnut(), sails, 6)
    for k in range(4):
        a = k * PI / 2
        for c in sails.children:
            pass
    for k, (x, y) in enumerate(((16, -6), (19, -3), (-19, 9))):
        hs = node(f'house{k}', rt, (x, y, 0))
        uv_box(box(f'hs{k}_b', (5, 3.5, 2.4), (0, 0, 1.2), mat('CNF_Stone', 0x6a6662, 0, .9), hs), 1.0)
        lathe(f'hs{k}_roof', [(3.4, 0), (.2, 1.3)], (0, 0, 2.4), mat('CNF_Thatch', 0x9a8a5a, 0, .95), hs, 4).rotation_euler = (0, 0, PI / 4)
    sea = node('sea', rt)
    plane_uv('sea_p', 200, 60, (0, -45, -.2), mat('CNF_Sea', 0xffffff, .2, .1, tex=_tex('cnf_sea.jpg', (512, 512), sea_fn), coat=1), sea, rot=(-PI / 2, 0, 0))
    box('cliff', (80, 3, 1.4), (0, -16, -.5), mat('CNF_Basalt', 0x3a3a3c, 0, .9), rt)
    lh = node('lighthouse', rt, (-30, -40, 0))
    lathe('lh_tower', [(1.6, 0), (1.0, 12), (0, 12.1)], (0, 0, 0), mat('CNF_LH', 0xf4f4f0, 0, .5), lh, 16)
    for k in range(3): cyl(f'lh_band{k}', 1.45 - k * .17, .8, (0, 0, 2 + k * 3.4), mat('CNF_LHR', 0xd82a2a, 0, .5), lh, 16)
    pet = node('petals', rt)
    for k in range(150): box(f'pt{k}', (.03, .03, .002), (rr.uniform(-10, 10), rr.uniform(-10, 8), rr.uniform(.5, 4)), mat('CNF_Petal', 0xf8e040, 0, .6), pet, rot=(rr.uniform(0, 3), rr.uniform(0, 3), 0))
    lights = node('lights', rt)
    sphere('lh_lamp', .5, (-30, -40, 12.5), glow('CNF_LHL', 0xfff0c0, 20), lights, 10, 8)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, row in enumerate(fields):
        ph = row.parent.location.x * .3 + row.location.y * .5
        clip(row, 'wind', 'rotation_euler', [(t / 10, (.06 * math.sin(t / 10 * 2.2 - ph), 0, 0)) for t in range(61)])
    clip(sails, 'windmill', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 2 * PI, 0))], linear=True)
    clip(pet, 'petals', 'location', [(t / 10, (.8 * t / 10, .3 * math.sin(t / 10), -.3 * t / 10)) for t in range(61)])
    clip(sea, 'sea', 'location', [(0, (0, 0, 0)), (D_, (2, 1, 0))], linear=True)
    return rt

for f in (bank_vault, canola_field): f.keep_origin = True
ASSETS = {'ka_set_bank_vault': bank_vault, 'ka_set_canola_field': canola_field}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
