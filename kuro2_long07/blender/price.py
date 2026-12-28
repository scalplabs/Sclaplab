# 칩 상자와 가격 큐브.  a06: 상자 수는 같은데 가격 큐브만 60% 커진다.  a07: 상자는 어두워지고 큐브만 남는다.
# e07: 다시 같은 자리.  e08: 상자는 그대로, 큐브만 쪼그라든다.  단위 = 1m
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
shot,W_,SP,DIR,ONE=args(); sc=reset(6); R=random
FONT=bpy.data.fonts.load(os.environ.get('JILJU') or H+'/Jilju.ttf')
def text(s,size,loc,m,rot=(math.pi/2,0,0),ex=.004,par=None): c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=FONT; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ex; c.materials.append(m); return ob(c,loc,rot,par)
def photo(name,img,scale,val=1,sat=1,rough=.5):
    m=mat(name,(.5,.5,.5),rough); t=m.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; t.links.new(g.outputs['Object'],mp.inputs[0]); im=t.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(TEX+img); im.projection='BOX'; im.projection_blend=.2; t.links.new(mp.outputs[0],im.inputs[0]); h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=val; h.inputs['Saturation'].default_value=sat; t.links.new(im.outputs[0],h.inputs['Color']); t.links.new(h.outputs[0],b.inputs['Base Color']); return m
CON=photo('con','concrete_floor_02_diff.jpg',.22,.62,.5,.32); STO=photo('sto','concrete_floor_02_diff.jpg',.16,.7,.5,.85); WD=photo('wd','wood_table_001_diff.jpg',.6,2.6,.6,.7); FRM=mat('frm',(.05,.05,.055),.4,Metallic=.6); YEL=mat('yel',(.62,.38,.03),.5); WHT=mat('wht',(.70,.69,.66),.5); INK=mat('ink',(.05,.045,.04),.7)
CRT=wear(mat('crt',(.40,.27,.15),.85),5,.10); TAPE=mat('tape',(.62,.52,.34),.35); BLUE=mat('blu',(.02,.10,.34),.5); CHIP=mat('chip',(.02,.022,.028),.3); GLD=mat('gld',(.85,.60,.22),.25,Metallic=1); GRN=mat('grn',(.02,.12,.06),.4)
# 창고: 선반이 양옆 뒤로 이어지고 가운데가 비어 있다
q=Bag(); q.box(0,6,-.05,34,34,.1,CON); q.box(0,16,5,34,.3,10,STO); [q.box(x,15.75,5,.5,.4,10,STO) for x in range(-15,16,5)]; [q.box(s*2.9,4,.003,.09,14,.004,YEL) for s in (-1,1)]
for x in (-13.6,-8.2,8.2,13.6):
    for y in (4.5,9.5,14):
        for px in (-2.2,2.2): [q.box(x+px,y+dy,2.6,.09,.09,5.2,BLUE) for dy in (-.5,.5)]
        for z in (.2,1.9,3.6): q.box(x,y,z,4.5,1.15,.10,YEL if z>1 else FRM); [q.box(x-1.65+i*1.1+R.uniform(-.04,.04),y+R.uniform(-.05,.05),z+.05+h/2,.92,.86,h,CRT) for i in range(4) for h in (R.uniform(.7,1.25),) if R.random()<.86]
for i in range(7): q.box(0,-7+i*3.6,9.4,34,.18,.5,FRM)
ob(q.mesh('hall'))
def crate(k):   # 칩 상자. 앞면에 칩 그림표
    q=Bag(); q.box(0,0,.225,.60,.45,.45,CRT); q.box(0,0,.4506,.10,.452,.0016,TAPE); q.box(0,-.2256,.40,.10,.0012,.10,TAPE); q.box(.0,-.2258,.20,.26,.0016,.20,WHT); q.box(0,-.2272,.20,.105,.0016,.105,CHIP); q.box(0,-.2284,.20,.05,.0012,.05,GLD)
    for i in range(5): u=-.04+i*.02; [q.box(s*.060,-.2270,.20+u,.014,.0012,.007,GLD) for s in (-1,1)]; [q.box(u,-.2270,.20+s*.060,.007,.0012,.014,GLD) for s in (-1,1)]
    o=ob(q.mesh('crate')); bev(o,.004,2); bpy.context.view_layer.update(); m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return m
CM=crate(0); cnt={}
def pallet(cx,cy):   # 4 x 2 x 3 = 24상자
    q=Bag(); [q.box(cx,cy-.42+i*.21,.13,2.54,.13,.024,WD) for i in range(5)]; [q.box(cx+dx,cy,.06,.10,1.0,.11,WD) for dx in (-1.1,0,1.1)]; ob(q.mesh('pal')); n=0
    for k in range(3):
        for i in range(4):
            for j in range(2): ob(CM,(cx+(i-1.5)*.622+R.uniform(-.006,.006),cy+(j-.5)*.472+R.uniform(-.006,.006),.1435+k*.4525),(0,0,R.uniform(-.02,.02))); n+=1
    return n
PL,PR_,PY=-1.75,1.75,0; BOTH=shot in ('a06','a07'); n2=pallet(PR_,PY); n1=pallet(PL,PY) if BOTH else n2; assert n1==n2==24; print('상자',n1,n2)
# 가격 큐브: 안에서 빛나는 유리 덩어리, 속에 금화가 찬 느낌
def cubemat(name,e):
    m=mat(name,(.55,.022,.012),.18); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.05,.02,1); b.inputs['Emission Strength'].default_value=e; return m
