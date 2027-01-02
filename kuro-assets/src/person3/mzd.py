"""her clothes: short wool jacket, pleated skirt with opaque shorts under it, tights, socks, riding boots"""
from gar import *; from wear import girth
import mhbody as M
def rest3d(P,T):
    e={}
    for f in T:
        for a,b in ((0,1),(1,2),(2,0)): i,j=sorted((f[a],f[b])); e.setdefault((i,j),[]).append(f[3-a-b])
    E=np.array(list(e)); B=np.array([v for v in e.values() if len(v)==2]); return E,np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1),B,np.linalg.norm(P[B[:,0]]-P[B[:,1]],axis=1)
def outline(P,y,th,c,tol=.012):
    """support radius round c at height y"""
    while (np.abs(P[:,1]-y)<tol).sum()<24 and tol<.2: tol*=1.4
    q=P[np.abs(P[:,1]-y)<tol][:,[0,2]]-c; d=np.stack([np.sin(th),np.cos(th)],1); return (q@d.T).max(0)
def polar(P,y,th,c,tol=.012):
    h=outline(P,y,np.linspace(0,2*np.pi,720,endpoint=False),c,tol); a=np.linspace(0,2*np.pi,720,endpoint=False); cs=np.cos(th[:,None]-a[None]); return np.min(np.where(cs>.05,h[None]/np.maximum(cs,.05),9),1)
NP,NC,NR=12,16,38
def skirt(rig,X,Md,length=.350,rise=.088):
    """X: body points in the pose Md (legs a little apart). pleats: broad panels, narrow folds between them"""
    hy=(Md[rig.names.index('hips')]@np.r_[rig.P['hips'],1])[:3]; B=X[np.abs(X[:,0])<.24]; c=np.array([hy[0],hy[2]]); n=NP*NC; th=np.arange(n)/n*2*np.pi; top_=hy[1]+rise; ys=top_-np.linspace(0,length,NR+1); hip=polar(B,hy[1]-.045,th,c)+.010; P=[]; f=(np.arange(n)%NC)/NC; pr=np.interp(f,[0,.07,.15,.24,.31,1.],[1.,.10,0.,0.,.10,1.])*0+np.where((f>.04)&(f<.30),0.,1.); pr=np.interp(f,[0,1/NC,2/NC,3/NC,4/NC,1],[1,0,0,0,1,1]); 
    from scipy.ndimage import gaussian_filter1d as g1_
    Wp_=np.array([np.maximum(polar(B,max(y,hy[1]-.045),th,c),polar(B,y,th,c,.016)) for y in ys]); from scipy.ndimage import maximum_filter1d as mf_; Wp_=g1_(g1_(mf_(Wp_,11,axis=1,mode='wrap'),5.,axis=1,mode='wrap'),3.,axis=0,mode='nearest'); Wp_=np.maximum(Wp_,g1_(Wp_,2.,axis=0,mode='nearest'))
    for iy,y in enumerate(ys):
        v=(top_-y)/length; w=Wp_[iy]+.006; r=np.maximum(w,0)*(1-sm(.10,.35,v))+np.maximum(hip,w)*sm(.10,.35,v); r=r+.050*sm(.22,1.1,v)*v; dep=.0165*sm(.10,.30,v); r=np.maximum(r,w+.0042+dep*1.05); r=r-dep*(1-pr); tt=th+((f-2/NC)*0); P.append(np.stack([c[0]+np.sin(tt)*r,np.full(n,y),c[1]+np.cos(tt)*r],1))
    P=np.concatenate(P); I=lambda i,j: i*n+j%n; T=[];Tu=[]; U=lambda i,j: i*(n+1)+j
    for i in range(NR):
        for j in range(n):
            a,b,c_,d=(i,j),(i,j+1),(i+1,j+1),(i+1,j); fs=((a,d,c_),(a,c_,b)) if (i+j)%2 else ((a,d,b),(b,d,c_))
            for g in fs: T.append([I(*q) for q in g]); Tu.append([U(*q) for q in g])
    T,Tu=np.array(T),np.array(Tu); N=tnorm(P,T); k=P[:n*NR//2]; 
    if ((P-np.r_[c[0],0,c[1]])*[1,0,1]*N).sum()<0: T=T[:,::-1]; Tu=Tu[:,::-1]
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.roll(P[-n:],-1,0)-P[-n:],axis=1))]; UV=np.stack([np.tile(arc,NR+1),np.repeat(-np.linspace(0,length,NR+1),n+1)],1); inv=np.array([I(i,j) for i in range(NR+1) for j in range(n+1)]); E,L,Bd,Bl=rest3d(P,T); S=Sim(P,T,E,L,Bd,Bl,1.2,gap=.0080,fr=.10); ex=[(I(i,p*NC),I(i,p*NC+4)) for i in range(10,NR+1,2) for p in range(NP)]; ex=np.array(ex); S.E=np.r_[S.E,ex]; S.L=np.r_[S.L,np.linalg.norm(P[ex[:,0]]-P[ex[:,1]],axis=1)*1.45]; S.T0,S.Tu,S.UV,S.inv,S.off=T,Tu,UV,inv,np.array([0,len(UV)]); S.ring=np.arange(n*3); S.leash[S.ring]=.003; S.hang(np.arange(n)); S.v01=np.repeat(np.linspace(0,1,NR+1),n); return S
def leash(v): return .003+.026*sm(.12,1.,v)
def skirtW(rig,P,v,c0):
    W=np.zeros((len(P),len(rig.names))); t=.96*sm(.08,.46,v); l=sm(-.085,.085,P[:,0]-c0); ix=rig.names.index; W[:,ix('hips')]=1-t; W[:,ix('thigh.L')]=t*l; W[:,ix('thigh.R')]=t*(1-l); return W
