# a08~a09: 부산항. 쌓인 컨테이너의 51.8%가 한 가지 색(반도체)으로 바뀐다.  단위 = 1m
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
shot,W,SP,DIR,ONE=args(); sc=reset(5)
CX,CY,CZ=12.2,2.44,2.6
# 컨테이너: 색은 물체마다 다르고, 경계선(TH) 왼쪽은 파랑으로 바뀐다
M=mat('container',(.5,.5,.5),.5); t=M.node_tree; b=t.nodes['Principled BSDF']; oi=t.nodes.new('ShaderNodeObjectInfo'); r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements
pal=[(.30,.045,.03),(.34,.33,.30),(.10,.16,.12),(.36,.17,.05),(.17,.17,.18),(.22,.10,.07)]
e[0].color=(*pal[0],1); e[1].position=1/6; e[1].color=(*pal[1],1)
for i in range(2,6): q=e.new(i/6); q.color=(*pal[i],1)
th=t.nodes.new('ShaderNodeValue'); th.name='TH'; lt=t.nodes.new('ShaderNodeMapRange'); sb=t.nodes.new('ShaderNodeMath'); sb.operation='SUBTRACT'; mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[7].default_value=(.012,.13,.50,1)
L=t.links; L.new(oi.outputs['Random'],r.inputs[0]); L.new(th.outputs[0],sb.inputs[0]); L.new(oi.outputs['Object Index'],sb.inputs[1]); L.new(sb.outputs[0],lt.inputs[0]); lt.inputs[1].default_value=0; lt.inputs[2].default_value=1; L.new(lt.outputs[0],mx.inputs[0]); L.new(r.outputs[0],mx.inputs[6]); L.new(mx.outputs[2],b.inputs['Base Color'])
wv=t.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value=1.1; tc=t.nodes.new('ShaderNodeTexCoord'); bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.6; bu.inputs['Distance'].default_value=.04; L.new(tc.outputs['Object'],wv.inputs['Vector']); L.new(wv.outputs[1],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
q=Bag(); q.box(0,0,0,CX,CY,CZ-.02,M); BX=q.mesh('container')
ASP=wear(mat('asphalt',(.075,.078,.085),.8),.03,.25); SEA=mat('sea',(.012,.035,.05),.08); t=SEA.node_tree; n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.12; n.inputs['Detail'].default_value=5; g=t.nodes.new('ShaderNodeNewGeometry'); u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.5; u.inputs['Distance'].default_value=.8; t.links.new(g.outputs['Position'],n.inputs['Vector']); t.links.new(n.outputs[0],u.inputs['Height']); t.links.new(u.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
CR=mat('crane',(.55,.10,.02),.45); WHT=mat('white',(.6,.6,.58),.5); HUL=mat('hull',(.02,.035,.07),.4); RD=mat('red',(.30,.03,.02),.5); LN=mat('line',(.55,.45,.08),.7); LMP=glow('lamp',(1,.86,.65),30)
xs=[]
def con(x,y,z): xs.append(ob(BX,(x,y,z)))
# 야드: 가로 14칸 x 세로 8블록 x 6줄, 높이 2~5단
for bx in range(14):
    for by in range(8):
        for r_ in range(6):
            for k in range(random.choice([3,4,4,5,5])): con(-105+bx*(CX+3.2)+(bx//7)*12,-10-by*26-r_*(CY+.25),CZ/2+k*CZ)
# 배 두 척 (부두 옆, 바다 위)
def ship(x0,x1,y):
    q=Bag(); Lx=x1-x0; q.box((x0+x1)/2,y,3,Lx,32,14,HUL); q.box((x0+x1)/2,y,-3.4,Lx-.6,31.6,1.6,RD); s=ob(q.mesh('hull')); bev(s,3,3)
    q=Bag(); q.box(x0+18,y,24,12,30,28,WHT); q.box(x0+18,y,39.5,9,34,3,HUL); q.cyl(x0+18,y,46,.6,10,WHT); ob(q.mesh('tower'))
    for i in range(int((Lx-52)/(CX+.6))):
        for j in range(11):
            for k in range(random.choice([5,6,6])): con(x0+40+i*(CX+.6),y-13+j*(CY+.16),10+CZ/2+k*CZ+.05)
ship(-128,-4,42); ship(16,140,42)
xs.sort(key=lambda o:(o.location.x,o.location.y,o.location.z))   # 왼쪽부터 번호를 매기고, 딱 51.8% 번째에서 멈춘다
for i,o in enumerate(xs): o.pass_index=i
cut=round(len(xs)*.518); print('컨테이너',len(xs),'파랑 비율',round(cut/len(xs)*100,1))
# 안벽 크레인
def crane(x):
    q=Bag()
    for dx in (-9,9):
        for y in (5,20): q.box(x+dx,y,24,1.6,1.6,48,CR); q.box(x+dx,y,1,3,2.4,2,HUL)
        q.box(x+dx,12.5,30,1.2,15,1.4,CR); q.box(x+dx,20,60,1.2,1.2,26,CR)
    for y in (5,20): q.box(x,y,16,18,1.2,1.6,CR); q.box(x,y,47,18,1.4,2,CR)
    for dx in (-3,3): q.box(x+dx,28,48.6,1.2,72,2.4,CR)
    q.box(x,-2,51.5,8,10,5,WHT); q.box(x,38,46.4,4,5,2,WHT); q.box(x,20,73,19,1.2,1.2,CR)
    for dx in (-.9,.9): q.box(x+dx,38,42,.08,.08,7,HUL)
    q.box(x,38,38.4,CX,CY,.5,LN); ob(q.mesh('crane'))
    for s in (-1,1): ob(tube([(x+s*3,20,73),(x+s*3,40,61.4),(x+s*3,60,49.8)],.18,CR))
for x in (-98,-52,48,96): crane(x)
q=Bag(); q.box(0,-300,-1.5,900,650,3,ASP); ob(q.mesh('quay')); q=Bag(); q.box(0,1500,-4,6000,3000,1,SEA); ob(q.mesh('sea'))
for i in range(8): q=Bag(); q.box(0,-3.4-i*26,.03,260,.25,.02,LN); ob(q.mesh('line'))
for x in range(-120,140,60):
    for y in (-30,-108,-186): q=Bag(); q.cyl(x+6.2,y+2.2,15,.25,30,WHT,8); q.box(x+6.2,y+2.2,30.2,5,.8,.5,LMP); ob(q.mesh('pole'))
HILL=wear(mat('hill',(.035,.06,.045),.95),.01,.3)
for i in range(16): q=Bag(); q.cyl(-1900+i*260+random.uniform(-60,60),2300+random.uniform(-150,250),60,random.uniform(260,420),random.uniform(130,320),HILL,40,'z',random.uniform(30,90)); o=ob(q.mesh('hill')); [setattr(p,'use_smooth',True) for p in o.data.polygons if len(p.vertices)==4]
# 해질녘 빛
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background']; g=t.nodes.new('ShaderNodeTexCoord'); s=t.nodes.new('ShaderNodeSeparateXYZ'); r=t.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.95,.50,.25,1); e[1].position=.45; e[1].color=(.10,.20,.42,1); m=e.new(.12); m.color=(.62,.48,.45,1)
t.links.new(g.outputs['Generated'],s.inputs[0]); t.links.new(s.outputs[2],r.inputs[0]); t.links.new(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.75
l=bpy.data.lights.new('sun','SUN'); l.energy=3.4; l.color=(1,.76,.52); l.angle=.02; ob(l,rot=(math.radians(62),0,math.radians(38)))
# 색이 번지는 움직임: 1.0초에 시작해 3.2초에 51.8%에서 멈춤
v=th.outputs[0]
for f in range(0,121): k=sm(min(1,max(0,(f/24-1)/2.2))); v.default_value=mix(-2,cut,k); v.keyframe_insert('default_value',frame=f)
# 크레인 샷: 낮게 시작해 떠오르며 야드 전체가 보인다
fn=lambda t:(lambda e:(V((mix(30,8,e),mix(-232,-300,e),mix(20,128,e))),V((mix(8,0,e),mix(-100,-62,e),mix(12,0,e))),mix(28,30,e),V((0,-100,8)),16))(ease(t,.2,.45))
camera(fn,5); render('port',W,SP,DIR,ONE,0)
