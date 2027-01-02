"""python dress.py <w|m> rest | sim [clips] : hangs the clothes on the body and moves them through every clip"""
from wear import *; import time, pickle
YF=dict(legs=.97,arms=.95,trunk=1.1,rate=1.02,toe_out=2,elbows=-4,lean=(-1,-1,1),leg=-1,sway=1.35,narrow=1.5,run_lean=1)
import build as _B, person as _PS
def figure(V,spec):
    """real proportions of somebody in their twenties: narrower and sloping shoulders, slim arms, waist"""
    if not spec or 'sh' not in spec: return _PS.rescale(V,spec)
    B_,W_,_=M.weights(); J={k:np.asarray(v)/10 for k,v in M.joints(V).items()}; V=V/10; g=lambda *k: W_[:,[n for n,b in enumerate(B_) if b.startswith(k)]].sum(1).clip(0,1); arm=g('upperarm','lowerarm','wrist','finger','meta'); dx,dy=spec['sh']
    for sd,sg in (('L',1),('R',-1)):
        a=J[f'upperarm01.{sd}____head']; b=J[f'lowerarm01.{sd}____head']; c=J[f'wrist.{sd}____head']; side=(V[:,0]*sg>0)
        for p,q,f,names in ((a,b,spec['arm'],('upperarm','shoulder')),(b,c,spec['arm']*.35+.65,('lowerarm',))):
            w=(g(*names)*side)[:,None]; w=w if names[0]!='upperarm' else w*(.35+.65*g('upperarm')[:,None]); u=(q-p)/np.linalg.norm(q-p); r=V-p; al=(r@u)[:,None]*u; V=V-(r-al)*(1-f)*w
        xs=abs(a[0]); t=np.clip(np.abs(V[:,0])/xs,0,1); up=sm(a[1]-.34,a[1]-.05,V[:,1])*(1-sm(a[1]+.05,a[1]+.11,V[:,1])); tor=up*t*(1-arm); sh_=(arm+tor)*side; V[:,0]-=sg*dx*sh_; V[:,1]-=dy*(arm+up*t**2*(1-arm))*side
    if spec.get('leg'): yh=J['upperleg01.L____head'][1]; low=(yh-V[:,1]).clip(0)*(1-arm); V[:,1]-=low*spec['leg']; V[:,0]*=1-.03*sm(0,.1,low)*(1-arm)*0
    wy=J['spine03____head'][1]; w=np.exp(-((V[:,1]-wy)/.13)**2)*(1-arm); V[:,0]*=1-spec.get('waist',0)*w; V[:,2]=V[:,2]-(V[:,2]-J['spine03____head'][2])*spec.get('waist',0)*w; return V*10
