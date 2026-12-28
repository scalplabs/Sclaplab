# 장면마다 같이 쓰는 도구
import bpy, sys, math, random, os
from mathutils import Vector as V, Euler
H=os.path.dirname(os.path.abspath(__file__)); TEX=os.path.join(H,'tex','')
def args():
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    return a[0],int(a[1]),int(a[2]),os.path.abspath(a[3]),(int(a[4]) if len(a)>4 else None)
def reset(seed=7): bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(seed); return bpy.context.scene
def ob(d,loc=(0,0,0),rot=(0,0,0),parent=None,col=None,name=None):
    o=bpy.data.objects.new(name or (d.name if d else 'empty'),d); (col or bpy.context.scene.collection).objects.link(o); o.location=loc; o.rotation_euler=rot
    if parent: o.parent=parent
    return o
def mat(name,c,rough=.5,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m
def wear(m,scale=3,amt=.15,rough=.12,bump=0):   # 얼룩, 거칠기 차이, 요철
    t=m.node_tree; b=t.nodes['Principled BSDF']; n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=7; g=t.nodes.new('ShaderNodeNewGeometry'); t.links.new(g.outputs['Position'],n.inputs['Vector'])
    c=b.inputs['Base Color'].default_value; r=t.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position,e[1].position=.35,.65
    e[0].color=(*[x*(1-amt) for x in c[:3]],1); e[1].color=(*[min(1,x*(1+amt)) for x in c[:3]],1); t.links.new(n.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Base Color'])
    q=t.nodes.new('ShaderNodeMapRange'); R=b.inputs['Roughness'].default_value; q.inputs[3].default_value=max(.02,R-rough); q.inputs[4].default_value=min(1,R+rough); t.links.new(n.outputs[0],q.inputs[0]); t.links.new(q.outputs[0],b.inputs['Roughness'])
    if bump: u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.002; t.links.new(n.outputs[0],u.inputs['Height']); t.links.new(u.outputs[0],b.inputs['Normal'])
    return m
def glow(name,c,s,blink=0):   # blink: 깜빡이는 표시등 (자리마다 박자가 다르다)
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s; o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0])
    if blink:
        n=t.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=37; n.inputs['Detail'].default_value=0; g=t.nodes.new('ShaderNodeNewGeometry'); t.links.new(g.outputs['Position'],n.inputs['Vector'])
        w=n.inputs['W']; w.default_value=0; w.keyframe_insert('default_value',frame=0); w.default_value=blink*40; w.keyframe_insert('default_value',frame=960); linear(m.node_tree)
        r=t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.46; r.inputs[2].default_value=.52; r.inputs[3].default_value=s*.12; r.inputs[4].default_value=s; t.links.new(n.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],e.inputs[1])
    return m
def linear(idb):
    a=idb.animation_data.action
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for f in cb.fcurves:
                    for k in f.keyframe_points: k.interpolation='LINEAR'
class Bag:   # 상자를 잔뜩 모아 물체 하나로 만든다 (가볍다)
    def __init__(s): s.v=[]; s.f=[]; s.mi=[]; s.m=[]
    def box(s,x,y,z,w,d,h,m):   # 가운데 위치, 크기
        if m not in s.m: s.m.append(m)
        i=len(s.v); k=s.m.index(m); w/=2;d/=2;h/=2
        s.v+=[(x-w,y-d,z-h),(x+w,y-d,z-h),(x+w,y+d,z-h),(x-w,y+d,z-h),(x-w,y-d,z+h),(x+w,y-d,z+h),(x+w,y+d,z+h),(x-w,y+d,z+h)]
        s.f+=[tuple(i+j for j in q) for q in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]; s.mi+=[k]*6
    def cyl(s,x,y,z,r,h,m,n=24,axis='z',r2=None):
        if m not in s.m: s.m.append(m)
        i=len(s.v); k=s.m.index(m); r2=r if r2 is None else r2
        for q,rr in ((-h/2,r),(h/2,r2)):
            for j in range(n):
                a=2*math.pi*j/n; p=(rr*math.cos(a),rr*math.sin(a),q); p=p if axis=='z' else (p[0],-p[2],p[1]) if axis=='y' else (p[2],p[0],p[1]); s.v.append((x+p[0],y+p[1],z+p[2]))
        s.f+=[tuple(range(i+n-1,i-1,-1)),tuple(range(i+n,i+2*n))]+[(i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j) for j in range(n)]; s.mi+=[k]*(n+2)
    def mesh(s,name):
        d=bpy.data.meshes.new(name); d.from_pydata(s.v,[],s.f)
        for m in s.m: d.materials.append(m)
        d.polygons.foreach_set('material_index',s.mi); d.update(); return d
