"""python p3.py <w|m> [fast clips] : the finished person as one GLB (real-time hair strips) plus <who>_film.npz (every hair, for Blender)"""
from dress import *; import gnm as GM, face as FC, hairs as HS, weave as WV, skin as SK, uvr; from glbout import Out; import detail as DT; from PIL import Image; import mz,mzd,hand as HND
FN=dict(w='ka_person3_woman',m='ka_person3_man',z='ka_person3_mz')
IDN=dict(w=5,m=16); FLOOR=('idle','walk_real','jog_real','run_real','sprint_real','walk_turn','run_turn','run_stop_real','jump_real','pick_up','talk','wave','phone','think')
SKN=dict(w=dict(blood=1.15,mel=1.2,tone=(.625,.385,.268),lip=(.45,.120,.115),seed=3,age=.12,circles=.25,liner=1.,fem=1,browtint=.26,crease=1.,pores=.75,moles=.01,freckle=.04),m=dict(blood=1.2,mel=1.25,tone=(.53,.312,.205),lip=(.34,.135,.11),seed=5,age=.06,circles=.28,pores=.95,moles=.02,beard=.42,fem=0,browtint=.34,matte=.05))
STY=dict(w=dict(top=dict(color=(.72,.655,.545),knit=(.0042,.0032),kh=.55,rib=.0058,ribh=1.0,fuzz=1.,deep=1.),pants=dict(kind='wool',color=(.040,.041,.046))),m=dict(top=dict(color=(.040,.055,.090),knit=(.0013,.0011),kh=.10,rib=.0042,ribh=.75,fuzz=.7,deep=.5,melange=.10,top_stitch=1),pants=dict(kind='denim',color=(.030,.050,.095))))
def expr(k):
    e=GM.express; z=np.zeros(383); ey=np.r_[np.ones(200),np.zeros(183)]; lo=1-ey
    return {'smile':lambda:.62*e('smile_wide')*lo+.30*e('happy'),'angry':lambda:(.9*e('squint')+.5*e('compress'))*ey*.55+.42*e('snarl')*lo+.2*e('platysma')*lo,'sad':lambda:.95*e('corners_down')+.35*e('disgust')*ey,'surprised':lambda:.95*e('surprise')+.28*e('stretch')*lo,'crying':lambda:.75*e('compress')*ey+.55*e('platysma')*lo+.35*e('stretch')*lo+.4*e('corners_down')*lo,'flinch':lambda:.9*e('compress')*ey+.4*e('stretch')*lo*0+.6*e('smile_wide')*lo*.5,'blink':lambda:1.22*np.r_[e('wink_left')[:100],e('wink_right')[100:200],np.zeros(183)],'jaw':lambda:.95*e('stretch')*lo,'pucker':lambda:.9*e('pucker')*lo}[k]()
SKN['z']=mz.SKN; STY['z']=dict(top={},pants={})
EN=['smile','angry','sad','surprised','crying','flinch','blink','jaw','pucker']
class Person(Dressed):
    def head(s):
        """scan head on this body: eyes level with the rig, chest laid on the body, everything in body space"""
        rig=s.rig; i=np.load('cand2.npy')[2] if s.who=='z' else np.load('cand.npy')[IDN[s.who]]; V=mz.faceV() if s.who=='z' else FC.reface(GM.shape(i),s.who); fw=s.who=='w'; V=V+(0 if s.who=='z' else 1)*np.tensordot(expr('blink')*(.02 if fw else .01)+GM.express('smile_wide')*np.r_[np.zeros(200),np.ones(183)]*(.17 if fw else .14)-GM.express('corners_down')*np.r_[np.zeros(200),np.ones(183)]*(.34 if fw else .36)+GM.express('mouth_left')*np.r_[np.zeros(200),np.ones(183)]*(.05 if fw else -.08)+GM.express('happy')*np.r_[np.ones(200),np.zeros(183)]*(.14 if fw else .10),GM.BE,1); L=FC.lm(V); e=L[36:48].mean(0); me=(rig.P['eye.L']+rig.P['eye.R'])/2; F=GM.QF[(GM.G['skin_exterior']>.5)[GM.QF].all(1)]; kd=cKDTree(s.bs.P); N=tnorm(s.bs.P,s.bs.T); V0=V-e+me; low=np.unique(F); low=low[V0[low,1]<rig.P['neck'][1]-.005]; best=(9,0,0)
        for dy in np.arange(-.05,.05,.004):
            for dz in np.arange(-.03,.031,.006):
                p=V0[low]+[0,dy,dz]; d,j=kd.query(p); h=((p-s.bs.P[j])*N[j]).sum(1); c=np.abs(h).mean()
                if c<best[0]: best=(c,dy,dz)
        print('head fit',np.round(best,4)); best=(best[0],best[1]+(.023 if s.who=='z' else 0),best[2]); sh=me-e+[0,best[1],best[2]]; V=V+sh; s.idn=i; s.hshift=sh; off=np.array([0,best[1],best[2]]); d_=rig.P
        for n in ('jaw','eye.L','eye.R','lid.L','lid.R'): d_[n]=d_[n]+off
        s.Vun=V.copy(); s.wf=mz.warp(V) if s.who=='z' else None
        if s.wf:
            for n in ('jaw','eye.L','eye.R','lid.L','lid.R'): d_[n]=s.wf(d_[n])
            V=s.wf(V); print('head height m',round(float(V[:,1].max()-FC.lm(V)[8][1]),3),'figure',round(float(V[:,1].max()/(V[:,1].max()-FC.lm(V)[8][1])),2),'heads')
        ex=GM.G['eye_exteriors']>.5
        for sd,sg in (('L',1),('R',-1)): c=V[ex&(V[:,0]*sg>0)].mean(0); d_['eye.'+sd]=c; d_['lid.'+sd]=c.copy()
        rig.off={n:(rig.W[p].inv().apply(rig.P[n]-rig.P[p]) if p else rig.P[n]) for n,p in rig.par.items()}
        # lower part lies on the body, just under the collar
        d,j=kd.query(V,k=6); w=1/(d**2+1e-6); w/=w.sum(1,keepdims=True); q=(s.bs.P[j]*w[...,None]).sum(1); n=(N[j]*w[...,None]).sum(1); n/=np.linalg.norm(n,axis=1,keepdims=True); ring=pickle.load(open(f'{OUT}{s.who}_rest.pkl','rb'))['t']; rp=inv_lbs(ring['x'][ring['ring']],ring['W'][ring['ring']],s.idle); az=np.arctan2(rp[:,0],rp[:,2]-rig.P['neck'][2]); o=np.argsort(az); yr=np.interp(np.arctan2(V[:,0],V[:,2]-rig.P['neck'][2]),az[o],rp[o,1],period=2*np.pi); yr=np.minimum(yr,FC.lm(V)[8][1]-.060) if s.who=='z' else yr; s.yr=yr; h=((V-q)*n).sum(1); t=sm(yr+.050,yr+.014,V[:,1])*(GM.G['skin']>.5); tgt=V-n*(h+.0015+.0065*sm(yr+.03,yr+.005,V[:,1]))[:,None]; V=V*(1-t)[:,None]+tgt*t[:,None]; s.Vh=V; s.cut=V[:,1]<yr-.085
        Wb=skinw(V,s.bs.P,s.bs.W); nm=rig.names; ix=nm.index; fc=[k for k,n_ in enumerate(nm) if n_.split('.')[0] in ('jaw','lid','eye','head')]; hw=Wb[:,fc].sum(1); W=Wb.copy(); W[:,fc]=0; W[:,ix('head')]=hw; g=GM.Z['skinning_weights']; gh=g[1:].sum(0); up=sm(yr+.02,yr+.07,V[:,1]); hm=np.maximum(hw,0)*(1-up)+gh*up; W=W*((1-hm)/np.maximum(1-hw,1e-6))[:,None]; W[:,ix('head')]=hm; W/=W.sum(1,keepdims=True); hard=(GM.G['teeth']+GM.G['gums']+GM.G['tongue']+GM.G['mouth_sock']+GM.G['eye_sockets'])>.5; W[hard]=0; W[hard,ix('head')]=1
        for sd,nm_ in (('L','left_eye'),('R','right_eye')): k=GM.G[nm_]>.5; W[k]=0; W[k,ix('eye.'+sd)]=1
        s.Wh=W; s.mo={k:np.tensordot(expr(k),GM.BE,1) for k in EN}; s.mo={k:s.wf(m_,s.Vun) for k,m_ in s.mo.items()} if s.wf else s.mo; b=s.mo['blink']
        for k in EN: s.mo[k]=s.mo[k]*(1-t)[:,None]
        return V
    def sleeves(s,q,rs):
        """a sleeve can never leave its arm: limits and lifts the folds in the rest pose"""
        rig=s.rig; B0=inv_lbs(q['x'],q['W'],s.idle); nm=rig.names; ar=q['W'][:,[i for i,n in enumerate(nm) if n.split('.')[0] in ('upper_arm','forearm','hand')]].sum(1); fo=q['W'][:,[i for i,n in enumerate(nm) if n.split('.')[0] in ('forearm','hand')]].sum(1); i=np.where(ar>.35)[0]; cuf=sm(abs(rig.P['hand.L'][0])-.075,abs(rig.P['hand.L'][0])-.045,np.abs(B0[i,0])); lim=(.045-.023*fo[i]-.014*cuf)/np.maximum(sm(.35,.85,ar[i]),.12); k=sm(.35,.75,ar[i]); ba=s.bs.W[:,[j for j,n in enumerate(nm) if n.split('.')[0] in ('upper_arm','forearm','hand') or n.startswith('f_')]].sum(1)>.5; BP=s.bs.P[ba]; BN=tnorm(s.bs.P,s.bs.T)[ba]; kd=cKDTree(BP); mp=np.full(len(B0),-1); mp[i]=np.arange(len(i)); T=mp[q['T']]; T=T[(T>=0).all(1)]; e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); e=np.r_[e,e[:,::-1]]; from scipy.sparse import coo_matrix,diags; A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(i),)*2).tocsr(); A.data[:]=1; A=diags(1/np.asarray(A.sum(1)).ravel().clip(1))@A; wr=0
        for n,z in rs.items():
            r=z['q']=z['q'].copy()
            for f in range(len(r)):
                a=r[f,i]; l=np.linalg.norm(a,axis=1); b=a*(lim*np.tanh(l/lim)/np.maximum(l,1e-9))[:,None]; d=b-a
                for _ in range(2):
                    X=B0[i]+a+d; _,j=kd.query(X,k=3,workers=4); h=((X[:,None]-BP[j])*BN[j]).sum(2).mean(1); d+=BN[j].mean(1)*((.0055-h).clip(0,.05)*k)[:,None]; d=.5*d+.5*(A@d)
                X=B0[i]+a+d; _,j=kd.query(X,workers=4); h=((X-BP[j])*BN[j]).sum(1); d+=BN[j]*((.0035-h).clip(0,.05)*k)[:,None]; wr=max(wr,float(np.abs(d).max())); r[f,i]=a+d
        print('sleeves moved at most',round(wr,3))
    def waist(s,q,rs):
        if s.who=='z': return (mzd.calm(rs),mzd.clear(s,q,rs))
        B0=inv_lbs(q['x'],q['W'],s.idle); y=B0[:,1]; h=sm(y.max()-.16,y.max()-.05,y); lim=.10+(.012-.10)*h
        for z in rs.values(): r=z['p']; l=np.linalg.norm(r,axis=2); z['p']=(r*(lim*np.tanh(l/lim)/np.maximum(l,1e-9))[...,None]).astype('f4')
    def over(s,t,p,rs):
        """the top stays outside the trousers"""
        Bt,Bp=inv_lbs(t['x'],t['W'],s.idle),inv_lbs(p['x'],p['W'],s.idle); ar=t['W'][:,[i for i,n in enumerate(s.rig.names) if n.split('.')[0] in ('upper_arm','forearm','hand')]].sum(1); i=np.where((Bt[:,1]<Bp[:,1].max()+.03)&(ar<.3))[0]; jp=np.where(Bp[:,1]>Bt[i,1].min()-.06)[0]; T=t['T']; mp=np.full(len(Bt),-1); mp[i]=np.arange(len(i)); T=mp[T]; T=T[(T>=0).all(1)]; e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); e=np.r_[e,e[:,::-1]]; from scipy.sparse import coo_matrix,diags; A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(i),)*2).tocsr(); A.data[:]=1; A=diags(1/np.asarray(A.sum(1)).ravel().clip(1))@A
        for z in rs.values():
            for f in range(len(z['q'])):
                X=Bt[i]+z['q'][f,i]; Q=Bp+z['p'][f]; N=tnorm(Q,p['T'])[jp]; Q=Q[jp]; kd=cKDTree(Q); d=0*X
                for g in ((.0155,.0135) if s.who=='z' else (.009,.0075)):
                    dd,j=kd.query(X+d,workers=4); h=((X+d-Q[j])*N[j]).sum(1); d+=N[j]*((g-h).clip(0,.05)*(dd<.06))[:,None]
                    if g in (.009,.0155): d=.5*d+.5*(A@d)
                z['q'][f,i]+=d
    def stick(s,P,eye=None):
        """points near the head -> skin weights and face shapes of the nearest skin"""
        F=GM.QF[(GM.G['skin_exterior']>.5)[GM.QF].all(1)]; u=np.unique(F); d,j=cKDTree(s.Vh[u]).query(P,k=4); w=1/(d**2+1e-7); w/=w.sum(1,keepdims=True); j=u[j]; return (s.Wh[j]*w[...,None]).sum(1),{k:(m[j]*w[...,None]).sum(1) for k,m in s.mo.items()}
