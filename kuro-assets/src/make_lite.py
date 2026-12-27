"""Make a light copy of a hero GLB for wide shots and real-time use: decimates dense meshes and halves textures.
The hero GLB stays untouched for close-up renders.  usage: python3 make_lite.py NAME [ratio] [tex_px]
writes glb/NAME_lite.glb (same clips, same names)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, bpy
name = sys.argv[1]; ratio = float(sys.argv[2]) if len(sys.argv) > 2 else .35; px = int(sys.argv[3]) if len(sys.argv) > 3 else 512
kit.reset()
bpy.ops.import_scene.gltf(filepath=os.path.join(kit.GLB, name + '.glb'))
done = set()
for o in bpy.data.objects:
    if o.type != 'MESH' or o.data.name in done: continue
    done.add(o.data.name)
    n = len(o.data.polygons)
    if n > 1500 and not o.data.shape_keys and not any(m.type == 'ARMATURE' for m in o.modifiers):
        md = o.modifiers.new('dec', 'DECIMATE'); md.ratio = max(ratio, 1500.0 / n)
for im in bpy.data.images:
    if im.size[0] > px: im.scale(px, int(px * im.size[1] / im.size[0]))
out = os.path.join(kit.GLB, name + '_lite.glb')
for o in bpy.data.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=False, export_apply=True, export_yup=True,
                          export_image_format='JPEG', export_jpeg_quality=80, export_animations=True, export_animation_mode='NLA_TRACKS')
print('LITE', out, os.path.getsize(out) // 1024, 'KB')
