# a04: 어두운 방의 세계 지도 테이블. 만드는 곳 셋에만 불이 켜지고 그중 둘이 한국.  a05: 태평양을 건너 한국 앞까지 밀린 트럭 줄.  단위 = 1m (지도 1도 = 3cm)
import os,sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
shot,W_,SP,DIR,ONE=args(); sc=reset(8); R=random; K=.03
def P(lon,lat): lon=lon+360 if lon<-30 else lon; return (lon-150)*K,(lat-14)*K*1.18
def photo(name,img,scale,val=1,sat=1,rough=.5):
    m=mat(name,(.5,.5,.5),rough); t=m.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; t.links.new(g.outputs['Object'],mp.inputs[0]); im=t.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(TEX+img); im.projection='BOX'; im.projection_blend=.2; t.links.new(mp.outputs[0],im.inputs[0]); h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=val; h.inputs['Saturation'].default_value=sat; t.links.new(im.outputs[0],h.inputs['Color']); t.links.new(h.outputs[0],b.inputs['Base Color']); return m
WD=photo('wd','wood_table_001_diff.jpg',.5,1.0,.7,.35); CON=photo('con','concrete_floor_02_diff.jpg',.2,.4,.5,.4); FRM=mat('frm',(.04,.04,.045),.4,Metallic=.6); SEA=wear(mat('sea',(.012,.020,.034),.30),3,.12); LAND=[wear(mat('l%d'%i,c,.62,Metallic=.25),6,.12) for i,c in enumerate([(.13,.135,.145),(.105,.11,.12),(.155,.16,.17)])]; KOR=mat('kor',(.62,.10,.05),.35); GLD=mat('gld',(.80,.55,.2),.3,Metallic=1)
D=json.load(open(TEX+'world.json')); HGT={}; k_=[o for o in D if o[0]=='South Korea'][0]; big=max(k_[1],key=lambda p:len(p[0])); D.append(['남한 섬',[p for p in k_[1] if p is not big]]); k_[1]=[big]
for i,(n,L) in enumerate(D):   # 나라마다 얇은 판. 높이가 조금씩 달라 국경이 단차로 보인다
    c=bpy.data.curves.new(n,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; h=.014+.0016*(i*7%6)
    if n=='South Korea': h=.034
    if n=='남한 섬': h=.012
    c.extrude=h/2; c.bevel_depth=.0009; c.bevel_resolution=1
    for poly in L:
        for r in poly:
            s=c.splines.new('POLY'); s.points.add(len(r)-1); s.use_cyclic_u=True
            for p,(x,y) in zip(s.points,r): X,Y=(x-150)*K,(y-14)*K*1.18; p.co=(X,Y,0,1)
    c.materials.append(KOR if n in ('South Korea','남한 섬') else LAND[i*5%3]); ob(c,(0,0,h/2)); HGT[n]=h
W2,H2=11.2,5.6; q=Bag(); q.box(0,.35,-.03,W2,H2,.06,SEA); [q.box(0,.35+s*(H2/2+.09),-.02,W2+.36,.18,.16,WD) for s in (-1,1)]; [q.box(s*(W2/2+.09),.35,-.02,.18,H2,.16,WD) for s in (-1,1)]; q.box(0,.35,-.22,W2-.5,H2-.5,.30,FRM)
q.box(0,.35,-.95,40,40,.1,CON); [q.box(x,.35+y,-.60,.35,.35,.60,WD) for x in (-4.8,0,4.8) for y in (-2.1,2.1)]; ob(q.mesh('table'))
for lat in range(-45,76,15): y=P(0,lat)[1]; g_=Bag(); g_.box(0,y,.0006,W2-.02,.0016,.0010,FRM); ob(g_.mesh('g'))
for lon in range(-30,330,15): x=(lon-150)*K; g_=Bag(); g_.box(x,.35,.0006,.0016,H2-.02,.0010,FRM); ob(g_.mesh('g'))
FW=mat('fw',(.55,.57,.60),.45); CO=[glow('co%d'%i,(1,.86,.62),3.6) for i in range(3)]
def fab(lon,lat,z,k,f0,s=1):   # 작은 반도체 공장. f0 프레임에 불이 켜진다
    x,y=P(lon,lat); e=ob(None,(x,y,z)); e.scale=(s,)*3; q=Bag(); q.box(0,0,.011,.046,.026,.022,FW); q.box(.012,.004,.027,.018,.016,.012,FW); [q.box(0,-.0134,.005+i*.007,.042,.0008,.0028,CO[k]) for i in range(3)]; [q.box(0,.0134,.005+i*.007,.042,.0008,.0028,CO[k]) for i in range(3)]; [q.box(s_*.0234,0,.005+i*.007,.0008,.022,.0028,CO[k]) for s_ in (-1,1) for i in range(3)]; [q.cyl(-.015+i*.008,.006,.032,.0016,.022,FW,12) for i in range(3)]; ob(q.mesh('fab'),parent=e)
    l=bpy.data.lights.new('p','POINT'); l.color=(1,.72,.42); l.shadow_soft_size=.015; o=ob(l,(x-.02*s,y-.035*s,z+.075*s)); em=CO[k].node_tree.nodes['Emission'].inputs[1]
    for f in range(max(0,f0-1),f0+11): v=sm(min(1,max(0,(f-f0)/10))); l.energy=.30*s*v; em.default_value=3.6*v; l.keyframe_insert('energy',frame=f); em.keyframe_insert('default_value',frame=f)
A4=shot=='a04'
fab(-116.2,43.6,HGT['United States of America'],0,14 if A4 else -20,2.2 if A4 else 1.6); fab(127.05,37.2,HGT['South Korea'],1,84 if A4 else -20,.95); fab(128.0,36.0,HGT['South Korea'],2,100 if A4 else -20,.95)
area((0,-1,4.6),(0,.4,0),9,2.2,130 if A4 else 170,(.55,.68,1)); area((-3,4.5,2.4),(-1,.5,0),4,1,130,(.62,.78,1)); world((.03,.045,.08),.9)
if A4:
    def cam(t):   # 미국 위에서 시작해 태평양을 건너 한국에서 멈춘다
        e=ease(t,.2,.45); a=P(-114,41); b=P(127.6,36.6); x=mix(a[0],b[0],e); y=mix(a[1],b[1],e); h=mix(1.35,.52,e)+1.75*math.sin(math.pi*e)**1.3; return V((x+mix(.25,.03,e),y-h*.80,h)),V((x,y+.02,.01)),mix(35,42,e)-9*math.sin(math.pi*e),V((x,y,.03)),mix(2.2,2.6,e)
    DD=6
else:   # 트럭 줄: 한국 앞바다에서 태평양을 건너 미국까지 굽이친다
    ctl=[P(129.25,34.55),P(128.3,32.2),P(130.6,29.0),P(138,28.6),P(146,31),P(153,36.5),P(163,40),P(172,33),P(182,26.5),P(193,31),P(201,39.5),P(212,41),P(222,34),P(233,33.5),P(241,36)]
    pts=[]; C=[ctl[0]]+ctl+[ctl[-1]]
    for i in range(1,len(C)-2):
        for u in range(40): t_=u/40; p0,p1,p2,p3=C[i-1:i+3]; pts.append(tuple(.5*(2*p1[k]+(p2[k]-p0[k])*t_+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t_**2+(3*p1[k]-p0[k]-3*p2[k]+p3[k])*t_**3) for k in (0,1)))
    L=[0]; [L.append(L[-1]+math.dist(pts[i],pts[i-1])) for i in range(1,len(pts))]
    def at(s):
        s=max(0,min(L[-1]-1e-6,s)); import bisect; i=min(len(L)-2,max(0,bisect.bisect(L,s)-1)); u=(s-L[i])/(L[i+1]-L[i]); a,b=pts[i],pts[i+1]; return a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,math.atan2(a[1]-b[1],a[0]-b[0])
    ROAD=mat('road',(.055,.058,.065),.7); LN=mat('ln',(.55,.52,.45),.6); vv=[];ff=[]
    for i in range(0,len(pts)): x,y,a=at(L[i]); vv+=[(x-math.sin(a)*.021*s_,y+math.cos(a)*.021*s_,z) for s_,z in ((1,.0045),(-1,.0045),(1,.0008),(-1,.0008))]
    for i in range(len(pts)-1): a=i*4; b=a+4; ff+=[(a+1,a,b,b+1),(a,a+2,b+2,b),(a+3,a+1,b+1,b+3)]
    m=bpy.data.meshes.new('road'); m.from_pydata(vv,[],ff); m.materials.append(ROAD); ob(m)
    WH=mat('wh',(.72,.72,.70),.4); TR=[mat('t%d'%i,c,.4) for i,c in enumerate([(.55,.56,.58),(.05,.12,.32),(.50,.05,.03),(.60,.40,.07),(.10,.26,.18)])]; TY=mat('ty',(.012,.012,.012),.8); HL=glow('hl',(1,.88,.66),9); TL=glow('tl',(1,.02,.01),7); GW=mat('gw',(.02,.03,.04),.1)
    def truck(k): 
        q=Bag(); q.box(-.006,0,.0145,.036,.0135,.017,TR[k]); q.box(.0195,0,.0115,.0105,.0128,.0130,WH); q.box(.0252,0,.0140,.0006,.0112,.0052,GW); q.box(0,0,.0045,.047,.0110,.0022,TY)
        for x in (-.018,-.012,.018): [q.cyl(x,s*.0058,.0034,.0034,.0026,TY,14,'y') for s in (-1,1)]
        [q.box(.0253,s*.0046,.0072,.0007,.0020,.0014,HL) for s in (-1,1)]; [q.box(-.0243,s*.0052,.0075,.0006,.0018,.0016,TL) for s in (-1,1)]; return q.mesh('tr%d'%k)
    TM=[truck(k) for k in range(5)]; n=int((L[-1]-.03)/.066); print('트럭',n,'대, 줄 길이 %.1f m'%L[-1])
    for i in range(n):   # 앞차부터 차례로 조금씩 움직였다 선다
        o=ob(TM[R.randrange(5)]); s0=.045+i*.066
        for f in range(0,126,2): k=sum(sm(min(1,max(0,(f-f0-i*1.1)/14))) for f0 in (6,62)); x,y,a=at(s0-.030*k+.06*0); o.location=(x,y,.0046); o.rotation_euler=(0,0,a); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
        a_=o.animation_data
    def cam(t):   # 한국 앞 트럭 머리에서 시작해 줄을 따라 뒤로 떠오른다
        e=ease(t,.2,.42); a=P(128.6,33.6); T=V((mix(a[0],a[0]+1.05,e),mix(a[1]+.004,a[1]+.02,e),mix(.012,0,e))); return V((mix(a[0]-.19,a[0]-.66,e),mix(a[1]-.17,a[1]-.50,e),mix(.085,.46,e))),T,mix(35,27,e),V((mix(a[0],a[0]+.25,e),a[1],.012)),mix(3.6,6,e)
    DD=5
camera(cam,DD); render(shot,W_,SP,DIR,ONE,.35)
