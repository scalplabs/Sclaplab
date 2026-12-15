"""Set B1: grand rail terminus 'KURO CENTRAL' (original design), walk-in: a stone headhouse with a great arched window,
an attic clock and two corner towers, a front plaza with steps and taxis, a marble concourse (coffered ceiling, pendant
lamps, hanging departure board, a four-face pillar clock, ticket machines, a convenience kiosk, a bakery, benches, a full
line of ticket gates), and a 122 m iron-and-glass barrel-vault train shed over four tracks and four platforms (lamps,
benches, number pylons, info screens, vending machines, overhead wires, buffer stops, a big gable clock, a glazed fan
window at the open end). Two 104 m four-car bullet trains: one arrives on track 3, the other waits on track 2; car 2 of
each has a full 2+3 saloon (19 rows, luggage racks, light strips, vestibules, sliding end doors).
Clips: 'illuminate', 'open' (front doors, gate flaps), 'tick' (all clock hands, 60 s), 'doors' (train doors open and close),
'depart' (train on track 3 pulls out, 17 s), 'flythrough' (40 s: plaza -> front doors -> concourse under the board and clock
-> through the gates -> platform 3 as the train arrives and stops -> doors open -> into car 2 -> down the aisle).
Props also exported alone: ka_kuro_express ('doors', 'depart'), ka_station_clock ('tick'), ka_ticket_gates ('open'),
ka_rail_board, ka_buffer_stop, ka_platform_lamp, ka_platform_bench, ka_train_seat_row, ka_station_kiosk, ka_track_section.
run: python3 a_set_station.py [name ...]"""
from lm_common import *
from a_city2 import taxi
from a_home import monstera

U = math.pi / 2
WHITEB = lambda: mat('TrBodyWhite', 0xf4f5f6, .15, .22, coat=.8, double=True)
NAVY = lambda: mat('TrBodyNavy', 0x1b2b55, .3, .25, coat=.8, double=True)
REDL = lambda: mat('TrRedLine', 0xd8313a, .2, .3, coat=.6)
TRWIN = lambda: mat('TrWindowLit', 0x1b2430, .2, .08, emit=0x9fb8d6, emit_s=.35, coat=1)
TRGLASS = lambda: mat('TrWinClear', 0xdde8ee, 0, .03, transm=1.0, ior=1.45, double=True)
CABGL = lambda: mat('TrCabGlass', 0x0c1118, .3, .05, coat=1)
UNDER = lambda: mat('TrUnder', 0x2a2d33, .5, .6)
RUBBER = lambda: mat('ApTyre', 0x1b1b1d, 0, .8)
STEEL = lambda: mat('ApSteel', 0xa9b0b8, .9, .3)
CHROME = lambda: mat('ApChrome', 0xc9ced4, 1, .15)
RAIL = lambda: mat('StRail', 0x8f8a84, .95, .28)
SLEEP = lambda: mat('StSleeper', 0x8a8780, 0, .85)
BALLAST = lambda: mat('StBallast', 0xffffff, 0, .95, tex='dirt_col.jpg', ntex='dirt_nrm.jpg', nstr=.8)
PLAT = lambda: mat('StPlatform', 0xffffff, 0, .7, tex='paving_col.jpg', ntex='paving_nrm.jpg', nstr=.5)
COPING = lambda: mat('StCoping', 0xe2ded6, 0, .6)
TACT = lambda: mat('StTactile', 0xf2c12e, 0, .6)
BRICK = lambda: mat('StBrick', 0xffffff, 0, .8, tex='brick_red_col.jpg', ntex='brick_red_nrm.jpg', nstr=.8)
SAND = lambda: mat('StStone', 0xffffff, 0, .65, tex='stone_sand_col.jpg', ntex='stone_sand_nrm.jpg', nstr=.5)
MARB = lambda: mat('StMarble', 0xffffff, 0, .25, tex='marble_white_col.jpg', rtex='marble_white_rgh.jpg', coat=.4)
IRON = lambda: mat('StIronGreen', 0x2f4a40, .6, .45)
ZINC = lambda: mat('StZinc', 0x8d959c, .7, .4, double=True)
ROOFGL = lambda: mat('StRoofGlass', 0xdfeaf0, 0, .1, transm=1.0, ior=1.3, double=True)
COPPER = lambda: mat('StCopper', 0x5f9c86, .5, .5)
WOOD = lambda: mat('Oak', 0xffffff, 0, .5, tex='wood_oak_col.jpg', rtex='wood_oak_rgh.jpg', ntex='wood_oak_nrm.jpg', nstr=.5)
DARK = lambda: mat('ApDark', 0x1c1f24, .5, .4)
BOARD = lambda: mat('ApBoardBlack', 0x0e1014, .2, .4)
CLEAR = lambda: mat('ApClear', 0xe8f2f6, 0, .02, transm=1.0, ior=1.45)
LIGHTP = lambda: M_glow('ApLightPanel', 0xfff6e6, 4)
WARML = lambda: M_glow('StWarmLamp', 0xffd9a0, 8)
FACE = lambda: M_glow('StClockFace', 0xfff4dc, 2.2)
AMBER = lambda: M_glow('ApAmberText', 0xffc24a, 5)
WHITEL = lambda: M_glow('ApWhiteText', 0xf2f6ff, 4)
GREENL = lambda: M_glow('ApGreenText', 0x5cff8a, 5)
SEATF = lambda: mat('TrSeatFabric', 0xffffff, 0, .85, tex='fabric_gray_col.jpg', ntex='fabric_gray_nrm.jpg', nstr=.6)
SEATN = lambda: mat('TrSeatNavy', 0x22356a, 0, .85)
HEADC = lambda: mat('TrHeadCover', 0xf1ede4, 0, .8)
CARPET = lambda: mat('TrCarpet', 0xffffff, 0, .95, tex='carpet_blue_col.jpg', ntex='carpet_blue_nrm.jpg', nstr=.6)
PANEL = lambda: mat('TrPanel', 0xe9e6df, .05, .45)

GO = 3.0
SLIDE = {}

def boxes_mesh(name, items, m, parent):
    """one mesh from many boxes: items = (size, center[, rx])"""
    verts, faces = [], []
    for it in items:
        (sx, sy, sz), (cx, cy, cz) = it[0], it[1]
        rx = it[2] if len(it) > 2 else 0.0
        c_, s_ = math.cos(rx), math.sin(rx)
        b = len(verts)
        for dx in (-1, 1):
            for dy in (-1, 1):
                for dz in (-1, 1):
                    y, z = dy * sy / 2, dz * sz / 2
                    verts.append((cx + dx * sx / 2, cy + y * c_ - z * s_, cz + y * s_ + z * c_))
        faces += [(b, b + 1, b + 3, b + 2), (b + 4, b + 6, b + 7, b + 5), (b, b + 4, b + 5, b + 1),
                  (b + 2, b + 3, b + 7, b + 6), (b, b + 2, b + 6, b + 4), (b + 1, b + 5, b + 7, b + 3)]
    return mesh_obj(name, verts, faces, m, parent)

def prism_xz(name, pts, y0, y1, m, parent):
    """extrude a polygon given in (x, z) from y0 to y1"""
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    if area > 0: pts = pts[::-1]
    n = len(pts); verts = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
    faces = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = mesh_obj(name, verts, faces, m, parent); o.data.validate(); return o

# ------------------------------------------------------------------ bullet train (faces -y; nose tip at local y = 0)
# right half of the body section, bottom centre -> top centre (x, z); windows 2.0..2.8, doors 1.3..3.25
PRO = [(0, 1.0), (1.25, 1.0), (1.52, 1.05), (1.66, 1.18), (1.69, 1.3), (1.69, 2.0), (1.68, 2.8), (1.66, 3.25), (1.58, 3.5),
       (1.42, 3.72), (1.15, 3.88), (.75, 3.97), (.35, 4.0), (0, 4.0)]
RING = PRO + [(-x, z) for (x, z) in reversed(PRO[1:-1])]
NR = len(RING)                                   # 26
TOPSEG = lambda i: (7 <= i <= 12) or (13 <= i <= 18)    # segments painted navy (upper body)
def seg_r(j): return j                           # right segment between PRO[j], PRO[j+1]
def seg_l(j): return NR - 1 - j                  # left segment between PRO[j+1], PRO[j]
BW = 3.38

