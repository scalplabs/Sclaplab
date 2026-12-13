"""Batch 16: school, stage and filming props.  run: python3 a_school.py [name ...]
Swappable: 'Whiteboard' and 'ProjScreen' (0..1 UV) take a canvas texture.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furn import *
from mathutils import noise as nz

TEAL, MAG = 0x15aba4, 0xdb078f
def M_alu(): return mat('Aluminium', 0xc4c8cc, 1, .3)
def M_blk(): return mat('MatteBlack', 0x1b1c1f, .2, .5)

def whiteboard_stand(rt):
    A = M_alu()
    fr = MB()
    W, H = 1.8, 1.2
    for s in (-1, 1): fr.box((.035, .035, 1.95), (s * (W / 2 + .05), 0, .975), 0)
    for s in (-1, 1): fr.box((.035, .55, .035), (s * (W / 2 + .05), 0, .09), 0)
    fr.box((W + .1, .035, .035), (0, 0, .62), 0)
    fr.done('stand', [A], rt, uv=0, bev=.005)
    for s in (-1, 1):
        for y in (-.25, .25): sphere(f'caster{s}{y}', .03, (s * (W / 2 + .05), y, .03), M_blk(), rt, 12, 8)
    box('frame', (W + .04, .04, H + .04), (0, 0, 1.3), A, rt, bev=.008)
    s_ = screen_plane('board', W, H, (0, -.021, 1.3), mat('Whiteboard', 0xf8f9fa, 0, .15, coat=.6), rt) if False else None
    q = mesh_obj('board', [(-W / 2, -.021, .7), (W / 2, -.021, .7), (W / 2, -.021, 1.9), (-W / 2, -.021, 1.9)], [(0, 1, 2, 3)], mat('Whiteboard', 0xf8f9fa, 0, .15, coat=.6), rt)
    uv_plane(q, 'y')
    box('tray', (W * .7, .08, .02), (0, -.05, .7), A, rt, bev=.004)
    for k, c in enumerate((0x1b1c1f, 0x2563eb, 0xdc2626)):
        cyl(f'marker{k}', .009, .13, (-.3 + k * .05, -.06, .72), mat(f'Marker{k}', c, 0, .4), rt, 12, rot=(0, math.pi / 2, 0))
    box('eraser', (.14, .05, .035), (.3, -.06, .728), mat('Eraser', 0x2a2b2e, 0, .7), rt, bev=.006)

def podium(rt):
    W = mat('PodiumWood', 0xffffff, 0, .5, tex='wood_walnut_col.jpg', ntex='wood_walnut_nrm.jpg', nstr=.5)
    p = MB()
    p.box((.7, .5, 1.0), (0, 0, .5), 0)
    p.box((.8, .6, .05), (0, 0, .025), 0)
    p.box((.78, .55, .04), (0, .04, 1.08), 0, rx=-.25)
    p.box((.66, .02, .7), (0, -.255, .55), 1)
    p.done('body', [W, mat('PodiumPanel', TEAL, 0, .4)], rt, uv=1.0, bev=.008)
    neck = tube('mic_neck', bezier_pts([Vector((0, .1, 1.1)), Vector((0, .05, 1.3)), Vector((0, -.05, 1.35)), Vector((0, -.12, 1.32))], 20), .006, M_blk(), rt, 8)
    lathe('mic_head', [(0, 0), (.012, .005), (.014, .04), (0, .045)], (0, -.12, 1.32), mat('MicGrille', 0x3a3b3e, .8, .4), rt, 16).rotation_euler = (math.pi / 2 + .3, 0, 0)
    sphere('mic_led', .004, (0, .1, 1.12), mat('MicLED', 0xff2a1a, 0, .3, emit=0xff2a1a, emit_s=5), rt, 8, 6)

def mic_stand(rt):
    B = M_blk()
    cyl('base', .15, .02, (0, 0, 0), mat('StandIron', 0x222326, .7, .4), rt, 40, bev=.004)
    cyl('pole_low', .013, .9, (0, 0, .02), B, rt, 16)
    cyl('pole_hi', .009, .55, (0, 0, .9), M_alu(), rt, 16)
    cyl('clutch', .02, .05, (0, 0, .88), B, rt, 16)
    piv = bpy.data.objects.new('clip_tilt', None); link(piv, rt); piv.location = (0, 0, 1.46); piv.rotation_euler = (.35, 0, 0)
    cyl('clip', .016, .05, (0, 0, 0), B, piv, 16)
    lathe('mic_body', [(0, 0), (.012, .01), (.016, .12), (.02, .14), (0, .14)], (0, 0, .03), B, piv, 24)
    lathe('mic_grille', [(.02, 0), (.026, .02), (.026, .045), (.015, .065), (0, .07)], (0, 0, .17), mat('MicGrille', 0x8a8c90, 1, .35), piv, 32)
    tube('cable', bezier_pts([Vector((0, .02, 1.45)), Vector((0, .2, 1.0)), Vector((0, .1, .3)), Vector((0, .4, 0.01))], 24), .004, B, rt, 8)

def projector_screen(rt):
    A = M_alu()
    for s in (-1, 1):
        for k in range(3):
            a = k * 2 * math.pi / 3
            tube(f'leg{s}{k}', [Vector((s * 1.05, 0, .5)), Vector((s * 1.05 + math.cos(a) * .35, math.sin(a) * .35, 0))], .01, A, rt, 8)
        cyl(f'mast{s}', .015, 2.2, (s * 1.05, 0, .45), A, rt, 12)
    cyl('roller', .045, 2.2, (-1.1, 0, 2.45), mat('RollerCase', 0x2a2b2e, .3, .4), rt, 24, rot=(0, math.pi / 2, 0))
    q = mesh_obj('screen', [(-1.0, -.01, .95), (1.0, -.01, .95), (1.0, -.01, 2.4), (-1.0, -.01, 2.4)], [(0, 1, 2, 3)], mat('ProjScreen', 0xf4f5f6, 0, .6, emit=0xffffff, emit_s=0), rt)
    uv_plane(q, 'y')
    box('screen_border', (2.04, .012, .06), (0, -.008, 2.39), M_blk(), rt); box('screen_bar', (2.04, .02, .03), (0, -.008, .95), M_blk(), rt)

def projector(rt):
    B = mat('ProjBody', 0xe9eaec, .1, .35)
    box('body', (.3, .24, .1), (0, 0, .05), B, rt, bev=.02)
    box('top_vent', (.12, .1, .002), (.07, .04, .1), M_blk(), rt)
    cyl('lens_barrel', .045, .04, (-.07, -.12, .05), M_blk(), rt, 32, rot=(math.pi / 2, 0, 0))
    cyl('lens', .035, .005, (-.07, -.16, .05), mat('ProjLens', 0x101820, .3, .05, coat=1), rt, 32, rot=(math.pi / 2, 0, 0))
    for x in (-.11, .11):
        for y in (-.09, .09): cyl(f'foot{x}{y}', .012, .01, (x, y, -.01), M_blk(), rt, 12)
    sphere('power_led', .004, (.12, -.121, .08), mat('ProjLED', 0x2fd36a, 0, .3, emit=0x2fd36a, emit_s=4), rt, 8, 6)
    m = mat('ProjBeam', 0xfff6e0, 0, 1, emit=0xfff6e0, emit_s=1.2, tex='beam_grad.png', tex_alpha=True, double=True)
    for k in range(3):
        a = k * math.pi / 3
        c, s = math.cos(a), math.sin(a)
        q = mesh_obj(f'beam{k}', [(-.07 + c * .02, -.165, .05 + s * .02), (-.07 - c * .02, -.165, .05 - s * .02), (-.07 - c * .5, -2.5, .25 - s * .35), (-.07 + c * .5, -2.5, .25 + s * .35)], [(0, 1, 2, 3)], m, rt)
        uvl = q.data.uv_layers.new()
        for li, uvv in zip(range(4), ((0, 1), (1, 1), (1, 0), (0, 0))): uvl.data[li].uv = uvv

def trophy(rt):
    Gd = mat('TrophyGold', 0xe8b84a, 1, .18)
    box('base', (.16, .16, .06), (0, 0, .03), mat('TrophyBase', 0x1c1c1e, .2, .3), rt, bev=.006)
    box('plate', (.1, .002, .03), (0, -.081, .03), Gd, rt)
    lathe('cup', [(0, .06), (.04, .06), (.045, .075), (.012, .09), (.01, .15), (.03, .17), (.03, .18), (.045, .2), (.075, .26), (.085, .33), (.08, .335), (0, .3)], (0, 0, 0), Gd, rt, 48)
    for s in (-1, 1): tube(f'handle{s}', bezier_pts([Vector((s * .07, 0, .31)), Vector((s * .14, 0, .31)), Vector((s * .13, 0, .22)), Vector((s * .05, 0, .21))], 20), .008, Gd, rt, 10)
    pts = [((.03 if k % 2 == 0 else .013) * math.sin(k * math.pi / 5), (.03 if k % 2 == 0 else .013) * math.cos(k * math.pi / 5)) for k in range(10)]
    st = extrude_shape('star', pts, .008, Gd, rt, 'y', .002); st.location = (0, -.055, .24)

def medal(rt):
    Gd = mat('MedalGold', 0xe8b84a, 1, .2)
    cyl('disc', .035, .005, (0, .0025, .05), Gd, rt, 48, rot=(math.pi / 2, 0, 0), bev=.001)
    text('one', '1', .035, (0, -.003, .038), mat('MedalDark', 0xb8862a, 1, .3), rt, depth=.001)
    tm = mat('MedalRibbon', 0x2563eb, 0, .6, double=True)
    for s in (-1, 1): mesh_obj(f'ribbon{s}', [(s * .005, 0, .08), (s * .03, 0, .08), (s * .06, .03, .24), (s * .035, .03, .24)], [(0, 1, 2, 3)], tm, rt)
    torus('loop', .008, .002, (0, 0, .087), Gd, rt, 16, 6, rot=(math.pi / 2, 0, 0))

def gift_box(rt):
    R = mat('GiftPaper', MAG, 0, .35, coat=.5); Rb = mat('GiftRibbon', 0xf6c445, .3, .3)
    box('box', (.3, .3, .24), (0, 0, .12), R, rt, bev=.004)
    for a in (0, math.pi / 2): box(f'band{a}', (.31, .04, .242), (0, 0, .121), Rb, rt, rot=(0, 0, a))
    lid = bpy.data.objects.new('lid', None); link(lid, rt); lid.location = (0, .16, .24)
    box('lid_mesh', (.32, .32, .06), (0, -.16, .03), R, lid, bev=.004)
    for a in (0, math.pi / 2):
        b = box(f'lid_band{a}', (.33, .045, .062), (0, -.16, .03), Rb, lid); b.rotation_euler = (0, 0, a)
    for s in (-1, 1):
        t = torus(f'bow{s}', .05, .012, (s * .045, -.16, .1), Rb, lid, 32, 8, rot=(math.pi / 2, s * .5, 0)); t.scale = (1, 1, .6)
    sphere('knot', .02, (0, -.16, .075), Rb, lid, 16, 8)
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.25, (-.15, 0, 0)), (.7, (-1.9, 0, 0)), (1.2, (-1.75, 0, 0)), (1.5, (-1.8, 0, 0))])
    sp = bpy.data.objects.new('sparkles', None); link(sp, rt); sp.location = (0, 0, .22)
    rnd = random.Random(4)
    for k in range(12):
        s = sphere(f'spark{k}', .008, (0, 0, 0), mat('GiftSpark', 0xfff0a0, 0, .3, emit=0xfff0a0, emit_s=8), sp, 8, 6)
        a = rnd.uniform(0, 6.28)
        clip(s, 'open', 'location', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.5, (math.cos(a) * .25, math.sin(a) * .25, rnd.uniform(.25, .45)))])
        clip(s, 'open', 'scale', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (.6, (1, 1, 1)), (1.4, (1, 1, 1)), (1.5, (0, 0, 0))])

def school_desk(rt):
    W = mat('DeskTop', 0xffffff, 0, .5, tex='wood_pine_col.jpg', ntex='wood_pine_nrm.jpg', nstr=.4)
    S = mat('DeskSteel', 0x5a7a8c, .6, .4)
    box('top', (.65, .45, .025), (0, 0, .72), W, rt, bev=.004)
    box('shelf', (.6, .35, .015), (0, .03, .6), S, rt, bev=.003)
    fr = MB()
    for x in (-.29, .29):
        for y in (-.19, .19): fr.box((.025, .025, .71), (x, y, .355), 0)
        fr.box((.025, .4, .025), (x, 0, .1), 0)
    fr.done('frame', [S], rt, uv=0, bev=.003)
    ch = MB(); chair(ch, 0, -.5, 0, 0, 1, h=.44, w=.4, back=.38)
    ch.done('chair', [W, S], rt, uv=.6)
    box('pencil_groove', (.2, .015, .004), (0, -.19, .733), mat('Groove', 0x9a7a52, 0, .6), rt)

def backpack(rt):
    C = mat('BackpackNylon', 0x2e5a87, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=.6)
    b = box('body', (.3, .16, .42), (0, 0, .21), C, rt, bev=.06, seg=4)
    box('front_pocket', (.24, .06, .2), (0, -.09, .13), mat('BackpackPocket', 0x264a70, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=.6), rt, bev=.04, seg=3)
    Z = mat('Zipper', 0x1b1c1f, .5, .4)
    tube('zip', [Vector((-.13, -.082, .38)), Vector((0, -.085, .425)), Vector((.13, -.082, .38))], .004, Z, rt, 6)
    box('zip_pull', (.012, .005, .03), (.1, -.09, .39), mat('ZipPull', 0xc8ccd0, 1, .3), rt)
    torus('handle', .04, .008, (0, .03, .43), Z, rt, 16, 6, rot=(math.pi / 2, 0, 0))
    for s in (-1, 1): tube(f'strap{s}', bezier_pts([Vector((s * .08, .08, .4)), Vector((s * .1, .16, .3)), Vector((s * .11, .16, .12)), Vector((s * .1, .08, .03))], 16), .012, Z, rt, 8)
    lathe('keychain', [(0, 0), (.012, .002), (.012, .012), (0, .014)], (.12, -.12, .1), mat('Keychain', TEAL, 0, .3), rt, 16)

def pencil(rt):
    Y = mat('PencilYellow', 0xf2b524, 0, .4)
    p = cyl('body', .0035, .15, (0, 0, 0), Y, rt, 6, smooth=False)
    lathe('tip_wood', [(0, .17), (.0035, .15), (0, .15)], (0, 0, 0), mat('PencilWood', 0xe3c08f, 0, .7), rt, 6, smooth=False)
    lathe('lead', [(0, .17), (.001, .1665), (0, .1665)], (0, 0, 0), mat('Graphite', 0x2a2b2e, .4, .4), rt, 8)
    cyl('ferrule', .0037, .012, (0, 0, -.012), mat('Ferrule', 0xc8ccd0, 1, .3), rt, 16)
    cyl('eraser', .0034, .01, (0, 0, -.022), mat('PencilEraser', 0xf08a9a, 0, .7), rt, 16)
    rt.rotation_euler = (math.pi / 2, 0, .3)

def clapperboard(rt):
    B = M_blk(); W = mat('ClapWhite', 0xf4f4f2, 0, .4)
    box('slate', (.28, .015, .22), (0, 0, .11), B, rt, bev=.003)
    for k, z in enumerate((.16, .11, .06)): box(f'line{k}', (.26, .002, .003), (0, -.0085, z), W, rt)
    text('label', 'KURO', .035, (-.06, -.009, .17), W, rt, depth=.0005)
    stripes = lambda o: None
    box('bottom_stick', (.28, .015, .03), (0, 0, .235), W, rt)
    for k in range(6):
        x = -.135 + k * .05
        o = extrude_shape(f'stripe_b{k}', [(x, -.015), (x + .022, -.015), (x + .037, .015), (x + .015, .015)], .016, B, rt); o.location.z = .235
    piv = bpy.data.objects.new('clapper', None); link(piv, rt); piv.location = (-.14, 0, .25)
    box('stick', (.28, .015, .03), (.14, 0, .015), W, piv)
    for k in range(6):
        x = .005 + k * .05
        o = extrude_shape(f'stripe_t{k}', [(x + .015, -.015), (x + .037, -.015), (x + .022, .015), (x, .015)], .016, B, piv); o.location.z = .015
    clip(piv, 'clap', 'rotation_euler', [(0, (0, .45, 0)), (.5, (0, .45, 0)), (.6, (0, 0, 0)), (1.0, (0, 0, 0))])
    rest(0)

def megaphone(rt):
    W = mat('MegaphoneWhite', 0xf2f2f0, 0, .35); R = mat('MegaphoneRed', 0xd93a2e, 0, .35)
    lathe('horn', [(.045, 0), (.05, .02), (.09, .16), (.13, .26), (.135, .27), (.125, .27), (.085, .16), (.04, .02)], (0, 0, 0), W, rt, 48).rotation_euler = (-math.pi / 2, 0, 0)
    lathe('rear', [(0, 0), (.05, 0), (.06, .05), (.045, .1), (0, .1)], (0, .1, 0), R, rt, 32).rotation_euler = (-math.pi / 2, 0, 0)
    box('grip', (.03, .04, .13), (0, .07, -.09), R, rt, bev=.01)
    box('trigger', (.012, .02, .04), (0, .04, -.04), mat('Trigger', 0x1b1c1f, 0, .5), rt, bev=.004)

def camera_tripod(rt):
    B = M_blk(); A = M_alu()
    for k in range(3):
        a = k * 2 * math.pi / 3 + math.pi / 2
        tube(f'leg{k}', [Vector((0, 0, 1.2)), Vector((math.cos(a) * .55, math.sin(a) * .55, 0))], .014, A, rt, 8)
        tube(f'leg_lock{k}', [Vector((math.cos(a) * .28, math.sin(a) * .28, .6)), Vector((math.cos(a) * .3, math.sin(a) * .3, .55))], .02, B, rt, 8)
    cyl('column', .02, .2, (0, 0, 1.15), A, rt, 16)
    cyl('head', .04, .06, (0, 0, 1.35), B, rt, 24)
    tube('pan_handle', [Vector((0, .03, 1.4)), Vector((0, .35, 1.3))], .01, B, rt, 8)
    cam = bpy.data.objects.new('camera', None); link(cam, rt); cam.location = (0, 0, 1.42)
    box('cam_body', (.14, .09, .1), (0, 0, .05), B, cam, bev=.01)
    box('grip', (.035, .09, .09), (.08, 0, .045), mat('CamGrip', 0x2a2b2e, 0, .8), cam, bev=.012)
    box('viewfinder', (.05, .04, .03), (-.02, .03, .115), B, cam, bev=.006)
    cyl('lens', .035, .12, (0, -.045, .05), B, cam, 32, rot=(math.pi / 2, 0, 0))
    cyl('lens_ring', .037, .02, (0, -.12, .05), mat('LensRingRed', 0xd93a2e, 0, .4), cam, 32, rot=(math.pi / 2, 0, 0))
    cyl('lens_glass', .028, .003, (0, -.166, .05), mat('CamLensGlass', 0x101820, .3, .03, coat=1), cam, 32, rot=(math.pi / 2, 0, 0))
    sphere('rec', .005, (.05, -.046, .09), mat('RecRed', 0xff2a1a, 0, .3, emit=0xff2a1a, emit_s=6), cam, 8, 6)
    clip(cam, 'pan', 'rotation_euler', [(0, (0, 0, -.4)), (3, (0, 0, .4)), (6, (0, 0, -.4))])

def blueprint_roll(rt):
    m = mat('Blueprint', 0x1f4e8c, 0, .8, double=True)
    cyl('roll', .04, .6, (-.3, 0, .04), m, rt, 32, rot=(0, math.pi / 2, 0))
    rt_ = rt
    for x in (-.3, .3): cyl(f'roll_end{x}', .041, .002, (x, 0, .04), mat('BlueprintEdge', 0xc8d8ec, 0, .8), rt, 32, rot=(0, math.pi / 2, 0))
    q = mesh_obj('sheet', [(-.3, -.04, .001), (.3, -.04, .001), (.3, -.5, .001), (-.3, -.5, .001)], [(0, 1, 2, 3)], m, rt)
    L = MB()
    for k in range(6): L.box((.5, .003, .0004), (0, -.1 - k * .06, .0015), 0)
    for k in range(4): L.box((.003, .35, .0004), (-.2 + k * .13, -.27, .0015), 0)
    L.box((.15, .12, .0004), (.12, -.38, .0017), 0)
    L.done('lines', [mat('BlueprintLine', 0xdfeaf8, 0, .8)], rt, uv=0)

ASSETS = {'ka_whiteboard_stand': whiteboard_stand, 'ka_podium': podium, 'ka_mic_stand': mic_stand, 'ka_projector_screen': projector_screen,
          'ka_projector': projector, 'ka_trophy': trophy, 'ka_medal': medal, 'ka_gift_box': gift_box, 'ka_school_desk': school_desk,
          'ka_backpack': backpack, 'ka_pencil': pencil, 'ka_clapperboard': clapperboard, 'ka_megaphone': megaphone,
          'ka_camera_tripod': camera_tripod, 'ka_blueprint': blueprint_roll}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
