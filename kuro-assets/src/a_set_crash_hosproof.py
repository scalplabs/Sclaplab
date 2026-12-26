"""Sets: a night-time car crash scene at a junction and a hospital rooftop garden.
ka_set_crash_scene: KURO사거리 교통사고 현장 (30 x 30 m): two cars locked at an angle with crumpled fronts and open
  doors, scattered glass and bumper debris, skid marks, a police car and an ambulance with light bars, traffic
  cones and flares, a stretcher, a traffic light and road markings.  Clips: 'illuminate', 'lights' (the light bars
  flash red and blue), 'smoke' (steam rises from the bonnet), 'hazard' (the wrecked car's hazard lights blink).
ka_set_hospital_roof: KURO대학병원 옥상정원 (20 x 14 m): a rooftop with a timber deck garden, planters and benches,
  a tall safety railing, water tanks and air-handling units, white sheets drying on lines, a lift overrun with a door,
  a helipad marking on the far side and the city around.  Clips: 'illuminate', 'sheets' (the sheets billow),
  'fans' (the AHU fans spin), 'door' (the rooftop door opens).
All names fictional.  run: python3 a_set_crash_hosproof.py [name ...]"""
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

def wreck(name, parent, loc, rz, col, crush=True):
    g = node(name, parent, loc, (0, 0, rz))
    body = mat(f'CR_Body_{name}', col, .5, .25, coat=1)
    rbox(f'{name}_rear', (2.6, 1.8, .75), (-.8, 0, .6), body, g, .18)
    rbox(f'{name}_front', (1.4, 1.8, .6), (1.2, 0, .55), body, g, .15, rot=(0, .12 if crush else 0, .08 if crush else 0))
    rbox(f'{name}_cab', (2.2, 1.6, .55), (-.5, 0, 1.2), mat('CR_Glass', 0x10161e, .3, .05, coat=1), g, .15)
    box(f'{name}_bonnet', (1.2, 1.7, .05), (1.25, .05, .95), body, g, rot=(.1, -.35 if crush else 0, .1))
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'{name}_w{sx}{sy}', .33, .22, (sx * 1.35 - .1, sy * .82, .33), M_blackmatte(), g, 16, rot=(PI / 2, 0, 0))
    door = node(f'{name}_door', g, (.1, -.9, .3))
    box(f'{name}_door_p', (1.0, .06, .85), (-.5, 0, .45), body, door)
    door.rotation_euler = (0, 0, -.7)
    haz = node(f'{name}_hazard', g)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'{name}_hz{sx}{sy}', (.04, .2, .1), (sx * 2.1 - (0.2 if sx > 0 else 0), sy * .7, .75), glow('CR_Haz', 0xffa020, 25), haz)
    return g, haz

