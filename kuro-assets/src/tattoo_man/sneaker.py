"""plain low trainers: cup sole, one-piece upper with toe cap line, lace stay, tongue, six rows of flat laces. python sneaker.py = test picture"""
from tmesh import *; from person import garment
def frame(P,sg):
    """heel point, forward and outward direction, length of the foot, from the shoe that came with the body"""
    Q=P[P[:,0]*sg>0]; q=Q[:,[0,2]]; c=q.mean(0); _,v=np.linalg.eigh(np.cov((q-c).T)); f=v[:,1]; f=f if f[1]>0 else -f; t=(q-c)@f; o=np.array([-f[1],f[0]]); o=o if o[0]*sg>0 else -o; w=(q-c)@o; c=c+o*(np.percentile(w,2)+np.percentile(w,98))/2; return c+f*t.min(),f,o,t.max()-t.min(),Q
def W_(u):
    from scipy.interpolate import PchipInterpolator as Pc
    w=Pc([0,.12,.25,.40,.55,.70,.82,.92,1],[.0315,.0345,.0360,.0365,.0410,.0465,.0460,.0420,.0385])(u); e=lambda t: np.sqrt(np.clip(1-(1-np.clip(t,0,1))**2,0,1)); return w*e(u/.115)*e((1-u)/.19)**.92
