"""lays the drawings on the skin: every drawing is unrolled from its own spot on the body, so nothing is stretched and there are no seams"""
from tmesh import *; import ink as I1, ink2 as I2, uvr, numba as nb, heapq, cv2, time; from ink import *
OUT=os.environ['P3_OUT']
def atlas(s):
    """places torso+arms, hands and the neck strip on one square picture -> corner uv for body faces and strip"""
    U=s.UVb.copy(); n=len(U); hand=(U[:,:,1].mean(1)<.21)&(U[:,:,0].mean(1)>.35); T=U[~hand].reshape(-1,2); lo,hi=T.min(0),T.max(0); k=.99/(hi-lo).max(); k=min(k,.99/(hi[0]-lo[0])); A=np.zeros((len(s.F),4,2)); A[:n]=(U-lo)*k+[.005,.995-(hi[1]-lo[1])*k]; free=.995-(hi[1]-lo[1])*k-.02; H=U[hand].reshape(-1,2); L=H[H[:,0]<.56]; Rr=H[H[:,0]>=.56]; kh=min(free/(H[:,1].max()-H[:,1].min()),.48/(L[:,0].max()-L[:,0].min())); x0,y0=np.r_[H.min(0)]; A[:n][hand]=(U[hand]-[x0,y0])*kh+[.01,.012]; s.khand=kh/k; nt=s.nF[2]; f=s.F[-nt:,:3]; az=np.arctan2(s.P[:,0]-s.o[0],s.P[:,2]-s.o[2]); a=az[f]; a=np.where(a-a[:,:1]>np.pi,a-2*np.pi,np.where(a-a[:,:1]<-np.pi,a+2*np.pi,a)); h=s.H(s.P)[f]; q=np.stack([.60+(a+np.pi+.3)/(2*np.pi+.6)*.38,.004+(h-h.min())*.3],-1); A[-nt:,:3]=q; A[-nt:,3]=q[:,0]; print('atlas scale torso',round(k,3),'hands',round(kh,3),'free',round(free,3)); return A
class Dense: pass
def dense(s):
    """body skin split once more, as triangles with picture places"""
    nbf=s.nF[0]; A=s.Uat=atlas(s); S_,F2,U2=C.subdivide(s.F[:nbf],s.nb,A[:nbf]); d=Dense(); P=S_@s.P[:s.nb]; nt=s.nF[2]; T=s.F[-nt:,:3]; d.P=np.r_[P,s.P]; d.W=np.r_[S_@s.W[:s.nb],s.W]; off=len(P); d.T=np.r_[F2[:,[0,1,2]],F2[:,[0,2,3]],T+off]; d.U=np.r_[U2[:,[0,1,2]],U2[:,[0,2,3]],A[-nt:,:3]]; d.main=len(P); d.Tm=d.T[:2*len(F2)]; d.N=tnorm(P,d.Tm); E=np.concatenate([d.Tm[:,[0,1]],d.Tm[:,[1,2]],d.Tm[:,[2,0]]]); E=np.r_[E,E[:,::-1]]; E=np.unique(E,axis=0); d.st=np.searchsorted(E[:,0],np.arange(len(P)+1)); d.nb_=E[:,1]; return d
@nb.njit(cache=True)
def expmap(P,N,st,nbr,seed,ex,ey,rad):
    """unrolls the skin around a point (parallel transport along shortest ways)"""
    n=len(P); D=np.full(n,1e9); UV=np.full((n,2),1e9); X=np.zeros((n,3)); done=np.zeros(n,np.uint8); D[seed]=0; UV[seed]=0; X[seed]=ex; h=[(0.,seed)]
    while h:
        d,i=heapq.heappop(h)
        if done[i] or d>rad: continue
        if i!=seed:
            su=0.;sv=0.;sw=0.; ax=np.zeros(3)
            for k in range(st[i],st[i+1]):
                j=nbr[k]
                if not done[j]: continue
                nj=N[j]; e=P[i]-P[j]; l=np.sqrt(e@e); t=e-nj*(e@nj); lt=np.sqrt(t@t)+1e-12; x=X[j]; y=np.cross(nj,x); w=1/(l+1e-6); su+=w*(UV[j,0]+t@x/lt*l); sv+=w*(UV[j,1]+t@y/lt*l); sw+=w; c=np.cross(nj,N[i]); co=nj@N[i]; cx=np.cross(c,x); ax+=w*(x+cx+np.cross(c,cx)/(1+co+1e-9))
            UV[i,0]=su/sw; UV[i,1]=sv/sw; ax-=N[i]*(ax@N[i]); X[i]=ax/(np.sqrt(ax@ax)+1e-12); D[i]=min(D[i],1e8)
        done[i]=1
        for k in range(st[i],st[i+1]):
            j=nbr[k]
            if done[j]: continue
            e=P[j]-P[i]; q=D[i]+np.sqrt(e@e)
            if q<D[j]: D[j]=q; heapq.heappush(h,(q,j))
    return UV,done
