"""clothes cut from flat pieces, sewn round the body and hung by a cloth solver"""
import sys,os; _h=__import__('os').path.dirname(__import__('os').path.abspath(__file__)); sys.path[:0]=[_h+'/../person2',_h]; os.environ.setdefault('P2_WORK','./out/p2/')
import numpy as np, numba as nb
from build import *                                                     # Rig2, Clip, lbs, inv_lbs, blend, body
from scipy.spatial import cKDTree, Delaunay
class Path:
    def __init__(s,B): s.B=np.asarray(B)
    def contains_points(s,P):
        a=s.B; b=np.roll(a,-1,0); x,y=P[:,0][:,None],P[:,1][:,None]; c=(a[:,1]>y)!=(b[:,1]>y); xi=(b[:,0]-a[:,0])*(y-a[:,1])/np.where(b[:,1]==a[:,1],1e-12,b[:,1]-a[:,1])+a[:,0]; return ((c&(x<xi)).sum(1)%2)==1
sm=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def line(pts,h):
    pts=np.asarray(pts,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; n=max(int(round(L[-1]/h)),1); u=np.linspace(0,L[-1],n+1); return np.stack([np.interp(u,L,pts[:,k]) for k in range(2)],1)
def curve(a,b,c,d,n=24): t=np.linspace(0,1,n)[:,None]; a,b,c,d=map(np.asarray,(a,b,c,d)); return a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3
def panel(secs,h,rng):
    """secs: [(name, points)] closed loop -> vertices, triangles, {name: vertex ids in order}"""
    B=[];idx={};k=0
    for nm,p in secs: q=line(p,h); idx[nm]=(k,len(q)); B.append(q[:-1]); k+=len(q)-1
    B=np.concatenate(B); n=len(B); names={nm:[(a+i)%n for i in range(m)] for nm,(a,m) in idx.items()}; pa=Path(B); lo,hi=B.min(0),B.max(0); gx,gy=np.meshgrid(np.arange(lo[0],hi[0],h),np.arange(lo[1],hi[1],h*.866)); gx=gx+(np.arange(gx.shape[0])%2)[:,None]*h/2; g=np.c_[gx.ravel(),gy.ravel()]+rng.normal(0,h*.10,(gx.size,2)); g=g[pa.contains_points(g)]; g=g[cKDTree(B).query(g)[0]>h*.62]; V=np.r_[B,g]; T=Delaunay(V).simplices; c=V[T].mean(1); T=T[pa.contains_points(c)]; _u,_v=V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]; a=_u[:,0]*_v[:,1]-_u[:,1]*_v[:,0]; T=T[np.abs(a)>1e-9]; a=a[np.abs(a)>1e-9]; T[a<0]=T[a<0][:,::-1]; return V,T,names
def weld(parts,pairs):
    """parts: [(uv, tri, names, place)] ; pairs: [(part a, name, part b, name, reverse)] -> one mesh"""
    off=np.r_[0,np.cumsum([len(p[0]) for p in parts])]; n=off[-1]; par=np.arange(n)
    def f(i):
        while par[i]!=i: i=par[i]
        return i
    for a,na,b,nb_,rev in pairs:
        A=np.array(parts[a][2][na])+off[a]; B=np.array(parts[b][2][nb_])+off[b]; B=B[::-1] if rev else B; assert len(A)==len(B),(na,nb_,len(A),len(B))
        for i,j in zip(A,B): par[f(j)]=f(i)
    r=np.array([f(i) for i in range(n)]); u,inv=np.unique(r,return_inverse=True); T=np.concatenate([p[1]+off[k] for k,p in enumerate(parts)]); UV=np.concatenate([p[0] for p in parts]); X=np.concatenate([p[3] for p in parts]); c=np.bincount(inv); P=np.stack([np.bincount(inv,X[:,k])/c for k in range(3)],1); return P,inv[T],T,UV,inv,off
