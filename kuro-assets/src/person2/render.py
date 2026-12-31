"""render.py glb clip out_dir shot T0 T1 WxH samples [fps]   shot: follow:x,y,z/lens/ty  | pan:x,y,z/lens/ty"""
import bpy,sys,math,os,time
from mathutils import Vector
glb,clip,out,shot,T0,T1,wh,smp=sys.argv[1:9]; T0=float(T0);T1=float(T1); FPS=int(sys.argv[9]) if len(sys.argv)>9 else 30
os.makedirs(out,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb); sc=bpy.context.scene
for ad in [o.animation_data for o in bpy.data.objects]+[k.animation_data for k in bpy.data.shape_keys]:
    if ad:
        ad.action=None
        for tr in ad.nla_tracks: tr.mute= tr.name!=clip
rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; F=sc.render.fps
def hips(t):
    f=t*F; sc.frame_set(int(f),subframe=f-int(f)); return rig.matrix_world@rig.pose.bones['hips'].head
N=int(round((T1-T0)*FPS)); ts=[T0+i/FPS for i in range(N)]; H=[hips(t).copy() for t in ts]
def smooth(H,s):
    r=[]; n=len(H)
    for i in range(n):
        w=0;a=Vector((0,0,0))
        for j in range(-int(3*s),int(3*s)+1):
            k=min(max(i+j,0),n-1); g=math.exp(-j*j/(2*s*s)); a+=H[k]*g; w+=g
        r.append(a/w)
    return r
kind,rest=shot.split(':'); pos,lens,ty=rest.split('/'); pos=Vector(map(float,pos.split(','))); ty=float(ty)
if kind=='follow':   # constant speed dolly
    d=(H[-1]-H[0])/max(N-1,1); C=[Vector((H[0].x,H[0].y,0))+Vector((0,d.y,0))*i for i in range(N)]
else: C=smooth(H,9 if kind=='pan' else 14)
bpy.ops.mesh.primitive_plane_add(size=160); pl=bpy.context.object
m=bpy.data.materials.new('floor'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.55
tc=nt.nodes.new('ShaderNodeTexCoord'); br=nt.nodes.new('ShaderNodeTexBrick'); br.offset=0; br.squash=1
for k,v in (('Scale',1),('Mortar Size',.012),('Mortar Smooth',.3),('Brick Width',.6),('Row Height',.6)): br.inputs[k].default_value=v
br.inputs['Color1'].default_value=(.20,.20,.205,1); br.inputs['Color2'].default_value=(.25,.25,.255,1); br.inputs['Mortar'].default_value=(.55,.55,.55,1)
nt.links.new(tc.outputs['Object'],br.inputs['Vector']); nt.links.new(br.outputs['Color'],b.inputs['Base Color']); pl.data.materials.append(m)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.70,.78,.88,1); bg.inputs[1].default_value=.75
s=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); sc.collection.objects.link(s); s.data.energy=3.4; s.data.angle=.06; s.data.color=(1,.94,.86); s.rotation_euler=(math.radians(48),math.radians(8),math.radians(38))
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=float(lens); cam.data.sensor_width=36
W_,H_=map(int,wh.split('x')); sc.render.resolution_x=W_; sc.render.resolution_y=H_; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=24
sc.render.engine='CYCLES'; sc.cycles.samples=int(smp); sc.cycles.use_denoising=True; sc.render.use_persistent_data=True; sc.cycles.max_bounces=3; sc.cycles.diffuse_bounces=2
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.35
sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=93
step=int(os.environ.get('STEP',1)); T=time.time()
for i in range(0,N,step):
    fn=f'{out}/{i:04d}.jpg'
    if os.path.exists(fn): continue
    hips(ts[i]); c=C[i]; tgt=Vector((c.x,c.y,ty))
    cam.location=(Vector((c.x,c.y,0))*(0 if kind=='pan' else 1)+pos); cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=fn; bpy.ops.render.render(write_still=True)
print('done',clip,N,'frames',round((time.time()-T)/max(1,len(range(0,N,step))),2),'s/frame',flush=True)
