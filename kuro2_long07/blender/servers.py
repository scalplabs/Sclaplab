# 1번 장면: AI 데이터센터 복도(a01~a02)와 정비 카트 위 AI 보드(a03).  단위 = 1m
# python servers.py <aisle|board> <가로px> <샘플> <출력폴더> [프레임]
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
shot,W,SP,DIR,ONE=args(); sc=reset(11)
BLK=wear(mat('rack_black',(.055,.058,.066),.40,Metallic=.3),4,.2); DARK=mat('dark',(.006,.006,.007),.6); GREY=wear(mat('bezel',(.20,.21,.235),.36,Metallic=.6),6,.15); SIL=mat('steel',(.55,.56,.58),.3,Metallic=1); BAY=mat('bay',(.105,.11,.125),.42,Metallic=.4)
GRN=glow('led_green',(.08,1,.25),9,1); BLU=glow('led_blue',(.10,.45,1),10,.5); AMB=glow('led_amber',(1,.45,.05),8,1.6); PORT=mat('port',(.01,.01,.012),.3)
CABS=[mat('cab%d'%i,c,.45) for i,c in enumerate([(.02,.14,.55),(.75,.42,.02),(.02,.35,.33),(.5,.5,.5)])]
U=.0445; RW,RD,RH=.60,1.10,2.05   # 랙 폭, 깊이, 높이 (실제 42U 랙)
def rack(kind):
    c=bpy.data.collections.new('rack%d'%kind); b=Bag(); R=random.Random(kind*13+5)
    for x in (-1,1):
        b.box(x*(RW/2-.02),-RD/2+.02,RH/2,.04,.04,RH,BLK); b.box(x*(RW/2-.02),RD/2-.02,RH/2,.04,.04,RH,BLK); b.box(x*(RW/2-.006),0,RH/2,.008,RD-.09,RH-.1,BLK)
        b.box(x*(RW/2-.052),-RD/2+.05,RH/2,.02,.008,RH-.14,GREY)
    b.box(0,0,RH-.025,RW-.085,RD,.05,BLK); b.box(0,0,.03,RW-.085,RD,.06,BLK); b.box(0,.05,RH/2,RW-.13,RD-.28,RH-.16,DARK)
    fy=-RD/2+.055; w=.445; z=.09; cables=[]
    plan={0:['gpu','gpu','gpu','sw','one','gpu','two'],1:['two']*8+['sw','one','one','sw']+['two']*5,2:['gpu','two','two','gpu','sw','sw','gpu','one','two','two'],3:['one']*9+['two']*4+['sw','blank']+['two']*4+['one']*5}[kind]
    for p in plan*2:
        h={'gpu':8,'two':2,'one':1,'sw':1,'blank':2}[p]*U
        if z+h>RH-.07: break
        zc=z+h/2; b.box(0,fy+.03,zc,w,.06,h-.003,GREY if p in('gpu','sw') else BLK)
        f=fy-.001
        if p=='two':
            for r in range(2):
                for i in range(12): x=-.195+i*.0335; b.box(x,f-.004,zc+(r-.5)*U*.93,.030,.012,U*.80,BAY); b.box(x-.010,f-.0115,zc+(r-.5)*U*.93,.004,.004,U*.62,SIL); b.box(x+.010,f-.0110,zc+(r-.5)*U*.93-.012,.0035,.003,.0035,GRN if R.random()<.8 else BLU)
        elif p=='one':
            for i in range(26): b.box(-.17+i*.0125,f-.002,zc,.007,.006,U*.62,DARK)
            b.box(.185,f-.003,zc,.012,.006,.012,BLU); b.box(.205,f-.003,zc,.005,.006,.005,GRN)
        elif p=='sw':
            for r in range(2):
                for i in range(24):
                    x=-.195+i*.0158; zz=zc+(r-.5)*.017; b.box(x,f-.002,zz,.0125,.006,.0125,PORT); b.box(x,f-.0052,zz+.0082*(1 if r else -1),.006,.003,.002,GRN if R.random()<.75 else AMB)
                    if R.random()<.45: cables.append((x,f,zz))
        elif p=='gpu':
            for r in range(2):
                for i in range(4):
                    x=-.160+i*.1065; zz=zc+.045+(r-.5)*.115; b.cyl(x,f-.004,zz,.050,.012,BAY,20,'y'); b.cyl(x,f-.012,zz,.044,.006,DARK,20,'y'); b.cyl(x,f-.017,zz,.013,.006,GREY,12,'y')
                    for a in range(3): b.box(x,f-.0195,zz+(a-1)*.022,.092,.002,.0022,SIL)
            for i in range(8): b.box(-.19+i*.0545,f-.004,zc-.135,.050,.012,.040,BAY); b.box(-.19+i*.0545+.018,f-.0115,zc-.145,.004,.003,.004,GRN)
            b.box(0,f-.004,zc+.158,.43,.008,.004,BLU)
        for s in (-1,1): b.box(s*(w/2-.004),f-.007,zc,.006,.014,h*.7,SIL)
        z+=h
    bev(ob(b.mesh('rack%d'%kind),col=c),.0012,1)
    side=RW/2-.040
    for k,(x,y,zz) in enumerate(cables):
        s=1 if x>0 else -1; sag=R.uniform(.02,.06); e=min(RH-.05,zz+R.uniform(.25,.7))
        ob(tube([(x,y-.004,zz),(x+s*.012,y-.040,zz-sag*.5),(s*(side-.030),y-.045,zz-sag*.2),(s*side,y-.030,zz+.09),(s*side,y-.022,e)],.0024,CABS[(k//7)%4]),col=c)
    return c
RK=[rack(k) for k in range(4)]
N=90; AX=.60   # 랙 90줄(54m), 통로 반폭 0.6m
def inst(c,loc,rz=0): e=ob(None,loc,(0,0,rz),name='i'); e.instance_type='COLLECTION'; e.instance_collection=c; return e
R=random.Random(3); last=[None,None]
for i in range(N):
    for s,k in ((-1,0),(1,1)):
        c=R.choice([q for q in RK if q is not last[k]]); last[k]=c
        inst(c,(s*(AX+RD/2),i*(RW+.004),0),math.pi/2 if s<0 else -math.pi/2)
L=N*(RW+.004)
# 바닥: 60cm 판을 한 장씩 (판 사이 틈 3mm)
TILE=wear(mat('tile',(.50,.52,.55),.24,Coat_Weight=.3,Coat_Roughness=.12),2.2,.05,.07); GAP=mat('gap',(.05,.05,.055),.8)
PERF=mat('perf',(.50,.52,.55),.35); t=PERF.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeTexCoord'); vo=t.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Randomness'].default_value=0; vo.inputs['Scale'].default_value=36; vo.voronoi_dimensions='2D'; r=t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.26; r.inputs[2].default_value=.31; mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(.012,.012,.014,1); mx.inputs[7].default_value=(.50,.52,.55,1)
t.links.new(g.outputs['Object'],vo.inputs['Vector']); t.links.new(vo.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],mx.inputs[0]); t.links.new(mx.outputs[2],b.inputs['Base Color'])
def one(w,d,h,m,n): q=Bag(); q.box(0,0,0,w,d,h,m); return q.mesh(n)
tl=one(.597,.597,.03,TILE,'tile'); pf=one(.597,.597,.03,PERF,'perf')
for i in range(-6,N+1):
    for s in (-1,1): bev(ob(pf if (i%3==1 and s>0) or (i%3==2 and s<0) else tl,(s*.3,i*.604+.3,-.015)),.0015,1)
ob(one(5,L+12,.02,GAP,'under'),(0,L/2-2,-.06))
# 천장, 조명, 케이블 트레이
CEIL=mat('ceil',(.10,.105,.115),.8); LAMP=glow('lamp',(.86,.93,1),20)
ob(one(5,L+12,.05,CEIL,'ceil'),(0,L/2-2,3.05))
q=Bag()
for s in (-1,1):
    x=s*1.0
    for e in (-.15,.15): q.box(x+e,L/2-2,2.42,.012,L+8,.07,SIL)
    for i in range(int((L+8)/.3)): q.box(x,-6+i*.3,2.392,.29,.02,.012,SIL)
    for i in range(int((L+8)/2.4)):
        for e in (-.17,.17): q.cyl(x+e,-5.5+i*2.4,2.715,.004,.62,SIL,8)
ob(q.mesh('tray'))
for s in (-1,1):
    for k in range(15):
        rr=random.uniform(.004,.008); x0=s*1.0+random.uniform(-.12,.12); zz=2.404+rr+random.choice([0,0,.012,.024]); ob(tube([(x0+random.uniform(-.012,.012),y,zz+random.uniform(0,.004)) for y in [-6+j*3 for j in range(int(L/3)+4)]],rr,random.choice(CABS[:2]+[DARK,CABS[1]])))
lm=one(.10,1.9,.03,LAMP,'lamp'); lf=one(.15,1.96,.05,GREY,'lampframe')
for i in range(int(L/2.4)+3): ob(lf,(0,-5+i*2.4,2.995)); ob(lm,(0,-5+i*2.4,2.962))
# 끝: 유리 창 있는 문
q=Bag(); WL=mat('wall',(.22,.23,.25),.7); q.box(0,L+.2,1.5,5,.1,3.1,WL); q.box(0,L+.12,1.05,1.1,.05,2.1,GREY); q.box(0,L+.09,1.05,.008,.02,2.08,DARK)
for s in (-1,1): q.box(s*.27,L+.09,1.45,.22,.02,.6,LAMP); q.box(s*.06,L+.06,1.05,.02,.04,.3,SIL)
ob(q.mesh('end')); q=Bag(); q.box(0,-6.5,1.5,5,.1,3.1,WL); ob(q.mesh('back'))
world((.10,.14,.20),.6)
# 정비 카트 + AI 보드: 복도 14m 지점 오른쪽
CY=14.0; CX=.27; TOPZ=.86
cart=ob(None,(CX,CY,0),(0,0,.0),name='cart'); q=Bag()
for z in (.22,.55,TOPZ-.02): q.box(0,0,z,.46,.72,.02,GREY)
for x in (-.215,.215):
    for y in (-.345,.345): q.box(x,y,.46,.025,.025,.78,SIL); q.cyl(x*.95,y*.95,.035,.035,.022,DARK,20,'x'); q.box(x*.95,y*.95,.075,.03,.03,.02,SIL)
q.box(0,.375,.93,.46,.02,.02,SIL); [q.box(x,.375,.89,.02,.02,.08,SIL) for x in (-.215,.215)]
q.box(-.06,.05,.60,.22,.32,.08,BLK); q.box(.02,-.10,.27,.34,.40,.08,mat('box',(.42,.28,.15),.8))
bev(ob(q.mesh('cart'),parent=cart),.002,2)
MATT=wear(mat('esd',(.02,.10,.22),.75),20,.12); bev(ob(one(.40,.56,.004,MATT,'esd'),(0,-.03,TOPZ-.008),parent=cart),.001,1)
bd=ob(None,(0,-.04,TOPZ-.006+.004),(0,0,.10),cart,name='board')   # 보드 바닥이 매트 위 4mm(받침 나사)
PCB=mat('pcb',(.008,.022,.016),.38,Coat_Weight=.6,Coat_Roughness=.15); t=PCB.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeTexCoord'); br=t.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=60; br.inputs['Mortar Size'].default_value=.035; br.inputs['Color1'].default_value=(.007,.020,.015,1); br.inputs['Color2'].default_value=(.010,.030,.021,1); br.inputs['Mortar'].default_value=(.022,.060,.040,1); t.links.new(g.outputs['Object'],br.inputs['Vector']); t.links.new(br.outputs[0],b.inputs['Base Color'])
GOLD=mat('gold',(1,.66,.22),.22,Metallic=1); SUBS=mat('subs',(.012,.075,.05),.35,Coat_Weight=.5); RING=wear(mat('ring',(.42,.43,.45),.35,Metallic=1),40,.08); CAPM=mat('cap',(.30,.22,.15),.4); IND=wear(mat('ind',(.07,.07,.075),.55),50,.15); WHT=mat('white',(.75,.75,.72),.6)
def die(name,c1,c2,sx,rough=.14):
    m=mat(name,c1,rough,Metallic=.85,Coat_Weight=.6,Coat_Roughness=.03); t=m.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeTexCoord'); br=t.nodes.new('ShaderNodeTexBrick'); br.offset=0; br.inputs['Scale'].default_value=sx; br.inputs['Mortar Size'].default_value=.012; br.inputs['Color1'].default_value=(*c1,1); br.inputs['Color2'].default_value=(*c2,1); br.inputs['Mortar'].default_value=(.30,.27,.22,1); t.links.new(g.outputs['Object'],br.inputs['Vector']); t.links.new(br.outputs[0],b.inputs['Base Color']); return m
GPUD=die('gpu_die',(.16,.17,.20),(.20,.19,.23),420); HBM=die('hbm',(.045,.05,.065),(.05,.055,.075),900,.10); SIDE=mat('hbm_side',(.20,.21,.24),.3,Metallic=.7)
BZ=.0024; q=Bag(); q.box(0,0,BZ/2,.150,.230,BZ,PCB); bev(ob(q.mesh('pcb'),parent=bd),.0006,2)
q=Bag(); top=BZ; PY=.030
q.box(0,PY,top+.0014,.078,.078,.0026,SUBS)
for x,y,w,d in ((0,.0355,.078,.007),(0,-.0355,.078,.007),(.0355,0,.007,.064),(-.0355,0,.007,.064)): q.box(x,PY+y,top+.0037,w,d,.0018,RING)
z=top+.0027; q.box(0,PY,z+.0002,.058,.058,.0004,DARK)
q.box(0,PY,z+.0004+.0005,.0265,.050,.0010,GPUD)
for s in (-1,1):
    for i in range(4):
        x=s*.0205; y=PY-.0190+i*.01267
        for l in range(8): q.box(x,y,z+.0004+.00006+l*.000105,.0108-(l%2)*.00025,.0114-(l%2)*.00025,.000100,SIDE if l<7 else HBM)
        q.box(x,y,z+.0004+.00006+8*.000105+.00002,.0108,.0114,.00012,HBM)
for a in range(4):
    for i in range(16):
        p=-.026+i*.0035; x,y=((p,.0299),(p,-.0299),(.0304,p),(-.0304,p))[a]; dx,dy=((.0008,.0014),(.0008,.0014),(.0014,.0008),(.0014,.0008))[a]; q.box(x,PY+y,z+.0004,dx,dy,.0007,CAPM)
for s in (-1,1):   # 전원부
    for i in range(12):
        y=-.052+i*.0148+.006
        if abs(y-PY)<.055 or 1: q.box(s*.0545,y,top+.0026,.0100,.0105,.0052,IND); q.box(s*.0655,y,top+.0008,.0060,.0060,.0016,DARK); q.cyl(s*.0715,y,top+.0010,.0014,.0020,CAPM,10)
for i in range(3): q.box(-.044+i*.044,-.082,top+.0030,.036,.018,.0060,DARK); [q.box(-.044+i*.044-.015+j*.0033,-.082+e,top+.0062,.0014,.0050,.0006,GOLD) for j in range(10) for e in (-.0045,.0045)]
for i in range(40): q.box(random.uniform(-.040,.040),random.uniform(-.066,-.018),top+.0004,.0016,.0008,.0008,random.choice([CAPM,DARK]))
for i in range(5): q.box(-.030+i*.015,.090,top+.0007,.007,.007,.0014,DARK)
for x in (-.068,.068):
    for y in (-.108,.108): q.cyl(x,y,top+.0008,.0032,.0016,SIL,20); q.cyl(x,y,-.0018,.0025,.0036,SIL,12)
bev(ob(q.mesh('parts'),parent=bd),.00012,1)
# 떼어 놓은 방열판과 드라이버 (정비 중이라는 뜻)
q=Bag(); q.box(0,0,.004,.13,.10,.008,SIL)
for i in range(30): q.box(-.0625+i*.0043,0,.033,.0009,.098,.050,SIL)
bev(ob(q.mesh('heatsink'),(-.085,.185,TOPZ-.006),(0,0,-.22),cart),.0003,1)
q=Bag(); q.cyl(0,0,.012,.0115,.095,mat('grip',(.55,.05,.02),.45),20,'x'); q.cyl(.085,0,.012,.0028,.080,SIL,12,'x'); ob(q.mesh('driver'),(.125,.155,TOPZ-.0063),(0,0,1.2),cart)
area((CX-.5,CY-.2,1.75),(CX,CY,TOPZ),.35,.5,7,(.85,.92,1)); area((CX+.15,CY+.7,1.5),(CX,CY,TOPZ),.30,.15,4,(1,.86,.70))
area((CX+.24,CY-.02,TOPZ+.17),(CX-.02,CY-.014,TOPZ),.34,.16,.42,(.72,.86,1)); area((CX-.26,CY-.16,TOPZ+.10),(CX-.02,CY-.014,TOPZ),.12,.05,.16,(1,.90,.78))
# --- 카메라
if shot=='aisle':   # 짐벌로 복도를 걷는다: 5초, 초속 1.3m (사람 걷는 속도)
    fn=lambda t:(lambda y:(V((-.06+.012*math.sin(y*2.1),y,1.50+.008*math.sin(y*4.2))),V((-.03,y+6,1.42)),24,V((0,y+5,1.4)),5.6))(1.0+6.5*ease(t,.10,.12)); d=5; ex=.1
else:               # 보드로 다가가며 반 바퀴: 4초
    P=V((CX,CY-.04+.030,TOPZ+.003)); M=V((-.0215,-.004,.0025))   # M = 왼쪽 메모리 줄
    def fn(t):
        e=ease(t,.2,.4); a=math.radians(mix(-62,-68,e)); r=mix(.46,.115,e); z=mix(.30,.050,e); T=V((0,.02,0)).lerp(M,e); return P+T*e+V((r*math.sin(a),-r*math.cos(a),z)),P+T,mix(40,62,e),P+V((-.012,-.01,.002)).lerp(M,e),mix(4,9,e)
    d=4; ex=.1
camera(fn,d); render(shot,W,SP,DIR,ONE,ex)
