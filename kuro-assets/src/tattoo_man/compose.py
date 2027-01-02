"""python compose.py S : paints skin and tattoo of torso, arms and hands -> tb_col.png, tb_h.png, tb_r.png"""
from tpaint import *; import anatomy as AN; from view import SKN; from skimg import srgb; from PIL import Image
def neckline(c,P):
    """metres outside the collar line of the tattoo (positive = tattooed)"""
    o=c.s.o; rg=c.s.rig.P; q=P-np.array([0,rg['neck'][1]-.066,rg['neck'][2]+.005]); yy=np.where(q[:,1]>0,q[:,1]*.10,q[:,1]*.92); r=np.sqrt((q[:,0]/1.12)**2+yy**2+(q[:,2]/1.0)**2); az=np.arctan2(q[:,0],q[:,2]); return r-np.interp(np.abs(az),[0,1.2,1.9,3.15],[.0895,.086,.074,.054])-.9*(q[:,1]-.012).clip(0)*sm(1.7,2.5,np.abs(az))-.0045*np.abs(np.sin(az*9))**.7,az
def tattoo(c,seed=4):
    s=c.s; rg=s.rig.P; r=np.random.default_rng(seed); ok=c.ok; d=c.d; N=d.main; P=d.P[:N]; t0=time.time()
    nl,az=neckline(c,c.PP); T=sm(-.0004,.0004,nl); mid=(rg['upper_arm.L'][1]); slv=np.ones(len(T),'f4')
    for sd in 'LR':
        a,b=rg['forearm.'+sd],rg['hand.'+sd]; u=nrm(b-a); L=np.linalg.norm(b-a); q=(c.PP-a)@u; sg=1 if sd=='L' else -1; on=c.PP[:,0]*sg>abs(a[0])-.05; slv=np.where(on,1-sm(-.0004,.0004,q-(L-.034)),slv)
    T=T*slv; vnl=neckline(c,P)[0]; 
    vs=np.ones(N,bool)
    for sd in 'LR': a,b=rg['forearm.'+sd],rg['hand.'+sd]; u=nrm(b-a); sg=1 if sd=='L' else -1; vs&=~((P[:,0]*sg>abs(a[0])-.05)&((P-a)@u>np.linalg.norm(b-a)-.03))
    # dark ground, streaked along the body
    n1=SK.noise(c.PP[None],np.ones((1,len(T)),bool),38.,5)[0]; n2=SK.noise((c.PP*np.array([1,.35,1],'f4'))[None],np.ones((1,len(T)),bool),240.,6)[0]; c.K[ok]=np.clip(.84+.10*n1+.13*n2,0,.97)
    lib=[I1.cloud(84,50,k+20,.16,.72) for k in range(4)]+[I1.cloud(60,60,31,.14,.75,4),I1.cloud(64,40,32,.2,.7,4)]; W_=[I1.wave(100,84,k+40) for k in range(3)]; B_=[I1.bars(110,46,k+50) for k in range(3)]; Fl=[I1.flame(60,k+60) for k in range(2)]
    cand=np.where((vnl>.015)&vs)[0]; pick=[]; o=r.permutation(cand); kd=[]
    for i in o:
        if all(np.linalg.norm(P[i]-P[j])> .041 for j in pick): pick.append(i)
        if len(pick)>330: break
    up=lambda i: np.array([0,1.,0]) if abs(P[i,0])<rg['upper_arm.L'][0]+.02 else -nrm(rg['hand.L' if P[i,0]>0 else 'hand.R']-rg['upper_arm.L' if P[i,0]>0 else 'upper_arm.R'])
    for n,i in enumerate(pick):
        low=P[i,1]<rg['hips'][1]+.14 and abs(P[i,0])<.24; z=r.random(); m=W_[n%3] if (low and z<.6) or z<.14 else lib[n%6] if z<.80 else B_[n%3] if z<.92 else Fl[n%2]; c.lay(m,('V',i,up(i)),r.normal(0,16),r.uniform(.75,1.2),shade=.95,sh=4,flip=r.random()<.5,lift=.20)
    print('ground',len(pick),round(time.time()-t0)); 
    # ---- back
    A=I2.dragon([[-150,-185],[-60,-205],[70,-190],[125,-120],[60,-60],[-60,-60],[-128,0],[-95,85],[0,110],[95,75],[105,10],[40,-5]],30,(-5,20,2.6),34,400,460,13,1,-1,[((120,110),.5,30,1),((-150,-60),3.5,28,-1),((140,-60),-.3,28,1)],10.,(-95,-22,15)); c.lay(A,('B',0,1.25),0,1.,sh=7)
    for w,m,a,k in ((('B',-.115,1.06),I1.peony(44,7),0,1.),(('B',.125,1.47),I1.peony(38,8),20,1.),(('B',-.14,1.45),I1.kiku(34,9),0,1.),(('B',.115,1.045),I1.kiku(36,10),0,1.),(('B',.0,1.015),I1.peony(34,11),0,1.)): c.lay(m,w,a,k,sh=6)
    # ---- belly and his right chest: dragon round a red pearl
    A=I2.dragon([[150,-150],[70,-178],[-40,-165],[-95,-105],[-40,-50],[60,-62],[118,-15],[92,45],[10,35],[-70,20],[-128,70],[-110,150],[-40,172],[0,120]],25,(-32,92,2.35),31,370,430,21,-1,-1,[((-125,-60),3.4,26,-1),((128,70),.5,24,1)],8.5,(-100,58,13)); c.lay(A,('F',-.012,1.225),0,1.,sh=7)
    c.lay(I2.shishi(54,23),('F',.096,1.362),-8,1.0,sh=7); 
    for w,m,a,k in ((('F',.125,1.105),I1.peony(40,24),0,1.),(('F',-.120,1.045),I1.peony(38,25),0,1.),(('F',.045,1.03),I1.wave(110,80,44),0,1.),(('S','L',1.20,.02),I1.kiku(32,26),0,1.),(('S','R',1.22,.02),I1.peony(34,27),0,1.)): c.lay(m,w,a,k,sh=6)
    for w,R_,q in ((('F',-.150,1.455),21,1),(('F',-.185,1.415),18,2),(('F',-.120,1.435),15,3),(('F',.165,1.452),17,4),(('F',.02,1.415),14,5),(('F',.005,1.12),15,6)): c.lay(I1.sakura(R_,q),w,r.uniform(0,70),1.,sh=4)
    print('trunk',round(time.time()-t0))
    # ---- his right arm: cloth, two masks
    for w,m,a,k in ((('U','R',.62,180),I1.peony(38,31),0,1.),(('U','R',.15,190),I1.kiku(33,32),0,1.),(('U','R',.55,95),I1.cloud(80,60,33,.10,.8),0,1.)): c.lay(m,w,a,k,sh=5)
    c.lay(I2.oldman(96,120,42,.6),('U','R',.90,12),2,1.02,sh=6); c.lay(I2.oldman(98,112,41),('U','R',.44,10),-3,1.04,sh=6); c.lay(I2.hood(112,100,43),('U','R',.06,8),0,1.05,sh=6)
    for w,R_,q in ((('U','R',.13,68),21,7),(('U','R',.36,82),16,8),(('L','R',.42,70),19,9),(('L','R',.60,20),20,10),(('L','R',.78,70),17,11),(('L','R',.84,-15),17,12),(('L','R',.66,150),19,13),(('L','R',.50,-60),18,14)): c.lay(I1.sakura(R_,q),w,r.uniform(0,70),1.,sh=4)
    # ---- his left arm: peonies, leaves, blossoms on dark clouds
    for w,m,a,k in ((('U','L',.85,185),I1.peony(36,51),0,1.),(('U','L',.30,175),I1.kiku(34,52),0,1.),(('U','L',.12,45),I1.leaf(62,53),40,1.),(('U','L',.60,-45),I1.leaf(56,54),-60,1.),(('U','L',.80,55),I1.leaf(60,55),120,1.),(('U','L',.42,15),I1.peony(50,56),0,1.),(('U','L',.98,10),I1.kiku(33,57),0,1.),(('L','L',.52,90),I1.leaf(44,58),30,1.),(('L','L',.40,20),I1.peony(33,59),0,1.)): c.lay(m,w,a,k,sh=6)
    for w,R_,q in ((('L','L',.62,65),19,15),(('L','L',.72,5),20,16),(('L','L',.84,60),16,17),(('L','L',.70,-70),18,18),(('L','L',.60,170),19,19),(('U','L',.05,85),17,20)): c.lay(I1.sakura(R_,q),w,r.uniform(0,70),1.,sh=4)
    K0=c.K[ok]; K0=sm(.04,.86,K0+.04*n1)*.97; c.grey=(T*(.60+.10*n1+.04*n2)).clip(0,1); c.K[ok]=K0*T; c.R[ok]*=T
    # cloud-black rim under the collar line, red leaves on it
    rim=np.exp(-((nl-.005)/.005)**2)*T*(np.abs(c.PP[:,0])<.2); c.K[ok]=np.maximum(c.K[ok],.72*rim)
    for k,(w) in enumerate((('F',.030,1.335),('F',.155,1.32),('F',-.165,1.30),('F',.10,1.17),('F',-.02,1.075),('B',.06,1.38),('B',-.07,1.17),('B',.02,1.10),('U','R',.30,60),('U','R',.78,80),('U','L',.55,60),('U','L',.20,10),('L','L',.30,40),('L','R',.30,30),('B',-.16,1.33),('B',.17,1.27))): c.lay(I1.redpetals(r.uniform(13.,18.),k+70),w,r.uniform(0,360),1.,sh=.1,shade=0)
    nv=neckline(c,P); up_=P[:,1]>rg['upper_arm.L'][1]-.10
    for k,a in enumerate(np.r_[np.linspace(-1.35,1.35,13),np.linspace(1.9,4.38,9)]): j=np.argmin(np.abs(nv[0]-.001-.004*np.sin(k*2.4))*12+np.abs(np.angle(np.exp(1j*(nv[1]-a))))*.05+(np.abs(P[:,0])>.15)*9+(~up_)*9); c.lay(I1.petal1(r.uniform(6.5,10.),k+70),('V',j,np.array([0,1.,0])),r.uniform(0,360),1.,sh=.1,shade=0)
    print('tattoo',round(time.time()-t0)); return T
