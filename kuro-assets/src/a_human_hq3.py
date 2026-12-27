"""HQ rigged human v3: built on the MakeHuman hm08 base mesh (CC0, third_party/makehuman) shaped as a young East Asian man,
re-posed to the KURO A-pose, with the same skeleton names and clips as v1/v2 (a_human_hq.py).
Clothes (crewneck sweatshirt, chinos, sneakers) are grown from the body surface; hair/brows are alpha cards (human_parts2).
run: python3 a_human_hq3.py            -> glb/ka_human_hq.glb
"""
import sys, os, math, inspect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from kit import *
import bmesh
from mathutils import Vector, Matrix
import mhbase as MH
import human_parts2 as P2
import a_human_hq as A

PI = math.pi
# variant settings (a_human_hq4.py builds other people by changing these)
CFG = dict(mix=None, height=1.78, outfit='casual', hair='short', hair_col=0xb0b0b0, cap_col=0x6a6a6a, brows=52, brow_w=.0032, skin=1.0,
           col={'HQ_Sweat': (.87, .865, .85), 'HQ_Chino': (.012, .019, .04), 'HQ_Sneaker': (.9, .9, .89), 'HQ_Sole': (.52, .48, .41),
                'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04)},
           buttons=False, laces=True, card_tex=None, cap_tex='hq_hair_streak.jpg', bottom='pants', skirt=None, apron=None, socks=None, hat=None, bow=None)
def V(*a): return np.array(a, float)
def nrm(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def vec(a): return Vector(tuple(float(x) for x in a))

# ---------------------------------------------------------------- mesh helpers
def mesh_from(name, Bv, UV, G, groups, parent):
    faces = []; uvf = []
    for g in groups:
        for f, u in G[g]: faces.append(f); uvf.append(u)
    used = np.unique(np.concatenate([np.array(f) for f in faces]))
    remap = -np.ones(len(Bv), int); remap[used] = np.arange(len(used))
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in Bv[used]], [], [[int(remap[i]) for i in f] for f in faces]); me.update()
    if len(UV) and all(min(u) >= 0 for u in uvf):
        ul = me.uv_layers.new(name='UVMap'); k = 0
        flat = []
        for u in uvf: flat += [UV[i] for i in u]
        ul.data.foreach_set('uv', np.array(flat, np.float32).ravel())
    at = me.attributes.new('mh_idx', 'INT', 'POINT'); at.data.foreach_set('value', used.astype(np.int32))
    ob = bpy.data.objects.new(name, me); link(ob, parent)
    for p in me.polygons: p.use_smooth = True
    return ob, used

def verts(ob):
    a = np.zeros(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def set_verts(ob, P):
    ob.data.vertices.foreach_set('co', np.asarray(P, np.float32).ravel()); ob.data.update()
def vnormals(ob):
    a = np.zeros(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get('normal', a); return a.reshape(-1, 3)

def select_only(ob):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)

def apply_mod(ob, md, first=True):
    select_only(ob)
    if first: bpy.ops.object.modifier_move_to_index(modifier=md.name, index=0)
    bpy.ops.object.modifier_apply(modifier=md.name)

def subdivide(ob, levels=1):
    md = ob.modifiers.new('sub', 'SUBSURF'); md.levels = levels; md.render_levels = levels; md.quality = 3
    apply_mod(ob, md)

def keep_faces(ob, keep):
    """keep only faces whose index mask is True"""
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep[f.index]], context='FACES')
    bm.to_mesh(ob.data); bm.free(); ob.data.update()

def cut(ob, co, no, keep='below', sel=None):
    """clean straight opening: bisect with a plane and drop one side (optionally only geometry whose verts pass sel(P))"""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    if sel is not None:
        P = np.array([v.co for v in bm.verts]); ok = sel(P); bm.verts.ensure_lookup_table()
        geom = [f for f in bm.faces if all(ok[v.index] for v in f.verts)]
        ge = set(); gv = set()
        for f in geom: ge.update(f.edges); gv.update(f.verts)
        geom = list(gv) + list(ge) + geom
    else:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=Vector(tuple(co)), plane_no=Vector(tuple(no)),
                           clear_outer=(keep == 'below'), clear_inner=(keep == 'above'))
    bm.to_mesh(ob.data); bm.free(); ob.data.update()

def trim(ob, F):
    """implicit bisect: split every edge where F changes sign at F = 0, join the cut points, drop the F < 0 side"""
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
    P = np.array([v.co for v in bm.verts]); f = F(P)
    for v, fv in zip(bm.verts, f): v.tag = False
    val = {v: fv for v, fv in zip(bm.verts, f)}
    cross = [e for e in bm.edges if (val[e.verts[0]] < 0) != (val[e.verts[1]] < 0)]
    cut_v = set()
    for e in cross:
        v0, v1 = e.verts; f0, f1 = val[v0], val[v1]
        t = f0 / (f0 - f1)
        ne, nv = bmesh.utils.edge_split(e, v0, t)
        val[nv] = 0.0; cut_v.add(nv)
    for fc in list(bm.faces):
        cv = [v for v in fc.verts if v in cut_v]
        if len(cv) == 2:
            try: bmesh.ops.connect_verts(bm, verts=cv)
            except Exception: pass
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if val.get(v, 0) < -1e-9], context='VERTS')
    bm.to_mesh(ob.data); bm.free(); ob.data.update()

def face_mask(ob, vmask, mode='all'):
    me = ob.data; n = len(me.polygons)
    ls = np.zeros(n, int); me.polygons.foreach_get('loop_start', ls)
    lt = np.zeros(n, int); me.polygons.foreach_get('loop_total', lt)
    li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
    vv = vmask[li]
    red = np.logical_and.reduceat if mode == 'all' else np.logical_or.reduceat
    return red(vv, ls)

def weights(ob, names):
    n = len(ob.data.vertices); W = np.zeros((n, len(names)))
    gi = {vg.index: names.index(vg.name) for vg in ob.vertex_groups if vg.name in names}
    for v in ob.data.vertices:
        for g in v.groups:
            if g.group in gi: W[v.index, gi[g.group]] = g.weight
    return W

def write_weights(ob, names, W, keep=4):
    for n in names:
        if n in ob.vertex_groups: ob.vertex_groups.remove(ob.vertex_groups[n])
    vg = {n: ob.vertex_groups.new(name=n) for n in names}
    idx = np.argsort(-W, 1)[:, :keep]
    for i in range(len(W)):
        ws = W[i, idx[i]]; s = ws.sum()
        if s <= 0: continue
        for j, w in zip(idx[i], ws):
            if w / s > .01: vg[names[j]].add([i], float(w / s), 'REPLACE')

def heat_skin(ob, arm, deform):
    """automatic (bone heat) weights restricted to `deform` bones"""
    for b in arm.data.bones: b.use_deform = b.name in deform
    for o in bpy.context.view_layer.objects: o.select_set(False)
    ob.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    for b in arm.data.bones: b.use_deform = True
    W = weights(ob, deform); bad = (W.sum(1) < 1e-6).sum()
    print('HEAT', ob.name, 'unweighted verts:', bad)
    return W

def seg_t(P, a, b):
    a = np.asarray(a); b = np.asarray(b); ab = b - a
    t = ((P - a) @ ab) / (ab @ ab)
    d = np.linalg.norm(P - (a + np.clip(t, 0, 1)[:, None] * ab), axis=1)
    return t, d

