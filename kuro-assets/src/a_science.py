"""Batch 44: science & tech hero pieces: DNA helix, neuron firing, atom, caffeine molecule, microscope, lab glassware (bubbling),
virus particle, cell cutaway, industrial robot arm, server rack, plasma ball, Newton's cradle.  run: python3 a_science.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Matrix
from a_buildings import M_steel
from a_meta2 import M_glow, M_brass

TEAL, MAG = 0x15aba4, 0xdb078f
def node(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; o.rotation_euler = rot; return o
def cyck(dur, vals):
    n = len(vals); return [(dur * i / n, vals[i]) for i in range(n)] + [(dur, vals[0])]
def spin(ob, name, dur, axis=2, sign=1, base=(0, 0, 0)):
    a = list(base); b = list(base); b[axis] += sign * 2 * math.pi
    clip(ob, name, 'rotation_euler', [(0, tuple(a)), (dur, tuple(b))], linear=True)
def M_glass(): return mat('LabGlass', 0xf2f8ff, 0, .02, alpha=.2, ior=1.5)
def stick(name, a, b, r, m, parent, n=10):
    a, b = Vector(a), Vector(b); d = b - a
    o = cyl(name, r, d.length, tuple(a), m, parent, n); o.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler(); return o

# ------------------------------------------------------------ DNA double helix: backbones, base-pair rungs ('spin')
def dna(rt):
    g = node('helix', rt, (0, 0, .15))
    turns, H, R, n = 3, 2.4, .32, 60
    bb = [mat('BackboneTeal', TEAL, .1, .3, coat=.5), mat('BackboneMag', MAG, .1, .3, coat=.5)]
    pairs = [(0xffc000, 0x2f80ed), (0x27ae60, 0xeb5757)]
    for s in range(2):
        pts = [(math.cos(2 * math.pi * turns * i / n + s * math.pi) * R, math.sin(2 * math.pi * turns * i / n + s * math.pi) * R, H * i / n) for i in range(n + 1)]
        tube(f'backbone{s}', pts, .035, bb[s], g, 10)
        for i in range(0, n + 1, 2): sphere(f'sugar{s}_{i}', .045, pts[i], bb[s], g, 12, 8)
    for i in range(0, n, 2):
        a = 2 * math.pi * turns * i / n; z = H * i / n
        p0 = Vector((math.cos(a) * R, math.sin(a) * R, z)); p1 = Vector((math.cos(a + math.pi) * R, math.sin(a + math.pi) * R, z)); mid = (p0 + p1) / 2
        c0, c1 = pairs[(i // 2) % 2] if (i // 4) % 2 else pairs[(i // 2) % 2][::-1]
        stick(f'base_a{i}', p0, mid, .018, mat(f'Base{c0:x}', c0, 0, .4), g)
        stick(f'base_b{i}', mid, p1, .018, mat(f'Base{c1:x}', c1, 0, .4), g)
    lathe('stand', [(0, 0), (.3, 0), (.3, .05), (.05, .1), (0, .1)], (0, 0, 0), mat('StandDark', 0x22252a, .5, .35), rt, 40)
    cyl('rod', .015, 2.4, (0, 0, .1), M_steel(), rt, 10)
    spin(g, 'spin', 10)

# ------------------------------------------------------------ neuron: soma, dendrites, myelinated axon, terminals, signal pulse ('fire')
def neuron(rt):
    cellm = mat('NeuronBody', 0xf2a2c0, 0, .5, coat=.3, emit=0xf2a2c0, emit_s=.15)
    my = mat('Myelin', 0xfff2cc, 0, .45)
    g = node('neuron', rt, (0, 0, 1.0))
    sphere('soma', .22, (0, 0, 0), cellm, g, 32, 16, (1.1, 1, .9))
    sphere('nucleus', .09, (-.05, -.1, .03), mat('Nucleus', 0x8e44ad, 0, .4), g, 16, 10)
    rnd = random.Random(3)
    for k in range(7):
        a = math.pi * .6 + k * .3 + rnd.uniform(-.1, .1); el = rnd.uniform(-.6, .6)
        d = Vector((math.cos(a) * math.cos(el), 0, math.sin(el))) if False else Vector((math.cos(a), math.sin(a) * .4, math.sin(el)))
        d.normalize(); p0 = d * .18; p1 = d * .5 + Vector((0, 0, rnd.uniform(-.1, .1))); p2 = d * .85 + Vector((rnd.uniform(-.1, .1), 0, rnd.uniform(-.15, .15)))
        tube(f'dendrite{k}', [tuple(p0), tuple(p1), tuple(p2)], .03, cellm, g, 8)
        for b in range(2):
            p3 = p2 + Vector((rnd.uniform(-.25, 0), rnd.uniform(-.1, .1), rnd.uniform(-.2, .2)))
            tube(f'dendrite{k}_{b}', [tuple(p2), tuple(p3)], .015, cellm, g, 6)
    ax = [(.2 + i * .15, 0, .03 * math.sin(i * .8)) for i in range(16)]
    tube('axon', ax, .025, cellm, g, 8)
    for i in range(1, 14, 2):
        sphere(f'myelin{i}', .06, ax[i], my, g, 16, 8, (1.8, 1, 1))
    end = Vector(ax[-1])
    for k in range(5):
        a = -.8 + k * .4; t = end + Vector((math.cos(a) * .25, 0, math.sin(a) * .25))
        tube(f'terminal{k}', [tuple(end), tuple(t)], .012, cellm, g, 6)
        sphere(f'bouton{k}', .03, tuple(t), cellm, g, 12, 8)
    for k in range(2):
        p = node(f'pulse{k}', g)
        sphere(f'pulse_glow{k}', .05, (0, 0, 0), M_glow('Spike', 0x7ff6ff, 10), p, 16, 8)
        keys = [(0, (0, 0, 0))] + [(.15 + i * .08, ax[i]) for i in range(16)]
        clip(p, 'fire', 'location', [(t + k * .7, v) for t, v in keys] + [(2.8, ax[-1])])
        clip(p, 'fire', 'scale', [(0, (0, 0, 0)), (k * .7, (0, 0, 0)), (k * .7 + .1, (1, 1, 1)), (k * .7 + 1.35, (1, 1, 1)), (k * .7 + 1.45, (0, 0, 0)), (2.8, (0, 0, 0))])
    sm = node('soma_flash', g)
    sphere('soma_glow', .25, (0, 0, 0), mat('SomaGlow', 0x7ff6ff, 0, 1, emit=0x7ff6ff, emit_s=2, alpha=.25), sm, 24, 12)
    clip(sm, 'fire', 'scale', [(0, (.9, .9, .9)), (.15, (1.2, 1.2, 1.2)), (.4, (.9, .9, .9)), (.7, (.9, .9, .9)), (.85, (1.2, 1.2, 1.2)), (1.1, (.9, .9, .9)), (2.8, (.9, .9, .9))])
    rest(0)

# ------------------------------------------------------------ atom: nucleus cluster, 3 tilted orbits with electrons ('orbit')
def atom(rt):
    g = node('atom', rt, (0, 0, 1.0))
    rnd = random.Random(2)
    for k in range(14):
        d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * rnd.uniform(0, .1)
        sphere(f'nucleon{k}', .07, tuple(d), mat('Proton', 0xe74c3c, 0, .3, coat=.5) if k % 2 else mat('Neutron', 0x95a5a6, 0, .4), g, 16, 8)
    for i, tilt in enumerate(((1.2, 0, 0), (1.2, 0, 2.094), (1.2, 0, 4.189))):
        o = node(f'orbit{i}', g, (0, 0, 0), tilt)
        torus(f'orbit_ring{i}', .7, .006, (0, 0, 0), M_glow('OrbitLine', 0x7fdfff, 2), o, 96, 4)
        e = node(f'e_pivot{i}', o)
        sphere(f'electron{i}', .05, (.7, 0, 0), M_glow('Electron', 0x2fd2ff, 6), e, 16, 8)
        spin(e, 'orbit', 1.5 + i * .4)
    spin(g, 'orbit', 12, base=(0, 0, 0))
    rest(0)

# ------------------------------------------------------------ caffeine molecule ball-and-stick ('rotate')
def molecule(rt):
    g = node('caffeine', rt, (0, 0, 1.0))
    C = mat('AtomC', 0x2d2d2d, 0, .35, coat=.5); N = mat('AtomN', 0x3050f8, 0, .35, coat=.5); O = mat('AtomO', 0xff2010, 0, .35, coat=.5); H = mat('AtomH', 0xf4f4f4, 0, .35, coat=.5)
    s = .38
    def hexagon(cx, cy, r, a0): return [(cx + r * math.cos(a0 + k * math.pi / 3), cy + r * math.sin(a0 + k * math.pi / 3)) for k in range(6)]
    ring6 = hexagon(0, 0, s, math.pi / 6)
    a5 = [ring6[0], ring6[5]]
    mid = ((ring6[0][0] + ring6[5][0]) / 2 + s * .95, (ring6[0][1] + ring6[5][1]) / 2)
    p5a = (ring6[0][0] + s * .7, ring6[0][1] + s * .35); p5b = (ring6[5][0] + s * .7, ring6[5][1] - s * .35); p5c = (mid[0] + s * .15, mid[1])
    atoms = {'C1': ring6[0], 'C2': ring6[5], 'N1': ring6[1], 'C3': ring6[2], 'N2': ring6[3], 'C4': ring6[4], 'N3': p5a, 'C5': p5c, 'N4': p5b,
             'O1': (ring6[2][0] - s * .55, ring6[2][1] + s * .55), 'O2': (ring6[4][0] - s * .25, ring6[4][1] - s * .75),
             'Me1': (ring6[1][0] + .05, ring6[1][1] + s * .9), 'Me2': (ring6[3][0] - s * .85, ring6[3][1] - s * .1), 'Me3': (p5b[0] + s * .3, p5b[1] - s * .8)}
    bonds = [('C1', 'C2'), ('C2', 'C4'), ('C4', 'N2'), ('N2', 'C3'), ('C3', 'N1'), ('N1', 'C1'), ('C1', 'N3'), ('N3', 'C5'), ('C5', 'N4'), ('N4', 'C2'),
             ('C3', 'O1'), ('C4', 'O2'), ('N1', 'Me1'), ('N2', 'Me2'), ('N4', 'Me3')]
    pos = {k: Vector((v[0], 0, v[1])) for k, v in atoms.items()}
    for a, b in bonds: stick(f'bond_{a}_{b}', pos[a], pos[b], .025, mat('Bond', 0xcfcfcf, .2, .3), g)
    for k, p in pos.items():
        m = {'C': C, 'N': N, 'O': O, 'M': C}[k[0]]
        sphere(f'atom_{k}', .11 if k[0] != 'M' else .1, tuple(p), m, g, 24, 12)
        if k.startswith('Me'):
            for j in range(3):
                d = (p - pos['C1']).normalized() if False else Vector((math.cos(j * 2.094), math.sin(j * 2.094) * .8, math.sin(j * 2.094 + 1) * .6)).normalized()
                stick(f'bondH_{k}{j}', p, p + d * .2, .018, mat('Bond', 0xcfcfcf, .2, .3), g)
                sphere(f'H_{k}{j}', .06, tuple(p + d * .22), H, g, 16, 8)
    clip(g, 'rotate', 'rotation_euler', [(0, (0, 0, 0)), (10, (0, 0, 2 * math.pi))], linear=True)
    rest(0)

# ------------------------------------------------------------ microscope: arm, stage, slide, turret ('focus')
def microscope(rt):
    body = mat('ScopeBody', 0xf4f4f0, 0, .3, coat=.4); blk = mat('ScopeBlack', 0x1d1f22, .3, .4)
    box('base', (.22, .3, .04), (0, 0, .02), body, rt, bev=.015, seg=3)
    box('pillar', (.06, .07, .22), (0, .1, .15), body, rt, bev=.015)
    arm = node('arm', rt, (0, .1, .26))
    tube('arm_curve', [(0, 0, 0), (0, .02, .08), (0, -.02, .16), (0, -.08, .2)], .03, body, arm, 12)
    box('stage', (.15, .15, .012), (0, -.02, .16), blk, rt)
    box('slide', (.075, .025, .002), (0, -.02, .167), mat('Slide', 0xe6f4ff, 0, .05, alpha=.5), rt)
    sphere('specimen', .006, (0, -.02, .169), mat('Specimen', 0xe74c3c, 0, .5), rt, 10, 6, (1.5, 1, .3))
    for sx in (-1, 1): box(f'clip{sx}', (.01, .05, .003), (sx * .035, -.02, .17), M_steel(), rt)
    cyl('lamp', .02, .01, (0, -.02, .13), M_glow('ScopeLamp', 0xfff6d0, 4), rt, 16)
    hd = node('head', rt, (0, -.02, .3))
    cyl('turret', .035, .02, (0, 0, 0), blk, hd, 24)
    for k in range(3):
        a = k * 2.094
        cyl(f'objective{k}', .009, .05, (math.cos(a) * .018, math.sin(a) * .018, -.05), M_steel(), hd, 12)
    cyl('tube_body', .022, .12, (0, 0, .02), body, hd, 20, rot=(.0, 0, 0))
    cyl('eyepiece', .016, .08, (0, .0, .14), blk, hd, 16, rot=(-.45, 0, 0))
    for sx in (-1, 1):
        k = node(f'focus_knob{sx}', rt, (sx * .05, .1, .2))
        cyl(f'knob{sx}', .025, .015, (0, 0, 0), blk, k, 20, rot=(0, sx * math.pi / 2, 0))
        clip(k, 'focus', 'rotation_euler', cyck(3, [(0, 0, 0), (1.5, 0, 0)]))
    clip(hd, 'focus', 'location', cyck(3, [(0, -.02, .3), (0, -.02, .285)]))
    rest(0)

# ------------------------------------------------------------ lab glassware: beaker, Erlenmeyer, round flask on stand, test tubes, bubbles ('bubble')
def lab_glassware(rt):
    gl = M_glass(); liq = [mat('LiqTeal', TEAL, 0, .1, alpha=.7, emit=TEAL, emit_s=.4), mat('LiqMag', MAG, 0, .1, alpha=.7, emit=MAG, emit_s=.4), mat('LiqAmber', 0xffb020, 0, .1, alpha=.7, emit=0xffb020, emit_s=.4)]
    box('bench', (1.2, .5, .03), (0, 0, .015), mat('Bench', 0x2c2f33, 0, .4), rt)
    lathe('beaker', [(.06, .03), (.065, .03), (.065, .2), (.072, .21)], (-.4, 0, 0), gl, rt, 32, close_top=False)
    lathe('beaker_liq', [(0, .032), (.062, .032), (.062, .13), (0, .13)], (-.4, 0, 0), liq[0], rt, 32)
    for k in range(4): box(f'grad{k}', (.015, .001, .001), (-.4 - .045, -.064, .07 + k * .03), mat('Grad', 0xffffff, 0, .5), rt)
    lathe('erlen', [(.0, .03), (.09, .03), (.09, .045), (.03, .2), (.025, .25), (.028, .26)], (0, 0, 0), gl, rt, 32, close_top=False)
    lathe('erlen_liq', [(0, .032), (.087, .032), (.087, .045), (.06, .11), (0, .11)], (0, 0, 0), liq[1], rt, 32)
    cyl('stand_rod', .008, .5, (.38, .1, .03), M_steel(), rt, 8)
    torus('ring_clamp', .06, .006, (.38, 0, .25), M_steel(), rt, 24, 6)
    box('clamp_arm', (.01, .1, .01), (.38, .05, .25), M_steel(), rt)
    lathe('round_flask', [(.0, .14), (.05, .145), (.075, .19), (.07, .24), (.035, .27), (.02, .29), (.02, .38), (.024, .39)], (.38, 0, 0), gl, rt, 32, close_top=False)
    lathe('round_liq', [(0, .145), (.05, .15), (.07, .19), (.068, .22), (0, .22)], (.38, 0, 0), liq[2], rt, 32)
    burner = node('flame', rt, (.38, 0, .06))
    cyl('burner', .02, .06, (0, 0, -.03), M_brass(), rt, 12)
    lathe('flame_cone', [(.0, .0), (.015, .01), (.008, .06), (0, .07)], (0, 0, 0), M_glow('Flame', 0x4fa0ff, 5), burner, 16)
    clip(burner, 'bubble', 'scale', cyck(.4, [(1, 1, 1), (.9, .9, 1.15)]))
    rack = node('rack', rt, (.18, .15, .03))
    box('rack_top', (.25, .05, .01), (0, 0, .09), mat('RackWood', 0xb08050, 0, .6), rack)
    box('rack_base', (.25, .05, .01), (0, 0, .0), mat('RackWood', 0xb08050, 0, .6), rack)
    for k in range(4):
        x = -.09 + k * .06
        lathe(f'tube{k}', [(.0, .02), (.012, .025), (.013, .16)], (x, 0, 0), gl, rack, 16, close_top=False)
        lathe(f'tube_liq{k}', [(0, .02), (.011, .025), (.011, .06 + .02 * k), (0, .06 + .02 * k)], (x, 0, 0), liq[k % 3], rack, 16)
    rnd = random.Random(1)
    for (cx, top, base, n, m) in ((-.4, .13, .04, 6, liq[0]), (0, .11, .04, 5, liq[1]), (.38, .22, .16, 5, liq[2])):
        for k in range(n):
            b = node(f'bub{cx}_{k}', rt)
            sphere(f'bubble{cx}_{k}', .007 + .004 * (k % 2), (0, 0, 0), mat('Bubble', 0xffffff, 0, .05, alpha=.5), b, 10, 6)
            x = cx + rnd.uniform(-.03, .03); y = rnd.uniform(-.03, .03); ph = k / n
            keys = [(t / 4 * 1.2, (x, y, base + (top - base) * (((t / 4) + ph) % 1.0))) for t in range(5)]
            clip(b, 'bubble', 'location', keys, linear=True)
            b.location = keys[0][1]
    rest(0)

# ------------------------------------------------------------ virus particle: capsid with spike proteins ('drift')
def virus(rt):
    g = node('virion', rt, (0, 0, 1.0))
    sphere('capsid', .35, (0, 0, 0), mat('Capsid', 0x9fb4c8, 0, .6), g, 48, 24)
    for k in range(40):
        phi = math.acos(1 - 2 * (k + .5) / 40); th = math.pi * (1 + 5 ** .5) * k
        d = Vector((math.sin(phi) * math.cos(th), math.sin(phi) * math.sin(th), math.cos(phi)))
        stick(f'spike_stalk{k}', d * .34, d * .45, .012, mat('Spike', 0xd9534f, 0, .5), g, 8)
        sphere(f'spike_crown{k}', .035, tuple(d * .47), mat('Spike', 0xd9534f, 0, .5), g, 12, 8, (1, 1, 1))
    for k in range(20):
        phi = math.acos(1 - 2 * (k + .3) / 20); th = 2.4 * k + 1
        d = Vector((math.sin(phi) * math.cos(th), math.sin(phi) * math.sin(th), math.cos(phi)))
        sphere(f'membrane_dot{k}', .03, tuple(d * .345), mat('MembraneDot', 0xf0c419, 0, .5), g, 10, 6, (1, 1, .4)).rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler()
    clip(g, 'drift', 'rotation_euler', [(0, (0, 0, 0)), (8, (1.0, .6, 2 * math.pi))], linear=True)
    clip(g, 'drift', 'location', cyck(8, [(0, 0, 1.0), (.05, 0, 1.08), (0, .04, 1.0), (-.05, 0, .94)]))
    rest(0)

# ------------------------------------------------------------ animal cell cutaway (quarter removed): nucleus, mitochondria, ER ('pulse')
def cell_cutaway(rt):
    R = .7
    g = node('cell', rt, (0, 0, R))
    # membrane: sphere shell with a 90-degree wedge removed, cut faces filled with cytoplasm
    def shell(name, r, m, nA=36, nP=20, a_end=1.5 * math.pi):
        bm = bmesh.new()
        rows = [[bm.verts.new((r * math.sin(math.pi * j / nP) * math.cos(a_end * i / nA), r * math.sin(math.pi * j / nP) * math.sin(a_end * i / nA), -r * math.cos(math.pi * j / nP))) for i in range(nA + 1)] for j in range(nP + 1)]
        for j in range(nP):
            for i in range(nA): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        o = from_bm(name, bm, m, g); shade(o, True, 60); return o
    mem = shell('membrane', R, mat('Membrane', 0xffb89a, 0, .5, double=True, coat=.3))
    mem.modifiers.new('sol', 'SOLIDIFY').thickness = .03
    for k, a in enumerate((0, 1.5 * math.pi)):
        bm = bmesh.new(); vs = [bm.verts.new((R * .985 * math.sin(math.pi * j / 20) * math.cos(a), R * .985 * math.sin(math.pi * j / 20) * math.sin(a), -R * .985 * math.cos(math.pi * j / 20))) for j in range(21)]
        bm.faces.new(vs); from_bm(f'cut_face{k}', bm, mat('CytoCut', 0xffe2cc, 0, .7, double=True), g)
    nu = node('nucleus_pivot', g, (.12, -.12, 0))
    sphere('nucleus', .25, (0, 0, 0), mat('NucleusPurple', 0x8e5ab8, 0, .45, coat=.3), nu, 32, 16)
    sphere('nucleolus', .09, (-.12, -.12, .08), mat('Nucleolus', 0x5b2c83, 0, .5), nu, 16, 8)
    clip(nu, 'pulse', 'scale', cyck(3, [(1, 1, 1), (1.04, 1.04, 1.04)]))
    rnd = random.Random(4)
    for k in range(6):
        d = Vector((rnd.uniform(0, .5), rnd.uniform(-.5, 0), rnd.uniform(-.4, .4)))
        if d.length > .55: d = d.normalized() * .5
        mt = node(f'mito{k}', g, tuple(d), (rnd.uniform(0, 3), rnd.uniform(0, 3), 0))
        sphere(f'mito_body{k}', .07, (0, 0, 0), mat('Mito', 0xf07a3a, 0, .5), mt, 16, 8, (2.2, 1, 1))
        for c in range(3): torus(f'crista{k}{c}', .05, .006, ((c - 1) * .05, 0, 0), mat('Crista', 0xffd0a0, 0, .5), mt, 16, 4, rot=(0, math.pi / 2, 0))
        clip(mt, 'pulse', 'location', cyck(3, [tuple(d), tuple(d + Vector((.02, -.02, .03)))]))
    pts = [(.3 + .08 * math.sin(t * .9), -.3 + .15 * math.cos(t * .5), -.3 + t * .04) for t in range(16)]
    tube('er', pts, .02, mat('ER', 0x6ac1e8, 0, .5), g, 8)
    for k in range(12):
        d = Vector((rnd.uniform(0, .55), rnd.uniform(-.55, 0), rnd.uniform(-.5, .5)))
        if d.length < .6: sphere(f'ribosome{k}', .018, tuple(d), mat('Ribosome', 0x3c3c8c, 0, .5), g, 8, 6)
    for k in range(3):
        sphere(f'vesicle{k}', .06, (rnd.uniform(.2, .45), rnd.uniform(-.45, -.2), rnd.uniform(-.3, .3)), mat('Vesicle', 0x9be3a0, 0, .3, alpha=.7), g, 16, 8)
    rest(0)

# ------------------------------------------------------------ industrial robot arm (6-axis look, object hierarchy) ('pick')
def robot_arm(rt):
    orange = mat('RobotOrange', 0xf28c28, 0, .35, coat=.4); dark = mat('RobotDark', 0x2a2c30, .4, .4)
    cyl('base_plate', .3, .05, (0, 0, 0), dark, rt, 32)
    j1 = node('j1_waist', rt, (0, 0, .05))
    cyl('waist', .22, .3, (0, 0, 0), orange, j1, 32)
    j2 = node('j2_shoulder', j1, (0, 0, .4))
    cyl('shoulder_hub', .14, .3, (-.15, 0, 0), dark, j2, 24, rot=(0, math.pi / 2, 0))
    box('upper_arm', (.18, .2, .8), (0, 0, .4), orange, j2, bev=.05, seg=3)
    j3 = node('j3_elbow', j2, (0, 0, .8))
    cyl('elbow_hub', .11, .26, (-.13, 0, 0), dark, j3, 24, rot=(0, math.pi / 2, 0))
    box('forearm', (.14, .16, .65), (0, 0, .32), orange, j3, bev=.045, seg=3)
    j4 = node('j4_wrist', j3, (0, 0, .65))
    cyl('wrist', .07, .12, (0, 0, 0), dark, j4, 20)
    grip = node('gripper', j4, (0, 0, .12))
    box('grip_body', (.14, .06, .05), (0, 0, .025), dark, grip, bev=.01)
    fs = []
    for sx in (-1, 1):
        f = node(f'finger{sx}', grip, (sx * .05, 0, .05))
        box(f'finger_pad{sx}', (.02, .05, .1), (0, 0, .05), M_steel(), f)
        fs.append((f, sx))
    tube('cable', [(-.1, .11, .1), (-.12, .12, .4), (-.1, .11, .75)], .015, mat('CableBlk', 0x111111, 0, .6), j2, 6)
    bx = node('crate', rt, (.9, 0, 0))
    box('part', (.12, .12, .12), (0, 0, .06), mat('PartTeal', TEAL, .1, .4), bx, bev=.01)
    T = [0, 1.0, 1.6, 2.0, 3.0, 3.6, 4.0, 5.0]
    clip(j1, 'pick', 'rotation_euler', list(zip(T, [(0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, -2.0), (0, 0, -2.0), (0, 0, -2.0), (0, 0, 0)])))
    clip(j2, 'pick', 'rotation_euler', list(zip(T, [(0, .3, 0), (0, 1.0, 0), (0, 1.0, 0), (0, .6, 0), (0, 1.0, 0), (0, 1.0, 0), (0, .6, 0), (0, .3, 0)])))
    clip(j3, 'pick', 'rotation_euler', list(zip(T, [(0, .6, 0), (0, 1.1, 0), (0, 1.1, 0), (0, .9, 0), (0, 1.1, 0), (0, 1.1, 0), (0, .9, 0), (0, .6, 0)])))
    clip(j4, 'pick', 'rotation_euler', list(zip(T, [(0, .3, 0), (0, .9, 0), (0, .9, 0), (0, .9, 0), (0, .9, 0), (0, .9, 0), (0, .9, 0), (0, .3, 0)])))
    for f, sx in fs:
        clip(f, 'pick', 'location', list(zip(T, [(sx * .05, 0, .05), (sx * .075, 0, .05), (sx * .065, 0, .05), (sx * .065, 0, .05), (sx * .065, 0, .05), (sx * .075, 0, .05), (sx * .075, 0, .05), (sx * .05, 0, .05)])))
    j1.rotation_euler = (0, 0, 0); j2.rotation_euler = (0, .3, 0); j3.rotation_euler = (0, .6, 0); j4.rotation_euler = (0, .3, 0)
    rest(0)

# ------------------------------------------------------------ server rack: 1U units with blinking LEDs, cable bundle ('blink')
def server_rack(rt):
    blk = mat('RackBlack', 0x15171a, .5, .4); unit = mat('UnitGrey', 0x3a3e44, .6, .35)
    for sx in (-1, 1): box(f'rack_side{sx}', (.04, .9, 2.0), (sx * .32, 0, 1.0), blk, rt)
    box('rack_top', (.68, .9, .04), (0, 0, 2.0), blk, rt); box('rack_floor', (.68, .9, .06), (0, 0, .03), blk, rt)
    for sx in (-1, 1): box(f'rail{sx}', (.02, .03, 1.9), (sx * .29, -.42, 1.0), M_steel(), rt)
    rnd = random.Random(5); z = .12; k = 0
    leds = [M_glow('LedG', 0x30ff70, 5), M_glow('LedB', 0x30a0ff, 5), M_glow('LedA', 0xffb020, 5)]
    while z < 1.85:
        h = .044 * rnd.choice([1, 1, 2, 2, 4])
        box(f'unit{k}', (.56, .8, h - .004), (0, 0, z + h / 2), unit, rt, bev=.003)
        box(f'face{k}', (.56, .006, h - .006), (0, -.403, z + h / 2), mat('Face', 0x24272c, .4, .4), rt)
        for v in range(int(h / .044) * 6): box(f'vent{k}_{v}', (.06, .007, .004), (-.2 + (v % 6) * .03, -.405, z + .01 + (v // 6) * .044), blk, rt)
        for l in range(3):
            g = node(f'led{k}_{l}', rt, (.18 + l * .03, -.407, z + h / 2))
            sphere(f'led_dot{k}_{l}', .005, (0, 0, 0), leds[(k + l) % 3], g, 8, 4)
            ph = rnd.uniform(0, .6); per = rnd.choice([.4, .6, 1.2])
            clip(g, 'blink', 'scale', [(0, (1, 1, 1)), (ph, (1, 1, 1)), (ph + .05, (.2, .2, .2)), (ph + .15, (1, 1, 1)), (1.2, (1, 1, 1))])
        z += h; k += 1
    for c in range(6): tube(f'cable{c}', [(-.2 + c * .02, .45, 1.8 - c * .1), (-.2 + c * .02, .55, 1.0), (-.1 + c * .02, .5, .1)], .008, mat(f'Cable{c % 3}', [0x2f80ed, 0xffc000, 0xe0e0e0][c % 3], 0, .6), rt, 6)
    rest(0)

# ------------------------------------------------------------ plasma ball: glass globe, core, flickering tendrils ('crackle')
def plasma_ball(rt):
    lathe('ps_base', [(0, 0), (.12, 0), (.13, .02), (.09, .12), (.06, .14), (0, .14)], (0, 0, 0), mat('PlasmaBase', 0x111214, .3, .3), rt, 40)
    lathe('ps_globe', [(0, .1), (.06, .11)] + [(.16 * math.sin(a), .29 - .16 * math.cos(a)) for a in [i / 16 * math.pi for i in range(2, 17)]], (0, 0, 0), mat('PlasmaGlass', 0xe6e8ff, 0, .02, alpha=.12, ior=1.5), rt, 48, close_top=False, close_bot=False)
    sphere('ps_core', .025, (0, 0, .29), M_glow('PlasmaCore', 0xffd0ff, 8), rt, 16, 8)
    rnd = random.Random(9)
    for k in range(9):
        g = node(f'tendril{k}', rt, (0, 0, .29), (0, 0, k * .7))
        d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
        pts = []
        for i in range(9):
            t = i / 8
            p = d * (.025 + t * .13) + Vector((rnd.uniform(-.012, .012), rnd.uniform(-.012, .012), rnd.uniform(-.012, .012))) * (1 if 0 < i < 8 else 0)
            pts.append(tuple(p))
        tube(f'arc{k}', pts, .003, M_glow('PlasmaArc', 0xc070ff, 9), g, 4)
        sphere(f'tip{k}', .008, pts[-1], M_glow('PlasmaTip', 0xff80ff, 10), g, 8, 4)
        clip(g, 'crackle', 'rotation_euler', cyck(2.4, [(rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), k * .7 + rnd.uniform(-.4, .4)) for _ in range(4)]))
    rest(0)

# ------------------------------------------------------------ Newton's cradle: 5 balls, end balls swing ('swing')
def newtons_cradle(rt):
    box('nc_base', (.28, .16, .02), (0, 0, .01), mat('NCBase', 0x1a1a1a, .2, .3, coat=.6), rt, bev=.004)
    for sy in (-1, 1):
        tube(f'frame{sy}', [(-.13, sy * .065, .02), (-.13, sy * .065, .22), (.13, sy * .065, .22), (.13, sy * .065, .02)], .004, M_steel(), rt, 8)
    r = .02; L = .15; balls = []
    for k in range(5):
        x = (k - 2) * 2 * r
        p = node(f'pendulum{k}', rt, (x, 0, .22))
        for sy in (-1, 1): stick(f'string{k}{sy}', (0, sy * .065, 0), (0, 0, -L), .0006, mat('String', 0xdddddd, 0, .6), p, 4)
        sphere(f'ball{k}', r, (0, 0, -L - r), mat('Chrome', 0xffffff, 1, .05), p, 24, 12)
        balls.append(p)
    A = .55; D = 1.4
    clip(balls[0], 'swing', 'rotation_euler', [(0, (0, A, 0)), (D * .25, (0, 0, 0)), (D * .75, (0, 0, 0)), (D, (0, A, 0))])
    clip(balls[4], 'swing', 'rotation_euler', [(0, (0, 0, 0)), (D * .25, (0, 0, 0)), (D * .5, (0, -A, 0)), (D * .75, (0, 0, 0)), (D, (0, 0, 0))])
    for k in (1, 2, 3): clip(balls[k], 'swing', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 0))])
    rest(0)

ASSETS = {'ka_dna': dna, 'ka_neuron': neuron, 'ka_atom': atom, 'ka_molecule_caffeine': molecule, 'ka_microscope': microscope,
          'ka_lab_glassware': lab_glassware, 'ka_virus': virus, 'ka_cell_cutaway': cell_cutaway, 'ka_robot_arm': robot_arm,
          'ka_server_rack': server_rack, 'ka_plasma_ball': plasma_ball, 'ka_newtons_cradle': newtons_cradle}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
