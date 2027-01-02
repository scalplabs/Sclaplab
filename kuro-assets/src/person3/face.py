"""picks a face: a sample of the scan model moved to wished measures by the least unusual change"""
import gnm as GM, numpy as np
L=[]; 
for l in open('/home/claude/google/gnm/gnm/shape/data/landmarks/head_sparse_68.txt'):
    a=l.split(); L.append([(int(a[i]),float(a[i+1])) for i in range(0,len(a),2)])
LI=np.array([[x[0] for x in l] for l in L]); LW=np.array([[x[1] for x in l] for l in L]); LW/=LW.sum(1,keepdims=True)
def lm(V): return (V[LI]*LW[:,:,None]).sum(1)
BL=(GM.BI[:,LI]*LW[None,:,:,None]).sum(2); TL=lm(GM.T)                     # landmarks are linear in the identity
def feats(X):
    """X (n,68,3)"""
    d=lambda a,b: np.linalg.norm(X[:,a]-X[:,b],axis=1)
    return {'jaw':d(4,12),'jawlow':d(6,10),'cheek':d(2,14),'eye':(d(37,41)+d(38,40)+d(43,47)+d(44,46))/4,'eyew':(d(36,39)+d(42,45))/2,'iod':d(39,42),'nosew':d(31,35),'nosel':d(27,33),'nosep':X[:,30,2]-(X[:,31,2]+X[:,35,2])/2,'lip':d(51,62)+d(66,57),'mouthw':d(48,54),'height':d(8,27),'phil':d(33,51),'chin':d(8,57),'browh':(d(19,37)+d(24,44))/2}
K=None
def model(fem,n=6000,temp=1.):
    r=np.random.default_rng(0); I=GM.sample(fem,(0,1,0,0),r,n,temp); mu=I.mean(0); C=np.cov(I.T)+1e-6*np.eye(253); f=feats(TL+np.tensordot(I,BL,1)); N=list(f); F=np.stack([f[k] for k in N],1); m,s=F.mean(0),F.std(0); A=np.linalg.lstsq(np.c_[I-mu,np.ones(n)],(F-m)/s,rcond=1e-4)[0][:-1].T; return dict(mu=mu,C=C,N=N,m=m,s=s,A=A)
def zs(md,i): f=feats((TL+np.tensordot(i[None],BL,1))); return {k:float((f[k][0]-md['m'][j])/md['s'][j]) for j,k in enumerate(md['N'])}
def move(md,i,want,w=.05):
    """want: {measure: z}; the others stay"""
    i=i.astype('f8').copy()
    for _ in range(4):
        z=zs(md,i); t=np.array([want.get(k,z0)-z0 for k,z0 in z.items()]) if _ else None
        if _==0: z0all=z; 
        tgt=np.array([want.get(k,z0all[k]) for k in md['N']]); cur=np.array([z[k] for k in md['N']]); A,C=md['A'],md['C']; i=i+C@A.T@np.linalg.solve(A@C@A.T+w*np.eye(len(A)),tgt-cur)
    return i
def reface(V,who):
    """features of each person's own, moved directly on the scan: eyes, jaw, nose, lips, chin"""
    sm=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); V=V.copy(); p=dict(w=dict(eye=.115,eyex=.05,lift=.0008,jaw=.105,cheek=.035,nose=.16,tip=.0016,bridge=.0008,lipy=.13,lipx=-.05,chin=.0045,ears=.003,brow=-.0012),m=dict(eye=.075,eyex=.04,lift=.0002,jaw=.100,cheek=.060,ears=.006,nose=.03,tip=.0018,bridge=.0030,lipy=.05,lipx=-.01,chin=-.0010,brow=.0006),z=dict(eye=.030,eyex=.04,lift=.0014,jaw=.135,cheek=.030,ears=.005,nose=.19,tip=.0022,bridge=.0016,lipy=-.07,lipx=-.03,lipz=-.0020,chin=.0010,brow=-.0016))[who]
    L=lm(V); EX=GM.G['eye_exteriors']>.5
    for sg,idx in ((1,range(42,48)),(-1,range(36,42))):
        c=V[EX&(V[:,0]*sg>0)].mean(0); ball=(EX|(GM.G['eye_interiors']>.5))&(V[:,0]*sg>0); q=V-c; d=np.linalg.norm(q*[1,1.15,1],axis=1); w=1-sm(.017,.037,d); w[ball]=1; V+=q*(w*p['eye'])[:,None]; lid=(~ball)*np.exp(-((V-L[list(idx)].mean(0))/[.018,.012,.03]).__pow__(2).sum(1)); o=sg*(V[:,0]-c[0]); V[:,1]+=lid*sm(.004,.016,o)*p['lift']
    L=lm(V); mo=L[48:60].mean(0); ch=L[8]; ny=L[33][1]; f=sm(ny+.030,ch[1]+.012,V[:,1])*(1-sm(ch[1]-.012,ch[1]-.055,V[:,1])); fz=sm(L[4][2]-.035,L[4][2]+.01,V[:,2]); V[:,0]*=1-p['jaw']*f*fz; c=np.exp(-((V[:,1]-L[2][1])/.022)**2)*fz; V[:,0]*=1-p['cheek']*c
    w=np.exp(-((V-L[33]-[0,.004,-.004])/[.017,.014,.022]).__pow__(2).sum(1)); V[:,0]*=1-p['nose']*w; w=np.exp(-((V-L[30])/[.010,.010,.014]).__pow__(2).sum(1)); V[:,1]+=w*p['tip']*.7; V[:,2]+=w*p['tip']*.5; w=np.exp(-((V-L[28])/[.007,.016,.014]).__pow__(2).sum(1)); V[:,2]+=w*p['bridge']
    w=np.exp(-((V-mo)/[.024,.012,.022]).__pow__(2).sum(1)); V[:,1]+=w*(V[:,1]-mo[1])*p['lipy']; V[:,2]+=w*np.exp(-(V[:,0]/.016)**2)*(max(p['lipy'],0)*.009+p.get('lipz',0)); V[:,0]+=w*V[:,0]*p['lipx']; w=sm(mo[1]-.006,ch[1],V[:,1])*(1-sm(ch[1]-.02,ch[1]-.05,V[:,1]))*fz; V[:,1]+=w*p['chin']
    for a in ((18,19,20),(23,24,25)): w=np.exp(-((V-L[list(a)].mean(0))/[.018,.008,.02]).__pow__(2).sum(1)); V[:,2]+=w*p['brow']
    import skin as SK; e=SK.smooth_v(GM.G['ears'].astype('f8'),2); hx=np.abs(L[[0,16],0]).mean(); V[:,0]-=np.sign(V[:,0])*e*(np.abs(V[:,0])-hx).clip(0,.02)/.02*p['ears']*1.6
    return V
