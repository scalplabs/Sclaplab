# 군중용 사람을 자세별로 굳혀 people.blend 하나로 모은다.  people.py <모델 폴더> <people.blend> [확인용.png]
# 가까이 잡지 않는다: 뒷모습과 멀리 있는 군중 전용
import bpy,sys,math,random
from mathutils import Vector as V, Quaternion as Q, Matrix as M
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]; D,OUT=a[0],a[1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; random.seed(4)
HV=dict(claudia=.10,dennis=.12,eric=.7,nathan=.6,sophia=.45); done=[]
def imp(n):
    b=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{D}/{n}/m.glb'); new=[o for o in bpy.data.objects if o not in b]; return new,[o for o in new if o.type=='MESH' and not o.name.startswith('Icosphere')],next((o for o in new if o.type=='ARMATURE'),None)
def aim(arm,bone,child,d):   # 뼈가 가리키는 방향을 d로 돌린다
    pb=next(p for p in arm.pose.bones if bone in p.name); ch=next(p for p in arm.pose.bones if child in p.name); W=arm.matrix_world; h=W@pb.head; c=(W@ch.head-h).normalized(); q=c.rotation_difference(V(d).normalized()); m=W@pb.matrix; m=M.Translation(h)@q.to_matrix().to_4x4()@M.Translation(-h)@m; pb.matrix=W.inverted()@m; bpy.context.view_layer.update()
def turn(arm,bone,ax,deg):
    pb=next(p for p in arm.pose.bones if bone in p.name); W=arm.matrix_world; h=W@pb.head; pb.matrix=W.inverted()@(M.Translation(h)@M.Rotation(math.radians(deg),4,ax)@M.Translation(-h)@W@pb.matrix); bpy.context.view_layer.update()
def bake(ms,name,height,hair):
    for o in ms:
        if len(o.data.polygons)>40000 and not o.modifiers.get('dc'): d_=o.modifiers.new('dc','DECIMATE'); d_.ratio=.16
    dg=bpy.context.evaluated_depsgraph_get(); vs=[];fs=[];uv=[];mi=[];mats=[]
    for o in ms:
        e=o.evaluated_get(dg); me=e.to_mesh(); n0=len(vs); vs+=[e.matrix_world@v.co for v in me.vertices]; ul=me.uv_layers.active.data
        for p in me.polygons:
            fs.append([n0+i for i in p.vertices]); uv+=[ul[l].uv[:] for l in p.loop_indices]; m=o.material_slots[p.material_index].material
            if m not in mats: mats.append(m)
            mi.append(mats.index(m))
        e.to_mesh_clear()
    lo=[min(v[k] for v in vs) for k in range(3)]; hi=[max(v[k] for v in vs) for k in range(3)]; k=height/(hi[2]-lo[2]); torso=[v for v in vs if .45<(v.z-lo[2])/(hi[2]-lo[2])<.6]; cx=sum(v.x for v in torso)/len(torso); cy=sum(v.y for v in torso)/len(torso); vs=[V(((v.x-cx)*k,(v.y-cy)*k,(v.z-lo[2])*k)) for v in vs]
    d=bpy.data.meshes.new(name); d.from_pydata(vs,[],fs); u=d.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',[c for p in uv for c in p]); d.polygons.foreach_set('material_index',mi); d.polygons.foreach_set('use_smooth',[True]*len(fs))
    hd=[v for v in vs if v.z>height*.90]; hy=sum(v.y for v in hd)/len(hd); at=d.attributes.new('hair','FLOAT','POINT'); at.data.foreach_set('value',[min(1,max(0,(v.z-height*(.82 if name[:7]=='claudia' and v.y>hy+.05 else .875))/(height*.012)))*min(1,max(0,((v.y-hy)+max(0,v.z-height*.955)*2.2-.0)/.02)) if hair else 0. for v in vs])
    for m in mats: d.materials.append(m)
    d.update(); o=bpy.data.objects.new(name,d); done.append(o); return o
def fix(m):   # 머리는 검게, 옷 밝기는 사람마다 조금씩 다르게
    t=m.node_tree; b=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None); st=[l.from_node for l in b.inputs['Base Color'].links] if b else []; img=None
    while st and not img:
        n=st.pop(0)
        if n.type=='TEX_IMAGE': img=n.image
        else: st+=[l.from_node for i in n.inputs for l in i.links]
    img=img or next((n.image for n in t.nodes if n.type=='TEX_IMAGE'),None)
    if not img: print('그림 없는 재질',m.name); return
    t.nodes.clear(); im=t.nodes.new('ShaderNodeTexImage'); im.image=img; b=t.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=.75; ou=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(b.outputs[0],ou.inputs[0])
    oi=t.nodes.new('ShaderNodeObjectInfo'); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.45; mr.inputs[4].default_value=1.0; t.links.new(oi.outputs['Random'],mr.inputs[0]); hs=t.nodes.new('ShaderNodeHueSaturation'); t.links.new(mr.outputs[0],hs.inputs['Value']); t.links.new(im.outputs[0],hs.inputs['Color'])
    at=t.nodes.new('ShaderNodeAttribute'); at.attribute_name='hair'; mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; dk=t.nodes.new('ShaderNodeHueSaturation'); dk.inputs['Saturation'].default_value=.45; dk.inputs['Value'].default_value=HV.get(m.name.split('_')[1],.4); t.links.new(im.outputs[0],dk.inputs['Color']); t.links.new(dk.outputs[0],mx.inputs[7]); t.links.new(at.outputs['Fac'],mx.inputs[0]); t.links.new(hs.outputs[0],mx.inputs[6]); t.links.new(mx.outputs[2],b.inputs['Base Color'])
