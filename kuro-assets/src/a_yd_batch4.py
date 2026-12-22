"""Batch 4 of the 2026-12-22 push, for merge_gpt.py: Yeouido Hangang Park along the north shore.

The GPT file had the north bank as a bare, bumpy green slope. Following the real park (Seoul Hangang Park office:
the Mulbit floating stage sits by Mulbit Plaza between the south ends of Mapo and Seogang bridges, just downstream
of Mapo Bridge; 562 m2 stage, 200 indoor and 2,200 outdoor seats, a water-droplet shape with a roof that opens and
LED skin lighting; music fountain and the plaza's stepped water):
  - the bank is graded: a low riverside level about 2.5 m above the water, rising to the embankment
  - a concrete riverside promenade with railing, lamps and benches all along the water
  - the red Han River bike path beside it, with its white centre line
  - rows of zelkova and ginkgo, and shade canopies on the lawns
  - the Mulbit floating stage: a white ribbed droplet shell on a pontoon, LED-lit, with a footbridge to the bank;
    the stepped stands facing it, and Mulbit Plaza with its shallow pools and stepped water
  - riverside convenience pavilions and toilets
  - the Yeouido ferry pier east of Mapo Bridge, near Yeouinaru Station (37.527056 126.932806), with a cruise boat
The shoreline is found from the river itself: rays cast across the bank find where land meets water.
"""
import math, random
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from a_yd_kit import *
import a_yd_kit

RIVER_Z = 5.0
BANK_Z = 7.6
TOP_Z = 12.0
A = Vector((-2330.0, 1560.0)); B_ = Vector((-820.0, 600.0))      # the north bank, west to east
PAVE = lambda: M('B4Promenade', 0xb8b4aa, 0, .8, tex='paving_col.jpg', ntex='paving_nrm.jpg', nstr=.6)
BIKE = lambda: M('B4BikePath', 0x8e3a30, 0, .85)
BIKEW = lambda: M('B4BikeLine', 0xf2f2ee, 0, .6)
STEEL = lambda: M('B4Rail', 0xb9bec2, .8, .35)
STAND = lambda: M('B4Stand', 0xc9c3b6, 0, .75, tex='paving_col.jpg', ntex='paving_nrm.jpg', nstr=.4)
SHELL = lambda: M('B4StageShell', 0xf4f6f8, .1, .3, emit=0x9fd8ff, emit_s=1.2)
RIB = lambda: M('B4StageRib', 0xe8eaec, .6, .3)
DECK = lambda: M('B4Deck', 0x6f5a46, 0, .7)
POOL = lambda: M('B4Pool', 0x2b4f5e, .2, .04)
HULL = lambda: M('B4BoatHull', 0xf2f2f0, .2, .3)
BOATG = lambda: M('B4BoatGlass', 0x1d2a33, .5, .06, emit=0xffe2b0, emit_s=1.6)
CANOPY = lambda: M('B4Canopy', 0xf0efe8, 0, .6)

def _shore(scene, dg):
    """sample the water's edge along the bank every 6 m; returns [(edge point, inland unit normal)]"""
    u = (B_ - A).normalized(); n_out = Vector((u.y, -u.x))          # towards the river (north-east)
    if n_out.dot(Vector((.5, .85))) < 0: n_out = -n_out
    L = (B_ - A).length; pts = []
    s = 0.0
    while s < L:
        base = A + u * s - n_out * 260
        edge = None
        for k in range(0, 520, 2):
            q = base + n_out * k
            ok, loc, _, _, ob, _ = scene.ray_cast(dg, Vector((q.x, q.y, 300)), Vector((0, 0, -1)))
            if ok and ob.name == '한강' and loc.z < RIVER_Z + .5:
                edge = q; break
        if edge is not None: pts.append(edge)
        s += 6.0
    # smooth the jagged terrain edge
    sm = []
    for i in range(len(pts)):
        win = pts[max(0, i - 4): i + 5]; sm.append(sum(win, Vector((0, 0))) / len(win))
    out = []
    for i, p in enumerate(sm):
        a = sm[max(0, i - 1)]; c = sm[min(len(sm) - 1, i + 1)]; t = (c - a).normalized()
        inland = Vector((-t.y, t.x))
        if inland.dot(n_out) > 0: inland = -inland
        out.append((p, inland))
    return out

