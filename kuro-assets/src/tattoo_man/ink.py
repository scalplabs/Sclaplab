"""drawing tools for the tattoo: every motif is a picture in millimetres with black, red and cover layers. Own designs, drawn stroke by stroke"""
import numpy as np, cv2
PX=5.                                                                    # pixels a millimetre
sm=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def nz(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def curve(p,closed=False,n=14):
    """smooth line through points"""
    p=np.asarray(p,float); q=np.concatenate([p[-1:],p,p[:2]]) if closed else np.concatenate([2*p[:1]-p[1:2],p,2*p[-1:]-p[-2:-1]]); t=np.linspace(0,1,n,endpoint=False)[:,None]; o=[]
    for i in range(1,len(q)-2): a,b,c,d=q[i-1:i+3]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    o=np.concatenate(o); return o if closed else np.r_[o,p[-1:]]
def even(p,step): L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; u=np.linspace(0,L[-1],max(int(L[-1]/step),2)); return np.stack([np.interp(u,L,p[:,k]) for k in (0,1)],1)
def normal(p): d=nz(np.gradient(p,axis=0)); return np.stack([-d[:,1],d[:,0]],1)
rot=lambda a: np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
class Motif:
    """origin in the middle, x right, y up"""
    def __init__(s,w,h=None,seed=1):
        h=h or w; s.w,s.h=w,h; W,H=int(w*PX),int(h*PX); s.K=np.zeros((H,W),'f4'); s.R=np.zeros((H,W),'f4'); s.A=np.zeros((H,W),'f4'); s.r=np.random.default_rng(seed); n=s.r.normal(0,1,(H//2+2,W//2+2)).astype('f4'); s.grain=cv2.resize(cv2.GaussianBlur(n,(0,0),.7),(W,H))*1.5; n=s.r.normal(0,1,(H//12+3,W//12+3)).astype('f4'); s.slow=cv2.resize(cv2.GaussianBlur(n,(0,0),2.),(W,H),interpolation=cv2.INTER_CUBIC); s.slow/=s.slow.std()
    def px(s,p): p=np.asarray(p,float); return np.stack([(p[...,0]+s.w/2)*PX,(s.h/2-p[...,1])*PX],-1)
    def box(s,q,pad):
        x0,y0=np.floor(q.min(0)-pad).astype(int); x1,y1=np.ceil(q.max(0)+pad).astype(int)+1; H,W=s.K.shape; return max(x0,0),max(y0,0),min(x1,W),min(y1,H)
    def mask(s,p,pad=2):
        """soft-edged inside of a closed line"""
        q=s.px(p); x0,y0,x1,y1=s.box(q,pad)
        if x1<=x0 or y1<=y0: return None
        m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillPoly(m,[np.round((q-[x0,y0])*16).astype(np.int32)],255,cv2.LINE_AA,4); return m.astype('f4')/255,(slice(y0,y1),slice(x0,x1))
    def grid(s,sl): y,x=np.mgrid[sl[0],sl[1]].astype('f4'); return (x+.5)/PX-s.w/2,s.h/2-(y+.5)/PX
    def fill(s,p,tone=.06,edge=(0,2.),dirs=(),line=.5,red=0.,cover=1.,grain=.35,keep=False,ink=.95):
        """an opaque shape: clear skin, dark from its edge (strength, mm), dark towards directions [(vec, strength, from, to)], outline"""
        r=s.mask(p)
        if r is None: return
        m,sl=r; k=np.full(m.shape,tone,'f4'); d=None
        if edge[0]:
            d=cv2.distanceTransform((np.pad(m,1)>.5).astype(np.uint8),cv2.DIST_L2,5)[1:-1,1:-1]/PX; k+=edge[0]*np.exp(-d/edge[1])
        if len(dirs):
            x,y=s.grid(sl); P=np.asarray(p); 
            for v,a,t0,t1 in dirs: v=np.asarray(v,float); v/=np.linalg.norm(v); q=P@v; lo,hi=q.min(),q.max(); u=(x*v[0]+y*v[1]-lo)/max(hi-lo,1e-6); k+=a*sm(t0,t1,u)
        k=np.clip(k*(1+grain*s.grain[sl]*(1-k).clip(0,1))+.03*s.slow[sl],0,1); c=m*cover; s.K[sl]=s.K[sl]*(1-c)+k*c; s.R[sl]=s.R[sl]*(1-c)+red*c*(1-.5*k); s.A[sl]=np.maximum(s.A[sl],m)
        if line: s.stroke(np.r_[np.asarray(p),np.asarray(p)[:1]],line,line,ink=ink)
    def stroke(s,p,w0=.5,w1=None,ink=.95,mid=None,red=None,cover=False):
        """line of changing width (mm): w0 at the start, mid in the middle, w1 at the end"""
        p=np.asarray(p,float)
        if len(p)<2: return
        p=even(p,.4) if len(p)<400 else p; w1=w0 if w1 is None else w1; t=np.linspace(0,1,len(p)); w=np.interp(t,[0,.5,1],[w0,(w0+w1)/2 if mid is None else mid,w1]); n=normal(p)*w[:,None]/2; r=s.mask(np.r_[p+n,(p-n)[::-1]])
        if r is None: return
        m,sl=r
        if red is not None: s.R[sl]=np.maximum(s.R[sl],m*red); s.K[sl]*=1-m*.6
        else: s.K[sl]=np.maximum(s.K[sl],m*ink)
        if cover: s.A[sl]=np.maximum(s.A[sl],m)
    def light(s,p,w0=.5,w1=None,mid=None):
        """a line left free of ink"""
        p=even(np.asarray(p,float),.4); w1=w0 if w1 is None else w1; t=np.linspace(0,1,len(p)); w=np.interp(t,[0,.5,1],[w0,(w0+w1)/2 if mid is None else mid,w1]); n=normal(p)*w[:,None]/2; r=s.mask(np.r_[p+n,(p-n)[::-1]])
        if r is None: return
        m,sl=r; s.K[sl]*=1-m*.9
    def soft(s,c,rad,a,red=0.):
        """airbrushed dark spot, only where the motif already is"""
        c=np.asarray(c,float); rad=np.broadcast_to(rad,2); q=s.px(np.stack([c-rad*2.4,c+rad*2.4])); x0,y0,x1,y1=s.box(q,1); 
        if x1<=x0 or y1<=y0: return
        sl=(slice(y0,y1),slice(x0,x1)); x,y=s.grid(sl); g=np.exp(-((x-c[0])/rad[0])**2-((y-c[1])/rad[1])**2)*s.A[sl]; s.K[sl]=np.clip(s.K[sl]+a*g*(1+.3*s.grain[sl]),0,1); s.R[sl]=np.clip(s.R[sl]+red*g,0,1)
    def paste(s,m,at=(0,0),ang=0.,k=1.,flip=False):
        """another motif drawn on top"""
        H,W=s.K.shape; h,w=m.K.shape; c,n=np.cos(ang)*k,np.sin(ang)*k; fx=-1 if flip else 1; cx,cy=s.px(np.asarray(at)); A=np.array([[c*fx,n,cx-(c*fx*w/2+n*h/2)],[-n*fx,c,cy-(-n*fx*w/2+c*h/2)]],'f4'); wp=lambda q: cv2.warpAffine(q,A,(W,H),flags=cv2.INTER_AREA if k<1 else cv2.INTER_LINEAR); a=wp(m.A); s.K=s.K*(1-a)+wp(m.K*m.A); s.R=s.R*(1-a)+wp(m.R*m.A); s.A=np.maximum(s.A,a)
    def show(s,path,bg=(.78,.60,.48)):
        from PIL import Image; b=np.array(bg)[None,None]; k=(s.K*s.A)[...,None]; c=b*(1-k)+np.array([.09,.10,.12])*k; r=(s.R*s.A)[...,None]; c=c*(1-r)+np.array([.66,.12,.10])*r; c=np.where(s.A[...,None]>0,c,b); Image.fromarray((c*255).clip(0,255).astype('u1')).save(path,quality=92)
# ------------------------------------------------------------------ flowers
def petal_edge(r,a,w,ln,notch=.10,base=.12,wave=0.,n=26):
    """petal outline pointing along angle a"""
    t=np.linspace(0,1,n); half=w*np.sin(np.pi*t**.72)**.85*(1-.0*t)+base*w*(1-t)*.6; y=ln*t; L=np.stack([half,y],1); tip=np.array([[0,ln*(1-notch)]]); L[-1]=[w*.10,ln*.985]; p=np.r_[L,tip,(L*[-1,1])[::-1]]
    if wave: th=np.linspace(0,1,len(p)); p=p*(1+wave*(np.sin(th*46+r.uniform(0,6))+.6*np.sin(th*83+r.uniform(0,6)))*np.sin(np.pi*th)**.5)[:,None]
    return p@rot(a-np.pi/2).T
def sakura(R=18,seed=1,tone=.05,dark=.40):
    m=Motif(R*2.2,seed=seed); r=m.r; a0=r.uniform(0,6.28); rr=[R*r.uniform(.92,1.04) for _ in range(5)]
    for k in (0,2,4,1,3):
        a=a0+k*2*np.pi/5+r.normal(0,.04); p=petal_edge(r,a,R*.43,rr[k],.17,.25); d=np.array([np.cos(a),np.sin(a)]); m.fill(p,tone,(.16,R*.07),[(-d,dark,.52,1.)],.45)
        for j in np.linspace(-.32,.32,5): q=rot(a+j)@np.array([1,0]); m.stroke(np.array([q*R*.30,q*R*(.62+.14*np.cos(j*6))]),.22,.05,.6)
    for k in range(15): a=a0+k*.42+r.normal(0,.06); q=np.array([np.cos(a),np.sin(a)]); l=R*r.uniform(.24,.44); m.stroke(np.array([q*R*.05,q*l]),.25,.18,.9); m.fill(curve([q*l+rot(b)@[R*.028,0] for b in (0,1.57,3.14,4.71)],True,4),.85,line=.2)
    m.fill(curve([rot(b)@[R*.075,0] for b in np.linspace(0,6.28,8)[:-1]],True,4),.25,(.5,R*.03),line=.35); return m
def peony(R=42,seed=1,layers=5,tone=.04,dark=.62):
    m=Motif(R*2.35,seed=seed); r=m.r
    for l in range(layers):
        f=1-l/(layers+.35); n=[9,8,7,5,4,3][l]; a0=r.uniform(0,6.28)
        for k in r.permutation(n):
            a=a0+k*2*np.pi/n+r.normal(0,.09); ln=R*f*r.uniform(.92,1.07); w=ln*np.sin(np.pi/n)*1.28; d=np.array([np.cos(a),np.sin(a)]); t=np.linspace(-1,1,40); ph=r.uniform(0,6.28,3); rim=ln*(1-.17*np.abs(t)**2.3+.045*np.sin(t*9+ph[0])+.030*np.sin(t*17+ph[1])+.014*np.sin(t*33+ph[2])-.10*np.exp(-(t/.10)**2)*(r.random()<.5)); x=t*w; top=np.stack([x,rim],1); in_=ln*.30; p=np.r_[curve([[-w*.25,in_*.5],[-w*.75,ln*.52],top[0]],n=8)[:-1],top,curve([top[-1],[w*.75,ln*.52],[w*.25,in_*.5]],n=8)[1:]]@rot(a-np.pi/2).T
            m.fill(p,tone,(.10,R*.03),[(-d,dark,.38,.98)],.5,grain=.5)
            for j in np.linspace(-.72,.72,9): b=np.array([[j*w*.45,ln*.42],[j*w*.72,ln*.66],[j*w*.95,ln*(.86-.10*j*j)]])@rot(a-np.pi/2).T; m.stroke(curve(b,n=8),.30,.05,.42)
            e=np.stack([x*.93,rim*.945-R*.006],1)[4:-4]@rot(a-np.pi/2).T; m.light(e,.1,.1,mid=R*.018)
    for k in range(26): a=r.uniform(0,6.28); q=np.array([np.cos(a),np.sin(a)])*R*.13*r.random()**.5; m.fill(curve([q+rot(b)@[R*.022,0] for b in (0,1.57,3.14,4.71)],True,4),.05,(.4,.4),line=.3)
    return m
def kiku(R=34,seed=1,tone=.04):
    m=Motif(R*2.2,seed=seed); r=m.r
    for l in range(5):
        f=1-.185*l; n=26-4*l; a0=r.uniform(0,6.28)
        for k in range(n): a=a0+k*2*np.pi/n+r.normal(0,.03); ln=R*f*r.uniform(.94,1.03); d=np.array([np.cos(a),np.sin(a)]); m.fill(petal_edge(r,a,ln*np.pi/n*.95,ln,.03,.7),tone,(.10,.6),[(-d,.85,.55,.9)],.38); m.stroke(np.array([d*ln*.55,d*ln*.9]),.35,.05,.45)
    m.fill(curve([rot(b)@[R*.13,0] for b in np.linspace(0,6.28,10)[:-1]],True,4),.25,(.55,1.2),line=.4)
    for k in range(18): a=k*2.4; q=np.array([np.cos(a),np.sin(a)])*R*.11*(k/18)**.5; m.stroke(np.array([q,q+[.01,.6]]),.5,.5,.9)
    return m
def leaf(L=40,seed=1,tone=.10,dark=.55):
    m=Motif(L*1.3,seed=seed); r=m.r; c=curve([[0,-L/2],[L*.05,0],[-L*.02,L/2]],n=30); n=normal(c); t=np.linspace(0,1,len(c)); w=L*.23*np.sin(np.pi*t**.85)**.9*(1+.10*np.abs(np.sin(t*22))); p=np.r_[c+n*w[:,None],(c-n*w[:,None])[::-1]]; m.fill(p,tone,(.25,L*.03),[((-1,0),dark,.45,.9)],.5); m.stroke(c,.9,.2,.95)
    for k in np.linspace(.12,.88,8):
        i=int(k*(len(c)-1))
        for sg in (1,-1): q=c[i]+sg*n[i]*w[i]*.9+(c[min(i+6,len(c)-1)]-c[i]); m.stroke(curve([c[i],(c[i]+q)/2+[0,-.6],q],n=6),.4,.1,.8)
    return m
def maple(R=9,seed=1,red=.85):
    """small red leaf"""
    m=Motif(R*2.4,seed=seed); r=m.r; p=[]; A=np.radians([-62,-20,22,90-22+22,118,158,200,242])[:7]; A=np.radians([-40,0,45,90,135,180,220]); ln=np.array([.55,.82,.95,1.05,.95,.82,.55])*R
    for k,a in enumerate(A):
        d=np.array([np.cos(a),np.sin(a)]); n=np.array([-d[1],d[0]]); l=ln[k]*r.uniform(.93,1.06); p+= [d*l*.34-n*l*.10,d*l*.58-n*l*.17,d*l*.66-n*l*.08,d*l,d*l*.66+n*l*.08,d*l*.58+n*l*.17]
        if k<6: b=(A[k]+A[k+1])/2; p.append(np.array([np.cos(b),np.sin(b)])*R*.24)
    p.append(np.array([0,-R*.16])); m.fill(np.array(p),.02,(.12,R*.08),red=red,line=.28,ink=.55)
    for k,a in enumerate(A): m.stroke(np.array([[0,0],[np.cos(a)*ln[k]*.75,np.sin(a)*ln[k]*.75]]),.25,.08,.45)
    m.stroke(curve([[0,-R*.1],[R*.06,-R*.5],[-R*.05,-R*.85]],n=6),.55,.4,red=red,cover=True); return m
def redpetals(R=7,seed=1):
    """a few loose red petals"""
    m=Motif(R*3.2,seed=seed); r=m.r
    for k in range(r.integers(2,5)):
        a=r.uniform(0,6.28); L=R*r.uniform(.62,1.); p=petal_edge(r,a,L*r.uniform(.30,.42),L,.16,.25)+r.normal(0,R*.30,2); d=np.array([np.cos(a),np.sin(a)]); m.fill(p,.02,(.10,R*.08),[(-d,.30,.5,1)],.22,red=.85,ink=.45)
    return m
def petal1(R=8,seed=1):
    """two or three loose petals drifting apart"""
    m=Motif(R*3.4,seed=seed); r=m.r; a0=r.uniform(0,6.28)
    for k in range(r.integers(2,4)):
        a=r.uniform(0,6.28); L=R*r.uniform(.8,1.1); c=np.array([np.cos(a0+k*2.2),np.sin(a0+k*2.2)])*R*(.0 if k==0 else 1.35); p=petal_edge(r,a,L*r.uniform(.42,.52),L,.10,.20)+c; d=np.array([np.cos(a),np.sin(a)]); m.fill(p,.02,(.08,R*.06),[(-d,.25,.5,1)],.22,red=.95,ink=.35)
    return m
# ------------------------------------------------------------------ clouds, water, wind
def spiral(c,R,a0,turns,sg=1,n=60,tight=.12): t=np.linspace(0,1,n); a=a0+sg*t*turns*2*np.pi; q=R*(1-t*(1-tight)); return np.asarray(c)+np.stack([np.cos(a)*q,np.sin(a)*q],1)
def cloud(W=80,H=46,seed=1,tone=.10,dark=.80,n=6):
    """swelling cloud: overlapping curls, dark under each rim"""
    m=Motif(W*1.25,H*1.5,seed=seed); r=m.r; B=[]
    for k in range(n): u=(k+.5)/n*2-1; B.append((u*W*.40+r.normal(0,W*.03),(1-u*u)*H*.18+r.normal(0,H*.10),H*r.uniform(.24,.36)))
    for k in range(n-2): u=(k+1)/(n-1)*2-1; B.append((u*W*.28,-H*.16+r.normal(0,H*.05),H*r.uniform(.20,.28)))
    for x,y,R in sorted(B,key=lambda q:-q[1]):
        a=np.linspace(0,2*np.pi,44)[:-1]; rad=R*(1+.05*np.sin(a*3+r.uniform(0,6))); p=np.stack([x+np.cos(a)*rad*1.1,y+np.sin(a)*rad],1); sg=r.choice([-1,1]); m.fill(p,tone,(.28,R*.14),[((.3*sg,-1),dark,.30,.95)],.6,grain=.5); S=spiral((x-sg*R*.12,y+R*.06),R*.74,np.radians(90-sg*80),1.15,sg); m.stroke(S,.75,.35,.92,mid=.6); S2=spiral((x-sg*R*.12,y+R*.06),R*.60,np.radians(90-sg*70),.9,sg); m.stroke(S2,2.2,.3,.45,mid=1.4)
    return m
def bars(W=120,H=50,seed=1,n=5,tone=.72):
    """wind bars: long dark bands with pale edges"""
    m=Motif(W*1.1,H*1.2,seed=seed); r=m.r
    for k in range(n):
        y=(k-(n-1)/2)*H/n; x0,x1=-W/2+r.uniform(0,W*.14),W/2-r.uniform(0,W*.14); c=curve([[x0,y+r.normal(0,1)],[x0*.4,y+H*.05*np.sin(k)],[x1*.4,y-H*.05],[x1,y+r.normal(0,1)]],n=20); t=np.linspace(0,1,len(c)); w=H/n*.56*np.minimum(np.sin(np.pi*t)**.35,1); nn=normal(c); p=np.r_[c+nn*w[:,None],(c-nn*w[:,None])[::-1]]; m.fill(p,tone,(0,1),[((0,1),-.55,.45,1.)],.5,grain=.45)
        for j in (-.5,-.15,.2): m.stroke(c[6:-6]+nn[6:-6]*(w[6:-6]*j)[:,None],.1,.1,.95,mid=.7)
    return m
def wave(W=110,H=90,seed=1,fingers=9,tone=.06):
    """breaking wave: striped back, hooked crest with foam fingers"""
    m=Motif(W*1.25,H*1.3,seed=seed); r=m.r; S=lambda q: np.asarray(q,float)*[W/2,H/2]
    crest=S([[-1,-.9],[-.85,-.35],[-.45,.25],[.05,.62],[.50,.66],[.82,.38],[.86,.02],[.66,-.16]]); inner=S([[.66,-.16],[.60,.10],[.40,.24],[.16,.12],[.02,-.20],[.05,-.58],[.30,-.95]]); p=np.r_[curve(crest,n=16),curve(inner,n=16)[1:]]; m.fill(p,tone,(.25,2.2),[((.55,-1),.55,.35,1.)],.9)
    C=curve(crest,n=16); I=curve(inner,n=16)[::-1]; C,I=even(C,.5),even(I,.5); n=160; c=C[np.linspace(0,len(C)-1,n).astype(int)]; i=I[np.linspace(0,len(I)-1,n).astype(int)]
    for k,t in enumerate(np.linspace(.10,.90,9)): q=c*(1-t)+i*t; e=int(n*(.97-.10*abs(t-.5))); m.stroke(q[4:e],.25,.35,.9,mid=1.9 if k%2 else .7)
    for k in range(fingers):                                             # foam
        t=k/(fingers-1); b=C[int((.45+.55*t)*(len(C)-1))]; a=np.radians(70-165*t+r.normal(0,9)); L=H*r.uniform(.10,.17); d=np.array([np.cos(a),np.sin(a)]); e=np.array([d[1],-d[0]]); f=curve([b-e*L*.34,b+d*L*.7-e*L*.28,b+d*L*1.15+e*L*.12,b+d*L*.85+e*L*.42,b+d*L*.55+e*L*.18,b+e*L*.30],True,7); m.fill(f,.02,(.16,1.),[(-d,.35,.6,1)],.6)
    for k in range(16): a=r.uniform(-.4,1.7); q=S([.55,.35])+np.array([np.cos(a),np.sin(a)])*H*r.uniform(.25,.42); R=r.uniform(.6,1.7); m.fill(curve([q+rot(b)@[R,0] for b in (0,1.57,3.14,4.71)],True,5),.02,(.2,.5),line=.4)
    return m
def flame(L=60,seed=1,red=0.,n=5,tone=.05):
    m=Motif(L*1.1,L*1.3,seed=seed); r=m.r
    for k in range(n): x=(k-(n-1)/2)*L*.15; h=L*(1-.20*abs(k-(n-1)/2))*r.uniform(.8,1.05); c=curve([[x,-L/2],[x+L*.09,-L/2+h*.35],[x-L*.07,-L/2+h*.7],[x+L*.05,-L/2+h]],n=14); t=np.linspace(0,1,len(c)); w=L*.10*(1-t)**.8*(1+.3*np.sin(t*7)); q=normal(c); m.fill(np.r_[c+q*w[:,None],(c-q*w[:,None])[::-1]],tone,(.3,1.2),[((0,-1),.55,.4,1)],.5,red=red); m.stroke(c[2:-8],.7,.1,.8)
    return m
def swirlmane(m,c,R,a0,n=9,spread=5.2,L=1.,tone=.03,seed=3,w=.17,dark=.7):
    """locks that fly out from a head and roll up at the ends"""
    r=np.random.default_rng(seed); c=np.asarray(c,float)
    for k in range(n):
        a=a0+(k/(max(n-1,1))-.5)*spread; l=R*L*r.uniform(.85,1.2); d=np.array([np.cos(a),np.sin(a)]); e=np.array([-d[1],d[0]])*(1 if k%2 else -1); base=c+d*R*.55; tipc=base+d*l*.80+e*l*.16; q=np.r_[curve([base-d*R*.1,base+d*l*.35-e*l*.06,base+d*l*.72-e*l*.10],n=10),spiral(tipc,l*.235,np.arctan2(-e[1],-e[0]),1.25,np.sign(d[0]*e[1]-d[1]*e[0]),40,.15)]; q=curve(even(q,l*.07),n=4); t=np.linspace(0,1,len(q)); wd=R*w*(1-t)**.55*(.75+.5*np.sin(np.pi*np.clip(t*1.6,0,1))); nn=normal(q); m.fill(np.r_[q+nn*wd[:,None],(q-nn*wd[:,None])[::-1]],tone,(.30,R*.02),[(-d,dark,.55,1.)],.5); m.stroke(q[3:-3],.25,.15,.85,mid=.55); m.stroke((q+nn*wd[:,None]*.5)[3:-12],.2,.1,.7,mid=.35); m.stroke((q-nn*wd[:,None]*.5)[3:-12],.2,.1,.7,mid=.35)
if __name__=='__main__':
    import sys; from PIL import Image; L=[sakura(20,2),peony(45,3),kiku(36,4),leaf(50,5),maple(12,6),cloud(90,52,7),bars(120,50,8),wave(110,90,9),flame(60,10)]; I=[]
    for k,m in enumerate(L): m.show('/tmp/_m.jpg'); i=Image.open('/tmp/_m.jpg').convert('RGB'); i.thumbnail((420,420)); I.append(i.copy())
    S=Image.new('RGB',(5*430,2*430),(200,153,122)); [S.paste(i,((k%5)*430,(k//5)*430)) for k,i in enumerate(I)]; S.save('/home/user/work/t/ink1.jpg',quality=90)
