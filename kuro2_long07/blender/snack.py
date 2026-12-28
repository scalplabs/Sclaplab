# 분식집 주방: z03(새벽, 창밖 공장), c13(이자 봉투가 도마를 덮는다), c14(김밥 정확히 93줄).  1 단위 = 1cm
import os,sys,math; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import kit
from kit import args,camera,render,Bag,ease,sm,mix,linear,V
from mathutils import noise
SHOT,W_,SP,DIR,ONE=args(); src=open(os.path.join(H,'hook.py'),encoding='utf8').read().split('# --- 접시')[0]
sys.argv=['hook.py','wide',str(W_),str(SP),'x.png']; exec(compile(src,'hook.py','exec')); random.seed(12)
FT=bpy.data.fonts.load(os.environ.get('JILJU') or os.path.join(H,'Jilju.ttf'))
def text(s,size,loc,m,par=None,rot=(math.pi/2,0,0),ext=.004):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=FT; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ext; c.materials.append(m); return ob(c,loc,rot,par)
# 자르지 않은 김밥 한 줄 (끝단면이 -y를 본다). 세 가지를 만들어 돌려 쓴다
main=col; ROLL=[]; LEN=21
for k in range(3):
    c_=bpy.data.collections.new(f'roll{k}'); col=c_; slice_((0,0,0),(0,-1,0),k*1.3); n=96; vv=[];ff=[]
    for r in range(25):
        y=T/2-.1+(LEN-T/2)*r/24
        for i in range(n): a=2*math.pi*i/n; q=(R+.03+.05*math.sin(3*a+1)+.05*noise.noise(V((math.cos(a)*1.5,y*.35,math.sin(a)*1.5+k*7))))*(1 if r<24 else .6); vv.append((q*math.cos(a),y,q*math.sin(a)))
    for r in range(24):
        for i in range(n): ff.append((r*n+i,r*n+(i+1)%n,(r+1)*n+(i+1)%n,(r+1)*n+i))
    ff.append(tuple(24*n+i for i in range(n))); ob(mesh('body',vv,ff,NORI)); ROLL.append(c_)
col=main
def roll(x,y,z,spin=0,yaw=0,par=None,k=None):
    e=link(bpy.data.objects.new('roll',None)); e.instance_type='COLLECTION'; e.instance_collection=ROLL[random.randrange(3) if k is None else k]; e.rotation_mode='XYZ'; e.location=(x,y,z); e.rotation_euler=(0,spin,yaw); e.parent=par; return e
