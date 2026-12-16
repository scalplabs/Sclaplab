"""KURO asset kit: small helpers for building props in Blender (bpy) and exporting GLB.

Conventions (match KURO three.js scenes):
  - meters, Y-up after export (Blender Z-up is converted by the glTF exporter)
  - origin at the floor/contact point, centered in X/Z
  - front of the object faces +Z in three.js  (= -Y in Blender)
  - one root empty named after the asset; moving parts are separate named children
  - screen surfaces use a material named 'Screen' with a 0..1 UV so a canvas texture can be swapped in
"""
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TEX = os.path.join(ROOT, 'tex')
GLB = os.path.join(ROOT, 'glb')
os.makedirs(TEX, exist_ok=True); os.makedirs(GLB, exist_ok=True)

# ---------------------------------------------------------------- scene
def reset():
    _CLIPS.clear() if '_CLIPS' in globals() else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for m in list(bpy.data.materials): bpy.data.materials.remove(m)
    _MATS.clear()

def root(name):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    return e

def link(ob, parent=None):
    if ob.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob

# ---------------------------------------------------------------- color / materials
def lin(h):
    """'#rrggbb' or 0xrrggbb (sRGB) -> linear rgba"""
    if isinstance(h, str): h = int(h.lstrip('#'), 16)
    c = [((h >> 16) & 255) / 255, ((h >> 8) & 255) / 255, (h & 255) / 255]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*c, 1.0)

