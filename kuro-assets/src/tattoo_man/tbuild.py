"""python tbuild.py [clips] : the finished man as one GLB (hair as strips) and tattoo_film.npz (every hair, for Blender)"""
from tmesh import *; import thair as TH, weave as WV, look as LK, pickle, cv2, time; from p3 import expr,ribbon,loops_of,Trim,FLOOR; from glbout import Out; from view import SKN; from PIL import Image; from person import garment; from rig2 import Mush
OUT=DR.OUT; NAME='ka_person3_man_tattoo'
EN=['smile','angry','sad','surprised','crying','flinch','blink','jaw','pucker','wide','brow_up','squint']
def expr2(k):
    e=GM.express; ey=np.r_[np.ones(200),np.zeros(183)]; lo=1-ey
    return {'wide':lambda:.60*e('stretch')*lo*.25+.50*e('smile_wide')*lo+.20*e('lips_roll_in')*lo,'brow_up':lambda:.60*e('surprise')*ey,'squint':lambda:.45*e('squint')*ey+.25*e('happy')*ey}[k]() if k in ('wide','brow_up','squint') else expr(k)
# ------------------------------------------------------------------ flesh
def dqs(P,W,M_):
    i=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,i,1); w=w/w.sum(1,keepdims=True); q=R.from_matrix(M_[:,:3,:3]).as_quat()[:,[3,0,1,2]]; t=M_[:,:3,3]
    def mul(a,b): return np.stack([a[...,0]*b[...,0]-a[...,1]*b[...,1]-a[...,2]*b[...,2]-a[...,3]*b[...,3],a[...,0]*b[...,1]+a[...,1]*b[...,0]+a[...,2]*b[...,3]-a[...,3]*b[...,2],a[...,0]*b[...,2]-a[...,1]*b[...,3]+a[...,2]*b[...,0]+a[...,3]*b[...,1],a[...,0]*b[...,3]+a[...,1]*b[...,2]-a[...,2]*b[...,1]+a[...,3]*b[...,0]],-1)
    d=.5*mul(np.c_[np.zeros(len(t)),t],q); Q=q[i]; D=d[i]; sg=np.sign((Q*Q[:,:1]).sum(-1,keepdims=True)); sg[sg==0]=1; a=(Q*sg*w[...,None]).sum(1); b=(D*sg*w[...,None]).sum(1); n=np.linalg.norm(a,axis=1,keepdims=True); a/=n; b/=n; rot=R.from_quat(a[:,[1,2,3,0]]).apply(P); cj=a*[1,-1,-1,-1]; return rot+2*mul(b,cj)[:,1:]
class Flesh:
    """skin that keeps its volume: shoulders, armpits, elbows and waist are smoothed and plumped for every frame"""
    def __init__(f,s):
        f.s=s; rg=s.rig; nm=rg.names; P,W=s.P,s.W; f.ix=nm.index; w=lambda *k: W[:,[i for i,n in enumerate(nm) if n.split('.')[0] in k]].sum(1); hand=W[:,[i for i,n in enumerate(nm) if n.split('.')[0]=='hand' or n.startswith('f_')]].sum(1); ringd=np.linalg.norm(P-s.o,axis=1); f.on=sm(.0,.05,-s.H(P)-.012)*(1-sm(.05,.5,hand))*(np.arange(len(P))<s.nb); f.on*=np.clip(1-w('head','jaw'),0,1); n=f.n=tnorm(P,np.r_[s.F[:,:3],s.F[s.F[:,3]>=0][:,[0,2,3]]]); f.mush=Mush(P,s.F,W,16,f.on); f.arm=w('upper_arm','forearm')+hand; f.cap={}
        for sd,sg in (('L',1),('R',-1)):
            a,b=rg.P['upper_arm.'+sd],rg.P['forearm.'+sd]; u=nrm(b-a); L=np.linalg.norm(b-a); q=P-a; t=q@u; r=q-t[:,None]*u; rr=np.linalg.norm(r,axis=1); side=P[:,0]*sg>0; fw=nrm(np.array([0,0,1])-u*u[2]); f.cap[sd]=(a,u,L,np.array([np.percentile(rr[(np.abs(t-x*L)<.02)&side&(W[:,f.ix('upper_arm.'+sd)]>.6)],60) for x in (.35,.5,.65,.8,.95)])); cs=(r@fw)/np.maximum(rr,1e-6); f.cap[sd]+=(np.exp(-((t/L-.62)/.24)**2)*sm(.1,.9,cs)*side*(W[:,f.ix('upper_arm.'+sd)]>.5),np.exp(-((t/L-.55)/.26)**2)*sm(.1,.9,-cs)*side*(W[:,f.ix('upper_arm.'+sd)]>.5))
    def __call__(f,M_):
        s=f.s; X=lbs(s.P,s.W,M_); X2=X*.45+dqs(s.P,s.W,M_)*.55; on=f.on[:,None]; X3=X*(1-on)+X2*on; Y=f.mush(X3,M_); N=None
        for sd in 'LR':
            a,u,L,rad,bi,tr=f.cap[sd]; A=M_[f.ix('upper_arm.'+sd)]; B=M_[f.ix('forearm.'+sd)]; fl=np.degrees((R.from_matrix(A[:3,:3]).inv()*R.from_matrix(B[:3,:3])).magnitude()); k=sm(20,120,fl); nw=np.einsum('ij,kj->ki',A[:3,:3],f.n); Y+=nw*((.011*bi-.003*tr)*k)[:,None]
            o=A[:3,:3]@a+A[:3,3]; v=A[:3,:3]@u; q=Y-o; t=np.clip(q@v,.3*L,1.05*L); r=q-t[:,None]*v; rr=np.linalg.norm(r,axis=1); ov=(np.interp(t/L,(.35,.5,.65,.8,.95),rad)*.97-rr).clip(0,.03)*(1-sm(.0,.25,f.arm))*f.on*sm(.3*L,.5*L,q@v); Y+=r/np.maximum(rr,1e-6)[:,None]*ov[:,None]
        D=inv_lbs(Y,s.W,M_)-s.P; l=np.linalg.norm(D,axis=1,keepdims=True); return D*(.055*np.tanh(l/.055)/np.maximum(l,1e-9))
def stubble(g,sc,r,n=2600):
    """a day of beard: short single hairs over the lip, on the chin and along the jaw"""
    L=FC.lm(g); F=sc.F; T=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); c=g[T].mean(1); ar=np.linalg.norm(np.cross(g[T[:,1]]-g[T[:,0]],g[T[:,2]]-g[T[:,0]]),axis=1); mid=lambda *i: L[list(i)].mean(0); d3=lambda P,a,b: np.exp(-(((P-a)/b)**2).sum(-1)); z=lambda P: (1.0*d3(P,L[8]+[0,.008,0],[.030,.020,.05])+1.1*d3(P,mid(33,51)+[0,-.001,0],[.022,.0065,.03])+.35*sum(d3(P,mid(a,b),[.018,.018,.05]) for a,b in ((5,6),(10,11)))+.35*d3(P,L[8]-[0,.022,.025],[.040,.018,.04])); k=r.choice(len(T),n*6,p=ar*z(c)/(ar*z(c)).sum()); u=r.random((n*6,2)); f=u.sum(1)>1; u[f]=1-u[f]; w=np.c_[1-u.sum(1),u]; P=(g[T[k]]*w[...,None]).sum(1); lips=cKDTree(g[(GM.G['upper_lip']+GM.G['lower_lip'])>.5]).query(P)[0]>.0022; P=P[lips][:n]; h,N,_=sc.near(P); d=nrm_(np.array([0,-1.,.12])-N*(N@np.array([0,-1.,.12]))[:,None]+N*.75+r.normal(0,.22,P.shape)); l=r.uniform(.0004,.0011,len(P)); t=np.linspace(0,1,3)[None,:,None]; return P[:,None]-N[:,None]*.0001+d[:,None]*t*l[:,None,None]
