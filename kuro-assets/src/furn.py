"""shared helpers for interior batches: walls with openings, windows, door leaves, curtains, chairs, tables.
All rooms are cutaways: floor + back wall (+y) + side walls, open front (-y) and no ceiling unless noted."""
import math, random
import bpy, bmesh
from mathutils import Vector
from kit import *
from a_office import screen_plane, M_screen, M_walnut
from a_buildings import T, M_glass, M_fw, M_fd, M_oak, M_steel, M_clear, M_dark_wood, M_conc

def wall(mb, axis, c, u0, u1, H, t, holes, mi, z0=0.0):
    """wall plane: axis 'x' = runs along x at y=c, axis 'y' = runs along y at x=c. holes: [(uc, w, zb, h)]"""
    P = (lambda u, z: (u, c, z)) if axis == 'x' else (lambda u, z: (c, u, z))
    S = (lambda lu, lz: (lu, t, lz)) if axis == 'x' else (lambda lu, lz: (t, lu, lz))
    cur = u0
    for (uc, w, zb, h) in sorted(holes):
        a, b = uc - w / 2, uc + w / 2
        if a > cur: mb.box(S(a - cur, H), P((cur + a) / 2, z0 + H / 2), mi)
        if zb > 0: mb.box(S(w, zb), P(uc, z0 + zb / 2), mi)
        top = zb + h
        if top < H: mb.box(S(w, H - top), P(uc, z0 + (top + H) / 2), mi)
        cur = b
    if cur < u1: mb.box(S(u1 - cur, H), P((cur + u1) / 2, z0 + H / 2), mi)

def window(mb, axis, c, uc, w, zb, h, mi_glass, mi_frame, t=.16, fr=.06, mull=True):
    P = (lambda u, z, d=0: (u, c + d, z)) if axis == 'x' else (lambda u, z, d=0: (c + d, u, z))
    S = (lambda lu, lz, d: (lu, d, lz)) if axis == 'x' else (lambda lu, lz, d: (d, lu, lz))
    mb.box(S(w, h, .02), P(uc, zb + h / 2), mi_glass)
    for z in (zb + fr / 2, zb + h - fr / 2): mb.box(S(w, fr, t + .02), P(uc, z), mi_frame)
    for u in (uc - w / 2 + fr / 2, uc + w / 2 - fr / 2): mb.box(S(fr, h, t + .02), P(u, zb + h / 2), mi_frame)
    if mull: mb.box(S(fr * .7, h, .06), P(uc, zb + h / 2), mi_frame)
    mb.box(S(w + .1, .04, t + .12), P(uc, zb - .02, 0), mi_frame)   # sill

def door_leaf(rt, name, axis, c, uc, w, h, m, side=-1, knob=None, swing=1, clip_name='open', ang=95, t=.045, panels=True):
    """door leaf hinged at uc + side*w/2. axis as wall(). returns the pivot empty; clip `clip_name` opens it."""
    pv = bpy.data.objects.new(name, None); link(pv, rt)
    hu = uc + side * w / 2
    pv.location = (hu, c, 0) if axis == 'x' else (c, hu, 0)
    if axis == 'y': pv.rotation_euler = (0, 0, math.pi / 2)
    d = -side
    box(name + '_leaf', (w - .01, t, h - .01), (d * w / 2, 0, h / 2), m, pv, bev=.004)
    if panels:
        for s in (-1, 1):
            for (zc, hh) in ((h * .28, h * .34), (h * .72, h * .38)):
                box(f'{name}_pn{s}{zc:.2f}', (w - .22, .012, hh), (d * w / 2, s * (t / 2 + .003), zc), m, pv, bev=.012, seg=2)
    kn = knob or M_steel()
    for s in (-1, 1):
        sphere(f'{name}_knob{s}', .028, (d * (w - .08), s * (t / 2 + .03), h * .48), kn, pv, 24, 12)
    clip(pv, clip_name, 'rotation_euler', [(0, tuple(pv.rotation_euler)), (1.4, (0, 0, pv.rotation_euler.z + swing * d * math.radians(ang)))])
    return pv

