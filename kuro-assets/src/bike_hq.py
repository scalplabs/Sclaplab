"""Detailed bicycles for close-up shots, built from real geometry.
Road bike: 54 cm endurance-road numbers (wheelbase 973, chainstays 410, BB drop 72, stack 555, reach 378,
73/73 degree angles, 45 mm fork offset), 700x28 tyres, disc brakes, 2x11 drivetrain with a real chain path,
drop bar with hoods and bar tape, saddle with rails.  City bike: step-through frame, 700x38 tyres, fenders,
chain guard, rear rack, wire basket, kickstand, upright bar and bell.  Kids bike: 16 inch wheels.
Each bike is joined into a few meshes (frame, parts, two wheel groups) so copies are cheap (clone())."""
import math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
from kit import mat, box, cyl, sphere, lathe, tube, bezier_pts, extrude_shape, mesh_obj, shade, bevel, join, uv_box, dup, link
from a_props_hd1 import node, stick, rbox
import pbrgen

PI = math.pi

# ------------------------------------------------------------ materials
def M_rubber(): return pbrgen.pbr_mat('BK2_Tyre', 'bk2', 'rubber_tread', 0xffffff, 0, .8, nstr=.8)
def M_rubber_s(): return pbrgen.pbr_mat('BK2_Rubber', 'bk2', 'rubber_smooth', 0xffffff, 0, .7, nstr=.4)
def M_black_alu(): return mat('BK2_BlackAlu', 0x141416, .6, .38)
def M_alu(): return pbrgen.pbr_mat('BK2_Alu', 'bk2', 'steel_brushed', 0xffffff, 1, .35, nstr=.3)
def M_chrome(): return pbrgen.pbr_mat('BK2_Chrome', 'bk2', 'chrome_worn', 0xffffff, 1, .1, nstr=.2)
def M_steel(): return mat('BK2_Steel', 0x9a9ca0, 1, .3)
def M_chain(): return mat('BK2_Chain', 0x86868a, 1, .38)
def M_saddle(): return pbrgen.pbr_mat('BK2_Saddle', 'bk2', 'leather', 0xffffff, 0, .5, nstr=.6)
def M_tape(): return mat('BK2_Tape', 0x161618, 0, .7)
def M_plastic(): return mat('BK2_Plastic', 0x1c1c1e, 0, .45)
def M_frame(col, name=None):
    return mat(name or f'BK2_Frame{col:06x}', col, .15 if col not in (0xf0f0f0, 0xe8e4dc) else 0, .28, coat=1.0)

def T(name, a, b, r, m, parent, n=16):
    o = stick(name, a, b, r, m, parent, n); uv_box(o, .2); return o

def torus_uv(name, R, r, m, parent, n=96, nr=16, urep=40, axis='x', loc=(0, 0, 0), sx=1.0):
    """torus with UVs (u around the ring, v around the tube); axis 'x' = wheel axis along x"""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    V = []
    for i in range(n + 1):
        a = 2 * PI * i / n; row = []
        for j in range(nr + 1):
            b = 2 * PI * j / nr
            rad = R + r * math.cos(b); ax = r * math.sin(b) * sx
            p = (ax, rad * math.cos(a), rad * math.sin(a)) if axis == 'x' else (rad * math.cos(a), rad * math.sin(a), ax)
            row.append(bm.verts.new(p))
        V.append(row)
    for i in range(n):
        for j in range(nr):
            try:
                f = bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
            except ValueError: continue
            for l, (u, v) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                l[uvl].uv = (u / n * urep, v / nr)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    from kit import from_bm
    ob = from_bm(name, bm, m, parent); ob.location = loc
    shade(ob, True, 0)
    return ob

def ring_x(name, prof, m, parent, n=96, x0=0.0):
    """lathe a closed (r, x) cross-section around the x axis"""
    p = [(r, z) for r, z in prof] + [prof[0]]
    o = lathe(name, p, (0, 0, 0), m, parent, n, close_top=False, close_bot=False)
    o.rotation_euler = (0, PI / 2, 0); o.location = (x0, 0, 0)
    return o

def gear_x(name, teeth, r_root, r_tip, thick, m, parent, hole=None, x=0.0):
    """toothed ring in the y-z plane (thickness along x)"""
    pts = []
    for k in range(teeth):
        a0 = 2 * PI * k / teeth; da = 2 * PI / teeth
        for f, rr in ((0.0, r_root), (.22, r_tip * .985), (.32, r_tip), (.58, r_tip), (.68, r_tip * .985), (.9, r_root)):
            a = a0 + f * da; pts.append((rr * math.cos(a), rr * math.sin(a)))
    o = extrude_shape(name, pts, thick, m, parent)
    if hole:
        c = cyl(name + '_cut', hole, thick * 4, (0, -thick * 2, 0), None, parent, 48, rot=(-PI / 2, 0, 0))
        bpy.context.view_layer.update()
        from kit import boolean
        boolean(o, c)
    o.rotation_euler = (0, 0, PI / 2); o.location = (x, 0, 0)
    uv_box(o, .1)
    return o

def tooth_pts(t, rp, rs=.0041, h=.0047, per=14):
    """real sprocket outline: a roller seat (circle of the roller radius centred on the pitch circle) between every
    pair of teeth, flanks rising to a rounded tip"""
    da = 2 * PI / t; phs = math.asin(min(rs / rp, .99)) * .9
    out = []
    for k in range(t):
        c = k * da
        for i in range(per):
            ph = -da / 2 + da * i / per
            a = abs(ph)
            if a < phs:
                r = rp * math.cos(a) - math.sqrt(max(rs * rs - (rp * math.sin(a)) ** 2, 0))
            else:
                re = rp * math.cos(phs) - math.sqrt(max(rs * rs - (rp * math.sin(phs)) ** 2, 0))
                u = (a - phs) / (da / 2 - phs)
                r = re + (rp + h - re) * math.sin(PI / 2 * u) ** .75 - .0006 * u ** 6
            out.append((r * math.cos(c + ph), r * math.sin(c + ph)))
    return out

def sprocket_x(name, teeth, thick, m, parent, hole=None, x=0.0, h=.0047, bev=.00045):
    rp = .0127 / (2 * math.sin(PI / teeth))
    o = extrude_shape(name, tooth_pts(teeth, rp, h=h, per=14 if teeth < 40 else 10), thick, m, parent)
    if hole:
        c = cyl(name + '_cut', hole, thick * 4, (0, -thick * 2, 0), None, parent, 64, rot=(-PI / 2, 0, 0))
        bpy.context.view_layer.update()
        from kit import boolean
        boolean(o, c)
    if bev: bevel(o, bev, 2, 30)
    shade(o, True, 30)
    o.rotation_euler = (0, 0, PI / 2); o.location = (x, 0, 0)
    uv_box(o, .1)
    return o

def taper(name, a, b, r0, r1, m, parent, n=18):
    """tapered round tube from a (radius r0) to b (radius r1)"""
    a, b = Vector(a), Vector(b); d = b - a
    o = cyl(name, r0, d.length, tuple(a), m, parent, n, r2=r1)
    o.rotation_euler = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    return o

def loft_x(name, sections, m, parent, smooth=True):
    """loft closed rounded-rectangle sections; each section = (centre Vector, half-width along y, half-thick along x,
    corner radius); sections run along z in the part's local frame"""
    bm = bmesh.new(); rings = []
    for c, hw, ht, rc in sections:
        rc = min(rc, hw * .95, ht * .95); ring = []
        for q in range(4):
            cx_ = (ht - rc) * (1 if q in (0, 3) else -1); cy_ = (hw - rc) * (1 if q in (0, 1) else -1)
            for j in range(5):
                a = PI / 2 * q + PI / 2 * j / 4
                ring.append(bm.verts.new(Vector(c) + Vector((cx_ + rc * math.cos(a), cy_ + rc * math.sin(a), 0))))
        rings.append(ring)
    for i in range(len(rings) - 1):
        A, B = rings[i], rings[i + 1]; n = len(A)
        for j in range(n): bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    from kit import from_bm
    o = from_bm(name, bm, m, parent); shade(o, True, 50); uv_box(o, .05)
    return o

