# a11: 4인 식탁. 한 사람 자리마다 100달러 지폐 네 다발(4만 달러).  a12: 불이 깜빡 꺼졌다 켜지면 돈은 없고 빈 식탁.  단위 = 1m
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
shot,W_,SP,DIR,ONE=args(); sc=reset(4); R=random
with bpy.data.libraries.load(TEX+'props.blend') as (a,b): b.objects=a.objects
PR={o.name:o.data for o in b.objects}
def put(n,x,y,z=0,deg=0,s=1): o=ob(PR[n],(x,y,z),(0,0,math.radians(deg))); o.scale=(s,)*3; return o
def photo(name,img,scale,val=1,sat=1,rough=.5):
    m=mat(name,(.5,.5,.5),rough); t=m.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; t.links.new(g.outputs['Object'],mp.inputs[0]); im=t.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(TEX+img); im.projection='BOX'; im.projection_blend=.2; t.links.new(mp.outputs[0],im.inputs[0]); h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=val; h.inputs['Saturation'].default_value=sat; t.links.new(im.outputs[0],h.inputs['Color']); t.links.new(h.outputs[0],b.inputs['Base Color']); return m
FLO=photo('flo','wood_table_001_diff.jpg',.45,2.3,.55,.42); WL=wear(mat('wl',(.40,.38,.33),.9),.8,.08); WHT=mat('wht',(.70,.68,.63),.5); GLS=mat('gls',(.012,.02,.04),.06); DRK=mat('drk',(.03,.03,.034),.45); PLT=mat('plt',(.76,.75,.71),.2); STL=mat('stl',(.6,.6,.6),.25,Metallic=1); CUR=wear(mat('cur',(.30,.27,.22),.9),3,.1)
q=Bag(); q.box(0,0,-.05,8,7,.1,FLO); q.box(0,3.0,1.4,8,.1,2.8,WL); q.box(-3.6,0,1.4,.1,5.9,2.8,WL); q.box(3.6,0,1.4,.1,5.9,2.8,WL); q.box(0,2.935,.06,7.1,.03,.12,WHT); q.box(0,0,2.85,8,7,.1,WL)
q.box(-.2,2.93,1.6,2.0,.05,1.36,WHT); q.box(-.2,2.90,1.6,1.86,.04,1.22,GLS); [q.box(-.2+x,2.875,1.6,.045,.03,1.22,WHT) for x in (0,)]
for s in (-1,1):   # 커튼 주름
    for i in range(9): q.cyl(-.2+s*(1.10+i*.052),2.86-.02*(i%2),1.42,.034,2.2,CUR,14)
q.cyl(-.2,2.85,2.54,.012,3.3,STL,12,'x'); ob(q.mesh('room'))
put('modern_wooden_cabinet',2.2,2.62,0,0,.85); put('potted_plant_01',-2.9,2.4); put('hanging_picture_frame_01',2.1,2.93,1.45); put('wall_clock',-2.2,2.93,1.95)
TZ=.75; TWD=photo('twd','wood_table_001_diff.jpg',.8,2.6,.95,.33); q=Bag()   # 널판 다섯 장짜리 나무 식탁
for i in range(5): q.box(0,(i-2)*.2015,TZ-.018,1.90,.2,.036,TWD)
[q.box(0,s*.42,TZ-.085,1.66,.028,.095,TWD) for s in (-1,1)]; [q.box(s*.83,0,TZ-.085,.028,.80,.095,TWD) for s in (-1,1)]; [q.box(a*.86,c*.43,(TZ-.036)/2,.075,.075,TZ-.036,TWD) for a in (-1,1) for c in (-1,1)]; bev(ob(q.mesh('table')),.004,2)
S4=[(-.46,-.38,0),(.46,-.38,0),(-.46,.38,180),(.46,.38,180)]
for x,y,d in S4: put('dining_chair_02',x+R.uniform(-.02,.02),y*1.95,0,180+d+R.uniform(-5,5))
q=Bag()
for x,y,d in S4:   # 접시와 수저
    y0=y*.86; q.cyl(x,y0,TZ+.005,.075,.010,PLT,48,r2=.105); q.cyl(x,y0,TZ+.0112,.098,.0022,PLT,48); q.box(x+.150,y0,TZ+.0022,.010,.19,.0025,STL); q.box(x+.172,y0,TZ+.0022,.006,.19,.0025,STL); q.cyl(x-.15,y+(-.0 if y<0 else 0)+(.05 if y<0 else -.05),TZ+.048,.030,.095,PLT,32,r2=.034)