def ribbon(P,w0,w1,face=None,tw=None):
    """strands (n,m,3) -> flat strips. face: direction they look at"""
    n,m=P.shape[:2]; t=np.linspace(0,1,m); g=HS.nz(np.gradient(P,axis=1)); f=np.tile([0,0,1.],(n,m,1)) if face is None else face; sd=HS.nz(np.cross(g,f)); nn=HS.nz(np.cross(sd,g)); nn=nn*np.sign((nn*f).sum(-1,keepdims=True)+1e-9); ww=(w0+(w1-w0)*t**1.5)[None,:,None]; V=np.stack([P-sd*ww/2,P+sd*ww/2],2).reshape(-1,3); N=np.repeat(nn[:,:,None],2,2).reshape(-1,3); a=(np.arange(n)[:,None]*2*m+np.arange(m-1)[None]*2); F=np.stack([a,a+1,a+3,a+2],-1).reshape(-1,4); return V,N,F,np.stack([np.tile([0.,1.],n*m),np.repeat(np.tile(1-t,n),2)],1)
def loops_of(T):
    E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); k=np.sort(E,1); u,ix,c=np.unique(k,axis=0,return_index=True,return_counts=True); B=E[ix[c==1]]; nx={a:b for a,b in B}; o=[]
    while nx:
        st=next(iter(nx)); l=[st]; c=nx.pop(st)
        while c!=st and c in nx: l.append(c); c=nx.pop(c)
        o.append(np.array(l))
    return o
class Trim:
    """neck band, turned hems and cuffs: extra rows that follow the edge of the cloth"""
    def __init__(s,T,x,kinds):
        """kinds: {loop number: 'neck'|'hem'}"""
        s.T=T; s.L=loops_of(T); s.n=len(x); s.nb=[]; e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); e=np.r_[e,e[:,::-1]]; s.rows=[]; s.F=[]; s.own=[]; k=s.n
        for q,l in enumerate(s.L):
            inl=np.zeros(s.n,bool); inl[l]=True; m=np.isin(e[:,0],l)&~inl[e[:,1]]; ee=e[m]; pos={v:i for i,v in enumerate(l)}; s.nb.append((np.array([pos[a] for a in ee[:,0]]),ee[:,1],np.bincount([pos[a] for a in ee[:,0]],minlength=len(l)).clip(1))); rw=[(.35,.0012),(.70,.0020),(1.,.0012),(.96,-.0020),(.45,-.0028)] if kinds.get(q)=='neck' else [(.03,-.0012),(-.10,-.0026),(-1.,-.0030)]; sc=.022 if kinds.get(q)=='neck' else .012; COL=kinds.get('collar') and kinds.get(q)=='neck'; rw,sc=([(.05,-.0010),(.11,.0014),(.35,.0022),(.62,.0026),(.88,.0030),(.97,.0026),(1.,.0010),(1.,-.0012),(.97,-.0034),(.80,-.0040),(.30,-.0046)],.0285) if COL else ([(.06,.0012),(.16,.0006),(.20,-.0012),(.14,-.0030),(-.30,-.0040),(-1.6,-.0042)],.012) if kinds.get('collar') else (rw,sc); s.rows.append((rw,sc)); prev=l; 
            for _ in rw: cur=np.arange(k,k+len(l)); k+=len(l); p2,c2=np.roll(prev,-1),np.roll(cur,-1); s.F.append(np.stack([p2,prev,cur,c2],1)); prev=cur; s.own.append(l)
        s.own=np.concatenate(s.own); s.F=np.concatenate(s.F)
    def __call__(s,X,N):
        o=[X]
        for l,(a,b,c),(rw,sc) in zip(s.L,s.nb,s.rows):
            d=X[l]-np.stack([np.bincount(a,X[b,k],len(l)) for k in range(3)],1)/c[:,None]; d=HS.nz(d)
            for _ in range(6): d=HS.nz(d+.5*(np.roll(d,1,0)+np.roll(d,-1,0)))
            n=N[l]; n=HS.nz(n+.5*(np.roll(n,1,0)+np.roll(n,-1,0)))
            c=X[l].mean(0); inw=HS.nz((c-X[l])*[1,0,1])*(sc==.022)
            stp=0.
            if sc==.0285:
                up=HS.nz(s.up); d=HS.nz(.35*d+.65*HS.nz(up+.35*(d-(d@up)[:,None]*up))); n=HS.nz(n-(n*d).sum(1,keepdims=True)*d); inw=HS.nz((c-X[l])-((c-X[l])@up)[:,None]*up)
                b0=s.b0[l]; zf=b0[:,2]-np.median(b0[:,2]); stp=((zf>.005)&(b0[:,0]<.052))[:,None]*.0034*sm(.0,.030,zf)[:,None]
            for u,v in rw: o.append(X[l]+d*u*sc+n*(v+stp*min(4*abs(u),1))+inw*(.0065 if sc!=.0285 else -.0070)*max(u,0))
        return np.concatenate(o)