_B.rescale=figure
STAND=('idle','talk','turn_head','wave','nod','think','smile','laugh','angry','sad','surprised','phone','drink','arms_crossed','shrug','blink','eyes_closed','point')
_Clip=Clip
class Clip(_Clip):
    """standing with the weight on one leg, arms hanging close"""
    def __init__(c,rig,G,name):
        super().__init__(rig,G,name)
        ab=rig.gait.get('abd',0)
        if ab and name in ('idle','nod','turn_head','smile','laugh','sad','blink','eyes_closed','angry','surprised','walk','sprint','run_stop','walk_real','jog_real','run_real','sprint_real','walk_turn','run_turn','run_stop_real','jump_real','talk','wave','point','shout','shock'):
            for n,sg_ in (('upper_arm.L',1),('upper_arm.R',-1)):
                w_=rig.W[rig.par[n]]; e=R.from_euler('z',sg_*ab,degrees=True); ts,v,i_=c.rot.get(n,(np.array([0.,c.T]),np.repeat(np.array([c.dq[n]]),2,0),'LINEAR')); c.rot[n]=(ts,((w_.inv()*e*w_)*R.from_quat(v)).as_quat(),i_)
        if rig.gait.get('nod') and name not in ('lie_back','kneel'):
            for n,a_ in (('neck',1.5),('head',rig.gait['nod']-1.5)): w_=rig.W[rig.par[n]]; e=R.from_euler('x',a_,degrees=True); ts,v,i_=c.rot.get(n,(np.array([0.,c.T]),np.repeat(np.array([c.dq[n]]),2,0),'LINEAR')); c.rot[n]=(ts,((w_.inv()*e*w_)*R.from_quat(v)).as_quat(),i_)
        if name not in STAND: return
        sg=rig.gait.get('leg',1); E=lambda *a: R.from_euler('xyz',a,degrees=True); ex={'hips':E(0,-3*sg,3.*sg),'spine':E(0,2*sg,-4.*sg),'chest':E(0,1*sg,-2.*sg),'neck':E(0,0,2.*sg),'head':E(0,0,1.5*sg)}; st,rl=('L','R') if sg>0 else ('R','L'); ti=1.7*sg
        ex['thigh.'+st]=E(0,3*sg,-3.*sg+ti); ex['foot.'+st]=E(0,0,-ti); ex['thigh.'+rl]=E(-9,3*sg-9*sg,-3.*sg+ti-2*sg); ex['shin.'+rl]=E(17,0,0); ex['foot.'+rl]=E(-8,0,-ti+2*sg); wr={n: rig.W[rig.par[n]] if rig.par[n] else R.identity() for n in rig.names}
        if name in ('idle','nod','turn_head','smile','laugh','sad','blink','eyes_closed','angry','surprised'): ex.update({'forearm.L':E(5,0,0),'forearm.R':E(3,0,0),'hand.L':E(0,0,24),'hand.R':E(0,0,-24)})
        for n,e in ex.items():
            ts,v,i_=c.rot.get(n,(np.array([0.,c.T]),np.repeat(np.array([c.dq[n]]),2,0),'LINEAR')); c.rot[n]=(ts,((wr[n].inv()*e*wr[n])*R.from_quat(v)).as_quat(),i_)
        t,v=(c.tr[0],np.array(c.tr[1],float)) if c.tr else (np.array([0.,c.T]),np.repeat(np.array([c.t0],float),2,0)); v=v.copy(); v[:,0]+=.026*sg/c.k; c.tr=(t,v,'LINEAR')
CF=dict(w=dict(macro=dict(gender='female',height=.60,muscle=.36,weight=.28,race=(('asian',1.),)),shoes='shoes05',scale=dict(sh=(.004,.016),arm=.90,waist=.04),gait=YF),m=dict(macro=dict(height=.60,muscle=.44,weight=.34,race=(('asian',1.),)),shoes='shoes05',scale=dict(sh=(.022,.018),arm=.88,waist=.03),gait=dict(legs=1.,arms=.95,trunk=1.05,rate=.98,toe_out=5,elbows=-4,leg=1,lean=(-1,0,1))))
OP=dict(w=dict(pants=dict(rise=.085,waist=.02,hip=.10,crotch=.060,knee=.42,hemw=.37,len=-.060),top=dict(ease=.13,below=.030,sleevew=.175,cuffw=.122,neckw=.074,nfront=.058,nback=.012,necky=-.012,drop=.008,sleeve=.022,hemr=.80,cuffr=.74)),m=dict(pants=dict(rise=.055,waist=.02,hip=.09,crotch=.055,knee=.40,hemw=.35,len=-.050),top=dict(ease=.11,below=.050,sleevew=.190,cuffw=.132,neckw=.080,nfront=.062,nback=.012,necky=-.003,drop=.008,sleeve=.022,hemr=.80,cuffr=.72)))
CF['z']=dict(CF['w'],scale=dict(sh=(.026,.016),arm=.78,waist=.055,leg=.055),gait=dict(YF,abd=6,nod=1.5),shoes=os.environ.get('ZSHOE','shoes03')); OP['z']=dict(pants=None,top=dict(ease=.110,below=.018,sleevew=.158,cuffw=.132,neckw=.070,nfront=.034,nback=.010,necky=.000,drop=.000,sleeve=.002,hemr=1.,cuffr=1.,hemf=1.13,nip=.030,dart=.23))
OUT=os.environ.get('P3_OUT','./out/'); os.makedirs(OUT,exist_ok=True)
def rel(rig,M_): g={n:R.from_matrix(M_[i,:3,:3]) for i,n in enumerate(rig.names)}; return {n:(g[n]*g[rig.par[n]].inv() if rig.par[n] else g[n]) for n in rig.names}
def skinw(x,X,W,T=None,it=6):
    d,i=cKDTree(X).query(x,k=8); w=1/(d**2+2e-4); w/=w.sum(1,keepdims=True); o=(W[i]*w[...,None]).sum(1)
    if T is not None:
        from scipy.sparse import coo_matrix,diags; e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); e=np.r_[e,e[:,::-1]]; A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(x),)*2).tocsr(); A.data[:]=1; A=diags(1/np.asarray(A.sum(1)).ravel())@A
        for _ in range(it): o=.4*o+.6*(A@o)
    return o/o.sum(1,keepdims=True)
