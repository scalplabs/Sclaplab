"""Blender scene of a head: skin with light passing through, wet eyes, strands"""
import sys; _h=__import__('os').path.dirname(__import__('os').path.abspath(__file__)); sys.path[:0]=[_h+'/../person2',_h]; import bpy,math,numpy as np; from mathutils import Vector; import gnm as GM, hairs as HS, face as FC
Z=lambda P: np.stack([P[...,0],-P[...,2],P[...,1]],-1)
def nodes(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree,m.node_tree.nodes['Principled BSDF']
def tex(nt,path,srgb=True,interp='Cubic'):
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path,check_existing=True); t.image.colorspace_settings.name='sRGB' if srgb else 'Non-Color'; t.interpolation=interp; return t
def obj(name,V,F,UV=None,mat=None,sub=0,par=None):
    used=np.unique(F); mp=np.full(len(V),-1); mp[used]=np.arange(len(used)); me=bpy.data.meshes.new(name); me.from_pydata(Z(V[used]).tolist(),[],mp[F].tolist())
    if UV is not None: l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',UV.reshape(-1,2).astype('f4').ravel())
    me.shade_smooth(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub
    return o,used
def skinmat(pre,sss=1.,scale=.0045,bump=1.):
    m,nt,b=nodes('skin'); L=nt.links; c=tex(nt,pre+'_col.png'); L.new(c.outputs[0],b.inputs['Base Color']); h=tex(nt,pre+'_h.png',False); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.001; L.new(h.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); r=tex(nt,pre+'_r.png',False); L.new(r.outputs[0],b.inputs['Roughness'])
    b.subsurface_method='RANDOM_WALK_SKIN'; b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(1,.32,.16); b.inputs['Subsurface Scale'].default_value=scale; b.inputs['Specular IOR Level'].default_value=.40; b.inputs['Coat Weight'].default_value=.04; b.inputs['Coat Roughness'].default_value=.28; return m
def strands(name,P,mat,r0=.00004,r1=.000012,shape=.0,var=0.):
    hc=bpy.data.hair_curves.new(name); n,m=P.shape[:2]; hc.add_curves([m]*n); hc.attributes['position'].data.foreach_set('vector',Z(P).astype('f4').ravel()); a=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); t=np.linspace(0,1,m); a.data.foreach_set('value',(np.tile(r0+(r1-r0)*t**1.5,n)*np.repeat(np.exp(np.random.default_rng(3).normal(0,var,n)) if var else np.ones(n),m)).astype('f4')); o=bpy.data.objects.new(name,hc); bpy.context.scene.collection.objects.link(o); hc.materials.append(mat); return o