class Tail:
    """pony tail: a chain of four links behind the head"""
    def __init__(s,rig,H,col,idle):
        s.rig=rig; s.h=rig.names.index('head'); s.B=H['chain'][None]; s.L=np.linalg.norm(np.diff(s.B,axis=1),axis=2); s.col=col; s.n=s.B.shape[1]-1; s.names=[f'hair1_{j+1}' for j in range(s.n)]; ap=s.B[0]@idle[s.h,:3,:3].T+idle[s.h,:3,3]; X,N=col.at(idle); d,j=cKDTree(X).query(ap[1:]); s.gap=np.minimum(.036,((ap[1:]-X[j])*N[j]).sum(1)-.002).clip(.02); print('tail over the back',s.gap.round(3))
    def weights(s,P,n0,tail=None):
        W=np.zeros((len(P),n0+s.n)); B=s.B[0]; best=np.full(len(P),9.); u=np.zeros(len(P))
        for k in range(s.n): a,b=B[k],B[k+1]; t=((P-a)@(b-a)/((b-a)@(b-a))).clip(0 if k else -9,1 if k<s.n-1 else 9); d=np.linalg.norm(P-a-t.clip(0,1)[:,None]*(b-a),axis=1); m=d<best; best=np.where(m,d,best); u=np.where(m,k+t,u)
        W[:,s.h]=1-sm(-.25,.35,u)
        for k in range(s.n): f=sm(k-.25,k+.35,u) ; g=sm(k+.75,k+1.35,u) if k<s.n-1 else 0; W[:,n0+k]=f-g
        if tail is not None: W[~tail]=0; W[~tail,s.h]=1
        return W/W.sum(1,keepdims=True)
    def nodes(s,o,nid):
        Wh=s.rig.W['head']; ids=[]; ib=[]
        for j in range(s.n):
            q={'name':s.names[j],'translation':[float(v) for v in (Wh.inv().apply(s.B[0,0]-s.rig.P['head']) if j==0 else s.B[0,j]-s.B[0,j-1])]}
            if j==0: q['rotation']=[float(v) for v in Wh.inv().as_quat()]
            o.g['nodes'].append(q); ids.append(len(o.g['nodes'])-1); o.g['nodes'][nid['head'] if j==0 else ids[-2]].setdefault('children',[]).append(ids[-1]); m=np.eye(4); m[:3,3]=-s.B[0,j]; ib.append(m.T.reshape(16))
        s.ids=ids; return ids,np.array(ib,'f4')
    def clip(s,c,speed,loop,fps=40):
        n=max(int(round(c.T*fps)),1); ts=np.linspace(0,c.T,n+1); M=[c.pose(t) for t in ts]; seq=([0]*40 if not loop else list(range(n))*max(int(np.ceil(2./c.T)),1))+list(range(n+1)); ap=lambda m: s.B[0]@m[:3,:3].T+m[:3,3]; p=ap(M[seq[0]][s.h]); q=p.copy(); dt=1/fps; O=[]; g=np.array([0,-9.8,-min(speed,6.)*.8]); ix=np.where(s.col.P[:,1]>s.rig.P['spine'][1])[0]; hd=s.col.W[ix][:,[i for i,x in enumerate(s.rig.names) if x.split('.')[0] in ('head','jaw','forearm','hand') or x.startswith('f_')]].sum(1); ix=ix[hd<.3]; CP,CW=s.col.P[ix],s.col.W[ix]; mp=np.full(len(s.col.P),-1); mp[ix]=np.arange(len(ix)); CT=mp[s.col.T]; CT=CT[(CT>=0).all(1)]; last=-1; pull=np.array([1,.50,.22,.12,.08])[:s.n+1,None]
        for i,f in enumerate(seq):
            if f!=last: X=lbs(CP,CW,M[f]); N=tnorm(X,CT); kd=cKDTree(X); last=f
            r=ap(M[f][s.h]); v=(p-q)*.90; q=p.copy(); p=p+v+g*dt*dt; rl=r.copy(); rl[:,1]+=.0; p+=(rl-p)*pull
            for _ in range(6):
                p[0]=r[0]
                for a in range(s.n): d=p[a+1]-p[a]; l=np.linalg.norm(d); e=d*(1-s.L[0,a]/l); p[a+1]-=e*(1. if a==0 else .55); p[a]+=e*(0. if a==0 else .45)
                d,j=kd.query(p[1:]); h=((p[1:]-X[j])*N[j]).sum(1); p[1:]+=N[j]*((s.gap-h).clip(0)*(d<.12))[:,None]
            if i>=len(seq)-n-1: O.append(p.copy())
        O=np.array(O)
        if loop and n>12: k=8; w=np.linspace(0,1,k+1)[:,None,None]; O[-k-1:]+=(O[0]-O[-1])*w
        Q=[[] for _ in range(s.n)]
        for f in range(n+1):
            pr=R.from_matrix(M[f][s.h][:3,:3]); acc=pr
            for a in range(s.n): u=acc.inv().apply(O[f,a+1]-O[f,a]); R1=rb(s.B[0,a+1]-s.B[0,a],u); Q[a].append(((s.rig.W['head'].inv()*R1) if a==0 else R1).as_quat()); acc=acc*R1
        return ts,[np.array(x) for x in Q]
