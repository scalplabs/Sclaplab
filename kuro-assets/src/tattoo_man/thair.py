"""short sides and back, textured top combed forward into a short fringe"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h+"/../person2",_h+"/../person3",_h]
from hairs import *
LINE=[(0,.0610),(10,.0615),(22,.0620),(34,.0595),(44,.0515),(51,.0400),(57,.0250),(62,.0040),(66,-.018),(70,-.034),(73,-.034),(76,-.014),(81,.006),(98,.006),(106,-.016),(116,-.038),(128,-.056),(145,-.068),(165,-.073),(180,-.071)]
def crop(V,seed=4,n=98000):
    r=np.random.default_rng(seed); sc=Scalp(V,LINE,noise=.0035); R0,N0,d0=sc.roots(2400,r); c,e=sc.c,sc.e; cr=c+[-.012,.070,-.060]
    def parts(R): y=R[:,1]-e[1]; z=R[:,2]-c[2]; return sm(.036+.012*sm(-.01,-.07,z),.088+.010*sm(-.01,-.07,z),y),sm(-.03,.05,z)
    def field(R):
        top,fr=parts(R); q=R-cr; out=nz(q*[1,0,1]); cu=nz(np.stack([-q[:,2],0*q[:,0],q[:,0]],1)); fw=np.stack([.55+0*fr+2.0*R[:,0]*sm(0,.05,R[:,0]),-.04*fr,.90+0*fr],1); fl=sm(.02,.085,R[:,2]-c[2]); eg=sm(.030,.070,np.abs(R[:,0])); fw=fw+np.stack([.9*np.sign(R[:,0])*eg,-1.5*eg,0*eg],1); fw=fw+np.stack([.25*fl,-.05*fl,0*fl],1)
        d=((out*.8+cu*.35)*(1-fr)[:,None]+nz(fw)*fr[:,None])*top[:,None]+np.array([0,-1.,-.42])*(1-top)[:,None]; return nz(d)
    def setup(R,N): top,fr=parts(R); return nz(field(R)+N*(.45+.55*top)[:,None]),top,fr
    D,top,fr=setup(R0,N0); dep=sc.depth(R0); az=np.arctan2(R0[:,0],R0[:,2]-c[2])
    # locks: neighbours share length, height and direction
    K=r.choice(len(R0),170,replace=False); lk=cKDTree(R0[K]*[1,1,.8]).query(R0*[1,1,.8])[1]; lr=r.normal(0,1,(170,5)).clip(-1.6,1.6); q=lr[lk]
    side=.0050+.0110*sm(.0,.045,dep)+.010*sm(.05,.09,dep); LEN=side*(1-top)+top*(.046-.013*sm(.02,.07,R0[:,2]-c[2]))*(1+.13*q[:,0]); LEN*=r.uniform(.93,1.07,len(R0)); hm=(.0012+.0046*sm(0,.06,dep))*(1-top)+top*(.0150+.0030*fr)*(1+.20*q[:,1]); hm*=1-.62*top*sm(.030,.066,np.abs(R0[:,0]))
    jt=(.20*q[:,2:5]*[1,.3,.5]+.05*r.normal(0,1,R0.shape))*top[:,None]; G=comb(sc,R0,N0,field,LEN,hm,n=16,jit=jt)
    # fringe: leaves the head at the hairline and falls a little over the forehead, ends turned to his left
    t=np.linspace(0,1,16)[None,:,None]; f=top*sm(.030,.066,R0[:,2]-c[2]); up=f[:,None,None]*(np.array([.15,.60,.35])*np.sin(np.pi*np.clip(t,0,1)*.85)*.0100+np.array([.40,.05,.35])*(t**2.2)*.0060)*(1+.35*q[:,1])[:,None,None]; G=G+up
    R,N,dR=sc.roots(n,r,.008,-.003); tp,_f=parts(R); k=tp+r.normal(0,.20,len(R))>.45; o=np.ones(len(R0),int); f_=lambda i,**q_: fill(sc,G,R0,o,R[i],N[i],np.ones(i.sum(),int),r,m=14,**q_)
    P=np.concatenate([f_(k,clump=26,cl=.72,frizz=.0004,wave=.0016,cut=(.72,1.05),fly=.004),f_(~k,clump=5,cl=.16,frizz=.0002,wave=.0003,cut=(.62,1.04),fly=.0,lift=.0003)]); tp=np.r_[tp[k],tp[~k]]
    b=Scalp(V,[(a,h-.003) for a,h in LINE],noise=.003); q_,nq,_=b.roots(1500,r,.006); k=(b.depth(q_)<.006); q_,nq=q_[k],nq[k]; D2=setup(q_,nq)[0]; l=r.uniform(.003,.009,len(q_)); t=np.linspace(0,1,14)[None,:,None]; B=q_[:,None]+D2[:,None]*t*l[:,None,None]+np.array([0,-.3,0])*(t**2)*l[:,None,None]; h,nn,_=sc.near(B); B+=nn*(.0004-h).clip(0)[...,None]
    return dict(P=P,baby=B,guides=G,scalp=sc,R0=R0,top=tp)

if __name__=='__main__':
    import os,time,sys; from tmesh import skin; t=time.time(); H=crop(skin().g); np.savez(os.environ['P3_OUT']+'hair.npz',P=H['P'].astype('f4'),baby=H['baby'].astype('f4'),top=H['top']); print('hairs',len(H['P']),round(time.time()-t,1))