def door_frame(mb, axis, c, uc, w, h, mi, t=.2, fr=.07):
    P = (lambda u, z: (u, c, z)) if axis == 'x' else (lambda u, z: (c, u, z))
    S = (lambda lu, lz: (lu, t, lz)) if axis == 'x' else (lambda lu, lz: (t, lu, lz))
    for u in (uc - w / 2 - fr / 2, uc + w / 2 + fr / 2): mb.box(S(fr, h + fr), P(u, (h + fr) / 2), mi)
    mb.box(S(w + 2 * fr, fr), P(uc, h + fr / 2), mi)

def curtain(name, W, H, m, parent, loc, folds=None, depth=.05, rot=0.0, seed=0):
    """pleated curtain hanging from z=H (top) down to 0, spanning x 0..W, facing -y."""
    folds = folds or max(3, int(W / .14))
    bm = bmesh.new()
    nx, nz = folds * 6, 12
    vs = [[bm.verts.new((i / nx * W, depth * math.sin(i / nx * folds * 2 * math.pi) * (1 + .15 * (j / nz)), j / nz * H)) for i in range(nx + 1)] for j in range(nz + 1)]
    for j in range(nz):
        for i in range(nx): bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]])
    ob = from_bm(name, bm, m, parent); ob.location = loc; ob.rotation_euler = (0, 0, rot)
    shade(ob, True, 80); uv_box(ob, .8)
    return ob

def chair(mb, x, y, rz, mi_seat, mi_leg, h=.46, w=.44, back=.42, style='modern'):
    """one chair into a MB; front of chair faces local -y, rotated rz about z."""
    ca, sa = math.cos(rz), math.sin(rz)
    P = lambda dx, dy, z: (x + dx * ca - dy * sa, y + dx * sa + dy * ca, z)
    mb.box((w, w, .04), P(0, 0, h), mi_seat, rz=rz)
    mb.box((w, .03, back), P(0, w / 2 - .02, h + back / 2 + .03), mi_seat, rz=rz)
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.box((.025, .025, h), P(sx * (w / 2 - .03), sy * (w / 2 - .03), h / 2), mi_leg, rz=rz)
        mb.box((.025, .025, back + .05), P(sx * (w / 2 - .03), w / 2 - .03, h + back / 2), mi_leg, rz=rz)

def table(mb, x, y, W, D, H, mi_top, mi_leg, top=.035, leg=.05, rz=0.0, round_r=None):
    if round_r:
        mb.cyl(round_r, top, (x, y, H - top), mi_top, n=32)
        mb.cyl(.03, H - top - .02, (x, y, .02), mi_leg, n=12)
        mb.cyl(round_r * .55, .02, (x, y, 0), mi_leg, n=24)
        return
    ca, sa = math.cos(rz), math.sin(rz)
    P = lambda dx, dy, z: (x + dx * ca - dy * sa, y + dx * sa + dy * ca, z)
    mb.box((W, D, top), P(0, 0, H - top / 2), mi_top, rz=rz)
    for sx in (-1, 1):
        for sy in (-1, 1): mb.box((leg, leg, H - top), P(sx * (W / 2 - leg), sy * (D / 2 - leg), (H - top) / 2), mi_leg, rz=rz)

def baseboard(mb, W, D, mi, h=.08, t=.015, wt=.12, sides=('b', 'l', 'r')):
    if 'b' in sides: mb.box((W, t, h), (0, D / 2 - wt / 2 - t / 2, h / 2), mi)
    if 'l' in sides: mb.box((t, D, h), (-W / 2 + wt / 2 + t / 2, 0, h / 2), mi)
    if 'r' in sides: mb.box((t, D, h), (W / 2 - wt / 2 - t / 2, 0, h / 2), mi)

def M_paint(name, col, rough=.85): return mat(name, col, 0, rough)
def M_fab(name, col): return mat(name, col, 0, .92, ntex='fabric_gray_nrm.jpg', nstr=.5, double=True)
