# Poly Haven(CC0) 가구를 물건 하나 = 메시 하나로 합쳐 props.blend에 모은다.  props.py <props.blend> [확인.png] -- 모델폴더...
import bpy,sys,os,math
from mathutils import Vector as V
a=sys.argv[1:]; OUT,PNG=a[0],a[1]; dirs=a[2:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; done=[]
for d in dirs:
    n=os.path.basename(d.rstrip('/')); g=[f for f in os.listdir(d) if f.endswith('.gltf')][0]; b=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(d,g)); new=[o for o in bpy.data.objects if o not in b]; bpy.context.view_layer.update(); ms=[o for o in new if o.type=='MESH']
    for o in ms: m=o.matrix_world.copy(); o.parent=None; o.data=o.data.copy(); o.data.transform(m); o.matrix_world.identity()
    with bpy.context.temp_override(active_object=ms[0],selected_editable_objects=ms,selected_objects=ms): bpy.ops.object.join() if len(ms)>1 else None
    o=ms[0]; P=[v.co for v in o.data.vertices]; lo=[min(p[k] for p in P) for k in range(3)]; hi=[max(p[k] for p in P) for k in range(3)]
    for v in o.data.vertices: v.co-=V(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]))
    f=len(o.data.polygons)
    if f>14000: dc=o.modifiers.new('d','DECIMATE'); dc.ratio=14000/f; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=bpy.data.meshes.new_from_object(e); o.modifiers.clear(); o.data=me
    o.name=n; o.data.name=n; done.append(o); print('가구',n,[round(hi[k]-lo[k],2) for k in range(3)],f)
    for x in new:
        if x not in ms: bpy.data.objects.remove(x)
for im in bpy.data.images: im.pack()   # 그림은 미리 512로 줄여 둔 폴더를 넣는다
c_=bpy.data.collections.new('PROPS'); [c_.objects.link(o) for o in done]; bpy.data.libraries.write(OUT,{c_},compress=True)
if PNG=='-': sys.exit()
for i,o in enumerate(done): s=1.5/max(o.dimensions); o.scale=(s,)*3; o.location=((i%9)*1.9-7.6,0,(4-i//9)*1.75)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.location=(0,-17,8); c.rotation_euler=(V((0,0,4.2))-c.location).to_track_quat('-Z','Y').to_euler(); c.data.lens=36; l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); l.data.energy=3; l.rotation_euler=(.8,0,.6); sc.collection.objects.link(l); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1)
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.use_denoising=True; sc.render.resolution_x=1280; sc.render.resolution_y=720; sc.render.filepath=PNG; bpy.ops.render.render(write_still=True)
