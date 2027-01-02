"""film.py <w|m> out.jpg cols WxH samples "clip@t|camera;..."  or  blend <w|m> out.blend : the GLB plus every single hair, skin that lets light in, glass eyes, wool fluff"""
import sys,os; _h=__import__('os').path.dirname(__import__('os').path.abspath(__file__)); sys.path[:0]=[_h+'/../person2',_h]
import bpy,numpy as np; from mathutils import Vector,Matrix; from PIL import Image; import blmesh as B, look as LK
D=os.environ.get('P3_OUT','./out/'); NM=dict(w='ka_person3_woman.glb',m='ka_person3_man.glb',z='ka_person3_mz.glb')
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
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=D+NM[who]); new=[o for o in bpy.data.objects if o not in old]; rig=[o for o in new if o.type=='ARMATURE'][0]; pre=D+who; fem=who in 'wz'; zz=who=='z'; by={o.name.split('.')[0]:o for o in new if o.type=='MESH'}; sm=LK.skinmat(pre); gl=glass()
    def put(n,m): by[n].data.materials.clear(); by[n].data.materials.append(m)
    put('mh_body',sm); put('cornea',gl); m,nt,b=LK.nodes('eye'); t=LK.tex(nt,pre+'_eye.png'); nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.6; b.inputs['Specular IOR Level'].default_value=0.; put('eyes',m)
    m,nt,b=LK.nodes('tear'); b.inputs['Transmission Weight'].default_value=1; b.inputs['Roughness'].default_value=.02; b.inputs['IOR'].default_value=1.33; put('tear_line',m)
    for n,c,r in (('teeth',(.72,.66,.55,1),.18),('gums',(.42,.13,.12,1),.25),('tongue',(.42,.15,.13,1),.4)): m,nt,b=LK.nodes(n); b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=r; b.inputs['Subsurface Weight'].default_value=.4; b.inputs['Subsurface Scale'].default_value=.002; put(n,m)
    for m in by['mh_hands'].data.materials: b=m.node_tree.nodes['Principled BSDF']; b.subsurface_method='RANDOM_WALK_SKIN'; b.inputs['Subsurface Weight'].default_value=1.; b.inputs['Subsurface Radius'].default_value=(1,.32,.16); b.inputs['Subsurface Scale'].default_value=.004
    for n in os.environ.get('SUB','mh_body,cornea,eyes').split(','):
        if sub: s=by[n].modifiers.new('smooth','SUBSURF'); s.levels=0; s.render_levels=sub
    f=np.load(f'{D}{who}_film.npz'); bn=[str(x) for x in f['bones']]; emp=follow(rig,bn,f['bp'].tolist()); (setattr(LK,'IOR',1.45),setattr(LK,'MIX',.5)) if zz else None; hm=LK.hairmat('hair_'+who,.95,.20,.40,.50,.14) if zz else LK.hairmat('hair_'+who,1.0,.12,.36,.42,.06); LK.GAIN=.35; hb=LK.hairmat('baby_'+who,.95,.20,.40,.50,.14) if zz else hm; LK.GAIN=1.; bpy.data.objects.remove(by['hair']); P=f['hair']; Wh=f['w_hair'].reshape(P.shape[0],P.shape[1],-1); st=int(round(1/hairs)); P,Wh=P[::st],Wh[::st]; k=st**.5; h=LK.strands('hair_'+who,P,hm,(.00005 if fem else .000045)*k,.00002*k,var=.30 if zz else 0.); hairmod(h,emp,Wh.reshape(-1,Wh.shape[-1])); h2=LK.strands('baby_'+who,f['baby'],hb,.000022,.000006); hairmod(h2,emp,f['w_baby'].reshape(-1,Wh.shape[-1]))
    if zz and 'fuzz' in f and hairs>.6:
        mf=bpy.data.materials.new('down'); mf.use_nodes=True; nf=mf.node_tree; nf.nodes.clear(); hf=nf.nodes.new('ShaderNodeBsdfHairPrincipled'); hf.model='CHIANG'; hf.parametrization='MELANIN'; hf.inputs['Melanin'].default_value=.16; hf.inputs['Roughness'].default_value=.45; of=nf.nodes.new('ShaderNodeOutputMaterial'); nf.links.new(hf.outputs[0],of.inputs[0]); h3=LK.strands('down_'+who,f['fuzz'],mf,.0000075,.0000025,var=.2); W3=np.zeros((f['fuzz'].shape[0]*f['fuzz'].shape[1],Wh.shape[-1]),'f4'); W3[:,0]=1; hairmod(h3,emp,W3)
    if zz:
        m,nt,b=LK.nodes('caruncle'); b.inputs['Base Color'].default_value=(.62,.22,.19,1); b.inputs['Roughness'].default_value=.12; b.inputs['Subsurface Weight'].default_value=.7; b.inputs['Subsurface Scale'].default_value=.0012; b.inputs['Coat Weight'].default_value=.6; b.inputs['Coat Roughness'].default_value=.03; put('caruncle',m)
        m,nt,b=LK.nodes('tights'); N=nt.nodes.new; L=nt.links.new; lw=N('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=.36; t_=LK.tex(nt,D+'z_sheer.png'); mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[7].default_value=(.0055,.0050,.0055,1); L(t_.outputs[0],mx.inputs[6]); L(lw.outputs['Facing'],mx.inputs[0]); L(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.68; b.inputs['Specular IOR Level'].default_value=.22; b.inputs['Sheen Weight'].default_value=.12; b.inputs['Sheen Roughness'].default_value=.4; put('tights',m)
        for n in ('boots_shaft','shoes'):
            m,nt,b=LK.nodes('leather'); N=nt.nodes.new; b.inputs['Base Color'].default_value=(.0085,.008,.008,1); b.inputs['Roughness'].default_value=.46; b.inputs['Coat Weight'].default_value=.10; b.inputs['Coat Roughness'].default_value=.30; vo=N('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=1100;  tc=N('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],vo.inputs['Vector']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.0005; nt.links.new(vo.outputs['Distance'],bp.inputs['Height']); cr=N('ShaderNodeTexNoise'); cr.inputs['Scale'].default_value=46; cr.inputs['Detail'].default_value=7; cr.inputs['Distortion'].default_value=1.3; nt.links.new(tc.outputs['Object'],cr.inputs['Vector']); b2=N('ShaderNodeBump'); b2.inputs['Strength'].default_value=.30; b2.inputs['Distance'].default_value=.0016; nt.links.new(cr.outputs[0],b2.inputs['Height']); nt.links.new(b2.outputs[0],bp.inputs['Normal'])
            mp_=N('ShaderNodeMapping'); mp_.inputs['Scale'].default_value=(420,420,16); mp_.inputs['Rotation'].default_value=(.35,.25,.1); nt.links.new(tc.outputs['Object'],mp_.inputs['Vector']); sc_=N('ShaderNodeTexNoise'); sc_.inputs['Scale'].default_value=1.; sc_.inputs['Detail'].default_value=3; nt.links.new(mp_.outputs[0],sc_.inputs['Vector']); rp=N('ShaderNodeMapRange'); rp.inputs['From Min'].default_value=.66; rp.inputs['From Max'].default_value=.76; rp.inputs['To Min'].default_value=.42; rp.inputs['To Max'].default_value=.66; nt.links.new(sc_.outputs[0],rp.inputs['Value']); nt.links.new(rp.outputs[0],b.inputs['Roughness'])
            nt.links.new(bp.outputs[0],b.inputs['Normal']); put(n,m); s=by[n].modifiers.new('smooth','SUBSURF'); s.levels=0; s.render_levels=sub
        for n in ('socks','knit_cuffs','skirt_shorts'): s=by[n].modifiers.new('smooth','SUBSURF'); s.levels=0; s.render_levels=sub
        m=bpy.data.materials.new('lash'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.006,.005,.005,1); b.inputs['Roughness'].default_value=.6; put('lashes',m)
        if FL: m,nt,b=LK.nodes('wool'); b.inputs['Base Color'].default_value=(.030,.029,.032,1); b.inputs['Roughness'].default_value=.9; fluff(by['outfit_top'],30000*FL,.0011,.000010/FL**.5,m); m,nt,b=LK.nodes('knitwool'); b.inputs['Base Color'].default_value=(.80,.735,.63,1); fluff(by['knit_cuffs'],90000*FL,.0030,.000013/FL**.5,m)
    if who=='w' and FL:
        m,nt,b=LK.nodes('wool'); b.inputs['Base Color'].default_value=(.80,.735,.63,1); b.inputs['Roughness'].default_value=.9; b.inputs['Transmission Weight'].default_value=.0; fluff(by['outfit_top'],90000*FL,.0042,.000013/FL**.5,m)
    return rig,[o for o in bpy.data.objects if o not in old]
def bag(rig,out=10.):
    """hangs the bag on her left shoulder; it can be hidden or deleted by itself"""
    old=set(bpy.data.objects); play([o for o in old],'idle'); sc=bpy.context.scene; sc.frame_set(int(sc.render.fps)); bpy.context.view_layer.update(); bpy.ops.import_scene.gltf(filepath=D+'ka_prop_mz_shoulder_bag.glb'); new=[o for o in bpy.data.objects if o not in old]; root=[o for o in new if o.parent is None][0]; p=rig.matrix_world@rig.pose.bones['upper_arm.L'].head; root.rotation_mode='XYZ'; root.location=p; bpy.context.view_layer.update(); m=root.matrix_world.copy(); root.parent=rig; root.parent_type='BONE'; root.parent_bone='chest'; bpy.context.view_layer.update(); root.matrix_world=m; return new
def armout(rig,deg):
    import math
    for n,a in (('upper_arm.L',deg),):
        b=rig.pose.bones[n]; M=b.matrix.copy(); h=M.to_translation(); b.matrix=Matrix.Translation(h)@Matrix.Rotation(-math.radians(a),4,'Y')@Matrix.Translation(-h)@M
def play(obs,clip):
    for o in obs:
        for ad in (o.animation_data,o.data.shape_keys.animation_data if o.type=='MESH' and o.data.shape_keys else None):
            if ad:
                ad.action=None
                for tr in ad.nla_tracks: tr.mute=tr.name.split('.')[0]!=clip
if __name__=='__main__':
    if sys.argv[1]=='blend':
        B.reset(); rig,ob=load(sys.argv[2]); (bag(rig) if sys.argv[2]=='z' else None); play(ob,'idle')
        if sys.argv[2]=='z': cam=B.portrait(1080,1350,64); LK.zlight(); cam.location=(1.6,-4.4,1.25); cam.data.lens=85; cam.rotation_euler=(Vector((0,0,.85))-cam.location).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=cam
        bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[3],compress=True); sys.exit()
    who,out,cols,wh,smp,L=sys.argv[1:7]; cols=int(cols); w,h=map(int,wh.split('x')); B.reset(); rig,ob=load(who); sc=bpy.context.scene; BG=float(os.environ.get('BAG',0)); (bag(rig) if BG else None); cam=B.portrait(w,h,int(smp)); sc.cycles.transparent_max_bounces=16; (LK.zlight() if who=='z' else None); lt=[(l,l.location.copy()) for l in bpy.data.objects if l.type=='LIGHT']; L=[x for x in L.split(';') if x]; S=Image.new('RGB',(cols*(w+4),-(-len(L)//cols)*(h+4)),'white')
    for i,x in enumerate(L):
        ct,q=x.split('|'); clip,t=ct.split('@'); play(ob,clip); f=float(t)*sc.render.fps; sc.frame_set(int(f),subframe=f-int(f)); (armout(rig,BG) if BG>1 else None); c=rig.matrix_world@rig.pose.bones['hips'].head
        if clip in ('sit_idle','type','button_mash') or bpy.data.objects.get('stool'):
            o_=bpy.data.objects.get('stool')
            if not o_:
                bpy.ops.mesh.primitive_cube_add(size=1); bpy.context.object.scale=(1.05,.40,.045); bpy.ops.object.transform_apply(scale=True); o_=bpy.context.object; o_.name='stool'; bv=o_.modifiers.new('b','BEVEL'); bv.width=.012; bv.segments=5; o_.data.shade_smooth(); m_,n_,b_=LK.nodes('stool'); b_.inputs['Base Color'].default_value=(.30,.19,.11,1); b_.inputs['Roughness'].default_value=.5; o_.data.materials.append(m_)
                for k_ in range(4): bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.013,depth=1.); g_=bpy.context.object; g_.name=f'stoolleg{k_}'; g_.data.materials.append(m_)
            on=clip in ('sit_idle','type','button_mash'); e_=[x_ for x_ in ob if x_.name.startswith('outfit_pants')][0].evaluated_get(bpy.context.evaluated_depsgraph_get()); z_=min((e_.matrix_world@v_.co).z for v_ in e_.to_mesh().vertices)+.004; o_.location=(c.x,c.y-.03,z_-.0225); o_.hide_render=not on
            import math as mt_
            for k_ in range(4): g_=bpy.data.objects[f'stoolleg{k_}']; a_=mt_.pi/4+k_*mt_.pi/2; g_.location=(c.x+.47*np.sign(mt_.cos(a_)),c.y-.03+.15*np.sign(mt_.sin(a_)),(z_-.04)/2); g_.scale=(1,1,z_-.04); g_.hide_render=not on
        for l,p in lt: l.location=p+Vector((c.x,c.y,0))
        E=sum((rig.matrix_world@rig.pose.bones[n].head for n in ('eye.L','eye.R')),Vector())/2; r=q[0]=='F'; bn_=q.split(':')[0] if ':' in q else None; a=[float(v) for v in q.split(':')[-1].lstrip('F').split(',')]; o=(rig.matrix_world@rig.pose.bones[bn_].head) if bn_ else E if r else Vector((c.x,c.y,0)); fn=out[:-4]+f'_{i}.jpg'; B.shot(cam,tuple(o+Vector(a[:3])),tuple(o+Vector(a[3:6])),a[6],fn); S.paste(Image.open(fn),((i%cols)*(w+4),(i//cols)*(h+4)))
    S.save(out,quality=90)