# --- 주방: 스테인리스 조리대, 타일 벽, 선반, 냄비
SS=bump(mat('ss',(.42,.42,.42),.30,Metallic=1),.35,.06,.02); TB=boxd('top',190,72,4,SS); bev(ob(TB,(0,8,-2)),.6)
TIL=mat('tile',(.50,.47,.40),.22,Coat_Weight=.5); t=TIL.node_tree; b=t.nodes['Principled BSDF']; tc=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(math.pi/2,0,0); br=t.nodes.new('ShaderNodeTexBrick'); br.offset=.5; br.inputs['Scale'].default_value=.1; br.inputs['Brick Width'].default_value=1.5; br.inputs['Row Height'].default_value=.75; br.inputs['Mortar Size'].default_value=.02
br.inputs['Color1'].default_value=(.52,.49,.42,1); br.inputs['Color2'].default_value=(.45,.42,.36,1); br.inputs['Mortar'].default_value=(.16,.14,.12,1); t.links.new(tc.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],br.inputs['Vector']); t.links.new(br.outputs[0],b.inputs['Base Color'])
ob(boxd('wall',260,3,150,TIL),(0,46,60)); WD=bump(mat('wood',(.30,.16,.07),.45),1.2,.15,.03,.25)
bev(ob(boxd('shelf',170,15,2.4,WD),(0,37,50)),.2)
POT=mat('pot',(.55,.55,.55),.25,Metallic=1); BLK=mat('blk',(.02,.02,.02),.5); REDC=mat('redc',(.45,.03,.02),.4); YELC=mat('yelc',(.70,.45,.08),.45)
def pot(x,y,z,r,h,m): ob(lathe('pot',[(0,0),(r*.95,0),(r,.6),(r,h),(r+.5,h+.1),(r+.5,h+.5),(r-.3,h+.5),(r-.3,1),(0,1)],m,64),(x,y,z))
for x,r,h,m in ((-66,10,13,POT),(-40,7,9,POT),(48,9,11,POT),(70,7,14,REDC),(24,5,12,YELC),(8,5,12,REDC),(-15,6,8,POT)): pot(x,37,51.2,r,h,m)
pot(-66,30,0,14,20,POT); pot(70,31,0,12,16,POT)
RC=mat('rc',(.62,.60,.56),.3,Coat_Weight=.4); bev(ob(boxd('rice',30,26,24,RC),(38,32,12)),3,5); bev(ob(boxd('lid',27,23,3,BLK),(38,32,25)),1.2,3)
for i in range(6): ob(boxd('m',15,.2,20,mat('pap%d'%i,(.80,.74,.60),.85)),(-55+i*18,44.3,86)); text(('김밥','라면','떡볶이','국수','만두','어묵')[i],4.6,(-55+i*18,44.1,88),mat('ik',(.05,.03,.02),.7))
def area(loc,tgt,size,e,c,sy=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.color=c; l.size=size; l.shape='RECTANGLE'; l.size_y=sy or size; o=ob(l,loc); o.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; return o
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.012,.02,.045,1)
N3=lambda f,s:V((noise.noise(V((f*.045,s,0))),noise.noise(V((f*.045,s,9))),noise.noise(V((f*.045,s,19)))))
if SHOT=='z03':   # 새벽 주방. 김밥 마는 뒷모습 너머, 창밖 멀리 공장 불빛 (초점이 김밥에서 공장으로 넘어간다)
    for o in list(bpy.data.objects):
        if o.type!='EMPTY' and o.name.split('.')[0] not in ('rice','lid') and (o.matrix_basis.translation.z>49 or o.name.startswith('wall') or (o.data and o.data.name.split('.')[0] in ('wall','shelf','m'))): bpy.data.objects.remove(o)
    X0,X1,Z0,Z1=-46,60,16,82; q=Bag()
    q.box((X0-150)/2,46,60,X0+150,3,150,TIL); q.box((X1+150)/2,46,60,150-X1,3,150,TIL); q.box((X0+X1)/2,46,(Z0-15)/2,X1-X0,3,Z0+15,TIL); q.box((X0+X1)/2,46,(Z1+135)/2,X1-X0,3,135-Z1,TIL); ob(q.mesh('wall4')); q=Bag(); FR=mat('fr',(.50,.47,.40),.5)
    for z in (Z0,Z1): q.box((X0+X1)/2,45.4,z,X1-X0+6,5.4,3,FR)
    for x in (X0,(X0+X1)/2,X1): q.box(x,45.4,(Z0+Z1)/2,3,5.0,Z1-Z0-3,FR)
    bev(ob(q.mesh('frame')),.3,2)
    FAB=mat('fab',(.10,.12,.15),.6); ROOF=mat('rf',(.012,.014,.02),.8); CW=kit.glow('cw',(.70,.87,1),9); WW=kit.glow('ww',(1,.62,.30),5); RB=kit.glow('rb',(1,.03,.02),60); q=Bag(); RR=random.Random(4)
    for cx,wd,h in ((-900,1900,560),(1150,1900,720)):   # 멀리 있는 공장
        q.box(cx,4600,h/2-60,wd,800,h,FAB); [q.box(cx,4198,60+k*150,wd-120,4,46,CW) for k in range(int(h/160))]
    for x in (-1700,-1600,60,190,2050): q.box(x,4600,560,46,46,1240,FAB); q.box(x,4575,1190,26,10,26,RB)
    for i in range(16): x=-2600+i*350; h=RR.uniform(60,260); y_=2600+RR.uniform(0,900); q.box(x,y_,h/2-600,330,300,h+1000,ROOF); [q.box(x-100+j*66,y_-152,h-190-85*k,26,4,34,WW) for j in range(4) for k in range(3) if RR.random()<.32]
    q.box(0,3600,-420,9000,3000,40,ROOF); ob(q.mesh('far')); w.node_tree.nodes['Background'].inputs[0].default_value=(.030,.060,.13,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.6
    bev(ob(boxd('board',56,30,2.4,WD),(26,-4,1.2)),.5,4); n=0
    for r,c in ((0,5),(1,4),(2,3)):
        for i in range(c): roll(16+(i-(c-1)/2)*3.9,-15+random.uniform(-.4,.4),2.4+R+.05+r*3.42,random.uniform(0,6),0); n+=1
    roll(40,-14,2.4+R+.05,1.1,.12)
    with bpy.data.libraries.load(os.path.join(H,'tex','people.blend')) as (a,b): b.objects=[n_ for n_ in a.objects if n_.startswith('carla')][:1]
    p=ob(b.objects[0].data,(-26,-46,-92),(0,0,math.pi)); p.scale=(100,)*3
    for f in range(-2,130,3): k=math.sin(f*.21); p.rotation_mode='XYZ'; p.rotation_euler=(math.radians(-1.6-1.1*k),math.radians(.5*math.sin(f*.105)),math.pi+math.radians(1.5*math.sin(f*.105))); p.keyframe_insert('rotation_euler',frame=f)
    area((14,-4,100),(14,-6,0),46,60000,(1,.72,.42),16); area((52,-88,58),(18,-14,6),26,17000,(1,.76,.50)); area((-60,-120,90),(-20,-46,40),40,14000,(.6,.74,1))
    def fn(t): e=ease(t,.15,.4); k=sm(min(1,max(0,(t-.40)/.24))); a=V((14,-24,8)); far=V((60,4200,300)); d=mix(1/118,1/4200,k); p_=V((mix(12,17,e),mix(-142,-128,e),mix(40,42,e))); T_=V((mix(9,11,e),0,mix(25,25,e))); D_=(T_-p_).normalized(); return p_,T_,mix(37,39,e),p_+D_*(1/d),.055
    camera(fn,4.5)
elif SHOT=='c13':
    area((-22,-6,62),(0,4,0),22,62000,(1,.74,.46)); area((60,-40,40),(0,0,4),40,16000,(.55,.70,1)); area((0,20,95),(0,44,70),70,30000,(1,.72,.45),16)
    bev(ob(boxd('board',62,30,2.4,WD),(4,1,1.2)),.5,4); BZ=2.4
    for i in range(3): roll(-38.6+i*4.5 if i<2 else -36.35,-8+random.uniform(-.4,.4),(R+.05) if i<2 else R+.05+3.75,i*1.9)
    # 봉투: 떨어져서 도마 위에 차곡차곡 쌓인다
    ENV=bump(mat('env',(.80,.76,.66),.8),2,.12,.02,.05); WIN=mat('win',(.62,.66,.70),.15,Coat_Weight=.6); LINE=mat('line',(.55,.02,.015),.7); INK=mat('ink',(.05,.045,.04),.7)
    def env(big):
        e=link(bpy.data.objects.new('env',None)); bev(ob(boxd('e',23,11.6,.34,ENV),parent=e),.12,2); z=.175; ob(boxd('l',21.6,.5,.012,LINE),(0,4.75,z),parent=e); fl=.0
        if big: text('1,698만 원',3.7,(0,-1.0,z+.004),LINE,e,(0,0,0)); text('올해 낼 이자',1.55,(0,2.9,z+.004),INK,e,(0,0,0))
        else:
            ob(boxd('w',8.4,3.2,.012,WIN),(-5.4,-2.2,z),parent=e); text('이자 납입 안내',1.75,(0,2.5,z+.004),INK,e,(0,0,0))
            for k in range(3): ob(boxd('i',6-k*1.3,.22,.012,INK),(-6+k*-.3,-1.3-k*.8,z+.01),parent=e)
        return e
    P=[(-8,3,.16),(16,-1,-.12),(4,6,.05),(22,6,.22),(-6,-5,-.10),(12,-7,.10),(26,-6,-.18),(-10,6,-.22),(5,-2,.12),(19,2,-.06),(-4,1,.18),(9,-.5,-.05)]; put=[]
    for i,(x,y,a) in enumerate(P):
        last=i==len(P)-1; z=BZ+.18
        for X,Y,A_,Z in put:   # 아래 깔린 봉투가 있으면 그 위에 얹힌다
            if abs(X-x)<22 and abs(Y-y)<11.5: z=max(z,Z+.36)
        put.append((x,y,a,z)); e=env(last); e.rotation_mode='XYZ'; f0=int(4+i*7.2) if not last else 94; D=9; rx,ry,rz=random.uniform(-.7,.7),random.uniform(-.5,.5),random.uniform(-.9,.9); sx=random.uniform(-9,9)
        for f in range(0,D+6):
            k=min(1,f/D); h=(1-k*k)*48; s=1-sm(min(1,f/(D+5))); e.location=(x+sx*s*(1-k*.75),y-7*s*(1-k*.6),z+h); q=(1-k)**.8; e.rotation_euler=(rx*q,ry*q,a+rz*s*.6); e.keyframe_insert('location',frame=f0+f); e.keyframe_insert('rotation_euler',frame=f0+f)
        linear(e); e.location=(x,y,300); 
        for c in e.children: c.hide_render=True; c.keyframe_insert('hide_render',frame=0); c.hide_render=False; c.keyframe_insert('hide_render',frame=f0)
    def fn(t):
        f=t*119; j=N3(f,3.1)*.55; e=ease(t,.15,.4); p=V((mix(-30,14,e),mix(-46,-34,e),mix(30,41,e)))+j; T_=V((mix(-9,8,e),mix(2,0,e),mix(4,3,e)))+N3(f,7.7)*.4; return p,T_,mix(27,36,e),V((6,-2,4)),.22
    camera(fn,5)
else:
    area((-30,-34,78),(0,0,14),30,125000,(1,.76,.48)); area((66,-46,46),(0,0,14),44,42000,(.55,.70,1)); area((0,20,95),(0,44,70),70,26000,(1,.72,.45),16)
    rows=[14,13,12,11,10,9,8,7,6,3]; n=0; S=2*R+.16; hh=S*math.sqrt(3)/2
    for r,c in enumerate(rows):
        for i in range(c): roll((i-(c-1)/2)*S,-9+random.uniform(-.35,.35),.06+R+.06+r*hh,random.uniform(0,6.28)); n+=1
    print('김밥',n,'줄'); assert n==93
    for s in (-1,1): bev(ob(boxd('stop',2.2,18,7,WD),(s*(7*S+1.25),0,3.5)),.3)   # 굴러가지 않게 받치는 나무
    def fn(t):   # 한 줄에 확 붙었다가, 빠지면 93줄
        a=.93+.07*sm(min(1,t/.36)); b=ease(min(1,max(0,(t-.32)/.68)),.25,.45); c0=V((S*.5,-9.6,.12+R+3*hh)); p=V((mix(9,3.4,a),mix(-46,-27,a),mix(24,18.5,a))).lerp(V((-27,-92,38)),b); T_=c0.lerp(V((2,-8,17.5)),b); return p,T_,mix(mix(34,60,a),38,b),c0,mix(.16,.5,b)
    camera(fn,4.5)
sc.view_settings.exposure=0
render(SHOT,W_,SP,DIR,ONE,.1,'AgX - High Contrast')
