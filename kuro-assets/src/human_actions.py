"""Drama action clips for the HQ humans, posed with an IK solve and baked to bone rotations:
phone (hand to ear, talking), drink (cup to mouth), slap (backhand swing), point (points ahead), arms_crossed, cry (hands over face),
shock (hands to head), clap.  Called after the base clips and expressions exist (a_human_hq3.human_hq3)."""
import bpy, math
PI_ = math.pi
import numpy as np
from mathutils import Vector, Matrix
from rig import bone_clip

ARM_DN = .5
def MR(v): return (v[0], -v[1], -v[2])
BASE_ARM = {'upper_arm.L': (.05, 0, -ARM_DN), 'upper_arm.R': MR((.05, 0, -ARM_DN)), 'forearm.L': (.18, 0, 0), 'forearm.R': (.18, 0, 0)}
FING = ('index', 'middle', 'ring', 'pinky')

def ground_clip(arm, act, fps=30, report=None, passes=3):
    """keep the shoe soles on the floor at every frame of an in-place clip with deep knee bends (otherwise the body
    floats or sinks): the deformed shoe meshes are measured and the hips are keyed up or down at every frame.
    With report, print how fast the planted foot moves back = the speed to move the root at."""
    ad = arm.animation_data; sc = bpy.context.scene
    shoes = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0]
             and o.data.materials[0].name.split('.')[0] in ('HQ_Sneaker', 'HQ_Sole', 'HQ_Shoe', 'HQ_DressShoe')
             and any(m.type == 'ARMATURE' for m in o.modifiers)]
    if not shoes: return
    def low():
        dg = bpy.context.evaluated_depsgraph_get(); m = 9.0; ys = None
        for o in shoes:
            e = o.evaluated_get(dg); me = e.to_mesh()
            n = len(me.vertices)
            if n:
                P = np.zeros(n * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
                M = np.array(o.matrix_world); P = P @ M[:3, :3].T + M[:3, 3]
                i = int(np.argmin(P[:, 2]))
                if P[i, 2] < m: m = P[i, 2]; ys = (o.name, P[i, 1])
            e.to_mesh_clear()
        return m, ys
    for pb in arm.pose.bones: pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)
    ad.action = None; bpy.context.view_layer.update()
    rest_min = low()[0]
    ad.action = act
    def all_fc(a):
        if hasattr(a, 'fcurves'): return list(a.fcurves)
        out = []
        for ly in a.layers:
            for st in ly.strips:
                for cb in st.channelbags: out += list(cb.fcurves)
        return out
    fc = [f for f in all_fc(act) if f.data_path == 'pose.bones["hips"].location' and f.array_index == 1]
    if not fc: ad.action = None; return
    fc = fc[0]
    f0, f1 = int(round(act.frame_range[0])), int(round(act.frame_range[1]))
    for _ in range(passes):
        corr = {}
        for f in range(f0, f1 + 1):
            sc.frame_set(f); corr[f] = rest_min - low()[0]
        for f, d in corr.items():
            v = fc.evaluate(f) + d
            kp = fc.keyframe_points.insert(f, v)
            if kp is not None: kp.interpolation = 'LINEAR'
        fc.update()
    err = []
    for f in range(f0, f1 + 1):
        sc.frame_set(f); err.append(abs(low()[0] - rest_min))
    print('GROUND', act.name, 'max sole error m', round(float(max(err)), 4))
    if report:
        ys = []
        for f in range(f0, f1 + 1):
            sc.frame_set(f); ys.append(low()[1])
        v = [abs(b[1] - a[1]) * fps for a, b in zip(ys, ys[1:]) if a and b and a[0] == b[0]]
        print(f'{report}_SPEED m/s', round(float(np.median(v)), 2) if v else None)
    ad.action = None

def add_grips(arm):
    """non-deforming grip.L / grip.R bones in the palm (children of the hands) so props can be parented to a hand"""
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active = arm; arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.data.edit_bones
    for s in 'LR':
        h = eb[f'hand.{s}']; f1 = eb[f'f_middle1.{s}'].head if f'f_middle1.{s}' in eb else h.tail
        c = h.head + (f1 - h.head) * .55
        g = eb.new(f'grip.{s}'); g.head = c; g.tail = c + (f1 - h.head).normalized() * .05; g.parent = h; g.use_deform = False
    bpy.ops.object.mode_set(mode='OBJECT')