def loops_offset(N,A,it):
    for _ in range(it): N=.5*N+.5*(A@N)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def boot(rig,b,sh,sd,top=.405):
    """shaft and sock in the rest pose. -> dict(name: (P, quads, uv, W))"""
    nm=rig.names; ix=nm.index; an,kn=rig.P['foot.'+sd],rig.P['shin.'+sd]; sg=1 if sd=='L' else -1; P=b['P'][b['keep']]; k=(P[:,0]*sg>0)&(P[:,1]<kn[1]+.10); Fa_,_=C.quads(b['sizes'],b['fv'],b['fuv']); kk=b['keep']&(b['P'][:,0]*sg>0)&(b['P'][:,1]<kn[1]+.10); Fa_=Fa_[kk[Fa_].all(1)]; Ta_=np.r_[Fa_[:,[0,1,2]],Fa_[:,[0,2,3]]]; rg_=np.random.default_rng(2); ar_=np.linalg.norm(np.cross(b['P'][Ta_[:,1]]-b['P'][Ta_[:,0]],b['P'][Ta_[:,2]]-b['P'][Ta_[:,0]]),axis=1); j_=rg_.choice(len(Ta_),60000,p=ar_/ar_.sum()); u_=rg_.random((60000,2)); u_=np.where(u_.sum(1,keepdims=True)>1,1-u_,u_); leg=b['P'][Ta_[j_,0]]*(1-u_.sum(1))[:,None]+b['P'][Ta_[j_,1]]*u_[:,:1]+b['P'][Ta_[j_,2]]*u_[:,1:]; q=sh['P'][sh['P'][:,0]*sg>0]; fl=min(q[:,1].min(),0); n=56; th=np.arange(n)/n*2*np.pi; y1=fl+top*(kn[1]/.496); y0=an[1]+.005; u=(kn-an)/np.linalg.norm(kn-an); e1=np.cross([0,0,1.],u); e1/=np.linalg.norm(e1); e1*=np.sign(e1[0]); e2=np.cross(u,e1)*np.sign(np.cross(u,e1)[2]); H=(y1-an[1])/u[1]; h0=-.016; A=np.r_[leg,q]; loc=lambda X: np.stack([(X-an)@e1,(X-an)@u,(X-an)@e2],1); La=loc(A); nr=60; hs=np.linspace(h0,H,nr); R_=[]; cen=[]
    for h in hs:
        w_=np.exp(-((La[:,1]-h)/.014)**2)*(np.abs(La[:,2]+.01)<.07)+1e-9; cen.append((La[:,[0,2]]*w_[:,None]).sum(0)/w_.sum())
    cen=np.array(cen); cen=np.stack([np.convolve(np.pad(cen[:,a],6,'edge'),np.ones(13)/13,'valid') for a in (0,1)],1)
    for h,c in zip(hs,cen): R_.append(np.minimum(polar(La,h,th,c,.006),.085))
    R_=np.array(R_); R_=np.maximum(R_,R_.mean(1,keepdims=True)*.9); tube=np.maximum.accumulate(R_,0); t=((hs-h0)/(H-h0))[:,None]; R2=np.maximum(R_+.0065,tube*(.90+.06*t)+.007)
    from scipy.ndimage import gaussian_filter1d as g1; raw=R_; f=np.fft.rfft(R_,axis=1); f[:,4:]=0; R_=g1(np.fft.irfft(f,n,axis=1),5.5,axis=0,mode='nearest'); R_=R_+g1(g1((raw-R_).clip(0),5.,axis=0,mode='nearest'),3.,axis=1,mode='wrap')*1.2; a_=int(nr*.22); up=sm(.05,.26,t); tube=np.maximum(np.maximum.accumulate(R_[a_:],0).mean(1),0); tube=np.r_[np.full(a_,tube[0]),tube][:,None]; R2=R_+.0026+.0012*up; R2=R2*(1-.42*up)+.42*up*np.maximum(R2,tube*(.90+.10*t)+.0030); R2=g1(R2,2.,axis=0,mode='nearest')
    R2+=.0042*sm(.82,1.,t)+.0012*np.exp(-((t-.04)/.03)**2)+np.exp(-((t-.20)/.085)**2)*(.0032*np.sin(t*66+1.5*np.cos(th[None])+.6*np.sin(2*th[None]))*(.30+.70*np.abs(np.cos(th[None]-.4)))+.0016*np.sin(t*105+2.4*np.sin(th[None])))+.0008*np.sin(t*6+th[None]*2)*np.exp(-((t-.5)/.3)**2)
    at=lambda h,c,r: an+u*h+e1*(c[0]+np.sin(th)*r)[:,None]+e2*(c[1]+np.cos(th)*r)[:,None]; rows=[at(h,c,r) for h,c,r in zip(hs,cen,R2)]; c,r=cen[-1],R2[-1]; rows+=[at(H+.0015,c,r-.0012),at(H+.0005,c,r-.0034),at(H-.03,c,r-.0040)]
    def mesh(rows,vs):
        m=len(rows); Pm=np.concatenate(rows); F=[];Uq=[]
        for i in range(m-1):
            for j in range(n): J=(j+1)%n; F.append([i*n+j,i*n+J,(i+1)*n+J,(i+1)*n+j]); Uq.append([[j/n,vs[i]],[(j+1)/n,vs[i]],[(j+1)/n,vs[i+1]],[j/n,vs[i+1]]])
        F,Uq=np.array(F),np.array(Uq); nn=np.cross(Pm[F[0,1]]-Pm[F[0,0]],Pm[F[0,3]]-Pm[F[0,0]]); ok=nn@(Pm[F[0,0]]-rows[0].mean(0))>0
        if not ok: F=F[:,::-1]; Uq=Uq[:,::-1]
        return Pm,F,Uq
    vs=np.r_[(hs-h0)/(H-h0),1.004,1.008,1.02]; Pb,Fb,Ub=mesh(rows,vs/1.03); hh=(Pb-an)@u; w=np.zeros((len(Pb),len(nm))); s=sm(-.01,.055,hh); w[:,ix('shin.'+sd)]=s; w[:,ix('foot.'+sd)]=1-s
    rs=g1(polar(La,H+.012,th,cen[-1],.010),1.5,mode='wrap')+.0042; rb_=np.minimum(rs,R2[-9:].min(0)-.0022); so=[at(h,c,rr) for h,rr in ((H-.03,rb_-.003),(H-.006,rb_-.0005),(H+.006,np.maximum(rb_,rs-.0008)),(H+.014,rs),(H+.0235,rs+.0006),(H+.0255,rs-.0002),(H+.0255,rs-.0016),(H+.020,rs-.0030))]; Ps,Fs,Us=mesh(so,np.linspace(0,1,8)); ws=np.zeros((len(Ps),len(nm))); ws[:,ix('shin.'+sd)]=1
    a=np.pi/2*sg; r_=np.interp(a%(2*np.pi),th,R2[-4]); return dict(shaft=(Pb,Fb,Ub,w),sock=(Ps,Fs,Us,ws),frame=dict(an=an,u=u,e1=e1,e2=e2,H=H,cen=cen,hs=hs,R=R2,th=th))

