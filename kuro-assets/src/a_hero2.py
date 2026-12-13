"""Batch 19: sculpted hero pieces (metaball sculpting -> smooth mesh). Higher detail versions of the batch-9 skull / bust.
run: python3 a_hero2.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Euler

def M_bone(): return mat('BoneIvory', 0xe9e1cf, 0, .55, ntex='concrete_nrm.jpg', nstr=.25)
def M_marble(): return mat('MarbleHero', 0xffffff, 0, .32, tex='marble_white_col.jpg', rtex='marble_white_rgh.jpg', coat=.15)

def _modapply(ob, tp, **kw):
    m = ob.modifiers.new(tp.lower(), tp)
    for k, v in kw.items(): setattr(m, k, v)
    for o in bpy.context.view_layer.objects: o.select_set(False)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier=m.name)

def _prim(i, e, parent):
    tp, co, r, sz, rot, neg, st = e
    if tp == 'CAPSULE': axes = (sz[0] / 2 + r, r, r)
    elif sz: axes = (r * sz[0], r * sz[1], r * sz[2])
    else: axes = (r, r, r)
    ob = sphere(f'prim{i}', 1.0, co, None, parent, 32, 16, axes)
    if rot: ob.rotation_euler = rot
    return ob

def sculpt(name, elems, parent, m, res=.004, thr=None, smooth_lv=1, uv=None, smooth_it=12):
    """elems: (type, co, radius, size, rot, negative, stiffness) primitives (ellipsoids/balls/capsules).
    Positives are unioned by voxel remesh (blended), negatives subtracted, then remeshed + smoothed -> one sculpted surface."""
    tmp = bpy.data.objects.new(name + '_tmp', None); link(tmp)
    pos = [_prim(i, e, tmp) for i, e in enumerate(elems) if not e[5]]
    neg = [_prim(i + 1000, e, tmp) for i, e in enumerate(elems) if e[5]]
    bpy.context.view_layer.update()
    ob = join(name, pos, None)
    _modapply(ob, 'REMESH', mode='VOXEL', voxel_size=res)
    if neg:
        cut = join(name + '_cut', neg, None)
        _modapply(cut, 'REMESH', mode='VOXEL', voxel_size=res)
        boolean(ob, [cut])
        _modapply(ob, 'REMESH', mode='VOXEL', voxel_size=res)
    _modapply(ob, 'SMOOTH', factor=.6, iterations=smooth_it)
    _modapply(ob, 'DECIMATE', ratio=.5)
    bpy.data.objects.remove(tmp)
    ob.parent = parent
    if m: ob.data.materials.append(m)
    shade(ob, True, 70)
    if uv: uv_box(ob, uv)
    return ob

def B(co, r, neg=False, st=2.0): return ('BALL', co, r, None, None, neg, st)
def E(co, r, sz, rot=None, neg=False, st=2.0): return ('ELLIPSOID', co, r, sz, rot, neg, st)
def C(co, r, length, rot=None, neg=False, st=2.0): return ('CAPSULE', co, r, (length, 1, 1), rot, neg, st)

# ------------------------------------------------------------ anatomical skull (jaw 'talk' clip)
def skull_hero(rt):
    Bm = M_bone(); K = mat('SocketDark', 0x1a1410, 0, .9)
    S = 1.0
    el = [
        E((0, .015, .105), .085, (.86, 1.12, .9)),              # cranium vault
        E((0, -.035, .085), .07, (.92, .7, .82)),               # forehead / frontal bone
        E((0, .07, .07), .06, (.95, .8, .85)),                  # occiput
        E((0, -.07, .06), .03, (1.9, .6, .45)),                 # brow ridge
        E((0, -.07, .028), .035, (1.25, .85, 1.0)),             # maxilla / upper face
        E((.048, -.055, .036), .022, (1.0, 1.4, .8), (0, 0, .5)),   # cheekbones
        E((-.048, -.055, .036), .022, (1.0, 1.4, .8), (0, 0, -.5)),
        C((.06, -.02, .04), .012, .03, (0, 0, 1.4)),            # zygomatic arches
        C((-.06, -.02, .04), .012, .03, (0, 0, -1.4)),
        E((0, -.06, .012), .028, (1.15, .8, .45)),               # upper teeth ridge
        # negatives: eye sockets, nose, temple hollows
        E((.03, -.092, .058), .021, (1.2, 1.5, 1.1), None, True, 3.0),
        E((-.03, -.092, .058), .021, (1.2, 1.5, 1.1), None, True, 3.0),
        E((0, -.1, .032), .012, (1.0, 1.4, 1.8), None, True, 3.0),
        E((.07, -.01, .075), .02, (.6, 1.4, 1.0), None, True, 1.5),
        E((-.07, -.01, .075), .02, (.6, 1.4, 1.0), None, True, 1.5),
        E((0, .0, .0), .045, (1.3, 1.3, .6), None, True, 2.0),  # flatten the underside
    ]
    sk = sculpt('cranium', el, rt, Bm, .0035, uv=.15)
    for s in (-1, 1):
        sphere(f'socket_shade{s}', .021, (s * .03, -.068, .058), K, rt, 24, 12, (1.1, .6, 1.0))
    nz = extrude_shape('nasal_shade', [(-.009, 0), (.009, 0), (.003, .022), (0, .024), (-.003, .022)], .01, K, rt); nz.location = (0, -.088, .019)
    # upper teeth
    T = mat('Teeth', 0xf1ead8, 0, .35, coat=.3)
    for i in range(12):
        a = (i - 5.5) / 5.5 * 1.15; R = .03
        box(f'tooth_u{i}', (.0072 if abs(i - 5.5) < 2 else .008, .006, .011), (R * math.sin(a), -.058 - R * math.cos(a) * .85, -.003), T, rt, bev=.0022, rot=(0, 0, a))
    # mandible on a hinge (talk)
    jaw = bpy.data.objects.new('jaw', None); link(jaw, rt); jaw.location = (0, -.02, .015)
    jel = [E((0, -.05, -.025), .03, (1.3, .8, .6)),          # chin
           C((.035, -.025, -.018), .012, .03, (0, 0, 1.0)),  # body of mandible
           C((-.035, -.025, -.018), .012, .03, (0, 0, -1.0)),
           C((.05, .01, .002), .011, .02, (0, -1.3, 0)),     # rami up to the hinge
           C((-.05, .01, .002), .011, .02, (0, 1.3, 0)),
           E((0, -.045, -.01), .03, (1.1, .7, .5), None, True, 2.0)]
    sculpt('mandible', jel, jaw, Bm, .003, uv=.15)
    for i in range(12):
        a = (i - 5.5) / 5.5 * 1.1; R = .029
        box(f'tooth_l{i}', (.007, .0055, .01), (R * math.sin(a), -.043 - R * math.cos(a) * .85, -.002), T, jaw, bev=.002, rot=(0, 0, a))
    clip(jaw, 'talk', 'rotation_euler', [(0, (0, 0, 0)), (.15, (.18, 0, 0)), (.3, (.02, 0, 0)), (.42, (.22, 0, 0)), (.6, (0, 0, 0)), (.8, (.12, 0, 0)), (1.0, (0, 0, 0))])
    # cranial sutures (thin dark lines)
    D = mat('Suture', 0x8b7f68, 0, .8)

# ------------------------------------------------------------ philosopher bust on a plinth
def bust_hero(rt):
    Mm = M_marble()
    H0 = .34  # plinth top
    # plinth: square block + socle
    box('plinth', (.26, .26, .22), (0, 0, .11), Mm, rt, bev=.008, seg=3)
    box('plinth_cap', (.28, .28, .025), (0, 0, .2325), Mm, rt, bev=.006, seg=2)
    lathe('socle', [(0, .245), (.09, .245), (.09, .255), (.075, .27), (.055, .3), (.05, .33), (.06, H0), (0, H0)], (0, 0, 0), Mm, rt, 64)
    text('name_plate', 'KURO', .028, (0, -.141, .12), mat('MarbleEngrave', 0x8f8a80, 0, .6), rt, .0015)
    z = H0
    def A(c, ax, rot=None, neg=False): return E((c[0], c[1], z + c[2]), 1.0, ax, rot, neg)
    el = [
        A((0, 0, .11), (.13, .075, .1)),                                  # torso
        A((.045, -.03, .125), (.055, .03, .045)), A((-.045, -.03, .125), (.055, .03, .045)),   # pectorals
        A((.1, .0, .155), (.04, .045, .04)), A((-.1, .0, .155), (.04, .045, .04)),         # deltoids
        A((.06, -.01, .185), (.06, .04, .02), (0, .3, 0)), A((-.06, -.01, .185), (.06, .04, .02), (0, -.3, 0)),  # trapezius
        A((0, .0, .215), (.042, .048, .06), (.12, 0, 0)),                 # neck
        A((0, -.035, .175), (.014, .02, .01)),                            # sternal notch area
        A((0, .012, .335), (.07, .086, .088)),                            # cranium
        A((0, -.028, .29), (.054, .058, .06)),                            # jaw / face mass
        A((0, -.068, .336), (.046, .014, .012)),                          # brow
        A((0, -.084, .306), (.011, .02, .028), (.3, 0, 0)),               # nose ridge
        A((0, -.094, .288), (.0115, .011, .01)),                          # nose tip
        A((.011, -.087, .287), (.008, .008, .007)), A((-.011, -.087, .287), (.008, .008, .007)),  # nostril wings
        A((.034, -.066, .305), (.02, .016, .017)), A((-.034, -.066, .305), (.02, .016, .017)),    # cheekbones
        A((.068, .004, .312), (.008, .015, .024)), A((-.068, .004, .312), (.008, .015, .024)),    # ears
        A((.028, -.074, .321), (.0105, .008, .0085)), A((-.028, -.074, .321), (.0105, .008, .0085)),  # eyeballs
        A((0, -.084, .266), (.017, .008, .006)),                          # lower lip
        A((.028, -.083, .324), (.016, .014, .011), None, True), A((-.028, -.083, .324), (.016, .014, .011), None, True),  # eye sockets
        A((0, -.093, .273), (.02, .01, .0035), None, True),               # mouth line
    ]
    rnd = random.Random(3)
    # hair: curls sitting on the cranium surface, forehead and face kept clear
    for i in range(90):
        th = rnd.uniform(0, 2 * math.pi); ph = math.acos(rnd.uniform(-.15, 1))
        x, y, zz = .07 * math.sin(ph) * math.cos(th), .012 + .086 * math.sin(ph) * math.sin(th), .335 + .088 * math.cos(ph)
        if y < -.035 and zz < .392: continue
        if abs(x) > .055 and zz < .33 and y < .03: continue   # keep the ears / temples clear
        r = rnd.uniform(.011, .015)
        el.append(A((x * 1.04, y * 1.04, zz + .004), (r, r, r * .8)))
    # beard: curls over the jaw (front + lower half), mouth kept clear
    for i in range(80):
        th = rnd.uniform(math.pi * 1.05, math.pi * 1.95); ph = rnd.uniform(1.25, 2.6)
        x, y, zz = .056 * math.sin(ph) * math.cos(th), -.028 + .06 * math.sin(ph) * math.sin(th), .29 + .062 * math.cos(ph)
        if abs(x) < .022 and zz > .255: continue
        if zz > .3 and abs(x) < .045: continue
        r = rnd.uniform(.01, .014)
        el.append(A((x * 1.06, y * 1.06 - .004, zz - .006), (r, r, r * 1.1)))
    for sd in (-1, 1):   # moustache
        for k in range(4): el.append(A((sd * (.006 + k * .0085), -.09 + k * .004, .277 - k * .0045), (.008, .006, .006 - k * .0007), (0, sd * .4, 0)))
    head = sculpt('bust', el, rt, Mm, .0028, uv=.3, smooth_it=8)
    # classic rounded bust outline: intersect with a sphere, then cut the back flat
    ball = sphere('cut_ball', .2, (0, 0, z + .235), None, rt, 64, 32)
    boolean(head, [ball], 'INTERSECT')
    cut_b = box('cut_bottom', (.6, .4, .3), (0, 0, z - .15 + .02), None, rt)
    cut_back = box('cut_back', (.6, .2, .5), (0, .14, z + .05), None, rt, rot=(-.2, 0, 0))
    boolean(head, [cut_b, cut_back])
    cyl('bust_foot', .05, .025, (0, 0, z), Mm, rt, 48, r2=.04)

ASSETS = {'ka_skull_hero': skull_hero, 'ka_bust_hero': bust_hero}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
