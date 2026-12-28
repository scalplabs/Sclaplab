# e04: 여수 석유화학 공장. 불이 구역별로 꺼진다.  e05: 공장 앞 빈 통근버스 정류장.  단위 = 1m
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
shot,W_,SP,DIR,ONE=args(); sc=reset(17); R=random; N=126
STL=wear(mat('stl',(.34,.35,.37),.42,Metallic=.6),.4,.14); RST=wear(mat('rst',(.26,.15,.09),.8),.5,.25); CON=wear(mat('con',(.26,.255,.24),.85),.3,.12); DRK=mat('drk',(.03,.032,.036),.5); PNT=wear(mat('pnt',(.50,.51,.50),.55),.25,.10); ASP=wear(mat('asp',(.035,.036,.04),.5),.25,.2); YEL=mat('yel',(.55,.36,.03),.6); WL=mat('wl',(.55,.55,.52),.6); SEA=mat('sea',(.01,.025,.04),.12)
Z=[glow('z%d'%i,(1,.72,.40),22) for i in range(6)]; RB=glow('rb',(1,.04,.02),30); PL=[]
def lamp(q,x,y,z,k): q.box(x,y,z,.45,.45,.45,Z[k])
q=Bag(); q.box(0,60,-.5,1500,300,1,ASP); q.box(0,0,-3.5,12000,12000,1,SEA); [q.box(R.uniform(-700,700),209.5,-.2,R.uniform(4,9),4,2.2,CON) for _ in range(260)]
def column(x,y,h,r,k,m):   # 증류탑: 원통, 발판 고리, 사다리, 등
    q.cyl(x,y,h/2+1,r,h,m,28); q.cyl(x,y,h+1.5+r*.3,r,1.0+r*.6,m,28,r2=r*.35); q.cyl(x,y,.8,r*1.25,1.6,CON,24); n=int(h/6)
    for i in range(1,n+1):
        z=i*6+.5; q.cyl(x,y,z,r+1.0,.16,DRK,24); a=R.uniform(0,6.28)
        for j in range(10): b=j*.628; q.cyl(x+(r+.95)*math.cos(b),y+(r+.95)*math.sin(b),z+.55,.035,1.1,STL,6)
        for j in range(2): b=a+j*3.14; lamp(q,x+(r+.9)*math.cos(b),y+(r+.9)*math.sin(b),z+1.3,k)
    q.box(x+r+.35,y-.2,h/2,.12,.5,h,STL); q.cyl(x-r-.5,y,h/2,.28,h*.92,STL,12)
def rack(x0,x1,y,k,lv=3):   # 배관 다리
    for x in range(int(x0),int(x1)+1,8): [q.box(x,y+s*3,lv*2.6/2+1,.4,.4,lv*2.6+2,STL) for s in (-1,1)]; [q.box(x,y,2.8+i*2.6,.35,6.6,.35,STL) for i in range(lv)]; lamp(q,x,y-3.3,3.6+(lv-1)*2.6,k)
    for i in range(lv):
        for j in range(6): r=R.uniform(.16,.42); q.cyl((x0+x1)/2,y-2.4+j*.95,3.0+i*2.6+r,r,x1-x0,R.choice((STL,PNT,RST,PNT)),14,'x')
for u in range(6):   # 설비 여섯 구역
    cx=-125+u*50; 
    for i in range(6): column(cx-17+i*6.8,58+R.uniform(-6,14)+(i%2)*13,R.uniform(16,46),R.uniform(1.1,2.5),u,R.choice((STL,PNT,PNT,RST)))
    rack(cx-23,cx+23,44,u); q.box(cx,86,9,30,10,.4,DRK); q.box(cx,86,16,30,10,.4,DRK); [q.box(cx+a*14,86+b*4.6,9,.5,.5,18,STL) for a in (-1,-.33,.33,1) for b in (-1,1)]
    for i in range(5): q.cyl(cx-11+i*5.5,86,11.2,1.5,8,R.choice((PNT,STL)),20,'y'); lamp(q,cx-11+i*5.5,80.8,17.4,u); lamp(q,cx-11+i*5.5,80.8,10.2,u)
for i in range(5):   # 높은 굴뚝
    x=(-104,-46,-8,54,112)[i]; h=(74,92,66,84,70)[i]; q.cyl(x,104,h/2,2.9,h,CON,32,r2=1.9)
    for k in range(3): q.cyl(x,104,h-2-k*7,2.05+.04*k,3.0,RST,32,r2=2.0)
    q.cyl(x,104,h*.6,3.6,.2,DRK,24); [q.box(x+a*2.1,104,h+.4,.5,.5,.5,RB) for a in (-1,1)]
for i in range(9):   # 저장 탱크와 구형 탱크
    x=-150+i*36; q.cyl(x,20,5,9.5,10,PNT,48); q.cyl(x,20,10.4,9.5,.9,PNT,48,r2=1.5); [q.cyl(x,20,z,9.62,.18,STL,48) for z in (3.3,6.6,9.9)]; [q.box(x+9.4*math.cos(a),20+9.4*math.sin(a),5.2,.12,.12,10.4,STL) for a in [j*.785 for j in range(8)]]; lamp(q,x,10.2,10.6,min(5,max(0,int((x+150)/50))))