def crank_arm(name, parent, sx, L=.1725):
    """forged hollow-look crank arm: wide boss at the spindle, tapering I-section, bowed outward to the pedal eye"""
    m = mat('BK2_CrankBlack', 0x0f0f11, .55, .3, coat=.15)
    secs = []
    for i in range(23):
        v = i / 22
        w = .0185 * (1 - v) + .0115 * v + .004 * math.exp(-((v - .0) / .12) ** 2) + .003 * math.exp(-((v - 1) / .08) ** 2)
        t = .0085 * (1 - v) + .0062 * v
        secs.append((Vector((sx * .006 * v * v, 0, -L * v)), w, t, .0036))
    o = loft_x(f'{name}_arm', secs, m, parent)
    o.rotation_euler = (0, 0, 0)
    boss = cyl(f'{name}_boss', .0205, .019, (-.0095, 0, 0), m, parent, 36, rot=(0, PI / 2, 0)); bevel(boss, .0025, 3, 30)
    eye = cyl(f'{name}_eye', .0128, .0158, (sx * .006 - .0079, 0, -L), m, parent, 28, rot=(0, PI / 2, 0)); bevel(eye, .002, 3, 30)
    ins = cyl(f'{name}_ins', .0075, .0162, (sx * .006 - .0081, 0, -L), M_alu(), parent, 20, rot=(0, PI / 2, 0))
    cap = cyl(f'{name}_cap', .011, .004, (sx * .0115 - .002, 0, 0), M_alu(), parent, 24, rot=(0, PI / 2, 0)); bevel(cap, .0008, 2, 30)
    hexr = cyl(f'{name}_hex', .005, .003, (sx * .0135 - .0015, 0, 0), mat('BK2_Hole', 0x050505, 0, .8), parent, 6, rot=(0, PI / 2, 0))
    return [o, boss, eye, ins, cap, hexr]

def pedal(name, parent, sx):
    """clipless road pedal: spindle, body with steel contact plate, rear spring cage"""
    pb_m = mat('BK2_PedalBody', 0x18181a, .2, .35, coat=.3)
    out = [T(f'{name}_spin', (0, 0, 0), (sx * .058, 0, 0), .006, M_steel(), parent, 12)]
    out.append(rbox(f'{name}_body', (.062, .068, .014), (sx * .052, 0, 0), pb_m, parent, .006))
    out.append(rbox(f'{name}_plate', (.044, .03, .003), (sx * .052, -.006, .0078), M_alu(), parent, .0012))
    out.append(rbox(f'{name}_hook', (.05, .012, .018), (sx * .052, .03, .006), pb_m, parent, .004))
    out.append(rbox(f'{name}_cage', (.046, .016, .014), (sx * .052, -.03, .003), pb_m, parent, .004))
    out.append(cyl(f'{name}_hub', .0095, .022, (sx * .012 - .011, 0, 0), M_alu(), parent, 16, rot=(0, PI / 2, 0)))
    return out

def rear_derailleur(name, parent, ra, ju, jl, x=.044):
    """hanger, B-knuckle, parallelogram links with pivot pins, P-knuckle, two-plate cage round the jockey wheels,
    limit screws, barrel adjuster and the cable housing"""
    blk = mat('BK2_RDBlack', 0x141416, .5, .32, coat=.2); out = []
    hb = Vector((x + .024, ra.y - .006, ra.z - .03))
    hp = [(0, .01), (.01, .006), (.004, -.03), (-.008, -.034), (-.012, -.004)]
    out.append(plate_yz(f'{name}_hanger', [(ra.y + u, ra.z + v) for u, v in hp], .004, M_alu(), parent, (x + .026, 0, 0), bev=.0008))
    bk = loft_x(f'{name}_bk', [(Vector((hb.x, hb.y + .002, hb.z + .006)), .011, .009, .004), (Vector((hb.x, hb.y + .004, hb.z - .01)), .012, .011, .005),
                                (Vector((hb.x, hb.y + .007, hb.z - .024)), .0105, .0115, .005)], blk, parent)
    out.append(bk)
    for dz, dy in ((0, 0), (-.016, .005)):
        out.append(cyl(f'{name}_bpin{dz}', .0042, .026, (hb.x - .013, hb.y + dy, hb.z + dz), M_alu(), parent, 14, rot=(0, PI / 2, 0)))
    for k in range(2):
        out.append(cyl(f'{name}_ls{k}', .0019, .008, (hb.x - .004 + .006 * k, hb.y - .01, hb.z + .006), M_steel(), parent, 8, rot=(PI / 2, 0, 0)))
    out.append(cyl(f'{name}_barrel', .0045, .014, (hb.x + .002, hb.y - .006, hb.z + .008), mat('BK2_Barrel', 0x2a2a2e, .6, .3), parent, 14, rot=(PI / 2 - .5, 0, 0)))
    pk = Vector((x + .016, ju[0] - .004, ju[1] + .02))
    for xo, wv in ((.011, .0065), (-.004, .0055)):
        a = Vector((hb.x + xo - .01, hb.y + .006, hb.z - .026)); b = Vector((pk.x + xo - .004, pk.y, pk.z + .004))
        d = b - a
        secs = [(a + d * t, wv * (1 - .2 * math.sin(PI * t)), .0016, .0012) for t in np.linspace(0, 1, 9)]
        lk = loft_x(f'{name}_link{xo}', [(Vector((0, 0, -d.length * t)), w_, h_, rc_) for (c_, w_, h_, rc_), t in zip(secs, np.linspace(0, 1, 9))], blk, parent)
        lk.location = a; lk.rotation_euler = Vector((0, 0, -1)).rotation_difference(d.normalized()).to_euler(); out.append(lk)
        for pnt in (a, b): out.append(cyl(f'{name}_lp{xo}{pnt.z:.3f}', .0026, .0045, (pnt.x - .00225, pnt.y, pnt.z), M_alu(), parent, 10, rot=(0, PI / 2, 0)))
    out.append(loft_x(f'{name}_pk', [(Vector((pk.x - .004, pk.y, pk.z + .01)), .0085, .009, .004), (Vector((pk.x - .004, pk.y, pk.z - .012)), .009, .0095, .004)], blk, parent))
    # cage plates: capsule round both jockeys
    def capsule(r1, r2, n=18):
        (y1, z1), (y2, z2) = ju, jl; ang = math.atan2(z2 - z1, y2 - y1); pts = []
        for i in range(n + 1):
            a = ang + PI / 2 + PI * i / n; pts.append((y2 + r2 * math.cos(a), z2 + r2 * math.sin(a)))
        for i in range(n + 1):
            a = ang - PI / 2 + PI * i / n; pts.append((y1 + r1 * math.cos(a), z1 + r1 * math.sin(a)))
        return pts
    out.append(plate_yz(f'{name}_cage_o', capsule(.0185, .0205), .0022, blk, parent, (x + .0075, 0, 0), bev=.0006))
    out.append(plate_yz(f'{name}_cage_i', capsule(.0165, .0185), .0018, M_alu(), parent, (x - .0068, 0, 0), bev=.0005))
    for k, (jy, jz) in enumerate((ju, jl)):
        out.append(cyl(f'{name}_jb{k}', .0058, .019, (x - .0095, jy, jz), M_alu(), parent, 16, rot=(0, PI / 2, 0)))
        out.append(cyl(f'{name}_jbh{k}', .0026, .0205, (x - .0102, jy, jz), mat('BK2_Hole', 0x050505, 0, .8), parent, 6, rot=(0, PI / 2, 0)))
    # cable housing from the chainstay into the barrel
    c0 = Vector((x + .006, ra.y + .09, ra.z + .01)); c3 = Vector((hb.x + .002, hb.y - .012, hb.z + .02))
    out.append(tube(f'{name}_housing', bezier_pts([c0, c0 + Vector((.006, -.05, -.004)), c3 + Vector((0, .0, .045)), c3], 18), .0026, M_plastic(), parent, 8))
    return out

