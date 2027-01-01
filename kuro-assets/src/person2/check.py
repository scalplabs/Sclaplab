"""ck.py glb out.jpg cols WxH samples "clip@t|camera;..." one load, many stills in a sheet. camera: F.. relative to the eyes, else relative to the hips"""
import sys,os; sys.path.insert(0,'/home/user/sclaplab/kuro-assets/src/person2')
import bpy; from mathutils import Vector; from PIL import Image
import blmesh as B
glb,out,cols,wh,smp,L=sys.argv[1:7]; cols=int(cols); w,h=map(int,wh.split('x')); B.reset(); bpy.ops.import_scene.gltf(filepath=glb); sc=bpy.context.scene; B.skin_light(); cam=B.portrait(w,h,int(smp)); lt=[(l,l.location.copy()) for l in bpy.data.objects if l.type=='LIGHT']; rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
L=[x for x in L.split(';') if x]; S=Image.new('RGB',(cols*(w+4),-(-len(L)//cols)*(h+4)),'white')
for i,x in enumerate(L):
    ct,q=x.split('|'); clip,t=ct.split('@')
    for o in bpy.data.objects:
        for ad in (o.animation_data, o.data.shape_keys.animation_data if o.type=='MESH' and o.data.shape_keys else None):
            if ad:
                ad.action=None
                for tr in ad.nla_tracks: tr.mute=tr.name!=clip
    f=float(t)*sc.render.fps; sc.frame_set(int(f),subframe=f-int(f)); c=rig.matrix_world@rig.pose.bones['hips'].head
    for l,p in lt: l.location=p+Vector((c.x,c.y,0))
    E=sum((rig.matrix_world@rig.pose.bones[n].head for n in ('eye.L','eye.R')),Vector())/2; r=q[0]=='F'; a=[float(v) for v in q.lstrip('F').split(',')]; o=E if r else Vector((c.x,c.y,0)); fn=out[:-4]+f'_{i}.jpg'
    B.shot(cam,tuple(o+Vector(a[:3])),tuple(o+Vector(a[3:6])),a[6],fn); S.paste(Image.open(fn),((i%cols)*(w+4),(i//cols)*(h+4)))
S.save(out,quality=90)
