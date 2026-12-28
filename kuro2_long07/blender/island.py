# 히어로 무대: 돈 저수지 섬.  h08(첫 공개)  단위 = 1m
# 맨 위 = 반도체 공장 + 저수지(돈), 가운데 = 회사와 다섯 층 아파트, 맨 아래 = 김밥집 골목. 섬은 칩 기둥이 받친다.
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import noise
shot,W_,SP,DIR,ONE=args(); sc=reset(11)
FLOW=shot=='f07'   # 수문이 열리는 장면
def key(o,path,pairs,idx=-1):   # (프레임, 값) 사이를 부드럽게 잇는다
    for (f0,a),(f1,b) in zip(pairs,pairs[1:]):
        for f in range(f0,f1+1):
            k=sm((f-f0)/(f1-f0)); v=mix(a,b,k) if idx>=0 else tuple(mix(p,q_,k) for p,q_ in zip(a,b))
            if idx>=0: getattr(o,path)[idx]=v
            else: setattr(o,path,v)
            o.keyframe_insert(path,frame=f,index=idx)
def photo(name,img,scale,val=1,sat=1,rough=.85,bump=.5,dist=.3):   # 사진 질감을 위치 기준으로 입힌다 (늘어남 없음)
    m=mat(name,(.5,.5,.5),rough); t=m.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; t.links.new(g.outputs['Object'],mp.inputs[0])
    im=t.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(TEX+img); im.projection='BOX'; im.projection_blend=.35; t.links.new(mp.outputs[0],im.inputs[0]); h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=val; h.inputs['Saturation'].default_value=sat; t.links.new(im.outputs[0],h.inputs['Color']); t.links.new(h.outputs[0],b.inputs['Base Color'])
    u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=dist; t.links.new(im.outputs[0],u.inputs['Height']); t.links.new(u.outputs[0],b.inputs['Normal']); return m
ROCK=photo('rock','rock_face_03_diff.jpg',.045,.75,.7,.95,.9,.8); CON=photo('concrete','concrete_floor_02_diff.jpg',.10,.75,.6,.8,.3,.05); ASP=photo('asphalt','asphalt_02_diff.jpg',.14,.42,.5,.55,.3,.03)
WALL=[wear(mat('w%d'%i,c,.8),.5,.18) for i,c in enumerate([(.30,.28,.25),(.22,.20,.19),(.36,.33,.28),(.20,.11,.08),(.25,.27,.28)])]
FAB=wear(mat('fab',(.42,.44,.47),.5),.2,.1); FAB2=mat('fab2',(.10,.13,.18),.4); DRK=mat('dark',(.03,.032,.036),.5); STL=mat('steel',(.35,.36,.38),.4,Metallic=.8); GLS=mat('glass',(.015,.02,.028),.08); SHUT=wear(mat('shut',(.20,.21,.215),.5,Metallic=.3),2,.2)
WARM=glow('warm',(1,.70,.38),5); COOL=glow('cool',(.72,.87,1),7); SHOP=glow('shop',(1,.62,.30),2.6); RED=glow('red',(.80,.018,.010),1.5); LET=glow('let',(1,.93,.82),5); HEAD=glow('lamp',(1,.80,.55),45); RB=glow('rb',(1,.04,.02),40); WHITE=mat('white',(.75,.75,.72),.6)
# 돈 = 스스로 은은하게 빛나는 푸른 물
def water(name,em):
    m=mat(name,(.01,.10,.26),.06); t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(.006,.17,.80,1); b.inputs['Emission Strength'].default_value=em
    g=t.nodes.new('ShaderNodeNewGeometry'); n=t.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=.55; n.inputs['Detail'].default_value=4; t.links.new(g.outputs['Position'],n.inputs['Vector']); w=n.inputs['W']; w.default_value=0; w.keyframe_insert('default_value',frame=0); w.default_value=16; w.keyframe_insert('default_value',frame=960); linear(t)
    u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.6; u.inputs['Distance'].default_value=.7; t.links.new(n.outputs[0],u.inputs['Height']); t.links.new(u.outputs[0],b.inputs['Normal']); q=t.nodes.new('ShaderNodeMapRange'); q.inputs[1].default_value=.35; q.inputs[2].default_value=.68; q.inputs[3].default_value=em*.35; q.inputs[4].default_value=em*1.9; t.links.new(n.outputs[0],q.inputs[0]); t.links.new(q.outputs[0],b.inputs['Emission Strength']); return m
