"""Hero-quality Cycles still of a set GLB with its real light sources.
usage: python3 set_render.py GLBNAME OUT.jpg WIDTH SAMPLES "x,y,z/tx,ty,tz/lens" [clips]
env:  AT=seconds (clip time)  EXPO=exposure  HDRI=path (default ph/hansaplatz)  HDRI_S=strength  HDRI_ROT=deg
      EXTRA_GLBS='name@x,y,z,rz;...'  FSTOP=f-number (depth of field, focus on the target)  BOUNCES=n
      LIGHTS_JSON=path (default glb/<name>.lights.json)  LSCALE=light power multiplier  HIDE=prefixes"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, bpy
from mathutils import Vector
kit.reset()
name, out, res, samples, shot = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
want = {'illuminate'} | (set(sys.argv[6].split(',')) if len(sys.argv) > 6 else set())
bpy.ops.import_scene.gltf(filepath=os.path.join(kit.GLB, name + '.glb'))
for spec in filter(None, os.environ.get('EXTRA_GLBS', '').split(';')):
    nm, pos = spec.split('@'); px, py, pz, prz = map(float, pos.split(','))
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(kit.GLB, nm + '.glb'))
    holder = bpy.data.objects.new('xtra_' + nm, None); bpy.context.scene.collection.objects.link(holder)
    for o in set(bpy.data.objects) - before - {holder}:
        if o.parent is None: o.parent = holder
    holder.location = (px, py, pz); holder.rotation_euler = (0, 0, prz)
sc = bpy.context.scene
for o in bpy.data.objects:
    if any(o.name.startswith(p) for p in filter(None, os.environ.get('HIDE', '').split(','))): o.hide_render = True
    ad = o.animation_data
    if not ad: continue
    ad.action = None
    for tr in ad.nla_tracks:
        tr.mute = tr.name not in want
        for st in tr.strips: st.extrapolation = 'HOLD'
sc.frame_set(int(1 + 24 * float(os.environ.get('AT', 3))))
# skin: subsurface scattering (not carried by glTF), a little sheen on the HQ garments
for m in bpy.data.materials:
    if not m.use_nodes: continue
    bs = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
    if not bs: continue
    if m.name.split('.')[0] == 'HQ_Skin':
        bs[0].inputs['Subsurface Weight'].default_value = .22; bs[0].inputs['Subsurface Radius'].default_value = (1.0, .42, .26)
        bs[0].inputs['Subsurface Scale'].default_value = .012
    if m.name.split('.')[0] in ('HQ_Sweat', 'HQ_Chino', 'HQ_Apron', 'HQ_Sock'):
        bs[0].inputs['Sheen Weight'].default_value = .3
# world: HDRI seen through the windows
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
hp = os.environ.get('HDRI', os.path.join(kit.TEX, 'ph', 'hansaplatz', 'hansaplatz_2k.hdr'))
if hp and os.path.exists(hp):
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(hp)
    mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(float(os.environ.get('HDRI_ROT', 0))))
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = float(os.environ.get('HDRI_S', 1.0))
# real lights
lj = os.environ.get('LIGHTS_JSON', os.path.join(kit.GLB, name + '.lights.json'))
ls = float(os.environ.get('LSCALE', 1.0))
if os.path.exists(lj):
    for i, L in enumerate(json.load(open(lj))):
        ld = bpy.data.lights.new(f'L{i}', L['kind'])
        ld.energy = L['watts'] * ls; ld.color = L['col']
        if L['kind'] == 'AREA':
            ld.shape = 'RECTANGLE'; ld.size, ld.size_y = L['size'][0], L['size'][1]
        elif L['kind'] == 'SPOT':
            ld.spot_size = math.radians(70); ld.spot_blend = .6; ld.shadow_soft_size = .08
        else:
            ld.shadow_soft_size = .05
        lo = bpy.data.objects.new(f'L{i}', ld); sc.collection.objects.link(lo)
        x, y, z = L['loc']; lo.location = (x, -z * 0 + y, z) if False else (x, y, z)
        lo.rotation_euler = L['rot']
        lo.visible_camera = False
# glTF is y-up: the importer converts back to Blender z-up, and the light list is already in Blender coords
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
parts = shot.split('/'); loc = Vector(map(float, parts[0].split(','))); tgt = Vector(map(float, parts[1].split(',')))
cam.location = loc; cam.data.lens = float(parts[2]); cam.data.clip_start = .02; cam.data.clip_end = 500
cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
cam.data.sensor_width = 36
if os.environ.get('FSTOP'):
    cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (tgt - loc).length; cam.data.dof.aperture_fstop = float(os.environ['FSTOP'])
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.cycles.max_bounces = int(os.environ.get('BOUNCES', 10)); sc.cycles.transparent_max_bounces = 64
sc.cycles.sample_clamp_indirect = 8.0; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.resolution_x = res; sc.render.resolution_y = int(res * 9 / 16)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = float(os.environ.get('EXPO', 0))
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