def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- stage 1: shape + re-pose to the KURO A-pose
def load_posed(rt):
    Bv, UV, G, s = MH.morphed(CFG['mix'] or MH.MIX)
    J = {k[6:]: MH.centre(Bv, G, k) for k in G if k.startswith('joint-')}
    body, used = mesh_from('mh_body', Bv, UV, G, ['body'], rt)
    # temporary armature at MakeHuman joints
    tb = [('torso', J['pelvis'], J['neck'], None)]
    for sd, sl in (('L', 'l'), ('R', 'r')):
        tb += [(f'ua.{sd}', J[f'{sl}-shoulder'], J[f'{sl}-elbow'], 'torso'), (f'fa.{sd}', J[f'{sl}-elbow'], J[f'{sl}-hand'], f'ua.{sd}'),
               (f'hd.{sd}', J[f'{sl}-hand'], J[f'{sl}-finger-3-1'], f'fa.{sd}'),
               (f'th.{sd}', J[f'{sl}-upper-leg'], J[f'{sl}-knee'], 'torso'), (f'sh.{sd}', J[f'{sl}-knee'], J[f'{sl}-ankle'], f'th.{sd}'),
               (f'ft.{sd}', J[f'{sl}-ankle'], J[f'{sl}-foot-2'], f'sh.{sd}')]
    ad = bpy.data.armatures.new('tmp'); arm = bpy.data.objects.new('tmp', ad); link(arm, rt)
    select_only(arm); bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for n, h, t, p in tb:
        b = ad.edit_bones.new(n); b.head = vec(h); b.tail = vec(t); b.align_roll(Vector((0, -1, 0)))
        if p: b.parent = eb[p]
        eb[n] = b
    bpy.ops.object.mode_set(mode='OBJECT')
    heat_skin(body, arm, [b[0] for b in tb])
    def aim(n, target, twist_to=None):
        bpy.context.view_layer.update()
        pb = arm.pose.bones[n]
        h = pb.head.copy(); cur = (pb.tail - pb.head).normalized()
        q = cur.rotation_difference(Vector(tuple(nrm(target))))
        R = q.to_matrix().to_4x4()
        pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix
        bpy.context.view_layer.update()
    def twist(n, ang):
        bpy.context.view_layer.update()
        pb = arm.pose.bones[n]; h = pb.head.copy(); ax = (pb.tail - pb.head).normalized()
        R = Matrix.Rotation(ang, 4, ax)
        pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix
        bpy.context.view_layer.update()
    def D(n):
        pb = arm.pose.bones[n]; return pb.matrix @ pb.bone.matrix_local.inverted()
    for sd, sg in (('L', 1), ('R', -1)):
        sl = sd.lower()
        aim(f'ua.{sd}', (sg * math.sin(math.radians(37)), .0, -math.cos(math.radians(37))))
        aim(f'fa.{sd}', (sg * math.sin(math.radians(28)), -.07, -math.cos(math.radians(28))))
        # pronation: thumb side of the hand toward the front (palm faces the thigh)
        Mh = D(f'hd.{sd}')
        i2 = np.array(Mh @ vec(J[f'{sl}-finger-2-1'])); i5 = np.array(Mh @ vec(J[f'{sl}-finger-5-1']))
        hu = np.array((arm.pose.bones[f'hd.{sd}'].tail - arm.pose.bones[f'hd.{sd}'].head).normalized())
        hv = i2 - i5; hv -= (hv @ hu) * hu; hv = nrm(hv)
        want = np.array([0, -1, 0]) - (np.array([0, -1, 0]) @ hu) * hu; want = nrm(want)
        ang = math.atan2(np.cross(hv, want) @ hu, hv @ want)
        twist(f'fa.{sd}', ang * .85)
        aim(f'hd.{sd}', (sg * math.sin(math.radians(24)), -.1, -math.cos(math.radians(24))))
        hip = J[f'{sl}-upper-leg']; kn = J[f'{sl}-knee']; an = J[f'{sl}-ankle']
        aim(f'th.{sd}', V(sg * .103, kn[1] - .005, kn[2]) - hip)
        kp = np.array(arm.pose.bones[f'th.{sd}'].tail)
        aim(f'sh.{sd}', V(sg * .106, an[1] + .004, an[2]) - kp)
        cur = np.array(arm.pose.bones[f'ft.{sd}'].tail - arm.pose.bones[f'ft.{sd}'].head)
        aim(f'ft.{sd}', V(sg * .06 * np.linalg.norm(cur[:2]), -np.linalg.norm(cur[:2]), cur[2]))
    # bake the pose into the mesh, move joints with their bones
    owner = {'neck': 'torso', 'head': 'torso', 'head-2': 'torso', 'jaw': 'torso', 'pelvis': 'torso', 'mouth': 'torso'}
    for k in J:
        for sd, sl in (('L', 'l'), ('R', 'r')):
            if k.startswith(sl + '-'):
                r = k[2:]
                if r in ('shoulder', 'clavicle', 'scapula') or r.startswith('eye') or 'lid' in r: owner[k] = 'torso'
                elif r == 'elbow': owner[k] = f'ua.{sd}'
                elif r in ('hand', 'hand-2', 'hand-3') or r.startswith('finger-1-1'): owner[k] = f'fa.{sd}'
                elif r.startswith('finger'): owner[k] = f'hd.{sd}'
                elif r == 'knee': owner[k] = f'th.{sd}'
                elif r == 'ankle': owner[k] = f'sh.{sd}'
                elif r.startswith('foot') or r.startswith('toe'): owner[k] = f'ft.{sd}'
                elif r == 'upper-leg': owner[k] = 'torso'
    PJ = {}
    for k, p in J.items():
        o = owner.get(k, 'torso'); PJ[k] = np.array(D(o) @ vec(p))
    md = body.modifiers[0]; apply_mod(body, md)
    for vg in list(body.vertex_groups): body.vertex_groups.remove(vg)
    body.parent = None; bpy.data.objects.remove(arm)
    return body, PJ, Bv, UV, G

# ---------------------------------------------------------------- stage 2: KURO skeleton at the re-posed joints
def bones_from(PJ, body):
    P = verts(body)
    def cy(z, w=.12):
        m = (np.abs(P[:, 2] - z) < .012) & (np.abs(P[:, 0]) < w); return float(P[m, 1].mean())
    def cy2(z):  # centre between front and back
        for tz, tx in ((.01, .03), (.02, .05), (.04, .08), (.08, .15)):
            m = (np.abs(P[:, 2] - z) < tz) & (np.abs(P[:, 0]) < tx)
            if m.sum() > 4: return float((P[m, 1].min() + P[m, 1].max()) / 2)
        return 0.0
    pel = PJ['pelvis'][2]
    zs = [pel, 1.07, 1.21, 1.445]
    neck_top = PJ['head'][2] - .012
    eyeL = PJ['l-eye']; mouth_z = None
    B = [('hips', (0, cy2(pel), pel), (0, cy2(1.07), 1.07), None, None),
         ('spine', (0, cy2(1.07), 1.07), (0, cy2(1.21), 1.21), 'hips', None),
         ('chest', (0, cy2(1.21), 1.21), (0, cy2(1.43), 1.43), 'spine', None),
         ('neck', (0, cy2(1.445), 1.445), (0, cy2(neck_top), neck_top), 'chest', None),
         ('head', (0, cy2(neck_top), neck_top), (0, cy2(neck_top) - .01, 1.79), 'neck', None)]
    # jaw: hinge in front of the ear, tail at the chin
    face = P[(P[:, 2] > 1.5) & (P[:, 2] < 1.56) & (np.abs(P[:, 0]) < .008)]
    chin = face[np.argmin(face[:, 1])]
    B.append(('jaw', (0, PJ['head'][1] - .012, eyeL[2] - .034), tuple(chin + V(0, .006, .004)), 'head', None))
    HN = {}
    for sd, sl, sg in (('L', 'l', 1), ('R', 'r', -1)):
        def J(n): return PJ[f'{sl}-{n}']
        eye = J('eye'); wr = J('hand'); mc = J('finger-3-1')
        hu = nrm(mc - wr); hv = J('finger-2-1') - J('finger-5-1'); hv = nrm(hv - (hv @ hu) * hu)
        hn = np.cross(hu, hv) * sg  # palm side for the left hand convention, mirrored for the right
        HN[sd] = hn
        cl = J('clavicle')
        B += [(f'eye.{sd}', tuple(eye), tuple(eye + V(0, -.02, 0)), 'head', (0, 0, 1)),
              (f'lid.{sd}', tuple(eye), tuple(eye + V(0, -.016, 0)), 'head', (0, 0, 1)),
              (f'shoulder.{sd}', (sg * .03, cl[1], cl[2] - .005), tuple(J('shoulder') + V(-sg * .01, 0, .003)), 'chest', None),
              (f'upper_arm.{sd}', tuple(J('shoulder')), tuple(J('elbow')), f'shoulder.{sd}', None),
              (f'forearm.{sd}', tuple(J('elbow')), tuple(wr), f'upper_arm.{sd}', None),
              (f'hand.{sd}', tuple(wr), tuple(mc), f'forearm.{sd}', tuple(hn)),
              (f'thigh.{sd}', tuple(J('upper-leg')), tuple(J('knee')), 'hips', None),
              (f'shin.{sd}', tuple(J('knee')), tuple(J('ankle')), f'thigh.{sd}', None),
              (f'foot.{sd}', tuple(J('ankle')), tuple(J('foot-1')), f'shin.{sd}', (0, 0, 1)),
              (f'toe.{sd}', tuple(J('foot-1')), tuple(J('foot-2')), f'foot.{sd}', (0, 0, 1))]
        for fi, name in ((2, 'index'), (3, 'middle'), (4, 'ring'), (5, 'pinky')):
            prev = f'hand.{sd}'
            for i in range(3):
                bn = f'f_{name}{i + 1}.{sd}'
                B.append((bn, tuple(J(f'finger-{fi}-{i + 1}')), tuple(J(f'finger-{fi}-{i + 2}')), prev, tuple(hn))); prev = bn
        prev = f'hand.{sd}'; tz = nrm(hn - .45 * hv * sg)
        for i in range(3):
            bn = f'f_thumb{i + 1}.{sd}'
            B.append((bn, tuple(J(f'finger-1-{i + 1}')), tuple(J(f'finger-1-{i + 2}')), prev, tuple(tz))); prev = bn
    return B

