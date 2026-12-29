# 분식집 나머지: c02 가격 숫자판, c03 빈 금고, c04 동전 더미, c05 재료 손질, c06 동전 하나, c07 메뉴판 앞 손님, c08a 주유기, c08b 영수증, c10 구겨진 영수증, c11 사슬, c12 추 세 개, c15 봉투로 들어가는 김밥.  1 단위 = 1cm
import os,sys; H0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H0)
_s=open(os.path.join(H0,'snack.py'),encoding='utf8').read(); exec(compile(_s[:_s.index("if SHOT=='z03':")],'snack.py','exec')); R0=random.Random(21); bmat=globals()['mat']
def key(o,f0,f1,a,b,path='location',fn=sm):
    for f in range(f0,f1+1): k=fn((f-f0)/max(1,f1-f0)); setattr(o,path,tuple(mix(p,q,k) for p,q in zip(a,b))); o.keyframe_insert(path,frame=f)
def emp(loc=(0,0,0),par=None): e=link(bpy.data.objects.new('e',None)); e.location=loc; e.parent=par; return e
BLK2=mat('blk2',(.025,.025,.028),.45); CRM=mat('crm',(.80,.76,.66),.6); INK=mat('ink',(.05,.04,.035),.7); RDI=mat('rdi',(.62,.025,.015),.6); SV=mat('sv',(.62,.60,.56),.28,Metallic=1); BRZ=mat('brz',(.62,.47,.26),.3,Metallic=1)
def drums(old,new,cx,y,z,f0,f1,fh=9.4,w=6.4,m=INK,face=CRM,unit=None):   # 숫자가 새겨진 열 면 통이 돌아가는 계수기
    ap=fh/2/math.tan(math.pi/10); xs=[]; x=0
    for ch in old: xs.append(x+(w/2 if ch.isdigit() else 1.2)); x+=w+.35 if ch.isdigit() else 2.4
    tot=x
    for i,(a,b) in enumerate(zip(old,new)):
        X=cx-tot/2+xs[i]
        if not a.isdigit(): ob(boxd('cm',2.5,.5,fh*1.02,face),(X,y+.25,z)); text(a,fh*.95,(X,y-.02,z-.6),m,ext=.02); continue
        e=emp((X,y+ap,z))
        for d in range(10):
            an=d*math.pi/5; p=emp((0,0,0),e); p.rotation_euler=(-an,0,0); ob(boxd('f',w-.12,.5,fh*1.02,face),(0,-ap+.25,0),parent=p); text(str(d),fh*.98,(0,-ap-.01,0),m,p,ext=.01)
        n=(int(b)-int(a))%10; e.rotation_euler=(int(a)*math.pi/5,0,0); st=i*3
        for f in range(f0,f1+st+8): k=sm(min(1,max(0,(f-f0-st)/(f1-f0-8)))); w_=.05*math.sin(min(1,max(0,(f-f1-st+8)/9))*math.pi); e.rotation_euler=((int(a)+n*k)*math.pi/5+w_*(n>0),0,0); e.keyframe_insert('rotation_euler',frame=f)
    return tot,ap
def housing(cx,y,z,wd,fh,ap,m,pad=2.4):   # 숫자만 보이게 앞을 막은 통
    q=Bag(); h=ap*2+3; d=ap*2+3; top=h/2-fh/2; [q.box(cx,y-.3,z+s*(fh/2+top/2),wd+pad*2,1.4,top,m) for s in (-1,1)]; [q.box(cx+s*(wd/2+pad/2),y-.3,z,pad,1.4,fh,m) for s in (-1,1)]; [q.box(cx+s*(wd/2+pad+.6),y+d/2-1,z,1.2,d,h,m) for s in (-1,1)]; q.box(cx,y+d/2-1,z+h/2+.6,wd+pad*2+2.4,d,1.2,m); q.box(cx,y+d-.4,z,wd+pad*2,1.2,h,m); bev(ob(q.mesh('hs')),.25,2); return h
def base_light(k=1): area((-26,-30,62),(0,4,6),24,62000*k,(1,.76,.48)); area((58,-44,40),(0,0,6),40,16000*k,(.55,.70,1)); area((0,20,95),(0,44,70),70,26000,(1,.72,.45),16)
COIN={}
def coin(r=1.35,h=.20,m=None,t='500'):
    k=(r,t)
    if k not in COIN:
        c_=bpy.data.collections.new('coin'); global col; old=col; col=c_; mm=m or SV; ob(lathe('c',[(0,0),(r*.97,0),(r,.03),(r,h-.03),(r*.97,h),(r*.92,h),(r*.90,h-.025),(0,h-.025)],mm,64)); text(t,r*.92,(0,0,h-.02),mm,None,(0,0,0),.012); col=old; COIN[k]=c_
    e=link(bpy.data.objects.new('coin',None)); e.instance_type='COLLECTION'; e.instance_collection=COIN[k]; e.rotation_mode='XYZ'; return e
