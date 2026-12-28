# 다섯 층 아파트 단면.  d02(다섯 칸이 드러남), d03(맨 위에서 맨 아래로 내려와 식탁 위 봉투까지: d03~d04)  단위 = 1m
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
shot,W_,SP,DIR,ONE=args(); sc=reset(5); R=random
with bpy.data.libraries.load(TEX+'props.blend') as (a,b): b.objects=a.objects
PR={o.name:o for o in b.objects}
def put(n,x,y,z,deg=0,s=1,par=None): o=ob(PR[n].data,(x,y,z),(0,0,math.radians(deg))); o.scale=(s,)*3; return o
FONT=bpy.data.fonts.load(os.environ.get('JILJU') or H+'/Jilju.ttf')
def text(s,size,loc,m,rot=(math.pi/2,0,0),ex=.0006,par=None): c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=FONT; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ex; c.materials.append(m); return ob(c,loc,rot,par)
def photo(name,img,scale,val=1,sat=1,rough=.5):
    m=mat(name,(.5,.5,.5),rough); t=m.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; t.links.new(g.outputs['Object'],mp.inputs[0]); im=t.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(TEX+img); im.projection='BOX'; im.projection_blend=.2; t.links.new(mp.outputs[0],im.inputs[0]); h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=val; h.inputs['Saturation'].default_value=sat; t.links.new(im.outputs[0],h.inputs['Color']); t.links.new(h.outputs[0],b.inputs['Base Color']); return m
CON=photo('con','concrete_floor_02_diff.jpg',.35,.85,.6,.85); ASP=photo('asp','asphalt_02_diff.jpg',.35,.5,.5,.45); WF=photo('wf','wood_table_001_diff.jpg',.5,1.5,.8,.3); WF2=photo('wf2','wood_table_001_diff.jpg',.5,2.2,.5,.45)
WP=[wear(mat('wall%d'%i,c,.85),.9,a_,bump=0) for i,(c,a_) in enumerate([((.25,.24,.21),.30),((.42,.40,.34),.08),((.44,.42,.37),.05),((.34,.38,.36),.03),((.34,.10,.09),.03)])]
WHT=mat('trim',(.70,.68,.63),.5); BRICK=wear(mat('brick',(.23,.12,.09),.9),1.5,.2); DRK=mat('dark',(.03,.03,.034),.5); GLS=mat('glass',(.02,.03,.05),.08); GOLD=mat('gold',(.80,.52,.16),.25,Metallic=1); LINO=wear(mat('lino',(.26,.23,.17),.55),1.3,.18); SCR=glow('scr',(.20,.38,.85),1.1); PAPER=mat('paper',(.80,.76,.66),.8); RED=mat('red',(.55,.015,.01),.7); INK=mat('ink',(.05,.045,.04),.7); BED=wear(mat('bed',(.30,.33,.38),.95),4,.12,bump=.6); BULB=[glow('b%d'%i,(1,.80,.55),s) for i,s in enumerate((9,18,20,22,24))]
FW,FD,FH=11.0,5.2,3.0; PX=1.9
q=Bag()
for f in range(6): q.box(0,FD/2,f*FH-.12,FW+.6,FD+.5,.24,CON)      # 바닥판
for s in (-1,1): q.box(s*(FW/2+.18),FD/2,2.5*FH,.36,FD+.5,5*FH-.25,BRICK)
q.box(0,FD+.12,2.5*FH,FW+.7,.24,5*FH+.4,BRICK); q.box(0,FD/2,5*FH+.35,FW+.8,FD+.7,.45,CON); q.cyl(-3.2,2.8,5*FH+1.6,1.0,1.9,WHT,32); q.box(2.8,3,5*FH+1.5,2.6,2.2,1.9,BRICK)
ob(q.mesh('shell'))
FLOOR=[LINO,WF2,WF2,WF,WF]
for f in range(5):
    z=f*FH; q=Bag(); q.box(0,FD/2,z+.015,FW-.02,FD-.02,.03,FLOOR[f]); q.box(0,FD-.03,z+1.5,FW-.02,.04,2.72,WP[f])
    for s in (-1,1): q.box(s*(FW/2-.03),FD/2,z+1.5,.04,FD-.08,2.72,WP[f])
    q.box(PX,FD-1.35,z+1.5,.12,2.6,2.72,WP[f]); q.box(PX,1.35,z+2.6,.12,2.4,.52,WP[f])   # 방 사이 벽 (앞쪽은 뚫린 문)
    q.box(0,FD/2,z+2.862,FW-.02,FD-.06,.02,WHT); q.box(0,FD-.07,z+.10,FW-.1,.03,.13,WHT)
    for wx,ww in ((-2.6,2.2),(3.8,1.5)): q.box(wx,FD-.07,z+1.7,ww+.16,.05,1.36,WHT); q.box(wx,FD-.11,z+1.7,ww,.04,1.2,GLS); q.box(wx,FD-.14,z+1.7,.05,.04,1.2,WHT)
    ob(q.mesh('fl%d'%f))
