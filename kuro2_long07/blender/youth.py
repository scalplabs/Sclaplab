# d11~d12: 채용 게시판 앞을 꽉 채운 청년들.  단위 = 1m
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
shot,W_,SP,DIR,ONE=args(); sc=reset(21); R=random
with bpy.data.libraries.load(TEX+'people.blend') as (a,b): b.objects=[n for n in a.objects if not n.startswith('mei') and n!='nathan0']
PP=[o.data for o in b.objects]
FLO=mat('floor',(.22,.22,.225),.28); wear(FLO,.35,.22,.14); CONC=wear(mat('conc',(.17,.18,.19),.85),.12,.07); STL=mat('steel',(.10,.105,.115),.5,Metallic=.5); BRD=mat('board',(.045,.085,.075),.9); FRM=mat('frame',(.30,.31,.32),.35,Metallic=.8); PAP=wear(mat('paper',(.78,.77,.72),.85),3,.05); OLD=wear(mat('old',(.30,.30,.29),.9),3,.1); INK=mat('ink',(.05,.05,.06),.8); REDI=mat('redink',(.50,.012,.010),.7); LET=glow('let',(1,.96,.90),3.2)
FONT=bpy.data.fonts.load(os.environ.get('JILJU') or H+'/Jilju.ttf')
def text(s,size,m,ex=.0):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=FONT; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ex; c.materials.append(m); return c
HW,DP,HT=46,104,21   # 홀 반폭, 깊이, 높이
q=Bag(); q.box(0,-DP/2,-.25,2*HW,DP+2,.5,FLO); ob(q.mesh('floor'))
q=Bag(); q.box(0,.5,HT/2,2*HW,1,HT,CONC); [q.box(s*(HW+.5),-DP/2,HT/2,1,DP,HT,CONC) for s in (-1,1)]; q.box(0,-DP/2,HT+.5,2*HW,DP,1,STL)
for i in range(9):   # 기둥과 천장 트러스
    y=-6-i*12
    for s in (-1,1): q.box(s*(HW-1),y,HT/2,1.6,1.6,HT,CONC)
    for z in (HT-.6,HT-2.6): q.box(0,y,z,2*HW-2,.22,.22,FRM)
    for k in range(23): x=-44+k*4; q.box(x,y,HT-1.6,.12,.12,2,FRM)
ob(q.mesh('hall'))
# 게시판: 붙은 공고는 적고, 대부분 마감이거나 빈자리
q=Bag(); BW,BH,Z0=64,11.4,2.6; q.box(0,-.25,Z0+BH/2,BW,.4,BH,BRD)
for s in (-1,1): q.box(s*(BW/2+.12),-.3,Z0+BH/2,.3,.6,BH+.5,FRM); q.box(0,-.3,Z0+BH/2+s*(BH/2+.12),BW+.5,.6,.3,FRM)
MA=text('마감',.62,REDI)
for i in range(42):
    for j in range(7):
        x=-BW/2+1.55+i*1.49+R.uniform(-.05,.05); z=Z0+.95+j*1.58+R.uniform(-.05,.05); u=R.random(); a=R.uniform(-.03,.03)
        if u<.14: m=PAP
        elif u<.62: m=OLD
        else: q.box(x,-.47,z+.55,.06,.05,.06,FRM); continue
        q.box(x,-.47,z,1.05,.02,1.32,m); q.box(x,-.485,z+.42,.72,.012,.14,INK)
        for k in range(5): q.box(x-.06*(k%2),-.485,z+.18-k*.13,.78-.12*(k%2),.012,.035,INK)
        if m is OLD: o=ob(MA,(x,-.505,z-.05),(math.pi/2,R.uniform(-.35,.1),0))
ob(q.mesh('board')); ob(text('채용 공고',2.6,LET,.12),(0,-.35,Z0+BH+2.2),(math.pi/2,0,0))
# 천장 조명: 줄마다 따로 끌 수 있다
rows=[]; PW=560
for i in range(8):
    y=-12-i*12; m=glow('pan%d'%i,(1,.80,.58),3.2); q=Bag(); ls=[]
    for x in (-30,-15,0,15,30): q.box(x,y,HT-3.1,8,.7,.12,m)
    ob(q.mesh('panel'))
    for x in (-27,0,27): l=area((x,y,HT-3.4),(x,y,0),20,3,PW,(1,.78,.55)); ls.append(l.data)
    rows.append((m,ls))
for x in (-22,0,22): area((x,-9,HT-3),(x,0,Z0+BH/2-1),16,1.5,3600,(.90,.95,1))
# 사람: 게시판을 보고 빽빽하게 선 뒷모습. 서로 겹치지 않게 칸마다 한 명
n=0; PW_=[d for d in PP for _ in range(3 if d.name[:4] in ('eric','carl','denn') else 1)]
for r_ in range(84):
    for c in range(88):
        x=(c-43.5)*.84+(r_%2)*.42+R.uniform(-.12,.12); y=-5.5-r_*.93+R.uniform(-.13,.13)
        if abs(x)>HW-3 or R.random()<.05+max(0,(r_-76)/9): continue
        o=ob(R.choice(PW_),(x,y,0)); z=math.pi+R.gauss(0,.20); z+=R.choice((-1,1))*R.uniform(.5,1.1) if R.random()<.08 else 0; ph=R.uniform(0,6.28); T=R.uniform(70,120); A_=R.uniform(.5,1.1)
        for f in range(-4,152,26): w=2*math.pi*f/T+ph; o.rotation_euler=(math.radians(.45*A_*math.sin(w*.8+1)),math.radians(.7*A_*math.sin(w)),z+math.radians(1.6*A_*math.sin(w*.6+2))); o.keyframe_insert('rotation_euler',frame=f)
        n+=1
print('사람 수',n)
world((.4,.55,.9),.035)
if shot=='d12':   # 뒤에서부터 불이 한 줄씩 꺼진다
    for i,(m,ls) in enumerate(reversed(rows)):
        if i>5: break
        f=22+i*15; e=m.node_tree.nodes['Emission'].inputs[1]
        for fr,k in ((0,1),(f,1),(f+4,.09)):
            e.default_value=3.2*k; e.keyframe_insert('default_value',frame=fr)
            for l in ls: l.energy=PW*k; l.keyframe_insert('energy',frame=fr)
def d11(t):   # 사람들 어깨 뒤에서 시작해 떠오르며 끝없는 군중과 게시판을 본다
    e=ease(t,.2,.4); T=V((mix(-3,0,e),mix(-6,-10,e),mix(4.8,4.5,e))); return V((mix(-13,-3,e),mix(-52,-88,e),mix(2.7,13.8,e))),T,mix(34,28,e),T,16
def d12(t):
    e=ease(t,.2,.4); T=V((0,-10,mix(4.5,5.5,e))); return V((mix(-3,2,e),mix(-88,-97,e),mix(13.8,16,e))),T,mix(28,27,e),T,16
camera(globals()[shot],5); render(shot,W_,SP,DIR,ONE,0)