_t=WD.node_tree; _b=_t.nodes['Principled BSDF']; _c=_t.nodes.new('ShaderNodeTexCoord'); _m=_t.nodes.new('ShaderNodeMapping'); _m.inputs['Scale'].default_value=(1/58,)*3; _i=_t.nodes.new('ShaderNodeTexImage'); _i.image=bpy.data.images.load(TEX+'wood_table_001_diff.jpg'); _i.projection='BOX'; _i.projection_blend=.2; _h=_t.nodes.new('ShaderNodeHueSaturation'); _h.inputs['Value'].default_value=2.0; _h.inputs['Saturation'].default_value=.75
_t.links.new(_c.outputs['Object'],_m.inputs[0]); _t.links.new(_m.outputs[0],_i.inputs[0]); _t.links.new(_i.outputs[0],_h.inputs['Color']); _t.links.new(_h.outputs[0],_b.inputs['Base Color'])   # 나무 결
D=4
if SHOT=='c02':   # 2021년 6월 2,731원 -> 2026년 9월 3,923원
    base_light(.8); fh=9.4; ap=fh/2/math.tan(math.pi/10); Z=ap+1.6; tot,_=drums('2,731','3,923',0,-6,Z,26,82,fh); h=housing(0,-6,Z,tot,fh,ap,WD); text('김밥 한 줄',4.0,(-4.6,-7.1,Z+fh/2+4.6),CRM,ext=.05); text('원',4.2,(tot/2+1.3,-7.1,Z-fh/2-4.0),CRM,ext=.05); yr=text('2021년',3.0,(-9.5,-7.1,Z-fh/2-4.4),CRM,ext=.05); y2=text('2026년',3.0,(-9.5,-7.1,Z-fh/2-4.4),REDC,ext=.05)
    for o,a in ((yr,True),(y2,False)): o.hide_render=not a; o.keyframe_insert('hide_render',frame=0); o.hide_render=a; o.keyframe_insert('hide_render',frame=54)
    for i in range(4): roll(24.5+i*4.4,-10+random.uniform(-.4,.4),R+.05,i*1.7)
    for i in range(3): roll(26.7+i*4.4,-10,R+.05+3.75,i)
    def fn(t): e=ease(t,.2,.45); return V((mix(-26,-5,e),mix(-76,-58,e),mix(30,22,e))),V((mix(2,1.5,e),-4,mix(14,14.5,e))),mix(35,34,e),V((0,-7,Z)),.35
elif SHOT=='c03':   # 금고 서랍이 열리는데 거의 비어 있다
    base_light(1.0); CS=mat('cs',(.16,.165,.17),.4,Metallic=.5); q=Bag(); q.box(0,4,5.6+4.6,46,42,1.2,CS); [q.box(s*22.4,4,4.9,1.2,42,9.6,CS) for s in (-1,1)]; q.box(0,24.4,4.9,46,1.2,9.6,CS); q.box(0,8,16.5,30,22,11.4,CS); bev(ob(q.mesh('till')),.35,3); q=Bag(); q.box(0,-3.6,17,24,.4,7,BLK2); ob(q.mesh('scr'),(0,.4,0)); text('오늘 남은 돈',2.5,(0,-3.45,17.3),CRM,ext=.02)
    dr=emp((0,0,0)); q=Bag(); q.box(0,4,.75,43,38,.7,BLK2); q.box(0,-16.2,4.6,45.6,1.4,8.6,CS); [q.box(s*21.2,4,3.2,.6,38,5.4,BLK2) for s in (-1,1)]; q.box(0,22.8,3.2,43,.6,5.4,BLK2); [q.box(x,-.5+7,2.9,.5,30,4.4,BLK2) for x in (-12.6,-4.2,4.2,12.6)]; q.box(0,-7.4,2.6,42,.5,3.8,BLK2); q.box(0,-17.3,4.4,9,1,1.2,SV); d_=ob(q.mesh('dr'),parent=dr); bev(d_,.15,2); key(dr,16,58,(0,0,0),(0,-23,0),fn=lambda k:1-(1-k)**3)
    BL=bump(mat('bill',(.42,.50,.38),.8),3,.1,.02,.18); [ob(boxd('b',7.0,14.4,.03,BL),(8.4,4+i*.3,1.15+i*.045),(0,0,.03+i*.05),dr) for i in range(2)]
    for x,y,k in ((-16.5,-11.5,2),(-8.6,-12.4,1),(-7.0,-11.0,1),(0.6,-12,1)): 
        for i in range(k): c=coin(); c.location=(x+R0.uniform(-.1,.1),y,1.12+i*.21); c.rotation_euler=(0,0,R0.uniform(0,6)); c.parent=dr
    def fn(t): e=ease(t,.2,.45); return V((mix(-18,-7,e),mix(-66,-62,e),mix(46,62,e))),V((0,mix(-4,-19,e),mix(9,2,e))),mix(36,36,e),V((0,-16,4)),.5
