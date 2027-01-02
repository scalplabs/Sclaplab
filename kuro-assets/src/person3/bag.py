"""the shoulder bag: soft dark wine leather, one strap. its own file; worn on the left shoulder"""
from dress import *; import mzd; from glbout import Out; import hairs as HS
d=pickle.load(open(f'{OUT}z_rest.pkl','rb')); D=Dressed('z'); q=d['t']; X=q['x']; N=tnorm(X,q['T']); N=N if ((X-X.mean(0))*N).sum()>0 else -N; kd=cKDTree(X)
ix=D.rig.names.index; M=D.idle; sj=M[ix('upper_arm.L'),:3,:3]@D.rig.P['upper_arm.L']+M[ix('upper_arm.L'),:3,3]; top=sj+[-.006,.030,-.004]; print('shoulder',sj)
# body: rows from top to bottom, each a rounded loop in (z,x)
yt=sj[1]-.270; cz=sj[2]-.055; H,n=.165,72; arm_=q['W'][:,[i for i,x in enumerate(D.rig.names) if x.split('.')[0] in ('upper_arm','forearm','hand')]].sum(1); k_=(arm_<.3)&(X[:,1]<yt)&(X[:,1]>yt-H*.8)&(np.abs(X[:,2]-cz)<.07); cx=float(np.percentile(X[k_,0],97))+.030; cx=min(cx,sj[0]+.066); print('bag at',cx,yt,cz,'arm x',X[(arm_>.8)&(X[:,1]<yt)&(X[:,1]>yt-H)&(X[:,0]>0),0].min()); th=np.arange(n)/n*2*np.pi; rows=[]; sgp=lambda v,p: np.sign(v)*np.abs(v)**p
prof=[(-.010,.60,.35),(-.004,.90,.62),(.000,.985,.74),(.006,1.0,.80),(.030,1.02,.92),(.060,1.05,1.0),(.090,1.075,1.02),(.118,1.08,1.0),(.138,1.06,.93),(.152,1.01,.80),(.161,.93,.62),(.165,.80,.40),(.166,.5,.2),(.166,.02,.01)]
for h,a,b in prof:
    z=sgp(np.cos(th),.62)*.122*a; x=sgp(np.sin(th),.80)*.034*b; sag=.012*np.cos(z/.122*np.pi/2)*(h<.02); wr=.0016*np.sin(z*90+h*60)*np.exp(-((h-.05)/.04)**2)*np.sign(x); rows.append(np.stack([cx+x+wr,yt-h-sag,cz+z],1))
m=len(rows); P=np.concatenate(rows); I=np.arange(m*n).reshape(m,n); J=np.roll(I,-1,1); F=np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4); c=P.mean(0); nn=np.cross(P[F[n*5,1]]-P[F[n*5,0]],P[F[n*5,3]]-P[F[n*5,0]]); F=F if nn@(P[F[n*5,0]]-c)>0 else F[:,::-1]
F=np.r_[F,[[*(I[0,[k,(k+1)%n]]),I[0,(n-k-1)%n],I[0,(n-k)%n]] for k in range(1,n//2-1)]]
# strap: ring, front of the shoulder, over it, back, ring
za,zb=cz+.104,cz-.104; Cv=np.array([[cx-.004,yt+.016,za],[cx-.046,yt+.10,za+.008],[top[0]-.036,top[1]-.085,sj[2]+.074],[top[0]-.030,top[1]-.010,sj[2]+.044],[top[0]-.028,top[1]+.012,sj[2]],[top[0]-.026,top[1]-.010,sj[2]-.045],[top[0]-.020,top[1]-.085,sj[2]-.078],[cx-.016,yt+.10,zb+.010],[cx-.004,yt+.016,zb]]); from scipy.interpolate import CubicSpline
L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Cv,axis=0),axis=1))]; S=CubicSpline(L/L[-1],Cv)(np.linspace(0,1,90)); k2_=(arm_<.55)|(X[:,1]>sj[1]-.01); X,N=X[k2_],N[k2_]; kd=cKDTree(X)
for _ in range(60):
    dd,j=kd.query(S); h=((S-X[j])*N[j]).sum(1); S[1:-1]+=(N[j]*((.0075-h).clip(0)*(dd<.05))[:,None])[1:-1]; S[1:-1]=.5*S[1:-1]+.25*(S[2:]+S[:-2])
