# 핀란드 섬: e11(바다를 건너 다가감), e12(휴대폰 기둥을 돌며 본다), e13(휴대폰이 떨어져 나가고 섬이 기운다).  단위 = 1m
import os,sys; H0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H0)
from kit import *
_a=args(); src=open(os.path.join(H0,'island.py'),encoding='utf8').read(); exec(compile(src[src.index('from mathutils import noise'):src.index('A,B,C=4,24,44')],'island.py','exec')); R=random.Random(5); random.seed(5)   # 재질·바다·바위 함수를 같이 쓴다
SNOW=mat('snow',(.80,.84,.90),.75); t=SNOW.node_tree; g=t.nodes.new('ShaderNodeTexCoord'); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.12; n.inputs['Detail'].default_value=8; u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.7; u.inputs['Distance'].default_value=1.6; t.links.new(g.outputs['Object'],n.inputs['Vector']); t.links.new(n.outputs[0],u.inputs['Height']); t.links.new(u.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
t=ROCK.node_tree; b=t.nodes['Principled BSDF']; ge=t.nodes.new('ShaderNodeNewGeometry'); sx=t.nodes.new('ShaderNodeSeparateXYZ'); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.12; mr.inputs[2].default_value=.38; t.links.new(ge.outputs['Normal'],sx.inputs[0]); t.links.new(sx.outputs[2],mr.inputs[0]); mm=t.nodes.new('ShaderNodeMix'); mm.data_type='RGBA'; mm.inputs[7].default_value=(.78,.82,.88,1); old=b.inputs['Base Color'].links[0].from_socket; t.links.new(mr.outputs[0],mm.inputs[0]); t.links.new(old,mm.inputs[6]); t.links.new(mm.outputs[2],b.inputs['Base Color'])   # 위를 보는 바위 면에는 눈
ICE=mat('ice',(.10,.20,.27),.12); FIR=mat('fir',(.018,.045,.032),.9); BARK=mat('bark',(.05,.03,.02),.9); HR=[wear(mat('h%d'%i,c,.8),.6,.15) for i,c in enumerate([(.30,.035,.022),(.34,.05,.03),(.42,.27,.07),(.33,.31,.27)])]; TRM=mat('trm',(.72,.70,.66),.6)
ZT=60; isl=ob(None,(0,0,34))   # 섬 전체가 이 점을 축으로 기운다
def on(o): o.parent=isl; o.location.z-=34; return o
on(slab(0,0,74,52,30,ZT,SNOW,3.7,7,.55,3)); on(slab(-8,10,52,30,ZT-4,ZT+5,SNOW,8.1,5,.0,3))
def hz(x,y): return ZT+5 if ((x+8)/50)**2+((y-10)/28)**2<.82 else ZT
# 전나무
def fir(k):
    q=Bag(); q.cyl(0,0,.8,.28,1.8,BARK,8); h=1.2; r=2.6
    for i in range(6): q.cyl(0,0,h+1.05,r,2.3,FIR,14,r2=r*.28); q.cyl(0,0,h+1.36,r*.80,1.72,SNOW,14,r2=r*.30); h+=1.45; r*=.80
    return q.mesh('fir%d'%k)
FM=fir(0); HS=[]
def house(x,y,k,deg):
    z=hz(x,y); q=Bag(); w,d,h=R.choice(((9,7,4.6),(11,7.5,4.8),(8,7,7.2))); m=HR[k]; q.box(0,0,h/2,w,d,h,m); [q.box(a*w/2,b*d/2,h/2,.3,.3,h,TRM) for a in (-1,1) for b in (-1,1)]
    for f in range(int(h/3)):
        for i in range(3): [q.box(-w/2+(i+.5)*w/3,s*(d/2+.03),2.1+f*2.7,1.5,.1,1.6,WARM if R.random()<.75 else GLS) for s in (-1,1)]
        [q.box(s*(w/2+.03),0,2.1+f*2.7,.1,1.6,1.6,WARM if R.random()<.6 else GLS) for s in (-1,1)]
    a_=math.radians(R.choice((0,8,-10,90,82))+deg); o=ob(q.mesh('house'),(x,y,z-.1),(0,0,a_)); on(o); HS.append((x,y,8))
    rf=bpy.data.meshes.new('roof'); W2,D2,H2=w/2+.6,d/2+.7,d*.42; vv=[]; 
    for zz in (0,.55): vv+=[(-W2,-D2,h+zz),(W2,-D2,h+zz),(W2,D2,h+zz),(-W2,D2,h+zz),(-W2,0,h+H2+zz),(W2,0,h+H2+zz)]
    rf.from_pydata(vv,[],[(0,4,5,1),(3,2,5,4),(6,7,11,10),(9,10,11,8),(0,1,7,6),(2,3,9,8),(0,6,10,4),(4,10,9,3),(1,5,11,7),(5,2,8,11)]); rf.materials.append(SNOW); ob(rf,parent=o); gb=bpy.data.meshes.new('gab'); gb.from_pydata([(s*(w/2-.02),b,c) for s in (-1,1) for b,c in ((-d/2,h),(d/2,h),(0,h+d*.40))],[],[(0,1,2),(3,5,4)]); gb.materials.append(m); ob(gb,parent=o); q=Bag(); q.box(w*.22,d*.18,h+d*.42,.9,.9,2.4,HR[3]); ob(q.mesh('ch'),parent=o)
for x,y,k,d in ((-46,-20,0,6),(-31,-27,1,-4),(-15,-29,2,3),(3,-31,0,-5),(19,-29,1,8),(36,-24,3,-6),(50,-14,0,10),(-55,-4,2,12),(-26,-8,1,0),(-8,-10,0,5),(38,-6,1,-9),(-38,8,0,7),(-20,6,2,-3),(52,6,0,4)): house(x,y,k,d)
# 휴대폰 회사: 유리 건물
q=Bag(); X,Y=14,16; Z=ZT+5
for w,d,h,dx in ((26,14,15,0),(12,18,22,14)):
    q.box(X+dx,Y,Z+h/2,w,d,h,FAB2); q.box(X+dx,Y,Z+h+.5,w+.6,d+.6,1.0,SNOW)
    for f in range(int(h/3.4)): q.box(X+dx,Y-d/2-.05,Z+2+f*3.4,w-.8,.12,2.2,COOL if (f+int(dx))%3 else GLS); [q.box(X+dx+s*(w/2+.05),Y,Z+2+f*3.4,.12,d-.8,2.2,GLS) for s in (-1,1)]
    for i in range(int(w/3)): q.box(X+dx-w/2+1.5+i*3,Y-d/2-.16,Z+h/2,.22,.2,h,STL)
on(ob(q.mesh('hq'))); HS+=[(14,16,18),(28,16,14)]
n_=0
while n_<300:
    x,y=R.uniform(-72,72),R.uniform(-50,50)
    if (abs(x)/70)**3+(abs(y)/48)**3>.88 or any(math.hypot(x-a,y-b)<c_ for a,b,c_ in HS) or abs(((x+8)/50)**2+((y-10)/28)**2-.86)<.16 or (y<8 and abs(x)<60 and R.random()<.93): continue
    s=R.uniform(.6,1.25); o=ob(FM,(x,y,hz(x,y)-.3),(0,0,R.uniform(0,6))); o.scale=(s,s,s*R.uniform(.9,1.25)); on(o); n_+=1
for x,y in ((-38,-18),(-6,-20),(26,-19),(-30,0),(8,2)): l=bpy.data.lights.new('l','POINT'); l.energy=2600; l.color=(1,.66,.36); l.shadow_soft_size=.6; on(ob(l,(x,y,hz(x,y)+6)))
# 옛 휴대폰 (막대형). 정면이 -y, 가운데가 원점
BOD=[mat('ph%d'%i,c,.38) for i,c in enumerate([(.035,.05,.10),(.10,.105,.115),(.02,.02,.024),(.05,.09,.13)])]; KEY=mat('key',(.55,.57,.58),.45); LCD=glow('lcd',(.42,.78,.16),1.5); LC2=mat('lc2',(.03,.06,.01),.5); SIL=mat('sil',(.42,.44,.47),.3,Metallic=.8)
PW,PH,PD=6.6,14.0,3.0
def phone(k):
    vv=[];ff=[]; N=40; prof=[(-1,.90),(-.86,1),(.8,1),(1,.92)]   # 앞뒤 모서리를 굴린 둥근 판
    for (yy,s) in prof:
        for j in range(N): a=2*math.pi*j/N; c,z=math.cos(a),math.sin(a); e_=(abs(c)**5+abs(z)**5)**(-.2); vv.append((c*e_*PW/2*s*(1-.05*abs(z*e_)),yy*PD/2,z*e_*PH/2*(.97+.03*s)))
    for r in range(3): ff+=[(r*N+j,(r+1)*N+j,(r+1)*N+(j+1)%N,r*N+(j+1)%N) for j in range(N)]
    ff+=[tuple(range(N)),tuple(range(4*N-1,3*N-1,-1))]; me=bpy.data.meshes.new('body'); me.from_pydata(vv,[],ff); me.materials.append(BOD[k]); [setattr(p,'use_smooth',len(p.vertices)==4) for p in me.polygons]
    q=Bag(); f=-PD/2; q.box(0,f-.03,3.0,5.1,.16,4.3,SIL); q.box(0,f-.10,3.0,4.6,.12,3.7,LCD); [q.box(-1.9+i*.0,f-.17,2.0+i*.62,.35,.04,.42-.05*i,LC2) for i in range(4)]; [q.box(.35,f-.17,3.9-i*.9,2.3-.5*i,.04,.34,LC2) for i in range(3)]; q.box(0,f-.03,6.0,1.5,.12,.22,LC2)
    q.box(0,f-.12,-.15,2.3,.30,.85,KEY); [q.box(s*1.9,f-.12,-.2,1.0,.26,.62,KEY) for s in (-1,1)]
    for r in range(4):
        for c in range(3): q.box((c-1)*1.62,f-.12,-1.75-r*1.18,1.28,.28,.74,KEY)
    b=q.mesh('face'); import bmesh; bm=bmesh.new(); off=len(me.materials); bm.from_mesh(me); [me.materials.append(m) for m in b.materials]; n0=len(bm.faces); bm.from_mesh(b); bm.faces.ensure_lookup_table()
    for p in bm.faces[n0:]: p.material_index+=off
    bm.to_mesh(me); return me
PM=[phone(k) for k in range(4)]; NR,TIER=8,3; RAD=9.6; fall=shot=='e13'; cnt=0; D={'e11':5,'e12':7,'e13':6}[shot]
for tr in range(TIER):
    for i in range(NR):
        a=2*math.pi*(i+.5*(tr%2))/NR; z=1.5+PH/2+tr*(PH+.15)-6; p=V((RAD*math.sin(a),-RAD*math.cos(a),z)); o=ob(PM[R.randrange(4)],p,(0,0,a)); o.rotation_mode='XYZ'
        if fall and R.random()<.84:   # 위에서부터 하나씩 떨어져 나간다: 바깥으로 넘어지며 바다로
            cnt+=1; t0=16+(TIER-1-tr)*20+R.uniform(0,30); out=V((math.sin(a),-math.cos(a),0)); sp=R.uniform(.7,1.2); tw=R.uniform(-.25,.25)
            for f in range(int(t0),D*24+4,2):
                s=max(0,(f-t0)/24); o.location=p+out*(5.2*sp*min(s,1)**1.5+7*sp*max(0,s-.3))+V((0,0,-.5*13*max(0,s-.25)**2)); o.rotation_euler=(1.05*sp*min(s,2.4)**1.6*.8,tw*s,a); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
q=Bag(); q.cyl(0,0,20,4.6,52,ROCK,40,r2=5.6)
for x,y in ((-44,10),(40,14),(-30,-20),(34,-18),(4,30)): q.cyl(x,y,18,1.5,50,CON,24)
ob(q.mesh('core'))
if fall:
    for f in range(0,D*24+1):
        s=max(0,(f-40)/24); k=1-math.exp(-1.25*s)*(math.cos(1.6*s)+.78*math.sin(1.6*s)); isl.rotation_euler=(math.radians(1.6*k),math.radians(6.2*k),0); isl.location.z=34-2.4*k; isl.keyframe_insert('rotation_euler',frame=f); isl.keyframe_insert('location',frame=f)
    print('떨어지는 휴대폰',cnt)
    em=COOL.node_tree.nodes['Emission'].inputs[1]; e0=em.default_value   # 휴대폰 회사 건물의 불이 꺼진다
    for f in range(60,109): em.default_value=e0*mix(1,.015,sm((f-60)/48)); em.keyframe_insert('default_value',frame=f)
q=Bag(); q.box(0,0,-.5,6000,6000,1,SEA); ob(q.mesh('sea')); q=Bag()
for i in range(70):   # 떠다니는 얼음판
    a,r=R.uniform(0,6.28),R.uniform(60,330); q.cyl(r*math.cos(a),r*math.sin(a),.25,R.uniform(1.5,7),.9,SNOW,R.randrange(6,9))
ob(q.mesh('floe'))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; tt=w.node_tree; bg=tt.nodes['Background']; en=tt.nodes.new('ShaderNodeTexEnvironment'); en.image=bpy.data.images.load(TEX+'kloppenheim_06_puresky.hdr'); tn=tt.nodes.new('ShaderNodeMix'); tn.data_type='RGBA'; tn.blend_type='MULTIPLY'; tn.inputs[0].default_value=1; tn.inputs[7].default_value=(.50,.68,1,1); tt.links.new(en.outputs[0],tn.inputs[6]); tt.links.new(tn.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.5
def sun(d,e,c,an): l=bpy.data.lights.new('sun','SUN'); l.energy=e; l.color=c; l.angle=an; o=ob(l); o.rotation_euler=V(d).to_track_quat('-Z','Y').to_euler()
sun((.55,.62,-.42),1.7,(.74,.85,1),.12); fl=area((-70,-120,46),(0,0,26),50,20,60000,(.80,.90,1)); fl.visible_glossy=False
def e11(t): e=ease(t,.12,.45); x=mix(-330,-58,e); return V((x,mix(-430,-168,e),mix(26,112,e))),V((mix(-60,0,e),0,mix(50,44,e))),mix(30,27,e),V((0,-40,40)),16
def e12(t): e=ease(t,.15,.35); a=mix(-.42,.62,e); r=mix(74,66,e); return V((r*math.sin(a),-r*math.cos(a),mix(12,15,e))),V((0,0,mix(22,24,e))),mix(24,25,e),V((0,-9,20)),11
def e13(t): e=ease(t,.12,.4); a=mix(.34,.12,e); r=mix(78,205,e); return V((r*math.sin(a),-r*math.cos(a),mix(15,104,e))),V((0,0,mix(25,38,e))),mix(25,31,e),V((0,-9,24)),16
camera(globals()[shot],D); render(shot,W_,SP,DIR,ONE,.1)
