# 훅 장면 카메라 움직임.  python move.py <샷> <가로px> <샘플> <출력폴더> [프레임]   (프레임을 주면 그 한 장만)
import sys, os, math
if '--' in sys.argv: sys.argv=['x']+sys.argv[sys.argv.index('--')+1:]   # 블렌더 앱으로 돌릴 때
MOVE,W,SP,DIR=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),os.path.abspath(sys.argv[4]); ONE=int(sys.argv[5]) if len(sys.argv)>5 else None
H=os.path.dirname(os.path.abspath(__file__)); src=open(os.path.join(H,'hook.py'),encoding='utf8').read().split('# --- 카메라')[0]
sys.argv=['hook.py','wide',str(W),str(SP),'x.png']; exec(compile(src,os.path.join(H,'hook.py'),'exec'))
FPS=24
sm=lambda t:t*t*t*(t*(6*t-15)+10); mix=lambda a,b,t:a+(b-a)*t; V=Vector
def orbit(c,r,deg,z): a=math.radians(deg); return V((c[0]+r*math.sin(a),c[1]-r*math.cos(a),z))
KIM=V((-.5,-.4,2.4)); CHIP=V((7.6,-8.7,.2)); TAG=V((-19.6,10.3,3.8))
# 각 샷: 길이(초), t(0~1) -> 위치, 보는 곳, 렌즈mm, 초점 맞출 곳, 조리개
def dolly_orbit(t): e=sm(t); return orbit((-1,1),mix(50,41,e),mix(18,-10,e),mix(20,12,e)),V((mix(-1,-5.5,e),1,3)),42,KIM,.12
def rack(t):
    f=sm(min(1,max(0,(t-.35)/.4))); x=mix(9.4,10.6,sm(t))
    return V((x,-23,5.6)),V((x-3.6,-4,.9)),46,V((5.6,0,2.4)).lerp(CHIP,f),.05
def crash(t):
    k=min(1,max(0,(t-.22)/.24)); e=1-(1-k)**4; return V((12.5,-31,14)),V((3,-2,2)).lerp(CHIP,e),mix(38,190,e),V((3,-2,2)).lerp(CHIP,e),mix(.14,.55,e)
def dollyzoom(t):   # 뒤로 빠지면서 렌즈를 당긴다: 가격표 크기는 그대로, 뒤 공장만 커진다
    e=sm(t); y=mix(-12,-52,e); return V((-16.5,y,mix(8,13,e))),TAG+V((1.5,0,.5)),86*(10.3-y)/62.3,TAG,.2
SHOT={'dolly_orbit':(3,dolly_orbit),'rack':(2.5,rack),'crash':(1.5,crash),'dollyzoom':(3,dollyzoom)}
dur,fn=SHOT[MOVE]; N=int(dur*FPS)
cam=bpy.data.cameras.new('cam'); co=ob(cam); sc.camera=co; cam.clip_end=9000; cam.sensor_width=36; cam.dof.use_dof=True; co.rotation_mode='QUATERNION'; pq=None
for f in range(-1,N+2):
    p,tg,L,fo,ap=fn(min(1,max(0,f/(N-1)))); q=(tg-p).to_track_quat('-Z','Y')
    if pq and q.dot(pq)<0: q.negate()
    pq=q.copy(); co.location=p; co.rotation_quaternion=q; cam.lens=L; cam.dof.focus_distance=(fo-p).dot(q@V((0,0,-1))); cam.dof.aperture_fstop=ap
    co.keyframe_insert('location',frame=f); co.keyframe_insert('rotation_quaternion',frame=f); cam.keyframe_insert('lens',frame=f); cam.dof.keyframe_insert('focus_distance',frame=f); cam.dof.keyframe_insert('aperture_fstop',frame=f)
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device=gpu(); cy.samples=SP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.04; cy.use_denoising=True; cy.max_bounces=5; cy.sample_clamp_indirect=4; cy.caustics_reflective=False; cy.caustics_refractive=False
sc.render.use_persistent_data=True; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5; sc.render.fps=FPS
sc.render.resolution_x=W; sc.render.resolution_y=W*9//16; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - High Contrast'; sc.view_settings.exposure=.15
MODE=os.environ.get('MODE','')   # eevee = 아주 빠름, light = 가벼운 Cycles, 비우면 고화질
if MODE=='light': cy.max_bounces=4; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.adaptive_threshold=.08
if MODE=='eevee':
    sc.render.engine='BLENDER_EEVEE'; ev=sc.eevee
    for k,v in dict(taa_render_samples=SP,use_raytracing=True,use_shadows=True,shadow_ray_count=2,shadow_step_count=6,use_fast_gi=True).items():
        try: setattr(ev,k,v)
        except Exception as e: print('EEVEE 설정 건너뜀',k,e)
sc.render.image_settings.file_format='PNG'; os.makedirs(DIR,exist_ok=True); sc.render.filepath=os.path.join(DIR,MOVE+'_')
if ONE is None: sc.frame_start,sc.frame_end=0,N-1
else: sc.frame_start=sc.frame_end=ONE
if os.environ.get('SAVE'): bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.environ['SAVE']),compress=True)
else: bpy.ops.render.render(animation=True)
