# 책상 두 개, 봉투 두 개.  b11(둘 다), b12(왼쪽: 5만 원권 114다발), b15(오른쪽: 20만 8천 원), b16(같은 길이 물관 두 개).  단위 = 1m
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import noise
shot,W_,SP,DIR,ONE=args(); sc=reset(11); R=random
with bpy.data.libraries.load(TEX+'props.blend') as (a,b): b.objects=a.objects
PR={o.name:o.data for o in b.objects}
def put(n,x,y,z=0,deg=0,s=1): o=ob(PR[n],(x,y,z),(0,0,math.radians(deg))); o.scale=(s,)*3; return o
FONT=bpy.data.fonts.load(os.environ.get('JILJU') or H+'/Jilju.ttf')
def text(s,size,loc,m,rot=(0,0,0),ex=.0002,par=None): c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=FONT; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ex; c.materials.append(m); return ob(c,loc,rot,par)
def photo(name,img,scale,val=1,sat=1,rough=.5):
    m=mat(name,(.5,.5,.5),rough); t=m.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; t.links.new(g.outputs['Object'],mp.inputs[0]); im=t.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(TEX+img); im.projection='BOX'; im.projection_blend=.2; t.links.new(mp.outputs[0],im.inputs[0]); h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=val; h.inputs['Saturation'].default_value=sat; t.links.new(im.outputs[0],h.inputs['Color']); t.links.new(h.outputs[0],b.inputs['Base Color']); return m
WOOD=photo('wood','wood_table_001_diff.jpg',.55,2.2,.75,.38); FLO=photo('flo','concrete_floor_02_diff.jpg',.35,.6,.5,.4); WAL=wear(mat('wal',(.23,.24,.25),.85),.8,.12); FRM=mat('frm',(.03,.03,.034),.4,Metallic=.6); WHT=mat('wht',(.68,.67,.64),.5); DRK=mat('drk',(.012,.012,.014),.35); SCR=glow('scr',(.10,.24,.55),.9); GLS=mat('gls',(.012,.02,.035),.06)
KRA=wear(mat('kraft',(.50,.33,.17),.8),9,.10); PAP=wear(mat('pap',(.80,.77,.69),.8),9,.05); INK=mat('ink',(.05,.04,.035),.7); RED=mat('red',(.55,.015,.01),.7); BILL=wear(mat('bill',(.62,.47,.20),.75),40,.18); BAND=mat('band',(.85,.84,.80),.6); EDGE=wear(mat('edge',(.66,.58,.40),.9),220,.35)
TH=.75; DX=1.04
q=Bag(); q.box(0,0,-.05,16,14,.1,FLO); q.box(0,2.6,1.7,16,.1,3.4,WAL); q.box(0,2.53,.06,16,.03,.12,FRM); q.box(0,0,3.45,16,14,.1,WAL)
for x in (-5.4,5.4): q.box(x,2.53,1.75,2.6,.06,1.7,WHT); q.box(x,2.49,1.75,2.45,.04,1.55,GLS); q.box(x,2.465,1.75,.05,.03,1.55,WHT)
for s in (-1,1):   # 책상
    x=s*DX; q.box(x,.35,TH-.02,1.9,.85,.04,WOOD); [q.box(x+a*.88,.35+c*.36,(TH-.04)/2,.05,.05,TH-.04,FRM) for a in (-1,1) for c in (-1,1)]; q.box(x+.66,.42,.34,.42,.6,.60,WHT); [q.box(x+.66,.112,.16+i*.19,.38,.015,.17,WHT) or q.box(x+.66,.098,.21+i*.19,.12,.012,.012,FRM) for i in range(3)]
    mx=x+s*.42; q.box(mx,.60,TH+.012,.24,.18,.02,FRM); q.cyl(mx,.63,TH+.12,.018,.22,FRM,12); q.box(mx,.61,TH+.33,.62,.03,.37,DRK); q.box(mx,.592,TH+.33,.59,.008,.34,SCR)
    q.box(mx,.27,TH+.010,.40,.13,.018,FRM); [q.box(mx-.18+i*.0277,.225+j*.030,TH+.021,.022,.023,.007,DRK) for i in range(14) for j in range(4)]
    for i in range(4): q.box(x-s*.74+R.uniform(-.01,.01),.60,TH+.012+i*.024,.22,.30,.022,(WHT,FRM,WHT,KRA)[i])
