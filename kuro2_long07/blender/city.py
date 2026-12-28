# 흰 모형 도시.  c09: 아파트 한 칸에만 불이 켜진다.  d15: 건물 열 채, 창 1,000개 가운데 470개가 한 건물에.  b05: 열 칸 계단에서 회사는 여덟 칸, 사람은 두 칸.  단위 = 1m
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
shot,W_,SP,DIR,ONE=args(); sc=reset(12); R=random; FONT=bpy.data.fonts.load(os.environ.get('JILJU') or H+'/Jilju.ttf')
def text(s,size,loc,m,rot=(math.pi/2,0,0),ex=.02,par=None): c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=FONT; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ex; c.materials.append(m); return ob(c,loc,rot,par)
W0=wear(mat('w0',(.46,.47,.49),.75),.06,.06); W1=mat('w1',(.36,.37,.39),.7); WN=mat('wn',(.10,.115,.14),.18); FL=wear(mat('fl',(.30,.31,.33),.55),.05,.08); FRM=mat('frm',(.05,.05,.055),.4,Metallic=.6); D=5
q=Bag(); q.box(0,0,-.5,3000,3000,1,FL); ob(q.mesh('gr'))
if shot=='c09':
    WR=glow('wr',(1,.66,.30),9); em=WR.node_tree.nodes['Emission'].inputs[1]; q=Bag(); hero=None
    def apt(q,x,y,w,h,main=False):
        fl=int(h/3); nw=int(w/3.4); q.box(x,y,h/2,w,11,h,W0); q.box(x,y,h+.4,w+.4,11.4,.8,W1); q.box(x+w*.25,y,h+2.2,5,5,2.8,W0)
        for f in range(fl):
            q.box(x,y-5.75,f*3+.12,w,.7,.24,W1); q.box(x,y-6.05,f*3+.65,w,.08,.85,W0)
            for i in range(nw): hit=main and f==9 and i==4; q.box(x-w/2+(i+.5)*w/nw,y-5.53,f*3+1.75,w/nw-.7,.08,1.75,WR if hit else WN)
        return (x-w/2+4.5*w/nw,y-5.6,9*3+1.7)
    hero=apt(q,0,0,41,57,True)
    for i in range(-9,10):
        for j in range(-1,14):
            x=i*62+R.uniform(-3,3)+(j%2)*28; y=j*46+R.uniform(-3,3)
            if abs(x)<52 and abs(y)<34 or (j<0 and abs(x)<120): continue
            apt(q,x,y,R.choice((27,34,41)),R.choice((36,45,54,60,66)))
    ob(q.mesh('city')); l=area((hero[0],hero[1]-1.6,hero[2]),(hero[0],hero[1],hero[2]),2.6,1.8,0,(1,.62,.28)); l.visible_camera=False
    for f in range(0,120): k=0 if f<34 else (.7 if f<36 else .15 if f<39 else sm(min(1,(f-39)/10))); em.default_value=.02+9*k; em.keyframe_insert('default_value',frame=f); l.data.energy=260*k; l.data.keyframe_insert('energy',frame=f)
    area((-160,-200,220),(0,0,20),140,140,520000,(.62,.77,1)); area((200,-60,90),(0,0,30),90,60,120000,(.75,.85,1)); world((.045,.07,.12),.9)
    def cam(t): e=ease(t,.2,.45); a=mix(.75,.12,e); d=math.exp(mix(math.log(190),math.log(40),e)); T=V((mix(4,hero[0],e),mix(0,hero[1],e),mix(30,hero[2],e))); return T+V((d*math.sin(a),-d*math.cos(a),mix(70,5,e))),T,mix(33,34,e),T,11
