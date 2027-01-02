"""the young woman with see-through bangs, low pony tail and peach make-up. An invented face"""
import numpy as np, gnm as GM, face as FC, hairs as HS
from hairs import *
Z3=lambda a,b: np.r_[np.zeros(200)+a,np.zeros(183)+b]
def closed(V,gap=.0004):
    """smallest change of expression that lets the lips meet; corners, chin and lip outline stay"""
    BL=(GM.BE[200:][:,FC.LI]*FC.LW[None,:,:,None]).sum(2); pr=((61,67),(62,66),(63,65))
    for _ in range(3):
        L=FC.lm(V); A=[];b=[]
        for u,l in pr: A.append(8*(BL[:,u]-BL[:,l])[:,1]); b.append(8*(gap-(L[u]-L[l])[1])); A.append(4*(BL[:,u]-BL[:,l])[:,2]); b.append(0.)
        for i in (48,54,8,33,51,50,52,31,35): 
            for a in range(3): A.append((4 if i in (48,54) else 1.5)*BL[:,i,a]); b.append(4*[(.0005 if i==54 else -.0005),.0024,0][a] if i in (48,54) and _==0 else 0.)
        A=np.array(A); b=np.array(b); d=A.T@np.linalg.solve(A@A.T+1e-7*np.eye(len(A)),b); V=V+np.tensordot(d,GM.BE[200:],1)
    L=FC.lm(V); print('lip gap',[round(float(L[u][1]-L[l][1])*1000,2) for u,l in pr],'mm change',round(float(np.abs(d).max()),2)); return V
OPT=dict(w=.098,ratio=1.14,iod=.0038,lid=-.05,nose=.14,mouth=.17,jaw=.02,smile=.30,fill=1.,sym=.75,lips=1.)
def faceV():
    i=np.load(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'cand2.npy'))[2]; V=FC.reface(GM.shape(i),'z'); e=GM.express; V=V+np.tensordot(e('smile_wide')*Z3(0,OPT['smile'])-e('corners_down')*Z3(0,.38)+e('happy')*Z3(.30,0)+OPT['lid']*np.r_[e('wink_left')[:100],e('wink_right')[100:200],np.zeros(183)],GM.BE,1)
    V=V*(1-OPT['sym'])+OPT['sym']*.5*(V+V[MIR()]*[-1,1,1]); V=closed(V); L=FC.lm(V); e_=L[36:48].mean(0); yn=L[33][1]; yc=L[8][1]; y=V[:,1]; f=np.interp(y,[yc-.03,yc,yn,e_[1]-.006,e_[1]+.02],[0,1,0,0,0]); d=.012*np.clip(e_[1]-.006-np.maximum(y,yn),0,None)+.035*np.clip(yn-np.maximum(y,yc),0,None); V[:,1]+=d        # shorter middle and lower face
    V=shape2(V,OPT)
    L=FC.lm(V); z_=sm(L[4][2]-.03,L[4][2]+.015,V[:,2])
    my=L[48:60,1].mean(); ey=L[36:48,1].mean(); nb=L[33][1]                                                 # grown-up bones: cheekbone, hollow under it, clear jaw, higher nose
    for sg in (1,-1):
        g=lambda c,a: np.exp(-((V-c)/a).__pow__(2).sum(1)); cb=g([sg*.055,ey-.026,L[36][2]-.012],[.015,.009,.022]); ho=g([sg*.047,my+.006,L[48][2]-.022],[.014,.015,.024]); jw=g([sg*.046,L[8][1]+.022,L[48][2]-.042],[.014,.014,.022]); ap=g([sg*.030,ey-.032,L[48][2]+.002],[.013,.010,.018])
        V+=cb[:,None]*np.array([sg*.0014,.0004,.0012])-ho[:,None]*np.array([sg*.0002,0,.0])+jw[:,None]*np.array([sg*.0006,-.0004,.0002])-ap[:,None]*np.array([0,0,.0012])
    br=np.exp(-((V-L[28]-[0,.002,0])/[.0062,.020,.014]).__pow__(2).sum(1)); V[:,2]+=.0026*br; ch=np.exp(-((V-L[8]-[0,.006,0])/[.013,.011,.02]).__pow__(2).sum(1)); V+=ch[:,None]*np.array([0,-.0006,.0016]); V[:,0]-=.06*ch*V[:,0]
    V=full(V,OPT['fill'],OPT['lips']); L=FC.lm(V); yc=L[8][1]; nk=.10*sm(yc-.085,yc-.045,V[:,1])*(1-sm(yc-.018,yc+.012,V[:,1]))*(V[:,2]<L[8][2]-.022); V[:,0]*=1-nk
    yy=(V[:,1]-yc)*1000; G=GM.G; ex=(G['skin_exterior']>.5)&(G['ears']<.3); w_=np.interp(yy,[10,16,22,28,34,40,46],[.0459,.0468,.0479,.0506,.0560,.0586,.0593]); add=np.interp(yy,[4,10,16,22,28,34,40,46],[0,.0006,.0024,.0040,.0042,.0014,.0005,0]); zz=V[:,2]-L[8][2]; add=add*(np.abs(V[:,0])/w_).clip(0,1)**3*sm(-.135,-.100,zz)*(1-sm(-.050,-.018,zz))*ex; A,dg=_A[0]      # one curve from the ear lobe to the chin
    for _ in range(12): add+=.5*(A@add/dg-add)
    V[:,0]+=np.sign(V[:,0])*add*1.25; rm=rim(V); N=vnorm(V,GM.QF); so=GM.G['skin']>.5                                                     # soft pouch under the eyes
    for nm in 'LR':
        K=along(V[rm[nm][1]],np.linspace(.08,.94,120)); d,j=cKDTree(K).query(V); t=j/119.; w=np.exp(-((d-.0040)/.0019)**2)*(V[:,1]<K[j,1])*so*np.sin(np.pi*np.clip(t,.03,.97))**.5; V=V+np.array([0,.0002,.0006])*w[:,None]
    return V
