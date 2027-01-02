"""satin trousers with a gathered waist. python tcloth.py rest | sim [clips]"""
from tbody import *; import pickle,time; from person import garment
O=dict(rise=.098,waist=.24,hip=.24,crotch=.092,knee=.58,hemw=.50,len=-.078); BAND=.036
class Dress:
    def __init__(s):
        from tmesh import skin
        q=skin(); s.rig,s.G,s.b,s.W=q.rig,q.G,q.b,q.Wb; s.sh=garment('shoes','shoes05',q.Vraw,q.fl,s.W); s.bs,_=bodysurf(s.rig,s.W,s.b); k=s.bs.P[:,1]<s.rig.P['chest'][1]+.12; keep=np.where(k)[0]; mp=np.full(len(k),-1); mp[keep]=np.arange(len(keep)); T=mp[s.bs.T]; T=T[(T>=0).all(1)]; s.bs=Body(s.bs.P[keep],T,s.bs.W[keep])
        Fs,_=C.quads(s.sh['sizes'],s.sh['fv'],s.sh['fuv']); Ts=np.concatenate([Fs[:,[0,1,2]],Fs[Fs[:,3]>=0][:,[0,2,3]]]); s.col=Body(np.r_[s.bs.P,s.sh['P']],np.r_[s.bs.T,Ts+len(s.bs.P)],np.r_[s.bs.W,s.sh['W']]); s.idle=Clip(s.rig,s.G,'idle').pose(0.)
    def rest(s,h=.0078):
        rig=s.rig; rng=np.random.default_rng(1); Md,_,Pw=dresspose(rig,leg=8); X=s.bs.at(Md)[0]; t=time.time(); pa,pr,inf=pants(rig,s.b['P'][s.b['keep']],h,O,rng,Md); P,T,Tu,UV,inv,off=weld(pa,pr); wy=inf['wy']; g=girth(s.b['P'][s.b['keep']],None,wy-.015,rad=.22)[0]; w0=np.abs(pa[0][0][pa[0][2]['waist'],0]).max(); f=(g*.985+.012)/4/w0; print('gather',round(f,2),'waist girth',round(g,2))
        sx=lambda U: np.c_[1-(1-f)*sm(wy-BAND-.006,wy-BAND+.002,U[:,1]),np.ones(len(U))]
        E,L,Bd,Bl=rests(T,Tu,UV,sx(UV)); S=Sim(P,T,E,L,Bd,Bl,.045,gap=.0045); S.g=0.
        for k in range(45): S.step(X,X,s.bs.T,1/30,2,damp=.9)
        S.g=9.8; ring=np.unique(inv[np.r_[np.array(pa[0][2]['waist']),np.array(pa[1][2]['waist'])+off[1]]]); S.leash[ring]=.003; S.hang(ring); W=skinw(S.x,X,s.bs.W,T)
        ra,rc=rel(rig,Md),rel(rig,s.idle); hi=rig.names.index('hips'); root=s.idle[hi,:3,:3]@rig.P['hips']+s.idle[hi,:3,3]-rig.P['hips']; mid=lambda q: rig.pose({n:R.from_rotvec(ra[n].as_rotvec()*(1-q)+rc[n].as_rotvec()*q) for n in rig.names},root*q)[0]; TM=[mid(q) for q in np.linspace(0,1,45)]+[s.idle]*50; cs=s.col; XC=[cs.at(M_)[0] for M_ in TM]; i0=inv_lbs(S.x,W,Md)
        for k in range(1,len(TM)): S.step(XC[k-1],XC[k],cs.T,1/30,5,damp=.97,tgt=lbs(i0,W,TM[k]))
        pickle.dump(dict(x=S.x,T=T,Tu=Tu,UV=UV,inv=inv,E=S.E,L=S.L,Bd=S.Bd,Bl=S.Bl,kB=S.kB,anc=S.anc,ald=S.ald,ring=ring,leash=S.leash,W=W,nf=len(pa[0][0]),info=inf,band=BAND),open(DR.OUT+'pants_rest.pkl','wb')); print('rest',len(S.x),round(time.time()-t,1))
    def run(s,names=None,sub=5):
        q=pickle.load(open(DR.OUT+'pants_rest.pkl','rb')); S=Sim(q['x'],q['T'],q['E'],q['L'],q['Bd'],q['Bl'],.1,gap=.0045,it=12); S.E,S.L,S.Bd,S.Bl,S.kB=q['E'],q['L'],q['Bd'],q['Bl'],q['kB']; S.anc,S.ald=q['anc'],q['ald']; S.leash=np.where(q['leash']>0,q['leash'],.10); W=q['W']; bind=inv_lbs(q['x'],W,s.idle); cs=s.col; t0=time.time()
        for a in s.G.g['animations']:
            n=a['name']; f=f'{DR.OUT}pants_{n}.npz'
            if (names and n not in names) or (not names and os.path.exists(f)): continue
            c=Clip(s.rig,s.G,n); m=max(int(round(c.T*FPS)),1); ts=np.linspace(0,c.T,m+1); P=[c.pose(t) for t in ts]; lp=loops(c) and c.T<3.5; pre=[P[0]*a_+s.idle*(1-a_) for a_ in np.linspace(0,1,16)]+([P[0]]*8 if not lp else P[:-1]*(2 if c.T<1.5 else 1)); al=pre+P; S.x=q['x'].copy(); S.v=np.zeros_like(S.x); X=cs.at(al[0])[0]; r=[]
            for k in range(1,len(al)):
                X1=cs.at(al[k])[0]; S.step(X,X1,cs.T,1/FPS,sub,damp=.985,tgt=lbs(bind,W,al[k])); S.x[:,1]=np.maximum(S.x[:,1],.006); X=X1
                if k>=len(pre): r.append(inv_lbs(S.x,W,al[k])-bind)
            r=np.stack(r).astype('f4')
            if lp: k=min(6,m//3); e=r[0]-r[-1]; r[-k-1:]+=np.linspace(0,1,k+1)[:,None,None]*e
            np.savez(f,t=ts,p=r); print(n,m+1,lp,np.abs(r).max().round(3),round(time.time()-t0),flush=True)
if __name__=='__main__': D_=Dress(); D_.rest() if sys.argv[1]=='rest' else D_.run(sys.argv[2].split(',') if len(sys.argv)>2 else None)