def _grade_terrain(shore):
    """riverside level near the water, the embankment behind it, the GPT bumps on the bank flattened"""
    ter = bpy.data.objects.get('Seoul • terrain')
    if not ter: return
    from mathutils import kdtree
    kd = kdtree.KDTree(len(shore))
    for i, (p, n) in enumerate(shore): kd.insert(Vector((p.x, p.y, 0)), i)
    kd.balance()
    mw = ter.matrix_world; mi = mw.inverted(); k = 0
    for v in ter.data.vertices:
        w = mw @ v.co
        if w.z < RIVER_Z - .5: continue
        co, i, d = kd.find(Vector((w.x, w.y, 0)))
        p, n = shore[i]
        t = (Vector((w.x, w.y)) - p).dot(n)                    # metres inland from the water's edge
        if t < -3 or t > 260 or d > 300: continue
        if t < 0: z = RIVER_Z - .3                                        # just under the water
        elif t < 2: z = BANK_Z                                            # the river wall top
        elif t < 45: z = BANK_Z                                           # riverside level: promenade, bike path, lawns
        elif t < 70: z = BANK_Z + (t - 45) / 25 * (TOP_Z - BANK_Z)        # the embankment slope
        else: z = min(w.z, TOP_Z)                                         # GPT's bumps flattened
        v.co = mi @ Vector((w.x, w.y, z)); k += 1
    ter.data.update()
    print('GRADED terrain vertices', k)

def _strip(b, shore, o0, o1, z, m, sc=4.0):
    for (p, n), (q, m2) in zip(shore[:-1], shore[1:]):
        a0, a1 = p + n * o0, p + n * o1; b0, b1 = q + m2 * o0, q + m2 * o1
        b.face([(a0.x, a0.y, z), (b0.x, b0.y, z), (b1.x, b1.y, z), (a1.x, a1.y, z)],
               [(0, 0), ((q - p).length / sc, 0), ((q - p).length / sc, (o1 - o0) / sc), (0, (o1 - o0) / sc)], m)