def hairlinks(who): return ()
class Locks:
    """long hair: five locks of two links that hang, swing and lie on the shoulders"""
    def __init__(s,rig,e,c,col):
        s.rig=rig; s.h=rig.names.index('head'); s.az=np.radians([62,-62,128,-128,180]); y=e[1]-.045; s.B=np.stack([np.stack([[c[0]+np.sin(a)*.088,y,c[2]+np.cos(a)*.088],[c[0]+np.sin(a)*.090,y-.075,c[2]+np.cos(a)*.090],[c[0]+np.sin(a)*.092,y-.155,c[2]+np.cos(a)*.092]]) for a in s.az]); s.L=np.linalg.norm(np.diff(s.B,axis=1),axis=2); s.c=c; s.e=e; s.y=y; s.col=col; s.n=10
    def weights(s,P,n0):
        W=np.zeros((len(P),n0+s.n)); a=np.arctan2(P[:,0]-s.c[0],P[:,2]-s.c[2]); d=np.abs((a[:,None]-s.az[None]+np.pi)%(2*np.pi)-np.pi); g=np.exp(-(d/.45)**2); g/=g.sum(1,keepdims=True); t1=sm(s.y+.03,s.y-.045,P[:,1]); t2=sm(s.y-.045,s.y-.115,P[:,1]); W[:,s.h]=1-t1
        for k in range(5): W[:,n0+2*k]=g[:,k]*t1*(1-t2); W[:,n0+2*k+1]=g[:,k]*t1*t2
        return W
    def nodes(s,o,nid):
        Wh=s.rig.W['head']; ids=[]; ib=[]
        for k in range(5):
            for j in range(2):
                q={'name':f'hair{k+1}_{j+1}','translation':[float(v) for v in (Wh.inv().apply(s.B[k,0]-s.rig.P['head']) if j==0 else s.B[k,1]-s.B[k,0])]}
                if j==0: q['rotation']=[float(v) for v in Wh.inv().as_quat()]
                o.g['nodes'].append(q); ids.append(len(o.g['nodes'])-1); o.g['nodes'][nid['head'] if j==0 else ids[-2]].setdefault('children',[]).append(ids[-1]); m=np.eye(4); m[:3,3]=-s.B[k,j]; ib.append(m.T.reshape(16))
        s.ids=ids; return ids,np.array(ib,'f4')
    def clip(s,c,speed,loop,fps=40):
        n=max(int(round(c.T*fps)),1); ts=np.linspace(0,c.T,n+1); M=[c.pose(t) for t in ts]; seq=([0]*40 if not loop else list(range(n))*max(int(np.ceil(1.5/c.T)),1))+list(range(n+1)); ap=lambda m,p: p@m[:3,:3].T+m[:3,3]; p=ap(M[seq[0]][s.h],s.B); q=p.copy(); dt=1/fps; O=[]; g=np.array([0,-9.8,-min(speed,6.)*1.0]); ix=np.where((s.col.P[:,1]>s.rig.P['chest'][1]+.05))[0]; CP,CW=s.col.P[ix],s.col.W[ix]; mp=np.full(len(s.col.P),-1); mp[ix]=np.arange(len(ix)); CT=mp[s.col.T]; CT=CT[(CT>=0).all(1)]; last=-1
        for i,f in enumerate(seq):
            if f!=last: X=lbs(CP,CW,M[f]); N=tnorm(X,CT); kd=cKDTree(X); last=f
            r=ap(M[f][s.h],s.B); v=(p-q)*.90; q=p.copy(); p=p+v+g*dt*dt; p+=(r-p)*np.array([1,.16,.07])[None,:,None]
            for _ in range(5):
                p[:,0]=r[:,0]
                for a in range(2): d=p[:,a+1]-p[:,a]; l=np.linalg.norm(d,axis=1,keepdims=True); e=d*(1-s.L[:,a:a+1]/l); p[:,a+1]-=e*(1. if a==0 else .6); p[:,a]+=e*(0. if a==0 else .4)
                d,j=kd.query(p[:,1:].reshape(-1,3)); h=((p[:,1:].reshape(-1,3)-X[j])*N[j]).sum(1); pu=(.010-h).clip(0)*(d<.08); p[:,1:]+=(N[j]*pu[:,None]).reshape(5,2,3)
            if i>=len(seq)-n-1: O.append(p.copy())
        O=np.array(O)
        if loop and n>12: k=8; w=np.linspace(0,1,k+1)[:,None,None,None]; O[-k-1:]+=(O[0]-O[-1])*w
        Q=[]
        for k in range(5):
            H=R.from_matrix(np.array([m[s.h][:3,:3] for m in M])); d0=s.B[k,1]-s.B[k,0]; d1=s.B[k,2]-s.B[k,1]; a=[]; b=[]
            for f in range(n+1): h=H[f]; u=h.inv().apply(O[f,k,1]-O[f,k,0]); R1=rb(d0,u); u2=(h*R1).inv().apply(O[f,k,2]-O[f,k,1]); a.append((s.rig.W['head'].inv()*R1).as_quat()); b.append(rb(d1,u2).as_quat())
            Q+=[np.array(a),np.array(b)]
        return ts,Q
