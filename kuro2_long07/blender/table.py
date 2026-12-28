# 책상 위 장면들.  b02 물통 두 개, c24 지폐 100장 중 21장, d05 넘치는 고지서, d08 형광펜, d09 소비쿠폰, d10 얇아지는 월급봉투, d13 줄어드는 저금통, d14 금괴 27개 중 22개.  1 단위 = 1cm
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import noise
shot,W_,SP,DIR,ONE=args(); sc=reset(14); R=random; FONT=bpy.data.fonts.load(os.environ.get('JILJU') or H+'/Jilju.ttf'); D=5
def text(s,size,loc,m,rot=(0,0,0),ex=.006,par=None,al='CENTER'): c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=FONT; c.size=size; c.align_x=al; c.align_y='CENTER'; c.extrude=ex; c.materials.append(m); return ob(c,loc,rot,par)
def photo(name,img,scale,val=1,sat=1,rough=.5):
    m=mat(name,(.5,.5,.5),rough); t=m.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; t.links.new(g.outputs['Object'],mp.inputs[0]); im=t.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(TEX+img); im.projection='BOX'; im.projection_blend=.2; t.links.new(mp.outputs[0],im.inputs[0]); h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=val; h.inputs['Saturation'].default_value=sat; t.links.new(im.outputs[0],h.inputs['Color']); t.links.new(h.outputs[0],b.inputs['Base Color']); return m
WD=photo('wd','wood_table_001_diff.jpg',1/75,2.5,.8,.38); WL=photo('wl','concrete_floor_02_diff.jpg',1/300,.55,.5,.9); STL=mat('stl',(.6,.6,.6),.25,Metallic=1); DRK=mat('drk',(.03,.03,.034),.45); PAP=mat('pap',(.80,.77,.69),.85); PAP2=mat('pap2',(.72,.69,.60),.85); KRA=wear(mat('kra',(.47,.32,.17),.85),.4,.10); INK=mat('ink',(.04,.036,.03),.7); RED=mat('red',(.60,.02,.012),.6); BLU=mat('blu',(.03,.12,.40),.5)
GLS=mat('gls',(.88,.95,1),.02,Transmission_Weight=1,IOR=1.06,Alpha=.34); RIM=mat('rim',(.70,.82,.90),.06,Coat_Weight=1); CO=mat('coin',(.66,.50,.27),.3,Metallic=1); CS=mat('csl',(.62,.60,.57),.3,Metallic=1)
q=Bag(); q.box(0,10,-2,240,110,4,WD); bev(ob(q.mesh('desk')),.4,3); q=Bag(); q.box(0,150,30,700,6,360,WL); ob(q.mesh('wall'))
with bpy.data.libraries.load(TEX+'props.blend') as (a,b): b.objects=[n for n in a.objects if n in ('potted_plant_04','industrial_pipe_lamp','wall_clock')]
PR={o.name:o.data for o in b.objects}
def put(n,x,y,z,deg,s): o=ob(PR[n],(x,y,z),(0,0,math.radians(deg))); o.scale=(s,)*3
area((-46,-40,70),(0,0,4),26,26,62000,(1,.78,.52)); area((70,-30,46),(0,0,6),40,30,16000,(.55,.70,1)); area((0,70,110),(0,120,40),90,14,42000,(.62,.76,1)); world((.03,.045,.08),.8)
def key(o,f0,f1,a,b,path='location',fn=sm):
    for f in range(f0,f1+1): k=fn((f-f0)/max(1,f1-f0)); setattr(o,path,tuple(mix(p,q_,k) for p,q_ in zip(a,b))); o.keyframe_insert(path,frame=f)
def show(o,f): 
    for c in [o]+list(o.children): c.hide_render=True; c.keyframe_insert('hide_render',frame=0); c.hide_render=False; c.keyframe_insert('hide_render',frame=f)
def lathe(prof,m,n=96):
    vv=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for r,z in prof for i in range(n)]; ff=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
    d=bpy.data.meshes.new('l'); d.from_pydata(vv,[],ff); d.materials.append(m); d.polygons.foreach_set('use_smooth',[True]*len(ff)); return d
def bend(w,l,m,seed,amp=.25,nx=14,ny=22):   # 살짝 휜 종이
    vv=[];ff=[]
    for j in range(ny+1):
        for i in range(nx+1): u,v=i/nx-.5,j/ny-.5; vv.append((u*w,v*l,amp*noise.noise(V((u*1.6+seed,v*1.6,seed)))+amp*.8*(v*2)**2))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; ff.append((a,a+1,a+nx+2,a+nx+1))
    d=bpy.data.meshes.new('p'); d.from_pydata(vv,[],ff); d.materials.append(m); d.polygons.foreach_set('use_smooth',[True]*len(ff)); return d
