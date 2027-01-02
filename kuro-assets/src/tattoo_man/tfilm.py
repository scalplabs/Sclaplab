"""the man in Blender with every hair. tfilm.py still out.jpg cols WxH samples 'clip@t|camera;..' | blend out.blend | vid shot first last"""
import sys,os,math,time; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h+'/../person2',_h+'/../person3',_h]
import bpy,bmesh,numpy as np; from mathutils import Vector; import blmesh as B, look as LK; from film import follow,hairmod,play,glass; from PIL import Image
D=os.environ['P3_OUT']; NAME='ka_person3_man_tattoo'
def load(sub=1,hairs=1.,big=True):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=D+NAME+'.glb'); new=[o for o in bpy.data.objects if o not in old]; rig=[o for o in new if o.type=='ARMATURE'][0]; by={o.name.split('.')[0]:o for o in new if o.type=='MESH'}; pre=D+'t'
    def put(n,m): by[n].data.materials.clear(); by[n].data.materials.append(m)
    bo=by['mh_body']; mats=[m.name.split('.')[0] for m in bo.data.materials]; 
    for i,n in enumerate(mats): bo.data.materials[i]=LK.skinmat(pre if n=='skin' else D+'tb',scale=.0042)
    bm=bmesh.new(); bm.from_mesh(bo.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.00002); bm.to_mesh(bo.data); bm.free(); bo.data.shade_smooth()
    at=bo.data.attributes.get('custom_normal'); 
    if at: bo.data.attributes.remove(at)
    put('cornea',glass()); m,nt,b=LK.nodes('eye'); t=LK.tex(nt,pre+'_eye.png'); nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.6; b.inputs['Specular IOR Level'].default_value=0.; put('eyes',m)
    m,nt,b=LK.nodes('tear'); b.inputs['Transmission Weight'].default_value=1; b.inputs['Roughness'].default_value=.02; b.inputs['IOR'].default_value=1.33; put('tear_line',m)
    for n,c,r in (('teeth',(.72,.66,.56,1),.18),('gums',(.42,.13,.12,1),.25),('tongue',(.42,.15,.13,1),.4)): m,nt,b=LK.nodes(n); b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=r; b.inputs['Subsurface Weight'].default_value=.4; b.inputs['Subsurface Scale'].default_value=.002; put(n,m)
    m,nt,b=LK.nodes('gold'); b.inputs['Base Color'].default_value=(.94,.60,.22,1); b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=.17; put('necklace',m)
    for m in by['outfit_pants'].data.materials: b=m.node_tree.nodes['Principled BSDF']; b.inputs['Sheen Weight'].default_value=.12; b.inputs['Anisotropic'].default_value=.35
    for n in ('mh_body','cornea','eyes'):
        if sub: s=by[n].modifiers.new('smooth','SUBSURF'); s.levels=0; s.render_levels=sub
    f=np.load(D+'tattoo_film.npz'); emp=follow(rig,['head'],[f['head'].tolist()]); hm=LK.hairmat('hair_black',1.,.10,.24,.30,.04); bpy.data.objects.remove(by['hair']); P=f['hair']; st=int(round(1/hairs)); P=P[::st]; k=st**.5; h=LK.strands('hair_strands',P,hm,.000048*k,.000034*k); hairmod(h,emp,np.ones((P.shape[0]*P.shape[1],1))); q=f['baby']; h2=LK.strands('hair_fine',q,hm,.000028,.00001); hairmod(h2,emp,np.ones((q.shape[0]*q.shape[1],1)))
    return rig,[o for o in bpy.data.objects if o not in old]
def scene(w,h,s):
    cam=B.portrait(w,h,s); sc=bpy.context.scene; sc.cycles.transparent_max_bounces=16; sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2; return cam,sc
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
