"""film.py <w|m> out.jpg cols WxH samples "clip@t|camera;..."  or  blend <w|m> out.blend : the GLB plus every single hair, skin that lets light in, glass eyes, wool fluff"""
import sys,os; _h=__import__('os').path.dirname(__import__('os').path.abspath(__file__)); sys.path[:0]=[_h+'/../person2',_h]
import bpy,numpy as np; from mathutils import Vector,Matrix; from PIL import Image; import blmesh as B, look as LK
D=os.environ.get('P3_OUT','/home/user/work/p13/'); NM=dict(w='ka_person3_woman.glb',m='ka_person3_man.glb')
SI=lambda n,k: [x for x in n.inputs if x.name==k and x.enabled and x.type in ('VALUE','VECTOR')][0]
SO=lambda n: [x for x in n.outputs if x.enabled and x.type in ('VALUE','VECTOR')][0]
def glass():
    g=bpy.data.materials.new('cornea_glass'); g.use_nodes=True; nt=g.node_tree; nt.nodes.clear(); N=nt.nodes.new; gl=N('ShaderNodeBsdfGlass'); gl.inputs['IOR'].default_value=1.376; gl.inputs['Roughness'].default_value=0.; tr=N('ShaderNodeBsdfTransparent'); lp=N('ShaderNodeLightPath'); mx=N('ShaderNodeMixShader'); mt=N('ShaderNodeMath'); mt.operation='MAXIMUM'; o=N('ShaderNodeOutputMaterial'); L=nt.links.new; L(lp.outputs['Is Shadow Ray'],mt.inputs[0]); L(lp.outputs['Is Diffuse Ray'],mt.inputs[1]); L(mt.outputs[0],mx.inputs[0]); L(gl.outputs[0],mx.inputs[1]); L(tr.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); return g
def follow(rig,bones,bp):
    """one empty a bone that carries that bone's movement from the rest pose"""
    o=[]
    for n,p in zip(bones,bp):
        e=bpy.data.objects.new(f'{rig.name}_mv_{n}',None); bpy.context.scene.collection.objects.link(e); b=rig.data.bones[n]; e.parent=rig; e.parent_type='BONE'; e.parent_bone=n; e.matrix_parent_inverse=Matrix.Translation((0,-b.length,0))@b.matrix_local.inverted()@Matrix.Translation(b.head_local-Vector((p[0],-p[2],p[1]))); e.empty_display_size=.01; e.hide_viewport=False; o.append(e)
    return o
def hairmod(ob,emp,W):
    """the strands move with the bones: p = sum w (M p)"""
    hc=ob.data
    for k in range(W.shape[1]):
        a=hc.attributes.new(f'w{k}','FLOAT','POINT'); a.data.foreach_set('value',W[:,k].astype('f4'))
    g=bpy.data.node_groups.new('hair_follow','GeometryNodeTree'); g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N=g.nodes.new; L=g.links.new; i=N('NodeGroupInput'); o=N('NodeGroupOutput'); p=N('GeometryNodeInputPosition'); last=None
    for k,e in enumerate(emp):
        oi=N('GeometryNodeObjectInfo'); oi.transform_space='ORIGINAL'; oi.inputs['Object'].default_value=e; tp=N('FunctionNodeTransformPoint'); L(p.outputs[0],tp.inputs[0]); L(oi.outputs['Transform'],tp.inputs[1]); at=N('GeometryNodeInputNamedAttribute'); at.data_type='FLOAT'; at.inputs['Name'].default_value=f'w{k}'; s=N('ShaderNodeVectorMath'); s.operation='SCALE'; L(tp.outputs[0],s.inputs[0]); L(at.outputs['Attribute'],s.inputs['Scale'])
        if last is None: last=s.outputs[0]
        else: ad=N('ShaderNodeVectorMath'); ad.operation='ADD'; L(last,ad.inputs[0]); L(s.outputs[0],ad.inputs[1]); last=ad.outputs[0]
    sp=N('GeometryNodeSetPosition'); L(i.outputs[0],sp.inputs['Geometry']); L(last,sp.inputs['Position']); L(sp.outputs[0],o.inputs[0]); m=ob.modifiers.new('follow','NODES'); m.node_group=g
