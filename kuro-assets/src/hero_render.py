import sys, os, math
sys.path.insert(0, '/home/user/sclaplab/kuro-assets/src')
import kit, bpy
from mathutils import Vector
kit.reset()
bpy.ops.import_scene.gltf(filepath=os.path.join(kit.GLB, 'ka_hero_grand_rotunda.glb'))
sc = bpy.context.scene; sc.render.fps = 30; sc.frame_set(90)
mode = sys.argv[1]; out = sys.argv[2]; res = int(sys.argv[3]); samples = int(sys.argv[4])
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
shots = {'front': ((18, -100, 12), (0, -8, 15), 38), 'aerial': ((-78, -105, 66), (0, -10, 12), 40), 'close': ((-14, -38, 3.5), (0, -8, 18), 26)}
loc, tgt, lens = shots[sys.argv[5]]
cam.location = loc; cam.data.lens = lens; cam.data.clip_end = 2000
cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.render.resolution_x = res; sc.render.resolution_y = int(res * 9 / 16)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
