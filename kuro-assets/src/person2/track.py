"""track.py demo.glb outdir clip T0 T1 WxH samples "x,y,z,tz,lens" : one person walking through the studio, camera and lights travel along"""
import bpy,sys,math,os
from mathutils import Vector
sys.path.insert(0,'/home/user/sclaplab/kuro-assets/src/person2'); import blmesh as B
glb,out,clip,T0,T1,wh,smp,cs=sys.argv[1:9]; T0,T1=float(T0),float(T1); os.makedirs(out,exist_ok=True); w,h=map(int,wh.split('x')); FPS=30
B.reset(); bpy.ops.import_scene.gltf(filepath=glb); sc=bpy.context.scene; B.skin_light(); rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for ad in [o.animation_data for o in bpy.data.objects]+[k.animation_data for k in bpy.data.shape_keys]:
    if ad:
        ad.action=None
        for tr in ad.nla_tracks: tr.mute=tr.name.split('.')[0]!=clip
F=sc.render.fps
def at(t): f=t*F; sc.frame_set(int(f),subframe=f-int(f)); return (rig.matrix_world@rig.pose.bones['hips'].head).y
ya,yb=at(T0),at(T1); cam=B.portrait(w,h,int(smp)); sc.render.use_persistent_data=True
L=[(l,l.location.copy()) for l in bpy.data.objects if l.type=='LIGHT']; g=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.polygons)==1][0]; m=g.data.materials[0]; nt=m.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); br=nt.nodes.new('ShaderNodeTexBrick'); br.offset=0
for k,v in (('Scale',1),('Mortar Size',.010),('Mortar Smooth',.3),('Brick Width',.5),('Row Height',.5)): br.inputs[k].default_value=v
br.inputs['Color1'].default_value=(.20,.205,.215,1); br.inputs['Color2'].default_value=(.22,.225,.235,1); br.inputs['Mortar'].default_value=(.42,.43,.44,1); nt.links.new(tc.outputs['Object'],br.inputs['Vector']); nt.links.new(br.outputs['Color'],b.inputs['Base Color'])
c=[float(q) for q in cs.split(',')]; cam.data.lens=c[4]; N=int(round((T1-T0)*FPS))
for i in range(int(os.environ.get('OFF',0)),N,int(os.environ.get('STEP',1))):
    fn=f'{out}/{i:04d}.jpg'
    if os.path.exists(fn): continue
    at(T0+i/FPS); y=ya+(yb-ya)*i/N
    for l,p in L: l.location=p+Vector((0,y,0))
    loc=Vector((c[0],c[1]+y,c[2])); cam.location=loc; cam.rotation_euler=(Vector((0,y,c[3]))-loc).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=fn; bpy.ops.render.render(write_still=True)
