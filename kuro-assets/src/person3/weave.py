"""cloth pictures drawn on the flat pieces: knit and rib, twill and wool, seams, stitches, fading. All in metres on the cut pieces"""
import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as gf, zoom; from skimg import srgb
sm=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def noise(shape,s,r):
    k=max(s/3,1); q=r.normal(0,1,(int(shape[0]/k)+3,int(shape[1]/k)+3)).astype('f4'); q=gf(q,s/k); q=zoom(q,(shape[0]/q.shape[0],shape[1]/q.shape[1]),order=1)[:shape[0],:shape[1]]; q=np.pad(q,((0,shape[0]-q.shape[0]),(0,shape[1]-q.shape[1])),'edge'); return q/q.std()
def knit(x,y,w,c):
    """plain stitches: little V's in columns. w: column width, c: row height"""
    u=x/w; i=np.floor(u); f=u-i-.5; v=y/c-np.abs(f)*1.15; k=np.floor(v); g=v-k-.5; a=np.abs(np.abs(f)-.25)/.25; return (1-np.clip(a,0,1)**2)**.5*(1-np.clip(np.abs(g)/.5,0,1)**2.2)
def dist(x,y,P):
    """distance to a polyline, and place along it"""
    d=np.full(x.shape,9.,'f4'); s=np.zeros(x.shape,'f4'); L=0.
    for a,b in zip(P[:-1],P[1:]):
        v=np.subtract(b,a); l=np.hypot(*v); t=np.clip(((x-a[0])*v[0]+(y-a[1])*v[1])/max(l*l,1e-12),0,1); e=np.hypot(x-a[0]-t*v[0],y-a[1]-t*v[1]); m=e<d; d=np.where(m,e,d); s=np.where(m,L+t*l,s); L+=l
    return d,s