def rests(T,Tuv,UV,sx=None):
    """rest lengths from the flat pieces. sx: per flat vertex (stretch across, stretch along) factors"""
    e={}
    for f,fu in zip(T,Tuv):
        for a,b in ((0,1),(1,2),(2,0)):
            if f[a]>f[b]: a,b=b,a
            c=3-a-b; A,B,C_=UV[fu[a]],UV[fu[b]],UV[fu[c]]; s=1. if sx is None else (sx[fu[a]]+sx[fu[b]])/2; d=(B-A); l0=np.linalg.norm(d); q=C_-A; e.setdefault((f[a],f[b]),[]).append((np.linalg.norm(d*s),f[c],abs(d[0]*q[1]-d[1]*q[0])/max(l0,1e-9),(q@d)/max(l0,1e-9)))
    E=np.array(list(e)); L=np.array([np.mean([q[0] for q in v]) for v in e.values()]); tw=[v for v in e.values() if len(v)==2]
    return E,L,np.array([(a[1],b[1]) for a,b in tw]),np.array([np.hypot(a[2]+b[2],a[3]-b[3]) for a,b in tw])
@nb.njit(cache=True,fastmath=True)
def xpbd(x,v,w,E,L,kE,Bd,Bl,kB,n_it,dt,g,damp,bi,bq,bn,bv,gap,fr,tgt,leash,sq,anc,ald):
    n=len(x); p=np.empty_like(x)
    for i in range(n):
        for k in range(3): p[i,k]=x[i,k]+v[i,k]*dt*damp
        p[i,1]-=g*dt*dt*(w[i]>0)
    for it in range(n_it):
        for c in range(len(E)):
            i,j=E[c,0],E[c,1]; a=p[j,0]-p[i,0];b=p[j,1]-p[i,1];d=p[j,2]-p[i,2]; l=np.sqrt(a*a+b*b+d*d)+1e-12; W=w[i]+w[j]
            if W==0: continue
            r=L[c]; s=(l-r)/l/W*(kE if l>r else kE*sq)
            p[i,0]+=w[i]*s*a;p[i,1]+=w[i]*s*b;p[i,2]+=w[i]*s*d;p[j,0]-=w[j]*s*a;p[j,1]-=w[j]*s*b;p[j,2]-=w[j]*s*d
        for c in range(len(Bd)):
            i,j=Bd[c,0],Bd[c,1]; a=p[j,0]-p[i,0];b=p[j,1]-p[i,1];d=p[j,2]-p[i,2]; l=np.sqrt(a*a+b*b+d*d)+1e-12; W=w[i]+w[j]
            if W==0 or l>=Bl[c]: continue
            s=(l-Bl[c])/l/W*kB[c]
            p[i,0]+=w[i]*s*a;p[i,1]+=w[i]*s*b;p[i,2]+=w[i]*s*d;p[j,0]-=w[j]*s*a;p[j,1]-=w[j]*s*b;p[j,2]-=w[j]*s*d
        if it%2==1:
            for i in range(n):                                         # no thread gets longer than it was cut, measured from where the garment hangs
                j=anc[i]
                if j<0 or w[i]==0: continue
                a=p[j,0]-p[i,0];b=p[j,1]-p[i,1];d=p[j,2]-p[i,2]; l=np.sqrt(a*a+b*b+d*d)
                if l>ald[i]: s=(l-ald[i])/l*.7; p[i,0]+=s*a;p[i,1]+=s*b;p[i,2]+=s*d
        if it%3==2 or it==n_it-1:
            for i in range(n):
                if w[i]==0: continue
                h=(p[i,0]-bq[i,0])*bn[i,0]+(p[i,1]-bq[i,1])*bn[i,1]+(p[i,2]-bq[i,2])*bn[i,2]
                if h<gap[i]:
                    for k in range(3): p[i,k]+=bn[i,k]*(gap[i]-h)
                    if it==n_it-1:                                     # cloth sticks to the skin a little
                        a=p[i,0]-x[i,0]-bv[i,0]*dt;b=p[i,1]-x[i,1]-bv[i,1]*dt;d=p[i,2]-x[i,2]-bv[i,2]*dt; q=a*bn[i,0]+b*bn[i,1]+d*bn[i,2]; p[i,0]-=fr[i]*(a-q*bn[i,0]);p[i,1]-=fr[i]*(b-q*bn[i,1]);p[i,2]-=fr[i]*(d-q*bn[i,2])
                if leash[i]>0:
                    a=p[i,0]-tgt[i,0];b=p[i,1]-tgt[i,1];d=p[i,2]-tgt[i,2]; l=np.sqrt(a*a+b*b+d*d)
                    if l>leash[i]: s=(l-leash[i])/l*.5; p[i,0]-=s*a;p[i,1]-=s*b;p[i,2]-=s*d
    for i in range(n):
        for k in range(3): v[i,k]=(p[i,k]-x[i,k])/dt; x[i,k]=p[i,k]