def sleash(rig,W):
    nm=[n.split('.')[0] for n in rig.names]; f=W[:,[i for i,n in enumerate(nm) if n in ('forearm','hand')]].sum(1); u=W[:,[i for i,n in enumerate(nm) if n=='upper_arm']].sum(1); return .10-.045*sm(.5,.9,u+f)-.030*sm(.3,.8,f)
def zsplit(s,S,kind,np_=0):
    nm=[n.split('.')[0] for n in s.rig.names]; W=s.col.W; lo=W[:,[i for i,n in enumerate(nm) if n in ('forearm','hand') or n.startswith('f_')]].sum(1); up=W[:,[i for i,n in enumerate(nm) if n=='upper_arm']].sum(1); leg=W[:,[i for i,n in enumerate(nm) if n in ('thigh','shin','foot','toe')]].sum(1)
    if kind=='p': S.split=[(np.arange(len(S.x)),np.where((lo+up)<.3)[0])]; return
    Wc=S.W if hasattr(S,'W') else S.Wt; a=Wc[:,[i for i,n in enumerate(nm) if n in ('upper_arm','forearm','hand') or n.startswith('f_')]].sum(1)>.55; sk=np.arange(len(W),len(W)+np_); S.split=[(np.where(a)[0],np.where((lo+up)>.25)[0]),(np.where(~a)[0],np.r_[np.where(lo<.3)[0],sk])]
SIT=('sit_down','stand_up','sit_idle','type','button_mash')
def seat_of(s,P):
    nm=[n.split('.')[0] for n in s.rig.names]; k=np.where((s.col.W[:,[i for i,n in enumerate(nm) if n=='thigh']].sum(1)>.5)|(s.col.W[:,nm.index('hips')]>.5))[0]; X=[s.col.at(M)[0][k] for M in (P[0],P[-1])]; h=[np.percentile(x[:,1],1.) for x in X]; M=P[int(np.argmin([-9,0]) if 0 else (0 if (P[0][nm.index('hips'),:3,:3]@s.rig.P['hips']+P[0][nm.index('hips'),:3,3])[1]<(P[-1][nm.index('hips'),:3,:3]@s.rig.P['hips']+P[-1][nm.index('hips'),:3,3])[1] else -1))]; x=s.col.at(M)[0][k]; hz=(M[nm.index('hips'),:3,:3]@s.rig.P['hips']+M[nm.index('hips'),:3,3])[2]; q=x[x[:,2]<hz+.25]; y=np.percentile(q[:,1],1.); print('seat',round(y,3),round(hz,3)); return y-.004,hz+.33
