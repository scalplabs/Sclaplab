# 훅 장면: 김밥 한 줄 3,923원 + 손톱만 한 반도체.  1 단위 = 1cm
# python hook.py <wide|chip> <가로px> <샘플> <출력.png> [저장.blend]
import bpy, sys, math, random, os
from mathutils import Vector, Matrix, Euler
if '--' in sys.argv: sys.argv=['x']+sys.argv[sys.argv.index('--')+1:]   # 블렌더 앱으로 돌릴 때
shot,W,SP,OUT=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),os.path.abspath(sys.argv[4])
BLEND=os.path.abspath(sys.argv[5]) if len(sys.argv)>5 else None
H=os.path.dirname(os.path.abspath(__file__)); TEX=os.path.join(H,'../../kuro2_long05/build/pipeline/ph5/tex/')
if os.path.isdir(os.path.join(H,'tex')): TEX=os.path.join(H,'tex','')
FONT=os.path.join(H,'../../kuro2_long05/thumb/fonts/jilju/'); random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; col=sc.collection
def gpu():   # 그래픽카드가 있으면 쓴다 (맥은 METAL)
    try:
        p=bpy.context.preferences.addons['cycles'].preferences
        for t in ('METAL','OPTIX','CUDA','HIP'):
            try: p.compute_device_type=t
            except TypeError: continue
            p.refresh_devices(); g=[d for d in p.devices if d.type==t]
            if g:
                for d in p.devices: d.use=d.type==t
                print('GPU:',t); return 'GPU'
    except Exception as e: print('GPU 확인 실패:',e)
    print('GPU 없음, CPU로 렌더'); return 'CPU'
def link(o): col.objects.link(o); return o
def mat(name,c,rough=.5,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m
def bump(m,scale,strength,dist=.05,var=0):
    t=m.node_tree; b=t.nodes['Principled BSDF']; n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=8
    tc=t.nodes.new('ShaderNodeTexCoord'); t.links.new(tc.outputs['Object'],n.inputs['Vector'])
    u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=strength; u.inputs['Distance'].default_value=dist
    t.links.new(n.outputs[0],u.inputs['Height']); t.links.new(u.outputs[0],b.inputs['Normal'])
    if var:
        c=b.inputs['Base Color'].default_value; r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7
        r.color_ramp.elements[0].color=(*[x*(1-var) for x in c[:3]],1); r.color_ramp.elements[1].color=(*[min(1,x*(1+var)) for x in c[:3]],1)
        t.links.new(n.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Base Color'])
    return m
def sss(c,rough,w=.6,r=.25,**k): return mat('sss',c,rough,Subsurface_Weight=w,Subsurface_Radius=(r,r*.7,r*.45),Subsurface_Scale=1.0,**k)
def mesh(name,v,f,m,smooth=True):
    d=bpy.data.meshes.new(name); d.from_pydata(v,[],f); d.materials.append(m)
    if smooth: d.polygons.foreach_set('use_smooth',[True]*len(d.polygons))
    d.update(); return d
def bev(o,w,s=3):
    b=o.modifiers.new('b','BEVEL'); b.width=w; b.segments=s; b.limit_method='ANGLE'; return o
def boxd(name,x,y,z,m):
    x/=2;y/=2;z/=2
    return mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,False)
def ob(d,loc=(0,0,0),rot=(0,0,0),parent=None,name=None):
    o=link(bpy.data.objects.new(name or d.name,d)); o.location=loc; o.rotation_euler=rot
    if parent: o.parent=parent
    return o
def lathe(name,prof,m,n=128,sx=1,sy=1,p=2):   # p>2 : 네모난 타원
    v=[];f=[]
    for r,z in prof:
        for i in range(n):
            a=2*math.pi*i/n; c,s=math.cos(a),math.sin(a); k=(abs(c)**p+abs(s)**p)**(-1/p); v.append((r*c*k*sx,r*s*k*sy,z))
    for j in range(len(prof)-1):
        for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    return mesh(name,v,f,m)
# --- 재질
RICE=sss((.86,.83,.74),.28,.7,.18,Coat_Weight=.35,Coat_Roughness=.15); RBASE=sss((.72,.68,.58),.5)
NORI=bump(mat('nori',(.012,.020,.011),.42,Coat_Weight=.25,Coat_Roughness=.35),3.5,.45,.08,.5)
DAN=bump(sss((.95,.62,.03),.2,.7,.35,Coat_Weight=.6),5,.12,.03); EGG=bump(sss((.93,.68,.22),.45,.5,.2),4,.6,.05,.18)
HAM=bump(sss((.80,.36,.30),.35,.5,.25,Coat_Weight=.2),7,.25,.03,.12); CAR=bump(sss((.90,.27,.03),.3,.5,.2,Coat_Weight=.3),6,.2,.02,.15)
SPI=bump(sss((.03,.14,.02),.3,.3,.1,Coat_Weight=.4),6,.4,.03,.4); BUR=bump(sss((.20,.085,.03),.3,.3,.1,Coat_Weight=.4),6,.4,.03,.3)
SES=sss((.80,.62,.36),.4,.3,.1); CER=mat('ceramic',(.80,.79,.76),.12,Coat_Weight=.6,Coat_Roughness=.05)
STEEL=mat('steel',(.62,.61,.60),.22,Metallic=1)
# --- 밥알
def grain():
    v=[];f=[];nu,nv=10,8
    for i in range(nv+1):
        t=math.pi*i/nv
        for j in range(nu):
            a=2*math.pi*j/nu; x=-math.cos(t); r=math.sin(t)**.8 if 0<i<nv else 0
            v.append((x*.27,r*.105*math.cos(a)+.02*(1-x*x),r*.095*math.sin(a)))
    for i in range(nv):
        for j in range(nu): f.append((i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j))
    return mesh('grain',v,f,RICE)
GR=grain(); R=2.15; T=1.55
def tube():
    n=160;v=[];f=[];rows=8
    rr=lambda i,k:R+.045*math.sin(3*2*math.pi*i/n+1)+.03*math.sin(9*2*math.pi*i/n)+random.uniform(-.008,.008)
    for side,off in ((0,.05),(1,-.02)):
        for k in range(rows+1):
            for i in range(n):
                a=2*math.pi*i/n; q=rr(i,k)+off; v.append((q*math.cos(a),q*math.sin(a),-T/2+T*k/rows+random.uniform(-.012,.012)*(k in(0,rows))))
    m=(rows+1)*n
    for k in range(rows):
        for i in range(n):
            j=(i+1)%n; f.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i)); f.append((m+k*n+i,m+(k+1)*n+i,m+(k+1)*n+j,m+k*n+j))
    for i in range(n):
        j=(i+1)%n; f.append((rows*n+i,rows*n+j,m+rows*n+j,m+rows*n+i)); f.append((i,m+i,m+j,j))
    return mesh('nori',v,f,NORI)