elif SHOT=='c04':   # 같은 24닢에서 출발해 김은 38닢(+58%), 쌀은 27닢(+13%)
    base_light(1.0); bev(ob(boxd('board',84,30,2.4,WD),(0,-4,1.2)),.5,4); Z=2.4; PLB=mat('plb',(.50,.52,.50),.2,Transmission_Weight=.3)
    for i in range(30): ob(boxd('n',19.5,20.5,.10,NORI),(-24+R0.uniform(-.25,.25),0+R0.uniform(-.25,.25),Z+.1+i*.17),(0,0,R0.uniform(-.03,.03)))
    ob(boxd('band',20.4,3.0,5.5,mat('band',(.70,.62,.44),.7)),(-24,0,Z+2.8))
    SAK=bump(mat('sack',(.62,.56,.44),.9),1.2,.25,.08,.1); import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1)
    for v in bm.verts: c=v.co; p=5; k=(abs(c.x)**p+abs(c.y)**p+abs(c.z)**p)**(-1/p); d_=1+.05*noise.noise(c*2.3)+.03*noise.noise(V((c.x*7,c.y*3,c.z*9))); q_=c*k*d_; v.co=V((q_.x*9.5*(1-.10*max(0,q_.z)),q_.y*6.2*(1-.45*max(0,q_.z)**3),q_.z*12.5+12.4))
    dm=bpy.data.meshes.new('sack'); bm.to_mesh(dm); bm.free(); dm.materials.append(SAK); dm.polygons.foreach_set('use_smooth',[True]*len(dm.polygons)); ob(dm,(12,2,Z)); text('쌀',7.5,(12,-4.72,Z+12.5),INK,ext=.10); q=Bag(); q.box(-24,-10.32,Z+2.8,6,.05,2.8,CRM); ob(q.mesh('lb')); text('김',2.3,(-24,-10.36,Z+2.8),INK,ext=.01)
    for x0,n0,n1 in ((-6.5,24,38),(28.5,24,27)):
        for i in range(n1):
            c=coin(2.0,.62,BRZ,'100'); p=(x0+R0.uniform(-.09,.09),-8+R0.uniform(-.09,.09),Z+i*.625); c.rotation_euler=(0,0,R0.uniform(0,6.28)); c.location=p
            if i>=n0:
                f0=24+(i-n0)*(4 if n1>30 else 14); c.hide_render=True; c.keyframe_insert('hide_render',frame=0); c.hide_render=False; c.keyframe_insert('hide_render',frame=f0); key(c,f0,f0+8,(p[0],p[1],p[2]+16),p,fn=lambda k:k*k)
        ob(boxd('mark',6.4,.25,.22,RDI),(x0,-10.6,Z+n0*.625+.05))
    def fn(t): e=ease(t,.15,.4); a=mix(-.42,.16,e); return V((2+86*math.sin(a),-86*math.cos(a),mix(30,27,e))),V((2,-3,mix(11,14,e))),mix(36,36,e),V((0,-8,14)),.45
    D=5
