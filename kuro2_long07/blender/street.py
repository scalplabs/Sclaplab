# z06·z07: 엔딩(손님이 문을 열고, 닫혔던 셔터가 다시 올라간다).  c17: 달리는 카메라 양옆으로 셔터가 차례로 내려간다.  c19: 상가 100칸 중 14칸의 불이 꺼진다.  단위 = 1m
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
shot,W_,SP,DIR,ONE=args(); sc=reset(17); R=random
with bpy.data.libraries.load(TEX+'props.blend') as (a,b): b.objects=a.objects
PR={o.name:o.data for o in b.objects}; FONT=bpy.data.fonts.load(os.environ.get('JILJU') or H+'/Jilju.ttf')
def text(s,size,m,ex=.012): c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=FONT; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ex; c.materials.append(m); return c
def photo(name,img,scale,val=1,sat=1,rough=.5):
    m=mat(name,(.5,.5,.5),rough); t=m.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; t.links.new(g.outputs['Object'],mp.inputs[0]); im=t.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(TEX+img); im.projection='BOX'; im.projection_blend=.2; t.links.new(mp.outputs[0],im.inputs[0]); h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=val; h.inputs['Saturation'].default_value=sat; t.links.new(im.outputs[0],h.inputs['Color']); t.links.new(h.outputs[0],b.inputs['Base Color']); return m
CON=photo('con','concrete_floor_02_diff.jpg',.3,.85,.5,.85); ASP=photo('asp','asphalt_02_diff.jpg',.3,.5,.5,.5); WOOD=photo('wood','wood_table_001_diff.jpg',.5,1.8,.7,.5)
t=ASP.node_tree; nz=t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.35; nz.inputs['Detail'].default_value=5; g=t.nodes.new('ShaderNodeNewGeometry'); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.42; mr.inputs[2].default_value=.6; mr.inputs[3].default_value=.5; mr.inputs[4].default_value=.07; t.links.new(g.outputs['Position'],nz.inputs['Vector']); t.links.new(nz.outputs[0],mr.inputs[0]); t.links.new(mr.outputs[0],t.nodes['Principled BSDF'].inputs['Roughness'])
WL=[wear(mat('w%d'%i,c,.85),.7,.15) for i,c in enumerate([(.30,.27,.22),(.21,.11,.08),(.27,.29,.30),(.36,.33,.27),(.17,.17,.18)])]; IN=[mat('in%d'%i,c,.8) for i,c in enumerate([(.62,.56,.44),(.45,.52,.50),(.60,.60,.56),(.55,.36,.24),(.50,.50,.58)])]
FRM=mat('frm',(.05,.05,.055),.4,Metallic=.6); SHU=wear(mat('shu',(.30,.31,.32),.45,Metallic=.5),1.5,.2); GLS=mat('gls',(.015,.02,.03),.08); PAP=mat('pap',(.80,.77,.68),.85); RINK=mat('rink',(.55,.012,.008),.7); LET=mat('let',(.85,.83,.78),.5); TILE=mat('tile',(.33,.32,.30),.35); GOODS=[mat('g%d'%i,c,.6) for i,c in enumerate([(.55,.08,.05),(.70,.45,.08),(.10,.30,.14),(.08,.18,.42),(.65,.62,.55),(.35,.18,.08)])]
SG=[mat('sg%d'%i,c,.4) for i,c in enumerate([(.45,.03,.02),(.03,.16,.09),(.03,.09,.30),(.50,.28,.03),(.06,.06,.07),(.28,.05,.16)])]; UW,UH,UD=6.0,3.5,5.0
NAMES=['분식','국수','빵집','꽃집','문구','세탁','미용실','철물','서점','통닭','만두','신발','약국','카페','옷수선','정육점','사진관','과일','호프','안경','떡집','반찬','우동','전파사']
def var(k):   # 가게 속 여섯 종류
    c=bpy.data.collections.new('unit%d'%k); q=Bag(); w=UW-.3; q.box(0,UD/2,.02,w,UD,.04,(TILE,WOOD)[k%2]); q.box(0,UD-.04,1.55,w,.06,3.0,IN[k%5]); q.box(0,UD/2,3.02,w,UD,.05,LET)
    for s in (-1,1): q.box(s*(w/2-.03),UD/2,1.55,.05,UD,3.0,IN[k%5])
    def P(n,x,y,deg=0,s=1,z=.045): o=ob(PR[n],(x,y,z),(0,0,math.radians(deg)),col=c); o.scale=(s,)*3
    if k in (0,3):   # 밥집
        for x in (-1.6,1.4): P('wooden_table_02',x,1.9); P('plastic_monobloc_chair_01' if k else 'painted_wooden_chair_02',x-.1,2.75,0,.85); P('metal_stool_01',x,1.25,0,.6)
        q.box(0,4.1,.55,4.4,.6,1.1,WOOD); [q.cyl(-1.7+i*.62,4.1,1.24,.16,.24,FRM,14) for i in range(5)]; [q.box(-2+i*.8,UD-.09,2.2,.6,.03,.42,PAP) for i in range(6)]
    else:            # 물건 파는 집
        for r in range(4): q.box(0,4.65,.5+r*.62,5.0,.42,.05,WOOD); [q.box(-2.35+i*.36,4.62,.5+r*.62+.03+h/2,.28,.28,h,R.choice(GOODS)) for i in range(14) for h in [R.uniform(.2,.5)] if R.random()<.9]
        q.box(-2.55,2.6,.75,.45,2.6,.05,WOOD); [q.box(-2.55,1.5+i*.36,.78+.12,.3,.26,.24,R.choice(GOODS)) for i in range(7)]; q.box(1.7,2.7,.5,1.6,.55,1.0,WOOD); P('CashRegister_01' if 'CashRegister_01' in PR else 'cardboard_box_01',1.7,2.7,0,.5,1.02)
        if k in (1,4): P('potted_plant_02',.2,1.2); P('potted_plant_01',-1.2,1.3)
        else: P('cardboard_box_01',.1,1.4,20); P('cardboard_box_01',.15,1.42,-10,1,.39)
    ob(q.mesh('in'),col=c); return c
