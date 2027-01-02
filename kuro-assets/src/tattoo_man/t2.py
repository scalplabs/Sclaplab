from tbody import *; import quick as Q, gnm as GM, face as FC; from PIL import Image,ImageDraw
V,fl,rig,G,W,b=make(); F,U=C.quads(b['sizes'],b['fv'],b['fuv']); k=b['keep'][F].all(1); F,U=F[k],U[k]; P=b['P']
up=(P[:,1]>rig.P['hips'][1]-.12)[F].all(1); im=Image.new('RGB',(1400,1400),'white'); d=ImageDraw.Draw(im); uv=b['uv']; nm=[n.split('.')[0] for n in rig.names]; dom=W.argmax(1); pal={'head':'#999','neck':'#c60','chest':'#06c','spine':'#0a8','hips':'#a0a','upper_arm':'#c00','forearm':'#f80','hand':'#080','shoulder':'#408'}
for f,u in zip(F[up],U[up]): d.polygon([tuple((uv[i]*[1,-1]+[0,1])*1400) for i in u],outline=pal.get(nm[dom[f[0]]],'#0c0'))
im.save('/home/user/work/t/uv.png')
i=np.load('../person3/cand.npy'); print('rig neck',rig.P['neck'],'head',rig.P['head'],'eye',rig.P['eye.L'],'ua',rig.P['upper_arm.L'])
I=Clip(rig,G,'idle').pose(0.); X=lbs(P,W,I); c=Q.start(420,760); Q.mesh('b',X,F,sub=1)
V2=GM.shape(i[16]); L=FC.lm(V2); e=L[36:48].mean(0); V2=V2-e+(lbs(rig.P['eye.L'][None]*[0,1,1],np.eye(len(rig.names))[[rig.names.index('head')]],I)[0]); Q.mesh('g',V2+[.9,0,0],GM.QF[(GM.G['skin_exterior']>.5)[GM.QF].all(1)],(.3,.4,.6)); Q.shots(c,[((0.3,-6,1),(0.3,0,.93),85),((-4.2,-4.2,1),(0.3,0,.93),85),((0,6,1),(0,0,.93),90)],'/home/user/work/t/b2.jpg')