_M=[]
def MIR():
    """the vertex on the other side for every vertex"""
    if not _M: T=GM.T; d,j=cKDTree(T*[-1,1,1]).query(T); print('mirror: farthest mm',d.max()*1000); _M.append(j)
    return _M[0]
_A=[]; NS=220; PU=.0030
def full(V,k,kl):
    """young soft cheeks: cheekbone, cheek and jaw on one curve; fuller lips"""
    from scipy.sparse import coo_matrix; G=GM.G; L=FC.lm(V); n=len(V)
    if not _A: F=GM.QF; E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]); E=np.unique(np.sort(E,1),axis=0); A=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); _A.append((A,np.asarray(A.sum(1)).ravel().clip(1)))
    A,dg=_A[0]; my=L[48:60,1].mean(); ey=L[36:48,1].mean(); yc=L[8][1]; ex=(G['skin_exterior']>.5)&(G['ears']<.2); x=np.abs(V[:,0]); mx=abs(L[48][0]-L[54][0])/2
    m=sm(mx+.003,mx+.016,x)*sm(yc-.006,yc+.012,V[:,1])*(1-sm(ey-.032,ey-.016,V[:,1]))*sm(L[2][2]-.010,L[2][2]+.012,V[:,2])*ex; U=V.copy()
    for _ in range(NS): U+=(m**.5*.5)[:,None]*(A@U/dg[:,None]-U)
    N=vnorm(V,GM.QF); dn=((U-V)*N).sum(1).clip(-.0012,.006)*m; c=np.array([.049,my+.006,L[48][2]-.026]); dn+=PU*np.exp(-(((np.c_[x,V[:,1:]]-c)/[.026,.021,.026])**2).sum(1))*ex
    for _ in range(30): dn+=.5*(A@dn/dg-dn)
    V=V+k*N*dn[:,None]
    lp=np.clip(G['upper_lip']+G['lower_lip'],0,1); mo=L[48:60].mean(0); d=sm(1.,.25,np.abs(V[:,0]-mo[0])/mx) if 0 else 1-sm(.35,1.,np.abs(V[:,0]-mo[0])/mx); near=np.exp(-((V[:,1]-mo[1])/.0085)**2)*(np.abs(V[:,2]-mo[2])<.02)*(G['skin']>.5); up=V[:,1]-mo[1]; V=V+kl*near[:,None]*d[:,None]*np.c_[0*up,up.clip(-.008,.008)*.16,.0016*lp]; return V
