"""short sides and back, textured top combed forward into a short fringe"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h+"/../person2",_h+"/../person3",_h]
from hairs import *
LINE=[(0,.0560),(10,.0572),(22,.0578),(34,.0560),(44,.0500),(51,.0400),(57,.0250),(61,.0050),(64,-.016),(67,-.028),(75,-.031),(78,-.012),(82,.006),(98,.006),(106,-.016),(116,-.038),(128,-.050),(145,-.059),(165,-.063),(180,-.061)]
def fringe(sc,r,hz):
    """front hair combed to his left: it lifts off the hairline, runs across the forehead and drops lower the further left it gets; many fine locks, each thinning out to single hairs"""
    c,e=sc.c,sc.e; A,Na,da=sc.roots(9000,r); O=[]; m=16; t=np.linspace(0,1,m); N_=46
    xs=np.concatenate([np.linspace(-.054,.050,N_)+r.normal(0,.0012,N_) for _ in range(3)]); row=np.repeat([0,1,2],N_)
    grp=np.interp(xs+.003*np.sin(xs*900),np.linspace(-.056,.054,13),r.normal(0,1,13)); g2=np.interp(xs,np.linspace(-.056,.054,20),r.normal(0,1,20))
    for x,b,g_,h_ in zip(xs,row,grp,g2):
        dp=r.uniform(.002,.030)*(.35+.65*b/2)+.002; j=np.argmin(np.abs(A[:,0]-x)+np.abs(da-dp)*.9+(A[:,2]<c[2]+.015)*1.); p=A[j].copy(); l_=sm(-.045,.040,x); ed=sm(.034,.052,np.abs(x))
        L=(.040+.020*l_+.9*dp)*(1+.16*g_+.11*r.normal())*(1-.22*ed*(x>0)); sx=1.55-.75*l_+.16*h_+r.normal(0,.05); sy=.22+.95*l_**1.3+.12*g_; seg=L/(m-1); C=[p.copy()]; d0=None; top_=(.0082+.0016*b)*(1+.05*g_+.03*r.normal()); L=min(L,.060)
        for k in range(1,m):
            u=k/(m-1); h,nn,_=sc.near(p[None]); nn=nn[0]; f=np.array([sx*(1-.35*u),-sy*(.25+1.05*u),.45*(1-u)]); f=nz(f-nn*(f@nn)); want=top_*np.sin(np.pi*min(u/.98,1)**.72)+.0012+.0026*u*l_; up=np.clip((want-h[0])/seg,-.75,.50 if k<3 else .62); d=f*np.sqrt(1-up*up)+nn*up; d=nz(d if d0 is None else d*.45+d0*.55); d0=d; p=p+d*seg; C.append(p.copy())
        C=np.array(C); T=nz(np.gradient(C,axis=0)); h,nn,_=sc.near(C); S_=nz(np.cross(T,nn)); n=int(hz*r.uniform(.7,1.2)); w=.0062*r.uniform(.8,1.25); a=r.normal(0,.55,n).clip(-1.5,1.5); q=r.normal(0,.6,n); cut=(r.beta(2.6,1.4,n)*.50+.50)*(1+.10*r.normal()); cv=(1-sm(.30,1.05,t)*.62)
        u=t[None]*cut[:,None]*(m-1); i=np.minimum(u.astype(int),m-2); g=(u-i)[...,None]; I=lambda Y: Y[i]*(1-g)+Y[i+1]*g; pv=np.interp(u/(m-1),t,cv)[...,None]; H=I(C)+I(S_)*(a*w)[:,None,None]*pv+I(nn)*(q*.0014)[:,None,None]*pv
        jr=(S_[0]*r.normal(0,.0060,(n,1))+T[0]*r.normal(0,.0060,(n,1)))[:,None]; H+=jr*(1-sm(.0,.75,t))[None,:,None]; bend=r.normal(0,.0010,(n,1,1)); H+=I(S_)*bend*(t[None,:,None]**2); H+=.00016*np.sin(t[None,:,None]*r.uniform(2,8,(n,1,1))+r.uniform(0,6.28,(n,1,3)))*t[None,:,None]; st=r.random(n)<.03; H[st]+=nz(r.normal(0,1,(st.sum(),1,3))*[1,.4,.5])*(t[None,:,None]**1.5)*r.uniform(.001,.004,(st.sum(),1,1)); h,nn2,_=sc.near(H); H+=nn2*((.0006-h).clip(0)*sm(0,.1,t)[None])[...,None]; H-=nn2*(h.clip(0)*np.r_[1.,.55,.2,np.zeros(m-3)][None])[...,None]; O.append(H[:,np.linspace(0,m-1,14).round().astype(int)] if 0 else np.stack([np.stack([np.interp(np.linspace(0,1,14),t,H_[:,k]) for k in range(3)],1) for H_ in H]))
    return np.concatenate(O)
def crop(V,seed=4,n=104000):
    r=np.random.default_rng(seed); sc=Scalp(V,LINE,noise=.0035); R0,N0,d0=sc.roots(2400,r); c,e=sc.c,sc.e; cr=c+[-.012,.070,-.060]
    def parts(R): y=R[:,1]-e[1]; z=R[:,2]-c[2]; return sm(.036+.012*sm(-.01,-.07,z),.088+.010*sm(-.01,-.07,z),y),sm(-.03,.05,z)
    def field(R):
        top,fr=parts(R); q=R-cr; out=nz(q*[1,0,1]); cu=nz(np.stack([-q[:,2],0*q[:,0],q[:,0]],1)); fw=np.stack([.15+.85*sm(-.065,-.005,R[:,0])+2.0*R[:,0]*sm(0,.05,R[:,0]),-.04*fr,.72+0*fr],1); fl=sm(.02,.085,R[:,2]-c[2]); eg=sm(.030,.070,np.abs(R[:,0])); fw=fw+np.stack([.9*np.sign(R[:,0])*eg,-1.5*eg,0*eg],1); fw=fw+np.stack([.25*fl,-.05*fl,0*fl],1)
        d=((out*.8+cu*.35)*(1-fr)[:,None]+nz(fw)*fr[:,None])*top[:,None]+np.array([0,-1.,-.42])*(1-top)[:,None]; return nz(d)
    def setup(R,N): top,fr=parts(R); return nz(field(R)+N*(.45+.55*top)[:,None]),top,fr
    D,top,fr=setup(R0,N0); dep=sc.depth(R0); az=np.arctan2(R0[:,0],R0[:,2]-c[2])
    # locks: neighbours share length, height and direction
    K=r.choice(len(R0),170,replace=False); lk=cKDTree(R0[K]*[1,1,.8]).query(R0*[1,1,.8])[1]; lr=r.normal(0,1,(170,5)).clip(-1.6,1.6); q=lr[lk]
    side=.0026+.0130*sm(.002,.050,dep)+.010*sm(.05,.09,dep); LEN=side*(1-top)+top*(.046-.013*sm(.02,.07,R0[:,2]-c[2]))*(1+.13*q[:,0]); LEN*=1+top*sm(.02,.07,R0[:,2]-c[2])*(.22+.14*q[:,2]).clip(-.1,.5); LEN*=r.uniform(.93,1.07,len(R0)); hm=(.0008+.0032*sm(0,.06,dep))*(1-top)+top*(.0150+.0030*fr)*(1+.09*q[:,1]); hm*=1-.62*top*sm(.030,.066,np.abs(R0[:,0]))
    jt=((.055+0*R0[:,2])[:,None]*q[:,2:5]*[1,.3,.5]+.02*r.normal(0,1,R0.shape))*top[:,None]+(.16*q[:,2:5]*[1,.25,.6])*(1-top)[:,None]; G=comb(sc,R0,N0,field,LEN,hm,n=16,jit=jt)
    # the front edge is uneven: some locks shorter, some turned aside
    # fringe: leaves the head at the hairline and falls a little over the forehead, ends turned to his left
    t=np.linspace(0,1,16)[None,:,None]; f=top*sm(.030,.066,R0[:,2]-c[2]); up=f[:,None,None]*(np.array([.15,.60,.35])*np.sin(np.pi*np.clip(t,0,1)*.85)*.0100+np.array([.55,-.55,.30])*(t**2.0)*.0095*(1+.9*q[:,3])[:,None,None].clip(.1,2.4))*(1+.35*q[:,1])[:,None,None]; G=G+up*.22
    R,N,dR=sc.roots(int(n*1.12),r,.016,-.005); nb_=sm(95,118,np.degrees(np.abs(np.arctan2(R[:,0],R[:,2]-c[2])))); k=r.random(len(R))<1-nb_*(1-sm(-.006,.036,dR)); R,N,dR=R[k][:n],N[k][:n],dR[k][:n]; tp,_f=parts(R); k=tp+r.normal(0,.34,len(R))>.45; o=np.ones(len(R0),int); f_=lambda i,**q_: fill(sc,G,R0,o,R[i],N[i],np.ones(i.sum(),int),r,m=14,**q_)
    P=np.concatenate([f_(k,clump=13,cl=.40,frizz=.00022,wave=.00035,cut=(.70,1.08),fly=.0),f_(~k,clump=26,cl=.58,frizz=.0004,wave=.0013,cut=(.58,1.08),fly=.0,lift=.0003)]); tp=np.r_[tp[k],tp[~k]]; Fz=fringe(sc,np.random.default_rng(seed+7),190); P=np.concatenate([P,Fz]); tp=np.r_[tp,np.ones(len(Fz))]
    o_=sc.near(cr[None])[1][0]; d0_=np.linalg.norm(P[:,0]-(cr-o_*sc.near(cr[None])[0][0]),axis=1); i_=np.where(d0_<.045)[0]; i_=r.choice(i_,int(len(i_)*1.5)); Q=P[i_]; rt=Q[:,:1]; _,nw,_=sc.near(Q[:,0]); th=r.normal(0,.26,len(Q)); v=Q-rt; ax=nw[:,None]; ca,sa=np.cos(th)[:,None,None],np.sin(th)[:,None,None]; v=v*ca+np.cross(np.broadcast_to(ax,v.shape),v)*sa+ax*(v*ax).sum(-1,keepdims=True)*(1-ca); tg=r.normal(0,.0040,(len(Q),3)); tg-=nw*(tg*nw).sum(1)[:,None]; Q=rt+v+tg[:,None]; h,nn,_=sc.near(Q); Q+=nn*((.0008-h).clip(0))[...,None]; P=np.concatenate([P,Q]); tp=np.r_[tp,tp[i_]]         # the crown is filled crosswise, no bare skin at the whorl
    b=Scalp(V,[(a,h-.003) for a,h in LINE],noise=.003); q_,nq,_=b.roots(1500,r,.006); k=(b.depth(q_)<.006); q_,nq=q_[k],nq[k]; D2=setup(q_,nq)[0]; l=r.uniform(.003,.009,len(q_)); t=np.linspace(0,1,14)[None,:,None]; B=q_[:,None]+D2[:,None]*t*l[:,None,None]+np.array([0,-.3,0])*(t**2)*l[:,None,None]; h,nn,_=sc.near(B); B+=nn*(.0009-h).clip(0)[...,None]
    return dict(P=P,baby=B,guides=G,scalp=sc,R0=R0,top=tp)

if __name__=='__main__':
    import os,time,sys; from tmesh import skin; t=time.time(); H=crop(skin().g); np.savez(os.environ['P3_OUT']+'hair.npz',P=H['P'].astype('f4'),baby=H['baby'].astype('f4'),top=H['top']); print('hairs',len(H['P']),round(time.time()-t,1))
