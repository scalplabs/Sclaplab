from tbody import *; from PIL import Image,ImageDraw
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
V,fl,rig,G,W,b=make(); F,U=C.quads(b['sizes'],b['fv'],b['fuv']); k=b['keep'][F].all(1); F,U=F[k],U[k]; P=b['P']; uv=b['uv']; print(uv.min(0),uv.max(0))
a=U.ravel(); c=np.roll(U,1,1).ravel(); n,l=cc(coo_matrix((np.ones(len(a)),(a,c)),(len(uv),)*2),directed=False); fl_=l[U[:,0]]
for q in np.unique(fl_):
    i=fl_==q; p=P[F[i]].reshape(-1,3); u=uv[U[i]]; A3=np.linalg.norm(np.cross(P[F[i][:,1]]-P[F[i][:,0]],P[F[i][:,2]]-P[F[i][:,0]]),axis=1).sum(); d1=u[:,1]-u[:,0]; d2=u[:,2]-u[:,0]; A2=np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]).sum(); print(q,i.sum(),np.round(p.min(0),2),np.round(p.max(0),2),'uv',np.round(u.reshape(-1,2).min(0),2),np.round(u.reshape(-1,2).max(0),2),'scale',round((A2/A3)**.5,3))
