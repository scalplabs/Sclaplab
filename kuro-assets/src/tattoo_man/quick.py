"""small grey or coloured test pictures of plain meshes"""
import bpy,sys,numpy as np; from mathutils import Vector
Z=lambda P: np.stack([P[...,0],-P[...,2],P[...,1]],-1)
def start(w=500,h=900,s=16):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=s; sc.cycles.use_denoising=True; W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[1].default_value=.45; W.node_tree.nodes['Background'].inputs[0].default_value=(.5,.53,.57,1)
    for loc,e,size in (((-2.5,-2.6,2.7),215,1.5),((3.4,-2.2,1.7),34,2.4),((2.3,2.6,2.6),80,1.1),((-2.2,2.8,2.3),55,1.1)):
        l=bpy.data.objects.new('a',bpy.data.lights.new('a','AREA')); sc.collection.objects.link(l); l.data.size=size; l.data.energy=e; l.location=loc; l.rotation_euler=(Vector((0,0,1.15))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.35; return c
def mesh(n,P,F,col=(.55,.36,.27),rough=.5,sub=0,loc=(0,0,0)):
    u=np.unique(F[F>=0]); mp=np.full(len(P),-1); mp[u]=np.arange(len(u)); me=bpy.data.meshes.new(n); me.from_pydata((Z(P[u])+np.array(loc)).tolist(),[],[[int(mp[i]) for i in f if i>=0] for f in F]); me.shade_smooth(); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; me.materials.append(m)
    if sub: s=o.modifiers.new('s','SUBSURF'); s.render_levels=sub
    return o
def shots(c,views,out,cols=None):
    """views: (camera xyz, target xyz, lens)"""
    from PIL import Image; I=[]
    for i,(a,b,l) in enumerate(views): c.location=a; c.rotation_euler=(Vector(b)-Vector(a)).to_track_quat('-Z','Y').to_euler(); c.data.lens=l; bpy.context.scene.render.filepath='/tmp/_q.png'; bpy.ops.render.render(write_still=True); I.append(Image.open('/tmp/_q.png').convert('RGB'))
    w,h=I[0].size; cols=cols or len(I); S=Image.new('RGB',(cols*w,-(-len(I)//cols)*h)); [S.paste(x,((i%cols)*w,(i//cols)*h)) for i,x in enumerate(I)]; S.save(out,quality=90)
