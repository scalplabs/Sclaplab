"""look at the trousers: python cv.py clip@t"""
from tmesh import *; import quick as Q,pickle; import dress as DR
s=skin(); q=pickle.load(open(DR.OUT+'pants_rest.pkl','rb')); idle=Clip(s.rig,s.G,'idle').pose(0.); bind=inv_lbs(q['x'],q['W'],idle); cam=Q.start(520,760,10); v=[]; sh=garment('shoes','shoes05',s.Vraw,s.fl,s.Wb); Fs,_=C.quads(sh['sizes'],sh['fv'],sh['fuv'])
for k,x in enumerate(sys.argv[1].split(';')):
    n,t=x.split('@'); M_=Clip(s.rig,s.G,n).pose(float(t)); r=0 if n=='rest' else 0
    f=f'{DR.OUT}pants_{n}.npz'
    if os.path.exists(f): z=np.load(f); r=z['p'][np.abs(z['t']-float(t)).argmin()]
    o=np.array([k*9,0,0]); h=M_[0,:3,:3]@s.rig.P['hips']+M_[0,:3,3]; ox=[h[0],-h[2],0]; X=lbs(bind+r,q['W'],M_); Q.mesh('p%d'%k,X+o,np.c_[q['T'],np.full(len(q['T']),-1)],(.035,.035,.075),.33); Q.mesh('b%d'%k,lbs(s.P,s.W,M_)+o,s.F); Q.mesh('s%d'%k,lbs(sh['P'],sh['W'],M_)+o,Fs,(.6,.6,.58)); v+=[((k*9-1.5+h[0],-3.9-h[2],.9),(k*9+h[0],-h[2],.68),80),((k*9+3.4+h[0],1.8-h[2],.9),(k*9+h[0],-h[2],.68),80)]
for l in [o for o in Q.bpy.data.objects if o.type=='LIGHT']:
    for k in range(1,len(v)//2): m=l.copy(); Q.bpy.context.scene.collection.objects.link(m); m.location.x+=9*k
Q.shots(cam,v,'/home/user/work/t/cv.jpg')