def skinlayer(c,cfg=SKN):
    """same layers as the face, so the neck has no border"""
    ok=np.ones((1,len(c.PP)),bool); P=c.PP[None].astype('f4'); fb=lambda f,s_,o=4: (sum(SK.noise(P,ok,f*2**k,s_+k*7)*.55**k for k in range(o))/1.8)[0]; n1,n2,n3=fb(45,11),fb(160,23),fb(600,37,3); s=c.s; nm=c.nm; W=c.d.W; w=lambda f: c.put(W[:,[i for i,n in enumerate(nm) if f(n)]].sum(1)); hand=w(lambda n: n.startswith(('hand','f_'))); tip=w(lambda n: n.startswith('f_') and n.split('.')[0][-1]=='3'); blood=1+cfg['blood']*(.14*n1+.16*n2+.13*n3+.22*hand+.35*tip)
    L=FC.lm(s.g); chin=L[8]; nk=sm(chin[1],chin[1]-.05,c.PP[:,1]); mel=1+cfg['mel']*(.10*fb(28,55,3)+.06*n2+.10*n3)+.10*nk; aM=np.array([.55,1.,1.75],'f4')*.33; aB=np.array([.18,1.15,.95],'f4')*.34
    for sd in 'LR':                                                       # elbows, knuckles, nipples
        e=s.rig.P['forearm.'+sd]; q=np.exp(-(((c.PP-e-[0,0,-.045])/.030)**2).sum(1)); mel+=.35*q; blood+=.3*q
        for f in ('index','middle','ring','pinky'):
            for k_ in (1,2): q=np.exp(-(((c.PP-s.rig.P[f'f_{f}{k_}.{sd}'])/.011)**2).sum(1)); blood+=.35*q; mel+=.16*q
    col=np.array(cfg['tone'],'f4')*np.exp(-aM*(mel-1)[:,None]*1.6-aB*(blood-1)[:,None]*1.9)
    f=np.full((1,len(P[0])),1/.00135,'f4'); z=SK.cells(P,ok,f,501,.95)[0]; h=-.16*np.exp(-(z[:,0]/(.17+.10*z[:,2]))**2)*(.35+.9*z[:,2])*.12*cfg['pores']; z=SK.cells(P,ok,np.full_like(f,1500.),601,.95)[0]; h+=.034*sm(0,.22,z[:,1]-z[:,0])*(.45+.55*sm(-.6,.6,n2))*1.8; del z; h+=.03*n2
    ah,av,nail,red=AN.relief(c); h=h*(1-nail)+ah; col=col*np.exp(-aB*(.30*red)[:,None]*1.9-aM*(.30*red)[:,None]*1.6)*(1-av[:,None]*np.array([.11,.045,.02]))
    for I_,m_ in c.areola: col[I_]=col[I_]*(1-m_[:,None]*np.array([.33,.50,.50]))
    I_,m_=c.navel; col[I_]*=1-.55*m_[:,None]*np.array([.7,1.,1.]); col=col*(1-nail[:,None])+np.array([.50,.285,.215])*nail[:,None]; c.skinmask=1-nail; gloss=.47+.09*sm(chin[1]-.05,chin[1]-.12,c.PP[:,1])+.05*n2+.03*n3+cfg['matte']; return col,h,gloss*(1-nail)+.30*nail