plan=dict(eric=(1.76,3),carla=(1.64,3),claudia=(1.66,3),dennis=(1.77,1),mei=(1.66,1),nathan=(1.75,2),sophia=(1.65,3))
for n,(h,cnt) in plan.items():
    new,ms,arm=imp(n); mats={s.material for o in ms for s in o.material_slots}
    for k in range(cnt):
        if arm and n in ('eric','carla','claudia'):
            for p in arm.pose.bones: p.matrix_basis=M()
            bpy.context.view_layer.update(); W=arm.matrix_world; xl=(W@next(p for p in arm.pose.bones if 'upperarm_l' in p.name).head).x; xr=(W@next(p for p in arm.pose.bones if 'upperarm_r' in p.name).head).x; sg=1 if xl>xr else -1
            for s,g in (('l',sg),('r',-sg)):
                aim(arm,'upperarm_'+s,'lowerarm_'+s,(g*random.uniform(.13,.2),random.uniform(-.06,.10),-1)); aim(arm,'lowerarm_'+s,'hand_'+s,(g*random.uniform(.02,.08),random.uniform(-.30,-.12),-1))
            if k==1: aim(arm,'lowerarm_l','hand_l',(-sg*.25,-1,.25)); turn(arm,'neck_','X',14)   # 휴대폰 보는 자세
            if k==2: turn(arm,'neck_','Z',24); turn(arm,'spine_02','Z',7)
        elif arm: sc.frame_set({'nathan':[6,33],'sophia':[30,190,360]}[n][k]); bpy.context.view_layer.update()
        o=bake(ms,f'{n}{k}',h*random.uniform(.97,1.03),n in('claudia','dennis','nathan','sophia','eric'))
    for m in mats: m.name='x_'+n; fix(m)
    for o in new: bpy.data.objects.remove(o,do_unlink=True)
for im in bpy.data.images:
    if im.size[0]>512: im.scale(512,512)
    im.pack()
col=bpy.data.collections.new('PEOPLE'); [col.objects.link(o) for o in done]; bpy.data.libraries.write(OUT,{col},compress=True); print('사람',len(done),[o.name for o in done])
if len(a)>2:
    for i,o in enumerate(done): sc.collection.objects.link(o); o.location=((i%8)*.95-3.3,0,(1-i//8)*2.1); o.rotation_euler=(0,0,math.pi if i%2==0 else math.pi*.8)
    c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.location=(0,-14,2.0); c.rotation_euler=(math.pi/2,0,0); c.data.lens=62; l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); l.data.energy=3; l.rotation_euler=(.8,0,.6); sc.collection.objects.link(l); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1)
    sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.render.resolution_x=1280; sc.render.resolution_y=720; sc.render.filepath=a[2]; bpy.ops.render.render(write_still=True)