elif SHOT=='c05':   # 밥솥 -> 데치는 시금치 -> 김발 위에 펼친 김밥
    base_light(1.05); GR=mat('grn',(.035,.15,.02),.4)
    ob(lathe('ck',[(0,0),(13,0),(14.5,2),(15,16),(14.6,17.5),(13.6,18),(13.2,17),(13.2,9),(0,9)],RC,96),(-52,2,0)); RICE2=bump(sss((.86,.83,.74),.4,.6,.2),2.2,.9,.5); ob(lathe('rc',[(0,13.6),(6,13.4),(10,13.0),(13.1,12.2)],RICE2,64),(-52,2,0))
    for i in range(1700): a=R0.uniform(0,6.283); d=12.4*math.sqrt(R0.random()); g=ob(bpy.data.meshes['grain'],(-52+d*math.cos(a),2+d*math.sin(a),13.65-.0085*d*d+R0.uniform(-.05,.16)),(R0.uniform(-.7,.7),R0.uniform(-.7,.7),R0.uniform(0,6.28))); g.scale=(1.15,)*3
    ob(lathe('stove',[(0,0),(13,0),(13.6,.8),(13.6,3.4),(12.5,4),(0,4)],BLK2,64),(-10,4,0)); ob(lathe('pot',[(0,0),(11.4,0),(12,.8),(12,14),(12.6,14.3),(12.6,14.8),(11.5,14.8),(11.4,1.2),(0,1.2)],SV,96),(-10,4,4)); WT=bump(mat('wt',(.10,.16,.07),.04,Transmission_Weight=.5,IOR=1.33),.7,.5,.5); ob(lathe('w',[(0,11.6),(11.4,11.6)],WT,64),(-10,4,4))
    lf=[]; 
    for k in range(3):
        vv=[];ff=[]
        for i in range(13):
            u=i/12; wd=2.1*math.sin(math.pi*min(1,u*1.05))**.7*(u>.25)+.22
            for j in range(5): v_=(j/4-.5)*2; vv.append((wd*v_*(1+.2*noise.noise(V((u*4,v_,k)))),u*9-4.5,1.1*noise.noise(V((u*2.5,v_*.8,k*3)))+.45*abs(v_)))
        for i in range(12):
            for j in range(4): a=i*5+j; ff.append((a,a+1,a+6,a+5))
        lf.append(mesh('leaf',vv,ff,GR))
    for i in range(46):
        a=R0.uniform(0,6.283); d=8*math.sqrt(R0.random()); o=ob(R0.choice(lf),(-10+d*math.cos(a),4+d*math.sin(a),15.7+R0.uniform(-.5,.6)),(R0.uniform(-.4,.4),R0.uniform(-.4,.4),R0.uniform(0,6.28))); z0=o.location.z; s0=R0.uniform(0,6)
        for f in range(0,130,4): o.location.z=z0+.28*math.sin(f*.32+s0); o.keyframe_insert('location',frame=f)
    MT=bump(mat('mt',(.52,.37,.17),.55),2,.1,.02,.2)
    for i in range(46): ob(lathe('s',[(0,-13),(.26,-13),(.26,13),(0,13)],MT,10),(36,-14+i*.56,.28),(0,math.pi/2,0))
    for x in (-8,0,8): ob(boxd('th',.25,26,.1,CRM),(36+x,-1.3,.58))
    ob(boxd('no',20,20,.08,NORI),(36,-2,.62)); ob(boxd('rb',19.4,15,.5,RICE2),(36,-3.4,.9))
    for i in range(2600): g=ob(bpy.data.meshes['grain'],(36+R0.uniform(-9.7,9.7),-3.4+R0.uniform(-7.5,7.5),1.2+R0.uniform(-.06,.12)),(R0.uniform(-.4,.4),R0.uniform(-.4,.4),R0.uniform(0,6.28)))
    for j,(m,w_,h_) in enumerate(((DAN,1.1,1.0),(EGG,1.2,1.0),(HAM,1.0,.95),(BUR,.8,.7))): bev(ob(boxd('f',19.6,w_,h_,m),(36+R0.uniform(-.3,.3),-8.2+j*1.5,1.45+h_/2),(0,0,R0.uniform(-.012,.012))),.12)
    for i in range(60): ob(lathe('cr',[(0,-9.6),(.11,-9.6),(.11,9.6),(0,9.6)],CAR if i<30 else SPI,8),(36+R0.uniform(-.4,.4),-2.1+(0 if i<30 else 1.6)+R0.uniform(-.6,.6),1.55+R0.uniform(0,.6)),(0,math.pi/2,R0.uniform(-.03,.03)))
    ST=bpy.data.materials.new('steam'); ST.use_nodes=True; t=ST.node_tree; t.nodes.clear(); ou=t.nodes.new('ShaderNodeOutputMaterial'); mx=t.nodes.new('ShaderNodeMixShader'); tr=t.nodes.new('ShaderNodeBsdfTransparent'); em_=t.nodes.new('ShaderNodeEmission'); em_.inputs[0].default_value=(1,.88,.74,1); em_.inputs[1].default_value=.8; tc=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.055,.055,.028); ns=t.nodes.new('ShaderNodeTexNoise'); ns.inputs['Detail'].default_value=4; ns.inputs['Distortion'].default_value=.4; mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.42; mr.inputs[2].default_value=.78; mr.inputs[4].default_value=.22; gr=t.nodes.new('ShaderNodeTexGradient'); gr.gradient_type='SPHERICAL'; m2=t.nodes.new('ShaderNodeMapping'); m2.inputs['Scale'].default_value=(1/11,1,1/19); ml=t.nodes.new('ShaderNodeMath'); ml.operation='MULTIPLY'
    t.links.new(tc.outputs['Object'],mp.inputs[0]); t.links.new(tc.outputs['Object'],m2.inputs[0]); t.links.new(m2.outputs[0],gr.inputs[0]); t.links.new(mp.outputs[0],ns.inputs[0]); t.links.new(ns.outputs[0],mr.inputs[0]); t.links.new(mr.outputs[0],ml.inputs[0]); t.links.new(gr.outputs[0],ml.inputs[1]); t.links.new(ml.outputs[0],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(em_.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],ou.inputs[0])
    L_=mp.inputs['Location']; L_.default_value=(0,0,0); L_.keyframe_insert('default_value',frame=0); L_.default_value=(.05,0,-1.5); L_.keyframe_insert('default_value',frame=130); linear(t)
    for x,z in ((-52,27),(-10,31)):
        for k in range(3): o=ob(mesh('st',[(-11,0,-19),(11,0,-19),(11,0,19),(-11,0,19)],[(0,1,2,3)],ST,False),(x+k*1.5-1.5,1+k*2.2,z)); o.visible_shadow=False
    D=6
    def fn(t): e=ease(t,.16,.35); x=mix(-54,35,e); return V((x+mix(8,-6,e),mix(-46,-44,e),mix(40,35,e))),V((x,mix(2,-3,e),mix(13,1,e))),mix(36,35,e),V((x,mix(0,-4,e),mix(14,1.5,e))),.35
elif SHOT=='c06':   # 4천 원 = 500원 여덟 닢. 일곱 닢이 쓸려 나가고 한 닢만 남는다
    base_light(1.0); bev(ob(boxd('board',62,34,2.4,WD),(0,-4,1.2)),.5,4); roll(-16,5.5,2.4+R+.05,.4,-math.pi/2,k=1)
    for i in range(8):
        c=coin(2.1,.32,None,'500'); x=-17.5+i*5.0; y=-8+R0.uniform(-.25,.25); c.location=(x,y,2.42); a=R0.uniform(-.25,.25); c.rotation_euler=(0,0,a)
        if i!=0: f0=24+(7-i)*9; key(c,f0,f0+16,(x,y,2.42),(x+62,y-3+R0.uniform(-3,3),2.42),fn=lambda k:k*k); key(c,f0,f0+16,(0,0,a),(0,0,a-3.2),'rotation_euler',fn=lambda k:k*k)
    PL_=area((-20,-14,26),(-17.5,-8,2.5),3,5200,(1,.86,.62))
    def fn(t): e=ease(t,.15,.4); x=mix(0,-14,e); return V((x+mix(4,3,e),mix(-34,-27,e),mix(50,26,e))),V((x+mix(0,-1,e),mix(-5,-6,e),2.5)),mix(35,40,e),V((-17.5 if t>.6 else x,-8,2.6)),.35
    D=5