_MATS = {}
def mat(name, color=0xcccccc, metal=0.0, rough=0.5, emit=None, emit_s=0.0, transm=0.0,
        alpha=1.0, ior=1.45, coat=0.0, tex=None, rtex=None, ntex=None, nstr=1.0, double=False, tex_alpha=False, emit_tex=False):
    """Principled material that exports cleanly to glTF.
    tex/rtex/ntex: file names in kuro-assets/tex (base color / roughness(grayscale) / normal map)"""
    if name in _MATS: return _MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(color)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    b.inputs['IOR'].default_value = ior
    if coat: b.inputs['Coat Weight'].default_value = coat
    if emit is not None:
        b.inputs['Emission Color'].default_value = lin(emit)
        b.inputs['Emission Strength'].default_value = emit_s
    if transm:
        b.inputs['Transmission Weight'].default_value = transm
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        m.surface_render_method = 'BLENDED'
    m.use_backface_culling = not double
    def img(fn, noncolor):
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(os.path.join(TEX, fn), check_existing=True)
        if noncolor: n.image.colorspace_settings.name = 'Non-Color'
        return n
    if tex:
        n = img(tex, False)
        if color != 0xffffff and color != 0xcccccc:   # tint: multiply
            mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
            mix.inputs['Factor'].default_value = 1.0
            nt.links.new(n.outputs['Color'], mix.inputs['A']); mix.inputs['B'].default_value = lin(color)
            nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
        else:
            nt.links.new(n.outputs['Color'], b.inputs['Base Color'])
        if tex_alpha:
            nt.links.new(n.outputs['Alpha'], b.inputs['Alpha']); m.surface_render_method = 'BLENDED'
        if emit_tex:
            nt.links.new(n.outputs['Color'], b.inputs['Emission Color'])
    if rtex:
        n = img(rtex, True)
        # glTF wants roughness in G (and metal in B) of one image; the exporter packs this for us
        sep = nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(n.outputs['Color'], sep.inputs['Color'])
        nt.links.new(sep.outputs['Green'], b.inputs['Roughness'])
    if ntex:
        n = img(ntex, True)
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = nstr
        nt.links.new(n.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    _MATS[name] = m
    return m

# ---------------------------------------------------------------- mesh building
def mesh_obj(name, verts, faces, m=None, parent=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate(); me.update()
    ob = bpy.data.objects.new(name, me); link(ob, parent)
    if m: me.materials.append(m)
    if smooth: shade(ob, smooth=True)
    return ob

def from_bm(name, bm, m=None, parent=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); link(ob, parent)
    if m: me.materials.append(m)
    return ob

def shade(ob, smooth=True, angle=35):
    me = ob.data
    for p in me.polygons: p.use_smooth = smooth
    if smooth and angle:
        # emulate auto smooth: mark sharp edges above angle
        bm = bmesh.new(); bm.from_mesh(me)
        for e in bm.edges:
            if len(e.link_faces) == 2:
                a = e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)
                e.smooth = a < math.radians(angle)
        bm.to_mesh(me); bm.free()
    return ob

def bevel(ob, w=0.003, seg=2, angle=40, harden=True):
    md = ob.modifiers.new('bevel', 'BEVEL'); md.width = w; md.segments = seg
    md.limit_method = 'ANGLE'; md.angle_limit = math.radians(angle); md.harden_normals = False
    return ob

def subsurf(ob, lv=2):
    md = ob.modifiers.new('sub', 'SUBSURF'); md.levels = lv; md.render_levels = lv
    return ob

def solidify(ob, t=0.002, off=-1):
    md = ob.modifiers.new('solid', 'SOLIDIFY'); md.thickness = t; md.offset = off
    return ob

def box(name, size, loc=(0, 0, 0), m=None, parent=None, bev=0.0, seg=2, rot=(0, 0, 0)):
    """size=(x,y,z) full extents, loc=center"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    ob = from_bm(name, bm, m, parent)
    ob.location = loc; ob.rotation_euler = rot
    if bev: bevel(ob, bev, seg)
    return ob

def cyl(name, r, h, loc=(0, 0, 0), m=None, parent=None, n=48, r2=None, rot=(0, 0, 0), bev=0.0, smooth=True, cap=True):
    """cylinder with base at loc (z up), height h; r2 = top radius"""
    r2 = r if r2 is None else r2
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=n, radius1=r, radius2=r2, depth=h)
    bmesh.ops.translate(bm, vec=Vector((0, 0, h / 2)), verts=bm.verts)
    ob = from_bm(name, bm, m, parent)
    ob.location = loc; ob.rotation_euler = rot
    if smooth: shade(ob, True, 40)
    if bev: bevel(ob, bev, 2)
    return ob

def sphere(name, r, loc=(0, 0, 0), m=None, parent=None, seg=48, ring=24, scale=(1, 1, 1)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r)
    ob = from_bm(name, bm, m, parent); ob.location = loc; ob.scale = scale
    shade(ob, True, 0)
    return ob

def torus(name, R, r, loc=(0, 0, 0), m=None, parent=None, n=48, nr=16, rot=(0, 0, 0), arc=2 * math.pi, a0=0.0):
    verts, faces = [], []
    full = abs(arc - 2 * math.pi) < 1e-6
    nn = n if full else n + 1
    for i in range(nn):
        a = a0 + arc * i / n
        c = Vector((math.cos(a) * R, math.sin(a) * R, 0))
        out = Vector((math.cos(a), math.sin(a), 0))
        for j in range(nr):
            b = 2 * math.pi * j / nr
            verts.append(c + out * (r * math.cos(b)) + Vector((0, 0, r * math.sin(b))))
    for i in range(n):
        i2 = (i + 1) % nn if full else i + 1
        for j in range(nr):
            j2 = (j + 1) % nr
            faces.append((i * nr + j, i2 * nr + j, i2 * nr + j2, i * nr + j2))
    if not full:
        faces.append(tuple(range(nr - 1, -1, -1))); faces.append(tuple(n * nr + j for j in range(nr)))
    ob = mesh_obj(name, verts, faces, m, parent, smooth=True)
    ob.location = loc; ob.rotation_euler = rot
    return ob

def lathe(name, prof, loc=(0, 0, 0), m=None, parent=None, n=64, smooth=True, angle=30, close_top=True, close_bot=True):
    """prof: list of (r, z) from bottom to top. r=0 points collapse to the axis."""
    verts, faces = [], []
    rings = []
    for (r, z) in prof:
        if r <= 1e-6:
            rings.append([len(verts)]); verts.append((0, 0, z))
        else:
            idx = []
            for i in range(n):
                a = 2 * math.pi * i / n
                idx.append(len(verts)); verts.append((r * math.cos(a), r * math.sin(a), z))
            rings.append(idx)
    for a, b in zip(rings[:-1], rings[1:]):
        if len(a) == 1 and len(b) == 1: continue
        if len(a) == 1:
            for i in range(n): faces.append((a[0], b[i], b[(i + 1) % n]))
        elif len(b) == 1:
            for i in range(n): faces.append((a[i], b[0], a[(i + 1) % n]))
        else:
            for i in range(n): faces.append((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if close_bot and len(rings[0]) > 1: faces.append(tuple(reversed(rings[0])))
    if close_top and len(rings[-1]) > 1: faces.append(tuple(rings[-1]))
    ob = mesh_obj(name, verts, faces, m, parent)
    ob.location = loc
    shade(ob, smooth, angle)
    return ob

def tube(name, pts, r, m=None, parent=None, nr=12, closed=False, caps=True):
    """sweep a circle of radius r along a polyline of Vectors (parallel-transport frames)"""
    P = [Vector(p) for p in pts]
    N = len(P)
    T = []
    for i in range(N):
        if closed: t = P[(i + 1) % N] - P[i - 1]
        else: t = P[min(i + 1, N - 1)] - P[max(i - 1, 0)]
        T.append(t.normalized())
    up = Vector((0, 0, 1)) if abs(T[0].z) < .9 else Vector((1, 0, 0))
    nrm = T[0].cross(up).normalized()
    verts, faces = [], []
    for i in range(N):
        if i:
            nrm = nrm - T[i] * nrm.dot(T[i]); nrm.normalize()
        bi = T[i].cross(nrm)
        for j in range(nr):
            b = 2 * math.pi * j / nr
            verts.append(P[i] + (nrm * math.cos(b) + bi * math.sin(b)) * r)
    segs = N if closed else N - 1
    for i in range(segs):
        i2 = (i + 1) % N
        for j in range(nr):
            j2 = (j + 1) % nr
            faces.append((i * nr + j, i * nr + j2, i2 * nr + j2, i2 * nr + j))
    if caps and not closed:
        faces.append(tuple(range(nr - 1, -1, -1)))
        faces.append(tuple((N - 1) * nr + j for j in range(nr)))
    return mesh_obj(name, verts, faces, m, parent, smooth=True)

def bezier_pts(ctrl, n=24):
    """cubic bezier through 4 control points -> list of Vectors"""
    p0, p1, p2, p3 = [Vector(c) for c in ctrl]
    out = []
    for i in range(n + 1):
        t = i / n
        out.append((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3)
    return out

def arc_pts(c, R, a0, a1, n=24, plane='xz'):
    out = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        if plane == 'xz': out.append(Vector((c[0] + R * math.cos(a), c[1], c[2] + R * math.sin(a))))
        elif plane == 'xy': out.append(Vector((c[0] + R * math.cos(a), c[1] + R * math.sin(a), c[2])))
        else: out.append(Vector((c[0], c[1] + R * math.cos(a), c[2] + R * math.sin(a))))
    return out

def extrude_shape(name, pts2d, depth, m=None, parent=None, axis='y', bev=0.0):
    """extrude a 2D polygon (x, z) along -y/+y (centered) -> front-facing plate"""
    bm = bmesh.new()
    vs = [bm.verts.new((x, 0, z)) for (x, z) in pts2d]
    f = bm.faces.new(vs)
    bmesh.ops.recalc_face_normals(bm, faces=[f])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    nv = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=Vector((0, depth, 0)), verts=nv)
    bmesh.ops.translate(bm, vec=Vector((0, -depth / 2, 0)), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = from_bm(name, bm, m, parent)
    if bev: bevel(ob, bev, 2)
    return ob

def text(name, s, size, loc, m=None, parent=None, depth=0.002, align='CENTER', rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.size = size; cu.extrude = depth
    cu.align_x = align
    ob = bpy.data.objects.new(name, cu); link(ob, parent); ob.location = loc; ob.rotation_euler = rot
    if m: cu.materials.append(m)
    return ob

# ---------------------------------------------------------------- uv helpers
def uv_box(ob, size=1.0, off=(0, 0)):
    """axis-aligned box projection in object space; size = meters per texture repeat"""
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            co = l.vert.co
            if ax == 0: u, v = co.y, co.z
            elif ax == 1: u, v = co.x, co.z
            else: u, v = co.x, co.y
            l[uv].uv = (u / size + off[0], v / size + off[1])
    bm.to_mesh(me); bm.free()
    return ob

def uv_cyl(ob, size=1.0, h=None):
    """cylindrical projection around z (u wraps 0..1 * circumference/size)"""
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        cx = sum((l.vert.co.x for l in f.loops)) / len(f.loops)
        cy = sum((l.vert.co.y for l in f.loops)) / len(f.loops)
        ac = math.atan2(cy, cx)
        for l in f.loops:
            co = l.vert.co
            a = math.atan2(co.y, co.x)
            if a - ac > math.pi: a -= 2 * math.pi
            if ac - a > math.pi: a += 2 * math.pi
            r = math.hypot(co.x, co.y)
            if abs(f.normal.z) > .7:
                l[uv].uv = (co.x / size + .5, co.y / size + .5)
            else:
                l[uv].uv = (a / (2 * math.pi), co.z / (size if h is None else h))
    bm.to_mesh(me); bm.free()
    return ob

def uv_plane(ob, axis='y'):
    """fit the object's bbox to 0..1 on the plane facing -y (front). Used for 'Screen' meshes."""
    me = ob.data
    xs = [v.co.x for v in me.vertices]; zs = [v.co.z for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    bm = bmesh.new(); bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops:
            co = l.vert.co
            if axis == 'y':
                l[uv].uv = ((co.x - min(xs)) / (max(xs) - min(xs) + 1e-9), (co.z - min(zs)) / (max(zs) - min(zs) + 1e-9))
            else:
                l[uv].uv = ((co.x - min(xs)) / (max(xs) - min(xs) + 1e-9), (co.y - min(ys)) / (max(ys) - min(ys) + 1e-9))
    bm.to_mesh(me); bm.free()

# ---------------------------------------------------------------- transforms / finishing
def apply_all(ob):
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.view_layer.objects: o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

def dup(ob, name=None, loc=None, rot=None, scale=None, parent='same'):
    o2 = ob.copy(); o2.data = ob.data  # linked data: cheaper; exporter instances it
    o2.name = name or ob.name + '_d'
    link(o2, ob.parent if parent == 'same' else parent)
    if loc is not None: o2.location = loc
    if rot is not None: o2.rotation_euler = rot
    if scale is not None: o2.scale = scale
    return o2

def join(name, obs, parent=None):
    """join meshes (applies modifiers first). Keeps materials."""
    obs = [o for o in obs if o]
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new(); mats = []
    for o in obs:
        ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev)
        me.transform(o.matrix_world)
        mi = []
        for m in me.materials:
            if m not in mats: mats.append(m)
            mi.append(mats.index(m))
        tmp = bmesh.new(); tmp.from_mesh(me)
        for f in tmp.faces: f.material_index = mi[f.material_index] if mi else 0
        tm = bpy.data.meshes.new('tmp'); tmp.to_mesh(tm); tmp.free()
        bm.from_mesh(tm)
        bpy.data.meshes.remove(tm); bpy.data.meshes.remove(me)
    for o in obs: bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    ob = bpy.data.objects.new(name, me); link(ob, parent)
    if parent is not None: ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob

def ground(rt):
    """move all children so the lowest point is z=0 and xy centered on bbox"""
    bpy.context.view_layer.update()
    mn = Vector((1e9, 1e9, 1e9)); mx = -mn
    for o in rt.children_recursive:
        if o.type != 'MESH': continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    d = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    for o in rt.children: o.location -= d
    return mx - mn

def _rest_pose(rt):
    """local TRS (glTF Y-up) of every animated object at the current (rest) frame"""
    out = {}
    for o in [rt] + list(rt.children_recursive):
        if o.type == 'ARMATURE' or o.parent_type == 'BONE' or (o.parent and o.parent.type == 'ARMATURE'): continue
        if any(m.type == 'ARMATURE' for m in getattr(o, 'modifiers', [])): continue
        t, q, sc = o.matrix_local.decompose()
        out[o.name] = {'translation': [t.x, t.z, -t.y], 'rotation': [q.x, q.z, -q.y, q.w], 'scale': [sc.x, sc.z, sc.y]}
    return out

def _patch_glb(path, pose):
    """write the rest pose into the GLB's node transforms (the exporter leaves frame-1 values there)"""
    import json, struct
    with open(path, 'rb') as f: data = f.read()
    magic, ver, _ = struct.unpack('<III', data[:12]); jl, jt = struct.unpack('<II', data[12:20])
    j = json.loads(data[20:20 + jl]); rest_bytes = data[20 + jl:]
    hit = 0
    for n in j.get('nodes', []):
        p = pose.get(n.get('name'))
        if not p or 'matrix' in n: continue
        for k, v in p.items():
            n[k] = [round(x, 6) for x in v]
        hit += 1
    js = json.dumps(j, separators=(',', ':')).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    body = struct.pack('<II', len(js), jt) + js + rest_bytes
    with open(path, 'wb') as f: f.write(struct.pack('<III', magic, ver, 12 + len(body)) + body)
    return hit

def export(rt, name):
    bpy.context.view_layer.update()
    pose = _rest_pose(rt)
    for o in bpy.context.view_layer.objects: o.select_set(False)
    rt.select_set(True)
    for o in rt.children_recursive: o.select_set(True)
    path = os.path.join(GLB, name + '.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
                              export_apply=True, export_yup=True, export_image_format='AUTO',
                              export_jpeg_quality=88, export_extras=False, export_cameras=False,
                              export_lights=False, export_animations=True, export_animation_mode='NLA_TRACKS',
                              **{'export_force_sampling': True, 'export_frame_range': False, **EXPORT_OPTS})
    if pose: _patch_glb(path, pose)
    tris = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for o in rt.children_recursive:
        if o.type == 'MESH':
            me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); tris += len(me.loop_triangles); o.evaluated_get(dg).to_mesh_clear()
    print(f'EXPORT {name} tris={tris} size={os.path.getsize(path) // 1024}KB')
    return path