def promenade(rt, shore, rnd):
    b = B(); z = BANK_Z + .08
    _strip(b, shore, .3, 8.0, z, PAVE())
    _strip(b, shore, 12.0, 16.5, z + .02, BIKE(), 6.0)
    for i, ((p, n), (q, m2)) in enumerate(zip(shore[:-1], shore[1:])):     # bike path centre line, dashed
        if i % 2: continue
        a, c = p + n * 14.25, q + m2 * 14.25; d = (c - a); e = d.normalized(); w = Vector((-e.y, e.x)) * .07
        b.face([(a.x - w.x, a.y - w.y, z + .04), (a.x + d.x * .6 - w.x, a.y + d.y * .6 - w.y, z + .04),
                (a.x + d.x * .6 + w.x, a.y + d.y * .6 + w.y, z + .04), (a.x + w.x, a.y + w.y, z + .04)], [(0, 0), (1, 0), (1, 1), (0, 1)], BIKEW())
    # the river wall: a stone face from the promenade down into the water
    for (p, n), (q, m2) in zip(shore[:-1], shore[1:]):
        a, c = p + n * .3, q + m2 * .3
        b.face([(a.x, a.y, RIVER_Z - .5), (c.x, c.y, RIVER_Z - .5), (c.x, c.y, z), (a.x, a.y, z)], [(0, 0), (1, 0), (1, 1), (0, 1)], M('B4RiverWall', 0x8c8a84, 0, .8))
    # railing along the water
    for i, (p, n) in enumerate(shore[:-1]):
        q, m2 = shore[i + 1]
        a, c = p + n * .7, q + m2 * .7
        b.beam((a.x, a.y, z + 1.1), (c.x, c.y, z + 1.1), Vector((0, 0, 1)), .06, .08, STEEL())
        b.beam((a.x, a.y, z + .55), (c.x, c.y, z + .55), Vector((0, 0, 1)), .03, .03, STEEL())
        b.box((a.x, a.y, z + .55), (.08, .08, 1.1), STEEL())
    b.done('hangang_promenade', rt)
    import a_yd_street as S
    for i, (p, n) in enumerate(shore):
        rz = math.atan2(n.y, n.x)
        if i % 5 == 0:
            q = p + n * 8.6; inst('riverlamp', lamp_fn, rt, (q.x, q.y, z - rt.location.z), rz + math.pi, name='lamp_river')
        if i % 4 == 2:
            q = p + n * 9.6; inst('bench', S.bench_fn, rt, (q.x, q.y, z - rt.location.z), rz - math.pi / 2, name='river_bench')
        if i % 2 == 0:
            for off in (20 + rnd.uniform(-1.5, 1.5), 27 + rnd.uniform(-2, 2)):
                if rnd.random() < .8:
                    q = p + n * off
                    tree_real(rt, (q.x, q.y, (BANK_Z if off < 45 else TOP_Z) - rt.location.z), rnd.uniform(0, 6.28), rnd.choice(['zelkova', 'zelkova', 'ginkgo']), rnd.uniform(.85, 1.15))
        if i % 37 == 18:
            q = p + n * 36
            for k in range(3):
                c = q + Vector((-n.y, n.x)) * (k - 1) * 7
                b2 = B(); b2.box((c.x, c.y, BANK_Z + 3.0), (6, 6, .2), CANOPY(), rz=rz)
                for sx in (-2.7, 2.7):
                    for sy in (-2.7, 2.7):
                        pp = c + Vector((math.cos(rz), math.sin(rz))) * sx + Vector((-math.sin(rz), math.cos(rz))) * sy
                        b2.cyl((pp.x, pp.y, BANK_Z), .08, 3.0, STEEL(), 6)
                b2.done('river_canopy', rt)
        if i % 61 == 30:
            q = p + n * 33; inst('kiosk', S.kiosk_fn, rt, (q.x, q.y, BANK_Z - rt.location.z), rz + math.pi / 2, name='river_store')
            text('river_store_sign', '한강 편의점', 1.1, (q.x - n.x * 4.0, q.y - n.y * 4.0, BANK_Z + 3.55), M('B4StoreLetters', 0xffffff, 0, .4, emit=0xffffff, emit_s=3), rt, .1).rotation_euler = (math.pi / 2, 0, rz + math.pi / 2 + math.pi)
        if i % 61 == 50:
            q = p + n * 40; inst('toilet', S.toilet_fn, rt, (q.x, q.y, BANK_Z - rt.location.z), rz + math.pi / 2, name='river_toilet')

def _nearest(shore, x, y):
    t = Vector((x, y)); return min(range(len(shore)), key=lambda i: (shore[i][0] - t).length)