def tnorm(P,T):
    f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); n=np.stack([np.bincount(T.ravel(),np.repeat(f[:,k],3),len(P)) for k in range(3)],1); return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
class Body:
    """what the cloth lies on: skin points with normals"""
    def __init__(s,P,T,W): s.P,s.T,s.W=P,T,W
    def at(s,Mx): X=lbs(s.P,s.W,Mx); return X,tnorm(X,s.T)
class Sim:
    def __init__(s,x,T,E,L,Bd,Bl,bend,gap=.004,fr=.35,it=14,g=9.8,ke=.9,sq=.6):
        s.x=x.copy(); s.v=np.zeros_like(x); s.T=T; s.E=E.astype('i8'); s.L=L.copy(); s.Bd=Bd.astype('i8'); s.Bl=Bl.copy(); s.kB=np.full(len(Bd),float(bend)) if np.isscalar(bend) else bend; s.w=np.ones(len(x)); n=len(x); s.gap=np.full(n,gap) if np.isscalar(gap) else gap; s.fr=np.full(n,fr) if np.isscalar(fr) else fr; s.it=it; s.g=g; s.ke=ke; s.sq=sq; s.leash=np.zeros(n); s.anc=np.full(n,-1); s.ald=np.zeros(n); r=np.random.default_rng(0); k=r.permutation(len(E)); s.E=s.E[k]; s.L=s.L[k]; k=r.permutation(len(Bd)); s.Bd=s.Bd[k]; s.Bl=s.Bl[k]; s.kB=s.kB[k]
    def hang(s,A,slack=1.015):
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
        n=len(s.x); M_=coo_matrix((s.L,(s.E[:,0],s.E[:,1])),(n,n)).tocsr(); d,_,src=dijkstra(M_,directed=False,indices=A,min_only=True,return_predecessors=True); s.anc=np.where(np.isfinite(d)&(d>0),src,-1).astype('i8'); s.ald=d*slack
    def near(s,X,N,kd):
        if isinstance(kd,list):
            I=np.zeros((len(s.x),5),'i8'); Wq=np.zeros((len(s.x),5)); Q=np.zeros_like(s.x); M=np.zeros_like(s.x); x=s.x
            for c,p,k in kd: s.x=x[c]; i,w,q,n=s.near(X[p],N[p],k); I[c]=p[i]; Wq[c]=w; Q[c]=q; M[c]=n
            s.x=x; return I,Wq,Q,M
        d,i=kd.query(s.x,k=5,workers=4); w=1/(d**2+1e-7); w/=w.sum(1,keepdims=True); n=(N[i]*w[...,None]).sum(1); ln=np.linalg.norm(n,axis=1,keepdims=True); bad=ln[:,0]<.5; n=n/np.maximum(ln,1e-9); n[bad]=N[i[bad,0]]; q=(X[i]*w[...,None]).sum(1); q[bad]=X[i[bad,0]]; return i,w,q,n
    def step(s,X0,X1,T,dt,sub,damp=.985,tgt=None):
        """body moves from X0 to X1 in dt"""
        h=dt/sub; vb=(X1-X0)/dt; tgt=s.x if tgt is None else tgt
        for k in range(sub):
            X=X0+(X1-X0)*((k+1)/sub)
            if k%2==0: kd=[(c,p,cKDTree(X[p])) for c,p in s.split] if getattr(s,'split',None) else cKDTree(X)
            N=tnorm(X,T); i,w,q,n=s.near(X,N,kd); bv=(vb[i]*w[...,None]).sum(1); xpbd(s.x,s.v,s.w,s.E,s.L,s.ke,s.Bd,s.Bl,s.kB,s.it,h,s.g,damp,i[:,0],q,n,bv,s.gap,s.fr,tgt,s.leash,s.sq,s.anc,s.ald)
