"""Outdoor sets: a high-school front gate in spring, and a country road through rice paddies.
ka_set_school_gate: KURO 고등학교 정문 (about 40 x 30 m): stone gate pillars with the school name plate, a sliding steel
  gate, railings, a guard booth, cherry trees in bloom, a four-storey school block with a clock, a flag pole, a
  crosswalk and speed bump, street lamps and a graduation banner.  Clips: 'gate' (sliding gate opens), 'petals'
  (blossom petals drift down), 'illuminate' (street lamps on).
ka_set_paddy_road: a two-lane country road through flooded rice paddies (about 80 x 60 m): asphalt with a yellow centre
  line, rows of young rice, field ridges, wooden utility poles with sagging wires, a village bus shelter with a bench and
  a route sign, a stone wall, a zelkova tree, low mountains behind.  Clips: 'wind' (rice and the tree sway).
All names fictional (KURO).  run: python3 a_set_gate_paddy.py [name ...]"""
import sys, os, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import plant
from a_set_platform_board import sign, glow, tile_tex
from a_set_beach_summit import noise2, grid_mesh, pine

PI = math.pi
OFF = (.001, .001, .001)

def blossom_tree(name, parent, loc, h=5.0, seed=0):
    r = random.Random(seed); g = node(name, parent, loc)
    bark = mat('SG_Bark', 0x3a2a22, 0, .9, ntex='concrete_nrm.jpg', nstr=.8)
    stick(f'{name}_trunk', (0, 0, 0), (.1, 0, h * .45), .16, bark, g, 10)
    pink = [mat(f'SG_Bloom{k}', c, 0, .8) for k, c in enumerate((0xf4c8d4, 0xf8dce4, 0xeeb4c6))]
    for b in range(5):
        a = b * 2 * PI / 5 + r.uniform(-.3, .3); L = r.uniform(1.4, 2.2)
        e = (.1 + L * math.cos(a), L * math.sin(a), h * .45 + r.uniform(.8, 1.6))
        stick(f'{name}_br{b}', (.1, 0, h * .45), e, .07, bark, g, 8)
        for q in range(7):
            sphere(f'{name}_cl{b}_{q}', r.uniform(.5, .85), (e[0] + r.uniform(-.7, .7), e[1] + r.uniform(-.7, .7), e[2] + r.uniform(-.3, .6)), pink[q % 3], g, 10, 7)
    for q in range(6):
        sphere(f'{name}_top{q}', r.uniform(.7, 1.0), (r.uniform(-.8, .8), r.uniform(-.8, .8), h * .45 + 1.6 + r.uniform(0, .7)), pink[q % 3], g, 10, 7)
    return g

