"""lineup.py out clip T0 T1 WxH samples "camx,y,z,tx,ty,tz,lens" name:x:y ...   people side by side, camera moves with the group"""
import bpy,sys,math,os
from mathutils import Vector
out,clip,T0,T1,wh,smp,camS=sys.argv[1:8]; T0,T1=float(T0),float(T1); os.makedirs(out,exist_ok=True); FPS=30
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; rigs=[]
for a in sys.argv[8:]:
    n,x,y=a.split(':'); old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.environ.get('DEMO','o/demo_')+f'{n}.glb'); new=[o for o in bpy.data.objects if o not in old]
    for o in new:
        if o.parent is None: o.location.x+=float(x); o.location.y+=float(y)
    rigs+=[o for o in new if o.type=='ARMATURE']
sys.path.insert(0,'/home/user/sclaplab/kuro-assets/src/person2'); import blmesh; blmesh.skin_light()
for ad in [o.animation_data for o in bpy.data.objects]+[k.animation_data for k in bpy.data.shape_keys]:
    if ad:
        ad.action=None
        for tr in ad.nla_tracks: tr.mute=tr.name.split('.')[0]!=clip
F=sc.render.fps
def at(t): f=t*F; sc.frame_set(int(f),subframe=f-int(f)); return sum((( r.matrix_world@r.pose.bones['hips'].head).y for r in rigs))/len(rigs)
ya,yb=at(T0),at(T1)
bpy.ops.mesh.primitive_plane_add(size=160); pl=bpy.context.object
m=bpy.data.materials.new('floor'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.55
tc=nt.nodes.new('ShaderNodeTexCoord'); br=nt.nodes.new('ShaderNodeTexBrick'); br.offset=0
for k,v in (('Scale',1),('Mortar Size',.012),('Mortar Smooth',.3),('Brick Width',.6),('Row Height',.6)): br.inputs[k].default_value=v
br.inputs['Color1'].default_value=(.20,.20,.205,1); br.inputs['Color2'].default_value=(.25,.25,.255,1); br.inputs['Mortar'].default_value=(.5,.5,.5,1); nt.links.new(tc.outputs['Object'],br.inputs['Vector']); nt.links.new(br.outputs['Color'],b.inputs['Base Color']); pl.data.materials.append(m)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.62,.72,.86,1); bg.inputs[1].default_value=.42
s=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); sc.collection.objects.link(s); s.data.energy=4.2; s.data.angle=.03; s.data.color=(1,.94,.86); s.rotation_euler=(math.radians(46),math.radians(0),math.radians(-32))
c=[float(q) for q in camS.split(',')]; cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=c[6]
W,H=map(int,wh.split('x')); sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.engine='CYCLES'; sc.cycles.samples=int(smp); sc.cycles.use_denoising=True; sc.render.use_persistent_data=True; sc.cycles.max_bounces=3; sc.cycles.transparent_max_bounces=16
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.3; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=93
N=int(round((T1-T0)*FPS)); st=int(os.environ.get('STEP',1)); of=int(os.environ.get('OFF',0))
for i in range(of,N,st):
    fn=f'{out}/{i:04d}.jpg'
    if os.path.exists(fn): continue
    at(T0+i/FPS); y=ya+(yb-ya)*i/max(N-1,1); loc=Vector((c[0],c[1]+y,c[2])); cam.location=loc; cam.rotation_euler=(Vector((c[3],c[4]+y,c[5]))-loc).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=fn; bpy.ops.render.render(write_still=True)
print('done')