MONEY=water('money',1.0); R2=random.Random(3)
def stream(name,speed,em,sx=2.2,sl=.16,white=.55,ax=1):   # 흐르는 물: 결이 흐르는 방향으로 길고, 실제 속도(m/s)로 움직인다
    m=mat(name,(.01,.10,.28),.12); t=m.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); sc_=[sx,sx,sx]; sc_[ax]=sl; mp.inputs['Scale'].default_value=sc_
    L=mp.inputs['Location']; L.default_value=(0,0,0); L.keyframe_insert('default_value',frame=0); v=[0,0,0]; v[ax]=speed*40*sl; L.default_value=v; L.keyframe_insert('default_value',frame=960); linear(t)
    n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Detail'].default_value=6; n.inputs['Distortion'].default_value=.35; t.links.new(g.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],n.inputs['Vector'])
    c=t.nodes.new('ShaderNodeValToRGB'); e=c.color_ramp.elements; e[0].position=.36; e[0].color=(.004,.055,.30,1); e[1].position=.70; e[1].color=(white,.85*white+.15,1,1); k=e.new(.54); k.color=(.012,.20,.80,1)
    t.links.new(n.outputs[0],c.inputs[0]); t.links.new(c.outputs[0],b.inputs['Emission Color']); t.links.new(c.outputs[0],b.inputs['Base Color']); b.inputs['Emission Strength'].default_value=em
    u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.6; u.inputs['Distance'].default_value=.25; t.links.new(n.outputs[0],u.inputs['Height']); t.links.new(u.outputs[0],b.inputs['Normal']); return m
