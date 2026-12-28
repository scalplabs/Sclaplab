# 훅 소품으로 만드는 컷.  h01(=z04) 가격표가 있는 김밥 접시, h02 500원 동전에서 칩으로 초점 이동, z02 칩 하나로 다가가기.  1 단위 = 1cm
import os,sys,math; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from kit import args,camera,render,ease,sm,mix,V
SHOT,W_,SP,DIR,ONE=args(); src=open(os.path.join(H,'hook.py'),encoding='utf8').read().split('# --- 카메라')[0]
sys.argv=['hook.py','wide',str(W_),str(SP),'x.png']; exec(compile(src,os.path.join(H,'hook.py'),'exec')); CHIP=V((7.6,-8.7,.2)); KIM=V((-.5,-.4,2.4)); TAG=V((-19.6,10.3,3.8))
if SHOT=='h02':
    CN=mat('cn',(.62,.60,.57),.28,Metallic=1); r=1.325; e=link(bpy.data.objects.new('coin',None)); e.location=(-1.6,-7.6,.0); ob(lathe('c',[(0,0),(r-.04,0),(r,.03),(r,.17),(r-.04,.2),(r-.11,.2),(r-.13,.18),(0,.18)],CN,96),parent=e); text('500',1.15,(0,0,.18),CN,e,(0,0,-.1),.016)
def h01(t): e=ease(t,.2,.42); a=math.radians(mix(16,-8,e)); r=mix(50,37,e); c=V((-3,1,0)); return V((c.x+r*math.sin(a)+mix(0,-3,e),c.y-r*math.cos(a),mix(21,11.5,e))),V((mix(-1,-8.5,e),mix(1,4,e),mix(2.6,3.4,e))),mix(41,42,e),KIM.lerp(TAG,.75*e),.13
def h02(t): f=sm(min(1,max(0,(t-.50)/.30))); e=ease(t,.2,.4); x=mix(-.4,3.6,e); return V((x,mix(-26,-24,e),mix(7.4,6.6,e))),V((mix(-.6,4.0,e),-4.5,1.4)),mix(43,45,e),V((-1.6,-8.2,.2)).lerp(CHIP,f),.07
def z02(t): e=ease(t,.2,.45); d=mix(17,6.6,e); a=mix(.42,.10,e); return CHIP+V((d*.80*math.sin(a),-d*.80*math.cos(a),d*.55)),CHIP+V((0,0,.05)),mix(44,48,e),CHIP,mix(.16,.34,e)
camera(globals()[SHOT],{'h01':4,'h02':4,'z02':4}[SHOT]); render(SHOT,W_,SP,DIR,ONE,.15,'AgX - High Contrast')
