"""the man in Blender with every hair. tfilm.py still out.jpg cols WxH samples 'clip@t|camera;..' | blend out.blend | vid shot first last"""
import sys,os,math,time; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h+'/../person2',_h+'/../person3',_h]
import bpy,bmesh,numpy as np; from mathutils import Vector; import blmesh as B, look as LK; from film import follow,hairmod,play,glass; from PIL import Image
D=os.environ['P3_OUT']; from view import darkhair,bodymat
NAME='ka_person3_man_tattoo'
def pin(rig,ob,e):
    """the hair rides on the head bone: the offset is solved in a pose known from the numbers, whatever rest pose the importer picked"""
    from mathutils import Matrix; from tmesh import skin,Clip; s=skin(); M_=Clip(s.rig,s.G,'idle').pose(0.)[s.rig.names.index('head')]; Z=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]]); A=np.eye(4); A[:3]=M_[:3]; W=Matrix((Z@A@Z.T).tolist()); play(ob,'idle'); bpy.context.scene.frame_set(0); bpy.context.view_layer.update(); b=rig.pose.bones['head']; e.matrix_parent_inverse=(rig.matrix_world@b.matrix@Matrix.Translation((0,b.length,0))).inverted()@W
def load(sub=1,hairs=1.,big=True):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=D+NAME+'.glb'); new=[o for o in bpy.data.objects if o not in old]; rig=[o for o in new if o.type=='ARMATURE'][0]; by={o.name.split('.')[0]:o for o in new if o.type=='MESH'}; pre=D+'t'
    def put(n,m): by[n].data.materials.clear(); by[n].data.materials.append(m)
    bo=by['mh_body']; mats=[m.name.split('.')[0] for m in bo.data.materials]; 
    for i,n in enumerate(mats): bo.data.materials[i]=LK.skinmat(pre,scale=.0042) if n=='skin' else bodymat(scale=.0042)
    bm=bmesh.new(); bm.from_mesh(bo.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.00002); bm.to_mesh(bo.data); bm.free(); bo.data.shade_smooth()
    at=bo.data.attributes.get('custom_normal'); 
    if at: bo.data.attributes.remove(at)
    put('cornea',glass()); m,nt,b=LK.nodes('eye'); t=LK.tex(nt,pre+'_eye.png'); nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.6; b.inputs['Specular IOR Level'].default_value=0.; put('eyes',m)
    m,nt,b=LK.nodes('tear'); b.inputs['Transmission Weight'].default_value=1; b.inputs['Roughness'].default_value=.02; b.inputs['IOR'].default_value=1.33; put('tear_line',m)
    import facefix as FX
    for n,c,r in (('inner',FX.INNER,.35),('nostrils',FX.NOSTRIL,.5),('teeth',(.72,.66,.56,1),.18),('gums',(.42,.13,.12,1),.25),('tongue',(.42,.15,.13,1),.4)): m,nt,b=LK.nodes(n); b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=r; b.inputs['Subsurface Weight'].default_value=.4; b.inputs['Subsurface Scale'].default_value=.002; b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=dict(inner=.20,gums=.05,tongue=.03,teeth=.085).get(n,0); put(n,m)
    m,nt,b=LK.nodes('gold'); b.inputs['Base Color'].default_value=(.94,.60,.22,1); b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=.17; put('necklace',m)
    for m in by['outfit_pants'].data.materials: b=m.node_tree.nodes['Principled BSDF']; b.inputs['Sheen Weight'].default_value=.06
    for n in ('mh_body','cornea','eyes'):
        if sub: s=by[n].modifiers.new('smooth','SUBSURF'); s.levels=0; s.render_levels=sub
    f=np.load(D+'tattoo_film.npz'); emp=follow(rig,['head'],[f['head'].tolist()]); pin(rig,new,emp[0]); hm=darkhair(); bpy.data.objects.remove(by['hair']); P=f['hair']; st=int(round(1/hairs)); P=P[::st]; k=st**.5; h=LK.strands('hair_strands',P,hm,.000042*k,.000016*k); hairmod(h,emp,np.ones((P.shape[0]*P.shape[1],1))); q=f['baby']; h2=LK.strands('hair_fine',q,hm,.000028,.00001); hairmod(h2,emp,np.ones((q.shape[0]*q.shape[1],1)))
    return rig,[o for o in bpy.data.objects if o not in old]
def scene(w,h,s):
    cam=B.portrait(w,h,s); sc=bpy.context.scene; [(setattr(o.data,'energy',62.),setattr(o.data,'size',1.7)) for o in bpy.data.objects if o.type=='LIGHT' and o.data.energy>140 and o.data.energy<160]; [setattr(o.data,'energy',28.) for o in bpy.data.objects if o.type=='LIGHT' and 65<o.data.energy<75]; sc.cycles.transparent_max_bounces=16; sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2; return cam,sc
