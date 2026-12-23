"""quick look at the v2 head: python3 hq_headtest2.py OUT.jpg"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector
import kit
import a_human_hq as H
import human_parts2 as P2
import sdfmesh as S
from PIL import Image

def build(rt, arm=None):
    skin = P2.use_vcol(kit.mat('HQ2_Skin', 0xffffff, 0, .45))
    b = skin.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value = .08; b.inputs['Subsurface Radius'].default_value = (1.0, .4, .25)
    hd = H.sdf_obj('head', P2.head_field(), .0012, rt, [skin], target=70000, bbox=(H.V(-.1, -.13, 1.4), H.V(.1, .125, 1.775)), coarse=.006)
    Pv = np.array([v.co for v in hd.data.vertices]); P2.set_vcol(hd, P2.skin_colors_head(Pv))
    capm = kit.mat('HQ2_HairCap', 0xffffff, 0, .6, tex='hq_hair_streak.jpg')
    cap = H.sdf_obj('hair_cap', P2.hair_cap_field(), .0018, rt, [capm], target=12000, bbox=(H.V(-.1, -.12, 1.55), H.V(.1, .13, 1.78)), coarse=.008)
    kit.uv_box(cap, .03)
    cardm = P2.M_card('HQ2_HairCard', P2.hair_card_tex(), 0xb0b0b0, .58)
    hc = P2.hair_cards(rt, cardm, cap)
    browm = P2.M_card('HQ2_Brow', P2.brow_tex(), 0xffffff, .6)
    br = P2.brow_cards(rt, browm, hd)
    em = kit.mat('HQ_Eye', 0xffffff, 0, .06, tex='hq_eye_brown.jpg', coat=1.0)
    lashm = P2.M_card('HQ2_Lash', P2.lash_tex(), 0xffffff, .6)
    out = [hd, cap, hc, br]
    for s in (1, -1):
        e, ld, lash = H.eye_and_lid(rt, s, em, kit.mat('HQ2_SkinLid', 0xd2a082, 0, .45), kit.mat('HQ_Lash', 0x120e0c, 0, .6), arm)
        ls = P2.lash_strip(rt, lashm, s, H.EYE_R + .0009, math.radians(74), Vector(tuple(H.M_(H.EYE, s))))
        out += [e, ld, lash, ls]
    return out

if __name__ == '__main__':
    H._eye_tex(os.path.join(kit.TEX, 'hq_eye_brown.jpg'))
    kit.reset(); rt = kit.root('t')
    obs = build(rt)
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; sky = w.node_tree.nodes.new('ShaderNodeTexSky')
    w.node_tree.links.new(sky.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = .15
    from preview import light
    light('key', (-1.0, -1.6, 2.2), 110, .9, (1, .94, .86)); light('fill', (1.6, -1.2, 1.7), 30, 1.6, (.85, .9, 1)); light('rim', (.5, 1.8, 2.1), 110, .8)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.scene.collection.objects.link(cam)
    sc = bpy.context.scene; sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 28; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'AgX'; sc.render.image_settings.file_format = 'JPEG'; sc.render.resolution_x = 520; sc.render.resolution_y = 620
    tiles = []
    for i, (az, el) in enumerate(((0, 2), (-35, 6), (-90, 0), (-150, 12))):
        a = math.radians(az); e = math.radians(el)
        d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        tgt = Vector((0, 0, 1.635)); cam.location = tgt + d * .62; cam.data.lens = 60
        cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
        p = f'/tmp/_h2{i}.jpg'; sc.render.filepath = p; bpy.ops.render.render(write_still=True); tiles.append(p)
    ims = [Image.open(p) for p in tiles]; im = Image.new('RGB', (520 * 4, 620))
    for i, t in enumerate(ims): im.paste(t, (520 * i, 0))
    im.save(sys.argv[1], quality=88)
