# b07: 사람 없는 반도체 공장. 천장 레일의 운반차만 움직인다.  b09: 거대한 기계 앞에 한 사람의 뒷모습.  단위 = 1m
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
shot,W_,SP,DIR,ONE=args(); sc=reset(7); R=random; DUR=5; N=DUR*24
WHT=mat('white',(.62,.64,.66),.32); GRY=mat('grey',(.24,.25,.27),.4); DRK=mat('dark',(.025,.027,.032),.35); GLS=mat('glass',(.01,.014,.02),.06); STL=mat('steel',(.55,.56,.58),.28,Metallic=1); FLO=mat('floor',(.40,.42,.44),.13); SEAM=mat('seam',(.16,.17,.18),.4); BLU=mat('blue',(.03,.14,.42),.35); ORG=mat('foup',(.62,.24,.03),.22)
PAN=glow('pan',(.93,.97,1),2.6); SCR=glow('scr',(.12,.42,1),1.8); GRN=glow('grn',(.05,1,.25),5); AMB=glow('amb',(1,.45,.05),5); RED=glow('red',(1,.03,.02),5)
def tool(k):   # 공정 장비 네 종류. 앞면이 -y
    q=Bag(); w=(2.6,3.2,2.2,3.0)[k]; h=(2.7,2.9,2.5,2.8)[k]; q.box(0,1.4,h/2+.05,w,2.7,h-.1,WHT); q.box(0,1.4,.05,w-.12,2.6,.10,DRK); q.box(0,.035,h-.28,w-.1,.03,.30,GRY); q.box(0,.03,.62,w-.1,.03,.03,GRY)
    for x in [-w/2+(i+.5)*w/3 for i in range(3)]: q.box(x+w/6,.035,h/2,.012,.03,h-.4,GRY)
    if k in (0,1,3):   # 웨이퍼 통을 받는 자리
        for i in range(3 if w>2.8 else 2): x=(i-(1 if w>2.8 else .5))*.72; q.box(x,-.20,.86,.46,.42,.06,GRY); q.box(x,.02,1.12,.44,.03,.46,DRK); q.box(x,-.20,.42,.40,.34,.80,WHT); (R.random()<.7) and (q.box(x,-.20,1.06,.36,.32,.32,ORG),q.box(x,-.20,1.25,.16,.16,.05,DRK))
    q.box(-w/2+.42,.02,1.72,.52,.04,.34,DRK); q.box(-w/2+.42,-.004,1.72,.47,.012,.29,SCR); q.box(w/2-.62,.02,1.80,.8,.03,.46,GLS)
    q.cyl(w/2-.25,.5,h+.14,.03,.28,GRY,10); [q.cyl(w/2-.25,.5,h+.30+i*.09,.042,.085,m,14) for i,m in enumerate((GRN,AMB if k==2 else GRY,GRY))]
    for i in range(4): q.cyl(-w/2+.5+i*.5,2.0,h+.9,.07,1.9,STL,12)
    return q.mesh('tool%d'%k),w
TL=[tool(k) for k in range(4)]
def oht():   # 천장 운반차 + 매달린 웨이퍼 통
    q=Bag(); q.box(0,0,0,.62,.95,.30,WHT); q.box(0,-.48,0,.50,.02,.16,DRK); q.box(0,-.495,.02,.34,.012,.03,GRN); q.box(0,0,-.17,.46,.60,.05,GRY); [q.box(sx*.23,0,-.42,.03,.42,.46,GRY) for sx in (-1,1)]; q.box(0,0,-.46,.38,.36,.36,ORG); q.box(0,0,-.255,.18,.18,.05,DRK); q.box(0,0,.22,.12,.5,.14,STL); return q.mesh('oht')   # 메시만 돌려준다 (원점에 남는 물체가 없게)
OH=oht()
if shot=='b07':
    HW,L,CH=3.0,96,5.6; q=Bag(); q.box(0,L/2-6,-.05,2*HW+8,L+20,.1,FLO); [q.box(x,L/2-6,.0012,.008,L+20,.002,SEAM) for x in [i*.6 for i in range(-5,6)]]; [q.box(0,-10+i*.6*2,.0014,2*HW,.008,.002,SEAM) for i in range(88)]; [q.box(s*(HW-.35),L/2-6,.003,.07,L+20,.004,BLU) for s in (-1,1)]
    q.box(0,L/2-6,CH+.15,2*HW+8,L+20,.1,WHT)
    for j in range(42):
        for x in (-4.2,-1.4,1.4,4.2): q.box(x,-6+j*2.4,CH+.09,1.1,2.1,.02,PAN if abs(x)<2 or j%3==0 else WHT)
        q.box(0,-7.2+j*2.4,CH+.05,2*HW+8,.08,.10,GRY)
    q.box(0,L+3,CH/2,2*HW+8,.2,CH+.4,WHT); q.box(0,L+2.88,1.4,3.0,.04,2.6,GLS)
    for x in (-1.05,1.05): [q.box(x+d,L/2-6,4.62,.05,L+20,.12,STL) for d in (-.16,.16)]; [q.cyl(x,-6+j*2.4,5.13,.025,.92,GRY,8) for j in range(42)]
    ob(q.mesh('hall'))
    for s in (-1,1):
        y=-5
        while y<L: m,w=TL[R.randrange(4)]; ob(m,(s*HW,y+w/2,0),(0,0,-s*math.pi/2) if s>0 else (0,0,math.pi/2)); y+=w+R.choice((.12,.12,.5))
    for x,v,ph in ((-1.05,-9.0,0),(1.05,7.5,3)):   # 왼쪽은 다가오고 오른쪽은 멀어진다
        for i in range(12):
            o=ob(OH,(x,0,4.33),(0,0,0 if v<0 else math.pi)); y0=(i*11.5+ph)-(20 if v>0 else 0)
            for f in (-2,N+2): o.location.y=y0+v*f/24+(38 if v<0 else 0); o.keyframe_insert('location',frame=f)
            for fc in (o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(o.animation_data.action,'layers') else o.animation_data.action.fcurves): [setattr(k,'interpolation','LINEAR') for k in fc.keyframe_points]
    world((.55,.62,.70),.25)
    def b07(t): e=ease(t,.12,.2); y=mix(-3.5,15,e); return V((mix(-.55,.35,e)+.02*math.sin(t*9),y,mix(1.55,2.35,e))),V((mix(.2,-.1,e),y+14,mix(2.9,2.75,e))),23,V((0,y+11,2.6)),8
    camera(b07,DUR)