FILL=[(DAN,-.50,.48,.92,.88,.05),(EGG,.52,.48,1.02,.80,-.1),(HAM,.62,-.44,.84,.76,.12),(BUR,-.02,-.12,.34,.38,.4)]
def slice_(loc,axis,spin):
    e=link(bpy.data.objects.new('kimbap',None)); q=Vector(axis).normalized().to_track_quat('Z','Y'); e.rotation_mode='QUATERNION'
    e.rotation_quaternion=q@Euler((0,0,spin)).to_quaternion(); e.location=loc
    ob(tube(),parent=e)
    ob(lathe('ricebase',[(0,-T/2+.13),(R-.03,-T/2+.13),(R-.03,T/2-.13),(0,T/2-.13)],RBASE,64),parent=e)
    busy=[]
    for m,x,y,w,h,r in FILL:
        x+=random.uniform(-.07,.07); y+=random.uniform(-.07,.07); w*=random.uniform(.92,1.08)
        o=bev(ob(boxd('fill',w,h,T+.05+random.uniform(-.05,.05),m),(x,y,0),(random.uniform(-.03,.03),random.uniform(-.03,.03),r+random.uniform(-.15,.15)),e),.07); busy.append((x,y,max(w,h)*.56))
    for m,cx,cy,n,rad,sp in ((CAR,-.62,-.42,24,.08,.38),(SPI,.0,-.92,24,.09,.42),(SPI,-.02,1.05,10,.085,.27)):
        for i in range(n):
            a=random.uniform(0,6.283); d=sp*math.sqrt(random.random()); L=T+random.uniform(.0,.13); rr=rad*random.uniform(.8,1.25)
            o=ob(lathe('shred',[(0,-L/2),(rr*.8,-L/2),(rr,-L/2+.03),(rr,L/2-.03),(rr*.8,L/2),(0,L/2)],m,10,1,random.uniform(.7,1.3)),(cx+d*math.cos(a)*1.15,cy+d*math.sin(a)*.8,0),(random.uniform(-.07,.07),random.uniform(-.07,.07),a),e)
        busy.append((cx,cy,sp+.05))
    for s in (1,-1):
        pts=[]
        for _ in range(9000):
            a=random.uniform(0,6.283); d=(R-.17)*math.sqrt(random.random()); x,y=d*math.cos(a),d*math.sin(a)
            if any((x-bx)**2+(y-by)**2<br*br for bx,by,br in busy) or any((x-px)**2+(y-py)**2<.17**2 for px,py in pts): continue
            pts.append((x,y))
        for x,y in pts:
            g=ob(GR,(x,y,s*(T/2-.10+random.uniform(-.05,.06))),(random.uniform(-.45,.45),random.uniform(-.45,.45),math.atan2(y,x)+math.pi/2+random.uniform(-.15,.15) if x*x+y*y>(R-.36)**2 else random.uniform(0,6.283)),e); k=random.uniform(.85,1.1); g.scale=(k*random.uniform(.8,1),k,k)
    return e