def plainfoot(sh):
    """laces off: the top of the shoe is smoothed"""
    F,_=C.quads(sh['sizes'],sh['fv'],sh['fuv']); P=sh['P']; e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[F[:,3]>=0][:,[2,3]],F[F[:,3]>=0][:,[3,0]]]); e=np.r_[e,e[:,::-1]]; from scipy.sparse import coo_matrix,diags; A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(P),)*2).tocsr(); A.data[:]=1; A=diags(1/np.asarray(A.sum(1)).ravel().clip(1))@A; Q=P.copy()
    for sg in (1,-1): k=P[:,0]*sg>0; y0=P[k,1].min(); z=P[:,2]; z0,z1=z[k].min(),z[k].max(); u=(z-z0)/(z1-z0); w=(k*sm(y0+.040,y0+.052,P[:,1])*sm(.20,.34,u)*sm(.80,.68,u))[:,None]; 
    w=0
    for sg in (1,-1): k=P[:,0]*sg>0; y0=P[k,1].min(); z=P[:,2]; z0,z1=z[k].min(),z[k].max(); u=(z-z0)/(z1-z0); w=w+(k*sm(y0+.040,y0+.052,P[:,1])*sm(.20,.34,u)*(1-sm(.68,.80,u)))[:,None]
    for _ in range(40): Q=Q+w*.7*(A@Q-Q)
    sh['P']=Q; return sh
