# f03: 신생아실. 유리창 너머로 아기 침대가 줄지어 있고, 카메라가 창을 따라 옆으로 간다.  얼굴은 잡지 않는다.  단위 = 1m
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import noise
shot,W_,SP,DIR,ONE=args(); sc=reset(9); R=random
FLO=mat('flo',(.42,.44,.43),.18); WL=wear(mat('wl',(.62,.60,.54),.85),.7,.05); WHT=mat('wht',(.78,.78,.76),.4); STL=mat('stl',(.6,.61,.63),.22,Metallic=1); ACR=mat('acr',(.92,.97,1),.03,Transmission_Weight=1,IOR=1.04,Alpha=.34); EDGE=mat('edge',(.70,.88,.95),.1); MTR=mat('mtr',(.80,.80,.78),.9); SK=mat('skin',(.62,.36,.26),.6,Subsurface_Weight=.15); TY=mat('ty',(.05,.05,.05),.7); WOOD=mat('wood',(.42,.28,.16),.45); FRM=mat('frm',(.30,.32,.33),.35,Metallic=.7); GLS=mat('gls',(1,1,1),.0,Transmission_Weight=1,IOR=1.02,Alpha=.07)
BL=[wear(mat('bl%d'%i,c,.95),9,.07) for i,c in enumerate([(.72,.70,.64),(.50,.62,.70),(.72,.58,.56),(.72,.66,.50),(.54,.65,.57)])]
q=Bag(); q.box(0,4,-.05,40,16,.1,FLO); q.box(0,9.6,1.6,40,.1,3.2,WL); q.box(0,9.53,.06,40,.05,.12,WHT); q.box(0,4,3.25,40,16,.1,WHT)
for x in range(-18,19,6): q.box(x,9.52,1.75,2.6,.06,1.3,WOOD); q.box(x,9.48,1.75,2.44,.04,1.14,BL[1])
LP=glow('lp',(1,.94,.84),2.6); [q.box(x,y,3.19,2.2,.5,.03,LP) for x in range(-18,19,4) for y in (1.6,4.4,7.2)]
q.box(0,-.3,.46,40,.16,.92,WL); q.box(0,-.3,2.85,40,.16,.8,WL); [q.box(-20+i*4,-.3,1.68,.07,.12,1.56,FRM) for i in range(11)]; q.box(0,-.3,.95,40,.24,.05,FRM); q.box(0,-.3,2.43,40,.14,.05,FRM); ob(q.mesh('room'))
q=Bag(); q.box(0,-.3,1.68,40,.012,1.5,GLS); g=ob(q.mesh('glass'))
def lump(a,b,c,seed,m,amp=.14,p=2.4):   # 포대기: 살짝 울퉁불퉁한 타원 덩어리
    import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1)
    for v in bm.verts: d=1+amp*noise.noise(v.co*1.7+V((seed,0,0)))+amp*.45*noise.noise(V((v.co.x*2,v.co.y*7,v.co.z*7+seed))); v.co=V((v.co.x*a*d,v.co.y*b*d,v.co.z*c*d))
    d=bpy.data.meshes.new('l'); bm.to_mesh(d); bm.free(); d.materials.append(m); d.polygons.foreach_set('use_smooth',[True]*len(d.polygons)); return d
def cot():
    q=Bag(); q.box(0,0,.80,.46,.80,.03,WHT); q.box(0,0,.35,.42,.72,.02,WHT); [q.box(a*.20,b*.36,.45,.025,.025,.68,STL) for a in (-1,1) for b in (-1,1)]; [q.cyl(a*.20,b*.36,.05,.05,.03,TY,20,'x') for a in (-1,1) for b in (-1,1)]; [q.box(0,b*.36,.60,.40,.02,.02,STL) for b in (-1,1)]
    q.box(0,0,.845,.40,.72,.05,MTR); [q.box(a*.225,0,.94,.008,.76,.24,ACR) for a in (-1,1)]; [q.box(0,b*.375,.94,.44,.008,.24,ACR) for b in (-1,1)]; [q.box(a*.225,0,1.063,.022,.79,.014,EDGE) for a in (-1,1)]; [q.box(0,b*.38,1.063,.47,.022,.014,EDGE) for b in (-1,1)]; [q.box(a*.225,b*.378,.94,.014,.014,.24,EDGE) for a in (-1,1) for b in (-1,1)]; q.box(-.11,-.388,.93,.15,.004,.10,WHT); return q.mesh('cot')
C=cot(); BB=[[lump(.115,.235,.088,k*3.1+i,BL[i]) for k in range(3)] for i in range(5)]; HAT=[lump(.062,.064,.060,i*2.,BL[i],.04) for i in range(5)]; HEAD=lump(.056,.058,.055,9,SK,.03); n=0; f_=[]
for r_ in range(7):
    for c in range(26):
        x=(c-12.5)*.98+(r_%2)*.0; y=1.15+r_*1.18
        if c%9==8: continue
        o=ob(C,(x+R.uniform(-.03,.03),y+R.uniform(-.03,.03),0),(0,0,R.uniform(-.04,.04))); i=R.choices(range(5),(3,3,3,1,1))[0]; b=ob(R.choice(BB[i]),(x,y+.075,.945),(0,0,R.uniform(-.08,.08))); ob(HEAD,(x,y-.205,.938)); ob(HAT[i],(x,y-.232,.950)); n+=1; s0=R.uniform(0,6.28); T=R.uniform(44,60)
        for f in range(0,132,6): b.scale=(1,1,1+.025*math.sin(2*math.pi*f/T+s0)); b.keyframe_insert('scale',frame=f)   # 숨쉬기
print('침대',n)
area((0,4,3.1),(0,4,0),30,8,520,(1,.93,.82)); area((-7,-2.6,2.6),(0,1,1),3,1.4,30,(.75,.86,1)); world((.16,.17,.19),.6)
def f03(t): e=ease(t,.2,.3); x=mix(-5.2,1.6,e); return V((x,-1.75,mix(2.05,2.12,e))),V((x+mix(1.5,.7,e),2.9,mix(.62,.60,e))),mix(27,27,e),V((x+.8,1.8,.95)),4
camera(f03,5); render(shot,W_,SP,DIR,ONE,.15)
