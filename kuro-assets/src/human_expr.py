"""Facial expressions for the HQ (MakeHuman-based) humans: shape keys on the skin from MakeHuman CC0 expression-unit targets
(third_party/makehuman/expr_*.target), brows follow the skin, and six expression clips that combine the shape keys with
jaw / head / lid bones: smile, laugh, angry, shout, sad, surprised.  Called after a_human_hq3.human_hq3(rt) has built the person."""
import bpy, math
import numpy as np
from mathutils import kdtree
import mhbase as MH
from rig import bone_clip

KEYS = {
    'smile': [('mouth-retraction', 1.05), ('mouth-elevation', 1.25), ('eye-left-slit', .45), ('eye-right-slit', .45), ('nose-left-elevation', .15), ('nose-right-elevation', .15), ('eyebrows-left-extern-up', .2)],
    'angry': [('eyebrows-left-down', 1.6), ('eyebrows-right-down', 1.6), ('mouth-compression', .6), ('nose-left-elevation', .55), ('nose-right-elevation', .55)],
    'sad': [('eyebrows-left-inner-up', 1.6), ('eyebrows-right-inner-up', 1.6), ('mouth-depression-retraction', .7), ('mouth-depression', 1.0)],
    'surprised': [('eyebrows-left-up', 1.8), ('eyebrows-right-up', 1.8), ('eye-left-opened-up', .45), ('eye-right-opened-up', .45)],
}
ARM_DN = .5
import os
JS = float(os.environ.get('JAW_SIGN', -1))
def J(v): return [(t, (JS * a[0], a[1], a[2])) for t, a in v]
def MR(v): return (v[0], -v[1], -v[2])
def base(d, arms=ARM_DN, fing=.14):
    r = {'upper_arm.L': [(0, (.05, 0, -arms)), (d, (.05, 0, -arms))], 'upper_arm.R': [(0, MR((.05, 0, -arms))), (d, MR((.05, 0, -arms)))],
         'forearm.L': [(0, (.18, 0, 0)), (d, (.18, 0, 0))], 'forearm.R': [(0, (.18, 0, 0)), (d, (.18, 0, 0))]}
    for sd in 'LR':
        for k, n in enumerate(('index', 'middle', 'ring', 'pinky')):
            for i in (1, 2, 3): r[f'f_{n}{i}.{sd}'] = [(0, (fing * (1 + .15 * k), 0, 0)), (d, (fing * (1 + .15 * k), 0, 0))]
        r[f'f_thumb1.{sd}'] = [(0, (.1, 0, 0)), (d, (.1, 0, 0))]
    return r
def blink(d, times, a=-.62):
    ks = [(0, (0, 0, 0))]
    for t in times: ks += [(t - .06, (0, 0, 0)), (t, (a, 0, 0)), (t + .08, (0, 0, 0))]
    return ks + [(d, (0, 0, 0))]
def hold(d, v): return [(0, v), (d, v)]
def ramp(d, v, t_in=.35, t_out=None):
    t_out = t_out or d - .35
    return [(0, (0, 0, 0)), (t_in, v), (t_out, v), (d, (0, 0, 0))]

