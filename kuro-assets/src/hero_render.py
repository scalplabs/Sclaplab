import sys, os, math
sys.path.insert(0, '/home/user/sclaplab/kuro-assets/src')
import kit, bpy
from mathutils import Vector
kit.reset()
bpy.ops.import_scene.gltf(filepath=os.path.join(kit.GLB, 'ka_hero_grand_rotunda.glb'))
sc = bpy.context.scene
mode = sys.argv[1]; out = sys.argv[2]; res = int(sys.argv[3]); samples = int(sys.argv[4]); shot = sys.argv[5]
fly = shot.startswith('fly@')
want = {'illuminate', 'flythrough'} if fly else {'illuminate', 'open'}
for o in bpy.data.objects:
    ad = o.animation_data
    if not ad: continue
    ad.action = None
    for tr in ad.nla_tracks:
        tr.mute = tr.name not in want
        for st in tr.strips: st.extrapolation = 'HOLD'
sc.frame_set(int(1 + 24 * float(shot[4:])) if fly else 91)   # the glTF importer lays clips out at 24 fps
# ground
bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, -.01))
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
except Exception as ex: print('SKYERR', ex)
nt.links.new(sky.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = .06 if night else (.35 if dusk else .25)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = .15 if night else (1.6 if dusk else 4.5); sun.data.angle = .05
sun.data.color = (1, .62, .38) if dusk else (1, .96, .9)
sun.rotation_euler = (math.radians(84 if dusk else 55), 0, math.radians(-160 if dusk else -20))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
shots = {'front': ((18, -100, 12), (0, -8, 15), 38), 'aerial': ((-78, -105, 66), (0, -10, 12), 40), 'close': ((-14, -38, 3.5), (0, -8, 18), 26),
         'door': ((0, -21.5, 4.4), (0, 2, 7.2), 24), 'hall': ((1.0, -5.4, 3.8), (-1.6, 3.0, 7.8), 14), 'dome': ((0, -4.5, 4.7), (0, .6, 30), 13)}
cam.data.clip_end = 2000; cam.data.clip_start = .05
if fly:
    cam.matrix_world = bpy.data.objects['cam_flythrough'].matrix_world.copy(); cam.data.lens = 18
else:
    loc, tgt, lens = shots[shot]
    cam.location = loc; cam.data.lens = lens
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
if fly or shot in ('door', 'hall', 'dome'):   # soft fill inside the hall (the glow materials carry most of the light)
    for i, (p, e, r) in enumerate((((0, 0, 12.5), 3500, 3.0), ((0, 0, 24), 2500, 2.0), ((0, 6, 6), 600, 1.5), ((0, -6, 6), 600, 1.5))):
        L = bpy.data.objects.new(f'fill{i}', bpy.data.lights.new(f'fill{i}', 'POINT')); sc.collection.objects.link(L)
        L.location = p; L.data.energy = e; L.data.shadow_soft_size = r; L.data.color = (1, .9, .78)
    sc.view_settings.exposure = -1.1
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.render.resolution_x = res; sc.render.resolution_y = int(res * 9 / 16)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