def lap(rig,S,M,X,seat):
    """a chair under her, and the cloth spans from thigh to thigh"""
    ix=rig.names.index; J=lambda n: M[ix(n),:3,:3]@rig.P[n]+M[ix(n),:3,3]; x=S.x; x0=x.copy()
    a=[J('thigh.L'),J('thigh.R')]; b=[J('shin.L'),J('shin.R')]; fl=[(q-p)[2]/np.linalg.norm(q-p) for p,q in zip(a,b)]; w=sm(.55,.85,min(fl))
    if w>0:
        t=[np.clip((x[:,2]-p[2])/max((q-p)[2],.05),0,1.15) for p,q in zip(a,b)]; l=[p+(q-p)*t_[:,None] for p,q,t_ in zip(a,b,t)]; u=(x[:,0]-l[1][:,0])/np.maximum(l[0][:,0]-l[1][:,0],.03); in_=(S.x0[:,2]>np.median(S.x0[:,2]))&(u>.0)&(u<1.)&(x[:,2]>a[0][2]+.05); yy=l[1][:,1]*(1-u)+l[0][:,1]*u+.050-.020*np.sin(np.pi*np.clip(u,0,1)); x[:,1]=np.where(in_,x[:,1]+(yy-x[:,1]).clip(0)*w,x[:,1])
    if seat: k=x[:,2]<seat[1]; x[:,1]=np.where(k,np.maximum(x[:,1],seat[0]),x[:,1])
    S.v+=(x-x0)*6.; 
