"""what lies right under the skin, drawn into the height picture in millimetres: collar bones, neck muscles, veins, tendons, knuckles, nails, elbows, navel, nipples"""
from tpaint import *
HR=8.                                                                     # the height picture covers -4 to +4 mm
def onskin(c,Q,far=.03):
    """a hand-set line of points -> a smooth line on the skin"""
    from scipy.interpolate import splprep,splev
    P=c.d.P[:c.d.main]; kd=c.kd if hasattr(c,'kd') else c.__dict__.setdefault('kd',cKDTree(P)); Q=np.asarray(Q,float); k=min(3,len(Q)-1); tck,_=splprep(Q.T,s=0,k=k); C_=np.array(splev(np.linspace(0,1,160),tck)).T
    for _ in range(3): d,j=kd.query(C_,k=6); w=1/(d**2+1e-7); w/=w.sum(1,keepdims=True); C_=(P[j]*w[...,None]).sum(1); C_[1:-1]=.5*C_[1:-1]+.25*(C_[2:]+C_[:-2])
    return C_
class Relief:
    def __init__(a,c): a.c=c; a.h=np.zeros(len(c.PP),'f4'); a.v=np.zeros(len(c.PP),'f4'); a.T=cKDTree(c.PP)
    def line(a,C_,sig,amp,taper=(.12,.12),wob=0.,seed=0,vein=False):
        r=np.random.default_rng(seed); t=np.linspace(0,1,len(C_)); m=600; u=np.linspace(0,1,m); C_=np.stack([np.interp(u,t,C_[:,k]) for k in range(3)],1)
        if wob:
            tg=nrm_(np.gradient(C_,axis=0)); ix=a.c.kd.query(C_)[1]; n=a.c.d.N[ix]; b=nrm_(np.cross(tg,n)); L=np.linalg.norm(np.diff(C_,axis=0),axis=1).sum(); w=sum(np.sin(u*L*f+r.uniform(0,6.3))*q for f,q in ((120,.55),(260,.28),(520,.06))); C_=C_+b*(w*wob)[:,None]
        R_=sig*3; near=np.unique(np.concatenate(a.T.query_ball_point(C_[::3],R_+.002)).astype(int))
        if not len(near): return
        d,j=cKDTree(C_).query(a.c.PP[near]); s_=j/(m-1); f=sm(0,max(taper[0],1e-3),s_)*(1-sm(1-max(taper[1],1e-3),1,s_)); g=np.exp(-(d/sig)**2)*f
        if vein: a.h[near]=np.maximum(a.h[near],a.h[near]*0+amp*g+a.base[near]) if 0 else a.h[near]+amp*g*(1-np.clip(a.v[near],0,1)); a.v[near]=np.maximum(a.v[near],g)
        else: a.h[near]+=amp*g
    def blob(a,p,sig,amp): k=a.T.query_ball_point(p,3*max(np.atleast_1d(sig))); q=a.c.PP[k]-p; a.h[k]+=amp*np.exp(-((q/sig)**2).sum(1))