REST = [0.0]
EXPORT_OPTS = {}   # per-script overrides for the glTF exporter (e.g. no forced sampling for big animated sets)
def rest(t):
    """the pose (in seconds on the clip timeline) that the GLB's default node transforms will have"""
    REST[0] = t

def build(name, fn):
    reset(); REST[0] = 0.0
    rt = root(name)
    fn(rt)
    bpy.context.scene.frame_set(int(round(1 + REST[0] * 30)))
    if getattr(fn, 'keep_origin', False):
        bpy.context.view_layer.update()
        mn = Vector((1e9,) * 3); mx = -mn
        for o in rt.children_recursive:
            if o.type != 'MESH': continue
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
        dims = mx - mn
    else:
        dims = ground(rt)
    print(f'DIMS {name} w={dims.x:.3f} d={dims.y:.3f} h={dims.z:.3f}')
    return export(rt, name)

# ---------------------------------------------------------------- animation clips (exported as glTF animations, one clip per name)
_CLIPS = {}
def clip(ob, name, path, keys, index=-1, linear=False, fps=30):
    """keys: list of (seconds, value). value is a tuple for vector props when index=-1.
    All objects keyed with the same clip name end up in ONE glTF animation called `name`."""
    sc = bpy.context.scene; sc.render.fps = fps
    ad = ob.animation_data or ob.animation_data_create()
    key = (ob.name, name)
    tr = None
    for t in ad.nla_tracks:
        if t.name == name: tr = t
    if key in _CLIPS and tr is not None:
        act = _CLIPS[key]
        for st in list(tr.strips): tr.strips.remove(st)
    else:
        act = bpy.data.actions.new(f'{name}__{ob.name}'); _CLIPS[key] = act
    ad.action = act
    for (t, v) in keys:
        f = 1 + t * fps
        if index == -1:
            setattr(ob, path, v); ob.keyframe_insert(path, frame=f)
        else:
            getattr(ob, path)[index] = v; ob.keyframe_insert(path, index=index, frame=f)
    if linear:
        def fcs(a):
            if hasattr(a, 'fcurves'): return list(a.fcurves)
            out = []
            for l in a.layers:
                for s in l.strips:
                    for cb in s.channelbags: out += list(cb.fcurves)
            return out
        for fc in fcs(act):
            if fc.data_path != path: continue
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    if tr is None:
        tr = ad.nla_tracks.new(); tr.name = name
    tr.strips.new(name, int(act.frame_range[0]), act)
    ad.action = None
    return act

