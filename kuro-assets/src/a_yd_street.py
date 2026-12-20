"""Yeouido street, park and riverside detail, in a GLB of its own (the island GLB sits near GitHub's 100 MB cap).
ka_set_yeouido_street  load it together with ka_set_yeouido (same origin):
  streets   Korean horizontal 4-lamp signals on mast arms with blue road-name plates, pedestrian signals,
            yellow tactile paving at every crosswalk and a guide line along the sidewalks, lane arrows, manholes,
            median guard fences on the wide roads, bus shelters with arrival screens, benches, twin bins, hydrants,
            utility cabinets, bollards, tree grates, glass metro entrances (Yeouido, Yeouinaru, National Assembly)
            with line-number posts, Seoul public-bike racks
  park      Yeouido Park: lamps and benches along the promenade, the C-47 transport plane on display, toilets,
            info boards, drinking fountains
  river     Yeouido Hangang Park: river railing and lamps, stepped river stands, the Mulbit floating stage,
            riverside convenience pavilions, shade canopies, Seoul Marina pontoons with yachts
Everything repeated is an instance of one shared mesh, so the GLB stays small."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_yd_kit import *
import a_set_yeouido as Y
from lm_common import run
SW = Y.SW
from mathutils import Vector

# ------------------------------------------------------------------ materials
POLE = lambda: M('SignalPole', 0x3f4448, .6, .45)
SIGB = lambda: M('SignalBody', 0x222528, .3, .5)
LENS = lambda: M('SignalLensOff', 0x15181a, 0, .08)
GRN = lambda: M('SignalGreen', 0x12e07a, 0, .1, emit=0x19ff8c, emit_s=30)
REDL = lambda: M('SignalRed', 0xff2a14, 0, .1, emit=0xff2a10, emit_s=30)
AMB = lambda: M('SignalAmberOff', 0x3a2a08, 0, .1)
BLUE = lambda: M('RoadSignBlue', 0x1d4fa3, 0, .4)
WHITE = lambda: M('SignTextWhite', 0xffffff, 0, .4)
TACT = lambda: M('TactileYellow', 0xe7c21b, 0, .6)
FENCE = lambda: M('MedianFence', 0xe6e8e6, .3, .45)
FENCEY = lambda: M('MedianFenceYellow', 0xe9b200, 0, .35, emit=0xe9b200, emit_s=.2)
SHGLASS = lambda: M('ShelterGlass', 0xb8c8cc, 0, .03, alpha=.25, double=True)
SHFRAME = lambda: M('ShelterFrame', 0x4c5258, .7, .35)
BIT = lambda: M('BusInfoScreen', 0x1a0e02, 0, .2, emit=0xffa21a, emit_s=6)
ADBOX = lambda: M('AdLightbox', 0xf4efe6, 0, .3, emit=0xfff4e2, emit_s=4)
WOODB = lambda: M('BenchWood', 0x8a6040, 0, .6)
CAST = lambda: M('CastIron', 0x24272a, .6, .5)
REDH = lambda: M('HydrantRed', 0xc4161c, .2, .45)
CABG = lambda: M('CabinetGrey', 0x9da3a1, .2, .5)
GRATE = lambda: M('TreeGrate', 0x2b2c2d, .6, .55)
MULCH = lambda: M('TreeMulch', 0x3b2e22, 0, .95)
STONE = lambda: M('BollardStone', 0x9e9a92, 0, .7)
L5 = lambda: M('Line5Purple', 0x996cac, 0, .4, emit=0x996cac, emit_s=1.2)
L9 = lambda: M('Line9Gold', 0xbdb092, 0, .4, emit=0xbdb092, emit_s=1.2)
METRO_W = lambda: M('MetroFascia', 0x2b3036, .3, .4)
METRO_LIT = lambda: M('MetroInterior', 0xf0ede6, 0, .5, emit=0xfff3e0, emit_s=2.2)
BIKEG = lambda: M('PublicBikeGreen', 0x1f9e55, .2, .45)
BIKEW = lambda: M('PublicBikeWhite', 0xe8ece9, .2, .45)
TYRE = lambda: M('BikeTyre', 0x111111, 0, .8)
PLANE = lambda: M('C47Skin', 0xa9aeab, .55, .42)
PLANED = lambda: M('C47Dark', 0x2b3133, .3, .5)
PLANEW = lambda: M('C47Window', 0x1b2226, 0, .1, coat=.5)
ROUND = lambda: M('ROKAFRoundel', 0x1f3f8a, 0, .5)
TENT = lambda: M('ShadeFabric', 0xf2f0ea, 0, .7, double=True)
STAGE = lambda: M('StageDeck', 0x6b6660, 0, .6)
LED = lambda: M('StageLED', 0x9ad7ff, 0, .2, emit=0x8fd0ff, emit_s=8)
HULL = lambda: M('YachtHull', 0xf4f4f2, 0, .25, coat=.6)
TEAK = lambda: M('YachtTeak', 0x9b7552, 0, .6)
PONT = lambda: M('PontoonDeck', 0x8c8780, 0, .75)
RAIL = lambda: M('RiverRail', 0x6a7077, .7, .35)
PLAMP = lambda: M('ParkLampGlow', 0xfff1d8, 0, .3, emit=0xffdcaa, emit_s=12)

# ------------------------------------------------------------------ shape helpers
def slab(b, pts, off, m):
    """flat polygon pts (3D, planar) extruded by vector off: both faces and the sides"""
    n = len(pts); q = [(p[0] + off[0], p[1] + off[1], p[2] + off[2]) for p in pts]
    b.face(list(pts)[::-1], [(0, 0)] * n, m); b.face(q, [(0, 0)] * n, m)
    for i in range(n):
        j = (i + 1) % n; b.quad_uvm([pts[i], pts[j], q[j], q[i]], m, 1.0)

def loft_x(b, rings, m, n=14, cap0=True, cap1=True, yc=0.0):
    """tube along x: rings = [(x, ry, rz, zc)], elliptical sections centred on y = yc"""
    R = [[(x, yc + ry * math.cos(2 * math.pi * k / n), zc + rz * math.sin(2 * math.pi * k / n)) for k in range(n)] for x, ry, rz, zc in rings]
    for a, c in zip(R, R[1:]):
        for k in range(n):
            l = (k + 1) % n; b.quad_uvm([a[k], c[k], c[l], a[l]], m, 1.0)
    if cap0: b.face(R[0], [(0, 0)] * n, m)
    if cap1: b.face(R[-1][::-1], [(0, 0)] * n, m)

def bar(b, p, q, w, m):
    """square bar of width w from p to q (any direction)"""
    from mathutils import Vector as V
    p, q = V(p), V(q); e = q - p
    if e.length < 1e-4: return
    up = V((0, 0, 1)) if abs(e.normalized().z) < .95 else V((1, 0, 0))
    s1 = e.cross(up).normalized() * w / 2; s2 = e.cross(s1).normalized() * w / 2
    c = [p - s1 - s2, p + s1 - s2, p + s1 + s2, p - s1 + s2]; t = [x + e for x in c]
    for i in range(4):
        j = (i + 1) % 4; b.quad_uvm([c[i], c[j], t[j], t[i]], m, 1.0)

# ------------------------------------------------------------------ prototypes (local frame: see each)
def sig_mast_fn(L, state):
    """pole at the origin, arm along +x (length L), lamps facing +y. state: 'go' (green) or 'stop' (red)"""
    def f(b):
        b.cyl((0, 0, 0), .16, 7.4, POLE(), 10, r2=.12)
        b.box((L / 2, 0, 6.7), (L, .18, .2), POLE())
        bar(b, (0, 0, 5.2), (L * .45, 0, 6.6), .09, POLE())
        b.box((1.9, .16, 6.7), (2.6, .06, .6), BLUE())                      # road-name plate (text added outside)
        for hx in ([L - .9, L - 4.6] + ([L - 8.3] if L > 10 else [])):
            b.box((hx, .05, 6.33), (.06, .06, .3), POLE())
            b.box((hx, 0, 6.0), (1.62, .34, .4), SIGB())
            for i, lm in enumerate([REDL if state == 'stop' else LENS, AMB, LENS, GRN if state == 'go' else LENS]):
                lx = hx - .6 + i * .4
                b.box((lx, .18, 6.0), (.27, .03, .27), lm())
                b.box((lx, .3, 6.17), (.32, .22, .03), SIGB())          # visor
        b.box((0, -.18, 2.6), (.3, .14, .5), CABG())                       # controller box
    return f

def ped_fn(b):
    """two pedestrian heads: A faces -y (red man lit), B faces -x (green man lit)"""
    b.cyl((0, 0, 0), .075, 3.3, POLE(), 8)
    b.box((0, -.22, 2.75), (.34, .28, .74), SIGB()); b.box((0, -.37, 2.95), (.24, .02, .26), REDL()); b.box((0, -.37, 2.6), (.24, .02, .26), LENS())
    b.box((-.22, 0, 2.75), (.28, .34, .74), SIGB()); b.box((-.37, 0, 2.6), (.02, .24, .26), GRN()); b.box((-.37, 0, 2.95), (.02, .24, .26), LENS())
    b.box((0, -.09, 1.15), (.12, .08, .18), M('PushButton', 0xe3c21a, 0, .4))

def shelter_fn(b):
    """bus shelter 9 m along x, road side toward -y"""
    for x in (-4.4, 0, 4.4):
        b.box((x, .8, 1.35), (.1, .1, 2.7), SHFRAME()); b.box((x, -.75, 1.35), (.1, .1, 2.7), SHFRAME())
    b.box((0, 0, 2.78), (9.4, 2.0, .14), SHFRAME())
    b.box((0, 0, 2.7), (9.2, 1.8, .02), M('ShelterSoffit', 0xeeeeea, 0, .5, emit=0xfff2de, emit_s=1.0))
    b.box((-2.2, .86, 1.45), (4.3, .03, 2.3), SHGLASS()); b.box((2.2, .86, 1.45), (4.3, .03, 2.3), SHGLASS())
    b.box((-4.42, 0, 1.45), (.03, 1.5, 2.3), SHGLASS())
    b.box((4.42, .05, 1.35), (.12, 1.4, 2.1), ADBOX())
    b.box((-1, .55, .45), (5.2, .45, .06), WOODB()); [b.box((x, .55, .22), (.08, .4, .44), CAST()) for x in (-3.4, -1, 1.4)]
    b.box((0, -.72, 2.35), (1.5, .08, .4), BIT())
    b.cyl((5.6, -.55, 0), .05, 3.0, SHFRAME(), 8); b.box((5.6, -.55, 2.8), (.05, .55, .55), BLUE())

def bench_fn(b):
    b.box((0, 0, .44), (1.8, .45, .05), WOODB()); b.box((0, .22, .75), (1.8, .05, .35), WOODB())
    for x in (-.75, .75): b.box((x, .05, .22), (.07, .5, .44), CAST()); b.box((x, .23, .6), (.07, .06, .5), CAST())

def bins_fn(b):
    for x, c in ((-.33, 0x3f6f4c), (.33, 0x6b6e70)):
        b.box((x, 0, .5), (.58, .5, 1.0), M(f'Bin{c:06x}', c, .4, .45)); b.box((x, 0, 1.03), (.62, .54, .06), CAST())

def hydrant_fn(b):
    b.cyl((0, 0, 0), .14, .7, REDH(), 12); b.cyl((0, 0, .7), .16, .12, REDH(), 12, r2=.08)
    b.box((0, 0, .5), (.46, .1, .1), REDH())

def cabinet_fn(b):
    b.box((0, 0, .7), (1.1, .5, 1.4), CABG()); b.box((0, -.26, .9), (.5, .02, .3), M('CabinetSticker', 0xd8dcd8, 0, .5))

def bollard_fn(b):
    b.cyl((0, 0, 0), .11, .8, STONE(), 10); b.cyl((0, 0, .8), .11, .06, STONE(), 10, r2=.07)

def grate_fn(b):
    b.box((0, 0, .005), (1.6, 1.6, .01), GRATE()); b.cyl((0, 0, .005), .45, .012, MULCH(), 12)

def manhole_fn(b):
    b.cyl((0, 0, 0), .36, .013, CAST(), 14)

def fence_fn(b):
    """median guard fence panel 2.5 m along x"""
    b.box((-1.25, 0, .5), (.07, .07, 1.0), FENCE())
    b.box((0, 0, .96), (2.5, .05, .07), FENCE()); b.box((0, 0, .12), (2.5, .05, .05), FENCE())
    b.box((0, 0, .82), (2.5, .056, .1), FENCEY())
    for k in range(7): b.box((-1.05 + k * .35, 0, .5), (.025, .025, .8), FENCE())

def metro_fn(line_mats):
    """glass entrance 7.6 x 3.2, opening at +x, line posts at -x end"""
    def f(b):
        b.box((0, 0, 3.3), (7.8, 3.4, .22), METRO_W())
        b.box((0, 0, 3.17), (7.6, 3.2, .03), METRO_LIT())
        for sy in (-1, 1):
            b.box((0, sy * 1.6, 1.6), (7.6, .04, 3.1), SHGLASS())
            for x in (-3.8, -1.3, 1.3, 3.8): b.box((x, sy * 1.6, 1.6), (.08, .08, 3.2), SHFRAME())
        b.box((-3.8, 0, 1.6), (.04, 3.2, 3.1), SHGLASS())
        b.box((-1, 0, .17), (5.6, 2.8, .02), METRO_LIT())                      # lit stair landing
        for k in range(6): b.box((1.2 - k * .5, 0, .2 + k * .0), (.3, 2.6, .04), M('StairNosing', 0xd4af37, .5, .4))
        b.box((-3.7, 0, 1.6), (.06, 3.0, 3.0), M('MetroBackWall', 0xdedad2, 0, .5, emit=0xfff3e0, emit_s=.9))
        b.box((0, -1.72, 3.3), (5.0, .03, .16), METRO_LIT())                  # lit fascia strip
        for i, lm in enumerate(line_mats):
            b.cyl((-4.6, -1.4 + i * .0, 0), .06, 2.9, SHFRAME(), 8)
            b.cyl((-4.6 + i * .0, -1.4 - .0, 2.4 - i * .7), .3, .08, lm(), 16)
    return f

def bikerack_fn(n):
    def f(b):
        b.box((0, 0, .05), (n * .8 + .6, .9, .1), M('DockBase', 0x585d61, .4, .5))
        for k in range(n):
            x = -n * .4 + .4 + k * .8
            b.box((x, .35, .45), (.12, .12, .9), BIKEG())
            for wy in (-.55, .55):                                               # wheels as 8-sided rings
                for i in range(8):
                    a0, a1 = i * math.pi / 4, (i + 1) * math.pi / 4
                    bar(b, (x, wy + .33 * math.cos(a0) - .1, .36 + .33 * math.sin(a0)), (x, wy + .33 * math.cos(a1) - .1, .36 + .33 * math.sin(a1)), .05, TYRE())
            bar(b, (x, -.65, .36), (x, -.05, .75), .05, BIKEW()); bar(b, (x, -.05, .75), (x, .45, .36), .05, BIKEW())
            bar(b, (x, -.05, .75), (x, -.15, .95), .04, BIKEW()); b.box((x, -.15, .97), (.5, .05, .04), CAST())
            b.box((x, -.4, .8), (.12, .25, .2), BIKEG())                         # front basket
    return f

def parklamp_fn(b):
    b.cyl((0, 0, 0), .07, 3.8, CAST(), 8, r2=.05); b.cyl((0, 0, 3.8), .22, .45, SHGLASS(), 8, r2=.18)
    b.cyl((0, 0, 3.86), .12, .3, PLAMP(), 8); b.cyl((0, 0, 4.25), .26, .12, CAST(), 8, r2=.05)

def rail_fn(b):
    """river railing panel 2.4 m along x"""
    b.box((-1.2, 0, .55), (.08, .08, 1.1), RAIL()); b.box((0, 0, 1.08), (2.4, .1, .05), RAIL())
    b.box((0, 0, .6), (2.4, .03, .03), RAIL()); b.box((0, 0, .25), (2.4, .03, .03), RAIL())

def toilet_fn(b):
    b.box((0, 0, 1.6), (9, 5, 3.2), M('ToiletWall', 0xcfc8bb, 0, .7)); b.box((0, 0, 3.35), (10, 6, .3), M('ToiletRoof', 0x4f5356, .3, .5))
    for x in (-2.5, 2.5): b.box((x, -2.52, 1.1), (1.0, .04, 2.2), M('ToiletDoor', 0x3a4f63, .2, .5))
    b.box((0, -2.53, 2.7), (3.6, .03, .4), ADBOX())

def board_fn(b):
    b.box((0, 0, 1.2), (1.6, .12, 1.4), M('ParkBoard', 0x2f4a3a, 0, .5)); b.box((0, -.07, 1.25), (1.4, .02, 1.1), M('ParkMap', 0xe4dfcf, 0, .5, emit=0xfff6e6, emit_s=.4))
    for x in (-.7, .7): b.box((x, 0, .25), (.1, .1, .5), CAST())

def fountain_fn(b):
    b.cyl((0, 0, 0), .22, .9, STONE(), 10, r2=.18); b.cyl((0, 0, .9), .25, .06, STEEL(), 10)

def kiosk_fn(b):
    """riverside convenience pavilion 10 x 6, glass front at -y"""
    b.box((0, .3, 1.7), (10, 5.4, 3.4), M('KioskWall', 0xe9e7e1, 0, .6))
    b.box((0, -2.5, 1.5), (9.6, .05, 2.8), SHGLASS()); b.box((0, -2.2, 1.6), (9.4, .05, 3.0), METRO_LIT())
    b.box((0, -.2, 3.55), (11.4, 7.4, .25), M('KioskRoof', 0xffffff, 0, .5))
    b.box((0, -3.92, 3.55), (11.4, .06, .26), M('KioskBand', 0x2d7f4f, 0, .4, emit=0x3fd07a, emit_s=2.5))
    for x in (-3.5, 0, 3.5):
        b.box((x, -5.2, .75), (1.6, .8, .05), WOODB()); b.cyl((x, -5.2, 0), .05, .75, CAST(), 6)
        b.cyl((x, -5.2, .78), .05, 1.6, CAST(), 6); b.cyl((x, -5.2, 2.3), 1.3, .5, M(f'Parasol{x:+.0f}', [0xd94b3a, 0x2e6fb8, 0xe0b23a][int(x / 3.5) + 1], 0, .7, double=True), 10, r2=.02)

def canopy_fn(b):
    """white tension shade 6 x 6 on four posts"""
    for sx in (-1, 1):
        for sy in (-1, 1): b.cyl((sx * 2.8, sy * 2.8, 0), .06, 2.6, STEEL(), 8)
    ap = (0, 0, 3.6); c = [(-3, -3, 2.6), (3, -3, 2.6), (3, 3, 2.6), (-3, 3, 2.6)]
    for i in range(4): b.face([c[i], c[(i + 1) % 4], ap], [(0, 0), (1, 0), (.5, 1)], TENT())
    b.cyl((0, 0, 2.6), .05, 1.0, STEEL(), 6)
    for x in (-1.2, 1.2): b.box((x, 0, .72), (.8, 1.8, .05), WOODB()); b.box((x, -1.2, .42), (.8, .3, .05), WOODB()); b.box((x, 1.2, .42), (.8, .3, .05), WOODB())

def yacht_fn(L):
    def f(b):
        w = L * .3
        hull = [(-L / 2, -w / 2), (L * .2, -w / 2), (L / 2, 0), (L * .2, w / 2), (-L / 2, w / 2)]
        slab(b, [(x, y, -.6) for x, y in hull], (0, 0, 1.4), HULL())
        slab(b, [(x * .97, y * .9, .82) for x, y in hull], (0, 0, .04), TEAK())
        b.box((-L * .08, 0, 1.25), (L * .34, w * .6, .8), HULL()); b.box((-L * .08, 0, 1.3), (L * .34 + .02, w * .62, .25), PLANEW())
        b.cyl((L * .06, 0, .86), .07, L * 1.15, STEEL(), 8, r2=.04); bar(b, (L * .06, 0, 2.2), (-L * .42, 0, 2.0), .07, STEEL())
        bar(b, (L * .06, 0, .86 + L * 1.1), (L / 2, 0, .9), .015, STEEL()); bar(b, (L * .06, 0, .86 + L * 1.1), (-L / 2, 0, .9), .015, STEEL())
    return f

# ------------------------------------------------------------------ the C-47 on display in Yeouido Park (19.4 m long, 29 m span)
def c47(rt, x, y, rz):
    b = B()
    rings = [(-9.7, .25, .35, 3.4), (-7.5, .7, .85, 3.0), (-3, 1.25, 1.35, 2.6), (2, 1.3, 1.4, 2.5), (6.5, 1.15, 1.25, 2.4),
             (8.6, .85, .95, 2.45), (9.4, .45, .55, 2.55), (9.7, .1, .15, 2.6)]
    rings = [(-xx, ry, rz_, zc) for xx, ry, rz_, zc in rings][::-1]       # nose toward +x
    loft_x(b, rings, PLANE(), 16)
    for sy in (-1, 1):   # wing: 29 m span, tapered, slight dihedral
        root = [(2.6, sy * 1.2, 1.55), (-1.6, sy * 1.2, 1.55)]; tip = [(-.6, sy * 14.5, 2.4), (.9, sy * 14.5, 2.4)]
        pts = [root[0], tip[1], tip[0], root[1]] if sy > 0 else [root[1], tip[0], tip[1], root[0]]
        slab(b, pts, (0, 0, .28), PLANE())
        loft_x(b, [(-1.2, .55, .55, 1.6), (1.8, .62, .62, 1.62), (3.1, .55, .55, 1.65), (3.3, .2, .2, 1.65)], PLANE(), 12, yc=sy * 5.0)
        b.box((3.4, sy * 5.0, 1.65), (.05, .22, 3.4), PLANED()); b.box((3.4, sy * 5.0, 1.65), (.05, 3.4, .22), PLANED())
        b.box((.6, sy * 5.0, .55), (.2, .2, 1.1), PLANED()); b.box((.6, sy * 5.0, .45), (.9, .3, .9), TYRE())
        b.cyl((-1.2, sy * 7.5, 1.85), .5, .02, ROUND(), 16)                 # roundel on the wing top
    tail = [(-8.0, 0, 3.0), (-9.8, 0, 3.2), (-10.3, 0, 7.0), (-9.3, 0, 7.0)]
    slab(b, tail, (0, .12, 0), PLANE())
    for sy in (-1, 1):
        st = [(-7.8, 0, 3.1), (-9.9, sy * 0, 3.1), (-9.9, sy * 4.3, 3.2), (-8.9, sy * 4.3, 3.2)]
        slab(b, st if sy > 0 else st[::-1], (0, 0, .14), PLANE())
    for k in range(7): b.box((4.5 - k * 1.6, 0, 2.95), (.55, 2.62, .4), PLANEW())     # cabin windows
    b.box((8.3, 0, 3.15), (.9, 1.5, .45), PLANEW())                                     # cockpit glazing
    b.box((-9.0, 0, .35), (.25, .2, .7), PLANED())                                       # tail wheel
    b.box((0, 0, .05), (26, 34, .1), M('PlanePad', 0x8b8780, 0, .8, tex='concrete_col.jpg'))
    o = b.done('yd_park_c47', rt)
    o.location = (x, y, .05); o.rotation_euler = (0, 0, rz)
    return o

# ------------------------------------------------------------------ build
NAMES_AXIS = {0: 'Uisadang-daero', 270: 'Yeouinaru-ro', -300: 'Gukjegeumyung-ro'}
NAMES_CROSS = {-150: 'Yeoui-daero', 150: 'Yeouigongwon-ro'}

def street(rt):
    reset_protos(); rnd = random.Random(31)
    outer = Y.chaikin(Y.SHORE, 3)
    net = Y.Net(Y.offset(outer, -35)); inter = Y.build_roads(rt, net, random.Random(2026))
    for o in list(rt.children):
        if o.name.startswith('yd_road'): bpy.data.objects.remove(o, do_unlink=True)
    paint = B()
    # --- along every road segment
    LM = [(-1060, 0, 230), (1640, 10, 70), (330, 170, 110), (330, -150, 120), (-560, -390, 80), (700, 540, 90), (-560, 130, 40), (-275, 390, 110), (680, -200, 45)]
    avoid_trees = [(x - r, x + r, y - r, y + r) for x, y, r in LM] + [(Y.PARK_X[0] - 1, Y.PARK_X[1] + 1, -480, 630), (1640 - 165, 1640 - 20, 10 - 30, 10 + 40)]
    shelters = 0
    for (x0, y0, x1, y1, w, kind) in net.segs:
        L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = -uy, ux
        h = w / 2; hd = math.atan2(uy, ux); lanes = max(1, int(w / 3.4) // 2)
        P = lambda t, o: (x0 + ux * t + nx * o, y0 + uy * t + ny * o)
        for sd in (-1, 1):
            # tactile guide line along the sidewalk and the warning pads at both crosswalks
            a, c_ = P(10, sd * (h + 2.6)), P(L - 10, sd * (h + 2.6))
            Y.flatmark(paint, ((a[0] + c_[0]) / 2, (a[1] + c_[1]) / 2, .166), (L - 20, .3), TACT(), hd)
            for e in (3.5, L - 3.5):
                p = P(e, sd * (h + .55)); Y.flatmark(paint, (p[0], p[1], .167), (5.4, .6), TACT(), hd)
                for dt in (-3.1, 3.1):
                    p = P(e + dt, sd * (h + .35)); inst('bollard', bollard_fn, rt, (p[0], p[1], .16))
            # tree grates under the street trees (same spacing as dress_roads)
            t = 6.0
            while t < L - 6:
                px, py = P(t, sd * (h + SW - 1.4))
                if not any(a_ < px < b_ and c2 < py < d2 for a_, b_, c2, d2 in avoid_trees):
                    inst('grate', grate_fn, rt, (px, py, .16), hd)
                    if rnd.random() < .12 and 20 < t < L - 20:          # a bench between two trees, facing the road
                        q = P(t + 5.5, sd * (h + SW - 1.4)); inst('bench', bench_fn, rt, (q[0], q[1], .16), hd + (math.pi if sd < 0 else 0))
                t += 11
            # bins near both ends, hydrants, cabinets
            for e in (12, L - 12):
                p = P(e, sd * (h + SW - .5)); inst('bins', bins_fn, rt, (p[0], p[1], .16), hd + (math.pi if sd > 0 else 0))
            t = 50.0
            while t < L - 30:
                p = P(t, sd * (h + .55)); inst('hydrant', hydrant_fn, rt, (p[0], p[1], .16), hd); t += 110
            t = 33.0
            while t < L - 30:
                if rnd.random() < .5:
                    p = P(t, sd * (h + SW - .45)); inst('cabinet', cabinet_fn, rt, (p[0], p[1], .16), hd + (0 if sd > 0 else math.pi))
                t += 95
            # bus shelters on the main roads, between lamp posts
            if w >= 26 and L > 160:
                t = 15 + 32 * 3 + 16
                while t < L - 60:
                    p = P(t, sd * (h + 1.7))
                    inst('shelter', shelter_fn, rt, (p[0], p[1], .16), math.atan2(ny * sd, nx * sd) - math.pi / 2); shelters += 1
                    t += 32 * 11
            # lane arrows before the stop line, manholes in the lanes
            for ln in range(lanes):
                off = (ln + .5) * h / lanes
                s = L - 24 if sd < 0 else 24; d = 1 if sd < 0 else -1
                cx, cy = P(s, sd * off)
                arrow(paint, cx, cy, ux * d, uy * d, left=(ln == 0 and lanes > 1))
                t = 30.0 + ln * 9
                while t < L - 30:
                    p = P(t, sd * off + rnd.uniform(-.6, .6)); inst('manhole', manhole_fn, rt, (p[0], p[1], .031)); t += 63
        # median guard fence on the widest roads
        if w >= 40:
            t = 16.0
            while t < L - 16:
                p = P(t, 0); inst('fence', fence_fn, rt, (p[0], p[1], .03), hd); t += 2.5
    paint.done('yd_street_paint', rt)
    # --- signals at every intersection
    W_AX = dict(Y.AXIS); W_CR = dict(Y.CROSS)
    for (xc, yc) in inter:
        cw, aw = W_CR[xc], W_AX[yc]
        hx, hy = cw / 2 + SW - .9, aw / 2 + SW - .9
        for (sx, sy, rz, road_w, name, state) in ((1, -1, math.pi / 2, aw, NAMES_AXIS.get(yc), 'go'), (-1, 1, -math.pi / 2, aw, NAMES_AXIS.get(yc), 'go'),
                                                (1, 1, math.pi, cw, NAMES_CROSS.get(xc), 'stop'), (-1, -1, 0.0, cw, NAMES_CROSS.get(xc), 'stop')):
            Lm = 13.0 if road_w > 32 else 8.5
            key = f'sig_{Lm:.0f}_{state}'
            o = inst(key, sig_mast_fn(Lm, state), rt, (xc + sx * hx, yc + sy * hy, .16), rz)
            if name:
                cr, sr = math.cos(rz), math.sin(rz); lx, ly = 1.9, .2
                text(f'yd_rn_{len(rt.children)}', name, .3, (o.location.x + lx * cr - ly * sr, o.location.y + lx * sr + ly * cr, 6.6), WHITE(), rt, .01,
                     rot=(math.pi / 2, 0, rz + math.pi))
        for (sx, sy, rz) in ((1, 1, 0.0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, -math.pi / 2)):
            inst('ped', ped_fn, rt, (xc + sx * (hx + .5), yc + sy * (hy + .5), .16), rz)
    # --- metro entrances and bike racks
    for (xc, yc, lines, nm) in ((150, 0, (L5, L9), 'YEOUIDO'), (500, 270, (L5,), 'YEOUINARU'), (-700, 0, (L9,), 'NATIONAL ASSEMBLY')):
        cw, aw = W_CR[xc], W_AX[yc]
        for k, (sx, sy) in enumerate(((1, 1), (-1, -1), (1, -1), (-1, 1))):
            ex, ey = xc + sx * (cw / 2 + SW + 9), yc + sy * (aw / 2 + 2.9)
            r = 0 if sx < 0 else math.pi
            o = inst(f'metro_{len(lines)}{lines[0]().name[-6:]}', metro_fn(lines), rt, (ex, ey, .16), r)
            text(f'yd_metro_name_{nm}_{k}', nm, .3, (ex + 1.76 * math.sin(r), ey - 1.76 * math.cos(r), 3.22), WHITE(), rt, .01, rot=(math.pi / 2, 0, r))
        inst('bikes6', bikerack_fn(6), rt, (xc + cw / 2 + SW + 20, yc + aw / 2 + 2.6, .16), 0)
    print('SHELTERS', shelters, 'INTERSECTIONS', len(inter))
    park_detail(rt, rnd)
    river_detail(rt, outer, rnd)
    rest(0)

def arrow(bm, cx, cy, dx, dy, left=False):
    """straight arrow (5 m) painted at (cx, cy) pointing (dx, dy); left=True adds a left-turn branch"""
    lx, ly = -dy, dx
    Q = lambda a, s: (cx + dx * a + lx * s, cy + dy * a + ly * s, .043)
    m = Y.LINEW()
    bm.face([Q(-2.5, -.15), Q(1.0, -.15), Q(1.0, .15), Q(-2.5, .15)], [(0, 0)] * 4, m)
    bm.face([Q(1.0, -.5), Q(2.5, 0), Q(1.0, .5)], [(0, 0)] * 3, m)
    if left:
        bm.face([Q(-.6, .15), Q(-.3, .15), Q(-.3, 1.2), Q(-.6, 1.2)], [(0, 0)] * 4, m)
        bm.face([Q(-.95, 1.2), Q(.05, 1.2), Q(-.45, 2.2)], [(0, 0)] * 3, m)

def park_detail(rt, rnd):
    x0, x1 = Y.PARK_X; y0, y1 = -470, 620
    y = y0 + 20
    while y < y1 - 20:
        if not (95 < y < 165):
            for sx in (-1, 1):
                inst('parklamp', parklamp_fn, rt, (sx * 8.6, y, .1), 0)
                if int((y - y0) / 25) % 2 == 0: inst('bench', bench_fn, rt, (sx * 8.4, y + 9, .1), math.pi / 2 if sx < 0 else -math.pi / 2)
        y += 25
    for k in range(40):     # lamps along the perimeter cycle track
        yy = y0 + 20 + k * 27
        for xx in (x0 + 9.5, x1 - 9.5): inst('parklamp', parklamp_fn, rt, (xx, yy, .1), 0)
    c47(rt, -55, -56, math.radians(-8))         # on the open lawn south of Uisadang-daero
    inst('board', board_fn, rt, (-36, -76, .1), math.radians(-8))
    for (tx, ty) in ((60, -200), (-60, 450), (70, 560), (-70, -40)):
        inst('toilet', toilet_fn, rt, (tx, ty, .05), 0 if tx > 0 else math.pi)
        inst('fountain', fountain_fn, rt, (tx + 7, ty - 4, .05))
    for (bx, by) in ((14, -455), (-14, 605), (14, 90)):
        inst('board', board_fn, rt, (bx, by, .1), 0)
    inst('bikes8', bikerack_fn(8), rt, (24, y1 - 16, .1), 0); inst('bikes8', bikerack_fn(8), rt, (-24, y0 + 16, .1), math.pi)

def river_detail(rt, outer, rnd):
    N = Y.normals(outer)
    rail_line = Y.offset(outer, lambda n: 21.0 + 62 * max(0, n.y))
    lamp_line = Y.offset(outer, lambda n: 18.6 + 40 * max(0, n.y))
    # railing on the river edge and lamps on the riverside path, all round the island
    for i in range(len(rail_line)):
        a, c = Vector(rail_line[i]), Vector(rail_line[(i + 1) % len(rail_line)])
        e = c - a; Lseg = e.length
        if Lseg < .5: continue
        hd = math.atan2(e.y, e.x); k = 0
        while k * 2.4 < Lseg:
            p = a + e.normalized() * (k * 2.4 + 1.2); inst('rail', rail_fn, rt, (p.x, p.y, -4.0), hd); k += 1
    pts = [Vector(p) for p in lamp_line]; nxt = 17.0; run_ = 0.0
    for i in range(len(pts)):
        a, c = pts[i], pts[(i + 1) % len(pts)]; Lseg = (c - a).length
        while nxt <= run_ + Lseg:
            p = a + (c - a) * ((nxt - run_) / max(Lseg, 1e-6)); inst('parklamp', parklamp_fn, rt, (p.x, p.y, -3.97), 0); nxt += 34
        run_ += Lseg
    # stepped river stands on the north bank west of the ferry pier
    b = B(); CONC2 = M('StandConcrete', 0xb9b4aa, 0, .8, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.6)
    P2 = Y.offset(outer, lambda n: 22 + 62 * max(0, n.y)); P3 = Y.offset(P2, 6)
    for i in range(len(P2)):
        j = (i + 1) % len(P2)
        if not (120 < P2[i][0] < 360 and P2[i][1] > 600): continue
        a2, c2, a3, c3 = Vector(P2[i]), Vector(P2[j]), Vector(P3[i]), Vector(P3[j])
        for s in range(5):
            f0, f1 = s / 5, (s + 1) / 5; z = -4.0 - 3.5 * f1
            pa, pc = a2.lerp(a3, f0), c2.lerp(c3, f0); qa, qc = a2.lerp(a3, f1), c2.lerp(c3, f1)
            b.face([(pa.x, pa.y, z + .7), (pc.x, pc.y, z + .7), (qc.x, qc.y, z + .7), (qa.x, qa.y, z + .7)][::-1], [(0, 0)] * 4, CONC2)
            b.face([(qa.x, qa.y, z), (qc.x, qc.y, z), (qc.x, qc.y, z + .7), (qa.x, qa.y, z + .7)], [(0, 0)] * 4, CONC2)
    b.done('yd_river_stands', rt)
    # Mulbit floating stage: round deck with a half-ring arch and LED rim
    b = B(); sx, sy, R = 250, 840, 16
    b.cyl((sx, sy, -5.9), R, .8, STAGE(), 32)
    b.cyl((sx, sy, -5.12), R + .05, .06, LED(), 32, top=False)
    for k in range(24):
        a0, a1 = math.pi * k / 24, math.pi * (k + 1) / 24
        p = (sx + R * .9 * math.cos(a0), sy, -5.1 + 14 * math.sin(a0)); q = (sx + R * .9 * math.cos(a1), sy, -5.1 + 14 * math.sin(a1))
        bar(b, p, q, .55, STEEL()); bar(b, (p[0], p[1] - .35, p[2]), (q[0], q[1] - .35, q[2]), .12, LED())
    b.box((sx, sy - 12 - 6, -5.1), (3, 12, .2), STAGE())       # gangway to the shore
    b.done('yd_mulbit_stage', rt)
    # riverside convenience pavilions and shade canopies along the north path
    for (kx, ky, rz) in ((60, 760, 0), (620, 755, 0), (-520, 700, .25), (1050, 650, -.25)):
        inst('kiosk', kiosk_fn, rt, (kx, ky, -4.0), rz)
        for k in range(3): inst('canopy', canopy_fn, rt, (kx + 16 + k * 9, ky + 2, -4.0), rz)
    # Seoul Marina: main pontoon with fingers and moored yachts
    b = B(); mx, my = -1080, 700
    b.box((mx, my, -5.35), (130, 4, .5), PONT())
    for k in range(11):
        fx = mx - 60 + k * 12
        b.box((fx, my + 7, -5.35), (1.6, 10, .4), PONT())
    b.box((mx + 66, my - 50, -4.6), (3, 100, .3), PONT())
    b.done('yd_marina', rt)
    for k in range(10):
        fx = mx - 54 + k * 12
        L = rnd.choice((10, 12, 14)); inst(f'yacht{L}', yacht_fn(L), rt, (fx, my + 8, -5.6), math.pi / 2)

street.keep_origin = True
ASSETS = {'ka_set_yeouido_street': street}
if __name__ == '__main__': run(ASSETS)
