"""Outdoor sets for chaebol scenes: a superyacht aft deck at sea, and a rooftop helipad with a helicopter.
ka_set_yacht_deck: KURO superyacht aft deck (about 14 x 8 m): teak decking, a glass-railed stern, a U-shaped lounge with
  cushions around a table with champagne, a wet bar with stools, a round jacuzzi, sun loungers on the upper deck, the
  superstructure with tinted windows and a radar mast, deck lights, and the open sea with a far city skyline.
  Clips: 'illuminate', 'sway' (the whole deck rolls gently), 'waves'.
ka_set_helipad: KURO tower rooftop helipad (about 30 x 30 m): a raised deck with the H and circle markings, perimeter
  safety net, landing lights, a wind sock, a stair and access door, rooftop plant boxes, and a twin-engine helicopter
  with a five-blade main rotor, a tail rotor, skids, cabin windows and an opening door; city towers around.
  Clips: 'illuminate' (landing lights), 'rotor' (rotors spin up), 'door' (cabin door slides), 'windsock'.
All names fictional (KURO).  run: python3 a_set_yacht_helipad.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import plant
from a_set_platform_board import sign, glow
from a_set_beach_summit import grid_mesh
from a_set_river_alley import skyline_png

PI = math.pi
OFF = (.001, .001, .001)

def yacht_deck(rt):
    # sea (two swapped wave grids)
    sea_m = mat('YD_Sea', 0x0e3a5a, 0, .05, transm=.3, alpha=.95, coat=1)
    seas = []
    for v in range(2):
        sx = np.linspace(-150, 150, 101); sy = np.linspace(-150, 150, 101)
        SZ = np.zeros((len(sy), len(sx)))
        for j, y in enumerate(sy): SZ[j] = .25 * np.sin(sx * .3 + y * .2 + v * PI) + .12 * np.sin(sx * .8 - y * .5 + v * 1.3) - 1.2
        o = grid_mesh(f'sea{v}', sx, sy, SZ, sea_m, rt)
        if v: o.scale = OFF
        seas.append(o)
    boat = node('boat', rt)
    teak = mat('YD_Teak', 0xffffff, 0, .5, tex='wood_oak_col.jpg', coat=.3)
    hull = mat('YD_Hull', 0xf4f4f2, 0, .2, coat=.9)
    box('hull', (8.4, 22, 2.2), (0, 3, -.9), hull, boat)
    box('deck', (8.2, 14, .1), (0, -1, .05), teak, boat)
    for k in range(40): box(f'deck_seam{k}', (.008, 14, .002), (-4 + k * .205, -1, .101), mat('YD_Seam', 0x2a1e14, 0, .6), boat)
    gl = mat('YD_RailGlass', 0xd8ecf4, 0, .02, transm=.9, alpha=.15)
    for sx in (-1, 1):
        box(f'rail_glass{sx}', (.02, 14, .9), (sx * 4.08, -1, .55), gl, boat)
        stick(f'rail_top{sx}', (sx * 4.08, -8, 1.02), (sx * 4.08, 6, 1.02), .03, M_chrome(), boat, 8)
    box('rail_glass_stern', (8.2, .02, .9), (0, -8, .55), gl, boat)
    stick('rail_top_stern', (-4.08, -8, 1.02), (4.08, -8, 1.02), .03, M_chrome(), boat, 8)
    # superstructure
    sup = node('superstructure', boat, (0, 6.5, 0))
    box('sup_body', (7.6, 7, 2.8), (0, 0, 1.5), hull, sup)
    box('sup_glass', (7.0, .05, 2.0), (0, -3.52, 1.4), mat('YD_Tint', 0x1a2a34, .2, .05, coat=1), sup)
    box('sup_upper', (6.4, 5.5, .15), (0, -1.0, 2.98), teak, sup)
    for sx in (-1, 1): stick(f'up_rail{sx}', (sx * 3.2, -3.7, 3.9), (sx * 3.2, 1.7, 3.9), .025, M_chrome(), sup, 8)
    box('bridge', (5.0, 3.0, 1.6), (0, 1.0, 3.8), hull, sup)
    box('bridge_glass', (4.6, .05, .9), (0, -.52, 4.0), mat('YD_Tint', 0x1a2a34, .2, .05, coat=1), sup)
    stick('mast', (0, 1.5, 4.6), (0, 1.5, 7.2), .08, M_chrome(), sup, 8)
    box('radar', (2.0, .2, .1), (0, 1.5, 6.8), M_satin(), sup)
    for k in range(2):
        lg = node(f'lounger{k}', sup, (-1.4 + k * 2.8, -2.2, 3.06))
        rbox(f'lounger{k}_bed', (.8, 1.9, .15), (0, 0, .1), mat('YD_Cushion', 0xf4f0e8, 0, .8), lg, .05)
        rbox(f'lounger{k}_back', (.8, .5, .15), (0, .9, .35), mat('YD_Cushion', 0xf4f0e8, 0, .8), lg, .05, rot=(-.8, 0, 0))
    # lounge
    lu = node('lounge', boat, (0, -4.5, .1))
    cm = mat('YD_Cushion', 0xf4f0e8, 0, .8)
    rbox('lu_back', (4.4, .5, .8), (0, -2.4, .4), cm, lu, .1)
    for sx in (-1, 1): rbox(f'lu_side{sx}', (.6, 2.6, .45), (sx * 2.0, -1.0, .22), cm, lu, .1)
    rbox('lu_seat', (3.4, .7, .45), (0, -1.9, .22), cm, lu, .1)
    for q in range(4): rbox(f'lu_pillow{q}', (.45, .15, .4), (-1.4 + q * .95, -2.05, .62), mat(f'YD_Pillow{q % 2}', (0x2a4a7a, 0xc8a060)[q % 2], 0, .8), lu, .06)
    box('lu_table', (1.6, .9, .05), (0, -.6, .45), teak, lu)
    stick('lu_table_leg', (0, -.6, 0), (0, -.6, .43), .08, M_chrome(), lu, 10)
    lathe('champagne', [(0, 0), (.045, 0), (.045, .22), (.015, .3), (.014, .36), (0, .36)], (-.3, -.6, .475), mat('YD_Bottle', 0x1a3a1a, 0, .1, coat=1), lu, 14)
    lathe('ice_bucket', [(0, 0), (.1, 0), (.12, .22), (.115, .22), (.095, .01), (0, .01)], (-.3, -.6, .475), M_chrome(), lu, 18)
    for q in range(2): lathe(f'flute{q}', [(0, 0), (.03, 0), (.004, .01), (.004, .1), (.025, .14), (.028, .24), (0, .2)], (.2 + q * .2, -.5, .475), mat('YD_Crystal', 0xf4f8fa, 0, .02, transm=.95, alpha=.25), lu, 14)
    # bar
    br = node('bar', boat, (-2.6, 1.2, .1))
    rbox('bar_body', (2.4, .6, 1.05), (0, 0, .52), mat('YD_BarBody', 0x1a1a1e, 0, .3, coat=.8), br, .05)
    box('bar_top', (2.5, .7, .05), (0, 0, 1.07), mat('YD_Marble', 0xffffff, 0, .12, tex='marble_white_col.jpg', coat=.8), br)
    for q in range(3):
        s = node(f'barstool{q}', br, (-.8 + q * .8, -.65, 0))
        cyl(f'bs{q}_seat', .2, .06, (0, 0, .75), mat('YD_Stool', 0xf4f0e8, 0, .6), s, 18)
        stick(f'bs{q}_col', (0, 0, 0), (0, 0, .72), .03, M_chrome(), s, 8)
        cyl(f'bs{q}_foot', .2, .02, (0, 0, .01), M_chrome(), s, 18)
    # jacuzzi
    jz = node('jacuzzi', boat, (2.3, 1.4, .1))
    lathe('jz_tub', [(0, 0), (1.2, 0), (1.25, .55), (1.1, .55), (1.05, .1), (0, .1)], (0, 0, 0), mat('YD_Tub', 0xf4f8fa, 0, .1, coat=.9), jz, 32)
    cyl('jz_water', 1.08, .02, (0, 0, .45), mat('YD_JWater', 0x3ad0e8, 0, .02, transm=.8, alpha=.6, emit=0x2ab8d8, emit_s=1.5), jz, 32)
    lights = node('lights', boat)
    for k in range(10):
        for sx in (-1, 1): cyl(f'deck_led{k}{sx}', .03, .01, (sx * 3.95, -7.5 + k * 1.4, .11), glow('YD_DeckLED', 0x9ad8ff, 20), lights, 10)
    box('bar_led', (2.3, .02, .02), (-2.6, .88, .2), glow('YD_BarLED', 0xffb070, 15), lights)
    for k in range(4): sphere(f'sup_light{k}', .06, (-2.5 + k * 1.66, 2.95, 2.88), glow('YD_SupLight', 0xffe0b8, 30), lights, 8, 6)
    lights.scale = OFF
    sign('yd_name', ['KURO ONE'], 2.4, .5, (0, -8.02, -.6), (244, 244, 242), (20, 40, 80), boat, res=(900, 190), emit=0)
    skyline_png(os.path.join(TEX, 'ra_skyline.png'))
    plane_uv('city', 300, 40, (0, 140, 14), mat('YD_City', 0xffffff, 0, .9, tex='ra_skyline.png', emit_tex=True, emit_s=1.2, tex_alpha=True, double=True), rt)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(boat, 'sway', 'rotation_euler', [(t, (.012 * math.sin(t * 1.57), .02 * math.sin(t * 1.57 + 1), 0)) for t in [i * .25 for i in range(17)]])
    for v, o in enumerate(seas):
        keys = [(t, (1, 1, 1) if (int(t * 2) % 2 == 0) == (v == 0) else OFF) for t in (0, .49, .5, .99, 1.0, 1.49, 1.5, 1.99, 2.0, 2.49, 2.5, 2.99, 3.0, 3.49, 3.5, 4.0)]
        clip(o, 'waves', 'scale', keys)
    return rt

def helicopter(name, parent, loc, rz, rotors, doors):
    g = node(name, parent, loc, (0, 0, rz))
    body = mat('HC_Body', 0x1a1e26, .3, .25, coat=1)
    stripe = mat('HC_Stripe', 0xc8a050, 1, .3)
    sphere(f'{name}_cabin', 1.0, (0, 0, 1.55), body, g, 24, 16, scale=(1.0, 2.2, 1.0))
    sphere(f'{name}_nose', .9, (0, -1.6, 1.4), mat('HC_Glass', 0x2a3a4a, .2, .05, coat=1, alpha=.85), g, 20, 12, scale=(.95, .9, .8))
    lathe(f'{name}_tailboom', [(0, 0), (.35, 0), (.12, 4.0), (0, 4.0)], (0, 1.6, 1.8), body, g, 16).rotation_euler = (-PI / 2, 0, 0)
    box(f'{name}_fin', (.08, .9, 1.2), (0, 5.4, 2.3), body, g, rot=(-.3, 0, 0))
    box(f'{name}_hstab', (1.6, .4, .06), (0, 5.2, 1.85), body, g)
    box(f'{name}_stripe', (2.02, 3.0, .08), (0, 0, 1.3), stripe, g)
    for s in (-1, 1):
        for q in range(2): box(f'{name}_win{s}{q}', (.02, .55, .45), (s * .96, -.3 + q * .7, 1.75), mat('HC_Glass', 0x2a3a4a, .2, .05, coat=1, alpha=.85), g)
    for s in (-1, 1):
        stick(f'{name}_skid{s}', (s * .9, -1.8, .08), (s * .9, 1.6, .08), .05, M_satin(), g, 8)
        for y in (-.8, .8): stick(f'{name}_strut{s}{y}', (s * .9, y, .08), (s * .55, y, .8), .04, M_satin(), g, 6)
    sphere(f'{name}_engine', .5, (0, .6, 2.55), body, g, 16, 10, scale=(1, 2, .6))
    stick(f'{name}_mast', (0, .1, 2.6), (0, .1, 3.0), .08, M_satin(), g, 8)
    mr = node(f'{name}_main_rotor', g, (0, .1, 3.0))
    cyl(f'{name}_hub', .2, .12, (0, 0, 0), M_satin(), mr, 12)
    for q in range(5):
        a = q * 2 * PI / 5; box(f'{name}_blade{q}', (5.2, .3, .03), (2.7 * math.cos(a), 2.7 * math.sin(a), 0), M_blackmatte(), mr, rot=(0, 0, a))
    tr = node(f'{name}_tail_rotor', g, (.12, 5.6, 2.4))
    for q in range(4): box(f'{name}_tblade{q}', (.02, .9, .1), (0, 0, 0), M_blackmatte(), tr, rot=(q * PI / 4, 0, 0))
    rotors += [mr, tr]
    dr = node(f'{name}_door', g, (1.0, -.2, 0))
    box(f'{name}_door_slab', (.04, 1.0, 1.1), (0, 0, 1.45), body, dr)
    box(f'{name}_door_win', (.05, .5, .4), (0, 0, 1.75), mat('HC_Glass', 0x2a3a4a, .2, .05, coat=1, alpha=.85), dr)
    doors.append(dr)
    sign(f'hc_reg_{name}', ['HL-KURO'], 1.0, .25, (1.02, .6, 1.1), (26, 30, 38), (220, 200, 150), g, rot=(0, 0, PI / 2), res=(600, 150), emit=0)
    return g

def helipad(rt):
    box('roof', (30, 30, .2), (0, 0, -.1), mat('HP_Roof', 0x6a6e70, 0, .8, ntex='concrete_nrm.jpg' if os.path.exists(os.path.join(TEX, 'concrete_nrm.jpg')) else None, nstr=.5), rt)
    def pad_tex(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(54, 70, 62))
        d.ellipse([60, 60, W - 60, H_ - 60], outline=(240, 200, 40), width=30)
        c = W // 2; w = 70
        d.rectangle([c - 230, c - 260, c - 230 + w, c + 260], fill=(245, 245, 240))
        d.rectangle([c + 230 - w, c - 260, c + 230, c + 260], fill=(245, 245, 240))
        d.rectangle([c - 230, c - w // 2, c + 230, c + w // 2], fill=(245, 245, 240))
    box('pad_deck', (20, 20, .5), (0, 0, .25), mat('HP_Deck', 0x4a5048, .3, .5), rt)
    plane_uv('pad_marking', 19.6, 19.6, (0, 0, .505), mat('HP_Pad', 0xffffff, 0, .6, tex=_tex('hp_pad.jpg', (1024, 1024), pad_tex)), rt, rot=(-PI / 2, 0, PI / 2 + .4))
    net = mat('HP_Net', 0x2a2a2a, .3, .6, alpha=.4)
    for s in (-1, 1):
        box(f'net_x{s}', (.02, 20, 1.2), (s * 10.6, 0, .4), net, rt, rot=(0, s * .35, 0))
        box(f'net_y{s}', (20, .02, 1.2), (0, s * 10.6, .4), net, rt, rot=(-s * .35, 0, 0))
    lights = node('lights', rt)
    for k in range(32):
        a = k * 2 * PI / 32; x, y = 9.6 * math.cos(a), 9.6 * math.sin(a)
        cyl(f'pad_light{k}', .08, .06, (x, y, .53), glow('HP_PadLight', 0x40ff60 if k % 2 else 0xffe040, 20), lights, 10)
    lights.scale = OFF
    ws = node('windsock', rt, (13, 13, 0))
    stick('ws_pole', (0, 0, 0), (0, 0, 4), .05, M_satin(), ws, 8)
    sock = node('ws_sock', ws, (0, 0, 3.9))
    lathe('ws_cloth', [(.3, 0), (.18, 1.6), (.17, 1.6), (.29, 0)], (0, 0, 0), mat('HP_Sock', 0xf07a20, 0, .8, double=True), sock, 14).rotation_euler = (0, PI / 2, 0)
    for k in range(4): torus(f'ws_band{k}', .3 - k * .03, .01, (.2 + k * .4, 0, 0), mat('HP_SockW', 0xf4f4f0, 0, .8), sock, 14, 4, rot=(0, PI / 2, 0))
    # stair house
    sh = node('stairhouse', rt, (-12.5, -12.5, 0))
    box('sh_body', (4, 4, 3.2), (0, 0, 1.6), mat('HP_Stair', 0xb8bcbe, 0, .7), sh)
    box('sh_door', (1.0, .05, 2.1), (1.0, 2.02, 1.05), mat('HP_Door', 0x5a6a74, .4, .5), sh)
    sign('hp_exit', ['비상구 · 헬리포트'], 1.6, .25, (1.0, 2.05, 2.5), (20, 150, 70), (255, 255, 255), sh, rot=(0, 0, PI), res=(800, 125), emit=2)
    for k in range(4): box(f'planter{k}', (3, .8, .6), (12.5, -12 + k * 3.5, .3), mat('HP_Planter', 0x3a3e40, 0, .6), rt)
    for k in range(4): sphere(f'shrub{k}', .7, (12.5, -12 + k * 3.5, .9), mat('HP_Shrub', 0x3a6a3a, 0, .85), rt, 10, 8, scale=(2, .6, .6))
    rotors, doors = [], []
    helicopter('heli', rt, (0, 0, .5), .4, rotors, doors)
    # city towers below/around
    r = random.Random(7)
    for k in range(18):
        a = k * 2 * PI / 18 + r.uniform(-.1, .1); d = r.uniform(45, 90); h = r.uniform(-20, 40)
        box(f'tower{k}', (r.uniform(14, 24), r.uniform(14, 24), 120), (d * math.cos(a), d * math.sin(a), h - 60), mat(f'HP_Tower{k % 3}', (0x2a3a4a, 0x3a4a5a, 0x4a5a64)[k % 3], .5, .1, coat=1), rt)
    box('edge_parapet', (30, 30, .1), (0, 0, -1.0), mat('HP_Edge', 0x4a4e50, 0, .8), rt)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (.9, (1, 1, 1)), (.95, OFF), (1.1, OFF), (1.15, (1, 1, 1)), (D_, (1, 1, 1))])
    mr, tr = rotors
    clip(mr, 'rotor', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 1.5)), (2.0, (0, 0, 8)), (3.0, (0, 0, 22)), (D_, (0, 0, 40))])
    clip(tr, 'rotor', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (4, 0, 0)), (2.0, (20, 0, 0)), (3.0, (50, 0, 0)), (D_, (90, 0, 0))])
    clip(doors[0], 'door', 'location', [(0, (1.0, -.2, 0)), (.3, (1.0, -.2, 0)), (.6, (1.12, -.2, 0)), (1.6, (1.12, .8, 0)), (D_, (1.12, .8, 0))])
    clip(sock, 'windsock', 'rotation_euler', [(t, (0, .1 * math.sin(t * 3), .4 * math.sin(t * 1.3))) for t in [i * .25 for i in range(17)]])
    return rt

for f in (yacht_deck, helipad): f.keep_origin = True
ASSETS = {'ka_set_yacht_deck': yacht_deck, 'ka_set_helipad': helipad}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