def set_origin(ob, z=None, co=None):
    """move object origin to (0,0,z) in its local space (mesh shifted so nothing moves visually)"""
    c = Vector(co) if co is not None else Vector((0, 0, z))
    ob.data.transform(Matrix.Translation(-c))
    ob.location = ob.location + c

def to_mesh(ob):
    """convert a text/curve object to a mesh object in place"""
    for o in bpy.context.view_layer.objects: o.select_set(False)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.convert(target='MESH')
    return bpy.context.view_layer.objects.active

def crumple(name, r, loc, m, parent, seed=0, sub=3, amt=.35):
    from mathutils import noise as _n
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts:
        d = _n.noise(v.co * (6 / r) + Vector((seed, seed * 2, 0))) * .6 + _n.noise(v.co * (14 / r) + Vector((0, seed, 3))) * .4
        v.co *= 1 + amt * d
    ob = from_bm(name, bm, m, parent); ob.location = loc
    shade(ob, True, 25)
    return ob

# ---------------------------------------------------------------- multi-part mesh builder (many boxes/cylinders -> one object, several materials)
class MB:
    """mb = MB(); mb.box((sx,sy,sz), (cx,cy,cz), mi); mb.cyl(r, h, (x,y,z), mi); ob = mb.done('name', [mat0, mat1], parent)"""
    def __init__(self, eps=0.0008):
        self.bm = bmesh.new(); self.eps = eps
    def _tag(self, geom_verts, mi):
        fs = set()
        for v in geom_verts:
            for f in v.link_faces: fs.add(f)
        for f in fs: f.material_index = mi
    def box(self, size, c, mi=0, rz=0.0, rx=0.0, ry=0.0):
        r = bmesh.ops.create_cube(self.bm, size=1.0)
        vs = r['verts']
        self.n = getattr(self, 'n', 0) + 1
        e = self.eps * (1 + (self.n % 7) * .6)   # tiny, varying shrink so overlapping boxes never share a coplanar face
        bmesh.ops.scale(self.bm, vec=Vector([max(1e-5, a - e) for a in size]), verts=vs)
        if rx or ry or rz:
            from mathutils import Euler
            bmesh.ops.rotate(self.bm, cent=Vector((0, 0, 0)), matrix=Euler((rx, ry, rz)).to_matrix(), verts=vs)
        bmesh.ops.translate(self.bm, vec=Vector(c), verts=vs)
        self._tag(vs, mi); return vs
    def cyl(self, r, h, c, mi=0, n=16, r2=None, axis='z'):
        r2 = r if r2 is None else r2
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=n, radius1=r, radius2=r2, depth=h)
        vs = res['verts']
        bmesh.ops.translate(self.bm, vec=Vector((0, 0, h / 2)), verts=vs)
        if axis != 'z':
            from mathutils import Euler
            e = Euler((0, math.pi / 2, 0)) if axis == 'x' else Euler((-math.pi / 2, 0, 0))
            bmesh.ops.rotate(self.bm, cent=Vector((0, 0, 0)), matrix=e.to_matrix(), verts=vs)
        bmesh.ops.translate(self.bm, vec=Vector(c), verts=vs)
        self._tag(vs, mi); return vs
    def quad(self, pts, mi=0):
        vs = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(vs); f.material_index = mi; return vs
    def done(self, name, mats, parent=None, uv=1.0, bev=0.0):
        ob = from_bm(name, self.bm, None, parent)
        for m in mats: ob.data.materials.append(m)
        if uv: uv_box(ob, uv)
        if bev: bevel(ob, bev, 1)
        return ob