def car_shell(name, L, parent, wins=(), doors=(), cut_wins=False):
    """straight body from y 0..L. wins: y-intervals of windows (both sides); doors: y-intervals of right-side doors"""
    ys = sorted(set([0.0, L] + [v for a in (list(wins) + list(doors)) for v in a]))
    verts = []
    for y in ys:
        for x, z in RING: verts.append((x, y, z))
    faces, top = [], []
    def inside(y0, y1, ivs): return any(a - 1e-6 <= y0 and y1 <= b + 1e-6 for a, b in ivs)
    for k in range(len(ys) - 1):
        y0, y1 = ys[k], ys[k + 1]
        for i in range(NR):
            if inside(y0, y1, doors) and i in (seg_r(4), seg_r(5), seg_r(6)): continue
            if cut_wins and inside(y0, y1, wins) and i in (seg_r(5), seg_l(5)): continue
            faces.append(((k + 1) * NR + i, (k + 1) * NR + (i + 1) % NR, k * NR + (i + 1) % NR, k * NR + i)); top.append(TOPSEG(i))
    for y_, kk in ((0, 0), (L, len(ys) - 1)):
        f = tuple(kk * NR + i for i in range(NR)); faces.append(f if y_ == 0 else f[::-1]); top.append(False)
    o = mesh_obj(name, verts, faces, WHITEB(), parent)
    o.data.materials.append(NAVY())
    for p, t in zip(o.data.polygons, top): p.material_index = 1 if t else 0
    shade(o, True, 35); return o

NOSE = [(0, 3.38, 4.0, 1.0), (1.5, 3.36, 3.98, 1.0), (3, 3.3, 3.86, 1.02), (4.5, 3.16, 3.62, 1.05), (6, 2.95, 3.28, 1.08),
        (7.5, 2.62, 2.86, 1.1), (8.8, 2.2, 2.42, 1.12), (9.9, 1.7, 2.02, 1.14), (10.8, 1.1, 1.7, 1.16), (11.4, .55, 1.48, 1.18)]
NOSE_L, NOSE_TIP = 11.75, 1.3
def nose_ring(d, y0, sgn):
    for (d0, w0, t0, b0), (d1, w1, t1, b1) in zip(NOSE, NOSE[1:] + [(NOSE_L, 0.0, NOSE_TIP, NOSE_TIP)]):
        if d0 <= d <= d1 + 1e-9:
            f = (d - d0) / (d1 - d0); w, t, b = w0 + (w1 - w0) * f, t0 + (t1 - t0) * f, b0 + (b1 - b0) * f
            return [Vector((x * w / BW, y0 + sgn * d, b + (z - 1.0) / 3.0 * (t - b))) for x, z in RING]

def nose(name, y0, sgn, parent):
    verts, faces, top = [], [], []
    for d, *_ in NOSE: verts += [tuple(v) for v in nose_ring(d, y0, sgn)]
    tip = len(verts); verts.append((0, y0 + sgn * NOSE_L, NOSE_TIP))
    for k in range(len(NOSE) - 1):
        for i in range(NR):
            f = (k * NR + i, k * NR + (i + 1) % NR, (k + 1) * NR + (i + 1) % NR, (k + 1) * NR + i)
            faces.append(f[::-1] if sgn > 0 else f); top.append(TOPSEG(i))
    k = len(NOSE) - 1
    for i in range(NR):
        f = (k * NR + i, k * NR + (i + 1) % NR, tip); faces.append(f[::-1] if sgn > 0 else f); top.append(TOPSEG(i))
    o = mesh_obj(name, verts, faces, WHITEB(), parent)
    o.data.materials.append(NAVY())
    for p, t in zip(o.data.polygons, top): p.material_index = 1 if t else 0
    shade(o, True, 50)
    # cab windscreen: a glossy black patch over the top of the nose
    pv, pf, D = [], [], [4.3 + .45 * i for i in range(6)]
    idx = list(range(8, 19))
    for d in D:
        R_ = nose_ring(d, y0, sgn); c = Vector((0, y0 + sgn * d, (R_[0].z + R_[13].z) / 2))
        for i in idx: pv.append(tuple(R_[i] + (R_[i] - c).normalized() * .015))
    m_ = len(idx)
    for a in range(len(D) - 1):
        for b in range(m_ - 1):
            f = (a * m_ + b, a * m_ + b + 1, (a + 1) * m_ + b + 1, (a + 1) * m_ + b); pf.append(f[::-1] if sgn > 0 else f)
    shade(mesh_obj(name + '_screen', pv, pf, CABGL(), parent), True, 60)
    # headlights + a red nose line
    for s in (-1, 1):
        R_ = nose_ring(9.0, y0, sgn); p = R_[3] if s > 0 else R_[NR - 3]
        sphere(f'{name}_lamp{s}', .13, tuple(p + Vector((0, 0, .12))), M_glow('TrHeadlamp', 0xfff4e0, 12), parent, 14, 8, (1.4, 1.0, .55))
    return o

def bogie(name, y, parent):
    box(f'{name}_frame', (2.3, 2.9, .32), (0, y, .62), UNDER(), parent, bev=.04)
    for dy in (-1.25, 1.25):
        stick(f'{name}_axle{dy}', (-.8, y + dy, .63), (.8, y + dy, .63), .07, STEEL(), parent, 8)
        for x in (-.72, .72): cyl(f'{name}_wh{dy}{x}', .43, .13, (x - .065, y + dy, .63), STEEL(), parent, 22, rot=(0, U, 0))
    for x in (-1.0, 1.0): cyl(f'{name}_damp{x}', .07, .5, (x, y, .66), mat('TrDamper', 0xd8a23a, .4, .4), parent, 8, rot=(U, 0, 0))

def train_car(name, y0, L, parent, interior=False, nose_front=False, nose_back=False, panto=False):
    """one car occupying train-local y0 .. y0+L (incl. nose length where present)"""
    c = node(name, parent, (0, y0, 0))
    a = NOSE_L if nose_front else 0.0; b = L - (NOSE_L if nose_back else 0.0)
    if nose_front: nose(f'{name}_nose', a, -1, c)
    if nose_back: nose(f'{name}_nose', b, 1, c)
    dcs = [d for d in ((1.1,) if not nose_front else ()) + ((L - 1.1,) if not nose_back else ())]
    doors = [(d - .5, d + .5) for d in dcs]
    w0 = a + (1.2 if nose_front else 2.6); w1 = b - (1.2 if nose_back else 2.6)
    nw = int((w1 - w0) / 1.0); wins = [(w0 + k * 1.0 + .12, w0 + k * 1.0 + .88) for k in range(nw)]
    sh = car_shell(f'{name}_body', b - a, c, [(p - a, q - a) for p, q in wins], [(p - a, q - a) for p, q in doors], cut_wins=interior)
    sh.location = (0, a, 0)
    for s in (-1, 1):
        box(f'{name}_red{s}', (.012, b - a - .4, .06), (s * 1.695, (a + b) / 2, 1.88), REDL(), c)
        for k, (p, q) in enumerate(wins):
            if interior: box(f'{name}_pane{s}{k}', (.02, q - p, .8), (s * 1.682, (p + q) / 2, 2.4), TRGLASS(), c)
            else: box(f'{name}_win{s}{k}', (.02, q - p, .7), (s * 1.69, (p + q) / 2, 2.4), TRWIN(), c, bev=.06)
    if nose_front or nose_back:
        for s in (-1, 1): text(f'{name}_logo{s}', 'KURO', .5, (s * 1.7, (a + b) / 2 + (1 if nose_front else -1), 1.42), NAVY(), c, .01, rot=(U, 0, s * U))
    # skirts, bogies, gangway
    for s in (-1, 1): box(f'{name}_skirt{s}', (.05, b - a - 1.0, .32), (s * 1.62, (a + b) / 2, .86), UNDER(), c)
    box(f'{name}_belly', (3.0, b - a - 1.0, .12), (0, (a + b) / 2, .94), UNDER(), c)
    for yb in ((a + 3.0,) if not nose_front else (a + 1.8,)) + ((b - 3.0,) if not nose_back else (b - 1.8,)):
        bogie(f'{name}_bg{yb:.0f}', yb, c)
    if not nose_back: box(f'{name}_gangway', (2.7, .8, 2.7), (0, L + .4, 2.45), DARK(), c, bev=.15)
    # doors (right side, platform side) with lit vestibules behind
    DN = []
    for k, d in enumerate(dcs):
        dn = node(f'{name}_door{k}', c, (1.69, d, 2.275)); SLIDE[dn.name] = 1.0 if d < L / 2 else -1.0
        box(f'{name}_doorleaf{k}', (.05, 1.0, 1.95), (0, 0, 0), WHITEB(), dn, bev=.02)
        box(f'{name}_doorwin{k}', (.02, .45, .6), (.025, 0, .35), TRWIN(), dn)
        DN.append(dn)
        for s in (-1,):   # left side door outline only
            box(f'{name}_ldoor{k}', (.01, 1.0, 1.95), (-1.695, d, 2.275), mat('TrDoorLine', 0xd8dade, .2, .35), c)
        if not interior:
            box(f'{name}_vest{k}', (.04, 1.2, 1.95), (.6, d, 2.275), M_glow('TrVestibule', 0xe9eef5, 1.2), c)
            box(f'{name}_vfloor{k}', (1.6, 1.2, .05), (.9, d, 1.3), DARK(), c)
    if panto:
        y = (a + b) / 2
        box(f'{name}_pbase', (1.2, 1.4, .18), (0, y, 4.06), UNDER(), c, bev=.04)
        stick(f'{name}_parm1', (0, y + .5, 4.15), (0, y - .3, 4.75), .05, STEEL(), c, 8)
        stick(f'{name}_parm2', (0, y - .3, 4.75), (0, y + .2, 5.3), .04, STEEL(), c, 8)
        box(f'{name}_phead', (1.7, .12, .06), (0, y + .2, 5.32), STEEL(), c)
        box(f'{name}_pshroud', (2.4, 3.0, .35), (0, y, 4.0), WHITEB(), c, bev=.15)
    if interior: car_interior(name, c, L)
    return c, DN