# ------------------------------------------------------------------ little things
def tube(c,rad,k=8,close=False):
    """round cord along c"""
    d=nrm_(np.gradient(c,axis=0)); u=nrm_(np.cross(d,[.3,.2,1.])); v=np.cross(d,u); a=np.arange(k)/k*2*np.pi; rad=np.broadcast_to(rad,len(c)); P=c[:,None]+(u[:,None]*np.cos(a)[None,:,None]+v[:,None]*np.sin(a)[None,:,None])*rad[:,None,None]; I=np.arange(len(c)*k).reshape(-1,k); J=np.roll(I,-1,1); return P.reshape(-1,3),np.stack([I[:-1],I[1:],J[1:],J[:-1]],-1).reshape(-1,4)
def necklace(s):
    """thin gold chain that lies on the skin, small pendant. -> points, quads, number of the link of each point, centres"""
    class c_: pass
    c=c_(); c.s=s; S_,F2,_=C.subdivide(s.F[:s.nF[0]],s.nb); P=np.r_[S_@s.P[:s.nb],s.P[s.nb:]]; T=np.r_[F2[:,[0,1,2]],F2[:,[0,2,3]]]; Nn=tnorm(P[:S_.shape[0]],T); Ng=f_n=tnorm(s.P,np.r_[s.F[:,:3],s.F[s.F[:,3]>=0][:,[0,2,3]]])[s.nb:]; N=np.r_[Nn,Ng]; k=(np.linalg.norm(P-s.o,axis=1)<.22)&(np.abs(P[:,0])<.14); P,N=P[k],N[k]; az=np.arctan2(P[:,0],P[:,2]-s.o[2]); A=np.linspace(-np.pi,np.pi,181)[:-1]; rg=s.rig.P; yb=rg['neck'][1]+.012; yf=rg['neck'][1]-.062; K=[]   # a loop on a tilted surface: nape, over the shoulders close to the neck, down to the collarbones
    lev=lambda a: yb+(yf-yb)*(.5+.5*np.cos(a))**1.35; rad=np.hypot(P[:,0],P[:,2]-s.o[2])
    for a in A: d=np.hypot(P[:,1]-lev(a),np.abs(np.angle(np.exp(1j*(az-a))))*.09)+(rad>.16)*1.; j=np.argsort(d)[:10]; w=np.exp(-(d[j]/.006)**2)+1e-9; K.append((P[j]*w[:,None]).sum(0)/w.sum())
    K=np.array(K)
    for _ in range(14): K=.5*K+.25*(np.roll(K,1,0)+np.roll(K,-1,0))
    kd=cKDTree(P); d,j=kd.query(K,k=6); w=1/(d**2+1e-7); w/=w.sum(1,keepdims=True); n=nrm_((N[j]*w[...,None]).sum(1)); h=((K-(P[j]*w[...,None]).sum(1))*n).sum(1); K=K+n*(.0010-h)[:,None]; K=np.r_[K,K[:1]]; n=np.r_[n,n[:1]]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))]; m=int(L[-1]/.0021); u=np.linspace(0,L[-1],m+1)[:-1]; ce=np.stack([np.interp(u,L,K[:,q]) for q in range(3)],1); nn=nrm_(np.stack([np.interp(u,L,n[:,q]) for q in range(3)],1)); d=nrm_(np.roll(ce,-1,0)-np.roll(ce,1,0)); V=[];F=[];own=[]; a=np.arange(10)/10*2*np.pi; b=np.arange(6)/6*2*np.pi; I=np.arange(60).reshape(10,6); q0=np.stack([I,np.roll(I,-1,0),np.roll(np.roll(I,-1,0),-1,1),np.roll(I,-1,1)],-1).reshape(-1,4)
    for i in range(m):
        e=np.cross(nn[i],d[i]); th=np.radians(45 if i%2 else -45); w1=e*np.cos(th)+nn[i]*np.sin(th); w2=np.cross(d[i],w1); c0=d[i][None]*(np.cos(a)*.00150)[:,None]+w1[None]*(np.sin(a)*.00095)[:,None]; o=nrm_(d[i][None]*np.cos(a)[:,None]*.95+w1[None]*np.sin(a)[:,None]*1.5); V.append((ce[i]+c0[:,None]+(o[:,None]*np.cos(b)[None,:,None]+w2*np.sin(b)[None,:,None])*.00034).reshape(-1,3)); F.append(q0+60*i); own+= [i]*60
    f=np.argmin(np.abs(np.angle(np.exp(1j*(np.interp(u,L,np.linspace(-np.pi,np.pi,len(L))))))));p0=ce[f]; dn=nrm(np.array([0,-1.,0])-nn[f]*(-nn[f][1])); rt=np.cross(dn,nn[f]); n0=60*m                              # pendant: small rounded ingot with a bail
    aa=np.linspace(0,2*np.pi,29)[:-1]; bb=np.linspace(-np.pi/2,np.pi/2,15); sp=lambda x,p: np.sign(x)*np.abs(x)**p; G=np.stack([sp(np.cos(aa)[None],.75)*sp(np.cos(bb)[:,None],.55)*.0046,sp(np.sin(aa)[None],.75)*sp(np.cos(bb)[:,None],.55)*.0026,np.repeat(sp(np.sin(bb),.8)[:,None]*.0056,28,1)],-1); G*=1+.045*np.cos(aa*7)[None,:,None]*[1,1,0]; cp=p0+dn*.0098+nn[f]*.0022; V.append((cp+G[...,:1]*rt+G[...,1:2]*nn[f]+G[...,2:]*dn).reshape(-1,3)); I=np.arange(15*28).reshape(15,28); J=np.roll(I,-1,1); F.append(np.stack([I[:-1],I[1:],J[1:],J[:-1]],-1).reshape(-1,4)+n0); own+=[f]*(15*28); n0+=15*28; c0=p0+dn*.0022; V.append((c0+((rt*.0 +dn)[None]*np.cos(a)[:,None]*.0028+nn[f][None]*np.sin(a)[:,None]*.0020)[:,None]+(nrm_(dn[None]*np.cos(a)[:,None]+nn[f][None]*np.sin(a)[:,None])[:,None]*np.cos(b)[None,:,None]+rt*np.sin(b)[None,:,None]*1.8)*.00055).reshape(-1,3)); F.append(q0+n0); own+=[f]*60
    V=np.concatenate(V); F=np.concatenate(F); return V,F,np.array(own),ce
