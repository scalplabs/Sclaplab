# 큰 한국 지도 테이블.  c20: 서울, 세종, 대구 상가 건물(창 100개)의 꺼진 창 10, 23, 18개.  c22: 화성, 이천, 청주에만 불이 켜진다.  단위 = 1m (1도 = 1.6m)
import os,sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import noise
shot,W_,SP,DIR,ONE=args(); sc=reset(8); R=random; K=1.6; FONT=bpy.data.fonts.load(os.environ.get('JILJU') or H+'/Jilju.ttf')
def P(lon,lat): return (lon-127.8)*K,(lat-36.4)*K*1.24
def text(s,size,loc,m,rot=(math.pi/2,0,0),ex=.002,par=None): c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=FONT; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ex; c.materials.append(m); return ob(c,loc,rot,par)
SEA=wear(mat('sea',(.012,.022,.038),.28),1.2,.12); LD=wear(mat('ld',(.16,.165,.175),.7),1.4,.14); LD2=mat('ld2',(.07,.074,.08),.7); LT=mat('lt',(.82,.80,.74),.5); FRM=mat('frm',(.04,.04,.045),.4,Metallic=.6); BLD=wear(mat('bld',(.30,.29,.27),.7),4,.1); OFF=mat('off',(.012,.014,.018),.15); WD=mat('wd',(.09,.045,.025),.4)
for n,L in json.load(open(TEX+'world.json')):
    if n not in ('South Korea','North Korea','Japan'): continue
    c=bpy.data.curves.new(n,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; h=.10 if n=='South Korea' else .05; c.extrude=h/2; c.bevel_depth=.004; c.bevel_resolution=2
    for poly in L:
        for r in poly:
            r=[(max(120,x),min(41,y)) for x,y in r]; s=c.splines.new('POLY'); s.points.add(len(r)-1); s.use_cyclic_u=True
            for p,(x,y) in zip(s.points,r): p.co=(*P(x,y),0,1)
    c.materials.append(LD if n=='South Korea' else LD2); ob(c,(0,0,h/2))
q=Bag(); q.box(0,0,-.05,60,50,.1,SEA); ob(q.mesh('sea')); Z=.104
# 산맥: 남한 위에 낮은 굴곡
def inside(x,y,r): 
    k=False; j=len(r)-1
    for i in range(len(r)):
        if (r[i][1]>y)!=(r[j][1]>y) and x<(r[j][0]-r[i][0])*(y-r[i][1])/(r[j][1]-r[i][1])+r[i][0]: k=not k
        j=i
    return k
KR=max([o for o in json.load(open(TEX+'world.json')) if o[0]=='South Korea'][0][1],key=lambda p:len(p[0]))[0]; nx,ny=150,170; vv=[];ff=[]; ok=[]
for j in range(ny+1):
    for i in range(nx+1):
        lo,la=126+i*3.7/nx,34.2+j*4.4/ny; f=max(0,min(1,(lo-126.9)/1.4))*(.35+.65*max(0,min(1,(la-34.6)/1.6))); flat=min([1]+[max(0,(math.hypot(lo-a,(la-b)*1.2)-.16)/.22) for a,b in ((126.98,37.55),(127.29,36.5),(128.6,35.87),(126.95,37.2),(127.45,37.24),(127.45,36.64))]); h=max(0,noise.noise(V((lo*2.6,la*2.6,0)))+.5*noise.noise(V((lo*6,la*6,3)))+.3*noise.noise(V((lo*15,la*15,7)))+.15)*.20*f*flat; vv.append((*P(lo,la),Z-.006+h)); ok.append(inside(lo,la,KR) and all(inside(lo+dx,la+dy,KR) for dx,dy in ((.05,0),(-.05,0),(0,.05),(0,-.05))))
for j in range(ny):
    for i in range(nx): a=j*(nx+1)+i; f=(a,a+1,a+nx+2,a+nx+1); ff.append(f) if all(ok[k] for k in f) else None
d=bpy.data.meshes.new('mt'); d.from_pydata(vv,[],ff); d.materials.append(LD); d.polygons.foreach_set('use_smooth',[True]*len(ff)); ob(d)
def tag(x,y,s,sub=None): 
    e=ob(None,(x,y,Z),(-.30,0,0)); q=Bag(); q.box(0,0,.085,.44,.015,.17,LT); ob(q.mesh('tg'),parent=e); text(s,.115,(0,-.009,.085),mat('ink',(.04,.035,.03),.7),ex=.0008,par=e)
if shot=='c20':
    for nm,lo,la,off in (('서울',126.98,37.55,10),('세종',127.29,36.50,23),('대구',128.60,35.87,18)):
        x,y=P(lo,la); q=Bag(); w,h=.62,.80; q.box(x,y+.12,Z+h/2,w,.26,h,BLD); q.box(x,y+.12,Z+h+.012,w+.03,.29,.024,FRM); cells=[(r,c) for r in range(10) for c in range(10)]; dead=[]; Rr=random.Random(off*7)
        order=cells[:]; Rr.shuffle(order); dead=order[:off]; G=glow('on'+nm,(1,.70,.36),3.2); GD=glow('d'+nm,(1,.70,.36),3.2); em=GD.node_tree.nodes['Emission'].inputs[1]; f0={'서울':14,'세종':52,'대구':92}[nm]
        for f in range(f0-1,f0+16): k=sm(min(1,max(0,(f-f0)/14))); em.default_value=3.2*(1-k); em.keyframe_insert('default_value',frame=f)
        for r,c in cells: q.box(x-w/2+(c+.5)*w/10,y-.012,Z+.045+r*(h-.03)/10+.01,.043,.006,.052,GD if (r,c) in dead else G)
        ob(q.mesh('b')); tag(x+.02,y-.27,nm); a=area((x,y-.7,Z+.8),(x,y,Z+.2),.8,.4,9,(1,.78,.5)); assert len(set(dead))==off
    DD=6
    def cam(t):   # 서울에서 세종을 거쳐 대구까지 한 번에 옮겨 간다
        a,b,c=[V((*P(*p),0)) for p in ((126.98,37.55),(127.29,36.5),(128.6,35.87))]; u=ease(min(1,t/.5),.25,.35) if t<.5 else 1; v=ease(max(0,(t-.5)/.5),.25,.35); T=a.lerp(b,u).lerp(c,v); return V((T.x-.42,T.y-2.25,1.25)),V((T.x+.02,T.y,.44)),33,V((T.x,T.y,.4)),5
else:
    FW=mat('fw',(.55,.57,.60),.45)
    for i,(nm,lo,la) in enumerate((('화성',126.95,37.20),('이천',127.50,37.24),('청주',127.45,36.64))):
        x,y=P(lo,la); G=glow('g'+nm,(1,.76,.44),5); em=G.node_tree.nodes['Emission'].inputs[1]; q=Bag(); q.box(x,y+.1,Z+.09,.42,.22,.18,FW); q.box(x+.08,y+.12,Z+.22,.2,.12,.09,FW); [q.box(x,y-.014,Z+.035+k*.055,.38,.006,.020,G) for k in range(3)]; [q.cyl(x-.14+k*.06,y+.12,Z+.27,.013,.2,FW,14) for k in range(3)]
        for a in range(16):   # 둘레의 작은 가게들
            an=a*.3927+.2; rr=.42+.10*(a%2); X,Y=x+rr*math.cos(an),y+.1+rr*.85*math.sin(an)
            if Y<y-.16 and abs(X-x)<.28: continue
            q.box(X,Y,Z+.035,.075,.065,.07,BLD); q.box(X,Y-.034,Z+.03,.055,.004,.034,G)
        ob(q.mesh('f')); tag(x,y-.24,nm); l=bpy.data.lights.new('p','AREA'); l.size=.5; l.color=(1,.72,.40); ob(l,(x,y-.3,Z+.9),(.35,0,0)); f0=16+i*17
        for f in range(f0-1,f0+14): k=sm(min(1,max(0,(f-f0)/12))); em.default_value=.05+5*k; em.keyframe_insert('default_value',frame=f); l.energy=.6+16*k; l.keyframe_insert('energy',frame=f)
    DD=5
    def cam(t): e=ease(t,.2,.42); T=V((*P(127.32,36.98),.12)); d=mix(5.4,2.9,e); return T+V((mix(-1.3,.15,e),-d*.80,d*.60)),T,mix(34,34,e),T,5
area((-3,-2,5),(0,0,0),4,2,150,(.60,.75,1)); area((4,3,5),(0,0,0),5,2,110,(.60,.75,1)); world((.03,.045,.08),.8)
camera(cam,DD); render(shot,W_,SP,DIR,ONE,.3)
