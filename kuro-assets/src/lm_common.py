"""Shared helpers for the landmark buildings (a_lm_*.py): glow wave clip, tapered shells, fly-through camera."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector
from a_meta2 import M_glow
from a_hero_arch import (node, column, arched_window, cornice_ring, annulus, frame, square_ring, arc_slab, dentil_band,
                         MARBLE, STONE, GOLD, BRONZE, GLASS, WARM)

OFF = (.001,) * 3
GLOWS = []
def glow_on(o, t0): GLOWS.append((o, t0)); return o
def finish(D=3.0, rest_t=None):
    """'illuminate' wave for every registered glow node; rest pose lit"""
    for o, t0 in GLOWS:
        clip(o, 'illuminate', 'scale', [(0, OFF), (t0, OFF), (t0 + .25, (1, 1, 1)), (D, (1, 1, 1))])
    GLOWS.clear()
    rest(D if rest_t is None else rest_t)

def cyck(dur, vals):
    n = len(vals); return [(dur * i / n, vals[i]) for i in range(n)] + [(dur, vals[0])]
def stick(name, a, b, r, m, parent, n=12):
    a, b = Vector(a), Vector(b); d = b - a
    o = cyl(name, r, d.length, tuple(a), m, parent, n); o.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler(); return o
def place(fn, parent, name, loc, rz=0, sc=1, **kw):
    n = node(name, parent, loc, (0, 0, rz)); n.scale = (sc,) * 3
    fn(n, **kw); return n

def tapered_shell(name, parent, ri0, ro0, ri1, ro1, z0, z1, m, a0=0.0, a1=2 * math.pi, n=64, smooth=True):
    """thick conical wall between z0 and z1 (inner/outer radius at each end); a0..a1 < 2pi leaves an opening"""
    import bmesh
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6
    bm = bmesh.new(); R = []
    cnt = n if full else n + 1
    for i in range(cnt):
        a = a0 + (a1 - a0) * i / n; c, s_ = math.cos(a), math.sin(a)
        R.append([bm.verts.new((r * c, r * s_, z)) for r, z in ((ri0, z0), (ro0, z0), (ro1, z1), (ri1, z1))])
    for i in range(n):
        A, B = R[i], R[(i + 1) % cnt]
        for k in range(4): bm.faces.new((A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]))
    if not full: bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(name, bm, m, parent); shade(o, smooth, 35); return o

def flycam(parent, keys, doors=(), door_t=(0, 1)):
    """keys: (t, loc, rot_euler). Node cam_flythrough (Blender camera convention, looks down -Z); child cam_lens for three.js."""
    cam = node('cam_flythrough', parent, keys[0][1], keys[0][2])
    node('cam_lens', cam, (0, 0, 0), (-math.pi / 2, 0, 0))
    clip(cam, 'flythrough', 'location', [(t, l) for t, l, _ in keys])
    clip(cam, 'flythrough', 'rotation_euler', [(t, r) for t, _, r in keys])
    T = keys[-1][0]
    for o, path, closed, opened in doors:
        clip(o, 'flythrough', path, [(0, closed), (door_t[0], closed), (door_t[1], opened), (T, opened)])
    return cam

def rocks(prefix, parent, n, rmin, rmax, R0, R1, z=0, seed=1, m=None, cx=0, cy=0, skip=None):
    random.seed(seed); m = m or mat('Rock', 0x5e5a55, 0, .9)
    for k in range(n):
        a = random.uniform(0, 2 * math.pi)
        if skip and skip(a): continue
        R = random.uniform(R0, R1); r = random.uniform(rmin, rmax)
        o = sphere(f'{prefix}{k}', r, (cx + math.cos(a) * R, cy + math.sin(a) * R, z + r * .15), m, parent, 10, 7,
                   (random.uniform(.8, 1.4), random.uniform(.8, 1.4), random.uniform(.45, .8)))
        o.rotation_euler = (random.uniform(-.3, .3), random.uniform(-.3, .3), random.uniform(0, 3))

def run(ASSETS):
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for nme in (args or ASSETS):
        try: build(nme, ASSETS[nme])
        except Exception: traceback.print_exc()
