"""Yeouido, the whole island, at true scale in a local frame (metres):
x runs along the island's long axis (west tip at the National Assembly to the 63 Building at the east tip, ESE in reality),
y runs across it (+y toward the main Han channel and Mapo, -y toward the Saetgang stream and Yeongdeungpo). Ground z=0.
Layout is drawn from public knowledge of the island (no map data was used): ring road, Uisadang-daero spine, Yeoui-daero and
Yeouigongwon-ro beside Yeouido Park, the business district, apartment complexes in the east, Hangang Park on the banks,
the Mapo, Wonhyo and Seogang bridges, the Saetgang bridges and the Hangang railway bridge.
ka_set_yeouido      the island, bridges, water, landmarks, traffic ('traffic' loop) and an aerial 'flythrough'
ka_set_yeouido_banks the opposite banks (Mapo, Yeongdeungpo), Bamseom, Namsan with N Seoul Tower, distant mountains"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_yd_kit import *
from a_yd_landmarks import LANDMARKS, b63, bparc1, bifc, bassembly, bkbs, blgtwin, bfki, bgospel, bkrx
from a_hero_arch import node
from lm_common import run, flycam
from mathutils import Vector

# ------------------------------------------------------------------ geometry helpers
SHORE = [(-1750, 0), (-1300, -300), (-800, -470), (-200, -560), (400, -560), (1000, -480), (1500, -300), (1850, -50),
         (1950, 60), (1700, 300), (1300, 520), (800, 680), (200, 720), (-400, 690), (-1000, 560), (-1500, 330)]   # CCW

def flatmark(bm, c, size, m, rz):
    """paint on the road: one flat quad (the 1 cm sides of a box never show and only cost GLB size)"""
    cx, cy, cz = c; hx, hy = size[0] / 2, size[1] / 2; cr, sr = math.cos(rz), math.sin(rz)
    P = [(cx + x * cr - y * sr, cy + x * sr + y * cr, cz) for x, y in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))]
    bm.face(P, [(0, 0), (1, 0), (1, 1), (0, 1)], m)

def chaikin(P, it=3):
    for _ in range(it):
        Q = []
        for i in range(len(P)):
            a, b_ = Vector(P[i]), Vector(P[(i + 1) % len(P)])
            Q += [tuple(a * .75 + b_ * .25), tuple(a * .25 + b_ * .75)]
        P = Q
    return P

def normals(P):
    n = len(P); out = []
    for i in range(n):
        a, b_, c = Vector(P[i - 1]), Vector(P[i]), Vector(P[(i + 1) % n])
        e0 = (b_ - a).normalized(); e1 = (c - b_).normalized()
        nn = Vector((e0.y, -e0.x)) + Vector((e1.y, -e1.x)); out.append(nn.normalized())
    return out

def offset(P, d):
    """outward offset; d is a number or a function of the vertex normal"""
    N = normals(P)
    return [tuple(Vector(p) + nn * (d(nn) if callable(d) else d)) for p, nn in zip(P, N)]

def inside(P, x, y):
    c = False; n = len(P)
    for i in range(n):
        x0, y0 = P[i]; x1, y1 = P[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0): c = not c
    return c

def span(P, c, along='x'):
    """where the line y=c (along x) or x=c (along y) crosses the polygon: (min, max)"""
    hits = []; n = len(P)
    for i in range(n):
        (x0, y0), (x1, y1) = P[i], P[(i + 1) % n]
        if along == 'x' and (y0 > c) != (y1 > c): hits.append(x0 + (c - y0) * (x1 - x0) / (y1 - y0))
        if along == 'y' and (x0 > c) != (x1 > c): hits.append(y0 + (c - x0) * (y1 - y0) / (x1 - x0))
    return (min(hits), max(hits)) if len(hits) >= 2 else None

def ring(b, A, B_, za, zb, m, sc=8.0):
    """quads between two polygons with the same vertex count"""
    n = len(A)
    for i in range(n):
        j = (i + 1) % n
        p = [(A[i][0], A[i][1], za), (A[j][0], A[j][1], za), (B_[j][0], B_[j][1], zb), (B_[i][0], B_[i][1], zb)]
        b.quad_uvm(p, m, sc) if abs(za - zb) > .01 else b.face(p, [(q[0] / sc, q[1] / sc) for q in p], m)

def fan(b, P, z, m, sc=8.0):
    cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
    for i in range(len(P)):
        a, c = P[i], P[(i + 1) % len(P)]
        b.face([(cx, cy, z), (a[0], a[1], z), (c[0], c[1], z)], [(cx / sc, cy / sc), (a[0] / sc, a[1] / sc), (c[0] / sc, c[1] / sc)], m)

# ------------------------------------------------------------------ materials
# Sketchfab 'Asphalt01' by Publicdomaintextures (CC BY 4.0, see kuro-assets/sketchfab/yeouido/credits.txt): PBR colour,
# roughness (G of the metal-rough map) and normal maps, downscaled to 1k
ASPH = lambda: M('Asphalt', 0xc4c4c4, 0, .85, tex='../sketchfab/yeouido/road/asph01/textures/Material_baseColor_1k.jpg', rtex='../sketchfab/yeouido/road/asph01/textures/Material_metallicRoughness_1k.jpg', ntex='../sketchfab/yeouido/road/asph01/textures/Material_normal_1k.jpg', nstr=1.0)
PAVE = lambda: M('Paving', 0xa9a7a2, 0, .7, tex='paving_col.jpg', ntex='paving_nrm.jpg', nstr=.6)
PLAZA = lambda: M('Plaza', 0x8f8c86, 0, .75, tex='paving_col.jpg', ntex='paving_nrm.jpg', nstr=.5)
GRASS = lambda: M('Grass', 0x9aa27a, 0, .9, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=.8)
RIPRAP = lambda: M('Riprap', 0x77736b, 0, .85, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=1.5)
WATER = lambda: M('HanRiver', 0x2e4a4f, 0, .06, ntex='water_nrm.jpg', nstr=.9, coat=1.0)
LINEW = lambda: M('LineWhite', 0xe8e6e0, 0, .6); LINEY = lambda: M('LineYellow', 0xd8a21c, 0, .6)
CURB = lambda: M('Curb', 0xb8b4ac, 0, .7)
PATH = lambda: M('ParkPath', 0x9c8f7c, 0, .85, tex='paving_col.jpg', nstr=.3)
BIKE = lambda: M('BikePath', 0x8a4a3c, 0, .8)

# ------------------------------------------------------------------ road network
AXIS = [(270, 26), (0, 40), (-300, 30)]                                              # (y, width) along the island
CROSS = [(-700, 30), (-400, 26), (-150, 30), (150, 50), (500, 30), (850, 26), (1200, 26)]   # (x, width) across it
SW = 5.0          # sidewalk width
PARK_X = (-125, 125)

class Net:
    def __init__(s, inner):
        s.inner = inner; s.segs = []      # (x0, y0, x1, y1, width, kind)
        s.cars = []

def build_roads(rt, net, rnd):
    b = B(); bm = B()
    inner = net.inner
    def strip(x0, y0, x1, y1, w, z=.03, kind='road'):
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy, ux
        h = w / 2
        b.quad_uvm([(x0 + nx * h, y0 + ny * h, z), (x0 - nx * h, y0 - ny * h, z), (x1 - nx * h, y1 - ny * h, z), (x1 + nx * h, y1 + ny * h, z)][::-1], ASPH(), 4)
        for sd in (-1, 1):   # curbs and sidewalks
            o0 = h; o1 = h + SW
            pts = [(x0 + nx * sd * o0, y0 + ny * sd * o0), (x1 + nx * sd * o0, y1 + ny * sd * o0), (x1 + nx * sd * o1, y1 + ny * sd * o1), (x0 + nx * sd * o1, y0 + ny * sd * o1)]
            if sd < 0: pts = pts[::-1]
            b.face([(p[0], p[1], .16) for p in pts], [(p[0] / 3, p[1] / 3) for p in pts], PAVE())
            ex = [(p[0], p[1]) for p in pts[:2]] if sd > 0 else [(p[0], p[1]) for p in pts[2:]][::-1]
            b.quad_uvm([(ex[0][0], ex[0][1], .02), (ex[1][0], ex[1][1], .02), (ex[1][0], ex[1][1], .16), (ex[0][0], ex[0][1], .16)][::(1 if sd > 0 else -1)], CURB(), 2)
        # markings: double yellow centre, dashed white lanes
        lanes = max(1, int(w / 3.4) // 2)
        for sd in (-.18, .18):
            flatmark(bm, ((x0 + x1) / 2 + nx * sd, (y0 + y1) / 2 + ny * sd, z + .011), (L - 4, .15), LINEY(), math.atan2(dy, dx))
        for k in range(1, lanes):
            off = k * (h / lanes)
            for sd in (-1, 1):
                t = 3.0
                while t < L - 6:
                    cx, cy = x0 + ux * t + nx * sd * off, y0 + uy * t + ny * sd * off
                    flatmark(bm, (cx + ux * 2.5, cy + uy * 2.5, z + .011), (5, .15), LINEW(), math.atan2(dy, dx)); t += 15
        for e, sg in ((0, 1), (L, -1)):   # a crosswalk at both ends, each bar drawn once (two coincident quads shade black)
            for k in range(-int(h / 1.8), int(h / 1.8) + 1):
                cx, cy = x0 + ux * (e + sg * 3.5) + nx * k * 1.8, y0 + uy * (e + sg * 3.5) + ny * k * 1.8
                flatmark(bm, (cx, cy, z + .012), (5.5, 1.0), LINEW(), math.atan2(dy, dx))
            sx_, sy_ = x0 + ux * (e + sg * 7.0), y0 + uy * (e + sg * 7.0)          # stop line across the incoming half
            sdi = -1 if sg < 0 else 1
            flatmark(bm, (sx_ + nx * sdi * h / 2, sy_ + ny * sdi * h / 2, z + .011), (.45, h - .6), LINEW(), math.atan2(dy, dx))
        net.segs.append((x0, y0, x1, y1, w, kind))

    def cut(lo, hi, stops):
        """split [lo, hi] at the crossing roads (gap = their width + sidewalks), return the pieces"""
        pieces = []; cur = lo
        for c, w in sorted(stops):
            g0, g1 = c - w / 2 - SW, c + w / 2 + SW
            if g1 < lo or g0 > hi: continue
            if g0 > cur + 8: pieces.append((cur, g0))
            cur = max(cur, g1)
        if hi > cur + 8: pieces.append((cur, hi))
        return pieces

    inter = []
    for (yc, w) in AXIS:
        sp = span(inner, yc, 'x')
        stops = [(x, cw) for x, cw in CROSS]
        for x0, x1 in cut(sp[0] + 6, sp[1] - 6, stops):
            if x0 < PARK_X[1] and x1 > PARK_X[0] and yc != 0: continue      # only the spine crosses the park
            strip(x0, yc, x1, yc, w)
    for (xc, w) in CROSS:
        sp = span(inner, xc, 'y')
        stops = [(y, aw) for y, aw in AXIS]
        for y0, y1 in cut(sp[0] + 6, sp[1] - 6, stops):
            strip(xc, y0, xc, y1, w)
        for (yc, aw) in AXIS:       # intersection squares
            if sp[0] < yc < sp[1] and not (yc != 0 and PARK_X[0] < xc < PARK_X[1]):
                hx, hy = w / 2 + SW, aw / 2 + SW
                b.face([(xc - hx, yc - hy, .03), (xc + hx, yc - hy, .03), (xc + hx, yc + hy, .03), (xc - hx, yc + hy, .03)],
                       [((xc - hx) / 4, (yc - hy) / 4), ((xc + hx) / 4, (yc - hy) / 4), ((xc + hx) / 4, (yc + hy) / 4), ((xc - hx) / 4, (yc + hy) / 4)], ASPH())
                inter.append((xc, yc))
    b.done('yd_roads', rt); bm.done('yd_road_markings', rt)
    return inter

def ring_road(rt, outer, rnd, net):
    """the riverside ring (Olympic-daero / Noddeul-ro side): 22 m carriageway on the embankment top, sidewalk inside"""
    b = B()
    A = offset(outer, -8); Bq = offset(outer, -30); Cq = offset(outer, -35)
    ring(b, A, Bq, .03, .03, ASPH(), 4)
    ring(b, Bq, Cq, .16, .16, PAVE(), 3)
    ring(b, offset(outer, -18.9), offset(outer, -19.1), .04, .04, LINEY(), 4)
    b.done('yd_ring_road', rt)
    net.ring = offset(outer, -19)

# ------------------------------------------------------------------ island ground, banks and water
def island_ground(rt, outer):
    b = B()
    fan(b, offset(outer, -8), 0.0, GRASS(), 6)
    ring(b, offset(outer, -8), outer, 0.0, 0.0, CONC(), 4)                         # embankment top
    P1 = offset(outer, 14); P2 = offset(outer, lambda n: 22 + 62 * max(0, n.y)); P3 = offset(P2_hint(outer), 6)
    ring(b, outer, P1, 0.0, -4.0, M('EmbankGrass', 0xcfd6b8, 0, .9, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=.8), 6)
    ring(b, P1, P2, -4.0, -4.0, GRASS(), 6)
    ring(b, P2, P3, -4.0, -7.5, RIPRAP(), 3)
    # riverside path and cycle lane through Hangang Park
    PA = offset(outer, lambda n: 15 + 30 * max(0, n.y)); PB = offset(outer, lambda n: 18 + 30 * max(0, n.y))
    ring(b, PA, PB, -3.97, -3.97, BIKE(), 4)
    PC = offset(outer, lambda n: 19 + 50 * max(0, n.y)); PD = offset(outer, lambda n: 21.5 + 50 * max(0, n.y))
    ring(b, PC, PD, -3.97, -3.97, PATH(), 4)
    b.done('yd_island_ground', rt)
    return P1, P2

def P2_hint(outer): return offset(outer, lambda n: 22 + 62 * max(0, n.y))

def water(rt):
    b = B()
    b.face([(-6000, -3000, -5.6), (8000, -3000, -5.6), (8000, 5000, -5.6), (-6000, 5000, -5.6)], [(-600, -300), (800, -300), (800, 500), (-600, 500)], WATER())
    b.done('yd_water', rt)

# ------------------------------------------------------------------ Yeouido Park and Hangang Park
def yeouido_park(rt, rnd):
    x0, x1 = PARK_X; y0, y1 = -470, 620
    b = B()
    for ya, yb in ((y0, -25.0), (25.0, y1)):     # the lawn stops at Uisadang-daero, which crosses the park
        b.face([(x0, ya, .05), (x1, ya, .05), (x1, yb, .05), (x0, yb, .05)], [(x0 / 6, ya / 6), (x1 / 6, ya / 6), (x1 / 6, yb / 6), (x0 / 6, yb / 6)], GRASS())
    # perimeter cycle track, a central promenade, and curving walks
    for xx in (x0 + 6, x1 - 6):
        for ya, yb in ((y0 + 6, -25.0), (25.0, y1 - 6)): b.box((xx, (ya + yb) / 2, .09), (5, yb - ya, .06), BIKE(), sc=4)
    for yy in (y0 + 6, y1 - 6):
        b.box(((x0 + x1) / 2, yy, .09), (x1 - x0 - 12, 5, .06), BIKE(), sc=4)
    for ya, yb in ((y0 + 6, -25.0), (25.0, y1 - 6)): b.box((0, (ya + yb) / 2, .1), (14, yb - ya, .08), PATH(), sc=3)
    for k in range(9):
        yb = y0 + 60 + k * 110; amp = rnd.uniform(25, 60)
        pts = [(x0 + 10 + t * (x1 - x0 - 20) / 20, yb + amp * math.sin(t / 20 * math.pi * 2 + k)) for t in range(21)]
        for (ax, ay), (cx, cy) in zip(pts, pts[1:]):
            if min(abs(ay), abs(cy)) < 27: continue          # no walk across Uisadang-daero
            L = math.hypot(cx - ax, cy - ay)
            b.box(((ax + cx) / 2, (ay + cy) / 2, .09), (L + .6, 3.5, .06), PATH(), rz=math.atan2(cy - ay, cx - ax), sc=3)
    # the pond in the traditional forest (south end) with a pavilion
    pond = [(math.cos(a) * 55 * (1 + .18 * math.sin(3 * a)), -360 + math.sin(a) * 32 * (1 + .12 * math.cos(2 * a))) for a in [i / 40 * 2 * math.pi for i in range(40)]]
    for i in range(40):
        a, c = pond[i], pond[(i + 1) % 40]
        b.face([(0, -360, -.3), (a[0], a[1], -.3), (c[0], c[1], -.3)], [(0, 0), (a[0] / 8, a[1] / 8), (c[0] / 8, c[1] / 8)], M('PondWater', 0x34504c, 0, .04, coat=1, ntex='water_nrm.jpg', nstr=.2))
        b.quad_uvm([(a[0], a[1], -.3), (c[0], c[1], -.3), (c[0] * 1.06, c[1] * 1.0 - 360 * .0 + (c[1] + 360) * .06, .07), (a[0] * 1.06, a[1] + (a[1] + 360) * .06, .07)], M('PondStone', 0x7d776c, 0, .8), 2)
    WOOD = M('PavilionWood', 0x6a3a26, 0, .6); TILE_ = M('GiwaTile', 0x3c3f44, 0, .6)
    px, py = 40, -345
    b.box((px, py, .4), (8, 8, .8), M('PondStone', 0x7d776c, 0, .8))
    for sx in (-1, 1):
        for sy in (-1, 1): b.box((px + sx * 3.2, py + sy * 3.2, 2.6), (.4, .4, 3.6), WOOD)
    b.box((px, py, 4.6), (8.4, 8.4, .4), WOOD)
    b.cyl((px, py, 4.8), 6.4, 2.2, TILE_, 4, r2=.4) if False else b.cyl((px, py, 4.8), 6.6, 2.0, TILE_, 4, r2=.6)
    # the central plaza with the flag poles and a stage
    b.box((0, 130, .1), (90, 60, .1), PLAZA(), sc=3)
    for k in range(5): b.cyl((-20 + k * 10, 155, .1), .12, 14, STEEL(), 8)
    b.done('yd_park', rt)
    # trees: dense groves, the cherry lines along the edges, open lawns in the middle
    n = 0
    for k in range(1400):
        x = rnd.uniform(x0 + 12, x1 - 12); y = rnd.uniform(y0 + 12, y1 - 12)
        if abs(x) < 12 or (abs(x) < 50 and 100 < y < 160): continue
        if (x / 60) ** 2 + ((y + 360) / 38) ** 2 < 1: continue
        if -80 < y < 60 and abs(x) < 70 and rnd.random() < .8: continue     # open lawn
        kind = 'park' if rnd.random() < .55 else ('zelkova' if rnd.random() < .7 else 'cherry')
        tree_real(rt, (x, y, .05), rnd.uniform(0, 6.28), kind, rnd.uniform(.8, 1.25)); n += 1
    for y in range(y0 + 8, y1 - 8, 9):
        for xx in (x0 + 2.5, x1 - 2.5): tree_real(rt, (xx, y, .05), rnd.uniform(0, 6.28), 'cherry', rnd.uniform(.9, 1.1))
    return n

def hangang_park(rt, outer, rnd):
    """trees along the river strip, lawns, parking, the Yeouinaru ferry pier and a cruise boat"""
    A = offset(outer, lambda n: 30 + 45 * max(0, n.y))
    for i, (x, y) in enumerate(A):
        if i % 2: continue
        if rnd.random() < .7: tree_real(rt, (x + rnd.uniform(-4, 4), y + rnd.uniform(-4, 4), -4), rnd.uniform(0, 6.28), 'park' if rnd.random() < .6 else 'zelkova', rnd.uniform(.8, 1.2))
    for k in range(250):
        i = rnd.randrange(len(outer)); nn = normals(outer)[i]
        if nn.y < .2: continue
        p = Vector(outer[i]) + nn * rnd.uniform(20, 75)
        tree_real(rt, (p.x, p.y, -4), rnd.uniform(0, 6.28), rnd.choice(['park', 'zelkova', 'cherry']), rnd.uniform(.8, 1.2))
    # ferry pier off the north shore near Yeouinaru
    b = B(); px, py = 420, 790
    b.box((px, py, -4.6), (60, 14, 1.6), M('PierDeck', 0x6d6760, 0, .8, tex='concrete_col.jpg'), sc=4)
    b.box((px, py + 4, -1.5), (30, 8, 5), M('PierHouse', 0xeeeeea, 0, .5), sc=3)
    b.box((px, py - 1, -1.0), (30.4, .2, 3), M('PierGlass', 0x2f3a40, 0, .05, emit=0xffe2b8, emit_s=.6))
    b.done('yd_ferry_pier', rt)

def boat(rt, x, y, rz):
    b = B(); n = node('yd_cruise', rt, (x, y, -5.6), (0, 0, rz))
    HULL = M('HullWhite', 0xf2f2ef, 0, .35, coat=.6); DK = M('BoatGlass', 0x22303a, 0, .05, emit=0xffe0b0, emit_s=.8)
    b.prism(chamfer(0, 0, 46, 10, 4), -1.5, 2.2, (HULL, (6, 6)), cap=M('BoatDeck', 0x8a7a66, 0, .7))
    b.prism(chamfer(-2, 0, 30, 7.6, 2.5), 2.2, 4.6, (DK, (6, 6)), cap=HULL)
    b.prism(chamfer(-4, 0, 18, 6.6, 2), 4.6, 6.6, (DK, (6, 6)), cap=HULL)
    b.box((10, 0, 7.4), (2, 2, 1.6), HULL)
    b.done('yd_cruise_body', n)
    clip(n, 'traffic', 'location', [(0, (x, y, -5.6)), (30, (x - 600, y + 40, -5.6)), (60, (x, y, -5.6))])
    clip(n, 'traffic', 'rotation_euler', [(0, (0, 0, rz)), (29.5, (0, 0, rz)), (30.5, (0, 0, rz + math.pi)), (59.5, (0, 0, rz + math.pi)), (60, (0, 0, rz + 2 * math.pi))])

# ------------------------------------------------------------------ bridges
def bridge(rt, name, x, y0, y1, w, kind, rnd, zmax=12.0, rz_tilt=0.0):
    """road bridge from (x, y0) to (x, y1): deck rising from the banks to zmax, piers every 60 m, railings, lamps;
    kind: 'girder' (Mapo), 'box' (Wonhyo), 'arch' (Seogang: a tied arch over the main channel), 'truss' (railway)"""
    n = node(name, rt, (0, 0, 0)); b = B()
    L = y1 - y0; N = max(8, int(L / 30))
    DECK = M('BridgeDeck', 0xb9b6ae, 0, .7, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.5)
    PIER = M('BridgePier', 0xa7a39a, 0, .8, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.8)
    STEELB = {'arch': M('ArchSteel', 0xdfe3e6, .6, .35), 'truss': M('TrussSteel', 0x5b6b66, .6, .45)}.get(kind, M('GirderBlue', 0x58707e, .3, .5))
    zf = lambda t: zmax * math.sin(math.pi * t) ** .6           # deck height profile
    pts = [(x, y0 + L * i / N, zf(i / N)) for i in range(N + 1)]
    for (ax, ay, az), (cx, cy, cz) in zip(pts, pts[1:]):
        h = w / 2
        b.face([(ax - h, ay, az), (ax + h, ay, az), (cx + h, cy, cz), (cx - h, cy, cz)], [((ax - h) / 4, ay / 4), ((ax + h) / 4, ay / 4), ((cx + h) / 4, cy / 4), ((cx - h) / 4, cy / 4)], ASPH())
        th = 2.6 if kind != 'truss' else 1.4
        for sx in (-1, 1):      # deck edge beams
            b.face([(ax + sx * h, ay, az), (cx + sx * h, cy, cz), (cx + sx * h, cy, cz - th), (ax + sx * h, ay, az - th)][::(1 if sx > 0 else -1)],
                   [(ay / 6, 0), (cy / 6, 0), (cy / 6, th / 6), (ay / 6, th / 6)], STEELB if kind in ('girder', 'box') else DECK)
            b.face([(ax + sx * h, ay, az + .02), (cx + sx * h, cy, cz + .02), (cx + sx * (h - 2.5), cy, cz + .02), (ax + sx * (h - 2.5), ay, az + .02)][::(-1 if sx > 0 else 1)],
                   [(0, 0), (1, 0), (1, 1), (0, 1)], PAVE())
        b.face([(ax - h, ay, az - th), (cx - h, cy, cz - th), (cx + h, cy, cz - th), (ax + h, ay, az - th)], [(0, 0), (1, 0), (1, 1), (0, 1)], DECK)
        yy = (ay + cy) / 2; zz = (az + cz) / 2; ang = math.atan2(cz - az, cy - ay)
        for sx in (-1, 1): b.box((x + sx * (h - .2), yy, zz + .6), (.25, math.hypot(cy - ay, cz - az) + .02, 1.1), M('BridgeRail', 0x9ca3a8, .7, .35))
        b.box((x, yy, zz + .12), (.8, math.hypot(cy - ay, cz - az), .25), CONC())      # median barrier
    for i in range(1, N, 2):            # piers
        px, py, pz = pts[i]
        b.box((px, py, (pz - 2.6 - 7.5) / 2), (w * .55, 4.0, pz - 2.6 + 7.5), PIER, sc=4)
        b.box((px, py, pz - 3.4), (w + 1, 4.6, 1.6), PIER, sc=4)
    if kind == 'arch':                 # tied arch over the middle third
        a0, a1 = int(N * .38), int(N * .62); ya, yb = pts[a0][1], pts[a1][1]; zb = zf(.5)
        for sx in (-1, 1):
            prev = None
            for k in range(25):
                t = k / 24; yy = ya + (yb - ya) * t; zz = zb + 42 * math.sin(math.pi * t)
                if prev:
                    py_, pz_ = prev; Lk = math.hypot(yy - py_, zz - pz_)
                    o = B(); o.box((0, 0, 0), (2.2, Lk + .3, 2.2), STEELB); ob = o.done(f'{name}_arch{sx}_{k}', n)
                    ob.location = (x + sx * (w / 2 + .5), (yy + py_) / 2, (zz + pz_) / 2); ob.rotation_euler = (math.atan2(zz - pz_, yy - py_), 0, 0)
                    if k % 2 == 0: b.box((x + sx * (w / 2 + .5), yy, (zz + zb) / 2), (.25, .25, zz - zb), STEELB)
                prev = (yy, zz)
        for k in range(0, 25, 4):
            t = k / 24; yy = ya + (yb - ya) * t; zz = zb + 42 * math.sin(math.pi * t)
            b.box((x, yy, zz), (w + 1, 1.0, 1.0), STEELB)
    if kind == 'truss':
        for i in range(N):
            (ax, ay, az), (cx, cy, cz) = pts[i], pts[i + 1]
            for sx in (-1, 1):
                b.box((x + sx * w / 2, (ay + cy) / 2, az + 9), (.6, cy - ay, .6), STEELB)
                for (p0, p1) in (((ay, az), (cy, cz + 9)), ((ay, az + 9), (cy, cz))):
                    Lk = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
                    o = B(); o.box((0, 0, 0), (.5, Lk, .5), STEELB); ob = o.done(f'{name}_tr{i}{sx}{p0[1]:.0f}', n)
                    ob.location = (x + sx * w / 2, (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2); ob.rotation_euler = (math.atan2(p1[1] - p0[1], p1[0] - p0[0]), 0, 0)
            b.box((x, (ay + cy) / 2, az + 9), (w, .4, .4), STEELB)
    b.done(name + '_deck', n)
    for i in range(0, N + 1, 2):
        px, py, pz = pts[i]
        inst('lamp', lamp_fn, n, (px - w / 2 + .3, py, pz), 0); inst('lamp', lamp_fn, n, (px + w / 2 - .3, py, pz), math.pi)
    return pts

# ------------------------------------------------------------------ block filling
def cells(inner):
    xs = sorted([c for c, _ in CROSS]); ys = sorted([c for c, _ in AXIS])
    wx = dict(CROSS); wy = dict(AXIS)
    X = [-2000] + xs + [2100]; Y = [-800] + ys + [900]
    out = []
    for i in range(len(X) - 1):
        for j in range(len(Y) - 1):
            a = X[i] + (wx.get(X[i], 0) / 2 + SW + 4); b_ = X[i + 1] - (wx.get(X[i + 1], 0) / 2 + SW + 4)
            c = Y[j] + (wy.get(Y[j], 0) / 2 + SW + 4); d = Y[j + 1] - (wy.get(Y[j + 1], 0) / 2 + SW + 4)
            out.append((a, b_, c, d))
    return out

def fits(inner, poly, avoid):
    for x, y in poly:
        if not inside(inner, x, y): return False
        for (ax0, ax1, ay0, ay1) in avoid:
            if ax0 < x < ax1 and ay0 < y < ay1: return False
    return True

def fill_block(rt, inner, cell, zone, rnd, avoid, ctr):
    a, b_, c, d = cell
    made = 0
    if zone == 'apt':
        y = d - 12
        while y - 12 > c:
            x = a + rnd.uniform(4, 14)
            while True:
                Lx = 5.2 * rnd.choice((10, 12, 13, 15))
                if x + Lx > b_: break
                cx, cy = x + Lx / 2, y - 6.25
                poly = rect(cx, cy, Lx + 4, 18)
                if fits(inner, poly, avoid):
                    ctr['dong'] += 1
                    fl = rnd.choice((12, 12, 13, 13, 15)) if rnd.random() < .85 else rnd.randint(18, 24)
                    fr = rnd.choice(['apt_white', 'apt_white', 'apt_cream', 'apt_grey'])
                    sibeom = cx > 1150 and cy > 150     # Sibeom (1971): 24 blocks, 12 floors, white (research/yeouido_areas.md)
                    back = rnd.choice(['apt_corr', 'apt_corr2']); brand = rnd.choice(['SAMIK', 'SAMBU', 'DAEKYO', 'GONGJAK', 'MOKHWA', 'HANYANG', 'EUNHA', 'GWANGJANG', 'MISEONG', 'JANGMI'])
                    if sibeom: fl, fr, brand = 12, 'apt_white', 'SIBEOM'
                    apartment(rt, f'apt_{ctr["dong"]}', cx, cy, 0, Lx, fl, front=fr, back=back,
                              side='apt_side_w' if fr != 'apt_cream' else 'apt_side_c', rnd=rnd, dong=100 + (ctr['dong'] % 20) + 1, brand=brand)
                    avoid.append((cx - Lx / 2 - 3, cx + Lx / 2 + 3, cy - 10, cy + 10)); made += 1
                    for k in range(int(Lx // 10)):     # parked cars and trees between the rows
                        if rnd.random() < .6: car_mix(rt, (cx - Lx / 2 + 5 + k * 10, cy + 13, 0.0), 0, rnd.choice(CAR_COLORS))
                        tree_real(rt, (cx - Lx / 2 + 3 + k * 10, cy - 13, 0.05), rnd.uniform(0, 6.3), rnd.choice(['zelkova', 'park', 'cherry']), rnd.uniform(.8, 1.1))
                x += Lx + rnd.uniform(12, 24)
            y -= rnd.uniform(40, 48)
    else:
        tall = zone == 'cbd'
        for k in range(40):
            w = rnd.uniform(26, 52); dd = rnd.uniform(20, 38)
            cx = rnd.uniform(a + w / 2 + 3, max(a + w / 2 + 3.1, b_ - w / 2 - 3)); cy = rnd.uniform(c + dd / 2 + 3, max(c + dd / 2 + 3.1, d - dd / 2 - 3))
            poly = chamfer(cx, cy, w, dd, rnd.choice((0.01, 3, 6))) if rnd.random() < .5 else rect(cx, cy, w, dd)
            grown = [p for p in rect(cx, cy, w + 10, dd + 10)]
            if not fits(inner, grown, avoid): continue
            if zone == 'shops' or (rnd.random() < .25 and not tall):
                lowrise(rt, f'low_{ctr["b"]}', poly, rnd.randint(3, 6), rnd.choice(['stone_beige', 'stone_grey', 'stone_red', 'cw_dark']), rnd)
            else:
                fl = rnd.randint(22, 52) if tall else rnd.randint(10, 26)
                if cx < PARK_X[0]: fl = min(fl, 12)      # West Yeouido is kept low by the Assembly's height limit (research)
                style = rnd.choice(['cw_blue', 'cw_silver', 'cw_dark', 'cw_green', 'cw_bronze', 'stone_beige', 'stone_grey'] if tall else
                                   ['stone_beige', 'stone_grey', 'stone_red', 'cw_dark', 'cw_silver', 'cw_blue'])
                sb = ((int(fl * .7), rnd.uniform(1.5, 4)),) if (tall and rnd.random() < .5) else ()
                pod = (rnd.choice(['cw_dark', 'stone_grey']), rnd.randint(1, 3)) if rnd.random() < .35 else None
                office(rt, f'off_{ctr["b"]}', poly, fl, style, rnd, setbacks=sb, podium=pod, crown='frame' if rnd.random() < .3 else None,
                       sign=rnd.choice([None, None, 'KURO', 'HANA BANK', 'KB', 'SHINHAN', 'NH', 'MIRAE', 'KIWOOM', 'SK SECURITIES']))
            ctr['b'] += 1; made += 1
            avoid.append((cx - w / 2 - 5, cx + w / 2 + 5, cy - dd / 2 - 5, cy + dd / 2 + 5))
        for k in range(int((b_ - a) // 14)):     # trees on the block edge
            tree_real(rt, (a + 4 + k * 14, c + 1.5, .05), rnd.uniform(0, 6.3), 'zelkova', rnd.uniform(.8, 1.05))
    return made

def zone_of(cx, cy):
    if cx < -690: return 'assembly'
    if PARK_X[0] - 30 < cx < PARK_X[1] + 30: return 'park'
    if cx > 870: return 'apt'
    if cy > 280 and cx > 150: return 'apt'
    if cx > 150: return 'cbd'
    return 'mid'

# ------------------------------------------------------------------ street furniture along the road network
def dress_roads(rt, net, rnd, avoid_trees, moving=False, static=True):
    for (x0, y0, x1, y1, w, kind) in net.segs:
        L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = -uy, ux
        h = w / 2
        lanes = min(3, max(1, int(w / 3.4) // 2)); main = w >= 30
        if moving:
            for sd in (-1, 1):
                for ln in range(min(2, lanes)):
                    off = (ln + .5) * h / lanes
                    if main and CARS[0] < 420:
                        for kk in range(max(1, int(L / 110))):
                            car_moving(rt, x0, y0, ux, uy, nx * sd * off, ny * sd * off, L, rnd.uniform(0, L), sd, rnd); CARS[0] += 1
        if not static: continue
        t = 6.0
        while t < L - 6:
            for sd in (-1, 1):
                px, py = x0 + ux * t + nx * sd * (h + SW - 1.4), y0 + uy * t + ny * sd * (h + SW - 1.4)
                if not any(a < px < b_ and c < py < d for a, b_, c, d in avoid_trees):
                    tree_real(rt, (px, py, .16), rnd.uniform(0, 6.3), 'zelkova' if rnd.random() < .8 else 'ginkgo', rnd.uniform(.85, 1.1))
            t += 11
        t = 15.0; k = 0
        while t < L - 10:
            sd = 1 if k % 2 else -1
            px, py = x0 + ux * t + nx * sd * (h + .6), y0 + uy * t + ny * sd * (h + .6)
            inst('lamp', lamp_fn, rt, (px, py, .16), math.atan2(-ny * sd, -nx * sd))
            t += 32; k += 1
        # queues waiting at the stop lines (the moving traffic is in ka_set_yeouido_traffic)
        for sd in (-1, 1):
            for ln in range(lanes):
                off = (ln + .5) * h / lanes
                stop = L - 8 if sd < 0 else 8
                for q in range(rnd.randint(0, 3)):
                    s = stop - q * 6.5 if sd < 0 else stop + q * 6.5
                    hd = math.atan2(uy, ux) if sd < 0 else math.atan2(-uy, -ux)
                    car_mix(rt, (x0 + ux * s + nx * sd * off, y0 + uy * s + ny * sd * off, .03), hd + math.pi / 2, rnd.choice(CAR_COLORS), rnd)


TRAFFIC_T = 40.0
CARS = [0]
def car_moving(rt, x0, y0, ux, uy, ox, oy, L, s0, sd, rnd):
    col = rnd.choice(CAR_COLORS)
    heading = math.atan2(uy, ux) if sd < 0 else math.atan2(-uy, -ux)
    o = car_mix(rt, (0, 0, .03), heading + math.pi / 2, col, rnd)
    v = rnd.uniform(9, 15)                 # m/s
    dist = v * TRAFFIC_T
    keys = []; sk = []
    for i in range(9):
        tt = TRAFFIC_T * i / 8
        s = (s0 + v * tt) % L
        if sd > 0: s = L - s
        keys.append((tt, (x0 + ux * s + ox, y0 + uy * s + oy, .03)))
    clip(o, 'traffic', 'location', keys, linear=True)
    o.location = keys[0][1]

# ------------------------------------------------------------------ the island
SPOTS_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yd_car_spots.json')
BLDG_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yd_buildings.json')

def island(rt):
    reset_protos(); rnd = random.Random(2026)
    import a_yd_kit; a_yd_kit.CAR_SPOTS = []; a_yd_kit.BLDG = []      # buildings are recorded for the signage GLB      # parked and queued cars go into ka_set_yeouido_cars (the island GLB is near GitHub's 100 MB cap)
    outer = chaikin(SHORE, 3)
    water(rt)
    island_ground(rt, outer)
    net = Net(offset(outer, -35))
    ring_road(rt, outer, rnd, net)
    build_roads(rt, net, rnd)
    yeouido_park(rt, rnd)
    for o in list(rt.children):     # park trees that landed on Uisadang-daero (removed after the fact so the random layout stays put)
        if o.name.startswith('tree_') and ((PARK_X[0] < o.location.x < PARK_X[1] and abs(o.location.y) < 27) or (-76 < o.location.x < -34 and -80 < o.location.y < -34)):
            bpy.data.objects.remove(o, do_unlink=True)     # (the second box keeps the lawn clear for the C-47 in ka_set_yeouido_street)
    hangang_park(rt, outer, rnd)
    # landmarks
    avoid = []
    LM = [(bassembly, -1060, 0, 0, 230), (b63, 1640, 10, 0, 70), (bparc1, 330, 170, 0, 110), (bifc, 330, -150, 0, 120),
          (bkbs, -560, -390, 0, 80), (blgtwin, 700, 540, 0, 90), (bfki, -560, 130, 0, 40), (bgospel, -275, 390, 0, 110),
          (bkrx, 680, -200, 0, 45)]
    for f, x, y, rz, r in LM:
        f(rt, x, y, rz); avoid.append((x - r, x + r, y - r, y + r))
    avoid.append((PARK_X[0] - 20, PARK_X[1] + 20, -500, 650))
    avoid.append((1640 - 165, 1640 - 20, 10 - 30, 10 + 40))     # the 63 Building's long annex running west
    avoid.append((518, 834, 27, 252))       # Brighten Yeouido on the former MBC site (ka_set_yeouido_named)
    # National Assembly campus extras: members' office building, library, Yunjung-ro cherry trees
    office(rt, 'assembly_members_office', rect(-1060, 330, 140, 30), 10, 'stone_grey', rnd)
    office(rt, 'assembly_library', rect(-1300, -150, 70, 50), 6, 'stone_beige', rnd)
    office(rt, 'assembly_hall2', rect(-820, -260, 90, 40), 7, 'stone_grey', rnd)
    for k in range(-1700, -680, 9):
        sp = span(net.inner, k, 'y')
        if sp: tree_real(rt, (k, sp[1] - 4, 0.05), rnd.uniform(0, 6), 'cherry', rnd.uniform(.9, 1.2)); tree_real(rt, (k, sp[0] + 4, 0.05), rnd.uniform(0, 6), 'cherry', rnd.uniform(.9, 1.2))
    ctr = {'b': 0, 'dong': 0}
    pads = B(); safe = offset(outer, -36)
    for cell in cells(net.inner):
        a, b_, c, d = cell
        if b_ - a < 30 or d - c < 30: continue
        zn = zone_of((a + b_) / 2, (c + d) / 2)
        if zn in ('park', 'assembly'): continue
        # paved block pad under the buildings (shrunk until it sits inside the ring road)
        ccx, ccy = (a + b_) / 2, (c + d) / 2; pa, pb, pc, pd = a - 4, b_ + 4, c - 4, d + 4
        for it in range(8):
            if all(inside(safe, x, y) for x, y in ((pa, pc), (pb, pc), (pb, pd), (pa, pd))): break
            pa, pb, pc, pd = ccx + (pa - ccx) * .85, ccx + (pb - ccx) * .85, ccy + (pc - ccy) * .85, ccy + (pd - ccy) * .85
        else: pa = None
        if pa is not None:
            pads.face([(pa, pc, .04), (pb, pc, .04), (pb, pd, .04), (pa, pd, .04)], [(pa / 4, pc / 4), (pb / 4, pc / 4), (pb / 4, pd / 4), (pa / 4, pd / 4)], PLAZA() if zn != 'apt' else PAVE())
        fill_block(rt, net.inner, cell, zn, rnd, avoid, ctr)
    pads.done('yd_block_pads', rt)
    # trees on the open lawns of the Assembly campus and the leftover green
    for k in range(900):
        x, y = rnd.uniform(-1700, 1900), rnd.uniform(-560, 720)
        if not inside(safe, x, y): continue
        if any(a0 < x < a1 and c0 < y < c1 for a0, a1, c0, c1 in avoid): continue
        if x > -690 and rnd.random() < .85: continue
        tree_real(rt, (x, y, 0), rnd.uniform(0, 6), rnd.choice(['park', 'zelkova', 'cherry']), rnd.uniform(.85, 1.25))
    dress_roads(rt, net, rnd, avoid[:9] + [(PARK_X[0] - 1, PARK_X[1] + 1, -480, 630), avoid[10]])
    # bridges
    bridge(rt, 'yd_mapo_bridge', 700, 700, 1720, 26, 'girder', rnd, 13)
    bridge(rt, 'yd_wonhyo_bridge', 1480, 520, 1720, 22, 'box', rnd, 15)
    bridge(rt, 'yd_seogang_bridge', -420, 690, 1720, 26, 'arch', rnd, 16)
    bridge(rt, 'yd_hangang_railway', 2150, -700, 1720, 14, 'truss', rnd, 10)
    for x in (-900, 150, 1100):
        bridge(rt, f'yd_saetgang_bridge_{x}', x, -720, -520, 20, 'girder', rnd, 4)
    print('BUILDINGS', ctr)
    for o in bpy.data.objects:      # dong numbers and signs: 4 curve steps per glyph segment is plenty at street distance
        if o.type == 'FONT': o.data.resolution_u = 3 if '_dong' in o.name or '_brand' in o.name else 4
    import json
    with open(SPOTS_JSON, 'w') as f: json.dump(a_yd_kit.CAR_SPOTS, f)
    print('CAR SPOTS', len(a_yd_kit.CAR_SPOTS)); a_yd_kit.CAR_SPOTS = None
    with open(BLDG_JSON, 'w') as f: json.dump(a_yd_kit.BLDG, f)
    print('BUILDING SPOTS', len(a_yd_kit.BLDG)); a_yd_kit.BLDG = None
    rest(0)

def street_cars(rt):
    """the parked and queued Sketchfab cars that island() recorded in yd_car_spots.json.
    Load it together with ka_set_yeouido (same origin)."""
    import json
    reset_protos()
    for key, x, y, z, rz in json.load(open(SPOTS_JSON)): car_sk(rt, (x, y, z), rz, key)
    rest(0)

# ------------------------------------------------------------------ the opposite banks and the horizon
def far_box(b, poly, H, style, roof=True):
    """a distant building, kept light (no facade bars) but not a plain box: a recessed glass base on towers, a
    setback crown, a parapet band and roof plant, so the far skyline has real silhouettes"""
    from a_yd_kit import SKIN_ON
    keep = SKIN_ON[0]; SKIN_ON[0] = False
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]; cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    w, d = max(xs) - min(xs), max(ys) - min(ys)
    h = int(H * 7.3 + w * 3.1) % 7          # cheap per-building variety without a random stream
    z = 0.0
    if H > 30 and style not in ('shop', 'shop2') and not style.startswith('apt'):
        b.prism(inset(poly, 1.2), 0, 6, (fmat('shop2'), TILE['shop2']), zref=0); z = 6.0   # recessed glass base
    if H > 40 and h < 4 and min(w, d) > 16:
        zs = H * (.78 + .03 * h)
        b.prism(poly, z, zs, (fmat(style), TILE[style]), zref=0, cap=fmat('roof'))
        top = inset(poly, 2.0 + h * .6)
        b.prism(top, zs, H, (fmat(style), TILE[style]), zref=0, cap=fmat('roof') if roof else None)
        b.prism(poly, zs, zs + 1.1, (CONC(), (8, 8)))
        body = top
    else:
        b.prism(poly, z, H, (fmat(style), TILE[style]), zref=0, cap=fmat('roof') if roof else None)
        body = poly
    b.prism(body, H, H + (1.2 if H > 30 else .9), (CONC(), (8, 8)))          # parapet band
    if style.startswith('apt'):
        L = max(w, d)
        for sgn in (-.38, .38):    # stair/lift machine rooms near both ends of a slab
            ox, oy = (cx + sgn * L, cy) if w >= d else (cx, cy + sgn * L)
            b.box((ox, oy, H + 2.2), (5.5, 7, 4.4) if w >= d else (7, 5.5, 4.4), CONC(), sc=4, mtop=fmat('roof'))
    elif H > 30:
        bxs = [p[0] for p in body]; bys = [p[1] for p in body]
        b.box((cx, cy, H + 2), ((max(bxs) - min(bxs)) * .4, (max(bys) - min(bys)) * .4, 4), CONC(), sc=4, mtop=fmat('roof'))
        if h == 5: b.prism(body, H + 1.2, H + 7, (M('CrownFin', 0xcfd3d6, .7, .3, double=True), (6, 6)))
    SKIN_ON[0] = keep

def south_edge(outer):
    """the Yeongdeungpo bank follows the island's south shore across the narrow Saetgang"""
    def f(x):
        xc = min(1800, max(-1650, x)); sp = span(outer, xc, 'y')
        base = sp[0] - 150
        if x < -1650: base -= (-1650 - x) * .35
        if x > 1800: base += (x - 1800) * .1
        return base
    return f

