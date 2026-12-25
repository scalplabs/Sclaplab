"""Sets: abandoned warehouse (kidnap / confrontation) and seaside pier.
ka_set_warehouse: derelict warehouse (about 24 x 16 m): rusty steel portal frames and corrugated walls with broken panels,
  skylights letting in shafts of light, a chair in the middle with ropes under a hanging bulb, stacked pallets and drums,
  a forklift, a tarp-covered car, scattered crates, puddles on the cracked concrete, chains hanging from a gantry, a roller
  door and dust.  Clips: 'swing' (bulb and chains swing), 'flicker' (bulb), 'open' (roller door rises).
ka_set_pier: seaside fishing pier at dusk: a long concrete pier with bollards and ropes, a red lighthouse at the end, moored
  fishing boats with cabins and flags, tetrapods along the breakwater, stacked crates and nets, a bench, lamp posts, the sea
  with gentle waves, distant hills and a sunset sky.  Clips: 'bob' (boats bob, flags wave), 'illuminate' (lamps and
  lighthouse beam on), 'ripple'.
All names fictional (KURO).  run: python3 a_set_warehouse_pier.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_set_river_alley import water_grid

PI = math.pi
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def glow(name, col, s=8): return mat(name, col, 0, .2, emit=col, emit_s=s)
def M_rust(): return mat('WP_Rust', 0x8a4a2a, .5, .75, tex='rough_metal.jpg' if os.path.exists(os.path.join(TEX, 'rough_metal.jpg')) else 'concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.8)
def M_corr(col=0x8a9088): return mat(f'WP_Corr{col:06x}', col, .6, .7, tex='rough_metal.jpg', ntex='concrete_nrm.jpg', nstr=1.2, double=True)

def corrugated(name, parent, a, b, z0, z1, m, holes=()):
    """corrugated wall panel between points a,b (xy) with optional holes (s0,s1) along the wall"""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = -uy, ux
    bm_ = bmesh.new(); n = int(L / .08); rows = []
    for j in range(2):
        z = z0 + (z1 - z0) * j; row = []
        for i in range(n + 1):
            s = L * i / n; d = .03 * math.sin(i * PI)
            row.append(bm_.verts.new((a[0] + ux * s + nx * d, a[1] + uy * s + ny * d, z)))
        rows.append(row)
    for i in range(n):
        s = L * (i + .5) / n
        if any(h0 < s < h1 for h0, h1 in holes): continue
        bm_.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
    o = from_bm(name, bm_, m, parent); shade(o, False); uv_box(o, 2.0); return o

def warehouse(rt):
    X0, X1, Y0, Y1, H = -12, 12, -8, 8, 7.0
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .1), (0, 0, -.05), mat('WP_Floor', 0x8a8680, 0, .8, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=1.2), rt), 3)
    for k, (x, y, r) in enumerate(((-3, 2, 1.4), (4, -2.5, 1.0), (1.5, 4, .8))):
        cyl(f'puddle{k}', r, .005, (x, y, .001), mat('WP_Puddle', 0x2a2e30, 0, .02, coat=1), rt, 32).scale = (1, .6, 1)
    # portal frames
    for k in range(7):
        x = X0 + k * 4
        for s in (-1, 1): box(f'col{k}{s}', (.3, .3, H), (x, s * (Y1 - .2), H / 2), M_rust(), rt)
        for s in (-1, 1): box(f'rafter{k}{s}', (.25, Y1 + .4, .4), (x, s * (Y1 / 2), H + .8 - .0), M_rust(), rt, rot=(s * .18, 0, 0))
    for s in (-1, 1):
        box(f'purlin_eave{s}', (X1 - X0, .2, .2), (0, s * (Y1 - .2), H), M_rust(), rt)
        for k in range(4): box(f'purlin{s}{k}', (X1 - X0, .12, .15), (0, s * (1 + k * 1.8), H + 1.4 - k * .33), M_rust(), rt)
    # walls (corrugated) with broken panels
    corrugated('wall_n', rt, (X0, Y1), (X1, Y1), 0, H, M_corr(0x6a5a4a), ((4, 5.2), (14, 15)))
    corrugated('wall_s', rt, (X0, Y0), (X1, Y0), 0, H, M_corr(0x5a6258), ((9, 15),))
    corrugated('wall_w', rt, (X0, Y0), (X0, Y1), 0, H, M_corr(0x6a645a), ((6, 7),))
    corrugated('wall_e', rt, (X1, Y0), (X1, Y1), 0, H, M_corr(0x5e5e58))
    for s in (-1, 1):
        bm_ = bmesh.new()
        v = [bm_.verts.new(p) for p in ((X0, s * Y1, H), (X1, s * Y1, H), (X1, 0, H + 1.6), (X0, 0, H + 1.6))]
        bm_.faces.new(v)
        from_bm(f'roof{s}', bm_, mat('WP_Roof', 0x6a6e6a, .5, .6, double=True), rt)
    for s in (-1, 1):
        bm_ = bmesh.new()
        v = [bm_.verts.new(p) for p in ((s * X1, Y0, H), (s * X1, Y1, H), (s * X1, 0, H + 1.6))]
        bm_.faces.new(v)
        from_bm(f'gable{s}', bm_, M_corr(0x5e5e58), rt)
    for k in range(4):
        box(f'skylight{k}', (2.0, 1.6, .02), (-9 + k * 6, 3.2, H + .95), mat('WP_SkyGlass', 0xd8e8f0, 0, .05, transm=.8, alpha=.25, emit=0xffffff, emit_s=.5), rt, rot=(.19, 0, 0))
    # roller door in the south hole (s 9..15 → x -3..3)
    door = node('roller', rt, (0, Y0, 0))
    for k in range(20): box(f'roller_slat{k}', (6, .05, .2), (0, 0, .1 + k * .2), mat('WP_Roller', 0x5a6a7a, .5, .5), door)
    box('roller_box', (6.4, .6, .6), (0, Y0, 4.3), M_rust(), rt)
    # hero chair with ropes under the bulb
    ch = node('chair', rt, (0, 0, 0))
    cm = mat('WP_Chair', 0x4a3a2a, 0, .7, tex='wood_dark_col.jpg')
    rbox('chair_seat', (.45, .45, .04), (0, 0, .46), cm, ch, .01)
    rbox('chair_back', (.45, .04, .5), (0, .22, .75), cm, ch, .01)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'chair_l{sx}{sy}', (sx * .19, sy * .19, 0), (sx * .19, sy * .19, .45), .02, cm, ch, 6)
    for k in range(2):
        tube(f'rope{k}', [(-.24, .19, .62 + k * .18), (-.12, .26, .64 + k * .18), (.12, .26, .64 + k * .18), (.24, .19, .62 + k * .18)], .013, mat('WP_Rope', 0xb8a070, 0, .9), ch, 6)
    for s in (-1, 1): tube(f'rope_leg{s}', [(s * .19, -.19, .2), (s * .24, -.19, .22), (s * .24, -.15, .22)], .012, mat('WP_Rope', 0xb8a070, 0, .9), ch, 6)
    rope_end = tube('rope_tail', [(.24, .2, .62), (.35, .1, .35), (.45, -.1, .02), (.9, -.3, .01)], .012, mat('WP_Rope', 0xb8a070, 0, .9), ch, 6)
    bulb = node('bulb', rt, (0, 0, H + .6))
    stick('bulb_wire', (0, 0, 0), (0, 0, -3.8), .005, M_blackmatte(), bulb, 4)
    lathe('bulb_shade', [(0, .12), (.03, .12), (.25, 0), (.26, -.01)], (0, 0, -3.95), mat('WP_Shade', 0x3a4a3a, .4, .5), bulb, 24, close_bot=False)
    lit = node('bulb_lit', bulb)
    sphere('bulb_m', .05, (0, 0, -3.95), glow('WP_Bulb', 0xffd8a0, 120), lit, 12, 8)
    # pallets, drums, crates, forklift, tarp car, chains
    r = random.Random(5)
    for k in range(6):
        x = X0 + 1.5 + (k % 3) * 1.4; y = Y1 - 1.5 - (k // 3) * 1.3
        for j in range(r.randint(2, 5)):
            g = node(f'pallet{k}_{j}', rt, (x, y, j * .15), (0, 0, r.uniform(-.1, .1)))
            for i in range(5): box(f'pallet_slat{k}_{j}_{i}', (1.2, .14, .02), (0, -.4 + i * .2, .14), mat('WP_Pallet', 0xb89a6a, 0, .8, tex='wood_pine_col.jpg'), g)
            for i in range(3): box(f'pallet_block{k}_{j}_{i}', (1.2, .1, .12), (0, -.4 + i * .4, .06), mat('WP_Pallet', 0xb89a6a, 0, .8, tex='wood_pine_col.jpg'), g)
    for k in range(9):
        x = X1 - 2 + (k % 3) * .62 - 1.0; y = -4 + (k // 3) * .62
        col = r.choice((0x2a4a8a, 0x8a2a2a, 0x3a5a3a, 0x8a6a2a))
        lathe(f'drum{k}', [(0, 0), (.29, 0), (.3, .05), (.29, .1), (.29, .78), (.3, .83), (.29, .88), (0, .88)], (x, y, 0), mat(f'WP_Drum{col:06x}', col, .4, .6, ntex='concrete_nrm.jpg', nstr=.8), rt, 24) if k != 4 else None
    lathe('drum_tipped', [(0, 0), (.29, 0), (.3, .05), (.29, .1), (.29, .78), (.3, .83), (.29, .88), (0, .88)], (X1 - 4.5, -2.0, .3), mat('WP_DrumTip', 0x8a2a2a, .4, .6), rt, 24).rotation_euler = (PI / 2, 0, .6)
    for k in range(5): rbox(f'crate{k}', (.8, .8, .7), (-8 + k * .9, -5 + (k % 2) * .3, .35 + (k == 2) * .7), mat('WP_Crate', 0xb89a6a, 0, .8, tex='wood_pine_col.jpg'), rt, .02, rot=(0, 0, r.uniform(-.3, .3)))
    fk = node('forklift', rt, (6, 3.5, 0), (0, 0, -.6))
    rbox('fk_body', (1.1, 1.8, .9), (0, .3, .65), mat('WP_Fork', 0xd8a020, .3, .5), fk, .05)
    rbox('fk_seat', (.5, .5, .1), (0, .4, 1.15), M_blackmatte(), fk, .03)
    for x in (-.45, .45): stick(f'fk_post{x}', (x, -.1, 1.1), (x, .9, 2.2), .04, M_blackmatte(), fk, 8)
    box('fk_roof', (1.1, 1.2, .05), (0, .35, 2.2), M_blackmatte(), fk)
    for x in (-.35, .35): box(f'fk_mast{x}', (.1, .1, 2.2), (x, -.65, 1.1), M_blackmatte(), fk)
    for x in (-.3, .3): box(f'fk_fork{x}', (.1, 1.0, .05), (x, -1.15, .1), M_satin(), fk)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'fk_wheel{sx}{sy}', .25, .2, (sx * .5, .3 + sy * .55, .25), M_blackmatte(), fk, 16, rot=(0, PI / 2, 0))
    sculpt('tarp_car', [E((-6, 2.5, .65), 1, (1.0, 2.3, .5)), E((-6, 2.8, 1.1), 1, (.8, 1.2, .35))], rt, mat('WP_Tarp', 0x3a5a7a, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=1.5), res=.05)
    box('gantry', (.25, 10, .3), (2.0, 0, H - .4), M_rust(), rt)
    chains = []
    for k in range(4):
        c = node(f'chain{k}', rt, (2.0, -3 + k * 2.0, H - .55))
        for i in range(30): torus(f'chain{k}_{i}', .025, .007, (0, 0, -i * .045), M_rust(), c, 8, 4).rotation_euler = (0, 0, (i % 2) * PI / 2)
        torus(f'hook{k}', .07, .015, (0, 0, -1.4), M_rust(), c, 16, 6).rotation_euler = (PI / 2, 0, 0)
        chains.append(c)
    D_ = 4.0
    clip(bulb, 'swing', 'rotation_euler', [(t, (.06 * math.sin(t * 2 * PI / 2.2), .03 * math.cos(t * 2 * PI / 2.5), 0)) for t in [i * .125 for i in range(33)]])
    for k, c in enumerate(chains):
        clip(c, 'swing', 'rotation_euler', [(t, (.05 * math.sin(t * 1.9 + k), .03 * math.cos(t * 1.4 + k), 0)) for t in [i * .25 for i in range(17)]])
    clip(lit, 'flicker', 'scale', [(t, OFF if t in (.5, .55, 1.8, 1.85, 1.95, 3.1) else (1, 1, 1)) for t in [round(i * .05, 2) for i in range(81)]])
    clip(door, 'open', 'location', [(0, (0, Y0, 0)), (.5, (0, Y0, 0)), (3.0, (0, Y0, 3.6)), (D_, (0, Y0, 3.6))])

# ================================================================ pier
def boat(name, parent, loc, rz, col, r):
    g = node(name, parent, loc, (0, 0, rz))
    hull = node(f'{name}_hull', g)
    lathe(f'{name}_hullm', [(0, -.1), (.9, 0), (1.25, .5), (1.3, .9), (0, .9)], (0, 0, 0), mat(f'WP_Hull{col:06x}', col, 0, .45, coat=.4), hull, 6).scale = (1, 3.2, 1)
    box(f'{name}_deck', (2.3, 6.5, .06), (0, 0, .88), mat('WP_Deck', 0xffffff, 0, .7, tex='wood_pine_col.jpg'), hull)
    rbox(f'{name}_cabin', (1.6, 1.8, 1.4), (0, .8, 1.6), mat('WP_Cabin', 0xf2f2ee, 0, .5), hull, .05)
    for s in (-1, 1): box(f'{name}_cabin_win{s}', (.02, 1.2, .5), (s * .81, .8, 1.9), mat('WP_CWin', 0x2a3a4a, .2, .05, coat=1), hull)
    stick(f'{name}_mast', (0, .8, 2.3), (0, .8, 5.0), .05, mat('WP_Mast', 0xf2f2ee, .3, .4), hull, 8)
    stick(f'{name}_boom', (0, .8, 3.0), (0, -2.0, 2.2), .04, mat('WP_Mast', 0xf2f2ee, .3, .4), hull, 8)
    flag = node(f'{name}_flag', hull, (0, .8, 4.8))
    box(f'{name}_flag_m', (.01, .6, .4), (0, -.3, -.2), mat(f'WP_Flag{col:06x}', r.choice((0xd82a2a, 0x2a6ad8, 0xf0c020)), 0, .6, double=True), flag)
    for k in range(4): sphere(f'{name}_buoy{k}', .15, (1.25, -2 + k * 1.2, .7), mat('WP_Buoy', 0xe86a1a, 0, .4), hull, 12, 8, (1, 1, 1.4))
    sculpt(f'{name}_net', [E((0, -2.2, 1.05), 1, (.7, .9, .2))], hull, mat('WP_Net', 0x3a8a6a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=2), res=.04)
    return hull, flag

def pier(rt):
    sea = water_grid('sea', rt, 400, 400, 60, 0)
    sea.location = (0, 0, -.6); uv_box(sea, 6)
    sea.data.materials.clear(); sea.data.materials.append(mat('WP_Sea', 0x0e2a3a, 0, .04, coat=1, ntex='water_nrm.jpg', nstr=.6))
    uv_box(box('land', (200, 60, 2.0), (0, -60, -.5), mat('WP_Land', 0xa89a7a, 0, .9, tex='concrete_col.jpg'), rt), 6)
    uv_box(box('pier_deck', (6, 60, 1.6), (0, 0, -.2), mat('WP_Pier', 0xb8b4ac, 0, .8, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=1.0), rt), 3)
    box('pier_edge_l', (.3, 60, .3), (-3.0, 0, .75), mat('WP_Edge', 0xe8e4dc, 0, .7, tex='concrete_col.jpg'), rt)
    box('pier_edge_r', (.3, 60, .3), (3.0, 0, .75), mat('WP_Edge', 0xe8e4dc, 0, .7, tex='concrete_col.jpg'), rt)
    for k in range(10):
        y = -25 + k * 5.5
        for s in (-1, 1):
            lathe(f'bollard{k}{s}', [(0, 0), (.18, 0), (.15, .3), (.22, .38), (.22, .45), (0, .45)], (s * 2.5, y, .6), mat('WP_Bollard', 0x2a2a2c, .5, .5), rt, 16)
    for k, (y, s) in enumerate(((-12, 1), (-1, 1), (10, -1))):
        tube(f'mooring{k}', [(s * 2.5, y, 1.0), (s * 3.3, y + .4, .7), (s * 4.3, y + 1.0, .9)], .02, mat('WP_Rope', 0xb8a070, 0, .9), rt, 6)
    # lighthouse at the end
    lh = node('lighthouse', rt, (0, 31, .6))
    cyl('lh_base', 2.0, 1.0, (0, 0, 0), mat('WP_Conc', 0xb8b4ac, 0, .8, tex='concrete_col.jpg'), lh, 32)
    lathe('lh_tower', [(0, 1.0), (1.2, 1.0), (.8, 9.0), (0, 9.0)], (0, 0, 0), mat('WP_LH', 0xd82a2a, 0, .4, coat=.4), lh, 32)
    for z in (3.5, 6.5): lathe(f'lh_band{z}', [(1.02 - (z - 1) * .05 + .01, z), (1.02 - (z - 1) * .05 + .02, z + .6), (0, z + .6), (0, z)], (0, 0, 0), mat('WP_LHWhite', 0xf4f4f0, 0, .4), lh, 32)
    cyl('lh_gallery', 1.1, .12, (0, 0, 9.0), mat('WP_Gallery', 0x2a2a2c, .5, .4), lh, 32)
    beam_n = node('lh_beam', lh, (0, 0, 9.6))
    cyl('lh_lamp_glass', .55, .9, (0, 0, -.45), mat('WP_LampGlass', 0xfff4d0, 0, .05, emit=0xfff0c0, emit_s=8, alpha=.8), lh, 24)
    lathe('lh_cap', [(0, .9), (.7, .4), (.65, .35), (0, .85)], (0, 0, 9.6), mat('WP_LHRed', 0xd82a2a, 0, .4), lh, 24)
    lathe('lh_beam_cone', [(0, 0), (.15, 0), (2.5, 30), (0, 30)], (0, 0, 0), mat('WP_Beam', 0xfff4d0, 0, .5, emit=0xfff0c0, emit_s=.4, alpha=.05, double=True), beam_n, 24, close_top=False).rotation_euler = (PI / 2, 0, 0)
    # tetrapods along the right breakwater
    r = random.Random(4)
    for k in range(26):
        x = 4.0 + r.uniform(0, 2.5); y = -26 + k * 2.1 + r.uniform(-.5, .5)
        g = node(f'tetra{k}', rt, (x, y, -.3 + r.uniform(0, .6)), (r.uniform(0, 3), r.uniform(0, 3), r.uniform(0, 3)))
        tm = mat('WP_Tetra', 0xb0aca4, 0, .9, tex='concrete_col.jpg')
        for i in range(4):
            a = [(0, 0, 1), (.94, 0, -.33), (-.47, .82, -.33), (-.47, -.82, -.33)][i]
            stick(f'tetra{k}_{i}', (0, 0, 0), (a[0] * .9, a[1] * .9, a[2] * .9), .28, tm, g, 8)
    # boats
    bobs = []; flags = []
    for k, (x, y, rz, col) in enumerate(((-5.5, -14, .05, 0x2a6ad8), (-5.8, -3, -.04, 0xe8e4dc), (-5.4, 8, .02, 0x3a8a5a), (6.8, 18, PI + .1, 0xd8c040))):
        h, f = boat(f'boat{k}', rt, (x, y, -.6), rz, col, r); bobs.append(h); flags.append(f)
    # crates, nets, bench, lamps
    for k in range(6): rbox(f'fishcrate{k}', (.6, .4, .25), (1.6 + (k % 2) * .62, -20 + (k // 2) * .42, .73 + 0), mat(f'WP_FCrate{k % 3}', [0x2a6ad8, 0xe8701a, 0x3a8a5a][k % 3], 0, .5), rt, .02)
    sculpt('net_pile', [E((1.8, -16, .75), 1, (.8, .6, .25))], rt, mat('WP_Net', 0x3a8a6a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=2), res=.04)
    g = node('bench', rt, (-1.8, 4, .6), (0, 0, -PI / 2))
    for j in range(4): rbox(f'bench_slat{j}', (1.6, .1, .04), (0, -.15 + j * .11, .45), mat('WP_Bench', 0xffffff, 0, .5, tex='wood_pine_col.jpg'), g, .01)
    for sx in (-1, 1): box(f'bench_leg{sx}', (.06, .5, .45), (sx * .7, .05, .22), mat('WP_Pole', 0x3a3e42, .6, .4), g)
    lamps = []
    for k in range(5):
        y = -22 + k * 11
        stick(f'lamp_post{k}', (2.6, y, .6), (2.6, y, 5.0), .07, mat('WP_Pole', 0x3a3e42, .6, .4), rt, 10)
        lit = node(f'lamp_lit{k}', rt); sphere(f'lamp_globe{k}', .22, (2.6, y, 5.15), glow('WP_Globe', 0xffe0b0, 14), lit, 16, 10); lamps.append(lit)
    # sky + hills
    skm = mat('WP_SunsetSky', 0xffffff, 0, 1, tex=_tex('wp_sky.jpg', (1024, 280), lambda im, d: ([d.line([(0, y), (1024, y)], fill=(int(60 + 190 * y / 280), int(70 + 90 * y / 280), int(140 - 60 * y / 280))) for y in range(280)], d.ellipse([560, 200, 640, 280], fill=(255, 210, 140))) and None), emit_tex=True, emit=0xffffff, emit_s=1.0)
    skm2 = mat('WP_SunsetSky2', 0xffffff, 0, 1, tex=_tex('wp_sky2.jpg', (1024, 280), lambda im, d: [d.line([(0, y), (1024, y)], fill=(int(60 + 190 * y / 280), int(70 + 90 * y / 280), int(140 - 60 * y / 280))) for y in range(280)] and None), emit_tex=True, emit=0xffffff, emit_s=1.0)
    for k, (loc, rz) in enumerate((((0, 900, 300), PI), ((-900, 0, 300), -PI / 2), ((900, 0, 300), PI / 2), ((0, -900, 300), 0))):
        plane_uv(f'sky{k}', 1810, 1000, loc, skm if k == 0 else skm2, rt, rot=(0, 0, rz))
    D_ = 4.0
    for k, h in enumerate(bobs):
        clip(h, 'bob', 'location', [(t, (0, 0, .08 * math.sin(t * 2 * PI / 2.0 + k))) for t in [i * .25 for i in range(17)]])
    for k, f in enumerate(flags):
        clip(f, 'bob', 'rotation_euler', [(t, (0, 0, .4 * math.sin(t * 3.0 + k))) for t in [i * .25 for i in range(17)]])
    clip(sea, 'ripple', 'location', [(0, (0, 0, -.6)), (D_, (0, -1.5, -.6))], linear=True)
    for n in lamps: clip(n, 'illuminate', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(beam_n, 'illuminate', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 2 * PI))], linear=True)

warehouse.keep_origin = True
pier.keep_origin = True
ASSETS = {'ka_set_warehouse': warehouse, 'ka_set_pier': pier}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
