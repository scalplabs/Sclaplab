"""mouth and eyelids of this man: teeth that touch in one even row, a pink mouth lining, lids that close to the end"""
from tmesh import *; import gnm as GM, hairs as HS
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
INNER=(.36,.10,.09,1); NOSTRIL=(.12,.035,.03,1)
def sock(): return GM.G['mouth_sock']>.5
def teeth(g):
    """each crown is widened until it meets its neighbours and its biting edge is evened out; returns moved copy"""
    g=g.copy(); F=GM.QF; k=GM.G['teeth']>.5; f=F[k[F].all(1)]; e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,3]],f[:,[3,0]]]; _,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(g),)*2)); ids=np.unique(l[k])
    for up in (1,0):
        T=[np.where(l==i)[0] for i in ids]; T=[t for t in T if (GM.G['upper_teeth_and_gums'][t]>.5).all()==bool(up)]; C=np.array([g[t].mean(0) for t in T]); zc=C[:,2].min(); o=np.argsort(np.arctan2(C[:,0],C[:,2]-zc+.004)); T=[T[i] for i in o]; C=C[o]; sg=-1. if up else 1.; n=len(T); new=[]; tips=np.array([(g[t][:,1]*sg).max()*sg for t in T]); fr=np.abs(np.arange(n)-(n-1)/2); lev=np.poly1d(np.polyfit(C[:,0],tips,4))(C[:,0]); lev=(lev+lev[::-1])/2; lev=.25*tips+.75*lev
        for i,t in enumerate(T):
            a,b=max(i-1,0),min(i+1,n-1); tn=C[b]-C[a]; tn[1]=0; tn/=np.linalg.norm(tn); P=g[t]; c=C[i]; u=(P-c)@tn; ext=lambda q,sd: ((g[T[q]]-c)@tn*sd).max()*sd; mr=ext(i,1); ml=ext(i,-1); hb=(mr+ext(b,-1))/2 if b!=i else mr; ha=-(ml+ext(a,1))/2 if a!=i else -ml; hb,ha=[float(np.clip(x_,.0022,.0066))+.00022 for x_ in (hb,ha)]; half=np.where(u>0,hb,ha)
            y=P[:,1]*sg; y1=y.max(); dep=(y1-y)/.0085                          # 0 at the biting edge, 1 near the gum
            # the crown keeps its width down to the edge
            bands=np.linspace(0,1.1,9); pf=lambda sd: np.array([max((u[k_]*sd).max() if (k_:=(dep>q-.10)&(dep<q+.22)).any() else .003,.0012) for q in bands]); pr=np.where(u>0,np.interp(dep,bands,pf(1)),np.interp(dep,bands,pf(-1))); wide=half*(1-.13*np.exp(-dep/.07)-.10*sm(.6,1.1,dep)); fac=(wide/pr).clip(.97,1.9); u2=u*fac; P=P+tn*(u2-u)[:,None]
            if fr[i]<5:                                                      # front teeth: a nearly straight edge
                q=(u2/half).clip(-1,1); xs=np.linspace(-1,1,13); env=np.array([y[np.abs(q-x)<.22].max() if (np.abs(q-x)<.22).any() else y1 for x in xs]); tar=lev[i]*sg-(.0003 if .9<fr[i]<2 else 0.)-(.0005+.0005*(fr[i]>1))*np.abs(xs)**3; P[:,1]+=sg*np.interp(q,xs,(tar-env).clip(-.0015,.0030))*sm(.75,.0,dep)
            new.append(P)
        for t,P in zip(T,new): g[t]=P
    lo=GM.G['lower_teeth_and_gums']>.5; b=sm(.0080,.0135,np.abs(g[:,0]))*lo; g[:,1]-=.0058*b+.0030*sm(.0130,.0190,np.abs(g[:,0]))*lo; g[:,0]*=1-.15*sm(.0100,.0200,np.abs(g[:,0]))*lo                # the lower back teeth sit lower and further in, out of the corner of the open mouth
    w=sm(.0115,.0155,np.abs(g[:,0]))*lo; yb=g[lo&(GM.G['teeth']>.5),1].min(); g[:,1]-=w*.55*(g[:,1]-yb).clip(0)
    return g
def blink(g,mo):
    """the blink morph, topped up until the upper lid rests on the lower one all along the slit"""
    mo=mo.copy(); rm=HS.rim(g); ex=GM.G['eye_exteriors']>.5; near=(GM.G['skin']>.5)
    for nm,sg in (('L',1),('R',-1)):
        ui,li=[np.asarray(a) for a in rm[nm]]; E=g[ex&(g[:,0]*sg>0)]; c=E.mean(0); un=lambda x:x/np.linalg.norm(x,axis=-1,keepdims=True); tr=cKDTree(un(E-c)); Re=np.linalg.norm(E-c,axis=1); U0=g[ui]; L0=g[li]; cu=HS.along(U0,np.linspace(0,1,80)); cl=HS.along(L0,np.linspace(0,1,80)); k=np.where(near&(np.linalg.norm(g-c,axis=1)<.030))[0]; du,ju=cKDTree(cu).query(g[k]); dl,jl=cKDTree(cl).query(g[k]); s_=np.linspace(0,1,80)
        wu=sm(.011,.0006,du)*((du<=dl)); wu=np.where(du<=dl,wu,0)
        for it in range(6):
            X=g+mo; iy=lambda I: (lambda P: (P[np.argsort(P[:,0]*sg)][:,0]*sg,P[np.argsort(P[:,0]*sg)][:,1]))(X[I]); ux,uy=iy(ui); lx,ly=iy(li); xx=X[k,0]*sg; res=(np.interp(xx,ux,uy)-np.interp(xx,lx,ly)+.0005).clip(0,None); ends=sm(lx.min()-.001,lx.min()+.003,xx)*sm(lx.max()+.001,lx.max()-.003,xx); mo[k,1]-=res*wu*ends
            q=X[k]*0+g[k]+mo[k]-c; d_,j=tr.query(un(q),k=3); rr=Re[j].max(1)+.0005; h=np.linalg.norm(q,axis=1); push=(rr-h).clip(0,.004)*np.maximum(wu,0)*(q[:,2]>0); mo[k]+=un(q)*push[:,None]
        print('lid gap',nm,round(float(res[wu>.95].max()*1000),2),'mm')
    return mo
def morph(k,g=None,nk=None):
    from tbuild import expr2; m=HEAD*np.tensordot(expr2(k),GM.BE,1); return blink(g,m) if k=='blink' and g is not None else m