IOR=1.55; MIX=0.; GAIN=1.; DIF=(.0125,.0074,.0052,1)
def mixin(nt,h,o):
    if not MIX: nt.links.new(h.outputs[0],o.inputs[0]); return
    N=nt.nodes.new; L=nt.links.new; hi=N('ShaderNodeHairInfo'); d=N('ShaderNodeBsdfDiffuse'); hs=N('ShaderNodeHueSaturation'); hs.inputs['Color'].default_value=DIF; mr=N('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.38; mr.inputs['To Max'].default_value=2.0; L(hi.outputs['Random'],mr.inputs['Value']); L(mr.outputs['Result'],hs.inputs['Value']); L(hs.outputs[0],d.inputs[0])
    a=N('ShaderNodeBsdfHair'); a.component='Reflection'; a.inputs['Color'].default_value=(.085,.064,.052,1); a.inputs['RoughnessU'].default_value=.22; a.inputs['RoughnessV'].default_value=.75; a.inputs['Offset'].default_value=-.07; t=N('ShaderNodeBsdfHair'); t.component='Transmission'; t.inputs['Color'].default_value=(.045,.017,.0075,1); t.inputs['RoughnessU'].default_value=.35; t.inputs['RoughnessV'].default_value=.8; 
    ge=N('ShaderNodeNewGeometry'); dt=N('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; L(ge.outputs['Tangent'],dt.inputs[0]); L(ge.outputs['Incoming'],dt.inputs[1]); ab=N('ShaderNodeMath'); ab.operation='ABSOLUTE'; L(dt.outputs['Value'],ab.inputs[0]); fm=N('ShaderNodeMapRange'); fm.inputs['From Min'].default_value=.55; fm.inputs['From Max'].default_value=.95; fm.inputs['To Min'].default_value=1.; fm.inputs['To Max'].default_value=.0; L(ab.outputs[0],fm.inputs['Value'])
    for q_ in (a,t): z_=N('ShaderNodeVectorMath'); z_.operation='SCALE'; z_.inputs[0].default_value=tuple(v_*GAIN for v_ in tuple(q_.inputs['Color'].default_value)[:3]); L(fm.outputs['Result'],z_.inputs['Scale']); L(z_.outputs[0],q_.inputs['Color'])
    s1=N('ShaderNodeAddShader'); s2=N('ShaderNodeAddShader'); L(d.outputs[0],s1.inputs[0]); L(a.outputs[0],s1.inputs[1]); L(s1.outputs[0],s2.inputs[0]); L(t.outputs[0],s2.inputs[1]); L(s2.outputs[0],o.inputs[0])
def hairmat(name,melanin=.93,red=.35,rough=.28,rad=.35,rnd=.25,coat=.0,tint=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); h=nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.model='CHIANG'; h.parametrization='MELANIN'; o=nt.nodes.new('ShaderNodeOutputMaterial'); mixin(nt,h,o)
    for k,v in {'Melanin':melanin,'Melanin Redness':red,'Roughness':rough,'Radial Roughness':rad,'Random Color':rnd,'Random Roughness':.2,'Coat':coat,'IOR':IOR}.items():
        if k in h.inputs: h.inputs[k].default_value=v
    i=nt.nodes.new('ShaderNodeHairInfo'); (0 if MIX else nt.links.new(i.outputs['Random'],h.inputs['Random'])); return m
def eyetex(path,seed=1,S=1024,iris=(.020,.0095,.005),R=.50):
    """straight view on the eyeball, iris in the middle. picture width = 2 eye radii"""
    from PIL import Image; from skimg import srgb; r=np.random.default_rng(seed); y,x=(np.mgrid[:S,:S]+.5)/S*2-1; y=-y; rho=np.hypot(x,y); a=np.arctan2(y,x)
    from scipy.ndimage import gaussian_filter as gf; ns=lambda s: (lambda q: q/q.std())(gf(r.normal(0,1,(S,S)),s)); A=720; 
    def fib(f,sd): q=np.random.default_rng(sd).normal(0,1,(40,f)); q=gf(q,(3,.7),mode='wrap'); q/=q.std(); return q[(np.clip(rho/R,0,1)*39).astype(int),((a+np.pi)/(2*np.pi)*f).astype(int)%f]
    w=rho/R; fb=.55*fib(300,1)+.45*fib(130,2)+.4*fib(60,3); col=np.array(iris)[None,None]*np.exp(.42*fb)[...,None]*(1+1.1*np.exp(-((w-.52)/.13)**2))[...,None]*np.array([1.12,1,.86]); col*=(1-.88*HS.sm(.80,1.0,w))[...,None]
    pup=HS.sm(.40,.36,w+.006*ns(4)); col=col*(1-pup[...,None])+.0015*pup[...,None]; sc=np.array([.74,.70,.655])[None,None]*(1+.02*ns(30))[...,None]; red=HS.sm(.62,1.05,rho+.03*ns(40)); sc=sc*(1-red[...,None]*np.array([.16,.42,.42])); 
    v=np.zeros((S,S))
    for k in range(70):
        th=r.uniform(0,6.28); q=np.array([math.cos(th),math.sin(th)])*1.02; d=-q*1.; wd=r.uniform(.6,1.5)
        for st in range(r.integers(60,190)):
            d=HS.nz(d+r.normal(0,.35,2)); q=q+d*.0032; px,py=int((q[0]+1)/2*S),int((1-q[1])/2*S)
            if 1<px<S-2 and 1<py<S-2 and np.hypot(*q)>R*1.08: v[py-1:py+2,px-1:px+2]+=wd*.5*(1-st/200)
    v=gf(v,1.0).clip(0,1)*HS.sm(.60,.95,rho); sc*=(1-v[...,None]*np.array([.08,.42,.40])); lim=HS.sm(1.05,.985,w)[...,None]; out=col*lim+sc*(1-lim); Image.fromarray((srgb(out)*255).astype('u1')).save(path)
def eyes(V,pre,sub=1):
    G=GM.G; ob=[]; 
    if True: eyetex(pre+'_eye.png')
    m,nt,b=nodes('eye'); t=tex(nt,pre+'_eye.png'); nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.6; b.inputs['Specular IOR Level'].default_value=.0; b.inputs['Subsurface Weight'].default_value=.15; b.inputs['Subsurface Radius'].default_value=(1,.5,.3); b.inputs['Subsurface Scale'].default_value=.002
    g=bpy.data.materials.new('cornea'); g.use_nodes=True; nt=g.node_tree; nt.nodes.clear(); gl=nt.nodes.new('ShaderNodeBsdfGlass'); gl.inputs['IOR'].default_value=1.376; gl.inputs['Roughness'].default_value=.0; tr=nt.nodes.new('ShaderNodeBsdfTransparent'); lp=nt.nodes.new('ShaderNodeLightPath'); mx=nt.nodes.new('ShaderNodeMixShader'); mt=nt.nodes.new('ShaderNodeMath'); mt.operation='MAXIMUM'; o=nt.nodes.new('ShaderNodeOutputMaterial'); L=nt.links; L.new(lp.outputs['Is Shadow Ray'],mt.inputs[0]); L.new(lp.outputs['Is Diffuse Ray'],mt.inputs[1]); L.new(mt.outputs[0],mx.inputs[0]); L.new(gl.outputs[0],mx.inputs[1]); L.new(tr.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0])
    for sd in ('left_eye','right_eye'):
        k=G[sd]>.5; inn=k&(G['eye_interiors']>.5); exx=k&(G['eye_exteriors']>.5); F=GM.QF[inn[GM.QF].all(1)]; ir=V[inn&(G['irises']>.5)]; c=V[exx].mean(0); pc=V[inn&(G['pupils']>.5)].mean(0); rad=np.linalg.norm(ir-pc,axis=1).max(); ax=HS.nz(pc-c); ux=HS.nz(np.cross([0,1,0],ax)); uy=np.cross(ax,ux); q=V-pc; uv=np.stack([q@ux,q@uy],1)/(rad*2)*.5+.5
        ob.append(obj('eye_'+sd,V,F,uv[F],m,sub)[0]); ob.append(obj('cornea_'+sd,V,GM.QF[exx[GM.QF].all(1)],None,g,sub)[0])
    return ob
def tearline(V):
    m,nt,b=nodes('tear'); b.inputs['Transmission Weight'].default_value=1; b.inputs['Roughness'].default_value=.02; b.inputs['IOR'].default_value=1.33; rm=HS.rim(V)
    for nm,sg in (('L',1),('R',-1)):
        K=HS.along(V[rm[nm][1]],np.linspace(.02,.98,40)); ec=V[(GM.G['eye_exteriors']>.5)&(V[:,0]*sg>0)].mean(0); f=HS.nz(K-ec); K=K+[0,.00012,0]+f*.0001; a=np.arange(8)/8*2*np.pi; P=K[:,None]+np.array([0,1,0])*np.cos(a)[None,:,None]*.00026+f[:,None]*np.sin(a)[None,:,None]*.00034; I=np.arange(320).reshape(40,8); J=np.roll(I,-1,1); obj('tear_'+nm,P.reshape(-1,3),np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4),None,m)