# --- 접시 (긴 네모 접시)
PZ=.75
plate=ob(lathe('plate',[(0,.30),(.80,.30),(.88,.36),(.95,.70),(.985,1.02),(1.0,1.05),(1.012,1.0),(.97,.62),(.90,.12),(.86,0),(.80,0),(.79,.08),(0,.08)],CER,192,15.5,6.6,5),(-1.5,1,0)); sub=plate.modifiers.new('s','SUBSURF'); sub.levels=1; sub.render_levels=1
z0=.32
for i in range(8):
    x=-11.6+i*2.62; ang=math.radians(33+random.uniform(-4,4)); tilt=.16+random.uniform(-.03,.03)
    slice_((x,1.6+random.uniform(-.15,.15),z0+R+.06),(math.sin(ang)*-1,-math.cos(ang),tilt),random.uniform(-.5,.5)+(i*.7))
slice_((10.2,.4,z0+T/2+.03),(.03,-.02,1),1.9)
sd=lathe('sesame',[(0,-.14),(.05,-.1),(.075,-.02),(.06,.07),(0,.14)],SES,10,1,.55)
for i in range(70): ob(sd,(random.uniform(-13,11),random.uniform(-3.4,-.9),z0+.05),(math.pi/2,random.uniform(-.2,.2),random.uniform(0,6.28)))
# --- 단무지 종지
bowl=ob(lathe('bowl',[(0,.25),(2.0,.3),(3.1,1.1),(3.5,2.0),(3.6,2.05),(3.65,1.98),(3.25,.95),(2.1,.05),(1.9,0),(0,0)],CER,96),(8.5,12.5,0))
half=[(1.45*math.cos(a),1.45*math.sin(a)) for a in [math.pi*i/24 for i in range(25)]]
hv=[(x,y,z) for z in (0,.32) for x,y in half]; n=len(half); hf=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
PD=mesh('danmuji',hv,hf,DAN,False)
for i in range(9): bev(ob(PD,(8.5+random.uniform(-1.3,1.3),12.2+random.uniform(-1.3,1.3),.7+i*.2),(random.uniform(-.35,.35),random.uniform(-.35,.35),random.uniform(0,6.28))),.05)
# --- 쇠젓가락
for k in (0,1):
    c=lathe('chop',[(0,0),(.16,.02),(.2,.3),(.36,14),(.36,22.4),(.3,22.6),(0,22.6)],STEEL,4 if False else 24,1.15,.62,4)
    ob(c,(-18.5+k*.9,-7.4-k*.6,.24),(0,math.pi/2,.02+k*.025))
