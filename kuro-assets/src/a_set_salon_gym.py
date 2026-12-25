"""Walk-in sets: hair salon and neighbourhood gym.
ka_set_salon: hair salon (about 8 x 5 m): three styling stations with big lit mirrors, hydraulic barber chairs, trolleys with
  scissors, combs, dryer and bottles; a shampoo bay with two basins and reclining chairs; a reception desk; a waiting sofa with
  magazines; a product shelf; striped pole sign by the window.  Clips: 'spin' (chairs turn), 'illuminate' (mirror lights on).
ka_set_gym: gym floor (about 12 x 8 m): two treadmills with screens, a bench press with plates, a squat rack, a dumbbell rack,
  a cable machine, rubber floor, mirror wall, kettlebells, yoga mats, water dispenser, motivational sign.  Clips: 'run' (treadmill
  belts move), 'illuminate'.
All names fictional (KURO).  run: python3 a_set_salon_gym.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_set_aptunit import wall, window_wall, plant
from a_props_hd19 import M_steel

PI = math.pi
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def M_mirror(): return mat('SG_Mirror', 0xe8eef2, 1, .02)
def glow(name, col, s=8): return mat(name, col, 0, .2, emit=col, emit_s=s)
def sign_tex(text, bg, fg, size=(900, 200), fs=100, font=FK):
    return lambda im, d: (d.rectangle([0, 0, size[0], size[1]], fill=bg), d.text((size[0] / 2, size[1] / 2), text, font=ImageFont.truetype(font, fs), fill=fg, anchor='mm'))

def pole_tex(im, d):
    d.rectangle([0, 0, 256, 512], fill=(250, 250, 250))
    for i, y in enumerate(range(-300, 900, 80)):
        c = [(220, 40, 40), (40, 70, 200)][i % 2]
        if i % 3 != 2: d.polygon([(0, y), (256, y - 160), (256, y - 120), (0, y + 40)], fill=c)

# ================================================================ salon
def barber_chair(name, parent, loc, rz):
    base = node(name, parent, loc, (0, 0, rz))
    lathe(f'{name}_foot', [(0, 0), (.3, 0), (.3, .03), (.06, .06), (0, .06)], (0, 0, 0), M_chrome(), base, 32)
    cyl(f'{name}_post', .05, .35, (0, 0, .05), M_chrome(), base, 16)
    top = node(f'{name}_top', base, (0, 0, .4))
    cm = mat('SG_Leather', 0x1a1a1c, 0, .35, coat=.4)
    rbox(f'{name}_seat', (.52, .5, .12), (0, 0, .08), cm, top, .04, 3)
    rbox(f'{name}_back', (.5, .1, .62), (0, .25, .42), cm, top, .04, 3, rot=(-.12, 0, 0))
    rbox(f'{name}_head', (.24, .08, .14), (0, .32, .82), cm, top, .03, 2)
    for s in (-1, 1):
        rbox(f'{name}_arm{s}', (.08, .42, .06), (s * .3, 0, .26), cm, top, .025, 2)
        stick(f'{name}_armpost{s}', (s * .3, -.1, .14), (s * .3, -.1, .23), .012, M_chrome(), top, 8)
    rbox(f'{name}_footrest', (.36, .14, .02), (0, -.36, -.18), M_chrome(), top, .005)
    stick(f'{name}_frbar', (0, -.25, .02), (0, -.33, -.17), .015, M_chrome(), top, 8)
    return top

def salon(rt):
    X0, X1, Y0, Y1, H = -4, 4, -2.5, 2.5, 2.8
    box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('SG_Tile', 0xffffff, 0, .25, tex='tile_white_col.jpg', coat=.5), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('SG_Ceil', 0xf4f2ee, 0, .9), rt)
    wm = mat('SG_Wall', 0xeae4da, 0, .8)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=mat('SG_WallWood', 0xffffff, 0, .5, tex='wood_walnut_col.jpg'))
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm)
    box('w_front_low', (X1 - X0, .12, .5), (0, Y0, .25), wm, rt)
    window_wall(rt, X0 + .06, X1 - .06, Y0, .52, H - .1, 5, 'win')
    plane_uv('outside', 12, 4, (0, Y0 - 3, 1.8), mat('SG_Out', 0xffffff, 0, 1, tex='concrete_col.jpg', emit_tex=True, emit=0xffffff, emit_s=.8), rt, rot=(0, 0, PI))
    # stations on back wall
    lights = node('mirror_lights', rt); tops = []
    for k in range(3):
        x = -2.2 + k * 1.6
        rbox(f'st_counter{k}', (1.3, .45, .06), (x, Y1 - .3, .85), mat('SG_Marble', 0xf4f2ee, 0, .2, coat=.6), rt, .01)
        rbox(f'st_cab{k}', (1.25, .4, .8), (x, Y1 - .28, .42), mat('SG_Cab', 0x2a2a2c, 0, .4), rt, .01)
        plane_uv(f'st_mirror{k}', 1.1, 1.3, (x, Y1 - .075, 1.65), M_mirror(), rt)
        for s in (-1, 1): box(f'st_led{k}{s}', (.04, .02, 1.3), (x + s * .6, Y1 - .08, 1.65), glow(f'SG_LED', 0xfff4e0, 6), lights)
        box(f'st_ledtop{k}', (1.24, .02, .04), (x, Y1 - .08, 2.32), glow('SG_LED', 0xfff4e0, 6), lights)
        tops.append(barber_chair(f'chair{k}', rt, (x, Y1 - 1.15, 0), PI))
        for j, (col, h) in enumerate(((0xd82a6a, .2), (0x2a6ad8, .16), (0xf4f4f0, .24), (0x1a1a1a, .18))):
            lathe(f'st_bottle{k}{j}', [(0, 0), (.03, 0), (.032, h * .8), (.012, h), (0, h)], (x - .45 + j * .09, Y1 - .4, .88), mat(f'SG_Bot{j}', col, 0, .2, coat=.5), rt, 14)
        dry = node(f'dryer{k}', rt, (x + .35, Y1 - .35, .9), (0, 0, .5))
        cyl(f'dry_body{k}', .045, .16, (0, 0, .05), mat('SG_Dryer', 0x1a1a1c, .2, .35), dry, 16, rot=(PI / 2, 0, 0))
        cyl(f'dry_handle{k}', .02, .12, (0, -.05, 0), mat('SG_Dryer', 0x1a1a1c, .2, .35), dry, 12)
        rbox(f'scissors{k}', (.03, .15, .006), (x + .1, Y1 - .25, .885), M_chrome(), rt, .002, rot=(0, 0, .4))
        rbox(f'comb{k}', (.03, .18, .004), (x + .18, Y1 - .25, .885), M_blackmatte(), rt, .002, rot=(0, 0, .3))
        tr = node(f'trolley{k}', rt, (x + .75, Y1 - .9, 0))
        for z in (.1, .45, .8): rbox(f'tr_shelf{k}{z}', (.34, .3, .02), (0, 0, z), M_blackgloss(), tr, .01)
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'tr_leg{k}{sx}{sy}', (sx * .15, sy * .13, .05), (sx * .15, sy * .13, .81), .008, M_chrome(), tr, 6)
    # shampoo bay on the left
    for k in range(2):
        y = -.4 + k * 1.2
        rbox(f'sh_cab{k}', (.45, .7, .8), (X0 + .3, y, .4), mat('SG_Cab', 0x2a2a2c, 0, .4), rt, .01)
        lathe(f'sh_basin{k}', [(0, 0), (.24, 0), (.28, .14), (.29, .16), (0, .16)], (X0 + .38, y, .82), mat('SG_Porc', 0x1a1a1c, 0, .1, coat=.8), rt, 32, close_top=False)
        stick(f'sh_tap{k}', (X0 + .12, y, .98), (X0 + .2, y, 1.02), .012, M_chrome(), rt, 8)
        g = node(f'sh_chair{k}', rt, (X0 + 1.05, y, 0))
        cm = mat('SG_Leather', 0x1a1a1c, 0, .35, coat=.4)
        rbox(f'sh_seat{k}', (.55, .55, .14), (0, 0, .5), cm, g, .04, 3)
        rbox(f'sh_back{k}', (.6, .55, .1), (-.4, 0, .72), cm, g, .04, 3, rot=(0, -1.0, 0))
        rbox(f'sh_leg{k}', (.4, .45, .1), (.42, 0, .32), cm, g, .04, 3, rot=(0, .5, 0))
        rbox(f'sh_base{k}', (.5, .4, .42), (0, 0, .21), M_blackgloss(), g, .02)
    # reception + waiting
    rbox('desk', (1.4, .55, 1.05), (X1 - 1.0, Y0 + 1.2, .525), mat('SG_Desk', 0xf2eee6, 0, .3), rt, .02)
    rbox('desk_top', (1.5, .6, .04), (X1 - 1.0, Y0 + 1.2, 1.07), mat('SG_WoodTop', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), rt, .01)
    rbox('desk_pos', (.3, .22, .2), (X1 - .8, Y0 + 1.25, 1.18), M_blackgloss(), rt, .01, rot=(-.3, 0, PI))
    plane_uv('desk_logo', .8, .2, (X1 - 1.0, Y0 + .92, .75), mat('SG_Logo', 0xffffff, 0, .4, tex=_tex('sg_logo.jpg', (800, 200), sign_tex('KURO HAIR', (242, 238, 230), (40, 40, 40), (800, 200), 120, FB))), rt)
    sm = mat('SG_Sofa', 0xb8a080, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.6)
    rbox('sofa_seat', (.6, 1.6, .42), (X1 - .4, .5, .21), sm, rt, .06, 3)
    rbox('sofa_back', (.18, 1.6, .45), (X1 - .12, .5, .6), sm, rt, .06, 3)
    rbox('side_table', (.4, .4, .45), (X1 - .45, 1.6, .225), mat('SG_WoodTop', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), rt, .01)
    for k in range(3): rbox(f'magazine{k}', (.22, .3, .01), (X1 - .45, 1.6, .46 + k * .012), mat(f'SG_Mag{k}', [0xd84a5a, 0x3a6ad8, 0xf0d040][k], 0, .3), rt, .002, rot=(0, 0, k * .3))
    for k in range(3):
        rbox(f'prod_shelf{k}', (.25, 1.4, .02), (X1 - .15, -1.3, .9 + k * .4), mat('SG_Glass', 0xe8f0f0, 0, .05, transm=.8, alpha=.4), rt, .004)
        for j in range(7):
            lathe(f'prod{k}{j}', [(0, 0), (.028, 0), (.03, .14), (.012, .17), (0, .17)], (X1 - .15, -1.9 + j * .2, .91 + k * .4), mat(f'SG_Prod{(j + k) % 3}', [0xf0e8d8, 0x2a2a2a, 0xd8a050][(j + k) % 3], 0, .25, coat=.5), rt, 14)
    pole = node('pole_sign', rt, (X0 + .6, Y0 - .35, 1.2))
    cyl('pole_glass', .1, .7, (0, 0, 0), mat('SG_Pole', 0xffffff, 0, .3, tex=_tex('sg_pole.jpg', (256, 512), pole_tex), emit_tex=True, emit=0xffffff, emit_s=1.5), pole, 24)
    for z in (-.04, .7): cyl(f'pole_cap{z}', .12, .04, (0, 0, z), M_chrome(), pole, 24)
    plant('plant', rt, (X0 + .4, Y1 - .4, 0), 1.0)
    D_ = 4.0
    for k, t in enumerate(tops):
        clip(t, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (2, (0, 0, PI * (1 if k % 2 else -1))), (D_, (0, 0, 2 * PI * (1 if k % 2 else -1)))])
    clip(pole, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 2 * PI))], linear=True)
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (D_, (1, 1, 1))])

# ================================================================ gym
def treadmill(name, parent, loc):
    g = node(name, parent, loc)
    rbox(f'{name}_deck', (.8, 1.9, .18), (0, 0, .12), M_blackmatte(), g, .03)
    belt = node(f'{name}_belt', g, (0, 0, .215))
    for k in range(20):
        box(f'{name}_slat{k}', (.56, .04, .008), (0, -.9 + k * .095, 0), mat('SG_Belt', 0x2a2a2c if k % 2 else 0x1e1e20, 0, .8), belt)
    for s in (-1, 1):
        rbox(f'{name}_rail{s}', (.1, 1.9, .05), (s * .34, 0, .23), mat('SG_Grey', 0x8a8e92, .5, .4), g, .01)
        tube(f'{name}_upright{s}', [(s * .32, .75, .2), (s * .34, .82, 1.0), (s * .32, .7, 1.1)], .025, mat('SG_Grey', 0x8a8e92, .5, .4), g, 10)
    rbox(f'{name}_console', (.7, .25, .3), (0, .8, 1.2), M_blackgloss(), g, .03, rot=(.5, 0, 0))
    plane_uv(f'{name}_screen', .4, .22, (0, .7, 1.26), mat('SG_TmScreen', 0xffffff, 0, .2, tex=_tex('sg_tm.jpg', (400, 220), lambda im, d: (d.rectangle([0, 0, 400, 220], fill=(10, 30, 50)), d.text((200, 70), '8.5 km/h', font=ImageFont.truetype(FB, 46), fill=(80, 220, 255), anchor='mm'), d.text((200, 150), '12:34   126 bpm', font=ImageFont.truetype(FB, 30), fill=(255, 255, 255), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=1.5), g, rot=(-.5 - PI / 2 + PI / 2, 0, PI))
    return belt

def plate(name, parent, loc, r, col=0x1a1a1c, rot=(0, PI / 2, 0)):
    lathe(name, [(.025, -.025), (r, -.025), (r, .025), (.025, .025)], loc, mat(f'SG_Plate{col:06x}', col, .2, .5), parent, 32).rotation_euler = rot

def gym(rt):
    X0, X1, Y0, Y1, H = -6, 6, -4, 4, 3.2
    box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('SG_Rubber', 0x2a2a2c, 0, .85, ntex='concrete_nrm.jpg', nstr=.6), rt)
    for k in range(13): box(f'floor_joint{k}', (.008, Y1 - Y0, .002), (X0 + k, 0, .001), mat('SG_Joint', 0x1a1a1a, 0, .9), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('SG_CeilDark', 0x3a3a3e, 0, .8), rt)
    wm = mat('SG_GymWall', 0xd8d8d4, 0, .8, tex='concrete_col.jpg')
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm)
    box('w_front_low', (X1 - X0, .12, .6), (0, Y0, .3), wm, rt)
    window_wall(rt, X0 + .06, X1 - .06, Y0, .62, H - .1, 6, 'win')
    plane_uv('outside', 16, 5, (0, Y0 - 4, 2), mat('SG_Out', 0xffffff, 0, 1, tex='concrete_col.jpg', emit_tex=True, emit=0xffffff, emit_s=.8), rt, rot=(0, 0, PI))
    plane_uv('mirror_wall', 8, 2.0, (1.5, Y1 - .075, 1.3), M_mirror(), rt)
    box('accent_stripe', (12, .02, .25), (0, Y1 - .07, 2.6), mat('SG_Accent', 0xe8501a, 0, .5), rt)
    plane_uv('motto', 3.2, .5, (-3.6, Y1 - .074, 2.6), mat('SG_Motto', 0xffffff, 0, .5, tex=_tex('sg_motto.jpg', (960, 150), sign_tex('KURO FITNESS  NO PAIN NO GAIN', (232, 80, 26), (255, 255, 255), (960, 150), 60, FB))), rt)
    belts = [treadmill(f'treadmill{k}', rt, (-5.0 + k * 1.1, -2.6, 0)) for k in range(2)]
    # bench press
    bp = node('bench_press', rt, (-1.5, 1.0, 0))
    rbox('bp_pad', (.3, 1.2, .1), (0, -.2, .45), mat('SG_Pad', 0x1a1a1c, 0, .5), bp, .03, 2)
    for y in (-.6, .3): box(f'bp_leg{y}', (.35, .06, .4), (0, y, .2), M_blackmatte(), bp)
    for s in (-1, 1):
        stick(f'bp_upright{s}', (s * .55, .3, 0), (s * .55, .3, 1.15), .03, M_blackmatte(), bp, 10)
        stick(f'bp_hook{s}', (s * .55, .3, 1.05), (s * .55, .22, 1.05), .015, M_steel(), bp, 8)
    stick('bp_bar', (-1.1, .22, 1.08), (1.1, .22, 1.08), .015, M_chrome(), bp, 10)
    for s in (-1, 1):
        for j, r in enumerate((.225, .225, .16)): plate(f'bp_plate{s}{j}', bp, (s * (.8 + j * .055), .22, 1.08), r)
    # squat rack
    sq = node('squat_rack', rt, (1.6, 2.6, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'sq_post{sx}{sy}', (.07, .07, 2.3), (sx * .6, sy * .55, 1.15), mat('SG_Rack', 0xd02a2a, .4, .4), sq)
        box(f'sq_top{sx}', (.07, 1.17, .07), (sx * .6, 0, 2.3), mat('SG_Rack', 0xd02a2a, .4, .4), sq)
    for sy in (-1, 1): box(f'sq_cross{sy}', (1.27, .07, .07), (0, sy * .55, 2.3), mat('SG_Rack', 0xd02a2a, .4, .4), sq)
    stick('sq_bar', (-1.1, -.55, 1.4), (1.1, -.55, 1.4), .015, M_chrome(), sq, 10)
    for s in (-1, 1):
        for j in range(2): plate(f'sq_plate{s}{j}', sq, (s * (.78 + j * .055), -.55, 1.4), .225, 0x2a5ad8 if j else 0x1a1a1c)
    rbox('sq_platform', (1.6, 1.6, .03), (0, 0, .015), mat('SG_Platform', 0xffffff, 0, .5, tex='wood_pine_col.jpg'), sq, .005)
    # dumbbell rack along right wall
    dr = node('db_rack', rt, (X1 - .5, 0, 0))
    for z in (.45, .8): rbox(f'dr_shelf{z}', (.45, 2.6, .04), (0, 0, z), M_blackmatte(), dr, .01, rot=(0, -.25 if z > .5 else 0, 0))
    for sy in (-1, 1): box(f'dr_leg{sy}', (.4, .06, .85), (0, sy * 1.25, .42), M_blackmatte(), dr)
    for z in (.5, .85):
        for k in range(8):
            r = .04 + k * .006; y = -1.1 + k * .31
            stick(f'db_handle{z}{k}', (0, y - .1, z + r), (0, y + .1, z + r), .014, M_chrome(), dr, 8)
            for s in (-1, 1): cyl(f'db_head{z}{k}{s}', r, .05 + k * .004, (0, y + s * (.1 + .025), z + r), mat('SG_DbHead', 0x1a1a1c, .1, .4), dr, 6, rot=(PI / 2, 0, 0))
    # cable machine
    cm = node('cable_machine', rt, (X0 + .6, 2.6, 0), (0, 0, -PI / 2))
    for s in (-1, 1): box(f'cm_post{s}', (.1, .1, 2.2), (s * .5, 0, 1.1), mat('SG_Grey', 0x8a8e92, .5, .4), cm)
    box('cm_top', (1.1, .1, .1), (0, 0, 2.2), mat('SG_Grey', 0x8a8e92, .5, .4), cm)
    rbox('cm_stack', (.3, .15, .8), (0, .1, .5), M_blackmatte(), cm, .01)
    for k in range(10): box(f'cm_plate_line{k}', (.31, .155, .004), (0, .1, .12 + k * .08), mat('SG_Gap', 0x4a4a4e, .3, .5), cm)
    stick('cm_cable', (0, .1, 2.15), (0, -.5, 1.2), .004, M_blackmatte(), cm, 4)
    stick('cm_handle', (-.15, -.52, 1.18), (.15, -.52, 1.18), .015, M_chrome(), cm, 8)
    for k in range(4):
        kb = node(f'kettlebell{k}', rt, (X1 - 1.4 - k * .4, -3.3, 0))
        sphere(f'kb_body{k}', .1 + k * .015, (0, 0, .1 + k * .015), mat(f'SG_Kb{k}', [0x2a2a2c, 0xe8501a, 0x2a6ad8, 0x3aa83a][k], .1, .4), kb, 16, 10)
        torus(f'kb_handle{k}', .07, .014, (0, 0, .22 + k * .03), mat(f'SG_Kb{k}', [0x2a2a2c, 0xe8501a, 0x2a6ad8, 0x3aa83a][k], .1, .4), kb, 16, 6).rotation_euler = (PI / 2, 0, 0)
    for k in range(3): rbox(f'yoga_mat{k}', (.6, 1.8, .008), (-3.0 + k * .75, 1.8, .004), mat(f'SG_Yoga{k}', [0x8a5ad8, 0x3ab8a8, 0xe85a8a][k], 0, .7), rt, .003)
    rbox('water_disp', (.32, .32, 1.0), (X0 + .35, -1.2, .5), mat('SG_White', 0xf2f2ee, 0, .4), rt, .02)
    lathe('water_jug', [(0, 0), (.13, 0), (.14, .3), (.05, .38), (0, .38)], (X0 + .35, -1.2, 1.0), mat('SG_Jug', 0x8ac8ff, 0, .05, transm=.7, alpha=.5), rt, 24)
    lights = node('lights', rt)
    for i in range(3):
        for j in range(2): box(f'panel{i}{j}', (1.2, .3, .04), (-4 + i * 4, -1.5 + j * 3, H - .03), glow('SG_Panel', 0xf4f8ff, 6), lights)
    D_ = 4.0
    for k, b in enumerate(belts):
        clip(b, 'run', 'location', [(0, (0, 0, .215)), (D_, (0, -.095 * 10, .215))], linear=True)
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (.55, OFF), (.65, (1, 1, 1)), (D_, (1, 1, 1))])

salon.keep_origin = True
gym.keep_origin = True
ASSETS = {'ka_set_salon': salon, 'ka_set_gym': gym}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