ob(q.mesh('plant'))
import bmesh
for x,y in ((-70,128),(-40,128),(30,126),(60,128)):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=24,radius=8); d=bpy.data.meshes.new('s'); bm.to_mesh(d); bm.free(); d.materials.append(PNT); d.polygons.foreach_set('use_smooth',[True]*len(d.polygons)); ob(d,(x,y,12))
E4=shot=='e04'; ORD=[3,0,5,2,4,1]
for k in range(6):   # 구역별 불. e04는 여섯 구역 중 넷이 차례로 꺼지고, e05는 이미 둘만 남아 있다
    em=Z[k].node_tree.nodes['Emission'].inputs[1]; l=area((-125+k*50,40,26),(-125+k*50,66,10),40,10,16000,(1,.70,.40)); l.visible_camera=False; l=l.data; off=ORD.index(k)<4
    if E4 and off:
        f0=26+ORD.index(k)*20
        for f,v in ((0,1),(f0,1),(f0+1,.2),(f0+3,.8),(f0+5,.3),(f0+14,0)): em.default_value=22*v; em.keyframe_insert('default_value',frame=f); l.energy=16000*v; l.keyframe_insert('energy',frame=f)
    elif off: em.default_value=0; l.energy=0
# 앞길과 정류장
q=Bag(); q.box(0,-20,.06,700,.22,.05,WL); [q.box(-150+i*8,-16,.012,4,.16,.024,YEL) for i in range(40)]; q.box(0,-24.5,.10,700,8,.2,CON)
for i in range(60): q.box(-150+i*5,-7.5,1.2,.10,.10,2.4,STL)
[q.box(0,-7.5,z,300,.06,.06,STL) for z in (.5,1.4,2.3)]
SX,SY,SZ=4,-22.6,.2; q.box(SX,SY-1.0,SZ+2.55,5.6,2.4,.12,DRK); [q.box(SX+a*2.6,SY-1.9,SZ+1.25,.09,.09,2.5,STL) for a in (-1,1)]; [q.box(SX+a*2.6,SY-.1,SZ+1.25,.09,.09,2.5,STL) for a in (-1,1)]; q.box(SX,SY-1.75,SZ+.46,4.2,.42,.06,RST); [q.box(SX+a*1.7,SY-1.75,SZ+.22,.08,.36,.44,STL) for a in (-1,0,1)]
q.cyl(SX-4.2,SY,SZ+1.5,.045,3.0,STL,14); q.box(SX-4.2,SY-.05,SZ+2.75,.95,.05,.62,WL); SL=glow('sl',(.80,.90,1),5); q.box(SX,SY-1.0,SZ+2.47,3.2,.14,.03,SL)
for x in (-34,-8,22,50): q.cyl(x,-25,4.2,.09,8.4,STL,12); q.box(x,-24.2,8.4,.25,1.7,.14,SL); l=bpy.data.lights.new('s','SPOT'); l.energy=1500; l.color=(.86,.93,1); l.spot_size=2.1; l.spot_blend=.8; l.shadow_soft_size=.2; ob(l,(x,-23.8,8.2))
ob(q.mesh('road')); c=bpy.data.curves.new('t','FONT'); c.body='통근버스'; c.font=bpy.data.fonts.load(os.environ.get('JILJU') or H+'/Jilju.ttf'); c.size=.24; c.align_x='CENTER'; c.align_y='CENTER'; c.materials.append(DRK); ob(c,(SX-4.2,SY-.08,SZ+2.75),(math.pi/2,0,0)); area((SX-4.6,SY-3,3.6),(SX-4.2,SY,2.8),.6,.6,22,(1,.9,.74)); area((SX,SY-1.0,SZ+2.4),(SX,SY-1.2,0),3,.3,45,(.85,.93,1))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background']; en=t.nodes.new('ShaderNodeTexEnvironment'); en.image=bpy.data.images.load(TEX+'kloppenheim_06_puresky.hdr'); tn=t.nodes.new('ShaderNodeMix'); tn.data_type='RGBA'; tn.blend_type='MULTIPLY'; tn.inputs[0].default_value=1; tn.inputs[7].default_value=(.55,.60,.80,1); t.links.new(en.outputs[0],tn.inputs[6]); t.links.new(tn.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.26
area((-160,-60,120),(0,60,10),90,60,120000,(.55,.70,1))
def e04(t): e=ease(t,.2,.4); a=mix(-.72,-.22,e); T=V((mix(-46,0,e),70,mix(44,20,e))); r_=mix(120,190,e); return T+V((r_*math.sin(a),-r_*math.cos(a),mix(46,30,e))),T,mix(32,30,e),T,16
def e05(t): e=ease(t,.2,.35); return V((mix(-3.5,-.5,e),mix(-37,-36,e),mix(1.9,2.1,e))),V((mix(2,3,e),0,mix(6.4,7.2,e))),28,V((SX,SY,1.6)),8
camera(globals()[shot],5); render(shot,W_,SP,DIR,ONE,.2)