def seat_items(x, y, z, n, out):
    """a block of n seats facing -y, seat centre at (x, y); collects boxes into out[fabric, cover, frame]"""
    for k in range(n):
        sx = x + k * .48
        out[0].append(((.44, .48, .13), (sx, y, z + .45)))
        out[0].append(((.44, .11, .66), (sx, y + .27, z + .86), -.2))
        out[1].append(((.40, .12, .2), (sx, y + .34, z + 1.12), -.2))
        out[2].append(((.3, .36, .34), (sx, y + .02, z + .2)))
    for e in (x - .26, x + (n - 1) * .48 + .26):
        out[2].append(((.06, .44, .06), (e, y + .02, z + .66)))
        out[2].append(((.06, .1, .26), (e, y + .2, z + .52)))

def car_interior(name, c, L):
    Z = 1.3
    box(f'{name}_floor', (3.24, L - .2, .1), (0, L / 2, Z - .05), mat('TrFloor', 0x3d4148, .1, .6), c)
    box(f'{name}_carpet', (3.1, 20.3, .02), (0, L / 2, Z + .01), CARPET(), c)
    out = ([], [], [])
    for r in range(19):
        y = 3.0 + r * 1.0
        seat_items(-1.35, y, Z, 2, out); seat_items(.4, y, Z, 3, out)
    boxes_mesh(f'{name}_seats', out[0], SEATN(), c); boxes_mesh(f'{name}_covers', out[1], HEADC(), c); boxes_mesh(f'{name}_seatframes', out[2], DARK(), c)
    # luggage racks + light strips
    for s in (-1, 1):
        box(f'{name}_rack{s}', (.46, 20.2, .03), (s * 1.38, L / 2, 3.12), mat('TrRackGlass', 0xcfd8de, 0, .1, transm=.8, ior=1.4), c)
        for k in range(6): box(f'{name}_rackbr{s}{k}', (.46, .04, .12), (s * 1.38, 2.6 + k * 4.0, 3.07), CHROME(), c)
        box(f'{name}_lining{s}', (.04, 20.4, .32), (s * 1.62, L / 2, 1.62), PANEL(), c)
    gl = node(f'{name}_lights', c)
    box(f'{name}_lightstrip', (.42, 20.0, .03), (0, L / 2, 3.86), LIGHTP(), gl)
    for s in (-1, 1): box(f'{name}_cove{s}', (.06, 20.0, .04), (s * 1.12, L / 2, 3.2), M_glow('TrCove', 0xfff2dc, 3), gl)
    glow_on(gl, .9)
    # end walls with sliding glass doors and info displays
    ED = []
    for k, ye in enumerate((2.3, L - 2.3)):
        for s in (-1, 1): box(f'{name}_endw{k}{s}', (1.22, .1, 2.45), (s * 1.06, ye, Z + 1.23), PANEL(), c)
        box(f'{name}_endtop{k}', (.92, .1, .4), (0, ye, Z + 2.25), PANEL(), c)
        dn = node(f'{name}_enddoor{k}', c, (0, ye + (.08 if k == 0 else -.08), Z + 1.03))
        box(f'{name}_enddoor_gl{k}', (.9, .03, 2.0), (0, 0, 0), mat('TrEndGlass', 0xdbe6ee, 0, .05, transm=.85, ior=1.4), dn)
        box(f'{name}_enddoor_fr{k}', (.9, .05, .1), (0, 0, -.95), CHROME(), dn)
        ED.append(dn)
        f = -1 if k == 1 else 1
        box(f'{name}_disp{k}', (.9, .08, .2), (0, ye - f * .09, Z + 2.25), BOARD(), c)
        text(f'{name}_disptx{k}', 'NEXT  KURO CENTRAL', .085, (0, ye - f * .135, Z + 2.21), AMBER(), gl, .002, rot=(U, 0, 0 if f > 0 else math.pi))
        # vestibule
        yv = 1.15 if k == 0 else L - 1.15
        box(f'{name}_vlight{k}', (1.4, 1.2, .03), (0, yv, 3.75), LIGHTP(), gl)
        box(f'{name}_vbin{k}', (.5, .6, 1.0), (-1.3, yv, Z + .5), PANEL(), c, bev=.03)
    return ED

TRAIN_L = 104.4
CARS = [(0.0, 26.0, dict(nose_front=True)), (26.8, 25.0, dict(interior=True)), (52.6, 25.0, dict(panto=True)), (78.4, 26.0, dict(nose_back=True))]
def bullet_train(rt, interior=True):
    alld, ends = [], []
    for k, (y0, L, kw) in enumerate(CARS):
        if not interior: kw = {kk: v for kk, v in kw.items() if kk != 'interior'}
        c, dn = train_car(f'tr_car{k}', y0, L, rt, **kw); alld += dn
        if kw.get('interior'): ends = sorted([o for o in c.children_recursive if o.name.startswith(f'tr_car{k}_enddoor') and o.type == 'EMPTY'], key=lambda o: o.name)
    return alld, ends

def door_keys(dn, t_open, t_close=None):
    p = tuple(dn.location); po = (p[0] + .07, p[1], p[2]); ps = (p[0] + .07, p[1] + SLIDE.get(dn.name, 1.0) * 1.02, p[2])
    k = [(0, p), (t_open, p), (t_open + .4, po), (t_open + 1.4, ps)]
    if t_close is not None: k += [(t_close, ps), (t_close + 1.0, po), (t_close + 1.4, p)]
    return k

def bullet_train_prop(rt):
    tn = node('tr_train', rt)
    doors, ends = bullet_train(tn)
    for d in doors: clip(d, 'doors', 'location', door_keys(d, GO, GO + 6))
    clip(tn, 'depart', 'location', [(0, (0, 0, 0)), (GO, (0, 0, 0))] + [(GO + i, (0, .6 * i * i, 0)) for i in range(1, 15)])
    finish(2.0)
bullet_train_prop.keep_origin = True

