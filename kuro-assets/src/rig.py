"""Skeleton helpers: build an armature, skin rigid body parts to bones, and key bone clips (one glTF animation per clip).

Bone axis convention (all bones): local Z points to the character's front (-Y in Blender = +Z in three.js), so
  rotation X > 0  swings a bone's tip forward (legs/arms swing forward, spine bends forward, head nods down)
  rotation Z      swings it sideways (for a left limb (+x side) pointing down, Z > 0 moves it outward)
"""
import bpy, bmesh, math
from mathutils import Vector
from kit import link, from_bm, mat

def armature(name, parent, bones):
    """bones: list of (name, head, tail, parent_name or None). returns armature object"""
    ad = bpy.data.armatures.new(name)
    ob = bpy.data.objects.new(name, ad); link(ob, parent)
    for o in bpy.context.view_layer.objects: o.select_set(False)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for (bn, h, t, p) in bones:
        b = ad.edit_bones.new(bn); b.head = Vector(h); b.tail = Vector(t)
        d = (Vector(t) - Vector(h)).normalized()
        fwd = Vector((0, -1, 0)) if abs(d.y) < .9 else Vector((0, 0, 1))
        b.align_roll(fwd)
        if p: b.parent = eb[p]; b.use_connect = False
        eb[bn] = b
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in ob.pose.bones: pb.rotation_mode = 'XYZ'
    return ob

class Skin:
    """collect rigid parts (bmesh pieces) each bound to one bone (or a blend of two), then make one skinned mesh"""
    def __init__(self):
        self.bm = bmesh.new(); self.groups = {}; self.vw = []  # per-vertex list of (bone, w)
    def _add(self, verts, bone, mi, blend=None):
        for v in verts:
            if blend:
                b2, fz = blend  # blend with second bone by height function
                w = fz(v.co)
                self.vw.append((v, [(bone, 1 - w), (b2, w)]))
            else:
                self.vw.append((v, [(bone, 1.0)]))
            for f in v.link_faces: f.material_index = mi
    def sphere(self, c, r, bone, mi, scale=(1, 1, 1), seg=24, ring=12, blend=None):
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=ring, radius=r)
        vs = res['verts']
        for v in vs: v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2])) + Vector(c)
        self._add(vs, bone, mi, blend); return vs
    def capsule(self, a, b, r1, r2, bone, mi, seg=16, ring=10, blend=None):
        """tapered capsule from point a (radius r1) to b (radius r2)"""
        a = Vector(a); b = Vector(b); d = b - a; L = d.length; dn = d.normalized()
        up = Vector((0, 0, 1)) if abs(dn.z) < .95 else Vector((1, 0, 0))
        u = dn.cross(up).normalized(); w = dn.cross(u)
        rows = []
        prof = []
        for i in range(ring // 2 + 1):  # bottom hemisphere
            t = -math.pi / 2 + (math.pi / 2) * i / (ring // 2)
            prof.append((math.cos(t) * r1, math.sin(t) * r1))
        for i in range(1, 4):
            s = i / 4; prof.append((r1 + (r2 - r1) * s, L * s))
        for i in range(ring // 2 + 1):
            t = (math.pi / 2) * i / (ring // 2)
            prof.append((math.cos(t) * r2, L + math.sin(t) * r2))
        verts = []
        for (rr, zz) in prof:
            row = []
            for j in range(seg):
                ang = 2 * math.pi * j / seg
                p = a + dn * zz + (u * math.cos(ang) + w * math.sin(ang)) * rr
                row.append(self.bm.verts.new(p))
            rows.append(row); verts += row
        for r0, r1_ in zip(rows[:-1], rows[1:]):
            for j in range(seg):
                self.bm.faces.new((r0[j], r0[(j + 1) % seg], r1_[(j + 1) % seg], r1_[j]))
        self._add(verts, bone, mi, blend); return verts
    def box(self, c, size, bone, mi, blend=None):
        res = bmesh.ops.create_cube(self.bm, size=1.0); vs = res['verts']
        for v in vs: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + Vector(c)
        self._add(vs, bone, mi, blend); return vs
    def lathe(self, prof, c, bone, mi, n=24, blend=None, scale=(1, 1)):
        rows = []; verts = []
        for (r, z) in prof:
            row = []
            for j in range(n):
                a = 2 * math.pi * j / n
                row.append(self.bm.verts.new((c[0] + r * math.cos(a) * scale[0], c[1] + r * math.sin(a) * scale[1], c[2] + z)))
            rows.append(row); verts += row
        for r0, r1_ in zip(rows[:-1], rows[1:]):
            for j in range(n): self.bm.faces.new((r0[j], r0[(j + 1) % n], r1_[(j + 1) % n], r1_[j]))
        self.bm.faces.new(list(reversed(rows[0]))); self.bm.faces.new(rows[-1])
        self._add(verts, bone, mi, blend); return verts
    def done(self, name, mats, arm, smooth=True):
        self.bm.verts.index_update()
        idx = [(v.index, ws) for (v, ws) in self.vw]
        me = bpy.data.meshes.new(name); self.bm.to_mesh(me); self.bm.free()
        ob = bpy.data.objects.new(name, me); link(ob, arm)
        for m in mats: me.materials.append(m)
        for p in me.polygons: p.use_smooth = smooth
        vg = {}
        for (i, ws) in idx:
            for (bn, w) in ws:
                if w <= 1e-4: continue
                if bn not in vg: vg[bn] = ob.vertex_groups.new(name=bn)
                vg[bn].add([i], w, 'REPLACE')
        md = ob.modifiers.new('arm', 'ARMATURE'); md.object = arm
        return ob

def bone_clip(arm, name, rot=None, loc=None, dur=1.0, fps=30, cyclic=True):
    """rot/loc: {bone: [(sec, (x,y,z)), ...]}. Every bone gets keys (rest where not given) so clips don't leak into each other."""
    sc = bpy.context.scene; sc.render.fps = fps
    rot = rot or {}; loc = loc or {}
    ad = arm.animation_data or arm.animation_data_create()
    act = bpy.data.actions.new(f'{name}__{arm.name}')
    ad.action = act
    for pb in arm.pose.bones:
        rk = rot.get(pb.name, [(0, (0, 0, 0)), (dur, (0, 0, 0))])
        for (t, v) in rk:
            pb.rotation_euler = v; pb.keyframe_insert('rotation_euler', frame=1 + t * fps)
        lk = loc.get(pb.name, [(0, (0, 0, 0)), (dur, (0, 0, 0))])
        for (t, v) in lk:
            pb.location = v; pb.keyframe_insert('location', frame=1 + t * fps)
    for pb in arm.pose.bones:
        pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)
    tr = ad.nla_tracks.new(); tr.name = name
    tr.strips.new(name, 1, act)
    tr.mute = True
    ad.action = None
    return act

def cyc(dur, vals):
    """evenly spaced keys over dur, closing the loop: cyc(1, [a, b]) -> [(0,a),(.5,b),(1,a)]"""
    n = len(vals)
    return [(dur * i / n, vals[i]) for i in range(n)] + [(dur, vals[0])]
