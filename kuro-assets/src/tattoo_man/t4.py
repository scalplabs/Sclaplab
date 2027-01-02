from tmesh import *; import quick as Q,bpy
s=skin(); I=Clip(s.rig,s.G,'idle').pose(0.); print('notch',s.clav[0][0],'end',s.clav[0][-1],'nip',s.nip,'neck',s.rig.P['neck']); X=lbs(s.P,s.W,I); c=Q.start(600,700,14); Q.mesh('b',X,s.F,(.42,.25,.17),.5,sub=1)
L=[o for o in bpy.data.objects if o.type=='LIGHT']; L[0].location=(-1.6,-1.6,3.4); Q.shots(c,[((0,-3,1.4),(0,0,1.25),110),((-2.2,-2.2,1.4),(0,0,1.25),110),((0,3,1.4),(0,0,1.25),110),((-3,0,1.4),(0,0,1.25),110)],'/home/user/work/t/sc.jpg',2)
