"""still pictures straight from the numbers, no GLB in between. python view.py out.jpg WxH samples clip@t 'cam;cam' [tattoo atlas prefix]"""
from tmesh import *; import look as LK, thair as TH, quick as Q, bpy, pickle
SKN=dict(blood=1.45,mel=1.75,tone=(.415,.232,.146),lip=(.38,.135,.115),seed=9,age=.02,circles=.12,pores=.95,moles=.010,beard=.24,freckle=.05,fem=0,browtint=.20,matte=.02,crease=.55,liner=.25,vessels=.5)
OUT=os.environ['P3_OUT']
def scalpdark(M_,sd,pre):
    from PIL import Image; k=np.clip(M_.put(sd),0,1)**1.3; a=np.asarray(Image.open(pre+'_col.png')).astype('f4'); Image.fromarray((a*(1-.84*k)[...,None]).astype('u1')).save(pre+'_col.png')
def headtex(s,S=4096):
    pre=OUT+'t'; cfg=dict(SKN); sc=HS.Scalp(s.g,TH.LINE,noise=0); dp_=sc.depth(s.g); az_=np.degrees(np.abs(np.arctan2(s.g[:,0],s.g[:,2]-sc.c[2]))); nb_=HS.sm(95,118,az_); sd=HS.sm(-.001,.012,dp_)*(1-nb_)+HS.sm(-.002,.034,dp_)*nb_; sd[GM.G['ears']>.5]=0; cfg['scalp']=sd
    if not os.path.exists(pre+'_col.png') or os.environ.get('BAKE'): scalpdark(SK.bake(s.g.astype('f4'),cfg,pre,S),sd,pre)
    return pre
def strandpose(s,P,M_): h=M_[s.rig.names.index('head')]; return P@h[:3,:3].T+h[:3,3]
def build(clip='idle',t=0.,bodymat=None,hair=True):
    s=skin(); pre=headtex(s); M_=Clip(s.rig,s.G,clip).pose(t); X=lbs(s.P,s.W,M_); g=lbs(s.g,s.Wg,M_); r=np.random.default_rng(3); nb,nh,nt=s.nF; sk=LK.skinmat(pre); bm=bodymat(s) if bodymat else plain()
    UV=np.zeros((len(s.F),4,2)); kq=np.where((GM.G['skin_exterior']>.5)[GM.QF].all(1))[0]; key={tuple(q):i for i,q in zip(kq,GM.QF[kq])}; UV[nb:nb+nh]=np.array([GM.QUV[key[tuple(q)]] for q in s.gs]); 
    if bodymat: UV[:nb]=s.Uat[:nb]; UV[nb+nh:]=s.Uat[nb+nh:]
    me=bpy.data.meshes.new('skin'); me.from_pydata(LK.Z(X).tolist(),[],[[int(i) for i in f if i>=0] for f in s.F]); l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',UV[s.F>=0].astype('f4').ravel()); me.materials.append(sk); me.materials.append(bm); mi=np.ones(len(s.F),int); mi[nb:nb+nh]=0; me.polygons.foreach_set('material_index',mi); me.shade_smooth(); o=bpy.data.objects.new('skin',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('s','SUBSURF'); m.render_levels=1
    extra=(GM.G['skin']>.5)&~(GM.G['skin_exterior']>.5); F2=GM.QF[(GM.G['skin']>.5)[GM.QF].all(1)&extra[GM.QF].any(1)]; k2=(GM.G['skin']>.5)[GM.QF].all(1)&extra[GM.QF].any(1); im,_n,b=LK.nodes('inner'); b.inputs['Base Color'].default_value=(.13,.035,.03,1); e_=(GM.G['eye_sockets']>.5)[F2].any(1); LK.obj('rim',g,F2[e_],GM.QUV[k2][e_],sk,1); LK.obj('inner',g,F2[~e_],GM.QUV[k2][~e_],im,1)
    LK.eyes(g,pre); LK.tearline(g); LK.mouth(g); rg=s.g; hb=darkhair(); LK.strands('brows',strandpose(s,HS.brows(rg,r,620,1.5,False,1.1),M_),hb,.000030,.000008); LK.strands('lashes',strandpose(s,HS.lashes(rg,r,False),M_),hb,.00004,.00001)
    if hair:
        H=np.load(OUT+'hair.npz'); hm=darkhair(); LK.strands('hair',strandpose(s,H['P'],M_),hm,.000048,.000034); LK.strands('baby',strandpose(s,H['baby'],M_),hm,.000028,.00001)
    return s,M_
def inked(s): s.Uat=np.load(OUT+'Uat.npy'); return LK.skinmat(OUT+'tb')
def darkhair():
    m=LK.hairmat('hair_black',1.,.05,.36,.50,.03); h=[n for n in m.node_tree.nodes if n.type=='BSDF_HAIR_PRINCIPLED'][0]; h.inputs['IOR'].default_value=1.38; h.inputs['Melanin'].default_value=1.; return m
def plain():
    m,nt,b=LK.nodes('skin_body'); b.inputs['Base Color'].default_value=(.560,.342,.235,1); b.inputs['Roughness'].default_value=.5; b.subsurface_method='RANDOM_WALK_SKIN'; b.inputs['Subsurface Weight'].default_value=1; b.inputs['Subsurface Radius'].default_value=(1,.32,.16); b.inputs['Subsurface Scale'].default_value=.0045; return m
def cams(txt,s,M_):
    e=lbs(((s.rig.P['eye.L']+s.rig.P['eye.R'])/2)[None],np.eye(len(s.rig.names))[[s.rig.names.index('head')]],M_)[0]; v=[]
    for q in txt.split(';'): a=[float(x) for x in q.lstrip('F').split(',')]; o=np.array([e[0],-e[2],e[1]]) if q[0]=='F' else 0*e; v.append((tuple(o+a[:3]),tuple(o+a[3:6]),a[6]))
    return v
if __name__=='__main__':
    out,wh,sp,ct,cm=sys.argv[1:6]; w,h=map(int,wh.split('x')); c=Q.start(w,h,int(sp)); cl,t=ct.split('@'); s,M_=build(cl,float(t),None if os.environ.get('PLAIN') else inked); sc=bpy.context.scene; sc.cycles.transparent_max_bounces=16; sc.cycles_curves.shape='RIBBONS'; Q.shots(c,cams(cm,s,M_),out)
