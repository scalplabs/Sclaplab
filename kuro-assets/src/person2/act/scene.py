"""scene.py glb clip out T0 T1 samples cams [step]   cams: name:WxH:dir x,y,z:dist:lens:bone[+bone]:off x,y,z;...   dir in the person's own directions (x = their left, y = up, z = front)"""
import bpy, sys, math, os, json, time; sys.path[:0]=['/home/user/sclaplab/kuro-assets/src/person2','/home/user/work/act']; import numpy as np; from mathutils import Vector; import blmesh as B
glb, clip, out, T0, T1, smp, cams = sys.argv[1:8]; T0, T1 = float(T0), float(T1); step = int(sys.argv[8]) if len(sys.argv) > 8 else 1; FPS = int(os.environ.get('FPS_', 30))
B.reset(); bpy.ops.import_scene.gltf(filepath=glb); sc = bpy.context.scene; B.skin_light(); rig = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
for ad in [o.animation_data for o in bpy.data.objects] + [k.animation_data for k in bpy.data.shape_keys]:
    if ad:
        ad.action = None
        for tr in ad.nla_tracks: tr.mute = tr.name.split('.')[0] != clip
F = sc.render.fps
def at(t): f = t * F; sc.frame_set(int(f), subframe=f - int(f))
C = []
for q in cams.split(';'): n, wh, d, di, le, bn, of = q.split(':'); f = lambda s: np.array([float(x) for x in s.split(',')]); C.append(dict(n=n, wh=tuple(map(int, wh.split('x'))), d=f(d), di=float(di), le=float(le), b=bn.split('+'), of=f(of), sm=14 if n != 'body' else 40)); os.makedirs(f'{out}/{n}', exist_ok=True)
N = int(round((T1 - T0) * FPS)); tr = {c['n']: [] for c in C}
hv = [o for o in bpy.data.objects if o.type == 'MESH']; [setattr(o, 'hide_viewport', True) for o in hv]
ks = list(range(0, N, 6)) + [N - 1]; t0 = time.time(); raw = {c['n']: [] for c in C}
for i in ks:
    at(T0 + i / FPS)
    for c in C: raw[c['n']].append(np.mean([rig.matrix_world @ rig.pose.bones[b].head for b in c['b']], 0))
for n in raw: r = np.array(raw[n]); tr[n] = list(np.stack([np.interp(np.arange(N), ks, r[:, j]) for j in range(3)], 1))
print('track s', round(time.time() - t0, 1), len(ks), flush=True)
[setattr(o, 'hide_viewport', False) for o in hv]; print('tracked', flush=True)
def smooth(X, s): k = np.arange(-3 * s, 3 * s + 1); w = np.exp(-k ** 2 / (2 * s * s)); w /= w.sum(); P = np.pad(np.array(X), ((3 * s, 3 * s), (0, 0)), 'edge'); return np.stack([np.convolve(P[:, j], w, 'valid') for j in range(3)], 1)
Z = lambda v: np.array([v[0], -v[2], v[1]])
cam = B.portrait(64, 64, int(smp)); sc.render.use_persistent_data = True; sc.cycles.max_bounces = 4; sc.cycles.denoising_prefilter = 'FAST'; sc.view_layers[0].cycles.use_denoising = True; hp = smooth(tr[C[0]['n']], 40).mean(0)
for l in bpy.data.objects:
    if l.type == 'LIGHT': l.location += Vector((hp[0], hp[1], 0))
scr = [m for m in bpy.data.materials if m.name.startswith('phone_screen')]; J = None
if scr: import props; J = json.load(open('/home/user/work/o/phone_suit.json')); node = [n for n in scr[0].node_tree.nodes if n.type == 'TEX_IMAGE'][0]; bs = [n for n in scr[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; bs.inputs['Emission Strength'].default_value = 1.15
for c in C: c['p'] = smooth(tr[c['n']], c['sm'])
t0 = time.time(); k = 0
for i in range(0, N, step):
    if all(os.path.exists(f"{out}/{c['n']}/{i:04d}.jpg") for c in C): continue
    at(T0 + i / FPS); k += 1
    if J:
        fr = min(int(round((T0 + i / FPS) * 30)), len(J['off']) - 1); fn = f'/tmp/scr_{os.getpid()}_{i:04d}.png'; props.page(J, fr).save(fn); im = bpy.data.images.load(fn); old = node.image; node.image = im
        if old: bpy.data.images.remove(old)
    for c in C:
        if os.path.exists(f"{out}/{c['n']}/{i:04d}.jpg"): continue
        p = c['p'][i] + Z(c['of']); d = Z(c['d'] / np.linalg.norm(c['d'])); loc = p + d * c['di']; cam.location = loc; cam.rotation_euler = (Vector(p) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = c['le']; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 24; cam.data.clip_start = .01; sc.render.resolution_x, sc.render.resolution_y = c['wh']; tq = time.time(); sc.render.filepath = f"{out}/{c['n']}/{i:04d}.jpg"; bpy.ops.render.render(write_still=True); print('T', i, c['n'], round(time.time() - tq, 1), flush=True)
    if J: os.remove(fn)
print('done', clip, k, 'frames', round((time.time() - t0) / max(k, 1), 2), 's each')