def makeup(P,ok,col,h,gloss,V,L,lip):
    d3=lambda c,a: np.exp(-(((P-np.asarray(c))/np.asarray(a))**2).sum(-1)); e=[L[42:48].mean(0),L[36:42].mean(0)]; mul=lambda a,c: col.__imul__(1-np.clip(a,0,1)[...,None]*np.array(c)); rm=rim(V)
    b=0
    for sg,c in zip((1,-1),e): b=b+.95*d3(c+[sg*.007,-.0175,.004],[.022,.0100,.05])+.35*d3(c+[sg*.008,-.028,.004],[.018,.010,.05])+.75*d3(c+[sg*.023,-.012,-.008],[.015,.010,.04])
    b=b+.30*d3(L[30],[.009,.008,.012])+.16*d3(L[8]+[0,.006,0],[.010,.008,.02]); mul(.84*b.clip(0,1.05),(.05,.40,.40)); [mul(.0*d3([sg*.053,L[48:60,1].mean()+.010,L[48][2]-.016],[.013,.013,.03]),(.45,.75,.85)) for sg in (1,-1)]; mul(.06*sum(d3([sg*.0085,L[29][1]+.004,L[29][2]-.006],[.0035,.018,.010]) for sg in (1,-1)),(.5,.8,.9))
    for nm,sg,c in zip('LR',(1,-1),e):
        near=ok&(np.linalg.norm(P-c,axis=-1)<.045); q=P[near]
        up=along(V[rm[nm][0]],np.linspace(0,1,200)); lo=along(V[rm[nm][1]],np.linspace(0,1,200)); d,i=cKDTree(up).query(q); t=i/199.; above=q[:,1]>up[i,1]-.0008; a=np.exp(-(d/.0062)**2)*above*sm(0,.25,t); col[near]*=1-(.34*a)[:,None]*np.array([.42,1.,1.12])
        a=np.exp(-(d/.0026)**2)*above*sm(.35,1,t); col[near]*=1-(.42*a)[:,None]*np.array([.75,1,1.05])                    # deeper at the outer end
        o=up[-1]; w=o+np.array([sg*.0052,.0013,-.0032]); v=w-o; l2=v@v; s=np.clip((q-o)@v/l2,0,1); dd=np.linalg.norm(q-o-s[:,None]*v,axis=1); a=np.exp(-(dd/(.00080*(1-.75*s)+.0001))**2); col[near]*=1-(.80*a)[:,None]*np.array([.85,1,1.])
        d,i=cKDTree(lo).query(q); t=i/199.; bel=q[:,1]<lo[i,1]+.0004; m=np.sin(np.pi*np.clip(t,.04,.96))**.5; a=np.exp(-((d-.0032)/.0016)**2)*bel*m; col[near]+=(.30*a)[:,None]*(np.array([.86,.62,.55])-col[near]); gloss[near]-=.10*a
        a=np.exp(-((d-.0070)/.0014)**2)*bel*m; col[near]*=1-(.13*a)[:,None]*np.array([.55,1,1.1]); a=np.exp(-(d/.0020)**2)*bel*sm(.45,.95,t); col[near]*=1-(.34*a)[:,None]*np.array([.6,1,1.05])
    import skin as SK_
    n1=SK_.noise(P.astype('f4'),ok,55,91); n2=SK_.noise(P.astype('f4'),ok,170,92); n3=SK_.noise(P.astype('f4'),ok,620,93); ck=b.clip(0,1); col*=1+(.030*n1+.030*n2)[...,None]*np.array([.35,1.,1.1])+(.022*n3)[...,None]; col*=1-(.05*(n2>.6)*ck)[...,None]*np.array([.2,1,1]); gloss+=.035*n1+.03*n3
    for c_,a_,k_ in ((L[33]+[0,.002,0],[.012,.006,.012],.16),(L[57]+[0,-.006,0],[.016,.005,.012],.10)): mul(k_*d3(c_,a_),(.15,.8,.9))
    for q_ in (L[0],L[16]): a_=d3(q_+[0,.022,.006],[.018,.055,.034]); mul(.42*a_,(.8,1,1.05)); gloss+=.40*a_
    gloss-=.10*d3(L[29],[.0035,.012,.01])+.10*d3(L[30],[.005,.005,.01])+.06*d3(L[51]+[0,.002,0],[.006,.003,.01])
    K=GM.G; mo=L[48:60].mean(0); r=np.sqrt(((P[...,0]-mo[0])/.024)**2+((P[...,1]-mo[1])/.0095)**2); a=lip*sm(.35,1.05,r); col+=(a*.20)[...,None]*(np.array([.70,.36,.29])-col)                                      # lips fade towards the edge
    c=L[46]+[.010,-.017,0]; d=np.linalg.norm(P-c-np.array([0,0,0]),axis=-1); near=np.where(ok,np.hypot(P[...,0]-c[0],P[...,1]-c[1]),9)*(P[...,2]>0) if 0 else np.where(ok&(P[...,2]>L[36:48,2].min()-.03),np.hypot(P[...,0]-c[0],P[...,1]-c[1]),9); mul(.62*sm(.00085,.00055,near),(.55,.72,.78))      # small beauty mark
