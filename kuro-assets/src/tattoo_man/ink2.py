"""the big figures: dragon, old man's masks, lion dog, carp scales"""
from ink import *
def halo(m,p,rad=5.,a=.7):
    """shadow that a shape throws on what lies under it"""
    r=m.mask(p,pad=int(rad*PX*2.2))
    if r is None: return
    q,sl=r; g=cv2.GaussianBlur(q,(0,0),rad*PX*.55); m.K[sl]=np.maximum(m.K[sl],np.clip(m.K[sl]+a*g,0,.97))*(m.A[sl]>.02)+m.K[sl]*(m.A[sl]<=.02)
def ell(c,rx,ry,a=0,n=22): t=np.linspace(0,2*np.pi,n+1)[:-1]; return np.asarray(c)+np.stack([np.cos(t)*rx,np.sin(t)*ry],1)@rot(a).T
def body(m,c,w,belly=1,scale=7.5,tone=.05,dark=.80,fins=True,t0=0.,chunk=1):
    """scaled body along c (tail to head); w(t) half width in mm; belly: which side the plates are on"""
    r=m.r; c=even(c,1.); L=len(c); t=np.linspace(0,1,L); W=np.array([w(x) for x in t]); n=normal(c)*belly; at=lambda i,v: c[i]+n[i]*(W[i]*v)
    i=3; row=0
    while i<L-3:
        st=max(int(scale*(.45+.55*W[i]/W.max())*.62),2); j=min(i+st,L-1); i2=max(i-int(st*2.4),0)
        if row%4==0:                                                       # shadow on older loops, then the skin of this stretch
            e=min(i+st*6,L-1); k=np.arange(i,e+1,max((e-i)//8,1)); pl=np.r_[[at(a,1.02) for a in k],[at(a,-1.02) for a in k[::-1]]]; halo(m,pl,5.5,.75)
        if fins and row%2==0:
            d=nz(c[j]-c[i]); b0,b1=at(i,-.92),at(j,-.92); tip=at(i,-1.)-n[i]*W[i]*.55-d*st*1.3; m.fill(curve([b0-d*st*.2,tip,b1+d*st*.3,at(j,-.6)],True,6),tone,(.25,.8),[(d,.6,.3,1)],.45); m.stroke(np.array([tip*.8+b1*.2,b1*.75+tip*.25]),.1,.4,.6)
        nc=max(int(round(W[i]*1.35/(scale*(.45+.55*W[i]/W.max())))),3); off=.5*(row%2)/nc; hw=W[i]*1.35/nc/2
        for q in range(-1,nc+1):
            v=-1.+1.32*(q+.5)/nc+1.32*off
            if v<-1.08 or v>.36: continue
            o=at(j,v); d=nz(c[j]-c[i2]); nn=n[j]; ln=st*2.25; hh=hw*1.12; a=np.linspace(0,np.pi,9); s_=np.stack([-np.sin(a)*ln,np.cos(a)*hh],1); p=o+s_[:,:1]*d+s_[:,1:]*nn; rd=.18*abs(v+.3); m.fill(p,tone+rd,(.14,.5),[(d,dark,.38,.95)],.42,grain=.4)
            m.light(o-d*ln*.93+np.stack([np.cos(a[2:-2])*hh*.62],1)*nn+np.sin(a[2:-2])[:,None]*0*d,.1,.1,mid=.55)
        p=np.array([at(j,.33),at(j,1.),c[i]+n[i]*W[i]*1.03-nz(c[j]-c[i])*st*.35,at(i,.33)]); m.fill(curve(p,True,4),tone,(.15,.5),[(nz(c[j]-c[i]),.55,.45,1.),(-n[i],.25,.5,1)],.45)
        i=j; row+=1
def claw(m,c,a,R,sg=1):
    """foot with four talons"""
    d=np.array([np.cos(a),np.sin(a)]); e=np.array([-d[1],d[0]])*sg; c=np.asarray(c,float); A=c-d*R*1.5-e*R*.3; B=c-d*R*.7+e*R*.25; leg=np.r_[curve([A-e*R*.42,B-e*R*.36,c-e*R*.28],n=8),curve([c+e*R*.28,B+e*R*.40,A+e*R*.42],n=8)]; halo(m,leg,4,.7); m.fill(leg,.08,(.3,1.2),[(-e,.5,.4,1)],.55)
    for k in range(9): q=A*(1-k/9)+c*(k/9); m.stroke(curve([q-e*R*.3,q+d*R*.10,q+e*R*.3],n=5),.35,.35,.75)
    for k,b in enumerate((-.95,-.38,.18,.75)):
        v=rot(b*sg)@d; u=np.array([-v[1],v[0]])*sg; l=R*(.62 if k else .5); q=c+v*l; p=np.r_[curve([c-u*R*.20,c+v*l*.5-u*R*.19,q-u*R*.13],n=6),curve([q+u*R*.14,c+v*l*.5+u*R*.18,c+u*R*.2],n=6)]; m.fill(p,.05,(.25,.7),[(-u,.5,.5,1)],.5)
        for z in (.35,.55,.75): m.stroke(curve([c+v*l*z-u*R*.16,c+v*l*(z+.06),c+v*l*z+u*R*.16],n=5),.3,.3,.8)
        t=curve([q-u*R*.13,q+v*R*.30-u*R*.05,q+v*R*.55+u*R*.30],n=8); z=curve([q+v*R*.55+u*R*.30,q+v*R*.28+u*R*.16,q+u*R*.14],n=8); m.fill(np.r_[t,z[1:]],.02,(.1,.5),[(-v,.65,.5,1)],.5)
def dragonhead(m,c,R,a=0.,flip=1,seed=5):
    """looks to the right when a=0, flip=1"""
    r=np.random.default_rng(seed); M_=Motif(R*5.2,R*5.0,seed=seed); S=lambda q: np.asarray(q,float)*R; C=lambda q,n=10,cl=True: curve(S(q),cl,n); k=M_
    swirlmane(k,S([-.35,.05]),R*.95,np.pi*1.0,13,4.3,1.25,.04,seed,.15,.75)
    for q,d in (([[-.45,.55],[-.85,1.0],[-1.35,1.30],[-1.55,1.75],[-1.30,1.40],[-.72,1.18],[-.22,.72]],0),([[-.10,.70],[-.35,1.25],[-.72,1.72],[-.70,2.15],[-.48,1.75],[.0,1.35],[.18,.78]],1)):      # horns
        p=C(q,8); halo(k,p,3,.6); k.fill(p,.05,(.25,1.2),[((1,-.6),.6,.4,1)],.6)
        for z in np.linspace(.12,.8,7): i=int(z*(len(p)/2-1)); k.stroke(curve([p[i],(p[i]+p[-1-i])/2+S([.03,.05]),p[-1-i]],n=5),.35,.35,.75)
    jaw=C([[-.35,-.30],[-.20,-.78],[.20,-1.05],[.72,-1.02],[1.10,-.80],[1.18,-.58],[.80,-.66],[.40,-.62],[.15,-.38]],9); halo(k,jaw,3,.6); k.fill(jaw,.06,(.25,1.5),[((-.2,-1),.6,.4,1)],.65)
    mouth=C([[.05,-.20],[.50,-.16],[1.12,-.20],[1.22,-.52],[.80,-.72],[.35,-.68],[.02,-.45]],8); k.fill(mouth,.92,line=.5); tg=C([[.15,-.50],[.55,-.50],[.92,-.42],[1.20,-.16],[1.34,-.30],[1.05,-.60],[.60,-.68],[.25,-.64]],8); k.fill(tg,.10,(.2,1),[((0,-1),.5,.4,1)],.45,red=.55)
    for x,y,h,w in ((.42,-.63,.14,.07),(.60,-.68,.15,.07),(.78,-.70,.16,.07),(1.02,-.66,.34,.09)): k.fill(C([[x-w,y-.03],[x-w*.3,y+h*.6],[x+w*.2,y+h],[x+w,y-.02]],5),.02,(.1,.4),line=.4)
    top=C([[-.50,.10],[-.42,.52],[-.10,.72],[.22,.66],[.42,.40],[.72,.34],[.98,.42],[1.24,.36],[1.38,.14],[1.30,-.10],[1.02,-.18],[.66,-.13],[.30,-.20],[.02,-.34],[-.30,-.28]],9); halo(k,top,3,.5); k.fill(top,.05,(.22,1.5),[((-.3,-1),.55,.45,1),((-1,0),.4,.6,1)],.7)
    for x,y,h,w in ((1.22,-.10,.36,.085),(.98,-.15,.18,.06),(.80,-.13,.16,.06),(.62,-.13,.16,.06),(.44,-.16,.15,.06),(.28,-.20,.22,.07)): k.fill(C([[x-w,y+.03],[x-w*.4,y-h*.6],[x+w*.1,y-h],[x+w,y+.02]],5),.02,(.1,.4),line=.4)
    k.fill(C([[1.02,.20],[1.10,.42],[1.32,.40],[1.42,.20],[1.30,.06],[1.10,.06]],8),.05,(.25,1),[((-.4,-1),.6,.4,1)],.55); k.fill(S(ell([1.27,.18],.055,.04,.5)),.95,line=.3); k.stroke(C([[1.05,.25],[1.14,.14],[1.10,.04]],6,False),.4,.3,.9)
    for q in ([[.50,.28],[.66,.10],[.90,.06],[.98,.16]],[[.42,.20],[.55,-.02],[.85,-.06]],[[.72,.33],[.80,.22],[.94,.20]]): k.stroke(C(q,8,False),.3,.2,.9,mid=.9)
    for j in range(5): k.stroke(C([[.30-.14*j,-.18-.02*j],[.18-.14*j,-.06],[.10-.14*j,.04+.03*j]],6,False),.7,.2,.7)
    eye=C([[.06,.20],[.20,.36],[.40,.30],[.46,.16],[.28,.10]],8); k.fill(C([[-.06,.16],[.12,.46],[.44,.40],[.56,.14],[.30,.02]],8),.55,(.3,1),line=.5); k.fill(eye,.0,(.15,.5),line=.6); k.fill(S(ell([.31,.22],.065,.075)),.95,line=.2); k.light(S([[.325,.25],[.335,.255]]),.5)
    for q in ([[-.20,.34],[.02,.62],[.30,.62],[.56,.40],[.62,.26],[.40,.44],[.16,.46],[-.02,.30]],): p=C(q,8); k.fill(p,.04,(.3,1),[((0,-1),.6,.4,1)],.6)
    for j in range(7): x=-.16+j*.10; k.fill(C([[x,.42+.10*np.sin(j)],[x-.10,.70],[x-.16,.86+.05*np.sin(j*2)],[x+.02,.72],[x+.10,.48]],6),.03,(.2,.6),[((0,-1),.6,.4,1)],.4)
    for q in ([[1.20,.02],[1.65,.25],[1.95,.05],[2.20,.35],[2.45,.30]],[[1.12,-.02],[1.50,-.35],[1.80,-.20],[2.10,-.60],[2.42,-.55]]): L=C(q,16,False); k.stroke(L,2.3*R/30,.5,.95,cover=True); k.light(L[2:-6],1.1*R/30,.1)
    swirlmane(k,S([.45,-.82]),R*.42,-np.pi*.55,7,1.9,1.25,.04,seed+1,.20,.7)
    halo_src=k; m.paste(k,c,a,1.,flip<0)
def orb(R=14,seed=1):
    m=Motif(R*3.4,seed=seed); swirlmane(m,(0,0),R*1.0,np.pi/2,11,5.7,.72,.05,seed,.20,.5); m.fill(ell((0,0),R,R),.02,(.35,R*.12),[((.4,-1),.35,.5,1)],.7,red=.85); m.fill(ell((0,0),R*.62,R*.62),.0,(.3,R*.1),line=.5,red=.9); m.light(spiral((0,0),R*.5,0,1.2),.2,.2,mid=R*.06); m.fill(ell((-R*.38,R*.42),R*.16,R*.09,.7),.0,line=.0); return m
def dragon(pts,wid,head,size,W=300,H=300,seed=1,belly=1,flip=1,claws=(),scale=8.,pearl=None,tail=True):
    """pts: body line from tail to head"""
    m=Motif(W,H,seed=seed); c=curve(pts,n=24); w=lambda t: wid*(np.clip(t/.55,0,1)**.75*(1-.18*sm(.75,1,t)))+1.2; body(m,c,w,belly,scale)
    if tail: swirlmane(m,c[0],wid*1.1,np.arctan2(*(c[0]-c[6])[::-1]),7,2.2,1.5,.05,seed,.16,.7)
    for q in claws: claw(m,*q)
    dragonhead(m,head[:2],size,head[2],flip,seed+3)
    if pearl: m.paste(orb(pearl[2],seed),pearl[:2])
    return m
def oldman(W=92,H=118,seed=1,mood=0.):
    """carved mask of an old man: furrowed brow, drooping eyes"""
    m=Motif(W*1.15,H*1.12,seed=seed); r=m.r; S=lambda q: np.asarray(q,float)*[W/2,H/2]; C=lambda q,n=10,cl=True: curve(S(q),cl,n); mir=lambda q: np.asarray(q,float)*[-1,1]
    face=C([[0,1],[.55,.95],[.90,.62],[.97,.15],[.88,-.35],[.62,-.75],[.28,-.97],[0,-1],[-.28,-.97],[-.62,-.75],[-.88,-.35],[-.97,.15],[-.90,.62],[-.55,.95]],8); m.fill(face,.10,(.55,4.),[((0,1),.35,.80,1.),((0,-1),.40,.72,1.)],1.0)
    for sg in (1,-1):
        f=(lambda q: np.asarray(q,float)) if sg>0 else mir; j=lambda: r.normal(0,.008)
        for c_,rd,a in (((.46,.20),(.30,.20),.55),((.62,-.28),(.14,.34),.45),((.16,.12),(.07,.30),.40),((.34,-.62),(.20,.12),.30),((.80,.25),(.12,.4),.35)): m.soft(f(c_)*[W/2,H/2],np.array(rd)*[W/2,H/2],a)
        # brow ridge: raised in the middle, falling outward (sad)
        b=C(f([[.06,.48+mood*.06],[.22,.56+mood*.04],[.50,.44],[.78,.20],[.84,.10],[.60,.25],[.40,.34],[.20,.40],[.10,.36]]),8); halo(m,b,2.5,.5); m.fill(b,.04,(.25,1.2),[((0,-1),.6,.4,1)],.7)
        for k in range(9): u=k/8; q=np.array([.10+.66*u,.45-.27*u**1.6+.05*np.sin(np.pi*u)]); m.stroke(C(f([q+[0,-.03],q+[.05,.06+.02*np.sin(k)],q+[.12,.05]]),5,False),.7,.1,.85)
        sock=C(f([[.16,.16],[.34,.28],[.60,.20],[.78,.0],[.60,-.07],[.36,-.03]]),8); m.fill(sock,.55,(.25,1.),line=.6,grain=.5)
        eye=C(f([[.20,.10],[.38,.19],[.58,.11],[.71,-.01],[.52,-.02],[.34,.02]]),8); m.fill(eye,.02,(.2,.6),line=.8); ir=S(ell(f([.47,.075]),.085,.072)); m.fill(ir,.35,(.5,.8),line=.5); m.fill(S(ell(f([.47,.075]),.036,.032)),.98,line=.1)
        lid=C(f([[.16,.14],[.36,.27],[.60,.18],[.80,-.03],[.60,.10],[.38,.17]]),8); m.fill(lid,.12,(.2,.7),[((0,-1),.5,.5,1)],.6)
        for z in range(4): m.stroke(C(f([[.22+.02*z,-.06-.05*z],[.44,-.14-.055*z],[.70-.02*z,-.10-.05*z]]),8,False),.15,.1,.85,mid=.75-.1*z)
        for z in range(4): m.stroke(C(f([[.80+.02*z,.04+.05*z],[.88,.02+.07*z],[.95,.06+.09*z]]),5,False),.5,.1,.8)
        m.stroke(C(f([[.20,-.20],[.36,-.33],[.46,-.55],[.40,-.74]]),10,False),.5,.3,.95,mid=1.9); m.stroke(C(f([[.30,-.18],[.56,-.34],[.64,-.60]]),10,False),.3,.2,.85,mid=1.1); m.stroke(C(f([[.66,-.16],[.76,-.38],[.70,-.62]]),10,False),.2,.2,.7,mid=.9)
        m.fill(C(f([[.10,-.14],[.22,-.10],[.29,-.22],[.22,-.33],[.10,-.32]]),8),.08,(.25,1),[((0,-1),.6,.4,1)],.7); m.stroke(C(f([[.06,-.33],[.14,-.36],[.20,-.31]]),6,False),1.,.6,.95)
    m.fill(C([[-.08,.38],[.08,.38],[.10,.05],[.17,-.18],[.12,-.35],[0,-.39],[-.12,-.35],[-.17,-.18],[-.10,.05]],8),.05,(.28,1.6),[((1,0),.40,.62,1),((0,-1),.5,.70,1)],.55); m.light(C([[-.02,.28],[-.01,0],[-.03,-.2]],8,False),.4,.2,mid=2.)
    for z in range(5): y=.55+.085*z; s_=1-.10*z; m.stroke(C([[-.52*s_,y-.06+r.normal(0,.01)],[-.26,y+.045],[0,y-.035],[.26,y+.045],[.52*s_,y-.06+r.normal(0,.01)]],9,False),.2,.2,.9,mid=1.35-.14*z); m.light(C([[-.46*s_,y-.10],[-.24,y+.005],[0,y-.07],[.24,y+.005],[.46*s_,y-.10]],9,False),.1,.1,mid=.9)
    for sg in (1,-1): m.stroke(C([[.045*sg,.40],[.06*sg,.52],[.03*sg,.62]],6,False),1.3,.2,.95)
    up=C([[-.34,-.60],[-.16,-.50],[0,-.53],[.16,-.50],[.34,-.60],[.15,-.60],[0,-.615],[-.15,-.60]],8); op=C([[-.32,-.61],[0,-.60],[.32,-.61],[.20,-.70],[0,-.73],[-.20,-.70]],8); m.fill(op,.92,line=.5)
    for x in (-.14,-.05,.04,.13): m.fill(S([[x,-.605],[x+.075,-.605],[x+.07,-.645],[x+.005,-.645]]),.03,(.1,.3),line=.35)
    m.fill(up,.10,(.25,.8),[((0,-1),.5,.5,1)],.6); m.fill(C([[-.26,-.70],[0,-.735],[.26,-.70],[.15,-.80],[0,-.82],[-.15,-.80]],8),.10,(.25,.8),[((0,-1),.5,.5,1)],.6)
    for k in range(13): x=(k-6)/6*.34; m.stroke(C([[x,-.86],[x*1.1+.03*np.sin(k),-.95],[x*.9,-1.03]],6,False),.8,.1,.8)
    return m
def hood(W=100,H=86,seed=1):
    """striped cloth over the head of the mask"""
    m=Motif(W*1.2,H*1.15,seed=seed); S=lambda q: np.asarray(q,float)*[W/2,H/2]; p=curve(S([[-.98,-.95],[-.92,-.2],[-.55,.55],[.0,.95],[.30,.80],[.66,.40],[.95,-.25],[1.0,-.95],[.45,-.62],[0,-.52],[-.45,-.62]]),True,10); m.fill(p,.08,(.35,2.5),[((-1,-.3),.45,.5,1)],.9)
    for k in range(11): u=k/10*2-1; m.stroke(curve(S([[u*.96,-.90+.34*(1-u*u)],[u*.80+.02,-.1+.2*(1-u*u)],[u*.34,.42+.20*(1-u*u)],[.02+u*.06,.86]]),n=12),.5,.3,.92,mid=2.5 if k%2 else .6)
    for z in (0,.07): m.stroke(curve(S([[-.97,-.86+z],[-.45,-.54+z],[0,-.44+z],[.45,-.54+z],[.99,-.86+z]]),n=12),.9,.9,.95)
    return m
def shishi(R=46,seed=1):
    """lion dog, seen from the front three quarters, mane in curls"""
    m=Motif(R*3.1,R*3.1,seed=seed); r=m.r; S=lambda q: np.asarray(q,float)*R; C=lambda q,n=9,cl=True: curve(S(q),cl,n)
    swirlmane(m,(0,0),R*.92,np.pi/2,17,6.0,.80,.02,seed,.17,.62); swirlmane(m,(0,0),R*.70,np.pi/2+.2,14,5.6,.74,.02,seed+1,.17,.62)
    f=C([[-.55,.35],[-.30,.62],[.05,.66],[.42,.56],[.62,.25],[.62,-.15],[.45,-.52],[.10,-.72],[-.25,-.66],[-.52,-.35],[-.62,0]],8); halo(m,f,4,.7); m.fill(f,.03,(.25,2),[((0,-1),.4,.6,1),((-1,0),.35,.6,1)],.7)
    m.fill(C([[-.34,-.22],[0,-.30],[.38,-.20],[.44,-.44],[.20,-.64],[-.10,-.66],[-.34,-.46]],8),.92,line=.7); m.fill(C([[-.16,-.44],[.06,-.38],[.26,-.44],[.18,-.60],[-.04,-.62]],8),.08,(.2,1),line=.4,red=.5)
    for x,h in ((-.26,-.20),(-.12,-.09),(0,-.08),(.12,-.09),(.30,-.20)): m.fill(C([[x-.05,-.24],[x-.01,-.25+h],[x+.05,-.24]],5),.02,(.1,.4),line=.4)
    for x,h in ((-.20,.17),(.24,.17)): m.fill(C([[x-.05,-.60],[x,-.60+h],[x+.05,-.60]],5),.02,(.1,.4),line=.4)
    m.fill(C([[-.24,-.02],[-.10,.14],[.06,.16],[.22,.12],[.34,-.04],[.20,-.18],[.04,-.13],[-.12,-.18]],8),.04,(.25,1.5),[((0,-1),.6,.4,1)],.7)
    for x in (-.10,.18): m.fill(S(ell([x,-.05],.05,.032)),.95,line=.3)
    for sg,ox in ((1,.06),(-1,.0)):
        q=lambda p: np.asarray(p,float)*[sg,1]+[ox,0]; m.fill(C(q([[.06,.16],[.18,.36],[.40,.34],[.50,.16],[.28,.08]]),8),.6,(.2,1),line=.6); m.fill(S(ell(q([.29,.21]),.13,.10)),.0,(.15,.6),line=.7); m.fill(S(ell(q([.27,.20]),.052,.055)),.97,line=.2); b=C(q([[.02,.26],[.10,.46],[.30,.54],[.52,.44],[.62,.24],[.44,.38],[.26,.40],[.12,.30]]),8); m.fill(b,.02,(.25,1),[((0,-1),.6,.4,1)],.6); m.stroke(S(spiral(q([.52,.42]),.13,0,1.2,sg)),.3,.3,.9,mid=.8); m.stroke(C(q([[.34,-.02],[.46,-.14],[.50,-.32],[.42,-.46]]),8,False),.3,.2,.9,mid=1.2)
    for k in range(9): x=-.30+.08*k; m.stroke(C([[x,-.70],[x+.04*np.sin(k),-.86],[x+.03,-1.0]],6,False),1.3,.1,.9,cover=True)
    return m
def loops_(n,R,h): t=np.linspace(0,1,n); return t
if __name__=='__main__':
    from PIL import Image; import sys
    D=dragon([[-120,-110],[-60,-130],[10,-105],[30,-50],[-20,-10],[-85,10],[-100,70],[-40,110],[35,95],[60,45],[30,10]],24,(40,-20,-.5),30,300,310,3,1,1,[((95,90),.6,26,1),((-120,-30),3.4,24,-1)],9.,(105,-70,13)); L=[D,oldman(seed=2),shishi(44,3),hood(seed=2)]; I=[]
    for m in L: m.show('/tmp/_m.jpg'); i=Image.open('/tmp/_m.jpg').convert('RGB'); i.thumbnail((900,900)); I.append(i.copy())
    S=Image.new('RGB',(1850,1400),(200,153,122)); S.paste(I[0],(0,0)); S.paste(I[1],(900,0)); S.paste(I[2].resize((620,620)),(900,760)); S.paste(I[3],(1430,0)); S.save('/home/user/work/t/ink2.jpg',quality=90)
