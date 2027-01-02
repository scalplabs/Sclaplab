"""real strands: roots on the scalp, a few hundred simulated guide hairs, tens of thousands of hairs between them"""
import numpy as np, gnm as GM, face as FC
from scipy.spatial import cKDTree
sm=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); nz=lambda v: v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def vnorm(V,F):
    n=np.zeros_like(V); 
    for a,b,c in ((0,1,2),(0,2,3)):
        m=np.cross(V[F[:,b]]-V[F[:,a]],V[F[:,c]]-V[F[:,a]])
        for k in (a,b,c): np.add.at(n,F[:,k],m)
    return nz(n)
HLW=[(0,.0635),(12,.0645),(25,.0635),(38,.0565),(48,.044),(57,.027),(65,.010),(71,-.012),(75,-.020),(78,-.004),(84,.010),(98,.010),(106,-.012),(116,-.034),(128,-.052),(145,-.070),(165,-.076),(180,-.073)]
HLM=[(0,.060),(12,.061),(25,.062),(36,.060),(46,.049),(54,.034),(62,.022),(67,.000),(70,-.022),(74,-.030),(77,-.010),(82,.006),(98,.006),(106,-.014),(116,-.036),(128,-.054),(145,-.066),(165,-.070),(180,-.068)]
class Scalp:
    def __init__(s,V,line,F=None,noise=.0022):
        s.V=V; s.F=GM.QF[(GM.G['skin_exterior']>.5)[GM.QF].all(1)]; s.N=vnorm(V,s.F); L=FC.lm(V); s.L=L; s.e=(L[36:42].mean(0)+L[42:48].mean(0))/2; s.c=s.e+[0,.030,-.092]; s.line=np.array(line); use=np.unique(s.F); s.kd=cKDTree(V[use]); s.kp=V[use]; s.kn=s.N[use]; s.noise=noise
    def depth(s,P):
        """metres inside the hairline"""
        q=P-s.c; ph=np.degrees(np.arctan2(np.abs(q[:,0]),q[:,2])); h=np.interp(ph,s.line[:,0],s.line[:,1]); w=np.sin(P[:,0]*410+1)*np.sin(P[:,1]*530+2)+.6*np.sin(P[:,0]*900+P[:,2]*700); ear=np.zeros(len(P))
        return P[:,1]-s.e[1]-h+s.noise*w
    def roots(s,n,r,soft=.007,lo=-.001):
        F=s.F; T=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); ears=(GM.G['ears']>.5)[T].any(1); T=T[~ears]; A=np.linalg.norm(np.cross(s.V[T[:,1]]-s.V[T[:,0]],s.V[T[:,2]]-s.V[T[:,0]]),axis=1); c=s.V[T].mean(1); A=A*(s.depth(c)>-.012); k=r.choice(len(T),n*3,p=A/A.sum()); u=r.random((n*3,2)); f=u.sum(1)>1; u[f]=1-u[f]; w=np.c_[1-u.sum(1),u]; P=(s.V[T[k]]*w[...,None]).sum(1); N=nz((s.N[T[k]]*w[...,None]).sum(1)); d=s.depth(P); keep=r.random(len(P))<sm(lo,soft,d); return P[keep][:n],N[keep][:n],d[keep][:n]
    def near(s,P,k=4):
        d,i=s.kd.query(P.reshape(-1,3),k=k,workers=3); w=1/(d**2+1e-8); w/=w.sum(1,keepdims=True); n=nz((s.kn[i]*w[...,None]).sum(1)); h=(((P.reshape(-1,3)[:,None]-s.kp[i])*n[:,None]).sum(2)*w).sum(1); return h.reshape(P.shape[:-1]),n.reshape(P.shape),d[:,0].reshape(P.shape[:-1])
