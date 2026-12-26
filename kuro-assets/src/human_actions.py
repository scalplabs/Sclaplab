"""Drama action clips for the HQ humans, posed with an IK solve and baked to bone rotations:
phone (hand to ear, talking), drink (cup to mouth), slap (backhand swing), point (points ahead), arms_crossed, cry (hands over face),
shock (hands to head), clap.  Called after the base clips and expressions exist (a_human_hq3.human_hq3)."""
import bpy, math
import numpy as np
from mathutils import Vector, Matrix
from rig import bone_clip

ARM_DN = .5
def MR(v): return (v[0], -v[1], -v[2])
BASE_ARM = {'upper_arm.L': (.05, 0, -ARM_DN), 'upper_arm.R': MR((.05, 0, -ARM_DN)), 'forearm.L': (.18, 0, 0), 'forearm.R': (.18, 0, 0)}
FING = ('index', 'middle', 'ring', 'pinky')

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
        c.pole_angle = best[1]
    def pose(spec):
        """spec: {'L'/'R': wrist position (armature space) or None, 'pL'/'pR': pole position, 'rot': {bone: euler}} -> {bone: euler}"""
        reset()
        for b, v in spec.get('rot', {}).items(): arm.pose.bones[b].rotation_euler = v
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
        out = dict(spec.get('rot', {}))
        for s in 'LR':
            if spec.get(s) is None:
                for b in ('upper_arm', 'forearm'): out[f'{b}.{s}'] = arm.pose.bones[f'{b}.{s}'].rotation_euler[:]
                continue
            for b in ('upper_arm', 'forearm'):
                pb = arm.pose.bones[f'{b}.{s}']
                m = arm.convert_space(pose_bone=pb, matrix=pb.matrix, from_space='POSE', to_space='LOCAL')
                out[f'{b}.{s}'] = tuple(m.to_euler('XYZ'))
        return out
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
    ac = {'L': (-.13, -.2, 1.2), 'R': (.13, -.23, 1.23), 'pL': (.45, -.1, 1.1), 'pR': (-.45, -.1, 1.1), 'rot': {**F(.5), 'head': (-.04, 0, 0)}}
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
    reset()