def front_derailleur(name, parent, bb, st_dir, x_ring=.046, r_ring=.1062):
    """braze-on front derailleur: two cage plates following the big ring, tail bridge, swing arm and mount"""
    blk = mat('BK2_RDBlack', 0x141416, .5, .32, coat=.2); out = []
    a_mid = math.atan2(st_dir.z, st_dir.y) - .1
    def arc(r1, r2, a0, a1, n=14):
        pts = [(bb.y + r2 * math.cos(a0 + (a1 - a0) * i / n), bb.z + r2 * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
        pts += [(bb.y + r1 * math.cos(a1 - (a1 - a0) * i / n), bb.z + r1 * math.sin(a1 - (a1 - a0) * i / n)) for i in range(n + 1)]
        return pts
    out.append(plate_yz(f'{name}_co', arc(r_ring + .006, r_ring + .03, a_mid - .3, a_mid + .32), .0022, M_alu(), parent, (x_ring + .0095, 0, 0), bev=.0006))
    out.append(plate_yz(f'{name}_ci', arc(r_ring + .004, r_ring + .022, a_mid - .25, a_mid + .2), .0018, blk, parent, (x_ring - .0105, 0, 0), bev=.0005))
    tail = Vector((x_ring, bb.y + (r_ring + .016) * math.cos(a_mid - .29), bb.z + (r_ring + .016) * math.sin(a_mid - .29)))
    out.append(cyl(f'{name}_bridge', .0028, .02, (x_ring - .01, tail.y, tail.z), M_alu(), parent, 10, rot=(0, PI / 2, 0)))
    top = Vector((x_ring, bb.y + (r_ring + .036) * math.cos(a_mid), bb.z + (r_ring + .036) * math.sin(a_mid)))
    out.append(loft_x(f'{name}_arm', [(top + Vector((.002, .0, -.006)), .012, .009, .004), (top + Vector((.0, -.002, .014)), .011, .008, .004)], blk, parent))
    out.append(rbox(f'{name}_mount', (.018, .02, .032), tuple(top + Vector((-.012, -.006, .012))), blk, parent, .004, rot=(math.atan2(st_dir.y, st_dir.z), 0, 0)))
    out.append(cyl(f'{name}_bolt', .0035, .006, (x_ring + .0105, top.y - .004, top.z + .004), M_alu(), parent, 6, rot=(0, PI / 2, 0)))
    return out

# ------------------------------------------------------------ wheel
def wheel(name, parent, center, R_bead=.311, tyre_r=.014, spokes=24, disc=True, rim_depth=.026, deep_col=None, hub_w=.1, tyre_m=None):
    w = node(name, parent, center)
    R_out = R_bead + .004
    ring_x(f'{name}_rim', [(R_bead - rim_depth, -.006), (R_bead - .01, -.0105), (R_out, -.0105), (R_out, .0105), (R_bead - .01, .0105), (R_bead - rim_depth, .006)], M_black_alu() if deep_col is None else deep_col, w)
    torus_uv(f'{name}_tyre', R_out + tyre_r * .85, tyre_r, tyre_m or M_rubber(), w, 160, 18, 90, sx=1.0)
    # hub
    hb = cyl(f'{name}_hub', .019, hub_w * .7, (-hub_w * .35, 0, 0), M_black_alu(), w, 24, rot=(0, PI / 2, 0))
    for sx in (-1, 1):
        cyl(f'{name}_fl{sx}', .027, .003, (sx * hub_w * .33 - .0015, 0, 0), M_black_alu(), w, 32, rot=(0, PI / 2, 0))
    cyl(f'{name}_axle', .007, hub_w * 1.2, (-hub_w * .6, 0, 0), M_steel(), w, 12, rot=(0, PI / 2, 0))
    # spokes, 2-cross tangential lacing
    sp = []
    for i in range(spokes):
        side = 1 if i % 2 else -1
        ar = 2 * PI * i / spokes; dirn = 1 if (i // 2) % 2 else -1
        ah = ar + dirn * math.radians(62)
        a = (side * hub_w * .33, .026 * math.cos(ah), .026 * math.sin(ah))
        b = (side * .003, (R_bead - rim_depth + .002) * math.cos(ar), (R_bead - rim_depth + .002) * math.sin(ar))
        sp.append(stick(f'{name}_sp{i}', a, b, .0010, M_steel(), w, 5))
        sp.append(cyl(f'{name}_nip{i}', .0018, .012, Vector(b) - (Vector(b) - Vector(a)).normalized() * .002, M_chrome(), w, 6))
        sp[-1].rotation_euler = Vector((0, 0, 1)).rotation_difference(Vector(a) - Vector(b)).to_euler()
    bpy.context.view_layer.update()
    join(f'{name}_spokes', sp, w)
    T(f'{name}_valve', (0, R_bead - rim_depth + .002, 0), (0, R_bead - rim_depth - .02, 0), .0028, M_chrome(), w, 8)
    if disc:
        rot = node(f'{name}_rotor', w, (-hub_w * .45, 0, 0))
        ring_x(f'{name}_rot_ring', [(.064, -.0009), (.08, -.0009), (.08, .0009), (.064, .0009)], M_steel(), rot)
        for k in range(6):
            a = 2 * PI * k / 6
            T(f'{name}_rot_arm{k}', (0, .021 * math.cos(a), .021 * math.sin(a)), (0, .066 * math.cos(a + .35), .066 * math.sin(a + .35)), .004, M_steel(), rot, 6)
        for k in range(24):
            a = 2 * PI * k / 24
            cyl(f'{name}_rot_h{k}', .0028, .003, (-.0015, .072 * math.cos(a), .072 * math.sin(a)), mat('BK2_Hole', 0x050505, 0, .9), rot, 8, rot=(0, PI / 2, 0))
    return w

# ------------------------------------------------------------ parts
def saddle(name, parent, p, ang, m=None):
    g = node(name, parent, p, (ang, 0, 0))
    out = []
    for k in range(21):
        t = k / 20; y = -.13 + .27 * t
        w = .07 * (1 - t) ** .5 * (1 - .65 * t) + .012
        out.append((y, w))
    pts = [(w, y) for y, w in out] + [(-w, y) for y, w in reversed(out)]
    sh = extrude_shape(f'{name}_shell', [(x, y) for x, y in pts], .012, m or M_saddle(), g)
    sh.rotation_euler = (PI / 2, 0, 0); sh.location = (0, 0, .02)
    bevel(sh, .005, 3, 50); shade(sh, True, 60); uv_box(sh, .15)
    for sx in (-1, 1):
        pts_r = [Vector((sx * .022, .11, .012)), Vector((sx * .03, .05, -.012)), Vector((sx * .032, -.05, -.012)), Vector((sx * .045, -.11, .012))]
        tube(f'{name}_rail{sx}', bezier_pts(pts_r, 10), .0035, M_chrome(), g, 8)
    return g

def drop_bar(name, parent, p, width=.42, m=None):
    g = node(name, parent, p)
    hw = width / 2
    pts = [Vector((-hw + .03, 0, 0)), Vector((hw - .03, 0, 0))]
    tube(f'{name}_top', [Vector((x, 0, 0)) for x in [(-hw + .02) + (width - .04) * i / 12 for i in range(13)]], .0125, m or M_tape(), g, 14)
    cyl(f'{name}_clamp', .0159, .05, (-.025, 0, 0), M_black_alu(), g, 18, rot=(0, PI / 2, 0))
    hoods = []
    for sx in (-1, 1):
        ctl = [Vector((sx * (hw - .02), 0, 0)), Vector((sx * hw, .09, 0)), Vector((sx * hw, .1, -.08)), Vector((sx * hw, .04, -.125))]
        p1 = bezier_pts(ctl, 18)
        p2 = bezier_pts([Vector((sx * hw, .04, -.125)), Vector((sx * hw, .0, -.13)), Vector((sx * hw, -.04, -.125)), Vector((sx * hw, -.07, -.11))], 8)
        tube(f'{name}_drop{sx}', p1 + p2[1:], .0125, m or M_tape(), g, 14)
        cyl(f'{name}_plug{sx}', .012, .006, tuple(p2[-1]), M_plastic(), g, 14, rot=(PI / 2 + .5, 0, 0))
        hd = node(f'{name}_hood{sx}', g, (sx * hw, .095, -.01), (-.35, 0, 0))
        rbox(f'{name}_hb{sx}', (.03, .075, .04), (0, .02, .012), M_rubber_s(), hd, .012)
        sphere(f'{name}_hk{sx}', .016, (0, .058, .028), M_rubber_s(), hd, 12, 8, scale=(1, 1.1, 1.2))
        lv = node(f'{name}_lever{sx}', hd, (0, .06, -.005))
        rbox(f'{name}_lv{sx}', (.012, .018, .1), (0, .006, -.05), M_black_alu(), lv, .004, rot=(-.15, 0, 0))
        rbox(f'{name}_lv2{sx}', (.008, .012, .075), (sx * -.006, -.004, -.04), M_plastic(), lv, .003, rot=(-.12, 0, 0))
        hoods.append(hd)
    return g

def belt(circles, n_arc=48):
    """closed chain line round circles [((y, z), r, dir)], dir +1 = counter-clockwise wrap, -1 = clockwise.
    Tangent segments are found numerically so any mix of wrap directions works."""
    def tang(a, ra, da, b, rb, db):
        best = None
        for k in range(3600):
            t = 2 * PI * k / 3600
            pa = (a[0] + ra * math.cos(t), a[1] + ra * math.sin(t))
            ta = (-math.sin(t) * da, math.cos(t) * da)
            v = (b[0] - pa[0], b[1] - pa[1])
            along = v[0] * ta[0] + v[1] * ta[1]
            if along <= 0: continue
            side = ta[0] * v[1] - ta[1] * v[0]          # + : b lies to the left of travel
            err = abs(side - db * rb)
            if best is None or err < best[0]: best = (err, t, pa, (pa[0] + ta[0] * along, pa[1] + ta[1] * along))
        return best[1], best[2], best[3]
    N = len(circles); seg = []
    for i in range(N):
        (a, ra, da), (b, rb, db) = circles[i], circles[(i + 1) % N]
        seg.append(tang(a, ra, da, b, rb, db))
    P = []
    for i in range(N):
        c, r, d = circles[i]
        pb = seg[i - 1][2]; t_in = math.atan2(pb[1] - c[1], pb[0] - c[0]); t_out = seg[i][0]
        sweep = (t_out - t_in) % (2 * PI) if d > 0 else -((t_in - t_out) % (2 * PI))
        m = max(2, int(abs(sweep) / (2 * PI) * n_arc))
        for k in range(m + 1):
            t = t_in + sweep * k / m; P.append((c[0] + r * math.cos(t), c[1] + r * math.sin(t)))
    return P

def plate_yz(name, pts, thick, m, parent, loc=(0, 0, 0), rot=(0, 0, 0), bev=0.0):
    """2D outline (u, v) laid in the y-z plane (u along y, v along z), thickness along x"""
    bm = bmesh.new()
    vs = [bm.verts.new((-thick / 2, u, v)) for u, v in pts]
    f = bm.faces.new(vs); bmesh.ops.recalc_face_normals(bm, faces=[f])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    nv = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=Vector((thick, 0, 0)), verts=nv)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    from kit import from_bm
    o = from_bm(name, bm, m, parent); o.location = loc; o.rotation_euler = rot
    if bev: bevel(o, bev, 2, 50)
    shade(o, True, 40); uv_box(o, .05)
    return o

def eight_pts(p, rp, w, n=10):
    """figure-of-eight chain plate outline, pin centres at +-p/2"""
    be = math.asin(w / rp); al = PI - be
    R = [(p / 2 + rp * math.cos(-al + 2 * al * i / n), rp * math.sin(-al + 2 * al * i / n)) for i in range(n + 1)]
    x1 = p / 2 - rp * math.cos(be)
    top = [(x1 - 2 * x1 * i / 4, w - .00035 * math.sin(PI * i / 4)) for i in range(1, 4)]
    Lf = [(-x, y) for x, y in R]
    bot = [(-x1 + 2 * x1 * i / 4, -w + .00035 * math.sin(PI * i / 4)) for i in range(1, 4)]
    return R + top + Lf + bot

_CH = {}
def _chain_protos(pitch):
    if pitch in _CH: return _CH[pitch]
    tmp = node('_chproto', None)
    inner = plate_yz('_ch_in', eight_pts(pitch, .0040, .0029), .0008, M_chain(), tmp)
    outer = plate_yz('_ch_out', eight_pts(pitch, .0044, .0031), .0008, mat('BK2_ChainOut', 0xaeb0b4, 1, .3), tmp)
    roller = cyl('_ch_roll', .0039, .0024, (-.0012, 0, 0), M_chain(), tmp, 12, rot=(0, PI / 2, 0))
    pin = cyl('_ch_pin', .0017, .0064, (-.0032, 0, 0), M_steel(), tmp, 10, rot=(0, PI / 2, 0))
    _CH[pitch] = (inner.data, outer.data, roller.data, pin.data)
    bpy.data.batch_remove([inner, outer, roller, pin, tmp])
    return _CH[pitch]

def chain(name, parent, P, x=.044, pitch=.0127):
    """real chain: alternating figure-of-eight inner and outer plates, rollers and pins, resampled at the pitch"""
    pts = [Vector((0, a, b)) for a, b in P] + [Vector((0, P[0][0], P[0][1]))]
    L = [0]
    for i in range(1, len(pts)): L.append(L[-1] + (pts[i] - pts[i - 1]).length)
    nlink = int(L[-1] / pitch) // 2 * 2; s = L[-1] / nlink
    def at(t):
        for i in range(1, len(L)):
            if L[i] >= t:
                u = (t - L[i - 1]) / max(1e-9, L[i] - L[i - 1]); return pts[i - 1].lerp(pts[i], u)
        return pts[-1]
    ime, ome, rme, pme = _chain_protos(round(s, 5))
    obs = []
    for k in range(nlink):
        a = at(k * s); b = at((k + 1) * s); mid = (a + b) / 2; d = b - a
        ang = math.atan2(d.z, d.y)
        me, off = (ime, .0016) if k % 2 == 0 else (ome, .0027)
        for side in (-1, 1):
            o = bpy.data.objects.new(f'{name}_pl{k}{side}', me); link(o, parent)
            o.location = (x + side * off, mid.y, mid.z); o.rotation_euler = (ang, 0, 0); obs.append(o)
        o = bpy.data.objects.new(f'{name}_rl{k}', rme); link(o, parent); o.location = (x - .0012, a.y, a.z); o.rotation_euler = (0, PI / 2, 0); obs.append(o)
        o = bpy.data.objects.new(f'{name}_pn{k}', pme); link(o, parent); o.location = (x - .0032, a.y, a.z); o.rotation_euler = (0, PI / 2, 0); obs.append(o)
    return obs

def spider_pts(arms=4, r0=.021, r1=.058, a0=PI / 4, n=160, sharp=8):
    """star outline: arms reach r1 at a0 + k * 2pi / arms"""
    out = []
    for i in range(n):
        t = 2 * PI * i / n
        r = r0 + (r1 - r0) * max(0.0, math.cos(arms * (t - a0))) ** sharp
        out.append((r * math.cos(t), r * math.sin(t)))
    return out

def arm_pts(L=.1725, w0=.017, w1=.011, n=12):
    """crank arm outline (u = width, v = length): round boss at the axle (0, 0), smaller boss at the pedal (0, -L)"""
    top = [(w0 * math.cos(PI * i / n), w0 * math.sin(PI * i / n)) for i in range(n + 1)]
    bot = [(w1 * math.cos(PI + PI * i / n), -L + w1 * math.sin(PI + PI * i / n)) for i in range(n + 1)]
    return top + bot

def gumwall_tex():
    fn = 'bk2_gumwall_col.jpg'
    from kit import TEX
    import os
    if not os.path.exists(os.path.join(TEX, fn)):
        import numpy as np
        from PIL import Image
        n = 512; rng = np.random.default_rng(9)
        v = np.mgrid[0:n, 0:n][0] / n
        tread = ((v < .2) | (v > .8)).astype(float)
        tread = pbrgen.blur(tread, 1.5)
        tan = np.array([.46, .33, .2]); blk = np.array([.03, .03, .032])
        fb = pbrgen.fbm(n, rng, 20, 4)
        col = blk[None, None] * tread[..., None] + tan[None, None] * (1 - tread[..., None]) * (.85 + .3 * fb[..., None])
        bead = np.exp(-((v - .5) / .05) ** 2); col *= (1 - .55 * bead[..., None])
        Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(os.path.join(TEX, fn), quality=92)
        rg = .75 - .2 * (1 - tread) + .05 * fb
        Image.fromarray((np.stack([np.clip(rg, 0, 1)] * 3, -1) * 255).astype(np.uint8)).save(os.path.join(TEX, 'bk2_gumwall_rgh.jpg'), quality=92)
    M_rubber()   # make sure the tread normal exists
    return mat('BK2_Gumwall', 0xffffff, 0, .7, tex=fn, rtex='bk2_gumwall_rgh.jpg', ntex='bk2_rubber_tread_nrm.jpg', nstr=1.4)

# ------------------------------------------------------------ road bike
G = dict(R_bead=.311, tyre=.014, wb=.973, cs=.41, bbd=.072, stack=.555, reach=.378, sta=73, hta=73, ht=.133, st=.54, rake=.045)

def road_bike(name, parent, col=0xd8d8d4, accent=0x1a1a1a, seed=1):
    rr = random.Random(seed)
    b = node(name, parent)
    R = G['R_bead'] + .004 + G['tyre'] * 1.7
    bb = Vector((0, 0, R - G['bbd']))
    ra = Vector((0, -math.sqrt(G['cs'] ** 2 - G['bbd'] ** 2), R))
    fa = Vector((0, ra.y + G['wb'], R))
    s, c = math.sin(math.radians(G['sta'])), math.cos(math.radians(G['sta']))
    st_top = bb + Vector((0, -G['st'] * c, G['st'] * s))
    ht_top = bb + Vector((0, G['reach'], G['stack']))
    h_s, h_c = math.sin(math.radians(G['hta'])), math.cos(math.radians(G['hta']))
    ht_bot = ht_top + Vector((0, G['ht'] * h_c, -G['ht'] * h_s))
    fm = M_frame(col); am = M_frame(accent, f'BK2_Acc{accent:06x}')
    fr = []
    fr.append(T(f'{name}_ht', ht_bot + Vector((0, h_c * .01, -h_s * .01)), ht_top + Vector((0, -h_c * .012, h_s * .012)), .0205, fm, b, 20))
    fr.append(T(f'{name}_tt', st_top + Vector((0, .012, -.02)), ht_top + Vector((0, .006, -.025)), .0165, fm, b, 20))
    fr.append(T(f'{name}_dt', bb + Vector((0, .02, .01)), ht_bot + Vector((0, -.004, .012)), .022, fm, b, 20))
    fr.append(T(f'{name}_st', bb, st_top, .0155, fm, b, 20))
    fr.append(cyl(f'{name}_bbs', .022, .086, (-.043, bb.y, bb.z), fm, b, 24, rot=(0, PI / 2, 0)))
    for sx in (-1, 1):
        drop = ra + Vector((sx * .066, 0, 0))
        fr.append(taper(f'{name}_cs{sx}', bb + Vector((sx * .03, -.03, -.004)), drop + Vector((0, .012, .003)), .0118, .0072, fm, b, 20))
        fr.append(taper(f'{name}_ss{sx}', st_top + Vector((sx * .012, -.002, -.04)), drop + Vector((0, .01, .014)), .0092, .0062, fm, b, 18))
        bl = sphere(f'{name}_dblend{sx}', .012, tuple(drop + Vector((0, .012, .009))), fm, b, 24, 14, scale=(.62, 1.0, 1.15)); fr.append(bl)
        fr.append(cyl(f'{name}_axle{sx}', .0085 if sx < 0 else .0075, .01, (sx * .072 - .005, drop.y, drop.z), M_black_alu(), b, 20, rot=(0, PI / 2, 0)))
        dpts = [(.016 * math.cos(t), .016 * math.sin(t)) for t in [PI * .1 + PI * 1.5 * i / 14 for i in range(15)]] + [(.03, .02), (.035, .03), (.01, .028)]
        fr.append(plate_yz(f'{name}_dr{sx}', dpts, .006, fm, b, tuple(drop + Vector((sx * .002, 0, 0))), bev=.0012))
    # fork: crown + curved blades
    fork_top = ht_bot
    axis = (ht_top - ht_bot).normalized()
    fr.append(rbox(f'{name}_crown', (.075, .04, .03), tuple(fork_top + Vector((0, .004, -.012))), fm, b, .008, rot=(math.radians(90 - G['hta']), 0, 0)))
    for sx in (-1, 1):
        a = fork_top + Vector((sx * .032, .004, -.02)); e = fa + Vector((sx * .052, 0, 0))
        ctrl = [a, a + (e - a) * .35 + Vector((0, -.008, 0)), a + (e - a) * .7 + Vector((0, .006, 0)), e]
        o = tube(f'{name}_blade{sx}', bezier_pts(ctrl, 14), .0115, fm, b, 14); uv_box(o, .2); fr.append(o)
        fpts = [(.013 * math.cos(t), .013 * math.sin(t)) for t in [-PI * .2 + PI * 1.4 * i / 12 for i in range(13)]] + [(-.012, .03), (-.004, .034)]
        fr.append(plate_yz(f'{name}_fd{sx}', fpts, .006, fm, b, tuple(e), bev=.0012))
    # headset spacers + stem + steerer cap
    parts = []
    stem_base = ht_top + axis * .006
    for k in range(3): parts.append(cyl(f'{name}_spc{k}', .0175, .01, tuple(stem_base + axis * (k * .0102)), M_black_alu(), b, 24, rot=(math.radians(90 - G['hta']) * -1 + 0, 0, 0)))
    for p_ in parts: p_.rotation_euler = Vector((0, 0, 1)).rotation_difference(axis).to_euler()
    clamp = stem_base + axis * .055
    stem_end = clamp + Vector((0, .1, .012))
    parts.append(T(f'{name}_stem', clamp, stem_end, .016, M_black_alu(), b, 16))
    parts.append(cyl(f'{name}_stc', .019, .045, tuple(clamp - axis * .022), M_black_alu(), b, 20))
    parts[-1].rotation_euler = Vector((0, 0, 1)).rotation_difference(axis).to_euler()
    bar = drop_bar(f'{name}_bar', b, tuple(stem_end))
    # seatpost + saddle
    sp_top = st_top + Vector((0, -c, s)) * .17
    parts.append(T(f'{name}_post', st_top - Vector((0, -c, s)) * .02, sp_top, .0136, M_black_alu(), b, 16))
    parts.append(rbox(f'{name}_seatclamp', (.034, .02, .012), tuple(st_top), M_black_alu(), b, .003, rot=(math.radians(90 - G['sta']) * -1, 0, 0)))
    saddle(f'{name}_saddle', b, tuple(sp_top + Vector((0, 0, .015))), 0)
    # drivetrain
    dr = []
    dr.append(sprocket_x(f'{name}_cr50', 50, .004, mat('BK2_RingAlu', 0x6c6e72, .9, .32), b, hole=.078, x=.046)); dr[-1].location = (.046, bb.y, bb.z)
    dr.append(sprocket_x(f'{name}_cr34', 34, .004, mat('BK2_RingAlu', 0x6c6e72, .9, .32), b, hole=.052, x=.040)); dr[-1].location = (.040, bb.y, bb.z)
    dr.append(plate_yz(f'{name}_spider', spider_pts(4, .026, .06, PI / 4, 200, 2.2), .007, mat('BK2_CrankBlack', 0x0f0f11, .55, .3, coat=.15), b, (.052, bb.y, bb.z), bev=.0015))
    for k in range(4):
        a = PI / 4 + k * PI / 2
        dr.append(cyl(f'{name}_crb{k}', .0045, .012, (.04, bb.y + .057 * math.cos(a), bb.z + .057 * math.sin(a)), M_steel(), b, 12, rot=(0, PI / 2, 0)))
    crank_a = math.radians(35)
    for sx, ang in ((1, crank_a), (-1, crank_a + PI)):
        arm = node(f'{name}_arm{sx}', b, (sx * .062, bb.y, bb.z), (ang, 0, 0))
        dr += crank_arm(f'{name}_ca{sx}', arm, sx)
        pd = node(f'{name}_pedal{sx}', arm, (sx * .016, 0, -.1725), (-ang, 0, 0))
        dr += pedal(f'{name}_pd{sx}', pd, sx)
    dr.append(cyl(f'{name}_bbx', .012, .14, (-.07, bb.y, bb.z), M_steel(), b, 12, rot=(0, PI / 2, 0)))
    for sx in (-1, 1): dr.append(cyl(f'{name}_bbcup{sx}', .021, .012, (sx * .049 - .006, bb.y, bb.z), M_black_alu(), b, 24, rot=(0, PI / 2, 0)))
    # cassette on the rear hub
    cogs = [11, 12, 13, 14, 15, 17, 19, 21, 24, 27, 30]
    for k, t in enumerate(cogs):
        o = sprocket_x(f'{name}_cog{k}', t, .0018, M_steel(), b, hole=.017, x=.0, h=.0036, bev=.0003)
        o.location = (.058 - k * .0039, ra.y, ra.z)
        dr.append(o)
    dr.append(cyl(f'{name}_lockring', .0155, .004, (.0605, ra.y, ra.z), M_steel(), b, 24, rot=(0, PI / 2, 0)))
    r17 = .0127 / (2 * math.sin(PI / 17)); r50 = .0127 / (2 * math.sin(PI / 50))
    ju = (ra.y + .006, ra.z - .052); jl = (ra.y + .018, ra.z - .112)
    P = belt([((bb.y, bb.z), r50, 1), ((ra.y, ra.z), r17, 1), (ju, .0165, -1), (jl, .0165, 1)], 64)
    dr += chain(f'{name}_ch', b, P, x=.044)
    dr += rear_derailleur(f'{name}_rd', b, ra, ju, jl)
    for k, (jy, jz) in enumerate((ju, jl)):
        dr.append(sprocket_x(f'{name}_jk{k}', 8, .004, M_plastic(), b, x=.044, h=.0035, bev=.0004))
        dr[-1].location = (.044, jy, jz)
    st_dir = (st_top - bb).normalized()
    dr += front_derailleur(f'{name}_fd', b, bb, st_dir)
    # disc calipers
    for wa, yy in ((ra, -1), (fa, 1)):
        dr.append(rbox(f'{name}_cal{yy}', (.025, .05, .03), (-.045, wa.y - .02 * yy, wa.z + .072), M_black_alu(), b, .006, rot=(.6 * yy, 0, 0)))
    # bottle cage + bottle
    dt_dir = (ht_bot - bb).normalized()
    bpos = bb + dt_dir * .23 + Vector((0, -dt_dir.z, dt_dir.y)) * .045
    bo = cyl(f'{name}_bottle', .036, .2, tuple(bpos - dt_dir * .1), M_frame(0x2a6ad8, 'BK2_Bottle'), b, 20)
    bo.rotation_euler = Vector((0, 0, 1)).rotation_difference(dt_dir).to_euler()
    # brake hoses / cables
    for sx in (-1, 1):
        h0 = Vector(stem_end) + Vector((sx * .2, .07, -.02)); h1 = ht_top + Vector((sx * .03, .08, -.02)); h2 = ht_bot + Vector((sx * .025, -.03, .02))
        dr.append(tube(f'{name}_hose{sx}', bezier_pts([h0, h0 + Vector((0, .1, -.12)), h1 + Vector((0, .12, 0)), h2], 16), .0025, M_plastic(), b, 6))
    # logo decals: small text planes on both sides of the down tube
    from a_set_platform_board import sign as _sign
    mid = bb + (ht_bot - bb) * .55
    for sx in (-1, 1):
        lg = _sign(f'{name}_logo{sx}', ['KURO'], .2, .028, (0, 0, 0), (255, 255, 255), (20, 20, 20) if col in (0xf0f0f0, 0xe8e4dc, 0xd8d8d4) else (245, 245, 245), b, fs=90, emit=0, res=(400, 56))
        lg.location = mid + Vector((sx * .0228, 0, 0))
        ang = math.atan2(dt_dir.z, dt_dir.y)
        lg.rotation_euler = (ang, 0, -sx * PI / 2)
    bpy.context.view_layer.update()
    wr = wheel(f'{name}_wr', b, tuple(ra), G['R_bead'], G['tyre'], 24, True, tyre_m=gumwall_tex())
    wf = wheel(f'{name}_wf', b, tuple(fa), G['R_bead'], G['tyre'], 24, True, tyre_m=gumwall_tex())
    bpy.context.view_layer.update()
    join(f'{name}_frame', fr, b)
    join(f'{name}_parts', parts + dr, b)
    return b, wf, wr

# ------------------------------------------------------------ city bike
def city_bike(name, parent, col=0x2a6a5a, seed=2, basket=True):
    b = node(name, parent)
    Rb = .311; tyre = .019
    R = Rb + .004 + tyre * 1.7
    bb = Vector((0, 0, R - .065)); ra = Vector((0, -.45, R)); fa = Vector((0, .62, R))
    st_top = bb + Vector((0, -.17, .52)); ht_top = bb + Vector((0, .42, .62)); ht_bot = ht_top + Vector((0, .05, -.16))
    fm = M_frame(col)
    fr = []
    fr.append(T(f'{name}_ht', ht_bot, ht_top, .021, fm, b, 20))
    # step-through curved down tube
    ctl = [ht_top + Vector((0, -.01, -.05)), ht_top + Vector((0, -.25, -.25)), bb + Vector((0, .1, .02)), bb + Vector((0, -.03, .02))]
    o = tube(f'{name}_dt', bezier_pts(ctl, 20), .022, fm, b, 18); uv_box(o, .2); fr.append(o)
    fr.append(T(f'{name}_st', bb, st_top, .017, fm, b, 18))
    fr.append(cyl(f'{name}_bbs', .022, .08, (-.04, bb.y, bb.z), fm, b, 24, rot=(0, PI / 2, 0)))
    for sx in (-1, 1):
        drop = ra + Vector((sx * .066, 0, 0))
        fr.append(T(f'{name}_cs{sx}', bb + Vector((sx * .03, -.03, 0)), drop, .011, fm, b, 14))
        fr.append(T(f'{name}_ss{sx}', st_top + Vector((sx * .012, 0, -.05)), drop + Vector((0, .01, .01)), .009, fm, b, 14))
        e = fa + Vector((sx * .05, 0, 0)); a = ht_bot + Vector((sx * .03, 0, -.02))
        o = tube(f'{name}_blade{sx}', bezier_pts([a, a + (e - a) * .4, a + (e - a) * .75 + Vector((0, .02, 0)), e], 12), .012, fm, b, 14); uv_box(o, .2); fr.append(o)
    parts = []
    axis = (ht_top - ht_bot).normalized()
    stem_top = ht_top + axis * .12
    parts.append(T(f'{name}_stem', ht_top, stem_top, .013, M_chrome(), b, 14))
    # upright bar swept back
    hb = []
    for sx in (-1, 1):
        ctl = [stem_top + Vector((0, 0, 0)), stem_top + Vector((sx * .15, .02, .01)), stem_top + Vector((sx * .26, -.08, .03)), stem_top + Vector((sx * .29, -.17, .02))]
        parts.append(tube(f'{name}_bar{sx}', bezier_pts(ctl, 14), .011, M_chrome(), b, 12))
        g = stem_top + Vector((sx * .29, -.17, .02))
        parts.append(T(f'{name}_grip{sx}', g + Vector((0, .065, 0)), g - Vector((0, .055, 0)), .016, M_rubber_s(), b, 14))
        parts.append(rbox(f'{name}_blv{sx}', (.02, .1, .012), tuple(g + Vector((0, .1, -.015))), M_alu(), b, .004))
    parts.append(cyl(f'{name}_bell', .026, .015, tuple(stem_top + Vector((.1, .03, .012))), M_chrome(), b, 18))
    # comfort saddle with springs
    sp_top = st_top + Vector((0, -.06, .19))
    parts.append(T(f'{name}_post', st_top, sp_top, .0136, M_chrome(), b, 14))
    for sx in (-1, 1):
        for k in range(6): parts.append(T(f'{name}_spr{sx}{k}', sp_top + Vector((sx * .04, -.06, .005 + k * .007)), sp_top + Vector((sx * .04 + .004, -.06, .009 + k * .007)), .009, M_chrome(), b, 10))
    sd = saddle(f'{name}_saddle', b, tuple(sp_top + Vector((0, 0, .055))), 0, M_saddle())
    sd.scale = (1.55, 1.0, 1.4)
    # drivetrain: single ring, chain guard
    parts.append(gear_x(f'{name}_cr', 38, .0745, .079, .004, M_steel(), b, hole=.05, x=.045)); parts[-1].location = (.045, bb.y, bb.z)
    crank_a = math.radians(120)
    for sx, ang in ((1, crank_a), (-1, crank_a + PI)):
        arm = node(f'{name}_arm{sx}', b, (sx * .062, bb.y, bb.z), (ang, 0, 0))
        parts.append(rbox(f'{name}_armb{sx}', (.012, .024, .18), (0, 0, -.08), M_alu(), arm, .005))
        pd = node(f'{name}_pedal{sx}', arm, (sx * .012, 0, -.165), (-ang, 0, 0))
        parts.append(rbox(f'{name}_pb{sx}', (.09, .065, .022), (sx * .055, 0, 0), M_rubber_s(), pd, .006))
    r16 = .0127 / (2 * math.sin(PI / 16)); r38 = .0127 / (2 * math.sin(PI / 38))
    parts.append(gear_x(f'{name}_cog', 16, r16 - .003, r16 + .0015, .003, M_steel(), b, hole=.015, x=.046))
    parts[-1].location = (.046, ra.y, ra.z)
    P = belt([((bb.y, bb.z), r38, 1), ((ra.y, ra.z), r16, 1)], 56)
    parts += chain(f'{name}_ch', b, P, x=.046)
    gd = extrude_shape(f'{name}_guard', [(-.11, .0), (.1, .03), (.12, .07), (-.05, .1), (-.55, .055), (-.56, .02)], .004, M_frame(0x1a1a1a, 'BK2_Guard'), b)
    gd.rotation_euler = (0, 0, PI / 2); gd.location = (.064, bb.y + .02, bb.z - .02); parts.append(gd)
    # fenders: partial torus arcs over each wheel
    for wc, a0, a1 in ((fa, -.35, PI * .95), (ra, PI * .05, PI * 1.25)):
        n = 40; pts = []
        bm = bmesh.new()
        rows = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n; row = []
            for j in range(7):
                u = -1 + 2 * j / 6; x = u * .028; rad = R + .025 - .01 * u * u
                row.append(bm.verts.new((x, wc.y + rad * math.cos(a), wc.z + rad * math.sin(a))))
            rows.append(row)
        for i in range(n):
            for j in range(6): bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
        from kit import from_bm, solidify
        f = from_bm(f'{name}_fender{a0:.1f}', bm, fm, b); solidify(f, .0015); shade(f, True, 50); uv_box(f, .2)
        parts.append(f)
        for sx in (-1, 1): parts.append(T(f'{name}_fstay{a0:.1f}{sx}', wc + Vector((sx * .05, 0, 0)), wc + Vector((sx * .03, (R + .02) * math.cos(a0 + .3), (R + .02) * math.sin(a0 + .3))), .0025, M_chrome(), b, 6))
    # rear rack
    for sx in (-1, 1):
        parts.append(T(f'{name}_rk_s{sx}', ra + Vector((sx * .07, 0, 0)), ra + Vector((sx * .07, .02, R + .04)), .005, M_chrome(), b, 8))
        parts.append(T(f'{name}_rk_t{sx}', ra + Vector((sx * .07, -.16, R + .04)), ra + Vector((sx * .07, .2, R + .04)), .005, M_chrome(), b, 8))
        parts.append(T(f'{name}_rk_b{sx}', ra + Vector((sx * .07, .2, R + .04)), st_top + Vector((sx * .02, 0, -.06)), .004, M_chrome(), b, 8))
    for k in range(5): parts.append(T(f'{name}_rk_x{k}', ra + Vector((-.07, -.15 + k * .085, R + .04)), ra + Vector((.07, -.15 + k * .085, R + .04)), .004, M_chrome(), b, 8))
    # basket (wire grid)
    if basket:
        bc = fa + Vector((0, .05, R + .16))
        W, D, H = .34, .26, .22
        for k in range(9):
            x = -W / 2 + W * k / 8
            parts.append(T(f'{name}_bk_v{k}', bc + Vector((x, -D / 2, 0)), bc + Vector((x, -D / 2, H)), .002, M_chrome(), b, 5))
            parts.append(T(f'{name}_bk_w{k}', bc + Vector((x, D / 2, 0)), bc + Vector((x, D / 2, H)), .002, M_chrome(), b, 5))
        for k in range(7):
            y = -D / 2 + D * k / 6
            for sx in (-1, 1): parts.append(T(f'{name}_bk_s{k}{sx}', bc + Vector((sx * W / 2, y, 0)), bc + Vector((sx * W / 2, y, H)), .002, M_chrome(), b, 5))
        for z in (0, H * .5, H):
            for (p0, p1) in (((-W / 2, -D / 2), (W / 2, -D / 2)), ((W / 2, -D / 2), (W / 2, D / 2)), ((W / 2, D / 2), (-W / 2, D / 2)), ((-W / 2, D / 2), (-W / 2, -D / 2))):
                parts.append(T(f'{name}_bk_r{z:.2f}{p0}', bc + Vector((p0[0], p0[1], z)), bc + Vector((p1[0], p1[1], z)), .0028, M_chrome(), b, 6))
        parts.append(box(f'{name}_bk_floor', (W, D, .004), tuple(bc + Vector((0, 0, .002))), M_chrome(), b))
        for sx in (-1, 1): parts.append(T(f'{name}_bk_st{sx}', bc + Vector((sx * .08, -D / 2, 0)), fa + Vector((sx * .05, 0, 0)), .003, M_chrome(), b, 6))
    # kickstand + dynamo light
    parts.append(T(f'{name}_kick', ra + Vector((-.05, .16, -.08)), Vector((-.12, ra.y + .2, .0)), .008, M_alu(), b, 10))
    lt = node(f'{name}_light', b, tuple(ht_bot + Vector((0, .07, .01))))
    parts.append(cyl(f'{name}_lt_b', .026, .05, (0, -.01, 0), M_plastic(), lt, 18, rot=(-PI / 2, 0, 0)))
    parts.append(cyl(f'{name}_lt_g', .022, .004, (0, .04, 0), mat('BK2_Lens', 0xfff4d8, 0, .1, emit=0xfff4d8, emit_s=.5), lt, 18, rot=(-PI / 2, 0, 0)))
    parts.append(rbox(f'{name}_refl', (.05, .006, .02), tuple(ra + Vector((0, -.16, R + .03))), mat('BK2_Refl', 0xd82a1a, 0, .2, emit=0x400000, emit_s=1), b, .003))
    bpy.context.view_layer.update()
    wr = wheel(f'{name}_wr', b, tuple(ra), Rb, tyre, 32, False, .02, M_alu(), .11)
    wf = wheel(f'{name}_wf', b, tuple(fa), Rb, tyre, 32, False, .02, M_alu(), .1)
    bpy.context.view_layer.update()
    join(f'{name}_frame', fr, b)
    join(f'{name}_parts', parts, b)
    return b, wf, wr

def kids_bike(name, parent, col=0xd82a6a, seed=3):
    b = node(name, parent)
    Rb = .152; tyre = .022; R = Rb + .004 + tyre * 1.7
    bb = Vector((0, 0, R - .03)); ra = Vector((0, -.3, R)); fa = Vector((0, .42, R))
    st_top = bb + Vector((0, -.1, .33)); ht_top = bb + Vector((0, .34, .42)); ht_bot = ht_top + Vector((0, .04, -.12))
    fm = M_frame(col)
    fr = [T(f'{name}_ht', ht_bot, ht_top, .018, fm, b, 18), T(f'{name}_tt', st_top + Vector((0, .01, -.02)), ht_top + Vector((0, 0, -.03)), .016, fm, b, 18),
          T(f'{name}_dt', bb, ht_bot, .018, fm, b, 18), T(f'{name}_st', bb, st_top, .015, fm, b, 18)]
    for sx in (-1, 1):
        fr.append(T(f'{name}_cs{sx}', bb + Vector((sx * .025, 0, 0)), ra + Vector((sx * .05, 0, 0)), .009, fm, b, 12))
        fr.append(T(f'{name}_ss{sx}', st_top + Vector((sx * .01, 0, -.03)), ra + Vector((sx * .05, 0, 0)), .008, fm, b, 12))
        fr.append(T(f'{name}_fb{sx}', ht_bot + Vector((sx * .025, 0, 0)), fa + Vector((sx * .045, 0, 0)), .01, fm, b, 12))
    parts = []
    stem_top = ht_top + Vector((0, -.02, .1))
    parts.append(T(f'{name}_stem', ht_top, stem_top, .012, M_chrome(), b, 12))
    parts.append(T(f'{name}_bar', stem_top + Vector((-.24, -.05, .02)), stem_top + Vector((.24, -.05, .02)), .011, M_chrome(), b, 12))
    for sx in (-1, 1): parts.append(T(f'{name}_grip{sx}', stem_top + Vector((sx * .24, -.05, .02)), stem_top + Vector((sx * .14, -.05, .02)), .016, mat('BK2_KidGrip', 0xf0f0f0, 0, .6), b, 12))
    sp_top = st_top + Vector((0, -.03, .12))
    parts.append(T(f'{name}_post', st_top, sp_top, .012, M_chrome(), b, 12))
    sd = saddle(f'{name}_saddle', b, tuple(sp_top + Vector((0, 0, .015))), 0, mat('BK2_KidSaddle', 0xf0f0f0, 0, .5)); sd.scale = (1.1, .8, 1)
    parts.append(gear_x(f'{name}_cr', 28, .054, .058, .004, M_steel(), b, hole=.03, x=.038)); parts[-1].location = (.038, bb.y, bb.z)
    gd = extrude_shape(f'{name}_guard', [(-.08, .0), (.08, .04), (-.05, .08), (-.33, .04), (-.34, .01)], .004, mat('BK2_KidGuard', 0xf0f0f0, 0, .5), b)
    gd.rotation_euler = (0, 0, PI / 2); gd.location = (.05, bb.y + .02, bb.z - .02); parts.append(gd)
    for sx, ang in ((1, 1.0), (-1, 1.0 + PI)):
        arm = node(f'{name}_arm{sx}', b, (sx * .055, bb.y, bb.z), (ang, 0, 0))
        parts.append(rbox(f'{name}_armb{sx}', (.01, .02, .12), (0, 0, -.05), M_chrome(), arm, .004))
        pd = node(f'{name}_pd{sx}', arm, (sx * .01, 0, -.105), (-ang, 0, 0))
        parts.append(rbox(f'{name}_pb{sx}', (.07, .05, .02), (sx * .04, 0, 0), M_rubber_s(), pd, .005))
    bpy.context.view_layer.update()
    wr = wheel(f'{name}_wr', b, tuple(ra), Rb, tyre, 20, False, .018, mat('BK2_KidRim', 0xf0f0f0, .2, .3), .1)
    wf = wheel(f'{name}_wf', b, tuple(fa), Rb, tyre, 20, False, .018, mat('BK2_KidRim', 0xf0f0f0, .2, .3), .09)
    bpy.context.view_layer.update()
    join(f'{name}_frame', fr, b)
    join(f'{name}_parts', parts, b)
    return b, wf, wr

def clone(src, name, parent, loc, rot=(0, 0, 0), frame_mat=None):
    """linked copy of a whole bike node tree; optionally a new frame material"""
    def cp(o, par):
        o2 = o.copy()
        if o.data is not None: o2.data = o.data
        o2.name = name + o.name[len(src.name):]
        link(o2, par); o2.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        if frame_mat is not None and o.name.endswith('_frame'):
            o2.data = o.data.copy(); o2.data.materials.clear(); o2.data.materials.append(frame_mat)
        for c in o.children: cp(c, o2)
        return o2
    n = cp(src, parent); n.location = loc; n.rotation_euler = rot
    return n