def make_armature(rt, B):
    ad = bpy.data.armatures.new('rig'); ob = bpy.data.objects.new('rig', ad); link(ob, rt)
    select_only(ob); bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for (bn, h, t, p, z) in B:
        b = ad.edit_bones.new(bn); b.head = vec(h); b.tail = vec(t)
        b.align_roll(vec(z) if z is not None else Vector((0, -1, 0)))
        if p: b.parent = eb[p]; b.use_connect = False
        eb[bn] = b
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in ob.pose.bones: pb.rotation_mode = 'XYZ'
    return ob

# ---------------------------------------------------------------- frame mapping for the hair / skin-tone tools (tuned on the v2 head)
EYE2 = V(0, -.0735, 1.645)
def frame_map(PJ):
    c = (PJ['l-eye'] + PJ['r-eye']) / 2
    sx = abs(PJ['l-eye'][0] - PJ['r-eye'][0]) / .065
    S = V(sx, sx, .91)
    to_mh = lambda P: c + (np.asarray(P) - EYE2) * S
    to_v2 = lambda P: EYE2 + (np.asarray(P) - c) / S
    return to_mh, to_v2

# ---------------------------------------------------------------- build
def human_hq3(rt):
    body, PJ, Bv0, UV, G = load_posed(rt)
    B = bones_from(PJ, body)
    arm = make_armature(rt, B)
    bd = {b[0]: (np.array(b[1]), np.array(b[2])) for b in B}
    deform = [b[0] for b in B if not (b[0].startswith('eye') or b[0].startswith('lid') or b[0] == 'jaw')]
    W = heat_skin(body, arm, deform)
    names = deform + ['jaw'] + [f'lid.{s}' for s in 'LR']
    W = np.concatenate([W, np.zeros((len(W), 3))], 1)
    P = verts(body)
    # unweighted fallback: nearest bone
    bad = W.sum(1) < 1e-6
    if bad.any():
        D = np.stack([seg_t(P[bad], *bd[n])[1] for n in deform], 1)
        W[np.where(bad)[0], np.argmin(D, 1)] = 1
    # jaw: lower face below the mouth line moves with the jaw, fading into the neck
    mouth_z = (MH.centre(Bv0, G, 'helper-upper-teeth')[2] + MH.centre(Bv0, G, 'helper-lower-teeth')[2]) / 2
    jh, jt = bd['jaw']
    head_i = names.index('head'); neck_i = names.index('neck'); jaw_i = names.index('jaw')
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    jw = smoothstep(mouth_z + .002, mouth_z - .008, z) * smoothstep(jh[1] + .004, jh[1] - .03, y) * smoothstep(.075, .058, np.abs(x))
    jw = jw * smoothstep(jt[2] - .055, jt[2] - .02, z)
    hn = W[:, head_i] + W[:, neck_i]
    jw = jw * np.clip(hn * 1.2, 0, 1)
    W = W * (1 - jw[:, None]); W[:, jaw_i] = jw
    # upper eyelids follow lid.L/R (blink)
    for sd in 'LR':
        c = bd[f'eye.{sd}'][0]
        q = P - c; r = np.linalg.norm(q, axis=1)
        lw = smoothstep(.026, .0195, r) * smoothstep(-.0015, .0035, q[:, 2]) * smoothstep(-.002, -.009, q[:, 1]) * (np.abs(q[:, 0]) < .024)
        li = names.index(f'lid.{sd}')
        W = W * (1 - lw[:, None]); W[:, li] = lw
    write_weights(body, names, W)
    # ---- regions from bone segments
    def T(n): return seg_t(P, *bd[n])[0]
    sideL = x > 0
    fa_t = np.where(sideL, T('forearm.L'), T('forearm.R'))
    sh_t = np.where(sideL, T('shin.L'), T('shin.R'))
    Wd = weights(body, names); dom = np.array(names)[np.argmax(Wd, 1)]
    is_hand = np.array([d.startswith('hand') or d.startswith('f_') for d in dom])
    is_head = np.array([d in ('head', 'jaw') or d.startswith('lid') for d in dom])
    is_foot = np.array([d.startswith('foot') or d.startswith('toe') for d in dom])
    is_arm = np.array([d.startswith('upper_arm') or d.startswith('forearm') or d.startswith('shoulder') for d in dom])
    sl_ = (np.abs(P[:, 2] - 1.47) < .01) & (np.abs(P[:, 0]) < .02)
    yF, yB = P[sl_, 1].min(), P[sl_, 1].max(); yC = (yF + yB) / 2
    def neckF(Q):
        dy = Q[:, 1] - yC; r = np.hypot(Q[:, 0], dy) + 1e-9; c = -dy / r
        zl = 1.487 - CFG.get('neck_dip', .034) * np.maximum(c, 0) - .006 * np.maximum(-c, 0)
        A_, B_ = zl - Q[:, 2], (r - CFG.get('neck_r', .1)) * .6
        return (A_ + B_ + np.sqrt((A_ - B_) ** 2 + .006 ** 2)) / 2
    SUIT = CFG['outfit'] == 'suit'
    neckF0 = neckF
    if SUIT:
        def neckF(Q):
            a = neckF0(Q)
            dy = Q[:, 1] - yC
            v = (np.abs(Q[:, 0]) - np.clip(Q[:, 2] - 1.12, 0, None) * .32) * 3 + np.clip(dy + .02, 0, None) * 8 + np.clip(1.12 - Q[:, 2], 0, None) * 8
            return (a + v - np.sqrt((a - v) ** 2 + .004 ** 2)) / 2
    below_collar = neckF(P) > (-.25 if SUIT else -.012)
    HEM = CFG.get('hem') or (.925 if SUIT else .895)
    shirt_v = (~is_hand) & (~is_head) & (~is_foot) & (z > HEM - .03) & below_collar & ((~is_arm) | (fa_t < .97) | (z > 1.2))
    pants_v = (z < 1.0) & (~is_hand) & (~is_foot) & (z > PJ['l-ankle'][2] + .0) & ~(is_arm & (z > .9))
    ank_z = PJ['l-ankle'][2]
    shoe_v = (z < ank_z + .06) & (np.abs(x) > .02)
    ANKC = ank_z + .036
    # skin hidden under clothes (with a margin so no gap shows at the openings)
    PANTS = CFG['bottom'] == 'pants'
    hide_v = (shirt_v & (z > HEM + .02) & (neckF(P) > .02) & ((~is_arm) | (fa_t < .82))) | (pants_v & (z < .97) & (z > ANKC + .03) & (sh_t < .85) & PANTS) | (z < ANKC - .01)
    if CFG['socks']: hide_v |= (z > ANKC - .02) & (z < CFG['socks'][0] - .02) & (np.abs(x) > .02)
    cloth_src = body.copy(); cloth_src.data = body.data.copy(); link(cloth_src, rt); cloth_src.modifiers.clear()
    keep_faces(body, ~face_mask(body, hide_v, 'all'))
    # ---- grow clothes
    P0 = verts(cloth_src)
    # clothes drape over the chest: flatten the nipples in the surface the clothes grow from
    _me = cloth_src.data; _E = np.zeros(len(_me.edges) * 2, np.int32); _me.edges.foreach_get('vertices', _E); _E = _E.reshape(-1, 2)
    _w = smoothstep(1.08, 1.17, P0[:, 2]) * smoothstep(1.45, 1.36, P0[:, 2]) * (P0[:, 1] < -.02) * smoothstep(.2, .13, np.abs(P0[:, 0]))
    _cnt = np.zeros(len(P0)); np.add.at(_cnt, _E[:, 0], 1); np.add.at(_cnt, _E[:, 1], 1)
    for _ in range(45 if not SUIT else 0):
        _acc = np.zeros_like(P0); np.add.at(_acc, _E[:, 0], P0[_E[:, 1]]); np.add.at(_acc, _E[:, 1], P0[_E[:, 0]])
        P0 = P0 + (_acc / np.maximum(_cnt, 1)[:, None] - P0) * (.8 * _w)[:, None]
    # pants/skirts bridge the crotch front instead of printing it
    _w2 = smoothstep(.74, .8, P0[:, 2]) * smoothstep(.97, .9, P0[:, 2]) * (P0[:, 1] < .0) * smoothstep(.09, .05, np.abs(P0[:, 0]))
    for _ in range(30):
        _acc = np.zeros_like(P0); np.add.at(_acc, _E[:, 0], P0[_E[:, 1]]); np.add.at(_acc, _E[:, 1], P0[_E[:, 0]])
        P0 = P0 + (_acc / np.maximum(_cnt, 1)[:, None] - P0) * (.7 * _w2)[:, None]
    set_verts(cloth_src, P0); N0 = vnormals(cloth_src); P0 = verts(cloth_src)
    def grow(name, vmask, off_fn, mat_list, mat_fn=None, after=None, cuts=(), trim_fn=None):
        ob = cloth_src.copy(); ob.data = cloth_src.data.copy(); ob.name = name; link(ob, rt)
        Q = P0 + N0 * off_fn(P0)[:, None]
        set_verts(ob, Q)
        keep_faces(ob, face_mask(cloth_src, vmask, 'all'))
        ob.data.materials.clear()
        for m in mat_list: ob.data.materials.append(m)
        subdivide(ob, 1)
        for c in cuts: cut(ob, *c)
        if trim_fn is not None: trim(ob, trim_fn)
        if after: after(ob)
        if mat_fn:
            Pc = verts(ob); me = ob.data
            cen = np.array([p.center for p in me.polygons])
            mi = mat_fn(cen); me.polygons.foreach_set('material_index', mi.astype(np.int32))
        return ob
    def shirt_off(Q):
        x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
        if SUIT: return .015 + .004 * smoothstep(1.0, .85, z) + .005 * smoothstep(1.3, 1.42, z) * (y > 0)
        o = .009 + .009 * smoothstep(1.3, 1.05, z) * smoothstep(.86, .98, z) + .004 * smoothstep(.95, .89, z)
        o += .006 * smoothstep(1.25, 1.36, z) * (y > 0)           # loose across the back
        return o
    def pants_off(Q):
        z = Q[:, 2]
        return .007 + .004 * smoothstep(.98, .9, z) * 0 + .003 * smoothstep(.6, .3, z)
    shirt_m = P2.use_vcol(mat('HQ_Sweat', 0xffffff, 0, .92, ntex='fabric_red_nrm.jpg', nstr=.45))
    pants_m = P2.use_vcol(mat('HQ_Chino', 0xffffff, 0, .82, ntex='fabric_red_nrm.jpg', nstr=.6))
    shoe_m = P2.use_vcol(mat('HQ_Sneaker', 0xffffff, 0, .42, coat=.2))
    sole_m = P2.use_vcol(mat('HQ_Sole', 0xffffff, 0, .7))
    COL = {k: np.array(v) for k, v in CFG['col'].items()}

    def shirt_after(ob):
        Q = verts(ob); x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
        # fabric bridges the chest: it falls from the bust apex instead of tucking under it (no printed points)
        reg = (y < -.02) & (np.abs(x) < .19) & (z > 1.0) & (z < 1.48)
        if reg.sum() > 50 and not SUIT:
            Qn = Q.copy()
            for xb in np.arange(-.19, .19, .008):
                col = reg & (np.abs(x - xb) < .006)
                if col.sum() < 5: continue
                i = np.where(col)[0]; ia = i[np.argmin(y[i])]; ya, za = y[ia], z[ia]
                below = i[z[i] < za]; above = i[z[i] >= za]
                Qn[below, 1] = np.minimum(y[below], ya + .32 * (za - z[below]) + 3.0 * (za - z[below]) ** 2)
                Qn[above, 1] = np.minimum(y[above], ya + .25 * (z[above] - za) + 6.0 * (z[above] - za) ** 2)
            # soften across columns
            me = ob.data; E_ = np.zeros(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', E_); E_ = E_.reshape(-1, 2)
            cnt = np.zeros(len(Qn)); np.add.at(cnt, E_[:, 0], 1); np.add.at(cnt, E_[:, 1], 1)
            wv = reg.astype(float) * smoothstep(.19, .15, np.abs(x)) * smoothstep(1.0, 1.06, z) * smoothstep(1.48, 1.42, z)
            for _ in range(22):
                acc = np.zeros_like(Qn); np.add.at(acc, E_[:, 0], Qn[E_[:, 1]]); np.add.at(acc, E_[:, 1], Qn[E_[:, 0]])
                Qn = Qn + (acc / np.maximum(cnt, 1)[:, None] - Qn) * (.5 * wv)[:, None]
            Qn[:, 1] = np.minimum(Qn[:, 1], Q[:, 1] + .005)   # at most 5 mm inside the original surface (skin there is hidden)
            set_verts(ob, Qn)
        Q = verts(ob); Nn = vnormals(ob); x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
        sl = x > 0
        ft = np.where(sl, seg_t(Q, *bd['forearm.L'])[0], seg_t(Q, *bd['forearm.R'])[0])
        ut = np.where(sl, seg_t(Q, *bd['upper_arm.L'])[0], seg_t(Q, *bd['upper_arm.R'])[0])
        d = np.zeros(len(Q))
        # cuff rib + sleeve bunching above it
        cuff = smoothstep(.8, .86, ft) * (z < 1.25)
        d += .003 * cuff + .0028 * np.sin(ft * 95) * smoothstep(.55, .78, ft) * smoothstep(.88, .8, ft) * (z < 1.25)
        # elbow crook folds (front of the elbow)
        elb = np.exp(-((ft - .02) / .12) ** 2) * (z < 1.3)
        d += .0035 * elb * np.sin(ut * 40 + ft * 60) * (y < np.where(sl, bd['forearm.L'][0][1], bd['forearm.R'][0][1]))
        # hem rib and blousing above it, collar rib
        if not (SUIT and CFG.get('clean_hem')):
            d += .004 * smoothstep(HEM + .018, HEM + .002, z) + .0025 * np.sin(z * 160) * smoothstep(.9, .94, z) * smoothstep(1.02, .96, z)
        dc = neckF(Q)
        d += .003 * smoothstep(.016, .003, dc)
        # armpit drape
        for sg, an in ((1, 'upper_arm.L'), (-1, 'upper_arm.R')):
            h = bd[an][0]; r = np.linalg.norm((Q - h) * V(1, 1.6, 1), axis=1)
            d += .003 * np.exp(-(r / .06) ** 2) * np.sin(z * 120 + y * 40) * (np.abs(x) < abs(h[0]) + .02)
        set_verts(ob, Q + Nn * d[:, None])
    def collar_fn(x, y): return 1.452 - .022 * smoothstep(-.02, -.07, y) + .004 * smoothstep(.0, .05, y)
    def near_seg(a, b, r):
        return lambda Q: seg_t(Q, a, b)[1] < r
    shirt_cuts = [((0, 0, HEM), (0, 0, 1), 'above')]
    for sd in 'LR':
        a, b = bd[f'forearm.{sd}']; co = a + .9 * (b - a)
        shirt_cuts.append((tuple(co), tuple(nrm(b - a)), 'below', near_seg(a + .5 * (b - a), b + .1 * (b - a), .08)))
    shirt = grow('sweatshirt', shirt_v, shirt_off, [shirt_m], after=shirt_after, cuts=shirt_cuts, trim_fn=neckF)
    extra_cloth = []
    if SUIT:
        dsm = P2.use_vcol(mat('HQ_Shirt', 0xffffff, 0, .6))
        ds_v = (~is_hand) & (~is_head) & (z > 1.0) & (z < 1.56) & (np.abs(x) < .14)
        def ds_off(Q): return np.full(len(Q), .0065)
        def ds_trim(Q):
            dy = Q[:, 1] - yC; r = np.hypot(Q[:, 0], dy) + 1e-9; c = -dy / r
            zl = 1.522 - .022 * np.maximum(c, 0) - .002 * np.maximum(-c, 0)
            A_, B_ = zl - Q[:, 2], (r - .1) * .6
            return (A_ + B_ + np.sqrt((A_ - B_) ** 2 + .006 ** 2)) / 2
        dshirt = grow('dress_shirt', ds_v, ds_off, [dsm], cuts=[((0, 0, 1.02), (0, 0, 1), 'above')], trim_fn=ds_trim)
        extra_cloth.append(dshirt)
        # tie: knot + blade following the shirt front
        from mathutils.bvhtree import BVHTree
    if SUIT and CFG.get('tie', True):
        bvh = BVHTree.FromObject(dshirt, bpy.context.evaluated_depsgraph_get())
        tm = P2.use_vcol(mat('HQ_Tie', 0xffffff, 0, .4, coat=.3))
        bm = bmesh.new(); prev = None; N = 22
        for i in range(N + 1):
            zz = 1.455 - (1.455 - 1.06) * i / N
            hit = bvh.ray_cast(Vector((0, -.4, zz)), Vector((0, 1, 0)))
            yy = (hit[0].y if hit[0] is not None else yF) - .004
            w = .018 + .03 * (i / N) ** 1.2 if i > 2 else .02
            row = [bm.verts.new((-w, yy, zz)), bm.verts.new((0, yy - .004, zz)), bm.verts.new((w, yy, zz))]
            if prev:
                for j in range(2): bm.faces.new((prev[j], prev[j + 1], row[j + 1], row[j]))
            prev = row
        tip = bm.verts.new((0, prev[1].co.y, prev[1].co.z - .03)); bm.faces.new((prev[0], prev[1], tip)); bm.faces.new((prev[1], prev[2], tip))
        tie = from_bm('tie', bm, tm, rt); solidify(tie, .003, 1); shade(tie, True, 50)
        apply_mod(tie, tie.modifiers[-1])
        extra_cloth.append(tie)
    def pants_after(ob):
        Q = verts(ob); Nn = vnormals(ob); x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
        sl = x > 0
        # straight leg: below the knee push out to a minimum radius about the shin line
        for sd, msk in (('L', sl), ('R', ~sl)):
            a, b = bd[f'shin.{sd}']; t, dd = seg_t(Q[msk], a, b)
            ax = a + np.clip(t, 0, 1)[:, None] * (b - a)
            rr = .053 - .004 * np.clip(t, 0, 1)
            v = Q[msk] - ax; L = np.linalg.norm(v, axis=1) + 1e-9
            k = (L < rr) & (t > -.1)
            Qm = Q[msk]; Qm[k] = ax[k] + v[k] / L[k, None] * rr[k, None]; Q[msk] = Qm
        st = np.where(sl, seg_t(Q, *bd['shin.L'])[0], seg_t(Q, *bd['shin.R'])[0])
        tt = np.where(sl, seg_t(Q, *bd['thigh.L'])[0], seg_t(Q, *bd['thigh.R'])[0])
        d = .0035 * np.sin(st * 70) * smoothstep(.7, .84, st)                      # ankle stacking
        d += .0025 * np.sin(tt * 55 + x * 30) * np.exp(-((tt - 1) / .08) ** 2)      # knee
        d += .002 * smoothstep(.93, .9, z) * 0
        d += .003 * smoothstep(.86, .9, st)                                          # hem
        set_verts(ob, Q + Nn * d[:, None])
    pants = grow('chinos', pants_v, pants_off, [pants_m], after=pants_after, cuts=[((0, 0, ANKC), (0, 0, 1), 'above'), ((0, 0, .99), (0, 0, 1), 'below')]) if PANTS else None
    if CFG['socks']:
        ztop, scol = CFG['socks']
        sock_m = P2.use_vcol(mat('HQ_Sock', 0xffffff, 0, .85, ntex='fabric_red_nrm.jpg', nstr=.4)); COL['HQ_Sock'] = np.array(scol); CFG['col']['HQ_Sock'] = scol
        sock_v = (z < ztop + .03) & (z > ANKC - .05) & (np.abs(x) > .02)
        socks = grow('socks', sock_v, lambda Q: np.full(len(Q), .0025), [sock_m], cuts=[((0, 0, ztop), (0, 0, 1), 'below')])
        extra_cloth.append(socks)
    for key, front_only in (('skirt', False), ('apron', True)):
        if CFG[key]:
            zt, zb, off, flare, pleats, scol = CFG[key]
            tm_ = P2.use_vcol(mat('HQ_' + key.capitalize(), 0xffffff, 0, .8, ntex='fabric_red_nrm.jpg', nstr=.5, double=True)); COL['HQ_' + key.capitalize()] = np.array(scol); CFG['col']['HQ_' + key.capitalize()] = scol
            extra_cloth.append(tail_cloth(key, rt, P, dom, zt, zb, off, flare, pleats, tm_, front_only))
    if SUIT:
        extra_cloth.append(tail_cloth('jacket_tail', rt, P, dom, .955, CFG.get('coat') or .775, .024, .012 if not CFG.get('coat') else .05, 0, shirt_m, False))
    if CFG['buttons']:
        from mathutils.bvhtree import BVHTree
        bvh = BVHTree.FromObject(shirt, bpy.context.evaluated_depsgraph_get())
        bm_ = mat('HQ_Button', 0x2a2420, 0, .3, coat=.6)
        for k, zz in enumerate((.95, 1.06) if SUIT else (.96, 1.05, 1.14, 1.23, 1.32)):
            hit = bvh.ray_cast(Vector((0, -.4, zz)), Vector((0, 1, 0)))
            if hit[0] is None: continue
            b = cyl(f'button{k}', .009, .004, (0, hit[0].y - .003, zz), bm_, rt, 16, rot=(PI / 2, 0, 0)); extra_cloth.append(b)
    # sneakers: smooth sculpted last per foot (signed distance), rigid to foot/toe
    import sdfmesh as S
    shoes = []
    for sd, sg in (('L', 1), ('R', -1)):
        Aj, Bj = bd[f'foot.{sd}']; Tj = bd[f'toe.{sd}'][1]
        f = Tj - Aj; f[2] = 0; f = nrm(f); yaw = math.atan2(f[0], -f[1])
        side = V(f[1], -f[0], 0) * -1          # lateral-ish
        def P_(base, along, lat=0, zz=0): return V(base[0], base[1], 0) + f * along + side * lat * sg + V(0, 0, zz)
        heel_back = P_(Aj, -.055); toe_tip = P_(Tj, .012)
        mid = (heel_back + toe_tip) / 2; L = np.linalg.norm(toe_tip - heel_back)
        F = S.Field()
        hs = .82 if CFG.get('dress_shoes', CFG['outfit'] == 'suit') else 1.0
        F.add(S.ellipsoid(mid + V(0, 0, .03 * hs) + side * sg * .004, (.042, L / 2, .036 * hs), (0, 0, yaw)), .016)
        F.add(S.ellipsoid(P_(Bj, .04, .003, .02), (.047, .065, .024), (0, 0, yaw)), .016)
        F.add(S.ellipsoid(P_(Aj, -.025, 0, .05), (.04, .052, .052), (0, 0, yaw)), .018)
        F.add(S.ellipsoid(P_(Aj, .035, 0, .058), (.036, .06, .034), (0, 0, yaw)), .018)        # instep / tongue
        F.add(S.ellipsoid(mid + V(0, 0, .011), (.05, L / 2 + .005, .012), (0, 0, yaw)), .004)  # sole rim
        F.inter(S.plane((0, 0, -1), 0.0), .002)
        F.inter(S.plane((0, 0, 1), ANKC + .012), .004)
        lo = np.minimum(heel_back, toe_tip) - .08; hi = np.maximum(heel_back, toe_tip) + .08; lo[2] = -.01; hi[2] = .14
        sh = A.sdf_obj(f'sneaker_{sd}', F, .0026, rt, [shoe_m, sole_m], target=9000, bbox=(lo, hi), coarse=.008)
        Pq = verts(sh)
        mi = (np.array([p.center[2] for p in sh.data.polygons]) < .02).astype(np.int32); sh.data.polygons.foreach_set('material_index', mi)
        tt = ((Pq - Aj) @ (Tj - Aj)) / ((Tj - Aj) @ (Tj - Aj)); tb = ((Bj - Aj) @ (Tj - Aj)) / ((Tj - Aj) @ (Tj - Aj))
        wt = smoothstep(tb - .05, tb + .08, tt)
        g1 = sh.vertex_groups.new(name=f'foot.{sd}'); g2 = sh.vertex_groups.new(name=f'toe.{sd}')
        for i, w in enumerate(wt):
            if w < .999: g1.add([i], float(1 - w), 'REPLACE')
            if w > .001: g2.add([i], float(w), 'REPLACE')
        shoes.append(sh)
    # laces + side stripe for a sneaker read
    lace_m = mat('HQ_Lace', 0xf6f6f4, 0, .7); logo_m = mat('HQ_Logo', 0x1d2638, 0, .5)
    extra_shoe = []
    for sd, sg in (('L', 1), ('R', -1)):
        Aj, Bj = bd[f'foot.{sd}']; Tj = bd[f'toe.{sd}'][1]
        f = Tj - Aj; f[2] = 0; f = nrm(f); side = V(-f[1], f[0], 0)
        from mathutils.bvhtree import BVHTree
        shb = [o for o in shoes if o.name.startswith(f'sneaker_{sd}')][0]
        bvh = BVHTree.FromObject(shb, bpy.context.evaluated_depsgraph_get())
        for k in range(5 if CFG['laces'] else 0):
            c = V(Aj[0], Aj[1], .25) + f * (.03 + .019 * k)
            ends = []
            for u in (-.016, .016):
                hit = bvh.ray_cast(vec(c + side * u), Vector((0, 0, -1)))
                ends.append(np.array(hit[0]) + V(0, 0, .0016) if hit[0] is not None else None)
            if ends[0] is None or ends[1] is None: continue
            lc = A.stick(f'lace_{sd}{k}', tuple(ends[0]), tuple(ends[1]), .0021, lace_m, rt, 6)
            A.rigid(lc, arm, f'foot.{sd}')
    cloth_src_name = cloth_src.name; bpy.data.objects.remove(cloth_src)
    garments = [shirt] + ([pants] if pants else [])
    for ob in garments: solidify(ob, .0025, 1); uv_box(ob, .25)
    for ob in garments:
        md = ob.modifiers['Solidify'] if 'Solidify' in ob.modifiers else ob.modifiers[-1]
        apply_mod(ob, md)
    # ---- body: smooth + subdivide (weights interpolate)
    subdivide(body, 1)
    # ---- eyes, teeth, tongue (MakeHuman helpers)
    eye_p = os.path.join(TEX, 'hq_eye_brown.jpg'); A._eye_tex(eye_p)
    eye_m = mat('HQ_Eye', 0xffffff, 0, .08, tex='hq_eye_brown.jpg', coat=1.0)
    teeth_m = mat('HQ_Teeth', 0xf2eee4, 0, .25, coat=.3)
    tongue_m = mat('HQ_Tongue', 0xb05a5a, 0, .45)
    mouth_m = mat('HQ_Mouth', 0x3a1414, 0, .6)
    extras = []
    for sd, sl in (('L', 'l'), ('R', 'r')):
        e, _ = mesh_from(f'eye_{sd}', Bv0, UV, G, [f'helper-{sl}-eye'], rt)
        Pe = verts(e); c = Pe.mean(0); rr = np.abs(Pe - c).max()
        ul = e.data.uv_layers[0] if e.data.uv_layers else e.data.uv_layers.new()
        li = np.zeros(len(e.data.loops), int); e.data.loops.foreach_get('vertex_index', li)
        q = (Pe[li] - c) / (2 * rr)
        ul.data.foreach_set('uv', np.stack([.5 + q[:, 0] * (1 if sd == 'L' else -1), .5 + q[:, 2]], 1).astype(np.float32).ravel())
        e.data.materials.append(eye_m); subdivide(e, 1)
        A.rigid(e, arm, f'eye.{sd}')
    for g, m, bn in (('helper-upper-teeth', teeth_m, 'head'), ('helper-lower-teeth', teeth_m, 'jaw'), ('helper-tongue', tongue_m, 'jaw')):
        o, _ = mesh_from(g.replace('helper-', ''), Bv0, UV, G, [g], rt); o.data.materials.append(m); A.rigid(o, arm, bn)
    # ---- skin tone: v2 tone map evaluated in the v2 head frame, AO baked on top
    to_mh, to_v2 = frame_map(PJ)
    skin_m = P2.use_vcol(mat('HQ_Skin', 0xffffff, 0, .48))
    bs = skin_m.node_tree.nodes['Principled BSDF']
    bs.inputs['Subsurface Weight'].default_value = .1; bs.inputs['Subsurface Radius'].default_value = (1.0, .4, .25)
    bs.inputs['Subsurface Scale'].default_value = .012
    body.data.materials.clear(); body.data.materials.append(skin_m)
    # ---- hair cap (grown from the scalp) + hair cards + brows, made in the v2 frame then mapped back
    hc = body.copy(); hc.data = body.data.copy(); link(hc, rt); hc.modifiers.clear()
    for vg in list(hc.vertex_groups): hc.vertex_groups.remove(vg)
    Pv = verts(hc); set_verts(hc, to_v2(Pv))
    Ph = verts(hc)
    keep_faces(hc, face_mask(hc, Ph[:, 2] > 1.42, 'all'))
    capo = hc.copy(); capo.data = hc.data.copy(); link(capo, rt)
    Pc = verts(capo); Nc = vnormals(capo)
    hl = P2.hairline_h(np.abs(Pc[:, 0]), Pc[:, 1]) + .016 * np.clip((-.04 - Pc[:, 1]) / .03, 0, 1)
    trim(capo, lambda Q: Q[:, 2] - (P2.hairline_h(np.abs(Q[:, 0]), Q[:, 1]) + .016 * np.clip((-.04 - Q[:, 1]) / .03, 0, 1)))
    Pc = verts(capo); Nc = vnormals(capo); set_verts(capo, Pc + Nc * .0042)
    capo.name = 'hair_cap'
    capm = mat('HQ_HairCap', CFG['cap_col'], 0, .78, tex=CFG['cap_tex']); capo.data.materials.clear(); capo.data.materials.append(capm)
    uv_box(capo, .03)
    cardm = P2.M_card('HQ_HairCard', CFG['card_tex'] or P2.hair_card_tex(), CFG['hair_col'], .58)
    cards = (bob_cards(rt, cardm, capo, hc) if CFG['hair'] == 'bob' else
             bob_cards(rt, cardm, capo, hc, n=3200, hem=CFG.get('hem_hair', 1.3), long=True) if CFG['hair'] == 'long' else P2.hair_cards(rt, cardm, capo, n=2600))
    brows = P2.brow_cards(rt, P2.M_card('HQ_Brow', P2.brow_tex(), 0xc8beb4, .6), hc, n=CFG['brows'], w=CFG['brow_w'])
    bpy.data.objects.remove(hc)
    if CFG['hat'] == 'helmet':
        bpy.data.objects.remove(cards); cards = None
        bpy.data.objects.remove(capo); capo = None
        bpy.data.objects.remove(brows); brows = None
    for o in [o for o in (capo, cards, brows) if o is not None]:
        set_verts(o, to_mh(verts(o))); A.rigid(o, arm, 'head')
    if CFG['hat']:
        ht = bd['head']; top = Vector(tuple(ht[1])); hz = float(PJ['head-2'][2])
        from a_props_hd2 import sculpt, E
        if CFG['hat'] == 'police':
            hm = mat('HQ_PoliceCap', 0x101a30, 0, .6, ntex='fabric_red_nrm.jpg', nstr=.3)
            y0 = float(PJ['head-2'][1]) + .004
            o = lathe('police_cap', [(0, -.012), (.094, -.012), (.096, .02), (.098, .03), (.12, .06), (.118, .075), (.06, .085), (0, .086)], (0, y0, hz - .045), hm, rt, 48)
            band = torus('cap_band', .095, .007, (0, y0, hz - .03), mat('HQ_CapBand', 0x080808, 0, .4), rt, 48, 8)
            vis = sculpt('cap_visor', [E((0, y0 - .095, hz - .05), 1, (.085, .055, .008))], rt, mat('HQ_CapVisor', 0x050505, 0, .15, coat=1), res=.003)
            vis.rotation_euler = (0, 0, 0)
            badge = sphere('cap_badge', .016, (0, y0 - .118, hz + .005), mat('HQ_CapBadge', 0xd8b040, 1, .25), rt, 16, 10, (1, .35, 1.2))
            for ob_ in (band, vis, badge): A.rigid(ob_, arm, 'head')
        elif CFG['hat'] == 'hardhat':
            hm = mat('HQ_HardHat', 0xf2c21a, 0, .3, coat=.6)
            y0 = float(PJ['head-2'][1]) + .004
            o = lathe('hardhat', [(0, .145), (.05, .14), (.09, .115), (.108, .07), (.112, .02), (.112, .0), (.135, -.012), (.14, -.02), (.1, -.018), (0, -.018)], (0, y0, hz - .03), hm, rt, 48)
            ridge = sculpt('hardhat_ridge', [E((0, y0, hz + .1), 1, (.015, .1, .02))], rt, hm, res=.004)
            A.rigid(ridge, arm, 'head')
        elif CFG['hat'] == 'chef':
            hm = mat('HQ_ChefHat', 0xf6f6f4, 0, .8, ntex='fabric_red_nrm.jpg', nstr=.4)
            o = lathe('chef_hat', [(0, -.01), (.088, -.01), (.09, .07), (.115, .15), (.11, .2), (.07, .225), (0, .23)], (0, float(PJ['head-2'][1]) + .005, hz - .045), hm, rt, 48)
        elif CFG['hat'] == 'cap':
            hc_ = CFG.get('hat_col', 0x1a1a1e)
            hm = mat(f'HQ_Cap{hc_:06x}', hc_, 0, .7, ntex='fabric_red_nrm.jpg', nstr=.4)
            y0 = float(PJ['head-2'][1]) + .006
            o = lathe('cap_crown', [(0, .118), (.055, .112), (.094, .085), (.112, .04), (.116, .0), (.115, -.012), (0, -.012)], (0, y0, hz - .078), hm, rt, 48)
            vis = sculpt('cap_brim', [E((0, y0 - .16, hz - .082), 1, (.09, .075, .006))], rt, hm, res=.003)
            btn = sphere('cap_button', .009, (0, y0, hz + .042), hm, rt, 10, 8)
            for ob_ in (vis, btn): A.rigid(ob_, arm, 'head')
        else:
            hm = mat('HQ_Helmet', 0xf2f2f0, 0, .25, coat=.8)
            o = lathe('helmet', [(0, .16), (.06, .155), (.105, .12), (.122, .06), (.124, .0), (.118, -.03), (.105, -.035), (0, -.035)], (0, float(PJ['head-2'][1]) + .006, hz - .072), hm, rt, 48, close_bot=False)
            v = lathe('visor', [(.121, .02), (.124, -.02), (.12, -.05)], (0, float(PJ['head-2'][1]) + .006, hz - .072), mat('HQ_Visor', 0x1a1a22, .3, .1, coat=1, alpha=.93), rt, 48, close_bot=False, close_top=False)
            A.rigid(v, arm, 'head')
            stripe = mat('HQ_HelmetStripe', 0xe84a1a, 0, .3, coat=.6)
            torus('helmet_stripe', .1235, .006, (0, float(PJ['head-2'][1]) + .006, hz - .042), stripe, rt, 48, 8)
            A.rigid(bpy.data.objects['helmet_stripe'], arm, 'head')
        A.rigid(o, arm, 'head')
    if CFG.get('hood') or CFG.get('zip'):
        from mathutils.bvhtree import BVHTree
        from a_props_hd2 import sculpt, E
        bvh = BVHTree.FromObject(shirt, bpy.context.evaluated_depsgraph_get())
        def front_y(zz, xx=0.0):
            hit = bvh.ray_cast(Vector((xx, -.4, zz)), Vector((0, 1, 0)))
            return hit[0].y if hit[0] is not None else -.1
        def back_y(zz):
            hit = bvh.ray_cast(Vector((0, .4, zz)), Vector((0, -1, 0)))
            return hit[0].y if hit[0] is not None else .1
        if CFG.get('hood'):
            hm_ = shirt_m
            yb = back_y(1.42)
            hd = sculpt('hood', [E((0, yb + .035, 1.47), 1, (.13, .055, .075)), E((0, yb + .02, 1.4), 1, (.15, .045, .05)),
                                 E((-.1, yb - .01, 1.47), 1, (.05, .06, .06)), E((.1, yb - .01, 1.47), 1, (.05, .06, .06))], rt, hm_, res=.006)
            extra_cloth.append(hd)
            sm_ = mat('HQ_String', 0xf2f2ee, 0, .6)
            for s_ in (-1, 1):
                y1 = front_y(1.43, s_ * .035) - .004; y2 = front_y(1.3, s_ * .04) - .006
                st_ = tube(f'hood_string{s_}', [(s_ * .035, y1, 1.43), (s_ * .04, (y1 + y2) / 2 - .004, 1.37), (s_ * .042, y2, 1.3)], .0028, sm_, rt, 6)
                A.rigid(st_, arm, 'chest')
        if CFG.get('zip'):
            zm = mat('HQ_Zip', 0xe8e8e4, .3, .4)
            pts = [(0, front_y(z_) - .003, z_) for z_ in [1.46 - .02 * i for i in range(24)]]
            zp = tube('zip_line', pts, .0035, zm, rt, 6); A.rigid(zp, arm, 'chest')
    if CFG['bow']:
        from mathutils.bvhtree import BVHTree
        bvh = BVHTree.FromObject(shirt, bpy.context.evaluated_depsgraph_get())
        hit = bvh.ray_cast(Vector((0, -.4, 1.432)), Vector((0, 1, 0)))
        yb = hit[0].y - .006 if hit[0] is not None else -.09
        bwm = mat('HQ_Bow', CFG['bow'], 0, .45, coat=.2)
        for s_ in (-1, 1): sphere(f'bow{s_}', .028, (s_ * .026, yb, 1.432), bwm, rt, 16, 10, (1, .35, .55))
        sphere('bow_knot', .012, (0, yb - .004, 1.432), bwm, rt, 12, 8, (1, .7, 1))
        for nm in ('bow-1', 'bow1', 'bow_knot'):
            if nm in bpy.data.objects: A.rigid(bpy.data.objects[nm], arm, 'chest')
    # lashes: MakeHuman lash strips, rigid to the lids (upper) / head (lower)
    lash_m = P2.M_card('HQ_Lash2', P2.lash_tex(), 0xffffff, .6)
    for sd, sl in (('L', 'l'), ('R', 'r')):
        for k, bn in ((2, f'lid.{sd}'),):
            g = [n for n in G if n.startswith(f'helper-{sl}-eyelashes-{k}')]
            o, _ = mesh_from(f'lash{k}_{sd}', Bv0, UV, G, g, rt); o.data.materials.append(mat('HQ_LashDark', 0x2a1e18, 0, .6))
            A.rigid(o, arm, bn)
    # ---- vertex colours: skin tone x AO, clothes colour x AO
    bpy.context.view_layer.update()
    cloth_all = garments + shoes + [o for o in extra_cloth if o.type == 'MESH' and o.data.materials and o.data.materials[0].name.split('.')[0] in CFG['col']]
    ao = P2.bake_ao([body] + cloth_all, samples=32, dist=.07)
    Pb = verts(body)
    tone = P2.skin_colors_head(to_v2(Pb)) * CFG['skin']
    P2.set_vcol(body, tone * (.4 + .6 * ao[body.name][:, None]))
    for ob in cloth_all:
        me = ob.data; av = ao[ob.name].astype(float).copy()
        if len(me.edges):   # blur the cloth AO a little so convex peaks (chest) do not print dark points
            E_ = np.zeros(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', E_); E_ = E_.reshape(-1, 2)
            cnt = np.zeros(len(av)); np.add.at(cnt, E_[:, 0], 1); np.add.at(cnt, E_[:, 1], 1)
            for _ in range(6):
                acc = np.zeros_like(av); np.add.at(acc, E_[:, 0], av[E_[:, 1]]); np.add.at(acc, E_[:, 1], av[E_[:, 0]])
                av = .5 * av + .5 * acc / np.maximum(cnt, 1)
            fr = verts(ob); chest = (fr[:, 1] < -.02) & (np.abs(fr[:, 0]) < .19) & (fr[:, 2] > 1.05) & (fr[:, 2] < 1.45)
            av[chest] = np.maximum(av[chest], np.percentile(av[chest], 75) if chest.sum() > 20 else 0)
        a = .35 + .65 * av ** 1.2
        mc = np.array([COL[m.name.split('.')[0]] for m in me.materials])
        li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
        pm = np.zeros(len(me.polygons), int); me.polygons.foreach_get('material_index', pm)
        lt = np.zeros(len(me.polygons), int); me.polygons.foreach_get('loop_total', lt)
        cols = mc[np.repeat(pm, lt)] * a[li][:, None]
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        ca.data.foreach_set('color', np.concatenate([cols, np.ones((len(cols), 1))], 1).astype(np.float32).ravel())
    # ---- skin the body + clothes
    md = body.modifiers.get('Armature') or body.modifiers.new('arm', 'ARMATURE'); md.object = arm; body.parent = arm
    for ob in extra_cloth:
        if ob.name.startswith(('button', 'hood', 'kangaroo')) or ob.name == 'tie':
            for vg in list(ob.vertex_groups): ob.vertex_groups.remove(vg)
            A.rigid(ob, arm, 'chest')
        else:
            ob.modifiers.clear(); md = ob.modifiers.new('arm', 'ARMATURE'); md.object = arm; ob.parent = arm
    for ob in garments + shoes:
        ob.modifiers.clear(); md = ob.modifiers.new('arm', 'ARMATURE'); md.object = arm; ob.parent = arm
    for ob in garments: P2.smooth_weights(ob, 2)
    clips(arm)
    if os.environ.get('HQ_EXPR', '1') == '1':
        import human_expr
        human_expr.add_expressions(rt, CFG['mix'])
    if os.environ.get('HQ_ACT', '1') == '1':
        import human_actions
        human_actions.add_actions(rt)
    rest(0)
    sc_ = CFG['height'] / 1.78
    if abs(sc_ - 1) > 1e-3: rt.scale = (sc_, sc_, sc_)

def tail_cloth(name, rt, P, dom, zt, zb, off, flare, pleats, m, front_only=False, nth=72, nz=26):
    """skirt / apron: rings that follow the hip and leg envelope from zt down to zb, A-line flare, optional pleats;
    weighted to hips at the top and to the thighs further down"""
    keep = np.array([not (d.startswith('hand') or d.startswith('f_') or d.startswith('upper_arm') or d.startswith('forearm')) for d in dom])
    Q = P[keep]
    cx, cy = 0.0, float(np.median(Q[(np.abs(Q[:, 2] - zt) < .02), 1]))
    th = np.linspace(-PI, PI, nth, endpoint=False)
    R = []; Z = []
    for k in range(nz):
        t = k / (nz - 1); zz = zt + (zb - zt) * t
        sl = Q[np.abs(Q[:, 2] - zz) < .012]
        a = np.arctan2(sl[:, 0] - cx, -(sl[:, 1] - cy)); rr = np.hypot(sl[:, 0] - cx, sl[:, 1] - cy)
        r = np.zeros(nth)
        for i in range(nth):
            d = np.abs((a - th[i] + PI) % (2 * PI) - PI); mm = d < (2 * PI / nth) * 1.5
            r[i] = rr[mm].max() if mm.any() else 0
        if (r > 0).any():
            idx = np.where(r > 0)[0]; r = np.interp(np.arange(nth), idx, r[idx], period=nth)
        R.append(r); Z.append(zz)
    R = np.array(R)
    for k in range(1, nz): R[k] = np.maximum(R[k], R[k - 1])
    for _ in range(10): R[1:-1] = (R[:-2] + 2 * R[1:-1] + R[2:]) / 4
    for _ in range(8): R = (np.roll(R, 1, 1) + 2 * R + np.roll(R, -1, 1)) / 4
    rings = []
    for k in range(nz):
        t = k / (nz - 1); r = R[k] + off + flare * t ** 1.2
        rp = r + pleats * (.3 + .7 * t) * np.sin(th * 24) if pleats else r
        rings.append([(cx + math.sin(th[i]) * rp[i], cy - math.cos(th[i]) * rp[i], Z[k]) for i in range(nth)])
    bm = bmesh.new(); vs = [[bm.verts.new(p) for p in ring] for ring in rings]
    rng = [i for i in range(nth) if abs(th[i]) < 1.25] if front_only else list(range(nth))
    for k in range(nz - 1):
        for i in rng:
            j = (i + 1) % nth
            if front_only and j not in rng: continue
            bm.faces.new((vs[k][i], vs[k][j], vs[k + 1][j], vs[k + 1][i]))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    ob = from_bm(name, bm, m, rt); shade(ob, True, 60); solidify(ob, .003, 1); apply_mod(ob, ob.modifiers[-1])
    Pq = verts(ob); t = np.clip((zt - Pq[:, 2]) / (zt - zb), 0, 1)
    wl = smoothstep(-.06, .06, Pq[:, 0]) * (.1 + .45 * t); wr = smoothstep(.06, -.06, Pq[:, 0]) * (.1 + .45 * t)
    wh = np.clip(1 - wl - wr, 0, 1)
    gh = ob.vertex_groups.new(name='hips'); gl = ob.vertex_groups.new(name='thigh.L'); gr = ob.vertex_groups.new(name='thigh.R')
    for i in range(len(Pq)):
        sm = wh[i] + wl[i] + wr[i]
        gh.add([i], float(wh[i] / sm), 'REPLACE')
        if wl[i] > .01: gl.add([i], float(wl[i] / sm), 'REPLACE')
        if wr[i] > .01: gr.add([i], float(wr[i] / sm), 'REPLACE')
    return ob

def bob_cards(rt, m, cap, head, n=2200, seed=7, hem=1.54, long=False):
    """chin-length bob in the v2 head frame: cards follow the skull from the crown, bangs stop above the brows,
    sides and back hang straight to the hem with the ends turned in"""
    from mathutils.bvhtree import BVHTree
    import random as _r
    dg = bpy.context.evaluated_depsgraph_get()
    hb = BVHTree.FromObject(head, dg); cb = BVHTree.FromObject(cap, dg)
    rnd = _r.Random(seed); c0 = Vector((0, .012, 1.655))
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()
    for k in range(n):
        th = rnd.uniform(-PI, PI); ph0 = rnd.uniform(.02, .5)
        front = abs(th) < .72
        ph_end = 1.22 + rnd.uniform(-.07, .04) if front else 1.6
        steps = 12; pts = []
        for i in range(steps + 1):
            ph = ph0 + (ph_end - ph0) * i / steps
            d = Vector((math.sin(ph) * math.sin(th), -math.sin(ph) * math.cos(th), math.cos(ph)))
            hit = cb.ray_cast(c0, d)
            if hit[0] is None: hit = hb.ray_cast(c0, d)
            if hit[0] is None: break
            off = .0045 + .011 * (ph / 1.6) ** 1.6 + rnd.uniform(0, .0025)
            pts.append(np.array(hit[0]) + np.array(d) * off)
        if len(pts) < 5: continue
        if not front:
            p = pts[-1].copy(); h = hem + rnd.uniform(-.008, .008) + (.012 if abs(th) < 1.4 else 0)
            while p[2] > h:
                p = p + np.array([0, 0, -.011])
                if long and p[2] < 1.53:
                    # below the jaw: sweep behind the shoulders and settle on the upper back
                    k = min(1, (1.53 - p[2]) / .08)
                    ty = .135 + .03 * min(1, (1.45 - min(p[2], 1.45)) / .2)
                    p[1] = p[1] + (max(p[1], ty) - p[1]) * (.5 * k)
                    p[0] = p[0] * (1 - .05 * k)
                pts.append(p.copy())
            for j in (1, 2):
                q = pts[-j]; ax = np.array([0, .012, q[2]]); pts[-j] = q + (ax - q) * (.05 / j)
        P = np.array(pts); w = rnd.uniform(.011, .016)
        vs = []
        for i in range(len(P)):
            t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t /= (np.linalg.norm(t) + 1e-9)
            nr = P[i] - np.array([0, .012, min(P[i][2], 1.655)]); nr /= (np.linalg.norm(nr) + 1e-9)
            sd = np.cross(nr, t); sd /= (np.linalg.norm(sd) + 1e-9)
            ww = w * (1 - .35 * i / len(P))
            vs.append((bm.verts.new(Vector(P[i] - sd * ww / 2)), bm.verts.new(Vector(P[i] + sd * ww / 2))))
        u0 = rnd.choice((0, .5)); L = len(P) - 1
        for i in range(L):
            fc = bm.faces.new((vs[i][0], vs[i][1], vs[i + 1][1], vs[i + 1][0]))
            for l, uv in zip(fc.loops, ((u0, i / L), (u0 + .5, i / L), (u0 + .5, (i + 1) / L), (u0, (i + 1) / L))): l[uvl].uv = uv
    ob = from_bm('hair_cards', bm, m, rt); shade(ob, True, 0)
    return ob

def clips(arm):
    """same clips as v1/v2; blink amplitude adjusted for skin eyelids"""
    src = inspect.getsource(A.human_clips).replace('(-.95, 0, 0)', '(-.62, 0, 0)')
    ns = dict(A.__dict__); exec(src, ns); ns['human_clips'](arm)

human_hq3.keep_origin = False
ASSETS = {'ka_human_hq': human_hq3}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