def crash_scene(rt):
    rr = random.Random(204)
    uv_box(box('road', (30, 30, .04), (0, 0, -.02), mat('CR_Road', 0xffffff, 0, .6, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg', coat=.3), rt), 4.0)
    white = mat('CR_White', 0xf0f0ec, 0, .6); yel = mat('CR_Yellow', 0xf0c020, 0, .6)
    for k in range(10):
        box(f'zebra_n{k}', (.5, 3.2, .004), (-4.5 + k * 1.0, 8.5, .002), white, rt)
        box(f'zebra_w{k}', (3.2, .5, .004), (-8.5, -4.5 + k * 1.0, .002), white, rt)
    for sx in (-1, 1): box(f'cl_ns{sx}', (.12, 10, .004), (0, sx * 15 - sx * 5, .002), yel, rt)
    for sy in (-1, 1): box(f'cl_ew{sy}', (10, .12, .004), (sy * 15 - sy * 5, 0, .002), yel, rt)
    for q, (x, y) in enumerate(((-14, -14), (14, -14), (-14, 14), (14, 14))):
        uv_box(box(f'corner{q}', (8, 8, .2), (x, y, .08), mat('CR_Walk', 0xffffff, 0, .8, tex='concrete_col.jpg'), rt), 2.0)
    # crash
    c1, h1 = wreck('car_a', rt, (-1.0, -.6, 0), .35, 0xf0f0ee)
    c2, h2 = wreck('car_b', rt, (1.8, 1.6, 0), 2.2, 0x2a3a5a)
    for k in range(4): box(f'skid{k}', (rr.uniform(4, 7), .22, .003), (-6 + rr.uniform(-1, 1), -1.6 + (k % 2) * 1.5, .003), mat('CR_Skid', 0x0a0a0a, 0, .9, alpha=.7), rt, rot=(0, 0, .3 + rr.uniform(-.05, .05)))
    for k in range(90):
        box(f'glass{k}', (.03, .03, .01), (rr.uniform(-1.5, 3), rr.uniform(-1, 2.5), .006), mat('CR_Shard', 0xd8eef8, .2, .05, alpha=.6, coat=1), rt, rot=(0, 0, rr.uniform(0, PI)))
    for k in range(6): box(f'debris{k}', (rr.uniform(.2, .6), rr.uniform(.08, .2), .05), (rr.uniform(-1, 3), rr.uniform(-1.5, 3), .03), mat(f'CR_Deb{k % 2}', (0x2a2a2a, 0xf0f0ee)[k % 2], .3, .5), rt, rot=(0, 0, rr.uniform(0, PI)))
    rbox('bumper', (1.6, .2, .25), (.6, -2.2, .12), mat('CR_Body_car_a', 0xf0f0ee, .5, .25, coat=1), rt, .05, rot=(0, 0, .8))
    smoke = node('smoke', rt, (.3, .1, 1.1))
    for k in range(6): sphere(f'smoke{k}', .15 + k * .06, (rr.uniform(-.15, .15), rr.uniform(-.15, .15), k * .25), mat('CR_Smoke', 0xd8d8d8, 0, .9, alpha=.05), smoke, 10, 8)
    # police + ambulance
    pc = node('police', rt, (-7, 4.5, 0), (0, 0, -.5))
    rbox('pc_body', (4.6, 1.85, .75), (0, 0, .58), mat('CR_PoliceW', 0xf4f4f2, .4, .3, coat=1), pc, .18)
    box('pc_stripe', (4.62, 1.87, .18), (0, 0, .6), mat('CR_PoliceB', 0x1a3a8a, .3, .3), pc)
    rbox('pc_cab', (2.3, 1.65, .55), (-.2, 0, 1.2), mat('CR_Glass', 0x10161e, .3, .05, coat=1), pc, .15)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'pc_w{sx}{sy}', .33, .22, (sx * 1.4, sy * .85, .33), M_blackmatte(), pc, 16, rot=(PI / 2, 0, 0))
    sign('pc_txt', ['POLICE 경찰'], 1.6, .2, (0, -.94, .62), (26, 58, 138), (255, 255, 255), pc, res=(640, 80), emit=0)
    box('pc_bar', (1.2, .3, .12), (-.2, 0, 1.53), M_blackmatte(), pc)
    red_l = node('red_l', pc, (-.5, 0, 1.6)); box('red_l_g', (.5, .28, .1), (0, 0, 0), glow('CR_Red', 0xff1a1a, 60), red_l)
    blu_l = node('blu_l', pc, (.1, 0, 1.6)); box('blu_l_g', (.5, .28, .1), (0, 0, 0), glow('CR_Blue', 0x1a4aff, 60), blu_l)
    am = node('ambulance', rt, (6, -6, 0), (0, 0, 2.6))
    rbox('am_box', (3.6, 2.1, 2.2), (-.8, 0, 1.4), mat('CR_AmbW', 0xf4f4f2, .2, .3, coat=.6), am, .1)
    rbox('am_cab', (1.6, 2.0, 1.5), (1.6, 0, 1.05), mat('CR_AmbW', 0xf4f4f2, .2, .3, coat=.6), am, .12)
    box('am_ws', (.05, 1.8, .6), (2.42, 0, 1.4), mat('CR_Glass', 0x10161e, .3, .05, coat=1), am)
    for sy in (-1, 1):
        box(f'am_stripe{sy}', (5.2, .02, .3), (0, sy * 1.06, 1.0), mat('CR_AmbR', 0xd82a1a, 0, .5), am)
        sign(f'am_txt{sy}', ['119 구급'], 1.6, .4, (-.8, sy * 1.07, 1.8), (244, 244, 242), (216, 42, 26), am, res=(640, 160), emit=0, rot=(0, 0, 0 if sy < 0 else PI))
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'am_w{sx}{sy}', .38, .25, (sx * 1.6, sy * .95, .38), M_blackmatte(), am, 16, rot=(PI / 2, 0, 0))
    am_r = node('am_red', am, (1.0, 0, 2.55)); box('am_red_g', (.4, 1.6, .1), (0, 0, 0), glow('CR_Red', 0xff1a1a, 60), am_r)
    am_b = node('am_blue', am, (-2.5, 0, 2.55)); box('am_blue_g', (.3, 1.6, .1), (0, 0, 0), glow('CR_Blue', 0x1a4aff, 60), am_b)
    st = node('stretcher', rt, (3.5, -3.5, 0), (0, 0, 1.0))
    rbox('st_bed', (1.9, .6, .08), (0, 0, .75), mat('CR_StBed', 0xf0a020, 0, .5), st, .03)
    rbox('st_pad', (1.8, .55, .08), (0, 0, .82), mat('CR_StPad', 0xf4f4f2, 0, .7), st, .03)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'st_l{sx}{sy}', (sx * .8, sy * .25, .1), (sx * .8, sy * .25, .72), .02, M_satin(), st, 6); cyl(f'st_wh{sx}{sy}', .06, .04, (sx * .8, sy * .25, .06), M_blackmatte(), st, 10, rot=(PI / 2, 0, 0))
    for k in range(10):
        a = k * 2 * PI / 10; cyl(f'cone{k}', .14, .55, (.5 + 5.5 * math.cos(a), .4 + 5.0 * math.sin(a), 0), mat('CR_Cone', 0xf05a14, 0, .5), rt, 14, r2=.03)
    flares = node('flares', rt)
    for k in range(3): sphere(f'flare{k}', .06, (-4 + k * 1.5, -4.5, .06), glow('CR_Flare', 0xff3a1a, 80), flares, 8, 6)
    stick('tl_pole', (-10, -10, .18), (-10, -10, 5.5), .08, mat('CR_Pole', 0x5a5e62, .5, .4), rt, 8)
    stick('tl_arm', (-10, -10, 5.5), (-5, -10, 5.5), .06, mat('CR_Pole', 0x5a5e62, .5, .4), rt, 8)
    box('tl_box', (1.0, .3, .35), (-5.5, -10, 5.3), M_blackmatte(), rt)
    for j, c in enumerate((0xff2a1a, 0xffb020, 0x2aff6a)): cyl(f'tl_l{j}', .11, .02, (-5.82 + j * .32, -10.16, 5.3), glow(f'CR_TL{j}', c, 20 if j == 1 else 2), rt, 16, rot=(PI / 2, 0, 0))
    lights = node('lights', rt)
    for q, (x, y) in enumerate(((-12, -9), (12, 9), (-9, 12), (9, -12))):
        stick(f'sl{q}', (x, y, .18), (x, y, 8), .08, mat('CR_Pole', 0x5a5e62, .5, .4), rt, 8)
        box(f'sl{q}_g', (.6, .3, .1), (x * .9, y * .9, 8), glow('CR_Street', 0xffd8a0, 40), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    on1, on2 = [], []
    for i in range(17):
        t = i * .25; a = i % 2 == 0
        on1.append((t, (1, 1, 1) if a else OFF)); on2.append((t, OFF if a else (1, 1, 1)))
    for n_ in (red_l, am_r): clip(n_, 'lights', 'scale', on1)
    for n_ in (blu_l, am_b): clip(n_, 'lights', 'scale', on2)
    clip(smoke, 'smoke', 'location', [(0, (.3, .1, 1.1)), (D_, (.4, .3, 1.6))], linear=True)
    clip(smoke, 'smoke', 'scale', [(0, (1, 1, 1)), (D_, (1.4, 1.4, 1.4))], linear=True)
    hz = []
    for i in range(9): t = i * .5; hz += [(t, (1, 1, 1)), (t + .25, OFF)]
    for h in (h1,): clip(h, 'hazard', 'scale', [k for k in hz if k[0] <= D_])
    return rt

def hospital_roof(rt):
    rr = random.Random(2042)
    conc = mat('HR_Conc', 0xffffff, 0, .9, tex='concrete_col.jpg', ntex='concrete_nrm.jpg')
    uv_box(box('roof', (20, 14, .3), (0, 0, -.15), mat('HR_Roof', 0xffffff, 0, .85, tex=_tex('hr_roof.jpg', (512, 512), tile_tex((150, 160, 150), (120, 128, 120), 4))), rt), 2.0)
    uv_box(box('building', (20, 14, 40), (0, 0, -20.3), mat('HR_Bldg', 0xffffff, 0, .7, tex='stucco_white_col.jpg'), rt), 4.0)
    for sx in (-1, 1): uv_box(box(f'parapet_x{sx}', (.3, 14, 1.0), (sx * 10, 0, .5), conc, rt), 1.0)
    for sy in (-1, 1): uv_box(box(f'parapet_y{sy}', (20, .3, 1.0), (0, sy * 7, .5), conc, rt), 1.0)
    for sy in (-1, 1):
        for k in range(41): stick(f'fence_y{sy}{k}', (-10 + k * .5, sy * 6.85, 1.0), (-10 + k * .5, sy * 6.85, 2.6), .012, mat('HR_Fence', 0x3a6a4a, .3, .5), rt, 4)
        stick(f'fence_top{sy}', (-10, sy * 6.85, 2.6), (10, sy * 6.85, 2.6), .025, mat('HR_Fence', 0x3a6a4a, .3, .5), rt, 6)
    for sx in (-1, 1):
        for k in range(29): stick(f'fence_x{sx}{k}', (sx * 9.85, -7 + k * .5, 1.0), (sx * 9.85, -7 + k * .5, 2.6), .012, mat('HR_Fence', 0x3a6a4a, .3, .5), rt, 4)
        stick(f'fence_xt{sx}', (sx * 9.85, -7, 2.6), (sx * 9.85, 7, 2.6), .025, mat('HR_Fence', 0x3a6a4a, .3, .5), rt, 6)
    # garden deck
    uv_box(box('deck', (7, 5, .12), (-5, -2.5, .06), mat('HR_Deck', 0xffffff, 0, .7, tex='wood_pine_col.jpg'), rt), 1.0)
    for q, (x, y) in enumerate(((-8, -4.5), (-2, -4.5), (-8, -.5), (-2, -.5))):
        box(f'planter{q}', (1.4, .6, .5), (x, y, .37), M_walnut(), rt)
        for k in range(6): sphere(f'pl{q}_{k}', rr.uniform(.18, .3), (x + rr.uniform(-.5, .5), y + rr.uniform(-.15, .15), .75 + rr.uniform(0, .15)), mat(f'HR_Plant{k % 3}', (0x3a7a3a, 0x5a9a4a, 0xe87a9a)[k % 3], 0, .8), rt, 8, 6)
    for q, x in enumerate((-6.5, -3.5)):
        g = node(f'bench{q}', rt, (x, -2.5, .12))
        for k in range(4): box(f'bn{q}_s{k}', (1.6, .09, .04), (0, -.15 + k * .1, .45), M_walnut(), g)
        for k in range(2): box(f'bn{q}_b{k}', (1.6, .04, .09), (0, .23, .6 + k * .14), M_walnut(), g)
        for sx in (-1, 1): box(f'bn{q}_leg{sx}', (.05, .45, .45), (sx * .7, 0, .225), M_blackmatte(), g)
    # tanks + AHU
    for k in range(2): cyl(f'tank{k}', 1.0, 2.6, (5 + k * 2.4, 4.8, 0), mat('HR_Tank', 0x6a9ac0, .2, .5), rt, 24)
    fans = []
    for k in range(2):
        x = 3 + k * 3.2
        box(f'ahu{k}', (2.6, 1.6, 1.4), (x, 1.5, .7), mat('HR_AHU', 0xc8ccd0, .4, .4), rt)
        cyl(f'ahu{k}_ring', .55, .1, (x, 1.5, 1.4), M_satin(), rt, 24)
        fg = node(f'ahu{k}_fan', rt, (x, 1.5, 1.45))
        for b in range(4): box(f'ahu{k}_bl{b}', (1.0, .12, .02), (0, 0, 0), M_blackmatte(), fg, rot=(.3, 0, b * PI / 4))
        fans.append(fg)
    # lift overrun
    uv_box(box('overrun', (3.0, 3.0, 3.2), (-7.5, 4.5, 1.6), conc, rt), 1.0)
    door = node('door', rt, (-8.4, 2.97, 0))
    box('door_p', (1.0, .06, 2.1), (.5, 0, 1.05), mat('HR_Door', 0x8a9aa8, .5, .4), door)
    stick('door_handle', (.85, -.05, 1.0), (.85, -.05, 1.15), .015, M_satin(), door, 6)
    box('door_dark', (1.0, .02, 2.1), (-7.9, 3.01, 1.05), mat('HR_Dark', 0x10141a, 0, .9), rt)
    sign('exit_sign', ['비상구'], .5, .18, (-7.9, 2.97, 2.35), (20, 140, 60), (255, 255, 255), rt, res=(250, 90), emit=2)
    # sheets on lines
    for r_ in range(2):
        y = -5.6 + r_ * 1.2
        for sx in (-1, 1): stick(f'sh_post{r_}{sx}', (sx * 1.8 + 5, y, 0), (sx * 1.8 + 5, y, 2.0), .03, M_satin(), rt, 6)
        stick(f'sh_line{r_}', (3.2, y, 1.95), (6.8, y, 1.95), .004, M_satin(), rt, 3)
    sheets = []
    for k in range(6):
        sg = node(f'sheet{k}', rt, (3.6 + (k % 3) * 1.2, -5.6 + (k // 3) * 1.2, 1.95))
        plane_uv(f'sheet{k}_p', 1.1, 1.4, (0, 0, 0), mat('HR_Sheet', 0xf8f8f6, 0, .8, double=True), sg, top=True)
        sheets.append(sg)
    # helipad marking
    torus('hpad_ring', 2.2, .1, (5.5, -1.8, .002), mat('HR_Yellow', 0xf0c020, 0, .6), rt, 48, 4) if False else cyl('hpad', 2.3, .004, (6.5, -2.0, .002), mat('HR_HPad', 0x3a3e42, 0, .8), rt, 48)
    torus('hpad_ring', 2.1, .06, (6.5, -2.0, .006), mat('HR_Yellow', 0xf0c020, 0, .6), rt, 48, 4, rot=(0, 0, 0))
    sign('hpad_h', ['H'], 1.4, 1.4, (6.5, -2.0, .008), (58, 62, 66), (255, 255, 255), rt, res=(300, 300), emit=0, rot=(-PI / 2, 0, 0))
    # city around
    for k in range(40):
        a = rr.uniform(0, 2 * PI); r = rr.uniform(40, 120); h = rr.uniform(10, 60)
        box(f'city{k}', (rr.uniform(8, 20), rr.uniform(8, 20), h), (r * math.cos(a), r * math.sin(a), -40 + h / 2), mat(f'HR_City{k % 3}', (0x8a9098, 0xa8acb0, 0x6a7078)[k % 3], .2, .5), rt)
    lights = node('lights', rt)
    for q, (x, y) in enumerate(((-9, -6.5), (9, -6.5), (-9, 6.5), (9, 6.5))): sphere(f'rl{q}', .15, (x, y, 2.8), glow('HR_Lamp', 0xffe8c8, 25), lights, 8, 6)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, sg in enumerate(sheets): clip(sg, 'sheets', 'rotation_euler', [(i / 10, (.35 + .25 * math.sin(i / 10 * 2.4 + k * .7), 0, 0)) for i in range(61)])
    for fg in fans: clip(fg, 'fans', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, D_ * 6))], linear=True)
    clip(door, 'door', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (2.2, (0, 0, -1.5)), (D_, (0, 0, -1.5))])
    return rt

for f in (crash_scene, hospital_roof): f.keep_origin = True
ASSETS = {'ka_set_crash_scene': crash_scene, 'ka_set_hospital_roof': hospital_roof}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
