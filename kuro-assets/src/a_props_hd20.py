"""Props HD batch 20 (construction & car life): wheelbarrow (rolls), jackhammer (vibrates, dust), scaffold bay, safety gear set,
welding station (arc sparks), brick pallet + trowel, sandbag wall, car dashboard (steering turns, wipers), fuel pump (nozzle, counter),
car-wash brush (spins), tire change (jack lifts), blinking road barrier.  run: python3 a_props_hd20.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_glow, M_walnut)
from a_props_hd2 import sculpt, E
from a_props_hd5 import puffs
from a_props_hd6 import simple_wheel

def M_yellow(): return mat('H20_Yellow', 0xf2b81a, .2, .35, coat=.4)
def M_orange(): return mat('H20_Orange', 0xf26a1a, 0, .4, coat=.3)
def M_steelg(): return mat('H20_Galv', 0xb8bcc2, .9, .35, rtex='rough_metal.jpg')
def M_concrete(): return mat('H20_Concrete', 0xffffff, 0, .9, tex='concrete_col.jpg', ntex='concrete_nrm.jpg')

# ================================================================ 1. wheelbarrow
def wheelbarrow(rt):
    wb = node('barrow', rt, (0, 0, 0))
    tub = mat('WB_Tub', 0x2a6a3a, .3, .35, coat=.4)
    verts = [(-.3, -.25, .25), (.3, -.25, .25), (.35, .35, .3), (-.35, .35, .3), (-.18, -.15, .05), (.18, -.15, .05), (.18, .2, .05), (-.18, .2, .05)]
    faces = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    t = mesh_obj('tub', verts, faces, tub, wb); solidify(t, .006); bevel(t, .01, 2); t.location = (0, 0, .25)
    cyl('sand_fill', .001, .001, (0, 0, 0), M_concrete(), wb, 4)
    sculpt('sand', [E((0, .05, .52), 1, (.25, .25, .06))], wb, mat('WB_Sand', 0xd8b87a, 0, .9, ntex='sand_nrm.jpg', nstr=2), .01, uv=.2)
    for s in (-1, 1):
        stick(f'handle{s}', (s * .22, -.3, .35), (s * .27, 1.0, .55), .016, M_steelg(), wb, 8)
        cyl(f'grip{s}', .02, .12, (s * .27, .95, .53), M_rubber(), wb, 16, rot=(-math.pi / 2 + .2, 0, 0))
        stick(f'leg{s}', (s * .2, .5, .45), (s * .22, .55, 0), .014, M_steelg(), wb, 8)
        stick(f'fork{s}', (s * .06, -.4, .2), (s * .2, -.1, .45), .012, M_steelg(), wb, 8)
    whn, rot = simple_wheel('wheel', wb, (0, -.42, .2), .2, .09, M_steelg(), 6)
    D = 2.0
    clip(wb, 'roll', 'location', [(0, (0, 0, 0)), (D, (0, -.8, 0))], linear=True)
    clip(wb, 'roll', 'rotation_euler', [(0, (-.12, 0, 0)), (D, (-.12, 0, 0))])
    clip(rot, 'roll', 'rotation_euler', [(0, (0, 0, 0)), (D, (.8 / .2, 0, 0))], linear=True)

# ================================================================ 2. jackhammer
def jackhammer(rt):
    jh = node('jackhammer', rt, (0, 0, .2))
    cyl('body', .07, .45, (0, 0, .1), M_yellow(), jh, 32)
    rbox('motor', (.18, .14, .14), (0, 0, .5), M_yellow(), jh, .03)
    rbox('handle_bar', (.55, .04, .04), (0, 0, .7), M_blackmatte(), jh, .015)
    for s in (-1, 1): stick(f'handle_post{s}', (s * .06, 0, .56), (s * .12, 0, .7), .015, M_blackmatte(), jh, 8)
    for s in (-1, 1): cyl(f'grip{s}', .025, .12, (s * .25, 0, .7), M_rubber(), jh, 16, rot=(0, math.pi / 2, 0))
    stick('chisel', (0, 0, .1), (0, 0, -.2), .015, M_steelg(), jh, 12)
    cyl('chisel_tip', .015, .03, (0, 0, -.23), M_steelg(), jh, 12, r2=.002)
    tube('air_hose', [Vector((.08, 0, .5)), Vector((.3, .1, .4)), Vector((.5, .3, .05)), Vector((.9, .4, .03))], .02, M_blackmatte(), rt, 8)
    for k in range(14): crumple(f'rubble{k}', random.Random(k).uniform(.02, .05), (random.Random(k).uniform(-.3, .3), random.Random(k + 2).uniform(-.3, .3), .02), M_concrete(), rt, k, 2, .4)
    rbox('slab_l', (.5, .6, .08), (-.27, 0, .04), M_concrete(), rt, .005, 2, (0, -.05, .02))
    rbox('slab_r', (.5, .6, .08), (.27, 0, .04), M_concrete(), rt, .005, 2, (0, .06, -.03))
    D = 1.0
    clip(jh, 'drill', 'location', [(i * .04, (.003 * math.sin(i * 7), .003 * math.cos(i * 5), .2 + (.015 if i % 2 else 0))) for i in range(26)])
    puffs(rt, (0, 0, .05), 6, 1.0, .25, .04, 'dust_', spread=.15)

# ================================================================ 3. scaffold bay
def scaffold(rt):
    g = M_steelg()
    for x in (-.9, .9):
        for y in (-.4, .4):
            stick(f'std{x}{y}', (x, y, 0), (x, y, 3.6), .024, g, rt, 10)
            rbox(f'baseplate{x}{y}', (.15, .15, .01), (x, y, .005), g, rt, .002)
    for z in (.1, 1.8, 3.5):
        for y in (-.4, .4): stick(f'ledger{z}{y}', (-.9, y, z), (.9, y, z), .02, g, rt, 8)
        for x in (-.9, .9): stick(f'transom{z}{x}', (x, -.4, z), (x, .4, z), .02, g, rt, 8)
    for y in (-.4, .4): stick(f'brace{y}', (-.9, y, .1), (.9, y, 1.8), .018, g, rt, 8)
    plank = mat('SC_Plank', 0xffffff, 0, .7, tex='wood_pine_col.jpg', ntex='wood_pine_nrm.jpg')
    for z in (1.82, 3.52):
        for k in range(3): rbox(f'board{z}{k}', (1.9, .25, .04), (0, -.27 + k * .27, z + .02), plank, rt, .005)
        rbox(f'toe_board{z}', (1.9, .02, .15), (0, -.41, z + .1), mat('SC_Toe', 0xf2c21a, 0, .4), rt, .005)
        if z < 2: stick(f'guardrail{z}', (-.9, -.4, z + 1.0), (.9, -.4, z + 1.0), .02, g, rt, 8)
    for k in range(10): sphere(f'coupler{k}', .035, ((k % 2) * 1.8 - .9, (k // 5) * .8 - .4, .1 + (k // 2 % 3) * 1.7), g, rt, 10, 6)
    stick('ladder_l', (.6, .55, 0), (.6, .45, 1.85), .02, M_yellow(), rt, 8)
    stick('ladder_r', (.85, .55, 0), (.85, .45, 1.85), .02, M_yellow(), rt, 8)
    for k in range(7): stick(f'rung{k}', (.6, .55 - k * .015, .2 + k * .25), (.85, .55 - k * .015, .2 + k * .25), .012, M_yellow(), rt, 6)
    rbox('net', (1.9, .01, 1.7), (0, .43, 2.7), mat('SC_Net', 0x2a8a3a, 0, .8, alpha=.5, double=True), rt, .002)

# ================================================================ 4. safety gear
def safety_gear(rt):
    rbox('bench', (.8, .4, .05), (0, 0, .45), M_walnut(), rt, .01)
    for k in range(4): stick(f'bench_leg{k}', ((k % 2 - .5) * .7, (k // 2 - .5) * .3, 0), ((k % 2 - .5) * .7, (k // 2 - .5) * .3, .43), .02, M_steelg(), rt, 8)
    hh = node('hardhat', rt, (-.2, 0, .475))
    lathe('hat_shell', [(0, .0), (.14, .0), (.15, .01), (.12, .02), (.11, .1), (.06, .15), (0, .16)], (0, 0, 0), M_yellow(), hh, 40).scale = (1, 1.2, 1)
    rbox('hat_ridge', (.02, .26, .02), (0, 0, .15), M_yellow(), hh, .008)
    rbox('hat_brim', (.12, .06, .008), (0, -.17, .01), M_yellow(), hh, .02)
    text_mesh('hat_logo', 'KURO', .025, (0, -.155, .07), M_blackmatte(), hh, .0005, (math.pi / 2 - .3, 0, 0))
    vest = node('vest', rt, (.15, 0, .48))
    rbox('vest_body', (.36, .3, .015), (0, 0, .0), mat('SG_Hivis', 0xd8f21a, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=.8, emit=0x6a7a0a, emit_s=.4), vest, .02)
    for k in range(2): rbox(f'reflector{k}', (.37, .04, .002), (0, -.06 + k * .12, .009), mat('SG_Reflect', 0xd8d8d8, 1, .15), vest, .003)
    sculpt('gloves', [E((.05, .12, .47), 1, (.05, .07, .015)), E((.1, .12, .47), 1, (.05, .07, .015))], rt, mat('SG_Glove', 0xc8a878, 0, .8, ntex='leather_brown_nrm.jpg'), .004, uv=.05)
    lathe('goggles_l', [(0, 0), (.03, 0), (.03, .015), (0, .015)], (-.32, .1, .47), mat('SG_Goggle', 0xd8f0ff, 0, .05, transm=.8), rt, 24)
    lathe('goggles_r', [(0, 0), (.03, 0), (.03, .015), (0, .015)], (-.25, .1, .47), mat('SG_Goggle', 0xd8f0ff, 0, .05, transm=.8), rt, 24)
    sculpt('boot_l', [E((-.15, -.05, .06), 1, (.05, .14, .06)), E((-.15, .04, .15), 1, (.05, .06, .12))], rt, mat('SG_Boot', 0x3a2414, 0, .4, coat=.3, ntex='leather_brown_nrm.jpg'), .005, uv=.1)
    sculpt('boot_r', [E((-.03, -.05, .06), 1, (.05, .14, .06)), E((-.03, .04, .15), 1, (.05, .06, .12))], rt, mat('SG_Boot', 0x3a2414, 0, .4, coat=.3), .005, uv=.1)

# ================================================================ 5. welding station
def welding_station(rt):
    rbox('table', (1.0, .6, .03), (0, 0, .8), M_steelg(), rt, .004)
    for k in range(4): stick(f'tleg{k}', ((k % 2 - .5) * .9, (k // 2 - .5) * .5, 0), ((k % 2 - .5) * .9, (k // 2 - .5) * .5, .78), .025, M_blackmatte(), rt, 8)
    rbox('plate_a', (.3, .2, .01), (-.15, 0, .82), mat('WS_Plate', 0x6a6e74, .9, .45, rtex='rough_metal.jpg'), rt, .002)
    rbox('plate_b', (.3, .2, .01), (.15, 0, .82), mat('WS_Plate', 0x6a6e74, .9, .45, rtex='rough_metal.jpg'), rt, .002)
    bead = node('bead', rt, (0, -.1, .826)); bead.scale = (1, .001, 1)
    for k in range(20): sphere(f'bead{k}', .006, (0, k * .01, 0), mat('WS_Bead', 0x8a6a4a, 1, .4), bead, 8, 6, (1.4, 1, .6))
    rbox('welder', (.3, .45, .35), (.7, 0, .175), mat('WS_Machine', 0x1a4aa8, .3, .35, coat=.4), rt, .02)
    rbox('welder_panel', (.005, .3, .2), (.548, 0, .2), M_blackgloss(), rt, .005)
    cyl('knob', .03, .02, (.545, -.05, .25), M_satin(), rt, 24, rot=(0, -math.pi / 2, 0))
    tube('cable', [Vector((.55, .1, .15)), Vector((.4, .3, .3)), Vector((.1, .2, .85)), Vector((.0, .0, .9))], .012, M_blackmatte(), rt, 8)
    torch = node('torch', rt, (0, -.1, .87), (.5, 0, 0))
    cyl('torch_body', .015, .15, (0, 0, 0), M_blackmatte(), torch, 16)
    cyl('torch_nozzle', .012, .03, (0, 0, -.03), M_chrome(), torch, 16)
    arc = node('arc', rt, (0, -.1, .83)); arc.scale = (.001,) * 3
    sphere('arc_core', .015, (0, 0, 0), M_glow('WS_Arc', 0xd8f0ff, 60), arc, 12, 8)
    rnd = random.Random(1)
    for k in range(20):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0, 1))).normalized()
        tube(f'spark{k}', [Vector((0, 0, 0)), d * rnd.uniform(.05, .15)], .0015, M_glow('WS_Spark', 0xffc86a, 30), arc, 3)
    sculpt('mask', [E((-.35, .15, .9), 1, (.11, .06, .13))], rt, mat('WS_Mask', 0x1a1a1a, 0, .3, coat=.5), .005, uv=.1)
    rbox('mask_lens', (.08, .005, .04), (-.35, .09, .92), mat('WS_Lens', 0x2a5a2a, 0, .05, coat=1), rt, .004)
    lathe('gas_bottle', [(0, 0), (.09, 0), (.09, .9), (.04, 1.0), (.03, 1.05), (0, 1.05)], (.7, .45, 0), mat('WS_Gas', 0x3a6a3a, .3, .35), rt, 32)
    D = 2.0
    clip(torch, 'weld', 'location', [(0, (0, -.1, .87)), (D, (0, .1, .87))], linear=True)
    clip(arc, 'weld', 'location', [(0, (0, -.1, .83)), (D, (0, .1, .83))], linear=True)
    clip(bead, 'weld', 'scale', [(0, (1, .001, 1)), (D, (1, 1, 1))], linear=True)
    clip(arc, 'weld', 'scale', [(i * .05, (1 + .3 * math.sin(i * 4.1),) * 3) for i in range(41)])

# ================================================================ 6. brick pallet
def brick_pallet(rt):
    pine = mat('BP_Pallet', 0xffffff, 0, .8, tex='wood_pine_col.jpg', ntex='wood_pine_nrm.jpg')
    for k in range(5): rbox(f'slat{k}', (1.0, .14, .02), (0, -.42 + k * .21, .12), pine, rt, .004)
    for k in range(3): rbox(f'runner{k}', (.1, 1.0, .1), (-.45 + k * .45, 0, .05), pine, rt, .006)
    brick = mat('BP_Brick', 0xa8482a, 0, .85, ntex='concrete_nrm.jpg', nstr=1.5)
    for layer in range(6):
        rot = layer % 2
        for i in range(4):
            for j in range(4):
                if rot: rbox(f'b{layer}{i}{j}', (.21, .1, .065), (-.33 + i * .22, -.33 + j * .22, .165 + layer * .068), brick, rt, .006)
                else: rbox(f'b{layer}{i}{j}', (.1, .21, .065), (-.33 + i * .22, -.33 + j * .22, .165 + layer * .068), brick, rt, .006)
    for s in (-1, 1): rbox(f'band{s}', (1.0, .02, .002), (0, s * .2, .57), mat('BP_Band', 0x1a4aa8, 0, .4), rt, .001)
    lathe('mortar_tub', [(0, 0), (.2, 0), (.25, .2), (.24, .2), (.19, .01), (0, .01)], (.8, .3, 0), mat('BP_Tub', 0x1a1a1a, 0, .5), rt, 32)
    cyl('mortar', .23, .01, (.8, .3, .15), mat('BP_Mortar', 0xa8a49a, 0, .9, ntex='sand_nrm.jpg', nstr=2), rt, 32)
    tr = node('trowel', rt, (.8, .3, .2), (.3, 0, .4))
    rbox('trowel_blade', (.08, .15, .003), (0, 0, 0), M_steelg(), tr, .02)
    stick('trowel_neck', (0, .06, .002), (0, .09, .05), .004, M_steelg(), tr, 6)
    cyl('trowel_handle', .012, .1, (0, .09, .05), M_walnut(), tr, 12, rot=(-math.pi / 2, 0, 0))
    D = 1.6
    clip(tr, 'scoop', 'location', [(0, (.8, .3, .2)), (.5, (.8, .3, .16)), (.9, (.7, .15, .35)), (D, (.8, .3, .2))])
    clip(tr, 'scoop', 'rotation_euler', [(0, (.3, 0, .4)), (.5, (.1, 0, .4)), (.9, (.6, 0, .2)), (D, (.3, 0, .4))])

# ================================================================ 7. sandbag wall
def sandbag_wall(rt):
    m = mat('SB_Burlap', 0xc8a878, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=2.5)
    rnd = random.Random(2)
    for row in range(4):
        for k in range(5 - (row % 2)):
            x = -.9 + k * .45 + (row % 2) * .225
            sculpt(f'bag{row}{k}', [E((x, 0, .07 + row * .13), 1, (.24, .15, .075)), E((x - .2, 0, .07 + row * .13), 1, (.06, .1, .05))], rt, m, .013, uv=.2)
            tube(f'tie{row}{k}', [Vector((x - .25, -.02, .07 + row * .13)), Vector((x - .29, -.05, .06 + row * .13))], .008, mat('SB_Twine', 0x8a6a4a, 0, .8), rt, 4)
    rbox('sign', (.5, .02, .3), (0, -.17, .75), mat('SB_Sign', 0xf2c21a, 0, .4), rt, .01)
    text_mesh('sign_txt', 'CAUTION', .06, (0, -.182, .73), M_blackmatte(), rt, .0008)
    stick('shovel_handle', (.7, -.3, 0), (.9, -.25, .9), .016, M_walnut(), rt, 8)
    rbox('shovel_blade', (.2, .02, .25), (.68, -.3, .12), M_steelg(), rt, .02, 3, (0, -.2, 0))

# ================================================================ 8. car dashboard
def car_dashboard(rt):
    dash = mat('CD_Dash', 0x1a1a1e, 0, .6, ntex='leather_black_nrm.jpg', nstr=.6)
    rbox('dash_body', (1.5, .5, .3), (0, .3, .8), dash, rt, .06)
    rbox('dash_top', (1.5, .3, .05), (0, .45, .97), dash, rt, .03, 3, (-.2, 0, 0))
    rbox('cluster_hood', (.4, .15, .1), (-.35, .1, .98), dash, rt, .04)
    rbox('cluster', (.36, .01, .13), (-.35, .07, .9), mat('CD_Cluster', 0x0a0a1a, 0, .2, emit=0x3a8aff, emit_s=.8), rt, .02)
    for k, x in enumerate((-.43, -.27)): torus(f'gauge{k}', .05, .004, (x, .064, .9), M_glow('CD_Gauge', 0x8ad8ff, 4), rt, 32, 4, (math.pi / 2, 0, 0))
    rbox('screen', (.3, .02, .18), (.1, .1, .95), M_blackgloss(), rt, .02, 3, (-.15, 0, 0))
    rbox('screen_map', (.28, .002, .16), (.1, .088, .95), mat('CD_Map', 0x2a4a3a, 0, .3, emit=0x3a8a5a, emit_s=.6), rt, .015, 2, (-.15, 0, 0))
    for k in range(4): rbox(f'vent{k}', (.12, .02, .05), (-.6 + k * .4 if k < 2 else .35 + (k - 2) * .3, .06, .85), M_satin(), rt, .01)
    for k in range(6): cyl(f'btn{k}', .012, .01, (.0 + k * .04, .07, .78), M_satin(), rt, 16, rot=(math.pi / 2, 0, 0))
    col = node('column', rt, (-.35, .05, .8), (-1.87, 0, 0))
    cyl('column_m', .04, .2, (0, 0, -.2), dash, col, 20)
    sw = node('steering', col, (0, 0, -.22))
    torus('wheel_rim', .19, .02, (0, 0, 0), mat('CD_Leather', 0x2a2a2a, 0, .5, ntex='leather_black_nrm.jpg'), sw, 64, 12)
    for a in (0, 2.4, 3.9): stick(f'spoke{a}', (0, 0, 0), (math.cos(a) * .18, math.sin(a) * .18, 0), .018, dash, sw, 8)
    cyl('hub', .06, .04, (0, 0, -.02), dash, sw, 32)
    text_mesh('hub_logo', 'K', .03, (0, 0, -.025), M_chrome(), sw, .0005, (math.pi, 0, 0))
    ws = rbox('windshield', (1.5, .01, .6), (0, .6, 1.25), mat('CD_Glass', 0xd8e8f2, 0, .02, transm=.9, ior=1.5), rt, .03, 3, (-.7, 0, 0))
    wipers = []
    for k, x in enumerate((-.35, .25)):
        w = node(f'wiper{k}', rt, (x, .55, 1.0), (-.7, 0, 0))
        rbox(f'wiper_arm{k}', (.5, .01, .01), (.25, 0, 0), M_blackmatte(), w, .003)
        rbox(f'wiper_blade{k}', (.45, .02, .015), (.25, -.012, 0), M_rubber(), w, .004)
        wipers.append(w)
    rbox('gear_console', (.25, .5, .2), (0, -.2, .55), dash, rt, .04)
    stick('gear_lever', (0, -.15, .65), (0, -.17, .78), .01, M_satin(), rt, 8)
    sphere('gear_knob', .03, (0, -.17, .8), M_blackgloss(), rt, 16, 10)
    rbox('air_freshener', (.04, .004, .06), (0, .4, 1.3), mat('CD_Pine', 0x2a8a3a, 0, .6), rt, .005)
    D = 2.0
    clip(sw, 'drive', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, .8)), (1.2, (0, 0, -.5)), (D, (0, 0, 0))])
    for w in wipers:
        clip(w, 'drive', 'rotation_euler', [(i * .25, (-.7, (1.3 if i % 2 else 0), 0)) for i in range(9)])

# ================================================================ 9. fuel pump
def fuel_pump(rt):
    rbox('island', (.8, .5, .15), (0, 0, .075), M_concrete(), rt, .02)
    rbox('pump', (.55, .3, 1.5), (0, 0, .9), mat('FP_Body', 0xf2f2ee, 0, .3, coat=.5), rt, .02)
    rbox('pump_band', (.56, .31, .1), (0, 0, 1.55), mat('FP_Green', 0x1a8a4a, 0, .3, coat=.5), rt, .01)
    text_mesh('brand', 'KURO OIL', .06, (0, -.157, 1.53), mat('FP_White', 0xffffff, 0, .3), rt, .0008)
    rbox('display', (.4, .01, .25), (0, -.152, 1.2), M_blackgloss(), rt, .01)
    disp = node('digits', rt, (.08, -.158, 1.24))
    text_mesh('price_label', 'L', .03, (-.2, -.158, 1.24), M_glow('FP_LCD', 0x6aff8a, 4), rt, .0003)
    cnt = node('counter', rt, (0, -.159, 1.16)); cnt.scale = (.001, 1, 1)
    rbox('counter_bar', (.3, .002, .02), (.15, 0, 0), M_glow('FP_Bar', 0x6aff8a, 6), cnt, .001)
    for k in range(3): rbox(f'grade_btn{k}', (.1, .02, .05), (-.15 + k * .15, -.155, 1.0), mat(f'FP_Grade{k}', [0xf2c21a, 0xd81a1a, 0x1a1a1a][k], 0, .3), rt, .01)
    rbox('holster', (.1, .06, .15), (.2, -.17, .9), M_blackmatte(), rt, .01)
    nz = node('nozzle', rt, (.2, -.2, .92))
    rbox('nozzle_body', (.04, .14, .08), (0, -.03, 0), M_blackmatte(), nz, .015)
    stick('nozzle_spout', (0, -.1, .0), (0, -.2, -.05), .01, M_satin(), nz, 8)
    tube('hose', [Vector((.2, -.1, .95)), Vector((.3, -.35, .5)), Vector((.25, -.5, .3)), Vector((.2, -.2, .9))], .015, M_blackmatte(), rt, 8)
    D = 3.0
    clip(nz, 'fuel', 'location', [(0, (.2, -.2, .92)), (.5, (.2, -.2, .92)), (1.0, (.3, -.6, .8)), (D, (.3, -.6, .8))])
    clip(nz, 'fuel', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.0, (-.8, 0, .3)), (D, (-.8, 0, .3))])
    clip(cnt, 'fuel', 'scale', [(0, (.001, 1, 1)), (1.0, (.001, 1, 1)), (D, (1, 1, 1))], linear=True)

# ================================================================ 10. car-wash brush
def carwash_brush(rt):
    for s in (-1, 1): rbox(f'gantry_leg{s}', (.15, .3, 2.4), (s * 1.2, 0, 1.2), M_steelg(), rt, .02)
    rbox('gantry_top', (2.6, .3, .2), (0, 0, 2.45), M_steelg(), rt, .02)
    rbox('sign', (1.2, .05, .3), (0, -.18, 2.45), mat('CW_Sign', 0x1a6ad8, 0, .3, emit=0x1a4aa8, emit_s=.5), rt, .02)
    text_mesh('sign_txt', 'KURO WASH', .12, (0, -.207, 2.41), M_glow('CW_White', 0xffffff, 4), rt, .001)
    brushes = []
    for k, (x, col) in enumerate(((-.8, 0x1a6ad8), (.8, 0xd81a3a))):
        b = node(f'brush{k}', rt, (x, 0, 1.15))
        stick(f'axle{k}', (0, 0, -1.1), (0, 0, 1.2), .03, M_satin(), b, 8)
        for j in range(16):
            for h in range(6):
                a = j * .393 + h * .2
                stick(f'bristle{k}{j}{h}', (0, 0, -1.0 + h * .36), (math.cos(a) * .35, math.sin(a) * .35, -1.0 + h * .36 + .02), .03, mat(f'CW_Bristle{k}', col, 0, .7), b, 4)
        brushes.append(b)
    rbox('top_brush_frame', (2.3, .2, .1), (0, .3, 2.2), M_steelg(), rt, .02)
    for k in range(5): puffs(rt, (-1.0 + k * .5, -.2, 2.3), 2, 2.0, -1.5, .05, f'spray{k}_', t0=k * .2, spread=.1)
    D = 1.0
    for k, b in enumerate(brushes):
        clip(b, 'wash', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * math.pi * (1 if k else -1)))], linear=True)

# ================================================================ 11. tire change
def tire_change(rt):
    jk = node('jack', rt, (0, 0, 0))
    rbox('jack_base', (.15, .35, .04), (0, 0, .02), mat('JK_Red', 0xc81a1a, .2, .35, coat=.4), jk, .01)
    lift = node('jack_lift', jk, (0, 0, .04))
    for s in (-1, 1):
        stick(f'scissor_a{s}', (s * .05, -.12, 0), (s * .05, .12, .2), .012, mat('JK_Red', 0xc81a1a, .2, .35), lift, 6)
        stick(f'scissor_b{s}', (s * .05, .12, 0), (s * .05, -.12, .2), .012, mat('JK_Red', 0xc81a1a, .2, .35), lift, 6)
    pad = node('jack_pad', jk, (0, 0, .25))
    rbox('pad_m', (.1, .1, .03), (0, 0, 0), M_blackmatte(), pad, .01)
    stick('jack_screw', (0, -.2, .14), (0, .2, .14), .008, M_satin(), jk, 8)
    for k in range(3):
        t = node(f'tire{k}', rt, (.6, -.3 + k * 0, .1 + k * .2))
        torus(f'tire_m{k}', .24, .1, (0, 0, 0), mat('JK_Tire', 0x1a1a1a, 0, .8, ntex='carpet_gray_nrm.jpg', nstr=2), t, 48, 16)
        t.scale = (1, 1, .9)
    wheel = node('spare', rt, (-.5, -.2, .33), (0, math.pi / 2, 0))
    torus('spare_tire', .25, .09, (0, 0, 0), mat('JK_Tire', 0x1a1a1a, 0, .8), wheel, 48, 16)
    cyl('spare_rim', .2, .14, (0, 0, -.07), M_satin(), wheel, 40)
    for k in range(5): cyl(f'lug{k}', .012, .03, (math.cos(k * 1.257) * .06, math.sin(k * 1.257) * .06, .07), M_chrome(), wheel, 6)
    wr = node('lug_wrench', rt, (-.2, .3, .01), (0, 0, .5))
    stick('wrench_a', (-.25, 0, 0), (.25, 0, 0), .01, M_satin(), wr, 8)
    stick('wrench_b', (0, -.25, 0), (0, .25, 0), .01, M_satin(), wr, 8)
    rbox('warning_tri', (.35, .02, .3), (.2, .6, .15), mat('JK_Tri', 0xd81a1a, 0, .3, emit=0x8a0a0a, emit_s=.5), rt, .02, 3, (0, 0, math.pi / 4 * 0))
    D = 2.0
    clip(lift, 'lift', 'scale', [(0, (1, 1, .4)), (D, (1, 1, 1))])
    clip(pad, 'lift', 'location', [(0, (0, 0, .13)), (D, (0, 0, .25))])

# ================================================================ 12. road barrier
def road_barrier(rt):
    stripe = mat('RB_White', 0xf6f6f2, 0, .4, coat=.3)
    red = mat('RB_Red', 0xd81a1a, 0, .4, coat=.3)
    lamps = []
    for k in range(3):
        x = -1.2 + k * 1.2
        bar = node(f'barrier{k}', rt, (x, 0, 0))
        for s in (-1, 1):
            stick(f'leg_a{k}{s}', (s * .5, -.2, 0), (s * .5, 0, .9), .02, M_steelg(), bar, 6)
            stick(f'leg_b{k}{s}', (s * .5, .2, 0), (s * .5, 0, .9), .02, M_steelg(), bar, 6)
        for z in (.5, .8):
            for j in range(6): rbox(f'stripe{k}{z}{j}', (.17, .02, .15), (-.425 + j * .17, 0, z), red if j % 2 else stripe, bar, .004, 2, (0, (.6 if j % 2 else -.6) * 0, 0))
        l = node(f'lamp{k}', bar, (0, 0, .95))
        cyl(f'lamp_base{k}', .04, .04, (0, 0, -.04), M_blackmatte(), l, 16)
        sphere(f'lamp_dome{k}', .06, (0, 0, .03), mat('RB_AmberOff', 0xf2a81a, 0, .2, transm=.5, coat=1), l, 16, 10, (1, 1, .9))
        glow = node(f'glow{k}', l, (0, 0, .03)); glow.scale = (.001,) * 3
        sphere(f'glow_m{k}', .055, (0, 0, 0), M_glow('RB_Amber', 0xffa81a, 20), glow, 12, 8)
        lamps.append(glow)
    rbox('detour', (.6, .03, .4), (1.2, .4, .2), mat('RB_Orange', 0xf26a1a, 0, .3, coat=.3), rt, .02, 3, (.3, 0, 0))
    text_mesh('detour_txt', 'DETOUR', .08, (1.2, .38, .2), M_blackmatte(), rt, .0008, (math.pi / 2 + .3, 0, 0))
    for k in range(4): lathe(f'cone{k}', [(0, 0), (.15, 0), (.15, .02), (.1, .02), (.03, .5), (0, .5)], (-1.6 + k * .3, -.8, 0), M_orange(), rt, 4 if False else 24)
    D = 1.2
    for k, g in enumerate(lamps):
        on = .0 if k % 2 == 0 else .6
        clip(g, 'blink', 'scale', [(0, (.001,) * 3), (on, (.001,) * 3), (on + .02, (1, 1, 1)), (on + .5, (1, 1, 1)), (on + .52, (.001,) * 3), (D, (.001,) * 3)] if on else [(0, (1, 1, 1)), (.5, (1, 1, 1)), (.52, (.001,) * 3), (D - .02, (.001,) * 3), (D, (1, 1, 1))])

for _k in ('wheelbarrow', 'jackhammer', 'scaffold', 'safety_gear', 'welding_station', 'brick_pallet', 'sandbag_wall', 'car_dashboard',
           'fuel_pump', 'carwash_brush', 'tire_change', 'road_barrier'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('wheelbarrow', 'jackhammer', 'scaffold', 'safety_gear', 'welding_station', 'brick_pallet',
                                            'sandbag_wall', 'car_dashboard', 'fuel_pump', 'carwash_brush', 'tire_change', 'road_barrier')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