# ------------------------------------------------------------------ station props
def clock_face(rt, R=1.0, name='ck', tick=True):
    """clock facing -y centred at local origin; hands turn about y"""
    cyl(f'{name}_rim', R * 1.08, .16, (0, .02, 0), BRASS := mat('StBrass', 0xc9a24a, 1, .3), rt, 48, rot=(-U, 0, 0))
    cyl(f'{name}_face', R, .04, (0, -.08, 0), FACE(), rt, 48, rot=(-U, 0, 0))
    for k in range(12):
        a = k * math.pi / 6; L_ = .18 if k % 3 == 0 else .09
        box(f'{name}_tick{k}', (.05 * R, .02, L_ * R), (math.sin(a) * R * .83, -.11, math.cos(a) * R * .83), DARK(), rt, rot=(0, a, 0))
    hh = node(f'{name}_hour', rt, (0, -.13, 0)); box(f'{name}_hourh', (.07 * R, .015, .5 * R), (0, 0, .22 * R), DARK(), hh)
    mh = node(f'{name}_minute', rt, (0, -.15, 0)); box(f'{name}_minh', (.045 * R, .015, .78 * R), (0, 0, .34 * R), DARK(), mh)
    sphere(f'{name}_hub', .06 * R, (0, -.16, 0), BRASS, rt, 12, 8)
    hh.rotation_euler = (0, 1.2, 0); mh.rotation_euler = (0, 4.2, 0)
    if tick:
        clip(mh, 'tick', 'rotation_euler', [(0, (0, 4.2, 0)), (60, (0, 4.2 + 2 * math.pi, 0))], linear=True)
        clip(hh, 'tick', 'rotation_euler', [(0, (0, 1.2, 0)), (60, (0, 1.2 + math.pi / 6, 0))], linear=True)

def station_clock(rt):
    """four-face pillar clock on a pedestal"""
    cyl('sc_plinth', .9, .5, (0, 0, 0), MARB(), rt, 8)
    cyl('sc_column', .25, 3.6, (0, 0, .5), IRON(), rt, 16)
    for z in (1.2, 2.4): torus(f'sc_ring{z}', .27, .04, (0, 0, z), mat('StBrass', 0xc9a24a, 1, .3), rt, 20, 6)
    box('sc_case', (1.5, 1.5, 1.5), (0, 0, 4.85), IRON(), rt, bev=.12)
    sphere('sc_dome', .7, (0, 0, 5.6), COPPER(), rt, 20, 10, (1, 1, .7))
    cyl('sc_finial', .05, .5, (0, 0, 6.05), mat('StBrass', 0xc9a24a, 1, .3), rt, 8)
    for k in range(4):
        n = node(f'sc_face{k}', rt, (0, 0, 4.85), (0, 0, k * U))
        f = node(f'sc_facepos{k}', n, (0, -.76, 0)); clock_face(f, .6, f'sc{k}')

def station_clock_prop(rt): station_clock(rt); finish(1.0)

def rail_board(rt, W=12.0, H=4.6):
    box('rb_case', (W, .4, H), (0, 0, 0), BOARD(), rt, bev=.06)
    box('rb_head', (W, .45, .7), (0, 0, H / 2 - .35), mat('StBoardHead', 0x1b2b55, .2, .4), rt)
    gl = node('rb_glow', rt)
    rows = [('KR 300', 'BUSAN', '14:05', '3', 'BOARDING', GREENL), ('KR 112', 'GANGNEUNG', '14:12', '2', 'ON TIME', WHITEL),
            ('KR 507', 'MOKPO', '14:20', '1', 'ON TIME', WHITEL), ('KR 044', 'YEOSU EXPO', '14:35', '4', 'DELAYED 5', AMBER),
            ('KR 310', 'DAEGU', '14:48', '3', 'ON TIME', WHITEL), ('KR 902', 'GWANGJU', '15:02', '2', 'ON TIME', WHITEL),
            ('KR 128', 'JINJU', '15:15', '1', 'ON TIME', WHITEL), ('KR 777', 'POHANG', '15:30', '4', 'CHECK TIME', AMBER)]
    for face in (-1, 1):
        y = face * .21; rot = (U, 0, 0 if face < 0 else math.pi); sgn = 1 if face < 0 else -1
        text(f'rb_title{face}', 'KURO RAIL  DEPARTURES', .4, (sgn * (-W / 2 + .3), face * .24, H / 2 - .5), WHITEL(), gl, .01, 'LEFT', rot)
        cols = [-W / 2 + .3, -W / 2 + 2.2, -W / 2 + 5.4, -W / 2 + 7.0, -W / 2 + 8.6]
        for c_, h in zip(cols, ['TRAIN', 'DESTINATION', 'TIME', 'TRACK', 'STATUS']): text(f'rb_h{face}{h}', h, .2, (sgn * c_, y, H / 2 - 1.0), AMBER(), gl, .005, 'LEFT', rot)
        for i, row in enumerate(rows):
            z = H / 2 - 1.45 - i * .38
            for j, c_ in enumerate(cols):
                text(f'rb_r{face}{i}{j}', row[j], .22, (sgn * c_, y, z), row[5]() if j == 4 else (AMBER() if j == 0 else WHITEL()), gl, .005, 'LEFT', rot)
    glow_on(gl, .4)

def rail_board_prop(rt):
    n = node('rbp', rt, (0, 0, 3.0)); rail_board(n)
    for x in (-4, 4): stick(f'rbp_cable{x}', (x, 0, 5.3), (x, 0, 9.0), .015, STEEL(), rt, 6)
    finish(1.0)

def ticket_gates(rt, n=5, x0=0.0, flaps=None):
    """a bank of n lanes along +x starting at x0; passengers walk +y. Cabinets between lanes, flaps open in 'open'."""
    P = .95; FL = {}
    gl = node(f'tg_glow{x0:.0f}', rt)
    for k in range(n + 1):
        x = x0 + k * P
        box(f'tg_cab{x0:.0f}_{k}', (.24, 1.7, 1.0), (x, 0, .5), mat('StGateGrey', 0xd7dadf, .3, .35, coat=.4), rt, bev=.04)
        box(f'tg_top{x0:.0f}_{k}', (.26, 1.72, .04), (x, 0, 1.02), DARK(), rt)
        box(f'tg_reader{x0:.0f}_{k}', (.2, .3, .02), (x, -.6, 1.05), M_glow('StReader', 0x58b4ff, 3), gl)
        box(f'tg_lamp{x0:.0f}_{k}', (.2, .08, .1), (x, -.85, .9), M_glow('StGateGreen', 0x5cff8a, 4), gl)
        if k < n:
            for s in (-1, 1):
                xa = x + (.12 if s < 0 else P - .12)
                fn = node(f'tg_flap{x0:.0f}_{k}{s}', rt, (xa, .1, .55))
                box(f'tg_flapgl{x0:.0f}_{k}{s}', (.33, .03, .5), (-s * .165, 0, 0), mat('StFlap', 0xff5a5a, 0, .1, transm=.6, ior=1.4), fn)
                clip(fn, 'open', 'rotation_euler', [(0, (0, 0, 0)), (GO, (0, 0, 0)), (GO + .6, (0, 0, s * 1.45))]); FL[(k, s)] = fn
    glow_on(gl, .5); return FL

def ticket_gates_prop(rt): ticket_gates(rt, 5, -2.4); finish(1.0)

def buffer_stop(rt):
    box('bs_frame', (2.4, .6, 1.4), (0, -.4, .7), mat('StBufferRed', 0xc8323a, .2, .5), rt, bev=.05)
    for k in range(6): box(f'bs_stripe{k}', (.2, .62, 1.38), (-1.0 + k * .4, -.4, .7), mat('StBufferWhite', 0xf2f2ee, .1, .5), rt) if k % 2 else None
    for x in (-.75, .75):
        cyl(f'bs_ram{x}', .2, .7, (x, -.1, 1.1), CHROME(), rt, 16, rot=(-U, 0, 0))
        cyl(f'bs_pad{x}', .32, .08, (x, .6, 1.1), DARK(), rt, 20, rot=(-U, 0, 0))
    stick('bs_strut', (0, -.7, .3), (0, -2.0, 0), .12, IRON(), rt, 8)
    sphere('bs_lamp', .14, (0, -.4, 1.55), M_glow('StRedLamp', 0xff2a2a, 10), rt, 12, 8)