import weave as WV
from PIL import Image
def polyedges(P,l): return P[l]
def legs(s,top,cut,off,hem=None):
    """skin-tight layer over the legs, from the body itself. cut: metres down the thigh (or None = to the boots)"""
    import person as PS
    b=s.b; F,U=C.quads(b['sizes'],b['fv'],b['fuv']); rig=s.rig; P=b['P']; W=s.W; nm=[n.split('.')[0] for n in rig.names]; lg=W[:,[i for i,n in enumerate(nm) if n in ('thigh','shin','foot','hips','spine')]].sum(1); ok=b['keep']&(lg>.5)&(P[:,1]<rig.P['hips'][1]+top+.05)&(P[:,1]>rig.P['foot.L'][1]+.10); F=F[ok[F].all(1)]; S_,F,_=C.subdivide(F,len(P),b['uv'][U[ok[C.quads(b['sizes'],b['fv'],b['fuv'])[0]].all(1)]]); u=np.unique(F); mp=np.full(S_.shape[0],-1); mp[u]=np.arange(len(u)); S_=S_[u]; F=mp[F]; Q=S_@P; w=S_@W; N=C.normals(Q,F)
    yl=rig.P['hips'][1]+top; sd=np.where(Q[:,0]>0,0,1); a=np.stack([rig.P['thigh.L'],rig.P['thigh.R']])[sd]; k=np.stack([rig.P['shin.L'],rig.P['shin.R']])[sd]; ax=k-a; ax/=np.linalg.norm(ax,axis=1,keepdims=True); d=((Q-a)*ax).sum(1); c=9 if cut is None else cut
    fk=((d[F].mean(1)<c)|(Q[F,1].mean(1)>rig.P['thigh.L'][1]-.02))&(Q[F,1].mean(1)<yl); F=F[fk]; u=np.unique(F); mp=np.full(len(Q),-1); mp[u]=np.arange(len(u)); Q,w,N,d,ax=Q[u],w[u],N[u],d[u],ax[u]; F=mp[F]
    if cut is not None:                                                # an even hem
        from p3 import loops_of; T=np.r_[F[:,[0,1,2]],F[:,[0,2,3]]]; L=loops_of(T); yh=rig.P['hips'][1]; Q=Q+N*(off-(off-.0011)*sm(yh-.125,yh-.085,Q[:,1]))[:,None]; n0=len(Q); k=n0; Qn=[Q];wn=[w];Fn=[F]
        for l in L:
            if Q[l,1].mean()>rig.P['hips'][1]: continue
            Q[l]+=ax[l]*(c-d[l])[:,None]
            for _ in range(3): Q[l]=.5*Q[l]+.25*(np.roll(Q[l],1,0)+np.roll(Q[l],-1,0))
            pr=l
            for (o,z) in ((-.0016,.0008),(-.0042,-.004),(-.0045,-.02)): cur=np.arange(k,k+len(l)); k+=len(l); Qn.append(Q[l]+N[l]*o+ax[l]*z); wn.append(w[l]); Fn.append(np.stack([np.roll(pr,-1),pr,cur,np.roll(cur,-1)],1)); pr=cur
        return np.concatenate(Qn),np.concatenate(Fn),np.concatenate(wn)
    return Q+N*off,F,w
def cuffs(s):
    rig=s.rig; o=[]; B=s.b['P'][s.b['keep']]; Wb=s.W[s.b['keep']]
    for sd,sg in (('L',1),('R',-1)):
        h,f=rig.P['hand.'+sd],rig.P['forearm.'+sd]; u=(h-f)/np.linalg.norm(h-f); e1=np.cross(u,[0,0,1.]); e1/=np.linalg.norm(e1); e2=np.cross(u,e1); q=B[(B[:,0]*sg>0)&(np.linalg.norm(B-h,axis=1)<.14)]; loc=np.stack([(q-h)@e1,(q-h)@u,(q-h)@e2],1); n=112; th=np.arange(n)/n*2*np.pi; rows=[]
        for y,ex in ((-.060,.0035),(-.045,.0045),(-.030,.0050),(-.015,.0050),(-.004,.0050),(.006,.0048),(.0125,.0042),(.0145,.0028),(.0125,.0010),(.0,.0005)):
            w_=np.exp(-((loc[:,1]-min(y,-.004))/.012)**2); c=(loc[:,[0,2]]*w_[:,None]).sum(0)/w_.sum(); r=outline(loc,min(y,-.004),th,c,.011); R_=np.fft.rfft(r); R_[4:]=0; r=np.maximum(np.fft.irfft(R_,n),.0)+ex+.0007*np.cos(28*th)*(ex>.002); rows.append(h+u*y+e1*(c[0]+np.sin(th)*r)[:,None]+e2*(c[1]+np.cos(th)*r)[:,None])
        m=len(rows); P=np.concatenate(rows); I=np.arange(m*n).reshape(m,n); J=np.roll(I,-1,1); F=np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4); nn=np.cross(P[F[0,1]]-P[F[0,0]],P[F[0,3]]-P[F[0,0]]); F=F if nn@(P[F[0,0]]-rows[0].mean(0))>0 else F[:,::-1]; o.append((P,F,skinw_(P,B,Wb)))
    k=len(o[0][0]); return np.r_[o[0][0],o[1][0]],np.r_[o[0][1],o[1][1]+k],np.r_[o[0][2],o[1][2]]