def add_actions(rt):
    arm = next(o for o in rt.children_recursive if o.type == 'ARMATURE')
    bones = arm.data.bones
    H = lambda n: np.array(bones[n].head_local); Tl = lambda n: np.array(bones[n].tail_local)
    eyeR = H('eye.R'); eyeL = H('eye.L'); eye = (eyeL + eyeR) / 2
    sh = {s: H(f'upper_arm.{s}') for s in 'LR'}
    # IK rig
    for o in bpy.context.selected_objects: o.select_set(False)
    tg, pl = {}, {}
    for s in 'LR':
        for d, nm in ((tg, 'tgt'), (pl, 'pole')):
            e = bpy.data.objects.new(f'ik_{nm}_{s}', None); bpy.context.scene.collection.objects.link(e); d[s] = e
        c = arm.pose.bones[f'forearm.{s}'].constraints.new('IK')
        c.target = tg[s]; c.pole_target = pl[s]; c.chain_count = 2; c.use_tail = True
    ltg, lpl = {}, {}
    for s in 'LR':
        for d, nm in ((ltg, 'ltgt'), (lpl, 'lpole')):
            e = bpy.data.objects.new(f'ik_{nm}_{s}', None); bpy.context.scene.collection.objects.link(e); d[s] = e
        c = arm.pose.bones[f'shin.{s}'].constraints.new('IK')
        c.target = ltg[s]; c.pole_target = lpl[s]; c.chain_count = 2; c.use_tail = True; c.influence = 0
    for pb in arm.pose.bones: pb.rotation_mode = 'XYZ'
    def reset():
        for pb in arm.pose.bones: pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    def world(v): return arm.matrix_world @ Vector(tuple(v))
    # calibrate pole angles so the solve keeps the rest arm when the target sits on the rest wrist
    for s in 'LR':
        c = arm.pose.bones[f'forearm.{s}'].constraints['IK']
        el = H(f'forearm.{s}'); wr = H(f'hand.{s}'); mid = (sh[s] + wr) / 2; dv = el - mid; dv /= np.linalg.norm(dv) + 1e-9
        tg[s].location = world(wr); pl[s].location = world(el + dv * .4)
        best = None
        for k in range(-36, 36):
            c.pole_angle = k * math.pi / 36; bpy.context.view_layer.update()
            e = np.array(arm.pose.bones[f'forearm.{s}'].head); err = np.linalg.norm(e - el)
            if best is None or err < best[0]: best = (err, c.pole_angle)
        c.pole_angle = best[1]; c.influence = 1
    for s in 'LR':
        c = arm.pose.bones[f'shin.{s}'].constraints['IK']; c.influence = 1
        kn = H(f'shin.{s}'); an = H(f'foot.{s}'); hp = H(f'thigh.{s}')
        ltg[s].location = world(an); lpl[s].location = world(kn + np.array([0, -.5, 0]))
        best = None
        for k in range(-36, 36):
            c.pole_angle = k * math.pi / 36; bpy.context.view_layer.update()
            e = np.array(arm.pose.bones[f'shin.{s}'].head); err = np.linalg.norm(e - kn)
            if best is None or err < best[0]: best = (err, c.pole_angle)
        c.pole_angle = best[1]; c.influence = 0
    hips_rest = arm.data.bones['hips'].matrix_local.to_3x3()
    def pose(spec):
        """spec: {'L'/'R': wrist position (armature space) or None, 'pL'/'pR': pole position, 'rot': {bone: euler}} -> {bone: euler}"""
        reset()
        for b, v in spec.get('rot', {}).items(): arm.pose.bones[b].rotation_euler = v
        if 'drop' in spec:                                   # world-space hips offset -> hips local location
            arm.pose.bones['hips'].location = hips_rest.inverted() @ Vector(spec['drop'])
        if 'hips_local' in spec: arm.pose.bones['hips'].location = spec['hips_local']
        for s in 'LR':
            c = arm.pose.bones[f'shin.{s}'].constraints['IK']
            if spec.get('F' + s) is None: c.influence = 0
            else:
                c.influence = 1; ltg[s].location = world(spec['F' + s])
                lpl[s].location = world(spec.get('k' + s, ((1 if s == 'L' else -1) * .1, -1.0, .5)))
        for s in 'LR':
            c = arm.pose.bones[f'forearm.{s}'].constraints['IK']
            if spec.get(s) is None:
                c.influence = 0
                for b in ('upper_arm', 'forearm'): arm.pose.bones[f'{b}.{s}'].rotation_euler = spec.get('rot', {}).get(f'{b}.{s}', BASE_ARM[f'{b}.{s}'])
            else:
                c.influence = 1; tg[s].location = world(spec[s])
                sx = 1 if s == 'L' else -1
                pl[s].location = world(spec.get('p' + s, (sx * .6, .25, 1.05)))
        bpy.context.view_layer.update()
        if spec.get('wrap'):
            wrap_hands(spec)
        out = dict(spec.get('rot', {}))
        for s in 'LR':
            if spec.get('wrap') and f'hand.{s}' in WRAPPED: out[f'hand.{s}'] = WRAPPED[f'hand.{s}']
        if 'drop' in spec or 'hips_local' in spec: out['__hips_loc'] = tuple(arm.pose.bones['hips'].location)
        for s in 'LR':
            if spec.get('F' + s) is None: continue
            for b in ('thigh', 'shin'):
                pb = arm.pose.bones[f'{b}.{s}']
                m = arm.convert_space(pose_bone=pb, matrix=pb.matrix, from_space='POSE', to_space='LOCAL')
                out[f'{b}.{s}'] = tuple(m.to_euler('XYZ'))
        for s in 'LR':
            if spec.get(s) is None:
                for b in ('upper_arm', 'forearm'): out[f'{b}.{s}'] = arm.pose.bones[f'{b}.{s}'].rotation_euler[:]
                continue
            for b in ('upper_arm', 'forearm'):
                pb = arm.pose.bones[f'{b}.{s}']
                m = arm.convert_space(pose_bone=pb, matrix=pb.matrix, from_space='POSE', to_space='LOCAL')
                out[f'{b}.{s}'] = tuple(m.to_euler('XYZ'))
        return out
    WRAPPED = {}
    def wrap_hands(spec):
        """crossed arms: turn each hand (roll + bend) so the palm and curled fingers rest on the opposite upper arm,
        and slide the wrist targets so the palm reaches it"""
        WRAPPED.clear()
        tipb = {s: f'f_middle3.{s}' if f'f_middle3.{s}' in arm.pose.bones else f'f_middle1.{s}' for s in 'LR'}
        def ua_seg(o):
            pb = arm.pose.bones[f'upper_arm.{o}']; return np.array(pb.head), np.array(pb.tail)
        def dist_seg(p, a, b):
            ab = b - a; t = np.clip((p - a) @ ab / (ab @ ab), 0, 1); return np.linalg.norm(p - (a + t * ab)), a + t * ab
        R_ARM = spec.get('arm_r', .045)
        for it in range(3):
            for s in 'LR':
                o = 'R' if s == 'L' else 'L'
                a, b = ua_seg(o)
                wr = np.array(arm.pose.bones[f'hand.{s}'].head)
                d, c = dist_seg(wr, a + .45 * (b - a), a + .85 * (b - a))
                want = spec.get('palm', .075) + R_ARM
                if abs(d - want) > .004:
                    dirv = (wr - c) / (d + 1e-9); new = c + dirv * want
                    arm.pose.bones[f'hand.{s}'].rotation_euler = (0, 0, 0)
                    tg[s].location = world(new); bpy.context.view_layer.update()
        for s in 'LR':
            o = 'R' if s == 'L' else 'L'
            a, b = ua_seg(o); pb = arm.pose.bones[f'hand.{s}']
            wr = np.array(pb.head)
            best = None
            for rx in np.linspace(-1.0, 1.0, 7):
                for rz in np.linspace(-1.2, 1.2, 9):
                    for ry in (-.7, 0, .7):
                        pb.rotation_euler = (rx, ry, rz); bpy.context.view_layer.update()
                        tip = np.array(arm.pose.bones[tipb[s]].tail); kn = np.array(arm.pose.bones[tipb[s]].head)
                        dt, _ = dist_seg(tip, a, b); dk, _ = dist_seg(kn, a, b)
                        err = abs(dt - R_ARM * .7) + .6 * abs(dk - R_ARM * 1.15) + .02 * (abs(rx) + abs(rz))
                        if dt < R_ARM * .45: err += .05
                        if best is None or err < best[0]: best = (err, (rx, ry, rz))
            pb.rotation_euler = best[1]; WRAPPED[f'hand.{s}'] = best[1]
        bpy.context.view_layer.update()
    def fingers(curl, side='LR', index=None, thumb=.1):
        r = {}
        for s in side:
            for k, n in enumerate(FING):
                c = index if (n == 'index' and index is not None) else curl * (1 + .15 * k)
                for i in (1, 2, 3): r[f'f_{n}{i}.{s}'] = (c, 0, 0)
            r[f'f_thumb1.{s}'] = (thumb, 0, 0)
        return r
    def bake(name, keys, d, loc=None):
        poses = [(t, pose(sp)) for t, sp in keys]
        if any('__hips_loc' in p for _, p in poses):
            loc = dict(loc or {}); loc['hips'] = [(t, p.get('__hips_loc', (0, 0, 0))) for t, p in poses]
            for _, p in poses: p.pop('__hips_loc', None)
        names = set(); [names.update(p.keys()) for _, p in poses]
        rot = {}
        for n in names:
            rot[n] = [(t, p.get(n, BASE_ARM.get(n, (0, 0, 0)))) for t, p in poses]
        base_f = fingers(.14)
        for n, v in base_f.items():
            if n not in rot: rot[n] = [(0, v), (d, v)]
        bone_clip(arm, name, rot, loc, dur=d, cyclic=False)
    REST = {}
    ear = {s: eye + np.array([(1 if s == 'L' else -1) * .085, .07, -.02]) for s in 'LR'}
    mouth = eye + np.array([0, -.02, -.075])
    F = fingers
    # phone (3 s): right hand to the ear, talking
    wr = ear['R'] + np.array([-.025, -.055, -.065])
    jaw = [(0, (0, 0, 0))] + [(.6 + .17 * i, ((.12 if i % 2 else .02), 0, 0)) for i in range(13)] + [(3.0, (0, 0, 0))]
    bake('phone', [(0, {}), (.5, {'R': wr, 'pR': (-.45, -.05, 1.15), 'rot': {**F(.9, 'R', thumb=.5), 'head': (0, 0, -.12)}}),
                   (3.0, {'R': wr, 'pR': (-.45, -.05, 1.15), 'rot': {**F(.9, 'R', thumb=.5), 'head': (0, 0, -.12)}})], 3.0, None)
    # drink (3 s)
    cup = mouth + np.array([-.035, -.09, -.085])
    chest_f = np.array([-.14, -.27, 1.22])
    bake('drink', [(0, {}), (.6, {'R': chest_f, 'pR': (-.45, .1, 1.0), 'rot': F(.8, 'R', thumb=.5)}),
                   (1.1, {'R': cup, 'pR': (-.45, .0, 1.1), 'rot': {**F(.8, 'R', thumb=.5), 'head': (-.18, 0, 0), 'neck': (-.08, 0, 0)}}),
                   (1.9, {'R': cup, 'pR': (-.45, .0, 1.1), 'rot': {**F(.8, 'R', thumb=.5), 'head': (-.18, 0, 0), 'neck': (-.08, 0, 0)}}),
                   (2.4, {'R': chest_f, 'pR': (-.45, .1, 1.0), 'rot': F(.8, 'R', thumb=.5)}), (3.0, {})], 3.0)
    # slap (1.4 s): wind up, swing across, recover
    bake('slap', [(0, {}), (.35, {'R': (-.6, .22, 1.42), 'pR': (-.35, .5, 1.1), 'rot': {**F(.05, 'R'), 'chest': (0, 0, -.18)}}),
                  (.52, {'R': (.12, -.48, 1.55), 'pR': (-.3, -.4, 1.5), 'rot': {**F(.05, 'R'), 'chest': (0, 0, .2)}}),
                  (.7, {'R': (.22, -.36, 1.38), 'pR': (-.2, -.3, 1.4), 'rot': {**F(.1, 'R'), 'chest': (0, 0, .24)}}), (1.4, {})], 1.4)
    # point (2 s)
    pt = np.array([-.24, -.56, 1.4])
    bake('point', [(0, {}), (.4, {'R': pt, 'pR': (-.5, 0, 1.2), 'rot': {**F(1.3, 'R', index=0, thumb=.6), 'head': (0, 0, -.05)}}),
                   (1.6, {'R': pt, 'pR': (-.5, 0, 1.2), 'rot': {**F(1.3, 'R', index=0, thumb=.6), 'head': (0, 0, -.05)}}), (2.0, {})], 2.0)
    # arms crossed (3 s, holds)
    ac = {'L': (-.12, -.155, 1.145), 'R': (.12, -.195, 1.225), 'pL': (.5, -.3, 1.0), 'pR': (-.5, -.35, 1.08), 'wrap': True,
          'rot': {**F(.62), 'head': (-.04, 0, 0)}}
    bake('arms_crossed', [(0, {}), (.6, ac), (3.0, ac)], 3.0)
    # cry (3.5 s): hands over the face, head down, sad face
    cr = {'L': mouth + np.array([.07, -.1, -.03]), 'R': mouth + np.array([-.07, -.1, -.03]), 'pL': (.4, -.1, 1.1), 'pR': (-.4, -.1, 1.1),
          'rot': {**F(.25), 'head': (.3, 0, 0), 'neck': (.12, 0, 0), 'chest': (.1, 0, 0)}}
    cr2 = dict(cr); cr2['rot'] = {**F(.25), 'head': (.36, 0, 0), 'neck': (.12, 0, 0), 'chest': (.14, 0, 0)}
    loc = {'fx_sad': [(0, (0, 0, 0)), (.6, (0, .1, 0)), (3.1, (0, .1, 0)), (3.5, (0, 0, 0))]} if 'fx_sad' in arm.pose.bones else None
    bake('cry', [(0, {}), (.6, cr), (1.2, cr2), (1.8, cr), (2.4, cr2), (3.0, cr), (3.5, {})], 3.5, loc)
    # shock (2 s): hands to the head
    sk = {'L': eye + np.array([.14, .05, .035]), 'R': eye + np.array([-.14, .05, .035]), 'pL': (.55, .05, 1.5), 'pR': (-.55, .05, 1.5),
          'rot': {**F(.2), 'head': (-.1, 0, 0), 'chest': (-.05, 0, 0)}}
    loc = {'fx_surprised': [(0, (0, 0, 0)), (.25, (0, .1, 0)), (1.7, (0, .1, 0)), (2.0, (0, 0, 0))]} if 'fx_surprised' in arm.pose.bones else None
    bake('shock', [(0, {}), (.3, sk), (1.7, sk), (2.0, {})], 2.0, loc)
    # clap (2 s)
    o_ = {'L': (.16, -.3, 1.25), 'R': (-.16, -.3, 1.25), 'pL': (.5, 0, 1.0), 'pR': (-.5, 0, 1.0), 'rot': F(.1)}
    c_ = {'L': (.025, -.32, 1.26), 'R': (-.025, -.32, 1.26), 'pL': (.5, 0, 1.0), 'pR': (-.5, 0, 1.0), 'rot': F(.1)}
    ks = [(0, {})] + [(.3 + .25 * i, c_ if i % 2 else o_) for i in range(7)] + [(2.0, {})]
    bake('clap', ks, 2.0)
    # kneel and beg (4 s): drop to both knees, hands pressed together, bowing
    kz = .5 - H('hips')[2]
    kn = {'drop': (0, 0, kz + .02), 'FL': (.1, .36, .085), 'FR': (-.1, .36, .085), 'kL': (.12, -1, .1), 'kR': (-.12, -1, .1)}
    def kspec(bow, z_hands):
        sp = dict(kn); sp.update({'L': (.03, -.27, z_hands), 'R': (-.03, -.27, z_hands), 'pL': (.5, .1, .5), 'pR': (-.5, .1, .5),
                                  'rot': {**F(.05), 'spine': (bow * .5, 0, 0), 'chest': (bow * .4, 0, 0), 'head': (bow * .6, 0, 0),
                                          'foot.L': (1.0, 0, 0), 'foot.R': (1.0, 0, 0)}})
        return sp
    hz = 1.21 + kz
    bake('kneel', [(0, {}), (.9, kspec(.05, hz)), (1.6, kspec(.35, hz - .08)), (2.2, kspec(.1, hz)), (2.8, kspec(.38, hz - .08)), (3.4, kspec(.1, hz)), (4.0, kspec(.1, hz))], 4.0)
    # bow (2.6 s): polite 90-degree insa, hands together in front
    def bspec(e):
        return {'L': (.04, -.18 - .3 * e, 1.0 - .2 * e), 'R': (-.04, -.18 - .3 * e, 1.0 - .2 * e), 'pL': (.5, .2, .9), 'pR': (-.5, .2, .9),
                'rot': {**F(.15), 'spine': (.55 * e, 0, 0), 'chest': (.5 * e, 0, 0), 'neck': (.1 * e, 0, 0)}}
    bake('bow', [(0, {}), (.4, bspec(.3)), (.9, bspec(1)), (1.7, bspec(1)), (2.2, bspec(.3)), (2.6, {})], 2.6)
    # punch (1.2 s): right straight
    bake('punch', [(0, {}), (.3, {'R': (-.17, -.12, 1.38), 'pR': (-.5, .3, 1.0), 'L': (.14, -.18, 1.38), 'pL': (.5, .3, 1.0), 'rot': {**F(1.4, thumb=.8), 'chest': (0, 0, .18)}}),
                   (.45, {'R': (-.15, -.5, 1.4), 'pR': (-.55, .0, 1.1), 'L': (.14, -.18, 1.38), 'pL': (.5, .3, 1.0), 'rot': {**F(1.4, thumb=.8), 'chest': (0, 0, -.22)}}),
                   (.7, {'R': (-.17, -.12, 1.38), 'pR': (-.5, .3, 1.0), 'L': (.14, -.18, 1.38), 'pL': (.5, .3, 1.0), 'rot': {**F(1.4, thumb=.8), 'chest': (0, 0, .1)}}), (1.2, {})], 1.2)
    # lie on the back (3 s, holds): for beds, floors, hospital scenes
    lb = {'rot': {'hips': (-PI_ / 2, 0, 0), 'head': (.12, 0, 0), **F(.25)}, 'drop': (0, 0, .12 - H('hips')[2])}
    lb2 = {'rot': {'hips': (-PI_ / 2, 0, 0), 'head': (.12, 0, 0), 'chest': (-.03, 0, 0), **F(.25)}, 'drop': (0, 0, .12 - H('hips')[2])}
    bake('lie_back', [(0, lb), (1.5, lb2), (3.0, lb)], 3.0)
    # typing at a desk (4 s, seated like sit_idle: seat 0.45 m, keyboard at 0.74 m about 0.35 m in front)
    SEATP = {'thigh.L': (1.45, 0, .05), 'thigh.R': MR((1.45, 0, .05)), 'shin.L': (-1.5, 0, 0), 'shin.R': MR((-1.5, 0, 0)), 'foot.L': (.05, 0, 0), 'foot.R': MR((.05, 0, 0)),
             'spine': (.12, 0, 0), 'head': (.18, 0, 0)}
    seat_loc = (0, -.39, -.1)
    def tspec(k):
        fl = {}
        for s_ in 'LR':
            for q, n in enumerate(FING):
                c = .35 + (.35 if (q + k + (s_ == 'R')) % 3 == 0 else 0)
                for i in (1, 2, 3): fl[f'f_{n}{i}.{s_}'] = (c, 0, 0)
        return {'L': (.16, -.34, .77), 'R': (-.16, -.34, .77), 'pL': (.5, .1, .6), 'pR': (-.5, .1, .6), 'rot': {**SEATP, **fl}, 'hips_local': seat_loc}
    poses = []
    for k in range(9): poses.append((k * .5, tspec(k)))
    bake('type', poses, 4.0)
    # ---------------- comedy / chase clips (elevator shorts) ----------------
    from rig import cyc as _cyc
    SPR = .6
    def sprint_keys(d=SPR, t0=0.0, n_cyc=1):
        """exaggerated sprint, in place: big knee drive, heel to seat, pumping bent arms, forward lean"""
        def ph(vL, vR=None):
            vR = vR if vR is not None else [MR(v) for v in vL[2:] + vL[:2]]
            return vL, vR
        th = [(.8, 0, 0), (-.05, 0, 0), (-.75, 0, 0), (1.15, 0, 0)]
        sh = [(-.25, 0, 0), (-.28, 0, 0), (-.2, 0, 0), (-1.95, 0, 0)]
        ft = [(.15, 0, 0), (-.05, 0, 0), (-.6, 0, 0), (.3, 0, 0)]
        to = [(0, 0, 0), (0, 0, 0), (-.5, 0, 0), (0, 0, 0)]
        ua = [(-1.4, 0, -ARM_DN + .1), (-.15, 0, -ARM_DN + .14), (1.45, 0, -ARM_DN + .24), (-.15, 0, -ARM_DN + .14)]
        fa = [(1.15, 0, 0), (1.55, 0, 0), (1.8, 0, 0), (1.55, 0, 0)]
        def shift(v): return v[2:] + v[:2]
        keys = {}
        def put(b, vals):
            ks = keys.setdefault(b, [])
            for c in range(n_cyc):
                for i, v in enumerate(vals): ks.append((t0 + c * d + d * i / len(vals), v))
            ks.append((t0 + n_cyc * d, vals[0]))
        put('thigh.L', th); put('thigh.R', shift(th)); put('shin.L', sh); put('shin.R', shift(sh))
        put('foot.L', ft); put('foot.R', shift(ft)); put('toe.L', to); put('toe.R', shift(to))
        put('upper_arm.L', ua); put('upper_arm.R', [MR(v) for v in shift(ua)])
        put('forearm.L', fa); put('forearm.R', shift(fa))
        put('spine', [(.56, .12, 0), (.6, 0, 0), (.56, -.12, 0), (.6, 0, 0)])
        put('chest', [(.2, -.2, 0), (.2, 0, 0), (.2, .2, 0), (.2, 0, 0)])
        put('neck', [(-.14, .05, 0), (-.14, 0, 0), (-.14, -.05, 0), (-.14, 0, 0)])
        put('head', [(-.46, .06, 0), (-.48, 0, 0), (-.46, -.06, 0), (-.48, 0, 0)])
        put('hips', [(0, -.12, 0), (0, 0, 0), (0, .12, 0), (0, 0, 0)])
        for s_ in 'LR':
            for n in FING: put(f'f_{n}1.{s_}', [(1.2, 0, 0)] * 4); put(f'f_{n}2.{s_}', [(1.3, 0, 0)] * 4); put(f'f_{n}3.{s_}', [(1.0, 0, 0)] * 4)
            put(f'f_thumb1.{s_}', [(.6, 0, 0)] * 4)
        hipsloc = []
        for c in range(n_cyc):
            for i, v in enumerate([(0, -.04, 0), (0, .03, 0), (0, -.04, 0), (0, .03, 0)]): hipsloc.append((t0 + c * d + d * i / 4, v))
        hipsloc.append((t0 + n_cyc * d, (0, -.04, 0)))
        return keys, hipsloc
    k_, hl_ = sprint_keys()
    k_['lid.L'] = [(0, (0, 0, 0)), (SPR, (0, 0, 0))]; k_['lid.R'] = list(k_['lid.L'])
    act_sprint = bone_clip(arm, 'sprint', k_, {'hips': hl_}, dur=SPR)
    ground_clip(arm, act_sprint, report='SPRINT')
    # run and slam the brakes (2.4 s): two sprint strides, lean back with the front leg braced, arms flung forward, wobble, recover
    k_, hl_ = sprint_keys(SPR, 0.0, 2)
    brake = {'thigh.L': (.95, 0, 0), 'shin.L': (-.08, 0, 0), 'foot.L': (-.35, 0, 0), 'thigh.R': (-.35, 0, 0), 'shin.R': (-1.0, 0, 0), 'foot.R': (.2, 0, 0),
             'spine': (-.28, 0, 0), 'chest': (-.12, 0, 0), 'neck': (.12, 0, 0), 'head': (.18, 0, 0),
             'upper_arm.L': (1.35, 0, -ARM_DN + .45), 'upper_arm.R': MR((1.35, 0, -ARM_DN + .45)), 'forearm.L': (.35, 0, 0), 'forearm.R': (.35, 0, 0),
             'toe.L': (0, 0, 0), 'toe.R': (0, 0, 0), 'hips': (0, 0, 0)}
    wob = dict(brake); wob.update({'spine': (-.2, 0, 0), 'upper_arm.L': (1.6, 0, -ARM_DN + .65), 'upper_arm.R': MR((1.1, 0, -ARM_DN + .3)), 'chest': (-.06, .08, 0)})
    rest_ = {b: (0, 0, 0) for b in brake}
    rest_.update({'upper_arm.L': (.05, 0, -ARM_DN), 'upper_arm.R': MR((.05, 0, -ARM_DN)), 'forearm.L': (.18, 0, 0), 'forearm.R': (.18, 0, 0)})
    tb = 2 * SPR
    for b in brake:
        k_.setdefault(b, [(0, (0, 0, 0))])
        k_[b] = [kv for kv in k_[b] if kv[0] <= tb] + [(tb + .14, brake[b]), (tb + .45, wob[b]), (tb + .7, brake[b]), (2.4, rest_[b])]
    for s_ in 'LR':
        for n in FING:
            for i in (1, 2, 3): k_[f'f_{n}{i}.{s_}'] = [kv for kv in k_[f'f_{n}{i}.{s_}'] if kv[0] <= tb] + [(tb + .14, (.1, 0, 0)), (2.4, (.14 * (1 + .15 * FING.index(n)), 0, 0))]
        k_[f'f_thumb1.{s_}'] = [kv for kv in k_[f'f_thumb1.{s_}'] if kv[0] <= tb] + [(tb + .14, (.1, 0, 0)), (2.4, (.1, 0, 0))]
    hl_ = [kv for kv in hl_ if kv[0] <= tb] + [(tb + .14, (0, -.09, 0)), (tb + .45, (0, -.07, 0)), (tb + .7, (0, -.085, 0)), (2.4, (0, 0, 0))]
    k_['lid.L'] = [(0, (0, 0, 0)), (tb + .1, (0, 0, 0)), (tb + .18, (-.95, 0, 0)), (tb + .3, (0, 0, 0)), (2.4, (0, 0, 0))]; k_['lid.R'] = list(k_['lid.L'])
    act_rs = bone_clip(arm, 'run_stop', k_, {'hips': hl_}, dur=2.4, cyclic=False)
    ground_clip(arm, act_rs)
    # frantic button mashing (2 s, loops): right index jabs a wall panel 6 times a second, body leaning in
    btn = np.array([-.24, -.52, 1.24])
    lean = {**F(1.55, 'R', index=0, thumb=1.05), **F(.4, 'L'), 'chest': (.08, -.18, 0), 'spine': (.06, -.06, 0), 'head': (.12, -.32, 0), 'neck': (.06, -.1, 0)}
    ks = []
    for i in range(13):
        t = i * (2.0 / 12)
        jab = .0 if i % 2 == 0 else .045
        ks.append((t, {'R': tuple(btn + np.array([.015, .09 - jab, -.01])), 'pR': (-.7, .05, .85), 'L': (.19, -.06, .99), 'pL': (.6, .3, 1.1), 'rot': lean}))
    bake('button_mash', ks, 2.0)
    # trapped: panicky looking around (3 s, loops) - quick head and chest turns, hands up near the chest, a little hop
    hu = {'L': (.12, -.22, 1.28), 'R': (-.12, -.22, 1.28), 'pL': (.55, -.05, 1.0), 'pR': (-.55, -.05, 1.0)}
    looks = [(0, 0), (.35, .55), (.8, .5), (1.05, -.6), (1.6, -.55), (1.85, .25), (2.2, .3), (2.5, -.1), (3.0, 0)]
    ks = []
    for t, yv in looks:
        sp = dict(hu); sp['L'] = tuple(np.array(hu['L']) + np.array([0, 0, .02 * math.sin(t * 9)])); sp['R'] = tuple(np.array(hu['R']) + np.array([0, 0, .02 * math.cos(t * 9)]))
        sp['rot'] = {**F(.55), 'head': (-.05, yv, 0), 'neck': (0, yv * .4, 0), 'chest': (-.03, yv * .25, 0)}
        ks.append((t, sp))
    loc = {'hips': [(0, (0, 0, 0)), (1.0, (0, .025, 0)), (1.15, (0, 0, 0)), (2.0, (0, .02, 0)), (2.12, (0, 0, 0)), (3.0, (0, 0, 0))]}
    if 'fx_surprised' in arm.pose.bones: loc['fx_surprised'] = [(0, (0, .06, 0)), (3.0, (0, .06, 0))]
    bake('panic_look', ks, 3.0, loc)
    # shrug (1.6 s): shoulders up, forearms out with the palms up, head tilt
    sh_ = {'L': (.36, -.22, 1.2), 'R': (-.36, -.22, 1.2), 'pL': (.45, .3, .75), 'pR': (-.45, .3, .75),
           'rot': {**F(.12), 'shoulder.L': (0, 0, .5), 'shoulder.R': MR((0, 0, .5)), 'hand.L': (0, -1.1, 0), 'hand.R': MR((0, -1.1, 0)), 'head': (0, 0, .16), 'neck': (-.05, 0, 0)}}
    bake('shrug', [(0, {}), (.35, sh_), (1.05, sh_), (1.6, {})], 1.6)
    # blink (0.4 s) and eyes closed (2 s hold)
    bone_clip(arm, 'blink', {'lid.L': [(0, (0, 0, 0)), (.12, (-.95, 0, 0)), (.24, (0, 0, 0)), (.4, (0, 0, 0))], 'lid.R': [(0, (0, 0, 0)), (.12, (-.95, 0, 0)), (.24, (0, 0, 0)), (.4, (0, 0, 0))]}, dur=.4)
    bone_clip(arm, 'eyes_closed', {'lid.L': [(0, (0, 0, 0)), (.25, (-.95, 0, 0)), (2.0, (-.95, 0, 0))], 'lid.R': [(0, (0, 0, 0)), (.25, (-.95, 0, 0)), (2.0, (-.95, 0, 0))]}, dur=2.0, cyclic=False)
    # grip bones: palm point, oriented so a held object's +z points up and +y forward when the forearm is level at the chest
    hold = {}
    for s_, x in (('R', -.14), ('L', .14)):
        pose({s_: (x, -.27, 1.22), 'p' + s_: ((1 if s_ == 'L' else -1) * .45, .1, 1.0)})
        hold[s_] = arm.pose.bones[f'hand.{s_}'].matrix.copy()
    reset(); bpy.context.view_layer.update()
    D = Matrix(((-1, 0, 0), (0, -1, 0), (0, 0, 1))).transposed()        # columns x, y, z of the wanted grip frame
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active = arm; arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.data.edit_bones
    for s_ in 'LR':
        h = eb[f'hand.{s_}']; f1 = eb[f'f_middle1.{s_}'].head
        c = h.head + (f1 - h.head) * .6
        G = hold[s_].to_3x3().inverted() @ D                                # grip frame relative to the hand
        R = h.matrix.to_3x3() @ G
        g = eb.new(f'grip.{s_}'); g.head = c; g.tail = c + R.col[1] * .05; g.align_roll(R.col[2]); g.parent = h; g.use_deform = False
    bpy.ops.object.mode_set(mode='OBJECT')
    # clean up
    for s in 'LR':
        pbf = arm.pose.bones[f'forearm.{s}']; pbf.constraints.remove(pbf.constraints['IK'])
        bpy.data.objects.remove(tg[s]); bpy.data.objects.remove(pl[s])
        pbs = arm.pose.bones[f'shin.{s}']; pbs.constraints.remove(pbs.constraints['IK'])
        bpy.data.objects.remove(ltg[s]); bpy.data.objects.remove(lpl[s])
    reset()
