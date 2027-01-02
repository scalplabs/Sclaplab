"""quick look at the tattoo alone: python tt.py S"""
from tpaint import *; import quick as Q, bpy
S=int(sys.argv[1]); t0=time.time(); s=skin(); c=Canvas(s,S); print('canvas',time.time()-t0)
c.K[c.ok]=.55; D=I2.dragon([[-120,-110],[-60,-130],[10,-105],[30,-50],[-20,-10],[-85,10],[-100,70],[-40,110],[35,95],[60,45],[30,10]],24,(40,-20,-.5),30,300,310,3,1,1,[((95,90),.6,26,1),((-120,-30),3.4,24,-1)],9.,(105,-70,13))
c.lay(D,('B',0,1.28),0,1.3); c.lay(I2.oldman(seed=2),('U','R',.55,15)); c.lay(I2.shishi(44,3),('F',.09,1.36),0,1.); c.lay(I1.peony(45,3),('L','L',.3,0)); print('laid',time.time()-t0)
import pickle
def pic(c,f,S2):
    from skimg import srgb; b=np.array([.54,.33,.23]); K=c.K[...,None]; col=b*(1-K*.93)+np.array([.030,.036,.045])*K*.93; R_=c.R[...,None]; col=col*(1-R_*.8)+np.array([.42,.055,.045])*R_*.8; iy,ix=None,None; im=(srgb(uvr.fillout(col,c.ok))*255).astype('u1'); cv2.imwrite(f,im[...,::-1])
pic(c,OUT+'tt.png',S); print(time.time()-t0)
