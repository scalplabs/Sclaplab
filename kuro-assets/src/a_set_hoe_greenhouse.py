"""Sets: a seaside raw-fish restaurant, and a greenhouse cafe.
ka_set_hoe_restaurant: KURO 횟집 (11 x 8 m): live-fish tanks along the front window with fish, bubbles and lights, a
  raised floor-seating area with low tables and cushions, a few chair tables, sashimi platters, side dishes and
  green soju bottles, a chef's counter with cutting board and knife, a drinks fridge and a hanging menu board.
  Clips: 'illuminate', 'swim' (fish swim in the tanks), 'bubbles' (air bubbles rise), 'net' (a scoop net dips).
ka_set_greenhouse: KURO 온실 카페 (12 x 8 m glass house): a white steel-frame gable greenhouse with glass, potted
  plants, palms, hanging planters, string lights, wooden tables and chairs, a coffee counter and a gravel path.
  Clips: 'illuminate', 'sway' (palms and hanging planters sway), 'mist' (misting heads puff).
All names fictional (KURO).  run: python3 a_set_hoe_greenhouse.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def fish(name, parent, loc, rz, col, L=.35):
    g = node(name, parent, loc, (0, 0, rz))
    fm = mat(f'HO_Fish{col:06x}', col, .3, .3, coat=.6)
    sphere(f'{name}_body', L / 2, (0, 0, 0), fm, g, 16, 8, scale=(1, .2, .36))
    sphere(f'{name}_ped', L * .16, (L * .38, 0, 0), fm, g, 10, 6, scale=(1.4, .3, .6))
    t = node(f'{name}_tailn', g, (L * .5, 0, 0))
    for sz in (-1, 1): box(f'{name}_tail{sz}', (L * .2, .008, L * .1), (L * .07, 0, sz * L * .05), fm, t, rot=(0, sz * .5, 0))
    box(f'{name}_fin', (L * .3, .005, L * .12), (0, 0, L * .2), fm, g)
    for sy in (-1, 1): sphere(f'{name}_eye{sy}', .012, (-L * .38, sy * L * .1, L * .05), M_blackgloss(), g, 8, 6)
    return g, t

def hoe(rt):
    X0, X1, Y0, Y1, H = -5.5, 5.5, -4, 4, 3.0
    box('floor', (11, 8, .04), (0, 0, -.02), mat('HO_Floor', 0xffffff, 0, .4, tex=_tex('ho_floor.jpg', (512, 512), tile_tex((150, 140, 128), (120, 112, 100), 4)), coat=.4), rt); uv_box(rt.children[-1], 1.2)
    box('ceiling', (11, 8, .04), (0, 0, H + .02), mat('HO_Ceil', 0xf0ece4, 0, .8), rt)
    wm = mat('HO_Wall', 0xe8e0cc, 0, .8)
    wall('w_back', (X0, Y1), (X1, Y1), rt, [], z1=H, m=wm, t=.15)
    wall('w_left', (X0, Y0), (X0, Y1), rt, [], z1=H, m=wm, t=.15)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [], z1=H, m=wm, t=.15)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(.5, 7.5, .3, 2.6), (8.5, 10.0, 0, 2.3)], z1=H, m=wm, t=.15)
    box('front_glass', (7.0, .02, 2.3), (-1.5, Y0, 1.45), mat('HO_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.2, double=True), rt)
    # tanks along the inside of the front glass
    tankg = mat('HO_TankGlass', 0xe0f4f8, 0, .02, transm=.95, alpha=.15, double=True)
    water = mat('HO_Water', 0x6ac0d8, 0, .05, transm=.8, alpha=.25, double=True)
    fish_list = []; bubbles = []
    rr = random.Random(17)
    for k in range(3):
        x = -4.0 + k * 2.3
        tk = node(f'tank{k}', rt, (x, Y0 + .55, 0))
        box(f'tk{k}_stand', (2.1, .8, .7), (0, 0, .35), mat('HO_Stand', 0x2a4a6a, .3, .4), tk)
        for nm_, sz, lc in (('f', (2.1, .02, .9), (0, -.39, 1.15)), ('b', (2.1, .02, .9), (0, .39, 1.15)), ('l', (.02, .8, .9), (-1.04, 0, 1.15)), ('r', (.02, .8, .9), (1.04, 0, 1.15))):
            box(f'tk{k}_glass{nm_}', sz, lc, tankg, tk)
        box(f'tk{k}_water', (2.04, .74, .02), (0, 0, 1.5), water, tk)
        box(f'tk{k}_bed', (2.04, .74, .06), (0, 0, .73), mat('HO_Gravel', 0x9a9080, 0, .9, ntex='concrete_nrm.jpg', nstr=1), tk)
        box(f'tk{k}_lamp', (2.0, .2, .04), (0, 0, 1.64), glow('HO_TankLamp', 0xd8f4ff, 6), tk)
        sign(f'ho_tank_lbl{k}', [('광어  싯가', '우럭  싯가', '도미 · 전복')[k]], 1.0, .2, (0, -.41, .55), (20, 60, 110), (255, 255, 255), tk, res=(500, 100), emit=1)
        cols = ((0x8a7a60, 0x8a7a60, 0xe8e0d0), (0x4a4a48, 0x5a5a56, 0x3a3a38), (0xd06a60, 0xe08070, 0x7a6a50))[k]
        for f in range(5):
            g, t = fish(f'fish{k}_{f}', tk, (rr.uniform(-.8, .8), rr.uniform(-.25, .25), rr.uniform(.95, 1.35)), rr.uniform(0, 2 * PI), cols[f % 3], rr.uniform(.28, .42))
            fish_list.append((g, t))
        for b in range(10):
            bb = sphere(f'bub{k}_{b}', .012, (-.9 + (b % 2) * .05, -.3 + .02 * (b % 3), .8 + b * .07), mat('HO_Bubble', 0xffffff, 0, .05, transm=.9, alpha=.5), tk, 8, 4)
            bubbles.append(bb)
        stick(f'tk{k}_airline', (-.9, -.3, .8), (-.9, -.3, 1.62), .004, mat('HO_Tube', 0xd8e8f0, 0, .2, transm=.5), tk, 4)
    net = node('scoop_net', rt, (-1.7, Y0 + .55, 1.7))
    stick('net_pole', (0, 0, 0), (.0, .5, .8), .012, M_satin(), net, 6)
    torus('net_ring', .14, .008, (0, -.05, -.1), M_satin(), net, 16, 6)
    sphere('net_bag', .13, (0, -.05, -.18), mat('HO_Net', 0x2a8a4a, 0, .8, alpha=.5, double=True), net, 12, 6, scale=(1, 1, .7))
    # raised floor seating on the right/back
    pl = node('platform', rt, (2.2, 1.6, 0))
    box('pl_deck', (6.4, 4.4, .35), (0, 0, .175), mat('HO_Deck', 0xffffff, 0, .5, tex='wood_oak_col.jpg'), pl); uv_box(pl.children[-1], 1.5)
    box('pl_step', (6.4, .35, .17), (0, -2.37, .085), mat('HO_Deck2', 0xb89870, 0, .5), pl)
    tb_m = mat('HO_Tbl', 0x6a4a32, 0, .4, coat=.4); cu = mat('HO_Cushion', 0xb83a3a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1)
    plate_m = mat('HO_Plate', 0xf4f4f0, 0, .2, coat=.6); fishc = [mat('HO_Sash1', 0xf4e8e0, 0, .3, coat=.5), mat('HO_Sash2', 0xf08070, 0, .3, coat=.5), mat('HO_Sash3', 0xf4c0b0, 0, .3, coat=.5)]
    soju = mat('HO_Soju', 0x3aa05a, 0, .05, transm=.6, coat=1)
    def table_set(nm, parent, loc, low=True):
        g = node(nm, parent, loc)
        z = .35 if low else .72
        box(f'{nm}_top', (1.4, .8, .05), (0, 0, z), tb_m, g)
        for sx in (-1, 1):
            for sy in (-1, 1): box(f'{nm}_leg{sx}{sy}', (.05, .05, z), (sx * .62, sy * .32, z / 2), tb_m, g)
        cyl(f'{nm}_platter', .25, .03, (0, 0, z + .04), plate_m, g, 24)
        for q in range(12):
            a = q / 12 * 2 * PI; box(f'{nm}_slice{q}', (.08, .04, .01), (.15 * math.cos(a), .15 * math.sin(a), z + .065), fishc[q % 3], g, rot=(0, 0, a))
        for q in range(4): cyl(f'{nm}_side{q}', .06, .02, (-.5 + q * .33, .28, z + .035), plate_m, g, 14)
        for q in range(2):
            cyl(f'{nm}_soju{q}', .035, .2, (.5 + q * .08, -.25, z + .125), soju, g, 12)
            cyl(f'{nm}_soju_neck{q}', .015, .05, (.5 + q * .08, -.25, z + .25), soju, g, 10)
            cyl(f'{nm}_shot{q}', .022, .05, (.2 - q * .4, -.28, z + .05), mat('HO_ShotGlass', 0xf0f8ff, 0, .02, transm=.9), g, 10)
        if low:
            for sx in (-1, 1):
                for q in range(2): rbox(f'{nm}_cush{sx}{q}', (.45, .45, .06), (-.35 + q * .7, sx * .65, .03), cu, g, .02)
        else:
            for sx in (-1, 1):
                for q in range(2):
                    cx, cy = -.35 + q * .7, sx * .6
                    box(f'{nm}_ch{sx}{q}', (.38, .36, .04), (cx, cy, .45), mat('HO_Chair', 0x8a6a4a, 0, .5), g)
                    for lx in (-1, 1):
                        for ly in (-1, 1): stick(f'{nm}_chl{sx}{q}{lx}{ly}', (cx + lx * .16, cy + ly * .15, 0), (cx + lx * .16, cy + ly * .15, .44), .012, M_satin(), g, 4)
        return g
    for i in range(3):
        for j in range(2): table_set(f'low{i}{j}', pl, (-2.1 + i * 2.1, -.9 + j * 2.0, .35))
    for i in range(2): table_set(f'chair_t{i}', rt, (-3.6 + i * 2.2, -1.2, 0), low=False)
    # chef counter and fridge on the left wall
    box('chef_counter', (.7, 2.4, .9), (X0 + .5, 1.2, .45), mat('HO_Steel', 0xc8ccd0, .8, .3), rt)
    rbox('board', (.4, .6, .04), (X0 + .5, 1.0, .92), mat('HO_Board', 0xe8dcc0, 0, .6), rt, .01)
    box('knife_blade', (.03, .25, .005), (X0 + .5, 1.6, .925), M_chrome(), rt)
    box('knife_handle', (.03, .12, .02), (X0 + .5, 1.8, .93), M_walnut(), rt)
    fr = node('fridge', rt, (X0 + .4, 3.0, 0))
    box('fr_body', (.7, .7, 1.9), (0, 0, .95), mat('HO_Fridge', 0x2a2a30, .2, .3), fr)
    box('fr_glass', (.02, .6, 1.6), (.36, 0, 1.0), mat('HO_FrGlass', 0xeef4f8, 0, .03, transm=.9, alpha=.3), fr)
    for r_ in range(4):
        for k in range(5): cyl(f'fr_btl{r_}{k}', .03, .2, (.2, -.24 + k * .12, .35 + r_ * .4), soju if k % 2 else mat('HO_Beer', 0xb8822a, 0, .1, transm=.5), fr, 10)
    box('fr_light', (.02, .6, .02), (.33, 0, 1.85), glow('HO_FrLamp', 0xeaf4ff, 5), fr)
    sign('ho_menu', ['광어 · 우럭 · 도미 · 모듬회', '소 45,000   중 60,000   대 80,000', '매운탕 · 물회 · 해산물 라면'], 4.0, .9, (1.0, Y1 - .085, 2.3), (250, 246, 236), (20, 50, 100), rt, res=(1200, 270), emit=0)
    sign('ho_name', ['KURO 횟집  ·  당일 직송 활어'], 3.0, .45, (-1.5, Y0 - .08, 2.8), (20, 60, 120), (255, 255, 255), rt, res=(1000, 150), emit=4)
    lights = node('lights', rt)
    for x in (-3.5, 0, 3.5):
        for y in (-1.5, 1.8): box(f'cl{x}{y}', (1.2, .4, .03), (x, y, H - .03), glow('HO_Panel', 0xfff4e0, 9), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, (g, t) in enumerate(fish_list):
        p = tuple(g.location); r0 = g.rotation_euler[2]; ph = k * .6
        clip(g, 'swim', 'location', [(tt, (max(-.85, min(.85, p[0] + .3 * math.sin(tt * .9 + ph))), max(-.28, min(.28, p[1] + .1 * math.cos(tt * .7 + ph))), p[2] + .04 * math.sin(tt * 1.3 + ph))) for tt in [i / 4 for i in range(17)]])
        clip(g, 'swim', 'rotation_euler', [(tt, (0, 0, r0 + .35 * math.sin(tt * .9 + ph))) for tt in [i / 4 for i in range(17)]])
        clip(t, 'swim', 'rotation_euler', [(tt, (0, 0, .45 * math.sin(tt * 7 + ph))) for tt in [i / 8 for i in range(33)]])
    for k, b in enumerate(bubbles):
        p = tuple(b.location); ph = (k % 10) * .07
        ks = []
        for i in range(17):
            tt = i / 4; u = ((tt * .25 + ph) % .7)
            ks.append((tt, (p[0] + .02 * math.sin(tt * 9 + k), p[1], .8 + u)))
        clip(b, 'bubbles', 'location', ks)
    clip(net, 'net', 'location', [(0, (-1.7, Y0 + .55, 1.7)), (.5, (-1.7, Y0 + .55, 1.7)), (1.5, (-1.6, Y0 + .55, 1.25)), (2.5, (-1.6, Y0 + .55, 1.25)), (3.5, (-1.7, Y0 + .55, 1.75)), (D_, (-1.7, Y0 + .55, 1.75))])
    return rt

def greenhouse(rt):
    W, L, Hw, Hr = 8, 12, 3.0, 5.0
    X0, X1, Y0, Y1 = -L / 2, L / 2, -W / 2, W / 2
    box('floor', (L, W, .04), (0, 0, -.02), mat('GH_Floor', 0xffffff, 0, .6, tex='wood_pine_col.jpg'), rt); uv_box(rt.children[-1], 1.4)
    box('path', (L, 1.6, .02), (0, 0, .005), mat('GH_Gravel', 0xc8c0b0, 0, .95, ntex='concrete_nrm.jpg', nstr=1.5), rt)
    frame = mat('GH_Frame', 0xf4f4f2, .4, .35)
    glass = mat('GH_Glass', 0xf0f8fa, 0, .02, transm=.95, alpha=.15, double=True)
    for q in range(7):
        x = X0 + q * L / 6
        for sy in (-1, 1):
            stick(f'col{q}{sy}', (x, sy * W / 2, 0), (x, sy * W / 2, Hw), .05, frame, rt, 8)
            stick(f'raft{q}{sy}', (x, sy * W / 2, Hw), (x, 0, Hr), .045, frame, rt, 8)
    for sy in (-1, 1):
        stick(f'eave{sy}', (X0, sy * W / 2, Hw), (X1, sy * W / 2, Hw), .05, frame, rt, 8)
        box(f'wall_glass{sy}', (L, .01, Hw), (0, sy * W / 2, Hw / 2), glass, rt)
        rl = math.hypot(W / 2, Hr - Hw); ang = math.atan2(Hr - Hw, W / 2)
        box(f'roof_glass{sy}', (L, rl, .01), (0, sy * W / 4, (Hw + Hr) / 2), glass, rt, rot=(-sy * ang, 0, 0))
        for q in range(3): stick(f'purlin{sy}{q}', (X0, sy * W / 2 * (1 - (q + 1) / 4), Hw + (Hr - Hw) * (q + 1) / 4), (X1, sy * W / 2 * (1 - (q + 1) / 4), Hw + (Hr - Hw) * (q + 1) / 4), .025, frame, rt, 6)
    stick('ridge', (X0, 0, Hr), (X1, 0, Hr), .06, frame, rt, 8)
    for sx, x in ((-1, X0), (1, X1)):
        box(f'end_glass{sx}', (.01, W, Hw), (x, 0, Hw / 2), glass, rt)
        g = box(f'gable_glass{sx}', (.01, W * .98, Hr - Hw), (x, 0, Hw + (Hr - Hw) / 2), glass, rt)
        for q in range(5): stick(f'end_mull{sx}{q}', (x, -W / 2 + q * W / 4, 0), (x, -W / 2 + q * W / 4, Hw + (Hr - Hw) * (1 - abs(-W / 2 + q * W / 4) / (W / 2))), .03, frame, rt, 6)
    box('door_gap', (.02, 1.4, 2.3), (X0, 0, 1.15), mat('GH_Door', 0xf4f4f2, .4, .35, alpha=.3), rt)
    # plants
    rr = random.Random(22)
    for q, (x, y) in enumerate(((-5.3, -3.4), (-5.3, 3.4), (5.3, -3.4), (-2, -3.5))):
        plant(f'plant{q}', rt, (x, y, 0), 1.6 if q < 4 else 1.2)
    palms = []
    leaf = mat('GH_Leaf', 0x3a8a3a, 0, .5, double=True)
    for q, (x, y) in enumerate(((-4, 2.6), (4, -2.6), (0, 3.2))):
        pm = node(f'palm{q}', rt, (x, y, 0))
        lathe(f'palm{q}_pot', [(0, 0), (.25, 0), (.3, .45), (0, .45)], (0, 0, 0), mat('GH_Pot', 0xb86a40, 0, .7), pm, 20)
        stick(f'palm{q}_trunk', (0, 0, .4), (.1, 0, 2.6), .07, mat('GH_Trunk', 0x8a6a48, 0, .9), pm, 8)
        crown = node(f'palm{q}_crown', pm, (.1, 0, 2.6))
        for k in range(8):
            a = k * PI / 4
            fr = node(f'palm{q}_fr{k}', crown, (0, 0, 0), (0, 0, a))
            sphere(f'palm{q}_frond{k}', .6, (.6, 0, -.18), leaf, fr, 16, 6, scale=(1, .16, .025))
            fr.rotation_euler = (0, .32, a)
        palms.append(crown)
    hangers = []
    for q in range(6):
        x = -4.5 + q * 1.8
        hn = node(f'hanger{q}', rt, (x, (-1) ** q * 1.6, Hw + .4))
        stick(f'hg{q}_rope', (0, 0, 0), (0, 0, -.9), .004, mat('GH_Rope', 0xc8a870, 0, .9), hn, 4)
        lathe(f'hg{q}_pot', [(0, 0), (.15, 0), (.18, .16), (0, .16)], (0, 0, -1.05), mat('GH_HPot', 0xf4f0e8, 0, .5), hn, 16)
        for k in range(7): stick(f'hg{q}_vine{k}', (0, 0, -.9), (.18 * math.cos(k), .18 * math.sin(k), -1.3 - .2 * (k % 3)), .012, leaf, hn, 4)
        hangers.append(hn)
    # tables and chairs
    tm = mat('GH_Table', 0xd8b890, 0, .5); cm = mat('GH_Chair', 0xf4f4f2, .3, .4)
    for i in range(4):
        for sy in (-1, 1):
            x, y = -4.2 + i * 2.6, sy * 2.2
            cyl(f'gt{i}{sy}', .45, .04, (x, y, .74), tm, rt, 24); cyl(f'gtp{i}{sy}', .04, .72, (x, y, .36), M_satin(), rt, 8)
            cyl(f'gcup{i}{sy}', .04, .09, (x + .1, y, .81), mat('GH_Cup', 0xffffff, 0, .3), rt, 12)
            for s in range(2):
                cx = x + (s * 2 - 1) * .65
                box(f'gc{i}{sy}{s}_seat', (.4, .4, .03), (cx, y, .45), cm, rt)
                box(f'gc{i}{sy}{s}_back', (.03, .4, .4), (cx + (s * 2 - 1) * .2, y, .67), cm, rt)
                for lx in (-1, 1):
                    for ly in (-1, 1): stick(f'gc{i}{sy}{s}_l{lx}{ly}', (cx + lx * .17, y + ly * .17, 0), (cx + lx * .17, y + ly * .17, .44), .01, cm, rt, 4)
    # counter
    ct = node('counter', rt, (X1 - 1.2, 0, 0))
    box('ct_desk', (.8, 2.6, 1.0), (0, 0, .5), mat('GH_Counter', 0xd8b890, 0, .5), ct)
    box('ct_top', (.9, 2.7, .04), (0, 0, 1.02), mat('GH_CTop', 0xf4f4f2, 0, .3), ct)
    rbox('coffee_machine', (.5, .4, .45), (0, .6, 1.27), M_chrome(), ct, .03)
    for q in range(5): cyl(f'jar{q}', .06, .2, (.1, -.8 + q * .2, 1.14), mat('GH_Jar', 0xe8f0f4, 0, .1, transm=.7), ct, 12)
    sign('gh_name', ['KURO 온실 카페'], 2.2, .4, (X1 - .3, 0, 2.6), (240, 244, 236), (40, 90, 50), rt, rot=(0, 0, -PI / 2), res=(900, 150), emit=1)
    # string lights
    lights = node('lights', rt)
    for q in range(4):
        y = -2.4 + q * 1.6
        for k in range(16):
            x = X0 + .5 + k * (L - 1) / 15; z = Hw + .6 - .35 * math.sin(k / 15 * PI)
            sphere(f'bulb{q}_{k}', .035, (x, y, z), glow('GH_Bulb', 0xffd890, 14), lights, 8, 6)
        stick(f'wire{q}', (X0 + .5, y, Hw + .6), (X1 - .5, y, Hw + .6), .003, M_blackmatte(), rt, 4)
    lights.scale = OFF
    mist = node('mist', rt); puffs = []
    for q in range(4):
        x = -4.5 + q * 3
        cyl(f'mister{q}', .02, .05, (x, 0, Hw + .9), M_satin(), rt, 8)
        p = sphere(f'puff{q}', .35, (x, 0, Hw + .6), mat('GH_Mist', 0xffffff, 0, .9, alpha=.12), mist, 12, 8)
        puffs.append(p)
    mist.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for q, c in enumerate(palms): clip(c, 'sway', 'rotation_euler', [(t, (.06 * math.sin(t * 1.6 + q), .05 * math.cos(t * 1.2 + q), .1 * math.sin(t * .8 + q))) for t in [i / 4 for i in range(17)]])
    for q, h in enumerate(hangers): clip(h, 'sway', 'rotation_euler', [(t, (.08 * math.sin(t * 1.9 + q), .06 * math.cos(t * 1.4 + q), 0)) for t in [i / 4 for i in range(17)]])
    clip(mist, 'mist', 'scale', [(0, OFF), (.3, (1, 1, 1)), (D_, (1, 1, 1))])
    for q, p in enumerate(puffs):
        l0 = tuple(p.location)
        clip(p, 'mist', 'scale', [(0, (.3, .3, .3)), (.3, (.3, .3, .3)), (2.0, (1.6, 1.6, 1.2)), (D_, (2.2, 2.2, 1.6))])
        clip(p, 'mist', 'location', [(0, l0), (D_, (l0[0], l0[1], l0[2] - .9))])
    return rt

for f in (hoe, greenhouse): f.keep_origin = True
ASSETS = {'ka_set_hoe_restaurant': hoe, 'ka_set_greenhouse': greenhouse}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
