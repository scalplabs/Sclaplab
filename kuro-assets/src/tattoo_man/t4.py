from tmesh import *; import quick as Q
s=skin(); print('nip',s.nip,'nav',s.nav); I=Clip(s.rig,s.G,'idle').pose(0.); X=lbs(s.P,s.W,I); c=Q.start(560,640,12); Q.mesh('b',X,s.F,sub=1); Q.shots(c,[((0,-3,1.5),(0,0,1.27),95),((-1.9,-2.3,1.5),(0,0,1.27),95),((3,-.2,1.5),(0,0,1.27),95),((0,3,1.5),(0,0,1.27),95)],'/home/user/work/t/sc.jpg')
