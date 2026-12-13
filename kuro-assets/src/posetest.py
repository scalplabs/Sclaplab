"""Render one small frame per animation clip of a rigged GLB (re-imported) into a strip, to check poses.
usage: python3 posetest.py name out.jpg [clip:t ...]   (default: every clip at its middle)
"""
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, preview

def main(name, out, picks):
    kit.reset()
    bpy.ops.import_scene.gltf(filepath=os.path.join(kit.GLB, name + '.glb'))
    sc = bpy.context.scene; sc.render.fps = 30
    arm = [o for o in sc.objects if o.type == 'ARMATURE'][0]
    ad = arm.animation_data or arm.animation_data_create()
    for t in ad.nla_tracks: t.mute = True
    acts = {a.name.split('_rig')[0].split('|')[0]: a for a in bpy.data.actions}
    if not picks:
        picks = [(n, (a.frame_range[0] + a.frame_range[1]) / 2 / 30) for n, a in acts.items()]
    [bpy.data.objects.remove(o) for o in list(sc.objects) if o.name.startswith('Icosphere')]
    obs = [o for o in sc.objects if o.type == 'MESH']
    bpy.context.view_layer.update()
    mn = Vector((1e9,) * 3); mx = -mn
    for o in obs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    ctr = (mn + mx) / 2 + Vector((0, 0, .1)); size = (mx - mn).length * 1.05
    bpy.ops.mesh.primitive_plane_add(size=size * 8, location=(ctr.x, ctr.y, mn.z))
    fl = bpy.context.object; fm = bpy.data.materials.new('floor'); fm.use_nodes = True
    fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.36, .37, .39, 1); fl.data.materials.append(fm)
    preview.setup_world(.6); s = size
    preview.light('key', (ctr.x - s * 1.2, ctr.y - s * 1.6, ctr.z + s * 1.6), 120 * s * s, s * 1.2)
    preview.light('fill', (ctr.x + s * 1.8, ctr.y - s * 1.0, ctr.z + s * .6), 40 * s * s, s * 1.5)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); cam.data.lens = 50
    a = math.radians(float(os.environ.get('PT_AZ', -40))); e = math.radians(12)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    fov = 2 * math.atan(18 / 50); dist = (size * .55) / math.tan(fov / 2)
    cam.location = ctr + d * dist; cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = True
    sc.render.resolution_x = 320; sc.render.resolution_y = 320
    sc.view_settings.view_transform = 'AgX'; sc.render.image_settings.file_format = 'JPEG'
    files = []
    for i, (n, t) in enumerate(picks):
        act = acts.get(n)
        if act is None: print('no clip', n, list(acts)); continue
        ad.action = act
        try:
            if act.slots: ad.action_slot = act.slots[0]
        except Exception: pass
        sc.frame_set(int(round(1 + t * 30)))
        f = f'/tmp/pt_{i}.jpg'; sc.render.filepath = f; bpy.ops.render.render(write_still=True); files.append((n, f))
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (320 * min(6, len(files)), 320 * math.ceil(len(files) / 6)), (0, 0, 0)); dr = ImageDraw.Draw(im)
    for i, (n, f) in enumerate(files):
        im.paste(Image.open(f), ((i % 6) * 320, (i // 6) * 320)); dr.text(((i % 6) * 320 + 6, (i // 6) * 320 + 4), n, fill=(255, 255, 0))
    im.save(out, quality=85)

if __name__ == '__main__':
    a = sys.argv[1:]
    picks = [(p.split(':')[0], float(p.split(':')[1])) for p in a[2:]]
    main(a[0], a[1], picks)