elif SHOT=='c07':   # 5,000원 메뉴판 앞에 선 손님의 뒷모습
    area((-60,-90,120),(0,0,40),60,150000,(1,.78,.52)); area((80,-120,90),(10,-40,30),60,60000,(.55,.70,1)); area((0,20,95),(0,44,70),70,46000,(1,.72,.45),16)
    for o in list(bpy.data.objects):
        if o.data and o.data.name.split('.')[0]=='m' or (o.type=='FONT' and o.location.y>43): bpy.data.objects.remove(o)
    q=Bag(); q.box(4,43.8,86,96,1.6,44,BLK2); [q.box(4,42.9,86+s*22,98,1.4,1.6,WD) for s in (-1,1)]; [q.box(4+s*48.5,42.9,86,1.6,1.4,45,WD) for s in (-1,1)]; ob(q.mesh('bd')); text('김밥 한 줄',11,(-10,42.9,97),CRM,ext=.05); text('3,923원',10,(-14,42.9,79),CRM,ext=.05); text('5,000원',13,(28,42.9,79),RDI,ext=.05); q=Bag(); q.box(-14,42.8,79,42,.2,1.3,RDI); ob(q.mesh('cut'))
    with bpy.data.libraries.load(os.path.join(H,'tex','people.blend')) as (a,b): b.objects=[n_ for n_ in a.objects if n_ in ('eric0','carla1')]
    for o_,(x,y,rz,k) in zip(sorted(b.objects,key=lambda o:o.name),((-52,-86,2.95,1),(46,-62,3.3,1))):
        p=ob(o_.data,(x,y,-92),(0,0,rz)); p.scale=(100,)*3
        for f in range(-2,130,4): p.rotation_euler=(math.radians(.5*math.sin(f*.06+x)),math.radians(.8*math.sin(f*.05+x)),rz+math.radians(2*math.sin(f*.04))); p.keyframe_insert('rotation_euler',frame=f)
    def fn(t): e=ease(t,.2,.35); return V((mix(-22,2,e),mix(-218,-226,e),mix(66,64,e))),V((mix(-3,2,e),0,mix(64,63,e))),mix(39,40,e),V((0,-40,60)),.12
elif SHOT in ('c08a','c08b'):
    if SHOT=='c08a':   # 주유기: 1년 새 오른 비율이 올라간다
        for o in list(bpy.data.objects): o.hide_render=True
        PB=mat('pb',(.55,.55,.53),.35,Coat_Weight=.4); PR=mat('pr',(.45,.03,.02),.35,Coat_Weight=.5); FL=bump(mat('fl',(.10,.10,.105),.5),.05,.2,.3,.2); ob(boxd('fl',900,900,2,FL),(0,0,-3)); q=Bag(); q.box(0,20,60,74,40,124,PB); q.box(0,20,128,78,44,14,PR); q.box(0,20,3,80,46,9,BLK2); q.box(-3,-.6,81,64,1.6,29.4,BLK2); bev(ob(q.mesh('pump')),1.2,3); q=Bag(); [q.box(-3,-1.9,81+s*14.9,66.4,4.2,2.2,SV) for s in (-1,1)]; [q.box(-3+s*32.1,-1.9,81,2.2,4.2,27.6,SV) for s in (-1,1)]; bev(ob(q.mesh('frm')),.3,2); fh=9.4; ap=fh/2/math.tan(math.pi/10); tot,_=drums('+00.0','+11.1',-3,-2.4,81,22,74,fh,6.6,CRM,BLK2); q=Bag(); [q.box(-3,-2.7,81+s*(fh/2+4.5),62,1.4,9,PR if s>0 else BLK2) for s in (-1,1)]; [q.box(-3+s*(tot/2+31)/2,-2.7,81,31-tot/2,1.4,fh,BLK2) for s in (-1,1)]; ob(q.mesh('mask')); text('%',8,(tot/2+2.6,-3.6,80.4),CRM,ext=.05); text('기름값, 1년 새',4.6,(-3,-3.6,81+fh/2+4.4),CRM,ext=.05)
        NZ=mat('nz',(.02,.05,.03),.4); hx=43; q=Bag(); q.box(hx-3,14,82,6,12,26,BLK2); ob(q.mesh('hol')); q=Bag(); q.box(0,0,0,4.2,15,4.6,NZ); q.box(0,8,-6,3.4,3.4,13,NZ); q.box(0,-1,-5.5,2.2,11,1.4,SV); q.cyl(0,-12,1,1.1,12,SV,20,'y'); bev(ob(q.mesh('noz'),(hx+4,8,84),(-.5,0,0)),.5,2); ob(kit.tube([V((hx+4,16,76)),V((hx+10,14,40)),V((hx+18,6,14)),V((hx+10,-4,18)),V((hx-1,6,34))],1.5,BLK2))
        CN=mat('cn',(.40,.40,.38),.5); q=Bag(); [q.box(x,190,130,14,14,270,CN) for x in (-190,190)]; q.box(0,120,268,700,420,22,CN); LP=kit.glow('lp',(1,.94,.86),7); [q.box(x,y,256,70,24,2,LP) for x in (-160,0,160) for y in (20,150)]; ob(q.mesh('canopy')); area((-90,-110,190),(0,0,80),90,420000,(1,.92,.80)); area((120,-60,120),(20,0,70),60,120000,(.6,.75,1)); w.node_tree.nodes['Background'].inputs[1].default_value=1.4
        def fn(t): e=ease(t,.2,.45); return V((mix(-58,-20,e),mix(-150,-104,e),mix(96,90,e))),V((mix(10,3,e),0,mix(82,81,e))),mix(33,36,e),V((0,-3,81)),.18
    else:   # 식당 영수증이 밀려 나온다
        base_light(1.0); q=Bag(); q.box(0,4,7,17,20,14,BLK2); bev(ob(q.mesh('prn')),1.2,4); ob(boxd('slot',10.4,.8,.3,CRM),(0,-2.8,14.05)); PP_=mat('pp',(.84,.82,.76),.85); g=emp((0,-2.8,0)); g.rotation_euler=(.10,0,0); L=24; ob(boxd('pp',9.6,.05,L,PP_),(0,0,L/2),parent=g)
        for i,(s,sz,z,m) in enumerate((('영수증',2.0,21.2,INK),('외식 물가',1.55,17.6,INK),('+3%',4.4,13.4,RDI),('2026년 11월',1.05,9.8,INK),('1년 전보다',1.05,8.2,INK))): text(s,sz,(0,-.035,z),m,g,ext=.004)
        for z in (19.4,11.2): ob(boxd('ln',8.2,.02,.12,INK),(0,-.03,z),parent=g)
        for f in range(0,64): k=min(1,max(0,(f-8)/50)); k=(math.floor(k*9)+sm(min(1,(k*9%1)*1.8)))/9 if k<1 else 1; g.location=(0,-2.8-(1-k)*0,14-L+L*k); g.keyframe_insert('location',frame=f)
        def fn(t): e=ease(t,.2,.4); return V((mix(-18,-7,e),mix(-46,-40,e),mix(26,28,e))),V((0,0,mix(18,25,e))),mix(38,40,e),V((0,-3,26)),.3
    D=3.5