class Canvas:
    def __init__(c,s,S):
        c.s,c.S=s,S; c.d=dense(s); uv=c.d.U.copy(); uv[...,1]=1-uv[...,1]; c.I,c.B=uvr.rast(uv.astype('f8'),c.d.T,S); c.ok=c.I>=0; c.K=np.zeros((S,S),'f4'); c.R=np.zeros((S,S),'f4'); c.iy,c.ix=np.where(c.ok); c.t=c.I[c.ok]; c.b=c.B[c.ok]; del c.B; c.PP=c.put(c.d.P); r=s.rig; c.nm=r.names
    def put(c,v): T=c.d.T[c.t]; v=np.asarray(v,'f4'); return sum(v[T[:,k]]*(c.b[:,k] if v.ndim==1 else c.b[:,k:k+1]) for k in range(3))
    def spot(c,where):
        """('F',x,y) chest or belly, ('B',x,y) back, ('S',side,y,z) flank, ('U'|'L',side,t,angle) upper or lower arm; angle 0 = outside, 90 = front"""
        P,N=c.d.P[:c.d.main],c.d.N; rg=c.s.rig.P; k=where[0]
        if k in 'FB': arm=c.d.W[:c.d.main][:,[i for i,n in enumerate(c.nm) if n.split('.')[0] in ('upper_arm','forearm','hand') or n.startswith('f_')]].sum(1); sg=1 if k=='F' else -1; q=np.hypot(P[:,0]-where[1],P[:,1]-where[2])+(arm>.75)*1.+(N[:,2]*sg<-.05)*1.; i=q.argmin(); return i,np.array([0,1.,0])
        sd=where[1]; sg=1 if sd=='L' else -1; a,b=(rg['upper_arm.'+sd],rg['forearm.'+sd]) if k=='U' else (rg['forearm.'+sd],rg['hand.'+sd]); u=nrm(b-a); o=a+(b-a)*where[2]; fw=nrm(np.array([0,0,1.])-u*u[2]); out=np.cross(u,fw); out=out if out[0]*sg>0 else -out; an=np.radians(where[3]); v=out*np.cos(an)+fw*np.sin(an); rel=P-o; al=rel@v; ax=rel@u; q=np.linalg.norm(rel-np.outer(al,v),axis=1)+(al<0)*1.; return q.argmin(),-u
    def lay(c,m,where,ang=0.,k=1.,shade=.85,sh=5.,flip=False,lift=0.,only=None):
        """m: drawing; ang: degrees, k: size"""
        i,up=c.spot(where); P,N=c.d.P[:c.d.main],c.d.N; n=N[i]; y=nrm(up-n*(up@n)); x=np.cross(y,n); rad=np.hypot(m.w,m.h)/2*k/1000*1.04; UV,dn=expmap(P,N,c.d.st,c.d.nb_,i,x,y,rad); g=np.zeros(len(c.d.P),bool); g[:len(dn)]=dn>0; tok=g[c.d.T].all(1); tx=np.where(tok[c.t])[0]
        if not len(tx): return
        T=c.d.T[c.t[tx]]; b=c.b[tx]; uv=sum(UV[T[:,j]]*b[:,j:j+1] for j in range(3))*1000/k; a=np.radians(ang); uv=uv@rot(a); uv[:,0]*=-1 if flip else 1; px=((uv[:,0]+m.w/2)*PX-.5).astype('f4'); py=((m.h/2-uv[:,1])*PX-.5).astype('f4'); inn=(px>-9)&(py>-9)&(px<m.K.shape[1]+9)&(py<m.K.shape[0]+9); tx,px,py=tx[inn],px[inn],py[inn]
        nn_=len(px); W_=4096; pad=(-nn_)%W_; f=lambda q: cv2.remap(q,np.pad(px,(0,pad)).reshape(-1,W_),np.pad(py,(0,pad)).reshape(-1,W_),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0).ravel()[:nn_]
        A=f(m.A); K=f(m.K*m.A)/np.maximum(A,1e-3); R_=f(m.R*m.A)/np.maximum(A,1e-3); h=f(cv2.GaussianBlur(cv2.dilate(m.A,np.ones((5,5))),(0,0),sh*PX*.6)); yy,xx=c.iy[tx],c.ix[tx]; 
        if only is not None: w=only[tx]; A=A*w; h=h*w
        k0=c.K[yy,xx]; k0=np.maximum(k0,k0+(shade-k0)*np.clip(h*1.5,0,1)*(k0<shade)); c.K[yy,xx]=k0*(1-A)+np.clip(K+lift,0,1)*A; c.R[yy,xx]=c.R[yy,xx]*(1-A)+R_*A
