"""one closed skin: scan head zipped onto the muscular body at the middle of the neck"""
from tbody import *; from tbody import _h; import gnm as GM, face as FC, skin as SK, hairs as HS
FACE=dict(eye=.13,eyex=.03,lift=.0011,jaw=.125,cheek=.045,nose=.12,tip=.0022,bridge=.0026,lipy=.16,lipx=-.02,chin=-.0005,ears=-.002,brow=.0004)
WISH=dict(jaw=-.8,jawlow=-1.1,cheek=-.7,eye=1.5,eyew=1.0,iod=.0,nosew=-1.0,nosep=.9,nosel=.1,lip=.8,mouthw=.1,phil=-.7,height=.3,chin=.2,browh=.4)
def reface(V,p):
    """FC.reface with this person's numbers"""
    import inspect; src=inspect.getsource(FC.reface); a=src.index('p=dict(w='); b=src.index('[who]')+5; ns=dict(FC.__dict__); exec(src[:a]+'p=who'+src[b:],ns); return ns['reface'](V,p)
def identity():
    f=_h+'/face.npy'
    if os.path.exists(f): return np.load(f)
    md=FC.model(0.); r=np.random.default_rng(11); i=GM.sample(0.,(0,1,0,0),r,10,.9)[8]; i=FC.move(md,i,WISH); np.save(f,i); return i
def topo_smooth(F,n):
    from scipy.sparse import coo_matrix,diags
    e=[]
    for a,b in ((0,1),(1,2),(2,3),(3,0)): m=(F[:,a]>=0)&(F[:,b]>=0); e.append(F[m][:,[a,b]])
    t=F[F[:,3]<0]; e.append(t[:,[2,0]]); e=np.concatenate(e); e=np.r_[e,e[:,::-1]]; A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr(); A.data[:]=1; d=np.asarray(A.sum(1)).ravel().clip(1); return diags(1/d)@A
def edges_open(F):
    """boundary loops (vertex lists)"""
    E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]) if (F[:,3]>=0).all() else np.concatenate([F[:,[i,j]][(F[:,i]>=0)&(F[:,j]>=0)] for i,j in ((0,1),(1,2),(2,3),(3,0))]+[F[F[:,3]<0][:,[2,0]]]); k=np.sort(E,1); u,ix,c=np.unique(k,axis=0,return_index=True,return_counts=True); B=E[ix[c==1]]; nx={}
    for a,b in B: nx.setdefault(a,[]).append(b)
    o=[]
    while nx:
        st=next(iter(nx)); l=[st]; c=nx[st].pop()
        if not nx[st]: del nx[st]
        while c!=st and c in nx:
            l.append(c); d=nx[c].pop()
            if not nx[c]: del nx[c]
            c=d
        o.append(np.array(l))
    return sorted(o,key=len,reverse=True)
def ear_trim(F,n):
    """drops the teeth of a cut edge: faces hanging on by one edge"""
    for _ in range(4):
        E=np.concatenate([F[:,[i,(i+1)%4]] for i in range(4)]); k=np.sort(E,1); u,inv,c=np.unique(k,axis=0,return_inverse=True,return_counts=True); op=(c[inv.ravel()]==1).reshape(4,-1).sum(0); bad=op>=2
        if not bad.any(): break
        F=F[~bad]
    return F
def zipper(P,A,B):
    """triangles between two loops that run the same way"""
    c=P[np.r_[A,B]].mean(0); ang=lambda L: np.unwrap(np.arctan2(P[L,0]-c[0],P[L,2]-c[2])); a,b=ang(A),ang(B)
    if a[-1]<a[0]: A=A[::-1]; a=ang(A)
    if b[-1]<b[0]: B=B[::-1]; b=ang(B)
    i0=np.argmin(np.abs((b-a[0]+np.pi)%(2*np.pi)-np.pi)); B=np.roll(B,-i0); b=np.unwrap(np.arctan2(P[B,0]-c[0],P[B,2]-c[2])); b+=np.round((a[0]-b[0])/(2*np.pi))*2*np.pi; a=np.r_[a,a[0]+2*np.pi]; b=np.r_[b,b[0]+2*np.pi]; i=j=0; T=[]; n,m=len(A),len(B)
    while i<n or j<m:
        if j>=m or (i<n and a[i+1]<=b[j+1]): T.append((A[i%n],A[(i+1)%n],B[j%m])); i+=1
        else: T.append((A[i%n],B[(j+1)%m],B[j%m])); j+=1
    return np.array(T)
