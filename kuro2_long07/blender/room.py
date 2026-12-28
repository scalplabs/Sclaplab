# b03: 열 명이 있는 방. 한 사람 앞에만 10억, 벽에는 '평균 1억'.  b10: 사원증 100장 가운데 새 사원증이 24장에서 16장으로 준다.  단위 = 1m
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
shot,W_,SP,DIR,ONE=args(); sc=reset(3); R=random
FONT=bpy.data.fonts.load(os.environ.get('JILJU') or H+'/Jilju.ttf')
def text(s,size,loc,m,rot=(math.pi/2,0,0),ex=.004,par=None): c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=FONT; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ex; c.materials.append(m); return ob(c,loc,rot,par)
def photo(name,img,scale,val=1,sat=1,rough=.5):
    m=mat(name,(.5,.5,.5),rough); t=m.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; t.links.new(g.outputs['Object'],mp.inputs[0]); im=t.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(TEX+img); im.projection='BOX'; im.projection_blend=.2; t.links.new(mp.outputs[0],im.inputs[0]); h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=val; h.inputs['Saturation'].default_value=sat; t.links.new(im.outputs[0],h.inputs['Color']); t.links.new(h.outputs[0],b.inputs['Base Color']); return m
WOOD=photo('wood','wood_table_001_diff.jpg',.45,1.9,.75,.4); CON=photo('con','concrete_floor_02_diff.jpg',.3,.8,.5,.8); WHT=mat('wht',(.66,.64,.59),.5); DRK=mat('drk',(.02,.02,.024),.45); FRM=mat('frm',(.06,.06,.065),.4,Metallic=.6); INK=mat('ink',(.05,.045,.04),.7); GLS=mat('gls',(.015,.025,.05),.08)
if shot=='b03':
    with bpy.data.libraries.load(TEX+'props.blend') as (a,b): b.objects=[n for n in a.objects if n in ('metal_stool_01','potted_plant_01','potted_plant_02','drawer_cabinet','fancy_picture_frame_01','modern_ceiling_lamp_01','WoodenChair_01')]
    PR={o.name:o.data for o in b.objects}
    with bpy.data.libraries.load(TEX+'people.blend') as (a,b): b.objects=a.objects
    PP={o.name:o.data for o in b.objects}; WL=wear(mat('wl',(.24,.30,.28),.85),.8,.10); BILL=wear(mat('bill',(.62,.47,.20),.75),40,.18); EDGE=wear(mat('edge',(.66,.58,.40),.9),220,.35); BAND=mat('band',(.85,.84,.80),.6)
    RX,RY,HH=4.6,3.9,3.1; q=Bag(); q.box(0,0,-.10,2*RX+.5,2*RY+.5,.2,WOOD); q.box(0,RY+.1,HH/2,2*RX+.4,.2,HH,WL); [q.box(s*(RX+.1),-.05,HH/2,.2,2*RY-.1+.0,HH,WL) for s in (-1,1)]
    q.box(0,RY-.015,.07,2*RX,.03,.14,WHT); [q.box(s*(RX-.015),0,.07,.03,2*RY-.08,.14,WHT) for s in (-1,1)]
    q.box(-3.5,RY-.03,1.06,1.06,.06,2.12,WHT); q.box(-3.5,RY-.07,1.03,.90,.04,2.02,WOOD); q.cyl(-3.16,RY-.11,1.0,.025,.06,FRM,16,'y')   # 문
    q.box(RX-.03,.9,1.65,.06,1.9,1.4,WHT); q.box(RX-.07,.9,1.65,.04,1.76,1.26,GLS); q.box(RX-.095,.9,1.65,.02,.05,1.26,WHT)
    ob(q.mesh('room')); q=Bag(); q.box(0,0,-.35,400,400,.1,DRK); ob(q.mesh('void'))
    ob(PR['potted_plant_01'],(-4.1,-2.9,0)); ob(PR['potted_plant_02'],(4.0,3.3,0)); ob(PR['drawer_cabinet'],(3.0,3.62,0))
    SCR=mat('scr',(.02,.02,.024),.3); q=Bag(); q.box(0,RY-.05,2.02,3.1,.09,1.20,FRM); q.box(0,RY-.102,2.02,2.98,.02,1.08,SCR); ob(q.mesh('sign'))
    A1=glow('a1',(1,.95,.86),2.2); A2=glow('a2',(1,.03,.018),2.6); text('열 명의 평균',.24,(0,RY-.118,2.32),A1); text('1억 원',.52,(0,RY-.118,1.84),A2)
    for m,f0 in ((A1,70),(A2,78)):   # 벽의 평균 숫자가 켜진다
        k=m.node_tree.nodes['Emission'].inputs[1]; v=k.default_value
        for f,x in ((0,.0),(f0,.0),(f0+7,v)): k.default_value=x; k.keyframe_insert('default_value',frame=f)
    # 바닥 원 둘레에 열 명. 앞에는 저마다 작은 의자, 한 의자에만 돈
    ns=[n for n in sorted(PP) if n[:4] in ('eric','carl','clau','denn','soph','nath')]; RD=2.55; ME=6
    for i in range(10):
        a=2*math.pi*i/10+.31; x,y=RD*math.sin(a),-RD*math.cos(a)*.98; o=ob(PP[ns[(i*5+1)%len(ns)]],(x,y,0),(0,0,a+math.pi)); r0=o.rotation_euler[2]; s=R.uniform(0,6)
        for f in range(-2,150,18): o.rotation_euler=(0,math.radians(.5*math.sin(f*.05+s)),r0+math.radians(1.1*math.sin(f*.035+s))); o.keyframe_insert('rotation_euler',frame=f)
        sx,sy=x*.66,y*.66; st=ob(PR['metal_stool_01'],(sx,sy,0),(0,0,a)); 
        if i==ME: MX,MY,MA=sx,sy,a
    d=PR['metal_stool_01']; HT=max(v.co.z for v in d.vertices); print('의자 높이 %.2f'%HT); q=Bag()   # 5만 원권 200다발 = 10억
    n=0
    for k in range(10):
        for r_ in range(4):
            for c in range(5): x=(c-2)*.0735+R.uniform(-.001,.001); y=(r_-1.5)*.158; z=HT+.0235+.0056+k*.0114; q.box(y+R.uniform(-.001,.001),x,z,.154,.068,.0106,EDGE); q.box(y,x,z+.0054,.1535,.0675,.0006,BILL); q.box(y,x,z,.028,.0692,.0110,BAND); n+=1
    q2=n*500; assert q2==100000; print('다발',n,'=',q2,'만 원'); q.box(0,0,HT+.0115,.68,.42,.022,WOOD); ob(q.mesh('money'),(MX,MY,0),(0,0,MA))
    for x,y in ((-1.6,0),(1.6,0)): l=bpy.data.lights.new('p','AREA'); l.shape='DISK'; l.size=1.1; l.energy=95; l.color=(1,.84,.64); ob(l,(x,y,3.6))
    l=bpy.data.lights.new('s','SPOT'); l.energy=260; l.color=(1,.82,.55); l.spot_size=.55; l.spot_blend=.7; l.shadow_soft_size=.1; o=ob(l,(MX*.6,MY*.6,4.2)); o.rotation_euler=(V((MX,MY,.8))-o.location).to_track_quat('-Z','Y').to_euler()
    area((0,-7,6),(0,0,1),5,3,260,(.72,.82,1)); world((.06,.08,.13),.5)
    def b03(t):
        e=ease(min(1,t/.92),.2,.42); T0=V((MX,MY,HT+.08)); T=T0.lerp(V((0,.55,.95)),e); d=math.exp(mix(math.log(1.25),math.log(8.4),e)); n0=V((-.35,-1,.55)); n1=V((-.10,-1,.66)); return T+n0.lerp(n1,e).normalized()*d,T,mix(38,30,e),T0.lerp(V((0,0,1)),e),mix(5.6,11,e)
    camera(b03,6)