def school_gate(rt):
    box('ground', (60, 50, .1), (0, 0, -.05), mat('SG_Asphalt', 0x4a4a4c, 0, .85, ntex='asphalt_nrm.jpg', nstr=.6), rt)
    pav = mat('SG_Paver', 0xffffff, 0, .7, tex=_tex('sg_paver.jpg', (512, 512), tile_tex((190, 170, 150), (130, 115, 100), 8)))
    box('campus', (60, 30, .12), (0, 13, .0), pav, rt); uv_box(rt.children[-1], 3.0)
    box('sidewalk', (60, 3, .15), (0, -3.5, .0), mat('SG_Walk', 0xb8b4ac, 0, .8, ntex='concrete_nrm.jpg', nstr=.5), rt)
    for q in range(8): box(f'zebra{q}', (.5, 6, .01), (-6 + q * 1.0, -9, .005), mat('SG_Paint', 0xf2f2ee, 0, .6), rt)
    box('bump', (8, .5, .06), (0, -5.6, .03), mat('SG_Bump', 0xf0c020, 0, .6), rt)
    stone = mat('SG_Stone', 0x8a8478, 0, .85, ntex='concrete_nrm.jpg', nstr=1.0)
    for sx in (-1, 1):
        box(f'pillar{sx}', (1.2, 1.2, 3.2), (sx * 5.0, -2.0, 1.6), stone, rt)
        box(f'pillar_cap{sx}', (1.4, 1.4, .2), (sx * 5.0, -2.0, 3.3), mat('SG_Cap', 0x5a5a58, 0, .7), rt)
    box('nameplate_bg', (.6, .06, 2.2), (-5.0, -2.63, 1.8), mat('SG_Brass', 0x2a2a28, .6, .4), rt)
    sign('sg_name', ['K', 'U', 'R', 'O', '고', '등', '학', '교'], .5, 2.1, (-5.0, -2.665, 1.8), (40, 40, 38), (230, 200, 120), rt, res=(200, 840), emit=0)
    # sliding gate (moves +x)
    gate = node('gate', rt, (0, -2.0, 0))
    for q in range(17):
        stick(f'gate_bar{q}', (-4.2 + q * .5, 0, .1), (-4.2 + q * .5, 0, 1.6), .025, mat('SG_Gate', 0x2a3a5a, .6, .4), gate, 8)
    for z in (.15, 1.55): stick(f'gate_rail{z}', (-4.3, 0, z), (4.3, 0, z), .035, mat('SG_Gate', 0x2a3a5a, .6, .4), gate, 8)
    for q in range(4): cyl(f'gate_wheel{q}', .08, .05, (-3.6 + q * 2.4, 0, .08), M_blackmatte(), gate, 12, rot=(PI / 2, 0, 0))
    # fence along the street
    for sx in (-1, 1):
        for q in range(14):
            x = sx * (6.2 + q * 1.5)
            stick(f'fence_post{sx}{q}', (x, -2.0, 0), (x, -2.0, 1.8), .04, mat('SG_Fence', 0x2a3a5a, .6, .4), rt, 6)
            for k in range(5): stick(f'fence_bar{sx}{q}{k}', (x + sx * .25 * k, -2.0, .2), (x + sx * .25 * k, -2.0, 1.7), .012, mat('SG_Fence', 0x2a3a5a, .6, .4), rt, 4)
        stick(f'fence_rail{sx}', (sx * 6.2, -2.0, 1.7), (sx * 27.0, -2.0, 1.7), .025, mat('SG_Fence', 0x2a3a5a, .6, .4), rt, 6)
        box(f'fence_curb{sx}', (21, .4, .3), (sx * 16.5, -2.0, .15), stone, rt)
    # guard booth
    gb = node('booth', rt, (7.5, 0, 0))
    box('gb_body', (2.2, 2.2, 2.5), (0, 0, 1.25), mat('SG_Booth', 0xe8e4dc, 0, .6), gb)
    box('gb_win', (1.6, .02, 1.0), (0, -1.11, 1.6), mat('SG_Glass', 0x9ab4c8, .3, .05, coat=1), gb)
    box('gb_roof', (2.6, 2.6, .15), (0, 0, 2.6), mat('SG_Cap', 0x5a5a58, 0, .7), gb)
    sign('sg_booth', ['수위실'], .8, .25, (0, -1.115, 2.25), (230, 226, 220), (30, 50, 90), gb, res=(320, 100), emit=0)
    # school block
    sb = node('school', rt, (0, 22, 0))
    box('sb_body', (36, 12, 15), (0, 0, 7.5), mat('SG_SchoolWall', 0xe8dcc8, 0, .8, ntex='concrete_nrm.jpg', nstr=.4), sb)
    for fl in range(4):
        z = 2.0 + fl * 3.4
        for q in range(16):
            x = -16.5 + q * 2.2
            if abs(x) < 2: continue
            box(f'sb_win{fl}_{q}', (1.6, .05, 1.6), (x, -6.02, z + .4), mat('SG_SWin', 0x5a7a90, .3, .08, coat=1), sb)
            box(f'sb_sill{fl}_{q}', (1.7, .15, .06), (x, -6.07, z - .42), mat('SG_Sill', 0xd0c8b8, 0, .6), sb)
    box('sb_door', (3.4, .1, 2.6), (0, -6.05, 1.3), mat('SG_SGlass', 0x40505a, .3, .1, coat=1), sb)
    box('sb_canopy', (5.0, 2.0, .2), (0, -7.0, 2.9), mat('SG_Cap', 0x5a5a58, 0, .7), sb)
    ck = node('sb_clock', sb, (0, -6.08, 12.5))
    cyl('sbc_face', .9, .08, (0, 0, 0), mat('SG_Clock', 0xf8f8f4, 0, .4), ck, 32, rot=(PI / 2, 0, 0))
    torus('sbc_rim', .9, .05, (0, -.04, 0), M_satin(), ck, 32, 8, rot=(PI / 2, 0, 0))
    stick('sbc_h', (0, -.06, 0), (.3, -.06, .35), .03, M_blackmatte(), ck, 4); stick('sbc_m', (0, -.07, 0), (-.1, -.07, .7), .02, M_blackmatte(), ck, 4)
    sign('sg_school', ['KURO 고등학교'], 8.0, 1.2, (0, -6.08, 10.6), (232, 220, 200), (40, 60, 110), sb, res=(1400, 210), emit=0)
    sign('sg_banner', ['축 졸업  제38회 졸업식'], 9.0, 1.0, (0, -6.1, 8.6), (200, 30, 40), (255, 240, 200), sb, res=(1400, 156), emit=0)
    stick('flag_pole', (-12, 12, 0), (-12, 12, 10), .06, M_satin(), rt, 10)
    box('flag', (1.8, .02, 1.2), (-11.05, 12, 9.3), mat('SG_Flag', 0x2a4aa0, 0, .8, double=True), rt)
    trees = []
    for k, (x, y) in enumerate(((-9, 3), (-15, 4), (-21, 3), (9, 4), (15, 3), (21, 4), (-12, -4.5), (12, -4.5))):
        trees.append(blossom_tree(f'cherry{k}', rt, (x, y, 0), 5.2 + (k % 3) * .4, seed=k))
    petals = node('petals', rt)
    r = random.Random(5); P_ = []
    for q in range(60):
        p0 = (r.uniform(-14, 14), r.uniform(-6, 6), r.uniform(2, 7))
        P_.append(sphere(f'petal{q}', .04, p0, mat('SG_Bloom1', 0xf8dce4, 0, .8), petals, 6, 4, scale=(1, 1, .2)))
    lamps = node('lamp_lights', rt)
    for k, x in enumerate((-14, 14)):
        stick(f'lamp_post{k}', (x, -4.6, 0), (x, -4.6, 5.0), .07, mat('SG_LampPost', 0x3a3a3e, .5, .4), rt, 8)
        stick(f'lamp_arm{k}', (x, -4.6, 5.0), (x, -5.6, 5.2), .05, mat('SG_LampPost', 0x3a3a3e, .5, .4), rt, 8)
        box(f'lamp_head{k}', (.4, .7, .12), (x, -5.7, 5.15), mat('SG_LampPost', 0x3a3a3e, .5, .4), rt)
        box(f'lamp_glow{k}', (.32, .6, .02), (x, -5.7, 5.08), glow('SG_Lamp', 0xffe0b0, 20), lamps)
    lamps.scale = OFF
    D_ = 4.0
    p = tuple(gate.location)
    clip(gate, 'gate', 'location', [(0, p), (.3, p), (3.5, (p[0] + 7.5, p[1], p[2])), (D_, (p[0] + 7.5, p[1], p[2]))])
    gate.location = p
    for q, pt in enumerate(P_):
        x0, y0, z0 = pt.location
        keys = [(t, (x0 + .6 * math.sin(t * 1.3 + q) + t * .4, y0 + .3 * math.cos(t + q), max(.02, z0 - t * (z0 / 4.2)))) for t in [i * .5 for i in range(9)]]
        clip(pt, 'petals', 'location', keys)
        pt.location = (x0, y0, z0)
    clip(lamps, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

def tufts(name, pts, m, parent, r_top=.13, h=.42, n=7):
    """one mesh of many rice tufts: inverted cones of blades with a little random lean"""
    import bpy
    V, F = [], []
    rr = random.Random(len(pts))
    for (x, y, z) in pts:
        b = len(V); hh = h * rr.uniform(.8, 1.15); lx, ly = rr.uniform(-.04, .04), rr.uniform(-.04, .04)
        for i in range(n):
            a = i * 2 * PI / n + rr.uniform(-.3, .3); rt_ = r_top * rr.uniform(.6, 1.3); hb = hh * rr.uniform(.75, 1.1)
            px, py = -math.sin(a) * .012, math.cos(a) * .012
            mx, my, mz = x + lx * .5 + rt_ * .45 * math.cos(a), y + ly * .5 + rt_ * .45 * math.sin(a), z + hb * .6
            b = len(V)
            V += [(x + px, y + py, z), (x - px, y - py, z), (mx - px * .8, my - py * .8, mz), (mx + px * .8, my + py * .8, mz),
                  (x + lx + rt_ * math.cos(a), y + ly + rt_ * math.sin(a), z + hb)]
            F += [(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 4)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); ob.parent = parent
    me.materials.append(m)
    for pl in me.polygons: pl.use_smooth = True
    return ob

def paddy_road(rt):
    # mountains behind (+y)
    xs = np.linspace(-120, 120, 61); ys = np.linspace(40, 140, 26)
    N = noise2(61, 26, 3, 4)
    Z = np.zeros((26, 61))
    for j, y in enumerate(ys):
        Z[j] = np.clip((y - 45) / 40, 0, 1) * (14 + 30 * N[j]) + 0
    grid_mesh('mountains', xs, ys, Z, mat('PD_Mtn', 0x3a5a34, 0, .9), rt)
    box('field_base', (240, 90, .1), (0, -5, -.35), mat('PD_Mud', 0x5a4a34, 0, .95), rt)
    water = mat('PD_Water', 0x6a8a8a, .2, .05, coat=1)
    rice = mat('PD_Rice', 0x5a9a30, 0, .8, double=True)
    ridge = mat('PD_Ridge', 0x6a7a3a, 0, .9, ntex='concrete_nrm.jpg', nstr=.6)
    rows = node('rice', rt)
    for side in (-1, 1):
        for k in range(3):
            cx = side * (14 + k * 20); 
            box(f'paddy_water{side}{k}', (18, 50, .05), (cx, 2, -.2), water, rt)
            for ry in range(-10, 12, 3): box(f'ridge{side}{k}{ry}', (18.6, .4, .3), (cx, ry * 2.3, -.12), ridge, rt) if ry in (-10, 11) else None
            box(f'ridge_x{side}{k}', (.5, 50, .3), (cx - side * 9.2, 2, -.12), ridge, rt)
            tufts(f'rice{side}{k}', [(cx - 8.4 + c * .9 + random.Random(q * 31 + c).uniform(-.08, .08), -22 + q * .9, -.18) for q in range(50) for c in range(19)], rice, rows)
    box('road', (8, 200, .1), (0, 0, -.05), mat('PD_Asphalt', 0x3a3a3c, 0, .85, ntex='asphalt_nrm.jpg', nstr=.6), rt)
    for q in range(40): box(f'cline{q}', (.12, 3.0, .01), (0, -95 + q * 5, .005), mat('PD_Yellow', 0xf0c020, 0, .6), rt)
    for sx in (-1, 1): box(f'edge{sx}', (.12, 200, .01), (sx * 3.7, 0, .005), mat('PD_White', 0xf2f2ee, 0, .6), rt)
    for sx in (-1, 1): box(f'shoulder{sx}', (1.5, 200, .15), (sx * 4.7, 0, -.1), mat('PD_Gravel', 0x8a8274, 0, .9, ntex='concrete_nrm.jpg', nstr=1), rt)
    # utility poles and wires on the left verge
    poles = []
    for q in range(8):
        y = -40 + q * 14
        stick(f'pole{q}', (-5.5, y, -.1), (-5.5, y, 8.5), .14, mat('PD_Pole', 0x6a5a48, 0, .9), rt, 8)
        box(f'cross{q}', (1.8, .12, .12), (-5.5, y, 8.0), mat('PD_Pole', 0x6a5a48, 0, .9), rt)
        poles.append(y)
    for k, dx in enumerate((-.8, 0, .8)):
        for q in range(7):
            y0, y1 = poles[q], poles[q + 1]
            pts = [(-5.5 + dx, y0 + (y1 - y0) * t / 6, 8.08 - .5 * math.sin(PI * t / 6)) for t in range(7)]
            for i in range(6): stick(f'wire{k}{q}{i}', pts[i], pts[i + 1], .008, M_blackmatte(), rt, 4)
    # bus shelter on the right verge
    bs = node('shelter', rt, (6.2, 4, 0), (0, 0, PI / 2))
    box('bs_back', (3.0, .1, 2.4), (0, .7, 1.2), mat('PD_Shelter', 0x3a6a9a, .3, .5), bs)
    box('bs_roof', (3.4, 1.8, .1), (0, .1, 2.5), mat('PD_ShRoof', 0x2a3a4a, .3, .5), bs)
    for sx in (-1, 1): box(f'bs_side{sx}', (.08, 1.4, 2.4), (sx * 1.5, .1, 1.2), mat('PD_ShGlass', 0xffffff, 0, .05, transm=1, alpha=.3), bs)
    box('bs_bench', (2.4, .4, .06), (0, .4, .45), M_walnut(), bs)
    for sx in (-1, 1): box(f'bs_leg{sx}', (.06, .35, .44), (sx * 1.0, .4, .22), M_satin(), bs)
    sign('pd_village', ['KURO리 정류장', '읍내 ↔ KURO리  하루 6회'], 2.4, .5, (0, .64, 1.9), (240, 240, 236), (30, 50, 90), bs, res=(960, 200), emit=0)
    stick('stop_pole', (5.6, 1.8, 0), (5.6, 1.8, 2.6), .04, M_satin(), rt, 8)
    cyl('stop_sign', .3, .03, (5.6, 1.8, 2.7), mat('PD_StopSign', 0x2a6ad8, 0, .4), rt, 20, rot=(0, PI / 2, 0))
    # stone wall + zelkova tree
    for q in range(20):
        r = random.Random(q)
        sphere(f'stone{q}', r.uniform(.25, .4), (8.5, -10 + q * .6, .2 + .15 * (q % 2)), mat('PD_Stone', 0x8a8478, 0, .9, ntex='concrete_nrm.jpg', nstr=1), rt, 8, 6, scale=(1, 1.2, .7))
    tree = node('zelkova', rt, (9.5, 14, 0))
    stick('zk_trunk', (0, 0, 0), (0, 0, 4.5), .45, mat('PD_Bark', 0x4a3a2e, 0, .9, ntex='concrete_nrm.jpg', nstr=1), tree, 12)
    crown = node('zk_crown', tree, (0, 0, 4.5))
    r = random.Random(7)
    for q in range(16):
        sphere(f'zk_leaf{q}', r.uniform(1.6, 2.4), (r.uniform(-3, 3), r.uniform(-3, 3), r.uniform(.8, 3.6)), mat(f'PD_Leaf{q % 3}', (0x3a6a2a, 0x4a7a32, 0x2e5a24)[q % 3], 0, .85), crown, 10, 8)
    for q in range(4):
        a = q * PI / 2
        stick(f'zk_br{q}', (0, 0, 0), (2.4 * math.cos(a), 2.4 * math.sin(a), 2.0), .2, mat('PD_Bark', 0x4a3a2e, 0, .9), crown, 8)
    D_ = 4.0
    clip(rows, 'wind', 'rotation_euler', [(t, (.012 * math.sin(t * 2.2), .008 * math.sin(t * 1.7), 0)) for t in [i * .25 for i in range(17)]])
    clip(crown, 'wind', 'rotation_euler', [(t, (.03 * math.sin(t * 1.3), .02 * math.sin(t * 1.1 + 1), 0)) for t in [i * .25 for i in range(17)]])
    return rt

for f in (school_gate, paddy_road): f.keep_origin = True
ASSETS = {'ka_set_school_gate': school_gate, 'ka_set_paddy_road': paddy_road}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