else:
    with bpy.data.libraries.load(TEX+'people.blend') as (a,b): b.objects=[n for n in a.objects if n.startswith('eric')][:1] or a.objects[:1]
    MW,MH,MD=26,13.5,9; q=Bag(); q.box(0,-10,-.05,90,90,.1,FLO); [q.box(-30+i*1.2,-10,.0012,.010,90,.002,SEAM) for i in range(51)]; [q.box(0,-50+i*1.2,.0014,90,.010,.002,SEAM) for i in range(60)]
    q.box(0,12.2,11,90,.3,22,WHT); [q.box(-42+i*6,12,11,.18,.2,22,GRY) for i in range(15)]; [q.box(0,12,z,90,.18,.18,GRY) for z in (4,8,16)]
    X=-MW/2; mods=[(5.2,13.5,9),(4.2,11.6,8.2),(7.0,12.8,9),(5.4,10.6,8),(4.2,13.0,8.6)]
    for k,(w,h,d) in enumerate(mods):   # 덩어리 다섯 개를 이어 붙인 큰 기계
        x=X+w/2; yf=6-d/2; q.box(x,6,h/2+.25,w-.10,d,h-.5,WHT); q.box(x,6,.13,w-.4,d-.3,.26,DRK); q.box(x,yf-.02,h-.75,w-.3,.05,.9,GRY if k%2 else BLU)
        for i in range(1,int(w/1.3)): q.box(x-w/2+i*w/int(w/1.3),yf-.01,h/2,.03,.05,h-1.4,GRY)
        for z in range(1,int(h/2.2)): q.box(x,yf-.012,z*2.2,w-.2,.05,.03,GRY)
        if k in (0,2): q.box(x,yf-.05,6.4,w*.62,.12,3.2,DRK); q.box(x,yf-.12,6.4,w*.58,.05,2.9,GLS)
        if k==2:
            for r_ in (1.35,1.05,.72): q.cyl(x,yf-.16-(1.35-r_)*.3,6.4,r_,.16,STL if r_!=1.05 else DRK,48,'y')
            q.cyl(x,yf-.42,6.4,.34,.10,SCR,40,'y')
        if k in (1,3,4): [q.box(x+dx,yf-.05,1.9,.95,.08,.62,DRK) or q.box(x+dx,yf-.095,1.9,.86,.02,.53,SCR) for dx in (-.7,.7)]
        for i in range(3): q.cyl(x-w*.3+i*w*.3,6,h+3.5,.26,7,STL,20); q.cyl(x-w*.3+i*w*.3,6,h+.12,.42,.24,GRY,20)
        q.cyl(x+w/2-.5,yf+.4,h+.35,.07,.7,GRY,10); [q.cyl(x+w/2-.5,yf+.4,h+.8+i*.26,.12,.24,m,16) for i,m in enumerate((GRN,GRY,GRY))]; X+=w
    for z in (3.6,8.9):   # 점검 통로와 난간
        q.box(0,.82,z,MW+1,1.1,.08,GRY); [q.box(0,.30,z+u,MW+1,.04,.04,STL) for u in (.55,1.08)]; [q.box(-13.3+i*1.4,.30,z+.56,.04,.04,1.08,STL) for i in range(20)]
    for x in (-7.5,7.5): [q.cyl(x+d,.1,6.2,.035,12.4,STL,10) for d in (-.26,.26)]; [q.box(x,.1,.35+i*.32,.5,.035,.035,STL) for i in range(37)]
    for x in range(-24,25,8): [q.box(x,y,21.6,4.6,.5,.1,PAN) for y in (-1,)]
    q.box(0,-10,22,90,90,.2,GRY); ob(q.mesh('machine'))
    p=b.objects[0]; o=ob(p.data,(0,-7.2,0),(0,0,math.pi+.05))
    for f in range(-2,N+20,20): o.rotation_euler=(math.radians(.3*math.sin(f*.05)),math.radians(.5*math.sin(f*.037)),math.pi+.05+math.radians(1.1*math.sin(f*.03))); o.keyframe_insert('rotation_euler',frame=f)
    q=Bag(); q.box(0,.86,3.50,25,.10,.05,PAN); q.box(0,.86,8.80,25,.10,.05,PAN); ob(q.mesh('strip'))
    area((0,-3.5,19),(0,3,5),24,2.5,2300,(.86,.93,1)); area((-24,-6,12),(0,2,6),5,9,1500,(.40,.62,1)); area((9,-15,10),(0,-7,1),2,2,420,(1,.84,.66)); world((.30,.42,.62),.045)
    def b09(t): e=ease(t,.2,.42); return V((mix(.35,-1.6,e),mix(-11.4,-31,e),mix(1.9,2.9,e))),V((0,mix(-7.2,0,e),mix(1.75,6.6,e))),mix(38,25,e),V((0,-7.2,1.5)),mix(3.2,9,e)
    camera(b09,DUR)
render(shot,W_,SP,DIR,ONE,0)
