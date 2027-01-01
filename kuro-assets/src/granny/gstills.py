"""gstills.py glb outdir  every still for the delivery sheet: six expressions, face, bodies, hat off, cane"""
import sys; sys.path[:0] = ['/home/user/sclaplab/kuro-assets/src/granny']
from grender import *
glb, out = sys.argv[1:3]; cam = load(glb, 700, 840, 20); arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]; sc = bpy.context.scene
def eye(): return (arm.matrix_world @ arm.pose.bones['eye.L'].head + arm.matrix_world @ arm.pose.bones['eye.R'].head) * .5
def shot(n, p, t, lens, rel=False): o = eye() if rel else Vector((0, 0, 0)); B.shot(cam, tuple(Vector(p) + o), tuple(Vector(t) + o), lens, f'{out}/{n}.jpg')
want = sys.argv[3].split(',') if len(sys.argv) > 3 else ['ex', 'body']
if 'ex' in want:
    play('idle'); hat(False); scooter(False); frame(.3); ms = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys and 'angry' in o.data.shape_keys.key_blocks]
    for o in ms: o.data.shape_keys.animation_data.action = None; [setattr(t, 'mute', True) for t in o.data.shape_keys.animation_data.nla_tracks]
    for e in ('smile', 'angry', 'sad', 'surprised', 'crying', 'flinch'):
        for o in ms:
            for k in o.data.shape_keys.key_blocks[1:]:
                if not k.name.startswith('fold'): k.value = 1. if k.name == e else 0.
        shot('ex_' + e, (-.16, -.72, .0), (0, 0, -.02), 66, True)
if 'body' in want:
    for n, c, t, h, s, *v in (('front', 'idle', .3, 1, 0, (-.7, -3.0, 1.1), (0, 0, .76), 66), ('back', 'idle', .3, 1, 0, (1.0, 2.9, 1.2), (0, 0, .76), 66), ('nohat', 'idle', .3, 0, 0, (-.7, -3.0, 1.1), (0, 0, .76), 66), ('seat', 'sit_idle', .3, 1, 1, (-1.75, -2.5, 1.3), (-.02, .05, .80), 66), ('cane', 'sit_cane_swing', .85, 1, 1, (-1.75, -3.0, 1.4), (-.02, .05, 1.02), 62), ('point', 'sit_point_shout', 1.5, 1, 1, (-1.3, -2.2, 1.35), (-.02, 0, .95), 62)):
        play(c); hat(bool(h)); scooter(bool(s)); frame(t); shot(n, *v)
    play('cane_swing'); hat(True); scooter(False); frame(.8); shot('angry', (-.13, -.72, .0), (0, 0, -.03), 62, True)
    play('idle'); hat(False); frame(.3); shot('perm', (-.38, -.80, .03), (0, 0, 0), 62, True); play('idle'); hat(True); frame(.3); o = arm.matrix_world @ arm.pose.bones['f_middle1.R'].head; B.shot(cam, tuple(Vector((-.3, -.42, .1)) + o), tuple(o), 52, out + '/hand.jpg')
