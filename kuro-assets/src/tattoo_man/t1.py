from tmesh import *; import quick as Q
s=skin(); print([len(l) for l in edges_open(s.F)]); c=Q.start(430,640); 
for k,(n,t) in enumerate((('idle',0),('walk_real',.3),('run_real',.2),('arms_crossed',1.5),('wave',1.),('pick_up',1.2))):
    cl=Clip(s.rig,s.G,n); X=lbs(s.P,s.W,cl.pose(min(t,cl.T))); X[:,0]+=k*9; Q.mesh(n,X,s.F); Q.mesh('e'+n,lbs(s.g,s.Wg,cl.pose(min(t,cl.T)))+[k*9,0,0],GM.QF[(GM.G['eye_exteriors']>.5)[GM.QF].all(1)],(.05,.04,.03),.1)
v=[]
for l in [o for o in Q.bpy.data.objects if o.type=='LIGHT']:
    for k in range(1,6): m=l.copy(); Q.bpy.context.scene.collection.objects.link(m); m.location.x+=9*k
for k in range(6): v+=[((k*9,-4,1.5),(k*9,0,1.3),85)]
v+=[((-2.4,-2.9,1.5),(0,0,1.3),85),((4,0,1.5),(0,0,1.3),85),((0,4,1.5),(0,0,1.3),85),((0,-2,1.65),(0,0,1.6),100),((-1.5,-1.5,1.65),(0,0,1.6),100),((.3,1.9,1.9),(0,0,1.5),90)]
Q.shots(c,v,'/home/user/work/t/b3.jpg',6)