def mulbit(rt, shore, i):
    """the droplet-shaped floating stage, its footbridge, the stepped stands and Mulbit Plaza"""
    p, n = shore[i]; out = -n; rz = math.atan2(n.y, n.x); e = Vector((-n.y, n.x))
    c = p + out * 30.0
    b = B(); zd = RIVER_Z + .9
    pont = [c + out * 16 + e * 17, c - out * 12 + e * 17, c - out * 12 - e * 17, c + out * 16 - e * 17]
    b.prism([(v.x, v.y) for v in pont], RIVER_Z - .4, zd, (M('B4Pontoon', 0x9a9690, .3, .5), (6, 1)), cap=DECK())
    # droplet shell: ribs on a half-ellipsoid stretched toward the river, open on the land side
    R1, R2, H = 15.0, 11.0, 13.5; ribs = 16
    for k in range(ribs + 1):
        a = math.pi * (k / ribs)                        # half ring, opening faces the stands
        rows = []
        for j in range(9):
            t = j / 8 * math.pi / 2
            r = math.cos(t); zz = zd + H * math.sin(t) * (1 + .18 * math.cos(a))
            rows.append((c + out * (R1 * r * math.sin(a) * .9) + e * (R2 * r * math.cos(a)) + out * 2.0 * (1 - r), zz))
        for (pa, za), (pb, zb) in zip(rows[:-1], rows[1:]):
            b.beam((pa.x, pa.y, za), (pb.x, pb.y, zb), Vector((0, 0, 1)), .35, .45, RIB())
    # the membrane between the ribs
    rings = []
    for j in range(9):
        t = j / 8 * math.pi / 2; r = math.cos(t); ring = []
        for k in range(ribs + 1):
            a = math.pi * (k / ribs)
            ring.append((c + out * (R1 * r * math.sin(a) * .9) + e * (R2 * r * math.cos(a)) + out * 2.0 * (1 - r), zd + H * math.sin(t) * (1 + .18 * math.cos(a))))
        rings.append(ring)
    for r0, r1 in zip(rings[:-1], rings[1:]):
        for k in range(ribs):
            (a0, z0), (a1, z1), (b1, w1), (b0, w0) = r0[k], r0[k + 1], r1[k + 1], r1[k]
            b.face([(a0.x, a0.y, z0), (a1.x, a1.y, z1), (b1.x, b1.y, w1), (b0.x, b0.y, w0)], [(0, 0), (1, 0), (1, 1), (0, 1)], SHELL())
    b.box(((c - out * 4).x, (c - out * 4).y, zd + .6), (22, 12, 1.2), DECK(), rz=rz)            # stage floor
    # footbridge from the promenade
    f0, f1 = p + n * 2, c - out * 12
    b.beam((f0.x, f0.y, BANK_Z + .1), (f1.x, f1.y, zd), Vector((0, 0, 1)), 4.0, .4, DECK())
    b.done('mulbit_stage', rt)
    # stands: concentric steps rising inland, facing the stage
    st = B(); S = STAND()
    for k in range(9):
        r0 = 14 + k * 1.9; z0 = BANK_Z + k * .45
        arc = [p + n * r0 + e * (x - 32) for x in range(0, 65, 4)]
        for a, cc in zip(arc[:-1], arc[1:]):
            a2, c2 = a + n * 1.9, cc + n * 1.9
            st.face([(a.x, a.y, z0 + .45), (cc.x, cc.y, z0 + .45), (c2.x, c2.y, z0 + .45), (a2.x, a2.y, z0 + .45)], [(0, 0), (1, 0), (1, .5), (0, .5)], S)
            st.face([(a.x, a.y, z0), (cc.x, cc.y, z0), (cc.x, cc.y, z0 + .45), (a.x, a.y, z0 + .45)], [(0, 0), (1, 0), (1, .1), (0, .1)], S)
    st.done('mulbit_stands', rt)
    # Mulbit Plaza: paving with shallow pools and a stepped water cascade
    pl = B(); q = p + n * 18 + e * 60
    corners = [q + e * -24 + n * -6, q + e * 24 + n * -6, q + e * 24 + n * 30, q + e * -24 + n * 30]
    pl.face([(v.x, v.y, BANK_Z + .1) for v in corners], [(0, 0), (8, 0), (8, 6), (0, 6)], PAVE())
    for k in range(4):
        cc = q + n * (2 + k * 6) + e * (-12 + k * 2)
        pl.box((cc.x, cc.y, BANK_Z + .15 + k * .25), (30 - k * 4, 4.5, .1), POOL(), rz=math.atan2(e.y, e.x))
    pl.done('mulbit_plaza', rt)
    text('mulbit_sign', '물빛무대', 1.6, ((p + n * 12).x, (p + n * 12).y, BANK_Z + 1.4), M('B4StageLetters', 0xffffff, 0, .4, emit=0xbfe6ff, emit_s=3), rt, .2).rotation_euler = (math.pi / 2, 0, rz - math.pi / 2)