SKN=dict(blood=.85,mel=.75,tone=(.715,.470,.352),lip=(.47,.088,.105),seed=11,age=.0,circles=.02,liner=.95,fem=1,browtint=.20,crease=1.25,pores=1.35,liplines=.30,lipdark=.16,moles=.0,freckle=.0,makeup=makeup,lipedge=.70)
HLZ=[(0,.0620),(12,.0630),(25,.0620),(38,.0500),(46,.034),(52,.012),(57,-.010),(64,-.022),(70,-.027),(75,-.027),(79,-.008),(85,.006),(98,.010),(106,-.012),(116,-.034),(128,-.052),(145,-.070),(165,-.076),(180,-.073)]
def shape2(V,o):
    """slimmer oval: narrower head, eyes closer, slim nose, small mouth, then the length that gives the wished proportion"""
    V=V.copy(); G=GM.G; L=FC.lm(V); e=L[36:48].mean(0); yc=L[8][1]; b0={}
    for nm in ('left_eye','right_eye'): k=G[nm]>.5; b0[nm]=(k,V[k].copy(),V[k&(G['eye_exteriors']>.5)].mean(0))
    V[:,0]*=1-o['w']*sm(yc-.045,yc-.005,V[:,1])                                             # whole head
    f=sm(L[33][1]+.012,yc+.010,V[:,1])*0+(1-sm(yc+.012,L[33][1]+.010,V[:,1]))*sm(yc-.050,yc-.010,V[:,1])*sm(L[4][2]-.05,L[4][2],V[:,2]); V[:,0]*=1-o['jaw']*f
    sg=np.sign(V[:,0]); L=FC.lm(V); dx=o['iod']
    for s_,idx in ((1,range(42,48)),(-1,range(36,42))):
        c=L[list(idx)].mean(0); q=(V-c)/[.026,.024,.040]; w=np.exp(-(np.maximum(np.linalg.norm(q,axis=1)-.55,0)/.45)**2)*(V[:,0]*s_>.004)*sm(.004,.012,V[:,0]*s_); V[:,0]-=s_*dx*w
    for (nm,(k,P,c)),s_ in zip(b0.items(),(1,-1) if b0['left_eye'][2][0]>0 else (-1,1)): c1=V[k&(G['eye_exteriors']>.5)].mean(0); V[k]=P-c+c1                       # the balls stay round
    L=FC.lm(V); w=np.exp(-((V-L[33]-[0,.004,-.004])/[.016,.013,.022]).__pow__(2).sum(1)); V[:,0]*=1-o['nose']*w; w=np.exp(-((V-L[28]-[0,-.004,0])/[.012,.022,.012]).__pow__(2).sum(1)); V[:,0]*=1-.10*w; V[:,2]+=.0010*w
    mo=L[48:60].mean(0); w=np.exp(-((V-mo)/[.030,.013,.024]).__pow__(2).sum(1)); V[:,0]*=1-o['mouth']*w
    for _ in range(3):                                                                      # length from the hairline to the chin against the widest place of the face
        L=FC.lm(V); e=L[36:48].mean(0); yn,yc=L[33][1],L[8][1]; fr=(V[:,2]>L[2][2]-.004)&(G['skin_exterior']>.5)&(G['ears']<.5)&(V[:,1]>yn-.01)&(V[:,1]<e[1]); wd=np.ptp(V[fr,0]); h=e[1]+.062-yc; d=(o['ratio']*wd-h); y=V[:,1]; A=(e[1]-.008)-yn; B=yn-yc; k=d/(.45*A+B); V[:,1]-=k*(.45*np.clip(e[1]-.008-np.maximum(y,yn),0,None)+np.clip(yn-np.maximum(y,yc),0,None))
    L=FC.lm(V); print('face: width mm',round(wd*1000),'height/width',round(float((L[36:48].mean(0)[1]+.062-L[8][1])/wd),3),'eye gap / eye width',round(float((L[42][0]-L[39][0])/((L[39][0]-L[36][0]+L[45][0]-L[42][0])/2)),2)); return V