elif SHOT=='c10':   # 외식 영수증이 구겨져 통에 떨어진다
    base_light(1.1); PP_=mat('pp',(.84,.82,.76),.85); BIN=mat('bin',(.30,.31,.32),.3,Metallic=.9); ob(lathe('bin',[(0,0),(8,0),(9.5,20),(9.9,20.2),(9.5,20.5),(9.1,20),(7.7,.6),(0,.6)],BIN,96),(12,-4,0)); nx,ny=26,56; flat=[];ball=[]
    for j in range(ny+1):
        for i in range(nx+1):
            u,v_=i/nx-.5,j/ny-.5; flat.append(V((u*10.5,v_*23,.05*noise.noise(V((u*3,v_*4,1)))))); a=u*2.6*math.pi+v_*2; b_=v_*math.pi*.94; rr=2.9*(1+.42*noise.noise(V((u*9,v_*17,3)))+.25*noise.noise(V((u*23,v_*40,7)))); ball.append(V((rr*math.cos(b_)*math.cos(a),rr*math.cos(b_)*math.sin(a),rr*math.sin(b_))))
    d_=mesh('rcp',flat,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],PP_,False); o=ob(d_); o.shape_key_add(name='a'); kb=o.shape_key_add(name='b'); [setattr(kb.data[i],'co',p) for i,p in enumerate(ball)]
    crum=lambda f:sm(min(1,max(0,(f-22)/20))); tx=text('저녁 외식',2.0,(0,5.6,.12),INK,o,(0,0,0),.01); t2=text('4인',3.0,(0,1.2,.12),INK,o,(0,0,0),.01)
    for x_ in (tx,t2): x_.hide_render=False; x_.keyframe_insert('hide_render',frame=0); x_.hide_render=True; x_.keyframe_insert('hide_render',frame=23)
    for f in range(0,96):
        k=crum(f); kb.value=k; kb.keyframe_insert('value',frame=f); g=max(0,(f-46)/24); u=min(1,g/.62); x=mix(-12,12,u) if f>46 else -12; z=(24+26*g-4.9*18*g*g) if f>46 else 24; z=max(z,4.0) if f>46 else z; o.location=(x,-4,z); o.rotation_euler=(math.radians(62)*(1-k)+k*f*.02+g*5*(u<1),0,k*.6); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
    def fn(t): e=ease(t,.2,.4); return V((mix(-16,-2,e),mix(-60,-56,e),mix(36,40,e))),V((mix(-9,6,e),-3,mix(23,14,e))),mix(36,36,e),V((mix(-10,10,e),-4,20)),.4