def skinw_(x,X,W): d,i=cKDTree(X).query(x,k=6); w=1/(d**2+1e-5); w/=w.sum(1,keepdims=True); o=(W[i]*w[...,None]).sum(1); return o/o.sum(1,keepdims=True)
def boots(s):
    n_B=56; o={'boots_shaft':[],'socks':[],'boots_buckle':[],'boots_stitch':[]}; q=s.sh['P']
    for sd,sg in (('L',1),('R',-1)):
        b=boot(s.rig,s.b,s.sh,sd); P,F,U,w=b['shaft']; f=b['frame']; k=q[:,0]*sg>0; Fs,_=C.quads(s.sh['sizes'],s.sh['fv'],s.sh['fuv']); N=C.normals(q,Fs); kd=cKDTree(q[k]); hh=(P-f['an'])@f['u']; z=1-sm(-.006,.040,hh); d,i=kd.query(P,k=4); wt=1/(d**2+1e-6); wt/=wt.sum(1,keepdims=True); n=(N[k][i]*wt[...,None]).sum(1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6); hgt=((P-(q[k][i]*wt[...,None]).sum(1))*n).sum(1); ax=(n@f['u']); n=n-ax[:,None]*f['u']; P=P-n*((hgt-.0014)*z*(hgt<.035)*(d[:,0]<.03))[:,None]; sw=(s.sh['W'][k][i]*wt[...,None]).sum(1); zw=(z*(d[:,0]<.035))[:,None]; w=w*(1-zw)+sw*zw; w/=w.sum(1,keepdims=True)
        nr_=len(P)//n_B; Pg=P[:60*n_B].reshape(60,n_B,3); Ng=C.normals(P,F)[:60*n_B].reshape(60,n_B,3); Wg=w[:60*n_B].reshape(60,n_B,-1)
        for rows_,fr_ in (((1,2),.35),((1,2),.95),((58,57),.5)):
            l_=Pg[rows_[0]]*(1-fr_)+Pg[rows_[1]]*fr_; nl=Ng[rows_[0]]; l_=np.r_[l_,l_[:1]]; nl=np.r_[nl,nl[:1]]; v_,f_=dashes(l_,nl); d_,i_=cKDTree(Pg[rows_[0]]).query(v_); o['boots_stitch'].append((v_,f_,None,Wg[rows_[0]][i_]))
        o['boots_shaft'].append((P,F,U,w)); o['socks'].append(b['sock'])
        # strap and buckle at the outer side, near the top
        n_=len(f['th']); H=f['H']; r=f['R'][-3]; c=f['cen'][-3]; h0=H-.034; t0=np.pi/2 if sg>0 else np.pi/2; a=np.linspace(-.85,.85,26)+t0; rr=np.interp(a%(2*np.pi),np.r_[f['th'],2*np.pi],np.r_[r,r[0]]); cs=[(-.0075,.0012),(-.0075,.0030),(0,.0036),(.0075,.0030),(.0075,.0012)]; at=lambda a_,rad,h: f['an']+f['u']*np.asarray(h)[...,None]+f['e1']*(c[0]+np.sin(a_)*rad)[...,None]+f['e2']*(c[1]+np.cos(a_)*rad)[...,None]
        e=f['e1']*np.sign(f['e1'][0]); 
        if sg<0: a=a+np.pi; rr=np.interp(a%(2*np.pi),np.r_[f['th'],2*np.pi],np.r_[r,r[0]])
        S=np.stack([at(a,rr+d_,h0+y+0*a) for y,d_ in cs],1); I=np.arange(S.shape[0]*5).reshape(-1,5); Fq=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); nn=np.cross(S[1,2]-S[0,2],S[0,3]-S[0,2]); cen=at(a,0*rr,h0+0*a); Fq=Fq if nn@(S[0,2]-cen[0])>0 else Fq[:,::-1]; ws=np.zeros((S.shape[0]*5,w.shape[1])); ws[:,s.rig.names.index('shin.'+sd)]=1; o['boots_shaft'].append((S.reshape(-1,3),Fq,np.full((len(Fq),4,2),.5),ws))
        am=a[13]+.18*sg; rm=float(np.interp(am%(2*np.pi),np.r_[f['th'],2*np.pi],np.r_[r,r[0]]))+.0045; g=np.array([(-.0085,-.0115),(.0085,-.0115),(.0085,.0115),(-.0085,.0115)]); pts=[]; 
        for i0 in range(4): p,q_=g[i0],g[(i0+1)%4]; pts+=[p+(q_-p)*x for x in np.linspace(.12,.88,6)]
        pts=np.array(pts); C_=at(am+pts[:,0]/rm,np.full(len(pts),rm),h0+pts[:,1]); V,Ft=tube(C_,.0014,8,True); pin=at(am+np.linspace(-.0085,.0095,6)/rm,np.full(6,rm+.0008),np.full(6,h0)); V2,F2=tube(pin,.0009,6,False); wb=np.zeros((len(V)+len(V2),w.shape[1])); wb[:,s.rig.names.index('shin.'+sd)]=1; o['boots_buckle'].append((np.r_[V,V2],np.r_[Ft,F2+len(V)],None,wb))
    def cat(L): k=np.r_[0,np.cumsum([len(x[0]) for x in L])]; return np.concatenate([x[0] for x in L]),np.concatenate([x[1]+a for x,a in zip(L,k)]),None if L[0][2] is None else np.concatenate([x[2] for x in L]),np.concatenate([x[3] for x in L])
    return {k:cat(v) for k,v in o.items()}