RUN=stream('run',5,.8,1.3,.22,.35); FALL=stream('fall',11,1.0); GUSH=stream('gush',7,1.0,ax=2)
SEA=mat('sea',(.010,.028,.042),.10); t=SEA.node_tree; n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.10; n.inputs['Detail'].default_value=6; g=t.nodes.new('ShaderNodeNewGeometry'); u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.55; u.inputs['Distance'].default_value=.9; t.links.new(g.outputs['Position'],n.inputs['Vector']); t.links.new(n.outputs[0],u.inputs['Height']); t.links.new(u.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
# 바위 단: 둘레를 따라 울퉁불퉁한 벽, 윗면은 평평
def slab(cx,cy,hx,hy,z0,z1,top,seed,amp=5,taper=0,p=5,rings=64,nn=760):
    vv=[];ff=[];mi=[]
    for r in range(rings+1):
        z=mix(z0,z1,r/rings); k=1-taper*(1-r/rings)**1.7
        for j in range(nn):
            a=2*math.pi*j/nn; c,s=math.cos(a),math.sin(a); q=(abs(c)**p+abs(s)**p)**(-1/p); x=q*c*hx*k; y=q*s*hy*k
            f=min(1,(z1-z)/3); d=amp*(noise.noise(V((x*.035+seed,y*.035,z*.05)))*1.3+noise.noise(V((x*.11,y*.11+seed,z*.13)))*.7*f+noise.noise(V((x*.33,y*.33,z*.36+seed)))*.35*f); L=math.hypot(x,y) or 1; vv.append((cx+x+d*x/L,cy+y+d*y/L,z))
    for r in range(rings):
        for j in range(nn): a=r*nn+j; b=r*nn+(j+1)%nn; ff.append((a,b,b+nn,a+nn)); mi.append(0)
    ff+=[tuple(range(rings*nn,rings*nn+nn)),tuple(range(nn-1,-1,-1))]; mi+=[1,0]
    d=bpy.data.meshes.new('slab'); d.from_pydata(vv,[],ff); d.materials.append(ROCK); d.materials.append(top); d.polygons.foreach_set('material_index',mi); d.update(); return ob(d)
A,B,C=4,24,44   # 세 단의 바닥 높이
slab(0,30,86,82,-34,A,ASP,1.3,6,.42); slab(0,49,78,57,A-3,B,CON,5.1,5,.0,6); slab(0,71,70,33,B-3,C,CON,9.7,4,0,7)
# ---- 맨 위: 저수지와 둑 ----
q=Bag(); RX,RY0,RY1,TOP=44,27,58,C+9
q.box(0,RY0,(B+TOP)/2,2*RX+5,5,TOP-B+1,CON)   # 큰 둑: 가운데 단 바닥에서 솟는다
for s in (-1,1): q.box(s*RX,(RY0+RY1)/2,(B+TOP)/2-.03,5,RY1-RY0-4.9,TOP-B+1,CON)
q.box(0,RY1,(B+TOP)/2,2*RX+5,5,TOP-B+1,CON)
for i in range(-4,5):
    if abs(i)>0: q.box(i*10.4,RY0-3.6,B+11,2.0,3.2,22,CON)   # 버팀벽
    if abs(i)>0: q.box(i*10.4,RY0-3.1,B+24,1.6,2.2,4,CON)
for s in (-1,1): q.box(0,RY0+s*2.3,TOP+1.55,2*RX+5,.12,.10,STL)
for i in range(-23,24):
    for s in (-1,1): q.box(i*2,RY0+s*2.3,TOP+1.02,.10,.10,1.0,STL)
[q.box(s*4.5,RY0-3.3,B+8,1.2,1.8,15,CON) for s in (-1,1)]; q.box(0,RY0-3.3,B+15.2,10.4,1.8,1.2,CON)   # 닫힌 수문
bev(ob(q.mesh('dam')),.15,2)
q=Bag(); q.box(0,RY0-3.55,B+7,7.6,.3,13,DRK); [q.box(0,RY0-3.85,B+2.2+i*2.6,7.6,.35,.5,STL) for i in range(5)]; gate=ob(q.mesh('gate')); bev(gate,.06,2)
if FLOW: key(gate,'location',[(0,0),(14,0),(52,9.5),(143,9.5)],2)
q=Bag(); q.box(0,(RY0+RY1)/2,0,2*RX-5.2,RY1-RY0-5.2,1,MONEY); wo=ob(q.mesh('money'),(0,0,TOP-1.6))
if shot=='b04': key(wo,'location',[(0,C+.1),(14,C+.1),(96,TOP-1.6),(143,TOP-1.6)],2)
if FLOW: key(wo,'location',[(0,TOP-1.6),(24,TOP-1.6),(143,TOP-4.2)],2)
# 물길: 수문 -> 가운데 단 수로 -> 비탈 -> 김밥집 옆 연못. 평소엔 말라 있고 실처럼만 흐른다
YE=-13; YP=-16.2; q=Bag(); q.box(0,(23+YE)/2,B+.30,7,23-YE,.7,CON); [q.box(s*3.9,(23+YE)/2,B+.55,.8,23-YE,1.9,CON) for s in (-1,1)]
for s in (-1,1): q.box(s*3.2,-12.2,(A+B)/2,1.1,1.1,B-A,CON)
P0,P1=V((0,YE,B+.3)),V((0,YP,A+1.2)); LEN=(P1-P0).length; ang=math.atan2(P0.z-P1.z,P0.y-P1.y)
for x in (-4.6,4.6): q.box(x,-20.7,A+.5,.7,10.2,1.0,CON)
q.box(0,-25.5,A+.5,9.9,.7,1.0,CON); q.box(0,-15.9,A+.5,9.9,.7,1.0,CON); q.box(0,-20.7,A+.08,8.6,9.2,.16,CON); bev(ob(q.mesh('chan')),.05,2)
def plate(w,l,h,m,name): d=Bag(); d.box(0,-l/2,0,w,l,h,m); return d.mesh(name)   # 위쪽 끝이 기준점: 늘리면 앞으로 흐른다
sl=Bag(); sl.box(0,-LEN/2,-.25,7,LEN,.5,CON); [sl.box(s*3.9,-LEN/2,.2,.8,LEN,1.5,CON) for s in (-1,1)]; ob(sl.mesh('chute'),P0,(ang,0,0))
W=6.9 if FLOW else .5; SPR=stream('spray',3,1.1,1.6,1.2,.75)
w1=ob(plate(W,23.4-YE,.5 if FLOW else .08,RUN,'w1'),(0,23.4,B+(.72 if FLOW else .70))); w2=ob(plate(W,LEN+.3,.35 if FLOW else .06,FALL,'w2'),P0+V((0,0,.2 if FLOW else .05)),(ang,0,0))
if FLOW:
    pond=Bag(); pond.box(0,-20.7,0,8.55,8.8,.5,MONEY); w3=ob(pond.mesh('w3'),(0,0,A-.2)); key(w1,'scale',[(0,.001),(18,.001),(50,1),(143,1)],1); key(w2,'scale',[(0,.001),(47,.001),(62,1),(143,1)],1); key(w3,'location',[(0,A-.25),(60,A-.25),(100,A+.60),(143,A+.60)],2)
    for o,f in ((w1,19),(w2,48)):   # 물이 오기 전에는 안 보인다
        o.hide_render=True; o.keyframe_insert('hide_render',frame=0); o.hide_render=False; o.keyframe_insert('hide_render',frame=f)
    d=Bag(); d.box(0,0,0,7.2,1.5,.12,SPR); sp=ob(d.mesh('spray')); key(sp,'location',[(0,(0,-17.2,A-1)),(60,(0,-17.2,A-1)),(100,(0,-17.2,A+.88)),(143,(0,-17.2,A+.88))])
    q=Bag(); q.box(0,RY0-3.3,B+3.4,7.4,.35,6.2,GUSH); fall=ob(q.mesh('fall')); key(fall,'location',[(0,-7),(14,-7),(40,0),(143,0)],2)
# ---- 맨 위: 반도체 공장 ----
q=Bag()
for cx,w,d,h in ((-31,50,27,24),(29,54,29,30)):
    q.box(cx,81,C+h/2,w,d,h,FAB); q.box(cx,81,C+h+.7,w+.8,d+.8,1.4,FAB2)
    for k in range(3): q.box(cx,81-d/2-.12,C+5+k*(h-8)/2.4,w-4,.3,1.7,COOL)
    for i in range(int(w/5)): q.box(cx-w/2+3+i*5,81-d/2-.18,C+h/2,.35,.5,h-.6,FAB2)
    for i in range(5):
        for j in range(2): q.box(cx-w/2+7+i*(w-14)/4,76+j*9,C+h+3,5,5,3.2,FAB); q.cyl(cx-w/2+7+i*(w-14)/4,76+j*9,C+h+4.9,1.7,.7,DRK,20)
for x in (-60,-57,-2.2,2.2,61): q.cyl(x,84,C+20,1.1,40,FAB,20,r2=.9); q.box(x,84,C+40.4,.7,.7,.7,RB)
q.box(-1,76,C+17,16,4,3.2,FAB2); q.box(-1,73.9,C+17,15,.25,1.3,COOL)
for i in range(6): q.cyl(-55+i*4.2,63.5,C+3.4,1.6,6.8,STL,24)
bev(ob(q.mesh('fab')),.12,2)
# ---- 가운데 단: 회사와 아파트 ----
def tower(q,x,y,z,w,d,h,m,lit,fh=3.2,cw=2.6,g=WARM):
    q.box(x,y,z+h/2,w,d,h,m); q.box(x,y,z+h+.4,w+.3,d+.3,.8,DRK); q.box(x+w*.2,y,z+h+1.9,w*.3,d*.4,2.4,m)
    nx=int((w-1)/cw); ny=int((d-1)/cw)
    for f in range(int((h-1)/fh)):
        zz=z+1.9+f*fh
        for i in range(nx): q.box(x+(i-(nx-1)/2)*cw,y-d/2-.02,zz,cw*.68,.12,fh*.52,g if random.random()<lit else GLS)
        for i in range(ny):
            for s in (-1,1): q.box(x+s*(w/2+.02),y+(i-(ny-1)/2)*cw,zz,.12,cw*.68,fh*.52,g if random.random()<lit else GLS)
q=Bag()
for x,y,w,d,h,l,g in ((-62,10,15,13,25,.62,COOL),(-44,13,13,12,19,.5,WARM),(-27,9,14,11,13.5,.45,WARM),(47,13,13,12,21,.5,WARM),(64,10,14,13,16.5,.45,COOL)): tower(q,x,y,B,w,d,h,random.choice(WALL),l,g=g)
# 다섯 층 아파트: 위로 갈수록 밝고 맨 아래 층은 어둡다
X0=26
q.box(X0,10,B+8.25,21,11,16.5,WALL[2]); q.box(X0,10,B+16.9,21.6,11.6,.8,DRK)
for f in range(5):
    q.box(X0,4.0,B+.15+f*3.3,21,1.3,.25,CON); q.box(X0,3.42,B+.75+f*3.3,21,.12,.95,WHITE)
    for i in range(6): q.box(X0-8.6+i*3.44,4.46,B+1.95+f*3.3,2.5,.10,2.1,WARM if random.random()<(.05,.5,.7,.9,1)[f] else GLS)
bev(ob(q.mesh('mid')),.06,1)
# ---- 맨 아래: 골목 상가 ----
q=Bag(); SY=-19; FONT=bpy.data.fonts.load(os.environ.get('JILJU') or H+'/Jilju.ttf')
def text(s,loc,size,m,rot=(math.pi/2,0,0),ex=.05):
    c=bpy.data.curves.new('txt','FONT'); c.body=s; c.font=FONT; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ex; c.materials.append(m); return ob(c,loc,rot)
names=['세탁','철물','국수','문구','미용실','꽃집','통닭','김밥','사진관','분식','옷수선','빵집','서점','호프']; KX=None
WOOD=photo('wood','wood_table_001_diff.jpg',.5,.9,.9,.45,.2,.004); TILE=wear(mat('tile',(.55,.50,.42),.5),3,.08); PANE=mat('pane',(1,1,1),.02,Transmission_Weight=1,IOR=1.02,Alpha=.12); RICE=mat('rice',(.02,.028,.02),.4); YEL=mat('yel',(.75,.50,.10),.5); PAPER=mat('paper',(.72,.66,.52),.8); LAMP=glow('inlamp',(1,.78,.50),14)
def kimbap(q,x,y,w,h,m):   # 안이 들여다보이는 김밥집: 조리대, 김밥 줄, 메뉴판, 의자
    F=y-4.5; q.box(x,y,A+3.2+(h-3.2)/2,w,9,h-3.2,m); q.box(x,y+4.4,A+1.6,w,.2,3.2,TILE); q.box(x,y,A+.04,w-.4,8.6,.08,TILE)
    for s_ in (-1,1): q.box(x+s_*(w/2-.3),y-.1,A+1.6,.6,8.8,3.2,m)
    z=A+.08; q.box(x,F+3.2,z+.5,5.6,.75,1.0,WOOD); q.box(x,F+3.2,z+1.03,5.8,.9,.06,STL)
    for i in range(16): q.cyl(x-2.4+i*.17,F+3.0,z+1.12,.055,.5,RICE,12,'y')
    q.box(x+1.2,F+3.1,z+1.09,.8,.5,.05,WOOD); [q.cyl(x+1.0+i*.13,F+3.1,z+1.17,.055,.42,RICE,12,'y') for i in range(4)]
    for i in range(3): q.cyl(x+2.0+i*.32,F+3.35,z+1.18,.13,.22,STL,16)
    for i in range(6): q.box(x-2.6+i*1.04,y+4.24,z+2.35,.86,.06,.55,PAPER); [q.box(x-2.6+i*1.04,y+4.20,z+2.48-k*.13,.6,.02,.045,DRK) for k in range(3)]
    q.box(x-1.2,y+3.9,z+.9,3.4,.7,1.8,STL); q.cyl(x+1.4,y+3.8,z+1.15,.36,.7,STL,24); q.box(x+1.4,y+3.8,z+.4,1.2,.8,.8,WOOD); q.box(x+2.8,y+3.7,z+1.0,.8,.8,2.0,WHITE)
    for i in range(4): q.cyl(x-2.1+i*1.4,F+2.1,z+.62,.19,.07,RED2,18); q.cyl(x-2.1+i*1.4,F+2.1,z+.3,.035,.6,STL,10); q.cyl(x-2.1+i*1.4,F+2.1,z+.02,.17,.04,STL,18)
    for i in (-1,0,1): q.cyl(x+i*1.8,F+3.0,z+2.2,.17,.16,LAMP,20,r2=.10); q.cyl(x+i*1.8,F+3.0,z+2.72,.012,.88,DRK,6)
    for k in (-3.65,-1.3,1.3,3.65): q.box(x+k,F+.02,A+1.40,.10,.12,2.62,DRK)
    q.box(x,F+.02,A+2.66,w-1.2,.12,.10,DRK); q.box(x,F+.02,A+.14,w-1.2,.14,.12,DRK); q.box(x-2.48,F+.02,A+1.4,2.24,.02,2.4,PANE); q.box(x+2.48,F+.02,A+1.4,2.24,.02,2.4,PANE); q.box(x+.95,F-.06,A+1.35,.05,.05,.8,STL)
    q.box(x+2.5,F-.03,A+1.95,1.0,.02,.42,PAPER); text('3,923',(x+2.5,F-.06,A+1.95),.30,PRICE,ex=.004)
    area((x,F+3.6,A+3.0),(x,F+3.2,A),6.5,4,260,(1,.76,.48))
RED2=mat('stool',(.45,.03,.02),.45); PRICE=mat('price',(.5,.01,.01),.6)
def shops(y,names,lit,h2=(3.6,7.0,7.0,10.2),x0=0):
    global KX; n=len(names); w=8.6
    for i,s in enumerate(names):
        x=x0+(i-(n-1)/2)*(w+.25)+((3.4 if i>=n/2 else -3.4) if x0==0 else 0)
        h=random.choice(h2) if s!='김밥' else 7.0; m=random.choice(WALL); m=WALL[3] if s=='김밥' else m; on=s in lit; 
        if s=='김밥': kimbap(q,x,y,w,h,m); KX=x
        else: q.box(x,y,A+h/2,w,9,h,m)
        q.box(x,y,A+h+.25,w+.1,9.2,.5,DRK); fy=y-4.5
        if s!='김밥': q.box(x,fy-.05,A+1.45,w-1.1,.16,2.5,SHOP if on else SHUT)
        for k in () if s=='김밥' else range(4 if on else 7): q.box((x-w/2+.55+(k+.5)*(w-1.1)/4) if on else x,fy-.17,A+1.45 if on else A+.45+k*.34,.12 if on else w-1.1,.08,2.5 if on else .05,DRK)
        q.box(x,fy-.35,A+3.15,w-.5,.6,.95,RED if s=='김밥' else (WHITE if on else DRK)); text(s,(x,fy-.72,A+3.13),1.05,LET if s=='김밥' else (DRK if on else SHUT))
        for f in range(1,int(h/3.4)):
            for k in range(3): q.box(x-2.7+k*2.7,fy-.02,A+1.9+f*3.4,1.7,.12,1.5,WARM if random.random()<(.4 if on else .12) else GLS)
        if FLOW and not on and R2.random()<.85:   # 물이 닿으면 셔터가 올라가고 불이 켜진다
            d=Bag(); d.box(0,0,-1.25,w-1.1,.05,2.5,SHOP); [d.box(-w/2+.55+(k+.5)*(w-1.1)/4,-.05,-1.25,.12,.08,2.5,DRK) for k in range(4)]; op=ob(d.mesh('open'),(x,fy-.27,A+2.72)); t0=int(72+abs(x)*.75+R2.uniform(-3,3)); key(op,'scale',[(0,.001),(t0,.001),(t0+12,1),(150,1)],2)
            l=area((x,fy-1.6,A+2.9),(x,fy-3.2,A),w-2,.6,0,(1,.70,.38)).data
            for f,e_ in ((0,0),(t0,0),(t0+12,150)): l.energy=e_; l.keyframe_insert('energy',frame=f)
        if on: a=area((x,fy-1.6,A+2.9),(x,fy-3.2,A),w-2,.6,150,(1,.70,.38))
shops(SY,names,{'김밥','국수','빵집'}); shops(-37.5,['약국','오락실','쌀집','이발소'],{'쌀집'},x0=-36); shops(-37.5,['신발','전파사','만화방','시계방'],set(),x0=46)
ob(q.mesh('alley'))
q=Bag()
for x in range(-50,61,22):
    for y in (-27.2,-43.5): q.cyl(x,y,A+2.9,.09,5.8,DRK,10); q.box(x,y-.5,A+5.8,.22,1.2,.14,HEAD); l=bpy.data.lights.new('st','SPOT'); l.energy=1700; l.color=(1,.72,.42); l.spot_size=2.2; l.spot_blend=.8; l.shadow_soft_size=.2; ob(l,(x,y-.5,A+5.6))
for i in range(9): q.box(-52+i*13,-31.2,A+.02,5,.14,.03,WHITE)
ob(q.mesh('street'))
LEAF=wear(mat('leaf',(.030,.060,.022),.9),1.4,.45); BARK=mat('bark',(.07,.045,.03),.9)
def tree(seed):
    vv=[];ff=[];q=Bag(); q.cyl(0,0,1.2,.16,2.6,BARK,8,r2=.10); o=[]
    import bmesh; bm=bmesh.new()
    for k in range(9):
        c=V((random.uniform(-1.1,1.1),random.uniform(-1.1,1.1),random.uniform(2.4,4.6))); rr=random.uniform(.75,1.25); n0=len(bm.verts); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=rr); bm.verts.ensure_lookup_table()
        for v in bm.verts[n0:]: v.co=c+v.co*(1+.55*noise.noise(v.co*2.6+c*3)+.3*noise.noise(v.co*7+c))
    d=bpy.data.meshes.new('leaf'); bm.to_mesh(d); bm.free(); d.materials.append(LEAF); d.polygons.foreach_set('use_smooth',[True]*len(d.polygons)); return q.mesh('trunk'),d
