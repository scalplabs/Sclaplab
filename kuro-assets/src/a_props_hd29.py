"""Props HD batch 29 (science desk & experiments): tesla coil (arcs flicker), lava lamp (blobs rise & fall), bunsen burner & flask (flame, bubbles),
test-tube rack (one tube fizzes), drinking bird (dips to drink), gyroscope (spins & precesses), pendulum wave (10 bobs out of phase),
dinosaur skull fossil, glass prism (white beam splits to rainbow), potato battery clock (LED blinks), desk trebuchet (fires),
breadboard circuit (LEDs chase).  run: python3 a_props_hd29.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E

def M_lab_glass(): return mat('SX_Glass', 0xffffff, 0, .02, transm=1, double=True)

# ================================================================ 1. tesla coil
def tesla_coil(rt):
    rbox('base', (.3, .3, .06), (0, 0, .03), M_blackgloss(), rt, .01)
    cyl('secondary', .045, .4, (0, 0, .06), mat('SX_Copper', 0xc87a3a, 1, .3, ntex='rough_metal.jpg', nstr=.2), rt, 40)
    for k in range(40): torus(f'wind{k}', .046, .0012, (0, 0, .07 + k * .0095), mat('SX_Copper', 0xc87a3a, 1, .3), rt, 32, 4)
    for k in range(6): torus(f'primary{k}', .1, .003, (0, 0, .07 + k * .012), M_chrome(), rt, 40, 6)
    torus('toroid', .09, .035, (0, 0, .5), M_chrome(), rt, 48, 16)
    cyl('top_cap', .06, .01, (0, 0, .49), M_chrome(), rt, 32)
    arcs = []
    rnd = random.Random(3)
    for k in range(5):
        a = k * 1.2566
        an = node(f'arc{k}', rt, (math.cos(a) * .12, math.sin(a) * .12, .5))
        pts = [Vector((0, 0, 0))]
        for i in range(1, 8):
            pts.append(Vector((math.cos(a) * i * .03 + rnd.uniform(-.015, .015), math.sin(a) * i * .03 + rnd.uniform(-.015, .015), rnd.uniform(-.03, .05))))
        tube(f'bolt{k}', pts, .002, M_glow('SX_Arc', 0xb8a0ff, 20), an, 4)
        arcs.append(an)
    D = 1.0
    for k, an in enumerate(arcs):
        clip(an, 'zap', 'scale', [(i * .05, ((1 if (i + k * 3) % 5 < 2 else .01),) * 3) for i in range(21)], linear=True)
        clip(an, 'zap', 'rotation_euler', [(i * .05, (0, 0, rnd.uniform(-.5, .5))) for i in range(21)], linear=True)
    rest(.05)

# ================================================================ 2. lava lamp
def lava_lamp(rt):
    lathe('base', [(0, 0), (.08, 0), (.05, .14), (.04, .15), (0, .15)], (0, 0, 0), mat('SX_Gold', 0xc8a050, 1, .3), rt, 40)
    lathe('glass', [(0, 0), (.04, 0), (.06, .2), (.045, .38), (.03, .4), (0, .4)], (0, 0, .15), mat('SX_LavaGlass', 0xff8ac8, 0, .05, transm=.7, alpha=.5, emit=0xff6aa8, emit_s=.4), rt, 40)
    lathe('cap', [(0, 0), (.032, 0), (.025, .07), (0, .08)], (0, 0, .55), mat('SX_Gold', 0xc8a050, 1, .3), rt, 32)
    blobs = []
    rnd = random.Random(6)
    for k in range(5):
        b = node(f'blob{k}', rt, (rnd.uniform(-.015, .015), rnd.uniform(-.015, .015), .2))
        sphere(f'blob_m{k}', .02 + k * .003, (0, 0, 0), M_glow('SX_Lava', 0xff3a1a, 3), b, 20, 12, (1, 1, 1.3))
        blobs.append(b)
    sphere('pool', .045, (0, 0, .17), M_glow('SX_Lava', 0xff3a1a, 3), rt, 24, 12, (1, 1, .35))
    D = 4.0
    for k, b in enumerate(blobs):
        ph = k / 5
        keys = []
        for i in range(9):
            t = (i / 8 + ph) % 1
            z = .2 + .3 * (.5 - .5 * math.cos(2 * math.pi * t))
            keys.append((i * D / 8, (b.location.x + .01 * math.sin(i + k), b.location.y, z)))
        clip(b, 'flow', 'location', keys)
        clip(b, 'flow', 'scale', [(i * D / 8, (1 + .2 * math.sin(i * 1.3 + k), 1 + .2 * math.sin(i * 1.3 + k), 1 - .15 * math.sin(i * 1.3 + k))) for i in range(9)])

# ================================================================ 3. bunsen burner & flask
def bunsen_flask(rt):
    lathe('burner_base', [(0, 0), (.05, 0), (.045, .015), (.012, .02), (0, .02)], (0, 0, 0), M_satin(), rt, 32)
    cyl('barrel', .01, .12, (0, 0, .02), M_chrome(), rt, 20)
    torus('collar', .012, .004, (0, 0, .04), M_brass(), rt, 20, 6)
    tube('gas_hose', [Vector((.01, 0, .03)), Vector((.08, 0, .02)), Vector((.2, .05, .01))], .006, mat('SX_Hose', 0xd8a838, 0, .5), rt, 8)
    fl = node('flame', rt, (0, 0, .14))
    lathe('flame_outer', [(0, 0), (.012, .01), (.01, .05), (0, .09)], (0, 0, 0), mat('SX_FlameO', 0x6a8aff, 0, .5, emit=0x4a6aff, emit_s=6, alpha=.5), fl, 16)
    lathe('flame_inner', [(0, 0), (.007, .005), (.005, .025), (0, .04)], (0, 0, 0), mat('SX_FlameI', 0xaaffff, 0, .5, emit=0xaaffff, emit_s=10, alpha=.8), fl, 16)
    for s in range(3):
        a = s * 2.094
        stick(f'tripod_leg{s}', (math.cos(a) * .1, math.sin(a) * .1, 0), (math.cos(a) * .06, math.sin(a) * .06, .2), .004, M_satin(), rt, 6)
    torus('tripod_ring', .06, .004, (0, 0, .2), M_satin(), rt, 32, 6)
    rbox('gauze', (.13, .13, .003), (0, 0, .203), mat('SX_Gauze', 0x8a8a8a, .8, .5, alpha=.85), rt, .001)
    cyl('gauze_center', .03, .0032, (0, 0, .2025), mat('SX_Ceramic', 0xf2f2ee, 0, .8), rt, 24)
    lathe('flask', [(0, 0), (.045, 0), (.055, .03), (.05, .07), (.015, .12), (.014, .17), (.016, .175), (0, .175)], (0, 0, .205), M_lab_glass(), rt, 32)
    lathe('liquid', [(0, .002), (.043, .002), (.052, .03), (.045, .06), (0, .06)], (0, 0, .205), mat('SX_LiquidB', 0x3a8aff, 0, .05, transm=.6, alpha=.8), rt, 32)
    bub = node('bubbles', rt, (0, 0, .21))
    for k in range(8):
        sphere(f'bubble{k}', .004 + (k % 3) * .002, ((k % 3 - 1) * .015, (k % 2 - .5) * .02, .01 + k * .006), mat('SX_Bubble', 0xffffff, 0, .02, transm=.8, alpha=.6), bub, 10, 6)
    D = 1.0
    clip(fl, 'boil', 'scale', [(i * .1, (1 + .08 * math.sin(i * 2.7), 1 + .08 * math.cos(i * 2.3), 1 + .15 * math.sin(i * 3.3))) for i in range(11)])
    clip(bub, 'boil', 'location', [(0, (0, 0, .21)), (D, (0, 0, .25))], linear=True)
    clip(bub, 'boil', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2))], linear=True)

# ================================================================ 4. test-tube rack
def test_tubes(rt):
    wm = M_walnut()
    rbox('rack_base', (.4, .1, .015), (0, 0, .0075), wm, rt, .004)
    rbox('rack_top', (.4, .1, .012), (0, 0, .1), wm, rt, .004)
    for s in (-1, 1): rbox(f'rack_side{s}', (.012, .1, .1), (s * .195, 0, .05), wm, rt, .003)
    cols = [0xd81a3a, 0x2ac86a, 0x1a6ad8, 0xf2c21a, 0xc83ad8, 0x1ac8c8]
    for k, c in enumerate(cols):
        x = -.15 + k * .06
        lathe(f'tube{k}', [(0, 0), (.008, .004), (.011, .012), (.011, .16), (.012, .165), (0, .165)], (x, 0, .015), M_lab_glass(), rt, 20, close_top=False)
        lv = .05 + (k * 37 % 7) * .012
        lathe(f'liq{k}', [(0, .002), (.009, .006), (.0098, .012), (.0098, lv), (0, lv)], (x, 0, .015), mat(f'SX_Liq{k}', c, 0, .05, transm=.5, alpha=.85, emit=c, emit_s=.2), rt, 20)
    fz = node('fizz', rt, (-.15 + 2 * .06, 0, .1))
    for k in range(6): sphere(f'fizz{k}', .003, ((k % 2 - .5) * .006, 0, k * .012), mat('SX_Bubble', 0xffffff, 0, .02, transm=.8, alpha=.6), fz, 8, 6)
    puff = node('vapor', rt, (-.03, 0, .2))
    sphere('vapor_m', .02, (0, 0, 0), mat('SX_Vapor', 0x8ac8ff, 0, .9, alpha=.3), puff, 12, 8)
    stick('dropper', (.25, .05, .0), (.32, .08, .02), .004, M_lab_glass(), rt, 8)
    sculpt('dropper_bulb', [E((.33, .085, .02), 1, (.012, .01, .01))], rt, mat('SX_Bulb', 0xd81a1a, 0, .5), .002, uv=.03)
    D = 1.5
    clip(fz, 'fizz', 'location', [(0, (-.03, 0, .1)), (D, (-.03, 0, .15))], linear=True)
    clip(puff, 'fizz', 'location', [(0, (-.03, 0, .18)), (D, (-.03, .02, .32))], linear=True)
    clip(puff, 'fizz', 'scale', [(0, (.3, .3, .3)), (D, (1.6, 1.6, 1.6))], linear=True)

# ================================================================ 5. drinking bird
def drinking_bird(rt):
    rbox('base', (.1, .06, .01), (0, 0, .005), mat('SX_BirdBase', 0x1a6ad8, 0, .4), rt, .003)
    for s in (-1, 1): stick(f'leg{s}', (s * .03, 0, .01), (s * .012, 0, .14), .003, M_satin(), rt, 6)
    bd = node('bird', rt, (0, 0, .14))
    lathe('body_bulb', [(0, 0), (.025, .005), (.03, .03), (.025, .055), (.004, .065), (0, .065)], (0, 0, -.085), mat('SX_BirdGlass', 0xffffff, 0, .02, transm=1), bd, 24)
    lathe('liquid', [(0, 0), (.026, .006), (.028, .03), (0, .03)], (0, 0, -.083), mat('SX_BirdLiq', 0xd81a5a, 0, .05, transm=.5, emit=0xd81a5a, emit_s=.3), bd, 24)
    stick('neck', (0, 0, -.02), (0, 0, .12), .004, mat('SX_BirdGlass', 0xffffff, 0, .02, transm=1), bd, 10)
    stick('neck_liq', (0, 0, -.02), (0, 0, .06), .0025, mat('SX_BirdLiq', 0xd81a5a, 0, .05), bd, 6)
    sphere('head', .022, (0, 0, .135), mat('SX_BirdHead', 0xd81a5a, 0, .7, ntex='carpet_gray_nrm.jpg', nstr=2), bd, 20, 12)
    cyl('hat', .02, .02, (0, 0, .15), M_blackmatte(), bd, 24)
    cyl('hat_brim', .03, .002, (0, 0, .15), M_blackmatte(), bd, 24)
    sculpt('beak', [E((0, -.03, .13), 1, (.004, .018, .004))], bd, mat('SX_Beak', 0xf6f2e6, 0, .5), .0015, uv=.02)
    for s in (-1, 1): sphere(f'eye{s}', .004, (s * .01, -.018, .14), M_blackgloss(), bd, 8, 6)
    stick('pivot', (-.02, 0, 0), (.02, 0, 0), .002, M_satin(), bd, 6)
    lathe('glass_cup', [(0, 0), (.025, 0), (.03, .07), (.028, .07), (.023, .003), (0, .003)], (0, -.16, 0), M_lab_glass(), rt, 24)
    cyl('water', .027, .05, (0, -.16, .003), mat('SX_Water', 0x8ad0ff, 0, .05, transm=.8, alpha=.6), rt, 24)
    D = 3.0
    clip(bd, 'dip', 'rotation_euler', [(0, (0, 0, 0)), (1.2, (.35, 0, 0)), (1.8, (1.2, 0, 0)), (2.1, (1.25, 0, 0)), (2.4, (-.15, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 6. gyroscope
def gyroscope(rt):
    lathe('pedestal', [(0, 0), (.05, 0), (.04, .01), (.006, .05), (.008, .06), (0, .06)], (0, 0, 0), M_walnut(), rt, 32)
    gy = node('gyro', rt, (0, 0, .1), (0, .5, 0))
    torus('frame_ring', .06, .003, (0, 0, 0), M_chrome(), gy, 48, 8, (math.pi / 2, 0, 0))
    torus('frame_ring2', .06, .003, (0, 0, 0), M_chrome(), gy, 48, 8, (0, math.pi / 2, 0))
    stick('axle', (0, 0, -.07), (0, 0, .07), .003, M_satin(), gy, 8)
    sp = node('rotor', gy, (0, 0, 0))
    cyl('rotor_m', .05, .012, (0, 0, -.006), mat('SX_Brass', 0xc8a050, 1, .25), sp, 48)
    for k in range(6): rbox(f'rotor_spoke{k}', (.045, .004, .0125), (math.cos(k * 1.047) * .022, math.sin(k * 1.047) * .022, 0), mat('SX_BrassD', 0x8a6a30, 1, .35), sp, .001, 1, (0, 0, k * 1.047))
    D = 2.0
    clip(sp, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 40))], linear=True)
    clip(gy, 'spin', 'rotation_euler', [(i * .25, (0, .5, i * math.pi / 4)) for i in range(9)], linear=True)
    gy.rotation_mode = 'ZYX'

# ================================================================ 7. pendulum wave
def pendulum_wave(rt):
    wm = M_walnut()
    rbox('base', (1.0, .3, .03), (0, 0, .015), wm, rt, .008)
    for s in (-1, 1):
        stick(f'post_a{s}', (s * .48, -.12, .03), (s * .48, 0, .7), .012, wm, rt, 8)
        stick(f'post_b{s}', (s * .48, .12, .03), (s * .48, 0, .7), .012, wm, rt, 8)
    stick('top_bar', (-.5, 0, .7), (.5, 0, .7), .01, M_satin(), rt, 10)
    cols = [0xd81a3a, 0xf28a1a, 0xf2c21a, 0x8ac83a, 0x2ac86a, 0x1ac8c8, 0x1a6ad8, 0x5a3ad8, 0xc83ad8, 0xd81a8a]
    D = 6.0
    for k, c in enumerate(cols):
        x = -.4 + k * .09
        L = .55 - k * .03
        p = node(f'pend{k}', rt, (x, 0, .7))
        stick(f'str_a{k}', (0, -.08, 0), (0, 0, -L), .0008, mat('SX_Str', 0xf6f6f2, 0, .5), p, 3)
        stick(f'str_b{k}', (0, .08, 0), (0, 0, -L), .0008, mat('SX_Str', 0xf6f6f2, 0, .5), p, 3)
        sphere(f'bob{k}', .025, (0, 0, -L), mat(f'SX_Bob{k}', c, .3, .25, coat=.8), p, 24, 16)
        n = 12 + k
        clip(p, 'wave', 'rotation_euler', [(i * D / 48, (.35 * math.cos(2 * math.pi * n * i / 48), 0, 0)) for i in range(49)])

# ================================================================ 8. dinosaur skull fossil
def dino_skull(rt):
    lathe('plinth', [(0, 0), (.22, 0), (.2, .04), (0, .04)], (0, 0, 0), mat('SX_Marble', 0x2a2a2e, 0, .2, coat=.6), rt, 40)
    stick('rod', (0, .05, .04), (0, .05, .2), .01, M_satin(), rt, 8)
    bone = mat('SX_Bone', 0xd8c8a0, 0, .7, ntex='concrete_nrm.jpg', nstr=1.5)
    sk = node('skull', rt, (0, 0, .28))
    el = [E((0, .1, .01), 1, (.07, .08, .065)), E((0, -.02, -.005), 1, (.05, .1, .05)), E((0, -.15, -.015), 1, (.035, .09, .035)), E((0, -.24, -.02), 1, (.025, .04, .028))]
    el += [E((0, .15, .045), 1, (.05, .03, .04)), E((0, .02, .045), 1, (.03, .06, .015))]
    for s_ in (-1, 1): el += [E((s_ * .06, .07, .03), -1, (.03, .035, .035)), E((s_ * .045, -.06, .0), -1, (.02, .05, .025)), E((s_ * .07, .14, -.01), -1, (.02, .03, .03))]
    sculpt('cranium', el, sk, bone, .006, uv=.08)
    jaw = node('jaw', sk, (0, .1, -.06))
    sculpt('jaw_m', [E((0, -.12, -.01), 1, (.045, .17, .025)), E((0, .0, 0), 1, (.05, .04, .03))], jaw, bone, .006, uv=.08)
    for k in range(9):
        for s in (-1, 1):
            cyl(f'tooth_u{k}{s}', .007, .035, (s * .035, -.17 + k * .025, -.05), mat('SX_Tooth', 0xf2ead0, 0, .5), sk, 8, r2=.001, rot=(math.pi, 0, 0))
            cyl(f'tooth_l{k}{s}', .006, .03, (s * .032, -.27 + k * .025, .01), mat('SX_Tooth', 0xf2ead0, 0, .5), jaw, 8, r2=.001)
    rbox('plaque', (.14, .005, .04), (0, -.21, .03), M_brass(), rt, .002, 2, (.4, 0, 0))
    text_mesh('plaque_txt', 'KUROSAURUS', .012, (0, -.214, .03), M_blackmatte(), rt, .0003, (math.pi / 2 - .4, 0, 0))
    D = 2.0
    clip(jaw, 'chomp', 'rotation_euler', [(0, (0, 0, 0)), (.6, (-.25, 0, 0)), (1.0, (0, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 9. prism rainbow
def prism(rt):
    rbox('table', (.7, .4, .02), (0, 0, .01), M_blackmatte(), rt, .004)
    pr = extrude_shape('prism_m', [(-.05, 0), (.05, 0), (0, .087)], .08, mat('SX_Prism', 0xffffff, 0, .01, transm=1, ior=1.6), rt)
    pr.location = (0, 0, .02)
    beam = node('beam_in', rt, (-.3, 0, .05))
    rbox('beam_white', (.26, .008, .004), (.13, 0, 0), M_glow('SX_White', 0xffffff, 8), beam, .001, 1, (0, .15, 0))
    cols = [0xff2a2a, 0xff8a1a, 0xffe21a, 0x3aff3a, 0x2a8aff, 0x5a3aff, 0xc83aff]
    rays = node('rays', rt, (.025, 0, .055))
    for k, c in enumerate(cols):
        a = -.05 - k * .045
        rbox(f'ray{k}', (.3, .007, .003), (math.cos(a) * .15, 0, math.sin(a) * .15), M_glow(f'SX_Ray{k}', c, 6), rays, .0008, 1, (0, -a, 0))
    for k, c in enumerate(cols):
        rbox(f'spot{k}', (.02, .1, .001), (.29, 0, .022 + (len(cols) - 1 - k) * .0) if False else (.31 + k * .02, 0, .0205), M_glow(f'SX_Spot{k}', c, 2), rt, .0005, 1)
    rbox('torch', (.1, .04, .04), (-.35, 0, .05), M_blackgloss(), rt, .01, 2, (0, .15, 0))
    D = 2.0
    clip(rays, 'shine', 'scale', [(i * .25, (1 + .03 * math.sin(i * 2), 1, 1)) for i in range(9)])

# ================================================================ 10. potato battery clock
def potato_battery(rt):
    pm = mat('SX_Potato', 0xc8a060, 0, .8, ntex='sand_nrm.jpg', nstr=1)
    rnd = random.Random(2)
    for k in range(3):
        x = -.15 + k * .15
        sculpt(f'potato{k}', [E((x, 0, .04), 1, (.06, .045, .04)), E((x + .03, .01, .045), 1, (.035, .035, .03))], rt, pm, .004, uv=.05)
        for j in range(3): sphere(f'eye{k}{j}', .004, (x + rnd.uniform(-.04, .04), -.04, .04 + rnd.uniform(-.02, .02)), mat('SX_PotEye', 0x6a4a2a, 0, .8), rt, 8, 6)
        rbox(f'zinc{k}', (.006, .02, .05), (x - .025, 0, .08), mat('SX_Zinc', 0xb8bcc2, 1, .35), rt, .001, 1)
        rbox(f'copper{k}', (.006, .02, .05), (x + .025, 0, .08), mat('SX_Copper', 0xc87a3a, 1, .3), rt, .001, 1)
    wires = [((-.125, .0, .105), (-.025, 0, .105), 0xd81a1a), ((.025, 0, .105), (.125, 0, .105), 0xd81a1a), ((.175, 0, .105), (.3, .05, .1), 0x1a1a1a), ((-.175, 0, .105), (-.3, .05, .1), 0xd81a1a)]
    for k, (a, b, c) in enumerate(wires):
        mid = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, max(a[2], b[2]) + .05))
        tube(f'wire{k}', [Vector(a), mid, Vector(b)], .0025, mat(f'SX_Wire{c:x}', c, 0, .4), rt, 6)
        for p in (a, b): rbox(f'clip{k}{p[0]:.2f}', (.012, .008, .015), p, mat('SX_Clip', 0xd8d8d8, .8, .3), rt, .002, 1)
    rbox('clock', (.12, .05, .07), (0, .2, .035), mat('SX_ClockCase', 0xf6f6f6, 0, .4), rt, .01)
    rbox('clock_lcd', (.09, .002, .035), (0, .174, .04), mat('SX_LCD', 0x9ab87a, 0, .3, emit=0xb8e88a, emit_s=.4), rt, .002)
    text_mesh('clock_txt', '1:23', .02, (0, .172, .033), mat('SX_LCDText', 0x1a2a14, 0, .5), rt, .0003)
    led = node('led', rt, (.3, .05, .1))
    cyl('led_dome', .008, .012, (0, 0, 0), M_glow('SX_LED', 0x3aff3a, 10), led, 16)
    D = 1.0
    clip(led, 'blink', 'scale', [(0, (1, 1, 1)), (.45, (1, 1, 1)), (.5, (.01, .01, .01)), (.95, (.01, .01, .01)), (1.0, (1, 1, 1))], linear=True)

# ================================================================ 11. desk trebuchet
def trebuchet(rt):
    wm = M_walnut()
    rbox('base', (.4, .2, .02), (0, 0, .01), wm, rt, .004)
    for s in (-1, 1):
        stick(f'upright_a{s}', (-.08, s * .06, .02), (0, s * .06, .25), .008, wm, rt, 6)
        stick(f'upright_b{s}', (.08, s * .06, .02), (0, s * .06, .25), .008, wm, rt, 6)
    stick('axle', (0, -.07, .25), (0, .07, .25), .004, M_satin(), rt, 8)
    arm = node('arm', rt, (0, 0, .25))
    stick('arm_m', (-.12, 0, 0), (.22, 0, 0), .006, wm, arm, 8)
    cw = node('counterweight', arm, (-.12, 0, 0))
    rbox('cw_box', (.05, .05, .05), (0, 0, -.05), mat('SX_Lead', 0x4a4a4e, .7, .5), cw, .006)
    stick('cw_hang', (0, 0, 0), (0, 0, -.025), .002, M_satin(), cw, 4)
    sl = node('sling', arm, (.22, 0, 0))
    stick('sling_cord', (0, 0, 0), (0, 0, -.08), .0015, mat('SX_Cord', 0xd8c088, 0, .8), sl, 3)
    proj = node('stone', rt, (.0, 0, .02))
    sphere('stone_m', .012, (0, 0, 0), mat('SX_Stone', 0x8a8a84, 0, .8), proj, 12, 8)
    D = 2.0
    clip(arm, 'fire', 'rotation_euler', [(0, (0, -.9, 0)), (.3, (0, -.9, 0)), (.6, (0, 1.2, 0)), (.8, (0, .9, 0)), (D, (0, .9, 0))])
    clip(sl, 'fire', 'rotation_euler', [(0, (0, .9, 0)), (.3, (0, .9, 0)), (.6, (0, -2.0, 0)), (D, (0, -1.2, 0))])
    tipx, tipz = .25 + .22 * math.cos(.9), .25 - .22 * math.sin(.9) - .08
    clip(proj, 'fire', 'location', [(0, (.22 * math.cos(-.9) * -1 + 0, 0, .25 + .22 * math.sin(.9) * 0 + .02)), (.3, (.13, 0, .03)), (.6, (.15, 0, .42)), (1.2, (.9, 0, .5)), (D, (1.6, 0, .02))])
    rest(0)

# ================================================================ 12. breadboard circuit
def breadboard(rt):
    rbox('board', (.17, .055, .01), (0, 0, .005), mat('SX_Board', 0xf6f6f2, 0, .5), rt, .002)
    for i in range(30):
        for j in range(10):
            if j in (4, 5): continue
            rbox(f'h{i}_{j}', (.0015, .0015, .001), (-.078 + i * .0054, -.022 + j * .0049, .0101), M_blackmatte(), rt, .0002, 1) if (i + j) % 2 == 0 else None
    for s in (-1, 1): rbox(f'rail{s}', (.165, .002, .0003), (0, s * .025, .01), mat('SX_Rail' + ('R' if s > 0 else 'B'), 0xd81a1a if s > 0 else 0x1a3ad8, 0, .5), rt, .0001, 1)
    cols = [0xff2a2a, 0xffa21a, 0xffe21a, 0x3aff3a, 0x2a8aff, 0xc83aff]
    leds = []
    for k, c in enumerate(cols):
        x = -.05 + k * .018
        for s in (-1, 1): stick(f'lead{k}{s}', (x + s * .0015, 0, .01), (x + s * .0015, 0, .018), .0004, M_satin(), rt, 3)
        lathe(f'led_off{k}', [(0, 0), (.0028, 0), (.0028, .005), (0, .0075)], (x, 0, .018), mat(f'SX_LedOff{k}', c, 0, .2, transm=.3, alpha=.7), rt, 12)
        l = node(f'led{k}', rt, (x, 0, .021))
        sphere(f'led_glow{k}', .0035, (0, 0, 0), M_glow(f'SX_LedOn{k}', c, 15), l, 10, 6)
        leds.append(l)
    for k in range(4): tube(f'jumper{k}', [Vector((-.07 + k * .01, -.02, .01)), Vector((-.07 + k * .01, -.005, .02)), Vector((-.06 + k * .012, .01, .01))], .0006, mat(f'SX_Jump{k}', [0xd81a1a, 0x1a1a1a, 0xf2c21a, 0x2ac86a][k], 0, .4), rt, 3)
    rbox('chip', (.02, .008, .004), (.065, 0, .012), M_blackmatte(), rt, .0006, 1)
    rbox('battery', (.026, .017, .048), (.12, .0, .024), mat('SX_Batt', 0x1a1a1e, 0, .4), rt, .002)
    rbox('battery_lbl', (.0262, .0172, .02), (.12, 0, .03), mat('SX_BattL', 0xf2c21a, 0, .4), rt, .002)
    D = 1.2
    for k, l in enumerate(leds):
        on = [(i * .1, (1, 1, 1) if (i - k * 2) % 12 in (0, 1, 2) else (.01, .01, .01)) for i in range(13)]
        clip(l, 'chase', 'scale', on, linear=True)

for _k in ('tesla_coil', 'lava_lamp', 'bunsen_flask', 'test_tubes', 'drinking_bird', 'gyroscope', 'pendulum_wave', 'dino_skull', 'prism', 'potato_battery',
           'trebuchet', 'breadboard'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('tesla_coil', 'lava_lamp', 'bunsen_flask', 'test_tubes', 'drinking_bird', 'gyroscope', 'pendulum_wave', 'dino_skull',
                                            'prism', 'potato_battery', 'trebuchet', 'breadboard')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