def mouth(V):
    G=GM.G; me,nt,b=nodes('teeth'); b.inputs['Base Color'].default_value=(.72,.66,.55,1); b.inputs['Roughness'].default_value=.18; b.inputs['Subsurface Weight'].default_value=.5; b.inputs['Subsurface Scale'].default_value=.002; mg,nt,b=nodes('gum'); b.inputs['Base Color'].default_value=(.42,.13,.12,1); b.inputs['Roughness'].default_value=.25
    for n,mm in (('teeth',me),('gums',mg),('tongue',mg)): obj(n,V,GM.QF[(G[n]>.5)[GM.QF].all(1)],None,mm,1)
def head(V,pre,who,hair=True,seed=1):
    r=np.random.default_rng(seed); sk=GM.G['skin']>.5; k=sk[GM.QF].all(1); o,_=obj('skin',V,GM.QF[k],GM.QUV[k],skinmat(pre),2); eyes(V,pre); tearline(V); mouth(V); fem=who=='w'
    hb=hairmat('brow',1.0 if not fem else .97,.3,.35); strands('brows',HS.brows(V,r,620 if fem else 760,1.05 if fem else 1.3,fem),hb,.000034,.00001); strands('lashes',HS.lashes(V,r,fem),hairmat('lash',1.,.3,.3),.00004,.00001)
    if hair:
        H=(HS.woman if fem else HS.man)(V); hm=hairmat('hair',.975 if fem else 1.0,.35 if fem else .15,.27,.30,.18 if fem else .06); strands('hair',H['P'],hm,.00005 if fem else .000045,.000020)
        if H['baby'] is not None: strands('baby',H['baby'],hm,.000022,.000006)
        return H
def zlight():
    """big soft window in front and above, so the jaw throws a shade on the neck; weak fill; two thin rims"""
    import bpy
    for o in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(o)
    sc=bpy.context.scene; n=sc.world.node_tree.nodes['Background']; n.inputs[1].default_value=.30
    for loc,size,e,col in (((-1.15,-3.0,3.3),1.5,235,(1,.965,.925)),((3.2,-2.6,1.5),2.2,24,(.90,.95,1)),((2.3,2.6,2.6),.9,52,(.95,.98,1)),((-2.2,2.8,2.3),.9,24,(1,.97,.93))):
        l=bpy.data.objects.new('a',bpy.data.lights.new('a','AREA')); sc.collection.objects.link(l); l.data.size=size; l.data.energy=e; l.data.color=col; l.location=loc; l.rotation_euler=(Vector((0,0,1.15))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