class Dressed:
    def __init__(s,who):
        s.who=who; cf=CF[who]; s.V,s.fl,s.rig,s.G,s.W,s.b=body(cf); s.sh=garment('shoes',cf['shoes'],s.V,s.fl,s.W); s.bs,_=bodysurf(s.rig,s.W,s.b); P_=s.bs.P; T_=s.bs.T; e=np.concatenate([T_[:,[0,1]],T_[:,[1,2]],T_[:,[2,0]]]); e=np.r_[e,e[:,::-1]]
        from scipy.sparse import coo_matrix,diags
        A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(P_),)*2).tocsr(); A.data[:]=1; A=diags(1/np.asarray(A.sum(1)).ravel().clip(1))@A; ch=s.rig.P['upper_arm.L'][1]; w_=(sm(ch+.02,ch-.03,P_[:,1])*sm(s.rig.P['hips'][1]-.02,s.rig.P['hips'][1]+.03,P_[:,1])*(np.abs(P_[:,0])<.155))[:,None]; Q_=P_.copy()
        for _ in range(45 if who in 'wz' else 15): Q_=Q_+w_*.6*(A@Q_-Q_)
        if who in 'wz':                                                     # smooth front, as under a bra
            z_=w_[:,0]*(P_[:,2]>s.rig.P['chest'][2]+.03); i_=np.where(z_>.01)[0]; kd_=cKDTree(P_); d_,j_=kd_.query(P_[i_],k=160 if who=='w' else 500); g_=np.exp(-(d_/(.022 if who=='w' else .045))**2); ar_=np.zeros(len(P_)); np.add.at(ar_,T_.ravel(),np.repeat(np.linalg.norm(np.cross(P_[T_[:,1]]-P_[T_[:,0]],P_[T_[:,2]]-P_[T_[:,0]]),axis=1),3)); g_=g_*ar_[j_] if who=='z' else g_; m_=(P_[j_]*g_[...,None]).sum(1)/g_.sum(1)[:,None]; n_=tnorm(Q_,T_); m_=m_+np.array([0,0,.004 if who=='w' else .002]); Q_[i_]=Q_[i_]*(1-z_[i_])[:,None]+m_*z_[i_][:,None]
        if who=='z':                                                     # thin shoulder pads
            for sd in 'LR':
                sj=s.rig.P['upper_arm.'+sd]; sg_=1 if sd=='L' else -1; d_=Q_-(sj+np.array([-sg_*.004,.030,0])); w2=np.exp(-(d_/[.036,.05,.05])**2 @ np.ones(3))*(Q_[:,1]>sj[1]-.01); Q_=Q_+w2[:,None]*np.array([sg_*.001,.012,0])
        s.bs.P=Q_; Fs,_=C.quads(s.sh['sizes'],s.sh['fv'],s.sh['fuv']); Ts=np.concatenate([Fs[:,[0,1,2]],Fs[Fs[:,3]>=0][:,[0,2,3]]]); n=len(s.bs.P); s.col=Body(np.r_[s.bs.P,s.sh['P']],np.r_[s.bs.T,Ts+n],np.r_[s.bs.W,s.sh['W']]); s.idle=Clip(s.rig,s.G,'idle').pose(0.)
    def rest(s,h=.0085):
        who,rig,W,b,idle=s.who,s.rig,s.W,s.b,s.idle; rng=np.random.default_rng(1); Md,_,Pw=dresspose(rig,leg=8); bs=s.bs; X=bs.at(Md)[0]; Bd_=lbs(b['P'],W,Md)[b['keep']]; t=time.time(); o=OP[who]
        def settle(parts,pairs,T0,Xs,sx):
            P,T,Tu,UV,inv,off=weld(parts,pairs); E,L,Bd,Bl=rests(T,Tu,UV,None if sx is None else sx(UV)); S=Sim(P,T,E,L,Bd,Bl,.10,gap=.0045); S.g=0.; S.T0,S.Tu,S.UV,S.inv,S.off=T,Tu,UV,inv,off
            for k in range(45): S.step(Xs,Xs,T0,1/30,2,damp=.9)
            S.g=9.8; return S
        pa=None
        if who=='z':
            import mzd; nm_=[n.split('.')[0] for n in rig.names]; arm_=s.col.W[:,[i for i,n in enumerate(nm_) if n in ('upper_arm','forearm','hand') or n.startswith('f_')]].sum(1)>.3; XI=s.col.at(idle)[0]; S=mzd.skirt(rig,XI[~arm_],idle); hip_=lambda M_: (M_[rig.names.index('hips')]@np.r_[rig.P['hips'],1])[0]; Wp=mzd.skirtW(rig,S.x,S.v01,hip_(idle)); S.g=9.8; zsplit(s,S,'p'); S.leash=mzd.leash(S.v01)*.05
            for k in range(10): S.step(X,X,bs.T,1/30,3,damp=.9) if 0 else None
            t0_=S.x.copy()
            for k in range(30): S.step(XI,XI,s.col.T,1/30,4,damp=.9,tgt=t0_)
        else: pa,pr,inf=pants(rig,b['P'][b['keep']],h,o['pants'],rng,Md); S=settle(pa,pr,bs.T,X,None); S.ring=np.unique(S.inv[np.r_[np.array(pa[0][2]['waist']),np.array(pa[1][2]['waist'])+S.off[1]]]); S.leash[S.ring]=.003; S.hang(S.ring); Wp=skinw(S.x,X,bs.W,S.T0)
        ra,rc=rel(rig,Md),rel(rig,idle); hi=rig.names.index('hips'); root=idle[hi,:3,:3]@rig.P['hips']+idle[hi,:3,3]-rig.P['hips']; mid=lambda q: rig.pose({n:R.from_rotvec(ra[n].as_rotvec()*(1-q)+rc[n].as_rotvec()*q) for n in rig.names},root*q)[0]; TM=[mid(q) for q in np.linspace(0,1,45)]+[idle]*45
        cs=s.col; zsplit(s,S,'p') if who=='z' else None; XC=[cs.at(M_)[0] for M_ in TM]; i0=inv_lbs(S.x,Wp,idle if who=='z' else Md); PX=[lbs(i0,Wp,TM[0])]
        for k in range(1,len(TM)): PX.append(lbs(i0,Wp,TM[k])) if who=='z' else (S.step(XC[k-1],XC[k],cs.T,1/30,5,damp=.97,tgt=lbs(i0,Wp,TM[k])),PX.append(S.x.copy()))
        ta,tr,ti=top(rig,Bd_,h,o['top'],rng,Pw); cu=ti['cuff']; ax=ti['ax']
        def sx(UV): rb_=sm(ti['hem']+.055,ti['hem']+.045,UV[:,1]); q=np.c_[np.abs(UV[:,0]),UV[:,1]]; cf=sm(-.060,-.050,(q-cu)@ax)*(np.abs(q[:,0])>ti['hw']+.05); dt=1-o['top'].get('dart',0)*np.exp(-((UV[:,1]-ti['hem']-.135)/.055)**2)*(np.abs(UV[:,0])<ti['hw']+.02); return np.c_[dt*(1.-0)+0-(1-o['top']['hemr'])*rb_-(1-o['top']['cuffr'])*cf,1-(1-o['top']['cuffr'])*cf*.55]
        nb_=len(cs.P); T2=np.concatenate([cs.T,S.T0+nb_]); XX=[np.r_[a,c] for a,c in zip(XC,PX)]; Q=settle(ta,tr,T2,XX[0],sx); Wt=skinw(Q.x,X,bs.W,Q.T0,10); F_,K_=ta[0],ta[1]; nf=Q.inv[np.array(F_[2]['neck'])]; nb2=Q.inv[np.array(K_[2]['neck'])+Q.off[1]]; loop=np.r_[nf,nb2[::-1][1:-1]]; Q.ring=loop; Q.leash[loop]=.010; Q.hang(loop); Q.leash=np.minimum(np.where(Q.leash>0,Q.leash,.10),sleash(rig,Wt)); i1=inv_lbs(Q.x,Wt,Md); sf=sx(Q.UV); rib=np.zeros(len(Q.x)); np.maximum.at(rib,Q.inv,(sf.min(1)<(.97 if who!='z' else 0)).astype(float)); (setattr(Q,'Wt',Wt),zsplit(s,Q,'t',len(S.x)),setattr(Q,'gap',np.full(len(Q.x),.0095))) if who=='z' else None; Q.kB=Q.kB*(1+2*((rib[Q.Bd[:,0]]>0)&(rib[Q.Bd[:,1]]>0)))*(8. if who=='z' else 1.)
        for k in range(1,len(TM)): Q.step(XX[k-1],XX[k],T2,1/30,5,damp=.97,tgt=lbs(i1,Wt,TM[k]))
        (setattr(S,'leash',mzd.leash(S.v01)) if who=='z' else None); keep=lambda S,W_: dict(x=S.x,T=S.T0,Tu=S.Tu,UV=S.UV,inv=S.inv,E=S.E,L=S.L,Bd=S.Bd,Bl=S.Bl,kB=S.kB,anc=S.anc,ald=S.ald,ring=S.ring,leash=S.leash,W=W_)
        pickle.dump(dict(p=keep(S,Wp),t=dict(**keep(Q,Wt),rib=rib),nfront=[len(F_[0]),len(pa[0][0]) if pa else len(S.UV)],info=ti),open(f'{OUT}{who}_rest.pkl','wb')); print('rest',len(S.x),len(Q.x),round(time.time()-t,1)); pickle.dump(dict(x=np.r_[S.x,Q.x],T=np.r_[S.T0,Q.T0+len(S.x)],X=cs.at(idle)[0],BT=cs.T,ns=len(S.x)),open(f'v_{who}.pkl','wb'))
    def sims(s):
        d=pickle.load(open(f'{OUT}{s.who}_rest.pkl','rb')); o=[]
        for k in 'pt':
            q=d[k]; S=Sim(q['x'],q['T'],q['E'],q['L'],q['Bd'],q['Bl'],.1,gap=.0045,it=12); S.E,S.L,S.Bd,S.Bl,S.kB=q['E'],q['L'],q['Bd'],q['Bl'],q['kB']; S.anc,S.ald=q['anc'],q['ald']; S.leash=np.where(q['leash']>0,q['leash'],.10); S.leash=np.minimum(S.leash,sleash(s.rig,q['W'])) if k=='t' else S.leash; S.W=q['W']; S.bind=inv_lbs(q['x'],q['W'],s.idle); S.x0=q['x'].copy(); o.append(S)
            if s.who=='z': zsplit(s,S,k,len(o[0].x)); S.gap=np.full(len(S.x),.0095)
        return o
    def run(s,names=None,sub=5,ext=''):
        Sp,St=s.sims(); cs=s.col; T2=np.concatenate([cs.T,Sp.T+len(cs.P)]); t0=time.time()
        for a in s.G.g['animations']:
            n=a['name']; f=f'{OUT}{s.who}_{n}.npz'
            if (names and n not in names) or (not names and os.path.exists(f)): continue
            c=Clip(s.rig,s.G,n); m=max(int(round(c.T*FPS)),1); ts=np.linspace(0,c.T,m+1); P=[c.pose(t) for t in ts]
            if 0 and n in LIGHT: np.savez(f,t=np.array([0.,c.T]),p=np.zeros((2,len(Sp.x),3),'f4'),q=np.zeros((2,len(St.x),3),'f4')); continue
            lp=loops(c) and c.T<3.5; pre=[P[0]*a_+s.idle*(1-a_) for a_ in np.linspace(0,1,16)]+([P[0]]*8 if not lp else P[:-1]*(2 if c.T<1.5 else 1)); al=pre+P; 
            for S in (Sp,St): S.x=S.x0.copy(); S.v=np.zeros_like(S.x)
            X=cs.at(al[0])[0]; seat=seat_of(s,P) if s.who=='z' and n in SIT else None; Lk=Sp.leash.copy(); (setattr(Sp,'leash',Lk*(3.5 if n in SIT else 1.)) if s.who=='z' else None); rp=[];rt=[]
            for k in range(1,len(al)):
                X1=cs.at(al[k])[0]; p0=Sp.x.copy(); Sp.step(X,X1,cs.T,1/FPS,sub,damp=.985,tgt=lbs(Sp.bind,Sp.W,al[k])); Sp.x[:,1]=np.maximum(Sp.x[:,1],.006); (lap(s.rig,Sp,al[k],X1,seat) if s.who=='z' else None); St.step(np.r_[X,p0],np.r_[X1,Sp.x],T2,1/FPS,sub,damp=.985,tgt=lbs(St.bind,St.W,al[k])); X=X1; (St.x.__setitem__((slice(None),1),np.where(St.x[:,2]<seat[1]-.1,np.maximum(St.x[:,1],seat[0]+.006),St.x[:,1])) if s.who=='z' and seat else None)
                if k>=len(pre): rp.append(inv_lbs(Sp.x,Sp.W,al[k])-Sp.bind); rt.append(inv_lbs(St.x,St.W,al[k])-St.bind)
            Sp.leash=Lk
            rp,rt=np.stack(rp).astype('f4'),np.stack(rt).astype('f4')
            if lp:
                k=min(6,m//3)
                for r in (rp,rt): e=r[0]-r[-1]; r[-k-1:]+=np.linspace(0,1,k+1)[:,None,None]*e
            np.savez(f,t=ts,p=rp,q=rt); print(n,m+1,lp,np.abs(rp).max().round(3),np.abs(rt).max().round(3),round(time.time()-t0),flush=True)
if __name__=='__main__':
    D_=Dressed(sys.argv[1]); D_.rest() if sys.argv[2]=='rest' else D_.run(sys.argv[3].split(',') if len(sys.argv)>3 else None)
