"""quick look at the HQ head (no rig): python3 hq_headtest.py OUT.jpg"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
import numpy as np
import bpy
from mathutils import Vector
import kit
import a_human_hq as H
from preview import setup_world, light
from PIL import Image

kit.reset()
rt = kit.root('t')
skin = kit.mat('HQ_Skin', H.SKIN, 0, .5)
lip = kit.mat('HQ_Lip', H.LIP, 0, .45)
hair = kit.mat('HQ_Hair', 0x1c1612, 0, .45)
hd = H.sdf_obj('head', H.head_field(), .00165, rt, [skin, lip], target=40000, bbox=(H.V(-.1, -.13, 1.4), H.V(.1, .125, 1.78)), coarse=.008)
H.assign(hd, lambda c: 1 if H.is_lip(c) else 0)
hr = H.sdf_obj('hair', H.hair_field(), .0018, rt, [hair], target=20000, bbox=(H.V(-.11, -.13, 1.55), H.V(.11, .14, 1.81)), coarse=.008)
br = H.sdf_obj('brows', H.brow_field(), .0009, rt, [hair], target=3000, bbox=(H.V(-.07, -.11, 1.65), H.V(.07, -.07, 1.68)), coarse=.004, smooth_it=1)
H._eye_tex(os.path.join(kit.TEX, 'hq_eye_brown.jpg'))
em = kit.mat('HQ_Eye', 0xffffff, 0, .08, tex='hq_eye_brown.jpg', coat=1.0)
for s in (1, -1):
    H.eye_and_lid(rt, s, em, skin, kit.mat('HQ_Lash', 0x120e0c, 0, .6), None)
setup_world(.45)
light('key', (-1.2, -2.0, 2.6), 300, 1.2, (1, .95, .88)); light('fill', (2.0, -1.5, 1.8), 90, 2.0, (.85, .9, 1)); light('rim', (.6, 2.2, 2.4), 200, 1.0)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.scene.collection.objects.link(cam)
sc = bpy.context.scene; sc.camera = cam
sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.render.image_settings.file_format = 'JPEG'; sc.render.resolution_x = 480; sc.render.resolution_y = 560
out = sys.argv[1]; tiles = []
for i, (az, el) in enumerate(((0, 2), (-35, 5), (-90, 0), (-150, 10))):
    a = math.radians(az); e = math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    tgt = Vector((0, 0, 1.64)); cam.location = tgt + d * .72; cam.data.lens = 60
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    p = f'/tmp/_ht{i}.jpg'; sc.render.filepath = p; bpy.ops.render.render(write_still=True); tiles.append(p)
ims = [Image.open(p) for p in tiles]
im = Image.new('RGB', (480 * 4, 560))
for i, t in enumerate(ims): im.paste(t, (480 * i, 0))
im.save(out, quality=88)