def lamp(x,y,z,e,c=(1,.76,.48),r=.1): l=bpy.data.lights.new('l','POINT'); l.energy=e; l.color=c; l.shadow_soft_size=r; return ob(l,(x,y,z))
def tv(x,z,w): q=Bag(); q.box(x,FD-.24,z,w,.05,w*.57,DRK); q.box(x,FD-.272,z,w-.05,.012,w*.57-.05,SCR); ob(q.mesh('tv')); l=area((x,FD-.4,z),(x,0,z-.4),w,.5,14,(.45,.62,1))
F=lambda f:f*FH+.031
# 5층: 가장 넉넉한 집
z=F(4); put('Chandelier_01',-2.4,2.3,z+1.98); put('sofa_03',-2.6,3.6,z); put('ArmChair_01',-4.6,2.4,z,62); put('ArmChair_01',-.5,2.3,z,-62); put('CoffeeTable_01',-2.5,2.2,z); put('tea_set_01',-2.5,2.2,z+.52); put('fancy_picture_frame_02',-.4,FD-.1,z+1.35,0,1.25); put('fancy_picture_frame_01',-4.7,FD-.09,z+1.5,0,1.3); put('potted_plant_01',.9,4.4,z); put('potted_plant_01',-5.0,4.6,z,80); put('GothicBed_01',4.0,3.6,z); put('side_table_01',2.6,4.6,z); put('Sofa_01',4.0,1.3,z,0,.85); put('modern_ceiling_lamp_01',3.9,2.4,z+1.85)
# 4층
z=F(3); put('sofa_02',-3.0,3.0,z,180); put('modern_coffee_table_01',-3.0,3.9,z,90); put('modern_wooden_cabinet',-2.6,4.75,z); 
tv(-2.6,z+1.25,1.5); put('mid_century_lounge_chair',-.4,3.2,z,-30); put('potted_plant_02',.9,4.5,z); put('modern_ceiling_lamp_01',-2.4,2.4,z+1.85); put('round_wooden_table_01',3.8,2.7,z,0,.85); [put('dining_chair_02',3.8+dx,2.7+dy,z,r_) for dx,dy,r_ in ((-.95,0,90),(.95,0,-90),(0,.95,0))]; put('hanging_picture_frame_01',2.6,FD-.1,z+1.2); put('modern_ceiling_lamp_01',3.8,2.7,z+1.85)
# 3층
z=F(2); put('Ottoman_01',-3.5,2.6,z); put('modern_arm_chair_01',-1.6,2.8,z,-20); put('modern_wooden_cabinet',-2.7,4.75,z,0,.9); tv(-2.7,z+1.1,1.1); put('drawer_cabinet',.8,4.7,z); put('dining_table',3.7,2.4,z,0,.8); [put('painted_wooden_chair_02',3.7+dx,2.4+dy,z,r_,.8) for dx,dy,r_ in ((-.6,1.0,0),(.6,1.0,0))]; put('electric_stove',5.0,4.6,z); put('modern_ceiling_lamp_01',-2.4,2.4,z+1.85); put('modern_ceiling_lamp_01',3.7,2.4,z+1.85)
# 2층
z=F(1); put('side_table_01',-2.7,4.6,z); put('television_02',-2.7,4.6,z+.55); put('modern_coffee_table_02',-2.8,2.6,z,0,.8); put('Shelf_01',.7,4.85,z); put('cardboard_box_01',-.5,4.6,z,12); put('wooden_table_02',3.7,2.6,z); put('plastic_monobloc_chair_01',2.75,2.6,z,90); put('plastic_monobloc_chair_01',4.65,2.6,z,-90); put('electric_stove',5.0,4.6,z); put('wall_clock',2.7,FD-.1,z+2.0)
for x in (-2.6,3.7): q=Bag(); q.box(x,2.5,z+2.76,.9,.16,.08,BULB[1]); ob(q.mesh('tube'))
# 1층: 거의 빈 집. 이불 한 채, 상자, 작은 상 하나
z=F(0); q=Bag(); q.box(-3.7,3.6,z+.09,1.35,2.0,.18,BED); q.box(-3.7,4.42,z+.24,.55,.36,.13,PAPER); bev(ob(q.mesh('bed')),.06,3); put('cardboard_box_01',-5.0,4.6,z,8); put('cardboard_box_01',-4.95,4.55,z+.345,-14); put('television_02',-1.6,4.7,z,10); put('electric_stove',5.05,4.6,z,0,.95); put('wall_clock',.6,FD-.1,z+2.0); put('plastic_monobloc_chair_01',3.8,3.55,z,0)
TX,TY=3.8,2.65; put('wooden_table_02',TX,TY,z); TZ=z+.80
q=Bag(); q.cyl(TX,TY,z+2.45,.006,.82,DRK,8); q.cyl(TX,TY,z+2.02,.03,.07,DRK,16); ob(q.mesh('cord')); q=Bag(); q.cyl(TX,TY,z+1.93,.045,.11,BULB[0],20); ob(q.mesh('bulb')); L1=lamp(TX,TY,z+1.86,62,(1,.66,.34),.05); L1b=lamp(-2.6,2.3,z+2.4,26,(1,.70,.42),.2); q=Bag(); q.box(-2.6,2.3,z+2.78,.32,.32,.06,BULB[0]); ob(q.mesh('cl'))
def env(x,y,h,deg,a,b,c): e=ob(None,(x,y,h),(0,0,math.radians(deg))); q=Bag(); q.box(0,0,0,.235,.12,.004,PAPER); q.box(0,.050,.0026,.215,.005,.0012,RED); bev(ob(q.mesh('env'),parent=e),.0008,2); a and text(a,.017,(0,.026,.0032),INK,(0,0,0),.0002,e); text(b,c,(0,-.016,.0032),RED if a else INK,(0,0,0),.0002,e)
for i,(dx,dy,dg) in enumerate(((.33,.10,-16),(.36,.05,8),(.30,-.02,-4))): env(TX+dx,TY+dy,TZ+.004+i*.0055,dg,'','고지서',.022)
env(TX-.10,TY-.10,TZ+.004,5,'이번 달 쓸 수 있는 돈','106만 5천 원',.036); q=Bag(); q.cyl(TX-.36,TY+.12,TZ+.048,.036,.095,WHT,28); q.cyl(TX-.36,TY+.12,TZ+.0962,.0315,.0012,mat('tea',(.10,.035,.008),.08),28); bev(ob(q.mesh('cup')),.0025,2)
for f,e in ((1,70),(2,105),(3,130),(4,190)):
    c=(1,.82,.60) if f<4 else (1,.76,.48); z=F(f); lamp(-2.5,2.3,z+(1.75 if f>1 else 2.6),e,c,.16); lamp(3.8,2.4,z+(1.75 if f>1 else 2.6),e*.8,c,.16); area((0,-.3,z+2.5),(0,3,z+.6),9,.3,e*.35,c)