_OH,_OS=.998,1.432
def moved(c,w):
    """the drawing was laid out on an earlier, larger body: same place between hip and shoulder"""
    rg=c.s.rig.P; h,s_=rg['hips'][1],rg['upper_arm.L'][1]; f=lambda y: h+(y-_OH)*(s_-h)/(_OS-_OH)
    return (w[0],w[1]*.955,f(w[2])) if w[0] in ('F','B') else (w[0],w[1],f(w[2]),w[3]) if w[0]=='S' else w
def spot2(c,where,old=Canvas.spot):
    where=moved(c,where); return (where[1],where[2]) if where[0]=='V' else old(c,where) if where[0]!='S' else (flank(c,where),np.array([0,1.,0]))
def flank(c,w): P=c.d.P[:c.d.main]; sg=1 if w[1]=='L' else -1; arm=c.d.W[:c.d.main][:,[i for i,n in enumerate(c.nm) if n.split('.')[0] in ('upper_arm','forearm','hand')]].sum(1); return (np.hypot(P[:,1]-w[2],P[:,2]-w[3])+(P[:,0]*sg<0)*1.+(arm>.5)*1.).argmin()
Canvas.spot=spot2
def save(c,col,h,gloss,T,pre,sh=1.):
    ok=c.ok; K=c.K; R_=c.R
    if c.S==4096: K=cv2.GaussianBlur(K,(0,0),.55)
    if c.S>4096: K=cv2.GaussianBlur(K,(0,0),1.1); R_=cv2.GaussianBlur(R_,(0,0),1.1)
    K=K[ok][:,None]; R_=R_[ok][:,None]*.90; gw=c.grey[:,None]*(1-R_); col=col*(1-gw)+np.array([.145,.168,.185],'f4')*gw; col=col*(1-K)+np.array([.021,.031,.043],'f4')*K; col=col*(1-R_)+np.array([.40,.050,.040],'f4')*R_; col=col*np.asarray(sh)[:,None]
    r=np.random.default_rng(1); S=c.S; full=lambda v: (lambda a: (a.__setitem__(ok,v),a)[1])(np.zeros((S,S)+v.shape[1:],'f4')); from scipy.ndimage import distance_transform_edt as edt; small=cv2.resize(ok.astype(np.uint8),(S//4,S//4),interpolation=cv2.INTER_NEAREST)
    def out(v):
        a=full(v); m=ok.astype('f4')
        for k in (3,9,31,91): w=cv2.blur(m,(k,k)); b=cv2.blur(a,(k,k))/np.maximum(w,1e-6)[...,None] if a.ndim==3 else cv2.blur(a,(k,k))/np.maximum(w,1e-6); g=(m<.5)&(w>1e-4); a[g]=b[g]; m=np.maximum(m,(w>1e-4)*1.)
        return a
    im=srgb(out(col))*255; cv2.imwrite(pre+'_col.png',(im+r.random((S,S,1),'f4')).clip(0,255).astype('u1')[...,::-1],[cv2.IMWRITE_PNG_COMPRESSION,2]); cv2.imwrite(pre+'_h.png',((out(h)/AN.HR+.5)*65535).clip(0,65535).astype('u2'),[cv2.IMWRITE_PNG_COMPRESSION,2]); cv2.imwrite(pre+'_r.png',(out(gloss)*255).clip(0,255).astype('u1'))
if __name__=='__main__':
    S=int(sys.argv[1]); t=time.time(); s=skin(); c=Canvas(s,S); T=tattoo(c) if not os.environ.get('NOINK') else 0*c.PP[:,0]; c.grey=getattr(c,'grey',T); col,h,g=skinlayer(c); print('skin',round(time.time()-t)); S_,_,_=C.subdivide(s.F[:s.nF[0]],s.nb); rl=c.put(np.r_[S_@s.relief[:s.nb],s.relief]); save(c,col,h,g,T,OUT+'tb',np.clip(1+rl*34,.62,1.28)); np.save(OUT+'Uat.npy',s.Uat); print('saved',round(time.time()-t))