def smooth1(x,n=7): k=np.hanning(n+2)[1:-1]; k/=k.sum(); return np.convolve(np.pad(x,n//2,'edge'),k,'valid')
def shoe(L,kw=1.):
    """local: x outwards, y up, z forward from the heel. -> list of (name, points, quads)"""
    n=120; q=np.linspace(0,1,n); u=.72*(1-np.cos(np.pi*q))/2+.28*q; u=np.where(u<.02,u**2/.02*.5+u*.5,u); w=W_(u)*kw; cx=.0050*np.exp(-((u-.68)/.22)**2)*-1+.006*sm(.75,1.,u)*-1; z=u*L; spring=.011*sm(.78,1.,u)**1.5+.004*sm(.12,0,u)
    o=[]
    # cup sole: profile rings round the outline
    ol=np.r_[np.c_[cx+w,z],np.c_[cx-w,z][::-1]]; sp=np.r_[spring,spring[::-1]]; uu=np.r_[u,u[::-1]]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[ol,ol[:1]],axis=0),axis=1))]; m=220; t=np.linspace(0,d[-1],m+1)[:-1]; I=lambda y: np.interp(t,d,np.r_[y,y[:1]]); ol=np.stack([I(ol[:,0]),I(ol[:,1])],1); sp,uu=I(sp),I(uu)
    for _ in range(3): ol=.5*ol+.25*(np.roll(ol,1,0)+np.roll(ol,-1,0))
    tn=nrm_(np.roll(ol,-1,0)-np.roll(ol,1,0)); nr=np.stack([tn[:,1],-tn[:,0]],1); nr*=np.sign((nr*(ol-ol.mean(0))).sum()); hs=np.interp(uu,[0,.3,.6,1],[.028,.026,.022,.023]); rows=[]
    for f,out in ((0,-.012),(0,-.0025),(.04,-.0006),(.12,.0008),(.45,.0012),(.70,.0010),(.72,.0001),(.76,.0001),(.78,.0010),(.94,.0008),(1.,-.0008),(1.0,-.0045)): p=ol+nr*out; rows.append(np.c_[p[:,0],sp*(1-.25*f)+hs*f,p[:,1]])
    V=np.array(rows); c0=np.c_[cx.mean()+0*t,sp,ol[:,1]]; V=np.r_[[np.c_[np.interp(ol[:,1]/L,u,cx),sp,np.clip(ol[:,1],.012,L-.012)]],V]; r_=len(V); I_=np.arange(r_*m).reshape(r_,m); J=np.roll(I_,-1,1); Fs=np.stack([I_[:-1],J[:-1],J[1:],I_[1:]],-1).reshape(-1,4); o.append(('sole',V.reshape(-1,3),Fs))
    # upper: an arch over every station, opened round the ankle
    M_=73; v=np.linspace(-1,1,M_); v=np.sign(v)*np.abs(v)**.9; top=smooth1(np.interp(u,[0,.05,.16,.30,.42,.52,.64,.76,.88,.96,1],[.084,.088,.084,.080,.092,.092,.0790,.0660,.0575,.0480,.030]),9); z=np.where(u<.2,z+.0035*(1-u/.2),z); base=np.interp(u,[0,.3,.6,1],[.025,.023,.019,.021])+spring*.75; a=v*np.pi/2; e=np.interp(u,[0,.3,.6,1],[.45,.50,.72,.80])[:,None]; X=np.sign(a)*np.abs(np.sin(a))[None]**np.interp(u,[0,.4,.6,1],[.62,.66,.90,.92])[:,None]; Y=np.cos(a)[None]**e; lean=np.interp(u,[0,.1,1],[.006,0,0])[:,None]
    ww=(w-.0032*sm(0,.02,w)).clip(0)[:,None]*(1-.16*sm(0,1,Y)*np.interp(u,[0,.5,.8,1],[1,.6,.2,0])[:,None]); x=cx[:,None]+X*ww+.004*Y*np.interp(u,[0,.4,.8],[0,-.6,0])[:,None]; y=base[:,None]+Y*(top-base)[:,None]; zz=z[:,None]+0*x; zz=zz+np.interp(u,[0,.06,.2],[.004,.0035,0])[:,None]+np.sin(np.pi*Y)*-.0035*np.interp(u,[0,.10],[1,0])[:,None]-np.interp(u,[.9,1],[0,1])[:,None]*(.010*Y**2+.003)
    hz,hl,hw=.215*L,.175*L,.0270; q=np.hypot((x-cx[:,None])/hw,(zz-hz)/hl); hole=1-sm(.86,1.06,q); pad=.0030*np.exp(-((q-1.13)/.12)**2); y=y-hole*(y-.045)+pad*(u<.45)[:,None]
    P=np.stack([x,y,zz],-1); ii=np.arange(n*M_).reshape(n,M_); F=np.stack([ii[:-1,:-1],ii[:-1,1:],ii[1:,1:],ii[1:,:-1]],-1).reshape(-1,4); N=tnorm(P.reshape(-1,3),np.r_[F[:,:3],F[:,[0,2,3]]]); up=np.sign(N.reshape(n,M_,3)[n//2+25,M_//2,1]); F=F if up>0 else F[:,::-1]; N=(N*up).reshape(n,M_,3)
    lat=np.abs(x-cx[:,None]); uz=zz/L; d_=np.zeros_like(x); g=lambda a,c: np.exp(-(a/c)**2)
    thr=np.interp(uz,[.40,.50,.72,.76],[.0165,.0135,.0105,.0]); inth=(uz>.40)&(uz<.755); stay=sm(-.0005,.0012,lat-thr)*inth; outer=.0175+thr*.9; d_+=.0017*stay*(1-sm(-.0005,.0012,lat-outer))                          # lace stay, a second layer
    d_-=.0022*(1-sm(-.001,.0015,lat-thr))*inth; d_-=.0011*g(uz-.775-.25*(lat/.045)**2*-.28,.0036); d_+=.0008*sm(.0,.01,uz-.775-.25*(lat/.045)**2*-.28); d_-=.0008*g(uz-.10-.35*(y-.03),.0035)*(1-hole); d_+=.0008*g(y-base[:,None]-.001,.0015)
    P=P+N*(d_*(1-hole))[...,None]; o.append(('upper',P.reshape(-1,3),F)); Nt=tnorm(P.reshape(-1,3),np.r_[F[:,:3],F[:,[0,2,3]]]); kd=cKDTree(P.reshape(-1,3)[:,[0,2]]+np.where(hole.ravel()[:,None]>.2,9.,0.)); Pv=P.reshape(-1,3); mid=lambda zc: np.interp(zc/L,u,cx)
    def onto(px,pz,h): d,j=kd.query(np.c_[px,pz],k=8); wt=1/(d**2+1e-7); wt/=wt.sum(1,keepdims=True); return np.c_[px,(Pv[j,1]*wt).sum(1),pz]+nrm_((Nt[j]*wt[...,None]).sum(1))*np.asarray(h)[:,None]
    def strip(c,nn,wd,th):
        t_=nrm_(np.gradient(c,axis=0)); b=nrm_(np.cross(t_,nn)); a_=np.arange(10)/10*2*np.pi; ca=np.sign(np.cos(a_))*np.abs(np.cos(a_))**.6; V=c[:,None]+b[:,None]*ca[None,:,None]*wd+np.cross(b,t_)[:,None]*np.sin(a_)[None,:,None]*th; k=np.arange(len(c)*10).reshape(-1,10); j=np.roll(k,-1,1); return V.reshape(-1,3),np.stack([k[:-1],j[:-1],j[1:],k[1:]],-1).reshape(-1,4)
    LV,LF,b0=[],[],0
    def put(V,F):
        nonlocal b0
        LV.append(V); LF.append(F+b0); b0+=len(V)
    for k,uc in enumerate(np.linspace(.725,.455,6)):
        s_=np.linspace(-1,1,25); hw_=np.interp(uc,[.40,.50,.72,.76],[.0165,.0135,.0105,.009])+.0045; px=mid(uc*L)+s_*hw_; pz=np.full(25,uc*L)+.0035*s_*(1 if k%2 else -1)*.35; h=.0026-.0042*np.abs(s_)**8; h=np.where(np.abs(s_)<.75,.0040,h); h=smooth1(h,5); c=onto(px,pz,h); put(*strip(c,np.tile([0,1.,.25],(25,1)),.0031,.0009))
    # bow
    uc=.455; c0=onto(np.array([mid(uc*L)]),np.array([uc*L]),[.0062])[0]
    for sd in (1,-1):
        a_=np.linspace(0,1,30); l=np.stack([sd*(.026*np.sin(np.pi*a_)**.8),-.004*np.sin(np.pi*a_)+.004*np.sin(2*np.pi*a_)*.6,.012*np.sin(2*np.pi*a_)*.6+.006*np.sin(np.pi*a_)],1)+c0; px,pz=l[:,0],l[:,2]; f=onto(px,pz,np.full(30,.0042)); l[:,1]=np.maximum(f[:,1],l[:,1]*.3+f[:,1]*.7); put(*strip(l,np.tile([0,1.,.1],(30,1)),.0026,.0008))
        a_=np.linspace(0,1,24); px=c0[0]+sd*(.004+.024*a_); pz=c0[2]+.004+.022*a_**1.3; l=onto(px,pz,.0042-.0012*a_); l[0]=c0; put(*strip(l,np.tile([0,1.,.1],(24,1)),.0026,.0008))
    a_=np.linspace(-1,1,9); put(*strip(c0+np.stack([.0045*a_,.0016-.0012*a_**2,0*a_],1),np.tile([0,1.,0],(9,1)),.0036,.0022)); o.append(('laces',np.concatenate(LV),np.concatenate(LF))); return o
def pair(s,sh):
    """both trainers in the place of the shoe that the clothes were fitted to"""
    R_={}
    for sg in (1,-1):
        h,f,out,L,Q=frame(sh['P'],sg); k=sh['P'][:,0]*sg>0; h=h+f*.011; L=L-.013
        for n,V,F in shoe(L,1.02): X=np.c_[h[0]+out[0]*V[:,0]+f[0]*V[:,2],V[:,1]+sh['P'][:,1].min(),h[1]+out[1]*V[:,0]+f[1]*V[:,2]]; fl=np.linalg.det(np.array([[out[0],0,out[1]],[0,1,0],[f[0],0,f[1]]]))<0; F=F[:,::-1] if fl else F; W=skinw(X,sh['P'][k],sh['W'][k]); R_.setdefault(n,[]).append((X,F,W))
    return {n:(np.concatenate([a[0] for a in v]),np.concatenate([v[0][1],v[1][1]+len(v[0][0])]),np.concatenate([a[2] for a in v])) for n,v in R_.items()}
COL=dict(sole=(.60,.595,.57),upper=(.55,.545,.53),laces=(.66,.655,.63))
if __name__=='__main__':
    import quick as Q; s=skin(); sh=garment('shoes','shoes05',s.Vraw,s.fl,s.Wb); h,f,o_,L,q=frame(sh['P'],1); t=(q[:,[0,2]]-h)@f/L; w=(q[:,[0,2]]-h)@o_
    for a in np.linspace(.05,.95,10): k=np.abs(t-a)<.05; print(round(a,2),'top',round(q[k][:,1].max(),3),'x',round(w[k].min(),3),round(w[k].max(),3))
    print('length',L,'low',sh['P'][:,1].min()); A=pair(s,sh); c=Q.start(640,520,12); [Q.mesh(n,A[n][0],A[n][1],COL[n],.5) for n in A]; m=A['upper'][0].mean(0); p=A['upper'][0]; p=p[p[:,0]>0].mean(0); p=(p[0],-p[2],.05); Q.shots(c,[((p[0]+.75,p[1]-.5,.35),p,85),((p[0]-.1,p[1]-.8,.55),p,85),((p[0]+.9,p[1]+.05,.12),p,85),((p[0]+.3,p[1]+.8,.3),p,85)],'/home/user/work/t/sn.jpg',2)