def platform_lamp(rt, h=4.2):
    cyl('pl_base', .16, .5, (0, 0, 0), IRON(), rt, 12, r2=.1)
    cyl('pl_post', .07, h, (0, 0, .5), IRON(), rt, 10)
    for s in (-1, 1):
        stick(f'pl_arm{s}', (0, 0, h + .2), (s * .55, 0, h + .35), .035, IRON(), rt, 8)
        cyl(f'pl_cap{s}', .2, .12, (s * .62, 0, h + .35), IRON(), rt, 8, r2=.05)
        lg = node(f'pl_lantern{s}', rt, (s * .62, 0, h + .05))
        cyl(f'pl_glass{s}', .14, .32, (0, 0, -.02), WARML(), lg, 8, r2=.17)
        glow_on(lg, .3)
    box('pl_sign', (.08, .9, .4), (0, 0, h - .6), mat('StSignNavy', 0x1b2b55, .2, .4), rt)

def platform_lamp_prop(rt): platform_lamp(rt); finish(1.0)

def platform_bench(rt):
    for x in (-.8, .8):
        box(f'pb_leg{x}', (.08, .5, .42), (x, 0, .21), IRON(), rt)
        stick(f'pb_backpost{x}', (x, .22, .42), (x, .3, .9), .03, IRON(), rt, 6)
    for k in range(4): box(f'pb_slat{k}', (1.9, .1, .04), (0, -.18 + k * .12, .44), WOOD(), rt)
    for k in range(3): box(f'pb_bslat{k}', (1.9, .03, .1), (0, .25 + k * .025, .56 + k * .13), WOOD(), rt)

def train_seat_row(rt):
    out = ([], [], []); seat_items(-1.35, 0, 0, 2, out); seat_items(.4, 0, 0, 3, out)
    boxes_mesh('tsr_seats', out[0], SEATN(), rt); boxes_mesh('tsr_covers', out[1], HEADC(), rt); boxes_mesh('tsr_frames', out[2], DARK(), rt)

def kiosk(rt, label='KURO MART', col=0x1b2b55):
    box('ks_floor', (6, 4, .05), (0, 0, .025), mat('StKioskFloor', 0x3a3d42, .1, .5), rt)
    box('ks_counter', (5.6, .8, 1.05), (0, -1.6, .53), mat(f'StKiosk{col:06x}', col, .2, .4, coat=.4), rt, bev=.04)
    box('ks_top', (5.8, .9, .05), (0, -1.6, 1.08), mat('StStoneTop', 0x2e2f33, .1, .25, coat=.6), rt)
    box('ks_back', (6, .3, 3.2), (0, 1.85, 1.6), mat('StKioskBack', 0xeeeae2, 0, .6), rt)
    for s in (-1, 1): box(f'ks_side{s}', (.3, 4.0, 3.2), (s * 2.85, 0, 1.6), mat('StKioskBack', 0xeeeae2, 0, .6), rt)
    box('ks_roof', (6.2, 4.2, .3), (0, 0, 3.35), mat(f'StKiosk{col:06x}', col, .2, .4, coat=.4), rt)
    gl = node('ks_glow', rt)
    text('ks_sign', label, .5, (0, -2.12, 3.18), WHITEL(), gl, .03)
    box('ks_light', (5.2, 3.2, .04), (0, 0, 3.18), LIGHTP(), gl)
    random.seed(len(label))
    items = []
    for sh in range(4):
        box(f'ks_shelf{sh}', (5.2, .4, .04), (0, 1.5, .5 + sh * .6), mat('StShelf', 0xd9d6cf, .1, .5), rt)
        for k in range(16):
            w = random.uniform(.12, .26); h = random.uniform(.15, .4)
            items.append(((w, .25, h), (-2.4 + k * .32, 1.5, .52 + sh * .6 + h / 2)))
    cols = [0xd8313a, 0xf2c12e, 0x2a6fb0, 0x3a8a5a, 0xf4f2ec, 0xe07a2a]
    for ci, c_ in enumerate(cols): boxes_mesh(f'ks_goods{ci}', items[ci::len(cols)], mat(f'StGoods{c_:06x}', c_, 0, .5, coat=.3), rt)
    box('ks_fridge', (1.2, .7, 2.0), (-2.2, .9, 1.0), mat('StFridge', 0xdfe3e8, .4, .3), rt, bev=.03)
    box('ks_fridge_gl', (1.0, .02, 1.6), (-2.2, .54, 1.05), M_glow('StFridgeLit', 0xe6f4ff, 1.5), gl)
    glow_on(gl, .5)

def kiosk_prop(rt): kiosk(rt); finish(1.0)

def ticket_machine(rt):
    box('tm_body', (.9, .6, 1.8), (0, 0, .9), mat('StTMBody', 0x1b2b55, .3, .4, coat=.4), rt, bev=.05)
    box('tm_screen', (.6, .02, .45), (0, -.31, 1.3), M_glow('StTMScreen', 0x9fd0ff, 2.5), rt)
    box('tm_slot', (.4, .02, .08), (0, -.31, .85), DARK(), rt)
    text('tm_label', 'TICKETS', .12, (0, -.32, 1.65), WHITEL(), rt, .005)

def vending(rt):
    box('vm_body', (1.0, .75, 1.85), (0, 0, .93), mat('StVendRed', 0xc8323a, .2, .4, coat=.4), rt, bev=.04)
    box('vm_win', (.75, .02, 1.1), (-.05, -.38, 1.15), M_glow('StVendLit', 0xf2f6ff, 1.6), rt)
    random.seed(3); it = []
    for r in range(4):
        for k in range(6): it.append(((.08, .05, .2), (-.35 + k * .12, -.4, .72 + r * .27)))
    boxes_mesh('vm_cans', it, mat('StCan', 0x2a6fb0, .6, .3), rt)

def track(rt, y0, y1, x=0.0, name='tk', sleeper_step=.65):
    L = y1 - y0
    uv_box(box(f'{name}_ballast', (3.3, L, .18), (x, (y0 + y1) / 2, .07), BALLAST(), rt), 2.0)
    n = int(L / sleeper_step)
    boxes_mesh(f'{name}_sleepers', [((2.5, .26, .12), (x, y0 + .3 + k * sleeper_step, .2)) for k in range(n)], SLEEP(), rt)
    for s in (-1, 1):
        box(f'{name}_rail{s}', (.07, L, .15), (x + s * .7175, (y0 + y1) / 2, .335), RAIL(), rt)
        box(f'{name}_railfoot{s}', (.15, L, .03), (x + s * .7175, (y0 + y1) / 2, .275), RAIL(), rt)

def track_prop(rt): track(rt, -10, 10)

# ------------------------------------------------------------------ the set
ZP = 1.25                    # platform / concourse floor level
SX, SZ, RISE = 27.0, 11.0, 16.0          # vault half-span, springing height, rise
SY0, SY1 = -52.0, 70.0                    # shed ends
TRACKS = [-15.0, -5.0, 5.0, 15.0]
PLATS = [(-26.6, -16.75), (-13.25, -6.75), (6.75, 13.25), (16.75, 26.6)]
TRAIN_STOP = -50.0
def ell(t, s=1.0): return (SX * s * math.cos(t), SZ + RISE * s * math.sin(t))

