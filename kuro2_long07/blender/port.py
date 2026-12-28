# a08~a09: 부산항. 쌓인 컨테이너의 51.8%가 한 가지 색(반도체)으로 바뀐다.  단위 = 1m
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
shot,W,SP,DIR,ONE=args(); sc=reset(5); F2=shot=='f02'   # port=a08, a09, f02(반도체 뺀 스무 줄), z01(밤)
GREY=[(.20,.205,.21),(.16,.165,.17),(.24,.245,.25),(.18,.185,.19),(.14,.145,.15),(.22,.22,.225)]
CX,CY,CZ=12.2,2.44,2.6
# 컨테이너: 색은 물체마다 다르고, 경계선(TH) 왼쪽은 파랑으로 바뀐다
M=mat('container',(.5,.5,.5),.5); t=M.node_tree; b=t.nodes['Principled BSDF']; oi=t.nodes.new('ShaderNodeObjectInfo'); r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements
pal=[(.30,.045,.03),(.34,.33,.30),(.10,.16,.12),(.36,.17,.05),(.17,.17,.18),(.22,.10,.07)]
pal=GREY if F2 else pal; e[0].color=(*pal[0],1); e[1].position=1/6; e[1].color=(*pal[1],1)
for i in range(2,6): q=e.new(i/6); q.color=(*pal[i],1)
th=t.nodes.new('ShaderNodeValue'); th.name='TH'; lt=t.nodes.new('ShaderNodeMapRange'); sb=t.nodes.new('ShaderNodeMath'); sb.operation='SUBTRACT'; mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[7].default_value=(.60,.27,.02,1) if F2 else (.012,.13,.50,1)
L=t.links; L.new(oi.outputs['Random'],r.inputs[0]); L.new(th.outputs[0],sb.inputs[0]); L.new(oi.outputs['Object Index'],sb.inputs[1]); L.new(sb.outputs[0],lt.inputs[0]); lt.inputs[1].default_value=0; lt.inputs[2].default_value=1; L.new(lt.outputs[0],mx.inputs[0]); L.new(r.outputs[0],mx.inputs[6]); hv=t.nodes.new('ShaderNodeHueSaturation'); wn=t.nodes.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions='1D'; L.new(oi.outputs['Object Index'],wn.inputs['W']); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.45; mr.inputs[4].default_value=1.35; L.new(wn.outputs[0],mr.inputs[0]); L.new(mr.outputs[0],hv.inputs['Value']); L.new(mx.outputs[2],hv.inputs['Color'])
nz=t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.9; nz.inputs['Detail'].default_value=8; gp=t.nodes.new('ShaderNodeNewGeometry'); L.new(gp.outputs['Position'],nz.inputs['Vector']); dm=t.nodes.new('ShaderNodeMapRange'); dm.inputs[1].default_value=.5; dm.inputs[2].default_value=.75; dm.inputs[4].default_value=.55; L.new(nz.outputs[0],dm.inputs[0]); dx=t.nodes.new('ShaderNodeMix'); dx.data_type='RGBA'; dx.inputs[7].default_value=(.06,.045,.035,1); L.new(dm.outputs[0],dx.inputs[0]); L.new(hv.outputs[0],dx.inputs[6]); L.new(dx.outputs[2],b.inputs['Base Color'])
wv=t.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value=1.1; tc=t.nodes.new('ShaderNodeTexCoord'); bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.6; bu.inputs['Distance'].default_value=.09; L.new(tc.outputs['Object'],wv.inputs['Vector']); L.new(wv.outputs[1],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
BAR=mat('bar',(.05,.05,.052),.5,Metallic=.5); q=Bag(); q.box(0,0,0,CX,CY,CZ-.02,M)
for x in (-1,1):
    for y in (-.75,-.35,.35,.75): q.box(x*(CX/2+.03),y,0,.06,.05,CZ-.3,BAR)
    for y in (-1,1): q.box(x*(CX/2-.08),y*(CY/2),0,.18,.05,CZ-.02,BAR)
BX=q.mesh('container')
ASP=mat('asphalt',(.05,.05,.055),.6); t=ASP.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeNewGeometry'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.14,)*3; t.links.new(g.outputs['Position'],mp.inputs[0])
im=t.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(TEX+'asphalt_02_diff.jpg'); t.links.new(mp.outputs[0],im.inputs[0]); hs=t.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value=.42; hs.inputs['Saturation'].default_value=.5; t.links.new(im.outputs[0],hs.inputs['Color']); t.links.new(hs.outputs[0],b.inputs['Base Color'])
nz=t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.06; nz.inputs['Detail'].default_value=6; t.links.new(g.outputs['Position'],nz.inputs['Vector']); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.42; mr.inputs[2].default_value=.60; mr.inputs[3].default_value=.52; mr.inputs[4].default_value=.05; t.links.new(nz.outputs[0],mr.inputs[0]); t.links.new(mr.outputs[0],b.inputs['Roughness'])
SEA=mat('sea',(.012,.035,.05),.08); t=SEA.node_tree; n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.12; n.inputs['Detail'].default_value=5; g=t.nodes.new('ShaderNodeNewGeometry'); u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.5; u.inputs['Distance'].default_value=.8; t.links.new(g.outputs['Position'],n.inputs['Vector']); t.links.new(n.outputs[0],u.inputs['Height']); t.links.new(u.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
CR=mat('crane',(.55,.10,.02),.45); WHT=mat('white',(.6,.6,.58),.5); HUL=mat('hull',(.02,.035,.07),.4); RD=mat('red',(.30,.03,.02),.5); LN=mat('line',(.55,.45,.08),.7); LMP=glow('lamp',(1,.72,.40),60); HEAD=glow('head',(1,.95,.85),60); TAIL=glow('tail',(1,.03,.02),25); WIN=glow('win',(1,.80,.5),6)
xs=[]
def con(x,y,z): xs.append(ob(BX,(x,y,z)))
# 야드: 가로 14칸 x 세로 8블록 x 6줄, 높이 2~5단
for bx in range(0 if F2 else 14):
    for by in range(8):
        for r_ in range(6):
            for k in range(random.choice([3,4,4,5,5])): con(-105+bx*(CX+3.2)+(bx//7)*12,-10-by*26-r_*(CY+.25),CZ/2+k*CZ)
if F2:   # 스무 줄 = 주요 품목 스무 개. 줄마다 번호를 매겨 열일곱 줄만 색이 든다
    order=list(range(20)); random.Random(3).shuffle(order); GREYL=order[17:]
    for ln in range(20):
        idx=[l for l in order[:17]].index(ln) if ln not in GREYL else 900
        for bx in range(14):
            for k in range(3+(bx*7+ln*3)%3): o=ob(BX,(-105+bx*(CX+1.2)+(bx//7)*9,-14-ln*8.4,CZ/2+k*CZ)); o.pass_index=idx
# 배 두 척 (부두 옆, 바다 위)
def ship(x0,x1,y):
    q=Bag(); Lx=x1-x0; q.box((x0+x1)/2,y,3,Lx,32,14,HUL); q.box((x0+x1)/2,y,-3.4,Lx-.6,31.6,1.6,RD); s=ob(q.mesh('hull')); bev(s,3,3)
    q=Bag(); q.box(x0+18,y,24,12,30,28,WHT); q.box(x0+18,y,39.5,9,34,3,HUL); q.cyl(x0+18,y,46,.6,10,WHT); ob(q.mesh('tower'))
    for i in range(int((Lx-52)/(CX+.6))):
        for j in range(11):
            for k in range(random.choice([5,6,6])): con(x0+40+i*(CX+.6),y-13+j*(CY+.16),10+CZ/2+k*CZ+.05)
ship(-128,-4,42); ship(16,140,42)
xs.sort(key=lambda o:(o.location.x,o.location.y,o.location.z))   # 왼쪽부터 번호를 매기고, 딱 51.8% 번째에서 멈춘다
for i,o in enumerate(xs): o.pass_index=999 if F2 else i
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
    for y in (-30,-108,-186): q=Bag(); q.cyl(x+6.2,y+2.2,15,.25,30,WHT,8); q.box(x+6.2,y+2.2,30.2,5,.8,.5,LMP); ob(q.mesh('pole')); l=bpy.data.lights.new('sp','SPOT'); l.energy=115000; l.color=(1,.70,.40); l.spot_size=2.3; l.spot_blend=.8; l.shadow_soft_size=1.2; ob(l,(x+6.2,y+2.2,29.6))
tq=Bag(); tq.box(0,0,1.0,CX+.6,2.4,.3,HUL); tq.box(CX/2+2.1,0,1.9,2.4,2.4,2.9,WHT); [tq.cyl(xx,yy,.5,.5,.4,HUL,14,'y') for xx in (-5,-3.8,4.6,CX/2+2.3) for yy in (-1,1)]; [tq.box(CX/2+3.33,yy,1.1,.06,.35,.22,HEAD) for yy in (-.85,.85)]; [tq.box(-CX/2-.33,yy,1.0,.06,.3,.18,TAIL) for yy in (-.9,.9)]; TR=tq.mesh('truck')
for i in range(0 if F2 else 8):   # 줄 사이 길을 천천히 달리는 트럭 (시속 약 25km)
    for j in range(random.choice([1,2,2])):
        dr=1 if i%2 else -1; x=random.uniform(-110,110); o=ob(TR,(0,0,0),(0,0,0 if dr>0 else math.pi)); c=ob(BX,(0,0,1.18+CZ/2),parent=o); c.pass_index=99999 if random.random()<.5 else 0; y=-4.6-i*26
        for f,xx in ((0,x),(120,x+dr*35)): o.location=(xx,y,0); o.keyframe_insert('location',frame=f)
        linear(o)
for x in (-98,-52,48,96):
    for z in (15,46): q=Bag(); [q.box(x+d,4.2,z-1.2,1.2,.3,.4,HEAD) for d in (-6,0,6)]; ob(q.mesh('cl'))
    l=bpy.data.lights.new('sp','SPOT'); l.energy=130000; l.color=(.85,.92,1); l.spot_size=1.9; l.spot_blend=.7; l.shadow_soft_size=1; ob(l,(x,8,45))
HILL=wear(mat('hill',(.035,.06,.045),.95),.01,.3)
from mathutils import noise
def ridge(y0,h,seed,nx=260,ny=30,dep=900):   # 겹겹이 선 능선
    vv=[];ff=[]
    for j in range(ny):
        for i in range(nx):
            x=-3600+7200*i/(nx-1); y=y0+dep*j/(ny-1); p=V((x/620+seed,y/620,seed)); k=math.sin(math.pi*j/(ny-1))
            z=h*k*(.45+.75*noise.noise(p)+.30*noise.noise(p*2.7)+.13*noise.noise(p*7)+.05*noise.noise(p*19)); vv.append((x,y,z-6))
    for j in range(ny-1):
        for i in range(nx-1): a=j*nx+i; ff.append((a,a+1,a+1+nx,a+nx))
    d=bpy.data.meshes.new('ridge'); d.from_pydata(vv,[],ff); d.materials.append(HILL); d.polygons.foreach_set('use_smooth',[True]*len(ff)); ob(d)
ridge(2150,230,3.1); ridge(2900,400,8.4)
# 바다 건너 시내: 건물 덩어리 + 불 켜진 창
BL=mat('bld',(.05,.055,.07),.8); W1=glow('w1',(1,.74,.42),5); W2=glow('w2',(.75,.88,1),5); RB=glow('rb',(1,.05,.03),40); q=Bag()
for i in range(230):
    x=random.uniform(-1900,1900); y=random.uniform(1850,2180); hh=random.choice([18,24,30,42,60,60,75])*random.uniform(.8,1.2)*(1.7 if abs(x+500)<220 or abs(x-760)<160 else 1); w_=random.uniform(16,34); q.box(x,y,hh/2,w_,16,hh,BL)
    for fl in range(int(hh/6)):
        for c in range(int(w_/6)):
            if random.random()<.42: q.box(x-w_/2+3+c*6,y-8.3,4+fl*6,3.2,.5,2.6,W1 if random.random()<.7 else W2)
    if hh>90: q.box(x,y,hh+2,2.5,2.5,2.5,RB)
ob(q.mesh('city')); q=Bag(); q.box(0,2100,-1.5,4600,600,4,BL); ob(q.mesh('shore'))
# 해질녘 빛
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background']; en=t.nodes.new('ShaderNodeTexEnvironment'); en.image=bpy.data.images.load(TEX+'kloppenheim_06_puresky.hdr'); g=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.radians(52)); t.links.new(g.outputs['Generated'],mp.inputs[0]); t.links.new(mp.outputs[0],en.inputs[0])
tn=t.nodes.new('ShaderNodeMix'); tn.data_type='RGBA'; tn.blend_type='MULTIPLY'; tn.inputs[0].default_value=1; tn.inputs[7].default_value=(.62,.70,1,1); t.links.new(en.outputs[0],tn.inputs[6]); t.links.new(tn.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.34
if os.environ.get('FOG'):
    m=bpy.data.materials.new('fog'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); v=t.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value=.0011; v.inputs['Anisotropy'].default_value=.45; o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(v.outputs[0],o.inputs['Volume']); q=Bag(); q.box(0,-60,60,900,640,122,m); ob(q.mesh('fog'))
# 색이 번지는 움직임: 1.0초에 시작해 3.2초에 51.8%에서 멈춤
v=th.outputs[0]
if shot=='port':
    for f in range(0,121): k=sm(min(1,max(0,(f/24-1)/2.2))); v.default_value=mix(-2,cut,k); v.keyframe_insert('default_value',frame=f)
elif F2:
    for f in range(0,144): k=min(1,max(0,(f-24)/72)); v.default_value=mix(-1.2,17.6,k); v.keyframe_insert('default_value',frame=f)
else: v.default_value=cut
if shot=='z01':   # 밤: 하늘을 더 누르고 불빛을 남긴다
    tn.inputs[7].default_value=(.30,.42,.85,1); bg.inputs[1].default_value=.16
# 크레인 샷: 낮게 시작해 떠오르며 야드 전체가 보인다
fn=lambda t:(lambda e:(V((mix(30,8,e),mix(-232,-285,e),mix(17,66,e))),V((mix(8,0,e),mix(-100,-20,e),mix(12,4,e))),mix(28,24,e),V((0,-100,8)),16))(ease(t,.2,.45))
FN={'port':fn,'a09':lambda t:(lambda e:(V((mix(-96,-30,e),mix(-150,-146,e),mix(168,150,e))),V((mix(-84,-16,e),mix(-96,-92,e),4)),mix(30,30,e),V((-50,-95,8)),16))(ease(t,.2,.35)),
'f02':lambda t:(lambda e:(V((mix(-64,14,e),mix(-226,-262,e),mix(26,118,e))),V((mix(-20,0,e),mix(-120,-86,e),mix(6,2,e))),mix(30,29,e),V((0,-100,8)),16))(ease(t,.2,.45)),
'z01':lambda t:(lambda e:(V((mix(-60,-150,e),mix(-120,-300,e),mix(34,92,e))),V((mix(-30,0,e),mix(20,0,e),mix(22,10,e))),mix(32,27,e),V((0,0,10)),16))(ease(t,.2,.42))}
camera(FN[shot],5); render(shot,W,SP,DIR,ONE,.3 if shot=='z01' else 0)
