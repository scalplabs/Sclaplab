"""Outdoor sets for scenes by the sea and in the mountains.
ka_set_beach: a Korean east-coast beach (about 80 x 60 m): rolling sand dunes, a wet-sand band and foam line, the sea
  with waves out to the horizon, a wooden boardwalk with benches and lamps, a lifeguard tower, beach umbrellas with
  loungers and towels, a row of pine trees behind the dunes, rocks at one end and a distant lighthouse.
  Clips: 'waves' (sea surface and foam move), 'illuminate' (boardwalk lamps).
ka_set_summit: a mountain summit (about 60 x 60 m of terrain): a rocky peak with a stone summit marker, a wooden viewing
  deck with rails and a bench, a trail of timber steps with rope rails, wind-bent pines, boulders, layered ridges fading
  into haze and a flag.  Clip: 'wind' (flag waves).
All names fictional (KURO).  run: python3 a_set_beach_summit.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd36 import plane_uv
from a_set_platform_board import sign, glow

PI = math.pi
OFF = (.001, .001, .001)

def noise2(nx, ny, seed, octaves=4):
    r = np.random.RandomState(seed); out = np.zeros((ny, nx))
    for o in range(octaves):
        f = 2 ** o; g = r.rand(f * 2 + 2, f * 2 + 2)
        ys = np.linspace(0, f * 2, ny); xs = np.linspace(0, f * 2, nx)
        yi = ys.astype(int); xi = xs.astype(int); ty = ys - yi; tx = xs - xi
        ty = ty * ty * (3 - 2 * ty); tx = tx * tx * (3 - 2 * tx)
        a = g[np.ix_(yi, xi)]; b = g[np.ix_(yi, xi + 1)]; c = g[np.ix_(yi + 1, xi)]; d = g[np.ix_(yi + 1, xi + 1)]
        v = (a * (1 - tx) + b * tx) * (1 - ty[:, None]) + (c * (1 - tx) + d * tx) * ty[:, None]
        out += v / (2 ** o)
    return out / out.max()

def grid_mesh(name, xs, ys, Z, m, parent, smooth=True):
    nx, ny = len(xs), len(ys)
    verts = [(float(xs[i]), float(ys[j]), float(Z[j, i])) for j in range(ny) for i in range(nx)]
    faces = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    uv = me.uv_layers.new()
    for p in me.polygons:
        p.use_smooth = smooth
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index; uv.data[li].uv = (verts[vi][0] / 6, verts[vi][1] / 6)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.parent = parent; o.data.materials.append(m)
    return o

def pine(name, parent, loc, h, lean=0.0, m_leaf=None):
    g = node(name, parent, loc, (lean, 0, 0))
    stick(f'{name}_trunk', (0, 0, 0), (0, 0, h * .7), .02 + h * .02, mat('BS_Bark', 0x5a4030, 0, .9), g, 8)
    ml = m_leaf or mat('BS_Pine', 0x2e5032, 0, .85)
    for k in range(4):
        z = h * (.3 + k * .16); r = h * (.3 - k * .06)
        lathe(f'{name}_crown{k}', [(0, 0), (r, .05 * h), (r * .9, .08 * h), (0, .32 * h)], ((k % 2 - .5) * .08 * h, 0, z), ml, g, 12)
    return g

def beach(rt):
    xs = np.linspace(-40, 40, 121); ys = np.linspace(-10, 30, 61)
    N = noise2(len(xs), len(ys), 3)
    Z = np.zeros((len(ys), len(xs)))
    for j, y in enumerate(ys):
        base = np.clip((y - 0) / 30, 0, 1) ** 1.3 * 3.0 - .4 * (y < 0) * (-y / 10)
        Z[j] = base + N[j] * (.6 * np.clip(y / 20, 0, 1)) - .05
    sand = mat('BS_Sand', 0xffffff, 0, .9, tex='sand_col.jpg', ntex='sand_nrm.jpg', nstr=.8)
    grid_mesh('sand', xs, ys, Z, sand, rt)
    # sea: two wave grids swapped for motion
    sea_m = mat('BS_Sea', 0x2a6a8a, 0, .05, transm=.5, alpha=.92, coat=1)
    seas = []
    for v in range(2):
        sx = np.linspace(-120, 120, 121); sy = np.linspace(-200, -3, 81)
        SZ = np.zeros((len(sy), len(sx)))
        for j, y in enumerate(sy):
            SZ[j] = .18 * np.sin(sx * .35 + y * .25 + v * PI) + .1 * np.sin(sx * .9 - y * .6 + v * 1.7) - .1
        o = grid_mesh(f'sea{v}', sx, sy, SZ, sea_m, rt)
        if v: o.scale = OFF
        seas.append(o)
    foams = []
    for v in range(2):
        f = node(f'foam{v}', rt, (0, -3.2 - v * .6, 0))
        for k in range(30): box(f'foam{v}_{k}', (2.6 + (k % 3), .22, .02), (-39 + k * 2.7, (k % 2) * .3, -.08), mat('BS_Foam', 0xf4f8fa, 0, .5, alpha=.6), f)
        if v: f.scale = OFF
        foams.append(f)
    # boardwalk
    bw = node('boardwalk', rt, (0, 22, 0))
    wood = mat('BS_Deck', 0xffffff, 0, .6, tex='wood_pine_col.jpg')
    for k in range(70): box(f'plank{k}', (1.1, 3.0, .06), (-38 + k * 1.1, 0, 2.95), wood, bw)
    lamps = node('lamps', bw)
    for k in range(8):
        x = -35 + k * 10
        stick(f'lamp_post{k}', (x, 1.6, 2.95), (x, 1.6, 6.2), .06, M_blackmatte(), bw, 10)
        sphere(f'lamp{k}', .2, (x, 1.6, 6.3), glow('BS_Lamp', 0xffd8a0, 14), lamps, 12, 8)
        rbox(f'bench{k}', (1.6, .45, .08), (x + 3, 1.0, 3.42), wood, bw, .01)
    lamps.scale = OFF
    # pines behind
    for k in range(26): pine(f'pine{k}', rt, (-38 + k * 3 + random.Random(k).uniform(-1, 1), 27 + random.Random(k + 50).uniform(0, 2), 3.0), 7 + random.Random(k).uniform(-1.5, 2), random.Random(k).uniform(-.1, .1))
    # umbrellas + loungers
    cols = [(0xd82a2a, 0xf4f4f0), (0x2a6ad8, 0xf4f4f0), (0xf0c020, 0x2aa858)]
    for k in range(6):
        x = -14 + k * 5.5; y = 5 + (k % 2) * 3.5; z = float(np.interp(y, ys, Z[:, 60]))
        u = node(f'umbrella{k}', rt, (x, y, z))
        stick(f'um{k}_pole', (0, 0, -.3), (0, 0, 2.4), .025, M_satin(), u, 8)
        c1, c2 = cols[k % 3]
        lathe(f'um{k}_canopy', [(0, 2.5), (1.1, 2.1), (1.08, 2.08), (0, 2.46)], (0, 0, 0), mat(f'BS_Um{c1:06x}', c1, 0, .6, double=True), u, 32)
        lathe(f'um{k}_top', [(0, 2.52), (.45, 2.35), (.44, 2.34), (0, 2.5)], (0, 0, .005), mat(f'BS_Um{c2:06x}', c2, 0, .6, double=True), u, 32)
        for q in range(8): stick(f'um{k}_rib{q}', (0, 0, 2.46), (math.cos(q * PI / 4) * 1.08, math.sin(q * PI / 4) * 1.08, 2.07), .006, M_satin(), u, 4)
        for s in (-1, 1):
            lg = node(f'um{k}_lounger{s}', u, (s * .9, -.8, 0))
            rbox(f'um{k}_l{s}_bed', (.6, 1.7, .06), (0, 0, .3), mat('BS_Lounger', 0xf4f4f0, 0, .4), lg, .02)
            rbox(f'um{k}_l{s}_back', (.6, .6, .06), (0, .9, .5), mat('BS_Lounger', 0xf4f4f0, 0, .4), lg, .02, rot=(-.7, 0, 0))
            box(f'um{k}_l{s}_towel', (.55, 1.0, .01), (0, -.2, .34), mat(f'BS_Towel{k % 3}', (0xf05a8a, 0x2ab8d8, 0xf0a020)[k % 3], 0, .9), lg)
    # lifeguard tower
    lt = node('lifeguard', rt, (12, 3, float(np.interp(3, ys, Z[:, 90]))))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'lt_leg{sx}{sy}', (sx * .8, sy * .8, -.3), (sx * .6, sy * .6, 2.5), .06, mat('BS_LTWood', 0xf4f4f0, 0, .5), lt, 8)
    box('lt_floor', (1.6, 1.6, .1), (0, 0, 2.55), wood, lt)
    box('lt_cabin', (1.5, 1.4, 1.2), (0, .1, 3.2), mat('BS_LTCabin', 0xd82a2a, 0, .5), lt)
    box('lt_roof', (1.9, 1.9, .1), (0, 0, 3.9), mat('BS_LTRoof', 0xf4f4f0, 0, .5), lt)
    sign('lt_sign', ['안전요원'], 1.0, .3, (0, -.61, 3.4), (216, 42, 42), (255, 255, 255), lt, res=(500, 150), emit=0)
    # rocks + lighthouse
    for k in range(8): sphere(f'rock{k}', 1.0 + (k % 3) * .6, (34 + (k % 4) * 1.8, -4 + (k // 4) * 3, 0), mat('BS_Rock', 0x5a5650, 0, .8), rt, 10, 8, scale=(1.4, 1.0, .7))
    lh = node('lighthouse', rt, (60, -40, 0))
    for q in range(5): sphere(f'lh_rock{q}', 3 + q * .6, ((q - 2) * 2.5, (q % 2) * 2, -1), mat('BS_Rock', 0x5a5650, 0, .8), lh, 12, 8, scale=(1.3, 1.0, .6))
    lathe('lh_tower', [(0, 0), (2.0, 0), (1.4, 14), (0, 14)], (0, 0, 0), mat('BS_LHWhite', 0xf4f4f0, 0, .5), lh, 24)
    cyl('lh_top', 1.5, 2.0, (0, 0, 14), mat('BS_LHRed', 0xd82a2a, 0, .5), lh, 24)
    sphere('lh_light', .8, (0, 0, 15), glow('BS_LHLight', 0xfff0c0, 20), lh, 12, 8)
    D_ = 4.0
    clip(lamps, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for v, o in enumerate(seas):
        keys = [(t, (1, 1, 1) if (int(t * 2) % 2 == 0) == (v == 0) else OFF) for t in (0, .49, .5, .99, 1.0, 1.49, 1.5, 1.99, 2.0, 2.49, 2.5, 2.99, 3.0, 3.49, 3.5, 4.0)]
        clip(o, 'waves', 'scale', keys)
    for v, f in enumerate(foams):
        p0 = tuple(f.location)
        clip(f, 'waves', 'location', [(0, p0), (2, (p0[0], p0[1] + .8, 0)), (4, p0)])
    return rt

def summit(rt):
    xs = np.linspace(-30, 30, 121); ys = np.linspace(-30, 30, 121)
    N = noise2(len(xs), len(ys), 11, 5)
    X, Y = np.meshgrid(xs, ys); R = np.hypot(X, Y)
    Z = 12 * np.exp(-(R / 18) ** 2) + N * 3.0 - 2
    Z[(R < 4)] = np.maximum(Z[(R < 4)], 12.6)
    rock = mat('BS_RockTerrain', 0x7e786c, 0, .85, ntex='sand_nrm.jpg', nstr=1.2)
    grass = mat('BS_Grass', 0xffffff, 0, .9, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=.6)
    t = grid_mesh('terrain', xs, ys, Z, rock, rt)
    t.data.materials.append(grass)
    for p in t.data.polygons:
        zc = sum(t.data.vertices[v].co.z for v in p.vertices) / len(p.vertices)
        p.material_index = 0 if zc > 9 else 1
    top = float(Z[60, 60])
    # summit marker
    mk = node('marker', rt, (0, 0, top))
    rbox('marker_stone', (.6, .4, 1.4), (0, 0, .7), mat('BS_Granite', 0x8a8680, 0, .6), mk, .08)
    sign('marker_text', ['KURO산', '1,024m'], .45, .8, (0, -.205, .8), (138, 134, 128), (30, 30, 30), mk, res=(300, 520), emit=0)
    # viewing deck
    dk = node('deck', rt, (3.5, -2.5, top - .3))
    wood = mat('BS_Deck', 0xffffff, 0, .6, tex='wood_pine_col.jpg')
    box('deck_floor', (4, 3, .12), (0, 0, .4), wood, dk)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'deck_leg{sx}{sy}', (sx * 1.9, sy * 1.4, -2), (sx * 1.9, sy * 1.4, .4), .08, wood, dk, 8)
    for side, (a, b) in enumerate((((-2, -1.5), (2, -1.5)), ((2, -1.5), (2, 1.5)), ((-2, -1.5), (-2, 1.5)))):
        stick(f'rail_top{side}', (a[0], a[1], 1.45), (b[0], b[1], 1.45), .04, wood, dk, 8)
        stick(f'rail_mid{side}', (a[0], a[1], .95), (b[0], b[1], .95), .03, wood, dk, 8)
        for q in range(5):
            t_ = q / 4; x = a[0] + (b[0] - a[0]) * t_; y = a[1] + (b[1] - a[1]) * t_
            stick(f'rail_post{side}{q}', (x, y, .46), (x, y, 1.45), .04, wood, dk, 8)
    rbox('deck_bench', (1.8, .4, .06), (0, 1.0, .85), wood, dk, .01)
    # trail steps
    for k in range(14):
        a = -2.2 - k * .12; r = 5 + k * .9
        x, y = math.cos(a) * r, math.sin(a) * r
        zz = float(12 * math.exp(-(r / 18) ** 2) - 2 + 1.5) + .2
        box(f'step{k}', (1.4, .3, .15), (x, y, zz), wood, rt, rot=(0, 0, a + PI / 2))
        if k % 2 == 0: stick(f'rope_post{k}', (x + .8, y, zz), (x + .8, y, zz + .9), .04, wood, rt, 6)
    # pines + boulders
    for k in range(18):
        r_ = random.Random(k); a = r_.uniform(0, 2 * PI); rr = r_.uniform(7, 22)
        x, y = math.cos(a) * rr, math.sin(a) * rr
        i = int((x + 30) / 60 * 120); j = int((y + 30) / 60 * 120); zz = float(Z[min(j, 120), min(i, 120)])
        pine(f'pine{k}', rt, (x, y, zz), r_.uniform(3, 6), r_.uniform(-.2, .2))
    for k in range(10):
        r_ = random.Random(100 + k); a = r_.uniform(0, 2 * PI); rr = r_.uniform(2, 9)
        x, y = math.cos(a) * rr, math.sin(a) * rr
        i = int((x + 30) / 60 * 120); j = int((y + 30) / 60 * 120); zz = float(Z[min(j, 120), min(i, 120)])
        sphere(f'boulder{k}', r_.uniform(.5, 1.3), (x, y, zz), mat('BS_Boulder', 0x8a8478, 0, .8), rt, 10, 8, scale=(1.3, 1.0, .8))
    box('valley', (700, 700, .1), (0, 0, -2.2), mat('BS_Valley', 0x3e5a3a, 0, .95), rt)
    # distant ridges
    for k in range(4):
        rx = np.linspace(-300, 300, 61)
        rz = np.array([18 + 22 * k + 14 * math.sin(x / 40 + k * 1.3) + 8 * math.sin(x / 13 + k) for x in rx])
        verts = [(float(x), -120 - k * 70, 0.0) for x in rx] + [(float(x), -120 - k * 70, float(z)) for x, z in zip(rx, rz)]
        n = len(rx); faces = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
        me = bpy.data.meshes.new(f'ridge{k}'); me.from_pydata(verts, [], faces); me.update()
        o = bpy.data.objects.new(f'ridge{k}', me); bpy.context.collection.objects.link(o); o.parent = rt
        o.data.materials.append(mat(f'BS_Ridge{k}', [0x3e5a46, 0x5a7468, 0x7a8e88, 0x9aa8a8][k], 0, .9, double=True))
    fl = node('flag', mk, (.5, 0, 0))
    stick('flag_pole', (0, 0, 0), (0, 0, 2.6), .02, M_satin(), fl, 8)
    fc = node('flag_cloth', fl, (0, 0, 2.5))
    plane_uv('flag_plane', .8, .5, (.4, 0, -.25), mat('BS_Flag', 0xd82a2a, 0, .7, double=True), fc)
    D_ = 4.0
    clip(fc, 'wind', 'rotation_euler', [(t, (0, 0, .35 * math.sin(t * 3))) for t in [i * .25 for i in range(17)]])
    return rt

for f in (beach, summit): f.keep_origin = True
ASSETS = {'ka_set_beach': beach, 'ka_set_summit': summit}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