def add_expressions(rt, mix):
    body = next(o for o in rt.children_recursive if o.type == 'MESH' and o.name.startswith('mh_body'))
    arm = next(o for o in rt.children_recursive if o.type == 'ARMATURE')
    Bv, _, _, s = MH.morphed(mix or MH.MIX)
    me = body.data; nv = len(me.vertices)
    P = np.array([v.co[:] for v in me.vertices])
    # match final skin vertices to MakeHuman base vertices by position (the skin was subdivided / cut after creation)
    allidx = sorted(set(int(i) for name in {u for units in KEYS.values() for u, _ in units} for i in MH.target('expr_' + name)[0]))
    kd0 = kdtree.KDTree(len(allidx))
    for j, i in enumerate(allidx): kd0.insert(Bv[i], j)
    kd0.balance()
    near = []
    for i, p in enumerate(P):
        if p[2] < 1.35: continue
        hits = kd0.find_n(p, 3)
        if hits and hits[0][2] < .004:
            w = np.array([1 / (h[2] + 1e-4) for h in hits]); w /= w.sum()
            near.append((i, [allidx[h[1]] for h in hits], w))
    A0 = Bv[allidx]
    E = np.zeros(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2)
    deg = np.bincount(E.ravel(), minlength=nv).astype(float); head = P[:, 2] > 1.4
    print('EXPR matched verts', len(near))
    def delta(units):
        full = np.zeros((len(Bv), 3))
        for name, w in units:
            ti, td = MH.target('expr_' + name)
            full[ti] += w * s * np.stack([td[:, 0], -td[:, 2], td[:, 1]], 1)
        D = np.zeros((nv, 3))
        for i, js, w in near: D[i] = (full[js] * w[:, None]).sum(0)
        for _ in range(8):                      # smooth the field so subdivided skin follows without zig-zags
            acc = np.zeros_like(D); np.add.at(acc, E[:, 0], D[E[:, 1]]); np.add.at(acc, E[:, 1], D[E[:, 0]])
            D = np.where(head[:, None], .4 * D + .6 * acc / np.maximum(deg, 1)[:, None], D)
        return D
    if not me.shape_keys: body.shape_key_add(name='Basis', from_mix=False)
    deltas = {}
    for key, units in KEYS.items():
        D = delta(units); deltas[key] = D
        kb = body.shape_key_add(name=key, from_mix=False)
        kb.data.foreach_set('co', (P + D).astype(np.float32).ravel())
    # brows / lashes / face cards: follow the nearest skin vertex
    kd = kdtree.KDTree(nv)
    for i, p in enumerate(P): kd.insert(p, i)
    kd.balance()
    followers = [o for o in rt.children_recursive if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0] in ('HQ_Brow',)]
    for o in followers:
        Q = np.array([v.co[:] for v in o.data.vertices])
        near = np.array([kd.find(q)[1] for q in Q])
        o.shape_key_add(name='Basis', from_mix=False)
        for key in KEYS:
            kb = o.shape_key_add(name=key, from_mix=False); kb.data.foreach_set('co', (Q + deltas[key][near]).astype(np.float32).ravel())
    meshes = [body] + followers
    # control bones (non-deforming, under the head) drive the shape keys; glTF bakes the drivers into each clip
    import bpy as _b
    for o in _b.context.selected_objects: o.select_set(False)
    _b.context.view_layer.objects.active = arm; arm.select_set(True)
    _b.ops.object.mode_set(mode='EDIT')
    hb = arm.data.edit_bones['head']
    for key in KEYS:
        eb = arm.data.edit_bones.new('fx_' + key); eb.head = hb.tail; eb.tail = hb.tail + (hb.tail - hb.head).normalized() * .03
        eb.parent = hb; eb.use_deform = False
    _b.ops.object.mode_set(mode='OBJECT')
    for o in meshes:
        for kb in o.data.shape_keys.key_blocks[1:]:
            fc = kb.driver_add('value'); dr = fc.driver; dr.type = 'SCRIPTED'
            var = dr.variables.new(); var.name = 'v'; var.type = 'TRANSFORMS'
            t = var.targets[0]; t.id = arm; t.bone_target = 'fx_' + kb.name; t.transform_type = 'LOC_Y'; t.transform_space = 'LOCAL_SPACE'
            dr.expression = 'v*10'
    def sk(d, v, t_in=.35, t_out=None):
        t_out = t_out or d - .35
        return [(0, 0), (t_in, v), (t_out, v), (d, 0)]
    def clip(name, r, d, shapes):
        loc = {'fx_' + k: [(t, (0, v * .1, 0)) for t, v in keys] for k, keys in shapes.items()}
        bone_clip(arm, name, r, loc, dur=d)
    # smile
    d = 2.5; r = base(d); r.update({'head': ramp(d, (-.04, 0, .06)), 'lid.L': blink(d, [1.6]), 'lid.R': blink(d, [1.6]), 'jaw': J(ramp(d, (.04, 0, 0)))})
    clip('smile', r, d, {'smile': sk(d, 1.0)})
    # laugh
    d = 2.0; r = base(d); jaw = [(0, (0, 0, 0))]
    for i in range(7): t = .25 + i * .2; jaw += [(t, (.26, 0, 0)), (t + .1, (.12, 0, 0))]
    jaw.append((d, (0, 0, 0)))
    r.update({'jaw': J(jaw), 'head': ramp(d, (-.22, 0, 0), .3), 'neck': ramp(d, (-.08, 0, 0), .3), 'chest': [(0, (0, 0, 0))] + [(.25 + i * .2, (.03 * (i % 2), 0, 0)) for i in range(7)] + [(d, (0, 0, 0))]})
    clip('laugh', r, d, {'smile': sk(d, 1.0, .2)})
    # angry
    d = 2.5; r = base(d, fing=.5); r.update({'head': ramp(d, (.1, 0, 0)), 'neck': ramp(d, (.06, 0, 0)), 'chest': ramp(d, (.04, 0, 0))})
    clip('angry', r, d, {'angry': sk(d, 1.0, .25)})
    # shout
    d = 1.8; r = base(d, fing=.7)
    r.update({'jaw': J([(0, (0, 0, 0)), (.2, (.42, 0, 0)), (1.2, (.36, 0, 0)), (1.5, (.42, 0, 0)), (d, (0, 0, 0))]), 'head': ramp(d, (-.12, 0, 0), .2), 'neck': ramp(d, (.12, 0, 0), .2),
              'chest': ramp(d, (.06, 0, 0), .2)})
    clip('shout', r, d, {'angry': sk(d, .9, .2)})
    # sad
    d = 3.5; r = base(d); r.update({'head': ramp(d, (.28, 0, .05), .8), 'neck': ramp(d, (.12, 0, 0), .8), 'chest': ramp(d, (.08, 0, 0), .8), 'lid.L': ramp(d, (-.1, 0, 0), .8), 'lid.R': ramp(d, (-.1, 0, 0), .8)})
    clip('sad', r, d, {'sad': sk(d, 1.0, .8)})
    # surprised
    d = 2.0; r = base(d, fing=.05)
    r.update({'jaw': J(ramp(d, (.24, 0, 0), .15)), 'head': ramp(d, (-.1, 0, 0), .15), 'chest': ramp(d, (-.06, 0, 0), .15),
              'upper_arm.L': [(0, (.05, 0, -ARM_DN)), (.2, (.3, 0, -ARM_DN + .15)), (1.6, (.3, 0, -ARM_DN + .15)), (d, (.05, 0, -ARM_DN))],
              'upper_arm.R': [(0, MR((.05, 0, -ARM_DN))), (.2, MR((.3, 0, -ARM_DN + .15))), (1.6, MR((.3, 0, -ARM_DN + .15))), (d, MR((.05, 0, -ARM_DN)))]})
    clip('surprised', r, d, {'surprised': sk(d, 1.0, .15)})