elif shot=='d15':
    WR=glow('wr',(1,.68,.34),4.2); CO=glow('co',(.75,.85,1),2.0); q=Bag(); n=0; T_=[59,59,59,59,59,59,59,59,58]; assert sum(T_)+470==1000
    def blk(x,y,w,d,h,nx,nf,k,m):   # 창 nx x nf 칸 중 k칸만 불이 켜진다
        global n; q.box(x,y,h/2,w,d,h,W0); q.box(x,y,h+.3,w+.5,d+.5,.6,W1); cells=[(f,i) for f in range(nf) for i in range(nx)]; lit=set(R.sample(cells,k)); n+=k
        for f,i in cells: q.box(x-w/2+(i+.5)*w/nx,y-d/2-.05,(f+.6)*h/nf,w/nx*.62,.12,h/nf*.56,m if (f,i) in lit else WN)
    blk(0,10,34,24,150,10,47,470,WR); xs=[-150,-116,-82,-48,46,80,114,148,182]
    for x,k in zip(xs,T_): blk(x+R.uniform(-3,3),6+R.uniform(-5,8),24,18,R.uniform(30,42),8,12,k,CO)
    print('켜진 창',n,'한 건물',470); assert n==1000; ob(q.mesh('city')); q=Bag()
    for i in range(230): x,y=R.uniform(-520,520),R.uniform(70,620); h=R.uniform(14,40); q.box(x,y,h/2,R.uniform(16,30),R.uniform(16,30),h,W1)
    ob(q.mesh('back')); area((0,-60,60),(0,0,30),60,40,60000,(1,.70,.40)); area((-200,-260,260),(0,40,20),180,180,420000,(.55,.72,1)); world((.03,.05,.09),.8); D=6
    def cam(t): e=ease(t,.22,.42); d=math.exp(mix(math.log(62),math.log(330),e)); T=V((mix(0,10,e),0,mix(120,58,e))); a=mix(-.45,-.10,e); return T+V((d*math.sin(a),-d*math.cos(a),mix(8,52,e))),T,mix(33,32,e),T,16
else:   # b05
    STP=wear(mat('stp',(.34,.34,.35),.8),.6,.1); STB=mat('stb',(.02,.13,.50),.6); STO=mat('sto',(.50,.20,.03),.6); BL=glow('bl',(.70,.86,1),2.2); q=Bag(); RISE,RUN,WID=.46,1.5,7.5
    for i in range(10): h=(i+1)*RISE; q.box(i*RUN,0,h/2,RUN,WID,h,STP); q.box(i*RUN-RUN/2+.06,0,h+.006,.12,WID,.012,FRM)
    ob(q.mesh('st')); NUM=mat('num',(.75,.75,.72),.6)
    for i in range(10): text(str(i+1),.30,(i*RUN-RUN/2-.012,-WID/2+.5,(i+.5)*RISE),NUM,(math.pi/2,0,-math.pi/2),.004); text(str(i+1),.40,(i*RUN,-WID/2-.012,(i+.62)*RISE if i else .23),NUM,(math.pi/2,0,0),.004)
    co=ob(None); q=Bag(); q.box(0,0,1.45,1.25,2.6,2.9,W0); q.box(0,0,2.95,1.35,2.7,.12,FRM); [q.box(-.64,-1.0+j*.5,.35+k*.42,.03,.34,.26,BL) for j in range(5) for k in range(6)]; [q.box(-.40+j*.4,-1.31,.35+k*.42,.26,.03,.26,BL) for j in range(3) for k in range(6)]; q.box(0,-1.36,2.62,1.0,.08,.34,STB); ob(q.mesh('co'),parent=co); text('회사',.30,(0,-1.41,2.62),NUM,ex=.01,par=co)
    with bpy.data.libraries.load(TEX+'people.blend') as (a,b): b.objects=['eric0']
    pe=ob(b.objects[0].data,(0,-2.55,0),(0,0,math.pi*1.5)); pe.rotation_mode='XYZ'
    def step(o,y,f0,n_,dt,dx=0):   # 한 칸씩: 들렸다가 다음 칸에 내려앉는다
        for f in range(0,150):
            u=max(0,(f-f0)/dt); i=min(n_-1,int(u)); k=sm(min(1,(u-i)/.8)) if u<n_ else 1; a=-1+i if u<n_ else n_-1; b_=a+1 if u<n_ else a; za,zb=(a+1)*RISE,(b_+1)*RISE; arc=.32*math.sin(math.pi*k) if u<n_ and f>f0 else 0; o.location=(mix(a,b_,k)*RUN+dx,y,mix(za,zb,k)+arc); o.keyframe_insert('location',frame=f)
    step(co,.55,16,8,9); step(pe,-2.55,16,2,9); area((-7,-10,10),(5,0,2),6,6,2600,(1,.84,.62)); area((16,-8,9),(8,0,3),6,4,1500,(.6,.76,1)); area((6,9,9),(6,0,2),14,3,1200,(.6,.76,1)); world((.05,.07,.11),.8)
    def cam(t): e=ease(t,.2,.4); return V((mix(-5.5,3.0,e),mix(-13.5,-17.5,e),mix(3.2,6.0,e))),V((mix(1.5,6.4,e),0,mix(1.7,2.5,e))),mix(32,32,e),V((mix(0,7,e),-1.3,2)),5.6
camera(cam,D); render(shot,W_,SP,DIR,ONE,.15)