HEAD=1.045; TRAP=.004
class Skin: pass
def sculpt(s,Pw,uv,F,U,k=1.6):
    """the relief that the sliders leave out: collar bones, parted abdomen, ribs, shoulder caps, both heads of the arm"""
    rg=s.rig.P; P=s.P; n=s.nb; u_=uv[U].reshape(-1,2); f_=F.ravel(); at=lambda x,y: Pw[f_[np.hypot(u_[:,0]-x,u_[:,1]-y).argmin()]]; nip=at(.325,.698); nav=at(.380,.565); s.nip,s.nav=nip,nav; X=P[:n]; ax_=np.abs(X[:,0]); N=tnorm(P,np.r_[s.F[:,:3],s.F[s.F[:,3]>=0][:,[0,2,3]]])[:n]; W=s.W[:n]; nm=s.rig.names; w=lambda *q: W[:,[i for i,z in enumerate(nm) if z.split('.')[0] in q]].sum(1); arm=w('upper_arm','forearm','hand'); tr=1-sm(.2,.7,arm); fr=sm(.15,.55,N[:,2])*tr; bk=sm(.15,.55,-N[:,2])*tr; d=np.zeros(n); da=np.zeros(n); g=lambda a,b,c: np.exp(-((a-b)/c)**2); g4=lambda a,b,c: np.exp(-((a-b)/c)**4); y=X[:,1]; ny=nip[1]; nx=abs(nip[0]); vy=nav[1]
    top=ny-.125; 
    for c,h in ((top-.012,.024),(top-.066,.024),(vy+.032,.025),(vy-.045,.040)): d+=fr*.0052*g4(ax_,.037,.030)*g4(y,c,h)
    rng_=sm(vy-.12,vy-.05,y)*(1-sm(top+.015,top+.035,y)); d-=fr*.0050*g(ax_,0,.0075)*rng_; d-=fr*.0042*g(ax_,.082+.10*(y-vy).clip(0),.013)*rng_; d-=fr*.0045*g(ax_,0,.010)*sm(top+.02,top+.05,y)*(1-sm(ny+.10,ny+.14,y))
    d+=fr*.0060*g(ax_,nx+.005,.060)*g(y,ny+.035,.060); low=ny-.050-.018*((ax_-nx)/.07)+.035*((ax_-nx)/.07)**2; d-=fr*.0062*g(y,low,.011)*sm(.012,.035,ax_)*(1-sm(.145,.175,ax_))
    for q in range(4): yy=ny-.055-.034*q; d+=tr*.0042*g(y-.35*(X[:,2]-.06),yy,.0125)*g(ax_,.150-.006*q,.030)*sm(-.02,.05,X[:,2])
    for sd,sg in (('L',1),('R',-1)):                                       # collar bone: from the notch to the shoulder
        a=np.array([sg*.020,ny+.146,0.]); i=np.argmin(np.hypot(X[:,0]-a[0],X[:,1]-a[1])+(N[:,2]<.1)); a=X[i]; b=rg['upper_arm.'+sd]+[-sg*.012,.046,.016]; b=X[np.argmin(np.linalg.norm(X-b,axis=1))]; t=np.linspace(0,1,24)[:,None]; c=a*(1-t)+b*t; onsk=lambda q,m_: (lambda I_,z: (z.__setitem__(slice(None),X[I_][cKDTree(X[I_]).query(z)[1]]),[z.__setitem__(slice(1,-1),.5*z[1:-1]+.25*(z[2:]+z[:-2])) for _ in range(4)],z)[2])(np.where(m_)[0],q.copy()); c[:,2]+=.03*np.sin(np.pi*t[:,0]); c[:,1]+=.012*np.sin(np.pi*t[:,0]); c=onsk(c,(N[:,2]>-.2)&(np.abs(y-c[:,1].mean())<.08)); s.clav=getattr(s,'clav',[])+[c]; c[:,1]+=.006*np.sin(np.pi*t[:,0]*2)*-1; dd,j=cKDTree(c).query(X); up=(X-c[j])[:,1]; f=np.interp(j/23.,[0,.08,.75,1],[.4,1,.8,.15]); d+=.0042*f*np.exp(-(dd/.0115)**2)-.0030*f*np.exp(-((up-.021)/.012)**2)*np.exp(-(np.abs(dd-.021)/.012)**2)*sm(.05,.3,N[:,1]+N[:,2])
        A,B_,H_=rg['upper_arm.'+sd],rg['forearm.'+sd],rg['hand.'+sd]; L=np.linalg.norm(B_-A); v=(B_-A)/L; q=X-A; t=q@v/L; r=q-np.outer(t*L,v); r=nrm_(r); fw=nrm(np.array([0,0,1.])-v*v[2]); ou=np.cross(v,fw); ou=ou if ou[0]*sg>0 else -ou; cf,co=r@fw,r@ou; on=sm(.25,.6,w('upper_arm','forearm'))*(X[:,0]*sg>0)*(1-sm(1.0,1.08,t))
        sh__=(X[:,0]*sg>0); oa=sm(.35,.8,w('upper_arm','forearm'))*sh__*(1-sm(1.0,1.10,t)); pr=np.interp(t,[0,.12,.30,.42,.55,.70,.88,1.0,1.1],[-.0030,-.0045,-.0052,-.0062,-.0050,-.0050,-.0060,-.0030,0]); da+=oa*pr                                              # girth of a fit arm, narrow where the shoulder cap ends
        da+=on*(.0052*g(t,.60,.19)*sm(.35,.95,cf+.25*co)+.0050*g(t,.47,.17)*sm(.25,.9,-cf+.45*co)+.0036*g(t,.52,.20)*sm(.3,.9,-cf-.45*co)-.0034*g(t,.84,.10)*sm(.5,.95,-cf)-.0030*g(t,.62,.20)*g(co,0,.14)*sm(.3,.8,-cf)-.0066*g(t,.60,.27)*g(cf,-.02,.17)*sm(.2,.7,co)-.0054*g(t,.62,.27)*g(cf,.0,.18)*sm(.2,.7,-co))
        da+=sh__*sm(.2,.5,w('upper_arm','shoulder'))*(.0012*sm(.1,.7,co)*g(t,.13,.13)-.0034*np.exp(-((t-.41+.15*np.abs(cf))/.050)**2)*sm(-.1,.5,co)); da-=sh__*.0030*g(t,.16,.15)*(g(cf,.52,.13)+g(cf,-.52,.13))*sm(.1,.5,co)*sm(.2,.5,w('upper_arm','shoulder'))      # shoulder cap ends in a point, three heads
        d-=.0048*np.exp(-((ax_-abs(A[0])+.040)/.014)**2)*fr*sm(ny+.02,ny+.06,y)*(1-sm(ny+.13,ny+.16,y))
        L2=np.linalg.norm(H_-B_); v=(H_-B_)/L2; q=X-B_; t=q@v/L2; r=nrm_(q-np.outer(t*L2,v)); fw=nrm(np.array([0,0,1.])-v*v[2]); ou=np.cross(v,fw); ou=ou if ou[0]*sg>0 else -ou; cf,co=r@fw,r@ou; on=sm(.3,.7,w('forearm'))*(X[:,0]*sg>0); of=sm(.3,.7,w('forearm','hand'))*sh__; da+=of*np.interp(t,[-.1,0,.12,.30,.50,.72,.90,1.0],[0,-.0010,.0005,-.0005,-.0030,-.0036,-.0015,0]); da+=on*(.0046*g(t,.13,.15)*sm(.3,.95,co*.85+cf*.45)+.0032*g(t,.24,.16)*sm(.35,.95,-co*.9+cf*.2)+.0020*g(t,.25,.17)*sm(.4,.95,-cf+.3*co)-.0046*g(t,.24,.22)*g(co-cf*.6,.10,.18)*sm(.1,.6,cf)-.0036*g(t,.30,.25)*g(co+cf*.2,.10,.17)*sm(.2,.7,-cf))
        for s1 in (1,-1): da+=.0042*np.exp(-(np.linalg.norm(X-(B_+ou*s1*.036-v*.006),axis=1)/.0125)**2)
        da+=on*(.0026*g(t,1.0,.12)+.0024*g(t,.95,.045)*sm(.2,.8,co)+.0020*g(t,.95,.045)*sm(.3,.8,-co)); da+=.0062*np.exp(-(np.linalg.norm(X-(B_-fw*.036),axis=1)/.0135)**2); da+=.0085*np.exp(-(np.linalg.norm((X-X[np.argmin(np.linalg.norm(X-(A+[sg*.008,.060,-.004]),axis=1))])/[.024,.02,.020],axis=1))**2); da-=.0045*sh__*g(t,.10,.10)*sm(.5,.95,co)*sm(.2,.5,w('upper_arm','shoulder'))          # wrist bones, point of the elbow, top of the shoulder
        no=np.array([0,ny+.150,0.]); i=np.argmin(np.hypot(X[:,0],X[:,1]-no[1])+(N[:,2]<.1)); no=X[i]; b2=np.array([sg*.058,no[1]+.115,rg['neck'][2]-.005]); b2=X[np.argmin(np.linalg.norm(X-b2,axis=1))]; a2=no+[sg*.012,.006,0]; tt=np.linspace(0,1,24)[:,None]; c=a2*(1-tt)+b2*tt; c[:,2]+=.03*np.sin(np.pi*tt[:,0]); c=onsk(c,N[:,2]>-.3); dd,j=cKDTree(c).query(X); d+=.0030*np.exp(-(dd/.0085)**2)*sm(-.3,.2,N[:,2])*sm(.0,.15,j/23.); d-=.0050*np.exp(-(np.linalg.norm(X-no-[0,.004,0],axis=1)/.011)**2)*.5       # neck muscle down to the notch
        ic=np.array([sg*.135,vy-.035,0.]); ln=lambda x0,y0,x1,y1,wd: (lambda q_: np.exp(-(np.hypot(X[:,0]*sg-(x0+(x1-x0)*q_),y-(y0+(y1-y0)*q_))/wd)**2))(np.clip(((X[:,0]*sg-x0)*(x1-x0)+(y-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2),0,1)); d-=fr*.0045*ln(.135,vy-.045,.060,vy-.135,.013); d+=tr*.0035*ln(.150,vy-.010,.128,vy-.035,.018)*sm(-.2,.4,N[:,2])      # groin line, hip bone
        sy=A[1]; d-=bk*.0045*ln(.066,sy-.005,.090,sy-.135,.017); d+=bk*.0040*ln(.100,sy-.02,.118,sy-.125,.026); d+=bk*.0030*ln(.075,sy+.018,.165,sy+.030,.012)                                                                     # shoulder blade
    sh=rg['upper_arm.L'][1]; d-=bk*.0062*g(ax_,0,.014)*sm(vy-.02,vy+.06,y)*(1-sm(sh+.02,sh+.07,y)); d+=bk*.0052*g(ax_,.042,.022)*g(y,vy+.06,.115); d+=bk*.0050*g(ax_,.105,.035)*g(y,sh-.10,.050); d-=bk*.0045*g(ax_-.055,(sh-.13-y)*-.55,.014)*g(y,sh-.13,.06); d-=bk*.0040*g(y,sh-.185+.25*(ax_-.10),.013)*sm(.05,.09,ax_)*(1-sm(.15,.18,ax_))
    sh_=rg['upper_arm.L'][1]; up_=sm(.25,.75,N[:,1]); d-=TRAP*up_*g(ax_,.088,.050)*sm(sh_+.005,sh_+.045,y)*(1-sm(.3,.8,w('upper_arm')))
    A_=topo_smooth(s.F,len(P)); D=np.r_[d*k+da,np.zeros(len(P)-n)]*(1-sm(-.03,-.008,s.H(P))*(np.linalg.norm(P-s.o,axis=1)<.15))
    for _ in range(1): D=.5*D+.5*(A_@D)
    s.relief=D; s.P=P+D[:,None]*np.r_[N,np.zeros((len(P)-n,3))]

def skin(cut=.13):
    V,fl,rig,G,W,b=make(); s=Skin(); s.rig,s.G,s.b,s.Wb,s.Vraw,s.fl=rig,G,b,W,V,fl; P0=b['P']; F,U=C.quads(b['sizes'],b['fv'],b['fuv']); k=b['keep'][F].all(1); F,U=F[k],U[k]; s.bodyF=F.copy()
    nk,hd=rig.P['neck'],rig.P['head']; ax=nrm(hd-nk); o=nk+(hd-nk)*.20; H=lambda P: (P-o)@ax
    # ---- head
    idn=identity(); g=GM.shape(idn); g=reface(g,FACE); lo=np.r_[np.zeros(200),np.ones(183)]; hi=1-lo; e_=GM.express
    g=g+np.tensordot(e_('smile_wide')*lo*.20-e_('corners_down')*lo*.34+e_('mouth_left')*lo*.04+e_('happy')*hi*.10+e_('surprise')*hi*.05,GM.BE,1); g=g*HEAD; L=FC.lm(g); e=L[36:48].mean(0); me=(rig.P['eye.L']+rig.P['eye.R'])/2; Pw=b['P']; bk=b['keep']&(np.abs(H(P0))<.03)&(np.linalg.norm(P0-o,axis=1)<.14); c_b=(P0[bk].max(0)+P0[bk].min(0))/2
    off=me-e; gk=(GM.G['skin_exterior']>.5)&(np.abs(H(g+off))<.03); c_g=((g+off)[gk].max(0)+(g+off)[gk].min(0))/2; dz=np.clip(c_b[2]-c_g[2],-.02,.02)*.6; off=off+[0,.004,dz-.006]; g=g+off; s.hoff=off; s.idn=idn; print('head moved',np.round(off,3),'dz',round(dz,3))
    mo_=off+e-me; rig.P['jaw']=me+(rig.P['jaw']-me)*HEAD
    for n in ('jaw','lid.L','lid.R','eye.L','eye.R'): rig.P[n]=rig.P[n]+mo_
    ex=GM.G['eye_exteriors']>.5
    for sd,sg in (('L',1),('R',-1)): c=g[ex&(g[:,0]*sg>0)].mean(0); rig.P['eye.'+sd]=c; rig.P['lid.'+sd]=c.copy()
    rig.off={n:(rig.W[p].inv().apply(rig.P[n]-rig.P[p]) if p else rig.P[n]) for n,p in rig.par.items()}
    # neck of the scan flows into the neck of the body
    bs_F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); N=tnorm(P0,bs_F); nb=np.where(b['keep']&(H(P0)>-.08)&(H(P0)<.11)&(W[:,[rig.names.index(x) for x in ('neck','chest','shoulder.L','shoulder.R')]].sum(1)>.35))[0]; kd=cKDTree(P0[nb]); d,j=kd.query(g,k=8); w=1/(d**2+2e-5); w/=w.sum(1,keepdims=True); q=(P0[nb[j]]*w[...,None]).sum(1); n=nrm_(( N[nb[j]]*w[...,None]).sum(1)); h=((g-q)*n).sum(1); hg=H(g); sk=GM.G['skin']>.5; chin=L[8]+off; t=(1-sm(.008,.058,hg))*sk*(g[:,1]<chin[1]+.01); g=g-n*(h*t)[:,None]
    As=topo_smooth(GM.QF,len(g)); wz=(sk*np.exp(-((hg-.045)/.020)**2)*(g[:,1]<chin[1]+.045)*sm(.030,.055,np.abs(g[:,0])))[:,None]
    for _ in range(25): g=g+wz*.6*(As@g-g)
    # ---- cut
    Fg=GM.QF; kg=(GM.G['skin_exterior']>.5)[Fg].all(1); gs=ear_trim(Fg[kg&(hg[Fg]>.004).all(1)],len(g)); 
    hands=[i for i,x in enumerate(rig.names) if x.startswith(('hand','f_'))]
    hb=H(P0); near=np.linalg.norm(P0-o,axis=1)<.35; kb=~((hb>-.006)&near&(np.abs(P0[:,0])<.13))&~(P0[:,1]>hd[1]-.02); low=rig.P['hips'][1]-cut; kb&=(P0[:,1]>low)|(np.abs(P0[:,0])>.30); q_=kb[F].all(1); Fb=F[q_]; Ub=U[q_]; tr=ear_trim_mask(Fb); Fb,Ub=Fb[tr],Ub[tr]
    S_,F1,U1=C.subdivide(Fb,len(P0),b['uv'][Ub]); P1=S_@P0; W1=S_@W; u=np.unique(F1); mp=np.full(len(P1),-1); mp[u]=np.arange(len(u)); P1,W1,F1=P1[u],W1[u],mp[F1]; nb_=len(P1)
    ug=np.unique(gs); mg=np.full(len(g),-1); mg[ug]=np.arange(len(ug))+nb_; P=np.r_[P1,g[ug]]; Fh=mg[gs]
    lb=[l for l in edges_open(F1) if np.abs(H(P[l])).mean()<.05][0]; lg=[l for l in edges_open(Fh) if np.abs(H(P[l])).mean()<.05][0]; T=zipper(P,lg,lb); T=np.c_[T,np.full(len(T),-1)]
    # outward winding
    f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); cc_=P[T[:,:3]].mean(1)-o; cc_-=(cc_@ax)[:,None]*ax; fl_=(f*cc_).sum()<0; T=T[:,[0,2,1,3]] if fl_ else T; FF=np.r_[F1,Fh,T]; A=topo_smooth(FF,len(P)); ring=np.exp(-(np.maximum(np.abs(H(P))-.004,0)/.012)**2)*(np.linalg.norm(P-o,axis=1)<.13)
    for _ in range(14): P=P+ring[:,None]*.6*(A@P-P)
    g=g.copy(); g[ug]=P[nb_:]
    # ---- weights: body below, scan model above
    nm=rig.names; ix=nm.index; gh=GM.Z['skinning_weights'][1:].sum(0); Wg=skinw(g,P0[b['keep']],W[b['keep']]); fc=[i for i,x in enumerate(nm) if x.split('.')[0] in ('jaw','lid','eye','head')]; hw=Wg[:,fc].sum(1); Wg[:,fc]=0; up=sm(.02,.075,hg); hm=hw*(1-up)+gh*up; Wg=Wg*((1-hm)/np.maximum(Wg.sum(1),1e-6))[:,None]; Wg[:,ix('head')]=hm; hard=(GM.G['teeth']+GM.G['gums']+GM.G['tongue']+GM.G['mouth_sock']+GM.G['eye_sockets'])>.5; Wg[hard]=0; Wg[hard,ix('head')]=1
    for sd,x in (('L','left_eye'),('R','right_eye')): k=GM.G[x]>.5; Wg[k]=0; Wg[k,ix('eye.'+sd)]=1
    WW=np.r_[W1,Wg[ug]]; WW/=WW.sum(1,keepdims=True)
    for _ in range(10): WW=WW+np.minimum(ring*1.0,1)[:,None]*.6*(A@WW-WW)
    Wg[ug]=WW[nb_:]; s.P,s.F,s.W=P,FF,WW; s.nb=nb_; s.nF=(len(F1),len(Fh),len(T)); s.UVb=U1; s.g=g; s.Wg=Wg; s.ug=ug; s.gs=gs; s.H=H; s.o,s.ax=o,ax; s.lb,s.lg=lb,lg; s.neckt=t; s.off=off
    sculpt(s,Pw=P0,uv=b['uv'],F=Fb,U=Ub)
    # a small matrix that subdivides the body once more is made by the painter
    return s