def bev(o,w=.002,seg=2): b=o.modifiers.new('b','BEVEL'); b.width=w; b.segments=seg; b.limit_method='ANGLE'; b.harden_normals=False; return o
def tube(pts,r,m,name='cable'):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=2; c.resolution_u=8; s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for b,p in zip(s.bezier_points,pts): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
    c.materials.append(m); return c
def area(loc,tgt,sx,sy,e,c=(1,1,1)):
    l=bpy.data.lights.new('area','AREA'); l.energy=e; l.color=c; l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; o=ob(l,loc); o.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; return o
def world(c,s):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=s
sm=lambda t:t*t*t*(t*(6*t-15)+10); mix=lambda a,b,t:a+(b-a)*t
def ease(t,i=.18,o=.3):   # 부드럽게 출발, 일정하게 가다가, 부드럽게 멈춤
    A=1-i/2-o/2
    if t<i: return (t*t/(2*i))/A
    if t<1-o: return (t-i/2)/A
    u=1-t; return 1-(u*u/(2*o))/A
def camera(fn,dur,fps=24,sensor=36):
    """fn(t) -> 위치, 보는 곳, 렌즈mm, 초점 맞출 곳, 조리개"""
    sc=bpy.context.scene; N=int(round(dur*fps)); cam=bpy.data.cameras.new('cam'); co=ob(cam); sc.camera=co; cam.clip_start=.01; cam.clip_end=5000; cam.sensor_width=sensor; cam.dof.use_dof=True; co.rotation_mode='QUATERNION'; pq=None
    for f in range(-1,N+2):
        p,tg,L,fo,ap=fn(min(1,max(0,f/(N-1)))); q=(tg-p).to_track_quat('-Z','Y')
        if pq and q.dot(pq)<0: q.negate()
        pq=q.copy(); co.location=p; co.rotation_quaternion=q; cam.lens=L; cam.dof.focus_distance=max(.02,(fo-p).dot(q@V((0,0,-1)))); cam.dof.aperture_fstop=ap
        co.keyframe_insert('location',frame=f); co.keyframe_insert('rotation_quaternion',frame=f); cam.keyframe_insert('lens',frame=f); cam.dof.keyframe_insert('focus_distance',frame=f); cam.dof.keyframe_insert('aperture_fstop',frame=f)
    sc.frame_start,sc.frame_end=0,N-1; sc.render.fps=fps; return N
def gpu():
    try:
        p=bpy.context.preferences.addons['cycles'].preferences
        for t in ('METAL','OPTIX','CUDA','HIP'):
            try: p.compute_device_type=t
            except TypeError: continue
            p.refresh_devices()
            if any(d.type==t for d in p.devices):
                for d in p.devices: d.use=d.type==t
                print('GPU:',t); return 'GPU'
    except Exception as e: print('GPU 확인 실패:',e)
    return 'CPU'
def render(name,W,SP,DIR,ONE=None,exposure=0,look='AgX - Medium High Contrast'):
    sc=bpy.context.scene; cy=sc.cycles; sc.render.engine='CYCLES'; cy.device=gpu(); cy.samples=SP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.06; cy.use_denoising=True; cy.max_bounces=5; cy.diffuse_bounces=3; cy.glossy_bounces=3; cy.sample_clamp_indirect=4; cy.caustics_reflective=False; cy.caustics_refractive=False
    if os.environ.get('MODE')=='eevee':
        sc.render.engine='BLENDER_EEVEE'
        for k,v in dict(taa_render_samples=SP,use_raytracing=True,use_shadows=True,use_fast_gi=True).items():
            try: setattr(sc.eevee,k,v)
            except Exception as e: print('EEVEE 설정 건너뜀',k,e)
    r=sc.render; r.use_persistent_data=True; r.use_motion_blur=True; r.motion_blur_shutter=.3; r.resolution_x=W; r.resolution_y=W*9//16; r.image_settings.file_format='PNG'
    sc.view_settings.view_transform='AgX'; sc.view_settings.look=look; sc.view_settings.exposure=exposure; os.makedirs(DIR,exist_ok=True); r.filepath=os.path.join(DIR,name+'_')
    if os.environ.get('SAVE'): bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.environ['SAVE']),compress=True); return
    if ONE is not None: sc.frame_start=sc.frame_end=ONE
    if os.environ.get('FRAMES'): a_,b_=os.environ['FRAMES'].split('-'); sc.frame_start=int(a_); sc.frame_end=int(b_) if b_ else sc.frame_end   # 일부만 다시 뽑기. '57-'이면 57번부터 끝까지
    bpy.ops.render.render(animation=True)