TREES=[tree(i) for i in range(4)]
def plant(x,y,z,s):
    a,b=random.choice(TREES); r_=random.uniform(0,6.28)
    for d in (a,b): ob(d,(x,y,z-.05),(0,0,r_)).scale=(s,)*3
for i in range(17): plant(-68+i*8.4+random.uniform(-1,1),-2.2+random.uniform(-.6,.6) if abs(-68+i*8.4)>7 else -200,B,random.uniform(.8,1.15)) if abs(-68+i*8.4)>7 else None
for i in range(13): plant(-60+i*10+random.uniform(-1.5,1.5),-11.2,A,random.uniform(.9,1.3)) if i!=6 else None
for x,y in ((-66,-8),(-71,2),(-70,-18),(69,-9),(72,3),(24,-48),(-62,-44)): plant(x,y,A,random.uniform(1,1.5))
# 차 몇 대
CAR=[mat('car%d'%i,c,.25,Coat_Weight=.6) for i,c in enumerate([(.5,.5,.5),(.03,.03,.035),(.25,.03,.03),(.55,.55,.52)])]
for x,y,k in ((-38,-29,0),(-21,-33.3,1),(15,-29,3),(39,-33.3,2),(51,-29,1)):
    q=Bag(); q.box(0,0,.62,4.5,1.8,.62,CAR[k]); q.box(-.15,0,1.15,2.4,1.6,.55,GLS); q.box(-.15,0,1.45,2.1,1.5,.07,CAR[k]); [q.cyl(a,b,.33,.33,.22,DRK,18,'y') for a in (-1.4,1.4) for b in (-.82,.82)]; bev(ob(q.mesh('car'),(x,y,A)),.12,3)
