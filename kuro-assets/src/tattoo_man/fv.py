"""skin in moving poses, painted: python fv.py out 'clip@t;..' ; top: new flesh, bottom: plain skinning"""
from tbuild import *; import quick as Q,bpy
s=skin(); fl=Flesh(s); U=np.load(OUT+'Uat.npy'); U[s.nF[0]:-s.nF[2]]=0; cam=Q.start(430,520,8); L=sys.argv[2].split(';'); v=[[],[]]; mt=None
for k,x in enumerate(L):
    n,t,*a=x.split('@'); M_=Clip(s.rig,s.G,n).pose(float(t)); ang=np.radians(float(a[0]) if a else 25)
    for j in range(2):
        X=lbs(s.P+(fl(M_) if j==0 else 0),s.W,M_); ctr=(M_[s.rig.names.index('chest')]@np.r_[s.rig.P['chest'],1])[:3]; o=Q.mesh(f'b{k}{j}',X+[k*9,0,-j*9],s.F,sub=1); me=o.data; l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',U[s.F>=0].astype('f4').ravel()); m=me.materials[0]; nt=m.node_tree; i=nt.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(OUT+'tb_col.png',check_existing=True); nt.links.new(i.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']); c=np.array([k*9+ctr[0],-ctr[2]+j*9,ctr[1]-.03]); v[j].append((tuple(c+[2.6*np.sin(ang),-2.6*np.cos(ang),.15]),tuple(c),75))
for l in [o for o in bpy.data.objects if o.type=='LIGHT']:
    for k in range(len(L)):
        for j in range(2):
            if k or j: m=l.copy(); bpy.context.scene.collection.objects.link(m); m.location.x+=9*k; m.location.y+=9*j
Q.shots(cam,v[0]+v[1],sys.argv[1],len(L))