def tube(C_,r,m=8,closed=False):
    C_=np.asarray(C_,float); n=len(C_); t=(np.roll(C_,-1,0)-np.roll(C_,1,0)) if closed else np.gradient(C_,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); up=np.array([.13,.31,.94]); x=np.cross(t,up); x/=np.linalg.norm(x,axis=1,keepdims=True); y=np.cross(t,x); a=np.arange(m)/m*2*np.pi; r=np.broadcast_to(r,n)[:,None,None]; P=C_[:,None]+r*(np.cos(a)[None,:,None]*x[:,None]+np.sin(a)[None,:,None]*y[:,None]); I=np.arange(n*m).reshape(n,m); J=np.roll(I,-1,1); K=np.roll(I,-1,0); L_=np.roll(J,-1,0); F=np.stack([I,J,L_,K],-1); F=F if closed else F[:-1]; return P.reshape(-1,3),F.reshape(-1,4)[:,::-1] if 0 else F.reshape(-1,4)
# ---- cloth pictures
def line_x(Y,info): return .047+.10*(Y-(info['ny']-.20))*(0)+.018*sm(info['ny']-.22,info['ny']-.02,Y)         # edge of the overlapping front, moves out towards the neck
def jacket(pre,X,Y,isb,info,px,seed=4):
    r=np.random.default_rng(seed); S=X.shape; A=np.abs(X); n1,n2,n3,n4=WV.noise(S,.07/px,r),WV.noise(S,.010/px,r),WV.noise(S,.0011/px,r),WV.noise(S,.0005/px,r); ax=info['ax']; cu=info['cuff']; q=np.stack([A-cu[0],Y-cu[1]],-1); al=q@ax; on=A>info['hw']+.05
    tw=np.abs((((X*.75+Y)/.00125)%1)-.5)*2; h=.026*tw+.030*n3+.016*n4+.035*n2; col=np.array([.0140,.0137,.0152],'f4')[None,None]*(1+.05*n1+.06*n2+.08*n3+.10*n4+.10*(tw-.5))[...,None]
    d1,s1=WV.dist(A,Y,info['armhole']); wy=info['hem']+.155; ps=[[.100,info['ny']-.16],[.093,wy],[.110,info['hem']]]; d2,s2=WV.dist(A,Y,ps); lx=line_x(Y,info); d3=np.where(isb|on,9,np.abs(X-lx)); d4=np.where(isb,np.abs(X),9); L=[(d1,1.),(d2,.8),(d4,.8)]
    for d,k in L: h-=k*.75*np.exp(-(d/.0011)**2); h+=k*.30*np.exp(-((d-.005)/.0035)**2); col=col*(1-.45*k*np.exp(-(d/.0010)**2))[...,None]
    st=(~isb)&(~on); ov=st*sm(.0006,-.0006,X-lx)*0+st*sm(.0009,-.0009,X-lx); h+=1.9*ov*np.exp(-np.clip(lx-X,0,None)/.016)*1.; col=col*(1-.5*st*np.exp(-((X-lx-.0012)/.0016)**2))[...,None]
    for d,k in ((np.where(st,np.abs(lx-X-.006),9),1.),(np.where(on,9,np.abs(Y-info['hem']-.022)),.6),(np.where(on,np.abs(al+.028),9),.6)): h-=.28*k*np.exp(-(d/.0009)**2)
    for d,s,at in ((np.where(st&(X<lx),lx-X,9),Y,.0060),(np.where(on,9,np.abs(Y-info['hem'])),X,.0200),(np.where(on,np.abs(al),9),q@np.array([-ax[1],ax[0]]),.0250)):
        t=WV.stitch(d,s,at,.0036,.00034); h+=.20*t; col=col*(1-t[...,None])+np.array([.050,.049,.053])*t[...,None]
    WV.finish(pre,col,h,.90+.03*n2+.02*n3,px,1.)
def skirtpic(pre,X,Y,arc,px,seed=6):
    """arc: place of each pleat column along the cloth"""
    r=np.random.default_rng(seed); S=X.shape; n2,n3,n4=WV.noise(S,.010/px,r),WV.noise(S,.0011/px,r),WV.noise(S,.0005/px,r); n1=WV.noise(S,.08/px,r); n=len(arc)-1; ph=np.interp(X,arc,np.arange(n+1)); f=(ph/NC)%1*NC; p=.0011; tw=np.abs((((X*.7+Y)/p)%1)-.5)*2; h=.05*tw+.03*n3; col=np.array([.0400,.0395,.0430],'f4')[None,None]*(1+.03*n1+.05*n2+.13*n4+.09*n3+.07*tw)[...,None]; v=sm(-.045,-.10,Y)
    for e in (.55,3.45): d=np.abs(f-e); col=col*(1+.30*np.exp(-(d/.07)**2)*v)[...,None]; h+=.9*np.exp(-(d/.12)**2)*v
    inn=sm(.75,1.05,f)*sm(3.25,2.95,f); col=col*(1-.55*inn*v)[...,None]; d=np.abs(Y+.315); h-=.25*np.exp(-(d/.0009)**2); col=col*(1-.15*np.exp(-(d/.0009)**2))[...,None]; WV.finish(pre,col,h,.84+.03*n2,px,1.)