elif SHOT in ('c11','c12'):   # 가게 바닥에서 내려온 사슬에 추가 매달려 있다. 금리가 오를 때마다 추가 하나씩 더 걸린다
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    IR=bump(mat('ir',(.10,.10,.105),.42,Metallic=.9),.35,.3,.12,.35); STN=bump(mat('stn',(.22,.20,.18),.9),.12,.7,1.2,.3); BRK=bump(mat('brk',(.16,.075,.05),.8),.3,.4,.4,.2); GLW=kit.glow('gl',(1,.68,.34),2.4); GL2=kit.glow('g2',(1,.90,.72),5); SG=kit.glow('sg',(.75,.02,.012),1.6)
    S=emp((0,0,0)); q=Bag(); q.box(0,0,-9,150,110,18,STN); bev(ob(q.mesh('fl'),parent=S),1.6,3); q=Bag(); q.box(0,16,42,118,70,84,BRK); q.box(0,16,87,124,76,6,BLK2); q.box(0,-19.6,31,96,1.4,54,GLW); [q.box(x,-20.8,31,2.4,2,54,BLK2) for x in (-48,-16,16,48)]; q.box(0,-20.8,58,98,2,2.4,BLK2); q.box(0,-23,71,112,6,17,SG); [q.box(x,-20.6,16,20,1,24,BLK2) for x in (-32,32)]; ob(q.mesh('shop'),parent=S); text('김밥',13,(0,-26.6,71),GL2,S,ext=.4)
    q=Bag(); q.cyl(0,-10,-21,5,6,IR,32); q.cyl(0,-10,-19.4,9,2.4,IR,32); bev(ob(q.mesh('anc'),parent=S),.4,2)
    def link_mesh():
        vv=[];ff=[]; N1,N2=40,12
        for i in range(N1):
            a=2*math.pi*i/N1; cx,cz=2.5*math.cos(a),2.5*math.sin(a)+(2.9 if math.sin(a)>0 else -2.9); nx_,nz_=math.cos(a),math.sin(a)
            for j in range(N2): b=2*math.pi*j/N2; vv.append((cx+1.05*math.cos(b)*nx_,1.05*math.sin(b),cz+1.05*math.cos(b)*nz_))
        for i in range(N1):
            for j in range(N2): ff.append((i*N2+j,i*N2+(j+1)%N2,((i+1)%N1)*N2+(j+1)%N2,((i+1)%N1)*N2+j))
        return mesh('link',vv,ff,IR)
    LK=link_mesh(); P=8.7; n1=14; [ob(LK,(0,-10,-27-i*P),(0,0,(i%2)*math.pi/2),S) for i in range(n1)]; zb=-27-(n1-1)*P-4
    def weight(lbl,h,r):
        e=emp(); ob(lathe('w',[(0,-h),(r*.92,-h),(r,-h+1.2),(r,-2.4),(r*.9,-.8),(r*.45,0),(0,0)],IR,96),parent=e); ob(LK,(0,0,3.2),(0,0,0),e); ob(LK,(0,0,-h-3.4),(0,0,math.pi/2),e); text(lbl,r*.62,(0,-r-.05,-h*.52),CRM,e,ext=.25); return e
    W0=weight('2.5%',26,17); W0.parent=S; W0.location=(0,-10,zb-3); zz=zb-3-26-9.8; HITS=[]
    if SHOT=='c12':
        for i in range(3):
            w_=weight('+0.25',12,13); w_.parent=S; f0=26+i*30; z_=zz-i*21.8; HITS.append(f0+9); w_.hide_render=True
            for o in [w_]+list(w_.children): o.hide_render=True; o.keyframe_insert('hide_render',frame=0); o.hide_render=False; o.keyframe_insert('hide_render',frame=f0)
            key(w_,f0,f0+9,(-46,-10,z_-6),(0,-10,z_),fn=lambda k:k*k*(3-2*k))
    for f in range(0,144):   # 추가 걸릴 때마다 가게가 덜컥 내려앉고, 사슬이 살짝 흔들린다
        z=0; r=.006*math.sin(f*.09)
        for h_ in HITS:
            u=max(0,f-h_)/24
            if u>0: z-=5.0*(1-math.exp(-7*u)*math.cos(16*u)); r+=.018*math.exp(-2.2*u)*math.sin(9*u)
        S.location=(0,0,z); S.rotation_euler=(0,r*.6,0); S.keyframe_insert('location',frame=f); S.keyframe_insert('rotation_euler',frame=f)
    for s in (-1,1): 
        for y in (-40,42): ob(kit.tube([V((s*66,y,-6)),V((s*66,y,400))],1.1,IR))   # 가게를 매단 줄
    ob(boxd('back',2600,8,2600,bump(mat('bk',(.07,.075,.085),.95),.01,.4,4,.3)),(0,420,-100)); area((-130,-190,120),(0,0,10),110,900000,(.62,.76,1)); area((90,-150,-60),(0,-10,-160),80,520000,(1,.74,.46)); area((-120,60,-140),(0,0,-160),60,420000,(.45,.65,1)); area((0,-60,50),(0,-24,30),60,40000,(1,.72,.40))
    w=bpy.data.worlds.new('w2'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.012,.018,.035,1)
    if SHOT=='c11':
        def fn(t): e=ease(t,.2,.42); return V((mix(-70,-34,e),mix(-250,-190,e),mix(66,-138,e))),V((0,-8,mix(36,-152,e))),mix(32,34,e),V((0,-14,mix(30,-160,e))),1.6
    else:
        D=6
        def fn(t): e=ease(t,.25,.45); d=mix(240,880,e); return V((mix(-38,-170,e),-d,mix(-176,-64,e))),V((0,-8,mix(-192,-110,e))),mix(33,42,e),V((0,-14,-120)),1.8