def warp(V,k=1.045):
    """head a little smaller, neck unchanged: function for any points near it"""
    L=FC.lm(V); e=L[36:48].mean(0); yc=L[8][1]; c0=np.array([e[0],yc+.018,e[2]-.085])
    def f(P,d=False):
        y=(P[...,1] if d is False else d[...,1]); g=1+(k-1)*sm(yc-.050,yc+.005,y); return c0+(P-c0)*g[...,None] if d is False else P*g[...,None]
    return f
def lashes(V,r): L=HS.lashes(V,r,True); return L[:,:1]+(L-L[:,:1])*1.22
def tie(sc): p=sc.c+np.array([0,-.046,-.098]); h,n,_=sc.near(p[None]); p=p-n[0]*(h[0]-.013); return p,n[0]
def trim(G,LEN):
    L=np.concatenate([np.zeros((len(G),1)),np.cumsum(np.linalg.norm(np.diff(G,axis=1),axis=2),1)],1); u=np.linspace(0,1,G.shape[1]); return np.stack([np.stack([np.interp(u*min(LEN[i],L[i,-1]),L[i],G[i,:,a]) for a in range(3)],-1) for i in range(len(G))])
def hair(V,seed=5,n=40000):
    r=np.random.default_rng(seed); sc=Scalp(V,HLZ); c,e=sc.c,sc.e; T,Tn=tie(sc); M=34
    # ---- combed back to the tie
    R0,N0,d0=sc.roots(1500,r); cl=r.normal(0,1,(170,3)); jc=cl[cKDTree(R0[r.choice(len(R0),170,replace=False)]).query(R0)[1]]; top=sm(.045,.11,R0[:,1]-e[1]); hm=.0035+(.0095*sm(-.15,.55,N0[:,1])+.0035*sm(.0,-.5,N0[:,2]))*sm(.0,.035,sc.depth(R0)); hm=hm*(1+.22*jc[:,0]).clip(.5,1.6); dsk=r.normal(0,1,(len(R0),3)); dsk=nz(dsk-Tn*(dsk@Tn)[:,None])*.006*r.random((len(R0),1))**.5; E=T+dsk
    p=R0.copy(); G=[p.copy()]; pv=N0*.5; m=24
    for k in range(1,m):
        t=k/(m-1); h,nn,_=sc.near(p); v=E-p; L=np.linalg.norm(v,axis=1); f=nz(v-nn*(v*nn).sum(1)[:,None]); f=nz(f+jc*.10*np.sin(np.pi*t)); f=nz(f-nn*(f*nn).sum(1)[:,None]); want=np.maximum(hm*np.sin(np.pi/2*np.minimum(t/.30,1)),.0015); want=want*(1-sm(.75,1,t))+.012*sm(.75,1,t); rem=L*(1+.30*sm(.04,.16,L)); st=rem/(m-k); up=np.clip((want-h)/np.maximum(st,1e-6),-.8,.8); d=f*np.sqrt(1-up**2)[:,None]+nn*up[:,None]; d=nz(d*.7+nz(pv)*.3); w=sm(.82,1.,t); p=p+d*st[:,None]*(1-w)+(v/(m-k))*w; pv=d; G.append(p.copy())
    G=np.stack(G,1); G[:,-1]=E; sd=np.ones(len(R0)); R,N,_=sc.roots(n,r,.015,-.004); sR=np.ones(len(R)); B=fill(sc,G,R0,sd,R,N,sR,r,m=M,clump=16,cl=.60,frizz=.0014,wave=.0020,cut=(1.,1.),fly=.012); ok_=~((B[:,0,1]<e[1]-.006)&(B[:,0,2]>c[2]-.005)); B=B[ok_|((B[:,0,2]<c[2]+.045)&(B[:,0,1]>e[1]-.030+.016*r.random(len(B))))&(B[:,0,2]>c[2]-.005)&(r.random(len(B))<.5*sm(e[1]-.030,e[1]-.004,B[:,0,1]))]; n=len(B); B[:,-4:]+= (T+(B[:,-4:]-T)*np.array([.9,.7,.5,.4])[None,:,None]-B[:,-4:])*np.array([.2,.5,.8,1.])[None,:,None]
    def falls(R0,N0,D,LEN,off,ng,hairs,wig,spread,cut,cl=.86,side=None,extra=None,wave=.0016,pers=1.):
        G=settle(sc,R0,D,LEN,off,n=26,steps=420,bend=.16,extra=extra); G=trim(G,LEN); i=r.choice(len(R0),hairs); q=R0[i]+r.normal(0,spread,(hairs,3)); h,nn,_=sc.near(q); q=q-nn*h[:,None]; return fill(sc,G,R0,np.ones(len(R0)),q,nn,np.ones(hairs),r,m=M,clump=wig,cl=cl,frizz=.0006,wave=wave,cut=cut,fly=.012,k=2)
    # ---- see-through bangs
    Q,Nq,dq=sc.roots(30000,r,.004); k=np.where((np.abs(Q[:,0])<.043)&(dq>.002)&(dq<.078)&(Q[:,2]>c[2]+.01))[0]; cen=[]; nx=29; xs=np.tile(np.linspace(-.043,.043,nx),3)+r.normal(0,.0012,3*nx)
    for x in xs: j=k[np.argmin(np.abs(Q[k,0]-x*.92)+.25*np.abs(dq[k]-r.uniform(*((.003,.018),(.022,.043),(.046,.072))[len(cen)//nx])))]; cen.append(j)
    g=np.repeat(cen,4); Rg=Q[g]+r.normal(0,.0012,(len(g),3)); h,nn,_=sc.near(Rg); Rg-=nn*h[:,None]; ax=np.abs(Rg[:,0]); s=np.sign(Rg[:,0]); w=sm(.020,.040,ax); tip=e[1]+.0150-.034*w+np.repeat(r.normal(0,.0028,len(cen)),4); pt=np.stack([Rg[:,0]*1.15+s*.012*w,tip,e[2]+.022-.030*w],1); LEN=np.linalg.norm(Rg-pt,axis=1)*1.13+.004; D=nz(np.stack([s*(.12+.75*w)+r.normal(0,.05,len(s)),.35-.1*w,.85+0*w],1)); off=.0042+.0030*w+r.uniform(0,.0024,len(s))
    def fan(P,t): q=P-e; lo=(q[...,1]<.045)*(q[...,2]>-.05); P[...,0]+=lo*s[:,None]*w[:,None]*.00028; return P
    bang=falls(Rg,nn,D,LEN,off,0,3600,16,.0034,(.80,1.03),cl=.34,extra=fan)
    u=np.linspace(0,1,M)[None]; cur=sm(.55,1,u); bx=sm(.010,.045,np.abs(bang[:,-1:,0]-0))*np.sign(bang[:,-1:,0]); bang[...,2]+=.004*np.sin(np.pi*u)*(1-.5*np.abs(bx)); bang[...,0]+=bx*(.012*sm(.25,.9,u)-.010*cur**1.5); bang[...,2]-=.0045*cur**2*(1-.3*np.abs(bx)); bang[...,1]+=.0035*cur**2
    # ---- loose strands in front of the ears
    sides=[]
    for sg in (1,-1):
        k=np.where((Q[:,0]*sg>.045)&(dq<.014)&(Q[:,1]>e[1]+.012)&(Q[:,1]<e[1]+.060)&(Q[:,2]>c[2]+.02))[0]
        for a,(ln,hr,yy,out_,tw,rd) in enumerate(((.172,420,.052,-.0035,1.15,.0095),(.150,170,.045,.003,1.35,.0085),(.120,130,.036,.001,1.25,.0075),(.190,90,.030,.005,1.5,.0100),(.085,60,.022,.003,.8,.006))):
            j=k[np.argmin(np.abs(Q[k,1]-e[1]-yy))]; n_=hr; q=Q[j]+r.normal(0,1,(n_,3))*[.0025,.0035,.0035]; h,nn,_=sc.near(q); q-=nn*h[:,None]
            yb=e[1]-ln+yy+.012; zz=q[:,2].mean(); C_=np.array([Q[j],Q[j]+[sg*.007,-.010,.008],[sg*(.0775+out_),e[1]-.006,zz+.007],[sg*(.0765+out_),e[1]-.055,zz+.010],[sg*(.066+out_),yb+.25*ln*.4,zz+.014],[sg*(.062+out_),yb,zz+.010]]); from scipy.interpolate import CubicSpline as CS_; L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C_,axis=0),axis=1))]; cv=CS_(L_/L_[-1],C_); le=r.uniform(.70,1.02,n_)*np.where(r.random(n_)<.12,r.uniform(.5,.8,n_),1); t=np.linspace(0,1,M)[None]*le[:,None]; cx=cv(t); w0=sm(.0,.22,t); pa=r.uniform(0,6.283,n_)[:,None]; rr=(r.random(n_)**.5)[:,None]; wd=.0016+.0042*sm(.1,.6,t)+.0035*sm(.7,1,t); ph=r.uniform(0,6.28)+r.normal(0,.22,(n_,1)); am=rd*sm(.18,.75,t)*(1+r.normal(0,.10,(n_,1))); th=ph+6.283*tw*t**1.15*1.9*sg; off=np.stack([am*np.cos(th)*.75+rr*np.cos(pa)*wd*.8,.35*rr*np.sin(pa*2+t*4)*wd,am*np.sin(th)+rr*np.sin(pa)*wd*1.35],-1); S=cx+off*w0[...,None]+(q-Q[j])[:,None]*(1-sm(0,.30,t))[...,None]; S+=.0006*np.sin(t[...,None]*r.uniform(8,30,(n_,1,1))+r.uniform(0,6.3,(n_,1,3)))*w0[...,None]; h,nn,dd=sc.near(S); S+=nn*((.0025-h).clip(0)*(dd<.04))[...,None]*sm(0,.08,np.linspace(0,1,M))[None,:,None]; sides.append(S)
    # ---- the tail
    C0=np.array([T,T+[.002,.008,-.022],T+[.008,-.030,-.046],T+[.020,-.105,-.052],T+[.036,-.185,-.040],T+[.046,-.245,-.026]]); from scipy.interpolate import CubicSpline; cs=CubicSpline(np.linspace(0,1,6),C0); nc=78; nt=10500; wt=r.uniform(.6,1.4,nc); cid=r.choice(nc,nt,p=wt/wt.sum()); rho=r.random(nc)**.5; phi=r.uniform(0,6.283,nc); ph=phi+r.normal(0,.5,nc); tr=r.uniform(1.9,2.7,nc)*np.where(r.random(nc)<.5,1,-1); le=r.uniform(.70,1.04,nc)[cid]*r.uniform(.93,1.03,nt); t=(np.linspace(0,1,M)[None]*le[:,None]).clip(0,1.04); cx=cs(t); tg=nz(cs(t,1)); xx=nz(np.cross(tg,[0,0,1.])); yy=np.cross(tg,xx); rad=np.interp(t,[0,.05,.30,.65,1.04],[.0062,.0085,.024,.031,.026]); wv=.0150*sm(.10,.62,t)*r.uniform(.75,1.15,nc)[cid][:,None]; a=phi[cid][:,None]; b=ph[cid][:,None]+sm(.02,1,t)*t*tr[cid][:,None]*6.283+r.normal(0,.16,(nt,1)); oa=rad*rho[cid][:,None]*np.cos(a)+wv*np.cos(b); ob=rad*rho[cid][:,None]*np.sin(a)+wv*np.sin(b); j=r.normal(0,1,(nt,2)); sp=.0008+.0034*sm(.05,.9,t); fz=.0010*t*np.sin(t*r.uniform(20,45,(nt,1))+r.uniform(0,6,(nt,1))); tail=cx+xx*(oa+j[:,:1]*sp+fz)[...,None]+yy*(ob+j[:,1:]*sp)[...,None]
    # ---- short loose hairs over the crown and along the hairline
    b=Scalp(V,[(a,h-.004) for a,h in HLZ],noise=.003); q,nq,dq=b.roots(10000,r,.006); k=((b.depth(q)<.006)|(r.random(len(q))<.24))&(q[:,1]>e[1]-.02); q,nq=q[k],nq[k]; v=nz(T-q); dd=nz(v-nq*(v*nq).sum(1)[:,None]); cr=sm(.05,.10,q[:,1]-e[1])*(b.depth(q)>.01); l=r.uniform(.008,.030,len(q))*(1+.7*cr); t=np.linspace(0,1,M)[None,:,None]; rn=r.normal(0,.35,q.shape); D2=nz(dd+nq*(.10+.75*cr)[:,None]+rn); by=q[:,None]+D2[:,None]*t*l[:,None,None]+(dd*.25-nq*.25+[0,-.15,0])[:,None]*(t**2)*l[:,None,None]; h,nn,_=sc.near(by); by+=nn*(.0006+.006*cr[:,None]*t[...,0]-h).clip(0)[...,None]
    P=np.concatenate([B,bang]+sides+[tail]); flag=np.zeros(len(P),bool); flag[-nt:]=True; part=np.zeros(len(P),int); part[len(B):len(B)+len(bang)]=1; part[len(B)+len(bang):-nt]=2; part[-nt:]=3
    return dict(P=P,baby=by,tail=flag,part=part,tie=T,chain=cs(np.array([.04,.30,.56,.80,1.])),scalp=sc,tan=nz(cs(0.,1)))
def fuzz(V,r,n=15000):
    """the finest down on cheeks, temples and upper lip"""
    F=GM.QF[(GM.G['skin_exterior']>.5)[GM.QF].all(1)]; T=np.r_[F[:,[0,1,2]],F[:,[0,2,3]]]; L=FC.lm(V); c=V[T].mean(1); N=vnorm(V,F); ok=(c[:,1]>L[8][1]+.004)&(c[:,1]<L[36:48,1].mean()+.05)&(c[:,2]>L[2][2]-.012)&~(GM.G['ears']>.5)[T].any(1)&~((GM.G['upper_lip']+GM.G['lower_lip']+GM.G['mouth_sock']+GM.G['eye_sockets'])>.3)[T].any(1)
    for i in (range(36,42),range(42,48)): ok&=np.linalg.norm((c-L[list(i)].mean(0))*[1,1.3,1],axis=1)>.021
    T=T[ok]; a=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1); k=r.choice(len(T),n,p=a/a.sum()); u=r.random((n,2)); u=np.where(u.sum(1,keepdims=True)>1,1-u,u); w=np.c_[1-u.sum(1),u]; P=(V[T[k]]*w[...,None]).sum(1); Nn=nz((N[T[k]]*w[...,None]).sum(1)); sg=np.sign(P[:,0]); d=np.stack([sg*.45,-.80+0*sg,-.25+0*sg],1)+r.normal(0,.22,(n,3)); d=nz(d-Nn*(d*Nn).sum(1)[:,None]); l=r.uniform(.0009,.0024,n)*(1+.5*sm(.045,.062,np.abs(P[:,0]))); t=np.linspace(0,1,5)[None,:,None]; return P[:,None]+(d[:,None]*t+Nn[:,None]*(.42*t-.20*t**2))*l[:,None,None]