def button(r=.0105,t=.0042,n=40):
    """round, with a rim and four holes drawn by depth. flat in xy, front +z -> points, quads"""
    prof=[(0,.0017),(.0030,.0017),(.0052,.0018),(.0062,.0022),(.0073,.0033),(.0086,.0042),(.0097,.0040),(.0104,.0029),(.0105,.0012),(.0096,.0)]; a=np.arange(n)/n*2*np.pi; P=np.concatenate([np.stack([np.cos(a)*max(x,.0002)*r/.0105,np.sin(a)*max(x,.0002)*r/.0105,np.full(n,z*t/.0042)],1) for x,z in prof]); m=len(prof); I=np.arange(m*n).reshape(m,n); J=np.roll(I,-1,1); return P,np.stack([I[:-1],I[1:],J[1:],J[:-1]],-1).reshape(-1,4)

def outfold(s,q,gap=.0008):
    nm=[n.split('.')[0] for n in s.rig.names]; W=s.bs.W; arm=W[:,[i for i,n in enumerate(nm) if n in ('upper_arm','forearm','hand') or n.startswith('f_')]].sum(1)>.3; X=s.bs.at(s.idle)[0][~arm]; b=s.b; Y=lbs(b['P'][b['keep']],s.W[b['keep']],s.idle); aw=s.W[b['keep']][:,[i for i,n in enumerate(nm) if n in ('upper_arm','forearm','hand') or n.startswith('f_')]].sum(1)>.3; X=np.r_[X,Y[~aw]]; M=s.idle[s.rig.names.index('hips')]; hy=M[:3,:3]@s.rig.P['hips']+M[:3,3]; c=hy[[0,2]]; x=q['x'].reshape(NR+1,NP*NC,3).copy(); mx=0
    for i in range(3,NR+1):
        d=x[i][:,[0,2]]-c; r=np.linalg.norm(d,axis=1); th=np.arctan2(d[:,0],d[:,1]); w=polar(X[X[:,1]>s.rig.P['shin.L'][1]-.05],float(x[i,:,1].mean()),th%(2*np.pi),c,.010)+gap; u=(w-r).clip(0); mx=max(mx,u.max()); x[i][:,[0,2]]+=d/r[:,None]*u[:,None]
    for i in range(0,10): d_=x[i][:,[0,2]]-c; x[i][:,[0,2]]-=d_/np.linalg.norm(d_,axis=1)[:,None]*.0030*(1-sm(5,10,i))
    q['x']=x.reshape(-1,3); print('folds moved out at most',round(float(mx),4))

NFRONT=[0]
def outjacket(s,q,d=.0035):
    """heavier cloth stands a little off the hips"""
    nm=[n.split('.')[0] for n in s.rig.names]; arm=q['W'][:,[i for i,n in enumerate(nm) if n in ('upper_arm','forearm','hand')]].sum(1); x=q['x']; N=tnorm(x,q['T']); hy=s.rig.P['hips'][1]; w=(1-sm(.2,.5,arm))*(1-sm(hy+.12,hy+.22,x[:,1])); q['x']=x+N*(d*w)[:,None]
    # even cloth between the seams: a local plane fitted over the flat piece, so lines drawn on it run straight
    UV=q['UV']; inv=q['inv']; nfr=NFRONT[0]; cnt=np.zeros(len(x)); acc=np.zeros_like(x); a2=arm[inv]
    for rg in (np.arange(nfr),np.arange(nfr,len(UV))):
        k=rg[a2[rg]<.45]; kd=cKDTree(UV[k]); dd,j=kd.query(UV[k],k=60); g=np.exp(-(dd/.0125)**2); A=np.concatenate([np.ones(j.shape+(1,)),UV[k][j]-UV[k][:,None],((UV[k][j]-UV[k][:,None])**2)*40],-1); X_=q['x'][inv[k]][j]; AtA=np.einsum('nka,nk,nkb->nab',A,g,A)+1e-9*np.eye(5); Atb=np.einsum('nka,nk,nkc->nac',A,g,X_); S_=np.linalg.solve(AtA,Atb)[:,0]; np.add.at(acc,inv[k],S_); np.add.at(cnt,inv[k],1)
    one=(cnt==np.bincount(inv,minlength=len(x)))&(cnt==1); mv=acc[one]-q['x'][one]; print('jacket evened: at most mm',round(float(np.abs(mv).max())*1000,1)); q['x'][one]=acc[one]
def kneeof(s,P):
    w=0
    for sd in 'LR': k=s.rig.P['shin.'+sd]; w=np.maximum(w,np.exp(-(((P-k-np.array([0,.012,.045]))/[.040,.055,.045])**2).sum(1)))
    return w