def ferry(rt, shore, i):
    """the Yeouido ferry pier: a two-storey floating terminal and a three-deck river cruise boat"""
    p, n = shore[i]; out = -n; rz = math.atan2(n.y, n.x); e = Vector((-n.y, n.x))
    c = p + out * 22; b = B(); zd = RIVER_Z + .8
    term = [c + e * 28 + out * 8, c - e * 28 + out * 8, c - e * 28 - out * 8, c + e * 28 - out * 8]
    b.prism([(v.x, v.y) for v in term], RIVER_Z - .5, zd, (M('B4Pontoon', 0x9a9690, .3, .5), (6, 1)), cap=DECK())
    inner = [c + e * 22 + out * 5, c - e * 22 + out * 5, c - e * 22 - out * 5, c + e * 22 - out * 5]
    b.prism([(v.x, v.y) for v in inner], zd, zd + 8, (fmat('cw_silver'), TILE['cw_silver']), cap=fmat('roof'))
    b.prism([(v.x, v.y) for v in inset([(v.x, v.y) for v in inner][::-1][::-1], -1.5)], zd + 8, zd + 8.6, (M('B4FerryRoof', 0x2e5d8c, 0, .5), (8, 1)))
    f0, f1 = p + n * 2, c - out * 8
    b.beam((f0.x, f0.y, BANK_Z + .1), (f1.x, f1.y, zd), Vector((0, 0, 1)), 3.5, .4, DECK())
    # the boat alongside, on the river side
    bc = c + out * 20; L, W = 62.0, 13.0
    hull = [bc + e * (L / 2) , bc + e * (L / 2 - 6) + out * (W / 2), bc - e * (L / 2) + out * (W / 2), bc - e * (L / 2) - out * (W / 2), bc + e * (L / 2 - 6) - out * (W / 2)]
    b.prism([(v.x, v.y) for v in hull], RIVER_Z - 1.0, RIVER_Z + 2.2, (HULL(), (8, 1)), cap=DECK())
    for k, (sh, h) in enumerate(((.9, 2.6), (.78, 2.4), (.6, 2.2))):
        z0 = RIVER_Z + 2.2 + k * 2.7
        deck = [bc + (v - bc) * sh for v in hull]
        b.prism([(v.x, v.y) for v in deck], z0, z0 + h - .3, (BOATG(), (8, 1)))
        b.prism([(v.x, v.y) for v in deck], z0 + h - .3, z0 + h, (HULL(), (8, 1)), cap=HULL())
    b.done('ferry_pier', rt)
    text('ferry_sign', '여의도 선착장', 1.5, ((c - out * 8.2).x, (c - out * 8.2).y, zd + 6.6), M('B4FerryLetters', 0xffffff, 0, .4, emit=0xffffff, emit_s=3), rt, .1).rotation_euler = (math.pi / 2, 0, rz - math.pi / 2)

def build(rt):
    from kit import text as _t
    globals()['text'] = _t
    a_yd_kit.reset_protos()
    bpy.context.view_layer.update()
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    shore = _shore(sc, dg)
    print('SHORE points', len(shore))
    if len(shore) < 20: return []
    _grade_terrain(shore)
    rnd = random.Random(44)
    promenade(rt, shore, rnd)
    mulbit(rt, shore, _nearest(shore, -1880, 1330))
    ferry(rt, shore, _nearest(shore, -1420, 990))
    return []
