# e10: 코스피 전광판이 9,000에서 5,246으로 내려가고, 그 앞을 꽉 채운 사람들.  단위 = 1m
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
shot,W_,SP,DIR,ONE=args(); sc=reset(31); R=random; DUR=6.5; N=int(DUR*24)
with bpy.data.libraries.load(TEX+'people.blend') as (a,b): b.objects=[n for n in a.objects if not n.startswith('mei') and n!='nathan0']
PP=[o.data for o in b.objects]; PP=[d for d in PP for _ in range(3 if d.name[:4] in ('eric','carl','denn') else 1)]
FONT=bpy.data.fonts.load(os.environ.get('JILJU') or H+'/Jilju.ttf')
def text(s,size,loc,m,al='CENTER'): c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=FONT; c.size=size; c.align_x=al; c.align_y='CENTER'; c.extrude=.01; c.materials.append(m); return ob(c,loc,(math.pi/2,0,0))
# 바닥: 젖은 광장
ASP=mat('asp',(.05,.05,.055),.5); t=ASP.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeNewGeometry'); br=t.nodes.new('ShaderNodeTexBrick'); br.offset=.5; br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=1.2; br.inputs['Row Height'].default_value=.6; br.inputs['Mortar Size'].default_value=.012; br.inputs['Color1'].default_value=(.075,.075,.08,1); br.inputs['Color2'].default_value=(.052,.052,.058,1); br.inputs['Mortar'].default_value=(.02,.02,.02,1); t.links.new(g.outputs['Position'],br.inputs['Vector']); t.links.new(br.outputs[0],b.inputs['Base Color']); nz=t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.18; nz.inputs['Detail'].default_value=6; t.links.new(g.outputs['Position'],nz.inputs['Vector']); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.42; mr.inputs[2].default_value=.6; mr.inputs[3].default_value=.5; mr.inputs[4].default_value=.06; t.links.new(nz.outputs[0],mr.inputs[0]); t.links.new(mr.outputs[0],b.inputs['Roughness'])
q=Bag(); q.box(0,-60,-.25,400,260,.5,ASP); ob(q.mesh('gr'))
# 증권사 건물과 전광판
STO=wear(mat('stone',(.16,.155,.15),.8),.4,.15); GLS=mat('gls',(.012,.018,.026),.10); FRM=mat('frm',(.05,.05,.055),.4,Metallic=.7); BLK=glow('blk',(.010,.016,.034),.8); W1=[glow('w%d'%i,c,s) for i,(c,s) in enumerate((((1,.74,.44),1.3),((.75,.87,1),1.0)))]
def tower(q,x,y,w,d,h,lit,fh=3.8,cw=3.0,z0=0):
    q.box(x,y,h/2,w,d,h,GLS)
    for f in range(int(h/fh)+1): q.box(x,y,f*fh+.2,w+.3,d+.3,.5,STO)
    n=int(w/cw)
    for i in range(n+1): q.box(x-w/2+i*w/n,y-d/2-.1,h/2,.22,.3,h,FRM)
    for f in range(int(h/fh)):
        for i in range(n):
            if f*fh+1>z0 and R.random()<lit: q.box(x-w/2+(i+.5)*w/n,y-d/2-.03,f*fh+2.2,w/n-.5,.05,2.6,R.choice(W1))
q=Bag(); tower(q,0,14,64,24,76,.22,z0=36)
q.box(0,1.75,17.4,60,.3,34.4,FRM)
for x,y,w,h,l in ((-58,18,38,58,.3),(-98,10,34,84,.25),(60,20,40,66,.32),(103,12,36,92,.22),(-140,0,34,60,.3),(146,0,36,54,.3)): tower(q,x,y,w,24,h,l)
for s in (-1,1):   # 광장 양옆 건물
    for k in range(4): x=s*(82+R.uniform(0,5)); y=-28-k*30; h=R.uniform(26,58); q.box(x,y,h/2,22,24,h,GLS); [q.box(x-s*11.03,y-9+j*4.5,3+f*3.8,.05,3.4,2.2,R.choice(W1)) for f in range(int(h/3.8)-1) for j in range(5) if R.random()<.3]; [q.box(x,y,f*3.8+.2,22.3,24.3,.5,STO) for f in range(int(h/3.8)+1)]