def station(rt):
    random.seed(11)
    # ground, street, plaza
    box('st_ground', (220, 420, .02), (0, 60, .01), mat('ApLawn', 0x6b9a4a, 0, .9), rt)
    box('st_street', (120, 16, .04), (0, -104, .02), mat('ApAsphalt', 0x3c3e42, 0, .85), rt)
    for k in range(12): box(f'st_lane{k}', (3, .15, .006), (-55 + k * 10, -104, .045), mat('ApWhiteMark', 0xf2f2f0, 0, .6), rt)
    pz = box('st_plaza', (90, 14, ZP), (0, -87, ZP / 2), mat('StPaving', 0xffffff, 0, .7, tex='paving_col.jpg', ntex='paving_nrm.jpg', nstr=.5), rt); uv_box(pz, 3.0)
    for k in range(5): box(f'st_step{k}', (40, .45, (k + 1) * .25), (0, -96.25 + .45 * k + .225, (k + 1) * .125), SAND(), rt)
    place(taxi, rt, 'st_taxi1', (-14, -103, .04), rz=U); place(taxi, rt, 'st_taxi2', (-6, -101.6, .04), rz=U); place(taxi, rt, 'st_taxi3', (20, -103.5, .04), rz=-U)
    for k, x in enumerate((-24, -12, 12, 24)): place(platform_lamp, rt, f'st_plazalamp{k}', (x, -90, ZP), h=4.6)
    for k, x in enumerate((-36, -30, 30, 36)): place(monstera, rt, f'st_plant{k}', (x, -84, ZP), sc=1.6)
    # base slab for concourse and track bed
    box('st_podium', (64, 28.4, ZP), (0, -66.8, ZP / 2), SAND(), rt)
    # ---------- headhouse
    FY0, FY1, FH = -80.6, -79.4, 22.0
    for x0, x1 in ((-30, -10), (10, 30)):
        o = box(f'hh_front{x0}', (x1 - x0, FY1 - FY0, FH), ((x0 + x1) / 2, (FY0 + FY1) / 2, FH / 2), SAND(), rt); uv_box(o, 3.0)
    # centre bay: door band, arched window, spandrels, attic
    band = [(-10, 0), (10, 0), (10, 6.5), (-10, 6.5)]
    DX = [(-6, -4.5, -1.5), (0, -1.5, 1.5), (6, 4.5, 7.5)]
    pieces = [(-10, -7.5), (-4.5, -1.5), (1.5, 4.5), (7.5, 10)]
    for k, (a, b) in enumerate(pieces): uv_box(box(f'hh_pier{k}', (b - a, 1.2, 6.5), ((a + b) / 2, -80, 3.25), SAND(), rt), 3.0)
    for k, (c, a, b) in enumerate(DX): box(f'hh_lintel{k}', (b - a, 1.2, 6.5 - ZP - 4.5), (c, -80, ZP + 4.5 + (6.5 - ZP - 4.5) / 2), SAND(), rt)
    box('hh_cornice_low', (61, 1.8, .5), (0, -80.3, 6.75), SAND(), rt, bev=.1)
    arc = [(10 * math.cos(math.pi * i / 24), 8 + 10 * math.sin(math.pi * i / 24)) for i in range(25)]
    prism_xz('hh_spandrel_r', [(10, 8), (10, FH), (0, FH)] + arc[12:0:-1], -80.6, -79.4, SAND(), rt)
    prism_xz('hh_spandrel_l', [(0, FH), (-10, FH), (-10, 8)] + arc[23:11:-1], -80.6, -79.4, SAND(), rt)
    box('hh_attic', (24, 1.4, 4.0), (0, -80, FH + 2.0), SAND(), rt, bev=.05)
    box('hh_attic_cornice', (25, 2.0, .5), (0, -80.2, FH + 4.2), SAND(), rt, bev=.1)
    box('hh_cornice', (61, 2.0, .6), (0, -80.2, FH + .3), SAND(), rt, bev=.12)
    tg_ = node('hh_titleglow', rt); glow_on(tg_, .15)
    text('hh_title', 'KURO CENTRAL', 1.45, (0, -80.8, FH + .75), M_glow('StTitleGold', 0xffd58a, 2.5), tg_, .12)
    prism_xz('hh_window_glass', [(-10, 6.5), (10, 6.5)] + arc, -80.05, -79.95, CLEAR(), rt)
    for x in (-6, -2, 2, 6):
        zt = 8 + math.sqrt(max(0, 100 - x * x)); stick(f'hh_mullion{x}', (x, -80, 6.5), (x, -80, zt), .12, IRON(), rt, 8)
    for z in (9.5, 12.5): stick(f'hh_transom{z}', (-math.sqrt(100 - (z - 8) ** 2) if z > 8 else -10, -80, z), (math.sqrt(100 - (z - 8) ** 2), -80, z), .1, IRON(), rt, 8)
    torus('hh_arch_ring', 10, .22, (0, -80, 8), SAND(), rt, 48, 8, (U, 0, 0), math.pi, 0)
    torus('hh_arch_inner', 5.5, .1, (0, -80, 8), IRON(), rt, 32, 6, (U, 0, 0), math.pi, 0)
    for k in range(1, 6):
        a = math.pi * k / 6; stick(f'hh_spoke{k}', (5.5 * math.cos(a), -80, 8 + 5.5 * math.sin(a)), (10 * math.cos(a), -80, 8 + 10 * math.sin(a)), .09, IRON(), rt, 6)
    ck = node('hh_clock', rt, (0, -80.9, FH - 2.0)); clock_face(ck, 1.8, 'hhc')
    # front doors (slide apart)
    DOORS = []
    for k, (c, a, b) in enumerate(DX):
        for s in (-1, 1):
            d = node(f'hh_door{k}{s}', rt, (c + s * .75, -80, ZP))
            box(f'hh_doorgl{k}{s}', (1.45, .06, 4.45), (0, 0, 2.25), CLEAR(), d)
            box(f'hh_doorfr{k}{s}', (1.5, .1, .1), (0, 0, 4.45), mat('StBrass', 0xc9a24a, 1, .3), d)
            cl, op = (c + s * .75, -80, ZP), (c + s * 2.1, -80, ZP)
            clip(d, 'open', 'location', [(0, cl), (GO, cl), (GO + 1.2, op)])
            if k == 1: DOORS.append((d, 'location', cl, op))
        sg = box(f'hh_canopy{k}', (3.6, 1.6, .15), (c, -81.2, ZP + 4.8), mat('StBrass', 0xc9a24a, 1, .3), rt)
    # corner towers
    for s in (-1, 1):
        tx = s * 30
        uv_box(box(f'hh_tower{s}', (8, 8, 30), (tx, -77, 15), SAND(), rt), 3.0)
        box(f'hh_tower_cornice{s}', (9, 9, .6), (tx, -77, 30.3), SAND(), rt, bev=.12)
        cyl(f'hh_tower_roof{s}', 4.6, 7, (tx, -77, 30.6), COPPER(), rt, 4, r2=.05).rotation_euler = (0, 0, math.pi / 4)
        stick(f'hh_flagpole{s}', (tx, -77, 37.4), (tx, -77, 41), .06, STEEL(), rt, 6)
        for z in (8, 14, 20, 26):
            box(f'hh_twin{s}{z}', (1.4, .1, 2.6), (tx, -81.06, z), mat('StDarkWin', 0x1a2430, .2, .1, emit=0xffd9a0, emit_s=.4), rt)
    # side and back walls of the concourse
    for s in (-1, 1): uv_box(box(f'hh_side{s}', (1.2, 28, FH), (s * 30.6, -66, FH / 2), SAND(), rt), 3.0)
    box('hh_roof', (62, 29, 1.2), (0, -66, 16.6), SAND(), rt)
    box('hh_roof_top', (62, 29, 1.0), (0, -66, FH - .5), mat('StRoofDark', 0x4a4f55, .3, .6), rt)
    TE = math.asin((17.2 - SZ) / RISE)
    for s in (-1, 1):   # wall pieces between concourse and shed outside the vault
        pts = [(27.0, ZP), (30.0, ZP), (30.0, 17.2)] + [ell(TE * (1 - i / 8)) for i in range(9)]
        prism_xz(f'hh_shedwall{s}', [(s * x, z) for x, z in pts], -52.6, -52.0, SAND(), rt)
    prism_xz('hh_gable', [ell(TE + (math.pi - 2 * TE) * k / 30) for k in range(31)], -52.6, -52.0, SAND(), rt)
    gk = node('hh_gableclock', rt, (0, -51.9, 21.0), (0, 0, math.pi)); clock_face(gk, 2.4, 'gbc')
    # concourse interior
    fl = box('cc_floor', (60, 26.8, .06), (0, -66, ZP + .03), MARB(), rt); uv_box(fl, 2.5)
    beams = []
    for k in range(13): beams.append(((.5, 28, .8), (-29 + k * 4.83, -66, 15.6)))
    for k in range(7): beams.append(((60, .5, .8), (0, -79 + k * 4.5, 15.6)))
    boxes_mesh('cc_coffers', beams, mat('StCofferCream', 0xf0e6d2, 0, .55), rt)
    lg = node('cc_lights', rt)
    for i in range(3):
        for j in range(2):
            x, y = -15 + i * 15, -74 + j * 10
            stick(f'cc_rod{i}{j}', (x, y, 15.2), (x, y, 10.5), .02, mat('StBrass', 0xc9a24a, 1, .3), rt, 6)
            torus(f'cc_chand{i}{j}', 1.1, .06, (x, y, 10.4), mat('StBrass', 0xc9a24a, 1, .3), rt, 24, 6)
            for k in range(8):
                a = k * math.pi / 4; sphere(f'cc_bulb{i}{j}{k}', .14, (x + 1.1 * math.cos(a), y + 1.1 * math.sin(a), 10.6), WARML(), lg, 10, 6)
            sphere(f'cc_globe{i}{j}', .45, (x, y, 10.2), M_glow('StGlobe', 0xfff0d6, 5), lg, 16, 10)
    for x in (-29.9, 29.9):
        for k in range(5): box(f'cc_sconce{x}{k}', (.1, .5, .8), (x * .998, -76 + k * 5.5, 6.0), WARML(), lg)
    glow_on(lg, .2)
    bd = node('cc_board', rt, (0, -60.5, ZP + 8.2)); rail_board(bd)
    for x in (-5, 5): stick(f'cc_board_cable{x}', (x, -60.5, ZP + 10.5), (x, -60.5, 15.2), .02, STEEL(), rt, 6)
    place(station_clock, rt, 'cc_pillarclock', (0, -69, ZP + .06))
    for k in range(6): place(ticket_machine, rt, f'cc_tm{k}', (-29.3, -76 + k * 1.3, ZP + .06), rz=U)
    place(kiosk, rt, 'cc_kiosk', (-22, -71, ZP + .06), rz=0, label='KURO MART')
    place(kiosk, rt, 'cc_bakery', (22, -71, ZP + .06), rz=0, label='KURO BAKERY', col=0x8a5a3a)
    for k in range(4):
        for s in (-1, 1): place(platform_bench, rt, f'cc_bench{k}{s}', (s * 10, -76 + k * 3.2, ZP + .06), rz=math.pi)
    # ticket gates across the whole concourse at y -56 (passengers go +y)
    GF = {}
    for gi, gx in enumerate((-26.4, -12.6, 1.2, 15.0)):
        gn = node(f'cc_gates{gi}', rt, (0, -56.0, ZP + .06)); GF[gi] = ticket_gates(gn, 12, gx)
    sg = node('cc_platsigns', rt)
    for k, (a, b) in enumerate(PLATS):
        cx = (a + b) / 2
        box(f'cc_psign{k}', (4.2, .15, .9), (cx, -55.0, 6.5), mat('StSignNavy', 0x1b2b55, .2, .4), rt)
        label = ('TRACK 1', 'TRACKS 1-2', 'TRACKS 3-4', 'TRACK 4')[k]
        text(f'cc_psign_t{k}', label, .38, (cx, -55.1, 6.35), WHITEL(), sg, .01)
        stick(f'cc_psign_rod{k}', (cx, -55, 6.95), (cx, -55, 15.2), .02, STEEL(), rt, 6)
    glow_on(sg, .3)
    # ---------- train shed
    for s in (-1, 1):
        w = box(f'sh_wall{s}', (1.0, SY1 - SY0, SZ + .5), (s * (SX + .5), (SY0 + SY1) / 2, (SZ + .5) / 2), BRICK(), rt); uv_box(w, 2.5)
        piers = [((1.3, 1.4, SZ + .5), (s * (SX + .2), SY0 + 3.5 + 7 * k, (SZ + .5) / 2)) for k in range(17)]
        boxes_mesh(f'sh_piers{s}', piers, SAND(), rt)
        for k in range(17):
            y = SY0 + 7 * k
            torus(f'sh_blind{s}{k}', 2.5, .18, (s * (SX - .02), y + 7, 6.5), SAND(), rt, 16, 6, (U, 0, U), math.pi, 0)
        box(f'sh_wallcap{s}', (1.8, SY1 - SY0, .5), (s * (SX + .3), (SY0 + SY1) / 2, SZ + .6), SAND(), rt, bev=.1)
    # roof: zinc lower bands, glass upper, ribs, purlins, ridge lantern
    TS = [k * math.pi / 40 for k in range(41)]
    def roof_strip(name, t0, t1, m, s=1.0, n=10):
        ts = [t0 + (t1 - t0) * i / n for i in range(n + 1)]
        verts = [(ell(t, s)[0], y, ell(t, s)[1]) for y in (SY0, SY1) for t in ts]
        faces = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]
        return mesh_obj(name, verts, faces, m, rt, True)
    roof_strip('sh_zinc_r', 0, .42, ZINC(), 1.002, 8); roof_strip('sh_zinc_l', math.pi - .42, math.pi, ZINC(), 1.002, 8)
    roof_strip('sh_glass', .42, math.pi - .42, ROOFGL(), 1.0, 32)
    ribs = []
    for k in range(19):
        y = SY0 + .3 + 6.75 * k if k < 18 else SY1 - .3
        ribs.append(tube(f'sh_rib{k}', [Vector((ell(t)[0], y, ell(t)[1])) for t in TS], .26, IRON(), rt, 8))
        inn = lambda t: (SX * .95 * math.cos(t), SZ + (RISE - 1.2) * math.sin(t))
        ribs.append(tube(f'sh_ribi{k}', [Vector((inn(t)[0], y, inn(t)[1])) for t in TS[1:-1]], .12, IRON(), rt, 6))
        for j in range(1, 38):
            pa, pb = (ell(TS[j]), inn(TS[j + 1])) if j % 2 else (inn(TS[j]), ell(TS[j + 1]))
            ribs.append(stick(f'sh_lat{k}_{j}', (pa[0], y, pa[1]), (pb[0], y, pb[1]), .05, IRON(), rt, 5))
    bpy.context.view_layer.update(); join('sh_ribs', ribs, rt)
    purl = [stick(f'sh_purlin{j}', (ell(TS[j])[0], SY0, ell(TS[j])[1] - .05), (ell(TS[j])[0], SY1, ell(TS[j])[1] - .05), .07, IRON(), rt, 6) for j in range(4, 37, 3)]
    bpy.context.view_layer.update(); join('sh_purlins', purl, rt)
    box('sh_lantern', (3.2, SY1 - SY0, 1.2), (0, (SY0 + SY1) / 2, SZ + RISE + .5), ZINC(), rt)
    # north gable: arch, glazed fan above z 12, mullions
    tube('sh_gable_arch', [Vector((ell(t)[0], SY1, ell(t)[1])) for t in TS], .42, IRON(), rt, 10)
    box('sh_gable_beam', (2 * SX, .6, .7), (0, SY1, 12.0), IRON(), rt)
    tz = [t for t in TS if ell(t)[1] >= 12.0]
    prism_xz('sh_gable_glass', [(ell(tz[0])[0], 12.0)] + [ell(t) for t in tz] + [(ell(tz[-1])[0], 12.0)], SY1 - .05, SY1 + .05, ROOFGL(), rt)
    for x in range(-24, 25, 4):
        zt = SZ + RISE * math.sqrt(max(0, 1 - (x / SX) ** 2)); stick(f'sh_gmul{x}', (x, SY1, 12.0), (x, SY1, zt), .1, IRON(), rt, 6)
    for z in (16, 20, 24):
        xx = SX * math.sqrt(max(0, 1 - ((z - SZ) / RISE) ** 2)); stick(f'sh_gtr{z}', (-xx, SY1, z), (xx, SY1, z), .08, IRON(), rt, 6)
    # floor between tracks, tracks, platforms
    box('sh_trackbed', (2 * SX, SY1 - SY0 + 2, .05), (0, (SY0 + SY1) / 2, .025), mat('StTrackFloor', 0x55524d, 0, .9), rt)
    for k, x in enumerate(TRACKS):
        track(rt, SY0 + .4, 260, x, f'sh_track{k}')
        place(buffer_stop, rt, f'sh_buffer{k}', (x, SY0 + .6, .2))
    for k, (a, b) in enumerate(PLATS):
        cx, w = (a + b) / 2, b - a
        p = box(f'pf_{k}', (w, SY1 - SY0 - 5.4, ZP), (cx, (SY0 - .6 + SY1 - 6) / 2, ZP / 2), PLAT(), rt); uv_box(p, 2.0)
        for e, sgn in ((a, 1), (b, -1)):
            if abs(e) > 26: continue
            box(f'pf_cope{k}{sgn}', (.5, SY1 - SY0 - 5.4, .05), (e + sgn * .25, (SY0 - .6 + SY1 - 6) / 2, ZP + .02), COPING(), rt)
            box(f'pf_tact{k}{sgn}', (.3, SY1 - SY0 - 5.4, .012), (e + sgn * .85, (SY0 - .6 + SY1 - 6) / 2, ZP + .006), TACT(), rt)
            box(f'pf_white{k}{sgn}', (.08, SY1 - SY0 - 5.4, .006), (e + sgn * 1.25, (SY0 - .6 + SY1 - 6) / 2, ZP + .003), mat('ApWhiteMark', 0xf2f2f0, 0, .6), rt)
        lamps = node(f'pf_lamps{k}', rt)
        for j in range(8):
            y = SY0 + 8 + j * 14
            place(platform_lamp, rt if j % 2 else rt, f'pf_lamp{k}{j}', (cx, y, ZP))
            if j % 2 == 0: place(platform_bench, rt, f'pf_bench{k}{j}', (cx + (1.2 if w > 7 else 0), y + 6, ZP), rz=U if w > 7 else 0)
        if 0 < k < 3:
            place(vending, rt, f'pf_vend{k}', (cx + 2.4, -30, ZP), rz=-U)
            sc = node(f'pf_screen{k}', rt, (cx, -40, ZP)); scg = node(f'pf_screeng{k}', sc)
            stick(f'pf_scpost{k}', (0, 0, 0), (0, 0, 3.4), .07, IRON(), sc, 8)
            for f in (-1, 1):
                box(f'pf_scbox{k}{f}', (1.6, .12, .55), (0, f * .07, 3.1), BOARD(), sc)
                tr_ = ('3', '4') if k == 2 else ('1', '2')
                txt = f'KR 300 BUSAN 14:05' if (k == 2 and f < 0) else (f'KR 112 GANGNEUNG' if k == 1 else 'KR 044 YEOSU 14:35')
                text(f'pf_sctx{k}{f}', txt, .12, (0, f * .14, 3.08), AMBER(), scg, .004, rot=(U, 0, 0 if f < 0 else math.pi))
            nb = node(f'pf_num{k}', rt, (cx, SY0 + 3.0, ZP)); nbg = node(f'pf_numg{k}', nb)
            stick(f'pf_numpost{k}', (0, 0, 0), (0, 0, 3.6), .08, IRON(), nb, 8)
            box(f'pf_numbox{k}', (1.4, .2, 1.4), (0, 0, 4.1), mat('StSignNavy', 0x1b2b55, .2, .4), nb, bev=.06)
            for f in (-1, 1):
                text(f'pf_numtx{k}{f}', ' '.join(('1', '2') if k == 1 else ('3', '4')), .7, (0, f * .11, 3.82), WHITEL(), nbg, .01, rot=(U, 0, 0 if f < 0 else math.pi))
            glow_on(scg, .35); glow_on(nbg, .35)
    # overhead wires: contact + messenger per track, span wires at each rib
    wires = []
    for x in TRACKS:
        wires.append(stick(f'ow_contact{x}', (x, SY0 + 3, 5.35), (x, 250, 5.35), .012, DARK(), rt, 4))
        wires.append(stick(f'ow_mess{x}', (x, SY0 + 3, 6.4), (x, 250, 6.4), .012, DARK(), rt, 4))
        for j in range(0, 44): wires.append(stick(f'ow_drop{x}{j}', (x, SY0 + 4 + j * 4.5, 5.35), (x, SY0 + 4 + j * 4.5, 6.4), .006, DARK(), rt, 3))
    for k in range(18): wires.append(stick(f'ow_span{k}', (-SX, SY0 + 3.6 + 6.75 * k, 7.2), (SX, SY0 + 3.6 + 6.75 * k, 7.2), .012, DARK(), rt, 4))
    for j in range(5):
        y = SY1 + 15 + j * 38
        for s in (-1, 1): wires.append(stick(f'ow_mast{j}{s}', (s * 21, y, 0), (s * 21, y, 7.6), .18, IRON(), rt, 8))
        wires.append(box(f'ow_portal{j}', (42.4, .3, .4), (0, y, 7.6), IRON(), rt))
    bpy.context.view_layer.update(); join('ow_wires', wires, rt)
    # ---------- trains
    tA = node('tr_waiting', rt, (TRACKS[1], TRAIN_STOP + 2.0 + TRAIN_L, 0), (0, 0, math.pi)); bullet_train(tA, interior=False)
    tB = node('tr_arriving', rt, (TRACKS[2], TRAIN_STOP, 0)); doors, ends = bullet_train(tB, interior=True)
    for d in doors: clip(d, 'doors', 'location', door_keys(d, GO, GO + 6))
    clip(tB, 'depart', 'location', [(0, (5, TRAIN_STOP, 0)), (GO, (5, TRAIN_STOP, 0))] + [(GO + i, (5, TRAIN_STOP + .6 * i * i, 0)) for i in range(1, 15)])
    # ---------- fly-through (40 s)
    E = ZP + 1.65
    arr = [(0, (5, TRAIN_STOP, 0)), (2.5, (5, TRAIN_STOP, 0)), (2.6, (5, TRAIN_STOP + 150, 0))]
    for i in range(11):
        t = 15 + i; f = 1 - i / 10.0; arr.append((t, (5, TRAIN_STOP + 150 * f * f, 0)))
    clip(tB, 'flythrough', 'location', arr)
    car1_door = [d for d in doors if d.name.startswith('tr_car1_door0')][0]
    DY = TRAIN_STOP + 26.8 + 1.1
    XA = 5 - .24
    XG = 10.225
    flycam(rt, [(0, (0, -122, 3.4), (U + .17, 0, 0)), (5.0, (0, -98, 3.0), (U + .12, 0, 0)), (8.0, (0, -83, E), (U + .03, 0, 0)),
                (9.6, (0, -78.0, E), (U + .05, 0, 0)), (12.0, (0, -70.5, E), (U + .32, 0, 0)), (14.5, (4.5, -65, E), (U + .08, 0, -.55)),
                (16.2, (XG, -58.2, E), (U + .02, 0, -.03)), (17.6, (XG, -54.0, E), (U, 0, 0)), (19.5, (9.2, -49.5, E), (U + .02, 0, .15)),
                (22.0, (8.4, -45.0, E + .1), (U + .02, 0, .32)), (25.0, (8.3, -30.0, E), (U + .01, 0, .55)), (26.6, (8.3, DY, E), (U, 0, U)),
                (28.6, (6.6, DY, E + .03), (U, 0, U)), (29.8, (5.3, DY, E + .05), (U, 0, .9)), (31.2, (XA, DY + .7, E + .05), (U - .02, 0, 0)),
                (33.0, (XA, DY + 2.6, E + .05), (U - .03, 0, 0)), (40.0, (XA, DY + 17.0, E + .05), (U - .03, 0, 0))], DOORS, (7.0, 8.2))
    kd = door_keys(car1_door, 25.8); clip(car1_door, 'flythrough', 'location', kd + [(40, kd[-1][1])])
    if ends:
        e = ends[0]; p = tuple(e.location)
        clip(e, 'flythrough', 'location', [(0, p), (29.6, p), (30.6, (p[0] + .95, p[1], p[2])), (40, (p[0] + .95, p[1], p[2]))])
    for s_ in (-1, 1):
        clip(GF[2][(9, s_)], 'flythrough', 'rotation_euler', [(0, (0, 0, 0)), (16.2, (0, 0, 0)), (16.8, (0, 0, s_ * 1.45)), (40, (0, 0, s_ * 1.45))])
    for o in rt.children_recursive:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name in ('StStone', 'StBrick', 'StMarble', 'StBallast'):
            uv_box(o, 2.5)
    finish(2.0)
station.keep_origin = True

ASSETS = {'ka_set_station': station, 'ka_kuro_express': bullet_train_prop, 'ka_station_clock': station_clock_prop,
          'ka_ticket_gates': ticket_gates_prop, 'ka_rail_board': rail_board_prop, 'ka_buffer_stop': buffer_stop,
          'ka_platform_lamp': platform_lamp_prop, 'ka_platform_bench': platform_bench, 'ka_train_seat_row': train_seat_row,
          'ka_station_kiosk': kiosk_prop, 'ka_track_section': track_prop}
if __name__ == '__main__': run(ASSETS)