CB=cubemat('cube',.42); LT=glow('lt',(1,.96,.90),3.0)
B0=.70; ZT=.1435+3*.4525
def cube(cx,sz0):
    e=ob(None,(cx,PY,ZT+.012)); q=Bag(); q.box(0,0,.5,1,1,1,CB); o=ob(q.mesh('cube'),parent=e); bev(o,.045,5); [setattr(p,'use_smooth',True) for p in o.data.polygons]; g=ob(None,(cx,PY,ZT+.012)); text('값',.40,(0,-B0/2-.002,0),LT,ex=.004,par=g); text('값',.40,(B0/2+.002,0,0),LT,(math.pi/2,0,math.pi/2),.004,g); e.scale=(sz0,)*3; g.location.z+=sz0/2; TX[e.name]=g; return e
def height(e,k,f=None):   # 큐브는 위로만 자라고, 글씨는 비율을 지킨 채 가운데에 남는다
    g=TX[e.name]; e.scale=(B0,B0,B0*k); g.location.z=ZT+.012+B0*k/2; u=min(1,k*B0*.86/.42); g.scale=(u,1,u)
    if f is not None: [o.keyframe_insert(p,frame=f) for o,p in ((e,'scale'),(g,'scale'),(g,'location'))]
TX={}
c1=cube(PL,B0) if shot in ('a06','a07') else None; c2=cube(PR_,B0)

def sign(cx,t):   # 앞에 세운 팻말
    e=ob(None,(cx,-1.02,0),(-.16,0,0)); q=Bag(); q.box(0,0,.27,1.12,.025,.30,FRM); q.box(0,-.0135,.27,1.07,.002,.25,WHT); [q.box(s*.42,.03,.13,.03,.03,.26,FRM) for s in (-1,1)]; ob(q.mesh('sg'),parent=e); text(t,.150,(0,-.0150,.27),INK,ex=.0008,par=e)
if BOTH: sign(PL,'앞 분기'); sign(PR_,'2026년 1분기')
def spin(e,s0,s1,f0,f1,over=0):
    for f in range(0,f1+14):
        k=sm(min(1,max(0,(f-f0)/(f1-f0)))); w=over*math.sin(min(1,max(0,(f-f1)/12))*math.pi)*(1 if f>f1 else 0); height(e,mix(s0,s1,k)+w,f)
def lights():
    a=area((-3.6,-4.4,5.2),(0,0,1),2.4,2.4,520,(1,.84,.64)); b=area((4.6,-3.0,4.0),(1,0,1),1.6,2.6,260,(.62,.78,1)); c=area((0,5,8.6),(0,0,.6),8,2,430,(.75,.86,1)); d=area((0,11,8.4),(0,13,2),22,2,900,(.58,.74,1)); return [a,b,c,d]
LG=lights(); world((.05,.07,.12),.6)
if shot=='a06':
    spin(c2,1,1.6,44,86,.03); D=7
    def cam(t): e=ease(t,.15,.4); return V((mix(-2.3,1.5,e),mix(-6.3,-7.4,e),mix(1.75,1.85,e))),V((mix(-.7,.25,e),0,mix(1.05,1.18,e))),mix(33,33,e),V((0,-.4,1.1)),6
elif shot=='a07':
    height(c2,1.6); D=5
    for l in LG:
        e0=l.data.energy
        for f in range(26,63): l.data.energy=e0*mix(1,.022,sm((f-26)/36)); l.data.keyframe_insert('energy',frame=f)
    p=bpy.data.lights.new('p','POINT'); p.energy=26; p.color=(1,.10,.05); p.shadow_soft_size=.4; ob(p,(PR_,-1.1,ZT+.7))
    def cam(t): e=ease(t,.2,.45); return V((mix(1.5,1.15,e),mix(-7.4,-4.4,e),mix(1.85,1.95,e))),V((mix(.25,PR_,e),0,mix(1.18,1.72,e))),mix(33,38,e),V((PR_,-.4,1.7)),5
elif shot=='e07':
    height(c2,1.6); D=4
    def cam(t): e=ease(t,.2,.4); return V((mix(.2,1.0,e),mix(-7.4,-5.4,e),1.75)),V((mix(.9,PR_-.1,e),0,mix(1.15,1.32,e))),mix(31,33,e),V((PR_,-.4,1.3)),5.5
else:
    spin(c2,1.6,.26,30,78,.0); D=5; em=CB.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f in range(30,95): em.default_value=mix(.42,.03,sm((f-30)/64)); em.keyframe_insert('default_value',frame=f)
    for l in LG:
        e0=l.data.energy
        for f in range(36,97): l.data.energy=e0*mix(1,.42,sm((f-36)/60)); l.data.keyframe_insert('energy',frame=f)
    def cam(t):   # 달리 줌: 상자 크기는 그대로인데 뒤 배경이 밀려난다
        e=ease(t,.2,.4); d=mix(8.6,4.1,e); T=V((PR_-.1,0,1.22)); n=V((-.10,-1,.07)).normalized(); return T+n*d,T,33*d/5.6,V((PR_,-.3,1.3)),5
camera(cam,D); render(shot,W_,SP,DIR,ONE,.1)
