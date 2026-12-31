import bpy, os, math, numpy as np
from mathutils import Vector
import mhbody as M
TX = M.A + 'textures/'
def Y2Z(P): P = np.asarray(P); return np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)       # glTF y-up -> Blender z-up (faces -y)
def Z2Y(P): P = np.asarray(P); return np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1)
def mesh_obj(name, P, sizes, fv, fuv=None, uv=None, keep=None, mats=()):
    """keep: bool per vertex; faces with a dropped vertex go away"""
    st = np.r_[0, np.cumsum(sizes)]; faces = [fv[a:b] for a, b in zip(st[:-1], st[1:])]; fu = [fuv[a:b] for a, b in zip(st[:-1], st[1:])] if fuv is not None else None
    if keep is not None: sel = [i for i, f in enumerate(faces) if keep[f].all()]
    else: sel = range(len(faces))
    used = np.zeros(len(P), bool)
    for i in sel: used[faces[i]] = True
    mp = np.cumsum(used) - 1; me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in P[used]], [], [[int(mp[v]) for v in dict.fromkeys(faces[i])] for i in sel])
    if fu is not None:
        l = me.uv_layers.new(name='UVMap'); k = 0
        for i in sel:
            seen = []
            for v, u in zip(faces[i], fu[i]):
                if v in seen: continue
                seen.append(v); l.data[k].uv = uv[u]; k += 1
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    a = me.attributes.new('src', 'INT', 'POINT'); a.data.foreach_set('value', np.where(used)[0].astype(np.int32))
    for m in mats: me.materials.append(m)
    me.shade_smooth(); return ob
def img(path, srgb=True):
    i = bpy.data.images.load(path, check_existing=True); i.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; return i
def mat(name, tex=None, color=(1, 1, 1), rough=.6, normal=None, nstr=1.0, alpha=False, sss=0, spec=.5, two=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    if tex:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(tex); 
        if color != (1, 1, 1):
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (*color, 1); nt.links.new(t.outputs[0], mx.inputs[6]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
        else: nt.links.new(t.outputs[0], b.inputs['Base Color'])
        if alpha: nt.links.new(t.outputs[1], b.inputs['Alpha'])
    else: b.inputs['Base Color'].default_value = (*color, 1)
    if normal:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(normal, False); n = nt.nodes.new('ShaderNodeNormalMap'); n.inputs[0].default_value = nstr; nt.links.new(t.outputs[0], n.inputs[1]); nt.links.new(n.outputs[0], b.inputs['Normal'])
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1, .35, .2); b.inputs['Subsurface Scale'].default_value = .008
    return m
def subdiv(ob, n):
    md = ob.modifiers.new('s', 'SUBSURF'); md.levels = md.render_levels = n; apply(ob)
def apply(ob):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); old = ob.data; ob.modifiers.clear(); ob.data = me
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def studio(w, h, samples=32, bg=(.52, .54, .57)):
    sc = bpy.context.scene; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (*bg, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .55
    def area(loc, tgt, size, e, col=(1, 1, 1)):
        l = bpy.data.objects.new('a', bpy.data.lights.new('a', 'AREA')); sc.collection.objects.link(l); l.data.size = size; l.data.energy = e; l.data.color = col; l.location = loc; l.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return l
    area((-2.6, -3.2, 3.2), (0, 0, 1.1), 1.2, 230, (1, .96, .9)); area((3.2, -2.0, 2.0), (0, 0, 1.1), 2.4, 60, (.9, .95, 1)); area((1.6, 3.2, 2.8), (0, 0, 1.3), 1.4, 150)
    bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.context.object; g.data.materials.append(mat('floor', color=(.30, .31, .33), rough=.7))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.render.use_persistent_data = True; sc.cycles.max_bounces = 5; sc.cycles.transparent_max_bounces = 24
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .2
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93; return cam
def shot(cam, loc, tgt, lens, out):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; bpy.context.scene.render.filepath = out; bpy.ops.render.render(write_still=True)
def skin_light():
    """glTF has no light-through-skin setting: turned on here for the Cycles renders. The three skin pieces become one object, or light stops at their borders"""
    obs = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.split('.')[0] in ('mh_body', 'mh_skin', 'mh_hands')]
    for rig in {o.parent for o in obs}:
        g = [o for o in obs if o.parent == rig]; a = [o for o in g if o.name.startswith('mh_body')]
        if a and len(g) > 1:
            bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in g]; bpy.context.view_layer.objects.active = a[0]; bpy.ops.object.join()
    for m in bpy.data.materials:
        if m.name.startswith('skin') and m.use_nodes:
            b = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; b.inputs['Subsurface Weight'].default_value = .75; b.inputs['Subsurface Radius'].default_value = (1., .36, .18); b.inputs['Subsurface Scale'].default_value = .0030
def portrait(w, h, samples=32):
    """soft window from the front left, dim fill, two rims, dark grey room: shows skin and cloth relief"""
    cam = studio(w, h, samples); sc = bpy.context.scene
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    n = sc.world.node_tree.nodes['Background']; n.inputs[0].default_value = (.40, .43, .47, 1); n.inputs[1].default_value = .42
    for loc, size, e, col in (((-2.5, -2.6, 2.7), 1.5, 215, (1, .955, .90)), ((3.4, -2.2, 1.7), 2.4, 34, (.88, .94, 1)), ((2.3, 2.6, 2.6), .9, 150, (.95, .98, 1)), ((-2.2, 2.8, 2.3), .9, 70, (1, .97, .93))):
        l = bpy.data.objects.new('a', bpy.data.lights.new('a', 'AREA')); sc.collection.objects.link(l); l.data.size = size; l.data.energy = e; l.data.color = col; l.location = loc; l.rotation_euler = (Vector((0, 0, 1.15)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.view_settings.exposure = .35; return cam
