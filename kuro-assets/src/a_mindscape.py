"""Batch 37: surreal mind-space set pieces for inner-monologue beats: looping staircase, doors in the void, melting clock,
tightrope over an abyss, floating islands, mirror hall, endless corridor, lone chair under a spotlight, marionette, ladder into clouds.
run: python3 a_mindscape.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_buildings import T
from a_meta2 import M_brass, M_wood, M_dark_wood, M_glow

def node(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; o.rotation_euler = rot; return o
def cyck(dur, vals):
    n = len(vals); return [(dur * i / n, vals[i]) for i in range(n)] + [(dur, vals[0])]
PALE = lambda: mat('Pale', 0xece8e0, 0, .7)
TEAL, MAG = 0x15aba4, 0xdb078f

# ------------------------------------------------------------ looping (Penrose-style) staircase: 4 flights around a square, each landing a bit higher
def penrose_stairs(rt):
    m = PALE(); edge = mat('StairEdge', 0xb8b2a6, 0, .7); S = 2.4; n = 7; rise = .14; tread = S / n
    z = 0.0
    for side in range(4):
        g = node(f'flight{side}', rt, (0, 0, 0), (0, 0, side * math.pi / 2))
        for k in range(n):
            x = -S / 2 + tread * (k + .5); h = z + rise * (k + 1)
            box(f'step{side}_{k}', (tread, .5, .22), (x, -S / 2, h - .11), m, g, bev=.005)
            box(f'stringer{side}_{k}', (tread, .06, .5), (x, -S / 2 - .25, h - .3), edge, g)
            box(f'nose{side}_{k}', (.02, .5, .02), (x - tread / 2, -S / 2, h), edge, g)
        z += rise * n
    walker = node('walker', rt, (-S / 2, -S / 2, .5))
    cyl('walker_body', .07, .35, (0, 0, -.35), mat('Walker', 0x1b1d21, 0, .6), walker, 16)
    sphere('walker_head', .07, (0, 0, .07), mat('Walker', 0x1b1d21, 0, .6), walker, 16, 10)
    path = []; zb = 0.0
    for side in range(4):
        a = side * math.pi / 2
        for k in range(n):
            x0 = -S / 2 + tread * (k + .5); y0 = -S / 2
            x, y = x0 * math.cos(a) - y0 * math.sin(a), x0 * math.sin(a) + y0 * math.cos(a)
            path.append((x, y, zb + (k + 1) * rise + .35))
        zb += rise * n
    T_ = 8.0
    clip(walker, 'climb', 'location', [(T_ * i / len(path), p) for i, p in enumerate(path)] + [(T_, path[0])], linear=True)

# ------------------------------------------------------------ doors standing in the void ('open': the middle door swings, light spills)
def floating_doors(rt):
    rnd = random.Random(4)
    cols = [0x2a3a5a, 0x8a2a2a, TEAL, 0x5a4a3a, 0xe8e2d4]
    for k in range(5):
        x = -2.4 + k * 1.2; y = rnd.uniform(-.3, .5) + abs(k - 2) * .4; rz = (k - 2) * -.18
        g = node(f'door{k}', rt, (x, y, 0), (0, 0, rz))
        fr = mat('DoorFrame', 0xf2efe6, 0, .5)
        for sx in (-1, 1): box(f'frame_side{k}{sx}', (.08, .14, 2.1), (sx * .5, 0, 1.05), fr, g)
        box(f'frame_top{k}', (1.08, .14, .08), (0, 0, 2.14), fr, g)
        box(f'threshold{k}', (1.08, .3, .04), (0, 0, .02), fr, g)
        hinge = node(f'hinge{k}', g, (-.46, 0, 0))
        box(f'leaf{k}', (.92, .05, 2.04), (.46, 0, 1.04), mat(f'DoorLeaf{k}', cols[k], 0, .5), hinge, bev=.01)
        sphere(f'knob{k}', .03, (.82, -.05, 1.0), M_brass(), hinge, 12, 8)
        for j in range(2): box(f'panel{k}{j}', (.7, .01, .8), (.46, -.03, .55 + j * .95), mat(f'DoorPanel{k}', cols[k], 0, .45), hinge, bev=.01)
        if k == 2:
            box('light_plane', (.9, .01, 2.0), (0, .03, 1.04), M_glow('DoorLight', 0xfff2c8, 8), g)
            sh = box('light_spill', (.9, 2.4, .005), (0, -1.25, .005), mat('Spill', 0xfff2c8, 0, 1, emit=0xfff2c8, emit_s=2, alpha=.5), g)
            clip(hinge, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.6, (0, 0, -1.7))])
            clip(sh, 'open', 'scale', [(0, (0, 1, 1)), (.4, (0, 1, 1)), (1.6, (1, 1, 1))])
    rest(1.6)

# ------------------------------------------------------------ melting clock draped over a branch ('tick': hands turn)
def melting_clock(rt):
    tr = mat('DeadWood', 0x6a5a48, 0, .85)
    tube('trunk', [Vector((0, 0, 0)), Vector((.05, 0, .6)), Vector((0, 0, 1.1)), Vector((.15, 0, 1.4))], .07, tr, rt, 12)
    tube('branch', [Vector((.0, 0, 1.1)), Vector((.4, 0, 1.25)), Vector((.8, 0, 1.3)), Vector((1.05, 0, 1.22))], .035, tr, rt, 10)
    cyl('ground', 1.2, .04, (0, 0, 0), mat('Sand', 0xd8c49a, 0, .95), rt, 48)
    # clock disc on a polar grid, draped over the branch: a little behind it, most hanging in front (-Y)
    R = .42; NR, NA = 10, 48
    def drape(u, v):
        v = v - .2
        d = abs(v)
        sag = max(0, d - .04)
        y = math.copysign(min(abs(v), .04) + math.sin(min(sag / .25, 1) * math.pi / 2) * .06, v)
        zz = -sag * .8 - sag * sag * .6
        return Vector((.6 + u + (sag * .2 if u > 0 else -sag * .05), y, 1.35 + zz))
    bm = bmesh.new(); rings = []
    c0 = bm.verts.new(drape(0, 0))
    for i in range(1, NR + 1):
        r = R * i / NR; wob = lambda a: 1 + .06 * math.sin(a * 3) * (i / NR)
        rings.append([bm.verts.new(drape(r * wob(a) * math.cos(a), r * wob(a) * math.sin(a))) for a in [2 * math.pi * j / NA for j in range(NA)]])
    for j in range(NA): bm.faces.new((c0, rings[0][j], rings[0][(j + 1) % NA]))
    for i in range(NR - 1):
        for j in range(NA): bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % NA], rings[i][(j + 1) % NA]))
    face = from_bm('clock_face', bm, mat('ClockFace', 0xf2ead0, 0, .45, coat=.5), rt)
    sol = face.modifiers.new('thick', 'SOLIDIFY'); sol.thickness = .03
    shade(face, True, 0) if 'shade' in globals() else None
    rim = []
    for j in range(NA + 1):
        a = 2 * math.pi * j / NA; rim.append(drape(R * 1.0 * math.cos(a) * (1 + .06 * math.sin(a * 3)), R * math.sin(a) * (1 + .06 * math.sin(a * 3))))
    tube('clock_rim', rim, .018, M_brass(), rt, 8)
    hp = drape(0, -.12); hub = node('hands', rt, (hp.x, hp.y - .02, hp.z))
    for k, (L, w) in enumerate(((.16, .012), (.1, .018))):
        h = node(f'hand{k}', hub)
        box(f'hand_bar{k}', (w, .004, L), (0, 0, L / 2), mat('Hand', 0x1a1a1a, 0, .4), h)
        h.rotation_euler = (0, .6 + k * 2.2, 0)
        clip(h, 'tick', 'rotation_euler', [(0, (0, .6 + k * 2.2, 0)), (6, (0, .6 + k * 2.2 + 2 * math.pi / (1 if k == 0 else 12), 0))], linear=True)
    for k in range(12):
        a = k * math.pi / 6; p = drape(math.cos(a) * .3, -.22 + math.sin(a) * .0)
        q = Vector((hp.x + math.cos(a) * .17, hp.y - .02, hp.z + math.sin(a) * .17))
        box(f'tick{k}', (.012, .004, .03), tuple(q), mat('Hand', 0x1a1a1a, 0, .4), rt, rot=(0, -a + math.pi / 2, 0))
    lathe('crown_knob', [(.02, 0), (.02, .03), (.03, .035), (0, .05)], (.6 - .36, 0, 1.33), M_brass(), rt, 12).rotation_euler = (0, -math.pi / 2, 0)

# ------------------------------------------------------------ tightrope over an abyss ('walk': figure sways along the rope)
def tightrope(rt):
    rock = mat('CliffRock', 0x6a6460, 0, .9)
    for sx in (-1, 1):
        crumple(f'cliff{sx}', 1.0, (sx * 2.6, 0, -.8), rock, rt, seed=sx + 3, sub=3, amt=.3).scale = (1.0, 1.2, 1.8)
        cyl(f'post{sx}', .05, 1.2, (sx * 2.1, 0, .9), M_dark_wood(), rt, 12)
    tube('rope', [Vector((-2.1, 0, 2.0)), Vector((0, 0, 1.85)), Vector((2.1, 0, 2.0))], .012, mat('Rope', 0xc8a868, 0, .9), rt, 8)
    cyl('abyss', 4.0, .02, (0, 0, -3.0), mat('Abyss', 0x05060a, 0, 1), rt, 48)
    w = node('walker', rt, (-1.5, 0, 1.89))
    k = mat('Walker', 0x1b1d21, 0, .6)
    cyl('w_leg', .025, .5, (0, 0, 0), k, w, 10)
    cyl('w_body', .08, .45, (0, 0, .5), k, w, 16)
    sphere('w_head', .085, (0, 0, 1.05), k, w, 16, 10)
    pole = node('pole', w, (0, -.05, .8))
    cyl('pole_bar', .012, 2.2, (-1.1, 0, 0), mat('Pole', 0xd83a3a, 0, .5), pole, 10, rot=(0, math.pi / 2, 0))
    clip(w, 'walk', 'location', [(0, (-1.5, 0, 1.89)), (6, (1.5, 0, 1.89))])
    clip(w, 'walk', 'rotation_euler', cyck(1.5, [(0, .12, 0), (0, -.1, 0)]))
    clip(pole, 'walk', 'rotation_euler', cyck(1.5, [(0, -.25, 0), (0, .2, 0)]))

# ------------------------------------------------------------ floating islands ('bob')
def floating_islands(rt):
    grass = mat('IslandGrass', 0x5aa04a, 0, .8); dirt = mat('IslandDirt', 0x7a5a3a, 0, .9); leaf = mat('Leaf', 0x3a8a4a, 0, .7)
    rnd = random.Random(7)
    for k, (x, y, z, r) in enumerate(((0, 0, 1.6, .9), (-1.9, .6, 2.3, .55), (1.7, .4, 1.1, .5))):
        g = node(f'island{k}', rt, (x, y, z))
        lathe(f'rock{k}', [(0, -r * 1.6), (r * .35, -r * 1.3), (r * .7, -r * .7), (r * .95, -r * .2), (r, -.05), (r, 0)], (0, 0, 0), dirt, g, 20)
        cyl(f'turf{k}', r * 1.02, .08, (0, 0, -.02), grass, g, 28)
        for t in range(1 + (k == 0) * 2):
            tx, ty = (rnd.uniform(-r * .5, r * .5), rnd.uniform(-r * .5, r * .5))
            cyl(f'trunk{k}{t}', .04, .5, (tx, ty, .05), M_wood(), g, 8)
            sphere(f'crown{k}{t}', .22, (tx, ty, .6), leaf, g, 16, 10, (1, 1, .9))
        for d in range(3):
            crumple(f'drip_rock{k}{d}', .06, (rnd.uniform(-r, r) * .5, rnd.uniform(-r, r) * .5, -r * 1.7 - d * .25), dirt, g, seed=k * 3 + d, sub=2)
        clip(g, 'bob', 'location', cyck(4 + k, [(x, y, z), (x, y, z + .12)]))
    tube('vine_bridge', [Vector((-1.5, .45, 2.3)), Vector((-.8, .25, 1.85)), Vector((-.6, .2, 1.65))], .015, mat('Vine', 0x4a7a2a, 0, .8), rt, 6)
    house = node('hut', rt, (.2, -.1, 1.65))
    box('hut_body', (.35, .3, .28), (0, 0, .14), mat('HutWall', 0xf2e8d0, 0, .8), house, bev=.01)
    extrude_shape('hut_roof', [(-.24, 0), (.24, 0), (0, .2)], .38, mat('HutRoof', 0xc84a2a, 0, .7), house).location = (0, 0, .28)
    box('hut_door', (.08, .01, .15), (0, -.152, .075), M_dark_wood(), house)

# ------------------------------------------------------------ mirror hall (angled mirrors, one figure many reflections)
def mirror_hall(rt):
    mir = mat('Mirror', 0xf4f6f8, 1, .02)
    fr = M_brass()
    cyl('floor', 3.0, .02, (0, 0, 0), mat('BlackFloor', 0x111114, 0, .2, coat=1), rt, 64)
    for k in range(9):
        a = math.pi * (k / 8) + math.pi * .0
        x, y = math.cos(a) * 2.4, math.sin(a) * 2.4
        g = node(f'mirror{k}', rt, (x, y, 0), (0, 0, a + math.pi / 2))
        box(f'glass{k}', (.9, .02, 2.2), (0, 0, 1.2), mir, g)
        for sx in (-1, 1): box(f'frame_v{k}{sx}', (.05, .05, 2.3), (sx * .47, 0, 1.2), fr, g)
        for zz in (.08, 2.32): box(f'frame_h{k}{zz}', (1.0, .05, .05), (0, 0, zz), fr, g)
    p = node('figure', rt, (0, .2, 0))
    kk = mat('Figure', 0x1b1d21, 0, .6)
    cyl('fig_body', .12, .9, (0, 0, .1), kk, p, 16, r2=.1)
    sphere('fig_head', .11, (0, 0, 1.15), kk, p, 16, 10)
    clip(p, 'turn', 'rotation_euler', [(0, (0, 0, 0)), (6, (0, 0, 2 * math.pi))], linear=True)
    cyl('top_light', .25, .02, (0, .2, 3.2), M_glow('TopLight', 0xffffff, 5), rt, 24)

# ------------------------------------------------------------ endless corridor of arches with a lit door at the end ('walk': arches slide toward camera, loop)
def endless_corridor(rt):
    m = PALE(); fl = mat('CorridorFloor', 0x8a8478, 0, .4, coat=.6)
    box('floor', (2.4, 16, .05), (0, 7.5, -.025), fl, rt)
    track = node('arches', rt)
    for k in range(12):
        y = k * 1.4
        a = node(f'arch{k}', track, (0, y, 0))
        for sx in (-1, 1): box(f'pier{k}{sx}', (.25, .3, 2.2), (sx * 1.1, 0, 1.1), m, a)
        torus(f'arch_curve{k}', 1.1, .14, (0, 0, 2.2), m, a, 32, 8, rot=(math.pi / 2, 0, 0), arc=math.pi)
        if k % 3 == 1: sphere(f'lamp{k}', .07, (1.0, -.2, 1.8), M_glow('Sconce', 0xffd8a0, 6), a, 12, 8)
    clip(track, 'walk', 'location', [(0, (0, 0, 0)), (2, (0, -1.4, 0))], linear=True)
    end = node('end_door', rt, (0, 16.2, 0))
    box('end_glow', (.9, .05, 2.0), (0, 0, 1.0), M_glow('EndLight', 0xfff0c8, 10), end)
    box('end_wall', (2.6, .1, 3.5), (0, .1, 1.75), m, end)

# ------------------------------------------------------------ lone chair under a spotlight ('flicker')
def void_chair(rt):
    cyl('stage_disc', 1.6, .02, (0, 0, 0), mat('VoidFloor', 0x0c0c10, 0, .3, coat=.6), rt, 64)
    cyl('light_pool', 1.0, .004, (0, 0, .021), mat('Pool', 0xfff4dc, 0, 1, emit=0xfff4dc, emit_s=1.2, alpha=.35), rt, 64)
    beam = cyl('beam', 1.0, 4.0, (0, 0, .02), mat('SpotBeam', 0xfff4dc, 0, 1, emit=0xfff4dc, emit_s=1.0, alpha=.07), rt, 48, r2=.15, cap=False)
    clip(beam, 'flicker', 'scale', [(0, (1, 1, 1)), (.1, (.98, .98, 1)), (.15, (1, 1, 1)), (1.9, (1, 1, 1)), (2.0, (.95, .95, 1)), (2.1, (1, 1, 1)), (3, (1, 1, 1))])
    w = M_wood(); g = node('chair', rt, (0, 0, 0), (0, 0, .3))
    box('seat', (.44, .42, .04), (0, 0, .45), w, g, bev=.008)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'leg{sx}{sy}', (.035, .035, .45), (sx * .19, sy * .18, .225), w, g)
        box(f'back_post{sx}', (.035, .035, .5), (sx * .19, .18, .7), w, g)
    for k in range(3): box(f'back_slat{k}', (.38, .02, .05), (0, .18, .62 + k * .13), w, g)
    lathe('lamp_head', [(.0, 0), (.15, .02), (.2, .25), (.18, .3), (0, .3)], (0, 0, 4.0), mat('LampBlack', 0x1a1a1a, .5, .4), rt, 24)

# ------------------------------------------------------------ marionette (control metaphor) ('dance': strings pull limbs)
def marionette(rt):
    w = M_wood(); j = mat('Joint', 0x8a6a4a, 0, .6); s = mat('String', 0xe8e4dc, 0, .6)
    ctrl = node('control', rt, (0, 0, 2.2))
    box('ctrl_bar', (.5, .04, .04), (0, 0, 0), w, ctrl)
    box('ctrl_cross', (.04, .4, .04), (0, 0, .02), w, ctrl)
    pup = node('puppet', rt, (0, 0, 0))
    box('torso', (.22, .12, .34), (0, 0, .95), w, pup, bev=.03)
    sphere('head', .1, (0, 0, 1.25), w, pup, 16, 10, (1, 1, 1.1))
    sphere('neck_j', .03, (0, 0, 1.13), j, pup, 10, 6)
    parts = {}
    for side, sx in (('L', 1), ('R', -1)):
        sh = node(f'arm.{side}', pup, (sx * .14, 0, 1.08))
        cyl(f'upper_arm.{side}', .028, .26, (0, 0, -.26), w, sh, 10)
        sphere(f'hand.{side}', .035, (0, 0, -.3), w, sh, 10, 6)
        hp = node(f'leg.{side}', pup, (sx * .07, 0, .78))
        cyl(f'thigh.{side}', .035, .36, (0, 0, -.36), w, hp, 10)
        box(f'foot.{side}', (.07, .14, .04), (0, -.04, -.39), w, hp, bev=.01)
        parts[side] = (sh, hp)
        clip(sh, 'dance', 'rotation_euler', cyck(1.2, [(0, 0, 0), (-1.2 if sx > 0 else .2, 0, sx * .4), (0, 0, 0), (.2 if sx > 0 else -1.2, 0, sx * .4)]))
        clip(hp, 'dance', 'rotation_euler', cyck(1.2, [(0, 0, 0), (-.5 if sx > 0 else 0, 0, 0), (0, 0, 0), (0 if sx > 0 else -.5, 0, 0)]))
    clip(pup, 'dance', 'location', cyck(.6, [(0, 0, 0), (0, 0, .05)]))
    clip(ctrl, 'dance', 'rotation_euler', cyck(1.2, [(0, .25, 0), (0, -.25, 0)]))
    for (a, b) in (((-.25, 0, 2.2), (.14, 0, .78)), ((.25, 0, 2.2), (-.14, 0, .78)), ((0, .2, 2.2), (0, 0, 1.35)), ((0, -.2, 2.2), (0, 0, 1.1)),
                   ((-.2, 0, 2.2), (.07, 0, .42)), ((.2, 0, 2.2), (-.07, 0, .42))):
        tube(f'string{a[0]}{a[1]}{b[2]}', [Vector(a), Vector(b)], .002, s, rt, 4)
    hand = node('big_hand', rt, (0, 0, 2.32))
    sphere('hand_palm', .14, (0, 0, .05), mat('GiantSkin', 0xe0b08f, 0, .55), hand, 16, 10, (1.2, 1.0, .5))
    for k in range(4): cyl(f'finger{k}', .03, .16, (-.1 + k * .065, -.1, .02), mat('GiantSkin', 0xe0b08f, 0, .55), hand, 10, rot=(1.5, 0, 0))
    clip(hand, 'dance', 'rotation_euler', cyck(1.2, [(0, .25, 0), (0, -.25, 0)]))

# ------------------------------------------------------------ ladder into the clouds ('climb')
def ladder_to_sky(rt):
    w = M_wood()
    for sx in (-1, 1): box(f'rail{sx}', (.06, .06, 5.0), (sx * .28, 0, 2.5), w, rt)
    for k in range(16): cyl(f'rung{k}', .02, .56, (-.28, 0, .3 + k * .3), w, rt, 10, rot=(0, math.pi / 2, 0))
    cl = mat('Cloud', 0xffffff, 0, .9)
    rnd = random.Random(3)
    for k in range(14):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(.2, 1.4)
        sphere(f'cloud{k}', rnd.uniform(.35, .6), (math.cos(a) * r, math.sin(a) * r * .7 + .2, 4.9 + rnd.uniform(-.15, .2)), cl, rt, 18, 10, (1.3, 1, .7))
    cyl('ground', 1.2, .03, (0, 0, 0), mat('Grass', 0x5aa04a, 0, .9), rt, 32)
    c = node('climber', rt, (0, -.15, .3))
    k = mat('Walker', 0x1b1d21, 0, .6)
    cyl('c_body', .09, .45, (0, 0, .35), k, c, 14)
    sphere('c_head', .09, (0, 0, .92), k, c, 14, 8)
    clip(c, 'climb', 'location', [(0, (0, -.15, .3)), (8, (0, -.15, 4.0))])
    clip(c, 'climb', 'rotation_euler', cyck(.8, [(0, .06, 0), (0, -.06, 0)]))

ASSETS = {'ka_penrose_stairs': penrose_stairs, 'ka_floating_doors': floating_doors, 'ka_melting_clock': melting_clock, 'ka_tightrope': tightrope,
          'ka_floating_islands': floating_islands, 'ka_mirror_hall': mirror_hall, 'ka_endless_corridor': endless_corridor, 'ka_void_chair': void_chair,
          'ka_marionette': marionette, 'ka_ladder_to_sky': ladder_to_sky}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