if shot=='b02':   # 높이 = 달러. 36,963 : 20,515
    WA=mat('wa',(.015,.14,.55),.04); wear(WA,.28,.45,bump=.25); b=WA.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(.004,.10,.55,1); b.inputs['Emission Strength'].default_value=.55
    HB=30.0; HS=HB*20515/36963; print('물높이',HB,round(HS,2)); q=Bag(); q.box(0,150,30,2,2,2,WL)
    for x,r in ((-15,9),(15,9)): ob(lathe([(0,0),(r,0),(r,36),(r-.5,36),(r-.5,.6),(0,.6)],GLS),(x,0,.02)); [ob(lathe([(r-.55,-.18),(r+.06,-.18),(r+.10,0),(r+.06,.18),(r-.55,.18),(r-.55,-.18)],RIM),(x,0,z)) for z in (36.1,.22)]
    w1=ob(lathe([(0,0),(8.44,0),(8.44,1),(0,1)],WA),(-15,0,.63)); w1.scale=(1,1,HB); w2=ob(lathe([(0,0),(8.44,0),(8.44,1),(0,1)],WA),(15,0,.63)); 
    for f in range(0,150): k=sm(min(1,max(0,(f-34)/72))); w2.scale=(1,1,max(.02,HS*k)); w2.keyframe_insert('scale',frame=f)
    J=lathe([(0,0),(.55,0),(.55,1),(0,1)],WA,24); jet=ob(J,(15,0,.7)); jet.scale=(1,1,38); jet.hide_render=True; jet.keyframe_insert('hide_render',frame=0); jet.hide_render=False; jet.keyframe_insert('hide_render',frame=33); jet.hide_render=True; jet.keyframe_insert('hide_render',frame=107)
    ob(tube([V((-15,7,41)),V((-9,5,45)),V((0,0,46.5)),V((9,-1,45.5)),V((15,0,43)),V((15,0,38.6))],1.0,STL));
    ob(tube([V((-15,7,41)),V((-15.6,6,38)),V((-15.6,5.6,20)),V((-15.6,5.4,3))],1.0,STL))
    for x,h,s in ((-15,HB,'1인당 국민소득'),(15,HS,'가계가 쓸 수 있는 돈')): 
        q=Bag(); q.box(x,-9.12,.63+h,8,.12,.22,RED); ob(q.mesh('mk')); e=ob(None,(x,-16.5,0),(-.25,0,0)); q=Bag(); q.box(0,0,2.4,21,.4,4.8,PAP); ob(q.mesh('tag'),parent=e); text(s,2.0,(0,-.21,2.4),INK,(math.pi/2,0,0),.004,e)
    def fn(t): e=ease(t,.2,.4); a=mix(-.34,.16,e); return V((74*math.sin(a),-74*math.cos(a),mix(30,24,e))),V((mix(-3,1,e),0,mix(17,16,e))),mix(34,34,e),V((0,-9,16)),.5
elif shot=='c24':   # 1만 원짜리 100장 = 100만 원. 21장만 앞으로 나온다
    BI=wear(mat('bi',(.20,.42,.27),.75),.5,.16); IV=mat('iv',(.60,.68,.54),.8); q=Bag(); q.box(0,0,0,6.6,3.0,.03,BI); q.box(0,0,.017,6.1,2.55,.006,IV); q.box(0,0,.021,4.6,1.7,.006,BI); q.cyl(1.4,0,.026,.62,.006,IV,28); BM=q.mesh('bill'); O=[]
    for r in range(10):
        for c in range(10): O.append(((c-4.5)*7.0,18.5-r*3.35))
    pick=set((r,c) for r in range(8,10) for c in range(10))|{(7,4)}; n=0; assert len(pick)==21
    tx=[]
    for i,(x,y) in enumerate(O):
        r,c=divmod(i,10); a=R.uniform(-.03,.03); o=ob(BM,(x,y,.04),(0,0,a)); t_=text('10000',.95,(-1.4,0,.026),IV,(0,0,0),.001,o)
        if (r,c) in pick:
            f0=26+n*2; n+=1; y1=y-9.5; key(o,f0,f0+20,(x,y,.04),(x,y1,.04)); 
            for f in range(f0,f0+21): k=(f-f0)/20; o.location.z=.04+2.2*math.sin(math.pi*k); o.keyframe_insert('location',index=2,frame=f)
    print('지폐 100장 중',n)
    LG=bpy.data.objects
    def fn(t): e=ease(t,.2,.42); return V((mix(-10,0,e),mix(-34,-30,e),mix(48,70,e))),V((mix(-3,0,e),mix(-4,-3.4,e),0)),mix(34,34,e),V((0,-10,0)),.9
