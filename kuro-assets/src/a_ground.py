"""Batch 11: ground tiles, terrain and set-extension backdrops.  run: python3 a_ground.py [name ...]
Tiles are sized so they repeat seamlessly along x (road 10 m, sidewalk 10 m, grass 10 m).
Backdrops (skyline, mountains, hills, mesas, forest) are meant to sit far behind the set (30-200 m).
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furn import *
from mathutils import noise as nz
import numpy as np
from textures import fbm, save, normal_from_height, colorize, OUT
from a_outdoor import M_pine, M_iron

TEAL, MAG = 0x15aba4, 0xdb078f
def M_asph(): return mat('Asphalt', 0xffffff, 0, .85, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg', nstr=.6)
def M_pav(): return mat('Paving', 0xffffff, 0, .8, tex='paving_col.jpg', ntex='paving_nrm.jpg', nstr=.8)
def M_curb(): return mat('Curb', 0xffffff, 0, .75, tex='stone_gray_col.jpg', ntex='stone_gray_nrm.jpg', nstr=.6)
def M_grass(): return mat('GrassGround', 0xffffff, 0, .95, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=.7)
def M_paintW(): return mat('RoadWhite', 0xf2f2ee, 0, .6)
def M_paintY(): return mat('RoadYellow', 0xf2b524, 0, .6)
def M_bark(): return mat('Bark', 0xffffff, 0, .9, tex='wood_dark_col.jpg', ntex='wood_dark_nrm.jpg', nstr=1.0)

def plane(name, x0, x1, y0, y1, z, m, parent, uv=2.0):
    o = mesh_obj(name, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m, parent)
    uv_box(o, uv); return o

def heightfield(name, hf, W, D, H, m, parent, step=1):
    """hf: n x n array in 0..1 (row 0 = back, +y). Vertex uv = whole terrain 0..1 so a baked colour texture fits."""
    hf = hf[::step, ::step]; n = hf.shape[0]
    verts = []; faces = []
    for i in range(n):
        for j in range(n):
            verts.append(((j / (n - 1) - .5) * W, (.5 - i / (n - 1)) * D, float(hf[i, j]) * H))
    for i in range(n - 1):
        for j in range(n - 1):
            a = i * n + j; faces.append((a + n, a + n + 1, a + 1, a))
    o = mesh_obj(name, verts, faces, m, parent)
    uvl = o.data.uv_layers.new()
    for poly in o.data.polygons:
        for li, vi in zip(poly.loop_indices, poly.vertices):
            i, j = divmod(vi, n); uvl.data[li].uv = (j / (n - 1), 1 - i / (n - 1))
    shade(o, True, 180)
    box(name + '_base', (W, D, .04), (0, 0, -.04), mat('TerrainBase', 0x3a3428, 0, 1), parent)
    return o

def bake_tex(name, col, hf, nstr=3.0):
    save(name + '_col.jpg', col); save(name + '_nrm.jpg', normal_from_height(hf, nstr))
    return mat(name, 0xffffff, 0, .92, tex=name + '_col.jpg', ntex=name + '_nrm.jpg', nstr=1.0)

def slope(hf, H, W):
    gy, gx = np.gradient(hf * H, W / hf.shape[0]); return np.hypot(gx, gy)

def smooth(a, k=3):
    for _ in range(k): a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a

# ------------------------------------------------------------ road (10 m tile along x, 2 lanes + sidewalks)
def road_body(rt, L=10.0, marks=True):
    o = box('road', (L, 8.0, .05), (0, 0, .025), M_asph(), rt); uv_box(o, 4)
    mb = MB()
    for s in (-1, 1):
        mb.box((L, .22, .2), (0, s * 4.11, .1), 0)                     # granite curb
        mb.box((L, 1.78, .19), (0, s * 5.11, .095), 1)                 # sidewalk
    mb.done('curbs', [M_curb(), M_pav()], rt, uv=2.0)
    if marks:
        p = MB()
        for s in (-1, 1): p.box((L, .12, .006), (0, s * .1, .053), 1)  # double yellow centre line
        for s in (-1, 1): p.box((L, .15, .006), (0, s * 3.7, .053), 0)  # white edge lines
        p.done('lines', [M_paintW(), M_paintY()], rt, uv=0)
    I = M_iron()
    cyl('manhole', .32, .012, (2.0, -1.8, .05), mat('ManholeIron', 0x2a2b2d, .7, .55, ntex='rough_metal.jpg', nstr=.3), rt, 40)
    for k in range(6): box(f'manhole_rib{k}', (.5, .012, .006), (2.0, -1.8, .063), I, rt, rot=(0, 0, k * math.pi / 6))
    g = MB()
    for s in (-1, 1):
        g.box((.9, .4, .01), (-3.0, s * 3.75, .055), 0)
        for k in range(8): g.box((.02, .36, .012), (-3.4 + k * .11, s * 3.75, .061), 0)
    g.done('drain_grates', [mat('GrateIron', 0x1c1c1e, .6, .6)], rt, uv=0)
    # puddle + wear patches give the asphalt some life
    plane('puddle', -1.0, .4, 2.2, 3.2, .054, mat('Puddle', 0x3a4048, .3, .03, coat=1), rt)
    plane('patch', 3.0, 4.6, -.8, 1.4, .052, mat('AsphaltPatch', 0x2a2a2c, 0, .7), rt)

def road_tile(rt):
    road_body(rt)

def road_crossing(rt):
    """12 x 12 m intersection, zebra crossings on 4 sides, sidewalk corners"""
    S = 12.0
    o = box('road', (S, S, .05), (0, 0, .025), M_asph(), rt); uv_box(o, 4)
    mb = MB()
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (4 + 1), sy * (4 + 1)
            mb.box((2, 2, .19), (cx, cy, .095), 1)
            mb.box((2.2, .2, .2), (cx, sy * 4.1, .1), 0); mb.box((.2, 2.2, .2), (sx * 4.1, cy, .1), 0)
    mb.done('corners', [M_curb(), M_pav()], rt, uv=2.0)
    z = MB()
    for side in range(4):
        for k in range(8):
            u = -3.5 + k * 1.0
            if side < 2: z.box((.5, 3.0, .006), (u, (1 if side else -1) * 5.0, .053), 0)
            else: z.box((3.0, .5, .006), ((1 if side == 3 else -1) * 5.0, u, .053), 0)
    for s in (-1, 1):
        z.box((4, .3, .006), (s * 2, -s * 3.3, .053), 0); z.box((.3, 4, .006), (s * 3.3, s * 2, .053), 0)   # stop lines
    z.done('crosswalks', [M_paintW()], rt, uv=0)
    # traffic light on one corner
    I = mat('SignalGray', 0x3a3d42, .5, .45)
    cyl('signal_pole', .07, 4.2, (4.3, -4.3, .15), I, rt, 16)
    cyl('signal_arm', .05, 2.6, (4.3, -4.3, 4.1), I, rt, 12, rot=(0, -math.pi / 2, 0))
    hd = box('signal_head', (.9, .32, .32), (2.4, -4.3, 4.1), mat('SignalBody', 0x222326, .3, .5), rt, bev=.03)
    for k, c in enumerate((0x501010, 0x504010, 0x18f27a)):
        cyl(f'lamp{k}', .1, .02, (2.1 + k * .3, -4.47, 4.1), mat(f'Signal{k}', c, 0, .3, emit=c, emit_s=6 if k == 2 else .2), rt, 24, rot=(math.pi / 2, 0, 0))
        cyl(f'visor{k}', .12, .14, (2.1 + k * .3, -4.52, 4.12), mat('SignalBody', 0x222326, .3, .5), rt, 24, rot=(math.pi / 2, 0, 0), cap=False)

def sidewalk_tile(rt):
    """10 m x 3 m sidewalk with curb, tree pit + grate, two bollards"""
    L = 10.0
    box('slab', (L, 3.0, .15), (0, 0, .075), M_pav(), rt, bev=.004)
    box('curb', (L, .2, .16), (0, -1.6, .08), M_curb(), rt, bev=.01)
    box('pit_soil', (1.2, 1.2, .02), (2.5, .5, .145), mat('Soil', 0x3a2c20, 0, 1), rt)
    g = MB()
    for k in range(4): g.box((1.2 - k * .3, .04, .02), (2.5, .5 - .55 + k * .0, .16), 0)
    for k in range(13): g.box((.025, 1.16, .015), (2.5 - .58 + k * .0966, .5, .158), 0)
    g.box((1.24, 1.24, .01), (2.5, .5, .152), 0)
    g.done('tree_grate', [mat('GrateIron', 0x1c1c1e, .6, .6)], rt, uv=0, bev=0)
    for x in (-3.5, -2.0):
        lathe(f'bollard{x}', [(0, 0), (.09, 0), (.09, .7), (.1, .72), (.06, .85), (0, .86)], (x, -1.25, .15), M_iron(), rt, 24)
        torus(f'bollard_band{x}', .092, .01, (x, -1.25, .15 + .62), mat('BollardBand', 0xd8c04a, .3, .4), rt, 24, 6)

# ------------------------------------------------------------ grass tile with tufts and flowers
def tuft_mesh(mb, x, y, h, rnd, mi=0, n=7):
    for k in range(n):
        a = rnd.uniform(0, 6.28); lean = rnd.uniform(.05, .3) * h; w = rnd.uniform(.008, .014)
        bx, by = x + math.cos(a) * .02, y + math.sin(a) * .02
        tx, ty = bx + math.cos(a) * lean, by + math.sin(a) * lean
        hh = h * rnd.uniform(.6, 1.0)
        px, py = -math.sin(a) * w, math.cos(a) * w
        mb.quad([(bx - px, by - py, 0), (bx + px, by + py, 0), (tx + px * .2, ty + py * .2, hh * .7), (tx, ty, hh)], mi)

def grass_tile(rt):
    S = 10.0
    hf = smooth(fbm(64, 5, 51, 4), 2)
    o = heightfield('ground', hf, S, S, .25, M_grass(), rt)
    for poly in o.data.polygons:
        pass
    uv_box(o, 2.0)
    rnd = random.Random(5)
    mb = MB()
    for k in range(700):
        x, y = rnd.uniform(-S / 2, S / 2), rnd.uniform(-S / 2, S / 2)
        z = float(hf[int((.5 - y / S) * 63), int((x / S + .5) * 63)]) * .25
        st = len(mb.bm.verts)
        tuft_mesh(mb, x, y, rnd.uniform(.12, .3), rnd, rnd.randrange(2))
        for v in mb.bm.verts[st:] if hasattr(mb.bm.verts, '__getitem__') else []: pass
        mb.bm.verts.ensure_lookup_table()
        for v in list(mb.bm.verts)[st:]: v.co.z += z
    blades = mb.done('grass_blades', [mat('Blade1', 0x5d8a34, 0, .7, double=True), mat('Blade2', 0x7ea444, 0, .7, double=True)], rt, uv=0)
    flowers(rt, S, hf, .25, rnd, 60)

def flowers(rt, S, hf, H, rnd, n):
    stem = MB(); heads = MB()
    for k in range(n):
        x, y = rnd.uniform(-S / 2, S / 2), rnd.uniform(-S / 2, S / 2)
        z = float(hf[int((.5 - y / S) * (hf.shape[0] - 1)), int((x / S + .5) * (hf.shape[0] - 1))]) * H if hf is not None else 0
        h = rnd.uniform(.12, .3)
        stem.box((.006, .006, h), (x, y, z + h / 2), 0)
        c = rnd.randrange(4)
        for p in range(5):
            a = p * 2 * math.pi / 5
            heads.box((.03, .012, .004), (x + math.cos(a) * .015, y + math.sin(a) * .015, z + h), c, rz=a)
        heads.box((.012, .012, .008), (x, y, z + h + .003), 4)
    stem.done('flower_stems', [mat('Stem', 0x4f7a2e, 0, .7)], rt, uv=0)
    heads.done('flower_heads', [mat('PetalWhite', 0xf6f4ee, 0, .6, double=True), mat('PetalYellow', 0xf4cf3a, 0, .6, double=True),
                                mat('PetalPink', 0xe98bb5, 0, .6, double=True), mat('PetalBlue', 0x7b8de0, 0, .6, double=True), mat('FlowerEye', 0xe0a020, 0, .6)], rt, uv=0)

def grass_tufts(rt):
    rnd = random.Random(8)
    mb = MB()
    for k in range(14):
        tuft_mesh(mb, rnd.uniform(-.6, .6), rnd.uniform(-.4, .4), rnd.uniform(.2, .45), rnd, rnd.randrange(2), n=14)
    mb.done('tufts', [mat('Blade1', 0x5d8a34, 0, .7, double=True), mat('Blade2', 0x7ea444, 0, .7, double=True)], rt, uv=0)
    flowers(rt, 1.3, None, 0, rnd, 9)

# ------------------------------------------------------------ dirt path through grass
def dirt_path(rt):
    S, n = 12.0, 256
    y, x = np.mgrid[0:n, 0:n] / n
    cx = .5 + .18 * np.sin(y * 2 * np.pi * .9 + 1) + .05 * (fbm(n, 4, 52, 4) - .5)
    d = np.abs(x - cx)
    path = np.clip(1 - (d - .05) / .03, 0, 1)
    hf = smooth(fbm(n, 5, 53, 4), 3) * .8 - path * .12
    hf -= hf.min()
    big = 1024
    from PIL import Image
    def up(a): return np.array(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((big, big), Image.BICUBIC)) / 255
    P = up(path); nn = fbm(big, 7, 54, 16); g = np.random.default_rng(54).random((big, big))
    grass = colorize(nn * .7 + g * .3, [(0, '#3e5f25'), (.5, '#5f8a35'), (1, '#8fae4a')])
    dirt = colorize(nn * .7 + g * .3, [(0, '#5b4530'), (.5, '#7a5f42'), (1, '#9a7d5a')])
    edge = np.clip(P + (fbm(big, 6, 55, 32) - .5) * .5, 0, 1)[..., None]
    col = grass * (1 - edge) + dirt * edge
    m = bake_tex('terrain_path', col, up(hf) * .5 + g * .02, 4)
    heightfield('ground', hf, S, S, .4, m, rt, step=2)
    rnd = random.Random(9)
    mb = MB()
    for k in range(900):
        i, j = rnd.randrange(n), rnd.randrange(n)
        if path[i, j] > .05: continue
        xx, yy = (j / (n - 1) - .5) * S, (.5 - i / (n - 1)) * S
        st = len(mb.bm.verts); tuft_mesh(mb, xx, yy, rnd.uniform(.12, .3), rnd, rnd.randrange(2))
        for v in list(mb.bm.verts)[st:]: v.co.z += float(hf[i, j]) * .4
    mb.done('grass_blades', [mat('Blade1', 0x5d8a34, 0, .7, double=True), mat('Blade2', 0x7ea444, 0, .7, double=True)], rt, uv=0)
    for k in range(18):
        i, j = rnd.randrange(n), rnd.randrange(n)
        if path[i, j] < .3: continue
        xx, yy = (j / (n - 1) - .5) * S, (.5 - i / (n - 1)) * S
        s = sphere(f'pebble{k}', rnd.uniform(.02, .06), (xx, yy, float(hf[i, j]) * .4), mat('Pebble', 0x8a8378, 0, .8), rt, 12, 8, (1.3, 1, .6))

def cobble_plaza(rt):
    S = 10.0
    o = box('plaza', (S, S, .12), (0, 0, .06), mat('Cobble', 0xffffff, 0, .8, tex='cobble_col.jpg', ntex='cobble_nrm.jpg', nstr=1.2), rt)
    uv_box(o, 1.2)
    for v in o.data.vertices:
        if v.co.z > 0: v.co.z += .03 * (1 - (abs(v.co.y) / (S / 2)) ** 2)
    box('gutter', (S, .3, .125), (0, -S / 2 + .3, .0625), M_curb(), rt)
    g = MB()
    for k in range(40): g.box((.02, .22, .01), (-S / 2 + k * .25 + .12, -S / 2 + .3, .13), 0)
    g.done('gutter_grate', [mat('GrateIron', 0x1c1c1e, .6, .6)], rt, uv=0)

# ------------------------------------------------------------ pond with rocks, reeds and lily pads
def pond(rt):
    R = 3.0
    wm = mat('PondWater', 0x1d3a3e, 0, .04, ntex='water_nrm.jpg', nstr=.3, coat=1)
    bm = bmesh.new()
    pts = [Vector((math.cos(a) * R * (1 + .18 * math.sin(3 * a) + .08 * math.cos(5 * a)), math.sin(a) * R * .75 * (1 + .12 * math.sin(2 * a + 1)), .02)) for a in [k * 2 * math.pi / 64 for k in range(64)]]
    f = bm.faces.new([bm.verts.new(p) for p in pts])
    w = from_bm('water', bm, wm, rt); uv_box(w, 3.0)
    # bank: ring of soil plus rocks
    ring = bmesh.new()
    inner = [ring.verts.new((p.x, p.y, -.05)) for p in pts]
    outer = [ring.verts.new((p.x * 1.35, p.y * 1.45, .0)) for p in pts]
    for k in range(64): ring.faces.new([inner[k], inner[(k + 1) % 64], outer[(k + 1) % 64], outer[k]])
    bed = [ring.verts.new((p.x * .6, p.y * .6, -.35)) for p in pts]
    for k in range(64): ring.faces.new([bed[k], bed[(k + 1) % 64], inner[(k + 1) % 64], inner[k]])
    ring.faces.new(list(reversed(bed)))
    o = from_bm('bank', ring, mat('Mud', 0xffffff, 0, .9, tex='dirt_col.jpg', ntex='dirt_nrm.jpg', nstr=1.0), rt); uv_box(o, 2.0)
    rnd = random.Random(10)
    S = M_rock(0x9a948c)
    for k in range(22):
        p = pts[rnd.randrange(64)] * rnd.uniform(1.02, 1.15)
        r = rnd.uniform(.12, .32)
        rock(f'rock{k}', r, (p.x, p.y, .0), S, rt, k)
    reeds = MB()
    for k in range(70):
        p = pts[rnd.randrange(20, 40)] * rnd.uniform(.9, 1.1)
        h = rnd.uniform(.6, 1.3); a = rnd.uniform(0, 6.28); lean = rnd.uniform(0, .15)
        reeds.quad([(p.x - .01, p.y, 0), (p.x + .01, p.y, 0), (p.x + math.cos(a) * lean, p.y + math.sin(a) * lean, h)], 0)
        if k % 5 == 0: reeds.cyl(.012, .1, (p.x + math.cos(a) * lean * .85, p.y + math.sin(a) * lean * .85, h * .8), 1, n=8)
    reeds.done('reeds', [mat('Reed', 0x6d8a3e, 0, .7, double=True), mat('Cattail', 0x5a3a22, 0, .8)], rt, uv=0)
    pads = MB()
    for k in range(12):
        a = rnd.uniform(0, 6.28); rr = rnd.uniform(.3, 2.0)
        x, y = math.cos(a) * rr, math.sin(a) * rr * .65
        r = rnd.uniform(.1, .2); n = 16; cut = rnd.uniform(0, 6.28)
        vs = [(x, y, .03)] + [(x + math.cos(cut + .4 + t * (2 * math.pi - .5) / n) * r, y + math.sin(cut + .4 + t * (2 * math.pi - .5) / n) * r, .03) for t in range(n + 1)]
        base = len(pads.bm.verts); vv = [pads.bm.verts.new(v) for v in vs]
        for t in range(n): f = pads.bm.faces.new([vv[0], vv[t + 1], vv[t + 2]]); f.material_index = 0
        if k % 3 == 0:
            for p in range(6):
                pa = p * math.pi / 3
                pads.box((.06, .025, .02), (x + math.cos(pa) * .03, y + math.sin(pa) * .03, .05), 1, rz=pa, ry=.5)
    pads.done('lily_pads', [mat('LilyPad', 0x3f7a35, 0, .5, double=True), mat('LilyFlower', 0xf3c6d8, 0, .5)], rt, uv=0)

def M_rock(col=0x8f8a84): return mat('Rock_%06x' % col, col, 0, .85, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=1.6)

def rock(name, r, loc, m, parent, seed=0, squash=.6):
    s = sphere(name, r, loc, m, parent, 20, 12, (1.1, 1, squash))
    off = Vector((seed * 1.7, seed * .3, 0))
    for v in s.data.vertices:
        v.co *= 1 + .28 * nz.noise(v.co * 2.2 / r + off) + .08 * nz.noise(v.co * 7 / r + off)
        if v.co.z < -r * .2 * squash: v.co.z = -r * .2 * squash
    shade(s, True, 50); uv_box(s, 1.5)
    return s

def rock_set(rt):
    S = M_rock()
    rnd = random.Random(11)
    for k, (x, r) in enumerate(((-2.2, .9), (-.6, .55), (.6, .35), (1.6, .7), (2.8, .22), (3.4, .15))):
        o = rock(f'rock{k}', r, (x, rnd.uniform(-.3, .3), r * .2), S, rt, k * 3 + 1, rnd.uniform(.55, .85))
        o.rotation_euler = (0, 0, rnd.uniform(0, 3))

# ------------------------------------------------------------ desert dunes
def desert_dunes(rt):
    S, n = 40.0, 256
    y, x = np.mgrid[0:n, 0:n] / n
    w = fbm(n, 4, 56, 3)
    d = np.sin((x * 3.2 + y * .8 + w * 1.6) * 2 * np.pi)
    d = np.where(d > 0, d ** .6, -(-d) ** 1.8) * .5 + .5          # sharp crests, soft troughs
    hf = d * .7 + fbm(n, 5, 57, 4) * .3
    big = 1024
    from PIL import Image
    def up(a): return np.array(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((big, big), Image.BICUBIC)) / 255
    H = up(hf); nn = fbm(big, 7, 58, 16); yy, xx = np.mgrid[0:big, 0:big] / big
    rip = np.sin((yy * 1.3 + xx * .4 + nn * .05) * 260) * .5 + .5
    shade_ = np.clip(np.gradient(H, axis=1) * 60 + .5, 0, 1)
    col = colorize(H * .5 + nn * .3 + rip * .1 + shade_ * .1, [(0, '#b98d5c'), (.5, '#d4ad78'), (1, '#ead1a2')])
    m = bake_tex('terrain_dunes', col, H * 3 + rip * .02, 2)
    heightfield('dunes', hf, S, S, 3.5, m, rt, step=2)
    S2 = M_rock(0xb88e66)
    rnd = random.Random(12)
    for k in range(7):
        rock(f'rock{k}', rnd.uniform(.3, 1.1), (rnd.uniform(-15, 15), rnd.uniform(-15, 15), 0), S2, rt, k + 20)

# ------------------------------------------------------------ backdrops: mountains, hills, mesas
def mountains(rt):
    n = 256
    y, x = np.mgrid[0:n, 0:n] / n
    r = fbm(n, 7, 60, 3)
    ridged = 1 - np.abs(fbm(n, 6, 61, 4) * 2 - 1)
    hf = (r * .55 + ridged ** 2 * .6)
    band = np.clip(1 - np.abs(y - .4) / .4, 0, 1) ** .8 * np.clip(np.minimum(x, 1 - x) * 6, 0, 1)
    hf = np.clip((hf - .25) * band * 1.8, 0, None); hf /= hf.max()
    big = 1024
    from PIL import Image
    def up(a): return np.array(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((big, big), Image.BICUBIC)) / 255
    H = up(hf); sl = slope(H, 50, 240); nn = fbm(big, 7, 62, 16)
    col = colorize(nn, [(0, '#3d4a2c'), (1, '#55603a')])
    rockc = colorize(nn, [(0, '#5b5650'), (.5, '#77706a'), (1, '#8f877c')])
    snowc = colorize(nn, [(0, '#dfe6ee'), (1, '#ffffff')])
    t_rock = np.clip((H - .2) * 4 + sl * .6, 0, 1)[..., None]
    t_snow = np.clip((H - .62 + nn * .15) * 6 - sl * 1.5, 0, 1)[..., None]
    c = col * (1 - t_rock) + rockc * t_rock; c = c * (1 - t_snow) + snowc * t_snow
    m = bake_tex('terrain_mountains', c, H * 2 + nn * .05, 6)
    heightfield('mountains', hf, 240, 120, 55, m, rt, step=2)

def hills(rt):
    n = 256
    hf = smooth(fbm(n, 5, 63, 3), 6)
    y, x = np.mgrid[0:n, 0:n] / n
    hf = np.clip(hf - .3, 0, None) * np.clip(np.minimum(x, 1 - x) * 5, 0, 1) * np.clip((1 - y) * 3, 0, 1) * np.clip(y * 3, 0, 1)
    hf /= hf.max()
    big = 1024
    from PIL import Image
    def up(a): return np.array(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((big, big), Image.BICUBIC)) / 255
    H = up(hf); nn = fbm(big, 7, 64, 8); fields = fbm(big, 3, 65, 6)
    patch = (np.floor(fields * 7) % 3)[..., None]
    col = colorize(nn * .6 + H * .4, [(0, '#4b6b2a'), (.5, '#6e9440'), (1, '#93b25a')]) * (.9 + patch * .06)
    m = bake_tex('terrain_hills', col, H + nn * .03, 3)
    heightfield('hills', hf, 160, 80, 18, m, rt, step=2)
    rnd = random.Random(13)
    tm = mat('HillTree', 0x2f4a22, 0, .9)
    tr = MB()
    for k in range(160):
        i, j = rnd.randrange(30, n - 30), rnd.randrange(10, n - 10)
        if hf[i, j] < .1: continue
        xx, yy, zz = (j / (n - 1) - .5) * 160, (.5 - i / (n - 1)) * 80, float(hf[i, j]) * 18
        s = rnd.uniform(1.2, 2.4)
        tr.cyl(s, s * 2.6, (xx, yy, zz - .2), 0, n=8, r2=.05)
    tr.done('trees', [tm], rt, uv=0)

def mesas(rt):
    n = 256
    y, x = np.mgrid[0:n, 0:n] / n
    f = fbm(n, 5, 66, 3)
    band = np.clip(1 - np.abs(y - .45) / .35, 0, 1) * np.clip(np.minimum(x, 1 - x) * 6, 0, 1)
    v = f * band
    t = np.clip((v - .32) * 9, 0, 1)
    t2 = np.clip((v - .5) * 9, 0, 1)
    hf = smooth(t * .6 + t2 * .4, 1) + fbm(n, 6, 67, 16) * .03 * t
    hf /= hf.max()
    big = 1024
    from PIL import Image
    def up(a): return np.array(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((big, big), Image.BICUBIC)) / 255
    H = up(hf); nn = fbm(big, 7, 68, 16)
    strata = (np.sin(H * 40 + nn * 2) * .5 + .5)[..., None]
    col = colorize(nn * .5 + H * .5, [(0, '#b4774a'), (.5, '#c98b57'), (1, '#d9a774')]) * (.85 + strata * .2)
    sl = slope(H, 30, 200)
    col = np.where((sl > .9)[..., None], col * .85, col)
    m = bake_tex('terrain_mesas', col, H * 2 + nn * .05, 5)
    heightfield('mesas', hf, 200, 100, 32, m, rt, step=2)

# ------------------------------------------------------------ skyline (layered blocks with facade textures)
def skyline(rt, night=False):
    sfx = 'night' if night else 'day'
    F = mat(f'Facade_{sfx}', 0xffffff, 0, .7, tex=f'facade_{sfx}_col.jpg', ntex=f'facade_{"day"}_nrm.jpg', nstr=.4, emit=0xffffff if night else None, emit_s=1.4 if night else 0, emit_tex=night)
    G = mat(f'Glass_{sfx}', 0xffffff, .4 if not night else 0, .15, tex=f'glass_{sfx}_col.jpg', emit=0xffffff if night else None, emit_s=1.4 if night else 0, emit_tex=night)
    F2 = F if night else mat('Facade_day2', 0xffffff, 0, .75, tex='facade_day2_col.jpg', ntex='facade_day2_nrm.jpg', nstr=.4)
    roofm = mat('RoofTop', 0x2c2f34 if night else 0x8d8f92, 0, .8)
    rnd = random.Random(14)
    blinks = []
    for layer, (y0, hmin, hmax, cnt) in enumerate(((0, 12, 40, 14), (22, 20, 70, 12), (45, 30, 110, 9))):
        x = -60.0
        while x < 60:
            w = rnd.uniform(8, 18); d = rnd.uniform(8, 16); h = rnd.uniform(hmin, hmax)
            kind = rnd.random()
            m = G if kind < .35 else (F if kind < .7 else F2)
            b = box(f'bld{layer}_{int(x)}', (w, d, h), (x + w / 2, y0 + d / 2 + rnd.uniform(-2, 2), h / 2), None, rt)
            b.data.materials.append(m); b.data.materials.append(roofm)
            for p in b.data.polygons:
                if p.normal.z > .5: p.material_index = 1
            uv_box(b, 24.0 if m is not G else 18.0)
            top = h
            if rnd.random() < .45 and h > 30:                         # setback crown
                w2, d2, h2 = w * .7, d * .7, rnd.uniform(6, 16)
                c = box(f'crown{layer}_{int(x)}', (w2, d2, h2), (b.location.x, b.location.y, h + h2 / 2), None, rt)
                c.data.materials.append(m); c.data.materials.append(roofm)
                for p in c.data.polygons:
                    if p.normal.z > .5: p.material_index = 1
                uv_box(c, 24.0); top = h + h2
            for t in range(rnd.randrange(0, 3)):
                cyl(f'tank{layer}_{int(x)}_{t}', rnd.uniform(.8, 1.4), rnd.uniform(1.5, 2.5), (b.location.x + rnd.uniform(-w / 3, w / 3), b.location.y + rnd.uniform(-d / 4, d / 4), h), roofm, rt, 12)
            if top > 60:
                cyl(f'antenna{layer}_{int(x)}', .25, 12, (b.location.x, b.location.y, top), mat('Antenna', 0x9a9ea4, 1, .3), rt, 8)
                bl = sphere(f'aviation_light{layer}_{int(x)}', .5, (b.location.x, b.location.y, top + 12.3), mat('AviationRed', 0xff2a1a, 0, .4, emit=0xff2a1a, emit_s=12), rt, 12, 8)
                blinks.append(bl)
            x += w + rnd.uniform(.5, 4)
    for k, bl in enumerate(blinks):
        o = (k * .4) % 1.5
        clip(bl, 'blink', 'scale', [(0, (1, 1, 1)), (o + .1, (1, 1, 1)), (o + .15, (.01, .01, .01)), (o + .9, (.01, .01, .01)), (o + .95, (1, 1, 1)), (2.5, (1, 1, 1))])

def skyline_day(rt): skyline(rt, False)
def skyline_night(rt): skyline(rt, True)

# ------------------------------------------------------------ pine tree (detailed) and forest backdrop
def pine(parent, name, H, loc, rnd, tiers=10, seg=14, m_n=None, m_b=None):
    g = bpy.data.objects.new(name, None); link(g, parent); g.location = loc
    m_n = m_n or mat('PineNeedles', 0x2c4a2a, 0, .85, ntex='fabric_green_nrm.jpg', nstr=.8, double=True)
    m_b = m_b or M_bark()
    cyl(name + '_trunk', H * .028, H * .95, (0, 0, 0), m_b, g, 10, r2=H * .006)
    mb = MB()
    for t in range(tiers):
        f = t / (tiers - 1)
        z = H * (.22 + .72 * f); R = H * .3 * (1 - f) ** .9 + H * .03; drop = R * .45
        vs = []
        top = mb.bm.verts.new((0, 0, z + R * .35))
        rim = []
        for k in range(seg * 2):
            a = k * math.pi / seg + rnd.uniform(-.1, .1) + t
            rr = R * (1 if k % 2 == 0 else .62) * rnd.uniform(.85, 1.1)
            rim.append(mb.bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, z - drop * (rr / R) + rnd.uniform(-.05, .05) * R)))
        for k in range(len(rim)):
            fc = mb.bm.faces.new([top, rim[k], rim[(k + 1) % len(rim)]]); fc.material_index = 0
        under = mb.bm.verts.new((0, 0, z - drop * .6))
        for k in range(len(rim)):
            fc = mb.bm.faces.new([under, rim[(k + 1) % len(rim)], rim[k]]); fc.material_index = 0
    o = mb.done(name + '_needles', [m_n], g, uv=1.0)
    for v in o.data.vertices: v.co += Vector((nz.noise(v.co * 1.3), nz.noise(v.co * 1.3 + Vector((5, 0, 0))), 0)) * H * .015
    shade(o, False)
    return g

def pine_tree(rt):
    pine(rt, 'pine', 9.0, (0, 0, 0), random.Random(15), tiers=12, seg=16)
    for k in range(5):
        a = k * 1.3
        tube(f'root{k}', [Vector((0, 0, .3)), Vector((math.cos(a) * .4, math.sin(a) * .4, .05)), Vector((math.cos(a) * .6, math.sin(a) * .6, -.02))], .07, M_bark(), rt, 8)

def forest_backdrop(rt):
    rnd = random.Random(16)
    mn = mat('PineFar', 0x24402a, 0, .9, double=True); mbk = mat('BarkFar', 0x3a2a1e, 0, .9)
    for k in range(60):
        x = rnd.uniform(-25, 25); y = rnd.uniform(-5, 5) + (abs(x) * .05)
        pine(rt, f'pine{k}', rnd.uniform(6, 15), (x, y, 0), rnd, tiers=6, seg=7, m_n=mn, m_b=mbk)
    o = box('forest_floor', (54, 15, .05), (0, .5, -.025), mat('ForestFloor', 0x8a7a62, 0, 1, tex='dirt_col.jpg', ntex='dirt_nrm.jpg'), rt); uv_box(o, 3)

# ------------------------------------------------------------ split-rail wooden fence (4 m section, repeat along x)
def fence_wood(rt):
    W = M_pine()
    rnd = random.Random(17)
    for k, x in enumerate((-2, 0, 2)):
        p = cyl(f'post{k}', .065, 1.25, (x, 0, 0), W, rt, 10)
        for v in p.data.vertices: v.co.x += .01 * nz.noise(v.co * 6 + Vector((k, 0, 0)))
        cyl(f'post_top{k}', .065, .03, (x, 0, 1.25), mat('PostTop', 0x9a7a52, 0, .8), rt, 10, r2=.04)
    for z in (.45, .95):
        for k, x0 in enumerate((-2.0, 0.0)):
            r = cyl(f'rail{z}_{k}', .045, 2.0, (x0, .02 * (1 - 2 * k), z + rnd.uniform(-.03, .03)), W, rt, 8, rot=(0, math.pi / 2, 0))
            uv_cyl(r, .6)

pond.keep_origin = True

ASSETS = {'ka_tile_road': road_tile, 'ka_tile_crossing': road_crossing, 'ka_tile_sidewalk': sidewalk_tile, 'ka_tile_grass': grass_tile,
          'ka_tile_dirt_path': dirt_path, 'ka_tile_cobblestone': cobble_plaza, 'ka_tile_desert': desert_dunes, 'ka_pond': pond,
          'ka_rock_set': rock_set, 'ka_grass_tufts': grass_tufts, 'ka_pine_tree': pine_tree, 'ka_forest_backdrop': forest_backdrop,
          'ka_fence_wood': fence_wood, 'ka_backdrop_mountains': mountains, 'ka_backdrop_hills': hills, 'ka_backdrop_mesas': mesas,
          'ka_skyline_day': skyline_day, 'ka_skyline_night': skyline_night}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