elif SHOT=='c15':   # 김밥이 하나씩 봉투로 들어간다
    base_light(1.1); ENV=bump(mat('env',(.56,.40,.22),.8),2,.12,.02,.08); LN=mat('ln',(.55,.02,.015),.7); q=Bag(); WX,DY,HH=33,30,9.5; X0=18; q.box(X0,-2,.15,WX,DY,.3,ENV); q.box(X0,-2,HH,WX,DY,.3,ENV); [q.box(X0,-2+s*DY/2,HH/2,WX,.3,HH,ENV) for s in (-1,1)]; q.box(X0+WX/2,-2,HH/2,.3,DY,HH,ENV); bev(ob(q.mesh('env')),.12,2); fl=ob(boxd('flap',12,DY,.25,ENV),(X0-WX/2-5.3,-2,HH+2.9),(0,.52,0)); text('이자',8.6,(X0+1,-1,HH+.16),LN,None,(0,0,0),.02); INM=mat('inm',(.10,.07,.04),.9); ob(boxd('in',WX-1,DY-1,.1,INM),(X0,-2,.36))
    n=0
    for i in range(15):
        lane=i%3; y=-10+lane*8.2; f0=6+i*8; e=roll(0,0,0,0,math.pi/2,k=i%3); x0=-70-R0.uniform(0,2); x1=16; z=R+.45; sp=R0.uniform(0,6); T_=34
        for f in range(max(-2,f0-40),f0+T_+1,2): k=min(1,max(0,(f-f0)/T_)); e.location=(mix(x0,x1,k),y,z); e.rotation_euler=(0,sp,math.pi/2) ; e.keyframe_insert('location',frame=f); e.keyframe_insert('rotation_euler',frame=f)
        e.hide_render=False
        n+=1
    def fn(t): e=ease(t,.2,.35); return V((mix(-44,-26,e),mix(-50,-58,e),mix(26,38,e))),V((mix(-8,2,e),-1,mix(4,5,e))),mix(33,36,e),V((mix(-6,2,e),-6,5)),.4
    D=5
elif SHOT=='c18':   # 떼어 내는 달력 31장. 한 장에 한 달
    base_light(.95); BZ=26; q=Bag(); q.box(0,43.4,BZ+17,30,1.4,40,WD); bev(ob(q.mesh('bk')),.3,2); PPR=[mat('pc%d'%i,c,.85) for i,c in enumerate([(.84,.81,.73),(.80,.77,.69)])]; q=Bag(); q.box(0,42.2,BZ+34.2,25,1.8,2.2,REDC); bev(ob(q.mesh('cl')),.25,2); text('분식점 수, 1년 전보다',1.7,(0,42.4,BZ-.6),CRM,ext=.03)
    def leaf(i,m,s):
        nx,ny=8,14; vv=[(-12+24*u/nx,0,-30*v_/ny) for v_ in range(ny+1) for u in range(nx+1)]; d=mesh('lf',vv,[(j*(nx+1)+k,j*(nx+1)+k+1,(j+1)*(nx+1)+k+1,(j+1)*(nx+1)+k) for j in range(ny) for k in range(nx)],m); o=ob(d,(0,42.30-.0-(31-i)*.045,BZ+33.4)); text(s,12.5,(-1.6,-.03,-13.5),INK,o,ext=.004); text('개월째 감소',2.5,(0,-.03,-25),RDI,o,ext=.004); return o
    LF=[leaf(i,PPR[i%2],str(i+1)) for i in range(31)]
    for i,o in enumerate(LF[:-1]):
        f0=int(12+i*2.75); y0=o.location.y; sx=R0.uniform(-1,1); o.rotation_mode='XYZ'
        for f in range(f0,f0+19): u=(f-f0)/18; k=u*u; o.location=(sx*34*k,y0-46*u**1.3,BZ+33.4+9*math.sin(min(1,u*2)*math.pi/2)*(1-u)-62*k*u); o.rotation_euler=(1.5*u+.9*k,sx*1.1*u,sx*.8*k); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
        for x_ in [o]+list(o.children): x_.hide_render=False; x_.keyframe_insert('hide_render',frame=f0); x_.hide_render=True; x_.keyframe_insert('hide_render',frame=f0+19)
    for j in range(1,31):   # 뒤에 가려진 글씨가 비치지 않게 바로 아래 장만 둔다
        for x_ in LF[j].children: x_.hide_render=True; x_.keyframe_insert('hide_render',frame=0); x_.hide_render=False; x_.keyframe_insert('hide_render',frame=max(0,int(12+(j-1)*2.75)-1))
    for o in list(bpy.data.objects):
        if o.data and o.data.name.split('.')[0] in ('m','shelf') or (o.type=='EMPTY' and False): bpy.data.objects.remove(o)
    for o in list(bpy.data.objects):
        if (o.type=='FONT' and o.location.y>43.5) or (o.data and o.data.name.startswith('pot') and o.location.z>40): bpy.data.objects.remove(o)
    def fn(t): e=ease(t,.2,.4); return V((mix(-24,-6,e),mix(-46,-34,e),mix(50,46,e))),V((mix(-2,0,e),42,mix(41,42,e))),mix(36,37,e),V((0,40,42)),.45
camera(fn,D); sc.view_settings.exposure=0; render(SHOT,W_,SP,DIR,ONE,.1,'AgX - High Contrast')