def sheeruv(s,P):
    """left to right: how far the skin shows through (knees and the front of the thigh a little more)"""
    y0,y1=s.rig.P['shin.L'][1],s.rig.P['thigh.L'][1]; th=sm(y0-.02,y0+.20,P[:,1]); ax=np.where(P[:,0]>0,s.rig.P['thigh.L'][0],s.rig.P['thigh.R'][0]); fr=np.exp(-((P[:,0]-ax)/.045)**2)*(P[:,2]>s.rig.P['thigh.L'][2]-.01); return np.c_[np.clip(.06+.62*kneeof(s,P)+.20*th*fr,.01,.99),np.full(len(P),.5)]
def sheer(path,s):
    from skimg import srgb; u=np.linspace(0,1,256)[:,None]; a=np.array([.0105,.0090,.0092]); b=np.array([.085,.052,.043]); c=a*(1-u)+b*u; Image.fromarray((srgb(np.tile(c[None],(8,1,1)))*255).clip(0,255).astype('u1')).save(path); return path

def calm(rs,sig=7.):
    """pressed pleats: a whole pleat moves, its creases stay"""
    from scipy.ndimage import gaussian_filter1d as g1
    for n,z in rs.items():
        r=z['p']; q=r.reshape(len(r),NR+1,NP*NC,3); s_=g1(q,sig,axis=2,mode='wrap'); k=.55 if n in ('sit_down','stand_up','sit_idle','type','button_mash','lie_back','kneel','pick_up') else .90; z['p']=(q*(1-k)+s_*k).reshape(r.shape).astype('f4')
def clear(s,q,rs,gap=.0070):
    """no leg comes through the skirt: wherever one gets close, that part of the skirt moves out as a whole"""
    from scipy.ndimage import maximum_filter as mxf, gaussian_filter as gf; from dress import Clip
    nm=[n.split('.')[0] for n in s.rig.names]; b=s.b; lw=s.W[:,[i for i,n in enumerate(nm) if n in ('thigh','hips','shin')]].sum(1); k=b['keep']&(lw>.6)&(b['P'][:,1]>s.rig.P['shin.L'][1]-.12); F,_=C.quads(b['sizes'],b['fv'],b['fuv']); F=F[k[F].all(1)]; T=np.r_[F[:,[0,1,2]],F[:,[0,2,3]]]; u=np.unique(T); mp=np.full(len(k),-1); mp[u]=np.arange(len(u)); T=mp[T]; P0,W0=b['P'][u],s.W[u]; B0=inv_lbs(q['x'],q['W'],s.idle); wr=0; lf=0
    for n,z in rs.items():
        c=Clip(s.rig,s.G,n); r=z['p'].copy()
        for f,t in enumerate(z['t']):
            M=c.pose(t); Y=lbs(P0,W0,M); N=tnorm(Y,T); kd=cKDTree(Y); X=lbs(B0+r[f],q['W'],M); tot=0*X
            for it in range(3):
                d,j=kd.query(X+tot,k=3,workers=4); w=1/(d**2+1e-6); w/=w.sum(1,keepdims=True); nn=(N[j]*w[...,None]).sum(1); ln=np.linalg.norm(nn,axis=1,keepdims=True); nn/=np.maximum(ln,1e-6); h=((X+tot-(Y[j]*w[...,None]).sum(1))*nn).sum(1); g=(gap-h).clip(0,.05)*(d[:,0]<.055)*(ln[:,0]>.4); g=g.reshape(NR+1,-1)
                if g.max()<1e-4: break
                G=gf(mxf(g,size=(5,9) if it<2 else (1,1),mode=('nearest','wrap')),(1.2,2.2) if it<2 else (.3,.5),mode=('nearest','wrap')); w_=np.maximum(g,1e-9)[...,None]; D=gf((nn.reshape(NR+1,-1,3)*w_),(2.,4.,0),mode=('nearest','wrap','nearest')); D/=np.maximum(np.linalg.norm(D,axis=2,keepdims=True),1e-9); tot=tot+(D*np.maximum(G,g)[...,None]).reshape(-1,3)
            wr=max(wr,float(np.abs(tot).max())); lf=max(lf,0 if g.max()<1e-4 else float(g.max())); r[f]=inv_lbs(X+tot,q['W'],M)-B0
        if c.T<3.5 and np.abs(z['p'][0]-z['p'][-1]).max()<1e-3: r[-1]=r[0]
        z['p']=r.astype('f4')
    print('skirt cleared: moved at most',round(wr,3),'left',round(lf,4))

def dashes(C_,N_,r=.00042,pitch=.0042,frac=.62,lift=.0002,closed=False):
    """a row of stitches along a line lying on a surface with normals N_"""
    C_=np.asarray(C_); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C_,axis=0),axis=1))]; n=int(L[-1]/pitch); V=[];F=[];b=0
    for i in range(n):
        u=(i+np.array([.0,.12,.5,.88,1.])*frac)*pitch; p=np.stack([np.interp(u,L,C_[:,k]) for k in range(3)],1); nn=np.stack([np.interp(u,L,N_[:,k]) for k in range(3)],1); p=p+nn*(lift+r*np.array([-1.6,.35,.7,.35,-1.6]))[:,None]; v,f=tube(p,r,6,False); V.append(v);F.append(f+b);b+=len(v)
    return np.concatenate(V),np.concatenate(F)
