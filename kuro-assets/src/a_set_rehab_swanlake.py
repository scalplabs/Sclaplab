"""Sets: a hospital rehabilitation therapy gym, and a lakeside dock with swan pedal boats.
ka_set_rehab_gym: KURO병원 재활치료실 (12 x 9 m): parallel walking bars with a mirror, a treatment table row with
  curtains, a stair trainer, a stationary bike, a treadmill, therapy balls, mats, a wall-bar ladder, wheelchairs and
  a window wall.  Clips: 'illuminate', 'bike' (the bike pedals turn), 'treadmill' (the belt runs), 'curtain' (a
  bed curtain slides), 'ball' (a therapy ball rolls).
ka_set_swan_lake: KURO호수공원 오리배 선착장 (30 x 20 m): a lake with a wooden dock and railing, six swan pedal boats
  moored and drifting, a ticket booth with a price sign, life-jacket rack, benches, willow trees, lamp posts and a
  far shore.  Clips: 'illuminate', 'boats' (the swan boats bob and one pedals out), 'water' (the lake ripples),
  'willow' (the willow branches sway).
All names fictional.  run: python3 a_set_rehab_swanlake.py [name ...]"""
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

def wheelchair(name, parent, loc, rz):
    g = node(name, parent, loc, (0, 0, rz))
    for sx in (-1, 1):
        torus(f'{name}_wh{sx}', .3, .02, (sx * .3, .05, .3), M_blackmatte(), g, 24, 6, rot=(0, PI / 2, 0))
        torus(f'{name}_hr{sx}', .27, .008, (sx * .33, .05, .3), M_chrome(), g, 24, 4, rot=(0, PI / 2, 0))
        cyl(f'{name}_cs{sx}', .07, .03, (sx * .22, -.35, .07), M_blackmatte(), g, 12, rot=(0, PI / 2, 0))
        stick(f'{name}_fr{sx}', (sx * .25, -.35, .12), (sx * .25, .15, .5), .012, M_chrome(), g, 6)
        stick(f'{name}_bk{sx}', (sx * .25, .15, .45), (sx * .25, .2, .95), .012, M_chrome(), g, 6)
    box(f'{name}_seat', (.46, .42, .03), (0, -.05, .5), mat('RH_Vinyl', 0x2a2a30, 0, .6), g)
    box(f'{name}_back', (.46, .03, .4), (0, .19, .75), mat('RH_Vinyl', 0x2a2a30, 0, .6), g)
    return g