def satin(pre,X,Y,info,band,px,back,seed=5):
    """navy satin: fine weave, seams, gathers that run down from the waist"""
    r=np.random.default_rng(seed); S=X.shape; n1,n2,n3=WV.noise(S,.09/px,r),WV.noise(S,.012/px,r),WV.noise(S,.0010/px,r); wy,cr=info['wy'],info['cr']; A=np.abs(X); d0,s0=WV.dist(A,Y,info['outer']); d9,s9=WV.dist(A,Y,info['inner']); d8,s8=WV.dist(A,Y,info['hemline']); b=sm(wy-band-.002,wy-band+.002,Y)
    ph=X/.0088+.55*WV.noise(S,.010/px,r)*.35+.25*n2*.3; fold=np.sin(2*np.pi*ph); fade=np.where(Y>wy-band,1.,np.exp(-np.clip(wy-band-Y,0,1)/.030)); dr=np.sin(2*np.pi*(X/.034+.9*WV.noise(S,.060/px,r)*.5+.12*Y/.1)); h=.40*fold*fade*(1-.25*b)+.5*dr*np.exp(-np.clip(wy-band-Y,0,2)/.20)*(1-b)+.010*n3+.02*n2+.05*n1; col=np.array([.0125,.0145,.036])[None,None]*(1+.05*n1+.03*n2+.05*n3)[...,None]; col=col*(1+.14*fold*fade)[...,None]
    for z in (.006,band/2,band-.006): d=np.abs(Y-(wy-z)); h-=.45*np.exp(-(d/.0010)**2)*(1+.0*fold); t=WV.stitch(d,X,0,.0030,.0004); h+=.12*t
    d=np.abs(Y-(wy-band)); h-=.5*np.exp(-(d/.0012)**2); col=col*(1-.35*np.exp(-(d/.0012)**2))[...,None]
    for d,s_,dp in ((d0,s0,1.),(d9,s9,.8)): h-=.45*dp*np.exp(-(d/.0009)**2); h+=.16*np.exp(-((d-.005)/.005)**2)*(1+.5*np.sin(s_*420+2*n2)); col=col*(1-.30*np.exp(-(d/.0009)**2))[...,None]
    t=WV.stitch(d8,s8,.020,.0030,.0004); h+=.12*t-.35*np.exp(-((d8-.0205)/.001)**2); P=[[.215,wy-.21],[.165,wy-.055]]; d,s_=WV.dist(A,Y,P) if not back else (np.full(S,9.),0); h-=.6*np.exp(-(d/.0011)**2); col=col*(1-.3*np.exp(-(d/.0011)**2))[...,None]; WV.finish(pre,col,h,.56+.02*n2+.03*n3+.02*n1,px,1.)
# ------------------------------------------------------------------ everything into one file
def shorten(q,cut):
    """takes the lowest part of the legs off along a clean line. -> trousers, matrix for everything that lives on their points"""
    from scipy.sparse import csr_matrix as csr
    def clip(y,T):
        lo=y<cut; n=len(y); E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); E=np.r_[E,E[:,::-1]]; E=E[lo[E[:,0]]&~lo[E[:,1]]]; i=np.arange(n); j=i.copy(); w=np.ones(n); o=np.argsort(y[E[:,0]]-y[E[:,1]])[::-1]
        for a,b in E[o]: j[a]=b
        k=j!=i; w[k]=(cut-y[j[k]])/(y[i[k]]-y[j[k]]); return csr((np.r_[w,1-w],(np.r_[i,i],np.r_[i,j])),(n,n)),lo
    hv=np.zeros(len(q['x'])); hv[q['inv']]=q['UV'][:,1]; M_,lo=clip(hv,q['T']); Mu,_=clip(hv[q['inv']],q['Tu']); keep=~lo[q['T']].all(1); q=dict(q); q['T'],q['Tu']=q['T'][keep],q['Tu'][keep]; q['UV']=Mu@q['UV']; q['W']=M_@q['W']; return q,M_
def pca(r_,P0,reg,Ks,names,stride):
    """frames -> shapes. r_: {clip: (frames, n, 3)}"""
    A=np.concatenate([r_[n][::stride(len(r_[n]))] for n in names]); mean=A.mean(0); A=A-mean; BS=[]
    for w,K in zip(reg,Ks): i=np.where(w>1e-3)[0]; X=(A[:,i]*w[i,None]).reshape(len(A),-1); _,U_=np.linalg.eigh(X@X.T); U_=U_[:,::-1][:,:min(K,len(A))]; B=U_.T@X; B/=np.maximum(np.linalg.norm(B,axis=1,keepdims=True),1e-9); BS.append((i,w[i,None],B))
    wt={n:np.concatenate([((r_[n]-mean)[:,i]*w).reshape(len(r_[n]),-1)@B.T for i,w,B in BS],1) for n in names}; sc=np.maximum(np.max([np.abs(w).max(0) for w in wt.values()],0),1e-6); D=[];k=0
    for i,_,B in BS:
        for v_ in B: d=np.zeros_like(P0); d[i]=(v_*sc[k]).reshape(-1,3); D.append(d); k+=1
    return mean,D,{n:w/sc for n,w in wt.items()}
def speech(T,tf,seed=3):
    """mouth shapes for talking: syllables with changing vowels, lifted brows on the stressed ones"""
    r=np.random.default_rng(seed); w={k:np.zeros(len(tf)) for k in ('jaw','wide','pucker','smile','brow_up','squint')}; t=.12
    while t<T-.30:
        for _ in range(r.integers(3,7)):
            if t>T-.28: break
            d=r.uniform(.12,.21); g=np.exp(-((tf-t-d/2)/(d*.42))**2); v=r.integers(4); a=r.uniform(.45,1.); w['jaw']=np.maximum(w['jaw'],g*a*(.62,.34,.30,.46)[v]); g2=np.exp(-((tf-t-d/2)/(d*.62))**2); w['wide']=np.maximum(w['wide'],g2*a*(.15,.75,.0,.40)[v]); w['pucker']=np.maximum(w['pucker'],g2*a*(.05,.0,.70,.10)[v]); t+=d
            if r.random()<.22: w['brow_up']=np.maximum(w['brow_up'],r.uniform(.25,.6)*np.exp(-((tf-t)/.22)**2))
        t+=r.uniform(.10,.30); w['squint']=np.maximum(w['squint'],.35*np.exp(-((tf-t)/.3)**2)); w['smile']=np.maximum(w['smile'],r.uniform(.05,.25)*np.exp(-((tf-t)/.35)**2))
    e=sm(0,.15,tf)*(1-sm(T-.2,T-.02,tf)); return {k:v*e for k,v in w.items()}
def merge(o,a,b,w0):
    """head and torso as one mesh with two materials: light passes through the neck without a border"""
    A,B=o.g['meshes'][a],o.g['meshes'][b]; p,q=A['primitives'][0],B['primitives'][0]; z=[]
    for x in (p,q): o.g['accessors'].append({'componentType':5126,'count':o.g['accessors'][x['attributes']['POSITION']]['count'],'type':'VEC3','min':[0.,0.,0.],'max':[0.,0.,0.]}); z.append(len(o.g['accessors'])-1)
    na,nb_=len(p['targets']),len(q['targets']); p['targets']=p['targets']+[{'POSITION':z[0],'NORMAL':z[0]}]*nb_; q['targets']=[{'POSITION':z[1],'NORMAL':z[1]}]*na+q['targets']; A['primitives']=[p,q]; A['extras']={'targetNames':A['extras']['targetNames']+B['extras']['targetNames']}; A['weights']=[0.]*na+[float(x) for x in (w0 if w0 is not None else np.zeros(nb_))]; o.g['meshes'].pop(b) if b==len(o.g['meshes'])-1 else None; return a