ob(q.mesh('city'))
BX,BZ,BWd,BHt=0,22.5,46,21; q=Bag(); q.box(BX,1.2,BZ,BWd+1.6,1.0,BHt+1.6,FRM); q.box(BX,.66,BZ,BWd,.12,BHt,BLK); ob(q.mesh('screen'))
# 화면 속: 숫자와 함께 줄어드는 막대. 한국식으로 내려가면 파란색
WHT=glow('wh',(1,.97,.92),1.5); BLU=glow('bl',(.012,.11,1),1.7); GRY=glow('gr',(.10,.12,.16),.9); RED=glow('rd',(1,.022,.012),1.5); Y=.56
text('KOSPI',4.4,(-20.6,Y,BZ+7.4),WHT,'LEFT'); d1=text('2026년 6월',2.6,(20.4,Y,BZ+7.4),WHT,'RIGHT'); num=text('9,000',12.2,(-4.2,Y,BZ-1.6),RED); q=Bag(); q.box(0,Y,0,3.4,.05,1,BLU); q2=Bag(); q2.box(17.6,Y+.03,BZ-3.1,3.9,.03,13.4,GRY); ob(q2.mesh('back')); bar=ob(q.mesh('bar')); pass
def drop(f): return sm(min(1,max(0,(f-26)/72)))   # 떨어지는 구간
def tick(s,dg=None):
    f=s.frame_current; k=drop(f); v=mix(9000,5246,k); 
    if 0<k<1: v=round(v+37*math.sin(f*1.7)*min(1,4*k*(1-k)))
    num.data.body=f'{int(round(v)):,}'; m=RED if k<=0 else BLU
    if num.data.materials[0]!=m: num.data.materials[0]=m
    d1.data.body='2026년 6월' if k<=0 else '12월 24일' if k>=1 else ''   # 중간 값은 실제 기록이 아니므로 날짜를 붙이지 않는다
    h=13.4*v/9000; bar.scale=(1,1,h); bar.location=(17.6,0,BZ-3.1-6.7+h/2)
bpy.app.handlers.frame_change_pre.append(tick); sc.frame_set(0)
LT=[]
for x in (-12,12): l=area((x,-.6,BZ),(x,-40,0),44,18,60000,(1,.50,.42)); LT.append(l.data)
for f in range(0,N): k=sm(min(1,max(0,(f-24)/14))); [setattr(l,'color',(mix(1,.35,k),mix(.50,.56,k),mix(.42,1,k))) or l.keyframe_insert('color',frame=f) for l in LT]
HEAD=glow('hd',(1,.80,.55),40); q=Bag()
for x in (-38,38):
    for y in (-14,-42,-70,-98): q.cyl(x,y,4.4,.10,8.8,FRM,12); q.box(x-.6*(1 if x>0 else -1),y,8.8,1.5,.35,.14,HEAD); l=bpy.data.lights.new('s','SPOT'); l.energy=9000; l.color=(1,.70,.40); l.spot_size=2.3; l.spot_blend=.8; l.shadow_soft_size=.3; ob(l,(x-.6*(1 if x>0 else -1),y,8.6))
ob(q.mesh('lamps'))
n=0; PH=glow('phone',(.65,.80,1),3); ph=Bag(); ph.box(0,0,0,.075,.008,.155,PH); PM=ph.mesh('phone')
for r_ in range(96):
    for c in range(84):
        x=(c-41.5)*.86+(r_%2)*.43+R.uniform(-.13,.13); y=-7-r_*.96+R.uniform(-.14,.14)
        if min(abs(abs(x)-38),9)<.5 or R.random()<.06+max(0,(r_-88)/9): continue
        o=ob(R.choice(PP),(x,y,0)); z=math.pi+R.gauss(0,.22)+math.atan2(x,60+abs(y))*.6; s_=R.uniform(0,6.28); T=R.uniform(70,120); A_=R.uniform(.5,1.1)
        for f in range(-4,N+30,26): w=2*math.pi*f/T+s_; o.rotation_euler=(math.radians(.45*A_*math.sin(w*.8+1)),math.radians(.7*A_*math.sin(w)),z+math.radians(1.6*A_*math.sin(w*.6+2))); o.keyframe_insert('rotation_euler',frame=f)
        n+=1
print('사람 수',n)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background']; en=t.nodes.new('ShaderNodeTexEnvironment'); en.image=bpy.data.images.load(TEX+'kloppenheim_06_puresky.hdr'); tn=t.nodes.new('ShaderNodeMix'); tn.data_type='RGBA'; tn.blend_type='MULTIPLY'; tn.inputs[0].default_value=1; tn.inputs[7].default_value=(.42,.55,1,1); t.links.new(en.outputs[0],tn.inputs[6]); t.links.new(tn.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.55
def e10(t):   # 전광판 숫자에서 시작해, 떨어지는 동안 내려오며 물러나 광장을 채운 사람들이 드러난다
    e=ease(min(1,max(0,(t-.10)/.90)),.25,.4); T=V((mix(-2,0,e),0,mix(24,15,e))); return V((mix(-9,-5,e),mix(-40,-92,e),mix(17,9.5,e))),T,mix(34,31,e),V((0,-6,12)),16
camera(e10,DUR); render(shot,W_,SP,DIR,ONE,0)