def ear_trim_mask(F):
    keep=np.ones(len(F),bool)
    for _ in range(4):
        i=np.where(keep)[0]; f=F[i]; E=np.concatenate([f[:,[a,(a+1)%4]] for a in range(4)]); k=np.sort(E,1); u,inv,c=np.unique(k,axis=0,return_inverse=True,return_counts=True); op=(c[inv.ravel()]==1).reshape(4,-1).sum(0); bad=op>=3
        if not bad.any(): break
        keep[i[bad]]=False
    return keep
nrm_=lambda v: v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
if __name__=='__main__':
    import quick as Q,pickle; s=skin(); print(len(s.P),s.nF,'loops',len(s.lb),len(s.lg),[len(l) for l in edges_open(s.F)]); I=Clip(s.rig,s.G,'idle').pose(0.); X=lbs(s.P,s.W,I); c=Q.start(560,620); Q.mesh('b',X,s.F,sub=1); Q.mesh('e',lbs(s.g,s.Wg,I),GM.QF[(GM.G['eye_exteriors']>.5)[GM.QF].all(1)],(.05,.04,.03),.1); Q.shots(c,[((0,-3,1.5),(0,0,1.42),100),((-1.8,-2.4,1.5),(0,0,1.42),100),((0,3,1.5),(0,0,1.42),100),((-.9,-1.5,1.6),(0,0,1.58),110),((0,-1.7,1.66),(0,0,1.66),120),((1.7,-.2,1.6),(0,0,1.58),110)],'/home/user/work/t/m1.jpg',3)