def main(only=None,S=4096):
    t0=time.time(); s=skin(); rig,G=s.rig,s.G; idle=Clip(rig,G,'idle'); o=Out(); N0=G.N; g=s.g; r=np.random.default_rng(1); nmz=rig.names
    keep=[i for i,n in enumerate(N0) if 'mesh' not in n]; ni={i:k for k,i in enumerate(keep)}
    for i in keep:
        n=N0[i]; q={'name':n['name']}; ch=[ni[c] for c in n.get('children',[]) if c in ni]
        if ch: q['children']=ch
        T=G.T[i].copy()
        if n['name'] in nmz: T=idle.place(G.T[i])-[0,0,rig.P['hips'][2]-G.T[i][2]] if n['name']=='hips' else rig.off[n['name']]; q['rotation']=[float(x) for x in idle.quat(n['name'],0.)]
        elif n['name']=='rig': T=np.array([0,0,rig.P['hips'][2]-G.T[G.idx['hips']][2]])
        elif 'rotation' in n: q['rotation']=n['rotation']
        q['translation']=[float(x) for x in T]
        if 'scale' in n: q['scale']=n['scale']
        o.g['nodes'].append(q)
    nid={n['name']:k for k,n in enumerate(o.g['nodes'])}; o.g['scenes']=[{'nodes':[ni[i] for i in G.g['scenes'][0]['nodes'] if i in ni]}]; ib=[]
    for n in nmz: m=np.eye(4); m[:3,:3]=rig.W[n].as_matrix(); m[:3,3]=rig.P[n]; ib.append(np.linalg.inv(m).T)
    o.g['skins'].append({'joints':[nid[n] for n in nmz],'inverseBindMatrices':o.acc(np.array(ib).reshape(-1,16).astype('f4'),'MAT4')}); J=np.arange(len(nmz)); root=o.g['scenes'][0]['nodes']
    def add(name,mesh): o.g['nodes'].append({'name':name,'mesh':mesh,'skin':0}); root.append(len(o.g['nodes'])-1); return len(o.g['nodes'])-1
    names=[a['name'] for a in G.g['animations'] if (not only or a['name'] in only)]
    # ---- pictures: a smaller set for the GLB
    def pics(pre,size,jn,cs=None,q_=93):
        c=cv2.imread(pre+'_col.png'); cs=min(cs or size,c.shape[0]); c=cv2.resize(c,(cs,cs),interpolation=cv2.INTER_AREA) if c.shape[0]!=cs else c; cv2.imwrite(pre+'_c.jpg',c,[1,q_]); h=cv2.imread(pre+'_h.png',-1).astype('f4')/65535; h=cv2.resize(h,(size,size),interpolation=cv2.INTER_AREA) if h.shape[0]!=size else h; gy,gx=np.gradient(h); N=np.stack([-gx,gy,np.full_like(h,jn*1000/size)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); Image.fromarray(((N*.5+.5)*255).astype('u1')).save(pre+'_n.jpg',quality=86); q=cv2.resize(cv2.imread(pre+'_r.png',0),(1024,1024),interpolation=cv2.INTER_AREA); Image.fromarray(np.dstack([np.full_like(q,255),q,q*0])).save(pre+'_rm.jpg',quality=88)
    pre,pb=OUT+'t',OUT+'tb'; pics(pre,S,.62); pics(pb,S,1.62/8,2*S,90); EYE=pre+'_eye.png'; os.path.exists(EYE) or LK.eyetex(EYE)
    # ---- face
    import facefix as FX; g=FX.teeth(g); mo={k:FX.morph(k,g)*(1-s.neckt)[:,None] for k in EN}; fn=[]; F=GM.QF; sk=GM.G['skin']>.5; ext=GM.G['skin_exterior']>.5; kall=sk[F].all(1)&(~ext)[F].any(1); kin=kall&(GM.G['eye_sockets']>.5)[F].any(1); kdk=kall&~kin; kq=np.where(ext[F].all(1))[0]; key={tuple(q):i for i,q in zip(kq,F[kq])}; Fh=np.r_[s.gs,F[kin]]; Uh=np.r_[np.array([GM.QUV[key[tuple(q)]] for q in s.gs]),GM.QUV[kin]]; allF=np.r_[s.F[:,:3],s.F[s.F[:,3]>=0][:,[0,2,3]]]; NA=tnorm(s.P,allF); n0=HS.vnorm(g,Fh); n0[s.ug]=NA[s.nb:]; rim=np.isin(np.arange(len(g)),s.ug[s.lg-s.nb]); u=np.unique(Fh); mp=np.full(len(g),-1); mp[u]=np.arange(len(u)); nb0=HS.vnorm(g,Fh); ms=[]
    for k in EN: dn=HS.vnorm(g+mo[k],Fh)-nb0; dn[rim]=0; ms.append((mo[k][u],dn[u]))
    hm=(o.mesh('mh_body',g[u],mp[Fh],Uh,s.Wg[u],J,o.mat('skin',pre+'_c.jpg',rough=1.,spec=.5,normal=pre+'_n.jpg',nstr=1.,mr=pre+'_rm.jpg'),n0[u],ms,EN))
    def part(name,sel,mat,mor=True,UV=None):
        k=(sel>.5)[F].all(1); f=F[k]; u=np.unique(f); mp=np.full(len(g),-1); mp[u]=np.arange(len(u)); n=HS.vnorm(g,f); q=add(name,o.mesh(name,g[u],mp[f],GM.QUV[k] if UV is None else UV[f],s.Wg[u],J,mat,n[u],[(mo[e][u],0*mo[e][u]) for e in EN] if mor else None,EN if mor else None))
        if mor: fn.append(q)
    lin=FX.sock()[F].any(1)
    for nm_,kk,cl,em in (('inner',kdk&lin,FX.INNER,.05),('nostrils',kdk&~lin,FX.NOSTRIL,0)):
        f=F[kk]; u=np.unique(f); mp=np.full(len(g),-1); mp[u]=np.arange(len(u)); mt=o.mat(nm_,None,cl[:3],.45,two=True); o.g['materials'][mt].update({'emissiveFactor':[em*c_/cl[0] for c_ in cl[:3]]} if em else {}); fn.append(add(nm_,o.mesh(nm_,g[u],mp[f],GM.QUV[kk],s.Wg[u],J,mt,HS.vnorm(g,f)[u],[(mo[e][u],0*mo[e][u]) for e in EN],EN)))
    Image.open(EYE).save(pre+'_eye.jpg',quality=95); gg=GM.G; uv=np.zeros((len(g),2))
    for sd_ in ('left_eye','right_eye'): k=gg[sd_]>.5; inn=k&(gg['eye_interiors']>.5); pc=g[inn&(gg['pupils']>.5)].mean(0); c=g[k&(gg['eye_exteriors']>.5)].mean(0); ir=g[inn&(gg['irises']>.5)]; rad=np.linalg.norm(ir-pc,axis=1).max(); ax=HS.nz(pc-c); ux=HS.nz(np.cross([0,1,0],ax)); uy=np.cross(ax,ux); uv[k]=np.stack([(g[k]-pc)@ux,(g[k]-pc)@uy],1)/(rad*2)*.5+.5
    part('eyes',gg['eye_interiors'],o.mat('eye_white',pre+'_eye.jpg',rough=.5,spec=.0),False,uv); mc=o.mat('cornea',None,(.01,.01,.012),.02,'blend',spec=1.); o.g['materials'][mc]['pbrMetallicRoughness']['baseColorFactor'][3]=.10; part('cornea',gg['eye_exteriors'],mc,False); part('teeth',gg['teeth'],o.mat('teeth',None,(.68,.62,.53),.22,spec=.6)); part('gums',gg['gums'],o.mat('gums',None,(.42,.13,.12),.3)); part('tongue',gg['tongue'],o.mat('tongue',None,(.42,.15,.13),.4))
    def stick(P): F_=np.unique(F[ext[F].all(1)]); d,j=cKDTree(g[F_]).query(P,k=4); w=1/(d**2+1e-7); w/=w.sum(1,keepdims=True); j=F_[j]; return (s.Wg[j]*w[...,None]).sum(1),{k:(m[j]*w[...,None]).sum(1) for k,m in mo.items()}
    br=HS.brows(g,np.random.default_rng(3),620,1.5,False,1.1); la=HS.lashes(g,np.random.default_rng(4),False); film=dict(brows=br,lashes=la); sc=HS.Scalp(g,TH.LINE)
    for nm,P,w0,w1,c in (('brow_hairs',br,.00009,.00003,(.010,.008,.007)),('stubble',stubble(g,sc,np.random.default_rng(6)),.000045,.00003,(.012,.010,.009)),('lashes',la,.00009,.00002,(.006,.005,.005))):
        m_=P.shape[1]; w,d=stick(P[:,0]); rot={}
        for k in EN:
            dd=np.repeat(d[k][:,None],m_,1)
            if nm=='lashes': ec=np.stack([rig.P['eye.L'] if x>0 else rig.P['eye.R'] for x in P[:,0,0]]); a=P[:,0]-ec; b=a+d[k]; an=np.arctan2(-b[:,1],b[:,2])-np.arctan2(-a[:,1],a[:,2]); q=P-P[:,:1]; ca,sa=np.cos(an)[:,None],np.sin(an)[:,None]; y=q[...,1]*ca-q[...,2]*sa; z=q[...,1]*sa+q[...,2]*ca; dd=dd+np.stack([0*y,y-q[...,1],z-q[...,2]],-1)
            rot[k]=dd
        _,nn,_=sc.near(P); nn=nn if nm!='lashes' else np.tile([0,0,1.],P.shape[:2]+(1,)); Vr,Nr,Fr,Ur=ribbon(P,w0,w1,nn); fn.append(add(nm,o.mesh(nm,Vr,Fr,Ur,np.repeat(w,2*m_,0),J,o.mat(nm,None,c,.5,two=True,spec=.3),Nr,[(np.repeat(rot[k].reshape(-1,3),2,0),0*Nr) for k in EN],EN,vuv=True)))
    rm=HS.rim(g); tv=[];tf=[];b=0
    for nm_ in 'LR': K=HS.along(g[rm[nm_][1]],np.linspace(.02,.98,40)); f=HS.nz(K-rig.P['eye.'+nm_]); K=K+[0,.00012,0]+f*.0001; a=np.arange(8)/8*2*np.pi; P=K[:,None]+np.array([0,1,0])*np.cos(a)[None,:,None]*.00026+f[:,None]*np.sin(a)[None,:,None]*.00034; I=np.arange(320).reshape(40,8)+b; Q=np.roll(I,-1,1); tv.append(P.reshape(-1,3)); tf.append(np.stack([I[:-1],Q[:-1],Q[1:],I[1:]],-1).reshape(-1,4)); b+=320
    tv,tf=np.concatenate(tv),np.concatenate(tf); w,d=stick(tv); mt=o.mat('tear',None,(.9,.85,.82),.03,'blend',spec=1.); o.g['materials'][mt]['pbrMetallicRoughness']['baseColorFactor'][3]=.25; fn.append(add('tear_line',o.mesh('tear_line',tv,tf,np.zeros((len(tv),2)),w,J,mt,HS.vnorm(tv,tf),[(d[k],0*tv) for k in EN],EN,vuv=True)))
    # ---- hair strips
    H=np.load(OUT+'hair.npz'); P=H['P']; hd=np.eye(len(nmz))[nmz.index('head')]; film.update(hair=P,baby=H['baby'],head=rig.P['head']); st=OUT+'strand.png'; import hair as HR; os.path.exists(st) or HR.strand_texture(st); top=H['top']>.45; r=np.random.default_rng(7); kt=r.choice(np.where(top)[0],5200,replace=False); ks=r.choice(np.where(~top)[0],6800,replace=False); cs=128/800; Vs=[];b=0
    for k,w0,w1,jit in ((kt,.0036,.0014,.25),(ks,.0024,.0011,.10)):
        C_=P[k][:,::2]; c=sc.c; out=HS.nz((C_-c)*[1,.6,1]); out=HS.nz(out+r.normal(0,jit,(len(k),1,3))); Vr,Nr,Fr,Ur=ribbon(C_,w0,w1,out); cc=np.repeat(r.integers(0,6,len(k))*cs,2*C_.shape[1]); Vs.append((Vr,Nr,Fr+b,np.c_[cc+.004+Ur[:,0]*(cs-.008),Ur[:,1]*.98+.01])); b+=len(Vr)
    k=r.choice(len(P),2600,replace=False); B_=np.concatenate([P[k][:,::2],H['baby'][:,::2]]); _,nb_,_=sc.near(B_); Vr,Nr,Fr,Ur=ribbon(B_,.00012,.00005,nb_); Vs.append((Vr,Nr,Fr+b,np.c_[.972+.016*Ur[:,0],Ur[:,1]*.98+.01])); V_,N_,F_,U_=[np.concatenate(x) for x in zip(*Vs)]; add('hair',o.mesh('hair',V_,F_,U_,np.tile(hd,(len(V_),1)),J,o.mat('hair',st,(.014,.012,.012),.50,'mask',two=True,spec=.35),N_,vuv=True)); print('face, hair',round(time.time()-t0,1),flush=True)
    # ---- body skin with folds
    fl=Flesh(s); nbf,nh,nt=s.nF; Uat=np.load(OUT+'Uat.npy'); Fb=np.r_[s.F[:nbf],s.F[-nt:]]; Ub=np.r_[Uat[:nbf],Uat[-nt:]]; kf=~((s.P[np.maximum(Fb,0)][:,:,1]<rig.P['hips'][1]+.098-.062).all(1)&(s.W[np.maximum(Fb,0)][:,:,[i for i,n_ in enumerate(nmz) if n_.split('.')[0] in ('hips','spine','thigh')]].sum(2)>.6).all(1)); Fb,Ub=Fb[kf],Ub[kf]; u=np.unique(Fb); mp=np.full(len(s.P),-1); mp[u]=np.arange(len(u)); Fb=np.where(Fb>=0,mp[Fb],-1); res={}; tb={}
    for n in names: c=Clip(rig,G,n); m=max(int(round(c.T*FPS)),1); tb[n]=np.linspace(0,c.T,m+1); res[n]=np.stack([fl(c.pose(t)) for t in tb[n]])[:,u].astype('f4')
    P0=s.P[u]; lab=1/(1+np.exp(-P0[:,0]/.012)); ar=sm(.0,.5,fl.arm[u]); print('flesh',round(time.time()-t0,1),'max',{n:round(float(np.abs(x).max()),3) for n,x in res.items()},flush=True); stf=lambda n: 1 if n<40 else 2 if n<70 else 4; mean,D,wb=pca(res,P0,[ar*lab,ar*(1-lab),(1-ar)*lab,(1-ar)*(1-lab)],[17,17,15,15],names,stf); P1=P0+mean; tri=np.r_[Fb[:,:3],Fb[Fb[:,3]>=0][:,[0,2,3]]]; fx=lambda d: d; n1=NA[u]; e=np.linalg.norm(mean,axis=1)>1e-5; nq=tnorm(P1,tri); n1=np.where(e[:,None],nq,n1); md=[]
    edge=np.isin(u,np.r_[s.lg,s.lb])
    for d in D: dn=(tnorm(P1+d*.5,tri)-nq)*2; dn[edge]=0; md.append((d,dn))
    w0=wb['idle'][0] if 'idle' in wb else None; tm_=(o.mesh('mh_torso',P1,Fb,Ub,s.W[u],J,o.mat('skin_body',pb+'_c.jpg',rough=1.,spec=.5,normal=pb+'_n.jpg',nstr=1.,mr=pb+'_rm.jpg'),n1,md,[f'fold{k:02d}' for k in range(len(D))],w0)); body=merge(o,hm,tm_,w0); gb=add('mh_body',body); wi=[]; err=max(np.abs(res[n]-mean-np.tensordot(wb[n],np.array(D),1)).max() for n in names); print('skin shapes',len(D),'largest miss mm',round(err*1000,1),round(time.time()-t0,1),flush=True); del res
    # ---- necklace
    Vn,Fn,own,ce=necklace(s); d,j=cKDTree(s.P).query(ce,k=16); w=np.exp(-(d/.014)**2)+1e-9; w/=w.sum(1,keepdims=True); wn=(s.W[j]*w[...,None]).sum(1); mgold=o.mat('gold',None,(.95,.62,.24),.20,spec=.5); o.g['materials'][mgold]['pbrMetallicRoughness']['metallicFactor']=1.; add('necklace',o.mesh('necklace',Vn,Fn,np.zeros((len(Vn),2)),wn[own],J,mgold,tnorm(Vn,np.r_[Fn[:,:3],Fn[:,[0,2,3]]]),vuv=True))
    # ---- shoes
    sh=garment('shoes','shoes05',s.Vraw,s.fl,s.Wb); import sneaker as SN; A_=SN.pair(s,sh)
    for n_,k_,rg_ in (('shoes','upper',.58),('shoe_soles','sole',.62),('shoe_laces','laces',.75)): V_,F_,W_s=A_[k_]; add(n_,o.mesh(n_,V_,F_,np.zeros((len(V_),2)),W_s,J,o.mat(n_,None,SN.COL[k_],rg_,two=True,spec=.4),tnorm(V_,np.r_[F_[:,:3],F_[:,[0,2,3]]]),vuv=True))
    # ---- trousers
    q=pickle.load(open(OUT+'pants_rest.pkl','rb')); idM=idle.pose(0.); T=q['T']; B0=inv_lbs(q['x'],q['W'],idM); q,Mh=shorten(q,q['UV'][:,1].min()+float(os.environ.get('HEM',.004))); T=q['T']; B0=Mh@B0; np_=[n for n in names if os.path.exists(f'{OUT}pants_{n}.npz')]; rs={n:np.load(f'{OUT}pants_{n}.npz') for n in np_}; wy=q['info']['wy']; UVv=np.zeros((len(B0),2)); UVv[q['inv']]=q['UV']; hv=UVv[:,1]
    N=tnorm(B0,T); az=np.arctan2(B0[:,0],B0[:,2]-rig.P['hips'][2]); rr=np.hypot(B0[:,0],B0[:,2]-rig.P['hips'][2]); ruf=(.0019*np.sin(az*46+1.5*np.sin(az*5))+.0009*np.sin(az*83+2))*np.where(hv>wy-q['band'],.30,np.exp(-np.clip(wy-q['band']-hv,0,1)/.032)); adj=topo_smooth(np.c_[T,np.full(len(T),-1)],len(B0)); dn_=(wy-hv).clip(0); UV0=q['UV']; drape=.0040*(1+np.sin(az*13+1.1*np.sin(az*3)+6*dn_))*sm(.02,.09,dn_)*np.exp(-(dn_/.24)**2)+.0030*(1+np.sin(az*9+dn_*26+1.3))*np.exp(-((dn_-.50)/.13)**2)
    hug=sm(wy-.095,wy-.028,hv); fr_=np.zeros(len(B0),bool); fr_[q['inv'][:q['nf']]]=True; bk_=np.zeros(len(B0),bool); bk_[q['inv'][q['nf']:]]=True; k=hug>.001; Pb=s.P[:s.nb]; ar_=fl.arm[:s.nb]<.1; cz=rig.P['hips'][2]   # the band is laid round the waist again: even gathers, no folded layers
    sg_=np.sign(np.corrcoef(UVv[k&bk_&~fr_,0],B0[k&bk_&~fr_,0])[0,1]); sgf=np.sign(np.corrcoef(UVv[k&fr_&~bk_,0],B0[k&fr_&~bk_,0])[0,1]); top_=hv>wy-.03; xf=np.abs(UVv[top_&fr_,0]).max(); xb=np.abs(UVv[q['inv'][q['nf']:],0][UV0[q['nf']:,1]>wy-.03]).max() if 0 else xf
    side=fr_&bk_&k&(np.abs(UVv[:,0])>.5*xf); ts=np.median(np.abs(np.arctan2(B0[side,0],B0[side,2]-cz))); yc_,*_=np.linalg.lstsq(np.c_[np.ones(k.sum()),B0[k,2],hv[k],hv[k]**2],B0[k,1],rcond=None); i_=np.where(k)[0]; ux=np.zeros(len(B0)); uxb=np.zeros(len(B0)); ux[q['inv'][:q['nf']]]=UV0[:q['nf'],0]; uxb[q['inv'][q['nf']:]]=UV0[q['nf']:,0]; mxf=lambda y: np.interp(y,ly,lf_); mxb=lambda y: np.interp(y,ly,lb_); ly=np.linspace(wy-.10,wy,8); lf_=np.array([np.abs(ux[fr_&(np.abs(hv-y)<.012)]).max() for y in ly]); lb_=np.array([np.abs(uxb[bk_&(np.abs(hv-y)<.012)]).max() for y in ly])
    th=np.where(fr_,sgf*ux/mxf(hv)*ts,0.); tk_=sg_*uxb/mxb(hv); th=np.where(fr_,th,np.where(tk_<0,-1.,1.)*(np.pi-np.abs(tk_)*(np.pi-ts))); th=np.where(np.abs(th)<1e-9,1e-9,th); Y_=np.c_[np.ones(len(B0)),B0[:,2],hv,hv**2]@yc_; aB=np.arctan2(Pb[:,0],Pb[:,2]-cz); rB=np.hypot(Pb[:,0],Pb[:,2]-cz); gt=np.linspace(-np.pi,np.pi,73)[:-1]; gy=np.linspace(Y_[k].min()-.01,Y_[k].max()+.01,9); RR_=np.zeros((9,72))
    for a_,y in enumerate(gy):
        for b_,t_ in enumerate(gt): m_=ar_&(np.abs(Pb[:,1]-y)<.014)&(np.abs(np.angle(np.exp(1j*(aB-t_))))<.09); RR_[a_,b_]=np.percentile(rB[m_],62) if m_.any() else np.nan
        v_=RR_[a_]; ok_=~np.isnan(v_); v_=np.interp(np.arange(72),np.where(ok_)[0],v_[ok_]); RR_[a_]=np.maximum(v_,(np.roll(v_,2)+np.roll(v_,-2)+np.roll(v_,4)+np.roll(v_,-4))/4)
    from scipy.ndimage import map_coordinates as mc; rt=mc(np.c_[RR_,RR_[:,:1]],[np.clip((Y_-gy[0])/(gy[1]-gy[0]),0,8),(th+np.pi)/(2*np.pi)*72],order=1,mode='nearest')+.0026+.03*(wy-.03-hv).clip(0); tgt=np.c_[rt*np.sin(th),Y_,cz+rt*np.cos(th)]; B0=B0*(1-hug[:,None])+tgt*hug[:,None]; dw_,jw_=cKDTree(Pb).query(B0,k=12); ww_=np.exp(-(dw_/.02)**2)+1e-9; ww_/=ww_.sum(1,keepdims=True); hw_=sm(wy-.14,wy-.05,hv)[:,None]; q['W']=q['W']*(1-hw_)+(s.W[:s.nb][jw_]*ww_[...,None]).sum(1)*hw_; print('band',round(ts,2),sgf,sg_,'moved mm',round(1000*np.linalg.norm(tgt-B0,axis=1)[hug>.9].max(),1))
    sw_=sm(.62,.90,np.abs(UVv[:,0])/np.maximum(np.interp(hv,np.linspace(hv.min(),wy,40),[np.abs(UVv[np.abs(hv-y)<.02,0]).max() for y in np.linspace(hv.min(),wy,40)]),1e-3))*(1-sm(wy-.085,wy-.045,hv))      # the outer seam hangs without puckers
    for _ in range(40): B0=B0+(.6*sw_)[:,None]*(adj@B0-B0)*[1,0,1]
    N=tnorm(B0,T); B0=B0+N*(ruf+drape)[:,None]
    Lp=loops_of(T); tr=Trim(T,B0,{}); tri=np.r_[T,tr.F[:,[0,1,2]],tr.F[:,[0,2,3]]]; Wf=np.r_[q['W'],q['W'][tr.own]]; Fq=np.r_[np.c_[T,np.full(len(T),-1)],tr.F]; whole=lambda X: tr(X,tnorm(X,T)); base=whole(B0); lim=lambda z: (lambda h: .10+(.004-.10)*h)(sm(wy-.13,wy-.03,hv)); R_={}
    for n in np_: z=rs[n]['p']; z=np.stack([Mh@v for v in z]); l=np.linalg.norm(z,axis=2); L_=lim(0); z=z*(L_*np.tanh(l/L_)/np.maximum(l,1e-9))[...,None]; R_[n]=np.stack([whole(B0+x)-base for x in z]).astype('f4')
    lab=1/(1+np.exp(-base[:,0]/.015)); lo=sm(rig.P['shin.L'][1]+.12,rig.P['shin.L'][1]-.02,base[:,1]); mean,D,wp=pca(R_,base,[lab*lo,(1-lab)*lo,lab*(1-lo),(1-lab)*(1-lo)],[16,16,16,16],np_,stf); P=base+mean; n0=tnorm(P,tri); md=[(d,(tnorm(P+d*.5,tri)-n0)*2) for d in D]; mn=[f'fold{k:02d}' for k in range(len(D))]; w0=wp['idle'][0] if 'idle' in wp else None
    UV=q['UV']; Tu=q['Tu']; nf=q['nf']; lo_,hi_=UV.min(0)-.012,UV.max(0)+.012; w_,h_=hi_-lo_; size=max(2*w_,h_); uvn=UV-lo_; uvn[nf:,0]+=w_; uvn/=size; px=size/S; tx=OUT+'satin'
    if not os.path.exists(tx+'.jpg') or os.environ.get('SATIN'):
        ue=UV[:nf]; lp_=loops_of(Tu[(Tu<nf).all(1)])[0]; e=ue[lp_]; e=e[e[:,0]>=-1e-6]; cr=q['info']['cr']; hy=e[:,1].min(); near=lambda y,f_: f_(e[np.abs(e[:,1]-y)<.014][:,0]); inn=np.array([[near(y,np.min),y] for y in np.linspace(hy+.02,cr-.01,24)]); ot=np.array([[near(y,np.max),y] for y in np.linspace(hy+.02,wy-.01,40)]); hl=e[e[:,1]<hy+.045]; hl=hl[np.argsort(hl[:,0])]; info=dict(wy=wy,cr=cr,outer=ot,inner=np.r_[inn,[[0,cr]]],hemline=[hl[0],hl[-1]]); half=int(np.ceil(w_/px)); yy,xx=np.mgrid[:S,:half]; X=(xx+.5)*px+lo_[0]; Y=(S-yy-.5)*px+lo_[1]; satin(tx+'_A',X.astype('f4'),Y.astype('f4'),info,q['band'],px,False); satin(tx+'_B',X.astype('f4'),Y.astype('f4'),info,q['band'],px,True,6)
        for sf in ('','_n','_r'): a=[np.asarray(Image.open(f'{tx}_{z}{sf}.jpg')) for z in 'AB']; a=np.concatenate(a,1); k=S if sf!='_r' else S//4; a=a[:k,:k] if a.shape[1]>=k else np.pad(a,((0,0),(0,k-a.shape[1]),(0,0)),'edge'); Image.fromarray(a).save(f'{tx}{sf}.jpg',quality=90)
    nT=len(T); UVc=np.zeros((len(Fq),4,2)); UVc[:nT,:3]=uvn[Tu]; e_=nT; first=np.full(len(B0),-1); first[q['inv'][::-1]]=np.arange(len(UV))[::-1]
    for l,(rw,_) in zip(tr.L,tr.rows):
        for _ in rw: m=len(l); f1=uvn[first[l]]; f2=uvn[first[np.roll(l,-1)]]; jp=np.linalg.norm(f1-f2,axis=1)>.05; f2[jp]=f1[jp]+1e-4; UVc[e_:e_+m]=np.stack([f2,f1,f1,f2],1); e_+=m
    gp=add('outfit_pants',o.mesh('outfit_pants',P,Fq,UVc,Wf,J,o.mat('satin',tx+'.jpg',rough=1.,normal=tx+'_n.jpg',nstr=1.,mr=tx+'_r.jpg',spec=.5,sheen=((.02,.022,.04),.35),two=True),n0,md,mn,w0)); wi.append((gp,wp,{n:rs[n]['t'] for n in np_}))
    # drawstring: two cords and a knot, they ride on the trousers
    fr=np.where((B0[:,2]>rig.P['hips'][2])&(np.abs(B0[:,0])<.05))[0]; kd=cKDTree(P[:len(B0)]); yb=P[fr][np.abs(hv[fr]-(wy-q['band']*.5)).argmin(),1]; cv_=[]; rn=np.random.default_rng(2)
    def onp(x,y,h): i=fr[np.argmin(np.hypot(P[fr,0]-x,P[fr,1]-y))]; d,j=kd.query(P[i]*[0,0,1]+[x,y,0],k=8); w=1/(d**2+1e-6); w/=w.sum(); return (P[j]*w[:,None]).sum(0)*[0,0,1]+[x,y,0]+nrm((n0[j]*w[:,None]).sum(0))*h
    for sg,L in ((1,.135),(-1,.160)): t=np.linspace(0,1,40); xs=sg*(.010-.006*np.exp(-(t/.06)**2)+.016*t+.004*np.sin(t*5+sg)); ys=yb-.004-L*t; K=np.array([onp(x,y,.0036) for x,y in zip(xs,ys)]); K[0]=onp(sg*.012,yb,.0005); K[1:-1]=.5*K[1:-1]+.25*(K[2:]+K[:-2]); cv_.append(tube(K,np.r_[np.full(36,.0021),[.0021,.0029,.0029,.0018]]))
    for sg in (1,-1): t=np.linspace(0,1,30); lp=np.stack([sg*(.030*np.sin(np.pi*t)**.8),yb-.006-.020*np.sin(np.pi*t)*t*1.4+.004*np.sin(2*np.pi*t),0*t],1); cv_.append(tube(np.array([onp(a,b_,.0045) for a,b_,_ in lp]),.0020))
    a=np.linspace(0,2*np.pi,14); kc=onp(0,yb-.006,.006); cv_.append(tube(np.stack([kc[0]+.0042*np.cos(a),kc[1]+.0042*np.sin(a),kc[2]+.0012*np.cos(2*a)],1),.0024)); Vc=np.concatenate([v for v,_ in cv_]); off=np.cumsum([0]+[len(v) for v,_ in cv_]); Fc=np.concatenate([f+k for (_,f),k in zip(cv_,off)]); d,j=kd.query(Vc,k=12); w=np.exp(-(d/.010)**2)+1e-9; w/=w.sum(1,keepdims=True); mix=lambda a: (a[j]*w[...,None]).sum(1); tc=np.r_[Fc[:,:3],Fc[:,[0,2,3]]]; gc=add('drawstring',o.mesh('drawstring',Vc,Fc,np.zeros((len(Vc),2)),mix(Wf),J,o.mat('cord',None,(.010,.010,.013),.75,spec=.3),tnorm(Vc,tc),[(mix(d_),0*Vc) for d_,_ in md],mn,w0,vuv=True)); wi.append((gc,wp,{n:rs[n]['t'] for n in np_})); print('trousers',len(D),round(time.time()-t0,1),flush=True)
    # ---- clips
    K=len(EN); ix=EN.index; rr_=np.random.default_rng(11)
    for a in G.g['animations']:
        n=a['name']
        if n not in names: continue
        c=Clip(rig,G,n); L=[(nid[b],'rotation',v[0],v[1]) for b,v in c.rot.items() if b.split('.')[0] not in ('lid','jaw')]; low=lambda x: min(lbs(sh['P'],sh['W'],c.pose(x))[:,1].min(),0.); 
        if c.tr: z=c.place(c.tr[1]); lf=np.array([-low(x) if n in FLOOR else 0. for x in c.tr[0]]).clip(0,.06); z[:,1]+=np.convolve(np.pad(lf,3,'wrap' if n in ('walk_real','jog_real','run_real','sprint_real') else 'edge'),np.ones(7)/7,'valid'); z[:,2]-=rig.P['hips'][2]-c.z0; L.append((nid['hips'],'translation',c.tr[0],z))
        tf=np.linspace(0,c.T,max(int(c.T*30),2)+1); w=np.zeros((len(tf),K)); ow=c.c.get(('mh_body','weights'))
        if ow is not None: q_=ow[1].reshape(len(ow[0]),-1); w[:,:4]=np.stack([np.interp(tf,ow[0],q_[:,k]) for k in range(4)],1)
        ang=lambda b: np.array([np.degrees((R.from_quat(c.dq[b]).inv()*R.from_quat(c.quat(b,t))).as_rotvec()[0]) for t in tf]); w[:,ix('blink')]=np.clip(-ang('lid.L')/31.,0,1)*(1-.55*np.clip(w[:,0]+w[:,1],0,1)); w[:,ix('jaw')]=np.clip(ang('jaw')/17.,0,1.1)
        if n in ('talk','phone'):
            sp=speech(c.T,tf,3 if n=='talk' else 8); w[:,ix('jaw')]=0
            for k,v in sp.items(): w[:,ix(k)]=np.maximum(w[:,ix(k)],v*(1. if n=='talk' else .8))
        if n=='shout': w[:,ix('wide')]=.5*w[:,ix('jaw')]; w[:,ix('squint')]=.5*w[:,ix('jaw')]
        if n in ('smile','laugh'): w[:,ix('squint')]=np.maximum(w[:,ix('squint')],.7*w[:,0])
        if n in ('shock','surprised','panic_look'): w[:,ix('brow_up')]=.6*w[:,3]
        if n in ('run_real','sprint_real','sprint','jog_real','run_turn','run_stop_real'): w[:,ix('jaw')]=np.maximum(w[:,ix('jaw')],.16+.05*np.sin(2*np.pi*tf/c.T)); w[:,ix('squint')]=.25
        if n in ('idle','think','sit_idle','arms_crossed','turn_head'):
            e=np.sin(np.pi*tf/c.T)**.5; w[:,ix('brow_up')]+=.14*e*np.exp(-((tf-c.T*.55)/.35)**2); w[:,ix('smile')]+=.07*e*(.5+.5*np.sin(tf*1.7)); w[:,ix('squint')]+=.10*e*(.5+.5*np.sin(tf*1.1+2))
        if n=='cry': w[:,ix('crying')]=w[:,2]; w[:,2]*=.2
        L+=[(x,'weights',tf,w) for x in fn]; L.append((gb,'weights',tf,np.c_[w,np.stack([np.interp(tf,tb[n],wb[n][:,k]) for k in range(wb[n].shape[1])],1)])); L+=[(gid,'weights',t_[n],ww[n]) for gid,ww,t_ in wi if n in ww]; ex=dict(a.get('extras') or {}); ex.update({k:ex[k]*c.k*c.k_speed for k in ('speed_mps',) if k in ex}); o.clip(n,L,ex or None)
    nf_=wb[names[0]].shape[1]; o.clip('_range',[(gb,'weights',np.array([0.,.1],'f4'),np.r_[np.r_[np.zeros(K),-np.ones(nf_)][None],np.zeros((1,K+nf_))].astype('f4'))]+[(gid,'weights',np.array([0.,.1],'f4'),np.concatenate([-np.ones((1,next(iter(ww.values())).shape[1]),'f4'),np.zeros((1,next(iter(ww.values())).shape[1]),'f4')])) for gid,ww,_ in wi]); f=OUT+NAME+'.glb'; o.save(f); np.savez(OUT+'tattoo_film.npz',**film); print('saved',os.path.getsize(f)//1024,'KB',round(time.time()-t0,1))
if __name__=='__main__': main(sys.argv[1].split(',') if len(sys.argv)>1 else None,int(os.environ.get('TS',4096)))