def fluff(ob,dens,l,rad,mat,seed=0):
    """loose fibres on wool"""
    g=bpy.data.node_groups.new('fluff','GeometryNodeTree'); g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N=g.nodes.new; L=g.links.new; i=N('NodeGroupInput'); o=N('NodeGroupOutput'); d=N('GeometryNodeDistributePointsOnFaces'); d.inputs['Density'].default_value=dens; L(i.outputs[0],d.inputs[0]); c=N('GeometryNodeCurvePrimitiveBezierSegment'); c.inputs['Resolution'].default_value=5; c.inputs['Start'].default_value=(0,0,0); c.inputs['Start Handle'].default_value=(0,0,l*.45); c.inputs['End Handle'].default_value=(l*.5,0,l*.55); c.inputs['End'].default_value=(l*.95,.0,l*.25); ip=N('GeometryNodeInstanceOnPoints'); rr=N('FunctionNodeRotateRotation'); rr.rotation_space='LOCAL'; rn=N('FunctionNodeRandomValue'); rn.data_type='FLOAT_VECTOR'; SI(rn,'Min').default_value=(-.5,-.5,-3.14); SI(rn,'Max').default_value=(.5,.5,3.14); L(d.outputs['Rotation'],rr.inputs[0]); L(SO(rn),rr.inputs[1]); sc=N('FunctionNodeRandomValue'); sc.data_type='FLOAT'; SI(sc,'Min').default_value=.35; SI(sc,'Max').default_value=1.; L(d.outputs['Points'],ip.inputs['Points']); L(c.outputs[0],ip.inputs['Instance']); L(rr.outputs[0],ip.inputs['Rotation']); L(SO(sc),ip.inputs['Scale']); rl=N('GeometryNodeRealizeInstances'); L(ip.outputs[0],rl.inputs[0]); ra=N('GeometryNodeSetCurveRadius'); ra.inputs['Radius'].default_value=rad; L(rl.outputs[0],ra.inputs[0]); sm=N('GeometryNodeSetMaterial'); sm.inputs['Material'].default_value=mat; L(ra.outputs[0],sm.inputs[0]); j=N('GeometryNodeJoinGeometry'); L(i.outputs[0],j.inputs[0]); L(sm.outputs[0],j.inputs[0]); L(j.outputs[0],o.inputs[0]); m=ob.modifiers.new('fluff','NODES'); m.node_group=g
