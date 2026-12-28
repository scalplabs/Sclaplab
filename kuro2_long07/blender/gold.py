# b19: 열 명 중 한 명 앞에 금괴 83.7%.  b20: 나머지 아홉 앞에는 조금씩.  b21a: 집 열쇠, b21b: 치킨 상자.  단위 = 1m
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
shot,W_,SP,DIR,ONE=args(); sc=reset(19); R=random
with bpy.data.libraries.load(TEX+'people.blend') as (a,b): b.objects=a.objects
PP={o.name:o.data for o in b.objects}; FONT=bpy.data.fonts.load(os.environ.get('JILJU') or H+'/Jilju.ttf')
def text(s,size,loc,m,rot=(math.pi/2,0,0),ex=.004,par=None): c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=FONT; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ex; c.materials.append(m); return ob(c,loc,rot,par)
def photo(name,img,scale,val=1,sat=1,rough=.5):
    m=mat(name,(.5,.5,.5),rough); t=m.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; t.links.new(g.outputs['Object'],mp.inputs[0]); im=t.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(TEX+img); im.projection='BOX'; im.projection_blend=.2; t.links.new(mp.outputs[0],im.inputs[0]); h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=val; h.inputs['Saturation'].default_value=sat; t.links.new(im.outputs[0],h.inputs['Color']); t.links.new(h.outputs[0],b.inputs['Base Color']); return m