UN=[var(k) for k in range(6)]; DOOR=[]; LIVE=[]
q=Bag(); q.box(0,-.05,0,UW-.42,.05,3.05,SHU); [q.box(0,-.085,-1.42+i*.15,UW-.42,.03,.05,SHU) for i in range(20)]; SHM=q.mesh('shutter'); q=Bag(); q.box(0,0,0,1.5,.012,.62,PAP); PAM=q.mesh('pap'); RENT=text('임대',.46,RINK,.002); NT=[text(n,.62,LET) for n in NAMES]; GRYL=glow('off',(.02,.02,.024),1)
def unit(par,x,y,z,k,close=None,D=11,paper=False,reopen=None,door=False):   # close = 셔터가 내려오는 프레임
    e=ob(None,(x,y,z),parent=par); i=ob(None,parent=e); i.instance_type='COLLECTION'; i.instance_collection=UN[k%6]
    q=Bag(); q.box(0,-.22,3.34,UW-.12,.34,.62,SG[R.randrange(6)]); [q.box(s*(UW/2-.13),.0,1.55,.24,.34,3.1,FRM) for s in (-1,1)]; ob(q.mesh('sign'),parent=e); ob(R.choice(NT),(0,-.40,3.34),(math.pi/2,0,0),e)
    if door:   # 미닫이문이 있는 가게 (엔딩)
        q=Bag(); [q.box(dx,.10,1.55,.07,.07,3.0,FRM) for dx in (-1.35,0,1.40)]; q.box(-1.45,.10,.95,2.6,.05,.05,FRM); q.box(0,.10,2.38,UW-.4,.06,.07,FRM); ob(q.mesh('gl'),parent=e)
        q=Bag(); [q.box(dx,-.02,1.18,.07,.05,2.30,WOOD) for dx in (-.66,.66)]; [q.box(0,-.02,zz,1.30,.05,.09,WOOD) for zz in (.08,1.05,2.29)]; e['door']=1; DOOR.append(ob(q.mesh('door'),(.70,0,0),parent=e))
    elif close is None or close>0:
        q=Bag(); [q.box(dx,.10,1.55,.07,.07,3.0,FRM) for dx in (-1.35,0,1.35)]; q.box(0,.10,.95,UW-.4,.05,.05,FRM); ob(q.mesh('gl'),parent=e)
    l=bpy.data.lights.new('u','AREA'); l.shape='RECTANGLE'; l.size=4.6; l.size_y=3.4; l.energy=190; l.color=R.choice(((1,.76,.48),(1,.82,.60),(.92,.95,1))); lo=ob(l,(0,2.2,2.95),parent=e); lo.visible_camera=False
    if door: LIVE.append(l)
    if reopen is not None:   # 닫혀 있던 셔터가 올라가고 불이 켜진다
        s=ob(SHM,(0,0,1.56),parent=e)
        for f_ in range(reopen-1,reopen+20): k_=sm(min(1,max(0,(f_-reopen)/17))); s.location.z=mix(1.56,4.72,k_); s.keyframe_insert('location',frame=f_)
        for f_,v in ((reopen,0),(reopen+3,.0),(reopen+6,1)): l.energy=230*v; l.keyframe_insert('energy',frame=f_)
    if close is not None:
        s=ob(SHM,(0,0,4.72),parent=e); f=bpy.data.objects
        if paper or R.random()<.4: ob(PAM,(R.uniform(-1,1),-.12,-.1),(0,R.uniform(-.05,.05),0),s); ob(RENT,(s.children[0].location.x,-.13,-.1),(math.pi/2,0,0),s)
        for f_ in range(close-1,close+D+3): k_=min(1,max(0,(f_-close)/D)); k2=k_*k_*(1.6-.6*k_); s.location.z=mix(4.72,1.56,k2)+(.06*math.sin(math.pi*(f_-close-D)/2) if D<f_-close<D+2 else 0); s.keyframe_insert('location',frame=f_)
        for f_,v in ((close+D-5,1),(close+D+1,0)): l.energy=190*v; l.keyframe_insert('energy',frame=f_)
    return e
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; tt=w.node_tree; bg=tt.nodes['Background']; en=tt.nodes.new('ShaderNodeTexEnvironment'); en.image=bpy.data.images.load(TEX+'kloppenheim_06_puresky.hdr'); tn=tt.nodes.new('ShaderNodeMix'); tn.data_type='RGBA'; tn.blend_type='MULTIPLY'; tn.inputs[0].default_value=1; tn.inputs[7].default_value=(.42,.56,1,1); tt.links.new(en.outputs[0],tn.inputs[6]); tt.links.new(tn.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.38
WW=[glow('ww%d'%i,c,s) for i,(c,s) in enumerate((((1,.74,.44),1.4),((.8,.9,1),1.0)))]
END=shot in ('z06','z07')
if shot=='c17' or END:
    NS=24; HWID=5.2; q=Bag(); q.box(0,70,-.12,60,260,.24,ASP); [q.box(s*(HWID-.75),70,.06,1.5,220,.12,CON) for s in (-1,1)]; [q.box(0,-6+i*8,.004,.13,3,.01,LET) for i in range(20)]; ob(q.mesh('road'))
    cy=lambda f:-9+92*ease(min(1,max(0,f/107)),.2,.42)
    zy=lambda f:mix(101.0,44,ease(min(1,f/167),.22,.4)**1.15)   # z07 카메라의 y
    opn=lambda y:(26+int(y-104)) if y>=100 else next((f for f in range(168) if zy(f)<y-11),190)+3   # 화면에 들어온 뒤 눈앞에서 올라간다
    for s in (-1,1):
        rt=ob(None,(s*HWID,0,.12),(0,0,-s*math.pi/2))
        for i in range(NS):
            y=i*(UW+.12); fr=next((f for f in range(0,130) if cy(f)+16+f*.5>y),200)+R.randrange(-3,4); live=(s==1 and i==17)
            if END: unit(rt,s*-y if s==1 else y,0,0,0 if live else R.randrange(6),None if live or shot=='z07' else -30,reopen=opn(y)+R.randrange(0,8) if shot=='z07' and not live else None,door=live)
            else: unit(rt,s*-y if s==1 else y,0,0,R.randrange(6),None if live else max(2,fr))
            q=Bag(); h=R.choice((3.2,6.4,6.4,9.6)); X=(s*-y if s==1 else y); m=R.choice(WL); q.box(X,UD/2,3.75+h/2,UW+.1,UD+.6,h,m); q.box(X,UD/2,3.75+h+.15,UW+.22,UD+.8,.3,FRM); q.box(X,UD+.2,1.7,UW,.3,3.7,m); q.box(X+UW/2+.06,.30,1.8,.20,.5,3.6,FRM)   # 가게 사이 틈을 막는 기둥
            for f in range(int(h/3.2)): [q.box(X-1.7+c*1.7,-.32,5.35+f*3.2,1.15,.06,1.45,WW[0] if R.random()<.16 else GLS) for c in range(3)]
            ob(q.mesh('up'),parent=rt)
    q=Bag(); q.box(0,166,17,46,16,34,WL[2]); q.box(0,166,34.3,46.6,16.6,.6,FRM); [q.box(-20+c*3.6,157.95,3+f*3.4,2.2,.06,1.7,WW[0] if R.random()<.22 else GLS) for f in range(9) for c in range(12)]; ob(q.mesh('end'))
    q=Bag(); HD=glow('hd',(1,.80,.55),30)
    for i in range(9):
        for s in (-1,1): y=4+i*17+(8 if s>0 else 0); q.cyl(s*(HWID-1.25),y,2.8,.06,5.5,FRM,12); q.box(s*(HWID-1.55),y,5.5,.8,.2,.1,HD); l=bpy.data.lights.new('s','SPOT'); l.energy=720; l.color=(1,.70,.40); l.spot_size=2.2; l.spot_blend=.8; l.shadow_soft_size=.15; ob(l,(s*(HWID-1.6),y,5.4))
    ob(q.mesh('lamps'))
    def c17(t): f=t*107; y=cy(f); return V((.35*math.sin(f*.03),y,2.0)),V((0,y+20,2.75)),24,V((0,y+12,2)),8
    def z06(t): e=ease(t,.2,.45); return V((mix(-3.3,-1.5,e),mix(100.2,101.4,e),mix(1.75,1.62,e))),V((5.2,mix(103.9,103.7,e),mix(1.75,1.60,e))),mix(26,31,e),V((4.6,103.6,1.4)),4
    def z07(t): e=ease(t,.22,.4); return V((mix(-2.4,-.2,e),mix(101.0,44,e**1.15),mix(1.9,5.6,e**1.3))),V((mix(5.2,.2,e**.6),mix(104,100,e),mix(1.7,3.6,e))),mix(28,23,e),V((3,104,1.5)),8
    if END:
        lv=LIVE[0]; dr=DOOR[0]; [f_ for f_ in [setattr(c_,'data',c_.data) for c_ in []]]
        q=Bag(); q.box(0,-.36,3.34,2.2,.03,.60,SG[0]); g_=dr.parent; ob(q.mesh('sg'),parent=g_)
        for c_ in list(g_.children):
            if c_.type=='FONT': c_.data=text('김밥',.62,glow('lt',(1,.93,.82),3)); c_.location=(0,-.40,3.34)
        with bpy.data.libraries.load(TEX+'people.blend') as (a,b): b.objects=[n for n in a.objects if n[:5] in ('carla','eric0')]
        P_={o.name:o.data for o in b.objects}; ow=ob(P_[sorted(k for k in P_ if k.startswith('carla'))[0]],(-1.0,3.55,.045),(0,0,.1),g_)   # 주인은 계산대 안쪽
        if shot=='z06':
            cu=ob(P_['eric0'],(.55,-.95,0),(0,0,math.pi-.05),g_)
            for f in range(-2,150,16): cu.rotation_euler=(math.radians(-.3),math.radians(.6*math.sin(f*.05)),math.pi-.05+math.radians(1.2*math.sin(f*.035))); cu.keyframe_insert('rotation_euler',frame=f)
            for f in range(0,133): c1=lambda x:sm(min(1,max(0,x))); v=mix(1,.10,c1((f-10)/38)) if f<62 else mix(.10,1.25,c1((f-66)/26)); lv.energy=230*v; lv.keyframe_insert('energy',frame=f); dr.location.x=mix(.70,-.62,c1((f-54)/26)); dr.keyframe_insert('location',frame=f)
        else: lv.energy=310; dr.location.x=-.62
    camera(globals()[shot],{'c17':4.5,'z06':5.5,'z07':7}[shot])
elif shot=='c16':   # 밤 상가 80칸(8층 x 10칸). 칸마다 사람이 서 있고, 그중 10칸(12.5%)이 빨갛게 바뀐다
    BW,NR,NC=5.4,8,10; W10=BW*NC; q=Bag(); q.box(0,-20,-.62,300,120,1,ASP); WLT=mat('wlt',(.55,.50,.42),.85)
    for r in range(NR+1): q.box(0,2.2,r*3.7-.16,W10+.8,5.2,.3,CON)
    for c in range(NC+1): q.box(-W10/2+c*BW,2.3,NR*3.7/2-.1,.34,5.0,NR*3.7+.2,CON)
    q.box(0,4.9,NR*3.7/2,W10+.8,.3,NR*3.7+.4,WLT); q.box(0,2.2,NR*3.7+.5,W10+1.2,5.6,1.0,FRM); ob(q.mesh('grid')); cells=[(r,c) for r in range(NR) for c in range(NC)]; red=set(R.sample(cells,10)); assert len(cells)==80 and len(red)==10; print('칸',len(cells),'빨강',len(red),'=',len(red)/len(cells)*100,'%')
    with bpy.data.libraries.load(TEX+'people.blend') as (a,b): b.objects=[n for n in a.objects if n[:4] in ('carl','eric','denn')]
    PP=[o.data for o in b.objects]; SO=list(red); random.Random(6).shuffle(SO)
    for r,c in cells:
        x=-W10/2+(c+.5)*BW; z=r*3.7; o=ob(PP[R.randrange(len(PP))],(x+R.uniform(-1.1,1.1),1.5,z),(0,0,math.pi+R.uniform(-.8,.8))); o.rotation_mode='XYZ'; rz=o.rotation_euler[2]; s_=R.uniform(0,6)
        for f in range(-2,150,20): o.rotation_euler=(0,math.radians(.8*math.sin(f*.05+s_)),rz+math.radians(2.5*math.sin(f*.03+s_))); o.keyframe_insert('rotation_euler',frame=f)
        q=Bag(); q.box(x,3.6,z+.55,3.6,.6,1.1,WOOD); [q.box(x-1.5+k*.75,4.68,z+1.9,.5,.05,.5,PAP) for k in range(5)]; [q.box(x+k*(BW/2-.25),.02,z+1.75,.12,.12,3.4,FRM) for k in (-1,1)]; ob(q.mesh('c')); l=bpy.data.lights.new('u','AREA'); l.shape='RECTANGLE'; l.size=3.8; l.size_y=2.8; l.energy=95; l.color=(1,.74,.46); lo=ob(l,(x,2.6,z+3.3)); lo.visible_camera=False
        if (r,c) in red:
            f0=40+SO.index((r,c))*5
            for f in range(f0-1,f0+12): k=sm(min(1,max(0,(f-f0)/10))); l.color=(1,mix(.74,.03,k),mix(.46,.015,k)); l.energy=mix(95,120,k); l.keyframe_insert('color',frame=f); l.keyframe_insert('energy',frame=f)
    def c16(t): e=ease(t,.2,.42); return V((mix(-7,-10,e),mix(-10,-64,e),mix(11,13,e))),V((mix(-4,-1,e),0,mix(12.6,14.6,e))),mix(29,35,e),V((0,1.5,13)),8
    camera(c16,6)
elif shot=='c23':   # 식당 불이 잠깐 켜졌다 꺼지고, 카메라가 옆으로 돌면 자동차 매장이 환해진다
    q=Bag(); q.box(20,-20,-.12,160,120,.24,ASP); q.box(8,-1.9,.02,80,3.4,.16,CON); rt=ob(None,(0,0,.12))
    for i in range(-3,3): e=unit(rt,i*(UW+.12),0,0,0 if i==1 else R.randrange(6),None if i==1 else -30); q.box(i*(UW+.12),UD/2,3.75+3.2,UW+.1,UD+.6,6.4,R.choice(WL)); q.box(i*(UW+.12)+UW/2+.06,.30,1.8,.20,.5,3.6,FRM); [q.box(i*(UW+.12)-1.7+c*1.7,-.32,5.35+f*3.2,1.15,.06,1.45,WW[0] if R.random()<.18 else GLS) for f in range(2) for c in range(3)]; last=e if i==1 else (last if i>1 else None)
    LR=[o.data for o in last.children if o.type=='LIGHT'][0]
    for o in last.children:
        if o.type=='FONT': o.data=text('고깃집',.62,LET)
    for i in range(9): h=R.uniform(9,24); x=-22+i*10.5; q.box(x,19+R.uniform(0,5),h/2,9.6,9,h,R.choice(WL)); [q.box(x-3+c*2,14.2,2.6+f*3.2,1.2,.3,1.5,WW[0] if R.random()<.25 else GLS) for f in range(int(h/3.2)) for c in range(4)]
    for f in range(0,132): k=lambda a,b_:sm(min(1,max(0,(f-a)/b_))); LR.energy=330*(.12+k(10,8)*.88-k(36,14)*.97); LR.keyframe_insert('energy',frame=f)
    X=27.5; CW=17.0; WF=mat('wf',(.62,.63,.64),.10); WHW=mat('whw',(.72,.73,.74),.6); PL=glow('pl',(.90,.95,1),0); q.box(X,5.5,.10,CW,11,.08,WF); q.box(X,11,3.2,CW,.3,6.2,WHW); [q.box(X+s*CW/2,5.5,3.2,.3,11,6.2,WHW) for s in (-1,1)]; q.box(X,5.4,6.4,CW+.8,11.8,.5,FRM); q.box(X,-.35,5.75,CW+.4,.5,1.1,FRM); [q.box(X-CW/2+i*CW/5,0,2.65,.09,.14,5.1,FRM) for i in range(6)]; [q.box(X-5.6+i*5.6,y,6.1,.28,3.6,.06,PL) for i in range(3) for y in (3,8)]; ob(q.mesh('st')); tt_=ob(text('자동차',.78,glow('lt',(.9,.95,1),3)),(X,-.62,5.75),(math.pi/2,0,0))
    em=PL.node_tree.nodes['Emission'].inputs[1]; al=[area((X-4+i*8,4.5,6.0),(X-4+i*8,4.5,0),7,7,0,(.92,.96,1)) for i in range(2)]; al+= [area((X,-1.5,5.0),(X,4,1),14,1.2,0,(.92,.96,1))]
    for l_ in al: l_.visible_camera=False
    for f in range(0,132): k=sm(min(1,max(0,(f-62)/22))); em.default_value=.15+16*k; em.keyframe_insert('default_value',frame=f); [(setattr(l_.data,'energy',14+m*k),l_.data.keyframe_insert('energy',frame=f)) for l_,m in zip(al,(900,900,380))]
    import bmesh
    def car(x,y,rz,col_):   # 옆모습을 여러 단면으로 이어 만든 승용차
        pr=[(-2.30,.42,.62,.80),(-2.26,.30,.86,.84),(-1.95,.24,.98,.88),(-1.2,.22,1.02,.90),(-.45,.22,.98,.91),(.6,.22,.96,.91),(1.45,.22,.90,.90),(2.0,.24,.80,.86),(2.28,.30,.68,.78),(2.34,.38,.56,.68)]; N=20; bm=bmesh.new(); rows=[]
        for px,z0,z1,w_ in pr: rows.append([bm.verts.new((px,w_*(abs(math.cos(a))**.38)*(1 if math.cos(a)>0 else -1),(z0+z1)/2+(z1-z0)/2*(abs(math.sin(a))**.55)*(1 if math.sin(a)>0 else -1))) for a in [2*math.pi*k/N for k in range(N)]])
        for a,b_ in zip(rows,rows[1:]): [bm.faces.new((a[k],a[(k+1)%N],b_[(k+1)%N],b_[k])) for k in range(N)]
        bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1]); d=bpy.data.meshes.new('body'); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(d); bm.free(); d.materials.append(col_); d.polygons.foreach_set('use_smooth',[True]*len(d.polygons)); e=ob(None,(x,y,.16),(0,0,rz)); o=ob(d,parent=e); s=o.modifiers.new('s','SUBSURF'); s.levels=1; s.render_levels=2
        bm=bmesh.new(); rows=[]
        for px,z,w_ in ((-1.95,.94,.74),(-1.15,1.40,.62),(-.15,1.47,.62),(.45,1.42,.60),(1.30,.93,.74)): rows.append([bm.verts.new((px,w_*c_,zz)) for c_,zz in ((-1.12,.88),(-1.0,mix(.9,z,.55)),(-.86,z-.03),(-.4,z+.02),(.4,z+.02),(.86,z-.03),(1.0,mix(.9,z,.55)),(1.12,.88))])
        for a,b_ in zip(rows,rows[1:]): [bm.faces.new((a[k],a[k+1],b_[k+1],b_[k])) for k in range(7)]
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); d=bpy.data.meshes.new('cab'); bm.to_mesh(d); bm.free(); d.materials.append(CGL); d.polygons.foreach_set('use_smooth',[True]*len(d.polygons)); o=ob(d,parent=e); s=o.modifiers.new('s','SUBSURF'); s.levels=1; s.render_levels=2
        q=Bag(); q.box(-.15,0,1.462,1.30,1.02,.035,col_); [(q.cyl(a,b_*.80,.33,.335,.23,TIR,36,'y'),q.cyl(a,b_*.90,.33,.215,.06,RIM_,20,'y'),[q.box(a+.11*math.cos(j*1.257),b_*.935,.33+.11*math.sin(j*1.257),.05,.02,.05,TIR) for j in range(5)]) for a in (-1.42,1.42) for b_ in (-1,1)]; [q.box(2.16,b_*.58,.68,.16,.34,.09,HLP) for b_ in (-1,1)]; [q.box(-2.20,b_*.60,.80,.12,.36,.08,TLP) for b_ in (-1,1)]; q.box(2.27,0,.42,.10,1.0,.16,TIR); bev(ob(q.mesh('pt'),parent=e),.012,2)
    CGL=mat('cgl',(.012,.016,.02),.05); TIR=mat('tir',(.02,.02,.02),.7); RIM_=mat('rim',(.55,.56,.58),.25,Metallic=1); HLP=glow('hlp',(.95,.97,1),3); TLP=glow('tlp',(1,.03,.02),2); car(X-4.0,3.9,-.62,mat('c1',(.42,.012,.010),.18,Coat_Weight=1,Metallic=.3)); car(X+3.4,4.4,-.52,mat('c2',(.55,.56,.58),.2,Coat_Weight=1,Metallic=.6))
    q=Bag(); HD=glow('hd',(1,.80,.55),30)
    for x in (-9,14,40): q.cyl(x,-3.2,2.8,.06,5.5,FRM,12); q.box(x,-2.9,5.5,.2,.8,.1,HD); l=bpy.data.lights.new('s','SPOT'); l.energy=620; l.color=(1,.70,.40); l.spot_size=2.2; l.spot_blend=.8; l.shadow_soft_size=.15; ob(l,(x,-2.8,5.4))
    ob(q.mesh('lm'))
    def c23(t): e=ease(min(1,max(0,(t-.22)/.78)),.25,.42); return V((mix(7.5,21.5,e),mix(-13,-14.5,e),mix(1.8,1.9,e))),V((mix(6.2,27.0,e),2,mix(1.9,2.35,e))),mix(28,27,e),V((mix(6,27,e),2,1.5)),6
    camera(c23,5.5)