if __name__=='__main__':
    md=sys.argv[1]
    if md=='blend': B.reset(); rig,ob=load(); play(ob,'idle'); cam,sc=scene(1080,1350,96); cam.location=(-1.5,-3.0,1.5); cam.rotation_euler=(Vector((0,0,1.25))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=70; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2],compress=True); sys.exit()
    if md=='still':
        out,cols,wh,smp,L=sys.argv[2:7]; cols=int(cols); w,h=map(int,wh.split('x')); B.reset(); rig,ob=load(hairs=float(os.environ.get('HF',1))); cam,sc=scene(w,h,int(smp)); lt=[(l,l.location.copy()) for l in bpy.data.objects if l.type=='LIGHT']; L=[x for x in L.split(';') if x]; S=Image.new('RGB',(cols*(w+4)-4,-(-len(L)//cols)*(h+4)-4),'white')
        for i,x in enumerate(L):
            ct,q=x.split('|'); clip,t=ct.split('@'); play(ob,clip); f=float(t)*sc.render.fps; sc.frame_set(int(f),subframe=f-int(f)); c=rig.matrix_world@rig.pose.bones['hips'].head
            for l,p in lt: l.location=p+Vector((c.x,c.y,0))
            E=sum((rig.matrix_world@rig.pose.bones[n].head for n in ('eye.L','eye.R')),Vector())/2; a=[float(v) for v in q.lstrip('F').split(',')]; o=E if q[0]=='F' else Vector((c.x,c.y,0)); fn=out[:-4]+f'_{i}.jpg'; B.shot(cam,tuple(o+Vector(a[:3])),tuple(o+Vector(a[3:6])),a[6],fn); S.paste(Image.open(fn),((i%cols)*(w+4),(i//cols)*(h+4)))
        S.save(out,quality=92)
    if md=='vid':
        # shot: seconds, clip, start time, travels, camera from -> to, look from -> to, lens
        SH=dict(a=(3.5,'walk_real',0,1,((1.5,-4.2,1.25),(.8,-3.0,1.35)),((0,0,.95),(0,0,1.18)),58),b=(3.0,'idle',0,0,((-1.15,-1.35,1.50),(-.55,-1.55,1.55)),((0,0,1.45),(0,0,1.47)),62),c=(3.5,'talk',0,0,((.55,-1.35,1.66),(.35,-1.20,1.66)),((.0,0,1.60),(.0,0,1.60)),70),d=(2.0,'run_real',0,1,((-3.9,-2.3,1.15),(-3.2,-3.1,1.2)),((0,0,.95),(0,0,.95)),56),e=(2.5,'arms_crossed',0,0,((-1.5,-2.5,1.35),(-.9,-2.6,1.4)),((0,0,1.25),(0,0,1.27)),58),f=(3.0,'idle',0,2,((0,-2.9,1.35),(0,-2.9,1.35)),((0,0,1.22),(0,0,1.22)),55))
        nm=sys.argv[2]; T,clip,t0,mv,cm,lk,lens=SH[nm]; FPS=24; N=int(T*FPS); F0,F1=int(sys.argv[3]),min(int(sys.argv[4]),N); ST=int(os.environ.get('STEP',1)); out=f'/home/user/work/o/{nm}'; os.makedirs(out,exist_ok=True); B.reset(); rig,ob=load(1,1.); play(ob,clip); import json,struct
        f=open(D+NAME+'.glb','rb'); f.read(12); g=json.loads(f.read(struct.unpack('<I4s',f.read(8))[0])); an=[q for q in g['animations'] if q['name']==clip][0]; v=(an.get('extras') or {}).get('speed_mps',0.) if mv==1 else 0.; dur=max(g['accessors'][s['input']]['max'][0] for s in an['samplers']); cam,sc=scene(int(os.environ.get('W',864)),int(os.environ.get('H',1080)),int(os.environ.get('S',20))); sc.render.use_simplify=True; sc.render.use_persistent_data=True; sc.cycles.texture_limit_render='4096'; sc.cycles.max_bounces=5; R0=rig.location.copy(); lt=[(l,l.location.copy()) for l in bpy.data.objects if l.type=='LIGHT']; sf=sc.render.fps; LP=clip in ('walk_real','run_real')
        fl=[o for o in bpy.data.objects if o.type=='MESH' and o not in ob][0]; m=fl.data.materials[0]; nt=m.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); br=nt.nodes.new('ShaderNodeTexBrick'); br.offset=.5
        for k_,v_ in (('Scale',1),('Mortar Size',.006),('Mortar Smooth',.4),('Brick Width',1.2),('Row Height',.6)): br.inputs[k_].default_value=v_
        br.inputs['Color1'].default_value=(.27,.28,.30,1); br.inputs['Color2'].default_value=(.32,.33,.35,1); br.inputs['Mortar'].default_value=(.13,.135,.145,1); nt.links.new(tc.outputs['Object'],br.inputs['Vector']); nt.links.new(br.outputs['Color'],b.inputs['Base Color']); S3=lambda a,b,u: (lambda u: Vector(a)*(1-u)+Vector(b)*u)(u*u*(3-2*u)); t1=time.time()
        for k in range(F0,F1,ST):
            fn=f'{out}/{k:04d}.jpg'
            if os.path.exists(fn): continue
            t=k/FPS+t0; f=(t%dur if LP else min(t,dur))*sf; go=v*k/FPS; o=Vector((0,-go,0)); rig.location=R0+o; u=k/max(N-1,1)
            for l,p in lt: l.location=p+o
            sc.frame_set(int(f),subframe=f-int(f)); a,b_=S3(cm[0],cm[1],u),S3(lk[0],lk[1],u)
            if mv==2: an_=2*math.pi*u; a=Vector((math.sin(an_)*a.length*.93,a.y*math.cos(an_),a.z))
            B.shot(cam,tuple(o+a),tuple(o+b_),lens,fn)
        print('took',(time.time()-t1)/max(len(range(F0,F1,ST)),1),'s a frame')