# --- 나무 상판
def pbr(name,scale):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; tc=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3
    t.links.new(tc.outputs['Object'],mp.inputs['Vector'])
    def im(s,cs):
        n=t.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(TEX+name+s+'.jpg'); n.image.colorspace_settings.name=cs; t.links.new(mp.outputs[0],n.inputs[0]); return n
    d=im('_diff','sRGB'); g=t.nodes.new('ShaderNodeHueSaturation'); g.inputs['Value'].default_value=1.25; g.inputs['Saturation'].default_value=.78; t.links.new(d.outputs[0],g.inputs['Color']); t.links.new(g.outputs[0],b.inputs['Base Color'])
    t.links.new(im('_rough','Non-Color').outputs[0],b.inputs['Roughness']); nm=t.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.8; t.links.new(im('_nor_gl','Non-Color').outputs[0],nm.inputs['Color']); t.links.new(nm.outputs[0],b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value=.25; b.inputs['Coat Roughness'].default_value=.18
    return m
tb=boxd('table',150,62,4,pbr('wood_table_001',1/70)); 
uv=None; bev(ob(tb,(0,6,-2)),.4)
# --- 가격표: 나무 받침 + 아크릴 속 종이
OAK=bump(mat('oak',(.32,.17,.075),.45),1.2,.15,.03,.25); PAPER=mat('paper',(.88,.85,.77),.8); INK=mat('ink',(.03,.025,.02),.6); RED=mat('red',(.62,.03,.02),.6)
ACR=mat('acryl',(1,1,1),.02,Transmission_Weight=1,IOR=1.2)
tag=link(bpy.data.objects.new('tag',None)); tag.location=(-19.6,10.4,0); tag.rotation_euler=(0,0,.10)
bev(ob(boxd('base',9.6,2.6,1.1,OAK),(0,0,.55),parent=tag),.18)
card=link(bpy.data.objects.new('card',None)); card.parent=tag; card.location=(0,0,1.0); card.rotation_euler=(-.10,0,0)
ob(boxd('paper',8.6,.04,6.2,PAPER),(0,0,3.1),parent=card)
FT=bpy.data.fonts.load(os.environ.get('JILJU') or os.path.join(H,'Jilju.ttf'))   # 질주체 woff2를 ttf로 푼 것
def text(s,size,loc,m,par,rot=(math.pi/2,0,0),ext=.004,align='CENTER'):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=FT; c.size=size; c.align_x=align; c.align_y='CENTER'; c.extrude=ext; c.materials.append(m); return ob(c,loc,rot,par)
text('김밥 한 줄',1.75,(0,-.035,4.55),INK,card); text('3,923원',2.65,(0,-.035,2.0),RED,card)
# --- 반도체: 초록 기판 + 실리콘 + 금 단자
chip=link(bpy.data.objects.new('chip',None)); chip.location=(7.6,-8.6,0); chip.rotation_euler=(0,0,-.28)
SUB=bump(mat('substrate',(.006,.07,.045),.35,Coat_Weight=.8,Coat_Roughness=.12),30,.05,.004); GOLD=mat('gold',(1.0,.66,.22),.2,Metallic=1)
bev(ob(boxd('sub',2.0,2.0,.13,SUB),(0,0,.085),parent=chip),.02)
SI=mat('silicon',(.10,.115,.16),.24,Metallic=.85,Coat_Weight=.5,Coat_Roughness=.03)
t=SI.node_tree; b=t.nodes['Principled BSDF']; tc=t.nodes.new('ShaderNodeTexCoord'); br=t.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=7; br.inputs['Mortar Size'].default_value=.012
br.inputs['Color1'].default_value=(.10,.22,.50,1); br.inputs['Color2'].default_value=(.42,.20,.52,1); br.inputs['Mortar'].default_value=(.95,.72,.35,1); br.offset=0
b2=t.nodes.new('ShaderNodeTexBrick'); b2.inputs['Scale'].default_value=46; b2.inputs['Mortar Size'].default_value=.01; b2.offset=.5; b2.inputs['Color1'].default_value=(.75,.75,.75,1); b2.inputs['Color2'].default_value=(1.25,1.25,1.25,1); b2.inputs['Mortar'].default_value=(.3,.3,.3,1)
mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
t.links.new(tc.outputs['Object'],br.inputs['Vector']); t.links.new(tc.outputs['Object'],b2.inputs['Vector']); t.links.new(br.outputs[0],mx.inputs[6]); t.links.new(b2.outputs[0],mx.inputs[7]); t.links.new(mx.outputs[2],b.inputs['Base Color'])
bev(ob(boxd('die',1.32,1.32,.09,SI),(0,0,.195),parent=chip),.008,2)
pad=boxd('pad',.055,.13,.012,GOLD)
for i in range(18):
    p=-.87+i*1.74/17
    for q,r in (((p,-.91),0),((p,.91),0),((-.91,p),math.pi/2),((.91,p),math.pi/2)): ob(pad,(*q,.155),(0,0,r),chip)
cap=boxd('cap',.09,.05,.05,mat('cap',(.32,.24,.16),.4)); cape=boxd('cape',.022,.054,.054,STEEL)
for i in range(9):
    p=-.6+i*1.2/8
    for q,r in (((p,-.755),0),((p,.755),0),((-.755,p),math.pi/2),((.755,p),math.pi/2)):
        e=link(bpy.data.objects.new('c',None)); e.parent=chip; e.location=(*q,.176); e.rotation_euler=(0,0,r); ob(cap,parent=e); ob(cape,(-.045,0,0),parent=e); ob(cape,(.045,0,0),parent=e)
# --- 창틀과 바깥 도시(왼쪽 공장=차갑게 밝다, 오른쪽 골목=어둡고 드문드문)
FR=mat('frame',(.035,.028,.024),.4)
for x in (-62,-6,58): ob(boxd('mull',3.2,3,120,FR),(x,42,56))
ob(boxd('sill',150,8,3,FR),(0,40,-.5))
def em(c,s):
    m=bpy.data.materials.new('em'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s; o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); return m
BLD=mat('bld',(.015,.018,.025),.8); COLD=[em((.55,.78,1),k) for k in (1.6,2.8,4.5)]; WARM=[em((1,.55,.22),k) for k in (4,7,11)]; REDL=em((1,.06,.04),40); SIGN=[em(c,12) for c in ((1,.12,.10),(.15,1,.45),(1,.75,.15))]
DZ=-620
for b0 in range(7):
    x=-1750+b0*262; y=2300+(b0%3)*160; hgt=(760,700,860,720,800,640,560)[b0]; ob(boxd('fab',250,200,hgt,BLD),(x,y,hgt/2+DZ))
    for r in range(int(hgt/34)):
        cc=random.choice(COLD)
        for c in range(11):
            if random.random()<.9: ob(boxd('w',12,2,9,cc if random.random()<.7 else random.choice(COLD)),(x-108+c*21.6,y-103,DZ+20+r*34))
    ob(boxd('r',9,9,9,REDL),(x+110,y-90,hgt+DZ+8))
for b0 in range(16):
    x=60+b0*105; y=1750+random.uniform(-250,350); hgt=random.uniform(330,640); ob(boxd('shop',96,110,hgt,BLD),(x,y,hgt/2+DZ))
    for r in range(int(hgt/36)):
        for c in range(4):
            if random.random()<.13: ob(boxd('w',11,2,12,random.choice(WARM)),(x-34+c*22,y-58,DZ+18+r*36))
    if b0%4==1: ob(boxd('s',9,2,34,random.choice(SIGN)),(x-40,y-60,DZ+230+random.uniform(-50,90)))
for i in range(16): ob(boxd('lamp',8,8,5,WARM[2]),(90+i*95,1350+(i%4)*120,-330-(i%3)*26))
# --- 조명
def area(loc,tgt,size,e,c,sy=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.color=c; l.size=size; l.shape='RECTANGLE'; l.size_y=sy or size; o=ob(l,loc); o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; return o
area((-20,-34,40),(-1,1,2),20,42000,(1,.86,.68)); area((14,20,52),(0,2,0),24,30000,(1,.76,.50)); area((-58,34,30),(-4,0,2),30,30000,(.50,.72,1)); area((40,-30,22),(2,0,1),44,6000,(1,.86,.72)); area((5.6,-1.0,9.5),(7.6,-8.6,0),5,900,(.8,.9,1))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.012,.02,.045,1); bg.inputs[1].default_value=1
# --- 카메라
cam=bpy.data.cameras.new('cam'); co=ob(cam); sc.camera=co; cam.clip_end=9000; cam.dof.use_dof=True; cam.sensor_width=36
if shot=='wide': co.location=(4.5,-43,17.5); tgt=Vector((-.5,1.0,3.0)); cam.lens=43; foc=Vector((0,-2.2,2)); cam.dof.aperture_fstop=.11
else: co.location=(9.9,-16.2,4.9); tgt=Vector((7.0,-8.0,.75)); cam.lens=44; foc=Vector((7.6,-8.9,.22)); cam.dof.aperture_fstop=.2
q=(tgt-co.location).to_track_quat('-Z','Y'); co.rotation_euler=q.to_euler(); cam.dof.focus_distance=(foc-co.location).dot(q@Vector((0,0,-1)))
# --- 렌더
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device=gpu(); cy.samples=SP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02; cy.use_denoising=True; cy.max_bounces=8; cy.sample_clamp_indirect=6; cy.caustics_reflective=False; cy.caustics_refractive=False
sc.render.resolution_x=W; sc.render.resolution_y=W*9//16; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - High Contrast'; sc.view_settings.exposure=.15
sc.render.image_settings.file_format='PNG'; sc.render.filepath=OUT
if BLEND: bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=BLEND,compress=True)
print('objects',len(bpy.data.objects),'tris',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'))
bpy.ops.render.render(write_still=True)