else:
    BW,N_=6.5,10; root=ob(None); q=Bag(); W10=BW*N_; q.box(0,-20,-.62,300,120,1,ASP)
    for r in range(N_+1): q.box(0,2.6,r*4.0-.16,W10+.8,6.0,.3,CON)
    for c in range(N_+1): q.box(-W10/2+c*BW,2.7,20-.1,.42,5.6,40.2,CON)
    q.box(0,5.5,20,W10+.8,.3,40.4,WL[4]); q.box(0,2.6,40.6,W10+1.2,6.4,1.0,FRM); ob(q.mesh('grid')); cells=[(r,c) for r in range(N_) for c in range(N_)]; off=[]
    while len(off)<14:
        p=R.choice(cells)
        if p not in off and sum(abs(p[0]-a)+abs(p[1]-b)==1 for a,b in off)<1: off.append(p)
    assert len(cells)==100 and len(off)==14; print('칸',len(cells),'빈 칸',len(off))
    for r,c in cells: k=off.index((r,c)) if (r,c) in off else None; unit(root,-W10/2+(c+.5)*BW,0,r*4.0,R.randrange(6),None if k is None else 22+k*4,10,True)
    def c19(t): e=ease(t,.2,.42); return V((mix(-9,-14,e),mix(-15,-80,e),mix(15.5,17,e))),V((mix(-5,-1,e),0,mix(17.5,20.0,e))),mix(28,35,e),V((0,-.4,18)),11
    camera(c19,5) if shot=='c19' else None
render(shot,W_,SP,DIR,ONE,0)