GOLD=[wear(mat('g%d'%i,c,.24,Metallic=1),14,.10) for i,c in enumerate([(.88,.56,.14),(.84,.50,.11),(.92,.62,.19)])]; WOOD=photo('wood','wood_table_001_diff.jpg',.5,1.7,.8,.35); CON=photo('con','concrete_floor_02_diff.jpg',.16,.55,.5,.35); STO=photo('sto','concrete_floor_02_diff.jpg',.12,.75,.5,.8); DRK=mat('drk',(.02,.02,.024),.45); FRM=mat('frm',(.06,.06,.065),.4,Metallic=.6)
def ingot(k):   # 사다리꼴 금괴 25 x 8 x 4 cm를 2배로 키운 것
    L,W,HH=.50,.17,.085; t_=.80; v=[(-L/2,-W/2,0),(L/2,-W/2,0),(L/2,W/2,0),(-L/2,W/2,0),(-L/2*.93,-W/2*t_,HH),(L/2*.93,-W/2*t_,HH),(L/2*.93,W/2*t_,HH),(-L/2*.93,W/2*t_,HH)]
    me=bpy.data.meshes.new('ing'); me.from_pydata(v,[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); me.materials.append(GOLD[k]); o=ob(me); bev(o,.008,2); bpy.context.view_layer.update(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return m2
if shot in ('b19','b20'):
    IG=[ingot(k) for k in range(3)]
    TOT=1000; TOP=837; REST=[62,50,33,4,3,3,3,3,2]   # 뒤의 여섯은 금괴 두세 개뿐(가진 주식 1천만 원 미만)
    assert sum(REST)==TOT-TOP; print('한 사람',TOP,'개, 나머지 아홉',sum(REST),'개')
    HX,HY=17,30; q=Bag(); q.box(0,8,-.05,2*HX,2*HY,.1,CON); q.box(0,HY+6,7,2*HX,.4,14,STO)   # 창고 같은 큰 방
    for s in (-1,1):
        q.box(s*HX,8,7,.4,2*HY,14,STO)
        for i in range(7): q.box(s*(HX-.5),-18+i*8,7,1.0,1.2,14,STO)
    for i in range(7): q.box(0,-18+i*8,13.6,2*HX,.7,.8,FRM)
    TB=.80; TW=17; q.box(0,0,TB-.05,TW,1.7,.10,WOOD); [q.box(x,0,TB/2-.05,.14,1.3,TB-.1,DRK) for x in (-8,-4.8,-1.6,1.6,4.8,8)]; q.box(0,.0,.12,TW-1,.10,.06,DRK); ob(q.mesh('room'))
    XS=[-7.4+i*1.38 for i in range(9)]; X1=6.6   # 아홉 사람, 그리고 끝에 한 사람
    def pile(cx,n,cols):   # 층마다 방향을 엇갈려 쌓는다. 한 층 = cols개
        left=n; z=TB; k=0; c=cols
        while left>0:
            m=min(left,c); rows=max(1,round(c*.17/1.0)) if c>6 else 1; per=math.ceil(c/rows)
            for i in range(m):
                r_=i//per; j=i%per; a=(j-(per-1)/2)*.178; b_=(r_-(rows-1)/2)*.515
                x,y,rot=(a,b_,math.pi/2) if k%2==0 else (b_,a,0)
                if rows==1 and k%2: x,y,rot=a*0+(j-(per-1)/2)*.0,(j-(per-1)/2)*.178,0
                ob(IG[R.randrange(3)],(cx+x+R.uniform(-.006,.006),y-.25*(rows==1)+R.uniform(-.006,.006),z+.0005),(0,0,rot+R.uniform(-.025,.025)))
            left-=m; z+=.0862; k+=1
        return z
    top=0
    # 큰 무더기: 한 층 27개(3줄 x 9) x 31층 = 837
    z=TB
    for k in range(31):
        for r_ in range(3):
            for j in range(9): a=(j-4)*.1735; b_=(r_-1)*.522; x,y,rot=(a,b_,math.pi/2) if k%2==0 else (b_,a,0); ob(IG[R.randrange(3)],(X1+x+R.uniform(-.004,.004),y+R.uniform(-.004,.004),z+.0005),(0,0,rot+R.uniform(-.012,.012))); top+=1
        z+=.0862
    assert top==TOP; print('큰 무더기 높이 %.2f m'%(z-TB))
    for x,n in zip(XS,REST): pile(x,n,3)
    ns=sorted(PP); who=[n for n in ns if n[:4] in ('eric','carl','clau','denn','soph','nath')]
    for i,x in enumerate(XS+[X1]):
        o=ob(PP[who[(i*5+2)%len(who)]],(x,-1.55 if i<9 else -1.75,0),(0,0,math.pi+R.uniform(-.12,.12))); r0=o.rotation_euler[2]; s=R.uniform(0,6)
        for f in range(-2,170,18): o.rotation_euler=(0,math.radians(.5*math.sin(f*.05+s)),r0+math.radians(1.0*math.sin(f*.035+s))); o.keyframe_insert('rotation_euler',frame=f)
    HD=glow('hd',(1,.82,.58),14); q=Bag()
    for x in XS+[X1]: q.cyl(x,0,(13.6+(4.4 if x<6 else 4.95))/2,.012,13.6-(4.4 if x<6 else 4.95),DRK,8); q.cyl(x,0,4.35 if x<6 else 4.9,.22,.16,DRK,24,r2=.08); q.cyl(x,0,4.265 if x<6 else 4.815,.17,.012,HD,24)
    ob(q.mesh('lamps'))
    for x in XS: l=bpy.data.lights.new('s','SPOT'); l.energy=620; l.color=(1,.78,.52); l.spot_size=.95; l.spot_blend=.7; l.shadow_soft_size=.12; ob(l,(x,0,4.2))
    l=bpy.data.lights.new('s','SPOT'); l.energy=3600; l.color=(1,.82,.58); l.spot_size=1.15; l.spot_blend=.6; l.shadow_soft_size=.2; ob(l,(X1,0,4.75))
    area((X1-3,-6,3.2),(X1,0,2.2),2.5,2.5,260,(1,.86,.66)); area((0,22,12),(0,30,5),24,4,5200,(.45,.62,1)); area((-8,-14,9),(-2,0,1),10,6,1500,(.66,.78,1)); area((-4,-3.2,4.5),(-2,0,.9),10,.8,420,(1,.84,.64)); world((.05,.07,.12),.8)
    def b19(t):   # 무더기를 가까이서 돌다가 물러나면 긴 식탁과 열 명이 드러난다
        e=ease(t,.2,.42); T=V((mix(X1,.9,e),0,mix(2.2,1.70,e))); a=mix(.62,.30,e); d=math.exp(mix(math.log(4.6),math.log(12.6),e)); return T+V((math.sin(a)*d,-math.cos(a)*d,mix(.3,1.9,e))),T,mix(35,27,e),V((T.x,-.3,1.6)),9
    def b20(t): e=ease(t,.15,.35); x=mix(-7.0,2.4,e); return V((x-.9,-3.6,1.92)),V((x+.5,-.1,.98)),32,V((x+.3,-.2,.9)),3.4
    camera(globals()[shot],{'b19':6,'b20':5}[shot])
else:   # b21: 왼쪽 집 열쇠, 오른쪽 치킨 상자. 앞 3초는 열쇠, 뒤는 상자
    q=Bag(); q.box(0,.1,-.02,2.6,1.4,.04,WOOD); ob(q.mesh('top')); STL=mat('stl',(.62,.60,.56),.25,Metallic=1); BRS=mat('brs',(.72,.48,.18),.28,Metallic=1); RED=mat('red',(.50,.02,.012),.5); CRM=mat('crm',(.80,.72,.55),.7); INK=mat('ink',(.05,.04,.03),.6)
    HS=wear(mat('hs',(.72,.69,.62),.6),20,.06); RF=mat('rf',(.32,.05,.03),.55); GL=glow('gl',(1,.74,.40),2.2); X=-.55
    q=Bag(); q.box(X,.10,.10,.24,.17,.20,HS); q.box(X-.075,.013,.055,.05,.006,.11,WOOD); [q.box(X+dx,.013,zz,.045,.006,.045,GL) for dx,zz in ((.0,.07),(.07,.07),(-.07,.150),(.0,.150),(.07,.150))]; q.box(X+.06,.14,.29,.03,.03,.09,RF); bev(ob(q.mesh('hsb')),.002,2)
    rf=bpy.data.meshes.new('roof'); W2,D2=.138,.105; vv=[]; [vv.extend([(-W2,-D2,z0),(W2,-D2,z0),(W2,D2,z0),(-W2,D2,z0),(-W2,0,z0+.085),(W2,0,z0+.085)]) for z0 in (.2005,.212)]; rf.from_pydata(vv,[],[(0,4,5,1),(3,2,5,4),(6,7,11,10),(9,10,11,8),(0,1,7,6),(2,3,9,8),(0,6,10,4),(4,10,9,3),(1,5,11,7),(5,2,8,11)]); rf.materials.append(RF); ob(rf,(X,.10,0)); g2=bpy.data.meshes.new('gb'); g2.from_pydata([(s*.1195,b,c) for s in (-1,1) for b,c in ((-.085,.2),(.085,.2),(0,.27))],[],[(0,1,2),(3,5,4)]); g2.materials.append(HS); ob(g2,(X,.10,0))
    def ring(c,r,w,m,rot=(0,0,0)): bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=w,major_segments=48,minor_segments=12,location=c,rotation=rot); o=bpy.context.object; o.data.materials.append(m); [setattr(p,'use_smooth',True) for p in o.data.polygons]; return o
    ring((X+.03,-.115,.0022),.017,.0014,STL)
    for a,m in ((-.5,BRS),(.15,STL)):   # 열쇠 두 개
        k=ob(None,(X+.03,-.115,.0035 if a>0 else .0068),(0,0,a)); q=Bag(); q.cyl(.040,0,0,.014,.0024,m,32); q.box(.079,0,0,.052,.0072,.0022,m); [q.box(.080+i*.0055,-.0050,0,.0034,.0040+.0012*(i%2),.0020,m) for i in range(5)]; q.box(.0215,0,0,.011,.0045,.0022,m); bev(ob(q.mesh('key'),parent=k),.0004,2)
    X=.55; q=Bag(); a_=-.22; bx=ob(None,(X,.10,0),(0,0,a_)); q.box(0,0,.055,.26,.20,.11,CRM); q.box(0,-.1008,.055,.262,.0015,.05,RED); q.box(.1308,0,.055,.0015,.202,.05,RED); q.box(0,0,.1115,.266,.206,.004,CRM); bev(ob(q.mesh('box'),parent=bx),.0025,2); text('치킨',.040,(0,-.1022,.055),CRM,ex=.0002,par=bx); text('치킨',.075,(0,0,.1138),RED,(0,0,0),.0002,bx)
    ALU=mat('alu',(.70,.70,.70),.25,Metallic=1); q=Bag(); cx,cy=X-.21,.03; q.cyl(cx,cy,.060,.033,.104,RED,48); q.cyl(cx,cy,.0045,.027,.009,ALU,48,r2=.033); q.cyl(cx,cy,.1155,.033,.007,ALU,48,r2=.028); q.cyl(cx,cy,.1195,.0285,.0015,ALU,48); q.box(cx,cy-.008,.1212,.013,.022,.0012,ALU); q.box(cx,cy-.0325,.060,.0,.0,.0,ALU); ob(q.mesh('can'))   # 음료 캔
    NAP=mat('nap',(.80,.79,.76),.9); q=Bag(); [q.box(X-.02+R.uniform(-.001,.001),-.115,.0006+i*.0011,.12,.12,.0009,NAP) for i in range(6)]; ob(q.mesh('nap'),(0,0,0)); q=Bag(); [q.box(X-.045+i*.012,-.12,.0098,.006,.19,.005,WOOD) for i in range(2)]; bev(ob(q.mesh('chop')),.0008,1)
    q=Bag(); q.box(0,1.9,.5,6,.05,3,STO); ob(q.mesh('bk')); area((-.9,-.3,.9),(-.5,0,.05),.35,.35,7,(1,.80,.56)); area((.95,-.3,.9),(.5,0,.05),.35,.35,7,(1,.80,.56)); area((0,.9,1.1),(0,0,0),1.6,.3,6,(.60,.75,1)); world((.06,.08,.13),.5)
    def b21a(t): e=ease(t,.2,.5); T=V((-.535,-.02,.108)); return T+V((mix(.36,.16,e),mix(-.90,-.82,e),mix(.32,.27,e))),T,mix(34,37,e),V((-.52,-.03,.06)),6
    def b21b(t): e=ease(t,.2,.5); T=V((.47,.0,.055)); return T+V((mix(-.30,-.14,e),mix(-.86,-.78,e),mix(.34,.28,e))),T,mix(44,47,e),V((.46,-.03,.06)),6
    camera(globals()[shot],2.5)
render(shot,W_,SP,DIR,ONE,.1)
