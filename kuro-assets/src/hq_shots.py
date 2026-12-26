"""Render shots of the HQ human GLB: python3 hq_shots.py OUTDIR shot ...   shot = name:clip:sec:az:el:target_z:dist[:lens]
clip '-' = rest pose.  Writes OUTDIR/name.jpg.  Optional --frames clip:start:end:step:az:el:tz:dist -> numbered frames."""
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from preview import setup_world, light

GLB = os.path.join(kit.GLB, os.environ.get('HQ_NAME', 'ka_human_hq') + '.glb')

def scene():
    kit.reset()
    bpy.ops.import_scene.gltf(filepath=GLB)
    arm = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE'][0]
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    fl = bpy.context.object; fm = bpy.data.materials.new('floor'); fm.use_nodes = True
    fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.32, .33, .35, 1)
    fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .55
    fl.data.materials.append(fm)
    if os.environ.get('HQ_SEAT'):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, .16, .225)); st = bpy.context.object; st.scale = (.46, .42, .45)
        sm = bpy.data.materials.new('seat'); sm.use_nodes = True; sm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.25, .16, .1, 1)
        st.data.materials.append(sm)
    setup_world(.45)
    light('key', (-2.2, -3.0, 3.2), 900, 2.2, (1, .95, .88))
    light('fill', (3.0, -2.0, 1.6), 260, 3.0, (.85, .9, 1))
    light('rim', (1.0, 3.2, 2.8), 650, 1.6)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.scene.collection.objects.link(cam)
    sc = bpy.context.scene; sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('HQ_SAMPLES', 40)); sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
    sc.render.fps = 30
    return arm, cam, sc

_PROP = []
def place_prop(arm):
    """HQ_PROP=glbname:bone:rx,ry,rz:dx,dy,dz -> import once, snap to the bone's current world matrix with that offset"""
    spec = os.environ.get('HQ_PROP')
    if not spec: return
    from mathutils import Matrix, Euler, Vector
    nm, bone, rot, off = (spec.split(':') + ['0,0,0', '0,0,0'])[:4]
    if not _PROP:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(kit.GLB, nm + '.glb'))
        new = [o for o in bpy.data.objects if o not in before]
        piv = bpy.data.objects.new('prop_pivot', None); bpy.context.scene.collection.objects.link(piv)
        for o in new:
            if o.parent is None: o.parent = piv
        _PROP.append(piv)
    piv = _PROP[0]
    pb = arm.pose.bones[bone]; bpy.context.view_layer.update()
    M = arm.matrix_world @ pb.matrix
    piv.matrix_world = M @ Matrix.Translation(Vector([float(v) for v in off.split(',')])) @ Euler([float(v) for v in rot.split(',')]).to_matrix().to_4x4()

def set_clip(arm, clip):
    ad = arm.animation_data
    if ad:
        for tr in list(ad.nla_tracks): ad.nla_tracks.remove(tr)
        ad.action = None
    if clip == '-':
        for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.rotation_euler = (0, 0, 0)
        return
    acts = [a for a in bpy.data.actions if a.name == clip or a.name.startswith(clip + '_') or a.name.startswith(clip + '.')]
    if not acts: acts = [a for a in bpy.data.actions if clip in a.name]
    arm.animation_data_create().action = acts[0]
    a = acts[0]
    for o in bpy.context.scene.objects:
        k = o.data.shape_keys if o.type == 'MESH' else None
        if not k: continue
        kad = k.animation_data_create()
        sl = [x for x in getattr(a, 'slots', []) if x.target_id_type == 'KEY' and x.identifier[2:].split('.')[0] == o.name.split('.')[0]]
        if sl:
            kad.action = a
            try: kad.action_slot = sl[0]
            except Exception: pass
        else:
            kad.action = None
            for kb in k.key_blocks[1:]: kb.value = 0

def aim(cam, az, el, tz, dist, lens=50, tx=0.0):
    cam.data.lens = lens; cam.data.clip_start = .01
    a = math.radians(az); e = math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    tgt = Vector((tx, 0, tz)); cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()

if __name__ == '__main__':
    args = sys.argv[1:]
    out = args[0]; os.makedirs(out, exist_ok=True)
    arm, cam, sc = scene()
    rx, ry = [int(v) for v in os.environ.get('HQ_RES', '720x960').split('x')]
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    i = 1
    while i < len(args):
        a = args[i]
        if a == '--frames':
            clip, s0, s1, step, az, el, tz, dist = args[i + 1].split(':')
            set_clip(arm, clip)
            f = float(s0); k = 0
            while f <= float(s1) + 1e-6:
                sc.frame_set(int(round(1 + f * 30))); aim(cam, float(az), float(el), float(tz), float(dist))
                sc.render.filepath = os.path.join(out, f'{clip}_{k:04d}.jpg'); bpy.ops.render.render(write_still=True)
                f += float(step); k += 1
            i += 2; continue
        p = a.split(':')
        name, clip, sec, az, el, tz, dist = p[:7]; lens = float(p[7]) if len(p) > 7 else 50
        set_clip(arm, clip)
        sc.frame_set(int(round(1 + float(sec) * 30)))
        place_prop(arm)
        aim(cam, float(az), float(el), float(tz), float(dist), lens)
        sc.render.filepath = os.path.join(out, name + '.jpg'); bpy.ops.render.render(write_still=True)
        i += 1
