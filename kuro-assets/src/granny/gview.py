"""gview.py pkl out WxH samples "x,y,z,tx,ty,tz,lens[,expr[,weight]];..."  loads the numpy pieces straight into Blender (y up in, z up inside)"""
import sys, pickle, numpy as np; sys.path[:0] = ['/home/user/sclaplab/kuro-assets/src/person2', '/home/user/sclaplab/kuro-assets/src/granny']
import bpy, blmesh as B
pk, out, wh, smp, shots = sys.argv[1:6]; w, h = map(int, wh.split('x')); W = '/home/user/work/g/'
NAMES = ['smile', 'angry', 'sad', 'surprised', 'crying', 'flinch']
B.reset(); cam = B.portrait(w, h, int(smp)); d = pickle.load(open(pk, 'rb')); obs = {}
def maps(nm, t, sss=True):
    m = B.mat(nm, W + t + '_c.jpg', rough=.6, normal=W + t + '_n.jpg', nstr=1.3, spec=.45); nt = m.node_tree; b = nt.nodes['Principled BSDF']; x = nt.nodes.new('ShaderNodeTexImage'); x.image = B.img(W + t + '_r.jpg', False); s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(x.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness'])
    if sss: b.inputs['Subsurface Weight'].default_value = .75; b.inputs['Subsurface Radius'].default_value = (1., .36, .18); b.inputs['Subsurface Scale'].default_value = .0022
    return m
def mk(nm, m):
    k = m.get('mat', nm)
    if m.get('tex'): return maps(nm, m['tex'], nm.startswith('mh_'))
    if k == 'eye_white': return B.mat(k, W + 'white.jpg', rough=.16, spec=.8)
    if k == 'iris': return B.mat(k, W + 'iris.jpg', rough=1., spec=0.)
    if k in ('cornea', 'tear'): q = B.mat(k, None, (.01, .01, .012) if k == 'cornea' else (.75, .62, .58), .03, spec=1.); q.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .14 if k == 'cornea' else .45; return q
    if k in ('brow_hairs', 'lashes'): return B.mat(k, m['file'], (1, 1, 1), .6, alpha=True, spec=.2)
    if k == 'teeth': return B.mat(k, m['file'], (.72, .62, .46), .3, alpha=True)
    c = m.get('color', (.6, .6, .6)); q = B.mat(k, m.get('file'), c, m.get('rough', .7), alpha=m.get('alpha', False), spec=m.get('spec', .3)); return q
for nm, m in d['m'].items():
    F = m['F']; q = F[:, 3] >= 0; faces = [tuple(f) if a else tuple(f[:3]) for f, a in zip(F.tolist(), q)]; me = bpy.data.meshes.new(nm); me.from_pydata(B.Y2Z(m['P']).tolist(), [], faces); l = me.uv_layers.new(name='UVMap'); uv = m['UV'] if 'UV' in m else m['uv'][np.maximum(F, 0)]; ms = np.concatenate([np.ones((len(F), 3), bool), q[:, None]], 1); l.data.foreach_set('uv', uv[ms].astype('f4').ravel()); me.shade_smooth(); me.materials.append(mk(nm, m)); o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); obs[nm] = o
    if 'N' in m and m.get('usen'): me.normals_split_custom_set_from_vertices(B.Y2Z(m['N']).tolist())
NAMES = d.get('names', NAMES); P0 = {n: np.array(d['m'][n]['P']) for n in obs}
E0 = np.array(d['P']['eye.L']) * [0, 1, 1]
for i, s in enumerate(shots.split(';')):
    a = s.split(','); v = [float(x) for x in a[:7]]; ex = a[7] if len(a) > 7 else ''; wt = float(a[8]) if len(a) > 8 else 1.
    for n, o in obs.items():
        m = d['m'][n]
        if m.get('mo') is not None: p = P0[n] + (wt * m['mo'][NAMES.index(ex)][0] if ex else 0); o.data.vertices.foreach_set('co', B.Y2Z(p).astype('f4').ravel()); o.data.update()
    c = np.array([0, -E0[2], E0[1]]) if 'abs' not in sys.argv else np.zeros(3); B.shot(cam, tuple(np.array(v[:3]) + c), tuple(np.array(v[3:6]) + c), v[6], f'{out}{i}.jpg')