def build3(who,only=None,S=4096):
    s=Person(who); V=s.head(); rig,G=s.rig,s.G; idle=Clip(rig,G,'idle'); o=Out(); N0=G.N; W_=OUT; fem=who in 'wz'; zz=who=='z'; HS.SOFT=zz; HL=mz.HLZ if zz else HS.HLW if fem else HS.HLM; r=np.random.default_rng(1); fl=s.fl
    keep=[i for i,n in enumerate(N0) if 'mesh' not in n]; ni={i:k for k,i in enumerate(keep)}
    for i in keep:
        n=N0[i]; q={'name':n['name']}; ch=[ni[c] for c in n.get('children',[]) if c in ni]
        if ch: q['children']=ch
        T=G.T[i].copy()
        if n['name'] in rig.names: T=idle.place(G.T[i])-[0,0,rig.P['hips'][2]-G.T[i][2]] if n['name']=='hips' else rig.off[n['name']]; q['rotation']=[float(x) for x in idle.dq[n['name']]]
        elif n['name']=='rig': T=np.array([0,0,rig.P['hips'][2]-G.T[G.idx['hips']][2]])
        elif 'rotation' in n: q['rotation']=n['rotation']
        q['translation']=[float(x) for x in T]
        if 'scale' in n: q['scale']=n['scale']
        o.g['nodes'].append(q)
    nid={n['name']:k for k,n in enumerate(o.g['nodes'])}; o.g['scenes']=[{'nodes':[ni[i] for i in G.g['scenes'][0]['nodes'] if i in ni]}]; ibm=[]
    for n in rig.names: m=np.eye(4); m[:3,:3]=rig.W[n].as_matrix(); m[:3,3]=rig.P[n]; ibm.append(np.linalg.inv(m).T)
    sc=HS.Scalp(V,HL); nj=len(rig.names); H=mz.hair(s.Vun) if zz else None; [H.__setitem__(k_,s.wf(H[k_])) for k_ in ('P','baby','tie','chain')] if zz else None; lk=Tail(rig,H,s.col,s.idle) if zz else Locks(rig,sc.e,sc.c,s.col) if fem else None; jn=[nid[n] for n in rig.names]; ib=np.array(ibm).reshape(-1,16).astype('f4')
    if lk: ids,i2=lk.nodes(o,nid); jn+=ids; ib=np.r_[ib,i2]
    o.g['skins'].append({'joints':jn,'inverseBindMatrices':o.acc(ib,'MAT4')}); J=np.arange(len(jn)); pad=lambda w: np.c_[w,np.zeros((len(w),len(jn)-nj))]; root=o.g['scenes'][0]['nodes']
    def add(name,mesh): o.g['nodes'].append({'name':name,'mesh':mesh,'skin':0}); root.append(len(o.g['nodes'])-1); return len(o.g['nodes'])-1
    # ---- skin
    pre=f'{W_}{who}'; cfg=dict(SKN[who]); sd=HS.sm(.000,.012,HS.Scalp(s.Vun,HL,noise=0).depth(V)); sd[GM.G['ears']>.5]=0; cfg['scalp']=sd
    if not os.path.exists(pre+'_col.png') or os.environ.get('BAKE'): SK.bake(s.Vun.astype('f4'),cfg,pre,S)
    col=Image.open(pre+'_col.png'); col.save(pre+'_c.jpg',quality=90); h=np.asarray(Image.open(pre+'_h.png')).astype('f4')/65535; M_=uvr.Map(1024); P_=M_.put(V); ppm=np.median(np.linalg.norm(np.diff(P_,axis=1)[M_.ok[:,1:]&M_.ok[:,:-1]],axis=1))*1024/h.shape[0]
    gy,gx=np.gradient(h); N=np.stack([-gx,gy,np.ones_like(h)*ppm*1000],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); Image.fromarray(((N*.5+.5)*255).astype('u1')).save(pre+'_n.jpg',quality=90); ro=np.asarray(Image.open(pre+'_r.png')); Image.fromarray(np.dstack([np.full_like(ro,255),ro,ro*0])).resize((2048,2048)).save(pre+'_rm.jpg',quality=90); del N,gy,gx,h
    F=GM.QF; sk=(GM.G['skin']>.5)[F].all(1)&~s.cut[F].any(1); Fk,Uk=F[sk],GM.QUV[sk]; n0=HS.vnorm(V,Fk); mo=[(s.mo[k],HS.vnorm(V+s.mo[k],Fk)-n0) for k in EN]; u=np.unique(Fk); mp=np.full(len(V),-1); mp[u]=np.arange(len(u))
    msk=o.mat('skin',pre+'_c.jpg',rough=1.,spec=.55,normal=pre+'_n.jpg',nstr=1.,mr=pre+'_rm.jpg'); fn=[add('mh_body',o.mesh('mh_body',V[u],mp[Fk],Uk,pad(s.Wh[u]),J,msk,n0[u],[(a[u],b[u]) for a,b in mo],EN))]
    def part(name,g,mat,mor=True,UV=None):
        k=(g>.5)[F].all(1); f=F[k]; u=np.unique(f); mp=np.full(len(V),-1); mp[u]=np.arange(len(u)); n=HS.vnorm(V,f); q=add(name,o.mesh(name,V[u],mp[f],GM.QUV[k] if UV is None else UV[f],pad(s.Wh[u]),J,mat,n[u],[(s.mo[e][u],0*s.mo[e][u]) for e in EN] if mor else None,EN if mor else None))
        if mor: fn.append(q)
    import look as LK; (mz.eye(pre+'_eye.png') if zz else LK.eyetex(pre+'_eye.png')); Image.open(pre+'_eye.png').save(pre+'_eye.jpg',quality=90); g=GM.G; uv=np.zeros((len(V),2))
    for sd_ in ('left_eye','right_eye'): k=g[sd_]>.5; inn=k&(g['eye_interiors']>.5); pc=V[inn&(g['pupils']>.5)].mean(0); c=V[k&(g['eye_exteriors']>.5)].mean(0); ir=V[inn&(g['irises']>.5)]; rad=np.linalg.norm(ir-pc,axis=1).max(); ax=HS.nz(pc-c); ux=HS.nz(np.cross([0,1,0],ax)); uy=np.cross(ax,ux); uv[k]=np.stack([(V[k]-pc)@ux,(V[k]-pc)@uy],1)/(rad*2)*.5+.5
    part('eyes',g['eye_interiors'],o.mat('eye_white',pre+'_eye.jpg',rough=.5,spec=.0),False,uv); mc=o.mat('cornea',None,(.01,.01,.012),.02,'blend',spec=1.); o.g['materials'][mc]['pbrMetallicRoughness']['baseColorFactor'][3]=.10; part('cornea',g['eye_exteriors'],mc,False); part('teeth',g['teeth'],o.mat('teeth',None,(.66,.60,.50),.22,spec=.6)); part('gums',g['gums'],o.mat('gums',None,(.42,.13,.12),.3)); part('tongue',g['tongue'],o.mat('tongue',None,(.42,.15,.13),.4))
    # ---- brows, lashes: single hairs. lashes turn with the closing lid
    br=HS.brows(V,r,430,.95,True) if zz else HS.brows(V,r,560 if fem else 720,1.10 if fem else 1.38,fem); la=mz.lashes(V,r) if zz else HS.lashes(V,r,fem); e=sc.e; film=dict(brows=br,lashes=la)
    for nm,P,w0,w1,c in (('brow_hairs',br,.000085 if fem else .0001,.00002,(.090,.058,.041) if zz else (.034,.023,.017) if fem else (.026,.019,.015)),('lashes',la,.00009,.00002,(.006,.005,.005))):
        n_,m_=P.shape[:2]; w,d=s.stick(P[:,0]); rot={k:np.zeros_like(P) for k in EN}
        for k in EN:
            dd=np.repeat(d[k][:,None],m_,1)
            if nm=='lashes':
                ec=np.stack([rig.P['eye.L'] if x>0 else rig.P['eye.R'] for x in P[:,0,0]]); a=P[:,0]-ec; b=a+d[k]; an=np.arctan2(-b[:,1],b[:,2])-np.arctan2(-a[:,1],a[:,2]); q=P-P[:,:1]; ca,sa=np.cos(an)[:,None],np.sin(an)[:,None]; y=q[...,1]*ca-q[...,2]*sa; z=q[...,1]*sa+q[...,2]*ca; dd=dd+np.stack([0*y,y-q[...,1],z-q[...,2]],-1)
            rot[k]=dd
        _,nn,_=sc.near(P); nn=nn if nm!='lashes' else np.tile([0,0,1.],P.shape[:2]+(1,)); Vr,Nr,Fr,Ur=ribbon(P,w0,w1,nn); fn.append(add(nm,o.mesh(nm,Vr,Fr,Ur,pad(np.repeat(w,2*m_,0)),J,o.mat(nm,None,c,.5,two=True,spec=.3),Nr,[(np.repeat(rot[k].reshape(-1,3),2,0),0*Nr) for k in EN],EN,vuv=True)))
    if zz:
        cv,cf=mz.caruncle(V); w,d=s.stick(cv); fn.append(add('caruncle',o.mesh('caruncle',cv,cf,np.zeros((len(cv),2)),pad(w),J,o.mat('caruncle',None,(.55,.20,.17),.15,spec=.8),HS.vnorm(cv,cf),[(d[k],0*cv) for k in EN],EN,vuv=True))); film['fuzz']=mz.fuzz(V,np.random.default_rng(8)).astype('f4')
    # wet rim
    rm=HS.rim(V); tv=[];tf=[];b=0
    for nm_,sg in (('L',1),('R',-1)):
        K=HS.along(V[rm[nm_][1]],np.linspace(.02,.98,40)); f=HS.nz(K-rig.P['eye.'+nm_]); K=K+[0,.00012,0]+f*.0001; a=np.arange(8)/8*2*np.pi; P=K[:,None]+np.array([0,1,0])*np.cos(a)[None,:,None]*.00026+f[:,None]*np.sin(a)[None,:,None]*.00034; I=np.arange(320).reshape(40,8)+b; Q=np.roll(I,-1,1); tv.append(P.reshape(-1,3)); tf.append(np.stack([I[:-1],Q[:-1],Q[1:],I[1:]],-1).reshape(-1,4)); b+=320
    tv,tf=np.concatenate(tv),np.concatenate(tf); w,d=s.stick(tv); mt=o.mat('tear',None,(.9,.85,.82),.03,'blend',spec=1.); o.g['materials'][mt]['pbrMetallicRoughness']['baseColorFactor'][3]=.25; fn.append(add('tear_line',o.mesh('tear_line',tv,tf,np.zeros((len(tv),2)),pad(w),J,mt,HS.vnorm(tv,tf),[(d[k],0*tv) for k in EN],EN,vuv=True)))
    # ---- hair: strips for real time, every hair for film
    H=H or (HS.woman if fem else HS.man)(V); P=H['P']; hair=np.concatenate([P.astype('f4')]); film.update(hair=P.astype('f4'),baby=H['baby'].astype('f4')); tl=H.get('tail'); hw=lambda X,t_=None: lk.weights(X.reshape(-1,3),nj,np.zeros(len(X.reshape(-1,3)),bool) if t_ is None else np.repeat(t_,int(np.prod(X.shape[1:-1])))) if zz else lk.weights(X.reshape(-1,3),nj) if lk else pad(np.eye(nj)[np.full(X.reshape(-1,3).shape[0],rig.names.index('head'))]); film['w_hair']=hw(P,tl)[:,[rig.names.index('head')]+list(range(nj,len(jn)))].astype('f4'); film['w_baby']=hw(H['baby'])[:,[rig.names.index('head')]+list(range(nj,len(jn)))].astype('f4')
    st=f'{W_}strand.png'; import hair as HR; os.path.exists(st) or HR.strand_texture(st); 
    if zz:
        pt=H['part']; c=sc.c; cs=128/800; Vr=[];Nr=[];Fr=[];Ur=[];Wr=[]; k0=0
        for q_,cnt,stp,w0,w1,jt in ((0,6500,3,.0058,.0042,.22),(1,620,2,.0026,.0009,.30),(2,300,1,.0030,.0010,.5),(3,1500,1,.0060,.0030,.6)):
            k=np.where(pt==q_)[0]; k=r.choice(k,min(cnt,len(k)),replace=False); C_=P[k][:,::stp]; out=HS.nz((C_-c)*[1,.35,1]) if q_!=3 else HS.nz(C_-C_.mean(0)[None]); out=HS.nz(out+r.normal(0,jt,(len(k),1,3))); v,n,f,u=ribbon(C_,w0,w1,out); cc=np.repeat(r.integers(0,6,len(k))*cs,2*C_.shape[1]); Ur.append(np.c_[cc+.004+u[:,0]*(cs-.008),u[:,1]*.98+.01]); Vr.append(v);Nr.append(n);Fr.append(f+k0);Wr.append(np.full(len(v),q_==3)); k0+=len(v)
        for S_,w_,t_ in ((H['baby'][r.permutation(len(H['baby']))[:1700]][:,::4],.00011,False),(P[pt==1][r.permutation((pt==1).sum())[:900]][:,::3],.00014,False),(P[pt==2][r.permutation((pt==2).sum())[:700]][:,::2],.00013,False),(P[pt==3][r.permutation((pt==3).sum())[:900]][:,::2],.00013,True)):
            _,nb,_=sc.near(S_); v,n,f,u=ribbon(S_,w_,w_*.5,nb); Ur.append(np.c_[.972+.016*u[:,0],u[:,1]*.98+.01]); Vr.append(v);Nr.append(n);Fr.append(f+k0);Wr.append(np.full(len(v),t_)); k0+=len(v)
        Vr,Nr,Fr,Ur,Wr=map(np.concatenate,(Vr,Nr,Fr,Ur,Wr)); hwr=lk.weights(Vr,nj,Wr); print('hair strips',len(Vr)); tv,tf=mz.tiemesh(H); add('hair_tie',o.mesh('hair_tie',tv,tf,np.zeros((len(tv),2)),pad(np.eye(nj)[np.full(len(tv),rig.names.index('head'))]),J,o.mat('hair_tie',None,(.012,.012,.013),.7,spec=.3),HS.vnorm(tv,tf),vuv=True))
    else:
        nc=7000 if fem else 6500; k=r.choice(len(P),nc,replace=False); C_=P[k][:,::2] if fem else P[k][:,::2]; c=sc.c; out=HS.nz((C_-c)*[1,.35,1]); out=HS.nz(out+r.normal(0,.28,(nc,1,3))); Vr,Nr,Fr,Ur=ribbon(C_,.0062 if fem else .0044,.0036 if fem else .0016,out); cs=128/800; cc=np.repeat(r.integers(0,6,nc)*cs,2*C_.shape[1]); Ur=np.c_[cc+.004+Ur[:,0]*(cs-.008),Ur[:,1]*.98+.01]
        k2=r.choice(len(P),2600,replace=False); B_=np.concatenate([P[k2][:,::2],HS.resample(H['baby'],C_.shape[1])]); _,nb,_=sc.near(B_); V2,N2,F2,U2=ribbon(B_,.00012,.00005,nb); U2=np.c_[.972+.016*U2[:,0],U2[:,1]*.98+.01]; Fr=np.r_[Fr,F2+len(Vr)]; Vr=np.r_[Vr,V2]; Nr=np.r_[Nr,N2]; Ur=np.r_[Ur,U2]; hwr=hw(Vr)
    add('hair',o.mesh('hair',Vr,Fr,Ur,hwr,J,o.mat('hair',st,(.034,.021,.0145) if zz else (.030,.021,.016) if fem else (.016,.013,.012),.52,'mask',two=True,spec=.35),Nr,vuv=True))
    # ---- hands and shoes
    b_=s.b; Wb=s.W; Fb,Ub=C.quads(b_['sizes'],b_['fv'],b_['fuv']); arm=Wb[:,[i for i,n in enumerate(rig.names) if n.split('.')[0]=='hand' or n.startswith('f_')]].sum(1); fo=Wb[:,[i for i,n in enumerate(rig.names) if n.startswith('forearm')]].sum(1); hd=b_['P'][:,0].__abs__()>abs(rig.P['hand.L'][0])-.085; ok=(b_['keep']&hd&((arm+fo)>.5))[Fb].all(1); S_,F1,UV1=C.subdivide(Fb[ok],len(b_['P']),b_['uv'][Ub[ok]]); us=np.unique(F1); rm_=np.full(S_.shape[0],-1); rm_[us]=np.arange(len(us)); S_=S_[us]; F1=rm_[F1]; rect=(.352,.79,.418,.21); px=pre+'_hands'; DT.cached_skin(M.A+'textures/'+('skin_young_asian_female' if fem else 'skin_young_asian_male')+'.jpg',rect,2048,px,False,dict(age=.1,beard=0.,seed=7,moles=0,freckles=.03,blush=1.,pores=.6,oil=.6))
    im=np.asarray(Image.open(px+'_c.jpg')).astype('f4')/255; lin=np.where(im<=.04045,im/12.92,((im+.055)/1.055)**2.4); uu=(UV1.reshape(-1,2)-[rect[0],1-rect[1]-rect[3]])/[rect[2],rect[3]]; yy=((1-uu[:,1])*im.shape[0]).astype(int).clip(0,im.shape[0]-1); xx=(uu[:,0]*im.shape[1]).astype(int).clip(0,im.shape[1]-1); mean=np.median(lin[yy,xx],0); want=np.array(cfg['tone'])*(.90 if fem else .93); lin=lin*(want/mean); from skimg import srgb; Image.fromarray((srgb(lin)*255).astype('u1')).save(px+'_c2.jpg',quality=90); Ph=S_@b_['P']; uvh=(UV1-[rect[0],1-rect[1]-rect[3]])/[rect[2],rect[3]]; HND.paint(Ph,F1,uvh,C.normals(Ph,F1),rig,px,lin) if zz and (not os.path.exists(px+'_n2.jpg') or os.environ.get('BAKE')) else None; q2=(px+'_n2.jpg',px+'_r2.jpg',1.) if zz else (px+'_n.jpg',px+'_r.jpg',1.2); add('mh_hands',o.mesh('mh_hands',Ph,F1,(UV1-[rect[0],1-rect[1]-rect[3]])/[rect[2],rect[3]],pad(S_@Wb),J,o.mat('skin_hands',px+'_c2.jpg',rough=1.,spec=.5,normal=q2[0],nstr=q2[2],mr=q2[1]),C.normals(Ph,F1)))
    if zz: s.sh=mzd.plainfoot(dict(s.sh))
    sh=s.sh; Fs,Us=C.quads(sh['sizes'],sh['fv'],sh['fuv']); S_,Fs1,UVs=C.subdivide(Fs,len(sh['P']),sh['uv'][np.maximum(Us,0)]); Ps=S_@sh['P']; add('shoes',o.mesh('shoes',Ps,Fs1,UVs,pad(S_@sh['W']),J,o.mat('shoes',None,(.011,.0105,.0105),.44,spec=.45) if zz else o.mat('shoes',OUT+'shoe.jpg',(1,1,1),.55),C.normals(Ps,Fs1)))
    if zz:
        lea=o.mat('boot_leather',None,(.011,.0105,.0105),.46,spec=.45); bt=mzd.boots(s)
        for n_,m_ in (('boots_shaft',lea),('boots_stitch',o.mat('boot_thread',None,(.045,.043,.042),.7)),('socks',o.mat('socks',None,(.80,.79,.76),.9)),('boots_buckle',o.mat('buckle',None,(.62,.60,.56),.25))):
            P_,F_,U_,w_=bt[n_]; add(n_,o.mesh(n_,P_,F_,np.zeros((len(F_),4,2)) if U_ is None else U_,pad(w_),J,m_,C.normals(P_,F_)))
        o.g['materials'][[m['name'] for m in o.g['materials']].index('buckle')]['pbrMetallicRoughness']['metallicFactor']=1.
        for n_,(P_,F_,w_),m_ in (('tights',mzd.legs(s,-.015,None,.0008),o.mat('tights',mzd.sheer(OUT+'z_sheer.png',s),rough=.72,spec=.22,sheen=((.05,.048,.05),.45))),('skirt_shorts',mzd.legs(s,-.01,.140,.0024),o.mat('skirt_shorts',None,(.030,.0295,.032),.88,two=True)),('knit_cuffs',mzd.cuffs(s),o.mat('knit_cuffs',None,(.70,.62,.50),.92,two=True))): add(n_,o.mesh(n_,P_,F_,mzd.sheeruv(s,P_) if n_=='tights' else np.zeros((len(P_),2)),pad(w_),J,m_,C.normals(P_,F_),vuv=True))
    # ---- clothes
    d=pickle.load(open(f'{OUT}{who}_rest.pkl','rb')); (mzd.outfold(s,d['p']),mzd.NFRONT.__setitem__(0,d['nfront'][0]),mzd.outjacket(s,d['t'])) if zz else None; info=d['info']; names=[a['name'] for a in G.g['animations'] if (not only or a['name'] in only) and os.path.exists(f"{OUT}{who}_{a['name']}.npz")]; rs={n:dict(np.load(f'{OUT}{who}_{n}.npz')) for n in names}; s.sleeves(d['t'],rs); s.waist(d['p'],rs); s.over(d['t'],d['p'],rs); wi=[]
    for gk,key in (('p','p'),('t','q')):
        q=d[gk]; T=q['T']; Lp=loops_of(T); B0=inv_lbs(q['x'],q['W'],s.idle); yl=[B0[l,1].mean() for l in Lp]; kinds={int(np.argmax(yl)):'neck'} if gk=='t' else {}; kinds.update(collar=True) if zz and gk=='t' else None; tr=Trim(T,B0,kinds); print(gk,'edges',[len(l) for l in Lp])
        Wf=np.r_[q['W'],q['W'][tr.own]]; Tq=np.r_[np.c_[T,np.full(len(T),-1)],tr.F]; tri=np.r_[T,tr.F[:,[0,1,2]],tr.F[:,[0,2,3]]]
        def whole(r): X=B0+r; return tr(X,tnorm(X,T))
        if zz and gk=='t': tr.b0=B0; tr.up=HS.nz(rig.P['head']-rig.P['neck']+np.array([0,.03,.0]))
        base=whole(0*B0); R_={n:np.stack([whole(x)-base for x in rs[n][key]]).astype('f4') for n in names}; st_=lambda n: 1 if n<40 else 2 if n<70 else 4
        A=np.concatenate([x[::st_(len(x))] for x in R_.values()]); mean=A.mean(0); A=A-mean; lab=(1/(1+np.exp(-base[:,0]/.015))); arm_=sm(info['hw']*.9,info['hw']*1.15,np.abs(base[:,0])) if gk=='t' else 0*lab; lowr=sm(rig.P['chest'][1]+.06,rig.P['chest'][1]-.04,base[:,1]) if gk=='t' else 0*lab; reg=[arm_*lab,arm_*(1-lab),(1-arm_)*lowr,(1-arm_)*(1-lowr)] if gk=='t' else [lab,1-lab]; Ks=[18,18,36,18] if gk=='t' else [36,36] if zz else [26,26]; BS=[]
        for w,K in zip(reg,Ks):
            i=np.where(w>1e-3)[0]; X=(A[:,i]*w[i,None]).reshape(len(A),-1); _,U_=np.linalg.eigh(X@X.T); U_=U_[:,::-1][:,:min(K,len(A))]; B=U_.T@X; B/=np.maximum(np.linalg.norm(B,axis=1,keepdims=True),1e-9); BS.append((i,w[i,None],B))
        del A; proj=lambda r: np.concatenate([((r-mean)[:,i]*w).reshape(len(r),-1)@B.T for i,w,B in BS],1); wt={n:proj(x) for n,x in R_.items()}; sc_=np.maximum(np.max([np.abs(w).max(0) for w in wt.values()],0),1e-6); P=base+mean; n0=tnorm(P,tri); mo=[];k=0
        for i,_,B in BS:
            for v_ in B: dd=np.zeros_like(P); dd[i]=(v_*sc_[k]).reshape(-1,3); mo.append((dd,(tnorm(P+dd*.5,tri)-n0)*2)); k+=1
        for n in names[:3]: x=np.zeros_like(R_[n][::5]); o_=0
        # flat pieces on one picture: front and back
        UV=q['UV']; Tu=q['Tu']; nf=d['nfront'][0 if gk=='t' else 1]; zp=zz and gk=='p'; lo,hi=UV.min(0)-.012,UV.max(0)+.012; w_,h_=hi-lo; stack=gk=='t'; band=.05 if gk=='t' else 0; size=max(w_,2*h_+band) if stack else max(w_,h_) if zp else max(2*w_,h_); o2=np.array([0,h_]) if stack else np.array([w_,0]); uvn=(UV-lo); uvn[nf:]+=o2; uvn/=size; pxm=size/S; sty=dict(STY[who]['top' if gk=='t' else 'pants'],px=pxm); tx=f'{pre}_{"top" if gk=="t" else "pants"}'
        yy,xx=np.mgrid[:S,:S]; U=(xx+.5)*pxm; Vv=(S-yy-.5)*pxm
        if zp: ar_=UV[:mzd.NP*mzd.NC+1,0]; rw_=int(np.ceil(h_/pxm))+8; mzd.skirtpic(tx,(U+lo[0]).astype('f4'),(Vv+lo[1]).astype('f4'),ar_,pxm)
        elif stack: isb=Vv>h_; X=U+lo[0]; Y=np.where(isb,Vv-h_,Vv)+lo[1]; inf=dict(info); sx_=abs(rig.P['upper_arm.L'][0])+.020; inf['seam']=sx_; inf['armhole']=[[sx_-.012,info['ny']+.02],[sx_+.004,info['ny']-.10],[info['hw']+.004,info['ny']-.20],[info['hw']+.03,info['ny']-.30]]; inf['edge']=0; mzd.jacket(tx,X.astype('f4'),Y.astype('f4'),isb,inf,pxm) if zz else WV.top(tx,X.astype('f4'),Y.astype('f4'),None,False,inf,sty)
        else:
            ue=UV[:nf]; 
            lp_=loops_of(Tu[(Tu<nf).all(1)])[0]; q_=ue[lp_]; q_=q_[q_[:,0]>=-1e-6]; cr,wy=info_p(s,who); hemy=q_[:,1].min(); ys=np.linspace(hemy+.02,cr-.01,24); inn=np.array([[q_[np.abs(q_[:,1]-y)<.012][:,0].min(),y] for y in ys]); ot=np.array([[q_[np.abs(q_[:,1]-y)<.012][:,0].max(),y] for y in np.linspace(hemy+.02,wy-.01,40)]); hl=q_[q_[:,1]<hemy+.045]; hl=hl[np.argsort(hl[:,0])]; ic=lambda Y: np.interp(Y,ys,(inn[:,0]+np.interp(ys,ot[:,1],ot[:,0]))/2); inf=dict(wy=wy,cr=cr,outer=ot,inner=np.r_[inn,[[0,cr]]],hemline=[hl[0],hl[-1]],center=ic,hem=hemy,knee=(cr+hemy)/2+.02); isb=U>w_; X=np.where(isb,U-w_,U)+lo[0]; Y=Vv+lo[1]; 
            half=int(np.ceil(w_/pxm)); WV.pants(tx+'_A',X[:,:half].astype('f4'),Y[:,:half].astype('f4'),None,False,inf,sty); WV.pants(tx+'_B',X[:,half:].astype('f4'),Y[:,half:].astype('f4'),None,True,inf,sty)
            for sf in ('','_n','_r'): a=[np.asarray(Image.open(f'{tx}_{z}{sf}.jpg')) for z in 'AB']; Image.fromarray(np.concatenate(a,1)).save(f'{tx}{sf}.jpg',quality=82)
        nT=len(T); UVc=np.zeros((len(Tq),4,2)); UVc[:nT,:3]=uvn[Tu]; k0=0; e=nT; ring_uv=[]                                          # trims: neck band gets a strip of rib, hems continue the cloth
        first=np.full(len(B0),-1); first[q['inv'][::-1]]=np.arange(len(UV))[::-1]; 
        for li,(l,(rw,sc2)) in enumerate(zip(tr.L,tr.rows)):
            L_=np.r_[0,np.cumsum(np.linalg.norm(np.roll(B0[l],-1,0)-B0[l],axis=1))]; nk=kinds.get(li)=='neck'; hv=[0]+[a for a,_ in rw]
            for j in range(len(rw)):
                m=len(l); u0,u1=L_[:-1],L_[1:]
                if nk: a=np.stack([np.stack([u1,0*u1+abs(hv[j])*sc2],1),np.stack([u0,0*u0+abs(hv[j])*sc2],1),np.stack([u0,0*u0+abs(hv[j+1])*sc2],1),np.stack([u1,0*u1+abs(hv[j+1])*sc2],1)],1); a=(a+[info['hem']*0+.0,0]); base_uv=np.array([ (info['hw']*-.9-lo[0]), info['hem']+.004-lo[1]]); a=(a*[1,1]); a[...,0]=a[...,0]%(info['hw']*1.6) if 0 else a[...,0]*(info['hw']*1.75/L_[-1]); UVc[e:e+m]=(a+base_uv)/size
                else: f1=uvn[first[l]]; f2=uvn[first[np.roll(l,-1)]]; jump=np.linalg.norm(f1-f2,axis=1)>.05; f2[jump]=f1[jump]+1e-4; z=np.stack([f2,f1,f1,f2],1); UVc[e:e+m]=z
                e+=m
        sheen=(((.02,.02,.022),.5) if zz else (.10,.095,.085) and ((.10,.095,.085),.5)) if gk=='t' else None; w0=wt['idle'][0]/sc_ if 'idle' in wt else None; gid=add('outfit_'+('top' if gk=='t' else 'pants'),o.mesh('outfit_'+('top' if gk=='t' else 'pants'),P,Tq,UVc,pad(Wf),J,o.mat('outfit_'+('top' if gk=='t' else 'pants'),tx+'.jpg',rough=1.,normal=tx+'_n.jpg',nstr=1.,mr=tx+'_r.jpg',spec=.3,sheen=sheen,two=True),n0,mo,[f'fold{k:02d}' for k in range(len(mo))],w0)); wi.append((gid,wt,sc_))
        if zz and gk=='t':                                             # buttons sit on the cloth and move with it
            bp,bf=mzd.button(); tu=Tu[(Tu<nf).all(1)]; tv_=T[(Tu<nf).all(1)]; ny,hem=info['ny'],info['hem']; BV=[];BF=[];BW=[];FRB=[];BM=[[] for _ in mo]; k0=0
            for yb in np.linspace(ny-.040,hem+.085,4):
                pb=np.array([float(mzd.line_x(yb,info))-.020,yb]); a_,b_,c_=UV[tu[:,0]],UV[tu[:,1]],UV[tu[:,2]]; cr=lambda u,v: u[:,0]*v[:,1]-u[:,1]*v[:,0]; ar=cr(b_-a_,c_-a_); l1=cr(pb-a_,c_-a_)/ar; l2=cr(b_-a_,pb-a_)/ar; l0=1-l1-l2; h_i=np.argmax(np.minimum(np.minimum(l0,l1),l2)); v3=tv_[h_i]; l=np.array([l0[h_i],l1[h_i],l2[h_i]]); bn=HS.nz((n0[v3]*l[:,None]).sum(0)); bx=HS.nz(np.cross([0,1,0],bn)); by=np.cross(bn,bx); o_b=(P[v3]*l[:,None]).sum(0)+bn*.0012
                FRB.append([bx,by,bn]); BV.append(o_b+bp[:,:1]*bx+bp[:,1:2]*by+bp[:,2:]*bn); BF.append(bf+k0); k0+=len(bp); BW.append(np.tile((Wf[v3]*l[:,None]).sum(0),(len(bp),1)))
                for m_i,(dd,dn) in enumerate(mo): BM[m_i].append(np.tile((dd[v3]*l[:,None]).sum(0),(len(bp),1)))
            tb=[];tf=[];k1=0
            for ya in (-.0019,.0019): v_,f_=mzd.tube(np.stack([np.linspace(-.0027,.0027,7),np.full(7,ya),.0017+.0009*np.sin(np.linspace(0,np.pi,7))],1),.00055,6,False); tb.append(v_);tf.append(f_+k1);k1+=len(v_)
            tb,tf=np.concatenate(tb),np.concatenate(tf); nb_=len(bp); TV=[];TF=[];TW=[];TM=[[] for _ in mo]
            for bi in range(4):
                o_=BV[bi][0]-bp[0,2]*FRB[bi][2]-bp[0,0]*FRB[bi][0]-bp[0,1]*FRB[bi][1]; TV.append(o_+tb@np.array(FRB[bi])); TF.append(tf+bi*len(tb)); TW.append(np.tile(BW[bi][:1],(len(tb),1))); [TM[q_].append(np.tile(BM[q_][bi][:1],(len(tb),1))) for q_ in range(len(mo))]
            TV,TF,TW=map(np.concatenate,(TV,TF,TW)); gt=add('button_thread',o.mesh('button_thread',TV,TF,np.zeros((len(TV),2)),pad(TW),J,o.mat('button_thread',None,(.060,.058,.062),.8),HS.vnorm(TV,TF),[(np.concatenate(x),0*TV) for x in TM],[f'fold{k:02d}' for k in range(len(mo))],w0,vuv=True)); wi.append((gt,wt,sc_))
            BV,BF,BW=map(np.concatenate,(BV,BF,BW)); gb=add('jacket_buttons',o.mesh('jacket_buttons',BV,BF,np.zeros((len(BV),2)),pad(BW),J,o.mat('buttons',None,(.016,.015,.016),.28,spec=.6),HS.vnorm(BV,BF),[(np.concatenate(x),0*BV) for x in BM],[f'fold{k:02d}' for k in range(len(mo))],w0,vuv=True)); wi.append((gb,wt,sc_))
        print(gk,'shapes',len(mo),'verts',len(P))
        if 'idle' in R_: i_=0; x=R_['idle'][::20]; rec=np.zeros_like(x); z=wt['idle'][::20]; o_=0
        del R_
    # ---- clips
    K=len(EN); ex_i=EN.index
    for a in G.g['animations']:
        n=a['name']
        if n not in names: continue
        c=Clip(rig,G,n); L=[(nid[b],'rotation',v[0],v[1]) for b,v in c.rot.items() if b.split('.')[0] not in ('lid','jaw')]; lowest=lambda x: min(lbs(sh['P'],sh['W'],c.pose(x))[:,1].min(),0.)
        if c.tr: q=c.place(c.tr[1]); lf=np.array([-lowest(x) if n in FLOOR else 0. for x in c.tr[0]]); lf=np.where(lf<.06,lf,.06); q[:,1]+=np.convolve(np.pad(lf,3,'wrap' if n in ('walk_real','jog_real','run_real','sprint_real') else 'edge'),np.ones(7)/7,'valid'); (q.__setitem__((slice(None),1),q[:,1]-np.convolve(np.pad(np.array([max(lbs(sh['P'],sh['W'],c.pose(x))[:,1].min(),0.) for x in c.tr[0]]),3,'edge'),np.ones(7)/7,'valid')) if zz and n in SIT else None); q[:,2]-=rig.P['hips'][2]-c.z0; L.append((nid['hips'],'translation',c.tr[0],q))
        ex0=a.get('extras') or {}
        if lk: tt_,Q=lk.clip(c,ex0.get('speed_mps',0.)*c.k*c.k_speed,loops(c) and c.T<3.5); L+=[(i,'rotation',tt_,q) for i,q in zip(lk.ids,Q)]
        tf=np.linspace(0,c.T,max(int(c.T*30),2)+1); w=np.zeros((len(tf),K)); ow=c.c.get(('mh_body','weights'))
        if ow is not None: q=ow[1].reshape(len(ow[0]),-1); w[:,:4]=np.stack([np.interp(tf,ow[0],q[:,k]) for k in range(4)],1)
        ang=lambda b: np.array([np.degrees((R.from_quat(c.dq[b]).inv()*R.from_quat(c.quat(b,t))).as_rotvec()[0]) for t in tf]); w[:,ex_i('blink')]=np.clip(-ang('lid.L')/35.5,0,1)*(1-.55*np.clip(w[:,0]+w[:,1],0,1)); w[:,ex_i('jaw')]=np.clip((ang('jaw')-0)/17.,0,1.1); 
        if zz:
            jw=w[:,ex_i('jaw')].copy(); mv=np.abs(np.gradient(jw)).max()>.01; calm=n not in ('angry','sad','cry','shout','surprised','shock','panic_look','punch','slap')
            if mv: ph=np.cumsum(.10+.10*jw); w[:,ex_i('pucker')]+=(.34*(.5+.5*np.sin(ph*1.7+.6))**2*sm(.02,.25,jw)); w[:,ex_i('smile')]+=.16*(.5+.5*np.sin(ph*.9+2.))*sm(.02,.2,jw); w[:,ex_i('jaw')]*=.85; w[:,ex_i('surprised')]+=.13*(.5+.5*np.sin(tf*2.1+.4))**3
            w[:,ex_i('smile')]+=(.10+.05*np.sin(tf*2*np.pi/max(c.T,.5)*max(1,round(c.T/4)))) if calm else 0
        if n=='cry': w[:,ex_i('crying')]=w[:,2]; w[:,2]*=.2
        L+=[(x,'weights',tf,w) for x in fn]; L+=[(gid,'weights',rs[n]['t'],wt[n]/sc_) for gid,wt,sc_ in wi]; ex_=dict(ex0); ex_.update({k:ex_[k]*c.k*c.k_speed for k in ('speed_mps',) if k in ex_}); o.clip(n,L,ex_ or None)
    o.clip('_range',[(gid,'weights',np.array([0.,.1],'f4'),np.concatenate([-np.ones((1,len(sc_)),'f4'),np.zeros((1,len(sc_)),'f4')])) for gid,_,sc_ in wi]); f=f'{OUT}{FN[who]}.glb'; o.save(f); np.savez(f'{OUT}{who}_film.npz',**film,bp=np.array([rig.P['head']]+(list(lk.B[0,:-1]) if zz else [p_ for k in range(5) for p_ in lk.B[k,:2]] if lk else [])),bones=np.array(['head']+(lk.names if zz else [f'hair{k+1}_{j+1}' for k in range(5) for j in range(2)] if lk else []))); print('saved',os.path.getsize(f)//1024,'KB')
def info_p(s,who): return s.rig.P['hips'][1]-OP[who]['pants']['crotch'],s.rig.P['hips'][1]+OP[who]['pants']['rise']
if __name__=='__main__': build3(sys.argv[1],sys.argv[2].split(',') if len(sys.argv)>2 else None)
