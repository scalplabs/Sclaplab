"""Batch 35: lived-in clutter & Korean street detail kits. These are the small things that stop a set looking empty:
messy desk, paper piles, moving boxes, entrance shoes, laundry, plastic stools, soju crates, AC outdoor units, gas meters,
power-strip cable mess, windowsill herbs, cork board.  run: python3 a_clutter.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector
from a_buildings import T, M_steel, M_conc

KO = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
def ktext(name, s, size, loc, m, parent, depth=.002, rot=(math.pi / 2, 0, 0)):
    o = text(name, s, size, loc, m, parent, depth, rot=rot)
    try: o.data.font = bpy.data.fonts.load(KO, check_existing=True)
    except Exception: pass
    return o
def node(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; o.rotation_euler = rot; return o
PAPER = lambda: mat('Paper', 0xf4f1ea, 0, .8)
CARD = lambda: mat('Cardboard', 0xb98d5a, 0, .85)
TAPE = lambda: mat('Tape', 0xd9c28a, 0, .3, alpha=.85)

# ------------------------------------------------------------ messy desk top ('notes': sticky notes flutter)
def desk_clutter(rt):
    rnd = random.Random(3)
    box('desk_top', (1.3, .7, .03), (0, 0, .735), T('wood_oak'), rt, bev=.005)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'leg{sx}{sy}', (.04, .04, .72), (sx * .6, sy * .3, .36), M_steel(), rt)
    z = .75
    cols = [0xffe26a, 0xff9ab8, 0x8fe3c8, 0x9ac8ff]
    mon = node('monitor', rt, (0, .2, z))
    box('mon_screen', (.62, .025, .37), (0, 0, .33), mat('MonBlack', 0x111214, 0, .3), mon, bev=.01)
    box('mon_glow', (.58, .002, .33), (0, -.014, .33), mat('MonGlow', 0x203040, 0, .2, emit=0x4a90c0, emit_s=1.2), mon)
    cyl('mon_neck', .02, .15, (0, .02, 0), M_steel(), mon, 12); box('mon_foot', (.22, .16, .012), (0, .02, .006), M_steel(), mon, bev=.004)
    notes = []
    for k in range(7):
        x = -.29 + (k % 4) * .19 if k < 4 else -.28 + (k - 4) * .2
        zz = .5 if k < 4 else .42
        if k >= 4: x = .33 if k == 4 else (-.33 if k == 5 else .33); zz = .4 if k != 6 else .25
        n = node(f'sticky{k}', mon, (x, -.016, zz), (0, rnd.uniform(-.2, .2), 0))
        box(f'sticky_paper{k}', (.07, .002, .07), (0, 0, -.035), mat(f'Sticky{k % 4}', cols[k % 4], 0, .8), n)
        clip(n, 'notes', 'rotation_euler', cyc_keys(2.0 + k * .2, [(0, n.rotation_euler.y, 0), (-.35, n.rotation_euler.y, 0)]))
    box('keyboard', (.44, .14, .02), (0, -.12, z + .01), mat('KbWhite', 0xe8e8e6, 0, .5), rt, bev=.006)
    sphere('mouse', .03, (.33, -.12, z + .012), mat('KbWhite', 0xe8e8e6, 0, .5), rt, 16, 10, (1, 1.6, .55))
    cup = lathe('pen_cup', [(.035, 0), (.037, .1), (.033, .1), (.031, .005)], (-.5, .12, z), mat('CupTeal', 0x15aba4, 0, .4), rt, 24)
    for k, col in enumerate((0x1a1a1a, 0xd02020, 0x2050d0, 0xf0c020)):
        a = k * 1.6; cyl(f'pen{k}', .005, .15, (-.5 + math.cos(a) * .012, .12 + math.sin(a) * .012, z + .01), mat(f'Pen{k}', col, 0, .4), rt, 8, rot=(math.sin(a) * .15, math.cos(a) * .15, 0))
    lathe('coffee', [(.04, 0), (.044, .1), (.04, .1), (.038, .005)], (.5, .05, z), mat('MugWhite', 0xf2f0ea, 0, .3), rt, 24)
    cyl('coffee_liquid', .038, .002, (.5, .05, z + .085), mat('Coffee', 0x3a2214, 0, .1), rt, 24)
    torus('mug_handle', .025, .007, (.545, .05, z + .05), mat('MugWhite', 0xf2f0ea, 0, .3), rt, 16, 8, rot=(math.pi / 2, 0, 0))
    torus('coffee_ring', .04, .003, (.42, -.2, z + .001), mat('Ring', 0x8a6040, 0, .6, alpha=.5), rt, 32, 4, rot=(0, 0, 0))
    for k in range(4):
        crumple(f'crumple{k}', .03, (-.35 + k * .05 + rnd.uniform(-.02, .02), -.25 + rnd.uniform(-.03, .03), z + .025), PAPER(), rt, seed=k, sub=2, amt=.4)
    for k in range(5): box(f'doc{k}', (.21, .297, .002), (-.38 + rnd.uniform(-.02, .02), -.02, z + .002 + k * .003), PAPER(), rt, rot=(0, 0, rnd.uniform(-.25, .25)))
    pts = [Vector((.2, .28, z + .003)), Vector((.35, .1, z + .003)), Vector((.25, -.05, z + .003)), Vector((.45, -.25, z + .003)), Vector((.4, -.33, z + .02)), Vector((.45, -.36, z - .2))]
    tube('charge_cable', pts, .003, mat('Cable', 0xf0f0f0, 0, .4), rt, 6)
    box('phone', (.075, .155, .008), (.12, -.25, z + .004), mat('PhoneBlack', 0x15161a, 0, .2, coat=.8), rt, bev=.004, rot=(0, 0, .3))

def cyc_keys(dur, vals):
    n = len(vals); return [(dur * i / n, vals[i]) for i in range(n)] + [(dur, vals[0])]

# ------------------------------------------------------------ paper piles ('scatter': top sheets fly off)
def paper_piles(rt):
    rnd = random.Random(5)
    for p, (x, y, n) in enumerate(((-.3, 0, 40), (.05, .05, 60), (.35, -.05, 30))):
        for k in range(n):
            box(f'pile{p}_{k}', (.21, .297, .0012), (x + rnd.uniform(-.008, .008), y + rnd.uniform(-.008, .008), .0006 + k * .0013), PAPER(), rt, rot=(0, 0, rnd.uniform(-.06, .06)))
        if p == 1:
            for j, col in enumerate((0xd94848, 0x3a80d0)):
                box(f'folder{j}', (.225, .31, .004), (x, y, .0006 + (20 + j * 15) * .0013), mat(f'Folder{j}', col, 0, .6), rt)
        clipz = .0006 + n * .0013
        bc = node(f'binder{p}', rt, (x, y - .14, clipz))
        box(f'binder_clip{p}', (.05, .012, .006), (0, 0, .003), mat('ClipBlack', 0x111111, 0, .3), bc)
        for sx in (-1, 1): torus(f'binder_arm{p}{sx}', .012, .0015, (sx * .015, -.008, .012), M_steel(), bc, 12, 4, rot=(0, math.pi / 2, 0))
    for k in range(6):
        s = node(f'flying{k}', rt, (.05, .05, .08 + k * .0013))
        box(f'fly_sheet{k}', (.21, .297, .0012), (0, 0, 0), PAPER(), s)
        a = k * 1.05; t0 = .1 * k
        clip(s, 'scatter', 'location', [(0, (.05, .05, .08 + k * .0013)), (t0, (.05, .05, .08 + k * .0013)), (t0 + .5, (.05 + math.cos(a) * .4, .05 + math.sin(a) * .3, .5)), (t0 + 1.4, (.05 + math.cos(a) * .7, .05 + math.sin(a) * .5, .002 + k * .0013))])
        clip(s, 'scatter', 'rotation_euler', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .7, (.8, -.6, a)), (t0 + 1.4, (0, 0, a + .5))])

# ------------------------------------------------------------ moving boxes (이사) stack
def moving_boxes(rt):
    rnd = random.Random(11)
    specs = [((.5, .4, .35), (-.3, 0, 0)), ((.5, .4, .35), (.25, .02, 0)), ((.45, .35, .3), (-.25, .01, .35)), ((.6, .45, .4), (.75, -.05, 0)), ((.4, .32, .28), (.72, -.03, .4)), ((.35, .3, .25), (-.05, -.45, 0))]
    labels = ['주방', '책', '옷', '깨짐주의', '욕실', '잡동사니']
    for k, ((w, d, h), (x, y, z)) in enumerate(specs):
        g = node(f'box{k}', rt, (x, y, z), (0, 0, rnd.uniform(-.08, .08)))
        box(f'carton{k}', (w, d, h), (0, 0, h / 2), CARD(), g, bev=.006)
        box(f'tape_top{k}', (.06, d + .004, .002), (0, 0, h + .001), TAPE(), g)
        box(f'tape_front{k}', (.06, .002, .08), (0, -d / 2 - .001, h - .04), TAPE(), g)
        box(f'flap_line{k}', (.004, d * .98, .001), (0, 0, h + .0025), mat('FlapLine', 0x8a6a40, 0, .9), g)
        ktext(f'label{k}', labels[k], .06, (-w * .2, -d / 2 - .003, h * .45), mat('Marker', 0x111111, 0, .6), g, .001)
        if k == 3: box('fragile_tag', (.12, .002, .06), (w * .25, -d / 2 - .002, h * .3), mat('Fragile', 0xd83a2a, 0, .6), g)

# ------------------------------------------------------------ 현관 entrance step with shoes
def entrance_shoes(rt):
    rnd = random.Random(2)
    box('genkan_floor', (1.2, .7, .02), (0, 0, .01), T('tile_white', 0xb8b4ac, rough=.4, n=.2), rt)
    box('step', (1.2, .35, .16), (0, .52, .08), T('wood_oak'), rt, bev=.006)
    box('step_edge', (1.2, .02, .02), (0, .345, .15), M_steel(), rt)
    def shoe(name, loc, rz, col, kind):
        g = node(name, rt, loc, (0, 0, rz))
        m = mat(f'Shoe_{name}', col, 0, .55)
        if kind == 'sneaker':
            sphere(f'{name}_up', .05, (0, -.02, .05), m, g, 20, 10, (.85, 2.3, .8))
            box(f'{name}_sole', (.095, .27, .025), (0, 0, .0125), mat('Sole', 0xf2f0ea, 0, .7), g, bev=.01)
        elif kind == 'heel':
            sphere(f'{name}_up', .04, (0, -.04, .035), m, g, 20, 10, (.8, 2.0, .5))
            cyl(f'{name}_heel', .008, .07, (0, .085, 0), m, g, 10)
        else:
            box(f'{name}_sole', (.1, .26, .02), (0, 0, .01), m, g, bev=.008)
            box(f'{name}_strap', (.11, .07, .025), (0, -.05, .03), m, g, bev=.01)
    k = 0
    for (x, y, rz, col, kind) in ((-.42, -.1, .3, 0xffffff, 'sneaker'), (-.3, -.12, .5, 0xffffff, 'sneaker'), (-.08, -.05, -.4, 0x111111, 'heel'), (.02, -.15, -.2, 0x111111, 'heel'),
                                  (.25, .05, 2.6, 0x3a5a8a, 'sneaker'), (.4, -.12, 1.9, 0x3a5a8a, 'sneaker'), (.1, .52, 0, 0x8ab0d8, 'slipper'), (.22, .52, 0, 0x8ab0d8, 'slipper')):
        shoe(f'shoe{k}', (x, y, .02 if kind != 'slipper' else .16), rz, col, kind); k += 1
    g = node('umbrella', rt, (.55, .25, .02), (.18, 0, 0))
    cyl('umb_body', .03, .6, (0, 0, 0), mat('UmbBlue', 0x2a3a6a, 0, .5), g, 12, r2=.012)
    torus('umb_handle', .03, .008, (-.03, 0, .62), mat('UmbHandle', 0x3a2a1a, 0, .5), g, 16, 6, rot=(math.pi / 2, 0, 0), arc=math.pi)

# ------------------------------------------------------------ laundry basket & pile
def laundry_pile(rt):
    rnd = random.Random(9)
    prof = [(.2, 0), (.24, .32), (.25, .34), (.23, .34), (.22, .32), (.18, .02)]
    lathe('basket', prof, (0, 0, 0), mat('BasketBlue', 0x5a9ac8, 0, .5), rt, 32, close_top=False)
    for k in range(9):
        a = k * 2 * math.pi / 9; cyl(f'slot{k}', .012, .18, (math.cos(a) * .23, math.sin(a) * .23, .08), mat('Slot', 0x2a4a68, 0, .6), rt, 6)
    cols = [0xd84a5a, 0xf2efe6, 0x2a3a5a, 0x7ab0a0, 0xe8c070, 0x8a8a8a]
    for k in range(9):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .12)
        crumple(f'cloth{k}', rnd.uniform(.08, .11), (math.cos(a) * r, math.sin(a) * r, .3 + k * .02), mat(f'Cloth{k % 6}', cols[k % 6], 0, .9), rt, seed=k, sub=3, amt=.45).scale = (1, 1, .55)
    for k in range(4):
        crumple(f'floor_cloth{k}', .1, (.35 + k * .08, -.1 + rnd.uniform(-.1, .1), .025), mat(f'Cloth{(k + 2) % 6}', cols[(k + 2) % 6], 0, .9), rt, seed=20 + k, sub=3, amt=.4).scale = (1.4, 1, .3)
    tube('sock', [Vector((-.32, .1, .015)), Vector((-.25, .14, .015)), Vector((-.2, .1, .02))], .018, mat('Sock', 0xf2efe6, 0, .9), rt, 10)

# ------------------------------------------------------------ 포장마차 plastic stools + table stack
def plastic_stools(rt):
    red = mat('StoolRed', 0xd02a2a, 0, .4, coat=.3); blue = mat('TableBlue', 0x2a5ad0, 0, .4, coat=.3)
    def stool(name, loc, parent=rt):
        g = node(name, parent, loc)
        lathe(f'{name}_shell', [(.15, 0), (.12, .42), (.135, .42), (.135, .45), (.0, .45)], (0, 0, 0), red, g, 24, close_bot=False)
        return g
    for k in range(4): stool(f'stack{k}', (-.45, 0, k * .07))
    stool('stool_a', (.25, -.35, 0)); stool('stool_b', (.6, .2, 0))
    t = node('table', rt, (.3, .2, 0))
    box('table_top', (.6, .6, .03), (0, 0, .62), blue, t, bev=.01)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'table_leg{sx}{sy}', .025, .62, (sx * .25, sy * .25, 0), blue, t, 10, r2=.02)
    for k in range(3):
        lathe(f'soju{k}', [(.033, 0), (.033, .16), (.012, .2), (.012, .24), (.0, .24)], (.08 * k - .08, .05, .635), mat('SojuGreen', 0x2f9a4a, 0, .05, transm=.6, alpha=.85), t, 16)
        cyl(f'soju_cap{k}', .013, .015, (.08 * k - .08, .05, .875), mat('SojuCap', 0x2a8a3a, .5, .4), t, 12)
    for k in range(2): lathe(f'shotglass{k}', [(.018, 0), (.022, .05), (.02, .05), (.016, .004)], (-.15 + k * .3, -.15, .635), mat('Glass', 0xe8f0f0, 0, .05, transm=.9, alpha=.4), t, 16)

# ------------------------------------------------------------ soju crate stack
def soju_crates(rt):
    grn = mat('CrateGreen', 0x2a8a4a, 0, .5); bottle = mat('SojuGreen', 0x2f9a4a, 0, .05, transm=.6, alpha=.85)
    for k in range(3):
        g = node(f'crate{k}', rt, (0 if k < 2 else .02, 0, k * .27), (0, 0, (k - 1) * .04))
        box(f'crate_floor{k}', (.5, .33, .02), (0, 0, .01), grn, g)
        for sx in (-1, 1):
            for zz, hh in ((.04, .06), (.235, .05)):
                box(f'crate_side{k}{sx}{zz}', (.02, .33, hh), (sx * .24, 0, zz), grn, g, bev=.004)
                box(f'crate_end{k}{sx}{zz}', (.5, .02, hh), (0, sx * .155, zz), grn, g, bev=.004)
            for sy in (-1, 1): box(f'crate_post{k}{sx}{sy}', (.03, .03, .26), (sx * .235, sy * .15, .13), grn, g, bev=.004)
            for i in (-1, 1):
                box(f'crate_bar{k}{sx}{i}', (.5 if False else .015, .02, .14), (i * .08, sx * .155, .14), grn, g)
                box(f'crate_sbar{k}{sx}{i}', (.02, .015, .14), (sx * .24, i * .06, .14), grn, g)
        for i in range(1, 4): box(f'crate_div{k}{i}', (.006, .31, .2), (-.25 + i * .125, 0, .1), grn, g)
        for i in range(1, 3): box(f'crate_divy{k}{i}', (.48, .006, .2), (0, -.165 + i * .11, .1), grn, g)
        box(f'crate_logo{k}', (.18, .004, .045), (0, -.168, .235), mat('CrateLogo', 0xf2efe6, 0, .6), g)
        if k == 2:
            for i in range(4):
                for j in range(3):
                    if (i + j) % 4 == 3: continue
                    lathe(f'b{i}{j}', [(.033, 0), (.033, .16), (.012, .2), (.012, .24), (.0, .24)], (-.19 + i * .125, -.11 + j * .11, .02), bottle, g, 14)

# ------------------------------------------------------------ apartment wall with AC outdoor units ('run': fans spin)
def ac_units(rt):
    wall = box('wall', (2.0, .1, 2.0), (0, .3, 1.0), T('stucco_white'), rt)
    for k, (x, z) in enumerate(((-.5, .35), (.45, .35), (-.45, 1.3), (.5, 1.25))):
        g = node(f'ac{k}', rt, (x, 0, z))
        box(f'ac_body{k}', (.75, .28, .55), (0, .1, 0), mat('AcBody', 0xe8e6e0, 0, .5), g, bev=.015)
        cyl(f'ac_grill{k}', .2, .01, (-.1, -.045, 0), mat('AcGrill', 0x2a2a2a, .3, .5), g, 32, rot=(math.pi / 2, 0, 0))
        for i in range(5): torus(f'ac_ring{k}{i}', .04 * (i + 1), .003, (-.1, -.05, 0), mat('AcGrillRing', 0x9a9a9a, .5, .4), g, 32, 4, rot=(math.pi / 2, 0, 0))
        fan = node(f'fan{k}', g, (-.1, -.035, 0))
        for b in range(3):
            box(f'fan_blade{k}{b}', (.06, .01, .17), (0, 0, .09), mat('FanBlade', 0x3a3a3a, 0, .5), node(f'blade_pivot{k}{b}', fan, (0, 0, 0), (0, b * 2 * math.pi / 3, 0)), rot=(0, 0, .3))
        clip(fan, 'run', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, -2 * math.pi, 0))], linear=True)
        for i in range(8): box(f'ac_fin{k}{i}', (.25, .005, .01), (.22, -.042, -.2 + i * .055), mat('AcFin', 0xc8c6c0, 0, .5), g)
        tube(f'ac_pipe{k}', [Vector((.3, .1, -.1)), Vector((.42, .12, -.1)), Vector((.42, .22, -.1)), Vector((.42, .24, .2))], .015, mat('PipeWrap', 0xf2efe6, 0, .7), g, 8)
        box(f'ac_bracket{k}', (.7, .3, .025), (0, .1, -.29), M_steel(), g)
    for k in range(2): box(f'drip_stain{k}', (.04, .002, .5), (-.3 + k * .8, .249, .95 - k * .2), mat('Stain', 0x8a8478, 0, .9, alpha=.35), rt)

# ------------------------------------------------------------ gas & electric meters wall
def meter_wall(rt):
    box('wall', (1.4, .1, 1.6), (0, .1, .8), T('concrete'), rt)
    yel = mat('GasYellow', 0xe8b81a, .2, .5)
    for k in range(3):
        x = -.4 + k * .4; g = node(f'gas{k}', rt, (x, 0, .9))
        box(f'gas_body{k}', (.22, .14, .25), (0, -.02, 0), mat('GasMeter', 0xc8c8c4, .3, .45), g, bev=.015)
        box(f'gas_window{k}', (.12, .005, .04), (0, -.092, .05), mat('MeterGlass', 0x1a1a1a, 0, .1, coat=1), g)
        for d in range(5): box(f'digit{k}{d}', (.016, .002, .025), (-.04 + d * .02, -.095, .05), mat('Digit', 0xf2f2f2, 0, .5), g)
        tube(f'gas_pipe_in{k}', [Vector((-.06, -.02, .12)), Vector((-.06, -.02, .3)), Vector((-.06, .03, .35)), Vector((-.06, .03, .7))], .018, yel, g, 10)
        tube(f'gas_pipe_out{k}', [Vector((.06, -.02, -.12)), Vector((.06, -.02, -.3)), Vector((.06, .03, -.35)), Vector((.06, .03, -.85))], .018, yel, g, 10)
        cyl(f'valve{k}', .012, .05, (-.06, -.05, .25), mat('ValveRed', 0xc82a2a, 0, .5), g, 8, rot=(math.pi / 2, 0, 0))
    box('elec_box', (.5, .16, .45), (0, -.03, .3), mat('ElecGray', 0x9aa0a4, .3, .5), rt, bev=.01)
    box('elec_window', (.38, .005, .25), (0, -.112, .33), mat('ElecGlass', 0xc8d8dc, 0, .05, transm=.6, alpha=.5), rt)
    for k in range(3):
        cyl(f'disc{k}', .05, .01, (-.12 + k * .12, -.1, .32), mat('MeterDisc', 0xe8e8e0, .5, .4), rt, 24, rot=(math.pi / 2, 0, 0))
    ktext('warn', '가스 주의', .05, (0, -.112, .16), mat('WarnRed', 0xc82a2a, 0, .5), rt, .001)

# ------------------------------------------------------------ power strip cable mess
def cable_mess(rt):
    rnd = random.Random(4)
    box('strip', (.42, .06, .04), (0, 0, .02), mat('StripWhite', 0xf2f0ea, 0, .45), rt, bev=.01)
    box('switch', (.025, .03, .006), (.18, 0, .043), mat('SwitchRed', 0xd83a2a, 0, .4, emit=0x801010, emit_s=.8), rt, bev=.003)
    cols = [0x111111, 0xf2f0ea, 0x111111, 0x2a2a2a, 0xf2f0ea]
    for k in range(5):
        x = -.15 + k * .07
        box(f'plug{k}', (.035, .045, .05), (x, 0, .065), mat(f'Plug{k}', cols[k], 0, .4), rt, bev=.008)
        p = [Vector((x, 0, .09))]; cur = Vector((x, 0, .09))
        for s in range(7):
            cur = cur + Vector((rnd.uniform(-.15, .15), -.12 - rnd.uniform(0, .06), 0)); cur.z = .012 if s > 0 else .05
            p.append(cur.copy())
        tube(f'cord{k}', p, .006, mat(f'Cord{k}', cols[k], 0, .5), rt, 6)
        if k in (1, 3): box(f'adapter{k}', (.05, .06, .03), (p[-1].x, p[-1].y, .015), mat(f'Plug{k}', cols[k], 0, .4), rt, bev=.008)
    tube('main_cord', [Vector((-.21, 0, .02)), Vector((-.35, .05, .012)), Vector((-.5, .2, .012)), Vector((-.55, .45, .012))], .007, mat('Cord0', 0x111111, 0, .5), rt, 6)
    for k in range(3):
        torus(f'coil{k}', .08, .005, (.35, -.3 + k * .012, .006 + k * .006), mat('Cord1', 0xf2f0ea, 0, .5), rt, 24, 6)
    box('tie', (.012, .03, .012), (.35, -.22, .01), mat('Velcro', 0x2a2a2a, 0, .8), rt)

# ------------------------------------------------------------ windowsill herbs ('sway')
def sill_herbs(rt):
    box('sill', (1.1, .22, .04), (0, 0, .02), mat('SillWhite', 0xf2f0ea, 0, .4), rt, bev=.006)
    fr = mat('Frame', 0xe8e6e0, .1, .4)
    for zz in (.06, .92): box(f'frame_h{zz}', (1.1, .06, .05), (0, .13, zz), fr, rt)
    for xx in (-.53, 0, .53): box(f'frame_v{xx}', (.05, .06, .9), (xx, .13, .49), fr, rt)
    box('window_glass', (1.0, .01, .82), (0, .13, .49), mat('Glass', 0xd8e8f0, 0, .05, transm=.9, alpha=.25), rt)
    pot = mat('Terracotta', 0xc0603a, 0, .8); leaf = mat('Herb', 0x4a9a3a, 0, .6); leaf2 = mat('Herb2', 0x2f7a2a, 0, .6)
    rnd = random.Random(8)
    for k, x in enumerate((-.35, 0, .35)):
        lathe(f'pot{k}', [(.06, 0), (.075, .12), (.08, .12), (.08, .135), (.07, .135), (.065, .01)], (x, 0, .04), pot, rt, 24, close_top=False)
        cyl(f'soil{k}', .068, .005, (x, 0, .155), mat('Soil', 0x3a2a1c, 0, .95), rt, 20)
        pl = node(f'plant{k}', rt, (x, 0, .16))
        for s in range(9 if k != 1 else 14):
            a = rnd.uniform(0, 6.28); h = rnd.uniform(.08, .2); lean = rnd.uniform(.1, .4)
            tip = Vector((math.cos(a) * lean * h, math.sin(a) * lean * h, h))
            tube(f'stem{k}{s}', [Vector((0, 0, 0)), tip * .5 + Vector((0, 0, .01)), tip], .003, leaf2, pl, 5)
            for j in range(3 if k != 1 else 2):
                t = .45 + j * .25; c = tip * t
                sphere(f'leaf{k}{s}{j}', .022 if k != 1 else .012, tuple(c), leaf if (s + j) % 3 else leaf2, pl, 10, 6, (1, .5, .18) if k != 1 else (.4, 1.8, .2)).rotation_euler = (rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), a)
        clip(pl, 'sway', 'rotation_euler', cyc_keys(3 + k * .4, [(.04, 0, 0), (-.03, .03, 0)]))
    tube('watering_spout', [Vector((.52, -.03, .1)), Vector((.6, -.03, .18))], .006, mat('CanGreen', 0x3a7a5a, .3, .4), rt, 6)
    lathe('watering_can', [(.05, 0), (.05, .1), (.03, .12), (.0, .12)], (.5, -.03, .04), mat('CanGreen', 0x3a7a5a, .3, .4), rt, 20)

# ------------------------------------------------------------ cork board with pinned notes & string ('pin': a new card pins on)
def cork_board(rt):
    box('frame', (1.0, .04, .7), (0, 0, .35), T('wood_oak'), rt, bev=.008)
    box('cork', (.92, .02, .62), (0, -.012, .35), mat('Cork', 0xc8a070, 0, .95), rt)
    rnd = random.Random(6)
    cards = [(-.3, .5, 0xf4f1ea), (.05, .52, 0xffe26a), (.32, .45, 0x9ac8ff), (-.28, .2, 0xff9ab8), (.0, .2, 0xf4f1ea), (.3, .15, 0x8fe3c8)]
    pins = []
    for k, (x, z, col) in enumerate(cards):
        g = node(f'card{k}', rt, (x, -.024, z), (0, rnd.uniform(-.12, .12), 0))
        box(f'card_paper{k}', (.17, .002, .13 if k % 2 else .2), (0, 0, -.05), mat(f'Card{k}', col, 0, .8), g)
        for ln in range(3): box(f'card_line{k}{ln}', (.12, .001, .006), (0, -.0015, -.03 - ln * .025), mat('Scribble', 0x333333, 0, .7), g)
        sphere(f'pin{k}', .009, (0, -.006, .02), mat(f'Pin{k % 3}', (0xd83a2a, 0x2a6ad8, 0xe8b81a)[k % 3], 0, .3, coat=.8), g, 12, 8)
        pins.append(Vector((x, -.032, z + .02)))
        if k == 5: clip(g, 'pin', 'location', [(0, (x, -.4, z + .1)), (.5, (x, -.05, z)), (.6, (x, -.024, z))])
    order = [0, 4, 2, 1, 3, 5]
    tube('red_string', [pins[i] for i in order], .0015, mat('RedString', 0xd01a1a, 0, .5), rt, 5)
    box('photo', (.14, .002, .1), (.12, -.025, .36), mat('Photo', 0x5a7a9a, 0, .3, coat=.6), rt, rot=(0, .1, 0))

ASSETS = {'ka_desk_clutter': desk_clutter, 'ka_paper_piles': paper_piles, 'ka_moving_boxes': moving_boxes, 'ka_entrance_shoes': entrance_shoes,
          'ka_laundry_pile': laundry_pile, 'ka_plastic_stools': plastic_stools, 'ka_soju_crates': soju_crates, 'ka_ac_units': ac_units,
          'ka_meter_wall': meter_wall, 'ka_cable_mess': cable_mess, 'ka_sill_herbs': sill_herbs, 'ka_cork_board': cork_board}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