# ---- 섬을 받치는 기둥: 굵은 칩 기둥 하나와 가는 기둥들 ----
PCB=mat('pcb',(.010,.075,.045),.35,Coat_Weight=.4); CHIP=mat('chip',(.012,.012,.014),.3); GOLD=mat('gold',(.75,.50,.16),.25,Metallic=1); SEAZ=-78; GLED=glow('gled',(.1,1,.45),14)
q=Bag(); z=SEAZ-4; i=0
while z<-31:
    o=random.uniform(-.5,.5); q.box(o,18+o,z+.6,34,26,1.2,PCB)
    for k in range(6): q.box(o-13.5+k*5.4,18+o-13.02,z+2.35,4.2,1.4,2.2,CHIP); 
    for s in (-1,1):
        for k in range(4): q.box(o+s*17.02,18+o-9.6+k*6.4,z+2.35,1.4,4.4,2.2,CHIP)
    q.box(0,18,z+2.35,31.5,23.5,2.3,DRK); q.box(o,18+o-13.05,z+.6,33,.12,.35,GOLD); q.box(o+12,18+o-13.06,z+.95,.5,.1,.2,GLED); z+=3.52
ob(q.mesh('chipcol')); q=Bag()
for x,y,r in ((-46,-4,2.0),(48,-2,1.6),(-52,58,1.8),(52,60,1.6),(-33,82,1.4),(32,84,1.4)): q.cyl(x,y,(SEAZ-31)/2+2,r,-31-SEAZ+12,CON,24); q.cyl(x,y,SEAZ+1,r*2,3,CON,24)
ob(q.mesh('cols'))
q=Bag(); q.box(0,0,SEAZ-1,12000,12000,1,SEA); ob(q.mesh('sea'))
# 해질녘 하늘
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background']; en=t.nodes.new('ShaderNodeTexEnvironment'); en.image=bpy.data.images.load(TEX+'kloppenheim_06_puresky.hdr'); g=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.radians(52)); t.links.new(g.outputs['Generated'],mp.inputs[0]); t.links.new(mp.outputs[0],en.inputs[0]); tn=t.nodes.new('ShaderNodeMix'); tn.data_type='RGBA'; tn.blend_type='MULTIPLY'; tn.inputs[0].default_value=1; tn.inputs[7].default_value=(.66,.74,1,1); t.links.new(en.outputs[0],tn.inputs[6]); t.links.new(tn.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.42
area((-60,-120,-62),(0,10,-55),60,30,60000,(.75,.88,1)); area((-190,-170,150),(0,20,20),120,120,420000,(.75,.85,1)); area((0,45,C+42),(0,42,C),60,20,9000,(.7,.85,1))
for x in (-34,-12,12,34): l=bpy.data.lights.new('up','SPOT'); l.energy=26000; l.color=(.55,.78,1); l.spot_size=1.5; l.spot_blend=.9; l.shadow_soft_size=1; o=ob(l,(x,8,B+1.5)); o.rotation_euler=(V((x,RY0,C))-V((x,8,B+1.5))).to_track_quat('-Z','Y').to_euler()
# ---- 카메라 ----
def h08(t):   # 김밥집 앞에서 시작해 위로 빠지며, 막힌 둑과 섬 전체가 드러난다
    e=ease(t,.25,.45); k=e**1.25; a=mix(-.10,-.44,e); R=mix(17,330,k); T=V((mix(KX,0,min(1,e*1.6)),mix(SY-4,34,e),mix(A+2.3,15,k))); p=T+V((R*math.sin(a),-R*math.cos(a),mix(.4,122,k))); return p,T,mix(30,44,e),T,16
def b04(t):   # 둑 위로 떠오르며 물이 차오르는 걸 내려다본다
    e=ease(t,.2,.4); T=V((mix(-6,0,e),mix(44,47,e),mix(C+2,C+6,e))); p=V((mix(-52,-34,e),mix(-26,-62,e),mix(C+44,C+56,e))); return p,T,mix(36,34,e),T,16
def e02(t):   # 섬 밑으로 돌아 들어가 칩 기둥을 본다
    e=ease(t,.2,.4); a=mix(-.95,-.30,e); R=mix(190,165,e); T=V((0,18,mix(-20,-42,e))); p=T+V((R*math.sin(a),-R*math.cos(a),mix(14,-8,e))); return p,T,mix(34,32,e),T,16
def f07(t):   # 열리는 수문에서 물을 따라 골목까지 내려온다
    e=ease(t,.25,.35); T=V((mix(0,2,e),mix(20,-20,e),mix(B+7,A+3,e))); p=V((mix(-20,-13,e),mix(-34,-66,e),mix(B+17,A+15,e))); return p,T,mix(34,27,e),T,16
camera(globals()[shot],{'h08':5.5,'b04':5,'e02':5,'f07':6}[shot]); render(shot,W_,SP,DIR,ONE,0)