def window_grid(mb, face, W, D, z0, floors, fh, cols, ww, wh, mi_glass, mi_frame, mi_lit=None, lit=0.0, seed=0, margin=None, sill=True, skip=()):
    """windows on one face of a W(x) x D(y) block. face in '-y','+y','-x','+x'. glass pane sits 1cm proud of the wall, with a frame."""
    rnd = random.Random(seed)
    L = W if face in ('-y', '+y') else D
    margin = L / cols if margin is None else margin
    for f in range(floors):
        zc = z0 + f * fh + fh * .5
        for c in range(cols):
            if (f, c) in skip: continue
            u = -L / 2 + (c + .5) * (L / cols)
            mi = mi_lit if (mi_lit is not None and rnd.random() < lit) else mi_glass
            t = .03; fr = .05
            if face == '-y': P = lambda a, b, cc: ((u + a, -D / 2 + b, zc + cc))
            elif face == '+y': P = lambda a, b, cc: ((-(u + a), D / 2 - b, zc + cc))
            elif face == '-x': P = lambda a, b, cc: ((-W / 2 + b, -(u + a), zc + cc))
            else: P = lambda a, b, cc: ((W / 2 - b, u + a, zc + cc))
            sx = (ww, t, wh) if face in ('-y', '+y') else (t, ww, wh)
            mb.box(sx, P(0, -.01, 0), mi)
            hor = (ww + fr * 2, t * 2, fr) if face in ('-y', '+y') else (t * 2, ww + fr * 2, fr)
            ver = (fr, t * 2, wh) if face in ('-y', '+y') else (t * 2, fr, wh)
            mb.box(hor, P(0, -.02, wh / 2 + fr / 2), mi_frame); mb.box(hor, P(0, -.02, -wh / 2 - fr / 2), mi_frame)
            mb.box(ver, P(-ww / 2 - fr / 2, -.02, 0), mi_frame); mb.box(ver, P(ww / 2 + fr / 2, -.02, 0), mi_frame)
            mb.box(ver if True else None, P(0, -.025, 0), mi_frame) if ww > 1.2 else None
            if sill:
                s = (ww + .16, .12, .05) if face in ('-y', '+y') else (.12, ww + .16, .05)
                mb.box(s, P(0, -.05, -wh / 2 - fr - .025), mi_frame)

def boolean(ob, cutters, op='DIFFERENCE', self_=False):
    """apply boolean(s) to ob and delete the cutter objects"""
    if not isinstance(cutters, (list, tuple)): cutters = [cutters]
    for c in cutters:
        m = ob.modifiers.new('bool', 'BOOLEAN'); m.operation = op; m.object = c; m.solver = 'EXACT'
        if self_: m.use_self = True
        for o in bpy.context.view_layer.objects: o.select_set(False)
        bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        bpy.ops.object.modifier_apply(modifier=m.name)
    for c in cutters: bpy.data.objects.remove(c)
    return ob
