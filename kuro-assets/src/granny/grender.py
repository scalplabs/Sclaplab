"""grender.py glb outprefix WxH samples "clip@sec;cam;opts|..."  opens the finished GLB in Blender like a user would. cam: x,y,z,tx,ty,tz,lens in Blender axes. opts: nohat, scooter, head (camera relative to the head), face=angry"""
import sys, pickle, numpy as np; sys.path[:0] = ['/home/user/sclaplab/kuro-assets/src/person2']
import bpy, blmesh as B
from mathutils import Vector
def load(glb, w, h, smp):
    B.reset(); cam = B.portrait(w, h, smp); bpy.ops.import_scene.gltf(filepath=glb)
    for m in bpy.data.materials:
        if m.name.startswith('skin') and m.use_nodes: b = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; b.inputs['Subsurface Weight'].default_value = .75; b.inputs['Subsurface Radius'].default_value = (1., .36, .18); b.inputs['Subsurface Scale'].default_value = .0022
    obs = [o for o in bpy.data.objects if o.name.split('.')[0] in ('mh_body', 'mh_skin')]; return cam
def play(name):
    for o in bpy.data.objects:
        for ad in (o.animation_data, o.data.shape_keys.animation_data if o.type == 'MESH' and o.data.shape_keys else None):
            if not ad: continue
            ad.action = None
            for t in ad.nla_tracks: t.mute = t.name != name; t.is_solo = False
def scooter(on):
    if on and not bpy.data.objects.get('sc_seat'):
        sys.path.insert(0, '/home/user/sclaplab/kuro-assets/src/granny'); S = pickle.load(open('/home/user/work/g/scooter.pkl', 'rb'))
        for k, m in S.items(): me = bpy.data.meshes.new('sc_' + k); me.from_pydata(B.Y2Z(m['P']).tolist(), [], m['F'].tolist()); me.materials.append(B.mat('sc_' + k, None, m['color'], .45)); o = bpy.data.objects.new('sc_' + k, me); bpy.context.scene.collection.objects.link(o)
    for o in bpy.data.objects:
        if o.name.startswith('sc_'): o.hide_render = not on
def hat(on):
    for n in ('hat', 'hat_neckcloth'): bpy.data.objects[n].hide_render = not on
    bpy.data.objects['hair'].data.shape_keys.key_blocks['under_hat'].value = 1. if on else 0.
def frame(sec):
    sc = bpy.context.scene; f = sec * sc.render.fps / sc.render.fps_base; sc.frame_set(int(f), subframe=f - int(f))
if __name__ == '__main__':
    glb, pre, wh, smp, jobs = sys.argv[1:6]; w, h = map(int, wh.split('x')); cam = load(glb, w, h, int(smp)); arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
    for i, j in enumerate(jobs.split('|')):
        a = j.split(';'); c, t = a[0].split('@'); opts = a[2].split(',') if len(a) > 2 else []; play(c); hat('nohat' not in opts); scooter('scooter' in opts); frame(float(t)); v = [float(x) for x in a[1].split(',')]; o = Vector((0, 0, 0))
        if 'head' in opts: o = arm.matrix_world @ arm.pose.bones['eye.L'].head * .5 + arm.matrix_world @ arm.pose.bones['eye.R'].head * .5
        if 'hand' in opts: o = arm.matrix_world @ arm.pose.bones['f_middle1.R'].head
        B.shot(cam, tuple(Vector(v[:3]) + o), tuple(Vector(v[3:6]) + o), v[6], f'{pre}{i}.jpg')