def banks(rt):
    reset_protos(); rnd = random.Random(77); SKIN_ON[0] = False   # across the river the bars are sub-pixel; keep the file light
    outer = chaikin(SHORE, 3); se = south_edge(outer)
    NB = 1780
    b = B(); fb = B()
    GROUND = M('CityGround', 0x7a7872, 0, .8, tex='paving_col.jpg', ntex='paving_nrm.jpg', nstr=.4)
    EG = M('EmbankGrass', 0xcfd6b8, 0, .9, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=.8)
    # north bank (Mapo): straight embankment
    b.quad_uvm([(-7000, NB - 40, -4), (9000, NB - 40, -4), (9000, NB, -4), (-7000, NB, -4)], GRASS(), 6)
    b.quad_uvm([(-7000, NB, -4), (9000, NB, -4), (9000, NB + 40, 0), (-7000, NB + 40, 0)], EG, 6)
    b.quad_uvm([(-7000, NB - 40, -7.5), (9000, NB - 40, -7.5), (9000, NB - 39.9, -4), (-7000, NB - 39.9, -4)], RIPRAP(), 3)
    b.face([(-7000, NB + 40, 0), (9000, NB + 40, 0), (9000, 7000, 0), (-7000, 7000, 0)], [(-700, NB / 10), (900, NB / 10), (900, 700), (-700, 700)], GROUND)
    # south bank (Yeongdeungpo): strips that follow the shore
    xs = list(range(-7000, 9001, 50))
    for x0, x1 in zip(xs, xs[1:]):
        y0, y1 = se(x0), se(x1)
        b.quad_uvm([(x0, y0 + 30, -4), (x1, y1 + 30, -4), (x1, y1, -4), (x0, y0, -4)][::-1], GRASS(), 6)
        b.quad_uvm([(x0, y0, -4), (x1, y1, -4), (x1, y1 - 30, 0), (x0, y0 - 30, 0)][::-1], EG, 6)
        b.quad_uvm([(x0, y0 + 30, -7.5), (x1, y1 + 30, -7.5), (x1, y1 + 30.1, -4), (x0, y0 + 30.1, -4)], RIPRAP(), 3)
        b.face([(x0, -5000, 0), (x1, -5000, 0), (x1, y1 - 30, 0), (x0, y0 - 30, 0)], [(x0 / 10, -500), (x1 / 10, -500), (x1 / 10, (y1 - 30) / 10), (x0 / 10, (y0 - 30) / 10)], GROUND)
        b.box(((x0 + x1) / 2, (y0 + y1) / 2 - 50, .05), (51, 22, .1), ASPH(), rz=math.atan2(y1 - y0, x1 - x0), sc=4)
    b.box((1000, NB + 62, .05), (16000, 26, .1), ASPH(), sc=4)
    b.box((1000, NB + 62, .11), (16000, .3, .02), LINEY())
    for q in (((-30000, -30000), (30000, -5000)), ((-30000, 7000), (30000, 30000)), ((-30000, -5000), (-7000, 7000)), ((9000, -5000), (30000, 7000))):
        (qa, qb), (qc, qd) = q
        b.face([(qa, qb, 0), (qc, qb, 0), (qc, qd, 0), (qa, qd, 0)], [(qa / 40, qb / 40), (qc / 40, qb / 40), (qc / 40, qd / 40), (qa / 40, qd / 40)], M('FarLand', 0x5d6352, 0, .9, tex='grass_col.jpg'))
    b.done('ydb_ground', rt)
    # city: blocks of 130 m; the first rows on each bank get the detailed generators, the rest are far boxes
    n = 0
    STY_O = ['cw_blue', 'cw_silver', 'cw_dark', 'cw_green', 'stone_beige', 'stone_grey', 'stone_red']
    STY_A = ['apt_white', 'apt_cream', 'apt_grey', 'apt_corr', 'apt_corr2']
    for side in (1, -1):
        for x in range(-5200, 7000, 130):
            ytop = NB + 100 if side > 0 else se(x + 65) - 100
            rows = 16 if side > 0 else 12
            for r in range(rows):
                cy = ytop + side * (r * 130 + 65); cx = x + 65
                d = r * 130 + 65 + abs(cx - 300) * .15
                # streets of the grid
                fb.box((cx, cy - side * 65, .04), (130, 12, .08), ASPH(), sc=4); fb.box((cx - 65, cy, .045), (12, 130, .08), ASPH(), sc=4)
                if rnd.random() < .06: continue
                near = r < 2 and -2600 < cx < 4200
                kind = rnd.random()
                if kind < (.55 if side > 0 else .4):       # apartment complex
                    for k in range(rnd.randint(2, 4)):
                        Lx = 5.2 * rnd.choice((10, 12, 14)); fl = rnd.choice((15, 18, 20, 23, 25, 30, 35))
                        ax = cx + rnd.uniform(-30, 30); ay = cy - 45 + k * 30 if k < 3 else cy
                        if near:
                            apartment(rt, f'ydb_apt_{n}_{k}', ax, ay, 0, Lx, fl, front=rnd.choice(STY_A[:3]), back='apt_corr', side='apt_side_w', rnd=rnd, detail=False, crown=rnd.random() < .6)
                        else:
                            far_box(fb, rect(ax, ay, Lx, 12.5), fl * 2.8 + 3, rnd.choice(STY_A))
                else:
                    for k in range(rnd.randint(2, 5)):
                        w = rnd.uniform(20, 55); dd = rnd.uniform(18, 40)
                        ox, oy = cx + rnd.uniform(-60 + w / 2, 60 - w / 2), cy + rnd.uniform(-60 + dd / 2, 60 - dd / 2)
                        fl = rnd.choice((3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40)) if rnd.random() < .85 else rnd.randint(40, 60)
                        if near and fl > 6:
                            office(rt, f'ydb_off_{n}_{k}', rect(ox, oy, w, dd), fl, rnd.choice(STY_O), rnd)
                        else:
                            far_box(fb, rect(ox, oy, w, dd), fl * 3.8 + (4 if fl < 7 else 0), rnd.choice(STY_O + ['shop', 'shop2'] if fl < 7 else STY_O))
                if rnd.random() < .7:
                    for k in range(3): inst('ftree', tree_fn('park', 3 + k), rt, (cx + rnd.uniform(-60, 60), cy + rnd.uniform(-60, 60), 0), rnd.uniform(0, 6), rnd.uniform(.9, 1.4))
                n += 1
    fb.done('ydb_far_city', rt)
    # trees along both embankments
    for x in range(-5000, 7000, 14):
        inst('ftree', tree_fn('park', 3), rt, (x, NB + 30, 0), rnd.uniform(0, 6), rnd.uniform(.9, 1.3))
        inst('ftree', tree_fn('park', 4), rt, (x, se(x) - 25, 0), rnd.uniform(0, 6), rnd.uniform(.9, 1.3))
    # Bamseom (the bird sanctuary islet under Seogang Bridge)
    bm = B(); P = [(-420 + math.cos(a) * 260, 1220 + math.sin(a) * 70 * (1 + .2 * math.sin(2 * a))) for a in [i / 32 * 2 * math.pi for i in range(32)]]
    fan(bm, P, -4.6, GRASS(), 6); bm.done('ydb_bamseom', rt)
    for k in range(160):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .9)
        tree_real(rt, (-420 + math.cos(a) * 240 * r, 1220 + math.sin(a) * 60 * r, -4.6), rnd.uniform(0, 6), 'park', rnd.uniform(.8, 1.3))
    # Namsan with N Seoul Tower, Gwanaksan, and a ring of mountains on the horizon (forest-covered, ridged)
    FOREST = M('ForestFar', 0x33452c, 0, .95, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=2.0)
    from mathutils import noise as _nz
    def hill(name, cx, cy, R, H, seed, n_=72, rings=18):
        h = B(); rows = []
        for i in range(rings + 1):
            t = i / rings; row = []
            for j in range(n_):
                a = j / n_ * 2 * math.pi; k = 1 + .22 * math.sin(3 * a + seed) + .08 * math.sin(7 * a + seed * 2)
                rr = R * (1 - t) * k
                px, py = cx + math.cos(a) * rr, cy + math.sin(a) * rr
                ridge = _nz.noise(Vector((px / (R * .35), py / (R * .35), seed))) * .22 + _nz.noise(Vector((px / (R * .1), py / (R * .1), seed + 3))) * .07
                z = H * ((1 - (1 - t) ** 2.2) * (1 + ridge)) if i else 0.0
                row.append((px, py, max(0.0, z)))
            rows.append(row)
        for i in range(rings):
            for j in range(n_):
                p = [rows[i][j], rows[i][(j + 1) % n_], rows[i + 1][(j + 1) % n_], rows[i + 1][j]]
                if i == rings - 1: h.face([p[0], p[1], p[2]], [(q[0] / 40, q[1] / 40) for q in p[:3]], FOREST)
                else: h.face(p, [(q[0] / 40, q[1] / 40) for q in p], FOREST)
        h.done(name, rt)
    hill('ydb_namsan', 3590, 5130, 1100, 262, 1)
    tw = B()
    tw.cyl((3590, 5130, 250), 4.5, 125, M('TowerConc', 0xd9d7d0, 0, .6), 16, r2=3.2)
    tw.cyl((3590, 5130, 368), 15, 14, M('TowerDeck', 0x2f3940, .4, .2, emit=0xffe0b0, emit_s=1.2), 24)
    tw.cyl((3590, 5130, 382), 11, 6, M('TowerConc', 0xd9d7d0, 0, .6), 24)
    tw.cyl((3590, 5130, 388), 1.6, 95, M('TowerMast', 0xd84a3a, .3, .5, emit=0xff4030, emit_s=.4), 8, r2=.6)
    tw.done('ydb_nseoul_tower', rt)
    hill('ydb_gwanaksan', 7300, -7300, 3200, 630, 2)
    for k in range(16):
        a = math.radians(-40 + k * 22); R = rnd.uniform(11000, 16000)
        hill(f'ydb_ridge{k}', 1000 + math.cos(a) * R, 1500 + math.sin(a) * R, rnd.uniform(2500, 4200), rnd.uniform(300, 800), k + 10, 48, 12)
    print('BANK BLOCKS', n)
    rest(0)