def rehab_gym(rt):
    X0, X1, Y0, Y1, H = -6, 6, -4.5, 4.5, 3.0
    uv_box(box('floor', (12, 9, .04), (0, 0, -.02), mat('RH_Floor', 0xffffff, 0, .35, tex=_tex('rh_floor.jpg', (512, 512), tile_tex((206, 196, 170), (190, 180, 154), 2)), coat=.4), rt), 1.0)
    box('ceiling', (12, 9, .04), (0, 0, H + .02), mat('RH_Ceil', 0xf0f0ec, 0, .9), rt)
    wm = mat('RH_Wall', 0xe8f0ec, 0, .8)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), [(1, 11, .8, 2.6)]), ('w_e', (X1, Y0), (X1, Y1), []), ('w_w', (X0, Y0), (X0, Y1), []), ('w_s', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    box('win_n', (10, .03, 1.8), (0, Y1, 1.7), mat('RH_Win', 0xd8e8f0, 0, .05, emit=0xf0f8ff, emit_s=1.8), rt)
    box('dado', (12, .05, 1.0), (0, Y0 + .1, .5), mat('RH_Dado', 0x7ab8a8, 0, .6), rt)
    # parallel bars + mirror
    pb = node('pbars', rt, (-2.5, -2.4, 0))
    box('pb_base', (4.0, .9, .05), (0, 0, .025), mat('RH_Mat', 0x2a5a8a, 0, .7), pb)
    for sy in (-1, 1):
        for k in range(3): stick(f'pb_post{sy}{k}', (-1.8 + k * 1.8, sy * .35, .05), (-1.8 + k * 1.8, sy * .35, .9), .025, M_chrome(), pb, 8)
        stick(f'pb_rail{sy}', (-1.95, sy * .35, .9), (1.95, sy * .35, .9), .025, M_chrome(), pb, 8)
    box('mirror', (2.0, .03, 1.6), (-2.5, Y0 + .14, 1.4), mat('RH_Mirror', 0xc8d0d4, 1.0, .03), rt)
    # treatment tables with curtains
    cur = None
    for k in range(3):
        tb = node(f'tbl{k}', rt, (X1 - 1.0, -2.8 + k * 2.2, 0), (0, 0, PI / 2))
        rbox(f'tb{k}_top', (1.9, .7, .12), (0, 0, .7), mat('RH_TableTop', 0x3a7a9a, 0, .6), tb, .04)
        for sx in (-1, 1): box(f'tb{k}_leg{sx}', (.06, .6, .64), (sx * .85, 0, .32), M_satin(), tb)
        rbox(f'tb{k}_pillow', (.35, .5, .08), (-.75, 0, .8), mat('RH_Pillow', 0xf4f4f0, 0, .9), tb, .03)
        cg = node(f'cur{k}', rt, (X1 - 2.2, -2.8 + k * 2.2 + 1.1, 0))
        for j in range(8): box(f'cur{k}_{j}', (.2, .02, 2.2), (j * .17, .015 * math.sin(j * 2), 1.4), mat('RH_Curtain', 0xa8d0e8, 0, .8), cg, rot=(0, 0, .25 * (1 if j % 2 else -1)))
        stick(f'track{k}', (X1 - 2.3, -2.8 + k * 2.2 + 1.1, 2.55), (X1, -2.8 + k * 2.2 + 1.1, 2.55), .015, M_satin(), rt, 4)
        if k == 1: cur = cg
    # stair trainer
    st = node('stairs', rt, (-3.5, 2.2, 0))
    for k in range(4): box(f'st_step{k}', (.9, .3, .15 * (k + 1)), (0, -.6 + k * .3, .075 * (k + 1)), mat('RH_Step', 0x8a6a4a, 0, .5), st)
    box('st_top', (.9, 1.0, .6), (0, .9, .3), mat('RH_Step', 0x8a6a4a, 0, .5), st)
    for k in range(4): box(f'st_dn{k}', (.9, .3, .15 * (4 - k)), (0, 1.55 + k * .3, .075 * (4 - k)), mat('RH_Step', 0x8a6a4a, 0, .5), st)
    for sx in (-1, 1): stick(f'st_rail{sx}', (sx * .5, -.7, .9), (sx * .5, 2.5, .9), .02, M_chrome(), st, 6)
    # bike
    bk = node('bike', rt, (0, 2.6, 0))
    box('bk_base', (.5, 1.1, .08), (0, 0, .04), M_blackmatte(), bk)
    stick('bk_col', (0, .2, .08), (0, .1, .7), .04, mat('RH_Bike', 0xe8e8e4, .3, .4), bk, 8)
    rbox('bk_seat', (.3, .35, .08), (0, .1, .74), mat('RH_Vinyl', 0x2a2a30, 0, .6), bk, .03)
    stick('bk_handle', (0, -.2, .08), (0, -.35, 1.0), .035, mat('RH_Bike', 0xe8e8e4, .3, .4), bk, 8)
    box('bk_console', (.25, .05, .15), (0, -.38, 1.05), mat('RH_Con', 0x1a1a20, 0, .3, emit=0x40c0e8, emit_s=.8), bk, rot=(.4, 0, 0))
    crank = node('crank', bk, (0, -.05, .35))
    cyl('bk_fly', .18, .06, (-.04, 0, 0), M_satin(), crank, 20, rot=(0, PI / 2, 0))
    for sx in (-1, 1):
        stick(f'bk_arm{sx}', (sx * .1, 0, 0), (sx * .12, 0, sx * .16), .015, M_satin(), crank, 6)
        box(f'bk_ped{sx}', (.1, .06, .02), (sx * .16, 0, sx * .16), M_blackmatte(), crank)
    # treadmill
    tm = node('treadmill', rt, (2.0, 2.4, 0))
    box('tm_deck', (.75, 1.8, .2), (0, 0, .12), mat('RH_TM', 0x3a3e44, .3, .4), tm)
    belt = node('belt', tm, (0, 0, .23))
    for k in range(12): box(f'tm_slat{k}', (.6, .12, .005), (0, -.85 + k * .15, 0), mat(f'RH_Belt{k % 2}', (0x1a1a1a, 0x2a2a2a)[k % 2], 0, .7), belt)
    for sx in (-1, 1): stick(f'tm_up{sx}', (sx * .35, -.8, .2), (sx * .35, -.9, 1.2), .03, mat('RH_Bike', 0xe8e8e4, .3, .4), tm, 8)
    box('tm_con', (.7, .25, .2), (0, -.92, 1.25), mat('RH_Con', 0x1a1a20, 0, .3, emit=0x40c0e8, emit_s=.8), tm, rot=(.5, 0, 0))
    # wall bars, balls, mats
    for k in range(10): stick(f'wb{k}', (X0 + .12, -1.0, .3 + k * .22), (X0 + .12, 1.0, .3 + k * .22), .018, M_walnut(), rt, 6)
    for sy in (-1, 1): box(f'wb_side{sy}', (.06, .06, 2.4), (X0 + .12, sy * 1.0, 1.2), M_walnut(), rt)
    balls = []
    for k, (c, r) in enumerate(((0x3a8ae8, .33), (0xe85a3a, .28), (0x4ac86a, .25))):
        bg = node(f'ball{k}', rt, (-4.8 + k * .7, -1.5 + k * .2, r)); sphere(f'ball{k}_s', r, (0, 0, 0), mat(f'RH_Ball{k}', c, 0, .3, coat=.6), bg, 18, 12); balls.append((bg, r))
    for k in range(3): rbox(f'mat{k}', (1.0, 1.8, .06), (-5.0 + k * 1.05, .8, .03), mat(f'RH_Mat{k % 2}', (0x2a5a8a, 0x7ab8a8)[k % 2], 0, .7), rt, .02)
    wheelchair('wc0', rt, (3.6, -3.4, 0), .3)
    wheelchair('wc1', rt, (4.4, -3.6, 0), -.2)
    sign('rh_sign', ['KURO병원 재활치료실', 'REHABILITATION'], 3.0, .55, (0, Y0 + .1, 2.55), (40, 110, 100), (250, 250, 250), rt, rot=(0, 0, PI), fs=60, emit=.8)
    lights = node('lights', rt)
    for r in range(2):
        for c in range(3): box(f'cl{r}{c}', (1.2, .6, .03), (-3.5 + c * 3.5, -2 + r * 4, H - .03), glow('RH_CL', 0xf8fff8, 9), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(crank, 'bike', 'rotation_euler', [(0, (0, 0, 0)), (D_, (12 * PI, 0, 0))], linear=True)
    kk = []
    for c_ in range(30): kk += [(c_ * .2, (0, 0, .23)), (c_ * .2 + .199, (0, -.15, .23))]
    clip(belt, 'treadmill', 'location', kk, linear=True)
    x, y, z = cur.location
    clip(cur, 'curtain', 'location', [(0, (x, y, z)), (.6, (x, y, z)), (2.4, (x + 1.1, y, z)), (D_, (x + 1.1, y, z))])
    clip(cur, 'curtain', 'scale', [(0, (1, 1, 1)), (.6, (1, 1, 1)), (2.4, (.35, 1, 1)), (D_, (.35, 1, 1))])
    bg, r = balls[0]; x, y, z = bg.location
    clip(bg, 'ball', 'location', [(0, (x, y, z)), (.5, (x, y, z)), (3.5, (x + 2.2, y + .3, z)), (D_, (x + 2.2, y + .3, z))])
    clip(bg, 'ball', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (3.5, (0, 2.2 / r, 0)), (D_, (0, 2.2 / r, 0))])
    return rt

def lake_fn(im, d):
    W, H_ = im.size; rr = random.Random(219); d.rectangle([0, 0, W, H_], fill=(60, 100, 110))
    for k in range(900):
        x = rr.randint(0, W); y = rr.randint(0, H_); w = rr.randint(10, 40)
        d.line([(x, y), (x + w, y)], fill=rr.choice([(80, 124, 134), (50, 88, 98), (100, 140, 150)]), width=2)

def swan_boat(name, parent, loc, rz):
    g = node(name, parent, loc, (0, 0, rz))
    wm = mat('SL_Swan', 0xf8f8f4, 0, .35, coat=.6)
    rbox(f'{name}_hull', (1.5, 2.3, .55), (0, 0, .25), wm, g, .25)
    rbox(f'{name}_rim', (1.4, 1.6, .08), (0, .2, .55), mat('SL_Rim', 0xe85a8a, 0, .5), g, .04)
    rbox(f'{name}_seat', (1.0, .4, .3), (0, .4, .55), mat('SL_Seat', 0x2a6ad8, 0, .5), g, .05)
    stick(f'{name}_neck', (0, -.8, .5), (0, -1.05, 1.55), .12, wm, g, 12)
    sphere(f'{name}_head', .2, (0, -1.15, 1.65), wm, g, 14, 10, scale=(.8, 1.3, .9))
    lathe(f'{name}_beak', [(.0, 0), (.06, 0), (.0, .2)], (0, -1.35, 1.62), mat('SL_Beak', 0xf08a10, 0, .4), g, 10).rotation_euler = (PI / 2, 0, 0)
    for sx in (-1, 1):
        sphere(f'{name}_eye{sx}', .025, (sx * .12, -1.25, 1.7), M_blackgloss(), g, 8, 6)
        rbox(f'{name}_wing{sx}', (.15, 1.4, .6), (sx * .72, .3, .6), wm, g, .07, rot=(-.3, 0, 0))
    stick(f'{name}_wheel', (0, .8, .55), (0, .7, .85), .02, M_satin(), g, 6)
    torus(f'{name}_wheel_r', .14, .015, (0, .7, .9), M_blackmatte(), g, 16, 4, rot=(.5, 0, 0))
    return g

def swan_lake(rt):
    rr = random.Random(2191)
    water = node('water', rt)
    plane_uv('lake', 60, 44, (0, 6, 0), mat('SL_Lake', 0xffffff, .2, .08, tex=_tex('sl_lake.jpg', (512, 512), lake_fn), coat=1), water, rot=(-PI / 2, 0, 0))
    uv_box(box('shore', (60, 14, .6), (0, -15, -.1), mat('SL_Ground', 0xffffff, 0, .9, tex='concrete_col.jpg'), rt), 4.0)
    box('far_shore', (80, 6, 1.2), (0, 30, .2), mat('SL_Grass', 0x3a6a2a, 0, .9), rt)
    for k in range(30): sphere(f'far_tree{k}', rr.uniform(1.5, 3), (-40 + k * 2.8, 31 + rr.uniform(-1, 1), 2.5 + rr.uniform(0, 1.5)), mat('SL_Tree', 0x2a5a2a, 0, .8), rt, 10, 8)
    # dock
    dk = node('dock', rt, (0, -8, 0))
    for k in range(30): box(f'plank{k}', (.28, 10, .06), (-4.2 + k * .29, 3.0, .35), M_walnut(), dk)
    for k in range(4): box(f'pier{k}', (2.0, 6.0, .06), (-4.5 + k * 3.0, 11, .35), M_walnut(), dk)
    for x in (-4.3, 4.3):
        for y in range(9): stick(f'pile{x}{y}', (x, -1.8 + y * 1.2, -1.0), (x, -1.8 + y * 1.2, .45), .1, mat('SL_Pile', 0x4a3a2a, 0, .8), dk, 8)
    for y in range(12): stick(f'rail_p{y}', (-4.3, -1.8 + y * .9, .38), (-4.3, -1.8 + y * .9, 1.4), .03, M_walnut(), dk, 6)
    stick('rail_t', (-4.3, -1.8, 1.4), (-4.3, 8.1, 1.4), .04, M_walnut(), dk, 6)
    boats = []
    for k in range(6):
        b = swan_boat(f'swan{k}', rt, (-3.0 + (k % 3) * 3.0, 3.0 if k < 3 else 7.8, 0), PI + rr.uniform(-.15, .15))
        boats.append(b)
    # booth
    bo = node('booth', rt, (5.5, -10, 0))
    rbox('bo_body', (2.4, 2.0, 2.6), (0, 0, 1.3), mat('SL_Booth', 0xf4e8d0, 0, .6), bo, .05)
    lathe('bo_roof', [(1.9, 0), (.1, 1.0)], (0, 0, 2.6), mat('SL_Roof', 0xd84a3a, 0, .5), bo, 4).rotation_euler = (0, 0, PI / 4)
    box('bo_win', (1.4, .04, .8), (0, -1.02, 1.5), mat('SL_BWin', 0x2a2a22, 0, .05, emit=0xfff0d0, emit_s=1.2), bo)
    sign('bo_price', ['KURO 오리배', '2인 30분 15,000', '4인 30분 20,000'], 1.6, .9, (0, -1.03, 2.25) if False else (-1.22, 0, 1.6), (250, 250, 240), (30, 60, 140), bo, rot=(0, 0, -PI / 2), fs=60, emit=.6, res=(600, 340))
    sign('bo_title', ['오리배 매표소'], 1.8, .35, (0, -1.03, 2.35), (220, 60, 50), (255, 255, 255), bo, fs=90, emit=1.2)
    jr = node('jackets', rt, (2.5, -11.5, 0))
    for sx in (-1, 1): stick(f'jr_post{sx}', (sx * .8, 0, 0), (sx * .8, 0, 1.6), .03, M_satin(), jr, 6)
    stick('jr_bar', (-.8, 0, 1.55), (.8, 0, 1.55), .02, M_satin(), jr, 6)
    for k in range(6): rbox(f'jacket{k}', (.24, .1, .45), (-.6 + k * .24, 0, 1.25), mat('SL_Jacket', 0xf06a10, 0, .6), jr, .04)
    for k in range(3):
        bn = node(f'bench{k}', rt, (-8 + k * 3.5, -12, 0), (0, 0, PI))
        for j in range(4): box(f'bn{k}_s{j}', (1.6, .1, .04), (0, -.18 + j * .12, .45), M_walnut(), bn)
        for j in range(3): box(f'bn{k}_b{j}', (1.6, .04, .1), (0, .25, .6 + j * .13), M_walnut(), bn, rot=(.15, 0, 0))
        for sx in (-1, 1): box(f'bn{k}_l{sx}', (.06, .5, .45), (sx * .7, 0, .22), M_blackmatte(), bn)
    wills = []
    for k, (x, y) in enumerate(((-9, -8.5), (9.5, -7))):
        tr = node(f'willow{k}', rt, (x, y, 0))
        stick(f'wl{k}_trunk', (0, 0, 0), (.3, .2, 3.5), .25, mat('SL_Bark', 0x4a3a2a, 0, .9), tr, 10)
        br = node(f'wl{k}_br', tr, (.3, .2, 3.6))
        for j in range(36):
            a = j * 2 * PI / 36; r = rr.uniform(.8, 2.0)
            stick(f'wl{k}_b{j}', (0, 0, .3), (r * math.cos(a), r * math.sin(a), -rr.uniform(1.8, 3.0)), .05, mat('SL_Willow', 0x7aa84a, 0, .8), br, 4)
        sphere(f'wl{k}_crown', 1.4, (0, 0, .4), mat('SL_Willow', 0x7aa84a, 0, .8), br, 12, 8, scale=(1, 1, .5))
        wills.append(br)
    lights = node('lights', rt)
    for k in range(4):
        x = -10 + k * 6.5
        stick(f'lp{k}', (x, -9.5, 0), (x, -9.5, 3.6), .06, mat('SL_Lamp', 0x2a2e34, .6, .4), rt, 8)
        sphere(f'lp{k}_g', .2, (x, -9.5, 3.75), glow('SL_LampG', 0xffe0b0, 26), lights, 10, 8)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, b in enumerate(boats):
        x, y, z = b.location; rz = b.rotation_euler.z
        if i == 4:
            clip(b, 'boats', 'location', [(0, (x, y, 0)), (.8, (x, y, 0)), (5.5, (x + 2.0, y + 6.0, 0)), (D_, (x + 2.0, y + 6.0, 0))])
            clip(b, 'boats', 'rotation_euler', [(0, (0, 0, rz)), (2.0, (0, 0, rz + .3)), (D_, (0, 0, rz + .3))])
        else:
            clip(b, 'boats', 'location', [(t / 10, (x, y, .04 * math.sin(t / 10 * 1.7 + i))) for t in range(61)])
            clip(b, 'boats', 'rotation_euler', [(t / 10, (.03 * math.sin(t / 10 * 1.3 + i), .02 * math.sin(t / 10 * 1.9 + i), rz)) for t in range(61)])
    clip(water, 'water', 'location', [(0, (0, 0, 0)), (D_, (.6, .3, 0))], linear=True)
    for i, br in enumerate(wills): clip(br, 'willow', 'rotation_euler', [(t / 10, (.05 * math.sin(t / 10 * 1.1 + i), .04 * math.sin(t / 10 * 1.5 + i), 0)) for t in range(61)])
    return rt

for f in (rehab_gym, swan_lake): f.keep_origin = True
ASSETS = {'ka_set_rehab_gym': rehab_gym, 'ka_set_swan_lake': swan_lake}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