elif shot in ('d05',):   # 쓸 수 있는 돈 봉투가 고지서에 파묻힌다
    e=ob(None,(0,0,.15),(0,0,.05)); q=Bag(); q.box(0,0,0,23,12,.3,KRA); ob(q.mesh('en'),parent=e); text('이번 달 쓸 수 있는 돈',1.5,(0,2.6,.16),INK,par=e); text('106만 5천 원',2.9,(0,-1.4,.16),RED,par=e)
    names=['월세','관리비','전기','가스','수도','통신비','약값','교통비','보험료','식비','대출 이자','병원비']; P=[(-13,8),(14,9),(-17,-5),(16,-7),(0,12),(-8,-13),(10,-14),(-24,3),(25,1),(-3,9),(20,-15),(3,-4)]
    for i,(x,y) in enumerate(P):
        o=ob(bend(10,15.5,PAP if i%2 else PAP2,i*3.7,.35),(0,0,300)); text(names[i],1.75,(0,5.0,.62),INK,par=o,ex=.004); q=Bag(); [q.box(-.6+.3*(k%2),1.8-k*1.5,.30+.12*(k>2),5.6-k*.7,.18,.012,INK) for k in range(4)]; q.box(0,3.6,.42,8,.12,.012,RED); ob(q.mesh('ln'),parent=o)
        a=R.uniform(-.7,.7); f0=12+int(i*7.2); z=1.0+i*.42; sx=R.uniform(-12,12)
        for f in range(f0,f0+20): k=min(1,(f-f0)/16); s=1-sm(k); o.location=(x*.62+sx*s*.6,y*.62-8*s,z+34*(1-k)**1.5); o.rotation_euler=(.5*s*math.sin(k*7),.4*s*math.cos(k*6),a+s*.9); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
        show(o,f0)
    def fn(t): f=t*119; j=V((noise.noise(V((f*.04,1,0))),noise.noise(V((f*.04,5,0))),noise.noise(V((f*.04,9,0)))))*.6; e=ease(t,.2,.4); return V((mix(-14,6,e),mix(-36,-46,e),mix(34,48,e)))+j,V((0,mix(1,-1,e),1)),mix(36,34,e),V((0,-3,2)),.45
elif shot=='d08':   # 서류의 한 줄에 형광펜이 그어진다
    ob(bend(21,29.7,PAP,2.2,.10),(1.5,1.5,.12),(0,0,.09)); pa=ob(None,(1.5,1.5,.24),(0,0,.09)); q=Bag(); q.box(0,9.3,0,17.4,.10,.01,INK); [q.box(-1.2+(k%3)*.5,-3.2-k*1.35,0,15-(k%3)*1.6,.22,.01,mat('gy%d'%k,(.35,.34,.31),.8)) for k in range(7)]; ob(q.mesh('ln'),parent=pa)
    text('2026년 3분기 가계 소득',1.75,(0,11.2,0),INK,par=pa); text('형편이 가장 어려운 다섯 집 중 한 집',1.0,(0,7.6,0),INK,par=pa); text('작년 소비쿠폰 때문에 더 줄어 보인다',1.12,(0,3.0,.05),INK,par=pa); text('일해서 번 돈도 줄었다',1.12,(0,.2,.05),INK,par=pa)
    HL=mat('hl',(1,.80,.02),.7,Alpha=.62); q=Bag(); q.box(.5,0,0,1,1.75,.004,HL); hl=ob(q.mesh('hl'),(-9.1,3.0,.02),(0,0,0),pa); pen=ob(None,(0,0,0),parent=pa); YL=mat('yl',(.85,.62,.02),.3); q=Bag(); q.cyl(0,0,.7,.42,1.4,YL,20,r2=.62); q.cyl(0,0,4.6,.95,6.6,YL,32); q.cyl(0,0,10.4,1.0,5.2,DRK,32); po=ob(q.mesh('pen'),(0,0,.05),(.5,.62,0),pen); bev(po,.06,2)
    for f in range(0,120): k=sm(min(1,max(0,(f-30)/38))); hl.scale=(max(.001,18.2*k),1,1); hl.keyframe_insert('scale',frame=f); u=sm(min(1,max(0,(f-8)/20))); o_=sm(min(1,max(0,(f-74)/22))); pen.location=(-9.1+18.2*k+10*o_+(1-u)*-5,3.0-(1-u)*9-6*o_,(1-u)*7+9*o_); pen.keyframe_insert('location',frame=f)
    D=3.5
    def fn(t): e=ease(t,.2,.4); return V((mix(-13,-5,e),mix(-27,-24,e),mix(27,24,e))),V((mix(0,1.5,e),mix(3,4,e),0)),mix(36,40,e),V((0,4.5,.2)),.4