ob(q.mesh('office'))
for s in (-1,1): put('modern_arm_chair_01',s*DX,1.35,0,0,.95)
q=Bag(); q.cyl(-DX+.02,.62,TH+.05,.040,.10,WHT,32); q.cyl(-DX+.02,.62,TH+.1005,.034,.001,INK,32); q.cyl(DX+.02,.62,TH+.05,.040,.10,WHT,32); q.cyl(DX+.02,.62,TH+.1005,.034,.001,INK,32); bev(ob(q.mesh('mugs')),.003,2)
put('potted_plant_01',-3.3,2.0); put('drawer_cabinet',3.35,2.2); (shot!='b16') and put('wall_clock',0,2.54,2.45)
def bundle(q,x,y,z,l=.154,w=.068,t=.0112): q.box(x,y,z,w,l,t-.0006,EDGE); q.box(x,y,z+t/2-.0002,w-.0008,l-.0008,.0006,BILL); q.box(x,y,z,w+.0012,.028,t+.0008,BAND)
# 왼쪽: 다발 114개가 든 큰 서류 봉투. 폭 5줄 x 깊이 2줄 x 11층 = 110 + 위에 4
EX,EY=-DX-.18,.17; ew,el,eh=.40,.36,.134; N1=0; q=Bag()
for k in range(11):
    for i in range(5):
        for j in range(2): bundle(q,EX-.148+i*.074+R.uniform(-.0012,.0012),EY-.085+j*.162-(.022 if j==0 else 0)+R.uniform(-.004,.004),TH+.007+k*.01135); N1+=1
for i,(dx,dy,dg) in enumerate(((-.31,-.13,12),(-.305,-.125,-6),(.27,-.17,-20),(.275,-.165,4))): 
    p=Bag(); bundle(p,0,0,0); ob(p.mesh('b'),(EX+dx,EY+dy,TH+.0062+(i%2)*.0115),(0,0,math.radians(dg))); N1+=1
ob(q.mesh('bundles')); print('다발',N1,'=',N1*500,'만 원'); assert N1==114
def pillow(name,w,l,h,m,nu=90,nv=80):   # 속이 꽉 찬 봉투: 옆과 뒤는 둥글게 부풀고 앞은 열려 있다
    vv=[];ff=[];me=bpy.data.meshes.new(name)
    for j in range(nv+1):
        v=j/nv; y=(v-.5)*l; back=(1-max(0,(v-.80)/.20)**4)**.5 if v<1 else 0
        for i in range(nu+1):
            a=math.pi*i/nu; c=-math.cos(a); s_=math.sin(a); X=math.copysign(abs(c)**.30,c)*w/2; Z=(abs(s_)**.22)*h*(back*.985+.015)
            n=noise.fractal(V((X*13,y*13,Z*13)),1,2,3)*.0042+noise.noise(V((X*5,y*30,3)))*.0018*(1-v); vv.append((X*(1+n*.6),y,max(.0004,Z+n*(Z/h)**.5 if Z>0 else 0)))
    for j in range(nv):
        for i in range(nu): a=j*(nu+1)+i; ff.append((a,a+1,a+nu+2,a+nu+1))
    me.from_pydata(vv,[],ff); me.materials.append(m); [setattr(p,'use_smooth',True) for p in me.polygons]; return me
e=ob(pillow('fat',ew+.050,el+.03,eh+.012,KRA),(EX,EY+.040,TH+.001)); so=e.modifiers.new('s','SOLIDIFY'); so.thickness=.0011; so.offset=1
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update(); BV=BVHTree.FromObject(e,bpy.context.evaluated_depsgraph_get())
def print_on(t,size,x,y,m):   # 글씨를 봉투 굴곡에 그대로 인쇄한다
    o=text(t,size,(0,0,0),m,ex=0); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm,faces=bm.faces)
    for _ in range(3): bmesh.ops.subdivide_edges(bm,edges=[d for d in bm.edges if d.calc_length()>size*.12],cuts=1); bmesh.ops.triangulate(bm,faces=bm.faces)
    for v in bm.verts: h=BV.ray_cast(V((v.co.x+x-e.location.x,v.co.y+y-e.location.y,1)),V((0,0,-1)))[0]; v.co=V((v.co.x+x,v.co.y+y,h.z+e.location.z+.0007))
    bm.to_mesh(me); ob(me)