def finish(pre,col,h,rough,px,strength=1.):
    """h in millimetres, px metres a pixel"""
    gy,gx=np.gradient(h.astype('f4')*strength/(px*1000)); N=np.stack([-gx,gy,np.ones_like(h)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); Image.fromarray(((N*.5+.5)*255).astype('u1')).save(pre+'_n.jpg',quality=88); Image.fromarray((srgb(col)*255).clip(0,255).astype('u1')).save(pre+'.jpg',quality=90); r=np.clip(rough,0,1); Image.fromarray((np.dstack([np.ones_like(r),r,np.zeros_like(r)])*255).astype('u1')).resize((r.shape[1]//4,r.shape[0]//4)).save(pre+'_r.jpg',quality=92)
def stitch(d,s,at,pitch=.0032,w=.00042): return np.exp(-((d-at)/w)**2)*sm(.18,.30,np.abs(((s/pitch)%1)-.5)*-1+.5)
def top(pre,X,Y,ok,back,info,sty,seed=1):
    """X,Y: metres on the piece for each pixel"""
    r=np.random.default_rng(seed); px=sty['px']; S=X.shape; ax=info['ax']; cu=info['cuff']; A=np.abs(X); q=np.stack([A-cu[0],Y-cu[1]],-1); al=q@ax; ac=q@np.array([-ax[1],ax[0]]); slv=sm(info['hw']+.02,info['hw']+.05,A)*(al>-.6); onarm=(A>info['seam'])
    hemr=(Y<info['hem']+.050)&~onarm; cufr=(al>-.055)&(A>info['hw']+.05); n1,n2,n3=noise(S,.06/px,r),noise(S,.012/px,r),noise(S,.0016/px,r)
    w,c=sty['knit']; k0=knit(X,Y,w,c); ka=knit(ac,al,w,c); k=np.where(onarm,ka,k0); rb=lambda u: np.sqrt(np.abs(np.sin(np.pi*u/sty['rib']))); rp=np.where(cufr,rb(ac),np.where(hemr,rb(X),0)); isr=cufr|hemr; fine=np.where(cufr,knit(ac,al,w*.8,c),knit(X,Y,w*.8,c)); h=np.where(isr,rp*sty['ribh']+fine*.10,k*sty['kh'])+n3*.035*sty['fuzz']+n2*.05
    col=np.array(sty['color'],'f4')[None,None]*(1+.012*n1+.018*n2+.05*n3*sty['fuzz'])[...,None]; col=col*(1-.34*(1-np.where(isr,rp,k))*sty['deep'])[...,None]
    if sty.get('melange'): m=noise(S,.0007/px,r); col=col*(1+sty['melange']*m)[...,None]
    # seams: shoulder line of the sleeve, edges of the rib
    d1,s1=dist(A,Y,info['armhole']); d2=np.where(onarm,9,np.abs(Y-info['hem']-.050)); d3=np.where(A>info['hw']+.05,np.abs(al+.055),9)
    for d,s,dp in ((d1,s1,1.),(d2,X,.8),(d3,ac,.8)): h-=dp*.55*np.exp(-(d/.0011)**2); h+=dp*.30*np.exp(-((d-.0042)/.0026)**2)*(1+.35*np.sin(s*900+n2)); col=col*(1-.30*dp*np.exp(-(d/.0010)**2))[...,None]
    if sty.get('top_stitch'):
        for d,s in ((d1,s1),(d2,X),(d3,ac)): t=stitch(d,s,.0045); h+=.16*t; col=col*(1+.18*t)[...,None]
    ed=info['edge']; h+=.0; rough=.88+.04*n2+.03*n3; finish(pre,col,h,rough,px,1.)
def pants(pre,X,Y,ok,back,info,sty,seed=2):
    r=np.random.default_rng(seed); px=sty['px']; S=X.shape; A=np.abs(X); n1,n2,n3=noise(S,.07/px,r),noise(S,.010/px,r),noise(S,.0012/px,r); wy,cr=info['wy'],info['cr']; d0,s0=dist(A,Y,info['outer']); d9,s9=dist(A,Y,info['inner']); d8,s8=dist(A,Y,info['hemline']); leg=(Y<cr)
    if sty['kind']=='denim':
        p=.0011; tw=np.abs((((X+Y*1.0)/p)%1)-.5)*2; warp=noise((S[0]//8,S[1]),1.2,r).repeat(8,0)[:S[0]]; warp=np.pad(warp,((0,S[0]-len(warp)),(0,0)),'edge'); warp=gf(warp,(14,0)); warp/=warp.std(); h=.09*tw+.015*warp+.04*n3
        ctr=info['center'](Y); fade=.40*np.exp(-((A-ctr)/.045)**2)*sm(info['hem']+.10,info['hem']+.45,Y)*(1-sm(cr+.02,cr+.16,Y))*(1. if not back else .45)+.30*np.exp(-((A-ctr)/.05)**2)*np.exp(-((Y-info['knee'])/.07)**2); wh=0
        for k in range(5): yy=cr+.03-.028*k; l=Y-yy-.45*(A-.02)*(.4+.12*k)-.004*n1; wh=wh+np.exp(-(l/.0055)**2)*sm(0,.05,A)*sm(.17,.09,A)*(not back)
        f=np.clip(.10+fade+.22*wh+.03*n1+.012*warp+.02*n2,0,1); ind=np.array(sty['color']); wht=np.array([.42,.47,.53]); mix=np.clip(f*.62+.10*(tw<.35)+.018*warp+.015*n3,0,.9)[...,None]; col=ind*(1-mix)+wht*mix; rough=.80+.05*n2; th=np.array([.50,.27,.10])
        for d,s,at in ((d9,s9,.0045),(d9,s9,.0095),(d8,s8,.012)): t=stitch(d,s,at,.0034,.00040); h+=.22*t; col=col*(1-t[...,None])+th*t[...,None]
        for d,s,dp in ((d0,s0,1.),(d9,s9,1.),(d8,s8,.9)): pk=.5+.5*np.sin(s*520+2*n2); e=np.exp(-((d-.006)/.006)**2); col=col*(1+.35*e*(pk-.35))[...,None]; h+=.25*e*pk-.5*np.exp(-(d/.0012)**2)
        if back: P=[[.045,wy-.075],[.045,wy-.20],[.105,wy-.235],[.165,wy-.20],[.165,wy-.075],[.045,wy-.075]]
        else: P=[[.075,wy-.045],[.082,wy-.085],[.115,wy-.110],[.20,wy-.118]]
        d,s=dist(A,Y,P); h-=.5*np.exp(-(d/.0010)**2); h+=.25*np.exp(-((d-.004)/.004)**2)
        for at in (.0030,.0080): t=stitch(d,s,at,.0034,.0004)*(1 if back else (Y<np.interp(A,[p_[0] for p_ in P],[p_[1] for p_ in P]))); h+=.22*t; col=col*(1-t[...,None])+th*t[...,None]
        finish(pre,col,h,rough,px,1.1)
    else:
        p=.0009; tw=np.abs((((X*.8+Y)/p)%1)-.5)*2; h=.04*tw+.02*n3; col=np.array(sty['color'])[None,None]*(1+.03*n1+.03*n2+.10*noise(S,.0005/px,r)+.05*tw)[...,None]; ctr=info['center'](Y); cre=np.exp(-((A-ctr)/.0016)**2)*(1-sm(cr+.03,cr+.10,Y)); h+=.9*np.exp(-np.abs(A-ctr)/.0035)*(1-sm(cr+.03,cr+.10,Y)); col=col*(1+.10*cre)[...,None]
        for d,s,dp in ((d0,s0,1.),(d9,s9,1.)): h-=.5*dp*np.exp(-(d/.0009)**2); h+=.12*np.exp(-((d-.004)/.004)**2); col=col*(1-.25*np.exp(-(d/.0009)**2))[...,None]
        P=[[.215,wy-.19],[.150,wy-.040]] if not back else [[.055,wy-.085],[.165,wy-.085]]; d,s=dist(A,Y,P); h-=.6*np.exp(-(d/.0011)**2); h+=.15*np.exp(-((d-.004)/.004)**2); col=col*(1-.30*np.exp(-(d/.0011)**2))[...,None]; finish(pre,col,h,.78+.04*n2,px,1.)
