"""Props HD batch 11 (school, study & hobbies): school lockers (doors swing), classroom blackboard (chalk writes), anatomy skeleton (jaw & arm),
chemistry lab bench (bunsen flame, bubbles), pencil case (zip opens), school lunch tray, exam papers & OMR card, study cubicle (lamp on),
art easel (brush paints), yellow school bus (door & stop arm), upright piano (lid & keys), sewing machine (needle & wheel).
run: python3 a_props_hd11.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass,
                         M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E, spin_keys
from a_props_hd3 import _tex
from a_props_hd5 import puffs
from a_props_hd6 import loft, simple_wheel
from a_props_hd8 import plate, blob

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
CJKF = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
def M_steel(): return mat('H11_Steel', 0xd0d4d8, 1, .28, rtex='brushed_rgh.jpg')
def M_oak(): return mat('H11_Oak', 0xffffff, 0, .45, tex='wood_oak_col.jpg', rtex='wood_oak_rgh.jpg', ntex='wood_oak_nrm.jpg', nstr=.5, coat=.3)

def cjk(name, s, size, loc, m, parent, depth=.0004, rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new(name + '_crv', 'FONT'); cu.body = s; cu.size = size; cu.extrude = depth; cu.align_x = 'CENTER'
    cu.font = bpy.data.fonts.load(CJKF, check_existing=True)
    t = bpy.data.objects.new(name + '_crv', cu); bpy.context.scene.collection.objects.link(t)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(t, do_unlink=True)
    o = bpy.data.objects.new(name, me); link(o, parent); o.location = loc; o.rotation_euler = rot
    me.materials.clear(); me.materials.append(m)
    return o

def plane_uv(name, w, h, loc, m, parent, rot=(math.pi / 2, 0, 0)):
    o = mesh_obj(name, [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], m, parent)
    uvl = o.data.uv_layers.new()
    for i, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uvl.data[i].uv = uv
    o.location = loc; o.rotation_euler = rot
    return o

# ================================================================ 1. lockers
def school_lockers(rt):
    cols = [0x2a5aa8, 0x2a5aa8, 0xd8b81a, 0x2a5aa8, 0x2a5aa8, 0xd8b81a]
    body = mat('LK_Body', 0x8a929a, .7, .35, rtex='rough_metal.jpg')
    W, H, Dp = .36, 1.7, .45
    rbox('base', (W * 6 + .04, Dp, .1), (0, 0, .05), M_blackmatte(), rt, .005)
    rbox('top', (W * 6 + .04, Dp + .02, .03), (0, 0, H + .115), body, rt, .005)
    rbox('back', (W * 6, .02, H), (0, Dp / 2 - .01, .1 + H / 2), body, rt, .003)
    for k in range(7): rbox(f'div{k}', (.012, Dp, H), (-W * 3 + k * W, 0, .1 + H / 2), body, rt, .002)
    doors = []
    for k in range(6):
        x0 = -W * 3 + k * W
        dm = mat(f'LK_Door{k}', cols[k], .5, .3, coat=.4, rtex='rough_metal.jpg')
        hinge = node(f'hinge{k}', rt, (x0 + .008, -Dp / 2, .1))
        rbox(f'door{k}', (W - .016, .018, H - .01), ((W - .016) / 2, -.009, H / 2), dm, hinge, .004)
        for j in range(5): rbox(f'vent{k}{j}', (.2, .006, .012), ((W - .016) / 2, -.019, H - .12 - j * .03), M_blackmatte(), hinge, .003)
        rbox(f'handle{k}', (.03, .025, .12), (W - .06, -.03, H * .5), M_satin(), hinge, .006)
        cyl(f'lock{k}', .012, .01, (W - .06, -.042, H * .5 + .1), M_chrome(), hinge, 16, rot=(math.pi / 2, 0, 0))
        rbox(f'nameplate{k}', (.1, .004, .03), ((W - .016) / 2, -.019, H - .3), mat('LK_Plate', 0xf2f2ea, 0, .5), hinge, .002)
        text_mesh(f'num{k}', f'{101 + k}', .022, ((W - .016) / 2, -.022, H - .31), M_blackmatte(), hinge, .0005)
        doors.append(hinge)
        if k == 2:   # stuff inside the open one
            rbox('shelf2', (W - .02, Dp - .04, .012), (x0 + W / 2, 0, 1.45), body, rt, .002)
            for b, c in enumerate((0xc8282a, 0x2a8a5a, 0xf2c21a)): rbox(f'book{b}', (.035, .24, .26), (x0 + .08 + b * .04, .02, 1.59), mat(f'LK_Book{b}', c, 0, .5), rt, .004)
            sculpt('jacket', [E((x0 + W / 2, .05, 1.05), 1, (.12, .07, .3)), E((x0 + W / 2, .05, 1.3), 1, (.1, .06, .08))], rt, mat('LK_Jacket', 0x1a2a4a, 0, .8, ntex='fabric_gray_nrm.jpg'), .008, uv=.2)
            stick('hook', (x0 + W / 2, .15, 1.38), (x0 + W / 2, .05, 1.38), .005, M_satin(), rt, 8)
            rbox('photo', (.08, .002, .1), (x0 + W / 2, Dp / 2 - .025, 1.25), mat('LK_Photo', 0xe8a878, 0, .3), rt, .001)
    D = 2.0
    for k, h in enumerate(doors):
        if k == 2: clip(h, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.1, (0, 0, -1.9)), (D, (0, 0, -1.9))])
        else: h.rotation_euler = (0, 0, 0)
    rest(2.0)

# ================================================================ 2. blackboard
def class_blackboard(rt):
    green = mat('BB_Green', 0x1f4a36, 0, .85, ntex='concrete_nrm.jpg', nstr=.3)
    rbox('board', (3.0, .04, 1.2), (0, 0, 1.5), green, rt, .005)
    for z in (.88, 2.12): rbox(f'frame_h{z}', (3.06, .06, .05), (0, -.005, z + (.01 if z > 1 else -.01)), M_oak(), rt, .008)
    for x in (-1.52, 1.52): rbox(f'frame_v{x}', (.05, .06, 1.3), (x, -.005, 1.5), M_oak(), rt, .008)
    rbox('chalk_tray', (3.0, .1, .02), (0, -.06, .875), M_oak(), rt, .005)
    chalk_cols = [0xffffff, 0xffffff, 0xf2d84a, 0xf28aa0, 0x8ac8f2]
    for k, c in enumerate(chalk_cols): cyl(f'chalk{k}', .006, .08, (-1.2 + k * .1, -.07, .891), mat(f'BB_Chalk{k}', c, 0, .95), rt, 12, rot=(0, math.pi / 2, 0))
    rbox('eraser', (.14, .05, .04), (.9, -.065, .905), mat('BB_Eraser', 0x2a2a4a, 0, .8), rt, .01)
    rbox('eraser_felt', (.14, .05, .012), (.9, -.065, .884), mat('BB_Felt', 0xd8d8d8, 0, .95), rt, .004)
    chalk_m = mat('BB_ChalkLine', 0xf2f2ee, 0, .95, alpha=.95)
    cjk('date', '12월 22일 (화)', .07, (1.1, -.021, 1.95), chalk_m, rt, .0003)
    cjk('duty', '주번: 김쿠로', .06, (1.1, -.021, 1.85), chalk_m, rt, .0003)
    # an equation written stroke by stroke: masks revealed with scale
    eq = ['E', '=', 'm', 'c', '²']
    writes = []
    for k, ch in enumerate(eq):
        n = node(f'eq{k}', rt, (-.9 + k * .22, -.021, 1.5)); n.scale = (.001, 1, 1)
        text_mesh(f'eq_txt{k}', ch, .28, (0, 0, -.1), chalk_m, n, .0003)
        writes.append(n)
    for k in range(4):
        tube(f'underline{k}', [Vector((-1.05 + k * .2, -.022, 1.32)), Vector((-.85 + k * .2, -.022, 1.315))], .004, chalk_m, rt, 4)
    # teacher's lectern
    lc = node('lectern', rt, (.0, -.9, 0))
    rbox('lect_body', (.7, .45, 1.0), (0, 0, .5), M_oak(), lc, .015)
    rbox('lect_top', (.75, .5, .03), (0, 0, 1.015), M_oak(), lc, .01)
    rbox('attendance', (.22, .3, .015), (-.15, 0, 1.04), mat('BB_Binder', 0x1a4aa8, 0, .5), lc, .004)
    rbox('pointer', (.6, .012, .012), (.1, .1, 1.04), M_oak(), lc, .004)
    D = 3.0
    for k, n in enumerate(writes):
        a = .2 + k * .5
        clip(n, 'write', 'scale', [(0, (.001, 1, 1)), (a, (.001, 1, 1)), (a + .4, (1, 1, 1)), (D, (1, 1, 1))])
    rest(3.0)

# ================================================================ 3. anatomy skeleton
def anatomy_skeleton(rt):
    bone = mat('SK_Bone', 0xf2ead2, 0, .45, coat=.2, ntex='concrete_nrm.jpg', nstr=.2)
    lathe('stand_base', [(0, 0), (.25, 0), (.25, .03), (.05, .05), (0, .05)], (0, 0, 0), M_satin(), rt, 48)
    for k in range(5):
        a = 2 * math.pi * k / 5; sphere(f'caster{k}', .025, (math.cos(a) * .22, math.sin(a) * .22, -.0), M_blackmatte(), rt, 12, 8)
    stick('pole', (0, 0, .05), (0, .12, 1.0), .012, M_satin(), rt, 10)
    stick('pole_up', (0, .12, 1.0), (0, .06, 1.75), .012, M_satin(), rt, 10)
    # skull
    sk = node('skull', rt, (0, 0, 1.68))
    sculpt('cranium', [E((0, .01, .06), 1, (.075, .09, .085)), E((0, -.06, .0), 1, (.06, .04, .05)), E((-.026, -.088, .01), 1, (.018, .02, .016), neg=True), E((.026, -.088, .01), 1, (.018, .02, .016), neg=True), E((0, -.1, -.02), 1, (.008, .02, .012), neg=True)], sk, bone, .003, uv=.1)
    jaw = node('jaw', sk, (0, -.02, -.03))
    sculpt('mandible', [E((0, -.055, -.03), 1, (.05, .03, .02)), E((-.04, -.02, -.01), 1, (.012, .03, .03)), E((.04, -.02, -.01), 1, (.012, .03, .03))], jaw, bone, .0025, uv=.1)
    for t in range(8): rbox(f'tooth_u{t}', (.007, .006, .01), (-.025 + t * .007, -.092, -.035), bone, sk, .002)
    for t in range(8): rbox(f'tooth_l{t}', (.007, .006, .01), (-.025 + t * .007, -.08, -.015), bone, jaw, .002)
    # spine & ribcage
    for v in range(22):
        z = 1.6 - v * .028
        y = .02 * math.sin((v / 22) * math.pi * 1.5)
        cyl(f'vert{v}', .018, .016, (0, y + .02, z), bone, rt, 16)
        rbox(f'spinous{v}', (.008, .025, .01), (0, y + .045, z + .008), bone, rt, .003)
    for r in range(10):
        z = 1.5 - r * .03; w = .07 + .05 * math.sin(min(1, (r + 2) / 7) * math.pi / 2) - .01 * max(0, r - 6)
        for s in (-1, 1):
            pts = [Vector((s * .02, .03, z)), Vector((s * w * .9, .02, z - .01)), Vector((s * w, -.04, z - .03)), Vector((s * w * .6, -.085, z - .05)), Vector((s * .02 * (r < 7), -.09, z - .06))]
            tube(f'rib{r}{s}', pts if r < 7 else pts[:4], .006, bone, rt, 6)
    rbox('sternum', (.03, .01, .18), (0, -.092, 1.4), bone, rt, .006)
    # pelvis
    sculpt('pelvis', [E((0, .0, .9), 1, (.12, .06, .07)), E((-.09, .0, .95), 1, (.05, .05, .07)), E((.09, .0, .95), 1, (.05, .05, .07)), E((0, -.02, .93), 1, (.06, .07, .06), neg=True)], rt, bone, .004, uv=.1)
    # shoulders, arms (right arm waves)
    for s in (-1, 1):
        tube(f'clavicle{s}', [Vector((s * .02, -.06, 1.54)), Vector((s * .1, -.05, 1.55)), Vector((s * .16, -.0, 1.54))], .007, bone, rt, 6)
        sculpt(f'scapula{s}', [E((s * .1, .06, 1.45), 1, (.05, .012, .07))], rt, bone, .003, uv=.1)
        sh = node(f'shoulder{s}', rt, (s * .17, 0, 1.52), (0, s * .15, 0))
        sphere(f'humhead{s}', .022, (0, 0, 0), bone, sh, 16, 10)
        stick(f'humerus{s}', (0, 0, 0), (0, 0, -.28), .012, bone, sh, 10)
        el = node(f'elbow{s}', sh, (0, 0, -.29))
        sphere(f'elbowj{s}', .018, (0, 0, 0), bone, el, 12, 8)
        for k in (-1, 1): stick(f'forearm{s}{k}', (k * .008, 0, 0), (k * .01, 0, -.25), .007, bone, el, 8)
        hd = node(f'hand{s}', el, (0, 0, -.26))
        rbox(f'carpal{s}', (.04, .015, .04), (0, 0, -.02), bone, hd, .006)
        for f in range(5):
            stick(f'finger{s}{f}', (-.018 + f * .009, 0, -.04), (-.02 + f * .01 + (.01 * s if f == 0 else 0), -.005, -.1 + (.03 if f in (0, 4) else 0)), .0035, bone, hd, 6)
        # legs
        hp = node(f'hip{s}', rt, (s * .09, 0, .88))
        sphere(f'femhead{s}', .024, (0, 0, 0), bone, hp, 16, 10)
        stick(f'femur{s}', (0, 0, 0), (-s * .02, 0, -.42), .014, bone, hp, 10)
        sphere(f'knee{s}', .025, (-s * .02, -.01, -.43), bone, hp, 16, 10)
        for k in (-1, 1): stick(f'shin{s}{k}', (-s * .02 + k * .01, 0, -.45), (-s * .02 + k * .012, 0, -.82), .01 if k == -1 else .006, bone, hp, 8)
        sculpt(f'foot{s}', [E((-s * .02, -.05, -.84), 1, (.03, .08, .015))], hp, bone, .003, uv=.1)
        if s == 1: right = (sh, el, hd)
    D = 2.4
    sh, el, hd = right
    clip(sh, 'wave', 'rotation_euler', [(0, (0, .15, 0)), (.4, (0, 1.85, 0)), (D - .4, (0, 1.85, 0)), (D, (0, .15, 0))])
    clip(el, 'wave', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, .4, 0)), (.7, (0, -.2, 0)), (1.0, (0, .4, 0)), (1.3, (0, -.2, 0)), (1.6, (0, .4, 0)), (D, (0, 0, 0))])
    clip(jaw, 'wave', 'rotation_euler', [(0, (0, 0, 0)), (.5, (.25, 0, 0)), (.65, (0, 0, 0)), (.8, (.25, 0, 0)), (.95, (0, 0, 0)), (D, (0, 0, 0))])
    clip(sk, 'wave', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, .12, -.2)), (1.6, (0, -.08, .1)), (D, (0, 0, 0))])
    rest(1.2)

# ================================================================ 4. lab bench
def lab_bench(rt):
    rbox('bench', (1.6, .8, .85), (0, 0, .425), mat('LB_Cab', 0xe8e8e2, 0, .5), rt, .01)
    rbox('worktop', (1.65, .85, .04), (0, 0, .87), mat('LB_Top', 0x1a1a1e, 0, .3, coat=.6, ntex='stone_gray_nrm.jpg', nstr=.2), rt, .006)
    for k in range(3): rbox(f'drawer{k}', (.48, .01, .2), (-.52 + k * .52, -.405, .7), mat('LB_Cab', 0xe8e8e2, 0, .5), rt, .004); rbox(f'pull{k}', (.12, .02, .015), (-.52 + k * .52, -.415, .74), M_satin(), rt, .004)
    rbox('shelf_back', (1.6, .04, .5), (0, .38, 1.14), mat('LB_Cab', 0xe8e8e2, 0, .5), rt, .006)
    rbox('shelf', (1.6, .2, .025), (0, .28, 1.2), mat('LB_Cab', 0xe8e8e2, 0, .5), rt, .004)
    stick('gas_tap', (-.5, .3, .89), (-.5, .2, .95), .012, M_brass(), rt, 10)
    # bunsen burner with flickering flame
    bb = node('bunsen', rt, (-.4, -.05, .89))
    cyl('bb_base', .05, .015, (0, 0, 0), M_blackmatte(), bb, 32)
    cyl('bb_tube', .012, .14, (0, 0, .015), M_satin(), bb, 20)
    cyl('bb_collar', .016, .02, (0, 0, .04), M_brass(), bb, 20)
    tube('bb_hose', [Vector((0, .03, .02)), Vector((-.05, .15, .01)), Vector((-.1, .25, .06))], .007, mat('LB_Hose', 0xd84a1a, 0, .5), bb, 8)
    fl = node('flame', bb, (0, 0, .155))
    sphere('flame_outer', .016, (0, 0, .04), mat('LB_FlameO', 0x4a7aff, 0, .5, alpha=.35, emit=0x6a9aff, emit_s=6), fl, 16, 10, (1, 1, 3.2))
    sphere('flame_inner', .009, (0, 0, .018), mat('LB_FlameI', 0x8ae8ff, 0, .5, alpha=.6, emit=0xbaf2ff, emit_s=10), fl, 12, 8, (1, 1, 2.4))
    # tripod + gauze + beaker of bubbling liquid
    for k in range(3):
        a = 2 * math.pi * k / 3 + .5; stick(f'tripod{k}', (-.4 + math.cos(a) * .09, -.05 + math.sin(a) * .09, .89), (-.4 + math.cos(a) * .06, -.05 + math.sin(a) * .06, 1.1), .004, M_satin(), rt, 6)
    torus('tripod_ring', .065, .004, (-.4, -.05, 1.1), M_satin(), rt, 32, 6)
    rbox('gauze', (.13, .13, .003), (-.4, -.05, 1.104), mat('LB_Gauze', 0x8a8a8a, .8, .5), rt, .001)
    lathe('beaker', [(0, 0), (.045, 0), (.045, .12), (.05, .125), (.046, .125), (.042, .12), (.042, .004), (0, .004)], (-.4, -.05, 1.106), M_glass(), rt, 40)
    liq = mat('LB_Liquid', 0x2ae88a, 0, .05, transm=.7, emit=0x1ac86a, emit_s=.4)
    cyl('liquid', .041, .075, (-.4, -.05, 1.11), liq, rt, 40)
    bubbles = []
    for k in range(7):
        b = node(f'bubble{k}', rt, (-.4 + random.Random(k).uniform(-.025, .025), -.05 + random.Random(k + 9).uniform(-.025, .025), 1.115))
        sphere(f'bubble_s{k}', .005, (0, 0, 0), M_glass(), b, 10, 6); bubbles.append(b)
    # test-tube rack, flasks, goggles
    rbox('rack', (.25, .06, .015), (.2, .0, .94), M_oak(), rt, .003); rbox('rack_base', (.25, .08, .012), (.2, .0, .895), M_oak(), rt, .003)
    tube_cols = [0xe83a5a, 0x3a8ae8, 0xf2c21a, 0x8a3ae8, 0x2ae88a]
    for k, c in enumerate(tube_cols):
        x = .11 + k * .045
        lathe(f'testtube{k}', [(0, 0), (.006, .002), (.009, .01), (.009, .13), (.0075, .13), (.0075, .01), (0, .004)], (x, 0, .9), M_glass(), rt, 20)
        cyl(f'tt_liquid{k}', .0072, .06 + k * .01, (x, 0, .905), mat(f'LB_TT{k}', c, 0, .1, transm=.5), rt, 16)
    lathe('erlenmeyer', [(0, 0), (.07, 0), (.072, .01), (.02, .14), (.02, .18), (.024, .185), (.017, .185), (.017, .14), (.066, .01), (0, .004)], (.55, -.1, .89), M_glass(), rt, 40)
    lathe('erl_liquid', [(0, 0), (.066, 0), (.045, .06), (0, .06)], (.55, -.1, .895), mat('LB_Purple', 0xa83ae8, 0, .1, transm=.6), rt, 40)
    lathe('flask_round', [(0, 0), (.03, .005), (.06, .05), (.055, .1), (.02, .13), (.018, .2), (0, .2)], (.0, .28, 1.215), M_glass(), rt, 40, close_top=False)
    sculpt('goggles', [E((.45, .2, .91), 1, (.04, .03, .025)), E((.53, .2, .91), 1, (.04, .03, .025))], rt, mat('LB_Goggle', 0x8ad8f2, 0, .1, transm=.6, coat=1), .003, uv=.05)
    tube('goggle_strap', [Vector((.41, .2, .91)), Vector((.49, .28, .9)), Vector((.57, .2, .91))], .006, M_blackmatte(), rt, 6)
    for k in range(4):
        cyl(f'bottle{k}', .03, .1, (-.6 + k * .1, .3, 1.215), mat(f'LB_Bottle{k}', [0x6a3a1a, 0xffffff, 0x1a4a2a, 0xffffff][k], 0, .1, transm=.7 if k % 2 else .3), rt, 24)
        cyl(f'bottle_cap{k}', .018, .025, (-.6 + k * .1, .3, 1.315), M_blackmatte(), rt, 16)
    puffs(rt, (-.4, -.05, 1.2), 4, 2.0, .2, .025, 'vapour_', spread=.03)
    D = 2.0
    clip(fl, 'boil', 'scale', [(i * .1, (1 + .08 * math.sin(i * 2.3), 1 + .08 * math.cos(i * 1.7), 1 + .15 * math.sin(i * 3.1))) for i in range(21)])
    for k, b in enumerate(bubbles):
        t0 = k * .28; x, y = b.location.x, b.location.y
        clip(b, 'boil', 'location', [(0, (x, y, 1.115)), (t0, (x, y, 1.115)), (t0 + .5, (x, y, 1.18)), (min(D, t0 + .51), (x, y, 1.115)), (D, (x, y, 1.115))] if t0 + .51 < D else [(0, (x, y, 1.115)), (D, (x, y, 1.18))])

# ================================================================ 5. pencil case
def pencil_case(rt):
    fab = mat('PC_Fabric', 0x3a6ac8, 0, .75, ntex='fabric_gray_nrm.jpg', nstr=1.0)
    loft('case_bottom', [(-.11, .001, 0, .028), (-.1, .03, 0, .03), (.1, .03, 0, .03), (.11, .001, 0, .028)], fab, rt, 24, .6)
    lid = node('lid', rt, (.03, 0, .03))
    loft('case_top', [(-.11, .001, -.002, .02), (-.1, .03, -.002, .022), (.1, .03, -.002, .022), (.11, .001, -.002, .02)], fab, lid, 24, .6).location = (-.03, 0, 0)
    tube('zip_teeth', [Vector((-.03, -.105, .03)), Vector((-.03, .105, .03))], .0025, M_satin(), rt, 6)
    zp = node('zipper', rt, (-.031, .1, .032), (0, 0, -math.pi / 2))
    rbox('zip_slider', (.012, .008, .006), (0, 0, 0), M_satin(), zp, .002)
    rbox('zip_pull', (.006, .02, .002), (0, -.012, -.004), M_satin(), zp, .001)
    sphere('charm', .007, (0, -.025, -.008), mat('PC_Charm', 0xf28ab0, 0, .3, coat=.6), zp, 12, 8)
    # stationery spilling out
    rnd = random.Random(5)
    pens = [(0xf2c21a, 'pencil'), (0xc8282a, 'pen'), (0x1a4aa8, 'pen'), (0x2a8a5a, 'hl'), (0xf28ab0, 'hl'), (0x1a1a1a, 'pen')]
    for k, (c, kind) in enumerate(pens):
        x = -.08 + k * .028; ang = rnd.uniform(-.3, .3)
        p = node(f'pen{k}', rt, (-.06 - k * .016, x * .6, .006 + .004 * (k % 2)), (0, 0, ang * .5))
        if kind == 'pencil':
            cyl('pencil_body', .0035, .16, (0, -.08, 0), mat('PC_Yellow', c, 0, .4, coat=.4), p, 6, rot=(-math.pi / 2, 0, 0))
            cyl('pencil_tip', .0035, .015, (0, .08, 0), mat('PC_Wood', 0xe8c890, 0, .7), p, 6, r2=.0005, rot=(-math.pi / 2, 0, 0))
            cyl('pencil_eraser', .0036, .012, (0, -.092, 0), mat('PC_Eraser', 0xf28a9a, 0, .8), p, 12, rot=(-math.pi / 2, 0, 0))
        else:
            r = .0045 if kind == 'pen' else .007
            cyl(f'body{k}', r, .14, (0, -.07, 0), mat(f'PC_Barrel{k}', 0xf2f2f2 if kind == 'pen' else c, 0, .3, coat=.5), p, 16, rot=(-math.pi / 2, 0, 0))
            cyl(f'cap{k}', r * 1.05, .04, (0, .03, 0), mat(f'PC_Cap{k}', c, 0, .3, coat=.6), p, 16, rot=(-math.pi / 2, 0, 0))
            rbox(f'clip{k}', (.002, .03, .002), (0, .045, r + .001), mat(f'PC_Cap{k}', c, 0, .3), p, .0007)
    rbox('eraser', (.025, .045, .012), (.13, -.06, .006), mat('PC_Eraser2', 0xf6f6f2, 0, .8), rt, .003)
    rbox('eraser_sleeve', (.026, .03, .013), (.13, -.065, .006), mat('PC_Sleeve', 0x1a6ac8, 0, .5), rt, .002)
    rbox('ruler', (.03, .18, .002), (-.14, -.02, .001), mat('PC_Ruler', 0xd8f2ff, 0, .1, transm=.6), rt, .0008, 1, (0, 0, .2))
    lathe('sharpener', [(0, 0), (.012, 0), (.012, .02), (0, .02)], (.16, .04, 0), mat('PC_Sharp', 0xd8282a, 0, .3, coat=.5), rt, 6)
    D = 1.6
    clip(zp, 'open', 'location', [(0, (-.031, .1, .032)), (.2, (-.031, .1, .032)), (.9, (-.031, -.1, .032)), (D, (-.031, -.1, .032))])
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.8, (0, 0, 0)), (1.3, (0, 1.9, 0)), (D, (0, 1.9, 0))])
    rest(1.6)

# ================================================================ 6. school lunch tray
def lunch_tray(rt):
    st = M_steel()
    # stainless compartment tray (sikpan) built as a solid with recessed wells
    rbox('tray', (.36, .27, .02), (0, 0, .01), st, rt, .015)
    wells = [((-.09, -.055), (.15, .12)), ((.09, -.055), (.15, .12)), ((-.12, .07), (.09, .09)), ((0, .07), (.09, .09)), ((.12, .07), (.09, .09))]
    for k, ((x, y), (w, d)) in enumerate(wells): rbox(f'well{k}', (w, d, .006), (x, y, .018), mat('LT_Well', 0xb8bcc2, 1, .2, rtex='brushed_rgh.jpg'), rt, .02)
    rice = mat('LT_Rice', 0xffffff, 0, .7, tex='rice_col.jpg', ntex='rice_nrm.jpg')
    sculpt('rice', [E((-.09, -.055, .03), 1, (.06, .047, .035)), E((-.1, -.05, .05), 1, (.035, .03, .02))], rt, rice, .003, uv=.03)
    soup = mat('LT_Soup', 0xc86a2a, 0, .05, coat=1)
    lathe('soup_bowl', [(0, 0), (.04, 0), (.06, .045), (.058, .045), (.038, .003), (0, .003)], (.09, -.055, .02), st, rt, 40)
    cyl('soup_surf', .055, .002, (.09, -.055, .058), soup, rt, 40)
    for k in range(4): rbox(f'tofu{k}', (.014, .014, .01), (.075 + (k % 2) * .025, -.07 + (k // 2) * .025, .06), mat('LT_Tofu', 0xf6f0e0, 0, .5), rt, .003)
    for k in range(3): rbox(f'scallion{k}', (.02, .004, .002), (.1 + k * .01, -.04, .061), mat('LT_Green', 0x4aa83a, 0, .4), rt, .001)
    # kimchi, fried chicken pieces, japchae
    kim = mat('LT_Kimchi', 0xffffff, 0, .4, tex='kimchi_col.jpg', ntex='kimchi_nrm.jpg', coat=.3)
    for k in range(5): blob(f'kimchi{k}', .016, (-.12 + random.Random(k).uniform(-.02, .02), .07 + random.Random(k + 5).uniform(-.02, .02), .03), kim, rt, k, .35, 2, (1.4, .9, .5))
    fried = mat('LT_Fried', 0xc8782a, 0, .7, ntex='bread_nrm.jpg', nstr=1.5)
    for k in range(4): blob(f'chicken{k}', .02, (-.015 + (k % 2) * .03, .055 + (k // 2) * .03, .033), fried, rt, k + 10, .4, 3, (1, 1, .8))
    noodle = mat('LT_Japchae', 0x8a5a3a, 0, .3, coat=.6)
    for k in range(18):
        a = k * .7; tube(f'japchae{k}', [Vector((.12 + .03 * math.cos(a), .07 + .03 * math.sin(a), .025)), Vector((.12 + .01 * math.cos(a + 2), .07 + .01 * math.sin(a + 2), .035)), Vector((.12 + .03 * math.cos(a + 3.5), .07 + .03 * math.sin(a + 3.5), .026))], .0018, noodle, rt, 4)
    for k in range(4): rbox(f'carrot{k}', (.025, .003, .003), (.11 + k * .007, .06 + k * .006, .036), mat('LT_Carrot', 0xf28a1a, 0, .5), rt, .001, 1, (0, 0, k))
    stick('spoon', (.2, -.1, .003), (.2, .1, .003), .004, st, rt, 8)
    sphere('spoon_bowl', .02, (.2, -.12, .004), st, rt, 16, 8, (1, 1.4, .2))
    for k in range(2): stick(f'chopstick{k}', (.215 + k * .008, -.12, .003), (.215 + k * .008, .12, .003), .0025, st, rt, 8)
    lathe('milk', [(0, 0), (.02, 0), (.02, .06), (0, .06)], (-.22, .08, 0), mat('LT_Milk', 0xf6f6ff, 0, .5), rt, 4)
    rbox('milk_roof', (.028, .028, .015), (-.22, .08, .068), mat('LT_MilkTop', 0x2a6ac8, 0, .5), rt, .002, 2, (0, 0, math.pi / 4))

# ================================================================ 7. exam papers & OMR
def exam_papers(rt):
    def _exam(im, d):
        W, H = im.size; f = ImageFont.truetype(CJKF, 34); fb = ImageFont.truetype(CJKF, 52); fs = ImageFont.truetype(CJKF, 26)
        d.rectangle([0, 0, W, H], fill=(250, 248, 240))
        d.text((W / 2 - 230, 40), '2027학년도 KURO 모의고사', font=fb, fill=(20, 20, 20))
        d.text((60, 120), '수학 영역  ·  제 2 교시', font=f, fill=(40, 40, 40)); d.line([(40, 175), (W - 40, 175)], fill=(30, 30, 30), width=3)
        d.line([(W / 2, 190), (W / 2, H - 40)], fill=(120, 120, 120), width=2)
        for c in range(2):
            for q in range(5):
                x0, y0 = 60 + c * W / 2, 210 + q * 260
                d.text((x0, y0), f'{q + 1 + c * 5}.', font=f, fill=(20, 20, 20))
                for l in range(4): d.line([(x0 + 50, y0 + 15 + l * 40), (x0 + W / 2 - 120 - (l * 37) % 90, y0 + 15 + l * 40)], fill=(90, 90, 90), width=4)
                for o in range(5): d.text((x0 + 50 + o * 80, y0 + 180), f'{"①②③④⑤"[o]}', font=fs, fill=(40, 40, 40))
                d.ellipse([x0 - 25, y0 - 25, x0 + 55, y0 + 55], outline=(220, 30, 30), width=6)
        d.text((W - 260, 60), '100', font=ImageFont.truetype(CJKF, 120), fill=(220, 30, 30))
        d.line([(W - 280, 200), (W - 60, 190)], fill=(220, 30, 30), width=7); d.line([(W - 270, 215), (W - 80, 205)], fill=(220, 30, 30), width=5)
    def _omr(im, d):
        W, H = im.size; f = ImageFont.truetype(CJKF, 26)
        d.rectangle([0, 0, W, H], fill=(252, 240, 244))
        d.rectangle([20, 20, W - 20, 120], outline=(220, 60, 110), width=4); d.text((40, 50), '답안지 (OMR)  KURO 고등학교', font=f, fill=(200, 40, 90))
        rnd = random.Random(3)
        for c in range(3):
            for r in range(20):
                x0, y0 = 40 + c * (W - 60) / 3, 150 + r * 42
                d.text((x0, y0), f'{c * 20 + r + 1:2d}', font=f, fill=(200, 40, 90)); pick = rnd.randrange(5)
                for o in range(5):
                    bx = x0 + 50 + o * 38
                    if o == pick: d.ellipse([bx, y0 + 4, bx + 22, y0 + 30], fill=(20, 20, 20))
                    else: d.ellipse([bx, y0 + 4, bx + 22, y0 + 30], outline=(220, 60, 110), width=2)
        for k in range(0, H, 40): d.rectangle([W - 18, k + 10, W - 4, k + 22], fill=(20, 20, 20))
    pm = mat('EX_Paper', 0xffffff, 0, .85, tex=_tex('hd_exam.jpg', (1240, 1600), _exam))
    om = mat('EX_OMR', 0xffffff, 0, .7, tex=_tex('hd_omr.jpg', (800, 1100), _omr))
    for k in range(3): plane_uv(f'paper_under{k}', .21, .27, (.03 * k - .02, .02 * k, .0005 + k * .0004), M_paper(), rt, (0, 0, .15 * k - .1))
    plane_uv('exam', .21, .27, (.0, .0, .002), pm, rt, (0, 0, -.05))
    plane_uv('omr', .15, .2, (.2, -.03, .002), om, rt, (0, 0, .25))
    cyl('pen_red', .005, .14, (-.15, .05, .006), mat('EX_Red', 0xd82a2a, 0, .3, coat=.6), rt, 16, rot=(-math.pi / 2, 0, .6))
    cyl('comp_pen', .0055, .14, (.15, -.16, .006), M_blackgloss(), rt, 6, rot=(-math.pi / 2, 0, -1.2))
    rbox('eraser', (.03, .05, .012), (-.13, -.12, .006), mat('EX_Eraser', 0xf6f6f2, 0, .8), rt, .003)
    rbox('erasersleeve', (.031, .03, .013), (-.13, -.127, .006), mat('EX_Sleeve', 0x2aa85a, 0, .5), rt, .002)
    rbox('watch_band', (.022, .2, .004), (.15, .16, .002), M_rubber(), rt, .002)
    cyl('watch_face', .02, .01, (.15, .16, .004), M_satin(), rt, 32); cyl('watch_glass', .017, .002, (.15, .16, .014), mat('EX_Dial', 0xf2f2f2, 0, .2), rt, 32)
    for k, a in enumerate((.3, 2.1)): rbox(f'hand{k}', (.0015, .012 - k * .003, .001), (.15 + math.sin(a) * .005, .16 + math.cos(a) * .005, .016), M_blackmatte(), rt, .0004, 1, (0, 0, -a))

# ================================================================ 8. study cubicle
def study_cubicle(rt):
    panel = mat('SC_Panel', 0x8a8478, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=1.5)
    rbox('desk', (.9, .6, .03), (0, 0, .73), M_oak(), rt, .006)
    for s in (-1, 1):
        rbox(f'side{s}', (.03, .62, .75), (s * .465, 0, .375), M_oak(), rt, .004)
        rbox(f'wing{s}', (.03, .62, .55), (s * .465, 0, 1.02), panel, rt, .01)
    rbox('backpanel', (.96, .03, .6), (0, .3, 1.04), panel, rt, .01)
    rbox('shelf', (.9, .26, .02), (0, .16, 1.15), M_oak(), rt, .004)
    rbox('shelf_lip', (.9, .02, .03), (0, .03, 1.14), M_oak(), rt, .004)
    cols = [0xc8282a, 0x1a4aa8, 0xf2c21a, 0x2a8a5a, 0x8a3ae8, 0xf28a1a, 0x1a1a1a, 0xf2f2f2]
    x = -.42
    for k, c in enumerate(cols * 2):
        t = random.Random(k).uniform(.02, .045); h = random.Random(k + 3).uniform(.2, .26)
        rbox(f'book{k}', (t, .2, h), (x + t / 2, .18, 1.16 + h / 2), mat(f'SC_Book{k % 8}', c, 0, .55), rt, .003)
        x += t + .002
        if x > .38: break
    # LED lamp under the shelf turns on
    rbox('lamp_bar', (.6, .05, .02), (0, .1, 1.125), M_satin(), rt, .006)
    led = rbox('lamp_led', (.56, .03, .004), (0, .1, 1.114), mat('SC_LED', 0xfff4e0, 0, .3, emit=0xfff4e0, emit_s=.01), rt, .001)
    glow = node('glow', rt, (0, .1, 1.11)); glow.scale = (.001, .001, .001)
    rbox('glow_plane', (.6, .06, .002), (0, 0, 0), M_glow('SC_LEDOn', 0xfff2d8, 12), glow, .001)
    # open workbook, laptop-free desk, timer, earplugs
    for s in (-1, 1):
        verts = [(0, -.13, 0), (s * .2, -.13, .008), (s * .2, .13, .008), (0, .13, 0)]
        plane = mesh_obj(f'page{s}', [(v[0], v[1], v[2] + .747) for v in verts], [(0, 1, 2, 3)], M_paper(), rt); subsurf(plane, 1)
    for k in range(12):
        s = -1 if k < 6 else 1; i = k % 6
        rbox(f'line{k}', (.15, .002, .0005), (s * .1, .1 - i * .035, .754), mat('SC_Ink', 0x3a3a5a, 0, .6), rt, .0002)
    cyl('highlighter', .007, .12, (.28, -.15, .752), mat('SC_HL', 0xf2f21a, 0, .3, coat=.5), rt, 16, rot=(-math.pi / 2, 0, 1.0))
    rbox('timer', (.07, .04, .07), (-.33, -.05, .78), mat('SC_Timer', 0xf6f6f2, 0, .3, coat=.6), rt, .015)
    rbox('timer_lcd', (.05, .002, .025), (-.33, -.071, .79), mat('SC_LCD', 0x1a1a1a, 0, .2, emit=0x2ae88a, emit_s=1.5), rt, .002)
    text_mesh('timer_txt', '50:00', .012, (-.33, -.073, .785), M_glow('SC_LCDTxt', 0x6affaa, 4), rt, .0003)
    sculpt('earplugs', [E((-.25, -.2, .75), 1, (.01, .01, .014)), E((-.23, -.19, .75), 1, (.01, .01, .014))], rt, mat('SC_Plug', 0xf28a1a, 0, .7), .002, uv=.02)
    rbox('sticky', (.06, .002, .06), (.2, .284, 1.0), mat('SC_Sticky', 0xf2e86a, 0, .7), rt, .001)
    text_mesh('sticky_txt', 'D-100', .013, (.2, .282, 1.0), mat('SC_Red', 0xd82a2a, 0, .5), rt, .0003)
    # chair
    ch = node('chair', rt, (0, -.55, 0))
    rbox('seat', (.42, .4, .06), (0, 0, .46), mat('SC_Seat', 0x1a1a1a, 0, .7, ntex='fabric_gray_nrm.jpg'), ch, .02)
    rbox('backrest', (.4, .05, .4), (0, -.2, .78), mat('SC_Mesh', 0x2a2a2a, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=2), ch, .03, 3, (-.1, 0, 0))
    stick('gas', (0, 0, .1), (0, 0, .43), .025, M_satin(), ch, 16)
    for k in range(5):
        a = 2 * math.pi * k / 5
        stick(f'arm{k}', (0, 0, .1), (math.cos(a) * .28, math.sin(a) * .28, .06), .015, M_blackmatte(), ch, 8)
        sphere(f'castor{k}', .028, (math.cos(a) * .28, math.sin(a) * .28, .028), M_blackmatte(), ch, 12, 8)
    D = 1.0
    clip(glow, 'lamp_on', 'scale', [(0, (.001, .001, .001)), (.3, (.001, .001, .001)), (.32, (1, 1, 1)), (.36, (.001, .001, .001)), (.4, (1, 1, 1)), (D, (1, 1, 1))])
    rest(1.0)

# ================================================================ 9. art easel
def art_easel(rt):
    wd = M_oak()
    for s in (-1, 1): stick(f'leg{s}', (s * .35, -.1, 0), (s * .06, .0, 1.75), .022, wd, rt, 10)
    stick('rear_leg', (0, .55, 0), (0, .02, 1.5), .02, wd, rt, 10)
    rbox('ledge', (.7, .08, .025), (0, -.12, .8), wd, rt, .006)
    rbox('top_clamp', (.12, .05, .06), (0, -.07, 1.6), wd, rt, .008)
    stick('mast', (0, -.05, .78), (0, -.04, 1.68), .015, wd, rt, 8)
    # canvas with a landscape painted in coloured strokes
    cv = node('canvas', rt, (0, -.1, 1.2), (-.08, 0, 0))
    rbox('canvas_frame', (.6, .03, .8), (0, 0, 0), mat('AE_Canvas', 0xf6f2e8, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.4), cv, .004)
    sky = mat('AE_Sky', 0x7ab8e8, 0, .7)
    rbox('sky', (.56, .002, .38), (0, -.016, .18), sky, cv, .002)
    rbox('sea', (.56, .002, .12), (0, -.016, -.07), mat('AE_Sea', 0x1a5aa8, 0, .6), cv, .002)
    rbox('sand', (.56, .002, .22), (0, -.016, -.26), mat('AE_Sand', 0xe8c88a, 0, .8), cv, .002)
    cyl('sun', .06, .002, (.15, -.018, .25), mat('AE_Sun', 0xf2a81a, 0, .6), cv, 32, rot=(math.pi / 2, 0, 0))
    for k in range(6):
        tube(f'cloud{k}', [Vector((-.2 + k * .03, -.018, .3 + .01 * math.sin(k))), Vector((-.17 + k * .03, -.018, .31))], .012, mat('AE_Cloud', 0xf6f6f6, 0, .8), cv, 6)
    stroke = node('stroke', cv, (-.25, -.019, -.08)); stroke.scale = (.001, 1, 1)
    tube('stroke_mesh', [Vector((0, 0, 0)), Vector((.2, 0, .015)), Vector((.4, 0, -.005)), Vector((.5, 0, .01))], .008, mat('AE_Foam', 0xf6f6ff, 0, .7), stroke, 6).scale = (1, .2, 1)
    # palette + brush
    pal = node('palette', rt, (.45, -.35, .0))
    sculpt('palette_board', [E((0, 0, .7), 1, (.14, .1, .006)), E((-.07, .03, .7), 1, (.025, .02, .01), neg=True)], pal, M_walnut(), .003, uv=.1)
    for k, c in enumerate((0xd82a2a, 0xf2c21a, 0x1a5aa8, 0x2a8a5a, 0xf6f6f6, 0x8a3ae8)):
        a = k * .5 + .3; blob(f'paint{k}', .012, (math.cos(a) * .09, math.sin(a) * .06, .707), mat(f'AE_Paint{k}', c, 0, .3, coat=.6), pal, k, .3, 2, (1, 1, .5))
    stick('stool', (.45, -.35, 0), (.45, -.35, .69), .02, wd, rt, 10)
    br = node('brush', rt, (-.25, -.3, 1.12))
    stick('brush_handle', (0, 0, 0), (0, .02, .25), .004, mat('AE_Handle', 0xc8282a, 0, .3, coat=.6), br, 8)
    cyl('ferrule', .0045, .025, (0, -.001, -.025), M_satin(), br, 12)
    sculpt('bristles', [E((0, 0, -.035), 1, (.004, .003, .014))], br, mat('AE_Foam', 0xf6f6ff, 0, .7), .0012, uv=.02)
    D = 2.0
    clip(stroke, 'paint', 'scale', [(0, (.001, 1, 1)), (.3, (.001, 1, 1)), (1.5, (1, 1, 1)), (D, (1, 1, 1))])
    clip(br, 'paint', 'location', [(0, (-.25, -.3, 1.12)), (.3, (-.25, -.18, 1.16)), (1.5, (.25, -.18, 1.17)), (D, (.3, -.3, 1.15))])
    rest(2.0)

# ================================================================ 10. school bus
def school_bus(rt):
    yel = mat('SB_Yellow', 0xf2b81a, .2, .25, coat=.8)
    blk = M_blackgloss(); glass = mat('SB_Glass', 0x1a2a3a, 0, .05, coat=1)
    secs = [(-3.1, .98, .35, 2.2), (-3.0, 1.0, .3, 2.45), (2.3, 1.0, .3, 2.45), (2.9, 1.0, .3, 2.3), (3.25, .98, .32, 1.85), (3.45, .96, .35, 1.2), (3.5, .92, .38, .95)]
    loft('body', secs, yel, rt, 32, .35)
    rbox('bumper_f', (2.0, .15, .2), (0, 3.52, .45), blk, rt, .03); rbox('bumper_r', (2.0, .12, .2), (0, -3.15, .45), blk, rt, .03)
    rbox('stripe_l', (.005, 5.8, .1), (-1.005, .1, 1.15), blk, rt, .002); rbox('stripe_r', (.005, 5.8, .1), (1.005, .1, 1.15), blk, rt, .002)
    for s in (-1, 1):
        for k in range(7):
            rbox(f'win{s}{k}', (.01, .62, .55), (s * 1.0, -2.6 + k * .72, 1.75), glass, rt, .03)
        rbox(f'mirror_arm{s}', (.25, .03, .03), (s * 1.12, 3.2, 1.6), blk, rt, .01)
        rbox(f'mirror{s}', (.05, .12, .3), (s * 1.25, 3.2, 1.5), blk, rt, .02)
    rbox('windshield', (1.85, .01, .75), (0, 3.18, 1.85), glass, rt, .05, 3, (-.35, 0, 0))
    rbox('rear_window', (1.6, .01, .6), (0, -3.11, 1.8), glass, rt, .04)
    for s in (-1, 1):
        sphere(f'headlight{s}', .1, (s * .7, 3.49, .85), M_glow('SB_Head', 0xfff8e8, 3), rt, 16, 10, (1, .3, 1))
        sphere(f'taillight{s}', .08, (s * .75, -3.12, .8), M_glow('SB_Tail', 0xff2a1a, 3), rt, 16, 10, (1, .3, 1))
        for z in (2.2, 2.0):
            sphere(f'roof_lamp{s}{z}', .06, (s * .6, 3.12 if z > 2.1 else -3.05, 2.25), M_glow('SB_Amber', 0xff8a1a, 4), rt, 12, 8, (1, .5, 1))
    cjk('sign_front', '어린이 보호차량', .16, (0, 3.21, 2.25), blk, rt, .004, (math.pi / 2 - .35, 0, math.pi))
    rbox('sign_board', (1.3, .02, .25), (0, 3.2, 2.26), mat('SB_White', 0xf6f6f2, 0, .4), rt, .01, 3, (-.35, 0, 0))
    cjk('side_txt', 'KURO 어린이집', .22, (1.012, 0, .85), blk, rt, .004, (math.pi / 2, 0, math.pi / 2))
    cjk('rear_txt', '어린이 보호차량', .18, (0, -3.13, 1.25), blk, rt, .004, (math.pi / 2, 0, 0))
    rbox('grille', (1.0, .02, .3), (0, 3.5, .75), blk, rt, .02)
    # folding door (right side, front) & stop-sign arm (left side)
    dr = node('door', rt, (1.0, 2.6, .35))
    rbox('door_panel', (.03, .5, 1.7), (0, -.25, .85), glass, dr, .02)
    rbox('door_frame', (.04, .52, .06), (0, -.25, .03), blk, dr, .01)
    sa = node('stop_arm', rt, (-1.02, 2.4, 1.4))
    pl = node('stop_pivot', sa, (0, 0, 0))
    cyl('stop_sign', .2, .02, (-.25, 0, 0), mat('SB_Stop', 0xd82a1a, 0, .4), pl, 8, rot=(0, math.pi / 2, 0))
    cjk('stop_txt', '정지', .12, (-.272, 0, -.04), mat('SB_White', 0xf6f6f2, 0, .4), pl, .002, (math.pi / 2, 0, -math.pi / 2))
    for s in (-1, 1):
        for y in (2.3, -1.9):
            simple_wheel(f'wheel{s}{y}', rt, (s * .95, y, .45), .45, .3, M_satin(), 8)
    for s in (-1, 1): rbox(f'arch{s}', (.04, 1.1, .1), (s * 1.0, 2.3, .95), blk, rt, .02); rbox(f'archr{s}', (.04, 1.1, .1), (s * 1.0, -1.9, .95), blk, rt, .02)
    D = 2.5
    clip(dr, 'arrive', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.1, (0, 0, -1.4)), (D, (0, 0, -1.4))])
    clip(pl, 'arrive', 'rotation_euler', [(0, (0, 0, math.pi / 2 * 0)), (.4, (0, 0, 0)), (.9, (0, 0, 0)), (D, (0, 0, 0))])
    clip(sa, 'arrive', 'rotation_euler', [(0, (0, 0, -math.pi / 2)), (.3, (0, 0, -math.pi / 2)), (.9, (0, 0, 0)), (D, (0, 0, 0))])
    for k in range(0):
        pass
    rest(2.5)

# ================================================================ 11. upright piano
def upright_piano(rt):
    body = mat('UP_Black', 0x0a0a0c, 0, .08, coat=1)
    rbox('case_back', (1.5, .3, 1.25), (0, .15, .625), body, rt, .01)
    for s in (-1, 1):
        rbox(f'cheek{s}', (.06, .62, 1.25), (s * .75, 0, .625), body, rt, .012)
        rbox(f'leg{s}', (.06, .08, .6), (s * .7, -.27, .3), body, rt, .01)
        sphere(f'castor{s}', .025, (s * .7, -.27, .02), M_brass(), rt, 12, 8)
    rbox('keybed', (1.44, .34, .06), (0, -.1, .7), body, rt, .006)
    rbox('top', (1.56, .38, .03), (0, .08, 1.265), body, rt, .01)
    rbox('upper_panel', (1.44, .03, .48), (0, -.02, .98), body, rt, .01)
    rbox('lower_panel', (1.44, .03, .55), (0, .02, .33), body, rt, .01)
    rbox('music_shelf', (1.0, .1, .015), (0, -.05, 1.02), body, rt, .004, 3, (-.3, 0, 0))
    plane_uv('sheet', .42, .3, (0, -.07, 1.18), M_paper(), rt, (math.pi / 2 - .3, 0, 0))
    for k in range(5): rbox(f'staff{k}', (.38, .001, .0012), (0, -.074 + k * .0035, 1.13 + k * .011), M_blackmatte(), rt, .0003, 1, (-.3, 0, 0))
    text_mesh('brand', 'KURO', .04, (0, -.037, .85), M_gold(), rt, .0006)
    for s in (-1, 1): stick(f'pedal{s}', (s * .08 - .0, -.25, .05), (s * .08, -.35, .045), .012, M_brass(), rt, 8)
    stick('pedal_mid', (0, -.25, .05), (0, -.35, .045), .012, M_brass(), rt, 8)
    wk = mat('UP_Ivory', 0xf8f6ee, 0, .2, coat=.6)
    keys = []
    N = 52; kw = 1.36 / N
    for i in range(N):
        x = -.68 + kw * (i + .5)
        kn = node(f'key{i}', rt, (x, .05, .73))
        rbox(f'wkey{i}', (kw - .0015, .15, .02), (0, -.075 - .0, 0), wk, kn, .002)
        keys.append(kn)
        if i % 7 not in (2, 6) and i < N - 1:
            bn = node(f'bkey{i}', rt, (x + kw / 2, .05, .745))
            rbox(f'bkey_m{i}', (kw * .55, .09, .022), (0, -.045, 0), body, bn, .002)
    # fallboard (key lid) opens
    fb = node('fallboard', rt, (0, -.0, .78))
    rbox('fallboard_panel', (1.42, .18, .015), (0, -.09, 0), body, fb, .004)
    stool = node('bench', rt, (0, -.75, 0))
    rbox('bench_top', (.8, .35, .07), (0, 0, .5), mat('UP_Cushion', 0x1a1a1a, 0, .6, ntex='leather_black_nrm.jpg'), stool, .025)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'bench_leg{sx}{sy}', (sx * .35, sy * .14, 0), (sx * .35, sy * .14, .47), .02, body, stool, 8)
    D = 2.4
    clip(fb, 'play', 'rotation_euler', [(0, (0, 0, 0)), (.2, (0, 0, 0)), (.7, (-1.75, 0, 0)), (D, (-1.75, 0, 0))])
    seq = [24, 26, 28, 24, 28, 31, 33, 31]
    for j, i in enumerate(seq):
        t = .8 + j * .18
        clip(keys[i], 'play', 'rotation_euler', [(0, (0, 0, 0)), (t, (0, 0, 0)), (t + .05, (-.06, 0, 0)), (t + .16, (0, 0, 0)), (D, (0, 0, 0))])
    rest(2.4)

# ================================================================ 12. sewing machine
def sewing_machine(rt):
    body = mat('SW_Cream', 0xf2ece0, 0, .25, coat=.6)
    accent = mat('SW_Teal', 0x2a9a9a, 0, .3, coat=.6)
    rbox('base', (.42, .18, .07), (0, 0, .035), body, rt, .02)
    rbox('free_arm', (.25, .1, .05), (-.08, -.02, .095), body, rt, .02)
    rbox('pillar', (.1, .14, .22), (.15, 0, .18), body, rt, .03)
    rbox('arm', (.38, .13, .09), (.0, 0, .32), body, rt, .035)
    rbox('head', (.08, .13, .16), (-.17, 0, .245), body, rt, .025)
    rbox('accent_band', (.3, .002, .03), (.0, -.066, .33), accent, rt, .001)
    rbox('panel', (.1, .003, .06), (.13, -.071, .22), mat('SW_LCD', 0x1a1a1a, 0, .2, coat=.5), rt, .005)
    for k in range(4): cyl(f'button{k}', .007, .004, (.1 + k * .018, -.073, .2), accent, rt, 16, rot=(math.pi / 2, 0, 0))
    cyl('dial', .03, .015, (.06, -.065, .3), accent, rt, 24, rot=(math.pi / 2, 0, 0))
    text_mesh('brand', 'KURO', .02, (-.02, -.067, .345), accent, rt, .0004)
    rbox('needle_plate', (.08, .07, .003), (-.17, 0, .1215), M_satin(), rt, .002)
    # handwheel
    hw = node('handwheel', rt, (.2, 0, .32))
    cyl('handwheel_m', .05, .03, (0, 0, 0), accent, hw, 32, rot=(0, math.pi / 2, 0))
    for k in range(12): rbox(f'grip{k}', (.03, .004, .006), (.015, math.cos(k * .52) * .05, math.sin(k * .52) * .05), body, hw, .001, 1, (k * .52, 0, 0))
    # needle bar + presser foot
    nb = node('needle_bar', rt, (-.17, -.02, .2))
    stick('bar', (0, 0, 0), (0, 0, .05), .004, M_chrome(), nb, 8)
    stick('needle', (0, 0, 0), (0, 0, -.06), .0012, M_chrome(), nb, 6)
    rbox('foot', (.02, .03, .005), (-.17, -.02, .127), M_satin(), rt, .001)
    stick('foot_bar', (-.17, .0, .2), (-.17, -.01, .13), .003, M_chrome(), rt, 6)
    # spool + thread to needle
    lathe('spool', [(.004, 0), (.014, 0), (.014, .004), (.011, .006), (.011, .036), (.014, .038), (.014, .042), (.004, .042)], (.05, .02, .365), mat('SW_Spool', 0xd82a5a, 0, .6), rt, 24)
    stick('spool_pin', (.05, .02, .365), (.05, .02, .42), .002, M_chrome(), rt, 6)
    tube('thread', [Vector((.05, .006, .39)), Vector((-.05, -.06, .37)), Vector((-.17, -.06, .3)), Vector((-.17, -.025, .2))], .0006, mat('SW_Thread', 0xd82a5a, 0, .6), rt, 4)
    # fabric being sewn with a stitch line growing
    fab = node('fabric', rt, (-.17, 0, .1245))
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=20, y_segments=20, size=.14)
    for v in bm.verts: v.co.z = .003 * math.sin(v.co.x * 40) * math.cos(v.co.y * 25)
    f = from_bm('fabric_mesh', bm, mat('SW_Fabric', 0xffffff, 0, .8, tex='fabric_red_col.jpg', ntex='fabric_red_nrm.jpg', double=True), fab); shade(f, True, 0); uv_box(f, .1)
    sl = node('stitch', fab, (0, -.02, .004)); sl.scale = (1, .001, 1)
    for k in range(14): rbox(f'stitch{k}', (.002, .006, .001), (0, k * .01, 0), mat('SW_Thread', 0xd82a5a, 0, .6), sl, .0004)
    rbox('scissors_blade', (.1, .012, .003), (.12, -.15, .0015), M_chrome(), rt, .001, 1, (0, 0, .3))
    torus('scissors_ring', .015, .004, (.05, -.17, .004), mat('SW_Orange', 0xf28a1a, 0, .4), rt, 20, 6)
    torus('scissors_ring2', .015, .004, (.06, -.2, .004), mat('SW_Orange', 0xf28a1a, 0, .4), rt, 20, 6)
    D = 1.2
    keys = []
    for i in range(25):
        t = i * .05; keys.append((t, (-.17, -.02, .2 - .03 * (.5 - .5 * math.cos(t * 2 * math.pi * 4)))))
    clip(nb, 'sew', 'location', keys)
    spin_keys(hw, 0, 0, 4.8, -1) if False else clip(hw, 'sew', 'rotation_euler', [(0, (0, 0, 0)), (D, (-math.pi * 2 * 4.8, 0, 0))], linear=True)
    clip(fab, 'sew', 'location', [(0, (-.17, 0, .1245)), (D, (-.17, .12, .1245))], linear=True)
    clip(sl, 'sew', 'scale', [(0, (1, .001, 1)), (D, (1, 1, 1))], linear=True)
    rest(.6)

for _k in ('school_lockers', 'class_blackboard', 'anatomy_skeleton', 'lab_bench', 'pencil_case', 'lunch_tray', 'exam_papers', 'study_cubicle',
           'art_easel', 'school_bus', 'upright_piano', 'sewing_machine'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {'ka_school_lockers': school_lockers, 'ka_class_blackboard': class_blackboard, 'ka_anatomy_skeleton': anatomy_skeleton, 'ka_lab_bench': lab_bench,
          'ka_pencil_case': pencil_case, 'ka_lunch_tray': lunch_tray, 'ka_exam_papers': exam_papers, 'ka_study_cubicle': study_cubicle,
          'ka_art_easel': art_easel, 'ka_school_bus': school_bus, 'ka_upright_piano': upright_piano, 'ka_sewing_machine': sewing_machine}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