# 둘레: 밤거리와 이웃 건물
q=Bag(); q.box(0,-30,-.30,240,150,.1,ASP); q.box(0,-1.6,-.17,60,3,.22,CON); ob(q.mesh('gr')); Wn=[glow('n%d'%i,c,s) for i,(c,s) in enumerate((((1,.70,.38),2.2),((.75,.87,1),1.6),((1,.80,.55),3.2)))]; BL=wear(mat('bl',(.06,.065,.08),.9),.3,.2); q=Bag()
for i in range(26):
    x=-78+i*6.4+R.uniform(-1,1); y=R.uniform(30,62); h=R.uniform(7,19)
    q.box(x,y,h/2-.3,6,8,h,BL)
    for r_ in range(int(h/3)):
        for c in range(4):
            if R.random()<.28: q.box(x-2.1+c*1.4,y-4.03,1.3+r_*3,.85,.05,1.2,R.choice(Wn))
ob(q.mesh('town'))
for x in (-9,10): q=Bag(); q.cyl(x,-3.4,2.7,.06,5.6,DRK,12); q.box(x,-3.1,5.5,.2,.7,.1,BULB[2]); ob(q.mesh('st')); l=lamp(x,-3.1,5.3,230,(1,.68,.38),.15)
area((-16,-20,22),(0,0,7),16,16,1500,(.50,.66,1)); world((.018,.032,.075),1)
def dim(ls,ms,f0,f1,k):   # 맨 아래 층만 천천히 어두워진다
    for f in range(f0,f1+1):
        v=mix(1,k,sm((f-f0)/(f1-f0)))
        for l,e in ls: l.data.energy=e*v; l.data.keyframe_insert('energy',frame=f)
        n=ms.node_tree.nodes['Emission'].inputs[1]; n.default_value=9*mix(1,.4,1-(v-k)/(1-k)); n.keyframe_insert('default_value',frame=f)
def d02(t): e=ease(t,.2,.45); T=V((mix(-1.5,0,e),2.5,mix(10.6,8.0,e))); return V((mix(-3.4,-6.5,e),mix(-6.5,-31,e),mix(11.2,9.6,e))),T,mix(30,36,e),V((T.x,1.5,T.z)),8
def d03(t):
    a=ease(min(1,t/.62),.15,.25); b=ease(min(1,max(0,(t-.58)/.42)),.3,.45); p=V((-.4,-8.6,mix(13.9,1.75,a))); T=V((-.1,2.5,mix(13.4,1.45,a))); p=p.lerp(V((TX-.42,TY-.98,TZ+.80)),b); T=T.lerp(V((TX-.05,TY-.05,TZ)),b); return p,T,mix(26,40,b),T,mix(8,2.8,b)
if shot=='d03': dim([(L1b,26)],BULB[0],84,120,.12)
camera(globals()[shot],{'d02':5,'d03':8}[shot]); render(shot,W_,SP,DIR,ONE,.15)
