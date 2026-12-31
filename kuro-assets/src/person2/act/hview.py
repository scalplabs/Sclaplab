"""quick pictures of posed meshes: hview(list of (P,F,color)), cams list (dir, up, centre, width) -> one sheet"""
import bpy, numpy as np
from mathutils import Vector, Matrix
def view(meshes, cams, out, size=420, smp=12):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    for P, F, c in meshes:
        me = bpy.data.meshes.new('m'); me.from_pydata(P.tolist(), [], [[i for i in f if i >= 0] for f in F.tolist()]); me.update()
        for q in me.polygons: q.use_smooth = len(P) > 100
        o = bpy.data.objects.new('m', me); sc.collection.objects.link(o); m = bpy.data.materials.new('m'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .5; me.materials.append(m)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .5, .5, 1); sc.render.engine = 'CYCLES'; sc.cycles.samples = smp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; sc.render.resolution_x = sc.render.resolution_y = size; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_start = .001; L = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); L.data.energy = 3; sc.collection.objects.link(L); from PIL import Image; ims = []
    for k, (d, up, c, wd) in enumerate(cams):
        d = np.array(d, float); d /= np.linalg.norm(d); x = np.cross(up, d); x /= np.linalg.norm(x); y = np.cross(d, x); M = Matrix(np.vstack([np.c_[x, y, d, np.array(c) + d * 1.], [0, 0, 0, 1]]).tolist()); cam.matrix_world = M; cam.data.ortho_scale = wd; L.matrix_world = M @ Matrix.Rotation(.6, 4, 'X') @ Matrix.Rotation(-.5, 4, 'Y'); sc.render.filepath = f'/tmp/hv{k}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(f'/tmp/hv{k}.png').convert('RGB'))
    s = Image.new('RGB', (size * len(ims), size)); [s.paste(i, (size * k, 0)) for k, i in enumerate(ims)]; s.save(out)