elif shot in ('d09','d10'):   # 같은 자리. 작년에 얹혔던 쿠폰이 빠지고(d09), 그 밑의 월급봉투도 얇아진다(d10)
    BILL=wear(mat('bill',(.46,.56,.42),.8),1.2,.16); EDG=wear(mat('edg',(.56,.60,.50),.9),6,.35); BH=7.2; q=Bag(); q.box(0,0,.5,14,7,1,EDG); q.box(0,0,1.002,13.98,6.98,.004,BILL); q.box(0,0,.5,2.6,7.06,1.01,PAP); st=ob(q.mesh('st'),(0,0,.02)); st.scale=(1,1,BH); q=Bag(); [q.box(s*10.5,2.5,6,.5,.5,12,DRK) for s in (-1,1)]; q.box(0,2.5,.3,24,3,.6,DRK); q.box(0,2.5,BH+.03,20.6,.22,.16,RED); ob(q.mesh('ga')); text('일해서 번 돈',1.5,(0,-3.56,3.0),INK,(math.pi/2,0,0),.006)
    CP=mat('cp',(.70,.36,.03),.5); c=ob(None); q=Bag(); q.box(0,0,.6,14.6,7.6,1.2,CP); q.box(0,0,1.203,13.6,6.6,.006,PAP); o_=ob(q.mesh('cp'),parent=c); bev(o_,.08,2); text('소비쿠폰',2.5,(0,0,1.21),RED,par=c); text('소비쿠폰',.85,(0,-3.82,.6),PAP,(math.pi/2,0,0),.004,c); z0=BH+.05
    if shot=='d09':
        for f in range(0,120):
            a=min(1,max(0,(f-8)/16)); u=sm(min(1,max(0,(f-66)/34))); c.location=(44*u,-4*u,z0+26*(1-a)**2*(f<30)+9*math.sin(math.pi*min(1,u*1.1))*(u<1)); c.rotation_euler=(0,.35*u,.25*u); c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_euler',frame=f)
        show(c,8)
    else:
        for o in [c]+list(c.children): o.hide_render=True
        for f in range(0,120): k=sm(min(1,max(0,(f-30)/42))); st.scale=(1,1,BH*(1-.092*k)); st.keyframe_insert('scale',frame=f)
    def fn(t): 
        e=ease(t,.2,.4)
        if shot=='d09': return V((mix(-18,-12,e),mix(-46,-44,e),mix(21,20,e))),V((mix(0,2,e),0,5)),38,V((0,-3.5,5)),.5
        return V((mix(-12,-5,e),mix(-44,-26,e),mix(20,12.5,e))),V((mix(2,0,e),0,mix(5,5.6,e))),mix(38,42,e),V((0,-3.5,5)),.45
elif shot=='d13':   # 동전이 담긴 유리병. 높이가 22% 내려간다
    r=7.6; ob(lathe([(0,0),(r+.5,0),(r+.7,.6),(r+.7,21),(r-.2,23.4),(r-.2,25),(r-.7,25),(r-.7,23.2),(r+.2,20.8),(r+.2,.9),(0,.9)],GLS),(0,0,.02)); [ob(lathe([(a-.5,-.2),(a,-.2),(a+.08,0),(a,.2),(a-.5,.2),(a-.5,-.2)],RIM),(0,0,z)) for a,z in ((r+.02,25),(r+.62,.24))]; L0=17.5; L1=L0*.78; n=0
    CM=[lathe([(0,0),(1.28,0),(1.32,.04),(1.32,.17),(1.28,.21),(0,.21)],m,28) for m in (CO,CS)]
    lay=int(L0/.36)
    for k in range(lay):
        z=1.15+k*.36
        mine=[]
        for i in range(13): a=R.uniform(0,6.283); d=(r-1.35)*math.sqrt(R.random()); o=ob(CM[R.random()<.4],(d*math.cos(a),d*math.sin(a),z),(R.uniform(-.28,.28),R.uniform(-.28,.28),0)); n+=1; mine.append(o)
        if z>1.15+L1:
            f0=30+int((lay-k)*4.6)
            for o in mine: o.hide_render=False; o.keyframe_insert('hide_render',frame=0); o.hide_render=True; o.keyframe_insert('hide_render',frame=f0+R.randrange(0,5))
    print('동전',n); core=ob(lathe([(0,0),(r-2.4,0),(r-2.4,1),(0,1)],mat('core',(.10,.07,.03),.7),32),(0,0,1.0)); [setattr(core,'scale',(1,1,mix(L0-1.2,L1-1.2,sm(min(1,max(0,(f-30)/48))))) ) or core.keyframe_insert('scale',frame=f) for f in range(0,120)]
    q=Bag(); q.cyl(0,0,1.15+L0,r+.78,.12,RED,96); q.cyl(0,0,1.15+L0,r+.72,.14,RED,96); ring=lathe([(r+.72,-.08),(r+.86,-.08),(r+.86,.08),(r+.72,.08),(r+.72,-.08)],RED); ob(ring,(0,0,1.15+L0+.2)); e=ob(None,(17,-3,0),(-.25,0,-.2)); q=Bag(); q.box(0,0,2.6,14,.4,5.2,PAP); ob(q.mesh('tg'),parent=e); text('20대 가장의 집',1.55,(0,-.21,2.6),INK,(math.pi/2,0,0),.004,e)
    def fn(t): e=ease(t,.2,.42); a=mix(-.42,-.05,e); d=mix(62,46,e); return V((3+d*math.sin(a),-d*math.cos(a),mix(26,21,e))),V((mix(4,2.5,e),0,mix(10.5,12,e))),mix(35,36,e),V((0,-7,12)),.5