print_on('한 사람 성과급',.030,EX,EY+.105,INK); print_on('5억 7천만 원',.062,EX,EY+.030,RED); print_on('2027년 추산, 세금 떼기 전',.020,EX,EY-.040,INK)
# 오른쪽: 얇은 봉투. 5만 원권 네 장과 천 원권 여덟 장이 조금 나와 있다
SX,SY=DX-.20,.14; g=ob(None,(SX,SY,TH+.001),(0,0,math.radians(-7))); q=Bag()
for i in range(12): q.box(R.uniform(-.0015,.0015),-.062-i*.0016,.0011+i*.00022,.068,.150,.00018,BILL if i>7 else EDGE)
ob(q.mesh('few'),(0,0,0),parent=g); q=Bag(); q.box(0,.012,.0046,.112,.215,.0008,PAP); q.box(0,.012,.0004,.112,.215,.0006,PAP); q.box(-.0557,.012,.0025,.0006,.215,.0042,PAP); q.box(.0557,.012,.0025,.0006,.215,.0042,PAP); q.box(0,.1192,.0025,.112,.0006,.0042,PAP); ob(q.mesh('thin'),parent=g)
text('한 달 평균 성과급·상여금',.0092,(0,.074,.0053),INK,par=g); text('20만',.030,(0,.030,.0053),RED,par=g); text('8천 원',.030,(0,-.006,.0053),RED,par=g); text('2025년 중소기업',.0092,(0,-.045,.0053),INK,par=g)
# 벽의 물관 두 개. 길이는 같고 물의 양만 다르다 (721 : 404)
if shot=='b16':
    TUB=bpy.data.materials.new('tub'); TUB.use_nodes=True; p=TUB.node_tree.nodes['Principled BSDF']; p.inputs['Transmission Weight'].default_value=1; p.inputs['Roughness'].default_value=.03; p.inputs['IOR'].default_value=1.12; p.inputs['Base Color'].default_value=(.95,.98,1,1); WAT=mat('wat',(.006,.14,.46),.08); WAT.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.01,.20,.70,1); WAT.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.55; TL_=4.0; x0=-2.0; LAB=mat('lab',(.85,.83,.78),.6)
    for z,v,nm,s_ in ((2.18,721,'300명 넘는 회사','721만 원'),(1.42,404,'그보다 작은 회사','404만 원')):
        q=Bag(); q.cyl(0,2.30,z,.120,TL_+.02,TUB,48,'x'); ob(q.mesh('tube')); q=Bag(); [q.cyl(x,2.30,z,.150,.07,FRM,40,'x') for x in (x0-.04,-x0+.04)]; [q.box(x,2.45,z,.05,.22,.05,FRM) for x in (x0-.04,-x0+.04)]; ob(q.mesh('caps'))
        q=Bag(); q.cyl(.5,0,0,.104,1,WAT,48,'x'); o=ob(q.mesh('water'),(x0,2.30,z)); full=TL_*v/721
        for f in range(0,60): o.scale=(max(.001,full*ease(min(1,f/50),.15,.45)),1,1); o.keyframe_insert('scale',frame=f)
        text(nm,.135,(x0+.62,2.538,z+.27),LAB,(math.pi/2,0,0),.004); text(s_,.20,(-x0-.50,2.538,z+.28),RED if v==404 else LAB,(math.pi/2,0,0),.004)
    # 막대 비율 확인: 404/721 = 0.560
area((-DX-.2,-.4,2.9),(-DX,.3,TH),1.1,.8,46,(1,.80,.56)); area((DX+.1,-.4,2.9),(DX,.3,TH),1.1,.8,30,(.86,.93,1)); area((0,-4,3.2),(0,2,1.4),6,2,70,(.70,.82,1)); area((0,1.3,3.3),(0,2.6,1.6),5,.4,38 if shot=='b16' else 20,(1,.86,.68)); world((.10,.14,.22),.5)
def b11(t): e=ease(t,.2,.4); return V((mix(.25,-.05,e),mix(-3.1,-2.75,e),mix(2.0,1.88,e))),V((0,.35,.92)),32,V((0,.2,.8)),8
def b12(t): e=ease(t,.15,.45); T=V((EX+.01,EY-.02,TH+.07)); return T+V((mix(.75,.22,e),mix(-1.35,-.60,e),mix(.72,.56,e))),T,mix(34,40,e),T+V((0,-.02,.07)),mix(5.6,8,e)
def b15(t):   # 두꺼운 봉투에서 얇은 봉투로 옆으로 넘어간다
    a=ease(min(1,t/.55),.25,.4); b=ease(min(1,max(0,(t-.45)/.55)),.3,.45); T0=V((EX,EY,TH+.07)); T1=V((SX,SY-.01,TH+.004)); T=T0.lerp(T1,a); p=T0.lerp(T1,a)+V((mix(.1,0,a),mix(-1.0,-.82,a),mix(.74,.66,a))); return p.lerp(T1+V((.03,-.30,.36)),b),T,mix(36,42,b),T,mix(4.5,7,b)
def b16(t): e=ease(t,.2,.4); return V((mix(.22,-.10,e),mix(-2.9,-2.7,e),1.72)),V((0,2.3,1.78)),32,V((0,2.3,1.8)),8
D={'b11':2.5,'b12':6,'b15':6,'b16':6}[shot]; camera(globals()[shot],D); render(shot,W_,SP,DIR,ONE,.1)