def settle(sc,R0,D,LEN,off,n=26,steps=420,bend=.25,g=9.8,stiff=None,wind=None,extra=None):
    """hangs the guide hairs: R0 roots, D first direction, LEN length, off: height over the skin of each guide (metres)"""
    G=len(R0); seg=LEN/(n-1); t=np.linspace(0,1,n); P=R0[:,None]+D[:,None]*(t[None,:,None]*LEN[:,None,None]); Q=P.copy(); dt=1/90; st=np.full(G,bend) if stiff is None else stiff; rest=D
    for it in range(steps):
        v=(P-Q)*.90; Q=P.copy(); P=P+v; P[:,:,1]-=g*dt*dt
        if wind is not None: P+=wind(P,t)*dt*dt
        P[:,0]=R0; P[:,1]=R0+D*seg[:,None]
        for _ in range(6):
            for o in (0,1):                                            # lengths, red and black
                a,b=P[:,o:-1:2],P[:,o+1::2]; d=b-a; l=np.linalg.norm(d,axis=2,keepdims=True); c=d*(1-seg[:,None,None]/np.maximum(l,1e-9)); wa=np.full(a.shape[1],.5); 
                if o==0: wa[0]=0
                wb=1-wa; P[:,o:-1:2]=a+c*wa[None,:,None]; P[:,o+1::2]=b-c*wb[None,:,None]
            m=(P[:,:-2]+P[:,2:])/2; d=(m-P[:,1:-1]); k=(st[:,None]*(1-.75*t[1:-1])[None])[...,None]; P[:,1:-1]+=d*k*.5; P[:,2:]-=d*k*.25; P[:,0]=R0; P[:,1]=R0+D*seg[:,None]
        if it%2==0 or it>steps-20:
            h,nn,dd=sc.near(P); o=off[:,None]*sm(0,.16,t)[None]; pen=(o-h).clip(0)*(dd<.06); pen[:,:2]=0; P+=nn*pen[...,None]*.7; Q+=nn*pen[...,None]*.7*.9
            if extra is not None: P=extra(P,t)
    # equal lengths along the line again
    return P
def resample(P,m):
    L=np.r_['1',np.zeros((len(P),1)),np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=2),1)]; u=np.linspace(0,1,m); return np.stack([np.stack([np.interp(u*L[i,-1],L[i],P[i,:,a]) for a in range(3)],1) for i in range(len(P))])