elif shot=='d14':   # 새로 늘어난 재산 = 금괴 27개. 22개(81.5%)가 위 칸으로 간다
    GO=mat('go',(.95,.62,.17),.24,Metallic=1); vv=[(x*a,y*b,z) for z,a,b in ((0,3.6,1.7),(1.7,3.1,1.3)) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]; d=bpy.data.meshes.new('ig'); d.from_pydata(vv,[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); d.materials.append(GO); t0=ob(d); bev(t0,.16,3); bpy.context.view_layer.update(); IG=bpy.data.meshes.new_from_object(t0.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t0)
    SZ=24; q=Bag(); q.box(0,6,SZ-.9,64,17,1.8,WD); [q.box(s*33,6,SZ/2+8,2,17,SZ+16,WD) for s in (-1,1)]; q.box(0,6,SZ+17,68,17,1.8,WD); q.box(0,15.1,SZ/2+8,64,.8,SZ+16,DRK); bev(ob(q.mesh('sh')),.2,2)
    def pyr(n,z0,wide):   # 아래 칸부터 차곡차곡
        o=[]; r_=0; left=n; c=wide
        while left>0: k=min(c,left); o+=[((i-(k-1)/2)*7.4-6,3+R.uniform(-.15,.15),z0+r_*1.75) for i in range(k)]; left-=k; r_+=1; c-=1
        return o
    A_=pyr(27,.03,7); T_=pyr(22,SZ+.03,7); top=list(range(26,4,-1)); assert len(A_)==27 and len(T_)==22; print('위로',len(top),'/ 27')
    B_=pyr(5,.03,5)
    for i,p in enumerate(A_):
        o=ob(IG,p,(0,0,R.uniform(-.03,.03)))
        if i in top:
            j=top.index(i); f0=20+j*3; q_=T_[j]
            for f in range(f0-1,f0+23): k=min(1,max(0,(f-f0)/22)); s=sm(k); y=mix(p[1],q_[1],s)-13*math.sin(math.pi*k)**.8*(0<k<1); o.location=(mix(p[0],q_[0],s),y,mix(p[2],q_[2],sm(min(1,k*1.15)))+2.0*math.sin(math.pi*k)); o.keyframe_insert('location',frame=f)
    for s_,z in (('상위 20%',SZ),('나머지 80%',0)):
        e=ob(None,(26,1,z),(-.18,0,-.12)); q=Bag(); q.box(0,0,2.1,10.5,.35,4.2,PAP); ob(q.mesh('tg'),parent=e); text(s_,1.75,(0,-.18,2.1),INK,(math.pi/2,0,0),.004,e)
    area((0,-22,SZ+13),(0,3,SZ+3),50,3,4200,(1,.80,.50))
    def fn(t): e=ease(t,.25,.42); return V((mix(-14,-4,e),mix(-62,-74,e),mix(12,28,e))),V((0,2,mix(6,21,e))),mix(38,34,e),V((0,0,mix(4,20,e))),.6
if shot in ('b02','d13','d09','d10'): put('potted_plant_04',-44,34,0,30,85)
camera(fn,D); render(shot,W_,SP,DIR,ONE,.1)
