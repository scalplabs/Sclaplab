"""HQ rigged human (KURO 'Minsu' style young man: white crewneck sweatshirt, navy chinos, white sneakers).
Smooth signed-distance modelling (sdfmesh) -> three skinned meshes (body+clothes, head+neck, hands) + hair, brows, eyes, lids, teeth.
Skeleton keeps the KURO human bone names (hips, spine, chest, neck, head, upper_arm.L/R, forearm, hand, thigh, shin, foot)
and adds shoulder, toe, jaw, eye, lid and 15 finger bones per hand.  Rest pose is an A-pose; clips are in place.
run: python3 a_human_hq.py            -> glb/ka_human_hq.glb
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from kit import *
import bmesh
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw
from a_props_hd1 import stick
import sdfmesh as S
import human_parts2 as P2

PI = math.pi
def V(*a): return np.array(a, float)
def nrm(v): v = np.asarray(v, float); return v / np.linalg.norm(v)

# ================================================================ landmarks (left side, +x; right is mirrored)
SH = V(.186, .0, 1.415)                     # shoulder joint
A_UP = nrm((math.sin(math.radians(36)), 0, -math.cos(math.radians(36))))
EL = SH + .285 * A_UP                        # elbow
A_FO = nrm((math.sin(math.radians(30)), -.07, -math.cos(math.radians(30))))
WR = EL + .255 * A_FO                        # wrist
HU = A_FO                                    # hand frame: u along hand, v thumb side, n palm normal
HV = nrm(V(0, -1, 0) - (V(0, -1, 0) @ HU) * HU)
HN = np.cross(HU, HV)                        # medial / palm side
HIP = V(.092, .0, .925); KNEE = V(.098, -.008, .505); ANK = V(.1, .018, .088)
BALL = V(.104, -.105, .022); TOE = V(.106, -.175, .022)
EYE = V(.0325, -.0735, 1.645); EYE_R = .0122
SKIN, LIP = 0xd29b78, 0xb8766a
def is_lip(c):
    x, y, z = c
    u = (x / .022) ** 2 + ((y + .098) / .012) ** 2 + ((z - 1.5745) / .0068) ** 2
    l = (x / .0195) ** 2 + ((y + .0955) / .012) ** 2 + ((z - 1.5615) / .0078) ** 2
    return y < -.086 and (u < 1 or l < 1)

def M_(p, side=1): p = np.array(p, float); p[0] *= side; return p
def H(u, v, n, side=1):
    """hand-local -> world (left hand frame mirrored for the right)"""
    p = WR + u * HU + v * HV + n * HN
    return M_(p, side)

# finger definitions: name, base (u, v, n), splay, seg lengths, base radius, tip radius
FINGERS = [('index', (.088, .025, .0), .13, (.043, .026, .022), .0094, .0073),
           ('middle', (.091, .0075, .0), .03, (.047, .029, .024), .0097, .0075),
           ('ring', (.088, -.0095, .0), -.07, (.044, .027, .023), .0092, .0071),
           ('pinky', (.081, -.025, .0), -.18, (.034, .021, .019), .0082, .0063)]
CURL = (.18, .28, .2)

def finger_pts(base, splay, segs, curl=CURL):
    """points along a finger in hand-local (u, v, n), relaxed curl toward palm (n)"""
    p = np.array(base, float); d = np.array([math.cos(splay), math.sin(splay), 0.0]); pts = [p.copy()]
    ang = 0.0
    for L, c in zip(segs, curl):
        ang += c
        dd = np.array([d[0] * math.cos(ang), d[1] * math.cos(ang), math.sin(ang)])
        p = p + L * dd; pts.append(p.copy())
    return pts

def thumb_pts():
    p = np.array([.018, .026, .008]); pts = [p.copy()]
    dirs = [nrm((.55, .62, .5)), nrm((.62, .52, .55)), nrm((.7, .38, .6))]
    for L, d in zip((.042, .033, .027), dirs):
        p = p + L * d; pts.append(p.copy())
    return pts

# ================================================================ SDF parts
def body_field():
    f = S.Field()
    for s in (1, -1):
        # shoulders / sleeves (sweatshirt)
        f.add(S.rcone(M_((.055, .014, 1.43), s), M_((.17, .0, 1.41), s), .045, .052), .04)
        f.add(S.ellipsoid(M_((.175, .0, 1.395), s), (.046, .05, .048)), .05)
        f.add(S.rcone(M_(SH, s), M_(EL, s), .051, .046), .035)
        f.add(S.rcone(M_(EL, s), M_(WR - .028 * A_FO, s), .046, .038), .02)
        f.add(S.rcone(M_(WR - .05 * A_FO, s), M_(WR - .012 * A_FO, s), .034, .031), .008)          # cuff rib
        # elbow fold
        f.add(S.ellipsoid(M_(EL + V(-.01, -.03, .0), s), (.03, .012, .008), (0, s * .6, 0)), .01)
    # torso (sweatshirt)
    f.add(S.ellipsoid(V(0, .0, 1.295), (.172, .112, .17)), .05)
    for s in (1, -1):
        f.add(S.ellipsoid(M_((.07, -.05, 1.3), s), (.075, .05, .07)), .06)
        f.add(S.ellipsoid(M_((.075, .045, 1.32), s), (.075, .05, .09)), .06)
    f.add(S.ellipsoid(V(0, .035, 1.2), (.16, .09, .17)), .05)
    f.add(S.ellipsoid(V(0, .04, 1.425), (.075, .035, .035)), .03)                                   # upper back under collar
    f.add(S.ellipsoid(V(0, -.006, 1.09), (.155, .102, .15)), .05)
    f.add(S.ellipsoid(V(0, .0, .99), (.158, .104, .08)), .04)
    f.add(S.ellipsoid(V(0, .0, .922), (.172, .118, .03)), .016)                                       # hem rib
    f.add(S.torus(V(0, .012, 1.462), .058, .012, (.12, 0, 0)), .012)                                  # collar rib (higher crew neck)
    f.add(S.rcone(V(0, .012, 1.43), V(0, .012, 1.462), .062, .058), .015)
    # pants
    f.add(S.ellipsoid(V(0, .006, .93), (.158, .104, .1)), .04)
    for s in (1, -1):
        f.add(S.ellipsoid(M_((.068, .052, .875), s), (.08, .068, .085)), .03)
        f.add(S.rcone(M_(HIP + V(0, 0, -.02), s), M_(KNEE, s), .083, .06), .04)
        f.add(S.ellipsoid(M_(KNEE + V(0, -.018, 0), s), (.052, .05, .058)), .02)
        f.add(S.rcone(M_(KNEE, s), M_(ANK + V(0, -.006, .04), s), .056, .047), .02)
        f.add(S.rcone(M_(ANK + V(0, -.006, .07), s), M_(ANK + V(0, -.006, .028), s), .047, .051), .01)  # hem
        f.add(S.ellipsoid(M_(KNEE + V(0, -.04, .06), s), (.04, .012, .01), (.3, 0, 0)), .012)          # knee wrinkle
        # sneakers
        f.add(S.rcone(M_((.1, .05, .032), s), M_((.105, -.16, .028), s), .041, .037), .02)
        f.add(S.ellipsoid(M_((.101, -.025, .066), s), (.046, .115, .046)), .02)
        f.add(S.ellipsoid(M_((.104, -.125, .046), s), (.041, .055, .034)), .015)
        f.add(S.rcone(M_((.1, .035, .07), s), M_((.1, .025, .115), s), .046, .043), .015)
        f.add(S.ellipsoid(M_((.101, .062, .06), s), (.038, .02, .045)), .01)                               # heel counter
    # ---- cloth folds (soft ridges/creases so the clothes read as fabric, not tubes)
    def ax_rot(d):
        q = Vector((0, 0, 1)).rotation_difference(Vector(tuple(d))); e = q.to_euler(); return (e.x, e.y, e.z)
    for s in (1, -1):
        fo = M_(A_FO, s); up = M_(A_UP, s)
        for k, (t, rr) in enumerate(((.03, .036), (.055, .038), (.085, .04))):          # sleeve bunching above the cuff
            f.add(S.torus(M_(WR, s) - fo * t + V(0, 0, 0) * 0, rr, .0042, ax_rot(fo)), .006)
        for k in range(3):                                                                # elbow crook folds
            c = M_(EL - .012 * A_UP + V(0, -.034, .004 * k - .004), s)
            f.add(S.ellipsoid(c + V(s * .004 * k, 0, 0), (.022, .006, .0045), (0, s * (.5 + .25 * k), 0)), .008)
        for k in range(2):                                                                # armpit drape
            f.add(S.ellipsoid(M_((.15 - .015 * k, -.01 + .02 * k, 1.29 - .03 * k), s), (.006, .03, .05), (0, s * -.35, 0)), .015)
        f.add(S.ellipsoid(M_((.07, -.1, 1.36), s), (.035, .006, .006), (0, s * .5, 0)), .015)  # chest pull from the shoulder
        # pants: crotch whiskers, knee back, ankle stacking
        for k in range(2):
            f.add(S.ellipsoid(M_(KNEE + V(0, .045, .02 - .025 * k), s), (.04, .008, .006)), .01)
        for k, z in enumerate((.135, .158)):
            f.add(S.torus(M_(ANK + V(0, -.006, 0), s) + V(0, 0, z - ANK[2]), .05 - .002 * k, .0045, (0, 0, 0)), .006)
    for k, (z, w) in enumerate(((.948, .15), (.975, .146), (1.01, .14))):                # blousing above the rib hem
        f.add(S.ellipsoid(V(0, -.002, z), (w + .012, .108 - .004 * k, .006)), .014)
    f.inter(S.plane((0, 0, -1), 0.0), .002)
    return f

def head_field():
    f = S.Field()
    f.add(S.rcone(V(0, .016, 1.42), V(0, .004, 1.56), .061, .055), .02)                            # neck
    f.add(S.ellipsoid(V(0, .012, 1.664), (.076, .097, .091)), .02)                               # cranium
    f.add(S.ellipsoid(V(0, -.045, 1.684), (.068, .05, .056)), .02)                               # forehead
    f.add(S.ellipsoid(V(0, -.04, 1.6), (.068, .062, .06)), .03)                                  # mid face
    f.add(S.ellipsoid(V(0, -.045, 1.566), (.062, .057, .044)), .03)                              # lower face
    for s in (1, -1):
        f.add(S.rcone(M_((.061, .0, 1.6), s), M_((.03, -.07, 1.54), s), .02, .015), .02)          # jaw line
        f.add(S.ellipsoid(M_((.06, -.008, 1.572), s), (.016, .027, .024)), .02)                   # jaw angle
        f.add(S.ellipsoid(M_((.05, -.062, 1.622), s), (.024, .02, .015)), .02)                     # cheekbone
        f.add(S.ellipsoid(M_((.045, -.07, 1.592), s), (.022, .018, .022)), .02)                     # cheek
        f.add(S.rcone(M_((.048, -.005, 1.598), s), M_((.012, -.042, 1.452), s), .011, .009), .016) # sternocleidomastoid
        f.add(S.ellipsoid(M_((.034, -.088, 1.666), s), (.025, .012, .009), (0, 0, s * -.15)), .015) # brow
    f.add(S.ellipsoid(V(0, -.082, 1.54), (.022, .016, .018)), .015)                              # chin
    f.add(S.ellipsoid(V(0, -.046, 1.503), (.009, .009, .012)), .008)                             # larynx
    # eye sockets
    for s in (1, -1):
        f.sub(S.ellipsoid(M_(EYE + V(0, -.011, .001), s), (.0168, .0145, .0128)), .004)
    # nose
    f.add(S.rcone(V(0, -.093, 1.656), V(0, -.106, 1.606), .006, .0085), .008)
    f.add(S.ellipsoid(V(0, -.1095, 1.601), (.0105, .0102, .0098)), .006)
    for s in (1, -1):
        f.add(S.ellipsoid(M_((.0115, -.1, 1.595), s), (.0075, .008, .0068)), .005)
        f.sub(S.ellipsoid(M_((.0066, -.1055, 1.5885), s), (.0034, .0042, .0024), (0, 0, s * .3)), .0015)
    f.add(S.rcone(V(0, -.1025, 1.588), V(0, -.0995, 1.578), .0048, .0052), .005)                 # philtrum
    # lips + mouth line
    f.add(S.ellipsoid(V(0, -.098, 1.5745), (.02, .0072, .0048)), .004)
    f.add(S.ellipsoid(V(0, -.0955, 1.5615), (.0175, .0076, .0056)), .004)
    f.sub(S.ellipsoid(V(0, -.1015, 1.568), (.0215, .0125, .0016)), .0012)
    for s in (1, -1):
        f.sub(S.sphere(M_((.0225, -.0925, 1.568), s), .0026), .002)
    # lower lids (static shells hugging the eyeball)
    for s in (1, -1):
        c = M_(EYE, s)
        def lid(P, c=c):
            q = P - c; r = np.linalg.norm(q, axis=1)
            d = np.abs(r - (EYE_R + .0014)) - .0011
            d = np.maximum(d, q[:, 2] + .0052)
            return np.maximum(d, q[:, 1] + .002)
        f.add((lid, (c - .02, c + .02)), .002)
        def lidu(P, c=c):                                   # static upper lid fold (above the moving lid)
            q = P - c; r = np.linalg.norm(q, axis=1)
            d = np.abs(r - (EYE_R + .0032)) - .0012
            d = np.maximum(d, -(q[:, 2] - .0098))
            return np.maximum(d, q[:, 1] + .003)
        f.add((lidu, (c - .02, c + .02)), .003)
    # ears
    for s in (1, -1):
        f.add(S.ellipsoid(M_((.0775, .013, 1.627), s), (.0085, .02, .03), (0, s * .18, s * -.08)), .006)
        f.add(S.torus(M_((.082, .014, 1.632), s), .018, .003, (0, s * PI / 2 - s * .2, 0)), .004)
        f.sub(S.ellipsoid(M_((.0845, .011, 1.623), s), (.004, .0105, .012)), .003)
        f.add(S.ellipsoid(M_((.08, .006, 1.6), s), (.006, .008, .009)), .004)                       # lobe
    return f

def hair_field():
    f = S.Field()
    f.add(S.ellipsoid(V(0, .014, 1.672), (.0835, .104, .096)), .02)
    f.add(S.ellipsoid(V(0, .0, 1.716), (.072, .088, .056)), .02)
    for i in range(9):                                        # combed clumps: crown -> forehead, swept a little to the left
        t = (i - 4) / 4.0; x = t * .052
        pts = [V(x * .45, .03, 1.756 - .012 * abs(t)), V(x * .85, -.035, 1.766 - .016 * t * t), V(x * 1.02 + .008, -.078, 1.738 - .02 * t * t), V(x + .016, -.099, 1.692 + .006 * t * t)]
        f.add(S.chain(pts, [.012, .0135, .011, .0045]), .006)
    def cut(P):                                              # hairline: fringe, temples, sideburns, ears, nape
        y, z, x = P[:, 1], P[:, 2], np.abs(P[:, 0])
        h = 1.676 - .95 * np.clip(y + .08, 0, None) + .01 * np.clip(-(y + .08) / .02, 0, 1)
        side = np.clip((x - .05) / .02, 0, 1)
        h = h + side * (.082 * np.exp(-((y - .016) / .034) ** 2) - .028 * np.exp(-((y + .03) / .009) ** 2))
        h = h - .5 * np.clip(x - .05, 0, None) * np.exp(-((y + .06) / .02) ** 2)
        return -(z - h)
    f.inter((cut, None), .006)
    return f

def brow_field():
    f = S.Field()
    for s in (1, -1):
        pts = [M_((.013, -.1005, 1.668), s), M_((.03, -.0995, 1.672), s), M_((.046, -.093, 1.6695), s), M_((.059, -.081, 1.6625), s)]
        f.add(S.chain(pts, [.0042, .004, .0031, .0016]), .002)
    return f

def hand_field(side):
    f = S.Field()
    f.add(S.rcone(M_(WR - .045 * A_FO, side), M_(WR + .006 * A_FO, side), .026, .025), .01)       # wrist (inside cuff)
    cols = [M_(HU, side) - (np.zeros(3) if side > 0 else 0), M_(HV, side), M_(HN, side)]
    if side < 0: cols = [np.array([-HU[0], HU[1], HU[2]]), np.array([-HV[0], HV[1], HV[2]]), np.array([-HN[0], HN[1], HN[2]])]
    R = np.stack(cols, 1)
    if np.linalg.det(R) < 0: R[:, 2] *= -1
    e = Matrix([list(R[0]), list(R[1]), list(R[2])]).to_euler()
    for (u, v, n, ru, rv, rn) in ((.048, .0, -.002, .046, .042, .014), (.03, .025, .008, .03, .019, .016), (.045, -.027, .004, .036, .013, .013)):
        f.add(S.ellipsoid(H(u, v, n, side), (ru, rv, rn), (e.x, e.y, e.z)), .014)
    for name, base, splay, segs, r0, r1 in FINGERS:
        pts = [H(*p, side) for p in finger_pts(base, splay, segs)]
        pb = H(base[0] - .03, base[1] * .8, 0, side)
        f.add(S.rcone(pb, pts[0], .011, r0 + .001), .008)                                            # metacarpal
        rr = [r0, r0 * .93 + r1 * .07, r0 * .5 + r1 * .5, r1]
        f.add(S.chain(pts, rr), .0025)
        f.add(S.sphere(H(base[0], base[1], -.006, side), .0082), .004)                               # knuckle
    tp = [H(*p, side) for p in thumb_pts()]
    f.add(S.chain(tp, [.0135, .0118, .0102, .0088]), .006)
    return f

# ================================================================ mesh helpers
def to_obj(name, verts, quads, parent, mats, smooth_it=2, target=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], [tuple(q) for q in quads]); me.update()
    ob = bpy.data.objects.new(name, me); link(ob, parent)
    for m in mats: me.materials.append(m)
    def ap(tp, **kw):
        md = ob.modifiers.new(tp.lower(), tp)
        for k, v in kw.items(): setattr(md, k, v)
        for o in bpy.context.view_layer.objects: o.select_set(False)
        bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        bpy.ops.object.modifier_apply(modifier=md.name)
    if smooth_it: ap('SMOOTH', factor=.5, iterations=smooth_it)
    if target:
        n = len(me.polygons) * 2
        if n > target: ap('DECIMATE', ratio=target / n)
        ap('SMOOTH', factor=.3, iterations=1)
    for p in me.polygons: p.use_smooth = True
    return ob

def sdf_obj(name, field, h, parent, mats, target=None, smooth_it=2, bbox=None, coarse=.012):
    v, q = field.mesh(h=h, coarse=coarse, bbox=bbox)
    print(f'  {name}: {len(v)} verts {len(q)} quads (h={h})')
    return to_obj(name, v, q, parent, mats, smooth_it, target)

def assign(ob, fn):
    """fn(face_center np(3)) -> material index"""
    me = ob.data
    for p in me.polygons: p.material_index = fn(np.array(p.center))

# ================================================================ textures
def _eye_tex(path):
    if os.path.exists(path): return
    W = 512; im = Image.new('RGB', (W, W), (246, 244, 240)); d = ImageDraw.Draw(im)
    c = W / 2
    for r in range(int(W * .5), int(W * .42), -1):
        t = (W * .5 - r) / (W * .08); d.ellipse([c - r, c - r, c + r, c + r], fill=(int(246 - 18 * t), int(236 - 30 * t), int(232 - 30 * t)))
    ri = W * .235
    d.ellipse([c - ri - 3, c - ri - 3, c + ri + 3, c + ri + 3], fill=(40, 26, 18))
    import random
    for k in range(260):
        a = 2 * math.pi * k / 260; rr = random.Random(k)
        col = (int(92 + rr.uniform(-20, 25)), int(58 + rr.uniform(-12, 16)), int(34 + rr.uniform(-8, 10)))
        d.line([(c + math.cos(a) * ri * .32, c + math.sin(a) * ri * .32), (c + math.cos(a) * ri * .97, c + math.sin(a) * ri * .97)], fill=col, width=4)
    for r in range(int(ri), int(ri * .86), -1): d.ellipse([c - r, c - r, c + r, c + r], outline=(38, 24, 16))
    rp = W * .085; d.ellipse([c - rp, c - rp, c + rp, c + rp], fill=(8, 6, 6))
    d.ellipse([c - ri * .55, c - ri * .62, c - ri * .25, c - ri * .32], fill=(255, 255, 255))
    im.save(path, quality=95)

# ================================================================ skeleton
def bones_def():
    B = [('hips', (0, .0, .93), (0, .0, 1.03), None, None), ('spine', (0, .0, 1.03), (0, .0, 1.18), 'hips', None),
         ('chest', (0, .0, 1.18), (0, .0, 1.42), 'spine', None), ('neck', (0, .006, 1.43), (0, -.002, 1.545), 'chest', None),
         ('head', (0, -.002, 1.545), (0, -.002, 1.75), 'neck', None), ('jaw', (0, -.004, 1.603), (0, -.078, 1.534), 'head', None)]
    for s, sd in ((1, 'L'), (-1, 'R')):
        B += [(f'eye.{sd}', tuple(M_(EYE, s)), tuple(M_(EYE + V(0, -.02, 0), s)), 'head', (0, 0, 1)),
              (f'lid.{sd}', tuple(M_(EYE + V(0, .0, 0), s)), tuple(M_(EYE + V(0, -.016, 0), s)), 'head', (0, 0, 1)),
              (f'shoulder.{sd}', tuple(M_((.03, .0, 1.44), s)), tuple(M_(SH + V(-.01, 0, .003), s)), 'chest', None),
              (f'upper_arm.{sd}', tuple(M_(SH, s)), tuple(M_(EL, s)), f'shoulder.{sd}', None),
              (f'forearm.{sd}', tuple(M_(EL, s)), tuple(M_(WR, s)), f'upper_arm.{sd}', None),
              (f'hand.{sd}', tuple(M_(WR, s)), tuple(H(.085, 0, 0, s)), f'forearm.{sd}', tuple(M_(HN, s))),
              (f'thigh.{sd}', tuple(M_(HIP, s)), tuple(M_(KNEE, s)), 'hips', None),
              (f'shin.{sd}', tuple(M_(KNEE, s)), tuple(M_(ANK, s)), f'thigh.{sd}', None),
              (f'foot.{sd}', tuple(M_(ANK, s)), tuple(M_(BALL, s)), f'shin.{sd}', (0, 0, 1)),
              (f'toe.{sd}', tuple(M_(BALL, s)), tuple(M_(TOE, s)), f'foot.{sd}', (0, 0, 1))]
        for name, base, splay, segs, r0, r1 in FINGERS:
            pts = finger_pts(base, splay, segs)
            prev = f'hand.{sd}'
            for i in range(3):
                bn = f'f_{name}{i + 1}.{sd}'
                B.append((bn, tuple(H(*pts[i], s)), tuple(H(*pts[i + 1], s)), prev, tuple(M_(HN, s)))); prev = bn
        tp = thumb_pts(); prev = f'hand.{sd}'
        tz = nrm(HN - .45 * HV)
        for i in range(3):
            bn = f'f_thumb{i + 1}.{sd}'
            B.append((bn, tuple(H(*tp[i], s)), tuple(H(*tp[i + 1], s)), prev, tuple(M_(tz, s)))); prev = bn
    return B

def make_armature(parent):
    B = bones_def()
    ad = bpy.data.armatures.new('rig'); ob = bpy.data.objects.new('rig', ad); link(ob, parent)
    for o in bpy.context.view_layer.objects: o.select_set(False)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for (bn, h, t, p, z) in B:
        b = ad.edit_bones.new(bn); b.head = Vector(h); b.tail = Vector(t)
        b.align_roll(Vector(z) if z else Vector((0, -1, 0)))
        if p: b.parent = eb[p]; b.use_connect = False
        eb[bn] = b
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in ob.pose.bones: pb.rotation_mode = 'XYZ'
    return ob, B

# ================================================================ skin weights (distance to bone segments, side-gated)
BRAD = {'hips': .12, 'spine': .12, 'chest': .13, 'neck': .035, 'head': .06, 'jaw': .03, 'shoulder': .03, 'upper_arm': .035, 'forearm': .03,
        'hand': .012, 'thigh': .055, 'shin': .04, 'foot': .025, 'toe': .02}
def seg_dist(P, a, b):
    a = np.asarray(a); b = np.asarray(b); ab = b - a
    t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1), t

def skin(ob, arm, B, allowed, power=4.0, keep=3, extra=None):
    me = ob.data; P = np.array([v.co for v in me.vertices])
    bd = {bn: (np.array(h), np.array(t)) for (bn, h, t, p, z) in B}
    names = [bn for bn in allowed]
    D = np.stack([np.maximum(seg_dist(P, *bd[bn])[0] - BRAD.get(bn.split('.')[0].rstrip('123'), .0), .003) for bn in names], 1)
    for j, bn in enumerate(names):
        if bn.endswith('.L'): D[P[:, 0] < -.004, j] = 9
        if bn.endswith('.R'): D[P[:, 0] > .004, j] = 9
    W = 1.0 / (D ** power + 1e-12)
    if extra: W = extra(P, W, names, D)
    idx = np.argsort(-W, 1)[:, :keep]
    vg = {bn: ob.vertex_groups.new(name=bn) for bn in names}
    for i in range(len(P)):
        ws = W[i, idx[i]]; s = ws.sum()
        for j, w in zip(idx[i], ws):
            if w / s > .01: vg[names[j]].add([i], float(w / s), 'REPLACE')
    md = ob.modifiers.new('arm', 'ARMATURE'); md.object = arm
    ob.parent = arm

def rigid(ob, arm, bone):
    vg = ob.vertex_groups.new(name=bone); vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    md = ob.modifiers.new('arm', 'ARMATURE'); md.object = arm; ob.parent = arm

# ================================================================ build
def eye_and_lid(rt, s, eye_m, skin_m, lash_m, arm):
    sd = 'L' if s > 0 else 'R'
    c = Vector(tuple(M_(EYE, s)))
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=EYE_R)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(PI / 2, 4, 'X'))
    uvl = bm.loops.layers.uv.verify()
    for fc in bm.faces:
        for l in fc.loops:
            co = l.vert.co; l[uvl].uv = (.5 + co.x / (2 * EYE_R), .5 + co.z / (2 * EYE_R))
    bmesh.ops.translate(bm, verts=bm.verts, vec=c)
    e = from_bm(f'eye_{sd}', bm, eye_m, rt); shade(e, True, 0)
    bm = bmesh.new(); rows = 10; seg = 32; th1 = math.radians(74); R = EYE_R + .0009
    vs = []
    for i in range(rows + 1):
        th = th1 * i / rows; row = []
        for j in range(seg):
            ph = 2 * PI * j / seg
            row.append(bm.verts.new((R * math.sin(th) * math.cos(ph), R * math.sin(th) * math.sin(ph), R * math.cos(th))))
        vs.append(row)
    for i in range(rows):
        for j in range(seg): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][(j + 1) % seg], vs[i][(j + 1) % seg]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.translate(bm, verts=bm.verts, vec=c)
    ld = from_bm(f'lid_{sd}', bm, skin_m, rt); shade(ld, True, 0); solidify(ld, .0012, 1)
    lash = torus(f'lash_{sd}', R * math.sin(th1), .00075, tuple(c + Vector((0, 0, R * math.cos(th1)))), lash_m, rt, 48, 6)
    if arm:
        rigid(e, arm, f'eye.{sd}'); rigid(ld, arm, f'lid.{sd}'); rigid(lash, arm, f'lid.{sd}')
    return e, ld, lash

def human_hq(rt):
    skin_m = P2.use_vcol(mat('HQ_Skin', 0xffffff, 0, .46))
    bsdf = skin_m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Subsurface Weight'].default_value = .08; bsdf.inputs['Subsurface Radius'].default_value = (1.0, .4, .25)
    lidskin_m = mat('HQ_SkinLid', 0xc8916e, 0, .46)
    shirt_m = P2.use_vcol(mat('HQ_Sweat', 0xf1f0ec, 0, .92, ntex='fabric_red_nrm.jpg', nstr=.45))
    pants_m = P2.use_vcol(mat('HQ_Chino', 0x1d2638, 0, .82, ntex='fabric_red_nrm.jpg', nstr=.6))
    shoe_m = P2.use_vcol(mat('HQ_Sneaker', 0xf4f4f2, 0, .42, coat=.2))
    sole_m = P2.use_vcol(mat('HQ_Sole', 0xe6e1d6, 0, .7))
    nail_m = mat('HQ_Nail', 0xe2b2a2, 0, .25, coat=.6)
    hp = os.path.join(TEX, 'hq_hair_streak.jpg')
    if not os.path.exists(hp):
        import random
        im = Image.new('RGB', (512, 512), (40, 32, 26)); dd = ImageDraw.Draw(im); rr = random.Random(3)
        for k in range(900):
            x = rr.uniform(0, 512); c = int(rr.uniform(14, 80)); w = rr.choice((1, 1, 2))
            dd.line([(x, 0), (x + rr.uniform(-20, 20), 512)], fill=(c, int(c * .8), int(c * .65)), width=w)
        im.save(hp, quality=92)
    hair_m = mat('HQ_Hair', 0x9a9a9a, 0, .7, tex='hq_hair_streak.jpg', ntex='fabric_red_nrm.jpg', nstr=.8)
    mouth_m = mat('HQ_Mouth', 0x3a1414, 0, .6)
    teeth_m = mat('HQ_Teeth', 0xf2eee4, 0, .25, coat=.3)
    lash_m = mat('HQ_Lash', 0x120e0c, 0, .6)
    eye_p = os.path.join(TEX, 'hq_eye_brown.jpg'); _eye_tex(eye_p)
    eye_m = mat('HQ_Eye', 0xffffff, 0, .08, tex='hq_eye_brown.jpg', coat=1.0)

    arm, B = make_armature(rt)
    allb = [b[0] for b in B]
    # ---- body (clothes)
    body = sdf_obj('body', body_field(), .0032, rt, [shirt_m, pants_m, shoe_m, sole_m], target=80000, smooth_it=3)
    def body_mat(c):
        x, y, z = c
        if z < .027: return 3
        if z < .113: return 2
        if z < .898: return 1
        return 0
    bm = bmesh.new(); bm.from_mesh(body.data)
    for zc in (.898, .113, .027):
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, zc), plane_no=(0, 0, 1))
    bm.to_mesh(body.data); bm.free()
    for p in body.data.polygons: p.use_smooth = True
    assign(body, body_mat); uv_box(body, .25)
    body_b = ['hips', 'spine', 'chest', 'neck'] + [f'{n}.{s}' for s in 'LR' for n in ('shoulder', 'upper_arm', 'forearm', 'thigh', 'shin', 'foot', 'toe')]
    def body_extra(P, W, names, D):
        z = P[:, 2]
        # shoes are stiff: below the ankle only foot/toe
        for j, bn in enumerate(names):
            if bn.startswith('shin') or bn.startswith('thigh'): W[z < .07, j] *= .05
            if bn == 'neck': W[:, j] *= .3
        return W
    skin(body, arm, B, body_b, extra=body_extra)
    # ---- head + neck (v2 anatomy, one skin material; lips and skin tone are vertex colours)
    head = sdf_obj('head', P2.head_field(), .0012, rt, [skin_m], target=70000, bbox=(V(-.1, -.13, 1.4), V(.1, .125, 1.775)), coarse=.006)
    def head_extra(P, W, names, D):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        jw = np.clip((1.566 - z) / .012, 0, 1) * np.clip((-.02 - y) / .03, 0, 1) * np.clip((.072 - np.abs(x)) / .02, 0, 1)
        jw = jw * np.clip((z - 1.49) / .03, 0, 1)
        jw = np.where((z < 1.535) & (y < -.03), np.maximum(jw, .55 * np.clip((z - 1.47) / .05, 0, 1)), jw)
        jj = names.index('jaw'); hj = names.index('head')
        tot = W.sum(1)
        W[:, jj] = 0
        Wn = W / tot[:, None]
        Wn = Wn * (1 - jw[:, None]); Wn[:, jj] = jw
        # nothing on the face skull follows the neck
        return Wn
    skin(head, arm, B, ['chest', 'neck', 'head', 'jaw'], power=5, extra=head_extra)
    # ---- hands
    for s, sd in ((1, 'L'), (-1, 'R')):
        hb = np.array([M_(WR - .06 * A_FO, s), H(.2, .07, .06, s), H(.2, -.07, -.04, s), H(0, .06, .05, s), H(0, -.06, -.04, s)])
        lo = hb.min(0) - .025; hi = hb.max(0) + .025
        hd = sdf_obj(f'hand_{sd}', hand_field(s), .00125, rt, [skin_m], target=16000, bbox=(lo, hi), coarse=.006)
        hbn = [f'forearm.{sd}', f'hand.{sd}'] + [f'f_{n}{i}.{sd}' for n in ('index', 'middle', 'ring', 'pinky', 'thumb') for i in (1, 2, 3)]
        skin(hd, arm, B, hbn, power=6, keep=3)
    # ---- hair: thin cap that follows the skull + combed hair cards; brows and lashes are cards too
    capm = mat('HQ_HairCap', 0xffffff, 0, .62, tex='hq_hair_streak.jpg')
    cap = sdf_obj('hair_cap', P2.hair_cap_field(), .0018, rt, [capm], target=12000, bbox=(V(-.1, -.12, 1.55), V(.1, .13, 1.78)), coarse=.008)
    uv_box(cap, .03)
    cardm = P2.M_card('HQ_HairCard', P2.hair_card_tex(), 0xb0b0b0, .58)
    hc = P2.hair_cards(rt, cardm, cap)
    rigid(cap, arm, 'head'); rigid(hc, arm, 'head')
    br = P2.brow_cards(rt, P2.M_card('HQ_Brow', P2.brow_tex(), 0xffffff, .6), head); rigid(br, arm, 'head')
    lashm = P2.M_card('HQ_Lash2', P2.lash_tex(), 0xffffff, .6)
    for s, sd in ((1, 'L'), (-1, 'R')):
        ls = P2.lash_strip(rt, lashm, s, EYE_R + .0009, math.radians(74), Vector(tuple(M_(EYE, s)))); rigid(ls, arm, f'lid.{sd}')
    # ---- eyes, lids, lashes, mouth, teeth
    for s in (1, -1): eye_and_lid(rt, s, eye_m, lidskin_m, lash_m, arm)
    ms = sphere('mouth_in', .022, (0, -.072, 1.566), mouth_m, rt, 24, 14, (1, .8, .55)); rigid(ms, arm, 'head')
    for k in range(8):
        a = (k - 3.5) * .17
        tt = sphere(f'tooth_u{k}', .0034, (math.sin(a) * .021, -.092 + (1 - math.cos(a)) * .021, 1.5665), teeth_m, rt, 10, 8, (1, .7, 1.25)); rigid(tt, arm, 'head')
        tb = sphere(f'tooth_l{k}', .0031, (math.sin(a) * .019, -.089 + (1 - math.cos(a)) * .019, 1.5612), teeth_m, rt, 10, 8, (1, .7, 1.15)); rigid(tb, arm, 'jaw')
    # shoe laces + sole stripe
    for s, sd in ((1, 'L'), (-1, 'R')):
        for k in range(5):
            y = -.075 + k * .022; z = .093 - k * .0 + (.006 * k)
            lc = stick(f'lace_{sd}{k}', tuple(M_((.085, y, .098 + k * .004), s)), tuple(M_((.117, y - .006, .098 + k * .004), s)), .0022, shoe_m, rt, 6); rigid(lc, arm, f'foot.{sd}')
        lg = torus(f'logo_{sd}', .018, .0016, tuple(M_((.149, -.03, .06), s)), mat('HQ_Logo', 0x1d2638, 0, .5), rt, 32, 6, (0, PI / 2, 0)); lg.scale = (1, 1.8, .6); rigid(lg, arm, f'foot.{sd}')
    # ---- nails
    hands = [o for o in rt.children_recursive if o.name.startswith('hand_')]
    for s, sd in ((1, 'L'), (-1, 'R')):
        for name, base, splay, segs, r0, r1 in FINGERS:
            pts = finger_pts(base, splay, segs); tip = H(*pts[3], s); pre = H(*pts[2], s)
            d = (tip - pre) / np.linalg.norm(tip - pre); n = -M_(HN, s); side = np.cross(n, d)
            c = tip - d * .0085 + n * r1 * .72
            nl = sphere(f'nail_{name}_{sd}', 1.0, tuple(c), nail_m, rt, 16, 8, (r1 * .72, .0058, .0011))
            R = Matrix([list(side), list(d), list(n)]).transposed(); nl.rotation_euler = R.to_euler()
            rigid(nl, arm, f'f_{name}3.{sd}')
        tp = thumb_pts(); tip = H(*tp[3], s); pre = H(*tp[2], s)
        d = (tip - pre) / np.linalg.norm(tip - pre); n = -M_(nrm(HN - .45 * HV), s); side = np.cross(n, d)
        nl = sphere(f'nail_thumb_{sd}', 1.0, tuple(tip - d * .009 + n * .0065), nail_m, rt, 16, 8, (.0062, .0068, .0012))
        nl.rotation_euler = Matrix([list(side), list(d), list(n)]).transposed().to_euler(); rigid(nl, arm, f'f_thumb3.{sd}')
    # ---- contact shading (AO) baked into vertex colours, times the skin tone
    bpy.context.view_layer.update()
    ao = P2.bake_ao([body, head] + hands, samples=32, dist=.07)
    Pv = np.array([v.co for v in head.data.vertices])
    P2.set_vcol(head, P2.skin_colors_head(Pv) * (.35 + .65 * ao['head'][:, None]))
    for hd in hands:
        Pv = np.array([v.co for v in hd.data.vertices]); P2.set_vcol(hd, P2.skin_colors_hand(Pv, 1) * (.35 + .65 * ao[hd.name][:, None]))
    # clothes: base colour of each material times AO, per face corner so the colour edges stay sharp
    me = body.data; a = .3 + .7 * ao['body'] ** 1.2
    mc = np.array([list(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)[:3] for m in me.materials])
    li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
    pm = np.zeros(len(me.polygons), int); me.polygons.foreach_get('material_index', pm)
    ls = np.zeros(len(me.polygons), int); me.polygons.foreach_get('loop_total', ls)
    cols = mc[np.repeat(pm, ls)] * a[li][:, None]
    if 'Col' in me.color_attributes: me.color_attributes.remove(me.color_attributes['Col'])
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    ca.data.foreach_set('color', np.concatenate([cols, np.ones((len(cols), 1))], 1).astype(np.float32).ravel())
    for m in me.materials: m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (1, 1, 1, 1)
    # ---- smoother joint weights
    P2.smooth_weights(body, 3); P2.smooth_weights(head, 2)
    for hd in hands: P2.smooth_weights(hd, 1)
    human_clips(arm)
    rest(0)

# ================================================================ animation
def MR(v): return (v[0], -v[1], -v[2])
def human_clips(arm):
    from rig import bone_clip, cyc
    ARM_DN = .5     # A-pose -> relaxed arms
    def base(d, arms=ARM_DN, fing=.14):
        r = {'upper_arm.L': [(0, (.05, 0, -arms)), (d, (.05, 0, -arms))], 'upper_arm.R': [(0, MR((.05, 0, -arms))), (d, MR((.05, 0, -arms)))],
             'forearm.L': [(0, (.18, 0, 0)), (d, (.18, 0, 0))], 'forearm.R': [(0, (.18, 0, 0)), (d, (.18, 0, 0))]}
        for sd in 'LR':
            for n in ('index', 'middle', 'ring', 'pinky'):
                for i in (1, 2, 3): r[f'f_{n}{i}.{sd}'] = [(0, (fing * (1 + .15 * ('index middle ring pinky'.split().index(n))), 0, 0)), (d, (fing * (1 + .15 * ('index middle ring pinky'.split().index(n))), 0, 0))]
            r[f'f_thumb1.{sd}'] = [(0, (.1, 0, 0)), (d, (.1, 0, 0))]
        return r
    def blink(d, times):
        ks = [(0, (0, 0, 0))]
        for t in times: ks += [(t - .06, (0, 0, 0)), (t, (-.95, 0, 0)), (t + .08, (0, 0, 0))]
        ks.append((d, (0, 0, 0)))
        return ks
    def hold(d, v): return [(0, v), (d, v)]
    # idle (4s)
    r = base(4)
    r.update({'chest': cyc(4, [(0, 0, 0), (-.025, 0, 0)]), 'spine': cyc(4, [(0, 0, .015), (.012, 0, -.015)]),
              'neck': cyc(4, [(0, 0, 0), (.02, .03, 0), (0, 0, 0), (.02, -.04, 0)]),
              'head': cyc(4, [(0, 0, 0), (.03, .05, .02), (.01, 0, 0), (.02, -.06, -.02)]),
              'hips': cyc(4, [(0, 0, .02), (0, 0, -.02)]),
              'upper_arm.L': cyc(4, [(.05, 0, -ARM_DN), (.08, 0, -ARM_DN + .03)]), 'upper_arm.R': cyc(4, [MR((.05, 0, -ARM_DN)), MR((.08, 0, -ARM_DN + .03))]),
              'lid.L': blink(4, [1.5, 3.3]), 'lid.R': blink(4, [1.5, 3.3])})
    bone_clip(arm, 'idle', r, {'hips': cyc(4, [(0, 0, 0), (0, -.004, 0)])}, dur=4)
    # walk (1.1s cycle, in place)
    d = 1.1
    r = base(d)
    th, kn = .42, .8
    r.update({'thigh.L': cyc(d, [(th, 0, 0), (.1, 0, 0), (-th * .8, 0, 0), (-.05, 0, 0)]),
              'thigh.R': cyc(d, [(-th * .8, 0, 0), (-.05, 0, 0), (th, 0, 0), (.1, 0, 0)]),
              'shin.L': cyc(d, [(-.08, 0, 0), (-.3, 0, 0), (-.12, 0, 0), (-kn, 0, 0)]),
              'shin.R': cyc(d, [(-.12, 0, 0), (-kn, 0, 0), (-.08, 0, 0), (-.3, 0, 0)]),
              'foot.L': cyc(d, [(.22, 0, 0), (0, 0, 0), (-.28, 0, 0), (.05, 0, 0)]),
              'foot.R': cyc(d, [(-.28, 0, 0), (.05, 0, 0), (.22, 0, 0), (0, 0, 0)]),
              'toe.L': cyc(d, [(0, 0, 0), (0, 0, 0), (-.35, 0, 0), (0, 0, 0)]), 'toe.R': cyc(d, [(-.35, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)]),
              'upper_arm.L': cyc(d, [(-.32, 0, -ARM_DN), (0, 0, -ARM_DN), (.32, 0, -ARM_DN), (0, 0, -ARM_DN)]),
              'upper_arm.R': cyc(d, [MR((.32, 0, -ARM_DN)), MR((0, 0, -ARM_DN)), MR((-.32, 0, -ARM_DN)), MR((0, 0, -ARM_DN))]),
              'forearm.L': cyc(d, [(.12, 0, 0), (.25, 0, 0), (.45, 0, 0), (.25, 0, 0)]), 'forearm.R': cyc(d, [(.45, 0, 0), (.25, 0, 0), (.12, 0, 0), (.25, 0, 0)]),
              'hips': cyc(d, [(0, -.07, -.025), (0, 0, 0), (0, .07, .025), (0, 0, 0)]),
              'spine': cyc(d, [(.03, .05, 0), (.03, 0, 0), (.03, -.05, 0), (.03, 0, 0)]),
              'chest': cyc(d, [(0, .04, 0), (0, 0, 0), (0, -.04, 0), (0, 0, 0)]),
              'head': cyc(d, [(-.02, .02, 0), (-.02, 0, 0), (-.02, -.02, 0), (-.02, 0, 0)]),
              'lid.L': blink(d, [.7]), 'lid.R': blink(d, [.7])})
    bob = .022
    bone_clip(arm, 'walk', r, {'hips': cyc(d, [(0, -bob, 0), (0, bob * .4, 0), (0, -bob, 0), (0, bob * .4, 0)])}, dur=d)
    # sit down / stand up (seat height ~0.45 m)
    def sit_pose(t):   # t 0 = standing, 1 = seated
        e = t
        return {'hips': (0, 0, 0), 'thigh': (1.45 * e, 0, .05 * e), 'shin': (-1.5 * e, 0, 0), 'foot': (.05 * e, 0, 0), 'spine': (.05 * e, 0, 0), 'chest': (.02 * e, 0, 0)}
    SEAT = (0, -.39, -.1)
    def sit_clip(name, a, b, dur):
        r = base(dur)
        ts = [0, .25, .55, .8, 1.0]
        lean = [0, .35, .45, .2, 0] if b > a else [0, .25, .5, .3, 0]
        for bn in ('thigh', 'shin', 'foot'):
            for sd in 'LR':
                key = []
                for t in ts:
                    e = a + (b - a) * t
                    v = sit_pose(e)[bn]; key.append((t * dur, v if sd == 'L' else MR(v)))
                r[f'{bn}.{sd}'] = key
        r['spine'] = [(t * dur, (l + .05 * (a + (b - a) * t), 0, 0)) for t, l in zip(ts, lean)]
        r['head'] = [(t * dur, (-l * .4, 0, 0)) for t, l in zip(ts, lean)]
        for sd in 'LR':
            dn = ARM_DN - .05
            vv = [(.05, 0, -dn), (.35, 0, -dn + .1), (.45, 0, -dn + .05), (.25, 0, -dn), (.15, 0, -dn)] if b > a else [(.15, 0, -dn), (.45, 0, -dn + .1), (.35, 0, -dn), (.1, 0, -dn), (.05, 0, -dn)]
            r[f'upper_arm.{sd}'] = [(t * dur, v if sd == 'L' else MR(v)) for t, v in zip(ts, vv)]
            r[f'forearm.{sd}'] = [(t * dur, (.18 + .5 * (a + (b - a) * t), 0, 0)) for t in ts]
        loc = {'hips': [(t * dur, tuple(SEAT[i] * (a + (b - a) * t) ** 1.3 for i in range(3))) for t in ts]}
        bone_clip(arm, name, r, loc, dur=dur)
    sit_clip('sit_down', 0.0, 1.0, 1.8)
    sit_clip('stand_up', 1.0, 0.0, 1.6)
    # seated idle
    r = base(4)
    for bn in ('thigh', 'shin', 'foot'):
        for sd in 'LR':
            v = sit_pose(1)[bn]; r[f'{bn}.{sd}'] = hold(4, v if sd == 'L' else MR(v))
    r.update({'spine': cyc(4, [(.08, 0, 0), (.1, 0, 0)]), 'chest': cyc(4, [(0, 0, 0), (-.025, 0, 0)]), 'head': cyc(4, [(0, .04, 0), (.03, -.05, 0)]),
              'forearm.L': hold(4, (.7, 0, 0)), 'forearm.R': hold(4, (.7, 0, 0)),
              'upper_arm.L': hold(4, (.25, 0, -ARM_DN)), 'upper_arm.R': hold(4, MR((.25, 0, -ARM_DN))),
              'lid.L': blink(4, [2.2]), 'lid.R': blink(4, [2.2])})
    bone_clip(arm, 'sit_idle', r, {'hips': hold(4, SEAT)}, dur=4)
    # talk (4s): jaw, nods, two-hand gestures
    d = 4.0
    r = base(d)
    jaw = [(0, (0, 0, 0))]
    for i in range(22):
        t = .15 + i * .17
        if t > d - .2: break
        jaw.append((t, (.13 + .09 * math.sin(i * 1.7), 0, 0))); jaw.append((t + .085, (.02, 0, 0)))
    jaw.append((d, (0, 0, 0)))
    r.update({'jaw': jaw,
              'head': [(0, (0, 0, 0)), (.6, (.06, .05, .03)), (1.2, (-.02, -.04, 0)), (1.9, (.07, .02, -.03)), (2.6, (0, -.08, 0)), (3.3, (.05, .03, .02)), (d, (0, 0, 0))],
              'chest': [(0, (0, 0, 0)), (1.0, (.03, .04, 0)), (2.0, (-.02, -.03, 0)), (3.0, (.03, .02, 0)), (d, (0, 0, 0))],
              'upper_arm.L': [(0, (.05, 0, -ARM_DN)), (.5, (.45, -.2, -ARM_DN + .15)), (1.3, (.5, -.3, -ARM_DN + .25)), (2.0, (.3, 0, -ARM_DN + .05)), (2.8, (.55, -.3, -ARM_DN + .2)), (3.5, (.4, -.1, -ARM_DN + .1)), (d, (.05, 0, -ARM_DN))],
              'forearm.L': [(0, (.18, 0, 0)), (.5, (1.2, .4, 0)), (1.3, (1.05, .6, 0)), (2.0, (.5, .2, 0)), (2.8, (1.25, .7, 0)), (3.5, (.9, .3, 0)), (d, (.18, 0, 0))],
              'hand.L': [(0, (0, 0, 0)), (.5, (-.2, .6, 0)), (1.3, (-.1, .9, .1)), (2.0, (0, .3, 0)), (2.8, (-.25, .9, 0)), (d, (0, 0, 0))],
              'upper_arm.R': [(0, MR((.05, 0, -ARM_DN))), (.9, MR((.4, -.15, -ARM_DN + .12))), (1.6, MR((.5, -.25, -ARM_DN + .2))), (2.4, MR((.25, 0, -ARM_DN + .05))), (3.2, MR((.45, -.2, -ARM_DN + .15))), (d, MR((.05, 0, -ARM_DN)))],
              'forearm.R': [(0, (.18, 0, 0)), (.9, (1.1, -.4, 0)), (1.6, (1.2, -.6, 0)), (2.4, (.5, -.2, 0)), (3.2, (1.15, -.5, 0)), (d, (.18, 0, 0))],
              'hand.R': [(0, (0, 0, 0)), (.9, (-.15, -.6, 0)), (1.6, (-.2, -.9, 0)), (2.4, (0, -.3, 0)), (3.2, (-.2, -.8, 0)), (d, (0, 0, 0))],
              'lid.L': blink(d, [1.1, 2.9]), 'lid.R': blink(d, [1.1, 2.9])})
    for sd in 'LR':
        for n in ('index', 'middle', 'ring', 'pinky'):
            for i in (1, 2, 3): r[f'f_{n}{i}.{sd}'] = [(0, (.25, 0, 0)), (1.0, (.1, 0, 0)), (2.0, (.3, 0, 0)), (3.0, (.08, 0, 0)), (d, (.25, 0, 0))]
    bone_clip(arm, 'talk', r, dur=d)
    # turn head (3s): eyes lead, head follows
    d = 3.0
    r = base(d)
    r.update({'neck': [(0, (0, 0, 0)), (.5, (0, .18, 0)), (1.2, (0, .18, 0)), (1.8, (0, -.2, 0)), (2.5, (0, -.2, 0)), (d, (0, 0, 0))],
              'head': [(0, (0, 0, 0)), (.55, (.02, .38, .02)), (1.2, (.02, .38, .02)), (1.85, (.02, -.4, -.02)), (2.5, (.02, -.4, -.02)), (d, (0, 0, 0))],
              'chest': [(0, (0, 0, 0)), (.6, (0, .08, 0)), (1.2, (0, .08, 0)), (1.9, (0, -.08, 0)), (2.5, (0, -.08, 0)), (d, (0, 0, 0))],
              'lid.L': blink(d, [1.55]), 'lid.R': blink(d, [1.55])})
    for sd in 'LR':
        r[f'eye.{sd}'] = [(0, (0, 0, 0)), (.25, (0, 0, .35)), (1.2, (0, 0, .2)), (1.5, (0, 0, -.38)), (2.5, (0, 0, -.2)), (2.75, (0, 0, 0)), (d, (0, 0, 0))]
    bone_clip(arm, 'turn_head', r, dur=d)
    # wave (2.4s) right hand
    d = 2.4
    r = base(d)
    up = [(0, MR((.05, 0, -ARM_DN))), (.4, (.15, 1.45, -1.15)), (2.0, (.15, 1.45, -1.15)), (d, MR((.05, 0, -ARM_DN)))]
    r.update({'upper_arm.R': up,
              'forearm.R': [(0, (.18, 0, 0)), (.4, (1.35, 0, 0))] + [(.4 + .2 * k, (1.35, 0, -.35 if k % 2 else .35)) for k in range(1, 8)] + [(2.0, (1.35, 0, 0)), (d, (.18, 0, 0))],
              'hand.R': [(0, (0, 0, 0)), (.4, (.1, 0, 0)), (2.0, (.1, 0, 0)), (d, (0, 0, 0))],
              'head': [(0, (0, 0, 0)), (.5, (.03, -.12, -.05)), (2.0, (.03, -.12, -.05)), (d, (0, 0, 0))],
              'chest': [(0, (0, 0, 0)), (.5, (0, -.04, .03)), (2.0, (0, -.04, .03)), (d, (0, 0, 0))],
              'lid.L': blink(d, [1.4]), 'lid.R': blink(d, [1.4])})
    for n in ('index', 'middle', 'ring', 'pinky'):
        for i in (1, 2, 3): r[f'f_{n}{i}.R'] = hold(d, (.05, 0, 0))
    r['jaw'] = [(0, (0, 0, 0)), (.5, (.12, 0, 0)), (1.6, (.12, 0, 0)), (d, (0, 0, 0))]
    bone_clip(arm, 'wave', r, dur=d)
    # nod (1.4s)
    d = 1.4; r = base(d)
    r.update({'head': [(0, (0, 0, 0)), (.3, (.28, 0, 0)), (.55, (-.04, 0, 0)), (.8, (.22, 0, 0)), (1.05, (0, 0, 0)), (d, (0, 0, 0))],
              'neck': [(0, (0, 0, 0)), (.3, (.08, 0, 0)), (.55, (0, 0, 0)), (.8, (.06, 0, 0)), (d, (0, 0, 0))]})
    bone_clip(arm, 'nod', r, dur=d)
    # think (3s): right hand to chin
    d = 3.0; r = base(d)
    r.update({'upper_arm.R': [(0, MR((.05, 0, -ARM_DN))), (.6, MR((.55, 0, -ARM_DN + .1))), (2.4, MR((.55, 0, -ARM_DN + .1))), (d, MR((.05, 0, -ARM_DN)))],
              'forearm.R': [(0, (.18, 0, 0)), (.6, (2.05, -.35, 0)), (2.4, (2.05, -.35, 0)), (d, (.18, 0, 0))],
              'hand.R': [(0, (0, 0, 0)), (.6, (-.3, -.4, 0)), (2.4, (-.3, -.4, 0)), (d, (0, 0, 0))],
              'upper_arm.L': [(0, (.05, 0, -ARM_DN)), (.6, (.35, 0, -ARM_DN + .1)), (2.4, (.35, 0, -ARM_DN + .1)), (d, (.05, 0, -ARM_DN))],
              'forearm.L': [(0, (.18, 0, 0)), (.6, (1.45, .35, 0)), (2.4, (1.45, .35, 0)), (d, (.18, 0, 0))],
              'head': [(0, (0, 0, 0)), (.8, (-.08, .12, .06)), (2.3, (-.06, .16, .08)), (d, (0, 0, 0))],
              'lid.L': blink(d, [1.6]), 'lid.R': blink(d, [1.6])})
    for sd in 'LR': r[f'eye.{sd}'] = [(0, (0, 0, 0)), (.7, (.25, 0, .15)), (2.3, (.25, 0, .15)), (d, (0, 0, 0))]
    bone_clip(arm, 'think', r, dur=d)

human_hq.keep_origin = False
ASSETS = {'ka_human_hq': human_hq}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
