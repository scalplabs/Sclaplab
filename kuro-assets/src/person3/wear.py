"""the two outfits"""
from gar import *
def girth(B,T,y,x0=None,rad=.25):
    """how far it is round the body at height y (convex)"""
    from scipy.spatial import ConvexHull
    k=(np.abs(B[:,1]-y)<.012)&(np.abs(B[:,0]-(x0 or 0))<rad); q=B[k][:,[0,2]]; h=ConvexHull(q); return h.area,np.ptp(q[:,0]),q[:,1].mean(),np.ptp(q[:,1])
def bodysurf(rig,W,b,extra=None):
    F,_=C.quads(b['sizes'],b['fv'],b['fuv']); ok=b['keep'][F].all(1); F=F[ok]; T=np.concatenate([F[:,[0,1,2]],F[F[:,3]>=0][:,[0,2,3]]]); u=np.unique(T); mp=np.full(len(b['P']),-1); mp[u]=np.arange(len(u)); return Body(b['P'][u],mp[T],W[u]),u
def dresspose(rig,arm=32,leg=15):
    """arms straight, out to the side and in one plane; legs apart"""
    d={}; P=rig.P
    for sd,s in (('L',1),('R',-1)):
        d['thigh.'+sd]=R.from_euler('z',s*leg,degrees=True); d['foot.'+sd]=R.from_euler('z',-s*leg,degrees=True); want=np.array([s*np.cos(np.radians(arm)),-np.sin(np.radians(arm)),0]); u=nrm(P['forearm.'+sd]-P['upper_arm.'+sd]); fo=nrm(P['hand.'+sd]-P['forearm.'+sd]); a=rb(u,want); d['upper_arm.'+sd]=a; d['forearm.'+sd]=rb(a.apply(fo),want)
    return rig.pose(d)
def top(rig,B,h,o,rng,Pw):
    """o: ease (m round the chest), length below the hips, sleeve width, neck width.."""
    P=Pw; J=lambda n: P[n]; sh=J('upper_arm.L'); el=J('forearm.L'); hd=J('hand.L'); yc=sh[1]-.13; G,_,_,_=girth(B,None,yc+.02,rad=.17); Gh,_,_,_=girth(B,None,J('hips')[1]+.02,rad=.25); hw=max(G,o.get('hipease',0)+Gh*.0)/4+o['ease']/4; ny=J('neck')[1]+o.get('necky',.018); nw=o['neckw']; hem=J('hips')[1]-o['below']; a2=lambda p: np.array([p[0],p[1]]); ax=a2(hd)-a2(sh); ax/=np.linalg.norm(ax); nn=np.array([-ax[1],ax[0]]); nn=nn if nn[1]>0 else -nn
    tip=a2(sh)+np.array([-.012,.016]); armL=(np.linalg.norm(el-sh)+np.linalg.norm(hd-el))+o.get('sleeve',.02); su=o['sleevew']/2; cu=o['cuffw']/2; s0=np.array([nw,ny]); sl0=tip+nn*.0
    upper=[s0,sl0]+[a2(sh)+nn*.022+ax*armL*t-nn*(.022-(su+(cu-su)*t)*.5)*t for t in (.3,.6,1.)]; e1=upper[-1]; e0=e1-nn*cu; arm=np.array([hw,yc-o['drop']]); wr=[e0]+[e0+(arm-e0)*t for t in (.35,.7)]; 
    under=np.concatenate([line([e0,arm+ax*.06],.01)[:-1],curve(arm+ax*.06,arm+ax*.02,arm+[0,-.02],arm+[0,-.07],12)]); hemw=hw*o.get('hemf',1.); side=[arm+[0,-.07],[hemw,hem+.07],[hemw,hem]] if not o.get('nip') else np.concatenate([curve(arm+[0,-.07],arm+[-o['nip']*.6,-.11],[hw-o['nip'],hem+.19],[hw-o['nip'],hem+.16],10)[:-1],curve([hw-o['nip'],hem+.16],[hw-o['nip'],hem+.11],[hemw-.006,hem+.05],[hemw,hem],12)])
    mir=lambda q: (np.asarray(q)*[-1,1])[::-1]; sw=o.get('swoop',.0)
    def secs(nd): nl=curve([-nw,ny],[-nw*.98,ny-nd*.75],[-nw*.55,ny-nd],[0,ny-nd],14); nl=np.concatenate([nl,(nl*[-1,1])[::-1][1:]]); return [('neck',nl),('shL',upper),('cuffL',[e1,e0]),('unL',under),('sideL',side),('hem',[[hemw,hem],[0,hem],[-hemw,hem]]),('sideR',mir(side)),('unR',mir(under)),('cuffR',mir([e1,e0])),('shR',mir(upper))]
    F=panel(secs(o['nfront']),h,rng); K=panel(secs(o['nback']),h,rng); zc=J('chest')[2]*.5+sh[2]*.5
    def place(V,sg):
        bd=np.concatenate([line(p,.008) for n,p in secs(.02) if n not in ('neck','hem','cuffL','cuffR')]); d=cKDTree(bd).query(V)[0]; z=.145*np.sqrt(1-(1-np.clip(d/.11,0,1))**2); t=np.clip(((V*[np.sign(V[:,0]+1e-9)[0] if 0 else 1,1]))[:,0].__abs__()-sh[0],0,None)/max(abs(hd[0]-sh[0]),.01); zc_=zc*(1-np.clip(t*4,0,1))+sh[2]*np.clip(t*4,0,1); z=z*(1-.45*np.clip(t,0,1)); return np.c_[V,zc_+sg*z]
    parts=[(F[0],F[1],F[2],place(F[0],1)),(K[0],K[1][:,::-1],K[2],place(K[0],-1))]; prs=[(0,n,1,n,False) for n in ('shL','unL','sideL','shR','unR','sideR')]; return parts,prs,dict(hem=hem,cuff=(e1+e0)/2,ax=ax,armL=armL,ny=ny,nw=nw,hw=hw)
