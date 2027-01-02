"""close-ups of the mouth and the eyes for given expression weights: mouthview.py out.jpg 'jaw=.6,wide=.4|blink=1' [dbg]"""
import sys,os; from tmesh import *; import look as LK, quick as Q, bpy, gnm as GM, hairs as HS
from tbuild import expr2
import facefix as FX
def main(out,sets,dbg=False):
    s=skin(); g0=FX.teeth(s.g); G=GM.G; F=GM.QF; sk=G['skin']>.5; ext=G['skin_exterior']>.5; c=Q.start(420,420,24); pre=os.environ['P3_OUT']+'t'; views=[]
    for i,x in enumerate(sets.split('|')):
        w=dict((a.split('=')[0],float(a.split('=')[1])) for a in x.split(',') if a); g=g0.copy()
        for k,v in w.items(): g=g+v*FX.morph(k,g0)*(1-s.neckt)[:,None]
        off=np.array([i*.5,0,0.]); g=g+off; n0=len(bpy.data.objects); k=ext[F].all(1); LK.obj('sk',g,F[k],GM.QUV[k],LK.skinmat(pre),2)
        kin=sk[F].all(1)&(~ext)[F].any(1); e_=kin&(G['eye_sockets']>.5)[F].any(1); m,nt,b=LK.nodes('inner'); b.inputs['Base Color'].default_value=(0,1,0,1) if dbg else FX.INNER; LK.obj('rim',g,F[e_],GM.QUV[e_],LK.skinmat(pre),1); LK.obj('inner',g,F[kin&~e_],GM.QUV[kin&~e_],m,1); LK.eyes(g,pre); LK.mouth(g)
        for m_,c_,e_s in (('teeth',(.72,.66,.56,1),.085 if not dbg else .6),('inner',FX.INNER,.20)):
            for mm in bpy.data.materials:
                if mm.name.startswith(m_): b_=mm.node_tree.nodes['Principled BSDF']; b_.inputs['Emission Color'].default_value=c_; b_.inputs['Emission Strength'].default_value=e_s
        P=HS.lashes(g0,np.random.default_rng(3),False); 
        wm=g[(G['upper_lip']>.5)].mean(0); zm=LK.Z(wm[None])[0]; ey=LK.Z(g[(G['eye_exteriors']>.5)].mean(0)[None])[0]
        if 'blink' in w: views+=[((ey[0]+.15,ey[1]-.6,ey[2]+.02),tuple(ey),190),((ey[0]+.03,ey[1]-.6,ey[2]-.25),(ey[0]+.03,ey[1],ey[2]),300)]
        else: views+=[((zm[0]+.20,zm[1]-.55,zm[2]+.02),tuple(zm),210),((zm[0],zm[1]-.6,zm[2]),tuple(zm),210)]
    Q.shots(c,views,out,4)
if __name__=='__main__': main(sys.argv[1],sys.argv[2],len(sys.argv)>3)
