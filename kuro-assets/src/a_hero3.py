"""Batch 27: more close-up hero props (high detail, made to fill the frame).  run: python3 a_hero3.py [name ...]
Clips: record_player 'play' (platter spins, tone arm swings in), mech_keyboard 'type', earbuds_case 'open',
game_controller 'press', dslr_camera 'shoot' (shutter blink), podcast_mic 'talk' (sway), wallet 'open'."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furn import *
from a_hero import rounded_rect, slab

TEAL, MAG = 0x15aba4, 0xdb078f
def M_black_plastic(): return mat('BlackPlastic', 0x16171a, 0, .38)
def M_matte_black(): return mat('MatteBlack', 0x101113, 0, .65)
def M_rubber(): return mat('Rubber', 0x1a1b1d, 0, .85)
def M_alu(c=0xc9ccd0): return mat('Alu' + hex(c), c, 1, .28, rtex='brushed_rgh.jpg')
def M_chrome(): return mat('Chrome', 0xdfe3e6, 1, .08)
def M_white_gloss(): return mat('WhiteGloss', 0xf6f6f4, 0, .18, coat=1)

def knurl_ring(name, r, h, z, m, parent, n=48, loc=(0, 0, 0), rot=(0, 0, 0)):
    """a ring of tiny ribs (knurled grip)"""
    g = bpy.data.objects.new(name, None); link(g, parent); g.location = loc; g.rotation_euler = rot
    mb = MB()
    for k in range(n):
        a = 2 * math.pi * k / n
        mb.box((.0025, .004, h), (math.cos(a) * r, math.sin(a) * r, z + h / 2), 0, rz=a)
    mb.done(name + '_ribs', [m], g, uv=0)
    cyl(name + '_core', r - .001, h, (0, 0, z), m, g, n)
    return g

# ------------------------------------------------------------ podcast mic on a boom arm
def podcast_mic(rt):
    B = M_matte_black(); C = M_chrome()
    cyl('desk_clamp', .03, .06, (0, .25, 0), B, rt, 24)
    box('clamp_jaw', (.06, .08, .012), (0, .25, .0), B, rt, bev=.003)
    arm_pts = [Vector((0, .25, .06)), Vector((0, .2, .35)), Vector((0, -.05, .5)), Vector((0, -.18, .44))]
    for k in range(3):
        tube(f'boom{k}', [arm_pts[k], arm_pts[k + 1]], .011, B, rt, 16)
        sphere(f'joint{k}', .018, tuple(arm_pts[k + 1]), C, rt, 16, 10)
    for k in range(2):   # springs
        a, b = arm_pts[k], arm_pts[k + 1]
        pts = []
        for i in range(60):
            u = i / 59; p = a.lerp(b, .2 + u * .6)
            pts.append(p + Vector((.018 + math.cos(u * 60) * .005, math.sin(u * 60) * .005, 0)))
        tube(f'spring{k}', pts, .0018, C, rt, 6)
    mic = bpy.data.objects.new('mic', None); link(mic, rt); mic.location = (0, -.18, .3); mic.rotation_euler = (.15, 0, 0)
    # shock mount rings + elastic
    for z in (.03, .13):
        torus(f'mount_ring{z}', .05, .005, (0, 0, z), B, mic, 40, 8)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        tube(f'elastic{k}', [Vector((math.cos(a) * .05, math.sin(a) * .05, .03)), Vector((math.cos(a) * .028, math.sin(a) * .028, .08)), Vector((math.cos(a) * .05, math.sin(a) * .05, .13))], .0015, mat('Elastic', 0xd04a1a, 0, .6), mic, 6)
    lathe('mic_body', [(0, -.02), (.03, -.02), (.032, .0), (.032, .14), (.034, .145), (0, .145)], (0, 0, 0), B, mic, 48)
    # grille head: cage of rings + mesh sphere
    lathe('grille', [(0, .145), (.034, .145), (.037, .17), (.036, .21), (.025, .235), (0, .24)], (0, 0, 0), mat('Grille', 0x2a2b2e, 1, .55, ntex='fabric_gray_nrm.jpg', nstr=1.2), mic, 48)
    for z in (.16, .19, .22): torus(f'grille_ring{z}', .036 if z < .2 else .031, .0016, (0, 0, z), C, mic, 48, 6)
    cyl('logo_band', .0325, .012, (0, 0, .11), C, mic, 48)
    box('status_led', (.006, .004, .006), (0, -.032, .09), mat('Led', 0x2ee67a, 0, .3, emit=0x2ee67a, emit_s=6), mic)
    # pop filter on its own gooseneck
    tube('gooseneck', [Vector((0, .2, .35)), Vector((0, .05, .42)), Vector((0, -.12, .5)), Vector((0, -.26, .52))], .004, C, rt, 8)
    pf = bpy.data.objects.new('pop_filter', None); link(pf, rt); pf.location = (0, -.28, .5); pf.rotation_euler = (math.pi / 2 + .15, 0, 0)
    torus('pop_ring', .06, .004, (0, 0, 0), B, pf, 48, 8)
    cyl('pop_mesh', .06, .002, (0, 0, -.001), mat('PopMesh', 0x111111, 0, .8, alpha=.55, double=True), pf, 48)
    clip(mic, 'talk', 'rotation_euler', [(0, (.15, 0, 0)), (1, (.18, .02, 0)), (2, (.15, 0, 0))])

# ------------------------------------------------------------ DSLR camera
def dslr_camera(rt):
    B = M_black_plastic(); R = mat('Leatherette', 0x1b1c1e, 0, .7, ntex='leather_black_nrm.jpg', nstr=1.0); C = M_chrome()
    g = bpy.data.objects.new('camera', None); link(g, rt)
    box('body', (.14, .075, .095), (0, 0, .0475), R, g, bev=.008, seg=3)
    box('grip', (.035, .09, .1), (.058, -.008, .05), R, g, bev=.014, seg=3)
    box('top_deck', (.13, .07, .004), (0, 0, .096), B, g, bev=.002)
    # prism hump + hot shoe
    extrude_shape('prism', [(-.03, .095), (.03, .095), (.022, .128), (-.022, .128)], .07, B, g, bev=.004)
    box('hot_shoe', (.024, .022, .004), (0, .0, .13), C, g)
    # top dials
    knurl_ring('mode_dial', .014, .01, .095, B, g, 40, (-.045, 0, 0))
    knurl_ring('cmd_dial', .011, .006, .095, B, g, 36, (.05, .0, 0))
    cyl('shutter_btn', .007, .006, (.06, -.015, .1), C, g, 24)
    box('top_lcd', (.025, .02, .002), (.035, .005, .095), mat('TopLcd', 0x1a2a22, 0, .2, emit=0x9fd8b0, emit_s=.2), g)
    # lens: mount, zoom ring, focus ring, front element
    L = bpy.data.objects.new('lens', None); link(L, g); L.location = (0, -.04, .045); L.rotation_euler = (math.pi / 2, 0, 0)
    cyl('lens_mount', .03, .006, (0, 0, 0), C, L, 48)
    lathe('lens_barrel', [(0, .006), (.031, .006), (.033, .03), (.034, .075), (.036, .08), (.036, .095), (0, .095)], (0, 0, 0), B, L, 64)
    knurl_ring('zoom_ring', .0345, .025, .035, M_rubber(), L, 72)
    knurl_ring('focus_ring', .0365, .01, .082, M_rubber(), L, 72)
    torus('red_ring', .0345, .0008, (0, 0, .03), mat('RedRing', 0xd0201a, 0, .4), L, 64, 6)
    cyl('front_glass', .028, .003, (0, 0, .093), mat('LensCoating', 0x203048, .4, .02, coat=1), L, 64)
    cyl('inner_glass', .02, .002, (0, 0, .085), mat('LensInner', 0x402060, .6, .02), L, 48)
    text('lens_text', '24-70  1:2.8', .006, (0, .0372, .091), mat('LensPrint', 0xdddddd, 0, .5), L, .0003, rot=(0, 0, 0))
    # back screen + viewfinder + strap lugs
    box('screen_bezel', (.082, .004, .056), (-.012, .0385, .045), B, g, bev=.002)
    s = screen_plane('back_screen', .074, .049, (-.012, .0408, .045), g, rot=(0, 0, math.pi))
    box('viewfinder', (.03, .018, .022), (0, .04, .112), M_rubber(), g, bev=.004)
    for sx in (-1, 1): torus(f'lug{sx}', .006, .0015, (sx * .072, .02, .09), C, g, 16, 6, rot=(0, math.pi / 2, 0))
    box('flash_blink', (.01, .004, .01), (-.055, -.0385, .08), mat('AfLamp', 0xffaa33, 0, .3, emit=0xffaa33, emit_s=8), g)
    clip(bpy.data.objects['flash_blink'], 'shoot', 'scale', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.32, (1, 1, 1)), (.45, (1, 1, 1)), (.47, (0, 0, 0)), (1, (0, 0, 0))])
    clip(g, 'shoot', 'location', [(0, (0, 0, 0)), (.33, (0, .002, 0)), (.4, (0, 0, 0)), (1, (0, 0, 0))])

# ------------------------------------------------------------ record player
def record_player(rt):
    Wd = M_walnut(); A = M_alu(); B = M_black_plastic()
    slab('plinth', .44, .34, .07, .015, Wd, rt, .004)
    box('top_plate', (.43, .33, .004), (0, 0, .072), mat('PlinthTop', 0x1b1c1e, .5, .4), rt)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'foot{sx}{sy}', .018, .015, (sx * .18, sy * .13, -.015), M_rubber(), rt, 20)
    pl = bpy.data.objects.new('platter', None); link(pl, rt); pl.location = (-.05, 0, .074)
    lathe('platter_disc', [(0, 0), (.15, 0), (.152, .004), (.152, .02), (.148, .022), (0, .022)], (0, 0, 0), A, pl, 96)
    for k in range(36):
        a = 2 * math.pi * k / 36
        box(f'strobe{k}', (.006, .002, .008), (math.cos(a) * .152, math.sin(a) * .152, .011), B, pl).rotation_euler = (0, 0, a + math.pi / 2)
    # vinyl with grooves (normal-map rings via thin tori)
    rec = cyl('vinyl', .148, .002, (0, 0, .022), mat('Vinyl', 0x0c0c0e, 0, .22, coat=.8), pl, 128)
    for r in [.06 + k * .008 for k in range(11)]: torus(f'groove{r:.3f}', r, .0004, (0, 0, .0242), mat('Groove', 0x1d1d22, 0, .1, coat=1), pl, 96, 4)
    cyl('label', .045, .0025, (0, 0, .023), mat('RecordLabel', MAG, 0, .5), pl, 64)
    text('label_txt', 'KURO', .02, (0, -.012, .0256), mat('LabelText', 0xffffff, 0, .5), pl, .0002, rot=(0, 0, 0))
    cyl('spindle', .0035, .015, (0, 0, .022), M_chrome(), pl, 16)
    clip(pl, 'play', 'rotation_euler', [(0, (0, 0, 0)), (1.8, (0, 0, -2 * math.pi))], linear=True)
    # tone arm
    base = (.15, .1, .074)
    cyl('arm_base', .025, .02, base, A, rt, 40)
    ta = bpy.data.objects.new('tone_arm', None); link(ta, rt); ta.location = (base[0], base[1], base[2] + .035)
    cyl('arm_pillar', .01, .035, (base[0], base[1], base[2] + .0), A, rt, 24)
    pts = [Vector((0, 0, 0)), Vector((-.03, -.06, 0)), Vector((-.07, -.16, -.003)), Vector((-.08, -.2, -.005))]
    tube('arm_tube', pts, .004, M_chrome(), ta, 12)
    cyl('counterweight', .014, .03, (0, .015, 0), A, ta, 32, rot=(-math.pi / 2, 0, 0))
    box('headshell', (.018, .035, .006), (-.083, -.21, -.007), B, ta, bev=.002)
    box('cartridge', (.012, .02, .01), (-.083, -.215, -.014), mat('CartRed', 0xd0201a, 0, .35), ta, bev=.002)
    box('arm_rest', (.012, .012, .03), (.095, -.04, .074), A, rt)
    clip(ta, 'play', 'rotation_euler', [(0, (0, 0, -.45)), (.6, (0, 0, -.45)), (1.2, (0, 0, .05)), (1.8, (0, 0, .05))])
    # controls
    for k, c in enumerate((0x2ee67a, 0xffaa33)): cyl(f'btn{k}', .009, .006, (.16 + k * .0, -.06 - k * .04, .074), mat(f'Btn{k}', c, 0, .3, emit=c, emit_s=1.5 if k == 0 else 0), rt, 24)
    knurl_ring('speed_knob', .012, .012, .074, A, rt, 40, (.17, -.13, 0))
    rest(1.2)

# ------------------------------------------------------------ mechanical keyboard (keys press)
def mech_keyboard(rt):
    case = slab('case', .305, .115, .025, .008, M_alu(0x2b2d33), rt, .003)
    case.rotation_euler = (.06, 0, 0)
    plate = bpy.data.objects.new('keys', None); link(plate, case); plate.location = (0, 0, .025)
    rows = [14, 14, 13, 12, 9]
    widths = {(0, 13): 2, (2, 0): 1.75, (2, 12): 2.25, (3, 0): 2.25, (3, 11): 2.75}
    u = .019; rnd = random.Random(4)
    caps = [mat('KeyCap', 0xece8df, 0, .45), mat('KeyCapMod', 0x6f7680, 0, .45), mat('KeyCapAccent', TEAL, 0, .4), mat('KeyCapEsc', MAG, 0, .4)]
    keys = []
    for r, n in enumerate(rows):
        y = .038 - r * u; x = -.1425
        for c in range(n):
            w = widths.get((r, c), 1.0)
            if r == 4: w = (1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25, 1.25)[c] if c < 9 else 1
            mi = 3 if (r == 0 and c == 0) else 2 if (r == 2 and c == 12) else 1 if (w > 1.2 or c == n - 1) else 0
            kw = w * u - .002
            pv = bpy.data.objects.new(f'key{r}_{c}', None); link(pv, plate); pv.location = (x + w * u / 2, y, 0)
            ob = slab(f'cap{r}_{c}', kw, u - .002, .009, .002, caps[mi], pv, .0012, 4)
            ob.location = (0, 0, .002)
            # dished top: slightly smaller top slab
            slab(f'capt{r}_{c}', kw - .004, u - .006, .002, .0015, caps[mi], pv, .0006, 3).location = (0, 0, .0105)
            keys.append(pv); x += w * u
    # random typing presses
    for pv in keys:
        t0 = rnd.uniform(0, 1.8); z = pv.location.z; L = tuple(pv.location)
        if rnd.random() < .35:
            clip(pv, 'type', 'location', [(0, L), (t0, L), (t0 + .05, (L[0], L[1], z - .004)), (t0 + .12, L), (2, L)])
        else:
            clip(pv, 'type', 'location', [(0, L), (2, L)])
    tube('cable', [Vector((-.12, .065, .012)), Vector((-.12, .12, .006)), Vector((-.2, .18, .004))], .0025, mat('CoilCable', TEAL, 0, .4), rt, 8)

# ------------------------------------------------------------ earbuds case
def earbuds_case(rt):
    W = M_white_gloss()
    base = bpy.data.objects.new('case', None); link(base, rt)
    lathe('case_bottom', [(0, 0), (.022, 0), (.026, .006), (.027, .028), (0, .028)], (0, 0, 0), W, base, 48).scale = (1.35, .8, 1)
    hg = bpy.data.objects.new('lid', None); link(hg, base); hg.location = (0, .021, .028)
    lid = lathe('case_lid', [(0, 0), (.027, 0), (.027, .008), (.022, .016), (0, .017)], (0, -.021, 0), W, hg, 48); lid.scale = (1.35, .8, 1)
    cyl('hinge', .002, .05, (-.025, .021, .028), M_chrome(), base, 12, rot=(0, math.pi / 2, 0))
    box('status_led', (.003, .001, .003), (0, -.0216, .018), mat('CaseLed', 0x2ee67a, 0, .3, emit=0x2ee67a, emit_s=6), base)
    for sx in (-1, 1):
        bud = bpy.data.objects.new(f'bud{sx}', None); link(bud, base); bud.location = (sx * .012, 0, .02)
        sphere(f'bud_head{sx}', .009, (0, 0, .012), W, bud, 24, 14, (1, 1.1, .9))
        cyl(f'bud_stem{sx}', .0035, .02, (0, 0, -.006), W, bud, 16)
        sphere(f'bud_tip{sx}', .005, (sx * .004, -.004, .016), mat('EarTip', 0xe4e4e0, 0, .7), bud, 16, 10)
        clip(bud, 'open', 'location', [(0, (sx * .012, 0, .02)), (.6, (sx * .012, 0, .02)), (1.1, (sx * .012, 0, .03))])
    clip(hg, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.5, (-1.9, 0, 0)), (1.1, (-1.9, 0, 0))])
    rest(1.1)

# ------------------------------------------------------------ game controller (buttons press, sticks tilt)
def game_controller(rt):
    B = mat('PadShell', 0x23252b, 0, .42, ntex='leather_black_nrm.jpg', nstr=.15)
    pts = []
    for k in range(80):
        t = 2 * math.pi * k / 80
        x = math.cos(t) * .075; y = math.sin(t) * .04
        if math.sin(t) < 0: y *= 1.0 + 1.3 * abs(math.cos(t)) ** 3   # grips hang down
        pts.append((x, y))
    bm = bmesh.new(); vs = [bm.verts.new((x, y, 0)) for x, y in pts]; f = bm.faces.new(vs)
    ex = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=Vector((0, 0, .028)), verts=[v for v in ex['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    shell = from_bm('shell', bm, B, rt); bevel(shell, .009, 4, 60); shade(shell, True, 60)
    shell.location = (0, 0, .0)
    top = .029
    # d-pad, face buttons, sticks, touchpad, lightbar
    for a in range(2): box(f'dpad{a}', (.024, .008, .004), (-.045, .008, top), M_matte_black(), rt, bev=.0015).rotation_euler = (0, 0, a * math.pi / 2)
    cols = [(0x2ee67a, (0, .018)), (0xe8402c, (.012, .006)), (0x3d8fd6, (0, -.006)), (0xffd23a, (-.012, .006))]
    for k, (c, (dx, dy)) in enumerate(cols):
        b = cyl(f'face_btn{k}', .0055, .004, (.045 + dx, .002 + dy, top - .001), mat(f'FaceBtn{k}', c, 0, .2, coat=1), rt, 24, bev=.0012)
        clip(b, 'press', 'location', [(0, (.045 + dx, .002 + dy, top - .001)), (.2 + k * .25, (.045 + dx, .002 + dy, top - .001)), (.25 + k * .25, (.045 + dx, .002 + dy, top - .003)), (.33 + k * .25, (.045 + dx, .002 + dy, top - .001)), (1.4, (.045 + dx, .002 + dy, top - .001))])
    for k, x in enumerate((-.022, .022)):
        st = bpy.data.objects.new(f'stick{k}', None); link(st, rt); st.location = (x, -.022, top)
        cyl(f'stick_post{k}', .004, .008, (0, 0, 0), M_matte_black(), st, 12)
        cyl(f'stick_cap{k}', .009, .004, (0, 0, .007), M_rubber(), st, 32, bev=.0015)
        torus(f'stick_rim{k}', .0085, .0012, (0, 0, .011), M_rubber(), st, 32, 6)
        cyl(f'stick_well{k}', .012, .002, (x, -.022, top - .002), M_matte_black(), rt, 32)
        clip(st, 'press', 'rotation_euler', [(0, (0, 0, 0)), (.35, (.25 * (1 - 2 * k), .2, 0)), (.7, (-.2, -.2 * (1 - 2 * k), 0)), (1.05, (0, .25, 0)), (1.4, (0, 0, 0))])
    slab('touchpad', .05, .026, .002, .004, mat('Touchpad', 0x2b2d33, 0, .3), rt).location = (0, .02, top)
    box('lightbar', (.05, .003, .004), (0, .041, top - .006), mat('LightBar', TEAL, 0, .3, emit=TEAL, emit_s=5), rt)
    for sx in (-1, 1):
        slab(f'bumper{sx}', .03, .01, .008, .004, M_matte_black(), rt, .002).location = (sx * .05, .038, .012)

# ------------------------------------------------------------ wallet with cards + cash (opens)
def wallet(rt):
    Lb = mat('WalletLeather', 0xffffff, 0, .55, tex='leather_brown_col.jpg', rtex='leather_brown_rgh.jpg', ntex='leather_brown_nrm.jpg', nstr=.8)
    Li = mat('WalletInside', 0x5a3a24, 0, .6, ntex='leather_brown_nrm.jpg', nstr=.6)
    slab('left_half', .095, .09, .006, .006, Lb, rt, .002)
    bpy.data.objects['left_half'].location = (-.0475, 0, 0)
    stitch = mat('Stitch', 0xe8d8b0, 0, .7)
    for k in range(30):
        u = k / 29
        box(f'st_l{k}', (.0025, .0007, .0006), (-.092 + u * .088, -.041, .0063), stitch, rt)
        box(f'st_l2{k}', (.0025, .0007, .0006), (-.092 + u * .088, .041, .0063), stitch, rt)
    hg = bpy.data.objects.new('flap', None); link(hg, rt); hg.location = (0, 0, .006)
    f = slab('right_half', .095, .09, .006, .006, Lb, hg, .002); f.location = (.0475, 0, -.006)
    # card slots on the left inner face + peeking cards
    cols = [(0x15aba4, 'KURO'), (0x1f2c4a, ''), (0xd9a520, '')]
    for k, (c, t) in enumerate(cols):
        cd = slab(f'card{k}', .085, .054, .0008, .003, mat(f'Card{k}', c, .3 if k == 2 else 0, .25, coat=.5), rt)
        cd.location = (-.047, .012 - k * .012, .0066 + k * .0009)
        box(f'chip{k}', (.011, .008, .0003), (-.075, .012 - k * .012 + .008, .0075 + k * .0009), mat('Chip', 0xd8b860, 1, .3), rt)
        slab(f'slot{k}', .088, .03, .0012, .002, Li, rt).location = (-.047, -.004 - k * .012, .0072 + k * .0009)
    if True:
        text('card_logo', 'KURO', .008, (-.025, .03, .0076), mat('CardLogo', 0xffffff, 0, .4), rt, .0002, rot=(0, 0, 0))
    # bills peeking from the right (flap) half
    for k in range(3):
        b = box(f'bill{k}', (.088, .055, .0004), (.047, .006 + k * .002, .0005 + k * .0005), mat('Bill', 0xe8c88a, 0, .7, tex='bill_col.jpg'), hg)
        b.rotation_euler = (0, 0, .03 * (k - 1))
    clip(hg, 'open', 'rotation_euler', [(0, (0, -math.pi * .97, 0)), (.3, (0, -math.pi * .97, 0)), (1.1, (0, 0, 0))])
    rest(1.1)

ASSETS = {'ka_podcast_mic': podcast_mic, 'ka_dslr_camera': dslr_camera, 'ka_record_player': record_player,
          'ka_mech_keyboard': mech_keyboard, 'ka_earbuds_case': earbuds_case, 'ka_game_controller': game_controller, 'ka_wallet': wallet}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