FL=float(os.environ.get('FLUFF',1))
def load(who,sub=1,hairs=1.):
    """adds the person to the open scene. -> armature, objects"""
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=D+NM[who]); new=[o for o in bpy.data.objects if o not in old]; rig=[o for o in new if o.type=='ARMATURE'][0]; pre=D+who; fem=who=='w'; by={o.name.split('.')[0]:o for o in new if o.type=='MESH'}; sm=LK.skinmat(pre); gl=glass()
    def put(n,m): by[n].data.materials.clear(); by[n].data.materials.append(m)
    put('mh_body',sm); put('cornea',gl); m,nt,b=LK.nodes('eye'); t=LK.tex(nt,pre+'_eye.png'); nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.6; b.inputs['Specular IOR Level'].default_value=0.; put('eyes',m)
    m,nt,b=LK.nodes('tear'); b.inputs['Transmission Weight'].default_value=1; b.inputs['Roughness'].default_value=.02; b.inputs['IOR'].default_value=1.33; put('tear_line',m)
    for n,c,r in (('teeth',(.72,.66,.55,1),.18),('gums',(.42,.13,.12,1),.25),('tongue',(.42,.15,.13,1),.4)): m,nt,b=LK.nodes(n); b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=r; b.inputs['Subsurface Weight'].default_value=.4; b.inputs['Subsurface Scale'].default_value=.002; put(n,m)
    for m in by['mh_hands'].data.materials: b=m.node_tree.nodes['Principled BSDF']; b.subsurface_method='RANDOM_WALK_SKIN'; b.inputs['Subsurface Weight'].default_value=1.; b.inputs['Subsurface Radius'].default_value=(1,.32,.16); b.inputs['Subsurface Scale'].default_value=.004
    for n in os.environ.get('SUB','mh_body,cornea,eyes').split(','):
        if sub: s=by[n].modifiers.new('smooth','SUBSURF'); s.levels=0; s.render_levels=sub
    f=np.load(f'{D}{who}_film.npz'); bn=[str(x) for x in f['bones']]; emp=follow(rig,bn,f['bp'].tolist()); hm=LK.hairmat('hair_'+who,1.0,.12,.36,.42,.06); bpy.data.objects.remove(by['hair']); P=f['hair']; Wh=f['w_hair'].reshape(P.shape[0],P.shape[1],-1); st=int(round(1/hairs)); P,Wh=P[::st],Wh[::st]; k=st**.5; h=LK.strands('hair_'+who,P,hm,(.00005 if fem else .000045)*k,.00002*k); hairmod(h,emp,Wh.reshape(-1,Wh.shape[-1])); h2=LK.strands('baby_'+who,f['baby'],hm,.000022,.000006); hairmod(h2,emp,f['w_baby'].reshape(-1,Wh.shape[-1]))
    if fem and FL:
        m,nt,b=LK.nodes('wool'); b.inputs['Base Color'].default_value=(.80,.735,.63,1); b.inputs['Roughness'].default_value=.9; b.inputs['Transmission Weight'].default_value=.0; fluff(by['outfit_top'],90000*FL,.0042,.000013/FL**.5,m)
    return rig,[o for o in bpy.data.objects if o not in old]
def play(obs,clip):
    for o in obs:
        for ad in (o.animation_data,o.data.shape_keys.animation_data if o.type=='MESH' and o.data.shape_keys else None):
            if ad:
                ad.action=None
                for tr in ad.nla_tracks: tr.mute=tr.name.split('.')[0]!=clip
if __name__=='__main__':
    if sys.argv[1]=='blend':
        B.reset(); rig,ob=load(sys.argv[2]); play(ob,'idle'); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[3],compress=True); sys.exit()
    who,out,cols,wh,smp,L=sys.argv[1:7]; cols=int(cols); w,h=map(int,wh.split('x')); B.reset(); rig,ob=load(who); sc=bpy.context.scene; cam=B.portrait(w,h,int(smp)); sc.cycles.transparent_max_bounces=16; lt=[(l,l.location.copy()) for l in bpy.data.objects if l.type=='LIGHT']; L=[x for x in L.split(';') if x]; S=Image.new('RGB',(cols*(w+4),-(-len(L)//cols)*(h+4)),'white')
    for i,x in enumerate(L):
        ct,q=x.split('|'); clip,t=ct.split('@'); play(ob,clip); f=float(t)*sc.render.fps; sc.frame_set(int(f),subframe=f-int(f)); c=rig.matrix_world@rig.pose.bones['hips'].head
        for l,p in lt: l.location=p+Vector((c.x,c.y,0))
        E=sum((rig.matrix_world@rig.pose.bones[n].head for n in ('eye.L','eye.R')),Vector())/2; r=q[0]=='F'; a=[float(v) for v in q.lstrip('F').split(',')]; o=E if r else Vector((c.x,c.y,0)); fn=out[:-4]+f'_{i}.jpg'; B.shot(cam,tuple(o+Vector(a[:3])),tuple(o+Vector(a[3:6])),a[6],fn); S.paste(Image.open(fn),((i%cols)*(w+4),(i//cols)*(h+4)))
    S.save(out,quality=90)
