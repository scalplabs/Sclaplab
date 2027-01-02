"""crossed arms with open hands: one hand lies on the other upper arm, the other is tucked under it. Solved against the body, saved as key poses for tbody.Clip"""
import os,sys; os.environ['NOARMS']='1'
from tmesh import *; from scipy.optimize import least_squares
nz=lambda x: x/np.linalg.norm(x); CH=[b+'.'+d for d in 'LR' for b in ('shoulder','upper_arm','forearm','hand')]; FG=lambda d: [f'f_{f}{k}.{d}' for f in ('thumb','index','middle','ring','pinky') for k in (1,2,3)]
def main():
    s=skin(); rg=s.rig; nm=rg.names; ix=nm.index; c=Clip(rg,s.G,'arms_crossed'); idl=Clip(rg,s.G,'idle'); t0=1.5; base={n:R.from_quat(c.quat(n,t0)) for n in nm}; b0={n:R.from_quat(c.quat(n,0.)) for n in nm}; root=c.hips(t0); W=s.W; arm=W[:,[i for i,n in enumerate(nm) if n.split('.')[0] in ('upper_arm','forearm','hand') or n.startswith('f_')]].sum(1); tor=np.where((arm<.25)&(s.P[:,1]>.95)&(s.P[:,1]<1.47))[0]
    flat={}
    for d in 'LR':
        for n in FG(d): q=R.from_quat(idl.quat(n,0.)); z=rg.W[rg.par[n]].inv()*rg.W[n]; rel_=(z.inv()*q).as_rotvec(); flat[n]=z*R.from_rotvec(rel_*(.9 if 'thumb' in n else .75))
    for d in 'LR':                                                       # fingers side by side
        P_=rg.P; mdir=lambda f: nz(P_[f'f_{f}3.{d}']-P_[f'f_{f}1.{d}']); pn=nz(np.cross(P_['f_middle1.'+d]-P_['hand.'+d],P_['f_pinky1.'+d]-P_['f_index1.'+d]))
        for f in ('index','ring','pinky'):
            a=mdir(f); b=mdir('middle'); a=nz(a-pn*(a@pn)); b=nz(b-pn*(b@pn)); an=np.arctan2(np.cross(a,b)@pn,a@b)*.85; n=f'f_{f}1.{d}'; wp=rg.W[rg.par[n]]; flat[n]=wp.inv()*R.from_rotvec(pn*an)*wp*flat[n]
    bb=dict(base); bb.update(flat); M0=rg.matrices({n:q.as_quat() for n,q in bb.items()},root); TX=lbs(s.P[tor],W[tor],M0); allF=np.r_[s.F[:,:3],s.F[s.F[:,3]>=0][:,[0,2,3]]]; N=tnorm(lbs(s.P,W,M0),allF)[tor]; kd=cKDTree(TX)
    def sdf(p): d,i=kd.query(p,k=3); return ((p[:,None]-TX[i])*N[i]).sum(-1).mean(1)
    def fk(v,src):
        r=dict(src); r.update(flat)
        for i,n in enumerate(CH): r[n]=src[n]*R.from_rotvec(v[3*i:3*i+3])
        M=rg.matrices({n:q.as_quat() for n,q in r.items()},root); J={n:M[ix(n)][:3,:3]@rg.P[n]+M[ix(n)][:3,3] for n in nm if n.split('.')[0] in ('upper_arm','forearm','hand') or n.startswith('f_')}; return r,M,J
    def palm(J,d): a=J['f_middle1.'+d]-J['hand.'+d]; b=J['f_pinky1.'+d]-J['f_index1.'+d]; n=np.cross(a,b); return n/np.linalg.norm(n)*(1 if d=='L' else -1)
    _,_,JB=fk(np.zeros(24),b0); print('palm rest L (should point to the thigh, -x)',palm(JB,'L').round(2),'R',palm(JB,'R').round(2)); SG=-1 if palm(JB,'L')[0]>0 else 1
    seg=lambda a,b,n: a+(b-a)*np.linspace(0,1,n)[:,None]
    def solve(tg,src,x0=None,final=True):
        def f(v):
            r,M,J=fk(v,src); e=[]
            for n,(p,w) in tg['J'].items(): e.append((J[n]-np.array(p))*w)
            for d,(q,w) in tg['palm'].items(): e.append((palm(J,d)*SG-nz(np.array(q,float)))*w)
            for d in 'LR':
                fa=seg(J['forearm.'+d],J['hand.'+d],7); rf=np.linspace(.046,.029,7); ha=np.concatenate([seg(J['hand.'+d],J['f_middle1.'+d],3)[1:],[J['f_index1.'+d],J['f_pinky1.'+d],J['f_middle2.'+d],J['f_middle3.'+d],J['f_index3.'+d],J['f_pinky3.'+d]]]); rh=np.r_[.017,.015,.013,.012,.010,.009,.009,.009]; P=np.r_[fa,ha]; r_=np.r_[rf,rh]; e.append((r_-sdf(P)).clip(0)*30)
            o=lambda d: np.r_[seg(J['forearm.'+d],J['hand.'+d],9),[J['f_middle1.'+d]]]; RR=np.r_[np.linspace(.046,.029,9),.017]; D=np.linalg.norm(o('L')[:,None]-o('R')[None],axis=-1); e.append(((RR[:,None]+RR[None]-D).clip(0)*25).ravel())
            for d,q in (('L','R'),('R','L')):                                   # hand against the other upper arm
                ua=seg(J['upper_arm.'+q],J['forearm.'+q],9); ha=np.array([J['f_middle1.'+d],J['f_index1.'+d],J['f_pinky1.'+d],J['f_middle2.'+d],J['f_middle3.'+d],J['f_index3.'+d],J['f_pinky3.'+d],J['hand.'+d]]); D=np.linalg.norm(ha[:,None]-ua[None],axis=-1); rr=np.linspace(.062,.048,9)[None]+np.r_[.013,.012,.011,.008,.006,.006,.006,.024][:,None]; e.append(((rr-D).clip(0)*25).ravel())
            V=v.reshape(8,3); lim=np.array([.35,.05,.10,.22]*2)[:,None]; e.append((V*lim*[1,1,1]).ravel()); return np.concatenate(e)
        r=least_squares(f,np.zeros(24) if x0 is None else x0,max_nfev=60,diff_step=1e-4); R_,M,J=fk(r.x,src); print('cost',round(r.cost,4),{k:(J[k]*1).round(3).tolist() for k in ('forearm.L','hand.L','f_middle3.L','forearm.R','hand.R','f_middle3.R')}); return r.x,R_
    # the left arm lies over the right one, its hand on the right upper arm; the right hand is tucked under the left arm
    fin=dict(J={'forearm.L':((.275,1.170,.105),11),'hand.L':((-.035,1.235,.222),9),'f_middle1.L':((-.130,1.275,.195),9),'f_middle3.L':((-.205,1.315,.130),11),'forearm.R':((-.255,1.165,.100),8),'hand.R':((.035,1.205,.165),8),'f_middle1.R':((.125,1.235,.120),9),'f_middle3.R':((.178,1.262,.045),14)},palm={'L':((-.1,0,-1),.6),'R':((-.5,0,-1),.3)})
    mid=dict(J={'forearm.L':((.262,1.150,.085),6),'hand.L':((.060,1.160,.335),6),'forearm.R':((-.262,1.155,.085),6),'hand.R':((-.080,1.130,.275),6)},palm={'L':((-.3,-.2,-1),.2),'R':((.3,-.2,-1),.2)})
    x1,F=solve(fin,base); x2,Mi=solve(mid,base)
    keys=CH+FG('L')+FG('R'); np.savez(os.path.join(os.path.dirname(os.path.abspath(__file__)),'arms.npz'),names=np.array(keys),mid=np.array([Mi[n].as_quat() for n in keys]),fin=np.array([F[n].as_quat() for n in keys]))
if __name__=='__main__': main()