dd,j=kd.query(S); h=((S-X[j])*N[j]).sum(1); S+=N[j]*((.0060-h).clip(0)*(dd<.05))[:,None]
t=HS.nz(np.gradient(S,axis=0)); up=N[j].copy(); up[dd>.06]=[1,0,0]; u9=np.linspace(0,1,90)[:,None]; fr=HS.sm(.40,.28,u9) if 0 else 1-HS.sm(.26,.40,u9); bk=HS.sm(.60,.74,u9); up=HS.nz(up*(1-fr)*(1-bk)+fr*np.array([.22,0,1.])+bk*np.array([.35,0,-1.]))      # the strap stays flat to the front, it does not turn on its edge

for _ in range(12): up=HS.nz(up+.5*(np.r_[up[1:],up[-1:]]+np.r_[up[:1],up[:-1]]))
up=HS.nz(up-(up*t).sum(1,keepdims=True)*t); sd=np.cross(t,up); sec=[(-.0085,-.0016),(-.0095,0),(-.0085,.0016),(0,.0021),(.0085,.0016),(.0095,0),(.0085,-.0016),(0,-.0019)]; SP=np.stack([S+sd*a+up*b for a,b in sec],1); k=len(sec); I=np.arange(90*k).reshape(90,k); J=np.roll(I,-1,1); SF=np.stack([I[:-1],I[1:],J[1:],J[:-1]],-1).reshape(-1,4); nn=np.cross(SP[1,3]-SP[0,3],SP[0,4]-SP[0,3]); SF=SF if nn@up[0]>0 else SF[:,::-1]
hw=[];hf=[];b=0
for z in (za,zb):
    a=np.arange(40)/40*2*np.pi; C_=np.stack([np.full(40,cx),yt+.009+.0095*np.sin(a),z+.0125*np.cos(a)],1); v,f=mzd.tube(C_,.0015,8,True); hw.append(v);hf.append(f+b);b+=len(v)
a=np.linspace(0,1,70); z=(a-.5)*.215; C_=np.stack([np.full(70,cx),yt+.0045-.012*np.cos(z/.122*np.pi/2),cz+z],1); v,f=mzd.tube(C_,.0016,8,False); hw.append(v);hf.append(f+b)      # zip
hw,hf=np.concatenate(hw),np.concatenate(hf)
sv=[];sf=[];k9=0
for e_ in (-.0070,.0070): v,f=mzd.dashes(S+sd*e_+up*.0017,up,r=.00040,pitch=.0044); sv.append(v);sf.append(f+k9);k9+=len(v)
from cloth import normals as nrm_; NB=nrm_(P,F)
for i_ in (4,9): l_=P[i_*n:(i_+1)*n]; l_=np.r_[l_,l_[:1]]; nl=NB[i_*n:(i_+1)*n]; nl=np.r_[nl,nl[:1]]; v,f=mzd.dashes(l_,nl,r=.00040,pitch=.0044); sv.append(v);sf.append(f+k9);k9+=len(v)
sv,sf=np.concatenate(sv),np.concatenate(sf)
o=Out(); o.g['skins']=[]; 
def node(nm,P,F,mat):
    from cloth import normals; me=o.mesh(nm,P-sj,F,np.zeros((len(P),2)),np.ones((len(P),1)),np.zeros(1,int),mat,normals(P,F),vuv=True); a=o.g['meshes'][me]['primitives'][0]['attributes']; a.pop('JOINTS_0'); a.pop('WEIGHTS_0'); o.g['nodes'].append({'name':nm,'mesh':me}); return len(o.g['nodes'])-1
lea=o.mat('bag_leather',None,(.026,.0052,.0078),.24,spec=.6); met=o.mat('bag_metal',None,(.62,.58,.50),.25); o.g['materials'][met]['pbrMetallicRoughness']['metallicFactor']=1.
ids=[node('bag_body',P,F,lea),node('bag_strap',SP.reshape(-1,3),SF,lea),node('bag_metal',hw,hf,met),node('bag_stitch',sv,sf,o.mat('bag_thread',None,(.10,.022,.028),.7))]; o.g['nodes'].append({'name':'shoulder_bag','children':ids}); o.g['scenes']=[{'nodes':[len(o.g['nodes'])-1]}]; o.g.pop('skins',None) if not o.g.get('skins') else None; o.save(OUT+'ka_prop_mz_shoulder_bag.glb'); np.save(OUT+'z_bag_at.npy',sj); print('bag',len(P)+len(SP)*k+len(hw),'verts')