def relief(c):
    """-> height (mm), how much vein, nail mask"""
    c.kd=cKDTree(c.d.P[:c.d.main]); a=Relief(c); s=c.s; rg=s.rig.P; P,N=c.d.P[:c.d.main],c.d.N; S_=lambda *w: P[c.spot(w)[0]]; n_=len(c.PP); nail=np.zeros(n_,'f4'); red=np.zeros(n_,'f4'); ctr=lambda q: onskin(c,q)
    for q,sd in enumerate('LR'):
        sg=1 if sd=='L' else -1; k=q*40; cl=onskin(c,s.clav[q])
        a.line(cl,.0062,1.9,(.02,.25)); a.line(cl+[0,.0135,-.004],.0068,-1.3,(.05,.25)); a.line(cl+[0,-.0125,.003],.0070,-.7,(.10,.35))                       # collar bone
        no=s.clav[q][0]; m1=[no+[-sg*.010,.006,0],no+[sg*.004,.045,-.016],no+[sg*.026,.090,-.034]]; a.line(ctr(m1),.0060,1.1,(.02,.35)); a.line(ctr([p_+[sg*.015,-.004,0] for p_ in m1]),.0060,-.7,(.1,.35))             # neck muscle
        V=lambda *w,sig=.0016,amp=.75,sd_=0: a.line(ctr([S_(x[0],sd,x[1],x[2]) for x in w]),sig,amp,(.08,.14),.0011,k+sd_,True)
        V(('L',.95,35),('L',.74,48),('L',.50,40),('L',.26,58),('L',.04,62),('U',.85,58),('U',.66,48),('U',.48,40),sig=.0026,amp=.95,sd_=1); V(('L',.90,150),('L',.62,138),('L',.34,128),('L',.06,122),('U',.86,128),sig=.0023,amp=.70,sd_=2); V(('L',.82,92),('L',.55,98),('L',.30,84),('L',.06,64),sig=.0019,amp=.62,sd_=3); V(('L',.34,128),('L',.20,104),('L',.08,66),sig=.0021,amp=.68,sd_=4); V(('L',.97,-40),('L',.74,-22),('L',.48,-2),('L',.27,30),('L',.14,56),sig=.0021,amp=.70,sd_=5); V(('L',.60,-12),('L',.46,18),('L',.36,46),sig=.0017,amp=.5,sd_=6); V(('L',.72,50),('L',.58,74),('L',.44,90),sig=.0015,amp=.42,sd_=7)
        # back of the hand
        H=rg['hand.'+sd]; fk=['index','middle','ring','pinky']; K=[rg[f'f_{f}1.{sd}'] for f in fk]; ac=nrm(K[3]-K[0]); al=nrm(np.mean(K,0)-H); up=np.cross(ac,al); cu=np.mean([rg[f'f_{f}3.{sd}']-rg[f'f_{f}1.{sd}'] for f in fk],0); up=up if up@cu<0 else -up; top=lambda p_: P[(lambda I_: I_[np.argmin(np.linalg.norm(P[I_]-(p_+up*.016),axis=1)-.4*(N[I_]@up)*.01)])(np.array(cKDTree(P).query_ball_point(p_,.045)))]; c.hand=getattr(c,'hand',{}); c.hand[sd]=(up,al,ac)
        for i,p_ in enumerate(K): a.line(ctr([top(p_),top(p_*.5+H*.5),top(p_*.12+H*.88+ac*(.004*(i-1.5)*-1))]),.0023,.70,(.05,.35)); a.blob(top(p_),.0085,.9)
        for i in range(3): g0=(K[i]+K[i+1])/2; a.blob(top(g0-al*.004),.0070,-.9)
        m=lambda u,v: top(H+al*u*np.linalg.norm(np.mean(K,0)-H)+ac*v); rn=np.random.default_rng(5+q); E=lambda L_,i,amp=.75: a.line(ctr([m(u,v) for u,v in L_]),.0017,amp,(.06,.12),.0010,k+20+i,True)
        E([(.93,-.011),(.70,-.008),(.42,-.013),(.08,-.016)],0); E([(.95,.010),(.66,.007),(.40,-.002),(.18,-.010)],1); E([(.92,.030),(.64,.026),(.36,.016),(.05,.014)],2); E([(.70,-.008),(.58,.000),(.50,.008)],3,.5); E([(.66,.007),(.52,.016),(.36,.016)],4,.5)
        # finger joints, nails
        for f in fk+['thumb']:
            b=[rg[f'f_{f}{i}.{sd}'] for i in (1,2,3)]; fw=c.d.W[:c.d.main][:,[c.nm.index(f'f_{f}{i}.{sd}') for i in (1,2,3)]].sum(1)>.5; Pf,Nf=P[fw],N[fw]; 
            for j_,ax,w_,am in ((b[1],b[2]-b[0],.0068,.34),(b[2],b[2]-b[1],.0052,.24)):
                u=nrm(ax); dr=nrm(up-u*(up@u)) if f!='thumb' else None
                if dr is None: cu_=(b[2]-b[1])-(b[1]-b[0])*((b[2]-b[1])@(b[1]-b[0]))/((b[1]-b[0])@(b[1]-b[0])); dr=-nrm(cu_-u*(cu_@u)) if np.linalg.norm(cu_)>.002 else nrm(up-u*(up@u))
                I_=np.array(a.T.query_ball_point(j_,.022)); q_=c.PP[I_]-j_; t=q_@u; r_=q_-np.outer(t,u); on=sm(.15,.75,nrm_(r_)@dr); lat=r_@np.cross(u,dr); ph=(t+.0006*np.sin(lat*700+1)+lat**2*18)/.00175; z=np.exp(-(t/w_)**2)*on; a.h[I_]+=-am*z*np.exp(-((ph-np.round(ph))/.20)**2)*1.1+.22*z; red[I_]=np.maximum(red[I_],z*.8)
            u=nrm(b[2]-b[1]); tip=((Pf-b[2])@u).max(); 
            if f=='thumb': cu_=(b[2]-b[1])-(b[1]-b[0])*((b[2]-b[1])@(b[1]-b[0]))/((b[1]-b[0])@(b[1]-b[0])); dr=-nrm(cu_-u*(cu_@u)) if np.linalg.norm(cu_)>.002 else nrm(up-u*(up@u))
            else: dr=nrm(up-u*(up@u))
            c.nails=getattr(c,'nails',[])+[(sd,f,b[2],u,dr,tip)]; I_=np.array(a.T.query_ball_point(b[2]+u*tip*.6,.024)); q_=c.PP[I_]-b[2]; t=(q_@u)/tip; lat=q_@np.cross(u,dr); ht=q_@dr; W_=.0078 if f=='thumb' else .0056 if f!='pinky' else .0046; e=((t-.69)/.285)*1.; r4=(np.abs(e)**3.2+np.abs(lat/W_)**3.2)**(1/3.2); ok=(ht>.001); nl=sm(1.03,.95,r4)*ok; nail[I_]=np.maximum(nail[I_],nl); a.h[I_]+=ok*(-.34*np.exp(-((r4-1.03)/.060)**2)+.20*np.exp(-((r4-1.20)/.10)**2)*(t<.9))
        # elbow: folds over the point, crease in the bend
        B_=rg['forearm.'+sd]; A_=rg['upper_arm.'+sd]; u=nrm(rg['hand.'+sd]-A_); I_=np.array(a.T.query_ball_point(B_,.065)); q_=c.PP[I_]-B_; t=q_@u; bkw=nrm(np.array([0,0,-1.])-u*(-u[2])); r_=q_-np.outer(t,u); co=nrm_(r_)@bkw; lat=r_@np.cross(u,bkw); nz_=np.sin(lat*210+2)*.0011+np.sin(lat*90)*.0016; ph=(t+nz_)/.0052; z=np.exp(-((t+.004)/.017)**2)*sm(.45,.95,co); a.h[I_]+=-.42*z*np.exp(-((ph-np.round(ph))/.17)**2); red[I_]=np.maximum(red[I_],z); z=np.exp(-((lat)/.020)**2)*sm(.5,.9,-co); a.h[I_]+=-.45*z*np.exp(-((t-.002+lat**2*3)/.0011)**2)-.25*z*np.exp(-((t-.011+lat*.10)/.0010)**2)
        # nipple
        nip=s.nip*[1,1,1]; p_=P[np.argmin(np.linalg.norm(P-[sg*abs(nip[0]),nip[1],nip[2]],axis=1))]; I_=np.array(a.T.query_ball_point(p_,.02)); d=np.linalg.norm(c.PP[I_]-p_,axis=1); c.areola=getattr(c,'areola',[])+[(I_,sm(.0135,.0070,d+.0005*np.sin(c.PP[I_][:,0]*700+2)*np.sin(c.PP[I_][:,1]*900+1)))]; a.h[I_]+=1.9*sm(.0042,.0018,d)+.10*np.sin(d*5200)*sm(.012,.004,d)
    nv=s.nav; p_=P[np.argmin(np.linalg.norm(P-nv,axis=1)+(np.abs(P[:,0])>.01)*1)]; I_=np.array(a.T.query_ball_point(p_,.03)); q_=c.PP[I_]-p_; r_=np.hypot(q_[:,0]/.0062,q_[:,1]/.0088); a.h[I_]+=-3.2*sm(1.05,.25,r_)+.9*np.exp(-((r_-1.35)/.33)**2)*(1+.5*np.sign(q_[:,1])); c.navel=(I_,sm(1.1,.3,r_)); return a.h,a.v,nail,red