def pants(rig,B,h,o,rng,M_):
    P=rig.P; wy=P['hips'][1]+o['rise']; G=girth(B,None,wy,rad=.22)[0]; Gh=girth(B,None,P['hips'][1]-.03,rad=.25)[0]; w=(G+o['waist'])/4; hp=(Gh+o['hip'])/4; cr=P['hips'][1]-o['crotch']; T=lambda n: (M_[rig.names.index(n.split('.')[0]+'.'+n.split('.')[1]),:3,:3]@P[n]+M_[rig.names.index(n.split('.')[0]+'.'+n.split('.')[1]),:3,3])
    kn=(M_[rig.names.index('thigh.L')]@np.r_[P['shin.L'],1])[:2]; an=(M_[rig.names.index('shin.L')]@np.r_[P['foot.L'],1])[:2]; ax=(an-kn)/np.linalg.norm(an-kn); nn=np.array([-ax[1],ax[0]]); nn=nn if nn[0]>0 else -nn; end=an+ax*o['len']; kw,hw=o['knee']/4,o['hemw']/4; hy=P['hips'][1]-.04
    out=np.concatenate([curve([w,wy],[w+.01,wy-.05],[hp,hy+.07],[hp,hy],14),[kn+nn*kw*2*.5+nn*kw*.0],[end+nn*hw]]); out[-2]=kn+nn*kw; inn=np.array([end-nn*hw,kn-nn*kw,[.010,cr-.02],[0,cr]]); mir=lambda q: (np.asarray(q)*[-1,1])[::-1]
    sc=[('waist',[[-w,wy],[0,wy+.0],[w,wy]]),('outL',out),('hemL',[end+nn*hw,end-nn*hw]),('inL',inn),('inR',mir(inn)),('hemR',mir([end+nn*hw,end-nn*hw])),('outR',mir(out))]; F=panel(sc,h,rng); K=panel(sc,h,rng); bd=np.concatenate([line(p,.008) for n,p in sc if n not in ('waist','hemL','hemR')]); zc=P['hips'][2]
    def place(V,sg): d=cKDTree(bd).query(V)[0]; z=.135*np.sqrt(1-(1-np.clip(d/.085,0,1))**2); return np.c_[V,zc+.01+sg*z]
    return [(F[0],F[1],F[2],place(F[0],1)),(K[0],K[1][:,::-1],K[2],place(K[0],-1))],[(0,n,1,n,False) for n in ('outL','inL','inR','outR')],dict(wy=wy,cr=cr)
