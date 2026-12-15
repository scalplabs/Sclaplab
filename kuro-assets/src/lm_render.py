import sys, os, math
sys.path.insert(0, '/home/user/sclaplab/kuro-assets/src')
import kit, bpy
from mathutils import Vector
kit.reset()
GLBNAME = sys.argv.pop(1)
bpy.ops.import_scene.gltf(filepath=os.path.join(kit.GLB, GLBNAME + '.glb'))
# EXTRA_GLBS="name@x,y,z,rz;name2@..." adds drop-in pieces (e.g. the atmosphere pack) placed in the scene
for spec in filter(None, os.environ.get('EXTRA_GLBS', '').split(';')):
    nm, pos = spec.split('@'); px, py, pz, prz = map(float, pos.split(','))
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(kit.GLB, nm + '.glb'))
    holder = bpy.data.objects.new('xtra_' + nm, None); bpy.context.scene.collection.objects.link(holder)
    for o in set(bpy.data.objects) - before - {holder}:
        if o.parent is None: o.parent = holder
    holder.location = (px, py, pz); holder.rotation_euler = (0, 0, prz)
sc = bpy.context.scene
for o in bpy.data.objects:   # HIDE="prefix1,prefix2" leaves those objects out (before/after shots)
    if any(o.name.startswith(p) for p in filter(None, os.environ.get('HIDE', '').split(','))): o.hide_render = True
mode = sys.argv[1]; out = sys.argv[2]; res = int(sys.argv[3]); samples = int(sys.argv[4]); shot = sys.argv[5]
WANT_EXTRA = set(sys.argv[6].split(',')) if len(sys.argv) > 6 else set()
ride = shot.startswith('ride@')
fly = shot.startswith('fly@') or ride
CAMOBJ = 'cam_ride' if ride else 'cam_flythrough'
want = ({'illuminate', 'ride' if ride else 'flythrough'} if fly else {'illuminate', 'open'}) | WANT_EXTRA
for o in bpy.data.objects:
    ad = o.animation_data
    if not ad: continue
    ad.action = None
    for tr in ad.nla_tracks:
        tr.mute = tr.name not in want
        for st in tr.strips: st.extrapolation = 'HOLD'
sc.frame_set(int(1 + 24 * float(shot.split('@')[1])) if fly else (int(1 + 24 * float(os.environ['AT'])) if os.environ.get('AT') else 91))   # the glTF importer lays clips out at 24 fps
# ground
space = mode == 'space'
bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, -.01 - (1e5 if space else 0)))
fm = bpy.data.materials.new('ground'); fm.use_nodes = True
b = fm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.18, .2, .17, 1); b.inputs['Roughness'].default_value = .9
bpy.context.object.data.materials.append(fm)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes['Background']
dusk = mode in ('dusk', 'night'); night = mode == 'night'
sky = nt.nodes.new('ShaderNodeTexSky')
print('SKYTYPES', [e.identifier for e in sky.bl_rna.properties['sky_type'].enum_items])
try: sky.sky_type = 'MULTIPLE_SCATTERING'
except Exception: pass
try:
    sky.sun_elevation = math.radians(4 if dusk else 35); sky.sun_rotation = math.radians(200 if dusk else 160)
    sky.air_density = 1.0
    for k in ('aerosol_density', 'dust_density'):
        if hasattr(sky, k): setattr(sky, k, 2.5 if dusk else 1.0)
    if night and hasattr(sky, 'sun_disc'): sky.sun_disc = False
except Exception as ex: print('SKYERR', ex)
nt.links.new(sky.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = .06 if night else (.35 if dusk else .25)
if space: bg.inputs['Strength'].default_value = 0.0
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = .15 if night else (1.6 if dusk else 4.5); sun.data.angle = .05
if night: sun.visible_glossy = False  # no moon-disc reflections in glass
if space: sun.data.energy = float(os.environ.get('SUN', 4.0))
sun.data.color = (1, .62, .38) if dusk else (1, .96, .9)
sun.rotation_euler = (math.radians(84 if dusk else 55), 0, math.radians(-160 if dusk else -20))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
# shot: "x,y,z/tx,ty,tz/lens" (add "/in" for an interior: soft fill light at the target) or "fly@SECONDS"
cam.data.clip_end = 2000; cam.data.clip_start = .05
inside = False
if fly:
    cam.matrix_world = [o for o in bpy.data.objects if o.name.startswith(CAMOBJ)][0].matrix_world.copy(); cam.data.lens = 18; inside = True
else:
    parts = shot.split('/'); loc = Vector(map(float, parts[0].split(','))); tgt = Vector(map(float, parts[1].split(',')))
    cam.location = loc; cam.data.lens = float(parts[2]); inside = len(parts) > 3
    cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
if inside:
    p = cam.location * .5 + (tgt if not fly else cam.location) * .5 + Vector((0, 0, 2.5))
    L = bpy.data.objects.new('fill', bpy.data.lights.new('fill', 'POINT')); sc.collection.objects.link(L)
    L.location = p; L.data.energy = float(os.environ.get('FILL', 1200)); L.data.shadow_soft_size = 2.0; L.data.color = (1, .9, .78)
    sc.view_settings.exposure = float(os.environ.get('EXPO', -.6))
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.cycles.transparent_max_bounces = 128   # stacked haze cards turn black past the default 8
sc.render.resolution_x = res; sc.render.resolution_y = int(res * 9 / 16)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