else:
    q=Bag(); WL=wear(mat('wl',(.17,.18,.19),.85),.8,.12); q.box(0,.10,1.6,14,.1,4.2,WL); q.box(0,-2,-.55,14,6,.1,CON); q.box(0,.0,1.62,3.56,.05,1.52,FRM); BRD=photo('brd','wood_table_001_diff.jpg',.5,2.6,.45,.6); q.box(0,-.028,1.62,3.48,.02,1.44,BRD); ob(q.mesh('wall'))
    def rrect(w,h,r,z,m,n=8):   # 모서리가 둥근 얇은 판
        vv=[]; 
        for cx,cz,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,1),(-w/2+r,-h/2+r,2),(w/2-r,-h/2+r,3)): vv+=[(cx+r*math.cos((a0+i/n)*math.pi/2),cz+r*math.sin((a0+i/n)*math.pi/2)) for i in range(n+1)]
        return [(x,z,c) for x,c in vv]
    def plate(par,w,h,r,y,t,m,x=0,z=0):
        P=rrect(w,h,r,0,m); N=len(P); me=bpy.data.meshes.new('pl'); me.from_pydata([(x+a,y-t/2,z+c) for a,_,c in P]+[(x+a,y+t/2,z+c) for a,_,c in P],[],[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]); me.materials.append(m); return ob(me,parent=par)
    NEW=mat('new',(.62,.022,.012),.35); OLD=mat('old',(.36,.37,.38),.45); CRD=mat('crd',(.78,.77,.73),.4); PIC=mat('pic',(.16,.18,.21),.6); PBG=mat('pbg',(.52,.56,.60),.6); LT=mat('lt',(.90,.88,.82),.6)
    NEWC=mat('newc',(.60,.03,.018),.4); WC,HC=.098,.142; DXX,DZZ=.166,.262
    def side(par,new,s):   # 사원증 한 면. s=-1 앞, +1 뒤
        e=ob(None,parent=par); e.rotation_euler=(0,0,0 if s<0 else math.pi); plate(e,WC-.004,.030,.004,-.0028,.0010,NEW if new else OLD,0,HC/2-.0175); plate(e,.050,.058,.004,-.0028,.0010,PBG,0,.012)
        q=Bag(); q.cyl(0,-.0038,.020,.0115,.0010,PIC,24,'y'); ob(q.mesh('hd'),parent=e); plate(e,.040,.020,.0095,-.0038,.0010,PIC,0,-.0065); text('신입' if new else '재직',.0235,(0,-.0034,HC/2-.0175),LT,ex=.0002,par=e); q=Bag(); q.box(0,-.0027,-.034,.058,.0008,.005,PIC); q.box(0,-.0027,-.046,.040,.0008,.004,OLD); ob(q.mesh('ln'),parent=e)
    cells=[(r,c) for r in range(5) for c in range(20)]; new=[(2,9),(3,10),(1,8)]
    while len(new)<24:
        p=R.choice(cells)
        if p not in new and sum(abs(p[0]-a)+abs(p[1]-b)<2 for a,b in new)<2: new.append(p)
    flip=[(2,9),(3,10)]+[p for p in new[3:] if abs(p[1]-9.5)>1][::3][:6]; assert len(new)==24 and len(flip)==8; print('새 사원증',len(new),'→',len(new)-len(flip),'/ 100')
    q=Bag()
    for r,c in cells:
        x=(c-9.5)*DXX; z=1.62+(r-2)*DZZ-.02; q.cyl(x,-.052,z+HC/2+.046,.0035,.034,FRM,12,'y'); [q.box(x+s*.006,-.062,z+HC/2+.024,.0075,.0015,.050,NEW if (r,c) in new and (r,c) not in flip else FRM) for s in (-1,1)]
        e=ob(None,(x,-.062,z)); two=(r,c) in flip; plate(e,WC,HC,.008,-.0011 if two else 0,.0022 if two else .0040,NEWC if (r,c) in new else CRD); two and plate(e,WC,HC,.008,.0011,.0022,CRD); isn=(r,c) in new; side(e,isn,-1); e.rotation_mode='XYZ'; w0=R.uniform(-.02,.02); e.rotation_euler=(0,w0,0)
        if (r,c) in flip:
            side(e,False,1); k=flip.index((r,c)); f0=(26,44)[k] if k<2 else 58+(k-2)*8
            for f in range(f0,f0+13): e.rotation_euler=(0,w0,math.pi*sm((f-f0)/12)); e.keyframe_insert('rotation_euler',frame=f)
    ob(q.mesh('hooks'))
    area((-1.4,-2.4,3.6),(0,0,1.7),2.4,1.0,150,(1,.85,.66)); area((2.4,-2.2,2.2),(0,0,1.5),1.6,2,70,(.66,.80,1)); world((.10,.13,.2),.35)
    def b10(t): e=ease(t,.18,.42); k=e**1.2; return V((mix(-.40,.15,e),mix(-1.0,-3.85,k),mix(1.72,1.64,e))),V((mix(-.02,0,e),0,mix(1.66,1.62,e))),mix(44,36,e),V((0,-.06,1.65)),mix(4.5,8,e)
    camera(b10,6)
render(shot,W_,SP,DIR,ONE,.1)