def fill(sc,G,R0,side,R,N,sideR,r,m=22,clump=14,cl=.7,frizz=.0012,wave=.003,cut=(.8,1.),lift=.0008,k=4,fly=.02,strand=.0,layer=.0):
    """hairs between the guides"""
    G=resample(G,m); n=len(R); O=np.zeros((n,m,3)); t=np.linspace(0,1,m); rel=G-R0[:,None]
    for sd in np.unique(side):
        gi=np.where(side==sd)[0]; ci=np.where(sideR==sd)[0]
        if not len(ci): continue
        d,j=cKDTree(R0[gi]).query(R[ci],k=min(k,len(gi))); w=1/(d**2+4e-6); w/=w.sum(1,keepdims=True); O[ci]=(rel[gi][j]*w[...,None,None]).sum(1)
    lens=r.uniform(*cut,n)*(1-layer*r.random(n//60+1)[(cKDTree(R[r.choice(n,n//60+1,replace=False)]).query(R)[1])]**1.5); O=O*1.; T=np.minimum(t[None]*lens[:,None],1); P=np.empty_like(O); i0=np.minimum((T*(m-1)).astype(int),m-2); f=T*(m-1)-i0; a=np.take_along_axis(O,i0[...,None],1); b=np.take_along_axis(O,i0[...,None]+1,1); P=R[:,None]+a*(1-f[...,None])+b*f[...,None]
    nc=max(n//clump,1); C=r.choice(n,nc,replace=False); 
    key=np.c_[R,sideR*.05]; _,ic=cKDTree(key[C]).query(key+r.normal(0,.0012,key.shape)*[1,1,1,0]); ic=C[ic]; cs=cl*r.uniform(.5,1.1,n).clip(0,1); pull=sm(.03,.5,t)[None]*cs[:,None]*(1-.25*t[None]**3); jit=nz(r.normal(0,1,(n,3)))*r.uniform(.1,1,(n,1))**.5; tgt=P[ic]+jit[:,None]*.0013*(1-.3*t[None,:,None]); P=P+(tgt-P)*pull[...,None]
    ph=r.uniform(0,6.28,(nc,3))[np.searchsorted(np.sort(C),ic)%nc]; fr=r.uniform(3,6,(nc,1))[np.searchsorted(np.sort(C),ic)%nc]; P+=wave*(np.sin(t[None,:,None]*fr[:,None]+ph[:,None])*(t[None,:,None]**1.2))
    ph=r.uniform(0,6.28,(n,3)); fr=r.uniform(6,22,(n,1)); P+=frizz*r.uniform(.2,1.3,(n,1,1))*np.sin(t[None,:,None]*fr[:,None]+ph[:,None])*sm(0,.3,t)[None,:,None]
    fl=r.random(n)<fly; P[fl]+=(nz(N[fl]+r.normal(0,.6,(fl.sum(),3)))[:,None]*(t[None,:,None]**1.3)*r.uniform(.004,.028,(fl.sum(),1,1)))
    P[:,0]=R; h,nn,dd=sc.near(P); pen=(lift+.0006*r.random((n,1))-h).clip(0)*(dd<.05)*sm(0,.1,t)[None]; P+=nn*pen[...,None]; return P
# ---------------------------------------------------------------- styles
def woman(V,seed=1,n=62000,length=.25,part=.014):
    r=np.random.default_rng(seed); sc=Scalp(V,HLW); R0,N0,d0=sc.roots(1100,r); c,e=sc.c,sc.e
    def setup(R,N):
        x=R[:,0]-part; sd=np.where(x>=0,1,-1); top=sm(.03,.105,R[:,1]-e[1]); fr=sm(-.03,.05,R[:,2]-c[2]); bk=1-fr
        d=np.stack([sd*(.95*top+.35*(1-top)),.10*top-.75*(1-top),-.35*top*(1-fr)-.55*fr*(1-top)-.28*fr*top-.1*bk],1); d+=N*(.55*top+.18)[:,None]; near=np.exp(-(np.abs(x)/.010)**2)*top; d+=N*near[:,None]*.30
        return sd,nz(d),top,fr,x
    sd,D,top,fr,x=setup(R0,N0); lay=np.clip(.15+.9*top*np.exp(-(np.abs(x)/.060)**2)+.25*top,0,1); off=.0025+.0085*lay; LEN=length*(.72+.34*top+.05*(1-fr))*r.uniform(.95,1.05,len(R0))
    def keep(P,t):                                                     # the front hair opens like a curtain: stays clear of the eyes and mouth
        q=P-e; w=(q[...,2]>-.045)*(q[...,1]<.045)*(q[...,1]>-.17); lim=np.interp(q[...,1],[-.17,-.10,-.04,0,.045],[.050,.056,.064,.064,.040]); s=sd[:,None]; a=s*q[...,0]; P[...,0]+=w*s*(lim-a).clip(0)*.25; return P
    G=settle(sc,R0,D,LEN,off,n=28,steps=460,bend=.10,extra=keep)
    u=np.linspace(0,1,28); az=np.arctan2(R0[:,0]-c[0],R0[:,2]-c[2]); w=sm(.22,.75,u)[None]; o_=nz((G-c)*[1,0,1]); tg=np.stack([o_[...,2],0*o_[...,0],-o_[...,0]],-1); ph=2.2*np.sin(az*3.1+1)+1.3*np.sin(az*7.3)+r.normal(0,.35,len(R0)); s_=2*np.pi*(u[None]*1.75)+ph[:,None]; G=G+tg*(.0150*w*np.sin(s_))[...,None]+o_*(.0115*w*np.cos(s_)+.006*w)[...,None]; cur=sm(.78,1.,u)[None]; G=G-o_*(.020*cur**1.5)[...,None]; h,nn,_=sc.near(G); G+=nn*((off[:,None]*sm(0,.16,u)[None]-h).clip(0))[...,None]
    q=G-e; lo=sm(.03,-.055,q[...,1]); G[...,2]-=.024*lo*sm(-.075,.0,q[...,2]); dn=sm(-.045,-.135,q[...,1]); G[...,0]-=.010*dn*np.sign(q[...,0])*sm(.03,.06,np.abs(q[...,0])); h,nn,_=sc.near(G); G+=nn*((off[:,None]*sm(0,.16,u)[None]-h).clip(0))[...,None]
    R,N,_=sc.roots(n,r); sR=np.where(R[:,0]-part+r.normal(0,.0022,n)>=0,1,-1); P=fill(sc,G,R0,sd,R,N,sR,r,m=26,clump=42,cl=.80,frizz=.0013,wave=.0070,layer=.22,cut=(.80,1.05),fly=.020)
    b=Scalp(V,[(a,h-.004) for a,h in HLW],noise=.003); q,nq,dq=b.roots(2600,r,.006); k=(b.depth(q)<.006)&(q[:,1]>e[1]-.01); q,nq=q[k],nq[k]; s2=np.where(q[:,0]-part>=0,1,-1); D2=setup(q,nq)[1]; l=r.uniform(.008,.028,len(q)); t=np.linspace(0,1,26)[None,:,None]; B=q[:,None]+D2[:,None]*t*l[:,None,None]+(-nq[:,None]*.25+np.array([0,-.25,-.1]))*(t**2)*l[:,None,None]; h,nn,_=sc.near(B); B+=nn*(.0006-h).clip(0)[...,None]
    return dict(P=P,baby=B,guides=G,scalp=sc,R0=R0,side=sd)
def comb(sc,R0,N0,field,LEN,hm,n=14,rise=.35,jit=None):
    """short hair: every hair leaves the skin, bends into the combing direction and runs along the head at its height"""
    P=[R0.copy()]; p=R0.copy(); seg=(LEN/(n-1))[:,None]; 
    for k in range(1,n):
        t=k/(n-1); h,nn,_=sc.near(p); f=field(p); f=f if jit is None else nz(f+jit*(.4+.6*t)); f=nz(f-nn*(f*nn).sum(1)[:,None]); want=hm*np.sin(np.pi/2*min(t/.55,1))*(1-.30*max(t-.55,0)/.45); up=np.clip((want-h)/seg[:,0],-.9,.95); d=f*np.sqrt(1-up**2)[:,None]+nn*up[:,None]; d=nz(d) if k==1 else nz(d*.55+nz(P[-1]-P[-2] if k>1 else d)*.45); p=p+d*seg; P.append(p.copy())
    return np.stack(P,1)
def man(V,seed=2,n=46000):
    """short sides, longer top parted on one side and lifted off the forehead"""
    r=np.random.default_rng(seed); sc=Scalp(V,HLM,noise=.0060); R0,N0,d0=sc.roots(1700,r); c,e=sc.c,sc.e; cr=c+[.010,.072,-.052]; pt=-.036
    def parts(R): return sm(.040,.074,R[:,1]-e[1]),sm(-.02,.07,R[:,2]-c[2])
    def field(R):
        top,fr=parts(R); q=R-cr; out=nz(q*[1,0,1]); x=R[:,0]-pt; a=sm(-.005,.012,x); cu=np.stack([-q[:,2],0*x,q[:,0]],1); cu=nz(cu); swe=np.stack([.95*a-.70*(1-a),0*a,-.42*a*(1-sm(.02,.07,x))-.62*sm(.03,.075,x)-.55*(1-a)],1)
        d=((out*.75+cu*.45)*(1-fr)[:,None]+swe*fr[:,None])*top[:,None]+np.array([0,-1.,-.30])*(1-top)[:,None]; return nz(d)
    def setup(R,N): top,fr=parts(R); return np.where(R[:,0]>pt,1,-1),nz(field(R)+N*.5),top,fr
    sd,D,top,fr=setup(R0,N0); dep=sc.depth(R0); LEN=(.004+.013*sm(.0,.055,dep))*(1-top)+top*(.038+.030*fr)*(1-.30*sm(.035,.068,np.abs(R0[:,0]))); LEN*=r.uniform(.9,1.1,len(R0)); az=np.arctan2(R0[:,0],R0[:,2]-c[2]); hm=(.0010+.0035*sm(0,.05,dep))*(1-top)+top*(.0095+.013*fr*sm(-.004,.02,np.abs(R0[:,0]-pt)))*(1-.5*sm(.030,.066,np.abs(R0[:,0])))*(1+.20*np.sin(az*9+1)+.16*np.sin(R0[:,2]*260)+r.normal(0,.13,len(R0))); off=hm
    cl_=r.normal(0,1,(150,3)); jt=.30*cl_[cKDTree(R0[r.choice(len(R0),150,replace=False)]).query(R0)[1]]+.12*r.normal(0,1,R0.shape); G=comb(sc,R0,N0,field,LEN,hm,jit=jt*top[:,None])
    R,N,_=sc.roots(n,r,.013,-.003); sR=np.where(R[:,0]-pt+r.normal(0,.0015,n)>0,1,-1); tp=sm(.030,.068,R[:,1]-e[1]); P=fill(sc,G,R0,sd,R,N,sR,r,m=12,clump=12,cl=.62,frizz=.0006,wave=.0028,cut=(.60,1.06),fly=.005)
    b=Scalp(V,[(a,h-.003) for a,h in HLM],noise=.003); q,nq,dq=b.roots(2200,r,.006); k=(b.depth(q)<.006); q,nq=q[k],nq[k]; D2=setup(q,nq)[1]; l=r.uniform(.006,.020,len(q)); t=np.linspace(0,1,12)[None,:,None]; B=q[:,None]+D2[:,None]*t*l[:,None,None]+(np.array([0,-.3,0]))*(t**2)*l[:,None,None]; h,nn,_=sc.near(B); B+=nn*(.0006-h).clip(0)[...,None]
    return dict(P=P,baby=B,guides=G,scalp=sc,R0=R0,side=sd)
# ---------------------------------------------------------------- brows, lashes
SOFT=False
def browline(V,sc,sg,fem):
    L=sc.L; idx=(22,23,24,25,26) if sg>0 else (21,20,19,18,17); K=L[list(idx)].copy(); K[:,1]=K[:,1].mean()+(K[:,1]-K[:,1].mean())*(.50 if fem else .42)-(.0012 if fem else .0018); K[:,1]=K[:,1]+((K[:,1].mean()-K[:,1])*.55+.0034 if SOFT else 0); K[0]+=[sg*.0010 if fem else sg*.0004,.0006 if fem else .0005,0]; K[-1]+=[sg*.004,-.0026 if fem else -.0012,-.004]; return K
def brows(V,r,n=420,thick=1.,fem=True,lw=1.):
    sc=Scalp(V,HLW); L=sc.L; o=[]
    for sg,idx in ((1,(22,23,24,25,26)),(-1,(21,20,19,18,17))):
        K=browline(V,sc,sg,fem); u=r.beta(1.15,1.25,n); s=np.linspace(0,1,5); c=np.stack([np.interp(u,s,K[:,a]) for a in range(3)],1); h=.0038*thick*np.interp(u,[0,.12,.45,.75,1],[.75,1.,.95,.62,.18]); v=(r.normal(0,.52,n)).clip(-1.25,1.25); P=c+np.stack([0*u,v*h,0*u],1); hh,nn,_=sc.near(P); P-=nn*hh[:,None]; hh,nn,_=sc.near(P); P-=nn*hh[:,None]
        ax=nz(K[-1]-K[0]); al=np.interp(u,[0,.1,.3,1],[62,46,22,2])-v*np.interp(u,[0,.3,1],[8,20,16])+r.normal(0,7,n); al=np.radians(al); d=ax*np.cos(al)[:,None]+np.array([0,1.,0])*np.sin(al)[:,None]; d-=nn*(d*nn).sum(1)[:,None]; d=nz(nz(d)+nn*.22); l=r.uniform(.0050,.0088,n)*np.interp(u,[0,.1,.8,1],[.7,1,.95,.7])*lw; t=np.linspace(0,1,7)[None,:,None]; B=P[:,None]+d[:,None]*t*l[:,None,None]+(ax*.35-nn*.30+[0,-.18,0])[:,None]*(t**2)*l[:,None,None]; h2,n2,_=sc.near(B); B+=n2*(.00025-h2).clip(0)[...,None]; o.append(B)
    return np.concatenate(o)
def rim(V):
    """edge of the eyelids next to the eyeball: {side: (upper points, lower points)} inner corner to outer corner"""
    so=GM.G['eye_sockets']>.5; ex=GM.G['skin_exterior']>.5; F=GM.QF; E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]); o={}
    fs=so[F].all(1); fx=ex[F].all(1)&~fs; A=set(map(tuple,np.sort(np.concatenate([F[fs][:,[i,(i+1)%4]] for i in range(4)]),1))); B=set(map(tuple,np.sort(np.concatenate([F[fx][:,[i,(i+1)%4]] for i in range(4)]),1))); S=np.array(list(A&B))
    for sg,nm in ((1,'L'),(-1,'R')):
        k=S[(V[S[:,0]][:,0]*sg>0)]; nb={}
        for a,b in k: nb.setdefault(a,[]).append(b); nb.setdefault(b,[]).append(a)
        st=max(nb,key=lambda q: -sg*V[q][0]); lp=[st]; pv=None; cu=st
        while True:
            nx=[q for q in nb[cu] if q!=pv]; 
            if not nx or nx[0]==st: break
            pv,cu=cu,nx[0]; lp.append(cu)
        lp=np.array(lp); j=np.argmax(sg*V[lp][:,0]); a,b=lp[:j+1],np.r_[lp[j:],lp[:1]][::-1]; o[nm]=(a,b) if V[a][:,1].mean()>V[b][:,1].mean() else (b,a)
    return o
def along(K,u):
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))]; return np.stack([np.interp(u*L[-1],L,K[:,a]) for a in range(3)],-1)
def lashes(V,r,fem=True):
    o=[]; rm=rim(V); t=np.linspace(0,1,8)[None,:,None]
    for nm,sg in (('L',1),('R',-1)):
        up,lo=rm[nm]; ec=V[GM.G['eye_exteriors']>.5]; ec=ec[ec[:,0]*sg>0].mean(0)
        for K,n,ln,uy in ((V[up],150 if fem else 120,.0078 if fem else .0062,1),(V[lo],75,.0038 if fem else .0032,-1)):
            cw=r.integers(0,n//3,n); u=np.clip((cw+.5)/(n//3)+r.normal(0,.006,n),.04,.985)*.95+.03; P=along(K,u); f=nz(P-ec); P=P+f*.0006; l=ln*np.interp(u,[0,.15,.65,1],[.45,.8,1.,.8])*r.uniform(.75,1.1,n); sp=(u-.45)*sg*.95; lean=np.interp(u,[0,1],[-.2,.55])*sg
            d=nz(np.stack([lean+r.normal(0,.07,n),np.full(n,-.10 if uy>0 else -.55)+r.normal(0,.05,n),np.full(n,1.)],1)); bendv=np.array([0,1.0 if uy>0 else -.15,-.15]); cen=np.sin(cw*2.4)*.05; B=P[:,None]+d[:,None]*t*l[:,None,None]+bendv*(t**2)*l[:,None,None]*(.55 if uy>0 else .5)+np.stack([cen,0*cen,0*cen],1)[:,None]*t*l[:,None,None]; o.append(B)
    return np.concatenate(o)