def caruncle(V):
    """the small pink corner of the eye"""
    L=FC.lm(V); o=[];f=[];b=0
    for i,j,sg in ((42,45,1),(39,36,-1)):
        ax=nz(L[j]-L[i]); c=L[i]+ax*.0016+np.array([0,-.0002,-.0021]); a=np.linspace(0,np.pi,9); p=np.arange(14)/14*2*np.pi; S=np.stack([np.cos(a)[:,None]*.0021*np.ones(14),np.sin(a)[:,None]*np.cos(p)*.0012,np.sin(a)[:,None]*np.sin(p)*.0016],-1); S=S*(1+.10*np.sin(S[...,:1]*5200)*np.cos(S[...,1:2]*6100)); S=c+S[...,:1]*ax+S[...,1:2]*np.array([0,1.,0])+S[...,2:]*np.cross(ax,[0,1.,0]); I=np.arange(126).reshape(9,14); J=np.roll(I,-1,1); F_=np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4); S=S.reshape(-1,3); q=F_[60]; F_=F_ if np.cross(S[q[1]]-S[q[0]],S[q[3]]-S[q[0]])@(S[q[0]]-c)>0 else F_[:,::-1]; o.append(S); f.append(F_+b); b+=126
    return np.concatenate(o),np.concatenate(f)
def tiemesh(H):
    """thin black hair tie, wound three times"""
    tg=H['tan']; p=H['tie']+tg*.0045; x=nz(np.cross(tg,[0,0,1.])); y=np.cross(tg,x); V=[];F=[]; n,m=180,8; a=np.arange(n)/n*6.283*3
    c=p+np.cos(a)[:,None]*x*.0102+np.sin(a)[:,None]*y*.0098+tg*(.0030*np.sin(a/3)+.0008*np.sin(a*2/3))[:,None]; o=nz(np.cos(a)[:,None]*x+np.sin(a)[:,None]*y); b=np.arange(m)/m*6.283; P=c[:,None]+o[:,None]*np.cos(b)[None,:,None]*.0019+tg*np.sin(b)[None,:,None]*.0019; I=np.arange(n*m).reshape(n,m); J=np.roll(I,-1,1); K=np.roll(I,-1,0); return P.reshape(-1,3),np.stack([I,K,np.roll(K,-1,1),J],-1).reshape(-1,4)
def eye(path):
    import look as LK; LK.eyetex(path,seed=9,iris=(.030,.0145,.0085))
