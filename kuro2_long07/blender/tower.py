# b13: 김밥 14만 5천 줄을 실제 크기로 쌓은 탑 (지름 4cm, 길이 21cm → 높이 약 7m).  단위 = 1m
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
shot,W_,SP,DIR,ONE=args(); sc=reset(13); R=random
with bpy.data.libraries.load(TEX+'people.blend') as (a,b): b.objects=a.objects
PP={o.name:o for o in b.objects}
def photo(name,img,scale,val=1,sat=1,rough=.5):
    m=mat(name,(.5,.5,.5),rough); t=m.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; t.links.new(g.outputs['Object'],mp.inputs[0]); im=t.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(TEX+img); im.projection='BOX'; im.projection_blend=.2; t.links.new(mp.outputs[0],im.inputs[0]); h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=val; h.inputs['Saturation'].default_value=sat; t.links.new(im.outputs[0],h.inputs['Color']); t.links.new(h.outputs[0],b.inputs['Base Color']); return m
NORI=wear(mat('nori',(.010,.017,.008),.42),60,.35); RICE=mat('rice',(.78,.76,.70),.5); FILL=[mat('f%d'%i,c,.45) for i,c in enumerate([(.72,.50,.02),(.72,.20,.17),(.75,.60,.24),(.70,.20,.02),(.05,.20,.03),(.20,.08,.03)])]
t=RICE.node_tree; vo=t.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=330; g=t.nodes.new('ShaderNodeTexCoord'); t.links.new(g.outputs['Object'],vo.inputs['Vector']); cr=t.nodes.new('ShaderNodeMapRange'); cr.inputs[1].default_value=.15; cr.inputs[2].default_value=.75; cr.inputs[3].default_value=1; cr.inputs[4].default_value=.42; t.links.new(vo.outputs[0],cr.inputs[0]); mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[6].default_value=(.80,.78,.72,1); t.links.new(cr.outputs[0],mx.inputs[7]); t.links.new(mx.outputs[2],t.nodes['Principled BSDF'].inputs['Base Color'])
D,LN=.040,.21; r0=D/2-.0002
def roll(k,ends=True):   # 축 = y, 앞 끝단면이 -y
    q=Bag(); q.cyl(0,LN/2,0,r0,LN-.002,NORI,18,'y')
    if ends:
        RR=random.Random(k*7+1); q.cyl(0,.0004,0,r0-.0030,.0020,RICE,18,'y')
        for i in range(6): a=i*1.047+k*.7+RR.uniform(-.2,.2); d=.0074+RR.uniform(-.0008,.0012); s=(.0100,.0092,.0096,.0066,.0072,.0060)[i]; q.box(d*math.cos(a),-.0008,d*math.sin(a),s,.0016,s*RR.uniform(.8,1.05),FILL[i])
    return q.mesh('roll%d'%k)
END=[roll(k) for k in range(5)]
NX,NY=60,12; DZ=D*math.sqrt(3)/2; TOT=145000; FULL=TOT//(NX*NY); REST=TOT-FULL*NX*NY; WX,WY=NX*D,NY*LN; GRP=12; ZL=[0]
for z in range(1,FULL+1): ZL.append(ZL[-1]+(D if z%GRP==0 else DZ))   # 방향이 바뀌는 층은 평평하게 얹힌다
HT=ZL[FULL-1]+D
print('층',FULL,'+ 맨 위',REST,'줄 =',FULL*NX*NY+REST,'높이 %.2f m'%HT); assert FULL*NX*NY+REST==TOT
# 겉에서 보이는 줄만 실제로 만든다. 속은 어두운 상자로 채운다. 한 층을 메시 하나로 묶어 두 가지(짝수·홀수)를 돌려 쓴다
def layer(odd,var):
    RR=random.Random(var*31+odd); q=[]; vv=[];ff=[];mi=[]; me=bpy.data.meshes.new('lay'); mats=[]
    def add(m,x,y,rot):
        n=len(vv); c,s=math.cos(rot),math.sin(rot); [vv.append((x+c*v.co.x-s*v.co.y,y+s*v.co.x+c*v.co.y,v.co.z)) for v in m.vertices]
        for p in m.polygons:
            mm=m.materials[p.material_index]; (mm in mats) or mats.append(mm); ff.append(tuple(n+i for i in p.vertices)); mi.append(mats.index(mm))
    for i in range(NX):
        x=(i-(NX-1)/2)*D+(D/4 if odd else -D/4); add(RR.choice(END),x,-WY/2+RR.uniform(-.003,.003),0); add(RR.choice(END),x,WY/2,math.pi)
        for j in range(1,NY-1):
            if i in (0,NX-1): add(NOR,x,-WY/2+j*LN,0)
    me.from_pydata(vv,[],ff); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index',mi); me.polygons.foreach_set('use_smooth',[len(f)==4 for f in ff]); return me
