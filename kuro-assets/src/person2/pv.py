"""pv.py glb outprefix WxH samples clip@t "x,y,z,tx,ty,tz,lens;..."  (camera relative to the hips on the floor) """
import sys,math; sys.path.insert(0,'/home/user/sclaplab/kuro-assets/src/person2')
import bpy; from mathutils import Vector
import blmesh as B
glb,pre,wh,smp,ct,shots=sys.argv[1:7]; clip,t=ct.split('@'); t=float(t); w,h=map(int,wh.split('x'))
B.reset(); bpy.ops.import_scene.gltf(filepath=glb); sc=bpy.context.scene
for o in bpy.data.objects:
    for ad in (o.animation_data, o.data.shape_keys.animation_data if o.type=='MESH' and o.data.shape_keys else None):
        if ad:
            ad.action=None
            for tr in ad.nla_tracks: tr.mute=tr.name!=clip
rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; f=t*sc.render.fps; sc.frame_set(int(f),subframe=f-int(f)); c=rig.matrix_world@rig.pose.bones['hips'].head
if len(sys.argv)>7: exec(sys.argv[7])
cam=B.studio(w,h,int(smp)); 
for l in bpy.data.objects:
    if l.type=='LIGHT': l.location+=Vector((c.x,c.y,0)); l.data.energy*=.8
for i,q in enumerate(shots.split(';')): a=[float(x) for x in q.split(',')]; B.shot(cam,(a[0]+c.x,a[1]+c.y,a[2]),(a[3]+c.x,a[4]+c.y,a[5]),a[6],f'{pre}_{i}.jpg')
