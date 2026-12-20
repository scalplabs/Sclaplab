"""Render a drone flight through a saved Yeouido scene (a .blend made with lm_render.py SAVE_BLEND=...).

    python3 promo.py scene.blend SEG outdir [first_frame last_frame]

SEG names a flight in SEGMENTS below: keys are (seconds, camera xyz, look-at xyz, lens). The camera eases along a
smooth curve through the keys while a look-at target moves along its own curve, so the drone banks and turns like a
real one. Frames are rendered every STEP scene frames (24 fps timeline) with persistent data, so the set is loaded and
its BVH built once; the frames are joined and smoothed to 24 fps with ffmpeg afterwards."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector

SEGMENTS = {
    # golden hour: low over the Han toward the 63 Building, a rise beside it, a wide swing to reveal the towers
    'dusk': [(0, (2650, 1150, 28), (1640, 10, 110), 26), (5, (2120, 520, 46), (1640, 10, 140), 26),
             (9, (1900, 330, 160), (1640, 10, 200), 28), (11.5, (1620, 440, 225), (1000, 0, 180), 26),
             (14, (1180, -380, 260), (420, 60, 160), 24)],
    # night: sweep past IFC and Parc1, drop onto Yeoui-daero above the light trails, rise over the park to the skyline
    'night': [(0, (1010, -530, 170), (450, 0, 140), 24), (6, (580, -400, 118), (330, 120, 150), 24),
              (10.5, (60, -610, 70), (-150, -100, 20), 22), (15.5, (-150, -440, 14), (-150, 200, 4), 22),
              (20, (-120, -70, 190), (450, 150, 150), 24)],
}
FPS = 24

def rig(keys):
    sc = bpy.context.scene
    cam = bpy.data.objects.new('CAM_drone', bpy.data.cameras.new('CAM_drone')); sc.collection.objects.link(cam)
    tgt = bpy.data.objects.new('drone_target', None); sc.collection.objects.link(tgt)
    cam.data.clip_start = .1; cam.data.clip_end = 60000; cam.data.sensor_width = 36
    c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    for t, p, q, lens in keys:
        f = 1 + t * FPS
        cam.location = p; cam.keyframe_insert('location', frame=f)
        tgt.location = q; tgt.keyframe_insert('location', frame=f)
        cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)
    for ob in (cam, tgt, cam.data):
        ad = ob.animation_data
        if not ad or not ad.action: continue
        fcs = ad.action.fcurves if hasattr(ad.action, 'fcurves') else [fc for l in ad.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
        for fc in fcs:
            for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
    sc.camera = cam
    return 1, int(1 + keys[-1][0] * FPS)

def main():
    blend, seg, out = sys.argv[1], sys.argv[2], sys.argv[3]
    bpy.ops.wm.open_mainfile(filepath=blend)
    sc = bpy.context.scene
    for o in [o for o in bpy.data.objects if o.name.startswith('air')]: bpy.data.objects.remove(o, do_unlink=True)   # no haze volume: it doubles the render time
    if os.environ.get('EXPO'): sc.view_settings.exposure = float(os.environ['EXPO'])
    if os.environ.get('FASTEMIT'):   # glowing windows, signs and trails stay visible but stop being sampled as lights (far faster)
        for m in bpy.data.materials:
            if hasattr(m, 'cycles') and hasattr(m.cycles, 'emission_sampling'): m.cycles.emission_sampling = 'NONE'
    if os.environ.get('NOLAMPS'):   # drop the light-casting street lamps far from the drone path (lamp heads still glow)
        for o in [o for o in bpy.data.objects if o.name.startswith('nfx_lamp')]: bpy.data.objects.remove(o, do_unlink=True)
    f0, f1 = rig(SEGMENTS[seg])
    if len(sys.argv) > 5: f0, f1 = int(sys.argv[4]), int(sys.argv[5])
    step = int(os.environ.get('STEP', 2))
    sc.frame_start, sc.frame_end, sc.frame_step = f0, f1, step
    sc.render.fps = FPS
    sc.render.resolution_x = int(os.environ.get('RES', 1280)); sc.render.resolution_y = sc.render.resolution_x * 9 // 16
    sc.render.resolution_percentage = 100
    sc.cycles.samples = int(os.environ.get('SAMPLES', 12)); sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .05
    sc.render.use_persistent_data = True
    sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 4
    import photoreal
    try: photoreal.compositor(sc, bloom=float(os.environ.get('BLOOM', .35)), dispersion=0.0, vignette=.28)
    except Exception as ex: print('COMP', ex)
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
    sc.render.filepath = os.path.join(out, seg + '_')
    os.makedirs(out, exist_ok=True)
    print('RENDER', seg, f0, f1, step, flush=True)
    bpy.ops.render.render(animation=True)
    print('PROMODONE', seg)

main()