bev(ob(q.mesh('set')),.0012,2)
BIL=wear(mat('bil',(.42,.52,.38),.8),40,.16); EDG=wear(mat('edg',(.56,.60,.50),.9),220,.35); BND=mat('bnd',(.80,.62,.18),.6); M=[]; n=0
for k,(x,y,d) in enumerate(S4):   # 한 자리 = 1만 달러 다발 네 개
    y0=y*.86
    for i in range(4):
        q=Bag(); q.box(0,0,0,.156,.066,.0105,EDG); q.box(0,0,.0054,.1556,.0656,.0004,BIL); q.box(0,0,0,.030,.0672,.0116,BND); z=TZ+.0125+.0060+i*.0118; o=ob(q.mesh('b'),(x+R.uniform(-.004,.004),y0+R.uniform(-.004,.004),z),(0,0,math.radians(R.uniform(-7,7)))); M.append(o); n+=1
        if shot=='a11':   # 한 자리씩 차례로 내려와 쌓인다
            f0=22+k*18+i*4; z0=o.location.z; r0=o.rotation_euler[2]; o.hide_render=True; o.keyframe_insert('hide_render',frame=0); o.hide_render=False; o.keyframe_insert('hide_render',frame=f0)
            for f in range(f0,f0+10): u=min(1,(f-f0)/8); o.location.z=z0+.34*(1-u*u); o.rotation_euler=(0,.25*(1-u),r0+.5*(1-u)); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
        else: o.hide_render=False; o.keyframe_insert('hide_render',frame=0); o.hide_render=True; o.keyframe_insert('hide_render',frame=35)
assert n==16; print('다발',n,'= 16만 달러')
q=Bag(); BU=glow('bu',(1,.80,.55),10); q.cyl(0,0,2.45,.004,.76,DRK,8); q.cyl(0,0,1.98,.21,.20,DRK,48,r2=.05); q.cyl(0,0,1.884,.19,.010,BU,40); ob(q.mesh('lamp'))
l=bpy.data.lights.new('s','AREA'); l.shape='DISK'; l.size=.36; l.energy=52; l.color=(1,.78,.50); lo=ob(l,(0,0,1.87)); a1=area((-2.4,-2.6,2.5),(0,0,.8),1.4,1.0,34,(1,.86,.68)); a2=area((-.2,2.7,1.7),(0,0,.8),1.8,1.2,16,(.45,.62,1)); world((.05,.06,.09),.5)
if shot=='a12':   # 깜빡. 꺼져 있는 사이에 돈이 사라진다
    em=BU.node_tree.nodes['Emission'].inputs[1]
    for f in range(0,60): v=1 if f<24 else .25 if f<26 else .8 if f<28 else max(0,.5-(f-28)*.25) if f<32 else 0 if f<40 else sm(min(1,(f-40)/12))*.72; l.energy=52*v; em.default_value=10*v; a1.data.energy=34*max(.03,v*(1 if f<40 else .55)); [o.keyframe_insert(p,frame=f) for o,p in ((l,'energy'),(em,'default_value'),(a1.data,'energy'))]
def a11(t): e=ease(t,.15,.42); a=mix(-.85,-.28,e); d=mix(3.0,2.15,e); T_=V((0,.02,TZ-.02)); return T_+V((math.sin(a)*d*.86,-math.cos(a)*d*.86,mix(1.72,.92,e))),T_,mix(33,36,e),T_+V((0,-.2,.03)),5.5
def a12(t): e=ease(t,.2,.4); a=mix(-.28,-.20,e); d=mix(2.15,2.35,e); T_=V((0,.02,TZ-.02)); return T_+V((math.sin(a)*d*.86,-math.cos(a)*d*.86,mix(.92,.96,e))),T_,36,T_+V((0,-.2,.03)),5.5
camera(globals()[shot],{'a11':6,'a12':4.5}[shot]); render(shot,W_,SP,DIR,ONE,.1)