# ------------------------------------------------------------------ moving things, in a light GLB of their own
def traffic(rt):
    """cars driving the main roads on a 40 s loop, the river cruise boat, and the aerial flythrough camera.
    Load it together with ka_set_yeouido (same origin)."""
    reset_protos(); rnd = random.Random(2026)
    outer = chaikin(SHORE, 3)
    net = Net(offset(outer, -35)); build_roads(rt, net, rnd)
    for o in list(rt.children):
        if o.name.startswith('yd_road'): bpy.data.objects.remove(o, do_unlink=True)
    dress_roads(rt, net, random.Random(5), [], moving=True, static=False)
    boat(rt, 440, 820, 0)
    # aerial flythrough: west over the Assembly, along the park, through the towers, round the 63 Building
    flycam(rt, [(0, (-2200, -900, 380), (math.radians(68), 0, math.radians(-60))),
                (12, (-700, -700, 260), (math.radians(70), 0, math.radians(-35))),
                (24, (100, -650, 180), (math.radians(78), 0, math.radians(-10))),
                (36, (900, -500, 160), (math.radians(80), 0, math.radians(15))),
                (48, (1900, -420, 140), (math.radians(82), 0, math.radians(50))),
                (60, (2300, 300, 160), (math.radians(80), 0, math.radians(110)))])
    print('MOVING CARS', CARS[0])
    rest(0)

island.keep_origin = True; banks.keep_origin = True; traffic.keep_origin = True; street_cars.keep_origin = True
ASSETS = {'ka_set_yeouido': island, 'ka_set_yeouido_banks': banks, 'ka_set_yeouido_traffic': traffic, 'ka_set_yeouido_cars': street_cars}
if __name__ == '__main__': run(ASSETS)
