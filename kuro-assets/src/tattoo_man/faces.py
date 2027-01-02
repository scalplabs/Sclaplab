"""contact sheet of invented faces; python faces.py seed"""
from tbody import *; import quick as Q, gnm as GM, face as FC
md=FC.model(0.); r=np.random.default_rng(int(sys.argv[1])); I=GM.sample(0.,(0,1,0,0),r,10,.9); out=[]
W0=dict(jaw=-.25,jawlow=-.5,cheek=-.45,eye=1.0,eyew=.7,iod=.1,nosew=-.7,nosep=.6,nosel=-.1,lip=.5,mouthw=.1,phil=-.5,height=.1,chin=.1,browh=.3)
c=Q.start(300,380,10); F=GM.QF[(GM.G['skin_exterior']>.5)[GM.QF].all(1)]; Fe=GM.QF[(GM.G['eye_exteriors']>.5)[GM.QF].all(1)]; vs=[]
for k,i in enumerate(I):
    j=FC.move(md,i,W0); V=GM.shape(j); V=V-FC.lm(V)[36:48].mean(0); o=np.array([k*1.0,1.5,0]); Q.mesh(f'f{k}',V+o,F,sub=1); Q.mesh(f'e{k}',V+o,Fe,(.05,.04,.03),.1); out.append(j)
    for a in (0,35): a=np.radians(a); vs.append(((k+1.15*np.sin(a),-1.15*np.cos(a),1.5-.02),(k,.03,1.5-.03),85))
for o in list(Q.bpy.data.objects):
    if o.type=='LIGHT': Q.bpy.data.objects.remove(o)
for k in range(10):
    for loc,e in (((-.9,-1.2,2.3),14),((1.1,-.6,1.5),3)):
        l=Q.bpy.data.objects.new('a',Q.bpy.data.lights.new('a','AREA')); Q.bpy.context.scene.collection.objects.link(l); l.data.size=.6; l.data.energy=e; l.location=(loc[0]+k,loc[1],loc[2]); l.rotation_euler=(Q.Vector((k,0,1.5))-l.location).to_track_quat('-Z','Y').to_euler()
Q.bpy.context.scene.view_settings.exposure=-.2
Q.shots(c,vs,f'/home/user/work/t/faces{sys.argv[1]}.jpg',10); np.save(f'/home/user/work/t/faces{sys.argv[1]}.npy',np.array(out))
