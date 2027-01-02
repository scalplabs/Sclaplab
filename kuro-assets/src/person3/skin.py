"""skin pictures for the scan head: colour, height, gloss. Layers: melanin, blood, vessels, pores, fine lines"""
import numpy as np, numba as nb, gnm as GM, uvr, sys
from scipy.ndimage import gaussian_filter as gf, zoom
from PIL import Image
sm=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
@nb.njit(cache=True)
def hash3(i,j,k,s):
    h=(i*374761393+j*668265263+k*2147483647+s*1274126177)&0xffffffff; h=((h^(h>>13))*1274126177)&0xffffffff; return ((h^(h>>16))&0xffff)/65535.
@nb.njit(cache=True,parallel=True)
def noise(P,ok,f,s):
    """value noise in space (metres)"""
    H,W=ok.shape; o=np.zeros((H,W),np.float32)
    for y in nb.prange(H):
        for x in range(W):
            if not ok[y,x]: continue
            p=P[y,x]*f; i=np.floor(p); t=p-i; t=t*t*(3-2*t); a=0.; ii,jj,kk=int(i[0])+1000,int(i[1])+1000,int(i[2])+1000
            for u in range(2):
                for v in range(2):
                    for w in range(2): a+=hash3(ii+u,jj+v,kk+w,s)*(t[0] if u else 1-t[0])*(t[1] if v else 1-t[1])*(t[2] if w else 1-t[2])
            o[y,x]=a*2-1
    return o
@nb.njit(cache=True,parallel=True)
def cells(P,ok,f,s,jit=.9):
    """distance to the nearest and second nearest point of a jittered lattice, and a number of the nearest"""
    H,W=ok.shape; o=np.zeros((H,W,3),np.float32)
    for y in nb.prange(H):
        for x in range(W):
            if not ok[y,x]: continue
            p=P[y,x]*f[y,x]; a,b,c=int(np.floor(p[0])),int(np.floor(p[1])),int(np.floor(p[2])); d1=9.;d2=9.;r=0.
            for i in range(-1,2):
                for j in range(-1,2):
                    for k in range(-1,2):
                        A,B,C=a+i+1000,b+j+1000,c+k+1000; q0=a+i+.5+jit*(hash3(A,B,C,s)-.5)-p[0]; q1=b+j+.5+jit*(hash3(A,B,C,s+1)-.5)-p[1]; q2=c+k+.5+jit*(hash3(A,B,C,s+2)-.5)-p[2]; d=q0*q0+q1*q1+q2*q2
                        if d<d1: d2=d1; d1=d; r=hash3(A,B,C,s+3)
                        elif d<d2: d2=d
            o[y,x,0]=np.sqrt(d1); o[y,x,1]=np.sqrt(d2); o[y,x,2]=r
    return o
def smooth_v(v,it,F=GM.QF):
    E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]); E=np.r_[E,E[:,::-1]]; c=np.bincount(E[:,0],minlength=len(GM.T)).clip(1)
    for _ in range(it): v=.4*v+.6*np.bincount(E[:,0],v[E[:,1]],len(GM.T))/c
    return v
