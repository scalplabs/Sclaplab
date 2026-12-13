"""Batch 4: outdoor / street / vehicles.  run: python3 a_outdoor.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, noise

def M_iron(): return mat('CastIron', 0x1e1f22, .6, .5)
def M_steel(): return mat('Steel', 0xb8bcc2, 1, .25)
def M_pine(): return mat('Pine', 0xffffff, 0, .6, tex='wood_pine_col.jpg', rtex='wood_pine_rgh.jpg', ntex='wood_pine_nrm.jpg', nstr=.5)
def M_oak(): return mat('Oak', 0xffffff, 0, .5, tex='wood_oak_col.jpg', rtex='wood_oak_rgh.jpg', ntex='wood_oak_nrm.jpg', nstr=.5)
def M_rubber(): return mat('Rubber', 0x141416, 0, .8)
def M_glass(): return mat('Glass', 0xf4f8f8, 0, .03, transm=1.0, ior=1.5)

def wheel_spin(ob, axis, turns, secs, name='drive', base=(0, 0, 0)):
    i = 'xyz'.index(axis)
    e = list(base); e2 = list(base); e2[i] += -2 * math.pi * turns
    clip(ob, name, 'rotation_euler', [(0, tuple(e)), (secs, tuple(e2))], linear=True)

# ------------------------------------------------------------ victorian street lamp
def street_lamp(rt):
    I = M_iron()
    lathe('post', [(0, 0), (.17, 0), (.17, .05), (.14, .08), (.12, .30), (.09, .34), (.085, .45), (.06, .5), (.055, 2.6), (.07, 2.65), (.07, 2.7), (.05, 2.75), (.05, 2.95), (.09, 2.98), (0, 3.0)], m=I, parent=rt, n=40, angle=30)
    for k in range(8):
        a = k * math.pi / 4
        o = box(f'fin{k}', (.012, .10, .30), (math.cos(a) * .12, math.sin(a) * .12, .2), I, rt, bev=.004, rot=(0, 0, a + math.pi / 2))
    # lantern head
    z0 = 3.0
    hd = lathe('head_base', [(0, z0), (.10, z0), (.14, z0 + .04), (.16, z0 + .06), (0, z0 + .06)], m=I, parent=rt, n=4)
    hd.rotation_euler = (0, 0, math.pi / 4)
    gl = lathe('glass', [(.13, z0 + .06), (.19, z0 + .42), (0, z0 + .42)], m=mat('LampGlass', 0xfff6e0, 0, .05, transm=.85, ior=1.5), parent=rt, n=4, smooth=False, close_bot=False)
    gl.rotation_euler = (0, 0, math.pi / 4)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        tube(f'mullion{k}', [Vector((math.cos(a) * .135 * 1.41, math.sin(a) * .135 * 1.41, z0 + .06)), Vector((math.cos(a) * .195 * 1.41, math.sin(a) * .195 * 1.41, z0 + .42))], .008, I, rt, 8)
    cap = lathe('cap', [(0, z0 + .42), (.26, z0 + .42), (.27, z0 + .45), (.12, z0 + .60), (.05, z0 + .65), (.03, z0 + .72), (.05, z0 + .76), (0, z0 + .8)], m=I, parent=rt, n=4, smooth=False)
    cap.rotation_euler = (0, 0, math.pi / 4)
    lathe('bulb', [(0, z0 + .10), (.035, z0 + .13), (.06, z0 + .20), (.05, z0 + .26), (0, z0 + .30)], m=mat('Bulb', 0xfff3d6, 0, .2, emit=0xffc878, emit_s=8), parent=rt, n=24)
    for s in (-1, 1):
        tube(f'scroll{s}', [Vector((s * .05, 0, 2.62))] + [Vector((s * (.05 + .14 * t), 0, 2.62 + .25 * t - .1 * t * t + .04 * math.sin(t * 6))) for t in [k / 12 for k in range(1, 13)]], .012, I, rt, 8)

# ------------------------------------------------------------ park bench
def park_bench(rt):
    I = M_iron(); Wd = M_oak()
    L = 1.6
    side = [(-.26, 0), (-.20, 0), (-.18, .38), (.18, .38), (.22, 0), (.28, 0), (.26, .44), (.30, .46), (.33, .9), (.28, .9), (.24, .48), (-.24, .46), (-.27, .62), (-.30, .62), (-.30, .58)]
    side = [(-.26, 0), (-.20, 0), (-.16, .36), (.20, .36), (.22, 0), (.28, 0), (.27, .42), (.34, .88), (.29, .9), (.22, .46), (-.26, .46), (-.30, .66), (-.33, .64), (-.30, .44)]
    for s in (-1, 1):
        f = extrude_shape(f'side{s}', side, .05, I, rt, bev=.006)
        f.rotation_euler = (0, 0, math.pi / 2); f.location = (s * (L / 2 - .12), 0, 0)
        # arm rest
        tube(f'arm{s}', [Vector((s * (L / 2 - .12), -.28, .44)), Vector((s * (L / 2 - .12), -.30, .62)), Vector((s * (L / 2 - .12), -.10, .66)), Vector((s * (L / 2 - .12), .18, .62))], .018, I, rt, 10)
    for i in range(5):
        y = -.22 + i * .1
        o = box(f'seat{i}', (L, .085, .035), (0, y, .48), Wd, rt, bev=.006); uv_box(o, .8)
    for i in range(3):
        t = .55 + i * .12
        o = box(f'back{i}', (L, .085, .03), (0, .26 + i * .035, t + .07), Wd, rt, bev=.006, rot=(-.32, 0, 0)); uv_box(o, .8)
    box('rail', (L - .3, .04, .04), (0, 0, .34), I, rt, bev=.005)

# ------------------------------------------------------------ traffic cone
def traffic_cone(rt):
    O = mat('ConeOrange', 0xf05a1a, 0, .45); W = mat('Reflective', 0xf4f4f4, .2, .2); K = M_rubber()
    b = box('base', (.38, .38, .03), (0, 0, .015), K, rt, bev=.01)
    prof = [(.15, .03), (.15, .04), (.14, .06)]
    bands = [(.25, .33), (.45, .52)]
    z = .06
    for (b0, b1) in [(.06, .25), (.25, .33), (.33, .45), (.45, .52), (.52, .70)]:
        r0 = .14 - (b0 - .06) / .64 * .12; r1 = .14 - (b1 - .06) / .64 * .12
        m = W if (b0, b1) in bands else O
        lathe(f'cone_{b0}', [(r0 + .001, b0), (r1 + .001, b1)] + ([(0, b1)] if b1 > .69 else []), m=m, parent=rt, n=48, close_bot=False, close_top=b1 > .69)
    lathe('rim', [(.15, .03), (.15, .045), (.14, .06), (0, .06)], m=O, parent=rt, n=48)

# ------------------------------------------------------------ signpost with three blank arrow boards
def signpost(rt):
    Wd = M_pine()
    p = box('post', (.09, .09, 2.3), (0, 0, 1.15), Wd, rt, bev=.008); uv_box(p, .8)
    lathe('post_cap', [(0, 2.3), (.07, 2.3), (0, 2.38)], m=Wd, parent=rt, n=4).rotation_euler = (0, 0, math.pi / 4)
    for i, (z, ang, L) in enumerate([(2.05, .2, .8), (1.78, 2.8, .7), (1.52, -.5, .75)]):
        sm = mat(f'Sign{i}', 0xf0e6cf, 0, .7)
        sh = [(0, -.09), (L - .14, -.09), (L, 0), (L - .14, .09), (0, .09)]
        g = bpy.data.objects.new(f'sign{i}', None); link(g, rt); g.location = (0, 0, z); g.rotation_euler = (0, 0, ang)
        board = extrude_shape(f'board{i}', [(x + .05, zz) for x, zz in sh], .03, Wd, g, bev=.004); uv_box(board, .8)
        face = mesh_obj(f'face{i}', [(.06, -.0155, -.075), (L - .07, -.0155, -.075), (L - .07, -.0155, .075), (.06, -.0155, .075)], [(0, 1, 2, 3)], sm, g)
        uv_plane(face, 'y')
        face2 = mesh_obj(f'faceb{i}', [(.06, .0155, -.075), (.06, .0155, .075), (L - .07, .0155, .075), (L - .07, .0155, -.075)], [(0, 1, 2, 3)], sm, g)
        uv_plane(face2, 'y')

# ------------------------------------------------------------ wooden crate
def crate(rt):
    Wd = M_pine(); dark = mat('PineDark', 0xa0805a, 0, .65, tex='wood_pine_col.jpg', ntex='wood_pine_nrm.jpg')
    S = .6; t = .02
    parts = []
    # slats on 4 sides
    for side in range(4):
        a = side * math.pi / 2
        for k in range(4):
            z = .04 + k * .14
            o = box(f's{side}{k}', (S - .02, t, .12), (0, -S / 2 + t / 2, z + .06), Wd, rt, bev=.003)
            o.location = Vector((math.sin(a) * (S / 2 - t / 2), -math.cos(a) * (S / 2 - t / 2), z + .06)); o.rotation_euler = (0, 0, a); uv_box(o, .7)
    for k in range(4):
        o = box(f'top{k}', (S - .02, .13, t), (0, -.21 + k * .14, S - t / 2), Wd, rt, bev=.003); uv_box(o, .7)
    # corner posts and diagonal braces
    for sx in (-1, 1):
        for sy in (-1, 1):
            o = box(f'post{sx}{sy}', (.05, .05, S), (sx * (S / 2 - .005), sy * (S / 2 - .005), S / 2), dark, rt, bev=.004); uv_box(o, .7)
    for side in range(4):
        a = side * math.pi / 2
        o = box(f'brace{side}', (S * 1.25, .022, .07), (0, 0, S / 2), dark, rt, bev=.003)
        o.rotation_euler = (0, -.82 if side % 2 else .82, 0)
        o2 = bpy.data.objects.new(f'bg{side}', None); link(o2, rt); o2.rotation_euler = (0, 0, a); o.parent = o2
        o.location = (0, -S / 2 - .012, S / 2); uv_box(o, .7)

# ------------------------------------------------------------ camping lantern (flame flickers, handle swings)
def lantern(rt):
    G = mat('LanternGreen', 0x24402e, .4, .4); S = M_steel()
    lathe('base', [(0, 0), (.075, 0), (.08, .01), (.08, .05), (.07, .06), (.05, .065), (0, .065)], m=G, parent=rt, n=48)
    lathe('glass', [(.045, .065), (.058, .09), (.062, .13), (.056, .17), (.04, .19)], m=M_glass(), parent=rt, n=48, close_top=False, close_bot=False)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        tube(f'guard{k}', [Vector((math.cos(a) * .05, math.sin(a) * .05, .065)), Vector((math.cos(a) * .068, math.sin(a) * .068, .13)), Vector((math.cos(a) * .045, math.sin(a) * .045, .195))], .0025, G, rt, 6)
    lathe('top', [(0, .19), (.06, .19), (.07, .2), (.05, .225), (.025, .235), (.02, .25), (0, .25)], m=G, parent=rt, n=48)
    cyl('burner', .012, .02, (0, 0, .065), S, rt, 16)
    fl = lathe('flame', [(0, .085), (.006, .09), (.009, .1), (.007, .115), (0, .13)], m=mat('Flame', 0xffc061, 0, .5, emit=0xffb347, emit_s=12), parent=rt, n=16)
    set_origin(fl, .085)
    random.seed(6)
    ks = [(i / 15, (1 + random.uniform(-.12, .12), 1 + random.uniform(-.12, .12), 1 + random.uniform(-.15, .1))) for i in range(30)] + [(2, (1, 1, 1))]; ks[0] = (0, (1, 1, 1))
    clip(fl, 'flicker', 'scale', ks)
    hd = bpy.data.objects.new('handle', None); link(hd, rt); hd.location = (0, 0, .235)
    tube('bail', [Vector((-.06, 0, 0))] + [Vector((-.06 * math.cos(t * math.pi), 0, .09 * math.sin(t * math.pi))) for t in [k / 20 for k in range(1, 20)]] + [Vector((.06, 0, 0))], .0028, S, hd, 8)
    clip(hd, 'swing', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, .5, 0)), (1.0, (0, 0, 0)), (1.5, (0, -.5, 0)), (2.0, (0, 0, 0))])

# ------------------------------------------------------------ fire hydrant
def fire_hydrant(rt):
    R = mat('HydrantRed', 0xffffff, .3, .45, tex='paint_black_col.jpg') if False else mat('HydrantRed', 0xc4231c, .2, .4, coat=.6)
    Y = mat('HydrantCap', 0xd9b23a, .3, .4)
    lathe('body', [(0, 0), (.16, 0), (.16, .04), (.13, .06), (.12, .08), (.11, .1), (.105, .55), (.13, .57), (.13, .6), (.11, .62), (.09, .66), (.06, .7), (0, .72)], m=R, parent=rt, n=48)
    lathe('nut', [(0, .70), (.03, .7), (.03, .76), (0, .76)], m=Y, parent=rt, n=5, smooth=False)
    for k in range(8):
        a = k * math.pi / 4
        sphere(f'bolt{k}', .012, (math.cos(a) * .14, math.sin(a) * .14, .06), Y, rt, 12, 6)
    for s, r in ((-1, .045), (1, .045), (0, .06)):
        g = bpy.data.objects.new(f'nozzle{s}', None); link(g, rt); g.location = (0, 0, .42 if s else .36)
        if s: g.rotation_euler = (0, 0, s * math.pi / 2 + math.pi / 2 * 0)
        n = lathe(f'noz{s}', [(r, 0), (r, .06), (r + .012, .065), (r + .012, .09), (r * .9, .1), (0, .1)], m=Y if s == 0 else R, parent=g, n=6 if s == 0 else 32, smooth=s != 0)
        n.location = (0, 0, 0)
        if s == 0: n.rotation_euler = (math.pi / 2, 0, 0); n.location = (0, -.09, 0)
        else: n.rotation_euler = (0, math.pi / 2 * s, 0); n.location = (s * .09, 0, 0)

# ------------------------------------------------------------ bicycle (wheels + crank turn in 'ride')
def bicycle(rt):
    F = mat('BikeFrame', 0x15aba4, .4, .3, coat=.8); S = M_steel(); K = M_rubber()
    R = .34; wb = 1.04
    def wheel(name, y):
        g = bpy.data.objects.new(name, None); link(g, rt); g.location = (0, y, R)
        t = torus(name + '_tire', R - .018, .018, (0, 0, 0), K, g, 72, 12, rot=(0, math.pi / 2, 0))
        torus(name + '_rim', R - .036, .006, (0, 0, 0), S, g, 72, 8, rot=(0, math.pi / 2, 0))
        cyl(name + '_hub', .02, .08, (-.04, 0, 0), S, g, 16, rot=(0, math.pi / 2, 0))
        sp = []
        for k in range(24):
            a = 2 * math.pi * k / 24; side = .035 if k % 2 else -.035
            sp.append(tube(f'{name}_sp{k}', [Vector((side, 0, 0)), Vector((0, math.cos(a) * (R - .04), math.sin(a) * (R - .04)))], .0012, S, g, 4, caps=False))
        join(name + '_spokes', sp, g)
        wheel_spin(g, 'x', 3, 2, 'ride')
        return g
    wheel('wheel_front', -wb / 2); wheel('wheel_rear', wb / 2)
    bb = Vector((0, .10, .30)); st = Vector((0, .22, .86)); ht0 = Vector((0, -.38, .64)); ht1 = Vector((0, -.42, .80))
    for nm, a, b, r in [('down', bb, ht0, .018), ('top', st - Vector((0, 0, .04)), ht1 - Vector((0, 0, .02)), .016), ('seat', bb, st, .017), ('head', ht0 - Vector((0, -.02, .05)), ht1 + Vector((0, -.01, .03)), .02)]:
        tube(nm + '_tube', [a, b], r, F, rt, 12)
    for s in (-1, 1):
        tube(f'chainstay{s}', [bb + Vector((s * .02, 0, 0)), Vector((s * .05, wb / 2, R))], .009, F, rt, 8)
        tube(f'seatstay{s}', [st + Vector((s * .015, 0, -.06)), Vector((s * .05, wb / 2, R))], .008, F, rt, 8)
        tube(f'fork{s}', [ht0 + Vector((s * .02, 0, -.03)), Vector((s * .045, -wb / 2 + .02, R + .08)), Vector((s * .045, -wb / 2, R))], .011, F, rt, 8)
    tube('stem', [ht1 + Vector((0, -.01, .03)), Vector((0, -.46, .92))], .012, S, rt, 10)
    tube('bars', [Vector((-.24, -.40, .93)), Vector((-.1, -.47, .92)), Vector((.1, -.47, .92)), Vector((.24, -.40, .93))], .011, S, rt, 10)
    for s in (-1, 1): tube(f'grip{s}', [Vector((s * .17, -.43, .93)), Vector((s * .25, -.39, .93))], .016, K, rt, 10)
    tube('seatpost', [st, st + Vector((0, .02, .1))], .012, S, rt, 10)
    sd = sphere('saddle', .06, st + Vector((0, .02, .12)), mat('Saddle', 0x1c1a1a, 0, .5), rt, 24, 12, (1, 2.2, .35))
    torus('chainring', .09, .006, (.05, bb.y, bb.z), S, rt, 48, 8, rot=(0, math.pi / 2, 0))
    tube('chain_top', [Vector((.05, bb.y, bb.z + .09)), Vector((.05, wb / 2, R + .04))], .004, mat('Chain', 0x3a3b3e, .9, .4), rt, 6)
    tube('chain_bot', [Vector((.05, bb.y, bb.z - .09)), Vector((.05, wb / 2, R - .04))], .004, mat('Chain', 0x3a3b3e, .9, .4), rt, 6)
    cr = bpy.data.objects.new('crank', None); link(cr, rt); cr.location = bb
    for s in (-1, 1):
        tube(f'arm{s}', [Vector((s * .065, 0, 0)), Vector((s * .065, s * .17 * 0 + .0, -s * .17))], .009, S, cr, 8)
        box(f'pedal{s}', (.09, .05, .015), (s * .11, 0, -s * .17), K, cr, bev=.004)
    wheel_spin(cr, 'x', 1.5, 2, 'ride')

# ------------------------------------------------------------ stylized compact car (wheels turn in 'drive')
def car(rt):
    P = mat('CarPaint', 0xdfe2e5, .5, .25, coat=1.0); Gw = mat('CarGlass', 0x1a2026, 0, .04, coat=1); K = M_rubber()
    Ch = mat('Chrome', 0xe8eaee, 1, .1); Tr = mat('Trim', 0x202125, 0, .5)
    L, W = 3.9, 1.74
    body = box('body', (W, L, .62), (0, 0, .62), P, rt, bev=.14, seg=6)
    # cabin: tapered (greenhouse), dark glass, roof in paint
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=Vector((W - .12, 2.1, .52)), verts=bm.verts)
    for v in bm.verts:
        if v.co.z > 0:
            v.co.x *= .80
            v.co.y = v.co.y * .62 + (.12 if v.co.y > 0 else .05)
    cab = from_bm('cabin', bm, Gw, rt); cab.location = (0, .15, 1.17); bevel(cab, .08, 4)
    roof = box('roof', (W * .80 - .1, 1.25, .05), (0, .22, 1.43), P, rt, bev=.04, seg=4)
    for s in (-1, 1):
        box(f'pillar_b{s}', (.04, .1, .5), (s * (W / 2 - .17), .05, 1.18), P, rt, bev=.015, rot=(0, s * -.24, 0))
        box(f'doorline{s}', (.004, .004, .5), (s * (W / 2 + .001), -.05, .66), Tr, rt)
        box(f'handle{s}', (.012, .14, .03), (s * (W / 2 + .004), .1, .82), Ch, rt, bev=.006)
        mi = box(f'mirror{s}', (.14, .06, .08), (s * (W / 2 + .05), -.62, 1.0), P, rt, bev=.02)
        box(f'skirt{s}', (.02, L - 1.6, .08), (s * (W / 2 - .002), 0, .36), Tr, rt, bev=.01)
    for s in (-1, 1):
        hl = sphere(f'headlight{s}', .1, (s * .58, -L / 2 + .06, .75), mat('Headlight', 0xffffff, 0, .05, emit=0xfff2dd, emit_s=0), rt, 24, 12, (1.4, .35, .7))
        tl = box(f'taillight{s}', (.32, .03, .1), (s * .6, L / 2 - .005, .8), mat('Taillight', 0x9a0c12, 0, .2, emit=0xff1a1a, emit_s=0), rt, bev=.02)
    box('grille', (.8, .03, .16), (0, -L / 2 + .02, .55), Tr, rt, bev=.03)
    for s in (-1, 1):
        box(f'bumper{s}', (W - .02, .12, .16), (0, s * (L / 2 - .02), .42), Tr if True else P, rt, bev=.06, seg=4)
    box('plate', (.42, .01, .11), (0, -L / 2 - .045, .42), mat('Plate', 0xf2f2f2, 0, .5), rt, bev=.005)
    Rw = .33
    for nm, x, y in (('wheel_fl', -1, -1.25), ('wheel_fr', 1, -1.25), ('wheel_rl', -1, 1.25), ('wheel_rr', 1, 1.25)):
        g = bpy.data.objects.new(nm, None); link(g, rt); g.location = (x * (W / 2 - .1), y, Rw)
        tire = lathe(nm + '_tire', [(.20, -.10), (.30, -.10), (.33, -.07), (.33, .07), (.30, .10), (.20, .10)], m=K, parent=g, n=48, close_top=False, close_bot=False)
        tire.rotation_euler = (0, math.pi / 2, 0)
        rim = lathe(nm + '_rim', [(0, .085 * x * 0 + .0), (.21, 0), (.21, .02), (.06, .06), (0, .065)], m=Ch, parent=g, n=10, smooth=False)
        rim.rotation_euler = (0, x * math.pi / 2, 0)
        rim.location = (x * .03, 0, 0)
        wheel_spin(g, 'x', 3, 2, 'drive')
    # dark wheel arches
    for x in (-1, 1):
        for y in (-1.25, 1.25):
            t = torus(f'arch{x}{y}', .38, .05, (x * (W / 2 - .02), y, Rw), Tr, rt, 36, 8, rot=(0, math.pi / 2, 0), arc=math.pi, a0=0)

# ------------------------------------------------------------ stylized deciduous tree (canopy sways)
def tree(rt):
    bark = mat('Bark', 0x5a4130, 0, .9, tex='wood_dark_col.jpg', ntex='wood_dark_nrm.jpg', nstr=1.2)
    leaf = mat('Leaves', 0x4f8a3a, 0, .75); leaf2 = mat('Leaves2', 0x3d7232, 0, .75)
    random.seed(5)
    trunk = [Vector((0, 0, 0)), Vector((.02, 0, .8)), Vector((-.03, .02, 1.6)), Vector((.0, .0, 2.2))]
    tr = lathe('trunk', [(.20, 0), (.16, .15), (.13, .6), (.11, 1.6), (.07, 2.4), (0, 2.5)], m=bark, parent=rt, n=20, angle=40)
    uv_cyl(tr, .6, .8)
    can = bpy.data.objects.new('canopy', None); link(can, rt); can.location = (0, 0, 1.4)
    for k in range(6):
        a = random.uniform(0, 6.28); h = random.uniform(.2, .8)
        tip = Vector((math.cos(a) * random.uniform(.6, 1.0), math.sin(a) * random.uniform(.6, 1.0), h + .6))
        tube(f'branch{k}', [Vector((0, 0, h)), Vector((0, 0, h)) * .5 + tip * .5 + Vector((0, 0, .15)), tip], .045, bark, can, 8)
    for k in range(11):
        a = random.uniform(0, 6.28); r = random.uniform(.2, 1.0); z = random.uniform(.9, 2.1) - r * .3
        crumple(f'leaf{k}', random.uniform(.55, .85), (math.cos(a) * r, math.sin(a) * r, z), leaf if k % 3 else leaf2, can, k * 5, 3, .18)
    clip(can, 'sway', 'rotation_euler', [(0, (0, 0, 0)), (1.5, (.035, .02, 0)), (3, (0, 0, 0)), (4.5, (-.03, -.02, 0)), (6, (0, 0, 0))])

# ------------------------------------------------------------ supermarket cart (casters roll)
def shopping_cart(rt):
    S = mat('CartWire', 0xc8ccd2, 1, .3); Rd = mat('CartRed', 0xc8202a, 0, .4); K = M_rubber()
    # basket corners (bottom narrower, front lower)
    b = [Vector(p) for p in [(-.24, -.40, .45), (.24, -.40, .45), (.24, .40, .48), (-.24, .40, .48)]]
    t = [Vector(p) for p in [(-.27, -.47, .80), (.27, -.47, .80), (.29, .45, .98), (-.29, .45, .98)]]
    W_ = []
    def edge(a, c, n): return [a.lerp(c, i / n) for i in range(n + 1)]
    for i in range(4):
        W_.append(tube(f'top{i}', [t[i], t[(i + 1) % 4]], .009, S, rt, 8))
        W_.append(tube(f'bot{i}', [b[i], b[(i + 1) % 4]], .007, S, rt, 8))
        W_.append(tube(f'vert{i}', [b[i], t[i]], .008, S, rt, 8))
    # side grids
    faces = [(0, 1), (1, 2), (2, 3), (3, 0)]
    for fi, (i, j) in enumerate(faces):
        n = 14 if fi % 2 else 9
        for k in range(1, n):
            u = k / n
            W_.append(tube(f'g{fi}v{k}', [b[i].lerp(b[j], u), t[i].lerp(t[j], u)], .0035, S, rt, 5))
        for k in range(1, 6):
            v = k / 6
            W_.append(tube(f'g{fi}h{k}', [b[i].lerp(t[i], v), b[j].lerp(t[j], v)], .0035, S, rt, 5))
    for k in range(1, 9):
        u = k / 9
        W_.append(tube(f'floor{k}', [b[0].lerp(b[3], u), b[1].lerp(b[2], u)], .0035, S, rt, 5))
    join('basket', W_, rt)
    # chassis
    ch = []
    for s in (-1, 1):
        ch.append(tube(f'rail{s}', [Vector((s * .22, -.42, .12)), Vector((s * .25, .45, .12)), Vector((s * .27, .48, .48))], .014, S, rt, 8))
        ch.append(tube(f'post{s}', [Vector((s * .29, .45, .98)), Vector((s * .30, .55, 1.06))], .012, S, rt, 8))
        ch.append(tube(f'lower{s}', [Vector((s * .2, -.38, .14)), Vector((s * .22, .35, .26))], .006, S, rt, 6))
    join('chassis', ch, rt)
    tube('handle', [Vector((-.30, .55, 1.06)), Vector((.30, .55, 1.06))], .018, Rd, rt, 12)
    for nm, x, y in (('caster_fl', -.22, -.40), ('caster_fr', .22, -.40), ('caster_rl', -.25, .42), ('caster_rr', .25, .42)):
        box(nm + '_fork', (.03, .06, .07), (x, y, .085), S, rt, bev=.008)
        g = bpy.data.objects.new(nm, None); link(g, rt); g.location = (x, y, .055)
        cyl(nm + '_w', .055, .028, (-.014, 0, 0), K, g, 24, rot=(0, math.pi / 2, 0), bev=.006)
        wheel_spin(g, 'x', 3, 2, 'roll')

# ------------------------------------------------------------ wooden ladder
def ladder(rt):
    Wd = M_pine()
    H = 2.4; lean = .22
    for s in (-1, 1):
        r = box(f'rail{s}', (.05, .03, H), (s * .22, 0, H / 2), Wd, rt, bev=.004); uv_box(r, .8)
    for k in range(8):
        z = .25 + k * .29
        rg = cyl(f'rung{k}', .016, .46, (-.23, 0, z), Wd, rt, 16, rot=(0, math.pi / 2, 0)); uv_cyl(rg, .5)

ASSETS = {'ka_street_lamp': street_lamp, 'ka_park_bench': park_bench, 'ka_traffic_cone': traffic_cone, 'ka_signpost': signpost,
          'ka_crate': crate, 'ka_lantern': lantern, 'ka_fire_hydrant': fire_hydrant, 'ka_bicycle': bicycle, 'ka_car': car,
          'ka_tree': tree, 'ka_shopping_cart': shopping_cart, 'ka_ladder': ladder}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