NOR=roll(9,False); LY=[[layer(o,v) for v in range(4)] for o in (0,1)]
for z in range(FULL): ob(LY[z%2][R.randrange(4)],(0,0,D/2+ZL[z]+.12),(0,0,math.pi/2*(z//GRP%2)))
top=[]; k=0; lay=0
while len(top)<REST:
    w=max(4,30-lay*2)
    for i in range(w):
        for j in range(3):
            if len(top)<REST: top.append(((i-(w-1)/2)*D+(D/4 if (FULL+lay)%2 else -D/4),-WY/2+.25+(j)*LN+lay*.02,D/2+ZL[FULL-1]+(D if FULL%GRP==0 else DZ)*(1 if lay==0 else 1)+lay*DZ+.12))
    lay+=1
tp=ob(None,(0,0,0),(0,0,math.pi/2*(FULL//GRP%2))); [ob(R.choice(END),p,parent=tp) for p in top]
q=Bag(); q.box(0,0,.12+HT/2,WX-.46,WX-.46,HT-.05,NORI); q.box(0,0,.12+HT-.03,WX-.06,WX-.06,.02,NORI)
WD=photo('wd','wood_table_001_diff.jpg',.6,2.2,.6,.6); [q.box(0,-WY/2+.06+i*(WY-.12)/6,.095,WX+.14,.12,.03,WD) for i in range(7)]; [q.box(x,0,.04,.10,WY,.08,WD) for x in (-WX/2+.1,0,WX/2-.1)]; ob(q.mesh('core'))
# 밤 광장과 건물
ASP=photo('asp','asphalt_02_diff.jpg',.3,.55,.5,.35); STO=photo('sto','concrete_floor_02_diff.jpg',.25,.6,.5,.85); GLS=mat('gls',(.012,.018,.026),.1); FRM=mat('frm',(.05,.05,.055),.4,Metallic=.7); WW=[glow('w%d'%i,c,s) for i,(c,s) in enumerate((((1,.74,.44),1.2),((.75,.87,1),.9)))]
q=Bag(); q.box(0,0,-.05,200,200,.1,ASP)
for x,w,h,y in ((-15,9,8.6,16),(-5,9,11.8,17),(5.5,10,9.4,16),(16.5,10,14.5,17),(-27,12,17,18),(29,13,11,17),(-40,12,12,18),(43,13,19,18)):
    m=STO; q.box(x,y,h/2,w,9,h,m); q.box(x,y,h+.1,w+.3,9.3,.25,FRM); yf=y-4.5
    for f in range(int((h-.6)/2.9)):
        for c in range(int(w/1.7)):
            X=x-w/2+(c+.5)*w/int(w/1.7); q.box(X,yf-.02,1.7+f*2.9,1.15,.05,1.6,WW[R.randrange(2)] if R.random()<.38 else GLS); q.box(X,yf-.06,.86+f*2.9,1.3,.10,.07,FRM)
ob(q.mesh('city')); HD=glow('hd',(1,.80,.55),30)
q=Bag()
for x in (-6.5,6.5): q.cyl(x,3,2.6,.06,5.2,FRM,14); q.box(x*.93,3,5.2,1.0,.24,.10,HD); l=bpy.data.lights.new('s','SPOT'); l.energy=900; l.color=(1,.72,.44); l.spot_size=2.2; l.spot_blend=.8; l.shadow_soft_size=.2; ob(l,(x*.92,3,5.1))
for x in (-3.0,3.0): q.box(x,-4.6,.14,.42,.30,.26,FRM); q.box(x,-4.55,.28,.34,.22,.03,HD)   # 바닥 투광등
ob(q.mesh('lamps'))
for x in (-3.0,3.0): area((x,-4.6,.34),(x*.25,-1.2,4.6),.4,.3,250,(1,.84,.62))
area((-7,-9,9),(0,0,4),4,4,900,(.62,.76,1)); world((.020,.034,.075),1)
names=[n for n in PP if n[:4] in ('eric','carl','clau')]; print(names)
p=PP[sorted(n for n in PP if n.startswith('eric'))[0]].data; o=ob(p,(-1.9,-4.3,0),(0,0,math.pi-.14))
for f in range(-2,200,20): o.rotation_euler=(math.radians(-.3*math.sin(f*.05)),math.radians(.5*math.sin(f*.037)),math.pi-.14+math.radians(1.0*math.sin(f*.03))); o.keyframe_insert('rotation_euler',frame=f)
def b13(t):   # 끝단면 가까이에서 시작해, 물러나며 위로 훑어 올린다
    a=ease(min(1,max(0,(t-.06)/.90)),.30,.40); d=math.exp(mix(math.log(.70),math.log(10.2),a)); k=(d-.70)/9.5   # 거리가 같은 비율로 멀어져서 속도가 고르게 보인다
    T=V((mix(.42,-.05,k),mix(-WY/2,0,k),mix(.30,4.0,k**.9))); n0=V((.06,-1,.03)); n1=V((.455,-.88,-.27)); return T+n0.lerp(n1,k**.6).normalized()*d,T,mix(40,24,k**.7),T+V((0,-WY/2*k,0)),mix(4,9,a)
camera(b13,6); render(shot,W_,SP,DIR,ONE,.1)
