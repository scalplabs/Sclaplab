"""vid.py shot first last : frames of one shot into ../o/v3/<shot>/"""
import sys,math,os,time; from film import *
W,H,SM=int(os.environ.get('W',1280)),int(os.environ.get('H',720)),int(os.environ.get('S',14)); FPS=24; C=['idle']
# shot: seconds, people [(who, clip, start time, x, y, turn deg, moves)], camera from -> to (relative to the first person's path), look, lens
SH=dict(
 a=(4.0,[('w','walk_real',0,-.42,0,0,1),('m','walk_real',.55,.42,.15,0,1)],((.9,-5.4,1.3),(.3,-4.7,1.3)),((0,0,.84),(0,0,.86)),45),
 b=(3.0,[('m','run_real',0,0,0,0,1)],((4.3,-2.2,1.1),(3.9,-3.0,1.15)),((0,0,.88),(0,0,.88)),42),
 c=(3.0,[('w','smile',0,0,0,0,0)],((.42,-1.35,1.56),(.25,-1.25,1.56)),((0.03,0,1.47),(0.03,0,1.48)),62),
 d=(3.5,[('m','talk',0,0,0,0,0)],((-.9,-2.5,1.5),(-.5,-2.3,1.5)),((0,0,1.38),(0,0,1.40)),48),
 e=(3.0,[('w','jog_real',0,0,0,0,1)],((-3.9,-2.5,1.1),(-3.3,-3.2,1.15)),((0,0,.82),(0,0,.82)),42),
 f=(3.5,[('w','wave',0,-.45,0,0,0),('m','idle',0,.42,.1,0,0)],((.3,-4.0,1.4),(.1,-3.7,1.4)),((0,0,1.15),(0,0,1.15)),48))
SH.update(
 z1=(3.0,[('z','walk_real',0,0,0,0,1)],((1.7,-4.3,1.3),(1.0,-3.9,1.35)),((0,0,.80),(0,0,.80)),40),
 z2=(2.0,[('z','run_real',0,0,0,0,1)],((3.9,-2.7,1.1),(3.5,-3.2,1.15)),((0,0,.86),(0,0,.86)),42),
 z3=(2.5,[('z','talk',0,0,0,0,0)],((.50,-1.55,1.56),(.30,-1.45,1.56)),((0,0,1.52),(0,0,1.53)),60),
 z4=(2.0,[('z','walk_real',.3,0,0,0,1)],((2.6,3.4,1.4),(1.6,3.9,1.4)),((0,0,.82),(0,0,.82)),38),
 z5=(2.5,[('z','wave',0,0,0,0,0)],((-.5,-3.7,1.4),(-.3,-3.5,1.4)),((0,0,1.02),(0,0,1.02)),36))
if __name__=='__main__':
    nm=sys.argv[1]; T,ppl,cm,lk,lens=SH[nm]; N=int(T*FPS); F0,F1=int(sys.argv[2]),min(int(sys.argv[3]),N); ST=int(os.environ.get('STEP',1)); out=os.environ.get('P3_OUT','./out/')+'frames/'+nm; os.makedirs(out,exist_ok=True); B.reset(); P=[]
    for who,clip,t0,x,y,turn,mv in ppl:
        rig,ob=load(who,int(os.environ.get('SB',1)),float(os.environ.get('HF',.5))); play(ob,clip); ex=0
        a=[a for a in bpy.data.actions if a.name.split('.')[0].startswith(clip)]; import json,struct
        f=open(D+NM[who],'rb'); f.read(12); g=json.loads(f.read(struct.unpack('<I4s',f.read(8))[0])); an=[q for q in g['animations'] if q['name']==clip][0]; v=(an.get('extras') or {}).get('speed_mps',0.); dur=max(g['accessors'][s['input']]['max'][0] for s in an['samplers']); P.append((rig,ob,clip,t0,x,y,turn,v if mv else 0,dur)); print(who,clip,'speed',v,'len',dur)
    import resource; pk=lambda w: print(w,'peak GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,flush=True); pk('loaded'); sc=bpy.context.scene; cam=B.portrait(W,H,SM); (LK.zlight() if nm[0]=='z' else None); sc.cycles.transparent_max_bounces=10; sc.cycles.max_bounces=5; sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2; sc.render.use_simplify=True; sc.cycles.texture_limit_render='2048'; R0=[p[0].location.copy() for p in P]; em=None; lt=[(l,l.location.copy()) for l in bpy.data.objects if l.type=='LIGHT']; fl=[o for o in bpy.data.objects if o.type=='MESH' and o not in sum([p[1] for p in P],[])]; print('set',[o.name for o in fl]); fl0=[o.location.copy() for o in fl]; sf=sc.render.fps
    m=fl[0].data.materials[0]; nt=m.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); br=nt.nodes.new('ShaderNodeTexBrick'); br.offset=.5
    for k_,v_ in (('Scale',1),('Mortar Size',.006),('Mortar Smooth',.4),('Brick Width',1.2),('Row Height',.6)): br.inputs[k_].default_value=v_
    br.inputs['Color1'].default_value=(.27,.28,.30,1); br.inputs['Color2'].default_value=(.32,.33,.35,1); br.inputs['Mortar'].default_value=(.13,.135,.145,1); nt.links.new(tc.outputs['Object'],br.inputs['Vector']); nt.links.new(br.outputs['Color'],b.inputs['Base Color'])
    # every person's own clip time: two people on one frame clock, so shift their strips
    for rig,ob,clip,t0,*_ ,dur in P:
        for o in ob:
            for ad in (o.animation_data,o.data.shape_keys.animation_data if o.type=='MESH' and o.data.shape_keys else None):
                if ad:
                    for tr in ad.nla_tracks:
                        if tr.name.split('.')[0]==clip:
                            for s in tr.strips: L=dur*sf; s.action_frame_start=0; s.action_frame_end=L; s.repeat=12; s.frame_start=-t0*sf-L*2; s.extrapolation='HOLD'
    def S3(a,b,u): u=u*u*(3-2*u); return Vector(a)*(1-u)+Vector(b)*u
    t1=time.time()
    for k in range(F0,F1,ST):
        fn=f'{out}/{k:04d}.jpg'
        if os.path.exists(fn): continue
        t=k/FPS; f=t*sf; go=P[0][7]*t
        for (rig,ob,clip,t0,x,y,turn,v,dur),r0 in zip(P,R0): rig.location=r0+Vector((x,y-go if v else y,0)); 
        o=Vector((0,-go,0))
        for l,p in lt: l.location=p+o
        u=k/max(N-1,1); sc.frame_set(int(f),subframe=f-int(f)); B.shot(cam,tuple(o+S3(cm[0],cm[1],u)),tuple(o+S3(lk[0],lk[1],u)),lens,fn); pk(k)
    print('took',(time.time()-t1)/max(len(range(F0,F1,ST)),1),'s a frame')