def bake(V,cfg,out,S=4096):
    M=uvr.Map(S); ok=M.ok; P=M.put(V); G=GM.G; r=np.random.default_rng(cfg.get('seed',1)); rg=lambda n,it=6: M.put(smooth_v(G[n].astype('f8'),it))
    import face as FC; L=FC.lm(V); d3=lambda c,a: np.exp(-(((P-np.asarray(c))/np.asarray(a))**2).sum(-1)); mid=lambda *i: L[list(i)].mean(0)
    fbm=lambda f,s,o=4: sum(noise(P,ok,f*2**k,s+k*7)*.55**k for k in range(o))/1.8
    eyeL,eyeR=L[42:48].mean(0),L[36:42].mean(0); mouth=L[48:60].mean(0); tip=L[30]; chin=L[8]; iod=np.linalg.norm(eyeL-eyeR); u=iod/.062
    lipm=M.put(smooth_v(((G['upper_lip']+G['lower_lip'])>.5).astype('f8'),3)); wob=fbm(260,90,2)*.05; lip=sm(cfg.get('lipedge',.72),cfg.get('lipedge',.72)+.20,lipm+wob)
    # ---- blood and melanin, in units of the base colour (linear)
    n1,n2,n3=fbm(45,11),fbm(160,23),fbm(600,37,3); sk=ok.astype('f4')
    cheek=sum(d3(mid(*q)+np.array([sg*.006,-.006,.0])*u,np.array([.021,.016,.03])*u) for q,sg in (((46,54,35),1),((41,48,31),-1)))
    nose=d3(tip,np.array([.011,.010,.014])*u)+.55*sum(d3(L[i]+[sg*.003,.003,0],np.array([.006,.007,.010])*u) for i,sg in ((31,-1),(35,1))); ear=M.put(smooth_v(G['ears'].astype('f8'),3)); und=sum(d3(e-np.array([0,.0145,-.004])*u,np.array([.016,.0065,.03])*u) for e in (eyeL,eyeR)); lids=sum(d3(e+np.array([0,.004,0])*u,np.array([.017,.0085,.03])*u) for e in (eyeL,eyeR))
    peri=d3(mouth,np.array([.030,.021,.03])*u); chn=d3(chin+np.array([0,.010,.0]),np.array([.014,.011,.03])*u); crease=sum(d3(L[i]+[sg*.005,-.002,-.002],np.array([.0035,.006,.012])*u) for i,sg in ((31,-1),(35,1)))
    blood=1+cfg.get('blood',1)*(.22*cheek*(1+.5*n1)+.26*nose*(1+.3*n1)+.26*ear+.10*lids+.20*chn*(1+n1)+.16*crease+.14*n1+.16*n2+.13*n3-.10*peri)
    mel=1+cfg.get('mel',1)*(.10*fbm(28,55,3)+.10*n2*.6+.10*n3+.30*und*cfg.get('circles',.6)+.20*lids+.10*peri-.06*cheek)
    nk=sm(chin[1]+.0,chin[1]-.05,P[...,1]); mel+=.10*nk
    # freckles, spots
    c=cells(P,ok,np.full((S,S),330.,'f4'),301); fr=sm(.34,.12,c[...,0]*(1+.4*n3))*(c[...,2]>1-cfg.get('freckle',.05))*(.25+.9*cheek.clip(0,1)+.5*nose.clip(0,1)); mel+=.45*fr
    c=cells(P,ok,np.full((S,S),62.,'f4'),777); mole=sm(.085,.055,c[...,0]*(1+.25*n3))*(c[...,2]>1-cfg.get('moles',.012)); 
    # fine vessels beside the nose and on the cheeks
    w=noise(P,ok,420,71)*.35+noise(P,ok,900,72)*.2; vs=np.exp(-(np.abs(noise(P+w[...,None]*.0008,ok,520,70))/.03)**2)*(.8*crease+.25*cheek+.6*nose*.5).clip(0,1)*sm(-.1,.5,fbm(120,74,2)); blood+=.35*vs*cfg.get('vessels',1)
    base=np.array(cfg['tone'],'f4'); aM=np.array([.55,1.0,1.75],'f4')*.33; aB=np.array([.18,1.15,.95],'f4')*.34            # absorption of melanin and of blood in R G B
    col=base*np.exp(-aM*(mel-1)[...,None]*1.6-aB*(blood-1)[...,None]*1.9)
    lc=np.array(cfg['lip'],'f4'); inner=M.put(smooth_v((G['mouth_sock']>.5).astype('f8'),3)).clip(0,1); lcol=lc*np.exp(-(.25*n2+.22*n3+.9*inner)[...,None]*np.array([.35,.9,.7])); edge=np.exp(-((lipm+wob-.66)/.10)**2)*.10; col=col*(1-edge[...,None]*np.array([.2,1,.9]))*(1-lip[...,None])+lcol*lip[...,None]
    col=col*(1-mole[...,None]*np.array([.50,.66,.74]))
    # rims of the eyelids, nostrils
    rim=M.put(smooth_v((G['eye_sockets']>.5).astype('f8'),1)).clip(0,1); col=col*(1-rim[...,None]*np.array([.10,.32,.30])); 
    # ---- height in millimetres
    f=np.full((S,S),620.,'f4'); reg=(.45*rg('forehead_region')+1.0*rg('nose_region',3)+.95*cheek.clip(0,1)+.55*(rg('left_cheek_region')+rg('right_cheek_region'))+.6*chn+.35*peri+.12).clip(.1,1.1)*(1-lip)*(1-.85*lids.clip(0,1))*(1-.8*ear.clip(0,1))
    f=1/(.00135-.00035*rg('nose_region',3).clip(0,1)); c=cells(P,ok,f.astype('f4'),501,.95); big=c[...,2]; pore=np.exp(-(c[...,0]/(.17+.10*big))**2)*(.35+.9*big)*reg*cfg.get('pores',1)
    c2=cells(P,ok,np.full((S,S),1500.,'f4'),601,.95); relief=sm(.0,.22,c2[...,1]-c2[...,0]); c3=cells(P*np.array([1,.45,1],'f4'),ok,np.full((S,S),2100.,'f4'),641,.95); rel2=sm(.0,.25,c3[...,1]-c3[...,0])
    h=-.16*pore+(.034*relief+.022*rel2)*(.45+.55*sm(-.6,.6,n2))*(1-lip)*(1+.8*nk+.5*lids)+.006*noise(P,ok,3200,650)+.03*n2*(1-lip)
    # lip furrows run up and down
    q=P*np.array([1,.10,.25],'f4'); lf=noise(q,ok,1150,660)*.6+noise(q,ok,2300,661)*.4; h+=lip*(-cfg.get('liplines',.14)*np.abs(lf)**.8+.02*n3); col=col*(1-cfg.get('lipdark',0.)*(lip*sm(.35,.0,np.abs(lf)))[...,None]*np.array([.7,1,1]))
    # forehead, outer eye corners
    def lines(c,a,dr,fr,amp,seed): w=noise(P,ok,70,seed)*.9+noise(P,ok,190,seed+1)*.3; ph=((P-np.asarray(c))@np.asarray(dr))*fr+w; return -amp*d3(c,a)*np.exp(-((ph-np.round(ph))/.085)**2)*sm(-.6,.5,noise(P,ok,60,seed+2))
    ag=cfg.get('age',.3); h+=lines(mid(19,24)+np.array([0,.030,0]),[.045,.020,.05],[0,1,0],95,.16*ag,801)
    for e,o_,sg in ((eyeL,L[45],1),(eyeR,L[36],-1)):
        vv=P-(o_-np.array([sg*.006,0,0])); ang=np.arctan2(vv[...,1],vv[...,0]*sg); d=np.linalg.norm(vv,axis=-1); h+=-.14*ag*np.exp(-((d-.017)/.008)**2)*np.exp(-(ang/.9)**2)*np.exp(-(np.sin(ang*9+noise(P,ok,160,810)*1.2)/.32)**2)
        ph=(P[...,1]-e[1]+.0125*u)*420+noise(P,ok,110,820)*1.3+(P[...,0]-e[0])**2*3000; h+=-.045*(.4+ag)*und*np.exp(-((ph-np.round(ph))/.13)**2)
    if cfg.get('crease') or cfg.get('liner'):                         # fold over the eye, thin line along the lashes
        import hairs as HS; from scipy.spatial import cKDTree; rm=HS.rim(V)
        for nm in 'LR':
            K=HS.along(V[rm[nm][0]],np.linspace(0,1,240)); near=ok&(np.linalg.norm(P-K.mean(0),axis=-1)<.035); q=P[near]; d,i=cKDTree(K).query(q); up=q[:,1]-K[i,1]; t=i/239.; a=cfg.get('crease',0)*np.exp(-((d-.0036*np.sin(np.pi*np.clip(t,.06,.94))**.5)/.00042)**2)*(up>0)*sm(0,.15,t)*(1-sm(.93,1,t)); h[near]-=.32*a; col[near]*=1-(.26*a)[:,None]*np.array([.8,1,1.05]); l_=cfg.get('liner',0)*np.exp(-(d/.00075)**2)*(.35+.65*sm(.2,.9,t)); col[near]*=1-(.72*l_)[:,None]
    if cfg.get('browtint'):
        import hairs as HS; from scipy.spatial import cKDTree; sc_=HS.Scalp(V,HS.HLW,noise=0); fm=cfg['fem']
        for sg in (1,-1):
            K=HS.along(HS.browline(V,sc_,sg,fm),np.linspace(0,1,200)); near=ok&(np.linalg.norm(P-K.mean(0),axis=-1)<.04); d,i=cKDTree(K).query(P[near]); t=i/199.; wd=(.0030 if fm else .0044)*np.interp(t,[0,.12,.45,.75,1],[.75,1.,.95,.62,.3]); k=cfg['browtint']*np.exp(-(d/wd)**2)*np.interp(t,[0,.12,.9,1],[.5,1,1,.4]); col[near]*=1-k[:,None]*np.array([.85,.95,1.])
    bd=cfg.get('beard',0.); gloss=.47+.05*n2-.10*nose.clip(0,1)-.045*rg('forehead_region').clip(0,1)+.05*cheek.clip(0,1)+.22*pore*.4+.03*n3; gloss=gloss*(1-lip)+(.33+.06*n3+.10*np.abs(lf))*lip; gloss=gloss+cfg.get('matte',0)
    if bd:
        zone=(d3(chin+np.array([0,.008,0]),[.040,.026,.05])+.9*d3(mid(33,51),[.026,.008,.03])+.8*sum(d3(mid(a,b)+np.array([0,.0,.0]),[.022,.026,.05]) for a,b in ((5,6),(10,11)))+.5*d3(chin-np.array([0,.03,.03]),[.05,.02,.05])).clip(0,1)*(1-sm(.02,.3,lipm)); c=cells(P,ok,np.full((S,S),1050.,'f4'),901,.95); st=sm(.34,.16,c[...,0])*zone*(c[...,2]>.25); col=col*(1-(bd*(.13*zone+.75*st))[...,None]*np.array([1.,.93,.84])); h+=.03*st*bd
    if cfg.get('makeup'): cfg['makeup'](P,ok,col,h,gloss,V,L,lip)
    hl=cfg.get('scalp')                                                # darker skin under the hair
    if hl is not None: k=M.put(hl).clip(0,1); k=sm(.15,.9,k+.25*n2+.2*n3); col=col*(1-k[...,None])+(col*.35+np.array([.012,.009,.008])*.6)*k[...,None]
    from skimg import srgb
    col=uvr.fillout(col,ok); h=uvr.fillout(h,ok); gloss=uvr.fillout(gloss,ok)
    Image.fromarray((srgb(col)*255+r.random((S,S,1))).clip(0,255).astype('u1')).save(out+'_col.png'); h16=((h+.5)*65535).clip(0,65535).astype('u2'); Image.fromarray(h16).save(out+'_h.png'); Image.fromarray((gloss*255).clip(0,255).astype('u1')).save(out+'_r.png'); return M
