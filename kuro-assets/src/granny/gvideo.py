"""gvideo.py glb outdir WxH samples fps "clip:t0:t1:cam[:opts];..."  frames of each clip, numbered"""
import sys, os; sys.path[:0] = ['/home/user/sclaplab/kuro-assets/src/granny']
from grender import *
glb, out, wh, smp, fps, jobs = sys.argv[1:7]; w, h = map(int, wh.split('x')); cam = load(glb, w, h, int(smp)); sc = bpy.context.scene; sc.cycles.max_bounces = 3; sc.cycles.transparent_max_bounces = 12; os.makedirs(out, exist_ok=True); fps = float(fps)
part = [int(x) for x in sys.argv[7].split('/')] if len(sys.argv) > 7 else (0, 1)
for k, j in enumerate(jobs.split(';')):
    c, a, b, cm, *op = j.split(':'); op = op[0].split(',') if op else []; play(c); hat('nohat' not in op); scooter('scooter' in op); v = [float(x) for x in cm.split(',')]; n = int(round((float(b) - float(a)) * fps))
    for i in range(n):
        f = f'{out}/{k}_{i:04d}.jpg'
        if i % part[1] != part[0] or os.path.exists(f): continue
        frame(float(a) + i / fps); B.shot(cam, v[:3], v[3:6], v[6], f)
